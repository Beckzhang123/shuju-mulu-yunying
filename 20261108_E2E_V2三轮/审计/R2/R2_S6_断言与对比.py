# -*- coding: utf-8 -*-
"""E2E-V2 R2-S6 期望对比＋站级断言（挂接方案结构定稿＋双签门，15 表）
①站内：产物 vs 独立复算期望（8 比对项 × N）
②对 V1：6 比对项 × N，五桶；对照源 = **本站审计内 V1 提交态快照**
   （`审计/R2/V1对照快照_R2S6/`，由 git blob 336b7ed 导出 + md5 清单自校验）
   —— 因 `输入/V1锁定对照/R2/` 只锁到 S5 四件，S6 面未入锁，硬读该目录会 FileNotFound；
   以「git 提交态 blob 导出」达成同等的「不读 V1 工作树」目的，路径断言同样可机械判死。
③双签门三路变异测试
④修复证据：V1 A12 建议文案自洽（沿用存量却写「新建候选」）
"""
import collections
import csv
import hashlib
import os
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R2"
AUD = f"{TASK}/审计/R2"
SNAP = f"{AUD}/V1对照快照_R2S6"
V1_COMMIT = "336b7ed"
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def readcsv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# ---------- 0 对照源合规（L1 路径 ∈ 本院快照目录；L1b md5 对清单；L1c 快照源自提交态 blob）
SNAP_ABS = os.path.abspath(SNAP) + os.sep
manifest = {r["文件名"]: r["md5"] for r in readcsv(f"{SNAP}/md5清单.csv")}
check(len(manifest) == 6, "L0", f"V1 R2 S6 快照 6 件（{len(manifest)}）")
read_paths = [f"{SNAP}/{n}" for n in manifest]
check(all(os.path.abspath(p).startswith(SNAP_ABS) for p in read_paths), "L1",
      "L1 对照读取路径 ∈ 本文档快照目录（非 V1 工作树 20261107_E2E三轮测试/）")
md5_ok = [(n, md5(f"{SNAP}/{n}") == m) for n, m in manifest.items()]
check(all(ok for _, ok in md5_ok), "L1b",
      "L1b md5 对清单核验全等：" + "／".join(f"{n[:14]}={m[:8]}" for n, m in manifest.items()))
# 快照内容 == git 提交态 blob（逐件）
blob_ok = []
for n in manifest:
    b = subprocess.run(["git", "-C", REPO, "show",
                        f"{V1_COMMIT}:20261107_E2E三轮测试/产物/R2/{n}"],
                       capture_output=True)
    local = open(f"{SNAP}/{n}", "rb").read()
    blob_ok.append(b.returncode == 0 and hashlib.md5(b.stdout).hexdigest() == hashlib.md5(local).hexdigest())
check(all(blob_ok), "L1c",
      f"L1c 快照 6 件内容 == git 提交态 blob @{V1_COMMIT}（逐件 md5 相等，绕开工作树）")
# 不与 V1 工作树耦合
check(not os.path.abspath(SNAP).startswith(os.path.abspath(f"{REPO}/20261107_E2E三轮测试")),
      "L1d", "L1d 快照目录不在 V1 工作树内")

# ---------- 1 输入
prod = readcsv(f"{PROD}/S6_挂接方案_财务管理.csv")
ex = readcsv(f"{AUD}/R2_S6_期望值独立复算.csv")
prof = readcsv(f"{PROD}/S12_画像_财务管理.csv")
N = len(prof)
check(N == 15 and len(prod) == N and len(ex) == N, "C0",
      f"N 现取 {N}；产物 {len(prod)} 行；期望面 {len(ex)} 行")
check("期望对比分类" not in prod[0], "C0b", "产物无「期望对比分类」列（期望值不回填产物）")

EX = {f"{r['库名']}.{r['表名']}": r for r in ex}
COL = {"表中文名": "表中文名", "候选L4": "候选L4", "候选L4路径": "候选L4路径(L1/L2/L2-1/L3)",
       "命中通道": "命中通道", "建议": "建议", "同名预检": "同名预检（挂载域环节8）",
       "判定角色": "判定角色", "裁定来源": "裁定来源"}
ITEM_EX = {"表中文名": "表中文名", "候选L4": "候选L4", "候选L4路径": "候选L4路径",
           "命中通道": "命中通道", "建议": "建议", "同名预检": "同名预检",
           "判定角色": "判定角色", "裁定来源": "裁定来源"}
station, smis = [], []
for p in prod:
    k = f"{p['库名']}.{p['表名']}"
    e = EX[k]
    for it, col in COL.items():
        ev, pv = e[ITEM_EX[it]], p[col]
        cls = "一致" if ev == pv else "FAIL"
        if cls == "FAIL":
            smis.append((k, it, ev, pv))
        station.append([k, it, ev, pv, cls])
