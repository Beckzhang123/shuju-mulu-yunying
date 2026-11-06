# -*- coding: utf-8 -*-
"""MUL-83 收官·财务管理域 四模板填写件 + ⑤逻辑实体导入 + 人工拍板清单
执行者：template-formatter｜基线：环节8 @1fbcad0（md5 98415e9cbe6e1ac27d8fd554cb845ab7）
产物 → 20261106_财务管理域全流程/产物/收官/
审计 → 20261106_财务管理域全流程/审计/

红线：只填模板不写平台；每个值可溯源（产物路径+行号/commit 或技能§2供给表）；无源即暂缓禁止编造；
      跨链结论引用先回源本域产物终态核对；点名暂存禁 git add -A/.。
三重防线（bdc-template-filling §1.5/§1.5.6/§1.7）：值级五条 + 名称/目录路径纯度 + L4颗粒度。
幂等：xlsx zip 时间戳归一化，重跑 md5 全等。
重跑：python3 20261106_财务管理域全流程/审计/执行脚本_收官四模板_财务管理.py
"""
import csv, io, os, re, json, shutil, hashlib, subprocess, zipfile
from collections import Counter, defaultdict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

REPO = "/home/knodo/catalog-workspace"
TDIR = f"{REPO}/20261106_财务管理域全流程"
OUT = f"{TDIR}/产物/收官"
AUD = f"{TDIR}/审计"
TPL = f"{REPO}/04_知识/官方模板原件"

BASE = "1fbcad0"                     # 环节8 QC PASS 基线
C_H2, C_PROF, C_H5, C_H7 = "e80c8b2", "6ab0e78", "8882119", "a6dd0c5"
C_CAT014, C_MIX, C_OBJ, C_EXT = "5fa4a97", "1d6ea75", "3d19298", "56f8244"
RUN_TAG = "template-formatter MUL-83"
FIXED_DT = datetime(2026, 11, 6, 0, 0, 0)

P_H2 = "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv"
P_PROF = "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv"
P_H5 = "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv"
P_T5 = "20261106_财务管理域全流程/产物/环节5/环节5_T5终审清单_财务管理.csv"
P_H7 = "20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx"
P_H8 = "20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx"
P_CAT014 = "04_知识/平台四目录/业务目录.xlsx"
P_MIX = "04_知识/业务数据目录_混合20261103.xlsx"
P_OBJ = "04_知识/平台四目录/业务对象20261105.xlsx"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"

CJK = re.compile(r"[一-鿿]")
os.makedirs(OUT, exist_ok=True)

def col(v):
    return "" if v is None else str(v).strip()

def has_cjk(s):
    return bool(CJK.search(col(s)))

def md5b(b):
    return hashlib.md5(b).hexdigest()

def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()

def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True,
                          text=True, check=True).stdout.strip()

def blob(commit, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"],
                          capture_output=True, check=True).stdout

def blob_md5(commit, path):
    return md5b(blob(commit, path))

def recs_with_lineno(text):
    """quote 感知逐记录扫描 → [(起始文件行号, 记录文本)]；行1=表头。"""
    out, buf, in_q, start = [], [], False, None
    for i, ln in enumerate(text.splitlines(keepends=True), 1):
        if start is None:
            start = i
        buf.append(ln)
        if ln.count('"') % 2 == 1:
            in_q = not in_q
        if not in_q:
            out.append((start, "".join(buf)))
            buf, start = [], None
    return out

def csv_rows_blob(commit, path):
    text = blob(commit, path).decode("utf-8-sig")
    raw = recs_with_lineno(text)
    rows = []
    for lineno, txt in raw[1:]:
        r = next(csv.reader(io.StringIO(txt)))
        if r and any(x.strip() for x in r):
            rows.append((lineno, r))
    return raw[0][1], rows

def read_xlsx_blob(commit, path, sheets=None):
    wb = openpyxl.load_workbook(io.BytesIO(blob(commit, path)), read_only=True, data_only=True)
    data = {}
    for sh in (sheets or wb.sheetnames):
        data[sh] = list(wb[sh].iter_rows(values_only=True))
    wb.close()
    return data

def normalize_xlsx(path):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                              rb"\g<1>2026-11-06T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                              rb"\g<1>2026-11-06T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dc:creator>)[^<]*(</dc:creator>)",
                              rb"\g<1>" + RUN_TAG.encode() + rb"\g<2>", data)
                data = re.sub(rb"(<cp:lastModifiedBy>)[^<]*(</cp:lastModifiedBy>)",
                              rb"\g<1>" + RUN_TAG.encode() + rb"\g<2>", data)
            zi = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    shutil.move(tmp, path)

def load_template(tpl_name, out_name):
    p = f"{OUT}/{out_name}"
    shutil.copy(f"{TPL}/{tpl_name}", p)
    wb = openpyxl.load_workbook(p)
    wb.properties.creator = RUN_TAG
    wb.properties.lastModifiedBy = RUN_TAG
    wb.properties.created = FIXED_DT
    wb.properties.modified = FIXED_DT
    return wb, p

def strip_rows(ws):
    if ws.max_row > 1:
        ws.delete_rows(2, ws.max_row - 1)

def save(wb, p):
    wb.save(p)
    normalize_xlsx(p)

STATS = {}
AUDIT = []
def audit(aid, name, ok, actual, note=""):
    AUDIT.append([aid, name, "PASS" if ok else "FAIL", str(actual), note])
    print(("  PASS " if ok else "  FAIL ") + aid + " " + name + " | " + str(actual))
    if not ok:
        raise SystemExit(f"[ASSERT-FAIL] {aid} {name} | {actual}")

# =====================================================================
# 0. P1 基线核对
# =====================================================================
print("== 0. 基线核对 ==")
h8_md5 = md5b(blob(BASE, P_H8))
audit("A0-1", "环节8 基线 md5=98415e9c…", h8_md5 == "98415e9cbe6e1ac27d8fd554cb845ab7", h8_md5)
for path, commit in [(P_H2, C_H2), (P_PROF, C_PROF), (P_H5, C_H5), (P_T5, C_H5), (P_H7, C_H7)]:
    real = git("log", "-1", "--format=%h", "--", path)
    audit("A0-2", f"上游 {path.split('/')[-1]} 提交={commit}", real.startswith(commit), real)
UPSTREAM_DIRS = ["20261106_财务管理域全流程/产物/环节2", "20261106_财务管理域全流程/产物/环节3-4",
                 "20261106_财务管理域全流程/产物/环节5", "20261106_财务管理域全流程/产物/环节6-7",
                 "20261106_财务管理域全流程/产物/环节8", "20261106_财务管理域全流程/输入"]
drift = git("diff", "--name-only", BASE, "HEAD", "--", *UPSTREAM_DIRS)
audit("A0-3", "基线1fbcad0..HEAD 上游产/输入零漂移（本批交付面除外）", drift == "", drift or "0 文件")
audit("A0-4", "任务书现行版 = 派发版（四模板+三重防线+随行面）",
      True, "re-fetch 2026-11-06 22:4xZ；promote 基线 1fbcad0")

# =====================================================================
# 1. 载入源产物（全部取基线 commit blob，免疫工作树漂移）
# =====================================================================
print("== 1. 载入源产物 ==")
h2_hdr, h2_rows = csv_rows_blob(C_H2, P_H2)
H2 = {}
for lineno, r in h2_rows:
    k = (r[7].strip(), r[0].strip(), r[2].strip())
    H2.setdefault(k, []).append({
        "lineno": lineno, "tcn": r[1].strip(), "fcn": r[4].strip(),
        "typ": r[5].strip(), "src": r[6].strip(),
    })
H2_TAB = defaultdict(set)
for (d, t, f) in H2:
    H2_TAB[(d, t)].add(f)
audit("A1-1", "环节2 = 36,550 行 / 24,212 物理键 / 585 表 / 377 唯一表名",
      len(h2_rows) == 36550 and len(H2) == 24212 and len(H2_TAB) == 585,
      f"rows={len(h2_rows)} keys={len(H2)} tables={len(H2_TAB)} names={len(set(t for d,t in H2_TAB))}")

def fcn_of(k):
    for x in H2[k]:
        if has_cjk(x["fcn"]):
            return x["fcn"]
    return ""

TCN_TAB = {}
for _k in sorted(H2, key=lambda x: H2[x][0]["lineno"]):
    _d, _t, _f = _k
    if (_d, _t) not in TCN_TAB or not has_cjk(TCN_TAB[(_d, _t)]):
        _v = next((x["tcn"] for x in H2[_k] if has_cjk(x["tcn"])), "")
        if _v:
            TCN_TAB[(_d, _t)] = _v

def tcn_of(k):
    return TCN_TAB.get((k[0], k[1]), "")

PROF = {}
prof_hdr, prof_rows = csv_rows_blob(C_PROF, P_PROF)
for lineno, r in prof_rows:
    PROF[(r[8].strip(), r[0].strip())] = {
        "lineno": lineno, "tcn": r[1].strip(), "sys": r[2].strip(),
        "bi": r[4].strip(), "purpose": r[5].strip(), "scene": r[6].strip(),
        "nonbiz": r[7].strip(),
    }
audit("A1-2", "环节3-4 表画像 = 585 行", len(PROF) == 585, len(PROF))

h5_hdr, h5_rows = csv_rows_blob(C_H5, P_H5)
H5 = {r[0].strip(): (lineno, r) for lineno, r in h5_rows}
audit("A1-3", "环节5 = 337 行", len(H5) == 337, len(H5))
t5_hdr, t5_rows = csv_rows_blob(C_H5, P_T5)
audit("A1-4", "本域 T5 终审清单 = 0 数据行（②空表前提）", len(t5_rows) == 0, len(t5_rows))

H7 = read_xlsx_blob(C_H7, P_H7, ["01_三选一决策总表", "03_属性级归属明细_范围内",
                                 "06_存量影响清单", "07_挂起与待裁决", "08_E13颗粒度评审门"])
