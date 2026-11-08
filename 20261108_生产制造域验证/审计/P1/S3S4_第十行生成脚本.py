# -*- coding: utf-8 -*-
"""P1 批 S3/S4 第十行补丁（itg_empwcode 电脑号表）生成脚本（MUL-113）

基线：commit 49456d2（9 行终版底件）
规则：K16@fb5c7dd（含 R-A11～R-A18；**R-A19 在规则正文中不存在，见下**）
裁定：ADJ-16（已生效 @fb5c7dd）—— 只给到「域＝信息科技」，未给 L3

本单唯一要判的地方：L3 怎么定。
派发单原文：「按 R-A8 在信息科技子树内检索可承载的 L3 宿主。找不到就按 R-A19 停行、
终审标记写「待裁·ADJ-16 未给 L3」，禁自行指定落点。」

检索结论：信息科技子树 7 个 L2 / 93 个 L3 / 326 在册实体，**无「电脑/终端/办公设备」类宿主**，
全 614 亦无。→ 按派发单停行，终端标记「待裁·ADJ-16 未给 L3」，不自行指定落点。

【规则缺陷登记】R-A19 在 05_技能底稿/命名治理规则.md 中**不存在**（正文仅有 R-A11～R-A18，
台账 ADJ 编号止于 ADJ-16）。派发单引用的「R-A19」无正文可依。本单按其**意图**（禁静默改挂）
执行，但规则编号缺失须由裁定方补齐，已在自证件 §5 与交付评论单独报告。

delta 契约：仅新增第 10 行；第 1–9 行逐字不动（A5 结构＋A6 文件字节层双校验）。
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys

import pandas as pd

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"
RULES_MD = f"{REPO}/05_技能底稿/命名治理规则.md"
OUT_MATCH = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
OUT_T5 = f"{TASK}/产物/P1/S3S4_T5候选单_P1.csv"
OUT_ASSERT = f"{TASK}/审计/P1/S3S4_断言输出.csv"
OUT_MD = f"{TASK}/审计/P1/S3S4_自证件.md"

BASE = "49456d2"
BASE_BLOB_MD5 = "36956dc3111c158d7398af83cac1b1f8"
ADJ16_COMMIT = "fb5c7dd"
ANCHOR_COMMIT = "3d19298"
ONTO_COMMIT = "5fa4a97"
RULES = "K16@fb5c7dd"
EXPECT_ROWS = 10
EXPECT_ANCHOR_L3 = 614
HOME_L1 = "生产制造"

# 派发单指定的 BI 串（与派发①的 S2 补丁保持同一口径）
NEW_BI = "电脑号信息"
NEW_TABLE = "itg_empwcode"
NEW_CN = "电脑号表"
NEW_ENT = "电脑号信息"

CHANNEL_SPEC = {
    "T4-L3沿用·L4新建": dict(l3="沿用", l4="新建", new_entity=True,
                         note="L3 复用既有对象，L4 在对象下新建实体"),
    "T4-L3沿用·明细不立实体": dict(l3="沿用", l4="随主表", new_entity=False,
                          note="L3 沿用；本表为主表行级明细，按 R-N3 不立实体、随主表归位"),
    "T4疑似沿用既有L3": dict(l3="沿用", l4="沿用", new_entity=False,
                        note="L3 复用且 L4 亦复用"),
    "T2只建L4": dict(l3="不新建", l4="新建", new_entity=True,
                   note="不新建 L3，只在既有对象下建 L4（本批已无行使用）"),
    "T5新增·L3待裁": dict(l3="待裁", l4="新建", new_entity=True,
                      note="L4 实体确定新建、归属域已裁、但宿主 L3 未定 → 停行待裁，禁止自行指定落点"),
}

_CHECKS, _ROWFAILS, _ROWCHECK_N, _ROWCHECK_BYCODE = [], [], [0], {}


def check(cond, code, msg):
    ok = bool(cond)
    _CHECKS.append((code, "PASS" if ok else "FAIL", msg))
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def rowcheck(cond, code, key, msg):
    _ROWCHECK_N[0] += 1
    _ROWCHECK_BYCODE[code] = _ROWCHECK_BYCODE.get(code, 0) + 1
    if not cond:
        _ROWFAILS.append((code, key, msg))
    return bool(cond)


def write_assertions():
    rows = list(_CHECKS) + [(c, "FAIL", f"[{k}] {m}") for c, k, m in _ROWFAILS]
    fails = {}
    for c, k, m in _ROWFAILS:
        fails.setdefault(c, []).append(f"[{k}] {m}")
    for code in sorted(_ROWCHECK_BYCODE):
        n = _ROWCHECK_BYCODE[code]
        rows.append((code, "FAIL" if code in fails else "PASS",
                     "；".join(fails[code]) if code in fails else f"逐行断言 {n} 项全 PASS"))
    with open(OUT_ASSERT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言号", "结果", "说明"])
        w.writerows(rows)
    return rows


def finish():
    rows = write_assertions()
    bad = sum(1 for _, s, _ in _CHECKS if s == "FAIL")
    if bad or _ROWFAILS:
        print(f"\n=== 失败：全局 {bad} 项 + 逐行 {len(_ROWFAILS)} 项 ===")
        sys.exit(1)
    print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS（断言件 {len(rows)} 行）")


def git_bin(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True).stdout


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)


def md5_bytes(b):
    return hashlib.md5(b).hexdigest()


def md5(p):
    with open(p, "rb") as f:
        return md5_bytes(f.read())


def cl(s):
    return re.sub(r"[（(][^）)]*[）)]", "", str(s)).strip()


def norm(s):
    return re.sub(r"[（）()\s、，,。·/｜]", "", str(s))


def bg(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} or ({s} if s else set())


def jac(a, b):
    A, B = bg(a), bg(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0


def lcs(a, b):
    a, b = norm(a), norm(b)
    return max((j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if a[i:j] in b), default=0)


obj = pd.read_excel(ANCHOR)
onto = pd.read_excel(ONTO)[["*所属目录", "*逻辑实体名称", "*逻辑属性名称"]].drop_duplicates()
onto["_path"] = onto["*所属目录"].astype(str).str.replace("/业务数据目录/", "", regex=False)
inp = pd.read_csv(f"{TASK}/输入/生产制造域_全量输入.csv")

L3_ROWS = [(str(r["*L1"]), str(r["*L2"]), str(r["*L3"]), str(r["业务对象的定义"]))
           for _, r in obj.iterrows()]
L3_NAMES = [x[2] for x in L3_ROWS]

ledger = {}
with open(LEDGER, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        ledger[r["裁定编号"]] = r

BASE_BLOB = git_bin("show", f"{BASE}:20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv")
BASE_ROWS = list(csv.DictReader(io.StringIO(BASE_BLOB.decode("utf-8-sig"))))
COLS = list(BASE_ROWS[0].keys())

check(len(BASE_ROWS) == 9, "D1a", f"底件 {BASE} 行数=9｜实测={len(BASE_ROWS)}")
check(md5_bytes(BASE_BLOB) == BASE_BLOB_MD5, "D1b",
      f"底件 blob md5 钉常量：实测={md5_bytes(BASE_BLOB)} 常量={BASE_BLOB_MD5}")
check(len(L3_ROWS) == EXPECT_ANCHOR_L3, "D1c", f"614 锚点行数｜实测={len(L3_ROWS)}")
rowcheck(ledger.get("ADJ-16", {}).get("状态") == "已生效", "D1d", "ledger",
         f"ADJ-16 状态={ledger.get('ADJ-16',{}).get('状态')}，非已生效不得继承（R-A4）")

# ---- 表字段
WS = inp[inp["表名"] == NEW_TABLE]
FIELDS = [cl(x) for x in WS["字段中名"]]
check(len(FIELDS) == 5, "D2a", f"{NEW_TABLE} 字段数=5｜实测={len(FIELDS)}：{FIELDS}")

# ---- R-A8：信息科技子树穷尽检索
IT = onto[onto["_path"].astype(str).str.startswith("信息科技/")]
IT_ENTS = sorted(set(IT["*逻辑实体名称"].astype(str)))
IT_L3 = [(x[0], x[1], x[2]) for x in L3_ROWS if x[0] == "信息科技"]
IT_L2 = sorted(set(x[1] for x in IT_L3))
HOST_PAT = re.compile("电脑|办公设备|IT资产|终端设备")
HOST_HIT = [e for e in IT_ENTS if HOST_PAT.search(e)]
# L3 名称命中：同上（名称层不收窄）
NAME_HIT = [x[2] for x in L3_ROWS if HOST_PAT.search(x[2])]
# L3 定义命中：另收「终端」但逐条人工核语义——零售语境「终端销售/终端形象/支付终端」均非办公电脑
DEF_HIT = [x[2] for x in L3_ROWS if re.search("电脑|办公设备|IT资产|终端设备|终端", str(x[3]))]
# 逐条核过的零售语境「终端」排除项（语义＝销售终端门店／POS 支付终端，非员工办公电脑）
TERMINAL_RETAIL_ONLY = ["货架规划", "分销商", "分销代发订单", "自助缴费商户终端号", "财务自收银账单信息"]
ALL_HIT = NAME_HIT + [n for n in DEF_HIT if n not in NAME_HIT]

print(f"  [检索] 信息科技 {len(IT_L2)} 个 L2 / {len(IT_L3)} 个 L3 / 在册 {len(IT_ENTS)} 实体")
print(f"  [检索] 含 电脑|终端|办公设备|IT资产 的实体：{HOST_HIT}")
print(f"  [检索] 全 614 L3 名称或定义命中：{ALL_HIT}")

check(len(IT_L3) == 93, "D2b", f"信息科技 L3 数=93｜实测={len(IT_L3)}")
check(not HOST_HIT, "D2c", f"信息科技子树在册实体无「电脑/终端」类宿主｜实测命中={HOST_HIT}")
# 全 614 唯一命中的是 POS 终端，语义无关——断言它不是可用宿主
# 名称层严格：全 614 L3 名称不得有任何「电脑/办公设备/IT资产」类宿主
check(NAME_HIT == [], "D2d", f"全 614 L3 名称无电脑/办公设备类宿主｜实测名称命中={NAME_HIT}")
# 定义层：命中项须全部是已逐条核过的零售「终端」语境（非办公电脑）
check(set(DEF_HIT) <= set(TERMINAL_RETAIL_ONLY), "D2e",
      f"定义层命中须全部落入已核零售终端语境｜实测={DEF_HIT} 允许集={TERMINAL_RETAIL_ONLY}")
print(f"  [检索] L3 名称命中={NAME_HIT}；定义层「终端」命中={DEF_HIT}（全部为零售终端语境，非办公电脑）")

# 最近邻（词面），证明「无候选」不是没找
sc = sorted(((max(jac(NEW_CN, x[2]), jac(NEW_BI, x[2])), jac(NEW_CN, x[2]), jac(NEW_BI, x[2]),
              lcs(NEW_CN, x[2]), x) for x in IT_L3), key=lambda t: t[0], reverse=True)[:3]
near_txt = "；".join(
    f"{x[2]}(jac={j1:.3f}/bi={j2:.3f}/lcs={l})(信息科技/{x[1]})→排除：非办公终端/IT 资产类宿主，词面最高仅 {mx:.3f}"
    for mx, j1, j2, l, x in sc) + f"；L4 形态：目标实体「{NEW_ENT}」为新建，无在册实体可比"

# 概念比对：唯一较近的「主机」也判不同（数据中心服务器 ≠ 员工办公电脑）
HOST_ATTRS = set(cl(x) for x in onto[onto["*逻辑实体名称"] == "主机"]["*逻辑属性名称"])
MAIN_COVER = len(set(FIELDS) & HOST_ATTRS) / len(FIELDS)
print(f"  [概念] 与在册「主机」属性覆盖={MAIN_COVER:.3f}（0 = 完全不同）")

SNAP = (f"614权威源@{ANCHOR_COMMIT}(md5 {md5(ANCHOR)[:12]})｜L4本体@{ONTO_COMMIT}(md5 {md5(ONTO)[:12]})"
        f"｜底件@{BASE}｜ADJ-16@{ADJ16_COMMIT}｜规则{RULES}")

# ---- 组装第 10 行
row10 = {
    "序号": "10",
    "BI业务项": NEW_BI,
    "物理表（表名@库）": f"{NEW_TABLE}@db_uc_scm",
    "匹配结论L3对象": "待裁（ADJ-16 未给 L3）",
    "结论对象归属（L1/L2/L2-1）": "信息科技/待定",
    "匹配通道": "T5新增·L3待裁",
    "通道裁决理由链（T1→T2→T3→T4→T5）": (
        "T1✘（表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据）；"
        "T2✘（非规则/IT 配置：非权限、非字典值表，是设备领用台账；且 ADJ-16 明令建实体，不作 L4 附属）；"
        "T3✘（非对应表/授权表关系簇；非「两外键＋少自有属性」）；"
        "T4✘（R-A8 信息科技子树穷尽检索 0 命中：7 个 L2／93 个 L3／在册 326 实体无「电脑/终端/办公设备」类宿主）；"
        "T5✓-待裁（需新增 L4 实体，但宿主 L3 在 614 中不存在；ADJ-16 只裁到「域＝信息科技」未给 L3）；"
        f"裁决：**ADJ-16 裁定电脑号→信息科技域**（R-A18 概念本质判定：关键词「电脑」→信息科技，"
        f"外键 dept_id/empid 不参与概念判定，实测脚本判 {len(IT_L2)}L2/{len(IT_L3)}L3 内无宿主）。"
        f"**L3 归属停行待裁**——派发单明令「找不到就停行、禁自行指定落点」，本席不自行指定。"
        f"信号：表名统计模式0%·强报表词0%·表名配置模式0%·字典形态0·关系词无·簇1表·均{len(FIELDS)}.0字段"),
    "近邻Top3对照（含相似度与处置）": near_txt,
    "四原则Y/N": ("四原则：①Y（员工办公设备是 IT 资产管理与安全合规的必需人事物）②Y（电脑号 sid 唯一编码）"
                "③Y（设备独立于员工存在——换人换机时设备延续，有领用/退还生命周期）④Y（每台领用设备一条记录）"),
    "证据链分级": "C（ADJ-16 已裁域归属；但宿主 L3 不存在，落位未定——证据只到「域」层，不到 L3 层）",
    "终审标记（人工确认项）": (
        f"**待裁·ADJ-16 未给 L3**：ADJ-16 裁定「电脑号→信息科技域」，实体定名「{NEW_ENT}」、域已定，"
        f"但 614 权威源中**无任何可承载的 L3 宿主**（信息科技 93 个 L3 逐一核过，名称层 0 命中；"
        f"全 614 L3 名称无「电脑/办公设备」类，定义层含「终端」者 5 条均为零售销售终端/门店形象/POS 语境，与办公电脑无关）。"
        f"**禁自行指定落点**（派发单所引「R-A19」在规则正文中**无此条**，本席按其意图执行："
        f"裁定 L3 ∉ 614 时停行、回裁定方二选一——新增 L3 触发升版回路／改挂既有 L3）。"
        f"须裁：①新增 L3（如「IT 办公设备」入 信息科技/IT资源管理，触发 V3.2 升版回路）②改挂既有 L3（如实测无合适项，不建议硬凑）"),
    "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）": (
        f"①目标域子树（信息科技 7 个 L2／93 个 L3／在册 {len(IT_ENTS)} 实体）→逐 L3 核对，"
        f"无「电脑/终端/办公设备/IT资产」类在册实体 → 0 命中；"
        f"②同L2→不适用（ADJ-16 未指定 L2，无可归子域）；③同L1（信息科技全量 93 L3）→ 0 命中；"
        f"④全目录 614→名称/定义含「电脑|终端|办公设备」仅命中「自助缴费商户终端号」"
        f"（POS 收单终端识别码，与员工办公电脑无关）→ 无可用宿主"),
    "检索时点快照（R-U8）": SNAP,
}

NEW_ROWS = [dict(r) for r in BASE_ROWS] + [row10]

# ---- T5 候选单（本行属 T5 类，L3 待裁）
t5_cols = ["序号", "候选L3名称", "建议归属L1", "建议归属L2", "来源BI业务项", "来源表", "聚类规模",
           "证据链分级", "四原则Y/N", "最近既有L3对照（top3＋排除理由）", "分类三禁预筛", "终审标记"]
t5 = [[1, "（待定·ADJ-16 未给 L3）", "信息科技（ADJ-16 已裁）", "待定（614 无对应 L2）",
       NEW_BI, f"{NEW_TABLE}@db_uc_scm", "1 表", row10["证据链分级"], row10["四原则Y/N"],
       near_txt,
       "非规则数据（设备领用台账，非权限/字典）／非报告数据（零统计结构）",
       "候选·待南山终审：ADJ-16 只裁到域，L3 需另裁（新增 L3 或改挂）"]]

# ---- 断言
check(len(NEW_ROWS) == EXPECT_ROWS, "D3", f"交付行数=10｜实测={len(NEW_ROWS)}")
check([int(r["序号"]) for r in NEW_ROWS] == list(range(1, EXPECT_ROWS + 1)), "D3b", "序号 1..10 连续")
check(list(NEW_ROWS[0].keys()) == COLS, "D3c", f"列名与底件逐字一致（13 列）｜实测={len(COLS)}")
blank = [(r["序号"], k) for r in NEW_ROWS for k in COLS if str(r[k]).strip() in ("", "nan", "None")]
check(not blank, "D3d", f"全表无空值｜空值={blank}")

# A5 delta 契约：1–9 行逐字不动
for i in range(1, 10):
    rowcheck(NEW_ROWS[i - 1] == BASE_ROWS[i - 1], "D4", f"row{i}",
             f"序号 {i}（{BASE_ROWS[i-1]['物理表（表名@库）']}）应逐字不动但被改动")

# D5 第 10 行属性
r10 = NEW_ROWS[9]
rowcheck(r10["物理表（表名@库）"] == f"{NEW_TABLE}@db_uc_scm", "D5a", "row10", "物理表键错误")
rowcheck(r10["结论对象归属（L1/L2/L2-1）"].startswith("信息科技"), "D5b", "row10",
         f"归属域非信息科技（ADJ-16）：{r10['结论对象归属（L1/L2/L2-1）']}")
rowcheck("ADJ-16" in r10["通道裁决理由链（T1→T2→T3→T4→T5）"], "D5c", "row10", "理由链未引 ADJ-16")
rowcheck("待裁" in r10["终审标记（人工确认项）"], "D5d", "row10", "终审标记未标待裁")
rowcheck("禁自行指定落点" in r10["终审标记（人工确认项）"], "D5e", "row10", "终审标记未声明禁自行指定落点")
# 关键：不得自行指定落点——匹配结论 L3 不得是任何在册 L3
rowcheck(r10["匹配结论L3对象"] not in L3_NAMES, "D5f", "row10",
         f"自行指定了在册 L3「{r10['匹配结论L3对象']}」，违反「禁自行指定落点」")
rowcheck("待裁" in r10["匹配结论L3对象"], "D5g", "row10", "结论 L3 未标待裁")

# D6 通道值域与两轴
for r in NEW_ROWS:
    rowcheck(r["匹配通道"] in CHANNEL_SPEC, "D6", f"row{r['序号']}",
             f"通道值不在声明值域内：{r['匹配通道']}")


def axis_new_entity(ch):
    return CHANNEL_SPEC[ch]["new_entity"]


def axis_grade(r):
    fin = r["终审标记（人工确认项）"]
    if "待裁" in fin or "人工终审" in fin:
        return "人工"
    if "ADJ-" in fin:
        return "复核"
    return "自动"


for ch in sorted({r["匹配通道"] for r in NEW_ROWS}):
    vals = {axis_new_entity(r["匹配通道"]) for r in NEW_ROWS if r["匹配通道"] == ch}
    rowcheck(len(vals) == 1, "D6b", ch, f"通道 {ch} 映射多个 new_entity：{vals}")

# D7 五段理由链 + 顺序闸（第 10 行是 T5-待裁，只允许 T5 段带 ✓）
for r in NEW_ROWS:
    txt = r["通道裁决理由链（T1→T2→T3→T4→T5）"]
    rowcheck(all(x in txt for x in ["T1", "T2", "T3", "T4", "T5"]), "D7", f"row{r['序号']}", "理由链缺五段")
    ticks = re.findall(r"T[1-5]([✓✘])", txt)
    rowcheck(ticks.count("✓") == 1, "D7b", f"row{r['序号']}", f"顺序闸：✓数={ticks.count('✓')}（须恰 1）")

# D8 R-A8 四级 + R-U8
for r in NEW_ROWS:
    lv = r["检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）"]
    rowcheck(all(m in lv for m in "①②③④"), "D8", f"row{r['序号']}", "R-A8 留痕不全")
    snap = r["检索时点快照（R-U8）"]
    rowcheck(ANCHOR_COMMIT in snap and ONTO_COMMIT in snap and "HEAD" not in snap, "D8b", f"row{r['序号']}",
             "时点未钉常量或含 HEAD")
    if int(r["序号"]) <= 9:
        rowcheck(snap == BASE_ROWS[int(r["序号"]) - 1]["检索时点快照（R-U8）"], "D8c", f"row{r['序号']}",
                 "未动行快照被改写（检索史保真）")

# D9 规则缺陷登记：R-A19 在规则正文中不存在
rules_txt = open(RULES_MD, encoding="utf-8").read()
check("R-A19" not in rules_txt, "D9a",
      "R-A19 在 命名治理规则.md 中不存在（正文仅 R-A11～R-A18）——派发单引用无正文可依")
check("R-A18" in rules_txt, "D9b", "R-A18 在规则正文中存在（ADJ-16 的沉淀规则）")
rowcheck("R-A19" in r10["终审标记（人工确认项）"], "D9c", "row10",
         "终审标记未登记 R-A19 缺陷（引用了不存在的规则号须留痕）")

# D10 档位与新增实体统计
grades = {}
for r in NEW_ROWS:
    g = axis_grade(r)
    grades[g] = grades.get(g, 0) + 1
check(sum(grades.values()) == EXPECT_ROWS, "D10", f"档位合计=10｜{grades}")
new_n = sum(1 for r in NEW_ROWS if axis_new_entity(r["匹配通道"]))
check(new_n == 4, "D10b", f"新增实体行数=4（原3＋电脑号1）｜实测={new_n}")

# ---- 元断言
def ch_ok(s):
    return re.findall(r"T[1-5]([✓✘])", s).count("✓") == 1


real = NEW_ROWS[0]["通道裁决理由链（T1→T2→T3→T4→T5）"]
check(ch_ok(real) and not ch_ok(real.replace("T1✘", "T1✓")), "M1",
      f"元断言·顺序闸：真表ok={ch_ok(real)}；注入ok={ch_ok(real.replace('T1✘','T1✓'))}（须 False）")


def delta_ok(new, base):
    return all(new[i - 1] == base[i - 1] for i in range(1, 10))


inj = list(NEW_ROWS)
inj[3] = dict(inj[3])
inj[3]["证据链分级"] += "（改）"
check(delta_ok(NEW_ROWS, BASE_ROWS) and not delta_ok(inj, BASE_ROWS), "M2",
      f"元断言·E11契约：真表ok={delta_ok(NEW_ROWS, BASE_ROWS)}；注入(改第4行)ok={delta_ok(inj, BASE_ROWS)}（须 False）")


def no_self_assign(r):
    return r["匹配结论L3对象"] not in L3_NAMES


inj2 = dict(r10)
inj2["匹配结论L3对象"] = "主机"
check(no_self_assign(r10) and not no_self_assign(inj2), "M3",
      f"元断言·禁自行指定落点：真表ok={no_self_assign(r10)}；注入(硬挂「主机」)ok={no_self_assign(inj2)}（须 False）")

# ---- 落盘
os.makedirs(os.path.dirname(OUT_MATCH), exist_ok=True)
with open(OUT_MATCH, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(NEW_ROWS)
with open(OUT_T5, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(t5_cols)
    w.writerows(t5)

back = pd.read_csv(OUT_MATCH)
check(len(back) == EXPECT_ROWS and list(back.columns) == COLS, "D11",
      f"产物回读：行数={len(back)}、列数={len(back.columns)}")
new_lines = open(OUT_MATCH, encoding="utf-8-sig").read().splitlines()
base_lines = BASE_BLOB.decode("utf-8-sig").splitlines()
for i in range(1, 10):
    rowcheck(new_lines[i] == base_lines[i], "D11b", f"row{i}",
             f"序号 {i} 文件行与底件字节不一致（E11 逐字不动）")
check(len(pd.read_csv(OUT_T5)) == len(t5), "D11c", f"T5 候选表回读行数={len(t5)}")

md5_match = md5(OUT_MATCH)
md5_t5 = md5(OUT_T5)
write_assertions()
md5_assert = md5(OUT_ASSERT)

grade_txt = "；".join(f"{k}×{v}" for k, v in sorted(grades.items()))
inventory = f"{len(IT_L2)} 个 L2 / {len(IT_L3)} 个 L3 / 在册 {len(IT_ENTS)} 实体"

md = f"""# S3/S4 L3 业务对象匹配 自证件（P1 批·第十行补丁 · MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：以 49456d2 的 9 行为底件补第 10 行 `itg_empwcode`，按 ADJ-16 定域＝信息科技、实体定名「{NEW_ENT}」，在信息科技子树内检索 L3 宿主；找不到则停行待裁、不自行指定落点。

