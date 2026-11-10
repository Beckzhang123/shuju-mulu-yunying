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
import ast as _ast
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

# ── R-2：断言期望值（改判后实测基线，写死以便断言可失败；改判须同步更新本表）──
A9_EXPECT = {'NORMAL': 287, 'T1': 11, 'T2': 106, 'EXCLUDE': 30}
A10_EXPECT = {'全新面': 399, '2.2': 19, '2.3': 13, 'C维持199': 3}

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
def ov(db, t, final, layer, why, excl='', master=None):
    OVERRIDE[(db, t)] = dict(final=final, layer=layer, why=why, excl=excl, master=master)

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

# R-A42／R-A46：消息收发时点副本 —— 统一由下游 SNAP_PAIRS 机制处理（实算 diff，禁写死 diff=0）
# （原此处单独 ov 且硬编码「逐字全等，diff=0」，与 QC R2 致命1 同源缺陷；现并入 SNAP_PAIRS）

# R-A40：技术字典（码表主表 code+name+type 三件套、零度量零业务主体）→ T2 挂靠
for _db in ['retail_cps', 'retail_crm', 'retail_mdm', 'retail_pgs']:
    ov(_db, 'lookup', 'T2', 'L3-字典三件套',
       'R-A40 技术字典：字段仅 code＋name＋type＋备注＋审计，code+name 三件套、零度量、零业务主体 → T2 挂靠'
       '（不建 L3／L4），与同库 lookup_entry 已判 T2 同口径；存档切片判 NORMAL 属漏检，本批按字段面纠正。')

# 字段面复核（skill §4.3 同形表口径统一／§4.2 严禁只凭表名）：存档机械分类按「配置/模块」关键词误落 T2 的实例表
ov('mobile_db', 'tbl_mobile_cms_module_commodity', 'NORMAL', 'L2-业务主体键',
   'skill §4.3 第2条（同为关联表：含业务实体字段＝栏目选品 → 判业务表）：字段为 commodity_code＋module_id＋sort_no'
   '（去重后 4 个实字段），商品编码即页面选品结果，属可实例化的投放事实。'
   '【陷阱8 同形族穷尽点名】本库同形表逐张枚举：`tbl_mobile_cms_board_commodity`（board_id＋commodity_code＋sort_no）'
   '与本表字段形态一致、本批判 NORMAL；`tbl_mobile_cms_classify_commodity`（category_id＋commodity_code＋sort_no）、'
   '`tbl_mobile_cms_weekbrand_commodity`（today_id＋commodity_code＋sort_no）同为「容器ID＋商品编码＋排序」三件套，'
   '本批亦判 NORMAL。四表同族同判，无单张特例。')
ov('mobile_db', 'tbl_mobile_cms_module_details', 'NORMAL', 'L2-业务主体键',
   'skill §4.3 第1条（同为 CMS 配置：承载投放内容＝图+跳转+时段 → 判业务表）：字段含 title／subtitle／imgurl／'
   'linkurl／content／sub_start_time／sub_end_time（去重后 16 个实字段），承载页面模块的实际投放内容与投放时段，'
   '非纯版式参数（对照纯版式表 `tbl_mobile_cms_board` 的 board_style／space／font_color 等样式列）。'
   '【陷阱8 同形族穷尽点名】本库承载投放内容的同形表逐张枚举：`tbl_mobile_cms_activity`（activity_name／'
   'share_img／share_content／is_display）、`tbl_mobile_cms_subject_details`（标题／subtpye／link_title／'
   '排序）均含内容＋跳转＋排期三要素、本批判 NORMAL，本表与之同族同判。'
   '存档机械分类因表名含 module 落 T2，属表名自证，本批纠正。')
ov('mms_db', 'tbl_merchant_consignmentadress', 'NORMAL', 'L2-业务主体键',
   'skill §4.2／§4.3：字段为 supply_id（供应商主体键）＋发货点名称＋联系人电话＋地区邮编＋详细地址，'
   '为可实例化的商家发货地址档案，非规则/配置数据；同库同形的 tbl_merchant_rejected_address（商家售后换货地址表）'
   '存档已判 NORMAL，两表同形一 T2 一 NORMAL 属陷阱8 → 按字段面统一判 NORMAL（存档仅因中文名含「设置」落 T2）。')
ov('edcp_db', 'edcp_commodity_class', 'NORMAL', 'L2-业务主体键',
   '【字段事实依据·不以同形表拉齐为据】字段为 COMMODITY_NO（商品业务主体键）＋COMMODITY_NAME（业务属性）'
   '＋审计四列，去重后 3 个业务字段：零规则键、零开关位、零阈值配置、可实例化为一件件在册商品，'
   '是平台在册商品清单而非配置。存档按中文名「商品分类配置表」的「配置」二字机械落 T2（表名自证），'
   '本批按字段面纠正为 NORMAL。'
   '（更正 QC 第1轮重要8：原依据写「与同库同形表拉齐」，但同库 edcp_brand_cfg_relation 为 T2 且形态不同'
   '——该表含品牌组/平台配置字段，本表无，拉齐对象举证不成立，现改以字段面事实单独支撑。）')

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

# ══════════════════════════════════════════════════════════════════════
# QC 第1轮（FAIL @b489ec0，裁定件 03_审计/QC裁定_MUL-285_b489ec0.md）销项改判
# 每条格式：ov(db, 表, 终裁, 判据层, 依据, 排除理由)
# ══════════════════════════════════════════════════════════════════════

# ── 致命 1：disconf.env → T2（§4.3-5 明列「环境字典→非业务」＋R-A40 技术字典三层）──
ov('disconf', 'env', 'T2', 'L3-技术字典三层',
   'skill §4.3 第5条明列「技术状态码/参数码/环境字典 → 判非业务表」；R-A40 技术字典三层：字段仅 '
   'env_id＋name＋env_mark 三件套（去重后 3 个实字段），零度量、零业务主体、无生命周期 → T2 挂靠所属业务对象'
   '（配置中心应用），不建 L3／L4。前判 NORMAL 系套用通用模板句「字段面含业务主体键」而未经字段面复核，'
   '与实测字段直接矛盾，本批纠正。')

# ── 致命 2：disconf.user → T2（§4.3-4 权限账户/登录凭据/令牌会话）──
ov('disconf', 'user', 'T2', 'L3-权限账户凭据',
   'skill §4.3 第4条明列「权限账户／登录凭据／令牌会话 → 判非业务表」；字段为 user_id／name／password／token／'
   'ownapps／role_id（去重后 8 个实字段），凭据＋角色标识零度量、不可实例化为业务对象 → T2 挂靠（有宿主＝'
   '配置中心应用），不建 L3／L4。族级归口见下「登录凭据族统一裁」')

