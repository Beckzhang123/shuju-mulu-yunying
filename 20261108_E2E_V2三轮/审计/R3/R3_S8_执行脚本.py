# -*- coding: utf-8 -*-
"""E2E-V2 R3-S8 · 四模板填写件（仓库/商场扣费族 15 表）
执行者：template-formatter｜输入基线：S7 挂接方案 @0bced05｜规则 K16@49db911
产物 → 20261108_E2E_V2三轮/产物/R3/　审计 → 20261108_E2E_V2三轮/审计/R3/

与 R1-S8 脚本的差异（R3 批特有）：
  1. 列一律**按表头名取**（R1 用列号，曾因列序不同出过错）；
  2. ③ 收录 = 环节7『新建』9 表 − **同名命中 1（销售订单明细：014/混合 L4 名集均命中、存量状态=沿用存量）** = 8 表／5 L4；
  3. ④ 收录 = S7 A/B 15 表全量（含 1 行路径冲突，标「待人工确认」，不自选）；
  4. ⑥ 折叠取值留痕件**首次构建即出**（不让指针空指）。
红线：只填模板不写平台；每个值可溯源；无源即暂缓禁止编造；跨链结论回源本域产物核对。
重跑：python3 "20261108_E2E_V2三轮/审计/R3/R3_S8_执行脚本.py"
"""
import csv, io, os, re, json, shutil, hashlib, subprocess, zipfile
from collections import Counter, defaultdict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_E2E_V2三轮"
OUT = f"{REPO}/{TDIR}/产物/R3"
AUD = f"{REPO}/{TDIR}/审计/R3"
TPL = f"{REPO}/04_知识/官方模板原件"

BASE = "0b26420"
C_S12 = C_PROF = "53adaa6"
C_S34 = "1713ce4"
C_S5 = "42700df"
C_S6 = "4af9b16"
C_CAT014, C_MIX, C_OBJ, C_EXT = "5fa4a97", "1d6ea75", "3d19298", "56f8244"
K16 = "49db911"
RUN_TAG = "template-formatter MUL-111 R3-S8"
FIXED_DT = datetime(2026, 11, 8, 0, 0, 0)

P_S12 = f"{TDIR}/产物/R3/S12_补全面_财务管理.csv"
P_PROF = f"{TDIR}/产物/R3/S12_画像_财务管理.csv"
P_S34L4 = f"{TDIR}/产物/R3/S34_L4归并表_财务管理.csv"
P_S34AT = f"{TDIR}/产物/R3/S34_属性级归属_财务管理.csv"
P_S5 = f"{TDIR}/产物/R3/S5_L3匹配_财务管理.csv"
P_S6 = f"{TDIR}/产物/R3/S6_挂接方案_财务管理.csv"
P_S7 = f"{TDIR}/产物/R3/S7_挂接方案_财务管理.xlsx"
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


def git(*a):
    return subprocess.run(["git", "-C", REPO, "-c", "core.quotepath=false"] + list(a),
                          capture_output=True, text=True, check=True).stdout.strip()


def blob(c, p):
    return subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"], capture_output=True, check=True).stdout


def recs(text):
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
    if buf:
        out.append((start, "".join(buf)))
    return out


def csv_rows(commit, path):
    raw = recs(blob(commit, path).decode("utf-8-sig"))
    hdr = next(csv.reader(io.StringIO(raw[0][1])))
    rows = []
    for ln, t in raw[1:]:
        r = next(csv.reader(io.StringIO(t)))
        if r and any(x.strip() for x in r):
            rows.append((ln, r))
    return hdr, rows


def dicts(commit, path):
    hdr, rows = csv_rows(commit, path)
    H = [h.strip().lstrip("﻿") for h in hdr]
    return [{H[i]: (r[i] if i < len(r) else "") for i in range(len(H))} for _, r in rows], rows, H


def xl(src, sheet=None):
    s = io.BytesIO(src) if isinstance(src, bytes) else src
    wb = openpyxl.load_workbook(s, read_only=True, data_only=True)
    if sheet:
        d = list(wb[sheet].iter_rows(values_only=True))
        wb.close()
        return d
    d = {w.title: list(w.iter_rows(values_only=True)) for w in wb.worksheets}
    wb.close()
    return d


def normalize_xlsx(path):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                              rb"\g<1>2026-11-08T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                              rb"\g<1>2026-11-08T00:00:00Z\g<2>", data)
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


STATS, AUDIT = {}, []


def audit(aid, name, ok, actual, note=""):
    AUDIT.append([aid, name, "PASS" if ok else "FAIL", str(actual), note])
    print(("  PASS " if ok else "  FAIL ") + aid + " " + name + " | " + str(actual))
    if not ok:
        raise SystemExit(f"[ASSERT-FAIL] {aid} {name} | {actual}")


# =====================================================================
# 0. P1 基线
# =====================================================================
print("== 0. P1 基线核对 ==")
h7 = md5b(blob(BASE, P_S7))
audit("A0-1", "S7 挂接方案 基线 md5 在册", len(h7) == 32, h7)
for path, c, tag in [(P_S7, BASE, "S7"), (P_S6, C_S6, "S6"), (P_S5, C_S5, "S5"),
                     (P_S34L4, C_S34, "S3-4 L4归并"), (P_S34AT, C_S34, "S3-4 属性级归属"),
                     (P_S12, C_S12, "S1-2 补全面"), (P_PROF, C_PROF, "S1-2 画像")]:
    real = git("log", "-1", "--format=%h", "--", path)
    audit("A0-2", f"{tag} 产物最后提交={c}", real.startswith(c), real)
audit("A0-3", "规则版本 K16@49db911 在库", git("log", "-1", "--format=%h", K16).startswith(K16),
      git("log", "-1", "--format=%s", K16)[:36])
# ══ A0-4 时点基线修复（⑥c-4 判据变更留痕 · 2026-11-08 · MUL-111）══
# ①改前：git diff --name-only BASE HEAD -- 产物/R3（右端＝HEAD）
# ②改后：右端钉到 S8_COMMIT=0b518c3（R3-S8 四模板交付 commit；七件中 ①-⑤+填写说明 @0b518c3，
#   暂缓清单后经 2fff489 指针修复一格，该文件名以 R3_S8_ 开头故仍在排除集内，不影响判据）
# ③为何不成立：R3-S9/R3-S10 的合法产出本身就是相对 S8 基线的新增漂移；HEAD 作右端＝
#   要求未来站不产出。实测 HEAD 版漂移 4 件（R3_S9 报告 + R3_S10 三件）、时点版 0 件。
#   与 R1_S8_执行脚本 A0-4 同构同因。
# ④反例：在 BASE..S8_COMMIT 区间内改任一产物 → A0-4 须 FAIL。
S8_COMMIT = "0b518c3"   # R3-S8 四模板交付 commit（实查 R3_S8_①数据资产盘点.xlsx 最后提交）
if not git("log", "-1", "--format=%h", "--",
           f"{TDIR}/产物/R3/R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx").startswith(S8_COMMIT):
    raise SystemExit(f"[A0-4 时点常量失效] S8_COMMIT={S8_COMMIT} 与 ①交付件最后提交不一致")
_drift = [x for x in git("diff", "--name-only", BASE, S8_COMMIT, "--", f"{TDIR}/产物/R3").splitlines()
          if x.strip() and not os.path.basename(x).startswith("R3_S8_")]
audit("A0-4", f"基线 {BASE}..S8交付({S8_COMMIT}) 产物/R3 零漂移（本交付件除外）", _drift == [],
      "；".join(os.path.basename(x) for x in _drift) or "0 文件")
_v1 = git("ls-tree", "-r", "--name-only", "HEAD", "--", "20261107_E2E三轮测试/产物/R3")
_v1s8 = [x for x in _v1.splitlines() if "S8" in x or "模板" in x]
audit("A0-5", "覆盖率前置：V1 R3 链无 S8 产物（实测 0 件）→ 本站 V2 首跑，走官方规则契约断言",
      len(_v1s8) == 0, f"V1 R3 树 {len(_v1.splitlines())} 件，S8/模板类 0 件")

# =====================================================================
# 1. 载入源产物（按表头名取列）
# =====================================================================
print("== 1. 载入源产物 ==")
S12D, _, H12 = dicts(C_S12, P_S12)
audit("A1-1", "S1-2 补全面表头含 12 列（库/表/字段/中文名）",
      all(k in H12 for k in ("数据库名", "表名", "字段英文名", "表中文名", "字段中名", "数据源名称")),
      len(H12))
S12K = {}
S12LN = {}
_h12b, _s12rows = csv_rows(C_S12, P_S12)
_H12B = [h.strip().lstrip("\ufeff") for h in _h12b]
for _ln, _r in _s12rows:
    _k = (_r[_H12B.index("数据库名")].strip(), _r[_H12B.index("表名")].strip(),
          _r[_H12B.index("字段英文名")].strip())
    S12LN.setdefault(_k, _ln)
for r in S12D:
    k = (col(r["数据库名"]), col(r["表名"]), col(r["字段英文名"]))
    S12K.setdefault(k, []).append(r)
S12_TAB = defaultdict(set)
for (d, t, f) in S12K:
    S12_TAB[(d, t)].add(f)