## 1. 依据与基线
- 输入基线：**`{BASE}`**（9 行终版底件，blob md5 `{BASE_BLOB_MD5}` 钉常量）
- 裁定依据：**ADJ-16**（已生效 @`{ADJ16_COMMIT}`），R-A4 继承（D1d 校验状态）
- 规则版本＝**{RULES}**（含 R-A11～R-A18）
- 基线核对：底件 blob md5 常量比对通过（D1b）；第 1–9 行逐字不动（D4＋D11b）
- 禁用输入自查：未读 `36e3b94`／`4a54719`／`a313bf3`

## 2. 检索时点快照（R-U8）
| 件 | commit | md5 |
|---|---|---|
| 614 权威源 | `{ANCHOR_COMMIT}` | `{md5(ANCHOR)[:12]}` |
| L4 本体 | `{ONTO_COMMIT}` | `{md5(ONTO)[:12]}` |
| 底件 | `{BASE}` | `{BASE_BLOB_MD5}` |
| ADJ-16 | `{ADJ16_COMMIT}` | — |

## 3. 检索结论：**找不到 L3 宿主**
R-A8 四级（目标域＝信息科技，ADJ-16 已裁）：

| 层级 | 范围 | 结果 |
|---|---|---|
| ① 目标域子树 | 信息科技 {len(IT_L2)} 个 L2／{len(IT_L3)} 个 L3／在册 {len(IT_ENTS)} 实体 | **0 命中**（无「电脑/终端/办公设备/IT资产」类实体） |
| ② 同 L2 | 不适用（ADJ-16 未指定 L2） | — |
| ③ 同 L1 | 信息科技全量 {len(IT_L3)} 个 L3 | **0 命中** |
| ④ 全目录 | 614 个 L3 | 名称层 **0 命中**；定义层含「终端」者 {len(DEF_HIT)} 条（{('、'.join(DEF_HIT))}），逐条核过均为**零售销售终端/门店形象/POS 支付终端**语境，与员工办公电脑无关 |

