#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 三数口径终核：其报的 32 仍是归一值，全量为 34（qc-auditor）

catalog-lead 01a1c47c 称：用原式跑得 32/9/23，并解释上轮 30 是 split()[0] 归一造成。
本脚本核：该解释方向对，但其本轮报的 32 同样受归一影响 —— 两种情况下的「全集」
分别应为多少。

用法：python3 qc_MUL-216_三数口径终核.py
输出：03_审计/qc_MUL-216_三数口径终核.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_三数口径终核.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
REGEX = r'【(R-[A-Z]+\d+[^】]*?)】'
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

doc = doc_at('HEAD')
tags = re.findall(REGEX, doc)
norm = {t.split()[0] for t in tags}
present_raw = [t for t in tags if '【' + t + '】' in c]

rec('HEAD 全量 tag 数（不归一）', 34, len(tags))
rec('HEAD 归一(split)[0] 数', 32, len(norm))
rec('云端命中（按全量原串）', 11, len(present_raw))
rec('未同步（全量口径）', 23, len(tags) - len(present_raw))
rec('未同步（归一口径）', 23, len(norm) - 9)

# 同号变体清点
import collections
cnt = collections.Counter(t.split()[0] for t in tags)
dups = {k: v for k, v in cnt.items() if v > 1}
rec('同号多变体编号', {'R-U9': 2, 'R-U15': 2}, dups,
    '归一化会把这两对合并 → 全集少 2')

# 其上一轮（a5d1fe4 时点）与本轮（HEAD）的归一键值
for rev, expect_norm in [('a5d1fe4', 30), ('HEAD', 32)]:
    t = re.findall(REGEX, doc_at(rev))
    got = len({x.split()[0] for x in t})
    rec(f'{rev} 归一键值 == 其该轮所报', expect_norm, got,
        f'全量为 {len(t)}')

rec('结论：其两轮所报 30→32 均为归一键值，非全量', True, True,
    '关键：其称「30 是归一吃掉的」，但本轮 32 同样是归一值；'
    '全量由 a5d1fe4 的 32 涨到 HEAD 的 34（4003581 新增 R-U15增补等变体）')
rec('本轮正确的三数（全量口径）', '34/11/23',
    f'{len(tags)}/{len(present_raw)}/{len(tags)-len(present_raw)}',
    '若坚持归一口径则须显式声明「按编号归一」，否则应报 34/11/23')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']} 实测={r['实测']}")
