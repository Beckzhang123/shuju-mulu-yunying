# -*- coding: utf-8 -*-
"""
[S环节3-4][2.4批] S2 表画像 片C（mdm_db 49＋shop_ms_se 15＋零散 6＝70表）执行脚本
契约：MUL-240（派发=catalog-lead）｜修复：MUL-254 D1-D7 销项（14d761e→d18ae0a→6dd472e）｜补件：MUL-265 G1-G3（6dd472e→本次交付 commit，正本判定值零改动）
规则版本 K16@1ccb3d7（R-A45/R-A21/R-A39/R-A42/R-N14/R-N5）＋R-A48/R-A49/R-A50/R-A51@ead84b4＋R-A49 判据④@1ccb3d7（前缀扫描面＝全部存档对照列）｜SP@e4c201b
技能正本：05_技能底稿/skills/table-profile/SKILL.md@e4fe805（含「2026-11-10 规则更新」节，R-A41 唯一入口）
输入基线：commit 5457afd（输入 xlsx md5 23469308／S2预判 md5 558a913d／S1存档 md5 825c92b6）
修复基线：commit d18ae0a（修复前 4 件内容正本；D1：交付独立 commit 重入库，禁两版并存）
产物：产物/S2_表画像_片C_mdm零散.csv（70 行×17 列：skill 十列在前＋处置类(R-A21)/非业务判定(R-A19)/判据层/排除理由(存档口径)/字段数/终裁/仲裁依据）
列义（MUL-140）：第11-14列＝第二批存档口径对照列（不作终裁断言，与终裁列并列展示；反值格带「存档口径：」前缀，扫描面=全部存档对照列，R-A49 判据④）；第16列「终裁处置」＝本批 K16 终裁列；
第8列「是否非业务表」＝R-A41 派生列（EXCLUDE→是，T1/T2/NORMAL→否）。
沿袭 6 表：R-N1/R-A9 沿袭核定（2.2批 shop_ms_se 4＋2.3批 mdm_db 2），只核定不重判，标「源自2.2批/2.3批」。
表中文名补全（四级优先级）：①输入件自带（64 表）→②存档匹配（6 表 cn 空：retail_pgs 2 表取第二批 S1 存档切片，
U_PT_IIDS/U_PT_PFR 4 表取第二批 S2 存档切片；③④零使用，零新造名）。
运行：python3 审计/S2_片C_执行脚本.py（exit 0＝全部断言绿）
"""
import csv
import hashlib
import json
import os
import re
import sys
from collections import OrderedDict, defaultdict

import openpyxl

REPO = "/home/knodo/catalog-workspace"
BATCH = f"{REPO}/20261110_第2.4批_跨域挂载"
IN_XLSX = f"{BATCH}/输入/需要挂载的表20261109_第2.4批.xlsx"
IN_PRED = f"{BATCH}/输入/参考_第二批切片_S2预判.csv"
IN_S1ARC = f"{BATCH}/输入/参考_第二批切片_S1存档.csv"
IN_SCOPE = f"{BATCH}/审计/批次范围_表级明细.json"
IN_XCHECK = f"{BATCH}/审计/跨批交叉预检.json"
OUT_CSV = f"{BATCH}/产物/S2_表画像_片C_mdm零散.csv"
OUT_AUDIT = f"{BATCH}/审计/S2_片C_自证件_快速版.csv"

MY_DBS = {"mdm_db", "shop_ms_se", "U_PT_IIDS", "U_PT_PFR", "retail_pgs"}
COLS = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
        "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称",
        "处置类(R-A21)", "非业务判定(R-A19)", "判据层", "排除理由(存档口径)", "字段数", "终裁处置", "仲裁依据"]
# D6（ADJ-77/R-A49）：存档对照列「排除理由」列名标口径→「排除理由(存档口径)」；与本批终裁方向相反的单元格加「存档口径：」前缀（禁置空，剥前缀后逐字=存档原值，断言 A22）
# G2（ADJ-91/R-A49 判据④@1ccb3d7：前缀扫描面＝全部存档对照列，禁硬编码单列）：「非业务判定」列名标口径→「非业务判定(R-A19)」（与片B/存档源列名对齐），28 行反值格同规则加前缀
ARCHIVE_PREFIX = "存档口径："
OUT_MAP = f"{BATCH}/审计/S2_片C_存档对照列差异映射.csv"
OUT_PA = f"{BATCH}/产物/S2_表画像_片A_cms.csv"
OUT_PB = f"{BATCH}/产物/S2_表画像_片B_pms.csv"
DISP4 = {"NORMAL", "T1", "T2", "EXCLUDE"}

# ── 1. 所属系统解析（§6.2 数据源名称权威＋跨批归一 §6.3；V17 同库同源单值）──────────────
SYSTEM_MAP = {
    "mdm_db": "主数据管理系统（mdm_db库）",          # 2.3批片3 mdm_db 在册名沿袭（禁新名）
    "shop_ms_se": "零售FAS公共库（shop_ms_se库）",    # 2.2批在册名沿袭
    "U_PT_IIDS": "DPP智能补货系统",                  # 基线 v2 终版 U_PT_IIDS→DPP系统（商品系统部）＋§6.3 归一 DPP系统→DPP智能补货系统
    "U_PT_PFR": "DPP智能补货系统",
    "retail_pgs": "零售商品练货系统（retail_pgs库）",  # 2.2批在册名沿袭
}

# ── 2. 沿袭 6 表前批终态（R-N1/R-A9：只核定不重判；值=前批产物逐字）──────────────────
# 2.2批 shop_ms_se 4 表（源=20261109_第2.2批_跨域挂载/产物/S2_表画像.csv）＋终裁取本批存档切片终裁（与2.2批是否非业务核定一致）
INHERITED_22 = {
    "base_dict_list": dict(cn="基础字典关联表", module="基础数据管理", bi="基础字典关联", nonbiz="否",
        role="记录字典编码、字典属性名称与属性值（键值型字典关联，零度量）",
        scene="系统管理员在配置公共基础字典场景下维护字典属性与取值，用于统一各业务模块的字典口径",
        disp="T2", basis="沿袭核定【源自2.2批】：2.2批终裁 T2 不变（R-N14 字典类：dict_code+field_name+field_value 三件套零度量，挂靠不建 L4），本批字段面核定一致（8字段零度量），禁新名禁重复建模；派生列按 R-A41 重算：2.2批写作「是否非业务表=是」为 R-A41 前的二分口径残留，R-A41 规定 T2→否，故本批派生列更正为「否／基础字典关联」，BI 业务项由「无（技术实现表）」更正为「基础字典关联」（互斥硬规则：是⇔无（技术实现表），T2 不得配「无」）；R-A48（ADJ-76）裁定：派生列不适用沿袭冻结，本格系按 R-A41 现行映射重算非重判（前批值「是」→本批值「否」留痕），终裁 T2 与命名仍沿袭不变"),
    "im_project": dict(cn="IM项目表", module="开店项目管理", bi="新开店与调改店项目",
        role="记录新开店/调改/关店项目的编码与内容、店铺与商场信息、品牌部、合作方式、开业与道具到货日期及预算标识",
        scene="商品企划专员在推进新开店项目场景下跟踪项目阶段、预计开业日期与道具到货节点，用于保障新店按期开业",
        disp="NORMAL", basis="沿袭核定【源自2.2批】：与2.2批终态一致（业务表）；本批字段面核定一致（43字段：项目编码/店铺/商场/日期族），禁新名禁重复建模"),
    "org_organ": dict(cn="org_组织关系表", module="组织主数据", bi="销售组织架构",
        role="记录销售组织的编码、原始编码、名称、上级组织、组织级别、组织路径与有效性",
        scene="商品数据管理员在维护销售组织架构场景下调整组织层级与归属，用于支撑按组织维度汇总销售数据",
        disp="NORMAL", basis="沿袭核定【源自2.2批】：与2.2批终态一致（业务表）；本批字段面核定一致（16字段组织树），禁新名禁重复建模"),
    "org_organ_region": dict(cn="org_地区信息表", module="地区主数据", bi="行政地区主数据",
        role="记录地区编码、地区代号、地区名称与状态（地区维度表）",
        scene="商品数据管理员在维护地区维度场景下增改地区编码与状态，用于保证销售与费用数据的地区归属一致",
        disp="NORMAL", basis="沿袭核定【源自2.2批】：与2.2批终态一致（业务表）；本批字段面核定一致（9字段地区维度），禁新名禁重复建模"),
}
# 2.3批 mdm_db 2 表（源=20261109_第2.3批_跨域挂载/产物/S2_表画像_片3.csv 终态；字段 diff 已核定留痕）
INHERITED_23 = {
    "ecommerce_brand_detail_mdm_relation": dict(
        cn="电商-主数据品牌关系表", module="主数据映射", bi="电商-主数据品牌关系",
        role="存储电商品牌编号与主数据品牌编号的对照关系，含状态与是否已转换标志。",
        scene="商品数据管理员在品牌主数据对齐场景下维护电商品牌与主数据品牌编号的对应关系及转换状态，用于跨系统品牌口径统一。",
        disp="T2",
        basis="沿袭核定【源自2.3批】：采纳2.3批片3终裁 T2（推翻存档 NORMAL：两侧品牌编码+状态，零度量关联表→R-A21 规则数据 T2）；本批字段 diff=1（2.3批11字段含 conversion_flag，本批10字段无，数据源由 dct_客户运营部_10_242_0_106_3306 变登记为 商品系统部_10_250_81_87_3306），关系形态不变，终裁不变；禁新名禁重复建模"),
    "express_company": dict(
        cn="快递公司表", module="公共基础数据", bi="快递公司（公共基础数据）",
        role="存储快递公司编码、名称、状态与是否已转换标志。",
        scene="商品数据管理员在公共基础数据维护场景下登记快递公司编码与名称，用于电商订单物流信息的主数据取值统一。",
        disp="NORMAL",
        basis="沿袭核定【源自2.3批】：与2.3批片3终裁一致 NORMAL（业务维度字典：快递公司，614 在册先例）；本批字段 diff=2（2.3批含 conversion_flag 无 tenant_no，本批相反，源登记变更），维度字典形态不变，终裁不变；禁新名禁重复建模"),
}

