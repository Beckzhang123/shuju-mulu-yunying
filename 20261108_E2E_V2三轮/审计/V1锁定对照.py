#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""V1 对照锁定快照（E11 防卫，catalog-lead 2026-11-08）
背景：并行 V1 链（R2-S6）在工作树原地改动 V1 R2 产物（未提交），物理文件已非 PASS 态。
本脚本把 V1 三轮产物按**提交态 blob**（git show <commit>:<path>）导出到 V2 任务夹
`输入/V1锁定对照/`，并生成 md5 清单。此后 V2 各站对照一律读锁定副本，不读工作树。
用法：python3 V1锁定对照.py [--verify]
"""
import subprocess, hashlib, sys, csv, io
from pathlib import Path

REPO = Path('/home/knodo/catalog-workspace')
TASK = REPO / '20261108_E2E_V2三轮'
OUT = TASK / '输入/V1锁定对照'
MAN = TASK / '输入/V1锁定对照_md5清单.csv'
V1 = '20261107_E2E三轮测试/产物'

def git(*a):
    r = subprocess.run(['git', '-C', str(REPO), '-c', 'core.quotepath=false', *a],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'git {" ".join(a)} failed: {r.stderr.strip()}')
    return r.stdout

def md5(b):
    return hashlib.md5(b).hexdigest()

if '--verify' in sys.argv:
    bad = 0
    for row in csv.DictReader(open(MAN, encoding='utf-8-sig')):
        p = REPO / row['锁定副本路径']
        got = md5(p.read_bytes()) if p.exists() else 'MISSING'
        if got != row['md5']:
            print(f'DRIFT {row["锁定副本路径"]} {got} != {row["md5"]}'); bad += 1
    print(f'校验完成：{bad} 处漂移')
    sys.exit(1 if bad else 0)

# 取 V1 三批在「最后一次提交」时的 blob（=V1 PASS 态）
rows = []
for rnd in ('R1', 'R2', 'R3'):
    listing = git('ls-tree', '-r', '--name-only', 'HEAD', f'{V1}/{rnd}/')
    for path in listing.splitlines():
        commit = git('log', '-1', '--format=%h', '--', path).strip()
        blob = subprocess.run(['git', '-C', str(REPO), 'show', f'{commit}:{path}'],
                              capture_output=True).stdout
        dst = OUT / rnd / Path(path).name
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(blob)
        rows.append([rnd, path, commit, md5(blob), str(dst.relative_to(REPO))])

with open(MAN, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['轮', 'V1提交态路径', '提交', 'md5', '锁定副本路径'])
    w.writerows(rows)

print(f'锁定 {len(rows)} 件 V1 提交态产物 → {OUT.relative_to(REPO)}')
for rnd in ('R1', 'R2', 'R3'):
    print(' ', rnd, sum(1 for r in rows if r[0] == rnd), '件')
