# -*- coding: utf-8 -*-
"""MUL-113 S8 重出 · 新成员集（−公告／＋岗位）· 五件模板
执行者：template-formatter｜输入基线：S7 a87d40e（14 行）｜S6 定稿 012ebfa（8671a307…）｜S6 复签 f54aced
规则 K16@fb1986c（ADJ-19 待观察，本批不适用）

本版硬条（派发单 2026-11-08 S8 重出）：
  1. 成员集变：公告出业务面、岗位进；五件全部重出；
  2. 档位直接取 S7（禁自行推算）：自动 10／复核 0／人工 4（10/11/13 H1 ＋ 14 H2）；
  3. 暂缓：10 org_organ_region、11 t_ai_feedback（决策待裁）＋ 13 itg_empwcode（形态 B）；14 岗位定稿不进暂缓；
  4. 岗位矩阵信息（L3=内部岗位）进 ③/⑤；其「导入中间态」观察项结论=转裁（S6 §6b），填写说明原样带出；
  5. /13 历史对照不得进入模板；U+FFFD 四分母（应扫/实读/读失败/违例），读失败≠0 即 FAIL；
  6. **落盘前置闸门：全部内容断言 PASS 才创建并写盘**；commit 前两道 core.quotepath=false 闸门。
红线：只填模板不写平台；每个值可溯源；无源即暂缓禁止编造。
重跑：python3 "20261108_生产制造域验证/审计/S8_执行脚本.py"
"""
import csv, io, os, re, sys, json, hashlib, subprocess, zipfile
from collections import Counter, OrderedDict, defaultdict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_生产制造域验证"
OUT = f"{REPO}/{TDIR}/产物"
AUD = f"{REPO}/{TDIR}/审计"
TPL = f"{REPO}/04_知识/官方模板原件"

# ---- 基线（逐件钉 commit）----
C_S7 = "a87d40e"       # S7 定档（14 行，新成员集）
C_S6 = "012ebfa"       # S6 定稿台账（冻结版 8671a307…）
C_S6S = "f54aced"      # S6 复签签章
C_S5A = "3d646f3"      # S5 属性级归属明细（含岗位 176 行）
C_INPUT = "5424181"    # 输入全量 CSV / 库清单
C_PROF1 = "a95fb68"    # P1 画像（ADJ-17 翻判后）
C_PROF2 = "91d0f9a"    # P2 画像
C_ADJ = "fb1986c"      # 裁定台账（K16）
C_014, C_MIX, C_OBJ = "5fa4a97", "1d6ea75", "3d19298"

P_INPUT = f"{TDIR}/输入/生产制造域_全量输入.csv"
P_LIB = f"{TDIR}/输入/库清单_L1L2建议.csv"
P_S7 = f"{TDIR}/产物/S7_挂接方案_生产制造.csv"
P_S6 = f"{TDIR}/产物/S6_定稿台账_生产制造.csv"
P_S5A = f"{TDIR}/审计/S5_属性级归属明细_生产制造.csv"
P_PROF1 = f"{TDIR}/产物/P1/S2_表画像_P1.csv"
P_PROF2 = f"{TDIR}/产物/P2/S2_表画像_P2.csv"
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

F1 = f"{OUT}/S8_①数据资产盘点_输入_生产制造.xlsx"
F2 = f"{OUT}/S8_②L3变更申请_生产制造.xlsx"
F3 = f"{OUT}/S8_③L4L5变更申请_生产制造.xlsx"
F4 = f"{OUT}/S8_④业务表挂载目录输入_生产制造.xlsx"
F5 = f"{OUT}/S8_⑤逻辑实体导入_L4新增_生产制造.xlsx"
FD = f"{OUT}/S8_暂缓清单_生产制造.csv"
FM = f"{OUT}/S8_填写说明_生产制造.md"
PRODUCTS = [F1, F2, F3, F4, F5, FD, FM]

FIXED_DT = datetime(2026, 11, 8, 0, 0, 0)
CJK = re.compile(r"[一-鿿]")
PURE_BAD = re.compile(r"[@、；;]")
HIST_BAD = re.compile(r"76\.92|46\.15|30\.77|[+＋]5\.49|[+＋]3\.30|[+＋]2\.20|\b(?:10|6|4)/13\b")

ASSERT = []


def A(no, item, cond, expect, actual):
    ASSERT.append((no, item, str(expect), str(actual), "PASS" if cond else "FAIL"))
    return cond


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


def csv_lines(c, p):
    lines = blob(c, p).decode("utf-8-sig").splitlines()
    H = [h.strip().lstrip("﻿") for h in next(csv.reader(io.StringIO(lines[0])))]
    out = []
    for i, ln in enumerate(lines[1:], 2):
        if ln.strip():
            r = next(csv.reader(io.StringIO(ln)))
            out.append((i, {H[j]: (r[j] if j < len(r) else "") for j in range(len(H))}))
    return H, out


def rows(c, p):
    return [d for _, d in csv_lines(c, p)[1]]


def xrows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    d = list(wb[sheet].iter_rows(values_only=True))
    wb.close()
    return d


def norm_xlsx(path):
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
    dv = DataValidation(type="list", formula1=f'"{formula}"', allow_blank=True)
    if prompt:
        dv.prompt = prompt
        dv.promptTitle = "请选择"
    ws.add_data_validation(dv)
    dv.add(sqref)


# ==================== 源 ====================
INP_H, INP = csv_lines(C_INPUT, P_INPUT)
INP_ROWS = [d for _, d in INP]
INP_LINE = {(d["数据库名"], d["表名"], d["字段英文名"]): ln for ln, d in INP}
S7 = rows(C_S7, P_S7)
S6 = rows(C_S6, P_S6)
S6K = {r["物理表（表名@库）"]: r for r in S6}
S5A = rows(C_S5A, P_S5A)
PROF = {}
for c_, p_ in ((C_PROF1, P_PROF1), (C_PROF2, P_PROF2)):
    for ln, d in csv_lines(c_, p_)[1]:
        PROF[d["表英文名称"]] = (c_, p_, ln, d)
ADJ = {d["裁定编号"]: ln for ln, d in csv_lines(C_ADJ, P_ADJ)[1]}
LIB = rows(C_INPUT, P_LIB)

EXT = xrows(P_EXT, "物理表-字段明细")
EXT_H = [str(x).strip() for x in EXT[0]]
EI = {h: i for i, h in enumerate(EXT_H)}
EXT_MAP = {}
for i, r in enumerate(EXT[1:], 2):
    if r[EI["数据库名"]]:
        EXT_MAP[(str(r[EI["数据库名"]]).strip(), str(r[EI["表名"]]).strip(),
                 str(r[EI["字段名"]]).strip())] = (i, col(r[EI["字段类型"]]), col(r[EI["是否主键/外键"]]))

