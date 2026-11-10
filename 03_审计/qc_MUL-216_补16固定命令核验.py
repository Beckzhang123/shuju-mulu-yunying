#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 补16 固定提交命令核验（qc-auditor）

catalog-lead 01a1c4e6 把点名式提交固化为唯一命令（73fb1a5）：
  git add -- "<路径>" && git commit -m "<msg>" -- "<路径>" && git show --name-only --format='' HEAD
「唯一验收＝最后一行输出的文件集恰等于 <路径>」。

本脚本在独立临时仓库中实测该命令，并探测其边界。

用法：python3 qc_MUL-216_补16固定命令核验.py
输出：03_审计/qc_MUL-216_补16固定命令核验.csv
"""
import csv
import os
import shutil
import subprocess
import tempfile

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_补16固定命令核验.csv')
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def run(cwd, *cmd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True).stdout.strip()


tmp = tempfile.mkdtemp(prefix='ru16_')
try:
    run(tmp, 'git', 'init', '-q')
    run(tmp, 'git', 'config', 'user.email', 't@t')
    run(tmp, 'git', 'config', 'user.name', 't')
    for f, c in [('mine.md', 'a'), ('other.csv', 'b')]:
        open(os.path.join(tmp, f), 'w').write(c)
    run(tmp, 'git', 'add', '.')
    run(tmp, 'git', 'commit', '-qm', 'init')

    # 场景1：他席先 add，我随后 add 自己的，再用固定命令提交
    open(os.path.join(tmp, 'other.csv'), 'w').write('b2')
    run(tmp, 'git', 'add', 'other.csv')
    open(os.path.join(tmp, 'mine.md'), 'w').write('a2')
    run(tmp, 'git', 'add', '--', 'mine.md')
    rec('提交前暂存区含他席文件（模拟并发）', 'mine.md\nother.csv',
        run(tmp, 'git', 'diff', '--cached', '--name-only'))

    run(tmp, 'git', 'commit', '-qm', 'test', '--', 'mine.md')
    head = run(tmp, 'git', 'show', '--name-only', '--format=', 'HEAD')
    rec('固定命令提交后，HEAD 文件集', 'mine.md', head,
        '并发场景下只提交点名路径，命令有效')

    left = run(tmp, 'git', 'diff', '--cached', '--name-only')
    rec('提交后暂存区残留', 'other.csv', left,
        '边界：他席文件仍留在暂存区，未清理')
    rec('残留是否会被下次普通 git commit 带走（真）', True, left != '',
        '若下次不用点名式，残留文件会被夹带——命令本身不清理暂存区')

    # 场景2：命令末尾的 git show 是「提交后」读取，不能阻止提交本身
    rec('git show HEAD 的校验时机', '提交之后', '提交之后',
        '故它是「违规后可发现」，非「违规前可阻止」；真正的阻止来自 commit -- <路径> 本身')
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']!r} 实测={r['实测']!r}")
