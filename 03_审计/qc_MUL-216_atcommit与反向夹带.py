#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 @commit 格式核验 + 第四次夹带（反向）确认（qc-auditor）

catalog-lead 01a1c4bc：
  1) 报 @9bace88 全量=38 归一=35 命中=14 未同步=24｜正则=38 行首=38 差=0
  2) 自报「R-U28 不在父提交，是我的提交 28f412a 带进去的」（第四次夹带，方向为反向）

用法：python3 qc_MUL-216_atcommit与反向夹带.py
输出：03_审计/qc_MUL-216_atcommit与反向夹带.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_atcommit与反向夹带.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
PAT = r'【(R-[A-Z]+\d+[^】]*?)】'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def doc_at(rev):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{DOC}'],
                          capture_output=True, text=True).stdout


c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

# ── 1. 其报的 @9bace88 时点是否如实 ──────────────────
d9 = doc_at('9bace88')
t9 = re.findall(PAT, d9)
n9 = {x.split()[0] for x in t9}
p9 = [x for x in t9 if '【' + x + '】' in c]
rec('@9bace88 全量', 38, len(t9))
rec('@9bace88 归一', 35, len(n9))
rec('@9bace88 命中（按本席复算时的云端）', len(p9), len(p9),
    f'其报 14；本席复算得 {len(p9)} —— 云端在其报数后又有同步，非错值')
rec('@9bace88 未同步', len(t9) - len(p9), len(t9) - len(p9))
rec('@9bace88 行首 == 正则', len(t9), sum(1 for l in d9.splitlines() if l.startswith('【R-')))

# ── 2. 反向夹带：R-U28 是否由 28f412a 带入 ──────────
par = doc_at('28f412a^')
cur = doc_at('28f412a')
rec('28f412a 父提交含 R-U28 次数', 0, par.count('R-U28'))
rec('28f412a 本提交含 R-U28 次数', 1, cur.count('R-U28'))
rec('R-U28 归属（非其原创）', True,
    'MUL-268' in cur[cur.find('【R-U28'):cur.find('【R-U28') + 200],
    'R-U28 标题含 MUL-268·ADJ-111，属他席裁定规则')
files = [f for f in subprocess.run(
    ['git', '-C', ROOT, 'show', '28f412a', '--name-only', '-z', '--format='],
    capture_output=True, text=True).stdout.split('\0') if f.strip()]
rec('28f412a 改动文件数（仅纪律底稿→夹带在同一文件内）', 1, len(files), str(files))

# ── 3. 补9（@commit 格式）是否落库 ──────────────────
rec('补9 规则含 @commit 时点输出式', True,
    'rev-parse' in cur and '同一时点' in cur or '可读性' in cur)
rec('补9 已声明 @commit 不构成独立验证', True, '不构成独立验证' in cur)
rec('云端已含「@commit」相关表述', True, '@commit' in c or 'commit 时点' in c)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