_014 = xrows(P_014, "0")
_014H = [str(x).strip() for x in _014[0]]
_i_dir, _i_l4 = _014H.index("*所属目录"), _014H.index("*逻辑实体名称")
L4_014, PATH_014, L2_014, L3_014 = set(), set(), set(), set()
for r in _014[1:]:
    if r[_i_l4]:
        L4_014.add(str(r[_i_l4]).strip())
    if r[_i_dir]:
        ps = str(r[_i_dir]).strip(); PATH_014.add(ps)
        seg = [x for x in ps.split("/") if x]
        if len(seg) >= 4:
            L2_014.add(seg[2]); L3_014.add(seg[3])
_mix = xrows(P_MIX, "业务数据目录")
_mH = [str(x).strip() for x in _mix[0]]
L4_MIX, MIX_TP = set(), set()
for r in _mix[1:]:
    if r[_mH.index("*L4：逻辑实体名称")]:
        L4_MIX.add(str(r[_mH.index("*L4：逻辑实体名称")]).strip())
    if r[_mH.index("关联数据表")]:
        MIX_TP.add((str(r[_mH.index("数据库")]).strip().lower(), str(r[_mH.index("关联数据表")]).strip().lower()))
_obj = xrows(P_OBJ, "0")
_oH = [str(x).strip() for x in _obj[0]]
L3_614 = {str(r[_oH.index("*L3")]).strip() for r in _obj[1:] if r[_oH.index("*L3")]}

# ==================== 派生 ====================
AUTO = [r for r in S7 if r["R-A档位"] in ("A1", "A4")]
MANUAL = [r for r in S7 if r["R-A档位"] in ("H1", "H2")]
AUTO_KEYS = [r["物理表（表名@库）"] for r in AUTO]
ALL14 = [r["物理表（表名@库）"] for r in S7]
DEFER_TABLES = [r for r in MANUAL if col(r["S6状态"]) != "定稿·新建实体"]


def clean_l4(s):
    return re.sub(r"（.*?）$", "", col(s)).strip()


NEW_ENT = OrderedDict()
for r in S7:
    if col(S6K[r["物理表（表名@库）"]]["是否新增实体"]) == "是":
        NEW_ENT[int(r["序号"])] = {"entity": clean_l4(r["L4"]),
                                   "l3": col(r["L3（含归属域）"]).split("｜")[0], "s7": r}
ENT_TABLES = defaultdict(list)
ents = [v["entity"] for v in NEW_ENT.values()]
for r in S7:
    e = clean_l4(r["L4"])
    if e in ents:
        ENT_TABLES[e].append(r["物理表（表名@库）"])
ENT_PATH = {}
for no, v in NEW_ENT.items():
    seg = col(v["s7"]["L3（含归属域）"]).split("｜")
    pp = [x for x in (seg[1] if len(seg) > 1 else "").split("/") if x]
    ENT_PATH[v["entity"]] = "/".join(pp + [v["l3"]]) if len(pp) >= 2 else v["l3"]
ENT_ATTR = defaultdict(list)
for d in S5A:
    ENT_ATTR[d["归属实体"]].append(d)

INCLUDE_ENT, DEFER_ENT = [], []
for no, v in NEW_ENT.items():
    e = v["entity"]; tabs = ENT_TABLES[e]; n = len(ENT_ATTR[e])
    reasons = []
    if not v["l3"] or "待裁" in v["l3"] or f"/业务数据目录/{ENT_PATH.get(e,'')}" not in PATH_014:
        reasons.append("L3缺失")
    if len(tabs) < 2 and n <= 7:
        reasons.append("L4颗粒度")
    (DEFER_ENT if reasons else INCLUDE_ENT).append((e, tabs, n, reasons, no))
INCLUDE_ENT = [v["entity"] for v in NEW_ENT.values() if v["entity"] not in [d[0] for d in DEFER_ENT]]

# ==================== ① 数据 ====================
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
    DB_STAT[db] = {"tables": len(tabs), "fields": nf, "system": PROF[first][3]["所属系统"], "src": src}

ROWS1_SRC = []
tot_fields = sum(v["fields"] for v in DB_STAT.values())
for i, db in enumerate(DB_ORDER, 1):
    s = DB_STAT[db]
    librow = next(j for j, d in enumerate(LIB) if d["数据库名"] == db) + 2
    ROWS1_SRC.append([i, s["system"], "供应链系统部", "张北海", db,
                      f"{db}（来源: {s['src']}）", s["tables"], "MySQL", "生产环境",
                      f"盘点口径=环节2终态 {len(ALL14)} 物理表按（库.表.字段）逐行展开={tot_fields} 行；"
                      f"本库表数={s['tables']}／字段行={s['fields']}（S8 挂载批次口径，非全库表数）；"
                      f"所属业务系统=画像该库系统名（{s['system']}）；库归属=输入/库清单_L1L2建议.csv 行{librow}@{C_INPUT}"])

ROWS1 = []
for k in ALL14:
    tbl, db = k.split("@")
    for r in INP_ROWS:
        if r["表名"] != tbl or r["数据库名"] != db:
            continue
        key = (db, tbl, r["字段英文名"])
        ln = INP_LINE[key]
        ext = EXT_MAP.get(key)
        typ = "" if (ext is None or not col(ext[1]) or col(ext[1]) == "未知") else col(ext[1])
        pk = "" if ext is None else col(ext[2])
        note = (f"源=输入/生产制造域_全量输入.csv:行{ln}@{C_INPUT}；"
                f"类型外源=盘点输入_标准化模板_20261103.xlsx:行{ext[0] if ext else '未命中'}@md5:{md5f(REPO + '/' + P_EXT)[:8]}"
                + ("（全量『未知』→留空并暂缓）" if typ == "" else ""))
        ROWS1.append([db, tbl, r["表中文名"], r["字段英文名"], typ, r["字段中名"], pk, "", note])

# ==================== ② ====================
t5p1 = rows("8a17c04", f"{TDIR}/产物/P1/S3S4_T5候选单_P1.csv")
t5p2 = rows("ef7dffe", f"{TDIR}/产物/P2/S3S4_T5候选单_P2.csv")
INFO2 = [
    ("②空表交付·情况说明（生产制造域 S8 重出·新成员集）", None),
    ("收录口径", "bdc-template-filling §1②：收录集=本域 T5 已终审通过项；本域实测 0 行 → 空表 + 情况说明；禁止跨链引入他域 T5 结论"),
    ("T5 实测依据",
     f"S3/S4 T5 候选单 P1 {len(t5p1)} 行@8a17c04 ／ P2 {len(t5p2)} 行@ef7dffe；两候选均标『候选·待南山终审』："
     f"①『{t5p1[0]['候选L3名称']}』（itg_empwcode@db_uc_scm，第 5 题）；②『{t5p2[0]['候选L3名称']}』（t_ai_feedback@ai，第 2 题）"),
    ("终审状态", "0 项通过 → 本批无新增/修改/下架 L3 申请；4 项待裁（第 2／3／4／5 题）原样挂起，不进本模板"),
    ("跨链纪律", "未引用他域 T5 结论；本域 S5/S7 结论只作候选方向，不据以填报"),
    ("口径说明", "岗位矩阵信息落 014 在册既有 L3「内部岗位」；福利鞋包入库/出库落「入库管理」「出库管理」；箱号工厂关系落「箱条码信息」→ 均不产生 L3 变更"),
]

