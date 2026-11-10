#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 二次裁定：15 vs 14 差额来源究竟为 R-U24 还是 R-U15（qc-auditor）

catalog-lead 01a1c4dc 推翻其首判，改称差异源为「R-U15 增补变体」。
本脚本以其给定提交 9a1ca30 为准，逐组核算差额来源。

用法：python3 qc_MUL-216_差额来源二次裁定.py
输出：03_审计/qc_MUL-216_差额来源二次裁定.csv
"""
import collections
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_差额来源二次裁定.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


doc = subprocess.run(['git', '-C', ROOT, 'show', f'9a1ca30:{DOC}'],
                     capture_output=True, text=True).stdout
c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

A = [m.group(0) for m in re.finditer(r'【R-[A-Z]+\d+[^】]*】', doc)]
Ah = [t for t in A if t in c]
allids = [re.match(r'【(R-[A-Z]+\d+)', t).group(1) for t in A]
hitids = [re.match(r'【(R-[A-Z]+\d+)', t).group(1) for t in Ah]

rec('全量', 38, len(A))
rec('全串命中', 15, len(Ah))
rec('编号去重命中', 14, len(set(hitids)))
rec('差额', 1, len(Ah) - len(set(hitids)))

# 双变体组逐组核算
dup = {k: v for k, v in collections.Counter(allids).items() if v > 1}
rec('双变体组（5 组）', {'R-U6': 2, 'R-U7': 2, 'R-U9': 2, 'R-U15': 2, 'R-U24': 2}, dup)

per = {}
for g in dup:
    per[g] = len([t for t in Ah
                  if re.match(r'【(R-[A-Z]+\d+)', t).group(1) == g])
rec('R-U15 云端命中条数', 1, per['R-U15'],
    '仅主条目在云端；增补变体不在 → 全串1／编号1，不产生差额')
rec('R-U24 云端命中条数', 2, per['R-U24'],
    '两条变体均在云端 → 全串2／编号1，产生差额 1')
rec('R-U6/R-U7/R-U9 云端命中条数', (0, 0, 0),
    (per['R-U6'], per['R-U7'], per['R-U9']),
    '三条均未同步，全串0／编号0，不产生差额')

contrib = {k: v for k, v in per.items() if v > 1}
rec('唯一产生差额的组', {'R-U24': 2}, contrib,
    '数学上：仅「全串命中>1」的组才使全串数与编号数不等')
rec('结论：差额来源', 'R-U24', 'R-U24' if list(contrib) == ['R-U24'] else str(contrib),
    '其二次结论「为 R-U15 增补变体」不成立')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']} 实测={r['实测']}")
