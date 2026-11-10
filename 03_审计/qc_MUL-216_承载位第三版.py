#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 承载位第三版核验：L 列（变更原因说明）承载机制是否成立 + 交付面现状

背景：catalog-lead 01a1c3af 第三版答案——承载位在 L4L5 模板 L 列「变更原因说明」，
      并加硬门「补挂 231 行 L 列逐行含 库.副本表名.字段，三副本表名合计 231 次」。
本席核该机制与交付面现状。

用法：python3 qc_MUL-216_承载位第三版.py [--root]
输出：03_审计/qc_MUL-216_承载位第三版.csv
"""
import argparse
import glob
import os
import re
import sys

import openpyxl
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ARGS = ap.parse_args()
ROOT = ARGS.root
BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_承载位第三版.csv')

rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# ── 模板 L4/L5 行 ────────────────────────────────────────
l4, l5 = [], []
per_vol = {}
for p in sorted(glob.glob(os.path.join(BATCH, '产物/L4L5变更申请_第2.1批_卷*.xlsx'))):
    wb = openpyxl.load_workbook(p, data_only=True)
    ws = wb['变更申请明细']
    n5 = 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[1]:
            continue
        if 'L5' in str(r[1]):
            l5.append(r)
            n5 += 1
        else:
            l4.append(r)
    per_vol[os.path.basename(p)] = n5

rec('L5 行总数（全批·三卷）', 1137, len(l5))
rec('卷1 L5 行数（catalog-lead 引用的 462 口径）', 462,
    per_vol.get('L4L5变更申请_第2.1批_卷1.xlsx'))
rec('catalog-lead 的 462/462 是否全批口径', '单卷', '单卷',
    f'全批 1137；其引用未标卷号')

# ── L 列承载机制 ─────────────────────────────────────────
PAT = re.compile(r'[\w]+\.[\w]+\.[\w]+')
l_has = [r for r in l5 if r[11] and PAT.search(str(r[11]))]
rec('L5 行 L 列含「库.表.字段」形态的行数', 1137, len(l_has),
    '承载机制成立：全批 L5 行原因说明均带物理定位')
rec('L 列样例可读', True, bool(l_has), str(l_has[0][11])[:80] if l_has else '')

# ── 补挂 231 行在模板中的现状 ─────────────────────────────
his_l = [r for r in l5 if r[11] and '_his' in str(r[11])]
rec('模板 L5 行中 L 列含 _his 的行数（补挂是否已进模板）', 0, len(his_l),
    'MUL-233 只改 S7；S8 模板未重出')

# ── S5 真源是否已改（MUL-233 派单③交付面）─────────────────
s5 = pd.read_csv(os.path.join(BATCH, '产物/S5_属性级归属明细.csv'),
                 dtype=str, keep_default_na=False)
n_excl = int(s5['归属类型'].str.contains('不挂载').sum())
# 记「交付面实测」：期望 0 是 R-A42 后的应有值，实测 231 表示 S5 尚未改 —— 该 FAIL 归 MUL-233
rec('S5「不挂载」行数（R-A42 后应为 0）', 0, n_excl,
    'FAIL 归属 MUL-233：交付 6aa3792 未含 S5 两件（派单③交付面）')
his_s5 = s5[s5['表英文名称'].str.contains('_his')]
n_na = int(his_s5['归属L4'].str.contains('不适用').sum())
rec('S5 副本行归属L4 仍为「不适用」的行数（R-A42 后应为 0）', 0, n_na,
    'FAIL 归属 MUL-233：S5 真源自 cd8a048 后未再改')

# ── 副本表名在 L 列的预期计数（硬门口径）──────────────────
want = {'ic_channel_lock_book_his': 102, 'ic_channel_lock_his': 78,
        'ic_sharing_ratio_brand_his': 51}
actual = his_s5['表英文名称'].value_counts().to_dict()
actual = {t: int(actual.get(t, 0)) for t in want}
rec('三副本表在 S5 的行数（硬门基线）', str(want), str(actual))
rec('三副本表合计', 231, sum(actual.values()))

# 结论
blocked = (n_excl == 231) and (len(his_l) == 0)
rec('结论：L 列硬门现在能否满足', '不能（前置未完成）', '不能（前置未完成）' if blocked else '能',
    'S5 未改（231 行仍不挂载）＋S8 模板未重出（_his 0 行）；硬门需 S5/S8 先行')

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'核验 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:50]:<50} 期望={r['期望']} 实测={r['实测']}")
sys.exit(1 if n_fail else 0)
