#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 规则全集/云端命中/未同步 三数复算（qc-auditor）

catalog-lead 01a1c465 报「全集 30 / 云端命中 9 / 未同步 21」。
本席按其自立的 R-U22 补4（锚点全量提取）复算三数，并核 30 这个数的来源。

用法：python3 qc_MUL-216_全集三数复算.py
输出：03_审计/qc_MUL-216_全集三数复算.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_全集三数复算.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
REGEX = r'【(R-[A-Z]+\d+[^】]*?)】'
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

doc = doc_at('HEAD')
tags = re.findall(REGEX, doc)
present = [t for t in tags if '【' + t + '】' in c]

rec('仓库全集（其正则 【(R-[A-Z]+\\d+[^】]*?)】）', 32, len(tags))
rec('云端命中', 9, len(present))
rec('未同步', 23, len(tags) - len(present))
rec('去重后条数（确认无重复标题）', len(tags), len(set(tags)))

# 其报 30：核是否各历史提交均为 32，以排除「时点差」解释
counts = {}
for rev in ['a5d1fe4', 'e61f928', 'HEAD']:
    counts[rev] = len(re.findall(REGEX, doc_at(rev)))
rec('近三个提交的全集条数均相同（排除时点差）', 1, len(set(counts.values())),
    f'{counts}')

# 前缀分布（解释为何不同口径会得 27/28/32 等不同值）
import collections
pref = collections.Counter(re.match(r'(R-[A-Z]+)', t).group(1) for t in tags)
rec('前缀分布（R-U/R-O/R-D）', {'R-U': 27, 'R-O': 4, 'R-D': 1}, dict(pref))

# 结论：三数应为 32/9/23
rec('结论：三数复算值', '32/9/23',
    f'{len(tags)}/{len(present)}/{len(tags)-len(present)}',
    '其报 30/9/21 与实测差 2；经查近三提交全为 32，非时点差')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
