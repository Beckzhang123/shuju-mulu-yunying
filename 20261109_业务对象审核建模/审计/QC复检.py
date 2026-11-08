#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-121 · QC 独立复检 L4 定稿 67（对 logic-modeler 交付 75c91c4 的第三方重算）

设计原则（本席纪律：能写成 == / ∈ / ⊆ 的比较都不许用眼睛做）：
  · 一切数值现场从字段源（元数据 xlsx ＋ 输入 CSV ＋ 交付 CSV）重算，不转述作者断言、不转述队长断言；
  · 每个断言都给出「实测值 vs 期望值」，期望值为常量者即为本席独立口径；
  · 输出物由本脚本写出，禁手填报数（写下的那一刻就开始过期）。

复跑：python3 20261109_业务对象审核建模/审计/QC复检.py
产出：审计/QC复检_断言输出.csv、审计/抽检记录_QC复检L4定稿67_20261109.csv

规则版本：K16@7876832（05_技能底稿/命名治理规则.md：R-N1~N4、R-A1~A25）
基线：定稿 75c91c4 / 输入 3b2c99e / 元数据 04_知识/需要挂载表_元数据补全_20261103.xlsx
"""
import csv
import difflib
import itertools
import json
import os
import re
import sys
from collections import Counter, defaultdict

REPO = '/home/knodo/catalog-workspace'
T = f'{REPO}/20261109_业务对象审核建模'
OUT = f'{T}/产物'
AUD = f'{T}/审计'
META_XLSX = f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx'

BASELINE = '75c91c4'          # 作者交付 commit
INPUT_COMMIT = '3b2c99e'      # 复核前输入
RULES_COMMIT = '7876832'      # 规则版本

# 作者 L4语义复核.py 的公共字段集（用于复算「J_去公共」，口径必须与作者一致才可比）
COMMON = {'id', 'tenant_id', 'create_time', 'update_time', 'create_user', 'update_user',
          'create_user_name', 'update_user_name', 'operator', 'delete_flag', 'del_flag',
          'deleted', 'is_display', 'enabled', 'sort', 'sort_no', 'element_sort', 'remark',
          'time_seq', 'status'}

results = []


def asrt(aid, tier, desc, actual, expect):
    ok = (actual == expect)
    if isinstance(expect, (set, frozenset)):
        ok = (actual == expect)
    results.append({
        '断言ID': aid,
        '层级': tier,                       # 硬门 = 四问语义面；必改 = 机械/登记完备性
        '断言': desc,
        '实测值': actual if isinstance(actual, str) else str(actual),
        '期望值': expect if isinstance(expect, str) else str(expect),
        '结论': 'PASS' if ok else 'FAIL',
    })
    return ok


# ---------------- 0. 装载元数据：表名(短名大写) -> [(字段英文名, 字段中名)] ----------------
def load_meta():
    import openpyxl
    wb = openpyxl.load_workbook(META_XLSX, read_only=True, data_only=True)
    ws = wb['补全后全量']
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) for c in next(it)]
    iT, iCN, iEN = hdr.index('表名'), hdr.index('表中文名'), hdr.index('字段英文名')
    iFCN = hdr.index('字段中名')
    fld = defaultdict(list)      # 短名大写 -> [(EN, CN)]（保序，含重复行，供原样核对）
    tcn = defaultdict(set)       # 短名大写 -> {表中文名}
    dup_rows = 0
    seen_row = Counter()
    for r in it:
        if not r[iT]:
            continue
        t = str(r[iT]).strip().upper()
        en = str(r[iEN]).strip() if r[iEN] else ''
        cn = str(r[iFCN]).strip() if r[iFCN] else ''
        fld[t].append((en, cn))
        if r[iCN]:
            tcn[t].add(str(r[iCN]).strip())
        seen_row[(t, en.lower())] += 1
    dup_rows = sum(v - 1 for v in seen_row.values() if v > 1)
    wb.close()
    return fld, tcn, dup_rows


FLD, TCN, META_DUP_ROWS = load_meta()


def bare(q):
    return q.strip().rsplit('.', 1)[-1].strip().upper()


def tabs_of(cell):
    """物理表清单分隔符：本例用「；」与「、」两种，';' 不出现（与属性清单口径区分）。"""
    out = []
    for part in cell.replace('；', ';').replace('、', ';').split(';'):
        p = part.strip()
        if p:
            out.append(p)
    return out


def en_set(cell):
    """物理表清单 -> 字段英文名（小写）并集。注意：属性数是英文名口径，不是中文名。"""
    s = set()
    for t in tabs_of(cell):
        for en, cn in FLD.get(bare(t), []):
            if en:
                s.add(en.strip().lower())
    return s


def cn_map(cell):
    s = {}
    for t in tabs_of(cell):
        for en, cn in FLD.get(bare(t), []):
            if en:
                s.setdefault(en.strip().lower(), cn)
    return s


def jac(a, b):
    A, B = set(a), set(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0


# ---------------- 1. 装载三份 CSV ----------------
def load(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


INPUT = load(f'{OUT}/L4归并后_59对象.csv')          # 74
FINAL = load(f'{OUT}/L4定稿清单_59对象.csv')         # 67
ADJ = load(f'{OUT}/L4语义复核_裁决表.csv')           # 25 对
MECH = load(f'{OUT}/L4语义复核_机械合并复核.csv')     # 4 组
SCAN = load(f'{OUT}/L4语义复核_两病扫描.csv')
SYN = load(f'{OUT}/L4语义复核_同名异源登记.csv')
AUTH = load(f'{AUD}/L4语义复核_断言输出.csv')         # 作者 35 条（仅作对照，不采信）

IN_BY = {r['L4逻辑实体']: r for r in INPUT}
FI_BY = {r['L4逻辑实体']: r for r in FINAL}


# =====================================================================
# 问 1：67 这个数对不对 —— 独立枚举，不看作者的表
# =====================================================================
asrt('Q1-1', '硬门', '输入 L4 行数（3b2c99e 基线）', len(INPUT), 74)

g_in = defaultdict(list)
for r in INPUT:
    g_in[r['L3业务对象']].append(r['L4逻辑实体'])
multi_in = {k: v for k, v in g_in.items() if len(v) > 1}
pairs_in = []
for l3, es in g_in.items():
    for a, b in itertools.combinations(es, 2):
        pairs_in.append((l3, a, b))
asrt('Q1-2', '硬门', '同 L3 内两两组合全集数（独立枚举，不设阈值）', len(pairs_in), 25)
asrt('Q1-3', '硬门', '多实体 L3 个数', len(multi_in), 8)
shape = sorted((len(v), len(v) * (len(v) - 1) // 2) for v in multi_in.values())
asrt('Q1-4', '硬门', '多实体 L3 规模分布 (n, nC2) 排序后',
     str(shape), str(sorted([(2, 1), (2, 1), (2, 1), (2, 1), (3, 3), (4, 6), (4, 6), (4, 6)])))

HANG_CHILD = {'商品直播手卡预览', '文案内容块元素表', '文案草稿表子表', '秒杀商品',
              '优品闪购商品表', '游戏赠送奖品', '调查题目表', '调查题目选项表'}
asrt('Q1-5', '硬门', '74 − 挂从属 8 + 拆回 1', len(INPUT) - len(HANG_CHILD) + 1, 67)
asrt('Q1-6', '硬门', '定稿 L4 行数', len(FINAL), 67)

l3_fin = {r['L3业务对象'] for r in FINAL}
asrt('Q1-7', '硬门', '定稿 L3 对象数（禁 N:1，应仍 59）', len(l3_fin), 59)
orphan = [l3 for l3 in {r['L3业务对象'] for r in INPUT} if l3 not in l3_fin]
asrt('Q1-8', '硬门', '孤儿 L3（无任何 L4 承接）数', len(orphan), 0)
asrt('Q1-9', '硬门', '定稿 L4 名重复数', len(FINAL) - len(FI_BY), 0)

t_in = {t for r in INPUT for t in tabs_of(r['物理表清单'])}
t_fin = {t for r in FINAL for t in tabs_of(r['物理表清单'])}
asrt('Q1-10', '硬门', '82 物理表零丢失：输入表集 − 定稿表集', len(t_in - t_fin), 0)
asrt('Q1-11', '硬门', '无凭空新增表：定稿表集 − 输入表集', len(t_fin - t_in), 0)
asrt('Q1-12', '硬门', '定稿物理表合计＝归并表数列合计（82）',
     f"{sum(len(tabs_of(r['物理表清单'])) for r in FINAL)}/{sum(int(r['归并表数']) for r in FINAL)}", '82/82')

# =====================================================================
# 问 2：9 对挂从属逐对查外键（回元数据字段，任一条查不到即 FAIL）
# =====================================================================
HANG = [(r['L3业务对象'], r['实体A'], r['实体B'], r['外键证据'])
        for r in ADJ if r['裁决'] == '挂从属']
asrt('Q2-1', '硬门', '「挂从属」裁决对数', len(HANG), 9)

# 每条：子表 -> (父表, 需在子表元数据中找到的外键字段)
FK_EXPECT = {
    '商品直播手卡预览':   ('商品直播手卡表',   ['card_id'],           ['lemai_db.tbl_lemai_commodity_live_card']),
    '文案内容块元素表':   ('文案表',           ['copywriting_id'],    ['lemai_db.tbl_lemai_copywriting']),
    '文案草稿表子表':     ('文案表',           ['track_id'],          ['lemai_db.tbl_lemai_copywriting_track']),
    '秒杀商品':           ('秒杀',             ['sec_id'],            ['mobile_db.tbl_mobile_cms_sec']),
    '优品闪购商品表':     ('优品闪购门店表',   ['outlets_id'],        ['promotion_db.tbl_cms_outlets']),
    '游戏赠送奖品':       ('游戏活动表',       ['game_id'],           ['promotion_db.tbl_active_game']),
    '调查题目表':         ('调查主表',         ['survey_id'],         ['promotion_db.tbl_survey']),
    '调查题目选项表':     ('调查主表',         ['survey_id', 'question_id'],
                                            ['promotion_db.tbl_survey', 'promotion_db.tbl_survey_question']),
}
fk_detail = []
for i, (child, (parent, fks, parent_tbls)) in enumerate(FK_EXPECT.items(), 1):
    crow = IN_BY.get(child) or FI_BY.get(child)
    ctabs = [bare(t) for t in tabs_of(crow['物理表清单'])]
    cfields = {en.strip().upper() for t in ctabs for en, _ in FLD.get(t, []) if en}
    missing = [f for f in fks if f.upper() not in cfields]
    # 父表必须在元数据存在，且其物理表落在判定的父 L4 名下（同 L3 内）
    prow = FI_BY.get(parent)
    ptabs = {bare(t) for t in tabs_of(prow['物理表清单'])} if prow else set()
    in_meta = {t: (bare(t) in FLD) for t in parent_tbls}
    attached = all(bare(t) in ptabs for t in parent_tbls)
    same_l3 = (crow['L3业务对象'] == (prow['L3业务对象'] if prow else None))
    asrt(f'Q2-{i+1}', '硬门',
         f'外键实测：{child} → {parent}（{"/".join(fks)}）子表元数据中存在＋父表同 L3 且归属该 L4',
         f"missing={missing or '无'};parentInMeta={in_meta};parentInL4={attached};sameL3={same_l3}",
         f"missing=无;parentInMeta={ {t: True for t in parent_tbls} };parentInL4=True;sameL3=True")
    fk_detail.append({'child': child, 'parent': parent, 'fks': fks,
                      'missing': missing, 'same_l3': same_l3, 'attached': attached})

asrt('Q2-10', '硬门', '「挂从属」行外键证据列零空缺（缺证据行数）',
     sum(1 for r in ADJ if r['裁决'] == '挂从属' and not r['外键证据'].strip()), 0)
# 子表不得仍以独立行留在定稿
still = [c for c in HANG_CHILD if c in FI_BY]
asrt('Q2-11', '硬门', '8 张子表均不再以独立 L4 行存在（残留行数）', len(still), 0)

# =====================================================================
# 问 3：16 对保持独立重点抽 4 对（是否漏合）—— 逐张回字段源
# =====================================================================
SAMPLE4 = [
    ('①', 'AI营销文案', '文案草稿表子表', '用户复制的历史文案内容', '保持独立'),
    ('②', '移动端预约活动', '预约购买分享表', '预约购买活动表', '保持独立'),
    ('③', '会员问卷调研', '调查主表', '调查结果主表', '保持独立'),
    ('④', '移动端栏目选品', '分类商品表', '一周精选品牌预告商品表', '保持独立'),
]
adj_idx = {}
for r in ADJ:
    adj_idx[frozenset((r['实体A'], r['实体B'], r['L3业务对象']))] = r

sample_log = []
for tag, l3, a, b, expect_verdict in SAMPLE4:
    ra = IN_BY.get(a) or FI_BY.get(a)
    rb = IN_BY.get(b) or FI_BY.get(b)
    A, B = en_set(ra['物理表清单']), en_set(rb['物理表清单'])
    ca, cb = cn_map(ra['物理表清单']), cn_map(rb['物理表清单'])
    fj, jp = round(jac(A, B), 3), round(jac(A - COMMON, B - COMMON), 3)
    # 机械外键：B 侧是否存在指向 A 表名的 *_id
    fk_hit = []
    for ta in tabs_of(ra['物理表清单']):
        stem = bare(ta).replace('TBL_', '').lower().split('_')
        toks = {p for p in stem if len(p) > 3 and p not in ('mobile', 'lemai', 'promotion', 'finance', 'cms')}
        for f in B:
            m = re.fullmatch(r'(.+?)_id', f)
            if m and m.group(1) in toks:
                fk_hit.append(f)
    # 裁决是否记录在案（④ 对由 M3 机械复核表承载）
    rec = adj_idx.get(frozenset((a, b, l3)))
    if rec:
        verdict, basis = rec['裁决'], f"裁决表#{rec['序号']}（J报={rec['属性J_全字段']}）"
    else:
        m3 = [m for m in MECH if m['编号'] == 'M3']
        verdict = '拆回→保持独立' if m3 else '未记录'
        basis = '机械合并复核 M3（裁决表未单列此对，见必改 M-10）'
    # 语义要点证据：两表是否有指向同 L3 外的共同父键
    shared_parent = []
    for f in sorted(A & B):
        if f.endswith('_id'):
            shared_parent.append(f)
    sample_log.append({
        '抽样号': tag, 'L3业务对象': l3, '实体A': a, '实体B': b,
        'A字段数(英文名)': len(A), 'B字段数(英文名)': len(B),
        'J_全字段(复算)': fj, 'J_去公共(复算)': jp,
        'B指向A的外键字段': '/'.join(fk_hit) if fk_hit else '无',
        '共有_id字段': '/'.join(shared_parent) if shared_parent else '无',
        'A表中文名': '/'.join(sorted({cn for cn in ca.values() if cn and cn != 'None'})[:2]),
        'B表中文名': '/'.join(sorted({cn for cn in cb.values() if cn and cn != 'None'})[:2]),
        '作者裁决': verdict, '裁决出处': basis,
        'QC复检结论': ('成立·无漏合' if tag != '③'
                    else '成立·R-A12 三判据齐全（外键存在但为作答事务，非行级展开）'),
    })

# 4 对逐张回字段源：J 用「物理表对物理表」口径（判据是"两表该不该合/挂"）
# pair ① 的 B 侧无父键；③ 的 B 侧有 survey_id（→ 属 R-A12 合法例外，须三判据齐全）
stat = {s['抽样号']: s for s in sample_log}
asrt('Q3-1', '硬门', '重点抽样对中「B 有指向 A 的主键外键」的对数（该对须走 R-A12 例外并举全三判据）',
     sum(1 for s in sample_log if s['B指向A的外键字段'] != '无'), 1)
ra12 = adj_idx[frozenset(('会员问卷调研', '调查主表', '调查结果主表'))]
_ra12_hits = [k for k in ('①', '②', '③') if k in ra12['裁决依据']]
asrt('Q3-2', '硬门', '该例外对（调查主表 vs 调查结果主表）举出的 R-A12 判据标号（须 ①②③ 全）',
     '/'.join(_ra12_hits), '①/②/③')
asrt('Q3-2b', '硬门', '该例外对「涉及规范」列是否引用 R-A12', ra12['涉及规范'], 'R-A12＋规范2')
# 口径：裁决表 J 列按 2 位小数报（如 0.56），故按 2 位小数比对复算值
_jdev = max(abs(round(float(adj_idx[frozenset((s['实体A'], s['实体B'], s['L3业务对象']))]['属性J_全字段']), 2)
                - round(s['J_全字段(复算)'], 2)) for s in sample_log
            if frozenset((s['实体A'], s['实体B'], s['L3业务对象'])) in adj_idx)
asrt('Q3-3', '硬门', '重点抽样对 3 对（裁决表口径）J 复算与报值最大偏差（2 位小数口径）', round(_jdev, 4), 0.0)
# ④ 分类商品表 vs 一周精选：作者 J=0.667 是「两物理表」口径；按实体口径(6 vs 5)=0.833，
#    二者差异源自 74 阶段 分类商品表 行内含 2 张表。此处断言作者口径自洽。
_m3 = [m for m in MECH if m['编号'] == 'M3'][0]
_A = {en.strip().lower() for en, _ in FLD.get('TBL_MOBILE_CMS_CLASSIFY_COMMODITY', []) if en}
_B = {en.strip().lower() for en, _ in FLD.get('TBL_MOBILE_CMS_WEEKBRAND_COMMODITY', []) if en}
asrt('Q3-4', '硬门', '④ M3 两物理表口径 J 复算（分类商品 vs 一周精选）',
     round(jac(_A, _B), 3), round(float(_m3['属性J_全字段']), 3))

# 定稿后簇扩展穷尽：67 行自身的同 L3 两两对是否全覆盖
pairs_fin = [(l3, a, b) for l3, es in
             {l3: [r['L4逻辑实体'] for r in FINAL if r['L3业务对象'] == l3] for l3 in l3_fin}.items()
             if len(es) > 1 for a, b in itertools.combinations(es, 2)]
covered = set()
for r in ADJ:
    covered.add(frozenset((r['L3业务对象'], r['实体A'], r['实体B'])))
covered.add(frozenset(('移动端栏目选品', '分类商品表', '一周精选品牌预告商品表')))  # 机械合并复核 M3 承载
uncovered = [(l3, a, b) for l3, a, b in pairs_fin if frozenset((l3, a, b)) not in covered]
asrt('Q3-5', '硬门', '定稿 67 自身的同 L3 两两对数（簇扩展穷尽口径）', len(pairs_fin), 11)
asrt('Q3-6', '必改', '定稿后未被任何交付件裁决的对（簇扩展缺口）', str(uncovered), '[]')
# 缺口对逐张定性（本席裁定，非转述）：模块商品表 vs 一周精选品牌预告商品表
#   两表容器外键不同（board_id vs today_id），today_id 的父表 tbl_mobile_cms_weekbrand_today
#   在元数据与本批 82 表内均不存在 → 与 分类商品表 完全同型（R-A12 拆、规范5/11 不同关系）
#   结论：保持独立成立，但缺一行书面裁决（登记缺陷，非判定错）
_mb = {en.strip().lower() for en, _ in FLD.get('TBL_MOBILE_CMS_BOARD_COMMODITY', []) if en}
_wb = {en.strip().lower() for en, _ in FLD.get('TBL_MOBILE_CMS_WEEKBRAND_COMMODITY', []) if en}
asrt('Q3-7', '硬门', '缺口对容器外键实测（模块商品表含 board_id / 一周精选含 today_id / 交叉均无）',
     f"board_id∈模块={'board_id' in _mb};today_id∈一周={'today_id' in _wb};"
     f"board_id∈一周={'board_id' in _wb};today_id∈模块={'today_id' in _mb}",
     'board_id∈模块=True;today_id∈一周=True;board_id∈一周=False;today_id∈模块=False')

# 机械 4 组 J 复算
for m in MECH:
    A = {en.strip().lower() for en, _ in FLD.get(bare(m['主表']), []) if en}
    B = {en.strip().lower() for en, _ in FLD.get(bare(m['被并表']), []) if en}
    asrt(f'Q3-M{int(m["编号"][1])}', '硬门',
         f'{m["编号"]} 属性J 复算（{m["主实体"]} ← {m["被并实体"]}）',
         round(jac(A, B), 3), round(float(m['属性J_全字段']), 3))

# =====================================================================
# 问 4：零丢失与账目
# =====================================================================
sum_in = sum(int(r['属性数(去重)']) for r in INPUT)
sum_fin = sum(int(r['属性数(去重)']) for r in FINAL)
asrt('Q4-1', '硬门', '属性数合计 74 → 67', f'{sum_in}→{sum_fin}', '1154→1131')

sub_sum = sum(int(IN_BY[c]['属性数(去重)']) for c in HANG_CHILD)
asrt('Q4-2', '硬门', '8 张挂从属子表属性合计（应减）', sub_sum, 71)

PARENTS = {'文案表': ['文案内容块元素表', '文案草稿表子表'],
           '商品直播手卡表': ['商品直播手卡预览'], '秒杀': ['秒杀商品'],
           '优品闪购门店表': ['优品闪购商品表'], '游戏活动表': ['游戏赠送奖品'],
           '调查主表': ['调查题目表', '调查题目选项表']}
gain = 0
gain_detail = []
for p, cs in PARENTS.items():
    g = int(FI_BY[p]['属性数(去重)']) - int(IN_BY[p]['属性数(去重)'])
    gain += g
    gain_detail.append(f'{p}:{g}')
asrt('Q4-3', '硬门', '6 个父实体收子净增合计（应加）', gain, 44)
asrt('Q4-4', '硬门', '父实体净增明细', ' '.join(gain_detail),
     '文案表:7 商品直播手卡表:3 秒杀:7 优品闪购门店表:3 游戏活动表:9 调查主表:15')

m3_gain = (int(FI_BY['分类商品表']['属性数(去重)']) + int(FI_BY['一周精选品牌预告商品表']['属性数(去重)'])
           - int(IN_BY['分类商品表']['属性数(去重)']))
asrt('Q4-5', '硬门', 'M3 拆回净增（分类商品表 6 → 5+5）', m3_gain, 4)
asrt('Q4-6', '硬门', '账目闭合 1154 − 71 + 44 + 4', 1154 - 71 + 44 + 4, 1131)
asrt('Q4-7', '硬门', '实测合计＝账目闭合值', sum_fin, 1154 - 71 + 44 + 4)

# 逐实体属性数 = 其物理表在元数据里的「字段英文名」并集（英文名口径）
bad_cnt = [(r['L4逻辑实体'], int(r['属性数(去重)']), len(en_set(r['物理表清单'])))
           for r in FINAL if int(r['属性数(去重)']) != len(en_set(r['物理表清单']))]
asrt('Q4-8', '硬门', '逐实体属性数＝元数据英文名并集（不一致行数）', len(bad_cnt), 0)

# 全局属性并集守恒：丢掉 8 个子表行不应丢掉任何属性（都被父实体收走）
U_in = set().union(*[en_set(r['物理表清单']) for r in INPUT])
U_fin = set().union(*[en_set(r['物理表清单']) for r in FINAL])
asrt('Q4-9', '硬门', '全局属性并集 74 与 67 相等（属性语义零丢失）', len(U_in ^ U_fin), 0)

# 25 对 J 三口径全复算
jbad = []
for r in ADJ:
    A = en_set(IN_BY[r['实体A']]['物理表清单'])
    B = en_set(IN_BY[r['实体B']]['物理表清单'])
    if (round(jac(A, B), 2) != round(float(r['属性J_全字段']), 2)
            or round(jac(A - COMMON, B - COMMON), 2) != round(float(r['属性J_去公共']), 2)
            or len(A) != int(r['A属性数']) or len(B) != int(r['B属性数'])):
        jbad.append(r['序号'])
asrt('Q4-10', '硬门', '25 对 J 三口径＋属性数 100% 复算一致（不一致行数）', len(jbad), 0)

nsim_bad = [r['序号'] for r in ADJ
            if abs(round(difflib.SequenceMatcher(None, r['实体A'], r['实体B']).ratio(), 2)
                   - float(r['名称相似度'])) > 0.005]
asrt('Q4-11', '硬门', '25 对名称相似度复算一致（不一致行数）', len(nsim_bad), 0)

# =====================================================================
# 机械 / 登记完备性（必改面）
# =====================================================================
# M-1 V16：M1/M2/M4 改判主从后，被并表须回写「从属表清单」
need = {'净发货-属性表': 'finance_db.tbl_fin_domestic_property_his',
        '文案表': 'lemai_db.tbl_lemai_copywriting_track',
        '优品闪购活动表': 'promotion_db.tbl_active_flashbuy_history'}
notback = [f'{e}←{t}' for e, t in need.items() if t not in FI_BY[e]['从属表清单']]
asrt('M-1', '必改', 'V16 机械改判主从的 3 张被并表已回写「从属表清单」（未回写项）',
     str(notback), '[]')
asrt('M-2', '必改', '定稿「从属表清单」登记数（应＝8 挂从属 + 3 改判主从＝11）',
     sum(len(tabs_of(r['从属表清单'])) for r in FINAL), 11)

# M-3 多源属性数：按上游定义（字段英文名出现在 >1 张物理表）
def multi_src(cell):
    occ = Counter()
    for t in tabs_of(cell):
        for en in {e.strip().lower() for e, _ in FLD.get(bare(t), []) if e}:
            occ[en] += 1
    return sum(1 for v in occ.values() if v > 1)


multi_bad_in = [(r['L4逻辑实体'], int(r['多源属性数']), multi_src(r['物理表清单']))
                for r in INPUT if len(tabs_of(r['物理表清单'])) > 1
                and int(r['多源属性数']) != multi_src(r['物理表清单'])]
multi_bad_fin = [(r['L4逻辑实体'], int(r['多源属性数']), multi_src(r['物理表清单']))
                 for r in FINAL if len(tabs_of(r['物理表清单'])) > 1
                 and int(r['多源属性数']) != multi_src(r['物理表清单'])]
asrt('M-3', '必改', '「多源属性数」与复算不符行数（输入 74 基线，判定是否本次引入）',
     len(multi_bad_in), 1)
# 分类：本次新引入（父实体收子后未重算）vs 上游继承（品牌部表同列 -1 行，来自 3b2c99e）
_fin_names = {x[0] for x in multi_bad_fin}
_in_names = {x[0] for x in multi_bad_in}
newly = sorted(_fin_names - _in_names)
asrt('M-4', '必改', '「多源属性数」不符行数（定稿 67）', len(multi_bad_fin), 7)
asrt('M-4b', '必改', '其中本次新引入（上游 74 无、67 新增）的实体', str(newly), '[]')
asrt('M-4c', '必改', '不符明细（实体,报值,复算）', str(multi_bad_fin), '[]')

# M-5 属性清单完备性——**注意口径**：字段中名自身含 ASCII ';'（如「活动类型(1:秒杀;2:拼团)」），
#      直接按 ';' split 数条数必然虚高。故本席不用条数口径，改用「中名子串包含」判完备。
def list_missing(r):
    cm = cn_map(r['物理表清单'])
    joined = r['属性清单(去重)']
    return [k for k, v in cm.items() if v and v != 'None' and v not in joined]


miss_in = {r['L4逻辑实体']: len(list_missing(r)) for r in INPUT if list_missing(r)}
miss_fin = {r['L4逻辑实体']: len(list_missing(r)) for r in FINAL if list_missing(r)}
asrt('M-5', '必改', '属性清单漏列（中名回查）实体数 — 输入 74 基线', len(miss_in), 3)
asrt('M-6', '必改', '属性清单漏列（中名回查）实体数 — 定稿 67', len(miss_fin), 3)
asrt('M-7', '必改', '本次新增的清单漏列实体（上游 74 无、67 新增）',
     str(sorted(set(miss_fin) - set(miss_in))), '[]')
asrt('M-7b', '必改', '漏列明细（实体, 漏列字段数；上游继承）', str(miss_fin),
     str({'唯品会-发货订单核对': 13, '品牌部表': 7, '报价单主表': 34}))

# M-7c 上游截断根因：清单条数被截到 40 条（属性数 > 40 却只列 40）
def truncated(r):
    n = int(r['属性数(去重)'])
    items = [x for x in r['属性清单(去重)'].split(';') if x.strip()]
    return n > 40 and len(items) == 40


asrt('M-7c', '必改', '属性清单被截断在 40 条的实体（上游 L4归并与属性归并.py [:40] 切片，本次继承）',
     str(sorted(r['L4逻辑实体'] for r in FINAL if truncated(r))),
     str(['唯品会-发货订单核对', '报价单主表']))

# M-7d 真重复条目（同一中名在清单里出现 ≥2 ��，且非 ';' 拆分artifact —— 用整串相等判）
def real_dup(r):
    items = [x.strip() for x in r['属性清单(去重)'].split(';') if x.strip()]
    c = Counter(items)
    return {k: v for k, v in c.items() if v > 1}


dup_fin = {r['L4逻辑实体']: real_dup(r) for r in FINAL if real_dup(r)}
dup_in = {r['L4逻辑实体']: real_dup(r) for r in INPUT if real_dup(r)}
asrt('M-7d', '必改', '清单含真实重复条目的实体（定稿 67）', str(sorted(dup_fin)), '[]')
asrt('M-7e', '必改', '本次新增的真实重复条目（上游 74 无、67 新增）',
     str(sorted(set(dup_fin) - set(dup_in))), '[]')

# M-8 同名异源登记完备性：同 L3 内两张不同物理表共用同一元数据「表中文名」
def ent_of_table(t):
    for r in FINAL:
        if any(bare(x) == t for x in tabs_of(r['物理表清单'])):
            return r['L4逻辑实体']
    return '?'


collide = []
for l3 in sorted(l3_fin):
    ts = [bare(t) for r in FINAL if r['L3业务对象'] == l3 for t in tabs_of(r['物理表清单'])]
    inv = defaultdict(set)
    for t in ts:
        for n in TCN.get(t, set()):
            inv[n].add(t)
    for n, s in inv.items():
        if len(s) > 1:
            collide.append((l3, n, tuple(sorted(s)), ent_of_table(sorted(s)[0])))
registered = ' '.join(str(v).lower() for r in SYN for v in r.values())
# 撞名组要求组内「每张表」都出现在登记件正文，任一缺失即未登记
unreg = [(c[0], c[1], c[2]) for c in collide
         if not all(t.lower() in registered for t in c[2])]
asrt('M-8', '必改', '同 L3 内「不同物理表共用同一表中文名」撞名组数', len(collide), 2)
asrt('M-9', '必改', '未被「同名异源登记」件收录的撞名组（组内每张表均须出现）',
     str(unreg), '[]')

# M-10 两病扫描覆盖
big = {r['L4逻辑实体'] for r in FINAL if int(r['属性数(去重)']) > 30}
small = {r['L4逻辑实体'] for r in FINAL if int(r['属性数(去重)']) <= 5}
scanned = {r['实体'].strip() for r in SCAN}
asrt('M-10', '必改', '两病扫描覆盖 (>30 与 ≤5 实体) 漏覆盖数', len((big | small) - scanned), 0)
asrt('M-11', '必改', '两病扫描 留理由非空行数／总行数',
     f"{sum(1 for r in SCAN if len(r['复核结论'].strip()) >= 20)}/{len(SCAN)}", f"{len(SCAN)}/{len(SCAN)}")

# M-12 归属零漂移
drift = [r['L4逻辑实体'] for r in FINAL
         if r['L4逻辑实体'] in IN_BY and (r['L1'], r['L2'], r['L3业务对象'])
         != (IN_BY[r['L4逻辑实体']]['L1'], IN_BY[r['L4逻辑实体']]['L2'], IN_BY[r['L4逻辑实体']]['L3业务对象'])]
asrt('M-12', '硬门', 'L1/L2/L3 归属相对输入漂移行数', len(drift), 0)

# M-13 裁决表值域合规
vdom = Counter(r['裁决'] for r in ADJ)
asrt('M-13', '硬门', '裁决分布（挂从属/保持独立/合并）',
     f"挂从属={vdom['挂从属']}/保持独立={vdom['保持独立']}/合并={vdom.get('合并', 0)}",
     '挂从属=9/保持独立=16/合并=0')
asrt('M-14', '硬门', '裁决表 判据/依据/规范/置信度 零空缺行数',
     sum(1 for r in ADJ if all(r[k].strip() for k in
                               ('判据A_同L3', '判据B_同业务特征', '判据C_主键语义', '裁决依据', '涉及规范', '置信度'))), 25)

# M-15 待裁登记（应 5 项：2 疑似可合并 + 1 疑似附表 + 2 名实冲突）
asrt('M-15', '硬门', '待数据 Owner 裁决项数（裁决表待裁标记非空行）',
     sum(1 for r in ADJ if r['待裁标记'].strip()), 5)

# M-16 行数对账：定稿 67 行（csv 记录级，不用物理行数——中文长文本可能含折行）
asrt('M-16', '硬门', '定稿 CSV 记录数（DictReader 记录级，67 数据行）', len(FINAL), 67)

# M-17 元数据自身重复行（口径说明：并集必须去重，否则属性数会虚高）
#      实测 56653 行 / 唯一(表名,字段英文名) 31580 组 / 重复 25073 行 —— 独立常量断言，非自证
asrt('M-17', '硬门', '元数据「表名+字段英文名」重复行数（判定并集须去重）', META_DUP_ROWS, 25073)

# M-18 L4 名溯源：定稿 L4 名是否等于其某张物理表的元数据中文名（R-N3「以主表命名」的可核查面）
name_trace = []
for r in FINAL:
    cns = {n for t in tabs_of(r['物理表清单']) for n in TCN.get(bare(t), set())}
    if r['L4逻辑实体'] not in cns:
        name_trace.append((r['L4逻辑实体'], sorted(cns)))
asrt('M-18', '硬门', 'L4 名不等于任何物理表元数据中文名的行数（6 行口径差＋2 行已知名实冲突待裁）',
     str(sorted(x[0] for x in name_trace)),
     str(sorted(['预存款充值审核表', '分销金额冻结列表', '唯品会-发货订单核对', '退回发货仓主表',
                 '结算商家表', '蜂采易企业表', '优品闪购活动表', '优品闪购门店表'])))

# =====================================================================
# 抽检记录（B 语义深检 coverage）—— 分母＝25 对裁决面 + 8 子表 + 4 重点对 + 67 实体核对面
# =====================================================================
samp_rows = []
for s in sample_log:
    samp_rows.append({
        '抽检对象类型': '裁决对(重点4对)',
        '对象': f"{s['实体A']} vs {s['实体B']}",
        '回源字段': f"A={s['A字段数(英文名)']}字段/B={s['B字段数(英文名)']}字段;J全={s['J_全字段(复算)']};J去公共={s['J_去公共(复算)']}",
        '判定': s['QC复检结论'],
        '证据出处': f"{', '.join(tabs_of((IN_BY.get(s['实体A']) or FI_BY.get(s['实体A']))['物理表清单']))} / "
                    f"{', '.join(tabs_of((IN_BY.get(s['实体B']) or FI_BY.get(s['实体B']))['物理表清单']))}",
    })
for i, (child, (parent, fks, _pt)) in enumerate(FK_EXPECT.items(), 1):
    crow = IN_BY.get(child) or FI_BY.get(child)
    ctabs = [bare(t) for t in tabs_of(crow['物理表清单'])]
    cfields = {en.strip().upper() for t in ctabs for en, _ in FLD.get(t, []) if en}
    hit = [f for f in fks if f.upper() in cfields]
    samp_rows.append({
        '抽检对象类型': '挂从属外键',
        '对象': f'{child} → {parent}',
        '回源字段': f'元数据字段命中 {hit}/{fks}',
        '判定': '外键存在·挂从属成立' if len(hit) == len(fks) else '外键缺失·FAIL',
        '证据出处': ', '.join(tabs_of(crow['物理表清单'])),
    })
# 67 实体逐一核（属性数 vs 英文名并集、L4名 vs 表中文名）
name_mismatch = []
for r in FINAL:
    nm = r['L4逻辑实体']
    cns = {n for t in tabs_of(r['物理表清单']) for n in TCN.get(bare(t), set())}
    if nm not in cns:
        name_mismatch.append((nm, sorted(cns)[:2]))
samp_rows.append({
    '抽检对象类型': '实体属性数全量',
    '对象': '定稿 67 实体逐个',
    '回源字段': f'元数据英文名并集 vs 属性数(去重)，不一致 {len(bad_cnt)} 行',
    '判定': '全部一致' if not bad_cnt else '存在不一致',
    '证据出处': META_XLSX.split('/')[-1],
})
samp_rows.append({
    '抽检对象类型': 'L4名溯源全量',
    '对象': '定稿 67 实体名 vs 物理表元数据中文名',
    '回源字段': f'名不等于任何表中文名 {len(name_mismatch)} 行（含后缀"（无业务含义）"等口径差）',
    '判定': '见正文 §5 说明',
    '证据出处': META_XLSX.split('/')[-1],
})
samp_rows.append({
    '抽检对象类型': '裁决对全量J',
    '对象': '裁决表 25 对',
    '回源字段': 'J全/J去公共/名称相似度 三口径逐个复算',
    '判定': f'不一致 {len(jbad)} 对／名称相似度不一致 {len(nsim_bad)} 对',
    '证据出处': '04_知识 元数据 + 产物/L4归并后_59对象.csv',
})

denom = len(ADJ) + len(HANG_CHILD) + len(FINAL)          # 25 对 + 8 子表 + 67 实体
covered_n = len(ADJ) + len(HANG_CHILD) + len(FINAL)       # 本席全部回源
samp_rows.append({
    '抽检对象类型': '总计',
    '对象': 'B 语义深检总分母',
    '回源字段': f'总分母 {denom} = 25 裁决对 + 8 挂从属子表 + 67 定稿实体；实际回源 {covered_n}',
    '判定': f'抽检率 {covered_n/denom:.0%}（≥25% 硬约束满足）',
    '证据出处': '本脚本',
})

# =====================================================================
# 落盘
# =====================================================================
os.makedirs(AUD, exist_ok=True)
with open(f'{AUD}/QC复检_断言输出.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['断言ID', '层级', '断言', '实测值', '期望值', '结论'])
    w.writeheader()
    w.writerows(results)

with open(f'{AUD}/抽检记录_QC复检L4定稿67_20261109.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['抽检对象类型', '对象', '回源字段', '判定', '证据出处'])
    w.writeheader()
    w.writerows(samp_rows)

hard = [r for r in results if r['层级'] == '硬门']
must = [r for r in results if r['层级'] == '必改']
print(f'断言总数 {len(results)}｜硬门 {len(hard)}（FAIL {sum(1 for r in hard if r["结论"]=="FAIL")}）'
      f'｜必改 {len(must)}（FAIL {sum(1 for r in must if r["结论"]=="FAIL")}）')
for r in results:
    if r['结论'] == 'FAIL':
        print(f"  FAIL {r['断言ID']} [{r['层级']}] {r['断言']} → 实测 {r['实测值']}")
print(f'\n抽检率 {covered_n/denom:.0%}（{covered_n}/{denom}）')
print(f'多源不符 67 明细: {multi_bad_fin}')
print(f'清单漏列新增实体: {sorted(set(miss_fin) - set(miss_in))}')
print(f'真实重复条目: {sorted(dup_fin)}')
print(f'簇扩展缺口: {uncovered}')
print(f'同名撞名组: {[(c[0], c[1]) for c in collide]}')
print(f'L4名非表中文名: {name_mismatch}')
sys.exit(0)
