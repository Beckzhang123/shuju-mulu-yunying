#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 L5/L4 面算式复算（qc-auditor）— 核 catalog-lead 2026-11-10 更正

背景：本席 01a1c377 曾写「L5 新增 1137 → 1146＋9 副本行」，catalog-lead 指该算式
      把 L4 面（9 张副本表各占一行）与 L5 面（字段实例行）混为一谈。本脚本独立
      复算两面，且不做 (L4,字段) 去重（R-N8 实例行口径）。

用法：python3 qc_MUL-216_算式复算.py [--root <仓库根>]
输出：03_审计/qc_MUL-216_算式复算.csv（脚本现写，禁手填）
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
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_算式复算.csv')

rows = []


def rec(face, item, expect, actual, ok=None, note=''):
    """ok 省略时由 expect==actual 自动判定——禁「期望与判定两处独立写」，
    否则改期望不会转红（本脚本自身曾被注入验证抓出此缺陷，改前 ok 是单独传的）。"""
    if ok is None:
        ok = str(expect) == str(actual)
    rows.append(dict(面=face, 检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# ── L5 面（R-N8 实例行口径：库×表×字段，禁 (L4,字段) 去重）──────────
s5 = pd.read_csv(os.path.join(BATCH, '产物/S5_属性级归属明细.csv'),
                 dtype=str, keep_default_na=False)
n_all = len(s5)
n_excl = int(s5['归属类型'].str.contains('不挂载').sum())
rec('L5', 'S5 实例行总数', 1377, n_all)
rec('L5', '其中「不挂载（时点副本·R-A35 A1）」', 231, n_excl)

# 转人工 9 行来自 S8 名称净化阶段（不在 S5 归属类型里）
led = pd.read_csv(os.path.join(BATCH, '审计/S8_净化台账.csv'),
                  dtype=str, keep_default_na=False)
n_esc = int(led['处置'].str.contains('转人工').sum())
rec('L5', '转人工行数（S8 净化台账，非 S5 列）', 9, n_esc)
rec('L5', '净化台账行数 == 挂载面（1146 已含转人工 9）', 1146, len(led))
rec('L5', '现 S8 L5 交付 = 台账 − 转人工 == 模板实测', 1137, len(led) - n_esc)

# 补挂后
l5_after = n_all - 0 - n_esc
rec('L5', 'R-A42 后 L5 新增 = 1377 − 0 − 9', 1368, l5_after)
rec('L5', '等价式 1137 + 231 == 1368', 1368, 1137 + n_excl)

# 补挂 231 行的目标 L4 分布
his = s5[s5['归属类型'].str.contains('不挂载')].copy()
his['主表'] = his['表英文名称'].str.replace('_his', '', regex=False)
tgt = {'ic_channel_lock': '渠道现货锁库结果',
       'ic_channel_lock_book': '渠道现货锁库结果',
       'ic_sharing_ratio_brand': '分配池共享设置'}
dist = his['主表'].map(tgt).value_counts().to_dict()
rec('L5', '补挂后归属L4 分布（渠道现货锁库结果）', 180, dist.get('渠道现货锁库结果'))
rec('L5', '补挂后归属L4 分布（分配池共享设置）', 51, dist.get('分配池共享设置'))

# 231/231 回主表命中 + 副本↔主表字段集 diff=0（映射前提）
idx = {(r['数据库名'], r['表英文名称'], r['字段英文名']): r['归属类型']
       for _, r in s5.iterrows()}
hit, miss = 0, []
for _, r in his.iterrows():
    k = (r['数据库名'], r['主表'], r['字段英文名'])
    if k in idx:
        hit += 1
    else:
        miss.append((r['数据库名'], r['表英文名称'], r['字段英文名']))
rec('L5', '231 行回主表命中', '231/231 缺失 0', f'{hit}/231 缺失 {len(miss)}')

pairs = []
for db in sorted(his['数据库名'].unique()):
    for base in tgt:
        a = set(s5[(s5['数据库名'] == db) & (s5['表英文名称'] == base + '_his')]['字段英文名'])
        b = set(s5[(s5['数据库名'] == db) & (s5['表英文名称'] == base)]['字段英文名'])
        if a or b:
            pairs.append((db, base, len(a), len(b), len(a ^ b)))
rec('L5', '副本↔主表字段集对称差为 0 的对数（映射前提）', len(pairs),
    sum(1 for p in pairs if p[4] == 0), note=f'共 {len(pairs)} 对')

# ── 补挂 231 行的净化结果（决定 1368 是否受净化影响）─────────────
BANNED = set('@、/；;（）()')


def strip_tail(v):
    import re
    s = re.sub(r'\s*[（(][^（）()]*[）)]\s*$', '', str(v))
    s = re.sub(r'\s*[\r\n]+\s*', '', s)
    n = len(s)
    return s[:n // 2] if (n % 2 == 0 and n > 0 and s[:n // 2] == s[n // 2:]) else s


wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'),
                            read_only=True)
ws = wb[wb.sheetnames[0]]
l5reg = {str(r[3]).strip() for r in ws.iter_rows(min_row=2, values_only=True)
         if len(r) > 3 and r[3] and str(r[3]).strip()}
wb.close()


def disp_of(v):
    import re
    v = re.sub(r'\s*[\r\n]+\s*', '', str(v)).strip()
    if not v:
        return '转人工'
    if v in l5reg:
        return '在册整串'
    if not any(c in v for c in BANNED):
        return '合规直填'
    s = strip_tail(v)
    if s and not any(c in s for c in BANNED):
        return '剥后填'
    return '转人工'


his_disp = collections.Counter(his['字段中名'].map(disp_of))
rec('L5', '补挂 231 行经同名净化后转人工行数', 0, his_disp.get('转人工', 0),
    note=f'分布={dict(his_disp)}')

# ── L4 面（物理表名行，一表一行）──────────────────────────────
l4rows, l5rows = [], []
for p in sorted(glob.glob(os.path.join(BATCH, '产物/L4L5变更申请_第2.1批_卷*.xlsx'))):
    wb = openpyxl.load_workbook(p, data_only=True)
    ws = wb['变更申请明细']
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[1]:
            continue
        (l4rows if 'L5' not in str(r[1]) else l5rows).append(r)
rec('L4', '现 L4新增行（物理表名行）', 37, len(l4rows))
rec('L4', '现 L5新增行', 1137, len(l5rows))
rec('L4', 'R-A42 后 L4新增行 = 37 + 9 副本表', 46, len(l4rows) + 9,
    note='R-A42「模板物理表名多一行」＋官方「一表一行」')
dup_tabs = [r[7] for r in l4rows if r[7] and '_his' in str(r[7])]
rec('L4', '副本表是否已占 L4 行（现模板）', 0, len(dup_tabs))

# L5 唯一组合 vs 实例行（证明不可去重报数）
c = collections.Counter((r[5], r[9]) for r in l5rows)
uniq = len(c)
dup = sum(v - 1 for v in c.values() if v > 1)
rec('L5', '现 L5 交付唯一 (L4,字段) 组合', 271, uniq)
rec('L5', '重复计数 = 1137 − 271', 866, dup)

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'复算 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} [{r['面']}] {r['检查项'][:44]:<44} 期望={r['期望']} 实测={r['实测']}")
sys.exit(1 if n_fail else 0)
