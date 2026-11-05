# -*- coding: utf-8 -*-
"""
修复执行脚本：MUL-47 批次B·环节2 注释补全终审回填（落账派发一，fix-runner-2）
裁定来源：审计/裁定单_环节2注释补全_数据目录挂载.csv（入库 commit 3304467，catalog-lead 终批 2026-11-05 全准）
产物基线：产物/环节2_注释补全_数据目录挂载.csv @ b4cb58d（开工复验 HEAD 3304467 对该产物 diff=0）

裁定选择（与终批口径一一对应，恰 18 行）：
  ① 推断采纳 7＋可采 1（待人工 & L4-推断 & 处置建议「建议采/可采」）→ 空值回填 8 格（空值 45→37）
  ② 存档改判 8（存疑 & L2-同表全票改判）＋语境改判 2（存疑 & L4-推断·nickname）→ 存量值替换 10 格
落值规则：字段中名＝裁定单「建议值」剥离〔推断〕标记后的净值（标记属裁定单记号，不入显示值；
  置信记号由 来源列=终审回填 ＋ 备注 裁定单序号指针 ＋ 修复记录 字段证据 三层承托）。
涉及格：仅 18 键行的 字段中名(idx4)/字段中名来源(idx9)/备注(idx11) 三列；其余行·列零改动（A3 断言）。
幂等：全脚本确定性（无时钟依赖），双跑产物/修复记录逐字节稳定（自检记录按跑次记录幂等模式断言，
  同仓库幂等先例口径＝原环节2执行脚本「除自检记录外逐字节稳定」）；第二跑 transitions=0 零变更。
"""
import csv, re, os, hashlib, collections

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261105_数据目录挂载任务'
OUT_CSV = f'{TASK}/产物/环节2_注释补全_数据目录挂载.csv'
RD_CSV = f'{TASK}/审计/裁定单_环节2注释补全_数据目录挂载.csv'
FIXLOG_CSV = f'{TASK}/审计/修复记录_MUL-47批次B_环节2终审回填_数据目录挂载.csv'
SELFCHECK_CSV = f'{TASK}/审计/自检记录_MUL-47批次B_环节2终审回填_数据目录挂载.csv'
AUDIT_MD = f'{TASK}/审计/环节2_注释补全_数据目录挂载_审计说明.md'
FIX_DATE = '2026-11-05'
NEW_SRC = '终审回填'
HEADER = ['表名','表中文名','字段英文名','原字段中名','字段中名','数据源类型','数据源名称','数据库名','表中文名来源','字段中名来源','数据源名称来源','备注']
COL_VAL, COL_SRC, COL_NOTE = 4, 9, 11

