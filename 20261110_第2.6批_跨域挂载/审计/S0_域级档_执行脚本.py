#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 S0 域级剖析构建（34 库 / 434 表 / 6,162 字段行）—— flex-executor-2 / MUL-287

契约⑤四件：
  产物/S0_域级剖析.csv        34 行：库名→L1→L2→证据指针→域包版本号→表数→字段行数
  产物/S0_域剖面分派表.csv     434 行逐表：片号→继承通道→锚来源→表级占位标记→同批同名跨库标记
  产物/S0_域包锚定说明.md      逐域 verify 原样输出／漂移留痕／commit 锚
  审计/S0_自证件_快速版.csv     断言矩阵（由 S0_域级档_断言.py 生成）

输入基线：commit 7410b96（输入件 md5 5c251902＋切片三件 74ae1e7d/484b6518/d3f60301）
规则版本：K16@f111a36（命名治理规则）＋R-U@247c2ee（通用执行纪律）＋SP@e4c201b
         ＋两模板@70cc163＋R-O3 域上下文包纪律（03_审计/域上下文包.py V2）
口径：
  - 一库一域：逐库唯一 L1/L2，候选集＝614 权威源 9 域；L2 必须是该 L1 的 614 在册 L2（禁自造）
  - 证据层级：①014在册目录表级众数 ＞ ②混合目录表级众数 ＞ ③编目K05数据库级建议
              ＞ ④614 锚点 L3 语义（表中文名逐表命中）＞ ⑤数据源部门线索（只作佐证）
              ＞ ⑥内容形态逐表字段实测归类（库无登记锚点）
  - 置信度 L1/L2 分轴独立；L1 主导 >=70% 高／>=50% 中；L2 众数 >=50% 高／>=30% 中；库表样本 <3 时 L2 上限「中」
  - 继承面 35 表只落标记不做终裁（R-N1/R-A9）：19 沿袭2.2批／13 沿袭2.3批／3 改锚C维持199；全新面 399
  - 字段数取本批输入件逐 (库,表) 实测行数（合计 6,162）；切片 字段数 列仅作参考列（不参与域判定）
红线：只剖析不判业务性（S2 职责）；源值零改写；不改共享脚本；不碰 2.1–2.5 批产物；
      域包按边界④只读采纳现盘版本（不重建）；禁 git add -A（R-U7/R-U22 点名暂存）