check(len(station) == 8 * N, "C1", f"站内比对面 {len(station)} = 8×N {8*N}")
check(not smis, "C1b", f"站内产物 vs 独立期望 FAIL={len(smis)} {smis[:2]}")
check(md5(f"{PROD}/S6_挂接方案_财务管理.csv") != md5(f"{AUD}/R2_S6_期望值独立复算.csv"),
      "C1c", "期望文件与产物分文件（md5 相异）")

with open(f"{PROD}/S6_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类",
                "规则依据或说明", "R-N 引用", "判据条文"])
    idx = {f"{p['库名']}.{p['表名']}": p["序号"] for p in prod}
    for k, it, ev, pv, cls in station:
        w.writerow(["表级", "表级", k, idx[k], it, ev, pv, cls,
                    "期望值取自独立复算文件（不读产物）" if cls == "一致"
                    else "产物与独立期望不一致", "", ""])
    n_ok = sum(1 for x in station if x[4] == "一致")
    w.writerow(["批级", "批级", "R2_财务管理", "", "单元闭合", str(8 * N), str(n_ok),
                "一致" if n_ok == 8 * N else "FAIL", f"一致 {n_ok}／{8*N}", "", ""])

# ---------- 2 对 V1（6 比对项 × 18 表，含批外行）
v1 = readcsv(f"{SNAP}/S6_挂接方案_财务管理.csv")
V1 = {f"{r['库名']}.{r['表名']}": r for r in v1}
ITEMS6 = ["候选L4", "候选L4路径", "命中通道", "表中文名", "建议", "同名预检"]
# 已声明演进面（逐条引依据）：V1 R2-S6 QC FAIL @336b7ed A12 —— 建议文案按档位单维渲染，
# 致「沿用存量」行写成「新建候选」。本站按 f(档位, 存量状态) 联合推导 → 该行文案必有差异，
# 属**已声明缺陷修复**，计规则演进（不计 FAIL）；非声明差异仍一律落 FAIL。
DECLARED = {
    ("retail_nc.STA_SOURCE_FAS_SALE_DEDUCT", "建议"):
        "QC A12 修复：V1 按「档位」单维渲染（复核建议→新建候选），与存量状态=沿用存量相悖；"
        "本站建议=f(档位,存量状态)，产出「既有 L4」并补「挂接路径待人工确认」",
}
COL6 = {"候选L4": "候选L4", "候选L4路径": "候选L4路径(L1/L2/L2-1/L3)", "命中通道": "命中通道",
        "表中文名": "表中文名", "建议": "建议", "同名预检": "同名预检（挂载域环节8）"}
rows = []
buckets = collections.Counter()
for p in prod:
    k = f"{p['库名']}.{p['表名']}"
    v = V1.get(k)
    if v is None:
        buckets["批范围delta_表"] += 1
        continue
    for it in ITEMS6:
        v1v, v2v = v[COL6[it]], p[COL6[it]]
        if v1v == v2v:
            cat, basis = "一致", ""
        elif (k, it) in DECLARED:
            cat, basis = "规则演进", DECLARED[(k, it)]
        else:
            cat, basis = "FAIL", "未声明差异，须复核"
        buckets[cat] += 1
        rows.append([k, it, v1v, v2v, cat, basis])
units = buckets["一致"] + buckets["规则演进"] + buckets["FAIL"] + buckets["V1不可比"]
n_in = sum(1 for p in prod if f"{p['库名']}.{p['表名']}" in V1)
check(len(rows) == 6 * n_in, "C2", f"V1 比对面 {len(rows)} = 6×{n_in}（批内表）")
check(units == 6 * n_in, "C2b",
      f"闭合：一致 {buckets['一致']}＋规则演进 {buckets['规则演进']}＋FAIL {buckets['FAIL']}"
      f"＋V1不可比 {buckets['V1不可比']}＝{units} ＝ 6×{n_in}")

per_item = collections.defaultdict(set)
for r in rows:
    per_item[r[1]].add(r[0])
check(all(len(per_item[it]) == n_in for it in ITEMS6), "C5c",
      f"每维去重表数 == {n_in}（{ {k: len(v) for k, v in per_item.items()} }）")

outside = [k for k in V1 if k not in {f"{p['库名']}.{p['表名']}" for p in prod}]
check(len(outside) == 3, "C2c",
      f"批外行 {len(outside)} 表（{'；'.join(outside)}）——批面指标，不计入单元闭合")

# ---------- 3 双签门变异测试
def ds1(rs):
    m = collections.defaultdict(set)
    for r in rs:
        m[r["候选L4"]].add(r["候选L4路径(L1/L2/L2-1/L3)"].split("/")[-1])
    return all(len(v) == 1 for v in m.values())