# ==================== ③ ====================
ADJ_OF = {}
for r in S7:
    refs = re.findall(r"ADJ-\d+", r["规则编号引用"])
    if refs:
        ADJ_OF[int(r["序号"])] = refs[0]
S7_OF_TABLE = {r["物理表（表名@库）"]: r for r in S7}
ROWS3 = []
for ent in INCLUDE_ENT:
    l1, l2, l3 = ENT_PATH[ent].split("/")
    for k in ENT_TABLES[ent]:
        tbl, db = k.split("@")
        r7 = S7_OF_TABLE[k]; no = int(r7["序号"]); adj = ADJ_OF.get(no, "")
        nt, na = len(ENT_TABLES[ent]), len(ENT_ATTR[ent])
        gtxt = f"物理表 {nt} 张≥2" if nt >= 2 else f"L5 属性 {na} 个≥8"
        reason = (f"新建 L4「{ent}」：产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7} 定档 {r7['R-A档位']}"
                  f"（{r7['分值']} 分，{r7['判定角色']}）；"
                  f"裁定 {adj}@05_技能底稿/裁定台账.csv:行{ADJ.get(adj,'?')}@{C_ADJ}；"
                  f"承载物理表 {db}.{tbl}；L3「{l3}」∈ 014 在册 ∧ ∈ 614 业务对象；"
                  f"L4 颗粒度={gtxt}（技能§1.7.2 通过）；"
                  f"产物/S6_定稿台账_生产制造.csv:行{int(r7['序号'])}@{C_S6}（状态={r7['S6状态']}）")
        if ent == "岗位矩阵信息":
            reason += "；【S6 §6b 观察项结论=转裁】导入中间态特征见填写说明第七节，本环不裁"
        ROWS3.append([len(ROWS3) + 1, "L4新增", l1, l2, l3, ent, "", tbl, "", "", "", reason])

# ==================== ④ ====================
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
DEFER_ENT_NAMES = [d[0] for d in DEFER_ENT]
ROWS4T, ROWS4F = [], []
for r in AUTO:
    tbl, db = r["物理表（表名@库）"].split("@")
    no = int(r["序号"]); adj = ADJ_OF[no]
    prof_c, prof_p, prof_ln, prof = PROF[tbl]
    ttype, tev = TYPE_OF[tbl]
    band = r["R-A档位"]
    bandtxt = (f"{band}・{r['分值']}分・有裁定×已在册（与 A4 同源）" if band == "A1"
               else f"{band}・{r['分值']}分・有裁定×新建")
    seg = col(r["L3（含归属域）"]).split("｜")
    pp = [x for x in (seg[1] if len(seg) > 1 else "").split("/") if x]
    l3path = "/".join(pp + [seg[0]]) if len(pp) >= 2 else seg[0]
    note = (f"挂接定位=产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7}→「{clean_l4(r['L4'])}」{l3path}"
            f"（{bandtxt}）；判定角色={r['判定角色']}；存量状态={r['存量状态']}；"
            f"裁定={adj}@05_技能底稿/裁定台账.csv:行{ADJ[adj]}@{C_ADJ}；"
            f"表类型证据={tev}（{prof_p.replace(TDIR + '/', '')}:行{prof_ln}@{prof_c}）；"
            f"业务场景={prof['一句话业务场景']}（同源）；数据源类型=mysql；"
            f"常量供给=技能§2（数据治理组/张北海）；被替换旧表名=新登记无替换留空；"
            f"处置=挂接受理登记，待 Owner 审批后执行（本件只填模板不写平台）"
            + ("；⚠该 L4 按技能§1.7.2 整 L4 暂缓（见暂缓清单），本行仅登记物理表，L4 建档须待颗粒度评估结论后执行"
               if clean_l4(r["L4"]) in DEFER_ENT_NAMES else ""))
    ROWS4T.append([len(ROWS4T) + 1, prof["所属系统"], db, tbl, prof["表中文名称"], ttype, "新增挂载", "",
                   "数据治理组", "张北海", "张北海", note])
    for ir in INP_ROWS:
        if ir["表名"] != tbl or ir["数据库名"] != db:
            continue
        key = (db, tbl, ir["字段英文名"])
        ext = EXT_MAP.get(key)
        typ = "" if (ext is None or not col(ext[1]) or col(ext[1]) == "未知") else col(ext[1])
        pk = "" if ext is None else col(ext[2])
        ROWS4F.append([tbl, ir["字段英文名"], typ, ir["字段中名"], pk, ""])

# ==================== ⑤ ====================
ROWS5 = []
for ent in INCLUDE_ENT:
    for d in ENT_ATTR[ent]:
        ROWS5.append([ENT_PATH[ent], ent, "", d["字段中名"], "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "", "",
                      "mysql", d["库"], "", d["表名"], d["字段英文名"]])

# ==================== 暂缓清单 ====================
DEF = []


def drow(tpl, sheet, obj, cat, reason, ptr):
    DEF.append([tpl, sheet, obj, cat, reason, ptr])


WAIT_Q = {10: "第 4 题（跨域沿用 org_地区信息表 vs 本域新建）",
          11: "第 2 题（ADJ-15 落位 L3「AI应用管理」不在 614 在册）",
          13: "第 5 题（ADJ-16 只给域未给 L3，R-A8 四级检索 0 命中）→ 形态 B"}
for r in DEFER_TABLES:
    no = int(r["序号"]); key = r["物理表（表名@库）"]
    cat = "形态 B（L4 已裁·L3 落位待裁）" if no == 13 else "待裁落位（H1）"
    reason = (f"S7 判 {r['R-A档位']} 人工档（{r['分值']} 分）；{WAIT_Q[no]}；禁编造、禁『先填个值』")
    if no == 13:
        reason += "；该行同时覆盖整 L4「电脑号信息」不入 ③/⑤（L4 已裁新建、L3 落位未定）"
    drow("④／③／⑤（本表不入）", "全表", key, cat, reason,
         f"产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7}；产物/S6_定稿台账_生产制造.csv:行{no}@{C_S6}")
