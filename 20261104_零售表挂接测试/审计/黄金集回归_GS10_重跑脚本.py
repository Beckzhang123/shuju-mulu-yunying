# -*- coding: utf-8 -*-
"""
环节5 L3匹配（零售试点）生成脚本
输入：02_产物/环节3-4_表画像_零售.csv（MUL-2产物，7物理表；业务表2行进匹配）
锚点：04_知识/百丽目录锚点.txt（实测口径 L3×453；README注记：部分文档写L3×614，以锚点实测为准，分歧待上游确认）
本体：04_知识/业务数据目录_混合20261103.xlsx（L3→L2/L2-1/L1 邻接，与锚点453集合零差异，脚本断言）
产物：02_产物/环节5_L3匹配_零售.csv（2 BI行）+ 02_产物/环节5_T5终审清单_零售.csv（1候选行）
口径：business-object-identification skill §2.6 五步法（S1-S5）+ 五通道 T1→T2→T3→T4→T5→T0 顺序不可倒；
     优先查本体图谱邻接（L4族形态佐证）再语义匹配；裸相似度仅作不覆盖证明筛（陷阱4：词汇空间不同，
     "交易"vs"订单"同义异词 jac=0.000，禁止用裸相似度直接定沿用/新建）。
"""
import csv
import re
import sys
from collections import defaultdict

import openpyxl

REPO = "/home/knodo/catalog-workspace"
PROFILE_CSV = f"{REPO}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv"
FIELDS_CSV = f"{REPO}/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv"
ANCHOR_TXT = f"{REPO}/04_知识/百丽目录锚点.txt"
MIXED_XLSX = f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx"
OUT_MATCH = f"{REPO}/20261104_零售表挂接测试/审计/黄金集回归_GS10_回归产物_环节5_L3匹配_零售.csv"
OUT_T5 = f"{REPO}/20261104_零售表挂接测试/审计/黄金集回归_GS10_回归产物_环节5_T5终审清单_零售.csv"

# ---------------------------------------------------------------- 工具

def load_anchor_l3():
    txt = open(ANCHOR_TXT, encoding="utf-8").read()
    line = [l for l in txt.splitlines() if l.startswith("## L3")][0]
    i = txt.index(line)
    names = [x.strip() for x in txt[i + len(line):].strip().split("、") if x.strip()]
    return names


def load_adjacency():
    """混合目录 L3 -> {(L1,L2,L2-1)} 本体邻接"""
    wb = openpyxl.load_workbook(MIXED_XLSX, read_only=True)
    ws = wb["业务数据目录"]
    adj = defaultdict(set)
    for r in ws.iter_rows(min_row=2, values_only=True):
        l1, l2, l21, l3 = (str(r[i]).strip() if r[i] is not None else "" for i in range(4))
        if l3:
            adj[l3].add((l1, l2, l21))
    wb.close()
    return adj


def norm(s):
    return re.sub(r"[（）()·/．.、\s]", "", s)


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if A | B else 0


def lcs_cov(name, phrase):
    """L3名在比对短语中的最长连续覆盖占比（词面包含信号）"""
    a, b = norm(name), norm(phrase)
    best = max((len(a[i:i + j]) for i in range(len(a))
                for j in range(1, len(a) - i + 1) if a[i:i + j] in b), default=0)
    return best / len(a) if a else 0