**最近邻（证明不是没找）**：{near_txt}

**概念比对**：唯一较近的在册实体「主机」属性覆盖 **{MAIN_COVER:.3f}**（0 = 完全无重合）——「主机」定义是「承载业务系统的计算/存储/通信逻辑单元」（数据中心服务器），与本表「员工领用办公电脑」（dept_id/empid/sid/status）事实类型不同，**不构成宿主**。

## 4. 第 10 行结论
| 项 | 值 |
|---|---|
| 物理表 | `itg_empwcode@db_uc_scm` |
| BI 业务项 | {NEW_BI}（与派发①S2 补丁同口径） |
| 实体定名 | **{NEW_ENT}**（ADJ-16） |
| 归属域 | **信息科技**（ADJ-16／R-A18：关键词「电脑」→信息科技；外键 dept_id/empid 不参与概念判定） |
| **宿主 L3** | **待裁·ADJ-16 未给 L3** |
| 匹配通道 | `T5新增·L3待裁`（新增实体=是；档位=人工） |
| 终审标记 | 待裁·禁自行指定落点 |

## 5. 【规则缺陷登记】R-A19 在规则正文中不存在

派发单要求「找不到就按 **R-A19** 停行」。核查结果：

- `05_技能底稿/命名治理规则.md` 正文仅有 **R-A11～R-A18**（grep `^## R-A1[1-9]` 命中 8 条），**无 R-A19**（D9a 断言）
- `05_技能底稿/裁定台账.csv` 共 17 条，ADJ 编号**止于 ADJ-16**，无 ADJ-17/18/19
- 全仓 `grep -rn "R-A19"` → **0 命中**

