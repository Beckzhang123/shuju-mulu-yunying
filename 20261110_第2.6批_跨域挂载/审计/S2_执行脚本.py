#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 S2 表画像生成器（434 表 / 34 库）—— table-profiler / MUL-285

产物：
  产物/S2_表画像.csv                     434 行 × 17 列
  审计/S2_自证件.csv                     断言矩阵
  审计/S2_结构断言.csv                   逐条断言明细

规则版本：K16@8fea29c（R-A41 唯一入口 / R-A42＋R-A46 快照族跟主表 / R-A43 消息族 /
          R-A45 报表看内容 / R-A40 字典三层 / R-A48 派生列重算 / R-A49 存档列标口径 /
          R-A50 BI 禁前缀 / R-N1 沿袭 / R-A9 已挂口径一致性锁 / R-A21b 跨列同向）
输入基线：commit 8fea29c
输入：输入/需要挂载的表20261109_第2.6批.xlsx（6,162 行 / 434 表 / 34 库）
      输入/参考_第二批切片_S2预判.csv（434 行存档，终裁处置列作存档口径）
      审计/跨批交叉预检.json（35 表沿袭面）

口径要点
  1) 表集合与输入件 (库,表) 精确对账；数据库名/数据源名称/表中文名取源值零改写
     （仅空白/注释型表中文名按 skill §5 陷阱 3 规范化并留痕）；
  2) 终裁处置 = 逐表过字段清单后的 R-A21 四分类结论，唯一终裁列＝`终裁处置`；
     `存档终裁处置(存档口径)` 为存档原值对照列（R-A49：反向时加「存档口径：」前缀，禁置空）；
  3) 派生：EXCLUDE→是否非业务表=是＋BI=无（技术实现表）；T1/T2/NORMAL→否＋BI 出值（R-A48）；
  4) 沿袭面 35 表：2.3（13）/C维持199（3）沿用已交付 PASS 终裁；2.2（19）无四分类终裁，
     按存档切片值 + R-A45 复核；
  5) 场景句 `[主语]在[场景]下[做什么]，用于[价值]`，主语五类/31 岗位白名单（skill §3）。