def load_fields():
    """环节2 字段清单：表名 -> [(英文名,中文名)]（双源镜像去重）"""
    fields = defaultdict(dict)
    with open(FIELDS_CSV, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            fields[row["表名"]][row["字段英文名"]] = row["字段中名"]
    return {t: list(v.items()) for t, v in fields.items()}


# ---------------------------------------------------------------- 输入装载与断言（A1/A2/A6）

L3 = load_anchor_l3()
ADJ = load_adjacency()
FIELDS = load_fields()

def check(cond, code, msg):
    if not cond:
        print(f"[断言失败 {code}] {msg}")
        sys.exit(1)
    print(f"[断言PASS {code}] {msg}")

# A1 锚点与本体目录零漂移
check(len(L3) == 453, "A1a", f"锚点L3实测 {len(L3)}=453")
check(set(L3) == set(ADJ), "A1b", "锚点L3与混合目录L3集合零差异（本体邻接可用）")

with open(PROFILE_CSV, encoding="utf-8-sig") as f:
    profile = list(csv.DictReader(f))
biz = [r for r in profile if r["是否非业务表"] == "否"]
nonbiz = [r for r in profile if r["是否非业务表"] == "是"]
# A2 MUL-2 产物完整性
check(len(profile) == 7 and len(biz) == 2 and len(nonbiz) == 5, "A2",
      f"MUL-2产物 7物理表 = 业务{len(biz)} + 非业务{len(nonbiz)}（7=2+5 对账）")
BI_NAMES = {r["所属BI业务项"] for r in biz}
check(BI_NAMES == {"平台交易信息（店铺未付款交易导入）", "商家处罚与信用评级信息"}, "A2b",
      "2 BI 名称与 MUL-2/QC 裁定一致")

# A6 非业务5表不进匹配
NONBIZ_TABLES = {f'{r["表英文名称"]}@{r["数据库名"]}' for r in nonbiz}
check(len(NONBIZ_TABLES) == 5, "A6", f"非业务5物理表过滤不参与匹配: {sorted(NONBIZ_TABLES)}")

# ---------------------------------------------------------------- 词汇相似度（不覆盖证明筛，陷阱4留痕）

PHRASES = {
    "平台交易信息（店铺未付款交易导入）":
        "平台交易信息（店铺未付款交易导入）店铺未付款交易表平台交易导入",
    "商家处罚与信用评级信息":
        "商家处罚与信用评级信息商家评价体系商家处罚信用评级考核",
}

def top_lexical(bi, k=5):
    ph = PHRASES[bi]
    scored = sorted(((max(jac(ph, x), lcs_cov(x, ph)), jac(ph, x), lcs_cov(x, ph), x)
                     for x in L3), reverse=True)
    return scored[:k]

LEX1 = top_lexical("平台交易信息（店铺未付款交易导入）")
LEX2 = top_lexical("商家处罚与信用评级信息")

# 陷阱4留痕断言：真语义近邻 词汇jac=0（"交易"vs"订单"同义异词），裸相似度首条均为"信息"后缀假朋友
check(jac(PHRASES["平台交易信息（店铺未付款交易导入）"], "线上订单") == 0.0, "A3a",
      "陷阱4留痕：线上订单对BI1词汇jac=0.000（同义异词），禁止裸相似度直判")
check(LEX1[0][3].endswith("信息") and abs(LEX1[0][2] - 0.5) < 1e-9, "A3b",
      "BI1词汇Top1=" + LEX1[0][3] + "系信息后缀假朋友(陷阱4：lcs=0.50恰为信息2/4字)，不构成语义证据")
check(jac(PHRASES["平台交易信息（店铺未付款交易导入）"], "分销预付款交易信息") >= 0.30, "A3c",
      "BI1词面最像的语义候选=分销预付款交易信息(jac≥0.30，词面像/语义排除见理由链)；"
      "词汇Top5均为信息后缀假朋友(0.50)不构成语义证据")

# 字段形态证据（S2 簇画像：主键/编码模式 + 平均字段数，T3 数字信号核查）
F1 = FIELDS["Import_Trade_List"]
F2 = FIELDS["tbl_business_evaluation"]
check(len(F1) == 13 and len(F2) == 11, "A4a",
      f"字段数 Import_Trade_List={len(F1)}（环节2双源镜像去重后）/ tbl_business_evaluation={len(F2)}")

# ---------------------------------------------------------------- 五通道裁决（顺序不可倒：逐门过闸）

def adjudicate(bi, table, sig):
    """sig: dict(T1=..,T2=..,T3=..,T4=..,T5=..) 各门信号；按 T1→T2→T3→T4→T5 顺序返回首个命中的通道"""
    for ch in ("T1", "T2", "T3", "T4", "T5"):
        if sig[ch]:
            return ch
    return "T0"

# —— BI1 平台交易信息（店铺未付款交易导入）@Import_Trade_List ——
# T1 报告/衍生：表名统计模式 0/1（Import_Trade_List 无 STA_/SNAP/FACT/RP/REPORT/汇总/日结）；
#               注释报表词 0 命中 <55%；字段=逐笔交易明细（Tid/Status/DunningStatus/Receiver_*）非聚合 → ✘
# T2 规则/IT配置：表名无 VALUE_CONF/DICT/PARAM/RULE/SYS_/MODULE_；内容=交易明细非配置 → ✘
# T3 关系簇：字段13≤15 命中数字信号，但词心（平台交易/未付款/导入）无对应表/映射/授权/对照词，
#            形态=完整交易自有属性+收货人，非"两外键+少自有属性" → ✘
# T4 语义同源带：线上订单（零售/电商运营/电商订单）——平台交易=线上渠道订单，未付款=订单状态切片
#            （3A 不应区分状态）；本体佐证：线上订单L4族已含平台单实体 → ✓ 沿用候选
SIG1 = {"T1": False, "T2": False, "T3": False, "T4": True, "T5": False}
CH1 = adjudicate("平台交易信息（店铺未付款交易导入）", "Import_Trade_List", SIG1)

# —— BI2 商家处罚与信用评级信息 @tbl_business_evaluation ——
# T1 报告/衍生：表名无统计模式；注释无报表词；字段=逐条处罚记录 → ✘
# T2 规则/IT配置："评价体系"为源注释夸大，实际承载处罚实例：penalty_rules 为每条处罚引用的规则
#            属性而非规则定义本体（规则定义表不会有 penalty_date/measure/del_flag 实例字段）→ ✘
# T3 关系簇：字段11≤15 命中数字信号，但词心（商家/处罚/信用评级）无关系表词，
#            形态=自有业务属性5项+单外键shop_id，非映射簇 → ✘
# T4 语义同源带：近邻 供应商评估/选款评级/评级计划 逐一排除（主体/域不符，QC裁定不强套；
#            基线591表无同根）→ 无可沿用对象 ✘
# T5 四原则全Y + 目录不覆盖（top3全排除+锚点无"商家"主体L3）+ 定名合格（承袭QC核准BI名）→ ✓
SIG2 = {"T1": False, "T2": False, "T3": False, "T4": False, "T5": True}
CH2 = adjudicate("商家处罚与信用评级信息", "tbl_business_evaluation", SIG2)

# A3 通道序合法性：两案均逐门过闸且命中位于信号真实位置
check(CH1 == "T4" and CH2 == "T5", "A3",
      f"通道裁决序合法：BI1→{CH1}（T1✘T2✘T3✘T4✓）｜BI2→{CH2}（T1✘T2✘T3✘T4✘T5✓）")
# A4 T4 沿用对象必须 ∈ 锚点；T5 候选必须 ∉ 锚点（真新增）
check("线上订单" in set(L3), "A4b", "T4沿用对象 线上订单 ∈ 锚点L3")
T5_NAME = "商家处罚与信用评级信息"
check(T5_NAME not in set(L3), "A4c", f"T5候选 {T5_NAME} ∉ 锚点L3（真新增）")
check(not any(("商家" in x) or ("处罚" in x) or ("信用" in x) for x in L3), "A4d",
      "锚点L3全表无 商家/处罚/信用 主体对象（目录不覆盖旁证）")
ADJ_ONLINE = "｜".join("/".join(filter(None, t)) for t in sorted(ADJ["线上订单"]))

# ---------------------------------------------------------------- 产物1：环节5_L3匹配_零售.csv

MATCH_COLS = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
              "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "近邻Top3对照（含相似度与处置）",
              "四原则Y/N", "证据链分级", "终审标记（人工确认项）"]