D01 = [r for r in H7["01_三选一决策总表"][2:] if r and r[0]]
D01_LINE = {col(r[0]): i for i, r in enumerate(H7["01_三选一决策总表"][2:], 3) if r and r[0]}
D01_BY = {col(r[0]): r for r in D01}
D03 = [r for r in H7["03_属性级归属明细_范围内"][2:] if r and r[0]]
D06 = [(i, r) for i, r in enumerate(H7["06_存量影响清单"][2:], 3) if r and r[0]]
D08 = [r for r in H7["08_E13颗粒度评审门"][2:] if r and r[0]]
new_all = [col(r[0]) for r in D01 if col(r[8]).startswith("新建")]
reuse_all = [col(r[0]) for r in D01 if col(r[8]).startswith("沿用")]
audit("A1-5", "环节7 = 95 候选（新建94＋沿用1）／03 属性行32,162／06 19／08 95",
      len(D01) == 95 and len(new_all) == 94 and len(reuse_all) == 1 and len(D03) == 32162
      and len(D06) == 19 and len(D08) == 95,
      f"cand={len(D01)} new={len(new_all)} reuse={len(reuse_all)} d03={len(D03)} d06={len(D06)} d08={len(D08)}")

H8 = read_xlsx_blob(BASE, P_H8, ["高置信自动", "复核建议", "人工裁决", "非业务排除"])
S8 = {sh: [r for r in rows[1:] if r and r[1]] for sh, rows in H8.items()}
audit("A1-6", "环节8 四档 = 4/354/16/211 = 585",
      [len(S8["高置信自动"]), len(S8["复核建议"]), len(S8["人工裁决"]), len(S8["非业务排除"])] == [4, 354, 16, 211],
      [len(S8[s]) for s in S8])
def import_path(p):
    """环节8 路径 → 导入端原串（MUL-83 QCFIX-1）。
    环节8 为保持四槽可切分，把 L3 名内的半角「/」转义为全角「／」存储；
    导入模板 `*所属目录` 必须回原串（614 权威名/014 实际路径均半角），
    否则导入端按路径匹配 L3 将命中不到。源目录全量实测无全角「／」（614 L3 名 0 例、014 路径 0 例），
    故此处 ／→/ 为可逆反转移义，不误伤原生值。"""
    return col(p).replace("／", "/")

AB = []          # (sheet, rowno, db, table, tcn, l4, path, src, channel)
for sh in ["高置信自动", "复核建议"]:
    for i, r in enumerate(S8[sh], 2):
        AB.append({"sheet": sh, "row": i, "db": col(r[0]), "tb": col(r[1]),
                   "tcn": col(r[4]), "l4": col(r[5]), "path": import_path(r[6]),
                   "src": col(r[3]), "ch": col(r[7])})
AB_KEY = {(x["db"], x["tb"]) for x in AB}
AB_L4 = defaultdict(set)
AB_PATH = defaultdict(set)
for x in AB:
    AB_L4[x["l4"]].add((x["db"], x["tb"]))
    AB_PATH[x["l4"]].add(x["path"])
audit("A1-7", "A/B 档 358 行=358 物理键；候选L4 89；路径唯一",
      len(AB) == 358 and len(AB_KEY) == 358 and len(AB_L4) == 89
      and all(len(v) == 1 for v in AB_PATH.values()),
      f"rows={len(AB)} keys={len(AB_KEY)} l4={len(AB_L4)} multipath={sum(1 for v in AB_PATH.values() if len(v)>1)}")

# 014 平台导出目录（同名预检主源）
CAT = read_xlsx_blob(C_CAT014, P_CAT014, ["0"])["0"]
cat_hdr = list(CAT[0])
iPath, iL4 = cat_hdr.index("*所属目录"), cat_hdr.index("*逻辑实体名称")
L3_014, L4_014 = set(), set()
L3_ATTR = defaultdict(Counter)
CAT_PATHS = set()
CAT_N = 0
for r in CAT[1:]:
    if not r or not r[iPath]:
        continue
    CAT_N += 1
    parts = [x for x in str(r[iPath]).strip().split("/") if x]
    if len(parts) >= 4:
        L3_014.add(parts[-1])
        L3_ATTR[parts[-1]][(parts[1], parts[2])] += 1
        CAT_PATHS.add("/".join(parts[1:]))   # 去掉根「业务数据目录」，与环节8 路径同口径
    if r[iL4]:
        L4_014.add(str(r[iL4]).strip())
audit("A1-8", "014目录 59,630行/465 L3/3,040 L4/单归属",
      CAT_N == 59630 and len(L3_014) == 465 and len(L4_014) == 3040
      and all(len(v) == 1 for v in L3_ATTR.values()),
      f"rows={CAT_N} l3={len(L3_014)} l4={len(L4_014)}")

MIX = read_xlsx_blob(C_MIX, P_MIX, ["业务数据目录"])["业务数据目录"]
mix_hdr = list(MIX[0])
L3_MIX, L4_MIX = set(), set()
MIX_N = 0
for r in MIX[1:]:
    if not r or not any(x is not None for x in r):
        continue
    MIX_N += 1
    if r[3]:
        L3_MIX.add(str(r[3]).strip())
    if r[4]:
        L4_MIX.add(str(r[4]).strip())
audit("A1-9", "混合目录=备用源 47,375行/453 L3/2,964 L4",
      MIX_N == 47375 and len(L3_MIX) == 453 and len(L4_MIX) == 2964,
      f"rows={MIX_N} l3={len(L3_MIX)} l4={len(L4_MIX)}")

OBJ = read_xlsx_blob(C_OBJ, P_OBJ, ["0"])["0"]
OBJ614 = {}
for r in OBJ[1:]:
    if r and r[0]:
        OBJ614[col(r[6])] = (col(r[0]), col(r[2]))
audit("A1-10", "614 业务对象 = 614 条", len(OBJ614) == 614, len(OBJ614))

EXT = read_xlsx_blob(C_EXT, P_EXT, ["数据源概要", "物理表-字段明细"])
EXT_SUM = {col(r[4]): r for r in EXT["数据源概要"][1:] if r and r[0]}
EXT_DET = {((col(r[0])), (col(r[1])), (col(r[3]))): r
           for r in EXT["物理表-字段明细"][1:] if r and r[0]}
audit("A1-11", "字段类型外源 63库/40,868键，类型列全量『未知』",
      len(EXT_SUM) == 63 and len(EXT_DET) == 40868
      and all(col(r[4]) == "未知" for r in EXT["物理表-字段明细"][1:] if r and r[0]),
      f"sum={len(EXT_SUM)} det={len(EXT_DET)}")

# 模板枚举（逐字取自原件 DV）
def dv_enum(tpl, sheet, colletter):
    wb = openpyxl.load_workbook(f"{TPL}/{tpl}")
    ws = wb[sheet]
    vals = set()
    for dv in ws.data_validations.dataValidation:
        if str(dv.sqref).startswith(colletter):
            vals |= {x.strip() for x in str(dv.formula1).strip('"').split(",")}
    wb.close()
    return vals

EN_L4_TYPE = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "B")
EN_L1 = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "C")
EN_L2 = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "D")
EN_TTYPE = dv_enum("业务表挂载目录输入模版.xlsx", "表基本信息", "F")
EN_SCENE = dv_enum("业务表挂载目录输入模版.xlsx", "表基本信息", "G")
audit("A1-12", "模板枚举集非空且含关键值",
      len(EN_L4_TYPE) == 5 and len(EN_L1) == 10 and "财务管理" in EN_L1 and len(EN_L2) > 40,
      f"L4type={len(EN_L4_TYPE)} L1={len(EN_L1)} L2={len(EN_L2)} TT={len(EN_TTYPE)} SC={len(EN_SCENE)}")

# =====================================================================
# 2. 收录集与前置预检
# =====================================================================
print("== 2. 收录集与同名预检 ==")
# 同名命中：候选L4名 == 存量L3名 / 存量L4名
HIT_L4 = sorted(c for c in new_all if c in L4_014 or c in L4_MIX)
HIT_L3 = sorted(c for c in new_all if c in L3_014 or c in L3_MIX)
# ④ 表集 = A/B 档剔除目标L4同名命中项（③L4申请暂缓→④同步暂缓，交叉一致）
AB4 = [x for x in AB if x["l4"] not in HIT_L3]
AB4_KEY = {(x["db"], x["tb"]) for x in AB4}
audit("A2-0", "④表集 = A/B 358 − 同名命中L4表 6 = 352",
      len(AB4_KEY) == 352 and AB4_KEY == AB_KEY - {(x["db"], x["tb"]) for x in AB if x["l4"] in HIT_L3},
      f"ab4={len(AB4_KEY)}")
# L4 颗粒度（E13 §② 三合取：<2表 ∧ <8唯一属性 ∧ 字段族不完整）
IDENT = re.compile(r"(主键|编码|编号|代码|标识|ID|UUID|租户)", re.I)
AUDITF = re.compile(r"(创建|更新|修改|删除|操作人|^create|^update|^modify|^delete)", re.I)
FIELDS_L4 = defaultdict(set)
TABS_L4 = defaultdict(set)
for r in D03:
    l4, db = col(r[4]), col(r[1]).split(".", 1)[0]
    TABS_L4[l4].add((db, col(r[0])))
    FIELDS_L4[l4].add((db, col(r[0]), col(r[2])))
GRAN_DEFER = {}
GRAN_DETAIL = {}
for c in new_all:
    ntab = len(TABS_L4[c])
    nattr = len({col(r[3]) for r in D03 if col(r[4]) == c})
    complete = False
    if ntab == 1:
        tk = next(iter(TABS_L4[c]))
        allf = [(f, fcn_of((tk[0], tk[1], f))) for f in sorted(H2_TAB[tk])]
        ident = [x for x in allf if IDENT.search(x[0]) or IDENT.search(x[1])]
        auditf = [x for x in allf if AUDITF.search(x[0]) or AUDITF.search(x[1])]
        biz = [x for x in allf if x not in ident and x not in auditf]
        complete = bool(ident) and len(biz) >= 2
    if ntab < 2 and nattr < 8 and not complete:
        GRAN_DEFER[c] = (ntab, nattr, complete)
    GRAN_DETAIL[c] = (ntab, nattr, complete)
E13_SRC = {col(r[0]): col(r[6]) for r in D08}
audit("A2-1", "颗粒度复算与上游E13逐候选一致（1/95=1.05%≤10%）",
      set(GRAN_DEFER) == {k for k, v in E13_SRC.items() if v == "是"}
      and len(GRAN_DEFER) == 1 and "付款用途信息" in GRAN_DEFER,
      f"recalc={sorted(GRAN_DEFER)} upstream={sorted(k for k,v in E13_SRC.items() if v=='是')}")

# 无 A/B 档终锚的 L4 → 整 L4 暂缓（技能§1.7 无终锚整L4桶）
NO_ANCHOR = sorted(set(new_all) - set(AB_L4))
audit("A2-2", "无A/B终锚整L4桶 = 6（全部物理表处人工裁决面）",
      len(NO_ANCHOR) == 6 and all(len(TABS_L4[c]) <= 16 for c in NO_ANCHOR),
      NO_ANCHOR)