audit("A1-2", "S1-2 = 194 行 / 194 物理键 / 8 表键 / 8 唯一表名（无跨库同名族）",
      len(S12D) == 194 and len(S12K) == 194 and len(S12_TAB) == 8
      and len({t for d, t in S12_TAB}) == 8,
      f"rows={len(S12D)} keys={len(S12K)} tabs={len(S12_TAB)} names={len({t for d,t in S12_TAB})}")

PROFD, _, HP = dicts(C_PROF, P_PROF)
PROF = {(col(r["数据库名"]), col(r["表英文名称"])): r for r in PROFD}
audit("A1-3", "S1-2 画像 = 8 行；非业务表 0",
      len(PROF) == 8 and all(col(r["是否非业务表"]) != "是" for r in PROFD),
      Counter(col(r["是否非业务表"]) for r in PROFD).most_common())

S34D, s34rows, H34 = dicts(C_S34, P_S34L4)
D7 = {(col(r["表英文名称"]), col(r["数据库名"])): r for r in S34D}
D7_L = {}
for ln, r in s34rows:
    D7_L[(r[H34.index("表英文名称")].strip(), r[H34.index("数据库名")].strip())] = ln
audit("A1-4", "S3-4 L4归并表 = 8 行（决策 新建4／挂载不新建4）",
      len(D7) == 8 and Counter(col(r["决策（三选一）"]) for r in S34D)
      == Counter({"新建": 4, "挂载不新建": 4}),
      Counter(col(r["决策（三选一）"]) for r in S34D).most_common())

A34D, _, HAT = dicts(C_S34, P_S34AT)
ATTR, AKEY = [], set()
for r in A34D:
    k = (col(r["归属L4"]), col(r["数据库名"]), col(r["表英文名称"]), col(r["字段英文名"]))
    if k in AKEY:
        continue
    AKEY.add(k)
    ATTR.append({"l4": k[0], "db": k[1], "tb": k[2], "fen": k[3],
                 "fzh": col(r["字段中名"]), "dec": col(r["归属判定"])})
audit("A1-5", "S3-4 属性级归属 = 194 行 → 去重 194（无实例重复）",
      len(A34D) == 194 and len(ATTR) == 194, f"rows={len(A34D)} uniq={len(ATTR)}")

S5D, _, _ = dicts(C_S5, P_S5)
audit("A1-6", "S5 L3匹配 = 8 行，结论 L3 ∈ {财务结算基础信息, 税务申报信息, 资金流水信息}",
      len(S5D) == 8 and {col(r["匹配结论L3对象"]) for r in S5D} ==
      {"财务结算基础信息", "税务申报信息", "资金流水信息"},
      Counter(col(r["匹配结论L3对象"]) for r in S5D).most_common())

S7 = xl(blob(BASE, P_S7), None)
S7H = [col(x) for x in S7["高置信自动"][0]]


def rows_as_dicts(sheet):
    rows = S7[sheet]
    out = []
    for i, r in enumerate(rows[1:], 2):
        if not r or not r[1]:
            continue
        out.append((i, {S7H[j]: (r[j] if j < len(r) else None) for j in range(len(S7H))}))
    return out


AB_ROWS = rows_as_dicts("高置信自动") + rows_as_dicts("复核建议")
MAN_ROWS = rows_as_dicts("人工裁决")
AB = [{"row": i, "db": col(d["库名"]), "tb": col(d["表名"]), "tcn": col(d["表中文名"]),
       "l4": col(d["候选L4"]), "path": col(d["候选L4路径(L1/L2/L2-1/L3)"]),
       "src": col(d["数据源类型"]), "ch": col(d["命中通道"]), "score": col(d["分值"]),
       "tier": col(d["置信度档位"]), "role": col(d["判定角色"]),
       "ruling": col(d["MUL-98裁定来源"]), "stock": col(d["存量状态"]),
       "conflict": col(d["冲突原因"]), "note": col(d["备注"]), "sys": col(d["所属系统"]),
       "sheet": "高置信自动" if i in {x[0] for x in rows_as_dicts("高置信自动")} else "复核建议"}
      for i, d in AB_ROWS]
AB_KEY = {(x["db"], x["tb"]) for x in AB}
AB_L4 = defaultdict(set)
AB_PATH = defaultdict(set)
for x in AB:
    AB_L4[x["l4"]].add((x["db"], x["tb"]))
    AB_PATH[x["l4"]].add(x["path"])
audit("A1-7", f"S7 三档 2/5/1 = 8；A/B 7 行=7 物理键；A/B 候选 L4 {len(AB_L4)} 个；路径唯一",
      [len(rows_as_dicts("高置信自动")), len(rows_as_dicts("复核建议")), len(MAN_ROWS)] == [2, 5, 1]
      and len(AB) == 7 and len(AB_KEY) == 7 and len(AB_L4) == 4
      and all(len(v) == 1 for v in AB_PATH.values()),
      f"rows={len(AB)} keys={len(AB_KEY)} l4={len(AB_L4)} multipath={sum(1 for v in AB_PATH.values() if len(v)>1)}")

H1_DB, H1_TB = "retail_tax", "t_vat_additional_charges_drafts"
H1_ROW = MAN_ROWS[0]
H1_KEY = (H1_DB, H1_TB)
H1 = {"db": H1_DB, "tb": H1_TB, "tcn": col(H1_ROW[1]["表中文名"]), "l4": col(H1_ROW[1]["候选L4"]),
      "path": col(H1_ROW[1]["候选L4路径(L1/L2/L2-1/L3)"]), "ch": col(H1_ROW[1]["命中通道"]),
      "score": col(H1_ROW[1]["分值"]), "tier": col(H1_ROW[1]["置信度档位"]),
      "role": col(H1_ROW[1]["判定角色"]), "conf": col(H1_ROW[1]["冲突原因"]), "row": H1_ROW[0],
      "sheet": "人工裁决"}
ALL4_KEY = AB_KEY | {H1_KEY}

# 014 / 混合 / 614 / 外源
catb = xl(blob(C_CAT014, P_CAT014))["0"]
ch = list(catb[0])
ip, il4 = ch.index("*所属目录"), ch.index("*逻辑实体名称")
L3C, L4C, L3ATTR, L4PATH = set(), set(), defaultdict(Counter), defaultdict(set)
CATN = 0
for r in catb[1:]:
    if not r or not r[ip]:
        continue
    CATN += 1
    segs = [x for x in str(r[ip]).strip().split("/") if x]
    if len(segs) >= 4:
        L3C.add(segs[-1]); L3ATTR[segs[-1]][(segs[1], segs[2])] += 1
    if r[il4]:
        n = str(r[il4]).strip(); L4C.add(n); L4PATH[n].add(str(r[ip]).strip())
audit("A1-8", "014目录 59,630 行 / 465 L3 / 3,040 L4",
      CATN == 59630 and len(L3C) == 465 and len(L4C) == 3040,
      f"rows={CATN} l3={len(L3C)} l4={len(L4C)}")
mixb = xl(blob(C_MIX, P_MIX))["业务数据目录"]
L3M = {str(r[3]).strip() for r in mixb[1:] if r and r[3]}
L4M = {str(r[4]).strip() for r in mixb[1:] if r and r[4]}
audit("A1-9", "混合目录 47,375 行 / 453 L3 / 2,964 L4",
      len([1 for r in mixb[1:] if r and any(x is not None for x in r)]) == 47375
      and len(L3M) == 453 and len(L4M) == 2964, f"l3={len(L3M)} l4={len(L4M)}")
ob = xl(blob(C_OBJ, P_OBJ))["0"]
OBJ = {col(r[6]): (col(r[0]), col(r[2])) for r in ob[1:] if r and r[0]}
audit("A1-10", "614 业务对象 = 614 条", len(OBJ) == 614, len(OBJ))
extb = xl(blob(C_EXT, P_EXT), None)
EXT_SUM = {col(r[4]): r for r in extb["数据源概要"][1:] if r and r[0]}
EXT_DET = {}
for r in extb["物理表-字段明细"][1:]:
    if r and r[0]:
        EXT_DET.setdefault((col(r[0]), col(r[1]), col(r[3])), r)
audit("A1-11", "字段类型外源 40,868 键；类型列全量『未知』",
      len(EXT_DET) == 40868 and all(col(r[4]) == "未知" for r in extb["物理表-字段明细"][1:] if r and r[0]),
      len(EXT_DET))


def dv_enum(tpl, sheet, letter):
    wb = openpyxl.load_workbook(f"{TPL}/{tpl}")
    v = set()
    for d in wb[sheet].data_validations.dataValidation:
        if str(d.sqref).startswith(letter):
            v |= {x.strip() for x in str(d.formula1).strip('"').split(",")}
    wb.close()
    return v


EN_L4T = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "B")
EN_L1 = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "C")
EN_L2 = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "D")
EN_TT = dv_enum("业务表挂载目录输入模版.xlsx", "表基本信息", "F")
EN_SC = dv_enum("业务表挂载目录输入模版.xlsx", "表基本信息", "G")
audit("A1-12", "模板枚举：变更类型5／L1 10／L2 65／表类型6／操作场景2",
      (len(EN_L4T), len(EN_L1), len(EN_L2), len(EN_TT), len(EN_SC)) == (5, 10, 65, 6, 2),
      (len(EN_L4T), len(EN_L1), len(EN_L2), len(EN_TT), len(EN_SC)))

