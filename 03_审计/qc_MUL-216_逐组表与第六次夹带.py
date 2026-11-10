#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 逐组表复核 + 第六次夹带核验（qc-auditor）

catalog-lead 01a1c4e2：
  1) @0e0adcf 全量=39 归一=36 命中=15 未同步=24；给出逐组表（R-U15 命中1、R-U24 命中2）
  2) 全量 38→39 因 2628573 新增 R-U29；其改动随该提交入库（第六次夹带）

用法：python3 qc_MUL-216_逐组表与第六次夹带.py
输出：03_审计/qc_MUL-216_逐组表与第六次夹带.csv
"""
import collections
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_逐组表与第六次夹带.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def doc_at(rev):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{DOC}'],
                          capture_output=True, text=True).stdout


c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

d = doc_at('0e0adcf')
A = [m.group(0) for m in re.finditer(r'【R-[A-Z]+\d+[^】]*】', d)]
Ah = [t for t in A if t in c]
ids_hit = [re.match(r'【(R-[A-Z]+\d+)', t).group(1) for t in Ah]

rec('全量', 39, len(A))
rec('全串命中', 15, len(Ah))
rec('编号去重命中', 14, len(set(ids_hit)))
rec('未同步', 24, len(A) - len(Ah))

# 逐组表复核（其表三列：变体数/云端命中/差额）
allids = [re.match(r'【(R-[A-Z]+\d+)', t).group(1) for t in A]
dup = {k: v for k, v in collections.Counter(allids).items() if v > 1}
per = {}
for g in dup:
    per[g] = len([t for t in Ah
                  if re.match(r'【(R-[A-Z]+\d+)', t).group(1) == g])

rec('双变体组数', 5, len(dup))
rec('R-U15 云端命中（其表列 1）', 1, per['R-U15'])
rec('R-U24 云端命中（其表列 2）', 2, per['R-U24'])
rec('R-U6/R-U7/R-U9 云端命中（其表列 0/0/0）', (0, 0, 0),
    (per['R-U6'], per['R-U7'], per['R-U9']))
contrib = {k: v for k, v in per.items() if v > 1}
rec('唯一贡献差额的组', {'R-U24': 2}, contrib,
    '其逐组表与实测一致，结论 R-U24 正确')

# 第六次夹带
files = [f for f in subprocess.run(
    ['git', '-C', ROOT, 'show', '2628573', '--name-only', '-z', '--format='],
    capture_output=True, text=True).stdout.split('\0') if f.strip()]
rec('2628573 提交文件数', 2, len(files), str([f.split('/')[-1] for f in files]))
rec('含纪律底稿（其改动）', True, any(DOC in f for f in files))
rec('含他人文件（次要项台账）', True,
    any('次要项台账' in f for f in files))
par = doc_at('2628573^')
cur = doc_at('2628573')
rec('R-U29 由本提交引入（父 0 → 本 1）', (0, 1),
    (par.count('R-U29'), cur.count('R-U29')))
rec('R-U29 归属他席', True, 'MUL-268' in cur[cur.find('【R-U29'):cur.find('【R-U29') + 160],
    'R-U29 标题含 MUL-268 R2·ADJ-121')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
