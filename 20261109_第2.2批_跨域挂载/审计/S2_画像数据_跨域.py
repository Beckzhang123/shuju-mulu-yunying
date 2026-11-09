#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 十列表画像·第2.2批跨域72表 —— 逐表判定数据（人工判定层，字段证据逐表落地）

列顺序与产物一致：表英文名称,表中文名称,所属系统,所属系统的功能模块,所属BI业务项,
表的作用,一句话业务场景,是否非业务表,数据库名,数据源名称

每条记录字段：
  db/table     物理键（与 S0/S1 对账）
  module       所属系统的功能模块
  bi           所属BI业务项（非业务表固定「无（技术实现表）」）
  purpose      表的作用
  scene        一句话业务场景（[主语]在[场景]下[做什么]，用于[价值]）
  nonbiz       True=非业务表
  ev           判定证据元组（≥2 条；非业务判定与业务判定分别记形态与语义证据）
  r21          R-A21 机械分类器输出（原样，不作终裁）
  final        终裁处置（机械一致则同 r21；不一致须在 note 说明）
  anchor       614 L3 锚点（业务项证据来源，不作为本单 L3 判定）
  note         差异/陷阱留痕
"""

ROWS = []


def R(db, table, module, bi, purpose, scene, nonbiz, ev, r21, anchor="", note="", final=None):
    ROWS.append({
        "db": db, "table": table, "module": module, "bi": bi,
        "purpose": purpose, "scene": scene, "nonbiz": nonbiz,
        "ev": tuple(ev), "r21": r21, "final": final or r21,
        "anchor": anchor, "note": note,
    })


# ============================== cms（34 表·零售内容管理系统） ==============================
# 业务项族：展卖活动销售与费用 / 市场费用预算执行情况 / 市场费用项目费用明细 /
#          品牌宣传投放与产出 / 周年庆及多品联动项目费用 / 店铺视觉陈列(VM)市场投入 / 竞品渠道结构覆盖
CMS_BI_ZHANMAI = "展卖活动销售与费用"
CMS_BI_YUSUAN = "市场费用预算执行情况"
CMS_BI_XIANGMU = "市场费用项目费用明细"
CMS_BI_PINXUAN = "品牌宣传投放与产出"
CMS_BI_LIANDONG = "周年庆及多品联动项目费用"
CMS_BI_VM = "店铺视觉陈列(VM)市场投入"
CMS_BI_JINGPIN = "竞品渠道结构覆盖"

R("cms", "anniversary_linkage_annual", "多品联动与周年庆分析", CMS_BI_LIANDONG,
  "按地区、管理城市与渠道级别沉淀周年庆与多品联动项目的年度销售额、渠道数量、市场费用、商场扣费、成本与利润",
  "营销运营专员在年度大促复盘场景下按地区与管理城市汇总多品联动及周年庆的销售额、市场费用与利润，用于核定年度活动投入产出并修正次年立项预算",
  False,
  ("含本期/同期的销售额、市场费用、商场扣费、成本、利润六类度量（current_profit/same_period_expense/all_mall_amt 等）",
   "含地区/管理城市/运营组织/渠道级别四层业务维度与年份月份粒度"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "brand_publicity_city_month", "品牌宣传管理", CMS_BI_PINXUAN,
  "按管理城市逐月汇总销售额与市场费用，并带出上月与上年同期的对比值",
  "品牌管理员在月度品宣投放复核场景下按管理城市比对销售额与市场费用的环比与同比，用于调整区域品宣资源分配",
  False,
  ("sale_amt/market_amt 为销售额与市场费用度量，且带 last_month_*/last_* 三档对比列",
   "维度为品牌部×地区×管理城市×年月，具备多维分析形态"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "brand_publicity_city_year", "品牌宣传管理", CMS_BI_PINXUAN,
  "按管理城市按年汇总品牌部销售额与市场费用，并保留上年同期对比",
  "品牌管理员在年度品宣预算结算场景下归集管理城市全年销售额与市场费用，用于核定区域投放额度的执行率",
  False,
  ("按 years 年份维度汇总 sale_amt/market_amt，属年度口径度量表",
   "含 brand_unit_no/brand_unit_name 经营品牌部主体字段"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "brand_publicity_zone_month", "品牌宣传管理", CMS_BI_PINXUAN,
  "按地区逐月汇总品牌部销售额与市场费用，并带出上月与上年同期对比",
  "营销运营专员在区域品宣月度跟进场景下按地区提取销售额与上月、上年同期市场费用，用于识别投放异常区域",
  False,
  ("zone_no/zone_name 地区维度 + years_month 月度粒度，非技术结构列",
   "sale_amt/last_month_market_amt/last_market_amt 三档费用对比构成分析口径"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "brand_publicity_zone_year", "品牌宣传管理", CMS_BI_PINXUAN,
  "按地区按年汇总品牌部销售额与市场费用（含上年同期）",
  "营销运营专员在区域年度品宣结算场景下汇总地区销售额与市场费用，用于编制下一年度区域品宣费用申请",
  False,
  ("按 years 年度粒度汇总 sale_amt/market_amt 两度量",
   "含 operate_no/operate_name 运营组织归属列，可归集到运营单元"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "brand_publicize_annual", "品牌宣传管理", CMS_BI_PINXUAN,
  "按年份、月份、地区与管理城市记录品牌部本期与同期销售额及市场费用",
  "品牌管理员在品牌宣传立项评审场景下按月份与地区比对本期与同期的销售额和费用，用于测算品牌宣传投入回报",
  False,
  ("current_sales_amount/current_expense 与 same_period_* 构成本期-同期对照度量组",
   "brand_unit_no+organ_no+zone_no+year_no+month_no 五维粒度可做多维下钻"),
  "NORMAL", "零售/门店运营/市场费用信息",
  note="机械分类判 NORMAL（表名无报表/汇总词），记录为年度汇总口径的处置歧义；按 R-A21 与参考件一致口径保留 NORMAL，不阻断",
  final="NORMAL")

R("cms", "exhibit_sell_monthly_efficiency", "展卖分析", CMS_BI_ZHANMAI,
  "按月、地区与渠道级别记录本期与同期的展卖场次、销售额、市场费用与利润额",
  "营销运营专员在展卖活动月度效率评估场景下对比各渠道级别的场次与费用产出，用于决定展卖资源加投或收缩",
  False,
  ("current_activity_number/same_period_activity_number 场次度量 + current_profit 利润度量",
   "channel_level/channel_type 渠道分级与 zone/organ 地区城市维度并存"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "exhibition_sale_detail_zone_month", "展卖分析", CMS_BI_ZHANMAI,
  "按地区逐月记录展卖场次、销售额、市场费用、商场扣费与成本，并给出四项核算后的利润额",
  "营销运营专员在展卖单场成本核算场景下按地区汇总商场扣费与市场费用并校验利润口径，用于核销单场展卖结算",
  False,
  ("profit_amt 的口径注释为销售额-市场费用-商场扣费-成本，构成本量利四要素闭环",
   "mall_cost_amt/cost_amt 商场扣费与成本为外部结算结构化度量，非配置参数"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "exhibition_sale_detail_zone_year", "展卖分析", CMS_BI_ZHANMAI,
  "按地区按年汇总展卖场次、销售额、市场费用、商场扣费、成本与利润额",
  "营销运营专员在展卖年度费用结算场景下按地区归集场次与商场扣费，用于编制展卖年度投入决算",
  False,
  ("按 years 年度粒度保留 times/sale_amt/mall_cost_amt/cost_amt/profit_amt 全套度量",
   "含 brand_unit_no 经营品牌部主体与 operate_no 运营组织归属"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "exhibition_sale_head_city_month", "展卖分析", CMS_BI_ZHANMAI,
  "按管理城市逐月汇总展卖与多品联动项目的S/A/B/C级销额及上月、上年同期对比",
  "品类运营专员在管理城市分级销售月度分析场景下对比S/A/B/C级销额与上年同期，用于定位分级店铺的销售缺口",
  False,
  ("s_sale_amt/a_sale_amt/b_sale_amt/c_sale_amt 为四级销额度量，head_type 枚举区分展卖与多品联动两类活动",
   "managing_city_no+zone_no+years_month 构成城市级月度分析粒度"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "exhibition_sale_head_city_year", "展卖分析", CMS_BI_ZHANMAI,
  "按管理城市按年汇总分级销额与上年同期实绩",
  "品类运营专员在管理城市年度分级销售复盘场景下汇总S/A/B/C级销额，用于制定下一年度分级店铺目标",
  False,
  ("按 years 年度粒度保留四级销额与 last_sale_amt 同期实绩",
   "head_type 枚举把展卖与多品联动两类活动并表统计"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "exhibition_sale_head_zone_month", "展卖分析", CMS_BI_ZHANMAI,
  "按地区逐月汇总展卖与多品联动项目的分级销额及上月、上年同期对比",
  "销售分析专员在区域月度销售分析场景下按地区比对分级销额与上年同期，用于评估区域分级结构的健康度",
  False,
  ("四级销额字段与 last_month_sale_amt/last_sale_amt 构成月度同比环比度量组",
   "zone_no/zone_name 地区维度与 years_month 月度粒度"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "exhibition_sale_head_zone_year", "展卖分析", CMS_BI_ZHANMAI,
  "按地区按年汇总展卖与多品联动项目的分级销额",
  "销售分析专员在区域年度销售总结场景下汇总各地区分级销额，用于支撑区域销售目标的下达",
  False,
  ("按 years 年度粒度汇总四级销额，属年度汇总口径",
   "brand_unit_no+zone_no 双维度可交叉归集"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "expence_details_zone_month", "市场费用管理", CMS_BI_XIANGMU,
  "按地区逐月记录总部主导项目与地区主导项目的实际费用及其合计",
  "营销运营专员在月度费用归集场景下按地区拆分总部主导与地区主导的项目实际费用，用于核对项目费用的分摊口径",
  False,
  ("head_project_expence_amt/zone_project_expence_amt/project_expence_amt 三级项目费用度量，合计口径写明为两者相加",
   "含 brand_unit_no 品牌部与 zone_no 地区双归属维度"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "expence_details_zone_year", "市场费用管理", CMS_BI_XIANGMU,
  "按地区按年记录总部主导与地区主导项目的实际费用及合计",
  "财务专员在年度市场费用决算场景下按地区汇总项目实际费用，用于核销年度立项费用",
  False,
  ("按 years 年度粒度保留三级项目费用度量",
   "项目费用由总部与地区两侧构成，属项目级成本归集而非参数配置"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "expence_progress_city_month", "市场费用管理", CMS_BI_YUSUAN,
  "按管理城市逐月对比市场费用预算与实际发生额，并对比地区销售预算目标与实际销售额",
  "营销运营专员在月度预算执行跟踪场景下按管理城市比对预算费用与实际费用、预算销售目标与实际销售额，用于预警超支城市",
  False,
  ("budget_expence_amt/actual_expence_amt/budget_sale_amt/actual_sale_amt 构成预算-实际双口径度量组",
   "预算与实际分总部、地区两层（head_*/zone_*），可做执行率拆解"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "expence_progress_city_year", "市场费用管理", CMS_BI_YUSUAN,
  "按管理城市按年对比费用预算与实际、销售预算目标与实际销售额",
  "财务专员在年度预算考核场景下按管理城市核算费用与销售目标的完成率，用于核定区域预算执行结果",
  False,
  ("按 years 年度粒度保留预算-实际四组度量",
   "管理城市维度与总部/地区预算分层并存"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "expence_progress_zone_month", "市场费用管理", CMS_BI_YUSUAN,
  "按地区逐月对比总部与地区两侧的预算费用、实际费用及销售目标达成",
  "营销运营专员在区域月度费用进度跟进场景下对比总部与地区的预算与实际，用于调整月度费用释放节奏",
  False,
  ("head_budget_expence_amt/head_actual_expence_amt/zone_budget_expence_amt/zone_actual_expence_amt 四度量",
   "地区维度 + years_month 月度粒度，构成预算执行分析口径"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "expence_progress_zone_year", "市场费用管理", CMS_BI_YUSUAN,
  "按地区按年对比费用预算与实际发生额及销售目标达成",
  "财务专员在区域年度预算复盘场景下归集预算与实际费用的差额，用于编制次年区域预算",
  False,
  ("按 years 年度粒度保留预算/实际对偶度量",
   "含 zone_no/brand_unit_no 双重归属维度"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "expence_summary_city_month", "市场费用管理", CMS_BI_YUSUAN,
  "按管理城市逐月汇总日常费用、立项费用、总部支持费用、地区实际费用及上月、上年同期与预算对比",
  "营销运营专员在月度费用结构分析场景下按管理城市拆解日常与立项费用的占比，用于优化费用结构",
  False,
  ("daily_expence_amt/project_expence_amt/head_expence_amt/zone_expence_amt 四类费用分项 + 总费用合计口径",
   "mom_expence_amt/yoy_expence_amt/budget_expence_amt 构成环比同比预算三档对比"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "expence_summary_city_year", "市场费用管理", CMS_BI_YUSUAN,
  "按管理城市按年汇总日常、立项、总部支持与地区实际费用",
  "财务专员在年度费用结构复盘场景下按管理城市汇总日常与立项费用，用于制定费用管控策略",
  False,
  ("按 years 年度粒度保留四类费用分项与合计口径",
   "含 managing_city_no/zone_no 双维度与预算列"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "expence_summary_zone_month", "市场费用管理", CMS_BI_YUSUAN,
  "按地区逐月汇总日常费用、立项费用、总部支持费用与地区实际费用及同期对比",
  "营销运营专员在区域月度费用汇总场景下按地区提取日常、立项与总部支持费用，用于编制区域费用月报",
  False,
  ("四类费用分项 + expence_amt 合计 + yoy/mom/budget 三档对比",
   "地区维度 + years_month 月度粒度"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "expence_summary_zone_year", "市场费用管理", CMS_BI_YUSUAN,
  "按地区按年汇总日常、立项、总部支持与地区实际费用",
  "财务专员在区域年度费用收口场景下归集各费用科目的全年发生额，用于年度费用审计备查",
  False,
  ("按 years 年度粒度保留四类费用分项与合计",
   "含 brand_unit_no 品牌部与 zone_no 地区双维度"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "linkage_anniv_city_month", "多品联动与周年庆分析", CMS_BI_LIANDONG,
  "按管理城市逐月分别记录多品联动与周年庆的渠道数、销售额、市场费用、商场扣费、成本、利润及两类合计",
  "营销运营专员在管理城市大促月度跟踪场景下对比多品联动与周年庆的投入产出，用于及时调整活动资源配置",
  False,
  ("linkage_*/anniv_*/all_* 三组各含渠道数、销售额、市场费用、商场扣费、成本、利润、项目天数七类度量",
   "利润字段注释写明扣减项（销售额-费用-成本），构成完整本量利结构"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "linkage_anniv_city_year", "多品联动与周年庆分析", CMS_BI_LIANDONG,
  "按管理城市按年记录多品联动与周年庆的全量活动指标与两类合计",
  "营销运营专员在管理城市年度活动复盘场景下汇总两类活动的销售额、费用与利润，用于核定活动年度绩效",
  False,
  ("按 years 年度粒度保留 linkage_*/anniv_*/all_* 三组全套度量",
   "含 brand_unit_no/zone_no/managing_city_no 三层归属维度"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "linkage_anniv_zone_month", "多品联动与周年庆分析", CMS_BI_LIANDONG,
  "按地区逐月记录多品联动与周年庆的渠道数、销售额、费用、扣费、成本与利润",
  "销售分析专员在区域月度活动分析场景下按地区对比两类活动的利润与渠道数，用于评估区域活动效率",
  False,
  ("linkage/anniv/all 三组度量含销售额、市场费用、商场扣费、成本、利润与项目天数",
   "zone_no+zone_name+ years_month 构成地区月度粒度"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "linkage_anniv_zone_year", "多品联动与周年庆分析", CMS_BI_LIANDONG,
  "按地区按年记录多品联动与周年庆的全量活动指标及合计",
  "销售分析专员在区域年度活动总结场景下归集两类活动全年利润，用于支撑区域活动立项",
  False,
  ("按 years 年度粒度保留两类活动全套度量与合计口径",
   "含 brand_unit_no 品牌部与 zone_no 地区双维度"),
  "T1", "零售/门店运营/市场费用项目信息")

R("cms", "market_vm_analysis", "市场VM管理", CMS_BI_VM,
  "按店铺、商场与渠道级别记录费用财年、分摊年月与VM费用金额",
  "营销运营专员在VM费用分摊入账场景下按店铺与商场归集陈列费用，用于核对单店陈列投入",
  False,
  ("cost_amount 费用金额 + fiscal_year 费用财年 + years_month 分摊年月，属分摊事实记录",
   "shop_no/shop_level/mall_no/mall_name 店铺商场实体字段齐全，非技术映射"),
  "NORMAL", "零售/门店运营/市场费用信息")

R("cms", "market_vm_city_month", "市场VM管理", CMS_BI_VM,
  "按管理城市逐月汇总VM总费用、S/A/B/C分级店铺VM费用与各级导入店铺数量，并带上月与上年同期对比",
  "营销运营专员在月度VM投放复盘场景下按管理城市比对分级店铺VM费用与导入店铺数，用于评估陈列资源覆盖率",
  False,
  ("vm_amt/s_vm_amt/a_vm_amt/b_vm_amt/c_vm_amt 五档费用 + vm_store_qty 系列五档店铺数量度量",
   "last_month_*/last_* 构成本月-上月-上年同期三档对比列"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "market_vm_city_year", "市场VM管理", CMS_BI_VM,
  "按管理城市按年汇总VM费用与分级店铺导入数量及上年同期对比",
  "品牌管理员在年度VM预算编制场景下按管理城市汇总陈列费用与导入店铺数，用于核定次年陈列预算",
  False,
  ("按 years 年度粒度保留五档VM费用与五档店铺数量度量",
   "channel_no/channel_name 渠道分级与 managing_city_no 城市维度并存"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "market_vm_efficiency", "市场VM管理", CMS_BI_VM,
  "按月、年份、地区与管理城市记录S/A/B/C分级单店市场投入与整体单店市场投入",
  "品牌管理员在VM单店投入效率评估场景下对比各分级的单店市场投入，用于优化陈列资源的分级投放",
  False,
  ("single_investment 与 class_s/a/b/c_single_investment 构成单店投入的分级度量组",
   "year_no+month_no+zone_no+organ_no 四维粒度为效率分析口径"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "market_vm_zone_month", "市场VM管理", CMS_BI_VM,
  "按地区逐月汇总VM总费用、分级店铺费用与分级导入店铺数量",
  "营销运营专员在区域月度陈列跟进场景下按地区提取VM费用与导入店铺数，用于识别陈列执行滞后区域",
  False,
  ("五档VM费用与五档店铺数量度量齐备，另含上月与上年同期费用列",
   "zone_no/brand_unit_no/channel_no 三组维度可交叉分析"),
  "T1", "零售/门店运营/市场费用信息")

R("cms", "market_vm_zone_year", "市场VM管理", CMS_BI_VM,
  "按地区按年汇总VM总费用、分级店铺费用与分级导入店铺数量（源中文名沿「按月」，字段实为 years 年度维度）",
  "品牌管理员在区域年度陈列结算场景下按地区归集VM费用与导入店铺数，用于年度陈列投入决算",
  False,
  ("字段为 years 年度维度 + 五档VM费用 + 五档店铺数量，实际粒度为按年",
   "zone_no/brand_unit_no/channel_no 三组业务维度齐备"),
  "T1", "零售/门店运营/市场费用信息",
  note="源数据陷阱1：源中文名「市场VM分析-地区按月汇总」与 year 后缀及 years 字段不符，按边界要求保持源中文名不改写，登记观察项 O1")

R("cms", "rival_channel_follow", "竞品与渠道监测", CMS_BI_JINGPIN,
  "按月与管理城市统计百货、购物中心、街铺、奥特莱斯、折扣、其他六类渠道的商场数、录入数与录入占比",
  "品类运营专员在渠道结构月度监测场景下按地区统计各类商场数与录入占比，用于评估渠道覆盖缺口",
  False,
  ("六类渠道各含商场数、录入数、录入占比三列，共 18 个可比对度量 + 全部渠道合计三列",
   "organ_no/zone_no/years_month 构成城市月度粒度，无外键对 ID 形态"),
  "NORMAL", "零售/门店运营/门店竞品信息")

# ============================== ai_label（7 表·AI标签系统） ==============================
NB = "无（技术实现表）"

R("ai_label", "data_batch_relation", "标注数据管理", NB,
  "记录数据条目与标注任务批次、分组、组内序号的对应关系，并以元素个数记载该批次承载的数据条数（关系型映射表，零业务度量）",
  "系统开发人员在标注数据批次编排场景下按数据条目与任务批次建立映射关系，用于支撑标注任务的数据分配与断点续跑",
  True,
  ("字段仅 id/data_record_id/task_id/batch_id/group_id/index_id 六个ID与 element_count/seq 两个计数，属两侧主键+结构序号",
   "无状态流转、无金额、无业务主体名称，delete_token 为通用软删标记"),
  "T2", "信息科技/数据管理/数据资产标签管理",
  note="F1 修（MUL-140 质检）：原终裁 NORMAL 与非业务判定自相矛盾——SKILL §10 非业务列是下游直接过滤（技术表不进挂载），而 NORMAL 定义是「有业务语义、正常走挂接」，同行互斥。按 ADJ-04 关系型配置表改 T2（挂靠不建 L3）"
       "｜【H1 修·原留痕恢复】ADJ-04 关系型配置表形态；R-A19 判非业务表与之一致")

R("ai_label", "line_process_node_instance", "标注产线", "标注产线工序流转记录",
  "记录标注产线各节点实例的运行状态、操作人、轮次、打回与还原流转、机器处理结果及质检人",
  "智能体agent在标注产线运行场景下按策略节点推进数据到下一工序并记录打回与还原，用于保障标注任务按流程闭环交付",
  False,
  ("line_status/activity_status/handle_status 三处状态流转 + operator/check_operator 责任人，具备流转事实语义",
   "return_label/restore_label 系列四个打回还原标记 + round_no 轮次，构成可分析的返工度量"),
  "NORMAL", "信息科技/数据管理/数据资产标签管理",
  note="F4 独立取证（1:1 面逐张依据）：BI「标注产线工序流转记录」与表中文名「产线流程节点实例」形态不同——表是节点实例快照（一行=一次工序到达），BI 指其承载的业务信息单元「工序流转轨迹」（打回/还原/轮次可纵向累计），落 614「信息科技/数据管理」数据资产业务链，非复述表名")

R("ai_label", "organization", "组织与权限", NB,
  "记录标注平台组织单元的名称、类型、创建者与拥有者（无层级字段的账户归属容器）",
  "系统管理员在标注平台账号分组场景下维护组织单元及其拥有者，用于控制标注任务的可见范围",
  True,
  ("字段仅 organization_name/organize_type/create_user_id/owner_user_id 四项，语义为账号归属与所有权",
   "缺少 parent_organ_id/organ_path 等层级字段，不构成组织树实体；无业务度量与状态流转"),
  "T2", "信息科技/安全与风险管理/功能权限控制",
  note="F1 修（MUL-140 质检）：原终裁 NORMAL 与非业务判定矛盾，改 T2。判定理由不变：无 parent/层级字段→非组织树实体，属账号归属容器（权限配置面）而非主数据"
       "｜【H1 修·原留痕恢复】与参考件一致（非业务表）；本席依「无层级字段→非组织树实体」取证，非仅凭表名")

R("ai_label", "produce_activity_node", "标注产线", NB,
  "定义标注产线生产活动节点的编码、描述、创建组织与单次领取上限（工序模板配置）",
  "系统管理员在配置标注产线工序场景下维护活动节点编码与领取上限，用于控制各工序的派单规模",
  True,
  ("字段为 produce_activity_node_code/desc 两项定义型字段 + fetch_upper_limit 上限参数 + delete_token，属模板/范围配置",
   "无实例状态、无操作人流水、无时间戳流转，仅定义不承载执行事实"),
  "T2", "信息科技/数据管理/数据资产标签管理",
  note="F7 补留痕＋F1 修（MUL-140 质检）：工序模板定义属配置面，原终裁 NORMAL 与非业务判定矛盾，改 T2；原留痕为空即生成时未察觉矛盾")

R("ai_label", "strategy_node_instance", "标注产线", "标注策略节点执行记录",
  "记录策略节点实例所属任务与批次、活动状态、操作人与操作类型、责任组织与责任人及失效标识",
  "智能体agent在策略节点执行场景下记录活动状态与责任组织的变更，用于追溯标注任务的状态责任归属",
  False,
  ("duty_organize_id/duty_operator 责任归属 + operation 操作 + activity_status 状态，构成责任与流转事实",
   "task_id/batch_id/activity_process_id 三键关联任务、批次与活动实例，字段形态为执行记录而非定义",
   "与 produce_activity_node 的定义/实例之别构成同库口径分层"),
  "NORMAL", "信息科技/数据管理/数据资产标签管理",
  note="F4 独立取证（1:1 面逐张依据）：BI「标注策略节点执行记录」取 duty_organize_id/duty_operator 责任归属 + operation 操作语义，落「谁对哪条数据做了何种策略动作」的信息单元；表名仅标对象（策略实例），BI 标的是执行责任事实，二者非同一表述")

R("ai_label", "user", "用户中心", NB,
  "记录标注平台账号的用户名、密码、昵称、最后登录时间与第三方登录来源",
  "系统管理员在标注平台账号开通与清退场景下维护账号与登录凭据，用于保障账号访问安全",
  True,
  ("含 password 登录凭据字段与 login_time 会话时间，属权限账户/凭据表",
   "source_id 为第三方登录的用户ID，字段集为身份认证面，无业务度量"),
  "T2", "信息科技/安全与风险管理/身份安全控制",
  note="F7 补留痕＋F1 修（MUL-140 质检）：权限账户/凭据表属配置面，原终裁 NORMAL 与非业务判定矛盾，改 T2")

R("ai_label", "user_organization_relation", "组织与权限", NB,
  "记录用户与组织、角色的对应关系及各组织下的最后登录时间",
  "系统管理员在调整标注人员归属场景下维护用户与组织的角色关系，用于支撑任务分派的权限校验",
  True,
  ("字段为 user_id/organize_id 两侧外键 + role_name 角色名 + delete_token，属纯关联形态",
   "仅带 login_time 审计列，无业务度量、无业务主体名称"),
  "T2", "信息科技/安全与风险管理/功能权限控制",
  note="F1 修（MUL-140 质检）：两侧外键纯关联＝ADJ-04 关系型配置表，原终裁 NORMAL 与非业务判定矛盾，改 T2"
       "｜【H1 修·原留痕恢复】ADJ-04 关系型配置表形态")

R("etcloud", "ivat_collect_batch", "电子底账采集", "电子底账数据采集执行",
  "记录电子底账采集批次的购方信用代码、采集类型、税款所属期、认证状态、采集状态与采集结果数量",
  "财务专员在进项发票数据归集场景下按批次跟踪电子底账采集状态与成功数量，用于保障申报期的数据完整",
  False,
  ("collect_type/req_tax_period/req_auth_status 为税务业务参数，collect_status 为采集状态流转",
   "result_count/sucess_count 为采集结果与实际成功两类度量，可算成功率"),
  "NORMAL", "财务管理/税务管理/进项发票信息",
  note="F4 独立取证（1:1 面逐张依据）：BI「电子底账数据采集执行」取 collect_type/req_tax_period/req_auth_status（采集口径参数）＋result_count/sucess_count（采集效果）之组合，落「一次采集执行的达标情况」；表名「电子底账采集任务处理批次表」是载体名，BI 是信息内容名")

R("etcloud", "sb_mb_dq_r", "申报模板管理", NB,
  "记录申报模板与省份地区的启用对应关系（仅关系主键、模板主键、地区代码与租户，零度量）",
  "系统管理员在配置申报模板适用范围场景下维护模板与省份地区的对应关系，用于限定各地可申报的模板",
  True,
  ("字段为 ruuid/mbuuid/sfdq_dm 三键 + tenant_id，属两侧主键对 ID 的关联形态",
   "无度量、无状态流转、无生效时间，仅表达模板与地区的归属关系"),
  "T2", "财务管理/税务管理/税务申报信息",
  note="F1/F5 修（MUL-140 质检）：三键关系型配置，原终裁 NORMAL 与非业务判定矛盾，改 T2；与同族 sb_org_mb_r 同步修正。F5 所述「后两表保留机械 T2」为事实错，两表机械类原均为 NORMAL"
       "｜【H1 修·原留痕恢复】与同族 sb_org_mb_r（机构↔模板）口径统一为关系型配置表")

R("etcloud", "sb_mbkpz", "申报模板管理", "税务申报模板库",
  "记录申报模板的申报种类、适用对象、所属税种、模板版本、报文与模板路径、有效期与启用状态",
  "财务专员在维护纳税申报口径场景下登记各税种的申报模板及适用对象与有效期，用于支撑申报期的模板选用",
  False,
  ("sbzl_dm/zsxm_dm/sydx/yxqq/yxqz 构成申报种类、税种、适用对象、有效期四类业务维度",
   "mbmc 模板名称与 qyzt 启用状态使模板本身可被检索与分析，非键值参数表",
   "impl/bwmb/path 三项技术列并存但不改变主键语义为业务模板"),
  "T2", "财务管理/税务管理/税务申报信息",
  note="R-A21 机械判 T2（配置类）与字段实测一致：业务模板库而非技术表，按 T2 挂靠处置保留")

R("etcloud", "sb_org_mb_r", "申报模板管理", NB,
  "记录机构与申报模板、省份地区的启用关系及附列资料禁用代码（关系型配置表）",
  "系统管理员在为机构开通申报模板场景下维护机构与模板、地区的启用关系和附列资料禁用项，用于控制各机构的申报范围",
  True,
  ("字段为 org_id/mbuuid/sfdq_dm 三侧主键 + flzljylist 禁用代码串 + state，属关系型配置",
   "零度量、无时间维度业务列（仅 create/update 审计），不承载申报业务事实"),
  "T2", "财务管理/税务管理/税务申报信息",
  note="F1/F5 修（MUL-140 质检）：按 R-A7/ADJ-04 关系型配置表判非业务成立（与参考件「业务表」差异 D2 保留），终裁类由 NORMAL 改 T2 以与判定一致；原自述「保留机械 T2」为事实错，本表机械类实为 NORMAL"
       "｜【H1 修·原留痕恢复】与参考件「业务表」不一致（差异 D2），本席按 R-A7/ADJ-04 关系型配置表口径判非业务并统一同族 sb_mb_dq_r")

R("etcloud", "sms", "申报RPA", NB,
  "记录申报RPA接收短信的发送方、接收方、短信内容与接收时间（消息接收日志表）",
  "系统管理员在排查申报RPA验证码接收异常场景下查询短信接收记录，用于定位短信通道故障",
  True,
  ("字段仅 Sender/Receiver/SMSContent/ReceiveTime 四项，形态为消息收发日志",
   "无业务主体、无金额、无状态流转，时间列仅作日志时间戳"),
  "EXCLUDE", "财务管理/税务管理/税务申报信息",
  note="F7 补留痕＋F1 修（MUL-140 质检）：证据已写明「消息收发日志」，与 NORMAL 自相矛盾；按 R-A21 日志类改 EXCLUDE")

R("etcloud", "sys_check_rule", "系统配置", NB,
  "记录系统检查规则的规则编码、名称、接口实现类、模板编码与默认参数（技术规则配置）",
  "系统开发人员在新增系统检查项场景下维护规则编码与接口实现配置，用于扩展申报前的数据校验",
  True,
  ("default_interface_impl/impl 接口实现类 + default_template/default_param 模板与默认参数，属技术配置键",
   "rule_name 的示例值为「http 端口检测」，语义为系统自检规则而非业务校验口径"),
  "T2", "信息科技/IT产品构建和管理/应用管理",
  note="R-A21 机械 T2 成立（配置类），与判定「非业务表」并行不矛盾：T2 处置挂靠而表本身为技术配置")

R("etcloud", "sys_organization", "机构管理", "纳税主体机构信息",
  "记录纳税机构的层级编码、机构编码与名称、开票标识、销方ID、联系方式及管理平台同步状态",
  "财务专员在维护纳税申报机构档案场景下登记机构层级、开票标识与销方信息，用于确定各机构的申报主体资格",
  False,
  ("parent_org_id+tree_level_code 构成机构层级树实体，org_code/org_name 为主数据标识",
   "invoice_flag 开票标识 + sale_id 销方ID + org_phone/org_email/org_address 为纳税主体业务属性"),
  "T2", "财务管理/财务主数据/财务公司信息",
  note="与参考件「非业务表」不一致（差异 D1）：本席依 §4.3 条4「组织主数据（组织树实体）」与开票/销方业务属性翻判为业务表")

R("etcloud", "sys_region_department", "机构管理", NB,
  "记录部门编码与区域城市编码的对应关系（仅双编码与自动顺排参数，零度量）",
  "系统管理员在调整申报归属场景下维护部门与区域城市的对应关系，用于支撑按区域汇总申报数据",
  True,
  ("字段仅 department_no/region_no 双编码 + auto_id 顺排参数 + tenant_id，属纯关联形态",
   "零度量、无状态流转、无业务主体名称"),
  "T2", "财务管理/税务管理/税务申报信息",
  note="ADJ-04 关系型配置表形态，与同族 sb_mb_dq_r 口径统一；R-A21 机械命中 ^SYS_ 前缀判 T2（配置类挂靠），与判定非业务表并行不矛盾（T2=挂靠不建 L3）")

R("etcloud", "sys_server_sync_batch", "同步任务管理", NB,
  "记录税控设备同步批次的同步类型、请求量、已同步量、起止时间与同步状态（任务执行跟踪表）",
  "系统管理员在排查税控设备同步失败场景下查询批次同步量与状态，用于定位同步中断的节点",
  True,
  ("sync_type/sync_state 为同步任务枚举 + request_num/sync_num 为任务进度计数，属任务跟踪度量而非业务度量",
   "start_time/end_time 为批次调度时间；create_user 列的中名误写为「创建时间」，字段形态自证为任务审计列"),
  "T2", "信息科技/运维管理/应用系统",
  note="源数据陷阱：create_user 的字段中名为「创建时间」，与英文名不符；按英文字段与同族列判为创建人审计列；R-A21 机械命中 ^SYS_ 前缀判 T2（配置类挂靠）")


# ============================== ias（2 表·IAS系统 商品系统部） ==============================
R("ias", "bs_ai_document_image", "文档智能识别", NB,
  "记录待提取属性文档的图片编号、图片地址、页码与标签属性提取状态（资源表 + 处理状态列）",
  "系统开发人员在排查文档属性提取失败场景下按提取状态查询图片资源，用于重跑失败的识别任务",
  True,
  ("字段为 document_no/image_no/image_url/page_no 四项资源定位 + image_status/extract_status 两项处理状态，属资源与状态跟踪",
   "image_url 为存储地址、page_no 为页序，无业务维度、无金额、无业务主体名称"),
  "EXCLUDE", "商品采购/管理商品目录/商品信息",
  note="F7 补留痕＋F1 修（MUL-140 质检）：证据为「资源定位＋处理状态」、无业务主体，与 NORMAL 矛盾；按 R-A21 资源/附件类改 EXCLUDE")

R("ias", "bs_pro_keyword_seg_rel", "商品属性提取", "搜索词商品属性关联",
  "按自然周记录搜索关键词与商品编码、属性编码、属性名称、属性值编码与属性值的分词关联结果",
  "商品数据管理员在分析搜索词与商品属性匹配场景下按周查看关键词对应的属性值，用于优化商品属性填写与标题命中",
  False,
  ("search_keyword + product_no + attr_no/attr_name + attr_value_code/attr_value_name 构成商品属性业务语义链",
   "period_sdate 为自然周业务时间粒度，属性值编码为百丽商品属性体系的受控值"),
  "NORMAL", "商品采购/管理商品目录/商品信息",
  note="F4 独立取证（1:1 面逐张依据）：BI「搜索词商品属性关联」取 search_keyword×attr_value_name 的语义关联（搜索词→商品属性值映射），落 614「商品采购/管理商品目录」商品信息属性面；表名标的是分词关系形态，BI 标的是被关联的业务语义（搜索意图与商品属性的对应）")

R("lemai_db", "tbl_lemai_copywriting_export", "文案生成", NB,
  "记录文案导出的业务批次号、工号与导出时间（导出操作日志表）",
  "系统管理员在核查文案素材外发场景下按业务批次与工号查询导出记录，用于追溯数据外流",
  True,
  ("字段仅 biz_code/employee_no/create_user/create_time + tenant_id，形态为导出操作留痕",
   "业务批次号为操作对象而非业务主体实体，无金额、无状态流转"),
  "EXCLUDE", "信息科技/数据管理/数据资产信息管理",
  note="R-A21 机械判 EXCLUDE（_export 日志），与字段实测一致")

R("lemai_db", "tbl_lemai_detail_task_label", "文案生成", NB,
  "记录文案任务明细的标签项与标签值（键值型标签明细，零度量）",
  "系统管理员在配置文案生成任务的标签场景下维护标签项与取值，用于控制文案生成的风格参数",
  True,
  ("字段为 detail_task_id 外键 + label_item/label_value 键值对，属 EAV 键值明细形态",
   "无业务度量、无业务主体名称，仅以标签键值挂接任务明细"),
  "T2", "零售/电商运营/商品营销素材",
  note="F1 修（MUL-140 质检）：EAV 键值配置，原终裁 NORMAL 与非业务判定矛盾，改 T2；与参考件非业务判定一致面不变"
       "｜【H1 修·原留痕恢复】参考件判非业务表一致；形态为键值明细而非业务事实")

R("lemai_db", "tbl_lemai_history_point_data", "文案生成", "营销文案生成素材",
  "记录用户复制的历史文案内容及其子批次号（长文本素材沉淀表）",
  "电商运营专员在撰写营销文案场景下复用历史文案素材并沉淀新内容，用于提升文案产出效率",
  False,
  ("content 为自由长文本业务内容（文案正文），是核心业务语料而非配置项",
   "sub_biz_code 子批次号可回溯文案生成链路，内容可直接用于营销素材复用分析"),
  "EXCLUDE", "零售/电商运营/商品营销素材",
  note="R-A21 机械判 EXCLUDE（history 命中日志规则）与 R-A19 业务表冲突：按 R-A34 仲裁「EXCLUDE 但业务表→NORMAL」终裁改 NORMAL，故 final=NORMAL",
  final="NORMAL")

# ============================== retail_pgs（3 表·零售商品练货系统） ==============================
R("retail_pgs", "assignment_info", "练货任务管理", "门店过款派单执行",
  "记录过款任务的发布状态、起止日期、过款类型、商品数量、轮次、循环类型、催办天数与任务来源",
  "店铺店长在组织门店练货过款场景下下发过款任务并设定轮次与催办天数，用于督促店员按期完成商品过款",
  False,
  ("status/good_type/cycle_type/source_type 四组业务枚举 + good_num/round/delay_days 三处任务度量",
   "start_date/end_date/task_date 任务时间窗 + all_shops_in_area_flag 片区范围，构成任务实体而非配置"),
  "NORMAL", "零售/门店运营/练货信息",
  note="F4 修（MUL-140 质检）：BI 原「练货过款任务派发」与表中文名相似度 0.62，改为「门店过款派单执行」——取 status（未发布/已发布/已作废）、round（轮次）、delay_days（催办）、all_shops_in_area_flag（片区范围）、source_type（人工发起/AI推荐）之语义，落在「门店派单执行过程」而非复述表名")

R("retail_pgs", "dictionary", "系统配置", NB,
  "记录通用键值字典的编码、键、值、生效标识与控件形态（技术字典表）",
  "系统管理员在维护练货系统表单选项场景下增改键值字典项，用于支撑各业务表单的下拉选项配置",
  True,
  ("字段为 code/name/dictionary_key/dictionary_value/status 五元组，属通用键值字典形态",
   "text_flag 取值为「文本框/下拉框」，为前端控件渲染配置；personalization 为个性化内容参数，均非业务维度"),
  "T2", "信息科技/IT产品构建和管理/产品任务管理",
  note="与参考件「业务表」不一致（差异 D3）：本席依 §4.2「code+name+sort 无业务语义→技术字典」与 text_flag 控件形态判非业务；R-A21 机械 T2 保留作处置类")

R("retail_pgs", "practice_good_record_report", "练货测评", "店员练货掌握度评价",
  "记录练货测评的维度键与维度值、提及标识、测评文本及测评来源",
  "培训管理员在汇总练货测评结果场景下按维度查看店员提及情况与测评文本，用于评估练货掌握程度",
  False,
  ("存档①级字段实测：dimension_key/dimension_value + exist_flag 提及标识 + text 测评文本 构成测评结果明细三要素",
   "存档①级字段实测：assessment_source 枚举「钉钉/斑头雁」为测评渠道，record_id 关练货主记录，属结果事实而非汇总报表；全 14 唯一键无任何汇总/统计/度量列"),
  "T1", "零售/门店运营/练货信息",
  note="R-A21 机械命中 report→T1；字段实测为测评明细事实（无任何汇总/统计列），且 614 在册「零售/门店运营/练货信息」可承接，故按 R-A21 实测重判改 NORMAL，登记观察项 O2"
       "｜F4 修（MUL-140 质检）：BI 原「练货测评结果」与表中文名相似度 0.73 近于机械重写，改为「店员练货掌握度评价」——取字段 dimension_key/dimension_value（测评维度）、exist_flag（提及标识）、text（测评文本）、assessment_source（钉钉/斑头雁渠道）之语义，落在「店员练货掌握程度」这一业务信息单元，而非复述表名"
       "｜H1 修（MUL-158 质检）：fb8f1f3 曾将此行终裁由 NORMAL 静默改回 T1 —— 与本行「判定证据1/2」自相矛盾（证据原文即写「构成测评结果明细三要素」「属结果事实而非汇总报表」，明确否定报告数据属性），且与本批同病理（英文 report 机械命中）的 tbl_jd_penalty_report 终裁 NORMAL 口径分裂；本轮无任何新证据足以推翻 O2，故恢复 O2 结论 NORMAL，并恢复被 F4 整段覆盖的原留痕。"
       "【字段证据来源订正】本表本批字段清单未采集（S1 表级占位 2 行，已按 R-A29 转暂缓清单「字段清单未采集」），本行字段实测取自 输入/参考_第二批切片_S1存档.csv（存档①级，32 行/14 唯一键：id、record_id、dimension_key、dimension_value、exist_flag、sort_num、text、assessment_source ＋ 6 个 create/update 审计列），全表无任何汇总列、统计口径与度量列，故非报告数据（T1 不成立）。",
  final="NORMAL")

R("rpa_db", "tbl_jd_penalty_report", "平台数据采集", "平台违约赔付单",
  "采集京东店铺违约单的违约单号、订单号、违规程度与原因、赔付方式与金额、开单与申诉截止日期及违约单状态",
  "电商运营专员在处置平台违约场景下按店铺核对违约原因与赔付金额并跟踪申诉截止日，用于降低违规损失",
  False,
  ("penalty_id 违约单号 + order_id 订单号 + penalty_amount 违约金额 + appeal_end_time 申诉截止，构成标准单据主表要素",
   "penalty_level/penalty_reason/compensate_way 为违规定性与赔付方式业务枚举，jd_status 为单据状态流转"),
  "T1", "零售/电商运营/赔付信息",
  note="R-A21 机械命中英文 report→T1（表名直觉陷阱）；字段实测为标准单据主表且 614 在册「零售/电商运营/赔付信息」可承接，按 R-A21 实测重判改 NORMAL，登记观察项 O2",
  final="NORMAL")

R("rpa_db", "tbl_pdd_reviews", "平台数据采集", "平台买家评价内容",
  "采集拼多多订单评价内容、商品标题与颜色尺码、买家昵称、商家回复与追评内容及评价图片",
  "售后客服在跟进平台评价场景下查看买家评价与追评内容并记录商家回复，用于处理差评与售后安抚",
  False,
  ("review_content/add_review_content/seller_reply_Content 三处自由长文本，构成评价内容主体",
   "item_color/item_size 为商品颜色尺码业务维度 + buyer_nickname 评价主体，可按商品维度做口碑分析"),
  "NORMAL", "零售/电商运营/投诉单",
  note="F4 独立取证（1:1 面逐张依据）：BI「平台买家评价内容」取 review_content/add_review_content/seller_reply_Content 三段自由文本的语料属性，落「消费者口碑」信息单元（可做情感与卖点分析）；与表名「评价管理」的运营动作名不同层")

R("rpa_db", "tbl_rpa_processing_result", "采集任务管理", NB,
  "记录RPA数据拉取的表名标识、完成时间与数据更新时间（采集任务结果跟踪表）",
  "系统管理员在核查采集任务完成情况场景下按表名查询拉取完成时间，用于判断采集链路是否中断",
  True,
  ("字段仅 table_name/仓库名称标识 + finish_time/update_time/create_time 三个时间戳，属任务结果标记",
   "无业务主体、无金额、无状态枚举，是采集调度链路的执行留痕"),
  "EXCLUDE", "信息科技/运维管理/应用系统",
  note="F7 补留痕＋F1 修（MUL-140 质检）：调度链路执行留痕（表名标识＋三时间戳），与 NORMAL 矛盾；按 R-A21 日志/执行跟踪类改 EXCLUDE")

R("rpa_db", "tbl_tm_pxi_item_list", "平台数据采集", "商品体验分与问题订单监测",
  "采集淘宝店铺商品的问题订单数、成交订单数、商品体验分与排名及店铺来源层级",
  "电商运营专员在监测店铺体验分场景下按商品查看问题订单数与体验分排名，用于定位需要优先改善的商品",
  False,
  ("problem_val/trading_val/pxi_score/pxi_rank 四项可比对度量，支持按商品排名与问题订单占比分析",
   "item_id/item_title 商品主体 + platform_shop_name/order_source_no/erp_name 店铺来源维度"),
  "NORMAL", "零售/电商运营/商品（电商）",
  note="F4 独立取证（1:1 面逐张依据）：BI「商品体验分与问题订单监测」取 pxi_score/pxi_rank/problem_val/trading_val 四度量合成的「体验健康度」指标单元；表名是采集清单名（店铺商品列表），BI 是可监测的指标体系名")

R("scs_cpp", "biz_project_oaprocess_main", "工程采购流程", "工程项目付款流程",
  "记录工程项目OA流程的发起单号与时间、审核状态与通过时间、付款状态与付款流程单号及付款方式",
  "采购专员在推进工程项目付款场景下按流程单跟踪审核与付款状态，用于保证工程款项按审批流程支付",
  False,
  ("request_no/oa_process_no/oa_pay_workflow_no 三处单号 + approval_time/pay_time 时间戳 + doc_status/pay_status 双状态流转",
   "oa_payment_methods 付款方式 + pay_status 枚举「未付款/已付款/付款终止」，构成标准审批付款单据"),
  "NORMAL", "商品采购/工程项目采购/工程项目结算",
  note="F4 独立取证（1:1 面逐张依据）：BI「工程项目付款流程」取 doc_status→approval_time→pay_status→pay_time 的状态推进链（审批到付款闭环）；表名「OA流程单主表」是单据载体，BI 指其承载的付款履约流程信息")

R("scs_cpp", "biz_project_plan", "工程采购执行", "工程实施节点跟踪",
  "记录工程项目各阶段与内容的计划及实际起止日期、责任人、计划状态与任务中心状态",
  "采购专员在跟踪工程项目进度场景下比对计划与实际起止日期并登记延期说明，用于管控工程交付节点",
  False,
  ("plan_start_date/plan_end_date 与 actual_start_date/actual_end_date 构成计划-实际双口径进度度量",
   "project_stage_code/project_content_code 阶段与内容编码 + duty_user 责任人 + status 状态枚举，属进度事实"),
  "NORMAL", "商品采购/工程项目采购/工程项目设计与执行",
  note="F4 修（MUL-140 质检）：BI 原「工程项目进度计划」与表中文名相似度 0.62，改为「工程实施节点跟踪」——取 plan_*/actual_* 起止日期对（计划-实际双口径）、project_stage_code（阶段）、duty_user（责任人）、task_status（钉钉状态）之语义，落在「实施节点履约跟踪」而非复述表名")

R("scs_cpp", "cpp_dict", "系统配置", NB,
  "记录通用编码字典的父编码类型、父编码、编码、名称、别名、自定义列与字典类型（技术字典表）",
  "系统管理员在维护工程项目单据选项场景下增改编码字典项，用于支撑各业务流程的编码引用",
  True,
  ("字段为 parent_code_type/parent_code/code/name 编码树五元组 + udf1/udf2 通用自定义列，属通用编码字典",
   "type 取值为「1:系统 0:普通」，自证为字典基础设施；udf 自定义列无固定业务维度语义"),
  "T2", "商品采购/工程项目采购/工程项目采购订单",
  note="与参考件「业务表」不一致（差异 D3 同族）：通用 code/name/udf 字典按 §4.2 判技术字典；R-A21 机械 T2 保留")

R("scs_cpp", "nc_org_orgs", "工程项目主数据", "工程责任主体",
  "记录NC系统中项目组织的编码与名称名录，供工程项目责任主体引用",
  "采购专员在登记工程项目责任主体场景下选择NC项目组织，用于归集工程项目的执行责任",
  False,
  ("code/name 为项目组织主数据标识，属外部 ERP（NC）下发的主数据名录形态",
   "该名录被 biz_project_plan.duty_user 等项目单据引用为责任主体，具备业务归集作用"),
  "NORMAL", "商品采购/工程项目采购/工程项目需求",
  note="与参考件「非业务表」不一致（差异 D4）：依 §4.3 条4 组织主数据与 §4.3 条8 主数据下发口径判业务表；字段仅 5 列故按最小语义判为「名录」不脑补层级；F4 修（MUL-140 质检）：BI 原「项目组织名录」与表中文名相似度 0.57，改为「工程责任主体」——取该名录被 biz_project_plan.duty_user 等单据引用为责任归集主体之语义，落在「责任主体」业务信息单元而非复述表名")

R("scs_qms", "scmp_dict", "系统配置", NB,
  "记录供应商质量管理系统通用编码字典的父编码、编码、名称、数据类型、字典类型与状态（技术字典表）",
  "系统管理员在维护质检单据选项场景下增改编码字典项，用于支撑质检流程的编码引用",
  True,
  ("字段为 parent_code/code/name/code_type 编码字典四元组 + order_no 排序，属通用编码字典",
   "type 取值为「1:系统 0:普通」，code_type_name 为数据类型中文说明，均无固定业务维度语义"),
  "T2", "生产制造/品质控制/来料检验",
  note="与参考件「业务表」不一致（差异 D3 同族）：判技术字典；R-A21 机械 T2 保留")

R("scs_ssp", "ssp_dict", "系统配置", NB,
  "记录供应商管理系统通用编码字典的父编码、编码、名称、数据类型与字典类型（技术字典表，含删除标识）",
  "系统管理员在维护供应商单据选项场景下增改编码字典项，用于支撑供应商流程的编码引用",
  True,
  ("字段为 parent_code/code/name/code_type 编码字典四元组 + del_flag 软删，属通用编码字典",
   "type 取值为「1:系统 0:普通」，无固定业务维度语义，属字典基础设施"),
  "T2", "生产制造/生产采购管理/成品采购订单",
  note="与参考件「业务表」不一致（差异 D3 同族）：判技术字典；R-A21 机械 T2 保留")

# ============================== shop_ms_se（4 表·零售FAS公共库） ==============================
R("shop_ms_se", "base_dict_list", "基础数据管理", NB,
  "记录字典编码、字典属性名称与属性值（键值型字典关联，零度量）",
  "系统管理员在配置公共基础字典场景下维护字典属性与取值，用于统一各业务模块的字典口径",
  True,
  ("字段为 dict_code + field_name/field_value 键值对，属纯键值关联形态",
   "无业务维度列、无度量、无状态流转，仅承接字典编码的属性展开"),
  "T2", "信息科技/IT产品构建和管理/产品任务管理",
  note="R-A21 机械 T2 与参考件一致；判定为非业务表（技术字典关联）")

R("shop_ms_se", "im_project", "开店项目管理", "新开店与调改店项目",
  "记录新开店/调改/关店项目的编码与内容、店铺与商场信息、品牌部、合作方式、开业与道具到货日期及预算标识",
  "商品企划专员在推进新开店项目场景下跟踪项目阶段、预计开业日期与道具到货节点，用于保障新店按期开业",
  False,
  ("apply_type 枚举「新开店/调改店/关店/展特卖新开店」+ status 项目状态 + finish_date/open_date/arrival_date 三个里程碑日期",
   "mall_no/mall_type/shop_no/brand_group_no/cooperation_mode 商场店铺品牌与合作方式业务维度齐全"),
  "NORMAL", "零售/渠道管理/开改关店可行性申请",
  note="F4 独立取证（1:1 面逐张依据）：BI「新开店与调改店项目」取 apply_type 枚举（新开店/调改店/关店/展特卖新开店）界定的项目类型语义；表名「IM项目表」只标系统内表名，未表达四种开店业务类型的区分，BI 为业务分类名")

R("shop_ms_se", "org_organ", "组织主数据", "销售组织架构",
  "记录销售组织的编码、原始编码、名称、上级组织、组织级别、组织路径与有效性",
  "商品数据管理员在维护销售组织架构场景下调整组织层级与归属，用于支撑按组织维度汇总销售数据",
  False,
  ("parent_organ_id + organ_path + organ_level（枚举管理架构：1品牌部/2地区/3省区/4管理区域/5管理城市）构成完整组织树实体",
   "organ_original_no 承载品牌部编码、地区编码等源业务编码，valid_flag 为有效性状态"),
  "NORMAL", "零售/渠道管理/店铺信息",
  note="F4 独立取证（1:1 面逐张依据）：BI「销售组织架构」取 organ_level 五级枚举（品牌部/地区/省区/管理区域/管理城市）+ organ_path 路径，落「可下钻的销售组织树」；表名「org_组织关系表」是可泛指的通用名，BI 限定为销售口径组织架构")

R("shop_ms_se", "org_organ_region", "地区主数据", "行政地区主数据",
  "记录地区编码、地区代号、地区名称与状态（地区维度表）",
  "商品数据管理员在维护地区维度场景下增改地区编码与状态，用于保证销售与费用数据的地区归属一致",
  False,
  ("region_no/region_code/region_name 为地区主数据标识，status 枚举「未生效/正常/作废」为有效状态流转",
   "该地区维度与 cms 各表的 zone_no、shop_ms_se.org_organ 的地区层级对齐，是可分析的地区维度而非技术码表"),
  "NORMAL", "零售/电商运营/行政区域",
  note="与参考件「非业务表」不一致（差异 D5）：依 §4.3 条5「业务维度字典判业务表」，地区为百丽业务分析维度")