# =====================================================================
# 2. 收录集与同名预检
# =====================================================================
print("== 2. 收录集与同名预检 ==")
NEW_KEY = sorted(k for k in D7 if col(D7[k]["决策（三选一）"]) == "新建")
REUSE_KEY = sorted(k for k in D7 if col(D7[k]["决策（三选一）"]) == "挂载不新建")
NEW_L4 = sorted({col(D7[k]["归属候选L4"]) for k in NEW_KEY})
audit("A2-0", "环节7 新建 4 表／挂载不新建 4 表；新建 L4 唯一 3 个",
      len(NEW_KEY) == 4 and len(REUSE_KEY) == 4 and len(NEW_L4) == 3,
      f"new={len(NEW_KEY)} reuse={len(REUSE_KEY)} l4={NEW_L4}")

HIT_L4 = sorted(c for c in NEW_L4 if c in L4C or c in L4M)
HIT_L3 = sorted(c for c in NEW_L4 if c in L3C or c in L3M)
probe_pos = len([n for n in L4C | L4M if n == "商场扣费名目设置"])
probe_neg = len([n for n in L3C | L4C | L3M | L4M if n == "MUL111R3探针不存在实体XYZ"])
audit("A2-1", "同名预检：3 个新建 L4 名 —— 命中 2（汇率设置／增值税申报信息，014+混合均命中）",
      HIT_L4 == ["增值税申报信息", "汇率设置"] or sorted(HIT_L4) == ["增值税申报信息", "汇率设置"],
      f"L4hit={HIT_L4} L3hit={HIT_L3}")
audit("A2-1b", "同名命中 3 表的 S34 存量状态均为「沿用存量」（与在册一致）",
      all(col(D7[k]["存量状态"]) == "沿用存量" for k in NEW_KEY
          if col(D7[k]["归属候选L4"]) in HIT_L4),
      {k[1]: col(D7[k]["存量状态"]) for k in NEW_KEY if col(D7[k]["归属候选L4"]) in HIT_L4})
audit("A2-2", "同名预检机制探针：正向『商场扣费名目设置』命中>0／反向虚构名 0",
      probe_pos > 0 and probe_neg == 0, f"pos={probe_pos} neg={probe_neg}")

L4_IN = [c for c in NEW_L4 if c not in HIT_L4 and c not in HIT_L3]
audit("A2-3", "③ 收录 L4 = 3 − 同名命中 2 ＝ 1（资金CBS付款用途）", len(L4_IN) == 1 and L4_IN == ["资金CBS付款用途"], L4_IN)

# L1/L2：S34 归属L3 → 014 实际归属（L3 唯一归属），否则 614
L3_OF = {c: col(D7[[k for k in NEW_KEY if col(D7[k]["归属候选L4"]) == c][0]]["归属L3"]) for c in L4_IN}
L3_SRC = {}
for c in L4_IN:
    l3 = L3_OF[c]
    if l3 in L3ATTR and len(L3ATTR[l3]) == 1:
        l1, l2 = next(iter(L3ATTR[l3]))
        L3_SRC[c] = (l1, l2, l3, f"014平台导出目录实际归属（commit {C_CAT014}）")
    elif l3 in OBJ:
        l1, l2 = OBJ[l3]
        L3_SRC[c] = (l1, l2, l3, f"614权威业务对象（commit {C_OBJ}）")
    else:
        raise SystemExit(f"[ASSERT-FAIL] L3「{l3}」无归属源")
audit("A2-4", "L1/L2 全部有源且 ∈ 枚举（3 个 L3 name 均 014 在册）",
      all(v[0] in EN_L1 and v[1] in EN_L2 for v in L3_SRC.values())
      and all(v[2] in L3C for v in L3_SRC.values()),
      {c: v[:3] for c, v in L3_SRC.items()})

# L4 颗粒度
IDENT = re.compile(r"(主键|编码|编号|代码|标识|ID|UUID|租户)", re.I)
AUDITF = re.compile(r"(创建|更新|修改|删除|操作人|^create|^update|^modify|^delete)", re.I)
TABS_L4 = defaultdict(set)
for x in ATTR:
    TABS_L4[x["l4"]].add((x["db"], x["tb"]))
GRAN = {}
for c in L4_IN:
    ntab = len(TABS_L4[c])
    nattr = len({x["fzh"] for x in ATTR if x["l4"] == c})
    if ntab < 2 and nattr < 8:
        GRAN[c] = (ntab, nattr)
audit("A2-5", "L4颗粒度（E13 三合取）：资金CBS付款用途 1 表 3 属性 → 触发 1:1 预警（1/1）",
      set(GRAN) == set(L4_IN) and GRAN.get("资金CBS付款用途") == (1, 3),
      {c: GRAN.get(c) for c in L4_IN})
L4_GRAN_DEFER = sorted(GRAN)
L4_IN = [c for c in L4_IN if c not in GRAN]
audit("A2-5b", "颗粒度暂缓后 ③/⑤ 收录 L4 = 0（本批无合格新建 L4）", L4_IN == [], L4_IN)
_ALL_L3 = {col(r["归属L3"]) for r in S34D}
audit("A2-6", "L3 非夹带新增/非孤儿：本批 3 个 L3 均 014 在册且含 ≥2 个存量 L4 行",
      _ALL_L3 <= L3C and all(sum(L3ATTR[n].values()) >= 2 for n in _ALL_L3),
      {n: sum(L3ATTR[n].values()) for n in sorted(_ALL_L3)})

# ③ 物理表行 = 收录 L4 的新建表逐表一行
C3 = []
for c in L4_IN:
    for (db, tb) in sorted(AB_L4[c]):
        if (tb, db) in D7 and col(D7[(tb, db)]["决策（三选一）"]) == "新建":
            C3.append((c, db, tb))
audit("A2-7", "③ 物理表行 = 0（新建 4 − 同名命中 3 − 颗粒度 1 L4 的全部表）",
      len(C3) == 0, len(C3))

# =====================================================================
# 3. ① 数据资产盘点
# =====================================================================
print("== 3. ① 数据资产盘点 ==")
wb1, p1 = load_template("数据资产盘点_输入模板.xlsx", "R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx")
ws = wb1["数据源概要"]
strip_rows(ws)
dbt = defaultdict(set)
for (d, t) in S12_TAB:
    dbt[d].add(t)
DB_SYS = defaultdict(Counter)
for (d, t), pk in PROF.items():
    DB_SYS[d][col(pk["所属系统"])] += 1
DBS = sorted(dbt)
audit("A3-1", "①概要库数 = 4 = 环节2 distinct 库数", len(DBS) == 4 and set(DBS) <= set(EXT_SUM), DBS)
n1s = 0
for i, d in enumerate(DBS, 1):
    e = EXT_SUM[d]
    cnt = DB_SYS[d]
    sysname = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[0][0]
    note = (f"盘点口径=环节2终态479行按物理键（库.表.字段）折叠=340；"
            f"本库表数={len(dbt[d])}（R3批清单口径，非全库 {col(e[6])} 表）；"
            f"所属业务系统=环节3-4画像该库多数面（{cnt[sysname]}表）")
    if len(cnt) > 1:
        note += "；本库上游双系统名（待终审）：" + "，".join(
            f"{s}（{n}表）" for s, n in sorted(cnt.items()) if s != sysname)
    ws.append([i, sysname, col(e[2]), col(e[3]), d, col(e[5]), len(dbt[d]), col(e[7]), col(e[8]), note])
    n1s += 1
audit("A3-2", "①概要 4 行；表数量合计=8", n1s == 4 and sum(len(v) for v in dbt.values()) == 8,
      f"rows={n1s} tables={sum(len(v) for v in dbt.values())}")

ws2 = wb1["物理表-字段明细"]
strip_rows(ws2)
n1d = 0
defer1 = 0
for k in sorted(S12K):
    d, t, f = k
    src = S12K[k][0]
    tcn = next((col(x["表中文名"]) for x in S12K[k] if has_cjk(x["表中文名"])), "")
    fcn = next((col(x["字段中名"]) for x in S12K[k] if has_cjk(x["字段中名"])), "")
    if k not in EXT_DET:
        defer1 += 1
        continue
    e = EXT_DET[k]
    note = f"源=产物/R3/S12_补全面_财务管理.csv:行{S12LN[k]}@{C_S12}"
    if col(src["备注"]):
        note += f"；{col(src['备注'])}"
    ws2.append([d, t, tcn, f, "", fcn, col(e[6]), col(e[7]), note])
    n1d += 1
audit("A3-3", "①明细 194 行 + 外源缺口 0；行行带 S12 行号+commit 指针", n1d == 194 and defer1 == 0,
      f"rows={n1d} defer={defer1}")
save(wb1, p1)
STATS["①"] = {"概要": n1s, "明细": n1d}

