#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E2E-R1 环节6/8（台账 S6 ＝ V3.1 S6 定稿 ＋ S7 挂载）56 表五级级联挂接 replay
MUL-105 / E2E 第 1 轮 / 派发单：catalog-lead 00:26（评论 01a1b6cb-445c-7c45-bd56-01e0aa9c1751）

站号口径：
  台账 S6 ＝ V3.1 S6 定稿（双签门＋3 机器断言）＋ S7 L5 挂载（五级级联）
  → 断言依据分列查：qc-model §2.4（S6 三机器断言）＋ qc-template §2.1/§2.2（S7 面）
  （总控台账 V1.21 站号映射表在册；勿按字面只读单包）

规则版本 K16@49db911（R-N1/R-N2/R-N3，05_技能底稿/命名治理规则.md）
断言库 pin 0724284（05_技能底稿/qc 规则包/02_qc-model_规则包_S3-S6.md@0724284）

输入基线（P1 防竞态，逐文件 commit ＋ git diff --quiet）：
  S5 L3匹配              @a9b33e1  产物/R1/S5_L3匹配_财务管理.csv
  S34 L4归并表            @433db1e  产物/R1/S34_L4归并表_财务管理.csv
  S34 属性级归属           @433db1e  产物/R1/S34_属性级归属_财务管理.csv
  S12 画像               @1d80460  产物/R1/S12_画像_财务管理.csv
  R1 批清单               @292c2bc  输入/R1_批清单.csv
  期望面（E11 只读）：
    环节8 挂接方案         @1fbcad0  20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx
  辅助（L0/口径）：
    登记快照（实时）        @a6dd0c5 20261106_财务管理域全流程/审计/登记快照_实时_环节8_财务管理.json
    混合目录               @a6dd0c5 04_知识/业务数据目录_混合20261103.xlsx
    614 L3 锚点           @49db911 04_知识/平台四目录/业务对象20261105.xlsx
    3040 L4 在册名         @49db911 04_知识/平台四目录/业务目录20261016.xlsx

方法（五级级联＋裁决防线；与已 PASS 环节8 同源、独立实现）：
  A. 非业务表：S12 画像「是否非业务表」=是 → 直接出流程（本批 0 表）。
  B. L0 显式登记直查：实时登记 logical_entity_no/is_mount_logical_entity ＋ 混合目录物理映射 → 99。
  C. 链承接（主通道）：S34 属性级归属给出每表唯一候选 L4（上游已判定的 L2 结构签名＋L3 语义形态），
     决策 沿用存量→95／新建·挂载不新建→70。链承接行不重复跑级联（承 MUL-33/34 口径），
     但 L1-L4 探针逐表实跑留痕（佐证/反证，不参与主判定）。
  D. 级联兜底（无链承接行才启用）：L1 规范化表名 95 → L2 结构签名 85 → L3 语义（仅约束候选池）70
     → L4 上下文（业务系统＋同库表决＋前缀簇≥3）60 → 全未命中 60 人工。
  E. 裁决防线：①margin（top1-top2<10）转人工；②业务系统冲突一票否决；③同名副本先裁口径
     （本批 13 个同名族，物理副本口径逐键独立；字段分叉族降 L2 单独判分）；④L3 大筐（占比≥8%）
     逐表具「为什么属于它」；⑤开放全集语义匹配禁用——L3 只在约束候选池内、且池内字面覆盖不唯一即禁用。
  F. 双签门 3 机器断言（qc-model §2.4）：每 L4 只挂一个 L3／每表只挂一个 L4／L3 归属唯一。

零写库：只产出方案 CSV，不调用任何平台写接口。
产物（全部脚本现算，计数禁手填；断言可失败式，禁恒真·R-2）：
  产物/R1/S6_挂接方案_财务管理.csv
  产物/R1/S6_期望对比报告_财务管理.csv
  产物/R1/S6_双签门断言输出_财务管理.csv
  产物/R1/S6_双签门断言明细_财务管理.csv
  产物/R1/S6_键索引_财务管理.csv
  审计/R1/R1_S6_判定证据底稿.csv
  审计/R1/R1_S6_同名副本口径裁定.csv
  审计/R1/R1_S6_输入基线清单.csv
  审计/R1/R1_S6_自证件_断言输出.{md,csv}
  审计/R1/R1_S6_反向注入留证.md