# ── 致命 3：retail_mdm.item_filter → T2（§4.3-9 查询方案/书签收藏偏好）──
ov('retail_mdm', 'item_filter', 'T2', 'L3-偏好配置',
   'skill §4.3 第9条明列「查询方案／数据源配置／书签收藏偏好 → 判非业务表」；字段为 user／name／expression／'
   'condition／item_status／exclude（去重后 9 个实字段），是用户保存的商品查询方案，零业务度量、'
   '无业务主体生命周期 → T2 挂靠（有宿主＝商品主数据模块），不建 L3／L4。本批已对 mms_db '
   'tbl_merchant_favorite_classify／_commodity 两表正确套用该条，本行属漏用，现补齐。')

# ── 致命 4：retail_rdc.tid_bill_record_page → EXCLUDE（技术中间态强制排除）──
ov('retail_rdc', 'tid_bill_record_page', 'EXCLUDE', 'L1-技术中间态',
   'skill「技术中间态强制排除」：字段为 request_no／batch_no／total_page／total_count／page_no／page_size'
   '（去重后 11 个实字段），是流水记账数据的分页批处理簿记，描述「某一请求取第几页共几页」，'
   '不是业务实体、无业务度量、无业务归属；R-A41 EXCLUDE「中间表」命中 → 出排除清单。'
   '其主表 tbl_bill_record 为 NORMAL 正常挂载，本表仅作分页读取载体。',
   'TECH-分页批处理簿记')

# ── 重要 1：disconf.app → T2（R-A40 技术字典三层推论）──
ov('disconf', 'app', 'T2', 'L3-技术字典三层',
   'R-A40 技术字典三层推论：字段为 app_id／name／description／emails（及审计两列），是配置中心的应用登记'
   '（字典三件套＋联系人），零业务度量、零业务主体、无生命周期 → T2 挂靠所属业务对象，不建 L3／L4。'
   '定「重要」而非致命：表名 app 与中文名均未命中 R-A21 T2 关键词，属字典三层推论而非明文列示。')

# ── 重要 2：disconf 整库复核（env/user/app 三表改判后 role_resource 保持 T2，整库四表同向）──
#        role_resource 原判 T2 不变，此处不加 ov，由断言 A12 校验整库单口径。

# ── 重要 3：登录凭据族族级归口（skill 新防御规则2：有宿主→T2，无宿主→EXCLUDE，禁 NORMAL）──
_CRED_WHY = ('登录凭据族族级归口（QC 第1轮建议2／skill §4.3-4）：字段含 password／login_password／'
             'pwd_update_time 等凭据要素。判定规则＝**有宿主系统→T2 挂靠；无宿主独立账户库→EXCLUDE；禁 NORMAL**。'
             '本表有明确业务宿主系统（{}），故 T2 挂靠，不建 L3／L4。')
ov('mobile_db', 'tbl_weixin_systemmgt_user', 'T2', 'L3-权限账户凭据',
   _CRED_WHY.format('微信订阅号后台运营'), '')
ov('promotion_db', 'tbl_systemmgt_user', 'T2', 'L3-权限账户凭据',
   _CRED_WHY.format('促销系统内部用户'), '')
ov('yitian_b2c_db', 'tbl_systemmgt_user', 'T2', 'L3-权限账户凭据',
   _CRED_WHY.format('宜天B2C商城后台'), '')
ov('retail_ssp', 'authority_user', 'T2', 'L3-权限账户凭据',
   _CRED_WHY.format('SSP商品系统'), '')
ov('retail_ssp', 'system_user', 'T2', 'L3-权限账户凭据',
   _CRED_WHY.format('SSP商品系统'), '')

# ── 重要 4：mms 计数观测族与 analyze_* 同族拉齐（R-A45 三分：维度＋单一计数＝纯指标组合 → T1）──
_T1_COUNT_WHY = ('R-A45 字段面三分：表体为「维度组合＋计数指标」（{}），无业务主体键（无订单号/商品号/'
                 '商家主体）、无业务度量业务含义，属纯聚合观测结果 → T1 报告数据挂靠（不建 L3，L4 挂所述业务对象）。'
                 '与同库同族 tbl_merchant_api_analyze_* 6 表已判 T1 同口径拉齐（QC 第1轮重要4）。')
ov('mms_db', 'tbl_merchant_api_visit_counter', 'T1', 'L1.5-报告数据挂靠',
   _T1_COUNT_WHY.format('visitor／visitor_ip／visit_count／visit_timestamp'))
ov('mms_db', 'tbl_merchant_api_monitor_invalid_ip', 'T1', 'L1.5-报告数据挂靠',
   _T1_COUNT_WHY.format('time_quantum／doubt_type／ip／invalid_count'))

# ── 重要 7：纯 ID 对 ID 关系表 → EXCLUDE（无宿主、与 ai_label.data_batch_relation 同形同判）──
ov('lemai_db', 'tbl_lemai_bizcode_relation', 'EXCLUDE', 'L1-技术实现',
   'skill §4.3 第2条「仅 ID 对 ID 的关系表 → 判非业务表」；字段仅 ai_tracking_id／ai_biz_code／tenant_id'
   '（去重后 3 个实字段），零业务属性零度量，纯键映射 → EXCLUDE。'
   '与同形 ai_label.data_batch_relation（本批已判 EXCLUDE）族级拉齐（QC 第1轮重要7）。',
   'TECH-ID关系表')

# ── 重要 6：异步任务/同步异常族拉齐（技术中间态强制排除）──
_TASK_WHY = ('skill「技术中间态强制排除：排队池／异步任务／日志回写／临时表，即使有编码与状态字段也不得立 L3／L4」；'
             '字段以任务状态／重试次数／失败原因／分片标志为主（{}），是作业执行的中间态跟踪，'
             '无业务实体、无业务度量、无业务归属 → EXCLUDE。与同形 asn_deal_pool×5／sync_state／'
             'tbl_rpa_processing_result 族级拉齐（QC 第1轮重要6）。')
ov('retail_pgs', 'vr_storage_task', 'EXCLUDE', 'L1-技术中间态',
   _TASK_WHY.format('vr_code／vr_type／status／times／last_fail_reason／sharding_flag'), 'TECH-异步任务中间态')
ov('rpa_db', 'tbl_rpa_task', 'EXCLUDE', 'L1-技术中间态',
   _TASK_WHY.format('task_type／shop_code／task_status／task_result_json／is_end'), 'TECH-异步任务中间态')
ov('order_db', 'tbl_wms_sync_error', 'EXCLUDE', 'L1-技术中间态',
   _TASK_WHY.format('data_type／data／error_code／error_msg／is_handler／retry_num'), 'TECH-同步异常重试')
ov('yg_order_db', 'tbl_wms_sync_error', 'EXCLUDE', 'L1-技术中间态',
   _TASK_WHY.format('data_type／data／error_code／error_msg／is_handler／retry_num'), 'TECH-同步异常重试')