for ent, tabs, n, reasons, no in DEFER_ENT:
    if ent == "电脑号信息":
        continue   # 已由 S7 行 13（形态 B）整行登记，避免同一对象重复计数
    if "L3缺失" in reasons and "L4颗粒度" in reasons:
        cat = "L3缺失（跨域待裁）＋L4颗粒度（疑似1:1映射）"
        reason = ("ADJ-16 只给域（信息科技）未给 L3；宿主 L3 不存在（第 5 题）→ 无法填 *L3业务对象；"
                  "且 1 张物理表 + 5 个 L5 属性（≤7）→ 技能§1.7.2 疑似 1:1 映射；整 L4 暂缓入 ③/⑤")
    elif "L4颗粒度" in reasons:
        cat = "L4颗粒度（疑似1:1映射）"
        reason = (f"1 张物理表 + {n} 个 L5 属性（≤7）→ 技能§1.7.2 疑似 1:1 映射，建议评估合并；整 L4 暂缓入 ③/⑤")
    else:
        cat = "L3缺失（跨域待裁）"
        reason = "ADJ-16 只给域未给 L3；宿主 L3 不存在 → 无法填 *L3业务对象；整 L4 暂缓"
    drow("③／⑤（整 L4 不入）", "全表", f"{ent}（{'／'.join(tabs)}）", cat, reason,
         f"产物/S7_挂接方案_生产制造.csv:行{no}@{C_S7}；产物/S6_定稿台账_生产制造.csv:行{no}@{C_S6}；"
         f"05_技能底稿/裁定台账.csv:行{ADJ.get('ADJ-16','?')}@{C_ADJ}；审计/S5_属性级归属明细_生产制造.csv@{C_S5A}")
for k in ALL14:
    tbl, db = k.split("@")
    for r in INP_ROWS:
        if r["表名"] != tbl or r["数据库名"] != db:
            continue
        key = (db, tbl, r["字段英文名"]); ext = EXT_MAP.get(key)
        drow("①数据资产盘点_输入", "物理表-字段明细", f"{db}.{tbl}.{r['字段英文名']}", "无类型外源",
             "字段类型外源全量『未知』（40,868/40,868）→按技能§1.5.2 留空 + 暂缓（禁填『未知』/禁推断）",
             f"输入/生产制造域_全量输入.csv:行{INP_LINE[key]}@{C_INPUT}；盘点输入_标准化模板_20261103.xlsx:行{ext[0] if ext else '未命中'}")
for r in AUTO:
    tbl, db = r["物理表（表名@库）"].split("@")
    for ir in INP_ROWS:
        if ir["表名"] != tbl or ir["数据库名"] != db:
            continue
        key = (db, tbl, ir["字段英文名"]); ext = EXT_MAP.get(key)
        drow("④业务表挂载目录输入", "字段信息", f"{db}.{tbl}.{ir['字段英文名']}", "无类型外源",
             "字段类型外源全量『未知』→按技能§1.5.2 留空 + 暂缓（禁填『未知』/禁推断）",
             f"输入/生产制造域_全量输入.csv:行{INP_LINE[key]}@{C_INPUT}；盘点输入_标准化模板_20261103.xlsx:行{ext[0] if ext else '未命中'}")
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

# ==================== 落盘前置闸门（内容断言，全部针对内存数据）====================
A("S8-P01", "输入基线 S7 a87d40e 可取且 14 行", len(S7) == 14, "14 行", len(S7))
A("S8-P02", "S6 定稿台账 012ebfa 14 行且 md5 前缀=8671a307", len(S6) == 14 and
  hashlib.md5(blob(C_S6, P_S6)).hexdigest().startswith("8671a307"), "14／8671a307",
  f"{len(S6)}／{hashlib.md5(blob(C_S6, P_S6)).hexdigest()[:8]}")
A("S8-P03", "档位直接取 S7：自动 10／复核 0／人工 4", f"{len(AUTO)}/0/{len(MANUAL)}" == "10/0/4",
  "10/0/4", f"{len(AUTO)}/0/{len(MANUAL)}")
A("S8-P04", "人工四行=10/11/13(H1)+14(H2)", [int(r["序号"]) for r in MANUAL] == [10, 11, 13, 14] and
  [r["R-A档位"] for r in MANUAL] == ["H1", "H1", "H1", "H2"], "[10,11,13,14]/[H1,H1,H1,H2]",
  str([int(r["序号"]) for r in MANUAL]) + "/" + str([r["R-A档位"] for r in MANUAL]))
A("S8-P05", "成员集：−公告／＋岗位", "uc_announcement@db_uc_scm" not in ALL14 and
  "por_automate_position_info@portal_02" in ALL14, "公告不在／岗位在",
  f"公告={'uc_announcement@db_uc_scm' in ALL14}；岗位={'por_automate_position_info@portal_02' in ALL14}")
A("S8-P06", "暂缓档位级=3（10/11/13）；14 岗位不进暂缓", len(DEFER_TABLES) == 3 and
  [int(r["序号"]) for r in DEFER_TABLES] == [10, 11, 13], "3／[10,11,13]", str([int(r["序号"]) for r in DEFER_TABLES]))
A("S8-P07", "① 字段行=14 表全量 176", len(ROWS1) == 176, 176, len(ROWS1))
A("S8-P08", "① 物理键集与输入 14 表双向相等", {(r[0], r[1], r[3]) for r in ROWS1} ==
  {(d["数据库名"], d["表名"], d["字段英文名"]) for d in INP_ROWS if f"{d['表名']}@{d['数据库名']}" in ALL14},
  "双向相等", f"交付={len(ROWS1)}")
A("S8-P09", "① 数据源概要 4 库／表数合计 14", len(ROWS1_SRC) == 4 and sum(r[6] for r in ROWS1_SRC) == 14,
  "4／14", f"{len(ROWS1_SRC)}／{sum(r[6] for r in ROWS1_SRC)}")
A("S8-P11", "③ 收录 4 L4 × 物理表 = 6 行", len(ROWS3) == 6, 6, len(ROWS3))
A("S8-P12", "③ 含岗位矩阵信息（L3=内部岗位）", any(r[5] == "岗位矩阵信息" and r[4] == "内部岗位" for r in ROWS3),
  "岗位在 ③", [r[5] for r in ROWS3])
A("S8-P13", "④ 表基本信息=自动档 10 行", len(ROWS4T) == 10, 10, len(ROWS4T))
A("S8-P14", "④ 字段信息=117", len(ROWS4F) == 117, 117, len(ROWS4F))
A("S8-P15", "⑤ 数据行=4 L4 逐字段归属 94", len(ROWS5) == 94, 94, len(ROWS5))
A("S8-P16", "⑤ 含岗位矩阵信息 26 行", sum(1 for r in ROWS5 if r[1] == "岗位矩阵信息") == 26, 26,
  sum(1 for r in ROWS5 if r[1] == "岗位矩阵信息"))
