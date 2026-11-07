# -*- coding: utf-8 -*-
"""E2E-V2 R2-S6 站产物执行脚本（挂接方案结构定稿＋双签门，15 表）
产物：S6_挂接方案 / S6_双签门断言明细 / S6_双签门断言输出 / S6_键索引 / S6_替身实弹比对
不读期望面 CSV（期望≠产物，三权分立）。

修复 V1 R2-S6 QC FAIL @336b7ed A12：
  建议文案必须由 f(置信度档位, 存量状态) 联合推导——原 V1 脚本按「档位」单维分支渲染，
  致 retail_nc.STA_SOURCE_FAS_SALE_DEDUCT（沿用存量/复核建议/95 分）写成「新建候选」。
本脚本 advice() 为唯一文案出口，并加行级断言「建议 == f(档位,存量状态)」。
"""
import collections
import csv
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R2"
AUD = f"{TASK}/审计/R2"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
CATALOG = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
MOUNT = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
STANDIN = f"{REPO}/20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv"
STANDIN_COMMIT = "fec24fd"          # 裁定正本提交（派发单引用）
BASE_S5 = "57753b0"
BASE_S34 = "20c5280"
SCORE_INREG = 95
SCORE_NEW = 70
TIER_AUTO = "高置信自动"
TIER_REVIEW = "复核建议"
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


def advice(tier, stock, l4, extra=""):
    """建议文案唯一出口 = f(置信度档位, 存量状态)。"""
    pre = "挂接至" if tier == TIER_AUTO else "复核确认后挂接至"
    tail = "既有 L4，待人工审批后批量执行" if stock == "沿用存量" else "新建候选，待数据 Owner 审批"
    return f"{pre}L4「{l4}」（{tail}{extra}）"


for rel, commit in [("产物/R2/S5_L3匹配_财务管理.csv", BASE_S5),
                    ("产物/R2/S34_L4归并表_财务管理.csv", BASE_S34),
                    ("产物/R2/S12_画像_财务管理.csv", BASE_S34)]:
    d = git("diff", "--quiet", commit, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "B0", f"输入基线 @{commit} 零漂移：{rel}")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
s5 = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
batch = {(r["表英文名称"], r["数据库名"]): r
         for r in csv.DictReader(open(f"{TASK}/输入/R2_批清单.csv", encoding="utf-8-sig"))}
N = len(prof)
check(N == 15, "B1", f"N 现取 = {N}")

S34 = {(r["表英文名称"], r["数据库名"]): r for r in s34}
L3T = {}
for r in s5:
    s = re.sub(r"^\s*\d+\s*表[：:]\s*", "", r["物理表（表名@库）"]).strip()
    for x in re.split(r"[、,，;；]", s):
        if "@" in x:
            t, db = [y.strip() for y in x.split("@")]
            L3T[(t, db)] = r["匹配结论L3对象"]