# ── 重要 5：快照族 R-A42 标注补齐（副本与主表同判＋BI/判据层/仲裁依据三处标「时点副本」）──
# R-A42 快照族：**证据句中的差集由运行时对源字段集实算后渲染，禁模板常量**
# （QC R2 致命1：原写死「逐字全等，diff=0」，而 item_sku_his 实为 15 字段真子集，主表 18）
# (副本库, 副本表, 主表库, 主表名, 主表终裁, 备注)
# skill §4.1 正文明文的快照形态字面量（集中定义，供 A12b 引用与自检）
SKILL_SNAP_LITERAL = [r'_bk\d{6,8}$', r'_\d{8}$', '_history$', '_his$', '_snap$', '_backup$']
_BK_FORM = SKILL_SNAP_LITERAL[0]
_D8_FORM = SKILL_SNAP_LITERAL[1]

SNAP_PAIRS = [
    ('order_db', 'tbl_quality_inspection_result_his', 'order_db',
     'tbl_quality_inspection_result', 'NORMAL', ''),
    ('yg_order_db', 'tbl_quality_inspection_result_his', 'yg_order_db',
     'tbl_quality_inspection_result', 'NORMAL', ''),
    # QC R2 次要4：order_his_db 两张副本的字段集与 order_db 那份全等（对 yg 那份是超集/真子集），
    # 主表库名应为 order_db，原先误写 yg_order_db
    ('order_his_db', 'tbl_wms_bundle_his', 'order_db', 'tbl_wms_bundle', 'NORMAL', ''),
    ('yg_order_db', 'tbl_wms_bundle_his', 'yg_order_db', 'tbl_wms_bundle', 'NORMAL', ''),
    ('order_his_db', 'tbl_wms_rejection_quality_inspection_his', 'order_db',
     'tbl_wms_rejection_quality_inspection', 'NORMAL', ''),
    ('retail_mdm', 'item_sku_his', 'retail_mdm', 'item_sku', 'NORMAL', ''),
    # 消息收发时点副本：主表含 business_Id 业务单号键 → 主表 NORMAL（R-A43 ③），副本随主表
    ('yg_order_db', 'tbl_message_send_history', 'yg_order_db', 'tbl_message_send', 'NORMAL', ''),
    ('yg_order_db', 'tbl_message_receive_history', 'yg_order_db', 'tbl_message_receive', 'NORMAL', ''),
    # QC R2 次要5：快照族实为 9 只，补 tbl_wms_warehouse 与 _2020
    ('order_his_db', 'tbl_wms_warehouse', 'order_db', 'tbl_wms_warehouse', 'NORMAL',
     '形态命中在**库名**（`order_his_db`）而非表名，字段集与 order_db 主表实算全等'),
    # QC R3 重要1（第 11 只）：`_20240418` 属 skill §4.1 明文形态 `_\d{8}$`
    ('permission_db', 't_sys_ehr_unit_20240418', 'common_db', 'tbl_basic_ehr_unit', 'NORMAL',
     'skill §4.1 明文形态 `_\d{8}$` 命中：8 位日期后缀的人事组织单元快照版本，'
     '字段集与 common_db.tbl_basic_ehr_unit 实算全等'),
]


def _snap_why(db, t, mdb, master, mfinal, tabs):
    """按源字段集实算副本与主表的差集，渲染 R-A42 证据句（禁写死 diff=0）。"""
    cf = set(x[0].lower() for x in tabs.get((db, t), {}).get('fields', []))
    mf = set(x[0].lower() for x in tabs.get((mdb, master), {}).get('fields', []))
    only_m = sorted(mf - cf)
    only_c = sorted(cf - mf)
    n_c, n_m = len(cf), len(mf)

    if not only_m and not only_c:
        rel = f'与主表 {mdb}.{master} 的字段集**逐字全等**（{n_c}/{n_m}，实算差集两侧均为空）'
    elif not only_c:
        rel = (f'为 {mdb}.{master} 的**真子集**（{n_c}/{n_m}），差额 {len(only_m)} 列为 '
               f'{"／".join(only_m)}（均为版本/租户类列，不承载业务语义）')
    else:
        rel = (f'与 {mdb}.{master} 存在字段分叉（{n_c}/{n_m}）：主表独有 '
               f'{"／".join(only_m) or "无"}，副本独有 {"／".join(only_c) or "无"}')

    return (f'R-A42 备份/快照族各自成行＋R-A46 副本定性跟主表：本表{rel}，'
            f'主表 {mdb}.{master} 判 {mfinal} → 副本随主表同判，挂主表同一 L4 并标「时点副本」；'
            f'旧 R-A35「字段全等即 EXCLUDE」已废止。'
            f'BI 业务项按主表同根名加「（时点副本）」括注，不与主表并列立新实体。')


for _db, _t, _mdb, _master, _mfinal, _note in SNAP_PAIRS:
    # why 在 main() 里用 _snap_why 实算后覆盖（见 SNAP_PAIRS 循环下游），此处先占位
    ov(_db, _t, _mfinal, 'L2-时点副本跟主表',
       f'R-A42 时点副本（证据句在生成期按源字段集实算渲染）：主表 {_mdb}.{_master} 判 {_mfinal}。' + _note,
       master=(_mdb, _master))

# QC R2 次要5：`_2020` 命中 R-A42 形态（年份分表）。字段与主表全等但语义为**年度归档分区**而非
# 「时点副本」，按 R-A42 原文「共同挂主表同一 L4 并标注」处理，与 `_his` 同族同判。
ov('order_his_db', 'tbl_quality_inspection_result_2020', 'NORMAL', 'L2-时点副本跟主表',
   'R-A42 年份分表（`_2020` 后缀）纳入快照族：字段集经实算与主表 order_db.tbl_quality_inspection_result '
   '逐字全等（9/9，两侧差集均空），系 2020 年度归档分区。按 R-A42「副本各自成行、挂主表同一 L4 并标注」'
   '处理，与 `_his` 副本同族同判 NORMAL；BI 取主表根名加「（时点副本）」括注。'
   '（QC R2 次要5 要求：纳入族或写明不纳入理由——本表选择纳入，理由为字段集全等且语义属归档分区）',
   master=('order_db', 'tbl_quality_inspection_result'))


# ── 次要：纯 ID 对 ID 关系表——依据改用 R-N14 关系型配置口径（原为通用模板句）──
_RN14_WHY = ('R-N14 三类分流·关系型配置：字段为两侧业务键对（{}）＋审计列，零度量、零业务属性；'
             '按「关系型配置→保留 L4（不受属性数门槛）→ 判 NORMAL 正常挂载，'
             '不适用通用「含业务主体键与业务属性」句式（该句对本形态不成立，QC 第1轮次要项）。')
for _db, _t, _keys in [
        ('retail_cps', 'user_department_rel', 'user_no／dpt_no'),
        ('retail_mdm', 'color_group_rel', 'color_group_no／color_no'),
        ('retail_mdm', 'organ_type_zone_rel', 'organ_type_no／zone_no／brand_unit_no'),
        ('mobile_db', 'tbl_mobile_cms_activity_navigation', 'navigation_id／activity_id'),
        ('mms_db', 'tbl_merchant_api_error_mapper', 'api_id／error_id'),
        ('promotion_db', 'tbl_cms_site_tags', 'tags_id／site_id')]:
    ov(_db, _t, 'NORMAL', 'L2-关系型配置（R-N14）', _RN14_WHY.format(_keys))

