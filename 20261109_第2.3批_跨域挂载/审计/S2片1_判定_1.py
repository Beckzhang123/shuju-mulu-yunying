# -*- coding: utf-8 -*-
# 逐表判定规格 片1 第一批（db_scm 12 + scs_cpp 29）
# 字段: module, bi, purpose, sentence, nonbiz, disp, reason
SPEC1 = {
("db_scm","bas_billing_unit"): dict(
  module="基础资料管理-开票单位", bi="开票单位信息",
  purpose="存储开票单位的编号、名称、税率、联系人、电话、单位类型（本厂/外厂/进口）、公司性质、本部编码与成本复盘报表类型。",
  sentence="财务专员在开票单位维护下登记开票单位编号、名称、税率与单位性质，用于报价与结算环节确定开票主体及其适用税率。",
  nonbiz="否", disp="NORMAL"),
("db_scm","bas_billing_unit_new"): dict(
  module="基础资料管理-开票单位", bi="开票单位信息",
  purpose="存储新版开票单位的编号、名称、税率、联系人、单位类型与本部编码（较基表缺少公司性质字段）。",
  sentence="财务专员在开票单位维护下改用新版表登记开票单位编号、名称、税率与本部编码，用于新旧开票主体过渡期的报价与结算取数。",
  nonbiz="否", disp="NORMAL"),
("db_scm","bas_code_rule"): dict(
  module="系统配置-编码规则", bi="无（技术实现表）",
  purpose="存储单据编码规则的编号、名称、规则类型、是否允许手工修改与连续取值标志。",
  sentence="系统管理员在编码规则配置下维护各单据类型的编码规则与连续取值开关，用于统一控制业务单号的生成方式。",
  nonbiz="是", disp="T2"),
("db_scm","bas_code_rule_dtl"): dict(
  module="系统配置-编码规则", bi="无（技术实现表）",
  purpose="存储编码规则按段拆分的明细（起止位、字符长度、常量值、日期格式、流水号与归零模式）。",
  sentence="系统管理员在编码规则配置下按段维护单据编码的取位、长度与流水归零方式，用于拼装符合规则的业务单号。",
  nonbiz="是", disp="T2"),
("db_scm","bas_dict"): dict(
  module="系统配置-数据字典", bi="无（技术实现表）",
  purpose="存储通用数据字典的字典编码、名称、所属应用、层级与启用状态。",
  sentence="系统管理员在数据字典维护下登记字典编码、名称与层级，用于各业务表单下拉选项的统一取值来源。",
  nonbiz="是", disp="T2"),
("db_scm","bl_bill_review"): dict(
  module="核价管理-复核单", bi="核价复核单信息",
  purpose="存储核价复核单的单据编号、状态、大类/款号/年/季/性别、品牌、报价金额、核价金额、复核金额与审核状态。",
  sentence="核价专员在报价复核作业下核对报价金额与核价金额并登记复核金额与复核人，用于确定款号级最终采购价格与审批流转。",
  nonbiz="否", disp="NORMAL"),
("db_scm","cps_dict"): dict(
  module="系统配置-核价字典", bi="无（技术实现表）",
  purpose="存储核价模块的数据字典（父编码、编码、名称、数据类型、字典类型与状态）。",
  sentence="系统管理员在核价字典维护下登记核价模块的字典编码与名称，用于核价表单枚举值的统一维护。",
  nonbiz="是", disp="T2"),
("db_scm","cps_file"): dict(
  module="系统支撑-附件", bi="无（技术实现表）",
  purpose="存储业务附件的源文件名、文件名、文件路径、大小、OSS 对象与桶、关联工单 ID、所属模块与文件类型。",
  sentence="系统开发人员在附件存储服务下按关联工单 ID 登记文件路径与 OSS 对象信息，用于各业务单据附件的统一存取与回收。",
  nonbiz="是", disp="EXCLUDE", reason="AUX-附件：字段为文件元数据（文件名/路径/大小/OSS 对象/桶）＋关联 ID，无任何业务度量或业务文本，属技术附件存储层，不承载业务对象。"),
("db_scm","cps_user_column"): dict(
  module="系统配置-页面字段", bi="无（技术实现表）",
  purpose="存储用户按页面保存的展示字段编码 JSON 数组及其列顺序。",
  sentence="系统管理员在页面字段配置下按用户工号与页面编码保存展示列集合，用于个性化页面字段布局的持久化。",
  nonbiz="是", disp="T2"),
("db_scm","mysql_sequence"): dict(
  module="系统支撑-序列", bi="无（技术实现表）",
  purpose="存储数据库序列名称、当前值递增量。",
  sentence="系统自动在序列取号下按序列名称递增当前值，用于为业务单据生成数据库级连续流水号。",
  nonbiz="是", disp="EXCLUDE", reason="TECH-序列：仅序列名/当前值/递增步长三字段，属数据库序列实现层，无业务语义。"),
("db_scm","pro_attribute_pool"): dict(
  module="基础资料管理-产品属性池", bi="产品属性池信息",
  purpose="存储产品属性池的属性编码、中/繁/英名称、输入类型（下拉/文本）、所属本部与租户。",
  sentence="商品数据管理员在产品属性池维护下登记属性编码、多语言名称与输入方式，用于商品属性录入时的可选项统一供给。",
  nonbiz="否", disp="NORMAL"),
("db_scm","quoted_price_factory_relationship"): dict(
  module="报价管理-报价单工厂关系", bi="无（技术实现表）",
  purpose="存储报价单号与生产工厂编码的对应关系及删除标识（关系型配置表）。",
  sentence="采购专员在报价单编制下为报价单绑定生产工厂编码，用于报价单按工厂维度分摊生产任务与后续核价取数。",
  nonbiz="是", disp="T2"),
}