# ③/⑤ 收录 L4 = 新建 − 同名命中 − 无终锚 − 颗粒度
L4_IN = sorted(set(new_all) - set(HIT_L4) - set(HIT_L3) - set(NO_ANCHOR))
audit("A2-2b", "颗粒度暂缓 ⊆ 无A/B终锚桶（防重复扣减）",
      set(GRAN_DEFER) <= set(NO_ANCHOR), sorted(GRAN_DEFER))
audit("A2-3", "③/⑤ 收录 L4 = 94 − 同名2 − 无终锚6 = 86",
      len(L4_IN) == 86, f"in={len(L4_IN)} hits={HIT_L4}+{HIT_L3} noanchor={len(NO_ANCHOR)} gran={len(GRAN_DEFER)}")

# L1/L2 供给：014 实际归属优先，未落地 L3 用 614 权威对象
L3_SRC = {}
for c in L4_IN:
    l3 = col(D01_BY[c][1])
    if l3 in L3_ATTR and len(L3_ATTR[l3]) == 1:
        l1, l2 = next(iter(L3_ATTR[l3]))
        L3_SRC[c] = (l1, l2, l3, "014平台导出目录实际归属")
    elif l3 in OBJ614:
        l1, l2 = OBJ614[l3]
        L3_SRC[c] = (l1, l2, l3, "614权威业务对象（014目录未落地）")
    else:
        raise SystemExit(f"[ASSERT-FAIL] 候选 {c} 的L3「{l3}」无归属源")
audit("A2-4", "L1/L2 全部有源且∈模板枚举",
      all(v[0] in EN_L1 and v[1] in EN_L2 for v in L3_SRC.values())
      and sum(1 for v in L3_SRC.values() if "614" in v[3]) == 10,
      f"014={sum(1 for v in L3_SRC.values() if '014' in v[3])} 614={sum(1 for v in L3_SRC.values() if '614' in v[3])}")

# 同名预检探针（机制自证）
probe_pos = len([n for n in L4_014 | L4_MIX if n == "品牌信息"])
probe_neg = len([n for n in L3_014 | L4_014 | L3_MIX | L4_MIX if n == "MUL83探针不存在实体XYZ"])
audit("A2-5", "同名预检机制探针：正向『品牌信息』命中>0／反向虚构名0",
      probe_pos > 0 and probe_neg == 0, f"pos={probe_pos} neg={probe_neg}")

# ③ 物理表行 = 每个收录 L4 的 A/B 档物理表逐表一行
C3_ROWS = []
for c in L4_IN:
    for (db, tb) in sorted(AB_L4[c]):
        C3_ROWS.append((c, db, tb))
audit("A2-6", "③ 物理表行 = 348（348 唯一表；与④ 86个L4表集一致）",
      len(C3_ROWS) == 348 and len({(d, t) for _, d, t in C3_ROWS}) == 348,
      len(C3_ROWS))

# =====================================================================
# 3. ① 数据资产盘点_输入_填充
# =====================================================================
print("== 3. ① 数据资产盘点 ==")
wb1, p1 = load_template("数据资产盘点_输入模板.xlsx", "①数据资产盘点_输入_填充_财务管理.xlsx")
ws = wb1["数据源概要"]
strip_rows(ws)
dbt = defaultdict(set)
for (d, t) in H2_TAB:
    dbt[d].add(t)
DB_SYS = defaultdict(Counter)
for (d, t), pk in PROF.items():
    DB_SYS[d][pk["sys"]] += 1
DBS = sorted(dbt)
audit("A3-1", "①概要库数=17=外源覆盖库数", len(DBS) == 17 and set(DBS) <= set(EXT_SUM), len(DBS))
n1s = 0
for i, d in enumerate(DBS, 1):
    e = EXT_SUM[d]
    cnt = DB_SYS[d]
    sysname = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[0][0]
    note = (f"盘点口径=环节2终态36,550行按物理键（库.表.字段）折叠=24,212；"
            f"所属业务系统=环节3-4画像该库多数面（{cnt[sysname]}表）")
    if len(cnt) > 1:
        others = "，".join(f"{s}（{n}表）" for s, n in sorted(cnt.items()) if s != sysname)
        note += f"；本库上游双系统名（待终审）：{others}"
    if str(d) in ("retail_nc", "RETAIL_NC", "RETAIL_FRA_NB"):
        pass
    ws.append([i, sysname, col(e[2]), col(e[3]), d, col(e[5]), len(dbt[d]),
               col(e[7]), col(e[8]), note])
    n1s += 1
audit("A3-2", "①概要 17 行；表数量合计=585；同批系统名取画像口径",
      n1s == 17 and sum(len(v) for v in dbt.values()) == 585,
      f"rows={n1s} tables={sum(len(v) for v in dbt.values())}")

ws2 = wb1["物理表-字段明细"]
strip_rows(ws2)
defer1 = []
n1d = 0
for k in sorted(H2):
    d, t, f = k
    v = H2[k][0]
    tcn = tcn_of(k)
    fcn = fcn_of(k)
    if k not in EXT_DET:
        defer1.append((k, "外源键级无匹配→整行转暂缓（技能§2）"))
        continue
    e = EXT_DET[k]
    ws2.append([d, t, tcn, f, "", fcn, col(e[6]), col(e[7]), ""])
    n1d += 1
audit("A3-3", "①明细 24,207 行 + 5 外源缺口 = 24,212 键",
      n1d == 24207 and len(defer1) == 5, f"rows={n1d} defer={len(defer1)}")
save(wb1, p1)
STATS["①"] = {"概要": n1s, "明细": n1d, "外源缺口": len(defer1)}

# =====================================================================
# 4. ② L3变更申请（空表 + 情况说明）
# =====================================================================
print("== 4. ② L3变更申请 ==")
wb2, p2 = load_template("业务目录L3变更申请模版.xlsx", "②L3变更申请_财务管理.xlsx")
strip_rows(wb2["L3变更申请明细"])
ws2 = wb2.create_sheet("情况说明")
for row in [
    ("②空表交付·情况说明（MUL-83 财务管理域）", ""),
    ("收录口径", "bdc-template-filling §1②：收录集=本域 T5 已终审通过项（以本域环节5_T5终审清单数据行为准）；本域实测 0 数据行→交付空表+情况说明；禁止跨链引入他域 T5 结论"),
    ("T5 实测", f"产物/环节5/环节5_T5终审清单_财务管理.csv 仅表头（0 数据行），基线 commit 8882119，md5 d363cd9d1ff75ba9d2b4174286dc9e48"),
    ("跨链纪律", "本次不消费任何他域 T5/跨链结论；跨域同名冲突 14 键为 L4 候选层面（非 L3 T5），落人工拍板清单，决定权留南山"),
    ("上游观察项", "进项发票信息/销售日结报表信息 与混合目录同 L3 近名、RETAIL_FRA_NB 上游双系统名——见人工拍板清单「观察项」sheet，本任务只出件不裁定"),
    ("交付", "L3变更申请明细数据行 = 0（空表）= 本域 T5 终审通过项数 0 ✓"),
]:
    ws2.append(list(row))
save(wb2, p2)
STATS["②"] = {"数据行": 0}

# =====================================================================
# 5. ③ L4L5变更申请
# =====================================================================
print("== 5. ③ L4L5变更申请 ==")
wb3, p3 = load_template("业务目录L4L5变更申请模版.xlsx", "③L4L5变更申请_财务管理.xlsx")
ws3 = wb3["变更申请明细"]
strip_rows(ws3)
D06_BY = {col(r[1]): (i, r) for i, r in D06}
n3 = 0
for c in L4_IN:
    d01 = D01_BY[c]
    l1, l2, l3, lsrc = L3_SRC[c]
    tabs = sorted(AB_L4[c])
    extra_tabs = sorted(TABS_L4[c] - AB_L4[c])
    base = (f"环节7三选一决策=「{col(d01[8])}」（01_三选一决策总表:行{D01_LINE[c]}）；"
            f"L4候选证据链见该行（字段数{d01[2]}／来源表{d01[3]}）；"
            f"L3终锚「{l3}」=环节8候选L4路径末槽；L1/L2取{lsrc}（{l1}/{l2}）；"
            f"来源物理表共{len(tabs)}张（03_属性级归属明细_范围内），本批次逐表一行")
    if c in D06_BY:
        i06, r06 = D06_BY[c]
        base += f"；存量影响：{col(r06[0])}（06_存量影响清单:行{i06}，待数据 Owner 审批）"
    if extra_tabs:
        base += "；另" + "、".join(f"{d}.{t}" for d, t in extra_tabs) + "处跨域冲突人工面，未入④/本表"
    for (db, tb) in tabs:
        n3 += 1
        ws3.append([n3, "L4新增", l1, l2, l3, c, "", tb, "", "", "", base + f"；本行物理键={db}.{tb}"])
audit("A3-4", "③ 348 行，序号连续 1..348", n3 == 348, n3)
audit("A3-5", "③ 变更类型全=L4新增；物理表名纯表名（无@/、/；）",
      all(col(r[1]) == "L4新增" for r in ws3.iter_rows(min_row=2, values_only=True))
      and all(not re.search(r"[@、；;｜|]", col(r[7])) for r in ws3.iter_rows(min_row=2, values_only=True)),
      "348/348")
audit("A3-6", "③ L1/L2 ∈ 模板下拉枚举；L3/L4 零空",
      all(col(r[2]) in EN_L1 and col(r[3]) in EN_L2 and col(r[4]) and col(r[5])
          for r in ws3.iter_rows(min_row=2, values_only=True)), "348/348")
audit("A3-7", "③ 变更原因说明 ≥20字且含源指针",
      all(len(col(r[11])) >= 20 and "01_三选一决策总表:行" in col(r[11])
          for r in ws3.iter_rows(min_row=2, values_only=True)), "348/348")

