#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-153 B 语义抽检留证件落盘（30% 档·按库分层·固定种子可复跑）
用法: python3 复算_MUL-153_抽检落盘.py <snapshot_root> --out <csv>
"""
import csv, os, re, sys, random

ROOT = sys.argv[1]
OUT = sys.argv[sys.argv.index('--out') + 1]
T = '20261109_第2.2批_跨域挂载'
NEW = os.path.join(ROOT, os.environ.get('QC_NEW_BASE','x4bc7af0'), T)
RATE = 0.30

def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

d = load(os.path.join(NEW, '产物/S1_注释补全.csv'))
sl = load(os.path.join(NEW, '输入/参考_第二批切片_S1字段中名.csv'))
ar = load(os.path.join(NEW, '输入/参考_第二批切片_S1存档.csv'))
slk = {(r['数据库名'], r['表名'], r['字段英文名']): r['字段中名_二批存档'] for r in sl}
ark = {(r['数据库名'], r['表名'], r['字段英文名']): r['字段中名补全'] for r in ar if r['字段英文名'].strip()}

random.seed(20261109)
by_db = {}
for r in d:
    by_db.setdefault(r['数据库名'], []).append(r)
sample = []
for db in sorted(by_db):
    rows = by_db[db]
    k = max(1, round(len(rows) * RATE))
    sample += random.sample(rows, k)

DUP = re.compile(r'期期|年年|月月|日日')
ENUM = re.compile(r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$')

out = []
for i, r in enumerate(sample, 1):
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    truth = slk[k] if r['字段中名来源'] == '存档(①级)' else ark[k]
    issues = []
    if r['字段中名'] != truth:
        issues.append('回源不一致')
    if r['字段中名'].strip() == r['表中文名'].strip() and r['表中文名'].strip():
        issues.append('表名充字段名')
    v = r['字段中名'].strip()
    if not re.search(r'[一-龥]', v):
        issues.append('无中文')
    if len(v) == 1:
        issues.append('单字可疑')
    suspect = 'Y' if (DUP.search(v) or ENUM.search(v)) else 'N'
    marked = 'Y' if '源注释可疑' in r['备注'] else 'N'
    if suspect == 'Y' and marked != 'Y':
        issues.append('可疑未留痕')
    out.append([i, r['数据库名'], r['表名'], r['表中文名'], r['字段英文名'], r['字段中名'],
                r['字段中名来源'], truth, '可疑' if suspect == 'Y' else '',
                '已留痕' if marked == 'Y' else '', 'PASS' if not issues else 'FAIL',
                ';'.join(issues)])

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['序号', '数据库名', '表名', '表中文名', '字段英文名', '字段中名', '来源级位',
                '源侧值(切片/存档)', '可疑探形', '备注留痕', '结论', '问题'])
    w.writerows(out)

fails = [r for r in out if r[10] == 'FAIL']
n_tab = len({(r[1], r[2]) for r in out})
print(f'抽检 {len(out)}/{len(d)} 行 = {len(out)/len(d):.1%}；表 {n_tab}/'
      f'{len({(r["数据库名"], r["表名"]) for r in d})}；FAIL={len(fails)}')
print('落盘:', OUT)
