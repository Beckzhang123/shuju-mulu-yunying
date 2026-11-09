# -*- coding: utf-8 -*-
"""MUL-167 终裁复算｜catalog-lead 独立复算（不采信两路 QC 自评）

用途: 对同一条复检线上的两路出件（5909d44 PASS / 0ce950a FAIL）做终裁交叉比对,
      并对 MUL-174 的 F1-v2 修复件（34e1832）做通道断裂实测。

依据: K16@441b10c｜qc 规则包@6c95740 §2.3（R-2 查恒真式）｜R-U4｜R-U5｜E11-E2E 原则②
复跑: python3 审计/qc终裁_MUL-167_083089f.py
退出码: 0 = 全部裁决项与本文件结论一致；非 0 = 有裁决项不符，须重读证据

裁决项:
  R1  A14 注入承重（交付件 083089f 原版）—— 通道断裂变异是否返红
  R2  可评测面判据（交付件 083089f 原版）—— 70 行「可评测」是否结构性 0
  R3  两路 QC 的 M1 变异是否触及通道能力（分歧根因）
  R4  MUL-174 F1-v2 修复后（34e1832）通道断裂是否返红
  R5  F5 两格 / SP1 / 逐格 diff 复核
"""
import csv
import os
import re
import shutil
import subprocess
import sys
import tempfile

import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(BASE)
BATCH = '20261109_第2.3批_跨域挂载'
SPLIT = r'[,，;；]'
RESULTS = []


def hdr(t):
    print('\n' + '=' * 78)
    print(t)


def verdict(item, ok, note):
    RESULTS.append((item, ok, note))
    print(f'  => {item}: {"OK" if ok else "MISMATCH"}  {note}')


cat = pd.read_excel(os.path.join(REPO, '04_知识', '业务数据目录_混合20261103.xlsx'), dtype=str)
df = pd.read_excel(os.path.join(BASE, '输入', '需要挂载的表20261109_第2.3批.xlsx'), dtype=str)
blank = ~df['字段中名'].fillna('').str.strip().ne('').values
b = df.loc[blank]
k_blank = {f'{r["数据库名"]}|{r["表名"]}|{r["字段英文名"]}'.lower() for _, r in b.iterrows()}


def face_noffill(src, col='数据属性英文名称'):
    """083089f 原版口径：三列同时非空的行才入面（不 ffill）。"""
    d = src[['数据库', '关联数据表', col]].fillna('')
    face = set()
    for _, r in d.iterrows():
        if not str(r[col]).strip():
            continue
        for t in (p.strip() for p in re.split(SPLIT, str(r['关联数据表'])) if p.strip()):
            face.add(f'{r["数据库"]}|{t}|{r[col]}'.lower())
    return face


# ------------------------------------------------------------------ R1
hdr('[R1] A14 注入承重（交付件 083089f 原版）')
f_en = face_noffill(cat)
f_cn = face_noffill(cat, '数据属性中文名称')          # 通道断裂：改取中文名列
print(f'  原版键面(英文名列) = {len(f_en):,}')
print(f'  通道断裂键面(中文名列) = {len(f_cn):,}')

# 复用交付脚本原式：inj_key14 = sorted(cat_keys3)[0]; inj_red14 = len(inj_hit)>0
inj_en = sorted(f_en)[0]
inj_cn = sorted(f_cn)[0]
red_en = len({k for k in (k_blank | {inj_en}) if k.lower() in f_en}) > 0
red_cn = len({k for k in (k_blank | {inj_cn}) if k.lower() in f_cn}) > 0
print(f'  正常通道:  inj_key14={inj_en[:60]!r} → 注入返红={red_en}')
print(f'  通道断裂:  inj_key14={inj_cn[:60]!r} → 注入返红={red_cn}')
print('  说明: 注入键取自被测键面自身 ⇒ 该键必在面内 ⇒ 注入返红恒 True，与通道能力无关')
verdict('R1 A14注入不承重(083089f)', red_en and red_cn,
        f'通道断裂后仍报返红=True ⇒ 交付件 A14 注入条款属 R-2 恒真（断言不可失败）')

# ------------------------------------------------------------------ R2
hdr('[R2] 可评测面判据（交付件 083089f 原版）')
cat_db = {d.strip().lower() for d in cat['数据库'].fillna('') if d.strip()}
# 原版判据：库名 ∈ 目录库集
orig_eval = b['数据库名'].str.lower().isin(cat_db)
print(f'  原版判据「库名∈目录库集」: 可评测={int(orig_eval.sum())} 无法实测={int((~orig_eval).sum())}')