A("S8-P17", "⑤ 不含工作地/电脑号信息（整 L4 暂缓）", all(r[1] not in ("工作地", "电脑号信息") for r in ROWS5),
  "0", sum(1 for r in ROWS5 if r[1] in ("工作地", "电脑号信息")))
A("S8-P18", "暂缓清单分项计数=源集复算", len(DEF) == 303, 303, len(DEF))
A("S8-P19", "③ 同名预检 6 新建名命中 0", sum(1 for n in ents if n in L4_014 or n in L4_MIX) == 0, "0",
  sum(1 for n in ents if n in L4_014 or n in L4_MIX))
A("S8-P20", "③ L1/L2/L3 三元组 ∈ 014 实路径", all(f"/业务数据目录/{r[2]}/{r[3]}/{r[4]}" in PATH_014 for r in ROWS3),
  "6/6", sum(1 for r in ROWS3 if f"/业务数据目录/{r[2]}/{r[3]}/{r[4]}" in PATH_014))
A("S8-P21", "③ L3 ∈ 014 ∧ ∈ 614", all(r[4] in L3_014 and r[4] in L3_614 for r in ROWS3), "6/6",
  sum(1 for r in ROWS3 if r[4] in L3_014 and r[4] in L3_614))
A("S8-P22", "名称列纯度（①③④⑤ 名称列无 @／、／；）",
  all(not PURE_BAD.search(str(x)) for r in ROWS1 for x in (r[0], r[1], r[3])) and
  all(not PURE_BAD.search(str(r[5])) and not PURE_BAD.search(str(r[7])) for r in ROWS3) and
  all(not PURE_BAD.search(str(r[2])) and not PURE_BAD.search(str(r[3])) for r in ROWS4T) and
  all(not PURE_BAD.search(str(r[24])) and not PURE_BAD.search(str(r[25])) for r in ROWS5), "违规 0", "0")
A("S8-P23", "路径纯净（⑤ 无『只建/挂靠/（/｜』）",
  all(not re.search(r"只建|挂靠|（|）|\|｜", str(r[0])) for r in ROWS5), "违规 0",
  sum(1 for r in ROWS5 if re.search(r"只建|挂靠|（|）|\|｜", str(r[0]))))
A("S8-P24", "/13 历史对照零进入（全部内存文本）",
  not any(HIST_BAD.search(str(x)) for r in ROWS1 + ROWS3 + ROWS4T + ROWS4F + ROWS5 for x in r), "命中 0",
  sum(1 for r in ROWS1 + ROWS3 + ROWS4T + ROWS4F + ROWS5 for x in r if HIST_BAD.search(str(x))))
A("S8-P25", "暂缓行均有原因＋来源指针", all(len(d) == 6 and d[4] and d[5] for d in DEF), "303/303", len(DEF))

fails = [a for a in ASSERT if a[4] != "PASS"]
if fails:
    print("GATE FAIL — 未写任何交付文件：")
    for f in fails:
        print(" ", f)
    sys.exit(1)

# ==================== 建簿（内存）＋ 填值 ====================
wb1 = openpyxl.load_workbook(T1)
ws = wb1["数据源概要"]
for rr in range(2, ws.max_row + 1):
    for cc in range(1, ws.max_column + 1):
        ws.cell(rr, cc).value = None
for i, vals in enumerate(ROWS1_SRC, 2):
    for cc, v in enumerate(vals, 1):
        ws.cell(i, cc).value = v
        ws.cell(i, cc).alignment = Alignment(vertical="top", wrap_text=True)
ws1f = wb1["物理表-字段明细"]
for rr in range(2, ws1f.max_row + 1):
    for cc in range(1, ws1f.max_column + 1):
        ws1f.cell(rr, cc).value = None
for i, vals in enumerate(ROWS1, 2):
    for cc, v in enumerate(vals, 1):
        ws1f.cell(i, cc).value = v
        ws1f.cell(i, cc).alignment = Alignment(vertical="top", wrap_text=True)

wb2 = openpyxl.load_workbook(T2)
ws2 = wb2["L3变更申请明细"]
for rr in range(2, ws2.max_row + 1):
    for cc in range(1, ws2.max_column + 1):
        ws2.cell(rr, cc).value = None
if "情况说明" in wb2.sheetnames:
    del wb2["情况说明"]
wsx = wb2.create_sheet("情况说明")
for i, (a, b) in enumerate(INFO2, 1):
    wsx.cell(i, 1).value = a
    wsx.cell(i, 2).value = b
    wsx.cell(i, 1).font = Font(bold=(i == 1))
    wsx.cell(i, 2).alignment = Alignment(vertical="top", wrap_text=True)
wsx.column_dimensions["A"].width = 18
wsx.column_dimensions["B"].width = 120

wb3 = openpyxl.load_workbook(T3)
ws3 = wb3["变更申请明细"]
for rr in range(2, ws3.max_row + 1):
    for cc in range(1, ws3.max_column + 1):
        ws3.cell(rr, cc).value = None
for i, vals in enumerate(ROWS3, 2):
    for cc, v in enumerate(vals, 1):
        ws3.cell(i, cc).value = v
        ws3.cell(i, cc).alignment = Alignment(vertical="top", wrap_text=True)
if "同名预检留痕" in wb3.sheetnames:
    del wb3["同名预检留痕"]
wsp = wb3.create_sheet("同名预检留痕")
hits = {n: (n in L4_014, n in L4_MIX) for n in ents}
PRE = [
    ("同名冲突预检执行留痕（生产制造域 S8 重出，技能§3）", None),
    ("主源", f"014 平台导出目录 {P_014}（{len(_014)-1:,} 行；L4 名集 {len(L4_014):,} 个 @{C_014} md5 {md5f(REPO+'/'+P_014)}）"),
    ("备用源", f"{P_MIX}（{len(_mix)-1:,} 数据行；L4 名集 {len(L4_MIX):,} 个 @{C_MIX} md5 {md5f(REPO+'/'+P_MIX)}）"),
    ("待检名称数", f"{len(ents)}——新建实体全量：{'／'.join(ents)}（按 L4 名去重）"),
    ("命中数", f"0（014 命中 {sum(1 for n in ents if hits[n][0])}；混合命中 {sum(1 for n in ents if hits[n][1])}；按 L4 名去重口径）"),
    ("逐名结果", "；".join(f"{n}:014={'命中' if hits[n][0] else '未命中'}/混合={'命中' if hits[n][1] else '未命中'}" for n in ents)),
    ("正反探针", f"正向：在册名「品牌信息映射关系表」命中 014={('品牌信息映射关系表' in L4_014)}／混合={('品牌信息映射关系表' in L4_MIX)}（证明预检集有效）；反向：新建名全未命中"),
    ("处置", "6 个新建名均未命中存量 L4 名集；工作地/电脑号信息 因 L4颗粒度/L3缺失另转暂缓（见暂缓清单）"),
]
for i, (a, b) in enumerate(PRE, 1):
    wsp.cell(i, 1).value = a
    wsp.cell(i, 2).value = b
    wsp.cell(i, 1).font = Font(bold=(i == 1))
    wsp.cell(i, 2).alignment = Alignment(vertical="top", wrap_text=True)
