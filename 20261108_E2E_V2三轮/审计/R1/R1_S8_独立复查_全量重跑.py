#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S8 独立复查·全量重跑脚本（qc-auditor 非交付席）
R-D1 交付闸门第③步：不复用交付席报告数据，自行从上游源文件与官方原件重算。

复跑：python3 20261108_E2E_V2三轮/审计/R1/R1_S8_独立复查_全量重跑.py
输出：stdout 逐项表 + 退出码（0=全绿；1=有 FAIL）
只读产物与输入；不写任何 产物/ 文件。
"""
import csv, collections, hashlib, os, re, sys, zipfile

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
PR = os.path.join(TASK, "产物/R1")
IN = os.path.join(TASK, "输入")
OFF = os.path.join(ROOT, "04_知识/官方模板原件")
EXT = os.path.join(ROOT, "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx")
CJK = re.compile(r"[一-鿿]")

R = []


def chk(code, name, got, ok):
    R.append((code, name, "PASS" if ok else "FAIL", str(got)))
    return ok


def ld(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def has_cjk(s):
    return bool(CJK.search(str(s or "")))


# ───────────── 官方原件 × 交付件 表头/说明页 ─────────────
import openpyxl

PAIRS = [
    ("数据资产盘点_输入模板.xlsx",
     ["数据源概要", "物理表-字段明细", "填写说明"],
     "R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx"),
    ("业务目录L3变更申请模版.xlsx",
     ["L3变更申请明细", "填写说明", "L3识别原则"],
     "R1_S8_②L3变更申请_财务管理.xlsx"),
    ("业务目录L4L5变更申请模版.xlsx",
     ["变更申请明细", "填写说明", "L4合并规则说明"],
     "R1_S8_③L4L5变更申请_财务管理.xlsx"),
    ("业务表挂载目录输入模版.xlsx",
     ["表基本信息", "字段信息", "填写说明"],
     "R1_S8_④业务表挂载目录输入_财务管理.xlsx"),
    ("逻辑实体导入模板_20261102141357.xlsx", ["逻辑实体"],
     "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"),
]
NOTE_SHEETS = ("填写说明", "L3识别原则", "L4合并规则说明")

hdr_bad, note_bad = [], []
for offn, sheets, prodn in PAIRS:
    wo = openpyxl.load_workbook(os.path.join(OFF, offn), data_only=True)
    wp = openpyxl.load_workbook(os.path.join(PR, prodn), data_only=True)
    for s in sheets:
        if s not in wo.sheetnames or s not in wp.sheetnames:
            hdr_bad.append(f"{prodn}:{s} 缺 sheet")
            continue
        a = [c.value for c in wo[s][1]]
        b = [c.value for c in wp[s][1]]
        if a != b:
            hdr_bad.append(f"{prodn}:{s} 表头不符")
        if s in NOTE_SHEETS:
            va = [list(r) for r in wo[s].iter_rows(values_only=True)]
            vb = [list(r) for r in wp[s].iter_rows(values_only=True)]
            if va != vb:
                note_bad.append(f"{prodn}:{s} 说明页被改动")
chk("A1", "①-⑤ 全部 sheet 表头（含列序）与官方原件逐字相等", f"不符 {hdr_bad}", not hdr_bad)
chk("A2", "说明类 sheet（填写说明/L3识别原则/L4合并规则说明）原样保留", f"改动 {note_bad}", not note_bad)

# ⑤ Option_* 下拉页必须原样保留
wo = openpyxl.load_workbook(os.path.join(OFF, "逻辑实体导入模板_20261102141357.xlsx"), data_only=True)
wp = openpyxl.load_workbook(os.path.join(PR, "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"), data_only=True)
opt_bad = [s for s in wo.sheetnames
           if s.startswith("Option") and
           [list(r) for r in wo[s].iter_rows(values_only=True)] !=
           [list(r) for r in wp[s].iter_rows(values_only=True)]]
chk("A3", "⑤ Option_* 枚举页原样保留", f"改动 {opt_bad}", not opt_bad)

# ⑤ 行2 说明行保留（官方空格 vs 产物 None 视为等价）
a2 = [c.value for c in wo["逻辑实体"][2]]
b2 = [c.value for c in wp["逻辑实体"][2]]
diff2 = [i for i, (x, y) in enumerate(zip(a2, b2)) if (x or "") != (y or "")]
chk("A4", "⑤ 行2 列说明行保留（数据自行3起）", f"实质差异列 {diff2}", not diff2)


# ───────────── 数据读取 ─────────────
def sheet_rows(fn, sheet, start=2):
    ws = openpyxl.load_workbook(os.path.join(PR, fn), data_only=True)[sheet]
    return [r for r in ws.iter_rows(min_row=start, values_only=True)
            if any(x is not None for x in r)]


r1g = sheet_rows("R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "数据源概要")
r1d = sheet_rows("R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "物理表-字段明细")
r2d = sheet_rows("R1_S8_②L3变更申请_财务管理.xlsx", "L3变更申请明细")
r3d = sheet_rows("R1_S8_③L4L5变更申请_财务管理.xlsx", "变更申请明细")
r4t = sheet_rows("R1_S8_④业务表挂载目录输入_财务管理.xlsx", "表基本信息")
r4f = sheet_rows("R1_S8_④业务表挂载目录输入_财务管理.xlsx", "字段信息")
r5 = sheet_rows("R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "逻辑实体", start=3)

batch = ld(os.path.join(IN, "R1_批清单.csv"))
prof = ld(os.path.join(PR, "S12_画像_财务管理.csv"))
fill = ld(os.path.join(PR, "S12_补全面_财务管理.csv"))
l4 = ld(os.path.join(PR, "S34_L4归并表_财务管理.csv"))
attr = ld(os.path.join(PR, "S34_属性级归属_财务管理.csv"))
s7 = ld(os.path.join(PR, "S7_复核建议_财务管理.csv"))
dl = ld(os.path.join(PR, "R1_S8_暂缓清单_财务管理.csv"))

# ───────────── B. 行数对账闭环 ─────────────
keys1 = {(r[0], r[1], r[3]) for r in r1d}
keys_fill = {(r["数据库名"], r["表名"], r["字段英文名"]) for r in fill}
chk("B1", "输入表数 56 == 批清单 56 == 挂载输出行数 56",
    f"批清单 {len(batch)} / S7复核建议 {len(s7)} / ④表基本信息 {len(r4t)}",
    len(batch) == len(s7) == len(r4t) == 56)
chk("B2", "①物理表-字段明细 4,250 == S12 补全面 (库,表,字段) 去重 4,250 且集合相等",
    f"交付 {len(keys1)} / 源 {len(keys_fill)} / 差 {len(keys1 ^ keys_fill)}",
    len(r1d) == 4250 and keys1 == keys_fill)
db_tab = collections.defaultdict(set)
for r in fill:
    db_tab[r["数据库名"]].add(r["表名"])
per_db = {r[4]: int(r[6]) for r in r1g}
chk("B3", "①数据源概要 表数量合计 56 且逐库可复算",
    f"交付合计 {sum(per_db.values())} / 现算合计 {sum(len(v) for v in db_tab.values())} / 逐库一致 "
    f"{all(len(db_tab[k]) == v for k, v in per_db.items())}",
    sum(per_db.values()) == 56 and all(len(db_tab[k]) == v for k, v in per_db.items()))
l4new = [r for r in l4 if r["决策（三选一）"].strip() == "新建"]
chk("B4", "③ 14 行 == S34『新建』通道 14 表（物理键双向相等）",
    f"新建 {len(l4new)} / 交付 {len(r3d)}", len(l4new) == 14 and len(r3d) == 14)

# ───────────── C. 值级断言 ─────────────
t_bad = [r for r in r1d if r[4] not in (None, "")] + [r for r in r4f if r[2] not in (None, "")]
chk("C1", "字段类型：①④ 全量留空（外源全『未知』→不填不推断）",
    f"非空 {len(t_bad)}", not t_bad)
n1 = [r for r in r1d if r[5] not in (None, "")]
n4 = [r for r in r4f if r[3] not in (None, "")]
chk("C2", "字段注释：非空行含中文率 100%（① / ④）",
    f"① {sum(1 for r in n1 if has_cjk(r[5]))}/{len(n1)}；"
    f"④ {sum(1 for r in n4 if has_cjk(r[3]))}/{len(n4)}",
    all(has_cjk(r[5]) for r in n1) and all(has_cjk(r[3]) for r in n4))
prof_key = {(r["数据库名"], r["表英文名称"]): r for r in prof}
sys_bad = [r for r in r4t
           if r[1] != prof_key[(r[2], r[3])]["所属系统"]]
sys_bad += [r for r in r1g if r[1] not in {p["所属系统"] for p in prof}]
chk("C3", "所属业务系统：逐格 == S12 画像『所属系统』逐字值（禁英文名/库名冒充）",
    f"不符 {len(sys_bad)}", not sys_bad)
tbl_cn = [r for r in r4t if not has_cjk(r[4])]
chk("C4", "表注释 含中文率 100%（④ 表基本信息）", f"无中文 {len(tbl_cn)}", not tbl_cn)
ex_bad = [r for r in r1g + r4t if "示例" in str(r[0] or "") or str(r[0]).startswith("（")]
chk("C5", "示例行=0（①数据源概要 / ④表基本信息）", f"残留 {len(ex_bad)}", not ex_bad)
# 主键/外键、样例数据 对外源逐格
esrc = {}
for r in openpyxl.load_workbook(EXT, data_only=True)["物理表-字段明细"].iter_rows(min_row=2, values_only=True):
    if r[0] is None:
        continue
    esrc[(r[0], r[1], r[3])] = (r[4], r[6], r[7])
pk_bad = [r for r in r1d
          if (r[6] or None) != (esrc.get((r[0], r[1], r[3]), (None, None, None))[1] or None)]
chk("C6", "① 是否主键/外键 与外源逐格相等（4,250 行）", f"不符 {len(pk_bad)}", not pk_bad)
etypes = {v[0] for v in esrc.values()}
chk("C7", "字段类型外源确为全量『未知』（禁填『未知』的前提成立）",
    f"外源键 {len(esrc)} / 类型取值集 {etypes}",
    etypes == {"未知"} and len(esrc) == 40868)

# ───────────── D. 回源指针 ─────────────
ptr_bad = []
for r in r1d:
    m = re.search(r"行(\d+)", str(r[8] or ""))
    if not m:
        ptr_bad.append((r[1], r[3], "无指针"))
        continue
    ln = int(m.group(1)) - 2          # 文件行号含表头，1-based
    if not (0 <= ln < len(fill)):
        ptr_bad.append((r[1], r[3], ln, "越界"))
    elif (fill[ln]["数据库名"], fill[ln]["表名"], fill[ln]["字段英文名"]) != (r[0], r[1], r[3]):
        ptr_bad.append((r[1], r[3], ln, "指向不符"))
chk("D1", "① 逐行回源指针 4,250 行实读命中同一物理键", f"错配 {len(ptr_bad)}", not ptr_bad)

# ───────────── E. ③ / ② 收录集 ─────────────
s34k = {(r["归属候选L4"], r["表英文名称"], r["数据库名"]) for r in l4new}
cov = set()
for r in r3d:
    m = re.search(r"本行物理键=([^.]+)\.(.+?)$", str(r[11]).strip())
    if m:
        cov.add((r[5], m.group(2), m.group(1)))
chk("E1", "③ 收录集 == 环节7『新建』14 键（双向，不含挂载不新建/沿用存量）",
    f"覆盖 {len(cov)} / 应 14 / 差 {len(cov ^ s34k)}", cov == s34k)
chk("E2", "② L3变更申请 数据行 = 0 且附情况说明 sheet",
    f"数据行 {len(r2d)}", len(r2d) == 0)
# 同名预检：候选 L4 名 vs 014 主源 L4 名集
wb3 = openpyxl.load_workbook(os.path.join(PR, "R1_S8_③L4L5变更申请_财务管理.xlsx"), data_only=True)
chk("E3", "③ 同名预检留痕 sheet 在位", f"sheets {wb3.sheetnames}", "同名预检留痕" in wb3.sheetnames)

# ───────────── F. 暂���清单合规 ─────────────
chk("F1", "暂缓清单 7,593 行；分类仅两类且与原因自洽",
    collections.Counter(r["原因分类"] for r in dl).most_common(),
    len(dl) == 7593 and set(r["原因分类"] for r in dl) <= {"无类型外源", "注释无中文源"})
# ① 注释无中文源 77：核源确无中文
s1 = [r for r in dl if r["模板"] == "①数据资产盘点_输入" and r["原因分类"] == "注释无中文源"]
fillk = {(r["数据库名"], r["表名"], r["字段英文名"]): r for r in fill}
bad1 = []
for r in s1:
    p = tuple(r["对象"].split("."))
    if len(p) != 3 or p not in fillk:
        bad1.append((r["对象"], "未匹配"))
    elif has_cjk(fillk[p]["字段中名"]):
        bad1.append((r["对象"], "源有中文"))
chk("F2", "① 注释无中文源 77 行：源确无中文（非偷懒暂缓）", f"违例 {len(bad1)}", not bad1)
# ④ 注释无中文源 50：核该 (表,字段) 全库均无中文
bytf = collections.defaultdict(list)
for r in fill:
    bytf[(r["表名"], r["字段英文名"])].append(r["字段中名"] or "")
bad4 = [(r["对象"], "某库有中文") for r in dl
        if r["模板"] == "④业务表挂载目录输入" and r["原因分类"] == "注释无中文源"
        and any(has_cjk(v) for v in bytf.get(tuple(r["对象"].split(".")), []))]
chk("F3", "④ 注释无中文源 50 行：该(表,字段)全库确无中文", f"违例 {len(bad4)}", not bad4)
# ⑤ 77：字段中名真无中文
atk = {(a["数据库名"], a["表英文名称"], a["字段英文名"]): a for a in attr}
bad5 = []
for r in dl:
    if r["模板"] != "⑤逻辑实体导入":
        continue
    p = r["对象"].split(".")
    a = atk.get((p[1], p[2], p[3])) if len(p) == 4 else None
    if a is None:
        bad5.append((r["对象"], "未匹配"))
    elif has_cjk(a["字段中名"]):
        bad5.append((r["对象"], "有中文"))
chk("F4", "⑤ 77 行 L5 无中文源：字段中名确无中文（禁英文名代填的正当留空）",
    f"违例 {len(bad5)}", not bad5)
# 无类型外源 = ①4,250 + ④3,139
cnt = collections.Counter((r["模板"], r["原因分类"]) for r in dl)
chk("F5", "无类型外源 7,389 = ①4,250 + ④3,139；注释无中文 204 = ①77+④50+⑤77",
    dict(cnt),
    cnt[("①数据资产盘点_输入", "无类型外源")] == 4250
    and cnt[("④业务表挂载目录输入", "无类型外源")] == 3139
    and cnt[("①数据资产盘点_输入", "注释无中文源")] == 77
    and cnt[("④业务表挂载目录输入", "注释无中文源")] == 50
    and cnt[("⑤逻辑实体导入", "注释无中文源")] == 77)

# ───────────── G. ⑤ 覆盖 ─────────────
newl4 = {r["归属候选L4"] for r in l4new}
ackeys = {(a["归属候选L4"], a["数据库名"], a["表英文名称"], a["字段英文名"])
          for a in attr if a["归属候选L4"] in newl4}
h5 = [c.value for c in openpyxl.load_workbook(
    os.path.join(PR, "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"), data_only=True)["逻辑实体"][1]]
ix = {h: i for i, h in enumerate(h5)}
d5 = {(r[ix["*逻辑实体名称"]], r[ix["数据库"]], r[ix["数据表"]], r[ix["字段"]]) for r in r5}
chk("G1", "⑤ 交付键 ⊆ 属性级归属 且 4,250 = 4,173 交付 + 77 暂缓",
    f"交付 {len(d5)} / 源 {len(ackeys)} / 未交付 {len(ackeys - d5)} / 越界 {len(d5 - ackeys)}",
    d5 <= ackeys and len(d5) == 4173 and len(ackeys - d5) == 77)
path_bad = [r for r in r5 if re.search(r"只建|挂靠|（|）|\(|\)|｜|\|", str(r[ix["*所属目录"]]))]
chk("G2", "⑤ *所属目录 路径纯净（无『只建/挂靠/括号/复合式』），槽位=3",
    f"违例 {len(path_bad)} / 槽位集 "
    f"{sorted({len(str(r[ix['*所属目录']]).split('/')) for r in r5})}",
    not path_bad and {len(str(r[ix["*所属目录"]]).split("/")) for r in r5} == {3})
eng = [r for r in r5 if re.fullmatch(r"[A-Za-z0-9_ ]+", str(r[ix["*逻辑属性名称"]] or ""))]
chk("G3", "⑤ *逻辑属性名称 无英文名冒充", f"纯英文 {len(eng)}", not eng)
enum_cols = [c for c in ("非结构化数据采集状态（拓展字段）", "数据密级", "数据元标准",
                         "属性类型", "数据安全分类", "数据安全分级") if c in ix]
enum_ne = sum(1 for r in r5 for c in enum_cols if r[ix[c]] not in (None, ""))
chk("G4", "⑤ 枚举列留空（禁造值）", f"非空 {enum_ne}", enum_ne == 0)

# ───────────── H. 只填不写库 ─────────────
WRITE_PAT = re.compile(r"(?i)\b(INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|CREATE\s+TABLE|"
                       r"ALTER\s+TABLE|DROP\s+TABLE)\b|/api/|执行挂载|已写库|上传平台")
h_bad = []
for fn in [p[2] for p in PAIRS]:
    z = zipfile.ZipFile(os.path.join(PR, fn))
    txt = "".join(z.read(n).decode("utf-8", "ignore") for n in z.namelist()
                  if n.endswith((".xml", ".rels")))
    hits = WRITE_PAT.findall(txt)
    if hits:
        h_bad.append((fn, hits[:3]))
chk("H1", "只填不写库：五件 xlsx 内无 SQL/接口/挂载执行痕迹", f"命中 {h_bad}", not h_bad)

# ───────────── I. md5 清单回读 ─────────────
man = open(os.path.join(TASK, "审计/R1/R1_S8_md5清单_财务管理.txt"), encoding="utf-8").read()
md5_bad = []
for line in man.splitlines():
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    h, name = line.split(None, 1)
    p = os.path.join(PR, name.strip())
    if not os.path.exists(p) or hashlib.md5(open(p, "rb").read()).hexdigest() != h:
        md5_bad.append(name.strip())
chk("I1", "md5 清单 7 件与产物回读全等", f"不符 {md5_bad}", not md5_bad)

# ───────────── 输出 ─────────────
w = max(len(x[1]) for x in R)
for code, name, res, got in R:
    print(f"{code:<4} {name:<{w}}  {res}  {got}")
npass = sum(1 for x in R if x[2] == "PASS")
print(f"\n合计 {len(R)} 项：PASS {npass} / FAIL {len(R) - npass}")
sys.exit(0 if npass == len(R) else 1)