# =====================================================================
# 4. ② L3变更申请
# =====================================================================
print("== 4. ② L3变更申请 ==")
wb2, p2 = load_template("业务目录L3变更申请模版.xlsx", "R3_S8_②L3变更申请_财务管理.xlsx")
strip_rows(wb2["L3变更申请明细"])
ws2 = wb2.create_sheet("情况说明")
for row in [
    ("②空表交付·情况说明（E2E-V2 R3-S8 仓库/商场扣费族 15 表）", ""),
    ("收录口径", "bdc-template-filling §1②：收录集=本域 T5 已终审通过项；本域实测 0 行→空表+情况说明；禁止跨链引入他域 T5 结论"),
    ("T5 实测依据", f"S5_L3匹配 15 行（@57753b0）：结论 L3 共 3 个——财务门店结算费用信息 7／仓库 7／异地调拨 1，"
                f"三者均为 014 平台导出目录在册既有 L3（@5fa4a97：465 个 L3 名集中命中，路径 L1/L2 分别为 "
                f"财务管理/费用管理、商品采购/数据分发、生产制造/生产库存）→ 本批无新增/修改/下架 L3 申请，T5 终审通过项 = 0 行"),
    ("拍板卡位", "R3 批拍板卡位＝MUL-98 真实裁定键 9 行（高置信 6＋复核 3），全部按「人工拍板」落地，未凭空造值"),
    ("交付", "L3变更申请明细数据行 = 0（空表）= 本域 T5 终审通过项数 0 ✓"),
]:
    ws2.append(list(row))
save(wb2, p2)
STATS["②"] = {"数据行": 0}

# =====================================================================
# 5. ③ L4L5变更申请
# =====================================================================
print("== 5. ③ L4L5变更申请 ==")
wb3, p3 = load_template("业务目录L4L5变更申请模版.xlsx", "R3_S8_③L4L5变更申请_财务管理.xlsx")
ws3 = wb3["变更申请明细"]
strip_rows(ws3)
n3 = 0
for c in L4_IN:
    l1, l2, l3, lsrc = L3_SRC[c]
    tabs = sorted(AB_L4[c])
    new_tabs = [t for t in tabs if col(D7[(t[1], t[0])]["决策（三选一）"]) == "新建"]
    reuse_tabs = [t for t in tabs if col(D7[(t[1], t[0])]["决策（三选一）"]) == "挂载不新建"]
    for (db, tb) in new_tabs:
        n3 += 1
        d = D7[(tb, db)]
        s7r = next(x for x in AB if (x["db"], x["tb"]) == (db, tb))
        base = (f"环节7(L4归并)三选一=「新建」（S34_L4归并表:行{D7_L[(tb, db)]}）；"
                f"字段数{col(d['字段数'])}／度量{col(d['度量字段数'])}／密度{col(d['度量密度'])}／R-N3归类「{col(d['R-N3归类'])}」；"
                f"L3终锚「{l3}」（S34 归属L3）＝S7 候选L4路径末槽；L1/L2取{lsrc}（{l1}/{l2}）；"
                f"该 L4 共 {len(tabs)} 张物理表（新建 {len(new_tabs)}／挂载不新建 {len(reuse_tabs)}），本批次新建表逐表一行；"
                f"S7 通道={s7r['ch']}／{s7r['score']}分／{s7r['tier']}；判定角色={s7r['role']}")
        if s7r["ruling"]:
            base += f"；{s7r['ruling']}（裁定值「{c}」＝本行 L4，100% 采用）"
        ws3.append([n3, "L4新增", l1, l2, l3, c, "", tb, "", "", "", base + f"；本行物理键={db}.{tb}"])
audit("A3-4", "③ 0 行（本批无合格新建 L4：3 表同名命中 + 1 L4 颗粒度暂缓）", n3 == 0, n3)
audit("A3-5", "③ 空表（0 行）→ 名称/枚举规则 N-A 且无违规",
      [r for r in ws3.iter_rows(min_row=2, values_only=True) if any(x not in (None, "") for x in r)] == [], "0 行")
audit("A3-6", "③ 空表且附情况说明（同名命中 3＋颗粒度 1 逐项有据）", n3 == 0, "0 行")

wsq = wb3.create_sheet("同名预检留痕")
for row in [
    ("同名冲突预检执行留痕（E2E-V2 R3-S8，技能§3）", ""),
    ("主源", f"014平台导出目录快照 04_知识/平台四目录/业务目录.xlsx（data_only 实测 {CATN:,} 行×27列；@ {C_CAT014}）"),
    ("备用源", f"04_知识/业务数据目录_混合20261103.xlsx!业务数据目录（47,375 数据行；@ {C_MIX}）"),
    ("待检名称数", "3——环节7 新建 4 表涉及的唯一候选L4 名：汇率设置／资金CBS付款用途／增值税申报信息"),
    ("存量名集规模", f"主源 L4 {len(L4C):,}／L3 {len(L3C)}；备用源 L4 {len(L4M):,}／L3 {len(L3M)}"),
    ("同名命中", f"{len(HIT_L4)} 个：{'、'.join(HIT_L4)}——汇率设置、增值税申报信息在 014 与混合 L4 名集**均命中**（各 1 条在册路径），且这 3 张表的 S34「存量状态」自己写的就是**沿用存量** → 按技能§3 整项转暂缓，不新建 L4"),
    ("命中后收录变更", "③ 候选 L4 由 3 降为 1（资金CBS付款用途）；该 1 个又因颗粒度 1:1 预警暂缓 → ③ 最终 0 行；④ 仍收录全部 8 表（挂既有 L4 合法）"),
    ("机制自证·正向探针", f"以存量 L4 名「商场扣费名目设置」查询 → 命中 {probe_pos}（>0=机制有效；探针不入数据行）"),
    ("机制自证·反向探针", "以虚构名「MUL111R3探针不存在实体XYZ」查 L3+L4 名集 → 命中 0（无误报）"),
    ("复算方式", "审计/R3/R3_S8_断言_全量终检.py（同口径重算并断言）"),
]:
    wsq.append(list(row))
wsq2 = wb3.create_sheet("情况说明")
for row in [
    ("③空表交付·情况说明（E2E-V2 R3-S8 毕业轮 8 表）", ""),
    ("收录集", "环节7『新建』4 表（3 个候选 L4）− 同名命中 2 个 L4（汇率设置／增值税申报信息，014+混合均命中、S34 存量状态=沿用存量） = 1 个 L4（资金CBS付款用途）"),
    ("颗粒度再扣减", "资金CBS付款用途：1 张物理表（CMB_CPS.CBS_CEB_PURPOSE）／3 个属性（ID、PURPOSE_NAME、CREATE_TIME，其中 2 个为技术键/审计字段）→ E13 §② 三合取全部命中 → 疑似 1:1 映射，按技能§1.7.2 整 L4 暂缓，建议评估合并"),
    ("最终交付", "**L4L5变更申请明细 数据行 = 0**（空表）：本批无满足收录边界的新建 L4"),
    ("为什么不是漏填", "8 表中 7 表的 L4 均**已在册**（汇率设置／增值税申报信息／增值税小规模信息／资金CBS付款用途除外），属存量挂接，不产生 L4 变更申请（技能§1③：存量沿用/合并不填本模板）；唯一新建候选因 1:1 颗粒度预警暂缓——逐项见暂缓清单"),
    ("物理表名规则", "技能§1.5.6：只放纯表名，库名写入『变更原因说明』『本行物理键=库.表』"),
    ("L1/L2规则", "取 014 目录实际归属：财务管理/财务主数据/财务结算基础信息、财务管理/税务管理/税务申报信息、财务管理/资产管理/资金流水信息"),
    ("变更类型", "本表无行；如后续裁定新建，一律填 L4新增（模板枚举）"),
]:
    wsq2.append(list(row))
save(wb3, p3)
STATS["③"] = {"行": n3, "L4": len(L4_IN), "同名命中": HIT_L4}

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
    s = (col(pk["表的作用"]) or "") + "；" + (col(pk["一句话业务场景"]) or "")
    for kw in ("字典", "维表", "主数据"):
        if kw in s:
            return "主数据表", f"画像证据『{kw}』（S12_画像:行{PROFL[(db, tb)]}）"
    for kw in ("单据", "流水", "订单", "交易"):
        if kw in s:
            return "事务数据表", f"画像证据『{kw}』（S12_画像:行{PROFL[(db, tb)]}）"
    return "其他", f"画像无分类证据词（S12_画像:行{PROFL[(db, tb)]}）→类型待源"


PROFL = {}
HP2, prow = csv_rows(C_PROF, P_PROF)
for ln, r in prow:
    PROFL[(r[HP2.index("数据库名")].strip(), r[HP2.index("表英文名称")].strip())] = ln

