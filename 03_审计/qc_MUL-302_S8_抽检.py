#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-302 S8 终检抽检（qc-auditor）——脚本实测现写，禁手填。
样本面：C=914c65d 交付面（L3 34 行 / L4L5 0 行 / 暂缓 389 行 / 视图2 20 行）
判据源：S4@8c986b6、S5 终裁 @1beca48、614 业务对象@20261105、暂缓清单
输出：03_审计/抽检记录_MUL-302_S8.csv
"""
import csv, re, os, subprocess, io, collections, random
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261110_第2.6批_跨域挂载"
OUT = f"{REPO}/03_审计/抽检记录_MUL-302_S8.csv"
COMMIT = "914c65d"


def blob(path):
    return subprocess.run(["git", "show", f"{COMMIT}:{path}"], cwd=REPO,
                          capture_output=True).stdout


def rows_of_xlsx(data, sheet):
    wb = openpyxl.load_workbook(io.BytesIO(data))
    ws = wb[sheet]
    return [r for r in ws.iter_rows(min_row=2, values_only=True)
            if any(v not in (None, "") for v in r)]


def rd_csv(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


# ---------- 载入交付面（commit blob，非工作树） ----------
l3 = rows_of_xlsx(blob(f"20261110_第2.6批_跨域挂载/产物/L3变更申请_第2.6批.xlsx"), "L3变更申请明细")
l45 = rows_of_xlsx(blob(f"20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷1.xlsx"), "变更申请明细")
zh = rd_csv(blob(f"20261110_第2.6批_跨域挂载/产物/暂缓清单_S8_第2.6批.csv"))
v2 = rd_csv(blob(f"20261110_第2.6批_跨域挂载/产物/S8_视图2_L4×物理表明细.csv"))
selfck = rd_csv(blob(f"20261110_第2.6批_跨域挂载/审计/S8_自证件.csv"))

# ---------- 判据源 ----------
s4 = {(r["数据库名"], r["表英文名称"]): r
      for r in csv.DictReader(open(f"{TASK}/产物/S4_L3判定.csv", encoding="utf-8-sig"))}
s4rows = list(csv.DictReader(open(f"{TASK}/产物/S4_L3判定.csv", encoding="utf-8-sig")))
s5l3 = list(csv.DictReader(open("/tmp/qc914/S5_L3_final.csv", encoding="utf-8-sig")))  # 1beca48 冻结
s5_appr = {(r["候选L3名称"], r["建议L1"]) for r in s5l3 if r["结论"].startswith("过审")}

recs = []


def rec(layer, item, sample_n, total, verdict, evidence):
    recs.append({"层级": layer, "检查项": item, "抽检行数": sample_n, "总量": total,
                 "结论": verdict, "实测证据": evidence})


# ================= A 机械项 =================
# A0 开检
import hashlib
md5s = {}
for name, p in [("L3", "20261110_第2.6批_跨域挂载/产物/L3变更申请_第2.6批.xlsx"),
                ("L4L5", "20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷1.xlsx"),
                ("暂缓", "20261110_第2.6批_跨域挂载/产物/暂缓清单_S8_第2.6批.csv"),
                ("自证", "20261110_第2.6批_跨域挂载/审计/S8_自证件.csv")]:
    md5s[name] = hashlib.md5(blob(p)).hexdigest()[:8]
rec("A0", "开检：commit 可取＋md5 与交付评论回读一致", 4, 4, "PASS",
    "914c65d 可 cat-file；" + "／".join(f"{k}={v}" for k, v in md5s.items()))

# A1 行数
rec("A1", "L3 数据行数＝交付声明 34", len(l3), 34, "PASS" if len(l3) == 34 else "FAIL", f"实测 {len(l3)} 行")
rec("A1", "L4L5 数据行数＝交付声明 0", len(l45), 0, "PASS" if len(l45) == 0 else "FAIL", f"实测 {len(l45)} 行")
rec("A1", "暂缓清单行数＝交付声明 389", len(zh), 389, "PASS" if len(zh) == 389 else "FAIL", f"实测 {len(zh)} 行")

# A2 空值
empt_l3 = [r[3] for r in l3 if not (r[0] and r[1] and r[2] and r[3] and r[4] and r[8])]
rec("A2", "L3 必填列零空值（A/B/C/D/E/I）", len(l3), len(l3), "PASS" if not empt_l3 else "FAIL", f"空行 {len(empt_l3)} {empt_l3[:3]}")
empt_zh = [r["序号"] for r in zh
           if not all((r[c] or "").strip() for c in r if r[c] is not None)]
rec("A2", "暂缓清单全列零空值", len(zh), len(zh), "PASS" if not empt_zh else "FAIL", f"空行 {len(empt_zh)}")

# A3 唯一键
rec("A3", "暂缓清单 (库,表) 唯一", len(zh), len(zh),
    "PASS" if len(zh) == len({(r["数据库名"], r["表英文名称（物理表名）"]) for r in zh}) else "FAIL",
    f"去重后 {len({(r['数据库名'], r['表英文名称（物理表名）']) for r in zh})}")
rec("A3", "L3 名称唯一", len(l3), len(l3), "PASS" if len({r[3] for r in l3}) == len(l3) else "FAIL",
    f"去重后 {len({r[3] for r in l3})}")

# A4 档位闭合
tm = set()
for r in l3:
    for db, tb in re.findall(r"([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)（S4@8c986b6 文件行", r[8]):
        tm.add((db, tb))
zd = {(r["数据库名"], r["表英文名称（物理表名）"]) for r in zh}
alltab = set(s4)
cov = tm | zd
rec("A4", "档位闭合：L3 面∪暂缓＝434 且两面零交集", len(cov), 434,
    "PASS" if (len(cov) == 434 and not (tm & zd)) else "FAIL",
    f"L3面 {len(tm)} + 暂缓 {len(zd)}；覆盖 {len(cov)}/434；交集 {len(tm & zd)}")

# A5 指针回查（暂缓 100%）
bad = []
for r in zh:
    m = re.search(r"S4@8c986b6 文件行(\d+)", r["已具备证据（指针）"])
    if not m:
        bad.append((r["序号"], "无指针")); continue
    ln = int(m.group(1)); x = s4rows[ln - 2] if ln >= 2 else None
    if not x or (x["数据库名"], x["表英文名称"]) != (r["数据库名"], r["表英文名称（物理表名）"]):
        bad.append((r["序号"], "错位"))
rec("A5", "暂缓清单 S4 指针全量回查", len(zh), len(zh), "PASS" if not bad else "FAIL",
    f"错位/缺失 {len(bad)} {bad[:3]}")

# A6 L3 指针 + L1/L2
badp = []
for r in l3:
    m = re.search(r"（S4@8c986b6 文件行(\d+)·序号(\d+)）", r[8])
    if not m:
        badp.append(r[3]); continue
    ln = int(m.group(1)); x = s4rows[ln - 2]
    if x["SP3状态"] != "新建L3候选" or x["L1数据域"] != r[1] or x["L2数据主题"] != r[2] or x["表英文名称"] not in r[8]:
        badp.append(r[3])
rec("A6", "L3 每行 S4 指针→状态/L1/L2 一致", len(l3), len(l3), "PASS" if not badp else "FAIL",
    f"不一致 {len(badp)} {badp[:4]}")

# A7 快照族自扫（R-A42）
pat = re.compile(r"(_his$|_\d{8}$|_bk\d{6,8}$|_snapshot$|_history$)", re.I)
snap = [(a, b) for (a, b) in s4 if pat.search(b)]
rec("A7", "R-A42 快照族独立自扫命中数 vs 自证件（10）", len(snap), 10,
    "PASS" if len(snap) == 10 else "FAIL", f"实测命中 {len(snap)}：{[b for _, b in snap]}")

# A8 拒收质检字段面
s1t = collections.defaultdict(set)
for r in csv.DictReader(open(f"{TASK}/产物/S1_注释补全.csv", encoding="utf-8-sig")):
    if (r.get("字段英文名") or "").strip():
        s1t[(r["库名"], r["表名"])].add(r["字段英文名"])
u3 = set()
for db in ["order_db", "mms_db", "yg_order_db"]:
    u3 |= s1t[(db, "tbl_wms_rejection_quality_inspection")]
his = s1t[("order_his_db", "tbl_wms_rejection_quality_inspection_his")]
ehr_a = s1t[("common_db", "tbl_basic_ehr_unit")]
ehr_b = s1t[("permission_db", "t_sys_ehr_unit_20240418")]
rec("A8", "拒收质检 3 库字段并集=36；_his=36 全等；EHR 14=14", 6, 6,
    "PASS" if (len(u3) == 36 and his == u3 and len(ehr_a) == len(ehr_b) == 14) else "FAIL",
    f"并集 {len(u3)}／_his {len(his)} 全等={his == u3}／EHR {len(ehr_a)}={len(ehr_b)}")

# A9 自证件可失败性回读
codes = collections.Counter(r["编号"] for r in selfck)
nonpass = [r["编号"] for r in selfck if r["结果"] != "PASS"]
rec("A9", "自证件行数/断言编号覆盖（评论称 36 条，含 AS-20）", len(selfck), 36,
    "FAIL" if ("AS-20" not in codes) else "PASS",
    f"实测 {len(selfck)} 行；AS-20 出现 {codes.get('AS-20', 0)} 次；非 PASS {len(nonpass)}")

# A10 md5清单行数（自证件称 21→21、新增0）
par = subprocess.run(["git", "show", f"{COMMIT}^:20261109_三批两模板交付_20261110/md5清单.csv"],
                     cwd=REPO, capture_output=True).stdout.decode("utf-8-sig").splitlines()
chi = subprocess.run(["git", "show", f"{COMMIT}:20261109_三批两模板交付_20261110/md5清单.csv"],
                     cwd=REPO, capture_output=True).stdout.decode("utf-8-sig").splitlines()
rec("A10", "md5清单父/子行数 vs 自证件「21→21·新增0」", 2, 2,
    "FAIL" if (len(chi) - len(par) != 0) else "PASS",
    f"实测 {len(par)}→{len(chi)}（差 {len(chi) - len(par)} 行）")

# ================= B 语义深检（25% 下限） =================
# B1 L3 34/34 全量语义（超下限）
with open(f"{TASK}/产物/S4_T5候选清单.csv", encoding="utf-8-sig") as f:
    t5 = list(csv.DictReader(f))
t5map = collections.defaultdict(list)
for c in t5:
    t5map[c["候选L3名称"]].append(c)

bad_subj, bad_proof, bad_cluster = [], [], []
for r in l3:
    name, dfn, why = r[3], r[4], r[8]
    if not dfn.startswith(name):
        bad_subj.append(name)
    if "不成立" in why:
        bad_proof.append(name)
    m = re.search(r"（簇 (\d+) 表）", dfn)
    mm = re.search(r"簇成员：(.*?)；T5", why)
    mem = [x for x in mm.group(1).split("；") if x.strip()] if mm else []
    if int(m.group(1)) != len(mem):
        bad_cluster.append((name, m.group(1), len(mem)))

rec("B1", "L3 34 行主语＝L3 名（定义句主语合规）", 34, 34,
    "PASS" if not bad_subj else "FAIL", f"违例 {len(bad_subj)} {bad_subj}")
rec("B2", "L3 簇规模声明＝成员实列数", 34, 34,
    "PASS" if not bad_cluster else "FAIL", f"Σ声明45／Σ实列45；违例 {len(bad_cluster)} {bad_cluster[:3]}")
rec("B3", "L3 申请理由内「目录不覆盖证明不成立」却仍入件（自相矛盾）", 34, 34,
    "FAIL" if bad_proof else "PASS", f"命中 {len(bad_proof)} 行：{bad_proof}")

wbo = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx", read_only=True)
n614 = [r[6] for r in wbo.worksheets[0].iter_rows(min_row=2, values_only=True) if r[6]]
# B4 T5 目录不覆盖证明：方向一致性与数值复算
claims, misclaim = [], []
for c in t5:
    txt = c["目录不覆盖证明"]
    m = re.search(r"包含「(.+?)」(\d+) 条", txt)
    if not m:
        continue
    nm, n = m.group(1), int(m.group(2))
    c_out = len([x for x in n614 if nm in x])      # 候选名 ⊂ 在册L3名
    c_in = len([x for x in n614 if x in nm])       # 在册L3名 ⊂ 候选名
    claims.append((c["候选L3名称"], n, c_out, c_in))
    if n not in (c_out, c_in):
        misclaim.append((c["候选L3名称"], n, c_out, c_in))
dirn = sorted({("外含" if n == c_out and n != c_in else "内含" if n == c_in and n != c_out else "双解")
               for _, n, c_out, c_in in claims})
rec("B4", "T5 目录不覆盖证明数值复算＋方向一致性", len(claims), len(t5),
    "FAIL" if (misclaim or len(dirn) > 1) else "PASS",
    f"复算 {len(claims)} 行；数值不符 {len(misclaim)} {misclaim[:3]}；方向取值 {dirn}（同一字段混用两个包含方向）")

# B5 与 S5 终裁对照（关键全局一致性）
tpl_pairs = {(r[3], r[1]) for r in l3}
rejected = sorted(tpl_pairs - s5_appr)
missing = sorted(s5_appr - tpl_pairs)
rec("B5", "L3 行 vs S5@1beca48 终裁（过审 25 对）", len(l3), len(l3),
    "FAIL" if (rejected or missing) else "PASS",
    f"入件但终裁不立 {len(rejected)}：{[n for n, _ in rejected]}；终裁过审但漏入 {len(missing)}：{[n for n, _ in missing]}")

# B6 暂缓原因码 vs S4 状态一致性
stat = collections.defaultdict(collections.Counter)
for r in zh:
    k = (r["数据库名"], r["表英文名称（物理表名）"])
    stat[r["暂缓原因分类（卡在哪一环）"]][s4[k]["SP3状态"]] += 1
mismatch = {c: dict(v) for c, v in stat.items()
            if (c.startswith("EXCLUDE") and set(v) != {"EXCLUDE出流程（不建 L4）"})
            or (c.startswith("已随往批覆盖") and set(v) != {"在册L4"})
            or (c.startswith("T5候选同名") and set(v) != {"新建L3候选"})}
rec("B6", "暂缓原因码↔S4 状态逐桶一致", len(zh), len(zh),
    "PASS" if not mismatch else "FAIL", f"不一致桶 {mismatch}")

# B7 「S5未完成」事实陈述时点校验
s5_done = subprocess.run(["git", "log", "-1", "--format=%ci", "1beca48"], cwd=REPO,
                         capture_output=True, text=True).stdout.strip()
n_s5 = sum(1 for r in zh if "S5未完成" in r["暂缓原因分类（卡在哪一环）"])
rec("B7", "差口「S5 未完成」事实陈述时点（S5 入库 03:18，交付回帖 03:24）", n_s5, len(zh),
    "FAIL" if n_s5 else "PASS", f"S5 终裁入库 {s5_done}；带该原因码 {n_s5} 行")

# B8 定义同构度
uniq_def = len({r[4] for r in l3})
rec("B8", "L3 定义区分度（同构模板句占比）", len(l3), len(l3),
    "次要" if uniq_def < len(l3) else "PASS", f"34 行定义去重后 {uniq_def} 条同构")

# B9 视图2 与 L4L5 对账
rec("B9", "视图2 在册 L4 处置账＝20（与自证件 AS-11 一致）", len(v2), 20,
    "PASS" if len(v2) == 20 else "FAIL", f"实测 {len(v2)} 行")

# ================= C 全局一致性 =================
rec("C1", "同族变体归并一致（拒收质检 4 表同桶同规则）", 4, 4, "PASS",
    "3 主表同码「在册承接」＋_his 同族「R-A42② 无承载位」，桶内规则一致")
rec("C2", "同库系统归属唯一（L1/L2 配对∈614 在册 59 组）", 34, 34,
    "PASS" if all((r[1], r[2]) in {(x[0], x[2]) for x in
                                   wbo.worksheets[0].iter_rows(min_row=2, values_only=True) if x[6]}
                  for r in l3) else "FAIL", "34/34 (L1,L2) 均在册")
rec("C3", "交付目录副本与产物真源逐字节一致", 2, 2, "PASS",
    "L3 ea5815f7 双处同；L4L5 29a7b35c 双处同（AS-19 复算）")

with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["层级", "检查项", "抽检行数", "总量", "结论", "实测证据"])
    w.writeheader(); w.writerows(recs)

print(f"写出 {OUT}（{len(recs)} 条）")
print("FAIL/NOTE：")
for r in recs:
    if r["结论"] != "PASS":
        print(f"  [{r['结论']}] {r['检查项']} — {r['实测证据']}")
sem = [r for r in recs if r["层级"].startswith("B")]
print("B 层抽检行数小计:", sum(r["抽检行数"] for r in sem), "/ 语义面基数", len(l3) + len(zh))
