#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-211 Q4 独立定性：_SUBTREE_KNOWN_DRIFT 白名单是否承重。
用交付脚本自身的口径函数（不改脚本），对 A22 全部判据面行算 claimed / real(按名去重) /
real_path(路径感知)，并统计白名单元组的命中次数。
"""
import csv, os, re, sys, importlib.util

WS = '/tmp/qc211/snap/20261109_第2.2批_跨域挂载'
spec = importlib.util.spec_from_file_location('s3', os.path.join(WS, '审计/S3_执行脚本.py'))
m = importlib.util.module_from_spec(spec)
sys.argv = ['x']
spec.loader.exec_module(m)

objs, ents, rows, s2, evm, s0m, s1f, af = m.build()
out_rows = list(csv.DictReader(open(os.path.join(WS, '产物/S3_L4归属候选.csv'), encoding='utf-8-sig')))
s5 = list(csv.DictReader(open(os.path.join(WS, '产物/S3_转S5终裁清单.csv'), encoding='utf-8-sig')))

PAT = re.compile(r'①本L3子树\s*(?:（.*?）\s*)?(?:(\d+)\s*个在册\s*L4|在册\s*L4\s*(\d+)\s*个)')
WL = m._SUBTREE_KNOWN_DRIFT
print('白名单内容 =', WL)
print('白名单条目数 =', len(WL))

hits = []          # 白名单实际被查询命中
rows_info = []     # (src, 序号, 表, claimed, real_name, real_path)
for x in out_rows:
    if x['通道'] != 'T5新建L4候选':
        continue
    mt = PAT.search(x.get('证据指针', '') or '')
    if not mt:
        continue
    claimed = int(mt.group(1) or mt.group(2))
    L1, L2, L3 = x['本表所属L1'], x['本表所属L2'], x['614锚点L3'].split('/')[-1]
    real = m._subtree_dedup(ents, L1, L3)
    rp = m.subtree_l4_registered(ents, L1, L2, L3)
    if claimed != real and (x['表英文名称'], claimed, real) in WL:
        hits.append(('T5', x['序号'], x['表英文名称'], claimed, real))
    rows_info.append(('T5', x['序号'], x['表英文名称'], claimed, real, rp))

for x in s5:
    mt = PAT.search(x.get('全部证据留痕', '') or '')
    if not mt:
        continue
    claimed = int(mt.group(1) or mt.group(2))
    L1, L3 = x['本表所属L1'], x['614锚点L3'].split('/')[-1]
    real = m._subtree_dedup(ents, L1, L3)
    if claimed != real and (x['表英文名称'], claimed, real) in WL:
        hits.append(('S5', x['序号'], x['表英文名称'], claimed, real))

print('\n=== 白名单在 A22 判据面上的实际命中次数 = %d ===' % len(hits), hits)

print('\n=== 全部已声明行：claimed vs 按名去重(real) vs 路径感知(real_path) ===')
diff_name = [r for r in rows_info if r[3] != r[4]]
diff_path = [r for r in rows_info if r[3] != r[5]]
print('已声明行数 =', len(rows_info))
print('claimed != real(按名去重) 行数 =', len(diff_name), diff_name)
print('claimed != real_path(路径感知) 行数 =', len(diff_path))
for r in diff_path:
    print('   ', r)

print('\n=== 行 63 biz_project_oaprocess_main 明细 ===')
for r in rows_info:
    if r[2] == 'biz_project_oaprocess_main':
        print('   claimed=%d real(名)=%d real_path=%d' % (r[3], r[4], r[5]))

# 全目录层面：ents 全局按名去重丢了多少实体
print('\n=== 全局按名去重 vs 路径感知 的全目录差 ===')
import collections, openpyxl
ws = openpyxl.load_workbook('/tmp/qc211/snap/04_知识/平台四目录/业务目录.xlsx',
                            read_only=True).worksheets[0]
it = ws.iter_rows(values_only=True); hdr = list(next(it)); ix = {h: i for i, h in enumerate(hdr)}
np = 0; names = collections.defaultdict(set)
for row in it:
    e = row[ix['*逻辑实体名称']]; p = row[ix['*所属目录']] or ''
    if not e: continue
    segs = [s for s in p.split('/') if s][1:]
    if len(segs) < 3: continue
    np += 1; names[str(e)].add('/'.join(segs))
print('(名,路径) 实体总数 =', np, '／按名去重后 =', len(names), '／差 =', np - len(names))
