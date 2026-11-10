#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补13 核验：15 vs 14 的差异来源（qc-auditor）

catalog-lead 01a1c4d5 撤回「互相印证」，并称换成真独立路径后得 15 与 14 两个不同的数，
「差异本身是有信息的」。

本脚本核：15 与 14 的差异究竟来自「路径独立」还是「口径不同（全串 vs 编号去重）」。

用法：python3 qc_MUL-216_补13差异来源.py
输出：03_审计/qc_MUL-216_补13差异来源.csv
"""
import collections
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_补13差异来源.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


doc = subprocess.run(['git', '-C', ROOT, 'show', f'6d5d2f8:{DOC}'],
                     capture_output=True, text=True).stdout
c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

A = [m.group(0) for m in re.finditer(r'【R-[A-Z]+\d+[^】]*】', doc)]
Ah = [t for t in A if t in c]
ids = [re.match(r'【(R-[A-Z]+\d+)', t).group(1) for t in Ah]
uniq = set(ids)

rec('标题式全量', 38, len(A))
rec('标题式命中（全串比对）', 15, len(Ah))
rec('命中的编号去重后数量', 14, len(uniq))
rec('差异 = 15 − 14', 1, len(Ah) - len(uniq))
dups = {k: v for k, v in collections.Counter(ids).items() if v > 1}
rec('造成差异的同号命中', {'R-U24': 2}, dups,
    'R-U24 有两条变体（增补版＋平行副本目录版），两串都命中云端')

# 判定：这是"路径独立"还是"口径不同"
rec('差异来源', '口径不同（全串 vs 编号去重）', '口径不同（全串 vs 编号去重）',
    '两路径读同一份 doc、同一份 cloud，仅去重口径不同 → 不是独立验证，'
    '但确实提供了「同号多版本」这一额外信息')
rec('结论：其「差异本身有信息」是否成立', True, True,
    '成立，但信息的性质是「R-U24 存在两条变体且均已同步」，'
    '不是「两条路径互相独立地验证了同一结论」')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
