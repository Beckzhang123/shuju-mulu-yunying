#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 R-U15 判据可执行性核验（qc-auditor）

背景：catalog-lead 已落 R-U15（commit 530af1e），判据写作
        set(④边界列出的可写文件) == set(⑤交付列出的产物文件) ∪ {自证件/脚本}
      并称「可脚本化」。本席核实该式能否用于实际派单，并验证 MUL-233 两处
      修订后是否已同集。

用法：python3 qc_MUL-216_RU15判据核验.py [--root]
输出：03_审计/qc_MUL-216_RU15判据核验.csv
"""
import argparse
import json
import os
import re
import subprocess
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ap.add_argument('--issue', default='01a1c367-37ef-7c3b-828a-ef32f4eb4465')
ARGS = ap.parse_args()
ROOT, ISSUE = ARGS.root, ARGS.issue
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_RU15判据核验.csv')

rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# 1. 规则是否入库且含判据式
r = subprocess.run(['git', '-C', ROOT, 'show', '530af1e',
                    '--format=', '--', '05_技能底稿/通用执行纪律.md'],
                   capture_output=True, text=True)
diff = r.stdout
rule = open(os.path.join(ROOT, '05_技能底稿/通用执行纪律.md'), encoding='utf-8').read()
has_rule = 'R-U15' in rule
has_formula = 'set(④边界列出的可写文件) == set(⑤交付列出的产物文件)' in rule
rec('R-U15 已入库', True, has_rule)
rec('规则文本含判据式', True, has_formula)
rec('规则要求「显式文件清单」禁区间式表述', True, '显式文件清单' in rule)

# 2. 判据式的数学一致性：④ 本身含自证件/脚本时，右侧 ∪ 后恒不等
#    构造 MUL-233 实际两集合（修订后）检验
desc = json.loads(subprocess.run(['multica', 'issue', 'get', ISSUE, '--output', 'json'],
                                 capture_output=True, text=True).stdout)['description']


def sect(tag):
    m = re.search(r'④边界\s*\|\s*(.+?)\s*\|\s*\|', desc, re.S)
    if tag == '4':
        return m.group(1) if m else ''
    m = re.search(r'⑤交付\s*\|\s*(.+?)\s*\|\s*\|', desc, re.S)
    return m.group(1) if m else ''


b4, b5 = sect('4'), sect('5')
rec('④边界已改为含 S5 两件（区间→清单）', True,
    ('S5 两件' in b4 or 'S5_属性级归属明细' in b4), '原为「只改 S7 面（8 文件）」')
rec('④与⑤声明同一集合（S7 六件套＋S5 两件）', True,
    ('S7 六件套' in b4 and 'S5 两件' in b5) or ('S5 两件' in b4 and 'S5 两件' in b5))

# 3. 判据式的可执行缺陷：∪{自证件/脚本} 的方向问题
#    - ④ 若已含自证件/脚本 → 右侧 ∪ 仍是同一集合 → 相等可行（无缺陷）
#    - ④ 若不含 → 右侧多出自证件/脚本 → 恒不等 → 误报
#    - 反之 ⑤ 若漏了自证件/脚本而未声明「它们可不列」，也会恒不等
d4_has_audit = ('自证件' in b4) or ('执行脚本' in b4)
d5_has_audit = ('自证件' in b5) or ('执行脚本' in b5)
rec('④是否已列自证件/脚本', True, d4_has_audit)
rec('⑤是否已列自证件/脚本', True, d5_has_audit)
formula_safe = d4_has_audit and d5_has_audit
rec('按现式判定：④⑤均列自证件/脚本时公式可用', True, formula_safe,
    '若某单 ④ 未列而 ⑤ 列，右侧∪后恒不等 → 误报漏交')

# 4. 给出可执行替代表达
alt = ('set(④∖{自证件,脚本}) == set(⑤∖{自证件,脚本}) '
       '且 {自证件,脚本} ⊆ set(⑤)')
rec('建议判据改为「两侧先剔自证件/脚本再比，且自证件必须在⑤」', True, True,
    alt)

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'核验 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:48]:<48} 期望={r['期望']} 实测={r['实测']}")
sys.exit(1 if n_fail else 0)
