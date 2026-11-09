#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""片1 同族一致性核对（站内要求 4 / F6）：同名跨库族处置类应一致；不一致行进观察项并给库差异证据。
同构口径按 skill §2.4 逐对：同名组内任两成员英文名字段集相等即为同构对，同构对处置类必须一致。"""
import json, csv
from collections import defaultdict
from itertools import combinations

BASE = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载'
tabs = json.load(open(f'{BASE}/审计/S2片1_备料.json', encoding='utf-8'))
rows = list(csv.DictReader(open(f'{BASE}/产物/S2_表画像_片1.csv', encoding='utf-8-sig')))
by = {(r['数据库名'], r['表英文名称']): r for r in rows}
flds = {(t['db'], t['table']): set(f[0] for f in t['fields']) for t in tabs}

groups = defaultdict(list)
for t in tabs: groups[t['table']].append(t['db'])
multi = {k: v for k, v in groups.items() if len(v) > 1}

out = []
for name, dbs in sorted(multi.items()):
    members = sorted(dbs)
    # 逐对同构
    pairs = []
    for a, b in combinations(members, 2):
        fa, fb = flds[(a, name)], flds[(b, name)]
        pairs.append((a, b, '同构' if fa == fb else f'异构（差 {len(fa ^ fb)} 列）'))
    disps = {d: by[(d, name)]['处置类(R-A21)'] for d in members}
    bi = {d: by[(d, name)]['所属BI业务项'] for d in members}
    nonb = {d: by[(d, name)]['是否非业务表'] for d in members}
    uniq_disp = sorted(set(disps.values()))
    uniq_bi = sorted(set(bi.values()))
    # 同构对处置类一致性判定
    viol = []
    for a, b, kind in pairs:
        if kind == '同构' and disps[a] != disps[b]:
            viol.append(f'{a}↔{b} 同构但处置 {disps[a]}≠{disps[b]}')
        if kind == '同构' and nonb[a] != nonb[b]:
            viol.append(f'{a}↔{b} 同构但非业务判定 {nonb[a]}≠{nonb[b]}')
        if kind == '同构' and bi[a] != bi[b]:
            viol.append(f'{a}↔{b} 同构但 BI 根名 {bi[a]}≠{bi[b]}')
    out.append({
      '表名': name, '涉及库数': len(members), '涉及库': '；'.join(members),
      '同构对判定': '；'.join(f'{a}↔{b}:{k}' for a, b, k in pairs),
      '处置类': '；'.join(f'{d}={disps[d]}' for d in members),
      '处置类是否全一致': '是' if len(uniq_disp) == 1 else '否',
      'BI根名是否全一致': '是' if len(uniq_bi) == 1 else '否',
      '非业务判定全一致': '是' if len(set(nonb.values())) == 1 else '否',
      '同构对违例': '；'.join(viol) if viol else '无',
      '观察项': '一致' if not viol and len(uniq_disp) == 1 else '需登记',
    })

fp = f'{BASE}/审计/S2_族一致性_片1.csv'
with open(fp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()), quoting=csv.QUOTE_ALL)
    w.writeheader(); w.writerows(out)
print(f'跨库同名族 {len(out)} 组 → {fp}')
for o in out:
    print(f"  {o['表名']:32s} 库={o['涉及库数']} 处置={o['处置类']:60s} 全一致={o['处置类是否全一致']} 违例={o['同构对违例'][:60]}")