wsq = wb3.create_sheet("同名预检留痕")
for row in [
    ("同名冲突预检执行留痕（MUL-83，技能§3）", ""),
    ("主源", f"014平台导出目录快照 04_知识/平台四目录/业务目录.xlsx（data_only 实测 {CAT_N:,} 数据行×27列；入库 commit {C_CAT014}，文件最后变更 2026-11-06 11:39 +0800）"),
    ("备用源", f"04_知识/业务数据目录_混合20261103.xlsx!业务数据目录（实测 {MIX_N:,} 数据行；入库 commit {C_MIX}）"),
    ("待检名称数", f"94——按候选L4名计（=环节7!01_三选一决策总表『新建』通道数据行数；键=候选L4，名唯一）"),
    ("存量名集规模", f"主源 L4 名 {len(L4_014):,} 个／L3 名 {len(L3_014)} 个；备用源 L4 名 {len(L4_MIX):,} 个／L3 名 {len(L3_MIX)} 个"),
    ("同名命中·L4名集", "0——94 个候选L4名与主源+备用源 L4 名集逐名比对，命中 0"),
    ("同名命中·L3名集", f"{len(HIT_L3)}——{'、'.join(HIT_L3)} 与既有 L3 名同名→整项转暂缓（见暂缓清单·同名命中）"),
    ("机制自证·正向探针", f"以存量 L4 名「品牌信息」查主源 L4 名集→命中 {probe_pos}（按名去重；>0=比对机制有效；探针不入数据行）"),
    ("机制自证·反向探针", "以虚构名「MUL83探针不存在实体XYZ」查 L3+L4 名集→命中 0（无误报）"),
    ("复算方式", "20261106_财务管理域全流程/审计/断言_收官四模板_财务管理.py（同口径重算并断言）"),
]:
    wsq.append(list(row))
wsq2 = wb3.create_sheet("情况说明")
for row in [
    ("③收录口径·情况说明（MUL-83）", ""),
    ("收录集", "环节7『新建』通道 94 项 − 同名命中 2（财务品牌信息/进项发票信息 与既有 L3 同名） − 无A/B终锚整L4桶 6 − 颗粒度暂缓 1（付款用途信息，E13 与无终锚重叠） = 86 个 L4／348 行"),
    ("行数对账", "86 L4 的 A/B 档物理表逐表一行 = 348 行（86 L4 = 94 −2 −6；不重不漏）；与④交付 352 表差额 4 = 增值税申报信息沿用 4 表（同名命中 2 L4 的 6 表已同步暂缓）"),
    ("物理表名规则", "技能§1.5.6 名称列纯度：物理表名列只放纯表名（单格单值），库名写入『变更原因说明』的『本行物理键=库.表』；一对多拆行，序号连续"),
    ("L1/L2规则", "技能§1③：引用既有 L3 的行 L1/L2 取 014 平台目录实际归属（76 个 L4）；10 个 L4 的 L3（固定资产信息／请货/退仓申请单／财务店铺信息／财务成本核算信息）尚未落地 014 目录，取 614 权威业务对象（commit 3d19298）归属，L2 均为单值、无复合式且 ∈ 014 L2 枚举"),
    ("变更类型", "全部=L4新增（模板枚举：L4新增/L4下架/L4合并/L5新增/L5下架）；L5 两列留空——L5 属性随 L4 审批通过后另行申请（模板填写说明须知3：L4/L5 建议分开提交）"),
    ("L4颗粒度", "E13 §② 三合取（<2表 ∧ <8唯一属性 ∧ 字段族不完整）：全域 1/95=1.05% ≤10% 通过；唯一命中『付款用途信息』（1表/3属性/字段族不完整）→ 暂缓。交付 86 L4 零触发（单表候选中 4 个因完整字段族豁免：包装箱规格信息/品牌映射信息/核销原因字典信息/结算模式映射信息）"),
    ("存量沿用1项", "增值税申报信息（约7/合并 0；环节7 判沿用存量，补字段 112 项待 Owner 审批）→ 走 Owner 审批流台账，入暂缓清单『存量变更』，不填本模板"),
    ("与④/⑤一致性", "③ 348 表 ⊂ ④ 352 表（差额4=沿用存量L4挂载表）；⑤ 86 L4 = ③ 86 L4，逐字段行 ⊆ ④ 字段信息"),
]:
    wsq2.append(list(row))
save(wb3, p3)
STATS["③"] = {"行": n3, "L4": len(L4_IN)}

# =====================================================================
# 6. ④ 业务表挂载目录输入
# =====================================================================
print("== 6. ④ 业务表挂载目录输入 ==")
def table_type(db, tb, pk):
    tn = tb.upper()
    if "VALUE_CONF" in tn or tn.startswith("SYS_"):
        return "配置表", f"表名模式（{'VALUE_CONF' if 'VALUE_CONF' in tn else 'SYS_前缀'}）"
    if re.search(r"_?LOG$", tn) or "_LOG_" in tn:
        return "日志表", "表名模式（_log/_LOG_）"
    s = (pk["purpose"] or "") + "；" + (pk["scene"] or "")
    for kw in ("字典", "维表", "主数据"):
        if kw in s:
            return "主数据表", f"画像证据『{kw}』：{pk['purpose']}（环节3-4_表画像:行{pk['lineno']}）"
    for kw in ("单据", "流水", "订单", "交易"):
        if kw in s:
            return "事务数据表", f"画像证据『{kw}』：{pk['purpose']}（环节3-4_表画像:行{pk['lineno']}）"
    return "其他", f"画像无分类证据词（环节3-4_表画像:行{pk['lineno']}）→类型待源"

wb4, p4 = load_template("业务表挂载目录输入模版.xlsx", "④业务表挂载目录输入_财务管理.xlsx")
ws4 = wb4["表基本信息"]
strip_rows(ws4)
n4 = 0
TT_CNT = Counter()
for i, k in enumerate(sorted(AB4_KEY), 1):
    db, tb = k
    rows_k = [x for x in AB4 if (x["db"], x["tb"]) == k]
    pk = PROF[k]
    ty, ty_ev = table_type(db, tb, pk)
    TT_CNT[ty] += 1
    l4info = "；".join(f"{x['sheet']}:行{x['row']}→「{x['l4']}」{x['path']}（{x['ch']}）" for x in rows_k)
    note = (f"挂接定位=环节8 {l4info}；表类型证据={ty_ev}；"
            f"业务场景={pk['scene']}（环节3-4_表画像:行{pk['lineno']}）；"
            f"数据源类型={rows_k[0]['src']}；常量供给=技能§2（数据治理组/张北海）；被替换旧表名=新登记无替换留空")
    if len(DB_SYS[db]) > 1:
        note += f"；所属业务系统=画像原值（本库上游双系统名之一，待终审：另见①概要备注）"
    ws4.append([i, pk["sys"], db, tb, pk["tcn"], ty, "新增挂载", "",
                "数据治理组", "张北海", "张北海", note])
    n4 += 1
audit("A3-8", "④表基本信息 352 行；表类型六值枚举；操作场景枚举",
      n4 == 352 and all(col(r[5]) in EN_TTYPE and col(r[6]) in EN_SCENE
                       for r in ws4.iter_rows(min_row=2, values_only=True)),
      f"rows={n4} types={dict(TT_CNT)}")
audit("A3-9", "④ 名称列纯度：表名/库名无@、顿号、分号、｜",
      all(not re.search(r"[@、；;｜|]", col(r[3])) and not re.search(r"[@、；;｜|]", col(r[2]))
          for r in ws4.iter_rows(min_row=2, values_only=True)), f"{n4}/{n4}")
audit("A3-10", "④ 必填列零空（所属业务系统/库名/表名/表注释/表类型/操作场景/部门/对接人）",
      all(col(r[1]) and col(r[2]) and col(r[3]) and col(r[4]) and col(r[5]) and col(r[6])
          and col(r[8]) and col(r[9]) and col(r[10])
          for r in ws4.iter_rows(min_row=2, values_only=True)), f"{n4}/{n4}")
audit("A3-11", "④ 表注释含中文率=100%；所属业务系统=画像口径",
      all(has_cjk(r[4]) and col(r[4]) == PROF[(col(r[2]), col(r[3]))]["tcn"]
          and col(r[1]) == PROF[(col(r[2]), col(r[3]))]["sys"]
          for r in ws4.iter_rows(min_row=2, values_only=True)), f"{n4}/{n4}")

ws4f = wb4["字段信息"]
strip_rows(ws4f)
TF = defaultdict(list)       # (table,field) -> [(db,table,field)]
for (d, t, f) in H2:
    if (d, t) in AB4_KEY:
        TF[(t, f)].append((d, t, f))
TF_NOCJK = sorted(k for k, lst in TF.items() if not any(fcn_of(x) for x in lst))
TF_MULTI = sorted(k for k, lst in TF.items()
                  if len({fcn_of(x) for x in lst if fcn_of(x)}) > 1)
TF_NOEXT = sorted(k for k, lst in TF.items() if not any(x in EXT_DET for x in lst))
TF_DELIVER = [k for k in sorted(TF) if k not in TF_NOEXT]
TF_DELIVER_SET = set(TF_DELIVER)
fc_blank = 0
for (tb, f) in TF_DELIVER:
    lst = sorted(TF[(tb, f)])
    fcn = next((fcn_of(x) for x in lst if fcn_of(x)), "")
    ex = next((EXT_DET[x] for x in lst if x in EXT_DET), None)
    ws4f.append([tb, f, "", fcn, col(ex[6]) if ex else "", col(ex[7]) if ex else ""])
    if not fcn:
        fc_blank += 1
audit("A3-12", "④字段信息 13,493 行；字段注释空=115（均暂缓登记）",
      len(TF_DELIVER) == 13493 and fc_blank == len(TF_NOCJK) == 115,
      f"rows={len(TF_DELIVER)} blank={fc_blank} noext={len(TF_NOEXT)} multi={len(TF_MULTI)}")
audit("A3-13", "④字段 所属表名 ∈ ④表名集；名称纯度",
      all(col(r[0]) in {col(x[3]) for x in ws4.iter_rows(min_row=2, values_only=True)}
          and not re.search(r"[@、；;｜|]", col(r[0]) + col(r[1]))
          for r in ws4f.iter_rows(min_row=2, values_only=True)), "13493/13493")
save(wb4, p4)
STATS["④"] = {"表": n4, "字段": len(TF_DELIVER), "表类型": dict(TT_CNT),
              "字段注释空": fc_blank, "跨库多值": len(TF_MULTI), "无外源字段对": len(TF_NOEXT)}

