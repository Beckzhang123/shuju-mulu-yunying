#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-211 独立复算（不 import 交付脚本的任何函数）——QC 自写。
① E2 列 33 行复算：两种口径（按 (名,路径) 元组 / 按名去重）
② 业务目录直方：L4 名跨路径重名数
"""
import csv, collections, os, sys
import openpyxl

REPO = '/tmp/qc211b'
WS = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
CAT = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')

# ---------- 独立读目录 ----------
wb = openpyxl.load_workbook(CAT, read_only=True)
ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True)
hdr = list(next(it))
ix = {h: i for i, h in enumerate(hdr)}

by_path = collections.defaultdict(set)   # (L1,L3) -> {(entity, full_path)}
by_name = collections.defaultdict(set)   # (L1,L3) -> {entity}
name_paths = collections.defaultdict(set)  # entity -> {full_path}  (全目录)
all_paths_of_L3 = collections.defaultdict(set)
nrow = 0
for row in it:
    e = row[ix['*逻辑实体名称']]
    p = row[ix['*所属目录']] or ''
    if not e:
        continue
    nrow += 1
    segs = [s for s in p.split('/') if s][1:]  # 去掉「业务数据目录」
    if len(segs) < 3:
        continue
    L1, L3 = segs[0], segs[-1]
    full = '/'.join(segs)
    by_path[(L1, L3)].add((str(e), full))
    by_name[(L1, L3)].add(str(e))
    name_paths[str(e)].add(full)

print('目录行数(有实体名) =', nrow)
print('(L1,L3) 组合数 =', len(by_path))
dup_names = {k: v for k, v in name_paths.items() if len(v) > 1}
print('跨 >1 条完整路径的 L4 名数 =', len(dup_names))
print('其中跨 >2 路径的 =', sum(1 for v in dup_names.values() if len(v) > 2))

# ---------- 复算 E2 ----------
s5 = list(csv.DictReader(open(os.path.join(WS, '产物/S3_转S5终裁清单.csv'),
                             encoding='utf-8-sig')))
bad_path, bad_name = [], []
col = 'E2-①级子树在册L4数'
for r in s5:
    L1 = r['本表所属L1'].strip()
    L3 = r['614锚点L3'].strip().split('/')[-1]
    claimed = str(r[col]).strip()
    v_path = len(by_path.get((L1, L3), ()))
    v_name = len(by_name.get((L1, L3), ()))
    if str(v_path) != claimed:
        bad_path.append((r['序号'], r['表英文名称'], claimed, v_path))
    if str(v_name) != claimed:
        bad_name.append((r['序号'], r['表英文名称'], claimed, v_name))
print('\n=== E2 复算（%d 行）===' % len(s5))
print('按 (名,路径) 口径不符行数 =', len(bad_path), bad_path[:5])
print('按名去重口径不符行数   =', len(bad_name), bad_name[:5])
print('两种口径本身不一致的 (L1,L3) 组合 =',
      sorted(k for k in set(by_path) | set(by_name)
             if len(by_path.get(k, ())) != len(by_name.get(k, ())))[:10])

# 交付席声明的五张薄表真值
print('\n五张薄表 E2 核对：')
for r in s5:
    if r['表英文名称'] in ('sys_region_department', 'tbl_lemai_detail_task_label',
                          'tbl_lemai_history_point_data', 'nc_org_orgs', 'org_organ_region'):
        L1 = r['本表所属L1'].strip(); L3 = r['614锚点L3'].strip().split('/')[-1]
        print('  %-32s claimed=%-4s path=%-4d name=%-4d  (L1,L3)=%s/%s' % (
            r['表英文名称'], r[col], len(by_path.get((L1, L3), ())),
            len(by_name.get((L1, L3), ())), L1, L3))

# ---------- 序号 63 的 扣款单明细 ----------
print('\n扣款单明细 所在路径：')
for p in sorted(name_paths.get('扣款单明细', ())):
    print('  ', p)
