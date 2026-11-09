#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-184 · 语义深检抽检记录（qc-auditor）
抽检率档位：高 FAIL 史 30%（本环节近 3 份裁定 MUL-151 / MUL-167 / MUL-176 全 FAIL，总纲 §4 取最高档），
107 空白行 × 30% → 33 行 = 30.8%，分层按级位加权（存档①6 / 回填③16 / 推断④11）。

判据口径（三条均可失败，口径即列名）：
  B1 值形态：非空 ∧ 不等于库名 ∧ 不等于表名（防「表名/库名截断」冒充补全值）。
             注：纯 ASCII 缩写在册名（如 id→«ID»）是合法在册形式，不判违例。
  B2 级位自洽：存档①备注须含「复核通过」；回填③须给出锚类型词；推断④须给出「词根/词素」或证伪依据。
  B3 锚可验（只核**存在性**，不核等值——备注里「族一致/平行/惯例」明确表示同族而非同值）：
       a 强锚 `字段='值'`  → 产物中该 (字段,值) 必须存在，任一缺失即 FAIL
       b 弱锚 `表名.字段`   → 产物中该 (表,字段) 行必须存在，任一缺失即 FAIL
       c 无显式锚（纯词根分解 / 概述式「同库同名锚」）→ 记「留痕」，不判 PASS 不判 FAIL
另附事实列「同库同字段原值面分布」，供人工复核该值是否偏离同库主流（不自动判 FAIL，见裁定正文）。
用法: python3 qc抽检_MUL-184_2f9167b.py --dir 20261109_第2.3批_跨域挂载
"""
import argparse, os, re, sys
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--dir', required=True)
args = ap.parse_args()
B = os.path.abspath(args.dir)

o = pd.read_csv(os.path.join(B, '产物', 'S1_注释补全.csv'), dtype=str, encoding='utf-8-sig').fillna('')
inp = pd.read_excel(os.path.join(B, '输入', '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
blank = inp['字段中名'].fillna('').str.strip().eq('')
new = o.loc[blank.values, ['数据库名', '表名', '字段英文名', '字段中名', '字段中名来源', '备注']].copy()

target = {'存档(①级·复核通过)': 6, '回填(③级)': 16, '推断(④级)': 11}
picks = []
for lv, n in target.items():
    sub = new[new['字段中名来源'] == lv]
    picks.append(sub.sample(min(n, len(sub)), random_state=20261109))
s = pd.concat(picks).sort_values(['数据库名', '表名', '字段英文名']).reset_index(drop=True)

rows = []
for _, r in s.iterrows():
    db, tb, fe, v, lv, note = (r['数据库名'], r['表名'], r['字段英文名'],
                               r['字段中名'], r['字段中名来源'], r['备注'])
    vs = v.strip()

    # B1
    b1 = bool(vs) and vs not in (tb, db)

    # B2
    if lv.startswith('存档'):
        b2 = '复核通过' in note
    elif lv.startswith('回填'):
        b2 = any(k in note for k in ('同名锚', '同库', '同表', '存档原级', '前缀族', '近名锚', '族锚'))
    else:
        b2 = ('词根' in note) or ('词素' in note) or ('存档原级' in note)

    # B3 —— 强锚 (字段='值')
    fa = re.findall(r"(?:^|[^\w.])([A-Za-z_]\w*)\s*=\s*'([^']+)'", note)
    a_miss = [f'{f}={val}' for f, val in fa
              if len(o[(o['字段英文名'] == f) & (o['字段中名'] == val)]) == 0]
    # B3 —— 弱锚 (表名.字段)，排掉 db.table 之外的点号误匹配
    fb = [(t_, f_) for t_, f_ in re.findall(r"(?<![\w.])([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)", note)]
    b_miss = [f'{t_}.{f_}' for t_, f_ in fb
              if len(o[(o['表名'] == t_) & (o['字段英文名'] == f_)]) == 0]

    if fa or fb:
        b3 = not a_miss and not b_miss
        tag = f'强锚{len(fa)}缺{len(a_miss)}; 弱锚{len(fb)}缺{len(b_miss)}'
        if a_miss or b_miss:
            tag += ' → ' + ','.join((a_miss + b_miss)[:3])
    else:
        b3, tag = True, '无显式锚(词根/概述式)→留痕'

    # 事实列：同库同字段原值面分布
    dist = o[(o['数据库名'] == db) & (o['字段英文名'] == fe)
             & o['字段中名来源'].str.startswith('原值')]['字段中名'].value_counts().to_dict()
    rows.append([db, tb, fe, vs, lv, 'PASS' if b1 else 'FAIL', 'PASS' if b2 else 'FAIL',
                 'PASS' if b3 else 'FAIL', tag, str(dist), note[:110]])

df = pd.DataFrame(rows, columns=['数据库名', '表名', '字段英文名', '补全值', '级位',
                                 'B1值形态', 'B2级位自洽', 'B3锚可验', 'B3锚核口径',
                                 '同库同字段原值面分布', '备注摘要'])
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qc抽检_MUL-184_2f9167b.csv')
df.to_csv(dest, index=False, encoding='utf-8-sig')
bad = df[(df[['B1值形态', 'B2级位自洽', 'B3锚可验']] == 'FAIL').any(axis=1)]
print(df.to_string(index=False))
print(f'\n抽检 {len(df)}/107 = {100*len(df)/107:.1f}%  FAIL行={len(bad)}')
if len(bad):
    print(bad[['数据库名', '表名', '字段英文名', 'B1值形态', 'B2级位自洽', 'B3锚可验', 'B3锚核口径']].to_string(index=False))
print('落盘:', dest)
sys.exit(1 if len(bad) else 0)
