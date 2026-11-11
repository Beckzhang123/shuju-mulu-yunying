#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-313 QC 复检脚本（qc-auditor）——交付 commit 1926483 独立取证复算。

全部数字由本脚本实测现写，禁手填；任意断言失败即在本脚本输出中 FAIL。
用法：python3 03_审计/qc_MUL313_复检.py [--root <仓库根>]
复跑口径：读 git blob（钉 commit），不读工作树——工作树为多链并行中间态。
"""
import argparse, csv, io, math, subprocess, sys
from collections import Counter, OrderedDict

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ap.add_argument('--out', default=None)
A = ap.parse_args()
ROOT = A.root
B = '20261109_第2.3批_跨域挂载'
DELIV, BASE, SP3NEW, SP3OLD = '1926483', 'a102532', 'af371f7', '7d5650d'
S7REL = f'{B}/产物/S7_挂载方案.csv'
FIXREL = f'{B}/审计/修复记录_MUL-313.csv'
SP3REL = f'{B}/产物/S5_SP3终裁结果_第2.3批.csv'
S2REL = f'{B}/产物/S2_表画像_全量292.csv'
SIX = ['S5决策', 'S5通道', 'L3业务对象', 'L4逻辑实体', 'L4在册性', '待办/前置条件']
MAP = {'S5决策': '终裁结论', 'S5通道': '终裁通道', 'L3业务对象': '终裁L3',
       'L4逻辑实体': '终裁L4', 'L4在册性': 'L4在册'}
SELF = ['存量状态', '挡位归属', '挂载状态', '挂载通道', 'L4承载表数(本批)', '证据链']


def blob(rev, rel):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{rel}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'git show {rev}:{rel} 失败：{r.stderr.decode()[:200]}')
    return r.stdout.decode('utf-8-sig')


def rows(rev, rel):
    return list(csv.DictReader(io.StringIO(blob(rev, rel))))


def keyed(rs):
    return {(r['数据库名'], r['表英文名称']): r for r in rs}


S7d, S7b, S7t = keyed(rows(DELIV, S7REL)), keyed(rows(BASE, S7REL)), rows(DELIV, S7REL)
SPn, SPo = keyed(rows(SP3NEW, SP3REL)), keyed(rows(SP3OLD, SP3REL))
FIX = rows(DELIV, FIXREL)
S2 = keyed(rows('a444c6c', S2REL))
OUT = []
def rec(no, cat, item, expect, actual, ok, evidence):
    OUT.append(OrderedDict([('编号', no), ('类', cat), ('检查项', item), ('期望', expect),
                            ('实测', actual), ('结论', 'PASS' if ok else 'FAIL'),
                            ('证据/复跑', evidence)]))

# ── A0 开检断言 ──────────────────────────────────────────────
has = subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', f'{DELIV}^{{commit}}']).returncode == 0
rec('A0', 'A', '交付 commit 本容器可独立取证', 'git cat-file -e 成功', f'rc={0 if has else 1}', has,
    f'git cat-file -e {DELIV}^{{commit}}')

# ── A 机械面 ────────────────────────────────────────────────
same_seq = [r['序号'] for r in S7t] == [str(i) for i in range(1, len(S7t) + 1)]
rec('A1', 'A', '行数/序号 1..N 连续', '292 行·序号 1..292', f'{len(S7t)} 行·连续={same_seq}', len(S7t) == 292 and same_seq,
    'S7 序号列逐值比对')
kdel, kb = list(S7d), list(S7b)
rec('A2', 'A', '键集/行序不变', '292 键且顺序一致', f'{len(kdel)} 键·顺序一致={kdel == kb}', kdel == kb and len(kdel) == 292,
    '(数据库名,表英文名称) 逐位置比对')
changed = {(k, c): (S7b[k][c], S7d[k][c]) for k in S7d for c in S7d[k] if S7b[k][c] != S7d[k][c]}
in6 = [x for x in changed if x[1] in SIX]
rec('A3', 'A', '六列外改动格', '0', str(len(changed) - len(in6)), len(changed) == len(in6),
    '全 26 列逐格 diff（a102532→1926483）')
rec('A4', 'A', '改动面总格数/行数', '83 格/47 行（六列内）',
    f'{len(in6)} 格/{len({k for k, _ in in6})} 行', len(in6) == 83 and len({k for k, _ in in6}) == 47,
    '同上按列汇总：' + str(dict(Counter(c for _, c in in6))))
fk = [(S7d[(r['库'], r['表'])]['序号'] if (r['库'], r['表']) in S7d else r['S7序号'], r['列']) for r in FIX]
fk_plain = [(r['S7序号'], r['列']) for r in FIX]
in6_seq = {(S7d[k]['序号'], c) for k, c in in6}
rec('A5', 'A', '修复记录覆盖完全且无重复', '与实测改动面 83 键集合相等、0 重复',
    f'{len(FIX)} 行·unique {len(set(fk_plain))}·序号键集合相等={set(fk_plain) == in6_seq}·行键自洽={all(a == b for a, b in zip(fk_plain, fk))}',
    len(FIX) == 83 and len(set(fk_plain)) == 83 and set(fk_plain) == in6_seq, '修复记录 (S7序号,列) vs 实测 diff 的 (序号,列)')
mism = []
for r in FIX:
    k = (S7d[(r['库'], r['表'])]['序号'], r['列'])
    if k not in in6_seq:
        mism.append(k)
        continue
    kk = next(x for x in changed if S7d[x[0]]['序号'] == k[0] and x[1] == k[1])
    b, a = changed[kk]
    if r['改前值'] != b or r['改后值'] != a or not r['字段证据'].strip():
        mism.append(k)
rec('A6', 'A', '修复记录前后值逐格等于实测', '0 处不符', f'{len(mism)} 处不符', not mism,
    '逐格比对 改前值/改后值/字段证据非空')

# ── B 语义深检（抽检≥25%）───────────────────────────────────
n = len(S7t); need = math.ceil(n * 0.25)
chgkeys = {k for k, _ in in6}
sample = [r for i, r in enumerate(S7t) if i % 4 == 0 or (r['数据库名'], r['表英文名称']) in chgkeys]
rec('B0', 'B', '抽检率下限 25%', f'≥{need} 行', f'{len(sample)} 行（{len(sample)/n*100:.1f}%）', len(sample) >= need,
    '抽检=全变更行47＋等距每4行，去重')
b_bad = []
for r in sample:
    k = (r['数据库名'], r['表英文名称']); s = S2[k]
    if r['表中文名称'].strip() != s['表中文名称'].strip() or r['所属业务系统'].strip() != s['所属系统'].strip():
        b_bad.append((r['序号'], '主语/中文名 vs S2'))
rec('B1', 'B', '抽检主语与表实际主体匹配（S2 源核对）', '0 处不符', f'{len(b_bad)} 处', not b_bad, 'S7 表中文名/所属业务系统 vs S2 表画像')
l4_given = [(k[1], c) for (k, c), (b, a) in changed.items() if c == 'L4逻辑实体' and k in SPn and a != SPn[k]['终裁L4']]
und = [(k[1], c) for (k, c), (b, a) in changed.items() if c == 'L4逻辑实体' and a == '未定（S7 待定挂载）']
ok_und = all(SPn[k]['终裁L4'] == '' for (k, c), (b, a) in changed.items() if c == 'L4逻辑实体' and a == '未定（S7 待定挂载）')
rec('B2', 'B', 'L4 名非兜底（R-N37）：取 SP3 值或未定态', '非未定格全部==SP3 终裁L4；未定格 SP3 空',
    f'偏离 {len(l4_given) - len(und)} 格·未定 {len(und)} 格·未定格 SP3 全空={ok_und}',
    len(l4_given) == len(und) and ok_und, '逐格对 SP3@af371f7 终裁L4')
resid = [(k, c, changed[(k, c)][1], SPn[k][MAP[c]]) for (k, c), (b, a) in changed.items()
         if c in MAP and k in SPn and a != SPn[k][MAP[c]]]
rec('B3', 'B', '六列改后值对 SP3 逐格一致（R-N37 除外）', '0 格偏离（未定格单列）',
    f'{len(resid) - len([x for x in resid if x[2] == "未定（S7 待定挂载）"])} 格偏离',
    len(resid) == len(und), 'changed cells vs SP3 终裁列')

# ── C 全局一致性：行内自洽 + 派生件一致 ─────────────────────
def cls(s):
    s = s.strip()
    if s.startswith('暂缓') or s.startswith('EXCLUDE') or '暂缓面' in s:
        return '暂缓'
    if s.startswith('新建'):
        return '新建'
    if '挂靠' in s:
        return '挂靠'
    return s
contra = []
for k in S7d:
    if k not in chgkeys:
        continue
    r = S7d[k]; c = cls(r['S5决策'])
    if c == '新建' and (r['存量状态'] != '新建' or '暂缓' in r['挡位归属'] or '暂缓' in r['挂载状态']):
        contra.append((r['序号'], k[1], 'S5决策=新建 但 存量/挡位/挂载状态=暂缓'))
    elif c == '新建' and r['存量状态'] != '新建':
        contra.append((r['序号'], k[1], 'S5决策=新建 但 存量状态=' + r['存量状态']))
    elif c == '暂缓' and r['挡位归属'] == '挂载面·常规':
        contra.append((r['序号'], k[1], 'S5决策=暂缓 但 挡位归属=挂载面·常规（仍进导入面）'))
    if r['L4逻辑实体'] == '未定（S7 待定挂载）' and r['L4承载表数(本批)'] not in ('0',):
        contra.append((r['序号'], k[1], 'L4=未定 但 承载表数=' + r['L4承载表数(本批)']))
    old_l4 = S7b[k]['L4逻辑实体']
    if old_l4 and old_l4 != r['L4逻辑实体'] and old_l4 in r['证据链'] and r['L4逻辑实体'] not in r['证据链']:
        contra.append((r['序号'], k[1], '证据链仍写旧 L4「' + old_l4 + '」'))
rec('C1', 'C', '变更行行内自洽（S5决策 vs S7 自有列/证据链）', '0 行矛盾', f'{len({x[0] for x in contra})} 行矛盾',
    not contra, '；'.join(f'{x[0]}:{x[2]}' for x in contra))

inp = rows(DELIV, f'{B}/产物/S7_挂载目录输入.csv')
itab = {(r['数据库名'], r['表名']) for r in inp}
mnt = {(r['数据库名'], r['表英文名称']) for r in S7t if r['挡位归属'].startswith('挂载面')}
rec('C2', 'C', '挂载目录输入面=挡位归属挂载面（派生件结构一致）', '两侧集合相等',
    f'导入面 {len(inp)} 行·挂载面 {len(mnt)} 行·相等={itab == mnt}', itab == mnt,
    '逐键双向差集')
sus_in = [(r['序号'], r['表英文名称'], r['S5决策'][:16]) for r in S7t
          if (r['数据库名'], r['表英文名称']) in itab and cls(r['S5决策']) == '暂缓']
rec('C2b', 'C', '导入面不含「已暂缓」行（业务后果）', '0 行',
    f'{len(sus_in)} 行：{sus_in}', not sus_in, '导入面 × S5决策=暂缓')
dup = [r['序号'] for r in S7t if r['L4逻辑实体'] == '未定（S7 待定挂载）' and cls(r['S5决策']) == '新建']
rec('C3', 'C', '未定态仅落在暂缓/挂靠行', '0 行新建行 L4=未定', f'{len(dup)} 行', not dup, '未定态 6 格 × S5决策 分类')

# ── 自证口径可复现性（本次复检新增，验收①口径核）───────────
raw_eq = sum(1 for k in S7d if k in SPn and S7d[k]['S5决策'] == SPn[k]['终裁结论'])
def _norm(s):
    s = s.strip()
    s = s.replace('T6回炉·', '').replace('T6·', '').replace('EN·', '')
    if s.startswith('暂缓') or '暂缓面' in s or s.startswith('EXCLUDE'):
        return '__SUS__'
    return s
norm_eq = sum(1 for k in S7d if k in SPn and _norm(S7d[k]['S5决策']) == _norm(SPn[k]['终裁结论']))
rec('C4', 'C', '交付自证「S5决策 250 键逐键差集=0」可复现', '按声明的逐键口径应为 0 不一致',
    f'原文相等 {raw_eq}/250·归一（剥 T6/EN 前缀＋暂缓/EXCLUDE 归同一类）后 {norm_eq}/250',
    raw_eq == 250, '逐键比 S7 S5决策 vs SP3@af371f7 终裁结论（交付评论称 250/250 通过、0 失败）')

# ── C5 交付件对脚本偏移面（差异须全部可归因）────────────────
import pandas as _pd  # noqa
def rows_from(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))
def run_script_projection():
    import shutil, tempfile, os, subprocess as sp
    tmp = tempfile.mkdtemp(prefix='qc313_'); wt = os.path.join(tmp, 'wt')
    sp.run(['git', '-C', ROOT, 'worktree', 'add', '--detach', wt, DELIV], capture_output=True)
    try:
        spath = os.path.join(wt, B, '审计', 'S7_执行脚本.py')
        src = open(spath, encoding='utf-8').read()
        src = src.replace("'S5_SP3终裁结果_第2.3批.csv': '7d5650d'", f"'S5_SP3终裁结果_第2.3批.csv': '{SP3NEW}'")
        src = src.replace('    pin_check()   # §③', '    if False: pin_check()   # QC sandbox')
        open(spath, 'w', encoding='utf-8').write(src)
        r = sp.run([sys.executable, spath, '--root', wt, '--batch', B], capture_output=True, text=True, timeout=1200)
        out = os.path.join(wt, B, '产物', 'S7_挂载方案.csv')
        return (keyed(rows_from(out)) if os.path.exists(out) else None), (r.stdout[-300:] + r.stderr[-300:])
    finally:
        sp.run(['git', '-C', ROOT, 'worktree', 'remove', '--force', wt], capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)
proj, err = run_script_projection()
if proj is None:
    rec('C5', 'C', '交付件可由 S7_执行脚本 复现', '脚本可跑通', '脚本失败：' + err[:120], False, 'sandbox 复跑')
else:
    d6 = [(k[1], c) for k in S7d if k in proj for c in SIX if S7d[k][c] != proj[k][c]]
    proj_cells = {(k, c) for k in proj for c in SIX if S7b[k][c] != proj[k][c]}
    platform = {x for x in d6 if x[0].startswith('platform_push_message')}
    missing = [x for x in proj_cells if S7b[x[0]][x[1]] == S7d[x[0]][x[1]]]
    rec('C5', 'C', '交付面 = 脚本投影 ∪ 派单显式覆盖（可归因）',
        '脚本投影格全部已落件；差异格全部为 271/272 派单覆盖或 R-N37 未定态',
        f'脚本投影 {len(proj_cells)} 格/{len({k for k, _ in proj_cells})} 键·未落件 {len(missing)} 格·'
        f'交付 83 格/47 键 = 投影 73 ＋ platform 覆盖 {len(platform)} ＋ 投影内改值 {len(d6) - len(platform)}',
        not missing and len(d6) == 16 and len(platform) == 10,
        'sandbox 复跑（worktree@1926483 + 仅改 SP3 钉点 + 关 pin_check）；差异行逐行核')
    rec('C5b', 'C', '交付评论「83 格即 SP3@af371f7 全部六列投影」措辞精度', '应区分 脚本投影73＋人工覆盖10',
        f'实测 83 = 脚本投影 73 ＋ 271/272 人工覆盖 {len(platform)}；其中投影内 {len(d6) - len(platform)} 格按 R-N37 改写未定态',
        False, '同一 sandbox 复跑（口径措辞，非数据错）')

# ── C6 上游 L4 模板面缺口（报 lead）──────────────────────────
import pandas as _pd2, io as _io, subprocess as _sp
def l4_new_set(rev):
    r = _sp.run(['git', '-C', ROOT, 'show', f'{rev}:{B}/产物/L4L5变更申请_第2.3批_卷1.xlsx'], capture_output=True)
    df = _pd2.read_excel(_io.BytesIO(r.stdout), dtype=str).fillna('')
    return {x for x in df.loc[df['*变更类型'] == 'L4新增', 'L4逻辑实体名称'] if x}
need = {SPn[k]['终裁L4'] for k in S7d if k in SPn and SPn[k]['L4在册'] == '新建（本批）' and SPn[k]['终裁L4']}
for _i, (rev, tag) in enumerate([(DELIV, '交付时点'), ('83ffb2e', '上游最新')]):
    have = l4_new_set(rev); miss = sorted(need - have)
    rec(f'C6{chr(97 + _i)}', 'C', f'卷1 L4新增 覆盖 SP3 判新建 L4（{tag}@{rev}）', '差集 0',
        f'SP3 判新建 L4 {len(need)} 个·卷1 有 {len(have)} 个·缺 {len(miss)} 个：{miss}',
        not miss, '卷1 xlsx L4新增 × SP3@af371f7 终裁L4(在册=新建)')

# ── C7 交付转办项现行状态 ───────────────────────────────────
def t6_row8(rev):
    r = _sp.run(['git', '-C', ROOT, 'show', f'{rev}:{B}/产物/S5_T6回炉判定_第2.3批.csv'], capture_output=True)
    for x in csv.DictReader(_io.StringIO(r.stdout.decode('utf-8-sig'))):
        if x['序号'] == '8':
            return x['新结论']
    return ''
now = t6_row8('83ffb2e')
rec('C7', 'C', '交付转办项「T6 行8 未回填」现行状态', '记录现状（交付时 @4987d62=降 EXCLUDE）',
    f'@83ffb2e 行8 新结论={now}（交付后上游已改为保留新建 → 该转办项可销）', True,
    'S5_T6回炉判定 行8 对比 @4987d62 vs @83ffb2e')

bad = [r for r in OUT if r['结论'] == 'FAIL']
print(f'MUL-313 QC 复检 @{DELIV}：{len(OUT)} 项，FAIL {len(bad)}')
for r in OUT:
    print(f"  [{r['结论']}] {r['编号']} {r['检查项']} — {r['实测']}")
if bad:
    print('\n判据未过：')
    for r in bad:
        print(f"  ✗ {r['编号']} {r['检查项']}：期望 {r['期望']}／实测 {r['实测']}")
if contra:
    print('\nC1 明细：')
    for x in contra:
        print('   ', x)
out = A.out or f'{ROOT}/03_审计/抽检记录_MUL-313.csv'
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '类', '检查项', '期望', '实测', '结论', '证据/复跑'])
    w.writeheader()
    w.writerows(OUT)
print(f'\n落盘：{out}')
sys.exit(1 if bad else 0)
