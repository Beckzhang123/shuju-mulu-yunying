# -*- coding: utf-8 -*-
"""S4 L3 判定决策数据（第2.2批 72 表·11 库）
每行一条人工/规则裁定记录，键=(数据库名, 表英文名称)。
字段：l3=归属 L3 全路径；kind=候选类型；chan=判定通道；conf=置信度；note=依据补充
通道取值：T4沿用既有L3 / T1报告数据挂靠 / T2只建L4 / T3关系表挂靠 / T5新增L3候选 / SP3转S5 / EXCLUDE出流程
依据铁律：R-A30 禁表名自证（依据须来自 614 在册/目录 L4/字段属性交集，非表名直译）
       R-A32 同名异位裁决（L3 在册且语义相符→降 L4 挂其下，不新建 L3）
       R-N4 同名跨域≠旧名（锚点跨 L1/L2 时不采信，按 S0 域出口判）
       E11② 「无法实测」≠「0 命中」
       SP2 T5 全自动裁定·人工上呈 0；SP3 无法判定转 S5 不挂起
"""

# ---- 新建 L3 候选（T5·SP2 全自动裁定） ----
NEW_L3 = {
    '数据标注产线': dict(
        conf='中',
        why='簇内 4 表（data_batch_relation/line_process_node_instance/produce_activity_node/strategy_node_instance）'
            '同属 ai_label 标注引擎：task_id/batch_id/data_record_id 三键同构、line_process_node_instance 具 '
            'line_status/handle_status 工序状态流转＋check_operator 质检人＋round_no 轮次、strategy_node_instance 具 '
            'duty_operator 责任人＋activity_status，produce_activity_node 具策略节点 code/desc/领取上限——'
            '构成「标注任务→批次→工序节点→策略执行」完整加工链',
        nocover='614 权威源 614 行中 L3 名含「标注」0 条、「产线」0 条、「策略节点」0 条、'
                '「批次」仅生产库存/批次管理（物料批次，非标注）；业务目录 465 个 L3 节点名含「标注」0 个、含「产线」0 个、'
                '含「策略节点」0 个 → 目录不覆盖证明成立',
        rules='四原则全 Y：重要性（标注产线为 AI 标签生产主流程）／可实例化（25 字段级属性可落地）／'
              '唯一标识（id 主键＋node_instance 实例唯一）／稳定性（工序/策略为长期业务抽象）；'
              '分类三禁通过：非规则数据（有状态流转与责任人，非纯配置）／非报告数据（非统计汇总）／非临时簇',
    ),
    '商品评价': dict(
        conf='低',
        why='rpa_db.tbl_pdd_reviews 具 review_content/add_review_content/seller_reply_content 三处自由长文本＋'
            'item_id/item_title 商品定位＋buyer_nickname 买家＋review_image 凭证，形态为平台买家评价单（非投诉单：'
            '无投诉问题/举证/处理结果/处理状态四要素）',
        nocover='614 权威源 L3 名含「评价」0 条（「投诉单」定义限「向平台或工商提交的单据」，与评价内容载体不符）；'
                '业务目录 465 节点名含「评价」0 个（L4 层 5 个评价实体均属面试/样品评价，非商品评价）→ 目录不覆盖',
        rules='四原则：重要性 Y（平台评价为电商客服/商品运营核心反馈源）／可实例化 Y（存档 15 字段）／'
              '唯一标识 Y（id 主键＋order_no 订单关联）／稳定性 Y；三禁通过；单表簇（线索级）→ 置信低、'
              '按 SP2 自动裁定并进报备清单，不占人工上呈额度',
    ),
    '销售组织架构': dict(
        conf='中',
        why='shop_ms_se.org_organ 具 organ_level 五级枚举（1品牌部/2地区/3省区/4管理区域/5管理城市）＋'
            'organ_path 层级路径＋parent_organ_id 上级＋organ_original_no 原始编码（品牌部/地区）→ 完整组织树实体，'
            '非仅名称容器',
        nocover='614 零售 L1 下 L2 ∈ {渠道管理,门店运营,电商运营,商品管理,业务中心,其它运营} 均无组织类 L3；'
                '在册组织类 L3 为 人力资源/组织管理/内部组织（跨 L1·人事组织，非销售组织）与 '
                '商品采购/数据分发/货品组织（跨 L1·货品组织）；业务目录 465 节点无「销售组织」节点'
                '（运营组织架构表 位于 商品采购/数据分发/货品组织）→ 本域目录不覆盖（R-N4 同名跨域≠旧名）',
        rules='四原则：重要性 Y／可实例化 Y（存档 16 字段）／唯一标识 Y（organ_id＋organ_no）／稳定性 Y；'
              '三禁：非规则数据（主数据带层级）／非报告数据／非临时簇；单表簇（线索级）→ 置信中',
    ),
}