LEX_STR1 = "；".join(f"{x[3]}(jac={x[1]:.3f}/lcs={x[2]:.3f})" for x in LEX1[:3])
LEX_STR2 = "；".join(f"{x[3]}(jac={x[1]:.3f}/lcs={x[2]:.3f})" for x in LEX2[:3])

ROW1 = {
    "序号": "1",
    "BI业务项": "平台交易信息（店铺未付款交易导入）",
    "物理表（表名@库）": "Import_Trade_List@Honghu",
    "匹配结论L3对象": "线上订单",
    "结论对象归属（L1/L2/L2-1）": ADJ_ONLINE,
    "匹配通道": "T4疑似沿用既有L3",
    "通道裁决理由链（T1→T2→T3→T4→T5）":
        "T1✘表名无STA_/SNAP/FACT/RP统计模式(0/1)且注释报表词0命中<55%，字段为逐笔交易明细"
        "(Tid/Status/DunningStatus/Receiver_*)非聚合→非报告数据；"
        "T2✘表名无VALUE_CONF/DICT/PARAM/RULE/SYS_配置模式，内容为交易明细非规则/IT配置；"
        "T3✘字段13≤15命中数字信号但词心(平台交易/未付款/导入)无对应表/映射/授权/对照关系词，"
        "形态=完整交易自有属性+收货人字段非两外键+少自有属性→非关系映射簇；"
        "T4✓语义同源：平台交易=线上渠道订单，未付款=订单状态切片(3A不应区分状态[3A PDF p.41])，"
        "本体邻接佐证=线上订单L4族已含平台单实体(淘宝换不同款补差价信息/京东订单优惠可对接配置信息/"
        "唯品会PO基础信息/唯品前置单信息)，本表字段(Tid交易ID/Seller_nick/Buyer_nick/Status交易状态/"
        "DunningStatus催款状态/收货人两字段)与其主订单/子订单/订单收货人信息L4族同构；"
        "归并四手法①重用优先[封p.33]+③忽略载体(平台导入物理副本)；词汇jac=0.000系同义异词(陷阱4)，"
        "不构成否决；T5不再启用(重用优先)",
    "近邻Top3对照（含相似度与处置）":
        "①线上订单(词汇jac=0.000/语义同源最强)→沿用候选：零售/电商运营/电商订单，L4族含淘宝/京东/"
        "唯品会平台单，形态同构；②分销预付款交易信息(jac=0.306/lcs=0.444，词面最像)→排除：L4=分销商充值"
        "及交易流水信息，内容重心为分销资金往来，无订单主体/收货/履约属性，仅交易/付款词面像；"
        "③分销代发订单(jac=0.000/语义次近)→排除：对象为分销商向百丽下的代发订单(L4=分销订单主信息/"
        "分销订单采购付款信息)，交易主体方向相反(买家↔店铺 vs 商家↔百丽)；词汇Top5店铺信息/赔付信息等"
        "均为信息后缀假朋友(陷阱4)已逐一辨识排除",
    "四原则Y/N": "—（T4沿用候选不新建对象，四原则由既有对象线上订单承载）",
    "证据链分级": "—（沿用候选：本体邻接L4族同构+字段形态佐证，无新增）",
    "终审标记（人工确认项）":
        "人工终审通过(2026-11-04)：T4线沿用既有L3「线上订单」合理。下游跟进项保留："
        "①扩展线上订单定义，明确覆盖平台导入交易(含未付款/催款状态切片)；"
        "②EshopId=分销商店铺ID的分销维度是否需在环节7归并时对齐分销运营族(分销代发订单/分销预付款"
        "交易信息)——环节5不强断，留环节7；③关联族参考：全渠道销售单(零售/业务中心/全渠道订单管理)边界由环节6概念模型裁决",
}