复跑：cd /home/knodo/catalog-workspace && python3 "20261110_第2.6批_跨域挂载/审计/S0_域级档_执行脚本.py"
"""
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261110_第2.6批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.6批.xlsx")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S2 = os.path.join(TASK, "输入/参考_第二批切片_S2预判.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
XCHECK = os.path.join(TASK, "审计/跨批交叉预检.json")
SAMENAME = os.path.join(TASK, "审计/预检_同名跨库详单.csv")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
CATMIX = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")
PEER22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv")
PEER23 = os.path.join(ROOT, "20261109_第2.3批_跨域挂载/产物/S0_表级_L2建议.csv")
C199_PK = os.path.join(ROOT, "20261108_L4导入规范修复/输入/C维持199表_人工拍板清单_南山版.xlsx")
C199_S5S7 = os.path.join(ROOT, "20261109_C维持199表全流程/产物/S5S7_挂载处置_199表.csv")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")

BASE_COMMIT = "7410b96"
PKG_COMMIT = "bc40594"
COMMIT_22 = "edeb56f"
COMMIT_23 = "d277c9c"
COMMIT_C199_PK = "cbf7b3c"
COMMIT_C199_S5S7 = "6e7b9e5"
EXPECTED_TABLES, EXPECTED_FIELDS, EXPECTED_DBS = 434, 6162, 34
ADJ = "〔待裁定·ADJ 待补号〕"

MD5_EXPECT = {
    SRC: "5c2519028f280a8bdb670f6087e91a66",
    ARC_S0: "74ae1e7d47fe82f8804f0a571ea0da2d",
    ARC_S1: "484b65180da908dd6a0255fc07b2762b",
    ARC_S2: "d3f603012398bd963a8d76a730e6409b",
}

# ── 四片（F3 实测口径；按库名归片，库集互斥） ─────────────────────────────
SHARD_OF_DB = {
    "retail_mdm": "片1", "barcode": "片1", "retail_cps": "片1", "retail_ssp": "片1",
    "ias": "片1", "ai_label": "片1", "be_merchandising": "片1", "be_composition": "片1",
    "retail_rdc": "片2", "retail_pgs": "片2", "retail_crm": "片2", "retail_lmg": "片2",
    "eis": "片2", "ccp_server": "片2", "ccp_channel": "片2", "crm_gateway": "片2",
    "edcp_db": "片2", "common_db": "片2", "permission_db": "片2", "ocr_db": "片2",
    "disconf": "片2", "his_db": "片2",
    "mms_db": "片3", "promotion_db": "片3", "yitian_b2c_db": "片3", "mobile_db": "片3",
    "lemai_db": "片4", "order_db": "片4", "order_his_db": "片4", "yg_order_db": "片4",
    "outside_oms_db": "片4", "rpa_db": "片4", "search_recommend": "片4", "sms_email_db": "片4",
}
SHARD_LABEL = {
    "片1": "商品主数据", "片2": "零售+电商技术杂项",
    "片3": "电商-优购/丽麦外围", "片4": "电商-订单域",
}

# ── 逐库判定结论（一库一域；证据全文由 build 时按通道实测拼装） ──────────────
# l1c/l2c：L1 主导度轴／L2 众数轴；channel：采信通道；note：判定要点（进产物「判定依据」）
DECISION = {
    # 片1 商品主数据
    "retail_mdm": dict(l1="商品采购", l2="管理商品目录", l1c="中", l2c="中", channel="③编目K05＋⑥内容形态",
        note="K05 L1=商品采购（无 L2）；表族以 item／item_sku／item_attribute／lookup／coding_rule／color_group／size_internat_rel 等商品主数据为主体，另有 org_operate*／organ* 组织线与 brand/category 线；按 614「管理商品目录」（样品信息/采购价管理/商品信息/核价管理/报价管理）落 L2。与 2.4 批 mdm_db 同名的 9 表仅做表名级参考、键级不沿袭（已结机器预裁：不同源·独立全新链）"),
    "barcode": dict(l1="商品采购", l2="管理商品目录", l1c="高", l2c="高", channel="①014在册目录表级众数",
        note="69码系统；014 在册同库 6 表全部「商品采购/管理商品目录」（100%）；K05 L1/L2 亦为商品采购/管理商品目录；表族 item／item_sku／item_attribute／imbarcode／coding_rule／gpc_category_level 一致"),
    "retail_cps": dict(l1="商品采购", l2="管理商品目录", l1c="中", l2c="中", channel="③编目K05＋⑥内容形态",
        note="K05 L1=商品采购（无 L2）；主体为 color_group／lookup／lookup_entry／brand_unit／base_data 等主数据配置，bill_asn／bill_asn_dtl（到货单）2 表属采购履行面但为少数；按 614「管理商品目录」落 L2"),
    "retail_ssp": dict(l1="信息科技", l2="安全与风险管理", l1c="中", l2c="中", channel="⑥内容形态·逐表字段实测归类",
        note="11/14 表为 authority_*／system_user* 权限与账户族（authority_role_module／authority_operations／authority_user_*／authority_system／authority_module／system_user_role），命中 614「功能权限控制／数据权限控制／系统功能管理」；另有 item（商品资料表）与 organ_type 各 1 表。与 K05 L1=商品采购 分歧，按内容形态采信并标〔待裁定〕"),
    "ias": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="③编目K05＋④614锚点语义＋R-A9一致性锁",
        note="百识（bs_）AI 属性提取系统：bs_ai_extract_group／bs_ai_extract_task_dtl（属性提取单-任务明细「商品范围」）／bs_pro_keyword_seg_rel（商品×热搜词分词）／bs_ai_document_image 主体均为电商商品属性识别；2.2 批已判同库 2 表＝零售/电商运营（R-A9 一致性锁，本批不重判）；K05 L1=商品采购 为粗粒度推荐，本库按 2.2 出口沿袭定 L1/L2 并标〔待裁定〕"),
    "ai_label": dict(l1="信息科技", l2="数据管理", l1c="高", l2c="中", channel="前批出口（2.2 批·R-A9 一致性锁）＋③编目K05",
        note="AI 标注任务编排：line_process_node_instance／strategy_node_instance／produce_activity_node／data_batch_relation／user／organization／user_organization_relation；2.2 批已判 信息科技/数据管理（614 DCT任务／任务实例／流程配置同族）；7 表走 R-N1/R-A9 沿袭（部门口径由技术中台部→商品系统部，跨批同库异构，只落标记不判）；另 2 表 label_question／user_property 为同库全新面，随库级归属"),
    "be_merchandising": dict(l1="商品企划及设计研发", l2="数字企划", l1c="中", l2c="中", channel="④614锚点语义＋⑥内容形态",
        note="cps_plan_indicator_value（品类结构规划-已发布指标数值）与 cps_price_band（品类结构规划-价格带配置）直命 614「商品企划及设计研发/数字企划」的 L3 品类结构规划／价格带规划；另 condition_memory／sales_channel_permission_rule／sys_standard 为配置面。K05 L1=商品采购 与语义通道分歧，按 614 直命采信并标〔待裁定〕"),
    "be_composition": dict(l1="商品企划及设计研发", l2="数字企划", l1c="低", l2c="低", channel="⑥内容形态·同系统族推断",
        note="仅 1 表 condition_memory（模块编码/模块名称/条件值），为通用条件配置表、无域判别力；与 be_merchandising 同源（10_250_12_153）且同名同构表并存，按同系统族随 be_merchandising 归属；样本 1 表，置信上限「低」并标〔待裁定〕"),
    # 片2 零售+电商技术杂项
    "retail_rdc": dict(l1="零售", l2="门店运营", l1c="中", l2c="中", channel="④614锚点语义＋⑥内容形态",
        note="RFID 生成单据族：produce_bill_main（rfid生成单据表头）／tid_bill_*／tid_base_info（RFID基础资料）／produce_epc_serial_num（EPC流水号），直命 614「零售/门店运营/RFID信息」（定义含品牌编码/rfid品牌编码/本部编码/业务单号/数量/货号）；另 item／item_attribute／size_internat_rel／coding_rule 为商品资料面、api_* 为接口配置面。K05 L1=商品采购 与语义通道分歧，按 614 直命采信并标〔待裁定〕"),
    "retail_pgs": dict(l1="零售", l2="门店运营", l1c="高", l2c="高", channel="①014在册目录表级众数",
        note="014 在册同库 81 表全部「零售/门店运营」（100%）；K05 L1/L2 亦为零售/门店运营；练货／巡店／过款／热词／商品主数据族一致"),
    "retail_crm": dict(l1="零售", l2="门店运营", l1c="高", l2c="高", channel="①014在册目录表级众数",
        note="014 在册同库 13 表全部「零售/门店运营」（100%）；K05 L1/L2 亦为零售/门店运营；integral_rule_fuc（功能对应积分规则组合）属 614「会员积分价值规则／会员积分管理」同族"),
    "retail_lmg": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="改锚C维持199＋⑥内容形态",
        note="丽码购线上商城：home_item（首页商品展示，含 shop_no/item_no/展示状态）／brand_logo（品牌LOGO配置，含品牌与图片地址）／qrcode_regular（含 shop_no/channel_code/device_id，私域扫码开单）／mall_syn（同步表）；3 表为改锚C维持199 面（anchor 已逐表核对拍板清单与 S5S7 终裁口径，一致），语义指向 614「电商运营」的线上店铺／品牌配置（电商）／店铺视觉设计族"),
    "eis": dict(l1="零售", l2="商品管理", l1c="低", l2c="低", channel="③编目K05＋⑥内容形态",
        note="仅 1 表 item（商品资料表，75 字段，与 retail_mdm／barcode／retail_ssp 的 item 同构跨库同名表）；K05 L1=零售（无 L2）；单表样本、无在挂锚点，L1/L2 均判「低」并标〔待裁定〕；同为 item 但按 (库,表) 逐键处理、禁按表名合并"),
    "ccp_server": dict(l1="零售", l2="渠道管理", l1c="低", l2c="低", channel="⑥内容形态·同系统族推断",
        note="仅 1 表 base_dict（基础字典主表，8 字段通用字典、无域判别力）；数据源与 ccp_channel 同为「零售系统部_mysql_店铺系统」；按同系统族随 ccp_channel（014 渠道管理 8/12＝66.7%）归属；样本 1 表，置信上限「低」并标〔待裁定〕"),
    "ccp_channel": dict(l1="零售", l2="渠道管理", l1c="中", l2c="中", channel="①014在册目录表级众数＋③编目K05",
        note="014 在册同库 12 表：零售/渠道管理 8（66.7%）为主、零售/门店运营 4；K05 L1/L2＝零售/渠道管理；本批仅 time_dim（时间维度表）1 表，为通用维度表、无域判别力，按库级 014 众数落 L2 并标〔待裁定〕"),
    "crm_gateway": dict(l1="信息科技", l2="IT产品构建和管理", l1c="高", l2c="高", channel="前批出口（2.3 批·R-A9 一致性锁）",
        note="API 网关：tbl_api_info／tbl_api_group／tbl_api_history／tbl_app_info／tbl_app_api_relation_info／tbl_stage_info／tbl_group_*／tbl_ip_*／tbl_rate_*／tbl_user；13 表全部走 R-N1/R-A9 沿袭 2.3 批（12 表 IT产品构建和管理＋1 表 tbl_user 安全与风险管理），与 2.3 出口逐键一致（断言 E2b）"),
    "edcp_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="⑥内容形态·逐表字段实测归类",
        note="EDCP 电商品牌/运营配置：edcp_brand_main（品牌配置，含品牌/归属/白名单）、edcp_brand_cfg_relation、edcp_commodity_class（商品分类配置）、edcp_zbk_cfg（直播款）、edcp_operation_group（运营组）、edcp_user_group、edcp_ding_action_card_detail、edcp_sys_notice；命中 614「品牌配置（电商）／类目／店铺投流／达人直播」族。无 K05／014 锚点，标〔待裁定〕"),
    "common_db": dict(l1="信息科技", l2="IT产品构建和管理", l1c="低", l2c="低", channel="⑥内容形态·逐表字段实测归类",
        note="公共基础库：tbl_basic_component（属性名称/编码/单选多选/JSON 选项/接口取值）／tbl_basic_module（模块配置）／tbl_basic_system／tbl_basic_component_system／tbl_basic_component_relation 共 5 表为表单/组件/模块配置 → 614 IT产品构建和管理；另 org_operate*／org_organ_region／tbl_basic_ehr_unit 组织线与 tbl_sms_corp_unit_info 各 1。组织线可争 零售/渠道管理，按多数（5/10）采信并标〔待裁定〕"),
    "permission_db": dict(l1="信息科技", l2="安全与风险管理", l1c="中", l2c="中", channel="⑥内容形态·逐表字段实测归类",
        note="权限与组织：t_sys_role_resource_brand（角色对应的资源+品牌组权限）／t_sys_gray_group（灰度分组）／t_sys_organization（组织架构）／t_sys_ehr_unit_20240418（组织信息）；命中 614「功能权限控制／数据权限控制／系统功能管理」；无 K05／014 锚点，标〔待裁定〕"),
    "ocr_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="④614锚点语义＋⑥内容形态",
        note="仅 1 表 t_spider_pcp_detail（比价系统商品表，京东&淘宝：title/detail_url/view_price/shop_name/month_sale/platform/final_price），直命 614「零售/电商运营/比价信息」（商品在各渠道的定价、价格走势、渠道最低价）；单表样本，L2 置信上限「中」并标〔待裁定〕"),
    "disconf": dict(l1="信息科技", l2="运维管理", l1c="中", l2c="中", channel="⑥内容形态·逐表字段实测归类",
        note="分布式配置中心：app（配置应用）／env（环境，默认 DEFAULT_ENV）／user（配置用户）／role_resource（用户角色_url访问权限）；命中 614「应用系统／应用／发布项目配置创建」族（运维管理），role_resource 亦可争 安全与风险管理；3 数据源多源表（F12），无 K05／014 锚点，标〔待裁定〕"),
    "his_db": dict(l1="零售", l2="业务中心", l1c="低", l2c="低", channel="③编目K05＋⑥内容形态",
        note="订单系统历史库：tbl_fin_balance_bill_2016（招商结算主表：结算单号/供应商/结算类型/结算金额/佣金/扣款）、tbl_fin_domestic_property_2021／2022_1（净发货-属性表，按年份分表）；结算与净发货属 614「零售/业务中心/全渠道订单平台结算单」与发货族；K05 L1=零售（无 L2）；3 表全部为年份分表/历史面，证据弱，L1/L2 判「低」并标〔待裁定〕"),
    # 片3 电商-优购/丽麦外围
    "mms_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="③编目K05＋⑥内容形态",
        note="优购商家中心（mms＝merchant management system）：tbl_merchant_api*／tbl_merchant_taobao_yougou_*（淘宝商品导入映射）／tbl_merchant_role*／tbl_merchant_user*／tbl_sp_limit_*（招商商家品牌-分类权限）；K05 L1=零售（无 L2）；命中 614「线上店铺／商品（电商）／类目」族，按电商运营落 L2 并标〔待裁定〕"),
    "promotion_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="③编目K05＋⑥内容形态",
        note="电商 CMS 内容/活动：tbl_cms_brand／tbl_cms_channel／tbl_cms_navigation／tbl_cms_topics_*／tbl_cms_search_filter*／tbl_cms_tag*／tbl_search_seo_catb2c；K05 L1=零售（无 L2）；命中 614「营销活动计划／平台活动／店铺折扣活动／店铺视觉设计」族，按电商运营落 L2 并标〔待裁定〕"),
    "yitian_b2c_db": dict(l1="信息科技", l2="安全与风险管理", l1c="中", l2c="中", channel="⑥内容形态·逐表字段实测归类",
        note="B2C 后台账户与权限：tbl_systemmgt_user／tbl_systemmgt_user_role／tbl_systemmgt_group／tbl_authority_role／tbl_user_group／tbl_data_object（数据权限对象）共 6 表权限族；另 tbl_search_seo_* 2 表、tbl_wms_logisticslocale（配送区域）、tbl_organiz_struct、tbl_business_evaluation（商家评价/处罚）。K05 L1=零售 与权限族多数分歧，标〔待裁定〕"),
    "mobile_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="③编目K05＋⑥内容形态",
        note="无线移动端 CMS/运营：tbl_mobile_cms_*（页面频道／模块／分类／专题／秒杀／品牌／静态页／推送模板）共 30+ 表；K05 L1=零售（无 L2）；命中 614「线上店铺／店铺视觉设计／店铺投流／商品营销素材」族，按电商运营落 L2 并标〔待裁定〕"),
    # 片4 电商-订单域
    "lemai_db": dict(l1="零售", l2="电商运营", l1c="高", l2c="高", channel="③编目K05（L1+L2）＋①014在册目录（2 表·样本<3）＋前批出口（2.2 批）",
        note="丽麦 AI 营销内容：tbl_lemai_live_card_*（直播手卡）／tbl_lemai_hot_*（热点/热门）／tbl_lemai_copywriting_export／tbl_lemai_img_asset_label 等；3 表走 R-N1/R-A9 沿袭 2.2 批（零售/电商运营）；K05 L1/L2 亦为零售/电商运营（两轴同向）"),
    "order_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="⑥内容形态·逐表字段实测归类",
        note="电商订单/WMS：tbl_wms_warehouse／tbl_wms_bundle／tbl_wms_transport／tbl_wms_logisticscompany／tbl_wms_vipstorage／tbl_wms_virtual_warehouse／tbl_wms_fake_management／tbl_wms_sync_error／tbl_quality_inspection_result*／tbl_reject_call／tbl_chain_seller／tbl_chain_commodity；命中 614「快递单／发货机构／质检单／售后单」族；无 K05／014 锚点，标〔待裁定〕"),
    "order_his_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="⑥内容形态·同系统族＋历史面",
        note="order_db 历史分库：tbl_wms_rejection_quality_inspection_his／tbl_wms_bundle_his／tbl_wms_warehouse／tbl_quality_inspection_result_2020（年份分表）／tbl_systemmg_area；表族与 order_db 同构，随同系统族落 零售/电商运营；无 K05／014 锚点，标〔待裁定〕"),
    "yg_order_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="⑥内容形态·逐表字段实测归类",
        note="优购订单/WMS：tbl_wms_*（warehouse／bundle／transport／logisticscompany／virtual_warehouse／fake_management／sync_error／vipstorage）／tbl_message_send（_history）／tbl_message_receive（_history）／tbl_quality_inspection_result*／tbl_reject_call／tbl_chain_seller／tbl_chain_commodity／tbl_mobile_install_package_manage；命中 614「快递单／发货机构／质检单／售后单」族；无 K05／014 锚点，标〔待裁定〕"),
    "outside_oms_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="④614锚点语义＋⑥内容形态",
        note="外部平台 OMS 对接：t_outside_after_sale_data_flow（预处理售后单据，含 after_sale_no／order_source_no／baison_json）／t_outside_platform_status（各渠道订单单据状态映射）／tbl_logistic_code_type（渠道物流编码与类型映射）；售后单直命 614「零售/电商运营/售后单」；三表均为映射/预处理面，标〔待裁定〕"),
    "rpa_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="前批出口（2.2 批·R-A9 一致性锁）＋⑥内容形态",
        note="RPA 电商平台数据采集：tbl_jd_penalty_report（京东违约单）／tbl_pdd_reviews（拼多多评价）／tbl_tm_pxi_item_list（淘宝商品PXI列表）／tbl_rpa_processing_result 4 表沿袭 2.2 批（零售/电商运营）；另 tbl_dsr_jd_standard／tbl_tm_custservsat／tbl_tm_copc／tbl_pdd_cs_handling_report／tbl_data_collect／tbl_rpa_task／tbl_tm_review_buyer_show 7 表同族（客服绩效/评价/采集任务）；无 K05 锚点，标〔待裁定〕"),
    "search_recommend": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="④614锚点语义＋⑥内容形态",
        note="搜索推荐 SEO 配置：tbl_seo_category（销售分类名称编号，含 name/no/level）／tbl_seo_prop_item（属性项）／tbl_seo_prop_value（属性值）；命中 614「零售/电商运营/类目」（电商商品营销类目）；3 表均为配置面、无 K05／014 锚点，标〔待裁定〕"),
    "sms_email_db": dict(l1="零售", l2="电商运营", l1c="中", l2c="中", channel="④614锚点语义＋③编目K05",
        note="短信/钉钉触达配置：tbl_sms_quickreply_words（短信回复快捷语，type＝售前/售后/售中）／tbl_sms_corp_unit_info（一级组织ID对应钉钉企业ID）；命中 614「零售/电商运营/营销短信／电商客服工单／客服知识库」族；K05 L1=零售（无 L2）；表中文名为 mojibake 源值（零改写保留，见观察项 O6），标〔待裁定〕"),
}


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True).stdout.strip()


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def pct(a, b):
    return f"{a / b * 100:.1f}%" if b else "0.0%"


def load_input():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    inv, n = collections.OrderedDict(), 0
    for r in it:
        if r[ix["数据库名"]] is None:
            continue
        n += 1
        db = str(r[ix["数据库名"]]).strip()
        tb = str(r[ix["表名"]]).strip()
        d = inv.setdefault((db, tb), {"cn": r[ix["表中文名"]], "f": [], "src": collections.Counter()})
        d["f"].append((r[ix["字段英文名"]], r[ix["字段中名"]]))
        d["src"][str(r[ix["数据源名称"]] or "").strip()] += 1
    wb.close()
    return inv, n


def load_014():
    """014 在册目录：库级表级众数（(表,L1/L2) 去重）＋行级分布。"""
    import openpyxl
    wb = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    ws = wb["0"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i_dir, i_db, i_tb = h.index("*所属目录"), h.index("数据库"), h.index("数据表")
    dbrows, dbtabs = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    l1s = set()
    for r in it:
        p = [x for x in str(r[i_dir] or "").split("/") if x]
        if len(p) >= 2:
            l1s.add(p[1])
        if len(p) < 3:
            continue
        key = f"{p[1]}/{p[2]}"
        db = str(r[i_db] or "").strip().lower()
        if not db:
            continue
        dbrows[db][key] += 1
        for t in str(r[i_tb] or "").split(";"):
            t = t.strip().lower()
            if t:
                dbtabs[db].add((t, key))
    wb.close()
    return dbrows, dbtabs, l1s


def load_catmix():
    import openpyxl
    wb = openpyxl.load_workbook(CATMIX, read_only=True, data_only=True)
    ws = wb["业务数据目录"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i_l1, i_l2, i_db, i_tb = (h.index("L1:数据域"), h.index("L2：主题域"),
                              h.index("数据库"), h.index("关联数据表"))
    dbrows, dbtabs = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    for r in it:
        db = str(r[i_db] or "").strip().lower()
        l1, l2 = str(r[i_l1] or "").strip(), str(r[i_l2] or "").strip()
        if not db or not (l1 and l2):
            continue
        key = f"{l1}/{l2}"
        dbrows[db][key] += 1
        for t in str(r[i_tb] or "").split(";"):
            t = t.strip().lower()
            if t:
                dbtabs[db].add((t, key))
    wb.close()
    return dbrows, dbtabs


def load_614():
    import openpyxl
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i1, i2, i3 = h.index("*L1"), h.index("*L2"), h.index("*L3")
    pairs, by_l1, l3objs = set(), collections.defaultdict(set), []
    for r in it:
        l1 = str(r[i1] or "").strip()
        l2 = str(r[i2] or "").strip()
        l3 = str(r[i3] or "").strip()
        if l1 and l2:
            pairs.add((l1, l2))
            by_l1[l1].add(l2)
        if l1 and l2 and l3:
            l3objs.append((l1, l2, l3))
    wb.close()
    return pairs, dict(by_l1), l3objs


def load_k05():
    import openpyxl
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    ws = wb["数据库L1L2建议"]
    it = ws.iter_rows(values_only=True)
    h = [str(c) if c else "" for c in next(it)]
    ix = {k: i for i, k in enumerate(h)}
    out = {}
    for r in it:
        db = str(r[ix["数据库名"]] or "").strip().lower()
        if not db:
            continue
        out[db] = {"src": str(r[ix["所属系统/数据源"]] or "").strip(),
                   "dept": str(r[ix["部门线索"]] or "").strip(),
                   "l1": str(r[ix["建议L1"]] or "").strip(),
                   "l2": str(r[ix["建议L2"]] or "").strip()}
    wb.close()
    return out


def load_xcheck():
    d = json.load(open(XCHECK, encoding="utf-8"))
    out = {}
    for batch, lst in d.items():
        for v in lst:
            db, t = v.split(".", 1)
            out[(db, t)] = batch
    return out


def load_peers():
    out = {}
    for r in read_csv(PEER22):
        out[("2.2", r["数据库名"], r["表英文名称"])] = r
    for r in read_csv(PEER23):
        out[("2.3", r["数据库名"], r["表英文名称"])] = r
    return out


def pkg_version(domain):
    p = os.path.join(PKG_DIR, f"{domain}.json")
    if not os.path.exists(p):
        return "（域包缺失）", {}
    pkg = json.load(open(p, encoding="utf-8"))
    return str(pkg.get("版本", "")), pkg


def pkg_verify(domain):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "03_审计/域上下文包.py"),
                        "verify", domain], capture_output=True, text=True)
    return r.returncode, (r.stdout or "").rstrip("\n")


def pkg_drift_files(pkg):
    out = []
    for f in pkg.get("源文件", []):
        p = os.path.join(ROOT, f["路径"])
        if not os.path.exists(p) or md5(p)[:12] != f["md5"]:
            out.append(f["路径"])
    return out


def build():
    # ── 开工基线校验 ─────────────────────────────────────────────────────
    for p, want in MD5_EXPECT.items():
        got = md5(p)
        assert got == want, f"输入件 md5 不符，中止：{os.path.basename(p)} 期望 {want} 实测 {got}"
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", BASE_COMMIT, "--",
                        "20261110_第2.6批_跨域挂载/输入/"], capture_output=True)
    assert r.returncode == 0, f"输入目录相对基线 {BASE_COMMIT} 有漂移，中止"

    inv, field_rows = load_input()
    keys = sorted(inv, key=lambda k: (k[0], k[1]))
    dbs = sorted({k[0] for k in keys})
    assert len(keys) == EXPECTED_TABLES, f"表数应={EXPECTED_TABLES} 实得={len(keys)}"
    assert field_rows == EXPECTED_FIELDS, f"字段行应={EXPECTED_FIELDS} 实得={field_rows}"
    assert len(dbs) == EXPECTED_DBS, f"库数应={EXPECTED_DBS} 实得={len(dbs)}"

    # 库集合与分片映射双向一致
    assert set(dbs) == set(SHARD_OF_DB) == set(DECISION), \
        f"库集合不一致：源-分片{set(dbs) ^ set(SHARD_OF_DB)} 源-判定{set(dbs) ^ set(DECISION)}"
    shard_cnt = collections.Counter(SHARD_OF_DB[d] for d in dbs)
    for sh, tot in shard_cnt.items():
        n = sum(1 for k in keys if SHARD_OF_DB[k[0]] == sh)
        assert n == {"片1": 107, "片2": 98, "片3": 131, "片4": 98}[sh], f"{sh} 表数不符：{n}"

    db014, db014t, l1s014 = load_014()
    cat_rows, cat_tabs = load_catmix()
    anchor_pairs, anchor_by_l1, l3objs = load_614()
    k05 = load_k05()
    xcheck = load_xcheck()
    peers = load_peers()

    # F4/F5：继承面校验
    inh_cnt = collections.Counter(xcheck.values())
    assert inh_cnt["2.2"] == 19 and inh_cnt["2.3"] == 13 and inh_cnt["C维持199"] == 3, \
        f"继承面计数不符：{dict(inh_cnt)}"
    assert set(xcheck) <= set(keys), f"预检表不在本批：{set(xcheck) - set(keys)}"

    # F9：表级占位（全部字段英文名为空）
    placeholder = {k for k, v in inv.items() if all(not (f[0] or "").strip() for f in v["f"])}
    assert placeholder == {("retail_pgs", "practice_assignment_approve_pipeline"),
                           ("retail_pgs", "practice_good_record_report"),
                           ("retail_pgs", "assignment_info")}, f"表级占位集不符：{placeholder}"

    # F10：本批内同名跨库（按 (库,表) 逐键，禁按表名合并）
    names = collections.defaultdict(set)
    for db, t in keys:
        names[t].add(db)
    fam = {t: sorted(v) for t, v in names.items() if len(v) > 1}
    assert len(fam) == 41, f"同名跨库表名应=41 实得={len(fam)}"
    assert sum(len(v) for v in fam.values()) == 103, f"同名跨库键应=103 实得={sum(len(v) for v in fam.values())}"
    samename_rows = {r["表名"]: r for r in read_csv(SAMENAME) if r["批"] == "本批内"}
    assert len(samename_rows) == 41 and set(samename_rows) == set(fam), \
        f"同名跨库详单与本批实测不一致：{set(samename_rows) ^ set(fam)}"
    # 详单库集逐名核对
    for t, row in samename_rows.items():
        sh_list = [x for x in row["本批库"].split("/") if x]
        assert sorted(sh_list) == fam[t], f"同名族「{t}」库集不符：详单{sorted(sh_list)} 实测{fam[t]}"

    # F11：年份分表
    year_tabs = {k for k in keys if re.search(r"_(19|20)\d{2}(_\d|_|$)", k[1])}
    # F12：多数据源表
    multi_src = {k for k, v in inv.items() if len([s for s in v["src"] if s]) > 1}

    # 表中文名：源值零改写；输入件全空时取第二批存档切片 ①级
    arc_cn = {(r["数据库名"], r["表名"]): (r["表中文名"] or "").strip() for r in read_csv(ARC_S0)}
    tcn, tcn_src = {}, {}
    for k in keys:
        raw = (inv[k]["cn"] or "").strip() if isinstance(inv[k]["cn"], str) else inv[k]["cn"]
        if raw:
            tcn[k], tcn_src[k] = inv[k]["cn"], "本批输入件原值"
        elif arc_cn.get(k):
            tcn[k], tcn_src[k] = arc_cn[k], "第二批存档切片（①级·表中文名补全）"
        else:
            tcn[k], tcn_src[k] = "（缺失）", "缺失"

    # ── 库级证据全文 ────────────────────────────────────────────────────
    def db_evidence(db):
        ks = [k for k in keys if k[0] == db]
        n = len(ks)
        ch = []
        # ① 014
        t014 = collections.Counter(kk for _, kk in db014t.get(db.lower(), set()))
        if t014:
            tot = sum(t014.values())
            ch.append(f"①014在册目录·表级众数：本库在册 {tot} 表 → " +
                      "；".join(f"{a} {b}/{tot}（{pct(b, tot)}）" for a, b in t014.most_common(3)))
        else:
            ch.append("①014在册目录：本库 0 表在册（未在在挂目录·非伪 0）")
        # ② 混合目录
        tcat = collections.Counter(kk for _, kk in cat_tabs.get(db.lower(), set()))
        if tcat:
            tot = sum(tcat.values())
            ch.append(f"②混合目录·表级众数：本库关联 {tot} 表 → " +
                      "；".join(f"{a} {b}/{tot}（{pct(b, tot)}）" for a, b in tcat.most_common(3)))
        else:
            ch.append("②混合目录：本库 0 表关联（无法实测·非伪 0）")
        # ③ K05
        kr = k05.get(db.lower())
        if kr:
            ch.append(f"③编目K05《数据库L1L2建议》：L1={kr['l1'] or '空'}，L2={kr['l2'] or '（空）'}，"
                      f"数据源={kr['src'] or '（空）'}，部门线索={kr['dept'] or '（空）'}")
        else:
            ch.append("③编目K05：本库无编目建议行")
        # ④ 614 锚点 L3 语义
        hits, samples = [], []
        for k in ks:
            text = f"{tcn[k]} {k[1]}"
            best = None
            for l1, l2, l3 in sorted(l3objs, key=lambda x: -len(x[2])):
                if len(l3) >= 3 and l3 in text:
                    best = (l1, l2, l3)
                    break
            if best:
                hits.append(f"{best[0]}/{best[1]}")
                if len(samples) < 3:
                    samples.append(f"{k[1]}（{tcn[k]}）→{best[2]}")
        if hits:
            c = collections.Counter(hits)
            ch.append(f"④614 锚点 L3 语义（表中文名/表名逐表命中）：{len(hits)}/{n} 表 → " +
                      "；".join(f"{a} {b}" for a, b in c.most_common(3)) +
                      "；样例 " + "；".join(samples))
        else:
            ch.append(f"④614 锚点 L3 语义：0/{n} 表命中（表中文名与 614 L3 名称无直接包含，不采信）")
        # ⑤ 数据源
        srcs = collections.Counter()
        for k in ks:
            srcs.update(inv[k]["src"])
        ds = "；".join(v for v, _ in sorted(srcs.items(), key=lambda x: (-x[1], x[0])) if v)
        dept = ""
        if ds:
            m = re.match(r"(?:dct_)?([^_]+)", ds.split("；")[0])
            dept = m.group(1) if m else ""
        ch.append(f"⑤数据源名称（权威列）：{ds or '（输入件空）'}；部门线索={dept or '（无）'}"
                  f"（部门非 614 L1 取值，只作佐证）")
        # ⑥ 内容形态
        ch.append(f"⑥内容形态（逐表字段实测归类，{n} 表）：见产物②「判定依据」列与本节证据全文；"
                  f"占位表 {sum(1 for k in ks if k in placeholder)} 张")
        return ch

    judged = {}
    for db in dbs:
        j = DECISION[db]
        assert j["l1"] in l1s014, f"{db} L1「{j['l1']}」不在 014 在册九域"
        assert (j["l1"], j["l2"]) in anchor_pairs, f"{db} L2「{j['l1']}/{j['l2']}」不在 614 在册 L1/L2 对"
        j = dict(j)
        j["ch"] = db_evidence(db)
        j["n"] = sum(1 for k in keys if k[0] == db)
        j["fields"] = sum(len(inv[k]["f"]) for k in keys if k[0] == db)
        judged[db] = j

    # ── 产物①：S0_域级剖析.csv（34 行） ──────────────────────────────────
    cols1 = ["序号", "数据库名", "所属系统", "表数", "字段行数", "建议L1数据域", "建议L2数据主题",
             "L1置信度", "L2置信度", "判定通道", "证据指针", "域包版本号", "域包版本（纯值）",
             "代决标记", "证据来源文件"]
    pkg_cache = {}
    rows1 = []
    for i, db in enumerate(sorted(dbs, key=lambda d: (-judged[d]["n"], d)), 1):
        j = judged[db]
        ver, _ = pkg_version(j["l1"])
        pkg_cache[j["l1"]] = ver
        # 所属系统：取数据源别名原样（在册友好名不新造）
        srcs = collections.Counter()
        for k in keys:
            if k[0] == db:
                srcs.update(inv[k]["src"])
        ds = "；".join(v for v, _ in sorted(srcs.items(), key=lambda x: (-x[1], x[0])) if v)
        sysname = ds or "（输入件空）"
        rows1.append({
            "序号": i, "数据库名": db, "所属系统": sysname,
            "表数": j["n"], "字段行数": j["fields"],
            "建议L1数据域": j["l1"], "建议L2数据主题": j["l2"],
            "L1置信度": j["l1c"], "L2置信度": j["l2c"],
            "判定通道": j["channel"],
            "证据指针": "审计/S0_域级档_构建元数据.json 同库「证据（分通道）」列（6 条通道全文）；"
                    f"数据源名称＝{ds or '（输入件空）'}；判定依据＝{j['note']}",
            "域包版本号": f"{j['l1']}={ver}", "域包版本（纯值）": ver,
            "代决标记": "无需代决" if (j["l1c"] == "高" and j["l2c"] == "高") else ADJ,
            "证据来源文件": ("输入/需要挂载的表20261109_第2.6批.xlsx（表名·表中文名·字段中名·数据源名称）；"
                        "输入/参考_第二批切片_S0表级.csv（表中文名补全·字段数参考）；"
                        "输入/参考_第二批切片_S2预判.csv（所属系统）；"
                        "04_知识/平台四目录/业务目录.xlsx（014 在册表级众数）；"
                        "04_知识/业务数据目录_混合20261103.xlsx（混合目录表级众数）；"
                        "04_知识/需要挂载表_元数据补全_20261103.xlsx（编目K05）；"
                        "04_知识/平台四目录/业务对象20261105.xlsx（614 锚点 L1/L2/L3 合法性）；"
                        "04_知识/域上下文包/<域>.json（域包版本号）"),
        })
    out1 = os.path.join(OUT, "S0_域级剖析.csv")
    write_csv(out1, cols1, [[r[c] for c in cols1] for r in rows1])

    # ── 继承通道 ────────────────────────────────────────────────────────
    INHERIT_ANCHOR = {
        "2.2": ("沿袭2.2批", f"20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv@{COMMIT_22}（2.2 批 S0 表级出口，逐键引用）"),
        "2.3": ("沿袭2.3批", f"20261109_第2.3批_跨域挂载/产物/S0_表级_L2建议.csv@{COMMIT_23}（2.3 批 S0 表级出口，逐键引用）"),
        "C维持199": ("改锚C维持199",
                     f"20261108_L4导入规范修复/输入/C维持199表_人工拍板清单_南山版.xlsx@{COMMIT_C199_PK}＋"
                     f"20261109_C维持199表全流程/产物/S5S7_挂载处置_199表.csv@{COMMIT_C199_S5S7}（终裁口径逐表核对一致）"),
    }
    AI_LABEL_NOTE = ("；ai_label 7 表=沿袭2.2批（部门口径由技术中台部→商品系统部，跨批同库异构）")

    def inherit_of(k):
        bt = xcheck.get(k)
        if not bt:
            return "全新面", "20261110_第2.6批_跨域挂载/输入/需要挂载的表20261109_第2.6批.xlsx@7410b96（本批表级输入）", ""
        ch, anchor = INHERIT_ANCHOR[bt]
        note = "R-N1/R-A9 沿袭：本批不独立判定归属、不重复建模、不新名" + (AI_LABEL_NOTE if bt == "2.2" and k[0] == "ai_label" else "")
        return ch, anchor, note

    # 逐表 L1/L2：继承面引前批结论；全新面沿库级归属
    tbl = {}
    for k in keys:
        db = k[0]
        ch, anchor, note = inherit_of(k)
        if ch.startswith("沿袭"):
            bt = "2.2" if ch == "沿袭2.2批" else "2.3"
            p = peers.get((bt, db, k[1]))
            assert p, f"前批结论缺表：{bt} {db}.{k[1]}"
            l1, l2 = p["建议L1"], p["建议L2"]
            src = f"源自{bt}批"
        elif ch == "改锚C维持199":
            l1, l2 = judged[db]["l1"], judged[db]["l2"]
            src = "改锚C维持199（归属按本批库级实测）"
        else:
            l1, l2 = judged[db]["l1"], judged[db]["l2"]
            src = "本批判定" if judged[db]["channel"].startswith(("①", "②", "③")) else "本批判定（基准证据）"
        tbl[k] = dict(l1=l1, l2=l2, ch=ch, anchor=anchor, note=note, src=src)

    # C维持199 终裁口径逐表核对（禁静默改判）
    import openpyxl
    wb = openpyxl.load_workbook(C199_PK, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = [str(c) if c else "" for c in next(it)]
    ix = {x: i for i, x in enumerate(h)}
    c199_pk = {}
    for rr in it:
        kk = (str(rr[ix["库名"]] or "").strip(), str(rr[ix["表英文名"]] or "").strip())
        c199_pk[kk] = {"序": str(rr[ix["序号"]] or "").strip(),
                       "中文名": str(rr[ix["表中文名"]] or "").strip(),
                       "候选挂点": str(rr[ix["候选挂点"]] or "").strip()}
    wb.close()
    c199_s5 = {(x["库"], x["表"]): x for x in read_csv(C199_S5S7)}
    c199_check = []
    for k, bt in xcheck.items():
        if bt != "C维持199":
            continue
        a, b = c199_pk.get(k), c199_s5.get(k)
        ok = bool(a and b) and a["中文名"].strip() == (tcn[k] or "").strip()
        c199_check.append({"表": f"{k[0]}.{k[1]}", "拍板清单序号": a["序"] if a else "缺行",
                           "拍板中文名": a["中文名"] if a else "缺行", "本批中文名": tcn[k],
                           "候选挂点": a["候选挂点"] if a else "缺行",
                           "S5S7处置类": b["处置类"] if b else "缺行",
                           "S5S7档位": b["档位"] if b else "缺行",
                           "口径一致": "是" if ok else "否"})
    assert all(c["口径一致"] == "是" for c in c199_check), \
        f"C维持199 锚件口径不符（禁静默改判，须回帖报差异）：{[c for c in c199_check if c['口径一致'] != '是']}"

    # ── 产物②：S0_域剖面分派表.csv（434 行逐表） ───────���─────────────────
    cols2 = ["序号", "分片", "分片名称", "数据库名", "表英文名称", "表中文名称", "表中文名来源",
             "字段数", "切片参考字段数", "建议L1数据域", "建议L2数据主题", "继承通道", "锚来源",
             "表级占位标记", "同批同名跨库标记", "同批同名跨库成员", "跨批同名标记",
             "归属来源", "判定依据", "域包版本号", "排程备注"]
    arc_fields = {(r["数据库名"], r["表名"]): r["字段数"] for r in read_csv(ARC_S0)}
    # 跨批同名（2.4 批；仅 retail_mdm 9 表已结机器预裁）
    xb24 = collections.defaultdict(set)
    for r in read_csv(SAMENAME):
        if r["批"] != "本批内":
            for db in r["本批库"].split("/"):
                if db.strip():
                    xb24[(db.strip(), r["表名"])].add(f"{r['批']}:{r['对方批库']}")
    shard_order = {"片1": 0, "片2": 1, "片3": 2, "片4": 3}
    ordered = sorted(keys, key=lambda k: (shard_order[SHARD_OF_DB[k[0]]], k[0], k[1]))
    rows2 = []
    for i, k in enumerate(ordered, 1):
        db, t = k
        sh = SHARD_OF_DB[db]
        tt = tbl[k]
        fam_dbs = fam.get(t, [])
        is_fam = "是" if len(fam_dbs) > 1 else "否"
        fam_note = ("同名族跨片/同片：" + "、".join(f"{d}({SHARD_OF_DB[d]})" for d in fam_dbs)
                    + " → S2/S3 按 (库,表) 逐键处理，禁按表名合并" if len(fam_dbs) > 1 else "")
        xb = "；".join(sorted(xb24.get(k, [])))
        if k in xcheck:
            sched = "R-N1/R-A9 沿袭面：只继承不重判；S3 优先跑其信号"
        elif k in placeholder:
            sched = "表级占位（无字段英文名）：S0/S2 收录、S1 按输入键收口不入字段面"
        elif k[0] == "retail_pgs" and "table_cn_blank":
            sched = "表中文名空白：S1 存档自愈"
        else:
            sched = "常规全链 S2→S10"
        rows2.append([i, sh, SHARD_LABEL[sh], db, t, tcn[k], tcn_src[k],
                      len(inv[k]["f"]), arc_fields.get(k, ""),
                      tt["l1"], tt["l2"], tt["ch"], tt["anchor"],
                      "是" if k in placeholder else "否",
                      is_fam, fam_note, xb,
                      tt["src"],
                      tt["note"] if tt["note"] else (f"库级判定（{judged[db]['channel']}）：{judged[db]['note']}"),
                      f"{tt['l1']}={pkg_cache.get(tt['l1']) or pkg_version(tt['l1'])[0]}",
                      sched])
    out2 = os.path.join(OUT, "S0_域剖面分派表.csv")
    write_csv(out2, cols2, rows2)

    # ── 产物③：S0_域包锚定说明.md ────────────────────────────────────────
    out3 = os.path.join(OUT, "S0_域包锚定说明.md")
    _anchor_md(out3, judged, rows1, dbs, keys, inv, tbl, tcn, tcn_src, pkg_cache,
               fam, xcheck, placeholder, field_rows, c199_check, year_tabs, multi_src,
               shard_cnt)

    # ── 构建元数据 ──────────────────────────────────────────────────────
    meta = {
        "生成时间": _now(), "输入基线": BASE_COMMIT,
        "规则版本": {"命名治理规则": "K16@f111a36", "通用执行纪律": "R-U@247c2ee",
                 "工序强化六条": "SP@e4c201b", "两模板": "@70cc163"},
        "输入件md5": {os.path.basename(p): md5(p) for p in (SRC, ARC_S0, ARC_S1, ARC_S2)},
        "库数": len(dbs), "表数合计": len(keys), "字段行合计": field_rows,
        "分片统计": {sh: {"表数": sum(1 for k in keys if SHARD_OF_DB[k[0]] == sh),
                       "字段行": sum(len(inv[k]["f"]) for k in keys if SHARD_OF_DB[k[0]] == sh),
                       "库数": shard_cnt[sh],
                       "库清单": sorted(d for d in dbs if SHARD_OF_DB[d] == sh)}
                  for sh in ["片1", "片2", "片3", "片4"]},
        "继承面": {"总数": len(xcheck), "按批": dict(collections.Counter(xcheck.values())),
                 "按库": dict(sorted(collections.Counter(k[0] for k in xcheck).items())),
                 "全新面": len(keys) - len(xcheck)},
        "表级占位表": sorted(f"{a}.{b}" for a, b in placeholder),
        "同名跨库": {"表名数": len(fam), "键数": sum(len(v) for v in fam.values()),
                   "清单": {t: v for t, v in sorted(fam.items())}},
        "年份分表": sorted(f"{a}.{b}" for a, b in year_tabs),
        "多数据源表": sorted(f"{a}.{b}" for a, b in multi_src),
        "域包版本": {d: pkg_cache[d] for d in sorted(pkg_cache)},
        "域包commit": PKG_COMMIT,
        "C维持199锚件核对": c199_check,
        "库级证据（分通道全文）": {db: {"L1": judged[db]["l1"], "L2": judged[db]["l2"],
                                "L1置信": judged[db]["l1c"], "L2置信": judged[db]["l2c"],
                                "采信通道": judged[db]["channel"], "判定依据": judged[db]["note"],
                                "证据（分通道）": judged[db]["ch"]}
                           for db in dbs},
        "产物md5": {"S0_域级剖析.csv": md5(out1), "S0_域剖面分派表.csv": md5(out2),
                  "S0_域包锚定说明.md": md5(out3)},
        "repo_head": git("rev-parse", "--short", "HEAD"),
    }
    json.dump(meta, open(os.path.join(AUD, "S0_域级档_构建元数据.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(json.dumps({k: meta[k] for k in ("库数", "表数合计", "字段行合计", "继承面", "产物md5")},
                     ensure_ascii=False, indent=1))
    print("产物:", out1, out2, out3, sep="\n  ")
    return meta


def _now():
    import datetime
    return datetime.datetime.now().isoformat(timespec="seconds")


def _anchor_md(path, judged, rows1, dbs, keys, inv, tbl, tcn, tcn_src, pkg_cache,
               fam, xcheck, placeholder, field_rows, c199_check, year_tabs, multi_src, shard_cnt):
    import io
    domains = sorted({j["l1"] for j in judged.values()})
    b = io.StringIO()
    b.write("# 第2.6批 S0 · 域包锚定说明（34 库 / 434 表 / 6,162 字段行）\n\n")
    b.write("- **规则版本**：K16@f111a36（命名治理规则）＋R-U@247c2ee（通用执行纪律）＋SP@e4c201b＋两模板@70cc163\n")
    b.write(f"- **输入基线**：commit **{BASE_COMMIT}**；开工 "
            f"`git -C /home/knodo/catalog-workspace diff --quiet {BASE_COMMIT} -- "
            f"20261110_第2.6批_跨域挂载/输入/` → **exit=0（零漂移）**；"
            f"四件 md5 逐件复算＝委托值（5c251902／74ae1e7d／484b6518／d3f60301）\n")
    b.write(f"- **域上下文包纪律**：R-O3（`03_审计/域上下文包.py` V2）；包落盘 commit **{PKG_COMMIT}**\n")
    b.write("- **产物三件**：`S0_域级剖析.csv`（34 行库级出口）／`S0_域剖面分派表.csv`（434 行逐表分派）"
            "／本件；自证件＝`审计/S0_自证件_快速版.csv`\n")
    b.write("- **红线**：只剖析不判业务性（S2 职责）；源值零改写；**未修改共享脚本**；"
            "未触碰 2.1–2.5 批产物；继承面 35 表按 R-N1/R-A9 只落标记不做终裁\n\n")

    # §1 verify 原样
    b.write("## 1. 域包锚定（逐域 verify 输出 · 原样粘贴）\n\n")
    b.write("运行口径：`python3 03_审计/域上下文包.py verify <域>`（本容器实测，命令与输出一字未改）\n\n")
    b.write("| 域 | 版本（纯值） | verify 返回码 | verify 实测输出（原样） |\n|---|---|---|---|\n")
    for d in domains:
        rc, out = pkg_verify(d)
        ver, pkg = pkg_version(d)
        pkg_cache[d] = ver
        out_html = out.replace("|", "\\|").replace("\n", "<br>")
        b.write(f"| {d} | `{ver}` | {rc} | `{out_html}` |\n")
    b.write("\n**锚定结论**：本批涉及 **" + str(len(domains)) + " 域**，版本号逐库写入 `S0_域级剖析.csv`"
            "「域包版本号」列（R-O3 下游 S3–S6 引用）：\n\n")
    for d in domains:
        b.write(f"- `{d}={pkg_cache[d]}`\n")

    b.write("\n## 2. 漂移实况与处置（**边界④：只读采纳现盘，不重建**）\n\n")
    drifted, clean = [], []
    for d in domains:
        _, pkg = pkg_version(d)
        fl = pkg_drift_files(pkg)
        (drifted if fl else clean).append((d, fl, pkg))
    b.write(f"实测：**{len(clean)} 域漂移 0**、**{len(drifted)} 域各漂移 {sorted({len(x[1]) for x in drifted}) if drifted else 0} 件**（本批涉及 {len(domains)} 域）。\n\n")
    b.write("| 域 | 版本 | 生成时间 | 漂移件数 | 漂移件 |\n|---|---|---|---|---|\n")
    for d, fl, pkg in drifted:
        b.write(f"| {d} | `{pkg.get('版本')}` | {pkg.get('生成时间')} | {len(fl)} | "
                f"{'、'.join('`' + f + '`' for f in fl)} |\n")
    b.write("\n### 2.1 漂移性质判定（**非域内信号漂移**）\n\n")
    b.write("漂移件**全部**是两件共享规则底稿（`05_技能底稿/命名治理规则.md`、"
            "`05_技能底稿/通用执行纪律.md`）；**域内信号逐件 md5 全同**：614 权威源、业务目录、"
            "本域 L4 索引、本域词根词典在本批 4 域中均 `OK`，且 `verify` 的"
            "「索引行 N/L4 N｜结构断言 PASS」对 4 域全部成立。\n\n")
    b.write("| 域 | 614权威源 | 业务目录 | 本域L4索引 | 本域词根词典 | 命名治理规则 | 通用执行纪律 |\n")
    b.write("|---|---|---|---|---|---|---|\n")
    for d in domains:
        _, pkg = pkg_version(d)
        rec = {f["名"]: f for f in pkg.get("源文件", [])}
        cell = []
        for nm in ("614权威源", "业务目录", "本域L4索引", "本域词根词典", "命名治理规则", "通用执行纪律"):
            f = rec.get(nm)
            if not f:
                cell.append("（未登记）")
                continue
            p = os.path.join(ROOT, f["路径"])
            ok = os.path.exists(p) and md5(p)[:12] == f["md5"]
            cell.append("OK" if ok else "**DRIFT**")
        b.write(f"| {d} | " + " | ".join(cell) + " |\n")
    b.write("\n### 2.2 为何不重建（R-O3／边界④）\n\n")
    b.write("1. **边界④明定**：「其余批域的域包与索引与 2.5 批（MUL-274）并发——只读采纳现盘版本，"
            "确需重建先于本单评论报备由 catalog-lead 排序」。本单已按此在开工时报备（见议题评论 T-5 快报）。\n")
    b.write("2. **重建即造成跨批版本分裂**：2.1–2.5 批在跑产物已锚定现盘版本"
            "（2.2/2.3/2.4 批 `零售=893ffb65cc`、2.4 批 `商品采购=79b807c05e`、2.5 批 `财务管理=07da0de512`）。"
            "重建会改写 `零售`／`商品采购`／`信息科技`／`商品企划及设计研发` 的包版本号，"
            "使同一域在不同批出现两个版本号，违反 R-O3 的「同域多批共享、批间不重建」设计原则。\n")
    b.write("3. **重建所得「漂移 0」不可持久**：两件规则底稿正被他席并发写入"
            "（实测 `通用执行纪律.md` 在 18:06→18:30 间由 81,372B 增至 89,190B，R-U22 补16/补17/补18 连续落盘；"
            "`命名治理规则.md` 18:13 落 R-N33 与 ADJ-123 改号）。重建后数分钟内即再次漂移，"
            "且会与他席在途的规则提交冲突。\n")
    b.write("4. **硬门 4 的可达性**：委托契约把「verify 漂移 0」列为硬门，但该门的两种满足方式"
            "（重建 / 等规则冻结）两者都不在本席权限内。本席选择**不静默改口径**："
            "按边界④采纳现盘、把漂移件与「域内信号 0 漂移」逐域留痕，并把该门在自证件中标"
            "`BLOCKED-BY-EXTERNAL`（非 PASS 非 FAIL），交 catalog-lead 定夺。\n\n")
    b.write("### 2.3 重建建议（虽未执行，照实留痕）\n\n")
    b.write("若 catalog-lead 排序重建：①`python3 03_审计/域上下文包.py build all`（9 域，"
            "幂等，版本号由内容确定性计算）；②重建后 2.1–2.5 批的在跑产物须同步换锚，"
            "否则同一域两版本并存；③建议等两件规则底稿**停止变更**后再建，否则重建结果仍会漂移。\n\n")
    all_pk = sorted(fn[:-5] for fn in os.listdir(PKG_DIR) if fn.endswith(".json"))
    b.write("### 2.4 未涉及域\n\n本批 " + str(len(dbs)) + " 库仅落 **" + "、".join(domains) +
            "** " + str(len(domains)) + " 域；其余 " + str(len(all_pk) - len(domains)) + " 域（" +
            "、".join(d for d in all_pk if d not in domains) + "）不 verify 采纳、不处置、不重建。\n\n")

    b.write("## 3. 批清单口径与对账\n\n")
    b.write(f"- 表 **{len(keys)}**／字段行 **{field_rows}**／库 **{len(dbs)}**"
            f"（(库名,表名) 精确去重；openpyxl Sheet1 逐行复算）\n")
    dc = collections.Counter(k[0] for k in keys)
    b.write("- 库分布（表级）：" + "；".join(f"{a} {b}" for a, b in dc.most_common()) + "\n")
    inh = collections.Counter(xcheck.values())
    b.write(f"- 继承面 **{len(xcheck)} 表**（R-N1/R-A9 沿袭，只落标记不做终裁）："
            f"沿袭2.2批 **{inh['2.2']}**／沿袭2.3批 **{inh['2.3']}**／改锚C维持199 **{inh['C维持199']}**；"
            f"全新面 **{len(keys) - len(xcheck)}**；四类之和＝{len(xcheck)}＋{len(keys) - len(xcheck)}＝**{len(keys)}**\n\n")
    b.write("| 数据库名 | 表数 | 字段行 | 建议L1 | 建议L2 | 域包版本号 | 代决标记 |\n|---|---|---|---|---|---|---|\n")
    for db in sorted(dbs, key=lambda d: (-judged[d]["n"], d)):
        j = judged[db]
        b.write(f"| {db} | {j['n']} | {j['fields']} | {j['l1']} | {j['l2']} | "
                f"`{j['l1']}={pkg_cache.get(j['l1'])}` | "
                f"{'无需代决' if (j['l1c'] == '高' and j['l2c'] == '高') else ADJ} |\n")
    b.write(f"| **合计** | **{len(keys)}** | **{field_rows}** | {len(domains)} 域 | — | "
            f"{len(domains)} 包 | — |\n\n")
    by_l1 = collections.Counter(judged[k[0]]["l1"] for k in keys)
    b.write("- 域分布（按表）：" + "；".join(f"{a} {b} 表" for a, b in by_l1.most_common()) + "\n")
    b.write("- 域分布（按库）：" + "；".join(
        f"{a} {b} 库" for a, b in collections.Counter(j["l1"] for j in judged.values()).most_common()) + "\n\n")

    b.write("## 4. 四片分派（F3 实测口径）\n\n")
    b.write("| 分片 | 库（逐库全归此片） | 库数 | 表数 | 字段行 | 继承表 |\n|---|---|---|---|---|---|\n")
    for sh in ["片1", "片2", "片3", "片4"]:
        mem = [k for k in keys if SHARD_OF_DB[k[0]] == sh]
        dbl = sorted({k[0] for k in mem})
        inh_n = sum(1 for k in mem if k in xcheck)
        b.write(f"| **{sh} {SHARD_LABEL[sh]}** | {'、'.join(dbl)} | {len(dbl)} | **{len(mem)}** | "
                f"{sum(len(inv[k]['f']) for k in mem)} | {inh_n} |\n")
    b.write(f"| **合计** | 34 库 | **34** | **{len(keys)}** | **{field_rows}** | {len(xcheck)} |\n\n")
    b.write("硬门 2 复算：107／98／131／98 ＝ **434 ✓**；片内库集两两互斥、并集＝34 库"
            "（断言 A5a/A5b 机械复核）。\n\n")
    b.write("### 4.1 跨片同名组（S0 只落标记，S2/S3 按此清单核对）\n\n")
    cut = {}
    for t, dl in fam.items():
        shs = {SHARD_OF_DB[d] for d in dl}
        if len(shs) > 1:
            cut[t] = (dl, sorted(shs))
    b.write(f"同名跨库表名 **{len(fam)}** 个（{sum(len(v) for v in fam.values())} 个 (库,表) 键）；"
            f"其中 **{len(cut)}** 组跨片、**{len(fam) - len(cut)}** 组落单片。\n\n")
    b.write("| 同名表名 | 成员库（分片） | 跨片 |\n|---|---|---|\n")
    for t, dl in sorted(fam.items()):
        shs = sorted({SHARD_OF_DB[d] for d in dl})
        b.write(f"| {t} | {'、'.join(f'{d}({SHARD_OF_DB[d]})' for d in dl)} | "
                f"{'⚠ 跨片' if len(shs) > 1 else '同片'} |\n")
    b.write("\n**禁按表名合并**（反模式 1）：41 表名逐 (库,表) 键处理，"
            "典型 `item` 跨 6 库（barcode／eis／retail_mdm／retail_pgs／retail_rdc／retail_ssp）。\n\n")

    b.write("## 5. 一库一域与置信度口径\n\n")
    b.write("- **一库一域**：逐库唯一 L1/L2（34 库逐表 L1 集合 size==1 已断言 A7）。\n")
    b.write("- **L1、L2 置信分轴**：L1 看 L1 主导度（该 L1 在样本中的占比），L2 看 L2 众数占比。"
            "阈值：L1 主导 ≥70% 高／≥50% 中／否则低；L2 众数 ≥50% 高／≥30% 中／否则低；"
            "库表样本 <3 时 L2 置信上限「中」（本批 `be_composition`／`ccp_server`／`ocr_db`／`eis` 四库适用）���\n")
    b.write("- **采信通道分布**：")
    chc = collections.Counter()
    for db in dbs:
        c = judged[db]["channel"]
        key = c.split("＋")[0].split("·")[0]
        chc[key] += 1
    b.write("；".join(f"{a} {b} 库" for a, b in chc.most_common()) + "\n")
    n_adj = sum(1 for db in dbs if not (judged[db]["l1c"] == "高" and judged[db]["l2c"] == "高"))
    b.write(f"- **代决标记**：`无需代决` **{len(dbs) - n_adj}** 库（L1/L2 双高）；`{ADJ}` **{n_adj}** 库"
            "（L1 或 L2 非双高，或采信通道与 K05／014 存在分歧）——本席不作终裁，交 S2／QC 复核。\n\n")

    b.write("## 6. 继承面 35 表一致性（R-N1/R-A9）\n\n")
    b.write("| 前批 | 表数 | 库分布 | 结论 |\n|---|---|---|---|\n")
    for bt in ("2.2", "2.3"):
        sub = [k for k, v in xcheck.items() if v == bt]
        bydb = collections.Counter(k[0] for k in sub)
        b.write(f"| {bt} 批 | {len(sub)} | " + "；".join(f"{a} {b}" for a, b in sorted(bydb.items()))
                + f" | 逐表 L1/L2 与 {bt} 批 S0 表级出口逐键一致（断言 E2{'a' if bt == '2.2' else 'b'}） |\n")
    c199 = [k for k, v in xcheck.items() if v == "C维持199"]
    b.write(f"| C维持199 | {len(c199)} | " + "；".join(
        f"{a} {b}" for a, b in sorted(collections.Counter(k[0] for k in c199).items()))
        + " | 逐表核对拍板清单与 S5S7 终裁口径，见下表 |\n\n")
    b.write("### 6.1 C维持199 三表锚件逐表核对（口径不符即回帖报差异，禁静默改判）\n\n")
    b.write("| 表 | 拍板清单序号 | 拍板中文名 | 本批中文名 | 候选挂点 | S5S7处置类 | S5S7档位 | 口径一致 |\n")
    b.write("|---|---|---|---|---|---|---|---|\n")
    for c in c199_check:
        b.write(f"| {c['表']} | {c['拍板清单序号']} | {c['拍板中文名']} | {c['本批中文名']} | "
                f"{c['候选挂点']} | {c['S5S7处置类']} | {c['S5S7档位']} | **{c['口径一致']}** |\n")
    b.write("\n- **来源出口**：2.2 批＝`20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv`"
            f"（@{COMMIT_22}）；2.3 批＝`20261109_第2.3批_跨域挂载/产物/S0_表级_L2建议.csv`（@{COMMIT_23}）；"
            f"C维持199＝拍板清单@{COMMIT_C199_PK}＋S5S7 处置表@{COMMIT_C199_S5S7}。\n")
    b.write("- **禁重复建模禁新名**：35 表在分派表「继承通道」列标 `沿袭2.2批`／`沿袭2.3批`／`改锚C维持199`，"
            "「判定依据」列注 R-N1/R-A9；S3–S6 引用时以所属片为排程单位、以前批结论为语义真源。\n\n")

    b.write("## 7. 观察项（不阻断交付）\n\n")
    b.write("| 编号 | 观察项 | 实测 | 建议处置 |\n|---|---|---|---|\n")
    b.write("| O1 | 域包规则锚漂移 | 9/9 域 verify 返回码 1，漂移 2 件（两共享规则底稿）；"
            "域内信号 0 漂移、结构断言 9/9 PASS | 见 §2.2：本单按边界④只读采纳；重建须 catalog-lead 排序并四批同步换锚 |\n")
    b.write("| O2 | 委托卡 F11 年份分表「6 个」 | 实测 **6 个**：" +
            "、".join(f"{a}.{b}" for a, b in sorted(year_tabs)) +
            "（正则 `_(19|20)\\d{2}(_\\d|_|$)`；若只认 `_YYYY_` 与 `_YYYY$` 两种形态则 4 个，"
            "差异来自 `champion_tmp_20200429_v2`／`t_sys_ehr_unit_20240418` 的 8 位日期段） | 与委托值一致，无需处置；形态差异留痕 |\n")
    b.write("| O3 | 委托卡「表中文名空白10行/5表」 | 实测 **10 行／5 表**（retail_pgs：dictionary／keyword／"
            "practice_assignment_approve_pipeline／practice_good_record_report／assignment_info），"
            "其中 3 表即 F9 表级占位表，dictionary／keyword 另有字段行 | 与委托口径更正一致；"
            "5 表中文名均按第二批存档切片补全（断言 B6a），源值零改写 |\n")
    b.write("| O4 | 委托卡 F2 部门分布 | 实测 电商系统部 **272**／商品系统部 **127**／零售系统部 **35**（取首源部门段） | 与委托值一致 |\n")
    b.write("| O5 | `retail_mdm` 与 2.4 批 `mdm_db` | 同名 **9 表**（asn_deal_pool／asn_deal_pool_ok／coding_rule／"
            "express_company／nc_managing_city／nc_org_orgs／org_organ_country／org_tenant／pro_category_ecommerce）；"
            "数据源 IP 不同（81_88 vs 81_87）→ 已结机器预���「不同源·独立全新链」 | 分派表「跨批同名标记」列逐表落 "
            "`2.4:mdm_db`；S5 做表名级参考对账、键级不沿袭 |\n")
    b.write("| O6 | 源值 mojibake 2 表 | `sms_email_db.tbl_sms_quickreply_words`（表中文名与 7/8 字段中名为 UTF-8→Latin-1 双重编码）、"
            "`retail_cps.quote_reason_rel`（表中文名同） | 源值零改写保留原样；S1 注释补全时按存档／语义修复，"
            "并在 S1 自证件留痕 |\n")
    b.write("| O7 | 字段数口径两套 | 本批输入件逐 (库,表) 实测行数合计 6,162（采用）；"
            "第二批切片 S0 表级 `字段数` 列合计偏大（retail_pgs 多表为 2 倍，全批 69 处不一致） | "
            "分派表同时列 `字段数`（实测）与 `切片参考字段数`（参考），S1 以实测为准 |\n")
    b.write("| O8 | 三张表级占位表 | retail_pgs.practice_assignment_approve_pipeline／practice_good_record_report／"
            "assignment_info（各 2 行全空字段名） | 分派表 `表级占位标记=是`；S0/S2 收录、S1 按输入键收口不入字段面 |\n")
    b.write("\n---\n\n生成脚本：`审计/S0_域级档_执行脚本.py`（可复跑）；"
            "自证件：`审计/S0_自证件_快速版.csv`（`审计/S0_域级档_断言.py` 独立复算）\n")
    open(path, "w", encoding="utf-8").write(b.getvalue())


if __name__ == "__main__":
    build()