wsp.column_dimensions["A"].width = 18
wsp.column_dimensions["B"].width = 130
if "情况说明" in wb3.sheetnames:
    del wb3["情况说明"]
wsc = wb3.create_sheet("情况说明")
INFO3 = [
    ("③收录边界·情况说明（生产制造域 S8 重出）", None),
    ("收录集", "环节7『新建』通道且过同名预检 = 新建实体 6 → 收录 4 个 L4 × 物理表 = 6 行"),
    ("收录明细", "／".join(f"{e}（{ENT_PATH[e]}；{len(ENT_TABLES[e])} 表）" for e in INCLUDE_ENT)),
    ("暂缓①", "工作地（itg_worksite@db_uc_scm）：1 张物理表 + 4 个 L5 属性 → 技能§1.7.2 疑似 1:1 映射 → 整 L4 暂缓"),
    ("暂缓②", "电脑号信息（itg_empwcode@db_uc_scm）：形态 B——L4 已裁新建、L3 落位待裁（第 5 题）→ 整 L4 暂缓"),
    ("岗位矩阵信息", "L4 新建（L3=内部岗位）已进本表与 ⑤；其「导入中间态」观察项结论=转裁（S6 §6b），原样见填写说明第七节"),
    ("同名预检", "6 个新建名 vs 014 L4 名集 3,040 ∪ 混合 2,964：命中 0"),
    ("L2 口径", "L1/L2 取 014 平台实路径；「生产标签」∈ 014 L2 全集（51 值）但不在模板下拉（65 值，模板滞后）——按技能§4『③L2∈014目录L2枚举全集』判定，非越界"),
    ("存量沿用不填", "品牌信息映射关系表／org_地区信息表／HR职级／应用／主品牌与子品牌对应信息 为在册既有 L4，属存量挂接，不产生 L4 变更申请"),
]
for i, (a, b) in enumerate(INFO3, 1):
    wsc.cell(i, 1).value = a
    wsc.cell(i, 2).value = b
    wsc.cell(i, 1).font = Font(bold=(i == 1))
    wsc.cell(i, 2).alignment = Alignment(vertical="top", wrap_text=True)
wsc.column_dimensions["A"].width = 18
wsc.column_dimensions["B"].width = 130

wb4 = openpyxl.load_workbook(T4)
ws4 = wb4["表基本信息"]
for rr in range(2, ws4.max_row + 1):
    for cc in range(1, ws4.max_column + 1):
        ws4.cell(rr, cc).value = None
for i, vals in enumerate(ROWS4T, 2):
    for cc, v in enumerate(vals, 1):
        ws4.cell(i, cc).value = v
        ws4.cell(i, cc).alignment = Alignment(vertical="top", wrap_text=True)
set_dv(ws4, f"F2:F{max(100, ws4.max_row)}", "主数据表,事务数据表,配置表,日志表,临时表,其他", "表类型（六值）")
set_dv(ws4, f"G2:G{max(100, ws4.max_row)}", "新增挂载,替换旧表", "操作场景")
ws4f = wb4["字段信息"]
for rr in range(2, ws4f.max_row + 1):
    for cc in range(1, ws4f.max_column + 1):
        ws4f.cell(rr, cc).value = None
for i, vals in enumerate(ROWS4F, 2):
    for cc, v in enumerate(vals, 1):
        ws4f.cell(i, cc).value = v
        ws4f.cell(i, cc).alignment = Alignment(vertical="top", wrap_text=True)

wb5 = openpyxl.load_workbook(T5)
ws5 = wb5["逻辑实体"]
for rr in range(3, ws5.max_row + 1):
    for cc in range(1, ws5.max_column + 1):
        ws5.cell(rr, cc).value = None
for i, vals in enumerate(ROWS5, 3):
    for cc, v in enumerate(vals, 1):
        ws5.cell(i, cc).value = v
        ws5.cell(i, cc).alignment = Alignment(vertical="top", wrap_text=True)

# ---- 落盘前：内存簿断言（表头/示例/U+FFFD）----
hdr_equal = True
for t, sh, wbx in ((T1, "数据源概要", wb1), (T1, "物理表-字段明细", wb1), (T2, "L3变更申请明细", wb2),
                   (T3, "变更申请明细", wb3), (T4, "表基本信息", wb4), (T4, "字段信息", wb4), (T5, "逻辑实体", wb5)):
    wbo = openpyxl.load_workbook(t, read_only=True)
    a = [col(c) for c in next(wbo[sh].iter_rows(values_only=True))]
    wbo.close()
    b = [col(wbx[sh].cell(1, c).value) for c in range(1, len(a) + 1)]
    if a != b:
        hdr_equal = False
A("S8-P26", "7 个数据 sheet 表头与原件逐字＋列序", hdr_equal, "7/7", "7/7" if hdr_equal else "差异")
A("S8-P27", "内存簿无『（示例）』残留",
  not any("（示例）" in str(wbx[sh].cell(r, c).value or "")
          for wbx, sh in ((wb1, "数据源概要"), (wb1, "物理表-字段明细"), (wb2, "L3变更申请明细"),
                          (wb3, "变更申请明细"), (wb4, "表基本信息"), (wb4, "字段信息"), (wb5, "逻辑实体"))
          for r in range(1, wbx[sh].max_row + 1) for c in range(1, wbx[sh].max_column + 1)), "0", "0")
A("S8-P28", "内存簿 U+FFFD = 0",
  not any("�" in str(wbx[sh].cell(r, c).value)
          for wbx, sh in ((wb1, "数据源概要"), (wb1, "物理表-字段明细"), (wb2, "L3变更申请明细"),
                          (wb3, "变更申请明细"), (wb4, "表基本信息"), (wb4, "字段信息"), (wb5, "逻辑实体"))
          for r in range(1, wbx[sh].max_row + 1) for c in range(1, wbx[sh].max_column + 1)
          if wbx[sh].cell(r, c).value is not None), "0", "0")