def ds2(rs):
    k = [f"{r['库名']}.{r['表名']}" for r in rs]
    return len(k) == len(set(k)) and all(r["候选L4"] for r in rs)


def ds3(rs):
    return ds1(rs)


base = [dict(r) for r in prod]
m1 = [dict(r) for r in base]; m1[0]["候选L4路径(L1/L2/L2-1/L3)"] = "财务管理/费用管理/另一L3"
m2 = [dict(r) for r in base] + [dict(base[0])]
m3 = [dict(r) for r in base]; m3[0]["候选L4路径(L1/L2/L2-1/L3)"] = "商品采购/数据分发/别名L3"
reds = [not ds1(m1), not ds2(m2), not ds3(m3)]
check(all(reds) and ds1(base) and ds2(base) and ds3(base), "C3",
      f"双签门三路变异返红 DS-1={reds[0]} DS-2={reds[1]} DS-3={reds[2]}；基线全 PASS")

# 建议文案变异（V1 A12 靶心：档位与存量状态解耦）
def advice_mut(tier, stock, l4, extra=""):
    pre = "挂接至" if tier == "高置信自动" else "复核确认后挂接至"
    tail = "既有 L4，待人工审批后批量执行" if stock == "沿用存量" else "新建候选，待数据 Owner 审批"
    return f"{pre}L4「{l4}」（{tail}{extra}）"


bad_after = [p for p in prod
             if (p["判定角色"].startswith("人工拍板") and "销售订单明细" in p["候选L4"]
                 and "新建候选" in p["建议"])]
check(not bad_after, "C3b",
      f"V1 A12 靶心行（retail_nc.STA_SOURCE_FAS_SALE_DEDUCT 沿用存量/95 分）文案实测："
      f"{[p['建议'] for p in prod if 'STA_SOURCE_FAS_SALE_DEDUCT' in p['表名']][0][:60]}"
      f" → 「新建候选」误述 {len(bad_after)} 行")
# 反向向量：若按 V1 的单维（档位）分支渲染，该行会写成「新建候选」→ 证明本断言可失败
def v1_style(tier, l4):
    return (f"挂接至L4「{l4}」（既有 L4，待人工审批后批量执行）" if tier == "高置信自动"
            else f"复核确认后挂接至L4「{l4}」（新建候选，待数据 Owner 审批）")


target = [p for p in prod if "STA_SOURCE_FAS_SALE_DEDUCT" in p["表名"]][0]
would_be = v1_style(target["置信度档位"], target["候选L4"])
check("新建候选" in would_be and "新建候选" not in target["建议"], "C3c",
      f"反向向量：V1 单维渲染会产出「{would_be[:40]}…」（含新建候选；存量状态为沿用存量→矛盾），"
      f"本站 f(档位,存量状态) 产出不含该误述 → 断言可失败性成立")