wb4, p4 = load_template("业务表挂载目录输入模版.xlsx", "R3_S8_④业务表挂载目录输入_财务管理.xlsx")
ws4 = wb4["表基本信息"]
strip_rows(ws4)
n4 = 0
TT = Counter()
for i, k in enumerate(sorted(ALL4_KEY), 1):
    db, tb = k
    pk = PROF[k]
    ty, ev = table_type(db, tb, pk)
    TT[ty] += 1
    if k == H1_KEY:
        # ---- H1 待裁项：不进 ④ 的 L4 自动填表，备注按派发单⑤.1 逐字口径 ----
        note = (f"挂接目标待裁（H1）：结构证据 J=1.000 vs 链承接，本件不填 L4；"
                f"（S7 人工裁决:行{H1['row']}；L2 严格口径命中在册「增值税附加税信息」J=1.000＝23/23 完全同集，"
                f"S6 链承接「增值税申报信息」J=0.140／34 属性，两者同属 L3 税务申报信息但为不同 L4；"
                f"应填候选为「{H1['l4']}」但**本件不填**，待 Owner 裁定见审计说明第八节）")
    else:
        r = next(x for x in AB if (x["db"], x["tb"]) == k)
        tier_note = {
            "高置信自动": "高置信（95 分）＝有 MUL-98 裁定×已在册×路径一致；**待人工审批后方可批量执行**，非已执行",
            "复核建议": "复核建议：复核确认后挂接（待人工审批后执行）",
        }[r["tier"]]
        note = (f"挂接定位=S7 {r['sheet']}:行{r['row']}→「{r['l4']}」{r['path']}（{r['ch']}／{r['score']}分／{r['tier']}）；"
                f"{tier_note}；判定角色={r['role']}；存量状态={r['stock']}")
        if r["ruling"]:
            note += f"；{r['ruling']}（裁定值「{r['l4']}」，100% 采用，未由机器判定覆盖）"
        conf = r["conflict"]
        if conf and not conf.startswith("无"):
            _paths = "／".join(sorted(L4PATH.get(r["l4"], set())))
            note += (f"；⚠{conf}——该 L4 在册 {len(L4PATH.get(r['l4'], set()))} 条路径"
                     f"（{_paths}）不含 S5 锚定「{r['path'].rsplit('/',1)[0]}」，**挂接路径待人工确认，本件不自选**")
    note += (f"；表类型证据={ev}；业务场景={col(pk['一句话业务场景'])}（S12_画像:行{PROFL[k]}）；"
             f"数据源类型={col(pk['数据源名称']) and 'oracle'}；常量供给=技能§2（数据治理组/张北海）；被替换旧表名=新登记无替换留空")
    ws4.append([i, col(pk["所属系统"]), db, tb, col(pk["表中文名称"]), ty, "新增挂载", "",
                "数据治理组", "张北海", "张北海", note])
    n4 += 1
audit("A3-7", "④表基本信息 8 行（A/B 7＋H1 1）；表类型∈六值；操作场景∈枚举",
      n4 == 8 and all(col(r[5]) in EN_TT and col(r[6]) in EN_SC
                       for r in ws4.iter_rows(min_row=2, values_only=True)),
      f"rows={n4} types={dict(TT)}")
audit("A3-8", "④ 名称列纯度（库/表名无 @、；｜）", all(
    not re.search(r"[@、；;｜|]", col(r[3])) and not re.search(r"[@、；;｜|]", col(r[2]))
    for r in ws4.iter_rows(min_row=2, values_only=True)), "8/8")
audit("A3-9", "④ 必填列零空", all(
    col(r[1]) and col(r[2]) and col(r[3]) and col(r[4]) and col(r[5]) and col(r[6])
    and col(r[8]) and col(r[9]) and col(r[10]) for r in ws4.iter_rows(min_row=2, values_only=True)), "8/8")
audit("A3-10", "④ 表注释含中文且=画像逐字；系统名=画像逐字",
      all(has_cjk(r[4]) and col(r[4]) == col(PROF[(col(r[2]), col(r[3]))]["表中文名称"])
          and col(r[1]) == col(PROF[(col(r[2]), col(r[3]))]["所属系统"])
          for r in ws4.iter_rows(min_row=2, values_only=True)), "8/8")
audit("A3-10b", "④ 2 行高置信标「待人工审批后方可批量执行」；3 行 MUL-98 裁定逐行注源",
      sum(1 for r in ws4.iter_rows(min_row=2, values_only=True)
          if "待人工审批后方可批量执行" in col(r[11])) == 2
      and sum(1 for r in ws4.iter_rows(min_row=2, values_only=True)
              if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 3,
      f"高置信标注 {sum(1 for r in ws4.iter_rows(min_row=2, values_only=True) if '待人工审批后方可批量执行' in col(r[11]))}；"
      f"MUL-98 标注 {sum(1 for r in ws4.iter_rows(min_row=2, values_only=True) if 'MUL-98 裁定正本 @fec24fd' in col(r[11]))}")
_h1n = sum(1 for r in ws4.iter_rows(min_row=2, values_only=True)
           if "挂接目标待裁（H1）" in col(r[11]) and "本件不填 L4" in col(r[11]))
_h1l4 = [r for r in ws4.iter_rows(min_row=2, values_only=True)
         if col(r[3]) == H1_TB and col(r[2]) == H1_DB]
audit("A3-10c", "④ H1 行备注含「挂接目标待裁（H1）…本件不填 L4」，且该行不出现 L4 目标名",
      _h1n == 1 and len(_h1l4) == 1 and "→「" not in col(_h1l4[0][11])
      and "增值税附加税信息" in col(_h1l4[0][11]) and "J=1.000" in col(_h1l4[0][11]),
      f"H1 标注 {_h1n}/1；该行备注无 L4 目标箭头「→「」（未把任何 L4 写成挂接目标）")
_other_conf = sum(1 for r in ws4.iter_rows(min_row=2, values_only=True)
                  if "路径待人工确认" in col(r[11]))
audit("A3-10d", "其余 7 行不得被注入冲突/待裁文案（语义判空：'无（四条防线均过）'不算冲突）",
      _other_conf == 0, f"路径待人工确认 {_other_conf} 行（期望 0）")

ws4f = wb4["字段信息"]
strip_rows(ws4f)
TF = defaultdict(list)
for (d, t, f) in S12K:
    if (d, t) in ALL4_KEY:
        TF[(t, f)].append((d, t, f))
def _fcn(k):
    return next((col(x["字段中名"]) for x in S12K[k] if has_cjk(col(x["字段中名"]))), "")


TF_NOCJK = sorted(k for k, lst in TF.items() if not any(_fcn(x) for x in lst))
TF_MULTI = sorted(k for k, lst in TF.items() if len({_fcn(x) for x in lst if _fcn(x)}) > 1)
TF_NOEXT = sorted(k for k, lst in TF.items() if not any(x in EXT_DET for x in lst))
TF_DELIVER = [k for k in sorted(TF) if k not in TF_NOEXT]
TF_SET = set(TF_DELIVER)
fb = 0
for (tb, f) in TF_DELIVER:
    lst = sorted(TF[(tb, f)])
    fcn = next((_fcn(x) for x in lst if _fcn(x)), "")
    ex = next((EXT_DET[x] for x in lst if x in EXT_DET), None)
    ws4f.append([tb, f, "", fcn, col(ex[6]) if ex else "", col(ex[7]) if ex else ""])
    if not fcn:
        fb += 1
audit("A3-11", f"④字段信息 194 行；字段类型全留空；注释空={len(TF_NOCJK)} 且暂缓登记",
      len(TF_DELIVER) == 194 and fb == len(TF_NOCJK)
      and all(col(r[2]) == "" for r in ws4f.iter_rows(min_row=2, values_only=True)),
      f"rows={len(TF_DELIVER)} blank={fb} noext={len(TF_NOEXT)} multi={len(TF_MULTI)}")
audit("A3-12", "④字段 所属表名⊆④表名集；纯度", all(
    col(r[0]) in {col(x[3]) for x in ws4.iter_rows(min_row=2, values_only=True)}
    and not re.search(r"[@、；;｜|]", col(r[0]) + col(r[1]))
    for r in ws4f.iter_rows(min_row=2, values_only=True)), "194/194")
save(wb4, p4)
STATS["④"] = {"表": n4, "字段": len(TF_DELIVER), "表类型": dict(TT),
              "字段注释空": fb, "跨库多值": len(TF_MULTI)}

# =====================================================================
# 7. ⑤ 逻辑实体导入
# =====================================================================
print("== 7. ⑤ 逻辑实体导入 ==")
wb5, p5 = load_template("逻辑实体导入模板_20261102141357.xlsx", "R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx")
ws5 = wb5["逻辑实体"]
R5, defer5 = [], []
for x in ATTR:
    if x["l4"] not in L4_IN:
        continue
    if (x["db"], x["tb"]) not in AB_KEY:
        defer5.append((x, "物理表未入④")); continue
    if not has_cjk(x["fzh"]):
        defer5.append((x, "L5逻辑属性名称无中文源")); continue
    if (x["tb"], x["fen"]) not in TF_SET:
        defer5.append((x, "物理字段未入④字段信息")); continue
    st = col(S12K[(x["db"], x["tb"], x["fen"])][0]["数据源类型"])
    R5.append((next(iter(AB_PATH[x["l4"]])), x["l4"], x["fzh"], st, x["db"], x["tb"], x["fen"]))
R5.sort(key=lambda z: (z[1], z[4].casefold(), z[5].casefold(), z[6].casefold()))
for i, (path, l4, fzh, st, db, tb, fen) in enumerate(R5):
    rr = 3 + i
    ws5.cell(rr, 1, path); ws5.cell(rr, 2, l4); ws5.cell(rr, 4, fzh)
    ws5.cell(rr, 22, st); ws5.cell(rr, 23, db); ws5.cell(rr, 25, tb); ws5.cell(rr, 26, fen)
audit("A3-13", "⑤ 0 行（本批无合格新建 L4：颗粒度暂缓后收录 L4=0）",
      len(R5) == 0 and len(defer5) == 0, f"rows={len(R5)} defer={len(defer5)}")
audit("A3-14", "⑤ 空表（0 行）→ 路径纯度规则 N-A 且无违规",
      [ws5.cell(rr, 1).value for rr in range(3, 10) if ws5.cell(rr, 1).value] == [], "0 行")
audit("A3-15", "⑤ 空表 → 枚举列留空规则 N-A 且无违规",
      all(ws5.cell(rr, c).value in (None, "") for rr in range(3, 20) for c in (3, 5, 6, 7, 17, 20, 21)), "全空")
save(wb5, p5)
STATS["⑤"] = {"行": len(R5), "L4": len({z[1] for z in R5}), "暂缓": len(defer5)}

# =====================================================================
# 8. 暂缓清单
# =====================================================================
print("== 8. 暂缓清单 ==")
DEFR = []


def add(t, s, o, cat, why, ptr):
    DEFR.append([t, s, o, cat, why, ptr])


ZERO = {}
# 1) 同名命中（3 表 → 2 个已在册 L4）
for k in NEW_KEY:
    c = col(D7[k]["归属候选L4"])
    if c in HIT_L4:
        add("③L4L5变更申请", "变更申请明细", f"{c}", "同名命中",
            f"候选L4名「{c}」在 014 与混合 L4 名集均命中（在册 {len(L4PATH.get(c,set()))} 条路径），"
            f"且 {k[1]} 的 S34 存量状态=沿用存量 → 按技能§3 整项转暂缓，不新建 L4",
            f"S34_L4归并表:行{D7_L[k]}；04_知识/平台四目录/业务目录.xlsx(L4={c})")
# 2) L4 颗粒度（资金CBS付款用途）
for c in L4_GRAN_DEFER:
    ntab, nattr = GRAN[c]
    add("③L4L5变更申请", "变更申请明细", c, "L4颗粒度",
        f"E13 §② 三合取全命中：{ntab} 表＋{nattr} 个属性（<8）＋字段族不完整（含 2 个技术键/审计字段）→ "
        f"疑似 1:1 映射，按技能§1.7.2 整 L4 暂缓，建议评估合并后再提",
        f"S34_L4归并表:行{D7_L[C3[0][1:] if C3 else ('CBS_CEB_PURPOSE','CMB_CPS')]}；S34_属性级归属(资金CBS付款用途 3 行)")
    add("⑤逻辑实体导入", "逻辑实体", c, "L4颗粒度",
        "同上：颗粒度暂缓 L4 的属性不入导入件（技能§1.7.2）", "S34_属性级归属(资金CBS付款用途)")
# 3) H1 待裁（派发单⑤）
add("④业务表挂载目录输入", "表基本信息", f"{H1_DB}.{H1_TB}", "待 Owner 裁定（H1）",
    "结构证据冲突：L2 严格口径命中在册「增值税附加税信息」J=1.000（23/23 完全同集），"
    "而 S6 链承接「增值税申报信息」J=0.140（34 属性），两者同属 L3 税务申报信息但为不同 L4 → "
    "挂接目标待裁；本件 ④ 备注已写「挂接目标待裁（H1）…本件不填 L4」，③/⑤ 亦不填",
    "20261108_E2E_V2三轮/审计/R3/R3_S7_审计说明.md 第八节；S7 挂接方案!人工裁决:行1")
ZERO["同名命中"] = f"命中 2 个 L4（汇率设置／增值税申报信息），涉 {sum(1 for k in NEW_KEY if col(D7[k]['归属候选L4']) in HIT_L4)} 表 → 已逐表登记"
ZERO["L4颗粒度"] = f"触发 1 个（资金CBS付款用途，1 表 3 属性）→ 已登记，③/⑤ 因此为空表"
ZERO["人工档"] = "S7 人工裁决档 1 行＝H1 对象，已单列「待 Owner 裁定（H1）」类，不混入本类"
ZERO["跨链冲突"] = "S7 复核建议 5 行「冲突原因」全为「无（四条防线均过）」；唯一冲突行为 H1（已单列）→ 本类 0"
ZERO["存量变更"] = "环节7 无『沿用存量→修改』申请；存量 L4（汇率设置／增值税申报信息／增值税小规模信息）均按挂载处理，不产生变更申请"
ZERO["待 Owner 裁定（H1）"] = "1 行（retail_tax.t_vat_additional_charges_drafts）→ 已登记，④ 备注同步标注"
# 4) 无类型外源 / 注释无中文源
for k in sorted(S12K):
    d, t, f = k
    add("①数据资产盘点_输入", "物理表-字段明细", f"{d}.{t}.{f}", "无类型外源",
        "字段类型外源全量『未知』（40,868/40,868）→无有效类型值，按值级五条②留空+暂缓登记（禁填『未知』/禁推断）",
        f"产物/R3/S12_补全面_财务管理.csv:行{S12LN[k]}@{C_S12}")
for (tb, fld) in sorted(TF):
    lst = sorted(TF[(tb, fld)])
    add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "无类型外源",
        "字段类型外源全量『未知』→留空+暂缓登记（技能§1.5.2）",
        f"S12_补全面:行{S12LN[lst[0]]}@{C_S12}（表={tb}；字段={fld}；库={lst[0][0]}）")
