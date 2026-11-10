#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 R-U20 缺口定位：仓库完整 vs 云端缺失（qc-auditor）

catalog-lead 称 R-U19/R-U20 在源头被截断、R-U20 完全不在云端。
本席已证截断不成立（bc2075c）；本脚本进一步定位真实缺口形态。

用法：python3 qc_MUL-216_RU20缺口定位.py
输出：03_审计/qc_MUL-216_RU20缺口定位.csv
"""
import csv
import json
import os
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_RU20缺口定位.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def doc_at(rev):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{DOC}'],
                          capture_output=True, text=True).stdout


doc = doc_at('HEAD')
i20 = doc.find('【R-U20')
seg20 = doc[i20:doc.find('【R-U18', i20)] if i20 >= 0 else ''
rec('仓库 HEAD 含 R-U20', True, i20 >= 0)
rec('仓库 R-U20 含判据代码块（完整）', True, '```' in seg20, f'len={len(seg20)}')
rec('仓库 R-U20 段长', 503, len(seg20))

d = json.loads(subprocess.run(['multica', 'agent', 'get', CL, '--output', 'json'],
                              capture_output=True, text=True).stdout)
s = str(d.get('instructions') or '')
rec('云端含 R-U20', False, '【R-U20' in s, '实测缺失，与仓库侧完整形成对照')

# 其余锚点全在（证明不是整体未推，而是单条遗漏）
ANCH = {'R-U15': '【R-U15', 'R-U16': '【R-U16 双层同步', '禁写死md5': '禁写死本对象 md5',
        'R-U17': '【R-U17', 'R-U18': '【R-U18', 'R-U19': '【R-U19',
        'R-U21': '【R-U21', 'R-U22': '【R-U22', 'R-N26': '【R-N26',
        '队列疏导': '队列疏导', 'SP7': 'SP7', '职责边界': '职责边界'}
hit = sum(1 for v in ANCH.values() if v in s)
rec('云端其余锚点命中数', len(ANCH), hit, f'应为 {len(ANCH)}，R-U20 单列在外')

rec('结论：R-U20 缺口形态', '云端单条遗漏（源完整）',
    '云端单条遗漏（源完整）' if i20 >= 0 and '【R-U20' not in s
    else '源头截断', '仓库侧完整、云端缺 → 补推即可，无需重写判据')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']} 实测={r['实测']}")
