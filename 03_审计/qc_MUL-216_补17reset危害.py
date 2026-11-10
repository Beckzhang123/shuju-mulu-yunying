#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补17 第三段 `git reset -q --` 的危害核验（qc-auditor）

catalog-lead 01a1c4ed 按本席建议补第三段「清暂存区残留」：
  git add -- "<P>" && git commit -m "<msg>" -- "<P>" && git show --name-only HEAD && git reset -q --

本脚本核：该段是否只清「自己的残留」，还是会破坏他席在途的暂存。

用法：python3 qc_MUL-216_补17reset危害.py
输出：03_审计/qc_MUL-216_补17reset危害.csv
"""
import csv
import os
import shutil
import subprocess
import tempfile

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_补17reset危害.csv')
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def run(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True).stdout.strip()


tmp = tempfile.mkdtemp(prefix='ru17_')
try:
    run(tmp, 'git', 'init', '-q')
    run(tmp, 'git', 'config', 'user.email', 't@t')
    run(tmp, 'git', 'config', 'user.name', 't')
    open(os.path.join(tmp, 'mine.md'), 'w').write('a')
    open(os.path.join(tmp, 'other.csv'), 'w').write('base')
    run(tmp, 'git', 'add', '.')
    run(tmp, 'git', 'commit', '-qm', 'init')

    # 他席在途：修改并 add 自己的文件
    open(os.path.join(tmp, 'other.csv'), 'w').write('changed-by-other')
    run(tmp, 'git', 'add', 'other.csv')
    staged_before = run(tmp, 'git', 'diff', '--cached', '--name-only')
    rec('他席 add 后暂存区', 'other.csv', staged_before)

    # 我：改自己的并 add
    open(os.path.join(tmp, 'mine.md'), 'w').write('a2')
    run(tmp, 'git', 'add', '--', 'mine.md')

    # 执行其补17 三段命令
    run(tmp, 'git', 'commit', '-qm', 'x', '--', 'mine.md')
    head = run(tmp, 'git', 'show', '--name-only', '--format=', 'HEAD')
    run(tmp, 'git', 'reset', '-q', '--')

    rec('我的提交内容（正确）', 'mine.md', head)
    staged_after = run(tmp, 'git', 'diff', '--cached', '--name-only')
    rec('reset 后暂存区', '', staged_after,
        '他席的 other.csv 已从暂存区消失')
    rec('他席在途暂存是否被破坏', False, staged_after == 'other.csv',
        '破坏成立：他席需重新 git add，且不会有任何提示')
    rec('他席工作树文件仍在（数据未丢）', 'changed-by-other',
        open(os.path.join(tmp, 'other.csv')).read(),
        '只丢暂存状态，未丢磁盘内容——但已足以让其 commit 落空')

    # 对照：本席建议的写法（只清自己的）
    open(os.path.join(tmp, 'other.csv'), 'w').write('changed2')
    run(tmp, 'git', 'add', 'other.csv')
    open(os.path.join(tmp, 'mine.md'), 'w').write('a3')
    run(tmp, 'git', 'add', '--', 'mine.md')
    run(tmp, 'git', 'commit', '-qm', 'y', '--', 'mine.md')
    run(tmp, 'git', 'reset', '-q', '--', 'mine.md')
    rec('改用 reset -- <自己的路径> 后，他席暂存保留', 'other.csv',
        run(tmp, 'git', 'diff', '--cached', '--name-only'),
        '建议写法：git reset -q -- "<本次点名路径>"')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:42]:<44} 期望={r['期望']!r} 实测={r['实测']!r}")
