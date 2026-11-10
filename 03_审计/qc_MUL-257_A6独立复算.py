#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-257 QC 独立复算：A6 L4 面基准 + 交付 commit 模板实跑

不引用交付脚本 S7_执行脚本.py（独立实现，防止同源同错）。
输入按 commit blob 读（git show <commit>:<path>），不读工作树。

结论（2026-11-10）：
  1) 按派发单 §③ 钉的 8e37ae7 链，独立复算出应交 L4新增表集合＝8 个表名，
     与交付基准件一致 → 「基准可独立复算」成立；
  2) 但交付 commit 250fbdb 在盘的 卷1=da0239b（76 行/2 个 L4新增）、卷2=c100d55（129 行），
     与 A6 证据引用的 554dc6b(167)/2b7bd5e(132) 不同版；对在盘模板实跑 A6 = FAIL 缺行 6。
"""
import csv
import io
import os
import re
import subprocess

import openpyxl
import pandas as pd

ROOT = '/home/knodo/catalog-workspace'
B = '20261109_第2.3批_跨域挂载'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-257_A6独立复算_结果.csv')


def norm(x):
    return ' '.join(str(x).split()).strip() if x is not None else ''


def blob(commit, rel):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{B}/{rel}'],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f'{commit}:{rel} 读取失败 {r.stderr[:200]}')
    return io.BytesIO(r.stdout)


def csv_at(commit, rel):
    return pd.read_csv(blob(commit, rel), dtype=str, encoding='utf-8-sig').fillna('')


def xlsx_rows(commit, rel):
    wb = openpyxl.load_workbook(blob(commit, rel), data_only=True)
    ws = wb.active
    return [[('' if c.value is None else str(c.value).strip()) for c in row]
            for row in ws.iter_rows()]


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


def load_prior_l4():
    import glob
    got = set()
    for d in ('20261109_第2.1批_零售ISP挂载', '20261109_第2.2批_跨域挂载'):
        for f in glob.glob(f'{ROOT}/{d}/产物/L4L5变更申请*.xlsx'):
            df = pd.read_excel(f, dtype=str).fillna('')
            if '*变更类型' in df.columns:
                got |= {norm(x) for x in df.loc[df['*变更类型'] == 'L4新增',
                                               'L4逻辑实体名称'] if norm(x)}
    return got


def recompute(en_commit, t6_commit, mv_commit):
    s2 = csv_at('a444c6c', '产物/S2_表画像_全量292.csv')
    s3 = csv_at('5b5818d', '产物/S3_L4归属候选.csv')
    s4 = csv_at('311777b', '产物/S4_L3判定_第2.3批.csv')
    sp = csv_at('7d5650d', '产物/S5_SP3终裁结果_第2.3批.csv')
    en = csv_at(en_commit, '产物/S5_增强轮判定_第2.3批.csv')
    t6 = csv_at(t6_commit, '产物/S5_T6回炉判定_第2.3批.csv')
    mv = csv_at(mv_commit, '产物/S5_T6回炉_移出暂缓_第2.3批.csv')
    reg, prior = load_register(), load_prior_l4()

    st = {}
    for _, r in s2.iterrows():
        st[(norm(r['数据库名']), norm(r['表英文名称']))] = dict(
            db=norm(r['数据库名']), tb=norm(r['表英文名称']), L1='', L2='',
            L3='', L4='', concl='', src='')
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
    t6m = {}
    for _, r in t6.iterrows():
        d = norm(r['行处置'])
        m = (re.search(r'L4\s*[→\-]?\s*复用在册\s*[「“]([^」”]+)[」”]', d)
             or re.search(r'L4→([^\s；;，,]+)', d))
        p = norm(r['挂点(L1/L2/L3)']).split('/')
        t6m[norm(r['建议L3名'])] = dict(
            L1=p[0] if len(p) == 3 else '', L2=p[1] if len(p) == 3 else '',
            L4=norm(m.group(1)) if m else '', concl=norm(r['新结论']))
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
            if t['concl'] == '降 EXCLUDE':
                v.update(L4='', concl='EXCLUDE', src='T6')
            else:
                v.update(L1=t['L1'] or v['L1'], L2=t['L2'] or v['L2'],
                         L4=t['L4'] or v['L4'], concl='T6·' + t['concl'], src='T6')
    moved = {norm(x) for x in mv.loc[mv['变更类型'] == 'L4新增', '物理表名']
             if norm(x)}
    master = {norm(r['表英文名称']): norm(r['新L4'])
              for _, r in en.iterrows()
              if norm(r['新判定']) == '降T2挂靠' and norm(r['新L4'])}
    kout = {(norm(r['数据库名']), norm(r['表英文名称']))
            for _, r in s3.iterrows() if norm(r['是否出流程']) == '是'}
    for k, v in st.items():
        if v['tb'] in master and v['src'] == 'SP3':
            v.update(L4=master[v['tb']], concl='EN副本', src='EN副本')

    cases, need = {}, []
    for k, v in st.items():
        if k in kout or v['concl'].startswith('EXCLUDE'):
            cases['出流程'] = cases.get('出流程', 0) + 1
        elif v['concl'].startswith('暂缓') or v['tb'] in moved:
            cases['暂缓'] = cases.get('暂缓', 0) + 1
        elif not v['L4']:
            cases['未定'] = cases.get('未定', 0) + 1
        elif v['L4'] not in reg and v['L4'] not in prior:
            cases['新建'] = cases.get('新建', 0) + 1
            need.append((v['db'], v['tb'], v['L4']))
        else:
            cases['沿用'] = cases.get('沿用', 0) + 1
    return cases, sorted({tb for _, tb, _ in need}), need


def main():
    rows = []
    # ① 派发单 §③ 钉的链（S7 交付所用）
    c1, t1, _ = recompute('060608d', '8e37ae7', '8e37ae7')
    rows.append(['基准复算·8e37ae7链', str(c1), str(len(t1)), '、'.join(t1)])
    # ② 当前链（da0239b T6 B1 四 L4 重判后的机械口径）
    c2, t2, _ = recompute('060608d', 'da0239b', 'da0239b')
    rows.append(['基准复算·da0239b链(机械)', str(c2), str(len(t2)), '、'.join(t2)])
    # ③ 交付 commit 在盘模板的 L4 新增行
    for tag, v1, v2 in (
            ('卷1/卷2@250fbdb(在盘)', '产物/L4L5变更申请_第2.3批_卷1.xlsx',
             '产物/L4L5变更申请_第2.3批_卷2.xlsx'),
            ('卷1@554dc6b/卷2@2b7bd5e(S7所用)',
             '产物/L4L5变更申请_第2.3批_卷1.xlsx',
             '产物/L4L5变更申请_第2.3批_卷2.xlsx')):
        rows.append([f'模板L4新增行·{tag}', '', '', '见下'])
    # 交付 commit 实盘
    b1 = xlsx_rows('250fbdb', '产物/L4L5变更申请_第2.3批_卷1.xlsx')
    b2 = xlsx_rows('250fbdb', '产物/L4L5变更申请_第2.3批_卷2.xlsx')
    l4a = [r[7] for r in b1[1:] if r[1] == 'L4新增']
    rows[-2] = ['模板实盘·250fbdb 卷1', f'数据行 {len(b1)-1}', f'L4新增 {len(l4a)}',
                '、'.join(l4a) + f'｜卷2 数据行 {len(b2)-1}']
    # S7 所用版本
    s1 = xlsx_rows('554dc6b', '产物/L4L5变更申请_第2.3批_卷1.xlsx')
    s2 = xlsx_rows('2b7bd5e', '产物/L4L5变更申请_第2.3批_卷2.xlsx')
    l4s = [r[7] for r in s1[1:] if r[1] == 'L4新增']
    rows[-1] = ['模板实盘·S7所用 卷1@554dc6b/卷2@2b7bd5e',
                f'卷1 数据行 {len(s1)-1}', f'卷2 数据行 {len(s2)-1}',
                f'L4新增 {len(l4s)}：' + '、'.join(l4s)]
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['检查项', '证据1', '证据2', '明细'])
        w.writerows(rows)
    for r in rows:
        print(' | '.join(str(x) for x in r))
    print('\n落盘：', OUT)


if __name__ == '__main__':
    main()