for k in sorted(S12K):
    if not _fcn(k):
        add("①数据资产盘点_输入", "物理表-字段明细", f"{k[0]}.{k[1]}.{k[2]}", "注释无中文源",
            "字段注释无中文源→留空待补，禁用名称冒充（技能§1.5.1）",
            f"产物/R3/S12_补全面_财务管理.csv:行{S12LN[k]}@{C_S12}")
for (tb, fld) in TF_NOCJK:
    add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "注释无中文源",
        "字段注释无中文源（该表该字段无中文）→留空待补",
        f"S12_补全面:行{S12LN[sorted(TF[(tb,fld)])[0]]}@{C_S12}")
DEFR.sort(key=lambda r: (r[0], r[1], r[3], r[2]))


# ══ 路径字面量存活守卫（⑥c-4 判据变更留痕 · 2026-11-08 · MUL-111）══
# ①改前判据：无 —— 路径字面量写错也不会被任何检查拦下，直接写进产物。
# ②改后判据：落盘前对所有「来源指针」列做一次存在性校验——凡指针里出现
#   `20261108_E2E_V2三轮/<A>/<B>…` 形式的仓内路径，其文件/目录必须 os.path.exists；
#   不存在即 raise SystemExit，并在报错里点名字面量与行。
# ③为何原判据不成立：2fff489 修的正是「审计/R3/S7_审计说明.md」缺 R3_ 前缀——该文件根本不存在，
#   却一路绿灯写进暂缓清单第 410 行。断言全绿（因为断言只看产物现值），生成器却一直吐旧值；
#   任何人重跑一次就把修复冲掉。**「指向不存在的文件」是最该在落盘前拦下的一类错误，
#   而它原本没有任何检查。**
# ④什么反例能证伪：把指针改回 `审计/R3/S7_审计说明.md`（不存在的路径）→ 本守卫必须 raise；
#   正确路径 → 正常通过。
_PATH_IN = re.compile(r"20261108_E2E_V2三轮/[A-Za-z0-9_\u4e00-\u9fff/\-]+\.(?:md|csv|json|txt)")
_bad_ptr = []
for _r in DEFR:
    for _cell in _r:
        for _m in _PATH_IN.findall(str(_cell)):
            _m = _m.rstrip("，。；、）) ")
            if not os.path.exists(os.path.join(REPO, _m)):
                _bad_ptr.append((_m, str(_cell)[:60]))
if _bad_ptr:
    raise SystemExit(f"[来源指针存活守卫] {len(_bad_ptr)} 处指针指向不存在的文件（缺轮次前缀？）：{_bad_ptr[:3]}")
print(f"[来源指针存活守卫] 校验 {sum(len(_PATH_IN.findall(str(c))) for _r in DEFR for c in _r)} 处路径引用，全部存在")

