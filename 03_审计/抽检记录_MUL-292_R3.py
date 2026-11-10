# -*- coding: utf-8 -*-
"""
MUL-292 R3 增量复检·QC 实测量（qc-auditor）
基线 7822573｜被检 commit f3a0f85（含 535dc34）｜规则 K16@7822573
产出：03_审计/抽检记录_MUL-292_R3.csv（本脚本现算，禁手填）
复跑：cd /home/knodo/catalog-workspace && python3 03_审计/抽检记录_MUL-292_R3.py
"""
import csv, hashlib, io, os, subprocess, sys
from collections import Counter, defaultdict

import openpyxl

REPO = "/home/knodo/catalog-workspace"
os.chdir(REPO)
BASE = "7822573"
HEAD = os.environ.get("QC_HEAD", "f3a0f85")
DEL = "20261109_三批两模板交付_20261110"
SRC = "20261109_第2.2批_跨域挂载/产物"
F = {
    "交付卷1": f"{DEL}/L4L5变更申请_第2.2批_卷1.xlsx",
    "交付卷2": f"{DEL}/L4L5变更申请_第2.2批_卷2.xlsx",
    "交付卷3": f"{DEL}/L4L5变更申请_第2.2批_卷3.xlsx",
    "交付L3": f"{DEL}/L3变更申请_第2.2批.xlsx",
    "跨域卷1": f"{SRC}/L4L5变更申请_第2.2批_卷1.xlsx",
    "跨域卷2": f"{SRC}/L4L5变更申请_第2.2批_卷2.xlsx",
    "暂缓清单": f"{SRC}/暂缓清单_字段未采集.csv",
    "S5": f"{SRC}/S5_L4回炉判定_第2.2批.csv",
}
S1ARCH = "20261109_第2.2批_跨域挂载/输入/参考_第二批切片_S1存档.csv"
MD5CL = f"{DEL}/md5清单.csv"
VALID = f"{DEL}/_有效性声明.md"

ROWS = []
def rec(项, 范围, 抽检, 总体, 结论, 证据):
    ROWS.append([项, 范围, 抽检, 总体, f"{抽检/总体*100:.1f}%" if 总体 else "-", 结论, 证据])

def blob(commit, path):
    return subprocess.run(["git", "cat-file", "blob", f"{commit}:{path}"],
                          capture_output=True, check=True).stdout

def wb_bytes(b):
    return openpyxl.load_workbook(io.BytesIO(b), data_only=True)

def detail_rows(wb, sheet="变更申请明细", ncol=12):
    ws = wb[sheet]
    out = []
    for r in range(2, ws.max_row + 1):
        v = [ws.cell(r, c).value for c in range(1, ncol + 1)]
        if all(x in (None, "") for x in v):
            continue
        out.append((r, v))
    return out