# ---- 逐表裁定 ----
DEC = {}

def d(db, tb, l3, kind, chan, conf, note=''):
    DEC[(db, tb)] = dict(l3=l3, kind=kind, chan=chan, conf=conf, note=note)

# ===== ai_label（S0=信息科技/数据管理）=====
d('ai_label','data_batch_relation','数据标注产线','新建L3候选','T5新增L3候选','中','簇#1（4 表）')
d('ai_label','line_process_node_instance','数据标注产线','新建L3候选','T5新增L3候选','中','簇#1（4 表）')
d('ai_label','produce_activity_node','数据标注产线','新建L3候选','T5新增L3候选','中','簇#1（4 表·T2 规则经节点定义，L4 挂宿主）')
d('ai_label','strategy_node_instance','数据标注产线','新建L3候选','T5新增L3候选','中','簇#1（4 表）')
d('ai_label','organization','（转 S5 终裁）','—','SP3转S5','—',
  '锚点「信息科技/安全与风险管理/功能权限控制」L2=安全与风险管理 ≠ S0 出口 L2=数据管理；'
  '614 该 L3 在册；业务目录同节点 13 个实体（角色表/用户组角色关系表/组织岗位角色关系表…）语义相符，但 E11② L2 单出口=S0，'
  'S4 不得自改 L2；且 S0 域归属为〔代决·可推翻〕→ 交 S5 建模语境定 L2 后复用在册 L3（R-N1/R-A32），不新建')
d('ai_label','user','（转 S5 终裁）','—','SP3转S5','—',
  '锚点「信息科技/安全与风险管理/身份安全控制」L2=安全与风险管理 ≠ S0 出口 L2=数据管理；'
  '614 该 L3 在册；业务目录同节点 3 个实体含「统一登录用户表」，字段 username/password/nick_login_time/source_id 语义相符；'
  'E11② L2 单出口禁自改 → S5 定 L2 后复用在册 L3')
d('ai_label','user_organization_relation','（转 S5 终裁）','—','SP3转S5','—',
  '锚点「信息科技/安全与风险管理/功能权限控制」L2 跨出口；614 该 L3 在册；业务目录同节点 13 个实体含「用户角色关系表」「用户组角色关系表」，'
  '字段 user_id/organize_id/role_name 语义相符；E11② L2 单出口禁自改 → S5 定 L2 后复用在册 L3')

