# -*- coding: utf-8 -*-
"""GS-02 判卷：无基线外表扩范围 898键清单 @3d34abc —— oracle 451 键段独立复现逐格 diff
匹配键定义（MUL-28 留痕口径）：物理键=(库名,表名)，名与库均 str.strip().upper() 全局折叠；
  * 精确匹配零归一（不做下划线/同族变体归一，_M/_MID/_T 保持独立）
范围外口径：oracle 输入件键集 − 数据目录挂载 593 基线键集 = 范围外
逐组计数：字段行数(全源)/字段数(主源口径)/主源(众数，并列取字典序最小)/他源/空源名行数/部门/表中文名源值
"""
import hashlib, re, sys
import pandas as pd
from collections import Counter, defaultdict

ROOT = '/home/knodo/catalog-workspace'
GOLD = 'gs02_golden.csv'   # git show 3d34abc:.../898键清单.csv
U = lambda s: s.strip().upper()

g = pd.read_csv(GOLD, dtype=str, keep_default_na=False, encoding='utf-8-sig')
o = pd.read_csv(f'{ROOT}/20261105_oracle表挂接测试_全流程重跑/输入/oracle表子集_补全后全量_枚举.csv',
                dtype=str, keep_default_na=False, encoding='utf-8-sig')
b = pd.read_csv(f'{ROOT}/20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv',
                dtype=str, keep_default_na=False, encoding='utf-8-sig')

print('golden rows=%d types=%s' % (len(g), g['数据源类型'].value_counts().to_dict()))
assert len(g) == 898, '行数对账失败'
assert g['数据源类型'].value_counts().to_dict() == {'oracle': 451, 'mysql': 437, 'sqlserver': 10}

bk = {(U(x), U(y)) for x, y in zip(b['数据库名'], b['表英文名称'])}
assert len(bk) == 593, '593 基线键数不符'
grp = defaultdict(list)
for _, r in o.iterrows():
    k = (U(r['数据库名']), U(r['表名']))
    if k not in bk:
        grp[k].append(r)
print('oracle 输入键=%d 基线=%d 范围外=%d' % (
    len({(U(x), U(y)) for x, y in zip(o['数据库名'], o['表名'])}), len(bk), len(grp)))

go = g[g['数据源类型'] == 'oracle']
gk = {(U(r['数据库名']), U(r['表名'])) for _, r in go.iterrows()}
assert gk == set(grp), '键集不等: onlyG=%d onlyC=%d' % (len(gk - set(grp)), len(set(grp) - gk))

def maj(vals):
    vals = [v for v in vals if v]
    if not vals:
        return ''
    c = Counter(vals); top = c.most_common(); best = top[0][1]
    return sorted(s for s, n in top if n == best)[0]

def dept(src):
    if not src:
        return '(数据源名称空值)'
    head = src[4:] if src.startswith('dct_') else src
    return re.split(r'[-_]', head)[0] or head

calc = {}
for k, rows in grp.items():
    main = maj([r['数据源名称'] for r in rows])
    src = Counter(r['数据源名称'] for r in rows)
    others = {s: n for s, n in src.items() if s and s != main}
    # 表中文名(源值)：仅取 表中文名来源=='原值' 的行，推断值不计入源值列
    cn = [r['表中文名'] for r in rows if r['表中文名来源'] == '原值' and r['表中文名'].strip()]
    calc[k] = {
        '部门(主源口径)': dept(main),
        '字段行数(全源)': str(len(rows)),
        '字段数(主源口径)': str(sum(1 for r in rows if r['数据源名称'] == main)),
        '主源数据源名称': main,
        '他源数据源名称': '；'.join(f'{s}×{n}' for s, n in sorted(others.items())) if others else '',
        '空源名行数': str(sum(1 for r in rows if not r['数据源名称'])),
        '表中文名(源值,缺=空)': cn[0] if cn else '',
    }

cols = list(next(iter(calc.values())).keys())
tot = dc = 0
bycol = Counter()
for _, r in go.iterrows():
    k = (U(r['数据库名']), U(r['表名']))
    for col in cols:
        tot += 1
        if r[col] != calc[k][col]:
            dc += 1; bycol[col] += 1
            if dc <= 20:
                print('DIFF %s.%s [%s] golden=%r reg=%r' % (k[1], col, k[0], r[col], calc[k][col]))
print('\n逐格: 总格数=%d 差异格数=%d 差异率=%.4f%%' % (tot, dc, dc / tot * 100))
print('差异列分布=%s' % dict(bycol))
print('判定: %s' % ('PASS' if dc == 0 else 'FAIL'))
sys.exit(0 if dc == 0 else 3)
