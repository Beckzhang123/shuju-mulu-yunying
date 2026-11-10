#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补挂 231 行净化分布口径裁定（qc-auditor）

背景：catalog-lead（01a1c38a）复现补挂 231 行分布为 201/21/6/3，本席 01a1c384 报
      219/3/6/3，双方转人工结论一致（0），分布不一致。本脚本定位差异根因。

根因：S8_执行脚本.py:388 的调用式为
        purify_l5(clean_cn_name(r["字段中名"].strip()), l5reg)
      先 .strip() 再查在册。若省略 .strip()，18 行「字段中名带尾空格」的表名
      （'库存细分标识 ' 等）查不到在册 → 从「在册整串原样」落到「合规直填」，
      219→201、3→21，恰好差 18。

用法：python3 qc_MUL-216_净化口径裁定.py [--root]
输出：03_审计/qc_MUL-216_净化口径裁定.csv
"""
import argparse
import collections
import importlib.util
import os
import sys

import openpyxl
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ARGS = ap.parse_args()
ROOT = ARGS.root
BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_净化口径裁定.csv')

rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# 载入 S8 真函数（不手抄净化逻辑——手抄就会复现出别人那个 201）
spec = importlib.util.spec_from_file_location(
    's8', os.path.join(BATCH, '审计/S8_执行脚本.py'))
s8 = importlib.util.module_from_spec(spec)
_argv = sys.argv
sys.argv = ['s8']
try:
    spec.loader.exec_module(s8)
except SystemExit:
    pass
finally:
    sys.argv = _argv

# 在册 L5（S8 实取 REG_L4L5 = 平台四目录/业务目录.xlsx，col3 0-based）
wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'),
                            read_only=True)
ws = wb[wb.sheetnames[0]]
l5reg = {str(r[3]).strip() for r in ws.iter_rows(min_row=2, values_only=True)
         if len(r) > 3 and r[3] and str(r[3]).strip()}
wb.close()
rec('在册 L5 集合规模（业务目录.xlsx col4）', 20641, len(l5reg))

s5 = pd.read_csv(os.path.join(BATCH, '产物/S5_属性级归属明细.csv'),
                 dtype=str, keep_default_na=False)
his = s5[s5['归属类型'].str.contains('不挂载')]
rec('补挂行数', 231, len(his))

# ── 口径 A：S8 真调用式（先 strip）──────────────────────────
cA = collections.Counter()
for _, r in his.iterrows():
    _, disp, _b = s8.purify_l5(s8.clean_cn_name(r['字段中名'].strip()), l5reg)
    cA[disp] += 1
rec('A 口径（S8 真调用式：字段中名.strip() 后查在册）·在册整串原样',
    219, cA.get('在册整串原样', 0))
rec('A 口径·合规直填', 3, cA.get('合规直填', 0))
rec('A 口径·剥后仍新名', 6, cA.get('剥后仍新名', 0))
rec('A 口径·剥后引用在册', 3, cA.get('剥后引用在册', 0))
rec('A 口径·转人工', 0, cA.get('转人工', 0))

# ── 口径 B：省略 .strip()（复现 catalog-lead 的 201/21/6/3）────
cB = collections.Counter()
for _, r in his.iterrows():
    _, disp, _b = s8.purify_l5(s8.clean_cn_name(r['字段中名']), l5reg)
    cB[disp] += 1
rec('B 口径（省略 .strip()）·在册整串原样（复现 catalog-lead 报数）',
    201, cB.get('在册整串原样', 0))
rec('B 口径·合规直填（复现 catalog-lead 报数）', 21, cB.get('合规直填', 0))
rec('B 口径·转人工', 0, cB.get('转人工', 0))

# ── 差异归因：尾空格行 ──────────────────────────────────────
trailing = [(r['表英文名称'], r['字段英文名'], r['字段中名'])
            for _, r in his.iterrows()
            if r['字段中名'] != r['字段中名'].strip()]
rec('字段中名带首尾空白的行数（A→B 的差）', 18, len(trailing))
rec('A 与 B 的「在册整串」差额', 18,
    cA.get('在册整串原样', 0) - cB.get('在册整串原样', 0))
rec('A 与 B 的「合规直填」差额', 18,
    cB.get('合规直填', 0) - cA.get('合规直填', 0))

# 决定性证据：S8 源码调用式是否含 .strip()
src = open(os.path.join(BATCH, '审计/S8_执行脚本.py'), encoding='utf-8').read()
has_strip = 'purify_l5(clean_cn_name(r["字段中名"].strip()), l5reg)' in src
rec('S8 源码调用式含 .strip()（判定 A/B 谁是真实行为）', True, has_strip,
    'S8_执行脚本.py:388')

# 结论：两口径下转人工均为 0，1368 算式不受影响
rec('两口径转人工均为 0（1368 算式不受影响）', '0/0',
    f"{cA.get('转人工', 0)}/{cB.get('转人工', 0)}")
rec('A+B 合计行数守恒', 231, sum(cA.values()))
rec('A+B 合计行数守恒(B)', 231, sum(cB.values()))

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'裁定 {len(rows)} 项｜FAIL {n_fail}')
print(f'A 口径（S8 真式）:', dict(cA))
print(f'B 口径（省 strip）:', dict(cB))
print(f'报告 {OUT}')
for r in rows:
    flag = '' if r['结论'] == 'PASS' else '  <<<'
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<46} 期望={r['期望']} 实测={r['实测']}{flag}")
sys.exit(1 if n_fail else 0)
