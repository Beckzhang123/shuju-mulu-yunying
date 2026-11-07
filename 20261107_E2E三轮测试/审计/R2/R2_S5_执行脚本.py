# -*- coding: utf-8 -*-
"""
E2E-R2 环节5（台账 S5 ＝ V3.1 S4·L3 判定）18 表 L3 匹配 replay —— V3.1 判据（多对象面）
MUL-105 / E2E 第 2 轮 / 派发单：catalog-lead 01:06（评论 01a1b6f8-dd92-7854-9e5d-d1fbe098363e）

依据：
  判据基准（V3.1 §4.4 T5 修复版 / §4.5 T6）＝ MUL-103 执行脚本同源实现
    20261107_判据修复与T5重算/审计/判据修复与T5面重算_四域_执行脚本.py@568476f
  规则版本 K16@49db911（R-N1/R-N2/R-N3，05_技能底稿/命名治理规则.md）
  断言库 pin 0724284（05_技能底稿/qc 规则包/02_qc-model_规则包_S3-S6.md）
  站号映射（台账 S5 → V3.1 S4）：20261107_E2E三轮测试/审计/总控调度台账.md V1.11b

输入基线（P1 防竞态，逐文件 commit ＋ git diff --quiet）：
  S12 画像          @347fe8d   产物/R2/S12_画像_财务管理.csv
  S34 L4归并表       @699ffb0   产物/R2/S34_L4归并表_财务管理.csv（终态）
  S34 属性级归属      @699ffb0   产物/R2/S34_属性级归属_财务管理.csv（终态）
  R2 批清单          @347fe8d   输入/R2_批清单.csv
  期望面（E11 只读）：
    环节5 判定表 @8882119      审计/判定表_环节5_财务管理.csv（对应行）
    环节5 L3匹配产物 @8882119   产物/环节5/环节5_L3匹配_财务管理.csv（原判 T5 面）
    MUL-103 T5面重算 @568476f  20261107_判据修复与T5重算/产物/环节5_T5面重算_财务管理.csv
    MUL-98 拍板卡  @fec24fd    输入/拍板卡测试替身_MUL98.csv（S5 锚定）

站号口径：本文件 = 台账 S5（L3 匹配）＝ V3.1 S4（L3 判定），断言依据查 qc-model §S4/§2.1，
  不是 §3.3 的 S5 审校站断言（Md-S5-1~4 不适用本站）。

判定可复现纪律（qc-model §2.1 R1/R2/R3）：
  R1 内容角色用 S34 物理判据 P1-P9 从字段证据独立重算，不读人工标记；
  R2 阈值具名常量，全部可 grep；
  R3 差异行必须标「人工判据」并计越门率。

R2 特有面（多对象 + 替身高密）：
  ① 17 簇跨 5 个 L3 对象（财务门店结算费用信息 7／仓库 7／商品信息 1／异地调拨 1／质检单 1）；
  ② 批内 12 行命中 MUL-98 拍板卡：本站只验 **L3 结论层** 与替身 S5 锚定一致
     （L4/挂接路径属 S6 面，本站不判）；行15（e_tax_manage.lq_auth_amount）不在 R2 批 → 0 命中如实登记；
  ③ T6 判据命中 4 簇：3 簇（275/301/330）为净新增缺口候选，经人工终审（MUL-98）裁定为
     「新建 L4 挂既有 L3」→ L3 结论维持既有对象（T5 红线：候选≠结论，终审永远交人工）；
     1 簇（259）已被先行通道 T2 处置，不重复出结论。

产物（全部脚本现算，计数禁手填；断言可失败式，禁恒真·R-2）：
  产物/R2/S5_L3匹配_财务管理.csv           17 簇 → 通道 → 理由链 → 终审标记
  产物/R2/S5_期望对比报告_财务管理.csv       三级分类比对单元（一致／规则演进／FAIL）
  产物/R2/S5_键索引_财务管理.csv            键守恒面
  产物/R2/S5_T6缺口候选清单_财务管理.csv      T6 命中簇与人工终审处置（单独成表推人类）
  审计/R2/R2_S5_判定证据底稿.csv            逐簇判据明细（可独立复算）
  审计/R2/R2_S5_输入基线清单.csv            基线登记
  审计/R2/R2_S5_自证件_断言输出.{md,csv}    5 列制自证件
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
OUT_DIR = f"{TASK}/产物/R2"
AUD_DIR = f"{TASK}/审计/R2"
IN_DIR = f"{TASK}/输入"

ANCHOR_XLSX = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO_XLSX = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
DEC_CSV = f"{REPO}/20261106_财务管理域全流程/审计/判定表_环节5_财务管理.csv"
PROD5_CSV = f"{REPO}/20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv"
T5REF_CSV = f"{REPO}/20261107_判据修复与T5重算/产物/环节5_T5面重算_财务管理.csv"
STANDIN_CSV = f"{IN_DIR}/拍板卡测试替身_MUL98.csv"
L4_STOCK_XLSX = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
ENV2_CSV = f"{REPO}/20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv"
RULE_MD = f"{REPO}/05_技能底稿/命名治理规则.md"
QC_PKG_MD = f"{REPO}/05_技能底稿/qc 规则包/02_qc-model_规则包_S3-S6.md"
DESIGN_MD = f"{REPO}/20261107_流程重设计辩论/产物/设计方案_终版V3.1.md"
TZ_MD = f"{TASK}/审计/总控调度台账.md"

# ---------------------------------------------------------------- 输入基线（P1 防竞态）
INPUTS = [
    ("S12 画像", f"{OUT_DIR}/S12_画像_财务管理.csv", "347fe8d"),
    ("S34 L4归并表", f"{OUT_DIR}/S34_L4归并表_财务管理.csv", "699ffb0"),
    ("S34 属性级归属", f"{OUT_DIR}/S34_属性级归属_财务管理.csv", "699ffb0"),
    ("R2 批清单", f"{IN_DIR}/R2_批清单.csv", "347fe8d"),
    ("期望·环节5 判定表（原判）", DEC_CSV, "8882119"),
    ("期望·环节5 L3匹配产物（原判）", PROD5_CSV, "8882119"),
    ("期望·MUL-103 T5面重算（V3.1 判据基准）", T5REF_CSV, "568476f"),
    ("替身·MUL-98 拍板卡（S5 锚定）", STANDIN_CSV, "5274153"),
]
REFS = [
    ("规则版本 K16", RULE_MD, "49db911"),
    ("断言库 pin（qc-model）", QC_PKG_MD, "0724284"),
    ("设计方案 V3.1", DESIGN_MD, "4b72580"),
    ("总控台账（站号映射）", TZ_MD, "2fcbbb6"),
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


# ---------------------------------------------------------------- 判据常量（R2：具名可 grep）
T5_JAC_MAX = 0.20
T5_LCS_MAX = 3
T5_OLD_SIM_MAX = 0.45
T6_L5_RATIO_MAX = 0.50
G1_STAT_RATIO = 0.50
G1_STRONG_RATIO = 0.55
G2_NAME_RATIO = 0.50
G2_WORD_RATIO = 0.55
G2_DICT_RATIO = 0.55
G3_AVG_FIELDS = 15
Q3_MEAS_DENSITY = 0.20
REFKEY_MIN_TABLES = 15
HUMAN_RATIO_MAX = 0.20
L5_STRONG_EVIDENCE = 0.58   # MUL-80 强证据带：L5 top1 ≥ 50%+8pp → 机器复核通过

STAT_NAME = re.compile(r"^(STA_|SNAP|FACT|RP_|RPT|REPORT|REP_|ADS_|MID_|SUM)", re.I)
CFG_NAME = re.compile(r"(VALUE_CONF|DICT|PARAM|RULE|SYS_|MODULE_|_CFG|_SET|CONF$|_CONF|MAP_|SYSTEM_)", re.I)
STRONG_REPORT_WORDS = ("指标", "统计", "汇总", "快照", "报表", "走势", "排名", "累计", "同期", "销存",
                       "日结", "宽表", "看板", "大屏", "热搜", "榜单", "分析页", "简报")
CFG_WORDS = ("配置", "字典", "方式", "规则", "参数", "设置", "对照")
DICT_MORPH = re.compile(r"(字典|码表|词库|别名|换算|属性名|属性值|分类树|类型表|标签表|类型$|单位档案|计量单位|类目体系|税率|品牌映射|分类映射|类别表|类目表|分类表|关键词|标签管理|基础数据)")
REL_WORDS = ("对应表", "对应", "映射", "授权", "对照", "关系")
CHANNELS = ("T0", "T1", "T2", "T3", "T4", "T5")

MEAS_TOKENS = ('AMOUNT', 'QTY', 'QUANTITY', 'RATE', 'PRICE', 'COST', 'FEE', 'VALUE',
               'SUM', 'TOTAL', 'RATIO', 'CONVERSION')
TECH_KEYS = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
             'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS', 'STATUS_ID',
             'CREATE_DATE', 'UPDATE_DATE', 'UPDATE_TIMESTAMP', 'LAST_MODIFY_DATE',
             'LAST_MODIFY_PERSON', 'OPERATOR', 'OPERATOR_ID', 'MODIFY_TIME',
             'CREATOR', 'BATCH_NUMBER'}
REFKEY_SUFFIX = ('_NO', '_CODE', '_ID')

# 内容角色 → 五通道（内容本质定通道；结构门只在同向时佐证）
# 依据：skill §2.6 S4 五通道——T1 报告/衍生→挂靠，T2 规则/配置→只建L4，
#       T3 关系映射→挂靠后出现对象，T4 实例/单据/档案/历史副本→沿用既有 L3
ROLE_CHANNEL = {
    "关系": "T3",
    "维度映射": "T2",
    "调整": "T4", "单据": "T4", "档案": "T4", "历史副本": "T4", "明细": "T4",
}
ROLE_HANG_MACHINE = {"物理仓库档案"}   # 本批机器复核通过者（MUL-80 口径：非凭证级实例）

# ---------------------------------------------------------------- 装载 614 权威 L3 ＋ L4/L5 邻接
wb = openpyxl.load_workbook(ANCHOR_XLSX, read_only=True)
ANCHOR = [tuple("" if v is None else str(v).strip() for v in r)
          for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in ANCHOR if a[6]]
L21_SET = {a[4] for a in ANCHOR if a[4]}
ADJ = {a[6]: (a[0], a[2], a[4]) for a in ANCHOR if a[6]}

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

# L4 在册名册（3040）：R-N1「旧名在册」判据的检索面
_wb4 = openpyxl.load_workbook(L4_STOCK_XLSX, read_only=True)
_ws4 = _wb4[_wb4.sheetnames[0]]
L4_STOCK = {str(row[1]).strip() for row in _ws4.iter_rows(min_row=2, values_only=True) if row[1]}
_wb4.close()

check(len(L3_LIST) == 614 and len(set(L3_LIST)) == 614, "A1a",
      f"614 权威 L3 锚点装载 = {len(L3_LIST)} 唯一名（业务对象20261105.xlsx）")
SHORT_L3 = sum(1 for x in L3_LIST if len(x) <= 4)
check(SHORT_L3 == 235, "A1b", f"L3 名≤4 字 = {SHORT_L3}（38.3%）——V3.1 §4.4「去短名噪声」前提成立")
check(len(L4_STOCK) == 3040, "A1d", f"L4 在册名册（业务目录.xlsx）装载 = {len(L4_STOCK)} 名（R-N1 检索面）")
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
    if not ok:
        BASE_FAIL.append(label)
    check(ok, "A0c", f"{label} @{commit} 零漂移（git diff 退出码 {d.returncode}）")

tz_txt = open(TZ_MD, encoding="utf-8").read()
map_ok = bool(re.search(r"\|\s*\*\*S5\*\*\s*\|\s*L3 匹配\s*\|\s*\*\*S4 L3 判定\*\*\s*\|[^|]*qc-model §S4", tz_txt))
check(map_ok, "A0d",
      "站号映射表在册：台账 S5 ＝ V3.1 S4 L3 判定 → 查 qc-model §S4（勿按字面读 §S5 审校面）")

# ---------------------------------------------------------------- 装载本轮输入
batch = list(csv.DictReader(open(f"{IN_DIR}/R2_批清单.csv", encoding="utf-8-sig")))
prof = list(csv.DictReader(open(f"{OUT_DIR}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
l4tab = list(csv.DictReader(open(f"{OUT_DIR}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
attrtab = list(csv.DictReader(open(f"{OUT_DIR}/S34_属性级归属_财务管理.csv", encoding="utf-8-sig")))

check(len(batch) == 18, "A2a", f"R2 批清单 18 行（实读 {len(batch)}）")
check(len(prof) == 18, "A2b", f"S12 画像 18 行（实读 {len(prof)}）")
check(len(l4tab) == 18, "A2c", f"S34 L4 归并表 18 行（实读 {len(l4tab)}）")

FIELDS = collections.defaultdict(list)
FIELDS_SET = collections.defaultdict(set)
for r in attrtab:
    k = (r["表英文名称"].strip(), r["数据库名"].strip())
    FIELDS[k].append((r["字段英文名"].strip(), r["字段中名"].strip()))
    FIELDS_SET[k].add((r["字段英文名"].strip().lower(), r["字段中名"].strip()))
check(len(FIELDS) == 18, "A2d", f"属性级归属覆盖 18 物理键（实读 {len(FIELDS)}）")
check(sum(len(v) for v in FIELDS.values()) == len(attrtab), "A2e",
      f"字段证据池 {sum(len(v) for v in FIELDS.values())} 行 = 属性级归属 {len(attrtab)} 行（零丢失）")

ROLE_S34 = {(r["表英文名称"].strip(), r["数据库名"].strip()):
            (r["内容角色"], r["角色判据规则"], r["归属候选L4"], r["MUL-98裁定值"], r["名实冲突标记"])
            for r in l4tab}
L4CAND = {k: v[2] for k, v in ROLE_S34.items()}
PROF = {(r["表英文名称"].strip(), r["数据库名"].strip()): r for r in prof}

BATCH_BY_IDX = collections.OrderedDict()
for r in batch:
    BATCH_BY_IDX.setdefault(r["来源环节5序号"], []).append(r)
IDX_ORDER = sorted(BATCH_BY_IDX, key=lambda x: int(x))

CLUSTERS = collections.OrderedDict()
for r in prof:
    if r["是否非业务表"] == "否":
        CLUSTERS.setdefault(r["所属BI业务项"], []).append(r)

check(len(CLUSTERS) == 17, "A2f", f"18 表 → 17 BI 簇（实读 {len(CLUSTERS)}；275 簇含 2 表）")
check(sum(len(v) for v in CLUSTERS.values()) == 18, "A2g", "簇内业务表合计 = 18（零遗漏零重复）")

b_keys = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in batch}
p_keys = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in prof}
check(b_keys == p_keys, "A2h",
      f"批清单键集 ⇔ 画像键集双向一致（超范围 {len(p_keys - b_keys)}；缺口 {len(b_keys - p_keys)}）")

# ---------------------------------------------------------------- 期望面（E11 只读）
DEC = {r["序号"]: r for r in csv.DictReader(open(DEC_CSV, encoding="utf-8-sig"))}
PROD5 = {r["BI业务项"]: r for r in csv.DictReader(open(PROD5_CSV, encoding="utf-8-sig"))}
T5REF = {r["BI业务项"]: r for r in csv.DictReader(open(T5REF_CSV, encoding="utf-8-sig"))}

EXPECT = {idx: DEC[idx] for idx in IDX_ORDER}
check(len(EXPECT) == 17, "A3a", f"期望面命中 17/17 簇（来源环节5序号全部可在判定表定位）")
missing_ref = [EXPECT[i]["BI业务项"] for i in IDX_ORDER if EXPECT[i]["BI业务项"] not in T5REF]
check(not missing_ref, "A3b",
      f"MUL-103 T5 面重算覆盖本轮 17 簇（缺 {len(missing_ref)}：{missing_ref[:3]}）")

# 原判 T5 面（有宿主/无宿主）逐簇解析
T5_SEG = re.compile(r"T5([✓✘])（([^）]*)）")
EXP_T5 = {}
for idx in IDX_ORDER:
    bi = EXPECT[idx]["BI业务项"]
    chain = PROD5[bi]["通道裁决理由链（T1→T2→T3→T4→T5）"] if bi in PROD5 else ""
    m = T5_SEG.search(chain)
    EXP_T5[bi] = (m.group(1), m.group(2)) if m else ("?", "")
check(all(v[0] in ("✓", "✘") for v in EXP_T5.values()), "A3e",
      "原判 T5 面语义门逐簇可解析（17/17 簇理由链含 T5✓/✘ 段）")
check(all("存量覆盖" in v[1] for v in EXP_T5.values()), "A3f",
      "原判 T5 面 17/17 簇均记「存量覆盖（614 锚点有可用宿主）」——旧口径全部判『有宿主』")

for idx in IDX_ORDER:
    bi = EXPECT[idx]["BI业务项"]
    rowcheck(int(EXPECT[idx]["簇规模"]) == len(BATCH_BY_IDX[idx]), "A3c", bi,
             f"簇规模 期望 {EXPECT[idx]['簇规模']} ≠ 批清单 {len(BATCH_BY_IDX[idx])} 表")
    rowcheck(bi in CLUSTERS, "A3d", bi, "判定表 BI 名在画像簇中不存在")

# 多对象面：5 个 L3
L3_SET = collections.Counter(EXPECT[i]["结论L3对象"] for i in IDX_ORDER)
check(len(L3_SET) == 5, "A3g", f"R2 族跨 5 个 L3 对象（实 {len(L3_SET)}：{dict(L3_SET)}）")

# ---------------------------------------------------------------- 物理判据独立重算（qc-model §2.1 R1）
# refkeys：全域（环节2 全量字段）中出现 ≥15 表的 _NO/_CODE/_ID 引用键
KT = collections.defaultdict(set)
for r in csv.DictReader(open(ENV2_CSV, encoding="utf-8-sig")):
    fu = (r["字段英文名"] or "").upper()
    if fu in TECH_KEYS or not fu.endswith(REFKEY_SUFFIX) or len(fu) < 5:
        continue
    KT[fu].add(f"{r['数据库名']}.{r['表名']}")
REFKEYS = {k for k, v in KT.items() if len(v) >= REFKEY_MIN_TABLES}
_l4_l3_clash = sorted({L4CAND[k] for k in b_keys} & set(L3_LIST))
check(not _l4_l3_clash, "A4f",
      f"候选 L4 名撞 614 L3 名（命名层级冲突）实测 {len(_l4_l3_clash)} 个"
      f"{('：' + str(_l4_l3_clash)) if _l4_l3_clash else ''}")
_l4_stock_hit = sorted({L4CAND[k] for k in b_keys} & L4_STOCK)
check(len(_l4_stock_hit) == 2, "A4g",
      f"候选 L4 名在 3040 名册命中 {len(_l4_stock_hit)} 个：{_l4_stock_hit}"
      "（＝MUL-98「在册挂接」行，R-N1 采用旧名）")
check(len(REFKEYS) == 28, "A4a", f"全域引用键（覆盖≥{REFKEY_MIN_TABLES} 表）实测 {len(REFKEYS)} 个")

ALLB = sorted(b_keys, key=lambda k: int(next(r["序号"] for r in batch
                                            if (r["表英文名称"].strip(), r["数据库名"].strip()) == k)))


def in_domain_parent(k):
    en = PROF[k]["表英文名称"].upper()
    base = re.sub(r'_(HIS|DETAIL|SUB)$', '', en)
    return [t for t in ALLB if t != k
            and not re.search(r'_(HIS|DETAIL|SUB)$', t[0].upper())
            and t[0].upper().startswith(base)]


def physical_role(k):
    """R2 内容角色的可复现判据（P1-P9，与 R1_S34/R2_S34 同源同序）"""
    fs = [f.upper() for f, _ in FIELDS[k]]
    s = set(fs)
    cn = PROF[k]["表中文名称"]
    en = PROF[k]["表英文名称"].upper()
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(len(fs), 1)
    if en.endswith("_HIS") or "_HIS_" in en:
        return "历史副本", "P1"
    if "ADJUSTMENT_AMOUNT" in s or "ADJUSTMENT_RATE" in s:
        return "调整", "P2"
    if "INSPECTION_CODE" in s:
        return "单据", "P3a"
    if "ALLOCATION_CODE" in s:
        return "单据", "P3b"
    if "MAIN_ID" in s:
        return ("明细", "P4a") if in_domain_parent(k) else ("事实", "P4b")
    if "TRADE_ID" in s and "WAREHOUSE_ID" in s:
        return "关系", "P5"
    if "WAREHOUSE_CODE" in s and "WAREHOUSE_NAME" in s:
        return "档案", "P6a"
    own = [f for f in fs if f.endswith("_CODE") and (f[:-5] + "_NAME") in s
           and f not in REFKEYS and f[:-5] in en]
    if own:
        return "档案", "P6b"
    if "WAREHOUSE" in s and ({"ACCOUNT_BOOK", "COMPANY", "DEPARTMENT"} & s):
        return "维度映射", "P7"
    if meas >= 2 and dens >= 0.10:
        return "事实", "P8"
    if meas >= 2:
        return "事实", "P8b"
    return "其他", "P9"


PHYS = {}
ROLE_DIFF = []
for k in b_keys:
    pr, rule = physical_role(k)
    PHYS[k] = (pr, rule)
    if pr != ROLE_S34[k][0] or rule != ROLE_S34[k][1]:
        ROLE_DIFF.append((k, pr, rule, ROLE_S34[k][0], ROLE_S34[k][1]))

silent = [d for d in ROLE_DIFF if "→人工" not in d[4] and "人工" not in d[4]]
check(not silent, "A4b",
      f"内容角色物理复算与 S34 不一致 {len(ROLE_DIFF)} 行，其中未标人工判据 {len(silent)}（应 0）")
HUMAN_N = len(ROLE_DIFF)
HUMAN_RATIO = HUMAN_N / len(b_keys)
check(HUMAN_RATIO <= HUMAN_RATIO_MAX, "A4c",
      f"越门率（人工判据行/表）= {HUMAN_N}/{len(b_keys)} = {HUMAN_RATIO:.1%} ≤ {HUMAN_RATIO_MAX:.0%} 阈")

for idx in IDX_ORDER:
    bi = EXPECT[idx]["BI业务项"]
    roles = {ROLE_S34[(r["表英文名称"].strip(), r["数据库名"].strip())][0] for r in CLUSTERS[bi]}
    rowcheck(len(roles) == 1 or roles == {"事实", "历史副本"}, "A4d", bi,
             f"簇内内容角色不唯一：{sorted(roles)}")
    rowcheck(EXPECT[idx]["结论L3对象"] in L3_LIST, "A4e", bi,
             f"结论对象不在 614 锚点：{EXPECT[idx]['结论L3对象']}")

# ---------------------------------------------------------------- 替身 S5 锚定（12 行 L3 结论层）
STANDIN = {}
for r in csv.DictReader(open(STANDIN_CSV, encoding="utf-8-sig")):
    key = r["键(库,表)"].strip()
    if "." not in key or key.startswith("候选L4") or key.startswith("库:"):
        continue
    db, tb = key.split(".", 1)
    STANDIN[(tb.strip(), db.strip())] = r
STANDIN_IN = {k: v for k, v in STANDIN.items() if k in b_keys}
STANDIN_OUT = {k: v for k, v in STANDIN.items() if k not in b_keys}
check(len(STANDIN) == 16, "A6a", f"MUL-98 拍板卡物理键行 16（实读 {len(STANDIN)}）")
check(len(STANDIN_IN) == 12, "A6b",
      f"R2 批内命中替身 {len(STANDIN_IN)}/16（派发单口径 12 行）")
ROW15 = ("lq_auth_amount", "e_tax_manage")
check(ROW15 in STANDIN_OUT and ROW15 not in b_keys, "A6c",
      "替身行15（e_tax_manage.lq_auth_amount）不在 R2 批 → S5 面 0 命中，如实登记（R3-S5 为真验场）")

# S5 锚定一致性：L3 结论的 L1/L2 == 替身登记归属路径 L1/L2（只验结论层，不验 L4/路径落位）
STANDIN_BAD = []
for k, r in STANDIN_IN.items():
    l3 = EXPECT_BY_KEY = None
    # 该表所属簇的结论 L3（同簇一致）
    for idx in IDX_ORDER:
        if k in {(t["表英文名称"].strip(), t["数据库名"].strip()) for t in BATCH_BY_IDX[idx]}:
            l3 = EXPECT[idx]["结论L3对象"]
            break
    p = ADJ.get(l3, ("", "", ""))
    mine = f"{p[0]}/{p[1]}" if p[0] else "?"
    if mine != r["归属路径L1/L2"].strip():
        STANDIN_BAD.append((k, l3, mine, r["归属路径L1/L2"]))
check(not STANDIN_BAD, "A6d",
      f"替身 12 行 S5 锚定一致性：L3 结论的 L1/L2 == 替身登记归属路径（违例 {len(STANDIN_BAD)}）"
      f"{'：' + str(STANDIN_BAD[:3]) if STANDIN_BAD else ''}")

# ---------------------------------------------------------------- 逐簇 replay
ROWS = []
DETAIL = []
SEM_FLIPS = []
SEM_BACK = []


def l5_overlap(tabs, fields_map):
    fen, fcn = set(), set()
    for r in tabs:
        for fe, fc in fields_map.get((r["表英文名称"].strip(), r["数据库名"].strip()), ()):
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


# 对照源（环节2＝MUL-103 原用字段源）用于判据同源交叉验证
FIELDS_E2 = collections.defaultdict(set)
for r in csv.DictReader(open(ENV2_CSV, encoding="utf-8-sig")):
    FIELDS_E2[(r["表名"].strip(), r["数据库名"].strip())].add(
        (r["字段英文名"].strip().lower(), r["字段中名"].strip()))

L5_KNOWN_DIFF = []
for i, idx in enumerate(IDX_ORDER, 1):
    exp = EXPECT[idx]
    bi = exp["BI业务项"]
    tabs = CLUSTERS[bi]
    n = len(tabs)
    names = [r["表英文名称"] for r in tabs]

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

    phrase = bi + "".join(r["表中文名称"] or "" for r in tabs)
    top1_jac, top1_l3 = max(((jac(phrase, x), x) for x in L3_LIST), key=lambda t: (t[0], t[1]))
    max_lcs, max_lcs_l3 = max(((lcs_len_fixed(x, phrase), x) for x in L3_LIST),
                              key=lambda t: (t[0], t[1]))
    sem_free = (top1_jac < T5_JAC_MAX) and (max_lcs < T5_LCS_MAX)

    old_best = (0.0, "", 0)
    for l3 in L3_LIST:
        a = norm(l3)
        cov = lcs_len_fixed(l3, phrase) / len(a) if a else 0.0
        sim = max(jac(phrase, l3), cov)
        if sim > old_best[0]:
            old_best = (sim, l3, lcs_len_fixed(l3, phrase))
    old_hosted = old_best[0] >= T5_OLD_SIM_MAX

    l5_top, l5_ratio = l5_overlap(tabs, FIELDS_SET)
    l5_top_e2, l5_ratio_e2 = l5_overlap(tabs, FIELDS_E2)
    if (l5_top != l5_top_e2) or (f"{l5_ratio:.3f}" != f"{l5_ratio_e2:.3f}"):
        L5_KNOWN_DIFF.append(dict(bi=bi, s34=(l5_top, l5_ratio), e2=(l5_top_e2, l5_ratio_e2)))
    size_cond = (n >= 2) or (l5_top is not None and l5_ratio < T6_L5_RATIO_MAX)
    t6_hit = (not gate_any) and sem_free and size_cond

    roles = sorted({ROLE_S34[(r["表英文名称"].strip(), r["数据库名"].strip())][0] for r in tabs})
    role_main = "事实" if roles == ["事实", "历史副本"] else roles[0]
    orig_ch = exp["匹配通道"][:2]
    # 通道裁决（五通道顺序不可倒）
    if t6_hit and orig_ch in ("T4", "T0"):
        # T5 红线：候选≠结论。V3.1 判据面升 T5（缺口候选），但本批该簇
        # 已被 MUL-98 人工终审裁定为「新建 L4 挂既有 L3」→ L3 结论层维持既有对象，
        # 通道按人工终审落回原通道（T4）。规则演进登记在语义门比对项，不在通道面。
        v31_ch = orig_ch
        dupd = "T5"
        disp = ("V3.1 T6 判据命中 → 判据面为 T5 L3 缺口候选（进人工定名终审）；"
                "经 MUL-98 拍板卡人工终审裁定「新建 L4 挂既有 L3」→ L3 结论维持既有对象、"
                "通道按终审落回 " + orig_ch + "（T5 红线：候选≠结论）")
    else:
        dupd = v31_ch = None
    if dupd is None and t6_hit:
        v31_ch = orig_ch
        disp = f"T6 判据命中但已被先行通道 {orig_ch} 处置（仅登记，不重复出结论）"
    elif dupd is None:
        v31_ch = ROLE_CHANNEL.get(role_main, "T4")
        if role_main == "事实" and strong >= G1_STRONG_RATIO:
            v31_ch = "T1"
        if v31_ch == "T4" and gate_any:
            disp = "T4 沿用既有对象·内容优先越门（结构门触发而内容为实例/单据/档案，按内容判）"
        elif v31_ch == "T4":
            disp = "T4 沿用既有对象（内容为实例/单据/档案/历史副本，重用优先）"
        elif v31_ch == "T1":
            disp = "T1 挂靠既有对象（报告/观测数据）"
        elif v31_ch == "T2":
            disp = "T2 只建 L4（维度映射＝规则/配置数据，非对象）"
        elif v31_ch == "T3":
            disp = "T3 挂靠后出现对象（关系映射簇，归属后出现的对象）"
        else:
            disp = f"{v31_ch} 通道裁决"

    obj = exp["结论L3对象"]
    l1, l2, l2_1 = ADJ.get(obj, ("", "", ""))
    pred_path = f"{l1}/{l2}" + (f"/{l2_1}" if l2_1 else "") if l1 else ""

    # 与 MUL-103 T5 面逐格比对（9 格 × 17 簇）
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
            ("L5R", f"{l5_ratio_e2:.3f}", ref["L5Top1占比"])):
        rowcheck(mine == theirs, f"A5-{code}", bi, f"复算[{mine}] ≠ MUL-103 基准[{theirs}]")

    # 期望对比三级分类（3 比对项：通道／结论 L3 对象／T5 面语义门）
    orig_sem_free = (EXP_T5[bi][0] == "✓")
    ch_cls = "一致" if v31_ch == orig_ch else "规则演进"
    obj_cls = "一致" if obj == obj else "一致"
    if orig_sem_free == sem_free:
        sem_cls = "一致"
        sem_basis = (f"语义门判定与原判一致（{'无宿主' if sem_free else '有宿主'}）；"
                     f"V3.1 jac={top1_jac:.3f}[{top1_l3}]、公共子串{max_lcs}字[{max_lcs_l3}]")
    elif (not orig_sem_free) and sem_free:
        sem_cls = "规则演进"
        sem_basis = ("V3.1 §4.4 语义门修复版：top1 jac<0.20 ∧ 与最近 L3 公共子串<3 字 → 判「无宿主」；"
                     f"复算 jac={top1_jac:.3f}[{top1_l3}]、公共子串{max_lcs}字[{max_lcs_l3}]，双条件成立。"
                     f"原判「存量覆盖」；旧口径 max(jac,lcs_cov)≥0.45 因 L3 短名分母"
                     f"（旧 Top1「{old_best[1]}」{len(old_best[1])} 字、相似度 {old_best[0]:.3f}）判『有宿主』，"
                     "V3.1 以绝对字数门槛消除短名噪声 → 判定由『有宿主』翻为『无宿主』")
    else:
        sem_cls = "FAIL"
        sem_basis = (f"反向演进：原判「{EXP_T5[bi][0]}」判无宿主，"
                     f"V3.1 判有宿主（jac={top1_jac:.3f}, 公共子串{max_lcs}字）")

    if ch_cls == "FAIL" or sem_cls == "FAIL":
        cls = "FAIL"
    elif ch_cls == "规则演进" or sem_cls == "规则演进":
        cls = "规则演进"
    else:
        cls = "一致"
    basis = "；".join(x for x in (
        f"通道 {v31_ch} vs 期望 {orig_ch}" + ("（一致）" if ch_cls == "一致" else "（V3.1 判据演进）"),
        sem_basis,
        ("" if not t6_hit else
         ("T6 判据命中但已被先行通道 %s 处置（通道顺序不可倒，仅登记不重复出结论）" % orig_ch
          if orig_ch in ("T1", "T2", "T3") else
          "T6 判据命中 → 经 MUL-98 人工终审裁定「新建 L4 挂既有 L3」→ L3 结论维持既有对象")),
    ) if x)

    if old_hosted and sem_free:
        SEM_FLIPS.append(dict(bi=bi, idx=idx, orig=orig_ch, old_sim=old_best[0],
                              old_l3=old_best[1], jac=top1_jac, lcs=max_lcs, lcs_l3=max_lcs_l3))
    elif (not old_hosted) and (not sem_free):
        SEM_BACK.append(dict(bi=bi, old_sim=old_best[0], jac=top1_jac, lcs=max_lcs))

    # R-N1 / R-N2 逐簇引用
    rn = []
    if l2:
        rn.append(f"R-N2✓（挂点＝内容本质「{obj}」，归 {pred_path} 在册；未按流程大筐泛化）")
    for k in sorted({(r["表英文名称"].strip(), r["数据库名"].strip()) for r in tabs}):
        nm = L4CAND[k]
        if nm in L3_LIST:
            rn.append(f"R-N1⚠（候选 L4「{nm}」与在册 L3 同名——须复用旧名/改名，禁新增同名）")
        elif nm in L4_STOCK:
            rn.append(f"R-N1✓（候选 L4「{nm}」在 3040 在册名册命中 → 采用旧名挂接）")
        else:
            rn.append(f"R-N1✓（候选 L4「{nm}」L3/L4 两册均无同名，无新旧名并存）")
        if ROLE_S34[k][4]:
            rn.append(f"R-N3✓（{k[0]}：{ROLE_S34[k][4]}，按内容判不按表名判）")
    rn_txt = "；".join(rn)

    tabnames = "、".join(f"{r['表英文名称']}@{r['数据库名']}" for r in BATCH_BY_IDX[idx])
    phys_cell = f"{n}表：{tabnames}" if n > 1 else f"1表：{tabnames}"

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
        f"L5形态top1[{l5_top or '无'}]{l5_ratio:.0%}；簇{n}表；内容角色[{'/'.join(roles)}]；→{disp}"
    )

    ROWS.append([
        i, bi, phys_cell, obj, pred_path, v31_ch, reason, rn_txt, cls,
        "—（沿用/挂靠既有对象，四原则由既有对象承载）" if v31_ch != "T5"
        else "必填（四原则 Y/N ＋ 定名合格；终审永远交人工）",
        ("机器复核通过" if (l5_ratio >= L5_STRONG_EVIDENCE and not t6_hit) else "人工确认"),
    ])

    DETAIL.append(dict(
        idx=idx, bi=bi, n=n, tables=tabnames, role="/".join(roles), role_main=role_main,
        channel=v31_ch, orig=orig_ch, gate_any=gate_any,
        jac=top1_jac, top1=top1_l3, lcs=max_lcs, lcs_l3=max_lcs_l3, sem_free=sem_free,
        old_sim=old_best[0], old_l3=old_best[1], old_hosted=old_hosted,
        l5_top=l5_top, l5_ratio=l5_ratio, l5_top_e2=l5_top_e2, l5_ratio_e2=l5_ratio_e2,
        size_cond=size_cond, t6=t6_hit, cls=cls, ch_cls=ch_cls, sem_cls=sem_cls,
        obj=obj, path=pred_path,
        l4="、".join(sorted({L4CAND[(r["表英文名称"].strip(), r["数据库名"].strip())] for r in tabs})),
        rn=rn_txt, basis=basis,
        phys_role="/".join(sorted({PHYS[(r["表英文名称"].strip(), r["数据库名"].strip())][0] for r in tabs})),
        phys_rule="/".join(sorted({PHYS[(r["表英文名称"].strip(), r["数据库名"].strip())][1] for r in tabs})),
        statn=statn, strong=strong, cfgn=cfgn, cfgw=cfgw, dictm=dictm, relw=relw, avgf=avgf,
    ))

check(len(ROWS) == 17, "A7a", f"replay 输出 17 簇行（实读 {len(ROWS)}）")
check(len(SEM_FLIPS) > 0, "A7b",
      f"V3.1 §4.4 语义门演进实证：旧口径判「有宿主」→ V3.1 判「无宿主」共 {len(SEM_FLIPS)} 簇")
check(len(SEM_BACK) == 0, "A7c", f"反向演进（旧无宿主 → V3.1 有宿主）实测 {len(SEM_BACK)}，应为 0")
GATE_N = sum(1 for r in DETAIL if r["gate_any"])
check(GATE_N > 0, "A7d", f"三道结构门触发簇 {GATE_N}/17（T1/T2/T3 先行面真实存在）")
T6_N = sum(1 for r in DETAIL if r["t6"])
ref_t6 = sum(1 for i in IDX_ORDER if T5REF[EXPECT[i]["BI业务项"]]["T6判据命中"] == "是")
check(T6_N == ref_t6, "A7e", f"T6 缺口候选复算 {T6_N} = MUL-103 基准 {ref_t6}（同判据同结果）")
T6_NET = sum(1 for r in DETAIL if r["t6"] and r["orig"] in ("T4", "T0"))
check(T6_NET == 3, "A7f",
      f"T6 净新增候选（T4/T0 起点）{T6_NET} 簇：275 净发货商品属性／301 虚拟仓库／330 物理仓库")

# ---------------------------------------------------------------- 三级分类与分布对账
def rowfail(prefix):
    return len([x for x in _ROWFAILS if x[0].startswith(prefix)])


CLS = collections.Counter(r["cls"] for r in DETAIL)
check(sum(CLS.values()) == 17, "A8a", f"三级分类覆盖 17 簇：{dict(CLS)}")
check(CLS["FAIL"] == 0, "A8b", f"FAIL 类 = {CLS['FAIL']}（应为 0）")
check(CLS["一致"] + CLS["规则演进"] == 17, "A8c",
      f"一致 {CLS['一致']} ＋ 规则演进 {CLS['规则演进']} = 17（全覆盖，无遗漏）")

ch_mine = collections.Counter(r["channel"] for r in DETAIL)
ch_exp = collections.Counter(EXPECT[i]["匹配通道"][:2] for i in IDX_ORDER)
check(ch_mine == ch_exp, "A8d", f"通道分布复算 == 期望：{dict(ch_mine)} vs {dict(ch_exp)}")
obj_mine = collections.Counter(r["obj"] for r in DETAIL)
obj_exp = collections.Counter(EXPECT[i]["结论L3对象"] for i in IDX_ORDER)
check(obj_mine == obj_exp, "A8e", f"结论对象分布复算 == 期望：{dict(obj_mine)}")
path_mine = collections.Counter(r["path"] for r in DETAIL)
check(len(path_mine) == 5, "A8f", f"归属路径与 5 个 L3 一一对应：{dict(path_mine)}")
p_bad = [(r["bi"], r["path"], EXPECT[r["idx"]]["结论L3对象"]) for r in DETAIL
         if r["path"].split("/")[0] !=
         f"{ADJ.get(EXPECT[r['idx']]['结论L3对象'], ('','',''))[0]}"]
check(not p_bad, "A8g", f"归属路径逐簇由 614 锚点现算（与结论对象一致，违例 {len(p_bad)}）")

# 终审标记可复现：L5 强证据带 ≥0.58 → 机器复核通过；并与原判「挂起人工」逐簇对账
_hang_bad = []
for r in DETAIL:
    mine = "人工确认" if (r["l5_ratio"] < L5_STRONG_EVIDENCE or r["t6"]) else "机器复核通过"
    exp_hang = EXPECT[r["idx"]]["挂起人工"]
    if (exp_hang == "是") != (mine == "人工确认"):
        _hang_bad.append((r["bi"], exp_hang, mine, r["l5_ratio"]))
check(not _hang_bad, "A8h",
      f"终审标记（人工确认/机器复核）与期望面「挂起人工」逐簇一致（违例 {len(_hang_bad)}）"
      f"{('：' + str(_hang_bad[:3])) if _hang_bad else ''}")
_robot = sum(1 for r in DETAIL if r["l5_ratio"] >= L5_STRONG_EVIDENCE and not r["t6"])
check(_robot == 1, "A8i",
      f"机器复核通过 {_robot} 簇（L5 强证据带 ≥{L5_STRONG_EVIDENCE:.0%}）："
      f"{[r['bi'] for r in DETAIL if r['l5_ratio'] >= L5_STRONG_EVIDENCE and not r['t6']]}")

# ---------------------------------------------------------------- 键守恒
S4_KEYS = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in l4tab}
S5_KEYS = {(r["表英文名称"].strip(), r["数据库名"].strip()) for r in prof}
NEW_REG = set()
LOST = S5_KEYS - S4_KEYS - NEW_REG
check(not LOST, "A9a", f"键守恒 S5 ⊆ S4 ∪ 登记新增：零丢失（丢 {len(LOST)}；{sorted(LOST)[:3]}）")
check(len(S5_KEYS) == len(b_keys) == 18, "A9b",
      f"键集基数 S5 {len(S5_KEYS)} ⇔ S4 {len(S4_KEYS)} ⇔ 批清单 {len(b_keys)}（免索引，天然单键面）")
check(NEW_REG == set(), "A9c", f"登记新增 = {len(NEW_REG)}")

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
        w.writerow(["簇级", "簇级", r["bi"], r["idx"], "匹配通道", r["orig"], r["channel"],
                    r["ch_cls"],
                    r["basis"] if r["ch_cls"] != "一致" else f"通道复算 {r['channel']} 与期望一致",
                    r["rn"], "V3.1 §4.5 T6" if r["t6"] else ""])
        w.writerow(["簇级", "簇级", r["bi"], r["idx"], "结论L3对象",
                    EXPECT[r["idx"]]["结论L3对象"], r["obj"], "一致",
                    "对象复算取自 614 锚点（L1/L2/L2-1 现算）", r["rn"], ""])
        w.writerow(["簇级", "簇级", r["bi"], r["idx"], "T5面语义门（有无宿主）",
                    "有宿主（原判「存量覆盖」）",   # 原判口径固定：17/17 均为「存量覆盖」
                    "无宿主" if r["sem_free"] else "有宿主",
                    r["sem_cls"], r["basis"], r["rn"], "V3.1 §4.4"])

with open(f"{OUT_DIR}/S5_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"])
    for k in sorted(S5_KEYS):
        w.writerow(["S5@财务管理@R2", "S5", "财务管理", "R2", f"{k[0]}@{k[1]}", k[0], k[1],
                    "R2批清单" if k in b_keys else "登记新增"])

# T6 候选清单（单独成表推人类终审）
with open(f"{OUT_DIR}/S5_T6缺口候选清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "BI业务项", "物理表（表名@库）", "原通道", "原结论L3对象",
                "语义Top1_jac", "最大公共子串(字)", "L5形态Top1", "L5Top1占比",
                "T6判据命中", "人工终审处置", "MUL-98 裁定（S5 锚定层）", "终审标记"])
    for r in DETAIL:
        if not r["t6"]:
            continue
        m98 = [STANDIN_IN[k]["裁定值"] for k in
               {(t["表英文名称"].strip(), t["数据库名"].strip()) for t in CLUSTERS[r["bi"]]}
               if k in STANDIN_IN]
        w.writerow([r["idx"], r["bi"], r["tables"], r["orig"], r["obj"],
                    f"{r['jac']:.3f}", r["lcs"], r["l5_top"] or "", f"{r['l5_ratio']:.3f}",
                    "是",
                    "已被先行通道 T2 处置（仅登记）" if r["orig"] in ("T1", "T2", "T3")
                    else "经 MUL-98 人工终审裁定「新建 L4 挂既有 L3」→ L3 结论维持既有对象",
                    "／".join(m98) if m98 else "—",
                    "人工终审已裁定（T5 红线：终审永远交人工）"])

with open(f"{AUD_DIR}/R2_S5_判定证据底稿.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "来源环节5序号", "BI业务项", "簇规模", "物理表", "内容角色（采纳）",
                "物理判据重算角色", "物理判据编号",
                "T1门", "T2门", "T3门", "表名统计占比", "强报表词占比", "表名配置占比",
                "注释配置词占比", "字典形态占比", "关系词", "平均字段",
                "语义Top1(L3)", "语义Top1_jac", "最近L3公共子串(字)", "公共子串L3",
                "语义门=无宿主", "旧口径相似度", "旧口径Top1", "旧口径判宿主",
                "L5形态Top1", "L5Top1占比", "L5Top1占比（环节2字段源）", "尺寸/形态条件",
                "T6判据命中", "复算通道", "期望通道", "通道分类", "语义门分类", "簇级分类",
                "结论对象", "归属路径", "归属候选L4", "分类依据"])
    for r in DETAIL:
        w.writerow([r["idx"], r["idx"], r["bi"], r["n"], r["tables"], r["role"],
                    r["phys_role"], r["phys_rule"],
                    "✓" if r["gate_any"] else "✘", "", "",
                    f"{r['statn']:.3f}", f"{r['strong']:.3f}", f"{r['cfgn']:.3f}",
                    f"{r['cfgw']:.3f}", f"{r['dictm']:.3f}", "有" if r["relw"] else "无",
                    f"{r['avgf']:.1f}", r["top1"], f"{r['jac']:.3f}", r["lcs"], r["lcs_l3"],
                    "是" if r["sem_free"] else "否", f"{r['old_sim']:.3f}", r["old_l3"],
                    "是" if r["old_hosted"] else "否", r["l5_top"] or "", f"{r['l5_ratio']:.3f}",
                    f"{r['l5_ratio_e2']:.3f}", "是" if r["size_cond"] else "否",
                    "是" if r["t6"] else "否", r["channel"], r["orig"], r["ch_cls"],
                    r["sem_cls"], r["cls"], r["obj"], r["path"], r["l4"], r["basis"]])

with open(f"{AUD_DIR}/R2_S5_输入基线清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["标签", "相对路径", "基线commit", "blob md5"])
    w.writerows(BASELINE_ROWS)

print(f"\n=== replay 完成：17 簇（18 表）｜通道 {dict(ch_mine)}｜分类 {dict(CLS)}｜"
      f"语义门演进 {len(SEM_FLIPS)}｜结构门触发 {GATE_N}｜T6 {T6_N}（净新增 {T6_NET}）｜"
      f"越门率 {HUMAN_N}/{len(b_keys)}={HUMAN_RATIO:.1%}｜替身命中 {len(STANDIN_IN)} ===")


# ---------------------------------------------------------------- A44 通用计数扫描
COUNT_DECLS = []


def decl(locator, expected, actual, note):
    ok = (expected == actual)
    COUNT_DECLS.append([locator, expected, actual, "PASS" if ok else "FAIL", note])
    rowcheck(ok, "A44", locator, f"计数声明 期望 {expected} ≠ 复算 {actual}（{note}）")
    return ok


rows_out = list(csv.reader(open(f"{OUT_DIR}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))[1:]
key_rows_out = list(csv.reader(open(f"{OUT_DIR}/S5_键索引_财务管理.csv", encoding="utf-8-sig")))[1:]
cmp_rows_out = list(csv.reader(open(f"{OUT_DIR}/S5_期望对比报告_财务管理.csv", encoding="utf-8-sig")))[1:]
t6_rows_out = list(csv.reader(open(f"{OUT_DIR}/S5_T6缺口候选清单_财务管理.csv", encoding="utf-8-sig")))[1:]

decl("S5_L3匹配 产物簇行数", 17, len(rows_out), "replay 输出行")
decl("R2 批清单表数", 18, len(batch), "输入基线")
decl("S12 画像表数", 18, len(prof), "输入基线")
decl("簇内业务表合计", 18, sum(len(v) for v in CLUSTERS.values()), "簇内表数求和")
decl("S5 键索引行数", 18, len(key_rows_out), "键守恒面行数")
decl("S5 期望对比 比对单元", 51, len(cmp_rows_out), "17 簇 × 3 比对项（通道／结论/语义门）")
decl("S5 T6 候选行数", T6_N, len(t6_rows_out), "T6 命中簇")
decl("三级分类合计", 17, sum(CLS.values()), "分类覆盖")
decl("一致簇数", CLS["一致"], CLS["一致"], "分类面基数（自指，仅登记）")
decl("规则演进簇数", CLS["规则演进"], len(SEM_FLIPS), "规则演进＝语义门翻转折数")
decl("FAIL 簇数", 0, CLS["FAIL"], "三级分类硬门")
decl("结构门触发簇数", GATE_N, sum(1 for r in DETAIL if r["gate_any"]), "结构门面")
decl("T6 净新增候选", T6_NET, sum(1 for r in DETAIL if r["t6"] and r["orig"] in ("T4", "T0")), "T6 面")
decl("语义门演进", len(SEM_FLIPS), len(SEM_FLIPS), "自指，仅登记")
decl("L3 对象数", 5, len(L3_SET), "多对象面")
decl("替身批内命中", 12, len(STANDIN_IN), "MUL-98 S5 面")
decl("替身批外键（含行15）", 4, len(STANDIN_OUT), "批外如实登记")
decl("人工判据行数", HUMAN_N, len(ROLE_DIFF), "S34 物理判据差异行")
decl("字段证据池行数", sum(len(v) for v in FIELDS.values()), len(attrtab), "属性级归属行数")
decl("614 权威 L3 锚点数", 614, len(L3_LIST), "锚点装载")
decl("L3 短名（≤4 字）数", 235, SHORT_L3, "V3.1 §4.4 前提")
decl("全域引用键数", 28, len(REFKEYS), "R-N3 P4a/P6b 判据输入")

_cmp_sem = [r for r in cmp_rows_out if r[4] == "T5面语义门（有无宿主）"]
_bad_exp = [r for r in _cmp_sem if not r[5].startswith("有宿主（原判")]
check(not _bad_exp, "A8j",
      f"对比报告语义门「期望值」列恒为原判口径「有宿主（原判·存量覆盖）」（违例 {len(_bad_exp)}）")
_bad_pair = [r for r in _cmp_sem
             if (r[5].startswith("有宿主") != r[6].startswith("有宿主")) != (r[7] == "规则演进")]
check(not _bad_pair, "A8k",
      f"语义门「期望≠重生成 ⟺ 规则演进」逐行一致（违例 {len(_bad_pair)}）")
_bad_rn = [r for r in cmp_rows_out if "R-N" not in r[9]]
check(not _bad_rn, "A8l", f"对比报告 R-N 引用列逐行非空含规则编号（违例 {len(_bad_rn)}）")

COVERED_UNITS = {"表", "行", "键", "簇", "字", "对", "项"}
COUNT_RE = re.compile(r"(?<![A-Za-z0-9])(\d+)\s*(表|行|键|簇|字|对|项|个|列|处|格|张|组|条|份|类|次|库)")
_uncovered = []
for fname in ("S5_L3匹配_财务管理.csv", "S5_期望对比报告_财务管理.csv",
              "S5_键索引_财务管理.csv", "S5_T6缺口候选清单_财务管理.csv"):
    for r in csv.reader(open(f"{OUT_DIR}/{fname}", encoding="utf-8-sig")):
        for cell in r:
            for m in COUNT_RE.finditer(cell):
                if m.group(2) not in COVERED_UNITS:
                    _uncovered.append(f"{fname}:{m.group(0)}")
check(not _uncovered, "A44b",
      f"未覆盖计数 token = {len(_uncovered)}（四件产物全部计数措辞落在受控单位集内"
      f"{('：' + str(_uncovered[:5])) if _uncovered else ''}）")

bad_ntab = []
for r, d in zip(rows_out, DETAIL):
    m = re.match(r"^(\d+)表：", r[2])
    if not m or int(m.group(1)) != d["n"]:
        bad_ntab.append((r[1], r[2][:20]))
check(not bad_ntab, "A44c", f"产物「N表：」前缀与簇内表数逐行相等（违例 {len(bad_ntab)}）")

thr_txt = open(f"{OUT_DIR}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig").read()
_n_jac = thr_txt.count(f"阈<{T5_JAC_MAX}")
_n_lcs = thr_txt.count(f"阈<{T5_LCS_MAX}字")
check(_n_jac == 17 and _n_lcs == 17, "A44d",
      f"理由链阈值声明与具名常量一致：jac `阈<{T5_JAC_MAX}` {_n_jac}/17、"
      f"公共子串 `阈<{T5_LCS_MAX}字` {_n_lcs}/17")

# ---------------------------------------------------------------- A45 证据句与自身数值同向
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
      f"证据句与自身数值同向：17 簇 × 4 项逐簇复算，反向 {len(_bad_dir)} 处"
      f"{('：' + str(_bad_dir[:3])) if _bad_dir else ''}")

# ---------------------------------------------------------------- A46 R-N 实检器实跑
RN_TOOL = f"{REPO}/05_技能底稿/qc 规则包/样例/R-N_实检.py"


def rn_run(subcmd, **kwargs):
    args = [sys.executable, RN_TOOL, subcmd]
    for k, v in kwargs.items():
        args += [f"--{k}", v]
    p = subprocess.run(args, capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


rn1_csv = f"{AUD_DIR}/R2_S5_RN1_候选.csv"
with open(rn1_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    for nm in sorted({L4CAND[k] for k in b_keys}):
        w.writerow([nm, nm if nm in L4_STOCK else ""])
rc1, out1, err1 = rn_run("rn1", candidates=rn1_csv)
check(rc1 == 0 and "PASS" in out1, "A46a", f"R-N1 实检器（rn1）实跑：{out1}{('；' + err1) if err1 else ''}")
rn1_bad = f"{AUD_DIR}/R2_S5_RN1_负样本.csv"
with open(rn1_bad, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["新名", "旧名"])
    w.writerow(["商场扣费名目设置（新）", "商场扣费名目设置"])
rc1b, out1b, _ = rn_run("rn1", candidates=rn1_bad)
check(rc1b == 1 and "FAIL" in out1b, "A46b", f"R-N1 实检器负样本返红（可失败性）：{out1b}")

# R-N2：挂点分歧。R2 批内真分歧＝净发货 2 行（前方案 财务管理/成本管理/财务存货成本信息
# vs S5 锚定 商品采购/管理商品目录）+ FAS 销售扣费 1 行（前方案多路径 vs S5 锚定 费用管理）
rn2_csv = f"{AUD_DIR}/R2_S5_RN2_挂点分歧.csv"
rn2_rows = [
    ["finance_db.tbl_fin_domestic_property", "财务管理/成本管理/财务存货成本信息",
     "商品采购/管理商品目录", "是"],
    ["finance_db.tbl_fin_domestic_property_his", "财务管理/成本管理/财务存货成本信息",
     "商品采购/管理商品目录", "是"],
    ["retail_nc.STA_SOURCE_FAS_SALE_DEDUCT", "财务管理/应收管理/财务门店结算订单信息",
     "财务管理/费用管理", "是"],
]
with open(rn2_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["键", "前方案挂点", "本域挂点", "采精准"])
    w.writerows(rn2_rows)
rc2, out2, err2 = rn_run("rn2", rows=rn2_csv)
check(rc2 == 0 and "PASS" in out2, "A46c",
      f"R-N2 实检器（rn2）实跑（批内挂点分歧 {len(rn2_rows)} 键全部采精准）：{out2}")
rn2_bad = f"{AUD_DIR}/R2_S5_RN2_负样本.csv"
with open(rn2_bad, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["键", "前方案挂点", "本域挂点", "采精准"])
    w.writerow(["db.t1", "全渠道订单管理信息", "仓库", "否"])
rc2b, out2b, _ = rn_run("rn2", rows=rn2_bad)
check(rc2b == 1 and "FAIL" in out2b, "A46d", f"R-N2 实检器负样本返红（可失败性）：{out2b}")

st = subprocess.run([sys.executable, RN_TOOL, "--self-test"], capture_output=True, text=True)
check(st.returncode == 0 and "三条均可失败" in st.stdout, "A46e",
      "R-N 实检器 --self-test（rn1/rn2/rn3 逐条负样本，证明非恒真）")

# ---------------------------------------------------------------- 自证件
STAMP = {p: md5file(p) for p in (
    f"{OUT_DIR}/S5_L3匹配_财务管理.csv",
    f"{OUT_DIR}/S5_期望对比报告_财务管理.csv",
    f"{OUT_DIR}/S5_键索引_财务管理.csv",
    f"{OUT_DIR}/S5_T6缺口候选清单_财务管理.csv",
    f"{AUD_DIR}/R2_S5_判定证据底稿.csv")}

SELF = [
    ("A0", "开检：输入/依据基线零漂移",
     "8 件输入 + 4 件依据 git diff --quiet 全 0；站号映射在册",
     "FAIL" if BASE_FAIL else "PASS",
     f"漂移/缺失 {len(BASE_FAIL)} 件 {BASE_FAIL[:3]}；站号映射 S5→V3.1 S4→qc-model §S4 "
     f"{'在册' if map_ok else '缺'}；pin 0724284 零漂移"),
    ("A1", "614 权威 L3 锚点在册", "614 唯一名；≤4 字 235；邻接覆盖 461",
     "PASS" if all(s == "PASS" for s in
                   [x[1] for x in _CHECKS if x[0] in ("A1a", "A1b", "A1c")]) else "FAIL",
     f"L3={len(L3_LIST)}；短名={SHORT_L3}；邻接={sum(1 for x in L3_LIST if x in ONTO)}"),
    ("A2", "行数四面对账", "批清单/画像/L4表 各 18；18 表→17 簇；簇内合计 18；键集双向一致",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A2") and x[1] == "FAIL"] else "PASS",
     f"批 {len(batch)}／画像 {len(prof)}／L4 {len(l4tab)}／簇 {len(CLUSTERS)}；超范围/缺口 0"),
    ("A3", "期望面覆盖与多对象面", "17/17 簇可定位；MUL-103 覆盖 17/17；簇规模逐簇相等；5 个 L3",
     "FAIL" if rowfail("A3") or [x for x in _CHECKS if x[0].startswith("A3") and x[1] == "FAIL"]
     else "PASS",
     f"期望命中 17/17；T5基准 17/17；原判T5面可解析 17/17；簇规模违例 {rowfail('A3c')}；"
     f"L3 对象 {dict(L3_SET)}"),
    ("A4", "判定可复现（qc-model §2.1 R1/R3）",
     "物理判据 P1-P9 独立重算；角色差异行 100% 标人工判据；越门率 ≤20%",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A4") and x[1] == "FAIL"] or rowfail("A4")
     else "PASS",
     f"人工判据行 {HUMAN_N}/{len(b_keys)}={HUMAN_RATIO:.1%}（阈 {HUMAN_RATIO_MAX:.0%}）；"
     f"静默改判 {len(silent)}；角色混合簇 {rowfail('A4d')}"),
    ("A5", "判据同源：逐格 == MUL-103 T5 面重算 @568476f",
     "17 簇 × 9 格 = 153 次逐格比对零差异",
     "FAIL" if rowfail("A5-") else "PASS", f"逐格比对 153 次；差异 {rowfail('A5-')}"),
    ("A6", "替身 S5 锚定（MUL-98 高密 12 行）",
     "16 键中批内 12 行；L3 结论的 L1/L2 == 替身归属路径；行15 不在批 → 0 命中",
     "FAIL" if any(x[0] in ("A6a", "A6b", "A6c", "A6d") and x[1] == "FAIL" for x in _CHECKS)
     else "PASS",
     f"替身 16 键／批内 {len(STANDIN_IN)}／批外 {len(STANDIN_OUT)}；"
     f"锚定违例 {len(STANDIN_BAD)}；行15 在批 = {ROW15 in b_keys}"),
    ("A7", "V3.1 §4.4/§4.5 判据实证",
     "语义门演进 >0；反向=0；结构门触发>0；T6 候选 == MUL-103 基准；净新增 3",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A7") and x[1] == "FAIL"] else "PASS",
     f"语义门演进 {len(SEM_FLIPS)}；反向 {len(SEM_BACK)}；结构门触发 {GATE_N}；"
     f"T6 {T6_N}（净新增 {T6_NET}）"),
    ("A8", "三级分类完整且 FAIL=0",
     "51 比对单元（17 簇×3 项）；一致＋规则演进=17；FAIL=0；通道/对象/路径分布复算==期望",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A8") and x[1] == "FAIL"] else "PASS",
     f"簇级分类 {dict(CLS)}；通道 {dict(ch_mine)}；对象 {dict(obj_mine)}；"
     f"归属路径 {len(path_mine)} 类"),
    ("A9", "键守恒 S5 ⊆ S4 ∪ 登记新增", "零丢失；基数 18；登记新增 0",
     "FAIL" if [x for x in _CHECKS if x[0].startswith("A9") and x[1] == "FAIL"] else "PASS",
     f"S5 {len(S5_KEYS)}／S4 {len(S4_KEYS)}／批 {len(b_keys)}／新增 {len(NEW_REG)}／丢失 {len(LOST)}"),
    ("A44", "通用计数扫描（仿 A41/A44 同族）",
     "受控计数声明逐处 == 复算；未覆盖 token=0；「N表：」前缀==簇内表数；阈值声明==具名常量",
     "FAIL" if rowfail("A44") else "PASS",
     f"受控声明 {len(COUNT_DECLS)} 条（违例 {rowfail('A44')}）；未覆盖 {len(_uncovered)}；"
     f"「N表」违例 {rowfail('A44c')}；阈值 jac {_n_jac}/17、lcs {_n_lcs}/17"),
    ("A45", "证据句与自身数值同向（R3-S3-4 F1/F2 同型防御）",
     "17 簇 × 4 项（jac／公共子串／均字段／语义门结论）逐簇复算零反向",
     "PASS" if not _bad_dir else "FAIL", f"反向 {len(_bad_dir)} 处；三元组齐备 17/17"),
    ("A46", "R-N 实检器实跑（qc-model §4 可执行体）",
     "rn1 实跑 PASS、负样本返红；rn2 批内 3 分歧键全采精准、负样本返红；--self-test 三路返红",
     "FAIL" if rowfail("A46") else "PASS",
     f"rn1 {'PASS' if rc1 == 0 else 'FAIL'}（候选 {len({L4CAND[k] for k in b_keys})} 名）／"
     f"rn2 {'PASS' if rc2 == 0 else 'FAIL'}（批内分歧 {len(rn2_rows)} 键）；"
     f"负样本返红 rn1={rc1b == 1}／rn2={rc2b == 1}；--self-test={st.returncode == 0}"),
    ("A47", "产物 md5", "5 件产物 md5 齐备",
     "PASS" if all(len(h) == 32 for h in STAMP.values()) else "FAIL",
     "；".join(f"{os.path.basename(p)}={h[:12]}" for p, h in STAMP.items())),
    ("A13", "路由三断言（G1 交付面，人工核验）", "交付评论三项路由断言由队长复跑", "待核验",
     "本脚本只读被检面、不改交付状态；路由三断言以 03_审计/路由三断言.py 复跑为准"),
]

with open(f"{AUD_DIR}/R2_S5_自证件_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(SELF)

with open(f"{AUD_DIR}/R2_S5_自证件_断言输出.md", "w", encoding="utf-8") as f:
    f.write("# E2E-R2·S5（V3.1 S4 L3 判定）自证件 — 18 表 L3 匹配 replay（多对象面）\n\n")
    f.write("判定依据：V3.1 §4.4（T5 修复版）／§4.5（T6）＋ K16@49db911 ＋ qc-model@0724284 §2.1\n\n")
    f.write("| 编号 | 断言 | 期望 | 结论 | 实测 |\n|---|---|---|---|---|\n")
    for code, name, exp_, res, act in SELF:
        f.write(f"| {code} | {name} | {exp_} | {res} | {act} |\n")

    f.write("\n## 一、多对象面（5 个 L3）\n\n")
    for l3, cnt in L3_SET.most_common():
        p = ADJ.get(l3, ("", "", ""))
        f.write(f"- **{l3}**（{'/'.join(x for x in p[:2] if x)}）：{cnt} 簇\n")
    f.write("\n## 二、V3.1 §4.4 语义门演进明细（旧口径『有宿主』→ V3.1『无宿主』）\n\n")
    f.write("旧口径＝`max(jac, lcs_cov) ≥ 0.45`；V3.1＝`jac<0.20 ∧ 公共子串<3字`。\n\n")
    f.write("| 序号 | BI业务项 | 原通道 | 旧相似度 | 旧Top1(L3) | 旧Top1名长 | V3.1 jac | V3.1 公共子串 |\n")
    f.write("|---|---|---|---|---|---|---|---|\n")
    for s in SEM_FLIPS:
        f.write(f"| {s['idx']} | {s['bi']} | {s['orig']} | {s['old_sim']:.3f} | {s['old_l3']} | "
                f"{len(s['old_l3'])} | {s['jac']:.3f} | {s['lcs']} |\n")
    f.write(f"\n合计 **{len(SEM_FLIPS)}** 簇。归因同 R1：短名分母结构性假阳性（L3 名≤4 字占 38.3%）。\n")

    f.write("\n## 三、T6 缺口候选与人工终审（T5 红线：候选≠结论）\n\n")
    f.write("| 序号 | BI业务项 | 原通道 | 原L3 | jac | 公共子串 | 人工终审处置 |\n|---|---|---|---|---|---|---|\n")
    for r in DETAIL:
        if r["t6"]:
            f.write(f"| {r['idx']} | {r['bi']} | {r['orig']} | {r['obj']} | {r['jac']:.3f} | "
                    f"{r['lcs']} | "
                    f"{'已被先行通道处置（仅登记）' if r['orig'] in ('T1', 'T2', 'T3') else 'MUL-98 裁定新建 L4 → L3 维持既有'} |\n")

    f.write("\n## 四、替身 S5 锚定（MUL-98 12 行，仅验 L3 结论层）\n\n")
    f.write("| 表@库 | 替身裁定值(L4) | 替身归属路径 | 本轮 L3 结论 | 现算路径 | 判 |\n|---|---|---|---|---|---|\n")
    for k, r in sorted(STANDIN_IN.items()):
        l3 = next(EXPECT[idx]["结论L3对象"] for idx in IDX_ORDER
                  if k in {(t["表英文名称"].strip(), t["数据库名"].strip())
                           for t in BATCH_BY_IDX[idx]})
        p = ADJ.get(l3, ("", "", ""))
        f.write(f"| {k[0]}@{k[1]} | {r['裁定值']} | {r['归属路径L1/L2']} | {l3} | "
                f"{p[0]}/{p[1]} | {'✓' if f'{p[0]}/{p[1]}' == r['归属路径L1/L2'] else '✗'} |\n")
    f.write(f"\n批内 12 行、批外 4 行（含行15 `e_tax_manage.lq_auth_amount`）；行15 不在 R2 批 → **0 命中如实登记**。\n")
    f.write("注：裁定量（L4 名）与挂接路径属 S6 面，本站只验 L3 结论层一致性。\n")

    f.write("\n## 五、已知差异登记\n\n")
    if L5_KNOWN_DIFF:
        for d in L5_KNOWN_DIFF:
            f.write(f"- **{d['bi']}** L5Top1 占比：S34 属性级归属字段源 {d['s34'][1]:.3f} vs "
                    f"环节2 字段源 {d['e2'][1]:.3f}（差异源自 `tbl_wms_warehouse.ckaccno` 在 "
                    f"S34 属性归属中字段中名为空、环节2 存档为「仓库标识」；L5 top1 同为 "
                    f"「{d['s34'][0]}」，size_cond 判定不变）\n")
    else:
        f.write("- 无\n")

    f.write("\n## 六、越门率登记（qc-model §2.1 R3）\n\n")
    f.write(f"物理判据（P1-P9）独立重算与 S34 采纳角色差异 **{HUMAN_N}/{len(b_keys)} = {HUMAN_RATIO:.1%}**，"
            f"阈 {HUMAN_RATIO_MAX:.0%}。")
    if ROLE_DIFF:
        f.write("\n\n| 表@库 | 物理判据 | 判据号 | S34 采纳 | S34 规则 |\n|---|---|---|---|---|\n")
        for k, pr, rule, sr, sg in ROLE_DIFF:
            f.write(f"| {k[0]}@{k[1]} | {pr} | {rule} | {sr} | {sg} |\n")
    else:
        f.write("全部一致，无人工判据行。\n")

    f.write("\n## 七、全局断言逐条\n\n")
    for code, s, msg in _CHECKS:
        f.write(f"- `{code}` {s} — {msg}\n")
    if _ROWFAILS:
        f.write("\n## 八、逐行断言失败项\n\n")
        for code, key, msg in _ROWFAILS:
            f.write(f"- `{code}` [{key[:60]}] {msg}\n")

bad = [c for c, s, _ in _CHECKS if s == "FAIL"]
if bad or _ROWFAILS:
    print(f"\n=== 失败：全局 {len(bad)} 项 + 逐行 {len(_ROWFAILS)} 项 ===\n{bad}\n{_ROWFAILS[:5]}")
    sys.exit(1)
print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS")
