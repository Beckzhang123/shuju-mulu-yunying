#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补12 程序取锚点核验 + 「两行互证」是否为真独立（qc-auditor）

catalog-lead 01a1c4ce 报：
  @abd4540 全量=38 归一=35 命中=15 未同步=23 ｜正则=38 行首=38 差=0
  标题锚点=38 云端缺失=23
并称「这两行数字互相印证：命中 15 = 38−23，与未同步 23 一致」。

本脚本核：该"互证"是否为真独立验证（按其自立的「共享前提不算独立」标准）。

用法：python3 qc_MUL-216_补12锚点与互证核验.py
输出：03_审计/qc_MUL-216_补12锚点与互证核验.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_补12锚点与互证核验.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


doc = subprocess.run(['git', '-C', ROOT, 'show', f'abd4540:{DOC}'],
                     capture_output=True, text=True).stdout
c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

# 其两种方法
PAT_TITLE = r'【R-[A-Z]+\d+[^】]*】'          # 标题锚点（无捕获组、贪婪）
PAT_FOUR = r'【(R-[A-Z]+\d+[^】]*?)】'        # 四数（有捕获组、非贪婪）

titles = [m.group(0) for m in re.finditer(PAT_TITLE, doc)]
miss = [t for t in titles if t not in c]
tags = re.findall(PAT_FOUR, doc)
present = [t for t in tags if '【' + t + '】' in c]

rec('标题锚点数', 38, len(titles))
rec('云端缺失', 23, len(miss))
rec('四数·全量', 38, len(tags))
rec('四数·命中', 15, len(present))
rec('四数·未同步', 23, len(tags) - len(present))
rec('命中 = 全量 − 未同步（其称的互证关系）', len(tags) - (len(tags) - len(present)),
    len(present))

# 关键：两法是否同一判定（假印证）
pos_title = {m.start() for m in re.finditer(PAT_TITLE, doc)}
pos_four = {m.start() for m in re.finditer(PAT_FOUR, doc)}
rec('两正则命中位置集合完全相同', True, pos_title == pos_four,
    '差别仅在贪婪/非贪婪与捕获组；因 [^】]* 已排除 】，二者等价')
rec('两法是否同一正则的两种写法', True,
    PAT_TITLE == PAT_FOUR.replace('(', '').replace(')', '').replace('*?', '*'),
    f'四数式去捕获组并把 *? 还原为 * → {PAT_FOUR.replace("(", "").replace(")", "").replace("*?", "*")}')

# 结论：互证是假的
rec('结论：「两行数字互相印证」是否为真独立验证', False, pos_title != pos_four,
    '共享同一前提（同一正则的等价写法），不一致才怪；按 R-U22 补4 自定标准，'
    '共享前提的检查不构成独立验证')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
