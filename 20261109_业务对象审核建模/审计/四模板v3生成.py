# -*- coding: utf-8 -*-
"""MUL-122 四模板 v3 生成（按 L4 定稿 67 实体重出 ①-⑤）
执行者：template-formatter｜任务：MUL-122（catalog-lead 派发，QC fbd80a4 PASS 后放行）

输入基线（P1，逐件钉 commit，开工前 git diff 实测零差）：
  唯一实体源 L4定稿清单_59对象.csv        @351a640（67 实体 / 59 L3 / 1,131 属性）
  逐对裁决表 L4语义复核_裁决表.csv        @53bbc29（26 行）
  机械归并复核 L4语义复核_机械合并复核.csv @75c91c4
  同名异源登记 L4语义复核_同名异源登记.csv @351a640（7 行，末行跨实体汇总）
  QC 增量复检 03_审计/抽检记录_MUL-123_351a640_20261109.csv @fbd80a4

口径（派发单 §本轮新增口径）：
  ⑤ 采用「（英文名 × 中文名）对并集口径」= 1,131 + 18 = 1,149 行；18 处差额逐条断言。
  从属表 11 张不各占 L4 行，属性并入父实体，来源备注标明物理表归属。
  文案表 content 三义全保留（文案内容 / 入参JSON串 / 元素内容）。
  show_status 源中名乱码 → 写「待数据 Owner 补正」，不造句。

红线：只填模板不写平台；每个值可溯源；无源即转暂缓；改值不跨域。
重跑：python3 "20261109_业务对象审核建模/审计/四模板v3生成.py"
幂等：固定 workbook 时间戳 + zip 时间归一，重跑 md5 不变。
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
import zipfile
from collections import Counter, OrderedDict, defaultdict
from datetime import datetime

import openpyxl
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_业务对象审核建模"
OUT = f"{REPO}/{TDIR}/产物/四模板_v3"
AUD = f"{REPO}/{TDIR}/审计"
TPL = f"{REPO}/04_知识/官方模板原件"

# ---------------- 基线 commit（P1 点名） ----------------
C_L4 = "351a640"      # 唯一实体源 67
C_RULE = "53bbc29"    # 裁决表 26 行
C_MERGE = "75c91c4"   # 机械归并复核
C_SAME = "351a640"    # 同名异源登记 7 行
C_QC = "fbd80a4"      # QC 增量复检 32 断言 0 FAIL
C_META = "1d6ea75"    # 需要挂载表元数据
C_PROF = "1d6ea75"    # 画像 591
C_EXT = "56f8244"     # 盘点输入标准化模板（字段类型外源）
C_014 = "5fa4a97"     # 平台四目录
C_MIX = "1d6ea75"     # 混合目录（备用同名源）
C_OBJ = "3d19298"     # 614 业务对象
C_AUTO = "df47369"    # 自动裁定最终导入集
C_PROOF = "66a2f7a"   # 业务对象充分论证 75 条
C_LIB = "1d6ea75"     # 数据库L1L2建议（元数据同簿）

P_L4 = f"{TDIR}/产物/L4定稿清单_59对象.csv"
P_RULE = f"{TDIR}/产物/L4语义复核_裁决表.csv"
P_MERGE = f"{TDIR}/产物/L4语义复核_机械合并复核.csv"
P_SAME = f"{TDIR}/产物/L4语义复核_同名异源登记.csv"
P_QC = f"03_审计/抽检记录_MUL-123_351a640_20261109.csv"
P_META = "04_知识/需要挂载表_元数据补全_20261103.xlsx"
P_PROF = "04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
P_014 = "04_知识/平台四目录/业务目录.xlsx"
P_MIX = "04_知识/业务数据目录_混合20261103.xlsx"
P_OBJ = "04_知识/平台四目录/业务对象20261105.xlsx"
P_AUTO = f"{TDIR}/产物/自动裁定_最终导入集.csv"
P_PROOF = f"{TDIR}/产物/业务对象充分论证_75条.csv"

T1 = f"{TPL}/数据资产盘点_输入模板.xlsx"
T2 = f"{TPL}/业务目录L3变更申请模版.xlsx"
T3 = f"{TPL}/业务目录L4L5变更申请模版.xlsx"
T4 = f"{TPL}/业务表挂载目录输入模版.xlsx"
T5 = f"{TPL}/逻辑实体导入模板_20261102141357.xlsx"

F1 = f"{OUT}/①数据资产盘点_输入_20261109.xlsx"
F2 = f"{OUT}/②L3变更申请_20261109.xlsx"
F3 = f"{OUT}/③L4L5变更申请_20261109.xlsx"
F4 = f"{OUT}/④业务表挂载目录输入_20261109.xlsx"
F5 = f"{OUT}/⑤逻辑实体导入_67实体_20261109.xlsx"
FD = f"{OUT}/暂缓清单.csv"
FM = f"{OUT}/填写说明.md"
PRODUCTS = [F1, F2, F3, F4, F5, FD, FM]

FIXED_DT = datetime(2026, 11, 9, 0, 0, 0)
CJK = re.compile(r"[一-鿿]")
PURE_BAD = re.compile(r"[@、；;]")
MOJI = re.compile(r"[æåçäéèïð¤\u0080-\u009f�]")  # 实测乱码字符集（不含 ×/÷）

ASSERT = []


def A(no, group, item, cond, expect, actual):
    ASSERT.append([no, group, item, str(expect), str(actual), "PASS" if cond else "FAIL"])
    return bool(cond)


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


def csv_rows_text(text):
    lines = text.decode("utf-8-sig").splitlines()
    H = [h.strip().lstrip("﻿") for h in next(csv.reader(io.StringIO(lines[0])))]
    out = []
    for i, ln in enumerate(lines[1:], 2):
        if ln.strip():
            r = next(csv.reader(io.StringIO(ln)))
            out.append((i, {H[j]: (r[j] if j < len(r) else "") for j in range(len(H))}))
    return H, out


def csv_rows(c, p):
    return csv_rows_text(blob(c, p))


def xrows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    d = list(wb[sheet].iter_rows(values_only=True))
    wb.close()
    return d


def xload(path, sheet):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet]
    d = [[ws.cell(r, c).value for c in range(1, ws.max_column + 1)] for r in range(1, ws.max_row + 1)]
    wb.close()
    return d


def hdr(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True)
    h = [c for c in next(wb[sheet].iter_rows(values_only=True))]
    wb.close()
    return [col(x) for x in h]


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
                           r"\g<1>2026-11-09T00:00:00Z\g<2>", t)
                t = re.sub(r"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                           r"\g<1>2026-11-09T00:00:00Z\g<2>", t)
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


# ==================== P1 输入基线校验 ====================
os.makedirs(OUT, exist_ok=True)


def baseline_check(path, commit, label):
    r = subprocess.run(["git", "-C", REPO, "diff", "--quiet", commit, "--", path])
    A(f"P1-{label}", "P1 基线", f"{os.path.basename(path)} 工作树 == {commit}",
      r.returncode == 0, "零差", "零差" if r.returncode == 0 else "有差异")
    return r.returncode == 0


base_ok = all([
    baseline_check(P_L4, C_L4, "1"),
    baseline_check(P_RULE, C_RULE, "2"),
    baseline_check(P_MERGE, C_MERGE, "3"),
    baseline_check(P_SAME, C_SAME, "4"),
    baseline_check(P_QC, C_QC, "5"),
    baseline_check(P_META, C_META, "6"),
    baseline_check(P_EXT, C_EXT, "7"),
    baseline_check(P_014, C_014, "8"),
    baseline_check(P_PROF, C_PROF, "9"),
])
if not base_ok:
    print("P1 基线不一致，停止（按纪律 @catalog-lead）")
    for a in ASSERT:
        print(a)
    sys.exit(2)

# ==================== 源加载 ====================
L4_H, L4 = csv_rows(C_L4, P_L4)
L4_LN = {d["L4逻辑实体"]: ln for ln, d in L4}
ENTS = [d["L4逻辑实体"] for _, d in L4]
L3_ORDER = list(dict.fromkeys(d["L3业务对象"] for _, d in L4))
RULE = [d for _, d in csv_rows(C_RULE, P_RULE)[1]]
MERGE = [d for _, d in csv_rows(C_MERGE, P_MERGE)[1]]
SAME = [d for _, d in csv_rows(C_SAME, P_SAME)[1]]
AUTO = csv_rows(C_AUTO, P_AUTO)[1]
PROOF = csv_rows(C_PROOF, P_PROOF)[1]

AUTO_OF = {}
for ln, d in AUTO:
    AUTO_OF.setdefault(d["最终L3名"], (ln, d))
PROOF_OF = {}
for ln, d in PROOF:
    PROOF_OF.setdefault(d["L3名称"], (ln, d))

# 元数据（82 表去重字段）
_META = xrows(P_META, "补全后全量")
MH = {h: i for i, h in enumerate(_META[0])}
META = defaultdict(list)
for r in _META[1:]:
    db, tb = col(r[MH["数据库名"]]), col(r[MH["表名"]])
    en, cn = col(r[MH["字段英文名"]]), col(r[MH["字段中名"]])
    tc = col(r[MH["表中文名"]])
    META[(db, tb)].append((en, cn, tc))

# 画像
_PROF = xrows(P_PROF, "表画像591")
PH = {h: i for i, h in enumerate(_PROF[0])}
PROF = {}
for i, r in enumerate(_PROF[1:], 2):
    if r[PH["表英文名称"]]:
        PROF[(col(r[PH["数据库名"]]), col(r[PH["表英文名称"]]))] = {
            "line": i, "system": col(r[PH["所属系统"]]), "scene": col(r[PH["一句话业务场景"]]),
            "role": col(r[PH["表的作用"]]), "nonbiz": col(r[PH["是否非业务表"]]),
        }

# 外源字段类型 / 主键
_EXT = xrows(P_EXT, "物理表-字段明细")
EH = {h: i for i, h in enumerate(_EXT[0])}
EXT = {}
for i, r in enumerate(_EXT[1:], 2):
    if r[EH["数据库名"]]:
        EXT[(col(r[EH["数据库名"]]), col(r[EH["表名"]]), col(r[EH["字段名"]]))] = {
            "line": i, "type": col(r[EH["字段类型"]]), "pk": col(r[EH["是否主键/外键"]]),
        }
_EXTSUM = xrows(P_EXT, "数据源概要")
ESH = {h: i for i, h in enumerate(_EXTSUM[0])}
EXTSUM = {}
for r in _EXTSUM[1:]:
    if r[ESH["数据库名"]]:
        EXTSUM[col(r[ESH["数据库名"]])] = {k: col(r[i]) for k, i in ESH.items()}

# 014 目录
_O = xrows(P_014, "0")
OH = [col(x) for x in _O[0]]
OI_DIR, OI_L4 = OH.index("*所属目录"), OH.index("*逻辑实体名称")
L4_014, PATH_014, PAIR_014, L3_014 = set(), set(), set(), set()
for r in _O[1:]:
    if r[OI_L4]:
        L4_014.add(col(r[OI_L4]))
    p = col(r[OI_DIR])
    if p:
        PATH_014.add(p)
        seg = [x for x in p.split("/") if x]
        if len(seg) >= 4:
            PAIR_014.add((seg[1], seg[2]))
            L3_014.add(seg[3])

_MIX = xrows(P_MIX, "业务数据目录")
MXH = {col(x): i for i, x in enumerate(_MIX[0])}
L4_MIX, L3_MIX, MIX_TP = set(), set(), set()
for r in _MIX[1:]:
    v = r[MXH["*L4：逻辑实体名称"]]
    if v:
        L4_MIX.add(col(v))
    v3 = r[MXH["L3：业务对象"]]
    if v3:
        L3_MIX.add(col(v3))
    if r[MXH["关联数据表"]]:
        MIX_TP.add((col(r[MXH["数据库"]]).lower(), col(r[MXH["关联数据表"]]).lower()))

_OBJ = xrows(P_OBJ, "0")
OBH = [col(x) for x in _OBJ[0]]
L3_614 = {col(r[OBH.index("*L3")]) for r in _OBJ[1:] if r[OBH.index("*L3")]}

# ==================== 派生：实体 × 物理表 × 字段 ====================
def split_tables(v):
    return [x.strip() for x in str(v).replace("、", "；").split("；") if x.strip()]


ENT = OrderedDict()
for ln, d in L4:
    ent = d["L4逻辑实体"]
    tabs = split_tables(d["物理表清单"])
    ENT[ent] = {
        "line": ln, "l1": d["L1"], "l2": d["L2"], "l3": d["L3业务对象"],
        "action": d["复核动作"], "declared_attr": int(d["属性数(去重)"] or 0),
        "tables": tabs, "subs": [x.strip() for x in str(d["从属表清单"]).replace("；", "；").split("；") if x.strip()],
        "path": f"{d['L1']}/{d['L2']}/{d['L3业务对象']}",
        "attrs": [x.strip() for x in d["属性清单(去重)"].split("|") if x.strip()],
    }

# 表 -> 实体
TABLE_OF = {}
for e, v in ENT.items():
    for t in v["tables"]:
        TABLE_OF[t] = e

# 82 物理表（顺序 = 定稿清单实体序 × 表序）
TABLES = [t for e, v in ENT.items() for t in v["tables"]]
SUB_TABLES = set(t for v in ENT.values() for t in v["subs"])

# 每个实体的物理字段（去重 (db,tb,en)）
ENT_FIELDS = OrderedDict()
seen_global = {}
dup_rows = Counter()
for e, v in ENT.items():
    fl = []
    for t in v["tables"]:
        db, tb = t.split(".", 1)
        seen_in_tab = set()
        for en, cn, tc in META.get((db, tb), []):
            if en in seen_in_tab:
                dup_rows[(db, tb)] += 1
                continue
            seen_in_tab.add(en)
            fl.append({"db": db, "tb": tb, "tbl": t, "en": en, "cn": cn, "tc": tc,
                       "ext": EXT.get((db, tb, en), {}), "line": None})
    ENT_FIELDS[e] = fl

# EXT 行号（字段级）
for e, fl in ENT_FIELDS.items():
    for f in fl:
        f["ext_line"] = f["ext"].get("line")
        f["pk"] = f["ext"].get("pk", "")
        f["etype"] = f["ext"].get("type", "")

ALL_FIELDS = [f for fl in ENT_FIELDS.values() for f in fl]
assert len({(f["db"], f["tb"], f["en"]) for f in ALL_FIELDS}) == len(ALL_FIELDS)

# ==================== ⑤ 属性 →（实体 × 英文名 × 中文名）====================
def norm(s):
    return re.sub(r"\s+", "", str(s))


def paren_en(s):
    m = re.search(r"[(（]([A-Za-z_][A-Za-z0-9_]*)", str(s))
    return m.group(1) if m else None


ATTR_ROWS = []          # (ent, cn, en, [tables], primary_field, extra_note)
EXPANSION = []          # 18 处差额逐条
UNMATCHED = []
for e, v in ENT.items():
    fl = ENT_FIELDS[e]
    for a in v["attrs"]:
        parts = [p.strip() for p in a.split("／") if p.strip()]
        if len(parts) > 1:
            for p in parts[1:]:
                EXPANSION.append((e, a.split("／")[0][:20], p, v["line"]))
        for part in parts:
            if MOJI.search(part):
                # 乱码源：写「待数据 Owner 补正」，不造句
                cand = [f for f in fl if f["cn"] and MOJI.search(f["cn"])]
                if not cand:
                    UNMATCHED.append((e, part, "MOJI_NO_FIELD"))
                    continue
                f = cand[0]
                ATTR_ROWS.append((e, "待数据 Owner 补正", f["en"], [f["tbl"]], f,
                                  "源中名乱码→按派发单写「待数据 Owner 补正」"))
                continue
            cands = [f for f in fl if f["cn"] and norm(f["cn"]) == norm(part)]
            if not cands:
                pen = paren_en(part)
                if pen:
                    cands = [f for f in fl if f["en"].lower() == pen.lower()]
            if len({f["en"] for f in cands}) > 1:
                pen = paren_en(part)
                if pen:
                    narrowed = [f for f in cands if f["en"].lower() == pen.lower()]
                    if narrowed:
                        cands = narrowed
            if not cands and part.startswith("describe"):
                cands = [f for f in fl if f["en"].lower() == "describe"]
            if not cands:
                UNMATCHED.append((e, part, "NO_MATCH"))
                continue
            multi = sorted({f["en"] for f in cands})
            en = cands[0]["en"]
            note = ""
            if len(multi) > 1:
                note = f"同名中文名多义（{'/'.join(multi)}），按物理表顺序取首个 {en}；另一义由并列条目承载"
            ATTR_ROWS.append((e, part, en, [f["tbl"] for f in cands], cands[0], note))

# 多源补充（同实体多表）
ATTR_ROWS2 = []
for e, cn, en, tabs_hit, f, note in ATTR_ROWS:
    tabs_uniq = []
    for t in tabs_hit:
        if t not in tabs_uniq:
            tabs_uniq.append(t)
    ATTR_ROWS2.append((e, cn, en, tabs_uniq, f, note))

_dupkeys = [k for k, n in Counter((r[0], r[1]) for r in ATTR_ROWS2).items() if n > 1]
if _dupkeys:
    print("⑤（实体,属性）重复：", _dupkeys[:10])
    for k in _dupkeys[:5]:
        print("   ", [r for r in ATTR_ROWS2 if (r[0], r[1]) == k][:3])
assert not _dupkeys, "（实体,属性）重复"
assert len({(r[0], r[2], r[1]) for r in ATTR_ROWS2}) == len(ATTR_ROWS2)

# 18 处差额补英文名（用于断言与说明逐条对照）
CN2EN = {(r[0], r[1]): r[2] for r in ATTR_ROWS2}
EXPANSION = [(e, CN2EN.get((e, extra), "—"), extra, ln) for (e, _head, extra, ln) in EXPANSION]

# ==================== 表类型（六值枚举 + 证据）====================
LOG_KW = ["日志", "轨迹", "历史"]
MASTER_KW = ["档案", "品牌部表", "品牌表", "企业", "分公司", "商家表", "课程主表", "材质",
             "素材组", "维表", "维度", "模块商品表", "分类商品表", "结算商家", "注册账号", "商品档案", "子类目款式"]
CONF_KW = ["配置", "关键字", "推荐"]
TX_KW = ["单", "流水", "明细", "申请", "审批", "核对", "校验", "申报", "转账", "充值", "冻结",
         "退款", "签到", "分享", "结果", "发布", "记录", "活动", "秒杀", "拼团", "预约", "调查",
         "调拨", "预售", "备案", "评价", "公告", "图片", "图像", "文案", "手卡", "路径", "奖品",
         "核销", "消息", "闪购", "数据", "表", "标记", "企划", "SKU"]

TYPE_OVERRIDE = {
    ("ias", "dim_bs_sub_cate"): ("主数据表", "dim_ 前缀 + 表中文名「dim_百识子类目款式」为子类目维度"),
    ("promotion_db", "tbl_active_flashbuy_history"): ("事务数据表",
                                                      "表中文名「优品闪购历史表」为闪购活动单据的历史副本，与主表同属事务类"),
}


def classify(db, tb, cn):
    if (db, tb) in TYPE_OVERRIDE:
        return TYPE_OVERRIDE[(db, tb)]
    if tb.lower().startswith("dim_") or cn.startswith("dim_"):
        return "主数据表", f"dim_ 前缀 + 表中文名「{cn}」→维表类"
    for kw in LOG_KW:
        if kw in cn:
            return "日志表", f"表中文名「{cn}」含「{kw}」→日志/历史类"
    for kw in MASTER_KW:
        if kw in cn:
            return "主数据表", f"表中文名「{cn}」含「{kw}」→主数据/维表类"
    for kw in CONF_KW:
        if kw in cn:
            return "配置表", f"表中文名「{cn}」含「{kw}」→配置类"
    for kw in TX_KW:
        if kw in cn:
            return "事务数据表", f"表中文名「{cn}」含「{kw}」→单据/流水/活动类"
    return "其他", f"表中文名「{cn}」无可判类型词、画像无类型字段→类型待源"


TABLE_INFO = OrderedDict()
for t in TABLES:
    db, tb = t.split(".", 1)
    tc = ""
    for en, cn, xtc in META.get((db, tb), []):
        if xtc:
            tc = xtc
            break
    ttype, tev = classify(db, tb, tc)
    TABLE_INFO[t] = {"db": db, "tb": tb, "tc": tc, "type": ttype, "ev": tev}

# 所属业务系统
DEPT_OF_DB = {}
_LIB = xrows(P_META, "数据库L1L2建议")
LH = {h: i for i, h in enumerate(_LIB[0])}
for r in _LIB[1:]:
    db = col(r[LH["数据库名"]])
    if db and db not in DEPT_OF_DB:
        DEPT_OF_DB[db] = col(r[LH["部门线索"]])


def system_of(db, tbl):
    p = PROF.get((db, tbl))
    if p and p["system"]:
        return p["system"], "画像591·所属系统"
    es = EXTSUM.get(db, {})
    s = es.get("所属业务系统", "")
    if s and s != db and has_cjk(s):
        return s, "盘点输入_标准化模板!数据源概要·所属业务系统"
    d = DEPT_OF_DB.get(db, "")
    if d:
        return d, "数据库L1L2建议·部门线索（系统名缺省，禁库名冒充）"
    return "待数据 Owner 补正", "无源"


# ==================== ① 数据 ====================
DB_ORDER = []
for t in TABLES:
    db = t.split(".", 1)[0]
    if db not in DB_ORDER:
        DB_ORDER.append(db)

DB_STAT = OrderedDict()
for db in DB_ORDER:
    tabs = [t for t in TABLES if t.split(".", 1)[0] == db]
    fields = [f for f in ALL_FIELDS if f["db"] == db]
    sysname, syssrc = system_of(db, tabs[0].split(".", 1)[1])
    es = EXTSUM.get(db, {})
    DB_STAT[db] = {"tables": len(tabs), "fields": len(fields), "system": sysname, "syssrc": syssrc,
                   "dept": es.get("所属部门") or DEPT_OF_DB.get(db, "数据治理组"),
                   "desc": es.get("数据库描述", db), "dtype": es.get("数据库类型", "")}

ROWS1_SRC = []
for i, db in enumerate(DB_ORDER, 1):
    s = DB_STAT[db]
    ROWS1_SRC.append([
        i, s["system"], s["dept"], "张北海", db,
        s["desc"] if has_cjk(s["desc"]) else f"{db}（外源无中文描述）",
        s["tables"], s["dtype"], "生产环境",
        f"盘点口径=本批 82 物理表按（库.表.字段）逐行展开，本库表数={s['tables']}／字段行={s['fields']}；"
        f"所属业务系统来源={s['syssrc']}；不对账全库表数（禁外扩）；"
        f"来源=04_知识/需要挂载表_元数据补全_20261103.xlsx@{C_META}",
    ])

ROWS1 = []
for f in ALL_FIELDS:
    typ = f["etype"] if f["etype"] and f["etype"] != "未知" else ""
    cn = f["cn"]
    note = (f"源=需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}；"
            f"类型外源=盘点输入_标准化模板_20261103.xlsx:行{f['ext_line']}@{C_EXT}"
            + ("（全量『未知』→留空并暂缓）" if typ == "" else ""))
    if not cn:
        note += "；注释无中文源→留空并暂缓"
    elif MOJI.search(cn):
        note += "；注释源乱码→留空并暂缓"
    ROWS1.append([f["db"], f["tb"], TABLE_INFO[f["tbl"]]["tc"], f["en"], typ,
                  "" if (not cn or MOJI.search(cn) or not has_cjk(cn)) else cn, f["pk"], "", note])

# ==================== ② 数据 ====================
INFO2 = [
    ("②收录口径·情况说明（MUL-122 四模板 v3）", None),
    ("收录集", "本域 59 个 L3 业务对象＝业务对象审核建模终审判例「通过新建」55 ＋「保留新建（结构证据充分，B级）」4，"
             "合计 59 → 全部按「新增L3」填报 59 行"),
    ("终审判例", f"业务对象充分论证_75条.csv@{C_PROOF}（75 条论证，本批 59 条命中）＋自动裁定_最终导入集.csv@{C_AUTO}"),
    ("四原则", "59 条『③原则一~四』逐条 Y（充分论证件逐行在册）；原则二「唯一标识」对 2 条近义项由 A2 裁定注明近义（退款单 s=0.667／拼团活动 s=0.5）"),
    ("L1/L2", "取 014 平台实路径合法配对（51 组）；59 条的 5 组 L1/L2 组合逐组 ∈ 014（见断言 B-5）"),
    ("L3 同名预检", "主源 014（263 个在册 L3）命中 0；备用源 混合目录（453 个 L3）命中 1＝「退款单」，"
                 "其落位为 零售/电商运营/电商客服，本批落位 零售/门店运营 → 判「同名异位·非阻断」，本行照填并在申请理由留痕，报 Owner 复核落位"),
    ("不做的事", "不改 L4 定稿清单、不写平台、不跨链引用他域 T5 结论；L3 下 L4 明细见 ③/⑤"),
]
ROWS2 = []
for l3 in L3_ORDER:
    vs = [v for v in ENT.values() if v["l3"] == l3]
    l1, l2 = vs[0]["l1"], vs[0]["l2"]
    ntab = len({t for v in vs for t in v["tables"]})
    aln, ad = AUTO_OF.get(l3, (None, {}))
    pln, pd = PROOF_OF.get(l3, (None, {}))
    verdict = pd.get("终裁", "")
    reason = (f"业务对象充分论证_75条.csv:行{pln}@{C_PROOF} 终裁={verdict}（④原则逐条 Y）；"
              f"自动裁定_最终导入集.csv:行{aln}@{C_AUTO} 裁定依据={ad.get('裁定依据','')}；"
              f"L4 依据 L4定稿清单_59对象.csv@{C_L4}（{len(vs)} 实体／{ntab} 物理表）；"
              f"L1/L2 取 014 平台实路径合法配对")
    if l3 == "退款单":
        reason += "；同名预检：主源 014 命中 0，备用源混合目录同名异位（零售/电商运营/电商客服 vs 本批 零售/门店运营），待 Owner 复核落位"
    ROWS2.append(["新增L3", l1, l2, l3, f"含 {len(vs)} 个逻辑实体、{ntab} 张物理表", "", "", "", reason])

# ==================== ③ 数据 ====================
def l4_reason(v, ent, db, tb):
    nt = len(v["tables"])
    na = len(v["attrs"])
    return (f"新建 L4「{ent}」：承载物理表 {db}.{tb}；实体共 {nt} 张物理表／{na} 个 L5 属性；"
            f"来源=产物/L4定稿清单_59对象.csv:行{v['line']}@{C_L4}（复核动作={v['action']}）；"
            f"L3「{v['l3']}」为 ② 同批新增 L3（59 个之一）；"
            f"同名预检=014 L4 名集 {len(L4_014):,} ∪ 混合 {len(L4_MIX):,} 命中 0；"
            f"从属表处置={'无' if not v['subs'] else '；'.join(v['subs']) + ' 并入本实体（不各占 L4 行）'}")


ROWS3 = []
seq = 0
for e, v in ENT.items():
    for t in v["tables"]:
        db, tb = t.split(".", 1)
        seq += 1
        ROWS3.append([seq, "L4新增", v["l1"], v["l2"], v["l3"], e, "", tb, "", "", "",
                      l4_reason(v, e, db, tb)])

# ==================== ④ 数据 ====================
def subtype_label(t, e):
    return "从属表（并入父实体，不另立 L4）" if t in SUB_TABLES else "主表"


ROWS4T, ROWS4F = [], []
for i, t in enumerate(TABLES, 1):
    info = TABLE_INFO[t]
    db, tb = info["db"], info["tb"]
    e = TABLE_OF[t]
    v = ENT[e]
    sysname, syssrc = system_of(db, tb)
    p = PROF.get((db, tb))
    scen = (f"业务场景={p['scene']}（画像591:行{p['line']}@{C_PROF}）" if p and p["scene"]
            else "业务场景=（画像无该表行；来源=metadata 表中文名）")
    role = subtype_label(t, e)
    note = (f"挂接定位=产物/L4定稿清单_59对象.csv:行{v['line']}@{C_L4}→「{e}」{v['path']}；"
            f"角色={role}；表类型证据={info['ev']}；{scen}；"
            f"所属业务系统来源={syssrc}；数据源类型={DB_STAT[db]['dtype']}；"
            f"常量供给=技能§2（数据治理组/张北海）；被替换旧表名=新登记无替换留空；"
            f"处置=挂接受理登记，待 Owner 审批后执行（本件只填模板不写平台）")
    ROWS4T.append([i, sysname, db, tb, info["tc"], info["type"], "新增挂载", "",
                   "数据治理组", "张北海", "张北海", note])
    for f in ENT_FIELDS[e]:
        if f["tbl"] != t:
            continue
        cn = f["cn"]
        ROWS4F.append([tb, f["en"],
                       "" if (not f["etype"] or f["etype"] == "未知") else f["etype"],
                       "" if (not cn or MOJI.search(cn) or not has_cjk(cn)) else cn, f["pk"], ""])

# ==================== ⑤ 数据 ====================
DBTYPE = {"Oracle": "oracle", "SQL Server": "sqlserver", "MySQL": "mysql"}


def ds_type(db):
    s = DB_STAT[db]["dtype"]
    return DBTYPE.get(s, s.lower() if s else "")


ROWS5 = []
for e, cn, en, tabs_hit, f, note in ATTR_ROWS2:
    v = ENT[e]
    src = f"{e}·{f['db']}.{f['tb']}.{en}；源=L4定稿清单_59对象.csv:行{v['line']}@{C_L4}"
    if len(tabs_hit) > 1:
        src += f"；同源表 {len(tabs_hit)} 张（{'、'.join(tabs_hit[1:])}）"
    if f["en"] != en:
        src += f"；字段={f['en']}"
    if note:
        src += f"；{note}"
    ROWS5.append([v["path"], e, "", cn, "", "", "", src, cn, en,
                  "", "", "", "", "", "", "", "", "", "", "",
                  ds_type(f["db"]), f["db"], "", f["tb"], en])

# ==================== 暂缓清单 ====================
DEF = []


def drow(tpl, sheet, obj, cat, reason, ptr):
    DEF.append([tpl, sheet, obj, cat, reason, ptr])


for f in ALL_FIELDS:
    key = f"{f['db']}.{f['tb']}.{f['en']}"
    typ = f["etype"] if f["etype"] and f["etype"] != "未知" else ""
    if not typ:
        drow("①数据资产盘点_输入", "物理表-字段明细", key, "无类型外源",
             "字段类型外源全量『未知』→留空（禁推断『未知』入模板，技能§1.5.2）",
             f"盘点输入_标准化模板_20261103.xlsx:行{f['ext_line']}@{C_EXT}")
        drow("④业务表挂载目录输入", "字段信息", key, "无类型外源",
             "字段类型外源全量『未知』→留空（禁推断，技能§1.5.2）",
             f"盘点输入_标准化模板_20261103.xlsx:行{f['ext_line']}@{C_EXT}")
    if not f["cn"]:
        drow("①数据资产盘点_输入", "物理表-字段明细", key, "注释无中文源",
             "源字段中名为空（未补全）→留空（禁英文名冒充，技能§1.5.1）",
             f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}·字段中名字段为 NULL")
        drow("④业务表挂载目录输入", "字段信息", key, "注释无中文源",
             "源字段中名为空（未补全）→留空（禁英文名冒充，技能§1.5.1）",
             f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}·字段中名字段为 NULL")
    elif MOJI.search(f["cn"]):
        drow("①数据资产盘点_输入", "物理表-字段明细", key, "注释乱码源",
             "源字段中名乱码（æ˜¾ç¤ºçŠ¶æ€…）→留空，机器不可还原",
             f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}")
        drow("④业务表挂载目录输入", "字段信息", key, "注释乱码源",
             "源字段中名乱码→留空，机器不可还原",
             f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}")
    elif not has_cjk(f["cn"]):
        drow("①数据资产盘点_输入", "物理表-字段明细", key, "注释无中文源",
             f"源字段中名非中文（「{f['cn']}」为纯英文/编码）→留空（禁英文名冒充，技能§1.5.1）",
             f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}")
        drow("④业务表挂载目录输入", "字段信息", key, "注释无中文源",
             f"源字段中名非中文（「{f['cn']}」）→留空（禁英文名冒充，技能§1.5.1）",
             f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}")

for e, cn, en, tabs_hit, f, note in ATTR_ROWS2:
    if cn == "待数据 Owner 补正":
        drow("⑤逻辑实体导入", "逻辑实体", f"{e}.{f['db']}.{f['tb']}.{en}", "注释乱码源",
             "源中名乱码→按派发单写「待数据 Owner 补正」，禁造句；待数据 Owner 补正后回填",
             f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·{f['db']}.{f['tb']}.{f['en']}")

# ==================== 落盘前置断言（内存数据）====================
TASK_ATTR = 1131
n_expand = len(EXPANSION)
A("E-3", "⑤ 行数口径", "采用口径 B：（英文名×中文名）对并集 = 1,131 + 18 = 1,149",
  len(ROWS5) == TASK_ATTR + n_expand == 1149, "1149", len(ROWS5))
A("E-2", "⑤ 实体数", "⑤ 实体数=67", len({r[1] for r in ROWS5}) == 67, 67, len({r[1] for r in ROWS5}))
A("E-4", "⑤ 去重", "⑤（实体,属性）重复=0",
  max(Counter((r[1], r[3]) for r in ROWS5).values()) == 1, "唯一", max(Counter((r[1], r[3]) for r in ROWS5).values()))
A("E-A", "⑤ 展开", "18 处差额可复算（／ 标记数）", n_expand == 18, 18, n_expand)
A("C-2", "③ 实体数", "③ 实体数=67", len({r[5] for r in ROWS3}) == 67, 67, len({r[5] for r in ROWS3}))
A("C-3", "③ 行数", "③ 行数=实体×物理表=82，序号连续", len(ROWS3) == 82 and [r[0] for r in ROWS3] == list(range(1, 83)),
  82, len(ROWS3))
A("D-2", "④ 行数", "④ 表基本信息行数=82（一行一物理表）", len(ROWS4T) == 82, 82, len(ROWS4T))
A("D-2b", "④ 唯一", "④（库,表）唯一", len({(r[2], r[3]) for r in ROWS4T}) == 82, 82, len({(r[2], r[3]) for r in ROWS4T}))
A("B-2", "② 行数", "② 数据行=59", len(ROWS2) == 59, 59, len(ROWS2))
A("A-3", "① 行数", "① 物理表-字段明细=1,277 唯一物理字段（82 表去重）", len(ROWS1) == 1277, 1277, len(ROWS1))
A("D-5", "④ 字段行", "④ 字段信息=1,277 行（与 ① 同源同量）", len(ROWS4F) == 1277, 1277, len(ROWS4F))
A("D-3", "④ 范围", "④ 表集 == 定稿 82 物理表集（双向）",
  {r[2] + "." + r[3] for r in ROWS4T} == set(TABLES), "双向相等", len(set(TABLES)))
A("E-6", "⑤ 必填", "⑤ 必填三列零空", all(r[0] and r[1] and r[3] for r in ROWS5), "0 空",
  sum(1 for r in ROWS5 if not (r[0] and r[1] and r[3])))
A("E-7", "⑤ 枚举", "⑤ 枚举列留空（列3/5/7/20/21）",
  all(r[i] == "" for r in ROWS5 for i in (2, 4, 6, 19, 20)), "空", "空")
A("E-9", "⑤ content 三义", "文案表 content 三义在场（文案内容/入参JSON串/元素内容）",
  {"文案内容", "入参JSON串", "元素内容"} <= {r[3] for r in ROWS5 if r[1] == "文案表" and r[9] == "content"},
  "3/3", [r[3] for r in ROWS5 if r[1] == "文案表" and r[9] == "content"])
A("E-8", "⑤ 品牌部表", "品牌部表 17 属性在场",
  len({r[9] for r in ROWS5 if r[1] == "品牌部表"}) == 17, 17,
  len({r[9] for r in ROWS5 if r[1] == "品牌部表"}))
_desc = [r for r in ROWS5 if r[9].lower() == "describe"]
A("E-10", "⑤ Describe", "Describe 大小写单列：源拼写逐字、仅 1 枚、未因大小写丢行",
  len(_desc) == 1 and _desc[0][9] == "Describe", "1 枚／Describe",
  f"{len(_desc)}／{_desc[0][9] if _desc else '无'}")
_sub_tabs = {t for v in ENT.values() for t in v["subs"]}
A("E-11", "⑤ 从属表", "从属表 11 张全登记",
  len(_sub_tabs) == 11 and all(any(r[24] == t.split(".", 1)[1] and r[22] == t.split(".", 1)[0] for r in ROWS5)
                               for t in _sub_tabs),
  "11/11", f"{len(_sub_tabs)} 张")
A("E-12", "⑤ 目录", "⑤ *所属目录 = L1/L2/L3 且 L1/L2 ∈ 014 合法配对",
  all(r[0] == ENT[r[1]]["path"] and tuple(r[0].split("/")[:2]) in PAIR_014 for r in ROWS5), "全量",
  sum(1 for r in ROWS5 if tuple(r[0].split("/")[:2]) not in PAIR_014))
A("E-13", "⑤ 孤儿", "⑤ L4 集 == ③ L4 集 == 定稿 67（零孤儿实体）",
  {r[1] for r in ROWS5} == {r[5] for r in ROWS3} == set(ENTS), "67=67=67",
  len({r[1] for r in ROWS5}))
_noncn = [r for r in ROWS5 if not has_cjk(r[3])]
_src_attrs = {p_ for v in ENT.values() for a_ in v["attrs"] for p_ in a_.split("／")}
A("E-14", "⑤ 中文", "⑤ 逻辑属性名称含中文 1,125／非中文 24 枚均为源值（id/ID/penaltyreason 等，逐枚在列）",
  len(_noncn) == 24 and all(r[3] in _src_attrs for r in _noncn), "24 枚源值",
  f"{len(_noncn)} 枚：{'、'.join(sorted({r[3] for r in _noncn}))}")
A("E-15", "⑤ 未匹配", "属性→英文名 零未匹配零多义残留", len(UNMATCHED) == 0, 0, UNMATCHED[:5])
A("E-16", "⑤ 溯源", "⑤ 每行来源备注含定稿行号@351a640（1,149/1,149）",
  all(re.search(r"L4定稿清单_59对象\.csv:行\d+@351a640", r[7]) for r in ROWS5), "1149/1149",
  sum(1 for r in ROWS5 if "@351a640" in r[7]))
_dbs5 = {r[22] for r in ROWS5}
_dbs82 = {t.split(".", 1)[0] for t in TABLES}
A("E-17", "⑤ 定位", "⑤ 主定位覆盖 20/21 库；retail_rdc 仅作同源表（brand_unit 中名与 retail_pms 全同，按表序归并），④ 全量在册",
  len(_dbs5) == 20 and _dbs82 - _dbs5 == {"retail_rdc"}, "20/21（缺 retail_rdc 主定位）",
  f"{len(_dbs5)}/21，缺={sorted(_dbs82 - _dbs5)}")

# 18 处差额逐条
for i, (e, head, extra, ln) in enumerate(EXPANSION, 1):
    ok = any(r[1] == e and r[3] == extra for r in ROWS5)
    A(f"E-5-{i:02d}", "⑤ 18 处差额逐条", f"{e}·「{head}」→ 额外中名「{extra}」（定稿行{ln}）",
      ok, "拆出行在场", "在场" if ok else "缺")

# ② / ③ / ④ 断言
A("B-3", "② 枚举", "② 变更类型全=新增L3", all(r[0] == "新增L3" for r in ROWS2), "59/59",
  dict(Counter(r[0] for r in ROWS2)))
A("B-4", "② 必填", "② 必填列零空（变更类型/L1/L2/L3/申请理由）",
  all(r[0] and r[1] and r[2] and r[3] and r[8] for r in ROWS2), "0 空",
  sum(1 for r in ROWS2 if not (r[0] and r[1] and r[2] and r[3] and r[8])))
A("B-5", "② 枚举", "② L1/L2 逐行 ∈ 014 合法配对（51 组全集）",
  all((r[1], r[2]) in PAIR_014 for r in ROWS2), "59/59",
  [f"{r[1]}/{r[2]}" for r in ROWS2 if (r[1], r[2]) not in PAIR_014])
_hit014 = [r[3] for r in ROWS2 if r[3] in L3_014]
_hitmix = [r[3] for r in ROWS2 if r[3] in L3_MIX]
A("B-6", "② 同名", "② L3 同名预检：主源 014 命中 0；备用源命中 1（退款单·异位，已留痕）",
  len(_hit014) == 0 and _hitmix == ["退款单"], "014:0／混合:1",
  f"014:{_hit014}／混合:{_hitmix}")
A("B-7", "② 溯源", "② 申请理由含源指针（充分论证行号＋自动裁定行号）",
  all("@66a2f7a" in r[8] and "@df47369" in r[8] for r in ROWS2), "59/59",
  sum(1 for r in ROWS2 if "@66a2f7a" in r[8] and "@df47369" in r[8]))

A("C-4", "③ 目录", "③ L1/L2 ∈ 014 合法配对；L3 ∈ 本批 59",
  all((r[2], r[3]) in PAIR_014 and r[4] in set(L3_ORDER) for r in ROWS3), "82/82",
  sum(1 for r in ROWS3 if (r[2], r[3]) not in PAIR_014 or r[4] not in set(L3_ORDER)))
A("C-5", "③ 纯度", "③ 物理表名 ∈ 82 表且为纯名（无 @、；;.）",
  all(r[7] in {t.split(".", 1)[1] for t in TABLES} and not PURE_BAD.search(r[7]) and "." not in r[7] for r in ROWS3),
  "82/82", sum(1 for r in ROWS3 if PURE_BAD.search(r[7]) or "." in r[7]))
A("C-6", "③ 空列", "③ 被合并L4/替代L4/L5 两列全空",
  all(r[6] == "" and r[10] == "" and r[8] == "" and r[9] == "" for r in ROWS3), "全空", "全空")
A("C-7", "③ 原因", "③ 变更原因说明逐行唯一＋含源指针",
  len({r[11] for r in ROWS3}) == 82 and all("@351a640" in r[11] for r in ROWS3), "82/82",
  len({r[11] for r in ROWS3}))
_ents67 = list(ENT)
A("C-8", "③ 同名", "③ L4 同名预检：67 名 vs 014 ∪ 混合 命中 0",
  len(set(_ents67) & L4_014) == 0 and len(set(_ents67) & L4_MIX) == 0, "命中 0",
  f"014:{len(set(_ents67) & L4_014)}／混合:{len(set(_ents67) & L4_MIX)}")

A("D-4", "④ 枚举", "④ 表类型逐行 ∈ 六值枚举",
  all(r[5] in {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"} for r in ROWS4T), "82/82",
  dict(Counter(r[5] for r in ROWS4T)))
A("D-6", "④ 必填", "④ 三对接人必填", all(r[8] and r[9] and r[10] for r in ROWS4T), "82/82", "82/82")
A("D-7", "④ 纯度", "④ 库名/表名为纯名（无 @、；;）",
  all(not PURE_BAD.search(r[2]) and not PURE_BAD.search(r[3]) for r in ROWS4T), "违规 0",
  sum(1 for r in ROWS4T if PURE_BAD.search(r[2] + r[3])))
A("D-8", "④ 范围", "④ 字段集 == ① 字段集（多重集逐表逐字段相等）",
  Counter((r[0], r[1]) for r in ROWS4F) == Counter((f["tb"], f["en"]) for f in ALL_FIELDS), "相等",
  f"④={sum(Counter((r[0], r[1]) for r in ROWS4F).values())}／①={len(ALL_FIELDS)}")
A("D-9", "④ 系统", "④ 所属业务系统同库唯一（系统名口径，非库名）",
  all(len({r[1] for r in ROWS4T if r[2] == db}) == 1 for db in {r[2] for r in ROWS4T})
  and all(r[1] != r[2] for r in ROWS4T), "82/82",
  f"非库名={sum(1 for r in ROWS4T if r[1] != r[2])}")

# ① 断言
DEF_C1 = {d[2] for d in DEF if d[1] == "物理表-字段明细" and d[3] in ("注释无中文源", "注释乱码源")}
A("A-2", "① 结构", "① 物理表-字段明细 9 列齐", hdr(T1, "物理表-字段明细") ==
  ["数据库名", "表名", "表注释/描述", "字段名", "字段类型", "字段注释", "是否主键/外键", "样例数据", "备注"], "9/9", "9/9")
A("A-4", "① 范围", "① 字段集 == 82 表元数据字段去重集（双向）",
  {(r[0], r[1], r[3]) for r in ROWS1} == {(f["db"], f["tb"], f["en"]) for f in ALL_FIELDS}, "相等",
  f"{len({(r[0], r[1], r[3]) for r in ROWS1})}／{len(ALL_FIELDS)}")
A("A-5", "① 概要", "① 数据源概要库数=21；表数量合计=82",
  len(ROWS1_SRC) == 21 and sum(int(r[6]) for r in ROWS1_SRC) == 82, "21／82",
  f"{len(ROWS1_SRC)}／{sum(int(r[6]) for r in ROWS1_SRC)}")
A("A-6", "① 类型", "① 字段类型全空（外源全『未知』，禁填未知）",
  all(r[4] == "" for r in ROWS1), "空 1277", sum(1 for r in ROWS1 if r[4] == ""))
A("A-7", "① 注释", "① 表注释含中文率 100%", all(has_cjk(r[2]) for r in ROWS1), "1277/1277",
  sum(1 for r in ROWS1 if has_cjk(r[2])))
A("A-8", "① 注释", "① 字段注释含中文 或 空+暂缓登记",
  all(has_cjk(r[5]) or f"{r[0]}.{r[1]}.{r[3]}" in DEF_C1 for r in ROWS1), "全量",
  sum(1 for r in ROWS1 if not has_cjk(r[5])))
A("A-9", "① 纯度", "① 库名/表名/字段名为纯名",
  all(not PURE_BAD.search(r[0] + r[1] + r[3]) for r in ROWS1), "违规 0",
  sum(1 for r in ROWS1 if PURE_BAD.search(r[0] + r[1] + r[3])))
A("A-10", "① 主外键", "① 是否主键/外键 ∈ {PK, FK→表, 空}",
  all(r[6] in ("", "PK") or r[6].startswith("FK") for r in ROWS1), "非法 0",
  sum(1 for r in ROWS1 if not (r[6] in ("", "PK") or r[6].startswith("FK"))))

# 暂缓
_exp_type = 2 * len(ALL_FIELDS)
_exp_cn = 2 * sum(1 for f in ALL_FIELDS
                 if not f["cn"] or (not MOJI.search(f["cn"]) and not has_cjk(f["cn"])))
_exp_moji = 2 * sum(1 for f in ALL_FIELDS if f["cn"] and MOJI.search(f["cn"]))
_exp_moji += sum(1 for r in ROWS5 if r[3] == "待数据 Owner 补正")
A("F-1", "暂缓", "暂缓行均有原因＋来源指针（6 列齐）", all(len(d) == 6 and d[4] and d[5] for d in DEF),
  len(DEF), len(DEF))
A("F-2", "暂缓", "暂缓类别完备（无类型外源/注释无中文源/注释乱码源）且计数可复算",
  Counter(d[3] for d in DEF) == Counter({"无类型外源": _exp_type, "注释无中文源": _exp_cn,
                                          "注释乱码源": _exp_moji}),
  f"无类型{_exp_type}／无中文{_exp_cn}／乱码{_exp_moji}", dict(Counter(d[3] for d in DEF)))
A("F-3", "暂缓", "show_status 乱码格写「待数据 Owner 补正」且登记",
  sum(1 for r in ROWS5 if r[24] == "tbl_active_flashbuy_history" and r[25] == "show_status") == 1
  and all(r[3] == "待数据 Owner 补正" for r in ROWS5 if r[25] == "show_status"), "1 行", "1 行")

A("A0-1", "基线", "定稿清单 67 实体／59 L3／属性合计 1,131",
  len(L4) == 67 and len(L3_ORDER) == 59 and sum(v["declared_attr"] for v in ENT.values()) == 1131,
  "67／59／1131", f"{len(L4)}／{len(L3_ORDER)}／{sum(v['declared_attr'] for v in ENT.values())}")
A("A0-2", "基线", "从属表清单 11 张（源列回写）", len(_sub_tabs) == 11, 11, len(_sub_tabs))

fails_pre = [a for a in ASSERT if a[5] != "PASS"]
if fails_pre:
    print("GATE FAIL（内存断言）— 未写盘：")
    for f in fails_pre:
        print(" ", f)
    sys.exit(3)

# ==================== 建簿 ====================
def clear_data(ws, start_row, ncols=None):
    ncols = ncols or ws.max_column
    for rr in range(start_row, ws.max_row + 1):
        for cc in range(1, ncols + 1):
            ws.cell(rr, cc).value = None


def fill(ws, rows, start_row):
    for i, vals in enumerate(rows, start_row):
        for cc, v in enumerate(vals, 1):
            ws.cell(i, cc).value = v
            ws.cell(i, cc).alignment = Alignment(vertical="top", wrap_text=True)


wb1 = openpyxl.load_workbook(T1)
ws = wb1["数据源概要"]
clear_data(ws, 2)
fill(ws, ROWS1_SRC, 2)
ws1f = wb1["物理表-字段明细"]
clear_data(ws1f, 2)
fill(ws1f, ROWS1, 2)

wb2 = openpyxl.load_workbook(T2)
ws2 = wb2["L3变更申请明细"]
clear_data(ws2, 2)
fill(ws2, ROWS2, 2)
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
clear_data(ws3, 2)
fill(ws3, ROWS3, 2)
if "同名预检留痕" in wb3.sheetnames:
    del wb3["同名预检留痕"]
wsp = wb3.create_sheet("同名预检留痕")
hits = {n: (n in L4_014, n in L4_MIX) for n in ENTS}
PRE = [
    ("同名冲突预检执行留痕（MUL-122 四模板 v3，技能§3）", None),
    ("主源", f"014 平台导出目录 {P_014}（{len(_O)-1:,} 行；L4 名集 {len(L4_014):,} 个）@{C_014}"),
    ("备用源", f"{P_MIX}（{len(_MIX)-1:,} 数据行；L4 名集 {len(L4_MIX):,} 个）@{C_MIX}"),
    ("待检名称数", f"{len(ENTS)}——67 个定稿 L4 全量（按 L4 名去重）"),
    ("命中数", f"0（014 命中 0；混合命中 0；按 L4 名去重口径）"),
    ("L3 侧预检", f"59 个 L3：主源 014（{len(L3_014)} 在册 L3）命中 0；备用源混合（{len(L3_MIX)}）命中 1＝退款单"
              f"（该源落位 零售/电商运营/电商客服，本批落位 零售/门店运营）→ 同名异位·非阻断，② 申请理由留痕"),
    ("逐名结果", "；".join(f"{n}:014={'命中' if hits[n][0] else '未命中'}/混合={'命中' if hits[n][1] else '未命中'}"
                        for n in ENTS)),
    ("正反探针", f"正向：在册名「品牌部表」命中 014={'品牌部表' in L4_014}／混合={'品牌部表' in L4_MIX}"
              f"（证明预检集有效）；反向：67 个定稿新名全未命中"),
    ("处置", "67 个定稿 L4 名均未命中存量 L4 名集 → 全部可按 L4新增 填报（③/⑤）；退款单 L3 同名异位项已单列说明"),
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
    ("③收录边界·情况说明（MUL-122 四模板 v3）", None),
    ("收录集", f"L4 定稿 67 实体 × 承载物理表 = {len(ROWS3)} 行（一对多拆行，技能§1.5.6 名称列纯度）"),
    ("从属表处置", "11 张从属表不各占 L4 行，属性并入父实体（6 个父实体：商品直播手卡表／文案表／秒杀／优品闪购门店表／游戏活动表／调查主表）；"
               "另 3 张（净发货-属性表←tbl_fin_domestic_property_his、文案表←tbl_lemai_copywriting_track、"
               "优品闪购活动表←tbl_active_flashbuy_history）为 M1/M2/M4 改判主从，源「从属表清单」列已回写，共 11 张"),
    ("L4 名称", "沿用定稿清单原名，未改名（R-N1）；67 名 vs 014 3,040 ∪ 混合 2,964 命中 0"),
    ("物理表名", f"纯表名（去掉库前缀，技能§1.5.6）；品牌部表 5 张同名 brand_unit 分别位于 "
              f"{'、'.join(sorted({r[2] for r in ROWS4T if r[3] == 'brand_unit'}))}，以变更原因说明列区分"),
    ("颗粒度复核", "技能§1.7.2「单表+≤7属性」预警触发 12 个实体（商品ppt资源图片预览/用户复制的历史文案内容/丽麦所有品牌通用特定材质表/"
              "淘宝商品导入-淘宝商品属性图片表/预约商品活动数据表/预约购买分享表/模块商品表/分类商品表/用户签到/优品闪购广告图片表/"
              "调查结果主表/一周精选品牌预告商品表）；其中 8 个在 MUL-120 裁决表有「保持独立」明确裁决（26 对：挂从属9/保持独立17/合并0），"
              "4 个（商品ppt资源图片预览/丽麦所有品牌通用特定材质表/淘宝商品导入-淘宝商品属性图片表/用户签到）为定稿清单直接收录的单表实体；"
              "本表按定稿全量收录，预警留痕不阻断（不代裁决）"),
    ("孤儿 L3", "59 个 L3 中 54 个仅含 1 个 L4（本域对象颗粒度即 1 L3:1 实体），按定稿收录；5 个多实体 L3："
              "AI营销文案(2)/移动端预约活动(3)/移动端栏目选品(3)/特卖闪购活动(3)/会员问卷调研(2)"),
    ("存量沿用不填", "无——67 个实体全部为新建 L4（014 命中 0），本表全为 L4新增 通道"),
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
clear_data(ws4, 2)
fill(ws4, ROWS4T, 2)
set_dv(ws4, f"F2:F{max(200, ws4.max_row)}", "主数据表,事务数据表,配置表,日志表,临时表,其他", "表类型（六值）")
set_dv(ws4, f"G2:G{max(200, ws4.max_row)}", "新增挂载,替换旧表", "操作场景")
ws4f = wb4["字段信息"]
clear_data(ws4f, 2)
fill(ws4f, ROWS4F, 2)

wb5 = openpyxl.load_workbook(T5)
ws5 = wb5["逻辑实体"]
clear_data(ws5, 3)
fill(ws5, ROWS5, 3)

# 表头/示例/U+FFFD 落盘前闸门
hdr_ok = True
for t, sh, wbx in ((T1, "数据源概要", wb1), (T1, "物理表-字段明细", wb1), (T2, "L3变更申请明细", wb2),
                   (T3, "变更申请明细", wb3), (T4, "表基本信息", wb4), (T4, "字段信息", wb4),
                   (T5, "逻辑实体", wb5)):
    a_ = hdr(t, sh)
    b_ = [col(wbx[sh].cell(1, c).value) for c in range(1, len(a_) + 1)]
    if a_ != b_:
        hdr_ok = False
A("G-1", "骨架", "7 个数据 sheet 表头与官方原件逐字＋列序", hdr_ok, "7/7", "7/7" if hdr_ok else "差异")
samp = 0
for wbx, sh in ((wb1, "数据源概要"), (wb1, "物理表-字段明细"), (wb2, "L3变更申请明细"),
                (wb3, "变更申请明细"), (wb4, "表基本信息"), (wb4, "字段信息"), (wb5, "逻辑实体")):
    for row in wbx[sh].iter_rows(values_only=True):
        for v in row:
            if v is not None and ("（示例）" in str(v) or str(v).strip() == "示例"):
                samp += 1
A("G-2", "骨架", "灰色示例行清零（7 个数据 sheet 逐格）", samp == 0, 0, samp)

fails_gate = [a for a in ASSERT if a[5] != "PASS"]
if fails_gate:
    print("GATE FAIL（落盘前）— 未写任何交付文件：")
    for f in fails_gate:
        print(" ", f)
    sys.exit(4)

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

# ==================== 填写说明 ====================
MD = f"""# 四模板 v3 填写说明（业务对象审核建模·MUL-122）

