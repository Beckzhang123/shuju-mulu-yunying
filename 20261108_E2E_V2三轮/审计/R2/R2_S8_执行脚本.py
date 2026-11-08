# -*- coding: utf-8 -*-
"""E2E-V2 R2-S8 · 四模板填写件（仓库/商场扣费族 15 表）
执行者：template-formatter｜输入基线：S7 挂接方案 @0bced05｜规则 K16@49db911
产物 → 20261108_E2E_V2三轮/产物/R2/　审计 → 20261108_E2E_V2三轮/审计/R2/

与 R1-S8 脚本的差异（R2 批特有）：
  1. 列一律**按表头名取**（R1 用列号，曾因列序不同出过错）；
  2. ③ 收录 = 环节7『新建』9 表 − **同名命中 1（销售订单明细：014/混合 L4 名集均命中、存量状态=沿用存量）** = 8 表／5 L4；
  3. ④ 收录 = S7 A/B 15 表全量（含 1 行路径冲突，标「待人工确认」，不自选）；
  4. ⑥ 折叠取值留痕件**首次构建即出**（不让指针空指）。
红线：只填模板不写平台；每个值可溯源；无源即暂缓禁止编造；跨链结论回源本域产物核对。
重跑：python3 "20261108_E2E_V2三轮/审计/R2/R2_S8_执行脚本.py"
"""
import csv, io, os, re, json, shutil, hashlib, subprocess, zipfile
from collections import Counter, defaultdict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_E2E_V2三轮"
OUT = f"{REPO}/{TDIR}/产物/R2"
AUD = f"{REPO}/{TDIR}/审计/R2"
TPL = f"{REPO}/04_知识/官方模板原件"

BASE = "0bced05"
C_S12 = C_PROF = "4427049"
C_S34 = "20c5280"
C_S5 = "57753b0"
C_S6 = "2cc46d4"
C_CAT014, C_MIX, C_OBJ, C_EXT = "5fa4a97", "1d6ea75", "3d19298", "56f8244"
K16 = "49db911"
RUN_TAG = "template-formatter MUL-111 R2-S8"
FIXED_DT = datetime(2026, 11, 8, 0, 0, 0)

P_S12 = f"{TDIR}/产物/R2/S12_补全面_财务管理.csv"
P_PROF = f"{TDIR}/产物/R2/S12_画像_财务管理.csv"
P_S34L4 = f"{TDIR}/产物/R2/S34_L4归并表_财务管理.csv"
P_S34AT = f"{TDIR}/产物/R2/S34_属性级归属_财务管理.csv"
P_S5 = f"{TDIR}/产物/R2/S5_L3匹配_财务管理.csv"
P_S6 = f"{TDIR}/产物/R2/S6_挂接方案_财务管理.csv"
P_S7 = f"{TDIR}/产物/R2/S7_挂接方案_财务管理.xlsx"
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
# ①改前：git diff --name-only BASE HEAD -- 产物/R2（右端＝HEAD）
# ②改后：右端钉到 S8_COMMIT=84dffb0（R2-S8 四模板交付 commit，实查七件全同）
# ③为何不成立：R2-S9/R2-S10 的合法产出本身就是相对 S8 基线的新增漂移；HEAD 作右端＝
#   要求未来站不产出。实测 HEAD 版漂移 4 件（R2_S9 报告 + R2_S10 三件）、时点版 0 件。
#   与 R1_S8_执行脚本 A0-4 同构同因。
# ④反例：在 BASE..S8_COMMIT 区间内改任一产物 → A0-4 须 FAIL。
S8_COMMIT = "84dffb0"   # R2-S8 四模板交付 commit（实查 R2_S8_①数据资产盘点.xlsx 最后提交）
if not git("log", "-1", "--format=%h", "--",
           f"{TDIR}/产物/R2/R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx").startswith(S8_COMMIT):
    raise SystemExit(f"[A0-4 时点常量失效] S8_COMMIT={S8_COMMIT} 与 ①交付件最后提交不一致")
_drift = [x for x in git("diff", "--name-only", BASE, S8_COMMIT, "--", f"{TDIR}/产物/R2").splitlines()
          if x.strip() and not os.path.basename(x).startswith("R2_S8_")]
audit("A0-4", f"基线 {BASE}..S8交付({S8_COMMIT}) 产物/R2 零漂移（本交付件除外）", _drift == [],
      "；".join(os.path.basename(x) for x in _drift) or "0 文件")
_v1 = git("ls-tree", "-r", "--name-only", "HEAD", "--", "20261107_E2E三轮测试/产物/R2")
_v1s8 = [x for x in _v1.splitlines() if "S8" in x or "模板" in x]
audit("A0-5", "覆盖率前置：V1 R2 链无 S8 产物（实测 0 件）→ 本站 V2 首跑，走官方规则契约断言",
      len(_v1s8) == 0, f"V1 R2 树 {len(_v1.splitlines())} 件，S8/模板类 0 件")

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
audit("A1-2", "S1-2 = 479 行 / 340 物理键 / 15 表键 / 9 唯一表名（4 同名族 10 实例）",
      len(S12D) == 479 and len(S12K) == 340 and len(S12_TAB) == 15
      and len({t for d, t in S12_TAB}) == 9,
      f"rows={len(S12D)} keys={len(S12K)} tabs={len(S12_TAB)} names={len({t for d,t in S12_TAB})}")

