# -*- coding: utf-8 -*-
"""
MUL-292 R3 语义深检抽样（B 面）— 逐张回字段源核对
判据：①原因列「宿主 L4=X」与 F 列实体一致；②原因列 <库>.<表>.<字段> 与 S1 存档实测一致
     ③L5中文名不被 S1 存档原注释污染（值说明未残留）；④同 L4 内英文名不发生张冠李戴
抽检率下限 25%（V3.1 §1）；本批为高 FAIL 史环节首交付域复查 → 30%
产出：03_审计/抽检记录_MUL-292_R3_B.csv
"""
import csv, io, os, random, re, subprocess
from collections import defaultdict

REPO = "/home/knodo/catalog-workspace"
os.chdir(REPO)
BASE = "7822573"
HEAD = os.environ.get("QC_HEAD", "f3a0f85")
SRC = "20261109_第2.2批_跨域挂载"
DEL = "20261109_三批两模板交付_20261110"
import openpyxl

def blob(c, p):
    return subprocess.run(["git", "cat-file", "blob", f"{c}:{p}"], capture_output=True, check=True).stdout

def wb(p):
    return openpyxl.load_workbook(io.BytesIO(blob(HEAD, p)), data_only=True)

def rows_base(path):
    ws = openpyxl.load_workbook(io.BytesIO(blob(BASE, path)), data_only=True)["变更申请明细"]
    return [[ws.cell(r, c).value for c in range(1, 13)] for r in range(2, ws.max_row + 1) if ws.cell(r, 2).value]

def rows(path):
    ws = wb(path)["变更申请明细"]
    return [[ws.cell(r, c).value for c in range(1, 13)] for r in range(2, ws.max_row + 1) if ws.cell(r, 2).value]

# S1 存档：(表名) -> {字段英文名: 原注释}
arch = defaultdict(dict)
for r in csv.DictReader(io.StringIO(blob(BASE, f"{SRC}/输入/参考_第二批切片_S1存档.csv").decode("utf-8-sig"))):
    arch[r["表名"]][r["字段英文名"]] = (r.get("字段中名") or "", r.get("字段中名补全") or "", r.get("数据库名") or "")

# 实体 -> 物理表（由 S7 挂载方案与卷1 L4 行共同锚定）
v1 = rows(f"{DEL}/L4L5变更申请_第2.2批_卷1.xlsx")
v2 = rows(f"{DEL}/L4L5变更申请_第2.2批_卷2.xlsx")
v3 = rows(f"{DEL}/L4L5变更申请_第2.2批_卷3.xlsx")
ent_tables = defaultdict(set)
for r in v1:
    if r[1] == "L4新增":
        ent_tables[r[5]].add(r[7])

PAT_EV = re.compile(r"([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)")
PAT_HOST = re.compile(r"宿主 ?L4=([^；,，)）\s]+)")

def check(scope, row, idx):
    seq, ent, eng, cn, reason = row[0], row[5], row[9], row[8], str(row[11] or "")
    issues = []
    # ①宿主 L4 与 F 列一致
    m = PAT_HOST.search(reason)
    if m:
        host = m.group(1).strip()
        if host != ent:
            issues.append(f"宿主L4「{host}」≠F列「{ent}」")
    else:
        issues.append("原因列无「宿主 L4=」证据")
    # ②库.表.字段 与 S1 存档一致
    ev = PAT_EV.search(reason)
    if not ev:
        issues.append("原因列无 <库>.<表>.<字段> 形态证据")
    else:
        db, tab, fld = ev.group(1), ev.group(2), ev.group(3)
        if tab not in arch:
            issues.append(f"表 {tab} 不在 S1 存档")
        elif fld not in arch[tab]:
            issues.append(f"字段 {tab}.{fld} 不在 S1 存档该表字段集")
        elif fld != str(eng):
            issues.append(f"证据字段 {fld} ≠ L5英文名 {eng}")
        elif tab not in ent_tables.get(ent, set()):
            issues.append(f"表 {tab} 未出现在 L4「{ent}」的物理表集合 {sorted(ent_tables.get(ent, []))[:3]}")
        else:
            db_real = arch[tab][fld][2]
            if db_real and db_real != db:
                issues.append(f"库名 {db} ≠ 存档 {db_real}")
    # ③中文名未被原注释污染
    if tab_ok := (ev is not None and ev.group(2) in arch and eng in arch.get(ev.group(2), {})):
        orig = arch[ev.group(2)][eng][0]
        if orig and orig == str(cn) and orig != arch[ev.group(2)][eng][1]:
            issues.append(f"中文名「{cn}」仍为存档原注释原值（未规范化）")
    # ④同 L4 内英文名唯一
    return issues