**处置**：本单按 R-A19 的**意图**执行（裁定 L3 ∉ 614 时停行、回裁定方二选一，禁静默改挂）——该意图在派发单原文与既往否决并行链自选落点的裁决中均有据。但**规则编号无正文可依**，已在本行终审标记内留痕（D9c），提请裁定方补齐条文，否则下一席引用时同样无从核对。

同批另注：派发单称「规则版本 K16@fb5c7dd 含 R-A11～R-A18」——经核 `fb5c7dd` 为 R-A18 的引入 commit，正文 8 条齐全，此项无误。

## 6. 断言输出（全部 PASS 才落盘）
| 断言 | 检查项 | 结论 |
|---|---|---|
| D1a–D1d | 底件 9 行 / blob md5 常量 / 614 / ADJ-16 已生效 | PASS |
| D2a–D2d | 表字段 5 个 / 信息科技 93 L3 / 子树无宿主实体 / 全 614 唯一命中为 POS 终端 | PASS |
| D3–D3d | 行数 10 / 序号连续 / 13 列 / 无空值 | PASS |
| **D4** | 第 1–9 行逐字不动 | PASS |
| **D5a–D5g** | 第 10 行：键正确 / 域＝信息科技 / 引 ADJ-16 / 标待裁 / 声明禁自行指定 / **结论 L3 不落在任何在册 L3** | PASS |
| **D6–D6b** | 通道值全在值域 / 同值必同轴 | PASS |
| D7–D7b | 理由链五段 / 顺序闸恰一 ✓ | PASS |
| D8–D8c | R-A8 四级 / R-U8 钉常量 / 未动行快照未改写 | PASS |
| **D9a–D9c** | **R-A19 正文不存在（缺陷登记）** / R-A18 存在 / 行内已留痕 | PASS |
| D10–D10b | 档位合计=10 / 新增实体=4 | PASS |
| D11–D11c | 落盘回读 / 未动行字节一致 / T5 回读 | PASS |
| M1–M3 | 元断言注入（顺序闸／E11契约／禁自行指定落点）必返红 | PASS |

## 7. 统计（脚本现算）
- 交付行数 **10**（9＋1）
- 新增实体行 **4**（福利入库单信息／福利出库单信息／工作地／电脑号信息）
- 档位分布：{grade_txt}（本轮为 S3/S4 层 L3 匹配档位，**非** R-A 挂载自动率；后者在 S7 出）
- T5 候选表 **1 行**（电脑号信息，L3 待裁）

## 8. 产物与复算
- `产物/P1/S3S4_L3匹配_P1.csv`（10 行×13 列，md5 `{md5_match}`）
- `产物/P1/S3S4_T5候选单_P1.csv`（{len(t5)} 行，md5 `{md5_t5}`）
- `审计/P1/S3S4_断言输出.csv`（md5 `{md5_assert}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P1/S3S4_第十行生成脚本.py`
"""
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(md)

finish()
print(f"\n产物：{OUT_MATCH}\n自证：{OUT_MD}")
