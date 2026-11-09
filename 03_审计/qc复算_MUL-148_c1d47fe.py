#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-148 独立复检复算脚本（qc-auditor·裁定对象 commit c1d47fe）

用法：python3 03_审计/qc复算_MUL-148_c1d47fe.py <含该 commit 的检出根>
输出：03_审计/抽检记录_MUL-148_c1d47fe_20261109.csv
      03_审计/qc复算_MUL-148_断言_20261109.csv

纪律：本脚本不 import 执行席脚本，全部断言按字段源独立重写；
      每个数字均由本脚本现算，禁手填（MUL-104 手写快照禁令）。
"""
import os
import sys
import csv
import io
import random
import re
import subprocess
import collections

import pandas as pd

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
BASE = os.path.join(ROOT, '20261109_第2.2批_跨域挂载')
IN, P, A = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))
OUT_DIR = os.path.join(ROOT, '03_审计')

out = pd.read_csv(os.path.join(P, 'S1_注释补全.csv'), dtype=str, encoding='utf-8-sig', keep_default_na=False)
tl = pd.read_csv(os.path.join(P, 'S1_表级中文名_72行.csv'), dtype=str, encoding='utf-8-sig', keep_default_na=False)
df = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.2批.xlsx'), dtype=str)
sl = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1字段中名.csv'), dtype=str, encoding='utf-8-sig', keep_default_na=False)
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig', keep_default_na=False)
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, encoding='utf-8-sig', keep_default_na=False)
s0i = s0.set_index(['数据库名', '表名'])
arc = ar.drop_duplicates(subset=['数据库名', '表名', '字段英文名'], keep='first').set_index(
    ['数据库名', '表名', '字段英文名'])

R = []


def rec(aid, name, crit, got, exp, ok):
    R.append([aid, name, crit, got, exp, 'PASS' if ok else 'FAIL'])


# ---------------- A 机械面：13 项独立复算 ----------------
rec('A1', '行数对账', '输入792=产物792; 唯一表72=表级附表72',
    f'{len(out)}/{len(df)}; {out[["数据库名","表名"]].drop_duplicates().shape[0]}/{len(tl)}',
    '792/792; 72/72', len(out) == 792 and len(df) == 792 and len(tl) == 72)

a2 = all((out[c].fillna('') == df[c].fillna('')).all() for c in ('数据库名', '表名', '字段英文名'))
rec('A2', '顺序对位', '身份三列与输入件逐行一致', f'diff={"0" if a2 else ">0"}', '0', a2)

blank = int(out[['表中文名', '字段中名']].fillna('').apply(lambda c: c.str.strip().eq('')).sum().sum()
            + tl['表中文名'].fillna('').str.strip().eq('').sum())
rec('A3', 'SP1空白=0(硬门)', '字段级+表级补全值零空白', f'空白={blank}', '0', blank == 0)

m = df['字段中名'].fillna('').str.strip().ne('')
mt = df['表中文名'].fillna('').str.strip().ne('')
zw = bool((out.loc[m, '字段中名'].fillna('').values == df.loc[m, '字段中名'].fillna('').values).all()
          and (out.loc[mt, '表中文名'].fillna('').values == df.loc[mt, '表中文名'].fillna('').values).all())
b4 = out.copy()
i4 = int(df.index[m][0])
b4.at[i4, '字段中名'] = b4.at[i4, '字段中名'] + 'X'
inj4 = not bool((b4.loc[m, '字段中名'].fillna('').values == df.loc[m, '字段中名'].fillna('').values).all())
rec('A4', '非空名字原值零改写(逐字符)', '表中文名/字段中名非空原值零改写; 注入1字符须返红',
    f'偏差0={zw}; 注入返红={inj4}', '偏差0=True; 返红=True', zw and inj4)

lv = out['字段中名来源'].value_counts().to_dict()
n1 = lv.get('存档(①级)', 0) + lv.get('原值(①级)', 0)
n4 = lv.get('推断(④级)', 0)
rec('A5', '级位计数闭合', '①+②+③+④==792', f'①={n1} ④={n4} 其他={792-n1-n4}', '总和=792', n1 + n4 == 792)

inf = out['字段中名来源'].eq('推断(④级)')
rec('A6', '推断级附依据', '④级行备注非空且含占位行说明',
    f'{int(inf.sum())}行非空/含占位行={bool(out.loc[inf,"备注"].str.contains("占位行").all())}',
    '34行', int(inf.sum()) == 34 and bool(out.loc[inf, '备注'].str.contains('占位行').all()))

e7 = sum(int(out[c].fillna('').str.strip().eq('').sum())
         for c in ('表中文名来源', '字段中名来源', '数据源名称来源'))
rec('A7', '三来源列零空', '三来源列零空值', f'{e7}空', '0', e7 == 0)

nstub = int(df['字段英文名'].fillna('').str.strip().eq('').sum())
rec('A8', '占位行处置登记', '占位行全④级且计数与输入一致', f'占位={nstub}; ④级={int(inf.sum())}', '34; 34',
    nstub == 34 and int(inf.sum()) == 34)

s9 = sl.loc[sl['补全来源_二批'].eq('原值')]
ok9n = sum(1 for i in s9.index if str(out.at[i, '字段中名']) == str(sl.at[i, '字段中名_二批存档']))
rec('A9', '存档切片一致性', '切片①级值与存档逐值一致; S0表级72表非空',
    f'{ok9n}/{len(s9)}; S0={len(s0)}', f'{len(s9)}/{len(s9)}; 72',
    ok9n == len(s9) and s0['表中文名_二批存档'].fillna('').str.strip().ne('').all())

semi = int(out['数据源名称'].fillna('').str.startswith(';').sum())
b10 = out.copy()
b10.at[0, '数据源名称'] = ';' + str(b10.at[0, '数据源名称'])
inj10 = int(b10['数据源名称'].fillna('').str.startswith(';').sum()) > 0
rec('A10', '归一口径落地(可失败)', '输出数据源名称零前导";"; 注入前导";"须返红',
    f'前导";"={semi}; 注入返红={inj10}', '前导";"=0; 返红=True', semi == 0 and inj10)

known = (set(sl['字段中名_二批存档'].dropna()) | set(s0['表中文名_二批存档'].dropna())
         | set(df['字段中名'].dropna()))


def a11_news(o):
    return sorted({v for v in o.loc[inf, '字段中名'].fillna('') if v not in known})


news = a11_news(out)
b11 = out.copy()
b11.at[int(out.index[inf][0]), '字段中名'] = '合规但不在册名'
inj11 = bool(a11_news(b11))
rec('A11', 'R-N5新建名(真实差集)', '新建名=输出④级名−在册名全集; 非空即FAIL; 合法字符集新名亦须返红',
    f'新建名={len(news)}; 注入合法字集合规新名返红={inj11}', '新建名=0; 返红=True',
    len(news) == 0 and inj11)

tok = int(df.loc[inf, '字段英文名'].fillna('').str.strip().eq('').sum())
d12 = df.copy()
d12.at[int(df.index[inf][0]), '字段英文名'] = 'injected_token_col'
inj12 = int(d12.loc[inf, '字段英文名'].fillna('').str.strip().eq('').sum()) < int(inf.sum())
rec('A12', '词素通道零命中(可失败)', '④级输入字段英文名全空白; 注入token须返红',
    f'无token={tok}/34; 注入返红={inj12}', '34/34; 返红=True', tok == 34 and inj12)

ai = out['数据库名'].eq('ai_label')
s0ds = [str(s0i.loc[(out.at[i, '数据库名'], out.at[i, '表名']), '数据源_二批']).lstrip(';')
        for i in out.index[ai]]
a13b = int((out.loc[ai, '数据源名称'].fillna('').values != pd.Series(s0ds).values).sum())
a13a = bool((out.loc[ai, '字段中名'].fillna('').values == df.loc[ai, '字段中名'].fillna('').values).all()
            and (out.loc[ai, '表中文名'].fillna('').values == df.loc[ai, '表中文名'].fillna('').values).all())
rec('A13b', 'ai_label数据源双源一致', '89行数据源名称=S0表级双源串去前导";"',
    f'不一致={a13b}/89; 名字保真={a13a}', '不一致=0/89; 保真=True', a13b == 0 and a13a)

# ---------------- C 全局一致性 ----------------
yr = {t[:-5] for t in tl['表名'] if t.endswith('_year')}
mo = {t[:-6] for t in tl['表名'] if t.endswith('_month')}
ybad = [t for t in tl['表名'] if t.endswith('_year')
        and '按年' not in str(tl.loc[tl['表名'] == t, '表中文名'].iloc[0])
        and '按月' in str(tl.loc[tl['表名'] == t, '表中文名'].iloc[0])]
mbad = [t for t in tl['表名'] if t.endswith('_month')
        and '按年' in str(tl.loc[tl['表名'] == t, '表中文名'].iloc[0])]
rec('C1', '同族_year/_month后缀一致', '兄弟对穷举: _year须"按年" _month须"按月"',
    f'year违例={len(ybad)}; month违例={len(mbad)}; 配对={len(yr)}/{len(mo)}', '违例=0; 配对14/14',
    not ybad and not mbad and len(yr) == len(mo) == 14)

dup = {k: v for k, v in collections.Counter(tl['表中文名']).items() if v > 1}
rec('C2', '表中文名跨表唯一', 'Counter重复=0', f'重复={len(dup)}', '0', len(dup) == 0)

mrg = out.merge(tl, on=['数据库名', '表名'], suffixes=('_f', '_t'))
inc = int((mrg['表中文名_f'] != mrg['表中文名_t']).sum())
rec('C3', '字段级/表级表中文名同源', '同一(库,表)两件表中文名逐格一致', f'不一致格={inc}', '0', inc == 0)

# ---------------- E 自证链 ----------------
src = subprocess.run(['git', '-C', ROOT, 'show',
                      'c1d47fe:20261109_第2.2批_跨域挂载/审计/S1_执行脚本.py'],
                     capture_output=True).stdout.decode('utf-8')
# 括号配平解析每个 rec() 的末实参
consts, pos = [], 0
while True:
    j = src.find('rec(', pos)
    if j < 0:
        break
    k, depth, cur, parts = j + 4, 1, '', []
    while k < len(src) and depth > 0:
        ch = src[k]
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth -= 1
            if depth == 0:
                break
        if depth == 1 and ch == ',':
            parts.append(cur)
            cur = ''
        else:
            cur += ch
        k += 1
    parts.append(cur)
    if parts[-1].strip() in ('True', 'False'):
        consts.append(parts[-1].strip())
    pos = k
rec('E1', 'S-1 恒真断言清零', 'rec()末实参常数True/False=0',
    f'常数末实参={len(consts)}', '0', len(consts) == 0)
rec('E2', 'S-2 恒空集掩码清零', "源码检索 'inf & ~inf' 不存在",
    f'命中={src.count("inf & ~inf")}', '0', src.count('inf & ~inf') == 0)
n_pass = len(re.findall(r'^\s*pass\s*$', src, re.M))
rec('E3', 'S-3 stub清零', "源码检索裸 'pass' 行不存在",
    f'命中={n_pass}', '0', n_pass == 0)

# ---------------- B 语义深检 30% 档分层抽样 ----------------
tabs = sorted({(out.at[i, '数据库名'], out.at[i, '表名']) for i in out.index})
must = set()
for i in out.index[ai]:
    must.add((out.at[i, '数据库名'], out.at[i, '表名']))
for i in out.index[out['表名'] == 'market_vm_zone_year']:
    must.add((out.at[i, '数据库名'], out.at[i, '表名']))
for i in out.index[out['字段英文名'].str.strip() == '']:
    must.add((out.at[i, '数据库名'], out.at[i, '表名']))
random.seed(20261109)
pool = [t for t in tabs if t not in must]
need = max(0, 22 - len(must))
sample = sorted(must) + sorted(random.sample(pool, need))
rate = 100.0 * len(sample) / len(tabs)


def check_row(i):
    db, tb = out.at[i, '数据库名'], out.at[i, '表名']
    fe = out.at[i, '字段英文名'].strip()
    fc, tc, ds = out.at[i, '字段中名'], out.at[i, '表中文名'], out.at[i, '数据源名称']
    sf, st, sd = (out.at[i, '字段中名来源'], out.at[i, '表中文名来源'], out.at[i, '数据源名称来源'])
    rf, rt, rd = df.at[i, '字段中名'], df.at[i, '表中文名'], df.at[i, '数据源名称']
    nan = lambda v: not isinstance(v, str)
    if not nan(rf):
        if fc != rf:
            return ('字段中名≠原值却标原值', fc, rf)
    elif sf.startswith('存档'):
        if fc != str(sl.at[i, '字段中名_二批存档']):
            return ('字段中名≠切片存档', fc, sl.at[i, '字段中名_二批存档'])
    elif sf.startswith('推断'):
        if fc != tc:
            return ('④级名≠本表表级名(张冠李戴)', fc, tc)
    if not nan(rt):
        if tc != rt:
            return ('表中文名≠原值', tc, rt)
    else:
        base = str(s0i.loc[(db, tb), '表中文名_二批存档'])
        exp = base.replace('按月汇总', '按年汇总') if (tb.endswith('_year') and '按年' not in base and '按月' in base) else base
        if tc != exp:
            return ('表中文名≠S0(含C-1)', tc, exp)
    if db == 'ai_label':
        exp = str(s0i.loc[(db, tb), '数据源_二批']).lstrip(';')
        if ds != exp:
            return ('数据源≠S0双源', ds, exp)
    elif not nan(rd):
        if ds != rd:
            return ('数据源≠原值', ds, rd)
    else:
        if fe:
            if ds != str(arc.loc[(db, tb, fe), '数据源名称']):
                return ('数据源≠存档', ds, arc.loc[(db, tb, fe), '数据源名称'])
        else:
            exp = str(s0i.loc[(db, tb), '数据源_二批']).lstrip(';')
            if ds != exp:
                return ('占位行数据源≠S0', ds, exp)
    return None


samp_rows, devs, per_table = 0, [], []
for tab in sample:
    idx = [i for i in out.index if (out.at[i, '数据库名'], out.at[i, '表名']) == tab]
    tdev = 0
    for i in idx:
        samp_rows += 1
        r = check_row(i)
        if r:
            tdev += 1
            devs.append([tab[0], tab[1], i, r[0], str(r[1])[:60], str(r[2])[:60]])
    tr = tl[(tl['数据库名'] == tab[0]) & (tl['表名'] == tab[1])].iloc[0]
    per_table.append([tab[0], tab[1], len(idx), tr['表中文名'], tr['表中文名来源'], tdev])

rec('B1', '语义深检(30%档·分层抽检)', f'抽检率≥30%; 逐张回字段源偏差=0',
    f'抽检{len(sample)}/{len(tabs)}表={rate:.1f}%; 行={samp_rows}; 偏差={len(devs)}',
    f'≥22表/≥30%; 偏差=0', rate >= 30.0 and len(devs) == 0)

# ---------------- D 增量差分证明（逐单元格 diff·零旁损证明） ----------------
DELTA_FILES = [('20261109_第2.2批_跨域挂载/产物/S1_注释补全.csv', '字段级'),
               ('20261109_第2.2批_跨域挂载/产物/S1_表级中文名_72行.csv', '表级')]
delta_rows = []
cats = collections.Counter()          # 单元格级分类
rowcats = collections.defaultdict(set)  # 行级分类（按 label+row 去重）
for path, label in DELTA_FILES:
    base = pd.read_csv(io.BytesIO(subprocess.run(['git', '-C', ROOT, 'show', f'c1d47fe~1:{path}'],
                                                  capture_output=True).stdout),
                       dtype=str, encoding='utf-8-sig', keep_default_na=False)
    cur = out if label == '字段级' else tl
    assert len(base) == len(cur), f'{label} 行数漂移 {len(base)}->{len(cur)}'
    for i in range(len(cur)):
        for c in cur.columns:
            if base.at[i, c] == cur.at[i, c]:
                continue
            db = str(cur.at[i, '数据库名'])
            tb = str(cur.at[i, '表名'])
            if c in ('数据源名称', '数据源名称来源'):
                tag, key = '已登记·A13b数据源(89行×2列)', 'A13b值列'
            elif c in ('表中文名', '表中文名来源'):
                tag, key = '已登记·C-1表中文名(22行×2列+表级1行×2列)', 'C1值列'
            elif c == '备注':
                if label == '字段级' and db == 'ai_label':
                    tag, key = '已登记·§七(89行备注清空)', '备注A13b清空'
                elif tb == 'market_vm_zone_year':
                    tag, key = ('表级1行(含C-1说明,但"原存档"值记反)' if label == '表级'
                                else '字段级22行备注清空'), '备注zone_year'
                elif label == '字段级' and str(cur.at[i, '字段英文名']).strip() == '':
                    tag, key = '未登记·占位行备注追加(§七未列)', '备注stub未列'
                else:
                    tag, key = '未登记·表级备注删句号(纯格式)', '备注句号未列'
            else:
                tag, key = '未登记·其他列', '其他列未列'
            cats[key] += 1
            rowcats[key].add((label, i))
            delta_rows.append([label, i, db, tb, c,
                               str(base.at[i, c])[:80], str(cur.at[i, c])[:80], tag])

# 值列专属口径：审计说明§七声明"其余670行值列零变化"
valchg = {r[1] for r in delta_rows if r[0] == '字段级' and r[4] in ('表中文名', '数据源名称')}
n_val_rows = len(out) - len(valchg)
rec('D1', '增量差分·值列口径可复算', '审计说明§七「其余670行值列零变化」实测复算',
    f'值列变更行={len(valchg)}(89+22) 未变行={n_val_rows}; 声明670; 差={abs(n_val_rows-670)}',
    '未变行=670', n_val_rows == 670)
rec('D1b', '§七 670 的算术自洽', '792−89−22=681，声明 670（差 11）',
    f'算术预期={len(out)-89-22}; 实测={n_val_rows}; 声明=670', '声明值=算术预期',
    len(out) - 89 - 22 == 670)
rec('D2', '增量差分·变更面零未登记', '全部变更单元格均可归入修复记录/审计说明§七所列面',
    '；'.join(f'{k}={rowcats[k].__len__()}行/{cats[k]}格' for k in sorted(cats)),
    '未登记行数=0',
    not rowcats['备注stub未列'] and not rowcats['备注句号未列'] and not rowcats['其他列未列'])

# C-1 表级备注「原存档」值回源核验
tnote = str(tl.loc[tl['表名'] == 'market_vm_zone_year', '备注'].iloc[0])
mm = re.search(r'原存档[:：]\s*([^)）]*)', tnote)
claimed = mm.group(1).strip() if mm else ''
actual = str(s0i.loc[('cms', 'market_vm_zone_year'), '表中文名_二批存档'])
rec('D3', 'C-1留痕「原存档」值回源', '表级备注所记"原存档"值 = S0存档实测值',
    f'备注记={claimed}; S0实测={actual}', '两者相等', claimed == actual)

os.makedirs(OUT_DIR, exist_ok=True)
with open(os.path.join(OUT_DIR, 'qc复算_MUL-148_断言_20261109.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['断言ID', '断言名', '判据', '实测', '期望', '结论'])
    w.writerows(R)

with open(os.path.join(OUT_DIR, '抽检记录_MUL-148_c1d47fe_20261109.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['数据库名', '表名', '本表字段行数', '表中文名', '表中文名来源', '偏差行数', '抽检判据', '裁定对象commit'])
    for row in per_table:
        w.writerow(row + ['逐张回字段源核对(原值/切片存档/S0表级/存档数据源四源对位)', 'c1d47fe'])
    w.writerow([])
    w.writerow(['抽检率', f'{len(sample)}/{len(tabs)}={rate:.1f}%', '档位', '30%(高FAIL史环节·多档取最高)', '偏差合计', len(devs)])
    for d in devs:
        w.writerow(d)

fails = [r for r in R if r[5] == 'FAIL']
print(f'断言 {len(R)} 项 FAIL={len(fails)}')
for r in R:
    print(' ', r[5], r[0], r[1], '|', r[3])
print(f'抽检 {len(sample)}/{len(tabs)} 表 = {rate:.1f}%  行={samp_rows}  偏差={len(devs)}')
print(f'落盘: 03_审计/qc复算_MUL-148_断言_20261109.csv / 抽检记录_MUL-148_c1d47fe_20261109.csv')
sys.exit(1 if fails or devs else 0)