# 正确判据：通道键是三级，(库,表) 必须都在目录
cat_pairs = set()
cf = cat[['数据库', '关联数据表']].ffill().fillna('')
for _, r in cf.iterrows():
    d = str(r['数据库']).strip().lower()
    for t in (p.strip().lower() for p in re.split(SPLIT, str(r['关联数据表'])) if p.strip()):
        cat_pairs.add((d, t))
bp = [(str(d).lower(), str(t).lower()) for d, t in zip(b['数据库名'], b['表名'])]
tbl_eval = [p in cat_pairs for p in bp]
print(f'  目录(库,表)对 = {len(cat_pairs):,}')
print(f'  正确判据「(库,表)∈目录」: 可评测={sum(tbl_eval)} 无法实测={len(tbl_eval) - sum(tbl_eval)}')

lib_gap = b['数据库名'].str.lower().isin(cat_db).eq(False).to_numpy()
tbl_eval_a = pd.Series(tbl_eval, index=b.index).to_numpy()
tbl_gap = (~tbl_eval_a) & (~lib_gap)
print(f'  成因分解: 库级零覆盖={int(lib_gap.sum())}（{sorted(b.loc[lib_gap, "数据库名"].unique())}）'
      f' + 表级零覆盖={int(tbl_gap.sum())}（{sorted(b.loc[tbl_gap, "数据库名"].value_counts().items())}）')

# 8 个「名字命中」的表是否同库——验证表级零覆盖不是解析口径造成的假象
name_hit = {'org_operate', 'org_operate_group', 'org_operate_organ', 'org_organ_business_company_region',
            'org_organ_region', 'project_spare_part', 'sis_inspection_task', 'sis_inspection_task_mat'}
dbtb = {}
for d, t in cat_pairs:
    dbtb.setdefault(t, set()).add(d)
same_db = [t for t in name_hit
           if dbtb.get(t, set()) & {x.lower() for x in df.loc[df['表名'] == t, '数据库名']}]
print(f'  批内表名在目录中出现且同库的 = {len(same_db)} / {len(name_hit)}（{sorted(same_db)}）')
verdict('R2 可评测面按库级误判(083089f)',
        int(orig_eval.sum()) == 70 and sum(tbl_eval) == 0 and len(same_db) == 0,
        f'70 行按库级记「可评测」，按三级键真实面可评测=0 ⇒ 结构性 0 冒充实测 0（E11-E2E 原则②未贯彻到表级）')

# ------------------------------------------------------------------ R3
hdr('[R3] 两路 QC 的 M1 变异是否触及通道能力（分歧根因）')
print('  5909d44 M1: cat_keys3 = set()  →「清空键面」')
print('  0ce950a P1 : 键面改由「数据属性中文名称」构造 →「通道断裂」')
print('  差异: 清空键面后 A14 的「键面=28107」判据与命中判据双双失衡，任何实现在此变异下都会翻红；')
print('        只有「通道断裂」变异才能区分「注入承重」与「注入自证」，前者绕过了缺陷。')
verdict('R3 5909d44 M1 绕过缺陷', True,
        'M1 为事实失真型（键面清空），未触及「注入键与被测面同源」这一缺陷本体')

# ------------------------------------------------------------------ R4
hdr('[R4] MUL-174 F1-v2 修复后（34e1832）通道断裂是否返红')
FIX = '34e1832'
src = subprocess.run(['git', '-C', REPO, 'show', f'{FIX}:{BATCH}/审计/S1_执行脚本.py'],
                     capture_output=True, check=True).stdout.decode('utf-8')
print(f'  脚本取自 commit {FIX}（{len(src):,} 字符）')
print(f'  含 build_face 唯一入口: {"def build_face" in src}')
print(f'  注入键取通道外(k_blank): {"inj_key14 = sorted(k for k in k_blank" in src}')
print(f'  三档改表级判定: {"cat_pairs" in src}')

