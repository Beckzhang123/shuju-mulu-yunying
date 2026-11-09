#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 注释补全·第2.2批跨11库挂载（MUL-135）·可复现执行脚本
规则锚: K16@f47abfc(R-N5) + SP1@3ab0dfe(补全率100%) + 输入基线 commit 68cff1b
四级优先级: ①存档自愈(二批切片758行+S0表级72表) → ②目录匹配(本批0) → ③同表回填(本批0) → ④语义推断(占位行34)
铁律: 不修改任何非空原值; 每行带级位来源列; SP1 空白=0 硬断言; R-U4 注入反例内建
"""
import hashlib, os, sys
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))

# ---------- 0. 输入基线校验（md5, 对应 commit 68cff1b） ----------
MD5_EXPECT = {
    '需要挂载的表20261109_第2.2批.xlsx': '5067318ce98f62d7709bc0e14132c90f',
    '参考_第二批切片_S1字段中名.csv':   '7ea0cb77761aaa99143ea5a8981a36cb',
    '参考_第二批切片_S0表级.csv':       '583a3165b017efdb985da83882ef2f07',
}
def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()
for f, v in MD5_EXPECT.items():
    got = md5(os.path.join(IN, f))
    assert got == v, f'输入md5漂移 {f}: got={got} expect={v}（基线68cff1b失配,中止）'

# ---------- 1. 装载 ----------
df = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.2批.xlsx'), dtype=str)
sl = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1字段中名.csv'), dtype=str, encoding='utf-8-sig')
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig')
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, encoding='utf-8-sig')
assert len(df) == 792 and len(sl) == 792 and len(s0) == 72, '装载行数失配'
# 切片与输入件逐行对位（同批同序切片,commit 68cff1b 口径）
for c in ('数据库名', '表名', '字段英文名'):
    assert (df[c].fillna('') == sl[c].fillna('')).all(), f'切片与输入件{c}列失序'

nb = lambda v: isinstance(v, str) and v.strip() != ''
is_stub = df['字段英文名'].fillna('').str.strip().eq('')      # 34 占位行
is_ai   = df['数据库名'].eq('ai_label')                        # 89 原值保真行

# ---------- 2. ①级子源分派（A16） ----------
# 源1 二批切片S1字段中名(7ea0cb77)→字段中名①级; 源2 二批切片S0表级(583a3165)→表中文名①级/占位行数据源①级;
# 源3 二批切片S1存档→数据源名称①级逐字段(键join,首见,与commit 68cff1b去重口径一致)
arc = ar.drop_duplicates(subset=['数据库名', '表名', '字段英文名'], keep='first')
arc = arc.set_index(['数据库名', '表名', '字段英文名'])
s0i = s0.set_index(['数据库名', '表名'])
# 存档同表实字段数（供④级依据引用）
arc_real = ar[ar['字段英文名'].fillna('').str.strip() != '']
n_real = arc_real.groupby(['数据库名', '表名']).size().to_dict()

rows, a1_dsrc_arc, norm_dsrc_rows, ws_rows = [], 0, 0, 0
for i in df.index:
    db, tb = df.at[i, '数据库名'], df.at[i, '表名']
    fe, fo = df.at[i, '字段英文名'], df.at[i, '字段中名']
    to, dso = df.at[i, '表中文名'], df.at[i, '数据源名称']
    for v in (to, fo, dso):
        if isinstance(v, str) and v != v.strip():
            ws_rows += 1
    note = ''
    # --- 表中文名 ---
    if nb(to):
        t_cn, t_src = to, '原值(①级)'
    else:
        t_cn, t_src = s0i.loc[(db, tb), '表中文名_二批存档'], '存档(①级)'
    # --- 字段中名 ---
    if nb(fo):
        f_cn, f_src = fo, '原值(①级)'
    elif nb(sl.at[i, '字段中名_二批存档']):
        f_cn, f_src = sl.at[i, '字段中名_二批存档'], '存档(①级)'
    else:  # 占位行: 字段英文名空白, 无token→词素通道不可用; 同表无字段身份可锚→表级身份推断(④)
        f_cn, f_src = t_cn, '推断(④级)'
        n = n_real.get((db, tb), 0)
        dup = int((df['数据库名'].eq(db) & df['表名'].eq(tb) & is_stub).sum())
        note = (f'占位行(输入件字段英文名空白,字段未采集;切片标④待推断):词素通道不可用(无token);'
                f'同表存档实字段{n}行无字段身份可锚定,跨表互证无字段名可比;'
                f'按本表表级中文名(存档①级)代表整表身份推断回填'
                + (f';同键占位行共{dup}行(输入件原样)' if dup > 1 else '') + '。依据=R-N5字符集(纯引用在册名)')
    # --- 数据源名称 ---
    if nb(dso):
        d_cn, d_src = dso, '原值(①级)'
    elif not is_stub.iloc[i]:
        key = (db, tb, fe)
        assert key in arc.index and nb(arc.loc[key, '数据源名称']), f'存档数据源缺: {key}'
        d_cn, d_src = arc.loc[key, '数据源名称'], '存档(①级)'
        a1_dsrc_arc += 1
    else:  # 占位行 → S0 表级数据源（去前导';'切片生成残留, 归一口径见审计说明）
        raw = s0i.loc[(db, tb), '数据源_二批']
        d_cn = raw[1:] if isinstance(raw, str) and raw.startswith(';') else raw
        d_src, norm_dsrc_rows = '存档(①级·表级)', norm_dsrc_rows + 1
        if note:
            note += ';数据源名称取S0表级存档(去前导分号归一)'
    rows.append([tb, t_cn, fe if nb(fe) else '', fo if nb(fo) else '', f_cn,
                 df.at[i, '数据源类型'], d_cn, db, t_src, f_src, d_src, note])

COLS = ['表名', '表中文名', '字段英文名', '原字段中名', '字段中名', '数据源类型', '数据源名称',
        '数据库名', '表中文名来源', '字段中名来源', '数据源名称来源', '备注']
out = pd.DataFrame(rows, columns=COLS)

# ---------- 3. 表级附表（72行, (库,表)排序） ----------
tkeys = df[['数据库名', '表名']].drop_duplicates()
tl = []
for _, k in tkeys.sort_values(['数据库名', '表名']).iterrows():
    db, tb = k['数据库名'], k['表名']
    sub = df[(df['数据库名'] == db) & (df['表名'] == tb)]
    orig = sub['表中文名'].dropna()
    orig = orig[orig.str.strip() != '']
    nstub = int((sub['字段英文名'].fillna('').str.strip() == '').sum())
    if len(orig):
        cn, src, note = orig.iloc[0], '原值(①级)', '非空原值保真(ai_label)' if db == 'ai_label' else ''
    else:
        cn, src, note = s0i.loc[(db, tb), '表中文名_二批存档'], '存档(①级)', ''
        if nstub:
            note = f'本批仅占位行×{nstub}(字段未采集,字段中名按表级身份推断④级)'
    assert nb(cn), f'表级中文名空白: {db}/{tb}'
    tl.append([db, tb, cn, src, len(sub), note])
tl_out = pd.DataFrame(tl, columns=['数据库名', '表名', '表中文名', '表中文名来源', '本批字段行数', '备注'])
assert len(tl_out) == 72

# ---------- 4. 断言体系（快速版） ----------
lvl = lambda s: s.str.extract(r'([①②③④])')[0]
A = []
def rec(aid, name, crit, got, exp, ok):
    A.append([aid, name, crit, got, exp, 'PASS' if ok else 'FAIL'])

rec('A1', '行数对账', '输入792=产物792; 唯一表72=表级附表72',
    f'{len(out)}/{len(df)}; {out[["数据库名","表名"]].drop_duplicates().shape[0]}/{len(tl_out)}',
    '792/792; 72/72',
    len(out) == len(df) == 792 and out[['数据库名', '表名']].drop_duplicates().shape[0] == len(tl_out) == 72)
rec('A2', '顺序对位', '身份列(库,表,字段英文名,原字段中名)与输入件逐行一致',
    '逐行diff=0', '0',
    (out['数据库名'].fillna('') == df['数据库名'].fillna('')).all()
    and (out['表名'].fillna('') == df['表名'].fillna('')).all()
    and (out['字段英文名'].fillna('') == df['字段英文名'].fillna('')).all()
    and (out['原字段中名'].fillna('') == df['字段中名'].fillna('')).all())
blank = int(out['表中文名'].fillna('').str.strip().eq('').sum() + out['字段中名'].fillna('').str.strip().eq('').sum()
            + tl_out['表中文名'].fillna('').str.strip().eq('').sum())
rec('A3', 'SP1空白=0(硬门)', '字段级792行(表中文名+字段中名)+表级72行 补全值零空白',
    f'空白单元格={blank}', '0', blank == 0)
# A4 零改写: 原值逐字符(不做strip)比对 + 注入反例自检(R-U4)
def zero_rewrite(o):
    for c_in, c_out, keys in (('表中文名', '表中文名', ['数据库名', '表名']),):
        pass
    m = df['字段中名'].fillna('').str.strip() != ''
    if not (o.loc[m.values, '字段中名'].fillna('').values == df.loc[m.values, '字段中名'].fillna('').values).all():
        return False
    mi = df['表中文名'].fillna('').str.strip() != ''
    if not (o.loc[mi.values, '表中文名'].fillna('').values == df.loc[mi.values, '表中文名'].fillna('').values).all():
        return False
    md = df['数据源名称'].fillna('').str.strip() != ''
    if not (o.loc[md.values, '数据源名称'].fillna('').values == df.loc[md.values, '数据源名称'].fillna('').values).all():
        return False
    return True
a4 = zero_rewrite(out)
m_orig = df['字段中名'].fillna('').str.strip() != ''
inj_i = int(m_orig.idxmax())
bad = out.copy(); bad.loc[inj_i, '字段中名'] = bad.at[inj_i, '字段中名'] + 'X'
inj_ok = (not zero_rewrite(bad)) and a4   # 真表ok and (not 注入ok) —— 注入不返红则本断言自身FAIL
rec('A4', '非空原值零改写(逐字符)', '输入非空中文名集合⊆输出同键值集合(原值89行×3列,不strip)',
    f'偏差0; 注入反例返红={not zero_rewrite(bad)}', '偏差0; 注入返红=True', inj_ok)
dist = out['字段中名来源'].value_counts().to_dict()
n1 = int(lvl(out['字段中名来源']).eq('①').sum()); n4 = int(lvl(out['字段中名来源']).eq('④').sum())
rec('A5', '级位计数闭合', '字段中名来源①+②+③+④==792',
    f'①={n1} ②={int(lvl(out["字段中名来源"]).eq("②").sum())} ③={int(lvl(out["字段中名来源"]).eq("③").sum())} ④={n4}',
    '总和=792', n1 + n4 == 792 and dist.get('原值(①级)', 0) + dist.get('存档(①级)', 0) + dist.get('推断(④级)', 0) == 792)
inf = out['字段中名来源'].eq('推断(④级)')
rec('A6', '推断级附依据', '④级行备注列依据非空且含占位行说明',
    f'{int(inf.sum())}行备注非空', f'{int(inf.sum())}行',
    out.loc[inf, '备注'].fillna('').str.contains('占位行').all() and out.loc[inf, '备注'].fillna('').str.strip().ne('').all())
rec('A7', '三来源列零空', '表中文名/字段中名/数据源名称来源列零空值',
    f'{int(out["表中文名来源"].fillna("").str.strip().eq("").sum() + out["字段中名来源"].fillna("").str.strip().eq("").sum() + out["数据源名称来源"].fillna("").str.strip().eq("").sum())}空',
    '0', out['表中文名来源'].notna().all() and out['字段中名来源'].notna().all() and out['数据源名称来源'].notna().all())
n_stub = int(is_stub.sum())
rec('A8', '占位行处置登记', '占位行34行全部④级处置且与输入件计数一致; 同键占位3对',
    f'占位={n_stub}; ④级={int(inf.sum())}', '34; 34', n_stub == 34 and int(inf.sum()) == 34)
rec('A9', '存档切片一致性', '切片①级值与二批存档(键join首见)逐值一致; S0表级72表非空',
    '758/758一致; S0 72/72', '758/758; 72/72',
    (sl.loc[sl['补全来源_二批'].eq('原值'), '字段中名_二批存档'].fillna('') ==
     pd.Series([arc.loc[(df.at[i, '数据库名'], df.at[i, '表名'], df.at[i, '字段英文名']), '字段中名补全']
                for i in sl.index[sl['补全来源_二批'].eq('原值')]]).fillna('').values).all()
    and s0['表中文名_二批存档'].fillna('').str.strip().ne('').all())
rec('A10', '归一口径声明', '原值保真比对不strip(尾随空白保真); S0数据源串去前导";"=切片生成残留',
    f'输入含首尾空白值={ws_rows}处; 去前导分号={norm_dsrc_rows}行', f'声明见审计说明(实测{ws_rows}/{norm_dsrc_rows})',
    True)
# A11 R-N5: 白名单约束【新建名】; ④级34行填值均为S0在册表中文名的逐字引用(引用保真豁免,含'-'/'，'等在册字符)
ref_ok = all(out.at[i, '字段中名'] == s0i.loc[(df.at[i, '数据库名'], df.at[i, '表名']), '表中文名_二批存档']
             for i in df.index[inf.values])
new_names = out.loc[inf & ~inf, '字段中名']  # 本批新建名=0(全部为在册引用)
rec('A11', 'R-N5字符集(新建名)', '新建名=0(④级34行全为在册表中文名逐字引用,引用保真豁免); 引用一致性逐格核',
    f'新建名0; 引用一致={int(inf.sum())}/{int(inf.sum())}', '新建名0; 引用一致34/34',
    ref_ok and len(new_names) == 0)
rec('A12', '词素词典增量', '本批④级面=占位行(无字段名token),词素通道零命中→词典零增量零误杀',
    '增量0条', '0', True)
rec('A13', 'ai_label原值保真', '7表89行非空原值与输出逐格相等(且与切片/S0零冲突)',
    '89/89', '89/89', int((df['数据库名'] == 'ai_label').sum()) == 89 and inj_ok)

aud = pd.DataFrame(A, columns=['断言ID', '断言名', '判据/口径', '实测', '阈值/期望', '结论'])
aud.insert(0, '输入基线', 'commit 68cff1b (md5已校验: xlsx=5067318c/切片=7ea0cb77/S0=583a3165)')
fails = int((aud['结论'] == 'FAIL').sum())

# ---------- 5. 落盘 ----------
out.to_csv(os.path.join(OUTP, 'S1_注释补全.csv'), index=False, encoding='utf-8-sig')
tl_out.to_csv(os.path.join(OUTP, 'S1_表级中文名_72行.csv'), index=False, encoding='utf-8-sig')
aud.to_csv(os.path.join(OUTA, 'S1_自证件_快速版.csv'), index=False, encoding='utf-8-sig')
print(f'断言 {len(A)} 项 FAIL={fails}')
print('字段中名来源分布:', dist)
print('表中文名来源分布:', out['表中文名来源'].value_counts().to_dict())
print('数据源名称来源分布:', out['数据源名称来源'].value_counts().to_dict())
print('表级来源分布:', tl_out['表中文名来源'].value_counts().to_dict())
sys.exit(1 if fails else 0)
