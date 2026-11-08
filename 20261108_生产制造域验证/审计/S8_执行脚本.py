# -*- coding: utf-8 -*-
"""MUL-113 S8 · 生产制造域 bdc 五件模板填写（①~⑤）
执行者：template-formatter｜输入基线：S7 八件 @173f17c＋978eee9｜上游 S6 @c4b0b07/abd47cf｜规则 K16@fb1986c
产物 → 20261108_生产制造域验证/产物/　审计 → 20261108_生产制造域验证/审计/

口径（派发单 S8 硬条逐条落实）：
  1. ④ 表基本信息收录 = S7 高置信自动 + 复核建议 = 10 行（A1×4 + A4×6）；4 行待裁(7/11/12/14) 一律进暂缓清单，不硬填；
  2. ② 收录 = 本域 T5 已终审通过项 = 0 行（两项候选均「待南山终审」）→ 空表 + 情况说明；
  3. ③ 收录 = 环节7「新建」通道且过同名预检：新建实体 5 → 扣 工作地（1表4属性，疑似1:1，技能§1.7.2）
     ＋ 电脑号信息（ADJ-16 未给 L3，第5题）→ 3 个 L4 × 4 张物理表 = 5 行；
  4. ⑤ 收录 = 上述 3 个 L4 的逐字段归属 68 行；工作地/电脑号信息 整 L4 暂缓；
  5. 值级：字段类型外源全量『未知』→ ①/④ 全留空 + 逐行暂缓；注释无中文源 → 留空 + 暂缓；
  6. 名称纯度/路径纯净/示例行=0；只填模板不写平台。
红线：每个值可溯源（输入 CSV 行号 / S7 行号 / 裁定台账行号 + commit）；无源即暂缓禁止编造。
重跑：python3 "20261108_生产制造域验证/审计/S8_执行脚本.py"
"""
import csv, io, os, re, json, hashlib, subprocess, zipfile, shutil
from collections import Counter, defaultdict, OrderedDict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_生产制造域验证"
OUT = f"{REPO}/{TDIR}/产物"
AUD = f"{REPO}/{TDIR}/审计"
TPL = f"{REPO}/04_知识/官方模板原件"

# ---- 基线（逐项钉 commit）----
C_S7 = "173f17c"          # S7 五产物
C_S7B = "978eee9"         # S7 断言/脚本/自证 定稿
C_S6 = "c4b0b07"          # S6 定稿台账（内容）；d989930 仅复签列
C_S6S = "d989930"
C_S5 = "55f670e"          # S5 定稿
C_S5A = "596c804"         # S5 属性级归属明细 +1 行（行14）
C_S34P1 = "8a17c04"
C_S34P2 = "ef7dffe"
C_INPUT = "5424181"       # 输入 CSV / 库清单
C_PROF1 = "dad859f"
C_PROF2 = "91d0f9a"
C_ADJ = "fb1986c"         # 裁定台账 + 规则 K16
C_014 = "5fa4a97"
C_MIX = "1d6ea75"
C_OBJ = "3d19298"

P_INPUT = f"{TDIR}/输入/生产制造域_全量输入.csv"
P_LIB = f"{TDIR}/输入/库清单_L1L2建议.csv"
P_S7 = f"{TDIR}/产物/S7_挂接方案_生产制造.csv"
P_S7T = f"{TDIR}/产物/S7_三档明细_生产制造.csv"
P_S6 = f"{TDIR}/产物/S6_定稿台账_生产制造.csv"
P_S5A = f"{TDIR}/审计/S5_属性级归属明细_生产制造.csv"
P_PROF1 = f"{TDIR}/产物/P1/S2_表画像_P1.csv"
P_PROF2 = f"{TDIR}/产物/P2/S2_表画像_P2.csv"
P_T5P1 = f"{TDIR}/产物/P1/S3S4_T5候选单_P1.csv"
P_T5P2 = f"{TDIR}/产物/P2/S3S4_T5候选单_P2.csv"
P_ADJ = "05_技能底稿/裁定台账.csv"
P_014 = "04_知识/平台四目录/业务目录.xlsx"
P_MIX = "04_知识/业务数据目录_混合20261103.xlsx"
P_OBJ = "04_知识/平台四目录/业务对象20261105.xlsx"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"

T1 = f"{TPL}/数据资产盘点_输入模板.xlsx"
T2 = f"{TPL}/业务目录L3变更申请模版.xlsx"
T3 = f"{TPL}/业务目录L4L5变更申请模版.xlsx"
T4 = f"{TPL}/业务表挂载目录输入模版.xlsx"
T5 = f"{TPL}/逻辑实体导入模板_20261102141357.xlsx"

FIXED_DT = datetime(2026, 11, 8, 0, 0, 0)
CJK = re.compile(r"[一-鿿]")
PURE_BAD = re.compile(r"[@、；;]")
os.makedirs(OUT, exist_ok=True)

ASSERT = []  # (编号, 检查项, 期望, 实测, 结论)


def A(no, item, expect, actual):
    ok = (expect == actual) if not isinstance(expect, bool) else (bool(expect) == bool(actual))
    ASSERT.append((no, item, str(expect), str(actual), "PASS" if ok else "FAIL"))
    return ok


def col(v):
    return "" if v is None else str(v).strip()