# ===== cms（S0=零售/门店运营）=====
# 市场费用信息：614 在册 + 业务目录在册 4 个 L4（日常费用/渠道运营费用/立项费用/立项费用分摊）
for tb, chan, conf, note in [
 ('brand_publicity_city_month','T1报告数据挂靠','中','字段级命中「市场费用」列 market_amt/last_market_amt 与在册 L4「渠道运营费用」同义'),
 ('brand_publicity_city_year','T1报告数据挂靠','中','同上（年粒度，粒度留物理模型）'),
 ('brand_publicity_zone_month','T1报告数据挂靠','中','同上（地区粒度）'),
 ('brand_publicity_zone_year','T1报告数据挂靠','中','同上（地区年粒度）'),
 ('brand_publicize_annual','T4沿用既有L3','中','NORMAL 报告主表（非 T1·非纯汇总）：current_expense/same_period_expense 市场费用族与在册 L4 同义'),
 ('expence_progress_city_month','T1报告数据挂靠','中','expence_amt 总费用=日常费用+立项费用，直接点名在册 L4「日常费用」「立项费用」'),
 ('expence_progress_city_year','T1报告数据挂靠','中','同上（年粒度）'),
 ('expence_progress_zone_month','T1报告数据挂靠','中','同上（地区粒度）'),
 ('expence_progress_zone_year','T1报告数据挂靠','中','同上（地区年粒度）'),
 ('expence_summary_city_month','T1报告数据挂靠','高','daily_expence_amt=日常费用、project_expence_amt=立项费用，逐列命中在册 L4 两名'),
 ('expence_summary_city_year','T1报告数据挂靠','高','同上（年粒度）'),
 ('expence_summary_zone_month','T1报告数据挂靠','高','同上（地区粒度）'),
 ('expence_summary_zone_year','T1报告数据挂靠','高','同上（地区年粒度）'),
 ('market_vm_analysis','T4沿用既有L3','高','NORMAL 分摊事实：cost_amount 费用金额+fiscal_year 费用财年+years_month 分摊年月，与在册 L4「渠道运营费用」属性面覆盖 0.46'),
 ('market_vm_city_month','T1报告数据挂靠','中','market_vm 族单店市场投入，按管理城市月粒度'),
 ('market_vm_city_year','T1报告数据挂靠','中','同上（年粒度）'),
 ('market_vm_zone_month','T1报告数据挂靠','中','同上（地区粒度）'),
 ('market_vm_zone_year','T1报告数据挂靠','中','同上（地区年粒度）'),
 ('market_vm_efficiency','T1报告数据挂靠','中','class_s/a/b/c_single_investment 分级单店投入，属市场费用信息下 VM 陈列投入口径'),
]:
    d('cms', tb, '零售/门店运营/市场费用信息', '在册L3', chan, conf, note)

# 市场费用项目信息：614 在册 + 业务目录子树 0 个 L4（L4 缺口，L3 不缺）
for tb in ['anniversary_linkage_annual','exhibit_sell_monthly_efficiency',
           'exhibition_sale_detail_zone_month','exhibition_sale_detail_zone_year',
           'exhibition_sale_head_city_month','exhibition_sale_head_city_year',
           'exhibition_sale_head_zone_month','exhibition_sale_head_zone_year',
           'expence_details_zone_month','expence_details_zone_year',
           'linkage_anniv_city_month','linkage_anniv_city_year',
           'linkage_anniv_zone_month','linkage_anniv_zone_year']:
    note = ('展卖/多品联动-周年庆项目口径：head_type 枚举「1-展卖分析,2-多品联动&周年庆分析」直接落项目类；'
            '614 该 L3 定义含「项目科目对照/项目主题/项目立项」，业务目录子树 0 个 L4（L4 缺口）'
            if 'exhibition_sale_head' in tb else
            ('项目实际费用三分解：head_project_expence_amt 总部主导项目+zone_project_expence_amt 地区主导项目，逐列落项目口径'
             if 'expence_details' in tb else
             '展卖/联动项目投入产出：项目天数/渠道数/费用-成本-利润三元组，614 该 L3 定义含项目立项与项目对照'))
    d('cms', tb, '零售/门店运营/市场费用项目信息', '在册L3', 'T1报告数据挂靠', '中', note)

