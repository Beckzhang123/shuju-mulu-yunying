#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片A（cms 98 表）判定表：新面 64 表逐表判定。
键＝表英文名；值＝(功能模块, BI业务项, 表的作用, 一句话业务场景, 终裁处置, 判据层, 排除理由, 仲裁依据)
沿袭面 34 表不在此表（沿用 2.2 批 PASS 结论，由执行脚本从 2.2 产物取）。
规则版本：K16@4c261fd（R-A41 唯一入口 / R-A42 快照族 / R-A43 消息族 / R-A45 报表看内容 / R-A40 字典三层 / R-N14 三类分流）
"""

M = 'S2_片A_判定表'

NEW = {}


def add(name, mod, bi, role, scene, final, layer, arb, excl=''):
    NEW[name] = dict(mod=mod, bi=bi, role=role, scene=scene, final=final,
                     layer=layer, arb=arb, excl=excl)


# ── 基础资料 / 字典族 ─────────────────────────────────────────────
add('bip_bd_exchangerate', '汇率管理', '币种汇率行情',
    '存储按报价日期、汇率方案与源币种/目的币种登记的汇率值、汇率类型、启用状态与来源系统标识。',
    '财务专员在汇率行情维护场景下按报价日期与币种对登记汇率值与汇率类型，用于跨境采购与结算的价格折算。',
    'NORMAL', 'L2-业务事项+度量',
    'R-A44 汇率两层（行情面）：字段含报价日期 quotationdate＋源/目的币种＋汇率 exchangerate＋汇率类型，属市场汇率事实而非企业自定规则；R-A45 复核无报表关键词、含业务事项键与汇率度量 → NORMAL（不落「汇率设置」规则面）。')

add('brand_unit', '基础资料管理', '品牌部信息',
    '存储品牌部编号、代号、中文名、简称、默认运营组织编码、状态、本部编码与所属品类。',
    '品牌管理员在品牌部建档维护场景下登记品牌部编号、代号与所属品类，用于品牌经营口径的组织归属与预算编制。',
    'NORMAL', 'L2-业务主体键',
    '主数据：字段含 brand_unit_no/code/name/name_short/operate_no/status/organ_type_no/brand_category，业务主体键唯一且可实例化，零度量、非报表、非技术字典 → NORMAL。')

add('brand_unit_sequence', '基础资料管理', '品牌部信息',
    '存储品牌部英文名、预算品牌部门名称与展示序号，作为品牌部档案的排序与预算部门口径扩展。',
    '品牌管理员在品牌部展示排序维护场景下维护品牌部英文名、预算部门名称与序号，用于预算报表的品牌排列与部门口径对应。',
    'NORMAL', 'L2-业务主体键',
    'R-A21b 正则误命中排除：表名 sequence 被 TECH-序列 捕获，但字段无 current_val/increment_val 等数据库序列要素，实为品牌部档案的英文名/预算部门名/序号扩展（含业务主体键 brand_unit_no＋多属性）→ NORMAL（同 2.3 批 field_sequence 先例）；与 brand_unit 字段 diff 交集 10、各自独有 7，非全等副本。')

add('bsgroups', '基础资料管理', '业务组信息',
    '存储业务组编号、名称、状态与租户信息，为品牌与组织提供上层业务分组。',
    '系统管理员在业务组字典维护场景下登记业务组编号与名称，用于品牌、组织等主数据的分组归类。',
    'T2', 'L3-字典三件套',
    'R-A40 技术字典：字段仅 bsgroups_no＋name＋status＋审计与租户，code+name 三件套形态、零度量零业务属性、无层级 → T2 挂靠（不建 L3/L4）；不作业务维度字典（无层级与可分析属性）。')

add('coding_rule', '基础资料管理', '单据编号规则',
    '存储各业务请求的单据前缀、当前序号、序号长度、重置模式、断号策略与抽象标志。',
    '系统管理员在单据编号规则配置场景下设置各单据的前缀、序号长度与重置模式，用于业务单据号的统一生成与断号控制。',
    'T2', 'L3-规则配置',
    '规则数据：字段为 request_id/request_name/prefix/current_serial_no/serial_no_length/reset_mode/reset_time/allow_break_no/is_abstract，属编号生成规则与运行序号，零业务度量 → T2（R-A21 规则数据）。')

add('lookup', '基础资料管理', '数据字典（码表）',
    '存储字典编码、名称、系统/普通类型、租户与时间序列。',
    '系统管理员在数据字典维护场景下登记字典编码与名称并区分系统级或业务级，用于各业务模块下拉选项的统一来源。',
    'T2', 'L3-字典三件套',
    'R-A40 技术字典主表：字段仅 code＋name＋type(1系统/0普通)＋备注＋审计，code+name 三件套、零度量零业务主体 → T2 挂靠（宿主＝字典项与业务模块）。')

add('lookup_entry', '基础资料管理', '数据字典项',
    '存储字典项编码、特征码、中英繁名称、序号、状态、默认选中标志与本部编码。',
    '系统管理员在数据字典项维护场景下登记字典项编码、名称与排序，用于业务单据下拉值与状态枚举的取值定义。',
    'T2', 'L3-字典三件套',
    'R-A40 技术字典项：字段为 lookup_entry_no/lookup_id/code/opcode/name/名称繁体/名称英文/order_no/status/default_flag，字典项定义、零度量 → T2 挂靠 lookup 主表。')

add('sys_standard', '基础资料管理', '系统参数字典',
    '存储字典编码、名称、参数级别（是否允许客户化修改）与备注。',
    '系统管理员在系统参数字典维护场景下登记参数编码与是否允许客户化，用于系统级参数选项的统一维护。',
    'T2', 'L3-字典三件套',
    'R-A40 技术字典：字段仅 lookup_code＋lookup_name＋lookup_level(0 不允许/1 允许客户化修改)＋remark＋审计，零度量零业务主体 → T2 挂靠。')

add('weekday_holiday_date_info', '基础资料管理', '工作日节假日日历',
    '存储公历与农历日期、周次、星期、是否周末与工作日、节假日类型、法定节假日与调休标志。',
    '销售分析专员在销售日历口径比对场景下按日期取工作日、节假日与调休标志，用于销售与客流分析的工作日口径折算。',
    'NORMAL', 'L2-业务维度字典',
    'R-A40 第 3 层业务维度字典：字段含公历/农历年月日、周次、weekend/workday、holiday/holiday_legal/holiday_recess/holiday_overtime，属可分析的时间维度且百丽 L3 有「法定节假日」收录先例 → NORMAL；非 code+name+sort 技术字典。')

# ── 商品主数据 ────────────────────────────────────────────────────
add('item', '商品主数据', '商品基础信息',
    '存储商品内码、编码、名称、款号、品牌、类目、颜色、尺码类别、跟高底型、牌价、供应商、上市日期与品牌属性等商品档案。',
    '商品管理员在商品档案建档场景下登记商品编码、款号、类目、颜色尺码与牌价，用于商品主数据在各业务系统的统一引用。',
    'NORMAL', 'L2-业务主体键+度量',
    '主数据：75 字段含 item_no/code/style_no/brand_no/category_no/main_color/size_kind/tag_price/sale_date/supplier_no 等业务属性与牌价度量，业务主体键唯一、可实例化 → NORMAL。')

add('item_sku', '商品主数据', '商品SKU信息（尺码与条码）',
    '存储商品的尺码分类与编码、条码、条码类型、条码状态与条码表编码。',
    '商品数据管理员在商品条码维护场景下按商品编码与尺码登记条码及条码状态，用于商品在门店与电商渠道的扫码识别。',
    'NORMAL', 'L2-业务主体键',
    '主数据：字段含 item_no＋size_kind/size_no＋barcode/barcode_type/barcode_status/barcode_no，商品尺码条码主数据、可实例化，零金额度量但含业务主体键 → NORMAL。')

# ── 组织架构 / 渠道 ───────────────────────────────────────────────
add('org_operate', '组织架构管理', '运营组织信息',
    '存储运营组织编码、名称、组织分类编码与状态。',
    '系统管理员在运营组织维护场景下登记运营组织编码、名称与分类，用于各地区运营主体的统一标识与引用。',
    'NORMAL', 'L2-业务主体键',
    '主数据：字段含 operate_no/operate_name/operate_group_no/status，运营组织实体可实例化；跨批同名 diff：本库 12 字段 vs 2.3 批 scs_cpp/scs_master_data 11 字段（差异为 time_seq），BI 根名对齐 2.3 批「运营组织信息」。')

add('org_operate_organ', '组织架构管理', '运营组织架构信息',
    '存储运营组织在地区与管理分区层级下的架构编码、层级、路径、上级组织与状态。',
    '系统管理员在运营组织架构维护场景下按地区与管理分区维护组织层级与路径，用于运营组织树在各业务口径的贯穿引用。',
    'NORMAL', 'L2-业务主体键',
    '主数据：字段含 operate_organ_no/operate_no/zone_no/managing_city_no/parent_no/organ_path/organ_level/status；与 2.3 批 scs_cpp/scs_master_data 同名表字段 diff（本库 22 vs 19，交集 16、本库独有 6、2.3 批独有 3）属跨系统分叉演化（§5 陷阱 7），各库各画像；BI 根名对齐 2.3 批。')

add('org_platform_all_unit_merge', '组织架构管理', '内外部组织单元信息',
    '存储内外部组织单元的组织编码、名称、类型、层级、负责人、所在城市、所属地区与管理分区、品牌、店铺、供应商与数据来源。',
    '系统管理员在组织中台合并维护场景下核对内外部组织单元及其归属区域与品牌，用于跨系统组织口径的统一对齐。',
    'NORMAL', 'L2-业务主体键',
    '主数据：49 字段含 unit_id/unit_code/unit_name/unit_type/level/owner_employee_code/location_city_no/managing_city_no/brand_no/store_no/outside_supplier_no/source_type，业务主体键唯一、可实例化 → NORMAL。')

add('organ', '组织架构管理', '管理城市与经营城市组织关系',
    '存储管理分区与经营城市的组织编码、名称、上级分区、城市类型与级别、组织路径与状态。',
    '系统管理员在管理城市与经营城市关系维护场景下登记组织层级与上级分区，用于销售与费用口径按城市层级的归属统计。',
    'NORMAL', 'L2-业务主体键',
    '主数据：字段含 organ_no/organ_code/name/nc_business_city_no/nc_managing_city_no/parent_no/organ_level(管理分区/经营城市)/path/status/city_level，含名称/层级/路径/状态等实体属性，非仅 ID 对 ID 关系表 → NORMAL。')

add('sales_channel', '渠道管理', '销售渠道信息',
    '存储销售渠道编码、名称、上级渠道、渠道路径、层级、渠道分类与状态。',
    '电商运营专员在销售渠道档案维护场景下登记渠道编码、层级与类型，用于各业务系统按渠道口径的销售归属与统计。',
    'NORMAL', 'L2-业务维度字典',
    'R-A40 第 3 层业务维度字典：字段含 channel_no/name/parent_id/channel_path/channel_level/channel_type，有层级结构与分类属性（可作分析维度）→ NORMAL；非 code+name+sort 技术字典。')

# ── 模板配置 / 权限 ──────────────────────────────────────────────
add('customize_template_module', '模板配置管理', '自定义模板模块配置',
    '存储自定义模板的模块编码、层级、父子关系、绑定数据库表与模块参数。',
    '系统管理员在自定义模板结构配置场景下维护模板模块编码、层级与绑定表，用于业务表单模板的模块化组装。',
    'T2', 'L3-规则配置',
    '配置数据：字段为 template_id/module_code/module_name/module_level/parent_module_id/database_table/parameter_code/sort，属模板结构定义，零业务度量零业务主体 → T2。')

add('customize_template_module_field', '模板配置管理', '自定义模板字段配置',
    '存储模板模块下字段的属性编码、字段类型、显示与必填标志、长度限制与取值范围。',
    '系统管理员在自定义模板字段配置场景下设定字段类型、是否必填与取值限制，用于业务表单字段的界面与校验定义。',
    'T2', 'L3-规则配置',
    '配置数据：字段为 field_name/field_attr_code/field_attr_name/field_type/show_flag/required_flag/length_limit/field_min_value/field_max_value，属字段定义配置，零业务度量 → T2。')

add('sid_center_power', '权限管理', '用户数据权限配置',
    '存储员工在中台的数据权限范围（大区、管理城市、经营城市、品牌、店铺、店铺二级分类、片区）、角色编码与各系统最后同步权限。',
    '系统管理员在用户权限中台维护场景下按工号配置区域、品牌、店铺与角色权限，用于各业务系统按员工职权范围的数据可见性控制。',
    'T2', 'L3-权限配置',
    'R-A21b 中文名含「权限」→T2；字段面为 employee_no＋zone_noes/manager_noes/city_noes/brand_noes/shop_noes/part_areas＋role_codes＋同步时间与 last_user_power 等，属权限配置（授权关系），零业务金额度量 → T2 挂靠。')

add('sid_center_power_lwh_20230925', '权限管理', '用户数据权限配置',
    '存储 2023-09-25 时点的中台用户数据权限快照（大区、管理城市、经营城市、品牌、店铺、店铺二级分类、角色编码与最后同步权限）。',
    '系统管理员在权限历史核查场景下回看 2023-09-25 时点的员工权限范围，用于权限变更的历史追溯与争议核对。',
    'T2', 'L3-权限配置（时点副本）',
    'R-A42 时点副本各自成行：表名命中 _20230925（_\\d{8}）→ 不判 EXCLUDE；与主表 sid_center_power 字段 diff 19 vs 22（缺 role_codes/part_areas/system_code 三列），差异仅为权限范围列裁剪，承载同一权限实体 → 处置类与主表同为 T2，挂主表同一 L4 并标「时点副本」。')

add('permission_center_power_after', '权限管理', '用户权限同步结果',
    '存储员工最终计算后的数据权限范围（大区、管理城市、经营城市、品牌、店铺、片区、角色）与同步状态、权限来源目标系统编码。',
    '系统管理员在权限同步结果核查场景下按工号与同步状态核对最终店铺权限与角色权限，用于权限下发结果的核验与失败重试。',
    'T2', 'L3-权限配置',
    'R-A21b 中文名含「权限」→T2；字段面为 employee_code＋多维权限范围编码＋role_codes＋last_sync_shop/last_sync_node＋status(初始化/失败/成功)＋permission_source，属权限计算与下发配置的落地记录，零业务金额度量；不判 EXCLUDE——非纯投递态（含权限来源与角色编码等业务归属内容，R-A43「纯投递状态」要件不成立）。')


# ── 品牌/零售营销预算（填报与目标） ───────────────────────────────
add('market_brand_budget_channel_target', '品牌营销预算管理', '品牌营销预算渠道费用',
    '存储品牌营销预算下按渠道目标名填列的渠道费用预算与排序。',
    '品牌管理员在品牌营销预算填报场景下按渠道目标填报渠道费用预算，用于品牌预算分解到渠道的编制与核对。',
    'NORMAL', 'L2-业务事项键+度量',
    'R-A45 复核：表名与中文名均未命中报表关键词；字段含预算事项键 budget_code＋渠道 channel＋费用度量 budget_fee，可按预算事项归集的预算编制数据，非纯指标聚合 → NORMAL。')

add('market_brand_budget_fill', '品牌营销预算管理', '品牌营销预算填报单',
    '存储品牌营销预算的财年、轮次、品牌部门、预算填报名称与提报审批状态。',
    '品牌管理员在品牌营销预算提报场景下按财年与轮次提交品牌预算填报单并跟踪审核状态，用于品牌预算的编报与审批流转。',
    'NORMAL', 'L2-单据主表',
    '单据主表：字段含预算编码 budget_code＋财年/轮次＋品牌部门＋填报名称＋state(待提交/待审核/驳回/已确认/已生成/作废)，有生命周期与审批态 → NORMAL（标准单据主表，不标「无业务含义」）。')

add('market_brand_direction_construct_target', '品牌营销预算管理', '品牌建设方向费用目标',
    '存储品牌建设方向各项目类型的费用科目明细与核心定位人群目标评价均分、关键信息点接收度目标。',
    '品牌管理员在品牌建设方向预算编制场景下按项目类型与方向填列各项费用与人群评价目标，用于品牌建设投入与品牌资产目标的对齐。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含预算事项键 budget_code＋项目类型/项目方向＋九项费用科目度量（设计费/拍摄制作费/授权费/代言费/线上与线下广告费/KOL 合作费/物料费/租赁费/运营费）＋target_score/receive_rate 目标值，属预算编制明细 → NORMAL。')

add('market_brand_market_direction_target', '品牌营销预算管理', '品牌营销方向费用目标',
    '存储品牌营销方向各项目类型的费用科目明细与阅读量、互动量、互动率、传播点 SOV 提升与项目整体 ROI 目标。',
    '品牌管理员在品牌营销方向预算编制场景下按项目类型填列各项费用与传播目标，用于营销投入与传播效果目标的匹配。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含预算事项键 budget_code＋项目类型/细分＋九项费用科目度量＋target_read_count/target_interaction_rate/target_roi 目标值，预算编制明细 → NORMAL。')

add('market_core_locate_crowd_ratio', '品牌营销预算管理', '品牌核心定位人群目标',
    '存储核心定位人群的人群目标描述、人群特性或指标名、类别目标与排序。',
    '品牌管理员在品牌资产目标填报场景下按预算编码登记核心定位人群及分类目标，用于品牌资产人群口径的目标设定与考核。',
    'NORMAL', 'L2-业务事项键',
    '业务事实：字段含预算事项键 budget_code＋人群目标 crowd_target＋人群特性 category＋类别目标 category_target，一条记录＝一个品牌人群目标填报实例，可按预算事项归集 → NORMAL；无金额度量但有业务事项与目标值，非纯指标聚合。')

add('market_marketing_direction_target', '品牌营销预算管理', '产品营销方向费用目标',
    '存储产品营销方向各项目类型的费用科目明细与 ROI、分级销售额档位爆款量、平均折扣、售罄率目标。',
    '品牌管理员在产品营销方向预算编制场景下按项目类型填列费用与爆款销售目标，用于产品营销资源配置与销售目标分解。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含预算事项键 budget_code＋项目类型/细分＋九项费用科目度量＋sale_target1000/500/300/100/50、avg_discount*、finish_target* 等目标值，41 字段预算编制明细 → NORMAL。')

add('market_retail_budget_fill', '零售营销费用管理', '零售营销预算填报单',
    '存储零售市场营销预算的财年、轮次、填报单位、预算填报名称、提报状态与填报类型（大区/市场营销线/ZH/MA）。',
    '营销运营专员在零售营销预算提报场景下按财年与轮次提交填报单位预算并跟踪审核状态，用于零售营销费用的编报与审批流转。',
    'NORMAL', 'L2-单据主表',
    '单据主表：字段含预算编码 budget_code＋财年/轮次＋填报单位＋state(待提交至作废)＋fill_type 枚举，有生命周期与审批态 → NORMAL；与 market_brand_budget_fill 字段 diff（16 vs 16，主体键为填报单位而非品牌部门）为不同填报口径，各自成行。')

add('market_retail_marketing_target', '零售营销费用管理', '零售营销费用目标',
    '存储零售营销各项目类型的费用科目明细与目标销售额、新增会员、召回老客及 GMV 目标。',
    '营销运营专员在零售营销费用编制场景下按项目类型填列费用与销售、会员目标，用于零售营销投入与业绩目标的对应。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含预算事项键 budget_code＋项目类型/细分＋九项费用科目度量＋target_sales_amount/target_increase_vip/target_recall_gmv 目标值，预算编制明细 → NORMAL。')

add('market_target_score_weight', '品牌营销预算管理', '目标评分权重规则',
    '存储各目标分类与项目方向下的目标大类、小类、细类、品牌自设权重、总权重与填报状态。',
    '品牌管理员在营销目标评分权重设定场景下按目标分类配置各级权重，用于项目目标达成的加权评分口径。',
    'T2', 'L3-规则配置',
    '规则数据：字段为 target_category/project_direction/project_type/target_major/target_type/target_multi＋custom_weight/weight/fill_state，权重为评分口径参数（评分卡，不可实例化为业务事件），零业务金额度量 → T2（R-A21 规则数据）。')

# ── 市场情报报告（AI 产线） ──────────────────────────────────────
add('market_mp_competitor_record_content', '市场情报管理', '竞品分析报告内容',
    '存储竞品分析记录关联的报告 JSON 快照全文（按分品类分组）。',
    '品类运营专员在竞品分析报告归档场景下按记录主键留存报告 JSON 快照，用于竞品结论的可追溯与历史版本回看。',
    'T1', 'L1.5-报告内容',
    'R-A45 字段面三分：仅 record_id（指向 market_mp_competitor_record.id）＋report_content（JSON 报告全文），零业务主体键、零业务度量、无口径定义，属加工后的报告内容本体 → T1 报告数据挂靠；不判 EXCLUDE（R-A42 快照族自成行且承载报告内容，非无业务归属技术表）。')

add('market_mp_hot_word_record_content', '市场情报管理', '热词报告内容',
    '存储热词记录关联的报告 JSON 快照全文（含矩阵、类型统计与脚注）。',
    '内容运营专员在热词分析报告归档场景下按记录主键留存报告 JSON 快照，用于热词监测结论的可追溯与历史对比。',
    'T1', 'L1.5-报告内容',
    'R-A45 字段面三分：仅 record_id＋report_content（JSON 报告全文），零业务主体键与度量 → T1 报告数据挂靠；不判 EXCLUDE（R-A42 快照族自成行）。')

add('market_mp_story_record_content', '市场情报管理', '产品故事包内容',
    '存储产品故事包记录关联的报告 JSON 快照全文（系列总览与款号分节）。',
    '内容运营专员在产品故事包归档场景下按记录主键留存报告 JSON 快照，用于商品故事内容的可追溯与跨端复用。',
    'T1', 'L1.5-报告内容',
    'R-A45 字段面三分：仅 record_id＋report_content（JSON 报告全文），零业务主体键与度量 → T1 报告数据挂靠；三张 market_mp_*_record_content 同形（均 2 字段 record_id＋report_content）按 §5 陷阱 8 同形表族全族统一口径，同判 T1。')


# ── 品牌营销预算（项目/生成/目标） ───────────────────────────────
add('marketing_brand_allocation_rule', '品牌营销预算管理', '品牌预算渠道分摊规则',
    '存储品牌预算按渠道的分摊比例与渠道名称。',
    '品牌管理员在品牌预算分摊规则维护场景下按渠道设定分摊比例，用于品牌营销费用向渠道的自动分摊。',
    'T2', 'L3-规则配置',
    '规则数据：字段仅 budget_no＋channel_code/channel_name＋ratio＋审计，零度量零业务主体，属分摊比例规则（决策/规则参数，不可实例化）→ T2。')

add('marketing_brand_budget', '品牌营销预算管理', '品牌营销项目预算',
    '存储品牌营销项目预算的财年、轮次、品牌部门、预算名称与上传生成状态。',
    '品牌管理员在品牌营销预算上传场景下按财年与轮次登记预算主档并跟踪生成状态，用于品牌预算数据的导入与生成调度。',
    'NORMAL', 'L2-单据主表',
    '单据主表：字段含 budget_no＋财年/轮次/品牌部门＋state(待上传/已上传/生成中/已生成)，有生命周期 → NORMAL（与 market_brand_budget_fill 的差异：本表为预算主档，fill 为填报单据，字段 diff 14 vs 16）。')

add('marketing_brand_budget_generation', '品牌营销预算管理', '品牌营销预算费用生成',
    '存储品牌营销预算按零售中心分组、管理分区、预算部门与年月生成的实数收入、无税收入与九项费用科目金额。',
    '财务专员在品牌营销预算费用生成场景下按部门与年月核对生成的收入与各科目费用，用于预算费用向部门月度口径的落地。',
    'NORMAL', 'L2-业务主体键+度量',
    'R-A45 复核：无报表关键词；字段含部门/品牌部/管理分区/年月/费用归属等业务主体键＋real_income/taxfree_income＋design_fee 等九项费用科目金额度量，可按部门月度事项归集 → NORMAL，非纯聚合指标表。')

add('marketing_brand_category', '品牌营销预算管理', '品牌预算费用分类',
    '存储品牌预算的费用一级、二级分类编码与名称、分类级别与费用科目编码。',
    '营销运营专员在品牌预算费用分类维护场景下登记一二级费用分类与费用科目对应，用于预算费用科目的归类与统计口径。',
    'T2', 'L3-字典三件套',
    '基础数据/字典：字段为一二级分类编码名称＋category_level＋expense_subject_no，零度量零业务主体，属费用科目分类配置 → T2 挂靠（R-A40 技术字典：不建 L3/L4）。')

add('marketing_brand_exec_nature', '品牌营销预算管理', '品牌预算执行性质规则',
    '存储品牌部各项目方向与类型的费用执行性质（明确线上/明确线下/全渠道无法区分）。',
    '品牌管理员在品牌预算执行性质设定场景下按项目方向标注费用执行渠道性质，用于预算费用线上线下归属的判定规则。',
    'T2', 'L3-规则配置',
    '规则数据：字段为品牌部/项目方向/项目类型/一二级分类＋exec_nature_no 枚举（明确线上/明确线下/全渠道无法区分），零度量，属费用归属判定规则 → T2。')

add('marketing_brand_generation_base', '品牌营销预算管理', '品牌营销预算生成基础收入',
    '存储按零售中心分组、管理分区、预算部门与年月归集的实数收入与无税收入基础数据。',
    '财务专员在品牌预算生成准备场景下按部门与年月核对实数收入与无税收入基础数据，用于预算费用分摊的收入基数核定。',
    'NORMAL', 'L2-业务主体键+度量',
    'R-A45 复核：字段含部门/品牌部/管理分区/年月业务主体键＋real_income/taxfree_income 收入度量，属收入基础事实（可归集到部门月度事项）→ NORMAL；与 marketing_brand_budget_generation 字段 diff 26 vs 43，差异为本表不含九项费用科目列，属生成前的收入基础面，各自成行。')

add('marketing_brand_sale_correlation', '品牌营销预算管理', '品牌营销项目销售目标',
    '存储品牌营销项目的全季 ROI、指定商品销售额、全渠道保底与挑战销售额、同店与线上同比目标。',
    '品牌管理员在品牌营销项目目标编制场景下按项目填列销售与 ROI 目标，用于项目立项的业绩承诺与达成考核。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含预算/项目主体键 budget_no＋budget_project_no＋quarterly_target_roi/least_sale_amount/challenge_sale_amount/store_yoy/online_yoy 目标值，一条记录＝一个项目的销售目标实例 → NORMAL；与 project_sale_correlation 为预算侧/立项侧两套口径，字段 diff 14 vs 20，各自成行。')

add('marketing_brand_spread_correlation', '品牌营销预算管理', '品牌营销项目传播目标',
    '存储品牌营销项目的增量目标、整体阅读量、互动量与互动率、传播点 SOV 提升目标及品牌自定义指标。',
    '品牌管理员在品牌营销项目传播目标编制场景下按项目填列传播指标目标，用于传播投放的效果承诺与考核。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含 budget_no/budget_project_no＋increment_target/whole_read_number/interaction_rate/broadcast_sov_point 目标值＋custom1/custom2 自定义指标名值，项目级传播目标实例 → NORMAL。')

add('marketing_brand_vip_correlation', '品牌营销预算管理', '品牌营销项目会员目标',
    '存储品牌营销项目的会员拉新、召回老客与双方向合并的新增会员数及消费金额目标。',
    '品牌管理员在品牌营销项目会员目标编制场景下按项目填列拉新与召回目标，用于会员经营目标的分解与考核。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含 budget_no/budget_project_no＋new_vip_qty/new_vip_consume_amount/recall_vip_target/merge_* 目标值，项目级会员目标实例 → NORMAL。')

add('marketing_brand_year_project_plan', '品牌营销预算管理', '品牌营销全年项目规划',
    '存储品牌营销全年项目规划的项目方向、类型、细分、项目编码与名称、总费用、项目目标与起止时间。',
    '品牌管理员在品牌营销全年规划编制场景下按预算编码录入项目方向、费用与起止时间，用于全年营销项目的立项储备与排期。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含 budget_no＋budget_project_no/budget_project_name＋project_direction/type/subdivision＋budget_fee 金额度量＋budget_target＋start_date/end_date 项目周期 → NORMAL。')

# ── 项目立项 ────────────────────────────────────────────────────
add('project_allocation_dimension', '项目立项管理', '项目分摊维度参数',
    '存储分摊规则下各维度的编码名称、预算与实际规模及比例、用户调整比例与状态。',
    '营销运营专员在项目分摊维度设置场景下按规则配置各维度的预算与实际比例，用于项目费用按规模或店数分摊的参数维护。',
    'T2', 'L3-规则配置',
    '规则/配置数据：字段为 rule_no＋dimension_type/name/code＋budget_num/budget_ratio/actaul_num/actaul_ratio/adjust_ratio，比例与规模为分摊参数（配置值而非业务发生额），零行级业务事项 → T2；与 project_allocation_rule 主从（rule_no 关联）。')

add('project_allocation_rule', '项目立项管理', '项目分摊规则',
    '存储项目分摊规则编号、分摊场景（按规模/按店数）、分摊维度、双轴维度类型、线上包含标志、分摊范围与单据状态。',
    '营销运营专员在项目费用分摊规则编制场景下设定分摊场景、维度与范围并跟踪审批状态，用于项目费用向区域与店铺的自动分摊。',
    'T2', 'L3-规则配置',
    '规则数据：字段为 rule_no＋allocation_scene＋allocation_dimension＋dimension1_type/dimension2_type＋include_online＋allocation_scope＋state，属分摊规则定义（决策表，不可实例化业务事件）→ T2。')

add('project_attachment', '项目立项管理', '无（技术实现表）',
    '存储项目附件的附件名称、存储路径、完整路径、状态与钉钉空间/文件 ID、大小与类型。',
    '系统开发人员在项目附件存储场景下按项目编码与业务类型登记附件路径与钉钉文件标识，用于立项材料附件的统一存取与回收。',
    'EXCLUDE', 'L1-附件元数据',
    'R-A21 EXCLUDE（附件）：字段为文件元数据（附件名称/路径/完整路径/大小/钉钉空间ID/文件ID/文件类型）＋关联业务编码 project_no＋业务类型 bill_type，零度量零业务文本；业务语义由项目主表承载，排除不丢业务面（同 2.3 批 cps_file/cpp_file/ssp_file/md_file 口径）。',
    excl='AUX-附件：文件存储元数据（名称/路径/大小/钉钉文件ID 与空间ID/类型）＋关联业务编码＋业务类型，无任何业务度量与业务文本，属技术附件存储层。')

add('project_custom_field', '项目立项管理', '项目自定义指标字段配置',
    '存储按品牌部与项目方向定义的自定义指标字段名。',
    '营销运营专员在项目自定义指标配置场景下按品牌与项目方向登记自定义字段名，用于立项指标填报项的动态扩展。',
    'T2', 'L3-规则配置',
    '配置数据：字段为 brand_unit_no/project_direction_no/project_direction/custom_field_name＋审计，属指标字段定义配置（零度量、零实例化数据）→ T2；与 project_custom_index 为定义/取值主从。')

add('project_custom_index', '项目立项管理', '项目自定义指标值',
    '存储各立项项目在自定义指标 1-10 上填报的指标值。',
    '营销运营专员在项目立项指标填报场景下按项目录入各自定义指标值，用于立项目标的个性化指标记录与达成跟踪。',
    'NORMAL', 'L2-业务事项键',
    '业务事实：字段含项目主体键 project_no＋custom1~custom10 指标值，一条记录＝一个项目的指标填报实例（可实例化、可按项目归集）→ NORMAL；字段名为通用槽位但承载项目目标值，非技术配置（区别于 project_custom_field 的字段定义）。')

add('project_fiscal_year_fee', '项目立项管理', '项目财年费用',
    '存储各项目按财年拆分的项目费用金额。',
    '财务专员在项目财年费用拆分场景下按项目与财年登记费用金额，用于立项费用在财年间的预提与执行。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含 project_no＋fiscal_year_no＋budget_fee 金额度量，按项目财年归集的费用事实 → NORMAL。')

add('project_item_correlation', '项目立项管理', '项目关联商品与目标',
    '存储市场营销项目关联的商品内码与编号、名称、品牌与品牌部、牌价、指导折扣、销售目标与主推标志。',
    '商品企划专员在项目选品场景下按项目关联商品并设定指导折扣与销售目标，用于活动商品的选品范围与目标管理。',
    'NORMAL', 'L2-业务主体键+度量',
    '§4.3 甄别口径 #2（关联表含业务实体字段）：字段含 item_no/item_code/item_name/brand_no/brand_unit_no＋tag_price/guide_discount/sale_target_amount 度量＋push_flag，非「仅 ID 对 ID」→ NORMAL。')

add('project_oa_instance_flow', '项目立项管理', '项目OA审批流程',
    '存储项目发起的 OA 审批实例编码、表单、发起人、审批状态、起止时间、跳转地址与财年费用 JSON。',
    '营销运营专员在项目立项审批场景下发起 OA 审批并跟踪审批状态与结果，用于立项流程的流转与留痕。',
    'NORMAL', 'L2-单据流转',
    '业务流转事实：字段含 project_no＋instance_id/process_code/form_code/form_type（项目立项/品牌全年执行性质）＋user_no/user_name＋status(待审批/已审批/已拒绝/已撤销/已删除)＋apply_time/finish_time＋budget_fee，审批实例全生命周期 → NORMAL。')

add('project_related_parties', '项目立项管理', '项目相关方对应关系',
    '存储项目与参与类型（拆主项目/拆子项目）及相关方（品牌/地区/品牌+地区/总部/管理分区）的对应关系。',
    '营销运营专员在项目相关方登记场景下按项目标注参与类型与相关方范围，用于立项费用与目标的责任归属划分。',
    'T2', 'L3-关系型配置',
    'R-N14 关系型配置：字段为 project_no＋take_part_type_no＋related_parties_no＋相关方名称＋审计，零度量、两侧编码对编码 → T2 挂靠（R-A21 规则数据「关联关系表，不可实例化」）；按 R-A7 不标「无业务含义」而标「关系型配置表」。')

add('project_sale_correlation', '项目立项管理', '项目销售目标',
    '存储立项项目的活动期与全年 ROI、整体 ROI、全渠道保底与挑战销售额、同店与线上同比、MS 值、客单价、销售量与销售额目标。',
    '营销运营专员在项目立项目标编制场景下按项目填列销售与 ROI 目标，用于立项业绩承诺与达成考核。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含 project_no＋activity_target_roi/yearly_target_roi/least_sale_amount/challenge_sale_amount/store_yoy/online_yoy/sale_qty/sale_amount 目标值，项目级销售目标实例 → NORMAL。')

add('project_spare_part', '项目立项管理', '项目拆解维度对应',
    '存储项目拆解所涉主体编码、名称与主体类型（品牌/地区/财年/运营组织/管理分区）。',
    '营销运营专员在项目拆解主体登记场景下按项目登记大区、品牌等拆解主体编码，用于立项费用与目标向各级主体的拆分。',
    'T2', 'L3-关系型配置',
    'R-N14 关系型配置：字段为 project_no＋parts_no/parts_name＋parts_type（枚举品牌/地区/财年/运营组织/管理分区）＋审计，零度量、主体名称随编码带出 → T2 挂靠。R-N13 留痕：源中文名「市场营销项目配件表」中「配件」与字段形态实质矛盾（parts_type 为组织主体维度、非实物配件），定性按字段事实，源名原样保留不改写。')

add('project_spread_correlation', '项目立项管理', '项目传播目标',
    '存储立项项目的增量目标、小红书/抖音/其他平台、整体阅读量、互动量、互动率与传播点 SOV 提升目标。',
    '营销运营专员在项目立项传播目标编制场景下按平台填列阅读与互动目标，用于传播投放的效果承诺与考核。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含 project_no＋increment_target/little_red_book/tiktok/whole_read_number/interaction_rate/broadcast_rate1~3 目标值，项目级传播目标实例 → NORMAL。')

add('project_take_apart', '项目立项管理', '项目拆解单',
    '存储项目按大区拆解的拆解单、执行方编码、审核状态与是否需要工作流审核。',
    '营销运营专员在项目拆解下发场景下按大区生成拆解单并跟踪审核状态，用于立项费用与目标向区域执行方的下发与确认。',
    'NORMAL', 'L2-单据主表',
    '单据主表：字段含 project_no＋related_dtl_id＋parts_no/parts_name（大区）＋project_executor_code＋state(待提交/审核中/已驳回/已通过)＋need_workflow，有审批生命周期 → NORMAL（区别于 project_spare_part 的维度对应：本表为拆解单据本体）。')

add('project_vip_correlation', '项目立项管理', '项目会员目标',
    '存储立项项目的会员销售目标、新增会员、召回老客、新老客消费人数与金额、会销比与复购率目标。',
    '会员运营专员在项目立项会员目标编制场景下按项目填列拉新与召回目标，用于会员经营目标的分解与考核。',
    'NORMAL', 'L2-业务事项键+度量',
    '业务事实：字段含 project_no＋target_sales_amount/increase_vip/recall_customer/new_vip_consume_amount/vip_consume_ratio 目标值，项目级会员目标实例 → NORMAL。')


# ── 报价管理 ────────────────────────────────────────────────────
add('quotation_normal_category', '报价管理', '常规报价分类与预算科目对应',
    '存储常规报价的一至三级分类编码与名称、财务预算科目、到店类型与组织类型、状态。',
    '营销运营专员在常规报价分类维护场景下登记录入一至三级分类与预算科目对应，用于常规类报价明细的费用科目归集。',
    'T2', 'L3-字典三件套',
    '基础数据/字典：字段为一至三级分类编码名称＋financial_expense_account_no/name（预算科目）＋store_type/organ_type/state，零度量、零业务主体，属分类与科目映射配置 → T2 挂靠（R-A40）。')

add('quotation_sheet', '报价管理', '营销报价单',
    '存储报价单号、报价名称、创建方、运营地区、供应商、付款类型、税额、服务费、总额、状态与数据来源。',
    '营销运营专员在营销报价单编制场景下录入供应商、付款类型、服务费与总额并跟踪状态，用于营销采购报价的归集与关联立项。',
    'NORMAL', 'L2-单据主表',
    '单据主表：字段含 quotation_no＋quotation_name＋supplier_no/name＋payment_type＋tax_amount/service_fee/amount 金额度量＋state(待提交/已提交/已关联/作废)＋source，有生命周期 → NORMAL。')

add('quotation_sheet_normal', '报价管理', '常规类报价明细',
    '存储常规类报价单按项目、品牌部与一至三级分类的刊例价/单价、数量、总额、折扣与净价。',
    '营销运营专员在常规类报价明细录入场景下按项目与费用分类填列单价、数量与折扣，用于常规类营销采购的报价核算。',
    'NORMAL', 'L2-业务主体键+度量',
    '业务事实：字段含 quotation_no/project_no/promoter_code/brand_unit_no＋一至三级分类＋unit_price/qty/amount/discount/net_price 度量，报价明细实例 → NORMAL（与 quotation_sheet 主从）。')

add('quotation_sheet_specialty', '报价管理', '达人类报价明细',
    '存储达人类报价单的项目、品牌部、合作类型、投放形式、发布平台、KOL 名称与量级、报备类型、单价数量与净价。',
    '内容运营专员在达人合作报价录入场景下按项目登记 KOL、平台、量级与报价，用于达人投放的费用核算与预算对照。',
    'NORMAL', 'L2-业务主体键+度量',
    '业务事实：字段含 quotation_no/project_no/brand_unit_no＋kol_name/kol_level/publish_platform/report_type＋unit_price/qty/amount/discount/net_price 度量，达人报价明细实例 → NORMAL。')

add('quotation_spare_part', '报价管理', '报价单拆解维度对应',
    '存储报价单所涉主体编码、名称与主体类型（品牌部/地区/财年/运营组织/管理分区/子品牌）。',
    '营销运营专员在报价单主体登记场景下按报价单登记品牌部、地区等主体编码，用于报价费用向各级主体的归属拆分。',
    'T2', 'L3-关系型配置',
    'R-N14 关系型配置：字段为 quotation_no＋parts_no/parts_name＋parts_type（枚举六类主体）＋审计，零度量、名称随编码带出 → T2 挂靠；与 project_spare_part 同形（9 vs 11 字段，差异为审计列与 parts_type 枚举项）按同形表族统一口径同判 T2。R-N13 留痕：源名「配件表」与字段形态（主体拆分维度）矛盾，定性按字段事实，源名原样保留。')

add('quotation_specialty_contrast', '报价管理', '达人报价类型科目对照',
    '存储达人合作类型、投放形式、产出内容涉及品牌与财务预算科目、模式级别的对应关系。',
    '营销运营专员在达人报价科目对照维护场景下登记合作类型与投放形式对应的预算科目，用于达人类报价的费用科目自动归集。',
    'T2', 'L3-字典三件套',
    '基础数据/字典：字段为合作类型/投放形式/内容品牌编码名称＋financial_expense_account（预算科目）＋mode_level＋state，零度量，属类型与科目映射配置 → T2 挂靠。')

# ── 任务中心 ────────────────────────────────────────────────────
add('task_center_info', '任务中心', '任务中心任务信息',
    '存储任务中心的任务编码、名称、内容、接收人、计划与实际起止时间、状态、待办标志与任务类型（系统/审批/线下）。',
    '营销运营专员在营销任务跟踪场景下按任务中心查看接收人、计划与实际完成时间并更新状态，用于立项与预算任务的派发与进度跟踪。',
    'NORMAL', 'L2-业务工作项',
    '业务工作项：字段含 proj_code/task_code/task_name/task_content＋user_no/user_name 接收人＋start_date/end_date 与 actual_start_date/actual_end_date 计划实际时间＋status(未开始/进行中/已完成/已取消/删除)＋todo_flag＋task_type(0 系统任务/1 审批任务/2 线下任务) → 任务有接收人、任务内容与完成事实，属业务任务管理；不判 EXCLUDE 的依据＝不满足「排队池/异步投递态」要件（含任务内容与人工接收人，且有线下任务类型）。〔观察项：若下游认定其为通用工作流引擎表，可回炉改判〕')


assert len(NEW) == 64, f'新面判定表条数 {len(NEW)} != 64'