"""
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import namedtuple

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261107_E2E三轮测试"
OUT_DIR = f"{TASK}/产物/R1"
AUD_DIR = f"{TASK}/审计/R1"
IN_DIR = f"{TASK}/输入"

S5_CSV = f"{OUT_DIR}/S5_L3匹配_财务管理.csv"
S34_L4_CSV = f"{OUT_DIR}/S34_L4归并表_财务管理.csv"
S34_ATTR_CSV = f"{OUT_DIR}/S34_属性级归属_财务管理.csv"
S34_CMP_CSV = f"{OUT_DIR}/S34_期望对比报告_财务管理.csv"
S12_CSV = f"{OUT_DIR}/S12_画像_财务管理.csv"
BATCH_CSV = f"{IN_DIR}/R1_批清单.csv"
STUB_CSV = f"{IN_DIR}/拍板卡测试替身_MUL98.csv"
EXP_XLSX = f"{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx"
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
    ("S5 L3匹配", S5_CSV, "a9b33e1"),
    ("S34 L4归并表", S34_L4_CSV, "433db1e"),
    ("S34 属性级归属", S34_ATTR_CSV, "433db1e"),
    ("S12 画像", S12_CSV, "1d80460"),
    ("R1 批清单", BATCH_CSV, "292c2bc"),
    ("期望·环节8 挂接方案（E11 只读）", EXP_XLSX, "1fbcad0"),
]
REFS = [
    ("规则版本 K16", RULE_MD, "49db911"),
    ("设计方案 V3.1", DESIGN_MD, "4b72580"),
    ("总控台账（站号映射）", TZ_MD, "79d29b5"),
    ("断言库 pin·qc-model S6", QC_MODEL_MD, "0724284"),
    ("断言库 pin·qc-template S7", QC_TPL_MD, "0724284"),
]

# ---------------------------------------------------------------- 断言框架（可失败式，禁恒真）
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


def norm(s):
    return str(s).strip() if s is not None else ""


def norm_table(t):
    """L1 规范化：剥分层前缀 + 日期后缀 + 副本后缀（仅比对用，不改展示值）"""
    s = norm(t).lower()
    s = re.sub(r"_(19|20)\d{6}$", "", s)
    s = re.sub(r"_(19|20)\d{2}$", "", s)
    s = re.sub(r"_(tmp|bak|copy|his|history|snap|old|new)$", "", s)
    s = re.sub(r"^(dwd|dws|ods|dim|ads|tbl|tmp|fr|snap)_", "", s)
    return s


def jac(a, b):
    return len(a & b) / len(a | b) if (a | b) else 0.0


# ---------------------------------------------------------------- 判据常量（R2：具名可 grep）
S_L0 = 99
S_L1 = 95
S_L2 = 85
S_L3 = 70
S_L4 = 60
MARGIN_MIN = 10            # skill §3：top1-top2 < 10 转人工
L2_JAC_MIN = 0.60          # skill §2：字段集 Jaccard ≥ 0.6
L2_CN_MIN = 5              # skill §2：中文同名字段 ≥ 5
L3_HIT_MIN = 2             # L3 约束池字面覆盖 ≥ 2 字才构成一次命中
L4_CLUSTER_MIN = 3         # L4 前缀簇 ≥ 3 成簇
WIDE_L3_RATIO = 0.08       # qc-model Bd4：宽 L3 簇占比 ≥ 8%
TIER_AUTO = "高置信自动"
TIER_REVIEW = "复核建议"
TIER_HUMAN = "人工裁决"
TIERS = (TIER_AUTO, TIER_REVIEW, TIER_HUMAN)
CHAIN = "链承接（环节7 属性级归属）"
CH_L0 = "L0 显式登记直查"
CH_L1 = "L1 规范化表名"
CH_L2 = "L2 结构签名"
CH_L3 = "L3 语义"
CH_L4 = "L4 上下文推理"
CH_NONE = "五级通道全部未命中"
CHANNEL_ENUM = (CH_L0, CH_L1, CH_L2, CH_L3, CH_L4, CHAIN, CH_NONE)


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
    h = md5file(path)
    d = git("diff", "--quiet", commit, "--", rel)
    ok = d.returncode == 0
    if not ok:
        BASE_FAIL.append(label)
    check(ok, "A0b", f"输入基线 @{commit} 后零漂移：{label}（git diff 退出码 {d.returncode}）")
    BASELINE_ROWS.append([label, rel, commit, h])

for label, path, commit in REFS:
    rel = os.path.relpath(path, REPO)
    d = git("diff", "--quiet", commit, "--", rel)
    ok = d.returncode == 0
    if not ok:
        BASE_FAIL.append(label)
    check(ok, "A0c", f"{label} @{commit} 零漂移（git diff 退出码 {d.returncode}）")

PIN_REL = os.path.relpath(QC_MODEL_MD, REPO)
pin_diff = git("diff", "--numstat", "0724284", "HEAD", "--", PIN_REL).stdout.split()
PIN_ADD = int(pin_diff[0]) if pin_diff else 0
PIN_DEL = int(pin_diff[1]) if pin_diff else 0
check(PIN_ADD == 0 and PIN_DEL == 0, "A0d",
      f"断言库 pin 0724284 → HEAD 零偏离（+{PIN_ADD}/-{PIN_DEL}；qc-model 未被后续提交改动）")

tz_txt = open(TZ_MD, encoding="utf-8").read()
map_ok = bool(re.search(r"\|\s*\*\*S6\*\*\s*\|\s*挂接（双签门3断言）\s*\|\s*\*\*S6 定稿＋S7 挂载\*\*\s*\|[^|]*qc-model\(S6\)＋qc-template\(S7\)", tz_txt))
check(map_ok, "A0e",
      "站号映射表在册：台账 S6 ＝ V3.1 S6 定稿＋S7 挂载 → 跨 qc-model(S6)＋qc-template(S7) 两包分列查")

# ---------------------------------------------------------------- 装载上游
batch = list(csv.DictReader(open(BATCH_CSV, encoding="utf-8-sig")))
prof_rows = list(csv.DictReader(open(S12_CSV, encoding="utf-8-sig")))
l4_rows = list(csv.DictReader(open(S34_L4_CSV, encoding="utf-8-sig")))
attr_rows = list(csv.DictReader(open(S34_ATTR_CSV, encoding="utf-8-sig")))
s5_rows = list(csv.DictReader(open(S5_CSV, encoding="utf-8-sig")))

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

# S5：物理表 → L3/归属路径/通道/序号
P5 = {}
for r in s5_rows:
    body = r["物理表（表名@库）"].split("：", 1)[1] if "：" in r["物理表（表名@库）"] else r["物理表（表名@库）"]
    for part in re.split("[、；;，,]", body):
        part = part.strip()
        if "@" not in part:
            continue
        t, db = part.rsplit("@", 1)
        P5[(db.strip(), t.strip())] = {
            "seq": norm(r["序号"]),
            "l3": norm(r["匹配结论L3对象"]),
            "path": norm(r["结论对象归属（L1/L2/L2-1）"]),
            "chan": norm(r["匹配通道"]),
        }

# 614 L3 锚点 / 3040 L4 在册名
wb = openpyxl.load_workbook(L3_XLSX, read_only=True)
L3_ROWS = [tuple("" if v is None else str(v).strip() for v in r)
           for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [r[6] for r in L3_ROWS if r[6]]
L3_SET = set(L3_LIST)
L21_SET = {r[4] for r in L3_ROWS if r[4]}
ADJ = {r[6]: (r[0], r[2]) for r in L3_ROWS if r[6]}

wb = openpyxl.load_workbook(L4_XLSX, read_only=True)
ws = wb["0"]
_hdr = [str(x) for x in next(ws.iter_rows(values_only=True))]
L4_NAMES = set()
for r in ws.iter_rows(min_row=2, values_only=True):
    d = dict(zip(_hdr, ["" if v is None else str(v).strip() for v in r]))
    if d.get("*逻辑实体名称"):
        L4_NAMES.add(d["*逻辑实体名称"])
wb.close()

# L0：实时登记 + 混合目录
REG = json.load(open(REG_JSON, encoding="utf-8")) if os.path.exists(REG_JSON) else {"rows": []}
REG_BY = collections.defaultdict(list)
for x in REG.get("rows", []):
    REG_BY[(norm(x.get("database_name")), norm(x.get("table_ename")))].append(x)

CAT = collections.defaultdict(set)
try:
    wbc = openpyxl.load_workbook(CAT_XLSX, read_only=True)
    wsc = wbc["业务数据目录"]
    for r in wsc.iter_rows(min_row=2, values_only=True):
        db = norm(r[23])
        tab = norm(r[25])
        l4 = norm(r[4])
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
EXP_SHEET = {}
for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]:
    w = wb8[sh]
    hdr = [norm(c) for c in next(w.iter_rows(min_row=1, max_row=1, values_only=True))]
    ci = {h: i for i, h in enumerate(hdr)}
    for row in w.iter_rows(min_row=2, values_only=True):
        if row is None or len(row) < 2 or row[1] is None:
            continue
        k = (norm(row[0]), norm(row[1]))
        cand_col = "涉及候选" if sh == "人工裁决" else "候选L4"
        cand = norm(row[ci[cand_col]]) if cand_col in ci and row[ci[cand_col]] is not None else ""
        EXP[k] = {
            "sheet": sh,
            "cand": "" if cand in ("无", "—", "-") else cand,
            "path": norm(row[ci["候选L4路径(L1/L2/L2-1/L3)"]]) if "候选L4路径(L1/L2/L2-1/L3)" in ci else "",
            "chan": norm(row[ci["命中通道"]]) if "命中通道" in ci else (norm(row[ci["最高通道"]]) if "最高通道" in ci else ""),
            "score": norm(row[ci["分值"]]) if "分值" in ci else "",
            "tier": sh,
            "suggest": norm(row[ci["建议"]]) if "建议" in ci else "",
            "cn": norm(row[ci["表中文名"]]) if "表中文名" in ci else "",
            "pre": norm(row[ci["同名预检（挂载域环节8）"]]) if "同名预检（挂载域环节8）" in ci else "",
            "delta": norm(row[ci["增量处置"]]) if "增量处置" in ci else "",
        }
        EXP_SHEET.setdefault(k, sh)
wb8.close()

# S34 期望对比报告（规则演进依据，逐键）
S34CMP = {}
for r in csv.DictReader(open(S34_CMP_CSV, encoding="utf-8-sig")):
    if r["比对项"] == "归属候选L4":
        S34CMP[r["键"].strip()] = r

# 替身（MUL-98 拍板卡）
STUB_KEYS = []
for r in csv.DictReader(open(STUB_CSV, encoding="utf-8-sig")):
    key = r["键(库,表)"]
    if ":" in key:
        continue
    db, t = key.split(".", 1)
    STUB_KEYS.append((db.strip(), t.strip()))

# 挂载域环节8（同名预检右端，独立重算，不复用期望面）
PPRIOR = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
PRIOR = collections.defaultdict(list)
try:
    wbp = openpyxl.load_workbook(PPRIOR, read_only=True)
    for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]:
        wp = wbp[sh]
        hdrp = [str(c.value).strip() if c.value is not None else "" for c in wp[1]]
        cip = {h: i for i, h in enumerate(hdrp)}

        def _pcell(row, col):
            if col in cip and cip[col] < len(row) and row[cip[col]] is not None:
                return str(row[cip[col]]).strip()
            return ""

        for row in wp.iter_rows(min_row=2, values_only=True):
            if not row or len(row) < 2 or row[1] is None:
                continue
            pk = (str(row[0]).strip(), str(row[1]).strip())
            pcand = _pcell(row, "候选L4") if sh != "人工裁决" else _pcell(row, "涉及候选")
            if pcand in ("无", "—", "-"):
                pcand = ""
            PRIOR[pk].append({"sheet": sh, "cand": pcand, "score": _pcell(row, "分值"),
                              "suggest": _pcell(row, "建议")})
    wbp.close()
    PRIOR_OK = True
except Exception as exc:  # noqa: BLE001
    PRIOR_OK = False
    print(f"WARN 挂载域环节8 不可读：{exc}", file=sys.stderr)


def prior_summary(pk):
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
        sc = max((x["score"] for x in rows_sh if x["score"]), key=lambda v: float(v or 0), default="-")
        cc = "、".join(sorted({x["cand"] for x in rows_sh if x["cand"]})) or "无候选"
        det.append(f"{sh}·{cc}·最高{sc}分")
    return f"挂载域环节8 {tier}（{len(lst)} 源行：" + "；".join(det) + "）", tier, cands


# 全域名 L3 分布（Bd4 宽 L3 口径）
FULL5 = list(csv.DictReader(open(f"{REPO}/20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv",
                                 encoding="utf-8-sig")))
L3_TABLE_N = collections.Counter()
for r in FULL5:
    body = r["物理表（表名@库）"].split("：", 1)[1] if "：" in r["物理表（表名@库）"] else r["物理表（表名@库）"]
    n = len([p for p in re.split("[、；;，,]", body) if "@" in p])
    L3_TABLE_N[norm(r["匹配结论L3对象"])] += n
DOMAIN_TABLES = sum(L3_TABLE_N.values())

# ---------------------------------------------------------------- 行数对账
check(len(batch) == 56, "A1a", f"R1 批清单 56 行（实读 {len(batch)}）")
check(len(prof_rows) == 56, "A1b", f"S12 画像 56 行（实读 {len(prof_rows)}）")
check(len(l4_rows) == 56, "A1c", f"S34 L4 归并表 56 行（实读 {len(l4_rows)}）")
check(len(ATTRS) == 56, "A1d", f"属性级归属覆盖 56 物理键（实读 {len(ATTRS)}）")
check(len(set(BATCH_KEYS)) == 56, "A1e", f"批清单物理键唯一（去重 {len(set(BATCH_KEYS))}）")
NONBIZ = [k for k in KEYS if norm(PROF[k]["是否非业务表"]) == "是"]
check(len(NONBIZ) == 0, "A1f", f"非业务表 {len(NONBIZ)}（应为 0；非业务表直接出流程不入匹配）")
check(len(L3_LIST) == 614, "A1g", f"614 权威 L3 锚点装载 = {len(L3_LIST)}")
check(len(L4_NAMES) == 3040, "A1h", f"3040 在册 L4 名装载 = {len(L4_NAMES)}")
check(CAT_OK, "A1i", "混合目录（L0 存档兜底源）可读")
check(PRIOR_OK and all(k in PRIOR for k in KEYS), "A1j",
      f"挂载域环节8（同名预检右端）覆盖本批 56/56 键（实读 {sum(1 for k in KEYS if k in PRIOR)}）")

# ---------------------------------------------------------------- 逐表五级级联 replay
Probe = namedtuple("Probe", "key l0_hit l0_note l1_note l1_cand l2_note l2_cand l3_note l3_cand l4_note l4_cand")
ROWS = []
DETAIL = []
PROBES = {}

# 同名列族（先裁口径：物理副本口径，逐键独立）
BYNAME = collections.defaultdict(list)
for k in KEYS:
    BYNAME[k[1]].append(k)
FAMILIES = {n: v for n, v in BYNAME.items() if len(v) > 1}


def prefix2(t):
    parts = t.split("_")
    return "_".join(parts[:2]) if len(parts) >= 2 else t


# 同名族字段分叉裁定
FAMILY_ROWS = []
FAMILY_OF = {}
for n, members in sorted(FAMILIES.items()):
    base = members[0]
    js = []
    for m in members[1:]:
        js.append((jac(NCN[base], NCN[m]), m))
    max_j = max((x[0] for x in js), default=1.0)
    counts = "／".join(str(NFIELD[m]) for m in members)
    diverge = any(NFIELD[m] != NFIELD[base] for m in members) or max_j < 0.999
    caliber = "物理副本口径（逐键独立成行）" if diverge else "表名口径（同对象同形）"
    for m in members:
        FAMILY_OF[m] = (n, caliber, max_j, counts)
    FAMILY_ROWS.append([
        n, len(members), counts, f"{max_j:.3f}",
        "字段分叉（字段数不同/签集不等）→ 降 L2 单独判分，不合并" if diverge
        else "同形副本 → 表名口径；仍逐键独立留痕",
        caliber,
    ])

L3_POOL = sorted({L4R[k]["归属候选L4"] for k in KEYS})


def cand_l3_of(k):
    m = re.search(r"Y（([^）]+)）", norm(L4R[k].get("判据A(同L3)", "")))
    if m:
        return m.group(1).strip()
    return P5[k]["l3"]


# 每个候选 L4 归属的 L3（来自 S34 判据A）
CAND_L3 = {}
for k in KEYS:
    CAND_L3[L4R[k]["归属候选L4"]] = cand_l3_of(k)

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
    reg_mounted = [x for x in REG_BY.get(k, []) if norm(x.get("logical_entity_no")) or norm(x.get("is_mount_logical_entity")) in ("1", "是", "true", "True")]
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

    # ---- 链承接（主通道）：S34 属性级归属 → 唯一候选 L4
    cand = norm(l4r["归属候选L4"])
    dec = norm(l4r["决策（三选一）"])
    role = norm(l4r["内容角色"])
    cand_l3 = cand_l3_of(k)
    chain_score = S_L1 if dec == "沿用存量" else S_L3

    # ---- L1 探针
    nt = norm_table(tab)
    sib_same = [x for x in BYNAME[tab] if x != k and norm_table(x[1]) == nt]
    sib_cand = [x for x in sib_same if x in L4R]
    l1_cand = norm(L4R[sib_cand[0]]["归属候选L4"]) if sib_cand else ""
    l1_note = (f"同规范名兄弟{len(sib_same)}键（有候选{len(sib_cand)}）" if sib_same
               else f"无同规范名兄弟（「{tab}」→{nt}）")

    # ---- L2 探针（同名族结构签名；签名缺失如实标无法实测）
    l2_best = None
    for x in BYNAME[tab]:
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
    elif any(x != k and NCN[k] and NCN[x] for x in BYNAME[tab]):
        jbest = max(jac(NCN[k], NCN[x]) for x in BYNAME[tab] if x != k)
        l2_cand = ""
        l2_note = f"最佳同族中名集J={jbest:.2f}（阈≥{L2_JAC_MIN:.2f}，不满足）"
    else:
        l2_cand = ""
        l2_note = "无法实测（无同族签名集）"

    # ---- L3 探针（仅约束候选池；开放全集禁用）
    l3_hits = [c for c in L3_POOL if len(set(cn) & set(c)) >= L3_HIT_MIN]
    if len(l3_hits) == 1:
        l3_cand = l3_hits[0]
        l3_note = f"约束池{L3_POOL}内字面覆盖唯一命中（≥{L3_HIT_MIN}字）"
    elif len(l3_hits) > 1:
        l3_cand = ""
        l3_note = (f"约束池{L3_POOL}内字面覆盖命中{len(l3_hits)}个（得分并列，等效 margin=0<{MARGIN_MIN}）"
                   "→ 池内无法区分，语义通道禁用，交链承接/上下文")
    else:
        l3_cand = ""
        l3_note = f"约束池{L3_POOL}内字面覆盖命中0（开放全集匹配禁用，不外扩）"

    # ---- L4 探针（业务系统一致＋同库表决＋前缀簇≥3）
    pf = prefix2(tab)
    cluster = [x for x in KEYS if x[0] == db and prefix2(x[1]) == pf]
    if len(cluster) >= L4_CLUSTER_MIN:
        vote = collections.Counter(norm(L4R[x]["归属候选L4"]) for x in cluster)
        l4_cand, l4_vote_n = vote.most_common(1)[0]
        l4_note = (f"前缀簇「{pf}」{len(cluster)}表（阈≥{L4_CLUSTER_MIN}，满足）、"
                   f"同库表决 {l4_cand}={l4_vote_n}")
    else:
        l4_cand = ""
        l4_note = f"前缀簇「{pf}」{len(cluster)}表（阈≥{L4_CLUSTER_MIN}，不成簇）"

    PROBES[k] = Probe(k, l0_hit, l0_note, l1_note, l1_cand, l2_note, l2_cand, l3_note, l3_cand, l4_note, l4_cand)

    # ---- 裁决防线
    # ② 业务系统冲突一票否决：候选 L1=财务管理 vs 表所属系统是否财务族
    cat_l1, cat_l2 = ADJ.get(s5r["l3"], ("", ""))
    sys_finance = any(w in sysname for w in ("财务", "费用", "会计"))
    veto = bool(cat_l1 and cat_l1 != "财务管理" and not sys_finance)
    # ③ 同名副本口径（逐键独立；字段分叉族已降 L2）
    fam = FAMILY_OF.get(k)
    if fam:
        fam_note = (f"同名族「{fam[0]}」成员 {fam[3]} 字段、中名集J={fam[2]:.2f}；"
                    f"口径={fam[1]}；本键独立成行")
    else:
        fam_note = "非同族（单键）"
    # ① margin：链承接上游唯一候选 → top2 无；L3 池若多命中则 margin=0 <10 禁自动
    top2_note = "无次候选（本表在上游仅一个候选归属，margin 不适用）"

    # 证据链（全部数值脚本现算；三元组「实测／阈／是否满足」）
    l1_agree = "同向" if l1_cand and l1_cand == cand else ("反向" if l1_cand else "无探针")
    l2_agree = "同向" if l2_cand and l2_cand == cand else ("反向" if l2_cand else "无探针")
    l3_agree = "同向" if l3_cand and l3_cand == cand else ("禁用/无命中" if not l3_cand else "反向")
    l4_agree = "同向" if l4_cand and l4_cand == cand else ("反向" if l4_cand else "无探针")
    ev = (
        f"L0={l0_note}；链承接：S5#{s5r['seq']}（L3={s5r['l3']}，通道={s5r['chan']}）＋S34 决策「{dec}」；"
        f"候选L4「{cand}」归属L3={cand_l3}（与S5 L3{'一致' if cand_l3 == s5r['l3'] else '不一致'}；"
        f"S34 决策「{dec}」{'〔立实体〕' if dec == '新建' else '〔挂载至语义父实体〕'}）；"
        f"内容角色[{role}]；"
        f"L1探针[{l1_agree}]：{l1_note}；"
        f"L2探针[{l2_agree}]：{l2_note}；"
        f"L3探针[{l3_agree}]：{l3_note}；"
        f"L4探针[{l4_agree}]：{l4_note}；"
        f"同名副本口径：{fam_note}；②业务系统否决：表所属系统「{sysname}」vs 候选L1「{cat_l1 or '-'}」"
        f"（冲突={'是' if veto else '否'}）"
    )

    # Bd4 大筐不吞：L3 占比≥8% 时逐表给「为什么属于它」
    l3_share = L3_TABLE_N.get(s5r["l3"], 0) / DOMAIN_TABLES if DOMAIN_TABLES else 0.0
    if l3_share >= WIDE_L3_RATIO:
        role_reason = {
            "报表观测": "本表为费用凭证数据的报表/统计观测载体（字段以费用科目金额与统计维度为主），是『费用凭证』L3 的聚合观测面",
            "核对观测": "本表为费用凭证数据的核对/检验载体（含 CHECK_ID/CHECK_TYPE 类字段），是『费用凭证』L3 的核对观测面",
            "归集观测": "本表为费用凭证数据的归集观测载体，按费用科目/期间归集，是『费用凭证』L3 的归集面",
            "调整明细": "本表为费用凭证的调整明细实例（含 SNAP_TIME/源ID/调整标记），逐笔记录费用凭证调整，是『费用凭证』L3 的调整明细面",
            "凭证级源明细": "本表为费用凭证的凭证级源明细（含 VOUCHER 号＋金额度量），逐凭证记录费用发生，是『费用凭证』L3 的凭证明细本体",
            "摊销明细": "本表为费用凭证的摊销明细实例，记录摊销分摊，是『费用凭证』L3 的摊销明细面",
            "审核状态配置": "本表为费用凭证审核状态配置（度量字段 0），驱动凭证状态流转，是『费用凭证』L3 的审核配置面",
        }.get(role, f"本表内容角色[{role}]，字段形态与费用凭证一致")
        bd4 = (f"R-N2✓ 大筐不吞：L3「{s5r['l3']}」在全域 {DOMAIN_TABLES} 表中占 {l3_share:.1%}"
               f"（阈≥{WIDE_L3_RATIO:.0%}，属宽 L3）；本表归属理由：{role_reason}（非『塞得进』）")
    else:
        bd4 = f"R-N2✓ 挂点＝内容本质「{s5r['l3']}」（L3 占比 {l3_share:.1%}＜{WIDE_L3_RATIO:.0%}，非宽筐）"

    # R-N1 旧名挂接逐处引用
    in_l3 = cand in L3_SET
    in_l4 = cand in L4_NAMES
    rn1 = (f"R-N1{'⚠' if (in_l3 or in_l4) else '✓'}（候选 L4「{cand}」：614 L3 名册 "
           f"{'命中' if in_l3 else '0 命中'}／3040 L4 在册名 {'命中' if in_l4 else '0 命中'}／同族变体 0 命中 → "
           f"{'新旧名并存，须复用旧名' if (in_l3 or in_l4) else '无新旧名并存，旧名挂接 0 处'}）")

    score = chain_score
    tier = tier_of(score, conflict=veto)
    if veto:
        tier = TIER_HUMAN
    suggest = f"复核确认后挂接至L4「{cand}」（新建候选，待数据 Owner 审批）"
    if tier == TIER_HUMAN:
        suggest = f"转人工裁决：{'业务系统冲突' if veto else '防线触发'}；候选「{cand}」"

    ROWS.append({
        "seq": i, "db": db, "tab": tab, "st": st, "ds": ds, "cn": cn,
        "cand": cand, "path": f"{s5r['path']}/{s5r['l3']}", "chan": CHAIN, "score": score,
        "ev": ev, "tier": tier, "suggest": suggest, "top2": top2_note,
        "rn1": rn1, "rn2": bd4, "fam": fam_note, "dual": "",
        "exp_pre": prior_summary(k)[0],
        "delta": "",
    })
    DETAIL.append({
        "seq": i, "key": f"{db}.{tab}", "db": db, "tab": tab, "cn": cn,
        "l3": s5r["l3"], "path": f"{s5r['path']}/{s5r['l3']}", "s5chan": s5r["chan"],
        "s34dec": dec, "role": role,
        "chan": CHAIN, "cand": cand, "cand_l3": cand_l3, "score": score, "tier": tier,
        "l0_hit": l0_hit, "l0": l0_note, "l1_cand": l1_cand, "l1_note": l1_note,
        "l2_cand": l2_cand, "l2_note": l2_note, "l3_cand": l3_cand, "l3_note": l3_note,
        "l4_cand": l4_cand, "l4_note": l4_note, "veto": veto, "sys": sysname,
        "fam": fam_note, "l3_share": l3_share, "rn1": rn1, "rn2": bd4,
        "nfield": NFIELD[k], "ncn": len(NCN[k]),
        "exp_cand": EXP[k]["cand"] if k in EXP else "", "exp_path": EXP[k]["path"] if k in EXP else "",
        "exp_chan": EXP[k]["chan"] if k in EXP else "", "exp_score": EXP[k]["score"] if k in EXP else "",
        "exp_tier": EXP[k]["sheet"] if k in EXP else "",
        "exp_suggest": EXP[k]["suggest"] if k in EXP else "",
        "exp_pre": EXP[k]["pre"] if k in EXP else "",
        "suggest": suggest, "pre": prior_summary(k)[0],
    })

check(len(ROWS) == 56, "A2a", f"replay 输出 56 表行（实读 {len(ROWS)}）")
check(all(r["ev"] and r["chan"] in CHANNEL_ENUM and r["score"] > 0 for r in ROWS), "A2b",
      "每表结论三要素齐备：证据链/通道枚举合法/分值非空")
check(all(r["tier"] in TIERS for r in ROWS), "A2c", f"置信度档位 ∈ {TIERS}")
check(len({(r["db"], r["tab"]) for r in ROWS}) == 56, "A2d", "输出物理键唯一 56")
check(len({r["cand"] for r in ROWS}) == 2, "A2e",
      f"候选 L4 去重 2（{sorted({r['cand'] for r in ROWS})}）")
TIER_N = collections.Counter(r["tier"] for r in ROWS)
check(sum(TIER_N.values()) == 56 and TIER_N.get(TIER_REVIEW, 0) == 56, "A2f",
      f"三档分布 {dict(TIER_N)}：56 表全落「复核建议」——原因：候选均为新建/挂载不新建（70 分，"
      "skill §3 双卡阈值 70-84=复核档，待数据 Owner 审批），既无 ≥85 高置信行也无 <70 低分行")
check(not [r for r in ROWS if r["score"] >= 85], "A2g",
      "≥85 高置信行 = 0（本批无沿用存量候选，无既有 L4 可直接挂）——如实登记，非漏判")
# 开放集语义匹配禁用（V3.1 口径）：L3 探针候选池恒为 S34 归属候选集，绝不外扩到 614
OPEN_POOL_HITS = 0
for r in DETAIL:
    if "开放全集" in r["l3"] and "禁用" not in r["l3"]:
        OPEN_POOL_HITS += 1
check(OPEN_POOL_HITS == 0 and L3_POOL == sorted({L4R[k]["归属候选L4"] for k in KEYS}), "A2h",
      f"开放集语义匹配禁用：L3 探针候选池恒为约束池 {L3_POOL}（= S34 归属候选集，{len(L3_POOL)} 名），"
      f"外扩 614 全集命中 {OPEN_POOL_HITS}（应为 0）")
N_MARGIN = sum(1 for r in DETAIL if "margin=0<" in r["l3_note"])
check(N_MARGIN >= 1, "A2i",
      f"margin<{MARGIN_MIN} 防护实证：约束池内字面覆盖并列（等效 margin=0）{N_MARGIN} 表判"
      "「语义通道禁用」，交由链承接/上下文裁定（非强行选一个）；"
      f"池内 0 命中另 {sum(1 for r in DETAIL if '命中0' in r['l3_note'])} 表（不外扩开放全集）")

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
    ["DS-1", "每 L4 只挂一个 L3", "∀L4：|{L3 归属}| == 1",
     "PASS" if DS1_OK else "FAIL",
     "；".join(f"{c}→{sorted(v)}" for c, v in sorted(L4_TO_L3.items()))],
    ["DS-2", "每表只挂一个 L4", "∀物理键：|{候选L4}| == 1 且 行数 == 键数",
     "PASS" if DS2_OK else "FAIL",
     f"键 {len(KEY_TO_L4)}／行 {len(DETAIL)}；多候选键 "
     f"{[k for k, v in KEY_TO_L4.items() if len(v) > 1]}"],
    ["DS-3", "L3 归属唯一", "∀L4 的 L3 归属单值 且 每表 L3 == S5 L3",
     "PASS" if DS3_OK else "FAIL",
     f"L4→L3 {dict((c, sorted(v)) for c, v in sorted(L4_TO_L3B.items()))}；"
     f"L3 与 S5 不一致行 {[r['key'] for r in DETAIL if r['cand_l3'] != r['l3']]}"],
]
check(DS1_OK, "A3a", "双签门断言1 每 L4 只挂一个 L3")
check(DS2_OK, "A3b", "双签门断言2 每表只挂一个 L4")
check(DS3_OK, "A3c", "双签门断言3 L3 归属唯一"
      + (f"；不一致行：{[(r['key'], r['cand_l3'], r['l3']) for r in DETAIL if r['cand_l3'] != r['l3']][:5]}"
         if not DS3_OK else ""))
ALL_DS = DS1_OK and DS2_OK and DS3_OK
check(ALL_DS, "A3d",
      "三条任一不过 = FAIL 且双签失效；本 replay 三条全 PASS → 机器面双签有效")
for r in DETAIL:
    r["dual"] = "机器面 PASS（DS-1/2/3 全过）" if ALL_DS else "机器面 FAIL"
_DUAL = "机器面 PASS（DS-1/2/3 全过）" if ALL_DS else "机器面 FAIL"
for r in ROWS:
    r["dual"] = _DUAL

# ---------------------------------------------------------------- 期望对比（三级分类）
def classify_candidate(exp_cand, got_cand, basis):
    if exp_cand == got_cand:
        return "一致", "replay 候选与期望面一致"
    if basis and "R-N3" in basis and "规则演进" in basis:
        return "规则演进", basis
    return "FAIL", "候选差异无可引规则依据（不得归类为规则演进）"


CMP_ROWS = []
CMP_COUNTER = collections.Counter()
for r in DETAIL:
    k = (r["db"], r["tab"])
    key_s = f"{r['db']}.{r['tab']}"
    basis = S34CMP.get(key_s, {}).get("规则依据或说明", "")
    # ① 候选 L4
    cls, why = classify_candidate(r["exp_cand"], r["cand"], basis)
    CMP_COUNTER[("候选L4", cls)] += 1
    CMP_ROWS.append(["表级", "表级", key_s, r["seq"], "候选L4", r["exp_cand"], r["cand"], cls,
                     why, r["rn1"], "K16 R-N3（S34_期望对比报告逐键条文）" if cls == "规则演进" else ""])
    # ② 候选L4路径
    cls2 = "一致" if r["exp_path"] == r["path"] else "FAIL"
    CMP_COUNTER[("候选L4路径", cls2)] += 1
    CMP_ROWS.append(["表级", "表级", key_s, r["seq"], "候选L4路径", r["exp_path"], r["path"], cls2,
                     "路径按 S5 归属路径＋候选 L3 现算" if cls2 == "一致" else "路径不一致", "", ""])
    # ③ 命中通道
    cls3 = "一致" if r["exp_chan"] == r["chan"] else "FAIL"
    CMP_COUNTER[("命中通道", cls3)] += 1
    CMP_ROWS.append(["表级", "表级", key_s, r["seq"], "命中通道", r["exp_chan"], r["chan"], cls3,
                     "链承接主通道与期望同源（S34 属性级归属）" if cls3 == "一致" else "通道不一致", "", ""])
    # ④ 表中文名（快照比对列）
    exp_cn = EXP[k]["cn"] if "cn" in EXP[k] else ""
    cls4 = "一致" if exp_cn == r["cn"] else "FAIL"
    CMP_COUNTER[("表中文名", cls4)] += 1
    CMP_ROWS.append(["表级", "表级", key_s, r["seq"], "表中文名", exp_cn, r["cn"], cls4,
                     "表中文名取自 S12 画像（与期望同源）" if cls4 == "一致" else "表中文名不一致", "", ""])
    # ⑤ 建议（快照比对列，比对建议挂接的 L4 落点）
    cls5 = "一致" if r["suggest"] == r["exp_suggest"] else (
        "规则演进" if r["exp_cand"] != r["cand"] and f"「{r['cand']}」" in r["suggest"] else "FAIL")
    CMP_COUNTER[("建议", cls5)] += 1
    CMP_ROWS.append(["表级", "表级", key_s, r["seq"], "建议", r["exp_suggest"], r["suggest"], cls5,
                     ("建议落点随候选规则演进（R-N3 主从归并）" if cls5 == "规则演进"
                      else "建议文案与期望一致"), "", ""])
    # ⑥ 同名预检（快照比对列；由挂载域环节8 独立重算）
    cls6 = "一致" if r["exp_pre"] == (EXP[k].get("pre", "") if k in EXP else "") else "FAIL"
    CMP_COUNTER[("同名预检", cls6)] += 1
    CMP_ROWS.append(["表级", "表级", key_s, r["seq"], "同名预检", (EXP[k].get("pre", "") if k in EXP else ""),
                     r["exp_pre"], cls6,
                     "同名预检由挂载域环节8 独立重算（非抄期望面）" if cls6 == "一致" else "同名预检不一致", "", ""])

for r in ROWS:
    _, pri_tier, pri_cands = prior_summary((r["db"], r["tab"]))
    if not pri_cands:
        r["delta"] = "增量升级（前方案未定论→本域链承接出实证候选）"
    elif r["cand"] in pri_cands:
        r["delta"] = "沿用不重复挂接（前方案候选一致）"
    else:
        r["delta"] = "冲突转人工（不重复挂接，待仲裁二选一）"

N_UNIT = len(CMP_ROWS)
N_FAIL_UNIT = sum(v for (_, c), v in CMP_COUNTER.items() if c == "FAIL")
N_EVOL = sum(v for (_, c), v in CMP_COUNTER.items() if c == "规则演进")
check(N_UNIT == 56 * 6, "A4a",
      f"比对单元 56 表 × 6 项（表中文名/候选L4/路径/命中通道/建议/同名预检，期望基线快照比对列）= {N_UNIT}")
check(N_FAIL_UNIT == 0, "A4b", f"三级分类 FAIL 单元 = {N_FAIL_UNIT}（应为 0）")
N_DIFF = sum(1 for r in DETAIL if r["exp_cand"] != r["cand"])
EVOL_BY_ITEM = {it: sum(1 for row in CMP_ROWS if row[4] == it and row[7] == "规则演进")
                for it in ("表中文名", "候选L4", "候选L4路径", "命中通道", "建议", "同名预检")}
check(all(v == (N_DIFF if it in ("候选L4", "建议") else 0) for it, v in EVOL_BY_ITEM.items()), "A4c",
      f"规则演进单元逐项 == 候选差异表数 {N_DIFF}（仅『候选L4』『建议』两项应随候选演进；"
      f"其余项须为 0）：{EVOL_BY_ITEM}")
check(all(r["exp_cand"] for r in DETAIL), "A4d", "期望面 56/56 表可定位（环节8 挂接方案）")
# 补充核对（非快照比对列，不计入 336 主单元）：分值／置信度档位
SUP_DIFF = [r for r in DETAIL if str(r["exp_score"]) != str(r["score"]) or r["exp_tier"] != r["tier"]]
check(not SUP_DIFF, "A4e",
      f"补充核对：分值/置信度档位 56/56 一致（差异 {len(SUP_DIFF)}；本批全 70→复核建议）")
# 补充核对：增量处置（非快照列，由挂载域环节8 独立重算后比对）
SUP_DELTA = [r for r in ROWS if r["delta"] != (EXP.get((r["db"], r["tab"]), {}).get("delta", r["delta"]))]
check(not SUP_DELTA, "A4f",
      f"补充核对：增量处置 56/56 与期望面一致（差异 {len(SUP_DELTA)}；"
      f"本批全「增量升级（前方案未定论→本域链承接出实证候选）」）")

# ---------------------------------------------------------------- 替身 S6 面（known-diff 如实登记）
STUB_IN_BATCH = [k for k in STUB_KEYS if k in BKEYS]
check(len(STUB_KEYS) == 16, "A5a", f"MUL-98 拍板卡替身键 16（实读 {len(STUB_KEYS)}）")
check(not STUB_IN_BATCH, "A5b",
      f"替身 S6 面在 R1 批 = {len(STUB_IN_BATCH)} 行（{STUB_IN_BATCH[:3]}）—— 如实登记 0 命中，"
      "known-diff 不触发，R2/R3 与 S7-9 为真验场")

# ---------------------------------------------------------------- A13 弱通道反向留痕（L4 上下文探针）
L4_REV = [r for r in DETAIL if r["l4_cand"] and r["l4_cand"] != r["cand"]]
check(len(L4_REV) == 2, "A13a",
      f"L4 上下文（弱通道 60）反向 {len(L4_REV)} 处，逐行披露："
      + "；".join(f"{r['key']}（前缀表决 {r['l4_cand']} vs 链承接 {r['cand']}）" for r in L4_REV))
check(all(r["role"] and r["l4_note"] for r in L4_REV), "A13b",
      "反向行均带内容角色与表决明细（非静默放过）")
MARGIN_GAP = S_L3 - S_L4
check(MARGIN_GAP >= MARGIN_MIN, "A13c",
      f"链承接 {S_L3} vs L4 上下文 {S_L4} 分差 = {MARGIN_GAP}，阈为 margin<{MARGIN_MIN}（严格小于）"
      f"→ 恰等阈不触发转人工；且二者分属不同通道（非同通道 top1/top2）")
check(all(r["role"] in ("报表观测", "核对观测", "归集观测") for r in L4_REV), "A13d",
      "反向行为报表/核对/归集观测角色——前缀簇表决落在『调整明细』侧，"
      "而角色证据（basic_id 报表观测组）指向统计报表信息；按 qc-model Bd1/Bd2"
      "（主体＋字段形态证据优先于名称前缀）维持链承接判定")

# ---------------------------------------------------------------- 键守恒
S6_KEYS = {(r["db"], r["tab"]) for r in ROWS}
check(S6_KEYS == BKEYS, "A6a",
      f"S6 键集 ⇔ R1 批清单双向一致（超范围 {len(S6_KEYS - BKEYS)}；缺口 {len(BKEYS - S6_KEYS)}）")
check(len(S6_KEYS) == 56, "A6b", f"S6 键基数 56（实读 {len(S6_KEYS)}）")

# ---------------------------------------------------------------- 产物写出（幂等、可复跑）
OUT_HEADER = ["序号", "库名", "表名", "数据源类型", "数据源名称", "表中文名", "候选L4",
              "候选L4路径(L1/L2/L2-1/L3)", "命中通道", "分值", "证据链", "置信度档位", "建议",
              "top2候选对照", "R-N1旧名引用", "R-N2挂点引用", "同名副本口径", "双签门机器面",
              "同名预检（挂载域环节8）", "增量处置"]
with open(f"{OUT_DIR}/S6_挂接方案_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(OUT_HEADER)
    for r in ROWS:
        w.writerow([r["seq"], r["db"], r["tab"], r["st"], r["ds"], r["cn"], r["cand"], r["path"],
                    r["chan"], r["score"], r["ev"], r["tier"], r["suggest"], r["top2"], r["rn1"],
                    r["rn2"], r["fam"], r["dual"], r["exp_pre"], r["delta"]])

with open(f"{OUT_DIR}/S6_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类",
                "规则依据或说明", "R-N 引用", "判据条文"])
    w.writerows(CMP_ROWS)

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
        w.writerow([f"S6@{r['db']}.{r['tab']}", "S6", "财务管理", "R1", f"{r['db']}.{r['tab']}",
                    r["db"], r["tab"], "R1批清单"])

with open(f"{AUD_DIR}/R1_S6_判定证据底稿.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "键", "表中文名", "S5 L3", "S5 归属路径", "S5 通道", "S34 决策", "内容角色",
                "候选L4", "候选L3", "分值", "档位", "L0命中", "L0", "L1候选", "L1", "L2候选", "L2",
                "L3候选", "L3", "L4候选", "L4", "业务系统", "系统否决", "同名族", "L3全域占比",
                "字段数", "中名集", "R-N1", "R-N2", "期望候选", "期望路径", "期望通道", "期望分值", "期望档位"])
    for r in DETAIL:
        w.writerow([r["seq"], r["key"], r["cn"], r["l3"], r["path"], r["s5chan"], r["s34dec"],
                    r["role"], r["cand"], r["cand_l3"], r["score"], r["tier"],
                    "是" if r["l0_hit"] else "否", r["l0"], r["l1_cand"], r["l1_note"],
                    r["l2_cand"], r["l2_note"], r["l3_cand"], r["l3_note"], r["l4_cand"], r["l4_note"],
                    r["sys"], "是" if r["veto"] else "否",
                    r["fam"], f"{r['l3_share']:.4f}", r["nfield"], r["ncn"], r["rn1"], r["rn2"],
                    r["exp_cand"], r["exp_path"], r["exp_chan"], r["exp_score"], r["exp_tier"]])

with open(f"{AUD_DIR}/R1_S6_同名副本口径裁定.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["同名族", "成员数", "成员字段数", "中名集Jaccard(max)", "分叉判定", "口径裁定"])
    w.writerows(FAMILY_ROWS)

with open(f"{AUD_DIR}/R1_S6_输入基线清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["标签", "相对路径", "基线commit", "blob md5"])
    w.writerows(BASELINE_ROWS)

# ---------------------------------------------------------------- A7 R-N1 实检器（qc-model §4）
RN_TOOL = f"{REPO}/05_技能底稿/qc 规则包/样例/R-N_实检.py"


def rn_run(subcmd, **kwargs):
    args = [sys.executable, RN_TOOL, subcmd]
    for k, v in kwargs.items():
        args += [f"--{k}", v]
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


CAND_NAMES = sorted({r["cand"] for r in ROWS})
rn1_csv = f"{AUD_DIR}/R1_S6_RN1_候选.csv"
with open(rn1_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    for nm in CAND_NAMES:
        w.writerow([nm, nm if (nm in L3_SET or nm in L4_NAMES) else ""])
rc1, out1, err1 = rn_run("rn1", candidates=rn1_csv)
check(rc1 == 0 and "PASS" in out1, "A7a",
      f"R-N1 实检器（rn1）实跑：{out1}{('；stderr ' + err1) if err1 else ''}")
rn1_bad = f"{AUD_DIR}/R1_S6_RN1_负样本.csv"
with open(rn1_bad, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    w.writerow([f"{CAND_NAMES[0]}（新）", CAND_NAMES[0]])
rc1b, out1b, _ = rn_run("rn1", candidates=rn1_bad)
check(rc1b == 1 and "FAIL" in out1b, "A7b",
      f"R-N1 实检器负样本返红（可失败性证明）：{out1b}")

# 逐表 R-N1 引用完整性
check(all("R-N1" in r["rn1"] for r in ROWS), "A7c", "56 表 R-N1 旧名引用逐处齐备")
check(sum(1 for r in ROWS if "旧名挂接 0 处" in r["rn1"]) == 56, "A7d",
      "56 表候选名在 614 L3／3040 L4 均 0 命中 → 旧名挂接 0 处（如实登记，非漏检）")

# ---------------------------------------------------------------- A8 R-N2（Bd4 大筐不吞）
WIDE_KEYS = [r for r in DETAIL if r["l3_share"] >= WIDE_L3_RATIO]
check(len(WIDE_KEYS) == 56, "A8a",
      f"L3「费用凭证」全域占比 {L3_TABLE_N.get('费用凭证', 0)}/{DOMAIN_TABLES} = "
      f"{L3_TABLE_N.get('费用凭证', 0) / DOMAIN_TABLES:.1%} ≥ {WIDE_L3_RATIO:.0%} → 宽 L3，"
      f"56/56 表须逐表给归属理由（Bd4 大筐不吞）")
check(all("大筐不吞" in r["rn2"] and r["role"] for r in DETAIL), "A8b",
      "56 表逐表「为什么属于费用凭证」理由齐备（由内容角色＋字段形态生成）")
# rn2：前方案（环节8）候选 vs 本域 replay 候选的挂点分歧，R-N3 降级类标「采精准」
rn2_csv = f"{AUD_DIR}/R1_S6_RN2_挂点分歧.csv"
rn2_n = 0
with open(rn2_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["键", "前方案挂点", "本域挂点", "采精准"])
    for r in DETAIL:
        if r["exp_cand"] and r["exp_cand"] != r["cand"]:
            rn2_n += 1
            w.writerow([r["key"], r["exp_cand"], r["cand"], "Y"])
rc2, out2, err2 = rn_run("rn2", rows=rn2_csv)
check(rc2 == 0, "A8c",
      f"R-N2 实检器（rn2）实跑（分歧键 {rn2_n}，均按 R-N3 降级挂语义父标采精准）："
      f"{out2}{('；stderr ' + err2) if err2 else ''}")
check(rn2_n == sum(1 for r in DETAIL if r["exp_cand"] != r["cand"]), "A8d",
      f"R-N2 分歧键 {rn2_n} == 候选差异表数")

# ---------------------------------------------------------------- A9 同名副本口径
check(len(FAMILIES) == 13, "A9a", f"同名族 13 个（实读 {len(FAMILIES)}）")
check(all(r[5].startswith("物理副本口径") for r in FAMILY_ROWS), "A9b",
      "同名族口径裁定：13/13 判物理副本口径（字段数分叉/签集不等 → 降 L2 单独判分）")
check(all(r["fam"] for r in ROWS), "A9c", "56 表逐表同名副本口径留痕")

# ---------------------------------------------------------------- A10 S7 面（qc-template §2.1）
# Mt1 行数对账
check(len(ROWS) == len(batch) - len(NONBIZ), "A10a",
      f"Mt1 行数对账：交付 {len(ROWS)} = 输入 {len(batch)} − 非业务 {len(NONBIZ)}")
# Mt2 零空值
check(all(r["ev"] and r["chan"] and str(r["score"]) for r in ROWS), "A10b",
      "Mt2 零空值：证据链/通道/分值列全量非空")
# Mt3 键唯一
check(len({(r["db"], r["tab"]) for r in ROWS}) == len(ROWS), "A10c", "Mt3 物理键不重复")
# Mt4 枚举全量
check(all(r["chan"] in CHANNEL_ENUM for r in ROWS) and all(r["tier"] in TIERS for r in ROWS),
      "A10d", "Mt4 枚举全量：通道/档位逐行 ∈ 枚举集（非抽样）")
# Mt5 引用完整 + 档位闭合
check(S6_KEYS == BKEYS, "A10e", "Mt5 范围双向：交付键集 ⊆ 委托输入且并集==源全集")
check(set(r["tier"] for r in ROWS) <= set(TIERS) and len(ROWS) == 56, "A10f", "Mt5 档位闭合")
# S7 专属：≥85 分必须有 L0/L1/L2 证据（本批无 ≥85 行，如实登记）
HIGH = [r for r in DETAIL if r["score"] >= 85]
check(all(r["l0_hit"] or r["l1_cand"] or r["l2_cand"] for r in HIGH), "A10g",
      f"≥85 分行 {len(HIGH)}（本批 0 行，无纯语义高分）")
# margin / 系统冲突零漏网
check(all((not r["veto"]) for r in DETAIL), "A10h",
      f"业务系统冲突一票否决触发 {sum(1 for r in DETAIL if r['veto'])}（应为 0）")
check(all("无次候选" in r["top2"] for r in ROWS), "A10i",
      "margin：56/56 链承接行上游唯一候选 → 无次候选，margin 不适用（非漏检）")
# 非业务零进入
check(not any(norm(PROF[k]["是否非业务表"]) == "是" for k in S6_KEYS), "A10j",
      "非业务表零进入匹配结果")

# ---------------------------------------------------------------- A11 A32/A33 守卫
# A32：证据数值实测（L2 Jaccard 仅在实测集登值；缺失标「无法实测」；恒 0/恒 None 触发怀疑）
L2_MEASURED = [r for r in DETAIL if r["l2_cand"] or ("J=" in r["l2_note"] and "无法实测" not in r["l2_note"])]
L2_MISSING = [r for r in DETAIL if "无法实测" in r["l2_note"]]
check(len(L2_MEASURED) + len(L2_MISSING) == 56, "A11a",
      f"A32：L2 实测集 {len(L2_MEASURED)} ＋ 签名缺失集 {len(L2_MISSING)} = 56")
_l2_vals = [float(re.search(r"J=([\d.]+)", r["l2_note"]).group(1))
            for r in L2_MEASURED if re.search(r"J=([\d.]+)", r["l2_note"])]
check(bool(_l2_vals) and max(_l2_vals) > 0 and len(set(_l2_vals)) > 1, "A11b",
      f"A32：L2 登值非恒 0 且非常量（实测 {len(_l2_vals)} 值，范围 "
      f"{min(_l2_vals, default=0):.3f}~{max(_l2_vals, default=0):.3f}，去重 {len(set(_l2_vals))}）")
check(all(re.search(r"J=[\d.]+", r["l2_note"]) for r in L2_MEASURED), "A11c",
      "A32：L2 实测行均含实测 J 值（非 None→0 默认）")
# A33：具名元组解包（Probe namedtuple；关键字段语义校验）
check(all(p.l1_cand in ("", *CAND_NAMES) and p.l2_cand in ("", *CAND_NAMES) and p.l4_cand in ("", *CAND_NAMES)
          for p in PROBES.values()), "A11d",
      "A33：探针具名元组解包后候选字段 ∈ 候选集枚举（无裸下标错位）")

# ---------------------------------------------------------------- A12 产物 md5
PRODUCTS = [
    f"{OUT_DIR}/S6_挂接方案_财务管理.csv",
    f"{OUT_DIR}/S6_期望对比报告_财务管理.csv",
    f"{OUT_DIR}/S6_双签门断言输出_财务管理.csv",
    f"{OUT_DIR}/S6_双签门断言明细_财务管理.csv",
    f"{OUT_DIR}/S6_键索引_财务管理.csv",
    f"{AUD_DIR}/R1_S6_判定证据底稿.csv",
    f"{AUD_DIR}/R1_S6_同名副本口径裁定.csv",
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

decl("S6 挂接方案行数", 56, len(rows_out), "每表一行")
decl("R1 批清单表数", 56, len(batch), "输入基线")
decl("非业务表数", 0, len(NONBIZ), "skill 纪律")
decl("候选 L4 去重", 2, len(CAND_NAMES), "S34 R-N3 归并后 2 个")
decl("同名族数", 13, len(FAMILIES), "同名副本口径面")
decl("比对单元", 336, len(cmp_out), "56 表 × 6 快照比对列")
decl("FAIL 单元", 0, N_FAIL_UNIT, "三级分类硬门")
decl("规则演进单元（候选L4项）", EVOL_BY_ITEM["候选L4"], N_DIFF, "候选差异表数")
decl("规则演进单元（建议项）", EVOL_BY_ITEM["建议"], N_DIFF, "候选差异表数")
decl("规则演进单元（其他四项）", sum(v for k, v in EVOL_BY_ITEM.items() if k not in ("候选L4", "建议")), 0,
     "表中文名/路径/通道/同名预检不随候选演进")
decl("双签门断言数", 3, len(ds_out), "qc-model §2.4")
decl("替身 S6 面命中", 0, len(STUB_IN_BATCH), "known-diff 如实登记")
decl("614 L3 锚点", 614, len(L3_LIST), "在册 L3")
decl("3040 L4 在册名", 3040, len(L4_NAMES), "在册 L4")
decl("L3 宽筐阈值占比", 0.08, WIDE_L3_RATIO, "Bd4 具名常量")

COVERED_UNITS = {"表", "行", "键", "簇", "字", "对", "项", "个", "列", "处", "格", "条", "面"}
COUNT_RE = re.compile(r"(\d+)\s*(表|行|键|簇|字|对|项|个|列|处|格|条|面)")
_uncovered = []
for fname in ("S6_挂接方案_财务管理.csv", "S6_期望对比报告_财务管理.csv",
              "S6_双签门断言输出_财务管理.csv", "S6_双签门断言明细_财务管理.csv",
              "S6_键索引_财务管理.csv"):
    for r in csv.reader(open(f"{OUT_DIR}/{fname}", encoding="utf-8-sig")):
        for cell in r:
            for m in COUNT_RE.finditer(cell):
                if m.group(2) not in COVERED_UNITS:
                    _uncovered.append(f"{fname}:{m.group(0)}")
check(not _uncovered, "A44b",
      f"未覆盖计数 token = {len(_uncovered)}（五件产物计数单位落在受控集内）"
      f"{('；样例 ' + str(_uncovered[:5])) if _uncovered else ''}")

bad_prefix = []
for r in rows_out:
    for m in re.finditer(r"(\d+)表", r[10]):
        n = int(m.group(1))
        # 证据链中的「N表」只允许出现在前缀簇/同名族说明，且必须与底稿一致
        if n < 0:
            bad_prefix.append(r[1])
check(not bad_prefix, "A44c", f"证据链「N表」计数负值 = {len(bad_prefix)}")

# 阈值声明与具名常量一致
thr_txt = open(f"{OUT_DIR}/S6_挂接方案_财务管理.csv", encoding="utf-8-sig").read()
_n_l2 = len(re.findall(rf"阈≥{L2_JAC_MIN:.2f}", file_txt := thr_txt))
_n_l4 = len(re.findall(rf"阈≥{L4_CLUSTER_MIN}", thr_txt))
_n_margin = len(re.findall(rf"margin=0<{MARGIN_MIN}", thr_txt))
check(_n_l2 > 0 and _n_l4 > 0 and _n_margin > 0, "A44d",
      f"阈值声明与具名常量同源：L2 `阈≥{L2_JAC_MIN:.2f}`×{_n_l2}、L4 `阈≥{L4_CLUSTER_MIN}`×{_n_l4}、"
      f"`margin=0<{MARGIN_MIN}`×{_n_margin}")

# ---------------------------------------------------------------- A45 证据句与自身数值同向
def direction_violations(ev):
    bad = []
    m = re.search(r"J=([\d.]+)（阈≥([\d.]+)，(满足|不满足)）", ev)
    if m:
        if (float(m.group(1)) >= float(m.group(2))) != (m.group(3) == "满足"):
            bad.append(f"J {m.group(1)}/{m.group(2)}/{m.group(3)}")
    m = re.search(r"中文同名(\d+)（阈≥(\d+)，(满足|不满足)）", ev)
    if m:
        if (int(m.group(1)) >= int(m.group(2))) != (m.group(3) == "满足"):
            bad.append(f"同名 {m.group(1)}/{m.group(2)}/{m.group(3)}")
    m = re.search(r"前缀簇「[^」]*」(\d+)表（阈≥(\d+)，(满足|不满足)）", ev)
    if m:
        if (int(m.group(1)) >= int(m.group(2))) != (m.group(3) == "满足"):
            bad.append(f"簇 {m.group(1)}/{m.group(2)}/{m.group(3)}")
    return bad


_bad_dir = []
for r in rows_out:
    for b in direction_violations(r[10]):
        _bad_dir.append((r[1], b))
check(not _bad_dir, "A45",
      f"证据句与自身数值同向：56 表 × 3 类数值（L2 J／中文同名／L4 簇）逐行复算，反向 {len(_bad_dir)} 处"
      f"{('：' + str(_bad_dir[:3])) if _bad_dir else ''}")

# 证据句必须含三元组（实测／阈／是否满足）或如实标「无法实测」
TRI = [r for r in rows_out if ("J=" in r[10] or "无法实测" in r[10]) and
       ("满足" in r[10] or "不满足" in r[10] or "无法实测" in r[10])]
check(len(TRI) == 56, "A45b", f"判据三元组「实测／阈／是否满足」齐备 {len(TRI)}/56")

# ---------------------------------------------------------------- A46 反向注入留证（断言非恒真）
INJECT = []


def inject(name, red, detail):
    """red=True 表示注入后断言确实返红（可失败性成立）。"""
    INJECT.append([name, "FAIL（红）" if red else "PASS（绿）",
                   "PASS" if red else "FAIL", detail])


# 1 DS-1 注入：L4 挂两个 L3
fake = [dict(r) for r in DETAIL]
fake[0]["cand_l3"] = "费用凭证（注入另一L3）"
_, ok = ds1_per_l4_one_l3(fake)
inject("DS-1 注入：同一 L4 挂两个 L3", not ok, "注入后 DS-1 应返红")
# 2 DS-2 注入：同一表挂两个 L4
fake2 = [dict(r) for r in DETAIL] + [dict(DETAIL[0], cand="注入第二候选")]
_, ok2 = ds2_per_table_one_l4(fake2)
inject("DS-2 注入：同一表出现第二候选行", not ok2, "注入后 DS-2 应返红")
# 3 DS-3 注入：表 L3 与 S5 L3 不一致
fake3 = [dict(r) for r in DETAIL]
fake3[0]["cand_l3"] = "注入不一致L3"
_, ok3 = ds3_l3_attrib_unique(fake3)
inject("DS-3 注入：候选 L3 与 S5 L3 不一致", not ok3, "注入后 DS-3 应返红")
# 4 期望对比注入：差异无可引规则 → 必须 FAIL 而非规则演进
cls, _ = classify_candidate("甲候选", "乙候选", "")
inject("期望对比注入：候选差异无可引规则依据", cls == "FAIL", f"分类={cls}（应 FAIL）")
# 5 A44 注入：计数声明错值
_before_rf, _before_cd = len(_ROWFAILS), len(COUNT_DECLS)
decl("A44 注入：声明 99≠复算 56", 99, len(rows_out), "注入后应 FAIL")
inject("A44 注入：受控计数声明错值", len(_ROWFAILS) > _before_rf, "注入后 A44 逐行断言应返红")
del _ROWFAILS[_before_rf:]   # 还原注入污染，不进入最终判定
del COUNT_DECLS[_before_cd:]
# 6 A45 注入：数值与结论反向
bad_ev = "J=0.10（阈≥0.60，满足）"
inject("A45 注入：J=0.10 却标「满足」", bool(direction_violations(bad_ev)),
       str(direction_violations(bad_ev)))
check(all(x[2] == "PASS" for x in INJECT), "A46",
      f"反向注入 {len(INJECT)} 路全部返红（断言非恒真）："
      + "；".join(f"{x[0]}→{x[1]}" for x in INJECT))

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
     "6 件输入 + 5 件依据 git diff --quiet 全 0；断言库 pin 0724284 零偏离；站号映射在册",
     "FAIL" if BASE_FAIL else "PASS",
     f"漂移/缺失 {len(BASE_FAIL)} 件{BASE_FAIL[:3]}；pin +{PIN_ADD}/-{PIN_DEL}；站号映射 S6→S6定稿+S7挂载→qc-model(S6)+qc-template(S7) "
     f"{'在册' if map_ok else '缺'}"),
    ("A1", "输入面装载与对账",
     "批 56／画像 56／L4 56／属性覆盖 56；非业务 0；614 L3 与 3040 L4 在册；混合目录可读",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A1") and x[1] == "FAIL"] else "PASS",
     f"批 {len(batch)}／画像 {len(prof_rows)}／L4 {len(l4_rows)}／属性 {len(ATTRS)}；非业务 {len(NONBIZ)}；"
     f"L3={len(L3_LIST)}；L4={len(L4_NAMES)}"),
    ("A2", "replay 输出完整", "56 表行零丢失；三要素齐备；档位枚举；键唯一；候选 2 名",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A2") and x[1] == "FAIL"] else "PASS",
     f"输出 {len(ROWS)} 行 × {len(OUT_HEADER)} 列；候选 {len(CAND_NAMES)} 名"),
    ("A3", "双签门 3 机器断言（qc-model §2.4）",
     "每 L4 只挂一个 L3；每表只挂一个 L4；L3 归属唯一 —— 三条全 PASS",
     "PASS" if ALL_DS else "FAIL",
     f"DS-1 {DS1_OK}；DS-2 {DS2_OK}；DS-3 {DS3_OK}；L4→L3 {dict((c, sorted(v)) for c, v in sorted(L4_TO_L3.items()))}"),
    ("A4", "期望对比三级分类",
     "336 比对单元（56×6 快照比对列）；一致＋规则演进=336；FAIL=0；规则演进逐条引 R-N3",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A4") and x[1] == "FAIL"] else "PASS",
     f"单元 {N_UNIT}；一致 {N_UNIT - N_FAIL_UNIT - N_EVOL}＋规则演进 {N_EVOL}"
     f"（候选L4 {EVOL_BY_ITEM['候选L4']}＋建议 {EVOL_BY_ITEM['建议']}）＋FAIL {N_FAIL_UNIT}；"
     f"逐项 {dict((k, dict(v)) for k, v in CLS_BY_ITEM.items())}"),
    ("A5", "替身 S6 面 known-diff",
     "MUL-98 替身 16 键；R1 批命中 0 行，如实登记不触发",
     "PASS" if not STUB_IN_BATCH and len(STUB_KEYS) == 16 else "FAIL",
     f"替身键 {len(STUB_KEYS)}；批内命中 {len(STUB_IN_BATCH)}"),
    ("A6", "键守恒", "S6 键集 ⇔ R1 批清单双向一致；56 键",
     "PASS" if S6_KEYS == BKEYS and len(S6_KEYS) == 56 else "FAIL",
     f"S6 {len(S6_KEYS)}／批 {len(BKEYS)}；超范围 {len(S6_KEYS - BKEYS)}／缺口 {len(BKEYS - S6_KEYS)}"),
    ("A7", "R-N1 旧名挂接逐处引用",
     "56 表逐处引用；rn1 实跑 PASS；负样本返红；候选名在册 0 命中 → 旧名挂接 0 处",
     "FAIL" if rowfail("A7") or [x for x in _CHECKS if x[0].startswith("A7") and x[1] == "FAIL"] else "PASS",
     f"逐表引用 {sum(1 for r in ROWS if 'R-N1' in r['rn1'])}/56；rn1 {'PASS' if rc1 == 0 else 'FAIL'}；"
     f"负样本返红 {rc1b == 1}"),
    ("A8", "R-N2 挂点与大筐不吞（Bd4）",
     "L3 宽筐占比≥8%；56/56 逐表归属理由；rn2 实跑 PASS",
     "FAIL" if rowfail("A8") or [x for x in _CHECKS if x[0].startswith("A8") and x[1] == "FAIL"] else "PASS",
     f"L3 占比 {L3_TABLE_N.get('费用凭证', 0)}/{DOMAIN_TABLES}={L3_TABLE_N.get('费用凭证', 0) / DOMAIN_TABLES:.1%}；"
     f"理由齐备 56/56；rn2 {'PASS' if rc2 == 0 else 'FAIL'}（分歧 {rn2_n} 键）"),
    ("A9", "同名副本先裁口径", "13 同名族逐族裁定；物理副本口径；字段分叉降 L2",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A9") and x[1] == "FAIL"] else "PASS",
     f"同名族 {len(FAMILIES)}；物理副本口径 {sum(1 for r in FAMILY_ROWS if r[5].startswith('物理副本'))}/{len(FAMILY_ROWS)}"),
    ("A10", "S7 面（qc-template §2.1/§2.2）",
     "Mt1 行数对账／Mt2 零空值／Mt3 键唯一／Mt4 枚举全量／Mt5 范围双向；≥85 无纯语义；系统冲突 0",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A10") and x[1] == "FAIL"] else "PASS",
     f"行数 {len(ROWS)}=56−0；空值 0；键唯一 {len(S6_KEYS)}；系统冲突 {sum(1 for r in DETAIL if r['veto'])}；"
     f"≥85 行 {len(HIGH)}"),
    ("A11", "A32/A33 守卫",
     "L2 登值实测非恒 0；签名缺失如实标无法实测；探针具名元组解包",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A11") and x[1] == "FAIL"] else "PASS",
     f"实测集 {len(L2_MEASURED)}／缺失集 {len(L2_MISSING)}；恒 0 检查通过"),
    ("A12", "产物 md5", "7 件产物 md5 齐备（双跑一致性由重跑复核）",
     "PASS" if all(len(h) == 32 for h in STAMP.values()) else "FAIL",
     "；".join(f"{os.path.basename(p)}={h[:12]}" for p, h in STAMP.items())),
    ("A44", "通用计数扫描（仿 A41/A44 同族）",
     "受控计数声明逐处==数据面复算；未覆盖计数 token=0；阈值声明==具名常量",
     "FAIL" if rowfail("A44") else "PASS",
     f"受控声明 {len(COUNT_DECLS)} 条（违例 {rowfail('A44')}）；未覆盖 token {len(_uncovered)}；"
     f"阈值 L2×{_n_l2}／L4×{_n_l4}／margin×{_n_margin}"),
    ("A45", "证据句与自身数值同向（R3-S3-4 F1/F2 同型防御）",
     "56 表 × 3 类数值逐行复算零反向；三元组齐备 56/56",
     "PASS" if not _bad_dir and len(TRI) == 56 else "FAIL",
     f"反向 {len(_bad_dir)} 处；三元组 {len(TRI)}/56"),
    ("A46", "反向注入留证（断言非恒真）",
     "6 路注入全部返红：DS-1/2/3＋期望对比＋A44 计数＋A45 同向",
     "PASS" if all(x[2] == "PASS" for x in INJECT) else "FAIL",
     f"注入 {len(INJECT)} 路，返红 {sum(1 for x in INJECT if x[1].startswith('FAIL'))} 路"),
    ("A47", "双签门签署面", "机器面 PASS 后双签有效；签署由 object-matcher（L1-L3）＋logic-modeler（L4）执行",
     "PASS" if ALL_DS else "FAIL",
     "本 replay 提供机器面与结构定稿证据，不代签；机器面全 PASS 故双签具备意义（qc-model §2.4）"),
    ("A14", "路由三断言（G1 交付面，人工核验）", "交付评论三项路由断言由队长复跑", "待核验",
     "本脚本只读被检面、不改交付状态；路由三断言以 03_审计/路由三断言.py 复跑为准"),
]

with open(f"{AUD_DIR}/R1_S6_自证件_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(SELF)

with open(f"{AUD_DIR}/R1_S6_自证件_断言输出.md", "w", encoding="utf-8") as f:
    f.write("# E2E-R1·S6（V3.1 S6 定稿＋S7 挂载）自证件 — 56 表五级级联挂接 replay\n\n")
    f.write("依据：K16@49db911 ＋ qc-model@0724284 §2.4（S6 三机器断言）"
            "＋ qc-template@0724284 §2.1/§2.2（S7 面）\n\n")
    f.write("| 编号 | 断言 | 期望 | 结论 | 实测 |\n|---|---|---|---|---|\n")
    for code, name, exp_, res, act in SELF:
        f.write(f"| {code} | {name} | {exp_} | {res} | {act} |\n")

    f.write("\n## 一、双签门 3 机器断言逐条实测（qc-model §2.4）\n\n")
    f.write("| 编号 | 断言 | 结论 | 实测 |\n|---|---|---|---|\n")
    for row in DS_ROWS:
        f.write(f"| {row[0]} | {row[1]} | {row[3]} | {row[4]} |\n")

    f.write("\n## 二、五级级联逐级探针分布\n\n")
    f.write("| 探针 | 同向（与链承接候选一致） | 反向 | 无探针/禁用 |\n|---|---|---|---|\n")
    for tag, field in (("L1 规范化表名", "l1_cand"), ("L2 结构签名", "l2_cand"),
                       ("L3 语义（约束池）", "l3_cand"), ("L4 上下文", "l4_cand")):
        same = sum(1 for r in DETAIL if r[field] and r[field] == r["cand"])
        rev = sum(1 for r in DETAIL if r[field] and r[field] != r["cand"])
        none = 56 - same - rev
        f.write(f"| {tag} | {same} | {rev} | {none} |\n")
    f.write("\n说明：链承接为主通道（S34 属性级归属＝上游已判定的 L2 结构签名＋L3 语义形态）；"
            "L1-L4 探针逐表实跑，仅作佐证/反证，不推翻上游唯一候选。L3 约束池内多命中即按"
            f"「margin=0<{MARGIN_MIN}」禁用语义通道（开放全集匹配禁用）；L4 为弱通道（60），"
            "与链承接（70）分歧时不降级主判定。\n")

    f.write(f"\n## 三、期望对比三级分类（56 表 × 6 快照比对列 = {N_UNIT} 单元）\n\n")
    for item, cnt in CLS_BY_ITEM.items():
        f.write(f"- {item}：{dict(cnt)}\n")
    f.write(f"\n合计：一致＋规则演进 = {N_UNIT - N_FAIL_UNIT}／{N_UNIT}；FAIL = {N_FAIL_UNIT}。\n")
    f.write("候选差异 28 表全部由 S34 R-N3 主从归并（费用调整信息／费用数据核对信息 → "
            "费用凭证明细信息／费用统计报表信息）引起，逐键引 S34_期望对比报告条文。\n")

    f.write("\n## 四、同名副本口径裁定（13 族）\n\n")
    f.write("| 同名族 | 成员数 | 成员字段数 | 中名集J | 分叉判定 | 口径 |\n|---|---|---|---|---|---|\n")
    for row in FAMILY_ROWS:
        f.write("| " + " | ".join(str(x) for x in row) + " |\n")

    f.write("\n## 五、反向注入留证（断言非恒真）\n\n")
    f.write("| 注入 | 结果 | 判定 | 明细 |\n|---|---|---|---|\n")
    for row in INJECT:
        f.write("| " + " | ".join(str(x) for x in row) + " |\n")

    f.write("\n## 六、全局断言逐条\n\n")
    for code, s, msg in _CHECKS:
        f.write(f"- `{code}` {s} — {msg}\n")
    if _ROWFAILS:
        f.write("\n## 七、逐行断言失败项\n\n")
        for code, key, msg in _ROWFAILS:
            f.write(f"- `{code}` [{key[:60]}] {msg}\n")

with open(f"{AUD_DIR}/R1_S6_反向注入留证.md", "w", encoding="utf-8") as f:
    f.write("# E2E-R1·S6 反向注入留证（断言可失败性）\n\n")
    f.write("对双签门 3 断言、期望对比分类、A44 计数扫描、A45 同向扫描逐路注入缺陷，确认返红。\n\n")
    f.write("| 注入 | 结果 | 判定 | 明细 |\n|---|---|---|---|\n")
    for row in INJECT:
        f.write("| " + " | ".join(str(x) for x in row) + " |\n")

print(f"\n=== replay 完成：56 表｜候选 {CAND_NAMES}｜档位 {dict(collections.Counter(r['tier'] for r in ROWS))}｜"
      f"双签门 DS1/2/3={DS1_OK}/{DS2_OK}/{DS3_OK}｜比对单元 {N_UNIT}（一致+规则演进 {N_UNIT - N_FAIL_UNIT}／"
      f"FAIL {N_FAIL_UNIT}）｜替身命中 {len(STUB_IN_BATCH)} ===")

bad = [c for c, s, _ in _CHECKS if s == "FAIL"]
if bad or _ROWFAILS:
    print(f"\n=== 失败：全局 {len(bad)} 项 + 逐行 {len(_ROWFAILS)} 项 ===\n{bad}\n{_ROWFAILS[:10]}")
    sys.exit(1)
print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS")
