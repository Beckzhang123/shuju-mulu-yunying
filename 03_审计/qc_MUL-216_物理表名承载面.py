#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 「沿用 L4 的物理表名承载面」缺口实证（qc-auditor）

背景：L4 面 37 不变的裁定成立后（见 qc_MUL-216_L4面裁定.py），暴露出一个悬空问题：
      R-A42 要求副本表「挂到主表同一 L4 下，模板物理表名列多一行」，但 9 张副本表的
      目标 L4 均为「沿用存量」，而本模板 L4 行只承载新建 L4、L5 行不填物理表名。

本脚本用官方模板原件与交付件双向实证：该承载面在现行两模板中不存在。

用法：python3 qc_MUL-216_物理表名承载面.py [--root]
输出：03_审计/qc_MUL-216_物理表名承载面.csv
"""
import argparse
import glob
import os
import sys

import openpyxl
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ARGS = ap.parse_args()
ROOT = ARGS.root
BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
TPL = ('/home/knodo/.claude/skills/bl-data-skills/governance/'
       'bdc-gov-catalog-lifecycle-skill/templates/业务目录L4L5变更申请模版.xlsx')
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_物理表名承载面.csv')

rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# 1. 官方模板「变更类型」枚举
wb = openpyxl.load_workbook(TPL)
ws = wb[wb.sheetnames[0]]
enum = ''
for dv in ws.data_validations.dataValidation:
    if 'B2' in str(dv.sqref):
        enum = str(dv.formula1).strip('"')
vals = [v.strip() for v in enum.split(',') if v.strip()]
rec('官方模板 B 列变更类型枚举值数', 5, len(vals), f'{vals}')
rec('枚举中是否含「沿用L4新增物理表」类', False,
    any(('沿用' in v) or ('挂载' in v) for v in vals))
rec('枚举仅含 L4新增/L4下架/L4合并/L5新增/L5下架', True,
    vals == ['L4新增', 'L4下架', 'L4合并', 'L5新增', 'L5下架'])

# 2. 交付件：L4 行只承载新建 L4；L5 行不填物理表名
l4rows, l5rows = [], []
for p in sorted(glob.glob(os.path.join(BATCH, '产物/L4L5变更申请_第2.1批_卷*.xlsx'))):
    w = openpyxl.load_workbook(p, data_only=True)
    s = w['变更申请明细']
    for r in s.iter_rows(min_row=2, values_only=True):
        if not r[1]:
            continue
        (l4rows if 'L5' not in str(r[1]) else l5rows).append(r)
rec('交付件 L4 行数', 37, len(l4rows))
rec('交付件 L5 行数', 1137, len(l5rows))
rec('L5 行中物理表名有值的行数', 0, len([r for r in l5rows if r[7]]),
    '模板语义：物理表名仅 L4新增/L4合并必填')
rec('L4 行中物理表名有值的行数', 37, len([r for r in l4rows if r[7]]))

# 3. 9 张副本的目标 L4 是否在交付件中有 L4 行
targets = {'渠道现货锁库结果', '分配池共享设置'}
l4_ents = {r[5] for r in l4rows}
rec('9 张副本的目标 L4 在交付件 L4 行中出现数', 0, len(targets & l4_ents))

# 4. 结论：承载面缺口成立 —— carrier_exists 表示「模板中存在可用行类型」
carrier_exists = (any(('沿用' in v) or ('挂载' in v) for v in vals)
                  or len([r for r in l5rows if r[7]]) > 0
                  or len(targets & l4_ents) > 0)
rec('结论：现行两模板是否存在「沿用L4新增物理表」的承载行类型', False, carrier_exists,
    'False＝缺口成立：R-A42 对沿用 L4 的「物理表名多一行」在本模板无落点')

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'实证 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:48]:<48} 期望={r['期望']} 实测={r['实测']}")
sys.exit(1 if n_fail else 0)
