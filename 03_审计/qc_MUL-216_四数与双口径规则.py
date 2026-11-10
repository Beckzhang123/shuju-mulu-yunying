#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 四数终核 + R-U22 补6 双口径规则落库核验（qc-auditor）

catalog-lead 01a1c495 报「全量=34 归一=32 命中=11 未同步=23」并落 R-U22 补6
（2c4270e：报数须同时打印全量与归一两个口径）。

用法：python3 qc_MUL-216_四数与双口径规则.py
输出：03_审计/qc_MUL-216_四数与双口径规则.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_四数与双口径规则.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
REGEX = r'【(R-[A-Z]+\d+[^】]*?)】'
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

tags = re.findall(REGEX, doc)
norm = {t.split()[0] for t in tags}
present = [t for t in tags if '【' + t + '】' in c]

rec('全量', 34, len(tags))
rec('归一', 32, len(norm))
rec('命中', 11, len(present))
rec('未同步', 23, len(tags) - len(present))
rec('四数与其实测一致', '34/32/11/23',
    f'{len(tags)}/{len(norm)}/{len(present)}/{len(tags)-len(present)}')

# 规则落库
r22 = subprocess.run(['git', '-C', ROOT, 'show', '2c4270e:' + DOC],
                     capture_output=True, text=True).stdout
i = r22.find('【R-U22')
j = min([x for x in [r22.find('【R-U23', i), r22.find('【R-U24', i), len(r22)]
         if x > i])
seg = r22[i:j]
rec('R-U22 补6 已落库（2c4270e）', True, len(seg) > 0)
rec('规则含「报数须同时打印全量与归一两个口径」', True,
    '报数须同时打印全量与归一两个口径' in seg)
rec('规则含可执行 print 式（四个字段同出）', True,
    '全量={len(tags)}' in seg and '归一={len({t.split()[0] for t in tags})}' in seg
    and '命中={len(present)}' in seg)
rec('规则给出「只报单口径会冒充全量」的理由', True,
    '若恰好等于另一个口径的值' in seg)
# 云端是否也含该规则
rec('云端同步含「报数须同时打印全量与归一两个口径」', True,
    '报数须同时打印全量与归一两个口径' in c)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']} 实测={r['实测']}")