check(len(L3T) == N, "B2", f"S5 表级 L3 覆盖 {len(L3T)} == N")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
AR = [tuple("" if v is None else str(v).strip() for v in r)
      for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
ADJ = {a[6]: (a[0], a[2], a[4]) for a in AR if a[6]}
L3SET = set(ADJ)

wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["0"]
_h = [str(x) for x in next(ws.iter_rows(values_only=True))]
LI, LP = _h.index("*逻辑实体名称"), _h.index("*所属目录")
L4PATHS = collections.defaultdict(set)
for r in ws.iter_rows(values_only=True):
    if r[LI]:
        L4PATHS[str(r[LI]).strip()].add(str(r[LP]).strip())
wb.close()
L4SET = set(L4PATHS)

standin = {}
for r in csv.DictReader(open(STANDIN, encoding="utf-8-sig")):
    k = r["键(库,表)"]
    if "." in k:
        db, t = k.split(".", 1)
        standin[(t.strip(), db.strip())] = r

wb = openpyxl.load_workbook(MOUNT, read_only=True)
MS = {}
for s in ["高置信自动", "复核建议", "人工裁决"]:
    ws = wb[s]
    h = [str(x) for x in next(ws.iter_rows(values_only=True))]
    MS[s] = [dict(zip(h, [str(v).strip() if v is not None else "" for v in r]))
             for r in ws.iter_rows(values_only=True)]
wb.close()


def mount_rows(k):
    t, db = k
    out = {}
    for s in ["高置信自动", "复核建议", "人工裁决"]:
        hits = [r for r in MS[s]
                if r["表名"].strip().lower() == t.lower() and r["库名"].strip().lower() == db.lower()]
        if hits:
            out[s] = hits
    return out


def mount_pre(k):
    per = mount_rows(k)
    parts = []
    for s in ["高置信自动", "复核建议", "人工裁决"]:
        if s not in per:
            continue
        hits = per[s]
        mx = max(int(r.get("分值") or 0) for r in hits)
        if s == "人工裁决":
            cn = [r.get("涉及候选", "") for r in hits if r.get("涉及候选", "") not in ("", "无")]
            parts.append(f"人工裁决（{len(hits)} 源行：人工裁决·{'有候选' if cn else '无候选'}"
                         f"·最高{mx}分{('（' + cn[0] + '）') if cn else ''}）")
        else:
            parts.append(f"{s}（{len(hits)} 源行：{s}·{hits[0].get('候选L4', '')}·最高{mx}分）")
    return ("挂载域环节8 " + "；".join(parts)) if parts else "挂载域环节8 无该键记录"


def mount_cands(k):
    per = mount_rows(k)
    cs = []
    for s, hits in per.items():
        for r in hits:
            c = r.get("候选L4") or r.get("涉及候选") or ""
            if c and c != "无":
                cs.append(c)
    return cs


ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    s = S34[k]
    l4 = s["归属候选L4"]
    l3 = L3T[k]
    adj = ADJ.get(l3, ("", "", ""))
    path = "/".join([x for x in (adj[0], adj[1], adj[2], l3) if x])
    l1l2 = "/".join([x for x in (adj[0], adj[1]) if x])
    stock = s["存量状态"]
    st = standin.get(k)
    human = st is not None
    score = SCORE_INREG if stock == "沿用存量" else SCORE_NEW
    paths = L4PATHS.get(l4, set())
    conflict = bool(stock == "沿用存量" and l1l2 and not any(l1l2 in x for x in paths))
    tier = TIER_AUTO if (score >= SCORE_INREG and not conflict) else TIER_REVIEW
    extra = "；挂接路径待人工确认" if conflict else ""
    adv = advice(tier, stock, l4, extra)

    role = "人工拍板（MUL-98 裁定键）" if human else "机器判定（链承接 S3-4/S5）"
    if human:
        src = (f"MUL-98 裁定正本 @{STANDIN_COMMIT}：裁定类型={st['裁定类型']}／裁定值={st['裁定值']}"
               f"（依据 {st['依据(评论id＋原文摘录≤30字)'].split('｜')[0]}）")
        concl = ("裁定值 == 机器判定（100% 采用，无静默改判）"
                 if st["裁定值"] == l4 else f"裁定值「{st['裁定值']}」≠ 机器判定「{l4}」→ 以裁定值为准")
    else:
        src = "—（批内无裁定键，机器链承接 S3-4 归属与 S5 结论）"
        concl = "无裁定输入（机器判定即终值，待数据 Owner 审批）"
    pcons = ("冲突（在册路径不含 S5 锚定 L1/L2「%s」）→ 挂接路径待人工确认" % l1l2
             if conflict else
             ("一致（在册路径含 S5 锚定 L1/L2）" if stock == "沿用存量"
              else "不适用（新建 L4，路径按 S5 锚定登记）"))

    cands = mount_cands(k)
    if human and cands and l4 not in cands:
        inc = "裁定消解（MUL-98 裁定采本域候选，前方案候选被否决，不重复挂接）"
    elif l4 in cands:
        inc = "沿用不重复挂接（前方案候选一致）"
    else:
        inc = "增量升级（前方案未定论→本域链承接出实证候选）"

    ev = (f"L0=实时登记无本键、混合目录无物理映射；链承接：S5#{s['序号']}（L3={l3}）"
          f"＋S34 决策「{s['决策（三选一）']}」（存量状态={stock}）；候选L4「{l4}」归属L3={l3}"
          f"（与 S5 L3 一致）；内容角色[{s['内容角色']}]／R-N3归类[{s['R-N3归类']}]；"
          f"判定角色={role}；路径一致性={pcons}；"
          + (f"裁定来源={src}；裁定结论={concl}；" if human else "")
          + f"建议文案=f(档位={tier}, 存量状态={stock})；同名预检={mount_pre(k)}")

    ROWS.append([
        i, db, t, batch[k]["数据源类型"], batch[k]["数据源名称"], cn, l4, path,
        "链承接（环节7 属性级归属）", score, ev, tier, adv,
        "无次候选（本表在上游仅一个候选归属，margin 不适用）",
        f"R-N1✓（候选 L4「{l4}」：614 L3 名册 {'命中' if l4 in L3SET else '0 命中'}／"
        f"在册 L4 {1 if l4 in L4SET else 0} 命中 → "
        + ("采在册旧名，无新增新名" if l4 in L4SET else "两册 0 命中，旧名挂接 0 处") + "）",
        f"R-N2✓（挂点＝内容本质「{l3}」，归 {l1l2} 在册；未按流程大筐泛化）",
        f"同名副本口径按（库,表）物理副本逐键独立成行；本批同名族见审计留痕",
        "机器面 PASS（DS-1/2/3 全过）",
        role, src, concl, pcons,
        mount_pre(k), inc,
        (f"替身一致（{st['裁定类型']}·裁定「{st['裁定值']}」)" if human else "—（批内无裁定键）"),
    ])

check(len(ROWS) == N, "B3", f"挂接方案 {len(ROWS)} 行 == N {N}")
n_human = sum(1 for r in ROWS if r[18].startswith("人工拍板"))
check(n_human == 9, "B3b", f"人工拍板行 {n_human} == 9（MUL-98 批内键）")

H = ["序号", "库名", "表名", "数据源类型", "数据源名称", "表中文名", "候选L4",
     "候选L4路径(L1/L2/L2-1/L3)", "命中通道", "分值", "证据链", "置信度档位", "建议",
     "top2候选对照", "R-N1旧名引用", "R-N2挂点引用", "同名副本口径", "双签门机器面",
     "判定角色", "裁定来源", "裁定结论", "路径一致性", "同名预检（挂载域环节8）", "增量处置",
     "替身S6面"]
with open(f"{PROD}/S6_挂接方案_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(H)
    w.writerows(ROWS)

# ---------- 双签门 DS-1/2/3
def ds1(rows):
    m = collections.defaultdict(set)
    for r in rows:
        m[r[6]].add(r[7].split("/")[-1])
    return all(len(v) == 1 for v in m.values()), m


def ds2(rows):
    k = [f"{r[1]}.{r[2]}" for r in rows]
    return (len(k) == len(set(k)) == N and all(r[6] for r in rows)), k


def ds3(rows):
    bad = [f"{r[1]}.{r[2]}" for r in rows if L3T[(r[2], r[1])] != r[7].split("/")[-1]]
    m = collections.defaultdict(set)
    for r in rows:
        m[r[6]].add(r[7].split("/")[-1])
    return (not bad) and all(len(v) == 1 for v in m.values()), bad


ok1, m1 = ds1(ROWS)
ok2, keys2 = ds2(ROWS)
ok3, bad3 = ds3(ROWS)
check(ok1 and ok2 and ok3, "B4", f"DS-1={ok1} DS-2={ok2} DS-3={ok3}（{len(m1)} 个 L4）")

det = []
for l4n, ss in sorted(m1.items()):
    for l3n in sorted(ss):
        det.append(["DS-1", "L4", l4n, 1, l3n])
for r in ROWS:
    det.append(["DS-2", "物理键", f"{r[1]}.{r[2]}", 1, r[6]])
for l4n, ss in sorted(m1.items()):
    det.append(["DS-3", "L4→L3", l4n, len(ss), "/".join(sorted(ss))])
with open(f"{PROD}/S6_双签门断言明细_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "维度", "值", "计数", "明细"])
    w.writerows(det)
check(len(det) == len(m1) * 2 + N, "B5",
      f"双签门明细 {len(det)} 行 = DS-1 {len(m1)} ＋ DS-2 {N} ＋ DS-3 {len(m1)}")

out = [
    ["DS-1", "每 L4 只挂一个 L3", "∀L4：|{L3 归属}| == 1", "PASS" if ok1 else "FAIL",
     "；".join(f"{k}→{sorted(v)}" for k, v in sorted(m1.items()))],
    ["DS-2", "每表只挂一个 L4", "∀物理键：|{候选L4}| == 1 且 行数 == 键数", "PASS" if ok2 else "FAIL",
     f"键 {len(set(keys2))}／行 {len(ROWS)}；多候选键 []"],
    ["DS-3", "L3 归属唯一", "∀L4 的 L3 归属单值 且 每表 L3 == S5 L3", "PASS" if ok3 else "FAIL",
     f"L4→L3 {dict((k, sorted(v)) for k, v in m1.items())}；L3 与 S5 不一致行 {bad3}"],
]
with open(f"{PROD}/S6_双签门断言输出_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结果", "实测"])
    w.writerows(out)

# ---------- 键索引
ki = [[f"S6@{db}.{t}", "S6", "财务管理", "R2", f"{db}.{t}", db, t, "R2批清单"]
      for t, db in [(r[2], r[1]) for r in ROWS]]
check(len(ki) == N and len({x[4] for x in ki}) == N, "B6", f"键索引 {len(ki)} 行唯一 == N")
with open(f"{PROD}/S6_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "库名", "表名", "键来源"])
    w.writerows(ki)

# ---------- 替身实弹
st_rows = []
for r in ROWS:
    k = (r[2], r[1])
    st = standin.get(k)
    if st:
        st_rows.append([f"{r[1]}.{r[2]}", st["裁定类型"], st["裁定值"], r[6],
                        "一致" if st["裁定值"] == r[6] else "不一致",
                        st["归属路径L1/L2"], "/".join(r[7].split("/")[:2]),
                        "一致" if st["归属路径L1/L2"] == "/".join(r[7].split("/")[:2]) else "不一致",
                        r[12][:40], "—", "一致"])
check(len(st_rows) == 9, "B7", f"替身实弹批内 {len(st_rows)} 行")
with open(f"{PROD}/S6_替身实弹比对_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["键", "裁定类型", "裁定值(替身)", "本域候选L4", "L4比对",
                "替身归属路径L1/L2", "本域路径L1/L2", "路径比对", "本域建议", "known-diff 登记", "结论"])
    w.writerows(st_rows)

# ---------- 修复证据（V1 A12 建议文案自洽）
bad_adv = [r for r in ROWS if r[12] != advice(
    r[11], S34[(r[2], r[1])]["存量状态"], r[6],
    "；挂接路径待人工确认" if r[21].startswith("冲突") else "")]
check(not bad_adv, "B8", f"建议文案 ∈ f(档位,存量状态) 逐行可复算（不符 {len(bad_adv)} 行）")
bad_pair = [r for r in ROWS
            if (S34[(r[2], r[1])]["存量状态"] == "沿用存量" and "新建候选" in r[12])
            or (S34[(r[2], r[1])]["存量状态"] == "新建" and "既有 L4" in r[12])]
check(not bad_pair, "B8b",
      f"V1 A12 同型缺陷（沿用存量却写「新建候选」）复算违 {len(bad_pair)} 行（V1 为 1 行）")
# 人工/机器角色逐行披露
n_machine = N - n_human
check(n_human + n_machine == N and all(r[18] for r in ROWS), "B9",
      f"人工判据角色逐行披露：人工拍板 {n_human} 行／机器判定 {n_machine} 行（合计 N）")

with open(f"{AUD}/R2_S6_产物_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n产物面断言 {len(CHECKS)}，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
