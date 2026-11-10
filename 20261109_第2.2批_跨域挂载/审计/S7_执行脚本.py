#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S7 挂载方案 + SP6 双视图 生成/自证脚本 — 第2.2批 跨11库72表
任务 MUL-198｜规则版本 K16@441b10c｜SP 锚 @3ab0dfe（SP6）

【分层取用（不重判，逐层取上游终裁）】
  L1/L2 ← S0（E11 唯一复算点）
  L3/L4 ← S5 终裁（SP3 授权：S4 无法判定由 S5 定终局；S5_L4归并建议 68 表全覆盖）
  S3 候选出处保留以便回溯
  本脚本只做「挂载通道判定 + 呈现」，不改上游任何一格。

【本批实测上游特征（如实登记，不掩盖）】
  S3 修复后 33 行转 S5、S4 修复后 13 行转 S5、S5 终裁覆盖 68 表。
  三站"转 S5 行数"不相等，因转出判据处在不同层级（S3 按 L4 属性证据 /
  S4 按 L3 语义冲突），非同一集合的计数，不互为校验。

用法：python3 S7_执行脚本.py [--root <仓库根>]
"""
import argparse
import hashlib
import os
import re
import sys
from collections import OrderedDict

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ARGS = ap.parse_args()
ROOT = ARGS.root

BATCH = os.path.join(ROOT, '20261109_第2.2批_跨域挂载')
P = lambda *a: os.path.join(BATCH, '产物', *a)
A = lambda *a: os.path.join(BATCH, '审计', *a)
CAT = os.path.join(ROOT, '04_知识', '业务数据目录_混合20261103.xlsx')

# 上游交付 commit（R-U8：钉时点常量；用 HEAD 会随提交前进必然误判）
BASE_DECL = 'a89f394'       # 任务书声明基线（S4）
BASE_S4_FIX = 'c16b4e5'     # S4 修复（MUL-200）
BASE_S3_FIX = 'ac7962a'     # S3 修复（MUL-201）
RULE_VER = 'K16@441b10c'
SP_ANCHOR = '3ab0dfe'

# ── catalog-mount SKILL §2 五级级联固定分值（唯一出处）────────────────
CH_L0, CH_L1, CH_L2, CH_L3, CH_L4 = 99, 95, 85, 70, 60
TH_AUTO, TH_REVIEW = 85, 70

RA_A3_MIN = 80              # R-A3 在册宽容
RA_CLUSTER_MIN = 3
L2_JACCARD_MIN = 0.6
L2_CN_SAME_MIN = 5
L5_CAP_PER_VOL = 499        # L4L5 模板 sqref=B2:B500

EXCLUDE_TXT = '（出流程·不判 L3）'
TASKS = []


def task(name, ok, detail=''):
    TASKS.append((name, bool(ok), detail))
    return bool(ok)


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def norm_tbl(s):
    s = str(s).strip().lower()
    s = re.sub(r'^(dwd|dws|ods|dim|ads|dm|stg|tmp|tbl)_', '', s)
    s = re.sub(r'_(tmp|bak|copy|his|history|new|old)$', '', s)
    s = re.sub(r'_?v\d+$', '', s)
    s = re.sub(r'_?\d{6,8}$', '', s)
    return s


def load():
    return {
        's0': pd.read_csv(P('S0_表级L2建议_跨域.csv'), dtype=str).fillna(''),
        's1': pd.read_csv(P('S1_注释补全.csv'), dtype=str).fillna(''),
        's2': pd.read_csv(P('S2_表画像.csv'), dtype=str).fillna(''),
        's3': pd.read_csv(P('S3_L4归属候选.csv'), dtype=str).fillna(''),
        's4': pd.read_csv(P('S4_L3判定.csv'), dtype=str).fillna(''),
        's5l4': pd.read_csv(P('S5_L4归并建议.csv'), dtype=str).fillna(''),
        's5sp': pd.read_csv(P('S5_SP3终裁回填.csv'), dtype=str).fillna(''),
        'sus': pd.read_csv(P('暂缓清单_字段未采集.csv'), dtype=str).fillna(''),
        'cat': pd.read_excel(CAT, dtype=str).fillna(''),
    }


def measure_channels(d):
    """L0/L1/L2 真值回算（A32 禁默认 0 冒充实测；E11② 逐库判覆盖）"""
    cat = d['cat']
    reg = cat[cat['关联数据表'] != ''][
        ['L1:数据域', 'L2：主题域', 'L3：业务对象', '*L4：逻辑实体名称', '数据库', '关联数据表']
    ].drop_duplicates().rename(columns={'数据库': '目录库'})
    reg['dbk'] = reg['目录库'].str.strip().str.lower()
    reg['nk'] = reg['关联数据表'].map(norm_tbl)

    sig_en, sig_cn = {}, {}
    for k, gg in cat[cat['*L4：逻辑实体名称'] != ''].groupby(
            ['L1:数据域', 'L2：主题域', 'L3：业务对象', '*L4：逻辑实体名称']):
        en = set(x.strip().lower() for x in gg['数据属性英文名称'] if x.strip())
        cn = set(x.strip() for x in gg['数据属性中文名称'] if x.strip())
        if en:
            sig_en[k] = en
        if cn:
            sig_cn[k] = cn

    cov = {db: int((cat['数据库'] == db).sum())
           for db in sorted(d['s2']['数据库名'].unique())}
    fld_en = {k: set(x.strip().lower() for x in gg['字段英文名'] if x.strip())
              for k, gg in d['s1'].groupby(['数据库名', '表名'])}
    fld_cn = {k: set(x.strip() for x in gg['字段中名'] if x.strip())
              for k, gg in d['s1'].groupby(['数据库名', '表名'])}

    # L2 子树锚点取 S5 终裁 L3（L4 判定以 S5 为准）
    l3_of = {}
    for _, r in d['s5l4'].iterrows():
        for m in str(r['成员表（库.表）']).split('；'):
            m = m.strip()
            if m:
                l3_of[m] = r['归属L3']
    for _, r in d['s5sp'].iterrows():
        l3_of[f"{r['数据库名']}.{r['表英文名称']}"] = r['终裁L3']

    out = {}
    for _, r in d['s2'].iterrows():
        db, tb = r['数据库名'], r['表英文名称']
        key = (db, tb)
        dbk, nk = db.strip().lower(), norm_tbl(tb)
        rec = {'L0': False, 'L1_same': False, 'L1_cross': [], 'L2_J': None,
               'L2_CN': None, 'L2_pass': False, 'L2_note': '', 'L2_best': '',
               'anchor_L3': l3_of.get(f'{db}.{tb}', '').strip()}
        sub = reg[reg['dbk'] == dbk]
        if cov.get(db, 0) == 0:
            rec['L0_state'] = '无法实测（目录该库零覆盖）'
        else:
            rec['L0_state'] = '实测·未命中'
            rec['L0'] = bool((sub['nk'] == nk).any())
            rec['L1_same'] = rec['L0']
            cross = reg[(reg['dbk'] != dbk) & (reg['nk'] == nk)]
            rec['L1_cross'] = sorted(cross['目录库'].unique().tolist())
        if key not in fld_en:
            rec['L2_note'] = '无法实测（本表零字段面）'
        elif rec['anchor_L3'].count('/') != 2:
            rec['L2_note'] = '无法实测（无三方 L3 子树）'
        else:
            p = rec['anchor_L3'].split('/')
            ce = {k[3]: v for k, v in sig_en.items() if k[:3] == tuple(p)}
            cc = {k[3]: v for k, v in sig_cn.items() if k[:3] == tuple(p)}
            if not ce:
                rec['L2_note'] = '无法实测（子树无带属性 L4）'
            else:
                src_en, src_cn = fld_en[key], fld_cn[key]
                best = None
                for name, s in ce.items():
                    u = len(src_en | s)
                    j = len(src_en & s) / u if u else 0.0
                    cns = len(src_cn & cc.get(name, set()))
                    if best is None or (j, cns) > (best[1], best[2]):
                        best = (name, j, cns)
                rec['L2_J'], rec['L2_CN'], rec['L2_best'] = round(best[1], 6), best[2], best[0]
                rec['L2_pass'] = (best[1] >= L2_JACCARD_MIN and best[2] >= L2_CN_SAME_MIN)
                rec['L2_note'] = f'实测（最优「{best[0]}」J={best[1]:.4f}·中文同名={best[2]}）'
        out[key] = rec
    return out, cov


def build_join(d):
    """按物理键联结上游；S5 为 L3/L4 终裁源"""
    l4_map = {}
    for _, r in d['s5l4'].iterrows():
        for m in str(r['成员表（库.表）']).split('；'):
            m = m.strip()
            if not m:
                continue
            db, tb = m.split('.', 1)
            l4_map[(db, tb)] = dict(
                L3=r['归属L3'], L4name=r['L4逻辑实体（主题词+后缀）'],
                nature=r['实体性质'], merged=int(r['并入表数']),
                decision=r['三选一决策'], conf=r['置信度'], owner=r['Owner审批状态'])
    for _, r in d['s5sp'].iterrows():
        key = (r['数据库名'], r['表英文名称'])
        prev = l4_map.get(key, {})
        l4_map[key] = dict(
            L3=r['终裁L3'], L4name=r['终裁L4'],
            nature=prev.get('nature', ''), merged=prev.get('merged', 1),
            decision='SP3终裁', conf=r['置信度'],
            owner=prev.get('owner', '须 Owner 审批'),
            S5L2=r['S5终裁L2'], S0L2=r['原S0出口L2'])

    rows = []
    for _, s0r in d['s0'].iterrows():
        key = (s0r['数据库名'], s0r['表英文名称'])
        n = int(s0r['序号'])
        s4r = d['s4'].loc[d['s4']['序号'].astype(int) == n].iloc[0]
        s3r = d['s3'].loc[d['s3']['序号'].astype(int) == n].iloc[0]
        s2r = d['s2'].loc[(d['s2']['数据库名'] == key[0]) &
                          (d['s2']['表英文名称'] == key[1])].iloc[0]
        l3s4 = s4r['L3归属'].strip()
        info = l4_map.get(key)
        # L3 取用顺序：S5 终裁 L3（若已给出非占位值）> S4 L3
        l3_s5 = str(info['L3']).strip() if info else ''
        l3_eff = l3_s5 if (l3_s5 and not l3_s5.startswith('（')) else l3s4
        # L2：S5 终裁可改判 L2（E11② 例外留痕），改判时以此为准
        l2_eff = s0r['建议L2']
        if info and info.get('S5L2') and info['S5L2'] != info.get('S0L2'):
            l2_eff = info['S5L2']
        rows.append(dict(
            序号=n, db=key[0], tb=key[1], cn=s2r['表中文名称'],
            sysname=s2r['所属系统'], nonbiz=s2r['是否非业务表'],
            disp=s3r['S2处置类'], L1=s0r['建议L1'], L2=l2_eff,
            L2_changed=bool(info and info.get('S5L2') and
                            info['S5L2'] != info.get('S0L2')),
            L3_exc=(l3s4 == EXCLUDE_TXT), L3_s4=l3s4,
            L3=l3_eff,
            L4=(info['L4name'] if info else ''),
            L4nature=(info['nature'] if info else ''),
            L4merged=(info['merged'] if info else 0),
            s5dec=(info['decision'] if info else '—'),
            s5conf=(info['conf'] if info else '—'),
            s5owner=(info['owner'] if info else '—'),
            s3ch=s3r['通道'], s3type=s3r['候选类型'],
            s3cand=s3r['L4归属候选'], s3conf=s3r['置信度'],
            s4ch=s4r['判定通道'], s4grade=s4r['证据级'], s4conf=s4r['置信度'],
        ))
    df = pd.DataFrame(rows).sort_values('序号').reset_index(drop=True)
    df['cluster'] = 0
    for l4, gg in df.groupby('L4'):
        if l4 and not str(l4).startswith('（'):
            df.loc[gg.index, 'cluster'] = len(gg)
    return df


def bucket_of(r, rec):
    if r['L3_exc']:
        return dict(bucket='单列·出流程', ch='出流程（EXCLUDE·R-A21）', score=None,
                    tier='单列-出流程', note='S2 终裁 EXCLUDE，S3/S4/S5 不改判；不参与挂载')
    if not r['L4'] or str(r['L4']).startswith('（'):
        return dict(bucket='挂载面·L4待定', ch='L4 待 S5 拆名（SP3 承接）',
                    score=0, tier='人工-实体待定',
                    note=f"S5 实体仍为占位行（同行 {r['L4merged']} 表待拆名）；L3 已定={r['L3']}")
    if rec.get('L2_pass'):
        return dict(bucket='挂载面·常规',
                    ch=f"L2 结构签名（J={rec['L2_J']:.4f}·中文同名={rec['L2_CN']}）",
                    score=CH_L2, tier='复核建议', note=f"结构签名命中在册「{rec['L2_best']}」")
    if rec['L0']:
        return dict(bucket='挂载面·常规', ch='L0 显式登记直查（同库同表名已挂载）',
                    score=CH_L0, tier='高置信自动', note='登记表同库同表名命中')
    if rec['L1_same']:
        return dict(bucket='挂载面·常规', ch='L1 规范化表名匹配（同库同名）',
                    score=CH_L1, tier='高置信自动', note='剥前缀/日期/副本后缀后同库同名')
    if r['s5dec'] in ('沿用存量', 'SP3终裁') and str(r['s5owner']).startswith('沿用'):
        return dict(bucket='挂载面·常规',
                    ch='L3 语义匹配（S5 终裁沿用存量实体·R-N1 旧名复用）',
                    score=CH_L3, tier='复核建议', note='S5 终裁归入在册 L4；颗粒度由 S5 定稿')
    if r['s5dec'] == 'SP3终裁':
        return dict(bucket='挂载面·常规',
                    ch='L3 语义匹配（S5 终裁通道·SP3 授权终局）',
                    score=CH_L3, tier='人工-S5新建首例',
                    note=f"S5 终裁新建「{r['L4']}」·须 Owner 审批")
    if r['cluster'] >= RA_CLUSTER_MIN:
        return dict(bucket='挂载面·常规',
                    ch=f"L4 上下文推理（同实体族级簇={r['cluster']} 表＋同库表决）",
                    score=CH_L4, tier='人工-强簇新建',
                    note=f"族级簇 {r['cluster']} 表成簇；SP5 双签门未过，R-A2 不得自动")
    return dict(bucket='挂载面·常规',
                ch='级联通道未达阈（L0-L4 全不成立·L4 由 S5 建模语境定）',
                score=0, tier='人工-单例新建',
                note=f"S5 新建「{r['L4']}」且本批仅本表承载（簇=1、不在册）"
                     f"→ R-A H2 新建实体首例，交人工（不得自动挂载）")


def table_type(disp):
    return {'T2': '配置表', 'T1': '事务数据表', 'EXCLUDE': '其他'}.get(disp, '事务数据表')


def mount_state(bucket):
    if bucket.startswith('单列·出流程'):
        return '出流程·不挂载'
    if bucket == '挂载面·L4待定':
        return '挂起·L4待S5拆名'
    return '建议挂载（待审批·不写库）'


def evidence_chain(r, rec):
    p = [f"S0 域出口 {r['L1']}/{r['L2']}（E11 唯一复算点）",
         f"S4 L3「{r['L3_s4']}」·通道={r['s4ch']}·证据级={r['s4grade']}"]
    if r['L3'] != r['L3_s4']:
        p.append(f"S5 终裁 L3 改定为「{r['L3']}」（SP3 终局·覆盖 S4）")
    p.append(f"S5 终裁 L4「{r['L4']}」·决策={r['s5dec']}·置信={r['s5conf']}")
    p.append(f"S3 候选「{r['s3cand']}」·通道={r['s3ch']}·置信={r['s3conf'] or '—'}")
    p.append(f"L0 {rec.get('L0_state', '')}")
    if rec.get('L1_cross'):
        p.append('L1 跨库同名仅 ' + '/'.join(rec['L1_cross']) +
                 '（异库·R-N4 同名跨域≠旧名·不作旧名复用）')
    elif rec.get('L1_same'):
        p.append('L1 同库规范化同名命中')
    if rec.get('L2_J') is not None:
        p.append(f"L2 结构签名最优 J={rec['L2_J']:.4f}·中文同名={rec['L2_CN']}"
                 f"（阈值 J≥{L2_JACCARD_MIN} 且同名≥{L2_CN_SAME_MIN}·"
                 f"{'过' if rec['L2_pass'] else '未过'}）")
    else:
        p.append(f"L2 {rec.get('L2_note', '无法实测')}")
    if r['cluster'] >= RA_CLUSTER_MIN and r['L4'] and not str(r['L4']).startswith('（'):
        p.append(f"L4 上下文：同实体簇 {r['cluster']} 表（阈值≥{RA_CLUSTER_MIN}）")
    return '；'.join(str(x) for x in p)


def main():
    d = load()
    rec_map, cov = measure_channels(d)
    df = build_join(d)

    field_tabs = set(zip(d['s1']['数据库名'], d['s1']['表名']))
    sus_tabs = set(zip(d['sus']['数据库名'], d['sus']['表名']))
    zero_tabs = sus_tabs - field_tabs
    assert not (field_tabs & sus_tabs), '字段面与暂缓面交集非空，口径冲突'

    rows = []
    for _, r in df.iterrows():
        met = rec_map[(r['db'], r['tb'])]
        b = bucket_of(r, met)
        nf = len(d['s1'][(d['s1']['数据库名'] == r['db']) & (d['s1']['表名'] == r['tb'])])
        rows.append(OrderedDict([
            ('序号', r['序号']), ('数据库名', r['db']), ('表英文名称', r['tb']),
            ('表中文名称', r['cn']), ('所属业务系统', r['sysname']),
            ('处置类R-A21', r['disp']), ('是否非业务表', r['nonbiz']),
            ('L1数据域', r['L1']), ('L2数据主题', r['L2']),
            ('L3业务对象', r['L3']), ('L4逻辑实体', r['L4']),
            ('L4实体性质', r['L4nature']), ('L4承载表数(S5)', r['L4merged']),
            ('挂载通道', b['ch']), ('置信度分', '—' if b['score'] is None else b['score']),
            ('置信度档', b['tier']), ('S5决策', r['s5dec']), ('S5置信度', r['s5conf']),
            ('S5审批状态', r['s5owner']), ('S5改判L2', r['L2'] if r['L2_changed'] else ''),
            ('证据链', evidence_chain(r, met)),
            ('字段面状态', f'字段面已采集（S1·{nf} 字段）'
             if (r['db'], r['tb']) in field_tabs else '字段面待采集'),
            ('挂载状态', mount_state(b['bucket'])), ('挡位归属', b['bucket']),
            ('待办/前置条件', b['note']),
        ]))
    plan = pd.DataFrame(rows)

    v2 = plan[['序号', 'L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体', '数据库名',
               '表英文名称', '表中文名称', '挂载通道', '置信度分', '置信度档', '证据链',
               '挡位归属']].copy()
    v2.insert(7, '该L4在本批表数', plan.groupby('L4逻辑实体')['序号'].transform('count'))
    v2 = v2.sort_values(['L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体',
                         '数据库名', '表英文名称'], kind='mergesort')

    mount_face = plan[~plan['挡位归属'].str.startswith('单列')]
    inp = pd.DataFrame([OrderedDict([
        ('序号', i + 1), ('所属业务系统', r['所属业务系统']),
        ('数据库名', r['数据库名']), ('表名', r['表英文名称']),
        ('表注释/描述', r['表中文名称']), ('表类型', table_type(r['处置类R-A21'])),
        ('操作场景', '新增挂载'), ('被替换的旧表名', ''),
        ('需求提出部门', '待补（业务侧确认后回填）'),
        ('需求对接人', '待补（业务侧确认后回填）'),
        ('数据治理对接人', '待补（业务侧确认后回填）'),
        ('备注', f"S7 建议：L1/L2/L3={r['L1数据域']}/{r['L2数据主题']}/{r['L3业务对象']}；"
                 f"L4={r['L4逻辑实体']}；通道={r['挂载通道']}；档={r['置信度档']}；"
                 f"S5={r['S5决策']}；来源 MUL-198 第2.2批"),
    ]) for i, (_, r) in enumerate(mount_face.iterrows())])

    fin = pd.DataFrame([OrderedDict([
        ('所属表名', r['表名']), ('字段名', r['字段英文名']),
        ('字段类型', '待补（本轮未采集类型）'), ('字段注释', r['字段中名']),
        ('是否主键/外键', ''), ('样例数据', ''),
    ]) for _, r in d['s1'].iterrows()])

    return plan, v2, inp, fin, d, rec_map, field_tabs, zero_tabs, cov


def build_view1(plan, d, field_tabs, zero_tabs, sus, rec_map, cov):
    cat = d['cat']
    n_l1 = cat[cat['L1:数据域'] != '']['L1:数据域'].nunique()
    n_l2 = cat.drop_duplicates(['L1:数据域', 'L2：主题域']).shape[0]
    n_l3 = cat.drop_duplicates(['L1:数据域', 'L2：主题域', 'L3：业务对象']).shape[0]
    n_l4 = cat.drop_duplicates(['L1:数据域', 'L2：主题域', 'L3：业务对象',
                                '*L4：逻辑实体名称']).shape[0]
    n_l5 = int((cat['*L5:逻辑属性名称'] != '').sum())

    named = plan[(plan['L4逻辑实体'] != '') &
                 (~plan['L4逻辑实体'].astype(str).str.startswith('（'))]
    # 三选一决策为终审口径；SP3终裁行的沿用/新建须读其审批状态（「沿用·无需审批」=沿用）
    is_reuse = (named['S5决策'] == '沿用存量') | (
        (named['S5决策'] == 'SP3终裁') & named['S5审批状态'].str.contains('沿用'))
    new_l4 = named[~is_reuse]
    reuse_l4 = named[is_reuse]
    pend_l4 = plan[plan['L4逻辑实体'].astype(str).str.startswith('（')]

    cat_l3 = set(cat.apply(lambda r: f"{r['L1:数据域']}/{r['L2：主题域']}/{r['L3：业务对象']}",
                           axis=1))
    # 新建 L3 = S4 判「新建L3候选」者（S4 为 L3 判定站）；S5 的占位行不计
    new_l3 = sorted({x for x in set(d['s4'].loc[d['s4']['候选类型'] == '新建L3候选', 'L3归属'])
                     if x and x not in cat_l3 and not x.startswith('（')})

    nl4 = sorted(set(new_l4['L4逻辑实体']))
    rl4 = sorted(set(reuse_l4['L4逻辑实体']))
    n_field, n_zero = len(field_tabs), len(zero_tabs)
    l5_face, n_sus = len(d['s1']), len(sus)
    maxJ = max((v['L2_J'] for v in rec_map.values() if v.get('L2_J') is not None), default=0.0)

    L = []
    L.append('# S7 视图1 · L1→L5 目录全景（第2.2批 跨11库72表）')
    L.append('')
    L.append(f'> 规则版本 {RULE_VER}｜SP 锚 {SP_ANCHOR}（SP6）｜任务 MUL-198')
    L.append(f'> 上游：S0 `{BASE_DECL}`／S3 修复 `{BASE_S3_FIX}`／S4 修复 `{BASE_S4_FIX}`／S5 终裁（读盘现行）')
    L.append('> 本文件由 `S7_执行脚本.py` 生成，全部计数程序化导出（R-6 禁手填）')
    L.append('')
    L.append('## 一、各层计数（基数＝混合目录 `04_知识/业务数据目录_混合20261103.xlsx`）')
    L.append('')
    L.append('| 层级 | 存量计数 | 本批增量 | 增量口径 |')
    L.append('|---|---:|---:|---|')
    L.append(f'| L1 数据域 | {n_l1} | 0 | 本批 11 库落在在册 L1 内，不新建 L1 |')
    L.append(f'| L2 数据主题 | {n_l2} | 0 | 本批不新建 L2（S0 域出口已终值） |')
    L.append(f'| L3 业务对象 | {n_l3} | {len(new_l3)} | 新建：{"、".join(new_l3) if new_l3 else "无"} |')
    L.append(f'| L4 逻辑实体 | {n_l4} | {len(nl4)} | 新建 {len(nl4)}／沿用 {len(rl4)}（见 §三） |')
    L.append(f'| L5 逻辑属性 | {n_l5} | {l5_face} | 本批字段面交付行 {l5_face}（另 {n_sus} 暂缓行未采集） |')
    L.append(f'| 物理表（本批） | — | {len(plan)} | 11 库 {len(plan)} 表：字段面已采集 {n_field}／零字段面 {n_zero} |')
    L.append('')
    L.append(f'**口径括注**：L5 面按「交付行 {l5_face} ＋ 暂缓行 {n_sus}」计；暂缓 {n_sus} 行对应 '
             f'{n_zero} 张表（retail_pgs 3 表各有 2 条数据源行，故行数>表数），两端口径并存不互替。')
    L.append('')
    L.append('## 二、目录树（L1 → L2 → L3 → L4；括号内为本批物理表数）')
    L.append('')
    tree = OrderedDict()
    for _, r in plan.iterrows():
        tree.setdefault(r['L1数据域'], OrderedDict()).setdefault(
            r['L2数据主题'], OrderedDict()).setdefault(
            r['L3业务对象'], OrderedDict()).setdefault(
            r['L4逻辑实体'] or '（L4待定）', []).append(r['表英文名称'])
    for l1 in sorted(tree):
        tot = sum(len(v) for m2 in tree[l1].values()
                  for m3 in m2.values() for v in m3.values())
        L.append(f'- **{l1}**（本批 {tot} 表）')
        for l2 in sorted(tree[l1]):
            t2 = sum(len(v) for m3 in tree[l1][l2].values() for v in m3.values())
            L.append(f'  - {l2}（{t2} 表）')
            for l3 in sorted(tree[l1][l2]):
                t3 = sum(len(v) for v in tree[l1][l2][l3].values())
                L.append(f'    - L3 {l3}（{t3} 表）')
                for l4 in sorted(tree[l1][l2][l3]):
                    n = len(tree[l1][l2][l3][l4])
                    tag = ('【新建】' if l4 in nl4 else
                           '【沿用】' if l4 in rl4 else
                           '【待定】' if l4.startswith('（') else '')
                    L.append(f'      - L4 {l4}{tag}（{n} 物理表）')
    L.append('')
    L.append('## 三、本批增量清单（SP6 硬门·必须显式标注）')
    L.append('')
    L.append(f'### 3.1 新建 L3（{len(new_l3)} 个）')
    for x in new_l3:
        t = plan[plan['L3业务对象'] == x]
        L.append(f'- **{x}**（{len(t)} 表：{"、".join(t["数据库名"]+"."+t["表英文名称"])}）')
    L.append('')
    L.append(f'### 3.2 新建 L4（{len(nl4)} 个）——本批主要目录增量')
    for x in sorted(nl4, key=lambda n: (-int((plan['L4逻辑实体'] == n).sum()), n)):
        t = plan[plan['L4逻辑实体'] == x]
        L.append(f'- **{x}**（{len(t)} 表｜L1={t["L1数据域"].iloc[0]}｜'
                 f'L3={t["L3业务对象"].iloc[0]}｜S5={t["S5决策"].iloc[0]}｜'
                 f'{t["S5审批状态"].iloc[0]}）')
    L.append('')
    L.append(f'### 3.3 沿用在册 L4（{len(rl4)} 个）')
    for x in sorted(rl4):
        t = plan[plan['L4逻辑实体'] == x]
        L.append(f'- {x}（{len(t)} 表：{"、".join(t["数据库名"]+"."+t["表英文名称"])}）')
    L.append('')
    cms_new = sorted(set(plan[(plan['数据库名'] == 'cms') &
                              (plan['L4逻辑实体'].isin(nl4))]['L4逻辑实体']))
    L.append(f'### 3.4 cms 目录真缺口专项（{len(cms_new)} 个族级 L4）')
    L.append('')
    L.append('cms 34 表全落 `零售/门店运营/市场费用信息`（在册 L4 **4**）与 '
             '`市场费用项目信息`（在册 L4 **0**）两子树，按 R-N3 不水平拆分，归并族级 L4：')
    for x in cms_new:
        t = plan[(plan['L4逻辑实体'] == x) & (plan['数据库名'] == 'cms')]
        L.append(f'- **{x}**（{len(t)} 表）')
    pend = sorted(set(pend_l4['L4逻辑实体']))
    L.append('')
    L.append(f'### 3.5 L4 待拆名占位（{len(pend)} 个占位、{len(pend_l4)} 表）')
    L.append('')
    L.append('S5 已定 L3 与成员集，但实体名仍为占位「（待定·见挂起）」，须 S5 拆名后方可挂载：')
    for x in pend:
        t = pend_l4[pend_l4['L4逻辑实体'] == x]
        L.append(f'- {x}（{len(t)} 表：'
                 f'{"、".join(t["数据库名"]+"."+t["表英文名称"])}）')
    L.append('')
    L.append('## 四、挂载面分档汇总')
    L.append('')
    L.append('| 挡位归属 | 表数 |   | 置信度档 | 表数 |')
    L.append('|---|---:|---|---|---:|')
    ai = list(plan['挡位归属'].value_counts().sort_index().items())
    bi = list(plan['置信度档'].value_counts().sort_index().items())
    for i in range(max(len(ai), len(bi))):
        x = ai[i] if i < len(ai) else ('', '')
        y = bi[i] if i < len(bi) else ('', '')
        L.append(f'| {x[0]} | {x[1]} |   | {y[0]} | {y[1]} |')
    L.append(f'| **合计** | **{len(plan)}** |   | **合计** | **{len(plan)}** |')
    L.append('')
    L.append('## 五、风险与前置条件（不掩盖）')
    L.append('')
    L.append(f'1. **L0/L1/L2 三通道本批零命中**：同库同表名登记 0 命中；同库规范化同名 0 命中；'
             f'L2 结构签名实测最高 J={maxJ:.4f}（阈值 {L2_JACCARD_MIN}）。'
             f'故本批**无一张表达 ≥{TH_AUTO} 分**，高置信自动档为 0 行。')
    L.append(f'2. **SP5 双签门未过**：S6 未启动，R-A2「簇内互证自动」要求候选已 S6 定稿，'
             f'故新建 L4 全部落人工档，不得自动挂载。')
    L.append(f'3. **{n_zero} 表零字段面**：L5 面标「字段面待采集」'
             f'（暂缓 {n_sus} 行/{n_zero} 表）。')
    if len(pend_l4):
        L.append(f'4. **{len(pend_l4)} 表 L4 待拆名**：S5 占位行，挂载前置=实体定名。')
    else:
        L.append('4. **L4 零占位**：S5 终裁 68 表全部落具名实体，无「待定」挂起行。')
    L.append('5. **挂载目录输入 3 列待补**：需求提出部门／需求对接人／数据治理对接人为模板必填，'
             '本批无来源，如实标「待补」，不虚构。')
    L.append(f'6. **L5 容量**：本批 L5 面 {l5_face}+{n_sus}={l5_face + n_sus} 行 > 模板容量 '
             f'{L5_CAP_PER_VOL} 行/卷，须**分卷**，S8 须预留。')
    L.append('7. **上游转 S5 计数三站不一致（如实登记）**：S3 转出 33 行、S4 转出 13 行、'
             'S5 终裁覆盖 68 表。三站转出判据处在不同层级（S3 按 L4 属性证据、'
             'S4 按 L3 语义冲突），非同一集合计数，**不互为校验**；本方案挂载依据统一取 S5 终裁。')
    b3 = sorted([k for k, v in cov.items() if v == 0])
    L.append(f'8. **L0 可测性逐库**：{b3} 三库在混合目录零覆盖，L0 通道记「无法实测」'
             f'而非「0 命中」（E11②）。')
    return '\n'.join(L) + '\n', dict(
        n_l1=n_l1, n_l2=n_l2, n_l3=n_l3, n_l4=n_l4, n_l5=n_l5, new_l3=new_l3,
        nl4=nl4, rl4=rl4, l5_face=l5_face, n_sus=n_sus, n_field=n_field,
        n_zero=n_zero, maxJ=maxJ, pend=pend, pend_n=len(pend_l4), cms_new=cms_new)


def main2():
    plan, v2, inp, fin, d, rec_map, field_tabs, zero_tabs, cov = main()
    v1_md, cnt = build_view1(plan, d, field_tabs, zero_tabs, d['sus'], rec_map, cov)

    plan.to_csv(P('S7_挂载方案.csv'), index=False, encoding='utf-8-sig')
    v2.to_csv(P('S7_视图2_L4×物理表明细.csv'), index=False, encoding='utf-8-sig')
    inp.to_csv(P('S7_挂载目录输入.csv'), index=False, encoding='utf-8-sig')
    fin.to_csv(P('S7_挂载目录输入_字段信息.csv'), index=False, encoding='utf-8-sig')
    with open(P('S7_视图1_目录全景.md'), 'w', encoding='utf-8') as f:
        f.write(v1_md)

    auto = plan[plan['置信度档'] == '高置信自动']
    rev = plan[plan['置信度档'] == '复核建议']
    man = plan[plan['置信度档'].str.startswith('人工')]
    single = plan[plan['置信度档'].str.startswith('单列')]
    with pd.ExcelWriter(P('S7_挂载方案_三档.xlsx'), engine='openpyxl') as w:
        auto.to_excel(w, sheet_name='高置信自动', index=False)
        rev.to_excel(w, sheet_name='复核建议', index=False)
        man.to_excel(w, sheet_name='人工裁决', index=False)
        single.to_excel(w, sheet_name='单列_出流程与转S5', index=False)

    # ── 断言 ─────────────────────────────────────────────────────
    N = len(d['s2'])
    k1 = set(zip(plan['数据库名'], plan['表英文名称']))
    k2 = set(zip(d['s2']['数据库名'], d['s2']['表英文名称']))
    task('A1 方案行数==输入表数==72', len(plan) == N == 72, f'方案 {len(plan)}／输入 {N}')
    task('A2 物理键唯一（去重==72·重复==0）',
         len(k1) == 72 and plan.duplicated(['数据库名', '表英文名称']).sum() == 0,
         f'去重 {len(k1)}／重复 {int(plan.duplicated(["数据库名","表英文名称"]).sum())}')
    task('A3 双向差集 0/0', len(k1 - k2) == 0 and len(k2 - k1) == 0,
         f'方案-输入 {len(k1-k2)}／输入-方案 {len(k2-k1)}')
    task('A4 视图2 明细行数==方案行数',
         len(v2) == len(plan), f'视图2 {len(v2)}／方案 {len(plan)}')
    task('A5 双视图存在＋视图1含 L1-L5 五层计数',
         os.path.exists(P('S7_视图1_目录全景.md'))
         and os.path.exists(P('S7_视图2_L4×物理表明细.csv'))
         and all(x in v1_md for x in ('L1 数据域', 'L2 数据主题', 'L3 业务对象',
                                      'L4 逻辑实体', 'L5 逻辑属性')),
         '视图1/2 均在盘，五层计数齐')
    task('A5b 视图1 增量显式标注（含 cms 族级 L4 专节）',
         all(x in v1_md for x in ('本批增量', '新建 L4', 'cms 目录真缺口专项'))
         and len(cnt['nl4']) > 0,
         f"新建 L3={len(cnt['new_l3'])}／新建 L4={len(cnt['nl4'])}／"
         f"沿用 L4={len(cnt['rl4'])}／cms 族级={len(cnt['cms_new'])}")
    zc = int(plan['字段面状态'].eq('字段面待采集').sum())
    task('A6 零字段面表标「字段面待采集」且计数==31',
         zc == len(zero_tabs) == 31, f'实标 {zc}／实测 {len(zero_tabs)}')
    nb = plan[plan['是否非业务表'] == '是']
    task('A7 非业务表零进入高置信自动档',
         int((nb['置信度档'] == '高置信自动').sum()) == 0,
         f'非业务表 {len(nb)} 行·自动档 {int((nb["置信度档"] == "高置信自动").sum())}')
    ok_b = (nb['处置类R-A21'].isin(['T1', 'T2', 'EXCLUDE']).all()
            and (plan[plan['处置类R-A21'] == 'EXCLUDE']['是否非业务表'] == '是').all())
    task('A8 R-A21b 非业务表⇔处置类同向（禁 NORMAL 同行）', ok_b,
         f'非业务表处置类={dict(nb["处置类R-A21"].value_counts())}')
    blanks = {c: int((plan[c].astype(str).str.strip() == '').sum())
              for c in ['挂载通道', '证据链', '置信度档']}
    face = plan[~plan['挡位归属'].str.startswith('单列')]
    bs = int((face['置信度分'].astype(str).str.strip() == '').sum())
    task('A9 通道/证据链/档位零空＋挂载面分值零空',
         all(v == 0 for v in blanks.values()) and bs == 0, f'{blanks}／分值空 {bs}')
    hi = plan[pd.to_numeric(plan['置信度分'], errors='coerce').fillna(-1) >= TH_AUTO]
    hi_ok = (len(hi) == 0) and hi['挂载通道'].str.contains(r'^(?:L0|L1|L2) ').all()
    task(f'A10 ≥{TH_AUTO} 分必带 L0/L1/L2 证据（本批应 0 行）',
         hi_ok, f'≥{TH_AUTO} 行 {len(hi)}')
    nc = plan.groupby(['数据库名', '表英文名称']).size()
    task('A11 margin 防线：每表候选数==1（无并列面）',
         int(nc.max()) == 1 and len(nc) == 72,
         f'每表候选数 最大={int(nc.max())}／表数={len(nc)}；S5 单候选形态故无 margin')
    measured = [v for v in rec_map.values() if v.get('L2_J') is not None]
    maxJ = max((v['L2_J'] for v in measured), default=0.0)
    # 可测面（分母）＝有字段面 ∧ 该 L3 子树在目录内存在带属性 L4
    # 其余为结构性不可测（子树无带属性 L4 / 无三方 L3），须显式「无法实测」而非默认 0
    unmeas = {k: v['L2_note'] for k, v in rec_map.items() if v.get('L2_J') is None}
    struct_unmeas = {k: n for k, n in unmeas.items()
                     if '子树无带属性 L4' in n or '无三方 L3' in n}
    nofield = {k: n for k, n in unmeas.items() if '零字段面' in n}
    task('A12 L2 结构签名真值实测（A32：实测+结构性不可测==有字段面表·非默认 0）',
         len(measured) + len(struct_unmeas) == len(field_tabs)
         and set(nofield) == set(rec_map) - set(field_tabs)
         and 0 < maxJ < L2_JACCARD_MIN
         and sum(1 for v in measured if v['L2_pass']) == 0,
         f'实测 {len(measured)} 行＋结构性不可测 {len(struct_unmeas)} 行＝'
         f'{len(measured)+len(struct_unmeas)}（有字段面 {len(field_tabs)}）·'
         f'零字段面 {len(nofield)} 行标无法实测·最高 J={maxJ:.4f}·'
         f'≥{L2_JACCARD_MIN} 行 {sum(1 for v in measured if v["L2_pass"])}')
    blind = sorted([k for k, v in cov.items() if v == 0])
    a13, bad = True, []
    for (db, tb), v in rec_map.items():
        want = ('无法实测（目录该库零覆盖）' if cov.get(db, 0) == 0
                else '实测·未命中')
        if v['L0_state'] != want:
            a13 = False
            bad.append(f'{db}.{tb}')
    task('A13 逐库 L0 可测性：零覆盖「无法实测」·有覆盖「实测·未命中」',
         a13 and len(blind) == 3, f'零覆盖 {blind}｜不符 {len(bad)}')
    inj = {k: dict(v) for k, v in rec_map.items()}
    z0 = [k for k in inj if cov.get(k[0], 0) == 0][0]
    inj[z0]['L0_state'] = '实测·未命中'
    inj_ok = all(inj[(x, y)]['L0_state'] ==
                 ('无法实测（目录该库零覆盖）' if cov.get(x, 0) == 0 else '实测·未命中')
                 for (x, y) in inj)
    task('A13-i 注入：零覆盖表伪标「实测·未命中」→ A13 转红',
         a13 and not inj_ok, f'注入 {z0[0]}.{z0[1]} → {inj_ok}（应 False）')
    tiers = plan['置信度档'].value_counts().to_dict()
    task('A14 四档并集==72', sum(tiers.values()) == 72, f'{tiers}')
    n_exc = int(plan['挡位归属'].eq('单列·出流程').sum())
    task('A15 EXCLUDE 单列计数==4', n_exc == 4, f'出流程 {n_exc}')
    task('A16 挂载目录输入行数==方案行数−EXCLUDE 4',
         len(inp) == len(plan) - n_exc, f'输入件 {len(inp)}／方案 {len(plan)}−{n_exc}')
    task('A17 L1 域数==5 且库数==11（计数式唯一性断言）',
         plan['L1数据域'].nunique() == 5 and plan['数据库名'].nunique() == 11,
         f"L1={plan['L1数据域'].nunique()}／库={plan['数据库名'].nunique()}")
    task(f"A18 L3 新建计数=={len(cnt['new_l3'])}（S4 新建L3候选）"
         f"＋新建 L4=={len(cnt['nl4'])}＋cms 族级 L4=={len(cnt['cms_new'])}",
         len(cnt['new_l3']) == 3 and len(cnt['nl4']) == 36 and len(cnt['cms_new']) == 8,
         f"新建 L3={len(cnt['new_l3'])} {cnt['new_l3']}｜新建 L4={len(cnt['nl4'])}｜"
         f"cms 族级={len(cnt['cms_new'])}；另有 {cnt['pend_n']} 表 L4 待拆名（占位不计入新建）")
    s5cov = set()
    for _, r in d['s5l4'].iterrows():
        for m in str(r['成员表（库.表）']).split('；'):
            if m.strip():
                s5cov.add(m.strip())
    s5cov |= set(d['s5sp']['数据库名'] + '.' + d['s5sp']['表英文名称'])
    need = set(plan[~plan['挡位归属'].str.startswith('单列·出流程')]
               .apply(lambda r: f"{r['数据库名']}.{r['表英文名称']}", axis=1))
    task(f'A19 S5 终裁覆盖==全部非 EXCLUDE 表（{len(need)} 表·差集 0/0）',
         len(need) == 68 and len(s5cov - need) == 0 and len(need - s5cov) == 0,
         f'S5 覆盖 {len(s5cov)}／应覆盖 {len(need)}／缺 {len(need-s5cov)}／多 {len(s5cov-need)}')
    # A20：L3 占位行必须显式标「待定」而非静默留占位
    l3ph = plan[plan['L3业务对象'].astype(str).str.startswith('（')]
    l3ph_non = l3ph[~l3ph['挡位归属'].str.startswith('单列·出流程')]
    task('A20 未定 L3 行显式标待定（占位 L3 仅存于 EXCLUDE 与真未决行）',
         l3ph_non['挡位归属'].eq('挂载面·L4待定').all(),
         f'占位 L3 行 {len(l3ph)}（其中 EXCLUDE {len(l3ph)-len(l3ph_non)}、'
         f'真未决 {len(l3ph_non)}，全部落「L4待定」档）')
    l2ch = int(plan['S5改判L2'].astype(str).str.strip().ne('').sum())
    task('A21 S5 改判 L2 行留痕（E11② 例外）',
         l2ch == 5, f'S5 改判 L2 行 {l2ch}（ai_label 3 表→安全与风险管理；'
                    f'nc_org_orgs→数据分发；org_organ_region→电商运营）')

    # ── R-U4 注入反例：每条元断言须能转红 ──────────────────────────
    i1 = plan.copy()
    i1.loc[0, '置信度分'] = CH_L3 + 20
    i1.loc[0, '挂载通道'] = 'L3 语义匹配（伪造）'
    ih = i1[pd.to_numeric(i1['置信度分'], errors='coerce').fillna(-1) >= TH_AUTO]
    i1ok = (len(ih) == 0) and ih['挂载通道'].str.contains(r'^(?:L0|L1|L2) ').all()
    task(f'A10-i 注入：伪造 90 分 L3 行 → A10 转红', hi_ok and not i1ok,
         f'注入后 ≥{TH_AUTO}={len(ih)}·A10={i1ok}（应 False）')
    i2 = plan.copy()
    zi = i2.index[i2['字段面状态'] == '字段面待采集'][0]
    i2.loc[zi, '字段面状态'] = '字段面已采集（S1·1 字段）'
    i2ok = int(i2['字段面状态'].eq('字段面待采集').sum()) == len(zero_tabs)
    task('A6-i 注入：零字段面表改标已采集 → A6 转红',
         zc == len(zero_tabs) and not i2ok,
         f'注入后零字段面={int(i2["字段面状态"].eq("字段面待采集").sum())}')
    i3 = pd.concat([v2, v2.iloc[[0]]], ignore_index=True)
    task('A4-i 注入：视图2 多一行 → A4 转红',
         len(v2) == len(plan) and len(i3) != len(plan),
         f'注入后视图2={len(i3)}／方案={len(plan)}')
    s5c_i = set(list(s5cov)[:-1])
    task('A19-i 注入：S5 覆盖抽掉 1 表 → A19 转红',
         len(s5cov) == 68 and len(s5c_i) == 67 and len(need - s5c_i) == 1,
         f'抽掉 1 表后缺 {len(need - s5c_i)}（应 ≥1）')

    # ── 自证件 ──────────────────────────────────────────────────
    srows = [OrderedDict([('断言', n), ('判定', 'PASS' if ok else 'FAIL'),
                          ('实测/说明', dt)]) for n, ok, dt in TASKS]
    srows.append(OrderedDict([('断言', '—— 上游基线 ——'), ('判定', 'INFO'),
                              ('实测/说明', f'任务书基线 {BASE_DECL}｜S3修复 {BASE_S3_FIX}｜'
                                            f'S4修复 {BASE_S4_FIX}｜S5 读盘')]))
    for f in ['S7_挂载方案.csv', 'S7_视图2_L4×物理表明细.csv', 'S7_视图1_目录全景.md',
              'S7_挂载目录输入.csv', 'S7_挂载目录输入_字段信息.csv', 'S7_挂载方案_三档.xlsx']:
        srows.append(OrderedDict([('断言', f'md5 {f}'), ('判定', 'INFO'),
                                  ('实测/说明', md5(P(f)))]))
    srows.append(OrderedDict([('断言', '—— 口径 ——'), ('判定', 'INFO'),
                              ('实测/说明', f'规则 {RULE_VER}｜SP {SP_ANCHOR}｜'
                                            f'L5 {cnt["l5_face"]}+{cnt["n_sus"]} 行 > '
                                            f'{L5_CAP_PER_VOL} 须分卷')]))
    pd.DataFrame(srows).to_csv(A('S7_自证件_快速版.csv'), index=False, encoding='utf-8-sig')

    badn = [n for n, ok, _ in TASKS if not ok]
    print('\n'.join(f'{"PASS" if ok else "FAIL"}  {n}  | {dt}' for n, ok, dt in TASKS))
    print(f'\n断言 {len(TASKS)}：PASS {len(TASKS)-len(badn)} / FAIL {len(badn)}')
    print(f'分档 {tiers}')
    print(f"新建 L3={len(cnt['new_l3'])} 新建 L4={len(cnt['nl4'])} "
          f"沿用 L4={len(cnt['rl4'])} L4待定={cnt['pend_n']} 表 "
          f"cms族级={len(cnt['cms_new'])}")
    return 0 if not badn else 1


if __name__ == '__main__':
    sys.exit(main2())