# 字段源证据（fix-runner-2 开工逐键回源实测 2026-11-05：输入xlsx该18键字段中名全空=无原值冲突面；
# 同表/同逻辑表实例票型与 catalog-lead 独立实测一致）
FIX_EVIDENCE = {
    1: '输入xlsx字段源空值；宿主表 BIP_EPUB_ACCSUBJECTCHART(oracle/ECOLOGY) 65字段会计科目域（64字段非本键：编码/名称/描述等科目主数据），SUPPLEMENTARY 语义=辅助核算；catalog-lead 终批采纳（64字段会计域＋旁证，中低置信留痕）',
    2: '输入xlsx字段源空值；同表 Import_Trade_List@10_242_1_49 实测13字段平台电商交易域（Seller_nick卖家用户名/Buyer_nick买家用户名/Status交易状态/DunningStatus催款状态/EshopId网店ID），Tid=交易编号；catalog-lead 终批实测「同表交易域四字段在证」',
    3: '输入xlsx字段源空值；同表 Ck_Proc_List_Trans@10_242_1_49 TV前缀族原值在证：TVId=调拨单主键ID、TVCode=调拨单号（原值来源），TVOutId/TVOutStatus 现值确空；调拨出库单ID=TV族+Out语义直配',
    4: '输入xlsx字段源空值；同表 Ck_Proc_List_Trans@10_242_1_49 TV前缀族原值在证（TVId/TVCode 同#3）＋同表 Status=待机状态语境；调拨出库单状态',
    5: '同#2（同逻辑表 Import_Trade_List 第二物理实例 10_242_1_3，字段域逐字同构）',
    6: '同#3（同逻辑表 Ck_Proc_List_Trans 第二物理实例 10_242_1_3：TVId=调拨单主键ID/TVCode=调拨单号 原值同构在证）',
    7: '同#4（同逻辑表 Ck_Proc_List_Trans 第二物理实例 10_242_1_3）',
    13: '输入xlsx字段源空值；同表 tbl_systemmg_area@yg_order_db 17字段区域域（name/isleaf/child/level/code区号/可配送区/不可配送区），post 邻位 sort-code 间，邮编中置信；catalog-lead 终批采纳',
    50: '输入xlsx字段源空值（现值系①b M21存档）；全目录同逻辑表 STA_BRAND_INFO.BRAND_UNIT_NAME 9实例实测：原值6/6全票「品牌部名称」＋存档「品牌部名名称」2（本行）＋存档「品牌部名称」1——拼接瑕疵（名+名称冗余）；catalog-lead 终批实测15/25并存成立',
    52: '输入xlsx字段源空值（现值系①b M21存档）；同逻辑表 STA_SHARE_RULE_BUSINESS_FEE.SOURCE_BRAND_CHARACTER2 7实例实测：原值4/4全票「基础源品牌特性2」＋存档半翻译「来源品牌CHARACTER2」2（本行）＋存档规范值1',
    53: '输入xlsx字段源空值（现值系①b M21存档）；同逻辑表同字段组7实例实测：原值4/4全票「分摊店铺类别」＋存档中英混杂「share店铺类型」2（本行）＋存档规范值1',
    70: '同#50（RETAIL_FRA_NB 第二物理实例 10_250_21_65_p1521_RETAIL_X，票型逐字同构）',
    72: '同#52（第二物理实例 10_250_21_65_p1521_RETAIL_X）',
    73: '同#53（第二物理实例 10_250_21_65_p1521_RETAIL_X）',
    77: '输入xlsx字段源空值（现值系①c成品存档）；同逻辑表 user.name 5实例实测：原值3/3全票「姓名」（bdc_robot×2+disconf）＋存档泛化「名称」2（本行）',
    78: '输入xlsx字段源空值（现值系目录匹配1票）；宿主 bdc_robot.user 实测17字段纯用户账户表（id/name/email/phone/gender/avatar/role/tenantId等），唯一含「供应商」字样字段即 nickname 自身——「二级供应商」前缀语境错配实证；catalog-lead 终批实测「宿主非供应商表」',
    83: '同#77（bdc_robot 第二物理实例 单品运营大脑）',
    84: '同#78（bdc_robot 第二物理实例 单品运营大脑，宿主字段清单逐字同构）',
}

checks = []
def chk(name, cond, det=''):
    checks.append([name, 'PASS' if cond else 'FAIL', det])
    if not cond:
        raise SystemExit(f'断言失败: {name} | {det}')

# ---------- 1. 裁定单装载与 18 行选择（选择规则即终批口径，勿手抄值） ----------
with open(RD_CSV, encoding='utf-8-sig', newline='') as f:
    rd = list(csv.DictReader(f))
assert len(rd) == 85, f'裁定单行数异常: {len(rd)}'
def pick(r):
    if r['类型'] == '待人工' and r['依据等级'] == 'L4-推断' and (r['处置建议'].startswith('建议采') or r['处置建议'].startswith('可采')):
        return True                       # 推断采纳7 ＋ 可采1
    if r['类型'] == '存疑' and r['依据等级'] in ('L2-同表全票改判', 'L4-推断'):
        return True                       # 存档改判8 ＋ 语境改判2
    return False