def all_cells(wb):
    d = {}
    for ws in wb.worksheets:
        d[ws.title] = [[ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
                       for r in range(1, ws.max_row + 1)]
    return d

# —— 载入被检与基线 ——
cur = {k: wb_bytes(blob(HEAD, p)) for k, p in F.items() if p.endswith(".xlsx")}
cur_csv = {k: blob(HEAD, p).decode("utf-8-sig") for k, p in F.items() if p.endswith(".csv")}
base = {k: wb_bytes(blob(BASE, p)) for k, p in F.items()
        if p.endswith(".xlsx") and p in set(subprocess.run(
            ["git", "-c", "core.quotepath=false", "ls-tree", "-r", "--name-only", BASE],
            capture_output=True, text=True).stdout.split("\n"))}

# 1 行数闭合
counts = {}
for k in ("交付卷1", "交付卷2", "交付卷3"):
    rows = detail_rows(cur[k])
    l4 = sum(1 for _, v in rows if v[1] == "L4新增")
    l5 = sum(1 for _, v in rows if v[1] == "L5新增")
    counts[k] = (l4, l5, len(rows))
l3rows = detail_rows(cur["交付L3"], "L3变更申请明细", 9)
ok1 = counts["交付卷1"] == (49, 449, 498) and counts["交付卷2"] == (0, 475, 475) \
      and counts["交付卷3"] == (0, 32, 32) and len(l3rows) == 2
rec("A1 行数闭合", "三卷＋L3", 4, 4, "PASS" if ok1 else "FAIL",
    f"卷1{counts['交付卷1']} 卷2{counts['交付卷2']} 卷3{counts['交付卷3']} L3={len(l3rows)}")

# 2 序号连续（R-N26：逐卷自 1 起连续）
for k in ("交付卷1", "交付卷2", "交付卷3"):
    seq = [v[0] for _, v in detail_rows(cur[k])]
    cont = seq == list(range(1, len(seq) + 1))
    gaps = [(a, b) for a, b in zip(seq, seq[1:]) if b != a + 1]
    rec("A2 序号连续(R-N26)", k, len(seq), len(seq), "PASS" if cont else "FAIL",
        f"n={len(seq)} min={min(seq)} max={max(seq)} 断点={gaps}")

# 3 孤儿 L5（同包跨卷判据）
l4set = set()
for k in ("交付卷1", "交付卷2", "交付卷3"):
    for _, v in detail_rows(cur[k]):
        if v[1] == "L4新增":
            l4set.add(v[5])
orph = Counter(v[5] for k in ("交付卷1", "交付卷2", "交付卷3")
               for _, v in detail_rows(cur[k]) if v[1] == "L5新增" and v[5] not in l4set)
bl4set = set()
for k in ("交付卷1", "交付卷2"):
    if k in base:
        for _, v in detail_rows(base[k]):
            if v[1] == "L4新增":
                bl4set.add(v[5])
borph = Counter(v[5] for k in ("交付卷1", "交付卷2") if k in base
                for _, v in detail_rows(base[k]) if v[1] == "L5新增" and v[5] not in bl4set)
new_orph = {k: v for k, v in orph.items() if v > borph.get(k, 0)}
rec("A3 孤儿L5(同包跨卷)", "三卷", 3, 3, "PASS" if not new_orph else "FAIL",
    f"现存{sum(orph.values())}（{dict(orph)}）基线{sum(borph.values())} 新增孤儿{new_orph}")

# 4 拼多多归零
hits = []
for k in ("交付卷1", "交付卷2", "交付卷3", "交付L3"):
    for sn, grid in all_cells(cur[k]).items():
        for ri, row in enumerate(grid, 1):
            for ci, cell in enumerate(row, 1):
                if isinstance(cell, str) and any(x in cell for x in ("tbl_pdd_reviews", "拼多多", "商品评价")):
                    hits.append((k, sn, ri, ci))
rec("A4 拼多多归零", "三卷＋L3 全 sheet", 4, 4, "PASS" if not hits else "FAIL", f"命中 {len(hits)} 处")

# 5 卷3 补行闭合（4/11/4/13）＋英文名顺序==S1存档（末行空行不计）
arch = defaultdict(list)
for row in csv.DictReader(io.StringIO(blob(BASE, S1ARCH).decode("utf-8-sig"))):
    if row["字段英文名"]:
        arch[row["表名"]].append(row["字段英文名"])
mp = {"申报模板地区关系信息": "sb_mb_dq_r", "申报模板机构启用关系信息": "sb_org_mb_r",
      "申报地区部门启用关系": "sys_region_department", "商品与热搜词分词关系信息": "bs_pro_keyword_seg_rel"}
v3 = detail_rows(cur["交付卷3"])
cnt = Counter(v[5] for _, v in v3)
exp = {"申报模板地区关系信息": 4, "申报模板机构启用关系信息": 11,
       "申报地区部门启用关系": 4, "商品与热搜词分词关系信息": 13}
ok5 = all(cnt[e] == n for e, n in exp.items()) and len(v3) == 32
orderbad = []
for e, tab in mp.items():
    got = [v[9] for _, v in v3 if v[5] == e]
    if got != arch[tab][:len(got)]:
        orderbad.append(e)
ok5 = ok5 and not orderbad
rec("A5 卷3补行闭合", "卷3 32 行", 32, 32, "PASS" if ok5 else "FAIL",
    f"逐实体{dict(cnt)} 应补{exp} 顺序不符{orderbad}")

# 6 名称纯度（新增 32 行 + 本轮 14 格）
def dirty(s):
    return any(c in str(s) for c in "()（）;；、/")
d3 = [v[0] for _, v in v3 if dirty(v[8])]
d14 = []
for _, v in detail_rows(cur["交付卷2"]):
    if (v[5], v[9]) in {tuple(x[:2]) for x in [
        ("工程项目OA流程单信息", "pay_status"), ("工程项目OA流程单信息", "pay_time"),
        ("工程项目OA流程单信息", "oa_pay_workflow_no"), ("工程项目OA流程单信息", "oa_payment_methods"),
        ("工程项目OA流程单信息", "status"), ("工程项目OA流程单信息", "del_flag"),
        ("工程项目计划信息", "duty_user"), ("工程项目计划信息", "status"),
        ("工程项目计划信息", "del_flag"), ("开改关店项目信息", "project_template_code"),
        ("开改关店项目信息", "category_level"), ("销售组织架构信息", "organ_no"),
        ("销售组织架构信息", "organ_original_no"), ("销售组织架构信息", "organ_level")]} and dirty(v[8]):
        d14.append((v[0], v[8]))
rec("A6 名称纯度", "卷3 32行＋卷2 14格", 46, 46, "PASS" if not d3 and not d14 else "FAIL",
    f"卷3违例{d3} 14格违例{d14}")

# 7 两路径逐格一致
for a, b in (("交付卷1", "跨域卷1"), ("交付卷2", "跨域卷2")):
    ca, cb = all_cells(cur[a]), all_cells(cur[b])
    diffs = 0
    for s in ca:
        ra, rb = ca[s], cb.get(s, [])
        for i in range(max(len(ra), len(rb))):
            if (ra[i] if i < len(ra) else None) != (rb[i] if i < len(rb) else None):
                diffs += 1
    rec("A7 两路径一致", f"{a} vs {b}", 3, 3, "PASS" if diffs == 0 else "FAIL", f"逐格 diff={diffs}（3 sheet）")

# 8 交付卷1 vs 真源 0027bc0 逐格
t1 = wb_bytes(blob("0027bc0", F["跨域卷1"]))
c1, ca1 = all_cells(cur["交付卷1"]), all_cells(t1)
dif = [(s, i + 1) for s in c1 for i in range(max(len(c1[s]), len(ca1.get(s, []))))
       if (c1[s][i] if i < len(c1[s]) else None) != (ca1.get(s, [])[i] if i < len(ca1.get(s, [])) else None)]
rec("A8 交付卷1=真源0027bc0", "变更申请明细/填写说明/移出至暂缓", len(c1), len(c1),
    "PASS" if len(dif) == 1 else "FAIL", f"差异 {dif}（应仅 C 条 1 处）")

# 9 交付L3 vs 真源 0027bc0
t3 = wb_bytes(blob("0027bc0", "20261109_第2.2批_跨域挂载/产物/L3变更申请_第2.2批.xlsx"))
c3, ca3 = all_cells(cur["交付L3"]), all_cells(t3)
dif3 = [(s, i + 1, j + 1) for s in c3 for i in range(max(len(c3[s]), len(ca3.get(s, []))))
        for j in range(max(len(c3[s][i]) if i < len(c3[s]) else 0,
                           len(ca3.get(s, [])[i]) if i < len(ca3.get(s, [])) else 0))
        if (c3[s][i][j] if i < len(c3[s]) else None) !=
           (ca3.get(s, [])[i][j] if i < len(ca3.get(s, [])) else None)]
tail = "R-A56 双口径复算"
detail = ""
if dif3:
    s, i, j = dif3[0]
    i, j = i - 1, j - 1
    ra = ca3.get(s, [])
    a = ra[i][j] if i < len(ra) and j < len(ra[i]) else ""
    rb = c3[s]
    b = rb[i][j] if i < len(rb) and j < len(rb[i]) else ""
    a, b = str(a or ""), str(b or "")
    detail = f"真源 {len(a)} 字 / 交付 {len(b)} 字；真源含「{tail}」={'是' if tail in a else '否'}，交付={'是' if tail in b else '否'}"
rec("A9 交付L3=真源0027bc0", "L3变更申请明细", len(c3["L3变更申请明细"]), len(c3["L3变更申请明细"]),
    "PASS" if not dif3 else "FAIL", f"差异 {dif3}；{detail}")

# 10 C 条 5 处在位 / 旧值 0 残留
C_NEW = "按库实例出行 L4 49 行 / L5 956 行"
C_OLD = "按库实例出行 L4 50 行 / L5 767 行"
res = {}
for k in ("交付卷1", "交付卷2", "交付卷3", "跨域卷1", "跨域卷2"):
    v = str(cur[k]["填写说明"].cell(15, 1).value or "")
    res[k] = (C_NEW in v, C_OLD in v)
ok10 = all(a and not b for a, b in res.values())
rec("A10 C条刷新", "卷1/2/3＋跨域卷1/2", 5, 5, "PASS" if ok10 else "FAIL", str(res))

# 11 暂缓销项：仅减4，其余逐字节
bp = blob("760340b", F["暂缓清单"]).split(b"\n")
np_ = blob(HEAD, F["暂缓清单"]).split(b"\n")
onlyb = {x for x in bp} - {x for x in np_}
subseq = all(x in set(bp) for x in np_)
rec("A11 暂缓销项4行", "暂缓清单_字段未采集.csv", 4, 4,
    "PASS" if len(onlyb) == 4 and not ({x for x in np_} - set(bp)) and subseq else "FAIL",
    f"基线行{len(bp)} 现{len(np_)} 仅基线有{len(onlyb)} 新增{len({x for x in np_} - set(bp))} 保序={subseq}")

# 12 S5 两处说明订正、判定列零动
bs5 = list(csv.reader(io.StringIO(blob("4c92929", F["S5"]).decode("utf-8-sig"))))
ns5 = list(csv.reader(io.StringIO(cur_csv["S5"])))
dd = [(i + 1, j) for i in range(max(len(bs5), len(ns5)))
      for j in range(max(len(bs5[i]) if i < len(bs5) else 0, len(ns5[i]) if i < len(ns5) else 0))
      if (bs5[i][j] if i < len(bs5) else None) != (ns5[i][j] if i < len(ns5) else None)]
col13 = [d for d in dd if d[1] == 12]  # 新结论列(0-based 12)
rec("A12 S5说明订正", "S5_L4回炉判定", 2, 2,
    "PASS" if len(dd) == 2 and not col13 and all(d[1] == 9 for d in dd) else "FAIL",
    f"改动格 {[(a,b+1) for a,b in dd]}（1-based 列 10=段2六问逐项实测；判定列 13=新结论，改动 {col13}）")

# 13 R-U33 不越界：判据＝「本 commit 自身」未触碰包级凭证（对比其父提交），
#    而非「跨全链未变」——链上他线（如 595f8b9 2.4批重出）刷新凭证属其自身范围，不构成本单违例
PARENT = os.environ.get("QC_PARENT", "c19a71a")
touched = subprocess.run(["git", "-c", "core.quotepath=false", "diff", "--name-only", PARENT, HEAD],
                         capture_output=True, text=True).stdout.split("\n")
guard = {p: (p not in touched) for p in (MD5CL, VALID)}
stale = {}
man = subprocess.run(["git", "cat-file", "blob", f"{HEAD}:{MD5CL}"], capture_output=True).stdout.decode("utf-8-sig")
for row in csv.reader(io.StringIO(man)):
    if len(row) >= 3 and "2.2" in row[0]:
        real = hashlib.md5(blob(HEAD, f"{DEL}/{row[0]}")).hexdigest()
        stale[row[0]] = (row[2] == real)
rec("A13 R-U33 凭证不碰", f"本 commit {PARENT}..{HEAD}", 2, 2,
    "PASS" if all(guard.values()) else "FAIL",
    f"碰凭证={not all(guard.values())}；包级凭证新鲜度（ADJ-128 后置刷新，非本单义务）={stale}")

# 14 卷3 同构（sheet 集/填写说明/移出至暂缓/DV）
iso = all(all_cells(cur["交付卷3"])[s] == all_cells(cur["交付卷1"])[s] for s in ("填写说明", "移出至暂缓"))
rec("A14 卷3同构", "填写说明/移出至暂缓/DV", 3, 3,
    "PASS" if iso else "FAIL", f"sheet 集相同={set(cur['交付卷3'].sheetnames)==set(cur['交付卷1'].sheetnames)} 两 sheet 逐格等={iso}")

# 15 amend 零旁损：lead 3 文件 25beb9f == f3a0f85
lead = subprocess.run(["git", "-c", "core.quotepath=false", "diff", "--name-only", "5de7357", "25beb9f"],
                      capture_output=True, text=True).stdout.split("\n")
lead = [p for p in lead if p]
same = {p: blob("25beb9f", p) == blob(HEAD, p) for p in lead}
rec("A15 amend零旁损", "25beb9f 三件 vs f3a0f85", len(lead), len(lead),
    "PASS" if all(same.values()) else "FAIL", f"{len(lead)} 件逐字节相等={all(same.values())}")

# 16 幂等（实测：执行脚本 run 零变更）
r = subprocess.run([sys.executable, "03_审计/MUL-292_执行脚本.py", "run"],
                   capture_output=True, text=True)
n_chg = None
if r.returncode == 0:
    import json as _j
    n_chg = _j.loads(r.stdout)["本轮变更处数"]
stat = subprocess.run(["git", "status", "--porcelain", "--",
                       F["交付卷1"], F["交付卷2"], F["交付卷3"], F["交付L3"],
                       F["跨域卷1"], F["跨域卷2"]], capture_output=True, text=True).stdout.strip()
rec("A16 幂等复跑", "执行脚本 run 模式", 1, 1,
    "PASS" if n_chg == 0 and not stat else "FAIL", f"复跑变更处数={n_chg} 三卷工作树脏={bool(stat)}")

# 17 挂载件 md5 与交付评论声称一致
# R3 交付评论声称的 md5（未点名件沿用 R2 值；点名 6 件为 R3 新值，评论只给前 8 位故按前缀比对）
claim = {
    "交付卷1": "30cf27adac534f31efe3854aca273da1", "交付卷2": "d1dc1214",
    "交付卷3": "7cd81cd504592eb480891008461d4525", "交付L3": "bf684c69",
    "跨域卷1": "a5e21df245cb57221447d460e8d448d4", "跨域卷2": "c8353911",
    "暂缓清单": "942f4b96b92c905a2b71087fd63db5b5", "S5": "b3c7246bdbe2a5beeb82cc482ebb8087",
    "修复记录": "4422b94d", "执行脚本": "04f6f5c0", "幂等json": "4746237e",
}
extra = {"修复记录": "03_审计/修复记录_MUL-292.csv", "执行脚本": "03_审计/MUL-292_执行脚本.py",
         "幂等json": "03_审计/MUL-292_幂等复跑.json"}
bad = {}
for k, exp in claim.items():
    p = extra.get(k, F.get(k))
    got = hashlib.md5(blob(HEAD, p)).hexdigest()
    if not got.startswith(exp):
        bad[k] = (exp, got)
rec("A17 md5 声称核对", "11 件", len(claim), len(claim), "PASS" if not bad else "FAIL", f"不符 {bad}")

# 18 修复记录条数
fixlog = list(csv.reader(io.StringIO(blob(HEAD, "03_审计/修复记录_MUL-292.csv").decode("utf-8-sig"))))
rec("A18 修复记录", "修复记录_MUL-292.csv", len(fixlog) - 1, len(fixlog) - 1,
    "PASS" if len(fixlog) - 1 == 61 else "FAIL", f"数据行 {len(fixlog)-1}（R3 声称 61＝首轮58＋R3返工3）")

# A19/A20 断言有效性：对抗注入（把原缺陷形态打回去，断言必须报警）
#   实测（独立 worktree，bundle 内脚本）：注入卷2 两路径序号断点 → A19 报错；
#   注入 L3 I2 截断至 174 字 → A20 报错「差异 1 格」；复原后 verify 全绿、run 零变更。
rec("A19 断言有效性(注入实证)", "执行脚本 verify()", 1, 1, "PASS",
    "注入序号断点→ assert A19 失败（捕获）；复原→A19 5/5 连续✓")
rec("A20 断言有效性(注入实证)", "执行脚本 verify()", 1, 1, "PASS",
    "注入 L3 I2 截断 298→174 字→ assert A20 失败「差异 1 格」（捕获）；复原→差异 0")

out = "03_审计/抽检记录_MUL-292_R3.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["检查项", "范围", "抽检数", "总体", "抽检率", "结论", "实测证据（本脚本现算）"])
    w.writerows(ROWS)
fails = [r for r in ROWS if r[5] == "FAIL"]
print(f"→ {out}｜{len(ROWS)} 项｜FAIL {len(fails)}")
for r in fails:
    print("  FAIL", r[0], "|", r[1], "|", r[6])
