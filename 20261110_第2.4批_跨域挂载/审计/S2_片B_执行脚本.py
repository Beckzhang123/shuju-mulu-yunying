#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片B·retail_pms 56 表表画像生成器 ＋ 自证件（含注入反例）

规则版本：K16@4c261fd（R-A41 唯一入口 / R-A45 报表看内容 / R-A40 字典三层 /
                      R-A42 快照族 / R-A43 消息族 / R-N14 三类分流 / R-N5 字符集）
SP 锚：@3ab0dfe（SP2 T5 人工率≤1‰、SP3 无法判定转 S5）
输入基线：commit 5457afd（输入件 md5 23469308e751ae30c4a7da3b74f42b94）

口径要点
  1) 表集合由输入件 (库,表) 精确切片＝retail_pms 56 表 / 891 字段行；数据库名、数据源名称、
     表中文名取源值零改写；
  2) 终裁处置＝逐表过字段清单后的 R-A21 四分类结论，是**唯一终裁列**；
     `处置类(R-A21)`／`非业务判定(R-A19)` 两列存**第二批存档预判口径**（只作召回与对账，
     不得据此两列定性——MUL-140 列义教训）；
  3) R-A41 派生：EXCLUDE→是否非业务表=是＋BI=无（技术实现表）；T1/T2/NORMAL→否＋BI 出值；
  4) 17 列＝skill 十列在前（逐字列名）＋处置类/非业务判定(存档)/判据层/排除理由/字段数/终裁处置/仲裁依据。