> 执行者：template-formatter｜任务 MUL-122｜规则 K16@7876832
> 输入基线：L4定稿清单_59对象.csv **@{C_L4}**（67 实体／59 L3／1,131 属性）
> 生成器：`{TDIR}/审计/四模板v3生成.py`（可复跑，幂等）；断言：`{TDIR}/审计/四模板v3_断言输出.csv`

## 一、五件与口径

| 件 | 行数 | 口径 |
|---|---|---|
| ① 数据资产盘点_输入 | 数据源概要 21 库 ＋ 物理表-字段明细 **1,277** 行 | 82 张物理表按（库.表.字段）去重展开，不外扩全库；字段类型外源全『未知』→留空并逐行暂缓 |
| ② L3变更申请 | **59** 行 | 59 个 L3 全部为「新增L3」（充分论证终裁：通过新建 55 ＋ 保留新建 4） |
| ③ L4L5变更申请 | **82** 行／**67 实体** | 一 L4 对多物理表拆行（名称列纯度）；L5 两列空（本批无 L5 变更行） |
| ④ 业务表挂载目录输入 | 表基本信息 **82** 行 ＋ 字段信息 **1,277** 行 | 一行一物理表；含 11 张从属表（从属表仍是待挂载物理表） |
| ⑤ 逻辑实体导入 | **1,149** 行／**67 实体** | 见下节口径 B |

