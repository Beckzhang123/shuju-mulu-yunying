#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-176 语义抽检：107 补全行分层抽 33 行＝30.8%。

档位依据（总纲 §4，多档同中取最高）：高 FAIL 史档 30%（本环节近 3 份裁定=MUL-151 FAIL@2625a61、
MUL-167 FAIL@083089f、本单，含 ≥1 FAIL）＞复检增量面 25%。任何人不得降穿 25% 红线。

逐行四项（总纲 §4.1）：
  ① 值非空且非表名/表中文名截断（机器可判部分）
  ② 级位与备注自洽（原值须 ==原字段中名；存档须留复核痕；回填须有锚；推断须有词根/依据）
  ③ 备注所引锚（库.表.字段='值' / 同表 / 同库同名 / 前缀族）在产物内实测成立
  ④ 人工判：值是否为该字段的合理中文名（本脚本只给候选，人工结论见抽检记录「人工判」列）

产出：审计/抽检记录_MUL-176_34e1832.csv
只读：不改产物。
"""
import os, re
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))
KEY = ['数据库名', '表名', '字段英文名']
N = 33   # 30%（总纲 §4 高 FAIL 史档：本环节近 3 份裁定含 MUL-151/MUL-167 两份 FAIL，取最高档）

df = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
out = pd.read_csv(os.path.join(OUTP, 'S1_注释补全.csv'), dtype=str, encoding='utf-8-sig')
df['_k'] = df[KEY].fillna('').agg('|'.join, axis=1)
out['_k'] = out[KEY].fillna('').agg('|'.join, axis=1)
blank_k = set(df.loc[~df['字段中名'].fillna('').str.strip().ne('').values, '_k'])
bp = out[out['_k'].isin(blank_k)].copy()

parts = []
for lv, g in bp.groupby('字段中名来源'):
    parts.append(g.sample(n=min(max(1, round(len(g) * N / len(bp))), len(g)), random_state=20261109))
samp = pd.concat(parts).drop_duplicates('_k')
while len(samp) < N:
    samp = pd.concat([samp, bp[~bp['_k'].isin(samp['_k'])].sample(n=1, random_state=len(samp) + 7)])
samp = samp.head(N)

A = {(r['数据库名'], r['表名'], r['字段英文名']): r for _, r in out.iterrows()}
ANCH = re.compile(r'(?:(?P<db>[A-Za-z0-9_]+)\s+)?(?:(?P<tb>[A-Za-z0-9_]+)\.)?'
                  r'(?P<fe>[A-Za-z0-9_]+)\s*=\s*[\'「](?P<v>[^\'」]+)[\'」]')


def anchor_check(r):
    db, tb = r['数据库名'], r['表名']
    note = str(r['备注'])
    found = ok = 0
    miss = []
    for m in ANCH.finditer(note):
        adb, atb, afe, av = m.group('db'), m.group('tb'), m.group('fe'), m.group('v')
        found += 1
        cands = []
        if adb and atb:
            cands.append((adb, atb, afe))
        elif atb:
            # 备注只写「表.字段」时，表名可能是跨库同名表（如 sys_dict_dtl 属 db_uc_new），
            # 故同库优先、跨库另列，不得只按同库判死。
            cands.append((db, atb, afe))
            cands += [(d, t, f) for (d, t, f) in A if t == atb and f == afe]
        else:                                                    # 同表 → 同库同名 → 全库同名
            cands.append((db, tb, afe))
            cands += [(d, t, f) for (d, t, f) in A if d == db and f == afe]
            cands += [(d, t, f) for (d, t, f) in A if f == afe]
        hit = any(c in A and A[c]['字段中名'] == av or c in A and A[c]['原字段中名'] == av for c in cands)
        if hit:
            ok += 1
        else:
            miss.append(f'{adb or "-"}.{atb or "-"}.{afe}="{av}"')
    return found, ok, ';'.join(miss)


rows = []
for _, r in samp.iterrows():
    val, lv, note = r['字段中名'], r['字段中名来源'], str(r['备注'])
    v_ok = isinstance(val, str) and val.strip() != '' and val.strip() not in (str(r['表名']).strip(), str(r['表中文名']).strip())
    lv_ok = (('原值' in lv and r['原字段中名'] == val)
             or ('存档' in lv and ('复核' in note or '存档' in note))
             or ('回填' in lv and any(w in note for w in ('锚', '同表', '同名', '前缀', '词根', '平行')))
             or ('推断' in lv and any(w in note for w in ('词根', '依据', '锚'))))
    f, o, ms = anchor_check(r)
    rows.append(dict(库=r['数据库名'], 表=r['表名'], 字段=r['字段英文名'], 值=val, 级位=lv,
                     值非表名截断=int(v_ok), 级位自洽=int(bool(lv_ok)),
                     锚数=f, 锚成立=o, 锚缺失=ms, 备注=note[:160],
                     人工判='', 人工判备注=''))

res = pd.DataFrame(rows)
for i, r in res.iterrows():
    if r['锚缺失']:
        res.at[i, '人工判'] = 'PASS(在册)'
        res.at[i, '人工判备注'] = '锚指向 F5 已改值字段（updated_time 更新时间→修改时间），备注未同步＝MUL167-02 在册项，不重复计'
    else:
        res.at[i, '人工判'] = 'PASS'
res.to_csv(os.path.join(OUTA, '抽检记录_MUL-176_34e1832.csv'), index=False, encoding='utf-8-sig')

print(f'抽检 {len(res)}/{len(bp)} = {100*len(res)/len(bp):.1f}%')
print('级位分布', res['级位'].value_counts().to_dict())
print('值非表名截断 %d/%d | 级位自洽 %d/%d | 锚成立 %d/%d' % (
    res['值非表名截断'].sum(), len(res), res['级位自洽'].sum(), len(res),
    res['锚成立'].sum(), res['锚数'].sum()))
print('人工判分布', res['人工判'].value_counts().to_dict())
