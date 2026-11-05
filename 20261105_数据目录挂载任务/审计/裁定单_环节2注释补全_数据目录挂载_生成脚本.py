# -*- coding: utf-8 -*-
"""终审裁定单生成脚本（MUL-47 批次B · 环节2 挂起 85 行）
输入（基线 b4cb58d，开工前已 git diff --quiet 校验一致）：
  - 审计/挂起清单_待人工_数据目录挂载.csv（85 行：待人工 45＋存疑 40）
  - 产物/环节2_注释补全_数据目录挂载.csv（56,653 行，物理实例与同表旁证取自此）
输出：审计/裁定单_环节2注释补全_数据目录挂载.csv（85 行，1:1 物理）
依据等级口径：
  L1-存档保真＝①级序存档值维持，同族实例分歧属环节7 L4 归并面，本环节不改值
  L2-同表全票改判＝同逻辑表 ≥3 实例原值全票，且存档值有拼接/半翻译/语境错配缺陷（证据升级）
  L3-弱证据维持＝1-2 票 ⚠ 留痕维持（语义佐证/备选注明）
  L4-推断＝词素＋同表上下文推断，显式标注「推断」
  L5-无据/结构性＝维持待人工或占位行结构性处置，零编造
"""
import csv, sys
from collections import defaultdict

BASE = '/home/knodo/catalog-workspace/20261105_数据目录挂载任务'
PEND = f'{BASE}/审计/挂起清单_待人工_数据目录挂载.csv'
PROD = f'{BASE}/产物/环节2_注释补全_数据目录挂载.csv'
OUT  = f'{BASE}/审计/裁定单_环节2注释补全_数据目录挂载.csv'

with open(PEND, encoding='utf-8-sig') as f:
    pend = list(csv.DictReader(f))
with open(PROD, encoding='utf-8-sig') as f:
    prod = list(csv.DictReader(f))
assert len(pend) == 85 and sum(p['类型'] == '待人工' for p in pend) == 45 \
    and sum(p['类型'] == '存疑' for p in pend) == 40, '挂起清单行数对账失败'

# ---- 物理旗标行（环节2 产物中来源=待人工 或 备注⚠存疑/冲突/升级 的行），须恰 85 ----
flagged = [r for r in prod if r['字段中名来源'] == '待人工'
           or any(k in r['备注'] for k in ('⚠', '存疑', '冲突', '升级', '人工'))]
assert len(flagged) == 85, f'物理旗标行 {len(flagged)} ≠ 85'

# 挂起清单文本键 -> 物理实例组（同文本多实例=不同数据源副本）
groups = defaultdict(list)
for r in flagged:
    groups[(r['数据库名'], r['表名'], r['字段英文名'], r['字段中名'], r['字段中名来源'] == '待人工')].append(r)

# 实例级具名字段数（占位行分组 A/B 用）
named_by_inst = defaultdict(int)
for r in prod:
    if r['字段英文名']:
        named_by_inst[(r['数据源类型'], r['数据源名称'], r['数据库名'], r['表名'])] += 1

# ---- 词素多解 10 行（待人工）建议 ----
MORPH = {
  ('ECOLOGY', 'BIP_EPUB_ACCSUBJECTCHART', 'SUPPLEMENTARY'):
    ('辅助核算〔推断〕',
     '同表 64 字段全为会计科目域（会计主体/科目编码规则/辅助核算项控制规则等），supplementary 在科目表语境指向辅助核算；置信中低',
     'L4-推断', '可采〔推断〕或维持待人工（MUL-21 oracle 域同行亦待人工，决定复现）'),
  ('Honghu', 'Import_Trade_List', 'Tid'):
    ('交易编号〔推断〕',
     '同表为平台电商交易表（卖家用户名/买家用户名/交易状态/催款状态/网店ID），tid=平台交易单号惯例；同表 Id 已注主键ID，Tid 为外部交易号',
     'L4-推断', '建议采〔推断〕（同表上下文高置信）'),
  ('Honghu', 'Ck_Proc_List_Trans', 'TVOutId'):
    ('调拨出库单ID〔推断〕',
     '同表原值 TVId=调拨单主键ID、TVCode=调拨单号（TV=调拨前缀族实证），表名=仓库调划出（入）库单主表，TVOut=调拨出库方向',
     'L4-推断', '建议采〔推断〕（同表前缀族原值旁证，高置信）'),
  ('Honghu', 'Ck_Proc_List_Trans', 'TVOutStatus'):
    ('调拨出库单状态〔推断〕',
     '同 TV 前缀族证据（TVId/TVCode 原值实证）＋同表 Status=待审核/待入库 状态族',
     'L4-推断', '建议采〔推断〕（高置信）'),
  ('bdc_robot', 'user', 'provide'):
    ('（维持空·待人工）',
     '词素 provide 多解（提供/供应），同表 32 字段均通用用户字段（email/role/tenantId 等）无业务旁证，四级证据不收敛',
     'L5-无据', '维持待人工，建议向源系统（大麦AI小助手/单品运营大脑）核对'),
  ('yg_order_db', 'tbl_systemmg_area', 'post'):
    ('邮编〔推断〕',
     '地区信息表（同表区号/级别/可配送区/货到付款均地区属性），表内无其他邮编位，post=postal 地区表惯例',
     'L4-推断', '建议采〔推断〕（中置信）'),
}