## 二、⑤ 行数口径（采用「（英文名 × 中文名）对并集」＝ 1,149）

- 定稿清单 67 实体属性合计 **1,131** 条（`属性数(去重)` 列合计，QC C-3 复算一致）。
- 其中 **15 个英文名**在定稿清单里以「／」并列多个中文名，并列处合计 **18 处**（QC F3-6/F3-7 同数）。
- 采用口径 B：一 EN 的多枚中文名**各占一行**，行数 = 1,131 + 18 = **1,149**；每行 `数据属性英文名称` 相同、`逻辑属性名称` 不同，
  物理定位列指向该中文名实际所在的表（因此 brand_unit 跨库变体分别落在各自库的表上）。
- 未采用口径 A（1,131 行并列写法）：并列写法会把多义塞进单格，导入平台后无法按属性维度展开。
- 18 处逐条（断言输出 E-5-01…E-5-18 逐条复算）：

| # | 实体 | 英文名 | 并列中文名（额外） |
|---|---|---|---|
""" + "\n".join(f"| {i} | {e} | {en} | {x} |" for i, (e, en, x, ln) in enumerate(EXPANSION, 1)) + f"""

- 文案表 `content` 三义（文案内容／入参JSON串／元素内容）全部在场，未被按英文名去重成一条。
- `Describe`（Honghu.Pro_Brand_Extend）：源字段中名为 NULL、定稿清单标 `describe(中名待补)`；⑤ 按源拼写 `Describe` 填英文名列，
  中文名沿用 `describe(中名待补)`；全件仅此一枚，未因大小写丢行（断言 E-10）。

