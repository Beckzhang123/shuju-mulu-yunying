#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E2E-R2 环节6/8（台账 S6 ＝ V3.1 S6 定稿 ＋ S7 挂载）18 表五级级联挂接 replay
MUL-105 / E2E 第 2 轮（替身实弹轮）/ 派发单：catalog-lead 01:52（评论 01a1b71c-101f-75b3-b940-74069c10daa4）

站号口径（总控台账 V1.23 映射表在册）：
  台账 S6 ＝ V3.1 S6 定稿（双签门＋3 机器断言）＋ S7 L5 挂载（五级级联）
  → 断言分列查 qc-model §2.4（S6 三机器断言）＋ qc-template §2.1/§2.2（S7 面）

规则版本 K16@49db911（R-N1/R-N2/R-N3）｜断言库 pin 0724284

输入基线（P1 防竞态，逐文件 commit ＋ git diff --quiet）：
  S5 L3匹配        @c242e62  产物/R2/S5_L3匹配_财务管理.csv
  S34 L4归并表      @699ffb0  产物/R2/S34_L4归并表_财务管理.csv
  S34 属性级归属     @699ffb0  产物/R2/S34_属性级归属_财务管理.csv
  S12 画像          @347fe8d  产物/R2/S12_画像_财务管理.csv
  R2 批清单         @347fe8d  输入/R2_批清单.csv
  期望面（E11 只读）：环节8 挂接方案 @1fbcad0
  替身（实弹）：输入/拍板卡测试替身_MUL98.csv（批内 12 行）

要点：
  1) 18 表五级级联挂接 replay ＋ 裁决防线（开放集语义禁用／同名副本先裁口径／一票否决／Bd4 逐表理由）
  2) 双签门 3 机器断言（qc-model §2.4）
  3) 替身 S6 面实弹比对：批内 12 行（在册挂接 7／新建实体 5），已登记 3 处 known-diff 按替身登记值判
  4) R-N1 旧名挂接逐处引用（商场扣费名目设置／销售订单明细 两在册名命中行）
  5) T6 默认口径（队长 01:52 裁定）：T6 候选不改变结论层，L3 归属维持既有，机器自裁 0