d('cms','rival_channel_follow','（转 S5 终裁）','—','SP3转S5','—',
  '锚点「零售/门店运营/门店竞品信息」与字段面实质冲突：字段 31 项为零竞品属性（无竞争品牌编码/名称/LOGO/排名），'
  '实为六类渠道（百货/购物中心/街铺/奥特莱斯/折扣/其他）商场数-录入数-录入占比结构统计；'
  '614 全库无「渠道结构」类 L3、业务目录无对应节点；表中文名「竞品渠道跟进表」与 BI「竞品渠道结构覆盖」亦不一致 → 证据严重冲突，转 S5')

# ===== etcloud（S0=财务管理/税务管理）=====
d('etcloud','ivat_collect_batch','财务管理/税务管理/进项发票信息','在册L3','T4沿用既有L3','高',
  '字段 collect_type/req_tax_period/req_auth_status 为进项采集业务参数＋collect_status 采集状态流转；'
  '614 该 L3 在册；业务目录同节点 27 个实体含「进项发票电子底账采集配置」「进项影像导入批次」，业务目录同子树在册')
d('etcloud','sb_mb_dq_r','财务管理/税务管理/税务申报信息','在册L3','T2只建L4','高',
  '模板×地区关系（ruuid/mbuuid/sfdq_dm）：T2 规则数据不建 L3，L4 挂申报模板域；'
  '614 该 L3 在册；业务目录同节点 116 个实体含「申报附列资料」「增值税申报附列资料配置」，字段中文名命中在册 L4 名')
d('etcloud','sb_mbkpz','财务管理/税务管理/税务申报信息','在册L3','T3关系表挂靠','高',
  '关系/配置实体（mbuuid/sbzl_dm/zsxm_dm/impl/bwmb）：T3 关系实体挂后出现对象；'
  '614 该 L3 在册；业务目录同节点 116 个实体含「增值税-申报配置信息」')
d('etcloud','sb_org_mb_r','财务管理/税务管理/税务申报信息','在册L3','T2只建L4','高',
  '机构×模板启用关系（org_id/mbuuid/sfdq_dm/flzljylist）：T2 规则数据；614 该 L3 在册；业务目录同节点 116 个实体含「申报附列资料机构启用关系」同名近义')
d('etcloud','sms','（出流程·不判 L3）','—','EXCLUDE出流程','高',
  'S2 终裁 EXCLUDE（无业务归属技术表）：R-A21 判定顺序首位，S4 不改判；字段仅 id/sender/receiver/smscontent/receivetime 五元')
d('etcloud','sys_check_rule','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5】属性交集 0 项＋无字段中文名命中在册 L4，'
  '原依据「系统=E税云申报＋配置骨架字段」属系统语境而非字段语义实证（R-A30 罚面）；'
  '原锚点「信息科技/IT产品构建和管理/应用管理」跨 L1（≠S0 财务管理）不采信（R-N4）；'
  'S5 需字段级采集后复核宿主（候选面留档：614「税务申报信息」在册；业务目录「税务申报信息」同节点 116 个实体含「增值税-申报配置信息」「个税配置」）')
d('etcloud','sys_organization','财务管理/税务管理/税务申报信息','在册L3','T2只建L4','中',
  '原锚点「财务管理/财务主数据/财务公司信息」L2 跨出口（≠S0 税务管理），按 R-N4 不采信；'
  '重判依据：字段 invoice_flag 开票标识/sale_id 销方ID/sync_flag 电子档案同步＋org_* 机构树，为纳税机构档案；'
  '614 税务申报信息子树在册 L4 含「增值税--纳税人基本信息」')
d('etcloud','sys_region_department','财务管理/税务管理/税务申报信息','在册L3','T2只建L4','中',
  '【承接 S3 转S5 第1行·终裁】S3 转出理由为实质属性仅 2 项（department_no/region_no）；'
  'S4 补强：双列均为申报组织支撑维度键（部门编码×区域城市编码），属 T2 关系/配置类，'
  '不建 L3、L4 挂申报组织域；614 该 L3 在册；业务目录同节点 116 个实体含「申报附列资料机构启用关系」「地区管理城市」同族 → L3 可定，终裁关闭')