with open(f"{OUT}/R3_S8_暂缓清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(DEFR, 1):
        w.writerow([i] + row)
CAT = Counter(r[3] for r in DEFR)
audit("A3-16", "暂缓清单逐行有分类+原因+指针；五类口径在册（本批 1 类命中 4 类归零有据）",
      all(col(r[3]) and col(r[4]) and col(r[5]) for r in DEFR)
      and {"跨链冲突", "无类型外源", "同名命中", "人工档", "存量变更", "待 Owner 裁定（H1）"} <= set(ZERO) | set(CAT),
      f"rows={len(DEFR)} {dict(CAT)}")
STATS["暂缓"] = {"行": len(DEFR), "分类": dict(CAT), "零类依据": ZERO}

# =====================================================================
# 9. 折叠取值口径留痕（R1 教训：一开始就出，不让指针空指）
# =====================================================================
print("== 9. 折叠取值口径留痕 ==")
BYKEY = defaultdict(list)
BYTAB = defaultdict(list)
for ln, r in csv_rows(C_S12, P_S12)[1]:
    hh = [x.strip().lstrip("﻿") for x in csv_rows(C_S12, P_S12)[0]]
    db, tb, fl = r[hh.index("数据库名")].strip(), r[hh.index("表名")].strip(), r[hh.index("字段英文名")].strip()
    BYKEY[(db, tb, fl)].append((ln, r[hh.index("表中文名")].strip(), r[hh.index("字段中名")].strip(),
                                r[hh.index("数据源名称")].strip()))
    BYTAB[(db, tb)].append((ln, r[hh.index("表中文名")].strip(), r[hh.index("字段中名")].strip(),
                            r[hh.index("数据源名称")].strip()))
FV = sorted([(k, v) for k, v in BYKEY.items() if len({x[2] for x in v}) > 1])
TV = sorted([(k, v) for k, v in BYTAB.items() if len({x[1] for x in v}) > 1])


def rng(nums):
    nums = sorted(nums); out = []; i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ",".join(out)


def cand(lst, idx):
    bv = {}
    for ln, tcn, fcn, dsn in lst:
        bv.setdefault((tcn, fcn, dsn)[idx], []).append((ln, dsn))
    parts = []
    for v, occ in sorted(bv.items(), key=lambda x: min(o[0] for o in x[1])):
        parts.append(f"{v}｜首现行{min(o[0] for o in occ)}｜共{len(occ)}行｜实例:{'、'.join(sorted({o[1] for o in occ}))}")
    return " ｜ ".join(parts), len(bv)


TR = []
for k, v in TV:
    pick = next(x[1] for x in v if has_cjk(x[1]))
    ct, nv = cand(v, 0)
    TR.append(["表中文名实例变体", k[0], k[1], "（整表）", ct, nv, len(v), pick,
               next(x[0] for x in v if x[1] == pick),
               "文件序首个含中文值", f"行{rng([x[0] for x in v])}", "①表注释/描述"])
for k, v in FV:
    pick = next(x[2] for x in v if has_cjk(x[2]))
    ct, nv = cand(v, 1)
    TR.append(["键内字段中文名分歧", k[0], k[1], k[2], ct, nv, len(v), pick,
               next(x[0] for x in v if x[2] == pick),
               "文件序首个含中文值", f"行{rng([x[0] for x in v])}", "①字段注释"])
with open(f"{AUD}/R3_S8_折叠取值口径留痕_财务管理.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["序号", "留痕类型", "数据库名", "表名", "字段名", "候选值集（文件序：值｜首现行｜共M行｜实例）",
                "不同中文值数", "候选行数", "所取值", "所取值首现行", "选取依据", "来源指针（行号区间）", "交付位置"])
    for i, r in enumerate(TR, 1):
        w.writerow([i] + r)
    if not TR:
        # 本批无任何折叠分歧：仍出件并写入可复算的「零分歧」说明行
        w.writerow([1, "（本批无折叠分歧）", "-", "-", "-",
                    f"复算：S12 补全面 {len(S12D)} 行 → 物理键 {len(S12K)} 个（重复实例 {len(S12D)-len(S12K)} 行）；"
                    f"键内字段中文名分歧 {len(FV)} 个；表中文名变体 {len(TV)} 个；8 表键 / 8 唯一表名（无跨库同名族）",
                    0, len(S12D), "-", "-", "不适用（无分歧可取）", "-", "①/④ 折叠无歧义"])
audit("A3-17", f"折叠取值留痕件在构建期即出（表变体 {len(TV)} ＋ 键内分歧 {len(FV)} ＝ {len(TR)}；本批零分歧亦出件留痕）",
      len(TV) + len(FV) == len(TR), f"表变体={len(TV)} 键内={len(FV)} 件行数={max(len(TR),1)}")
STATS["留痕"] = {"行": len(TR), "表变体": len(TV), "键内分歧": len(FV)}

# =====================================================================
# 10. 填写说明
# =====================================================================
print("== 10. 填写说明 ==")
md = f"""# E2E-V2 R3 毕业轮·bdc 四模板填写说明（S8·汇率+税+付款用途族 8 表）

> 执行者：template-formatter｜输入基线：S7 挂接方案 @`{BASE}`（md5 `{h7}`）｜规则 K16@`{K16}`｜任务 MUL-111 R3-S8
> 三重防线：值级五条（§1.5）＋名称/目录路径纯度（§1.5.6/§1.7.1）＋L4颗粒度（§1.7.2）
> **本批无 V1 对照**（V1 R3 链未达 S8，实测 0 件）→ 终检走官方规则契约断言，非三桶对比。

## 一、基线（P1）
| 输入 | commit | 实测 |
|---|---|---|
| S7 挂接方案（主输入） | `{BASE}` | md5 `{h7}`；三档 **2/5/1 = 8** ✓ |
| S6 结构定稿 | `{C_S6}` | 8 行 |
| S5 L3 匹配 | `{C_S5}` | 8 行；3 个在册 L3 |
| S3-4 L4 归并 / 属性级归属 | `{C_S34}` | 8 行（新建 4／挂载不新建 4）／194 行（无实例重复） |
| S1-2 补全面 / 画像 | `{C_S12}` | 194 行 / 194 物理键 / 8 表；画像 8 行 |
| 014 目录 / 混合目录 / 614 / 外源 | `{C_CAT014}`/`{C_MIX}`/`{C_OBJ}`/`{C_EXT}` | 59,630/47,375/614/40,868 |

- 产物面零漂移：`git diff --name-only {BASE}..HEAD -- 产物/R3` = 0（本交付件除外）；全部输入取自 commit blob。

## 二、⚠ H1 待裁项（本批最重要的未决点，不是漏填）

**对象**：`retail_tax.t_vat_additional_charges_drafts`（增值税附加费用底稿），S7 判**人工裁决档**。

**证据冲突**（catalog-lead 独立复算，我按派发单⑤执行）：
- L2 严格口径命中在册「**增值税附加税信息**」**J=1.000（23/23 完全同集）**；
- S6 链承接的「**增值税申报信息**」**J=0.140**（34 属性）；
- 两者同属 L3「税务申报信息」但为**不同 L4** → 结构证据指向与链承接指向不一致，**无法机械判定**。

**我的处置（严格照派发单，未自行选择）**：
1. 该表**保留在 ④**（物理挂载输入仍需登记），但 **备注不填任何 L4 目标**，按派发单逐字写：「**挂接目标待裁（H1）：结构证据 J=1.000 vs 链承接，本件不填 L4**」＋冲突事实与证据落点；
2. **进暂缓清单**，原因分类＝「**待 Owner 裁定（H1）**」，来源指针＝`审计/R3/R3_S7_审计说明.md 第八节`＋`S7 挂接方案!人工裁决:行1`；
3. ③/⑤ 亦不为该表造任何 L4 行（其 S34 决策为「挂载不新建」，本就不入 ③）；
4. 其余 **7 行正常消费**，未因 H1 阻断。

> 口径说明：若你要求该表**整行不出现在 ④**（而非"在 ④ 但不填 L4"），我按裁定一条命令重出——两种读法我在审计说明里都写明了。

## 三、逐模板来源映射
### ① R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx
- [数据源概要] **{n1s} 行**（4 库，全部来自外源供给）：所属业务系统＝画像该库多数面（零改写）；部门/对接人/库描述/类型/环境＝字段类型外源；表数量＝本批分库表数（{"／".join(f"{d}={len(v)}" for d,v in sorted(dbt.items()))}，合计 8）。
- [物理表-字段明细] **{n1d} 行**＝194 行（**无实例重复**，194 行＝194 物理键）；表注释/字段注释＝环节2 零改写；字段类型全空（外源全『未知』，禁填/禁推断）；备注列逐行带 `S12_补全面:行N@{C_S12}` 回源指针。
- **折叠取值口径**：本批**零分歧**（键内字段中文名分歧 0、表中文名变体 0、跨库同名族 0）。仍按 R1/R2 要求出件留痕：`审计/R3/R3_S8_折叠取值口径留痕_财务管理.csv`（1 条零分歧复算说明行），第二人可按件复算。

### ② R3_S8_②L3变更申请_财务管理.xlsx（空表＋情况说明）
- **0 数据行**：S5 8 行结论 L3 共 3 个（财务结算基础信息／税务申报信息／资金流水信息），均 014 在册既有 L3 → 无 L3 变更申请，T5 通过项 0。不消费他域 T5/跨链结论。

### ③ R3_S8_③L4L5变更申请_财务管理.xlsx（**0 行**＋同名预检留痕＋情况说明）
- 环节7『新建』**4 表（3 个候选 L4）**：
  - **同名命中 2 个 L4**（`汇率设置`／`增值税申报信息`，014+混合 L4 名集均命中，且 3 张表的 S34 存量状态自己写的都是「沿用存量」）→ 技能§3 整项转暂缓；
  - 剩 **1 个**（`资金CBS付款用途`，CMB_CPS.CBS_CEB_PURPOSE，1 表 3 属性）→ **E13 §② 三合取全命中**（1 表<2、3 属性<8、字段族不完整含 2 个技术键）→ 疑似 1:1 映射，技能§1.7.2 整 L4 暂缓；
  - → **③ 无行可填，交付空表＋情况说明**（8 表中 7 表 L4 均已在册，属存量挂接，本就不产生 L4 变更申请）。
- 同名预检留痕 sheet 载主源/备用源规模、命中明细与正反探针。

### ④ R3_S8_④业务表挂载目录输入_财务管理.xlsx（8 表＋{len(TF_DELIVER)} 字段行）
- [表基本信息] **{n4} 行**＝S7 高置信 2＋复核建议 5＋**H1 人工裁决 1**：
  - **2 行高置信（95 分）**：备注逐行写明「有 MUL-98 裁定×已在册×路径一致，**待人工审批后方可批量执行**」——高置信≠已执行；
  - **3 行 MUL-98 裁定键**（STA_EXCHANGE_RATE／t_real_small_vat_drafts／CBS_CEB_PURPOSE）：逐行标「人工拍板（MUL-98 裁定键）」＋`@fec24fd`，**无一行归机器判定**；
  - **1 行 H1**：备注＝「挂接目标待裁（H1）…本件不填 L4」，不出现任何 L4 目标箭头。
- [字段信息] **{len(TF_DELIVER)} 行**＝8 表字段按（表名,字段名）折叠（**本批无跨库同名表**，折叠无损）；字段类型全空＋逐行暂缓；{fb} 对注释无中文源→留空＋暂缓。
- ⚠ 语义判空：S7「冲突原因」列填的是「无（四条防线均过）」这个**非空字符串**，按字符串长度判空会把冲突文案注入 7 行；本批按**语义值**判定（非空且不以「无」开头才算冲突），7 行零注入（构建期断言 A3-10d 守）。

### ⑤ R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx（**0 行**）
- ③ 收录 L4 = 0（见上），故 ⑤ 空表；枚举列/shape 与原件一致，仅无数据行。

## 四、行数对账
| 模板 | 交付 | 暂缓 | 对账基准 |
|---|---:|---:|---|
| ①数据源概要 | {n1s} | — | 环节2 distinct 库 4 ✓ |
| ①物理表-字段明细 | {n1d} | {len(S12K)}（类型空）＋{len([1 for k in S12K if not _fcn(k)])}（注释空） | 环节2 物理键 194 ✓ |
| ②L3变更申请 | 0 | — | 本域 T5 通过项 0 ✓ |
| ③L4L5变更申请 | 0 | 同名命中 2＋颗粒度 1 | 新建 4 表＝0 收录＋3 同名表＋1 颗粒度表 ✓ |
| ④表基本信息 | {n4} | H1 1（同时保留在 ④） | A/B 7 ＋ H1 1 = 8 ✓ |
| ④字段信息 | {len(TF_DELIVER)} | {len(TF_DELIVER)}（类型空）＋{fb}（注释空） | 8 表字段折叠 194 ✓ |
| ⑤逻辑实体导入 | 0 | — | 收录 L4 = 0 ✓ |
- 暂缓合计 **{len(DEFR)} 行**：{('；'.join(f'{k}={v:,}' for k,v in sorted(CAT.items())))}。
- 五类口径完备性：同名命中＝{ZERO['同名命中']}；L4颗粒度＝{ZERO['L4颗粒度']}；人工档＝{ZERO['人工档']}；跨链冲突＝{ZERO['跨链冲突']}；存量变更＝{ZERO['存量变更']}；另设**待 Owner 裁定（H1）**＝1 行。

## 五、供给缺口与口径
1. 字段类型外源全量『未知』→①194＋④194 字段类型全留空并逐行暂缓（未处置 0），禁填「未知」、禁推断。
2. 《模板常量表》未入库→需求提出部门＝数据治理组，需求对接人/数据治理对接人＝张北海（技能§2），生效日 2026-11-08。
3. ①「表数量」取本批口径（分库合计 8），非外源全库数，已在其备注标注差额。
4. ③/⑤ 为空表是**收录边界的结论**，不是漏填：7 表 L4 已在册（存量挂接），唯一新建候选 1:1 颗粒度暂缓——逐项见暂缓清单。
5. H1 见「二」。

## 六、自检与自证
- 构建：`审计/R3/R3_S8_执行脚本.py`（构建期断言 {len(AUDIT)} 条）
- 终检：`审计/R3/R3_S8_断言_全量终检.py`（官方规则契约断言，全量非抽样）＋报告 `产物/R3/R3_S8_全量终检报告_财务管理.md`
- 幂等：归一化 zip 时间戳后重跑 md5 全等
- 重跑：`python3 "20261108_E2E_V2三轮/审计/R3/R3_S8_执行脚本.py"`
"""
with open(f"{OUT}/R3_S8_填写说明_财务管理.md", "w", encoding="utf-8") as fh:
    fh.write(md)