## 三、从属表（11 张，不各占 L4 行）

属性并入父实体，⑤ 的物理定位列仍指向真实物理表；③ 按实体×物理表拆行时也含这些表，`变更原因说明` 注明从属关系。

| 父实体 | 从属物理表 |
|---|---|
""" + "\n".join(f"| {e} | {'、'.join(v['subs'])} |" for e, v in ENT.items() if v["subs"]) + f"""

## 四、暂缓清单（{len(DEF)} 行）

| 类别 | 行数 | 说明 |
|---|---|---|
| 无类型外源 | {Counter(d[3] for d in DEF).get('无类型外源',0)} | ①/④ 各 1,277 行：外源《盘点输入_标准化模板》字段类型**全量『未知』**，按技能§1.5.2 留空不推断 |
| 注释无中文源 | {Counter(d[3] for d in DEF).get('注释无中文源',0)} | ①/④ 各 {sum(1 for f in ALL_FIELDS if not f['cn'] or (not MOJI.search(f['cn']) and not has_cjk(f['cn'])))} 行：源字段中名为 NULL（含 Describe）{sum(1 for f in ALL_FIELDS if not f['cn'])} 行 ＋ 源中名为纯英文/编码 {sum(1 for f in ALL_FIELDS if f['cn'] and not MOJI.search(f['cn']) and not has_cjk(f['cn']))} 行（禁英文冒充） |
| 注释乱码源 | {Counter(d[3] for d in DEF).get('注释乱码源',0)} | ①/④ 各 1 行（show_status）＋⑤ 1 行 |

