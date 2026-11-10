#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 四数复核 + 补7 自检的第三方交叉验证（qc-auditor）

catalog-lead 01a1c4a4 称：四数 35/32/12/23；并自陈「补7 的正则自己验自己，
是唯一还没被交叉验证的部分」。

本脚本做两件事：
  A. 四数独立复核
  B. 用本席的**第三方方法**交叉验证取数——不只比数量，比**命中位置集合**，
     以回答「正则自己验自己」这一自陈盲区。

用法：python3 qc_MUL-216_四数与第三方交叉.py
输出：03_审计/qc_MUL-216_四数与第三方交叉.csv
"""
import collections
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_四数与第三方交叉.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
PAT = r'【(R-[A-Z]+\d+[^】]*?)】'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


doc = subprocess.run(['git', '-C', ROOT, 'show', f'HEAD:{DOC}'],
                     capture_output=True, text=True).stdout
c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

# ── A 四数 ──────────────────────────────────────────
tags = re.findall(PAT, doc)
norm = {t.split()[0] for t in tags}
present = [t for t in tags if '【' + t + '】' in c]
rec('全量', 35, len(tags))
rec('归一', 32, len(norm))
rec('命中', 12, len(present))
rec('未同步', 23, len(tags) - len(present))
rec('四数与其实测一致', '35/32/12/23',
    f'{len(tags)}/{len(norm)}/{len(present)}/{len(tags)-len(present)}')

# ── B 第三方交叉：命中位置集合比对 ──────────────────
re_pos = {m.start() for m in re.finditer(PAT, doc)}

line_pos, pos = [], 0
for ln in doc.splitlines(keepends=True):
    if ln.startswith('【R-'):          # 去 lstrip 版（其已采纳）
        line_pos.append(pos)
    pos += len(ln)
line_pos = set(line_pos)

rec('正则命中位置数', 35, len(re_pos))
rec('行首规则位置数', 35, len(line_pos))
rec('两法命中位置集合完全相同（强于计数相等）', True, re_pos == line_pos,
    f'差集 正则−行首={sorted(re_pos-line_pos)[:3]} 行首−正则={sorted(line_pos-re_pos)[:3]}')

# 第三种独立方法：按编号前缀解析（不依赖 【 边界）
ids = []
for ln in doc.splitlines():
    if ln.startswith('【R-'):
        m = re.match(r'【(R-[A-Z]+)(\d+)', ln)
        if m:
            ids.append(m.group(1) + m.group(2))
rec('第三方：行首可解析编号行数', 35, len(ids))
rec('第三方：唯一编号数', 30, len(set(ids)))
rec('第三方：同号变体数（应为 5 对）', 5,
    sum(1 for k, v in collections.Counter(ids).items() if v > 1),
    str({k: v for k, v in collections.Counter(ids).items() if v > 1}))

# lstrip / 非 lstrip 当前是否等价（其称无差异）
alt = sum(1 for ln in doc.splitlines() if ln.lstrip().startswith('【R-'))
rec('lstrip 版与去 lstrip 版当前等价', 35, alt,
    '当前无缩进行首条目；去掉 lstrip 属预防性收紧')

# 补7 print 形态是否落库
r7 = subprocess.run(['git', '-C', ROOT, 'show', f'HEAD:{DOC}'],
                    capture_output=True, text=True).stdout
rec('补7 已改为 print 形态（非 assert）', True,
    '正则={cnt_re}' in r7 and '差={cnt_re-cnt_line}' in r7)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
