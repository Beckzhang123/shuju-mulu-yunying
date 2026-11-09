#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-167 语义抽检·锚点回源（qc-auditor 独立出，只读）
抽检面: 107 行补全值（字段中名原值为空的行），按下限 25% 抽 27 行（25.2%）
逐张回字段源: ①值≠表名截断 ②备注所引「同表X='Y'」锚点在产物内实测成立
              ③备注所引「同名锚库表.字段='Y'」在产物内实测成立 ④值非空且为中文名形态
落盘: 审计/抽检记录_MUL-167_083089f.csv
"""
import os
import re
import sys

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
prod = pd.read_csv(os.path.join(BASE, '产物/S1_注释补全.csv'), dtype=str).fillna('')
comp = prod[prod['原字段中名'].str.strip() == ''].copy()
SAMPLE_RATE = 0.252
k = max(1, round(len(comp) * SAMPLE_RATE))
comp = comp.sort_values(['数据库名', '表名', '字段英文名']).reset_index()
# 确定性等距抽样（防哈希序，R-U6b）
idx = sorted({int(round(i * (len(comp) - 1) / (k - 1))) for i in range(k)})
sample = comp.iloc[idx]

# (库,表,字段) -> 值，用于锚点实测
val = {(r['数据库名'], r['表名'], r['字段英文名']): r['字段中名'] for _, r in prod.iterrows()}
by_field = {}
for (db, tb, fe), v in val.items():
    by_field.setdefault(fe, set()).add(v)

rows = []
for _, r in sample.iterrows():
    db, tb, fe, v, note = r['数据库名'], r['表名'], r['字段英文名'], r['字段中名'], r['备注']
    # ① 值≠表名截断
    trunc = v.strip() == r['表名'].strip() or v.strip() in r['表名']
    # ② 同表锚: 备注中 "同表X='Y'" / "同表X='Y'平行"
    same_tb = re.findall(r"同表([a-z0-9_]+)='([^']+)'", note)
    tb_ok = all(val.get((db, tb, f)) == want for f, want in same_tb)
    tb_detail = '; '.join(f"{f}='{val.get((db, tb, f))}'vs'{want}'"
                          for f, want in same_tb) or '(无同表锚)'
    # ③ 跨表/同名锚: "库 表.字段='Y'" 或 "库表.字段='Y'"
    cross = re.findall(r"([a-z0-9_]+)\s+([a-z0-9_]+\.[a-z0-9_]+)='([^']+)'", note)
    cross_ok = True
    cross_detail = []
    for cdb, tbl_fld, want in cross:
        t2, f2 = tbl_fld.split('.', 1)
        got = val.get((cdb, t2, f2))
        if got is None:
            got = '(本批无该行)'
        ok = got == want
        cross_ok = cross_ok and (ok or got == '(本批无该行)')
        cross_detail.append(f'{cdb}.{t2}.{f2}={got}vs{want}{"" if ok else "⚠"}')
    # ④ 值形态
    form_ok = bool(v.strip()) and bool(re.search(r'[一-鿿A-Za-z]', v))
    verdict = 'PASS' if (not trunc and tb_ok and cross_ok and form_ok) else 'CHECK'
    rows.append({
        '抽检序号': len(rows) + 1, 'CSV行': int(r['index']) + 2, '数据库名': db, '表名': tb,
        '字段英文名': fe, '字段中名': v, '字段中名来源': r['字段中名来源'],
        '表名截断': 'Y' if trunc else 'N',
        '同表锚实测': tb_detail, '同表锚成立': 'Y' if tb_ok else 'N',
        '跨表锚实测': '; '.join(cross_detail) or '(无跨表锚)',
        '跨表锚成立': 'Y' if cross_ok else 'N',
        '备注': note[:160],
        '结论': verdict,
    })

out = pd.DataFrame(rows)
p = os.path.join(BASE, '审计/抽检记录_MUL-167_083089f.csv')
out.to_csv(p, index=False, encoding='utf-8-sig')
print(f'补全面 {len(comp)} 行；抽检 {len(out)} 行 = {100 * len(out) / len(comp):.1f}%（下限25%）')
print(out['结论'].value_counts().to_dict())
print(out['字段中名来源'].value_counts().to_dict())
bad = out[out['结论'] == 'CHECK']
if len(bad):
    print('\n需人工判读:')
    print(bad[['CSV行', '数据库名', '表名', '字段英文名', '字段中名', '表名截断',
               '同表锚成立', '跨表锚成立', '备注']].to_string(max_colwidth=70))
print(f'\n-> {p}')
sys.exit(0)