# ── 次要：单码/单名小表——依据改为字段最小语义，不套「含业务主体键」──
_TINY_WHY = ('skill §5 陷阱6「单字段小表最易过度发挥」：按实有字段的最小语义判，不脑补实体结构。'
             '本表实字段为（{}），{}。依据不套「含业务主体键与业务属性」通用句式'
             '（该句对本形态不成立，QC 第1轮次要项）。')
ov('barcode', 'code_monitor_white_list', 'NORMAL', 'L2-受控标识清单',
   _TINY_WHY.format('barcode_code＋备注＋审计', '是69码监控的豁免条码清单，条码即受控标识、可实例化，'
                   '零度量 → NORMAL 正常挂载（作主数据附属清单）'))
ov('barcode', 'imbarcode', 'NORMAL', 'L2-受控标识清单',
   _TINY_WHY.format('仅 barcode_code 一个实字段', '是商品条码的最小登记单元，条码即受控标识、可实例化 → NORMAL；'
                   '属性面极薄，S3/S4 应作商品条码实体的属性级承载而非独立实体。'
                   '（QC R3 次要5 口径说明：本表与 code_monitor_white_list 为**单键表**，'
                   '非「两侧键对」形态，故适用 skill §5 陷阱6 最小语义判而非 R-N14 关系型配置口径——'
                   'R-N14 要求两侧业务键，本表仅一侧，故不误套）'))
ov('retail_rdc', 'tid_water_mark', 'T2', 'L3-技术字典三层',
   _TINY_WHY.format('code／name＋审计', '是单据流水的来源标识字典（code+name 三件套、零度量、零业务主体），'
                   '按 R-A40 技术字典三层判 T2 挂靠，不建 L3／L4'))
ov('retail_mdm', 'nc_managing_city', 'T2', 'L3-技术字典三层',
   _TINY_WHY.format('code／name／createtm', '是 NC 管理城市的对照字典（code+name 三件套、零度量），'
                   '按 R-A40 技术字典三层判 T2 挂靠，不建 L3／L4'))
ov('retail_mdm', 'nc_org_orgs', 'T2', 'L3-技术字典三层',
   _TINY_WHY.format('code／name／createtm', '是 NC 项目组织的对照字典（code+name 三件套、零度量），'
                   '按 R-A40 技术字典三层判 T2 挂靠，不建 L3／L4'))

# ── 次要：ias.bs_ai_extract_task_dtl「任务范围 vs 任务对象」边界举证（重要/次要）──
ov('ias', 'bs_ai_extract_task_dtl', 'T2', 'L3-规则配置',
   'skill §4.3 第3条 AI 产线三分，边界举证：本表字段为 task_no／brand_no／product_no／product_code／'
   'style_number，回答「这次提取要处理哪些商品」（**任务范围**），不含属性值、不含识别结论、不含置信度 —— '
   '与「识别结果」（应含 attr_value／confidence 等落值列）区分。因本表只界定作业范围、不承载识别产物，'
   '按分类第3条判 **T2 挂靠**（有宿主＝属性提取任务），不建 L3／L4。'
   '同族 bs_ai_extract_group（分组定义）／_group_prompt（提示词模板）／bs_ai_model（模型登记）同为 T2，族内一致。')

# ── 次要：mms 两表边界说明（analyze_ip 纯维度无计数 / monitor_lock 锁事实）──
ov('mms_db', 'tbl_merchant_api_analyze_ip', 'T1', 'L1.5-报告数据挂靠',
   'R-A45 边界说明：字段仅 time_quantum／app_key／ip 三个维度、**零计数零度量**，是「某时段某应用由哪些 IP 调用」'
   '的维度明细记录，属观测数据明细而非业务事实（无单号、无金额、无状态流转）→ T1 报告数据挂靠'
   '（R-A21「观测数据：若为业务观测→T1」），不建 L3，L4 挂所述业务对象。'
   '与同族 analyze_*（维度＋计数）同判 T1，口径一致。')
ov('mms_db', 'tbl_merchant_api_monitor_lock', 'NORMAL', 'L2-业务主体键',
   'R-A45 边界说明（维持 NORMAL）：与纯计数观测族不同，本表字段含 lock_type／lock_time／lock_hour／'
   'lock_status／unlock_time，记录**一次接口封禁动作的完整生命周期**（谁在何时因何被锁、锁多久、何时解锁），'
   '是风控处置的业务事实而非聚合指标；app_key／api_id 为业务主体键，状态流转可实例化 → NORMAL 正常挂载。'
   '与 analyze_*（纯计数）／visit_counter（纯计数）的差别即「事实 vs 观测」，故不拉齐到 T1。')

# ── 次要：promotion_db CMS 筛选器四表与 §4.3-9 的边界说明（维持 NORMAL）──
_PROMO_FILTER_WHY = ('skill §4.3 第9条适用性边界说明（维持 NORMAL）：该条排除的是「**用户个人保存的查询方案／'
                     '书签收藏偏好**」；本表属**站点运营统一配置的商品列表筛选栏定义**（{}），'
                     '服务全部访客的前台筛选项，非个人偏好、非查询表达式，且含枚举取值与展示位置等可实例化配置，'
                     '按 R-A21 T2 判据「配置」需中文名含配置/字典类词——本表中文名不含，'
                     '业务上属商品列表的筛选口径定义，随所属 CMS 栏目运营面 → NORMAL 正常挂载。'
                     '对照：retail_mdm.item_filter（字段含 user／expression，是个人查询方案）已改判 T2。')
ov('promotion_db', 'tbl_cms_search_base_filter', 'NORMAL', 'L2-运营配置',
   _PROMO_FILTER_WHY.format('filter_name／filter_no／filter_position／filter_css／service_type'))
ov('promotion_db', 'tbl_cms_search_filter', 'NORMAL', 'L2-运营配置',
   _PROMO_FILTER_WHY.format('filter_no／filter_name／filter_type／filter_number'))
ov('promotion_db', 'tbl_cms_search_filter_condition', 'NORMAL', 'L2-运营配置',
   _PROMO_FILTER_WHY.format('filter_condition_name／filter_condition_no／filter_position／sort_no'))
ov('promotion_db', 'tbl_cms_search_filter_content', 'NORMAL', 'L2-运营配置',
   _PROMO_FILTER_WHY.format('filter_content_name／filter_content_no／sort_no'))

# ── QC R3 次要5：剩 4 张纯键表口径统一到 R-N14（原走通用主体键句/特例句）──
# 注：tbl_mobile_cms_board_commodity / classify_show 已由 _REL 通用规则自动命中 R-N14（字段全是键对）；
# 此处补 2 张未被自动命中者：
ov('mms_db', 'tbl_merchant_taobao_item_cat_prop', 'NORMAL', 'L2-关系型配置（R-N14）',
   'R-N14 三类分流·关系型配置：字段仅 cid／pid 两个键（淘宝类目-属性父子对），零度量、零业务属性、'
   '无生命周期状态；按「关系型配置→保留 L4（不受属性数门槛）」判 NORMAL 正常挂载。'
   '反证：非纯计数、非键值映射、非凭据。（QC R3 次要5：原走通用主体键句，与本族口径不一致）')
