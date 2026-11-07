#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-111 E2E-V2 开台输入基线 setup（catalog-lead 2026-11-08）：
1) 建任务夹 20261108_E2E_V2三轮/{输入,产物,审计}/{R1,R2,R3}
2) 输入批清单：R1=V1 原批 56 表（未补样，直接复制）；R2/R3=MUL-111 任务书口径 15/8 表
   （=V1 补样前正本，自 git 347fe8d^ 提取；V1 终态 18/9 的 +3/+1 delta 行不入 V2 批）
3) 生成 V1 对照基线路径表（E11：V1 已 PASS 站产物只读对照；站映射为导航参考列）
4) 输入件 md5 留痕（评论锚点用）
"""
import subprocess, hashlib, shutil, csv, io, os
from pathlib import Path

REPO = Path('/home/knodo/catalog-workspace')
TASK = REPO / '20261108_E2E_V2三轮'
V1IN = REPO / '20261107_E2E三轮测试/输入'
V1PROD = REPO / '20261107_E2E三轮测试/产物'

def git(*args):
    return subprocess.run(['git', '-C', str(REPO), *args], capture_output=True, text=True).stdout.strip()

def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()[:8]

# 1) 目录
for r in ('R1', 'R2', 'R3'):
    (TASK / '产物' / r).mkdir(parents=True, exist_ok=True)
    (TASK / '审计' / r).mkdir(parents=True, exist_ok=True)
(TASK / '输入').mkdir(parents=True, exist_ok=True)

# 2) 批清单
# R1：V1 原批即 56 表（V1 未对 R1 补样），整件复制
shutil.copyfile(V1IN / 'R1_批清单.csv', TASK / '输入/R1_批清单.csv')
# R2/R3：MUL-111 口径 15/8 = 补样(347fe8d)前正本
for rnd, want in (('R2', 15), ('R3', 8)):
    raw = git('show', '347fe8d^:20261107_E2E三轮测试/输入/{}_批清单.csv'.format(rnd))
    rows = list(csv.reader(io.StringIO(raw)))
    assert len(rows) - 1 == want, f'{rnd} 原批应为 {want} 表，实测 {len(rows)-1}'
    with open(TASK / f'输入/{rnd}_批清单.csv', 'w', newline='', encoding='utf-8-sig') as f:
        csv.writer(f).writerows(rows)

# 3) V1 对照基线路径表
def station_of(name):
    if name.startswith('S12_'):
        return 'S1-2'
    if name.startswith('S34_'):
        return 'S3-4'
    if name.startswith('S5_'):
        return 'S5'
    if name.startswith('S6_'):
        return 'S6'
    return 'S0(域级档面)'

out = [['轮', 'V1产物文件(相对仓库根,只读)', '站映射(参考)', 'commit', 'md5前8']]
for rnd in ('R1', 'R2', 'R3'):
    d = V1PROD / rnd
    for p in sorted(d.iterdir()):
        rel = str(p.relative_to(REPO))
        c = git('log', '-1', '--format=%h', '--', rel)
        out.append([rnd, rel, station_of(p.name), c, md5(p)])
with open(TASK / '输入/V1对照基线路径表.csv', 'w', newline='', encoding='utf-8-sig') as f:
    csv.writer(f).writerows(out)

# 4) md5 汇总
for p in sorted((TASK / '输入').iterdir()):
    n = sum(1 for _ in open(p, encoding='utf-8-sig')) - 1
    print(f'{p.name}\t{n}行\tmd5={md5(p)}')
print('对照基线路径表条目数:', len(out) - 1)
