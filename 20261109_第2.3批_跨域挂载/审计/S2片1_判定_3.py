# -*- coding: utf-8 -*-
# 逐表判定规格 片1 第三批（scs_cpp 补1 + scs_master_data 21）
SPEC3 = {
("scs_cpp","org_operate_organ"): dict(
  module="供应商协同-运营组织", bi="运营组织架构信息",
  purpose="存储运营组织架构编码、所属运营组织、地区/管理分区编码、上下级关系、组织路径、层级与状态。",
  sentence="系统管理员在运营组织架构维护下按层级登记组织架构编码与上下级关系，用于运营组织树的多级归属与数据授权范围划分。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","btc_test_item"): dict(
  module="检测标准-检测项目", bi="检测项目信息",
  purpose="存储检测项目编码、实验类别、项目类型编码、名称、要求标准、检测方法、检出限、CNAS 认证标识与可用状态。",
  sentence="质检专员在检测项目维护下登记检测项目名称、要求标准与检测方法，用于实验室与工厂送检时按项目选取判定依据。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","btc_test_item_category"): dict(
  module="检测标准-检测项目类型", bi="检测项目类型信息",
  purpose="存储检测项目类型的编码、名称与可用状态。",
  sentence="质检专员在检测项目类型维护下登记类型编码与名称，用于检测项目按类型归集与检测单的分类选取。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","executive_standard"): dict(
  module="检测标准-执行标准", bi="执行标准信息",
  purpose="存储执行标准编码、标准名称、标准号、标准等级、标准类型、产品类型、PDF 文件名与链接。",
  sentence="质检专员在执行标准维护下登记标准名称、标准号与等级并挂接标准文件，用于检测判定时引用对应产品类型的执行标准。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","executive_standard_attr"): dict(
  module="检测标准-执行标准属性", bi="执行标准属性信息",
  purpose="存储执行标准号对应的属性类型、属性编码与属性名称。",
  sentence="质检专员在执行标准维护下按标准号挂接适用属性项，用于检测单按执行标准自动带出应检属性范围。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","fmdm_dictionary_data"): dict(
  module="主数据-字典数据", bi="无（技术实现表）",
  purpose="存储主数据字典的标签、键值、所属类型、排序、状态与可编辑标志。",
  sentence="系统管理员在主数据字典维护下登记字典标签与键值，用于主数据平台各业务字段可选值的集中下发。",
  nonbiz="是", disp="T2"),
("scs_master_data","fmdm_dictionary_type"): dict(
  module="主数据-字典类型", bi="无（技术实现表）",
  purpose="存储主数据字典类型的类型编码、名称、所属系统与状态。",
  sentence="系统管理员在主数据字典维护下登记字典类型编码与名称，用于字典数据按类型分组与跨系统引用。",
  nonbiz="是", disp="T2"),
("scs_master_data","md_dict"): dict(
  module="主数据-数据字典", bi="无（技术实现表）",
  purpose="存储主数据模块的字典（父编码、编码、名称、数据类型、字典类型与删除标识）。",
  sentence="系统管理员在主数据字典维护下登记字典编码与名称，用于主数据各业务表单枚举值的统一取值。",
  nonbiz="是", disp="T2"),
("scs_master_data","md_file"): dict(
  module="系统支撑-附件", bi="无（技术实现表）",
  purpose="存储附件原始名、唯一名、路径、关联工单 ID、文件类型、所属模块与数据状态。",
  sentence="系统开发人员在附件存储服务下按关联工单 ID 登记文件路径与所属模块，用于主数据类单据附件的统一存取。",
  nonbiz="是", disp="EXCLUDE", reason="AUX-附件：字段为文件元数据（原名/唯一名/路径/类型/模块）＋关联 ID，无业务度量与业务文本，属技术附件存储层。"),
("scs_master_data","nc_managing_city"): dict(
  module="组织主数据-NC管理城市", bi="NC管理城市信息",
  purpose="存储 NC 管理城市的编码、名称与时间戳。",
  sentence="系统自动在组织主数据同步下接收 NC 侧管理城市编码与名称，用于管理分区归属与地区维度对齐。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","nc_org_orgs"): dict(
  module="组织主数据-NC项目组织", bi="NC项目组织信息",
  purpose="存储 NC 项目组织的编码、名称与时间戳。",
  sentence="系统自动在组织主数据同步下接收 NC 侧项目组织编码与名称，用于工程项目按组织维度归集与权限划分。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","org_all_unit_merge"): dict(
  module="组织主数据-内外组织合并", bi="内外组织合并信息",
  purpose="存储内外部组织的组织编码、名称、简称、英文名、类型、上级、层级、状态、负责人、所在城市/大区/管理分区、品牌、店铺、虚拟标志、外部组织标识、供应商编码与类型、全路径等 46 字段。",
  sentence="系统管理员在组织主数据维护下统一登记内部与外部组织的编码、层级、地区与品牌归属，用于业务数据的组织维度归集与外部供应商组织识别。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","org_operate"): dict(
  module="组织主数据-运营组织", bi="运营组织信息",
  purpose="存储运营组织的编码、名称、分组编码、状态与租户编码。",
  sentence="系统管理员在运营组织维护下登记运营组织编码、名称与所属分组，用于业务数据按运营组织归集的顶层定义。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","org_operate_group"): dict(
  module="组织主数据-运营组织分组", bi="运营组织分组信息",
  purpose="存储运营组织分组的编码、名称、状态与租户编码。",
  sentence="系统管理员在运营组织分组维护下登记分组编码与名称，用于运营组织按业务板块分组的归类管理。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","org_operate_organ"): dict(
  module="组织主数据-运营组织架构", bi="运营组织架构信息",
  purpose="存储运营组织架构编码、所属运营组织、地区/管理分区编码、上下级关系、组织路径、层级与状态。",
  sentence="系统管理员在运营组织架构维护下按层级登记组织架构编码与上下级关系，用于运营组织树的多级归属与数据授权范围划分。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","org_organ_business_company_region"): dict(
  module="组织主数据-工商公司地区", bi="无（技术实现表）",
  purpose="存储工商公司编码与地区编码的对应关系、状态与租户编码（关系型配置表）。",
  sentence="系统自动在工商公司地区配置下按公司编码挂接适用地区，用于工商主体与经营片区的对应关系维护及地区维度取数。",
  nonbiz="是", disp="T2"),
("scs_master_data","org_organ_region"): dict(
  module="组织主数据-地区信息", bi="地区信息",
  purpose="存储地区编码、代号、名称、地区类型（直营/批发）、归属类型与租户编码。",
  sentence="系统管理员在地区信息维护下登记地区编码、名称与直营/批发属性，用于业务单据的地区维度取值与地区级数据归集。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","pro_attribute_pool"): dict(
  module="商品主数据-产品属性池", bi="产品属性池信息",
  purpose="存储产品属性池的属性编码、中/繁/英名称、输入类型、所属本部与租户。",
  sentence="商品数据管理员在产品属性池维护下登记属性编码、多语言名称与输入方式，用于商品属性录入时的可选项统一供给。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","project_spare_part"): dict(
  module="营销项目-项目配件", bi="市场营销项目配件信息",
  purpose="存储市场营销项目的配件编码、名称、配件类型（品牌/地区/财年）与创建修改人员。",
  sentence="营销运营专员在营销项目配件维护下登记配件编码、名称与配件类型，用于市场活动物料的按品牌、地区与财年配置。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","sync_feedback_track_confg"): dict(
  module="系统配置-数据同步", bi="无（技术实现表）",
  purpose="存储数据同步的同步类型（kafka/interface）、源与目标系统编码/名称、模块类型与删除标识。",
  sentence="系统管理员在数据同步配置下登记源系统与目标系统的同步通道与模块范围，用于跨系统数据分发的路由配置与同步反馈跟踪。",
  nonbiz="是", disp="T2"),
("scs_master_data","warehouse_events"): dict(
  module="品质控制-中转仓事件", bi="中转仓质检事件记录信息",
  purpose="存储中转仓操作平台、事件类型、预约单号、供应商、生产工厂、预约与送检时间、验货人/方式、质检结果、合格与不合格箱数/对数、问题描述与驳回原因等 38 字段。",
  sentence="质检专员在中转仓验货作业下登记预约单的送检时间、验货方式与质检合格/不合格数量，用于到货批次的检验结论记录与不合格品追溯。",
  nonbiz="否", disp="NORMAL"),
("scs_master_data","warehouse_schedule_sheet"): dict(
  module="品质控制-中转仓排程", bi="中转仓排程事件记录信息",
  purpose="存储中转仓排程的操作平台、预约单号、供应商、生产工厂、品牌、排程送检时间、验货人/方式与地点。",
  sentence="质检专员在中转仓排程作业下登记预约单的送检时间与验货人，用于到货批次的检验排期与验货资源安排。",
  nonbiz="否", disp="NORMAL"),
}
