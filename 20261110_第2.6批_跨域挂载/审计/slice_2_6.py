#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""slice_2_6.py（第2.6批·跨域挂载：商品/电商/零售系统部）——按 (库名,表名) 精确切出本批表的第二批存档参考件。

性质：零判定机械切片（行过滤，零转换、零改写）；QC 可按本脚本独立复跑。
沿革：逐字沿用 2.5 批 slice_2_5.py（沿革链 68cff1b → 0dcfcaa → 2.4 批 → 2.5 批 → 本批），
     仅改任务夹/输入件名，并按本批任务指令保留三件事：
     ① 键集优先取 审计/批次范围_表级明细.json（另一代理产物，dict 键或 list 元素皆可），
       文件未生成时自行读 xlsx 取 (数据库名,表名) 去重集合（不必等它）；
     ② 全部键组件 strip 后比较；本批先探存档键形态——精确 strip 已 434/434 全命中、
       小写归一零增益（存档对该 34 库本就按小写原形态存），故用精确 strip 切片，
       归一探测数仍打印留痕，若增益>0 会告警提示需改归一匹配；
     ③ 打印逐库命中分解与 S1 三段漏斗（键命中→去重→输入键收口）。

去重口径（沿用 68cff1b / 0dcfcaa / 2.4 / 2.5 先例）：同一 (库,表,字段) 多数据源重复时取首见；
空字段名行（表级占位行）不入字段切片；再按本批输入实际字段键收口，保证行数对得上。
用法：python3 "/home/knodo/catalog-workspace/20261110_第2.6批_跨域挂载/审计/slice_2_6.py"
"""
import csv, json, hashlib, os, collections

REPO = '/home/knodo/catalog-workspace'
BATCH_DIR = os.path.join(REPO, '20261110_第2.6批_跨域挂载')
SRC_S1 = f'{REPO}/20261109_第二批元数据剖析/产物/S1_注释补全.csv'
SRC_S2 = f'{REPO}/20261109_第二批元数据剖析/产物/S2_表画像_终裁.csv'  # 终裁版优先
SRC_S0 = f'{REPO}/20261109_第二批元数据剖析/产物/S0_表清单.csv'
DETAIL = os.path.join(BATCH_DIR, '审计/批次范围_表级明细.json')
SRC_XLSX_CANDIDATES = [
    os.path.join(BATCH_DIR, '输入/需要挂载的表20261109_第2.6批.xlsx'),   # 若已随夹
    '/workspace/需要挂载的表20261109（第2.6批）.xlsx',                     # 源位置兜底
]

def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def find_xlsx():
    for p in SRC_XLSX_CANDIDATES:
        if os.path.exists(p):
            return p
    raise FileNotFoundError(SRC_XLSX_CANDIDATES)

def keys_from_xlsx(xlsx):
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    rows = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
    pairs = {(str(r[6]).strip(), str(r[0]).strip()) for r in rows if any(r)}
    fields = {(str(r[6]).strip(), str(r[0]).strip(), str(r[2]).strip())
              for r in rows if r[2] is not None and str(r[2]).strip()}
    return pairs, fields

# ── 本批 (库,表) 键集：json 优先，未生成则 xlsx 自取 ─────────────────────────
SRC_XLSX = find_xlsx()
if os.path.exists(DETAIL):
    detail = json.load(open(DETAIL))
    items = detail.keys() if isinstance(detail, dict) else detail
    keys = set()
    for k in items:
        db, tab = str(k).split('.', 1)
        keys.add((db.strip(), tab.strip()))
    keys_src = f'json:{DETAIL}'
else:
    keys, _ = keys_from_xlsx(SRC_XLSX)
    keys_src = f'xlsx:{SRC_XLSX}'

_, FK_ALL = keys_from_xlsx(SRC_XLSX)
FK = {k for k in FK_ALL if (k[0], k[1]) in keys}  # 输入字段键收口到本批表

# ── 键形态探测：精确 strip vs 小写归一（对 S0 键全集，三产物键全集同源） ──────
keys_lo = {(d.lower(), t.lower()) for d, t in keys}
with open(SRC_S0, encoding='utf-8-sig') as f:
    r = csv.reader(f); hdr0 = next(r)
    i_db0, i_tab0 = hdr0.index('数据库名'), hdr0.index('表名')
    arch = set(); arch_lo = set()
    for row in r:
        arch.add((row[i_db0].strip(), row[i_tab0].strip()))
        arch_lo.add((row[i_db0].strip().lower(), row[i_tab0].strip().lower()))
exact_hits = len(keys & arch)
norm_hits = len(keys_lo & arch_lo)
norm_gain = norm_hits - exact_hits
print(f'键形态探测：精确strip命中 {exact_hits}/{len(keys)}｜小写归一命中 {norm_hits}/{len(keys)}｜归一增益 {norm_gain}'
      + ('（增益>0！本脚本仍按精确strip切片，需人工改归一匹配后重跑）' if norm_gain > 0 else '（零增益，用精确strip）'))

def slice_by_table(src, out, dedupe=False, field_keys=None):
    """行过滤切片。返回 (写出行数, 命中键集, 漏斗计数器)。"""
    n = 0
    seen = set()
    hit_keys = set()
    funnel = collections.Counter()
    with open(src, encoding='utf-8-sig') as f, open(out, 'w', newline='', encoding='utf-8-sig') as w:
        r = csv.reader(f); wr = csv.writer(w)
        hdr = next(r); wr.writerow(hdr)
        i_db, i_tab = hdr.index('数据库名'), hdr.index('表名')
        i_fld = hdr.index('字段英文名') if dedupe and '字段英文名' in hdr else None
        for row in r:
            k = (row[i_db].strip(), row[i_tab].strip())
            if k not in keys:
                continue
            funnel['键命中行'] += 1
            hit_keys.add(k)
            if dedupe:
                if not (row[i_fld] or '').strip():
                    funnel['空字段名行(弃)'] += 1
                    continue
                dk = (row[i_db].strip(), row[i_tab].strip(), row[i_fld].strip())
                if dk in seen:
                    funnel['(库,表,字段)重复(弃)'] += 1
                    continue
                if field_keys is not None and dk not in field_keys:
                    funnel['输入键收口外(弃)'] += 1
                    continue
                seen.add(dk)
            wr.writerow(row); n += 1
    return n, hit_keys, funnel

out_s1 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S1存档.csv')
out_s2 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S2预判.csv')
out_s0 = os.path.join(BATCH_DIR, '输入/参考_第二批切片_S0表级.csv')

n1, hit1, f1 = slice_by_table(SRC_S1, out_s1, dedupe=True, field_keys=FK)
n2, hit2, f2 = slice_by_table(SRC_S2, out_s2)
n0, hit0, f0 = slice_by_table(SRC_S0, out_s0)

print(f'batch={BATCH_DIR}')
print(f'键集来源={keys_src}｜表全集={len(keys)}｜xlsx输入字段键(本批表内)={len(FK)}')
print(f'覆盖：S0表级命中表 {len(hit0)}/{len(keys)}（未命中 {len(keys)-len(hit0)}）')
print(f'      S1存档命中表 {len(hit1)}/{len(keys)}（未命中 {len(keys)-len(hit1)}）')
print(f'      S2终裁命中表 {len(hit2)}/{len(keys)}（未命中 {len(keys)-len(hit2)}）')
print(f'S1漏斗：{dict(f1)}')
per_db = collections.Counter(db for db, _ in keys)
hit_db = collections.Counter(db for db, _ in hit0)
miss_db = {db: n - hit_db.get(db, 0) for db, n in sorted(per_db.items()) if n - hit_db.get(db, 0) > 0}
print('逐库命中：' + '；'.join(f'{db} {hit_db.get(db,0)}/{n}' for db, n in sorted(per_db.items())))
print('未命中库级分布：' + (str(miss_db) if miss_db else '无（全命中）'))
print(f'S1存档切片 行={n1} md5={md5(out_s1)[:8]} -> {out_s1}')
print(f'S2预判切片 行={n2} md5={md5(out_s2)[:8]} -> {out_s2}')
print(f'S0表级切片 行={n0} md5={md5(out_s0)[:8]} -> {out_s0}')
print(f'源 md5: S1={md5(SRC_S1)[:8]} S2终裁={md5(SRC_S2)[:8]} S0={md5(SRC_S0)[:8]}（抽取时点 2026-11-10）')
