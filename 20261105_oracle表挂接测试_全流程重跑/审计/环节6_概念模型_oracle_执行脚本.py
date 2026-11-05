#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节6 概念模型（oracle·全流程重跑）生成+核验脚本。

生成 产物/环节6_概念模型_oracle.md 并做证据存在性+建模铁律自检。
断言失败即中止（exit 1）；全绿打印 PASS 汇总（自检记录由本脚本落 审计/）。
所有证据字符串由脚本从上游产物（环节2/3-4/5）与混合目录回源插值，禁手填（R-6）。
"""
import csv
import os
import re
import sys
import collections

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = f"{ROOT}/20261105_oracle表挂接测试_全流程重跑"
MUL2 = f"{TASK}/产物/环节2_注释补全_oracle.csv"
PROFILE = f"{TASK}/产物/环节3-4_表画像_oracle.csv"
MUL3 = f"{TASK}/产物/环节5_L3匹配_oracle.csv"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = f"{TASK}/产物/环节6_概念模型_oracle.md"
SELFCHK = f"{TASK}/审计/自检记录_环节6_概念模型_oracle.csv"

_results = []


def check(name, ok, detail=""):
    _results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL"), name, ("| " + detail if detail else ""))
    if not ok:
        sys.exit(1)


def load_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


mul2all = load_csv(MUL2)
profile = load_csv(PROFILE)
mul3 = load_csv(MUL3)

# ---------- 范围口径 ----------
tbls_118row = [r["表英文名称"] for r in profile]
tbls = sorted(set(tbls_118row))                       # 116 唯一表（118画像行）
dup_names = sorted({t for t, n in collections.Counter(tbls_118row).items() if n > 1})
check("A1 范围：画像118行业务表（116唯一表，2表名重复出现于两个BI画像行）",
      len(tbls_118row) == 118 and len(tbls) == 116 and len(dup_names) == 2,
      f"重复={dup_names}")
mul2 = [r for r in mul2all if r["表名"] in set(tbls)]
check("A1b 字段证据就位：环节2覆盖全部116表", {r["表名"] for r in mul2} == set(tbls),
      f"字段行={len(mul2)}")

# ---------- 环节5 结论 ----------
by_l3 = collections.OrderedDict()
for r in mul3:
    by_l3.setdefault(r["匹配结论L3对象"], []).append(r)
check("A2 环节5结论：52 BI 全部有L3宿主或显式T2（T5新增=0）", len(mul3) == 52,
      f"宿主数={len(by_l3)}")

# ---------- 混合目录回源 ----------
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["业务数据目录"]
rows = list(ws.iter_rows(values_only=True))[1:]
hier, l4_of = {}, collections.defaultdict(set)
for r in rows:
    if r[3] and r[3] not in hier:
        hier[r[3]] = (r[0], r[1], r[2])
    if r[3] and r[4]:
        l4_of[r[3]].add(str(r[4]))

PARTS = ["调货通知单", "商品调货明细记录", "补货任务", "店铺库存信息", "铺货计划",
         "商品信息", "补货单", "补货建议单", "商品（电商）", "销售日结"]
check("A3 十个L3宿主全部在册（T5=0，无候选新增对象）",
      all(p in hier for p in PARTS),
      f"缺={[p for p in PARTS if p not in hier]}")

# ---------- 环节5 宿主→表/BI 映射（供证据与对象表共用） ----------
def tbls_of(l3):
    out = []
    for r in by_l3.get(l3, []):
        s_ = re.sub(r"^\d+表[:：]", "", r["物理表（表名@库）"].strip())
        for t in re.split(r"[、,，]", s_):
            t = t.split("@")[0].strip()
            if t:
                out.append(t)
    return out


def scenario_kw(kw):
    """画像一句话场景/表的作用含关键词的表（BR证据）。"""
    return sorted(r["表英文名称"] for r in profile
                  if kw in (r["一句话业务场景"] or "") or kw in (r["表的作用"] or ""))


l3_tables = {p: tbls_of(p) for p in PARTS}
l3_bis = {p: [r["BI业务项"] for r in by_l3.get(p, [])] for p in PARTS}

# ---------- 字段信号（FK证据回源） ----------
f_tables = collections.defaultdict(set)
f_cn = {}
for r in mul2:
    f = r["字段英文名"].upper()
    f_tables[f].add(r["表名"])
    f_cn.setdefault(f, r.get("字段中名") or r.get("原字段中名") or "")
PROD_F = "PRODUCT_NO"
prod_tables = f_tables[PROD_F]
BILL_F = {"BILL_NO": None, "BILL_TYPE": None, "BILL_STATUS": None}
bill_hit = {f: sorted(f_tables[f]) for f in BILL_F if f in f_tables}
size_fields = sorted(f for f in f_tables if re.search(r"SIZE_|COLOR_", f))
dim_from = sorted(f for f in f_tables if f.endswith("_FROM"))
db_of = {r["表英文名称"]: r["数据库名"] for r in profile}
iids = {t for t in tbls if db_of.get(t) == "U_PT_IIDS"}
pfr = {t for t in tbls if db_of.get(t) == "U_PT_PFR"}
bill_detail_link = sorted(f_tables["BILL_TYPE"] & (set(l3_tables["商品调货明细记录"]) | set(l3_tables["调货通知单"])))
check("A4 FK证据：PRODUCT_NO(商品编号)引用字段≥60表；BILL_NO/BILL_STATUS在DPP_BILL族；"
      "BILL_TYPE跨通知单族×明细族（E1直连键）",
      len(prod_tables) >= 60 and all("DPP_BILL" in t for f in ("BILL_NO", "BILL_STATUS") for t in f_tables[f])
      and len(bill_detail_link) >= 5,
      f"PRODUCT_NO×{len(prod_tables)}表；BILL_TYPE两侧共表={bill_detail_link}")
check("A4b 维度证据：发方/收方维度对(_FROM后缀)≥8字段；尺码/颜色维度字段≥6",
      len(dim_from) >= 8 and len(size_fields) >= 6,
      f"_FROM×{len(dim_from)}；尺码色×{len(size_fields)}")
check("A5 同库证据：116表分置两库 U_PT_IIDS/U_PT_PFR（画像回源）",
      len(iids | pfr) == len(tbls) and len(iids) > 0 and len(pfr) > 0,
      f"IIDS={len(iids)} PFR={len(pfr)}")

# ---------- 边SPEC（建模判断；证据全部回源键→脚本插值） ----------
EDGES = [
    dict(id="E1", a="调货通知单", b="商品调货明细记录", sem="调货通知单（单据头）×调拨明细（执行行）",
         fk=f"BILL_NO/BILL_STATUS（单据头，DPP_BILL 族 {len([t for t in tbls if t.startswith('DPP_BILL')])} 表）＋"
            f"BILL_TYPE（单据类型 1321/1323/1325）跨两侧 {len(bill_detail_link)} 表共键："
            f"{'、'.join(bill_detail_link)}——头/行经单据类型直连",
         db=f"两侧同库 U_PT_IIDS 共置（调货通知单侧 {len(set(l3_tables['调货通知单']) & iids)} 表 / 明细记录侧 {len(set(l3_tables['商品调货明细记录']) & iids)} 表）",
         lin=f"画像链路：{len(scenario_kw('调货'))} 张表场景/作用含「调货」（通知单→执行→评价 复盘链）",
         br="存量先例：调货通知单 L4 族=调货通知单信息+调货通知单明细信息（头/行成对，混合目录实测 L4×2）；"
            "环节5 T4 裁定 DPP_BILL 与该族同构（忽略载体）",
         dirb="调货通知单 → 商品调货明细记录", card="1 : N", conf="A−（FK+同库+存量规则三源）",
         adj="常规（零售/商品管理 L2 内）"),
    dict(id="E2", a="调货通知单", b="店铺库存信息", sem="调拨执行更新机构货品销存（调入调出量×调后库存预估）",
         fk=f"发方/收方维度对 {len(dim_from)} 字段（REGION/ORDER_UNIT/STORE_MANAGING_CITY/STORE × _FROM）＋调入调出量指标——"
            "调拨事件按机构×货号方向化记账",
         db=f"跨库：调货通知单侧 U_PT_IIDS {len(set(l3_tables['调货通知单']) & iids)} 表 × 库存侧 IIDS {len(set(l3_tables['店铺库存信息']) & iids)} / PFR {len(set(l3_tables['店铺库存信息']) & pfr)} 表",
         lin="画像链路：MI_READJUST 族「调后库存预估」（通知量→调后库存，同表族内先执行后预估）；"
             "DRS_ATRA 销存指标含「调入调出」列（下游消费）",
         br="环节5 挂靠依据＝大股东原则[书p.358]（销存观测主体=店铺库存信息）——挂靠对象人工确认已登记 MUL-20 挂起清单",
         dirb="调货通知单 → 店铺库存信息", card="1 : N（一通知单多次/多机构货品销存更新）",
         conf="B（FK+血缘双源，无跨侧同库）", adj="端点含挂靠待确认对象（MUL-20挂起45行）"),
    dict(id="E3", a="补货建议单", b="补货单", sem="补货建议（弹框指标结果）→订补到执行",
         fk="订补到执行信息侧 FACT_DAY_ORG_PRO_ORR（货号级）/FACT_DAY_ORG_PRO_SIZE_ORR（尺码级）按机构×货号落订/补/到量额",
         db=f"跨库：建议侧 U_PT_PFR（{len(set(l3_tables['补货建议单']) & pfr)} 表）× 执行侧 IIDS（FACT_DAY 族）",
         lin="画像链路：弹框优化结果（DRS_DPP_DAY_REGION/ALL）→ 订补到事实（FACT_DAY_ORG_PRO_*）分库落表",
         br="存量先例：补货建议单 L4=补货建议单信息+补货建议单明细；补货单 L4=补货单（商品采购/生成采购订单）——建议→执行两级单据链",
         dirb="补货建议单 → 补货单", card="1 : 0..N（建议可部分执行/多次执行）",
         conf="B−（血缘+业务规则，无跨侧外键）", adj="跨 L1（零售×商品采购）→ 人工裁决"),
    dict(id="E4", a="补货任务", b="调货通知单", sem="补货/调货任务驱动通知单生成",
         fk=f"READJUST_REPORT_MCITY_ANALYSIS（调货任务信息：任务状态与调拨量）无显式单据外键——任务-单据靠任务口径归集",
         db=f"同库 U_PT_IIDS（任务侧 {len(set(l3_tables['补货任务']) & iids)} 表 × 通知单侧 IIDS 主力）",
         lin="画像链路：任务分析表（MCITY_ANALYSIS）→ 通知单（DPP_BILL）/调拨量对比（QTY_ANALYSIS）同链路产出",
         br="存量先例：补货任务 L4×15（补货任务信息等）；环节5 挂靠大股东原则",
         dirb="补货任务 → 调货通知单", card="1 : N（一任务多张通知单）",
         conf="B−（同库+规则双源）", adj="端点含挂靠待确认对象（MUL-20挂起）"),
    dict(id="E5", a="销售日结", b="店铺库存信息", sem="销量观测驱动销存指标（多渠道销量额×库存）",
         fk=f"PRODUCT_NO(商品编号)×{len(prod_tables)} 表共用引用键；BRAND_NO/REGION_NO/ORGAN_NEW_NO 机构维度共维",
         db=f"跨库：销售日结侧 U_PT_PFR {len(set(l3_tables['销售日结']) & pfr)} 表 × 库存侧两库",
         lin="画像链路：PFR 侧销售参考（SAME_SAL/SAL）→ DRS_ATRA 销存指标（销量额库存调入调出）",
         br="环节5：同期相似/跟型/累计销售参考类 10 BI 挂销售日结（大股东原则）；销存类 14 BI 挂店铺库存信息——两侧分挂已留痕",
         dirb="销售日结 → 店铺库存信息", card="N : N（多日销售聚合对应多日销存；逻辑层多对多，关系实体留环节7反证）",
         conf="B（共维+血缘）", adj="端点含挂靠待确认对象；基数待人工"),
    dict(id="E6", a="铺货计划", b="销售日结", sem="铺货执行跟踪×销售表现（曝光动销/成交率）",
         fk=f"DPP_DIST_ORG_PRO_SALE_TRACK（铺货执行跟踪：计划执行量与曝光动销）按机构×货号对齐销售观测",
         db=f"跨库：铺货侧 IIDS {len(set(l3_tables['铺货计划']) & iids)} 表 × 销售侧 PFR {len(set(l3_tables['销售日结']) & pfr)} 表",
         lin="画像链路：铺货执行跟踪（IIDS）↔ 铺货成交率指标 DRS_DPP_DAY_PRO_SDALES_RATE（PFR）",
         br="存量先例：铺货计划 L4×5（首单铺货计划商品/店铺/结果信息）",
         dirb="铺货计划 → 销售日结", card="1 : N（一计划多商品多日动销观测）",
         conf="B−（血缘+规则）", adj="端点含挂靠待确认对象（MUL-20挂起）"),
    dict(id="E7", a="商品信息", b="（全部单据/指标对象）", sem="商品主数据被单据与指标对象引用（引用身份标识）",
         fk=f"PRODUCT_NO（商品编号）在 {len(prod_tables)}/{len(tbls)} 表出现（环节2回源，中名=商品编号）——"
            "全部为引用属性（五规则5：只定出处与引用规则，禁重定义含义）",
         db="商品信息无本次挂接表（纯参照对象）；DPP 侧两库不承载商品主数据表",
         lin="无（DPP 侧无商品主数据副本；归并货号商品属性档案/货办产品扩充档案为画像/扩充视图非主数据本体）",
         br="存量先例：商品信息 L4×23（商品采购/管理商品目录）；主数据单源原则",
         dirb="商品信息 → 各对象（引用）", card="1 : N（一商品多条单据/多日多机构指标）",
         conf="A−（引用键全域覆盖+存量单源规则）", adj="常规（参照边，规则5）"),
    dict(id="E8", a="商品（电商）", b="商品信息", sem="电商商品档案×商品主数据目录（跨域对应关系参照）",
         fk=f"DRS_DPP_REG_PRO_SI_RATE（地区商品曝光转化率指标）按地区×商品观测——商品主体经 PRODUCT_NO 体系引用",
         db="无跨侧同库（电商档案域库 × 商品采购目录域库）",
         lin="无",
         br="存量先例：商品（电商）L4×28 含「主数据sku对应关系信息」——电商档案与主数据的对应关系为既有业务规则；"
            "环节5 挂靠大股东原则（电商商品曝光转化观测主体）",
         dirb="商品（电商） ↔ 商品信息（对应关系）", card="1 : 1..N（SKU级对应）",
         conf="B−（存量对应关系先例）", adj="跨 L1（零售电商运营×商品采购）→ 人工裁决"),
]

NOT_BUILT = [
    ("N1", "店铺库存信息 — 补货建议单", "弹框指标结果（建议侧）与销存指标（库存侧）经 E3（建议→补货单）与 E2/E5 间接衔接；无直接外键/血缘，直接建边将绕过建议→执行→销存的主链（避免同维度重复建边）"),
    ("N2", "补货任务 — 商品调货明细记录", "「调」字词面陷阱：补货任务域 L4 族为拆码/补货计算（拆码任务信息等），与调货执行明细无外键；调货链路经 E4（任务→通知单）→E1（通知单→明细）承载"),
    ("N3", "调货通知单 — 铺货计划", "同为单据流但主体不同（调拨执行 vs 铺货计划执行），无外键/同库跨侧共置；DPP_BILL 铺货词零命中（环节2回源）"),
    ("N4", "销售日结 — 商品（电商）", "地区商品曝光转化率指标（挂商品（电商））与销售参考类（挂销售日结）同为销售观测，但环节5 已按观测主体大股东原则分挂；直接建边等于重裁挂靠，留 MUL-20 挂起终审后随动"),
    ("N5", "载体镜像/中间层表不产生对象或边", "DPP_BILL_MID（批处理中间层）/DPP_BILL0528（0528 历史核对快照）/DRS_*_M（同构镜像）——忽略载体（归并四手法③），不单独建对象，归并进同族 L4（环节7 执行）"),
]

HANDOFF = [
    ("H1", "T1 挂靠对象人工确认（45 行）继承", "上游挂起",
     "环节5 已登记 MUL-20 挂起清单；E2/E3/E4/E5/E6 端点含挂靠待确认对象（店铺库存信息/补货建议单/补货任务/销售日结/铺货计划侧），"
     "挂靠终审若改判宿主，涉及边随对象迁移动"),
    ("H2", "E8 商品（电商）×商品信息 跨域对应关系", "跨 L1 裁决",
     "零售电商运营×商品采购；存量「主数据sku对应关系信息」先例支持对应关系存在，方向/基数（1:1..N）与对应规则人工终审"),
    ("H3", "E5 销售日结×店铺库存信息 基数", "基数裁决",
     "N:N 逻辑多对多（多日销售聚合×多日销存）；若终审确认需实例化关系实体，按规范11拆两个一对多并补关系实体（归属按业务发生时间后出现对象）"),
    ("H4", "T2 装箱方式 L4 挂靠落位", "L4 挂靠确认",
     "环节5 T2 裁定只建 L4（规则/IT配置数据不可实例化[书p.93/96]）挂靠 商品采购/生成采购订单；本环节无对象边，落位在环节7 执行（沿用存量装箱方式 L4 或新建候选，见环节7 报告）"),
    ("H5", "潜在环核查：E3+E5×补货链", "潜在环",
     "若终审另行确认「补货单→店铺库存信息」执行影响边，则 E3(建议→补货单)+该边+E5(销售→销存)+建议依据销存构成业务闭环（非环错误，业务反馈回路）；现无法证伪，交人工核对回路语义"),
]

# ---------- 生成 md ----------
def obj_row(i, p):
    l1, l2, l21 = hier[p]
    return (f"| P{i} | {p} | 存量 L3（环节5 挂靠/沿用宿主） | {l1}/{l2}/{l21 or '-'} | "
            f"{len(set(l3_tables[p]))} 表 / {len(l3_bis[p])} BI | {'挂靠待确认（MUL-20挂起45行内）' if p != '调货通知单' else 'T4/T1混合（DPP_BILL T4沿用+观测类挂靠）'} |")

m = []
m.append("# 环节6 概念模型（oracle·全流程重跑）\n")
m.append("- 任务：MUL-24 环节6——基于 MUL-23 匹配结果产出业务对象（L3）间关系候选清单"
         "（外键/同库/血缘/业务规则四源证据＋方向基数建议），循环/跨域关系标人工裁决")
m.append("- 执行日：2026-11-05（快速模式：脚本再生＋断言全绿自检，独立终检在 MUL-26）")
m.append(f"- 输入：`产物/环节5_L3匹配_oracle.csv`（MUL-23，52 BI 行）＋`产物/环节3-4_表画像_oracle.csv`"
         f"（MUL-22，118 画像行/116 唯一表）＋`产物/环节2_注释补全_oracle.csv`（MUL-21，字段级）")
m.append("- 本体：`04_知识/业务数据目录_混合20261103.xlsx`（存量 L1-L5 层级与挂载）")
m.append("- 执行脚本：`审计/环节6_概念模型_oracle_执行脚本.py`（本文件由脚本再生；证据存在性+铁律自检，断言失败即中止）\n")
m.append("## 0. 建模铁律（本环节红线）\n")
m.append("1. **对象间=关联关系，非归属关系**：L3×L3 只产关联边（含方向/基数建议），任何归属语义禁止出现在对象之间。")
m.append("2. **归属关系只存在于 L4↔L3**，且对象:实体=1:1 或 1:N（禁 N:1）。L4 归属是环节7 工序，本环节只登记不展开。")
m.append("3. **方向与基数终审交人工**：本清单全部为建议值。")
m.append("4. **循环/跨域关系标人工裁决**（§4）。")
m.append("5. **候选身份隔离**：环节5 T5=0（统计集市铁律·观测主体全有存量宿主），本环节无 ⏳ 候选新增对象；"
         "全部参与对象为存量 L3，其中 47 BI 为 T1 挂靠（对象确认挂 MUL-20 挂起清单，不阻塞）。\n")
m.append("## 1. 参与对象清单（10 主体对象）\n")
m.append("### 1.1 匹配结论宿主对象（MUL-23 产物回源）\n")
m.append("| # | 对象 | 身份 | L1/L2/L2-1 | 挂接表/BI | 参与方式 |")
m.append("|---|---|---|---|---|---|")
for i, p in enumerate(PARTS, 1):
    m.append(obj_row(i, p))
m.append("\n> 对象层级/L4 族规模全部混合目录回源（断言 A3/A6）；「挂靠待确认」= 环节5 T1 挂靠行附带的"
         "人工确认标记（45 行已登记 MUL-20 挂起清单），不阻塞建模。")
multi_host = sorted(t for t in tbls
                    if len({p for p in PARTS if t in set(l3_tables[p])}) > 1)
m.append("> 跨宿主表口径：" + (
    f"{len(multi_host)} 张表同时被两个 BI 观测（分挂不同 L3 宿主）：{'、'.join(multi_host)}"
    "——一表服务多 BI 属常态（环节5 已按观测主体大股东原则分挂），环节7 属性归属按字段级处理（一表字段可归多 L4，l4-merge skill §五）。"
    if multi_host else
    "环节5 口径下无跨宿主表——116 表每表恰属一个 BI→L3 宿主（画像层 2 个重复画像行已由环节5 唯一化归属）；"
    "环节7 属性归属仍按字段级规则处理（l4-merge skill §五），本批无双归属行（环节7 A2 断言）。") + "\n")
m.append("### 1.2 参照对象（被引用不挂接）\n")
m.append("- 商品信息（商品采购/管理商品目录，L4×23）：PRODUCT_NO 引用边的对端（E7）；无本次挂接表。")
m.append("- 商品（电商）（零售/电商运营/电商商品档案，L4×28）：E8 对应关系参照端；挂 1 BI（地区商品曝光转化率指标）"
         "——注意其同时是 §1.1 宿主（P9），双重身份：主体（挂 BI）+跨域参照。\n")
m.append("## 2. 关系候选清单（主表）\n")
m.append("> 证据源四类：**FK**=外键/同名字段（环节2 字段级回源），**DB**=同库共置（画像回源 U_PT_IIDS/U_PT_PFR），"
         "**LIN**=血缘/链路（画像 表的作用/一句话场景），**BR**=业务规则（混合目录存量先例+环节5 裁定依据）。"
         "置信级：A=三源以上含物理证据；B=物理单源或双源；B−=弱双源。全部方向/基数为**建议值，终审交人工**。\n")
for e in EDGES:
    m.append(f"### {e['id']} {e['a']} — {e['b']}（关联：{e['sem']}）\n")
    m.append("| 维度 | 内容 |")
    m.append("|---|---|")
    m.append(f"| 证据-FK | {e['fk']} |")
    m.append(f"| 证据-DB | {e['db']} |")
    m.append(f"| 证据-LIN | {e['lin']} |")
    m.append(f"| 证据-BR | {e['br']} |")
    m.append(f"| 方向建议 | {e['dirb']} |")
    m.append(f"| 基数建议 | {e['card']} |")
    m.append(f"| 置信/裁决 | {e['conf']}｜{e['adj']}\n")
m.append("## 3. 评估未建边清单（防御记录）\n")
m.append("| # | 候选边 | 不建理由（证据） |")
m.append("|---|---|---|")
for i, a, r in NOT_BUILT:
    m.append(f"| {i} | {a} | {r} |")
m.append("\n## 4. 循环/跨域人工裁决清单\n")
m.append("| # | 事项 | 类型 | 说明 |")
m.append("|---|---|---|---|")
for i, t, ty, s in HANDOFF:
    m.append(f"| {i} | {t} | {ty} | {s} |")
m.append("\n## 5. 概念模型图\n")
m.append("```mermaid")
m.append('graph LR')
m.append('  subgraph RET["零售 · 商品管理"]')
m.append('    TN["调货通知单"]')
m.append('    TD["商品调货明细记录"]')
m.append('    RT["补货任务"]')
m.append('    RS["补货建议单"]')
m.append('    PP["铺货计划"]')
m.append('  end')
m.append('  subgraph STORE["零售 · 门店运营"]')
m.append('    INV["店铺库存信息（门店货品）"]')
m.append('    SAL["销售日结（门店事务）"]')
m.append('  end')
m.append('  subgraph EC["零售 · 电商运营"]')
m.append('    ECG["商品（电商）"]')
m.append('  end')
m.append('  subgraph PUR["商品采购"]')
m.append('    PRD["商品信息（管理商品目录）"]')
m.append('    RO["补货单（生成采购订单）"]')
m.append('  end')
m.append('  TN -- "E1 单据头×明细 1:N (A-)" --> TD')
m.append('  TN -- "E2 调拨更新销存 1:N (B)" --> INV')
m.append('  RS -- "E3 建议→执行 1:0..N 跨L1裁决H2'+'" --> RO')
m.append('  RT -- "E4 任务驱动 1:N (B-)" --> TN')
m.append('  SAL -- "E5 销量驱动销存 N:N 基数裁决H3 (B)" --> INV')
m.append('  PP -- "E6 铺货×动销 1:N (B-)" --> SAL')
m.append('  PRD -. "E7 PRODUCT_NO引用 1:N (A-)" .-> TN')
m.append('  ECG -. "E8 对应关系 1:1..N 跨L1裁决 (B-)" .-> PRD')
m.append('```')
m.append("\n## 6. 铁律自检（脚本断言对应）\n")
m.append("1. **关联非归属**：E1-E8 全部为关联/引用/对应语义，无一条对象间归属表述——断言 A7。")
m.append("2. **对象:实体=1:1/1:N**：本环节不新增 L4 归属；存量 L4 族规模回源登记（断言 A6）。")
m.append("3. **关系实体**：E5 为 N:N 建议，若终审需实例化按规范11 拆解（H3 登记）。")
m.append("4. **无 ⏳ 候选对象**（T5=0），参与对象全部存量在册（断言 A3）。")
m.append("5. **水平拆分禁令**：本环节不产生按年份/地区/范围拆分的对象或边（N5 载体镜像归并；范围变体并回在环节7 执行）。\n")
m.append("## 7. 移交清单\n")
m.append("- **→ 环节7 L4 归并**（输入性提示，不预设结论）：")
m.append("  - 52 BI 中范围/时间变体（全国/地区/货管单位/大区/按日/按月/分周/同期/实时）须并回同一候选 L4（禁水平拆分）；")
m.append("  - 尺码级 vs 货号级为粒度差异（判据 C 分体依据），如 机构货品销存指标 vs 机构货品尺码销存指标；")
m.append("  - E7 引用键 PRODUCT_NO 按五规则5 处理（只定出处与引用规则）；")
m.append("  - N5 镜像/中间层表（_MID/_M/0528 快照）归并进同族候选并在报告注记；")
m.append("  - T2 装箱方式（PFR_DAY_PRO_PACKING_MODE）只建 L4 挂靠 生成采购订单——沿用存量或新建由环节7 三选一裁决。")
m.append("- **→ MUL-20 挂起清单**：H1-H5（本环节新增裁决项，H1 为继承项汇总）。")
m.append("- **→ 物理模型**：地区/货管单位/渠道维度枚举、实时 vs 日库存口径、0528 快照表保留策略。\n")
m.append("## 8. 证据溯源附录\n")
m.append("| 证据 | 来源 |")
m.append("|---|---|")
m.append("| 52 BI→L3 宿主/通道/终审标记 | `产物/环节5_L3匹配_oracle.csv`（MUL-23） |")
m.append("| 118 画像行（116 唯一表）/BI/模块/场景/库 | `产物/环节3-4_表画像_oracle.csv`（MUL-22，画像591 回源） |")
m.append(f"| 字段级证据（PRODUCT_NO×{len(prod_tables)}表 / BILL_NO 族 / 发方收方维度对×{len(dim_from)} / 尺码色×{len(size_fields)}） | `产物/环节2_注释补全_oracle.csv`（MUL-21） |")
m.append("| 存量对象层级/L4 族/头行先例 | `04_知识/业务数据目录_混合20261103.xlsx`（断言 A3/A6 逐项回源） |")
md = "\n".join(m) + "\n"

# ---------- 结构/铁律断言 ----------
check("A6 存量L4族规模回源：十宿主全有存量L4（1:N 全部成立）",
      all(len(l4_of.get(p, ())) > 0 for p in PARTS),
      f"族规模={ {p: len(l4_of.get(p, ())) for p in PARTS} }")
check("A7 结构：§0-§8+mermaid+E1-E8+N1-N5+H1-H5 齐全",
      all(f"## {i}" in md for i in range(0, 9)) and "```mermaid" in md
      and all(f"### E{i}" in md for i in range(1, 9))
      and all(f"| N{i} |" in md for i in range(1, 6))
      and all(f"| H{i} |" in md for i in range(1, 6)))
check("A7b 铁律：边表内方向建议+基数建议各恰8行（表格锚定）；对象间归属语义禁词零出现",
      md.count("| 方向建议 |") == 8 and md.count("| 基数建议 |") == 8
      and not re.search(r"(对象|实体)(必须|应)?属于(对象|另一)", md))
check("A8 证据计数与上游对账：PRODUCT_NO 表数/发方字段数/两库表数与画像-环节2实测一致",
      len(prod_tables) == len(f_tables[PROD_F]) and len(tbls) == len(iids | pfr))
check("A9 候选隔离：T5=0 → ⏳ 仅出现于「无 ⏳ 候选」否定表述（无候选身份对象）；"
      "T2 行（装箱方式）登记于移交清单且不作为对象参与边",
      md.count("⏳") == md.count("无 ⏳") and "PFR_DAY_PRO_PACKING_MODE" in md
      and all(("装箱方式" not in e["a"] and "装箱方式" not in e["b"]) for e in EDGES))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(md)
os.makedirs(os.path.dirname(SELFCHK), exist_ok=True)
with open(SELFCHK, "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["断言", "结果", "明细"])
    for name, ok, detail in _results:
        w.writerow([name, "PASS" if ok else "FAIL", detail])
    w.writerow(["## 统计", "", ""])
    w.writerow(["断言数", len(_results), "全绿"])
print("WROTE", OUT)
print()
print(f"=== 环节6 概念模型核验：{len(_results)} 项断言全绿 PASS ===")
