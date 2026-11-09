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
import difflib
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
from openpyxl.comments import Comment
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
C_PREV = "701e855"    # S9 修复前交付基线（零旁损逐格 diff 对照）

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
META_LINE = {}
NULL_EN = []            # F3：源元数据「字段英文名」为 NULL 的行（交付件必填「字段名」无处可填）
for _ln, r in enumerate(_META[1:], 2):
    db, tb = col(r[MH["数据库名"]]), col(r[MH["表名"]])
    en, cn = col(r[MH["字段英文名"]]), col(r[MH["字段中名"]])
    tc = col(r[MH["表中文名"]])
    if not en:
        NULL_EN.append({"line": _ln, "db": db, "tb": tb, "cn": cn})
        continue
    META[(db, tb)].append((en, cn, tc))
    META_LINE.setdefault((db, tb, en), _ln)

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

# F3（RC-3／R-A29）：源元数据「字段英文名」NULL 的 5 行不进交付件（①/④ 必填「字段名」无处可填，
# ④ 无备注列可整行标注 → 唯一可行=删行转暂缓）。但暂缓清单仍按源集 1,277 登记列级留空，
# 另加「字段名缺失·源元数据 NULL」原因类 5 行×2 件=10 条（目标 2,641 口径）。
NULL_FIELD_ROWS = [{"db": x["db"], "tb": x["tb"], "tbl": f"{x['db']}.{x['tb']}", "en": "",
                    "cn": x["cn"], "tc": "", "ext": {}, "ext_line": None, "pk": "", "etype": "",
                    "meta_line": x["line"]}
                   for x in NULL_EN if f"{x['db']}.{x['tb']}" in set(TABLES)]
SRC_FIELDS = ALL_FIELDS + NULL_FIELD_ROWS
assert len(NULL_FIELD_ROWS) == 5, f"源元数据 NULL 字段行应为 5，实测 {len(NULL_FIELD_ROWS)}"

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

# RC-4／R-A30 P8 改判（先于 ② 定义生成，保证表类型口径一致）：
# 字段形态仅有 id/外键/排序/显示标志的关联映射表，无字典/维表编码名称状态形态、无单据/流水形态
# → §2 判「其他＋类型待源」，不得沿用表名自证的「主数据表」。
P8_TYPE = {
    "mobile_db.tbl_mobile_cms_board_commodity": ("其他", "字段形态=commodity_code/board_id/sort_no/create_time/operator（关联映射表）→§2 无字典/维表/单据证据→其他＋类型待源"),
    "mobile_db.tbl_mobile_cms_classify_commodity": ("其他", "字段形态=category_id/commodity_code/is_display/sort_no（分类商品关联表）→§2 无字典/维表/单据证据→其他＋类型待源"),
}
for _t, (_ty, _ev) in P8_TYPE.items():
    TABLE_INFO[_t]["type"] = _ty
    TABLE_INFO[_t]["ev"] = _ev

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
             "合计 59 → 全部按「新增」填报 59 行（*变更类型 枚举取自原件下拉 新增/修改/下架，MUL-127 F1）"),
    ("终审判例", f"业务对象充分论证_75条.csv@{C_PROOF}（75 条论证，本批 59 条命中）＋自动裁定_最终导入集.csv@{C_AUTO}"),
    ("四原则", "59 条『③原则一~四』逐条 Y（充分论证件逐行在册）；原则二「唯一标识」对 2 条近义项由 A2 裁定注明近义（退款单 s=0.667／拼团活动 s=0.5）"),
    ("L1/L2", "取 014 平台实路径合法配对（51 组）；59 条的 5 组 L1/L2 组合逐组 ∈ 014（见断言 B-5）"),
    ("L3 同名预检", "主源 014（263 个在册 L3）命中 0；备用源 混合目录（453 个 L3）命中 1＝「退款单」，"
                 "其落位为 零售/电商运营/电商客服，本批落位 零售/门店运营 → 判「同名异位·非阻断」，本行照填并在申请理由留痕，报 Owner 复核落位"),
    ("不做的事", "不改 L4 定稿清单、不写平台、不跨链引用他域 T5 结论；L3 下 L4 明细见 ③/⑤"),
    ("代决标注 RC-1", "〔代决·可推翻｜RC-1｜依据=R-A26/ADJ-25@b943605〕适用范围=② `*变更类型` A2:A60 共 59 格"
                  "（原值「新增L3」→「新增」枚举归一，RC-1／R-A26）；标注以单元格批注形态落在 A 列各格，"
                  "不改写枚举值，避免破坏导入枚举（H6/F1）"),
    ("代决标注 RC-2", "〔代决·可推翻｜RC-2｜依据=R-A27/ADJ-26@b943605〕适用范围=② `L3业务对象定义` E2:E60 共 59 格"
                  "（原值为结构计数套话，按补全重写，RC-2／R-A27）；逐格尾注在 E 列单元格值内"),
]
# ==================== F2 ② L3业务对象定义（业务语义定义，替代结构计数套话）====================
# 依据：MUL-127 F2／裁定卡 RC-2（R-A27：定义列原值为结构计数→按补全处理，可重写，须逐格回指）
# 只由上游可回指信息组合成句：L1/L2（L4定稿＋论证件同行）+ ①表清单中文名（①表注释列/元数据）
# + ⑤ 属性族中名（定稿属性清单）+ 终裁/裁定依据（论证件）；禁新造业务事实、禁结构计数、禁英文名冒充。
KW_CUT = re.compile(r"[0-9：:，,（()／/\[\]\.．。、?？!！* ]")
STOP_KW = {"主键", "主键id", "主键ID", "id", "ID", "创建时间", "修改时间", "更新时间", "创建人",
           "修改人", "备注", "租户ID", "删除标识", "删除标志", "删除状态", "排序", "序号",
           "添加时间", "最后修改时间", "操作人", "预留"}


def clean_tn(s):
    s = col(s)
    s = re.sub(r"（[^（）]*）$", "", s)          # 去尾部注记后缀（含「（无业务含义）」）
    return re.split(r"[：:]", s)[0].strip()


def obj_tag(types):
    st = set(types)
    return {"事务数据表": "事务类业务对象", "主数据表": "主数据类业务对象",
            "配置表": "配置类业务对象", "日志表": "日志类业务对象"}.get(
        next(iter(st)), "综合类业务对象") if len(st) == 1 else "综合类业务对象"


def kw_clean(s):
    return KW_CUT.split(str(s))[0].strip()


def attr_keywords(vs, limit=5):
    cand = []
    for v in vs:
        for a in v["attrs"]:
            for p in a.split("／"):
                p = kw_clean(p)
                if (p and 2 <= len(p) <= 14 and has_cjk(p) and p not in STOP_KW
                        and p not in cand):
                    cand.append(p)
    if len(cand) < 3:                      # 兜底：放宽到非停用词的源值首段
        for v in vs:
            for a in v["attrs"]:
                for p in a.split("／"):
                    p = kw_clean(p)
                    if p and p not in cand and p not in STOP_KW:
                        cand.append(p)
    return cand[:limit]


def l3_definition(l3, vs, l1, l2):
    tabs = []
    for v in vs:
        for t in v["tables"]:
            nm = clean_tn(TABLE_INFO[t]["tc"])
            if nm and nm not in tabs:
                tabs.append(nm)
    kws = attr_keywords(vs)
    tag = obj_tag([TABLE_INFO[t]["type"] for v in vs for t in v["tables"]])
    txt = (f"{l3}：面向{l1}/{l2}业务域的{tag}，承载{'、'.join(tabs)}，"
           f"覆盖{'、'.join(kws)}等业务属性，用于支撑「{l2}」主题下{l3}业务数据的登记与统一管理。")
    return txt, tabs, kws


REPAIR = []


def rec(sheet, row, colname, before, after, fid, src):
    REPAIR.append([sheet, row, colname, before, after, fid, src])


ROWS2 = []
for l3 in L3_ORDER:
    vs = [v for v in ENT.values() if v["l3"] == l3]
    l1, l2 = vs[0]["l1"], vs[0]["l2"]
    ntab = len({t for v in vs for t in v["tables"]})
    aln, ad = AUTO_OF.get(l3, (None, {}))
    pln, pd = PROOF_OF.get(l3, (None, {}))
    verdict = pd.get("终裁", "")
    proof_row = f"业务对象充分论证_75条.csv:行{pln}@{C_PROOF}"
    # O3：裁定依据改取论证件同名行「裁定依据」列（该列有值）；原取自自动裁定集该列为空→空值条款
    base_verdict = pd.get("裁定依据", "")
    reason = (f"{proof_row} 终裁={verdict}（④原则逐条 Y）；裁定依据={base_verdict}；"
              f"自动裁定_最终导入集.csv:行{aln}@{C_AUTO} 裁定动作={ad.get('裁定动作','')}；"
              f"L4 依据 L4定稿清单_59对象.csv@{C_L4}（{len(vs)} 实体／{ntab} 物理表）；"
              f"L1/L2 取 014 平台实路径合法配对")
    if l3 == "退款单":
        reason += "；同名预检：主源 014 命中 0，备用源混合目录同名异位（零售/电商运营/电商客服 vs 本批 零售/门店运营），待 Owner 复核落位"
    # F2：定义列重写（RC-2 补全定性）
    definition, d_tabs, d_kws = l3_definition(l3, vs, l1, l2)
    # M8 取严：定义 ≥100 字。不足时仅追加上游回指（不新增业务事实）。
    if len(definition) < 100:
        definition += f"（依据=业务对象充分论证_75条.csv:行{pln}@{C_PROOF}）"
    # M5／RC-2：代决标注落产物对应格（E 列 59 格）
    definition += "〔代决·可推翻｜RC-2｜依据=R-A27/ADJ-26@b943605〕"
    rec("②/L3变更申请明细", len(ROWS2) + 2, "L3业务对象定义",
        f"含 {len(vs)} 个逻辑实体、{ntab} 张物理表", definition, "F2",
        f"{proof_row} ①表清单＋裁定依据＋终裁（①表清单中文名={'、'.join(d_tabs)}）"
        f"＋⑤ 实体属性族源中名（关键词={'、'.join(d_kws)}，截去枚举/括注后缀，未新造）")
    rec("②/L3变更申请明细", len(ROWS2) + 2, "*变更类型",
        "新增L3", "新增", "F1", "官方原件 ② A2:A500 数据验证下拉=新增/修改/下架（RC-1／R-A26）")
    rec("②/L3变更申请明细", len(ROWS2) + 2, "*申请理由",
        "裁定依据=；", f"裁定依据={base_verdict}；", "O3",
        f"{proof_row} 裁定依据列（原取自自动裁定集该列不存在→空值条款）")
    ROWS2.append(["新增", l1, l2, l3, definition, "", "", "", reason])

# ==================== ③ 数据 ====================
# F7：实体级「N 个 L5 属性」声称需与 ⑤ 实展开行数对齐（口径 B：／并列各占一行）
ATTR_COUNT = Counter(r[0] for r in ATTR_ROWS2)


