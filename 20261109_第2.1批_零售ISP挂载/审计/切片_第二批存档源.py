#!/usr/bin/env python3
# 切片_第二批存档源.py —— 从未提交的「第二批元数据剖析」产物中按 (库名,表名) 精确切出本批表的存档参考件
# 性质：零判定机械切片（行过滤，零转换）；QC 可按本脚本独立复跑
# 用法：python3 切片_第二批存档源.py <任务夹路径>
import csv, json, hashlib, sys, os

BATCH_DIR = sys.argv[1] if len(sys.argv) > 1 else '.'
REPO = '/home/knodo/catalog-workspace'
SRC_S1 = f'{REPO}/20261109_第二批元数据剖析/产物/S1_注释补全.csv'
SRC_S2 = f'{REPO}/20261109_第二批元数据剖析/产物/S2_表画像_终裁.csv'
DETAIL = os.path.join(BATCH_DIR, '审计/批次范围_表级明细.json')

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

# 本批表全集（审计/批次范围_表级明细.json 键 = "库.表"，与 d38fd66/b87db4b 前置件同源）
keys = set()
for k in json.load(open(DETAIL)):
    db, tab = k.split('.', 1)
    keys.add((db, tab))

out_s1 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S1存档.csv')
out_s2 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S2预判.csv')

n1 = 0
with open(SRC_S1, encoding='utf-8-sig') as f, open(out_s1, 'w', newline='', encoding='utf-8-sig') as w:
    r = csv.reader(f); wr = csv.writer(w)
    hdr = next(r); wr.writerow(hdr)
    i_db, i_tab = hdr.index('数据库名'), hdr.index('表名')
    for row in r:
        if (row[i_db], row[i_tab]) in keys:
            wr.writerow(row); n1 += 1

n2 = 0
with open(SRC_S2, encoding='utf-8-sig') as f, open(out_s2, 'w', newline='', encoding='utf-8-sig') as w:
    r = csv.reader(f); wr = csv.writer(w)
    hdr = next(r); wr.writerow(hdr)
    i_db, i_tab = hdr.index('数据库名'), hdr.index('表名')
    for row in r:
        if (row[i_db], row[i_tab]) in keys:
            wr.writerow(row); n2 += 1

print(f'batch={BATCH_DIR}')
print(f'表全集={len(keys)}')
print(f'S1存档切片 行={n1} -> {out_s1} md5={md5(out_s1)[:8]}')
print(f'S2预判切片 行={n2} -> {out_s2} md5={md5(out_s2)[:8]}')
print(f'源文件 md5: S1={md5(SRC_S1)[:8]} S2终裁={md5(SRC_S2)[:8]}（源=未提交第二批产物，抽取时点 2026-11-09 18:1x）')