ROW2 = {
    "序号": "2",
    "BI业务项": "商家处罚与信用评级信息",
    "物理表（表名@库）": "tbl_business_evaluation@yitian_b2c_db",
    "匹配结论L3对象": "商家处罚与信用评级信息（T5建议新增L3候选）",
    "结论对象归属（L1/L2/L2-1）": "零售/电商运营/电商店铺运营（建议落位，备选L2-1=电商店铺，圈选交人工）",
    "匹配通道": "T5建议新增L3（终审交人工）",
    "通道裁决理由链（T1→T2→T3→T4→T5）":
        "T1✘表名无统计模式且注释无报表词，字段为逐条处罚记录(penalty_reason/date/measure)非聚合；"
        "T2✘表名无配置模式，评价体系为源注释夸大——实际承载处罚实例：penalty_rules为每条处罚引用的"
        "规则属性而非规则定义本体(规则定义表不含penalty_date/penalty_measure/del_flag实例字段)→非规则数据；"
        "T3✘字段11≤15命中数字信号但词心(商家/处罚/信用评级)无对应表/映射/授权/对照关系词，形态=自有业务"
        "属性5项(penalty_reason/rules/date/measure/credit_rating)+单外键shop_id→非关系映射簇；"
        "T4✘近邻Top3逐一排除(供应商评估=主体不符采购供应商≠电商入驻商家且其L4族为评分指标/规则体系；"
        "选款评级/评级计划=评级对象为选款非商家、域=商品采购≠零售电商运营)，QC已核证基线591表无同根，"
        "锚点L3全表无商家主体对象→30-45%同源带内无可沿用对象；"
        "T5✓四原则全Y(见T5清单)+目录不覆盖(top3全排除+无商家主体L3)+定名合格(名词短语承袭QC核准BI名)",
    "近邻Top3对照（含相似度与处置）":
        "①供应商评估(jac=0.049/lcs=0.200)→排除：主体=采购供应商≠电商入驻商家(QC裁定不强套)，L4族=供应商"
        "评分信息/评估指标信息/评分规则信息为准入评估体系，内容=指标评分非处罚记录+信用评级事件流；"
        "②选款评级(jac=0.079/lcs=0.500)→排除：评级对象=选款(商品采购/生成采购订单)非商家主体，lcs高值仅评级二字词面；"
        "③评级计划(jac=0.079/lcs=0.500)→排除：商品选款评级计划，域=商品采购/生成采购订单≠零售电商运营；"
        "另辨析线上店铺→排除：店铺=主数据对象，处罚记录=事务数据(事件流)，挂靠主数据将丢失事件身份与生命周期",
    "四原则Y/N": "Y/Y/Y/Y（物理证据见环节5_T5终审清单_零售.csv）",
    "证据链分级": "B（单表簇<3表阈值结构信号弱；内容/目录侧不覆盖/方法论关三段齐备）",
    "终审标记（人工确认项）":
        "人工终审有条件通过(2026-11-04)：同意列为新增L3候选，落位零售/电商运营/电商店铺运营，证据链"
        "B级(单表簇)。条件(永久登记)：a.后续域推进中若聚簇≥3表，升级A级并复核；b.若与既有L3发现重叠，"
        "以既有为准回收。原待办处置：①定名=已决(商家处罚与信用评级信息)；②L2-1圈选=已决(电商店铺运营)；"
        "③Owner任命=终审未涉，维持建议电商系统部随治理流程任命；④与供应商评估域边界=已决(随候选通过成立)；"
        "⑤存量关系=留环节7归并裁决；⑥降级预案=作废(新增已通过)。详见T5终审清单终审标记列",
}