d('etcloud','sys_server_sync_batch','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5】属性交集 0 项＋无字段中文名命中在册 L4，'
  '原依据 sync_type/sync_state/request_num/sync_num 任务计数仅证「同步任务」性，落税控设备申报域为推断而非字段语义实证；'
  '原锚点「信息科技/运维管理/应用系统」跨 L1 不采信（R-N4）；'
  'S5 需字段级采集后复核宿主（候选面留档：614「税务申报信息」在册；业务目录「税务申报信息」同节点 116 个实体含「增值税申报任务跟踪（1.0）」「个税申报任务跟踪」同族）')

# ===== ias（S0=零售/电商运营）=====
d('ias','bs_ai_document_image','（出流程·不判 L3）','—','EXCLUDE出流程','高',
  'S2 终裁 EXCLUDE（资源定位+处理状态，无业务主体）；S4 不改判')
d('ias','bs_pro_keyword_seg_rel','零售/电商运营/商品（电商）','在册L3','T4沿用既有L3','高',
  '原锚点「商品采购/管理商品目录/商品信息」跨 L1，按 R-N4 不采信；重判依据：'
  'search_keyword＋attr_no/attr_name/attr_value_code/attr_value_name＋product_no＋period_sdate（自然周），'
  '属性编码/属性值编码/属性名称三列落商品属性体系；614「商品（电商）」在册、业务目录同节点在册 28 个 L4 含'
  '「商品属性信息」「属性值库信息」「属性项对应信息」→ 属性面同族承接口径成立')

# ===== lemai_db（S0=零售/电商运营）=====
d('lemai_db','tbl_lemai_copywriting_export','（出流程·不判 L3）','—','EXCLUDE出流程','高',
  'S2 终裁 EXCLUDE（导出操作留痕：biz_code/employee_no/create_user+tenant_id，无业务主体）；S4 不改判')
d('lemai_db','tbl_lemai_detail_task_label','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5·承接 S3 第2行改判】S3 转出理由为实质属性仅 1 项（detail_task_id）；'
  'S4 复核 label_item/label_value 与在册 L4 属性交集仍 0 项、无字段中文名命中在册 L4，'
  '「标签键值对→素材标签宿主」为语义推断非属性实证 → 撤销终裁关闭，转交 S5 终裁'
  '（候选面留档：614 该 L3 在册；业务目录同节点 15 个实体含「商品图片标签」「图片标签库」）')
d('lemai_db','tbl_lemai_history_point_data','零售/电商运营/商品营销素材','在册L3','T4沿用既有L3','高',
  '【承接 S3 转S5 第3行·终裁】S3 转出理由为实质属性仅 2 项（content/sub_biz_code）；S4 补强：'
  'content 为自由长文本文案正文（核心业务语料），BI「营销文案生成素材」非表名复述；'
  '614「商品营销素材」定义含「文案、详情图模板」，业务目录同节点在册 L4 含「商品营销文案库」→ 直接同族，L3 可定，终裁关闭')

# ===== retail_pgs（S0=零售/门店运营）=====
d('retail_pgs','assignment_info','零售/门店运营/练货信息','在册L3','T4沿用既有L3','中',
  '过款任务（status/good_type/cycle_type/source_type 四枚举＋good_num/round/delay_days 任务度量）属练货系统任务下派；'
  '614「练货信息」在册（定义：店员基于商品FAB练货），业务目录同节点 0 个 L4（L4 缺口，S7 需落地）')
d('retail_pgs','dictionary','零售/门店运营/练货信息','在册L3','T2只建L4','低',
  '原锚点「信息科技/IT产品构建和管理/产品任务管理」跨 L1，按 R-N4 不采信；'
  '重判依据：通用键值字典（dictionary_key/dictionary_value＋text_flag 控件渲染＋personalization），T2 规则数据不建 L3；'
  '宿主随库主对象（零售商品练货系统），L4 挂宿主待 S5 复核（承 S3「机裁＋S5定宿主」标记）')
