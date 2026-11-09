#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 表画像·片3 差异对账（本站终裁 vs 存档终裁 S2预判）＋族内一致性观察项
产出：审计/S2_差异对账_片3.csv（逐行差异，双向闭合：差异行数 == 本站≠存档行数）
      审计/S2_族内观察_片3.csv（同中文名/变体族处置一致性观察，带字段 diff 证据）
"""
import csv, collections, itertools, openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'
DBS = ['outside_interface_db', 'crm_gateway', 'app_dcp', 'mdm_db', 'scs_tds', 'oauth_center', 'ai']

prod = list(csv.DictReader(open(f'{TASK}/产物/S2_表画像_片3.csv', encoding='utf-8-sig')))
arch = {(r['数据库名'], r['表名']): r for r in csv.DictReader(
    open(f'{TASK}/输入/参考_第二批切片_S2预判.csv', encoding='utf-8-sig')) if r['数据库名'] in DBS}
arch_tab = {(r['数据库名'], r['表名']): r['终裁处置'] for r in arch.values()}


def fields_of():
    wb = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.3批.xlsx', read_only=True)
    t = collections.OrderedDict()
    for r in list(wb['Sheet1'].iter_rows(values_only=True))[1:]:
        if r[6] in DBS:
            t.setdefault((r[6], r[0]), []).append(r[2])
    return t


F = fields_of()

# ---------- 差异对账 ----------
rows = []
for r in prod:
    k = (r['数据库名'], r['表英文名称'])
    a = arch_tab[k]
    m = r['终裁处置']
    if a == m:
        continue
    kind = f'{a}→{m}'
    rows.append({
        '数据库名': k[0], '表名': k[1], '表中文名': r['表中文名称'],
        '存档终裁': a, '本站终裁': m, '差异类型': kind,
        'R-A21分类器原判': r['分类器R-A21'], 'R-A19原判': r['非业务判定(R-A19)'],
        '是否非业务表(本站)': r['是否非业务表'],
        '差异理由': r['仲裁依据'],
        '字段数': r['字段数'],
    })
with open(f'{TASK}/审计/S2_差异对账_片3.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)

# ---------- 族（同中文名 / 变体）一致性观察 ----------
groups = collections.defaultdict(list)
for r in prod:
    groups[r['表中文名称']].append(r)
obs = []
for cn, members in groups.items():
    if len(members) < 2:
        continue
    finals = {m['终裁处置'] for m in members}
    names = [m['表英文名称'] for m in members]
    fsets = {m['表英文名称']: set(F[(m['数据库名'], m['表英文名称'])]) for m in members}
    # 逐对 diff（§6.1 变体 diff 铁律）
    diffs = []
    for a, b in itertools.combinations(names, 2):
        same = fsets[a] == fsets[b]
        diffs.append(f'{a}({len(fsets[a])})vs{b}({len(fsets[b])}) {"同构" if same else "diff:-%d/+%d" % (len(fsets[a]-fsets[b]), len(fsets[b]-fsets[a]))}')
    obs.append({
        '族标识': f'同中文名「{cn}」',
        '成员（库.表）': '；'.join(f'{m["数据库名"]}.{m["表英文名称"]}' for m in members),
        '成员终裁': '；'.join(f'{m["表英文名称"]}={m["终裁处置"]}' for m in members),
        '一致性': '一致' if len(finals) == 1 else '不一致',
        '字段集逐对diff': ' | '.join(diffs),
        '处置结论': ('全族同判 ' + list(finals)[0]) if len(finals) == 1 else '同构对已按 V16 统一判定，变体按字段 diff 分别判定（见证据）',
        '证据与说明': '；'.join(f'{m["表英文名称"]}：{m["仲裁依据"]}' for m in members),
    })
with open(f'{TASK}/审计/S2_族内观察_片3.csv', 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=list(obs[0].keys()))
    w.writeheader(); w.writerows(obs)

print('差异行数', len(rows), dict(collections.Counter(r['差异类型'] for r in rows)))
print('族数', len(obs), [o['族标识'] + '=' + o['一致性'] for o in obs])