乱码处置：`tbl_active_flashbuy_history.show_status` 的中名在元数据源头即乱码
（`æ˜¾ç¤ºçŠ¶æ€…`），机器不可还原 → ⑤ 该格写「**待数据 Owner 补正**」，未造句；①/④ 对应注释留空。

## 五、同名预检

- L4：67 个定稿名 vs 014 在册 L4 名集 {len(L4_014):,} ∪ 混合目录 {len(L4_MIX):,} → **命中 0**。
- L3：59 个 vs 014 在册 L3 {len(L3_014)} → 命中 0；vs 混合 {len(L3_MIX)} → 命中 1「退款单」
  （混合源落位 零售/电商运营/电商客服，本批落位 零售/门店运营）→ 判「同名异位·非阻断」，② 该行申请理由留痕，报 Owner 复核落位。
- 正反探针、逐名结果见 ③ 的「同名预检留痕」sheet。

⑤ 物理主定位覆盖 20 个库（①/④ 为 21 个库）。唯一未作主定位的是 `retail_rdc`：其 `brand_unit` 与 `retail_pms.brand_unit`
中名逐条相同（F4 口径以 barcode 为基准、变体仅登记），按「物理表清单顺序取首个」归到 `retail_pms`；
该库 1 张表在 ④ 全量在册，⑤ 相关行「来源备注·同源表」列示。