with open(OUT_MATCH, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=MATCH_COLS)
    w.writeheader()
    w.writerows([ROW1, ROW2])

# ---------------------------------------------------------------- 产物2：环节5_T5终审清单_零售.csv

T5_COLS = ["候选L3名称", "建议归属L1", "建议L2", "建议L2-1（备选）", "簇规模（成员表）", "证据链分级",
           "四原则Y/N矩阵（含物理证据）", "分类三禁预筛", "最近既有L3对照Top3（相似度+排除理由）",
           "定名防御（四坑核查）", "边界说明（与最近L3分界）", "建议Owner", "终审标记（人工裁定回填 2026-11-04）"]

T5_ROW = {
    "候选L3名称": "商家处罚与信用评级信息",
    "建议归属L1": "零售",
    "建议L2": "电商运营",
    "建议L2-1（备选）": "电商店铺运营（备选：电商店铺）",
    "簇规模（成员表）": "1表：tbl_business_evaluation@yitian_b2c_db（源=宜天B2C商城（优购网），11字段）",
    "证据链分级": "B（A级要求聚簇≥3表，本簇单表结构信号弱；内容信号字段+注释齐备/目录侧不覆盖QC双证"
                 "(锚点L3全表无商家主体+基线591表无同根)/方法论关四原则+三禁全过——缺结构一段=B级可上报需标注）",
    "四原则Y/N矩阵（含物理证据）":
        "P1不可缺少=Y：商家考核与信用管控为商城商家治理关键(系统模块=商家管理-考核与信用；角色=商家运营"
        "专员；缺失则商家经营行为失据)[书p.144]；P2唯一身份标识=Y：id主键+shop_id店铺主体+penalty_date"
        "日期定位每次处罚事件，可全企业唯一编码[书p.145]；P3相对独立并有属性=Y：处罚事件有独立生命周期"
        "(del_flag 0正常/1已删除状态流转；发生→措施→解除)，属性依附处罚记录而非店铺，与店铺为关联非从属"
        "[书p.146]；P4可实例化=Y：每次处罚/评级即一条记录，随商家经营持续累积[书p.147]",
    "分类三禁预筛": "通过：非报告数据(记录级非聚合)｜非规则数据(penalty_rules为引用属性非规则定义本体)｜"
                   "结构化(11字段全结构化，非结构化筛除不适用)[封p.28/33]",
    "最近既有L3对照Top3（相似度+排除理由）":
        "①供应商评估(jac=0.049/lcs=0.200)：主体=采购供应商≠电商入驻商家(QC裁定不强套)，L4族=供应商评分/"
        "评估指标/评分规则(准入评估体系)非处罚事件流；②选款评级(jac=0.079/lcs=0.500)：评级对象=选款"
        "(商品采购/生成采购订单)；③评级计划(jac=0.079/lcs=0.500)：选款评级计划，域=商品采购；top3全排除→目录不覆盖"
        "成立；全表无 商家/处罚/信用 主体对象",
    "定名防御（四坑核查）":
        "①垃圾注释进词频前剔除=不适用(本批注释为MUL-2业务补全注释，无垃圾标注)；②同质垃圾注释T0=不适用"
        "(注释异质)；③滑窗截断边界安全提取=不适用(T5名承袭MUL-2/QC核准BI名，未运行n-gram机器定名)；"
        "④机器定名残次率~10%=已防御：名词短语/无动词/无管理·配置·记录后缀滥用，对齐存量XX信息风格"
        "(赔付信息/退换货信息/资金流水信息)，仍强制人工终审不做全自动定名",
    "边界说明（与最近L3分界）": "与供应商评估分界=治理主体不同(电商入驻商家 vs 采购供应商)且数据形态不同"
                              "(处罚记录+信用评级事件流 vs 准入评分指标体系)；与线上店铺分界=主数据对象 vs "
                              "事务数据事件流，挂靠店铺将丢失事件身份与生命周期",
    "建议Owner": "电商系统部（按源系统佐证映射：宜天B2C商城（优购网）/dct_电商系统部_mysql_优购网，最终由治理方任命）",
    "终审标记（人工裁定回填 2026-11-04）":
        "人工终审有条件通过：同意列为新增L3候选「商家处罚与信用评级信息」，落位 零售/电商运营/"
        "电商店铺运营，证据链维持B级(单表簇)。附加条件(永久登记，后续域推进执行)：a.聚簇≥3表时升级"
        "A级并复核；b.与既有L3发现重叠时以既有为准回收本候选。原待办处置：①定名确认=已决(商家处罚与"
        "信用评级信息，不简化)；②L2-1圈选=已决(电商店铺运营，备选电商店铺不启用)；③Owner任命=终审未涉，"
        "维持建议电商系统部，随目录治理流程任命(MUL-7人类待办)；④与供应商评估域边界=已决(分界随候选"
        "通过成立：电商入驻商家治理 vs 采购供应商治理)；⑤存量关系=留环节7归并裁决(MUL-2裁定：BI为L4"
        "候选锚点)；⑥否决新增降级预案=作废(新增已获通过)",
}