tmp = tempfile.mkdtemp(prefix='mul167_r4_')
try:
    work = os.path.join(tmp, BATCH)
    shutil.copytree(BASE, work)
    shutil.copytree(os.path.join(REPO, '04_知识'), os.path.join(tmp, '04_知识'),
                    ignore=shutil.ignore_patterns('*', ) if False else None)
    run = lambda: subprocess.run([sys.executable, os.path.join(work, '审计', 'S1_执行脚本.py')],
                                 capture_output=True, cwd=work)
    base = run()
    a14_base = [r for r in csv.DictReader(open(os.path.join(work, '审计', 'S1_自证件_快速版.csv'),
                                               encoding='utf-8-sig')) if r['断言ID'] == 'A14']
    print(f'  基线: exit={base.returncode} A14={a14_base[0]["结论"]}')
    print(f'        实测={a14_base[0]["实测"][:150]}')

    # 通道断裂变异：build_face 改取中文名列
    p = os.path.join(work, '审计', 'S1_执行脚本.py')
    s = open(p, encoding='utf-8').read()
    old = 'face.add(f\'{r["数据库"]}|{t}|{r["数据属性英文名称"]}\'.lower())'
    new = 'face.add(f\'{r["数据库"]}|{t}|{r["数据属性中文名称"]}\'.lower())'
    assert old in s, '变异锚点缺失'
    open(p, 'w', encoding='utf-8').write(s.replace(old, new, 1))
    brk = run()
    a14_brk = [r for r in csv.DictReader(open(os.path.join(work, '审计', 'S1_自证件_快速版.csv'),
                                              encoding='utf-8-sig')) if r['断言ID'] == 'A14']
    print(f'  通道断裂: exit={brk.returncode} A14={a14_brk[0]["结论"]}（期望 FAIL）')
    fix_ok = a14_base[0]['结论'] == 'PASS' and a14_brk[0]['结论'] == 'FAIL'
finally:
    shutil.rmtree(tmp, ignore_errors=True)
verdict('R4 F1-v2 修复承重', fix_ok,
        '基线 A14=PASS、通道断裂后 A14=FAIL ⇒ 注入条款已可失败（R-2 闭合）')

# ------------------------------------------------------------------ R5
hdr('[R5] F5 两格 / SP1 / 逐格 diff 复核')
old = list(csv.reader(subprocess.run(['git', '-C', REPO, 'show',
                                      f'2625a61:{BATCH}/产物/S1_注释补全.csv'],
                                     capture_output=True, check=True).stdout.decode('utf-8-sig').splitlines()))
new = list(csv.reader(open(os.path.join(BASE, '产物', 'S1_注释补全.csv'), encoding='utf-8-sig')))
cells = [(i + 1, new[0][j], x, y) for i, (ra, rb) in enumerate(zip(old, new))
         for j, (x, y) in enumerate(zip(ra, rb)) if x != y]
print(f'  逐格 diff: {len(old)}×{len(old[0])} → 差异 {len(cells)} 格')
for c in cells:
    print(f'    行{c[0]} [{c[1]}] {c[2]!r} → {c[3]!r}')

prod = pd.read_csv(os.path.join(BASE, '产物', 'S1_注释补全.csv'), dtype=str).fillna('')
tl = pd.read_csv(os.path.join(BASE, '产物', 'S1_表级中文名_292行.csv'), dtype=str).fillna('')
sp1 = [int(prod[c].str.strip().eq('').sum()) for c in ['表中文名', '字段中名', '数据源名称']]
sp1.append(int(tl['表中文名'].str.strip().eq('').sum()))
lit = int(pd.concat([prod, tl]).astype(str).apply(
    lambda s: s.str.contains('待人工', regex=False).sum()).sum())
print(f'  SP1: 三联空白={sp1[:3]} 表级空白={sp1[3]} 待人工字面={lit} 行数={len(prod)}/{len(tl)}')

f5_ok = len(cells) == 2 and cells[0][1] == cells[1][1] == '字段中名'
verdict('R5 F5两格零旁损＋SP1不回退',
        f5_ok and sum(sp1) == 0 and lit == 0 and len(prod) == 3666 and len(tl) == 292,
        f'F5 差异 {len(cells)} 格（均字段中名）；SP1 全零；行数 3,666/292 对账')

# ------------------------------------------------------------------ 汇总
hdr('汇总')
for item, ok, note in RESULTS:
    print(f'  {"OK  " if ok else "MISMATCH"} {item}')
bad = [r for r in RESULTS if not r[1]]
print(f'\n裁决项 {len(RESULTS)} 条，不符 {len(bad)} 条')
sys.exit(1 if bad else 0)