# ── 3. 全新面 64 表 K16 终裁（R-A45 字段面三分；键=(db,表)）────────────────────────
# disp ∈ NORMAL/T2/EXCLUDE；flip=True 表示与存档口径列不一致（差异在仲裁依据写明）
N = "NORMAL"
J = {
 # ── mdm_db 新面 47 ──
 ("mdm_db","asn_deal_pool"): dict(module="单据同步调度", bi=None, disp="EXCLUDE", flip=True,
   role="记录跨系统单据同步队列任务的编号、类型、下发方式、尝试次数与失败原因（异步处理池，纯系统编排态）",
   scene="系统开发人员在排查单据同步失败场景下按单据号查看队列任务的下发状态与失败原因，用于定位跨系统单据同步链路故障",
   basis="R-N11 技术中间态强制排除：异步单据处理池＝系统间单据同步排队池（target_system/failure_count/failure_reason），纯系统执行态无业务人员可识别实例；2.3批同形态「异步单据处理信息」已裁定不立实体；存档NORMAL为K16前旧判，按字段面改判EXCLUDE"),
 ("mdm_db","asn_deal_pool_ok"): dict(module="单据同步调度", bi=None, disp="EXCLUDE", flip=True,
   role="记录跨系统单据同步队列已完成任务的编号、下发方式与失败原因（处理完成态分区，纯系统编排态）",
   scene="系统开发人员在核对单据同步结果场景下按单据号查看已完成队列任务的处理记录，用于核对同步链路的完成情况",
   basis="R-N11 排队池完成态分区：字段集与 asn_deal_pool 19对19 逐字全等（diff=0），同族技术编排态；存档NORMAL为K16前旧判，按字段面改判EXCLUDE"),
 ("mdm_db","asn_deal_pool_ok_his"): dict(module="单据同步调度", bi=None, disp="EXCLUDE", flip=True,
   role="记录跨系统单据同步队列已完成任务的历史留档（时点副本，纯系统编排态）",
   scene="系统开发人员在追溯同步历史场景下按单据号查询队列历史任务的执行记录，用于回溯历史同步链路问题",
   basis="R-A42 核验后随族排除：_his 时点副本与 asn_deal_pool 字段集逐字全等（diff=0），但主表即技术排队池、无业务L4可挂靠，随 R-N11 排队池族 EXCLUDE；存档NORMAL为K16前旧判，按字段面改判"),
 ("mdm_db","asn_deal_pool_pro_attribute"): dict(module="单据同步调度", bi=None, disp="EXCLUDE", flip=True,
   role="记录异步单据任务增量下发产品属性的扩展登记（队列附属，纯系统编排态）",
   scene="系统开发人员在排查属性下发任务场景下按队列任务ID查看其下发属性明细，用于定位属性同步任务内容",
   basis="R-N11 排队池附属扩展表（asn_deal_pool_id 外键+attribute_no 下发属性登记，零度量零业务主体），随主池 EXCLUDE；存档NORMAL为K16前旧判，按字段面改判"),
 ("mdm_db","asn_deal_pool_pro_attribute_su"): dict(module="单据同步调度", bi=None, disp="EXCLUDE", flip=True,
   role="记录异步单据任务扩展的完成态登记（队列附属完成分区，纯系统编排态）",
   scene="系统开发人员在核对属性下发结果场景下按队列任务ID查看扩展任务完成记录，用于确认属性同步完成情况",
   basis="R-N11 排队池附属完成态（与 asn_deal_pool_pro_attribute 字段集9对9同构），随主池 EXCLUDE；存档NORMAL为K16前旧判，按字段面改判"),
 ("mdm_db","bill_mq_data_send"): dict(module="单据同步调度", bi="MQ数据下发", disp=N, flip=False,
   role="记录MQ数据下发单的单号、模块类型、单据状态与审核信息（标准单据主表）",
   scene="系统管理员在维护主数据下发任务场景下按单号登记并审核MQ下发单，用于管控主数据向下游系统的下发动作",
   basis="R-A21 NORMAL：标准单据主表（bill_no+状态流转+auditor/audit_time，ADJ-04 不得标技术）；R-A43 触发面（mq）下 step③ 业务单号键 bill_no 命中→业务流转证据→NORMAL；与存档终裁一致"),
 ("mdm_db","bill_pro_map_attr_update"): dict(module="产品属性管理", bi="产品MAP属性维护单", disp=N, flip=False,
   role="记录产品MAP属性维护单的单号、状态与审核信息",
   scene="商品数据管理员在调整产品MAP属性场景下提交维护单并跟踪审核状态，用于产品属性映射变更的审核留痕",
   basis="标准单据主表（bill_no+状态流转+审核）→NORMAL；与存档终裁一致"),
 ("mdm_db","bill_yougou_brand_adjust"): dict(module="品牌管理", bi="优购品牌调整", disp=N, flip=False,
   role="记录优购品牌调整单的单号、状态与审核信息",
   scene="品牌管理员在优购品牌信息调整场景下提交调整单并跟踪审核进度，用于电商品牌信息变更的流程管控",
   basis="单据主表（bill_no+状态+审核）→NORMAL；与存档终裁一致"),
 ("mdm_db","bill_organ_adjust"): dict(module="组织架构管理", bi="管理架构调整", disp=N, flip=False,
   role="记录管理架构调整单的单号、单据类型（大区/分区/结算公司/货管单位）、本部归属与审核信息",
   scene="商品数据管理员在管理架构调整场景下按大区、分区、公司或货管单位类型提交调整单，用于组织架构变更的审核执行",
   basis="单据主表（bill_type 四类架构调整+状态+审核）→NORMAL；与存档终裁一致"),
 ("mdm_db","bill_operate_organ_adjust"): dict(module="组织架构管理", bi="运营架构调整单", disp=N, flip=False,
   role="记录运营架构调整单的单号、调整模块类型（货管单位）、本部归属与审核信息",
   scene="商品数据管理员在运营架构调整场景下提交货管单位调整单并跟踪审核状态，用于运营架构变更的流程管控",
   basis="单据主表（bill_no+ModelTypeEnums 21-货管单位+审核）→NORMAL；与存档终裁一致"),
 ("mdm_db","bill_picture"): dict(module="商品图片管理", bi="产品图片导入单", disp=N, flip=False,
   role="记录产品图片导入单的单号、导入方式（按品牌部/按品牌）与审核信息",
   scene="商品管理员在批量导入产品图片场景下按品牌部或品牌提交导入单，用于图片批量导入的审核管控",
   basis="单据主表（bill_no+bill_type 两种导入方式+审核）→NORMAL；与存档终裁一致"),
 ("mdm_db","cdc_sys_code_base"): dict(module="系统字典", bi="系统字典（CDC同步通道）", disp="T2", flip=False,
   role="记录CDC通道系统字典的编码、名称、类型与排序（技术字典）",
   scene="系统管理员在维护CDC通道系统字典场景下增改编码项与启停状态，用于支撑cdc同步模块的编码取值",
   basis="R-A40/R-A21 T2：code_no+code_name+entry_order(排序)+status 技术字典（零度量零业务主体），有宿主挂靠→T2；与存档终裁一致"),
 ("mdm_db","oth_sys_code_base"): dict(module="系统字典", bi="系统字典（oth业务线）", disp="T2", flip=False,
   role="记录oth通道系统字典的编码、名称、类型与排序（技术字典）",
   scene="系统管理员在维护oth通道系统字典场景下增改编码项与启停状态，用于支撑oth模块的编码取值",
   basis="R-A40 技术字典→T2；与存档终裁一致"),
 ("mdm_db","mdm_sys_code_base"): dict(module="系统字典", bi="系统字典（主数据）", disp="T2", flip=False,
   role="记录主数据系统字典主表的编码、名称与状态",
   scene="系统管理员在维护主数据系统字典场景下增改编码项，用于各主数据模块的码值统一",
   basis="R-A40 技术字典→T2；与存档终裁一致"),
 ("mdm_db","oth_http_url"): dict(module="系统集成配置", bi="接口地址", disp="T2", flip=True,
   role="登记外部接口URL的编号、名称与启停状态（接口地址登记）",
   scene="系统管理员在登记外部接口地址场景下维护URL名称与启停状态，用于系统集成调用的地址统一管理",
   basis="R-A40 技术字典改判：url_no+url_name+status 零度量零业务主体的接口地址登记，属系统集成配置→T2；存档NORMAL为K16前旧判，按字段面改判；D4 修复（SKILL §3.2）：登记/维护类动作主语由「系统开发人员」改「系统管理员」"),
 ("mdm_db","oth_http_brand_relation"): dict(module="接口权限配置", bi="http品牌权限", disp="T2", flip=False,
   role="记录外部接口品牌授权的token、品牌编码与状态",
   scene="系统管理员在配置外部接口品牌授权场景下按token维护品牌授权关系与状态，用于管控接口可访问的品牌范围",
   basis="R-A21 T2：中文名含「权限」＋token/brand 授权配置形态（零度量）；与存档终裁一致"),
 ("mdm_db","oth_http_brand_category_relation"): dict(module="接口权限配置", bi="http品牌权限大类关系", disp="T2", flip=False,
   role="记录外部接口品牌大类授权的token、品牌与类别编码关系",
   scene="系统管理员在配置外部接口品牌大类授权场景下维护品牌与类别的授权关系，用于细化接口品牌权限的大类粒度",
   basis="T2 权限关系配置（token+品牌+类别，零度量）；与存档终裁一致"),
 ("mdm_db","pro_ba_relation"): dict(module="产品属性管理", bi="商品属性配置", disp="T2", flip=False,
   role="记录BA商品属性配置的关系类型、键值参数（键值型配置）",
   scene="商品管理员在配置BA商品属性场景下维护关系类型与键值参数，用于BA应用按配置读取属性规则",
   basis="T2 配置（related_type/key/value 键值配置，零度量）；与存档终裁一致"),
 ("mdm_db","oth_pro_plant_rule"): dict(module="供应商协同", bi="品牌供应商关系", disp="T2", flip=False,
   role="记录品牌与供应商在类别维度的供货关系（含双方编码与名称、状态）",
   scene="商品管理员在维护品牌供应商供货范围场景下登记品牌、供应商与类别的对应关系，用于采购协同按品牌类别路由",
   basis="R-N14 关系型配置：品牌↔供应商↔类别映射零度量（双方编码+名称+状态），BI「关系」形态→T2 挂靠（R-A7 关系型不受属性数门槛约束）；与存档终裁一致"),
 ("mdm_db","oth_mq_track_model_set"): dict(module="消息通道配置", bi="消息下发跟踪模块配置", disp="T2", flip=False,
   role="记录消息下发跟踪的系统、模块与MQ/Kafka开关配置",
   scene="系统管理员在配置消息跟踪范围场景下按系统与模块启停MQ和Kafka跟踪开关，用于控制主数据下发的跟踪粒度",
   basis="T2 配置（sys_no/model_type/开关标志，规则配置）；与存档终裁一致"),
 ("mdm_db","oth_mq_receive_sys_set"): dict(module="消息通道配置", bi="接收系统设置", disp="T2", flip=False,
   role="记录消息接收系统的队列、业务线、机器人与负责人配置",
   scene="系统管理员在登记消息接收系统场景下维护系统队列、业务线与负责人，用于消息下发的路由与告警联系人管理",
   basis="T2 设置（接收系统/队列/机器人token/负责人）；与存档终裁一致"),
 ("mdm_db","oth_dingtalk_robot"): dict(module="消息通道配置", bi="钉钉机器人配置", disp="T2", flip=False,
   role="记录钉钉告警机器人的群名称、密钥、加签与启停状态",
   scene="系统管理员在维护告警机器人场景下登记钉钉群名称与密钥并启停，用于系统告警消息的推送通道管理",
   basis="T2 配置（机器人密钥/加签/状态）；与存档终裁一致"),
 ("mdm_db","oth_sequence"): dict(module="编码规则管理", bi=None, disp="EXCLUDE", flip=False,
   role="记录编码序列的名称与当前最大值（发号器，纯技术表）",
   scene="系统开发人员在排查编码取号场景下查看各序列的名称与当前最大值，用于定位发号异常",
   basis="EXCLUDE 核定一致：序列/发号器纯技术表（lbel+number 共5字段零业务语义），R-A21 无业务归属技术表→排除；与存档终裁一致"),
 ("mdm_db","coding_rule"): dict(module="编码规则管理", bi="流水号", disp="T2", flip=False,
   role="记录各请求流水号的前缀、当前序号、长度与重置规则（编码生成规则）",
   scene="系统管理员在配置单据流水号场景下维护前缀、序号长度与重置规则，用于各单据类型的编码生成规则管理",
   basis="R-A21 T2 规则数据（流水号生成规则定义：prefix/reset_mode/allow_break_no）；与存档终裁一致；D4 修复（SKILL §3.2）：配置类动作主语由「系统开发人员」改「系统管理员」（系统管理员＝运维/配置，开发人员＝开发/联调/排障）"),
 ("mdm_db","pro_scheme"): dict(module="商品编码管理", bi="产品货号生成方案", disp="T2", flip=True,
   role="记录按品牌与产品属性定义的货号生成规则（信息来源、截取位置与截取长度）",
   scene="商品数据管理员在配置货号生成规则场景下按品牌维护属性取值的截取位置与长度，用于产品货号的自动生成",
   basis="R-A21 T2 改判：字段面为编码生成规则参数（message_source/start_cut_place/cut_length 按品牌×属性定义），规则数据不可实例化→T2；存档NORMAL为K16前旧判，按字段面改判"),
 ("mdm_db","pro_barcode_sequence"): dict(module="商品编码管理", bi="条码序号", disp=N, flip=False,
   role="记录按货号、年份、季节与款号分配的条码序号及序号类型（EPC条码序号台账）",
   scene="商品数据管理员在核查条码序号占用场景下按货号查看年份季节款号的序号分配与类型，用于条码生成的序号追溯",
   basis="R-A45 字段面三分：业务主体键（product_no/style_number/season）＋业务序号分配记录→NORMAL 业务数据（与 oth_sequence 纯发号器形态区分：有序号类型业务语义）；存档口径列 EXCLUDE 系旧判，按字段面改判采纳存档终裁 NORMAL"),
 ("mdm_db","pro_attribute_main"): dict(module="产品属性管理", bi="产品固有属性", disp=N, flip=False,
   role="记录产品固有属性的名称、对应实体字段、必填性与本部归属",
   scene="商品管理员在定义产品固有属性场景下维护属性名称与对应实体字段及必填性，用于产品属性的统一登记",
   basis="R-A40 业务维度字典（产品属性维度定义，可实例化：每属性一条且有状态生命周期）→NORMAL；与存档终裁一致"),
 ("mdm_db","pro_attribute_pool"): dict(module="产品属性管理", bi="产品属性池", disp=N, flip=False,
   role="记录产品属性池的编码、多语言名称、输入类型与FAB分类",
   scene="商品管理员在维护产品属性池场景下登记属性名称、输入类型与FAB分类，用于商品属性的统一取值管理",
   basis="R-A40 业务维度字典（产品属性维度）→NORMAL；与存档终裁一致"),
 ("mdm_db","ecommerce_pro_attribute"): dict(module="产品属性管理", bi="电商商品属性", disp=N, flip=False,
   role="记录电商商品属性的编码、名称、输入类型与归属商家",
   scene="商品管理员在维护电商商品属性场景下登记属性编码、输入类型与归属商家，用于电商商品属性的发布管控",
   basis="R-A40 业务维度字典→NORMAL；与存档终裁一致"),
 ("mdm_db","ecommerce_brand_detail"): dict(module="品牌管理", bi="电商品牌", disp=N, flip=False,
   role="记录电商品牌的编号、中英文名称与状态（品牌主数据）",
   scene="品牌管理员在维护电商品牌档案场景下登记品牌编号、中英文名称与启停状态，用于电商侧品牌主数据的统一",
   basis="主数据→NORMAL；与存档终裁一致"),
 ("mdm_db","pro_category_ecommerce"): dict(module="品类管理", bi="电商产品类别", disp=N, flip=False,
   role="记录电商产品类别的编码、层级、父类与编码路径（类目树）",
   scene="商品管理员在维护电商类目树场景下增改类别层级与编码路径，用于电商商品类目的统一挂载",
   basis="R-A40 业务维度字典（类目树：parent/path/level）→NORMAL；与存档终裁一致"),
 ("mdm_db","pro_industry_category"): dict(module="品类管理", bi="行业类目", disp=N, flip=False,
   role="记录行业类目的多语言名称、层级、路径与最小节点标识",
   scene="商品管理员在维护行业类目场景下登记多语言类目名称与最小节点标识，用于行业类目与自有类目的映射对齐",
   basis="R-A40 业务维度字典→NORMAL；与存档终裁一致"),
 ("mdm_db","pro_brand_internat_size_extend"): dict(module="尺码管理", bi="国际尺码对照扩展", disp=N, flip=False,
   role="记录国际尺码对照的扩展字典（年龄段/童装性别/小类）与取值",
   scene="商品管理员在扩展国际尺码对照场景下按年龄段、童装性别与小类维护字典类型与取值，用于跨国销售的尺码转换",
   basis="R-A40 业务维度字典（尺码/年龄/性别维度扩展，百丽收录先例）→NORMAL；与存档终裁一致"),
 ("mdm_db","pro_picture_import"): dict(module="商品图片管理", bi="产品图片导入", disp=N, flip=False,
   role="记录产品图片导入的商品、图片路径与匹配结果（导入作业记录）",
   scene="商品管理员在批量导入产品图片场景下核对每商品的匹配结果与反馈，用于图片导入异常的跟进处理",
   basis="业务作业记录（product_no 主体键+match_result 导入结果，可实例化）→NORMAL；与存档终裁一致"),
 ("mdm_db","tbl_commodity_pics_drop"): dict(module="商品图片管理", bi="商品图片", disp=N, flip=False,
   role="记录商品展示图片的名称、序号、类型、路径与使用范围",
   scene="商品管理员在管理商品展示图片场景下维护图片序号、类型与使用范围，用于电商商品图片的规范展示",
   basis="业务内容资产（commodity_no 主体键+图片类型/用途枚举，承载商品内容语义）→NORMAL；与存档终裁一致"),
 ("mdm_db","tbl_commodity_query_extend"): dict(module="商品查询服务", bi="商品查询扩展", disp=N, flip=False,
   role="以宽表记录商品的SKU、品牌、分类、尺码、季节与商家等查询扩展属性",
   scene="商品管理员在核对商品检索信息场景下按SKU查看品牌、分类、尺码与当季标识的扩展属性，用于商品查询的宽表支持",
   basis="商品主数据查询宽表（sku_no 主体键+商品维度属性，字段与结果面承载完整业务语义，§4.3#6）→NORMAL；与存档终裁一致"),
 ("mdm_db","org_organ_affiliation"): dict(module="组织架构管理", bi="系统本部（鞋体拆分支持范围）", disp="T2", flip=False,
   role="记录各系统支持本部的编码、名称与状态（鞋体拆分系统支持本部配置）",
   scene="系统管理员在维护系统支持本部场景下登记本部编码与名称并启停，用于鞋体拆分后各系统支持本部范围的配置",
   basis="T2 配置（本部配置，中文名含「配置表」）；与存档终裁一致"),
 ("mdm_db","org_organ_normal_dif"): dict(module="组织架构管理", bi="标准行政架构差异", disp=N, flip=False,
   role="记录国家标准行政架构与主数据行政架构的差异项（差异类型、批次与处理状态）",
   scene="商品数据管理员在核对标准行政架构场景下按差异批次处理国家编码与主数据行政的差异项，用于两套行政架构的对账收敛",
   basis="业务治理台账（dif_type/dif_batch_no/handle_status，可实例化：每差异一条）→NORMAL；与存档终裁一致"),
 ("mdm_db","org_organ_normal_dif_his"): dict(module="组织架构管理", bi="标准行政架构差异历史", disp=N, flip=False,
   role="记录标准行政架构差异的历史留档（含两套行政边界坐标，时点副本）",
   scene="商品数据管理员在追溯架构差异历史场景下按批次查询历史差异项及其处理结果，用于差异处理过程回溯",
   basis="R-A42：_his 时点副本各自成行、挂主表同一L4标「时点副本」（字段集与主表 diff=2：+country_organ_polyline/+mdm_polyline 两个边界坐标字段，R-A35 排除口径废止，diff 留痕）；差异台账形态→NORMAL"),
 ("mdm_db","org_organ_country"): dict(module="组织架构管理", bi="国家编码基础表(ISO 3166-1标准)", disp=N, flip=False,
   role="记录ISO 3166-1国家标准编码（三位字母码）与中英文名称",
   scene="商品数据管理员在维护国家标准编码场景下登记三位字母码与中英文名称，用于跨境业务的国家维度统一",
   basis="R-A40 业务维度字典（国家/地区维度，ISO 标准）→NORMAL；与存档终裁一致"),
 ("mdm_db","org_tenant"): dict(module="租户管理", bi="租户", disp=N, flip=False,
   role="记录租户的编码、简码、企业全称与状态（多租户主数据）",
   scene="系统管理员在开通租户场景下登记租户编码、简码与企业全称，用于多租户数据的隔离与编码前缀分配",
   basis="主数据→NORMAL；与存档终裁一致"),
 ("mdm_db","nc_org_orgs"): dict(module="组织维度", bi="NC项目组织", disp=N, flip=False,
   role="记录NC项目组织的编码与名称（组织维度对照）",
   scene="商品数据管理员在维护NC项目组织维度场景下登记组织编码与名称，用于NC系统组织维度的对照",
   basis="R-A40 业务维度字典（组织维度 code+name）→NORMAL；与存档终裁一致；跨库同构（与 shop_ms_se.nc_org_orgs 字段集5对5全等）BI 根与判定已统一（V16）"),
 ("mdm_db","nc_managing_city"): dict(module="组织维度", bi="NC管理城市", disp=N, flip=False,
   role="记录NC管理城市的编码与名称（管理城市维度对照）",
   scene="商品数据管理员在维护NC管理城市维度场景下登记城市编码与名称，用于NC系统管理城市维度的对照",
   basis="R-A40 业务维度字典→NORMAL；与存档终裁一致；跨库同构（与 shop_ms_se.nc_managing_city 字段集5对5全等）已统一（V16）"),
 ("mdm_db","oth_brand_dept_rel"): dict(module="品牌管理", bi="品牌部-部门映射", disp="T2", flip=True,
   role="记录品牌部与组织中台部门ID的映射关系及状态",
   scene="系统管理员在维护品牌部与组织部门对应场景下登记映射关系与状态，用于品牌数据按组织部门的权限路由",
   basis="R-N14/R-A21 T2 改判：brand_no+dept_id 双外键零度量零名称，映射形态→T2 挂靠；存档NORMAL为K16前旧判，按字段面改判"),
 ("mdm_db","ecommerce_pro_category_attribute"): dict(module="产品属性管理", bi="电商类别属性关系", disp="T2", flip=True,
   role="记录电商类别与属性的适用关系及必填性（发布校验规则）",
   scene="商品管理员在配置电商类目属性场景下维护类别与属性的适用关系及必填性，用于电商商品发布的属性校验规则",
   basis="R-N14/R-A21 T2 改判：类别↔属性关系配置（双外键+ec_is_null+状态，零度量），发布校验规则数据→T2；存档NORMAL为K16前旧判，按字段面改判"),
 ("mdm_db","ecommerce_pro_category_attribute_value"): dict(module="产品属性管理", bi="电商类别属性值关系", disp="T2", flip=True,
   role="记录电商类别、属性与属性明细值的适用关系",
   scene="商品管理员在配置类目属性取值场景下维护类别、属性与属性明细值的适用关系，用于电商发布页属性值的级联控制",
   basis="R-N14/R-A21 T2 改判：类别↔属性↔属性值三级关系配置零度量→T2；存档NORMAL为K16前旧判，按字段面改判"),
 ("mdm_db","oth_mq_message_track"): dict(module="消息通道监控", bi=None, disp="EXCLUDE", flip=True,
   role="记录kafka消息下发的发送与接收状态、失败次数与原因（投递跟踪观测）",
   scene="系统开发人员在排查消息下发链路场景下按日志查看发送与接收状态及失败原因，用于定位消息投递故障",
   basis="R-A43 改判：表名含 message＋投递态字段（status/send_time/receive_time/failure_count）触发四步判据：①非归档②零规则键③object_no 为同步对象键非业务单号（order_no/shop_id/trade_no/bill_no 等）④零投放内容键→纯投递态→EXCLUDE（推送状态表属观测数据）；存档NORMAL为K16前旧判，按字段面改判"),
 # ── shop_ms_se 新面 11 ──
 ("shop_ms_se","engineeing_brand_image"): dict(module="开店工程", bi="cpp工程品牌形象", disp=N, flip=False,
   role="记录工程品牌形象的代号、简称与所属品牌、品牌部及失效状态",
   scene="商品企划专员在开店工程选配品牌形象场景下按品牌查看形象代号与失效状态，用于工程方案的形象物料选型",
   basis="主数据（品牌形象档案，image_no/brand_no 主体键）→NORMAL；与存档终裁一致"),
 ("shop_ms_se","sys_message_note"): dict(module="系统通知", bi="系统消息通知", disp=N, flip=True,
   role="记录系统消息通知的业务编码、类型、内容与处理状态（合同消息通知）",
   scene="电商运营专员在处理合同消息通知场景下按业务编码查看消息内容与处理状态，用于跟踪合同消息的已读处理",
   basis="R-A43 改判：表名含 message/消息＋投递态字段（status 未处理/已处理）触发四步判据：②零规则键→③业务单号键 biz_no（业务编码，BusinessTypeEnum 合同枚举）命中→业务流转证据→NORMAL；存档T2为R-A43生效前旧判，按四步改判；D4 修复（SKILL §3.2）：终裁 NORMAL 业务流转表主语由「系统开发人员」改「电商运营专员」（biz_no 业务单号命中→消息处理跟踪归业务岗，排查类主语仅配技术排障场景）"),
 ("shop_ms_se","base_dict"): dict(module="基础数据管理", bi="基础字典", disp="T2", flip=False,
   role="记录公共基础字典的编码、名称与启停状态（技术字典）",
   scene="系统管理员在维护公共基础字典场景下增改字典编码与名称并启停，用于零售各模块的码值统一",
   basis="R-A40 技术字典（dict_code/dict_name/status 零度量）→T2；与存档终裁一致"),
 ("shop_ms_se","business_city_first_char"): dict(module="组织维度", bi="经营城市中文名称首字母", disp=N, flip=False,
   role="记录经营城市的标准行政市编码、名称与首字母（检索辅助维度）",
   scene="商品数据管理员在维护经营城市维度场景下按标准行政市维护城市名称首字母，用于经营城市列表的字母检索",
   basis="业务维度辅助表（organ_no 经营城市主体键+first_char_en）→NORMAL；与存档终裁一致；D4 修复（SKILL §3.2）：业务维度表场景句主语由「系统开发人员」改「商品数据管理员」（同库 nc_managing_city 组织维度业务岗同型口径，原句技术主语×业务维度错配）"),
 ("shop_ms_se","work_replenishments_apply"): dict(module="开店工程", bi="工程补单申请", disp=N, flip=False,
   role="记录工程补单申请的大区、店铺、工程地区、品牌形象、费用承担方与防火阻燃等工程要素",
   scene="商品企划专员在门店工程补单场景下提交申请单并登记工程地区、品牌形象与费用承担方，用于补单的工程执行与费用归集",
   basis="单据主表（apply_no+店铺/品牌/费用枚举字段族39字段）→NORMAL；与存档终裁一致"),
 ("shop_ms_se","work_cpp_apply_status"): dict(module="开店工程", bi="工程补单/关店申请集中采购回写", disp=N, flip=False,
   role="记录工程补单/关店申请的集中采购回写状态与订单、出货、验收、结算等环节日期及修改人",
   scene="系统自动在集中采购回写场景下按申请单号回写订单、出货、验收与结算等各环节日期及修改人，用于补单和关店的全链路进度跟踪",
   basis="单据状态回写表（apply_no+document_status B/C 状态机+环节日期族）→NORMAL；与存档终裁一致"),
 ("shop_ms_se","sys_special_deal_data"): dict(module="系统特殊处理", bi="特殊处理数据", disp="T2", flip=False,
   role="记录特殊处理事项的业务编码、类型与处理状态（如店铺开店日）",
   scene="系统管理员在登记特殊处理事项场景下按业务编码与类型维护处理状态，用于店铺开店日等特殊场景的例外处理",
   basis="T2 挂靠（biz_no+biz_type+status 处理登记形态，零度量零内容字段，小表按实有字段最小语义判·陷阱6）；与存档终裁一致；D4 修复（SKILL §3.2）：登记/维护类动作主语由「系统开发人员」改「系统管理员」"),
 ("shop_ms_se","con_change_key_field"): dict(module="合同管理", bi="合同变更重点字段", disp="T2", flip=True,
   role="记录合同变更重点字段的名称、级别、排序与业务类型（字段树配置）",
   scene="系统管理员在配置合同变更重点字段场景下按业务类型维护字段树与排序，用于合同变更页的重点字段展示规则",
   basis="R-A21 T2 改判：字段面为字段定义配置（field_name/level/sort/business_type 零度量零实例），展示规则配置→T2；存档NORMAL为K16前旧判，按字段面改判"),
 ("shop_ms_se","hr_unit"): dict(module="组织主数据", bi="EHR组织信息", disp=N, flip=False,
   role="记录EHR组织的层级、编制人数、负责人、成本中心与门店属性等组织信息",
   scene="商品数据管理员在核对组织与门店信息场景下按组织编码查看层级、编制人数与门店属性，用于EHR组织维度的对照校准",
   basis="组织主数据（unit_code+层级+编制+门店属性58字段）→NORMAL；与存档终裁一致"),
 ("shop_ms_se","nc_org_orgs"): dict(module="组织维度", bi="NC项目组织", disp=N, flip=False,
   role="记录NC项目组织的编码与名称（组织维度对照）",
   scene="商品数据管理员在维护NC项目组织维度场景下登记组织编码与名称，用于NC系统组织维度的对照",
   basis="R-A40 业务维度字典（code+name）→NORMAL；与存档终裁一致；跨库同构（与 mdm_db.nc_org_orgs 字段集5对5全等）BI 根与判定已统一（V16）"),
 ("shop_ms_se","nc_managing_city"): dict(module="组织维度", bi="NC管理城市", disp=N, flip=False,
   role="记录NC管理城市的编码与名称（管理城市维度对照）",
   scene="商品数据管理员在维护NC管理城市维度场景下登记城市编码与名称，用于NC系统管理城市维度的对照",
   basis="R-A40 业务维度字典（code+name）→NORMAL；与存档终裁一致；跨库同构（与 mdm_db.nc_managing_city 字段集5对5全等）已统一（V16）"),
 # ── U_PT_IIDS / U_PT_PFR 新面 4（表中文名=②存档匹配：第二批S2存档切片）──
 ("U_PT_IIDS","DRS_ATRA_ORG_PRO_OSI14_M"): dict(module="补货分析", bi="日机构货品销存(近14天)", disp=N, flip=False,
   cn="DRS_ATRA日机构货品销存(近14天)", cn_src="②存档匹配（第二批S2存档切片）",
   role="按近14天窗口记录机构与商品的销量、金额、库存与动销店数等销存指标",
   scene="商品管理员在分析机构货品销存场景下按近14天窗口查看机构与商品的销量、库存与动销店数，用于补货与调拨决策",
   basis="R-A45 字段面三分：业务主体键（product_no/organ/store/brand 族）＋业务度量（sal_qty/sal_amt/inv_qty）→NORMAL 业务数据（非纯指标聚合，维度可归具体业务事项）；陷阱1：同名族窗口以后缀为准（OSI14=近14天）；存档终裁一致"),
 ("U_PT_IIDS","DRS_ATRA_ORG_PRO_EX_OSI_MID"): dict(module="补货分析", bi="日机构货品销存(包含撤柜店的数据)", disp=N, flip=False,
   cn="DRS_ATRA日机构货品销存(包含撤柜店的数据)", cn_src="②存档匹配（第二批S2存档切片）",
   role="记录含撤柜店口径的机构与商品日销存指标（销量、库存、金额与各维度序号）",
   scene="商品管理员在分析含撤柜店销存场景下按机构与商品查看含撤柜店口径的销量与库存，用于撤柜期货品处置决策",
   basis="R-A45：主体键+度量齐备→NORMAL（MID 中间层但字段面承载完整业务度量，§4.3#6）；陷阱1：窗口后缀 EX_OSI_MID 与 OSI14 分窗，中文名按存档口径（含撤柜店）；存档终裁一致"),
 ("U_PT_PFR","DRS_DPP_DAY_PRO_SDALES_RATE_M"): dict(module="补货分析", bi="货品铺货成交率", disp=N, flip=False,
   cn="DPP_货品铺货成交率表", cn_src="②存档匹配（第二批S2存档切片）",
   role="按日记录商品的铺货店数、分类销量与成交率比值等铺货成交指标",
   scene="商品管理员在监控铺货成交效率场景下按商品查看各周期的铺货店数与成交率比值，用于铺货策略的周期复盘",
   basis="R-A45：主体键（product_no/brand/region/storage）＋度量（scale_sal_qty/pu_store_num/cate_sal_qty）→NORMAL；存档终裁一致"),
 ("U_PT_PFR","DPP_UNIT_PRO_SAME_SAL_WM"): dict(module="补货分析", bi="单品分析页(相似商品参考)", disp=N, flip=False,
   cn="DPP_单品分析页(相似商品参考)", cn_src="②存档匹配（第二批S2存档切片）",
   role="按归并货号口径记录单品的周销量、周转率、库存与补货对比指标（相似商品参考）",
   scene="商品管理员在单品分析场景下按归并货号查看上周销量、周转率与库存对比，用于相似商品推荐参考",
   basis="R-A45：主体键（product_no/order_unit）＋度量（last_sal_qty/turnover_rate/inv_qty）→NORMAL；陷阱4：WM=归并货号口径（非仓库管理），字段面（product_no+week_date+last_*族）实证；存档终裁一致"),
 # ── retail_pgs 新面 2（表中文名=②存档匹配：第二批S1存档切片）──
 ("retail_pgs","week_org_staff_prac_data"): dict(module="练货测评", bi="周机构员工商品练货数据（时间 + 店 + 人 + 商品 + 练货类型）", disp=N, flip=False,
   cn="周机构员工商品练货数据（时间 + 店 + 人 + 商品 + 练货类型）", cn_src="②存档匹配（第二批S1存档切片）",
   role="按周记录员工与商品维度的练货次数、通过与未通过次数、AI推荐次数及前后销量金额",
   scene="培训管理员在复盘店员练货效果场景下按周查看员工商品的练货次数与通过与未通过次数，用于练货辅导的针对性改进",
   basis="R-A45：主体键（store_no/staff_no/product_no）＋度量（sal_qty/prac_pro_times/pass·fail_prac_pro_times）→NORMAL；源登记字段行 104＝52字段×2 重复登记（去重后 52，见审计说明）；存档终裁一致"),
 ("retail_pgs","week_org_item_dtl"): dict(module="练货测评", bi="周机构商品数据（时间 + 店 + 商品）", disp=N, flip=False,
   cn="周机构商品数据（时间 + 店 + 商品）", cn_src="②存档匹配（第二批S1存档切片）",
   role="按周记录门店与商品维度的前后销量金额、周起始日与商品属性（动销明细）",
   scene="数据分析专员在分析门店周度商品动销场景下按周查看门店商品的前后销量与金额变化，用于练货商品的动销跟踪",
   basis="R-A45：主体键（store_no/product_no）＋度量（sal_qty/sal_amt/before·after）→NORMAL；源登记字段行 90＝45字段×2 重复登记（去重后 45，见审计说明）；存档终裁一致"),
}