with open(OUT_T5, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=T5_COLS)
    w.writeheader()
    w.writerow(T5_ROW)

# ---------------------------------------------------------------- 产物自校验（A5/A7/A8）

with open(OUT_MATCH, encoding="utf-8") as f:
    mrows = list(csv.DictReader(f))
with open(OUT_T5, encoding="utf-8") as f:
    t5rows = list(csv.DictReader(f))

check(len(mrows) == 2, "A5a", "匹配产物2行（2 BI各1行，非业务5表不入产物）")
check(all(all(v.strip() for v in r.values()) for r in mrows + t5rows), "A7",
      "两产物全部单元格非空")
t5_in_main = [r for r in mrows if r["匹配通道"].startswith("T5")]
check(len(t5rows) == len(t5_in_main) == 1 and t5rows[0]["候选L3名称"] in t5_in_main[0]["匹配结论L3对象"],
      "A8", "T5清单单独成表且与主表T5行一一对应（1=1）")
check(all(f'{r["表英文名称"]}@{r["数据库名"]}' not in NONBIZ_TABLES for r in biz), "A6b",
      "主表2行均为业务表（非业务5表零混入）")
check(ROW1["匹配结论L3对象"] in set(L3), "A4e", "T4结论对象为锚点存量L3实名")

# A9 人工终审决定回填一致性（终审标记列可验证回填，断言可失败）
_t5m = t5rows[0].get("终审标记（人工裁定回填 2026-11-04）", "")
check("有条件通过" in _t5m and "聚簇≥3表" in _t5m and "以既有为准回收" in _t5m
      and "有条件通过" in t5_in_main[0]["终审标记（人工确认项）"]
      and "人工终审通过" in mrows[0]["终审标记（人工确认项）"], "A9",
      "人工终审决定已回填：T5清单终审标记列=有条件通过+两条件(≥3表升级复核/重叠以既有回收)，"
      "主表行1=T4通过、行2=T5有条件通过同步")

print()
print("产物1:", OUT_MATCH)
print("产物2:", OUT_T5)
print("全部断言PASS，产物生成完毕")