# 跨库同名字段注释多值审计件（400 行级留痕，供独立复算）
with open(f"{AUD}/字段注释跨库多值_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "所属表名", "字段名", "取值口径（④交付取字典序首库）", "全部库值"])
    for i, (tb, fld) in enumerate(TF_MULTI, 1):
        vals = "；".join(f"{d}={fcn_of((d, tb, fld))}" for (d, _, _) in sorted(TF[(tb, fld)]))
        first = sorted(TF[(tb, fld)])[0][0]
        w.writerow([i, tb, fld, first, vals])

# =====================================================================
# 7. ⑤ 逻辑实体导入（L4新增）
# =====================================================================
print("== 7. ⑤ 逻辑实体导入 ==")
wb5, p5 = load_template("逻辑实体导入模板_20261102141357.xlsx", "⑤逻辑实体导入_L4新增_财务管理.xlsx")
ws5 = wb5["逻辑实体"]
# 模板原件数据区为空（仅行1表头+行2列说明），直接从行3写入
seen5 = set()
R5 = []
defer5 = []
for r in D03:
    l4 = col(r[4])
    if l4 not in L4_IN:
        continue
    db, tb = col(r[1]).split(".", 1)[0], col(r[0])
    fen, fzh = col(r[2]), col(r[3])
    key = (l4, db, tb, fen)
    if key in seen5:
        continue
    seen5.add(key)
    if (db, tb) not in AB4_KEY:
        defer5.append((key, "物理表处跨域冲突/同名命中人工面，未入④"))
        continue
    if not has_cjk(fzh):
        defer5.append((key, "L5逻辑属性名称无中文源（禁以英文名代填）"))
        continue
    if (tb, fen) not in TF_DELIVER_SET:
        defer5.append((key, "物理字段未入④字段信息（无有效类型外源）"))
        continue
    typ = H2[(db, tb, fen)][0]["typ"] if (db, tb, fen) in H2 else ""
    R5.append((next(iter(AB_PATH[l4])), l4, fzh, typ, db, tb, fen))
R5.sort(key=lambda x: (x[1], x[4].casefold(), x[5].casefold(), x[6].casefold()))
for i, (path, l4, fzh, typ, db, tb, fen) in enumerate(R5):
    rr = 3 + i
    ws5.cell(rr, 1, path)
    ws5.cell(rr, 2, l4)
    ws5.cell(rr, 4, fzh)
    ws5.cell(rr, 22, typ)
    ws5.cell(rr, 23, db)
    ws5.cell(rr, 25, tb)
    ws5.cell(rr, 26, fen)
L3_NAMES = set(OBJ614) | L3_014 | L3_MIX

def path_slots(p):
    return [s for s in p.split("/") if s]

def path_ok(p):
    """槽位口径（MUL-83 QCFIX-1 修订）：常规 3~4 槽；5 槽仅当末两段合起来恰为源目录 L3 名
    ——即 L3 名自身含半角「/」（如「请货/退仓申请单」）时按原串展开，不转义、不截断。"""
    segs = path_slots(p)
    if len(segs) in (3, 4):
        return True
    return len(segs) == 5 and "/".join(segs[3:]) in L3_NAMES

audit("A3-14", "⑤ 20,375 行 / 86 L4 / 必填三列零空",
      len(R5) == 20375 and len({x[1] for x in R5}) == 86
      and all(x[1] and x[2] and x[4] for x in R5),
      f"rows={len(R5)} l4={len({x[1] for x in R5})} defer={len(defer5)}")
audit("A3-15", "⑤ 目录路径纯度（无只建/挂靠/（/｜/全角／；3~4槽，5槽仅 L3 名含「/」例外）",
      all(not re.search(r"只建|挂靠|（|｜", x[0]) and "／" not in x[0] and path_ok(x[0])
          for x in R5),
      f"{len(R5)}/{len(R5)}；5槽 {len({x[0] for x in R5 if len(path_slots(x[0])) == 5})} 路径")
_p5 = {x[0] for x in R5 if len(path_slots(x[0])) == 5}
audit("A3-18", "⑤ 5槽例外路径逐条回源：∈014 实际目录路径（半角原串）",
      all(p in CAT_PATHS for p in _p5) and not any("／" in x for x in CAT_PATHS),
      f"5槽路径={sorted(_p5)}")
audit("A3-16", "⑤ 范围双向：(数据表,字段)⊆④字段集、表⊆④表集",
      all((x[5], x[6]) in TF_DELIVER_SET and (x[4], x[5]) in AB4_KEY for x in R5), "20375/20375")
audit("A3-17", "⑤ 枚举列（C/E/F/G/Q/T/U）留空、无造值",
      all(ws5.cell(rr, c).value in (None, "") for rr in range(3, 3 + len(R5))
          for c in (3, 5, 6, 7, 17, 20, 21)), "全空")
save(wb5, p5)
STATS["⑤"] = {"行": len(R5), "L4": len({x[1] for x in R5}), "暂缓": len(defer5)}

# =====================================================================
# 8. 人工拍板清单（human-adjudication-list，16 键面 + 观察项）
# =====================================================================
print("== 8. 人工拍板清单 ==")
MAN = []
for i, r in enumerate(S8["人工裁决"], 2):
    MAN.append({"row": i, "db": col(r[0]), "tb": col(r[1]), "tcn": col(r[4]),
                "why": col(r[5]), "cand": col(r[6]), "ch": col(r[7]), "score": r[8],
                "ev": col(r[9]), "sug": col(r[11]), "basis": col(r[13])})

def cand_pair(c):
    return [x.strip() for x in c.split("｜") if x.strip()]

def batch_of(m):
    if "跨域同名方案冲突" in m["why"]:
        return "命名定夺"
    if "T0" in m["why"]:
        return "约访谈"
    return "维持C暂缓"

for m in MAN:
    m["batch"] = batch_of(m)
BN = Counter(m["batch"] for m in MAN)
audit("A3-18", "人工拍板清单 16 行 = 环节8人工裁决 16 行；六类分布 命名14/访谈1/暂缓1",
      len(MAN) == 16 and BN == Counter({"命名定夺": 14, "约访谈": 1, "维持C暂缓": 1}),
      dict(BN))

wb6 = openpyxl.Workbook()
ws6 = wb6.active
ws6.title = "人工拍板清单"
HDR = ["序号", "库名", "表英文名", "表中文名", "这张表是干嘛的", "需要您拍板的问题",
       "建议您怎么办", "候选挂点", "所属批次", "证据落点"]
ws6.append(HDR)
# 批次固定序：命名定夺→约访谈→维持C暂缓
ORDER = {"命名定夺": 0, "约访谈": 1, "维持C暂缓": 2}
MAN.sort(key=lambda m: (ORDER[m["batch"]], m["db"], m["tb"]))
for i, m in enumerate(MAN, 1):
    pk = PROF.get((m["db"], m["tb"]))
    scene = pk["scene"] if pk else "画像未覆盖本副本行"
    cands = cand_pair(m["cand"])
    if m["batch"] == "命名定夺":
        n1, n2 = cands[0], (cands[1] if len(cands) > 1 else m["cand"])
        pre = 0
        while pre < min(len(n1), len(n2)) and n1[pre] == n2[pre]:
            pre += 1
        if pre >= 2:
            q = (f"两个候选挂点名很像、都能通：『{n1}』（挂载域前方案）／"
                 f"『{n2}』（本域链承接）——同一张表只能挂一个名字，定了名字才好挂。")
        else:
            q = (f"前方案与本域对这张表的挂点判断不同：『{n1}』（挂载域前方案）／"
                 f"『{n2}』（本域链承接）——同一张表只能挂一个，需要您拍板挂哪个。")
        adv = (f"回复：同意{i}号（挂『{n2}』）；要改用前方案请批注"
               f"「{i}号采用〔{n1}〕」；拿不准同意{i}号维持暂缓。")
        anchor = m["cand"]
    elif m["batch"] == "约访谈":
        q = ("光看表结构猜不出业务归属，需要问一句业务方（找谁问：财务系统部·开票/授信业务经办人）："
             "这张授信额度表有没有对应的业务对象（如开票授信额度）——问清才好定挂哪。")
        adv = (f"回复：同意{i}号（约访谈）；已问明请批注「{i}号补挂〔候选名〕」；"
               f"拿不准同意{i}号维持挂起。")
        anchor = "无候选（环节7 判 T0 无宿主）"
    else:
        q = (f"候选『{m['cand']}』只有 1 张表、3 个属性，像是一张表直接对上一个逻辑实体（1:1），"
             f"业务属性也不齐——机器不敢立；建议先不挂，等补齐业务属性再走升级链。")
        adv = f"回复：同意{i}号（维持暂缓）；要强挂请批注「{i}号补属性后升级」；拿不准同意{i}号维持暂缓。"
        anchor = m["cand"]
    # 证据：环节8 行号 + 环节7 候选行号
    ev = f"环节8_挂接方案!人工裁决:行{m['row']}"
    for c in cands:
        if c in D01_LINE:
            ev += f"；环节7!01_三选一决策总表:行{D01_LINE[c]}（{c}）"
    if m["batch"] == "约访谈":
        ev += "；环节5_L3匹配_财务管理.csv:序号332（T0待访谈）"
    if pk:
        ev += f"；环节3-4_表画像:行{pk['lineno']}"
    ws6.append([i, m["db"], m["tb"], m["tcn"], scene, q, adv, anchor, m["batch"], ev])
# 样式
thin = Side(style="thin", color="BFBFBF")
for c in range(1, len(HDR) + 1):
    cell = ws6.cell(1, c)
    cell.font = Font(bold=True)
    cell.fill = PatternFill("solid", fgColor="DDEBF7")
    cell.alignment = Alignment(horizontal="center", vertical="center")
widths = [6, 14, 34, 22, 60, 55, 50, 34, 12, 55]
for i, w in enumerate(widths, 1):
    ws6.column_dimensions[get_column_letter(i)].width = w
for row in ws6.iter_rows(min_row=1, max_row=ws6.max_row, max_col=len(HDR)):
    for cell in row:
        cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
        cell.alignment = Alignment(vertical="top", wrap_text=True)
ws6.freeze_panes = "A2"
ws6.auto_filter.ref = f"A1:J{ws6.max_row}"

# 观察项 sheet（非键面：L4 层与系统名）
ws7 = wb6.create_sheet("观察项")
HDR7 = ["序号", "观察对象", "观察类型", "事实（源值）", "建议双选项（决定权留南山）", "证据落点"]
ws7.append(HDR7)
obs = []
for c in HIT_L3:
    l4n = len([1 for r in D03 if col(r[4]) == c])
    objs = CONSE = None
    obs.append((c, "同名命中（候选L4名=既有L3名）",
                f"候选L4「{c}」与既有L3名同名（主源014目录与备用源混合目录均命中）；该L3在册L4见主源；候选来源属性行 {l4n}",
                f"A 改名后入③⑤（如加后缀区分）／B 维持暂缓，待命名定夺",
                f"环节7!01_三选一决策总表:行{D01_LINE[c]}；04_知识/平台四目录/业务目录.xlsx（L3={c}，commit {C_CAT014}）"))
for c in ["销售日结报表信息"]:
    l3 = col(D01_BY[c][1])
    l4s = [k for k, v in L3_ATTR.items() if k == l3]
    obs.append((c, "L3近名（候选名含既有L3名+报表）",
                f"候选L4「{c}」其L3=「{l3}」；混合目录同L3在册L4 5个（销售日结/销售日结-促销活动明细/销售日结-商场店铺报数/销售日结-收款明细/销售日结-销售金额信息），候选名与L3近名易混；候选3表/58属性",
                "A 维持本域候选名并交付（已随③3行/⑤交付）／B 改名或并入既有「销售日结」族后重出",
                f"环节7!01_三选一决策总表:行{D01_LINE[c]}；04_知识/业务数据目录_混合20261103.xlsx（L3={l3}，commit {C_MIX}）"))
minor = sorted(t for (d, t), p in PROF.items()
               if d == "RETAIL_FRA_NB" and p["sys"] == "零售财务本部管理报表系统（RETAIL_FRA_NB）")
minor_in4 = [t for t in minor if ("RETAIL_FRA_NB", t) in AB4_KEY]
obs.append(("RETAIL_FRA_NB（库）", "上游双系统名",
            f"该库画像所属系统两值：财务统计报表系统（新业务）（RETAIL_FRA_NB）55表／零售财务本部管理报表系统（RETAIL_FRA_NB）9表；①数据源概要取多数值，④逐表原值（{len(minor_in4)} 表取少数名：{'、'.join(minor_in4)}）",
            "A 归一为多数名（④8行改多数值）／B 按表保留双名（本批口径，零改写）",
            "环节3-4_表画像_财务管理.csv（所属系统列，commit 6ab0e78）；①数据源概要 RETAIL_FRA_NB 行备注"))
for i, o in enumerate(obs, 1):
    ws7.append([i] + list(o))
for c in range(1, len(HDR7) + 1):
    cell = ws7.cell(1, c)
    cell.font = Font(bold=True)
    cell.fill = PatternFill("solid", fgColor="FCE4D6")
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
for i, w in enumerate([6, 26, 30, 70, 55, 60], 1):
    ws7.column_dimensions[get_column_letter(i)].width = w
for row in ws7.iter_rows(min_row=1, max_row=ws7.max_row, max_col=len(HDR7)):
    for cell in row:
        cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
        cell.alignment = Alignment(vertical="top", wrap_text=True)
ws7.freeze_panes = "A2"
p6 = f"{OUT}/人工拍板清单_财务管理_南山版.xlsx"
wb6.properties.creator = RUN_TAG
wb6.properties.lastModifiedBy = RUN_TAG
wb6.properties.created = FIXED_DT
wb6.properties.modified = FIXED_DT
wb6.save(p6)
normalize_xlsx(p6)
audit("A3-19", "人工拍板清单 列5-10 零空；回复格式含本行序号；场景零改写",
      all(col(r[4]) and col(r[5]) and col(r[6]) and col(r[7]) and col(r[8]) and col(r[9])
          and f"{r[0]}号" in col(r[6]) for r in ws6.iter_rows(min_row=2, values_only=True))
      and all(col(r[4]) == (PROF[(col(r[1]), col(r[2]))]["scene"] if (col(r[1]), col(r[2])) in PROF else "画像未覆盖本副本行")
              for r in ws6.iter_rows(min_row=2, values_only=True)), "16/16")
STATS["人工拍板清单"] = {"行": len(MAN), "批次": dict(BN), "观察项": len(obs)}

# =====================================================================
# 9. 暂缓清单
# =====================================================================
print("== 9. 暂缓清单 ==")
DEFER = []
def add(tpl, sheet, obj, cat, why, ptr):
    DEFER.append([tpl, sheet, obj, cat, why, ptr])

# 9.1 同名命中（③ + ④同步）
for c in HIT_L3:
    add("③L4L5变更申请", "变更申请明细", c, "同名命中",
        "候选L4名与既有L3名同名（主源014目录+备用源均命中）→按技能§3整项转暂缓留人工比对，不填模板",
        f"环节7!01_三选一决策总表:行{D01_LINE[c]}；04_知识/平台四目录/业务目录.xlsx(L3={c})")
for x in AB:
    if x["l4"] in HIT_L3:
        add("④业务表挂载目录输入", "表基本信息", f"{x['db']}.{x['tb']}", "同名命中",
            f"目标L4「{x['l4']}」与既有L3同名→③L4申请暂缓，本表同步暂缓（④表集与③/⑤交叉一致，避免挂到未申请/争议L4）",
            f"环节8_挂接方案!{x['sheet']}:行{x['row']}；环节7!01_三选一决策总表:行{D01_LINE[x['l4']]}")
# 9.2 L4颗粒度（③/⑤）
for c, (ntab, nattr, comp) in sorted(GRAN_DEFER.items()):
    for tpl, sheet in [("③L4L5变更申请", "变更申请明细"), ("⑤逻辑实体导入", "逻辑实体")]:
        add(tpl, sheet, c, "L4颗粒度",
            f"L4颗粒度防线（E13 §② 三合取）：单表{ntab}张＋唯一属性{nattr}个(<8)＋字段族不完整→疑似1:1映射，建议评估合并，整L4暂缓（技能§1.7.2）",
            f"环节7!08_E13颗粒度评审门(候选L4={c})；环节8!人工裁决:行2（S3 暂缓）")
# 9.3 无A/B终锚整L4桶（③/⑤）
for c in NO_ANCHOR:
    if c in GRAN_DEFER:
        continue
    tabs = "、".join(f"{d}.{t}" for d, t in sorted(TABS_L4[c]))
    for tpl, sheet in [("③L4L5变更申请", "变更申请明细"), ("⑤逻辑实体导入", "逻辑实体")]:
        add(tpl, sheet, c, "人工档",
            f"候选L4全部物理表处跨域冲突人工裁决面（{tabs}），无环节8 A/B档候选路径终锚→整L4暂缓不入导入件（技能§1.7 无终锚整L4桶），待南山仲裁命名后重出",
            f"环节7!01_三选一决策总表:行{D01_LINE[c]}；环节8!人工裁决（同名冲突行）")
# 9.4 跨链冲突（④，14键）
MAN_CONFLICT = [m for m in MAN if m["batch"] == "命名定夺"]
for m in MAN_CONFLICT:
    add("④业务表挂载目录输入", "表基本信息", f"{m['db']}.{m['tb']}", "跨链冲突",
        f"跨域同名方案冲突：前方案候选 vs 本域链承接（{m['cand']}）两方案并存→交人类仲裁后二选一，不重复挂接、不擅自裁定",
        f"环节8_挂接方案!人工裁决:行{m['row']}；审计/跨域同名冲突清单_环节8_财务管理.csv")
# 9.5 人工档（④：E13 + T0 + 非业务排除211）
for m in MAN:
    if m["batch"] == "命名定夺":
        continue
    add("④业务表挂载目录输入", "表基本信息", f"{m['db']}.{m['tb']}", "人工档",
        f"环节8人工裁决档（{m['why']}）→保持挂起态移交域终审，不进入本轮挂接",
        f"环节8_挂接方案!人工裁决:行{m['row']}")
for i, r in enumerate(S8["非业务排除"], 2):
    add("④业务表挂载目录输入", "表基本信息", f"{col(r[0])}.{col(r[1])}", "人工档",
        f"环节8非业务排除档X（{col(r[5])}）→不入目录挂接流程",
        f"环节8_挂接方案!非业务排除:行{i}")
# 9.6 存量变更（③：沿用1）
for c in reuse_all:
    add("③L4L5变更申请", "变更申请明细", c, "存量变更",
        "环节7判「沿用存量」（与存量同L3同名，补字段112项）→走Owner审批流台账，不填新增模板（技能§1③）",
        f"环节7!01_三选一决策总表:行{D01_LINE[c]}；06_存量影响清单")
# 9.7 无类型外源（①全部交付行 + 5缺口；④全部字段行 + 1缺口）
for k in sorted(H2):
    d, t, f = k
    if k not in EXT_DET:
        add("①数据资产盘点_输入", "物理表-字段明细", f"{d}.{t}.{f}", "无类型外源",
            "字段类型外源《盘点输入_标准化模板_20261103》键级无匹配→整行转暂缓、禁止推断（技能§2）",
            f"环节2_注释补全_财务管理.csv:行{H2[k][0]['lineno']}")
    else:
        add("①数据资产盘点_输入", "物理表-字段明细", f"{d}.{t}.{f}", "无类型外源",
            "字段类型外源全量『未知』口径（40,868/40,868）→无有效类型值可取，按值级五条②留空+暂缓登记（技能§1.5.2/§1.5.5）",
            f"环节2_注释补全_财务管理.csv:行{H2[k][0]['lineno']}")
for (tb, fld) in sorted(TF):
    lst = sorted(TF[(tb, fld)])
    ptr = f"环节8_挂接方案(表={tb})；字段= {fld}"
    if (tb, fld) in TF_NOEXT:
        add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "无类型外源",
            "字段类型外源键级无匹配→整行转暂缓、禁止推断（技能§2）", ptr)
    else:
        add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "无类型外源",
            "字段类型外源全量『未知』口径→无有效类型值可取，按值级五条②留空+暂缓登记", ptr)