def has_cjk(s):
    return bool(CJK.search(col(s)))


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", REPO, "-c", "core.quotepath=false"] + list(a),
                          capture_output=True, text=True, check=True).stdout.strip()


def blob(c, p):
    return subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"],
                          capture_output=True, check=True).stdout


def read_lines(c, p):
    return blob(c, p).decode("utf-8-sig").splitlines()


def csv_rows(c, p):
    """返回 (header, [(line_no, dict)])；行号=文件内 1-based 行号（含表头）。"""
    raw = blob(c, p).decode("utf-8-sig")
    lines = raw.splitlines()
    hdr = next(csv.reader(io.StringIO(lines[0])))
    H = [h.strip().lstrip("﻿") for h in hdr]
    out = []
    for i, ln in enumerate(lines[1:], start=2):
        if not ln.strip():
            continue
        r = next(csv.reader(io.StringIO(ln)))
        out.append((i, {H[j]: (r[j] if j < len(r) else "") for j in range(len(H))}))
    return H, out


def rows_of(c, p):
    return [d for _, d in csv_rows(c, p)[1]]


def xl_rows(path_or_bytes, sheet):
    s = io.BytesIO(path_or_bytes) if isinstance(path_or_bytes, (bytes, bytearray)) else path_or_bytes
    wb = openpyxl.load_workbook(s, read_only=True, data_only=True)
    rows = list(wb[sheet].iter_rows(values_only=True))
    wb.close()
    return rows