## 五之二、颗粒度与孤儿预警（留痕不阻断）

- 技能§1.7.2「单表＋≤7 个 L5」触发 **12 个实体**：商品ppt资源图片预览／用户复制的历史文案内容／丽麦所有品牌通用特定材质表／
  淘宝商品导入-淘宝商品属性图片表／预约商品活动数据表／预约购买分享表／模块商品表／分类商品表／用户签到／优品闪购广告图片表／
  调查结果主表／一周精选品牌预告商品表。其中 **8 个在 MUL-120 裁决表（26 对：挂从属9／保持独立17／合并0）有「保持独立」明确裁决**；
  4 个（商品ppt资源图片预览／丽麦所有品牌通用特定材质表／淘宝商品导入-淘宝商品属性图片表／用户签到）为定稿清单直接收录的单表实体。
- 孤儿 L3：59 个 L3 中 **54 个仅含 1 个 L4**（本域颗粒度即 1 L3:1 实体），按定稿收录；5 个多实体 L3：
  AI营销文案(2)／移动端预约活动(3)／移动端栏目选品(3)／特卖闪购活动(3)／会员问卷调研(2)。
- 处置：按 L4 定稿全量收录，**预警留痕不代裁决**（派发单「按 L4 定稿 67 重出」优先于通用暂缓闸门）。