d('retail_pgs','practice_good_record_report','零售/门店运营/练货信息','在册L3','T4沿用既有L3','中',
  '字段 dimension_key/dimension_value＋exist_flag 提及标识＋text 测评文本构成测评结果三要素；'
  'BI「店员练货掌握度评价」与表中文名「练货测评表」形态不同（非表名复述）；614 练货信息定义含练货掌握，同族成立')

# ===== rpa_db（S0=零售/电商运营）=====
d('rpa_db','tbl_jd_penalty_report','零售/电商运营/赔付信息','在册L3','T4沿用既有L3','高',
  'penalty_id 违约单号＋penalty_amount 违约金额＋compensate_way 赔付方式＋appeal_end_time 申诉截止构成标准赔付单据；'
  '614「赔付信息」在册、业务目录同节点在册 3 L4 含「京东赔付单记录」（表即京东渠道，同名同族）')
d('rpa_db','tbl_pdd_reviews','商品评价','新建L3候选','T5新增L3候选','低','簇#2（单表·线索级）')
d('rpa_db','tbl_rpa_processing_result','（出流程·不判 L3）','—','EXCLUDE出流程','高',
  'S2 终裁 EXCLUDE（table_name＋三时间戳的调度执行留痕，无业务主体）；S4 不改判')
d('rpa_db','tbl_tm_pxi_item_list','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5】item_id/item_title/problem_val/trading_val/pxi_score/pxi_rank '
  '与在册 L4 属性交集 0 项、无字段中文名命中在册 L4，「商品维度实测→商品主数据域承接」为语义推断非属性实证；'
  'S5 需字段级采集后复核宿主（候选面留档：614 该 L3 在册；业务目录同节点 28 个实体（商品SKU/SPU/属性族））')

# ===== scs_cpp（S0=商品采购/工程项目采购）=====
d('scs_cpp','biz_project_oaprocess_main','商品采购/工程项目采购/工程项目结算','在册L3','T4沿用既有L3','高',
  'project_id/project_no 项目主键＋pay_status/pay_time/oa_pay_workflow_no 付款链＋doc_status 审核状态；'
  '614「工程项目结算」在册、业务目录同节点在册 25 L4 含「付款申请单主信息」「应付单主信息」「对账单主信息」，属性面覆盖 0.49 全场最高')
d('scs_cpp','biz_project_plan','商品采购/工程项目采购/工程项目设计与执行','在册L3','T4沿用既有L3','高',
  'plan_start_date/plan_end_date 与 actual_start_date/actual_end_date 计划-实际双口径＋project_stage_code 项目阶段；'
  '614「工程项目设计与执行」在册、业务目录同节点在册 23 L4 含「施工计划信息」「项目供应商施工计划任务清单信息」同族')
d('scs_cpp','cpp_dict','商品采购/工程项目采购/工程项目采购订单','在册L3','T2只建L4','低',
  '通用编码字典（parent_code/code/name/udf1/udf2/code_type+del_flag），T2 规则数据不建 L3；'
  '宿主取 614 该库主链核心单据（「工程项目采购订单」定义＝下单环节核心单据），业务目录该 L3 子树 0 个 L4（L4 缺口）；L4 挂宿主待 S5 复核')
d('scs_cpp','nc_org_orgs','（转 S5 终裁）','—','SP3转S5','—',
  '【承接 S3 转S5 第4行·继续转交】S4 复核未能定论：字段 id/code/name/update_time/createtm 五项，实质属性 0（全为标识+审计）；'
  '614「工程项目需求」定义为需求申请单族（需求申请单主信息/可行性任务单…），与「NC 下发项目组织主数据」语义不符；'
  '614 在册组织类对象位于 商品采购/数据分发/货品组织（跨 L2，E11② 禁自改），R-N4 同名跨域≠旧名 → 交 S5 建模语境定 L3/L4 归属')