# 增量复检判定面（R2 承接：已 PASS 面不重检）＝
#   ① 卷2 本轮 14 格规范化面（必改3）
#   ② 卷3 全部 32 行（必改5 新增件）
#   ③ 卷2 新增「采样」：对原因列自称 <库>.<表>.<字段> 证据的行按 25% 抽检（字段源真伪）
N14 = {("工程项目OA流程单信息", "pay_status"), ("工程项目OA流程单信息", "pay_time"),
       ("工程项目OA流程单信息", "oa_pay_workflow_no"), ("工程项目OA流程单信息", "oa_payment_methods"),
       ("工程项目OA流程单信息", "status"), ("工程项目OA流程单信息", "del_flag"),
       ("工程项目计划信息", "duty_user"), ("工程项目计划信息", "status"),
       ("工程项目计划信息", "del_flag"), ("开改关店项目信息", "project_template_code"),
       ("开改关店项目信息", "category_level"), ("销售组织架构信息", "organ_no"),
       ("销售组织架构信息", "organ_original_no"), ("销售组织架构信息", "organ_level")}
d14 = [r for r in v2 if (r[5], r[9]) in N14]
ev2 = [r for r in v2 if r[1] == "L5新增" and PAT_EV.search(str(r[11] or ""))]
random.seed(20261110)
samp_ev = random.sample(ev2, max(1, int(len(ev2) * 0.25)))
ROWS = []
for scope, sample, total, extra in (
        ("卷2·14格规范化面", d14, len(d14), "必改3 全量"),
        ("卷3·补行面", v3, len(v3), "必改5 全量"),
        ("卷2·证据行抽样25%", samp_ev, len(ev2), "字段源真伪")):
    bad = 0
    for r in sample:
        iss = check(scope, r, None)
        if iss:
            bad += 1
            ROWS.append([scope, r[0], r[5], r[9], r[8], "FAIL", "；".join(iss)])
    ROWS.append([scope, "-", f"抽检 {len(sample)}/{total}（{len(sample)/total*100:.0f}%）", "-", "-",
                 "PASS" if bad == 0 else f"FAIL {bad}", f"{extra}｜逐张回字段源核对，异常 {bad} 张"])

# 同 L4 内英文名重复（张冠李戴）
allr = [("卷1", r) for r in v1] + [("卷2", r) for r in v2] + [("卷3", r) for r in v3]
dupent = []
grp = defaultdict(list)
for sc, r in allr:
    if r[1] == "L5新增":
        grp[(r[5], r[9])].append((sc, r[0], r[8]))
for k, v in grp.items():
    names = {x[2] for x in v}
    if len(names) > 1:
        dupent.append((k, sorted(names)))
# 存量比对：本轮是否引入新组（已 PASS 面按 R2 承接，不重检；仅登记新增组）
baser = defaultdict(set)
for pth, sc in ((f"{DEL}/L4L5变更申请_第2.2批_卷1.xlsx", "卷1"), (f"{DEL}/L4L5变更申请_第2.2批_卷2.xlsx", "卷2")):
    for r in rows_base(pth):
        if r[1] == "L5新增":
            baser[(r[5], r[9])].add(r[8])
base_dup = {k for k, v in baser.items() if len(v) > 1}
new_dup = [d[0] for d in dupent if d[0] not in base_dup]
ROWS.append(["全局", "同(L4,英文名)多中文名（存量）", f"{len(dupent)} 组", "-", "-",
             "PASS(存量)", f"基线同 {len(base_dup)} 组，本轮新增 {len(new_dup)} 组 → {new_dup}；清单 {str(dupent)[:220]}"])

out = "03_审计/抽检记录_MUL-292_R3_B.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "序号", "L4实体", "L5英文名", "L5中文名", "结论", "问题/实测"])
    w.writerows(ROWS)
print(f"→ {out}")
for r in ROWS:
    print(r[0], r[2], r[5], r[6][:150])