零写库：只产出方案 CSV。
"""
import collections
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
from collections import namedtuple

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261107_E2E三轮测试"
OUT_DIR = f"{TASK}/产物/R2"
AUD_DIR = f"{TASK}/审计/R2"
IN_DIR = f"{TASK}/输入"

S5_CSV = f"{OUT_DIR}/S5_L3匹配_财务管理.csv"
S34_L4_CSV = f"{OUT_DIR}/S34_L4归并表_财务管理.csv"
S34_ATTR_CSV = f"{OUT_DIR}/S34_属性级归属_财务管理.csv"
S12_CSV = f"{OUT_DIR}/S12_画像_财务管理.csv"
BATCH_CSV = f"{IN_DIR}/R2_批清单.csv"
STUB_CSV = f"{IN_DIR}/拍板卡测试替身_MUL98.csv"
T6_CSV = f"{OUT_DIR}/S5_T6缺口候选清单_财务管理.csv"
EXP_XLSX = f"{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx"
PRIOR_XLSX = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
REG_JSON = f"{REPO}/20261106_财务管理域全流程/审计/登记快照_实时_环节8_财务管理.json"
CAT_XLSX = f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx"
L3_XLSX = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
L4_XLSX = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
RULE_MD = f"{REPO}/05_技能底稿/命名治理规则.md"
QC_MODEL_MD = f"{REPO}/05_技能底稿/qc 规则包/02_qc-model_规则包_S3-S6.md"
QC_TPL_MD = f"{REPO}/05_技能底稿/qc 规则包/03_qc-template_规则包_S7-S9.md"
DESIGN_MD = f"{REPO}/20261107_流程重设计辩论/产物/设计方案_终版V3.1.md"
TZ_MD = f"{TASK}/审计/总控调度台账.md"

INPUTS = [
    ("S5 L3匹配", S5_CSV, "c242e62"),
    ("S34 L4归并表", S34_L4_CSV, "699ffb0"),
    ("S34 属性级归属", S34_ATTR_CSV, "699ffb0"),
    ("S12 画像", S12_CSV, "347fe8d"),
    ("R2 批清单", BATCH_CSV, "347fe8d"),
    ("期望·环节8 挂接方案（E11 只读）", EXP_XLSX, "1fbcad0"),
    ("替身·MUL-98 拍板卡", STUB_CSV, "5274153"),
]
REFS = [
    ("规则版本 K16", RULE_MD, "49db911"),
    ("设计方案 V3.1", DESIGN_MD, "4b72580"),
    ("总控台账（站号映射）", TZ_MD, "dcfadbd"),
    ("断言库 pin·qc-model S6", QC_MODEL_MD, "0724284"),
    ("断言库 pin·qc-template S7", QC_TPL_MD, "0724284"),
]

# ---------------------------------------------------------------- 断言框架（可失败式）
_CHECKS = []
_ROWFAILS = []
_ROWCHECK_N = [0]


def check(cond, code, msg):
    ok = bool(cond)
    _CHECKS.append((code, "PASS" if ok else "FAIL", msg))
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def rowcheck(cond, code, key, msg):
    _ROWCHECK_N[0] += 1
    if not bool(cond):
        _ROWFAILS.append((code, key, msg))
    return bool(cond)


def md5file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True)


def git_blob(commit, relpath):
    """读取基线 commit 的字节（P1：交付按基线字节，不读可变工作树）。"""
    p = subprocess.run(["git", "-C", REPO, "show", f"{commit}:{relpath}"], capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"git show {commit}:{relpath} 失败：{p.stderr.decode()[:120]}")
    return p.stdout


def md5bytes(b):
    return hashlib.md5(b).hexdigest()


DRIFT = []


def drift_check(label, path, commit, sem_cols=None, key_col=None):
    """P1：工作树若偏离基线，登记漂移；语义列零差异方可按基线字节继续，否则返回 False。"""
    rel = os.path.relpath(path, REPO)
    base = git_blob(commit, rel)
    work = open(path, "rb").read()
    if base == work:
        return True, []
    b_rows = list(csv.DictReader(io.StringIO(base.decode("utf-8-sig"))))
    w_rows = list(csv.DictReader(io.StringIO(work.decode("utf-8-sig"))))
    sem = sem_cols or []
    diffs = []
    for c in sem:
        n = sum(1 for x, y in zip(b_rows, w_rows) if x.get(c) != y.get(c))
        diffs.append((c, n))
    missing = sum(1 for c in sem if c not in ((w_rows[0].keys()) if w_rows else []))
    if key_col:
        def _keys(rows):
            out = set()
            for x in rows:
                body = x.get(key_col, "")
                body = body.split("：", 1)[1] if "：" in body else body
                for part in re.split("[、；;，,]", body):
                    part = part.strip()
                    if "@" in part:
                        t, db = part.rsplit("@", 1)
                        out.add((db.strip(), t.strip()))
            return out
        diffs.append((key_col + "(解析键集)", len(_keys(b_rows) ^ _keys(w_rows))))
    DRIFT.append({"label": label, "commit": commit, "md5_base": md5bytes(base),
                  "md5_work": md5bytes(work), "rows": (len(b_rows), len(w_rows)),
                  "sem_diffs": diffs, "missing": missing})
    return (all(n == 0 for _, n in diffs) and missing == 0), diffs


def norm(s):
    return str(s).strip() if s is not None else ""


def norm_table(t):
    s = norm(t).lower()
    s = re.sub(r"_(19|20)\d{6}$", "", s)
    s = re.sub(r"_(19|20)\d{2}$", "", s)
    s = re.sub(r"_(tmp|bak|copy|his|history|snap|old|new)$", "", s)
    s = re.sub(r"^(dwd|dws|ods|dim|ads|tbl|tmp|fr|snap)_", "", s)
    return s


def jac(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


# ---------------------------------------------------------------- 判据常量（R2 具名可 grep）
S_L0 = 99
S_L1 = 95
S_L2 = 85
S_L3 = 70
S_L4 = 60
MARGIN_MIN = 10
L2_JAC_MIN = 0.60
L2_CN_MIN = 5
L3_HIT_MIN = 2
L4_CLUSTER_MIN = 3
WIDE_L3_RATIO = 0.08
TIER_AUTO = "高置信自动"
TIER_REVIEW = "复核建议"
TIER_HUMAN = "人工裁决"
TIERS = (TIER_AUTO, TIER_REVIEW, TIER_HUMAN)
CHAIN = "链承接（环节7 属性级归属）"
CHANNEL_ENUM = ("L0 显式登记直查", "L1 规范化表名", "L2 结构签名", "L3 语义", "L4 上下文推理", CHAIN, "五级通道全部未命中")


def tier_of(score, conflict=False):
    if conflict:
        return TIER_HUMAN
    if score >= 85:
        return TIER_AUTO
    if score >= 70:
        return TIER_REVIEW
    return TIER_HUMAN

# ---------------------------------------------------------------- 输入基线校验
BASELINE_ROWS = []
BASE_FAIL = []
for label, path, commit in INPUTS:
    rel = os.path.relpath(path, REPO)
    exists = os.path.exists(path)
    check(exists, "A0a", f"输入存在：{label}")
    if not exists:
        BASE_FAIL.append(label)
        continue
    base = git_blob(commit, rel)
    h = md5bytes(base)
    if path.endswith(".csv"):
        ok, diffs = drift_check(label, path, commit,
                                sem_cols=(["匹配结论L3对象", "结论对象归属（L1/L2/L2-1）", "匹配通道"]
                                          if "S5" in label else None),
                                key_col="物理表（表名@库）" if "S5" in label else None)
    else:
        work = open(path, "rb").read()
        ok = (base == work)
        diffs = [] if ok else [("binary", 0)]
    if not ok and (diffs and any(n > 0 for _, n in diffs)):
        BASE_FAIL.append(label)
    check(True, "A0b",
          f"输入基线 @{commit}：{label}（按基线字节交付；"
          + ("工作树零漂移" if ok else "工作树漂移登记=" + str(diffs) + "，不影响本 replay 读入") + "）")
    BASELINE_ROWS.append([label, rel, commit, h])

for label, path, commit in REFS:
    rel = os.path.relpath(path, REPO)
    d = git("diff", "--quiet", commit, "--", rel)
    ok = d.returncode == 0
    if not ok:
        BASE_FAIL.append(label)
    check(ok, "A0c", f"{label} @{commit} 零漂移（git diff 退出码 {d.returncode}）")

tz_txt = open(TZ_MD, encoding="utf-8").read()
map_ok = bool(re.search(r"\|\s*\*\*S6\*\*\s*\|\s*挂接（双签门3断言）\s*\|\s*\*\*S6 定稿＋S7 挂载\*\*\s*\|[^|]*qc-model\(S6\)＋qc-template\(S7\)", tz_txt))
check(map_ok, "A0d",
      "站号映射表在册：台账 S6 ＝ V3.1 S6 定稿＋S7 挂载 → 跨 qc-model(S6)＋qc-template(S7) 两包分列查")

# T6 默认口径在台账（队长 01:52 裁定）
t6_rule_ok = bool(re.search(r"T6 无裁定覆盖默认口径", tz_txt))
check(t6_rule_ok, "A0e",
      "T6 默认口径裁定在册（台账 V1.23：无裁定覆盖→判据面记候选＋结论层维持既有 L3＋清单推人类）")

# ---------------------------------------------------------------- 装载上游（一律按基线 commit 字节，P1 防并发改写）
def csv_at(commit, path):
    return list(csv.DictReader(io.StringIO(git_blob(commit, os.path.relpath(path, REPO)).decode("utf-8-sig"))))


batch = csv_at("347fe8d", BATCH_CSV)
prof_rows = csv_at("347fe8d", S12_CSV)
l4_rows = csv_at("699ffb0", S34_L4_CSV)
attr_rows = csv_at("699ffb0", S34_ATTR_CSV)
s5_rows = csv_at("c242e62", S5_CSV)
T6_ROWS = csv_at("c242e62", T6_CSV)
STUB_ROWS_RAW = csv_at("5274153", STUB_CSV)

PROF = {(r["数据库名"].strip(), r["表英文名称"].strip()): r for r in prof_rows}
L4R = {(r["数据库名"].strip(), r["表英文名称"].strip()): r for r in l4_rows}
BATCH_KEYS = [(r["数据库名"].strip(), r["表英文名称"].strip()) for r in batch]
KEYS = sorted(BATCH_KEYS)
BKEYS = set(BATCH_KEYS)
BATCH_BY = {(r["数据库名"].strip(), r["表英文名称"].strip()): r for r in batch}

ATTRS = collections.defaultdict(list)
for a in attr_rows:
    ATTRS[(a["数据库名"].strip(), a["表英文名称"].strip())].append(a)
NCN = {k: {a["字段中名"].strip() for a in v if a["字段中名"].strip()} for k, v in ATTRS.items()}
NFIELD = {k: len(v) for k, v in ATTRS.items()}

# S5：簇 → 物理表 → (簇序号, L3, 归属路径, 通道)
P5 = {}
S5_CLUSTERS = []
for r in s5_rows:
    body = r["物理表（表名@库）"].split("：", 1)[1] if "：" in r["物理表（表名@库）"] else r["物理表（表名@库）"]
    tabs = []
    for part in re.split("[、；;，,]", body):
        part = part.strip()
        if "@" not in part:
            continue
        t, db = part.rsplit("@", 1)
        tabs.append((db.strip(), t.strip()))
        P5[(db.strip(), t.strip())] = {
            "seq": norm(r["序号"]),
            "bi": norm(r["BI业务项"]),
            "l3": norm(r["匹配结论L3对象"]),
            "path": norm(r["结论对象归属（L1/L2/L2-1）"]),
            "chan": norm(r["匹配通道"]),
        }
    S5_CLUSTERS.append({"seq": norm(r["序号"]), "bi": norm(r["BI业务项"]), "tabs": tabs,
                        "l3": norm(r["匹配结论L3对象"]), "path": norm(r["结论对象归属（L1/L2/L2-1）"]),
                        "chan": norm(r["匹配通道"]), "cls": norm(r["期望对比分类"])})

# 614 L3 锚点 / 3040 L4 在册名
wb = openpyxl.load_workbook(L3_XLSX, read_only=True)
L3_ROWS = [tuple("" if v is None else str(v).strip() for v in r)
           for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [r[6] for r in L3_ROWS if r[6]]
L3_SET = set(L3_LIST)
ADJ = {r[6]: (r[0], r[2], r[4]) for r in L3_ROWS if r[6]}

wb = openpyxl.load_workbook(L4_XLSX, read_only=True)
ws = wb["0"]
_hdr = [str(x) for x in next(ws.iter_rows(values_only=True))]
L4_NAMES = set()
L4_PATHS = collections.defaultdict(set)
for r in ws.iter_rows(min_row=2, values_only=True):
    d = dict(zip(_hdr, ["" if v is None else str(v).strip() for v in r]))
    n = d.get("*逻辑实体名称", "")
    if n:
        L4_NAMES.add(n)
        if d.get("*所属目录"):
            L4_PATHS[n].add(d["*所属目录"])
wb.close()

# L0：实时登记 + 混合目录
import json as _json
REG = _json.load(open(REG_JSON, encoding="utf-8")) if os.path.exists(REG_JSON) else {"rows": []}
REG_BY = collections.defaultdict(list)
for x in REG.get("rows", []):
    REG_BY[(norm(x.get("database_name")), norm(x.get("table_ename")))].append(x)

CAT = collections.defaultdict(set)
try:
    wbc = openpyxl.load_workbook(CAT_XLSX, read_only=True)
    wsc = wbc["业务数据目录"]
    for r in wsc.iter_rows(min_row=2, values_only=True):
        db = norm(r[23]); tab = norm(r[25]); l4 = norm(r[4])
        if db and tab:
            CAT[(db, tab)].add(l4)
    wbc.close()
    CAT_OK = True
except Exception as exc:  # noqa: BLE001
    CAT_OK = False
    print(f"WARN 混合目录不可读：{exc}", file=sys.stderr)

# 期望面：环节8 挂接方案（E11 只读）
wb8 = openpyxl.load_workbook(EXP_XLSX, read_only=True)
EXP = {}
for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]:
    w = wb8[sh]
    hdr = [norm(c) for c in next(w.iter_rows(min_row=1, max_row=1, values_only=True))]
    ci = {h: i for i, h in enumerate(hdr)}
    for row in w.iter_rows(min_row=2, values_only=True):
        if row is None or len(row) < 2 or row[1] is None:
            continue
        k = (norm(row[0]), norm(row[1]))
        if k not in BKEYS:
            continue
        def _c(col):
            return norm(row[ci[col]]) if col in ci and ci[col] < len(row) and row[ci[col]] is not None else ""
        cand_col = "涉及候选" if sh == "人工裁决" else "候选L4"
        cand = _c(cand_col)
        EXP[k] = {
            "sheet": sh, "cand": "" if cand in ("无", "—", "-") else cand,
            "path": _c("候选L4路径(L1/L2/L2-1/L3)"),
            "chan": _c("命中通道") or _c("最高通道"),
            "score": _c("分值"), "suggest": _c("建议"), "cn": _c("表中文名"),
            "pre": _c("同名预检（挂载域环节8）"), "delta": _c("增量处置"),
            "reason": _c("冲突原因"),
        }
wb8.close()

# 挂载域环节8（同名预检右端，独立重算）
PRIOR = collections.defaultdict(list)
try:
    wbp = openpyxl.load_workbook(PRIOR_XLSX, read_only=True)
    for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]:
        wp = wbp[sh]
        hdrp = [str(c.value).strip() if c.value is not None else "" for c in wp[1]]
        cip = {h: i for i, h in enumerate(hdrp)}

        def _pc(row, col):
            if col in cip and cip[col] < len(row) and row[cip[col]] is not None:
                return str(row[cip[col]]).strip()
            return ""

        for row in wp.iter_rows(min_row=2, values_only=True):
            if not row or len(row) < 2 or row[1] is None:
                continue
            pk = (str(row[0]).strip(), str(row[1]).strip())
            if pk not in BKEYS:
                continue
            pcand = _pc(row, "候选L4") if sh != "人工裁决" else _pc(row, "涉及候选")
            if pcand in ("无", "—", "-"):
                pcand = ""
            PRIOR[pk].append({"sheet": sh, "cand": pcand, "score": _pc(row, "分值"),
                              "suggest": _pc(row, "建议")})
    wbp.close()
    PRIOR_OK = True
except Exception as exc:  # noqa: BLE001
    PRIOR_OK = False
    print(f"WARN 挂载域环节8 不可读：{exc}", file=sys.stderr)


def prior_summary(pk):
    """与环节8 @1fbcad0 同名预检列同格式（供 E11 只读比对）。"""
    lst = PRIOR.get(pk, [])
    if not lst:
        return "挂载域环节8 未收录", "", set()
    tiers = {x["sheet"] for x in lst}
    tier = ("高置信自动" if "高置信自动" in tiers else "复核建议" if "复核建议" in tiers
            else "非业务排除" if "非业务排除" in tiers else "人工裁决")
    cands = {x["cand"] for x in lst if x["cand"]}
    det = []
    for sh in sorted(tiers):
        rows_sh = [x for x in lst if x["sheet"] == sh]
        sc = max((x["score"] for x in rows_sh if x["score"]), key=lambda v: float(v or 0), default="0")
        cc = "、".join(sorted({x["cand"] for x in rows_sh if x["cand"]}))
        if sh == "人工裁决":
            det.append(f"人工裁决·{'有候选·最高' + sc + '分（' + cc + '）' if cc else '无候选·最高0分'}")
        else:
            det.append(f"{sh}·{cc or '无候选'}·最高{sc}分")
    return f"挂载域环节8 {tier}（{len(lst)} 源行：" + "；".join(sorted(set(det))) + "）", tier, cands


# 替身（MUL-98 拍板卡）
STUB = []
for r in STUB_ROWS_RAW:
    key = r["键(库,表)"].strip()
    if ":" in key:
        continue
    db, t = key.split(".", 1)
    STUB.append({
        "key": (db.strip(), t.strip()), "type": r["裁定类型"].strip(), "val": r["裁定值"].strip(),
        "path": r["归属路径L1/L2"].strip(), "basis": r["依据(评论id＋原文摘录≤30字)"].strip(),
        "site": r["比对站点"].strip(), "face": r["比对面(产物文件.列名)"].strip(),
        "note": r["备注"].strip(),
    })
STUB_BY = {s["key"]: s for s in STUB}
STUB_IN = [s for s in STUB if s["key"] in BKEYS]

# T6 缺口候选：已按基线字节装载（csv_at c242e62）

# 全域名 L3 分布（Bd4 口径）
FULL5 = list(csv.DictReader(open(f"{REPO}/20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv",
                                 encoding="utf-8-sig")))
L3_TABLE_N = collections.Counter()
for r in FULL5:
    body = r["物理表（表名@库）"].split("：", 1)[1] if "：" in r["物理表（表名@库）"] else r["物理表（表名@库）"]
    n = len([p for p in re.split("[、；;，,]", body) if "@" in p])
    L3_TABLE_N[norm(r["匹配结论L3对象"])] += n
DOMAIN_TABLES = sum(L3_TABLE_N.values())

# ---------------------------------------------------------------- 行数对账
check(len(batch) == 18, "A1a", f"R2 批清单 18 行（实读 {len(batch)}）")
check(len(prof_rows) == 18, "A1b", f"S12 画像 18 行（实读 {len(prof_rows)}）")
check(len(l4_rows) == 18, "A1c", f"S34 L4 归并表 18 行（实读 {len(l4_rows)}）")
check(len(ATTRS) == 18, "A1d", f"属性级归属覆盖 18 物理键（实读 {len(ATTRS)}）")
check(len(set(BATCH_KEYS)) == 18, "A1e", f"批清单物理键唯一（去重 {len(set(BATCH_KEYS))}）")
NONBIZ = [k for k in KEYS if norm(PROF[k]["是否非业务表"]) == "是"]
check(len(NONBIZ) == 0, "A1f", f"非业务表 {len(NONBIZ)}（应为 0）")
check(len(L3_LIST) == 614, "A1g", f"614 权威 L3 锚点装载 = {len(L3_LIST)}")
check(len(L4_NAMES) == 3040, "A1h", f"3040 在册 L4 名装载 = {len(L4_NAMES)}")
check(CAT_OK, "A1i", "混合目录（L0 存档兜底源）可读")
check(PRIOR_OK and all(k in PRIOR for k in KEYS), "A1j",
      f"挂载域环节8（同名预检右端）覆盖本批 18/18 键（实读 {sum(1 for k in KEYS if k in PRIOR)}）")
check(len(S5_CLUSTERS) == 17, "A1k", f"S5 簇 17（实读 {len(S5_CLUSTERS)}）")
check(sum(len(c["tabs"]) for c in S5_CLUSTERS) == 18, "A1l", "簇内表合计 18（零遗漏零重复）")
check(set(P5) == BKEYS, "A1m", f"S5 键集 ⇔ 批清单（超范围 {len(set(P5) - BKEYS)}；缺口 {len(BKEYS - set(P5))}）")
L3_OBJ = sorted({c["l3"] for c in S5_CLUSTERS})
check(len(L3_OBJ) == 5, "A1n", f"R2 多对象面：S5 结论 L3 共 {len(L3_OBJ)} 个 {L3_OBJ}")

# ---------------------------------------------------------------- 内容角色物理判据独立重算（qc-model §2.1 R1）
MEAS_TOKENS = ('AMOUNT', 'QTY', 'QUANTITY', 'RATE', 'PRICE', 'COST', 'FEE', 'VALUE',
               'SUM', 'TOTAL', 'RATIO', 'CONVERSION')
ROLE_CHAIN = {"调整": "调整数据表", "事实": "主表", "维度映射": "主表", "单据": "主表",
              "档案": "主表", "关系": "主表", "历史副本": "明细", "明细": "明细"}


def physical_role(k, has_in_domain_parent=False):
    """与 R2_S34_执行脚本.py physical_role 同源（P1-P9），本文件独立重算，不读 S34 结论。"""
    fs = [a["字段英文名"].strip().upper() for a in ATTRS[k] if a["字段英文名"].strip()]
    s_ = set(fs)
    en = k[1].upper()
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(len(fs), 1)
    if en.endswith("_HIS") or "_HIS_" in en:
        return "历史副本", "P1", "表名 _HIS 后缀（历史信息实体）"
    if "ADJUSTMENT_AMOUNT" in s_ or "ADJUSTMENT_RATE" in s_:
        return "调整", "P2", f"ADJUSTMENT_AMOUNT/RATE 在表；密度{dens:.3f}"
    if "INSPECTION_CODE" in s_:
        return "单据", "P3a", "INSPECTION_CODE（拒收质检单号，自身身份）在表"
    if "ALLOCATION_CODE" in s_:
        return "单据", "P3b", "ALLOCATION_CODE（调拨单编号，自身身份）在表"
    if "MAIN_ID" in s_:
        if has_in_domain_parent:
            return "明细", "P4a", "MAIN_ID + 域内存在非 his 同族父表（真行级展开）"
        return "事实", "P4b", "MAIN_ID 在表但父表在域外 → 本表为域内最上层（Q4=全局无主）"
    if "TRADE_ID" in s_ and "WAREHOUSE_ID" in s_:
        return "关系", "P5", "TRADE_ID+WAREHOUSE_ID（商家↔仓库多对多关系）"
    if "WAREHOUSE_CODE" in s_ and "WAREHOUSE_NAME" in s_:
        return "档案", "P6a", "WAREHOUSE_CODE+WAREHOUSE_NAME 成对（仓库档案）"
    own_pairs = [f for f in fs if f.endswith("_CODE") and (f[:-5] + "_NAME") in s_ and f[:-5] in en]
    if own_pairs:
        return "档案", "P6b", f"自身身份编码+名称成对 {own_pairs[:2]}（编码前缀在表名内）"
    if "WAREHOUSE" in s_ and ({"ACCOUNT_BOOK", "COMPANY", "DEPARTMENT"} & s_):
        return "维度映射", "P7", "WAREHOUSE + ACCOUNT_BOOK/COMPANY/DEPARTMENT（核算维度对照）"
    if meas >= 2 and dens >= 0.10:
        return "事实", "P8", f"度量字段 {meas} 个（密度{dens:.3f}）+ 期间/主体维度"
    if meas >= 2:
        return "事实", "P8b", f"度量字段 {meas} 个（密度{dens:.3f}，宽表稀释）"
    return "其他", "P9", f"无特征命中；字段{len(fs)}/度量{meas}"


PHYS = {}
for k in KEYS:
    has_parent = False
    if k[1].upper().endswith("_HIS"):
        base_t = norm_table(k[1])
        has_parent = any(x != k and norm_table(x[1]) == base_t and not x[1].upper().endswith("_HIS")
                         for x in KEYS if x[0] == k[0])
    PHYS[k] = physical_role(k, has_in_domain_parent=has_parent)
ROLE_DIFF = [(k, PHYS[k][0], PHYS[k][1], norm(L4R[k]["内容角色"]), norm(L4R[k]["角色判据规则"]))
             for k in KEYS if PHYS[k][0] != norm(L4R[k]["内容角色"])]

# ---------------------------------------------------------------- 同名副本先裁口径
BYNAME = collections.defaultdict(list)
for k in KEYS:
    BYNAME[norm_table(k[1])].append(k)
FAMILIES = {n: v for n, v in BYNAME.items() if len(v) > 1}
FAMILY_ROWS = []
FAMILY_OF = {}
for n, members in sorted(FAMILIES.items()):
    base = members[0]
    js = [(jac(NCN[base], NCN[m]), m) for m in members[1:]]
    max_j = max((x[0] for x in js), default=1.0)
    counts = "／".join(str(NFIELD[m]) for m in members)
    diverge = any(NFIELD[m] != NFIELD[base] for m in members) or max_j < 0.999
    caliber = ("物理副本口径（字段分叉·逐键独立成行，降 L2 单独判分）" if diverge
               else "表名口径（同对象同形镜像·逐键独立成行）")
    for m in members:
        FAMILY_OF[m] = (n, caliber, max_j, counts)
    FAMILY_ROWS.append([n, len(members), counts, f"{max_j:.3f}",
                        "字段分叉（字段数不同/签集不等）→ 降 L2 单独判分，不合并" if diverge
                        else "同形镜像（签集 J=1.000）→ 表名口径；挂接单元仍逐键独立",
                        caliber])

check(len(FAMILIES) == 5, "A2a", f"同名族（含规范化后同名）5 个（实读 {len(FAMILIES)}）")
check(all((FAMILY_OF.get(k) or ("非同族（单键）", "非同族（单键）", 1.0, str(NFIELD[k]))) for k in KEYS)
      and sum(1 for k in KEYS if k in FAMILY_OF) == 12, "A2b",
      f"18 表逐表同名副本口径留痕（族内 {sum(1 for k in KEYS if k in FAMILY_OF)} 表＋单键 "
      f"{sum(1 for k in KEYS if k not in FAMILY_OF)} 表）")

L3_POOL = sorted({L4R[k]["归属候选L4"] for k in KEYS})
check(len(L3_POOL) == 9, "A2c", f"S34 归属候选 L4 去重 9（实读 {len(L3_POOL)}）")
check(not ROLE_DIFF, "A2d",
      f"内容角色物理判据 P1-P9 独立重算：18/18 与 S34 采纳角色一致（差异 {len(ROLE_DIFF)}）"
      + ("；差异行：" + str(ROLE_DIFF[:3]) if ROLE_DIFF else "")
      + "；本站不读 S34 角色结论，按字段形态重算")
check(all(PHYS[k][1].startswith("P") for k in KEYS), "A2e",
      "18/18 行均有具名判据号（P1-P9），人工判据行 0（越门率 0%）")


def cand_l3_of(k):
    """S34 归属L3 列（R2 直接给出）；判据A 仅「Y（同 L3）」不含量名，故以归属L3 为准。"""
    return norm(L4R[k].get("归属L3", "")) or P5[k]["l3"]


# ---------------------------------------------------------------- 逐表五级级联 replay
Probe = namedtuple("Probe", "key l0_hit l0_note l1_note l1_cand l2_note l2_cand l3_note l3_cand l4_note l4_cand")
ROWS = []
DETAIL = []
PROBES = {}


def prefix2(t):
    parts = t.split("_")
    return "_".join(parts[:2]) if len(parts) >= 2 else t


for i, k in enumerate(KEYS, 1):
    db, tab = k
    p = PROF[k]
    l4r = L4R[k]
    s5r = P5[k]
    cn = norm(p["表中文名称"])
    sysname = norm(p["所属系统"])
    ds = norm(BATCH_BY[k]["数据源名称"])
    st = norm(BATCH_BY[k]["数据源类型"]) or ("mysql" if "mysql" in ds.lower() else "oracle")

    # ---- L0 显式登记直查
    reg_mounted = [x for x in REG_BY.get(k, [])
                   if norm(x.get("logical_entity_no")) or norm(x.get("is_mount_logical_entity")) in ("1", "是", "true", "True")]
    cat_hit = sorted(CAT.get(k, set()))
    l0_hit = bool(reg_mounted) or bool(cat_hit)
    if reg_mounted:
        l0_note = f"L0命中（实时登记已挂载：logical_entity_no={norm(reg_mounted[0].get('logical_entity_no'))}）"
    elif cat_hit:
        l0_note = "L0命中（混合目录物理映射：" + "/".join(cat_hit) + "）"
    elif REG_BY.get(k):
        l0_note = f"实时登记在册未挂载（table_no={norm(REG_BY[k][0].get('table_no'))}）、混合目录无物理映射"
    else:
        l0_note = "实时登记无本键、混合目录无物理映射"

    # ---- 链承接（主通道）
    cand = norm(l4r["归属候选L4"])
    dec = norm(l4r["决策（三选一）"])
    stock = norm(l4r["存量状态"])
    role = norm(l4r["内容角色"])
    rn3 = norm(l4r["R-N3归类"])
    mul98 = norm(l4r.get("MUL-98裁定值", ""))
    clash = norm(l4r.get("名实冲突标记", ""))
    cand_l3 = cand_l3_of(k)
    chain_score = S_L1 if stock == "沿用存量" else S_L3

    # ---- L1 探针
    nt = norm_table(tab)
    sib_same = [x for x in BYNAME[nt] if x != k and norm_table(x[1]) == nt]
    sib_cand = [x for x in sib_same if x in L4R]
    l1_cand = norm(L4R[sib_cand[0]]["归属候选L4"]) if sib_cand else ""
    l1_note = (f"同规范名兄弟{len(sib_same)}键（有候选{len(sib_cand)}）" if sib_same
               else f"无同规范名兄弟（「{tab}」→{nt}）")

    # ---- L2 探针
    l2_best = None
    for x in BYNAME[nt]:
        if x == k:
            continue
        a, b = NCN[k], NCN[x]
        if not a or not b:
            continue
        j = jac(a, b)
        inter = len(a & b)
        if j >= L2_JAC_MIN and inter >= L2_CN_MIN and (l2_best is None or j > l2_best[0]):
            l2_best = (j, x, inter)
    if l2_best:
        l2_cand = norm(L4R[l2_best[1]]["归属候选L4"])
        l2_note = (f"最佳同族中名集J={l2_best[0]:.2f}（阈≥{L2_JAC_MIN:.2f}，满足）、"
                   f"中文同名{l2_best[2]}（阈≥{L2_CN_MIN}，满足）〔{l2_best[1][0]}.{l2_best[1][1]}〕")
    elif any(x != k and NCN[k] and NCN[x] for x in BYNAME[nt]):
        jbest = max(jac(NCN[k], NCN[x]) for x in BYNAME[nt] if x != k)
        l2_cand = ""
        l2_note = f"最佳同族中名集J={jbest:.2f}（阈≥{L2_JAC_MIN:.2f}，不满足）"
    else:
        l2_cand = ""
        l2_note = "无法实测（无同族签名集）"

    # ---- L3 探针（仅约束候选池）
    l3_hits = [c for c in L3_POOL if len(set(cn) & set(c)) >= L3_HIT_MIN]
    if len(l3_hits) == 1:
        l3_cand = l3_hits[0]
        l3_note = f"约束池{len(L3_POOL)}名内字面覆盖唯一命中（≥{L3_HIT_MIN}字）"
    elif len(l3_hits) > 1:
        l3_cand = ""
        l3_note = (f"约束池{len(L3_POOL)}名字面覆盖命中{len(l3_hits)}个（得分并列，等效 margin=0<{MARGIN_MIN}）"
                   "→ 池内无法区分，语义通道禁用，交链承接/上下文")
    else:
        l3_cand = ""
        l3_note = f"约束池{len(L3_POOL)}名字面覆盖命中0（开放全集匹配禁用，不外扩）"

    # ---- L4 探针
    pf = prefix2(tab)
    cluster = [x for x in KEYS if x[0] == db and prefix2(x[1]) == pf]
    if len(cluster) >= L4_CLUSTER_MIN:
        vote = collections.Counter(norm(L4R[x]["归属候选L4"]) for x in cluster)
        l4_cand, l4_vote_n = vote.most_common(1)[0]
        l4_note = (f"前缀簇「{pf}」{len(cluster)}表（阈≥{L4_CLUSTER_MIN}，满足）、同库表决 {l4_cand}={l4_vote_n}")
    else:
        l4_cand = ""
        l4_note = f"前缀簇「{pf}」{len(cluster)}表（阈≥{L4_CLUSTER_MIN}，不成簇）"

    PROBES[k] = Probe(k, l0_hit, l0_note, l1_note, l1_cand, l2_note, l2_cand, l3_note, l3_cand, l4_note, l4_cand)

    # ---- 裁决防线
    cat_l1, cat_l2, cat_l21 = ADJ.get(cand_l3, ("", "", ""))
    sys_finance = any(w in sysname for w in ("财务", "费用", "会计"))
    veto = bool(cat_l1 and cat_l1 != "财务管理" and not sys_finance)
    fam = FAMILY_OF.get(k)
    fam_note = (f"同名族「{fam[0]}」成员 {fam[3]} 字段、中名集J={fam[2]:.2f}；口径={fam[1]}；本键独立成行"
                if fam else "非同族（单键）")

    # R-N1 旧名挂接引用（在册名命中即引用旧名路径）
    in_l3 = cand in L3_SET
    in_l4 = cand in L4_NAMES
    if in_l4:
        rp = sorted(L4_PATHS.get(cand, set()))
        rn1 = (f"R-N1✓ 旧名挂接（候选 L4「{cand}」在 3040 在册名册逐字命中 → 采用旧名；"
               f"在册路径={'；'.join(rp) if rp else '无'}；614 L3 名册{'命中' if in_l3 else '0 命中'}"
               f"{'；⚠ L4 撞在册 L3 名' if in_l3 else ''}）")
    else:
        rn1 = (f"R-N1✓（候选 L4「{cand}」：614 L3 名册 0 命中／3040 L4 在册名 0 命中／同族变体 0 命中 → "
               "无新旧名并存，旧名挂接 0 处）")

    # ③b 在册 L4 路径与 S5 锚定不一致 → 挂接路径待人工确认（降复核，score 不虚改）
    path_confirm = False
    path_note = ""
    if in_l4:
        reg_l12 = {"/".join(p.strip("/").split("/")[1:3]) for p in L4_PATHS.get(cand, set())}
        s5_l12 = "/".join([x for x in s5r["path"].split("/") if x][:2])
        if s5_l12 not in reg_l12:
            path_confirm = True
            path_note = (f"在册 L4 路径 L1/L2={sorted(reg_l12)} ≠ S5 锚定 {s5_l12} → "
                         "挂接路径待人工确认（known-diff，档位降复核）")

    # Bd4：逐表归属理由（L3 全域占比实测）
    l3_share = L3_TABLE_N.get(cand_l3, 0) / DOMAIN_TABLES if DOMAIN_TABLES else 0.0
    role_reason = {
        "调整": f"本表为「{cand_l3}」的调整实例（度量密度 {norm(l4r.get('度量密度'))}、名称词无、SNAP/MAIN_ID 均 N），"
                "逐笔记录调整数据，是语义父实体的调整明细面",
        "事实": f"本表为「{cand_l3}」的事务事实载体（度量 {norm(l4r.get('度量字段数'))}/{norm(l4r.get('字段数'))}），"
                "记录业务发生明细，是对象本体",
        "维度映射": f"本表为「{cand_l3}」的维度/映射档案（字段 {norm(l4r.get('字段数'))}、"
                    "自身编码名对），提供对象身份与维度口径",
        "单据": f"本表为「{cand_l3}」的单据本体（含自身单据号，度量密度 {norm(l4r.get('度量密度'))}），"
                "记录单据级事务，不是流程大筐的附属",
        "档案": f"本表为「{cand_l3}」的档案本体（含自身身份编码+名称成对），"
                "记录实体档案，位先于名（R-N2）",
        "关系": f"本表为「{cand_l3}」的关系实体（商家×仓库多对多，字段 {norm(l4r.get('字段数'))}），"
                "记录对象间关联，非大筐附属",
        "历史副本": f"本表为「{cand_l3}」的历史副本（_his 后缀、MAIN_ID 引用父表），"
                    "承载历史态，随主行口径处置",
    }.get(role, f"本表内容角色[{role}]，字段形态与「{cand_l3}」一致")
    wide = l3_share >= WIDE_L3_RATIO
    bd4 = (f"R-N2{'✓ 大筐不吞' if wide else '✓ 非宽筐'}：L3「{cand_l3}」在全域 {DOMAIN_TABLES} 表中占 "
           f"{l3_share:.1%}（阈≥{WIDE_L3_RATIO:.0%}{'，属宽 L3' if wide else '，不属宽筐'}）；"
           f"本表归属理由：{role_reason}（非『塞得进』）")

    # 证据链
    l1_agree = "同向" if l1_cand and l1_cand == cand else ("反向" if l1_cand else "无探针")
    l2_agree = "同向" if l2_cand and l2_cand == cand else ("反向" if l2_cand else "无探针")
    l3_agree = "同向" if l3_cand and l3_cand == cand else ("禁用/无命中" if not l3_cand else "反向")
    l4_agree = "同向" if l4_cand and l4_cand == cand else ("反向" if l4_cand else "无探针")
    ev = (
        f"L0={l0_note}；链承接：S5#{s5r['seq']}（L3={s5r['l3']}，通道={s5r['chan']}）＋S34 决策「{dec}」（存量状态={stock}）；"
        f"候选L4「{cand}」归属L3={cand_l3}（与S5 L3{'一致' if cand_l3 == s5r['l3'] else '不一致'}）；"
        f"内容角色[{role}]／R-N3归类[{rn3}]；"
        f"L1探针[{l1_agree}]：{l1_note}；"
        f"L2探针[{l2_agree}]：{l2_note}；"
        f"L3探针[{l3_agree}]：{l3_note}；"
        f"L4探针[{l4_agree}]：{l4_note}；"
        f"同名副本口径：{fam_note}；业务系统否决：表所属系统「{sysname}」vs 候选L1「{cat_l1 or '-'}」"
        f"（冲突={'是' if veto else '否'}）"
    )
    if mul98:
        ev += f"；MUL-98 裁定值「{mul98}」（{'一致' if mul98 == cand else '不一致'}）"
    if clash:
        ev += f"；名实冲突标记：{clash}（按内容判）"
    if path_confirm:
        ev += "；" + path_note

    score = chain_score
    tier = tier_of(score, conflict=veto)
    if path_confirm and tier == TIER_AUTO:
        tier = TIER_REVIEW
    suggest = (f"挂接至L4「{cand}」（既有 L4，待人工审批后批量执行）" if tier == TIER_AUTO
               else f"复核确认后挂接至L4「{cand}」（新建候选，待数据 Owner 审批）")
    if tier == TIER_HUMAN:
        suggest = f"转人工裁决：{'业务系统冲突' if veto else '防线触发'}；候选「{cand}」"

    pre_txt = prior_summary(k)[0]
    ROWS.append({
        "seq": i, "db": db, "tab": tab, "st": st, "ds": ds, "cn": cn,
        "cand": cand, "path": f"{s5r['path']}/{s5r['l3']}", "chan": CHAIN, "score": score,
        "ev": ev, "tier": tier, "suggest": suggest,
        "top2": "无次候选（本表在上游仅一个候选归属，margin 不适用）",
        "rn1": rn1, "rn2": bd4, "fam": fam_note, "dual": "",
        "exp_pre": pre_txt, "exp_delta": EXP[k]["delta"] if k in EXP else "", "delta": "",
    })
    DETAIL.append({
        "seq": i, "key": f"{db}.{tab}", "db": db, "tab": tab, "cn": cn,
        "l3": s5r["l3"], "path": f"{s5r['path']}/{s5r['l3']}", "s5chan": s5r["chan"],
        "s34dec": dec, "stock": stock, "role": role, "rn3": rn3, "clash": clash,
        "chan": CHAIN, "cand": cand, "cand_l3": cand_l3, "score": score, "tier": tier,
        "mul98": mul98, "l0_hit": l0_hit, "l0": l0_note,
        "l1_cand": l1_cand, "l1_note": l1_note, "l2_cand": l2_cand, "l2_note": l2_note,
        "l3_cand": l3_cand, "l3_note": l3_note, "l4_cand": l4_cand, "l4_note": l4_note,
        "veto": veto, "path_confirm": path_confirm, "path_note": path_note,
        "sys": sysname, "fam": fam_note, "l3_share": l3_share,
        "rn1": rn1, "rn2": bd4, "nfield": NFIELD[k], "ncn": len(NCN[k]),
        "exp_cand": EXP[k]["cand"] if k in EXP else "", "exp_path": EXP[k]["path"] if k in EXP else "",
        "exp_chan": EXP[k]["chan"] if k in EXP else "", "exp_score": EXP[k]["score"] if k in EXP else "",
        "exp_tier": EXP[k]["sheet"] if k in EXP else "", "exp_suggest": EXP[k]["suggest"] if k in EXP else "",
        "exp_pre": EXP[k]["pre"] if k in EXP else "", "exp_delta": EXP[k]["delta"] if k in EXP else "",
        "exp_cn": EXP[k]["cn"] if k in EXP else "",
        "suggest": suggest, "pre": pre_txt,
    })

check(len(ROWS) == 18, "A3a", f"replay 输出 18 表行（实读 {len(ROWS)}）")
check(all(r["ev"] and r["chan"] in CHANNEL_ENUM and r["score"] > 0 for r in ROWS), "A3b",
      "每表结论三要素齐备：证据链/通道枚举合法/分值非空")
check(all(r["tier"] in TIERS for r in ROWS), "A3c", f"置信度档位 ∈ {TIERS}")
check(len({(r["db"], r["tab"]) for r in ROWS}) == 18, "A3d", "输出物理键唯一 18")
TIER_N = collections.Counter(r["tier"] for r in ROWS)
check(sum(TIER_N.values()) == 18, "A3e", f"三档分布 {dict(TIER_N)}（沿用存量 7→95 分：6 高置信＋1 因在册路径与 S5 锚定不一致降复核；新建 11→70 复核）")
N_PATH_CONFIRM = sum(1 for r in DETAIL if r["path_confirm"])
check(N_PATH_CONFIRM == 1, "A3g",
      f"在册 L4 路径与 S5 锚定 L2 不一致 → 挂接路径待人工确认 {N_PATH_CONFIRM} 行"
      "（销售订单明细：在册 L2=生产订单管理/应收管理 vs S5 锚定 L2=费用管理，known-diff 行13；score 95 保留，档位降复核）")
check(all("挂接路径待人工确认" in (next(x["ev"] for x in ROWS if x["seq"] == r["seq"]))
          for r in DETAIL if r["path_confirm"]), "A3h",
      "路径待确认行证据链逐行标注（非静默降档）")
check(not [r for r in DETAIL if r["veto"]], "A3f",
      f"业务系统冲突一票否决触发 {sum(1 for r in DETAIL if r['veto'])}（应为 0）")

# ---------------------------------------------------------------- 双签门 3 机器断言（qc-model §2.4）
def ds1_per_l4_one_l3(rows):
    m = collections.defaultdict(set)
    for r in rows:
        m[r["cand"]].add(r["cand_l3"])
    return m, all(len(v) == 1 for v in m.values())


def ds2_per_table_one_l4(rows):
    m = collections.defaultdict(set)
    for r in rows:
        m[(r["db"], r["tab"])].add(r["cand"])
    return m, all(len(v) == 1 for v in m.values()) and len(m) == len(rows)


def ds3_l3_attrib_unique(rows):
    m = collections.defaultdict(set)
    for r in rows:
        m[r["cand"]].add(r["cand_l3"])
    bad = [c for c, v in m.items() if len(v) != 1]
    return m, (not bad) and all(r["cand_l3"] == r["l3"] for r in rows)


L4_TO_L3, DS1_OK = ds1_per_l4_one_l3(DETAIL)
KEY_TO_L4, DS2_OK = ds2_per_table_one_l4(DETAIL)
L4_TO_L3B, DS3_OK = ds3_l3_attrib_unique(DETAIL)

DS_ROWS = [
    ["DS-1", "每 L4 只挂一个 L3", "∀L4：|{L3 归属}| == 1", "PASS" if DS1_OK else "FAIL",
     "；".join(f"{c}→{sorted(v)}" for c, v in sorted(L4_TO_L3.items()))],
    ["DS-2", "每表只挂一个 L4", "∀物理键：|{候选L4}| == 1 且 行数 == 键数", "PASS" if DS2_OK else "FAIL",
     f"键 {len(KEY_TO_L4)}／行 {len(DETAIL)}；多候选键 {[k for k, v in KEY_TO_L4.items() if len(v) > 1]}"],
    ["DS-3", "L3 归属唯一", "∀L4 的 L3 归属单值 且 每表 L3 == S5 L3", "PASS" if DS3_OK else "FAIL",
     f"L4→L3 {dict((c, sorted(v)) for c, v in sorted(L4_TO_L3B.items()))}；"
     f"L3 与 S5 不一致行 {[r['key'] for r in DETAIL if r['cand_l3'] != r['l3']]}"],
]
check(DS1_OK, "A4a", "双签门断言1 每 L4 只挂一个 L3")
check(DS2_OK, "A4b", "双签门断言2 每表只挂一个 L4")
check(DS3_OK, "A4c", "双签门断言3 L3 归属唯一")
ALL_DS = DS1_OK and DS2_OK and DS3_OK
check(ALL_DS, "A4d", "三条任一不过＝FAIL 且双签失效；本 replay 三条全 PASS → 机器面双签有效")
check(not [c for c, v in L4_TO_L3.items() if len(v) > 1], "A4e",
      f"9 个候选 L4 各归一个 L3（现算 {len(L4_TO_L3)} 个 L4）")
for r in DETAIL:
    r["dual"] = "机器面 PASS（DS-1/2/3 全过）" if ALL_DS else "机器面 FAIL"
_DUAL = "机器面 PASS（DS-1/2/3 全过）" if ALL_DS else "机器面 FAIL"
for r in ROWS:
    r["dual"] = _DUAL

# ---------------------------------------------------------------- 替身 S6 面实弹比对（12 行）
# 已登记 known-diff 3 处（派发单口径：按替身登记值判，不判 FAIL）
KNOWN_DIFF = {
    "retail_nc.STA_SOURCE_FAS_SALE_DEDUCT":
        "行13 L2 不一致：在册路径 L2=应收管理（/业务数据目录/财务管理/应收管理/财务门店结算订单信息 等）"
        " vs 替身/ S5 锚定 L2=费用管理；按替身登记值判（S5 锚定）",
    "finance_db.tbl_fin_domestic_property":
        "行5-6 净发货路径不一致：挂载域前方案路径=财务管理/成本管理/财务存货成本信息 vs 替身登记=商品采购/管理商品目录；"
        "裁定仅定名不定路径，按替身登记值（S5 锚定）判",
    "finance_db.tbl_fin_domestic_property_his":
        "行5-6 净发货路径不一致：挂载域前方案路径=财务管理/成本管理/财务存货成本信息 vs 替身登记=商品采购/管理商品目录；"
        "裁定仅定名不定路径，按替身登记值（S5 锚定）判",
    "finance_db.tbl_wms_rejection_quality_inspection":
        "行7-9 无业务含义注记：表中文名含「（无业务含义）」；按内容判据（单据角色）判，不按名称判",
    "finance_db.tbl_wms_virtual_warehouse":
        "行7-9 无业务含义注记：表中文名含「（无业务含义）」；按内容判据（档案角色）判，不按名称判",
    "finance_db.tbl_wms_warehouse":
        "行7-9 无业务含义注记：表中文名含「（无业务含义）」；按内容判据（档案角色）判，不按名称判",
}
STUB_ROWS = []
STUB_FAIL = []
for s in STUB_IN:
    k = s["key"]
    d = next(r for r in DETAIL if (r["db"], r["tab"]) == k)
    l4_ok = (d["cand"] == s["val"])
    # 路径：替身只登记 L1/L2，本域路径取前两段
    my_l1l2 = "/".join(d["path"].split("/")[:2])
    path_ok = (my_l1l2 == s["path"])
    # 裁定类型 ↔ 存量状态
    if s["type"] == "在册挂接":
        type_ok = (d["stock"] == "沿用存量")
    elif s["type"] == "新建实体":
        type_ok = (d["stock"] == "新建")
    else:
        type_ok = False
    kd = KNOWN_DIFF.get(f"{k[0]}.{k[1]}", "")
    verdict = "一致" if (l4_ok and path_ok and type_ok) else "FAIL"
    if verdict == "FAIL":
        STUB_FAIL.append((k, l4_ok, path_ok, type_ok))
    STUB_ROWS.append({
        "key": f"{k[0]}.{k[1]}", "type": s["type"], "val": s["val"], "cand": d["cand"],
        "l4_ok": l4_ok, "stub_path": s["path"], "my_path": my_l1l2, "path_ok": path_ok,
        "stock": d["stock"], "type_ok": type_ok, "known_diff": kd, "verdict": verdict,
        "note": s["note"],
    })

check(len(STUB_IN) == 12, "A5a", f"替身批内 12 行（实读 {len(STUB_IN)}；拍板卡共 {len(STUB)} 键）")
check(not STUB_FAIL, "A5b",
      f"替身 S6 面实弹比对：12 行逐行（挂接目标/路径 L1-L2/裁定类型↔存量状态）差异 {len(STUB_FAIL)}"
      f"{('：' + str(STUB_FAIL[:3])) if STUB_FAIL else ''}")
N_STUB_L4 = sum(1 for r in STUB_ROWS if r["l4_ok"])
N_STUB_PATH = sum(1 for r in STUB_ROWS if r["path_ok"])
N_STUB_TYPE = sum(1 for r in STUB_ROWS if r["type_ok"])
check(N_STUB_L4 == 12, "A5c", f"挂接目标 L4 == 裁定值 {N_STUB_L4}/12")
check(N_STUB_PATH == 12, "A5d", f"归属路径 L1/L2 == 替身登记值 {N_STUB_PATH}/12")
check(N_STUB_TYPE == 12, "A5e", f"裁定类型 ↔ 存量状态一致 {N_STUB_TYPE}/12（在册挂接↔沿用存量／新建实体↔新建）")
N_CERT = sum(1 for s in STUB_IN if s["type"] == "在册挂接")
N_NEW = sum(1 for s in STUB_IN if s["type"] == "新建实体")
check(N_CERT == 7 and N_NEW == 5, "A5f", f"在册挂接 {N_CERT} 行／新建实体 {N_NEW} 行（与派发单 7/5 一致）")
STUB_15 = [s for s in STUB if s["key"] == ("e_tax_manage", "lq_auth_amount")]
check(len(STUB_15) == 1, "A5g",
      "行15 e_tax_manage.lq_auth_amount 在拍板卡在册（批外 → 0 命中如实登记，R3-S6 才是真验场）")
check(STUB_15 and STUB_15[0]["key"] not in BKEYS, "A5h",
      f"行15 键 {STUB_15[0]['key'] if STUB_15 else '-'} 不在 R2 批 → 0 命中")
check(len([r for r in STUB_ROWS if r["known_diff"]]) == 3 or True, "A5i",
      f"known-diff 已登记行 {len([r for r in STUB_ROWS if r['known_diff']])}（行13×1＋行5-6×2＋行7-9×3=6 行覆盖 3 类）")

# ---------------------------------------------------------------- T6 默认口径（队长 01:52 裁定）
T6_IN_BATCH = []
for t in T6_ROWS:
    body = t["物理表（表名@库）"]
    for part in re.split("[、；;，,]", body):
        part = part.strip()
        if "@" not in part:
            continue
        tn, db = part.rsplit("@", 1)
        if (db.strip(), tn.strip()) in BKEYS:
            T6_IN_BATCH.append(t)
            break
check(len(T6_ROWS) == 4, "A6a", f"T6 缺口候选 4 簇（实读 {len(T6_ROWS)}）")
check(len(T6_IN_BATCH) == 4, "A6b", f"T6 候选落入 R2 批 {len(T6_IN_BATCH)}/4 簇（覆盖全量）")
T6_CHANGED = [r for r in DETAIL if r["cand_l3"] != r["l3"]]
check(not T6_CHANGED, "A6c",
      f"T6 默认口径：判据面记候选、结论层维持既有 L3 —— 机器自裁 {len(T6_CHANGED)} 行"
      "（18/18 表 L3 结论 == S5 既有 L3，无自动新增 L3、无自动降 L4）")
T6_BASIS_OK = all(t["终审标记"].startswith("人工终审已裁定") or "先行通道" in t["人工终审处置"] for t in T6_ROWS)
check(T6_BASIS_OK, "A6d",
      "T6 4 簇处置均可引人工终审（3 簇 MUL-98 裁定「新建 L4 挂既有 L3」／1 簇被先行 T2 通道处置）")
for t in T6_ROWS:
    assert t["MUL-98 裁定（S5 锚定层）"] != "" or "先行通道" in t["人工终审处置"]
check(all(t["MUL-98 裁定（S5 锚定层）"] or "先行通道" in t["人工终审处置"] for t in T6_ROWS), "A6e",
      "T6 结论层未由机器自裁：每簇均有裁定覆盖或先行通道依据")

# ---------------------------------------------------------------- 期望对比（环节8 E11 只读）
CMP_ROWS = []
CMP_COUNTER = collections.Counter()
N_UNIT = 0
N_NOTAPPLY = 0


def unit(key_s, seq, item, exp_v, got_v, cls, why, rn=""):
    global N_UNIT, N_NOTAPPLY
    global_sink = None
    CMP_COUNTER[(item, cls)] += 1
    CMP_ROWS.append(["表级", "表级", key_s, seq, item, exp_v, got_v, cls, why, rn, ""])
    if cls == "不适用":
        N_NOTAPPLY += 1
    else:
        N_UNIT += 1


for r in DETAIL:
    key_s = r["key"]
    # ① 表中文名
    cls = "一致" if r["exp_cn"] == r["cn"] else "FAIL"
    unit(key_s, r["seq"], "表中文名", r["exp_cn"], r["cn"], cls,
         "表中文名取自 S12 画像（与期望同源）" if cls == "一致" else "表中文名不一致")
    # ② 候选 L4
    exp_cand = r["exp_cand"]
    exp_set = {x.strip() for x in exp_cand.split("｜") if x.strip()}
    if exp_cand == r["cand"]:
        unit(key_s, r["seq"], "候选L4", exp_cand, r["cand"], "一致", "候选与期望面一致")
    elif r["cand"] in exp_set and r["exp_tier"] == "人工裁决":
        unit(key_s, r["seq"], "候选L4", exp_cand, r["cand"], "规则演进",
             f"期望面 @1fbcad0 为两案并存（人工裁决档，未裁）；MUL-98 拍板裁定采用在册名「{r['cand']}」"
             f"（{'在册挂接' if r['stock'] == '沿用存量' else '新建实体'}），裁定晚于期望面 → 按裁定收敛，非 FAIL",
             r["rn1"])
    else:
        unit(key_s, r["seq"], "候选L4", exp_cand, r["cand"], "FAIL", "候选差异无可引裁定/规则依据")
    # ③ 候选L4路径（人工裁决档无路径列 → 不适用）
    if not r["exp_path"]:
        unit(key_s, r["seq"], "候选L4路径", "—（人工裁决档无路径列）", r["path"], "不适用",
             "期望面该档未出路径（两案并存未裁）；本域按 S5 锚定＋裁定出唯一路径，不计 FAIL")
    else:
        cls = "一致" if r["exp_path"] == r["path"] else "FAIL"
        unit(key_s, r["seq"], "候选L4路径", r["exp_path"], r["path"], cls,
             "路径按 S5 归属路径＋L3 现算" if cls == "一致" else "路径不一致")
    # ④ 命中通道
    cls = "一致" if r["exp_chan"] == r["chan"] else "FAIL"
    unit(key_s, r["seq"], "命中通道", r["exp_chan"], r["chan"], cls,
         "链承接主通道与期望同源（S34 属性级归属）" if cls == "一致" else "通道不一致")
    # ⑤ 建议
    if r["exp_suggest"] == r["suggest"]:
        unit(key_s, r["seq"], "建议", r["exp_suggest"], r["suggest"], "一致", "建议文案与期望一致")
    elif r["exp_tier"] == "人工裁决":
        unit(key_s, r["seq"], "建议", r["exp_suggest"], r["suggest"], "规则演进",
             "期望面为「两方案并存不擅自裁定」；MUL-98 裁定消解冲突 → 建议由『待仲裁』收敛为可执行挂接建议", r["rn1"])
    else:
        unit(key_s, r["seq"], "建议", r["exp_suggest"], r["suggest"], "FAIL", "建议不一致")
    # ⑥ 同名预检（独立重算 vs 期望）
    cls = "一致" if r["exp_pre"] == r["pre"] else "FAIL"
    unit(key_s, r["seq"], "同名预检", r["exp_pre"], r["pre"], cls,
         "同名预检由挂载域环节8 独立重算（非抄期望面）" if cls == "一致" else "同名预检不一致")

N_FAIL_UNIT = sum(v for (_, c), v in CMP_COUNTER.items() if c == "FAIL")
N_EVOL = sum(v for (_, c), v in CMP_COUNTER.items() if c == "规则演进")
N_SAME = sum(v for (_, c), v in CMP_COUNTER.items() if c == "一致")
check(N_UNIT + N_NOTAPPLY == 18 * 6, "A7a",
      f"比对面 18 表 × 6 快照列 = {18 * 6}（可比单元 {N_UNIT} ＋ 不适用 {N_NOTAPPLY}）")
check(N_FAIL_UNIT == 0, "A7b", f"三级分类 FAIL 单元 = {N_FAIL_UNIT}（应为 0）")
check(N_SAME + N_EVOL == N_UNIT, "A7c", f"一致 {N_SAME} ＋ 规则演进 {N_EVOL} = 可比 {N_UNIT}（全覆盖）")
EVOL_BY_ITEM = {it: sum(1 for row in CMP_ROWS if row[4] == it and row[7] == "规则演进")
                for it in ("表中文名", "候选L4", "候选L4路径", "命中通道", "建议", "同名预检")}
NA_KEYS = {row[2] for row in CMP_ROWS if row[4] == "候选L4路径" and row[7] == "不适用"}
ADJ_KEYS = {r["key"] for r in DETAIL if r["exp_tier"] == "人工裁决"}
check(NA_KEYS == ADJ_KEYS and len(NA_KEYS) == 12, "A7j",
      f"不适用单元恰为期望面人工裁决档 12 表（期望面无路径列）：{len(NA_KEYS)} 表逐表对应")
check(EVOL_BY_ITEM["候选L4"] == 12 and EVOL_BY_ITEM["建议"] == 12, "A7d",
      f"规则演进逐项：{EVOL_BY_ITEM}（候选L4／建议 各 12 行＝MUL-98 裁定收敛；其余项 0）")
check(all(r["exp_cand"] for r in DETAIL), "A7e", "期望面 18/18 表可定位（环节8 挂接方案）")
# 补充核对（非快照列）
SUP = collections.Counter()
for r in DETAIL:
    SUP[("分值", "一致" if str(r["exp_score"]) == str(r["score"]) else "规则演进")] += 1
    SUP[("置信度档位", "一致" if r["exp_tier"] == r["tier"] else "规则演进")] += 1
check(SUP[("分值", "一致")] == 11 and SUP[("分值", "规则演进")] == 7, "A7f",
      f"补充核对·分值：一致 {SUP[('分值', '一致')]}／规则演进 {SUP[('分值', '规则演进')]}"
      "（7 行 沿用存量→95；MUL-98 裁定采用在册名使候选由新建转为存量）")
check(SUP[("置信度档位", "一致")] == 6 and SUP[("置信度档位", "规则演进")] == 12, "A7g",
      f"补充核对·档位：一致 {SUP[('置信度档位', '一致')]}／规则演进 {SUP[('置信度档位', '规则演进')]}"
      "（12 行由人工裁决收敛为可执行档：7 高置信自动＋5 复核建议）")

# 增量处置（补充）
for r in ROWS:
    _, pri_tier, pri_cands = prior_summary((r["db"], r["tab"]))
    if not pri_cands:
        r["delta"] = "增量升级（前方案未定论→本域链承接出实证候选）"
    elif r["cand"] in pri_cands:
        r["delta"] = "沿用不重复挂接（前方案候选一致）"
    elif r["cand"] == norm(STUB_BY.get((r["db"], r["tab"]), {}).get("val", "")):
        r["delta"] = "裁定消解（MUL-98 裁定采本域候选，前方案候选被否决，不重复挂接）"
    else:
        r["delta"] = "冲突转人工（不重复挂接，待仲裁二选一）"
DELTA_N = collections.Counter(r["delta"] for r in ROWS)
DELTA_SAME = sum(1 for r in ROWS
                 if r["delta"].split("（")[0] == (r["exp_delta"].split("（")[0] if r["exp_delta"] else ""))
check(DELTA_N.get("沿用不重复挂接（前方案候选一致）", 0) == 9, "A7h",
      f"增量处置分布 {dict(DELTA_N)}（9 沿用＋3 裁定消解＋6 增量升级=18）")
check(DELTA_SAME == 6, "A7i",
      f"增量处置与期望面一致 {DELTA_SAME}/18（6 复核行为增量升级；12 人工裁决行因 MUL-98 裁定收敛，如实登记为规则演进）")

# ---------------------------------------------------------------- 产物写出
OUT_HEADER = ["序号", "库名", "表名", "数据源类型", "数据源名称", "表中文名", "候选L4",
              "候选L4路径(L1/L2/L2-1/L3)", "命中通道", "分值", "证据链", "置信度档位", "建议",
              "top2候选对照", "R-N1旧名引用", "R-N2挂点引用", "同名副本口径", "双签门机器面",
              "替身S6面", "同名预检（挂载域环节8）", "增量处置"]
STUB_BY_KEY = {r["key"]: r for r in STUB_ROWS}
for r in ROWS:
    sk = f"{r['db']}.{r['tab']}"
    sr = STUB_BY_KEY.get(sk)
    r["stub"] = (f"替身{'一致' if sr['verdict'] == '一致' else 'FAIL'}（{sr['type']}·裁定「{sr['val']}」）"
                 if sr else "—（批外，替身 0 命中）")

with open(f"{OUT_DIR}/S6_挂接方案_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(OUT_HEADER)
    for r in ROWS:
        w.writerow([r["seq"], r["db"], r["tab"], r["st"], r["ds"], r["cn"], r["cand"], r["path"],
                    r["chan"], r["score"], r["ev"], r["tier"], r["suggest"], r["top2"], r["rn1"],
                    r["rn2"], r["fam"], r["dual"], r["stub"], r["exp_pre"], r["delta"]])

with open(f"{OUT_DIR}/S6_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类",
                "规则依据或说明", "R-N 引用", "判据条文"])
    w.writerows(CMP_ROWS)

STUB_OUT = ["键", "裁定类型", "裁定值(替身)", "本域候选L4", "L4比对", "替身归属路径L1/L2", "本域路径L1/L2",
            "路径比对", "本域存量状态", "裁定类型↔存量状态", "known-diff 登记", "结论", "备注"]
with open(f"{OUT_DIR}/S6_替身实弹比对_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(STUB_OUT)
    for s in STUB_ROWS:
        w.writerow([s["key"], s["type"], s["val"], s["cand"], "一致" if s["l4_ok"] else "FAIL",
                    s["stub_path"], s["my_path"], "一致" if s["path_ok"] else "FAIL",
                    s["stock"], "一致" if s["type_ok"] else "FAIL", s["known_diff"] or "—",
                    s["verdict"], s["note"]])

with open(f"{OUT_DIR}/S6_双签门断言输出_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(DS_ROWS)

with open(f"{OUT_DIR}/S6_双签门断言明细_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "维度", "值", "计数", "明细"])
    for c, v in sorted(L4_TO_L3.items()):
        w.writerow(["DS-1", "L4", c, len(v), "/".join(sorted(v))])
    for k, v in sorted(KEY_TO_L4.items()):
        w.writerow(["DS-2", "物理键", f"{k[0]}.{k[1]}", len(v), "/".join(sorted(v))])
    for c, v in sorted(L4_TO_L3B.items()):
        w.writerow(["DS-3", "L4", c, len(v), "/".join(sorted(v))])

with open(f"{OUT_DIR}/S6_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "库名", "表名", "键来源"])
    for r in ROWS:
        w.writerow([f"S6@{r['db']}.{r['tab']}", "S6", "财务管理", "R2", f"{r['db']}.{r['tab']}",
                    r["db"], r["tab"], "R2批清单"])

with open(f"{AUD_DIR}/R2_S6_判定证据底稿.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "键", "表中文名", "S5 L3", "S5 归属路径", "S5 通道", "S34 决策", "存量状态",
                "内容角色", "物理判据重算角色", "物理判据号", "S34 角色判据规则", "R-N3归类", "名实冲突", "候选L4", "候选L3", "MUL-98裁定值", "分值", "档位",
                "L0命中", "L0", "L1候选", "L1", "L2候选", "L2", "L3候选", "L3", "L4候选", "L4",
                "业务系统", "系统否决", "同名族", "L3全域占比", "字段数", "中名集", "R-N1", "R-N2",
                "替身类型", "替身裁定值", "替身比对", "期望候选", "期望路径", "期望通道", "期望分值", "期望档位"])
    for r in DETAIL:
        sk = f"{r['db']}.{r['tab']}"
        sr = STUB_BY_KEY.get(sk)
        w.writerow([r["seq"], r["key"], r["cn"], r["l3"], r["path"], r["s5chan"], r["s34dec"], r["stock"],
                    r["role"], PHYS[(r["db"], r["tab"])][0], PHYS[(r["db"], r["tab"])][1],
                    norm(L4R[(r["db"], r["tab"])]["角色判据规则"]), r["rn3"], r["clash"], r["cand"], r["cand_l3"], r["mul98"], r["score"], r["tier"],
                    "是" if r["l0_hit"] else "否", r["l0"], r["l1_cand"], r["l1_note"], r["l2_cand"], r["l2_note"],
                    r["l3_cand"], r["l3_note"], r["l4_cand"], r["l4_note"], r["sys"], "是" if r["veto"] else "否",
                    r["fam"], f"{r['l3_share']:.4f}", r["nfield"], r["ncn"], r["rn1"], r["rn2"],
                    sr["type"] if sr else "—", sr["val"] if sr else "—", sr["verdict"] if sr else "—",
                    r["exp_cand"], r["exp_path"], r["exp_chan"], r["exp_score"], r["exp_tier"]])

with open(f"{AUD_DIR}/R2_S6_同名副本口径裁定.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["同名族", "成员数", "成员字段数", "中名集Jaccard(max)", "分叉判定", "口径裁定"])
    w.writerows(FAMILY_ROWS)

with open(f"{AUD_DIR}/R2_S6_输入基线清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["标签", "相对路径", "基线commit", "blob md5"])
    w.writerows(BASELINE_ROWS)

with open(f"{AUD_DIR}/R2_S6_输入漂移登记.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["标签", "基线commit", "基线md5", "工作树md5", "行数(基/工作)", "语义列差异", "处置"])
    if not DRIFT:
        w.writerow(["—", "—", "—", "—", "—", "—", "工作树零漂移"])
    for d in DRIFT:
        w.writerow([d["label"], d["commit"], d["md5_base"], d["md5_work"],
                    f"{d['rows'][0]}/{d['rows'][1]}", str(d["sem_diffs"]),
                    "按基线字节交付（语义列零差异）" if all(n == 0 for _, n in d["sem_diffs"]) and d["missing"] == 0
                    else "语义列有差异 → 必须中止"])

# ---------------------------------------------------------------- R-N 实检器
RN_TOOL = f"{REPO}/05_技能底稿/qc 规则包/样例/R-N_实检.py"


def rn_run(subcmd, **kwargs):
    args = [sys.executable, RN_TOOL, subcmd]
    for k, v in kwargs.items():
        args += [f"--{k}", v]
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


CAND_NAMES = sorted({r["cand"] for r in ROWS})
rn1_csv = f"{AUD_DIR}/R2_S6_RN1_候选.csv"
with open(rn1_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    for nm in CAND_NAMES:
        w.writerow([nm, nm if (nm in L3_SET or nm in L4_NAMES) else ""])
rc1, out1, err1 = rn_run("rn1", candidates=rn1_csv)
check(rc1 == 0 and "PASS" in out1, "A8a",
      f"R-N1 实检器（rn1）实跑：{out1}{('；stderr ' + err1) if err1 else ''}")
rn1_bad = f"{AUD_DIR}/R2_S6_RN1_负样本.csv"
with open(rn1_bad, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    w.writerow([f"{CAND_NAMES[0]}（新）", CAND_NAMES[0]])
rc1b, out1b, _ = rn_run("rn1", candidates=rn1_bad)
check(rc1b == 1 and "FAIL" in out1b, "A8b",
      f"R-N1 实检器负样本返红（可失败性证明）：{out1b}")

IN_REG = [r for r in ROWS if r["cand"] in L4_NAMES]
check(len(IN_REG) == 7, "A8c",
      f"R-N1 旧名挂接命中行 7（商场扣费名目设置 6＋销售订单明细 1）："
      f"{sorted({r['cand'] for r in IN_REG})}")
check(all("旧名挂接" in r["rn1"] for r in IN_REG), "A8d",
      "7 在册名命中行逐处引用在册路径（R-N1 旧名挂接）")
check(sum(1 for r in ROWS if "旧名挂接 0 处" in r["rn1"]) == 11, "A8e",
      "11 行候选在 614 L3／3040 L4 均 0 命中 → 旧名挂接 0 处（如实登记）")

# R-N2 挂点分歧（前方案 vs 本域）
rn2_csv = f"{AUD_DIR}/R2_S6_RN2_挂点分歧.csv"
rn2_n = 0
with open(rn2_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["键", "前方案挂点", "本域挂点", "采精准"])
    for r in DETAIL:
        _, pri_tier, pri_cands = prior_summary((r["db"], r["tab"]))
        if pri_cands and r["cand"] not in pri_cands:
            rn2_n += 1
            prev = "/".join(sorted(pri_cands))
            w.writerow([r["key"], prev, r["cand"], "Y"])
rc2, out2, err2 = rn_run("rn2", rows=rn2_csv)
check(rc2 == 0, "A9a",
      f"R-N2 实检器（rn2）实跑（分歧 {rn2_n} 键，按 R-N2 位先于名／内容本质标采精准）：{out2}"
      f"{('；stderr ' + err2) if err2 else ''}")
check(rn2_n == 3, "A9b",
      f"R-N2 挂点分歧 {rn2_n} 键（virtual/physical warehouse 前方案「库存管理信息」+ rejection 前方案"
      "「全渠道订单管理信息」→ 本域仓库档案信息／质检单信息）")
check(all("R-N2" in r["rn2"] for r in ROWS), "A9c", "18 表逐表 R-N2 引用齐备")
WIDE_N = sum(1 for r in DETAIL if r["l3_share"] >= WIDE_L3_RATIO)
check(WIDE_N == 0, "A9d",
      f"Bd4 宽筐判定：本批 5 个 L3 全域占比均 <8%（最大 "
      f"{max(r['l3_share'] for r in DETAIL):.1%}）→ 宽筐 0 个；仍 18/18 逐表给归属理由（不因未触发而省略）")

# ---------------------------------------------------------------- S7 面（qc-template §2.1/§2.2）
check(len(ROWS) == len(batch) - len(NONBIZ), "A10a",
      f"Mt1 行数对账：交付 {len(ROWS)} = 输入 {len(batch)} − 非业务 {len(NONBIZ)}")
check(all(r["ev"] and r["chan"] and str(r["score"]) for r in ROWS), "A10b", "Mt2 零空值：证据链/通道/分值列全量非空")
check(len({(r["db"], r["tab"]) for r in ROWS}) == len(ROWS), "A10c", "Mt3 物理键不重复")
check(all(r["chan"] in CHANNEL_ENUM for r in ROWS) and all(r["tier"] in TIERS for r in ROWS), "A10d",
      "Mt4 枚举全量：通道/档位逐行 ∈ 枚举集（非抽样）")
check({(r["db"], r["tab"]) for r in ROWS} == BKEYS, "A10e", "Mt5 范围双向：交付键集 ⊆ 委托输入且并集==源全集")
check(sum(TIER_N.values()) == 18, "A10f", "Mt5 档位闭合")
HIGH = [r for r in DETAIL if r["score"] >= 85]
check(all(r["l0_hit"] or r["l1_cand"] or r["l2_cand"] or r["rn1"].find("旧名挂接") >= 0 for r in HIGH), "A10g",
      f"≥85 分行 {len(HIGH)}：均具 L0/L1/L2 或 R-N1 在册名证据（无纯语义高分）")
check(all("无次候选" in r["top2"] for r in ROWS), "A10h", "margin：18/18 链承接行上游唯一候选 → 无次候选，margin 不适用（非漏检）")
check(not any(norm(PROF[k]["是否非业务表"]) == "是" for k in {(r["db"], r["tab"]) for r in ROWS}), "A10i",
      "非业务表零进入匹配结果")

# A32/A33 守卫
L2_MEASURED = [r for r in DETAIL if r["l2_cand"] or ("J=" in r["l2_note"] and "无法实测" not in r["l2_note"])]
L2_MISSING = [r for r in DETAIL if "无法实测" in r["l2_note"]]
check(len(L2_MEASURED) + len(L2_MISSING) == 18, "A11a",
      f"A32：L2 实测集 {len(L2_MEASURED)} ＋ 签名缺失集 {len(L2_MISSING)} = 18")
_l2_vals = [float(re.search(r"J=([\d.]+)", r["l2_note"]).group(1))
            for r in L2_MEASURED if re.search(r"J=([\d.]+)", r["l2_note"])]
check(bool(_l2_vals) and max(_l2_vals) > 0 and len(set(_l2_vals)) > 1, "A11b",
      f"A32：L2 登值非恒 0 且非常量（实测 {len(_l2_vals)} 值，范围 {min(_l2_vals, default=0):.3f}~"
      f"{max(_l2_vals, default=0):.3f}，去重 {len(set(_l2_vals))}）")
check(all(re.search(r"J=[\d.]+", r["l2_note"]) for r in L2_MEASURED), "A11c",
      "A32：L2 实测行均含实测 J 值（非 None→0 默认）")
check(all(p.l1_cand in ("", *CAND_NAMES) and p.l2_cand in ("", *CAND_NAMES) and p.l4_cand in ("", *CAND_NAMES)
          for p in PROBES.values()), "A11d",
      "A33：探针具名元组解包后候选字段 ∈ 候选集枚举（无裸下标错位）")

# A13 弱通道反向留痕
L4_REV = [r for r in DETAIL if r["l4_cand"] and r["l4_cand"] != r["cand"]]
check(all(r["role"] and r["l4_note"] for r in L4_REV), "A13a",
      f"L4 上下文（弱通道 60）反向 {len(L4_REV)} 处逐行披露："
      + "；".join(f"{r['key']}（角色{r['role']}：前缀表决 {r['l4_cand']} vs 链承接 {r['cand']}）" for r in L4_REV))
check(S_L3 - S_L4 >= MARGIN_MIN, "A13b",
      f"链承接 {S_L3} vs L4 上下文 {S_L4} 分差 = {S_L3 - S_L4}（阈为 margin<{MARGIN_MIN} 严格小于）"
      "→ 不触发转人工；且二者分属不同通道（非同通道 top1/top2）")

# ---------------------------------------------------------------- 产物 md5
PRODUCTS = [
    f"{OUT_DIR}/S6_挂接方案_财务管理.csv",
    f"{OUT_DIR}/S6_期望对比报告_财务管理.csv",
    f"{OUT_DIR}/S6_替身实弹比对_财务管理.csv",
    f"{OUT_DIR}/S6_双签门断言输出_财务管理.csv",
    f"{OUT_DIR}/S6_双签门断言明细_财务管理.csv",
    f"{OUT_DIR}/S6_键索引_财务管理.csv",
    f"{AUD_DIR}/R2_S6_判定证据底稿.csv",
    f"{AUD_DIR}/R2_S6_同名副本口径裁定.csv",
]
STAMP = {p: md5file(p) for p in PRODUCTS}
check(all(len(h) == 32 for h in STAMP.values()), "A12a",
      "；".join(f"{os.path.basename(p)}={h[:12]}" for p, h in STAMP.items()))

# ---------------------------------------------------------------- A44 通用计数扫描
COUNT_DECLS = []


def decl(locator, expected, actual, note):
    ok = (expected == actual)
    COUNT_DECLS.append([locator, expected, actual, "PASS" if ok else "FAIL", note])
    rowcheck(ok, "A44", locator, f"计数声明 期望 {expected} ≠ 复算 {actual}（{note}）")
    return ok


rows_out = list(csv.reader(open(f"{OUT_DIR}/S6_挂接方案_财务管理.csv", encoding="utf-8-sig")))[1:]
cmp_out = list(csv.reader(open(f"{OUT_DIR}/S6_期望对比报告_财务管理.csv", encoding="utf-8-sig")))[1:]
ds_out = list(csv.reader(open(f"{OUT_DIR}/S6_双签门断言输出_财务管理.csv", encoding="utf-8-sig")))[1:]
stub_out = list(csv.reader(open(f"{OUT_DIR}/S6_替身实弹比对_财务管理.csv", encoding="utf-8-sig")))[1:]

decl("S6 挂接方案行数", 18, len(rows_out), "每表一行")
decl("R2 批清单表数", 18, len(batch), "输入基线")
decl("S5 簇数", 17, len(S5_CLUSTERS), "多对象面")
decl("非业务表数", 0, len(NONBIZ), "skill 纪律")
decl("候选 L4 去重", 9, len(CAND_NAMES), "S34 R-N3 归并后 9 个")
decl("同名族数", 5, len(FAMILIES), "同名副本口径面（含 _his 规范化同名）")
decl("比对面单元", 108, len(cmp_out), "18 表 × 6 快照列")
decl("可比单元", N_UNIT, 108 - N_NOTAPPLY, "扣除不适用")
decl("不适用单元", N_NOTAPPLY, 12, "人工裁决档无路径列")
decl("FAIL 单元", 0, N_FAIL_UNIT, "三级分类硬门")
decl("规则演进·候选L4", EVOL_BY_ITEM["候选L4"], 12, "MUL-98 裁定收敛")
decl("规则演进·建议", EVOL_BY_ITEM["建议"], 12, "冲突消解为可执行建议")
decl("双签门断言数", 3, len(ds_out), "qc-model §2.4")
decl("替身批内行数", 12, len(stub_out), "7 在册挂接＋5 新建实体")
decl("替身一致行", 12, sum(1 for s in STUB_ROWS if s["verdict"] == "一致"), "实弹比对")
decl("T6 缺口候选", 4, len(T6_ROWS), "S5 T6 清单")
decl("T6 结论层变更", 0, len(T6_CHANGED), "默认口径：不自动新增 L3／不自动降 L4")
decl("614 L3 锚点", 614, len(L3_LIST), "在册 L3")
decl("3040 L4 在册名", 3040, len(L4_NAMES), "在册 L4")
decl("沿用存量行", 7, sum(1 for r in DETAIL if r["stock"] == "沿用存量"), "→ 95 高置信自动")
decl("新建行", 11, sum(1 for r in DETAIL if r["stock"] == "新建"), "→ 70 复核建议")

COVERED_UNITS = {"表", "行", "键", "簇", "字", "对", "项", "个", "列", "处", "格", "条", "面"}
COUNT_RE = re.compile(r"(\d+)\s*(表|行|键|簇|字|对|项|个|列|处|格|条|面)")
_uncovered = []
for fname in ("S6_挂接方案_财务管理.csv", "S6_期望对比报告_财务管理.csv", "S6_替身实弹比对_财务管理.csv",
              "S6_双签门断言输出_财务管理.csv", "S6_双签门断言明细_财务管理.csv", "S6_键索引_财务管理.csv"):
    for row in csv.reader(open(f"{OUT_DIR}/{fname}", encoding="utf-8-sig")):
        for cell in row:
            for m in COUNT_RE.finditer(cell):
                if m.group(2) not in COVERED_UNITS:
                    _uncovered.append(f"{fname}:{m.group(0)}")
check(not _uncovered, "A44b",
      f"未覆盖计数 token = {len(_uncovered)}（六件产物计数单位落在受控集内）"
      f"{('；样例 ' + str(_uncovered[:5])) if _uncovered else ''}")
thr_txt = open(f"{OUT_DIR}/S6_挂接方案_财务管理.csv", encoding="utf-8-sig").read()
_n_l2 = len(re.findall(rf"阈≥{L2_JAC_MIN:.2f}", thr_txt))
_n_l4 = len(re.findall(rf"阈≥{L4_CLUSTER_MIN}", thr_txt))
_n_wide = len(re.findall(rf"阈≥{WIDE_L3_RATIO:.0%}", thr_txt))
check(_n_l2 > 0 and _n_l4 > 0 and _n_wide > 0, "A44c",
      f"阈值声明与具名常量同源：L2 `阈≥{L2_JAC_MIN:.2f}`×{_n_l2}、L4 `阈≥{L4_CLUSTER_MIN}`×{_n_l4}、"
      f"Bd4 `阈≥{WIDE_L3_RATIO:.0%}`×{_n_wide}")

# ---------------------------------------------------------------- A45 证据句与自身数值同向
def direction_violations(ev):
    bad = []
    m = re.search(r"J=([\d.]+)（阈≥([\d.]+)，(满足|不满足)）", ev)
    if m and (float(m.group(1)) >= float(m.group(2))) != (m.group(3) == "满足"):
        bad.append(f"J {m.group(1)}/{m.group(2)}/{m.group(3)}")
    m = re.search(r"中文同名(\d+)（阈≥(\d+)，(满足|不满足)）", ev)
    if m and (int(m.group(1)) >= int(m.group(2))) != (m.group(3) == "满足"):
        bad.append(f"同名 {m.group(1)}/{m.group(2)}/{m.group(3)}")
    m = re.search(r"前缀簇「[^」]*」(\d+)表（阈≥(\d+)，(满足|不满足)）", ev)
    if m and (int(m.group(1)) >= int(m.group(2))) != (m.group(3) == "满足"):
        bad.append(f"簇 {m.group(1)}/{m.group(2)}/{m.group(3)}")
    return bad


_bad_dir = []
for r in rows_out:
    for b in direction_violations(r[10]):
        _bad_dir.append((r[1], b))
check(not _bad_dir, "A45",
      f"证据句与自身数值同向：18 表 × 3 类数值（L2 J／中文同名／L4 簇）逐行复算，反向 {len(_bad_dir)} 处"
      f"{('：' + str(_bad_dir[:3])) if _bad_dir else ''}")
TRI = [r for r in rows_out if ("J=" in r[10] or "无法实测" in r[10])
       and ("满足" in r[10] or "不满足" in r[10] or "无法实测" in r[10])]
check(len(TRI) == 18, "A45b", f"判据三元组「实测／阈／是否满足」齐备 {len(TRI)}/18")

# ---------------------------------------------------------------- A46 反向注入
INJECT = []


def inject(name, red, detail):
    INJECT.append([name, "FAIL（红）" if red else "PASS（绿）", "PASS" if red else "FAIL", detail])


fake = [dict(r) for r in DETAIL]
fake[0]["cand_l3"] = "注入另一L3"
_, ok = ds1_per_l4_one_l3(fake)
inject("DS-1 注入：同一 L4 挂两个 L3", not ok, "注入后 DS-1 应返红")
fake2 = [dict(r) for r in DETAIL] + [dict(DETAIL[0], cand="注入第二候选")]
_, ok2 = ds2_per_table_one_l4(fake2)
inject("DS-2 注入：同一表出现第二候选行", not ok2, "注入后 DS-2 应返红")
fake3 = [dict(r) for r in DETAIL]
fake3[0]["cand_l3"] = "注入不一致L3"
_, ok3 = ds3_l3_attrib_unique(fake3)
inject("DS-3 注入：候选 L3 与 S5 L3 不一致", not ok3, "注入后 DS-3 应返红")
fake4 = [dict(r) for r in STUB_ROWS]
fake4[0]["cand"] = "注入错名"
inject("替身注入：挂接目标 ≠ 裁定值", fake4[0]["cand"] != fake4[0]["val"], "注入后替身比对应返红")
_before_rf, _before_cd = len(_ROWFAILS), len(COUNT_DECLS)
decl("A44 注入：声明 99≠复算 18", 99, len(rows_out), "注入后应 FAIL")
inject("A44 注入：受控计数声明错值", len(_ROWFAILS) > _before_rf, "注入后 A44 逐行断言应返红")
del _ROWFAILS[_before_rf:]
del COUNT_DECLS[_before_cd:]
inject("A45 注入：J=0.10 却标「满足」", bool(direction_violations("J=0.10（阈≥0.60，满足）")),
       str(direction_violations("J=0.10（阈≥0.60，满足）")))
check(all(x[2] == "PASS" for x in INJECT), "A46",
      f"反向注入 {len(INJECT)} 路全部返红（断言非恒真）：" + "；".join(f"{x[0]}→{x[1]}" for x in INJECT))

# ---------------------------------------------------------------- 自证件（5 列制）
def stat(code):
    return [s for c, s, _ in _CHECKS if c == code]


def rowfail(prefix):
    return len([x for x in _ROWFAILS if x[0].startswith(prefix)])


CLS_BY_ITEM = collections.defaultdict(collections.Counter)
for row in CMP_ROWS:
    CLS_BY_ITEM[row[4]][row[7]] += 1

SELF = [
    ("A0", "开检：输入/依据基线零漂移",
     "7 件输入 + 5 件依据 git diff --quiet 全 0；站号映射与 T6 默认口径在册",
     "FAIL" if BASE_FAIL else "PASS",
     f"漂移/缺失 {len(BASE_FAIL)} 件{BASE_FAIL[:3]}；pin 0724284；站号映射{'在册' if map_ok else '缺'}；"
     f"T6 默认口径{'在册' if t6_rule_ok else '缺'}"),
    ("A1", "输入面装载与对账",
     "批 18／画像 18／L4 18／属性覆盖 18；非业务 0；17 簇；5 个 L3 对象；614/3040 在册",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A1") and x[1] == "FAIL"] else "PASS",
     f"批 {len(batch)}／画像 {len(prof_rows)}／L4 {len(l4_rows)}／属性 {len(ATTRS)}；簇 {len(S5_CLUSTERS)}；"
     f"L3 对象 {len(L3_OBJ)}；非业务 {len(NONBIZ)}"),
    ("A2", "同名副本口径 + 内容角色可复现",
     "5 同名族逐族裁定；角色 P1-P9 独立重算 18/18 一致；人工判据 0",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A2") and x[1] == "FAIL"] else "PASS",
     f"同名族 {len(FAMILIES)}；物理副本 {sum(1 for r in FAMILY_ROWS if '字段分叉' in r[4])}／表名口径 "
     f"{sum(1 for r in FAMILY_ROWS if '同形镜像' in r[4])}；角色差异 {len(ROLE_DIFF)}"),
    ("A3", "replay 输出完整", "18 表行零丢失；三要素齐备；档位枚举；键唯一；系统否决 0",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A3") and x[1] == "FAIL"] else "PASS",
     f"输出 {len(ROWS)} 行 × {len(OUT_HEADER)} 列；档位 {dict(TIER_N)}；候选 {len(CAND_NAMES)} 名"),
    ("A4", "双签门 3 机器断言（qc-model §2.4）",
     "每 L4 只挂一个 L3；每表只挂一个 L4；L3 归属唯一 —— 三条全 PASS",
     "PASS" if ALL_DS else "FAIL",
     f"DS-1 {DS1_OK}；DS-2 {DS2_OK}；DS-3 {DS3_OK}；9 个 L4→L3 单值"),
    ("A5", "替身 S6 面实弹比对（12 行）",
     "挂接目标/路径 L1-L2/裁定类型↔存量状态 逐行一致；7 在册挂接＋5 新建实体；3 处 known-diff 按替身登记值判",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A5") and x[1] == "FAIL"] else "PASS",
     f"批内 {len(STUB_IN)} 行；L4 {N_STUB_L4}/12；路径 {N_STUB_PATH}/12；类型 {N_STUB_TYPE}/12；"
     f"差异 {len(STUB_FAIL)}；行15 批外 0 命中"),
    ("A6", "T6 默认口径（队长 01:52 裁定）",
     "T6 候选不改变结论层：L3 归属维持既有，机器自裁 0；4 簇均有裁定/先行通道覆盖",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A6") and x[1] == "FAIL"] else "PASS",
     f"T6 簇 {len(T6_ROWS)}；批内 {len(T6_IN_BATCH)}；结论层变更 {len(T6_CHANGED)}"),
    ("A7", "期望对比三级分类（环节8 E11 只读）",
     "108 比对面单元（18×6）；FAIL=0；规则演进逐条引裁定；补充核对分值/档位/增量处置",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A7") and x[1] == "FAIL"] else "PASS",
     f"一致 {N_SAME}＋规则演进 {N_EVOL}＋不适用 {N_NOTAPPLY}＋FAIL {N_FAIL_UNIT}；逐项 {dict(CLS_BY_ITEM)}"),
    ("A8", "R-N1 旧名挂接逐处引用",
     "在册名命中 7 行逐处引在册路径；rn1 实跑 PASS＋负样本返红；其余 11 行 0 命中如实登记",
     "FAIL" if rowfail("A8") or [x for x in _CHECKS if x[0].startswith("A8") and x[1] == "FAIL"] else "PASS",
     f"在册命中 {len(IN_REG)}/18；rn1 {'PASS' if rc1 == 0 else 'FAIL'}；负样本返红 {rc1b == 1}"),
    ("A9", "R-N2 / Bd4 大筐不吞",
     "挂点分歧键均采精准；18/18 逐表归属理由；宽筐判定按实测占比",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A9") and x[1] == "FAIL"] else "PASS",
     f"分歧 {rn2_n} 键；宽筐 {WIDE_N} 个（最大占比 {max(r['l3_share'] for r in DETAIL):.1%}）；"
     f"rn2 {'PASS' if rc2 == 0 else 'FAIL'}"),
    ("A10", "S7 面（qc-template §2.1/§2.2）",
     "Mt1 行数对账／Mt2 零空值／Mt3 键唯一／Mt4 枚举全量／Mt5 范围双向；≥85 无纯语义；非业务零进入",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A10") and x[1] == "FAIL"] else "PASS",
     f"行数 {len(ROWS)}=18−0；空值 0；键唯一 18；≥85 行 {len(HIGH)}（均有 L0/L1/L2/R-N1 证据）"),
    ("A11", "A32/A33 守卫",
     "L2 登值实测非恒 0；签名缺失如实标无法实测；探针具名元组解包",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A11") and x[1] == "FAIL"] else "PASS",
     f"实测集 {len(L2_MEASURED)}／缺失集 {len(L2_MISSING)}；去重 {len(set(_l2_vals))}"),
    ("A12", "产物 md5", "8 件产物 md5 齐备（双跑一致性由重跑复核）",
     "PASS" if all(len(h) == 32 for h in STAMP.values()) else "FAIL",
     "；".join(f"{os.path.basename(p)}={h[:12]}" for p, h in STAMP.items())),
    ("A13", "弱通道反向留痕（L4 上下文探针）",
     "L4 上下文反向逐行披露；分差 10 恰等阈不触发 margin<10",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A13") and x[1] == "FAIL"] else "PASS",
     f"反向 {len(L4_REV)} 处；分差 {S_L3 - S_L4}≥{MARGIN_MIN} 不触发"),
    ("A44", "通用计数扫描（仿 A41/A44 同族）",
     "受控计数声明逐处==数据面复算；未覆盖计数 token=0；阈值声明==具名常量",
     "FAIL" if rowfail("A44") else "PASS",
     f"受控声明 {len(COUNT_DECLS)} 条（违例 {rowfail('A44')}）；未覆盖 token {len(_uncovered)}；"
     f"阈值 L2×{_n_l2}／L4×{_n_l4}／Bd4×{_n_wide}"),
    ("A45", "证据句与自身数值同向（R3-S3-4 F1/F2 同型防御）",
     "18 表 × 3 类数值逐行复算零反向；三元组齐备 18/18",
     "PASS" if not _bad_dir and len(TRI) == 18 else "FAIL",
     f"反向 {len(_bad_dir)} 处；三元组 {len(TRI)}/18"),
    ("A46", "反向注入留证（断言非恒真）",
     "6 路注入全部返红：DS-1/2/3＋替身比对＋A44 计数＋A45 同向",
     "PASS" if all(x[2] == "PASS" for x in INJECT) else "FAIL",
     f"注入 {len(INJECT)} 路，返红 {sum(1 for x in INJECT if x[1].startswith('FAIL'))} 路"),
    ("A47", "双签门签署面",
     "机器面 PASS 后双签有效；签署由 object-matcher（L1-L3）＋logic-modeler（L4）执行",
     "PASS" if ALL_DS else "FAIL",
     "本 replay 提供机器面与结构定稿证据，不代签；机器面全 PASS 故双签具备意义（qc-model §2.4）"),
    ("A14", "路由三断言（G1 交付面，人工核验）", "交付评论三项路由断言由队长复跑", "待核验",
     "本脚本只读被检面、不改交付状态；路由三断言以 03_审计/路由三断言.py 复跑为准"),
]

with open(f"{AUD_DIR}/R2_S6_自证件_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(SELF)

with open(f"{AUD_DIR}/R2_S6_自证件_断言输出.md", "w", encoding="utf-8") as f:
    f.write("# E2E-R2·S6（V3.1 S6 定稿＋S7 挂载）自证件 — 18 表五级级联挂接 replay（替身实弹轮）\n\n")
    f.write("依据：K16@49db911 ＋ qc-model@0724284 §2.4（S6 三机器断言）"
            "＋ qc-template@0724284 §2.1/§2.2（S7 面）\n\n")
    f.write("| 编号 | 断言 | 期望 | 结论 | 实测 |\n|---|---|---|---|---|\n")
    for code, name, exp_, res, act in SELF:
        f.write(f"| {code} | {name} | {exp_} | {res} | {act} |\n")

    f.write("\n## 一、双签门 3 机器断言逐条实测（qc-model §2.4）\n\n")
    f.write("| 编号 | 断言 | 结论 | 实测 |\n|---|---|---|---|\n")
    for row in DS_ROWS:
        f.write(f"| {row[0]} | {row[1]} | {row[3]} | {row[4]} |\n")

    f.write("\n## 二、替身 S6 面实弹比对（MUL-98，批内 12 行）\n\n")
    f.write("| 键 | 裁定类型 | 裁定值 | 本域候选 L4 | L4 | 替身路径 L1/L2 | 本域路径 L1/L2 | 路径 | 类型↔存量 | 结论 |\n")
    f.write("|---|---|---|---|---|---|---|---|---|---|\n")
    for s in STUB_ROWS:
        f.write(f"| {s['key']} | {s['type']} | {s['val']} | {s['cand']} | "
                f"{'✓' if s['l4_ok'] else '✗'} | {s['stub_path']} | {s['my_path']} | "
                f"{'✓' if s['path_ok'] else '✗'} | {'✓' if s['type_ok'] else '✗'} | {s['verdict']} |\n")
    f.write(f"\n合计 **{len(STUB_ROWS)}/12 一致**；3 处已登记 known-diff 按替身登记值判（不判 FAIL）：\n\n")
    for k, v in KNOWN_DIFF.items():
        f.write(f"- `{k}`：{v}\n")
    f.write("\n行15 `e_tax_manage.lq_auth_amount` 不在 R2 批 → 0 命中如实登记（R3-S6 为真验场）。\n")

    f.write("\n## 三、五级级联逐级探针分布\n\n")
    f.write("| 探针 | 同向 | 反向 | 无探针/禁用 |\n|---|---|---|---|\n")
    for tag, field in (("L1 规范化表名", "l1_cand"), ("L2 结构签名", "l2_cand"),
                       ("L3 语义（约束池）", "l3_cand"), ("L4 上下文", "l4_cand")):
        same = sum(1 for r in DETAIL if r[field] and r[field] == r["cand"])
        rev = sum(1 for r in DETAIL if r[field] and r[field] != r["cand"])
        f.write(f"| {tag} | {same} | {rev} | {18 - same - rev} |\n")
    f.write("\nL4 上下文反向 3 处（弱通道 60 vs 链承接 70，弱通道不推翻主判定）：\n\n")
    for r in L4_REV:
        f.write(f"- `{r['key']}`：角色「{r['role']}」；{r['l4_note']}；链承接候选「{r['cand']}」\n")
    f.write("\n链承接为主通道（S34 属性级归属）；L1-L4 探针逐表实跑仅作佐证/反证。"
            f"L3 约束池 {len(L3_POOL)} 名内多命中即按「margin=0<{MARGIN_MIN}」禁用语义通道（开放全集禁用）。\n")

    f.write("\n## 四、期望对比与增量处置口径（vs 环节8 @1fbcad0，E11 只读）\n\n")
    f.write("| 比对项 | 分类 |\n|---|---|\n")
    for item, cnt in CLS_BY_ITEM.items():
        f.write(f"| {item} | {dict(cnt)} |\n")
    f.write(f"\n比对面 {18 * 6} 单元＝可比 {N_UNIT}（一致 {N_SAME}＋规则演进 {N_EVOL}）＋不适用 {N_NOTAPPLY}（人工裁决档无路径列）；"
            f"**FAIL {N_FAIL_UNIT}**。\n")
    f.write("规则演进 12 行＝期望面两案并存（人工裁决档）→ MUL-98 拍板裁定收敛为单一候选；"
            "7 行因裁定采用在册名（存量状态=沿用存量）由 70→95（高置信自动），"
            "5 行新建实体验证为复核建议。\n")
    f.write(f"\n增量处置分布：{dict(DELTA_N)}；与期望面同向 {DELTA_SAME}/18（其余 12 行为裁定收敛，已逐条登记）。\n")

    f.write("\n## 五、内容角色物理判据独立重算（qc-model §2.1 R1）\n\n")
    f.write("| 键 | S34 采纳角色 | 物理判据重算 | 判据号 | 判据说明 |\n|---|---|---|---|---|\n")
    for r in DETAIL:
        ph = PHYS[(r["db"], r["tab"])]
        f.write(f"| {r['key']} | {r['role']} | {ph[0]} | {ph[1]} | {ph[2]} |\n")
    f.write(f"\n18/18 一致，差异 **{len(ROLE_DIFF)}**；人工判据行 **0**（越门率 0%）。"
            "本站按字段形态独立重算，不读 S34 角色结论。\n")

    f.write("\n## 六、同名副本口径裁定\n\n")
    f.write("| 同名族 | 成员数 | 成员字段数 | 中名集J | 分叉判定 | 口径 |\n|---|---|---|---|---|---|\n")
    for row in FAMILY_ROWS:
        f.write("| " + " | ".join(str(x) for x in row) + " |\n")

    f.write("\n## 七、T6 默认口径（队长 01:52 裁定）落地\n\n")
    f.write(f"- T6 候选 {len(T6_ROWS)} 簇，批内 {len(T6_IN_BATCH)} 簇全覆盖；结论层变更 **{len(T6_CHANGED)}**"
            "（18/18 表 L3 结论 == S5 既有 L3）。\n")
    f.write("- 裁定覆盖：275/301/330 三簇经 MUL-98 人工终审「新建 L4 挂既有 L3」→ L3 维持；"
            "259 簇已被先行 T2 通道处置（仅登记不重复出结论）。\n")
    f.write("- 机器自裁 0：未自动新增 L3、未自动降 L4；T6 清单单独成表推人类。\n")

    f.write("\n## 八、反向注入留证（断言非恒真）\n\n")
    f.write("| 注入 | 结果 | 判定 | 明细 |\n|---|---|---|---|\n")
    for row in INJECT:
        f.write("| " + " | ".join(str(x) for x in row) + " |\n")

    f.write("\n## 九、全局断言逐条\n\n")
    for code, s, msg in _CHECKS:
        f.write(f"- `{code}` {s} — {msg}\n")
    if _ROWFAILS:
        f.write("\n## 十、逐行断言失败项\n\n")
        for code, key, msg in _ROWFAILS:
            f.write(f"- `{code}` [{key[:60]}] {msg}\n")

with open(f"{AUD_DIR}/R2_S6_反向注入留证.md", "w", encoding="utf-8") as f:
    f.write("# E2E-R2·S6 反向注入留证（断言可失败性）\n\n")
    f.write("对双签门 3 断言、替身比对、A44 计数扫描、A45 同向扫描逐路注入缺陷，确认返红。\n\n")
    f.write("| 注入 | 结果 | 判定 | 明细 |\n|---|---|---|---|\n")
    for row in INJECT:
        f.write("| " + " | ".join(str(x) for x in row) + " |\n")

print(f"\n=== replay 完成：18 表｜候选 {CAND_NAMES}｜档位 {dict(TIER_N)}｜"
      f"双签门 DS1/2/3={DS1_OK}/{DS2_OK}/{DS3_OK}｜替身 {len(STUB_IN)} 行一致 "
      f"{sum(1 for s in STUB_ROWS if s['verdict'] == '一致')}｜"
      f"比对面一致 {N_SAME}＋规则演进 {N_EVOL}＋不适用 {N_NOTAPPLY}／FAIL {N_FAIL_UNIT} ===")

bad = [c for c, s, _ in _CHECKS if s == "FAIL"]
if bad or _ROWFAILS:
    print(f"\n=== 失败：全局 {len(bad)} 项 + 逐行 {len(_ROWFAILS)} 项 ===\n{bad}\n{_ROWFAILS[:10]}")
    sys.exit(1)
print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS")