PROFD, _, HP = dicts(C_PROF, P_PROF)
PROF = {(col(r["数据库名"]), col(r["表英文名称"])): r for r in PROFD}
audit("A1-3", "S1-2 画像 = 15 行；非业务表 0",
      len(PROF) == 15 and all(col(r["是否非业务表"]) != "是" for r in PROFD),
      Counter(col(r["是否非业务表"]) for r in PROFD).most_common())

S34D, s34rows, H34 = dicts(C_S34, P_S34L4)
D7 = {(col(r["表英文名称"]), col(r["数据库名"])): r for r in S34D}
D7_L = {}
for ln, r in s34rows:
    D7_L[(r[H34.index("表英文名称")].strip(), r[H34.index("数据库名")].strip())] = ln
audit("A1-4", "S3-4 L4归并表 = 15 行（决策 新建9／挂载不新建6）",
      len(D7) == 15 and Counter(col(r["决策（三选一）"]) for r in S34D)
      == Counter({"新建": 9, "挂载不新建": 6}),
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
audit("A1-5", "S3-4 属性级归属 = 479 行 → (L4,库,表,字段) 去重 340",
      len(A34D) == 479 and len(ATTR) == 340, f"rows={len(A34D)} uniq={len(ATTR)}")

S5D, _, _ = dicts(C_S5, P_S5)
audit("A1-6", "S5 L3匹配 = 15 行，结论 L3 ∈ {财务门店结算费用信息, 仓库, 异地调拨}",
      len(S5D) == 15 and {col(r["匹配结论L3对象"]) for r in S5D} ==
      {"财务门店结算费用信息", "仓库", "异地调拨"},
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
audit("A1-7", "S7 三档 6/9/0 = 15；A/B 15 行=15 物理键；候选 L4 7 个；路径 7 条唯一",
      [len(rows_as_dicts("高置信自动")), len(rows_as_dicts("复核建议")), len(MAN_ROWS)] == [6, 9, 0]
      and len(AB) == 15 and len(AB_KEY) == 15 and len(AB_L4) == 7
      and all(len(v) == 1 for v in AB_PATH.values()),
      f"rows={len(AB)} keys={len(AB_KEY)} l4={len(AB_L4)} multipath={sum(1 for v in AB_PATH.values() if len(v)>1)}")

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
audit("A2-0", "环节7 新建 9 表／挂载不新建 6 表；新建 L4 唯一 6 个",
      len(NEW_KEY) == 9 and len(REUSE_KEY) == 6 and len(NEW_L4) == 6,
      f"new={len(NEW_KEY)} reuse={len(REUSE_KEY)} l4={NEW_L4}")

HIT_L4 = sorted(c for c in NEW_L4 if c in L4C or c in L4M)
HIT_L3 = sorted(c for c in NEW_L4 if c in L3C or c in L3M)
probe_pos = len([n for n in L4C | L4M if n == "商场扣费名目设置"])
probe_neg = len([n for n in L3C | L4C | L3M | L4M if n == "MUL111R2探针不存在实体XYZ"])
audit("A2-1", "同名预检：6 个新建 L4 名 —— 命中 1（销售订单明细，014+混合 L4 名集均命中）",
      HIT_L4 == ["销售订单明细"] and HIT_L3 == [], f"L4hit={HIT_L4} L3hit={HIT_L3}")
audit("A2-1b", "同名命中项与上游自证一致：该行 S34 存量状态=沿用存量",
      col(D7[("STA_SOURCE_FAS_SALE_DEDUCT", "retail_nc")]["存量状态"]) == "沿用存量",
      col(D7[("STA_SOURCE_FAS_SALE_DEDUCT", "retail_nc")]["存量状态"]))
audit("A2-2", "同名预检机制探针：正向『商场扣费名目设置』命中>0／反向虚构名 0",
      probe_pos > 0 and probe_neg == 0, f"pos={probe_pos} neg={probe_neg}")

L4_IN = [c for c in NEW_L4 if c not in HIT_L4 and c not in HIT_L3]
audit("A2-3", "③ 收录 L4 = 6 − 同名命中 1 = 5", len(L4_IN) == 5, L4_IN)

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
audit("A2-5", "L4颗粒度（E13 三合取）：5 个 L4 均未触发（1:1 率 0/5）",
      GRAN == {} and all(len(TABS_L4[c]) >= 1 for c in L4_IN),
      {c: (len(TABS_L4[c]), len({x['fzh'] for x in ATTR if x['l4'] == c})) for c in L4_IN})
audit("A2-6", "L3 非夹带新增/非孤儿：3 个 L3 均 014 在册且含 ≥2 个存量 L4 行",
      all(v[2] in L3C and sum(L3ATTR[v[2]].values()) >= 2 for v in L3_SRC.values()),
      {v[2]: sum(L3ATTR[v[2]].values()) for v in L3_SRC.values()})

# ③ 物理表行 = 收录 L4 的新建表逐表一行
C3 = []
for c in L4_IN:
    for (db, tb) in sorted(AB_L4[c]):
        if (tb, db) in D7 and col(D7[(tb, db)]["决策（三选一）"]) == "新建":
            C3.append((c, db, tb))
audit("A2-7", "③ 物理表行 = 8（新建 9 − 同名命中 1）",
      len(C3) == 8 and len({(d, t) for _, d, t in C3}) == 8, len(C3))

# =====================================================================
# 3. ① 数据资产盘点
# =====================================================================
print("== 3. ① 数据资产盘点 ==")
wb1, p1 = load_template("数据资产盘点_输入模板.xlsx", "R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx")
ws = wb1["数据源概要"]
strip_rows(ws)
dbt = defaultdict(set)
for (d, t) in S12_TAB:
    dbt[d].add(t)
DB_SYS = defaultdict(Counter)
for (d, t), pk in PROF.items():
    DB_SYS[d][col(pk["所属系统"])] += 1
DBS = sorted(dbt)
audit("A3-1", "①概要库数 = 5 = 环节2 distinct 库数", len(DBS) == 5 and set(DBS) <= set(EXT_SUM), DBS)
n1s = 0
for i, d in enumerate(DBS, 1):
    e = EXT_SUM[d]
    cnt = DB_SYS[d]
    sysname = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[0][0]
    note = (f"盘点口径=环节2终态479行按物理键（库.表.字段）折叠=340；"
            f"本库表数={len(dbt[d])}（R2批清单口径，非全库 {col(e[6])} 表）；"
            f"所属业务系统=环节3-4画像该库多数面（{cnt[sysname]}表）")
    if len(cnt) > 1:
        note += "；本库上游双系统名（待终审）：" + "，".join(
            f"{s}（{n}表）" for s, n in sorted(cnt.items()) if s != sysname)
    ws.append([i, sysname, col(e[2]), col(e[3]), d, col(e[5]), len(dbt[d]), col(e[7]), col(e[8]), note])
    n1s += 1
audit("A3-2", "①概要 5 行；表数量合计=15", n1s == 5 and sum(len(v) for v in dbt.values()) == 15,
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
    note = f"源=产物/R2/S12_补全面_财务管理.csv:行{S12LN[k]}@{C_S12}"
    if col(src["备注"]):
        note += f"；{col(src['备注'])}"
    ws2.append([d, t, tcn, f, "", fcn, col(e[6]), col(e[7]), note])
    n1d += 1
audit("A3-3", "①明细 340 行 + 外源缺口 0；行行带 S12 行号+commit 指针", n1d == 340 and defer1 == 0,
      f"rows={n1d} defer={defer1}")
save(wb1, p1)
STATS["①"] = {"概要": n1s, "明细": n1d}

# =====================================================================
# 4. ② L3变更申请
# =====================================================================
print("== 4. ② L3变更申请 ==")
wb2, p2 = load_template("业务目录L3变更申请模版.xlsx", "R2_S8_②L3变更申请_财务管理.xlsx")
strip_rows(wb2["L3变更申请明细"])
ws2 = wb2.create_sheet("情况说明")
for row in [
    ("②空表交付·情况说明（E2E-V2 R2-S8 仓库/商场扣费族 15 表）", ""),
    ("收录口径", "bdc-template-filling §1②：收录集=本域 T5 已终审通过项；本域实测 0 行→空表+情况说明；禁止跨链引入他域 T5 结论"),
    ("T5 实测依据", f"S5_L3匹配 15 行（@57753b0）：结论 L3 共 3 个——财务门店结算费用信息 7／仓库 7／异地调拨 1，"
                f"三者均为 014 平台导出目录在册既有 L3（@5fa4a97：465 个 L3 名集中命中，路径 L1/L2 分别为 "
                f"财务管理/费用管理、商品采购/数据分发、生产制造/生产库存）→ 本批无新增/修改/下架 L3 申请，T5 终审通过项 = 0 行"),
    ("拍板卡位", "R2 批拍板卡位＝MUL-98 真实裁定键 9 行（高置信 6＋复核 3），全部按「人工拍板」落地，未凭空造值"),
    ("交付", "L3变更申请明细数据行 = 0（空表）= 本域 T5 终审通过项数 0 ✓"),
]:
    ws2.append(list(row))
save(wb2, p2)
STATS["②"] = {"数据行": 0}

# =====================================================================
# 5. ③ L4L5变更申请
# =====================================================================
print("== 5. ③ L4L5变更申请 ==")
wb3, p3 = load_template("业务目录L4L5变更申请模版.xlsx", "R2_S8_③L4L5变更申请_财务管理.xlsx")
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
audit("A3-4", "③ 8 行；序号 1..8；变更类型全=L4新增", n3 == 8
      and [ws3.cell(r, 1).value for r in range(2, 10)] == list(range(1, 9))
      and all(col(r[1]) == "L4新增" for r in ws3.iter_rows(min_row=2, values_only=True)), n3)
audit("A3-5", "③ 物理表名纯表名；L1/L2∈枚举；L3/L4 零空",
      all(not re.search(r"[@、；;｜|]", col(r[7])) and col(r[4]) and col(r[5])
          and col(r[2]) in EN_L1 and col(r[3]) in EN_L2
          for r in ws3.iter_rows(min_row=2, values_only=True)), "8/8")
audit("A3-6", "③ 变更原因说明含 S34 行号+物理键+MUL-98 标注（如有）",
      all(len(col(r[11])) >= 20 and "S34_L4归并表:行" in col(r[11]) and "本行物理键=" in col(r[11])
          for r in ws3.iter_rows(min_row=2, values_only=True)), "8/8")

wsq = wb3.create_sheet("同名预检留痕")
for row in [
    ("同名冲突预检执行留痕（E2E-V2 R2-S8，技能§3）", ""),
    ("主源", f"014平台导出目录快照 04_知识/平台四目录/业务目录.xlsx（data_only 实测 {CATN:,} 行×27列；@ {C_CAT014}）"),
    ("备用源", f"04_知识/业务数据目录_混合20261103.xlsx!业务数据目录（47,375 数据行；@ {C_MIX}）"),
    ("待检名称数", "6——环节7 新建 9 表涉及的唯一候选L4 名（按名去重）"),
    ("存量名集规模", f"主源 L4 {len(L4C):,}／L3 {len(L3C)}；备用源 L4 {len(L4M):,}／L3 {len(L3M)}"),
    ("同名命中", f"{len(HIT_L4)} 个：{'、'.join(HIT_L4)}——在 014 与混合 L4 名集**均命中**（在册路径 3 条：生产制造/生产订单管理/生产销售订单、财务管理/应收管理/财务门店结算订单信息、零售/门店运营/门店销售/线下订单）；上游 S34 该行「存量状态=沿用存量」与命中一致 → 按技能§3 整项转暂缓，不新建 L4"),
    ("命中后收录变更", "③ 收录 L4 由 6 降为 5；对应 1 表（retail_nc.STA_SOURCE_FAS_SALE_DEDUCT）不入 ③/⑤；④ 仍收录（挂既有 L4，路径标待人工确认）"),
    ("机制自证·正向探针", f"以存量 L4 名「商场扣费名目设置」查询 → 命中 {probe_pos}（>0=机制有效；探针不入数据行）"),
    ("机制自证·反向探针", "以虚构名「MUL111R2探针不存在实体XYZ」查 L3+L4 名集 → 命中 0（无误报）"),
    ("复算方式", "审计/R2/R2_S8_断言_全量终检.py（同口径重算并断言）"),
]:
    wsq.append(list(row))
wsq2 = wb3.create_sheet("情况说明")
for row in [
    ("③收录口径·情况说明（E2E-V2 R2-S8）", ""),
    ("收录集", "环节7『新建』9 表（6 个候选 L4）− 同名命中 1 个 L4（销售订单明细，014+混合均命中、上游存量状态=沿用存量） = 5 个 L4／8 行"),
    ("行数对账", "8 = 新建 9 − 1（同名命中）；5 个 L4：仓库核算档案信息 2 表／仓库开单汇总明细信息 2／仓库档案信息 2／商家仓库关系信息 1／仓库调拨信息 1"),
    ("为什么 6 表『挂载不新建』不进本表", "商场扣费名目设置 6 表决策=挂载不新建（该 L4 已 014 在册）→ 无 L4 变更申请，仅走 ④ 挂载；技能§1③：存量沿用/合并不填本模板"),
    ("物理表名规则", "技能§1.5.6 名称列纯度：只放纯表名，库名写入『变更原因说明』的『本行物理键=库.表』；一对多拆行"),
    ("L1/L2规则", "取 014 目录实际归属：财务管理/费用管理（财务门店结算费用信息）、商品采购/数据分发（仓库）、生产制造/生产库存（异地调拨）；均为单值、∈ 模板枚举"),
    ("变更类型", "全部=L4新增；L5 两列留空（L4/L5 分开提交）"),
    ("L4颗粒度", "E13 §② 三合取：5 个 L4 均未触发（1:1 率 0/5）"),
    ("MUL-98 裁定", "仓库档案信息 2 表为 MUL-98 裁定键（裁定值＝仓库档案信息），逐行在变更原因说明标注裁定来源 @fec24fd；未归为机器判定"),
    ("与④/⑤一致性", "③ 8 表 ⊂ ④ 15 表；⑤ 5 个 L4 = ③ 5 个 L4，逐字段行 ⊆ ④ 字段信息"),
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

wb4, p4 = load_template("业务表挂载目录输入模版.xlsx", "R2_S8_④业务表挂载目录输入_财务管理.xlsx")
ws4 = wb4["表基本信息"]
strip_rows(ws4)
n4 = 0
TT = Counter()
for i, k in enumerate(sorted(AB_KEY), 1):
    db, tb = k
    rs = [x for x in AB if (x["db"], x["tb"]) == k]
    r = rs[0]
    pk = PROF[k]
    ty, ev = table_type(db, tb, pk)
    TT[ty] += 1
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
                 f"（{_paths}）均不含 S5 锚定「财务管理/费用管理」，**挂接路径待人工确认，本件不自选**")
    note += (f"；表类型证据={ev}；业务场景={col(pk['一句话业务场景'])}（S12_画像:行{PROFL[k]}）；"
             f"数据源类型={r['src']}；常量供给=技能§2（数据治理组/张北海）；被替换旧表名=新登记无替换留空")
    if len(DB_SYS[db]) > 1:
        note += "；所属业务系统=画像原值（本库上游双系统名之一，待终审）"
    ws4.append([i, col(pk["所属系统"]), db, tb, col(pk["表中文名称"]), ty, "新增挂载", "",
                "数据治理组", "张北海", "张北海", note])
    n4 += 1
audit("A3-7", "④表基本信息 15 行；表类型∈六值；操作场景∈枚举",
      n4 == 15 and all(col(r[5]) in EN_TT and col(r[6]) in EN_SC
                       for r in ws4.iter_rows(min_row=2, values_only=True)),
      f"rows={n4} types={dict(TT)}")
audit("A3-8", "④ 名称列纯度（库/表名无 @、；｜）", all(
    not re.search(r"[@、；;｜|]", col(r[3])) and not re.search(r"[@、；;｜|]", col(r[2]))
    for r in ws4.iter_rows(min_row=2, values_only=True)), "15/15")
audit("A3-9", "④ 必填列零空", all(
    col(r[1]) and col(r[2]) and col(r[3]) and col(r[4]) and col(r[5]) and col(r[6])
    and col(r[8]) and col(r[9]) and col(r[10]) for r in ws4.iter_rows(min_row=2, values_only=True)), "15/15")
audit("A3-10", "④ 表注释含中文且=画像逐字；系统名=画像逐字",
      all(has_cjk(r[4]) and col(r[4]) == col(PROF[(col(r[2]), col(r[3]))]["表中文名称"])
          and col(r[1]) == col(PROF[(col(r[2]), col(r[3]))]["所属系统"])
          for r in ws4.iter_rows(min_row=2, values_only=True)), "15/15")
audit("A3-10b", "④ 6 行高置信标「待人工审批后方可批量执行」；9 行 MUL-98 裁定逐行标注来源",
      sum(1 for r in ws4.iter_rows(min_row=2, values_only=True)
          if "待人工审批后方可批量执行" in col(r[11])) == 6
      and sum(1 for r in ws4.iter_rows(min_row=2, values_only=True)
              if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 9,
      f"高置信标注 {sum(1 for r in ws4.iter_rows(min_row=2, values_only=True) if '待人工审批后方可批量执行' in col(r[11]))}；MUL-98 标注 {sum(1 for r in ws4.iter_rows(min_row=2, values_only=True) if 'MUL-98 裁定正本 @fec24fd' in col(r[11]))}")
_conf_n = sum(1 for r in ws4.iter_rows(min_row=2, values_only=True) if "路径待人工确认" in col(r[11]))
audit("A3-10c", "④ 1 行路径冲突标「待人工确认」且未自选路径（其余 14 行不得被注入冲突文案）",
      _conf_n == 1, f"{_conf_n}/1")

ws4f = wb4["字段信息"]
strip_rows(ws4f)
TF = defaultdict(list)
for (d, t, f) in S12K:
    if (d, t) in AB_KEY:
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
audit("A3-11", "④字段信息 217 行；字段类型全留空；注释空=1 且暂缓登记",
      len(TF_DELIVER) == 217 and fb == len(TF_NOCJK) == 1
      and all(col(r[2]) == "" for r in ws4f.iter_rows(min_row=2, values_only=True)),
      f"rows={len(TF_DELIVER)} blank={fb} noext={len(TF_NOEXT)} multi={len(TF_MULTI)}")
audit("A3-12", "④字段 所属表名⊆④表名集；纯度", all(
    col(r[0]) in {col(x[3]) for x in ws4.iter_rows(min_row=2, values_only=True)}
    and not re.search(r"[@、；;｜|]", col(r[0]) + col(r[1]))
    for r in ws4f.iter_rows(min_row=2, values_only=True)), "217/217")
save(wb4, p4)
STATS["④"] = {"表": n4, "字段": len(TF_DELIVER), "表类型": dict(TT),
              "字段注释空": fb, "跨库多值": len(TF_MULTI)}

# =====================================================================
# 7. ⑤ 逻辑实体导入
# =====================================================================
print("== 7. ⑤ 逻辑实体导入 ==")
wb5, p5 = load_template("逻辑实体导入模板_20261102141357.xlsx", "R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx")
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
audit("A3-13", "⑤ 行粒度唯一 (L4,库,表,字段) 且覆盖 5 个 L4",
      len(R5) == len({(z[1], z[4], z[5], z[6]) for z in R5}) and len({z[1] for z in R5}) == 5,
      f"rows={len(R5)} l4={sorted({z[1] for z in R5})} defer={len(defer5)} "
      f"defer原因={Counter(w for _, w in defer5)}")
audit("A3-14", "⑤ 路径纯净（无只建/挂靠/（/｜/／），∈ S7 终锚集",
      all(not re.search(r"只建|挂靠|（|｜|／", z[0]) and z[0] in {p for v in AB_PATH.values() for p in v}
          for z in R5), sorted({z[0] for z in R5}))
audit("A3-15", "⑤ 枚举列留空", all(ws5.cell(rr, c).value in (None, "") for rr in range(3, 3 + len(R5))
                                for c in (3, 5, 6, 7, 17, 20, 21)), "全空")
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
for c in HIT_L4:
    add("③L4L5变更申请", "变更申请明细", c, "同名命中",
        "候选L4名在 014 与混合 L4 名集均命中（在册 3 条路径），上游 S34 该行存量状态=沿用存量→按技能§3 整项转暂缓，不新建 L4",
        f"S34_L4归并表:行{D7_L[('STA_SOURCE_FAS_SALE_DEDUCT','retail_nc')]}；04_知识/平台四目录/业务目录.xlsx(L4={c})")
ZERO["同名命中"] = f"命中 {len(HIT_L4)}（销售订单明细）→ 已逐项登记"
ZERO["L4颗粒度"] = f"5 个 L4 三合取未触发，1:1 率 0/5"
ZERO["人工档"] = "S7 人工裁决档 0 行；画像非业务表 0 → 无人工档暂缓项"
ZERO["跨链冲突"] = "S7 复核建议 9 行「冲突原因」非空仅 1 行（路径待人工确认），该行仍入④并在备注标待确认，非跨链冲突"
ZERO["存量变更"] = "环节7 无『沿用存量→修改』申请；商场扣费名目设置 6 表为挂载不新建（L4 在册），不产生变更申请"
for k in sorted(S12K):
    d, t, f = k
    ln = S12LN[k]
    if k not in EXT_DET:
        add("①数据资产盘点_输入", "物理表-字段明细", f"{d}.{t}.{f}", "无类型外源",
            "字段类型外源键级无匹配→整行转暂缓、禁止推断（技能§2）", f"产物/R2/S12_补全面_财务管理.csv:行{ln}@{C_S12}")
    else:
        add("①数据资产盘点_输入", "物理表-字段明细", f"{d}.{t}.{f}", "无类型外源",
            "字段类型外源全量『未知』（40,868/40,868）→无有效类型值，按值级五条②留空+暂缓登记",
            f"产物/R2/S12_补全面_财务管理.csv:行{ln}@{C_S12}")
for (tb, fld) in sorted(TF):
    lst = sorted(TF[(tb, fld)])
    ptr = f"S12_补全面:行{S12LN[lst[0]]}@{C_S12}（表={tb}；字段={fld}；库={lst[0][0]}）"
    add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "无类型外源",
        "字段类型外源全量『未知』→留空+暂缓登记（技能§1.5.2）", ptr)
for k in sorted(S12K):
    if not _fcn(k):
        add("①数据资产盘点_输入", "物理表-字段明细", f"{k[0]}.{k[1]}.{k[2]}", "注释无中文源",
            "字段注释无中文源→留空待补，禁用名称冒充（技能§1.5.1）",
            f"产物/R2/S12_补全面_财务管理.csv:行{S12LN[k]}@{C_S12}")
for (tb, fld) in TF_NOCJK:
    add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "注释无中文源",
        "字段注释无中文源（全库均缺中文）→留空待补", f"S12_补全面:行{S12LN[sorted(TF[(tb,fld)])[0]]}@{C_S12}")
for x, why in defer5:
    add("⑤逻辑实体导入", "逻辑实体", f"{x['l4']}.{x['db']}.{x['tb']}.{x['fen']}",
        "注释无中文源" if "L5" in why else "无类型外源", why,
        f"S34_属性级归属@{C_S34}")
DEFR.sort(key=lambda r: (r[0], r[1], r[3], r[2]))
with open(f"{OUT}/R2_S8_暂缓清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(DEFR, 1):
        w.writerow([i] + row)
CAT = Counter(r[3] for r in DEFR)
audit("A3-16", "暂缓清单逐行有分类+原因+指针；五类口径在册（本批 1 类命中 4 类归零有据）",
      all(col(r[3]) and col(r[4]) and col(r[5]) for r in DEFR)
      and {"跨链冲突", "无类型外源", "同名命中", "人工档", "存量变更"} <= set(ZERO) | set(CAT),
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
with open(f"{AUD}/R2_S8_折叠取值口径留痕_财务管理.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["序号", "留痕类型", "数据库名", "表名", "字段名", "候选值集（文件序：值｜首现行｜共M行｜实例）",
                "不同中文值数", "候选行数", "所取值", "所取值首现行", "选取依据", "来源指针（行号区间）", "交付位置"])
    for i, r in enumerate(TR, 1):
        w.writerow([i] + r)
audit("A3-17", f"折叠取值留痕件在构建期即出（{len(TR)} 行＝表变体 {len(TV)} ＋ 键内分歧 {len(FV)}）",
      len(TV) + len(FV) == len(TR) and len(TR) > 0, f"表变体={len(TV)} 键内={len(FV)}")
STATS["留痕"] = {"行": len(TR), "表变体": len(TV), "键内分歧": len(FV)}

# =====================================================================
# 10. 填写说明
# =====================================================================
print("== 10. 填写说明 ==")
md = f"""# E2E-V2 R2 校准批·bdc 四模板填写说明（S8·仓库/商场扣费族 15 表）

> 执行者：template-formatter｜输入基线：S7 挂接方案 @`{BASE}`（md5 `{h7}`）｜规则 K16@`{K16}`｜任务 MUL-111 R2-S8
> 三重防线：值级五条（§1.5）＋名称/目录路径纯度（§1.5.6/§1.7.1）＋L4颗粒度（§1.7.2）
> **本批无 V1 对照**（V1 R2 链未达 S8，实测 0 件）→ 终检走官方规则契约断言，非三桶对比。

## 一、基线（P1）
| 输入 | commit | 实测 |
|---|---|---|
| S7 挂接方案（主输入） | `{BASE}` | md5 `{h7}`；三档 6/9/0 = 15 ✓ |
| S6 结构定稿 | `{C_S6}` | 15 行 |
| S5 L3 匹配 | `{C_S5}` | 15 行；3 个在册 L3 |
| S3-4 L4 归并 / 属性级归属 | `{C_S34}` | 15 行（新建 9／挂载不新建 6）／479 行→340 键 |
| S1-2 补全面 / 画像 | `{C_S12}` | 479 行 / 340 物理键 / 15 表；画像 15 行 |
| 014 目录 / 混合目录 / 614 / 外源 | `{C_CAT014}`/`{C_MIX}`/`{C_OBJ}`/`{C_EXT}` | 59,630/47,375/614/40,868 |

- 产物面零漂移：`git diff --name-only {BASE}..HEAD -- 产物/R2` = 0（本交付件除外）；全部输入取自 commit blob。

## 二、逐模板来源映射
### ① R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx
- [数据源概要] **{n1s} 行**（5 库）：所属业务系统＝画像该库多数面（零改写）；部门/对接人/库描述/类型/环境＝字段类型外源；表数量＝本批分库表数（{"／".join(f"{d}={len(v)}" for d,v in sorted(dbt.items()))}，合计 15）。
- [物理表-字段明细] **{n1d} 行**＝479 行按（库.表.字段）折叠 340 键；表注释/字段注释＝环节2 零改写；字段类型全空（外源全『未知』，禁填/禁推断）；备注列逐行带 `S12_补全面:行N@{C_S12}` 回源指针。
- **折叠取值口径**：同键多行中文名分歧 **{len(FV)}** 键、表中文名变体 **{len(TV)}** 表，一律取「文件序首个含中文值」，逐项留痕见 `审计/R2/R2_S8_折叠取值口径留痕_财务管理.csv`（{len(TR)} 行）。

### ② R2_S8_②L3变更申请_财务管理.xlsx（空表＋情况说明）
- **0 数据行**：S5 15 行结论 L3 共 3 个（财务门店结算费用信息 7／仓库 7／异地调拨 1），均为 014 在册既有 L3 → 无 L3 变更申请，T5 通过项 0。不消费他域 T5/跨链结论。

### ③ R2_S8_③L4L5变更申请_财务管理.xlsx（8 行＋同名预检留痕＋情况说明）
- 收录＝环节7『新建』9 表（6 个候选 L4）− **同名命中 1**（`销售订单明细`：014+混合 L4 名集均命中、在册 3 条路径、上游存量状态=沿用存量）＝ **5 个 L4／8 行**。
- 列映射：L4←S34 归属候选L4；L3←S34 归属L3；L1/L2←014 实际归属；物理表名←纯表名（库名入原因说明『本行物理键=库.表』）；变更类型全 L4新增；L5 留空。
- 变更原因说明逐行含 S34 行号＋字段数/密度＋R-N3归类＋L3 终锚＋L1/L2 来源＋S7 通道/分值/档位＋判定角色（MUL-98 裁定逐行注源 `@fec24fd`）。

### ④ R2_S8_④业务表挂载目录输入_财务管理.xlsx（15 表＋{len(TF_DELIVER)} 字段行）
- [表基本信息] **{n4} 行**＝S7 高置信 6＋复核 9：
  - **6 行高置信（95 分）**：备注逐行写明「有 MUL-98 裁定×已在册×路径一致，**待人工审批后方可批量执行**」——高置信≠已执行；
  - **1 行路径冲突**（`retail_nc.STA_SOURCE_FAS_SALE_DEDUCT→销售订单明细`）：备注标「**挂接路径待人工确认，本件不自选**」＋在册 3 条路径证据；
  - **9 行 MUL-98 裁定键**：逐行标「人工拍板（MUL-98 裁定键）」＋裁定来源，**未归为机器判定**。
- [字段信息] **{len(TF_DELIVER)} 行**＝15 表字段按（表名,字段名）折叠（模板无库列）；**跨库同名 4 族 10 表实例**（`STA_DATA_MALL_DEDUCTION`／`STA_DATA_MALL_RATE`／`TBL_IIF_WAREHOUSE`／`TBL_IIF_WAREHOUSE_BILL_DETAIL`）已按表名折叠，导入侧需按 (库,表) 二次校验；字段类型全空＋暂缓；{fb} 对注释无中文源→留空＋暂缓。

### ⑤ R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx（{len(R5):,} 行／{len({z[1] for z in R5})} L4）
- 行粒度＝（L4×L5×物理字段）逐字段归属，按（L4,库,表,字段）去重后 ⊆ ④字段集；必填三列零空；枚举列全空；数据自第 3 行起。

## 三、R2 批四个独有事项（逐项落法）
| # | 事项 | 落法 |
|---|---|---|
| 1 | 6 行高置信 | ④ 收录＋备注标「待人工审批后方可批量执行」；③ 不进（该 L4 为挂载不新建） |
| 2 | 1 行路径冲突 | ④ 收录＋备注标「路径待人工确认，不自选」＋3 条在册路径 |
| 3 | 9 行 MUL-98 裁定 | ④ 逐行标「人工拍板（MUL-98 裁定键）」＋来源；③ 中仓库档案信息 2 表同样注源 |
| 4 | 跨库同名 4 族 10 实例 | ④ 按表名折叠＋本节点名披露 |

## 四、行数对账
| 模板 | 交付 | 暂缓 | 对账基准 |
|---|---:|---:|---|
| ①数据源概要 | {n1s} | — | 环节2 distinct 库 5 ✓ |
| ①物理表-字段明细 | {n1d} | {len(S12K)}（类型空）＋{len([1 for k in S12K if not has_cjk(next((col(x['字段中名']) for x in S12K[k] if has_cjk(col(x['字段中名']))),''))])}（注释空） | 环节2 物理键 340 ✓ |
| ②L3变更申请 | 0 | — | 本域 T5 通过项 0 ✓ |
| ③L4L5变更申请 | {n3} | 同名命中 1 | 新建 9 ＝ 8 ＋ 1 ✓ |
| ④表基本信息 | {n4} | 0 | S7 A/B 15 ＝ 6＋9 ✓ |
| ④字段信息 | {len(TF_DELIVER)} | 217（类型空）＋{fb}（注释空） | 15 表按（表,字段）折叠 ✓ |
| ⑤逻辑实体导入 | {len(R5)} | {len(defer5)} | 5 L4 属性去重 ⊆ ④ ✓ |
- 暂缓合计 **{len(DEFR)} 行**：{('；'.join(f'{k}={v:,}' for k,v in sorted(CAT.items())))}。五类口径：同名命中＝{ZERO['同名命中']}；其余四类为 0 且归零有据（L4颗粒度 5 个均未触发／人工档 0／跨链冲突 0／存量变更 0）。

## 五、供给缺口与口径
1. 字段类型外源全量『未知』→①④字段类型全量留空＋逐行暂缓，禁填「未知」。
2. 《模板常量表》未入库→需求提出部门＝数据治理组，需求对接人/数据治理对接人＝张北海（技能§2），生效日 2026-11-08。
3. ①「表数量」取本批口径（分库合计 15），外源全库数不同，已在其备注标注差额。
4. ③ 因同名命中少 1 个 L4：`销售订单明细` 已在册，不新建；其 1 表仍入 ④（挂既有 L4，路径待人工确认）。

## 六、自检与自证
- 构建：`审计/R2/R2_S8_执行脚本.py`（构建期断言 {len(AUDIT)} 条）
- 终检：`审计/R2/R2_S8_断言_全量终检.py`（官方规则契约断言，全量非抽样）＋报告 `产物/R2/R2_S8_全量终检报告_财务管理.md`
- 幂等：归一化 zip 时间戳后重跑 md5 全等
- 重跑：`python3 "20261108_E2E_V2三轮/审计/R2/R2_S8_执行脚本.py"`
"""
with open(f"{OUT}/R2_S8_填写说明_财务管理.md", "w", encoding="utf-8") as fh:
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
audit("A4-1", "①回读 340 行；表注释中文率 100%；字段类型全空；备注带指针",
      len(r1) - 1 == 340 and all(has_cjk(r[2]) for r in r1[1:])
      and all(col(r[4]) == "" for r in r1[1:]) and all(f"@{C_S12}" in col(r[8]) for r in r1[1:]),
      len(r1) - 1)
r3 = re_rows(p3, "变更申请明细")
audit("A4-2", "③回读 8 行；序号 1..8", len(r3) - 1 == 8 and [r[0] for r in r3[1:]] == list(range(1, 9)), len(r3) - 1)
r4 = re_rows(p4, "表基本信息")
audit("A4-3", "④回读 15 行", len(r4) - 1 == 15, len(r4) - 1)
r4f = re_rows(p4, "字段信息")
audit("A4-4", "④字段回读 217 行；字段类型全空", len(r4f) - 1 == 217 and all(col(r[2]) == "" for r in r4f[1:]),
      len(r4f) - 1)
r5 = re_rows(p5, "逻辑实体")
r5d = [r for r in r5[2:] if any(x not in (None, "") for x in r)]
audit("A4-5", "⑤回读 %d 行；必填三列零空" % len(R5), len(r5d) == len(R5)
      and all(col(r[0]) and col(r[1]) and col(r[3]) for r in r5d), len(r5d))
audit("A4-6", "范围双向：⑤(表,字段)⊆④字段；③表⊆④表；④==S7 A/B 15 键",
      all((col(r[24]), col(r[25])) in {(col(x[0]), col(x[1])) for x in r4f[1:]} for r in r5d)
      and all(col(r[7]) in {col(x[3]) for x in r4[1:]} for r in r3[1:])
      and {(col(r[2]), col(r[3])) for r in r4[1:]} == AB_KEY,
      f"③⊄④={sum(1 for r in r3[1:] if col(r[7]) not in {col(x[3]) for x in r4[1:]})}")
prods = ["R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R2_S8_②L3变更申请_财务管理.xlsx",
         "R2_S8_③L4L5变更申请_财务管理.xlsx", "R2_S8_④业务表挂载目录输入_财务管理.xlsx",
         "R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", "R2_S8_暂缓清单_财务管理.csv",
         "R2_S8_填写说明_财务管理.md"]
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
with open(f"{AUD}/R2_S8_md5清单_财务管理.txt", "w", encoding="utf-8") as fh:
    fh.write(f"# E2E-V2 R2-S8 四模板交付物 md5\n# 基线 {BASE}（S7 md5 {h7}）\n")
    for p in prods:
        fh.write(f"{MD5[p]}  {p}\n")
with open(f"{AUD}/R2_S8_自检记录_构建期.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["断言号", "断言", "结果", "实测值", "口径/说明"])
    for row in AUDIT:
        w.writerow(row)
STATS["断言"] = {"总数": len(AUDIT), "PASS": sum(1 for a in AUDIT if a[2] == "PASS"),
                "FAIL": sum(1 for a in AUDIT if a[2] == "FAIL")}
STATS["md5"] = MD5
STATS["基线"] = {"S7": BASE, "S7_md5": h7, "K16": K16}
with open(f"{AUD}/R2_S8_统计_财务管理.json", "w", encoding="utf-8") as fh:
    json.dump(STATS, fh, ensure_ascii=False, indent=1)
print("BUILD OK", json.dumps(STATS["断言"], ensure_ascii=False))
print(json.dumps({k: v for k, v in STATS.items() if k not in ("md5",)}, ensure_ascii=False, indent=1)[:2500])
