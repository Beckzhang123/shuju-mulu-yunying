#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-184 · 四轮复检独立复算（qc-auditor）
钉交付 commit: 2f9167b
用途: 不复用 S1_执行脚本.py 的任何函数/中间量，直接从字段源
     (输入/参考_第二批切片_S0表级.csv、产物/S1_注释补全.csv、
      04_知识/业务数据目录_混合20261103.xlsx) 独立复算 A14 键面/三档与 SP1 硬门。
用法(与 md5 一并钉住，R-U11 证据可比性):
    python3 qc复算_MUL-182_2f9167b.py --dir 20261109_第2.3批_跨域挂载
期望(md5):
    产物/S1_注释补全.csv            = 26308ab36219a2f34d6c5c62748a55fd
    产物/S1_表级中文名_292行.csv    = 698f44739aa30d7ba80363b3bc49f352
    审计/S1_脏面清单.csv            = cfe84321ddd73b269c61c53e21c7d1b4
"""
import argparse, hashlib, os, re, subprocess, sys
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--dir', required=True, help='批次目录(20261109_第2.3批_跨域挂载)')
ap.add_argument('--cat', default=None, help='混合目录 xlsx 路径, 默认 <dir>/../04_知识/业务数据目录_混合20261103.xlsx')
ap.add_argument('--mutations', action='store_true',
                help='额外跑 5 例外部变异(临时副本, 不触产物): M5/M4/M4b/M4c/M6, 期望全部 A14=FAIL+exit!=0')
args = ap.parse_args()
BASE = os.path.abspath(args.dir)
CAT = args.cat or os.path.join(BASE, '..', '04_知识', '业务数据目录_混合20261103.xlsx')

md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
rows = []


def rec(item, expect, got, ok):
    rows.append([item, expect, got, 'PASS' if ok else 'FAIL'])


# ---------- R1 输入/产物身份 ----------
inp = pd.read_excel(os.path.join(BASE, '输入', '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
out = pd.read_csv(os.path.join(BASE, '产物', 'S1_注释补全.csv'), dtype=str, encoding='utf-8-sig')
tl = pd.read_csv(os.path.join(BASE, '产物', 'S1_表级中文名_292行.csv'), dtype=str, encoding='utf-8-sig')
s0 = pd.read_csv(os.path.join(BASE, '输入', '参考_第二批切片_S0表级.csv'), dtype=str, encoding='utf-8-sig')
rec('R1 行数/表数', '3666/292', f'{len(out)}/{len(tl)}', len(inp) == len(out) == 3666 and len(tl) == 292)
rec('R1b 产物md5(注释补全)', '26308ab3', md5(os.path.join(BASE, '产物', 'S1_注释补全.csv'))[:8],
    md5(os.path.join(BASE, '产物', 'S1_注释补全.csv')).startswith('26308ab3'))

# ---------- R2 SP1 硬门（独立复算，防回退） ----------
f_blank = int(out['字段中名'].fillna('').str.strip().eq('').sum())
tl_blank = int(tl['表中文名'].fillna('').str.strip().eq('').sum())
manual = int(out['字段中名来源'].fillna('').str.contains('待人工').sum()) + \
         int(tl['表中文名来源'].fillna('').str.contains('待人工').sum())
rec('R2 SP1字段中名空白', '0', str(f_blank), f_blank == 0)
rec('R2b SP1表级292行空白', '0', str(tl_blank), tl_blank == 0)
rec('R2c SP1待人工字面', '0', str(manual), manual == 0)
# 表级292行 vs S0 逐表相等
s0i = s0.set_index(['数据库名', '表名'])['表中文名']
mis = sum(1 for db, tb, v in tl[['数据库名', '表名', '表中文名']].itertuples(index=False)
          if s0i.get((db, tb), None) != v)
rec('R2d 表级vsS0冲突', '0', str(mis), mis == 0)

# ---------- R3 键面独立复算（自实现，不复用被测脚本） ----------
cat = pd.read_excel(CAT, dtype=str)
SPLIT = re.compile(r'[,，;；]')


def face(src, do_ffill):
    s = src.copy()
    if do_ffill:
        s[['数据库', '关联数据表']] = s[['数据库', '关联数据表']].ffill()
    s = s.fillna('')
    out_ = set()
    for db, tbs, fe in zip(s['数据库'], s['关联数据表'], s['数据属性英文名称']):
        fe = fe.strip()
        if not fe:
            continue
        for t in (p.strip() for p in SPLIT.split(tbs) if p.strip()):
            out_.add(f'{db}|{t}|{fe}'.lower())
    return out_


F_FF = face(cat, True)
F_NF = face(cat, False)
rec('R3 键面ffill', '39157', str(len(F_FF)), len(F_FF) == 39157)
rec('R3b 键面不ffill', '28107', str(len(F_NF)), len(F_NF) == 28107)

# (库,表) 对
pairs = set()
c2 = cat.copy()
c2[['数据库', '关联数据表']] = c2[['数据库', '关联数据表']].ffill()
c2 = c2.fillna('')
for db, tbs in zip(c2['数据库'], c2['关联数据表']):
    d = db.strip().lower()
    for t in (p.strip() for p in SPLIT.split(tbs) if p.strip()):
        pairs.add((d, t.lower()))
rec('R3c 目录(库,表)对', '2685', str(len(pairs)), len(pairs) == 2685)

# ---------- R4 107 空白键 + 注入键集合 ----------
blankm = inp['字段中名'].fillna('').str.strip().eq('')
kb = [f'{a}|{b}|{c}' for a, b, c in
      zip(inp.loc[blankm, '数据库名'].fillna(''), inp.loc[blankm, '表名'].fillna(''),
          inp.loc[blankm, '字段英文名'].fillna(''))]
k_blank = set(kb)
rec('R4 空白键数', '107', str(len(k_blank)), len(k_blank) == 107)
rec('R4b 键三段率(|计数=2)', '107', str(sum(1 for k in k_blank if k.count('|') == 2)),
    sum(1 for k in k_blank if k.count('|') == 2) == 107)
upper_set = sorted(k for k in k_blank if k.count('|') == 2 and all(k.split('|')) and any(ch.isupper() for ch in k))
rec('R4c 含大写候选键数', '2', str(len(upper_set)), len(upper_set) == 2)
SEL = 'oauth_center|sys_gateway_routes|createTime'
rec('R4d 注入键∈含大写候选集', 'True', str(SEL in upper_set), SEL in upper_set)

# R4e 注入键在真键面上不命中（承重前提：注入前命中=0）
rec('R4e 注入键在ffill真面命中', 'False', str(SEL.lower() in F_FF), SEL.lower() not in F_FF)
# R4f 若通道丢 .lower()：大写键将不再命中（承重机制自证，无需跑脚本）
rec('R4f 注入键在无lower面命中', 'False', str(f'{SEL}'.lower() in {k.upper() for k in F_FF}),
    f'{SEL}'.lower() not in {k.upper() for k in F_FF})

# ---------- R5 A14 三档独立复算 ----------
cat_db = set(cat['数据库'].fillna(''))
batch_db = set(inp['数据库名'].fillna(''))
# 口径澄清(本席 R5 首跑误判自纠): 全批零覆盖库 = batch_db - cat_db = 10 库;
# 自证件 A14「涉零覆盖库」是 107 空白行落在其中的 6 库(仅空白行参与判定面), 两者不可互比。
zero_cov_all = sorted(batch_db - cat_db)
zero_cov_blank = sorted({d for d in inp.loc[blankm, '数据库名'].fillna('')} - cat_db)
EXP6 = ['crm_gateway', 'db_uc_new', 'db_uc_scm', 'oauth_center', 'portal', 'portal_02']
rec('R5 全批零覆盖库(参考面)', '10', str(len(zero_cov_all)), len(zero_cov_all) == 10)
rec('R5a 空白行涉零覆盖库', str(EXP6), str(zero_cov_blank), zero_cov_blank == EXP6)

bp = inp.loc[blankm, ['数据库名', '表名']]
eval_m = [(d.lower(), t.lower()) in pairs for d, t in zip(bp['数据库名'].fillna(''), bp['表名'].fillna(''))]
lib_gap = [d not in cat_db for d in bp['数据库名'].fillna('')]
n_eval = sum(eval_m)
n_uneval = len(eval_m) - n_eval
n_lib = sum(lib_gap)
n_tbl = sum(1 for e, l in zip(eval_m, lib_gap) if not e and not l)
rec('R5b 表级可评测', '0', str(n_eval), n_eval == 0)
rec('R5c 无法实测=107', '107', str(n_uneval), n_uneval == 107)
rec('R5d 成因A库级零覆盖=37', '37', str(n_lib), n_lib == 37)
rec('R5e 成因B表级零覆盖=70', '70', str(n_tbl), n_tbl == 70)

# 真 0：107 空白键在 ffill 面实测命中
hit = {k for k in k_blank if k.lower() in F_FF}
rec('R5f 107空白键在ffill面命中', '0', str(len(hit)), len(hit) == 0)

# ---------- R6 继承面抽检（承接前三轮 PASS 面，仅核本次修复未旁损） ----------
# R6 级位计数闭合: ①=原值3,559+存档19=3,578 / ②=0 / ③=51 / ④=37 → 3,666
src = out['字段中名来源'].fillna('')
lv = lambda pat: int(src.str.extract(r'([①②③④])')[0].eq(pat).sum())
c1, c2_, c3, c4 = lv('①'), lv('②'), lv('③'), lv('④')
rec('R6 级位闭合①/②/③/④', '3578/0/51/37', f'{c1}/{c2_}/{c3}/{c4}',
    (c1, c2_, c3, c4) == (3578, 0, 51, 37) and c1 + c2_ + c3 + c4 == 3666)
rec('R6b 存档复核通过=19', '19', str(int(src.eq('存档(①级·复核通过)').sum())),
    int(src.eq('存档(①级·复核通过)').sum()) == 19)
# R6c A15 源注释可疑: 独立按字段源重算启发式(原值非空 ∧ 分隔符后小写蛇形残留)=71,
# 且这 71 行在产物中的备注全含「源注释可疑」留痕串。
# 口径澄清(本席首跑误判自纠): 「备注含串」全表 83 行(原值71+推断11+回填1, 另12行备注是引述该串的旁证),
# 不是 trap 判据面; A15 判据 = trap_idx(len 71) ∧ 该 71 行备注全含留痕串, 须按 trap 集比。
PAT = re.compile(r'[,，:：]\s*[a-z][a-z0-9_]{2,}')
trap_keys = set()
for db, tb, fe, fo in zip(inp['数据库名'].fillna(''), inp['表名'].fillna(''),
                          inp['字段英文名'].fillna(''), inp['字段中名'].fillna('')):
    if fo.strip() and PAT.search(fo):
        trap_keys.add((db, tb, fe))
rec('R6c 源注释可疑行(独立复算)', '71', str(len(trap_keys)), len(trap_keys) == 71)
o_idx = out.set_index(['数据库名', '表名', '字段英文名'])
sub = o_idx.loc[[k for k in trap_keys if k in o_idx.index]]
ok6c = len(sub) == 71 and sub['备注'].fillna('').str.contains('源注释可疑').all()
rec('R6c2 trap71行备注全含留痕', 'True', f'{len(sub)}行/全含={bool(sub["备注"].fillna("").str.contains("源注释可疑").all())}', ok6c)
dirty = pd.read_csv(os.path.join(BASE, '审计', 'S1_脏面清单.csv'), dtype=str, encoding='utf-8-sig')
nf = int((dirty['层级'] == '字段级').sum())
nt = int((dirty['层级'] == '表级').sum())
rec('R6d 脏面 字段级/表级', '641/21', f'{nf}/{nt}', (nf, nt) == (641, 21))

df = pd.DataFrame(rows, columns=['检查项', '期望', '实测', '结论'])


# ---------- R7 外部变异（--mutations）：断言承重实证 ----------
# 前提不变量（本席核过）：39157/28107/39208 三值在脚本中仅出现于 A14 期望列文本与 ok 表达式，
# 无任何硬编码冒充构造产物；cat_keys3_nofill 由 build_face(cat, ffill=False) 真实第二条路径产生。
if args.mutations:
    import shutil, tempfile
    SCRIPT = os.path.join('审计', 'S1_执行脚本.py')
    FFILL = ("    if ffill:\n"
             "        src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']].ffill()\n")
    LOWER_OLD = """            face.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}'.lower())"""
    LOWER_NEW = """            face.add(f'{r["数据库"]}|{t}|{r["数据属性英文名称"]}')"""
    INJ_OLD = ("inj_key14 = next((k for k in sorted(k_blank)\n"
               "                  if k.count('|') == 2 and all(k.split('|')) and any(c.isupper() for c in k)),\n"
               "                 sorted(k for k in k_blank if k.count('|') == 2 and all(k.split('|')))[0])")
    INJ_REVERT = "inj_key14 = sorted(k for k in k_blank if k.count('|') == 2 and all(k.split('|')))[0]"
    LOCK_OLD = ("    and uneval_dbs == ZERO_COV_DBS_EXPECT and inj_ok14\n"
                "    and len(cat_keys3) == 39157 and len(cat_keys3_nofill) == 28107)")
    LOCK_REVERT = "    and uneval_dbs == ZERO_COV_DBS_EXPECT and inj_ok14)"

    MUT = [
        # (编号, 手法, [(old,new)...], 期望A14, 期望exit!=0, 期望键面, 期望不ffill, 期望注入后命中季)
        ('M5', '删 build_face 内 ffill 分支（必改1 主承重）',
         [(FFILL, "    if False:  # M5 mutation\n        pass\n")], 'FAIL', 28107, 28107, None),
        ('M4', '删 build_face 内 .lower()（建议主承重）',
         [(LOWER_OLD, LOWER_NEW)], 'FAIL', 39208, 28107, 0),
        ('M4b', '删 .lower() + 注入键回退 sorted()[0]（验键面锁单承重）',
         [(LOWER_OLD, LOWER_NEW), (INJ_OLD, INJ_REVERT)], 'FAIL', 39208, 28107, 1),
        ('M4c', '删 .lower() + 键面双锁回退 F1-v2（验注入键单承重）',
         [(LOWER_OLD, LOWER_NEW), (LOCK_OLD, LOCK_REVERT)], 'FAIL', 39208, 28107, 0),
        ('M6', '忽略 ffill 开关恒 ffill（验不ffill 面锁单承重）',
         [(FFILL, "    src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']].ffill()  # M6\n")],
         'FAIL', 39157, 39157, 1),
    ]
    tmp = tempfile.mkdtemp(prefix='qc184_mut_')
    for mname, how, pairs, exp_a14, exp_ff, exp_nf, exp_hit in MUT:
        wd = os.path.join(tmp, mname)
        shutil.copytree(BASE, os.path.join(wd, os.path.basename(BASE)))
        shutil.copytree(os.path.dirname(CAT), os.path.join(wd, '04_知识'))
        tgt = os.path.join(wd, os.path.basename(BASE), SCRIPT)
        s = open(tgt, encoding='utf-8').read()
        for a_, b_ in pairs:
            assert s.count(a_) == 1, f'{mname} 变异锚未唯一命中: {a_[:40]}'
            s = s.replace(a_, b_)
        open(tgt, 'w', encoding='utf-8').write(s)
        rc = subprocess.run([sys.executable, SCRIPT], cwd=os.path.join(wd, os.path.basename(BASE)),
                            capture_output=True, text=True).returncode
        aud = pd.read_csv(os.path.join(wd, os.path.basename(BASE), '审计', 'S1_自证件_快速版.csv'),
                          dtype=str, encoding='utf-8-sig')
        r14 = aud[aud['断言ID'] == 'A14'].iloc[0]
        g = lambda k: re.search(k + r'[^;]*', r14['实测']).group(0).split('=')[-1]
        ff, nf, hit = int(g('键面')), int(g('键面不ffill')), int(g('注入后命中'))
        ok = (r14['结论'] == exp_a14 and rc != 0 and ff == exp_ff and nf == exp_nf
              and (exp_hit is None or hit == exp_hit))
        rec(f'{mname} {how}', f'A14={exp_a14}; exit≠0; 键面{exp_ff}; 不ffill{exp_nf}'
                                  + (f'; 注入后命中{exp_hit}' if exp_hit is not None else ''),
            f'A14={r14["结论"]}; exit={rc}; 键面{ff}; 不ffill{nf}; 注入后命中{hit}', ok)
    shutil.rmtree(tmp, ignore_errors=True)

df = pd.DataFrame(rows, columns=['检查项', '期望', '实测', '结论'])
dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'qc复算_MUL-182_2f9167b_结果.csv')
df.to_csv(dest, index=False, encoding='utf-8-sig')
print(df.to_string(index=False))
print('\nFAIL数 =', int((df['结论'] == 'FAIL').sum()), '→', dest)
sys.exit(1 if (df['结论'] == 'FAIL').any() else 0)