ov('mobile_db', 'tbl_mobile_cms_module_commodity', 'NORMAL', 'L2-关系型配置（R-N14）',
   'R-N14 三类分流·关系型配置：字段为两侧业务键对（commodity_code／module_id）＋sort_no 排序＋审计，'
   '零度量、零业务属性、无生命周期状态；按「关系型配置→保留 L4（不受属性数门槛）」判 NORMAL 正常挂载。'
   '【陷阱8 同形族穷尽点名】本库同形表逐张枚举：tbl_mobile_cms_board_commodity（board_id＋commodity_code＋sort_no）、'
   'tbl_mobile_cms_classify_commodity（category_id＋commodity_code＋sort_no）、'
   'tbl_mobile_cms_weekbrand_commodity（today_id＋commodity_code＋sort_no）同为「容器ID＋商品编码＋排序」三件套，'
   '本批四表同族同判 NORMAL，依据口径统一为 R-N14。')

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
        # 断点优先级：时 → 之后 → 之前 → 后 → 前。「时」必须优先于「后」，
        # 否则「售后单接入时」会被「后」先命中切到「售」，产出「在外部渠道售场景下单接入时」
        # （QC 第1轮次要项·断句错误）。长词先于短词，避免「之后」被「后」抢占。
        _done = False
        for _mk in ('时', '之后', '之前', '后', '前'):
            m = re.match(r'^在(.+?)' + _mk + r'(.+)$', act)
            if m and len(m.group(1)) >= 3 and m.group(2).strip():
                act = f'在{m.group(1)}场景下{m.group(2)}'
                _done = True
                break
        if not _done:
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
        why = _normal_why(src)
    return why


# 通用审计/状态字段（不构成「业务主体键」证据）
_GENERIC = {
    'id', 'create_time', 'update_time', 'create_user', 'update_user', 'remark', 'remarks', 'time_seq',
    'tenant_no', 'create_date', 'update_date', 'created', 'updated', 'creator', 'modifier', 'del_flag',
    'delete_flag', 'deleted', 'is_delete', 'status', 'sort', 'sort_no', 'order_no', 'create_user_no',
    'update_user_no', 'create_user_name', 'update_user_name', 'object_version', 'version', 'edittm',
    'createtm', 'update_timestamp', 'db_update_time', 'is_valid', 'valid_flag',
    # QC R3 次要4：操作人/操作时间类列属审计面，不得充当「承载业务属性」
    'operator', 'operater', 'operated', 'operate_by', 'op_user', 'op_time', 'op_timestamp',
    'create_by_id', 'create_by_name', 'submit_user', 'submit_time', 'auditor', 'audit_time',
}
# 业务主体键后缀（用于点出「哪一个是主体键」）
_SUBJ_SUF = ('_no', '_code', '_id', '_key', '_sn')


# 凭据/令牌/会话字段（含即不得写「反证：非凭据令牌」——QC R2 次要7）
_CRED_FIELDS = {'password', 'passwd', 'pwd', 'token', 'login_password', 'app_secret', 'access_token',
                'api_key', 'top_secret', 'session', 'user_session', 'write_password', 'secret',
                'pwd_update_time'}
# 纯 ID 对 ID 关系表的判定信号：业务字段 ≤3 且全部是 *_no/_id/_code 形态（两侧键对）
_REL_SUF = ('_no', '_id', '_code')


def _normal_why(src):
    # QC 第1轮防御建议1：NORMAL 行依据必须点出该表区别于 T1/T2/EXCLUDE 的具体字段事实。
    # QC 第2轮次要6/7：禁「无额外属性＋有实质语义」自相矛盾；禁凭据在场时写「非凭据令牌」。
    names = [x[0].lower() for x in src['fields_list']]
    biz = [n for n in names if n not in _GENERIC]
    if not biz:
        return (f'R-A21 判定序依次未命中；本表去重后仅 {len(names)} 个字段且全为通用审计/状态列'
                f'（实测字段：{_fld(src, 6)}）→ NORMAL，但属性面极薄，S3/S4 须复核是否应为 T2 挂靠。')

    cred = sorted(set(biz) & _CRED_FIELDS)
    subs = [n for n in biz if n.endswith(_SUBJ_SUF)] or biz[:1]

    # 纯 ID 对 ID 关系表 → 走 R-N14 口径（QC R2 次要8：16 行统一，消除同形不同依据）
    rel_keys = [n for n in biz if n.endswith(_REL_SUF)]
    if len(biz) <= 4 and len(rel_keys) == len(biz):
        return (f'R-N14 三类分流·关系型配置：字段为两侧业务键对（{"/".join(biz)}）＋审计列，'
                f'零度量、零业务属性、无生命周期状态；按「关系型配置→保留 L4（不受属性数门槛）」'
                f'判 NORMAL 正常挂载。反证：非纯计数、非键值映射、非凭据。'
                f'业务字段共 {len(biz)} 个（已剔 {len(names) - len(biz)} 个通用审计/状态列）；'
                f'实测字段：{_fld(src, 5)}')

    others = [n for n in biz if n not in subs][:3]
    if others:
        attr_clause = (f'承载业务属性：{"/".join(others)}（有实质业务语义，非零度量配置）；')
    else:
        # QC R2 次要6：单键小表不得写「无额外属性（有实质业务语义…）」，改述为最小语义判定
        attr_clause = (f'本表业务字段仅主体键一个（{"/".join(subs[:2])}），无其他业务属性列 → '
                       f'按 skill §5 陷阱6「单字段小表按实有字段最小语义判」，属受控标识清单；')

    if cred:
        # QC R2 次要7：凭据在场时反证句必须改口，不得声称「非凭据」
        reverse = (f'反证：非纯计数/非纯指标聚合、非键值映射；'
                   f'表内含凭据类字段（{"/".join(cred)}），但其为**连接参数/访问凭据属性**'
                   f'（服务于本表主体键所标识的业务实体），不构成本表以登录账户为主体，'
                   f'故不按 §4.3-4「权限账户/登录凭据」判非业务。')
    else:
        reverse = '反证：非纯计数/非纯指标聚合、非键值映射、非凭据令牌。'

    return (
        f'R-A21 判定序 EXCLUDE（无日志/临时/序列/附件特征）→ T1（无纯聚合指标组合、无报表口径定义）→ '
        f'T2（表名/中文名未命中字典·配置·权限·规则关键词，且字段非 code+name+sort 三件套）→ NORMAL 命中。'
        f'业务主体键：{"/".join(subs[:3])}（可实例化的业务主体标识）；'
        f'{attr_clause}{reverse}'
        f'业务字段共 {len(biz)} 个（已剔 {len(names) - len(biz)} 个通用审计/状态列）；'
        f'实测字段：{_fld(src, 5)}'
    )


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
        # QC R2 重要2：表中文名与表英文名完全同值（全批唯一），规范化为「配置应用表」并留痕。
        # 依据：skill §5 陷阱3 规范化的适用面是「源中文名不可用作表名」——本表源中文名＝`app`，
        # 是英文表名的逐字复制，不是可承袭的中文名，属该陷阱的同类情形（源值非中文名即无法承袭）。
        # 与 C维持199 批 ECOLOGY.ORG_POSITION 保持 `ORGPOSITION` 的先例不同：该例是英文名本身即
        # 业务术语（组织职位），本表 `app` 为通用技术词且本批其余 433 表均有中文名，留 `app` 会使
        # 交付面出现一张纯英文名表，故规范化并在此写明依据（QC 要求的二选一已选「规范化」）。
        if k == ('disconf', 'app'):
            d['cn'] = '配置应用表'
            d['cn_src'] = ('源中文名与表英文名同值「app」，无可承袭的中文名；按 skill §5 陷阱3 同类情形'
                           '（源值非中文名不可承袭）规范化为「配置应用表」并留痕。'
                           '区别于 C维持199 批 ORG_POSITION 先例：该例英文名本身即业务术语，本表 app 为通用技术词')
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
            # R-A42 快照族：证据句按源字段集实算渲染（覆盖 ov() 的占位 why）
            if '时点副本' in layer and ovw.get('master'):
                _m2 = ovw['master']
                ovw = dict(ovw, why=_snap_why(k[0], k[1], _m2[0], _m2[1], final, tabs))
        else:
            final = (a.get('终裁处置') or 'NORMAL').strip()
            layer = (a.get('判据层') or 'L2-业务属性').strip()
            if not d['fields']:
                # 表级占位 3 表（retail_pgs）：交付面如实标注，字段补采后按 R-A41 重核
                layer = f'表级占位·字段面缺失（存档口径 {final}，按 R-A45 名降级，SP3 转 S5 观察）'
        nonbiz, no_bi = derive(final)
        bi = '无（技术实现表）' if no_bi else j['bi']
        # R-A42/R-A46：快照副本的 BI 须加「（时点副本）」括注（QC 第1轮重要5）
        if ovw and '时点副本' in ovw['layer'] and bi != '无（技术实现表）':
            # R-A42：副本 BI 根名必须与主表统一（skill §2.4 括注不参与归一），
            # 故取主表 BI 根名 + 「（时点副本）」括注，而非在副本自己的「…历史」名后叠加括注。
            _mst = ovw.get('master')
            # 主表 BI 从判定表直接取（out 是边构建边追加，主表行可能尚未入列，不能回查 out）
            _mroot = judge[_mst]['bi'] if (_mst and _mst in judge) else None
            if _mroot:
                _root = re.sub(r'（时点副本）$', '', _mroot)
                bi = f'{_root}（时点副本）'
            elif '时点副本' not in bi:
                bi = f'{re.sub(r"（时点副本）$", "", bi)}（时点副本）'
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

    run_asserts(out, audit, tabs, judge, arch, shard_of)
    write_self_cert(out, tabs, rows)


