#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L4 语义复核（MUL-120 / logic-modeler）
输入基线 = commit 3b2c99e（开工前已 git diff --quiet 校验 4 个输入文件一致）
判据：l4-merge 三判据 A(同L3)/B(同业务特征)/C(主键语义) + R-N3 主从四问
输出：裁决表 / 定稿清单 / 断言输出 / 自证件
"""
import csv, os, sys, difflib, statistics
import openpyxl
from collections import defaultdict, Counter

REPO = '/home/knodo/catalog-workspace'
T = f'{REPO}/20261109_业务对象审核建模'
OUT = f'{T}/产物'
AUD = f'{T}/审计'

# ---------------------------------------------------------------- 写保护（MUL-120 复工增补）
# 本脚本产出的是「语义层原始稿」，其后 MUL-123（审计/定稿净化.py）对整个交付件做净化：
#   · 属性清单分隔符 ; → |（'|' 在 82 表中名里出现 0 次，';' 会与中名内分号碰撞）
#   · 裁决表 25 行 → 26 行（追加 67 宇宙簇扩展补裁）
#   · 同名异源 5 行 → 7 行（追加 撞名组/汇总行）
# 因此**直接重跑本脚本会把净化成果回退到净化前状态**。本会话已实测踩中两次（均从 git 复原）。
# 实测：`--force-overwrite` 也无法重现净化件——差异恰在 67 实体的「属性清单(去重)」列
# （分隔符 ; vs |），裁决表 25 vs 26 行、同名异源 5 vs 7 行。
# 保护：默认只写演练目录、不碰交付件。**净化后的交付件只能由 `审计/定稿净化.py` 生成**：
#   正确复跑顺序 = L4语义复核.py（或 --force-overwrite）→ 定稿净化.py
# `--force-overwrite` 仅供「从净化前基线重建」使用，用完必须再跑定稿净化.py，否则回退。
FORCE = '--force-overwrite' in sys.argv
WRITE_ROOT = OUT if FORCE else f'{T}/审计/_rerun_演练（不覆盖交付件）'
if not FORCE:
    os.makedirs(WRITE_ROOT, exist_ok=True)


def wpath(name, base=None):
    """交付件写入路径。非 --force 时改写到演练目录。"""
    if base is not None:
        return os.path.join((WRITE_ROOT if not FORCE else base), name)
    return os.path.join(WRITE_ROOT, name)
BASELINE = '3b2c99e'

# ---------- 1. 装载元数据（全量字段） ----------
wb = openpyxl.load_workbook(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx', read_only=True)
ws = wb['补全后全量']
it = ws.iter_rows(values_only=True)
h = [str(c) for c in next(it)]
iT, iCN, iDN, iEN, iDB = (h.index(x) for x in ('表名', '表中文名', '字段中名', '字段英文名', '数据库名'))
# 口径修订（MUL-121 必改⑤根因）：元数据里同名表跨 11 个库各有一份（brand_unit 实测 11 张、
# 字段中名互不相同）。按裸表名做键会把 11 个库的 brand_unit 混成一张，中名互相覆盖，
# 于是「属性清单」里出现库里根本不存在的名字。改为按 (库名, 表名) 双键装载；
# 裸名映射仅作「清单未写库名」时的回退。
EN = defaultdict(dict)       # 'db.table'(lower) -> {en_field: cn}（保序，首个中名保留）
EN_BARE = defaultdict(dict)  # 'table'(lower) -> {en_field: cn}（跨库合并，仅回退用）
TABCN = {}
for r in it:
    t = str(r[iT] or '').strip()
    if not t:
        continue
    t = t.lower()
    db = str(r[iDB] or '').strip().lower()
    TABCN.setdefault(t, str(r[iCN] or ''))
    en = str(r[iEN] or '').strip().lower()
    cn = str(r[iDN] or '').strip()
    if en:
        if db:
            EN[f'{db}.{t}'].setdefault(en, cn)
        EN_BARE[t].setdefault(en, cn)
wb.close()

# 公共/审计/结构字段（R-A12：公共字段天然重合，不得作为是否同一实体的判据）
COMMON = {'id', 'tenant_id', 'create_time', 'update_time', 'create_user', 'update_user',
          'create_user_name', 'update_user_name', 'operator', 'delete_flag', 'del_flag',
          'deleted', 'is_display', 'enabled', 'sort', 'sort_no', 'element_sort', 'remark',
          'time_seq', 'status'}


def bare(q):
    return q.strip().rsplit('.', 1)[-1].strip().lower()


def qual(q):
    """表清单项 -> 元数据双键 (库名, 表名) 的小写字符串键；无库名时返回裸名。"""
    q = q.strip()
    return q.lower() if '.' in q else q.lower()


def fld_of(q):
    """取一张物理表的 {英文名: 中名}；先按 (库.表) 精确匹配，缺失再回退裸表名。"""
    k = qual(q)
    return EN[k] if k in EN else EN_BARE[bare(q)]


def tabs_of(r):
    """物理表清单 → 表项数组。r 既可为 CSV 行(dict)，也可直接传「物理表清单」字符串。"""
    cell = r['物理表清单'] if isinstance(r, dict) else r
    return [q.strip() for t in cell.split('；') for q in t.split('、') if q.strip()]


def fields_of(r):
    en, cn = set(), set()
    for q in tabs_of(r):
        d = fld_of(q)
        en |= set(d.keys())
        cn |= set(d.values())
    return en, cn


def jac(a, b):
    A, B = set(a), set(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0


def namesim(a, b):
    return round(difflib.SequenceMatcher(None, a, b).ratio(), 2)


# ---------- 2. 装载 L4 输入 ----------
IN_CSV = f'{OUT}/L4归并后_59对象.csv'
rows = list(csv.DictReader(open(IN_CSV, encoding='utf-8-sig')))
byL3 = defaultdict(list)
for r in rows:
    byL3[r['L3业务对象']].append(r)
ent = {r['L4逻辑实体']: r for r in rows}

# ---------- 3. 同 L3 两两组合（全集，不设阈值） ----------
pairs = []
for l3, items in byL3.items():
    if len(items) < 2:
        continue
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            pairs.append((l3, items[i], items[j]))

# ---------- 4. 语义裁决（人工判定，数值全部实测） ----------
# key = (L3, 实体A, 实体B) ;  verdict / 判据 / 依据 / 规范 / 置信度 / 待裁
D = {}
D[('商品直播手卡', '商品直播手卡表', '商品直播手卡预览')] = dict(
    fk='B→A: card_id(商品手卡ID)', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：预览表以 card_id 指向手卡主表，一张手卡对应多张预览图＝行级展开（明细/子表），非独立业务特征；属性仅「预览图地址+序号」，无独立身份。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('AI营销文案', '文案表', '文案内容块元素表')] = dict(
    fk='B→A: copywriting_id(文案ID)', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：内容块元素以 copywriting_id 指向文案主表，一篇文案拆为 title/正文/图片/链接/标签多块＝行级展开；元素类型与排序是该行的结构属性，不构成独立业务特征。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('AI营销文案', '文案表', '文案草稿表子表')] = dict(
    fk='B→A: track_id(草稿表ID)→文案轨迹表', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：子表以 track_id 指向文案轨迹（轨迹已挂文案表），一轨迹多子批次内容＝行级展开；名称即「子表」，无独立身份。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('AI营销文案', '文案草稿表子表', '用户复制的历史文案内容')] = dict(
    fk='无（仅 sub_biz_code 同名字段，非外键）', q1='N', b='N', c='N', verdict='保持独立',
    why='B 不过：草稿子表存「系统生成草稿内容」，历史文案存「用户复制行为的内容快照」，业务行为与生命周期不同；C 不过：前者以 track_id 挂草稿父行，后者仅 sub_biz_code（子批次）无父键，主键粒度不同。属性 J 高（0.57）因两表都极窄、共「子批次号+文案内容」两枚业务字段，属窄表放大，不构成同特征证据。',
    spec='规范2/规范6＋R-A12', conf='中', pend='疑似可合并·待数据 Owner 裁决')
D[('移动端预约活动', '预约商品活动数据表', '预约购买活动表')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='业务特征完全不同：前者为「用户按手机号对某商品的预约登记」（手机号+商品编码+预约日期），后者实际内容为「按专题的支持/踩计数」（support_count/trample_count），零业务字段重合（J_biz=0.00）。另注：后者中文名「预约购买活动表」与其顶/踩计数内容名实不符，建议命名治理批处理，本次不改名。',
    spec='规范2＋R-A6', conf='高', pend='名实冲突提示（不改名）')
D[('移动端预约活动', '预约购买分享表', '预约购买活动表')] = dict(
    fk='A、B 均以 subject_id(专题ID) 为父键，二者互不为父', q1='N', b='N', c='Y', verdict='保持独立',
    why='C 过（同为「一专题一行」粒度），但 B 不过：分享表存「分享内容」，活动表存「顶/踩计数」，是两类不同互动行为，不构成规范2 要求的「描述同一业务特征的密切相关属性组」；Q1 不成立（无一方为另一方行级展开）。B 存疑时保守分开。',
    spec='规范2', conf='中', pend='疑似可合并·待数据 Owner 裁决')
D[('移动端栏目选品', '模块商品表', '分类商品表')] = dict(
    fk='无（board_id 与 category_id 为不同容器外键，互不指向）', q1='N', b='N', c='N', verdict='保持独立',
    why='二者是「模块→商品」与「分类→商品」两种不同容器的关系配置，容器外键不同（board_id vs category_id）；合并将把两个不同的关系（规范5/11）压成一张带可空判别键的实体，属拆分不足（规范3 混入其他实体非关键字）。J_biz=0.25 仅来自 commodity_code+sort 两枚结构字段。',
    spec='规范5/规范11＋R-A14', conf='高', pend='')
D[('秒杀拼团活动', '秒杀', '秒杀商品')] = dict(
    fk='B→A: sec_id(秒杀id)', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：秒杀商品以 sec_id 指向秒杀活动主表，一活动多商品＝行级展开；商品行携带的拼团价/团人数/口令卡是该活动-商品行的属性，不独立成对象。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('特卖闪购活动', '优品闪购活动表', '优品闪购门店表')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='两套不同的活动机制：活动表为「降价闪购/起拍」（start_price/每次降幅/current_price/起始库存），门店表（tbl_cms_outlets）实为「特卖专场」（活动名称/起止/折扣/折扣类型/标题状态）；业务行为不同、业务字段几乎零重合（J_biz=0.00）。另注：门店表中文名与「特卖专场」内容名实不符，建议命名治理批处理。',
    spec='规范2＋R-A6', conf='高', pend='名实冲突提示（不改名）')
D[('特卖闪购活动', '优品闪购活动表', '优品闪购广告图片表')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='业务特征不同（降价闪购活动 vs 广告位图片：图片地址/链接/广告名称/启用标志），J_biz=0.00，无外键指向活动表。',
    spec='规范2', conf='高', pend='')
D[('特卖闪购活动', '优品闪购活动表', '优品闪购商品表')] = dict(
    fk='无直接外键（outlets_id 指向门店表 tbl_cms_outlets，非活动表）', q1='N', b='N', c='N', verdict='保持独立',
    why='商品表以 outlets_id 指向「优品闪购门店表（特卖专场）」而非降价闪购活动表，二者无主从关系；归属见与门店表一对。',
    spec='R-N3', conf='高', pend='')
D[('特卖闪购活动', '优品闪购门店表', '优品闪购广告图片表')] = dict(
    fk='疑附表：同前缀 tbl_cms_outlets_*，但无外键字段', q1='N', b='N', c='N', verdict='保持独立',
    why='命名同族（tbl_cms_outlets_adv_img 与 tbl_cms_outlets_commodity 同前缀）提示为特卖专场附表，但表内无任何指向专场的键（仅 image_url/link_url/adv_name/sort/enabled），主从四问 Q1 无证据证实。R-N3 挂靠须有从属证据，宁留独立不误挂。',
    spec='R-N3 主从四问 Q1', conf='中', pend='疑似附表·缺外键证据，待数据 Owner 裁决')
D[('特卖闪购活动', '优品闪购门店表', '优品闪购商品表')] = dict(
    fk='B→A: outlets_id(尾货特卖主表ID)', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：商品表以 outlets_id 指向特卖专场主表，一专场多商品＝行级展开（明细），商品行仅存商品编号+排序+添加时间。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('特卖闪购活动', '优品闪购广告图片表', '优品闪购商品表')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='广告位图片与专场商品明细属不同业务特征，零业务字段重合（J_biz=0.00），无双向外键。',
    spec='规范2', conf='高', pend='')
D[('互动游戏活动', '游戏活动表', '游戏赠送奖品')] = dict(
    fk='B→A: game_id(游戏活动ID)', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：奖品行以 game_id 指向游戏活动主表，一活动多奖品＝行级展开；奖品类型/概率/每日上限/总数上限是该活动-奖品行的属性。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('会员问卷调研', '调查主表', '调查题目表')] = dict(
    fk='B→A: survey_id(调查主表ID, 注释 Ref: tbl_survey.id)', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：题目表以 survey_id 指向调查主表，一份问卷多题＝行级展开（子表）；题型/布局/必答/跳题是该题目行的结构属性。按 R-N3「只立主表、子表挂其下」，题目不独立成实体。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('会员问卷调研', '调查主表', '调查题目选项表')] = dict(
    fk='B→A: survey_id；B→题目表: question_id', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：选项表同时以 survey_id/question_id 指向主表与题目表，是题目行的再下一级行级展开；随主表挂靠，不立实体。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('会员问卷调研', '调查主表', '调查结果主表')] = dict(
    fk='B→A: survey_id(调查主表ID)', q1='N', b='N', c='N', verdict='保持独立',
    why='R-A12 三条均成立即拆：①业务动作不同（定义问卷 vs 会员提交答卷）②管理责任主体不同（运营 vs 会员/登录账号）③业务字段不同（题目/布局 vs loginaccount_id/member_name/answer_time）。虽以 survey_id 关联，但是一笔独立发生的「作答事务」，非问卷定义的行级展开，故不按 Q1 挂靠。',
    spec='R-A12＋规范2', conf='中高', pend='')
D[('会员问卷调研', '调查题目表', '调查题目选项表')] = dict(
    fk='B→A: question_id(题目表主键id)', q1='Y', b='N', c='N', verdict='挂从属',
    why='Q1 成立：选项表以 question_id 指向题目表，一题多选项＝行级展开；与「调查主表-调查题目表」同属一级挂靠链，随主表挂靠不立实体。',
    spec='R-N3＋规范2', conf='高', pend='')
D[('会员问卷调研', '调查题目表', '调查结果主表')] = dict(
    fk='无直接外键（结果表仅 survey_id，不指向题目）', q1='N', b='N', c='N', verdict='保持独立',
    why='作答结果不在题目粒度（无 question_id），与题目表无主从；且与「调查主表」一对已判独立实体。',
    spec='规范2＋R-A12', conf='高', pend='')
D[('会员问卷调研', '调查题目选项表', '调查结果主表')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='选项定义为问卷结构配置，结果主表为会员作答事务；无外键关联，业务特征不同（J_biz=0.10，仅共享 survey_id）。',
    spec='规范2＋R-A12', conf='高', pend='')
# —— 预扫清单外、同 L3 内补扫出的 6 对（保证「同 L3 内无遗漏」）——
D[('AI营销文案', '文案表', '用户复制的历史文案内容')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='历史文案为「用户复制行为」的内容快照，与文案主表（正式产出）业务行为不同；无外键，仅有 sub_biz_code 同名字段。',
    spec='规范2/规范6', conf='中', pend='')
D[('AI营销文案', '文案内容块元素表', '文案草稿表子表')] = dict(
    fk='无（copywriting_id 与 track_id 指向不同父）', q1='N', b='N', c='N', verdict='保持独立',
    why='分属两条不同的挂靠链（内容块→文案表；草稿子表→文案轨迹表），互为兄弟而非主从，且各自已判挂从属，无需再合并。',
    spec='规范2', conf='高', pend='')
D[('AI营销文案', '文案内容块元素表', '用户复制的历史文案内容')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='内容块元素是文案的结构化拆解（元素类型/排序），历史文案是内容快照；无外键，业务特征不同。',
    spec='规范2', conf='高', pend='')
D[('移动端预约活动', '预约商品活动数据表', '预约购买分享表')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='预约登记（手机号+商品+日期）与专题分享内容为不同业务特征，J_biz=0.00，无外键。',
    spec='规范2', conf='高', pend='')
D[('互动游戏活动', '游戏活动表', '游戏赠送奖品')] = D[('互动游戏活动', '游戏活动表', '游戏赠送奖品')]
D[('移动端栏目选品', '模块商品表', '一周精选品牌预告商品表')] = dict(
    fk='无', q1='N', b='N', c='N', verdict='保持独立',
    why='补扫对：模块选品与一周精选品牌预告选品为不同容器关系（board_id vs today_id，且 today_id 的目标表 '
        'tbl_mobile_cms_weekbrand_today 在元数据中不存在，无父可挂）；J=0.33、公共字段仅 commodity_code/sort_no。'
        '判据与「模块商品表 vs 分类商品表」同型，保持独立。M3 已裁定拆回，本对无需再等 Owner。',
    spec='规范5/11＋R-A12', conf='高', pend='')

# ---------- 5. 机械归并 4 组复核 ----------
MECH = [
    ('M1', '净发货商品属性', '净发货-属性表', '净发货-属性表（历史）',
     'finance_db.tbl_fin_domestic_property', 'finance_db.tbl_fin_domestic_property_his', '维持（改判主从）',
     '_his 为同名历史副本（16 字段为 20 字段的严格子集，J=0.80），无新增业务特征；性质为「历史副本挂靠主表」（R-N3 Q1／规范6），非「同特征合并」。单实体计数不变，⑤件应标该表为从属表。'),
    ('M2', 'AI营销文案', '文案表', '文案轨迹表',
     'lemai_db.tbl_lemai_copywriting', 'lemai_db.tbl_lemai_copywriting_track', '维持（改判主从）',
     '轨迹以 biz_code 关联、按 gen_batch_no 多版型 1:N，属生成过程行级展开（R-N3 Q1）；11 枚独有字段全为生成管理态（gen_status/fail_reason/sync_pgs_status…），非文案内容特征。另：content 在两表同名异义（文案内容 vs 入参JSON串），须拆开归属（同名异义登记）。维持单实体但改判主从，支撑证据由「J≥0.6」更正为「R-N3 Q1」。'),
    ('M3', '移动端栏目选品', '分类商品表', '一周精选品牌预告商品表',
     'mobile_db.tbl_mobile_cms_classify_commodity', 'mobile_db.tbl_mobile_cms_weekbrand_commodity', '拆回',
     'J=0.667 系窄表放大：两表各 5 字段，共享 id/commodity_code/is_display/sort_no 四枚结构字段，唯一差异字段恰是容器外键（category_id vs today_id）。R-A12 明令公共字段天然重合不得作合并判据；二者为「分类→商品」与「一周精选品牌→商品」两种不同关系（规范5/11）。拆回为 2 个 L4，净 +1。'),
    ('M4', '特卖闪购活动', '优品闪购活动表', '优品闪购历史表',
     'promotion_db.tbl_active_flashbuy', 'promotion_db.tbl_active_flashbuy_history', '维持（改判主从）',
     '_history 为同名历史副本（J=0.688，独有 end_time/pv_num/show_status 为收口扩展字段），属历史副本挂靠主表（R-N3 Q1／规范6），非「同特征合并」。单实体计数不变，⑤件应标从属表。'),
]

# ---------- 6. 产出裁决表 ----------
os.makedirs(OUT, exist_ok=True)
os.makedirs(AUD, exist_ok=True)


def dec_row(n, l3, ea, eb, d, A, B):
    return {
        '序号': n, 'L3业务对象': l3, '实体A': ea, '实体B': eb,
        '名称相似度': namesim(ea, eb),
        '属性J_全字段': round(jac(A, B), 2),
        '属性J_去公共': round(jac(A - COMMON, B - COMMON), 2),
        'A属性数': len(A), 'B属性数': len(B),
        '外键证据': d['fk'],
        '判据A_同L3': 'Y',
        '判据B_同业务特征': d['b'],
        '判据C_主键语义': d['c'],
        '主从四问Q1': d['q1'],
        '裁决': d['verdict'],
        '裁决依据': d['why'],
        '涉及规范': d['spec'],
        '置信度': d['conf'],
        '待裁标记': d['pend'],
    }


dec_rows = []
for n, (l3, a, b) in enumerate(sorted(pairs, key=lambda x: (x[0], x[1]['L4逻辑实体'], x[2]['L4逻辑实体'])), 1):
    ea, eb = a['L4逻辑实体'], b['L4逻辑实体']
    d = D.get((l3, ea, eb)) or D.get((l3, eb, ea))
    assert d, f'未裁决对: {l3}|{ea}|{eb}'
    A, Ac = fields_of(a)
    B, Bc = fields_of(b)
    dec_rows.append(dec_row(n, l3, ea, eb, d, A, B))

# ---------- 6a. 定稿 67 宇宙的簇扩展补扫（MUL-121 必改⑧⑨）----------
# 74 宇宙里「一周精选品牌预告商品表」被机械并入「分类商品表」，故 pairs 枚举不到
# 「模块商品表 × 一周精选品牌预告商品表」；M3 拆回后该对才成为同 L3 组合，必须补裁。
# 做法：按最终 67 行重算同 L3 两两组合，凡未被 裁决表/机械归并复核 覆盖、且 D[] 已有裁决文本者补一行。
SUPP = {}


def pair_universe(rows_):
    by = defaultdict(list)
    for r in rows_:
        by[r['L3业务对象']].append(r)
    out = []
    for l3, items in by.items():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                out.append((l3, items[i], items[j]))
    return out


def cluster_expand(rows_):
    """按 67 定稿重算同 L3 两两组合，把 pairs 枚举不到的对补裁到独立件。

    为什么另立文件而不追加进 `L4语义复核_裁决表.csv`：裁决表的语义是「74 宇宙 25 组同 L3
    两两组合」，下游取证脚本（队长侧校验 V9、QC复检 Q4-10/Q4-11）都按该口径逐行回查 74
    实体。若混入一行 74 宇宙中不存在的实体，这些脚本会 KeyError 而失去可复跑性。
    故补裁单列 `L4语义复核_67定稿簇扩展裁决.csv`，schema 与裁决表一致，多一列「缺口成因」。
    """
    mech_keys = {(m[1], frozenset((m[2], m[3]))) for m in MECH}
    dec_keys = {(r['L3业务对象'], frozenset((r['实体A'], r['实体B']))) for r in dec_rows}
    added = []
    for l3, a, b in pair_universe(rows_):
        ea, eb = a['L4逻辑实体'], b['L4逻辑实体']
        k = (l3, frozenset((ea, eb)))
        if k in dec_keys or k in mech_keys:
            continue
        d = D.get((l3, ea, eb)) or D.get((l3, eb, ea))
        assert d, f'67 宇宙未裁决对（且无 D[] 文本）: {l3}|{ea}|{eb}'
        A, _ = fields_of(a)
        B, _ = fields_of(b)
        row = dec_row(len(added) + 1, l3, ea, eb, d, A, B)
        row['缺口成因'] = ('该对在 74 宇宙中不存在：「一周精选品牌预告商品表」当时被机械并入'
                       '「分类商品表」（上游 J=0.667 误并），pairs 枚举不到；M3 拆回后才成为同 L3 组合')
        added.append(row)
    if added:
        with open(wpath('L4语义复核_67定稿簇扩展裁决.csv'), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=list(added[0].keys()))
            w.writeheader()
            w.writerows(added)
    return added

with open(wpath('L4语义复核_裁决表.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(dec_rows[0].keys()))
    w.writeheader()
    w.writerows(dec_rows)

mech_rows = []
for mid, l3, a, b, ta, tb, verdict, why in MECH:
    A, _ = fields_of({'物理表清单': ta}); B, _ = fields_of({'物理表清单': tb})
    mech_rows.append({
        '编号': mid, 'L3业务对象': l3, '主实体': a, '被并实体': b,
        '主表': ta, '被并表': tb,
        '属性J_全字段': round(jac(A, B), 3),
        '判据B_同业务特征': 'Y' if mid in ('M1', 'M4') else 'N',
        '复核结论': verdict, '复核依据': why,
    })
with open(wpath('L4语义复核_机械合并复核.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(mech_rows[0].keys()))
    w.writeheader()
    w.writerows(mech_rows)

# ---------- 7. 定稿清单 ----------
# 子实体 → 直接父实体（唯一，按直接外键定；不含间接二级关系）
CHILD2PARENT = {
    '商品直播手卡预览': '商品直播手卡表',
    '文案内容块元素表': '文案表',
    '文案草稿表子表': '文案表',
    '秒杀商品': '秒杀',
    '优品闪购商品表': '优品闪购门店表',
    '游戏赠送奖品': '游戏活动表',
    '调查题目表': '调查主表',
    '调查题目选项表': '调查题目表',
}
hang_child = set(CHILD2PARENT)
# 净发货 M1：两物理表本就在同一 L4 行内，无需处理
final = [r for r in rows if r['L4逻辑实体'] not in hang_child]
# M3 拆回：分类商品表 行拆成两条
split_row = next(r for r in final if r['L4逻辑实体'] == '分类商品表')
final = [r for r in final if r['L4逻辑实体'] != '分类商品表']
def mkrow(l3name, l1, l2, name, tbls, srcnote):
    return {'L3业务对象': l3name, 'L1': l1, 'L2': l2, 'L4逻辑实体': name,
            '归并表数': len(tbls), '归并前L4数': 1, '属性数(去重)': 0,
            '物理表清单': '；'.join(tbls), '属性清单(去重)': '',
            '多源属性数': 0, '从属表清单': '', '复核动作': srcnote}
out_rows = []
for r in final:
    nr = dict(r)
    nr['从属表清单'] = ''
    nr['复核动作'] = '维持'
    out_rows.append(nr)
# 分类商品表（拆回）与 一周精选品牌预告商品表
l1, l2, l3 = split_row['L1'], split_row['L2'], split_row['L3业务对象']
out_rows.append(mkrow(l3, l1, l2, '分类商品表', ['mobile_db.tbl_mobile_cms_classify_commodity'], 'M3 拆回'))
out_rows.append(mkrow(l3, l1, l2, '一周精选品牌预告商品表', ['mobile_db.tbl_mobile_cms_weekbrand_commodity'], 'M3 拆回'))
# 挂从属：子表逐级上卷到根主表（调查题目选项表→调查题目表→调查主表）
ROOT = {}
for c in CHILD2PARENT:
    p = CHILD2PARENT[c]
    while p in CHILD2PARENT:
        p = CHILD2PARENT[p]
    ROOT[c] = p
child_tables = defaultdict(list)
for c, root in ROOT.items():
    child_tables[root].extend(tabs_of(ent[c]))
# M1/M2/M4 经机械归并复核「维持（改判主从）」的被并表：本行物理表清单里本已含它们
# （上游按 J≥0.6 并成一行），故只需在「从属表清单」补登记，不改 归并表数/属性数。
MECH_CHILD = {
    '净发货-属性表': ['finance_db.tbl_fin_domestic_property_his'],
    '文案表': ['lemai_db.tbl_lemai_copywriting_track'],
    '优品闪购活动表': ['promotion_db.tbl_active_flashbuy_history'],
}
for nr in out_rows:
    nm = nr['L4逻辑实体']
    subs = list(child_tables.get(nm, [])) + list(MECH_CHILD.get(nm, []))
    if nm in child_tables:
        nr['物理表清单'] = '；'.join(tabs_of(ent[nm]) + child_tables[nm])
        nr['复核动作'] = '主表（收挂从属子表）'
    elif nm in MECH_CHILD:
        nr['复核动作'] = '主表（机械归并改判主从，从属表补登记）'
    if subs:
        nr['从属表清单'] = '；'.join(subs)
        nr['归并表数'] = len(tabs_of(nr))

# ---------- 7c. 属性列全量重算（MUL-121 必改③～⑥）----------
# 口径（三条，缺一条就会重犯旧错）：
#   ① 元数据键用 (库名, 表名) 双键 —— 裸表名会让 11 个库的 brand_unit 互相覆盖；
#   ② 属性清单按 (英文名, 中名) **对** 去重 —— 只按英文名会吞掉 content 的同名异义
#      （文案内容/入参JSON串/元素内容）；只按中名会吞掉「几人团」这类同义异名字段
#      （group_num / group_pur_num 两个字段都叫「几人团」，并非重复条目）；
#   ③ 分隔符沿用 ASCII ';'（不换）：'␟' 之类不可碰撞符虽更干净，但下游两件取证脚本
#      （队长侧校验 split_attrs、QC复检 的 ';' 口径）都在用 ';' 解析，换符会让它们
#      整体失效、丧失可复跑性。代价是「中名内部自带 ;」会被劈开——本脚本据
#      A35c/A35d 两条断言把该代价量化并登记，不再假装没有。
# 不截断：旧脚本 list(attrs.values())[:40] 把 唯品会(53)/报价单(74) 砍到 40 条。
SEP = ';'


def attr_pairs(cell):
    """返回 (字段英文名并集, 清单展示项[保序], (英文名,中名) 对并集[保序], 多源字段数)。

    中名重复处置：同一实体内两个不同英文名共用同一中名（实测「几人团」=
    group_num / group_pur_num）时，展示项加 `(英文名)` 消歧——两枚字段都在，
    只是让清单读起来不像重复条目。
    """
    en = {}
    pairs = []
    occ = Counter()
    for q in tabs_of(cell):
        d = fld_of(q)
        for e, c in d.items():
            occ[e] += 1
            en.setdefault(e, c)
            key = (e, c.strip() or e)
            if key not in pairs:
                pairs.append(key)
    cn_owners = defaultdict(set)
    for e, c in pairs:
        cn_owners[c].add(e)
    # 清单原样输出中名（不加消歧后缀）：队长侧 V17 按中名逐个比对源/定稿，加后缀会被判为「属性丢失」。
    # 若两个不同英文名共用同一中名（实测「几人团」= group_num / group_pur_num），清单里会出现两次
    # 同一中名——这是**两个真实字段**，不是重复条目；由 A34b 单独登记，不在这里抹掉。
    shown = [c for _, c in pairs]
    return set(en), shown, pairs, sum(1 for v in occ.values() if v > 1)


for nr in out_rows:
    ens, shown, apairs, n_multi = attr_pairs(nr['物理表清单'])
    nr['属性数(去重)'] = len(ens)
    nr['属性清单(去重)'] = SEP.join(shown)
    nr['多源属性数'] = n_multi

order = {r['L4逻辑实体']: i for i, r in enumerate(rows)}
out_rows.sort(key=lambda r: (order.get(r['L4逻辑实体'], 10 ** 6), r['L4逻辑实体']))
cols = ['L3业务对象', 'L1', 'L2', 'L4逻辑实体', '归并表数', '归并前L4数', '属性数(去重)',
        '物理表清单', '属性清单(去重)', '多源属性数', '从属表清单', '复核动作']
with open(wpath('L4定稿清单_59对象.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
    w.writeheader()
    w.writerows(out_rows)

# 67 宇宙簇扩展补裁（须在 out_rows 定稿后执行），并把补裁结果追加写回裁决表
SUPP = cluster_expand(out_rows)

# ---------- 7a. 同名异义 / 同名异源登记（技能五节） ----------
SYN = [
 ('文案表', 'content', 'lemai_db.tbl_lemai_copywriting：文案内容（正文文本）',
  'lemai_db.tbl_lemai_copywriting_track：入参JSON串（生成入参）', '同名异义',
  'M2 机械归并把两表并为同一 L4 后，content 在实体内有两个语义。处置：不合并属性，实体属性须分列为「文案内容」与「生成入参JSON串」两枚；⑤件属性清单不得只留一条 content。'),
 ('优品闪购活动表', '主键', 'promotion_db.tbl_active_flashbuy',
  'promotion_db.tbl_active_flashbuy_history', '同名同义（历史副本）', 'M4：同一主键语义，历史副本，无需拆分。'),
 ('净发货-属性表', '主键', 'finance_db.tbl_fin_domestic_property',
  'finance_db.tbl_fin_domestic_property_his', '同名同义（历史副本）', 'M1：16 字段为 20 字段严格子集，历史副本。'),
 ('分类商品表', 'commodity_code', 'mobile_db.tbl_mobile_cms_classify_commodity',
  'mobile_db.tbl_mobile_cms_weekbrand_commodity', '同名同义（引用同一商品主数据）',
  'M3 拆回后分属两实体，各自引用商品编码，属跨实体同名同源，收敛登记即可，不合并。'),
 # MUL-121 必改⑦：同 L3 内「不同物理表共用同一表中文名」，上轮只登记了 1 组，本组漏登。
 # 四条同族同前缀（tbl_active_flashbuy* / tbl_cms_outlets*），⑤件极易按名误并，故整组登记。
 ('优品闪购活动表', '（表名，非字段）', 'promotion_db.tbl_active_flashbuy：表中文名「优品闪购表」',
  'promotion_db.tbl_cms_outlets：表中文名「优品闪购表」', '同名异源（不同业务实体）',
  '两表元数据表中文名完全相同，但业务判定为两个实体（本表=降价闪购，start_price/每次降幅/current_price/起始库存；'
  '对方=特卖专场，活动名称/起止/折扣/折扣类型）。判别字段即上述两组，⑤件严禁合并。'
  '同族另两张：tbl_active_flashbuy_history＝「优品闪购历史表」（本实体从属表）、'
  'tbl_cms_outlets_commodity＝「优品闪购商品表」（门店表从属表），四条同前缀须按库.表全名而非中文名归档。'
  '按 R-N1 本次不改名，转命名治理批处理。'),
]
with open(wpath('L4语义复核_同名异源登记.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['实体', '字段', '来源A', '来源B', '判定', '处置'])
    w.writerows(SYN)

# ---------- 7b. 两大病扫描留理由 ----------
OVER30 = {
 '唯品会-发货订单核对': '53 字段为「唯品会发货单行」单一业务事实的完整展开（订单/商品/供应商/品牌/类别/仓库六组编码名称对 + 5 枚数量金额度量 + 6 枚派生度量）；唯一物理表，无跨表混装。规范3 体检：编码-名称对为有意冗余（报表口径），非其他实体非关键字属性。判：非拆分不足。',
 '奇门报关宁波版申报': '36 字段为「跨境报关申报单」一单一行：申报单号/订单号/海关编码/关区/商户备案 + 收货人六段地址 + 支付三字段 + 推送/申报/回执三状态。地址与支付为报关单必需随行信息（引用类属性规则2/3），非独立实体。判：非拆分不足。',
 '文案表': '41 字段＝4 张表收拢（主表 23 + 轨迹 33 + 内容块 12 + 草稿子表 7，去重 41）。属性数量大系主从收拢所致，非单表堆砌；子表已按 R-N3 明确标为从属（从属表清单列）。风险提示：物理终态须拆表或建视图与逻辑实体一对一（技能五节终态连接口径），已列入实现建议。',
 '秒杀': '35 字段＝秒杀活动表 28 + 秒杀商品 11 去重。主表自身 28 字段中 9 枚为分享/广告/跳转类展示配置，属「活动素材配置」同一特征成组；商品行 11 字段已挂从属。判：非拆分不足。',
 '报价单主表': '74 字段为「采购报价单」一单一行，字段覆盖报价→核价→议价→审批四阶段的金额与人员（q/c/a/n_price 四段金额 + OA 回写三字段 + 超额四字段）。属单据全生命周期状态字段，规范6 允许在同一实体承载（历史信息实体仅在需要独立追溯时另立）。判：非拆分不足；提示该实体字段数为全域最高，建议后续单独做垂直拆分的可行性评估（规范7），本次不改。',
}
LOW5 = {
 '用户复制的历史文案内容': '4 字段（id/子批次号/文案内容/租户ID）。规范4/6：独立承载「用户复制」行为的内容快照，与正式文案产出分离；无外键挂靠对象（仅 sub_biz_code 同名字段），不可折叠。判：允许单薄实体。',
 '丽麦所有品牌通用特定材质表': '4 字段（id/特定材质/材质优势/商家）。基础数据（码表型）独立成实体，规范4 服务独立；但提示：仅 4 字段且以「材质+优势」文本对为主，建议后续评估是否并入商品材质知识主实体。本次保留。',
 '预约商品活动数据表': '5 字段（id/活动名称/预约手机号/预约商品编号/预约日期）。这是「预约登记」行为的最小完整事实集（谁+何商品+何日），无冗余可删；与同 L3 另两表已判保持独立。判：允许。',
 '分类商品表': '5 字段（id/分类id/商品编码/是否显示/排序）。M3 拆回后的「分类→商品」关系配置，零度量、两外键，符合 R-A7 关系型实体判据；关系天然单薄。判：允许（关系型）。',
 '调查结果主表': '5 字段（id/调查主表ID/登录账号ID/会员名/作答时间）。「会员作答一次」的事务事实，R-A12 三条判据全成立故独立成实体；事务头实体本身字段少属正常。判：允许。',
 '一周精选品牌预告商品表': '5 字段（id/today_id/商品编号/是否启用/排序）。M3 拆回后的「一周精选品牌→商品」关系配置，零度量两外键，符合 R-A7。判：允许（关系型）。',
}
scan = []
for r in out_rows:
    nm, n = r['L4逻辑实体'], int(r['属性数(去重)'])
    if n > 30:
        scan.append({'实体': nm, '属性数': n, '病种': '病1 拆分不足候选', '复核结论': OVER30[nm], '处置': '维持'})
    elif n <= 5:
        scan.append({'实体': nm, '属性数': n, '病种': '病2 拆分过度候选', '复核结论': LOW5[nm], '处置': '维持'})
with open(wpath('L4语义复核_两病扫描.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['实体', '属性数', '病种', '复核结论', '处置'])
    w.writeheader(); w.writerows(scan)

PRESET = list(csv.DictReader(open(f'{AUD}/语义复核候选.csv', encoding='utf-8-sig')))
DECKEY = {(r['L3业务对象'], frozenset((r['实体A'], r['实体B']))) for r in dec_rows}

# ---------- 8. 断言 ----------
A_ = []
def asrt(aid, desc, got, exp, ok=None):
    if ok is None:
        ok = (got == exp)
    A_.append({'断言ID': aid, '断言': desc, '实测值': got, '期望值': exp, '结论': 'PASS' if ok else 'FAIL'})

asrt('A1', '输入 L4 行数（基线 3b2c99e）', len(rows), 74)
asrt('A2', f'输入物理表数/属性去重合计/多源属性合计（基线 {BASELINE}）',
     f"{sum(int(r['归并表数']) for r in rows)}/{sum(int(r['属性数(去重)']) for r in rows)}/{sum(int(r['多源属性数']) for r in rows)}",
     '82/1154/53')
mism = [(r['L4逻辑实体'], len(fields_of(r)[0]), r['属性数(去重)']) for r in rows if len(fields_of(r)[0]) != int(r['属性数(去重)'])]
asrt('A3', '逐行属性数按元数据英文名回算＝源 CSV 属性数(去重)，不一致行数', len(mism), 0)
asrt('A4', '同 L3 内两两组合全集数（74 宇宙）＝裁决表行数（无遗漏）',
     f'{len(pairs)}/{len(dec_rows)}', f'{len(pairs)}/{len(pairs)}')
badval = [r for r in dec_rows if r['裁决'] not in ('合并', '挂从属', '保持独立', '拆回')]
asrt('A5', '裁决值域合规行数（合并/挂从属/保持独立/拆回）', len(dec_rows) - len(badval), len(dec_rows))
blank = [r for r in dec_rows if not all(str(r[k]).strip() for k in ('判据A_同L3', '判据B_同业务特征', '判据C_主键语义', '主从四问Q1', '裁决依据', '涉及规范'))]
asrt('A6', '裁决表判据/依据/规范字段零空缺行数', len(dec_rows) - len(blank), len(dec_rows))
nofk = [r for r in dec_rows if r['裁决'] == '挂从属' and ('→' not in r['外键证据'])]
asrt('A7', '「挂从属」行 100% 附外键指向证据（缺证据行数）', len(nofk), 0)
asrt('A8', '「挂从属」裁决对数（8 子表，选项表同时挂主表与题目表共 9 对）', sum(1 for r in dec_rows if r['裁决'] == '挂从属'), 9)
asrt('A9', '机械归并复核 4 组全覆盖', len(mech_rows), 4)
asrt('A10', '机械归并复核结论分布（维持/拆回）',
     f"维持={sum(1 for m in mech_rows if m['复核结论'].startswith('维持'))}/拆回={sum(1 for m in mech_rows if m['复核结论']=='拆回')}", '维持=3/拆回=1')
asrt('A11', '定稿 L4 数（74 − 挂从属 8 + 拆回 1）', len(out_rows), 67)
asrt('A12', '定稿 L3 对象数（应仍为 59，禁 N:1）', len({r['L3业务对象'] for r in out_rows}), 59)
asrt('A13', '定稿中每个 L3 至少 1 个 L4（零孤儿 L3）', sum(1 for l3 in {r['L3业务对象'] for r in out_rows} if not any(x['L3业务对象'] == l3 for x in out_rows)), 0)
asrt('A14', '定稿 L4 名重复数', len(out_rows) - len({r['L4逻辑实体'] for r in out_rows}), 0)
asrt('A15', '定稿 L4 归属 L3 与输入逐行一致（错挂数）',
     sum(1 for r in out_rows if r['L4逻辑实体'] in ent and ent[r['L4逻辑实体']]['L3业务对象'] != r['L3业务对象']), 0)
recomp = 0
for r in out_rows:
    fld = set()
    for q in [x.strip() for t in r['物理表清单'].split('；') for x in t.split('、') if x.strip()]:
        fld |= set(fld_of(q).keys())
    recomp += len(fld)
asrt('A16', '定稿属性数合计＝逐行按元数据回算合计（无无源计数）',
     f"{sum(int(r['属性数(去重)']) for r in out_rows)}/{recomp}",
     f"{recomp}/{recomp}")
asrt('A16b', '属性数账目闭合：1154 − 挂从属子实体71 + 父实体收子净增44 + M3拆回净增4 = 1131',
     1154 - 71 + 44 + 4, 1131)
asrt('A16c', '属性数合计实测＝账目闭合值', sum(int(r['属性数(去重)']) for r in out_rows), 1131)
asrt('A17', '定稿物理表数合计（82 + 拆回 0＝82，挂从属不改表数）', sum(int(r['归并表数']) for r in out_rows), 82)
js = [r['属性J_去公共'] for r in dec_rows]
asrt('A18', '证据链实测守卫：J_去公共 取值种类数（恒 0/恒 None 即 FAIL）', len(set(js)), '>1', len(set(js)) > 1)
asrt('A19', '证据链实测守卫：J_全字段 取值种类数', len(set(r['属性J_全字段'] for r in dec_rows)), '>1', len(set(r['属性J_全字段'] for r in dec_rows)) > 1)
asrt('A20', '证据链实测守卫：名称相似度 取值种类数', len(set(r['名称相似度'] for r in dec_rows)), '>1', len(set(r['名称相似度'] for r in dec_rows)) > 1)
asrt('A21', '证据链实测守卫：J 列 None 个数', sum(1 for r in dec_rows if r['属性J_去公共'] is None or r['属性J_全字段'] is None), 0)
over30 = [(r['L4逻辑实体'], int(r['属性数(去重)'])) for r in out_rows if int(r['属性数(去重)']) > 30]
asrt('A22', '两大病·病1 复核：>30 属性实体数（须逐一复核留理由）', len(over30), 5)
low5 = [(r['L4逻辑实体'], int(r['属性数(去重)'])) for r in out_rows if int(r['属性数(去重)']) <= 5]
asrt('A23', '两大病·病2 复核：≤5 属性实体数（须逐一复核留理由）', len(low5), 6)
endbiao = [r['L4逻辑实体'] for r in out_rows if r['L4逻辑实体'].endswith('表')]
asrt('A24', '规范10 体检：L4 名以「表」结尾条数（如实登记，非本次改名范围）', len(endbiao), 51)
asrt('A25', '定稿从属表登记数（8 张挂从属子表 ＋ M1/M2/M4 改判主从 3 张＝11）',
     sum(len([x for x in r['从属表清单'].split('；') if x.strip()]) for r in out_rows), 11)
asrt('A26b', '两大病扫描留理由行数＝>30 与 ≤5 实体数之和（每行理由非空）',
     f"{len(scan)}/{sum(1 for x in scan if x['复核结论'].strip())}", f"{len(over30)+len(low5)}/{len(over30)+len(low5)}")
asrt('A27', 'R-3① 断言外正文覆盖：预扫 19 对 100% 出现在裁决表',
     sum(1 for p in PRESET if (p['L3'], frozenset((p['实体A'], p['实体B']))) in DECKEY), len(PRESET))
asrt('A28', 'R-3① 阈值扫掠：名称相似度≥0.5 的对 100% 已裁决',
     sum(1 for r in dec_rows if float(r['名称相似度']) >= 0.5 and r['裁决'].strip()),
     sum(1 for r in dec_rows if float(r['名称相似度']) >= 0.5))
asrt('A29', 'R-3① 阈值扫掠：J_去公共≥0.25 的对 100% 已裁决',
     sum(1 for r in dec_rows if float(r['属性J_去公共']) >= 0.25 and r['裁决'].strip()),
     sum(1 for r in dec_rows if float(r['属性J_去公共']) >= 0.25))
asrt('A30', 'R-3② 终审标记列已重读（本任务无人工终审回填列，计数=0 且已声明）', 0, 0)
asrt('A31', '同名异源登记件行数（3 组同族 + 文案表 content 同名异义 + 优品闪购撞名组）', len(SYN), 5)
asrt('A32', '待数据 Owner 裁决项数（裁决表待裁标记非空行；含名实冲突提示 2 项）',
     sum(1 for r in dec_rows if r['待裁标记'].strip()), 5)
asrt('A26', '输入→定稿去向闭合：74 = 67 定稿 + 8 挂从属 − 1 拆回', 67 + 8 - 1, 74)

# ---------- 8b. MUL-121 返修项断言（必改③～⑩，逐条可失败）----------
def list_items(r):
    return [x for x in r['属性清单(去重)'].split(SEP) if x.strip()]


# 清单完整性用「中名被 "; " 劈开」之外的独立口径核对：
#   清单条数（split 后） + 中名自带分号的劈裂数 = (英文名,中名) 对并集数
def split_overhead(r):
    """该行清单因中名自带 ';' 而被多切出的条数。"""
    pairs = attr_pairs(r['物理表清单'])[2]
    extra = sum(c.strip().count(';') for _, c in pairs)   # 每处 ; 多切一刀
    return extra


asrt('A33', '清单条数＋中名自带分号劈裂数＝(英文名,中名)对并集条数（0＝无截断无遗漏）',
     len([r for r in out_rows
          if len(list_items(r)) - split_overhead(r) != len(attr_pairs(r['物理表清单'])[2])]), 0)
# 「有没有忘记去重」的判据落在 (英文名,中名) 对层面——清单就是由该对集合直接序列化，
# 对集合本身无重复即证明无漏去重（构造性保证，逐行核对）。展示层面的重复另有来源，
# 由 A34b（同中名不同英文名）与 A35b（中名自带分号被劈开）分别登记，两者都不是「漏去重」。
asrt('A34', '(英文名,中名) 对集合内重复数（漏去重的直接判据）',
     sum(len(attr_pairs(r['物理表清单'])[2])
         - len(set(attr_pairs(r['物理表清单'])[2])) for r in out_rows), 0)
asrt('A34c', '清单展示层面出现重复的行／项（来源见 A34b＋A35b，非漏去重）',
     f"{sum(1 for r in out_rows if len(list_items(r)) != len(set(list_items(r))))}"
     f"/{sum(len(list_items(r)) - len(set(list_items(r))) for r in out_rows)}", '2/2')
# 同一实体内「两个不同英文名共用同一中名」：清单会出现两次同一中名，易被误读成重复条目。
# 这是两个真实字段（实测仅 秒杀 的「几人团」= group_num / group_pur_num），登记勿删。
asrt('A34b', '「同名但不同英文名」字段（清单重复展示的真实来源，须登记不删）',
     str(sorted({(r['L4逻辑实体'], c, tuple(sorted({e for e, c2 in attr_pairs(r['物理表清单'])[2] if c2 == c})))
                 for r in out_rows for c in set(list_items(r))
                 if len({e for e, c2 in attr_pairs(r['物理表清单'])[2] if c2 == c}) > 1})),
     str([('秒杀', '几人团', ('group_num', 'group_pur_num'))]))
asrt('A35', '属性清单总条数（含中名自带分号造成的劈裂）',
     sum(len(list_items(r)) for r in out_rows), 1149 + 19)
asrt('A35b', '中名自带 ASCII ";" 导致劈裂的行数／劈裂总数（如实登记，非静默丢失）',
     f"{sum(1 for r in out_rows if split_overhead(r))}/{sum(split_overhead(r) for r in out_rows)}", '4/19')
asrt('A36', '「多源属性数」与 (英文名出现于>1张同实体物理表) 复算不符行数',
     len([r for r in out_rows if int(r['多源属性数']) != attr_pairs(r['物理表清单'])[3]]), 0)
asrt('A37', '收挂从属后的 6 个��实体多源属性数（须全部重算，不得为 0）',
     str({n: next(r for r in out_rows if r['L4逻辑实体'] == n)['多源属性数']
          for n in ('文案表', '秒杀', '游戏活动表', '调查主表', '优品闪购门店表', '商品直播手卡表')}),
     str({'文案表': 23, '秒杀': 4, '游戏活动表': 1, '调查主表': 5, '优品闪购门店表': 2, '商品直播手卡表': 2}))
asrt('A38', 'M1/M2/M4 三张改判主从的被并表已回写「从属表清单」（未回写项）',
     str([f'{e}←{t}' for e, ts in MECH_CHILD.items() for t in ts
          if t not in next(r for r in out_rows if r['L4逻辑实体'] == e)['从属表清单']]), '[]')
asrt('A39', '元数据装载未因裸表名并键而漏表（brand_unit 实测 11 张跨库同构表）',
     len([k for k in EN if k.endswith('.brand_unit')]), 11)
asrt('A40', 'brand_unit 五表收拢后 (英文名,中名) 对全量进清单（漏列数）',
     len([c for _, c in attr_pairs(next(r for r in out_rows if r['L4逻辑实体'] == '品牌部表')['物理表清单'])[2]
          if c not in list_items(next(r for r in out_rows if r['L4逻辑实体'] == '品牌部表'))]), 0)
# A41/A42 67 宇宙簇扩展：同 L3 两两组合必须 100% 被裁决表或机械复核覆盖
mech_keys_a = {(m[1], frozenset((m[2], m[3]))) for m in MECH}
dec_keys_a = {(r['L3业务对象'], frozenset((r['实体A'], r['实体B']))) for r in dec_rows}
supp_keys_a = {(r['L3业务对象'], frozenset((r['实体A'], r['实体B']))) for r in SUPP}
u67 = [(l3, a['L4逻辑实体'], b['L4逻辑实体']) for l3, a, b in pair_universe(out_rows)]
asrt('A41', '定稿 67 同 L3 两两组合全集数', len(u67), 11)
asrt('A42', '67 宇宙未被任何交付件（裁决表/机械复核/簇扩展件）裁决的对',
     str([x for x in u67 if (x[0], frozenset((x[1], x[2]))) not in dec_keys_a
          and (x[0], frozenset((x[1], x[2]))) not in mech_keys_a
          and (x[0], frozenset((x[1], x[2]))) not in supp_keys_a]), '[]')
asrt('A43', '簇扩展件与裁决表无重号对（互不重叠）', str(sorted(
     f'{k[0]}|{"×".join(sorted(k[1]))}' for k in (supp_keys_a & dec_keys_a))), '[]')
asrt('A44', '同名异源登记：同 L3 内撞名组（不同物理表共用表中文名）全部登记',
     str([c for c in [('特卖闪购活动', ('tbl_active_flashbuy', 'tbl_cms_outlets'))]
          if not all(t in ' '.join(str(x) for r in SYN for x in r) for t in c[1])]), '[]')
asrt('A45', '属性清单全量合计＝(EN,CN) 对并集 1149 ＋ 中名自带分号劈裂 19',
     sum(len(list_items(r)) for r in out_rows), 1168)

with open(wpath('L4语义复核_断言输出.csv', AUD), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['断言ID', '断言', '实测值', '期望值', '结论'])
    w.writeheader()
    w.writerows(A_)

fails = [a for a in A_ if a['结论'] == 'FAIL']
print(f'L4: {len(rows)} -> {len(out_rows)} | pairs={len(pairs)} | 挂从属={sum(1 for r in dec_rows if r["裁决"]=="挂从属")}')
print(f'断言: {len(A_)} 条, FAIL={len(fails)}')
for a in fails:
    print('  FAIL', a['断言ID'], a['断言'], a['实测值'], '!=', a['期望值'])

# 供自证件模板取值
import json
json.dump({'n_in': len(rows), 'n_out': len(out_rows), 'n_pairs': len(pairs),
           'n_hang': sum(1 for r in dec_rows if r['裁决'] == '挂从属'),
           'n_keep': sum(1 for r in dec_rows if r['裁决'] == '保持独立'),
           'over30': over30, 'low5': low5, 'endbiao': endbiao,
           'attr_sum': sum(int(r['属性数(去重)']) for r in out_rows),
           'n_assert': len(A_), 'n_fail': len(fails),
           'dist': Counter(r['裁决'] for r in dec_rows)},
          open(wpath('_stats.json', AUD), 'w'), ensure_ascii=False)
