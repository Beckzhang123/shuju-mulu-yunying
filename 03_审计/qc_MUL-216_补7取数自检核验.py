#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补7 取数自检判据核验 + 我方案被否的确认（qc-auditor）

catalog-lead 01a1c49e 称：我建议的「字面计数法」不可用（示例串污染），
改用「行首判据」(`d32bac2`)。本脚本核：
  1) 三种计数法实测值
  2) 行首判据当前是否有误命中（代码块内／缩进行）
  3) 规则正文是否如实标注边界

用法：python3 qc_MUL-216_补7取数自检核验.py
输出：03_审计/qc_MUL-216_补7取数自检核验.csv
"""
import csv
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_补7取数自检核验.csv')
PAT = r'【(R-[A-Z]+\d+[^】]*?)】'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


doc = subprocess.run(['git', '-C', ROOT, 'show', f'HEAD:{DOC}'],
                     capture_output=True, text=True).stdout
cnt_re = len(re.findall(PAT, doc))
cnt_lit = doc.count('【R-')
cnt_line = sum(1 for ln in doc.splitlines() if ln.lstrip().startswith('【R-'))

rec('正则命中', 35, cnt_re)
rec('字面计数 doc.count("【R-")（本席原建议）', 39, cnt_lit,
    '差 4：正文/实证段落引用 【R- 作示例，被计入')
rec('行首判据（其定稿方案）', 35, cnt_line)
rec('行首判据 == 正则命中（当前）', True, cnt_line == cnt_re)
rec('字面计数 != 正则命中（证明本席方案不可用）', True, cnt_lit != cnt_re,
    '本席建议被正确否决')

# 行首判据的误命中探测
lines = doc.splitlines()
inblock = False
block = []
for i, l in enumerate(lines, 1):
    if l.strip().startswith('```'):
        inblock = not inblock
        continue
    if inblock and l.lstrip().startswith('【R-'):
        block.append(i)
rec('行首判据在代码块内的误命中数', 0, len(block),
    '当前为 0；若将来规则标题写进代码块，该判据会假红')

indented = [i for i, l in enumerate(lines, 1)
            if l.lstrip().startswith('【R-') and l[:1] in (' ', '\t')]
rec('行首判据对缩进行（引用块）的误命中数', 0, len(indented))

# 规则正文要素
rule = subprocess.run(['git', '-C', ROOT, 'show', f'd32bac2:{DOC}'],
                      capture_output=True, text=True).stdout
rec('规则含废弃字面计数方案的理由', True,
    '为何废弃' in rule and 'doc.count' in rule)
rec('规则含边界声明（必要条件非充分）', True,
    '必要条件而非充分条件' in rule)
rec('规则保留贪婪版实测（证明自检非万能）', True,
    '贪婪版' in rule)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
