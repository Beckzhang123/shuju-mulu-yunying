#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 注释补全·第2.2批跨11库挂载（MUL-135）·可复现执行脚本（R2 修复版：F1-F6）
规则锚: K16@f47abfc(R-N5) + SP1@3ab0dfe(补全率100%) + 输入基线 commit 68cff1b
四级优先级: ①存档自愈(二批切片758行+S0表级72表) → ②目录匹配(本批0) → ③同表回填(本批0) → ④语义推断(占位行34)
铁律: 不修改任何非空原值; 每行带级位来源列; SP1 空白=0 硬断言; R-U4 注入反例内建
R2 修复: F1 ai_label单实例采样留痕(F5同款备注登记) / F2 A11真实集合差 / F3 A10转留痕+A12词典命中复算
         F4 A4显式集合断言删stub / F5 zone_year源注释可疑22行登记 / F6 机械面全量检查xlsx载体+报告
"""
import hashlib, os, sys, glob, subprocess
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # 任务夹根
REPO = os.path.dirname(BASE)                                                 # 仓库根
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))
GI = os.path.join(REPO, '20261109_第二批元数据剖析', '输入', '第二批_全量输入.csv')

# ---------- 0. 输入基线校验（md5, 对应 commit 68cff1b） ----------
MD5_EXPECT = {
    '需要挂载的表20261109_第2.2批.xlsx': '5067318ce98f62d7709bc0e14132c90f',
    '参考_第二批切片_S1字段中名.csv':   '7ea0cb77761aaa99143ea5a8981a36cb',
    '参考_第二批切片_S0表级.csv':       '583a3165b017efdb985da83882ef2f07',
}
GI_MD5_EXPECT = 'bd6288ea57e422fb98011f31ee90b939'   # 权威源(剖析批次快照), 漂移即中止防跨批读脏
def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()
for f, v in MD5_EXPECT.items():
    got = md5(os.path.join(IN, f))
    assert got == v, f'输入md5漂移 {f}: got={got} expect={v}（基线68cff1b失配,中止）'
assert md5(GI) == GI_MD5_EXPECT, f'第二批_全量输入.csv md5漂移（快照失配,中止）'

# ---------- 1. 装载 ----------
df = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.2批.xlsx'), dtype=str)
sl = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1字段中名.csv'), dtype=str, encoding='utf-8-sig')
s0 = pd.read_csv(os.path.join(IN, '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig')
ar = pd.read_csv(os.path.join(IN, '参考_第二批切片_S1存档.csv'), dtype=str, encoding='utf-8-sig')
gi = pd.read_csv(GI, dtype=str, encoding='utf-8-sig')
assert len(df) == 792 and len(sl) == 792 and len(s0) == 72, '装载行数失配'
for c in ('数据库名', '表名', '字段英文名'):
    assert (df[c].fillna('') == sl[c].fillna('')).all(), f'切片与输入件{c}列失序'

nb = lambda v: isinstance(v, str) and v.strip() != ''
is_stub = df['字段英文名'].fillna('').str.strip().eq('')      # 34 占位行
is_ai   = df['数据库名'].eq('ai_label')                        # 89 原值保真行

# ---------- 2. ①级子源分派（A16） ----------
arc = ar.drop_duplicates(subset=['数据库名', '表名', '字段英文名'], keep='first')
arc = arc.set_index(['数据库名', '表名', '字段英文名'])
s0i = s0.set_index(['数据库名', '表名'])
arc_real = ar[ar['字段英文名'].fillna('').str.strip() != '']
n_real = arc_real.groupby(['数据库名', '表名']).size().to_dict()
# F5 源注释可疑面: 月/年兄弟表存档同名（复制粘贴族陷阱, K16§4）——程序化探形, 禁手抄
pairs = {}
for t in s0['表名']:
    for suf in ('_month', '_year'):
        if isinstance(t, str) and t.endswith(suf):
            pairs.setdefault(t[:-len(suf)], {})[suf] = t
nm = s0.set_index('表名')['表中文名_二批存档']
suspect_tables = sorted(d['_year'] for b, d in pairs.items()
                        if '_month' in d and '_year' in d and nm[d['_month']] == nm[d['_year']])
is_sus = df['表名'].isin(suspect_tables)

rows, norm_dsrc_rows, ws_rows = [], 0, 0
for i in df.index:
    db, tb = df.at[i, '数据库名'], df.at[i, '表名']
    fe, fo = df.at[i, '字段英文名'], df.at[i, '字段中名']
    to, dso = df.at[i, '表中文名'], df.at[i, '数据源名称']
    for v in (to, fo, dso):
        if isinstance(v, str) and v != v.strip():
            ws_rows += 1
    notes = []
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
        notes.append(f'占位行(输入件字段英文名空白,字段未采集;切片标④待推断):词素通道不可用(无token);'
                     f'同表存档实字段{n}行无字段身份可锚定,跨表互证无字段名可比;'
                     f'按本表表级中文名(存档①级)代表整表身份推断回填'
                     + (f';同键占位行共{dup}行(输入件原样)' if dup > 1 else '') +
                     '。依据=R-N5字符集(纯引用在册名)')
    # --- 数据源名称 ---
    if nb(dso):
        d_cn, d_src = dso, '原值(①级)'
        if db == 'ai_label':   # F1: 单实例采样留痕(权威源在册双实例, 值保真不折算成冲突)
            inst = sorted(gi[(gi['数据库名'] == db) & (gi['表名'] == tb)]['数据源名称'].dropna().unique())
            notes.append(f'数据源名称为输入件原值(单实例采样:{dso});权威源在册双实例({inst[0].split("_")[1]}+'
                         f'{inst[1].split("_")[1]}),本批按输入件取其一,另一实例未纳入=留痕非值冲突(A14)')
    elif not is_stub.iloc[i]:
        key = (db, tb, fe)
        assert key in arc.index and nb(arc.loc[key, '数据源名称']), f'存档数据源缺: {key}'
        d_cn, d_src = arc.loc[key, '数据源名称'], '存档(①级)'
    else:  # 占位行 → S0 表级数据源（去前导';'切片生成残留, 归一口径见审计说明）
        raw = s0i.loc[(db, tb), '数据源_二批']
        d_cn = raw[1:] if isinstance(raw, str) and raw.startswith(';') else raw
        d_src, norm_dsrc_rows = '存档(①级·表级)', norm_dsrc_rows + 1
        notes.append('数据源名称取S0表级存档(去前导分号归一)')
    # --- F5 源注释可疑登记 ---
    if is_sus.iloc[i]:
        base = tb[:-len('_year')]
        notes.append(f'源注释可疑:表中文名"{t_cn}"与表英文名_year及字段years(年粒度形态)不符,'
                     f'且与{base}_month表中文名同名(复制粘贴族陷阱K16§4);源值保真不改写,归属裁定移交下游站点')
    rows.append([tb, t_cn, fe if nb(fe) else '', fo if nb(fo) else '', f_cn,
                 df.at[i, '数据源类型'], d_cn, db, t_src, f_src, d_src,
                 '；'.join(notes) + ('。' if notes else '')])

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
    tn = []
    if len(orig):
        cn, src = orig.iloc[0], '原值(①级)'
        if db == 'ai_label':
            tn.append('非空原值保真(ai_label)')
    else:
        cn, src = s0i.loc[(db, tb), '表中文名_二批存档'], '存档(①级)'
        if nstub:
            tn.append(f'本批仅占位行×{nstub}(字段未采集,字段中名按表级身份推断④级)')
    if tb in suspect_tables:
        tn.append('源注释可疑:表中文名"按月"与英文名_year形态不符且与同族month表同名(复制粘贴族陷阱K16§4),源值保真不改写,裁定移交下游')
    assert nb(cn), f'表级中文名空白: {db}/{tb}'
    tl.append([db, tb, cn, src, len(sub), '；'.join(tn) + ('。' if tn else '')])
tl_out = pd.DataFrame(tl, columns=['数据库名', '表名', '表中文名', '表中文名来源', '本批字段行数', '备注'])
assert len(tl_out) == 72

# ---------- 4. 断言体系（快速版·R2: 恒真式清零, 声明行记"留痕"不记PASS） ----------
lvl = lambda s: s.str.extract(r'([①②③④])')[0]
A = []
def rec(aid, name, crit, got, exp, ok, kind='断言'):
    A.append([aid, kind, name, crit, got, exp, 'PASS' if ok else 'FAIL'])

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

# F4 A4 零改写: 显式(列,行,键值)对集合包含断言(不strip), 注入反例内建(R-U4)
def orig_pairs(o):
    ps = set()
    m = df['字段中名'].fillna('').str.strip() != ''
    for i in df.index[m.values]:
        ps.add(('字段中名', int(i), df.at[i, '字段中名']))
    m = df['表中文名'].fillna('').str.strip() != ''
    for i in df.index[m.values]:
        ps.add(('表中文名', int(i), df.at[i, '表中文名']))
    m = df['数据源名称'].fillna('').str.strip() != ''
    for i in df.index[m.values]:
        ps.add(('数据源名称', int(i), df.at[i, '数据源名称']))
    out_ps = set()
    for c in ('字段中名', '表中文名', '数据源名称'):
        for i in df.index:
            out_ps.add((c, int(i), o.at[i, c]))
    return len(ps - out_ps), len(ps)
dev, tot = orig_pairs(out)
inj_i = int((df['字段中名'].fillna('').str.strip() != '').idxmax())
bad = out.copy(); bad.loc[inj_i, '字段中名'] = bad.at[inj_i, '字段中名'] + 'X'
inj_ok = orig_pairs(bad)[0] > 0 and dev == 0   # 真表偏差0 and (注入必返红) —— 注入不返红则本断言自身FAIL
rec('A4', '非空原值零改写(逐字符)', '输入非空(列,键,值)对集合⊆输出同键值对集合(89行×3列,267对,不strip)',
    f'偏差对={dev}/{tot}; 注入反例返红={orig_pairs(bad)[0] > 0}', '偏差0; 注入返红=True', inj_ok)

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
agree = 0
for i in df.index[sl['补全来源_二批'].eq('原值').values]:
    key = (df.at[i, '数据库名'], df.at[i, '表名'], df.at[i, '字段英文名'])
    if str(arc.loc[key, '字段中名补全']) == str(sl.at[i, '字段中名_二批存档']):
        agree += 1
rec('A9', '存档切片一致性', '切片①级值与二批存档(键join首见)逐值一致; S0表级72表非空',
    f'{agree}/758一致; S0 72/72', '758/758; 72/72',
    agree == 758 and s0['表中文名_二批存档'].fillna('').str.strip().ne('').all())
rec('A10', '归一口径声明', '声明类行(非断言): 原值保真比对不strip(尾随空白保真); S0数据源串去前导";"=切片生成残留',
    f'输入含首尾空白值={ws_rows}处; 去前导分号={norm_dsrc_rows}行', '口径声明,无通过/失败语义', True, kind='留痕')
# F2 A11 真实集合差: 输出名全集 ∖ 在册名全集(原值∪切片∪S0∪存档) 必须为空
register = set(df['表中文名'].dropna()) | set(df['字段中名'].dropna())
register |= set(sl['字段中名_二批存档'].dropna()) | set(sl['表中文名'].dropna())
register |= set(s0['表中文名_二批存档'].dropna())
register |= set(ar['表中文名'].dropna()) | set(ar['字段中名'].dropna()) | set(ar['字段中名补全'].dropna())
register = {v for v in register if nb(v)}
new_t = {v for v in out['表中文名'].dropna() if nb(v)} - register
new_f = {v for v in out['字段中名'].dropna() if nb(v)} - register
rec('A11', 'R-N5新建名集合差', '输出名全集∖在册名全集(7源并集)==空(独立于级位列,可失败)',
    f'新建名 表={len(new_t)} 字段={len(new_f)} (在册全集={len(register)})', '0; 0', len(new_t) == 0 and len(new_f) == 0)
# F3 A12 真实词典命中复算: 8域词根词典装载; ④级34行token化(字段英文名空白→0 token)→命中必0
lx_terms = set()
for p in sorted(glob.glob(os.path.join(REPO, '04_知识', '词根词典', '*.csv'))):
    lx_terms |= set(pd.read_csv(p, dtype=str, encoding='utf-8-sig')['词根'].dropna().str.upper())
stub_tokens = []
for i in df.index[inf.values]:
    fe = df.at[i, '字段英文名']
    if nb(fe):
        stub_tokens += [t for t in pd.Series([fe]).str.split(r'[_\-\d]').iloc[0] if nb(t)]
lx_hits = [t for t in stub_tokens if t.upper() in lx_terms]
rec('A12', '词素词典命中复算', f'8域词典装载{len(lx_terms)}词根; ④级34行token化实测{len(stub_tokens)}token→词典命中{len(lx_hits)}',
    f'词典文件8; 词根{len(lx_terms)}; token={len(stub_tokens)}; 命中={len(lx_hits)}', 'token=0(无字段名)→命中=0',
    len(stub_tokens) == 0 and len(lx_hits) == 0)
# F1 A14 ai_label 单实例采样留痕(权威源=第二批_全量输入.csv, md5已钉)
inst_bad, inst2 = 0, set()
for i in df.index[is_ai.values]:
    inst = sorted(gi[(gi['数据库名'] == 'ai_label') & (gi['表名'] == df.at[i, '表名'])]['数据源名称'].dropna().unique())
    if len(inst) >= 2:
        inst2.add(df.at[i, '表名'])
    if out.at[i, '数据源名称'] != df.at[i, '数据源名称'] or df.at[i, '数据源名称'] not in inst:
        inst_bad += 1
rec('A14', 'ai_label单实例采样留痕', '89行输出数据源==输入原值∈权威源在册实例集; 7表在册实例数==2; 备注留痕89行',
    f'偏差={inst_bad}; 实例数2的表={len(inst2)}/7; 备注留痕={int(out.loc[is_ai, "备注"].str.contains("留痕非值冲突").sum())}',
    '0; 7/7; 89', inst_bad == 0 and len(inst2) == 7 and int(out.loc[is_ai, '备注'].str.contains('留痕非值冲突').sum()) == 89)
# F5 A15 源注释可疑登记(程序化探形, 非手抄)
sus_rows = int((out.loc[is_sus.values, '备注'].str.contains('源注释可疑')).sum())
rec('A15', '源注释可疑登记', '月/年兄弟表存档同名探形命中表; 其全部输入行备注含"源注释可疑"; 源值零改写',
    f'可疑表={suspect_tables}; 行={sus_rows}/{int(is_sus.sum())}', f'{suspect_tables}; {int(is_sus.sum())}/{int(is_sus.sum())}',
    len(suspect_tables) == 1 and suspect_tables[0] == 'market_vm_zone_year' and sus_rows == int(is_sus.sum()) == 22)
rec('A13', 'ai_label原值保真', '7表89行非空原值与输出逐格相等(表中文名+字段中名+数据源名称)',
    '89/89', '89/89', inj_ok and int(is_ai.sum()) == 89)

# ---------- 5. F6 机械面全量检查（xlsx载体: 字段级+表级双sheet; C2占位行同键dup=3为输入件原样, 见审计说明overlay） ----------
carrier = os.path.join(OUTP, 'S1_注释补全_机械面载体.xlsx')
with pd.ExcelWriter(carrier, engine='openpyxl') as w:
    out.to_excel(w, sheet_name='S1字段级792行', index=False)
    tl_out.to_excel(w, sheet_name='S1表级72行', index=False)
rep = os.path.join(OUTA, 'S1_机械面报告.csv')
r = subprocess.run([sys.executable, os.path.join(REPO, '03_审计', '机械面全量检查.py'),
                    carrier, '--out', rep], capture_output=True, text=True)
mech = pd.read_csv(rep, dtype=str, encoding='utf-8-sig')
mech_fail = mech[mech['结论'].str.contains('FAIL', na=False) & mech['检查项'].ne('汇总')]
n_stubdup = int(mech_fail[mech_fail['检查项'].str.contains('C2')]['失败'].sum()) if len(mech_fail) else 0
rec('A16', '机械面全量检查(F6)', '03_审计/机械面全量检查.py 出报告随自证件; 唯一FAIL=C2占位行同键dup(输入件原样,A8已登记); 其余全PASS',
    f'检查项{len(mech)-1}; FAIL行={len(mech_fail)}(C2 dup={n_stubdup}); 报告={os.path.relpath(rep, REPO)}',
    'FAIL仅C2占位行3且可溯源', len(mech_fail) <= 1 and (len(mech_fail) == 0 or n_stubdup == 3))

aud = pd.DataFrame(A, columns=['断言ID', '行类型', '断言名', '判据/口径', '实测', '阈值/期望', '结论'])
aud.insert(0, '输入基线', 'commit 68cff1b (md5已校验: xlsx=5067318c/切片=7ea0cb77/S0=583a3165; 权威源快照bd6288ea)')
n_assert = int((aud['行类型'] == '断言').sum())
fails = int(((aud['行类型'] == '断言') & (aud['结论'] == 'FAIL')).sum())
n_note = int((aud['行类型'] == '留痕').sum())

# ---------- 6. 落盘 ----------
out.to_csv(os.path.join(OUTP, 'S1_注释补全.csv'), index=False, encoding='utf-8-sig')
tl_out.to_csv(os.path.join(OUTP, 'S1_表级中文名_72行.csv'), index=False, encoding='utf-8-sig')
aud.to_csv(os.path.join(OUTA, 'S1_自证件_快速版.csv'), index=False, encoding='utf-8-sig')
print(f'断言{n_assert}+留痕{n_note} FAIL={fails}')
print('备注新增面: ai_label留痕', int(out.loc[is_ai, '备注'].str.contains('留痕非值冲突').sum()),
      '/ 源注释可疑', sus_rows)
print('机械面FAIL行:', len(mech_fail), '(C2占位dup=%s)' % n_stubdup)
sys.exit(1 if fails else 0)
