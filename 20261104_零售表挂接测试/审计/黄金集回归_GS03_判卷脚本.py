# -*- coding: utf-8 -*-
"""GS-03 判卷：回归产物 vs 黄金集标准产物@967bcf9 逐格 diff"""
import hashlib, pandas as pd

GOLD = '/home/knodo/catalog-workspace/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv'
NEW  = 'gs03/回归产物_环节2_注释补全_零售.csv'

def load(p):
    with open(p, 'rb') as f:
        raw = f.read()
    df = pd.read_csv(p, dtype=str, keep_default_na=False, encoding='utf-8-sig')
    return df, hashlib.md5(raw).hexdigest()

g, gmd5 = load(GOLD)
n, nmd5 = load(NEW)
print(f'golden md5={gmd5}  rows={len(g)} cols={len(g.columns)}')
print(f'reg    md5={nmd5}  rows={len(n)} cols={len(n.columns)}')
assert list(g.columns) == list(n.columns), '列序不一致'
assert len(g) == len(n) == 165, '行数对账失败'
KEY = ['表名', '数据源名称', '数据库名', '字段英文名']
# A2 顺序对位：身份列逐行须一致（行序对位）
for c in KEY:
    assert (g[c] == n[c]).all(), f'身份列 {c} 行序错位'

total_cells = 0
diff_cells = 0
col_diff = {}
row_diff = 0
diff_rows_detail = []
for i in range(165):
    row_has_diff = False
    for c in g.columns:
        total_cells += 1
        gv, nv = g.iat[i, g.columns.get_loc(c)], n.iat[i, n.columns.get_loc(c)]
        if gv != nv:
            diff_cells += 1
            col_diff[c] = col_diff.get(c, 0) + 1
            row_has_diff = True
    if row_has_diff:
        r = g.iloc[i]
        diff_rows_detail.append((i, r['表名'], r['字段英文名'], r['数据库名'], r['字段中名来源']))

print(f'\n总格数={total_cells} 差异格数={diff_cells} 逐格差异率={diff_cells/total_cells:.4%}')
print(f'差异行数={len(diff_rows_detail)} 行级差异率={len(diff_rows_detail)/165:.4%}')
if col_diff:
    print('\n差异列分布：')
    for c, k in sorted(col_diff.items(), key=lambda x: -x[1]):
        print(f'  {c}: {k}')
    print('\n差异行明细 (行号/表.字段 [库] 来源)：')
    for i, t, f, db, s in diff_rows_detail:
        print(f'  #{i} {t}.{f} [{db}] {s}')
else:
    print('\n== 逐格 diff = 0：回归产物与黄金集标准产物完全一致 ==')

# 来源分布一致性
print('\n字段中名来源分布（golden vs reg）：')
gg, nn = g['字段中名来源'].value_counts(), n['字段中名来源'].value_counts()
for k in sorted(set(gg.index) | set(nn.index)):
    a, b = gg.get(k, 0), nn.get(k, 0)
    flag = 'OK' if a == b else '!! 不一致'
    print(f'  {k}: golden={a} reg={b} {flag}')
assert (gg.sort_index() == nn.sort_index()).all(), '来源分布不一致'
print('\n来源分布一致 PASS')

# ========== 补充断言（A3/A10/A4） ==========
# -*- coding: utf-8 -*-
"""GS-03 补充显式断言（A3 三来源零空 / A10 待人工值空 / A4 原值保真抽查含空白归一口径）"""
import pandas as pd
src = pd.read_excel('/home/knodo/catalog-workspace/20261104_零售表挂接测试/输入/零售域_待补全.xlsx')
new = pd.read_csv('gs03/回归产物_环节2_注释补全_零售.csv', dtype=str, keep_default_na=False, encoding='utf-8-sig')

for c in ['表中文名来源', '字段中名来源', '数据源名称来源']:
    empty = (new[c] == '').sum()
    assert empty == 0, f'{c} 存在空来源 {empty} 行'
print('A3 三来源列零空值 PASS（165×3 全非空）')

man = new[new['字段中名来源'] == '待人工']
assert (man['字段中名'] == '').all(), '待人工行存在编造值'
print(f'A10 待人工 {len(man)} 行值全空（无编造）PASS')

# A4 原值保真：产物"原字段中名"列须逐字符等于输入"字段中名"（缺失记空串）；补全行不得篡改原空
filled = 0
for i in range(165):
    s, o = src.iat[i, src.columns.get_loc('字段中名')], new.iat[i, new.columns.get_loc('原字段中名')]
    sv = s if isinstance(s, str) else ''
    assert o == sv, f'#{i} 原字段中名失真: {o!r} != {sv!r}'
    if isinstance(s, str) and s.strip() != '':
        filled += 1
print(f'A4 原值保真逐字符 PASS（补全前有值 {filled} 行=审计口径46）')

# 空白归一口径声明数据：state/category 含尾随换行的原值行数
ws = [i for i in range(165) if isinstance(src.iat[i, src.columns.get_loc('字段中名')], str) and src.iat[i, src.columns.get_loc('字段中名')] != src.iat[i, src.columns.get_loc('字段中名')].strip()]
print(f'源值含首尾空白(保真保留)行={len(ws)}（对账基准侧已剥离，本run逐字符保真）')