# ---- 存疑 40 行建议：改判/保真/弱维持 ----
def conflict_advice(db, tbl, fld, cur):
    """存档值与同表全票冲突 26 行（25 冲突＋1 已升级）"""
    REV = {
      ('RETAIL_FRA_NB', 'STA_BRAND_INFO', 'BRAND_UNIT_NAME'):
        ('品牌部名称', '存档值「品牌部名名称」疑似拼接瑕疵（名+名称冗余），同逻辑表 6 实例原值全票「品牌部名称」规范', 'L2-同表全票改判', '改判'),
      ('RETAIL_FRA_NB', 'STA_SHARE_RULE_BUSINESS_FEE', 'SOURCE_BRAND_CHARACTER2'):
        ('基础源品牌特性2', '存档值「来源品牌CHARACTER2」半翻译（CHARACTER2 未译），同表 4 实例原值全票「基础源品牌特性2」完整规范', 'L2-同表全票改判', '改判'),
      ('RETAIL_FRA_NB', 'STA_SHARE_RULE_BUSINESS_FEE', 'SHARE_SHOP_TYPE'):
        ('分摊店铺类别', '存档值「share店铺类型」中英混杂（share 未译），同表 4 实例原值全票「分摊店铺类别」完整规范', 'L2-同表全票改判', '改判'),
      ('bdc_robot', 'user', 'name'):
        ('姓名', 'user 表语境存档值「名称」泛化，同逻辑表 3 实例原值全票「姓名」（用户姓名）——同表具体源注强于跨场景通用词', 'L2-同表全票改判', '改判'),
      ('retail_nc', 'BRAND_UNIT', 'CODE'):
        ('品牌部代号', '环节2 已按证据升级规则改判（M21 存档推断值「编码」被同表 13/13 实例全票推翻），A12 对位唯一白名单偏差', 'L2-证据升级确认', '维持改判值'),
    }
    if (db, tbl, fld) in REV:
        return REV[(db, tbl, fld)]
    # 其余 17 行：存档值无缺陷，按①级序保真维持
    return (cur, '①级序存档值保真：oracle 存档注与 mysql 同族实例原值真实源分歧（如 创建时间vs建档时间），属环节7 L4 归并处理面，本环节不改值只留痕',
            'L1-存档保真', '维持现值（分歧留环节7 L4 归并）')

def weak_advice(db, tbl, fld, cur):
    """M21 承接 5＋存档词典 1 票 6＋同表回填<3见 3"""
    if fld == 'SHIPPER':
        return (cur, '存档字段级 1 票承接（M21 ⚠弱证据）；字段名语义 SHIPPER=发货方 与值一致，仅「标识」尾缀为目录原词', 'L3-弱证据维持', '维持现值')
    if fld == 'CREDITAMOUNT':
        return (cur, '存档字段级 1 票承接（M21 ⚠弱证据＋语境预警：会计惯义「贷方金额」与存档值「本年累计应减免金额」存异，表=底稿缓存数据表非标准余额表）', 'L3-弱证据维持', '维持现值；终审如倾向会计惯义可改注「贷方金额」')
    if fld == 'deleteflag':
        return (cur, '存档词典 1 票；基义「删除标记」与字段名语义一致，但枚举方向（1:未删除,0:已删除）与常见惯例相反且 1 票不可核验', 'L3-弱证据维持', '维持现值；枚举方向建议源库实测核验，不便核验则退化注「删除标记」')
    if fld == 'nickname':
        return ('昵称〔推断〕', '存档 1 票值「二级供应商昵称」语境错配（user 表非供应商表，「二级供应商」前缀疑自供应商域复制）；字段名语义 nickname=昵称，同表均通用用户字段', 'L4-推断', '改判「昵称」')
    if fld == 'tableName':
        return (cur, '同表跨库回填 1 见＋字段名语义恒等（tableName=表名），双向证据一致', 'L3-弱证据维持', '维持现值')
    if fld == 'ckaccno':
        return (cur, '同表跨库回填 1 见（同逻辑表 WMS 物理仓库表源注）；词素 ck+accno 提示备选「仓库账号」', 'L3-弱证据维持', '维持现值；如按词素可改注「仓库账号」')
    if fld == 'prefix':
        return (cur, '同表跨库回填 2 见＋字段名语义恒等（prefix=前缀，编码规则表语境吻合）', 'L3-弱证据维持', '维持现值')
    raise KeyError((db, tbl, fld))

