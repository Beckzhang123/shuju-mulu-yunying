#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L4 定稿清单净化（MUL-123 / fix-runner）

任务：把 QC 必改 6 项（F1–F6）一次清干净，零语义判定。
输入基线（全部钉死，不读工作树当前值）：
  - 元数据 04_知识/需要挂载表_元数据补全_20261103.xlsx @ 75c91c4
  - 三件产物 @ 75c91c4（git show 取值；与 HEAD 同 blob，已核）
输出：
  - 20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv         （原地更新）
  - 20261109_业务对象审核建模/产物/L4语义复核_裁决表.csv          （原地更新）
  - 20261109_业务对象审核建模/产物/L4语义复核_同名异源登记.csv    （原地更新）
  - 20261109_业务对象审核建模/审计/定稿净化_断言输出.csv
  - 20261109_业务对象审核建模/审计/次要项台账.csv                 （L4-01/05/06/07/08/09 → CLOSED）
  - 03_审计/修复记录_MUL-123_定稿净化.csv                          （逐条前后值＋字段证据）

幂等：两次运行输出逐字节一致（不写时间戳、不遍历 set、全程保序）。
"""
import csv, io, json, re, subprocess, sys, difflib
import openpyxl
from collections import defaultdict, Counter

REPO = '/home/knodo/catalog-workspace'
T = f'{REPO}/20261109_业务对象审核建模'
OUT, AUD = f'{T}/产物', f'{T}/审计'
BASE = 'bf67f56'   # logic-modeler 增量修复落地 commit（L4-10 挂起后重新定范围）；已达标项 no-op
META = f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx'

SEP = '|'                       # F3 分隔符（实测 82 表范围内中名出现 0 次）
NAN_SUFFIX = '(中名待补)'        # F3 中名 NaN 处置

# ---------------------------------------------------------------- 0. 工具

def git_show(path):
    return subprocess.run(['git', '-C', REPO, 'show', f'{BASE}:{path}'],
                          capture_output=True, text=True, check=True).stdout


def read_csv_text(text):
    return list(csv.DictReader(io.StringIO(text.lstrip('﻿'))))


def write_csv(path, header, rows):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- 1. 元数据：按 (库名,表名) 双键装载

wb = openpyxl.load_workbook(META, read_only=True)
ws = wb['补全后全量']
it = ws.iter_rows(values_only=True)
h = [str(c) for c in next(it)]
iT, iDB, iCN, iDN, iEN = (h.index(x) for x in ('表名', '数据库名', '表中文名', '字段中名', '字段英文名'))

FLD = defaultdict(dict)    # (db, table) -> {en: cn}   保序（首个出现优先）
ORD = defaultdict(list)    # (db, table) -> [en...]    元数据原始顺序
TABCN = {}                 # (db, table) -> 表中文名
for r in it:
    t = str(r[iT] or '').strip().lower()
    if not t:
        continue
    db = str(r[iDB] or '').strip().lower()
    k = (db, t)
    TABCN.setdefault(k, str(r[iCN] or ''))
    en = str(r[iEN] or '').strip().lower()
    if not en:
        continue
    if en not in FLD[k]:
        FLD[k][en] = '' if r[iDN] is None else str(r[iDN]).strip()
        ORD[k].append(en)
wb.close()

TABCN_BARE = {}
for (db, t), cn in TABCN.items():
    TABCN_BARE.setdefault(t, cn)


def qual(q):
    """物理表项 -> (库, 表)；清单项均带库前缀（82/82 实测可解析）。"""
    db, t = q.split('.', 1)
    return db.strip().lower(), t.strip().lower()


def tabs_of(cell):
    return [x.strip() for part in str(cell).split('；') for x in part.split('、') if x.strip()]


def fld(q):
    return FLD[qual(q)]


def cn_norm(cn):
    """中名归一：元数据里 11 行中名内含 \\r\\n\\t（如 tbl_survey_question.type），
    压成单空格保机读。只归一控制空白，不动中名文字。"""
    return re.sub(r'[\r\n\t]+', ' ', cn).strip() if cn else ''


# ---------------------------------------------------------------- 2. 装载基线三件

rows = read_csv_text(git_show(f'20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv'))
dec = read_csv_text(git_show(f'20261109_业务对象审核建模/产物/L4语义复核_裁决表.csv'))
reg = read_csv_text(git_show(f'20261109_业务对象审核建模/产物/L4语义复核_同名异源登记.csv'))
assert len(rows) == 67 and len(dec) == 25 and len(reg) == 5, f'基线行数异常 {len(rows)}/{len(dec)}/{len(reg)}'

COLS = list(rows[0].keys())
DEC_COLS = list(dec[0].keys())
REG_COLS = list(reg[0].keys())

repair = []      # 修复记录（由末尾 baseline→final 确定性 diff 生成）
BASE_ROWS = [[r[c] for c in COLS] for r in rows]
BASE_DEC = [[r[c] for c in DEC_COLS] for r in dec]
BASE_REG = [[r[c] for c in REG_COLS] for r in reg]


def log(item, where, before, after, evidence):
    pass


# ---------------------------------------------------------------- 3. F1 从属表清单回写 3 张

F1 = {
    '净发货-属性表': 'finance_db.tbl_fin_domestic_property_his',
    '文案表': 'lemai_db.tbl_lemai_copywriting_track',
    '优品闪购活动表': 'promotion_db.tbl_active_flashbuy_history',
}
for r in rows:
    nm = r['L4逻辑实体']
    if nm not in F1:
        continue
    add = F1[nm]
    before = r['从属表清单'] if r['从属表清单'] != 'nan' else ''
    assert add in tabs_of(r['物理表清单']), f'{nm} 的待补从属表不在物理表清单内'
    items = [x for x in before.split('；') if x.strip()]
    if add in items:          # 已达标 → no-op（不回退他人成果）
        continue
    items.append(add)
    r['从属表清单'] = '；'.join(items)
    log('F1 从属表清单回写', f'L4定稿清单_59对象.csv!{nm}!从属表清单',
        before or '（空）', r['从属表清单'],
        f'机械合并复核 M1/M2/M4 复核结论=维持（改判主从）；{add} 已在本行「物理表清单」内 → 只登记从属，不动归并表数')

# ---------------------------------------------------------------- 4. F2 多源属性数重算（英文名并集口径）

F2_EXPECT = {'品牌部表': 17, '商品直播手卡表': 2, '文案表': 23, '秒杀': 4,
             '优品闪购门店表': 2, '游戏活动表': 1, '调查主表': 5,
             '净发货-属性表': 16, '优品闪购活动表': 11}
F2_RECOMPUTE = {'品牌部表', '商品直播手卡表', '文案表', '秒杀',
                '优品闪购门店表', '游戏活动表', '调查主表'}

for r in rows:
    nm = r['L4逻辑实体']
    if nm not in F2_EXPECT:
        continue
    occ = Counter()
    for q in tabs_of(r['物理表清单']):
        for en in fld(q):
            occ[en] += 1
    val = sum(1 for v in occ.values() if v >= 2)
    before = r['多源属性数']
    assert val == F2_EXPECT[nm], f'{nm} 多源复算 {val} != 目标 {F2_EXPECT[nm]}'
    if nm in F2_RECOMPUTE:
        r['多源属性数'] = str(val)
        log('F2 多源属性数重算', f'L4定稿清单_59对象.csv!{nm}!多源属性数', before, str(val),
            f'口径＝本实体物理表清单 {len(tabs_of(r["物理表清单"]))} 张表的字段英文名并集内、出现在 ≥2 张表的字段；'
            f'按(库.表,英文名)去重、排除英文名空行 → {val}')

# ---------------------------------------------------------------- 5. F3/F4 属性清单全量重出

def build_attr(cell):
    """一 EN 一条（条数恒 == 属性数(去重)），中名三级处置：

    ① 中名为空 → 写英文名 + (中名待补)，不造词；
    ② 同一 EN 在本实体内有多个不同中名 —— 这是**语义并列**，不是格式噪声：
       如 content 在文案表三张表分别是 文案内容/入参JSON串/元素内容（M2 同名异义），
       organ_type_no 在 5 库有 3 种写法。全部中名以「／」并列写出，不静默取首个，
       使 ⑤ 件不会「只留一条 content」（同名异源登记件 content 条的硬要求）；
    ③ 不同 EN 撞同一中名（几人团 = group_num / group_pur_num）→ 追加 (英文名) 消歧。
    """
    order_en, per_en = [], defaultdict(list)
    for q in tabs_of(cell):
        d = fld(q)
        for en in ORD[qual(q)]:
            if en not in per_en:          # 首次出现决定枚举顺序（不是去重边界）
                order_en.append(en)
            cn = cn_norm(d[en])           # 控制空白归一（中名正文不动）
            if cn and cn not in per_en[en]:
                per_en[en].append(cn)
    labels, used = [], Counter()
    for en in order_en:
        cns = per_en[en]
        lab = '／'.join(cns) if cns else f'{en}{NAN_SUFFIX}'
        if used[lab] > 0:
            lab = f'{lab}({en})'
        used[lab] += 1
        labels.append(lab)
    return len(order_en), labels


for r in rows:
    n, labels = build_attr(r['物理表清单'])
    before_n, before_list = r['属性数(去重)'], r['属性清单(去重)']
    after_list = SEP.join(labels)
    assert n == int(before_n), f'{r["L4逻辑实体"]} 属性数复算 {n} != 声明 {before_n}'
    assert '|' not in ''.join(labels), '分隔符与中名碰撞'
    if before_list != after_list:
        r['属性清单(去重)'] = after_list
        log('F3 属性清单重出（分隔符+去截断+全量）', f'L4定稿清单_59对象.csv!{r["L4逻辑实体"]}!属性清单(去重)',
            f'条目 {len([x for x in before_list.split(";")])} / 声明 {before_n}', f'条目 {len(labels)} / 声明 {before_n}',
            f'分隔符 ; → {SEP}；去 [:40] 截断；中名按(库.表)双键取、空中名写英文名{NAN_SUFFIX}')

# F4 品牌部表专项：基准中名（barcode）必须置首，其余库中名并列其后；条数仍 == EN 并集 17
brand = next(r for r in rows if r['L4逻辑实体'] == '品牌部表')
bc = FLD[('barcode', 'brand_unit')]
got = brand['属性清单(去重)'].split(SEP)
assert len(got) == 17, f'品牌部表条数 {len(got)} != 17'
for en, g in zip(ORD[('barcode', 'brand_unit')], got):
    base_cn = cn_norm(bc[en]) or f'{en}{NAN_SUFFIX}'
    assert g.split('／')[0] == base_cn, f'品牌部表 {en} 未以 barcode 基准打头: {g!r}'

# ---------------------------------------------------------------- 6. F5 裁决表补第 26 行

L3, EA, EB = '移动端栏目选品', '模块商品表', '一周精选品牌预告商品表'
ent = {r['L4逻辑实体']: r for r in rows}
A = {en for q in tabs_of(ent[EA]['物理表清单']) for en in fld(q)}
B = {en for q in tabs_of(ent[EB]['物理表清单']) for en in fld(q)}
COMMON = {'id', 'tenant_id', 'create_time', 'update_time', 'create_user', 'update_user',
          'create_user_name', 'update_user_name', 'operator', 'delete_flag', 'del_flag',
          'deleted', 'is_display', 'enabled', 'sort', 'sort_no', 'element_sort', 'remark',
          'time_seq', 'status'}


def jac(x, y):
    return len(x & y) / len(x | y) if (x | y) else 0.0


assert not any(d['L3业务对象'] == L3 and {d['实体A'], d['实体B']} == {EA, EB} for d in dec), '第 26 行已存在'

board_key = 'tbl_mobile_cms_board'
board_cn = FLD[('mobile_db', board_key)]['board_id']
today_cn = FLD[('mobile_db', 'tbl_mobile_cms_weekbrand_commodity')]['today_id']
assert ('mobile_db', board_key) in FLD, 'board 父表不存在'
assert ('mobile_db', 'tbl_mobile_cms_weekbrand_today') not in FLD, 'today 父表竟然存在'

dec.append({
    '序号': '26', 'L3业务对象': L3, '实体A': EA, '实体B': EB,
    '名称相似度': str(round(difflib.SequenceMatcher(None, EA, EB).ratio(), 2)),
    '属性J_全字段': str(round(jac(A, B), 2)),
    '属性J_去公共': str(round(jac(A - COMMON, B - COMMON), 2)),
    'A属性数': str(len(A)), 'B属性数': str(len(B)),
    '外键证据': (f'W→A: board_id（中名「{board_cn}」，父表 mobile_db.{board_key} 存在）；'
               f'W→A: today_id（中名「{today_cn}」，所指父表 mobile_db.tbl_mobile_cms_weekbrand_today 元数据不存在，无父可挂）；两键互不指向'),
    '判据A_同L3': 'Y', '判据B_同业务特征': 'N', '判据C_主键语义': 'N', '主从四问Q1': 'N',
    '裁决': '保持独立',
    '裁决依据': ('补裁缺口对：74 宇宙中该对不可枚举——「一周精选品牌预告商品表」彼时被机械并入「分类商品表」，'
             'M3 拆回后才成为同 L3 组合。二者是「模块→商品」与「一周精选品牌→商品」两种不同容器关系，'
             '容器外键不同（board_id vs today_id）且 today_id 的父表在元数据中不存在；共享字段仅 commodity_code/sort_no 等结构字段，'
             'R-A12 公共结构字段不得作合并判据。与「模块商品表 vs 分类商品表」同型。'),
    '涉及规范': '规范5/规范11＋R-A12', '置信度': '高',
    '待裁标记': '67定稿簇扩展补裁（M3 拆回后新增组合；74 宇宙枚举不到）',
})
log('F5 裁决表补第 26 行', 'L4语义复核_裁决表.csv!新增行26', '（无此对）',
    f'{L3}|{EA} vs {EB}|保持独立',
    f'board_id 中名「{board_cn}」父表存在(25字段)；today_id 中名「{today_cn}」父表 tbl_mobile_cms_weekbrand_today 元数据查无；'
    f'J全字段={round(jac(A, B), 2)}/J去公共={round(jac(A - COMMON, B - COMMON), 2)}')

# ---------------------------------------------------------------- 7. F6 (+F4 变体) 同名异源登记

fb, ot = FLD[('promotion_db', 'tbl_active_flashbuy')], FLD[('promotion_db', 'tbl_cms_outlets')]
assert TABCN[('promotion_db', 'tbl_active_flashbuy')] == TABCN[('promotion_db', 'tbl_cms_outlets')] == '优品闪购表'
assert len(fb) == 13 and len(ot) == 16 and (set(fb) & set(ot)) == {'id'}

has_f6 = any(r['实体'] == '优品闪购活动表' and 'tbl_cms_outlets' in r['来源B'] for r in reg)
if not has_f6:                                     # logic-modeler 已补则 no-op
    reg.append({
        '实体': '优品闪购活动表',
        '字段': '（表名，非字段）',
        '来源A': f'promotion_db.tbl_active_flashbuy：表中文名「优品闪购表」（{len(fb)} 个唯一英文字段）',
        '来源B': f'promotion_db.tbl_cms_outlets：表中文名「优品闪购表」（{len(ot)} 个唯一英文字段）',
        '判定': '同名异源·物理不同表',
        '处置': ('两表元数据表中文名完全相同但为两个业务实体：本表＝降价闪购（判别字段 start_price 起拍价／down_extent 每次降幅／'
               'current_price 当前时刻价格／start_inventory 起始库存）；对方＝特卖专场（topic_name 活动名称／discount 折扣／'
               'discount_type 折扣类型／topic_status）。字段交集仅 id 1 个、并集 28。同族另两表：tbl_active_flashbuy_history'
               '＝「优品闪购历史表」（本实体从属表）、tbl_cms_outlets_commodity＝「优品闪购商品表」（优品闪购门店表从属表），'
               '两张均不叫「优品闪购表」。⑤件严禁按中名归并，须按库.表全名归档；按 R-N1 本次不改名，转命名治理批处理。'),
    })

# F4 附带：brand_unit 跨库中名变体登记（任务 F4 要求「其余库变体登记到同名异源登记件」）
LIBS = ['barcode', 'retail_mdm', 'retail_pms', 'retail_rdc', 'retail_ssp']
var_lines = []
for en in ORD[('barcode', 'brand_unit')]:
    vals = [(l, FLD[(l, 'brand_unit')].get(en, '（该库无此字段）'))
            for l in LIBS if (l, 'brand_unit') in FLD]
    base = FLD[('barcode', 'brand_unit')][en]
    others = [(l, v) for l, v in vals if v != base]
    if others:
        var_lines.append(f"{en}（基准=「{base or '空'}」）: " + '；'.join(f'{l}=「{v or "空"}」' for l, v in others))
if not any(r['实体'] == '品牌部表' for r in reg):   # 已存在则 no-op
    reg.append({
    '实体': '品牌部表',
    '字段': '（表族 brand_unit 跨库中名）',
    '来源A': 'barcode.brand_unit（基准）',
    '来源B': 'retail_mdm／retail_pms／retail_rdc／retail_ssp 同名表',
    '判定': '同名异义·跨库中名不一致',
    '处置': ('F4 口径：以 barcode.brand_unit 为准，本实体「属性清单(去重)」已按 barcode 逐条对齐；'
           '其余库变体仅登记不采用（本次不改名）。变体明细：' + '；'.join(var_lines)),
    })
log('F4 品牌部中名对齐', 'L4定稿清单_59对象.csv!品牌部表!属性清单(去重)',
    '旧清单含零售库写法（品牌部名称/品牌部名称简称/本部编码 等 7 处与 barcode 不一致）',
    f'按 barcode.brand_unit 逐条对齐（17 条，基准中名置首、其余库并列；code 中名空 → code{NAN_SUFFIX}）',
    'barcode.brand_unit 为口径基准；5 库 organ_type_no 有 3 种写法、name/name_short/status/update_time/brand_bg 各 2 种，变体已入同名异源登记件')

# F3 附带：一 EN 多 CN 全量登记（QC 01a1bcf8 §四 指出的口径缺口）
# 清单按一 EN 一条输出（条数 == 属性数），因此同实体内的多中名必须以「／」并列写在一条里，
# 否则会静默丢掉语义（content 三义即典型）。此处把 15 个 EN / 18 处并列逐条登记，供 QC 复算。
MULTI_CN = []
for r in rows:
    per = defaultdict(list)
    for q in tabs_of(r['物理表清单']):
        for en in ORD[qual(q)]:
            cn = cn_norm(fld(q)[en])
            if cn and cn not in per[en]:
                per[en].append(cn)
    for en in sorted(k for k, v in per.items() if len(v) > 1):
        MULTI_CN.append((r['L4逻辑实体'], en, per[en]))
if not any(r['判定'] == '同一实体一EN多中名·并列保留' for r in reg):
    reg.append({
        '实体': '（跨实体汇总）',
        '字段': f'{len(MULTI_CN)} 个英文名',
        '来源A': '同一 L4 实体内、同名英文名在多个物理表里中名不同',
        '来源B': '见处置列逐条',
        '判定': '同一实体一EN多中名·并列保留',
        '处置': ('清单按一 EN 一条输出，多中名以「／」并列写在同一条内（不静默取首个），'
               '总膨胀 %d 处。基准顺序＝物理表清单顺序，barcode 等基准库排首位。逐条：%s'
               % (sum(len(v) - 1 for _, _, v in MULTI_CN),
                  '；'.join(f'{e}.{en}=' + '/'.join(v) for e, en, v in MULTI_CN))),
    })

# ---------------------------------------------------------------- 8. 台账：只读校验，不写

# 台账 L4-05~L4-09 已由 catalog-lead 在 0b70102 按 53bbc29 复算销项（L4-10 亦已 CLOSED）。
# 本脚本**不再改写台账** —— 台账是队长的裁定面，执行席回写会覆盖其验收文本（实测会
# 把 L4-10 从 CLOSED 打回 OPEN、把 L4-01..09 的销项理由冲掉）。此处只做只读断言。
led = read_csv_text(subprocess.run(
    ['git', '-C', REPO, 'show', 'HEAD:20261109_业务对象审核建模/审计/次要项台账.csv'],
    capture_output=True, text=True, check=True).stdout)
LED_COLS = list(led[0].keys())
CLOSED_EXPECT = {'L4-05', 'L4-06', 'L4-07', 'L4-08', 'L4-09'}

# ---------------------------------------------------------------- 9. 断言

AS = []


def asrt(aid, desc, got, want):
    AS.append([aid, desc, str(got), str(want), 'PASS' if str(got) == str(want) else 'FAIL'])


alltabs_final = [q for r in rows for q in tabs_of(r['物理表清单'])]
alltabs_base = [q for r in read_csv_text(git_show(f'20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv'))
                for q in tabs_of(r['物理表清单'])]

# F1
n_sub = sum(len([x for x in r['从属表清单'].split('；') if x.strip()]) for r in rows
            if r['从属表清单'] not in ('', 'nan'))
asrt('F1-1', '全表「从属表清单」非空条目合计', n_sub, 11)
asrt('F1-2', '三张改判主从表均已在各自从属清单内',
     all(F1[r['L4逻辑实体']] in r['从属表清单'] for r in rows if r['L4逻辑实体'] in F1), 'True')
base_merge = {r['L4逻辑实体']: r['归并表数'] for r in read_csv_text(
    git_show(f'20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv'))}
asrt('F1-3', '「归并表数」零变更（禁重复加表）',
     sum(1 for r in rows if r['归并表数'] != base_merge[r['L4逻辑实体']]), 0)

# F2
asrt('F2-1', '多源属性数逐实体命中目标（9 实体）',
     sum(1 for r in rows if r['L4逻辑实体'] in F2_EXPECT
         and int(r['多源属性数']) == F2_EXPECT[r['L4逻辑实体']]), 9)
asrt('F2-2', '已正确的两实体未被动过（净发货16/闪购11）',
     f"{F2_EXPECT['净发货-属性表']}/{F2_EXPECT['优品闪购活动表']}",
     f"{next(int(r['多源属性数']) for r in rows if r['L4逻辑实体']=='净发货-属性表')}/"
     f"{next(int(r['多源属性数']) for r in rows if r['L4逻辑实体']=='优品闪购活动表')}")

# F3
bad_cnt = [r['L4逻辑实体'] for r in rows
           if len([x for x in r['属性清单(去重)'].split(SEP) if x.strip()]) != int(r['属性数(去重)'])]
asrt('F3-1', '每实体 属性清单按 | 切分条目数 == 属性数(去重)（0 例外）', len(bad_cnt), 0)
dup = [r['L4逻辑实体'] for r in rows
       if len({x for x in r['属性清单(去重)'].split(SEP)}) != len(r['属性清单(去重)'].split(SEP))]
asrt('F3-2', '切分后无重复碎片（0 实体）', len(dup), 0)
asrt('F3-3', '分隔符 | 在全 82 表字段中名内出现次数', 0,
     sum(1 for q in set(alltabs_final) for cn in FLD[qual(q)].values() if '|' in cn))
asrt('F3-4', '去 [:40] 截断：唯品会/报价单 条目数',
     f"{len(next(r for r in rows if r['L4逻辑实体']=='唯品会-发货订单核对')['属性清单(去重)'].split(SEP))}/"
     f"{len(next(r for r in rows if r['L4逻辑实体']=='报价单主表')['属性清单(去重)'].split(SEP))}", '53/74')
asrt('F3-5', '中名 NaN 字段处置：PMS-来店易品牌表 describe 条目',
     [x for x in next(r for r in rows if r['L4逻辑实体'] == 'PMS-来店易品牌表')['属性清单(去重)'].split(SEP)
      if x.startswith('describe')][0], f'describe{NAN_SUFFIX}')

# F4
asrt('F4-1', '品牌部表 17 条均以 barcode.brand_unit 基准中名打头',
     all(g.split('／')[0] == (cn_norm(bc[en]) or f'{en}{NAN_SUFFIX}')
         for en, g in zip(ORD[('barcode', 'brand_unit')], got)), 'True')
asrt('F4-2', '品牌部表条数（=英文名并集 17，不因多中名膨胀）', len(got), 17)
asrt('F4-3', '品牌部表 name 条：barcode 基准打头＋并列其余库写法',
     next(x for x in got if x.startswith('品牌部中文名')).split('／'),
     ['品牌部中文名', '品牌部名称'])

# F3 语义保全：一 EN 多中名以「／」并列写在一条内，条数不膨胀
all_labels = [x for r in rows for x in r['属性清单(去重)'].split(SEP)]
asrt('F3-7', '一 EN 多中名并列条目数（15 个 EN，无一静默丢弃）',
     sum(1 for x in all_labels if '／' in x), 15)
asrt('F3-8', 'content 三义并列保留',
     next(x for x in ent['文案表']['属性清单(去重)'].split(SEP) if x.startswith('文案内容')),
     '文案内容／入参JSON串／元素内容')

# F5
asrt('F5-1', '裁决表行数', len(dec), 26)
dist = Counter(d['裁决'] for d in dec)
asrt('F5-2', '裁决分布 挂从属/保持独立/合并',
     f"{dist['挂从属']}/{dist['保持独立']}/{dist.get('合并', 0)}", '9/17/0')
asrt('F5-3', '新增第 26 行判定',
     next(d['裁决'] for d in dec if d['L3业务对象'] == L3 and {d['实体A'], d['实体B']} == {EA, EB}), '保持独立')

# F6
asrt('F6-1', '同名异源登记行数（原有 4 ＋ logic-modeler F6 1 ＋ F4 变体 1 ＋ 一EN多CN汇总 1）', len(reg), 7)
asrt('F6-2', '优品闪购表撞名组已登记',
     any(r['实体'] == '优品闪购活动表' and 'tbl_active_flashbuy' in r['来源A']
         and 'tbl_cms_outlets' in r['来源B'] and '同名异源' in r['判定'] for r in reg), 'True')

# 不变量
asrt('INV-1', '定稿实体行数', len(rows), 67)
asrt('INV-2', 'L3 覆盖数', len({r['L3业务对象'] for r in rows}), 59)
asrt('INV-3', '属性数合计', sum(int(r['属性数(去重)']) for r in rows), 1131)
s_final, s_base = set(alltabs_final), set(alltabs_base)
asrt('INV-4', '物理表集合 82（双向集合差 0/0）',
     f'{len(s_final - s_base)}/{len(s_base - s_final)}|{len(s_final)}', '0/0|82')
asrt('INV-5', '物理表清单逐行零改动',
     sum(1 for a, b in zip(rows, read_csv_text(git_show(f'20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv')))
         if a['物理表清单'] != b['物理表清单']), 0)
asrt('INV-8', '台账 L4-05~L4-09 已由 catalog-lead 销项 CLOSED（脚本不改写台账）',
     sum(1 for r in led if r['编号'] in CLOSED_EXPECT and r['状态'].startswith('CLOSED')), 5)
asrt('INV-6', '既有 25 行裁决逐行零改动（仅追加）',
     sum(1 for a, b in zip(dec[:25], read_csv_text(git_show(f'20261109_业务对象审核建模/产物/L4语义复核_裁决表.csv')))
         if a != b), 0)

# ---------------------------------------------------------------- 10. 修复记录（基线→终态确定性 diff）

def cell_diff(name, cols, base, final, item_of, evid_of):
    """逐格 diff。base/final 均为「按 cols 顺序的值列表」的行列表。"""
    out = []
    ci = {c: i for i, c in enumerate(cols)}
    for i, r in enumerate(final):
        if i >= len(base):
            out.append([item_of(i, dict(zip(cols, r))), f'{name}!新增行{i + 1}', '（无）',
                        '｜'.join(f'{c}={r[ci[c]]}' for c in cols if c in ('裁决', '判定', '实体', '来源B')),
                        evid_of(i, dict(zip(cols, r)))])
            continue
        for c in cols:
            if base[i][ci[c]] != r[ci[c]]:
                key = r[ci['L4逻辑实体']] if 'L4逻辑实体' in ci else r[ci[cols[0]]]
                out.append([item_of(i, dict(zip(cols, r))), f'{name}!{key}!{c}',
                            base[i][ci[c]], r[ci[c]], evid_of(i, dict(zip(cols, r)), c)])
    return out


repair = []
repair += cell_diff('L4定稿清单_59对象.csv', COLS, BASE_ROWS,
                    [[r[c] for c in COLS] for r in rows],
                    lambda i, r: 'F1 从属表清单回写' if r['从属表清单'] != BASE_ROWS[i][COLS.index('从属表清单')]
                    else ('F2 多源属性数重算' if r['多源属性数'] != BASE_ROWS[i][COLS.index('多源属性数')]
                          else 'F3/F4 属性清单重出'),
                    lambda i, r, c=None: (
                        f"M1/M2/M4 改判主从；该表已在本行物理表清单内，只登记从属，归并表数不变"
                        if c == '从属表清单' else
                        (f"口径＝物理表清单内字段英文名并集、出现在≥2张表的字段，按(库.表,英文名)去重、排除英文名空行"
                         if c == '多源属性数' else
                         f"分隔符 ; → {SEP}；去 [:40] 截断；中名按(库.表)双键取、空中名写英文名{NAN_SUFFIX}；"
                         f"条数 {len([x for x in r[c].split(SEP)])} == 声明 {r['属性数(去重)']}")))
repair += cell_diff('L4语义复核_裁决表.csv', DEC_COLS, BASE_DEC,
                    [[r[c] for c in DEC_COLS] for r in dec],
                    lambda i, r: 'F5 裁决表补第 26 行',
                    lambda i, r, c=None: (
                        'board_id 中名「模块表id」父表 mobile_db.tbl_mobile_cms_board 存在(25字段)；'
                        'today_id 中名「关联tbl_mobile_cms_weekbrand_today表的ID」所指父表在元数据中不存在；'
                        '两键互不指向，R-A12 公共结构字段不得作合并判据 → 保持独立'
                        if i >= 25 else ''))
repair += cell_diff('L4语义复核_同名异源登记.csv', REG_COLS, BASE_REG,
                    [[r[c] for c in REG_COLS] for r in reg],
                    lambda i, r: 'F6 同名异源补 1 组' if 'tbl_cms_outlets' in r['来源B'] else 'F4 品牌部跨库中名变体登记',
                    lambda i, r, c=None: (
                        '元数据表中文名同为「优品闪购表」；唯一英文字段 13/16，交集仅 id、并集 28；本次不改名'
                        if 'tbl_cms_outlets' in r['来源B'] else
                        '5 库 brand_unit 同名表字段中名不一致，按 barcode.brand_unit 为准，其余变体登记'))

# ---------------------------------------------------------------- 11. 落盘

write_csv(f'{OUT}/L4定稿清单_59对象.csv', COLS, [[r[c] for c in COLS] for r in rows])
write_csv(f'{OUT}/L4语义复核_裁决表.csv', DEC_COLS, [[r[c] for c in DEC_COLS] for r in dec])
write_csv(f'{OUT}/L4语义复核_同名异源登记.csv', REG_COLS, [[r[c] for c in REG_COLS] for r in reg])
write_csv(f'{AUD}/定稿净化_断言输出.csv', ['编号', '断言', '实测', '目标', '结论'], AS)
write_csv(f'{REPO}/03_审计/修复记录_MUL-123_定稿净化.csv',
          ['任务', '编号', '位置', '修复前', '修复后', '字段/数据证据'],
          [['MUL-123'] + x for x in repair])

n_fail = sum(1 for a in AS if a[4] == 'FAIL')
print(f'断言 {len(AS)} 条，FAIL {n_fail}')
for a in AS:
    if a[4] == 'FAIL':
        print('  FAIL', a)
print(f'修复记录 {len(repair)} 条')
sys.exit(1 if n_fail else 0)