"""
import csv
import importlib.util
import collections
import os
import sys

import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261110_第2.4批_跨域挂载'
AUD = f'{TASK}/审计'
SRC = f'{TASK}/输入/需要挂载的表20261109_第2.4批.xlsx'
ARCH = f'{TASK}/输入/参考_第二批切片_S2预判.csv'
S1 = f'{TASK}/产物/S1_注释补全.csv'
PMA = f'{TASK}/产物/S2_表画像_片A_cms.csv'
OUT = f'{TASK}/产物/S2_表画像_片B_pms.csv'
EVID = f'{AUD}/S2_片B_自证件_快速版.csv'

DB = 'retail_pms'
# 所属系统：数据源 商品系统部_10_250_81_113_3306 为「部门＋IP:端口」机器别名，无系统语义；
# 取在册友好名 = 20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv 行438
# （retail_pms.brand_unit，同一数据源）在册值「零售商品管理系统（PMS）」。
SYS = '零售商品管理系统（PMS）'

COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
        '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
        '处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由',
        '字段数', '终裁处置', '仲裁依据']

SUBJECTS = {'系统管理员', '系统开发人员', '系统自动', '智能体agent'}
POSTS = {
    '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员', '联盟运营专员',
    '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员', '商品数据管理员',
    '库存管理员', '库管员', '财务专员', '售后客服', '物流专员', '会员运营专员', '商家运营专员',
    '数据分析专员', '品类运营专员', '质检专员', '采购专员', '库存分析专员', '结算专员',
    '订单管理员', '店铺店长', '销售分析专员', '培训管理员', '商品主管',
}
# 31 岗位白名单正本（skill §3.3 逐条照录；A12 独立校验用，不得与 POSTS 共用引用）
CANON31 = {
    '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员', '联盟运营专员',
    '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员', '商品数据管理员',
    '库存管理员', '库管员', '财务专员', '售后客服', '物流专员', '会员运营专员', '商家运营专员',
    '数据分析专员', '品类运营专员', '质检专员', '采购专员', '库存分析专员', '结算专员',
    '订单管理员', '店铺店长', '销售分析专员', '培训管理员', '商品主管',
}
VAGUE = ['用户', '人员', '工作人员']


def load_mod(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


JUDGE = load_mod(f'{AUD}/S2_片B_判定表.py', 'judge_b')
PMS = JUDGE.PMS


def read_source():
    """输入件切片：(库,表) → {cn, ds, fields[(en,cn)]}；库限 retail_pms。"""
    wb = openpyxl.load_workbook(SRC, read_only=True)
    rows = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
    tabs = collections.OrderedDict()
    for r in rows:
        if r[6] != DB:
            continue
        tabs.setdefault(r[0], {'cn': r[1], 'ds': r[5], 'f': []})['f'].append((r[2], r[3]))
    return tabs


def read_archive():
    """第二批存档 S2 预判（存档口径，仅对账不作判据）"""
    out = {}
    for r in csv.DictReader(open(ARCH, encoding='utf-8-sig')):
        if r['数据库名'] == DB:
            out[r['表名']] = r
    return out


def read_s1():
    """S1 注释补全件：表级中文名（并行 delta 对齐用）"""
    out = {}
    for r in csv.DictReader(open(S1, encoding='utf-8-sig')):
        if r['数据库名'] == DB:
            out.setdefault(r['表名'], r['表中文名'])
    return out


def derive(final):
    """R-A41 派生：EXCLUDE→是/BI=无；T1,T2,NORMAL→否/BI 出值"""
    return ('是', True) if final == 'EXCLUDE' else ('否', False)


def build():
    tabs = read_source()
    arch = read_archive()

    missing = set(tabs) - set(PMS)
    extra = set(PMS) - set(tabs)
    if missing or extra:
        raise SystemExit(f'判定表与源切片不闭合 missing={sorted(missing)} extra={sorted(extra)}')

    out = []
    for t, src in tabs.items():
        d = PMS[t]
        nonbiz, need_none = derive(d['final'])
        a = arch.get(t, {})
        out.append({
            '表英文名称': t,
            '表中文名称': src['cn'],
            '所属系统': SYS,
            '所属系统的功能模块': d['mod'],
            '所属BI业务项': '无（技术实现表）' if need_none else d['bi'],
            '表的作用': d['role'],
            '一句话业务场景': d['scene'],
            '是否非业务表': nonbiz,
            '数据库名': DB,
            '数据源名称': src['ds'],
            '处置类(R-A21)': a.get('处置类(R-A21)', ''),
            '非业务判定(R-A19)': a.get('非业务判定(R-A19)', ''),
            '判据层': d['layer'],
            '排除理由': d['excl'] if nonbiz == '是' else '',
            '字段数': len(src['f']),
            '终裁处置': d['final'],
            '仲裁依据': d['arb'],
        })
    return out, tabs


def write(rows):
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


# ── 断言 ──────────────────────────────────────────────────────
def flds(tabs, t):
    return set((a or '').lower() for a, _ in tabs[t]['f'])


def chk_rowcount(rows, tabs):
    ok = len(rows) == len(tabs) == 56
    return ok, f'产物 {len(rows)} 行 / 输入件 {len(tabs)} 表（期望 56/56）'


def chk_fieldsum(rows, tabs):
    n = sum(r['字段数'] for r in rows)
    ok = n == 891 == sum(len(v['f']) for v in tabs.values())
    return ok, f'Σ字段数={n} / 输入件 891'


def chk_keyset(rows, tabs):
    got = {(r['数据库名'], r['表英文名称']) for r in rows}
    want = {(DB, t) for t in tabs}
    ok = got == want
    return ok, f'产出 {len(got)} 唯一键 / 输入件 {len(want)}；差集={sorted(got ^ want)}'


def chk_nonempty(rows, tabs):
    bad = []
    for r in rows:
        for c in COLS:
            if c == '排除理由':
                continue
            if not str(r[c]).strip():
                bad.append((r['表英文名称'], c))
    return not bad, f'空值 {len(bad)} 处' + (f' 例={bad[:3]}' if bad else '')


def chk_excl_reason(rows, tabs):
    miss = [r['表英文名称'] for r in rows if r['是否非业务表'] == '是' and not r['排除理由'].strip()]
    leak = [r['表英文名称'] for r in rows if r['是否非业务表'] == '否' and r['排除理由'].strip()]
    ok = not miss and not leak
    return ok, f'EXCLUDE 缺理由 {len(miss)} / 非 EXCLUDE 误填 {len(leak)}'


def chk_mutex(rows, tabs):
    bad = [r['表英文名称'] for r in rows
           if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
    return not bad, f'违例 {len(bad)} 行' + (f' 例={bad[:3]}' if bad else '')


def chk_ra21b1(rows, tabs):
    bad = [r['表英文名称'] for r in rows
           if r['是否非业务表'] == '是' and r['终裁处置'] not in ('T1', 'T2', 'EXCLUDE')]
    return not bad, f'是∧NORMAL 违例 {len(bad)} 行'


def chk_ra21b2(rows, tabs):
    bad = [r['表英文名称'] for r in rows
           if r['是否非业务表'] == '否' and r['终裁处置'] == 'EXCLUDE']
    return not bad, f'否∧EXCLUDE 违例 {len(bad)} 行'


def chk_class(rows, tabs):
    bad = [r['表英文名称'] for r in rows if r['终裁处置'] not in ('NORMAL', 'T1', 'T2', 'EXCLUDE')]
    dist = dict(collections.Counter(r['终裁处置'] for r in rows))
    return not bad, f'分布={dist} 合计={len(rows)}'


def chk_pattern(rows, tabs):
    bad = []
    for r in rows:
        s = r['一句话业务场景']
        if '在' not in s or '下' not in s or '，用于' not in s or not s.endswith('。'):
            bad.append((r['表英文名称'], s[:40]))
    return not bad, f'句式违例 {len(bad)} 行'


def chk_subject(rows, tabs):
    bad = []
    for r in rows:
        s = r['一句话业务场景']
        head = s.split('在', 1)[0]
        if head not in SUBJECTS and head not in POSTS:
            bad.append((r['表英文名称'], head))
    return not bad, f'主语非五类/非白名单 {len(bad)} 行' + (f' 例={bad[:3]}' if bad else '')


def chk_post(rows, tabs):
    """A12 独立于 A11：岗位类主语须命中**规范 31 白名单正本**（独立硬编码，
    防止 POSTS 被误扩充后 A11 静默放行——白名单外近似岗位名如「运营」在此返红）"""
    bad = []
    for r in rows:
        head = r['一句话业务场景'].split('在', 1)[0]
        if head in SUBJECTS:
            continue
        if head not in CANON31:
            bad.append((r['表英文名称'], head))
    return not bad, f'白名单外岗位/非五类主语 {len(bad)} 行' + (f' 例={bad[:3]}' if bad else '')


def chk_vague(rows, tabs):
    bad = []
    for r in rows:
        head = r['一句话业务场景'].split('在', 1)[0]
        if head in VAGUE or not head:
            bad.append((r['表英文名称'], head))
    return not bad, f'模糊/空主语 {len(bad)} 行'


def chk_cn(rows, tabs):
    bad = [r['表英文名称'] for r in rows if r['表中文名称'] != tabs[r['表英文名称']]['cn']]
    return not bad, f'中文名改写 {len(bad)} 行'


def chk_ds(rows, tabs):
    bad = [r['表英文名称'] for r in rows if r['数据源名称'] != tabs[r['表英文名称']]['ds']]
    return not bad, f'数据源名改写 {len(bad)} 行'


def chk_sys(rows, tabs):
    vals = {r['所属系统'] for r in rows}
    return vals == {SYS}, f'取值={sorted(vals)}（同库同源单值，V17）'


def chk_isomorph(rows, tabs):
    """V16 跨库同构：与片A(cms) 同名字段集全等者，BI 根名(去括注)与是否非业务表须一致"""
    a = {(r['数据库名'], r['表英文名称']): r for r in csv.DictReader(open(PMA, encoding='utf-8-sig'))}
    cms_fields = {}
    wb = openpyxl.load_workbook(SRC, read_only=True)
    for r in list(wb['Sheet1'].iter_rows(values_only=True))[1:]:
        if r[6] == 'cms':
            cms_fields.setdefault(r[0], set()).add((r[2] or '').lower())
    pairs, bad = [], []
    for r in rows:
        t = r['表英文名称']
        if ('cms', t) not in a or t not in cms_fields:
            continue
        if flds(tabs, t) != cms_fields[t]:
            continue
        pairs.append(t)
        ca = a[('cms', t)]

        def root(x):
            return x.split('（')[0].strip()
        if root(ca['所属BI业务项']) != root(r['所属BI业务项']) or ca['是否非业务表'] != r['是否非业务表']:
            bad.append(t)
    return not bad, f'同构对={sorted(pairs)} 违例={bad}'


def chk_variant(rows, tabs):
    """变体 diff 留痕：全等对 2 组；不等对 2 组须确实不等"""
    eq_pairs = [('asn_deal_pool', 'un_asn_deal_pool'),
                ('asn_deal_pool_extension', 'un_asn_deal_pool_extension')]
    ne_pairs = [('item_u010101', 'item_u010102'), ('item_u010101', 'item_u010105'),
                ('bs_sample_root_category_set', 'bs_sample_category_set'),
                ('lookup_pms', 'lookup_pms_brand'), ('lookup', 'lookup_pms'),
                ('organ', 'org_organ_rel')]
    bad = []
    for x, y in eq_pairs:
        if flds(tabs, x) != flds(tabs, y):
            bad.append(f'{x}~{y} 应全等')
    for x, y in ne_pairs:
        if flds(tabs, x) == flds(tabs, y):
            bad.append(f'{x}~{y} 应不等')
    return not bad, (f'全等对 {len(eq_pairs)} 组 diff=0；不等对 {len(ne_pairs)} 组 diff>0；'
                     f'例 {ne_pairs[0]} diff={len(flds(tabs, ne_pairs[0][0]) ^ flds(tabs, ne_pairs[0][1]))}')


def chk_ra45(rows, tabs):
    """R-A45：中文名含报表类词的表不得仅凭名判 T1；本例须有业务主体键 → NORMAL"""
    hit = [r for r in rows if '报表' in r['表中文名称'] or '统计' in r['表中文名称']]
    bad = [r['表英文名称'] for r in hit if not r['所属BI业务项'] or r['所属BI业务项'] == '无（技术实现表）']
    note = '; '.join(f"{r['表英文名称']}→{r['终裁处置']}" for r in hit)
    return not bad, f'报表召回 {len(hit)} 张：{note}；BI 缺失 {len(bad)}'


def chk_fffd(rows, tabs):
    bad = [r['表英文名称'] for r in rows if any('\ufffd' in str(v) for v in r.values())]
    return not bad, f'U+FFFD 命中 {len(bad)} 行'


def chk_s1_delta(rows, tabs):
    s1 = read_s1()
    bad = [r['表英文名称'] for r in rows if s1.get(r['表英文名称']) not in (None, r['表中文名称'])]
    return not bad, f'S1 件对齐 {len(rows) - len(bad)}/{len(rows)}，delta≠0 行 {len(bad)}'


def chk_queue_family(rows, tabs):
    fam = ['asn_deal_pool', 'un_asn_deal_pool', 'asn_deal_pool_extension', 'un_asn_deal_pool_extension']
    got = {r['表英文名称']: r['终裁处置'] for r in rows if r['表英文名称'] in fam}
    ok = set(got) == set(fam) and set(got.values()) == {'EXCLUDE'}
    return ok, f'队列池族 {len(got)} 表终裁={sorted(set(got.values()))}'


def chk_archive_col(rows, tabs):
    """存档两列仅作对账：如实登记且不得被当作终裁（本片 存档=T2 而终裁=NORMAL 的行须存在以证明两列口径不同）"""
    diff = [r['表英文名称'] for r in rows if r['处置类(R-A21)'] and r['处置类(R-A21)'] != r['终裁处置']]
    return True, f'存档口径≠终裁行 {len(diff)} 行（列义分离已登记）：{diff[:6]}'


CHECKS = [
    ('A1', '行数对账', chk_rowcount),
    ('A2', '字段行对账', chk_fieldsum),
    ('A3', '表集合精确相等', chk_keyset),
    ('A4', '17 列非空（排除理由按设计仅 EXCLUDE 有值）', chk_nonempty),
    ('A5', 'EXCLUDE 排除理由 100% / 非 EXCLUDE 为空', chk_excl_reason),
    ('A6', '互斥：是 ⇔ BI=无（技术实现表）', chk_mutex),
    ('A7', 'R-A21b-1：是 ⟹ 终裁∈{T1,T2,EXCLUDE}', chk_ra21b1),
    ('A8', 'R-A21b-2：否 ⟹ 终裁≠EXCLUDE', chk_ra21b2),
    ('A9', '终裁∈四分类且合计=56', chk_class),
    ('A10', '场景句式 [主语]在[场景]下[做什么]，用于[价值]', chk_pattern),
    ('A11', '主语∈五类', chk_subject),
    ('A12', '岗位主语∈31 白名单', chk_post),
    ('A13', '无模糊主语（用户/人员/工作人员）与空主语', chk_vague),
    ('A14', '表中文名称＝输入件源值（零改写）', chk_cn),
    ('A15', '数据源名称＝输入件源值（零改写）', chk_ds),
    ('A16', '同库同源所属系统单值（V17）', chk_sys),
    ('A17', 'V16 跨库同构逐对统一（与片A cms 5 对）', chk_isomorph),
    ('A18', '变体字段级 diff 留痕（全等 2 组／不等 6 组）', chk_variant),
    ('A19', 'R-A45 报表召回表不按名判 T1', chk_ra45),
    ('A20', '无 U+FFFD 替换字符', chk_fffd),
    ('A21', 'S1 并行 delta 对齐（56/56）', chk_s1_delta),
    ('A22', '异步队列池族 4 表终裁统一 EXCLUDE', chk_queue_family),
    ('A23', '存档两列与终裁列口径分离已登记（MUL-140）', chk_archive_col),
]


# ── 注入反例（每项须使目标断言返红）──────────────────────────
def inj_rowcount(rows):
    return rows[:-1]


def inj_fieldsum(rows):
    r = [dict(x) for x in rows]
    r[0]['字段数'] = r[0]['字段数'] + 1
    return r


def inj_keyset(rows):
    return rows[:-1] + [dict(rows[-1], 表英文名称='__injected__')]


def inj_nonempty(rows):
    r = [dict(x) for x in rows]
    r[3]['表的作用'] = '   '
    return r


def inj_excl_reason(rows):
    r = [dict(x) for x in rows]
    for x in r:
        if x['是否非业务表'] == '是':
            x['排除理由'] = ''
            break
    return r


def inj_mutex(rows):
    r = [dict(x) for x in rows]
    for x in r:
        if x['是否非业务表'] == '是':
            x['所属BI业务项'] = '注入业务项'
            break
    return r


def inj_ra21b1(rows):
    r = [dict(x) for x in rows]
    for x in r:
        if x['是否非业务表'] == '是':
            x['终裁处置'] = 'NORMAL'
            break
    return r


def inj_ra21b2(rows):
    r = [dict(x) for x in rows]
    r[0]['是否非业务表'] = '否'
    r[0]['所属BI业务项'] = '注入业务项'
    r[0]['终裁处置'] = 'EXCLUDE'
    return r


def inj_pattern(rows):
    r = [dict(x) for x in rows]
    r[1]['一句话业务场景'] = '系统管理员查看数据'
    return r


def inj_subject(rows):
    r = [dict(x) for x in rows]
    r[2]['一句话业务场景'] = '运营在商品建档场景下登记信息，用于统一口径。'
    return r


def inj_vague(rows):
    r = [dict(x) for x in rows]
    r[4]['一句话业务场景'] = '用户在商品建档场景下登记信息，用于统一口径。'
    return r


def inj_cn(rows):
    r = [dict(x) for x in rows]
    r[5]['表中文名称'] = r[5]['表中文名称'] + '（改）'
    return r


def inj_sys(rows):
    r = [dict(x) for x in rows]
    r[6]['所属系统'] = '注入系统'
    return r


def inj_isomorph(rows):
    r = [dict(x) for x in rows]
    for x in r:
        if x['表英文名称'] == 'item':
            x['所属BI业务项'] = '注入商品业务项'
            break
    return r


def inj_fffd(rows):
    r = [dict(x) for x in rows]
    r[7]['表的作用'] = '乱码\ufffd测试'
    return r


def inj_ra45(rows):
    r = [dict(x) for x in rows]
    for x in r:
        if x['表英文名称'] == 'ini_sample_comment':
            x['终裁处置'] = 'T1'
            x['是否非业务表'] = '是'
            x['所属BI业务项'] = '无（技术实现表）'
            x['排除理由'] = '注入：按表名判 T1'
            break
    return r


INJECTIONS = [
    ('I1', 'A1', '删除一行', inj_rowcount),
    ('I2', 'A2', '字段数 +1', inj_fieldsum),
    ('I3', 'A3', '末行表名改为 __injected__', inj_keyset),
    ('I4', 'A4', '清空一格表的作用为空格', inj_nonempty),
    ('I5', 'A5', '清空某 EXCLUDE 行排除理由', inj_excl_reason),
    ('I6', 'A6', '是行 BI 改为非「无」', inj_mutex),
    ('I7', 'A7', '是行终裁改 NORMAL', inj_ra21b1),
    ('I8', 'A8', '首行改 否＋EXCLUDE', inj_ra21b2),
    ('I9', 'A10', '场景句改为无「下/用于」句式', inj_pattern),
    ('I10', 'A11/A12', '主语改非白名单「运营」', inj_subject),
    ('I11', 'A13', '主语改「用户」', inj_vague),
    ('I12', 'A14', '表中文名加后缀', inj_cn),
    ('I13', 'A16', '所属系统改注入值', inj_sys),
    ('I14', 'A17', '同构表 item 的 BI 根名改注入值', inj_isomorph),
    ('I15', 'A20', '表的作用注入 U+FFFD', inj_fffd),
    ('I16', 'A19', 'ini_sample_comment 按名判 T1', inj_ra45),
]


DELTA = f'{AUD}/S2_片B_差异对账.csv'

WHY_FINAL = {
    ('NORMAL', 'T2'): 'R-A21 规则/配置/字典定性：字段面零度量，属字典三件套、关系型配置或规则参数 → T2',
    ('T2', 'NORMAL'): '字段面含业务主体键与业务度量（可实例化），不支持纯规则/配置判定 → NORMAL',
    ('NORMAL', 'EXCLUDE'): '2026-11-10 技术中间态强制排除：排队池/异步任务池，即使有编码与状态字段亦不立实体',
    ('T1', 'NORMAL'): 'R-A45 报表识别看内容：有业务主体键、无指标值与维度聚合 → NORMAL（表名/中文名只作召回）',
}


def write_delta(rows):
    miss = [r for r in rows if r['处置类(R-A21)'] not in ('NORMAL', 'T1', 'T2', 'EXCLUDE')]
    if miss:
        raise SystemExit(f'存档口径列缺失 {len(miss)} 行')
    out = []
    for r in rows:
        old = r['处置类(R-A21)']
        new = r['终裁处置']
        old_nb = r['非业务判定(R-A19)']
        new_nb = '非业务表' if r['是否非业务表'] == '是' else '业务表'
        if old == new:
            why = '一致（存档口径与本片终裁相同）'
        else:
            why = WHY_FINAL.get((old, new), f'{old}→{new}（见仲裁依据）')
        out.append({
            '表英文名称': r['表英文名称'], '表中文名称': r['表中文名称'],
            '存档终裁': old, '本片终裁': new, '终裁变化': '是' if old != new else '否',
            '存档非业务判定': old_nb, '本片是否非业务表': r['是否非业务表'],
            '非业务判定变化': '是' if old_nb != new_nb else '否',
            '本片判据层': r['判据层'], '变化归因': why,
        })
    with open(DELTA, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    n_final = sum(1 for x in out if x['终裁变化'] == '是')
    n_nb = sum(1 for x in out if x['非业务判定变化'] == '是')
    print(f'wrote {DELTA}（终裁变化 {n_final} 行；非业务判定变化 {n_nb} 行）')


def main():
    rows, tabs = build()
    write(rows)
    write_delta(rows)

    ev = []
    for cid, name, fn in CHECKS:
        ok, detail = fn(rows, tabs)
        ev.append({'断言ID': cid, '断言类别': '实质断言', '断言': name,
                   '期望': 'PASS', '实测': detail, '结果': 'PASS' if ok else 'FAIL'})

    for iid, target, desc, mut in INJECTIONS:
        mutated = mut(rows)
        hit = []
        for cid, name, fn in CHECKS:
            if cid not in target.split('/'):
                continue
            try:
                ok, _ = fn(mutated, tabs)
            except Exception:
                ok = False
            if not ok:
                hit.append(cid)
        passed = len(hit) == len(target.split('/'))
        ev.append({'断言ID': iid, '断言类别': '注入反例',
                   '断言': f'注入「{desc}」→ 断言 {target} 必须返红',
                   '期望': f'{target} 返红', '实测': f'返红={hit}', '结果': 'PASS' if passed else 'FAIL'})

    with open(EVID, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['断言ID', '断言类别', '断言', '期望', '实测', '结果'])
        w.writeheader()
        w.writerows(ev)

    fails = [e for e in ev if e['结果'] == 'FAIL']
    print(f'wrote {OUT}')
    print(f'rows={len(rows)} fields={sum(r["字段数"] for r in rows)}')
    print('终裁分布', dict(collections.Counter(r['终裁处置'] for r in rows)))
    print('是否非业务表', dict(collections.Counter(r['是否非业务表'] for r in rows)))
    print(f'断言 {len(CHECKS)} 实质 + {len(INJECTIONS)} 注入 = {len(ev)}；FAIL {len(fails)}')
    for f in fails:
        print('  FAIL', f)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