# ===== scs_qms（S0=生产制造/品质控制）=====
d('scs_qms','scmp_dict','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5】通用编码字典（parent_code/code/name/code_type/type/order_no+status），'
  '与在册 L4 属性交集 0 项、无字段中文名命中在册 L4，「T2 规则数据＋域默认宿主」不构成 R-A30 字段证据；'
  'S5 需按业务语境复核宿主（候选面留档：614 该 L3 在册；业务目录同节点 7 个实体（来料检验单/通知单/质量反馈单族））')

# ===== scs_ssp（S0=生产制造/生产采购管理）=====
d('scs_ssp','ssp_dict','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5】通用编码字典（parent_code/code/name/code_type/type+del_flag），'
  '与在册 L4 属性交集 0 项、无字段中文名命中在册 L4；原锚点「生产制造/生产采购管理/成品采购订单」经复算不在 614'
  '（614 该名属 商品采购/采购履行交付），按 S0 域出口默认宿主「生产供应商」不构成 R-A30 字段证据；'
  'S5 需按业务语境复核宿主（候选面留档：614「生产供应商」在册；业务目录「生产供应商」同节点 2 个实体）')

# ===== shop_ms_se（S0=零售/渠道管理）=====
d('shop_ms_se','base_dict_list','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5】通用键值关联字典（dict_code/field_name/field_value），'
  '与在册 L4 属性交集 0 项、无字段中文名命中在册 L4；原锚点「信息科技/IT产品构建和管理/产品任务管理」跨 L1 不采信（R-N4），'
  '「库主对象默认宿主店铺信息」不构成 R-A30 字段证据；'
  'S5 需按业务语境复核宿主（候选面留档：614「店铺信息」在册；业务目录「店铺信息」同节点 40 个实体）')
d('shop_ms_se','im_project','零售/渠道管理/开改关店可行性申请','在册L3','T4沿用既有L3','中',
  'feasibility_no 可行性申请编号＋shop_apply_no 店铺可行性申请编码＋apply_type 枚举（新开店/调改店/关店/展特卖新开店）'
  '＋estimate_open_date/finish_date/arrival_date 里程碑，直接落可行性申请域；'
  '614「开改关店可行性申请」在册（定义＝新开和调改店可行性申请，含可行性申请编码/申请类型/大区/品牌部/渠道大类/审批状态），'
  '业务目录同节点 7 L4 含「关店可行性申请」「开改店可行性平面图」；'
  '注：属性面对「店铺信息」（40 L4）覆盖更高（0.59），但业务主体为「开店项目/可行性申请」而非店铺主数据 → 按语义精准者取本 L3（R-N2）')
d('shop_ms_se','org_organ','销售组织架构','新建L3候选','T5新增L3候选','中','簇#3（单表·线索级）')
d('shop_ms_se','org_organ_region','（转 S5 终裁）','—','SP3转S5','—',
  '【MUL-200 必改②·R-A30 罚面处置·宿主证据不足降转S5·承接 S3 第5行改判】S3 转出理由为实质属性 0 项；'
  'S4 复核 region_id/region_no/region_code/region_name 与在册 L4 属性交集仍 0 项、无字段中文名命中在册 L4，'
  '「标识列即地区名录」为语义推断非属性实证 → 撤销终裁关闭，转交 S5 终裁；'
  '⚠跨 L2：本表 S0 出口 L2=渠道管理，而在册候选「零售/电商运营/行政区域」位 L2=电商运营，L2 落位一并交 S5 建模语境核定'
  '（候选面留档：614 该 L3 在册；业务目录同节点 5 个实体（定义＝地址库省市区）含「基础行政区域信息」；R-A3 同 L1 同名合并，不新建）')