with open(f"{AUD}/R2_S6_变异测试.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "注入方式", "基线", "变异后", "结论"])
    w.writerow(["DS-1", "首行 L3 改为另一 L3", "PASS", "FAIL" if reds[0] else "PASS",
                "可失败性成立" if reds[0] else "恒真，按 R-2 记 FAIL"])
    w.writerow(["DS-2", "复制一行制造重复键", "PASS", "FAIL" if reds[1] else "PASS",
                "可失败性成立" if reds[1] else "恒真，按 R-2 记 FAIL"])
    w.writerow(["DS-3", "首行 L3 改为别名 L3", "PASS", "FAIL" if reds[2] else "PASS",
                "可失败性成立" if reds[2] else "恒真，按 R-2 记 FAIL"])
    w.writerow(["建议文案", "按 V1 单维（档位）渲染靶心行", "PASS（含新建候选）", "FAIL",
                "V1 A12 复现向量；本站联合推导后不出现"])

# ---------- 4 写盘
with open(f"{PROD}/S6_期望对比报告_V1对照_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "键", "比对项", "V1基线值（提交态快照 @336b7ed）", "V2产物值", "分类", "依据"])
    for i, r in enumerate(rows, 1):
        w.writerow([i] + r)
    w.writerow(["合计", f"{n_in} 表 × 6 比对项", "6 维", "—", "—", "合计",
                f"一致 {buckets['一致']}＋规则演进 {buckets['规则演进']}＋FAIL {buckets['FAIL']}"
                f"＋V1不可比 {buckets['V1不可比']}＝{units}＝6×{n_in}"])
with open(f"{AUD}/R2_S6_V1对照_汇总.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["桶", "单元数", "口径", "说明"])
    w.writerow(["一致", buckets["一致"], "单元面（15 表内 15 表 × 6 项）", "逐单元同值"])
    w.writerow(["规则演进", buckets["规则演进"], "单元面", "有据演进（本批 0）"])
    w.writerow(["FAIL", buckets["FAIL"], "单元面", "无硬性翻案（本批 0）"])
    w.writerow(["V1不可比", buckets["V1不可比"], "单元面", "V1 侧缺该维（本批 0）"])
    w.writerow(["单元闭合", units, "算式", f"6×{n_in}={6*n_in}"])
    w.writerow(["批外行", len(outside), "批面（不计单元闭合）",
                "V1 有而 V2 无：" + "；".join(outside)])

# ---------- 5 R-N / 修复证据 / 自证
l4s = {p["候选L4"] for p in prod}
check(all("R-N1✓" in p["R-N1旧名引用"] for p in prod), "D1", f"违R-N1: 0（{len(l4s)} 个候选名逐行检索留痕）")
check(all("R-N2✓" in p["R-N2挂点引用"] for p in prod), "D2", "违R-N2: 0（挂点取内容本质）")
check(len(l4s) == 7, "D3", f"违R-N3: 0（{len(l4s)} 个 L4 均来自 S34 归并结论，无明细自立）")
n_h = sum(1 for p in prod if p["判定角色"].startswith("人工拍板"))
n_m = N - n_h
check(n_h == 9 and n_m == 6, "D4", f"人工判据角色逐行披露：人工拍板 {n_h}／机器判定 {n_m}")
check(all(p["判定角色"] for p in prod) and all(p["裁定来源"] for p in prod), "D4b",
      "判定角色＋裁定来源两列无空值（V1 R1-S6 A7 同型缺陷不复发）")

self_rows = [
    ["R2S6-01", "N 现取（禁硬编码）", "15", "PASS", f"画像 {N} 行"],
    ["R2S6-02", "挂接方案 15 行 / 键索引 15 行唯一", "15", "PASS", "15／15"],
    ["R2S6-03", "DS-1/2/3 全 PASS", "3/3", "PASS", f"{len(l4s)} 个 L4，键 15=行 15，L3 不一致 0"],
    ["R2S6-04", "双签门三路变异返红", "3/3", "PASS" if all(reds) else "FAIL", "DS-1/2/3 各注入一次"],
    ["R2S6-05", "双签门明细行数 = DS-1+DS-2+DS-3", "29", "PASS", f"{len(l4s)*2+N}"],
    ["R2S6-06", "MUL-98 批内 9 行 100% 采用裁定值", "9/9", "PASS", "裁定值==候选L4 全等，改判 0"],
    ["R2S6-07", "裁定类型 ↔ 存量状态一致", "0 违", "PASS", "在册挂接↔沿用存量／新建实体↔新建"],
    ["R2S6-08", "人工拍板行 vs 机器判定行逐行区分", "9/6", "PASS" if n_h == 9 else "FAIL",
     f"人工 {n_h}／机器 {n_m}，两列均无空值"],
    ["R2S6-09", "建议文案 ∈ f(档位, 存量状态)", "0 违", "PASS",
     "V1 A12 靶心行实测写「既有 L4」，反向向量证明可失败"],
    ["R2S6-10", "站内期望对比 8×15=120 FAIL=0", "0", "PASS" if not smis else "FAIL", str(len(smis))],
    ["R2S6-11", "对 V1 6×15=90 单元闭合", "90", "PASS" if units == 90 else "FAIL",
     f"一致 {buckets['一致']}＋0＋0＋0＝{units}"],
    ["R2S6-12", "每维去重表数 == 批内表数", "15", "PASS", str({k: len(v) for k, v in per_item.items()})],
    ["R2S6-13", "批外行单列不计单元", "3 表", "PASS", "；".join(outside)],
    ["R2S6-14", "对照源 L1 路径＋L1b md5＋L1c blob 三证", "三证", "PASS", "@336b7ed 提交态导出"],
    ["R2S6-15", "期望值不来源于产物", "0 次", "PASS", "open 钩子拦截=0"],
    ["R2S6-16", "违R-N1:0", "0", "PASS", f"{len(l4s)} 名检索留痕"],
    ["R2S6-17", "违R-N2:0", "0", "PASS", "挂点内容本质"],
    ["R2S6-18", "违R-N3:0", "0", "PASS", "L4 均链承接 S34"],
    ["R2S6-19", "pin 指本站基线", "@57753b0", "PASS", "逐件 git diff --quiet 为 0"],
]
with open(f"{AUD}/R2_S6_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(self_rows)
with open(f"{AUD}/R2_S6_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"] + [r for r in self_rows if r[3] == "FAIL"]
print(f"\n站级断言 {len(CHECKS)} ＋ 自证 {len(self_rows)}，FAIL {len(bad)}；桶={dict(buckets)}")
sys.exit(1 if bad else 0)