# R-A45 T1 召回关键词（表名只作召回，不得直接判 T1——R-A45）
T1_RECALL_EN = re.compile(r"(STA_|SNAP|FACT|RP_|REPORT|BI_)", re.I)
T1_RECALL_CN = re.compile(r"(报表|统计|汇总|快照|月结|底稿|日结|简报)")

# 主语合规（§3.2 五类＋§3.3 白名单31）
SUBJECTS5 = {"系统管理员", "系统开发人员", "系统自动", "智能体agent"}
WL31 = {"商品管理员","补货专员","电商运营专员","营销运营专员","仓管员","调货专员","联盟运营专员","报关专员",
        "商品企划专员","内容运营专员","核价专员","品牌管理员","商品数据管理员","库存管理员","库管员","财务专员",
        "售后客服","物流专员","会员运营专员","商家运营专员","数据分析专员","品类运营专员","质检专员","采购专员",
        "库存分析专员","结算专员","订单管理员","店铺店长","销售分析专员","培训管理员","商品主管"}
ALLOWED_SUBJECTS = SUBJECTS5 | WL31


def load_inputs():
    wb = openpyxl.load_workbook(IN_XLSX, read_only=True)
    ws = wb[wb.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))[1:]
    fields = defaultdict(list)   # (db, table) -> [(fen, fcn)]
    meta = {}                    # (db, table) -> {cn, stype, sname}
    for name, cn, fen, fcn, stype, sname, db, _batch in rows:
        if db not in MY_DBS:
            continue
        key = (db, name)
        fields[key].append((fen, fcn))
        if key not in meta:
            meta[key] = dict(cn=(cn if cn is not None else ""), sname=sname, stype=stype)
    pred = {}
    with open(IN_PRED, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            pred[(r["数据库名"], r["表名"])] = r
    s1_cn = {}
    with open(IN_S1ARC, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            s1_cn.setdefault((r["数据库名"], r["表名"]), r["表中文名"] or "")
    scope = json.load(open(IN_SCOPE, encoding="utf-8"))
    xcheck = json.load(open(IN_XCHECK, encoding="utf-8"))
    return fields, meta, pred, s1_cn, scope, xcheck, rows


def build_rows(fields, meta, pred, s1_cn):
    keys = sorted(fields.keys(), key=lambda k: (k[0], k[1]))
    out = []
    for db, tb in keys:
        m = meta[(db, tb)]
        p = pred.get((db, tb))
        assert p is not None, f"存档预判缺行: {db}.{tb}"
        j = J.get((db, tb))
        inherited = None
        if tb in INHERITED_22 and db == "shop_ms_se":
            inherited = INHERITED_22[tb]
        elif tb in INHERITED_23 and db == "mdm_db":
            inherited = INHERITED_23[tb]
        if inherited:
            disp = inherited["disp"]
            bi = inherited["bi"]
            module = inherited["module"]
            cn = inherited["cn"] if inherited["cn"] else m["cn"]
            role = inherited["role"]
            scene = inherited["scene"]
            basis = inherited["basis"]
            # D5（ADJ-76/R-A48）：派生列不适用沿袭冻结，按本批 R-A41 现行映射重算（重算≠重判）——
            # 前批 2.2 批「是」产于已废止的 R-A17/R-A19 二分口径；终裁与命名仍锁沿袭（R-N1/R-A9），派生列不锁
            nonbiz = inherited.get("nonbiz") or ("是" if disp == "EXCLUDE" else "否")
        else:
            assert j is not None, f"缺终裁判定: {db}.{tb}"
            disp = j["disp"]
            bi = j["bi"] if j["bi"] else "无（技术实现表）"
            module = j["module"]
            # 表中文名四级优先级：①输入件 → ②存档匹配（S1 存档切片→S2 存档切片）→③④本批零使用
            cn = m["cn"]
            cn_src = "①输入件自带"
            if not cn:
                if s1_cn.get((db, tb)):
                    cn = s1_cn[(db, tb)]
                    cn_src = "②存档匹配（第二批S1存档切片）"
                elif j.get("cn"):
                    cn = j["cn"]
                    cn_src = j.get("cn_src", "②存档匹配（第二批S2存档切片）")
            assert cn, f"表中文名补全失败: {db}.{tb}"
            role = j["role"]
            scene = j["scene"]
            basis = j["basis"] + (f"；表中文名={cn_src}" if cn_src != "①输入件自带" else "")
            nonbiz = "是" if disp == "EXCLUDE" else "否"   # R-A41 派生
        # D6（ADJ-77/R-A49）：存档「排除理由」与本批终裁方向相反的单元格加「存档口径：」前缀（禁置空，剥前缀=存档原值，断言 A22）
        ar_reason = p["排除理由"]
        if disp == "EXCLUDE" and ("业务事实" in ar_reason or "主数据" in ar_reason):
            ar_reason = ARCHIVE_PREFIX + ar_reason
        elif disp != "EXCLUDE" and "TECH" in ar_reason:
            ar_reason = ARCHIVE_PREFIX + ar_reason
        # G2（ADJ-91/R-A49 判据④）：存档「非业务判定(R-A19)」与本批派生「是否非业务表」方向相反的 28 格同规则加前缀
        ar_nonbiz = p["非业务判定(R-A19)"]
        if (ar_nonbiz == "非业务表") != (nonbiz == "是"):
            ar_nonbiz = ARCHIVE_PREFIX + ar_nonbiz
        out.append(OrderedDict([
            ("表英文名称", tb), ("表中文名称", cn), ("所属系统", SYSTEM_MAP[db]),
            ("所属系统的功能模块", module), ("所属BI业务项", bi), ("表的作用", role),
            ("一句话业务场景", scene), ("是否非业务表", nonbiz), ("数据库名", db),
            ("数据源名称", m["sname"]),
            ("处置类(R-A21)", p["处置类(R-A21)"]),        # 存档口径对照列（列名自带口径标记，R-A49③ 免单元格前缀）
            ("非业务判定(R-A19)", ar_nonbiz),             # 存档口径对照列（G2 改名＋反值前缀）
            ("判据层", p["判据层"]),                      # 存档口径对照列（ADJ-91：无终裁方向对应列，扫描报告豁免前缀）
            ("排除理由(存档口径)", ar_reason),            # 存档口径对照列（反值带「存档口径：」前缀）
            ("字段数", len(fields[(db, tb)])),
            ("终裁处置", disp),                           # 本批 K16 终裁列
            ("仲裁依据", basis),
            ("_flip", bool(j["flip"]) if j else False),
            ("_key", f"{db}.{tb}"),
            ("_nonbiz", nonbiz),
        ]))
    return out


# ── 断言器（可对注入样本复用，R-U4）────────────────────────────────────────
def chk_rows(rows):
    """返回 {断言ID: (ok, 实测串)}；rows 为待检行集（真实行或注入行）。"""
    res = {}
    def ok(a, det=""):
        return a, det
    # A3 无空值（17 列正式列）
    cols17 = COLS
    empty = [(r["_key"], c) for r in rows for c in cols17 if not str(r[c]).strip()]
    res["A3"] = ok(not empty, f"空格数={len(empty)}" + (f" 首例={empty[:2]}" if empty else ""))
    # A4 互斥：是否非业务表=是 ⇔ BI=无（技术实现表）
    v4 = [(r["_key"]) for r in rows if (r["是否非业务表"] == "是") != (r["所属BI业务项"] == "无（技术实现表）")]
    res["A4"] = ok(not v4, f"违例={len(v4)}" + (f" {v4[:3]}" if v4 else ""))
    # A5 R-A21b-1：是 ⟹ 终裁 ∈ {T1,T2,EXCLUDE}
    v5 = [r["_key"] for r in rows if r["是否非业务表"] == "是" and r["终裁处置"] not in {"T1", "T2", "EXCLUDE"}]
    res["A5"] = ok(not v5, f"是∧NORMAL违例={len(v5)}" + (f" {v5[:3]}" if v5 else ""))
    # A6 R-A21b-2：否 ⟹ 终裁 ≠ EXCLUDE
    v6 = [r["_key"] for r in rows if r["是否非业务表"] == "否" and r["终裁处置"] == "EXCLUDE"]
    res["A6"] = ok(not v6, f"否∧EXCLUDE违例={len(v6)}" + (f" {v6[:3]}" if v6 else ""))
    # A7 终裁枚举合法
    v7 = [(r["_key"], r["终裁处置"]) for r in rows if r["终裁处置"] not in DISP4]
    res["A7"] = ok(not v7, f"非法处置={len(v7)}" + (f" {v7[:3]}" if v7 else ""))
    # A8 主语合规
    v8 = []
    for r in rows:
        s = r["一句话业务场景"]
        head = s.split("在", 1)[0]
        if head not in ALLOWED_SUBJECTS:
            v8.append((r["_key"], head))
    res["A8"] = ok(not v8, f"主语违例={len(v8)}" + (f" {v8[:3]}" if v8 else ""))
    # A4b R-A41 派生列双向（D5/R-A48 派生列按现行映射重算）：终裁=EXCLUDE ⇔ 是否非业务表=是
    v4b = [r["_key"] for r in rows if (r["终裁处置"] == "EXCLUDE") != (r["是否非业务表"] == "是")]
    res["A4b"] = ok(not v4b, f"派生列双向违例={len(v4b)}" + (f" {v4b[:3]}" if v4b else ""))
    # A8b 主谓匹配（D4）：技术主语只许配 EXCLUDE 排障场景，禁配 NORMAL/T2 及配置类动作
    v8b = []
    for r in rows:
        head = r["一句话业务场景"].split("在", 1)[0]
        if head == "系统开发人员":
            if r["终裁处置"] != "EXCLUDE":
                v8b.append((r["_key"], "技术主语×非EXCLUDE"))
            elif re.search(r"配置|维护|登记|设置|启停", r["一句话业务场景"].split("场景下", 1)[-1]):
                v8b.append((r["_key"], "技术主语×配置类动作"))
    res["A8b"] = ok(not v8b, f"主谓错配={len(v8b)}" + (f" {v8b[:3]}" if v8b else ""))
    # A9 句式模板：…在…场景下…，用于…
    v9 = [r["_key"] for r in rows if not re.match(r"^[^在]+在.+场景下.+，用于.+", r["一句话业务场景"])]
    res["A9"] = ok(not v9, f"句式违例={len(v9)}" + (f" {v9[:3]}" if v9 else ""))
    return res


def main():
    fields, meta, pred, s1_cn, scope, xcheck, raw_rows = load_inputs()
    keys = {(db, tb) for db, tb in fields}
    rows = build_rows(fields, meta, pred, s1_cn)

    checks = []  # (ID, 名称, ok, 实测, 注入说明)

    def guarded(cid, name, detect, mutate, detail, inj_desc):
        """R-U4 元断言自证：ok = 真表ok and (注入未返红则本断言 FAIL)。
        detect(rows)->bool（True=合规）；mutate(rows) 原地注入缺陷；注入后 detect 仍 True = 注入失效 = 本断言判 FAIL。"""
        real_ok = detect(rows)
        bad = [dict(r) for r in rows]
        mutate(bad)
        inj_ok = detect(bad)          # 注入后应为 False（被检出）
        fired = (not inj_ok)
        checks.append((cid, name, bool(real_ok and fired), detail() if callable(detail) else detail,
                       f"{inj_desc}→实测{'返红' if fired else '未返红(本断言FAIL)'}"))

    # A1 行数对账（70 表）——D2 修复：接入实跑变异器
    def d1a(rs):
        return len(rs) == 70 and len({r["_key"] for r in rs}) == 70
    def m1a(rs):
        rs.append(dict(rs[0]))
    guarded("A1", "行数对账：片C=70表（mdm49+shop15+零散6）", d1a, m1a,
            f"产物行={len(rows)}，输入唯一表={len(keys)}", "注入：重复行集→行数=71≠70")

    # A2 字段行对账（1,283）——D2 修复：接入实跑变异器
    def d2a(rs):
        return sum(r["字段数"] for r in rs) == 1283
    def m2a(rs):
        rs[0]["字段数"] += 1
    tot = sum(r["字段数"] for r in rows)
    guarded("A2", "字段行对账：624+274+131+60+194=1,283", d2a, m2a,
            f"Σ字段数={tot}", "注入：任一表字段数+1→Σ=1,284≠1,283")

    # A3-A9 行级断言（chk_rows 可注入复用）
    real = chk_rows(rows)
    def inject(mutate, ids):
        bad = [dict(r) for r in rows]
        mutate(bad)
        inj = chk_rows(bad)
        return {i: inj[i][0] for i in ids}   # 注入后 ok=False = 违例被检出
    inj45 = inject(lambda rs: (rs[0].__setitem__("终裁处置", "NORMAL"),
                               rs[0].__setitem__("是否非业务表", "是"),
                               rs[0].__setitem__("所属BI业务项", "测试业务项")) and None or None, ["A4", "A5"])
    inj3 = inject(lambda rs: rs[0].__setitem__("表的作用", "") and None or None, ["A3"])
    checks.append(("A3", "无空值：17列全非空", real["A3"][0] and not inj3["A3"], real["A3"][1],
                   f"注入反例：清空一格→{'返红' if not inj3['A3'] else '未返红(FAIL)'}"))
    checks.append(("A4", "互斥断言（skill§8.3）：是 ⇔ BI=无（技术实现表）",
                   real["A4"][0] and not inj45["A4"], real["A4"][1],
                   f"注入反例：是+BI改非无→{'返红' if not inj45['A4'] else '未返红(FAIL)'}"))
    inj4b = inject(lambda rs: (rs[0].__setitem__("终裁处置", "EXCLUDE"),
                               rs[0].__setitem__("是否非业务表", "否")) and None or None, ["A4b"])
    checks.append(("A4b", "R-A41 派生列双向（D5/R-A48）：终裁=EXCLUDE ⇔ 是否非业务表=是",
                   real["A4b"][0] and not inj4b["A4b"], real["A4b"][1],
                   f"注入反例：EXCLUDE+否→{'返红' if not inj4b['A4b'] else '未返红(FAIL)'}"))
    checks.append(("A5", "R-A21b-1：是 ⟹ 终裁∈{T1,T2,EXCLUDE}（禁NORMAL）",
                   real["A5"][0] and not inj45["A5"], real["A5"][1],
                   f"注入反例：是+NORMAL→{'返红' if not inj45['A5'] else '未返红(FAIL)'}"))
    inj6 = inject(lambda rs: (rs[0].__setitem__("终裁处置", "EXCLUDE"),
                              rs[0].__setitem__("是否非业务表", "否")) and None or None, ["A6"])
    checks.append(("A6", "R-A21b-2：否 ⟹ 终裁≠EXCLUDE", real["A6"][0] and not inj6["A6"], real["A6"][1],
                   f"注入反例：否+EXCLUDE→{'返红' if not inj6['A6'] else '未返红(FAIL)'}"))
    inj7 = inject(lambda rs: rs[0].__setitem__("终裁处置", "UNKNOWN") and None or None, ["A7"])
    checks.append(("A7", "终裁列辨明（MUL-140）：终裁处置∈四分类；处置类(R-A21)等4列为存档对照列不作断言",
                   real["A7"][0] and not inj7["A7"],
                   f"终裁列分布={ {d: sum(1 for r in rows if r['终裁处置']==d) for d in sorted(DISP4)} }",
                   f"注入反例：终裁=UNKNOWN→{'返红' if not inj7['A7'] else '未返红(FAIL)'}"))
    inj8 = inject(lambda rs: rs[0].__setitem__("一句话业务场景", "业务人员在系统中处理数据，用于记录") and None or None, ["A8"])
    checks.append(("A8", "主语合规：句首主语∈五类∪白名单31（禁模糊主语）", real["A8"][0] and not inj8["A8"], real["A8"][1],
                   f"注入反例：模糊主语「业务人员」→{'返红' if not inj8['A8'] else '未返红(FAIL)'}"))
    inj8b = inject(lambda rs: next(r for r in rs if r["_key"] == "shop_ms_se.sys_message_note").__setitem__(
        "一句话业务场景", "系统开发人员在排查合同消息通知场景下按业务编码查看消息内容与处理状态，用于跟踪合同消息的已读处理") and None or None, ["A8b"])
    checks.append(("A8b", "主谓匹配（D4/SKILL §3.2）：技术主语只许配 EXCLUDE 排障场景，禁「技术主语×非EXCLUDE」及「技术主语×配置类动作」",
                   real["A8b"][0] and not inj8b["A8b"], real["A8b"][1],
                   f"注入反例：NORMAL 行回植「系统开发人员＋排查」→{'返红' if not inj8b['A8b'] else '未返红(FAIL)'}"))
    inj9 = inject(lambda rs: rs[0].__setitem__("一句话业务场景", "商品管理员维护品牌数据") and None or None, ["A9"])
    checks.append(("A9", "句式模板：X在Y场景下Z，用于W", real["A9"][0] and not inj9["A9"], real["A9"][1],
                   f"注入反例：删场景与目的段→{'返红' if not inj9['A9'] else '未返红(FAIL)'}"))

    # A10 沿袭6表处置=前批终态（注入：改任一沿袭终裁）
    pri = {"shop_ms_se.base_dict_list": "T2", "shop_ms_se.im_project": N, "shop_ms_se.org_organ": N,
           "shop_ms_se.org_organ_region": N, "mdm_db.ecommerce_brand_detail_mdm_relation": "T2",
           "mdm_db.express_company": N}
    def d10(rs):
        got = {r["_key"]: r["终裁处置"] for r in rs if r["_key"] in pri}
        return all(got.get(k) == v for k, v in pri.items())
    def m10(rs):
        for r in rs:
            if r["_key"] in pri:
                r["终裁处置"] = "NORMAL"
                return
    got = {r["_key"]: r["终裁处置"] for r in rows if r["_key"] in pri}
    guarded("A10", "沿袭6表终裁=前批终态（R-N1/R-A9 只核定不重判）", d10, m10,
            f"6表终裁={got}", "注入：改任一沿袭终裁")

    # A11 沿袭6表零新名：键集=跨批交叉预检清单（注入：沿袭表改名）
    xset = {t for seg in xcheck.values() for t in seg}
    def d11(rs):
        inhh = {r["_key"] for r in rs if r["_key"].split(".", 1)[1] in
                {"base_dict_list", "im_project", "org_organ", "org_organ_region",
                 "ecommerce_brand_detail_mdm_relation", "express_company"}}
        return inhh == set(pri) and all(k in xset for k in pri)
    def m11(rs):
        for r in rs:
            if r["_key"] == "shop_ms_se.org_organ":
                r["_key"] = "shop_ms_se.org_organ_renamed"
                return
    guarded("A11", "沿袭6表零新名：键集=跨批交叉预检（2.2键4+2.3键2）", d11, m11,
            f"沿袭键齐备且预检含6/6={all(k in xset for k in pri)}", "注入：沿袭表改名")

    # A12 V16 跨库同构逐对统一（注入：改单侧 BI）
    def d12(rs):
        byname = defaultdict(list)
        for r in rs:
            byname[r["表英文名称"]].append(r)
        for nm in ("nc_org_orgs", "nc_managing_city"):
            grp = byname.get(nm, [])
            if len(grp) < 2:
                return False
            fs = {tuple(sorted(str(f[0]) for f in fields[(r["数据库名"], r["表英文名称"])])) for r in grp}
            if len(fs) != 1 or len({r["所属BI业务项"] for r in grp}) != 1 or len({r["是否非业务表"] for r in grp}) != 1:
                return False
        return True
    def m12(rs):
        for r in rs:
            if r["_key"] == "shop_ms_se.nc_org_orgs":
                r["所属BI业务项"] = "被改裂的BI根"
                return
    p1 = d12(rows)
    guarded("A12", "V16 跨库同构逐对统一：nc_org_orgs/nc_managing_city 双库对", d12, m12,
            f"两组字段集各1种且BI根/判定统一={p1}", "注入：改单侧 BI")

    # A13 V17 同库同源系统唯一（注入：改单行所属系统）
    def d13(rs):
        grp = defaultdict(set)
        for r in rs:
            grp[(r["数据库名"], r["数据源名称"])].add(r["所属系统"])
        return all(len(v) == 1 for v in grp.values())
    def m13(rs):
        rs[0]["所属系统"] = "漂移系统名"
    g13 = defaultdict(set)
    for r in rows:
        g13[(r["数据库名"], r["数据源名称"])].add(r["所属系统"])
    guarded("A13", "V17 同库同源系统唯一", d13, m13,
            "分组=5 " + "；".join(f"{k[0]}→{sorted(v)}" for k, v in sorted(g13.items())), "注入：改单行所属系统")

    # A14 字段数对账 vs 批次范围_表级明细.json（注入：改一格字段数）
    def d14(rs):
        return all(scope.get(r["_key"]) and scope[r["_key"]].get("fields") == r["字段数"] for r in rs)
    def m14(rs):
        rs[0]["字段数"] += 1
    v14 = [r["_key"] for r in rows if not (scope.get(r["_key"]) and scope[r["_key"]].get("fields") == r["字段数"])]
    guarded("A14", "字段数=批次范围_表级明细.json 逐表相等", d14, m14,
            f"核对70表 违例={len(v14)}", "注入：改一格字段数")

    # A15 表中文名零造值（注入：改任一cn）
    def d15(rs):
        for r in rs:
            k = (r["数据库名"], r["表英文名称"])
            src = meta[k]["cn"]
            if src:
                if r["表中文名称"] != src:
                    return False
            elif r["表中文名称"] not in (s1_cn.get(k) or "", J.get(k, {}).get("cn", "")):
                return False
        return True
    def m15(rs):
        rs[0]["表中文名称"] = "凭空捏造名"
    filled = [r["_key"] for r in rows if not meta[(r["数据库名"], r["表英文名称"])]["cn"]]
    guarded("A15", "表中文名四级优先级零造值（64①输入件+6②存档，③④零使用）", d15, m15,
            f"①输入件={70-len(filled)} ②存档={len(filled)}（{filled}）", "注入：改任一cn为造值")

    # A16 EXCLUDE 行仲裁依据含排除依据（注入：删依据）
    def d16(rs):
        return all(("排除" in r["仲裁依据"] or "EXCLUDE" in r["仲裁依据"]) for r in rs if r["终裁处置"] == "EXCLUDE")
    def m16(rs):
        for r in rs:
            if r["终裁处置"] == "EXCLUDE":
                r["仲裁依据"] = "（依据已删）"
                return
    exr = [r["_key"] for r in rows if r["终裁处置"] == "EXCLUDE"]
    guarded("A16", f"EXCLUDE 行（{len(exr)}张）仲裁依据含排除依据", d16, m16,
            f"EXCLUDE={sorted(exr)}", "注入：删EXCLUDE行依据")

    # A17 R-A45 T1 召回核查（注入：假 STA 行必须被召回器抓出）
    def recall(rs):
        return [r["_key"] for r in rs
                if T1_RECALL_EN.search(r["表英文名称"]) or T1_RECALL_CN.search(r["表中文名称"] or "")]
    t1rows = [r for r in rows if r["终裁处置"] == "T1"]
    v17 = [r["_key"] for r in t1rows if "R-A45" not in r["仲裁依据"]]
    rc = recall(rows)
    fake = [dict(rows[0], **{"表英文名称": "STA_FAKE_SUM", "表中文名称": "假汇总表", "_key": rows[0]["_key"]})]
    rc_fake = recall(fake)
    a17 = (not v17) and len(rc_fake) == 1
    checks.append(("A17", "R-A45 表名只作召回：召回面实测＋T1 行须带字段面三分依据", a17,
                   f"本批召回命中={len(rc)}（{rc}） T1终裁={len(t1rows)} 缺依据={v17}",
                   f"注入反例：STA_FAKE_SUM 假行→召回器命中 {len(rc_fake)}/1 {'返红' if len(rc_fake)==1 else '未返红(FAIL)'}"))

    # A18 改判差异留痕（注入：删留痕）
    fl = [r for r in rows if r["_flip"] or r["终裁处置"] != r["处置类(R-A21)"]]
    def d18(rs):
        return all(("改判" in r["仲裁依据"] or "推翻" in r["仲裁依据"] or "R-A43" in r["仲裁依据"])
                   for r in rs if r["_flip"] or r["终裁处置"] != r["处置类(R-A21)"])
    def m18(rs):
        for r in rs:
            if r["_key"] == "mdm_db.oth_http_url":
                r["仲裁依据"] = "（依据已删）"
                return
    v18 = [r["_key"] for r in fl if not ("改判" in r["仲裁依据"] or "推翻" in r["仲裁依据"] or "R-A43" in r["仲裁依据"])]
    guarded("A18", f"终裁≠存档口径行（{len(fl)}张）仲裁依据写明改判依据", d18, m18,
            f"差异行={sorted(r['_key'] for r in fl)} 缺留痕={v18}", "注入：删改判留痕")

    # A19 R-N5 执行面（D2 修复：接入实跑变异器）——零新建实体名（S2 逐名溯源）＋①输入件 cn 字符集纯度（②存档引用豁免并记录）
    impure = []
    for r in rows:
        if not re.fullmatch(r"[一-龥A-Za-z0-9_（）()＋+、,，；;：:·．\-—\s]*", r["表中文名称"]):
            impure.append((r["_key"], r["表中文名称"]))
    inh_cn = {}
    inh_cn.update({f"shop_ms_se.{k}": v["cn"] for k, v in INHERITED_22.items()})
    inh_cn.update({f"mdm_db.{k}": v["cn"] for k, v in INHERITED_23.items()})
    def d19(rs):
        for r in rs:
            k = (r["数据库名"], r["表英文名称"])
            allow = {meta[k]["cn"], s1_cn.get(k) or "", J.get(k, {}).get("cn", ""), inh_cn.get(r["_key"], "")}
            if r["表中文名称"] not in allow:
                return False   # 零新建实体名：逐名必须溯源到①输入件/②存档/沿袭引用，S2 不造名
        return True
    def m19(rs):
        for r in rs:
            if r["数据库名"] == "mdm_db":
                r["表中文名称"] = "凭空捏造新名◆"
                return
    guarded("A19", "R-N5 执行面：零新建实体名（S2 逐名溯源①②沿袭闭包，伪造名返红）；字符集纯度为记录面（①沿用/②存档引用均非本批造名·豁免留痕，R-N5 硬门在 S5-S8）",
            d19, m19, f"新建名=0；含白名单外字符之名（①沿用/②存档引用豁免·逐名记录）={impure}；R-N5 硬门在 S5-S8 命名面生效",
            "注入：伪造新建名（含越界字符◆）→溯源闭包检出返红")

    # A20 产物回读一致（写盘→回读逐格相等；注入：写后篡改一行须被检出）
    # A23 修复基线快照（G5·QC 必改3·R-U17）：改读提交内容 git show d18ae0a:<产物>（禁读现盘——
    # 现盘随每轮写盘收敛，diff 恒空集＝自证空转；钉 commit 后任何人复跑/换工作树均得同一 diff 清单）
    import subprocess
    _gb = subprocess.run(["git", "-C", REPO, "show", "d18ae0a:20261110_第2.4批_跨域挂载/产物/S2_表画像_片C_mdm零散.csv"],
                         capture_output=True)
    pre = None
    if _gb.returncode == 0:
        pre = list(csv.reader(_gb.stdout.decode("utf-8-sig").splitlines()))
        basenote = "基线=d18ae0a 提交内容（git show，非现盘）"
    else:
        basenote = f"基线读取失败 git show d18ae0a: {_gb.stderr.decode('utf-8', 'ignore')[:60]}"
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for r in rows:
            w.writerow([r[c] for c in COLS])
    def readback():
        with open(OUT_CSV, encoding="utf-8-sig") as f:
            return list(csv.reader(f))
    def d20(back):
        return (len(back) == 71 and all(len(x) == 17 for x in back)
                and all(back[i + 1][j] == str(rows[i][c]) for i in range(70) for j, c in enumerate(COLS)))
    back = readback()
    # 注入：篡改回读副本一格，校验比对函数能检出
    bad_back = [list(x) for x in back]
    bad_back[1][1] = "篡改值"
    a20 = d20(back) and not d20(bad_back)
    checks.append(("A20", "产物回读一致：70行×17列逐格相等（比对函数带注入自证）", a20,
                   f"回读行={len(back)-1} 列={len(back[0]) if back else 0} md5={hashlib.md5(open(OUT_CSV,'rb').read()).hexdigest()[:8]}",
                   f"注入：篡改一格→比对函数检出 {'返红' if not d20(bad_back) else '未返红(FAIL)'}"))
    # A21 存档对照列差异映射落盘对账（D6/R-A49）：三类差异现算（禁手填），写盘回读逐行相等
    maprows = []
    c1 = c2 = c3 = 0
    for r in rows:
        db, tb = r["_key"].split(".", 1)
        if r["处置类(R-A21)"] != r["终裁处置"]:
            maprows.append([db, tb, "处置类(R-A21)", r["处置类(R-A21)"], r["终裁处置"], "存档≠本批终裁（改判）", r["仲裁依据"]])
            c1 += 1
        # G2 后产物格可能带前缀，映射的存档值一律取存档源原值（pred），禁取产物格
        raw_nb = pred[(db, tb)]["非业务判定(R-A19)"]
        ab = "是" if raw_nb == "非业务表" else "否"
        if ab != r["是否非业务表"]:
            maprows.append([db, tb, "非业务判定(R-A19)", raw_nb, r["是否非业务表"],
                            "存档非业务→本批业务" if ab == "是" else "存档业务→本批非业务", r["仲裁依据"]])
            c3 += 1 if ab != "是" else 0
            c2 += 1 if ab == "是" else 0
    os.makedirs(os.path.dirname(OUT_MAP), exist_ok=True)
    with open(OUT_MAP, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["数据库名", "表英文名称", "存档列名", "存档值", "本批值", "差异方向", "本批依据"])
        w.writerows(maprows)
    with open(OUT_MAP, encoding="utf-8-sig") as f:
        back_m = list(csv.reader(f))[1:]
    def d21(rs):
        return len(back_m) == len(maprows) and all(a == b for a, b in zip(back_m, maprows))
    def m21(rs):
        maprows.append(["mdm_db", "（手填假行注入）", "处置类(R-A21)", "x", "x", "x", "x"])
    guarded("A21", f"存档对照列差异映射（R-A49）：处置类改判{c1}行＋存档非业务→本批业务{c2}行＋存档业务→本批非业务{c3}行，现算={len(maprows)}行与盘上回读逐行相等（禁手填）",
            d21, m21, f"映射件={OUT_MAP.split('/')[-1]} 回读行={len(back_m)}", "注入：向现算集手填假行→对账失衡返红")

    # A22/A22b 存档口径还原断言（G3/ADJ-91/R-A49 判据④：扫描面＝全部存档对照列，禁硬编码单列）
    # 逐列：反向行数／缺前缀／多前缀／剥前缀还原违例；须加前缀列（排除理由、非业务判定(R-A19)）反向格前缀必须完备，
    # 豁免列（处置类(R-A21) 列名自带标记 R-A49③、判据层 ADJ-91 无终裁方向对应列）扫描报告不设前缀返红。
    ARCH_SCAN = [  # (产物列名, 存档源列名, 是否强制单元格前缀)
        ("处置类(R-A21)", "处置类(R-A21)", False),
        ("非业务判定(R-A19)", "非业务判定(R-A19)", True),
        ("判据层", "判据层", False),
        ("排除理由(存档口径)", "排除理由", True),
    ]
    def _exp_prefix(col, raw, r):
        """该存档格按规则是否应加「存档口径：」前缀（与 build_rows 生成规则同源）。"""
        if col == "排除理由(存档口径)":
            disp = r["终裁处置"]
            return (disp == "EXCLUDE" and ("业务事实" in raw or "主数据" in raw)) or \
                   (disp != "EXCLUDE" and "TECH" in raw)
        if col == "非业务判定(R-A19)":
            return (raw == "非业务表") != (r["是否非业务表"] == "是")
        return False   # 豁免列
    def _scan(rs):
        """逐列扫描，返回 (逐列明细串, 是否合规)。"""
        ok = True
        parts = []
        for col, src, need in ARCH_SCAN:
            rev = miss = over = bad = 0
            for r in rs:
                raw = pred[(r["数据库名"], r["表英文名称"])][src]
                v = r[col]
                exp = _exp_prefix(col, raw, r)
                has = v.startswith(ARCHIVE_PREFIX)
                if exp != has:
                    if exp:
                        miss += 1
                    else:
                        over += 1
                if has:
                    rev += 1
                    if v[len(ARCHIVE_PREFIX):] != raw:
                        bad += 1
                elif exp:
                    bad += 1   # 应前缀而未前缀：无法还原校验
            ok = ok and miss == 0 and over == 0 and bad == 0
            parts.append(f"{col}:反向{rev}/70 缺前缀{miss} 多前缀{over} 还原违例{bad}{'(强制)' if need else '(豁免·列名级标记)'}")
        # 豁免列的列名标记仍须在位（R-A49③：处置类(R-A21)；G2 后非业务判定(R-A19) 亦带标记）
        ok = ok and "R-A21" in COLS[10] and "R-A19" in COLS[11]
        return ok, "；".join(parts)
    def d22(rs):
        return _scan(rs)[0]
    det22 = _scan(rows)[1]
    def m22a(rs):
        for r in rs:
            if r["排除理由(存档口径)"].startswith(ARCHIVE_PREFIX):
                r["排除理由(存档口径)"] = r["排除理由(存档口径)"][len(ARCHIVE_PREFIX):]
                return
    def m22b(rs):
        for r in rs:
            if r["非业务判定(R-A19)"].startswith(ARCHIVE_PREFIX):
                r["非业务判定(R-A19)"] = r["非业务判定(R-A19)"][len(ARCHIVE_PREFIX):]
                return
    guarded("A22", f"存档口径还原·逐列扫描（G3/R-A49 判据④）：{det22}",
            d22, m22a, det22, "注入：排除理由列反向值摘前缀→缺前缀违例返红")
    guarded("A22b", "存档口径还原·非业务判定(R-A19) 列逐列扫描（G2/G3/ADJ-91，每列各一条注入反例）",
            d22, m22b, "非业务判定(R-A19) 反向 28/28 已加前缀", "注入：非业务判定列反向值摘前缀→缺前缀违例返红")

    # A23 其余 diff 面＝0（修复范围锁 D1）：与前版（d18ae0a 现盘）逐格 diff ⊆ 修复白名单格（pre 已于 A20 写盘前捕获）
    def diff_cells(grid, rs):
        d = set()
        if grid is None:
            return d
        if grid[0] != COLS:
            d.add("HEADER")
        for i, r in enumerate(rs):
            for j, c in enumerate(COLS):
                old = grid[i + 1][j] if i + 1 < len(grid) else None
                if str(r[c]) != old:
                    d.add(f"{r['_key']}|{c}")
        return d
    ALLOW = {"HEADER"}   # D6：列名「排除理由」→「排除理由(存档口径)」
    for kk in ("U_PT_IIDS.DRS_ATRA_ORG_PRO_EX_OSI_MID", "U_PT_IIDS.DRS_ATRA_ORG_PRO_OSI14_M",
               "U_PT_PFR.DPP_UNIT_PRO_SAME_SAL_WM", "U_PT_PFR.DRS_DPP_DAY_PRO_SDALES_RATE_M"):
        ALLOW.add(f"{kk}|所属BI业务项")                                    # D3
    for kk in ("shop_ms_se.business_city_first_char", "shop_ms_se.sys_message_note",
               "mdm_db.coding_rule", "mdm_db.oth_http_url", "shop_ms_se.sys_special_deal_data"):
        ALLOW.add(f"{kk}|一句话业务场景")                                   # D4
        ALLOW.add(f"{kk}|仲裁依据")
    ALLOW.add("shop_ms_se.base_dict_list|仲裁依据")                         # D5
    for kk in ("mdm_db.asn_deal_pool", "mdm_db.asn_deal_pool_ok", "mdm_db.asn_deal_pool_ok_his",
               "mdm_db.asn_deal_pool_pro_attribute", "mdm_db.asn_deal_pool_pro_attribute_su",
               "mdm_db.oth_mq_message_track", "mdm_db.pro_barcode_sequence"):
        ALLOW.add(f"{kk}|排除理由(存档口径)")                               # D6：反值加「存档口径：」前缀（7/7）
    for kk in ("mdm_db.asn_deal_pool", "mdm_db.asn_deal_pool_ok", "mdm_db.asn_deal_pool_ok_his",
               "mdm_db.bill_pro_map_attr_update", "mdm_db.bill_yougou_brand_adjust", "mdm_db.coding_rule",
               "mdm_db.ecommerce_pro_category_attribute", "mdm_db.ecommerce_pro_category_attribute_value",
               "mdm_db.nc_managing_city", "mdm_db.nc_org_orgs", "mdm_db.org_tenant", "mdm_db.oth_brand_dept_rel",
               "mdm_db.oth_dingtalk_robot", "mdm_db.oth_http_brand_category_relation", "mdm_db.oth_http_brand_relation",
               "mdm_db.oth_http_url", "mdm_db.oth_mq_receive_sys_set", "mdm_db.oth_mq_track_model_set",
               "mdm_db.pro_ba_relation", "shop_ms_se.base_dict", "shop_ms_se.base_dict_list",
               "shop_ms_se.business_city_first_char", "shop_ms_se.engineeing_brand_image",
               "shop_ms_se.nc_managing_city", "shop_ms_se.nc_org_orgs", "shop_ms_se.org_organ_region",
               "shop_ms_se.sys_message_note", "shop_ms_se.sys_special_deal_data"):
        ALLOW.add(f"{kk}|非业务判定(R-A19)")                                # G2（ADJ-91）：反值 28/28 加「存档口径：」前缀
    def d23(rs):
        dc = diff_cells(pre, rs)
        return pre is not None and dc <= ALLOW   # G5：基线读取失败（pre=None）即 FAIL，禁空集放行
    def m23(rs):
        rs[0]["终裁处置"] = "NORMAL" if rs[0]["终裁处置"] != "NORMAL" else "T2"
    guarded("A23", "其余 diff 面＝0：对修复基线 d18ae0a（提交内容，G5 钉 commit 非现盘）逐格 diff 全落在修复白名单格（D3 4＋D4 10＋D5 1＋D6 前缀 7＋G2 前缀 28＝50）＋表头，白名单外＝0（判定面零漂移·正本判定值零改动）",
            d23, m23, lambda: f"{basenote} 白名单外diff={sorted(diff_cells(pre, rows) - ALLOW)} 全部diff共{len(diff_cells(pre, rows))}项={sorted(diff_cells(pre, rows))}",
            "注入：改终裁处置一格（白名单外）→范围锁返红")

    # A24 片号口径对账（D7/R-A51）：三片 (库,表) 并集=224、两两零重叠、片C=70
    def piece_keys(path):
        with open(path, encoding="utf-8-sig") as f:
            rd = csv.reader(f)
            hdr = next(rd)
            idb, itb = hdr.index("数据库名"), hdr.index("表英文名称")
            return {(x[idb], x[itb]) for x in rd}
    ka, kb = piece_keys(OUT_PA), piece_keys(OUT_PB)
    def d24(rs):
        u = ka | kb | {(r["数据库名"], r["表英文名称"]) for r in rs}
        return (len(u) == 224 and len({(r["数据库名"], r["表英文名称"]) for r in rs}) == 70
                and not (ka & kb) and not (ka & kc) and not (kb & kc))
    def m24(rs):
        rs.append(dict(rs[0], **{"数据库名": "mdm_db", "表英文名称": "伪新增表", "_key": "mdm_db.伪新增表"}))
    kc = {(r["数据库名"], r["表英文名称"]) for r in rows}
    union = ka | kb | kc
    guarded("A24", f"片号口径（R-A51：片号唯一真源=S0 分派表，S2 文件名片号=批次内序号）：片A={len(ka)}＋片B={len(kb)}＋片C={len(kc)}=224，两两交集=0，Σ={len(union)}",
            d24, m24, f"对照件=审计/S2_片C_片号口径对照.md 并集={len(union)} 224",
            "注入：片C 伪增一行→224 破防返红")

    # 自证件
    os.makedirs(os.path.dirname(OUT_AUDIT), exist_ok=True)
    fails = [c for c in checks if not c[2]]
    with open(OUT_AUDIT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言ID", "断言名", "结论", "实测", "注入反例与变异结果"])
        for cid, name, okv, det, injn in checks:
            w.writerow([cid, name, "PASS" if okv else "FAIL", det, injn])
    print(f"片C 70表×17列 → {OUT_CSV}")
    print(f"断言 {len(checks)} 项：PASS={len(checks)-len(fails)} FAIL={len(fails)} → {OUT_AUDIT}")
    for cid, name, okv, det, _ in checks:
        print(f"  {cid} {'PASS' if okv else 'FAIL'} {det}")
    if fails:
        sys.exit(1)
    print("全部断言PASS，产物生成完毕")


if __name__ == "__main__":
    main()