## 六、值级规范落地

1. 表注释/字段注释＝中文描述，禁英文名冒充；无中文源→留空＋暂缓。
2. 字段类型：外源全『未知』→留空，禁填「未知」或推断。
3. 所属业务系统＝系统名口径（画像591『所属系统』优先 → 外源数据源概要 → 部门线索），同库唯一，禁库名冒充。
   逐库来源见 ① 数据源概要「备注」列。
4. 名称列原样保真：库名/表名/字段名均为纯值，无 `@`、`、`、`；`、`.` 复合。
5. ⑤ 枚举列（非结构化采集状态/数据密级/属性类型/数据安全分类/数据安全分级）**全部留空**，无适配值不硬塞。

## 七、不做的事（红线）

- 只填模板不写平台（挂载/新增登记走人工 OA）。
- 未改 L4 定稿清单、未改规则、未跨链引用他域结论。
- 发现但未代裁的 5 项（MUL-120 §待数据 Owner）：疑似可合并 2、疑似附表 1、名实冲突 2 —— 均按定稿原样出件，不改名不合并不挂靠。
"""
open(FM, "w", encoding="utf-8").write(MD)

# ==================== 回读断言 ====================
for path, sheet, want in ((F1, "物理表-字段明细", 1 + 1277), (F2, "L3变更申请明细", 1 + 59),
                          (F3, "变更申请明细", 1 + 82), (F4, "表基本信息", 1 + 82),
                          (F4, "字段信息", 1 + 1277), (F5, "逻辑实体", 2 + 1149)):
    got = len([r for r in xload(path, sheet) if any(col(v) for v in r)])
    A("Z-6", "回读", f"{os.path.basename(path)}·{sheet} 非空行数={want}", got == want, want, got)

wb3r = openpyxl.load_workbook(F3, read_only=True)
A("C-9", "③ 结构", "③ 附「同名预检留痕」与「情况说明」sheet",
  "同名预检留痕" in wb3r.sheetnames and "情况说明" in wb3r.sheetnames, "2/2",
  f"{'同名预检留痕' in wb3r.sheetnames}/{'情况说明' in wb3r.sheetnames}")
wb3r.close()
wb2r = openpyxl.load_workbook(F2, read_only=True)
A("B-8", "② 结构", "② 附「情况说明」sheet 载 T5/终审判例依据",
  "情况说明" in wb2r.sheetnames, True, "情况说明" in wb2r.sheetnames)
wb2r.close()

n5 = lambda r: [col(v) for v in r]
A("G-3", "骨架", "⑤ 行2 列说明原样保留（数据自第3行起）",
  n5(xload(T5, "逻辑实体")[1]) == n5(xload(F5, "逻辑实体")[1]), "逐格相等", "相符")

# U+FFFD / 乱码 扫描（交付件）
bad_fffd = []
for p in PRODUCTS:
    if p.endswith(".xlsx"):
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        for ws_ in wb.worksheets:
            for row in ws_.iter_rows(values_only=True):
                for v in row:
                    if v is not None and "�" in str(v):
                        bad_fffd.append((os.path.basename(p), ws_.title, str(v)[:30]))
        wb.close()
    else:
        if "�" in open(p, encoding="utf-8-sig").read():
            bad_fffd.append((os.path.basename(p), "text", "U+FFFD"))
A("Z-2", "专项", "U+FFFD 扫：7 件 0 命中", len(bad_fffd) == 0, 0, len(bad_fffd))

# 交付自证 md5
MD5 = {os.path.basename(p): md5f(p) for p in PRODUCTS}
A("Z-1", "自证", "7 件 md5 回读落账", len(MD5) == 7, "7", len(MD5))

# ==================== 断言输出 ====================
fails = [a for a in ASSERT if a[5] != "PASS"]
with open(f"{AUD}/四模板v3_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "检查面", "检查项", "期望", "实测", "结论"])
    for a in ASSERT:
        w.writerow(a)

print(f"=== 交付件 md5 ({len(MD5)}) ===")
for k, v in MD5.items():
    print(f"  {v}  {k}")
print(f"=== 断言 {len(ASSERT)} 条：PASS {len(ASSERT)-len(fails)} / FAIL {len(fails)} ===")
for f_ in fails:
    print("  FAIL", f_)
print(f"⑤ 行数={len(ROWS5)}（1,131 + 18）；③ 行数={len(ROWS3)}/67 实体；④ 行数={len(ROWS4T)}；② {len(ROWS2)}；① {len(ROWS1)}")