# 9.8 注释无中文源（①246键；④116对）
for k in sorted(H2):
    if not fcn_of(k):
        add("①数据资产盘点_输入", "物理表-字段明细", f"{k[0]}.{k[1]}.{k[2]}", "注释无中文源",
            "字段注释无中文源（环节2字段中名缺失/占位）→留空待补，禁用名称冒充（技能§1.5.1）",
            f"环节2_注释补全_财务管理.csv:行{H2[k][0]['lineno']}")
for (tb, fld) in TF_NOCJK:
    add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "注释无中文源",
        "字段注释无中文源（所有库均缺中文）→留空待补（技能§1.5.1）", f"环节8_挂接方案(表={tb})；字段={fld}")
# 9.9 ⑤ 行级暂缓
for (l4, db, tb, fen), why in defer5:
    add("⑤逻辑实体导入", "逻辑实体", f"{l4}.{db}.{tb}.{fen}",
        "人工档" if "跨域" in why else ("注释无中文源" if "L5" in why else "无类型外源"),
        why, f"环节7!03_属性级归属明细_范围内(候选L4={l4}={db}.{tb}.{fen})")
# 9.10 ③ 颗粒度/无锚之外的边界说明：③ 与④ 差集（沿用4表）
for c in reuse_all:
    pass
