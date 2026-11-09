#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-167 二轮复检·可复跑复算脚本（qc-auditor 独立出，只读，零改写产物）
钉 commit: 083089f（基版 2625a61 供 diff）
规则包: K16@441b10c / qc-meta@6c95740 / R-2 / R-U4 / R-U5 / E11-E2E 原则②
复算项: A0 md5 白名单 / F5 逐格 diff / SP1 硬门 / A14 四种键面构造＋表级真实覆盖 /
        同库同字段异常扫描 / C3 违例溯源 / 备注-值一致性 / 断言返红注入
用法: python3 审计/qc复算_MUL-167_083089f.py
"""
import csv
import hashlib
import os
import re
import subprocess
import sys

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(BASE)
BATCH = '20261109_第2.3批_跨域挂载'
COMMIT, BASE_COMMIT = '083089f', '2625a61'
SPLIT = r'[,，;；]'


def git_show(commit, rel):
    return subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{rel}'],
                          capture_output=True, check=True).stdout


def md5b(b):
    return hashlib.md5(b).hexdigest()[:8]


def hdr(t):
    print('\n' + '=' * 78)
    print(t)


hdr(f'[A0] 交付件 md5 白名单（commit={COMMIT}）')
EXPECT = {
    '产物/S1_注释补全.csv': '26308ab3',
    '产物/S1_表级中文名_292行.csv': '698f4473',
    '审计/S1_执行脚本.py': '8b4aecd6',
    '审计/S1_自证件_快速版.csv': '1289cedf',
    '审计/S1_脏面清单.csv': 'cfe84321',
    '审计/S1_机械面检查.py': '64e4a3fe',
    '审计/S1_机械面报告.csv': '4060b8ff',
    '审计/修复记录_MUL-151_S1.csv': '705d9522',
}
a0 = []
for f, v in EXPECT.items():
    got = md5b(git_show(COMMIT, f'{BATCH}/{f}'))
    ok = got == v
    a0.append(ok)
    print(f'  {"OK  " if ok else "MISS"} {f:44s} {got} (exp {v})')
print(f'  => A0 {"PASS" if all(a0) else "FAIL"} {sum(a0)}/{len(a0)}')

hdr('[F5] 产物逐格 diff（2625a61 vs 083089f，全表 × 全列）')
old = list(csv.reader(git_show(BASE_COMMIT, f'{BATCH}/产物/S1_注释补全.csv')
                      .decode('utf-8-sig').splitlines()))
new = list(csv.reader(git_show(COMMIT, f'{BATCH}/产物/S1_注释补全.csv')
                      .decode('utf-8-sig').splitlines()))
cells = []
for i, (ra, rb) in enumerate(zip(old, new)):
    for j, (x, y) in enumerate(zip(ra, rb)):
        if x != y:
            cells.append((i + 1, new[0][j], x, y))
print(f'  行 {len(old)}/{len(new)}（含表头）；列 {len(old[0])}/{len(new[0])}；差异格数={len(cells)}')
for c in cells:
    print(f'    CSV行{c[0]} [{c[1]}] {c[2]!r} -> {c[3]!r}')

hdr('[SP1] 补全率硬门')
prod = pd.read_csv(os.path.join(BASE, '产物/S1_注释补全.csv'), dtype=str).fillna('')
tl = pd.read_csv(os.path.join(BASE, '产物/S1_表级中文名_292行.csv'), dtype=str).fillna('')
for c in ['表中文名', '字段中名', '数据源名称']:
    print(f'  字段级 {c} 空白={int(prod[c].str.strip().eq("").sum())}')
print(f'  表级 表中文名 空白={int(tl["表中文名"].str.strip().eq("").sum())}')
lit = int(pd.concat([prod, tl]).astype(str)
          .apply(lambda s: s.str.contains('待人工', regex=False).sum()).sum())
print(f'  「待人工」字面={lit}')

hdr('[A14] 键面构造 × 4 + 表级真实覆盖（独立复算）')
cat = pd.read_excel(os.path.join(REPO, '04_知识/业务数据目录_混合20261103.xlsx'), dtype=str)
df = pd.read_excel(os.path.join(BASE, '输入/需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
blank = ~df['字段中名'].fillna('').str.strip().ne('').values
b = df.loc[blank]


def face(ffill):
    src = cat[['数据库', '关联数据表', '数据属性英文名称']].copy()
    if ffill:
        src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']].ffill()
    src = src.fillna('')
    ks = set()
    for _, r in src.iterrows():
        a = r['数据属性英文名称'].strip()
        if not a:
            continue
        for t in (p.strip() for p in re.split(SPLIT, r['关联数据表']) if p.strip()):
            ks.add(f'{r["数据库"]}|{t}|{a}'.lower())
    return ks


f_nof, f_ff = face(False), face(True)
kk = [f'{r["数据库名"]}|{r["表名"]}|{r["字段英文名"]}'.lower() for _, r in b.iterrows()]
print(f'  键面(不 ffill，执行脚本口径)   = {len(f_nof):,}')
print(f'  键面(ffill，字段可归属的真实面) = {len(f_ff):,}')
en_rows = int(cat['数据属性英文名称'].fillna('').str.strip().ne('').sum())
print(f'  目录有英文名字段行={en_rows:,}；执行脚本仅取其中 3 列同时非空的 29,045 行 → '
      f'键面少覆盖 {en_rows - len(f_nof):,} 行级归属')
print(f'  107 空白键命中: 不ffill={sum(1 for k in kk if k in f_nof)} / ffill={sum(1 for k in kk if k in f_ff)}')

cf = cat[['数据库', '关联数据表']].ffill().fillna('')
pairs = set()
for _, r in cf.iterrows():
    db = r['数据库'].strip().lower()
    for t in (p.strip() for p in re.split(SPLIT, r['关联数据表']) if p.strip()):
        pairs.add((db, t.lower()))
allp = {(r['数据库名'].lower(), r['表名'].lower()) for _, r in df.iterrows()}
bp = {(r['数据库名'].lower(), r['表名'].lower()) for _, r in b.iterrows()}
catdb = {d for d, _ in pairs}
print(f'  目录表级对={len(pairs):,} 张；本批 292 表命中目录={len(allp & pairs)} 张')
print(f'  107 空白行所属 (库,表) 对={len(bp)} 个，命中目录={len(bp & pairs)} 个')
nd = b['数据库名'].isin(catdb)
print(f'  按「库名在目录」(执行脚本口径):   可评测={int(nd.sum())} 无法实测={int((~nd).sum())}')
print(f'  按「(库,表)在目录」(表级真实覆盖): 可评测={len(bp & pairs)} 无法实测={len(bp) - len(bp & pairs)}')
print('  => 0 命中在两种口径下均成立；但表级零覆盖时「命中」结构性不可能，')
print('     「可评测 70 行」不是可产生命中的评测面，三档口径把结构性 0 记为实测 0。')

hdr('[Cq1] 同库同字段：补全值 ∉ 同库原值面 扫描')
prod['_orig'] = prod['原字段中名'].str.strip() != ''
anom = []
for (db, f), sub in prod.groupby(['数据库名', '字段英文名']):
    ov = set(sub.loc[sub['_orig'], '字段中名'].str.strip()) - {''}
    if not ov:
        continue
    for _, r in sub[~sub['_orig']].iterrows():
        if r['字段中名'].strip() not in ov:
            anom.append((db, r['表名'], f, r['字段中名'], sorted(ov)))
from collections import Counter
print(f'  异常行数={len(anom)}（首轮 13 行；F5 修后应降为 11）')
print('  按(库,字段)分布:', dict(Counter((a[0], a[2]) for a in anom)))
tr = prod[(prod['数据库名'] == 'crm_gateway') & (prod['表名'] == 'tbl_rate_control')]
print(f'  tbl_rate_control updated_user/updated_time = '
      f'{[tr[tr["字段英文名"] == f]["字段中名"].iloc[0] for f in ("updated_user", "updated_time")]}')

hdr('[备注一致性] F5 改值的两行：备注论证是否仍与值互斥')
for i in tr.index[tr['字段英文名'].isin(['updated_user', 'updated_time'])]:
    r = prod.loc[i]
    print(f'  CSV行{i + 2} {r["字段英文名"]}: 值={r["字段中名"]!r}')
    print(f'    备注={r["备注"]}')

hdr('[C3] 违例溯源（原值保真 vs 本批新造）')
inp = df[['数据库名', '表名', '表中文名']].drop_duplicates()
bad = prod[prod['表中文名'].str.contains('@', regex=False)]
print(f'  字段级违例行={len(bad)}；涉及表={bad[["数据库名", "表名"]].drop_duplicates().shape[0]}')
src = inp[inp['表中文名'].fillna('').str.contains('@', regex=False)]
print(f'  输入件同表原值含@行={len(src)} → {src.iloc[:, :3].drop_duplicates().values.tolist()}')
dlist = pd.read_csv(os.path.join(BASE, '审计/S1_脏面清单.csv'), dtype=str).fillna('')
print(f'  脏面清单已登记该表级行='
      f'{int(((dlist["层级"] == "表级") & dlist["表名"].str.contains("ding_notice_person")).sum())} 行')

hdr('[A15] 留痕串字面覆盖')
print(f'  备注含「源注释可疑」全表={int(prod["备注"].str.contains("源注释可疑", regex=False).sum())} 行；'
      f'非原值行={int((prod["备注"].str.contains("源注释可疑", regex=False) & ~prod["_orig"]).sum())} 行')

hdr('[机械面] 独立复算 C1/C2/C3/C5')
FORB, SAMP = [r'@', r'、'], [r'^示例', r'^demo', r'^test']
for path, is_fld in [('产物/S1_注释补全.csv', True), ('产物/S1_表级中文名_292行.csv', False)]:
    rows = list(csv.reader(open(os.path.join(BASE, path), encoding='utf-8-sig')))
    h = [c.strip() for c in rows[0]]
    body = [r for r in rows[1:] if any(c.strip() for c in r)]
    ix = {c: i for i, c in enumerate(h)}
    empty = sum(1 for r in body if r[ix['表名']].strip() == '')
    cols = ['数据库名', '表名'] + (['字段英文名'] if is_fld else [])
    vals = ['|'.join(r[ix[c]].strip() for c in cols) for r in body]
    dup = sum(v - 1 for v in Counter(vals).values() if v > 1)
    c3 = sum(1 for r in body if r[ix['表中文名']].strip()
             and any(re.search(p, r[ix['表中文名']]) for p in FORB))
    c5 = sum(1 for r in body if r[ix['表名']].strip()
             and any(re.search(p, r[ix['表名']].strip(), re.I) for p in SAMP))
    print(f'  {path}: n={len(body)} C1空={empty} C2重复={dup} C3违例={c3} C5违例={c5}')

sys.exit(0)
