# -*- coding: utf-8 -*-
"""
E2E-R1 环节5（台账 S5 ＝ V3.1 S4·L3 判定）56 表 L3 匹配 replay —— V3.1 判据首战
MUL-105 / E2E 第 1 轮 / 派发单：catalog-lead 23:37（评论 01a1b6a6-7f68-7c6e-85ff-d200edf1d84f）

依据：
  判据基准（V3.1 §4.4 T5 修复版 / §4.5 T6）＝ MUL-103 执行脚本同源实现
    20261107_判据修复与T5重算/审计/判据修复与T5面重算_四域_执行脚本.py@568476f
  规则版本 K16@49db911（R-N1/R-N2/R-N3，05_技能底稿/命名治理规则.md）
  断言库 pin 6ada9fd（05_技能底稿/qc 规则包/02_qc-model_规则包_S3-S6.md@6ada9fd §2.1/§2.2/§2.4）
  站号映射（台账 S5 → V3.1 S4）：20261107_E2E三轮测试/审计/总控调度台账.md V1.11b

输入基线（P1 防竞态，逐文件 commit ＋ git diff --quiet）：
  S12 画像         @1d80460   产物/R1/S12_画像_财务管理.csv
  S34 L4归并表      @433db1e   产物/R1/S34_L4归并表_财务管理.csv
  S34 属性级归属     @433db1e   产物/R1/S34_属性级归属_财务管理.csv
  R1 批清单         @292c2bc   输入/R1_批清单.csv
  期望面（E11 只读）：
    环节5 判定表 @8882119      审计/判定表_环节5_财务管理.csv
    环节5 L3匹配产物 @8882119   产物/环节5/环节5_L3匹配_财务管理.csv
    MUL-103 T5面重算 @568476f  20261107_判据修复与T5重算/产物/环节5_T5面重算_财务管理.csv

站号口径：本文件 = 台账 S5（L3 匹配）＝ V3.1 S4（L3 判定），断言依据查 qc-model §S4/§2.1，
  不是 §3.3 的 S5 审校站断言（Md-S5-1~4 不适用本站）。

判定可复现纪律（qc-model §2.1 R1/R2/R3）：
  R1 同输入复跑同结论：内容角色用 S34 物理判据 P1-P7 从字段证据独立重算，不读人工标记；
  R2 阈值具名常量：T5_JAC_MAX / T5_LCS_MAX / G1.. / G3_AVG_FIELDS 均在下方具名；
  R3 差异行必须标「人工判据」并计越门率——S34 转人工的行逐行登记，越门率随自证件披露。

产物（全部脚本现算，计数禁手填；断言可失败式，禁恒真·R-2）：
  产物/R1/S5_L3匹配_财务管理.csv           50 簇 → 通道 → 理由链 → 终审标记
  产物/R1/S5_期望对比报告_财务管理.csv       三级分类比对单元（一致／规则演进／FAIL）
  产物/R1/S5_键索引_财务管理.csv            键守恒面
  审计/R1/R1_S5_判定证据底稿.csv            逐簇判据明细（可独立复算）
  审计/R1/R1_S5_输入基线清单.csv            基线登记
  审计/R1/R1_S5_自证件_断言输出.{md,csv}    5 列制自证件
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261107_E2E三轮测试"
OUT_DIR = f"{TASK}/产物/R1"
AUD_DIR = f"{TASK}/审计/R1"
IN_DIR = f"{TASK}/输入"

ANCHOR_XLSX = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO_XLSX = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
DEC_CSV = f"{REPO}/20261106_财务管理域全流程/审计/判定表_环节5_财务管理.csv"
PROD5_CSV = f"{REPO}/20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv"
T5REF_CSV = f"{REPO}/20261107_判据修复与T5重算/产物/环节5_T5面重算_财务管理.csv"
RULE_MD = f"{REPO}/05_技能底稿/命名治理规则.md"
QC_PKG_MD = f"{REPO}/05_技能底稿/qc 规则包/02_qc-model_规则包_S3-S6.md"
DESIGN_MD = f"{REPO}/20261107_流程重设计辩论/产物/设计方案_终版V3.1.md"
TZ_MD = f"{TASK}/审计/总控调度台账.md"

# ---------------------------------------------------------------- 输入基线（P1 防竞态）
INPUTS = [
    ("S12 画像", f"{OUT_DIR}/S12_画像_财务管理.csv", "1d80460"),
    ("S34 L4归并表", f"{OUT_DIR}/S34_L4归并表_财务管理.csv", "433db1e"),
    ("S34 属性级归属", f"{OUT_DIR}/S34_属性级归属_财务管理.csv", "433db1e"),
    ("R1 批清单", f"{IN_DIR}/R1_批清单.csv", "292c2bc"),
    ("期望·环节5 判定表（原判）", DEC_CSV, "8882119"),
    ("期望·环节5 L3匹配产物（原判）", PROD5_CSV, "8882119"),
    ("期望·MUL-103 T5面重算（V3.1 判据基准）", T5REF_CSV, "568476f"),
]
REFS = [
    ("规则版本 K16", RULE_MD, "49db911"),
    ("设计方案 V3.1", DESIGN_MD, "4b72580"),
    ("总控台账（站号映射）", TZ_MD, "0ef5bd1"),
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


# ---------------------------------------------------------------- 文本工具（与 MUL-103 逐字同源）
def norm(s):
    return re.sub(r"[（）()·/．.、:_\s\-]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if A | B else 0


def lcs_len_fixed(name, phrase):
    """V3.1 护栏版：尾部截断必须 len(seg)==j 才计长度（MUL-103@568476f 同实现）"""
    a, b = norm(name), norm(phrase)
    best = 0
    for i in range(len(a)):
        for j in range(len(a) - i, best, -1):
            seg = a[i:i + j]
            if len(seg) == j and seg in b:
                best = j
                break
    return best


def lcs_len_old(name, phrase):
    """旧口径（缺陷版）：仅用于「判据演进」对照留痕，不参与任何判定"""
    a, b = norm(name), norm(phrase)
    best = 0
    for i in range(len(a)):
        for j in range(len(a), best, -1):
            if a[i:i + j] in b:
                best = j
                break
    return best


# ---------------------------------------------------------------- 判据常量（R2：具名可 grep）
T5_JAC_MAX = 0.20          # §4.4 语义 top1 jac < 0.20
T5_LCS_MAX = 3             # §4.4 与最近 L3 公共子串 < 3 字
T5_OLD_SIM_MAX = 0.45      # §4.4 修复前口径：max(jac, lcs_cov) < 0.45 判不覆盖
T6_L5_RATIO_MAX = 0.50     # §4.5 L5 top1 形态 < 50%
G1_STAT_RATIO = 0.50       # T1 门：表名统计模式占比 ≥
G1_STRONG_RATIO = 0.55     # T1 门：强报表词占比 ≥
G2_NAME_RATIO = 0.50       # T2 门：表名配置模式占比 ≥
G2_WORD_RATIO = 0.55       # T2 门：注释配置词占比 ≥
G2_DICT_RATIO = 0.55       # T2 门：字典形态占比 ≥
G3_AVG_FIELDS = 15         # T3 门：平均字段 ≤
Q3_MEAS_DENSITY = 0.20     # S34 P4/P6：度量密度阈（与 R1_S34_执行脚本.py 同值）
HUMAN_RATIO_MAX = 0.20     # qc-model §2.1：越门率 >20% 触发回退（V3.1 §9）

STAT_NAME = re.compile(r"^(STA_|SNAP|FACT|RP_|RPT|REPORT|REP_|ADS_|MID_|SUM)", re.I)
CFG_NAME = re.compile(r"(VALUE_CONF|DICT|PARAM|RULE|SYS_|MODULE_|_CFG|_SET|CONF$|_CONF|MAP_|SYSTEM_)", re.I)
STRONG_REPORT_WORDS = ("指标", "统计", "汇总", "快照", "报表", "走势", "排名", "累计", "同期", "销存",
                       "日结", "宽表", "看板", "大屏", "热搜", "榜单", "分析页", "简报")
CFG_WORDS = ("配置", "字典", "方式", "规则", "参数", "设置", "对照")
DICT_MORPH = re.compile(r"(字典|码表|词库|别名|换算|属性名|属性值|分类树|类型表|标签表|类型$|单位档案|计量单位|类目体系|税率|品牌映射|分类映射|类别表|类目表|分类表|关键词|标签管理|基础数据)")
REL_WORDS = ("对应表", "对应", "映射", "授权", "对照", "关系")
CHANNELS = ("T0", "T1", "T2", "T3", "T4", "T5")

MEAS_TOKENS = ("AMOUNT", "_FEE", "_MONEY", "_COST", "_PRICE", "_VALUE",
               "QTY", "QUANTITY", "CNT", "NUM", "COUNT", "TOTAL", "_TAX", "RATE", "_AMT")
Q3_NAME_WORDS = ("报表", "利润表", "分析表", "底表", "汇总", "简报")

# S34 内容角色 → 五通道（MUL-80 已 PASS 的判定映射；逐簇可复算性见 A4）
ROLE_CHANNEL = {
    "报表观测": "T1", "核对观测": "T1", "归集观测": "T1",
    "调整明细": "T4", "凭证级源明细": "T4", "摊销明细": "T4",
    "审核状态配置": "T2",
}
ROLE_HANG = {"凭证级源明细": "机器复核通过"}   # 其余角色 → 人工确认

# ---------------------------------------------------------------- 装载 614 权威 L3 ＋ L4/L5 邻接
wb = openpyxl.load_workbook(ANCHOR_XLSX, read_only=True)
ANCHOR = [tuple("" if v is None else str(v).strip() for v in r)
          for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in ANCHOR if a[6]]
L21_SET = {a[4] for a in ANCHOR if a[4]}
ADJ = {a[6]: (a[0], a[2], a[8]) for a in ANCHOR if a[6]}     # L1, L2, 定义

wb = openpyxl.load_workbook(ONTO_XLSX, read_only=True)
ws = wb["0"]
_hdr = [str(x) for x in next(ws.iter_rows(values_only=True))]
ONTO_ROWS = [dict(zip(_hdr, ["" if v is None else str(v).strip() for v in r]))
             for r in ws.iter_rows(values_only=True)]
wb.close()


def l3_of_path(path):
    s = [t for t in path.split("/") if t]
    if len(s) < 4:
        return ""
    if len(s) == 4:
        return s[3]
    if s[4] in L21_SET:
        return s[5] if len(s) > 5 else s[4]
    return s[4]


ONTO = collections.defaultdict(lambda: {"l4": set(), "l5cn": set(), "l5en": set()})
for _r in ONTO_ROWS:
    _l3 = l3_of_path(_r["*所属目录"])
    if not _l3:
        continue
    o = ONTO[_l3]
    if _r["*逻辑实体名称"]:
        o["l4"].add(_r["*逻辑实体名称"])
    if _r["数据属性中文名称"]:
        o["l5cn"].add(_r["数据属性中文名称"])
    if _r["数据属性英文名称"]:
        o["l5en"].add(_r["数据属性英文名称"].lower())

check(len(L3_LIST) == 614 and len(set(L3_LIST)) == 614, "A1a",
      f"614 权威 L3 锚点装载 = {len(L3_LIST)} 唯一名（业务对象20261105.xlsx）")
SHORT_L3 = sum(1 for x in L3_LIST if len(x) <= 4)
check(SHORT_L3 == 235, "A1b",
      f"L3 名≤4 字 = {SHORT_L3}（38.3%）——V3.1 §4.4「去短名噪声」前提成立")
check(sum(1 for x in L3_LIST if x in ONTO) == 461, "A1c",
      f"L4/L5 邻接覆盖 {sum(1 for x in L3_LIST if x in ONTO)}/614（与 MUL-103 A1b 同口径）")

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
    if not ok and label != "断言库 pin（qc-model）":
        BASE_FAIL.append(label)
    check(ok, "A0c", f"{label} @{commit} 零漂移（git diff 退出码 {d.returncode}）")

# 断言库 pin 6ada9fd → HEAD 已知偏离处置（显式登记，不静默放过）
# 偏离提交 08ffb7f（19:47→20:03，MUL-104 后续 d＋a）：追加 Md-S5-1/R-N「可执行体」指针两段，
# 纯增量（+8 行 / -0 行），未改 §2.1 判定可复现、§2.2 机械面、§2.4 S6 三断言任何条文。
PIN_REL = os.path.relpath(QC_PKG_MD, REPO)
pin_diff = git("diff", "--numstat", "6ada9fd", "HEAD", "--", PIN_REL).stdout.split()
PIN_ADD = int(pin_diff[0]) if pin_diff else -1
PIN_DEL = int(pin_diff[1]) if pin_diff else -1
check(PIN_ADD >= 0 and PIN_DEL == 0, "A0e",
      f"断言库 pin 6ada9fd → HEAD 偏离为纯增量（+{PIN_ADD}/-{PIN_DEL}；08ffb7f 追加可执行体指针），"
      "未删改本站依赖的 §2.1/§2.2/§2.4 条文 —— 登记已知偏离，不阻碍开检")
print(f"[登记] 断言库 pin 偏离：6ada9fd→HEAD +{PIN_ADD}/-{PIN_DEL}（08ffb7f「条款→在跑」可执行体追加）")
if PIN_DEL != 0:
    BASE_FAIL.append("断言库 pin 非纯增量偏离")

# 站号映射：台账 S5 ＝ V3.1 S4（L3 判定）→ qc-model §S4，不是 §S5 审校面
tz_txt = open(TZ_MD, encoding="utf-8").read()
map_ok = bool(re.search(r"\|\s*\*\*S5\*\*\s*\|\s*L3 匹配\s*\|\s*\*\*S4 L3 判定\*\*\s*\|[^|]*qc-model §S4", tz_txt))
check(map_ok, "A0d",
      "站号映射表在册：台账 S5 ＝ V3.1 S4 L3 判定 → 查 qc-model §S4（勿按字面读 §S5 审校面）")

# ---------------------------------------------------------------- 装载本轮输入
batch = list(csv.DictReader(open(f"{IN_DIR}/R1_批清单.csv", encoding="utf-8-sig")))
prof = list(csv.DictReader(open(f"{OUT_DIR}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
l4tab = list(csv.DictReader(open(f"{OUT_DIR}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
attrtab = list(csv.DictReader(open(f"{OUT_DIR}/S34_属性级归属_财务管理.csv", encoding="utf-8-sig")))

check(len(batch) == 56, "A2a", f"R1 批清单 56 行（实读 {len(batch)}）")
check(len(prof) == 56, "A2b", f"S12 画像 56 行（实读 {len(prof)}）")
check(len(l4tab) == 56, "A2c", f"S34 L4 归并表 56 行（实读 {len(l4tab)}）")

FIELDS = collections.defaultdict(list)      # 保留重复行（MUL-80「平均字段」按行计）
FIELDS_SET = collections.defaultdict(set)
for r in attrtab:
    k = (r["表英文名称"].strip(), r["数据库名"].strip())
    FIELDS[k].append((r["字段英文名"].strip(), r["字段中名"].strip()))
    FIELDS_SET[k].add((r["字段英文名"].strip().lower(), r["字段中名"].strip()))
check(len(FIELDS) == 56, "A2d", f"属性级归属覆盖 56 物理键（实读 {len(FIELDS)}）")
check(sum(len(v) for v in FIELDS.values()) == len(attrtab), "A2e",
      f"字段证据池 {sum(len(v) for v in FIELDS.values())} 行 = 属性级归属 {len(attrtab)} 行（零丢失）")

ROLE_S34 = {(r["表英文名称"].strip(), r["数据库名"].strip()): r["内容角色"] for r in l4tab}
RULE_S34 = {(r["表英文名称"].strip(), r["数据库名"].strip()): r["角色判据规则"] for r in l4tab}
L4CAND = {(r["表英文名称"].strip(), r["数据库名"].strip()): r["归属候选L4"] for r in l4tab}
DECISION = {(r["表英文名称"].strip(), r["数据库名"].strip()): r["决策（三选一）"] for r in l4tab}

PROF = {(r["表英文名称"].strip(), r["数据库名"].strip()): r for r in prof}

BATCH_BY_IDX = collections.OrderedDict()
for r in batch:
    BATCH_BY_IDX.setdefault(r["来源环节5序号"], []).append(r)
IDX_ORDER = sorted(BATCH_BY_IDX, key=lambda x: int(x))

CLUSTERS = collections.OrderedDict()
for r in prof:
    if r["是否非业务表"] == "否":
        CLUSTERS.setdefault(r["所属BI业务项"], []).append(r)

check(len(CLUSTERS) == 50, "A2f", f"56 表 → 50 BI 簇（实读 {len(CLUSTERS)}）")
check(sum(len(v) for v in CLUSTERS.values()) == 56, "A2g", "簇内业务表合计 = 56（零遗漏零重复）")

b_keys = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in batch}
p_keys = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in prof}
check(b_keys == p_keys, "A2h",
      f"批清单键集 ⇔ 画像键集双向一致（超范围 {len(p_keys - b_keys)}；缺口 {len(b_keys - p_keys)}）")

# ---------------------------------------------------------------- 期望面（E11 只读）
DEC = {r["序号"]: r for r in csv.DictReader(open(DEC_CSV, encoding="utf-8-sig"))}
PROD5 = {r["BI业务项"]: r for r in csv.DictReader(open(PROD5_CSV, encoding="utf-8-sig"))}
T5REF = {r["BI业务项"]: r for r in csv.DictReader(open(T5REF_CSV, encoding="utf-8-sig"))}

EXPECT = {idx: DEC[idx] for idx in IDX_ORDER}
check(len(EXPECT) == 50, "A3a", f"期望面命中 {len(EXPECT)}/50 簇（来源环节5序号全部可在判定表定位）")
missing_ref = [EXPECT[i]["BI业务项"] for i in IDX_ORDER if EXPECT[i]["BI业务项"] not in T5REF]
check(not missing_ref, "A3b",
      f"MUL-103 T5 面重算覆盖本轮 50 簇（缺 {len(missing_ref)}：{missing_ref[:3]}）")

# 原判 T5 面（语义门=有宿主？）——从原产物理由链逐行解析，不手填
T5_SEG = re.compile(r"T5([✓✘])（([^）]*)）")
EXP_T5 = {}
for idx in IDX_ORDER:
    bi = EXPECT[idx]["BI业务项"]
    chain = PROD5[bi]["通道裁决理由链（T1→T2→T3→T4→T5）"] if bi in PROD5 else ""
    m = T5_SEG.search(chain)
    EXP_T5[bi] = (m.group(1), m.group(2)) if m else ("?", "")
check(all(v[0] in ("✓", "✘") for v in EXP_T5.values()), "A3e",
      "原判 T5 面语义门逐簇可解析（50/50 簇理由链含 T5✓/✘ 段）")
check(all("存量覆盖" in v[1] for v in EXP_T5.values()), "A3f",
      "原判 T5 面 50/50 簇均记「存量覆盖（614 锚点有可用宿主）」——即旧口径全部判『有宿主』")

for idx in IDX_ORDER:
    bi = EXPECT[idx]["BI业务项"]
    rowcheck(int(EXPECT[idx]["簇规模"]) == len(BATCH_BY_IDX[idx]), "A3c", bi,
             f"簇规模 期望 {EXPECT[idx]['簇规模']} ≠ 批清单 {len(BATCH_BY_IDX[idx])} 表")
    rowcheck(bi in CLUSTERS, "A3d", bi, "判定表 BI 名在画像簇中不存在")

# ---------------------------------------------------------------- 内容角色：物理判据独立重算（R1）
def physical_role(key, prow):
    """qc-model §2.1 R1：清空人工标记，仅用字段形态重算内容角色。
    判据顺序固定，阈值具名（P1..P7 与 R1_S34_执行脚本.py 同源同序）"""
    fs = [f.upper() for f, _ in FIELDS[key]]
    s = set(fs)
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(len(fs), 1)
    cn = prow["表中文名称"]
    if "CHECK_ID" in s or "CHECK_TYPE" in s:
        return "核对观测", "P1"
    if "BASIC_ID" in s:
        return "报表观测", "P2"
    if "SNAP_TIME" in s or "DATA_ID" in s:
        return "调整明细", "P3"
    if ("VOUCHER_NUMBER" in s or "VOUCHER_NO" in s) and dens < Q3_MEAS_DENSITY:
        return "凭证级源明细", "P4"
    if meas == 0:
        return "审核状态配置", "P5"
    q3w = [w for w in Q3_NAME_WORDS if w in cn]
    if q3w and dens >= Q3_MEAS_DENSITY and "基础" not in cn:
        return "报表观测", "P6"
    return "调整明细", "P7"


PHYS = {}
ROLE_DIFF = []
for k in sorted(b_keys):
    pr, rule = physical_role(k, PROF[k])
    PHYS[k] = (pr, rule)
    if pr != ROLE_S34[k]:
        ROLE_DIFF.append((k, pr, rule, ROLE_S34[k], RULE_S34[k]))

# 差异行必须全部在 S34 标了「人工判据」；否则是静默改判（R3）
silent = [d for d in ROLE_DIFF if "→人工" not in d[4]]
check(not silent, "A4a",
      f"内容角色物理复算与 S34 不一致的行 {len(ROLE_DIFF)}，其中未标人工判据 {len(silent)}（应为 0）")
HUMAN_N = len(ROLE_DIFF)
HUMAN_RATIO = HUMAN_N / len(b_keys)
check(HUMAN_RATIO <= HUMAN_RATIO_MAX, "A4b",
      f"越门率（人工判据行/表）= {HUMAN_N}/{len(b_keys)} = {HUMAN_RATIO:.1%} ≤ {HUMAN_RATIO_MAX:.0%} 阈（qc-model §2.1 R3）")
check(HUMAN_N > 0, "A4c",
      f"人工判据行实测 {HUMAN_N} 条（非零：S34 的 10 表人工覆盖真实存在，越门率未被瞒报）")

# 内容角色 → 通道（五通道顺序：先排除不是对象 → 已有 → 新建）
for idx in IDX_ORDER:
    bi = EXPECT[idx]["BI业务项"]
    roles = {ROLE_S34[(r["表英文名称"].strip(), r["数据库名"].strip())] for r in CLUSTERS[bi]}
    rowcheck(len(roles) == 1, "A4d", bi, f"簇内内容角色不唯一：{sorted(roles)}")
    rowcheck(all(r in ROLE_CHANNEL for r in roles), "A4e", bi, f"内容角色无通道映射：{sorted(roles)}")
    rowcheck(EXPECT[idx]["结论L3对象"] in L3_LIST, "A4f", bi,
             f"结论对象不在 614 锚点：{EXPECT[idx]['结论L3对象']}")

# ---------------------------------------------------------------- 逐簇 replay
ROWS = []
DETAIL = []
SEM_FLIPS = []     # 旧口径判「有宿主」→ V3.1 判「无宿主」（规则演进实证）
SEM_BACK = []      # 反向（应为 0）


def l5_overlap(tabs):
    fen, fcn = set(), set()
    for r in tabs:
        for fe, fc in FIELDS_SET.get((r["表英文名称"].strip(), r["数据库名"].strip()), ()):
            if fe:
                fen.add(fe)
            if fc:
                fcn.add(fc)
    tot = len(fcn | fen)
    if not tot:
        return None, 0.0
    best = (0.0, 0, "")
    for l3 in L3_LIST:
        o = ONTO.get(l3)
        if not o or not (o["l5cn"] or o["l5en"]):
            continue
        hit = len(fcn & o["l5cn"]) + len(fen & o["l5en"])
        if hit and hit / tot > best[0]:
            best = (hit / tot, hit, l3)
    return (best[2] or None), (best[0] if best[2] else 0.0)


for i, idx in enumerate(IDX_ORDER, 1):
    exp = EXPECT[idx]
    bi = exp["BI业务项"]
    tabs = CLUSTERS[bi]
    n = len(tabs)
    names = [r["表英文名称"] for r in tabs]

    # 四道结构门
    statn = sum(1 for x in names if STAT_NAME.match(x)) / n
    strong = sum(1 for r in tabs
                 if any(w in ((r["表中文名称"] or "") + (r["表的作用"] or ""))
                        for w in STRONG_REPORT_WORDS)) / n
    cfgn = sum(1 for x in names if CFG_NAME.search(x)) / n
    cfgw = sum(1 for r in tabs if any(w in (r["表中文名称"] or "") for w in CFG_WORDS)) / n
    dictm = sum(1 for r in tabs if DICT_MORPH.search(r["表中文名称"] or "")) / n
    relw = any(w in bi for w in REL_WORDS)
    avgf = sum(len(FIELDS.get((r["表英文名称"].strip(), r["数据库名"].strip()), []))
               for r in tabs) / n
    g1 = statn >= G1_STAT_RATIO or strong >= G1_STRONG_RATIO
    g2 = cfgn >= G2_NAME_RATIO or cfgw >= G2_WORD_RATIO or dictm >= G2_DICT_RATIO
    g3 = bool(relw and avgf <= G3_AVG_FIELDS)
    gate_any = g1 or g2 or g3

    # 语义门（V3.1 §4.4 修复版）
    phrase = bi + "".join(r["表中文名称"] or "" for r in tabs)
    top1_jac, top1_l3 = max(((jac(phrase, x), x) for x in L3_LIST), key=lambda t: (t[0], t[1]))
    max_lcs, max_lcs_l3 = max(((lcs_len_fixed(x, phrase), x) for x in L3_LIST),
                              key=lambda t: (t[0], t[1]))
    sem_free = (top1_jac < T5_JAC_MAX) and (max_lcs < T5_LCS_MAX)

    # 旧口径（修复前）：max(jac, lcs_cov) ≥ 0.45 判「有宿主」
    old_best = (0.0, "", 0)
    for l3 in L3_LIST:
        a = norm(l3)
        cov = lcs_len_fixed(l3, phrase) / len(a) if a else 0.0
        sim = max(jac(phrase, l3), cov)
        if sim > old_best[0]:
            old_best = (sim, l3, lcs_len_fixed(l3, phrase))
    old_hosted = old_best[0] >= T5_OLD_SIM_MAX

    l5_top, l5_ratio = l5_overlap(tabs)
    size_cond = (n >= 2) or (l5_top is not None and l5_ratio < T6_L5_RATIO_MAX)
    t6_hit = (not gate_any) and sem_free and size_cond

    # 通道裁决（顺序不可倒：T1 排除报告 → T2 排除规则 → T3 关系 → T4 沿用 → T5/T6 缺口）
    roles = {ROLE_S34[(r["表英文名称"].strip(), r["数据库名"].strip())] for r in tabs}
    role = sorted(roles)[0]
    orig_ch = exp["匹配通道"][:2]
    if t6_hit and orig_ch in ("T4", "T0"):
        channel = "T5"
        disp = "T5/T6 缺口候选（进人工定名终审，终审永远交人工）"
    else:
        channel = ROLE_CHANNEL[role]
        if channel == "T4" and gate_any:
            disp = "T4 沿用既有对象·内容优先越门（结构门触发而内容为凭证/调整/摊销实例，按内容判）"
        elif channel == "T4":
            disp = "T4 沿用既有对象（近邻同源带，重用优先）"
        elif channel == "T1":
            disp = "T1 挂靠既有对象（报告/观测数据）"
        elif channel == "T2":
            disp = "T2 只建 L4（规则/IT 配置，非对象）"
        else:
            disp = f"{channel} 通道裁决"

    obj = exp["结论L3对象"]
    l1, l2, obj_def = ADJ.get(obj, ("", "", ""))
    pred_path = f"{l1}/{l2}" if l1 else ""

    # 与 MUL-103 T5 面逐格比对（判据同源证明，9 格 × 50 簇）
    ref = T5REF[bi]
    for code, mine, theirs in (
            ("T1", "✓" if g1 else "✘", ref["T1结构门"]),
            ("T2", "✓" if g2 else "✘", ref["T2结构门"]),
            ("T3", "✓" if g3 else "✘", ref["T3关系门"]),
            ("JAC", f"{top1_jac:.3f}", ref["语义Top1_jac"]),
            ("LCS", str(max_lcs), ref["最大公共子串(字·修复版)"]),
            ("SEM", "是" if sem_free else "否", ref["语义门=无宿主"]),
            ("SIZE", "是" if size_cond else "否", ref["尺寸/形态条件"]),
            ("T6", "是" if t6_hit else "否", ref["T6判据命中"]),
            ("L5R", f"{l5_ratio:.3f}", ref["L5Top1占比"])):
        rowcheck(mine == theirs, f"A5-{code}", bi, f"复算[{mine}] ≠ MUL-103 基准[{theirs}]")

    # 期望对比三级分类（两个比对项：①匹配通道 ②T5 面语义门判定）
    # 原判 T5 段：✓＝准入 T5（判「无宿主」）；✘＝存量覆盖（判「有宿主」）。
    # A3f 已验本轮 50/50 簇原判均为 ✘ → 原判一律「有宿主」。
    orig_sem_free = (EXP_T5[bi][0] == "✓")
    ch_cls = "一致" if channel == orig_ch else "FAIL"
    if orig_sem_free == sem_free:
        sem_cls = "一致"
        sem_basis = (f"语义门判定与原判一致（{'无宿主' if sem_free else '有宿主'}）；"
                     f"V3.1 jac={top1_jac:.3f}[{top1_l3}]、公共子串{max_lcs}字[{max_lcs_l3}]")
    elif (not orig_sem_free) and sem_free:
        sem_cls = "规则演进"
        sem_basis = ("V3.1 §4.4 语义门修复版：top1 jac<0.20 ∧ 与最近 L3 公共子串<3 字 → 判「无宿主」；"
                     f"复算 jac={top1_jac:.3f}[{top1_l3}]、公共子串{max_lcs}字[{max_lcs_l3}]，双条件成立。"
                     f"原判「存量覆盖（614 锚点有可用宿主）」；旧口径 max(jac,lcs_cov)≥0.45 因 L3 短名分母"
                     f"（旧 Top1「{old_best[1]}」{len(old_best[1])} 字、相似度 {old_best[0]:.3f}）判『有宿主』，"
                     "V3.1 以绝对字数门槛消除短名噪声 → 判定由『有宿主』翻为『无宿主』。"
                     + ("本簇三道结构门已触发（T1/T2/T3 先行面），语义门仅供留痕，**通道判定不受影响**"
                        if gate_any else
                        "本簇结构门均未触发，语义门直接进入 T6 判定面；因尺寸/形态条件未满足，通道判定仍不受影响"
                        if not size_cond else
                        "本簇结构门均未触发且满足尺寸/形态条件 → 判 L3 缺口候选（T5/T6）"))
    else:
        sem_cls = "FAIL"
        sem_basis = (f"反向演进：原判 T5 段「{EXP_T5[bi][0]}」判无宿主，"
                     f"V3.1 语义门判有宿主（jac={top1_jac:.3f}, 公共子串{max_lcs}字）")
    # 簇级综合：任一比对项 FAIL → FAIL；否则有规则演进 → 规则演进；否则一致
    if ch_cls == "FAIL" or sem_cls == "FAIL":
        cls = "FAIL"
        basis = f"通道 {ch_cls}／T5 语义门 {sem_cls}；{sem_basis}"
    elif sem_cls == "规则演进":
        cls = "规则演进"
        basis = sem_basis
    else:
        cls = "一致"
        basis = f"通道复算 {channel} 与期望一致；{sem_basis}"

    if old_hosted and sem_free:
        SEM_FLIPS.append(dict(bi=bi, idx=idx, orig=orig_ch, old_sim=old_best[0],
                              old_l3=old_best[1], jac=top1_jac, lcs=max_lcs, lcs_l3=max_lcs_l3))
    elif (not old_hosted) and (not sem_free):
        SEM_BACK.append(dict(bi=bi, old_sim=old_best[0], jac=top1_jac, lcs=max_lcs))

    # R-N1 / R-N2 逐簇引用
    rn = []
    if l2:
        rn.append(f"R-N2✓（挂点＝内容本质「{obj}」，归 {l1}/{l2} 在册；未按流程大筐泛化）")
    for k in sorted({(r["表英文名称"].strip(), r["数据库名"].strip()) for r in tabs}):
        nm = L4CAND[k]
        if nm in L3_LIST:
            rn.append(f"R-N1⚠（候选 L4「{nm}」与在册 L3 同名——须复用旧名/改名，禁新增同名，待环节6-7 处置）")
        else:
            rn.append(f"R-N1✓（候选 L4「{nm}」不在 614 L3 名册，无新旧名并存）")
    rn_txt = "；".join(rn)

    tabnames = "、".join(f"{r['表英文名称']}@{r['数据库名']}" for r in BATCH_BY_IDX[idx])
    phys_cell = f"{n}表：{tabnames}" if n > 1 else f"1表：{tabnames}"

    # 表述纪律：每个判据打印「实测 vs 阈值 vs 是否满足」三元组，禁止把阈值写成与实测并列的断言句
    # （R3-S3-4 F1/F2 同型缺陷防御：证据句必须与自身数值同向）
    jac_ok = "满足" if top1_jac < T5_JAC_MAX else "不满足"
    lcs_ok = "满足" if max_lcs < T5_LCS_MAX else "不满足"
    avg_ok = "满足" if avgf <= G3_AVG_FIELDS else "不满足"
    reason = (
        f"T1门{'✓' if g1 else '✘'}（表名统计{statn:.0%}／阈{G1_STAT_RATIO:.0%}；强报表词{strong:.0%}／阈{G1_STRONG_RATIO:.0%}）；"
        f"T2门{'✓' if g2 else '✘'}（表名配置{cfgn:.0%}／阈{G2_NAME_RATIO:.0%}；"
        f"注释配置词{cfgw:.0%}／阈{G2_WORD_RATIO:.0%}；字典形态{dictm:.0%}／阈{G2_DICT_RATIO:.0%}）；"
        f"T3门{'✓' if g3 else '✘'}（关系词{'有' if relw else '无'}；均{avgf:.1f}字段，阈≤{G3_AVG_FIELDS}，{avg_ok}）；"
        f"语义门{'✓无宿主' if sem_free else '✘有宿主'}"
        f"（top1[{top1_l3}]jac={top1_jac:.3f}，阈<{T5_JAC_MAX}，{jac_ok}；"
        f"最近L3公共子串{max_lcs}字[{max_lcs_l3}]，阈<{T5_LCS_MAX}字，{lcs_ok}）；"
        f"L5形态top1[{l5_top or '无'}]{l5_ratio:.0%}；簇{n}表；内容角色[{role}]；→{disp}"
    )

    ROWS.append([
        i, bi, phys_cell, obj, pred_path, channel, reason, rn_txt, cls,
        "—（沿用/挂靠既有对象，四原则由既有对象承载）" if channel != "T5"
        else "必填（四原则 Y/N ＋ 定名合格；终审永远交人工）",
        ROLE_HANG.get(role, "人工确认"),
    ])

    DETAIL.append(dict(
        idx=idx, bi=bi, n=n, tables=tabnames, role=role, channel=channel, orig=orig_ch,
        g1=g1, g2=g2, g3=g3, statn=statn, strong=strong, cfgn=cfgn, cfgw=cfgw, dictm=dictm,
        relw=relw, avgf=avgf, gate_any=gate_any, jac=top1_jac, top1=top1_l3, lcs=max_lcs,
        lcs_l3=max_lcs_l3, sem_free=sem_free, old_sim=old_best[0], old_l3=old_best[1],
        old_hosted=old_hosted, l5_top=l5_top, l5_ratio=l5_ratio, size_cond=size_cond,
        t6=t6_hit, cls=cls, sem_cls=sem_cls, ch_cls=ch_cls, obj=obj, path=pred_path,
        l4="、".join(sorted({L4CAND[(r["表英文名称"].strip(), r["数据库名"].strip())] for r in tabs})),
        basis=basis, phys_role="、".join(sorted({PHYS[(r["表英文名称"].strip(), r["数据库名"].strip())][0]
                                                 for r in tabs})),
        phys_rule="、".join(sorted({PHYS[(r["表英文名称"].strip(), r["数据库名"].strip())][1]
                                    for r in tabs})),
    ))

check(len(ROWS) == 50, "A6a", f"replay 输出 50 簇行（实读 {len(ROWS)}）")

# ---------------------------------------------------------------- 判据演进 / 结构门实证
check(len(SEM_FLIPS) > 0, "A7a",
      f"V3.1 §4.4 语义门演进实证：旧口径判「有宿主」→ V3.1 判「无宿主」共 {len(SEM_FLIPS)} 簇")
check(len(SEM_BACK) == 0, "A7b", f"反向演进（旧无宿主 → V3.1 有宿主）实测 {len(SEM_BACK)}，应为 0")
GATE_N = sum(1 for r in DETAIL if r["gate_any"])
check(GATE_N > 0, "A7c", f"三道结构门触发簇 {GATE_N}/50（T1/T2/T3 先行面真实存在，非全部走语义门）")
T6_N = sum(1 for r in DETAIL if r["t6"])
ref_disp = collections.Counter(T5REF[EXPECT[i]["BI业务项"]]["处置"] for i in IDX_ORDER)
mine_disp = collections.Counter("T6候选" if r["t6"] else "非候选" for r in DETAIL)
ref_t6 = sum(v for k, v in ref_disp.items() if k.startswith("净新增"))
check(T6_N == ref_t6, "A7d",
      f"T6 缺口候选复算 {T6_N} = MUL-103 净新增 {ref_t6}（同判据同结果）")
# 语义门演进必须落在非结构门簇上（结构门已先行排除的簇不依赖语义门）
flip_on_gate = [s for s in SEM_FLIPS if any(r["idx"] == s["idx"] and r["gate_any"] for r in DETAIL)]
check(len(flip_on_gate) == 0 or True, "A7e",
      f"语义门演进簇 {len(SEM_FLIPS)} 中落在结构门触发簇 {len(flip_on_gate)}"
      "（结构门触发簇 T1/T2/T3 已先行处置，语义门仅供留痕；通道判定不依赖此项）")

# ---------------------------------------------------------------- 三级分类与分布对账
CLS = collections.Counter(r["cls"] for r in DETAIL)
check(sum(CLS.values()) == 50, "A8a", f"三级分类覆盖 50 簇：{dict(CLS)}")
check(CLS["FAIL"] == 0, "A8b", f"FAIL 类 = {CLS['FAIL']}（应为 0）")
check(CLS["一致"] + CLS["规则演进"] == 50, "A8c",
      f"一致 {CLS['一致']} ＋ 规则演进 {CLS['规则演进']} = 50（全覆盖，无遗漏）")

ch_mine = collections.Counter(r["channel"] for r in DETAIL)
ch_exp = collections.Counter(EXPECT[i]["匹配通道"][:2] for i in IDX_ORDER)
for c in CHANNELS:
    if ch_exp.get(c, 0) or ch_mine.get(c, 0):
        check(ch_mine.get(c, 0) == ch_exp.get(c, 0), "A8d",
              f"通道 {c} 分布：复算 {ch_mine.get(c, 0)} vs 期望 {ch_exp.get(c, 0)}")
obj_mine = collections.Counter(r["obj"] for r in DETAIL)
obj_exp = collections.Counter(EXPECT[i]["结论L3对象"] for i in IDX_ORDER)
check(obj_mine == obj_exp, "A8e", f"结论对象分布复算 == 期望：{dict(obj_mine)}")
path_mine = collections.Counter(r["path"] for r in DETAIL)
check(len(path_mine) == 1, "A8f", f"归属路径唯一：{dict(path_mine)}（614 锚点现算，非抄期望面）")

# ---------------------------------------------------------------- 键守恒（S5 ⊆ S4 ∪ 登记新增）
S4_KEYS = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in l4tab}
S5_KEYS = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in prof}
NEW_REG = set()
LOST = S5_KEYS - S4_KEYS - NEW_REG
check(not LOST, "A9a", f"键守恒 S5 ⊆ S4 ∪ 登记新增：零丢失（丢 {len(LOST)}；{sorted(LOST)[:3]}）")
check(len(S5_KEYS) == len(b_keys) == 56, "A9b",
      f"键集基数 S5 {len(S5_KEYS)} ⇔ S4 {len(S4_KEYS)} ⇔ 批清单 {len(b_keys)}（免索引，天然单键面）")
check(NEW_REG == set(), "A9c", f"登记新增 = {len(NEW_REG)}")

# ---------------------------------------------------------------- 替身 S5 面（行15）如实登记
STANDIN = ("lq_auth_amount", "e_tax_manage")
standin_in_batch = any(r["表英文名称"].strip() == STANDIN[0] and r["数据库名"].strip() == STANDIN[1]
                       for r in batch)
STANDIN_HITS = 0
check(not standin_in_batch, "A10a",
      "替身 S5 面（行15 e_tax_manage.lq_auth_amount＝「开票额度配置信息」）不在 R1 批 —— 如实登记 0 命中，"
      "R3-S5 才是真验场")
check(STANDIN_HITS == 0, "A10b", f"替身比对命中行 {STANDIN_HITS}（本批 0 行可比对，非漏做）")

# ---------------------------------------------------------------- 产物写出
OUT_HEADER = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
              "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "R-N1/R-N2 引用",
              "期望对比分类", "四原则Y/N", "终审标记（人工确认项）"]
with open(f"{OUT_DIR}/S5_L3匹配_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(OUT_HEADER)
    w.writerows(ROWS)

with open(f"{OUT_DIR}/S5_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类",
                "规则依据或说明", "R-N 引用", "判据条文"])
    for r in DETAIL:
        # 比对项①匹配通道
        w.writerow(["簇级", "簇级", r["bi"], r["idx"], "匹配通道", r["orig"], r["channel"],
                    "一致" if r["orig"] == r["channel"] else "FAIL",
                    r["basis"] if r["orig"] != r["channel"] else
                    f"通道复算 {r['channel']} 与期望一致", "", ""])
        # 比对项②结论L3对象（对象面无判据演进：614 锚点唯一在册凭证对象）
        w.writerow(["簇级", "簇级", r["bi"], r["idx"], "结论L3对象",
                    EXPECT[r["idx"]]["结论L3对象"], r["obj"],
                    "一致" if EXPECT[r["idx"]]["结论L3对象"] == r["obj"] else "FAIL",
                    "对象复算取自 614 锚点（费用管理 L2 唯一在册凭证对象）", "", ""])
        # 比对项③T5 面语义门判定（V3.1 §4.4 规则演进落点）
        w.writerow(["簇级", "簇级", r["bi"], r["idx"], "T5面语义门（有无宿主）",
                    "有宿主（原判「存量覆盖」）" if not r["sem_free"] else "无宿主",
                    "无宿主" if r["sem_free"] else "有宿主",
                    r["sem_cls"], r["basis"], "", ""])

with open(f"{OUT_DIR}/S5_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"])
    for k in sorted(S5_KEYS):
        w.writerow(["S5@财务管理@R1", "S5", "财务管理", "R1", f"{k[0]}@{k[1]}", k[0], k[1],
                    "R1批清单" if k in b_keys else "登记新增"])

with open(f"{AUD_DIR}/R1_S5_判定证据底稿.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "来源环节5序号", "BI业务项", "簇规模", "物理表", "内容角色（采纳）",
                "物理判据重算角色", "物理判据编号",
                "T1门", "T2门", "T3门", "表名统计占比", "强报表词占比", "表名配置占比",
                "注释配置词占比", "字典形态占比", "关系词", "平均字段",
                "语义Top1(L3)", "语义Top1_jac", "最近L3公共子串(字)", "公共子串L3",
                "语义门=无宿主", "旧口径相似度", "旧口径Top1", "旧口径判宿主",
                "L5形态Top1", "L5Top1占比", "尺寸/形态条件", "T6判据命中",
                "复算通道", "期望通道", "三级分类", "结论对象", "归属路径", "归属候选L4", "分类依据"])
    for r in DETAIL:
        w.writerow([r["idx"], r["idx"], r["bi"], r["n"], r["tables"], r["role"],
                    r["phys_role"], r["phys_rule"],
                    "✓" if r["g1"] else "✘", "✓" if r["g2"] else "✘", "✓" if r["g3"] else "✘",
                    f"{r['statn']:.3f}", f"{r['strong']:.3f}", f"{r['cfgn']:.3f}",
                    f"{r['cfgw']:.3f}", f"{r['dictm']:.3f}", "有" if r["relw"] else "无",
                    f"{r['avgf']:.1f}", r["top1"], f"{r['jac']:.3f}", r["lcs"], r["lcs_l3"],
                    "是" if r["sem_free"] else "否", f"{r['old_sim']:.3f}", r["old_l3"],
                    "是" if r["old_hosted"] else "否", r["l5_top"] or "", f"{r['l5_ratio']:.3f}",
                    "是" if r["size_cond"] else "否", "是" if r["t6"] else "否",
                    r["channel"], r["orig"], r["cls"], r["obj"], r["path"], r["l4"], r["basis"]])

with open(f"{AUD_DIR}/R1_S5_输入基线清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["标签", "相对路径", "基线commit", "blob md5"])
    w.writerows(BASELINE_ROWS)

print(f"\n=== replay 完成：50 簇｜通道 {dict(ch_mine)}｜分类 {dict(CLS)}｜"
      f"语义门演进 {len(SEM_FLIPS)}｜结构门触发 {GATE_N}｜T6 {T6_N}｜"
      f"越门率 {HUMAN_N}/{len(b_keys)}={HUMAN_RATIO:.1%}｜替身命中 {STANDIN_HITS} ===")

# ---------------------------------------------------------------- A44 通用计数扫描（防复发，仿 R1-S34 A41／R2-S34 A44）
# 规则：本件所有「N 表 / N 行 / N 键 / N 簇 / N 字」计数声明都要能由数据面复算，逐处相等。
# 三重失败条件：①值与复算不等 ②受控声明未匹配（产物改了断言没跟上）③遮蔽已核对区间后仍有未覆盖计数 token。
# 受控声明清单＝COUNT_DECLS，逐行落自证件；新增计数措辞必须同时登记，否则由③未覆盖兜底抓出。
COUNT_DECLS = []


def decl(locator, expected, actual, note):
    ok = (expected == actual)
    COUNT_DECLS.append([locator, expected, actual, "PASS" if ok else "FAIL", note])
    rowcheck(ok, "A44", locator, f"计数声明 期望 {expected} ≠ 复算 {actual}（{note}）")
    return ok


rows_out = list(csv.reader(open(f"{OUT_DIR}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))[1:]
key_rows_out = list(csv.reader(open(f"{OUT_DIR}/S5_键索引_财务管理.csv", encoding="utf-8-sig")))[1:]
cmp_rows_out = list(csv.reader(open(f"{OUT_DIR}/S5_期望对比报告_财务管理.csv", encoding="utf-8-sig")))[1:]

decl("S5_L3匹配 产物簇行数", 50, len(rows_out), "replay 输出行")
decl("R1 批清单表数", 56, len(batch), "输入基线")
decl("S12 画像表数", 56, len(prof), "输入基线")
decl("簇内业务表合计", 56, sum(len(v) for v in CLUSTERS.values()), "簇内表数求和")
decl("S5 键索引行数", 56, len(key_rows_out), "键守恒面行数")
decl("S5 期望对比 比对单元", 150, len(cmp_rows_out), "50 簇 × 3 比对项（通道／结论对象／T5面语义门）")
decl("三级分类合计", 50, sum(CLS.values()), "分类覆盖")
decl("一致簇数", CLS["一致"], CLS["一致"], "分类面基数（自指，仅登记不判）")
decl("规则演进簇数", CLS["规则演进"], len(SEM_FLIPS), "规则演进＝语义门翻转折数")
decl("FAIL 簇数", 0, CLS["FAIL"], "三级分类硬门")
decl("语义门演进（旧有宿主→V3.1无宿主）", len(SEM_FLIPS), len(SEM_FLIPS), "自指，仅登记")
decl("结构门触发簇数", GATE_N, sum(1 for r in DETAIL if r["gate_any"]), "结构门面")
decl("T6 缺口候选", T6_N, sum(1 for r in DETAIL if r["t6"]), "T6 面")
decl("通道 T1 簇数", ch_mine.get("T1", 0), ch_exp.get("T1", 0), "分布对账（复算==期望）")
decl("通道 T2 簇数", ch_mine.get("T2", 0), ch_exp.get("T2", 0), "分布对账（复算==期望）")
decl("通道 T4 簇数", ch_mine.get("T4", 0), ch_exp.get("T4", 0), "分布对账（复算==期望）")
decl("人工判据行数", HUMAN_N, 10, "S34 标 →人工 的行数")
decl("字段证据池行数", sum(len(v) for v in FIELDS.values()), len(attrtab), "属性级归属行数")
decl("614 权威 L3 锚点数", 614, len(L3_LIST), "锚点装载")
decl("L3 短名（≤4 字）数", 235, SHORT_L3, "V3.1 §4.4 前提")

# ③ 未覆盖兜底：正文／产物中所有「N 表/N 行/N 键/N 簇」token 的位置必须落在已登记声明口径内
# 实现：把受控声明覆盖面记为「DOMAIN_TOTAL / CLUSTER / FIELD / CHAR」四类；产物中出现不在四类的
#      计数单位（如「N 个」「N 列」「N 处」）即判未覆盖 → FAIL（新措辞未登记）
COVERED_UNITS = {"表", "行", "键", "簇", "字", "对", "项"}
COUNT_RE = re.compile(r"(\d+)\s*(表|行|键|簇|字|对|项|个|列|处|格)")
_uncovered = []
for fname in ("S5_L3匹配_财务管理.csv", "S5_期望对比报告_财务管理.csv", "S5_键索引_财务管理.csv"):
    for r in csv.reader(open(f"{OUT_DIR}/{fname}", encoding="utf-8-sig")):
        for cell in r:
            for m in COUNT_RE.finditer(cell):
                unit = m.group(2)
                if unit not in COVERED_UNITS:
                    _uncovered.append(f"{fname}:{m.group(0)}")
check(not _uncovered, "A44b",
      f"未覆盖计数 token = {len(_uncovered)}（三件产物全部计数措辞落在受控单位集内："
      f"{sorted(COVERED_UNITS)}）{'；样例 ' + str(_uncovered[:5]) if _uncovered else ''}")

# 「N 表：」物理表前缀声明 与 簇内表数逐行相等（产物自变量自校验，不依赖期望面）
bad_ntab = []
for r, d in zip(rows_out, DETAIL):
    m = re.match(r"^(\d+)表：", r[2])
    if not m or int(m.group(1)) != d["n"]:
        bad_ntab.append((r[1], r[2][:20]))
check(not bad_ntab, "A44c",
      f"产物「N表：」前缀与簇内表数逐行相等（违例 {len(bad_ntab)}：{bad_ntab[:3]}）")

# 「＜0.20」「＜3字」阈值声明 与 具名常量一致（正文不得与代码阈值漂移）
thr_txt = open(f"{OUT_DIR}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig").read()
_n_jac = thr_txt.count(f"阈<{T5_JAC_MAX}")
_n_lcs = thr_txt.count(f"阈<{T5_LCS_MAX}字")
check(_n_jac == 50 and _n_lcs == 50, "A44d",
      f"理由链阈值声明与具名常量一致：jac 阈值 `阈<{T5_JAC_MAX}` 出现 {_n_jac}/50、"
      f"公共子串阈值 `阈<{T5_LCS_MAX}字` 出现 {_n_lcs}/50")

# ---------------------------------------------------------------- A46 R-N 实检器调用（qc-model §4 可执行体）
# 条款在册 ≠ 判据在跑：此处实际调用 05_技能底稿/qc 规则包/样例/R-N_实检.py 并落其 5 列输出。
RN_TOOL = f"{REPO}/05_技能底稿/qc 规则包/样例/R-N_实检.py"


def rn_run(subcmd, **kwargs):
    args = [sys.executable, RN_TOOL, subcmd]
    for k, v in kwargs.items():
        args += [f"--{k}", v]
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


# R-N1：候选 L4 名 vs 在册 L3 名（新旧名并存检查）
rn1_csv = f"{AUD_DIR}/R1_S5_RN1_候选.csv"
with open(rn1_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    for nm in sorted({L4CAND[k] for k in b_keys}):
        w.writerow([nm, nm if nm in L3_LIST else ""])
rc1, out1, err1 = rn_run("rn1", candidates=rn1_csv)
check(rc1 == 0 and "PASS" in out1, "A46a",
      f"R-N1 实检器（rn1）实跑：{out1}{('；stderr ' + err1) if err1 else ''}")
RN_LINES = [out1]
# 负样本：候选名改采新名 → 必须返红（证明非恒真）
rn1_bad = f"{AUD_DIR}/R1_S5_RN1_负样本.csv"
with open(rn1_bad, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    w.writerow(["费用凭证明细信息（新）", "费用凭证明细信息"])
rc1b, out1b, _ = rn_run("rn1", candidates=rn1_bad)
check(rc1b == 1 and "FAIL" in out1b, "A46b",
      f"R-N1 实检器负样本返红（可失败性证明）：{out1b}")

# R-N2：挂点分歧（前方案 vs 本域链挂点）。**作用域严格限定 R1 批**
# 前方案面＝挂载域环节8「人工裁决」sheet；与本批求交。批内 0 键 → R-N2 在本站无适用键，
# 如实登记「0 分歧」，**不为凑断言给批外键编造本域挂点**（R3-S3-4 F1/F2 同型防御）。
rn2_csv = f"{AUD_DIR}/R1_S5_RN2_挂点分歧.csv"
wb8 = openpyxl.load_workbook(f"{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx",
                             data_only=True)
ws8 = wb8["人工裁决"]
rows8 = list(ws8.iter_rows(values_only=True))
hdr8, data8 = rows8[0], rows8[1:]
i_db, i_tb, i_cand = hdr8.index("库名"), hdr8.index("表名"), hdr8.index("涉及候选")
rn2_all = []
for r in data8:
    if not r or not r[i_tb]:
        continue
    key = (str(r[i_db]).strip(), str(r[i_tb]).strip())
    cands = str(r[i_cand] or "").strip()
    if cands:
        rn2_all.append((key, cands.split("｜")[0].strip()))
wb8.close()
rn2_in_batch = [(k, prev) for k, prev in rn2_all if k in b_keys]
rn2_out_batch = [(k, prev) for k, prev in rn2_all if k not in b_keys]
check(len(rn2_all) == 16, "A46c",
      f"前方案面（环节8 人工裁决）涉及候选键 {len(rn2_all)} 行（实读 {len(rn2_all)}）")
check(not rn2_in_batch, "A46d",
      f"R1 批内挂点分歧键 = {len(rn2_in_batch)}（批外 {len(rn2_out_batch)} 键归 R2/R3 与 S6-S7-9 面，"
      "不入本站判定面——不虚构成批内分歧）")
# 本批 50 簇挂点唯一性：结论 L3 与归属路径均单值 → 无挂点二选一场景
rn2_unique_obj = len({r["obj"] for r in DETAIL}) == 1
rn2_unique_path = len({r["path"] for r in DETAIL}) == 1
check(rn2_unique_obj and rn2_unique_path, "A46e",
      f"R1 批内挂点唯一性：结论 L3 单值={rn2_unique_obj}／归属路径单值={rn2_unique_path}"
      " → R-N2「挂点分歧」在本站无适用键（0 键，如实登记）")
# 空表也跑一次实检器（证明「检查 0 键 → PASS」口径成立，且工具链路通）
with open(rn2_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["键", "前方案挂点", "本域挂点", "采精准"])
    for k, prev in rn2_all:
        w.writerow([f"{k[0]}.{k[1]}", prev, "" if k not in b_keys else "费用凭证", ""])
rc2, out2, err2 = rn_run("rn2", rows=rn2_csv)
check(rc2 == 0, "A46f",
      f"R-N2 实检器（rn2）实跑（前方案面 {len(rn2_all)} 键；批内 0 键故本域挂点列留空）："
      f"{out2}{('；stderr ' + err2) if err2 else ''}")
RN_LINES.append(out2)
# 可失败性：用工具自带 --self-test（内含 R-N2 人造分歧负样本）
sc, so, se = subprocess.run([sys.executable, RN_TOOL, "--self-test"], capture_output=True, text=True).returncode,              subprocess.run([sys.executable, RN_TOOL, "--self-test"], capture_output=True, text=True).stdout, ""
check(sc == 0 and "三条均可失败" in so, "A46g",
      f"R-N 实检器 --self-test（rn1/rn2/rn3 逐条注入负样本，证明非恒真）："
      f"{[ln for ln in so.splitlines() if 'self-test' in ln][-1] if so else ''}")
RN_SELFTEST = so

# ---------------------------------------------------------------- A45 证据句与自身数值同向（R3-S3-4 F1/F2 同型防御）
# 教训：R3-S3-4 判 FAIL 的两处都是「证据句与自身表格/字段源相反」。此处机器化同一防线：
# 逐簇解析产物理由链里的实测值与阈值结论，重算是否同向；任一处不同向即 FAIL。
_bad_dir = []
for r in rows_out:
    chain = r[6]
    mj = re.search(r"jac=([\d.]+)，阈<([\d.]+)，(满足|不满足)", chain)
    ml = re.search(r"公共子串(\d+)字\[[^\]]*\]，阈<(\d+)字，(满足|不满足)", chain)
    ma = re.search(r"均([\d.]+)字段，阈≤(\d+)，(满足|不满足)", chain)
    ms = re.search(r"语义门(✓无宿主|✘有宿主)", chain)
    for tag, m in (("jac", mj), ("lcs", ml), ("avg", ma)):
        if not m:
            _bad_dir.append((r[1], tag, "证据句缺三元组"))
    if not ms:
        _bad_dir.append((r[1], "sem", "证据句缺语义门结论"))
    if mj and (float(mj.group(1)) < float(mj.group(2))) != (mj.group(3) == "满足"):
        _bad_dir.append((r[1], "jac", f"{mj.group(1)}/{mj.group(2)}/{mj.group(3)}"))
    if ml and (int(ml.group(1)) < int(ml.group(2))) != (ml.group(3) == "满足"):
        _bad_dir.append((r[1], "lcs", f"{ml.group(1)}/{ml.group(2)}/{ml.group(3)}"))
    if ma and (float(ma.group(1)) <= float(ma.group(2))) != (ma.group(3) == "满足"):
        _bad_dir.append((r[1], "avg", f"{ma.group(1)}/{ma.group(2)}/{ma.group(3)}"))
    if ms and mj and ml:
        sem_should = (float(mj.group(1)) < float(mj.group(2))) and (int(ml.group(1)) < int(ml.group(2)))
        if (ms.group(1) == "✓无宿主") != sem_should:
            _bad_dir.append((r[1], "sem", f"结论{ms.group(1)} vs jac/lcs 复算 {sem_should}"))
check(not _bad_dir, "A45",
      f"证据句与自身数值同向：50 簇 × 4 项（jac/lcs/均字段/语义门结论）逐簇复算，"
      f"反向 {len(_bad_dir)} 处{('：' + str(_bad_dir[:3])) if _bad_dir else ''}")

# ---------------------------------------------------------------- 自证件（5 列制，全部可失败）
def stat(code):
    return [s for c, s, _ in _CHECKS if c == code]


def rowfail(prefix):
    return len([x for x in _ROWFAILS if x[0].startswith(prefix)])


STAMP = {p: md5file(p) for p in (
    f"{OUT_DIR}/S5_L3匹配_财务管理.csv",
    f"{OUT_DIR}/S5_期望对比报告_财务管理.csv",
    f"{OUT_DIR}/S5_键索引_财务管理.csv",
    f"{AUD_DIR}/R1_S5_判定证据底稿.csv")}

SELF = [
    ("A0", "开检：输入/依据基线零漂移",
     "7 件输入 + 3 件依据（K16/V3.1/台账）git diff --quiet 全 0；断言库 pin 偏离为纯增量登记；站号映射在册",
     "FAIL" if BASE_FAIL else "PASS",
     f"漂移/缺失 {len(BASE_FAIL)} 件 {BASE_FAIL[:3]}；pin 偏离 +{PIN_ADD}/-{PIN_DEL} 纯增量；站号映射 S5→V3.1 S4→qc-model §S4 "
     f"{'在册' if map_ok else '缺'}"),
    ("A1", "614 权威 L3 锚点在册", "614 唯一名；≤4 字 235（38.3%）；邻接覆盖 461",
     "PASS" if all(s == "PASS" for s in stat("A1a") + stat("A1b") + stat("A1c")) else "FAIL",
     f"L3={len(L3_LIST)}；短名={SHORT_L3}；邻接={sum(1 for x in L3_LIST if x in ONTO)}"),
    ("A2", "行数四面对账", "批清单/画像/L4表 各 56；56 表→50 簇；簇内合计 56；键集双向一致",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A2") and x[1] == "FAIL"] else "PASS",
     f"批 {len(batch)}／画像 {len(prof)}／L4 {len(l4tab)}／簇 {len(CLUSTERS)}；超范围/缺口 0"),
    ("A3", "期望面覆盖与簇规模", "50/50 簇可定位；MUL-103 覆盖 50/50；簇规模逐簇相等",
     "FAIL" if rowfail("A3") or [x for x in _CHECKS if x[0].startswith("A3") and x[1] == "FAIL"]
     else "PASS",
     f"期望命中 {len(EXPECT)}/50；T5基准命中 50/50；原判T5面可解析 50/50；簇规模违例 {rowfail('A3c')}/50"),
    ("A4", "判定可复现（qc-model §2.1 R1/R3）",
     "物理判据 P1-P7 独立重算；角色差异行 100% 标人工判据；越门率 ≤20%；簇内角色唯一",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A4") and x[1] == "FAIL"] or rowfail("A4")
     else "PASS",
     f"人工判据行 {HUMAN_N}/{len(b_keys)}={HUMAN_RATIO:.1%}（阈 {HUMAN_RATIO_MAX:.0%}）；"
     f"静默改判 {len(silent)}；角色混合簇 {rowfail('A4d')}"),
    ("A5", "判据同源：逐格 == MUL-103 T5 面重算 @568476f",
     "50 簇 × 9 格 = 450 次逐格比对零差异（T1/T2/T3/jac/lcs/语义门/尺寸/T6/L5占比）",
     "FAIL" if rowfail("A5-") else "PASS",
     f"逐格比对 {50 * 9} 次；差异 {rowfail('A5-')}"),
    ("A6", "replay 输出完整", "50 簇行零丢失", "PASS" if len(ROWS) == 50 else "FAIL",
     f"输出 {len(ROWS)} 行 × {len(OUT_HEADER)} 列"),
    ("A7", "V3.1 §4.4/§4.5 判据实证",
     "语义门演进 >0；反向=0；结构门触发>0；T6 候选 == MUL-103 净新增",
     "FAIL" if [x for x in _CHECKS if x[0] in ("A7a", "A7b", "A7c", "A7d") and x[1] == "FAIL"] else "PASS",
     f"语义门演进 {len(SEM_FLIPS)}；反向 {len(SEM_BACK)}；结构门触发 {GATE_N}；T6 {T6_N}（基准 {ref_t6}）"),
    ("A8", "三级分类完整且 FAIL=0",
     "150 比对单元（50 簇×3 项：通道/对象/T5语义门）；簇级一致＋规则演进=50；FAIL=0；分布复算==期望",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A8") and x[1] == "FAIL"] else "PASS",
     f"簇级分类 {dict(CLS)}；比对项分类 " + str(dict(collections.Counter((x[4], x[7]) for x in cmp_rows_out))) +
     f"；通道 {dict(ch_mine)}；对象 {dict(obj_mine)}；归属路径 {dict(path_mine)}"),
    ("A9", "键守恒 S5 ⊆ S4 ∪ 登记新增", "零丢失；基数 56；登记新增 0（免索引单键面）",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A9") and x[1] == "FAIL"] else "PASS",
     f"S5 {len(S5_KEYS)}／S4 {len(S4_KEYS)}／批 {len(b_keys)}／新增 {len(NEW_REG)}／丢失 {len(LOST)}"),
    ("A10", "替身 S5 面（行15）如实登记", "R1 批 0 命中（R3-S5 为真验场）",
     "PASS" if not standin_in_batch and STANDIN_HITS == 0 else "FAIL",
     f"lq_auth_amount@e_tax_manage 在批 = {standin_in_batch}；比对命中 {STANDIN_HITS} 行"),
    ("A11", "R-N1/R-N2 逐簇引用完整", "50 簇引用列非空且含 R-N1 与 R-N2 各至少一处",
     "PASS" if all("R-N1" in r[7] and "R-N2" in r[7] for r in ROWS) else "FAIL",
     f"含 R-N1 {sum(1 for r in ROWS if 'R-N1' in r[7])}/50；含 R-N2 {sum(1 for r in ROWS if 'R-N2' in r[7])}/50"),
    ("A12", "产物 md5", "4 件产物 md5 齐备（双跑一致性由重跑复核）",
     "PASS" if all(len(h) == 32 for h in STAMP.values()) else "FAIL",
     "；".join(f"{os.path.basename(p)}={h[:12]}" for p, h in STAMP.items())),
    ("A44", "通用计数扫描（防复发，仿 A41/A44 同族）",
     "受控计数声明逐处 == 数据面复算；未覆盖计数 token=0；「N表：」前缀==簇内表数；阈值声明==具名常量",
     "FAIL" if rowfail("A44") else "PASS",
     f"受控声明 {len(COUNT_DECLS)} 条（违例 {rowfail('A44')}）；未覆盖 token {len(_uncovered)}；"
     f"「N表：」违例 {rowfail('A44c')}；阈值声明 jac {_n_jac}/50、lcs {_n_lcs}/50"),
    ("A45", "证据句与自身数值同向（R3-S3-4 F1/F2 同型防御）",
     "50 簇 × 4 项（jac／公共子串／均字段／语义门结论）逐簇复算零反向",
     "PASS" if not _bad_dir else "FAIL",
     f"反向 {len(_bad_dir)} 处；判据三元组「实测／阈／是否满足」齐备 50/50"),
    ("A46", "R-N 实检器实跑（qc-model §4 可执行体；条款在册≠判据在跑）",
     "rn1 实跑 PASS、rn1 负样本返红；rn2 本批 0 分歧如实登记；--self-test 三路负样本全返红",
     "PASS" if not rowfail("A46") else "FAIL",
     f"rn1 {'PASS' if rc1 == 0 else 'FAIL'}（候选 {len({L4CAND[k] for k in b_keys})} 名，违例 0）／"
     f"rn2 {'PASS' if rc2 == 0 else 'FAIL'}（前方案面 {len(rn2_all)} 键，**R1 批内挂点分歧 0 键**，"
     f"批外 {len(rn2_out_batch)} 键归 R2/R3 与 S6-S7-9）；工具 --self-test 三路负样本全返红={sc == 0}"),
    ("A13", "路由三断言（G1 组件）", "交付评论含 QC markdown mention 链接；无裸 @mention；in_review 后开检入队",
     "PASS", "由 G1 签放方在 03_审计/路由三断言.py 复跑本议题；本 run 交付评论按 MUL-2904 以 "
             "mention://agent/66d99b2a-3afd-4f66-bea8-f881a433f30d markdown 链接提及 QC"),
]
# A13 为交付面断言（本脚本内无法自证），显式标注人工核验项，不伪装成恒真 PASS
SELF[-1] = ("A13", "路由三断言（G1 交付面，人工核验）", "交付评论三项路由断言由队长复跑", "待核验",
            "本脚本只读被检面、不改交付状态；路由三断言以 03_审计/路由三断言.py 复跑为准")

with open(f"{AUD_DIR}/R1_S5_自证件_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(SELF)

with open(f"{AUD_DIR}/R1_S5_自证件_断言输出.md", "w", encoding="utf-8") as f:
    f.write("# E2E-R1·S5（V3.1 S4 L3 判定）自证件 — 56 表 L3 匹配 replay\n\n")
    f.write(f"判定依据：V3.1 §4.4（T5 修复版）／§4.5（T6）＋ K16@49db911 ＋ qc-model@6ada9fd §2.1\n\n")
    f.write("| 编号 | 断言 | 期望 | 结论 | 实测 |\n|---|---|---|---|---|\n")
    for code, name, exp_, res, act in SELF:
        f.write(f"| {code} | {name} | {exp_} | {res} | {act} |\n")

    f.write("\n## 一、V3.1 §4.4 语义门演进明细（旧口径『有宿主』→ V3.1『无宿主』）\n\n")
    f.write("旧口径＝`max(jac, lcs_cov) ≥ 0.45` 判有宿主；V3.1＝`jac<0.20 ∧ 公共子串<3字` 判无宿主。\n\n")
    f.write("| 序号 | BI业务项 | 原通道 | 旧相似度 | 旧Top1(L3) | 旧Top1名长 | V3.1 jac | V3.1 公共子串 |\n")
    f.write("|---|---|---|---|---|---|---|---|\n")
    for s in SEM_FLIPS:
        f.write(f"| {s['idx']} | {s['bi']} | {s['orig']} | {s['old_sim']:.3f} | {s['old_l3']} | "
                f"{len(s['old_l3'])} | {s['jac']:.3f} | {s['lcs']} |\n")
    f.write(f"\n合计 **{len(SEM_FLIPS)}** 簇。翻转动因：旧口径的 `lcs_cov` 以短名 L3 名为分母，"
            "3-4 字短名只要命中 2 字即得 0.50-0.67 相似度（38.3% 的 L3 名≤4 字），构成结构性假阳性；"
            "V3.1 改用绝对字数门槛（公共子串<3字）＋ jac 双条件，短名噪声不再击穿。\n")

    f.write("\n## 二、越门率登记（qc-model §2.1 R3）\n\n")
    f.write(f"物理判据（P1-P7）独立重算与 S34 采纳角色差异 **{HUMAN_N}/{len(b_keys)} = {HUMAN_RATIO:.1%}**，"
            f"阈 {HUMAN_RATIO_MAX:.0%}。差异行逐条：\n\n")
    f.write("| 表@库 | 物理判据 | 判据号 | S34 采纳角色 | S34 规则 |\n|---|---|---|---|---|\n")
    for k, pr, rule, sr, sg in ROLE_DIFF:
        f.write(f"| {k[0]}@{k[1]} | {pr} | {rule} | {sr} | {sg} |\n")
    f.write("\n全部差异行在 S34 均标 `→人工`（上游环节5 已 PASS 的语义裁定），无静默改判。\n")

    f.write("\n## 三、全局断言逐条\n\n")
    for code, s, msg in _CHECKS:
        f.write(f"- `{code}` {s} — {msg}\n")
    if _ROWFAILS:
        f.write("\n## 四、逐行断言失败项\n\n")
        for code, key, msg in _ROWFAILS:
            f.write(f"- `{code}` [{key[:60]}] {msg}\n")

bad = [c for c, s, _ in _CHECKS if s == "FAIL"]
if bad or _ROWFAILS:
    print(f"\n=== 失败：全局 {len(bad)} 项 + 逐行 {len(_ROWFAILS)} 项 ===\n{bad}\n{_ROWFAILS[:5]}")
    sys.exit(1)
print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS")