# ---- 逐挂起行生成（同文本多实例按产物出现序顺序分配，1:1）----
used = defaultdict(int)
rows_out = []
for p in pend:
    key = (p['数据库名'], p['表名'], p['字段英文名'], p['值'], p['类型'] == '待人工')
    insts = groups.get(key) or groups.get((p['数据库名'], p['表名'], p['字段英文名'], p['值'], False))
    assert insts, f'挂起行无物理实例: {p}'
    i = used[key]; used[key] += 1
    assert i < len(insts), f'物理实例不足: {key}'
    r = insts[i]
    db, tbl, fld, cur = p['数据库名'], p['表名'], p['字段英文名'], p['值']

    if p['类型'] == '待人工' and fld == '':
        n = named_by_inst[(r['数据源类型'], r['数据源名称'], db, tbl)]
        if n > 0:
            val, ev, lv, act = ('（空·无字段身份）',
                f'源清单占位行（字段英文名为空，输入原件实测）；同实例另有 {n} 个具名字段，表级信息完整',
                'L5-结构性', '产物保真维持空值（56,653 行对账锚点）；字段级挂载排除该行；表经同实例具名字段＋环节8 人工裁决 sheet 表级承托')
        else:
            val, ev, lv, act = ('（空·无字段身份）',
                f'源清单占位行（字段英文名为空）；该实例仅此 1 行＝整表字段清单缺失；同名逻辑表在 dct_零售系统部_10_250_81_47_p3306_retail_pgs 实例有完整字段清单（如 {tbl}），可对齐补采',
                'L5-结构性', '产物保真维持空值；字段级挂载排除该行；表级承托于环节8；字段清单缺失登记随 MUL-39 扩范围画像补采（10 表同名族实例齐备）')
    elif p['类型'] == '待人工':
        val, ev, lv, act = MORPH[(db, tbl, fld)]
    else:
        note = p['说明']
        if '冲突' in note or '升级' in note:
            val, ev, lv, act = conflict_advice(db, tbl, fld, cur)
        else:
            val, ev, lv, act = weak_advice(db, tbl, fld, cur)

    rows_out.append({
        '序号': len(rows_out) + 1, '类型': p['类型'],
        '数据源类型': r['数据源类型'], '数据源名称': r['数据源名称'],
        '数据库名': db, '表名': tbl, '字段英文名': fld,
        '挂起清单现值': cur, '建议值': val, '建议依据': ev, '依据等级': lv, '处置建议': act,
    })

# ---- 断言自检 ----
assert len(rows_out) == 85, f'裁定单 {len(rows_out)} ≠ 85 行'
assert len({(x['数据源类型'], x['数据源名称'], x['数据库名'], x['表名'], x['字段英文名']) for x in rows_out}) == 85, '物理键非单射'
assert all(x['建议值'] and x['建议依据'] and x['依据等级'] and x['处置建议'] for x in rows_out), '建议四列零空失败'
from collections import Counter
c_typ = Counter(x['类型'] for x in rows_out)
c_lvl = Counter(x['依据等级'] for x in rows_out)
c_act = Counter(x['处置建议'].split('；')[0].split('（')[0] for x in rows_out)
assert c_typ == {'待人工': 45, '存疑': 40}, c_typ
assert c_lvl['L5-结构性'] == 35 and c_lvl['L5-无据'] == 2, c_lvl

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0].keys()))
    w.writeheader(); w.writerows(rows_out)

print('OK 85 rows ->', OUT)
print('类型分布:', dict(c_typ))
print('等级分布:', dict(c_lvl))
print('处置分布:', dict(c_act))
