# -*- coding: utf-8 -*-
# 逐表判定规格 片1 第四批（scs_qms 38）
SPEC4 = {
("scs_qms","api_app_url_relation"): dict(
  module="系统配置-接口应用", bi="无（技术实现表）",
  purpose="存储应用 ID 与 URL ID 的对应关系及启用状态。",
  sentence="系统管理员在接口应用配置下把应用挂接到可调用的 URL，用于外部接口调用的应用级授权与开关控制。",
  nonbiz="是", disp="T2"),
("scs_qms","api_url"): dict(
  module="系统配置-接口地址", bi="无（技术实现表）",
  purpose="存储接口 URL 地址与描述。",
  sentence="系统管理员在接口地址配置下登记外部接口 URL 与用途描述，用于质检数据对外交换的接口地址集中维护。",
  nonbiz="是", disp="T2"),
("scs_qms","asn_deal_pool"): dict(
  module="品质控制-异步单据处理", bi="异步单据处理信息",
  purpose="存储异步单据的单据类型（推送质检/取消送检）、目标系统、单据编号、来源 ID、内容、发送内容、品牌、质检机构、尝试次数与失败原因。",
  sentence="系统自动在质检消息推送下按单据类型把送检与取消送检消息投递到目标系统，用于质检消息的异步投递与失败重试跟踪。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","asn_deal_pool_ok"): dict(
  module="品质控制-异步单据处理", bi="异步单据处理信息",
  purpose="存储已完成的异步单据（字段集与处理池主表同构）。",
  sentence="系统自动在质检消息推送下把投递成功的单据移入完成池，用于质检消息投递结果的归档与对账。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","bas_billing_unit"): dict(
  module="基础资料-开票单位", bi="开票单位信息",
  purpose="存储开票单位的编号、名称、税率、联系人、单位类型、公司性质、本部编码与成本复盘报表类型。",
  sentence="财务专员在开票单位维护下登记开票单位编号、名称、税率与单位性质，用于质检业务结算环节确定开票主体及适用税率。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","bas_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储通用数据字典的字典编码、名称、所属应用、层级与启用状态。",
  sentence="系统管理员在数据字典维护下登记字典编码、名称与层级，用于质检业务表单下拉选项的统一取值来源。",
  nonbiz="是", disp="T2"),
("scs_qms","brand_logo"): dict(
  module="基础资料-品牌logo", bi="品牌部logo信息",
  purpose="存储品牌部编码、名称与 logo 图片链接。",
  sentence="品牌管理员在品牌资料维护下登记品牌部编码与 logo 链接，用于质检报告与送检单的品牌标识展示。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","btc_test_apply_sheet"): dict(
  module="品质控制-检测申请", bi="检测申请单信息",
  purpose="存储送检单号、申请与检测状态、供应商、工厂/厂区、数据来源、提交人与时间、驳回原因与委托书链接。",
  sentence="质检专员在检测申请作业下登记供应商、工厂与厂区并提交送检单，用于外厂/本厂样品送检的申请受理与状态流转。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","btc_test_item"): dict(
  module="检测标准-检测项目", bi="检测项目信息",
  purpose="存储检测项目编码、实验类别、项目类型编码、名称、要求标准、检测方法、检出限与 CNAS 标识。",
  sentence="质检专员在检测项目维护下登记检测项目名称、要求标准与检测方法，用于实验室与工厂送检时按项目选取判定依据。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","btc_test_item_category"): dict(
  module="检测标准-检测项目类型", bi="检测项目类型信息",
  purpose="存储检测项目类型的编码、名称与可用状态。",
  sentence="质检专员在检测项目类型维护下登记类型编码与名称，用于检测项目按类型归集与检测单的分类选取。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","btc_test_item_maintain"): dict(
  module="品质控制-检验项目维护", bi="检验项目维护信息",
  purpose="存储检验项目的执行标准编码、检测项目编码、检验结果、检测费用与状态。",
  sentence="质检专员在检验项目维护下按执行标准与检测项目配置检验结果判定口径与检测费用，用于化验单取数与检测成本归集。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","btc_test_item_sheet_result"): dict(
  module="品质控制-实验室检验", bi="实验室检验项目结果信息",
  purpose="存储检验单号、实验类别、检测项目类型/编码/名称、检测标准、检测方法、检测结果、单项结论与检测费用。",
  sentence="质检专员在实验室检验作业下按检验单录入各检测项目的检测结果与单项结论，用于实验室检验结论的逐项记录与报告出具。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","ding_notice_person"): dict(
  module="系统配置-消息通知", bi="无（技术实现表）",
  purpose="存储按品牌配置的通知接收人工号、姓名、手机号与模板类型（品质风险/成品复检/复检结果）。",
  sentence="系统管理员在消息通知人员配置下按品牌登记接收人工号与模板类型，用于品质风险与复检通知的定向推送。",
  nonbiz="是", disp="T2"),
("scs_qms","district_sampling_process_fas"): dict(
  module="品质控制-地区抽检", bi="地区抽检处理信息",
  purpose="存储 OA 流程号、货号、供应商、验收结束日期、总费用、响应结果与操作类型（地区抽检/成品复检）。",
  sentence="质检专员在地区抽检处理下登记 OA 流程与货号的响应结果及总费用，用于地区抽检与成品复检事项的处理跟踪与费用归集。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","executive_standard"): dict(
  module="检测标准-执行标准", bi="执行标准信息",
  purpose="存储执行标准编码、标准名称、标准号、标准等级、标准类型、产品类型与可用状态。",
  sentence="质检专员在执行标准维护下登记标准名称、标准号与等级，用于检测判定时按产品类型引用对应执行标准。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","executive_standard_attr"): dict(
  module="检测标准-执行标准属性", bi="执行标准属性信息",
  purpose="存储执行标准号对应的属性类型、属性编码与属性名称。",
  sentence="质检专员在执行标准维护下按标准号挂接适用属性项，用于检测单按执行标准自动带出应检属性范围。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","field_sequence"): dict(
  module="系统配置-字段排序", bi="无（技术实现表）",
  purpose="存储按品牌/性别区分的编码名称及显示顺序号。",
  sentence="系统管理员在字段排序配置下按品牌与性别维护编码的显示顺序，用于表单与报告字段的排列控制。",
  nonbiz="是", disp="T2"),
("scs_qms","im_msg_config_receiving_record"): dict(
  module="品质控制-消息规则", bi="无（技术实现表）",
  purpose="存储消息规则的规则分类、任务批次、规则编码、群属性 JSON、发送接口与结果。",
  sentence="系统管理员在消息规则配置下按群聊/单聊规则登记接收集合与发送参数，用于品质事件的钉钉群消息自动推送。",
  nonbiz="是", disp="T2"),
("scs_qms","im_msg_config_receiving_record_history"): dict(
  module="品质控制-消息规则", bi="无（技术实现表）",
  purpose="存储消息规则接收记录的历史归档副本（字段集与主表同构，少接收人/组织属性两列）。",
  sentence="系统自动在消息规则记录归档下把过期接收记录移入历史表，用于消息推送记录的留档与容量释放。",
  nonbiz="是", disp="EXCLUDE", reason="TECH-日志：消息规则接收记录的历史归档副本，字段全为规则编码/批次/发送参数与结果等流程跟踪形态，无业务度量与业务事实，属技术日志层（history 后缀形态存档终裁亦为 EXCLUDE，本次字段复核确认）。"),
("scs_qms","mysql_sequence"): dict(
  module="系统支撑-序列", bi="无（技术实现表）",
  purpose="存储数据库序列的序列名、当前值与递增步长。",
  sentence="系统自动在序列取号下按序列名称递增当前值，用于为质检单据生成数据库级连续流水号。",
  nonbiz="是", disp="EXCLUDE", reason="TECH-序列：仅序列名/当前值/步长三字段，属数据库序列实现层，无业务语义。"),
("scs_qms","number_range"): dict(
  module="系统配置-范围取号", bi="无（技术实现表）",
  purpose="存储范围取号的用途类型、起止符号与起止值、取值顺序与范围取值。",
  sentence="系统自动在范围取号下按用途类型从配置区间取值，用于成品复检与抽检单号的连续分配。",
  nonbiz="是", disp="T2"),
("scs_qms","org_organ_region"): dict(
  module="基础资料-地区信息", bi="地区信息",
  purpose="存储地区编码、代号、名称、地区类型（直营/批发）、归属类型与租户编码。",
  sentence="系统管理员在地区信息维护下登记地区编码、名称与直营/批发属性，用于质检单据的地区维度取值与地区级数据归集。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","pro_attribute_pool"): dict(
  module="商品主数据-产品属性池", bi="产品属性池信息",
  purpose="存储产品属性池的属性编码、中/繁/英名称、输入类型、所属本部与租户。",
  sentence="商品数据管理员在产品属性池维护下登记属性编码、多语言名称与输入方式，用于质检取样商品属性录入时的可选项供给。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","quality_result_cancel_sheet"): dict(
  module="品质控制-取消恢复验货", bi="取消/恢复验货结果单信息",
  purpose="存储取消/恢复验货单据编号、单据状态与类型、品牌、供应商、提交/审核人与时间。",
  sentence="质检专员在取消恢复验货作业下登记单据类型与品牌供应商并提交审核，用于验货结果作废或恢复的审批留痕。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","quality_result_warning"): dict(
  module="品质控制-检测报告预警", bi="检测报告结论预警信息",
  purpose="存储报告签发/更新日期、检测报告单号、品牌、商品内码与检测报告 JSON 数据。",
  sentence="质检专员在检测报告预警下按报告单号登记品牌与商品内码的检测结论，用于不合格检测结果的预警提示与追溯。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","quality_sync_check_data"): dict(
  module="品质控制-质检报告同步", bi="质检报告同步检查数据",
  purpose="存储拉取批次号、质检单号、委托单位、发送时间/状态/人员与发送地点。",
  sentence="系统自动在质检报告同步检查下按拉取批次登记已发送的质检单与委托单位，用于报告外发记录与同步比对的数据底座。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","quality_sync_check_pull"): dict(
  module="品质控制-质检报告同步", bi="质检报告同步拉取信息",
  purpose="存储质检机构编码、拉取时间、数据范围起止、拉取与接收数量、拉取/稽查状态、失败原因与告警信息。",
  sentence="系统自动在质检报告同步检查下按质检机构拉取报告并登记拉取与接收数量，用于报告同步完整性核查与异常告警。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","quality_sync_check_remind"): dict(
  module="品质控制-质检报告同步", bi="质检报告同步提醒人员信息",
  purpose="存储提醒接收人的工号、姓名与启用状态。",
  sentence="系统管理员在质检报告同步提醒配置下登记接收人工号与姓名，用于同步异常时的告警接收人维护。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","quality_sync_check_result"): dict(
  module="品质控制-质检报告同步", bi="质检报告同步比对结果",
  purpose="存储拉取批次号、质检单号与比对状态（接收遗漏/接收多出）。",
  sentence="系统自动在质检报告同步检查下比对已发送与已接收的质检单并登记差异状态，用于报告同步遗漏或多出的核查定位。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","repair_indicator_report"): dict(
  module="品质控制-返修指标", bi="返修指标统计信息",
  purpose="存储按期间、月份、供应商、品牌、大类、地区汇总的返修量、验收量、返修合格量与 7 天内返修合格量。",
  sentence="质检专员在返修指标分析下按月与供应商/品牌/大类/地区汇总返修量与验收量，用于供应商质量水平的横向对比与考核取数。",
  nonbiz="否", disp="T1"),
("scs_qms","rule_action"): dict(
  module="品质控制-规则引擎", bi="无（技术实现表）",
  purpose="存储规则的规则 ID、动作编码与动作名称。",
  sentence="系统管理员在品质规则配置下为规则定义执行动作，用于规则命中后自动触发的业务处理。",
  nonbiz="是", disp="T2"),
("scs_qms","rule_condition"): dict(
  module="品质控制-规则引擎", bi="无（技术实现表）",
  purpose="存储规则的规则 ID、条件类型、字段名/编码、操作符、字段值与数据类型。",
  sentence="系统管理员在品质规则配置下为规则定义判断条件与取值，用于规则命中判定的条件编排。",
  nonbiz="是", disp="T2"),
("scs_qms","scmp_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储 SCMP 模块的字典（父编码、编码、名称、数据类型、字典类型与状态）。",
  sentence="系统管理员在 SCMP 字典维护下登记字典编码与名称，用于质检业务表单枚举值的统一取值。",
  nonbiz="是", disp="T2"),
("scs_qms","sis_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储 SIS 模块的字典（父编码、编码、名称、数据类型、字典类型与删除标识）。",
  sentence="系统管理员在 SIS 字典维护下登记字典编码与名称，用于稽查业务表单枚举值的统一取值。",
  nonbiz="是", disp="T2"),
("scs_qms","warehouse_brand_chat"): dict(
  module="系统配置-推送群配置", bi="无（技术实现表）",
  purpose="存储按品牌配置的钉钉群会话 ID、消息模板 ID、机器人编码与模板类型。",
  sentence="系统管理员在推送群配置下按品牌登记群会话与模板 ID，用于质检事件消息按品牌定向推送至对应钉钉群。",
  nonbiz="是", disp="T2"),
("scs_qms","warehouse_inspection_exclude_sheet"): dict(
  module="品质控制-质检箱号排除", bi="质检箱号排除单信息",
  purpose="存储排除单号、品牌、供应商、审核状态/人/时间与工厂省市区及详细地址。",
  sentence="质检专员在质检箱号排除作业下登记需排除的工厂与地址并提交审核，用于特定工厂批次免予中转仓检验的审批留痕。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","warehouse_inspection_sheet_extension"): dict(
  module="品质控制-验货单拓展", bi="中转仓验货单拓展信息",
  purpose="存储预约单号、工厂省市区与详细地址、供应商关联质检机构编码与名称。",
  sentence="质检专员在中转仓验货作业下补充预约单的工厂地址与关联质检机构，用于验货去向与承检机构的确定。",
  nonbiz="否", disp="NORMAL"),
("scs_qms","warehouse_sampling_ratio"): dict(
  module="系统配置-抽检比例", bi="无（技术实现表）",
  purpose="存储抽检比例编码、品牌、供应商、抽检类型与比例类型、货管标签。",
  sentence="系统管理员在抽检比例配置下按品牌与供应商设定抽检类型与比例，用于中转仓到货抽检比例的规则化取值。",
  nonbiz="是", disp="T2"),
}
