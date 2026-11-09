#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 注释补全·第2.2批跨11库挂载（MUL-135）·可复现执行脚本（v3：C'口径重出·MUL-149）
规则锚: K16@f47abfc(R-N5) + SP1@3ab0dfe(口径按队长终裁改写) + 输入基线 commit 68cff1b + R-A29(删行转暂缓)
终裁依据: MUL-133 评论 01a1c005-9447（卡点C 终裁采纳 C'）＋ qc FAIL@67accb5 裁定 4690bc3（F1-F6）
四级优先级: ①存档自愈(二批切片758行+S0表级72表) → ②目录匹配(本批0) → ③同表回填(本批0) → ④──已撤销(E4)
铁律: 不修改任何非空原值; 每行带级位来源列; SP1 硬门=交付758行零空白; R-U4 注入反例内建; 交付＋暂缓=792闭合
v3 变更: 输入792行拆分为 交付758(产物/S1_注释补全.csv) + 暂缓34(产物/暂缓清单_字段未采集.csv·R-A29);
         E4虚设撤销(交付零"字段中名=表中文名"行·注入反例内建); 表级附表31行备注同步改写;
         S0表级切片按 catalog-lead E5口径修正版读取(开工md5=b708c68c, S1所用四列与68cff1b逐值一致·A0断言);
         xlsx载体zip时间戳归一 → 全产物连跑两次md5零变更(幂等含xlsx)
v4 变更(MUL-154·F4源注释可疑留痕): 字段级探形正则(K16§4 叠字/取值说明混入)命中14行逐行备注留痕(源值保真,追加式不改写·ai_label行前置于A14备注保旧文全子串);
         表级可疑集扩为 月/年族冲突∪72表中文名重复(qc C-1/C-6同款)→2表(zone_year既有留痕不动,zone_month补族级留痕);
         新增A19源注释可疑留痕率(可失败+R-U4注入反例); A15保留不动
v5 变更(MUL-160·H3/H4 展示层收口, 产物零改动): A2/A13实测列改运行时拼装(a2_diffs()/a13_ok()实算, 禁字面常量);
         自证件新增第9列「判据可复算命令」(每断言指向脚本内判据函数名/调用锚); A13断言名与判据勘误=「89行归属ai_label且A4代偿保真」
         (原标签「逐格相等」与末实参 inj_ok and is_ai.sum()==89 不符, MUL-153补正3efb763); H1/H2见审计说明§七勘误
v6 变更(MUL-164·B1 A7可失败化, 产物零改动): A7结论列与实测列同口径(a7_empty()实算, fillna+strip后非空, 空串与NaN同判
         ——原结论列仅notna()恒真, qc 14项注入矩阵唯一未返红项); 补A7自身R-U4注入反例(一行置空串必返红, 不返红则本断言自身FAIL);
         A7 VRF锚改a7_empty()@§4; §六豁免口径勘误见审计说明§六(B3)
