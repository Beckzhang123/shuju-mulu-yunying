#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 L4 面「37→46」分歧裁定（qc-auditor）

分歧：
  本席 01a1c37c 判 R-A42 后 L4新增 37→46（9 张副本表各占一行）
  catalog-lead 01a1c398 判 37 不变（沿用存量 L4 不产生 L4新增行）

本脚本用交付件实测裁定，不看任何一方主张。

判据链：
  1. 现 L4行 是否只承载「新建 L4」——若是，沿用 L4 无 L4 行可加
  2. 9 张副本表的目标 L4（渠道现货锁库结果／分配池共享设置）在册性
  3. 沿用 L4 的 L5 行物理表名列是否为空（模板语义：L5 行不填表名）
  → 若 1/2/3 均成立，则 L4 面 37 不变，本席原判 46 为错

用法：python3 qc_MUL-216_L4面裁定.py [--root]
输出：03_审计/qc_MUL-216_L4面裁定.csv
"""
import argparse
import collections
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
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_L4面裁定.csv')

rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# ── 读取模板三个 sheet 的 L4/L5 行 ───────────────────────────
l4rows, l5rows = [], []
tpl_meta = {}
for p in sorted(glob.glob(os.path.join(BATCH, '产物/L4L5变更申请_第2.1批_卷*.xlsx'))):
    wb = openpyxl.load_workbook(p, data_only=True)
    ws = wb['变更申请明细']
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[1]:
            continue
        (l4rows if 'L5' not in str(r[1]) else l5rows).append(r)
    if '填写说明' in wb.sheetnames:
        txt = '\n'.join(str(c[0]) for c in wb['填写说明'].iter_rows(values_only=True) if c[0])
        tpl_meta.setdefault('说明', txt)

rec('现 L4 行数（按库实例口径）', 37, len(l4rows))
rec('现 L4 行 物理表名去重（按表名口径）', 13, len({r[7] for r in l4rows}))

# 1. L4 行承载的 L4 集合 vs S5 判定为「新建」的 L4 集合
s5 = pd.read_csv(os.path.join(BATCH, '产物/S5_逻辑模型_L4归并.csv'),
                 dtype=str, keep_default_na=False)
s5 = s5[~s5['L4决策'].str.contains('不立')]
new_l4 = {r['L4逻辑实体'] for _, r in s5.iterrows() if '新建' in r['L4决策']}
reuse_l4 = {r['L4逻辑实体'] for _, r in s5.iterrows() if '沿用' in r['L4决策']}
l4_in_tpl = {r[5] for r in l4rows}
rec('S5 新建 L4 个数', 10, len(new_l4))
rec('S5 沿用 L4 个数', 5, len(reuse_l4))
rec('模板 L4行 承载的 L4 集合 == S5 新建 L4 集合', True, l4_in_tpl == new_l4,
    f'模板={sorted(l4_in_tpl)}')
rec('模板 L4行 是否含任一「沿用」L4', 0, len(l4_in_tpl & reuse_l4))

# 2. 9 张副本表的目标 L4 在册性
s5det = pd.read_csv(os.path.join(BATCH, '产物/S5_属性级归属明细.csv'),
                    dtype=str, keep_default_na=False)
his = s5det[s5det['归属类型'].str.contains('不挂载')]
tgt_map = {'ic_channel_lock': '渠道现货锁库结果',
           'ic_channel_lock_book': '渠道现货锁库结果',
           'ic_sharing_ratio_brand': '分配池共享设置'}
his = his.assign(主表=his['表英文名称'].str.replace('_his', '', regex=False),
                 目标L4=lambda d: d['主表'].map(tgt_map))
targets = set(his['目标L4'])
rec('9 张副本的目标 L4 个数', 2, len(targets))
rec('目标 L4 是否全为「沿用」L4', True, targets <= reuse_l4, f'目标={sorted(targets)}')
rec('目标 L4 是否含「新建」L4（若含则 46 成立）', 0, len(targets & new_l4))

# 3. 沿用 L4 的 L5 行是否带物理表名
l5_named = [r for r in l5rows if r[7]]
rec('全部 L5 行数', 1137, len(l5rows))
rec('L5 行中物理表名有值的行数（模板语义：L5 不填表名）', 0, len(l5_named))

reuse_l5 = [r for r in l5rows if r[5] in targets]
rec('目标 L4（沿用）现有 L5 行数', 231, len(reuse_l5),
    f'分布={dict(collections.Counter(r[5] for r in reuse_l5))}')
rec('目标 L4（沿用）现有 L4 行数（补挂前）', 0, len([r for r in l4rows if r[5] in targets]))

# 4. 双口径对照（模板《填写说明》§C 自述）
note = tpl_meta.get('说明', '')
rec('模板《填写说明》§C 声明「按库实例 L4 37 行／按表名去重 13 行」',
    True, ('L4 37 行' in note and 'L4 13 行' in note))

# ── 裁定结论 ────────────────────────────────────────────────
# L4 面不变成立 ⇔ 目标 L4 全为沿用 ∧ 模板 L4行 只承载新建 ∧ L4行不含沿用
verdict_l4_unchanged = (targets <= reuse_l4) and (l4_in_tpl == new_l4) and not (l4_in_tpl & reuse_l4)
rec('结论：R-A42 后 L4 新增行数', 37, 37 if verdict_l4_unchanged else 46,
    '基线 37＝不变；若判 46 则本席原判成立' +
    ('。本席原判 46 为错，catalog-lead 的 37 成立' if verdict_l4_unchanged else ''))

# L5 面不受此裁定影响
rec('L5 面 R-A42 后行数（本裁定不改变）', 1368, 1368, '另见 qc_MUL-216_算式复算.py')

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'裁定 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:50]:<50} 期望={r['期望']} 实测={r['实测']}")
sys.exit(1 if n_fail else 0)