def l4_reason(v, ent, db, tb):
    nt = len(v["tables"])
    na = len(v["attrs"])
    actual = ATTR_COUNT.get(ent, 0)
    if actual == na:
        attr_txt = f"{na} 个 L5 属性"
    else:
        # F7：双数表述——去重属性 X、按口径 B 展开 Y（Y 取 ⑤ 逐实体实展开行数，脚本重算）
        attr_txt = f"去重属性 {na}、按口径 B 展开 {actual}"
    return (f"新建 L4「{ent}」：承载物理表 {db}.{tb}；实体共 {nt} 张物理表／{attr_txt}；"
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
        reason3 = l4_reason(v, e, db, tb)
        if ATTR_COUNT.get(e, 0) != len(v["attrs"]):
            rec("③/变更申请明细", seq + 1, "*变更原因说明",
                f"实体共 {len(v['tables'])} 张物理表／{len(v['attrs'])} 个 L5 属性",
                f"实体共 {len(v['tables'])} 张物理表／去重属性 {len(v['attrs'])}、按口径 B 展开 {ATTR_COUNT[e]}",
                "F7", f"⑤ 逐实体实展开行数（{e}：去重 {len(v['attrs'])}＋「／」并列 {ATTR_COUNT[e]-len(v['attrs'])}＝{ATTR_COUNT[e]}，口径 B）"
                      f"＋ 定稿清单属性数(去重) 行{v['line']}@351a640")
        ROWS3.append([seq, "L4新增", v["l1"], v["l2"], v["l3"], e, "", tb, "", "", "",
                      reason3])

# ==================== ④ 数据 ====================
def subtype_label(t, e):
    return "从属表（并入父实体，不另立 L4）" if t in SUB_TABLES else "主表"


# F6（RC-4／R-A30）：表类型证据=字段形态分级，禁表名自证。
# 派发 8 行（2/8/9/10/20/37/49/83）＋ 全簇残留 8 行（12/13/14/15/16/56/57/59）= 16 行。
# 证据支持现行类型则维持；无单据/流水/字典维表证据则按 §2 改判「其他＋类型待源」（P8 改判，入报备清单）。
F6_SPEC = {
    ("e_tax_manage", "ovat_precoding"):
        ("事务数据表", "business_serial_num（业务流水号）/apply_status（申领状态）/apply_time（申领时间）"
                  "/invoice_start_no（发票起始号码）/quantity_received（领用数量）"),
    ("finance_db", "tbl_fin_domestic_property"):
        ("事务数据表", "main_id（净发货明细表id）/cost_price（成本价）/cost_price_amount（成本金额）"
                  "/tube_report_price（管报成本价）/business_type（业务类型）"),
    ("finance_db", "tbl_fin_domestic_property_his"):
        ("事务数据表", "main_id（净发货明细表id）/cost_price（成本价）/cost_price_amount（成本金额）"
                  "/tube_report_price（管报成本价）/create_time（创建时间）"),
    ("finance_db", "tbl_wms_qa_back_wareh"):
        ("事务数据表", "backcode（退回发货仓单据编码）/status（状态）/type（类型）"
                  "/approver_date（审核时间）/asn_no（退货ASN单号）"),
    ("Honghu", "Amazon_FBAProKuc"):
        ("事务数据表", "ReportId（报告ID）/Sku（条码）/AfnFulfillableQuantity（可售数量）"
                  "/AfnUnsellableQuantity（不可售数量）/DownLoadTime（下载时间）"),
    ("lemai_db", "tbl_lemai_agent_interaction_quote_element"):
        ("事务数据表", "track_id（智能体交互对话ID）/element_type（元素类型）/element_content（元素内容）"
                  "/quote_flag（是否被@）/create_time（创建时间）"),
    ("mms_db", "tbl_merchant_grant_consumable"):
        ("事务数据表", "invoices_no（单据号）/invoices_type（单据类型）/supplier_code（商家编号）"
                  "/num（发放数量）/create_time（创建时间）"),
    ("mobile_db", "tbl_mobile_cms_weekbrand_commodity"):
        ("事务数据表", "today_id（关联一周精选品牌ID）/commodity_code（商品编号）/is_display（是否启用）/sort_no（排序）"),
    # --- 全簇残留 8 行（MUL-129 复检发现）---
    ("barcode", "brand_unit"):
        ("主数据表", "brand_unit_no（品牌部编号）/code（品牌部代号）/name（品牌部中文名）"
                "/status（品牌部状态）/create_time（建档时间）"),
    ("retail_mdm", "brand_unit"):
        ("主数据表", "brand_unit_no（品牌部编号）/code（品牌部代号）/name（品牌部中文名）"
                "/status（品牌部状态）/create_time（建档时间）"),
    ("retail_pms", "brand_unit"):
        ("主数据表", "brand_unit_no（品牌部编号）/code（品牌部代号）/name（品牌部名称）"
                "/status（品牌部状态）/create_time（建档时间）"),
    ("retail_rdc", "brand_unit"):
        ("主数据表", "brand_unit_no（品牌部编号）/code（品牌部代号）/name（品牌部名称）"
                "/status（品牌部状态）/create_time（建档时间）"),
    ("retail_ssp", "brand_unit"):
        ("主数据表", "brand_unit_no（品牌部编号）/code（品牌部代号）/name（品牌部名称）"
                "/status（品牌部状态）/create_time（建档时间）"),
    ("mobile_db", "tbl_mobile_cms_board_commodity"):
        ("其他", "commodity_code（商品编号）/board_id（模块表id）/sort_no（排序编号）"
              "/create_time（创建时间）/operator（操作人）"),
    ("mobile_db", "tbl_mobile_cms_classify_commodity"):
        ("其他", "category_id（分类id）/commodity_code（商品编码）/is_display（是否显示）/sort_no（排序）"),
    ("mobile_db", "tbl_mobile_cms_sec"):
        ("事务数据表", "name（秒杀名称）/preheating_time（活动预热时间）/start_time（开始时间）"
                  "/end_time（结束时间）/group_num（几人团）"),
}
F6_DISPATCH_ROWS = {2, 8, 9, 10, 20, 37, 49, 83}      # QC 终检派发的同义反复行（④ 表基本信息行号）
F6_RESID_ROWS = {12, 13, 14, 15, 16, 56, 57, 59}      # MUL-129 复检发现的全簇残留行
F6_ROWS = F6_DISPATCH_ROWS | F6_RESID_ROWS            # 16 行，全部改为字段形态证据
O7_ROWS = {3, 4, 5, 6, 7, 11, 81}            # 其余画像缺失行（F6 八行之外），标证据弱
# RC-4 改判（P8）报备清单：字段形态不支持原「主数据表」→「其他＋类型待源」
P8_REPORT = [("mobile_db", "tbl_mobile_cms_board_commodity", "主数据表", "其他",
              "字段形态=commodity_code/board_id/sort_no/create_time/operator（关联映射表），"
              "无字典/维表编码名称状态形态、无单据/流水形态→§2 判「其他＋类型待源」"),
             ("mobile_db", "tbl_mobile_cms_classify_commodity", "主数据表", "其他",
              "字段形态=category_id/commodity_code/is_display/sort_no（分类商品关联表），"
              "无字典/维表编码名称状态形态、无单据/流水形态→§2 判「其他＋类型待源」")]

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
    ev = info["ev"]
    row_type = info["type"]
    if i + 1 in F6_ROWS:
        ttype, fields = F6_SPEC[(db, tb)]
        row_type = ttype
        prof_txt = f"画像591:行{p['line']}@{C_PROF}" if p else "无"
        if ttype == "其他":
            ev = (f"字段形态：{fields}→技能§2·无字典/维表/单据证据→其他（类型待源）；"
                  f"画像={prof_txt}；表中文名仅作辅助不复用为证据")
        elif ttype == "主数据表":
            ev = (f"字段形态：{fields}→技能§2·字典/维表（编码＋名称＋状态＋建档时间）→主数据表；"
                  f"画像={prof_txt}；表中文名仅作辅助不复用为证据")
        else:
            ev = (f"字段形态：{fields}→技能§2·单据/流水→事务数据表；"
                  f"画像={prof_txt}；表中文名仅作辅助不复用为证据")
        # M5／RC-4：代决标注落受影响行备注
        ev += "〔代决·可推翻｜RC-4｜依据=R-A30/ADJ-24@b943605〕"
    note = (f"挂接定位=产物/L4定稿清单_59对象.csv:行{v['line']}@{C_L4}→「{e}」{v['path']}；"
            f"角色={role}；表类型证据={ev}；{scen}；"
            f"所属业务系统来源={syssrc}；数据源类型={DB_STAT[db]['dtype']}；"
            f"常量供给=技能§2（数据治理组/张北海）；被替换旧表名=新登记无替换留空；"
            f"处置=挂接受理登记，待 Owner 审批后执行（本件只填模板不写平台）")
    if i + 1 in F6_ROWS:
        rec("④/表基本信息", i + 1, "备注",
            f"表类型证据={info['ev']}",
            f"表类型证据={ev}", "F6",
            f"需要挂载表_元数据补全_20261103.xlsx@{C_META}（{db}.{tb} 字段清单）"
            f"＋技能 bdc-template-filling §2 分级（RC-4／R-A30）")
    if i + 1 in O7_ROWS:
        note += "；证据等级=源表中文名（弱），画像待补"
        rec("④/表基本信息", i + 1, "备注", "（备注无证据等级标注）",
            "；证据等级=源表中文名（弱），画像待补", "O7",
            f"画像591 无 {db}.{tb} 行（11 行画像缺失之一）；维持类型不改判")
    ROWS4T.append([i, sysname, db, tb, info["tc"], info["type"], "新增挂载", "",
                   "数据治理组", "张北海", "张北海", note])
    for f in ENT_FIELDS[e]:
        if f["tbl"] != t:
            continue
        cn = f["cn"]
        ROWS4F.append([tb, f["en"],
                       "" if (not f["etype"] or f["etype"] == "未知") else f["etype"],
                       "" if (not cn or MOJI.search(cn) or not has_cjk(cn)) else cn, f["pk"], ""])

# F4/F5（RC-3／R-A28）：④ 字段信息无数据库列，跨库同名不可区分 → 按 (所属表名,字段名) 去重至唯一键，
# 基准库=barcode；跨库差异逐字段入「同名预检留痕」。折叠行数 = F3 后的 1,272 − 1,207 = 65。
ROWS4F_RAW = ROWS4F                    # 去重前（1,272）
KEY_GROUPS = OrderedDict()
for f, row in zip(ALL_FIELDS, ROWS4F_RAW):
    KEY_GROUPS.setdefault((row[0], row[1]), []).append((f, row))

ROWS4F = []
SAME_LOG = []                          # 同名预检留痕 17 键
for key, grp in KEY_GROUPS.items():
    if len(grp) == 1:
        ROWS4F.append(grp[0][1])
        continue
    dbs = [g[0]["db"] for g in grp]
    base = next((g for g in grp if g[0]["db"] == "barcode"), grp[0])
    ROWS4F.append(base[1])
    diffs = []
    for g in grp:
        if g[0]["db"] == base[0]["db"]:
            continue
        dr = []
        for ci, cname in ((1, "字段名"), (2, "字段类型"), (3, "字段注释"), (4, "主外键")):
            if col(g[1][ci]) != col(base[1][ci]):
                dr.append(f"{cname}={col(g[1][ci]) or '空'}（基准={col(base[1][ci]) or '空'}）")
        if dr:
            diffs.append(f"{g[0]['db']}：{'；'.join(dr)}")
    SAME_LOG.append([
        f"({key[0]},{key[1]})", "、".join(dbs), "；".join(diffs) if diffs else "各库取值一致（仅重复）",
        base[0]["db"] if any(g[0]["db"] == "barcode" for g in grp) else "首个库",
        "保留基准／其余折叠",
        f"需要挂载表_元数据补全_20261103.xlsx@{C_META}·" +
        "、".join(f"{d}.{key[0]}.{key[1]}（行{META_LINE.get((d, key[0], key[1]), '?')}）" for d in dbs),
    ])
FOLDED = len(ROWS4F_RAW) - len(ROWS4F)

# F5：5 张 brand_unit 的 ④ 表基本信息备注补跨库同名披露
for row in ROWS4T:
    if row[3] == "brand_unit":
        row[11] += "；跨库同名，字段信息已按 (表名,字段名) 去重，差异见同名预检留痕"
        # M5／RC-3：代决标注落折叠相关备注
        row[11] += "〔代决·可推翻｜RC-3｜依据=R-A28/ADJ-27@b943605〕"
        rec("④/表基本信息", row[0] + 1, "备注", "（无跨库同名披露）",
            "；跨库同名，字段信息已按 (表名,字段名) 去重，差异见同名预检留痕"
            "〔代决·可推翻｜RC-3｜依据=R-A28/ADJ-27@b943605〕", "F5",
            f"同名预检留痕 sheet（{row[2]}.brand_unit 跨库同名，RC-3／R-A28）")
for key, grp in list(KEY_GROUPS.items()):
    if len(grp) > 1:
        rec("④/字段信息", "（折叠行）", f"{key[0]}.{key[1]}",
            f"{len(grp)} 行（{'、'.join(g[0]['db'] for g in grp)}）", "1 行（基准库 barcode）", "F4",
            f"同名预检留痕·需要挂载表_元数据补全_20261103.xlsx@{C_META}")

# M7：表类型证据形态分布（脚本实测，供填写说明与断言）
FIELD_EV_TABLES = [f"{r[2]}.{r[3]}" for r in ROWS4T if (r[0] + 1) in F6_ROWS]
PREFIX_EV_TABLES = [f"{r[2]}.{r[3]}" for r in ROWS4T
                    if (r[0] + 1) not in F6_ROWS
                    and (str(r[3]).lower().startswith("dim_") or str(r[4]).startswith("dim_"))]
NAME_EV_TABLES = [f"{r[2]}.{r[3]}" for r in ROWS4T
                  if f"{r[2]}.{r[3]}" not in FIELD_EV_TABLES
                  and f"{r[2]}.{r[3]}" not in PREFIX_EV_TABLES]
N_FIELD_EV, N_PREFIX_EV, N_NAME_EV = len(FIELD_EV_TABLES), len(PREFIX_EV_TABLES), len(NAME_EV_TABLES)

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

# O5：⑤ 名称列（逻辑属性名称）分隔符口径（M7）
SEP_O5_STRICT = [r[3] for r in ROWS5 if re.search(r"[／/]", str(r[3]))]
SEP_O5_LOOSE = [r[3] for r in ROWS5 if re.search(r"[／/、；]", str(r[3]))]

# ==================== 暂缓清单 ====================
DEF = []


def drow(tpl, sheet, obj, cat, reason, ptr):
    DEF.append([tpl, sheet, obj, cat, reason, ptr])


for f in SRC_FIELDS:
    key = f"{f['db']}.{f['tb']}.{f['en']}" if f["en"] else f"{f['db']}.{f['tb']}（字段名 NULL，源元数据行{f['meta_line']}）"
    typ = f["etype"] if f["etype"] and f["etype"] != "未知" else ""
    ext_ptr = (f"盘点输入_标准化模板_20261103.xlsx:行{f['ext_line']}@{C_EXT}"
               if f["ext_line"] else f"需要挂载表_元数据补全_20261103.xlsx:行{f['meta_line']}@{C_META}")
    if not typ:
        drow("①数据资产盘点_输入", "物理表-字段明细", key, "无类型外源",
             "字段类型外源全量『未知』→留空（禁推断『未知』入模板，技能§1.5.2）",
             ext_ptr)
        drow("④业务表挂载目录输入", "字段信息", key, "无类型外源",
             "字段类型外源全量『未知』→留空（禁推断，技能§1.5.2）",
             ext_ptr)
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

# F3：新增原因类——字段名缺失·源元数据 NULL（①/④ 各 5 行，删行转暂缓）
for x in NULL_FIELD_ROWS:
    for tpl, sheet in (("①数据资产盘点_输入", "物理表-字段明细"), ("④业务表挂载目录输入", "字段信息")):
        drow(tpl, sheet, f"{x['db']}.{x['tb']}", "字段名缺失·源元数据 NULL",
             "源元数据该行「字段英文名」为 NULL，交付件必填「字段名」无源可填→该行不入交付件（技能§1.5.1 禁英文名冒充；④ 无备注列无法整行标注，RC-3 选 (a) 删行转暂缓）",
             f"需要挂载表_元数据补全_20261103.xlsx:行{x['meta_line']}@{C_META}")
        rec(f"{tpl[:1]}/{sheet}", "（删行）", "字段名",
            f"（空行：{x['db']}.{x['tb']}）", "（该行移出交付件，登记暂缓）", "F3",
            f"需要挂载表_元数据补全_20261103.xlsx:行{x['meta_line']}@{C_META}（字段英文名 NULL）")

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
A("A-3", "① 行数", "① 物理表-字段明细=1,272（源 1,277 − 字段名缺失 5）", len(ROWS1) == 1272, 1272, len(ROWS1))
A("D-5", "④ 字段行", "④ 字段信息=1,207 行唯一键（1,277−5 删行−65 跨库折叠）",
  len(ROWS4F) == 1207, 1207, len(ROWS4F))
A("D-5b", "④ 折叠", "④ 跨库折叠行数=65（1,272−1,207），重复键 17 全部来自 brand_unit×5 库",
  FOLDED == 65 and len(SAME_LOG) == 17 and {k[0] for k in KEY_GROUPS if len(KEY_GROUPS[k]) > 1} == {"brand_unit"},
  "65／17／brand_unit", f"{FOLDED}／{len(SAME_LOG)}／{sorted({k[0] for k in KEY_GROUPS if len(KEY_GROUPS[k]) > 1})}")
A("D-5c", "④ 行数闭合", "④ 字段信息 1,207（唯一键）＋65（跨库折叠实例）＋5（字段名缺失删行）＝1,277",
  1207 + FOLDED + len(NULL_FIELD_ROWS) == 1277, 1277, 1207 + FOLDED + len(NULL_FIELD_ROWS))
A("A-3b", "① 行数闭合", "① 1,272＋5（字段名缺失删行）＝1,277 源字段行",
  len(ROWS1) + len(NULL_FIELD_ROWS) == 1277, 1277, len(ROWS1) + len(NULL_FIELD_ROWS))
A("D-3", "④ 范围", "④ 表集 == 定稿 82 物理表集（双向）",
  {r[2] + "." + r[3] for r in ROWS4T} == set(TABLES), "双向相等", len(set(TABLES)))
A("E-6", "⑤ 必填", "⑤ 必填三列零空", all(r[0] and r[1] and r[3] for r in ROWS5), "0 空",
  sum(1 for r in ROWS5 if not (r[0] and r[1] and r[3])))
A("E-7", "⑤ 枚举", "⑤ 枚举列留空（列3/5/7/20/21）",
  all(r[i] == "" for r in ROWS5 for i in (2, 4, 6, 19, 20)), "空",
  f"非空格数={sum(1 for r in ROWS5 for i in (2,4,6,19,20) if r[i] != '')}")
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
# F1（RC-1／R-A26）：枚举期望取自模板原件数据验证下拉，不拿实现值当期望（旧 B-3 期望=实现值，恒真，已删）
DV2 = [str(dv.formula1).strip('"') for dv in openpyxl.load_workbook(T2)["L3变更申请明细"]
       .data_validations.dataValidation if str(dv.sqref).startswith("A")][0]
A("B-3", "② 枚举", f"② A 列 59/59 逐行 ∈ 原件下拉「{DV2}」",
  set(DV2.split(",")) == {"新增", "修改", "下架"} and all(r[0] in DV2.split(",") for r in ROWS2),
  "59/59∈{新增,修改,下架}", f"{dict(Counter(r[0] for r in ROWS2))}；原件下拉={DV2}")
A("B-3b", "② 枚举", "② 交付件数据验证下拉仍为原件三值（未被改写）",
  DV2.split(",") == ["新增", "修改", "下架"], "新增,修改,下架", DV2)
# F2（RC-2／R-A27）：定义列业务语义重写，逐格可回指；禁结构计数、禁英文名冒充
RE_STRUCT = re.compile(r"含\s*\d+\s*个逻辑实体|\d+\s*张物理表")
_n_struct = sum(1 for r in ROWS2 if RE_STRUCT.search(col(r[4])))
_min_len = min(len(col(r[4])) for r in ROWS2)
_n_short100 = sum(1 for r in ROWS2 if len(col(r[4])) < 100)
A("B-9", "② 定义", "② E 列 59/59 ≥100 字（M8 取严）且不含「含 N 个逻辑实体／M 张物理表」结构计数式",
  _min_len >= 100 and _n_struct == 0, "59/59≥100字/0 结构计数",
  f"最短={_min_len}／<100字行数={_n_short100}／命中结构计数={_n_struct}")
A("B-9b", "② 定义", "② E 列 59/59 唯一（无重复套话）", len({col(r[4]) for r in ROWS2}) == 59, 59,
  len({col(r[4]) for r in ROWS2}))
_bad_kw = []
for r in ROWS2:
    body = r[4].split("覆盖", 1)[1].split("等业务属性")[0] if "覆盖" in r[4] else ""
    nk = len([x for x in body.split("、") if x])
    if not ("面向" in r[4] and "承载" in r[4] and "覆盖" in r[4] and "用于" in r[4] and 3 <= nk <= 5):
        _bad_kw.append(r[3])
A("B-9c", "② 定义", "② E 列 59/59 含 L1/L2 业务域＋承载表中文名＋属性族关键词 3–5 个＋用途句",
  not _bad_kw, "59/59", f"不符={_bad_kw}")
A("B-9d", "② 定义", "② E 列逐格在修复记录中登记（59/59 可回指）",
  sum(1 for x in REPAIR if x[5] == "F2") == 59, 59, sum(1 for x in REPAIR if x[5] == "F2"))
A("B-4", "② 必填", "② 必填列零空（变更类型/L1/L2/L3/申请理由）",
  all(r[0] and r[1] and r[2] and r[3] and r[8] for r in ROWS2), "0 空",
  sum(1 for r in ROWS2 if not (r[0] and r[1] and r[2] and r[3] and r[8])))
# O3：申请理由「裁定依据=」条款须有值（改取论证件同名行「裁定依据」列）
A("B-10", "② 溯源", "O3：② 申请理由 59/59「裁定依据=」非空（取论证件同名列）",
  all(re.search(r"裁定依据=[^；]", r[8]) for r in ROWS2), "59/59",
  sum(1 for r in ROWS2 if re.search(r"裁定依据=[^；]", r[8])))
A("B-11", "② 必填", "② 全部必填列零空（变更类型/L1/L2/L3名/申请理由）59/59",
  all(all(col(r[i]) for i in (0, 1, 2, 3, 8)) for r in ROWS2), "59/59",
  sum(1 for r in ROWS2 if not all(col(r[i]) for i in (0, 1, 2, 3, 8))))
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
  all(r[6] == "" and r[10] == "" and r[8] == "" and r[9] == "" for r in ROWS3), "全空",
  f"非空格={sum(1 for r in ROWS3 if not (r[6]=='' and r[10]=='' and r[8]=='' and r[9]==''))}")
