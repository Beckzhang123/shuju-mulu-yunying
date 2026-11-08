#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 批末 25% 语义抽检 · 可复跑抽样器（v3：显式槽位分配）

演进说明：
 v1 缺陷——按表名去重后跨库同名族吃满 R1 名额、高置信吃满 R2 名额，20 表只覆盖一个语义维度。
 v2 缺陷——分桶配额仍未保证「维度齐备」：R2 的 5 张全落在 mall 两个族，3 个 L3 与其余 2 族未覆盖。
 v3 规则——**显式槽位**，每个槽位对应一个语义维度，逐槽填一表；同槽多候选按风险分＋字典序。

槽位定义（每轮独立）：
  R1(12): T4越门×3 / 附表类×3 / 跨库同名族×2 / 明细、核对类×2 / 风险补足×2
  R2(5) : 高置信×2 / 跨库同名族覆盖(4族各1)→取2 / L3覆盖(3个L3各1)→取1
  R3(3) : 高置信×2 / H1人工裁决×1
输出：抽检_抽样清单.csv（轮/库/表名/L3/R-N3归类/槽位/入选原因）
"""
import csv, collections

D = "/home/knodo/catalog-workspace/20261108_E2E_V2三轮"
OUT = f"{D}/审计/qc抽检/抽检_抽样清单.csv"


def ld(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load(r):
    b = f"{D}/产物/{r}"
    prof = {(x["数据库名"], x["表英文名称"]): x for x in ld(f"{b}/S12_画像_财务管理.csv")}
    s5 = ld(f"{b}/S5_L3匹配_财务管理.csv")
    l4 = {(x["数据库名"], x["表英文名称"]): x for x in ld(f"{b}/S34_L4归并表_财务管理.csv")}
    s7 = {}
    for sh, f in (("高置信自动", "S7_高置信自动"), ("复核建议", "S7_复核建议"), ("人工裁决", "S7_人工裁决")):
        for x in ld(f"{b}/{f}_财务管理.csv"):
            s7[(x["库名"], x["表名"])] = dict(x, _sheet=sh)
    t2 = {}
    for x in s5:
        for t in x["物理表（表名@库）"].split("：", 1)[-1].split("、"):
            if "@" in t:
                tb, db = t.split("@", 1)
                t2[(db, tb)] = x
    return prof, s5, t2, l4, s7


RES = []


def pick(prof, t2, l4, s7, pred, slot, reason_fn, used):
    """按风险分+字典序取第一个满足 pred 且未用过的表"""
    def risk(k):
        x5 = t2.get(k, {})
        s = 0
        if x5.get("匹配通道") == "T4":
            s += 40
        if x5.get("终审标记（人工确认项）") == "人工确认":
            s += 20
        if l4.get(k, {}).get("R-N3归类") in ("附表", "明细", "核对/检验表", "底稿"):
            s += 15
        if s7.get(k, {}).get("分值") in ("70", "95"):
            s += 10
        return (-s, k[0], k[1])

    for k in sorted([x for x in prof if x not in used and pred(x)], key=risk):
        used.add(k)
        return k, f"[{slot}] {reason_fn(k)}"
    return None, None


# ── R1: 12 槽 ──
r = "R1"
prof, s5, t2, l4, s7 = load(r)
used, rows = set(), []
SLOTS = [
    ("T4越门", 3, lambda k: t2.get(k, {}).get("匹配通道") == "T4",
     lambda k: f"T4内容优先越门·簇{t2[k]['序号']}「{t2[k]['BI业务项'][:16]}」"),
    ("附表类", 3, lambda k: l4.get(k, {}).get("R-N3归类") == "附表", lambda k: f"R-N3={l4[k]['R-N3归类']}"),
    ("跨库同名族", 2, lambda k: sum(1 for d, t in prof if t == k[1]) > 1,
     lambda k: f"同名族{k[1]}含{sum(1 for d,t in prof if t==k[1])}库"),
    ("明细核对类", 2, lambda k: l4.get(k, {}).get("R-N3归类") in ("明细", "核对/检验表"),
     lambda k: f"R-N3={l4[k]['R-N3归类']}"),
]
for slot, n, pred, rf in SLOTS:
    for _ in range(n):
        k, why = pick(prof, t2, l4, s7, pred, slot, rf, used)
        if k:
            rows.append([r, k[0], k[1], t2.get(k, {}).get("匹配结论L3对象", ""),
                         l4.get(k, {}).get("R-N3归类", ""), slot, why])
# 风险补足
while len(rows) < 12:
    k, why = pick(prof, t2, l4, s7, lambda x: True, "风险补足", lambda k: "剩余最高风险分", used)
    if not k:
        break
    rows.append([r, k[0], k[1], t2.get(k, {}).get("匹配结论L3对象", ""),
                 l4.get(k, {}).get("R-N3归类", ""), "风险补足", why])
RES += rows

# ── R2: 5 槽 ──
r = "R2"
prof, s5, t2, l4, s7 = load(r)
used, rows = set(), []
for _ in range(2):
    k, why = pick(prof, t2, l4, s7, lambda x: s7.get(x, {}).get("分值") == "95", "高置信",
                  lambda k: f"S7 高置信95分·{s7[k]['候选L4']}", used)
    if k:
        rows.append([r, k[0], k[1], t2.get(k, {}).get("匹配结论L3对象", ""),
                     l4.get(k, {}).get("R-N3归类", ""), "高置信", why])
# 跨库同名族：4 族各取 1（受剩余名额限制取 2）
fams = collections.defaultdict(list)
for db, tb in prof:
    fams[tb].append((db, tb))
for tb, lst in sorted(fams.items()):
    if len(lst) > 1 and len(rows) < 4:
        k = sorted(lst)[0]
        if k not in used:
            used.add(k)
            rows.append([r, k[0], k[1], t2.get(k, {}).get("匹配结论L3对象", ""),
                         l4.get(k, {}).get("R-N3归类", ""), "跨库同名族", f"[跨库同名族] {tb} 含 {len(lst)} 库"])
# L3 覆盖：3 个 L3 中补 1
for l3 in sorted({x["匹配结论L3对象"] for x in s5}):
    if len(rows) >= 5:
        break
    if any(x[3] == l3 for x in rows):
        continue
    for k in sorted(prof):
        if k not in used and t2.get(k, {}).get("匹配结论L3对象") == l3:
            used.add(k)
            rows.append([r, k[0], k[1], l3, l4.get(k, {}).get("R-N3归类", ""),
                         "L3覆盖", f"[L3覆盖] {l3}"])
            break
RES += rows

# ── R3: 3 槽 ──
r = "R3"
prof, s5, t2, l4, s7 = load(r)
used, rows = set(), []
for _ in range(2):
    k, why = pick(prof, t2, l4, s7, lambda x: s7.get(x, {}).get("分值") == "95", "高置信",
                  lambda k: f"S7 高置信95分·{s7[k]['候选L4']}", used)
    if k:
        rows.append([r, k[0], k[1], t2.get(k, {}).get("匹配结论L3对象", ""),
                     l4.get(k, {}).get("R-N3归类", ""), "高置信", why])
k, why = pick(prof, t2, l4, s7, lambda x: s7.get(x, {}).get("_sheet") == "人工裁决", "H1人工裁决",
              lambda k: "S7人工裁决档（H1 待 Owner 裁定）", used)
if k:
    rows.append([r, k[0], k[1], t2.get(k, {}).get("匹配结论L3对象", ""),
                 l4.get(k, {}).get("R-N3归类", ""), "H1人工裁决", why])
RES += rows

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["轮", "库", "表名", "L3结论", "R-N3归类", "槽位", "入选原因"])
    w.writerows(RES)

print(f"抽检 {len(RES)} 表：", collections.Counter(x[0] for x in RES))
for x in RES:
    print(f"  {x[0]} {x[1]:14s} {x[2]:40s} {x[3][:12]:14s} {x[4]:8s} {x[6]}")