ruling = [r for r in rd if pick(r)]
chk('A0 裁定单选择=18行(7推断采纳+1可采+8存档改判+2语境改判)', len(ruling) == 18, f'命中{len(ruling)}行')
def clean(v):
    return re.sub(r'〔[^〕]*〕$', '', v.strip())   # 剥离尾部〔推断〕等记号
FIX = {}
for r in ruling:
    key = (r['数据源类型'], r['数据源名称'], r['数据库名'], r['表名'], r['字段英文名'])
    val = clean(r['建议值'])
    chk(f'A0v#{r["序号"]} 建议值剥标记后非空且无记号', val and '〔' not in val, f'{key} -> {val}')
    FIX[key] = {'seq': r['序号'], 'pre': r['挂起清单现值'], 'val': val,
                'grade': r['依据等级'], 'disp': r['处置建议'], 'basis': r['建议依据']}

# ---------- 2. 产物装载 ----------
with open(OUT_CSV, encoding='utf-8-sig', newline='') as f:
    rows = list(csv.reader(f))
chk('A0h 表头逐字', rows[0] == HEADER, str(rows[0]))
body = rows[1:]
chk('A0n 产物行数=56,653', len(body) == 56653, str(len(body)))
pos = {}
for i, r in enumerate(body):
    k = (r[5], r[6], r[7], r[0], r[2])
    pos.setdefault(k, []).append(i)

# ---------- 3. 逐键状态核验与变更施加（仅 3 列） ----------
EMPTY_BEFORE = sum(1 for r in body if not r[COL_VAL].strip())
trans, already, hit_keys = [], 0, set()
new_body = [list(r) for r in body]
for key, fx in FIX.items():
    hits = pos.get(key, [])
    chk(f'A1#{fx["seq"]} 键恰1次命中', len(hits) == 1, f'{key} 命中{len(hits)}')
    hit_keys.add(key)
    i = hits[0]
    cur_val, cur_src, cur_note = body[i][COL_VAL], body[i][COL_SRC], body[i][COL_NOTE]
    tag = f'裁定单#{fx["seq"]}·{fx["grade"]}'
    note_add = f'终审回填{FIX_DATE}(MUL-47批次B·{tag})'
    if cur_val == fx['val'] and cur_src == NEW_SRC and cur_note.endswith(note_add):
        already += 1                                    # 幂等：已处终态
        continue
    chk(f'A2#{fx["seq"]} 前值==裁定单现值', cur_val == fx['pre'], f'{key} 现值[{cur_val}]≠裁定单[{fx["pre"]}]')
    new_body[i][COL_VAL] = fx['val']
    new_body[i][COL_SRC] = NEW_SRC
    new_body[i][COL_NOTE] = (cur_note + '；' + note_add) if cur_note else note_add
    trans.append((i, key, fx, cur_val, cur_note))

chk('A1 18键全命中', len(hit_keys) == 18 and len(trans) + already == 18,
    f'命中{len(hit_keys)}/18, 变更{len(trans)}, 已终态{already}')

# ---------- 4. 零旁损核验（A3）：变更行恰=trans键集，且每行变更列⊆{4,9,11} ----------
changed = [i for i in range(len(body)) if body[i] != new_body[i]]
changed_expect = {i for i, *_ in trans}
chk('A3a 变更行恰为18键所在行', set(changed) == changed_expect, f'变更行数{len(changed)}')
bad_cols = [(i, [j for j in range(12) if body[i][j] != new_body[i][j]])
            for i in changed
            if not {j for j in range(12) if body[i][j] != new_body[i][j]} <= {COL_VAL, COL_SRC, COL_NOTE}]
chk('A3b 变更列白名单⊆(字段中名,字段中名来源,备注)', not bad_cols, f'越界{bad_cols}')
chk('A3c 未涉及行零改动', all(body[i] == new_body[i] for i in range(len(body)) if i not in changed_expect))

