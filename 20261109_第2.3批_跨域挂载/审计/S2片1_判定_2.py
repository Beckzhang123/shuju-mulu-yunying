# -*- coding: utf-8 -*-
# 逐表判定规格 片1 第二批（scs_cpp 29）
SPEC2 = {
("scs_cpp","base_brand_image_info"): dict(
  module="供应商协同-品牌形象资料", bi="品牌形象资料信息",
  purpose="存储品牌形象（道具类/橱窗类）的形象代号、名称、关联品牌部代号、状态与备注。",
  sentence="品牌管理员在品牌形象资料维护下登记形象代号、形象名称与形象类型，用于门店陈列道具与橱窗物料的品牌化配置与下发。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","base_material_item"): dict(
  module="供应商协同-物料管理项目", bi="物料管理项目信息",
  purpose="存储物料管理项目的项目类型（品牌/地区/供应商/规格）、类型 ID、名称与说明。",
  sentence="采购专员在物料管理项目维护下按项目类型登记项目名称与说明，用于物料需求按品牌、地区、供应商与规格维度归集。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","base_operator_userinfo_dtl"): dict(
  module="供应商协同-经办人数据权限", bi="无（技术实现表）",
  purpose="存储经办人工号按权限类型（品牌/大区/管理城市/供应商/角色）授权的数据编码与有效状态。",
  sentence="系统管理员在经办人数据权限配置下按工号授予品牌、大区、管理城市与供应商范围，用于限定经办人可见的业务数据边界。",
  nonbiz="是", disp="T2"),
("scs_cpp","base_operator_userinfo_dtl_20250321"): dict(
  module="供应商协同-经办人数据权限", bi="无（技术实现表）",
  purpose="存储 20250321 时点的经办人权限快照（权限类型枚举较主表少「角色」一值），字段集与主表同构。",
  sentence="系统管理员在经办人数据权限配置下调用该时点快照复核历史授权范围，用于权限变更的追溯与回溯比对。",
  nonbiz="是", disp="T2"),
("scs_cpp","base_organ_normal_managing"): dict(
  module="供应商协同-组织与行政分区", bi="无（技术实现表）",
  purpose="存储管理分区编码、标准行政代号与京东区域代号的对应关系（关系型配置表）。",
  sentence="系统自动在组织架构同步下按标准行政代号匹配管理分区与京东区域代号，用于业务数据的地区维度归集与外部平台区域映射。",
  nonbiz="是", disp="T2"),
("scs_cpp","base_tasktemplate_dtl_20250321"): dict(
  module="供应商协同-施工任务模板", bi="施工任务模板明细信息",
  purpose="存储施工任务模板的模板编号、任务编号、基装大类、任务名称、单位、默认施工方与施工类标志。",
  sentence="采购专员在施工任务模板维护下登记任务名称、单位与默认施工方，用于工程项目按模板自动生成施工任务项与费用预估。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","biz_ap_change_main"): dict(
  module="工程项目结算-应付变更", bi="应付变更单信息",
  purpose="存储应付变更单号、制单时间、变更前后结算公司编码、单据状态与驳回原因。",
  sentence="结算专员在应付变更作业下登记变更前后的结算公司并提交审批，用于工程项目应付账款主体的合规调整与留痕。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","biz_project_design_copy1"): dict(
  module="工程项目设计-图纸设计交流", bi="图纸设计交流信息",
  purpose="存储项目图纸设计交流记录的项目编号、交流内容、设计师回复标志、采用状态与反采用原因归类。",
  sentence="商品企划专员在图纸设计交流下记录设计师回复内容与采用状态，用于工程项目图纸方案的确认过程与反采用原因追溯。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","biz_project_oaprocess_main"): dict(
  module="工程项目结算-OA流程", bi="项目OA流程单信息",
  purpose="存储项目 OA 流程的流程发起单号、发起时间、发起人、审核状态、关联数据单类型与 ID、OA 流程单号、审核人与付款状态/时间。",
  sentence="结算专员在工程项目结算下发起 OA 审批并回写流程单号与付款状态，用于工程款项的审批流转与付款进度跟踪。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","biz_project_plan"): dict(
  module="工程项目设计-项目计划", bi="项目计划进度信息",
  purpose="存储项目计划的阶段编码、内容编码、预计/实际起止日期、责任人、状态与任务状态。",
  sentence="采购专员在项目计划跟踪下登记各阶段预计与实际起止日期及责任人，用于工程项目施工进度的排期与延期管控。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","cp_announcement"): dict(
  module="供应商协同-公告管理", bi="供应商公告信息",
  purpose="存储供应商公告的标题、正文、生效起止时间、发布时间与发布人。",
  sentence="系统管理员在供应商公告发布下维护公告标题、正文与生效时段，用于向供应商用户发布招标须知与业务通知。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","cp_custom_tag"): dict(
  module="供应商协同-自定义标记", bi="无（技术实现表）",
  purpose="存储供应商自定义标记的标记编码、名称、启用状态与删除标识。",
  sentence="系统管理员在供应商自定义标记维护下登记标记编码与名称，用于供应商分类维度的可配置标签定义。",
  nonbiz="是", disp="T2"),
("scs_cpp","cp_custom_tag_ref"): dict(
  module="供应商协同-自定义标记", bi="无（技术实现表）",
  purpose="存储集采供应商 ID 与自定义标记编码的关联及启用状态。",
  sentence="系统管理员在供应商自定义标记维护下把标记编码挂到指定供应商，用于供应商按标记维度筛选与分组。",
  nonbiz="是", disp="T2"),
("scs_cpp","cpp_dict"): dict(
  module="供应商协同-数据字典", bi="无（技术实现表）",
  purpose="存储供应商管理模块的数据字典（父编码类型、父编码、编码、名称、别名、自定义项、数据类型与状态）。",
  sentence="系统管理员在供应商模块字典维护下登记字典编码、名称与别名，用于供应商业务表单枚举值的统一取值。",
  nonbiz="是", disp="T2"),
("scs_cpp","cpp_file"): dict(
  module="系统支撑-附件", bi="无（技术实现表）",
  purpose="存储业务附件的源文件名、文件名、路径、大小、OSS 对象与桶、分片上传 ID 与完成标志、关联工单 ID 与所属模块。",
  sentence="系统开发人员在附件存储服务下按关联工单 ID 登记文件路径、OSS 对象与分片上传状态，用于大文件附件的统一存取与断点续传。",
  nonbiz="是", disp="EXCLUDE", reason="AUX-附件：字段为文件元数据（文件名/路径/大小/OSS 对象/桶/分片上传标志）＋关联 ID，无业务度量与业务文本，属技术附件存储层。"),
("scs_cpp","fmdm_dictionary_data"): dict(
  module="主数据-字典数据", bi="无（技术实现表）",
  purpose="存储主数据字典的标签、键值、所属字典类型、排序、状态与是否可编辑标志。",
  sentence="系统管理员在主数据字典维护下登记字典标签与键值，用于主数据平台各业务字段可选值的集中下发。",
  nonbiz="是", disp="T2"),
("scs_cpp","fmdm_dictionary_type"): dict(
  module="主数据-字典类型", bi="无（技术实现表）",
  purpose="存储主数据字典类型的类型编码、名称、所属系统与状态。",
  sentence="系统管理员在主数据字典维护下登记字典类型编码与名称，用于字典数据按类型分组管理与跨系统引用。",
  nonbiz="是", disp="T2"),
("scs_cpp","im_msg_config_receiving_record"): dict(
  module="供应商协同-消息规则", bi="无（技术实现表）",
  purpose="存储消息规则的规则分类、任务批次、规则编码、群/接收人/组织属性 JSON、发送接口与发送结果。",
  sentence="系统管理员在消息规则配置下按群聊/单聊规则登记接收集合与发送接口参数，用于业务事件的钉钉群消息自动推送。",
  nonbiz="是", disp="T2"),
("scs_cpp","mysql_sequence"): dict(
  module="系统支撑-序列", bi="无（技术实现表）",
  purpose="存储数据库序列的名称、当前值与递增步长。",
  sentence="系统自动在序列取号下按序列名称递增当前值，用于为业务单据生成数据库级连续流水号。",
  nonbiz="是", disp="EXCLUDE", reason="TECH-序列：仅序列名/当前值/步长三字段，属数据库序列实现层，无业务语义。"),
("scs_cpp","nc_managing_city"): dict(
  module="供应商协同-组织主数据", bi="NC管理城市信息",
  purpose="存储 NC 管理城市的编码、名称与时间戳。",
  sentence="系统自动在组织主数据同步下接收 NC 侧管理城市编码与名称，用于管理分区归属与地区维度的对齐。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","nc_org_orgs"): dict(
  module="供应商协同-组织主数据", bi="NC项目组织信息",
  purpose="存储 NC 项目组织的编码、名称与时间戳。",
  sentence="系统自动在组织主数据同步下接收 NC 侧项目组织编码与名称，用于工程项目按组织维度归集与权限划分。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","org_operate"): dict(
  module="供应商协同-运营组织", bi="运营组织信息",
  purpose="存储运营组织的编码、名称、分组编码、状态与租户编码。",
  sentence="系统管理员在运营组织维护下登记运营组织编码、名称与所属分组，用于业务数据按运营组织归集的顶层定义。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","org_operate_organ"): dict(
  module="供应商协同-运营组织", bi="运营组织架构信息",
  purpose="存储运营组织架构编码、所属运营组织、地区/管理分区编码、上下级关系、组织路径、层级与状态。",
  sentence="系统管理员在运营组织架构维护下按层级登记组织架构编码与上下级关系，用于运营组织树的多级归属与数据授权范围划分。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","org_organ_region"): dict(
  module="供应商协同-地区主数据", bi="地区信息",
  purpose="存储地区编码、代号、名称、地区类型（直营/批发）、归属类型与租户编码。",
  sentence="系统管理员在地区信息维护下登记地区编码、名称与直营/批发属性，用于业务单据的地区维度取值与地区级数据归集。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","project_spare_part"): dict(
  module="供应商协同-营销项目配件", bi="市场营销项目配件信息",
  purpose="存储市场营销项目的配件编码、名称、配件类型（品牌/地区/财年）与创建修改人员。",
  sentence="营销运营专员在营销项目配件维护下登记配件编码、名称与配件类型，用于市场活动物料的按品牌、地区与财年配置。",
  nonbiz="否", disp="NORMAL"),
("scs_cpp","org_operate_organ"): None,
("scs_cpp","sys_auto_noa"): dict(
  module="系统配置-单号规则", bi="无（技术实现表）",
  purpose="存储业务单类型的单号前缀、编码规则、流水码长度与模块类型。",
  sentence="系统管理员在单号自动编号配置下维护各业务单类型的前缀与流水长度，用于业务单号按类型自动生成。",
  nonbiz="是", disp="T2"),
("scs_cpp","tbl_rule"): dict(
  module="供应商协同-规则引擎", bi="无（技术实现表）",
  purpose="存储业务规则的规则名称、编码、类型、启用状态与优先级。",
  sentence="系统管理员在规则引擎配置下登记规则编码、类型与优先级，用于供应商处罚等业务规则的统一编排与生效控制。",
  nonbiz="是", disp="T2"),
("scs_cpp","tbl_rule_action"): dict(
  module="供应商协同-规则引擎", bi="无（技术实现表）",
  purpose="存储规则的动作编码、动作内容与 JSON 配置。",
  sentence="系统管理员在规则引擎配置下为规则定义执行动作与参数，用于规则命中后自动触发的业务处理。",
  nonbiz="是", disp="T2"),
("scs_cpp","tbl_rule_brand"): dict(
  module="供应商协同-规则引擎", bi="无（技术实现表）",
  purpose="存储规则编码与品牌部编码的关联及删除标识。",
  sentence="系统管理员在规则引擎配置下把规则绑定到适用品牌，用于规则按品牌范围生效。",
  nonbiz="是", disp="T2"),
}
SPEC2 = {k: v for k, v in SPEC2.items() if v is not None}