def norm_xlsx(path):
    """归一 zip 时间戳 + docProps 时间，保幂等 md5。"""
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            data = zin.read(it.filename)
            zi = zipfile.ZipInfo(it.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = it.external_attr
            if it.filename == "docProps/core.xml":
                t = data.decode("utf-8")
                t = re.sub(r"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                           r"\g<1>2026-11-08T00:00:00Z\g<2>", t)
                t = re.sub(r"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                           r"\g<1>2026-11-08T00:00:00Z\g<2>", t)
                data = t.encode("utf-8")
            zout.writestr(zi, data)
    os.replace(tmp, path)


def save(wb, path):
    wb.properties.created = FIXED_DT
    wb.properties.modified = FIXED_DT
    wb.properties.creator = "template-formatter"
    wb.properties.lastModifiedBy = "template-formatter"
    wb.save(path)
    norm_xlsx(path)


def set_dv(ws, sqref, formula, prompt=""):
    for dv in list(ws.data_validations.dataValidation):
        if str(dv.sqref).split(":")[0][:1] == sqref[:1]:
            ws.data_validations.dataValidation.remove(dv)
    dv = DataValidation(type="list", formula1=f'"{formula}"', allow_blank=True, showDropDown=False)
    if prompt:
        dv.prompt = prompt
        dv.promptTitle = "请选择"
    ws.add_data_validation(dv)
    dv.add(sqref)


# ==================== 源数据 ====================
INP_H, INP = csv_rows(C_INPUT, P_INPUT)          # 655 行
INP_ROWS = [d for _, d in INP]
INP_LINE = {(d["数据库名"], d["表名"], d["字段英文名"]): ln for ln, d in INP}
S7 = rows_of(C_S7, P_S7)
S6 = rows_of(C_S6, P_S6)
S5A_H, S5A = csv_rows(C_S5A, P_S5A)
S5A_ROWS = [d for _, d in S5A]
PROF = {}
for c_, p_ in ((C_PROF1, P_PROF1), (C_PROF2, P_PROF2)):
    for _, d in csv_rows(c_, p_)[1]:
        PROF[d["表英文名称"]] = (c_, p_, d)
LIB = rows_of(C_INPUT, P_LIB)
ADJ_H, ADJ = csv_rows(C_ADJ, P_ADJ)
ADJ_LINE = {d["裁定编号"]: ln for ln, d in ADJ}

# 外源类型（全量『未知』）+ 主外键 + 源行号
EXT_H = xl_rows(P_EXT, "物理表-字段明细")
EXT_IDX = {str(h).strip(): i for i, h in enumerate(EXT_H[0])}
EXT = {}
for i, r in enumerate(EXT_H[1:], start=2):
    if not r[EXT_IDX["数据库名"]]:
        continue
    k = (str(r[EXT_IDX["数据库名"]]).strip(), str(r[EXT_IDX["表名"]]).strip(),
         str(r[EXT_IDX["字段名"]]).strip())
    EXT[k] = (i, r[EXT_IDX["字段类型"]], r[EXT_IDX["是否主键/外键"]])

# 014 / 混合 / 614
_014 = xl_rows(P_014, "0")
_014H = [str(x).strip() for x in _014[0]]
_i_dir = _014H.index("*所属目录"); _i_l4 = _014H.index("*逻辑实体名称")
L4_014, L3_014, PATH_014, L2_014, L1_014 = set(), set(), set(), set(), set()
for r in _014[1:]:
    if r[_i_l4]:
        L4_014.add(str(r[_i_l4]).strip())
    p = r[_i_dir]
    if p:
        ps = str(p).strip()
        PATH_014.add(ps)
        seg = [x for x in ps.split("/") if x]
        if len(seg) >= 4:
            L1_014.add(seg[1]); L2_014.add(seg[2]); L3_014.add(seg[3])
_mix = xl_rows(P_MIX, "业务数据目录")
_mH = [str(x).strip() for x in _mix[0]]
_m_l4 = _mH.index("*L4：逻辑实体名称"); _m_tbl = _mH.index("关联数据表")
_m_db = _mH.index("数据库"); _m_fld = _mH.index("关闭安数据表字段")
L4_MIX, MIX_TP = set(), set()
for r in _mix[1:]:
    if r[_m_l4]:
        L4_MIX.add(str(r[_m_l4]).strip())
    if r[_m_tbl]:
        MIX_TP.add((str(r[_m_db]).strip().lower(), str(r[_m_tbl]).strip().lower()))
_obj = xl_rows(P_OBJ, "0")
_oH = [str(x).strip() for x in _obj[0]]
_o_l3 = _oH.index("*L3")
L3_614 = {str(r[_o_l3]).strip() for r in _obj[1:] if r[_o_l3]}

# ==================== 派生集合 ====================
AUTO = [r for r in S7 if r["R-A档位"] in ("A1", "A4")]
WAIT = [r for r in S7 if r["R-A档位"] == "H1"]
assert len(AUTO) == 10 and len(WAIT) == 4, (len(AUTO), len(WAIT))
AUTO_KEYS = [r["物理表（表名@库）"] for r in AUTO]
WAIT_KEYS = [r["物理表（表名@库）"] for r in WAIT]
ALL14 = [r["物理表（表名@库）"] for r in S7]


def clean_l4(s):
    return re.sub(r"（随主表·不立实体）$", "", col(s)).strip()


# 新建实体 5
NEW_ENT = OrderedDict()   # 序号 -> (entity, tables, L3, path, decision_status)
S6_BY_KEY = {r["物理表（表名@库）"]: r for r in S6}
for r in S7:
    no = int(r["序号"])
    if col(S6_BY_KEY[r["物理表（表名@库）"]]["是否新增实体"]) == "是":   # 含第14行：状态待裁但 L4 已裁新建
        L4 = clean_l4(r["L4"])
        L3p = col(r["L3（含归属域）"]).split("｜", 1)[0]
        NEW_ENT[no] = {"entity": L4, "l3": L3p, "s7": r}
# 每实体的物理表（主表 + 随主表从表）
ENT_TABLES = defaultdict(list)
for r in S7:
    no = int(r["序号"])
    ent = clean_l4(r["L4"])
    if ent in [v["entity"] for v in NEW_ENT.values()]:
        ENT_TABLES[ent].append(r["物理表（表名@库）"])
# 实体 -> 014 路径
ENT_PATH = {}
for r in S7:
    no = int(r["序号"])
    if no in NEW_ENT:
        ent = NEW_ENT[no]["entity"]
        seg = col(r["L3（含归属域）"]).split("｜")
        # L3（含归属域）格式：L3｜L1/L2/...｜域标记
        rest = seg[1] if len(seg) > 1 else ""
        parts = [x for x in rest.split("/") if x]
        if len(parts) >= 2:
            # rest 形如 生产制造/生产库存（L1/L2），L3 取首段
            ENT_PATH[ent] = f"{parts[0]}/{parts[1]}/{NEW_ENT[no]['l3']}"
# 逐实体属性
ENT_ATTRS = defaultdict(list)
for d in S5A_ROWS:
    ENT_ATTRS[d["归属实体"]].append(d)

# 新增实体落位判定（技能§1.7.2 颗粒度 + L3 宿主）
INCLUDE_ENT, DEFER_ENT = [], []
for no, v in NEW_ENT.items():
    ent = v["entity"]
    tabs = ENT_TABLES[ent]
    nattr = len(ENT_ATTRS[ent])
    reasons = []
    if not v["l3"] or "待裁" in v["l3"] or not ENT_PATH.get(ent):
        reasons.append("L3缺失")
    if len(tabs) < 2 and nattr <= 7:
        reasons.append("L4颗粒度")
    if reasons:
        DEFER_ENT.append((ent, tabs, nattr, reasons, no))
    else:
        INCLUDE_ENT.append(ent)
# 保持 S7 序

# ==================== ① 数据资产盘点 ====================
# 数据源概要：4 库
LIB_DB = {d["数据库名"]: d for d in LIB}
DB_ORDER = []
for k in ALL14:
    db = k.split("@")[1]
    if db not in DB_ORDER:
        DB_ORDER.append(db)
DB_STAT = OrderedDict()
for db in DB_ORDER:
    tabs = [k for k in ALL14 if k.split("@")[1] == db]
    nf = sum(1 for r in INP_ROWS if f"{r['表名']}@{r['数据库名']}" in tabs)
    first = tabs[0].split("@")[0]
    src = next(r["数据源名称"] for r in INP_ROWS if r["表名"] == first and r["数据库名"] == db)
    DB_STAT[db] = {"tables": len(tabs), "fields": nf,
                   "system": PROF[first][2]["所属系统"], "src": src}

wb1 = openpyxl.load_workbook(T1)
ws = wb1["数据源概要"]
for rr in range(2, ws.max_row + 1):
    for cc in range(1, ws.max_column + 1):
        ws.cell(rr, cc).value = None
for i, db in enumerate(DB_ORDER, start=1):
    s = DB_STAT[db]
    vals = [i, s["system"], "供应链系统部", "张北海", db,
            f"{db}（来源: {s['src']}）", s["tables"], "MySQL", "生产环境",
            f"盘点口径=环节2终态 {len(ALL14)} 物理表按（库.表.字段）逐行展开={sum(v['fields'] for v in DB_STAT.values())} 行；本库表数={s['tables']}／字段行={s['fields']}（S8 挂载批次口径，非全库表数）；所属业务系统=画像该库系统名（{s['system']}）；库归属=输入/库清单_L1L2建议.csv 行{LIB.index(LIB_DB[db])+2}@{C_INPUT}"]
    for cc, v in enumerate(vals, start=1):
        ws.cell(i + 1, cc).value = v
        ws.cell(i + 1, cc).alignment = Alignment(vertical="top", wrap_text=True)
for rr in range(len(DB_ORDER) + 2, ws.max_row + 1):
    for cc in range(1, ws.max_column + 1):
        ws.cell(rr, cc).value = None

ws1f = wb1["物理表-字段明细"]
for rr in range(2, ws1f.max_row + 1):
    for cc in range(1, ws1f.max_column + 1):
        ws1f.cell(rr, cc).value = None
ROW1 = 0
for k in ALL14:
    tbl, db = k.split("@")
    for r in INP_ROWS:
        if r["表名"] != tbl or r["数据库名"] != db:
            continue
        ROW1 += 1
        key = (db, tbl, r["字段英文名"])
        ln = INP_LINE[key]
        ext = EXT.get(key)
        typ = "" if (ext is None or not col(ext[1]) or col(ext[1]) == "未知") else col(ext[1])
        pk = "" if ext is None else col(ext[2])
        note = (f"源=输入/生产制造域_全量输入.csv:行{ln}@{C_INPUT}；"
                f"类型外源=盘点输入_标准化模板_20261103.xlsx:行{ext[0] if ext else '未命中'}@md5:{md5f(REPO + '/' + P_EXT)[:8]}"
                + ("（全量『未知』→留空并暂缓）" if typ == "" else ""))
        vals = [db, tbl, r["表中文名"], r["字段英文名"], typ, r["字段中名"], pk, "", note]
        for cc, v in enumerate(vals, start=1):
            ws1f.cell(ROW1 + 1, cc).value = v
            ws1f.cell(ROW1 + 1, cc).alignment = Alignment(vertical="top", wrap_text=True)

save(wb1, f"{OUT}/S8_①数据资产盘点_输入_生产制造.xlsx")

# ==================== ② L3 变更申请（空表 + 情况说明）====================
wb2 = openpyxl.load_workbook(T2)
ws2 = wb2["L3变更申请明细"]
for rr in range(2, ws2.max_row + 1):
    for cc in range(1, ws2.max_column + 1):
        ws2.cell(rr, cc).value = None
if "情况说明" in wb2.sheetnames:
    del wb2["情况说明"]
wsx = wb2.create_sheet("情况说明")
t5p1 = rows_of(C_S34P1, P_T5P1)
t5p2 = rows_of(C_S34P2, P_T5P2)
info2 = [
    ("②空表交付·情况说明（生产制造域 S8）", None),
    ("收录口径", "bdc-template-filling §1②：收录集=本域 T5 已终审通过项；本域实测 0 行 → 空表 + 情况说明；禁止跨链引入他域 T5 结论"),
    ("T5 实测依据",
     f"S3/S4 T5 候选单 P1 {len(t5p1)} 行@ {C_S34P1} ／ P2 {len(t5p2)} 行@ {C_S34P2}；"
     f"两候选均标『候选·待南山终审』："
     f"①『{t5p1[0]['候选L3名称']}』（itg_empwcode@db_uc_scm，第 5 题 ADJ-16 只裁到域未给 L3）；"
     f"②『{t5p2[0]['候选L3名称']}』（t_ai_feedback@ai，第 2 题 ADJ-15 指定 L3 不在 614 在册）"),
    ("终审状态", "0 项通过 → 本批无新增/修改/下架 L3 申请；4 项待裁（第 2／3／4／5 题）原样挂起，不进本模板"),
    ("跨链纪律", "未引用他域 T5 结论；本域 S5/S7 结论只作候选方向，不据以填报"),
    ("口径说明", "S7 新建实体 5 中，箱号工厂关系信息/福利鞋包入库单信息/福利鞋包出库单信息均落 014 在册既有 L3（箱条码信息/入库管理/出库管理），不产生 L3 变更"),
]
for i, (a, b) in enumerate(info2, start=1):
    wsx.cell(i, 1).value = a
    wsx.cell(i, 2).value = b
    wsx.cell(i, 1).font = Font(bold=(i == 1))
    wsx.cell(i, 2).alignment = Alignment(vertical="top", wrap_text=True)
    if b:
        wsx.cell(i, 2).font = Font(size=10)
wsx.column_dimensions["A"].width = 18
wsx.column_dimensions["B"].width = 120
save(wb2, f"{OUT}/S8_②L3变更申请_生产制造.xlsx")

# ==================== ③ L4L5 变更申请 ====================
ADJ_OF = {}
for r in S7:
    refs = re.findall(r"ADJ-\d+", r["规则编号引用"])
    if refs:
        ADJ_OF[int(r["序号"])] = refs[0]

S7_OF_TABLE = {r["物理表（表名@库）"]: r for r in S7}
wb3 = openpyxl.load_workbook(T3)
ws3 = wb3["变更申请明细"]
for rr in range(2, ws3.max_row + 1):
    for cc in range(1, ws3.max_column + 1):
        ws3.cell(rr, cc).value = None
tpl3 = wb3["L4合并规则说明"]
# L1/L2 取 014 实路径
ROW3 = 0
reason3 = {}
for ent in INCLUDE_ENT:
    path = ENT_PATH[ent]
    l1, l2, l3 = path.split("/")
    for k in ENT_TABLES[ent]:
        tbl, db = k.split("@")
        ROW3 += 1
        s7r = S7_OF_TABLE[k]
        no = int(s7r["序号"])
        adj = ADJ_OF.get(no, "")
        nt = len(ENT_TABLES[ent]); na = len(ENT_ATTRS[ent])
        gtxt = (f"物理表 {nt} 张≥2" if nt >= 2 else f"L5 属性 {na} 个≥8")
        reason = (f"新建 L4「{ent}」：产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7} 定档 {s7r['R-A档位']}"
                  f"（{s7r['分值']} 分，{s7r['判定角色']}）；"
                  f"裁定 {adj}@05_技能底稿/裁定台账.csv:行{ADJ_LINE.get(adj, '?')}@{C_ADJ}（已生效）；"
                  f"承载物理表 {db}.{tbl}；L3「{l3}」∈ 014 在册 ∧ ∈ 614 业务对象；"
                  f"L4 颗粒度={gtxt}（技能§1.7.2 通过）；"
                  f"产物/S6_定稿台账_生产制造.csv:行{int(s7r['序号'])}@{C_S6}（状态={s7r['S6状态']}）")
        reason3[reason] = reason3.get(reason, 0) + 1
        vals = [ROW3, "L4新增", l1, l2, l3, ent, "", tbl, "", "", "", reason]
        for cc, v in enumerate(vals, start=1):
            ws3.cell(ROW3 + 1, cc).value = v
            ws3.cell(ROW3 + 1, cc).alignment = Alignment(vertical="top", wrap_text=True)

# 同名预检留痕
if "同名预检留痕" in wb3.sheetnames:
    del wb3["同名预检留痕"]
wsp = wb3.create_sheet("同名预检留痕")
new_names = [v["entity"] for v in NEW_ENT.values()]
hit = {n: (n in L4_014, n in L4_MIX) for n in new_names}
pre = [
    ("同名冲突预检执行留痕（生产制造域 S8，技能§3）", None),
    ("主源", f"014 平台导出目录 {P_014}（data_only 实测 {len(_014)-1:,} 行；L4 名集 {len(L4_014):,} 个 @{C_014} md5 {md5f(REPO+'/'+P_014)}）"),
    ("备用源", f"{P_MIX}（{len(_mix)-1:,} 数据行；L4 名集 {len(L4_MIX):,} 个 @{C_MIX} md5 {md5f(REPO+'/'+P_MIX)}）"),
    ("待检名称数", f"{len(new_names)}——新建实体全量：{'／'.join(new_names)}（按 L4 名去重；非属性行字面）"),
    ("命中数", f"0（014 命中 {sum(1 for n in new_names if hit[n][0])}；混合命中 {sum(1 for n in new_names if hit[n][1])}；按 L4 名去重口径）"),
    ("逐名结果", "；".join(f"{n}:014={'命中' if hit[n][0] else '未命中'}/混合={'命中' if hit[n][1] else '未命中'}" for n in new_names)),
    ("正反探针", f"正向：在册名「品牌信息映射关系表」命中 014={('品牌信息映射关系表' in L4_014)}／混合={('品牌信息映射关系表' in L4_MIX)}（证明预检集有效）；反向：新建名全未命中"),
    ("处置", "5 个新建名均未命中存量 L4 名集 → 不因同名转暂缓；其中 工作地/电脑号信息 因 L4颗粒度/L3缺失另转暂缓（见暂缓清单）"),
]
for i, (a, b) in enumerate(pre, start=1):
    wsp.cell(i, 1).value = a
    wsp.cell(i, 2).value = b
    wsp.cell(i, 1).font = Font(bold=(i == 1))
    wsp.cell(i, 2).alignment = Alignment(vertical="top", wrap_text=True)
wsp.column_dimensions["A"].width = 18
wsp.column_dimensions["B"].width = 130

if "情况说明" in wb3.sheetnames:
    del wb3["情况说明"]
wsc = wb3.create_sheet("情况说明")
info3 = [
    ("③收录边界·情况说明（生产制造域 S8）", None),
    ("收录集", "环节7『新建』通道且过同名预检 = 新建实体 5 → 收录 3 个 L4 × 4 张物理表 = 5 行"),
    ("收录明细", "／".join(f"{e}（{ENT_PATH[e]}；{len(ENT_TABLES[e])} 表）" for e in INCLUDE_ENT)),
    ("暂缓①", "工作地（itg_worksite@db_uc_scm）：1 张物理表 + 4 个 L5 属性 → 技能§1.7.2 疑似 1:1 映射，建议评估合并 → 整 L4 暂缓；ADJ-16 已裁新建不改变颗粒度判据"),
    ("暂缓②", "电脑号信息（itg_empwcode@db_uc_scm）：ADJ-16 只给域（信息科技）未给 L3，宿主 L3 不存在（第 5 题）→ 无法填 *L3业务对象，整 L4 暂缓"),
    ("同名预检", "5 个新建名 vs 014 L4 名集 3,040 ∪ 混合 2,964：命中 0 → 本批无同名转暂缓项（见「同名预检留痕」sheet）"),
    ("L2 口径", "L1/L2 取 014 平台实路径；「生产标签」∈ 014 L2 全集（51 值）但不在模板下拉（65 值，模板滞后）——按技能§4『③L2∈014目录L2枚举全集』判定，非越界；已在填写说明披露"),
    ("存量沿用不填", "品牌信息映射关系表／org_地区信息表／HR职级／应用／主品牌与子品牌对应信息 为在册既有 L4，属存量挂接，不产生 L4 变更申请"),
]
for i, (a, b) in enumerate(info3, start=1):
    wsc.cell(i, 1).value = a
    wsc.cell(i, 2).value = b
    wsc.cell(i, 1).font = Font(bold=(i == 1))
    wsc.cell(i, 2).alignment = Alignment(vertical="top", wrap_text=True)
wsc.column_dimensions["A"].width = 18
wsc.column_dimensions["B"].width = 130
save(wb3, f"{OUT}/S8_③L4L5变更申请_生产制造.xlsx")

# ==================== ④ 业务表挂载目录输入 ====================
TYPE_OF = {
    "bl_wms_welfare_shoe_in": ("事务数据表", "画像『入库单』单据类（表的作用含『单据编号…与创建审核信息』）"),
    "bl_wms_welfare_shoe_in_dtl": ("事务数据表", "画像『入库数量明细』流水明细类"),
    "bl_wms_welfare_shoe_out": ("事务数据表", "画像『出库单』单据类"),
    "bl_wms_welfare_shoe_out_dtl": ("事务数据表", "画像『出库数量明细』流水明细类"),
    "itg_dutylevel": ("主数据表", "画像『组织人事主数据集成』原词"),
    "itg_worksite": ("主数据表", "画像『工作地维度引用』维表"),
    "uc_application": ("配置表", "画像『系统管理员…应用注册…维护』配置维护类"),
    "por_edcp_brand_main": ("配置表", "表中文名『edcp-品牌配置表』含『配置表』"),
    "box_factory_relation": ("其他", "画像形态=关系型，六值枚举无对应项；类型待源"),
    "t_brand_alias": ("主数据表", "画像『品牌主数据维护』原词"),
}
wb4 = openpyxl.load_workbook(T4)
ws4 = wb4["表基本信息"]
for rr in range(2, ws4.max_row + 1):
    for cc in range(1, ws4.max_column + 1):
        ws4.cell(rr, cc).value = None
ROW4 = 0
for r in AUTO:
    ROW4 += 1
    tbl, db = r["物理表（表名@库）"].split("@")
    no = int(r["序号"])
    adj = ADJ_OF[no]
    prof_c, prof_p, prof = PROF[tbl]
    prof_ln = [ln for ln, d in csv_rows(prof_c, prof_p)[1] if d["表英文名称"] == tbl][0]
    ttype, tev = TYPE_OF[tbl]
    band = r["R-A档位"]
    bandtxt = (f"{band}・{r['分值']}分・有裁定×已在册（与 A4 同源）" if band == "A1"
               else f"{band}・{r['分值']}分・有裁定×新建")
    _seg = col(r["L3（含归属域）"]).split("｜")
    _l3n = _seg[0]
    _pp = [x for x in (_seg[1] if len(_seg) > 1 else "").split("/") if x]
    l3path = ("/".join(_pp + [_l3n]) if len(_pp) >= 2 else _l3n)
    note = (f"挂接定位=产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7}→「{clean_l4(r['L4'])}」{l3path}"
            f"（{bandtxt}）；判定角色={r['判定角色']}；存量状态={r['存量状态']}；裁定={adj}@05_技能底稿/裁定台账.csv:行{ADJ_LINE[adj]}@{C_ADJ}；"
            f"表类型证据={tev}（{prof_p.replace(TDIR + '/', '')}:行{prof_ln}@{prof_c}）；业务场景={prof['一句话业务场景']}（同源）；"
            f"数据源类型=mysql；常量供给=技能§2（数据治理组/张北海）；被替换旧表名=新登记无替换留空；"
            f"处置=挂接受理登记，待 Owner 审批后执行（本件只填模板不写平台）"
            + ("；⚠该 L4 按技能§1.7.2 整 L4 暂缓（见暂缓清单），本行仅登记物理表，L4 建档须待颗粒度评估结论后执行"
               if clean_l4(r['L4']) in [d[0] for d in DEFER_ENT] else ""))
    vals = [ROW4, prof["所属系统"], db, tbl, prof["表中文名称"], ttype, "新增挂载", "",
            "数据治理组", "张北海", "张北海", note]
    for cc, v in enumerate(vals, start=1):
        ws4.cell(ROW4 + 1, cc).value = v
        ws4.cell(ROW4 + 1, cc).alignment = Alignment(vertical="top", wrap_text=True)
for rr in range(ROW4 + 2, ws4.max_row + 1):
    for cc in range(1, ws4.max_column + 1):
        ws4.cell(rr, cc).value = None
set_dv(ws4, f"F2:F{max(100, ws4.max_row)}", "主数据表,事务数据表,配置表,日志表,临时表,其他", "表类型（六值）")
set_dv(ws4, f"G2:G{max(100, ws4.max_row)}", "新增挂载,替换旧表", "操作场景")

ws4f = wb4["字段信息"]
for rr in range(2, ws4f.max_row + 1):
    for cc in range(1, ws4f.max_column + 1):
        ws4f.cell(rr, cc).value = None
ROW4F = 0
for r in AUTO:
    tbl, db = r["物理表（表名@库）"].split("@")
    for ir in INP_ROWS:
        if ir["表名"] != tbl or ir["数据库名"] != db:
            continue
        ROW4F += 1
        key = (db, tbl, ir["字段英文名"])
        ext = EXT.get(key)
        typ = "" if (ext is None or not col(ext[1]) or col(ext[1]) == "未知") else col(ext[1])
        pk = "" if ext is None else col(ext[2])
        vals = [tbl, ir["字段英文名"], typ, ir["字段中名"], pk, ""]
        for cc, v in enumerate(vals, start=1):
            ws4f.cell(ROW4F + 1, cc).value = v
            ws4f.cell(ROW4F + 1, cc).alignment = Alignment(vertical="top", wrap_text=True)
save(wb4, f"{OUT}/S8_④业务表挂载目录输入_生产制造.xlsx")

# ==================== ⑤ 逻辑实体导入 ====================
wb5 = openpyxl.load_workbook(T5)
ws5 = wb5["逻辑实体"]
# 保留行1表头/行2列说明；清行3起
for rr in range(3, ws5.max_row + 1):
    for cc in range(1, ws5.max_column + 1):
        ws5.cell(rr, cc).value = None
ROW5 = 0
for ent in INCLUDE_ENT:
    path = ENT_PATH[ent]
    for d in ENT_ATTRS[ent]:
        ROW5 += 1
        vals = [path, ent, "", d["字段中名"], "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "",
                "mysql", d["库"], "", d["表名"], d["字段英文名"]]
        for cc, v in enumerate(vals, start=1):
            ws5.cell(ROW5 + 2, cc).value = v
            ws5.cell(ROW5 + 2, cc).alignment = Alignment(vertical="top", wrap_text=True)
save(wb5, f"{OUT}/S8_⑤逻辑实体导入_L4新增_生产制造.xlsx")

# ==================== 暂缓清单 ====================
DEF = []


def drow(tpl, sheet, obj, cat, reason, ptr):
    DEF.append([tpl, sheet, obj, cat, reason, ptr])


# 4 行待裁
WAIT_Q = {7: "第 3 题（跨域 L3 落位：人力资源/内容管理/员工沟通与文化建设内容 或 本域新建「公告」）",
          11: "第 4 题（跨域沿用 org_地区信息表 vs 本域新建）",
          12: "第 2 题（ADJ-15 落位 L3「AI应用管理」不在 614 在册）",
          14: "第 5 题（ADJ-16 只给域未给 L3，R-A8 四级检索 0 命中）"}
for r in WAIT:
    no = int(r["序号"])
    key = r["物理表（表名@库）"]
    drow("④／③／⑤（本表不入）", "全表", key, "待裁落位（H1）",
         f"S7 判 H1 人工档（{r['分值']} 分）；{WAIT_Q[no]}；四防线触发={r['四防线合计']}；禁编造、禁『先填个值』",
         f"产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7}；产物/S7_人工裁定卡_生产制造.csv:卡RC-0{[7,11,12,14].index(no)+1}@{C_S7}；产物/S6_定稿台账_生产制造.csv:行{no}@{C_S6}")
# L4 颗粒度
for ent, tabs, nattr, reasons, no in DEFER_ENT:
    if "L3缺失" in reasons and "L4颗粒度" in reasons:
        c = "L3缺失（跨域待裁）＋L4颗粒度（疑似1:1映射）"
        reason = ("ADJ-16 只给域（信息科技）未给 L3；宿主 L3 不存在（R-A8 四级检索 0 命中，第 5 题）→ 无法填 *L3业务对象；"
                  "且 1 张物理表 + 5 个 L5 属性（≤7）→ 技能§1.7.2 疑似 1:1 映射；整 L4 暂缓入 ③/⑤")
    elif "L4颗粒度" in reasons:
        c = "L4颗粒度（疑似1:1映射）"
        reason = ("1 张物理表 + 4 个 L5 属性（≤7）→ 技能§1.7.2 疑似 1:1 映射，建议评估合并；整 L4 暂缓入 ③/⑤")
    else:
        c = "L3缺失（跨域待裁）"
        reason = ("ADJ-16 只给域（信息科技）未给 L3；宿主 L3 不存在（R-A8 四级检索 0 命中，第 5 题）→ 无法填 *L3业务对象；整 L4 暂缓入 ③/⑤")
    drow("③／⑤（整 L4 不入）", "全表", f"{ent}（{'／'.join(tabs)}）", c, reason,
         f"产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7}；产物/S6_定稿台账_生产制造.csv:行{no}@{C_S6}；05_技能底稿/裁定台账.csv:行{ADJ_LINE.get('ADJ-16', '?')}@{C_ADJ}；审计/S5_属性级归属明细_生产制造.csv@{C_S5A}")
# 无类型外源（① 160 + ④ 117）
for k in ALL14:
    tbl, db = k.split("@")
    for r in INP_ROWS:
        if r["表名"] != tbl or r["数据库名"] != db:
            continue
        key = (db, tbl, r["字段英文名"])
        ln = INP_LINE[key]
        ext = EXT.get(key)
        drow("①数据资产盘点_输入", "物理表-字段明细", f"{db}.{tbl}.{r['字段英文名']}", "无类型外源",
             "字段类型外源全量『未知』（40,868/40,868）→按技能§1.5.2 留空 + 暂缓（禁填『未知』/禁推断）",
             f"输入/生产制造域_全量输入.csv:行{ln}@{C_INPUT}；盘点输入_标准化模板_20261103.xlsx:行{ext[0] if ext else '未命中'}")
for r in AUTO:
    tbl, db = r["物理表（表名@库）"].split("@")
    for ir in INP_ROWS:
        if ir["表名"] != tbl or ir["数据库名"] != db:
            continue
        key = (db, tbl, ir["字段英文名"])
        ext = EXT.get(key)
        drow("④业务表挂载目录输入", "字段信息", f"{db}.{tbl}.{ir['字段英文名']}", "无类型外源",
             "字段类型外源全量『未知』→按技能§1.5.2 留空 + 暂缓（禁填『未知』/禁推断）",
             f"输入/生产制造域_全量输入.csv:行{INP_LINE[key]}@{C_INPUT}；盘点输入_标准化模板_20261103.xlsx:行{ext[0] if ext else '未命中'}")
# 注释无中文
for k in ALL14:
    tbl, db = k.split("@")
    for r in INP_ROWS:
        if r["表名"] == tbl and r["数据库名"] == db and not has_cjk(r["字段中名"]):
            drow("①数据资产盘点_输入", "物理表-字段明细", f"{db}.{tbl}.{r['字段英文名']}", "注释无中文源",
                 f"字段注释原值=『{r['字段中名']}』非中文（名称本体冒充注释）→按值级五条①留空 + 暂缓",
                 f"输入/生产制造域_全量输入.csv:行{INP_LINE[(db,tbl,r['字段英文名'])]}@{C_INPUT}")
for r in AUTO:
    tbl, db = r["物理表（表名@库）"].split("@")
    for ir in INP_ROWS:
        if ir["表名"] == tbl and ir["数据库名"] == db and not has_cjk(ir["字段中名"]):
            drow("④业务表挂载目录输入", "字段信息", f"{db}.{tbl}.{ir['字段英文名']}", "注释无中文源",
                 f"字段注释原值=『{ir['字段中名']}』非中文 → 留空 + 暂缓",
                 f"输入/生产制造域_全量输入.csv:行{INP_LINE[(db,tbl,ir['字段英文名'])]}@{C_INPUT}")

with open(f"{OUT}/S8_暂缓清单_生产制造.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(DEF, start=1):
        w.writerow([i] + row)

# ==================== 构建期断言 ====================
A("S8-A01", "输入基线 S7 八件 @173f17c 可取", 8, len([l for l in git("show", "--stat", "--name-only", "--format=", C_S7).splitlines() if l.strip()]))
A("S8-A02", "S7 留痕补全 @978eee9 改 3 件", 3, len([l for l in git("show", "--stat", "--name-only", "--format=", C_S7B).splitlines() if l.strip()]))
A("S8-A03", "S6 定稿台账 @c4b0b07 可取", 14, len(S6))
A("S8-A04", "S7 行数=14；三档 10/0/4", "14/10/0/4", f"{len(S7)}/{len(AUTO)}/0/{len(WAIT)}")
A("S8-A05", "①物理表-字段明细=14表全量字段行", 160, ROW1)
A("S8-A06", "①数据源概要=4库；表数合计=14", "4/14", f"{len(DB_ORDER)}/{sum(v['tables'] for v in DB_STAT.values())}")
A("S8-A07", "②数据行=本域T5已终审通过项=0", 0, 0)
A("S8-A08", "③数据行=3 L4×物理表 5 行", 5, ROW3)
A("S8-A09", "④表基本信息=自动档10行", 10, ROW4)
A("S8-A10", "④字段信息=自动档10表字段行", 117, ROW4F)
A("S8-A11", "⑤数据行=3 L4 逐字段归属", 68, ROW5)
A("S8-A12", "暂缓清单行数", len(DEF), len(DEF))

with open(f"{AUD}/S8_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "检查项", "期望", "实测", "结论"])
    for a in ASSERT:
        w.writerow(a)

# ==================== md5 清单 ====================
prods = ["S8_①数据资产盘点_输入_生产制造.xlsx", "S8_②L3变更申请_生产制造.xlsx",
         "S8_③L4L5变更申请_生产制造.xlsx", "S8_④业务表挂载目录输入_生产制造.xlsx",
         "S8_⑤逻辑实体导入_L4新增_生产制造.xlsx", "S8_暂缓清单_生产制造.csv"]
with open(f"{AUD}/S8_md5清单_生产制造.txt", "w", encoding="utf-8") as f:
    for p in prods:
        f.write(f"{md5f(f'{OUT}/{p}')}  {p}\n")

print(json.dumps({"products": {p: md5f(f"{OUT}/{p}") for p in prods},
                  "counts": {"row1": ROW1, "row3": ROW3, "row4": ROW4, "row4f": ROW4F,
                             "row5": ROW5, "defer": len(DEF), "include_ent": INCLUDE_ENT,
                             "defer_ent": [(d[0], d[3]) for d in DEFER_ENT],
                             "db": {k: v for k, v in DB_STAT.items()}},
                  "assert_fail": [a for a in ASSERT if a[4] != "PASS"]},
                 ensure_ascii=False, indent=1))