# ---------- 5. 空值与分布断言（A4/A5） ----------
EMPTY_AFTER = sum(1 for r in new_body if not r[COL_VAL].strip())
if trans:
    chk('A4 空值45→37', EMPTY_BEFORE == 45 and EMPTY_AFTER == 37, f'{EMPTY_BEFORE}→{EMPTY_AFTER}')
else:
    chk('A4 幂等空值保持37', EMPTY_BEFORE == 37 and EMPTY_AFTER == 37, f'{EMPTY_BEFORE}→{EMPTY_AFTER}')
for j, name in ((8, '表中文名来源'), (9, '字段中名来源'), (10, '数据源名称来源')):
    chk(f'A5a {name}零空值', all(r[j].strip() for r in new_body), f'行内空{j}')
dist = collections.Counter(r[COL_SRC] for r in new_body)
chk('A5b 字段中名来源分布闭合==56,653', sum(dist.values()) == 56653, str(dict(dist)))
exp_dist = {'终审回填': 18, '待人工': 37, '存档': 2953, '目录匹配': 4, '原值': 53588, '推断': 49, '回填': 4}
chk('A5c 终审回填后分布符合预期', dict(dist) == exp_dist, f'实际{dict(dist)} 预期{exp_dist}')

# ---------- 6. 落盘（确定性：修复记录/自检记录无时间戳，双跑逐字节稳定） ----------
if trans:
    with open(OUT_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(new_body)
    with open(FIXLOG_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['裁定单序号','数据源类型','数据源名称','数据库名','表名','字段英文名','修改列','前值(字段中名)','后值(字段中名)',
                    '来源前值','来源后值','备注处置','依据等级','处置建议','字段源证据'])
        EVID = FIX_EVIDENCE
        for i, key, fx, cur_val, cur_note in trans:
            r = body[i]
            w.writerow([fx['seq'], key[0], key[1], key[2], key[3], key[4],
                        '字段中名＋字段中名来源＋备注', cur_val, fx['val'], r[COL_SRC], NEW_SRC,
                        ('追加: ' if r[COL_NOTE] else '新设: ') + f'终审回填{FIX_DATE}(MUL-47批次B·裁定单#{fx["seq"]}·{fx["grade"]})',
                        fx['grade'], fx['disp'], EVID[int(fx['seq'])]])
else:
    with open(FIXLOG_CSV, encoding='utf-8-sig', newline='') as f:
        n = sum(1 for _ in f) - 1
    chk('A6 幂等：修复记录已存在且恰18条', n == 18, str(n))

md5 = hashlib.md5(open(OUT_CSV, 'rb').read()).hexdigest()
with open(SELFCHECK_CSV, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['断言','结果','明细'])
    for c in checks:
        w.writerow(c)
    w.writerow([]); w.writerow(['## 统计','',''])
    EMPTY_BASELINE = EMPTY_AFTER + sum(1 for fx in FIX.values() if fx['pre'] == '')  # 37+8=45，两模式同值
    canonical_fix = f'18键×3列(字段中名/字段中名来源/备注)，空值{EMPTY_BASELINE}→37'
    for k, v in [('裁定单基线','3304467'), ('产物输入基线','b4cb58d'),
                 ('裁定','catalog-lead MUL-47批次B 终批全准(2026-11-05)·代决可推翻'),
                 ('修复规模(裁定·首轮已施加)', canonical_fix),
                 ('本轮模式', '首轮施加' if trans else '幂等复跑零变更(产物/修复记录md5与首轮一致)'),
                 ('本轮变更行', len(trans)), ('本轮已终态(幂等跳过)', already),
                 ('空值(现值)', EMPTY_AFTER), ('产物md5', md5)]:
        w.writerow([k, v, ''])

print(f'变更 {len(trans)} 行 / 已终态 {already} 行 / 空值 {EMPTY_BEFORE}→{EMPTY_AFTER} / 产物md5={md5}')
print('断言:', len(checks), '项全PASS' if all(c[1] == 'PASS' for c in checks) else '存在FAIL')