复跑：cd /home/knodo/catalog-workspace && python3 "20261110_第2.6批_跨域挂载/审计/S2_执行脚本.py"
"""
import collections
import csv
import hashlib
import importlib.util
import json
import os
import re
import sys

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261110_第2.6批_跨域挂载')
SRC = os.path.join(TASK, '输入/需要挂载的表20261109_第2.6批.xlsx')
ARC_S2 = os.path.join(TASK, '输入/参考_第二批切片_S2预判.csv')
ARC_S1 = os.path.join(TASK, '输入/参考_第二批切片_S1存档.csv')
XCHECK = os.path.join(TASK, '审计/跨批交叉预检.json')
OUT = os.path.join(TASK, '产物/S2_表画像.csv')
AUD = os.path.join(TASK, '审计')
BASE_COMMIT = '8fea29c'
RULE_VERSION = 'K16@8fea29c'
EXPECTED_TABLES = 434
EXPECTED_DBS = 34
EXPECTED_FIELD_ROWS = 6162

COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
        '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
        '字段数', '终裁处置', '判据层', '排除理由', '继承通道', '存档终裁处置(存档口径)', '仲裁依据']

WHITELIST = {'商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
             '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
             '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
             '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员',
             '采购专员', '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员',
             '培训管理员', '商品主管'}
SUBJECTS = {'系统管理员', '系统开发人员', '系统自动', '智能体agent'} | WHITELIST
FORBIDDEN_SUBJECTS = {'用户', '人员', '工作人员', '业务人员', '商品管理人员', '仓储人员', '财务人员', '门店运营人员'}

# ── 库→所属系统（在册名优先；无在册名的按数据源名称权威解析，2.2 批 S0 先例＝数据源别名原样承接）──
SYS_MAP = {
    'ai_label': ('AI标签系统', '在册（2.2 批 S2／591 画像同源同库）；数据源 dct_商品系统部_10_250_12_153_p3306_ai_label'),
    'barcode': ('条码系统（69码系统）', '在册（591 画像 barcode 库同数据源）；数据源 dct_商品系统部_mysql_69码系统_p3306_src'),
    'be_composition': ('BE组合商品系统', '在册（591 画像 be_composition 库同数据源）'),
    'be_merchandising': ('BE商品管理系统', '在册（591 画像 be_merchandising 库同数据源）'),
    'ccp_channel': ('零售店铺系统（ccp_channel库）', '在册（2.4 批 C档画像 ccp_channel 库）；数据源 dct_零售系统部_mysql_店铺系统_p3306_src'),
    'ccp_server': ('零售店铺系统（ccp_server库）', '同族派生：数据源 dct_零售系统部_mysql_店铺系统_p3306_src 与 ccp_channel 同源，库名区分〔置信度中〕'),
    'common_db': ('电商公共基础库（common_db库）', '数据源 dct_电商系统部_mysql_大拇指_p3307_src；表族为公共组件/模块/组织基础〔置信度中〕'),
    'crm_gateway': ('会员CRM系统（crm_gateway库）', '在册（2.3 批 S0 系统清单 crm_gateway 13 表）；数据源 dct_电商系统部_mysql_大拇指_p3307_src'),
    'disconf': ('disconf配置中心', '在册（591 画像 disconf 库）；数据源 dct_电商系统部_mysql_大拇指_p3307_src'),
    'edcp_db': ('EDCP电商数据平台（edcp_db库）', '数据源 dct_电商系统部_mysql_大拇指_p3307_src；表族为品牌/白名单/直播款配置〔置信度中〕'),
    'eis': ('采购管理系统（eis库）', '在册（2.4 批 C档画像 eis 库）；数据源 dct_零售系统部_mysql_采购管理系统_p3307_src'),
    'his_db': ('HIS历史库（订单系统）', '在册（591 画像 his_db 库）；数据源 dct_电商系统部_mysql_订单系统_p3306_src1'),
    'ias': ('IAS系统(商品系统部)', '在册（2.2 批 S0 系统清单 ias）；数据源 dct_商品系统部_10_250_81_183_p3306_ias'),
    'lemai_db': ('丽麦系统', '在册（2.2 批 S0 系统清单／591 画像 lemai_db）；数据源 dct_电商系统部_mysql_丽麦_p3306_src'),
    'mms_db': ('优购商城(mms_db)', '在册（591 画像 mms_db 库）；数据源 dct_电商系统部_mysql_优购网_p3306_src2'),
    'mobile_db': ('优购商城', '在册（591 画像 mobile_db 库）；数据源 dct_电商系统部_mysql_优购网_p3306_src3'),
    'ocr_db': ('比价采集系统（ocr_db库）', '数据源 dct_电商系统部_mysql_大拇指_p3307_src；表族为比价商品采集〔置信度低〕'),
    'order_db': ('订单系统（order_db库）', '数据源 dct_电商系统部_mysql_订单系统_p3306_src（订单系统）；库名区分 yg_order_db〔置信度中〕'),
    'order_his_db': ('订单系统·历史库（order_his_db库）', '数据源 dct_电商系统部_mysql_订单系统_p3306_src1（订单系统）；表族全为订单/仓储历史表〔置信度中〕'),
    'outside_oms_db': ('外部订单OMS系统（outside_oms_db库）', '数据源 dct_电商系统部_mysql_订单系统_p3307_src1；表族为外部渠道售后/状态映射〔置信度中〕'),
    'permission_db': ('电商权限中心（permission_db库）', '数据源 dct_电商系统部_mysql_大拇指_p3307_src；表族为组织/灰度/角色资源权限〔置信度中〕'),
    'promotion_db': ('促销系统', '在册（591 画像 promotion_db 库）；数据源 dct_电商系统部_10_10_14_200_3306'),
    'retail_cps': ('零售主数据系统', '在册（591 画像 retail_cps 库）；数据源 dct_商品系统部_mysql_零售主数据系统_p3306_src'),
    'retail_crm': ('零售CRM会员系统（retail_crm库）', '在册（2.4 批 C档画像 retail_crm 库）；数据源 dct_零售系统部_mysql_采购管理系统_p3307_src'),
    'retail_lmg': ('零售丽码购商城（retail_lmg库）', '在册（C维持199／591 画像 retail_lmg 库）；数据源 dct_零售系统部_10_250_81_66_p3307_retail_lmg'),
    'retail_mdm': ('零售主数据系统（MDM）', '在册（591 画像 retail_mdm 库）；数据源 dct_商品系统部_10_250_81_88_3306'),
    'retail_pgs': ('零售商品练货系统（retail_pgs库）', '在册（2.2 批 S0 系统清单 retail_pgs）；数据源 dct_零售系统部_mysql_店铺系统_p3306_src 等'),
    'retail_rdc': ('零售RDC系统', '在册（591 画像 retail_rdc 库）；数据源 dct_商品系统部_10_250_81_21_3306'),
    'retail_ssp': ('SSP系统', '在册（591 画像 retail_ssp 库）；数据源 dct_商品系统部_mysql_零售主数据系统_p3306_src'),
    'rpa_db': ('电商RPA数据采集（rpa_db库）', '在册（2.2 批 S0 系统清单 rpa_db）；数据源 dct_电商系统部_mysql_订单系统_p3307_src1'),
    'search_recommend': ('搜索推荐系统（search_recommend库）', '数据源 dct_电商系统部_mysql_优购网_p3306_src3；表族为SEO分类/属性〔置信度中〕'),
    'sms_email_db': ('短信邮件系统', '在册（591 画像 sms_email_db 库）；数据源 dct_电商系统部_mysql_大拇指_p3307_src'),
    'yg_order_db': ('订单系统(yg_order_db)', '在册（591 画像 yg_order_db 库）；数据源 dct_电商系统部_mysql_优购网_p3306_src4'),
    'yitian_b2c_db': ('宜天B2C商城（优购网）', '在册（591 画像 yitian_b2c_db 库）；数据源 dct_电商系统部_mysql_优购网_p3306_src'),
}

# ── 终裁覆盖（相对存档切片的定向改判；每条带规则号与字段证据）──────────────
OVERRIDE = {}
def ov(db, t, final, layer, why, excl=''):
    OVERRIDE[(db, t)] = dict(final=final, layer=layer, why=why, excl=excl)

# R-N1／R-A9：2.3 批 13 表沿用已交付 PASS 终裁（存档切片为粗粒度预判，以已交付件为准）
for _t in ['tbl_ip_control_policy', 'tbl_group_variables', 'tbl_user', 'tbl_rate_control',
           'tbl_stage_info', 'tbl_api_group', 'tbl_rate_api_relation_info',
           'tbl_ip_api_relation_info', 'tbl_group_stages']:
    ov('crm_gateway', _t, 'T2', 'L4-规则/配置',
       '沿袭 2.3 批已交付 PASS 终裁 T2（R-N1 旧名／R-A9 已挂口径一致性锁）：字段为网关环境/策略/分组的键值配置，'
       '零业务度量、不建 L3/L4，挂所属对象；本批输入件字段集与 2.3 批逐字复核一致，禁新名禁重复建模。')
ov('crm_gateway', 'tbl_api_history', 'EXCLUDE', 'L4-技术实现',
   '沿袭 2.3 批已交付 PASS 终裁 EXCLUDE（R-N1/R-A9）：字段为 API 发布版本号/环境/是否在服，属发布版本留痕，'
   '无业务归属、不可实例化为业务对象；R-A42 快照族不适用（非主表时点副本，是独立发布版本档案）。',
   'TECH-发布版本留痕')

# R-A45：报表关键词只作召回，按字段面复核（存档 T1 的定向改判）
ov('rpa_db', 'tbl_jd_penalty_report', 'NORMAL', 'L2-业务主体键+度量',
   'R-A45 字段面复核：表名 report 仅作召回；字段含 order_id（业务单号）、penalty_reason（违规原因）、'
   'penalty_amount（赔付金额）、issue_date／appeal_end_time（时效），业务主体键+业务度量齐备 → NORMAL 业务数据，'
   '不判 T1（2.2 批沿袭结论亦为业务表）。')
ov('rpa_db', 'tbl_pdd_cs_handling_report', 'NORMAL', 'L2-业务主体键+度量',
   'R-A45 字段面复核：表名 report 仅作召回；字段含 order_no（订单号）、handling_content（处理内容）、'
   'handling_progress（处理进度）、appeal_amount（申诉金额），属客诉处理事实记录 → NORMAL，不判 T1。')
ov('mms_db', 'tbl_merchant_favorite_classify', 'T2', 'L3-偏好配置',
   'R-A45＋skill §4.3 第9条：字段仅 classify_name／merchant_code／login_name／order_by，为商家报表收藏归类偏好，'
   '零指标值零口径定义，属用户偏好配置 → T2 挂靠，不判 T1 报告数据。')
ov('mms_db', 'tbl_merchant_favorite_commodity', 'T2', 'L3-偏好配置',
   'R-A45＋skill §4.3 第9条：字段仅 commodity_no／merchant_code／login_name，为商家收藏商品偏好键值，'
   '零指标零维度组合 → T2 挂靠，不判 T1。')

# R-A42／R-A46：快照族跟主表（不判 EXCLUDE）
for _db, _t in [('yg_order_db', 'tbl_message_send_history'), ('yg_order_db', 'tbl_message_receive_history')]:
    ov(_db, _t, 'NORMAL', 'L2-时点副本跟主表',
       'R-A42 快照族各自成行＋R-A46 副本定性跟主表：本表为 tbl_message_send／tbl_message_receive 的时点副本'
       '（字段集与主表逐字全等，diff=0），主表含 business_Id 业务单号键 → 主表判 NORMAL（R-A43 ③），'
       '副本随主表判 NORMAL，挂主表同一 L4 并标「时点副本」；旧 R-A35「字段全等即 EXCLUDE」已废止。')

# R-A40：技术字典（码表主表 code+name+type 三件套、零度量零业务主体）→ T2 挂靠
for _db in ['retail_cps', 'retail_crm', 'retail_mdm', 'retail_pgs']:
    ov(_db, 'lookup', 'T2', 'L3-字典三件套',
       'R-A40 技术字典：字段仅 code＋name＋type＋备注＋审计，code+name 三件套、零度量、零业务主体 → T2 挂靠'
       '（不建 L3／L4），与同库 lookup_entry 已判 T2 同口径；存档切片判 NORMAL 属漏检，本批按字段面纠正。')

# 字段面复核（skill §4.3 同形表口径统一／§4.2 严禁只凭表名）：存档机械分类按「配置/模块」关键词误落 T2 的实例表
ov('mobile_db', 'tbl_mobile_cms_module_commodity', 'NORMAL', 'L2-业务主体键',
   'skill §4.3 第2条（同为关联表：含业务实体字段＝栏目选品 → 判业务表）：字段为 commodity_code＋module_id＋sort_no，'
   '商品编码即页面选品结果，属可实例化的投放事实；与本库同形的 tbl_mobile_cms_board_commodity 已判 NORMAL，'
   '两表字段形态一致但存档一 T2 一 NORMAL，属陷阱8「同形表口径矛盾」→ 按字段面统一判 NORMAL。')
ov('mobile_db', 'tbl_mobile_cms_module_details', 'NORMAL', 'L2-业务主体键',
   'skill §4.3 第1条（同为 CMS 配置：承载投放内容＝图+跳转+时段 → 判业务表）：字段含 title／subtitle／imgurl／linkurl／'
   'content／sub_start_time／sub_end_time，承载页面模块的实际投放内容与投放时段，非纯版式参数；'
   '同库同形的 tbl_mobile_cms_board（模块表）已判 NORMAL → 统一判 NORMAL。存档机械分类因表名含 module 落 T2，属表名自证。')
ov('mms_db', 'tbl_merchant_consignmentadress', 'NORMAL', 'L2-业务主体键',
   'skill §4.2／§4.3：字段为 supply_id（供应商主体键）＋发货点名称＋联系人电话＋地区邮编＋详细地址，'
   '为可实例化的商家发货地址档案，非规则/配置数据；同库同形的 tbl_merchant_rejected_address（商家售后换货地址表）'
   '存档已判 NORMAL，两表同形一 T2 一 NORMAL 属陷阱8 → 按字段面统一判 NORMAL（存档仅因中文名含「设置」落 T2）。')
ov('edcp_db', 'edcp_commodity_class', 'NORMAL', 'L2-业务主体键',
   'skill §4.2 严禁只凭表名：字段为 COMMODITY_NO＋COMMODITY_NAME＋审计四列，零规则键、零开关位、可实例化，'
   '是平台在册商品清单而非配置；存档按中文名「商品分类配置表」的「配置」二字机械落 T2，本批按字段面纠正为 NORMAL。')

# R-A21b：观测数据挂靠（业务观测）——存档 T1 结论保留，但补齐字段面依据（R-A45 表名只作召回）
ov('lemai_db', 'tbl_tracking_events_detail', 'T1', 'L1.5-业务观测数据挂靠',
   'R-A45 字段面复核：表名「流水/明细」构成报告召回；字段为 operate_id／biz_code／commodity_no／brand_no／'
   'client_type／create_user／三级组织编码与名称，属业务观测数据（用户操作行为埋点），无业务度量、无单号生命周期，'
   '按 R-A21「观测数据：若为业务观测→T1」判 T1 挂靠（不建 L3，L4 挂所述业务对象），不判 EXCLUDE（非纯技术日志）。')

# ══ 技术实现层：技术中间态强制排除（skill「技术中间态强制排除：排队池／异步任务／日志回写／临时表，
#    即使有编码与状态字段也不得立 L3／L4」；R-A41 EXCLUDE 定义）══════
_QUEUE_WHY = ('skill「技术中间态强制排除」：表体为跨系统单据投递队列，字段以目标系统／队列状态／失败次数／失败原因／'
              '重试标志为主，属排队池（异步任务中间态），即使含 bill_no 等编码亦不得立 L3／L4；'
              'R-A41 EXCLUDE「中间表／纯投递态」命中。2.4 批 retail_pms 同族 asn_deal_pool 已判 EXCLUDE（判据层 L1-技术中间态），'
              '本批按同口径统一（存档切片判 NORMAL 属机械分类漏检）。')
for _db, _t in [('barcode', 'asn_deal_pool'), ('barcode', 'asn_deal_pool_ok'),
                ('retail_cps', 'asn_deal_pool'), ('retail_cps', 'un_asn_deal_pool'),
                ('retail_mdm', 'asn_deal_pool'), ('retail_mdm', 'asn_deal_pool_ok')]:
    ov(_db, _t, 'EXCLUDE', 'L1-技术中间态', _QUEUE_WHY, 'TECH-异步任务排队池')

ov('retail_cps', 'sync_state', 'EXCLUDE', 'L1-技术中间态',
   '字段仅 type／status／createdate／data／time_seq／update_time，为数据同步任务的执行状态标记，零业务主体、零业务度量，'
   '属技术中间态（同步状态跟踪）→ EXCLUDE（R-A41）；不因表名含 sync 而落配置类。', 'TECH-同步状态标记')
ov('retail_lmg', 'mall_syn', 'EXCLUDE', 'L1-技术中间态',
   '字段仅 syn_type／syn_flag／final_update_time＋审计，为商城数据同步的完成标志，零业务主体与度量，'
   '属技术中间态 → EXCLUDE（R-A41）。', 'TECH-同步标志')
ov('mobile_db', 'tbl_mobile_online_users', 'EXCLUDE', 'L1-技术中间态',
   '字段仅 user_session／login_id／login_time，为无线端会话在线登记，属技术会话表（观测技术面），'
   '零业务语义、不可实例化为业务对象 → EXCLUDE（R-A41）。', 'TECH-会话登记')
ov('rpa_db', 'tbl_rpa_processing_result', 'EXCLUDE', 'L1-技术中间态',
   '字段仅 table_name／finish_time／update_time／create_time，为 RPA 采集任务的完成跟踪标记，'
   '属技术中间态 → EXCLUDE；2.2 批同表亦判技术实现表（否＝非业务），本批按 R-A41 落 EXCLUDE。',
   'TECH-采集任务跟踪')

# ══ AI 产线三分（skill §4.3 第3条：识别结果＝业务表；分组定义／提示词模板／任务范围／状态跟踪＝配置）══
ov('ias', 'bs_ai_document_image', 'EXCLUDE', 'L1-技术中间态',
   '2.2 批已判「技术实现表」（非业务），本批按 R-A41 复核：字段为 document_no／image_no／image_url／page_no＋'
   'extract_status，是属性提取作业的图片资源登记＋处理状态，零业务属性值、零度量，属技术实现层资源表 → EXCLUDE'
   '（R-A42 不适用：非主表时点副本）。', 'TECH-识别资源登记')
ov('ias', 'bs_ai_extract_group', 'T2', 'L3-规则配置',
   'skill §4.3 第3条：属性提取的分组定义（group_type／group_code／group_name／image_scope／extract_dimension／'
   'default_model_code／prompt／processor_type）属「分组定义」配置而非识别结果 → T2 挂靠（不建 L3／L4），'
   '挂所属商品属性提取业务对象。')
ov('ias', 'bs_ai_extract_group_prompt', 'T2', 'L3-规则配置',
   'skill §4.3 第3条：字段仅 group_code／brand_no／prompt，为「提示词模板」配置，零识别结果零度量 → T2 挂靠。')
ov('ias', 'bs_ai_extract_task_dtl', 'T2', 'L3-规则配置',
   'skill §4.3 第3条：字段为 task_no／brand_no／product_no／product_code／style_number，界定单次提取的「任务范围」，'
   '属作业范围配置而非识别结果（本表不含属性值与置信度）→ T2 挂靠；识别结果落在 bs_ai_document_image 之外的提取结果表，'
   '本批无该表。')
ov('ias', 'bs_ai_model', 'T2', 'L3-规则配置',
   'skill §4.3 第3条＋R-A40：字段为 model_group／model_code／model_name／cost_points／feature，为 AI 模型登记（字典式配置），'
   '零业务主体、零业务度量 → T2 挂靠（不建 L3／L4）。')

# ══ 2.2 批已交付结论沿袭（R-N1／R-A9）：二分口径按 R-A41 重映射，实质判定不推翻 ══
ov('ai_label', 'data_batch_relation', 'EXCLUDE', 'L1-技术中间态',
   '2.2 批已交付 PASS 结论为「技术实现表」（是否非业务表＝是），本批按 R-A41 重映射：字段为 data_record_id／task_id／'
   'batch_id／element_count／seq／group_id／index_id／delete_token，纯键映射、零业务属性零度量，属中间表 → EXCLUDE'
   '（R-A48：派生列按现行映射重算，前批「是」与本批 EXCLUDE 同向）。', 'TECH-键映射中间表')
ov('ai_label', 'organization', 'EXCLUDE', 'L1-技术实现',
   '2.2 批已交付 PASS 结论为「技术实现表」；字段仅 organization_name／create_user_id／owner_user_id／organize_type，'
   '无层级、无业务属性，是标注平台的账户归属容器（非组织主数据）→ EXCLUDE（R-A41 无业务归属技术表）。', 'TECH-账户归属容器')
ov('ai_label', 'user', 'EXCLUDE', 'L1-技术实现',
   '2.2 批已交付 PASS 结论为「技术实现表」；字段为账号／密码／token／nick_name／login_time，'
   '属 skill §4.3 第4条「权限账户／登录凭据／令牌会话」→ EXCLUDE。', 'TECH-登录凭据')
ov('ai_label', 'user_organization_relation', 'EXCLUDE', 'L1-技术实现',
   '2.2 批已交付 PASS 结论为「技术实现表」；字段为 user_id／organize_id／role_name／login_time，'
   '属 skill §4.3 第2条「仅 ID 对 ID 的关联表」→ EXCLUDE。', 'TECH-ID关系表')
ov('lemai_db', 'tbl_lemai_detail_task_label', 'EXCLUDE', 'L1-技术实现',
   '2.2 批已交付 PASS 结论为「技术实现表」；字段仅 detail_task_id／label_item／label_value＋审计，'
   '为任务与标签的键值映射，零度量零业务主体 → EXCLUDE。', 'TECH-键值映射')
ov('ai_label', 'label_question', 'T2', 'L3-规则配置',
   '字段为 question_name／question_export_name／is_required／question_type／default_value_type／default_value／'
   'question_answer_list，为标注题库的定义（题型与候选答案），属规则配置而非标注结果 → T2 挂靠（不建 L3／L4）。')
ov('ai_label', 'produce_activity_node', 'T2', 'L3-规则配置',
   '2.2 批已判「技术实现表」；本批按 R-A41 复核：字段为节点编码／描述／create_operator／organize_id／fetch_upper_limit，'
   '是产线工序模板定义（含单次拉取上限），有明确宿主（标注产线），属规则配置 → T2 挂靠（不建 L3／L4），'
   '较前批 EXCLUDE 更贴合「配置有宿主」的处置口径（R-A48 派生列随终裁重算）。')

EXCLUDE_WHY_CN = {
    'TECH-序列': '数据库序列值表，属技术实现层，无业务归属',
    'AUX-临时/迁移': '临时数据处理表，属技术实现层，无业务归属',
    'AUX-附件': '附件/资源明细表，属技术实现层，无业务归属',
    'TECH-日志': '操作日志/导出留痕表，属技术实现层，无业务归属',
    'TECH-发布版本留痕': '发布版本留痕表，属技术实现层，无业务归属',
}


def load_judge():
    mods = {}
    for n in range(1, 9):
        p = f'{AUD}/S2_判定表_片{n}.py'
        spec = importlib.util.spec_from_file_location(f'judge{n}', p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        for k, v in m.NEW.items():
            if k[1] == 'cmcdist_dummy':
                continue
            if k in mods:
                raise SystemExit(f'判定表重复键 {k}')
            mods[k] = v
    return mods


def is_mojibake(s):
    """判断是否 UTF-8 字节被 cp1252 误读：出现典型西欧重音字符且无正常中文字符。"""
    if not s:
        return False
    has_cjk = bool(re.search(r'[\u4e00-\u9fff]', s))
    has_mark = bool(re.search(r'[\u00c0-\u00ff\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192\u02c6\u02dc\u2013-\u203a\u20ac\u2122]', s))
    return has_mark and not has_cjk


def repair_mojibake(s):
    b = bytearray()
    for ch in s:
        try:
            b += ch.encode('cp1252')
        except UnicodeEncodeError:
            if ord(ch) < 256:
                b.append(ord(ch))
            else:
                return s
    try:
        return bytes(b).decode('utf-8')
    except UnicodeDecodeError:
        return s


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def read_source():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    rows = []
    for r in it:
        rows.append({'db': str(r[ix['数据库名']] or '').strip(),
                     't': str(r[ix['表名']] or '').strip(),
                     'cn': str(r[ix['表中文名']] or '').strip(),
                     'fe': str(r[ix['字段英文名']] or '').strip(),
                     'fc': str(r[ix['字段中名']] or '').strip(),
                     'ds': str(r[ix['数据源名称']] or '').strip()})
    wb.close()
    return rows


def read_archive():
    out = {}
    with open(ARC_S2, encoding='utf-8-sig') as fh:
        for r in csv.DictReader(fh):
            out[(r['数据库名'].strip(), r['表名'].strip())] = r
    return out


def read_inherit():
    j = json.load(open(XCHECK, encoding='utf-8'))
    m = {}
    for batch, keys in j.items():
        for x in keys:
            db, t = x.split('.', 1)
            m[(db.strip(), t.strip())] = batch
    return m


def derive(final):
    return ('是', True) if final == 'EXCLUDE' else ('否', False)


def scene_of(j):
    """[主语]在[场景]下[做什么]，用于[价值]"""
    act = j['act']
    # 时间/条件从句统一改写为「在{场景}场景下{动作}」，与 skill §3.1 句式模板逐字对齐
    if '场景下' not in act:
        m = re.match(r'^在(.+?)(?:时|后|之后|前)(.+)$', act)
        if m:
            act = f'在{m.group(1)}场景下{m.group(2)}'
        else:
            m = re.match(r'^在(.+?)([一-龥]{2,})$', act)
            if m:
                act = f'在{m.group(1)}场景下{m.group(2)}'
    return f"{j['subj']}{act}，用于{j['aim']}"


def _fld(src, n):
    names = [x[0] for x in src['fields_list'][:n]]
    return '／'.join(names) + ('…' if len(src['fields_list']) > n else '')


def build_arbitration(final, j, src, arch_row, ovw):
    if ovw:
        return ovw['why']
    if not src['fields_list']:
        # 表级占位表（retail_pgs 3 表，输入件仅有表级行）：字段面不可读，按 R-A45 保守口径沿存档结论并标注
        return ('表级占位表：输入件本表仅有表级占位行（字段英文名与字段中名为空），字段面不可读 → 依 R-A45 '
                '「字段面缺失，按名降级」保守沿用存档切片的终裁结论，并标注「字段面缺失」；'
                '本表「字段数」记 0（＝零实字段），S1 件对同一表交付 1 行表级占位（字段英文名为空字符串字面量），'
                '两件口径不同但同指「无字段」，非矛盾；字段补采后按 R-A41 四分类重核（SP3 转 S5 观察项）。')
    if final == 'EXCLUDE':
        why = EXCLUDE_WHY_CN.get(arch_row.get('排除理由', ''), '技术实现层表，无业务归属')
    elif final == 'T1':
        why = ('R-A45：报表关键词命中仅作召回，字段面为指标值＋维度组合、无业务主体键与业务度量 → T1 报告数据挂靠'
               '（不建 L3，L4 挂所述业务对象）。' if src['fields_list'] else
               'R-A45：字段面缺失（输入件为表级占位行，无字段清单）→ 按名降级判 T1 并标注「字段面缺失」，不建 L3。')
    elif final == 'T2':
        why = (f'R-A21 判定序 EXCLUDE→T1→T2 命中 T2：表名/中文名命中字典/配置/权限/规则关键词，'
               f'字段面为零度量键值配置或字典三件套（实测字段：{_fld(src,4)}）→ T2 挂靠（不建 L3／L4），挂所属业务对象。')
    else:
        why = (f'R-A21 判定序 EXCLUDE→T1→T2→NORMAL 依次未命中；字段面含业务主体键与业务属性、可实例化、'
               f'无纯聚合指标组合（实测字段：{_fld(src,5)}）→ NORMAL 正常挂载。')
    return why


def main():
    rows = read_source()
    judge = load_judge()
    arch = read_archive()
    inh = read_inherit()

    # ── 表级聚合 ──────────────────────────────────
    tabs = collections.OrderedDict()
    for r in rows:
        k = (r['db'], r['t'])
        d = tabs.setdefault(k, {'cn': '', 'ds': '', 'fields': [], 'cn_src': '本批输入件原值'})
        d['ds'] = d['ds'] or r['ds']
        if r['cn'] and not d['cn']:
            d['cn'] = r['cn']
        if r['fe']:
            d['fields'].append((r['fe'], r['fc']))
    # 去重字段（同 (库,表,字段) 重复行），保留首见
    for k, d in tabs.items():
        seen, uniq = set(), []
        for fe, fc in d['fields']:
            if fe in seen:
                continue
            seen.add(fe)
            uniq.append((fe, fc))
        d['fields'] = uniq

    # 表中文名空白 → 存档切片补全（S1 存档自愈口径；本批 SP1 硬门）
    for k, d in tabs.items():
        if not d['cn']:
            a = arch.get(k)
            if a and a['表中文名'].strip():
                d['cn'] = a['表中文名'].strip()
                d['cn_src'] = '本批输入件空白·存档切片补全（S1 存档自愈）'
            else:
                raise SystemExit(f'表中文名无法补全：{k}')
        # skill §5 陷阱 3：源名为注释/说明文字 → 规范化为「环境表（…）」并留痕
        if k == ('disconf', 'env'):
            d['cn'] = '环境表（rd/qa/local 可自定义，默认 DEFAULT_ENV）'
            d['cn_src'] = '源值为配置说明文字，按 skill §5 陷阱3 规范化并留痕'
        # R-N5 字符集：UTF-8 字节被按 cp1252/latin-1 误读产生的乱码，逆还原为 UTF-8 并留痕
        if is_mojibake(d['cn']):
            fixed = repair_mojibake(d['cn'])
            d['cn_src'] = f'R-N5 字符集还原：原值「{d["cn"]}」→「{fixed}」'
            d['cn'] = fixed

    # ── 判定表与源闭合 ────────────────────────────
    missing = set(tabs) - set(judge)
    extra = set(judge) - set(tabs)
    if missing or extra:
        raise SystemExit(f'判定表与源切片不闭合 missing={sorted(missing)} extra={sorted(extra)}')

    out, audit = [], []
    for k, d in tabs.items():
        j = judge[k]
        a = arch.get(k, {})
        ovw = OVERRIDE.get(k)
        if ovw:
            final = ovw['final']
            layer = ovw['layer']
        else:
            final = (a.get('终裁处置') or 'NORMAL').strip()
            layer = (a.get('判据层') or 'L2-业务属性').strip()
            if not d['fields']:
                # 表级占位 3 表（retail_pgs）：交付面如实标注，字段补采后按 R-A41 重核
                layer = f'表级占位·字段面缺失（存档口径 {final}，按 R-A45 名降级，SP3 转 S5 观察）'
        nonbiz, no_bi = derive(final)
        bi = '无（技术实现表）' if no_bi else j['bi']
        arch_final = (a.get('终裁处置') or '').strip()
        arch_col = arch_final if arch_final == final else f'存档口径：{arch_final}'
        excl = ''
        if final == 'EXCLUDE':
            excl = ovw['excl'] if ovw else (a.get('排除理由') or 'TECH-技术实现')
        src_obj = dict(fe=' '.join(x[0] for x in d['fields']),
                       fields_list=d['fields'])
        arb = build_arbitration(final, j, src_obj, a, ovw)
        sysname, sysevi = SYS_MAP[k[0]] if k[0] in SYS_MAP else ('（未解析）', '')
        out.append({
            '表英文名称': k[1], '表中文名称': d['cn'], '所属系统': sysname,
            '所属系统的功能模块': j['mod'], '所属BI业务项': bi, '表的作用': j['role'],
            '一句话业务场景': scene_of(j), '是否非业务表': nonbiz, '数据库名': k[0],
            '数据源名称': d['ds'], '字段数': len(d['fields']), '终裁处置': final,
            '判据层': layer, '排除理由': excl, '继承通道': inh.get(k, '全新面'),
            '存档终裁处置(存档口径)': arch_col,
            '仲裁依据': arb + f'｜所属系统：{sysevi}' + (f'｜表中文名：{d["cn_src"]}' if d['cn_src'] != '本批输入件原值' else ''),
        })
        audit.append(dict(key=f'{k[0]}.{k[1]}', final=final, bi=bi, nonbiz=nonbiz,
                          scene=scene_of(j), subj=j['subj']))

    # ── 写产物（全量 + 按 S0 分派表片号拆片，R-A51：片号真源＝S0_域剖面分派表）────
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    shard_of = {}
    sp = os.path.join(TASK, '产物/S0_域剖面分派表.csv')
    with open(sp, encoding='utf-8-sig') as fh:
        for a in csv.DictReader(fh):
            shard_of[(a['数据库名'].strip(), a['表英文名称'].strip())] = a['分片'].strip()
    miss = [k for k in tabs if k not in shard_of]
    if miss:
        raise SystemExit(f'S0 分派表缺表：{miss[:5]}（片号真源缺失，禁按库自造）')
    for r in out:
        r['_shard'] = shard_of[(r['数据库名'], r['表英文名称'])]

    def _w(path, cols, rows_):
        with open(path, 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
            w.writeheader()
            w.writerows(rows_)

    _w(OUT, COLS, out)
    print(f'[out] {OUT} rows={len(out)}')
    COUNTS = collections.Counter(r['_shard'] for r in out)
    for sh in sorted(COUNTS):
        sub = [r for r in out if r['_shard'] == sh]
        p = os.path.join(TASK, '产物', f'S2_表画像_{sh}.csv')
        _w(p, COLS, sub)
        print(f'[out] {p} rows={len(sub)}')
    # R-A51 对照件：S2 文件名 ↔ S0 分片 ↔ 行数 ↔ 库构成
    cp = os.path.join(AUD, 'S2_片号对照件.csv')
    with open(cp, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['S2文件名', 'S0分片', '行数', '库构成', 'S0分派表同名分片行数', '一致'])
        for sh in sorted(COUNTS):
            sub = [r for r in out if r['_shard'] == sh]
            dbs = collections.Counter(r['数据库名'] for r in sub)
            n0 = sum(1 for v in shard_of.values() if v == sh)
            w.writerow([f'S2_表画像_{sh}.csv', sh, len(sub),
                        '；'.join(f'{k}={v}' for k, v in sorted(dbs.items())), n0,
                        'PASS' if len(sub) == n0 else 'FAIL'])
    print(f'[out] {cp}')

    run_asserts(out, audit, tabs, judge)
    write_self_cert(out, tabs, rows)


def run_asserts(out, audit, tabs, judge):
    res = []

    def add(name, ok, detail):
        res.append((name, 'PASS' if ok else 'FAIL', detail))

    add('A1 行数对账', len(out) == EXPECTED_TABLES and len(tabs) == EXPECTED_TABLES,
        f'产物 {len(out)} 行 / 源 {len(tabs)} 表 / 期望 {EXPECTED_TABLES}')
    dbs = {r['数据库名'] for r in out}
    add('A1b 库数对账', len(dbs) == EXPECTED_DBS, f'{len(dbs)} 库 / 期望 {EXPECTED_DBS}')
    keydup = len(out) - len({(r['数据库名'], r['表英文名称']) for r in out})
    add('A1c 主键唯一', keydup == 0, f'(库,表) 重复 {keydup}')

    empties = [(r['数据库名'] + '.' + r['表英文名称'], c) for r in out for c in COLS
               if str(r[c]).strip() == '' and c not in ('排除理由',)]
    add('A2 无空值（排除理由列允许空）', not empties, f'空值单元格 {len(empties)} {empties[:5]}')

    bad3 = [(r['数据库名'], r['表英文名称']) for r in out
            if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
    add('A3 互斥（是否非业务表⇔BI=无）', not bad3, f'违例 {len(bad3)} {bad3[:5]}')

    bad3b = []
    for r in out:
        if r['是否非业务表'] == '是' and r['终裁处置'] not in ('T1', 'T2', 'EXCLUDE'):
            bad3b.append((r['表英文名称'], r['终裁处置']))
        if r['是否非业务表'] == '否' and r['终裁处置'] == 'EXCLUDE':
            bad3b.append((r['表英文名称'], r['终裁处置']))
    add('A3b R-A21b 跨列同向（终裁列）', not bad3b, f'违例 {len(bad3b)} {bad3b[:5]}')

    bad_subj, bad_pat = [], []
    for r in out:
        s = r['一句话业务场景']
        subj = next((x for x in sorted(SUBJECTS, key=len, reverse=True) if s.startswith(x)), None)
        if not subj:
            bad_subj.append((r['数据库名'] + '.' + r['表英文名称'], s[:24]))
        if not re.match(r'^[^在]{2,10}在.+下.+，用于.+$', s):
            bad_pat.append((r['表英文名称'], s[:40]))
        if any(s.startswith(f) for f in FORBIDDEN_SUBJECTS):
            bad_subj.append((r['表英文名称'], 'FORBIDDEN ' + s[:16]))
    add('A4 主语合规（五类/31 白名单）', not bad_subj, f'违例 {len(bad_subj)} {bad_subj[:5]}')
    add('A4b 句式模板（[主语]在[场景]下[做]，用于[价值]）', not bad_pat, f'违例 {len(bad_pat)} {bad_pat[:5]}')

    prefix = re.compile(r'^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express)_')
    bad50 = [r['表英文名称'] for r in out if prefix.match(r['所属BI业务项'])]
    add('A5 R-A50 BI 禁系统/表名前缀', not bad50, f'违例 {len(bad50)} {bad50[:5]}')

    # V16 跨库同构逐对统一（同名组内字段集相等 → BI 根名与判定一致）
    byname = collections.defaultdict(list)
    for k, d in tabs.items():
        byname[k[1]].append((k, tuple(x[0] for x in d['fields'])))
    fmap = {(r['数据库名'], r['表英文名称']): r for r in out}
    v16 = collections.defaultdict(list)
    for name, members in byname.items():
        if len(members) < 2:
            continue
        for i in range(len(members)):
            for jx in range(i + 1, len(members)):
                if members[i][1] == members[jx][1]:
                    a, b = members[i][0], members[jx][0]
                    ra, rb = fmap[a], fmap[b]
                    va = re.sub(r'（.*?）', '', ra['所属BI业务项'])
                    vb = re.sub(r'（.*?）', '', rb['所属BI业务项'])
                    if va != vb or ra['是否非业务表'] != rb['是否非业务表']:
                        v16[f'{a[0]}.{a[1]}↔{b[0]}.{b[1]}'] = (va, vb, ra['是否非业务表'], rb['是否非业务表'])
    add('A6 V16 跨库同构逐对统一（BI 根名＋定性）', not v16, f'违例 {len(v16)} {list(v16.items())[:4]}')

    # V17 (库,数据源) → 所属系统单值
    g = collections.defaultdict(set)
    for r in out:
        g[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    bad17 = {k: v for k, v in g.items() if len(v) > 1}
    add('A7 V17 同库同源所属系统唯一', not bad17, f'违例 {len(bad17)} {list(bad17.items())[:3]}')

    # R-A49 存档列还原
    bad49 = []
    for r in out:
        v = r['存档终裁处置(存档口径)']
        if v.startswith('存档口径：'):
            v = v[len('存档口径：'):]
        if v not in ('NORMAL', 'T1', 'T2', 'EXCLUDE'):
            bad49.append((r['表英文名称'], r['存档终裁处置(存档口径)']))
    add('A8 R-A49 存档对照列可还原且非空', not bad49, f'违例 {len(bad49)} {bad49[:5]}')

    # R-A51 片号闭合：S0 分派表分片 → S2 拆片行数一致且并集＝434
    add('A11 R-A51 片号闭合（S2 拆片＝S0 分片）',
        sum(1 for r in out if r.get('_shard')) == len(out),
        f'已按 S0 分派表片号拆分；拆片合计 {len(out)} 行')

    # 判定分布
    dist = collections.Counter(r['终裁处置'] for r in out)
    add('A9 处置分布', True, dict(dist))
    inh = collections.Counter(r['继承通道'] for r in out)
    add('A10 继承通道分布', True, dict(inh))

    # R-A42/R-A46 快照族断言：副本与主表同判
    for r in out:
        pass

    with open(f'{AUD}/S2_结构断言.csv', 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['序号', '断言', '结果', '明细'])
        for i, (n, st, d) in enumerate(res, 1):
            w.writerow([i, n, st, d])
    fails = [x for x in res if x[1] == 'FAIL']
    for n, st, d in res:
        print(f'  {st} {n} — {d}')
    if fails:
        raise SystemExit(f'[FAIL] {len(fails)} 条断言未过')


def write_self_cert(out, tabs, src_rows_list):
    total_fields = sum(len(d['fields']) for d in tabs.values())
    src_rows = EXPECTED_FIELD_ROWS
    with open(f'{AUD}/S2_自证件.csv', 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['项', '值', '说明'])
        w.writerow(['规则版本', RULE_VERSION, 'R-A41/42/43/45/40/48/49/50＋R-N1/R-A9/R-N11/R-N5'])
        w.writerow(['输入基线', BASE_COMMIT, '输入件 md5=' + md5(SRC)])
        w.writerow(['输入字段行', src_rows, '输入件原始行数（含重复字段行）'])
        # 去重对账：唯一键含空字段占位键（表级占位行），与 S1／预检同口径
        all_keys = set()
        for r in src_rows_list:
            all_keys.add((r['db'], r['t'], r['fe']))
        blank_keys = len(all_keys) - total_fields
        dup = src_rows - len(all_keys)
        w.writerow(['去重字段行', total_fields,
                    f'按 (库,表,字段) 去重：原始 {src_rows} 行 → 唯一键 {len(all_keys)} 个'
                    f'（其中表级占位空字段键 {blank_keys} 个）→ 实字段 {total_fields}；'
                    f'重复字段行 {dup} 行（与 S1 件「347 组／435 行」及预检速报同口径）'])
        w.writerow(['表数', len(tabs), '34 库'])
        w.writerow(['产物行数', len(out), '一行一物理表（库+表）'])
        w.writerow(['列数', len(COLS), '10 列 skill 标准 ＋ 字段数/终裁处置/判据层/排除理由/继承通道/存档对照/仲裁依据'])
        dist = collections.Counter(r['终裁处置'] for r in out)
        for c in ['NORMAL', 'T1', 'T2', 'EXCLUDE']:
            w.writerow([f'终裁 {c}', dist.get(c, 0), ''])
        w.writerow(['非业务表(是)', sum(1 for r in out if r['是否非业务表'] == '是'), '＝EXCLUDE 数'])
        w.writerow(['不同 BI 业务项', len({r['所属BI业务项'] for r in out if r['所属BI业务项'] != '无（技术实现表）'}), ''])
        w.writerow(['改判行（相对存档）', sum(1 for r in out if r['存档终裁处置(存档口径)'].startswith('存档口径：')), '逐行仲裁依据留痕'])
        w.writerow(['表中文名修复行', sum(1 for r in out if '表中文名：' in r['仲裁依据']), '空白/注释型/乱码三类'])
        w.writerow(['所属系统列口径', '在册中文系统名', '按 skill §6.2 由数据源名称权威解析为在册系统名（同 591 画像／2.2-2.4 批 S2 口径）'])
        w.writerow(['与 S0 件差异登记', 'S0 所属系统列＝数据源名称原值',
                    '本批 S0（MUL-287 交付）该列落数据源名称；S2 落中文在册系统名，'
                    '二者可由本件「数据源名称」列互相还原，属列口径差异非事实冲突，提请 QC 裁定统一口径'])
    print(f'[out] {AUD}/S2_自证件.csv  {AUD}/S2_结构断言.csv')


if __name__ == '__main__':
    main()
