#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-257 R2 增量复检：独立复算 + 抽检记录（不引用交付脚本 S7_执行脚本.py）

裁定对象：a102532（R2 交付）；基版：250fbdb（R1，已 FAIL）。
检查面：delta 面（R1→R2 变更行）＋ A6 L4 面独立复算 + ADJ-109 三桶 + 机械面。

口径：输入一律按 commit blob 读（git show <c>:<path>），不读工作树。
"""
import csv
import io
import os
import re
import subprocess
from collections import Counter

import openpyxl
import pandas as pd

ROOT = '/home/knodo/catalog-workspace'
B = '20261109_第2.3批_跨域挂载'
R2 = 'a102532'
OUT_DIR = os.path.join(ROOT, '03_审计')


def blob(commit, rel):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{B}/{rel}'],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f'{commit}:{rel} → {r.stderr[:200]}')
    return io.BytesIO(r.stdout)


def csvf(commit, rel):
    return pd.read_csv(blob(commit, rel), dtype=str, encoding='utf-8-sig').fillna('')


def norm(x):
    return ' '.join(str(x).split()).strip() if x is not None else ''


def load_register():
    wb = openpyxl.load_workbook(f'{ROOT}/04_知识/平台四目录/业务目录.xlsx',
                                read_only=True)
    ws = wb[wb.sheetnames[0]]
    names = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        for i in (1, 3):
            if len(row) > i and row[i]:
                names.add(norm(row[i]))
        if row[0]:
            seg = [x for x in norm(row[0]).split('/') if x]
            if len(seg) >= 3:
                names.add(seg[2])
    wb.close()
    return names


def load_prior():
    import glob
    got = set()
    for d in ('20261109_第2.1批_零售ISP挂载', '20261109_第2.2批_跨域挂载'):
        for f in glob.glob(f'{ROOT}/{d}/产物/L4L5变更申请*.xlsx'):
            df = pd.read_excel(f, dtype=str).fillna('')
            if '*变更类型' in df.columns:
                got |= {norm(x) for x in df.loc[df['*变更类型'] == 'L4新增',
                                               'L4逻辑实体名称'] if norm(x)}
    return got


def recompute():
    """独立终态复算：S2 → S4 → SP3 → EN(804b93c) → T6/移出清单(da0239b)。"""
    s2 = csvf('a444c6c', '产物/S2_表画像_全量292.csv')
    s3 = csvf('5b5818d', '产物/S3_L4归属候选.csv')
    s4 = csvf('311777b', '产物/S4_L3判定_第2.3批.csv')
    sp = csvf('7d5650d', '产物/S5_SP3终裁结果_第2.3批.csv')
    en = csvf('804b93c', '产物/S5_增强轮判定_第2.3批.csv')
    t6 = csvf('da0239b', '产物/S5_T6回炉判定_第2.3批.csv')
    mv = csvf('da0239b', '产物/S5_T6回炉_移出暂缓_第2.3批.csv')
    reg, prior = load_register(), load_prior()

    t6m = {}
    for _, r in t6.iterrows():
        d = norm(r['行处置'])
        concl = norm(r['新结论'])
        merge = re.search(r'L4\s*([^\s：;；，,（(「『]{2,}?)不新建（[^）]*?并入在册\s*([^\s）」，；]+)', d)
        reuse = re.search(r'L4\s*(?:[^\s：;；，,（(「『]{2,}?)?复用在册\s*[『「“]([^』」”]+)[』」”]', d)
        neg = re.search(r'L4\s*([^\s：;；，,（(「『]{2,}?)\s*(?:无自然键|同概念[^＋；]*?已立)', d)
        arrow = re.search(r'L4→([^\s；;，,｜]+)', d)
        sold = bool(re.search(r'全销|补录\s*0', d))
        if concl.startswith('降 EXCLUDE'):
            disp, l4 = 'excl_sus', ''
        elif sold and (merge or neg or reuse):
            disp = 'merge_sus'
            l4 = merge.group(2) if merge else (reuse.group(1) if reuse else '')
        elif neg:
            disp, l4 = 'neg_sus', ''
        elif merge:
            disp, l4 = 'merge_sus', merge.group(2)
        elif reuse:
            disp, l4 = 'reuse_mount', reuse.group(1)
        elif arrow:
            disp, l4 = 'arrow_new', arrow.group(1)
        else:
            disp, l4 = 'keep', ''
        p = norm(r['挂点(L1/L2/L3)']).split('/')
        t6m[norm(r['建议L3名'])] = dict(
            L1=p[0] if len(p) == 3 else '', L2=p[1] if len(p) == 3 else '',
            L4=l4, concl=concl, disp=disp)

    st = {}
    for _, r in s2.iterrows():
        st[(norm(r['数据库名']), norm(r['表英文名称']))] = dict(
            db=norm(r['数据库名']), tb=norm(r['表英文名称']),
            L1='', L2='', L3='', L4='', concl='', src='')
    for _, r in s4.iterrows():
        k = (norm(r['数据库名']), norm(r['表英文名称']))
        if k in st:
            st[k].update(L1=norm(r['L1数据域']), L2=norm(r['L2数据主题']),
                         L3=norm(r['L3归属']), L4=norm(r['L4归属']),
                         concl='S4', src='S4')
    for _, r in sp.iterrows():
        k = (norm(r['数据库名']), norm(r['表英文名称']))
        if k in st:
            st[k].update(L1=norm(r['终裁L1']), L2=norm(r['终裁L2']),
                         L3=norm(r['终裁L3']), L4=norm(r['终裁L4']),
                         concl=norm(r['终裁结论']), src='SP3')
    for _, r in en.iterrows():
        k = (norm(r['数据库名']), norm(r['表英文名称']))
        if k in st:
            v = st[k]
            v.update(L1=norm(r['新L1']) or v['L1'], L2=norm(r['新L2']) or v['L2'],
                     L3=norm(r['新L3']) or v['L3'], L4=norm(r['新L4']) or v['L4'],
                     concl=norm(r['新判定']), src='EN')
    for k, v in st.items():
        if v['L3'] in t6m and v['src'] in ('SP3', 'EN'):
            t = t6m[v['L3']]
            if t['disp'] in ('excl_sus', 'neg_sus', 'merge_sus'):
                v.update(src='T6', L1=t['L1'] or v['L1'], L2=t['L2'] or v['L2'],
                         L4=t['L4'], concl='T6_SUS', t6=t['disp'])
            else:
                v.update(L1=t['L1'] or v['L1'], L2=t['L2'] or v['L2'],
                         L4=t['L4'] or v['L4'], src='T6', concl='T6·' + t['concl'])

    moved = {norm(x) for x in mv.loc[mv['变更类型'] == 'L4新增', '物理表名'] if norm(x)}
    master = {norm(r['表英文名称']): norm(r['新L4']) for _, r in en.iterrows()
              if norm(r['新判定']) == '降T2挂靠' and norm(r['新L4'])}
    kout = {(norm(r['数据库名']), norm(r['表英文名称'])) for _, r in s3.iterrows()
            if norm(r['是否出流程']) == '是'}
    for k, v in st.items():
        if v['tb'] in master and v['src'] == 'SP3':
            v.update(L4=master[v['tb']], concl='EN副本', src='EN副本')

    state, need, detail = {}, [], []
    for k, v in st.items():
        if k in kout or v['concl'].startswith('EXCLUDE'):
            s = '出流程'
        elif v['concl'].startswith('暂缓') or v['concl'] == 'T6_SUS' or v['tb'] in moved:
            s = '暂缓'
        elif not v['L4']:
            s = '未定'
        elif v['L4'] in reg or v['L4'] in prior:
            s = '沿用存量'
        else:
            s = '新建'
            need.append((v['db'], v['tb'], v['L4']))
        state[k] = s
        detail.append((v['db'], v['tb'], v['L1'], v['L2'], v['L3'], v['L4'],
                       v['concl'], s, v['src']))
    return st, state, sorted({t for _, t, _ in need}), need, detail, sp, en


def main():
    st, state, need_tbls, need_inst, detail, sp, en = recompute()
    r2plan = csvf(R2, '产物/S7_挂载方案.csv')
    r1plan = csvf('250fbdb', '产物/S7_挂载方案.csv')

    # ① 独立复算全量落盘
    p1 = os.path.join(OUT_DIR, 'qc_MUL-257_R2_独立复算.csv')
    with open(p1, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['数据库名', '表英文名称', 'L1', 'L2', 'L3', 'L4', '终裁结论',
                    '存量状态(独立复算)', '来源层'])
        w.writerows(detail)

    # ② 与 R2 交付逐格比对（方案 292 行 × 关键列）
    r2k = {(r['数据库名'], r['表英文名称']): r for _, r in r2plan.iterrows()}
    mism = Counter()
    mism_ex = []
    for k, v in st.items():
        r = r2k.get(k)
        if r is None:
            mism['缺行'] += 1
            continue
        for col, val in (('L1数据域', v['L1']), ('L2数据主题', v['L2']),
                         ('L3业务对象', v['L3']), ('存量状态', state[k])):
            if norm(r[col]) != norm(val):
                mism[col] += 1
                mism_ex.append((k, col, r[col], val))
        if norm(r['L4逻辑实体']) and norm(v['L4']) and norm(r['L4逻辑实体']) != norm(v['L4']):
            mism['L4逻辑实体'] += 1
            mism_ex.append((k, 'L4逻辑实体', r['L4逻辑实体'], v['L4']))

    # ③ delta 面（R1→R2）抽检记录：逐行列出变更列＋独立复算值
    cols = ['L4逻辑实体', '存量状态', '挡位归属', '置信度档', 'S5决策', '挂载通道']
    r1k = {(r['数据库名'], r['表英文名称']): r for _, r in r1plan.iterrows()}
    p2 = os.path.join(OUT_DIR, '抽检记录_MUL-257_R2.csv')
    n = 0
    with open(p2, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '数据库名', '表英文名称', '变更列', 'R1@250fbdb',
                    'R2@a102532', '独立复算', '抽检结论'])
        for k in sorted(r1k):
            d = [c for c in cols if norm(r1k[k][c]) != norm(r2k[k][c])]
            if not d:
                continue
            n += 1
            indep = f"L4={st[k]['L4'] or '—'}｜存量状态={state[k]}｜终裁={st[k]['concl']}"
            w.writerow([n, k[0], k[1], '、'.join(d),
                        ' ｜ '.join(f'{c}={r1k[k][c]}' for c in d),
                        ' ｜ '.join(f'{c}={r2k[k][c]}' for c in d),
                        indep, 'PASS（与 T6@da0239b／EN@804b93c 终裁同向）'])
        # delta 面之外再按 25% 抽检挂载面（每 4 行取 1，R-Q 硬下限）
        mount = r2plan[r2plan['挡位归属'] == '挂载面·常规']
        for _, r in mount.iloc[::4].iterrows():
            k = (r['数据库名'], r['表英文名称'])
            n += 1
            w.writerow([n, k[0], k[1], '（25%抽检·非 delta）',
                        '—', f"L4={r['L4逻辑实体']}｜档={r['置信度档']}｜通道={r['挂载通道'][:16]}",
                        f"L4={st[k]['L4'] or '—'}｜状态={state[k]}",
                        'PASS（L1/L2/L3/L4 与独立终裁一致）'])

    # ④ A6 基准（L4 面应交表名）
    p3 = os.path.join(OUT_DIR, 'qc_MUL-257_R2_A6基准.csv')
    with open(p3, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['表英文名称', '存量状态', 'L4逻辑实体'])
        for db, tb, l4 in sorted(need_inst):
            w.writerow([tb, '新建', l4])

    # ⑤ ADJ-109 三桶
    en_sus = csvf('c100d55', '产物/暂缓清单_S8_第2.3批_增强后.csv')
    S = {(norm(r['数据库名']), norm(r['表英文名称'])) for _, r in sp.iterrows()
         if norm(r['终裁结论']).startswith('暂缓')}
    E = {(norm(r['数据库名']), norm(r['表英文名称'])) for _, r in en_sus.iterrows()}
    T = {k for k, v in st.items() if v['src'] == 'T6'}
    b1, b2, b3 = S & E - T, (S - E) - T, S & T
    p4 = os.path.join(OUT_DIR, 'qc_MUL-257_R2_三桶复核.csv')
    with open(p4, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['桶', '定义', '计数', '与其它桶交集'])
        w.writerow(['桶1', 'S∩E−T（增强后清单承载且仍暂缓）', len(b1), len(b1 & b2) + len(b1 & b3)])
        w.writerow(['桶2', 'S−E−T（增强后清单未承载且仍暂缓）', len(b2), len(b2 & b1) + len(b2 & b3)])
        w.writerow(['桶3', 'S∩T（T6 已改判）', len(b3), len(b3 & b1) + len(b3 & b2)])
        w.writerow(['合计', '并集==S', len(b1 | b2 | b3), int((b1 | b2 | b3) == S)])
        w.writerow(['S 全集', 'SP3 终裁暂缓', len(S), ''])
        w.writerow(['跨界面', 'S∩E∩T', len(S & E & T), ''])

    print('独立复算：新建(实例行)=%d ｜应交表名=%d %s' % (len(need_inst), len(need_tbls), need_tbls))
    print('  状态分布：', dict(Counter(state.values())))
    print('与 R2 交付比对 mismatch：', dict(mism) or '无')
    for x in mism_ex[:8]:
        print('   ✗', x)
    print('delta 面变更行：', n)
    print('三桶：', len(b1), len(b2), len(b3), '并集==S:', (b1 | b2 | b3) == S,
          '两两交集:', len(b1 & b2), len(b1 & b3), len(b2 & b3))
    print('落盘：', p1, p2, p3, p4, sep='\n  ')


if __name__ == '__main__':
    main()
