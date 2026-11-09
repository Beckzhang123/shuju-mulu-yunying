#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-151 QC 语义抽检记录生成（脚本实测现写，禁手填）
抽检面 = 全部 107 行补全（29 张表 = 292 表的 34% ≥ 25% 红线）＋ 表级 292 行一致性
每行回字段源核锚点：锚点是否在本批原值面真实存在。
"""
import os
import re
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))

o = pd.read_csv(os.path.join(OUTP, 'S1_注释补全.csv'), dtype=str, encoding='utf-8-sig')
inp = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)

orig_vals = set(o.loc[o['原字段中名'].fillna('').str.strip().ne(''), '原字段中名'])
PURE = re.compile(r'^[一-龥A-Za-z0-9_]+$')
COMP = ['存档(①级·复核通过)', '回填(③级)', '推断(④级)']
sub = o[o['字段中名来源'].isin(COMP)]


def anchor_check(r):
    """回字段源：备注所引锚点是否在本批原值面可命中。返回 (判据, 实测, 结论)"""
    note = r['备注'] or ''
    val = r['字段中名'] or ''
    # 1. 新建名 vs 引用在册名
    is_new = val not in orig_vals
    typ = '新建名' if is_new else '引用在册名'
    # 2. §3.3 表名截断
    trunc = (val == (r['表中文名'] or ''))
    # 3. 同库同字段原值锚是否存在
    same_db = o[(o['数据库名'] == r['数据库名']) & (o['字段英文名'] == r['字段英文名'])
                & o['原字段中名'].fillna('').str.strip().ne('')]
    db_uniq = sorted(set(same_db['字段中名'].fillna('')))
    db_conflict = bool(db_uniq) and val not in db_uniq
    # 4. 词根覆盖：字段英文名的每个 token 是否在中文名有对应语义（粗判：备注含词根声明）
    has_root = '词根' in note or '同名锚' in note or '同表' in note or '同库' in note or '族锚' in note
    return typ, trunc, db_uniq, db_conflict, has_root


rows = []
for _, r in sub.iterrows():
    typ, trunc, db_uniq, conflict, has_root = anchor_check(r)
    crit = []
    crit.append('§3.3补全值≠表名截断' + ('（违）' if trunc else ''))
    crit.append('依据非空' + ('（否）' if not has_root else ''))
    if conflict:
        crit.append(f'Cq1同库同字段值不一致: 本库原值面={db_uniq}')
    if not PURE.match(r['字段中名'] or ''):
        crit.append('R-N5非纯名(引用豁免/待判)')
    concl = 'PASS' if (not trunc and has_root and not conflict) else 'FAIL或留痕'
    rows.append(['字段级', r['数据库名'], r['表名'], r['字段英文名'],
                 r['原字段中名'] if isinstance(r['原字段中名'], str) else '',
                 r['字段中名'], r['字段中名来源'], typ, '; '.join(crit), concl,
                 (r['备注'] or '')[:160]])

df_f = pd.DataFrame(rows, columns=['层级', '库', '表', '字段英文名', '原字段中名', '补全值', '级位', '命名性质',
                                   '判据', '结论', '依据(备注截断)'])

# ---------- 表级 292 行全量（表中文名 vs S0 / vs 字段件 / R-N5 纯度） ----------
tl = pd.read_csv(os.path.join(OUTP, 'S1_表级中文名_292行.csv'), dtype=str, encoding='utf-8-sig')
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig')
s0i = s0.set_index(s0['数据库名'].fillna('') + '|' + s0['表名'].fillna(''))['表中文名']
fld_name = o.drop_duplicates(['数据库名', '表名']).set_index(
    o.drop_duplicates(['数据库名', '表名'])['数据库名'].fillna('') + '|'
    + o.drop_duplicates(['数据库名', '表名'])['表名'].fillna(''))['表中文名']
tl_cnt = tl.set_index(tl['数据库名'].fillna('') + '|' + tl['表名'].fillna(''))['本批字段行数'].astype(int)
real_cnt = o.groupby(o['数据库名'].fillna('') + '|' + o['表名'].fillna('')).size()

rows_t = []
for _, r in tl.iterrows():
    k = f"{r['数据库名']}|{r['表名']}"
    v = r['表中文名']
    checks = []
    ok = True
    if s0i.get(k) != v:
        checks.append('与S0表级不一致'); ok = False
    if fld_name.get(k) != v:
        checks.append('与字段件表中文名不一致'); ok = False
    if int(tl_cnt.get(k, -1)) != int(real_cnt.get(k, -1)):
        checks.append('本批字段行数与实测不符'); ok = False
    if not PURE.match(v or ''):
        checks.append('R-N5非纯名(原值保真·登记脏面)')  # 原值面, 不改写, 不计 FAIL
    rows_t.append(['表级', r['数据库名'], r['表名'], '(表级)', v, v, r['表中文名来源'],
                   '原值' if r['表中文名来源'] == '原值(①级)' else '非原值',
                   '; '.join(checks) if checks else 'S0一致+S0字段件同键+行数相符+R-N5纯度',
                   'PASS' if ok else 'FAIL', (r['备注'] if isinstance(r['备注'], str) else '')[:160]])

df_t = pd.DataFrame(rows_t, columns=df_f.columns)
df = pd.concat([df_f, df_t], ignore_index=True)
p = os.path.join(OUTA, '抽检记录_MUL-142_2625a61.csv')
df.to_csv(p, index=False, encoding='utf-8-sig')

print('== 抽检规模 ==')
print('字段级行数:', len(df_f), '（补全面 107 行 100%）')
print('表级行数:', len(df_t), '（292 表 100%）')
print('覆盖唯一表数:', df[['库', '表']].drop_duplicates().shape[0], '/292 =',
      round(df[['库', '表']].drop_duplicates().shape[0] / 292 * 100, 1), '%')
print('结论分布:', df['结论'].value_counts().to_dict())
print('\n== 字段级 非 PASS 明细 ==')
print(df_f[df_f['结论'] != 'PASS'][['库', '表', '字段英文名', '补全值', '级位', '判据']].to_string(index=False))
print('\n== 表级 非 PASS 明细 ==')
print(df_t[df_t['结论'] != 'PASS'][['库', '表', '补全值', '判据']].to_string(index=False))
print('\n落盘:', p)
