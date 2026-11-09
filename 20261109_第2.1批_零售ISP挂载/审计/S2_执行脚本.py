#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 十列表画像 + R-A21 四分类（第2.1批·零售ISP·76表/3库/1,377字段行）

输入基线：commit 412d5fe（全部输入件该 commit blob 回读，禁读工作树旧版 S0）
依据：技能正本 05_技能底稿/skills/table-profile/SKILL.md（§1 十列/§2 BI/§3 场景句/§4 判定/§8 八条自校验）
      ＋ 自动裁定规则集.md §七 R-A34/R-A34b · §八 R-A35 · §九 R-A36
产出：产物/S2_表画像.csv（76 行 × 21 列）、审计/S2_族内观察_零售ISP.csv
用法：python3 S2_执行脚本.py            # 重出交付件（幂等）
      python3 S2_执行脚本.py --assert-only  # 只跑断言
"""
import csv, os, re, sys, json, subprocess, hashlib
from collections import OrderedDict, defaultdict, Counter

BASE = '412d5fe'
WORKTREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # 任务夹
ROOT = os.path.dirname(WORKTREE)                                          # 仓库根
OUT_CSV = os.path.join(WORKTREE, '产物', 'S2_表画像.csv')
AUD_DIR = os.path.join(WORKTREE, '审计')

COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
        '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
        '处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由', '分类器R-A21', '仲裁依据',
        '所属系统置信度', '所属系统证据', '字段数', '终裁处置', '备注']

# ---------------------------------------------------------------- 输入读取
def read_baseline_blob(rel):
    """按基线 commit 读 blob（禁读工作树：工作树 S0 五件为旧版中态，见派发单 §五）"""
    r = subprocess.run(['git', '-C', ROOT, 'cat-file', 'blob', f'{BASE}:{rel}'],
                       capture_output=True, text=True, encoding='utf-8-sig')
    if r.returncode != 0:
        raise SystemExit(f'blob 读取失败 {BASE}:{rel}: {r.stderr}')
    return r.stdout

def load_inputs():
    flds = list(csv.DictReader(read_baseline_blob(
        '20261109_第2.1批_零售ISP挂载/产物/S1_注释补全.csv').splitlines()))
    tab_level = list(csv.DictReader(read_baseline_blob(
        '20261109_第2.1批_零售ISP挂载/产物/S1_表级中文名_76行.csv').splitlines()))
    syslist = list(csv.DictReader(read_baseline_blob(
        '20261109_第2.1批_零售ISP挂载/产物/S0_系统清单_零售ISP.csv').splitlines()))
    return flds, tab_level, syslist

# ---------------------------------------------------------------- 分类器
# R-A21 机械四分类（表名/中文名词面，仅候选，须字段形态复核——skill §4.2）
EXCLUDE_PATS = [
    (r'(日志|在线历史|_history$|history_)', 'TECH-日志'),
    (r'(临时|备份表|迁移表|stop_capture|(^|_)tmp(_|\d|$)|temp_)', 'AUX-临时/迁移'),
    (r'(sequence|序列号表|序列表)$|(^|_)sequence(_|$)', 'TECH-序列'),
    (r'(附件表|_file$|file_info)', 'AUX-附件'),
    (r'(中间表|_mid$)', 'AUX-中间表'),
]
REPORT_EN = re.compile(r'((^|_)(STA|SNAP|FACT|RP|REPORT|BI)(_|$)|汇总|日结|简报|^RP_|^BI_)', re.I)
REPORT_CN = re.compile(r'(报表|统计|汇总|快照|简报|日结|月结|底稿|利润表|资产负债表|现金流量表|损益表|余额表)')
RULE_EN = re.compile(r'(VALUE_CONF|DICT|PARAM|RULE|^SYS_|MODULE_|FMDM|RSV|_conf$|_confg$)', re.I)
RULE_CN = re.compile(r'(配置|字典|参数|规则|设置|权限|角色|菜单)')

def r_a21(cn, en):
    name = f'{cn or ""} {en or ""}'
    for pat, why in EXCLUDE_PATS:
        if re.search(pat, name, re.I):
            return 'EXCLUDE', why
    if REPORT_EN.search(str(en or '')) or REPORT_CN.search(str(cn or '')):
        return 'T1', '报告数据'
    if RULE_EN.search(str(en or '')) or RULE_CN.search(str(cn or '')):
        return 'T2', '规则/配置数据'
    return 'NORMAL', '业务事实/主数据'

# R-A19 文本判据四层（字段形态，命中即止）
NOTICE = re.compile(r'(公告|通知|消息|message|announcement)', re.I)
TXT_L3 = re.compile(r'(内容|正文|问题|意见|诉求|标题)')
TXT_L3_EXCL = re.compile(r'(备注|说明)')
TXT_L2_CN = re.compile(r'(名称|编码|标题)')
TXT_L2_EXCL = re.compile(r'(备注|说明)')

def r_a19(cn, en, fields_cn):
    name = f'{cn or ""} {en or ""}'
    if NOTICE.search(name):
        return '非业务表', 'L1-系统通知类'
    n2 = sum(1 for f in fields_cn if TXT_L2_CN.search(f or '') and not TXT_L2_EXCL.search(f or ''))
    if n2 >= 3:
        return '业务表', 'L2-受控标识≥3'
    n3 = sum(1 for f in fields_cn if TXT_L3.search(f or '') and not TXT_L3_EXCL.search(f or ''))
    if n3 >= 1:
        return '业务表', 'L3-自由长文≥1'
    return '非业务表', 'L4-其余'

# ---------------------------------------------------------------- 逐表判定（字段形态证据）
# 键=表英文名；值=(功能模块, 功能模块证据, BI业务项, 表的作用, 一句话业务场景, 是否非业务表, 终裁处置, 判定证据)
D = OrderedDict()

def add(name, module, module_ev, bi, purpose, scene, nonbiz, final, basis, excl=None):
    D[name] = dict(module=module, module_ev=module_ev, bi=bi, purpose=purpose, scene=scene,
                   nonbiz=nonbiz, final=final, basis=basis, excl=excl)

INV = '库存共享管理'

# 在册《商品系统部业务目录表画像_v2终版_20261103》「表画像591」同名表锚点（5 表名，跨 3 库 15 张物理表）
# 用途：BI 业务项与功能模块对齐在册锚点（技能 §2.6 命名锚点）；所属系统不套用（两源数据源部门不同，见 S0 系统清单代决）
REGISTER = {
 'ic_assign_occupied': '｜〔在册锚点〕表画像591 同行 BI=分配池库存预占、模块=库存共享管理-库存预占（在册库 retail_iis），本行 BI/模块与之逐字对齐，仅所属系统按 S0 数据源别名承接',
 'ic_channel_info': '｜〔在册锚点〕表画像591 同行 BI=渠道档案（三级渠道树）、模块=渠道管理-渠道档案，本行逐字对齐',
 'ic_channel_lock': '｜〔在册锚点〕表画像591 同行 BI=库存锁库分配（渠道锁库）、模块=库存共享管理-锁库分配，本行逐字对齐',
 'ic_presale_channel_lock': '｜〔在册锚点〕表画像591 同行 BI=库存锁库分配（预售渠道锁库）、模块=库存共享管理-锁库分配，本行逐字对齐',
 'ic_presale_lock': '｜〔在册锚点〕表画像591 同行 BI=库存锁库分配（预售锁库核销）、模块=库存共享管理-锁库分配，本行逐字对齐',
}

ADD_ = '字段含 assign_pool_no/occupied_qty 预占度量，S0 语境词表#7 ASSIGN＋#9 POOL＝分配池编码、#19 OCCUPIED＝预占'
LOCK = '字段 channel_no＋original_lock_qty/remain_lock_qty 原始/剩余锁库量，S0 语境词表#2 LOCK＝锁库、#1 CHANNEL＝渠道'
PRE = '字段 verify_lock_qty/verify_lend_qty 已核销预售锁库量＋借用核销量，S0 语境词表#20 PRESALE＝预售、#2 LOCK＝锁库'
MOD_INV = '库存共享管理-'

add('ic_presale_lock_book', MOD_INV + '锁库分配', PRE + '；S0_L1L2建议 在册同族功能模块「库存共享管理-库存预占／锁库分配」直证',
    # MUL-169 必改②：模块值原「预售锁库」与同族 3 表（ic_presale_channel_lock/ic_presale_lock/ic_presale_channel_lock_book
    # 均为「库存共享管理-锁库分配」）及在册 591 行531/行534 模块锚矛盾 → 归族取「锁库分配」（591 行号证据见 S2_断言校验.py A13）
    '库存锁库分配（预售锁库核销流水）',
    '按预售单据记录渠道、分配池、品牌、商品与尺码维度的请求数量、已核销预售锁库量、借用核销量及相关单号与订单信息，并留存分库标识与操作审计字段。',
    '库管员在预售锁库核销场景下按预售单据登记渠道与分配池维度的商品预售锁库量、已核销预售锁库量与借用核销量，用于预售库存占用与释放的对账追踪。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：单据号＋锁库量/核销量度量，§4.2「含数量/状态流转」）')

add('ic_presale_channel_lock', MOD_INV + '锁库分配', PRE + '；字段 deliver_date 预计发货时间、task_no 重锁任务单号',
    '库存锁库分配（预售渠道锁库）',
    '按渠道与分配池记录商品规格的原始锁库量、剩余锁库量、预计发货时间与重锁任务单号，无单据号维度。',
    '库管员在预售分配池锁库场景下按渠道与分配池维护商品的原始锁库量、剩余锁库量与预计发货时间，用于预售订单可售量的控制与重锁任务核对。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：原始/剩余锁库量余额度量）')

add('ic_assign_occupied', MOD_INV + '库存预占', ADD_,
    '分配池库存预占',
    '按分配池、品牌与商品规格记录当前预占库存量，含分库标识与操作审计字段，无单据号与数量变动方向。',
    '库管员在分配池预占场景下按分配池与商品规格记录预占库存量，用于派单前的库存预占与可分配量核算。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：occupied_qty 预占度量＋商品实体键）')

add('ic_sharing_ratio_brand', MOD_INV + '共享比例配置', '字段 sharing_ratio 库存共享比例%＋safety_stock 安全库存＋brand_no/years/purchase_season 业务维度，S0 语境词表#21 SHARING＝共享、#17 RATIO＝比例、#6 BRAND＝品牌',
    '库存共享比例（按品牌年份季节）',
    '按分配池、品牌、年份与季节配置库存共享比例与安全库存，并以比例类型区分基础比例与特殊比例。',
    '商品主管在库存共享策略维护场景下按分配池、品牌、年份与季节设定共享比例与安全库存，用于跨渠道库存共享额度的计算与调整。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（§4.3#1 承载实质业务参数一侧：比例%、安全库存＋品牌/年份/季节业务维度，非纯技术参数或版式配置）')

add('ic_sharing_ratio_brand_his', MOD_INV + '共享比例配置', '字段集与主表 ic_sharing_ratio_brand 逐字全等（17/17，diff 0）；S0 语境词表#22 HIS＝历史副本',
    '无（技术实现表）',
    '主表品牌年份季节共享比例的历史时点副本，字段集与主表逐字全等（17/17），无独有字段与独立业务承载。',
    '系统自动在共享比例变更归档场景下按变更前取值留存品牌年份季节比例副本，用于共享比例历史版本的追溯与口径复核。',
    '是', 'EXCLUDE', 'R-A35 A1：命中归档/备份/快照族（_his）且与同库在册主表字段全等（17/17，diff 0）→ EXCLUDE 前置；R-A34a 保守取业务不适用；R-A21b 同向（是⟹EXCLUDE）',
    excl='AUX-备份/快照/N')

add('ic_item_match_20240319', '商品主数据-商品转换对照', '表名词根 MATCH（S0 语境词表#24 匹配）＋表名日期后缀 _20240319（#30 快照日期后缀）；字段为百丽条码/零售品牌/完整商品分类/款式季节等商品主数据映射',
    '商品转换对照（百丽-大拇指）',
    '百丽商品与大拇指商品编码及品类、品牌、尺码、季节等名称映射关系的时点副本，较同库主表 ic_item_match 缺 sync_timestamp 一个字段（30 vs 31）。',
    '系统自动在商品转换关系时点留存场景下按 2024-03-19 时点落库转换关系副本（较主表缺同步时间戳字段），用于转换关系的历史时点比对。',
    '否', 'NORMAL', 'R-A35 A2：命中快照族但字段集与主表不全等（diff=1，缺 sync_timestamp）→ 不适用 A1，回落 R-A21→R-A19→R-A34 常规仲裁 = NORMAL（业务表：商品主数据映射，§4.3#5 业务维度字典）')

add('ic_item_match', '商品主数据-商品转换对照', '字段 inside_code 百丽条码/retail_brand_no 零售品牌编码/cat_structname 分类结构/struct_cat_name 完整商品分类名称，S0 语境词表#24 MATCH＝匹配、#3 ITEM＝商品',
    '商品转换对照（百丽-大拇指）',
    '百丽商品与大拇指商品的编码对照及品牌、品类、尺码、季节、款号、规格等名称映射，含当季新品标识与删除标记。',
    '商品数据管理员在大拇指渠道商品对接场景下建立百丽商品与大拇指商品的编码对照及品类、品牌、尺码等名称映射，用于跨系统商品识别与库存共享取数。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：商品主数据映射，§4.3#5 业务维度字典有百丽 L3 收录先例）')

add('ic_channel_lock_his', MOD_INV + '锁库分配', LOCK + '；字段集与主表 ic_channel_lock 逐字全等（26/26，diff 0）',
    '无（技术实现表）',
    '主表渠道锁库库存的时点副本，字段集与主表逐字全等（26/26），无独有字段与独立业务承载。',
    '系统自动在渠道锁库余额归档场景下按锁库时点留存与主表同结构的余额副本，用于渠道锁库余额的历史时点回溯与差异核查。',
    '是', 'EXCLUDE', 'R-A35 A1：命中归档/备份/快照族（_his）且与同库在册主表字段全等（26/26，diff 0）→ EXCLUDE 前置；R-A34a 保守取业务不适用；R-A21b 同向（是⟹EXCLUDE）',
    excl='AUX-备份/快照/N')

add('ic_channel_info', '渠道管理-渠道档案', '字段 channel_no/channel_name/level 三级/ parent_no 父子关系/channel_type 线上线下，S0 语境词表#1 CHANNEL＝渠道（字段名频次 94、表名频次 30）',
    '渠道档案（三级渠道树）',
    '渠道编码、名称、三级层级、父子关系、线上线下类型及库存计算是否排除保护因素的渠道主数据档案。',
    '电商运营专员在渠道档案维护场景下登记渠道编码、名称、三级层级与父子关系及线上线下类型，用于渠道主数据统一与库存分配口径绑定。',
    '否', 'NORMAL', 'R-A34 RC2（R-A19 仅信号不裁决）：R-A19 判非业务表，R-A21=NORMAL，按 RC2 取 NORMAL；业务性另由字段形态支撑（业务维度主数据：渠道档案，含层级/类型等可分析维度，§4.3#5）')

add('ic_cooperate_code_priority', '渠道管理-合作编码优先级', '字段 seq 库存使用顺序＋status 启停＋cooperate_code 合作编码（S0 语境词表#16 COOPERATE＝合作编码），零度量',
    '无（技术实现表）',
    '按渠道与合作编码配置库存使用顺序及启停状态的优先级规则表，除顺序与状态外无数量、金额等业务度量。',
    '库存管理员在渠道合作编码优先级配置场景下按渠道与合作编码设置库存使用顺序及启停状态，用于多合作编码并行时的库存扣减排序。',
    '是', 'T2', 'R-A21 机械分类器按表名未命中配置词（NORMAL）；字段形态为 channel_no＋cooperate_code 双键＋seq 顺序＋status，零度量（§4.2「code+seq+status 无业务度量」）→ 判非业务表，R-A34b 二次归一改判 T2（规则配置挂靠）；R-A21b 同向（是⟹T2）')

add('ic_presale_lock', MOD_INV + '锁库分配', PRE + '；无单据号字段，仅有渠道/分配池/商品维度',
    '库存锁库分配（预售锁库核销）',
    '按渠道、分配池、品牌与商品规格记录已核销预售锁库量与核销借用数量，无单据号与变动方向字段。',
    '库管员在预售余量对账场景下按渠道与分配池汇总商品的已核销预售锁库量与核销借用数量，用于预售可释放量的判定。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：核销锁库量与借用核销量度量）')

add('ic_channel_lock', MOD_INV + '锁库分配', LOCK + '；字段 used_reserve_qty 使用预留库存、un_lock 解锁标识、relate_flag 库存细分标识',
    '库存锁库分配（渠道锁库）',
    '按渠道、分配池、品牌与商品规格记录原始锁库量、剩余锁库量、使用预留库存及解锁标识、合作编码、延续款标识等锁库状态。',
    '库管员在渠道锁库余额维护场景下按渠道与分配池更新商品的原始锁库量、剩余锁库量与预留库存使用量，用于渠道可售库存的占用控制与解锁重锁处理。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：锁库余额度量＋解锁状态流转）')

add('ic_presale_channel_lock_book', MOD_INV + '锁库分配', '字段 lock_type 1-补锁/2-重锁/3-解锁/4-预占使用＋lock_offset/remain_lock_offset 变动量＋operate_version_no 幂等任务号',
    '库存锁库分配（预售渠道锁库流水）',
    '按锁库任务单号记录预售分配池渠道锁库的原始锁库量与剩余锁库量及其变化量、锁库类型（补锁/重锁/解锁/预占使用）与全量增量同步标识。',
    '库管员在预售锁库变动记录场景下按单据落库补锁、重锁、解锁与预占使用引起的锁库量与剩余量变化，用于预售锁库变动的事后追溯与幂等校验。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：变动量度量＋锁库类型状态流转＋幂等任务号）')

add('ic_assign_occupied_dispatch', MOD_INV + '库存预占', ADD_ + '；与 ic_assign_occupied 同构（13/13），区分于派单环节',
    '分配池库存预占（派单环节）',
    '按分配池、品牌与商品规格记录派单环节的预占库存量，字段集与分配池预占库存表一致（13/13），按业务环节分列。',
    '库管员在派单预占场景下按分配池与商品规格登记派单环节的预占库存量，用于派单占用与释放的逐单核对。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：occupied_qty 预占度量，与分配池预占表按业务环节区分）')

add('ic_channel_lock_book', MOD_INV + '锁库分配', '字段 bill_no 预占单号＋lock_offset/used_reserve_offset 变动量＋lock_type 补锁/重锁/解锁＋seq 事务内执行顺序',
    '库存锁库分配（渠道锁库流水）',
    '按预占单号记录渠道锁库的原始锁库量、剩余锁库量、预留库存及其变化量、锁库类型与事务内执行顺序、合作编码。',
    '库管员在渠道锁库变动记录场景下按预占单号记录锁库量、剩余锁库量与预留库存的变化量，用于渠道锁库变动的事后追溯与任务幂等校验。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：单据号＋变动量度量＋锁库类型状态流转）')

add('ic_channel_group_head', MOD_INV + '分组锁库设置', '字段 channel_group_no 店铺组编号/名称/status 启停，S0 语境词表#11 GROUP＝店铺组（21 字段 100% 命中）；零度量',
    '无（技术实现表）',
    '店铺组编号、名称与启停状态的设置表头，除组标识与状态外无任何数量、金额等业务度量。',
    '电商运营专员在分组锁库设置场景下登记店铺组编号、名称与启停状态，用于按店铺组批量下发锁库规则。',
    '是', 'T2', 'R-A21=设置→T2 与 R-A19 一致；字段形态 code+name+status 零度量（§4.2「code+name+sort 无业务语义」、§4.1 设置表）→ 非业务表→T2 规则配置挂靠')

add('ic_channel_group_info', MOD_INV + '分组锁库设置', '字段仅 channel_group_no＋channel_no＋channel_name 三键（渠道名称冗余），零度量',
    '无（技术实现表）',
    '店铺组与渠道的成员对应关系，仅店铺组编号、渠道编码与渠道名称三键加审计字段，零业务度量。',
    '电商运营专员在店铺组维护场景下将渠道逐个挂接到店铺组并核对渠道名称，用于分组锁库规则的成员范围生效。',
    '是', 'T2', 'R-A21=设置→T2；字段形态 2 外键＋冗余名称、零度量（§4.2「仅 2-3 个外键无度量→关系表」）→ 非业务表→T2 关联配置挂靠')

add('ic_channel_lock_book_his', MOD_INV + '锁库分配', '字段集与主表 ic_channel_lock_book 逐字全等（34/34，diff 0）',
    '无（技术实现表）',
    '主表渠道锁库流水的时点副本，字段集与主表逐字全等（34/34），无独有字段与独立业务承载。',
    '系统自动在渠道锁库流水归档场景下按批次留存与主表同结构的流水副本，用于锁库流水历史时点留存与对账。',
    '是', 'EXCLUDE', 'R-A35 A1：命中归档/备份/快照族（_his）且与同库在册主表字段全等（34/34，diff 0）→ EXCLUDE 前置；R-A34a 保守取业务不适用；R-A21b 同向（是⟹EXCLUDE）',
    excl='AUX-备份/快照/N')

add('ic_merchant_assign_pool_rel', MOD_INV + '分配池管理', '字段 merchant_code 商家编码＋assign_pool_no 分配池＋organ_type_no 所属本部四键、零度量（§4.3#2 仅 ID 对 ID）',
    '无（技术实现表）',
    '商家编码、转换项目、分配池编码与所属本部的对应关系（关系型配置表），仅实体键与审计字段，零业务度量。',
    '库存管理员在商家分配池绑定场景下按商家编码登记其可用的分配池及所属本部，用于商家可分配库存范围的路由限定。',
    '是', 'T2', 'R-A21 机械分类器按表名未命中配置词（NORMAL）；字段形态为四键零度量的关系型配置表（§4.3#2 仅 ID 对 ID、§4.2 仅 2-3 个外键无度量→关系表）→ 判非业务表，R-A34b 二次归一改判 T2（关系型配置挂靠）；R-A21b 同向（是⟹T2）')

add('internet_jfmall_sku', '商品主数据-积分商城商品', '字段 sku_no 商品规格＋interface_platform 来源接口平台，S0 语境词表#26 INTERNET/#27 JFMALL＝积分商城；仅 5 字段（§5 陷阱6 单字段小表按实有字段最小语义判）',
    '积分商城商品范围（可兑换SKU）',
    '积分商城可兑换商品的 SKU 清单及来源接口平台，仅 5 个字段，无数量、金额等度量。',
    '电商运营专员在积分商城选品上架场景下将可兑换商品 SKU 与来源接口平台写入全量商品清单，用于积分商城商品范围的管控与来源核对。',
    '否', 'NORMAL', 'R-A34 RC2（R-A19 仅信号不裁决）：R-A19 判非业务表，R-A21=NORMAL，按 RC2 取 NORMAL；业务性另由字段形态支撑（含商品实体键 sku_no＋来源维度 interface_platform，§4.3#2「含业务实体字段」；按 §5 陷阱6 小表最小语义判，不脑补库存/价格等不存在的字段）')

add('ic_reserve_book', MOD_INV + '预留锁库', '字段 qty 计划分配量/actual_qty 已分配数量/used_qty 已使用数量＋三种 offset 变化量＋acc_type 覆盖/增加/减去，S0 语境词表#12 RESERVE＝预留',
    '渠道预留分配（计划/已分配/已使用）',
    '按渠道组与分配池记录计划分配量、已分配数量、已使用数量及其变化量、锁库类型（含分配锁补仓/重锁/解锁）与数量调整方式。',
    '库管员在渠道预留分配场景下按渠道组与分配池记录计划分配量、已分配数量与已使用数量的变化值，用于预留库存的分摊与使用进度跟踪。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（业务事实：三组数量度量＋offset 变动量＋状态流转）')

add('ic_reserve_group_head', MOD_INV + '预留锁库', '字段 channel_group_no＋assign_pool_no＋status，较分组锁库设置表头多绑定分配池',
    '无（技术实现表）',
    '预留锁库设置的店铺组表头，含店铺组编号、名称、绑定的分配池与启停状态，零业务度量。',
    '电商运营专员在预留锁库设置场景下登记店铺组编号、名称、绑定分配池与启停状态，用于按店铺组限定预留库存的适用范围。',
    '是', 'T2', 'R-A21=设置→T2 与 R-A19 一致；字段形态 code+name+pool+status 零度量（§4.1 设置表、§4.2 code+name 无业务度量）→ 非业务表→T2 规则配置挂靠')

add('ic_reserve_group_info', MOD_INV + '预留锁库', '字段仅 channel_group_no＋channel_no＋channel_name 三键，与分组锁库设置表同构（8/8）',
    '无（技术实现表）',
    '预留店铺组与渠道的成员对应关系，仅店铺组编号、渠道编码与渠道名称三键加审计字段，零业务度量。',
    '电商运营专员在预留店铺组维护场景下将渠道逐个挂接到预留店铺组并核对渠道名称，用于预留规则的成员范围生效。',
    '是', 'T2', 'R-A21/R-A19 一致（设置表）；字段形态 2 外键＋冗余名称、零度量（§4.2 关系表）→ 非业务表→T2 关联配置挂靠')

add('ic_reserve_mgt_item', MOD_INV + '预留锁库', '字段 assign_pool_no＋brand_no＋item_no＋sku_no＋bar_code 商品实体键，零数量度量但含完整商品规格（§4.3#2 含业务实体字段）',
    '赠品管控商品清单',
    '按分配池、品牌与商品规格登记受赠品管控的商品清单及条码，含分库标识与审计字段。',
    '库管员在赠品管控维护场景下按分配池与商品登记受控商品及其条码规格，用于赠品发放范围的拦截与核销校验。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（管控清单承载商品/品牌实体键，§4.3#2「含业务实体字段→业务表」；可分析受控商品数）')

add('org_operate_organ', '组织管理-运营组织架构', '字段 organ_level 1 经营组织/2 地区/3 管理分区＋parent_no 上级＋organ_path 路径＋zone_no/managing_city_no，S0 语境词表#13 OPERATE＝运营组织、#15 ORGAN＝运营组织',
    '运营组织架构（三级层级）',
    '经营组织、地区、管理分区三级运营组织架构的编码、名称、上级路径、级别、状态与所属租户，含已作废的排序字段。',
    '系统管理员在运营组织架构维护场景下登记经营组织、地区与管理分区的层级与上下级路径，用于库存分配与锁库口径的组织归属绑定。',
    '否', 'NORMAL', 'R-A21/R-A19 一致（组织主数据：组织树实体，§4.3#4「组织主数据判业务表」）')

add('ic_channel_group_change', '渠道管理-店铺组变更', '字段 change_type 1=加入组/0=移出组＋channel_group_no＋channel_no；表中文名含「增量通知」，R-A19 命中 L1 系统通知类',
    '店铺组成员变更（增删事件）',
    '按变更事件记录店铺组成员加入或移出（change_type）的店铺组编号、渠道编码与名称，用于向 BMS 增量通知。',
    '系统自动在店铺组成员变更通知场景下按增删事件落库加入或移出记录，用于向 BMS 增量同步店铺组成员变化。',
    '否', 'NORMAL', 'R-A19 层位 L1-系统通知类仅字面命中「通知」，字段形态为成员变更事件（change_type 加入/移出＋组成员双键），属业务变更事实而非系统通知投递记录；R-A34 RC2（R-A19 仅信号不裁决）→ NORMAL')

# BI 业务项独立取证（禁表名自证：证据只引字段语义／同族交叉／S0 语境词根／所属系统）
BI_EV = {
 'ic_presale_lock_book': '字段 verify_lock_qty/verify_lend_qty（已核销预售锁库量/核销借用数量）＋bill_no 单据编码＋qty 请求/核销数量 →「核销」为业务信息单元；同族交叉：与 ic_presale_lock（余量表）以「核算对象=核销」区分',
 'ic_presale_channel_lock': '字段 original_lock_qty/remain_lock_qty（原始/剩余锁库量）＋deliver_date 预计发货时间＋task_no 重锁任务单号 →「额度」单元；与 _book 流水表以「单据/流水 vs 余额」区分',
 'ic_assign_occupied': '字段 occupied_qty（预占库存）单一度量＋assign_pool_no/brand_no/item_no/sku_no 实体键 →「预占量」单元；同族交叉：ic_assign_occupied_dispatch 字段全同（13/13），以环境词 dispatch 区分环节',
 'ic_sharing_ratio_brand': '字段 sharing_ratio 库存共享比例%＋safety_stock 安全库存＋ratio_type 基础/特殊比例 →「共享比例」单元；业务维度 brand_no/years/purchase_season 为配置键',
 'ic_sharing_ratio_brand_his': '专有判定：字段集与主表逐字全等（17/17，diff 0），零独有字段 → 无独立业务承载，BI 按 §2.7 互斥硬规则填「无（技术实现表）」',
 'ic_item_match_20240319': '字段 inside_code 百丽条码/commodity_id 商品编码ID/spec_no 规格编码 →「商品转换对照」单元；同族交叉：较 ic_item_match 全字段仅缺 sync_timestamp（无独有字段）＝主表子集，故同根名',
 'ic_item_match': '字段 inside_code 百丽条码＋retail_brand_no 零售品牌编码＋cat_structname 分类结构＋style_no 款号＋spec_no 规格编码 → 两套商品编码的对照关系，「对照」单元',
 'ic_channel_lock_his': '专有判定：字段集与主表逐字全等（26/26，diff 0），零独有字段 → 无独立业务承载，BI 按 §2.7 互斥硬规则填「无（技术实现表）」',
 'ic_channel_info': '字段 channel_no/channel_name/level 三级/parent_no/channel_type 线上线下 →「渠道档案」主数据单元；S0 语境词表#1 CHANNEL 字段名频次 94（73 个中文名含「渠道」，77.7%）',
 'ic_cooperate_code_priority': '字段 seq（库存使用顺序）＋status（0启用/1禁用）＋cooperate_code → 零度量、以顺序＋状态为唯一内容 → 无业务信息单元，按 §2.7 填「无（技术实现表）」',
 'ic_presale_lock': '字段 verify_lock_qty/verify_lend_qty 核销量、无单据号 →「核销余量」单元；同族交叉：与 ic_presale_lock_book 以「无 bill_no」区分流水/余量',
 'ic_channel_lock': '字段 original_lock_qty/remain_lock_qty/used_reserve_qty 三余量＋un_lock 解锁标识 →「额度余额」单元；同族交叉：与 ic_channel_lock_book 以「无 bill_no、无 offset 变动量」区分',
 'ic_presale_channel_lock_book': '字段 lock_type（补锁/重锁/解锁/预占使用）＋lock_offset/remain_lock_offset 变动量＋operate_version_no 幂等任务号 →「变动流水」单元',
 'ic_assign_occupied_dispatch': '字段与 ic_assign_occupied 全同（13/13），仅表名环境词 dispatch（派单）不同 → 同根名「分配池预占量」加括注区分环节',
 'ic_channel_lock_book': '字段 bill_no（预占单号）＋lock_offset/used_reserve_offset 变动量＋lock_type →「变动流水」单元；同族交叉：较 ic_channel_lock 多 bill_no/offset/seq',
 'ic_channel_group_head': '字段仅 channel_group_no/name/status，零度量 → 无业务信息单元，按 §2.7 填「无（技术实现表）」；S0 语境词表#11 GROUP 字段中文名 100% 命中「店铺组」',
 'ic_channel_group_info': '字段仅 channel_group_no＋channel_no＋channel_name（冗余），零度量 → 组成员对应关系无独立业务信息单元，按 §2.7 填「无（技术实现表）」',
 'ic_channel_lock_book_his': '专有判定：字段集与主表逐字全等（34/34，diff 0），零独有字段 → 无独立业务承载，BI 按 §2.7 互斥硬规则填「无（技术实现表）」',
 'ic_merchant_assign_pool_rel': '字段 merchant_code/transfer_element/assign_pool_no/organ_type_no 四键零度量 → 关系型配置无独立业务信息单元，按 §2.7 填「无（技术实现表）」',
 'internet_jfmall_sku': '字段 sku_no（skuNO）＋interface_platform（来源接口平台）→「积分商城商品范围」单元；S0 语境词表#26 INTERNET/#27 JFMALL 表名词根，字段层零度量',
 'ic_reserve_book': '字段 qty 计划分配量/actual_qty 已分配/used_qty 已使用＋三类 offset＋acc_type（覆盖/增加/减去）→「预留分配流水」单元',
 'ic_reserve_group_head': '字段仅 channel_group_no/name/assign_pool_no/status，零度量 → 无业务信息单元，按 §2.7 填「无（技术实现表）」',
 'ic_reserve_group_info': '字段仅 channel_group_no＋channel_no＋channel_name，与 ic_channel_group_info 同构（8/8）零度量 → 无业务信息单元，按 §2.7 填「无（技术实现表）」',
 'ic_reserve_mgt_item': '字段 assign_pool_no/brand_no/item_no/sku_no/bar_code 商品实体键 →「赠品管控商品清单」单元；零数量度量但承载管控范围实体（§4.3#2）',
 'org_operate_organ': '字段 organ_level 1/2/3＋parent_no＋organ_path＋zone_no/managing_city_no →「组织架构层级」主数据单元',
 'ic_channel_group_change': '字段 change_type（1=加入组/0=移出组）→「成员变更」事件单元；与 _head/_info 设置表以「有无变更事件」区分',
}

# F3 4 组重名表（表中文名同值）：场景须按字段语义区分，无法靠表名区分
DUP_GROUP = {
 'ic_channel_lock': '｜〔F3 重名组〕「渠道锁库库存」= ic_channel_lock（实时余额，字段含 un_lock/task_no/used_reserve_qty）与 ic_channel_lock_his（时点副本，零独有字段）两表中文名同值；本行场景按「实时更新余额」区分，非仅换表名',
 'ic_channel_lock_his': '｜〔F3 重名组〕「渠道锁库库存」= ic_channel_lock（实时余额）与 ic_channel_lock_his（时点副本）两表中文名同值；本行场景按「时点留存副本」区分，非仅换表名',
 'ic_channel_lock_book': '｜〔F3 重名组〕「渠道锁库流水」= ic_channel_lock_book（bill_no 预占单号＋变动量）与 ic_channel_lock_book_his（时点副本）两表中文名同值；本行场景按「按单号记录变动」区分',
 'ic_channel_lock_book_his': '｜〔F3 重名组〕「渠道锁库流水」= ic_channel_lock_book（bill_no 预占单号）与 ic_channel_lock_book_his（时点副本）两表中文名同值；本行场景按「按批次留存副本」区分',
 'ic_sharing_ratio_brand': '｜〔F3 重名组〕「品牌年份季节共享比例」= ic_sharing_ratio_brand（可维护比例配置）与 ic_sharing_ratio_brand_his（时点副本）两表中文名同值；本行场景按「设定比例与安全库存」区分',
 'ic_sharing_ratio_brand_his': '｜〔F3 重名组〕「品牌年份季节共享比例」= ic_sharing_ratio_brand（可维护配置）与 ic_sharing_ratio_brand_his（时点副本）两表中文名同值；本行场景按「按变更前取值留存」区分',
 'ic_item_match': '｜〔F3 重名组〕「大拇指商品转换表」= ic_item_match（31 字段，含 sync_timestamp）与 ic_item_match_20240319（30 字段，主表子集）两表中文名同值；本行场景按「建立映射」区分',
 'ic_item_match_20240319': '｜〔F3 重名组〕「大拇指商品转换表」= ic_item_match（31 字段）与 ic_item_match_20240319（30 字段，缺 sync_timestamp）两表中文名同值；本行场景按「时点留存副本」区分',
}

# ---------------------------------------------------------------- 构建
def field_cn(r):
    return (r.get('字段中名') or '').strip()

def build():
    flds, tab_level, syslist = load_inputs()
    tbl = OrderedDict()
    for r in flds:
        tbl.setdefault((r['数据库名'], r['表名']), []).append(r)

    db2sys = {}
    for s in syslist:
        for db in s['数据库名'].split('；'):
            db2sys[db.strip()] = s

    rows, missing = [], []
    for (db, t), fl in tbl.items():
        if t not in D:
            missing.append((db, t))
            continue
        d = D[t]
        cn = fl[0]['表中文名']
        ds = fl[0]['数据源名称']
        s = db2sys[db]
        a21, why21 = r_a21(cn, t)
        a19, layer = r_a19(cn, t, [field_cn(x) for x in fl])
        conf = s['系统名置信度']
        ev = s['系统名证据']
        evid = ('S0_系统清单原样承接（数据源别名）｜同族在册名派生：本批 5 个表名与在册《商品系统部业务目录表画像_v2终版》'
                '「表画像591」逐字同名（ic_assign_occupied/ic_channel_info/ic_channel_lock/ic_presale_channel_lock/ic_presale_lock），'
                '在册所属系统＝零售IIS系统（在册库 retail_iis／数据源 dct_电商系统部_10_250_81_101_p3306_retail_iis）；'
                'K05《数据库L1L2建议》63 库中 retail_isp_sub_db* 零命中，同族库 retail_iis 行建议 L1=零售／L2=业务中心；'
                '〔代决·ADJ 待补号〕本组系统名取数据源别名，未直接套用同族在册名「零售IIS系统」——两源数据源部门不同'
                '（在册 dct_电商系统部…retail_iis／本批 业务中台部_10_250_21_*），是否同一系统的主备/分片镜像须给判定依据；'
                '按「引用在册名保真不回溯」纪律不越权改写')
        if d['excl']:
            main = {'ic_channel_lock_his': 'ic_channel_lock',
                    'ic_channel_lock_book_his': 'ic_channel_lock_book',
                    'ic_sharing_ratio_brand_his': 'ic_sharing_ratio_brand'}[t]
            n = len({x['字段英文名'] for x in fl})
            excl = (f'{d["excl"]}：与在册主表 {db}.{main} 字段全等（{n}/{n}，diff 0），零独立业务承载；'
                    f'主表在册，排除不影响业务语义取证')
        else:
            excl = '（不适用·正常挂载）' if d['final'] == 'NORMAL' else '（不适用·T2 挂靠）'
        note = ('〔功能模块证据〕' + d['module_ev'] + ' ｜〔BI取证〕' + BI_EV[t] +
                ' ｜〔代决·ADJ 待补号〕所属系统＝数据源别名原样承接，未套用同族在册名「零售IIS系统」（S0_系统清单口径）；'
                'L1/L2 不入画像列（库级归属唯一出口在 S0_L1L2建议）')
        if t in REGISTER:
            note += REGISTER[t]
        if t.endswith('_his'):
            note += '｜R-A35 A1 族内观察：与主表字段集逐字全等，diff 0'
        if t == 'ic_item_match_20240319':
            note += '｜R-A35 A2 族内观察：较主表 ic_item_match 缺 sync_timestamp（31→30，diff=1）'
        if t in DUP_GROUP:
            note += DUP_GROUP[t]
        rows.append(OrderedDict([
            ('表英文名称', t), ('表中文名称', cn), ('所属系统', s['所属系统']),
            ('所属系统的功能模块', d['module']), ('所属BI业务项', d['bi']), ('表的作用', d['purpose']),
            ('一句话业务场景', d['scene']), ('是否非业务表', d['nonbiz']), ('数据库名', db),
            ('数据源名称', ds), ('处置类(R-A21)', d['final']), ('非业务判定(R-A19)', a19),
            ('判据层', layer), ('排除理由', excl), ('分类器R-A21', a21), ('仲裁依据', d['basis']),
            ('所属系统置信度', conf), ('所属系统证据', evid), ('字段数', str(len(fl))),
            ('终裁处置', d['final']), ('备注', note)]))
    if missing:
        raise SystemExit(f'判定字典缺表：{missing}')
    # 行序：按源 xlsx/S1 首次出现顺序
    order = {}
    for i, r in enumerate(flds):
        order.setdefault((r['数据库名'], r['表名']), i)
    rows.sort(key=lambda x: order[(x['数据库名'], x['表英文名称'])])
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS, lineterminator='\n')
        w.writeheader(); w.writerows(rows)
    # 族内观察
    obs = os.path.join(AUD_DIR, 'S2_族内观察_零售ISP.csv')
    cur = {(r['数据库名'], r['表英文名称']): r for r in rows}
    with open(obs, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['库.快照表', '在册主表', '快照字段数', '主表字段数', '快照独有字段', '主表独有字段',
                    'diff值', 'R-A35分支', '主表终裁', '快照终裁', '族内是否单值', '族内观察结论'])
        def fc(db, t):
            k = (db, t)
            return tbl[k]
        pairs = [('ic_channel_lock_his', 'ic_channel_lock'), ('ic_channel_lock_book_his', 'ic_channel_lock_book'),
                 ('ic_sharing_ratio_brand_his', 'ic_sharing_ratio_brand')]
        for his, main in pairs:
            for db in ('retail_isp_sub_db5', 'retail_isp_sub_db8', 'retail_isp_sub_db9'):
                A = {x['字段英文名'] for x in fc(db, his)}
                B = {x['字段英文名'] for x in fc(db, main)}
                df = sorted(A ^ B)
                w.writerow([f'{db}.{his}', f'{db}.{main}', len(A), len(B),
                            ';'.join(sorted(A - B)) or '（无）', ';'.join(sorted(B - A)) or '（无）',
                            len(df), 'A1（diff=0→EXCLUDE）' if len(df) == 0 else 'A2（diff≠0→常规仲裁）',
                            cur[(db, main)]['终裁处置'], cur[(db, his)]['终裁处置'],
                            '否（R-A35 A3：快照与主表分别出画像行，处置类不要求族内单值）',
                            f'字段集逐字全等（{len(A)}/{len(B)}，diff 0）：主表按自身形态判 {cur[(db, main)]["终裁处置"]}，时点副本判 EXCLUDE，无独立业务承载'])
        db = 'retail_isp_sub_db5'
        A = {x['字段英文名'] for x in fc(db, 'ic_item_match_20240319')}
        B = {x['字段英文名'] for x in fc(db, 'ic_item_match')}
        w.writerow([f'{db}.ic_item_match_20240319', f'{db}.ic_item_match', len(A), len(B),
                    ';'.join(sorted(A - B)) or '（无）', ';'.join(sorted(B - A)) or '（无）',
                    len(A ^ B), 'A2（diff≠0→常规仲裁）', cur[(db, 'ic_item_match')]['终裁处置'],
                    cur[(db, 'ic_item_match_20240319')]['终裁处置'],
                    '否（R-A35 A3）',
                    f'快照无独有字段、主表独有 sync_timestamp（31→30，diff=1）→ 不满足 A1「逐字全等」，按 A2 回落常规仲裁判 NORMAL，与主表同向'])
    print(f'OK 产物 {OUT_CSV}: {len(rows)} 行 × {len(COLS)} 列')
    print(f'OK 族内观察 {obs}')
    return rows


if __name__ == '__main__':
    if '--assert-only' in sys.argv:
        import S2_断言校验  # noqa
    else:
        build()