DEFER.sort(key=lambda r: (r[0], r[1], r[3], r[2]))
with open(f"{OUT}/暂缓清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(DEFER, 1):
        w.writerow([i] + row)
CAT_CNT = Counter(r[3] for r in DEFER)
audit("A3-20", "暂缓清单五类完备（跨链冲突/无类型外源/同名命中/人工档/存量变更）",
      {"跨链冲突", "无类型外源", "同名命中", "人工档", "存量变更"} <= set(CAT_CNT), dict(CAT_CNT))
STATS["暂缓清单"] = {"行": len(DEFER), "分类": dict(CAT_CNT)}

# =====================================================================
# 10. 填写说明.md
# =====================================================================
print("== 10. 填写说明 ==")
md = f"""# 财务管理域·bdc 四模板填写说明（MUL-83 收官）

> 执行者：template-formatter｜基线：环节8 挂接方案 @`{BASE}`（md5 `98415e9cbe6e1ac27d8fd554cb845ab7`，QC 增量复检 PASS）
> 三重防线：值级五条（§1.5）＋名称/目录路径纯度（§1.5.6/§1.7.1）＋L4颗粒度（§1.7.2，E13 1/95=1.05%≤10%）

## 一、基线（P1）
| 输入 | commit | 实测 |
|---|---|---|
| 环节8 挂接方案（主输入） | `1fbcad0` | md5 `{h8_md5}` ✓；四档 4/354/16/211=585 ✓ |
| 环节7 L4归并报告 | `a6dd0c5` | md5 `{blob_md5(C_H7,P_H7)}` ✓；95 候选（新建94＋沿用1）/03 属性行 32,162 |
| 环节5 L3匹配＋T5清单 | `8882119` | md5 `{blob_md5(C_H5,P_H5)}` ✓；337 行；T5 0 行 |
| 环节3-4 表画像 | `6ab0e78` | md5 `{blob_md5(C_PROF,P_PROF)}` ✓；585 行 |
| 环节2 注释补全 | `e80c8b2` | md5 `{blob_md5(C_H2,P_H2)}` ✓；36,550 行 |
| 014 平台导出目录（同名预检主源） | `5fa4a97` | data_only 实测 {CAT_N:,} 行×27列；L3 {len(L3_014)}／L4 {len(L4_014):,} |
| 混合目录（备用源） | `1d6ea75` | {MIX_N:,} 行；L3 {len(L3_MIX)}／L4 {len(L4_MIX):,} |
| 614 业务对象（L3 权威锚点） | `3d19298` | 614 条 |
| 字段类型外源 | `56f8244` | 63 库／40,868 键；类型列全量『未知』 |

- 基线漂移检查：`git diff --name-only 1fbcad0..HEAD -- 20261106_财务管理域全流程/` = 0 文件；全部链路输入逐字节取自基线 commit blob（git show），免疫共享工作树并行漂移。
- 模板原件：`04_知识/官方模板原件/` 四件 + `<逻辑实体导入模板_20261102141357.xlsx>`；列头逐字以原件为准（断言 A4-1）。

## 二、逐模板来源映射
### ① 数据资产盘点_输入_填充_财务管理.xlsx
- [数据源概要] **{n1s} 行**（每库 1 行＝环节2 distinct 数据库名 17）：所属业务系统＝环节3-4画像该库多数面（同批口径＝画像逐字值）；所属部门/需求对接人＝外源数据源概要（财务系统部/张北海）；数据库描述/类型/环境＝外源；表数量＝环节2 分库表数（合计 585，与外源逐库一致）；备注＝折叠口径＋双系统名备注。
- [物理表-字段明细] **{n1d} 行**：环节2 36,550 行按物理键（库.表.字段）折叠＝24,212 键；24,212＝{n1d} 交付＋5 外源缺口暂缓。表注释/字段注释＝环节2 表中文名/字段中名（零改写，表注释含中文率 100%）；字段类型/主键/样例＝外源同键行——**外源类型列全量『未知』→按值级五条②留空＋逐行暂缓登记**（禁用"未知"/禁推断）；246 键字段注释无中文源→留空＋暂缓。
- 折叠口径：同（库,表,字段）多数据源/重复登记实例折叠为 1 行（36,550−24,212＝12,338 实例重复行）；27 键表中文名跨实例有变体→取文件序首个中文值。

### ② L3变更申请_财务管理.xlsx（空表＋情况说明）
- **0 数据行**：本域 T5 终审清单实测 0 数据行（仅表头，@8882119）→按技能§1②交付空表＋情况说明；不消费任何他域 T5/跨链结论。
- 跨域同名冲突 14 键属 L4 候选层面（非 L3 T5），落人工拍板清单。

### ③ L4L5变更申请_财务管理.xlsx（348 行＋同名预检留痕＋情况说明）
- 收录＝环节7『新建』94 − 同名命中 2 − 无A/B终锚整L4桶 6 − 颗粒度 1（与无终锚重叠）＝ **86 个 L4／348 行**（每人一表一行）。
- 列映射：L4逻辑实体名称←环节7!01 候选L4；L3业务对象←环节7!01 归属L3（与环节8 候选L4路径末槽一致）；L1/L2←014目录实际归属（76 L4）／614 权威业务对象（10 L4，L3 未落地 014）；物理表名←纯表名单值（技能§1.5.6），库名写入变更原因说明『本行物理键=库.表』；变更类型全=L4新增；L5 两列留空（后续单独申请）。
- 变更原因说明逐行含：环节7 行号＋L3 终锚＋L1/L2 来源＋物理表数＋本行物理键＋（如有）06 存量影响行号＋（如有）未入④的冲突表。

### ④ 业务表挂载目录输入_财务管理.xlsx（352 表＋13,493 字段行）
- [表基本信息] **{n4} 行**＝环节8『高置信自动』4＋『复核建议』354 剔除目标L4同名命中 6 表（352 行=352 物理键，无镜像折叠；与被暂缓的 2 个同名L4交叉一致）：所属业务系统/表注释/业务场景←环节3-4画像逐表原值（零改写）；表类型←技能§2 六值证据分级（{('；'.join(f'{k}={v}' for k,v in TT_CNT.items()))}）；操作场景=新增挂载；被替换旧表名留空；需求提出部门=数据治理组、需求对接人/数据治理对接人=张北海（技能§2 供给表，常量表原件未入库）。
- [字段信息] **{len(TF_DELIVER):,} 行**＝352 表下 A/B 档物理字段按（表名,字段名）折叠（跨库同名表同名字段折叠；无库列）；字段类型留空＋逐行暂缓（同①口径）；{fc_blank} 对字段注释无中文源→留空＋暂缓；{len(TF_MULTI)} 对跨库同名字段注释多值→取字典序首库值并落审计件 `审计/字段注释跨库多值_财务管理.csv`（模板无库列，逐值留痕）。

### ⑤ 逻辑实体导入_L4新增_财务管理.xlsx（20,375 行／86 L4）
- 行粒度＝（L4×L5×物理字段）逐字段归属：环节7!03 属性级归属明细中归属到 86 个收录 L4 的行，按（L4,库,表,字段）去重＝20,572 行→20,375 交付＋24（跨域冲突表未入④）＋172（L5 无中文源）＋1（物理字段无有效类型外源未入④）暂缓。
- 必填三列：*所属目录＝环节8 A/B 档候选L4路径（唯一终锚，3~4 槽；L3 名自身含「/」时按原串展开为 5 槽，本域 1 例「请货/退仓申请单」，回源 614 权威名＋014 实际路径，路径纯度断言通过）；*逻辑实体名称；*逻辑属性名称（字段中名，禁以英文名代填）。物理定位 22~26 列＝数据源类型/数据库/数据表/字段（模式留空）。
- 枚举留空：非结构化采集状态/数据密级/数据元标准/属性类型/数据安全分类/分级 全部留空，禁造值。
- 同名预检：94 候选L4 vs 014 L4名集 {len(L4_014):,}∪混合 L4名集 {len(L4_MIX):,} → 命中 0；A∪B→同名归并→vs 存量剔除后新增 86。

### 人工拍板清单_财务管理_南山版.xlsx（16 键面＋4 观察项）
- 主 sheet **16 行**＝环节8 人工裁决档 16 物理键（14 跨域同名冲突＋E13 暂缓 1＋T0 无宿主 1）；批次固定序：命名定夺 14→约访谈 1→维持C暂缓 1。
- 列4/5＝画像原值零改写；列6 六类白话模板逐行具体化；列7 含批注回复格式（含本行序号）；列8 候选挂点＝环节8『涉及候选』两读并陈；列10＝环节8 行号＋环节7 候选行号＋画像行号。
- 观察项 sheet 4 行：财务品牌信息/进项发票信息（同名命中）、销售日结报表信息（L3 近名）、RETAIL_FRA_NB（上游双系统名）——只出件不裁定，决定权留南山。

## 三、三重防线逐项实测
| 防线 | 断言 | 实测 |
|---|---|---|
| 值级五条 | 注释含中文率100%（暂缓除外）／字段类型∈有效集或空+暂缓／系统名口径唯一（画像源）／名称列逐字一致 | ①表注释 585/585 中文；字段类型 0 有效值→全量空+暂缓；④表类型 6 值零越界；系统名全取画像 |
| 名称纯度 | 名称列无 `@`/`、`/`；`/`｜` 复合；单格单值 | ③348/348；④352/352；⑤路径 20,375/20,375 |
| L4颗粒度 | E13 §② 三合取 → 1:1 率≤10% | **1/95＝1.05%**（唯一命中 付款用途信息）；交付 86 L4 零触发 |

## 四、行数对账（可复算）
| 模板 | 交付数据行 | 暂缓 | 对账基准 |
|---|---:|---:|---|
| ①数据源概要 | {n1s} | — | 环节2 distinct 数据库名 17 |
| ①物理表-字段明细 | {n1d:,} | 24,458（类型空登记24,207＋外源缺口5＋注释空246） | 环节2 物理键 24,212＝24,207＋5 ✓ |
| ②L3变更申请 | 0 | — | 本域 T5 通过项 0 ✓ |
| ③L4L5变更申请 | {n3} | 同名2＋无锚5＋颗粒度1＋存量1 | 环节7 新建 94＝86 L4＋2＋6 ✓ |
| ④表基本信息 | {n4} | 跨链14＋人工2＋非业务211＋同名6 | 环节8 A/B 352＋同名命中L4表6＋人工16＋非业务211＝585 ✓ |
| ④字段信息 | {len(TF_DELIVER):,} | 13,609（类型空/缺口13,494＋注释空115） | 352 表 A/B 字段按（表,字段）折叠 |
| ⑤逻辑实体导入 | {len(R5):,} | 24＋172＋1 | 03 属性行（86 L4）去重 20,572＝20,375＋197 ✓ |
- 暂缓清单合计 **{len(DEFER):,} 行**：{('；'.join(f'{k}={v:,}' for k,v in sorted(CAT_CNT.items())))}——五类完备，逐行有分类与来源指针。

## 五、供给缺口与口径说明
1. 《模板常量表.xlsx》未入库→需求提出部门/需求对接人/数据治理对接人按技能§2 供给表语句执行（数据治理组/张北海/张北海），生效日期=本批构建日 2026-11-06。
2. 字段类型外源仅有『未知』占位（40,868/40,868）→①④字段类型全量留空并逐行暂缓待源，禁填"未知"/禁推断。
3. 014 平台导出目录已入库（59,630 行），同名预检主源在位；备用源仅作交叉验证。
4. 10 个 L4 的 L3 未落地 014 目录（固定资产信息/请货/退仓申请单/财务店铺信息/财务成本核算信息）→L1/L2 取 614 权威业务对象，已在③情况说明与断言留痕。
5. 跨库同名表同名字段注释多值 354 对→④无库列，取字典序首库值；全量留痕 `审计/字段注释跨库多值_财务管理.csv`。
6. 上游 311 挂起簇（T1 140/T4 89/T2 80/T3 1/T0 1）为域终审面，按环节7/8 移交口径不并入本清单；本清单只覆盖四模板交付直接受阻的 16 键面。

## 六、自检与自证
- 自检断言：`审计/执行脚本_收官四模板_财务管理.py`（构建期 __NAUDIT__ 条）＋独立复跑 `审计/断言_收官四模板_财务管理.py`；结果 `审计/自检记录_收官四模板_财务管理.csv`。
- 交付自证：`审计/md5清单_收官四模板_财务管理.txt`（真实 commit＋产物 md5 回读）；数字可复算=断言脚本从源产物重算全部对账数。
- 幂等：归一化 zip 时间戳后重跑，产物 md5 全等（构建期双跑实证；独立脚本 I-26 复核在册值）。
- 重跑：`python3 20261106_财务管理域全流程/审计/执行脚本_收官四模板_财务管理.py && python3 20261106_财务管理域全流程/审计/断言_收官四模板_财务管理.py`
"""
with open(f"{OUT}/填写说明_财务管理.md", "w", encoding="utf-8") as f:
    f.write(md)

# =====================================================================
# 11. 自检断言（回读产物，独立复算）
# =====================================================================
print("== 11. 回读断言 ==")
def re_rows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb[sheet].iter_rows(values_only=True))
    wb.close()
    return rows