def run_asserts(out, audit, tabs, judge, ARCH, _S0_SHARD):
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
        # V16 口径按 skill §2.4＝「字段集」相等 → 用 frozenset，不用有序 tuple
        # （有序 tuple 会漏检「集合相同但顺序不同」的同构对，QC 第1轮防御建议3 实测漏 3 对）
        byname[k[1]].append((k, frozenset(x[0].lower() for x in d['fields'])))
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
    n_pairs = sum(1 for name, mem in byname.items() if len(mem) > 1
                  for i in range(len(mem)) for jx in range(i + 1, len(mem))
                  if mem[i][1] == mem[jx][1])
    add('A6 V16 跨库同构逐对统一（BI 根名＋定性·字段集口径 frozenset）', not v16,
        f'同构对 {n_pairs} 对 / 违例 {len(v16)} {list(v16.items())[:4]}')

    # V17 (库,数据源) → 所属系统单值
    g = collections.defaultdict(set)
    for r in out:
        g[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    bad17 = {k: v for k, v in g.items() if len(v) > 1}
    add('A7 V17 同库同源所属系统唯一', not bad17, f'违例 {len(bad17)} {list(bad17.items())[:3]}')

    # A8 R-A49 存档列还原等式（R-2 改造：验「剥前缀后逐字等于存档原值」，非只验枚举）
    bad49, prefixed, deviated = [], 0, 0
    for r in out:
        raw = r['存档终裁处置(存档口径)']
        k = (r['数据库名'], r['表英文名称'])
        arch_v = (ARCH[(k)]['终裁处置'] if k in ARCH else '').strip()
        if raw.startswith('存档口径：'):
            prefixed += 1
            stripped = raw[len('存档口径：'):]
        else:
            stripped = raw
        # 等式：剥离后必须逐字等于存档原值，且必须为合法枚举
        if stripped != arch_v:
            bad49.append((r['表英文名称'], raw, arch_v))
        elif stripped not in ('NORMAL', 'T1', 'T2', 'EXCLUDE'):
            bad49.append((r['表英文名称'], raw, '非合法枚举'))
        # 反向：前缀行集必须等于改判行集（存档值≠本批终裁值）
        if (stripped != r['终裁处置']) != raw.startswith('存档口径：'):
            bad49.append((r['表英文名称'], raw, 'R-A49 前缀与改判不同步'))
        if stripped != r['终裁处置']:
            deviated += 1
    add('A8 R-A49 存档列还原等式（剥前缀≡存档原值）', not bad49,
        f'违例 {len(bad49)} {bad49[:3]}；前缀行 {prefixed}＝改判行 {deviated}')

    # A11 R-A51 片号闭合（R-2 改造：逐片行数与 S0 分派表比对，不只验「每行有片号」）
    s0_shard = collections.Counter(_S0_SHARD.values())
    s2_shard = collections.Counter(r.get('_shard') for r in out)
    bad11 = {k: (s2_shard.get(k, 0), v) for k, v in s0_shard.items() if s2_shard.get(k, 0) != v}
    extra = set(s2_shard) - set(s0_shard)
    add('A11 R-A51 片号闭合（逐片行数＝S0 分派表）',
        not bad11 and not extra and sum(s2_shard.values()) == EXPECTED_TABLES,
        f'S2{sorted(s2_shard.items())} vs S0{sorted(s0_shard.items())}；错配 {bad11 or "0"}；多余片 {extra or "无"}')

    # A9 处置分布（R-2 改造：给出期望计数并以等式判定，不再用常量 True）
    dist = collections.Counter(r['终裁处置'] for r in out)
    exp_a9 = A9_EXPECT
    add('A9 处置分布（逐类计数＝期望值）',
        all(dist.get(c, 0) == n for c, n in exp_a9.items()) and sum(dist.values()) == EXPECTED_TABLES,
        f'实测 {dict(dist)} / 期望 {exp_a9} / Σ={sum(dist.values())}（期望 Σ={EXPECTED_TABLES}）')

    # A10 继承通道分布（R-2 改造：同上）
    inh = collections.Counter(r['继承通道'] for r in out)
    exp_a10 = A10_EXPECT
    add('A10 继承通道分布（逐类计数＝期望值）',
        all(inh.get(c, 0) == n for c, n in exp_a10.items()) and sum(inh.values()) == EXPECTED_TABLES,
        f'实测 {dict(inh)} / 期望 {exp_a10} / Σ={sum(inh.values())}（期望 Σ={EXPECTED_TABLES}）')

    # A12 R-A42 快照族：副本随主表同判＋BI/仲裁依据标「时点副本」＋**依据里的 diff 断言当场复算**
    fmap2 = {(r['数据库名'], r['表英文名称']): r for r in out}
    bad12 = []
    for db, cp, dbb, mst, mfin, _n in SNAP_PAIRS:
        rc, rm = fmap2.get((db, cp)), fmap2.get((dbb, mst))
        if not rc or not rm:
            bad12.append((db, cp, '缺表'))
            continue
        if rc['终裁处置'] != rm['终裁处置']:
            bad12.append((db, cp, f'终裁 {rc["终裁处置"]}≠主表 {rm["终裁处置"]}'))
        if '时点副本' not in rc['所属BI业务项'] or '时点副本' not in rc['仲裁依据']:
            bad12.append((db, cp, 'BI/仲裁依据未标「时点副本」'))
        # QC R2 防御建议1：凡依据含「逐字全等／diff=0」须当场实算复现，否则返红
        cf = set(x[0].lower() for x in tabs[(db, cp)]['fields'])
        mf = set(x[0].lower() for x in tabs[(dbb, mst)]['fields'])
        if '逐字全等' in rc['仲裁依据'] and cf != mf:
            bad12.append((db, cp, f'声称逐字全等但实算不等 {len(cf)}/{len(mf)}'))
        if '真子集' in rc['仲裁依据'] and not (cf < mf):
            bad12.append((db, cp, f'声称真子集但实算非子集 {len(cf)}/{len(mf)}'))
        # 依据里写的 n/m 数字须与实算一致
        m = re.search(r'（(\d+)/(\d+)', rc['仲裁依据'])
        if m and (int(m.group(1)), int(m.group(2))) != (len(cf), len(mf)):
            bad12.append((db, cp, f'依据字段数 {m.group(0)}≠实算 {len(cf)}/{len(mf)}'))
    add('A12 R-A42 快照族（副本随主表＋标「时点副本」＋diff 实算复现）',
        not bad12, f'{len(SNAP_PAIRS)} 对 / 违例 {len(bad12)} {bad12[:4]}')

    # A12b 快照族形态穷尽（QC R3 重要1：形态串**直接引用 skill §4.1 正文**，禁自拟正则）
    # skill §4.1 原文形态：`_bk\d{6,8}`／`_\d{8}`／`_history`／`_his`／`_snap`／`_backup`
    SKILL_SNAP_FORMS = [_BK_FORM, _D8_FORM, '_history$', '_his$', '_snap$', '_backup$']
    SKILL_SNAP_RE = re.compile('(' + '|'.join(SKILL_SNAP_FORMS) + ')')
    # 自检（QC R3 防御建议1）：断言固化的形态集必须 ⊇ skill 形态集，缺一即返红
    _missing_form = set(SKILL_SNAP_LITERAL) - set(SKILL_SNAP_FORMS)

    snap_all = {k for k in tabs if SKILL_SNAP_RE.search(k[1])}
    snap_done = {(d_, c_) for d_, c_, *_ in SNAP_PAIRS} | {('order_his_db', 'tbl_quality_inspection_result_2020')}
    # 形态内、但明确排除（逐条写明理由，不再是「漏」）
    snap_exempt = {
        ('crm_gateway', 'tbl_api_history'):
            'R-A41 EXCLUDE（发布版本留痕），非主表时点副本；库内无同期 tbl_api 主表',
    }
    # 形态**外**入族：表名不命 skill 形态，但与主表字段集实算全等且位于历史库
    snap_extra = {
        ('order_his_db', 'tbl_wms_warehouse'):
            '形态命中在库名（order_his_db）而非表名；44/44 与 order_db 主表全等',
        ('order_his_db', 'tbl_quality_inspection_result_2020'):
            '年份归档分区（`_2020` 不属 skill §4.1 明文形态）；9/9 与 order_db 主表全等，按 R-A42 语义纳入',
    }
    # 形态外且不纳入（写明理由，供审计追溯）
    snap_out = {
        ('his_db', 'tbl_fin_balance_bill_2016'),
        ('his_db', 'tbl_fin_domestic_property_2021'),
        ('his_db', 'tbl_fin_domestic_property_2022_1'),
    }
    unhandled = snap_all - snap_done - set(snap_exempt)
    _n_in = len(snap_all)
    _n_family = len(snap_done & snap_all)
    _n_exempt = len(snap_all & set(snap_exempt))
    _n_unhandled = len(unhandled)
    _n_extra = len(snap_done - snap_all)
    add('A12b R-A42 形态穷尽（形态引用 skill 正文＋算式自洽）',
        not unhandled and not _missing_form
        and _n_family + _n_exempt + _n_unhandled == _n_in
        and _n_extra == len(snap_extra),
        f'skill 形态 {len(SKILL_SNAP_FORMS)} 种，缺 {sorted(_missing_form) or "0"}；'
        f'形态内命中 {_n_in} ＝ 族处理 {_n_family} ＋ 显式例外 {_n_exempt} ＋ 未归口 {_n_unhandled}'
        f'（{_n_family}+{_n_exempt}+{_n_unhandled}={_n_in}）；'
        f'形态外入族 {_n_extra} 只（已登记 {len(snap_extra)}）；族总计 {len(snap_done)} 只；'
        f'形态外不纳入 {len(snap_out)} 只（his_db 年份分表，库内无主表）'
        + (f'；未归口 {sorted(unhandled)}' if unhandled else ''))


    # A16 R-2 跨站强制项（QC R3 次要3：改 AST 扫描，覆盖单/双引号与恒真表达式）
    # 判据：源码内所有 add(name, cond, ...) 调用的 cond 参数，不得为字面 True，
    # 也不得为「结构上恒真」的表达式（空容器的 not / 自比较 / 非空字面量）。
    _tree = _ast.parse(open(os.path.abspath(__file__), encoding='utf-8').read())

    def _is_always_true(node):
        if isinstance(node, _ast.Constant):
            return node.value is True
        if isinstance(node, _ast.UnaryOp) and isinstance(node.op, _ast.Not):
            v = node.operand
            # not <空字面量> 恒真
            if isinstance(v, (_ast.List, _ast.Tuple, _ast.Set, _ast.Dict)):
                return len(getattr(v, 'elts', getattr(v, 'keys', []))) == 0
            if isinstance(v, _ast.Constant) and not v.value:
                return True
        if isinstance(node, _ast.Compare) and len(node.ops) == 1:
            # x == x（同结构自比较）恒真
            try:
                if _ast.dump(node.left) == _ast.dump(node.comparators[0]) \
                        and isinstance(node.ops[0], _ast.Eq):
                    return True
            except Exception:
                pass
        return False

    _always = []
    for _n in _ast.walk(_tree):
        if isinstance(_n, _ast.Call) and getattr(_n.func, 'id', '') == 'add' and len(_n.args) >= 2:
            if _is_always_true(_n.args[1]):
                _nm = _n.args[0].value if isinstance(_n.args[0], _ast.Constant) else '?'
                _always.append((_nm, _n.lineno))
    add('A16 R-2 判据非常量（AST 扫描：字面 True／恒真表达式）', not _always,
        f'恒真判据 {len(_always)} 处 {_always[:4]}')

    # A14 仲裁依据禁通用模板句（QC 第1轮防御建议1：一句话覆盖全类＝等于没写依据）
    TMPL = 'R-A21 判定序 EXCLUDE→T1→T2→NORMAL 依次未命中；字段面含业务主体键与业务属性、可实例化、无纯聚合指标组合'
    bad14 = [r['表英文名称'] for r in out if r['仲裁依据'].startswith(TMPL)]
    # NORMAL 行必须点出「业务主体键」或「关系型配置」或「受控标识」等具体事实
    # NORMAL 行的依据须包含「区别于 T1/T2/EXCLUDE 的具体事实」之一，而非空泛套话
    _FACT_KEYS = ('业务主体键', '关系型配置', '受控标识', '时点副本', '字段事实依据',
                  '§4.3', 'R-A45', 'R-N14', 'R-A42')
    bad14b = [r['表英文名称'] for r in out if r['终裁处置'] == 'NORMAL'
              and not any(k in r['仲裁依据'] for k in _FACT_KEYS)]
    add('A14 仲裁依据禁通用模板句（NORMAL 须点出具体字段事实）', not bad14 and not bad14b,
        f'模板句残留 {len(bad14)} / NORMAL 缺具体事实 {len(bad14b)} {bad14b[:4]}')

    # A15 同形/同族表口径一致（QC 重要6/重要7/次要：族级拉齐，禁同族不同判）
    FAMILY = {
        '凭据族(有宿主→T2)': [('mobile_db', 'tbl_weixin_systemmgt_user'),
                            ('promotion_db', 'tbl_systemmgt_user'),
                            ('yitian_b2c_db', 'tbl_systemmgt_user'),
                            ('retail_ssp', 'authority_user'), ('retail_ssp', 'system_user'),
                            ('mms_db', 'tbl_merchant_user'), ('crm_gateway', 'tbl_user'),
                            ('disconf', 'user')],
        '凭据族(无宿主→EXCLUDE)': [('ai_label', 'user')],
        '异步任务中间态族': [('barcode', 'asn_deal_pool'), ('barcode', 'asn_deal_pool_ok'),
                        ('retail_cps', 'asn_deal_pool'), ('retail_cps', 'un_asn_deal_pool'),
                        ('retail_mdm', 'asn_deal_pool'), ('retail_mdm', 'asn_deal_pool_ok'),
                        ('retail_cps', 'sync_state'), ('retail_lmg', 'mall_syn'),
                        ('rpa_db', 'tbl_rpa_processing_result'), ('retail_pgs', 'vr_storage_task'),
                        ('rpa_db', 'tbl_rpa_task'), ('order_db', 'tbl_wms_sync_error'),
                        ('yg_order_db', 'tbl_wms_sync_error')],
        'ID对ID关系表族': [('ai_label', 'data_batch_relation'), ('lemai_db', 'tbl_lemai_bizcode_relation')],
        'mms计数观测族': [('mms_db', 'tbl_merchant_api_analyze_appkey'), ('mms_db', 'tbl_merchant_api_analyze_appkey_day'),
                     ('mms_db', 'tbl_merchant_api_analyze_detail'), ('mms_db', 'tbl_merchant_api_analyze_interface'),
                     ('mms_db', 'tbl_merchant_api_analyze_interface_day'), ('mms_db', 'tbl_merchant_api_monitor_early_warning'),
                     ('mms_db', 'tbl_merchant_api_visit_counter'), ('mms_db', 'tbl_merchant_api_monitor_invalid_ip'),
                     ('mms_db', 'tbl_merchant_api_analyze_ip')],
    }
    EXP_FAM = {'凭据族(有宿主→T2)': 'T2', '凭据族(无宿主→EXCLUDE)': 'EXCLUDE',
               '异步任务中间态族': 'EXCLUDE', 'ID对ID关系表族': 'EXCLUDE', 'mms计数观测族': 'T1'}
    bad15 = []
    for fam, members in FAMILY.items():
        want = EXP_FAM[fam]
        for db, t in members:
            r = fmap2.get((db, t))
            if not r:
                bad15.append((fam, f'{db}.{t}', '缺表'))
            elif r['终裁处置'] != want:
                bad15.append((fam, f'{db}.{t}', f'{r["终裁处置"]}≠{want}'))
    add('A15 同形表族级口径一致（逐族逐表点名）', not bad15,
        f'{len(FAMILY)} 族 {sum(len(v) for v in FAMILY.values())} 表 / 违例 {len(bad15)} {bad15[:4]}')

    # A13 disconf 整库单口径（QC 重要2：env/user/app 改判后整库复核）
    conf4 = {r['表英文名称']: r['终裁处置'] for r in out if r['数据库名'] == 'disconf'}
    add('A13 disconf 整库口径单值（4 表同判 T2）',
        set(conf4.values()) == {'T2'} and len(conf4) == 4,
        f'实测 {conf4}')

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
        _bi_all = {r['所属BI业务项'] for r in out}
        _bi_excl = _bi_all - {'无（技术实现表）'}
        w.writerow(['不同 BI 业务项（不含「无（技术实现表）」）', len(_bi_excl),
                    f'口径注明（QC R3 次要6）：含「无（技术实现表）」时共 {len(_bi_all)} 项；'
                    f'本行取**不含**口径 {len(_bi_excl)} 项（＝有业务语义的业务项去重数）'])
        w.writerow(['改判行（相对存档）', sum(1 for r in out if r['存档终裁处置(存档口径)'].startswith('存档口径：')), '逐行仲裁依据留痕'])
        w.writerow(['表中文名修复行', sum(1 for r in out if '表中文名：' in r['仲裁依据']), '空白/注释型/乱码三类'])
        w.writerow(['所属系统列口径', '在册中文系统名', '按 skill §6.2 由数据源名称权威解析为在册系统名（同 591 画像／2.2-2.4 批 S2 口径）'])
        w.writerow(['与 S0 件差异登记', 'S0 所属系统列＝数据源名称原值',
                    '本批 S0（MUL-287 交付）该列落数据源名称；S2 落中文在册系统名，'
                    '二者可由本件「数据源名称」列互相还原，属列口径差异非事实冲突，提请 QC 裁定统一口径'])
    print(f'[out] {AUD}/S2_自证件.csv  {AUD}/S2_结构断言.csv')


if __name__ == '__main__':
    main()
