#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 catalog-lead 自报两事的独立核验（qc-auditor）

其 01a1c416 自报两事：
  A. cf1db5a 整文件写回，把他席 R-U19/R-U20 的半成品（截断在「判据可脚本化：」）固化进历史
  B. 529def2 用 git add <单文件> 提交时，夹带 MUL-243 质检席两件在途文件

本脚本逐条实测。

用法：python3 qc_MUL-216_自报两事核验.py
输出：03_审计/qc_MUL-216_自报两事核验.csv
"""
import csv
import os
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_自报两事核验.csv')
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def doc_at(rev):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{DOC}'],
                          capture_output=True, text=True).stdout


def rule_seg(doc, tag, next_tags):
    i = doc.find('【' + tag)
    if i < 0:
        return None
    ends = [doc.find('【' + t, i + 1) for t in next_tags]
    ends = [x for x in ends if x > i]
    j = min(ends) if ends else len(doc)
    return doc[i:j]


# ── A：R-U19/R-U20 是否截断 ─────────────────────────────
for tag, nxt in [('R-U19', ['R-U20', 'R-U18', 'R-U21']),
                 ('R-U20', ['R-U18', 'R-U21'])]:
    seg = rule_seg(doc_at('cf1db5a'), tag, nxt)
    rec(f'cf1db5a 的 {tag} 是否存在', True, seg is not None)
    if seg:
        rec(f'cf1db5a 的 {tag} 含判据代码块（截断判据：不含即截断）', True,
            '```' in seg, f'len={len(seg)}')
        rec(f'cf1db5a 的 {tag} 结尾是否止于「判据可脚本化：」', False,
            seg.rstrip().endswith('判据可脚本化：'),
            f'实际末 60 字={seg.strip()[-60:]!r}')

# cf1db5a 是否新增这两条（父提交无、本提交有）
plus = subprocess.run(['git', '-C', ROOT, 'show', 'cf1db5a', '--format=',
                       '--', DOC], capture_output=True, text=True).stdout
rec('cf1db5a diff 新增 R-U19/R-U20 标题行数', 2,
    sum(1 for l in plus.splitlines()
        if l.startswith('+【R-U19') or l.startswith('+【R-U20')))
parent = doc_at('cf1db5a^')
rec('cf1db5a 父提交含 R-U19/R-U20 条数', 0,
    parent.count('【R-U19') + parent.count('【R-U20'))

# 各提交间是否稳定（未被后续改写）
sizes = {}
for c in ['cf1db5a', '950a455', '529def2', '6ec2b0e', 'HEAD']:
    sg19 = rule_seg(doc_at(c), 'R-U19', ['R-U20', 'R-U18', 'R-U21'])
    sg20 = rule_seg(doc_at(c), 'R-U20', ['R-U18', 'R-U21'])
    sizes[c] = (len(sg19) if sg19 else 0, len(sg20) if sg20 else 0)
rec('R-U19/R-U20 段长在各提交间稳定（未被截断过）', 1,
    len(set(sizes.values())), f'{sizes}')

# ── B：529def2 是否夹带 MUL-243 两件 ──────────────────────
raw = subprocess.run(['git', '-C', ROOT, 'show', '529def2', '--name-only',
                      '-z', '--format='], capture_output=True, text=True).stdout
files = [f for f in raw.split('\0') if f.strip()]
rec('529def2 提交文件数', 3, len(files), f'{files}')
rec('529def2 是否含 MUL-243 两件', True,
    sum(1 for f in files if 'MUL-243' in f) == 2)
rec('529def2 是否含通用执行纪律.md', True,
    any(DOC in f for f in files))

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