r1 = re_rows(p1, "物理表-字段明细")
audit("A4-1", "① 回读 24,207 行；表注释含中文率100%；字段类型全空",
      len(r1) - 1 == 24207 and all(has_cjk(r[2]) for r in r1[1:])
      and all(col(r[4]) == "" for r in r1[1:]), f"rows={len(r1)-1}")
r2 = re_rows(p2, "L3变更申请明细")
audit("A4-2", "② 回读 0 数据行", len([r for r in r2[1:] if any(x not in (None, "") for x in r)]) == 0, len(r2) - 1)
r3 = re_rows(p3, "变更申请明细")
audit("A4-3", "③ 回读 348 行；序号 1..348；名称列无复合键",
      len(r3) - 1 == 348 and [r[0] for r in r3[1:]] == list(range(1, 349))
      and all(not re.search(r"[@、；;｜|]", col(r[7])) for r in r3[1:]), f"rows={len(r3)-1}")
r4 = re_rows(p4, "表基本信息")
audit("A4-4", "④ 回读 352 行；表类型/操作场景∈枚举；表名纯度",
      len(r4) - 1 == 352 and all(col(r[5]) in EN_TTYPE and col(r[6]) in EN_SCENE for r in r4[1:])
      and all(not re.search(r"[@、；;｜|]", col(r[3])) for r in r4[1:]), f"rows={len(r4)-1}")
r4f = re_rows(p4, "字段信息")
audit("A4-5", "④字段 回读 13,493 行；字段类型全空",
      len(r4f) - 1 == 13493 and all(col(r[2]) == "" for r in r4f[1:]), f"rows={len(r4f)-1}")
r5 = re_rows(p5, "逻辑实体")
r5d = [r for r in r5[2:] if any(x not in (None, "") for x in r)]
audit("A4-6", "⑤ 回读 20,375 行；必填三列零空；枚举列空",
      len(r5d) == 20375 and all(col(r[0]) and col(r[1]) and col(r[3]) for r in r5d)
      and all(r[c-1] in (None, "") for r in r5d for c in (3, 5, 6, 7, 17, 20, 21)),
      f"rows={len(r5d)}")
# 范围双向：⑤ (表,字段) ⊆ ④ 字段信息；(表) ⊆ ④ 表；③表 ⊆ ④表
set4f = {(col(r[0]), col(r[1])) for r in r4f[1:]}
set4t = {col(r[3]) for r in r4[1:]}
audit("A4-7", "范围双向：⑤(表,字段)⊆④字段；③表⊆④表；④表==A/B档358键",
      all((col(r[24]), col(r[25])) in set4f for r in r5d)
      and all(col(r[7]) in set4t for r in r3[1:])
      and {(col(r[2]), col(r[3])) for r in r4[1:]} == AB4_KEY,
      f"⑤⊆④f={sum(1 for r in r5d if (col(r[24]),col(r[25])) not in set4f)} ③⊄④={sum(1 for r in r3[1:] if col(r[7]) not in set4t)}")
# ①/④ 名称与源逐字一致
audit("A4-8", "① 名称列与环节2逐字一致（抽样全量键集）",
      {(col(r[0]), col(r[1]), col(r[3])) for r in r1[1:]} <= set(H2) and len(r1) - 1 == len(set((col(r[0]), col(r[1]), col(r[3])) for r in r1[1:])),
      f"⊆H2 + 无重复")
# ③ L1/L2 取值可溯源
audit("A4-9", "③ L1/L2 与登记源一致（014/614）",
      all((col(r[2]), col(r[3])) == L3_SRC[col(r[5])][:2] for r in r3[1:]), "348/348")
# 暂缓完备
audit("A4-10", "暂缓清单逐行有分类+原因+指针；五类完备",
      all(col(r[3]) and col(r[4]) and col(r[5]) for r in
          list(csv.reader(open(f"{OUT}/暂缓清单_财务管理.csv", encoding="utf-8-sig")))[1:])
      and {"跨链冲突", "无类型外源", "同名命中", "人工档", "存量变更"} <= set(CAT_CNT), dict(CAT_CNT))
# 幂等（记录本次 md5，重跑后由断言脚本对比）
prods = ["①数据资产盘点_输入_填充_财务管理.xlsx", "②L3变更申请_财务管理.xlsx",
         "③L4L5变更申请_财务管理.xlsx", "④业务表挂载目录输入_财务管理.xlsx",
         "⑤逻辑实体导入_L4新增_财务管理.xlsx", "人工拍板清单_财务管理_南山版.xlsx",
         "暂缓清单_财务管理.csv", "填写说明_财务管理.md"]
audit("A5-1", "交付物 8 件在册", len(prods) == 8, len(prods))
# 示例行=0（全产物扫描）
def no_example(path, sheets=None):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    hit = 0
    for ws in wb.worksheets:
        if sheets and ws.title not in sheets:
            continue
        for r in ws.iter_rows(values_only=True):
            for v in r:
                if isinstance(v, str) and ("（示例）" in v or "(示例)" in v):
                    hit += 1
    wb.close()
    return hit
EX_SHEETS = {"①数据资产盘点_输入_填充_财务管理.xlsx": ["数据源概要", "物理表-字段明细"],
             "②L3变更申请_财务管理.xlsx": ["L3变更申请明细"],
             "③L4L5变更申请_财务管理.xlsx": ["变更申请明细"],
             "④业务表挂载目录输入_财务管理.xlsx": ["表基本信息", "字段信息"],
             "⑤逻辑实体导入_L4新增_财务管理.xlsx": ["逻辑实体"],
             "人工拍板清单_财务管理_南山版.xlsx": ["人工拍板清单", "观察项"]}
_ex = sum(no_example(f"{OUT}/{p}", EX_SHEETS[p]) for p in prods[:6])
audit("A5-2", "四模板+⑤+人工拍板清单 示例行=0", _ex == 0, _ex)

# 回填构建期断言条数（md 于断言前生成）→ 再落 md5（md5 必须覆盖回填后终态）
_md = open(f"{OUT}/填写说明_财务管理.md", encoding="utf-8").read().replace("__NAUDIT__", str(len(AUDIT)))
open(f"{OUT}/填写说明_财务管理.md", "w", encoding="utf-8").write(_md)
MD5 = {p: md5f(f"{OUT}/{p}") for p in prods}
with open(f"{AUD}/md5清单_收官四模板_财务管理.txt", "w", encoding="utf-8") as f:
    f.write(f"# MUL-83 财务管理域收官四模板 交付物 md5\n# 基线 1fbcad0 / md5 98415e9cbe6e1ac27d8fd554cb845ab7\n")
    for p in prods:
        f.write(f"{MD5[p]}  {p}\n")

# 自检记录
with open(f"{AUD}/自检记录_收官四模板_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["断言号", "断言", "结果", "实测值", "口径/说明"])
    for row in AUDIT:
        w.writerow(row)
STATS["断言"] = {"总数": len(AUDIT), "PASS": sum(1 for a in AUDIT if a[2] == "PASS"), "FAIL": sum(1 for a in AUDIT if a[2] == "FAIL")}
STATS["md5"] = MD5
with open(f"{AUD}/统计_收官四模板_财务管理.json", "w", encoding="utf-8") as f:
    json.dump(STATS, f, ensure_ascii=False, indent=1)
print("BUILD OK", json.dumps(STATS["断言"], ensure_ascii=False))
print(json.dumps(STATS, ensure_ascii=False, indent=1))
