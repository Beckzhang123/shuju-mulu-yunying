#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 「承载位」裁定：挂载目录输入件是否可作为 R-A42 物理表名的交付承载面

背景：catalog-lead 01a1c3a8 主张由 `S7_挂载目录输入.csv`（对应官方模版
      `业务表挂载目录输入模版.xlsx`）承载 9 张副本表的物理表名，并加硬门 76 行。
本席核 2026-11-09 南山令模板收敛后的现行状态，判定该件是否仍在交付面内。

判据：
  1. `04_知识/官方模板原件/00_模板现行状态.md`（自述「唯一现行口径」）对
     `业务表挂载目录输入模版.xlsx` 的定位
  2. 该口径文件在 MUL-233 基线 df2ccbe 与 S7 派发基线 5b9529a 中是否已存在
  3. catalog-mount SKILL「三件齐交付」与 bdc 官方摘要 §3「已废弃」的冲突归属

用法：python3 qc_MUL-216_承载位裁定.py [--root]
输出：03_审计/qc_MUL-216_承载位裁定.csv
"""
import argparse
import os
import re
import subprocess
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ap.add_argument('--base', default='df2ccbe')
ap.add_argument('--s7base', default='5b9529a')
ARGS = ap.parse_args()
ROOT, BASE, S7B = ARGS.root, ARGS.base, ARGS.s7base
STATUS = '04_知识/官方模板原件/00_模板现行状态.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_承载位裁定.csv')

rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def blob(rev, path):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{path}'],
                       capture_output=True)
    return r.stdout.decode('utf-8') if r.returncode == 0 else ''


# 1. 现行状态文件对挂载目录输入模版的定位
txt = open(os.path.join(ROOT, STATUS), encoding='utf-8').read()
reuse = txt.split('## 一、在用')[1].split('## 二、已废弃')[0]
depre = txt.split('## 二、已废弃')[1].split('## 三、')[0]
in_use = '业务表挂载目录输入模版' in reuse
in_depre = '业务表挂载目录输入模版' in depre
rec('挂载目录输入模版 是否列在「在用」节', False, in_use)
rec('挂载目录输入模版 是否列在「已废弃」节', True, in_depre)
rec('废弃节措辞含「不得填写/交付/终检」', True, '不得填写/交付/终检' in depre)
rec('在用交付件数（南山令：只用两件）', 2,
    len([x for x in reuse.splitlines() if x.strip().startswith('| 1')
         or x.strip().startswith('| 2')]))

# 2. 规则时点：该文件是否先于 S7 派发即已存在
rec(f'状态文件存在于 MUL-233 基线 {BASE}', True, bool(blob(BASE, STATUS)))
rec(f'状态文件存在于 S7 基线 {S7B}（规则先于 S7 派发）', True, bool(blob(S7B, STATUS)))

# 3. 官方摘要 §3 与 catalog-mount §三件齐交付 的表述
DIGEST = '05_技能底稿/skills/bdc-official-rules-digest/SKILL.md'
d = open(os.path.join(ROOT, DIGEST), encoding='utf-8').read()
rec('bdc 官方摘要 §3 标注挂载输入「已废弃」', True,
    '已废弃' in d.split('## 3. 挂载输入')[1][:200])
rec('bdc 官方摘要 §3 写明「不再是交付物」', True, '不再是交付物' in d)
CM = '05_技能底稿/skills/catalog-mount/SKILL.md'
c = open(os.path.join(ROOT, CM), encoding='utf-8').read()
rec('catalog-mount SKILL 仍要求「三件齐交付」含挂载目录输入', True,
    '挂载目录输入' in c and '三件齐交付' in c)
cm_requires = ('挂载目录输入' in c and '三件齐交付' in c)
official_deprecated = ('不再是交付物' in d)
rec('两份底稿对该件存在口径冲突（catalog-mount 要求交付 vs 官方判废）',
    True, cm_requires and official_deprecated,
    '冲突成立；按 00_模板现行状态.md「唯一现行口径」优先，交付面以官方两模板为准')

# 4. 交付面实测：现挂载目录输入件是否属官方两模板交付
rec('官方在用交付件是否含「挂载目录输入」', False, in_use)

# 结论：承载位裁定
# 若该件已废弃，则不能作为「目录侧须能看出」的交付承载面
carrier_valid = in_use and not in_depre
rec('结论：挂载目录输入件可否作 R-A42 物理表名的交付承载面', False, carrier_valid,
    'False＝不可：该件 2026-11-09 已废，官方交付面只剩 L3/L4L5 两模板')

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'裁定 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:50]:<50} 期望={r['期望']} 实测={r['实测']}")
sys.exit(1 if n_fail else 0)