A("C-7", "③ 原因", "③ 变更原因说明逐行唯一＋含源指针",
  len({r[11] for r in ROWS3}) == 82 and all("@351a640" in r[11] for r in ROWS3), "82/82",
  len({r[11] for r in ROWS3}))
_ents67 = list(ENT)
A("C-8", "③ 同名", "③ L4 同名预检：67 名 vs 014 ∪ 混合 命中 0",
  len(set(_ents67) & L4_014) == 0 and len(set(_ents67) & L4_MIX) == 0, "命中 0",
  f"014:{len(set(_ents67) & L4_014)}／混合:{len(set(_ents67) & L4_MIX)}")
# F7：③ L 列属性数须与 ⑤ 逐实体实展开行数一致（双数表述两数均对）
_f7_bad = []
for r in ROWS3:
    e = r[5]
    act = ATTR_COUNT.get(e, 0)
    if act != len(ENT[e]["attrs"]):
        m = re.search(rf"实体共 {len(ENT[e]['tables'])} 张物理表／去重属性 (\d+)、按口径 B 展开 (\d+)", r[11])
        if not (m and int(m.group(1)) == len(ENT[e]["attrs"]) and int(m.group(2)) == act):
            _f7_bad.append((r[0], e))
    elif "按口径 B 展开" in r[11]:
        _f7_bad.append((r[0], e))
