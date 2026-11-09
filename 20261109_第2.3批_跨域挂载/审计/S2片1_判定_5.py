# -*- coding: utf-8 -*-
# 逐表判定规格 片1 第五批（scs_scm 28 + scs_ssp 6 + scs_store_inspection 5）
SPEC5 = {
("scs_scm","brand_evaluation_sheet_bak202404"): dict(
  module="供应商管理-品牌评分", bi="品牌评分信息",
  purpose="存储品牌评估编号、评估年份/类型/时间范围、供应商、品牌、总分与评级，以及成品检测合格率、退残率、客户返修率、上柜计划达成率、补单准交率、准时交货率、标准成本差价率、返修合格率、服务满意度等 16 项评分指标。",
  sentence="采购专员在品牌评估作业下按供应商与年份录入各评分指标并计算总分与评级，用于供应商年度绩效评价与采购份额调整依据。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","cp_apply_info"): dict(
  module="供应商管理-集采供应商审核", bi="集采供应商审核单信息",
  purpose="存储申请单号、流程类型/状态、OA 流程 ID、拒绝原因、来源类型与草稿 ID、审核类型。",
  sentence="采购专员在集采供应商审核作业下提交供应商注册申请并跟踪 OA 流程状态，用于集采供应商准入的审批流转与来源渠道留痕。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","cp_compliance"): dict(
  module="供应商管理-集采供应商合规", bi="集采供应商合规性信息",
  purpose="存储集采供应商主键、文件类型、是否有文件与描述。",
  sentence="采购专员在集采供应商合规作业下按供应商上传资质文件并登记文件类型与说明，用于供应商合规资质的齐备性核查。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","cp_cooperation_case"): dict(
  module="供应商管理-集采供应商合作案例", bi="集采供应商合作案例信息",
  purpose="存储集采供应商合作案例的案例项目名称与备注。",
  sentence="采购专员在集采供应商资料维护下登记供应商的合作案例项目名称，用于供应商能力评估时的历史业绩佐证。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","cp_cooperation_situation"): dict(
  module="供应商管理-集采供应商合作情况", bi="集采供应商合作情况信息",
  purpose="存储集采供应商的合同名称、合同时间、合同编码、合同金额、签约主体与合作部门。",
  sentence="采购专员在集采供应商资料维护下登记合同名称、编码、金额与签约主体，用于供应商合作规模与合作关系的量化评估。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","cp_custom_tag"): dict(
  module="供应商管理-自定义标记", bi="无（技术实现表）",
  purpose="存储集采供应商自定义标记的标记编码、名称、启用状态与删除标识。",
  sentence="系统管理员在供应商自定义标记维护下登记标记编码与名称，用于供应商分类维度的可配置标签定义。",
  nonbiz="是", disp="T2"),
("scs_scm","cp_custom_tag_ref"): dict(
  module="供应商管理-自定义标记", bi="无（技术实现表）",
  purpose="存储集采供应商 ID 与自定义标记编码的关联及启用状态。",
  sentence="系统管理员在供应商自定义标记维护下把标记编码挂到指定供应商，用于供应商按标记维度筛选与分组。",
  nonbiz="是", disp="T2"),
("scs_scm","cp_template_business_classify_rel"): dict(
  module="供应商管理-集采模板分类", bi="无（技术实现表）",
  purpose="存储供应商模板编码与末级业务分类编码的对应关系。",
  sentence="系统管理员在供应商模板配置下把模板绑定到末级业务分类，用于不同业务分类的供应商填报模板自动匹配。",
  nonbiz="是", disp="T2"),
("scs_scm","ding_user_info"): dict(
  module="供应商协同-钉钉用户", bi="钉钉用户信息",
  purpose="存储钉钉企业内员工的企业 ID、user_id、工号、姓名、部门、手机号、职位、邮箱、办公地点、专属账号、激活与实名状态、高管/管理员/老板标志与离职标志。",
  sentence="系统管理员在钉钉用户同步下接收企业成员的工号、部门与联系信息，用于供应商协同场景的人员身份识别与消息推送对象维护。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","draft_cp_compliance"): dict(
  module="供应商管理-集采供应商合规草稿", bi="集采供应商合规性信息（草稿）",
  purpose="存储草稿集采供应商主键、文件类型、是否有文件与描述（字段集与正式表同构，关联键改草稿 ID）。",
  sentence="采购专员在集采供应商注册草稿下先登记资质文件类型与说明，用于供应商资料提交前的暂存与后续转正。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","draft_cp_cooperation_case"): dict(
  module="供应商管理-集采供应商合作案例草稿", bi="集采供应商合作案例信息（草稿）",
  purpose="存储草稿供应商的合作案例项目名称与备注（关联键改草稿 ID）。",
  sentence="采购专员在集采供应商注册草稿下先登记合作案例项目名称，用于供应商资料提交前的暂存与后续转正。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","draft_cp_cooperation_situation"): dict(
  module="供应商管理-集采供应商合作情况草稿", bi="集采供应商合作情况信息（草稿）",
  purpose="存储草稿供应商的合同名称、时间、编码、金额、签约主体与合作部门（关联键改草稿 ID）。",
  sentence="采购专员在集采供应商注册草稿下先登记合同名称、金额与签约主体，用于供应商资料提交前的暂存与后续转正。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","field_info"): dict(
  module="供应商管理-字段定义", bi="无（技术实现表）",
  purpose="存储字段编码、名称、类型（集采供应商模块字段）与描述。",
  sentence="系统管理员在供应商字段配置下登记字段编码、类型与描述，用于集采供应商填报项的可配置字段定义。",
  nonbiz="是", disp="T2"),
("scs_scm","org_organ_business_company_region"): dict(
  module="组织主数据-工商公司地区", bi="无（技术实现表）",
  purpose="存储工商公司编码与地区编码的对应关系、状态与租户编码（关系型配置表）。",
  sentence="系统自动在工商公司地区配置下按公司编码挂接适用地区，用于工商主体与经营片区的对应关系维护及地区维度取数。",
  nonbiz="是", disp="T2"),
("scs_scm","pbag"): dict(
  module="供应商管理-工程供应商", bi="工程供应商信息",
  purpose="存储工程供应商的厂商代号、简称、全称、分类、定单首位字、经办人、所在地区/城市、负责人、联系人、联系方式、通讯地址、银行账户信息、税率与供应商状态等 36 字段。",
  sentence="采购专员在工程供应商档案维护下登记厂商代号、全称、分类与银行账户信息，用于工程项目招标与结算环节的供应商主体与付款信息取值。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","pro_attribute_pool"): dict(
  module="商品主数据-产品属性池", bi="产品属性池信息",
  purpose="存储产品属性池的属性编码、中/繁/英名称、输入类型、所属本部与租户。",
  sentence="商品数据管理员在产品属性池维护下登记属性编码、多语言名称与输入方式，用于集采供应商填报商品属性时的可选项供给。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","scm_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储 SCM 模块的字典（父编码、父 ID、编码、名称、数据类型、字典类型、状态与删除标识）。",
  sentence="系统管理员在 SCM 字典维护下登记字典编码与名称，用于供应商业务表单枚举值的统一取值。",
  nonbiz="是", disp="T2"),
("scs_scm","srm_custom_tag"): dict(
  module="供应商管理-自定义标记", bi="无（技术实现表）",
  purpose="存储自定义标记的编码、名称、类型与启用状态。",
  sentence="系统管理员在供应商自定义标记维护下登记标记编码、名称与类型，用于供应商分类维度的可配置标签定义。",
  nonbiz="是", disp="T2"),
("scs_scm","srm_draft_visible_brand"): dict(
  module="供应商管理-草稿供应商可见品牌", bi="无（技术实现表）",
  purpose="存储草稿一级供应商主键与可见品牌编码的关联（关系型配置表）。",
  sentence="采购专员在供应商注册草稿下为该供应商勾选可见品牌范围，用于供应商资料提交后可见商品范围的授权准备。",
  nonbiz="是", disp="T2"),
("scs_scm","srm_factory_group"): dict(
  module="供应商协同-工厂协同群", bi="工厂协同群信息",
  purpose="存储钉钉群的会话 ID、企业 CorpId、群名称、群类型（FACTORY/SRM）、群模板 ID、群主工号与群状态。",
  sentence="系统自动在工厂协同群建立下按供应商与工厂创建钉钉协同群并登记群会话与群主，用于供应商与工厂的日常协同沟通承载。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","srm_factory_group_brand"): dict(
  module="供应商协同-工厂协同群", bi="无（技术实现表）",
  purpose="存储群会话 ID 与品牌编码的对应关系（关系型配置表）。",
  sentence="系统自动在工厂协同群建立下把协同群与适用品牌绑定，用于 SRM 群按品牌维度的会话归属与消息分发。",
  nonbiz="是", disp="T2"),
("scs_scm","srm_factory_group_compensate"): dict(
  module="供应商协同-工厂协同群", bi="工厂协同群关系补偿信息",
  purpose="存储群创建请求的幂等键、群 ID、CorpId、群名称/类型/模板、群主、供应商/工厂/品牌编码列表、重试次数、补偿状态与失败原因。",
  sentence="系统自动在工厂协同群建立下重试写失败的群关系并登记重试次数与失败原因，用于协同群关系数据的最终一致性与故障补偿。",
  nonbiz="否", disp="NORMAL"),
("scs_scm","srm_factory_group_tier1"): dict(
  module="供应商协同-工厂协同群", bi="无（技术实现表）",
  purpose="存储群会话 ID 与一级供应商编码的对应关系（关系型配置表）。",
  sentence="系统自动在工厂协同群建立下把协同群与一级供应商绑定，用于供应商侧人员的群成员范围确定。",
  nonbiz="是", disp="T2"),
("scs_scm","srm_factory_group_tier2"): dict(
  module="供应商协同-工厂协同群", bi="无（技术实现表）",
  purpose="存储群会话 ID 与二级供应商/工厂编码的对应关系（关系型配置表）。",
  sentence="系统自动在工厂协同群建立下把协同群与二级工厂绑定，用于工厂侧人员的群成员范围确定。",
  nonbiz="是", disp="T2"),
("scs_scm","tbl_rule"): dict(
  module="供应商管理-规则引擎", bi="无（技术实现表）",
  purpose="存储业务规则的名称、编码、类型、启用状态与优先级。",
  sentence="系统管理员在供应商规则配置下登记规则编码、类型与优先级，用于供应商处罚等业务规则的统一编排与生效控制。",
  nonbiz="是", disp="T2"),
("scs_scm","tbl_rule_action"): dict(
  module="供应商管理-规则引擎", bi="无（技术实现表）",
  purpose="存储规则的动作编码、动作内容与处罚规则动作 JSON（固定金额/按级固定/公式）。",
  sentence="系统管理员在供应商规则配置下为规则定义执行动作与处罚金额计算参数，用于规则命中后处罚单的自动生成。",
  nonbiz="是", disp="T2"),
("scs_scm","tbl_rule_brand"): dict(
  module="供应商管理-规则引擎", bi="无（技术实现表）",
  purpose="存储规则编码与品牌部编码的关联及删除标识。",
  sentence="系统管理员在供应商规则配置下把规则绑定到适用品牌，用于规则按品牌范围生效。",
  nonbiz="是", disp="T2"),
("scs_scm","tbl_rule_snapshot"): dict(
  module="供应商管理-规则快照", bi="规则快照信息",
  purpose="存储规则 ID、类型/子类型、名称、版本号、完整规则快照 JSON 与哈希、匹配模式及生效起止时间。",
  sentence="系统自动在处罚单生成作业下固化所引用规则的版本快照与哈希，用于处罚单规则依据的时点留痕与版本可追溯。",
  nonbiz="否", disp="T1"),
("scs_ssp","box_factory_relation"): dict(
  module="供应商协同-箱号工厂关系", bi="箱号与工厂对应关系信息",
  purpose="存储箱号与工厂编码、工厂名称、工厂简称的对应关系。",
  sentence="仓管员在装箱作业下登记箱号对应的生产工厂，用于成品的箱号级工厂归属追溯与送检去向确定。",
  nonbiz="否", disp="NORMAL"),
("scs_ssp","im_msg_config_receiving_record"): dict(
  module="供应商协同-消息规则", bi="无（技术实现表）",
  purpose="存储消息规则的规则分类、任务批次、规则编码、群属性 JSON、发送接口与结果。",
  sentence="系统管理员在消息规则配置下按群聊/单聊规则登记接收集合与发送参数，用于供应商协同事件的钉钉群消息自动推送。",
  nonbiz="是", disp="T2"),
("scs_ssp","mysql_sequence"): dict(
  module="系统支撑-序列", bi="无（技术实现表）",
  purpose="存储数据库序列的名称、当前值与增量。",
  sentence="系统自动在序列取号下按序列名称递增当前值，用于为供应商协同单据生成数据库级连续流水号。",
  nonbiz="是", disp="EXCLUDE", reason="TECH-序列：仅序列名/当前值/增量三字段，属数据库序列实现层，无业务语义。"),
("scs_ssp","org_organ_region"): dict(
  module="供应商协同-地区信息", bi="地区信息",
  purpose="存储地区编码、代号、名称、地区类型（直营/批发）、归属类型与租户编码。",
  sentence="系统管理员在地区信息维护下登记地区编码、名称与直营/批发属性，用于供应商协同单据的地区维度取值与地区级数据归集。",
  nonbiz="否", disp="NORMAL"),
("scs_ssp","ssp_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储 SSP 模块的字典（父编码、编码、名称、数据类型、字典类型、状态与删除标识）。",
  sentence="系统管理员在 SSP 字典维护下登记字典编码与名称，用于供应商协同表单枚举值的统一取值。",
  nonbiz="是", disp="T2"),
("scs_ssp","ssp_file"): dict(
  module="系统支撑-附件", bi="无（技术实现表）",
  purpose="存储业务附件的源文件名、文件名、路径、大小、OSS 对象与桶、关联工单 ID、所属模块与文件类型。",
  sentence="系统开发人员在附件存储服务下按关联工单 ID 登记文件路径与 OSS 对象信息，用于供应商协同单据附件的统一存取。",
  nonbiz="是", disp="EXCLUDE", reason="AUX-附件：字段为文件元数据（文件名/路径/大小/OSS 对象/桶）＋关联 ID，无业务度量与业务文本，属技术附件存储层。"),
("scs_store_inspection","bas_billing_unit"): dict(
  module="基础资料-开票单位", bi="开票单位信息",
  purpose="存储开票单位的编号、名称、税率、联系人、单位类型、公司性质与本部编码。",
  sentence="财务专员在开票单位维护下登记开票单位编号、名称、税率与单位性质，用于稽查业务结算环节确定开票主体及适用税率。",
  nonbiz="否", disp="NORMAL"),
("scs_store_inspection","bas_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储通用数据字典的字典编码、名称、所属应用、层级与启用状态。",
  sentence="系统管理员在数据字典维护下登记字典编码、名称与层级，用于稽查业务表单下拉选项的统一取值来源。",
  nonbiz="是", disp="T2"),
("scs_store_inspection","sis_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储 SIS 模块的字典（父编码、编码、名称、数据类型、字典类型与删除标识）。",
  sentence="系统管理员在 SIS 字典维护下登记字典编码与名称，用于稽查业务表单枚举值的统一取值。",
  nonbiz="是", disp="T2"),
("scs_store_inspection","sis_inspection_task"): dict(
  module="门店稽查-稽查任务", bi="门店稽查任务信息",
  purpose="存储稽查任务编码、来源报价单号、商品编码、品牌、大类/款号/年/季/性别、稽查类型、是否上柜、稽查人/地点/时间、稽查状态、稽查门店与签版人。",
  sentence="质检专员在门店稽查作业下按款号与门店创建稽查任务并登记稽查类型与稽查结论，用于上柜商品的实物质量稽查执行与结果留痕。",
  nonbiz="否", disp="NORMAL"),
("scs_store_inspection","sis_inspection_task_mat"): dict(
  module="门店稽查-稽查任务SKU", bi="门店稽查任务关联SKU信息",
  purpose="存储稽查任务 ID 与商品编号、商品编码的关联。",
  sentence="质检专员在门店稽查作业下为稽查任务挂接需核查的商品编码，用于稽查范围按 SKU 粒度的明细界定。",
  nonbiz="否", disp="NORMAL"),
}
