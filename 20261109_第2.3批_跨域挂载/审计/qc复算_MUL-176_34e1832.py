#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-176 复检复算：对 S1 修复件 34e1832 做独立复算（不 import 交付脚本的断言，自建口径）。

用法：
  python3 qc复算_MUL-176_34e1832.py              # 只跑确定性复算（A0/A14数字/SP1/零diff/说明件）
  python3 qc复算_MUL-176_34e1832.py --mutations  # 追加 7 例外部变异（每例独立临时副本，约 3.5 分钟）

产出：审计/qc复算_MUL-176_34e1832_结果.csv（结论表）＋ 变异结果行。
只读：不改产物、不改原审计件；变异全部在 /tmp 独立副本上做。
"""
import hashlib, os, re, shutil, subprocess, sys, tempfile
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # …/20261109_第2.3批_跨域挂载
WS = os.path.dirname(BASE)                                           # 仓库根（此目录的父）
IN = os.path.join(BASE, '输入')
OUTP = os.path.join(BASE, '产物')
OUTA = os.path.join(BASE, '审计')
CAT = os.path.join(WS, '04_知识', '业务数据目录_混合20261103.xlsx')
BATCH = '20261109_第2.3批_跨域挂载'
KEY = ['数据库名', '表名', '字段英文名']
ROWS = []


def rec(item, value, expect, ok, note=''):
    ROWS.append(dict(检查项=item, 复算值=value, 期望=expect, 结论='PASS' if ok else 'FAIL', 备注=note))
    print(f'[{"PASS" if ok else "FAIL"}] {item}: {value} (期望 {expect}) {note}')


def md5p(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()[:8]


# ---------- A0 开检：交付件 md5 ----------
EXP = {'审计/S1_执行脚本.py': '3359680a', '审计/S1_自证件_快速版.csv': 'c7b9eafa',
       '审计/修复记录_MUL-151_S1.csv': '9ef6be33', '审计/S1_审计说明_快速版.md': '6b333941',
       '产物/S1_注释补全.csv': '26308ab3', '产物/S1_表级中文名_292行.csv': '698f4473',
       '审计/S1_脏面清单.csv': 'cfe84321', '审计/S1_机械面报告.csv': '4060b8ff'}
bad = {k: (md5p(os.path.join(BASE, k)), v) for k, v in EXP.items() if md5p(os.path.join(BASE, k)) != v}
rec('A0 开检 md5 白名单 8 件', '全等' if not bad else bad, '全等', not bad)

# ---------- 装载 ----------
df = pd.read_excel(os.path.join(IN, '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
cat = pd.read_excel(CAT, dtype=str)
out = pd.read_csv(os.path.join(OUTP, 'S1_注释补全.csv'), dtype=str, encoding='utf-8-sig')
tl = pd.read_csv(os.path.join(OUTP, 'S1_表级中文名_292行.csv'), dtype=str, encoding='utf-8-sig')
df['_k'] = df[KEY].fillna('').agg('|'.join, axis=1)
blank = ~df['字段中名'].fillna('').str.strip().ne('').values
k_blank = set(df.loc[blank, KEY].fillna('').agg('|'.join, axis=1))
rec('行数对账', f'输入{len(df)}/产物{len(out)}/表级{len(tl)}/空白{blank.sum()}', '3666/3666/292/107',
    len(df) == len(out) == 3666 and len(tl) == 292 and int(blank.sum()) == 107)


# ---------- A14 独立复算（自建口径，不复用交付函数） ----------
def face(src, do_ffill=True):
    s = src.copy()
    if do_ffill:
        s[['数据库', '关联数据表']] = s[['数据库', '关联数据表']].ffill()
    s = s.fillna('')
    f = set()
    for db, tbs, fe in zip(s['数据库'], s['关联数据表'], s['数据属性英文名称']):
        if not str(fe).strip():
            continue
        for t in (p.strip() for p in re.split(r'[,，;；]', str(tbs)) if p.strip()):
            f.add(f'{db}|{t}|{fe}'.lower())
    return f


def pairs(src):
    s = src.copy()
    s[['数据库', '关联数据表']] = s[['数据库', '关联数据表']].ffill()
    s = s.fillna('')
    p = set()
    for db, tbs in zip(s['数据库'], s['关联数据表']):
        for t in (x.strip() for x in re.split(r'[,，;；]', str(tbs)) if x.strip()):
            p.add((str(db).strip().lower(), t.lower()))
    return p


f_ffill, f_nofill = face(cat, True), face(cat, False)
hit_ffill = {k for k in k_blank if k.lower() in f_ffill}
rec('A14 键面(ffill/不ffill)', f'{len(f_ffill)}/{len(f_nofill)}', '39157/28107',
    len(f_ffill) == 39157 and len(f_nofill) == 28107, '观察2 复算')
rec('A14 107 空白键命中(ffill面)', len(hit_ffill), 0, len(hit_ffill) == 0, '真0')

cp = pairs(cat)
bp = df.loc[blank, KEY].copy()
bp['_p'] = [(str(d).lower(), str(t).lower()) for d, t in zip(bp['数据库名'], bp['表名'])]
ev = bp['_p'].isin(cp)
cat_db = set(cat['数据库'].fillna(''))
lib_gap = ~bp['数据库名'].isin(cat_db)
tbl_gap = (~ev) & ~lib_gap
rec('A14 表级三档 可评测/无法实测', f'{int(ev.sum())}/{int((~ev).sum())}', '0/107',
    int(ev.sum()) == 0 and int((~ev).sum()) == 107, '观察1 复算')
rec('A14 成因A/B 分解', f'库级零覆盖{int(lib_gap.sum())}+表级零覆盖{int(tbl_gap.sum())}', '37+70',
    int(lib_gap.sum()) == 37 and int(tbl_gap.sum()) == 70,
    f"成因B={sorted(bp.loc[tbl_gap, '数据库名'].value_counts().items())}")
rec('A14 目录(库,表)对', len(cp), 2685, len(cp) == 2685)
rec('A14 本批292表命中目录对', len(set(zip(df['数据库名'].str.lower(), df['表名'].str.lower())) & cp), 0,
    len(set(zip(df['数据库名'].str.lower(), df['表名'].str.lower())) & cp) == 0)

# ---------- SP1 硬门 ----------
TRIPLE = ['表中文名', '字段中名', '数据源名称']
nb = {c: int(out[c].fillna('').str.strip().eq('').sum()) for c in TRIPLE}
tb_nb = int(tl['表中文名'].fillna('').str.strip().eq('').sum())
dairen = sum(int(d[c].fillna('').astype(str).str.contains('待人工', regex=False).sum()) for d in (out, tl) for c in d.columns)
rec('SP1 字段级三联空白', sum(nb.values()), 0, sum(nb.values()) == 0, str(nb))
rec('SP1 表级292空白', tb_nb, 0, tb_nb == 0)
rec('SP1 待人工字面', dairen, 0, dairen == 0)

# ---------- 说明件残留旧数 ----------
md = open(os.path.join(OUTA, 'S1_审计说明_快速版.md'), encoding='utf-8').read()
old_md5 = [x for x in ('05a9f9f1', '5b1e8c3d', 'cc18f504', '8b4aecd6', '1289cedf') if x in md]
kf70 = len(re.findall(r'可评测[^。；]{0,6}70', md))
rec('说明件 旧 md5 残留', old_md5 or '无', '无', not old_md5)
rec('说明件「可评测…70」残留', kf70, 0, kf70 == 0, '28,107 仅作不ffill对照值=允许')
rec('说明件 新口径数字', f"39,157={'39,157' in md} 2,685={'2,685' in md} 表级可评测=0={'表级可评测=0' in md}",
    '全含', '39,157' in md and '2,685' in md and '表级可评测=0' in md)

# ---------- 15 项断言自证件 ----------
aud = pd.read_csv(os.path.join(OUTA, 'S1_自证件_快速版.csv'), dtype=str)
rec('自证件 15 项结论', f"{len(aud)} 项/{int((aud['结论'] == 'PASS').sum())} PASS",
    '15/15', len(aud) == 15 and (aud['结论'] == 'PASS').all())

# ---------- 外部变异 ----------
MUTS = {
    'M1 通道断裂(键面改由中文名列)': ("face.add(f'{r[\"数据库\"]}|{t}|{r[\"数据属性英文名称\"]}'.lower())",
                                "face.add(f'{r[\"数据库\"]}|{t}|{str(r[\"数据属性中文名称\"]).strip()}'.lower())"),
    'M2 丢trim(键面两侧加空格)': ("face.add(f'{r[\"数据库\"]}|{t}|{r[\"数据属性英文名称\"]}'.lower())",
                             "face.add(f'{r[\"数据库\"]} | {t} | {r[\"数据属性英文名称\"]}'.lower())"),
    'M3 取错列(键面库段换成关联表)': ("face.add(f'{r[\"数据库\"]}|{t}|{r[\"数据属性英文名称\"]}'.lower())",
                             "face.add(f'{r[\"关联数据表\"]}|{t}|{r[\"数据属性英文名称\"]}'.lower())"),
    'M4 丢lower(大小写归一丢失)': ("face.add(f'{r[\"数据库\"]}|{t}|{r[\"数据属性英文名称\"]}'.lower())",
                            "face.add(f'{r[\"数据库\"]}|{t}|{r[\"数据属性英文名称\"]}')"),
    'M5 关ffill(键面回落28,107)': ("src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']].ffill()",
                              "src[['数据库', '关联数据表']] = src[['数据库', '关联数据表']]"),
    'M6 真表翻转(键面掺入1条真实空白键)': ("cat_keys3 = build_face(cat)\nk107_hit = {k for k in k_blank if k.lower() in cat_keys3}",
                                "cat_keys3 = build_face(cat)\ncat_keys3 |= {sorted(k_blank)[0].lower()}\nk107_hit = {k for k in k_blank if k.lower() in cat_keys3}"),
    'M7 键段数不符(键面退化两段)': ("face.add(f'{r[\"数据库\"]}|{t}|{r[\"数据属性英文名称\"]}'.lower())",
                            "face.add(f'{r[\"数据库\"]}|{r[\"数据属性英文名称\"]}'.lower())"),
}

if '--mutations' in sys.argv:
    src_py = open(os.path.join(OUTA, 'S1_执行脚本.py'), encoding='utf-8').read()
    work = tempfile.mkdtemp(prefix='mul176mut_')
    base_copy = os.path.join(work, 'base')
    os.makedirs(base_copy)
    shutil.copytree(BASE, os.path.join(base_copy, BATCH), symlinks=True)
    shutil.copytree(os.path.join(WS, '04_知识'), os.path.join(base_copy, '04_知识'), symlinks=True)
    for nm, (o, n) in MUTS.items():
        if src_py.count(o) != 1:
            rec(f'变异 {nm}', f'PATCH_AMBIGUOUS({src_py.count(o)})', '1', False, '源码已变，变异点失配')
            continue
        d = os.path.join(work, re.sub(r'[^\w]', '_', nm))
        shutil.copytree(base_copy, d, symlinks=True)
        p = os.path.join(d, BATCH, '审计', 'S1_执行脚本.py')
        open(p, 'w', encoding='utf-8').write(src_py.replace(o, n))
        r = subprocess.run([sys.executable, p], cwd=d, capture_output=True, text=True)
        try:
            z = pd.read_csv(os.path.join(d, BATCH, '审计', 'S1_自证件_快速版.csv'), dtype=str)
            row = z[z['断言ID'] == 'A14']
            a14 = row['结论'].iloc[0] if len(row) else 'MISSING'
            meas = (row['实测'].iloc[0][:90] + '…') if len(row) else ''
        except Exception as e:
            a14, meas = f'READ_ERR:{e}', ''
        rec(f'变异 {nm}', f'exit={r.returncode} A14={a14}', 'A14=FAIL(应返红)',
            a14 == 'FAIL', meas)
    shutil.rmtree(work, ignore_errors=True)

res = pd.DataFrame(ROWS)
res.to_csv(os.path.join(OUTA, 'qc复算_MUL-176_34e1832_结果.csv'), index=False, encoding='utf-8-sig')
print(f'\n=== 汇总：{len(res)} 项，FAIL={int((res["结论"] == "FAIL").sum())} ===')
sys.exit(1 if (res['结论'] == 'FAIL').any() else 0)
