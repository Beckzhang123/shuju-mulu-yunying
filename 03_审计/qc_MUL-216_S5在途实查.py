#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 S5 在途交付实查（MUL-246，工作树未提交）

背景：MUL-246 状态转 in_review，S5 两件在工作树已改但未提交。
      本席在 MUL-216 复检前对在途件做只读实查，核 MUL-246 硬门。

用法：python3 qc_MUL-216_S5在途实查.py
输出：03_审计/qc_MUL-216_S5在途实查.csv
"""
import csv
import os
import subprocess

import pandas as pd

ROOT = '/home/knodo/catalog-workspace'
B = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_S5在途实查.csv')
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


det = pd.read_csv(os.path.join(B, '产物/S5_属性级归属明细.csv'),
                  dtype=str, keep_default_na=False)
l4 = pd.read_csv(os.path.join(B, '产物/S5_逻辑模型_L4归并.csv'),
                 dtype=str, keep_default_na=False)

rec('S5 行数守恒', 1377, len(det))
rec('「不挂载（时点副本·R-A35 A1）」行数', 0,
    int(det['归属类型'].str.contains('不挂载').sum()))
his = det[det['表英文名称'].str.contains('_his')]
rec('副本行数', 231, len(his))
d = his['归属L4'].value_counts().to_dict()
rec('副本归属L4·渠道现货锁库结果', 180, int(d.get('渠道现货锁库结果', 0)))
rec('副本归属L4·分配池共享设置', 51, int(d.get('分配池共享设置', 0)))

# 序 3/4 不得再含「判 EXCLUDE」
s3 = str(l4.iloc[2]['_his/快照并入结论'])
s4 = str(l4.iloc[3]['_his/快照并入结论'])
rec('L4归并 序3 不含「判 EXCLUDE」', False, 'EXCLUDE' in s3, s3[:80])
rec('L4归并 序4 不含「判 EXCLUDE」', False, 'EXCLUDE' in s4, s4[:100])

# 提交状态
st = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--',
                     f'{B}/产物/S5_属性级归属明细.csv',
                     f'{B}/产物/S5_逻辑模型_L4归并.csv'],
                    capture_output=True, text=True).stdout.strip()
rec('S5 两件是否已提交', '已提交', '未提交（工作树有改动）' if st else '已提交',
    'MUL-246 in_review，交付尚在途，本席仅只读实查、未改动')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:42]:<44} 期望={r['期望']} 实测={r['实测']}")
