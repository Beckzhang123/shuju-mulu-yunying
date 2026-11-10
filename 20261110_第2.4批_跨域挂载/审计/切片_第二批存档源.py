#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""切片_第二批存档源.py（第2.4批）——按 (库名,表名) 精确切出本批表的存档参考件。

性质：零判定机械切片（行过滤，零转换、零改写）；QC 可按本脚本独立复跑。
沿革：逐字沿用 2.3 批同名脚本（commit 0dcfcaa·台前直执留痕），仅改任务夹与输入件名。
用法：python3 "20261110_第2.4批_跨域挂载/审计/切片_第二批存档源.py"

去重口径（沿用 68cff1b / 0dcfcaa 先例）：同一 (库,表,字段) 多数据源重复时取首见；
空字段名行（表级占位行）不入字段切片；再按本批输入实际字段键收口，保证行数对得上。
"""
import csv, json, hashlib, os

REPO = '/home/knodo/catalog-workspace'
BATCH_DIR = os.path.join(REPO, '20261110_第2.4批_跨域挂载')
SRC_S1 = f'{REPO}/20261109_第二批元数据剖析/产物/S1_注释补全.csv'
SRC_S2 = f'{REPO}/20261109_第二批元数据剖析/产物/S2_表画像_终裁.csv'
SRC_S0 = f'{REPO}/20261109_第二批元数据剖析/产物/S0_表清单.csv'
DETAIL = os.path.join(BATCH_DIR, '审计/批次范围_表级明细.json')
SRC_XLSX = os.path.join(BATCH_DIR, '输入/需要挂载的表20261109_第2.4批.xlsx')

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

keys = set()
for k in json.load(open(DETAIL)):
    db, tab = k.split('.', 1)
    keys.add((db, tab))

def input_field_keys(xlsx):
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    rows = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
    return {(r[6], r[0], r[2]) for r in rows if any(r)}

def slice_by_table(src, out, dedupe=False, field_keys=None):
    n = 0
    seen = set()
    with open(src, encoding='utf-8-sig') as f, open(out, 'w', newline='', encoding='utf-8-sig') as w:
        r = csv.reader(f); wr = csv.writer(w)
        hdr = next(r); wr.writerow(hdr)
        i_db, i_tab = hdr.index('数据库名'), hdr.index('表名')
        i_fld = hdr.index('字段英文名') if dedupe and '字段英文名' in hdr else None
        for row in r:
            if (row[i_db], row[i_tab]) not in keys:
                continue
            if dedupe:
                if not (row[i_fld] or '').strip():
                    continue
                dk = (row[i_db], row[i_tab], row[i_fld])
                if dk in seen:
                    continue
                if field_keys is not None and dk not in field_keys:
                    continue
                seen.add(dk)
            wr.writerow(row); n += 1
    return n

FK = input_field_keys(SRC_XLSX)

out_s1 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S1存档.csv')
out_s2 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S2预判.csv')
out_s0 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S0表级.csv')

n1 = slice_by_table(SRC_S1, out_s1, dedupe=True, field_keys=FK)
n2 = slice_by_table(SRC_S2, out_s2)
n0 = slice_by_table(SRC_S0, out_s0)

print(f'batch={BATCH_DIR}')
print(f'表全集={len(keys)}｜输入字段键={len(FK)}')
print(f'S1存档切片 行={n1} md5={md5(out_s1)[:8]} -> {out_s1}')
print(f'S2预判切片 行={n2} md5={md5(out_s2)[:8]} -> {out_s2}')
print(f'S0表级切片 行={n0} md5={md5(out_s0)[:8]} -> {out_s0}')
print(f'源 md5: S1={md5(SRC_S1)[:8]} S2终裁={md5(SRC_S2)[:8]} S0={md5(SRC_S0)[:8]}（抽取时点 2026-11-10）')
