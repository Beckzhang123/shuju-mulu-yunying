#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-151 QC 独立复算（qc-auditor 自写，不引用执行席自证件结论）
裁定对象: 交付 commit 2625a61 / 输入基线 0dcfcaa
只读产物，不改任何产物文件。
"""
import hashlib, os, re, sys
from collections import Counter
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))
R = []  # (码, 判据, 实测, 期望, 结论)


def rec(code, crit, got, exp, ok):
    R.append([code, crit, got, exp, 'PASS' if ok else 'FAIL'])


def nb(v):
    return isinstance(v, str) and v.strip() != ''


out = pd.read_csv(os.path.join(OUTP, 'S1_注释补全.csv'), dtype=str, encoding='utf-8-sig')
tl = pd.read_csv(os.path.join(OUTP, 'S1_表级中文名_292行.csv'), dtype=str, encoding='utf-8-sig')
inp = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig')
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, encoding='utf-8-sig')
PURE = re.compile(r'^[一-龥A-Za-z0-9_]+$')
KEY = ['数据库名', '表名', '字段英文名']

# ---------- Mq1 行数对账 + 双向差集 ----------
def ktri(d):
    return list(zip(d['数据库名'].fillna(''), d['表名'].fillna(''), d['字段英文名'].fillna('')))

c_out, c_in = Counter(ktri(out)), Counter(ktri(inp))
rec('Mq1a', '产物行数==输入行数==3666',
    f'{len(out)}/{len(inp)}', '3666/3666', len(out) == len(inp) == 3666)
miss = c_in - c_out   # 输入有产物无
extra = c_out - c_in  # 产物有输入无
rec('Mq1b', '键多重集双向差集空(缺/多)',
    f'缺={sum(miss.values())} 多={sum(extra.values())}', '0/0',
    not miss and not extra)

u_out = out[['数据库名', '表名']].drop_duplicates().shape[0]
u_in = inp[['数据库名', '表名']].drop_duplicates().shape[0]
rec('Mq1c', '唯一表 产物==输入==表级附表==292',
    f'{u_out}/{u_in}/{len(tl)}', '292/292/292', u_out == u_in == len(tl) == 292)

tset_out = set(map(tuple, out[['数据库名', '表名']].drop_duplicates().values))
tset_tl = set(map(tuple, tl[['数据库名', '表名']].fillna('').values))
rec('Mq1d', '表级附表与字段件表键集合双向差集空',
    f'仅在字段={len(tset_out - tset_tl)} 仅在表级={len(tset_tl - tset_out)}', '0/0',
    tset_out == tset_tl)

# ---------- Mq2 零空值 + 待人工字面 ----------
REQ = ['表中文名', '字段中名', '数据源名称', '表中文名来源', '字段中名来源', '数据源名称来源']
blank_map = {c: int(out[c].fillna('').str.strip().eq('').sum()) for c in REQ}
tl_blank = {c: int(tl[c].fillna('').str.strip().eq('').sum()) for c in ['表中文名', '表中文名来源', '本批字段行数']}
rec('Mq2a', '六列空白==0(含三来源列)', str(blank_map), 'all 0',
    all(v == 0 for v in blank_map.values()))
rec('Mq2b', '表级附表必需列空白==0', str(tl_blank), 'all 0',
    all(v == 0 for v in tl_blank.values()))
alltxt = pd.concat([out.astype(str), tl.astype(str)]).apply(lambda s: s.str.cat(), axis=1)
hits = {w: int(sum(s.count(w) for s in alltxt)) for w in ['待人工', '待推断', '待补', 'TBD', 'TODO']}
rec('Mq2c', 'SP1硬门「待人工/待推断」字面==0', str(hits), 'all 0',
    all(v == 0 for v in hits.values()))

# ---------- Mq3 键唯一 ----------
kp = out['数据库名'].fillna('') + '|' + out['表名'].fillna('') + '|' + out['字段英文名'].fillna('')
rec('Mq3', '复合键重复组数==0',
    f'重复键组={int((kp.value_counts() > 1).sum())}; 唯一键={kp.nunique()}/{len(out)}',
    '0组; 3666/3666', (kp.value_counts() > 1).sum() == 0 and kp.nunique() == len(out) == 3666)

# ---------- Mq4 枚举受控 ----------
ENUM = {'原值(①级)', '存档(①级·复核通过)', '回填(③级)', '推断(④级)'}
vals3 = Counter()
for c in ['表中文名来源', '字段中名来源', '数据源名称来源']:
    vals3.update(out[c].fillna('').tolist())
off = {k: v for k, v in vals3.items() if k not in ENUM}
rec('Mq4a', '三来源列取值⊆封闭枚举集', f'越界值={off}; 域={sorted(vals3)}', '越界0', not off)
tl_enum_off = {k: v for k, v in Counter(tl['表中文名来源'].fillna('').tolist()).items() if k not in ENUM}
rec('Mq4b', '表级来源列⊆封闭枚举集', f'越界={tl_enum_off}', '越界0', not tl_enum_off)

# ---------- Mq5 引用完整 ----------
cnt = out.groupby(['数据库名', '表名']).size()
tl_cnt = tl.set_index(tl['数据库名'].fillna('') + '|' + tl['表名'].fillna(''))['本批字段行数'].astype(int)
cnt_idx = pd.Series(cnt.values, index=[f'{a}|{b}' for a, b in cnt.index])
diff = {k: (int(cnt_idx.get(k, -1)), int(v)) for k, v in tl_cnt.items() if int(cnt_idx.get(k, -1)) != int(v)}
rec('Mq5a', '逐表字段行数 表级==字段件实测', f'不符表数={len(diff)}; 合计={int(sum(tl_cnt))}', '0; 3666',
    not diff and int(sum(tl_cnt)) == 3666)
name_map = out.drop_duplicates(['数据库名', '表名']).set_index(
    out.drop_duplicates(['数据库名', '表名'])['数据库名'].fillna('') + '|'
    + out.drop_duplicates(['数据库名', '表名'])['表名'].fillna(''))['表中文名']
nm_mis = [k for k, v in tl.set_index(tl['数据库名'].fillna('') + '|' + tl['表名'].fillna(''))['表中文名'].items()
          if name_map.get(k) != v]
rec('Mq5b', '表级件与字段件同键 表中文名逐值一致', f'不一致={len(nm_mis)}', '0', not nm_mis)
# 字段件内部同表多行表中文名是否单值
per_tb = out.groupby(['数据库名', '表名'])['表中文名'].nunique()
rec('Mq5c', '字段件内同表表中文名单值', f'多值表={int((per_tb > 1).sum())}', '0', (per_tb > 1).sum() == 0)

# ---------- 级位闭合 ----------
lv = out['字段中名来源'].str.extract(r'([①②③④])')[0]
dist = Counter(lv.fillna('无级位').tolist())
orig = 3578  # 原值(①级) 行数
rec('L1', '①+②+③+④==3666 且无未分级行',
    f'①={dist.get("①",0)} ②={dist.get("②",0)} ③={dist.get("③",0)} ④={dist.get("④",0)} 无={dist.get("无级位",0)}',
    '①=3578 ②=0 ③=51 ④=37',
    dist.get('①', 0) + dist.get('②', 0) + dist.get('③', 0) + dist.get('④', 0) == 3666
    and dist.get('无级位', 0) == 0 and dist.get('①', 0) == 3578 and dist.get('②', 0) == 0
    and dist.get('③', 0) == 51 and dist.get('④', 0) == 37)
n_arc = int(out['字段中名来源'].eq('存档(①级·复核通过)').sum())
rec('L2', '①级=原值3559+存档19 分解',
    f'存档={n_arc}; 原值={dist.get("①",0)-n_arc}', '存档19; 原值3559', n_arc == 19 and dist.get('①', 0) - n_arc == 3559)

# ---------- A1 复算（行数/空白107） ----------
blank_in = inp['字段中名'].fillna('').str.strip().eq('')
rec('A1复算', '空白行107/107/107', f'输入空白={int(blank_in.sum())}', '107', int(blank_in.sum()) == 107)

# ---------- A4 复算：非空原值逐字符零改写（不 strip） ----------
ki = inp['数据库名'].fillna('') + '|' + inp['表名'].fillna('') + '|' + inp['字段英文名'].fillna('')
ko = out['数据库名'].fillna('') + '|' + out['表名'].fillna('') + '|' + out['字段英文名'].fillna('')
oi = pd.Series(range(len(inp)), index=ki)
a4_bad, a4_ord = [], 0
for j, k in enumerate(ko):
    i = oi[k]
    if i != j:
        a4_ord += 1
    for col_i, col_o in [('字段中名', '原字段中名'), ('表中文名', '表中文名'), ('数据源名称', '数据源名称')]:
        a, b = inp[col_i].fillna('').iloc[i], out[col_o].fillna('').iloc[j]
        if a.strip() != '' and a != b:
            a4_bad.append((col_i, k))
rec('A4复算', '非空原值(字段中名/表中文名/数据源名称)逐字符零改写(键连接，不 strip)',
    f'偏差={len(a4_bad)}; 行序错位={a4_ord}', '偏差0', not a4_bad)
rec('A2复算', '产物行序与输入逐行对位', f'错位={a4_ord}', '0', a4_ord == 0)
# 尾空白保真专项：原值带前/后空格的行是否原样保留
ws = inp['字段中名'].fillna('')
ws_mask = ws.ne(ws.str.strip())
ws_idx = [i for i, m in enumerate(ws_mask) if m]
out_pos = out['原字段中名'].fillna('').values
ws_bad = int(sum(1 for i in ws_idx if out_pos[i] != ws.iloc[i]))
rec('A4尾空白', '原值带首尾空白的行逐字符保留', f'带空白行={len(ws_idx)}; 破坏={ws_bad}', '破坏0',
    ws_bad == 0)

# ---------- A5/A9 复算：存档原值面 ----------
arc = ar.set_index(ar['数据库名'].fillna('') + '|' + ar['表名'].fillna('') + '|' + ar['字段英文名'].fillna(''))
m_nb = inp['字段中名'].fillna('').str.strip().ne('')
same = int((inp.loc[m_nb, '字段中名'].fillna('').values
            == arc.loc[ki[m_nb], '字段中名补全'].fillna('').values).sum())
rec('A9复算', '输入已填3559行 vs 存档补全值逐字相同', f'{same}/3559', '3559/3559', same == 3559)

# ---------- A13 复算：表级 vs S0 ----------
s0i = s0.set_index(s0['数据库名'].fillna('') + '|' + s0['表名'].fillna(''))['表中文名']
mis13 = [k for k, v in tl.set_index(tl['数据库名'].fillna('') + '|' + tl['表名'].fillna(''))['表中文名'].items()
         if s0i.get(k) != v]
rec('A13复算', '表级292 与 S0表级切片逐表相等', f'冲突={len(mis13)}', '0', not mis13)

# ---------- A11/A12 复算：R-N5 ----------
bl = out['字段中名来源'].isin(['回填(③级)', '推断(④级)', '存档(①级·复核通过)'])
new_names = out[bl]
impure = [(r['数据库名'], r['表名'], r['字段英文名'], r['字段中名'])
          for _, r in new_names.iterrows() if not PURE.match(r['字段中名'] or '')]
rec('A11复算', '补全面新建名 R-N5 纯度（违例逐行列）', f'补全面={int(bl.sum())}; 非纯={len(impure)}', '列全',
    True)
print('--- 补全面非纯名逐行 ---')
for x in impure:
    print('  ', x)

# ---------- ④级 37 行语义 ----------
inf = out['字段中名来源'].str.contains('④', na=False)
d4 = out[inf]
same_as_tab = int((d4['字段中名'].fillna('') == d4['表中文名'].fillna('')).sum())
rec('D4a', '④级行数==37', f'{len(d4)}', '37', len(d4) == 37)
rec('D4b', '④级 字段中名==表中文名 行数（§3.3 表名截断嫌疑）', f'{same_as_tab}/{len(d4)}', '期望0(须列)',
    same_as_tab == 0)
note_blank = int(d4['备注'].fillna('').str.strip().eq('').sum())
rec('D4c', '④级备注依据非空', f'空={note_blank}', '0', note_blank == 0)
kw = {'词根': 0, '同表': 0, '族锚': 0, '同名锚': 0, '存档': 0}
for s in d4['备注'].fillna(''):
    for k in kw:
        if k in s: kw[k] += 1
rec('D4d', '④级依据类型分布', str(kw), '须含词根/同表/族锚类', True)

# ---------- 抽检率分母 ----------
tb_all = out[['数据库名', '表名']].drop_duplicates()
tb_blank = out[out['字段中名来源'].isin(['回填(③级)', '推断(④级)', '存档(①级·复核通过)'])][['数据库名', '表名']].drop_duplicates()
print(f'--- 分母口径: 全表={len(tb_all)} (25%={len(tb_all)*0.25:.1f}); 有补全行表={len(tb_blank)} (25%={len(tb_blank)*0.25:.1f})')
print('--- 补全行按库分布 ---')
print(out[out['字段中名来源'].isin(['回填(③级)', '推断(④级)', '存档(①级·复核通过)'])].groupby('数据库名').size().to_string())
print('--- 补全行按库+表 ---')
print(out[out['字段中名来源'].isin(['回填(③级)', '推断(④级)', '存档(①级·复核通过)'])].groupby(['数据库名', '表名']).size().to_string())

res = pd.DataFrame(R, columns=['码', '判据', '实测', '期望', '结论'])
print(res.to_string(index=False))
print('FAIL 数:', int((res['结论'] == 'FAIL').sum()))
