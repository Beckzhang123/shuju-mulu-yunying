#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 四数终核 + R-U22补8 落库与执行体核验（qc-auditor）

catalog-lead 01a1c4b1 称：四数 36/33/13/23；补8（归因须先取证）已落但被并进
他席提交 21eb5c7（MUL-222 质检席）。

用法：python3 qc_MUL-216_四数终核与补8核验.py
输出：03_审计/qc_MUL-216_四数终核与补8核验.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_四数终核与补8核验.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
PAT = r'【(R-[A-Z]+\d+[^】]*?)】'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


doc = subprocess.run(['git', '-C', ROOT, 'show', f'HEAD:{DOC}'],
                     capture_output=True, text=True).stdout
c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

tags = re.findall(PAT, doc)
norm = {t.split()[0] for t in tags}
present = [t for t in tags if '【' + t + '】' in c]
rec('全量（HEAD@66761b5 时点）', 37, len(tags))
rec('归一', 34, len(norm))
rec('命中', 14, len(present),
    '其实测 36/33/13/23 属 21eb5c7 时点；本席复算时 66761b5 已新增 R-U27')
rec('未同步', 23, len(tags) - len(present))

# 补8 是否在 21eb5c7（他席提交）中
d8 = subprocess.run(['git', '-C', ROOT, 'show', '21eb5c7', '--', DOC],
                    capture_output=True, text=True).stdout
added = [l[1:] for l in d8.splitlines() if l.startswith('+') and not l.startswith('+++')]
rec('21eb5c7 是否含补8 正文', True,
    any('归因须先取证' in l for l in added))
rec('21eb5c7 是否为 MUL-222 质检席提交', True,
    'MUL-222' in subprocess.run(['git', '-C', ROOT, 'log', '-1',
                                 '--format=%s', '21eb5c7'],
                                capture_output=True, text=True).stdout)
rec('21eb5c7 同时含他席产物件', True,
    len(subprocess.run(['git', '-C', ROOT, 'show', '--name-only',
                        '--format=', '21eb5c7'],
                       capture_output=True, text=True).stdout.splitlines()) > 1,
    '该提交同时含 MUL-222 复检.py/.csv 与本规则，属跨席夹带')

# 补8 的可执行体是否与取数判据自洽
grep_c = sum(1 for l in doc.splitlines() if l.startswith('【R-'))
re_c = len(tags)
rec('补8 给的 grep -c "^【R-" 判据 == 正则取数', True, grep_c == re_c,
    f'{grep_c} vs {re_c}')
multi = [l for l in doc.splitlines()
         if l.startswith('【R-') and len(re.findall(PAT, l)) > 1]
rec('行首一行含≥2条规则的异常行数', 0, len(multi),
    'grep -c 按行计数；若某行写两条规则会少算，当前无此情形（潜在脆弱点）')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