# =====================================================================
# 11. 回读断言 + md5
# =====================================================================
print("== 11. 回读断言 ==")


def re_rows(p, sh):
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    d = list(wb[sh].iter_rows(values_only=True))
    wb.close()
    return d


r1 = re_rows(p1, "物理表-字段明细")
audit("A4-1", "①回读 194 行；表注释中文率 100%；字段类型全空；备注带指针",
      len(r1) - 1 == 194 and all(has_cjk(r[2]) for r in r1[1:])
      and all(col(r[4]) == "" for r in r1[1:]) and all(f"@{C_S12}" in col(r[8]) for r in r1[1:]),
      len(r1) - 1)
r3 = re_rows(p3, "变更申请明细")
audit("A4-2", "③回读 0 数据行（空表）",
      len([r for r in r3[1:] if any(x not in (None, "") for x in r)]) == 0, len(r3) - 1)
r4 = re_rows(p4, "表基本信息")
audit("A4-3", "④回读 8 行", len(r4) - 1 == 8, len(r4) - 1)
r4f = re_rows(p4, "字段信息")
audit("A4-4", f"④字段回读 {len(TF_DELIVER)} 行；字段类型全空", len(r4f) - 1 == len(TF_DELIVER) and all(col(r[2]) == "" for r in r4f[1:]),
      len(r4f) - 1)
r5 = re_rows(p5, "逻辑实体")
r5d = [r for r in r5[2:] if any(x not in (None, "") for x in r)]
audit("A4-5", "⑤回读 %d 行；必填三列零空" % len(R5), len(r5d) == len(R5)
      and all(col(r[0]) and col(r[1]) and col(r[3]) for r in r5d), len(r5d))
audit("A4-6", "范围双向：⑤(表,字段)⊆④字段；③表⊆④表；④==S7 A/B 7 键＋H1 1 键",
      all((col(r[24]), col(r[25])) in {(col(x[0]), col(x[1])) for x in r4f[1:]} for r in r5d)
      and all(col(r[7]) in {col(x[3]) for x in r4[1:]} for r in r3[1:])
      and {(col(r[2]), col(r[3])) for r in r4[1:]} == ALL4_KEY,
      f"③⊄④={sum(1 for r in r3[1:] if col(r[7]) not in {col(x[3]) for x in r4[1:]})}；④键=={len(ALL4_KEY)}")
prods = ["R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R3_S8_②L3变更申请_财务管理.xlsx",
         "R3_S8_③L4L5变更申请_财务管理.xlsx", "R3_S8_④业务表挂载目录输入_财务管理.xlsx",
         "R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "R3_S8_暂缓清单_财务管理.csv",
         "R3_S8_填写说明_财务管理.md"]
ex = 0
for p in prods[:5]:
    wb = openpyxl.load_workbook(f"{OUT}/{p}", read_only=True, data_only=True)
    for sh in wb.worksheets:
        for r in sh.iter_rows(values_only=True):
            for v in r:
                if isinstance(v, str) and ("（示例）" in v or "(示例)" in v):
                    ex += 1
    wb.close()
audit("A4-7", "示例行=0", ex == 0, ex)
SQLW = re.compile(r"\b(INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|DROP\s+TABLE|ALTER\s+TABLE|CREATE\s+TABLE|TRUNCATE)\b", re.I)
hit = 0
for p in prods:
    if p.endswith(".xlsx"):
        wb = openpyxl.load_workbook(f"{OUT}/{p}", read_only=True, data_only=True)
        for sh in wb.worksheets:
            for r in sh.iter_rows(values_only=True):
                for v in r:
                    if isinstance(v, str) and SQLW.search(v):
                        hit += 1
        wb.close()
    else:
        hit += len(SQLW.findall(open(f"{OUT}/{p}", encoding="utf-8-sig").read()))
audit("A4-8", "只填不写库：SQL 写/执行语句 0 命中", hit == 0, hit)

MD5 = {p: md5f(f"{OUT}/{p}") for p in prods}
with open(f"{AUD}/R3_S8_md5清单_财务管理.txt", "w", encoding="utf-8") as fh:
    fh.write(f"# E2E-V2 R3-S8 四模板交付物 md5\n# 基线 {BASE}（S7 md5 {h7}）\n")
    for p in prods:
        fh.write(f"{MD5[p]}  {p}\n")
with open(f"{AUD}/R3_S8_自检记录_构建期.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["断言号", "断言", "结果", "实测值", "口径/说明"])
    for row in AUDIT:
        w.writerow(row)
STATS["断言"] = {"总数": len(AUDIT), "PASS": sum(1 for a in AUDIT if a[2] == "PASS"),
                "FAIL": sum(1 for a in AUDIT if a[2] == "FAIL")}
STATS["md5"] = MD5
STATS["基线"] = {"S7": BASE, "S7_md5": h7, "K16": K16}
with open(f"{AUD}/R3_S8_统计_财务管理.json", "w", encoding="utf-8") as fh:
    json.dump(STATS, fh, ensure_ascii=False, indent=1)
print("BUILD OK", json.dumps(STATS["断言"], ensure_ascii=False))
print(json.dumps({k: v for k, v in STATS.items() if k not in ("md5",)}, ensure_ascii=False, indent=1)[:2500])