fails2 = [a for a in ASSERT if a[4] != "PASS"]
if fails2:
    print("GATE FAIL（内存簿）— 未写任何交付文件：")
    for f in fails2:
        print(" ", f)
    sys.exit(1)

# ==================== 写盘 ====================
save(wb1, F1)
save(wb2, F2)
save(wb3, F3)
save(wb4, F4)
save(wb5, F5)
with open(FD, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(DEF, 1):
        w.writerow([i] + row)

S6B = ("**【观察项·不阻断】** 本表具导入中间态特征：`sheet表名`／`版本号：日期+时间戳`／`创建用户`，"
       "表名即「excel生成原始岗位表」，另含 `图片保护json`（权限配置）、`利润指标`（单个考核数值）。"
       "ADJ-17 判其业务表用的是 R-A19 **L2（受控标识≥5）——L2 只回答「是不是业务表」，不回答「是不是干净业务对象」**。"
       "建议 S5/S6 建 L4 时复核实体性质；本环不裁，仅留痕（S6 复核实体性质，本环不裁）")
MD = f"""# bdc 五件模板填写说明（生产制造域·MUL-113·S8 重出·新成员集）

> 执行者：template-formatter｜任务 MUL-113 S8 重出
> 输入基线：S7 `{C_S7}`（14 行）｜S6 定稿 `{C_S6}`（`8671a307…` 冻结版）｜S6 复签 `{C_S6S}`｜规则 **K16@{C_ADJ}**（ADJ-19 待观察，本批不适用）
> 边界核对 **AA-10/SS-05（bdc-template-filling）｜结论=边界内｜依据=2026-11-08 E2E-V2 R3-S8/S9（仓内可取）**
> 三重防线：值级五条（§1.5）＋名称/路径纯度（§1.5.6／§1.7.1）＋L4 颗粒度（§1.7.2）｜红线：只填模板不写平台

## 一、基线（逐件钉 commit）

| 输入 | commit | 实测 |
|---|---|---|
| S7 挂接方案（主输入） | `{C_S7}` | 14 行；三档 **10/0/4**；md5 `{md5f(REPO+'/'+P_S7)}` |
| S6 定稿台账 | `{C_S6}` | 14 行；md5 `{md5f(REPO+'/'+P_S6)}`；复签 `{C_S6S}` |
| S5 属性级归属明细 | `{C_S5A}` | 176 行（含岗位 26 行） |
| 输入全量 CSV | `{C_INPUT}` | 655 字段行／62 表 |
| 表画像 P1／P2 | `{C_PROF1}`／`{C_PROF2}` | 系统名口径源；14 表「是否非业务表」全=否 |
| 裁定台账 | `{C_ADJ}` | ADJ-09~17 逐条在册 |

**成员集变化**：公告 `uc_announcement@db_uc_scm` 出业务面（ADJ-17 待裁期间不占本批成员）；岗位 `por_automate_position_info@portal_02` 进（ADJ-17/R-A19 L2 判业务表，S3/S4 改判 L3 沿用＋L4 新建）。

## 二、档位事实（直接取自 S7，未自行推算）

| 档 | 行数 | 序号 |
|---|---:|---|
| 高置信自动（A1×4＋A4×6） | **10** | 1,2,3,4,5,6,7,8,9,12 |
| 复核建议 | **0** | — |
| 人工裁决 | **4** | 10,11（H1 待裁）／13（H1 形态 B）／14（H2 定稿·新建） |

**暂缓（档位级）3**：`org_organ_region`／`t_ai_feedback`（决策待裁）＋`itg_empwcode`（形态 B）。
**岗位矩阵信息不进暂缓**：S6 定稿新建实体，L4 新建（L3=内部岗位）→ 进 ③/⑤。

## 三、逐模板来源映射

### ① `S8_①数据资产盘点_输入_生产制造.xlsx`
- **[数据源概要] 4 行**：{'、'.join(f"{d} {v['tables']} 表/{v['fields']} 字段行" for d, v in DB_STAT.items())} → 表数合计 **14**、字段行 **176**。
- **[物理表-字段明细] 176 行**＝14 表全量字段（与输入 `(库,表,字段)` 集双向相等）；表注释/字段注释/主外键＝源零改写；字段类型**全留空**（外源全『未知』）；备注逐行带 `输入/生产制造域_全量输入.csv:行N@{C_INPUT}` 回源指针。

### ② `S8_②L3变更申请_生产制造.xlsx`（空表＋情况说明）
- **0 数据行**：T5 候选 P1/P2 均「待南山终审」→ 本域 T5 已终审通过项 = 0；未引用他域结论。

### ③ `S8_③L4L5变更申请_生产制造.xlsx`（6 行＋同名预检留痕＋情况说明）
- 4 个 L4 × 物理表 **6 行**：{'／'.join(f"{e}（{len(ENT_TABLES[e])} 表）" for e in INCLUDE_ENT)}
- L1/L2/L3 取 014 平台实路径；L4 名以「信息」收尾；被合并/替代/L5 两列全空。
- **岗位矩阵信息**：L4 新建、归属 L3「内部岗位」；其导入中间态观察项结论见第七节。

### ④ `S8_④业务表挂载目录输入_生产制造.xlsx`（10 表＋117 字段行）
- **[表基本信息] 10 行**＝S7 自动档 1-9,12；**人工 4 行不入 ④**（3 行进暂缓；岗位按派发单只进 ③/⑤）。
- 备注逐行写明挂接定位（S7 行号＋L4＋L3 路径＋档位分值＋判定角色）、裁定号＋台账行号@{C_ADJ}、表类型证据＋画像行号、业务场景原文、数据源类型、常量供给、「待 Owner 审批后执行（本件只填模板不写平台）」。
- **[字段信息] 117 行**＝10 表字段；字段类型全留空＋逐行暂缓；3 行注释无中文源留空＋暂缓。

### ⑤ `S8_⑤逻辑实体导入_L4新增_生产制造.xlsx`（94 行）
- 行粒度＝（逻辑实体×逻辑属性×物理字段）逐字段归属；4 个 L4：{'／'.join(f"{e} {len(ENT_ATTR[e])} 行" for e in INCLUDE_ENT)}。
- 仅填必填三列＋物理定位 22~26 列；5 组枚举列全留空；行 2 列说明保留，数据自第 3 行起。
- **工作地（4 属性）／电脑号信息（5 属性）整 L4 暂缓**，不入本件。

## 四、行数对账

| 模板 | 交付 | 暂缓／去向 | 对账基准 |
|---|---:|---|---|
| ①数据源概要 | 4 | — | 14 表分布 4 库 |
| ①物理表-字段明细 | 176 | 176（类型空）＋3（注释空） | 输入 14 表全量字段 176 |
| ②L3变更申请 | 0 | — | 本域 T5 通过项 0 |
| ③L4L5变更申请 | 6 | 工作地 1＋电脑号信息 1（整 L4） | 新建 6 实体 − 2 = 4 L4 |
| ④表基本信息 | 10 | 待裁 3（不入 ④） | S7 自动 10＋复核 0 |
| ④字段信息 | 117 | 117（类型空）＋3（注释空） | 自动档 10 表字段 117 |
| ⑤逻辑实体导入 | 94 | 工作地 4＋电脑号信息 5 | 新建实体属性域 94+9=103 |

暂缓清单 **{len(DEF)} 行**：待裁 H1=2｜形态 B=1｜L4颗粒度=1｜无类型外源=293（①176＋④117）｜注释无中文=6（①3＋④3）。

## 五、供给缺口与口径（逐条披露，非例外）

1. **字段类型全留空**：外源 40,868/40,868 全『未知』→ 按技能§1.5.2 留空＋逐行暂缓；禁填『未知』、禁推断。
2. **③ L2「生产标签」不在模板下拉**：014 实路径 `生产制造/生产标签/箱条码信息` 的 L2 ∈ 014 L2 全集（51 值），模板下拉（65 值）滞后；按技能§4 判非越界。**导入前请运营确认平台下拉已同步**。
3. **⑤ 同 L4 内 L5 重名**：主表/从表同名属性各映射不同物理字段，行粒度决定保留重复行；唯一性断言以（实体×表×字段）为口径。
4. **④ 不含岗位矩阵信息**：派发单明确「岗位矩阵信息进 ③/⑤」；④ 收录边界=自动+复核两档，故岗位不在 ④。若需 ④ 一并登记该物理表，按一行补充即可（请指示）。
5. **《模板常量表》未入库**：需求提出部门＝数据治理组，需求对接人/数据治理对接人＝张北海（技能§2）。
6. **② 空表非漏填**：见 §三②。

## 六、历史对照与 U+FFFD

- **历史对照零进入**：五件模板＋暂缓清单逐格扫描「历史百分比 + 十三分母比值」两类标记，命中 0（S9 断言 R0-8）。
- **U+FFFD 四分母**：生成后回读 7 件 → 应扫 7／实读 7／读失败 0／违例 0（S9 断言 R0-9）。

## 七、岗位矩阵信息·导入中间态观察项（S6 §6b 原样带出，结论=转裁）

{S6B}

**§6b 三值结论（S6 本环填写）**：复核结论=**转裁**（既非「通过」亦非「不通过」）；理由=本环判定范围只有「是不是业务表」，R-A19/L2 已答「是」；「是不是干净业务对象／数据是否需清洗」属入湖治理环节，不在本域验证的判定权限内，强行下结论即越权；转裁去向=裁定方（南山）／入湖治理环节，须另立裁定；复核时点 commit=`79f0c97`／`ef7dffe`／`1fa509e`。

## 八、自检与自证

- 构建：`审计/S8_执行脚本.py`（**落盘前置闸门**：{len(ASSERT)} 条内容断言全 PASS 才写盘；`审计/S8_断言输出.csv`）
- 全量终检：`审计/S9_全量终检.py` → `审计/S9_断言输出.csv`
- 官方规则逐条：`审计/S9_官方规则落点_逐条声明.csv`
- 闸门注入验证：`审计/S9_突变测试.py` → `审计/S9_突变测试_官方规则终检.csv`
- 幂等：归一化 zip 时间戳后重跑 md5 全等
- md5 清单：`审计/S8_md5清单_生产制造.txt`

## 九、R-D1 状态

| 步 | 状态 |
|---|---|
| ① 全量终检 | 完成（全量非抽样） |
| ② 问题全修 | 按终检结果 |
| ③ 独立复查 | **待 catalog-lead 指派 qc-auditor 全量重跑签章（本席不自签、不 ping）** |
| ④ 100% 通过才交付 | 自查全绿；独立复查通过后方可交南山 |

重跑：
```
python3 "20261108_生产制造域验证/审计/S8_执行脚本.py"
python3 "20261108_生产制造域验证/审计/S9_全量终检.py"
python3 "20261108_生产制造域验证/审计/S9_突变测试.py"
```
"""
if HIST_BAD.search(MD) or "�" in MD:
    print("GATE FAIL：填写说明含历史对照标记或 U+FFFD")
    sys.exit(1)
with open(FM, "w", encoding="utf-8") as f:
    f.write(MD)


# ==================== 生成后回读：U+FFFD 四分母 ====================
def scan_ufffd(paths):
    should = len(paths); read_ok = 0; read_fail = []; viol = []
    for p in paths:
        try:
            if p.endswith(".xlsx"):
                wb = openpyxl.load_workbook(p, data_only=True)
                texts = [str(v) for wsx_ in wb.worksheets for row in wsx_.iter_rows(values_only=True) for v in row if v is not None]
                wb.close()
            else:
                texts = [open(p, encoding="utf-8-sig").read()]
            read_ok += 1
            if any("�" in t for t in texts):
                viol.append(os.path.basename(p))
        except Exception as e:
            read_fail.append((os.path.basename(p), repr(e)))
    return should, read_ok, read_fail, viol


should, read_ok, read_fail, viol = scan_ufffd(PRODUCTS)
if read_fail or viol:
    for p in PRODUCTS:
        try:
            os.remove(p)
        except OSError:
            pass
    print(f"GATE FAIL（回读）：应扫={should} 实读={read_ok} 读失败={len(read_fail)} 违例={len(viol)}；已删除交付文件")
    print(read_fail, viol)
    sys.exit(1)

# ==================== 断言输出 + md5 ====================
with open(f"{AUD}/S8_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "检查项", "期望", "实测", "结论"])
    for a in ASSERT:
        w.writerow(a)
prods = {os.path.basename(p): md5f(p) for p in PRODUCTS}
with open(f"{AUD}/S8_md5清单_生产制造.txt", "w", encoding="utf-8") as f:
    for k, v in prods.items():
        f.write(f"{v}  {k}\n")

print(json.dumps({"assert": len(ASSERT), "fail": [a for a in ASSERT if a[4] != "PASS"],
                  "counts": {"row1": len(ROWS1), "row1src": len(ROWS1_SRC), "row3": len(ROWS3),
                             "row4t": len(ROWS4T), "row4f": len(ROWS4F), "row5": len(ROWS5),
                             "defer": len(DEF), "include_ent": INCLUDE_ENT,
                             "defer_ent": [(d[0], d[3]) for d in DEFER_ENT],
                             "auto": len(AUTO), "manual": len(MANUAL)},
                  "ufffd": {"应扫": should, "实读": read_ok, "读失败": len(read_fail), "违例": len(viol)},
                  "md5": prods}, ensure_ascii=False, indent=1))