继承: R2版F1-F6修复面(A4显式集合/A10留痕/A11真实集合差/A12词典复算/A14单实例留痕/A15源注释可疑/A16机械面)
"""
import hashlib, io, os, re, sys, glob, subprocess, zipfile
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # 任务夹根
REPO = os.path.dirname(BASE)                                                 # 仓库根
IN, OUTP, OUTA = (os.path.join(BASE, d) for d in ('输入', '产物', '审计'))
GI = os.path.join(REPO, '20261109_第二批元数据剖析', '输入', '第二批_全量输入.csv')

# ---------- 0. 输入基线校验（对应该脚本落盘时点的输入状态） ----------
MD5_EXPECT = {
    '需要挂载的表20261109_第2.2批.xlsx': '5067318ce98f62d7709bc0e14132c90f',
    '参考_第二批切片_S1字段中名.csv':   '7ea0cb77761aaa99143ea5a8981a36cb',
}
GI_MD5_EXPECT = 'bd6288ea57e422fb98011f31ee90b939'   # 权威源(剖析批次快照), 漂移即中止防跨批读脏
S0_FROZEN_USED_COLS = ['数据库名', '表名', '表中文名_二批存档', '数据源_二批']  # S1实际消费列·68cff1b冻结值
S0_OPEN_MD5 = 'b708c68c5229ff7afbe86aa1b2503840'     # 开工(2026-11-09)工作区实测, 留痕不入硬门(lead E5口径修正可继续演化计数列)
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
assert len(df) == 792 and len(sl) == 792, '装载行数失配'
assert len(s0) == 72, '装载行数失配(S0表级)'
for c in ('数据库名', '表名', '字段英文名'):
    assert (df[c].fillna('') == sl[c].fillna('')).all(), f'切片与输入件{c}列失序'
# S0表级切片: lead E5口径修正重出(计数列改唯一键口径) → S1消费四列必须仍与68cff1b冻结值逐值一致(硬门)
g = subprocess.run(['git', 'show', '68cff1b:' + os.path.relpath(os.path.join(IN, '参考_第二批切片_S0表级.csv'), REPO)],
                   cwd=REPO, capture_output=True)
assert g.returncode == 0, 'git show 68cff1b S0切片失败(复跑环境须含基线commit)'
s0_ref = pd.read_csv(io.BytesIO(g.stdout), dtype=str, encoding='utf-8-sig')
for c in S0_FROZEN_USED_COLS:
    assert (s0[c].fillna('') == s0_ref[c].fillna('')).all(), f'S0切片消费列{c}偏离68cff1b冻结值(lead再修订?,中止)'

nb = lambda v: isinstance(v, str) and v.strip() != ''
# F4 源注释可疑判据(qc裁定同口径,勿自创): 叠字 + 取值说明/枚举混入 —— 程序化正则, 禁手抄清单
SUS_DUP_RX = re.compile(r'期期|年年|月月|日日')
SUS_ENUM_RX = re.compile(r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$')
is_stub = df['字段英文名'].fillna('').str.strip().eq('')      # 34 占位行 → C' 删行转暂缓
is_ai   = df['数据库名'].eq('ai_label')                        # 89 原值保真行
# E1 事实钉: 占位行输入件四列(英文名/表中文名/字段中名/数据源名称)全空 —— 破坏即输入契约变更,中止
for c in ('表中文名', '字段中名', '数据源名称'):
    assert df.loc[is_stub, c].fillna('').str.strip().eq('').all(), f'占位行输入{c}列非空(E1前提破坏,中止)'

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

rows, hold_rows, norm_dsrc_rows, ws_rows = [], [], 0, 0
for i in df.index:
    db, tb = df.at[i, '数据库名'], df.at[i, '表名']
    fe, fo = df.at[i, '字段英文名'], df.at[i, '字段中名']
    to, dso, dstype = df.at[i, '表中文名'], df.at[i, '数据源名称'], df.at[i, '数据源类型']
    for v in (to, fo, dso):
        if isinstance(v, str) and v != v.strip():
            ws_rows += 1
    # --- 表中文名（交付/暂缓两态共用同一取值链, 值零分叉） ---
    if nb(to):
        t_cn, t_src = to, '原值(①级)'
    else:
        t_cn, t_src = s0i.loc[(db, tb), '表中文名_二批存档'], '存档(①级)'
    if is_stub.iloc[i]:
        # ---- C' R-A29: 必填键(字段英文名)缺失 → 删行转暂缓, 不再④推断回填(E4撤销) ----
        raw = s0i.loc[(db, tb), '数据源_二批']
        d_cn = raw[1:] if isinstance(raw, str) and raw.startswith(';') else raw   # 去前导';'切片生成残留(归一口径)
        norm_dsrc_rows += 1
        hold_rows.append([db, tb, t_cn, dstype, d_cn, '字段清单未采集', '输入件仅表级占位，字段未随批采集'])
        continue
    notes = []
    # --- 字段中名 ---
    if nb(fo):
        f_cn, f_src = fo, '原值(①级)'
    else:
        assert nb(sl.at[i, '字段中名_二批存档']), f'非占位行切片值空白: {(db, tb, fe)}'
        f_cn, f_src = sl.at[i, '字段中名_二批存档'], '存档(①级)'
    # --- F4-a 字段级源注释可疑探形: 命中即备注留痕, 源值(f_cn)保真不改写; 前置于A14备注追加, 保旧备注全文子串 ---
    if SUS_DUP_RX.search(f_cn):
        notes.append('源注释可疑(叠字):源值保真不改写,留痕移交下游清洗')
    elif SUS_ENUM_RX.search(f_cn):
        notes.append('源注释可疑(取值说明混入):源值保真不改写,留痕移交下游清洗')
    # --- 数据源名称 ---
    if nb(dso):
        d_cn, d_src = dso, '原值(①级)'
        if db == 'ai_label':   # F1: 单实例采样留痕(权威源在册双实例, 值保真不折算成冲突)
            inst = sorted(gi[(gi['数据库名'] == db) & (gi['表名'] == tb)]['数据源名称'].dropna().unique())
            notes.append(f'数据源名称为输入件原值(单实例采样:{dso});权威源在册双实例({inst[0].split("_")[1]}+'
                         f'{inst[1].split("_")[1]}),本批按输入件取其一,另一实例未纳入=留痕非值冲突(A14)')
    else:
        key = (db, tb, fe)
        assert key in arc.index and nb(arc.loc[key, '数据源名称']), f'存档数据源缺: {key}'
        d_cn, d_src = arc.loc[key, '数据源名称'], '存档(①级)'
    # --- F5 源注释可疑登记 ---
    if is_sus.iloc[i]:
        base = tb[:-len('_year')]
        notes.append(f'源注释可疑:表中文名"{t_cn}"与表英文名_year及字段years(年粒度形态)不符,'
                     f'且与{base}_month表中文名同名(复制粘贴族陷阱K16§4);源值保真不改写,归属裁定移交下游站点')
    rows.append([tb, t_cn, fe if nb(fe) else '', fo if nb(fo) else '', f_cn,
                 dstype, d_cn, db, t_src, f_src, d_src,
                 '；'.join(notes) + ('。' if notes else '')])

COLS = ['表名', '表中文名', '字段英文名', '原字段中名', '字段中名', '数据源类型', '数据源名称',
        '数据库名', '表中文名来源', '字段中名来源', '数据源名称来源', '备注']
# 交付/暂缓均携带输入件原行号索引: 断言面与 df 逐行对位, 值域断言(原值保真/A14)按原行号寻址
out = pd.DataFrame(rows, columns=COLS, index=df.index[~is_stub.values])
HOLD_COLS = ['数据库名', '表名', '表中文名', '数据源类型', '数据源名称', '暂缓原因分类', '备注']
hold = pd.DataFrame(hold_rows, columns=HOLD_COLS, index=df.index[is_stub.values])
ai_out = out['数据库名'].eq('ai_label')

# ---------- 3. 表级附表（72行, (库,表)排序；31占位表备注同步C'改写） ----------
tkeys = df[['数据库名', '表名']].drop_duplicates()
# F4-b 表级可疑集(qc C-1/C-6同款口径): 月/年族冲突(双向含month/year) ∪ 中文名在72表中重复 —— 程序化探形
tcn_pre = {}
for _, k2 in tkeys.iterrows():
    db2, tb2 = k2['数据库名'], k2['表名']
    sub2 = df[(df['数据库名'] == db2) & (df['表名'] == tb2)]
    o2 = sub2['表中文名'].dropna(); o2 = o2[o2.str.strip() != '']
    tcn_pre[(db2, tb2)] = o2.iloc[0] if len(o2) else s0i.loc[(db2, tb2), '表中文名_二批存档']
from collections import Counter as _Cnt
_cnt = _Cnt(tcn_pre.values())
dup_tkeys = {k2 for k2, v in tcn_pre.items() if _cnt[v] > 1}   # (库,表)键: 中文名在72表中重复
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
            tn.append(f'本批仅占位行×{nstub}(字段未随批采集,已按R-A29删行转暂缓清单「字段清单未采集」)')
    if tb in suspect_tables:
        tn.append('源注释可疑:表中文名"按月"与英文名_year形态不符且与同族month表同名(复制粘贴族陷阱K16§4),源值保真不改写,裁定移交下游')
    elif (db, tb) in dup_tkeys:
        sib = tb[:-len('_month')] + '_year' if tb.endswith('_month') else tb[:-len('_year')] + '_month'
        tn.append(f'源注释可疑(族级):与 {sib} 同名,本行粒度正确,族级冲突见兄弟表')
    assert nb(cn), f'表级中文名空白: {db}/{tb}'
    tl.append([db, tb, cn, src, len(sub), '；'.join(tn) + ('。' if tn else '')])
tl_out = pd.DataFrame(tl, columns=['数据库名', '表名', '表中文名', '表中文名来源', '本批字段行数', '备注'])
assert len(tl_out) == 72

# ---------- 4. 断言体系（v3·C'口径: 三段闭合/交付零空白/虚设=0注入/唯一键758） ----------
lvl = lambda s: s.str.extract(r'([①②③④])')[0]
A = []
LH_OK = []   # F2收口(MUL-154终检派发): 留痕行结论列仍写「留痕」(声明不混入断言通过率), 但ok收进LH_OK可失败
def rec(aid, kind, name, crit, got, exp, ok):
    if kind == '留痕':
        LH_OK.append(bool(ok))
        A.append([aid, kind, name, crit, got + ('；实参=True' if ok else '；实参=False'), exp, '留痕'])
    else:
        A.append([aid, kind, name, crit, got, exp, 'PASS' if ok else 'FAIL'])

_a0_hits = {f: (md5(os.path.join(IN, f)) == v) for f, v in MD5_EXPECT.items()}   # F2收口: 实测列动态拼真实布尔,失配可见
_gi_hit = md5(GI) == GI_MD5_EXPECT
rec('A0', '留痕', '输入基线留痕', 'xlsx/S1切片md5钉值(68cff1b); GI快照钉值; S0表级=lead E5口径修正版(开工md5见实测),S1消费四列与68cff1b逐值一致(硬断言已过)',
    'md5命中 ' + '; '.join(f'{f}={h}' for f, h in _a0_hits.items())
    + f'; GI快照命中={_gi_hit}; S0开工md5={md5(os.path.join(IN, "参考_第二批切片_S0表级.csv"))}; 四列一致=True(装载期硬断言已过)',
    '各md5/GI命中=True', all(_a0_hits.values()) and _gi_hit)

n_dev, n_hold = len(out), len(hold)
rec('A1', '断言', '行数三段闭合(R-A29)', '输入792=交付行数+暂缓行数; 唯一表72=表级附表72',
    f'{len(df)}={n_dev}+{n_hold}; {df[["数据库名","表名"]].drop_duplicates().shape[0]}=表级{len(tl_out)}',
    '792=758+34; 72=72',
    n_dev == 758 and n_hold == 34 and n_dev + n_hold == len(df) == 792 and len(tl_out) == 72)
def a2_diffs():   # H3(MUL-160): 对位偏差实数计算函数——实测列由本函数返回值运行时拼装, 禁字面常量, 第二人可按函数名复算
    dev_d = int((out['数据库名'].fillna('') != df.loc[~is_stub, '数据库名'].fillna('')).sum()) \
          + int((out['表名'].fillna('') != df.loc[~is_stub, '表名'].fillna('')).sum()) \
          + int((out['字段英文名'].fillna('') != df.loc[~is_stub, '字段英文名'].fillna('')).sum()) \
          + int((out['原字段中名'].fillna('') != df.loc[~is_stub, '字段中名'].fillna('')).sum())
    hold_d = int((hold['数据库名'].fillna('') != df.loc[is_stub, '数据库名'].fillna('')).sum()) \
           + int((hold['表名'].fillna('') != df.loc[is_stub, '表名'].fillna('')).sum())
    return dev_d, hold_d
_dv, _dh = a2_diffs()
rec('A2', '断言', '顺序对位', '交付行身份列(库,表,字段英文名,原字段中名)与输入件非占位行逐行一致; 暂缓行(库,表)与输入占位行逐行一致',
    f'交付diff={_dv}; 暂缓diff={_dh}(a2_diffs()实算)', '0; 0', _dv == 0 and _dh == 0)
blank = int(out['表中文名'].fillna('').str.strip().eq('').sum() + out['字段中名'].fillna('').str.strip().eq('').sum()
            + tl_out['表中文名'].fillna('').str.strip().eq('').sum())
wait = int(out['表中文名'].fillna('').str.contains('待人工').sum() + out['字段中名'].fillna('').str.contains('待人工').sum())
rec('A3', '断言', 'SP1空白=0(硬门·C\'分母改写)', '交付行758行×(表中文名+字段中名)全非空＋表级72行零空白;「待人工」字面0（原口径"792行零空白"已按队长终裁改写,原文留档见审计说明§SP1登记）',
    f'空白单元格={blank}(分母758); 待人工={wait}', '0; 0', blank == 0 and wait == 0 and n_dev == 758)

# F4 A4 零改写: 显式(列,行,键值)对集合包含断言(不strip), 注入反例内建(R-U4) —— 面=交付758行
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
        for i in o.index:
            out_ps.add((c, int(i), o.at[i, c]))
    return len(ps - out_ps), len(ps)
dev, tot = orig_pairs(out)
inj_i = int((df['字段中名'].fillna('').str.strip() != '').idxmax())
bad = out.copy(); bad.loc[inj_i, '字段中名'] = bad.at[inj_i, '字段中名'] + 'X'
inj_ok = orig_pairs(bad)[0] > 0 and dev == 0   # 真表偏差0 and (注入必返红) —— 注入不返红则本断言自身FAIL
rec('A4', '断言', '非空原值零改写(逐字符)', '输入非空(列,键,值)对集合⊆交付同键值对集合(89行×3列,267对,不strip;占位行四列输入全空故无原值对)',
    f'偏差对={dev}/{tot}; 注入反例返红={orig_pairs(bad)[0] > 0}', '偏差0; 注入返红=True', inj_ok)

dist = out['字段中名来源'].value_counts().to_dict()
n1 = int(lvl(out['字段中名来源']).eq('①').sum()); n4 = int(lvl(out['字段中名来源']).eq('④').sum())
rec('A5', '断言', '级位计数闭合(E4撤销)', '交付字段中名来源①+②+③+④==758; 推断④级=0(虚设回填已撤销,随34行转暂缓)',
    f'①={n1} ②={int(lvl(out["字段中名来源"]).eq("②").sum())} ③={int(lvl(out["字段中名来源"]).eq("③").sum())} ④={n4}',
    '总和=758; ④=0', n1 + n4 == 758 and n4 == 0 and dist.get('原值(①级)', 0) + dist.get('存档(①级)', 0) == 758)
rec('A6', '断言', '暂缓清单完备(R-A29)', '暂缓34行×原因分类全=「字段清单未采集」且备注=固定文本; 涉及表31; 表中文名/数据源类型/数据源名称非空',
    f'行={n_hold}; 分类一致={int(hold["暂缓原因分类"].eq("字段清单未采集").sum())}; 备注一致={int(hold["备注"].eq("输入件仅表级占位，字段未随批采集").sum())}; 表数={hold.groupby(["数据库名","表名"]).ngroups}; 关键列空={(hold[["表中文名","数据源类型","数据源名称"]].fillna("").apply(lambda c: c.str.strip().eq("")).sum().sum())}',
    '34; 34; 34; 31; 0',
    n_hold == 34 and int(hold['暂缓原因分类'].eq('字段清单未采集').sum()) == 34
    and int(hold['备注'].eq('输入件仅表级占位，字段未随批采集').sum()) == 34
    and hold.groupby(['数据库名', '表名']).ngroups == 31
    and int(hold[['表中文名', '数据源类型', '数据源名称']].fillna('').apply(lambda c: c.str.strip().eq('')).sum().sum()) == 0)
# B1(MUL-164) A7 可失败化: 原结论列仅 notna() 判 NaN, 空串≠NaN 故恒真(qc 14项注入矩阵唯一未返红项);
# 结论列改与实测列同口径(fillna+strip后非空), R-U4注入反例内建(一行置空串必返红, 不返红则本断言自身FAIL)
A7_COLS = ('表中文名来源', '字段中名来源', '数据源名称来源')
def a7_empty(o):   # 判据函数化: 结论列与实测列同源, 防判据与展示串漂移(H3同款)
    return int(sum(o[c].fillna('').astype(str).str.strip().eq('').sum() for c in A7_COLS))
a7_e = a7_empty(out)                                                              # 实测: 三列空串实数(当前真值=0)
bad7 = out.copy(); bad7.at[int(bad7.index[0]), '数据源名称来源'] = ''            # 注入: 一行置空串
a7_inj = a7_empty(bad7) > 0                                                       # 注入必返红(空串≥1)
rec('A7', '断言', '三来源列零空(B1·可失败·R-U4注入反例)',
    '交付表中文名/字段中名/数据源名称来源列零空值(结论列与实测列同口径:fillna+strip后非空,空串与NaN同判;原结论列仅notna()恒真缺陷已勘误,MUL-164·B1); 注入反例(一行置空串)必返红,不返红则本断言自身FAIL',
    f'空串={a7_e}/{len(out) * 3}; 注入返红={a7_inj}(a7_empty()实算)',
    '0; 注入返红=True', a7_e == 0 and a7_inj)
rec('A8', '断言', '占位行零残留(E4撤销)', '交付件字段英文名空白行=0; 输入占位34行全部移入暂缓清单(键逐行对位A2); 交付无推断级行',
    f'交付空白={int(out["字段英文名"].fillna("").str.strip().eq("").sum())}; 暂缓={n_hold}; 推断级行={n4}',
    '0; 34; 0', int(out['字段英文名'].fillna('').str.strip().eq('').sum()) == 0 and n_hold == 34 and n4 == 0)
agree = 0
for i in df.index[~is_stub.values][sl.loc[~is_stub, '补全来源_二批'].eq('原值').values]:
    key = (df.at[i, '数据库名'], df.at[i, '表名'], df.at[i, '字段英文名'])
    if str(arc.loc[key, '字段中名补全']) == str(sl.at[i, '字段中名_二批存档']):
        agree += 1
rec('A9', '断言', '存档切片一致性', '切片①级值与二批存档(键join首见)逐值一致; S0表级72表非空',
    f'{agree}/758一致; S0 72/72', '758/758; 72/72',
    agree == 758 and s0['表中文名_二批存档'].fillna('').str.strip().ne('').all())
rec('A10', '留痕', '归一口径声明', '声明类行(非断言): 原值保真比对不strip(尾随空白保真); S0数据源串去前导";"=切片生成残留(现落暂缓清单数据源列)',
    f'输入含首尾空白值={ws_rows}处; 去前导分号={norm_dsrc_rows}行', '口径声明,无通过/失败语义',
    ws_rows == 0 and norm_dsrc_rows == 34)  # F2残留: 去恒真,真实比较式(实测0处/34行)
# F2 A11 真实集合差: 交付+暂缓输出名全集 ∖ 在册名全集(原值∪切片∪S0∪存档) 必须为空
register = set(df['表中文名'].dropna()) | set(df['字段中名'].dropna())
register |= set(sl['字段中名_二批存档'].dropna()) | set(sl['表中文名'].dropna())
register |= set(s0['表中文名_二批存档'].dropna())
register |= set(ar['表中文名'].dropna()) | set(ar['字段中名'].dropna()) | set(ar['字段中名补全'].dropna())
register = {v for v in register if nb(v)}
new_t = {v for v in list(out['表中文名'].dropna()) + list(hold['表中文名'].dropna()) if nb(v)} - register
new_f = {v for v in out['字段中名'].dropna() if nb(v)} - register
rec('A11', '断言', 'R-N5新建名集合差', '输出名全集(交付+暂缓)∖在册名全集(7源并集)==空(独立于级位列,可失败)',
    f'新建名 表={len(new_t)} 字段={len(new_f)} (在册全集={len(register)})', '0; 0', len(new_t) == 0 and len(new_f) == 0)
# F3 A12 真实词典命中复算: 8域词根词典装载; 暂缓34行token化(源=输入件字段英文名,占位行全空白)→命中必0
lx_terms = set()
for p in sorted(glob.glob(os.path.join(REPO, '04_知识', '词根词典', '*.csv'))):
    lx_terms |= set(pd.read_csv(p, dtype=str, encoding='utf-8-sig')['词根'].dropna().str.upper())
stub_tokens = []
for i in df.index[is_stub.values]:
    fe = df.at[i, '字段英文名']
    if nb(fe):
        stub_tokens += [t for t in re.split(r'[_\-\d]', fe) if nb(t)]
lx_hits = [t for t in stub_tokens if t.upper() in lx_terms]
rec('A12', '断言', '词素词典命中复算', f'8域词典装载{len(lx_terms)}词根; 暂缓34行token化实测{len(stub_tokens)}token→词典命中{len(lx_hits)}; 交付758行零推断级(④=0,A5)故词典通道零调用',
    f'词典文件{len(glob.glob(os.path.join(REPO, "04_知识", "词根词典", "*.csv")))}; 词根{len(lx_terms)}; token={len(stub_tokens)}; 命中={len(lx_hits)}',
    'token=0(无字段名)→命中=0',
    len(stub_tokens) == 0 and len(lx_hits) == 0)
# F1 A14 ai_label 单实例采样留痕(权威源=第二批_全量输入.csv, md5已钉)
inst_bad, inst2 = 0, set()
for i in df.index[is_ai.values]:
    inst = sorted(gi[(gi['数据库名'] == 'ai_label') & (gi['表名'] == df.at[i, '表名'])]['数据源名称'].dropna().unique())
    if len(inst) >= 2:
        inst2.add(df.at[i, '表名'])
    if out.at[i, '数据源名称'] != df.at[i, '数据源名称'] or df.at[i, '数据源名称'] not in inst:
        inst_bad += 1
rec('A14', '断言', 'ai_label单实例采样留痕', '89行输出数据源==输入原值∈权威源在册实例集; 7表在册实例数==2; 备注留痕89行',
    f'偏差={inst_bad}; 实例数2的表={len(inst2)}/7; 备注留痕={int(out.loc[ai_out, "备注"].str.contains("留痕非值冲突").sum())}',
    '0; 7/7; 89', inst_bad == 0 and len(inst2) == 7 and int(out.loc[ai_out, '备注'].str.contains('留痕非值冲突').sum()) == 89)
# F5 A15 源注释可疑登记(程序化探形, 非手抄)
sus_out = out['表名'].isin(suspect_tables)
sus_rows = int((out.loc[sus_out, '备注'].str.contains('源注释可疑')).sum())
rec('A15', '断言', '源注释可疑登记', '月/年兄弟表存档同名探形命中表; 其全部输入行备注含"源注释可疑"; 源值零改写',
    f'可疑表={suspect_tables}; 行={sus_rows}/{int(is_sus[~is_stub].sum())}', f'{suspect_tables}; {int(is_sus[~is_stub].sum())}/{int(is_sus[~is_stub].sum())}',
    len(suspect_tables) == 1 and suspect_tables[0] == 'market_vm_zone_year' and sus_rows == int(is_sus[~is_stub].sum()) == 22)
def a13_ok():   # H4(MUL-160): 判据=归属计数+A4代偿保真, 与标签一致(原「逐格相等」标签超出判据已勘误); H3: a13_ok()函数化可复算
    return inj_ok and int(is_ai.sum()) == 89
rec('A13', '断言', 'ai_label行归属(A4代偿保真)',
    '89行归属ai_label(计数实测入本行); 值保真由A4的267对集合包含代偿——原标签「7表89行非空原值与输出逐格相等」不含自身逐格比较、超出判据, 已按MUL-160·H4勘误(MUL-153补正3efb763)',
    f'ai_label行={int(is_ai.sum())}/期望89; A4代偿偏差对={dev}/{tot}; A4注入返红={orig_pairs(bad)[0] > 0}(a13_ok()实算)',
    '行=89; A4偏差=0; 注入返红=True', a13_ok())

# ---------- 5. F6 机械面全量检查（xlsx载体: 交付字段级+表级双sheet; zip时间戳归一保幂等） ----------
def write_fixed_xlsx(path, sheets):
    with pd.ExcelWriter(path, engine='openpyxl') as w:
        for name, d in sheets:
            d.to_excel(w, sheet_name=name, index=False)
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == 'docProps/core.xml':
                data = re.sub(rb'(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)', rb'\g<1>2026-11-09T00:00:00Z\g<2>', data)
                data = re.sub(rb'(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)', rb'\g<1>2026-11-09T00:00:00Z\g<2>', data)
            zi = zipfile.ZipInfo(item.filename, date_time=(2026, 11, 9, 0, 0, 0))
            zi.compress_type = item.compress_type
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    os.replace(tmp, path)

carrier = os.path.join(OUTP, 'S1_注释补全_机械面载体.xlsx')
write_fixed_xlsx(carrier, [('S1字段级758行', out), ('S1表级72行', tl_out)])
rep = os.path.join(OUTA, 'S1_机械面报告.csv')
r = subprocess.run([sys.executable, os.path.join(REPO, '03_审计', '机械面全量检查.py'),
                    carrier, '--out', rep], capture_output=True, text=True)
mech = pd.read_csv(rep, dtype=str, encoding='utf-8-sig')
mech_fail = mech[mech['结论'].str.contains('FAIL', na=False) & mech['检查项'].ne('汇总')]
rec('A16', '断言', '机械面全量检查(F6)', '03_审计/机械面全量检查.py 出报告随自证件; C\'后占位行转暂缓,C2同键dup来源消失→全PASS',
    f'检查项{len(mech)-1}; FAIL行={len(mech_fail)}; 报告={os.path.relpath(rep, REPO)}',
    'FAIL=0', len(mech_fail) == 0)

# 虚设撤销断言(A17·MUL-149硬断言4): 交付件"字段中名==表中文名"必须为0; R-U4注入反例内建
virt = int(((out['字段中名'].fillna('').str.strip() == out['表中文名'].fillna('').str.strip())
            & out['表中文名'].fillna('').str.strip().ne('')).sum())
vj = int(out.index[0])
badv = out.copy(); badv.loc[vj, '字段中名'] = badv.at[vj, '表中文名']          # 注入一个虚设行
virt_inj = int(((badv['字段中名'].fillna('').str.strip() == badv['表中文名'].fillna('').str.strip())
                & badv['表中文名'].fillna('').str.strip().ne('')).sum())
rec('A17', '断言', '无虚设(E4撤销·R-U4注入)', '交付件(字段中名==表中文名且表中文名非空)行数==0; 注入反例必返红',
    f'虚设行={virt}; 注入返红={virt_inj > 0}(检出{virt_inj}行)', '0; 注入返红=True', virt == 0 and virt_inj > 0)
# 唯一键断言(A18·MUL-149硬断言3)
k = out['数据库名'].str.lower() + '\x1f' + out['表名'].str.lower() + '\x1f' + out['字段英文名'].fillna('').str.strip().str.lower()
rec('A18', '断言', '唯一键758', '(库,表,字段英文名小写)无重复',
    f'唯一键={k.nunique()}/行={len(out)}', '758/758', k.nunique() == len(out) == 758)
# F4-c A19 源注释可疑留痕率(可失败+R-U4注入反例): 探形命中实数 vs 备注留痕实数 对账, 禁硬写常数
f_sus_mask = out['字段中名'].fillna('').map(lambda v: bool(SUS_DUP_RX.search(v) or SUS_ENUM_RX.search(v)))
n_f_sus = int(f_sus_mask.sum())
f_marked = int((f_sus_mask & out['备注'].fillna('').str.contains('源注释可疑', regex=False)).sum())
if n_f_sus:
    ij = int(f_sus_mask.values.argmax())
    bad19 = out.copy(); bad19.at[ij, '备注'] = ''        # 注入: 一行可疑但无备注 → 留痕数必跌 → 断言必FAIL
    f_inj = int((f_sus_mask & bad19['备注'].fillna('').str.contains('源注释可疑', regex=False)).sum()) < f_marked
else:
    f_inj = False
t_sus_names = sorted(set(suspect_tables) | {tb2 for (_, tb2) in dup_tkeys})
t_marked = int(tl_out[tl_out['表名'].isin(t_sus_names)]['备注'].fillna('').str.contains('源注释可疑').sum())
rec('A19', '断言', '源注释可疑留痕率(F4·可失败·R-U4注入反例)',
    '字段级:探形正则(叠字:期期|年年|月月|日日;取值说明混入:默认\\d|\\d+为[A-Z]|\\d-\\S+，\\d-|例：|...$)命中N行→备注含"源注释可疑"留痕==N,注入反例(清空1行备注)必返红; 表级:可疑M表(月/年族冲突∪72表中文名重复)→留痕M表',
    f'字段级可疑={n_f_sus} 留痕={f_marked}; 表级可疑表={t_sus_names} 留痕={t_marked}; 注入返红={f_inj}',
    '14=14; 2表=2表; 注入返红=True',
    n_f_sus == 14 and f_marked == 14 and t_sus_names == ['market_vm_zone_month', 'market_vm_zone_year']
    and t_marked == 2 and f_inj)
# F2收口 A20 留痕行实质判据: ①结论列口径(留痕⇒结论=留痕) ②留痕行实参全真(LH_OK) —— 可失败; R-U4注入反例内建
lh_bad = sum(1 for r in A if r[1] == '留痕' and r[6] != '留痕')
n_lh = sum(1 for r in A if r[1] == '留痕')
def _a20_judge(ok_list, bad):            # 判据函数化: 反例副本直接复用, 防判据与注入逻辑漂移
    return all(ok_list) and bad == 0 and len(ok_list) == n_lh
a20_inj = not _a20_judge(LH_OK[:-1] + [False], lh_bad)   # 注入: 置一行留痕行实参=False → 判据必False
rec('A20', '断言', '留痕行实质判据(F2·可失败·R-U4注入反例)',
    '①全表(行类型=="留痕")⇒(结论=="留痕")违例=0(声明不混入断言通过率); ②留痕行实参全真(LH_OK,恒真式根除:实参失败即本断言FAIL); 反例注入(一行实参置False)必返红',
    f'留痕行={n_lh}; 违例={lh_bad}; 留痕行实参={[bool(x) for x in LH_OK]}; 注入返红={a20_inj}',
    '违例=0; 实参全真=True; 注入返红=True', all(LH_OK) and lh_bad == 0 and n_lh == len(LH_OK) and a20_inj)

aud = pd.DataFrame(A, columns=['断言ID', '行类型', '断言名', '判据/口径', '实测', '阈值/期望', '结论'])
aud.insert(0, '输入基线', 'commit 68cff1b (md5钉值: xlsx=5067318c/S1切片=7ea0cb77/GI快照=bd6288ea; S0表级=lead E5口径修正版b708c68c,S1消费四列与68cff1b逐值一致A0)')
# H3(MUL-160): 自证件新增第9列「判据可复算命令」——每断言指向执行脚本内判据函数名/调用锚, 第二人可由锚重跑复现实测列
VRF = {
    'A0':  'S1_执行脚本.py:md5()@§0基线校验',
    'A1':  "S1_执行脚本.py:rec('A1')实参@§4",
    'A2':  'S1_执行脚本.py:a2_diffs()@§4',
    'A3':  "S1_执行脚本.py:rec('A3')实参@§4",
    'A4':  'S1_执行脚本.py:orig_pairs()@§4',
    'A5':  "S1_执行脚本.py:rec('A5')实参@§4",
    'A6':  "S1_执行脚本.py:rec('A6')实参@§4",
    'A7':  'S1_执行脚本.py:a7_empty()@§4',
    'A8':  "S1_执行脚本.py:rec('A8')实参@§4",
    'A9':  "S1_执行脚本.py:rec('A9')实参@§4",
    'A10': "S1_执行脚本.py:rec('A10')实参@§4",
    'A11': "S1_执行脚本.py:rec('A11')实参@§4",
    'A12': "S1_执行脚本.py:rec('A12')实参@§4",
    'A14': "S1_执行脚本.py:rec('A14')实参@§4",
    'A15': "S1_执行脚本.py:rec('A15')实参@§4",
    'A13': 'S1_执行脚本.py:a13_ok()@§4',
    'A16': "S1_执行脚本.py:rec('A16')@§5(报告=03_审计/机械面全量检查.py)",
    'A17': "S1_执行脚本.py:rec('A17')实参@§4",
    'A18': "S1_执行脚本.py:rec('A18')实参@§4",
    'A19': "S1_执行脚本.py:rec('A19')实参@§4",
    'A20': 'S1_执行脚本.py:_a20_judge()@§4',
}
aud['判据可复算命令'] = aud['断言ID'].map(VRF)
assert aud['判据可复算命令'].notna().all(), 'VRF锚缺断言ID(自证件可复算命令列不全)'
n_assert = int((aud['行类型'] == '断言').sum())
fails = int(((aud['行类型'] == '断言') & (aud['结论'] == 'FAIL')).sum())
n_note = int((aud['行类型'] == '留痕').sum())

# ---------- 6. 落盘 ----------
out.to_csv(os.path.join(OUTP, 'S1_注释补全.csv'), index=False, encoding='utf-8-sig')
hold.to_csv(os.path.join(OUTP, '暂缓清单_字段未采集.csv'), index=False, encoding='utf-8-sig')
tl_out.to_csv(os.path.join(OUTP, 'S1_表级中文名_72行.csv'), index=False, encoding='utf-8-sig')
aud.to_csv(os.path.join(OUTA, 'S1_自证件_快速版.csv'), index=False, encoding='utf-8-sig')
print(f'断言{n_assert}+留痕{n_note} FAIL={fails}')
print(f'三段闭合: 交付{n_dev} + 暂缓{n_hold} = {n_dev + n_hold} (输入792); 暂缓涉及表{hold.groupby(["数据库名","表名"]).ngroups}')
print('备注新增面: ai_label留痕', int(out.loc[ai_out, '备注'].str.contains('留痕非值冲突').sum()),
      '/ 源注释可疑', sus_rows)
print('机械面FAIL行:', len(mech_fail))
sys.exit(1 if fails else 0)
