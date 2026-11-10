#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 四数 36/33/12/24 复核 + 「增量来源」归因校正（qc-auditor）

catalog-lead 01a1c4aa 称：全量 35→36「本轮规则正文里新增的引用使条目计数增加」。
本脚本核：增量来源究竟是真规则还是正文引用 —— 二者性质不同，归因错会掩盖真实变更。

用法：python3 qc_MUL-216_四数36与归因校正.py
输出：03_审计/qc_MUL-216_四数36与归因校正.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_四数36与归因校正.csv')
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

doc = doc_at('HEAD')
tags = re.findall(PAT, doc)
norm = {t.split()[0] for t in tags}
present = [t for t in tags if '【' + t + '】' in c]

rec('全量', 36, len(tags))
rec('归一', 33, len(norm))
rec('命中', 13, len(present))
rec('未同步', 23, len(tags) - len(present))
rec('四数与其实测一致（云端已同步 R-U26 后）', '36/33/13/23',
    f'{len(tags)}/{len(norm)}/{len(present)}/{len(tags)-len(present)}',
    '其报 12/24 为 R-U26 同步前的快照')

# 「增量来源」归因校正：35 → 36 由哪个提交产生、新增的是规则还是引用
cnt = {}
for rev in ['00277c7', 'af4f7f5', 'dbe9d97', 'HEAD']:
    d = doc_at(rev)
    cnt[rev] = (sum(1 for ln in d.splitlines() if ln.startswith('【R-')),
                len(re.findall(PAT, d)))
rec('af4f7f5（其称「新增引用」的提交）前后行首规则数', (35, 35),
    (cnt.get('00277c7', ('?',))[0], cnt['af4f7f5'][0]),
    '该提交未新增任何规则条目')
rec('dbe9d97（其后提交）新增行首规则数', 1,
    cnt['dbe9d97'][0] - cnt['af4f7f5'][0])
rec('35→36 的真实来源', 'R-U26（真规则，非正文引用）',
    'R-U26（真规则，非正文引用）'
    if cnt['dbe9d97'][0] - cnt['af4f7f5'][0] == 1 else '与预期不符',
    'dbe9d97 新增【R-U26 断言结论须绑定对账面 commit 集】(MUL-257/ADJ-106)')

# 位置集合交叉（沿用上轮方法）
re_pos = {m.start() for m in re.finditer(PAT, doc)}
pos, lp = 0, set()
for ln in doc.splitlines(keepends=True):
    if ln.startswith('【R-'): lp.add(pos)
    pos += len(ln)
rec('位置集合双向差集为空', True, re_pos == lp,
    f'正则−行首={len(re_pos-lp)} 行首−正则={len(lp-re_pos)}')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