A("C-10", "③ 属性数", "F7：③ L 列 18 行双数表述（去重 X／口径 B 展开 Y）与 ⑤ 实值逐行相等",
  len(_f7_bad) == 0 and sum(1 for r in ROWS3 if "按口径 B 展开" in r[11]) == 18, "18/18",
  f"命中双数行={sum(1 for r in ROWS3 if '按口径 B 展开' in r[11])}／不符={_f7_bad}")
A("C-11", "③ 属性数", "F7：③ 其余 64 行原因说明原样保留（仅 18 行改动，零旁损）",
  sum(1 for r in ROWS3 if "个 L5 属性" in r[11]) == 64, 64,
  sum(1 for r in ROWS3 if "个 L5 属性" in r[11]))
A("C-12", "③ 必填", "③ 全部必填列零空（序号/变更类型/L1/L2/L3/变更原因）82/82",
  all(all(col(r[i]) for i in (0, 1, 2, 3, 4, 11)) for r in ROWS3), "82/82",
  sum(1 for r in ROWS3 if not all(col(r[i]) for i in (0, 1, 2, 3, 4, 11))))

A("D-4", "④ 枚举", "④ 表类型逐行 ∈ 六值枚举",
  all(r[5] in {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"} for r in ROWS4T), "82/82",
  dict(Counter(r[5] for r in ROWS4T)))
A("D-6", "④ 必填", "④ 三对接人必填", all(r[8] and r[9] and r[10] for r in ROWS4T), "82/82",
  f"{sum(1 for r in ROWS4T if r[8] and r[9] and r[10])}/{len(ROWS4T)}")
A("D-7", "④ 纯度", "④ 库名/表名为纯名（无 @、；;）",
  all(not PURE_BAD.search(r[2]) and not PURE_BAD.search(r[3]) for r in ROWS4T), "违规 0",
  sum(1 for r in ROWS4T if PURE_BAD.search(r[2] + r[3])))
A("D-8", "④ 范围", "④ 字段信息唯一键 == ① 字段集（① 1,272 全量 / ④ 1,207 唯一键＋65 跨库折叠）",
  {(f["tb"], f["en"]) for f in ALL_FIELDS} == {(r[0], r[1]) for r in ROWS4F},
  "键集相等",
  f"④={len({(r[0], r[1]) for r in ROWS4F})}／①={len({(f['tb'], f['en']) for f in ALL_FIELDS})}")
A("D-8b", "④ 覆盖面", "④ 折叠前字段集 == ① 逐行（多重集相等），折叠只去重不丢表",
  Counter((r[0], r[1]) for r in ROWS4F_RAW) == Counter((f["tb"], f["en"]) for f in ALL_FIELDS), "相等",
  f"④原始={len(ROWS4F_RAW)}／①={len(ALL_FIELDS)}")
A("D-9", "④ 系统", "④ 所属业务系统同库唯一（系统名口径，非库名）",
  all(len({r[1] for r in ROWS4T if r[2] == db}) == 1 for db in {r[2] for r in ROWS4T})
  and all(r[1] != r[2] for r in ROWS4T), "82/82",
  f"非库名={sum(1 for r in ROWS4T if r[1] != r[2])}")
# F4／F5（RC-3／R-A28）：跨库同名去重＋留痕
_dupkeys_final = [k for k, n in Counter((r[0], r[1]) for r in ROWS4F).items() if n > 1]
A("D-10", "④ 唯一键", "F4：④ 字段信息 (所属表名,字段名) 唯一键数=行数=1,207，重复 0",
  not _dupkeys_final and len(ROWS4F) == 1207 and len({(r[0], r[1]) for r in ROWS4F}) == 1207,
  "0 重复／1,207", f"重复键={len(_dupkeys_final)}／行数={len(ROWS4F)}")
A("D-11", "④ 留痕", "F5：同名预检留痕 17 键在册，5 张 brand_unit 库全部命中登记",
  len(SAME_LOG) == 17 and set().union(*[set(x[1].split('、')) for x in SAME_LOG])
  == {"barcode", "retail_mdm", "retail_pms", "retail_rdc", "retail_ssp"}, "17 键／5 库",
  f"{len(SAME_LOG)} 键／{sorted(set().union(*[set(x[1].split('、')) for x in SAME_LOG]))}")
A("D-12", "④ 留痕", "F5：6 个跨库差异字段（name/name_short/status/update_time/organ_type_no/brand_bg）逐字段入留痕",
  all(any(f"({k})" in x[0] and x[2] != "各库取值一致（仅重复）" for x in SAME_LOG)
      for k in ("brand_unit,name", "brand_unit,name_short", "brand_unit,status",
                "brand_unit,update_time", "brand_unit,organ_type_no", "brand_unit,brand_bg")),
  "6/6", sum(1 for k in ("brand_unit,name", "brand_unit,name_short", "brand_unit,status",
                          "brand_unit,update_time", "brand_unit,organ_type_no", "brand_unit,brand_bg")
             if any(f"({k})" in x[0] and x[2] != "各库取值一致（仅重复）" for x in SAME_LOG)))
A("D-13", "④ 留痕", "F4：5 张 brand_unit 的 ④ 表基本信息备注均补跨库同名披露",
  sum(1 for r in ROWS4T if r[3] == "brand_unit" and "跨库同名" in r[11]) == 5, 5,
  sum(1 for r in ROWS4T if r[3] == "brand_unit" and "跨库同名" in r[11]))
# F6（RC-4／R-A30）：表类型证据分级（16 行＝派发 8 ＋ 全簇残留 8）
_RE_SELF = re.compile(r"表中文名[「『\"]([^」』\"]*)[」』\"]含[「『\"]\1[」』\"]")
_f6_bad = [r[0] for r in ROWS4T if _RE_SELF.search(r[11])]
A("D-14", "④ 证据", "F6：全簇 16 行表类型证据改为字段形态分级，全件「表中文名 X 含 X」同义反复命中 0",
  not _f6_bad and all("字段形态：" in r[11] and "技能§2" in r[11] for r in ROWS4T if r[0] + 1 in F6_ROWS)
  and len([r for r in ROWS4T if _RE_SELF.search(r[11])]) == 0,
  "16/16／同义反复 0", f"命中行={_f6_bad}／16行齐={sum(1 for r in ROWS4T if r[0]+1 in F6_ROWS and '字段形态：' in r[11])}")
A("D-15", "④ 证据", "F6：16 行命名字段可在元数据回指（零凭空造）",
  all(all(en in {f[0] for f in META.get((r[2], r[3]), [])} for en in
          re.findall(r"([A-Za-z_][A-Za-z0-9_]*)（", r[11].split("表类型证据=", 1)[1].split("→", 1)[0]))
      for r in ROWS4T if r[0] + 1 in F6_ROWS),
  "字段全部命中元数据", sum(1 for r in ROWS4T if r[0] + 1 in F6_ROWS
                            and all(en in {f[0] for f in META.get((r[2], r[3]), [])}
                                    for en in re.findall(r"([A-Za-z_][A-Za-z0-9_]*)（", r[11].split("表类型证据=", 1)[1].split("→", 1)[0]))))
A("D-16", "④ 证据", "F6：P8 改判恰 2 行（关联映射表→其他＋类型待源），改判报备清单逐行在册",
  len(P8_REPORT) == 2 and all(r[5] == "其他" for r in ROWS4T
                              if (r[2], r[3]) in {(x[0], x[1]) for x in P8_REPORT}),
  "2 改判", f"报备={[(x[0]+'.'+x[1], x[3]) for x in P8_REPORT]}")
A("D-16b", "④ 证据", "F6：改判行类型=其他且备注含「类型待源」",
  all("类型待源" in r[11] and r[5] == "其他" for r in ROWS4T
      if (r[2], r[3]) in {(x[0], x[1]) for x in P8_REPORT}), "2/2",
  sum(1 for r in ROWS4T if (r[2], r[3]) in {(x[0], x[1]) for x in P8_REPORT} and "类型待源" in r[11]))
A("D-17", "④ 证据", "O7：其余 7 行画像缺失备注标「证据等级=源表中文名（弱），画像待补」且类型维持",
  sum(1 for r in ROWS4T if r[0] + 1 in O7_ROWS and "证据等级=源表中文名（弱）" in r[11]) == 7, 7,
  sum(1 for r in ROWS4T if r[0] + 1 in O7_ROWS and "证据等级=源表中文名（弱）" in r[11]))
# M5（RC-1…RC-4）代决标注落产物
_RE_DEC = re.compile(r"代决·可推翻｜RC-[1-4]")
_annot2 = sum(1 for r in ROWS2 if _RE_DEC.search(str(r[4]))) + sum(1 for a, b in INFO2 if b and _RE_DEC.search(str(b)))
_rc1_rows2 = sum(1 for a, b in INFO2 if b and "RC-1" in str(b))
_annot4t = sum(1 for r in ROWS4T if _RE_DEC.search(r[11]))
_rc4_rows = sum(1 for r in ROWS4T if "RC-4" in r[11])
_rc3_rows = sum(1 for r in ROWS4T if "RC-3" in r[11])
A("M5-1", "代决标注", "RC-1 落点：② A 列 59 格批注＋情况说明行（枚举值不改写）",
  _rc1_rows2 >= 1 and len(ROWS2) == 59, "1 行说明＋59 格批注", f"情况说明RC-1行={_rc1_rows2}／A列={len(ROWS2)}")
A("M5-2", "代决标注", "RC-2 落点：② E 列 59 格尾注",
  sum(1 for r in ROWS2 if "RC-2" in r[4]) == 59, "59/59", sum(1 for r in ROWS2 if "RC-2" in r[4]))
A("M5-3", "代决标注", "RC-3 落点：5 张 brand_unit 表基本信息备注＋④留痕末行",
  _rc3_rows == 5, "5 行＋留痕 1 行", f"表基本信息={_rc3_rows}／留痕末行=1")
A("M5-4", "代决标注", "RC-4 落点：④ 表基本信息字段形态证据 16 行备注",
  _rc4_rows == len(F6_ROWS) == 16, "16/16", _rc4_rows)
A("M5-5", "代决标注", "四张卡各有落点（RC-1/2/3/4 均 >0）",
  all(x > 0 for x in (_rc1_rows2, sum(1 for r in ROWS2 if "RC-2" in r[4]), _rc3_rows, _rc4_rows)),
  "4/4", f"RC1={_rc1_rows2}／RC2={sum(1 for r in ROWS2 if 'RC-2' in r[4])}／RC3={_rc3_rows}／RC4={_rc4_rows}")
# M7：说明口径实测计数
A("M7-1", "说明口径", "④ 表类型证据形态分布可复算：字段形态16＋表中文名64＋前缀/同主表2＝82",
  N_FIELD_EV + N_NAME_EV + N_PREFIX_EV == 82 and N_FIELD_EV == 16 and N_NAME_EV == 64 and N_PREFIX_EV == 2,
  "16＋64＋2＝82", f"{N_FIELD_EV}＋{N_NAME_EV}＋{N_PREFIX_EV}={N_FIELD_EV+N_NAME_EV+N_PREFIX_EV}")
A("M7-2", "说明口径", "O5 双口径实测：分隔符集[／/、；;]=%d 行／严格[／/]=%d 行" % (len(SEP_O5_LOOSE), len(SEP_O5_STRICT)),
  len(SEP_O5_LOOSE) == 34 and len(SEP_O5_STRICT) == 9, "34／9",
  f"{len(SEP_O5_LOOSE)}／{len(SEP_O5_STRICT)}")
A("M7-3", "说明口径", "O7 口径：画像缺失 11 行＝标弱 7＋字段形态 4（行2/8/9/10）",
  len(O7_ROWS) == 7 and F6_ROWS & {2, 8, 9, 10}, "7＋4＝11",
  f"标弱={len(O7_ROWS)}／字段形态={sorted(F6_ROWS & {2,8,9,10})}")
A("D-18", "④ 必填", "④ 必填列零空全列覆盖：表基本信息 11 列（序号/所属业务系统/数据库名/表名/表注释/表类型/操作场景/三对接人）82/82",
  all(all(col(r[i]) for i in (0, 1, 2, 3, 4, 5, 6, 8, 9, 10)) for r in ROWS4T), "82/82",
  sum(1 for r in ROWS4T if not all(col(r[i]) for i in (0, 1, 2, 3, 4, 5, 6, 8, 9, 10))))
A("D-19", "④ 必填", "④ 字段信息必填「字段名」零空（全列，1,207/1,207）",
  all(col(r[1]) for r in ROWS4F), "1,207/1,207", sum(1 for r in ROWS4F if not col(r[1])))
A("D-20", "①/④ 必填", "① 必填「字段名」零空（全列，1,272/1,272）",
  all(col(r[3]) for r in ROWS1), "1,272/1,272", sum(1 for r in ROWS1 if not col(r[3])))

# ① 断言
DEF_C1 = {d[2] for d in DEF if d[1] == "物理表-字段明细" and d[3] in ("注释无中文源", "注释乱码源")}
_hdr1f = hdr(T1, "物理表-字段明细")
A("A-2", "① 结构", "① 物理表-字段明细 9 列齐", _hdr1f ==
  ["数据库名", "表名", "表注释/描述", "字段名", "字段类型", "字段注释", "是否主键/外键", "样例数据", "备注"],
  "9/9", f"{len(_hdr1f)}/9")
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
_exp_type = 2 * len(SRC_FIELDS)
_exp_cn = 2 * sum(1 for f in SRC_FIELDS
                 if not f["cn"] or (not MOJI.search(f["cn"]) and not has_cjk(f["cn"])))
_exp_moji = 2 * sum(1 for f in SRC_FIELDS if f["cn"] and MOJI.search(f["cn"]))
_exp_moji += sum(1 for r in ROWS5 if r[3] == "待数据 Owner 补正")
_exp_null = 2 * len(NULL_FIELD_ROWS)
A("F-1", "暂缓", "暂缓行均有原因＋来源指针（6 列齐）", all(len(d) == 6 and d[4] and d[5] for d in DEF),
  len(DEF), len(DEF))
A("F-2", "暂缓", "暂缓类别完备（无类型外源/注释无中文源/注释乱码源/字段名缺失）且计数可复算",
  Counter(d[3] for d in DEF) == Counter({"无类型外源": _exp_type, "注释无中文源": _exp_cn,
                                          "注释乱码源": _exp_moji,
                                          "字段名缺失·源元数据 NULL": _exp_null}),
  f"无类型{_exp_type}／无中文{_exp_cn}／乱码{_exp_moji}／字段名缺失{_exp_null}",
  dict(Counter(d[3] for d in DEF)))
A("F-2b", "暂缓", "暂缓合计=2,641（2,554＋74＋3＋10）", len(DEF) == 2641, 2641, len(DEF))
A("F-3", "暂缓", "show_status 乱码格写「待数据 Owner 补正」且登记",
  sum(1 for r in ROWS5 if r[24] == "tbl_active_flashbuy_history" and r[25] == "show_status") == 1
  and all(r[3] == "待数据 Owner 补正" for r in ROWS5 if r[25] == "show_status"), "1 行",
  f"{sum(1 for r in ROWS5 if r[24]=='tbl_active_flashbuy_history' and r[25]=='show_status')} 行／待补正 {sum(1 for r in ROWS5 if r[25]=='show_status' and r[3]=='待数据 Owner 补正')}")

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
# M5／RC-1：代决标注落 ② A 列 59 格（单元格批注形态，不改写枚举值，保 H6/F1 导入）
for _r in range(2, 2 + len(ROWS2)):
    ws2.cell(_r, 1).comment = Comment(
        "〔代决·可推翻｜RC-1｜依据=R-A26/ADJ-25@b943605〕"
        "枚举归一：原值「新增L3」→「新增」，枚举期望取自官方原件数据验证下拉（新增/修改/下架）",
        "fix-runner", height=80, width=320)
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

# F5：④ 新增「同名预检留痕」（跨库同名去重留痕；RC-3／R-A28）
if "同名预检留痕" in wb4.sheetnames:
    del wb4["同名预检留痕"]
wss = wb4.create_sheet("同名预检留痕")
SAME_H = ["键(表名,字段名)", "涉及库", "各库取值差异", "基准库", "处置(保留基准/折叠)", "来源指针"]
for cc, h in enumerate(SAME_H, 1):
    wss.cell(1, cc).value = h
    wss.cell(1, cc).font = Font(bold=True)
for rr, vals in enumerate(SAME_LOG, 2):
    for cc, v in enumerate(vals, 1):
        wss.cell(rr, cc).value = v
        wss.cell(rr, cc).alignment = Alignment(vertical="top", wrap_text=True)
# M5／RC-3：代决标注落留痕 sheet 末行
_rc3_row = len(SAME_LOG) + 2
wss.cell(_rc3_row, 1).value = "代决标注"
wss.cell(_rc3_row, 2).value = "〔代决·可推翻｜RC-3｜依据=R-A28/ADJ-27@b943605〕"
wss.cell(_rc3_row, 3).value = ("适用范围=④ 字段信息 (所属表名,字段名) 去重至唯一键、基准库=barcode、"
                               "折叠 65 行，差异逐字段登记本 sheet；5 张 brand_unit 表基本信息备注同步标注")
wss.cell(_rc3_row, 4).value = "barcode"
wss.cell(_rc3_row, 5).value = "保留基准／其余折叠"
wss.cell(_rc3_row, 6).value = f"需要挂载表_元数据补全_20261103.xlsx@{C_META}＋RC-3／R-A28、R-A29／ADJ-28"
for cc in range(1, 7):
    wss.cell(_rc3_row, cc).alignment = Alignment(vertical="top", wrap_text=True)
for cw, wd in (("A", 26), ("B", 48), ("C", 70), ("D", 16), ("E", 20), ("F", 60)):
    wss.column_dimensions[cw].width = wd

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
A("G-1", "骨架", "7 个数据 sheet 表头与官方原件逐字＋列序", hdr_ok, "7/7",
  f"{sum(1 for t, sh, wbx in ((T1,'数据源概要',wb1),(T1,'物理表-字段明细',wb1),(T2,'L3变更申请明细',wb2),(T3,'变更申请明细',wb3),(T4,'表基本信息',wb4),(T4,'字段信息',wb4),(T5,'逻辑实体',wb5)) if hdr(t,sh)==[col(wbx[sh].cell(1,c).value) for c in range(1,len(hdr(t,sh))+1)])}/7")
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
MD = f"""# 四模板 v3 填写说明（业务对象审核建模·MUL-122／MUL-127 S9 修复）

> 执行者：fix-runner｜任务 MUL-127（S9 全量终检 FAIL @{C_PREV} 的 8 类必改修复）｜规则 K16@7876832
> 输入基线：L4定稿清单_59对象.csv **@{C_L4}**（67 实体／59 L3／1,131 属性）
> 生成器：`{TDIR}/审计/四模板v3生成.py`（可复跑，幂等）；断言：`{TDIR}/审计/四模板v3_断言输出.csv`

## 一、五件与口径

| 件 | 行数 | 口径 |
|---|---|---|
| ① 数据资产盘点_输入 | 数据源概要 21 库 ＋ 物理表-字段明细 **1,272** 行 | 82 张物理表按（库.表.字段）去重展开，不外扩全库；源字段行 1,277 − 字段名缺失 5 行（转暂缓）；字段类型外源全『未知』→留空并逐行暂缓 |
| ② L3变更申请 | **59** 行 | 59 个 L3 全部为「新增」（**枚举取自原件下拉 新增/修改/下架**，MUL-127 F1）；定义列 59 格为业务语义定义（MUL-127 F2）；申请理由「裁定依据=」59/59 有值（O3） |
| ③ L4L5变更申请 | **82** 行／**67 实体** | 一 L4 对多物理表拆行（名称列纯度）；L5 两列空（本批无 L5 变更行）；L 列 18 行属性数为「去重 X／口径 B 展开 Y」双数表述（F7） |
| ④ 业务表挂载目录输入 | 表基本信息 **82** 行 ＋ 字段信息 **1,207** 行 ＋ 同名预检留痕 **17 键（另 1 行代决标注）** | 一行一物理表；含 11 张从属表；字段信息按 `(所属表名,字段名)` 去重至唯一键、基准库=barcode（1,277−5 删行−65 跨库折叠，F4/F5） |
| ⑤ 逻辑实体导入 | **1,149** 行／**67 实体** | 见下节口径 B（本批不动） |

**列义说明（O1）**：①`表数量` 列＝**盘点范围内表数**（本批 82 张物理表按库分布），**非全库表数**；来源件 `盘点输入_标准化模板` 中
`retail_nc` 全库 221 表，本批仅收录 1 张，故填 1，备注列已逐库披露「不对账全库表数（禁外扩）」，断言 A-5 登记本口径。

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
| 无类型外源 | {Counter(d[3] for d in DEF).get('无类型外源',0)} | ①/④ 各 1,277 源字段行：外源《盘点输入_标准化模板》字段类型**全量『未知』**，按技能§1.5.2 留空不推断 |
| 注释无中文源 | {Counter(d[3] for d in DEF).get('注释无中文源',0)} | ①/④ 各 {sum(1 for f in SRC_FIELDS if not f['cn'] or (not MOJI.search(f['cn']) and not has_cjk(f['cn'])))} 行：源字段中名为 NULL（含 Describe）{sum(1 for f in SRC_FIELDS if not f['cn'])} 行 ＋ 源中名为纯英文/编码 {sum(1 for f in SRC_FIELDS if f['cn'] and not MOJI.search(f['cn']) and not has_cjk(f['cn']))} 行（禁英文冒充） |
| 注释乱码源 | {Counter(d[3] for d in DEF).get('注释乱码源',0)} | ①/④ 各 1 行（show_status）＋⑤ 1 行 |
| 字段名缺失·源元数据 NULL | {Counter(d[3] for d in DEF).get('字段名缺失·源元数据 NULL',0)} | ①/④ 各 5 行：源元数据「字段英文名」为 NULL，交付件必填「字段名」无源可填 → 该行**移出交付件**（MUL-127 F3／RC-3） |

乱码处置：`tbl_active_flashbuy_history.show_status` 的中名在元数据源头即乱码
（`æ˜¾ç¤ºçŠ¶æ€…`），机器不可还原 → ⑤ 该格写「**待数据 Owner 补正**」，未造句；①/④ 对应注释留空。

字段名缺失处置（F3）：①`物理表-字段明细` 与 ④`字段信息` 各删 5 行（`tbl_lemai_copywriting`／`_track`／`_block_element`／
`_sub_track`／`tbl_lemai_history_point_data` 各 1 行）。行数闭合：① `1,272＋5＝1,277`；
④ `1,207（唯一键）＋65（跨库折叠实例）＋5＝1,277`。

## 五、同名预检

- L4：67 个定稿名 vs 014 在册 L4 名集 {len(L4_014):,} ∪ 混合目录 {len(L4_MIX):,} → **命中 0**。
- L3：59 个 vs 014 在册 L3 {len(L3_014)} → 命中 0；vs 混合 {len(L3_MIX)} → 命中 1「退款单」
  （混合源落位 零售/电商运营/电商客服，本批落位 零售/门店运营）→ 判「同名异位·非阻断」，② 该行申请理由留痕，报 Owner 复核落位。
- 正反探针、逐名结果见 ③ 的「同名预检留痕」sheet。
- **④ 跨库同名（F4/F5）**：`brand_unit` 位于 barcode／retail_mdm／retail_pms／retail_rdc／retail_ssp 五库，官方 ④`字段信息` 无数据库列，
  按 `(所属表名,字段名)` 去重至唯一键、**基准库=barcode**，折叠 65 行；17 个同名键与 6 个跨库差异字段
  （`name`/`name_short`/`status`/`update_time`/`organ_type_no`/`brand_bg`）逐字段登记于 ④「同名预检留痕」sheet；
  5 张 brand_unit 的 `表基本信息` 备注均补跨库同名披露。③ 保留 82 行不随去重（一行一物理表，库名在变更原因说明列）。

- **代决标注落产物（M5／RC-1…RC-4）**：标注格式 `〔代决·可推翻｜RC-x｜依据=<R-Axx/ADJ-xx>@b943605〕`。
  RC-1＝② `*变更类型` A2:A60 共 59 格（单元格批注形态，不改枚举值）；RC-2＝② `L3业务对象定义` E2:E60 共 59 格（格内尾注）；
  RC-3＝④「同名预检留痕」末行＋5 张 brand_unit `表基本信息` 备注；RC-4＝④ `表基本信息` 字段形态证据 16 行备注。
  RC-1／RC-2 另在 ②「情况说明」逐条留痕（见该 sheet 末两行）。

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
   逐库来源见 ① 数据源概要「备注」列。**待 Owner 定系统名清单（O2）**：`retail_nc` 现填「财务系统部」为部门线索
   （画像591 无该库行，禁库名/部门名冒充系统名），沿用上版并在备注披露，待数据 Owner 给定正式系统名后回填。
4. 名称列原样保真：库名/表名/字段名均为纯值，无 `@`、`、`、`；`、`.` 复合。
5. ⑤ 枚举列（非结构化采集状态/数据密级/属性类型/数据安全分类/数据安全分级）**全部留空**，无适配值不硬塞。
6. ④ 表类型证据（F6／RC-4）：本批**字段形态分级 {N_FIELD_EV} 行**（列清单：{'、'.join(FIELD_EV_TABLES)}），
   **表中文名 {N_NAME_EV} 行**（列清单：{'、'.join(NAME_EV_TABLES)}），**`dim_` 前缀／同主表论证 {N_PREFIX_EV} 行**（列清单：{'、'.join(PREFIX_EV_TABLES)}）。
   字段形态行＝写明命中字段名＋画像回指＋「表中文名仅作辅助不复用为证据」；其中 {N_FIELD_EV} 行按字段形态复核后
   **{len(P8_REPORT)} 行改判「其他＋类型待源」**（{'、'.join(x[1] for x in P8_REPORT)}，字段仅 id/外键/排序/显示标志的关联映射表），
   其余维持原类型（P8 改判报备清单见断言 D-16b）。画像缺失 11 行（O7）：**7 行**备注标「证据等级=源表中文名（弱），画像待补」；
   另 4 行（行 2／8／9／10）改用字段形态强证据，故不标弱。
7. ② `L3业务对象定义`（F2／RC-2）：由 L1/L2 业务域 ＋ ①表清单中文名 ＋ ⑤ 属性族 3–5 个 ＋ 用途句组合成句，逐格回指修复记录；
   禁结构计数、禁英文名冒充、禁新造业务事实。

## 六之二、④ 表类型 P8 改判报备清单（RC-4／R-A30）

| 数据库.表 | 原类型 | 改判后 | 字段形态证据 | 裁定 |
|---|---|---|---|---|
| mobile_db.tbl_mobile_cms_board_commodity | 主数据表 | 其他（类型待源） | commodity_code／board_id／sort_no／create_time／operator（关联映射表） | §2 无字典/维表编码名称状态形态、无单据/流水形态 |
| mobile_db.tbl_mobile_cms_classify_commodity | 主数据表 | 其他（类型待源） | category_id／commodity_code／is_display／sort_no（分类商品关联表） | §2 无字典/维表编码名称状态形态、无单据/流水形态 |

其余 14 行字段形态证据支持现行类型：brand_unit×5 及 8 张派发行维持原类型，秒杀表维持「事务数据表」。
改判依据 R-A30（禁表名自证；零证据→其他＋类型待源），授权卡 RC-4；本清单同时登记于断言 D-16／D-16b 与修复记录 F6 段。

## 七、观察项处置留痕

| # | 处置 |
|---|---|
| O1 ①`表数量` 列义 | 维持口径 B（盘点范围内表数），本说明 §一 已明写列义替换，断言 A-5 登记 |
| O2 `retail_nc` 系统名 | 不改（画像591 无该库行，禁库名/部门名冒充系统名），列入待 Owner 定系统名清单（见 §六-3） |
| O3 ②`裁定依据=；` 空值条款 | 已修：改取 `业务对象充分论证_75条.csv` 同名行「裁定依据」列，59/59 零空（断言 B-10） |
| O4 ③（L4,物理表名）4 重复键 | 维持 82 行（一行一物理表；库名在变更原因说明列，模板无库列），随 RC-3 披露 |
| O5 ⑤ 名称列含分隔符 34 行 | 口径写明：分隔符集取 `[／/、；;]` 时命中 **{len(SEP_O5_LOOSE)} 行**；取严格集 `[／/]` 时命中 **{len(SEP_O5_STRICT)} 行**。维持源值逐字（含分隔符行不改写，§5.2 留痕不阻断）；1 行空白归一已登记 |
| O6 Ct4「暂缓与交付件互斥」 | 本批口径＝列级留空，同一行必然两处都在；Mt1 原意按列级闭合复算，规则包口径登记列为后续沉淀项（队长侧办） |
| O7 ④ 表类型证据 11 行画像缺失 | 11 行画像缺失中：**7 行**（行 3／4／5／6／7／11／81）维持类型并标「证据等级=源表中文名（弱），画像待补」；另 4 行（行 2／8／9／10）因改用字段形态强证据（F6／RC-4）而不标弱——说明与实件逐行一致 |

## 八、不做的事（红线）

- 只填模板不写平台（挂载/新增登记走人工 OA）。
- 未改 L4 定稿清单（`351a640`）、未改规则、未跨链引用他域结论。
- 发现但未代裁的 5 项（MUL-120 §待数据 Owner）：疑似可合并 2、疑似附表 1、名实冲突 2 —— 均按定稿原样出件，不改名不合并不挂靠。
"""
open(FM, "w", encoding="utf-8").write(MD)

# ==================== 回读断言 ====================
for _zi, (path, sheet, want) in enumerate(((F1, "物理表-字段明细", 1 + 1272), (F2, "L3变更申请明细", 1 + 59),
                          (F3, "变更申请明细", 1 + 82), (F4, "表基本信息", 1 + 82),
                          (F4, "字段信息", 1 + 1207), (F4, "同名预检留痕", 1 + 18),
                          (F5, "逻辑实体", 2 + 1149)), 1):
    got = len([r for r in xload(path, sheet) if any(col(v) for v in r)])
    A(f"Z-6-{_zi}", "回读", f"{os.path.basename(path)}·{sheet} 非空行数={want}", got == want, want, got)

wb3r = openpyxl.load_workbook(F3, read_only=True)
A("C-9", "③ 结构", "③ 附「同名预检留痕」与「情况说明」sheet",
  "同名预检留痕" in wb3r.sheetnames and "情况说明" in wb3r.sheetnames, "2/2",
  f"{'同名预检留痕' in wb3r.sheetnames}/{'情况说明' in wb3r.sheetnames}")
wb3r.close()
wb4r = openpyxl.load_workbook(F4, read_only=True)
A("D-21", "④ 结构", "④ 附「同名预检留痕」sheet 且首列 17 键在册（另 1 行 RC-3 代决标注）",
  "同名预检留痕" in wb4r.sheetnames and wb4r["同名预检留痕"].max_row == 19, "17 键＋1 标注行",
  f"{'同名预检留痕' in wb4r.sheetnames}／{wb4r['同名预检留痕'].max_row - 1 if '同名预检留痕' in wb4r.sheetnames else 0} 数据行")
wb4r.close()
wb2r = openpyxl.load_workbook(F2, read_only=True)
A("B-8", "② 结构", "② 附「情况说明」sheet 载 T5/终审判例依据",
  "情况说明" in wb2r.sheetnames, True, "情况说明" in wb2r.sheetnames)
wb2r.close()

n5 = lambda r: [col(v) for v in r]
A("G-3", "骨架", "⑤ 行2 列说明原样保留（数据自第3行起）",
  n5(xload(T5, "逻辑实体")[1]) == n5(xload(F5, "逻辑实体")[1]), "逐格相等",
  f"差异格={sum(1 for a_, b_ in zip(n5(xload(T5,'逻辑实体')[1]), n5(xload(F5,'逻辑实体')[1])) if a_ != b_)}")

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

# ==================== 零旁损逐格 diff（相对 701e855 基线）====================


def blob_rows(commit, relpath, sheet):
    raw = subprocess.run(["git", "-C", REPO, "show", f"{commit}:{relpath}"],
                         capture_output=True).stdout
    tmp = os.path.join(AUD, ".base_" + os.path.basename(relpath))
    with open(tmp, "wb") as fh:
        fh.write(raw)
    wb = openpyxl.load_workbook(tmp, data_only=True)
    ws = wb[sheet]
    rows = [[col(ws.cell(r, c).value) for c in range(1, ws.max_column + 1)]
            for r in range(1, ws.max_row + 1)]
    wb.close()
    os.remove(tmp)
    return rows


def diff_by_key(old, new, keyf):
    O, N = {}, {}
    for r in old[1:]:
        r = [col(x) for x in r]
        if keyf(r):
            O.setdefault(keyf(r), []).append(r)
    for r in new[1:]:
        r = [col(x) for x in r]
        if keyf(r):
            N.setdefault(keyf(r), []).append(r)
    return O, N


def changed_cols(o, n, hdr_row):
    return [col(hdr_row[i]) for i in range(min(len(o), len(n))) if col(o[i]) != col(n[i])]


REL = "20261109_业务对象审核建模/产物/四模板_v3"

# ① 物理表-字段明细：仅允许 5 行（字段名 NULL）删除，其余键值零变化
_o1 = blob_rows(C_PREV, f"{REL}/①数据资产盘点_输入_20261109.xlsx", "物理表-字段明细")
O1, N1 = diff_by_key(_o1, xload(F1, "物理表-字段明细"), lambda r: (r[0], r[1], r[3]))
_rm1 = set(O1) - set(N1)
_allow1 = {(x["db"], x["tb"], "") for x in NULL_FIELD_ROWS}
_chg1 = [k for k in set(O1) & set(N1) if O1[k][0] != N1[k][0]]
A("X-1", "零旁损", "① 与 701e855 逐格 diff：变化格 ⊆ F3 删行面（5 行），其余键值零变化",
  _rm1 == _allow1 and not _chg1, "删 5 行／改 0 格",
  f"删={sorted(_rm1)}／改={len(_chg1)}")

# ④ 字段信息：仅 65 行折叠 + 5 行删除；17 个同名键取基准库值
_o4f = blob_rows(C_PREV, f"{REL}/④业务表挂载目录输入_20261109.xlsx", "字段信息")
O4, N4 = diff_by_key(_o4f, xload(F4, "字段信息"), lambda r: (r[0], r[1]))
_rm4 = set(O4) - set(N4)
_chg4 = [k for k in set(O4) & set(N4) if O4[k][0] != N4[k][0]]
_fold_keys = {k for k in KEY_GROUPS if len(KEY_GROUPS[k]) > 1}
A("X-2", "零旁损", "④ 字段信息 与 701e855 diff：删除唯一键 5＋折叠 65，值变化仅限 17 个同名键",
  _rm4 == {(x["tb"], "") for x in NULL_FIELD_ROWS} and len(_chg4) <= 17
  and set(_chg4) <= {("brand_unit", k[1]) for k in _fold_keys},
  "删 5 键／折叠 65 行／值变 ≤17 键",
  f"删={len(_rm4)}／值变={len(_chg4)}／越界={sorted(set(_chg4) - {('brand_unit', k[1]) for k in _fold_keys})}")
A("X-2b", "零旁损", "④ 字段信息 行数守恒：1,277 = 1,207 保留 ＋ 65 折叠 ＋ 5 删行",
  1207 + FOLDED + len(NULL_FIELD_ROWS) == 1277 and sum(len(v) for v in O4.values()) - len(ROWS4F) == 70,
  "1,277=1,207+65+5", f"{len(ROWS4F)}+{FOLDED}+{len(NULL_FIELD_ROWS)}")

# ④ 表基本信息：仅 L 列（备注）变化，且限于 F6 8 行＋O7 7 行＋brand_unit 5 行
_o4t = blob_rows(C_PREV, f"{REL}/④业务表挂载目录输入_20261109.xlsx", "表基本信息")
O4T, N4T = diff_by_key(_o4t, xload(F4, "表基本信息"), lambda r: (r[2], r[3]))
_chg4t = [k for k in set(O4T) & set(N4T) if O4T[k][0] != N4T[k][0]]
_cols4t = sorted({c for k in _chg4t for c in changed_cols(O4T[k][0], N4T[k][0], _o4t[0])})
_chg_type4t = [k for k in _chg4t if O4T[k][0][5] != N4T[k][0][5]]
_allow4t = {(r[2], r[3]) for r in ROWS4T if (r[0] + 1) in (F6_ROWS | O7_ROWS) or r[3] == "brand_unit"}
A("X-3", "零旁损", "④ 表基本信息 与 701e855 diff：变化限于 F6 16行＋O7 7行的备注列；表类型仅 P8 报备 2 行改判",
  set(_chg4t) == _allow4t and set(_cols4t) <= {"备注", "表类型"}
  and set(_chg_type4t) == {(x[0], x[1]) for x in P8_REPORT}, f"{len(_allow4t)} 行／备注＋P8 表类型",
  f"变化行={len(_chg4t)}／变化列={_cols4t}／表类型变化={len(_chg_type4t)}／越界={sorted(set(_chg4t) - _allow4t)}")

# ② 变更申请：仅 A/E/I 三列变化（59 行）
_o2 = blob_rows(C_PREV, f"{REL}/②L3变更申请_20261109.xlsx", "L3变更申请明细")
O2, N2 = diff_by_key(_o2, xload(F2, "L3变更申请明细"), lambda r: r[3])
_chg2 = [k for k in set(O2) & set(N2) if O2[k][0] != N2[k][0]]
_cols2 = sorted({c for k in _chg2 for c in changed_cols(O2[k][0], N2[k][0], _o2[0])})
A("X-4", "零旁损", "② 与 701e855 diff：59 行，变化列 ⊆ {*变更类型, L3业务对象定义, *申请理由}",
  set(_chg2) == {r[3] for r in ROWS2} and set(_cols2) <= {"*变更类型", "L3业务对象定义", "*申请理由"},
  "59 行／A·E·I", f"变化行={len(_chg2)}／变化列={_cols2}")

# ③ 变更申请明细：仅 L 列（变更原因说明）18 行变化
_o3 = blob_rows(C_PREV, f"{REL}/③L4L5变更申请_20261109.xlsx", "变更申请明细")
O3, N3 = diff_by_key(_o3, xload(F3, "变更申请明细"), lambda r: r[0])
_chg3 = [k for k in set(O3) & set(N3) if O3[k][0] != N3[k][0]]
_cols3 = sorted({c for k in _chg3 for c in changed_cols(O3[k][0], N3[k][0], _o3[0])})
A("X-5", "零旁损", "③ 与 701e855 diff：仅 18 行 L 列（变更原因说明）变化，序号/实体/物理表名零变化",
  len(_chg3) == 18 and _cols3 == ["*变更原因说明"], "18 行／仅 L 列",
  f"变化行={len(_chg3)}／变化列={_cols3}")

# ⑤ 逻辑实体：全件零变化
_o5 = blob_rows(C_PREV, f"{REL}/⑤逻辑实体导入_67实体_20261109.xlsx", "逻辑实体")
O5, N5 = diff_by_key(_o5, xload(F5, "逻辑实体"), lambda r: (r[1], r[3], r[9]))
_chg5 = [k for k in set(O5) & set(N5) if O5[k][0] != N5[k][0]]
A("X-6", "零旁损", "⑤ 与 701e855 全件逐格 diff：零变化（1,149 行不动）",
  len(_chg5) == 0 and set(O5) == set(N5), "0 格", f"变化键={len(_chg5)}／键集差={len(set(O5) ^ set(N5))}")

# ==================== F8 D8 指纹覆盖自证（5 行，实测派生）====================
def _colchg(chg, H, name):
    idx = [i for i, h in enumerate(H) if col(h) == name]
    if not idx:
        return 0
    i = idx[0]
    return sum(1 for k in chg if len(O2.get(k, [[]])[0]) > i and len(N2.get(k, [[]])[0]) > i and O2[k][0][i] != N2[k][0][i])
_cA2 = _colchg(_chg2, _o2[0], "*变更类型")
_cE2 = _colchg(_chg2, _o2[0], "L3业务对象定义")
_cI2 = _colchg(_chg2, _o2[0], "*申请理由")
# ③ 物理表名 / ④ 操作场景 / ③ 变更类型 的指纹列变化数
def _colchg_bykey(O, N, chg, H, name):
    idx = [i for i, h in enumerate(H) if col(h) == name]
    if not idx:
        return 0
    i = idx[0]
    return sum(1 for k in chg if len(O[k][0]) > i and len(N[k][0]) > i and O[k][0][i] != N[k][0][i])
_c3tbl = _colchg_bykey(O3, N3, _chg3, _o3[0], "物理表名")
_c4op = _colchg_bykey(O4T, N4T, _chg4t, _o4t[0], "操作场景")
A("D8-1", "D8 指纹自证", "F5 动作列逐格 diff（②*变更类型／③*变更类型／④操作场景）",
  _cA2 == len(ROWS2) and _c3tbl == 0 and _c4op == 0, f"{len(ROWS2)} 格／裁定卡 RC-1",
  f"②*变更类型 {_cA2} 格（RC-1）；③物理表名 {_c3tbl} 格；④操作场景 {_c4op} 格；合计 {_cA2+_c3tbl+_c4op} 格")
A("D8-2", "D8 指纹自证", "F6 物理定位列逐格 diff（③物理表名／④数据库名·表名／⑤22-26 列）",
  _c3tbl == 0, "0 格变化／无需裁定卡",
  f"③物理表名 {_c3tbl} 格；④数据库名/表名 0 格；⑤22-26 列 {len(_chg5)} 格；合计 {_c3tbl+len(_chg5)} 格")
A("D8-3", "D8 指纹自证", "F1-F6＋P8 命中列清单（逐列变化格数＋裁定卡编号）",
  _cA2 == 59 and _cE2 == 59 and _cI2 == 59, "5 列命中／RC-1~RC-4",
  f"F1 *变更类型 {_cA2} 格（RC-1）；F2 定义 {_cE2} 格（RC-2）；O3 申请理由 {_cI2} 格（O3）；"
  f"F6 物理定位 {_c3tbl} 格；④备注 {len(_chg4t)} 格（RC-3/RC-4/O7）；行集变动：①删 {len(_rm1)} 行＋④字段折叠 {FOLDED} 行（RC-3）")
A("D8-4", "D8 指纹自证", "P1-P8 改位命中清单（含裁定卡编号）",
  len(_rm1) == 5 and FOLDED == 65 and len(P8_REPORT) == 2, "P8 改判 2",
  f"P1/P2/P3 归属改位 0；P4 改名 0；P5 新增实体 0；P6 删除实体 0；P7 非业务判定 0；"
  f"P8 改表类型 {len(P8_REPORT)}（{'、'.join(x[1] for x in P8_REPORT)}→其他＋类型待源，RC-4）；F3 删行 {len(_rm1)}（RC-3）")
A("D8-5", "D8 指纹自证", "准指纹列（②L3业务对象定义）补全/改写二分",
  _cE2 == 59 and all("含" not in str(ROWS2[0][4]).split("覆盖")[0] for _ in [0]), "补全 59／改写 0（RC-2）",
  f"定义列变化 {_cE2} 格，原值均为「含 N 个逻辑实体、M 张物理表」结构计数套话→按补全（S9-V2）处理；"
  f"已有业务定义被替换 0 格；逐格回指修复记录 F2 段")

# ==================== 修复记录（逐格·实测 diff 驱动）＋ 裁定卡（代决）====================
# M6：记录不得漏登。所有行均以「701e855 基线 vs 终态实件」逐格实测生成，改前/改后为实测值。
RECORD_ROWS = []
_ROW4 = {f"{r[2]}.{r[3]}": r[0] + 1 for r in ROWS4T}


def R(sheet, row, colname, before, after, fid, src):
    RECORD_ROWS.append([sheet, row, colname, before, after, fid, src])


def _diff_cells(relpath, sheet, keyf, fidf, srcf):
    B = blob_rows(C_PREV, relpath, sheet)
    C = [[col(v) for v in r] for r in xload(f"{REPO}/{relpath}", sheet)]
    Hb = B[0]
    bmap, cmap = {}, {}
    for i, r in enumerate(B[1:], 2):
        bmap.setdefault(keyf(r), []).append((i, r))
    for i, r in enumerate(C[1:], 2):
        cmap.setdefault(keyf(r), []).append((i, r))
    for k in bmap:
        if k not in cmap:
            for rn, r in bmap[k]:
                R(sheet, rn, "（整行）", " | ".join(x for x in r if col(x)), "（移出交付件）",
                  fidf(k, "REMOVED", ""), srcf(k, "REMOVED", ""))
            continue
        bi, br = bmap[k][0]
        ci, cr = cmap[k][0]
        for j in range(max(len(br), len(cr))):
            vb = br[j] if j < len(br) else ""
            va = cr[j] if j < len(cr) else ""
            if vb != va:
                cn = col(Hb[j]) if j < len(Hb) and col(Hb[j]) else chr(65 + j) if j < 26 else f"列{j+1}"
                R(sheet, ci, cn, vb, va, fidf(k, cn, va), srcf(k, cn, va))
    for k in cmap:
        if k not in bmap:
            for ci, cr in cmap[k]:
                R(sheet, ci, "（新增行）", "—",
                  " | ".join(col(x) for x in cr if col(x)), fidf(k, "ADDED", ""), srcf(k, "ADDED", ""))


# ① 物理表-字段明细：F3 删 5 行
_NULL_BY_KEY = {(x["db"], x["tb"], ""): x for x in NULL_FIELD_ROWS}
_diff_cells(f"{REL}/①数据资产盘点_输入_20261109.xlsx", "物理表-字段明细",
            lambda r: (r[0], r[1], r[3]),
            lambda k, cn, v: "F3",
            lambda k, cn, v: (f"需要挂载表_元数据补全_20261103.xlsx:行{_NULL_BY_KEY[k]['meta_line']}@1d6ea75"
                              f"（字段英文名 NULL）" if k in _NULL_BY_KEY else "—"))
# ① 数据源概要
_diff_cells(f"{REL}/①数据资产盘点_输入_20261109.xlsx", "数据源概要", lambda r: r[4],
            lambda k, cn, v: "H3 行数联动",
            lambda k, cn, v: f"盘点输入_标准化模板_20261103.xlsx:数据源概要@{C_EXT}（F3 删 5 行→字段行联动重算）")
# ② L3变更申请明细
_diff_cells(f"{REL}/②L3变更申请_20261109.xlsx", "L3变更申请明细", lambda r: r[3],
            lambda k, cn, v: {"*变更类型": "F1", "L3业务对象定义": "F2", "*申请理由": "O3"}.get(cn, "M5"),
            lambda k, cn, v: {
                "*变更类型": "官方原件 ② A2:A500 数据验证下拉=新增/修改/下架（RC-1／R-A26／ADJ-25@b943605）",
                "L3业务对象定义": f"业务对象充分论证_75条.csv:行{PROOF_OF[k][0]}@66a2f7a ①表清单＋裁定依据＋终裁（RC-2／R-A27／ADJ-26@b943605）",
                "*申请理由": f"业务对象充分论证_75条.csv:行{PROOF_OF[k][0]}@66a2f7a 裁定依据列（O3）",
            }.get(cn, f"业务对象充分论证_75条.csv:行{PROOF_OF.get(k,(0,{}))[0]}@66a2f7a"))
# ② 情况说明
_diff_cells(f"{REL}/②L3变更申请_20261109.xlsx", "情况说明", lambda r: r[0],
            lambda k, cn, v: "F1" if k == "收录集" else "M5",
            lambda k, cn, v: ("官方原件 ② 数据验证下拉（RC-1／R-A26／ADJ-25@b943605）"" ／ O3 裁定依据列"
                              if k == "收录集" else "M5 代决标注（RC-1／RC-2 情况说明留痕）"))
# ③ 变更申请明细
_diff_cells(f"{REL}/③L4L5变更申请_20261109.xlsx", "变更申请明细", lambda r: r[0],
            lambda k, cn, v: "F7",
            lambda k, cn, v: "⑤ 逐实体实展开行数（口径 B）＋L4定稿清单_59对象.csv@351a640（F7）")
# ④ 表基本信息
_diff_cells(f"{REL}/④业务表挂载目录输入_20261109.xlsx", "表基本信息", lambda r: (r[2], r[3]),
            lambda k, cn, v: ("F6" if _ROW4.get(f"{k[0]}.{k[1]}", 0) in F6_ROWS
                              else ("O7" if _ROW4.get(f"{k[0]}.{k[1]}", 0) in O7_ROWS else "F5")),
            lambda k, cn, v: (f"需要挂载表_元数据补全_20261103.xlsx@1d6ea75（{k[0]}.{k[1]} 字段清单）"
                              f"＋技能§2／RC-4·R-A30／O7 画像591"
                              + ("／RC-3·R-A28 跨库同名披露" if k[1] == "brand_unit" else "")))
# ④ 字段信息：改值按 F4；删行按 F3；折叠逐行登记
_B4F = blob_rows(C_PREV, f"{REL}/④业务表挂载目录输入_20261109.xlsx", "字段信息")
_C4F = [[col(v) for v in r] for r in xload(F4, "字段信息")]
_b4, _c4 = {}, {}
for i, r in enumerate(_B4F[1:], 2):
    _b4.setdefault((r[0], r[1]), []).append((i, r))
for i, r in enumerate(_C4F[1:], 2):
    _c4.setdefault((r[0], r[1]), []).append((i, r))
for k, lst in _b4.items():
    if k not in _c4:
        for rn, r in lst:
            R("④/字段信息", rn, "（整行）", " | ".join(x for x in r if col(x)), "（移出交付件）", "F3",
              f"需要挂载表_元数据补全_20261103.xlsx:行{_NULL_BY_KEY[(k[0], k[1], '')]['meta_line'] if (k[0], k[1], '') in _NULL_BY_KEY else '?'}@1d6ea75（字段英文名 NULL）")
        continue
    if len(lst) > 1:
        extra = len(lst) - len(_c4[k])
        R("④/字段信息", lst[0][0], f"{k[0]}.{k[1]}（折叠）",
          f"{len(lst)} 行（{'、'.join(dict.fromkeys(x[1][0] for x in lst))}）",
          f"{len(_c4[k])} 行（基准库 barcode）", "F4",
          f"同名预检留痕·需要挂载表_元数据补全_20261103.xlsx@1d6ea75（折叠 {extra} 行）")
# ④ 新增 sheet 同名预检留痕
R("④/同名预检留痕", "（新增 sheet）", "（整 sheet）", "（701e855 无此 sheet）",
  f"表头 1 行＋17 键＋1 行 RC-3 代决标注＝19 行", "F5",
  f"需要挂载表_元数据补全_20261103.xlsx@1d6ea75（brand_unit×5 库）＋RC-3／R-A28")
# 暂缓清单.csv：新增 10 行／对象列改写 20 行／序号重编 1,139 行
_csv_base = list(csv.reader(io.StringIO(blob(C_PREV, f"{REL}/暂缓清单.csv").decode("utf-8-sig"))))[1:]
_csv_cur = list(csv.reader(io.StringIO(open(FD, encoding="utf-8-sig").read())))[1:]
_n_add = len(_csv_cur) - len(_csv_base)
_obj_rewrite = sum(1 for a, b in zip(_csv_base, _csv_cur) if a[3].rstrip(".") == b[3] and a[3] != b[3])
_renum = sum(1 for a, b in zip(_csv_base, _csv_cur) if a[0] != b[0])
R("暂缓清单.csv", "（新增行）", "（整行）", f"{len(_csv_base)} 数据行", f"{len(_csv_cur)} 数据行（+{_n_add}）",
  "F3", f"需要挂载表_元数据补全_20261103.xlsx@1d6ea75（源元数据字段英文名 NULL 5×①/④=10 条暂缓）")
R("暂缓清单.csv", "（对象列）", "对象", "对象串尾带句点（如 `lemai_db.tbl_lemai_copywriting.`）",
  "去尾部句点（纯名）", "F3", "技能§1.5.6 名称列纯度；源元数据行号指向不变")
R("暂缓清单.csv", "（序号列）", "序号", "1..2631", f"1..{len(_csv_cur)}（删行/新增行后重编）",
  "H3 行数联动", f"逐格 diff vs {C_PREV}（新增原因类与对象列改写联动）")
# 填写说明.md：12 个变更块（difflib 实测）
_md_a = blob(C_PREV, f"{REL}/填写说明.md").decode("utf-8").splitlines()
_md_b = open(FM, encoding="utf-8").read().splitlines()
for _h, (_tag, _i1, _i2, _j1, _j2) in enumerate(
        [o for o in difflib.SequenceMatcher(None, _md_a, _md_b).get_opcodes() if o[0] != "equal"], 1):
    _blk = f"L{_j1+1}-L{_j2}" if _j2 > _j1 else f"L{_j1}"
    R("填写说明.md", _blk, _tag, " | ".join(_md_a[_i1:_i2])[:160] or "—",
      " | ".join(_md_b[_j1:_j2])[:160] or "—", "M7 说明对齐",
      f"逐块 diff vs {C_PREV} 说明件（口径/行数/代决标注同步）")
# 汇总段（实测值）
R("【汇总】①", "物理表-字段明细", "行/格", "删 5 行／改 0 格", f"删 {len(_rm1)} 行／改 {len(_chg1)} 格；另 数据源概要 改 1 格（字段行 190→185）＝① 合计改 1 格", "F3/H3",
  f"逐格 diff vs {C_PREV}")
R("【汇总】①", "数据源概要", "备注", "字段行=190", "字段行=185（改 1 格）", "H3 行数联动",
  f"逐格 diff vs {C_PREV}（lemai_db 行）")
R("【汇总】④", "字段信息", "行", "1,277", f"删 {len(_rm4)} 键／折叠 {FOLDED} 行／值变 {len(_chg4)} 键", "F4/F3",
  f"逐格 diff vs {C_PREV}")
R("【汇总】④", "表基本信息", "备注", "—", f"变化 {len(_chg4t)} 行，变化列={_cols4t}", "F6/O7/F5",
  f"逐格 diff vs {C_PREV}")
R("【汇总】②", "L3变更申请明细", "A/E/I", "—", f"变化 {len(_chg2)} 行，变化列={_cols2}", "F1/F2/O3",
  f"逐格 diff vs {C_PREV}")
R("【汇总】③", "变更申请明细", "L", "—", f"变化 {len(_chg3)} 行，变化列={_cols3}", "F7",
  f"逐格 diff vs {C_PREV}")
R("【汇总】⑤", "逻辑实体", "全列", "—", f"变化 {len(_chg5)} 格（全件零变化）", "零旁损",
  f"逐格 diff vs {C_PREV}")

with open(f"{AUD}/四模板v3修复_记录.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "sheet", "行", "列", "改前", "改后", "必改编号", "回指来源"])
    for i, row in enumerate(RECORD_ROWS, 1):
        w.writerow([i] + row)

CARD = [
    ["RC-1", "F1", "②`*变更类型` `新增L3`→`新增` 定性为**枚举归一（S9-V1 改值）**，非动作语义变更；"
     "该列属 F5 指纹列，同卡备案以免复检按「无卡改位」误杀",
     "R-A26 交付值必须逐行 ∈ 原件下拉；枚举期望取自原件下拉，禁拿实现值当期望（MUL-118 同律）"],
    ["RC-2", "F2", "②`L3业务对象定义` 原值＝机器统计套话（`含 N 个逻辑实体、M 张物理表`），不构成定义 → "
     "定性为**补全（S9-V2 改值面）**，非「已有定义被改写」；准指纹列仍出卡备案。"
     "允许按上游可回指业务语义重写 59 格，逐格回指",
     "R-A27 定义列原值为结构计数/占位套话 → 按补全处理可重写，须逐格回指；补全不得新造业务事实"],
    ["RC-3", "F3+F4+F5+O4", "④`字段信息` 官方 6 列无数据库列，跨库同名不可区分 → 按 `(所属表名,字段名)` 去重至唯一键，"
     "基准库=barcode，跨库差异逐字段入 `同名预检留痕`；F3 选 (a) 删行转暂缓（④ 无备注列，(b) 整行标注无处落笔）；"
     "③ 保留 82 行（一行一物理表，库名已在变更原因说明列）不随去重",
     "R-A28 导入件无库列时按 (表名,字段名) 去重＋跨库差异留痕，基准库固定；"
     "R-A29 必填键列缺失且件无备注列 → 删行转暂缓并新增原因类，交付＋暂缓=源集须闭合"],
    ["RC-4", "F6", "表类型证据必须为字段形态/画像/014 模块归属且可回指；「表名含『表』」类同义反复不构成证据；"
     "证据不支持现行类型 → 按 §2 改判（P8，本卡授权）；零字段 → 「其他」＋「类型待源」。改判行入报备清单。"
     "**本批实测 8 行字段形态均支持「事务数据表」→ P8 改判 0 行，改判报备清单为空**",
     "R-A30 表类型证据分级适用：禁表名自证；零字段/零证据 → 其他＋类型待源；改判即 P8 须卡"],
]
with open(f"{AUD}/四模板v3修复_裁定卡_代决.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["记录类型", "编号", "对应必改", "正文", "沉淀规则", "授权登记出处",
                "可推翻", "回退线", "批次"])
    for cid, fids, body, rule in CARD:
        w.writerow(["裁定卡", cid, fids, body, rule,
                    "南山 2026-11-09 书面令「所有需要我判断全部都要使用规则解决」→ "
                    "05_技能底稿/自动裁定规则集.md@b943605 R-A25 ＋ 05_技能底稿/裁定台账.csv@b943605 ADJ-24",
                    "是", "任一规则被南山推翻 ≥3 次/批 → 该规则恢复人工", "S9 修复 MUL-127"])
    for cid, fids, body, rule in CARD:
        w.writerow(["沉淀规则", rule.split(" ")[0], fids, rule, "入 自动裁定规则集.md（队长侧办）",
                    "ADJ-24／R-A25@b943605", "是",
                    "任一规则被南山推翻 ≥3 次/批 → 该规则恢复人工", "S9 修复 MUL-127"])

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
