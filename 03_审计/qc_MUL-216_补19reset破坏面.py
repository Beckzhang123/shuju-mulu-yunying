#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补19 核验：reset 是否动工作树（本席原判断的更正）+ 一个延伸边界

catalog-lead 01a1c4fe 纠正本席「reset 会让人白改半小时」为夸大，称：
  `git reset -q --` 只清暂存区，不动工作树，重建成本同为一次 add。

本脚本实测该更正，并探测其未覆盖的一处延伸风险。

用法：python3 qc_MUL-216_补19reset破坏面.py
输出：03_审计/qc_MUL-216_补19reset破坏面.csv
"""
import csv
import os
import shutil
import subprocess
import tempfile

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_补19reset破坏面.csv')
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def run(cwd, *cmd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return r.stdout.strip(), r.returncode


tmp = tempfile.mkdtemp(prefix='ru19_')
try:
    run(tmp, 'git', 'init', '-q')
    run(tmp, 'git', 'config', 'user.email', 't@t')
    run(tmp, 'git', 'config', 'user.name', 't')
    open(os.path.join(tmp, 'mod.md'), 'w').write('ORIGINAL')
    run(tmp, 'git', 'add', '.')
    run(tmp, 'git', 'commit', '-qm', 'init')

    # A. 已修改文件被 reset 后，工作树内容是否保留
    open(os.path.join(tmp, 'mod.md'), 'w').write('MODIFIED CONTENT')
    run(tmp, 'git', 'add', 'mod.md')
    rec('reset 前暂存区', 'mod.md', run(tmp, 'git', 'diff', '--cached', '--name-only')[0])
    run(tmp, 'git', 'reset', '-q', '--')
    rec('reset 后暂存区', '', run(tmp, 'git', 'diff', '--cached', '--name-only')[0])
    rec('reset 后工作树内容（关键）', 'MODIFIED CONTENT',
        open(os.path.join(tmp, 'mod.md')).read(),
        '内容完整保留 → 其「不动工作树」的更正成立，本席原判夸大')
    rec('reset 后 git status 显示未暂存', 'M mod.md',
        run(tmp, 'git', 'status', '--short')[0])

    # B. 他席若直接 git commit（未重新 add）
    out, rc = run(tmp, 'git', 'commit', '-m', 'his')
    rec('未重新 add 直接 commit 的结果', '失败并提示',
        '失败并提示' if rc != 0 else '意外成功',
        '报 "no changes added to commit"，非静默吞掉——失败可见')

    # C. 延伸边界：若其改用 git commit -a
    open(os.path.join(tmp, 'a.md'), 'w').write('v1')
    open(os.path.join(tmp, 'b.md'), 'w').write('v1')
    run(tmp, 'git', 'add', '.')
    run(tmp, 'git', 'commit', '-qm', 'base2')
    open(os.path.join(tmp, 'a.md'), 'w').write('v2')
    open(os.path.join(tmp, 'b.md'), 'w').write('v2')
    run(tmp, 'git', 'add', 'a.md')          # 只 add a
    run(tmp, 'git', 'reset', '-q', '--')     # 被清
    run(tmp, 'git', 'commit', '-qam', 'his2')  # 改用 -a
    got = sorted(x for x in run(tmp, 'git', 'show', '--name-only', '--format=', 'HEAD')[0]
                 .split('\n') if x.strip())
    rec('reset 后改用 git commit -a 的提交范围', ['a.md', 'b.md'], got,
        '延伸边界：-a 会提交工作树全部修改，含其原本只想留着的 b.md'
        '——非内容丢失，而是提交范围失控')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:40]:<42} 期望={r['期望']!r} 实测={r['实测']!r}")
