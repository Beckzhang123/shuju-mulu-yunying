#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-167 A14 两项专项探针（qc-auditor 独立出，只读，零改写产物）
钉 commit: 083089f

P1  R-U4 注入是否承重：inj_key14 = sorted(cat_keys3)[0] 与被测键面同源 → inj_red14 恒 True。
    反证法：把 cat_keys3 的构造列换成「数据属性中文名称」（通道彻底失效：英文键永不可能命中），
    A14 仍报 键命中=0/注入返红=True/PASS → 注入不能发现通道断裂。
    对照：A10/A15 的注入为「破坏事实后须检出」，形如 not 注入ok，承重成立。

P2  三档「可评测」口径粒度：脚本按「库名 ∈ 目录库集」判可评测（70 行）；
    但通道键为 (库|表|字段)，真实可评测前提是 (库,表) 在目录内。
    本批 292 表对目录 (库,表) 命中 = 0 → 107 空白行全部为「无法实测」，
    「可评测未命中 70 行」属结构性 0 记为实测 0（E11-E2E 原则② 未贯彻到表级）。

用法: python3 审计/qcA14注入承重_MUL-167_083089f.py
"""
import csv
import os
import re
import subprocess
import sys
import tempfile

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(BASE)
BATCH = '20261109_第2.3批_跨域挂载'
COMMIT = '083089f'
SPLIT = r'[,，;；]'
CAT = os.path.join(REPO, '04_知识/业务数据目录_混合20261103.xlsx')


def git_show(rel):
    return subprocess.run(['git', '-C', REPO, 'show', f'{COMMIT}:{BATCH}/{rel}'],
                          capture_output=True, check=True).stdout


def hr(t):
    print('\n' + '=' * 78)
    print(t)


hr('P1  A14 R-U4 注入承重性：自指构造 → 恒真')
cat = pd.read_excel(CAT, dtype=str)
src = cat[['数据库', '关联数据表', '数据属性英文名称']].fillna('')
face = set()
for _, r in src.iterrows():
    if not r['数据属性英文名称'].strip():
        continue
    for t in (p.strip() for p in re.split(SPLIT, r['关联数据表']) if p.strip()):
        face.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())
inj = sorted(face)[0]
print(f'  执行脚本: inj_key14 = sorted(cat_keys3)[0] = {inj!r}')
print(f'  inj_key14 ∈ cat_keys3 = {inj.lower() in face}  ← 按定义必真（同源取值）')
print(f'  inj_red14 = (len({{k ∈ k_blank ∪ {{inj_key14}}}} ∩ cat_keys3) > 0) = True，与 k_blank 及通道能力无关')
print('  → ok 表达式末项是「注入ok」本身，缺 R-U4 要求的 (not 注入ok)')

# 反证：通道断裂后 A14 是否仍 PASS
hr('P1 反证：通道断裂（键面改由「数据属性中文名称」构造）后 A14 结论')
tmp = tempfile.mkdtemp(prefix='qc167a14_')
d = os.path.join(tmp, BATCH)
for s in ('输入', '产物', '审计'):
    os.makedirs(os.path.join(d, s), exist_ok=True)
os.makedirs(os.path.join(tmp, '04_知识'), exist_ok=True)
for rel in ('输入/需要挂载的表20261109_第2.3批.xlsx', '输入/参考_第二批切片_S1存档.csv',
            '输入/参考_第二批切片_S0表级.csv', '审计/S1_执行脚本.py'):
    open(os.path.join(d, rel), 'wb').write(git_show(rel))
import shutil
shutil.copy(CAT, os.path.join(tmp, '04_知识/业务数据目录_混合20261103.xlsx'))
shutil.copytree(os.path.join(REPO, '04_知识/词根词典'), os.path.join(tmp, '04_知识/词根词典'))

p = os.path.join(d, '审计/S1_执行脚本.py')
code = open(p, encoding='utf-8').read()
OLD = """cat_src = cat[['数据库', '关联数据表', '数据属性英文名称']].fillna('')
for _, r in cat_src.iterrows():
    if not r['数据属性英文名称'].strip(): continue
    for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
        cat_keys3.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())"""
NEW = """cat_src = cat[['数据库', '关联数据表', '数据属性中文名称']].fillna('')
for _, r in cat_src.iterrows():
    if not r['数据属性中文名称'].strip(): continue
    for t in (p.strip() for p in re.split(r'[,，;；]', r['关联数据表']) if p.strip()):
        cat_keys3.add(f'{r["数据库"]}|{t}|{r["数据属性中文名称"]}'.lower())"""
assert OLD in code, 'A14 键面构造段未匹配（脚本已变，探针需同步）'
open(p, 'w', encoding='utf-8').write(code.replace(OLD, NEW, 1))
subprocess.run([sys.executable, p], capture_output=True)
aud = os.path.join(d, '审计/S1_自证件_快速版.csv')
row = next(r for r in csv.DictReader(open(aud, encoding='utf-8-sig')) if r['断言ID'] == 'A14')
print(f'  通道已断（中文名列构造三段键，英文键命中结构性不可能）')
print(f'  A14 结论 = {row["结论"]}   ← 应为 FAIL 才说明注入承重')
print(f'  A14 实测 = {row["实测"][:120]}...')
shutil.rmtree(tmp)

hr('P2  三档「可评测」口径粒度：库级 vs 表级')
df = pd.read_excel(os.path.join(BASE, '输入/需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
blank = ~df['字段中名'].fillna('').str.strip().ne('').values
b = df.loc[blank]
cf = cat[['数据库', '关联数据表']].ffill().fillna('')
pairs = set()
for _, r in cf.iterrows():
    db = r['数据库'].strip().lower()
    for t in (p.strip() for p in re.split(SPLIT, r['关联数据表']) if p.strip()):
        pairs.add((db, t.lower()))
db_set = {d for d, _ in pairs}
bp = {(r['数据库名'].lower(), r['表名'].lower()) for _, r in b.iterrows()}
allp = {(r['数据库名'].lower(), r['表名'].lower()) for _, r in df.iterrows()}
print(f'  目录 (库,表) 对 = {len(pairs):,}；目录库集 = {len(db_set)} 库')
print(f'  本批 292 表中 (库,表) 命中目录 = {len(allp & pairs)} 张')
print(f'  107 空白行涉 (库,表) 对 = {len(bp)} 个，命中目录 = {len(bp & pairs)} 个')
print(f'  执行脚本口径（库名在目录）  : 可评测={int(b["数据库名"].isin(db_set).sum())}  '
      f'无法实测={int((~b["数据库名"].isin(db_set)).sum())}')
print(f'  表级真实口径（(库,表)在目录）: 可评测={len(bp & pairs)}  无法实测={len(bp) - len(bp & pairs)}')
print('  → 通道键需 (库,表,字段) 三级齐备；表级零覆盖时命中结构性不可能，')
print('    故「可评测未命中 70 行」把结构性 0 记为实测 0（E11-E2E 原则② 未贯彻到表级）。')

hr('P3  A14 键面是否缺 ffill（字段归属丢失）')
nof = set()
for _, r in cat[['数据库', '关联数据表', '数据属性英文名称']].fillna('').iterrows():
    if not r['数据属性英文名称'].strip():
        continue
    for t in (p.strip() for p in re.split(SPLIT, r['关联数据表']) if p.strip()):
        nof.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())
ffsrc = cat[['数据库', '关联数据表', '数据属性英文名称']].copy()
ffsrc[['数据库', '关联数据表']] = ffsrc[['数据库', '关联数据表']].ffill()
ffsrc = ffsrc.fillna('')
ff = set()
for _, r in ffsrc.iterrows():
    if not r['数据属性英文名称'].strip():
        continue
    for t in (p.strip() for p in re.split(SPLIT, r['关联数据表']) if p.strip()):
        ff.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())
en = int(cat['数据属性英文名称'].fillna('').str.strip().ne('').sum())
print(f'  有英文名字段行 = {en:,}')
print(f'  键面(不 ffill，执行脚本) = {len(nof):,}')
print(f'  键面(ffill，字段可归属) = {len(ff):,}   → 少覆盖 {len(ff) - len(nof):,} 个键')
print('  （结论 0 命中在两面均成立；但「面=28,107」未覆盖目录全部可归属键）')

sys.exit(0)
