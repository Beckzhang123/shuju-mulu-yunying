#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-313 QC 增量复检脚本 v2（qc-auditor）——交付 commit 8dbf61d 二轮销项复检。

口径：
  · 基线 BASE=a102532（本单开工前件）／PREV=1926483（一轮交付）／DELIV=8dbf61d（二轮交付）
  · 增量面 = PREV→DELIV，须全部落在 S7 自有列（六列零改动＝零旁损）
  · 全量面 = BASE→DELIV，修复记录须逐格相等
全部数字脚本实测现写、禁手填；任一断言不过即退出码 1。
用法：python3 03_审计/qc_MUL313_复检.py [--root <仓库根>] [--deliv 8dbf61d] [--prev 1926483] [--base a102532]
"""
import argparse, csv, io, math, subprocess, sys
from collections import Counter, OrderedDict

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ap.add_argument('--deliv', default='8dbf61d')
ap.add_argument('--prev', default='1926483')
ap.add_argument('--base', default='a102532')
ap.add_argument('--sp3', default='af371f7')
ap.add_argument('--sp3old', default='7d5650d')
ap.add_argument('--out', default=None)
A = ap.parse_args()
ROOT, DELIV, PREV, BASE, SP3, SP3OLD = A.root, A.deliv, A.prev, A.base, A.sp3, A.sp3old
B = '20261109_第2.3批_跨域挂载'
S7REL, FIXREL = f'{B}/产物/S7_挂载方案.csv', f'{B}/审计/修复记录_MUL-313.csv'
SP3REL, S2REL = f'{B}/产物/S5_SP3终裁结果_第2.3批.csv', f'{B}/产物/S2_表画像_全量292.csv'
SIX = ['S5决策', 'S5通道', 'L3业务对象', 'L4逻辑实体', 'L4在册性', '待办/前置条件']
MAP = {'S5决策': '终裁结论', 'S5通道': '终裁通道', 'L3业务对象': '终裁L3',
       'L4逻辑实体': '终裁L4', 'L4在册性': 'L4在册'}

def blob(rev, rel):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{rel}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'git show {rev}:{rel} 失败：{r.stderr.decode()[:200]}')
    return r.stdout.decode('utf-8-sig')

def rows(rev, rel):
    return list(csv.DictReader(io.StringIO(blob(rev, rel))))

def keyed(rs):
    return {(r['数据库名'], r['表英文名称']): r for r in rs}

S7d, S7p, S7b = keyed(rows(DELIV, S7REL)), keyed(rows(PREV, S7REL)), keyed(rows(BASE, S7REL))
S7t = rows(DELIV, S7REL)
SPn, SPo = keyed(rows(SP3, SP3REL)), keyed(rows(SP3OLD, SP3REL))
FIX = rows(DELIV, FIXREL)
S2 = keyed(rows('a444c6c', S2REL))
OUT = []
def rec(no, cat, item, expect, actual, ok, evidence):
    OUT.append(OrderedDict([('编号', no), ('类', cat), ('检查项', item), ('期望', expect),
                            ('实测', actual), ('结论', 'PASS' if ok else 'FAIL'),
                            ('证据/复跑', evidence)]))

# ── A0 开检断言 ──────────────────────────────────────────────
has = subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', f'{DELIV}^{{commit}}']).returncode == 0
files = subprocess.run(['git', '-C', ROOT, 'show', '--name-only', '--format=', DELIV],
                       capture_output=True, text=True).stdout.strip().splitlines()
rec('A0', 'A', '交付 commit 本容器可独立取证且恰 2 件', 'cat-file 成功·文件数 2',
    f'rc={0 if has else 1}·文件 {len(files)} 件', has and len(files) == 2,
    f'git cat-file -e {DELIV}^{{commit}}；git show --name-only {DELIV}')

# ── A 机械面 ────────────────────────────────────────────────
same_seq = [r['序号'] for r in S7t] == [str(i) for i in range(1, len(S7t) + 1)]
rec('A1', 'A', '行数/序号 1..N 连续', '292 行·序号 1..292', f'{len(S7t)} 行·连续={same_seq}',
    len(S7t) == 292 and same_seq, 'S7 序号列逐值比对')
kdel = list(S7d)
rec('A2', 'A', '键集/行序不变（对一轮与基线双比）', '292 键且顺序一致',
    f'对PREV一致={kdel == list(S7p)}·对BASE一致={kdel == list(S7b)}',
    kdel == list(S7p) == list(S7b) and len(kdel) == 292, '(数据库名,表英文名称) 逐位置比对')
cols = list(S7t[0].keys())
delta = [(r['序号'], c, S7p[k][c], r[c]) for k, r in S7d.items() for c in cols if S7p[k][c] != r[c]]
dcols = Counter(x[1] for x in delta)
rec('A3', 'A', '增量面 PREV→DELIV 六列零改动（零旁损）', '0 格落在六列',
    f'{len(delta)} 格/{len({x[0] for x in delta})} 行·六列触格 {sum(dcols[c] for c in SIX if c in dcols)}·列分布 {dict(dcols)}',
    sum(dcols[c] for c in SIX if c in dcols) == 0, f'{PREV}→{DELIV} 全 {len(cols)} 列逐格 diff')
rec('A4', 'A', '增量面格数/行数', '交付声明 66 格/11 行',
    f'{len(delta)} 格/{len({x[0] for x in delta})} 行',
    len(delta) == 66 and len({x[0] for x in delta}) == 11, '同上')
full = {(r['序号'], c): (S7b[k][c], r[c]) for k, r in S7d.items() for c in cols if S7b[k][c] != r[c]}
fk = [(r['S7序号'], r['列']) for r in FIX]
rec('A5', 'A', '修复记录覆盖全量改动面（BASE→DELIV）', '键集合相等·0 重复',
    f'{len(FIX)} 行·unique {len(set(fk))}·实际 {len(full)} 格·集合相等={set(fk) == set(full)}',
    len(FIX) == len(full) and len(set(fk)) == len(fk) and set(fk) == set(full),
    f'修复记录 (S7序号,列) vs {BASE}→{DELIV} 实测 diff')
mism = [k for r in FIX for k in [(r['S7序号'], r['列'])]
        if k in full and (r['改前值'] != full[k][0] or r['改后值'] != full[k][1] or not r['字段证据'].strip())]
rec('A6', 'A', '修复记录前后值/证据逐格相符', '0 处不符', f'{len(mism)} 处不符', not mism,
    '逐格比对 改前值/改后值/字段证据非空')

# ── B 语义深检（抽检≥25%）───────────────────────────────────
n = len(S7t); need = math.ceil(n * 0.25)
chgkeys = {k for k in S7d if any(S7b[k][c] != S7d[k][c] for c in SIX)}
sample = [r for i, r in enumerate(S7t) if i % 4 == 0 or (r['数据库名'], r['表英文名称']) in chgkeys]
rec('B0', 'B', '抽检率下限 25%', f'≥{need} 行', f'{len(sample)} 行（{len(sample)/n*100:.1f}%）',
    len(sample) >= need, '抽检=全变更行＋等距每4行，去重')
b_bad = [(r['序号'], '主语') for r in sample
         if r['表中文名称'].strip() != S2[(r['数据库名'], r['表英文名称'])]['表中文名称'].strip()
         or r['所属业务系统'].strip() != S2[(r['数据库名'], r['表英文名称'])]['所属系统'].strip()]
rec('B1', 'B', '抽检主语与表实际主体匹配（S2 源核对）', '0 处不符', f'{len(b_bad)} 处', not b_bad,
    'S7 表中文名/所属业务系统 vs S2 表画像')
und_cells = [k for k in S7d if S7d[k]['L4逻辑实体'] == '未定（S7 待定挂载）']
und_ok = all(k in SPn and SPn[k]['终裁L4'] == '' for k in und_cells)
rec('B2', 'B', 'L4 未定态仅在 SP3 空值时使用（R-N37）', '0 行 SP3 非空',
    f'未定 {len(und_cells)} 行·SP3 全空={und_ok}', und_ok, '逐行对 SP3@' + SP3 + ' 终裁L4')
chg_l4 = [k for k in S7d if S7b[k]['L4逻辑实体'] != S7d[k]['L4逻辑实体']]
bad_l4 = [(k[1], S7d[k]['L4逻辑实体'], SPn[k]['终裁L4']) for k in chg_l4 if k in SPn
          and S7d[k]['L4逻辑实体'] != '未定（S7 待定挂载）' and S7d[k]['L4逻辑实体'] != SPn[k]['终裁L4']]
rec('B3', 'B', '本单改动面 L4 名 == SP3 终裁L4（未定格除外）', '0 处偏离',
    f'改动 L4 格 {len(chg_l4)}·偏离 {len(bad_l4)}', not bad_l4,
    '仅判定面＝BASE→DELIV 改动的 L4 格；未变更行的 T6 层 L4 不属本单判定面')

# ── C 全局一致性 ────────────────────────────────────────────
def cls(s):
    s = s.strip()
    if s.startswith('暂缓') or '暂缓面' in s or s.startswith('EXCLUDE'):
        return '暂缓'
    if s.startswith('新建'):
        return '新建'
    if '挂靠' in s:
        return '挂靠'
    return s
contra = []
for k, r in S7d.items():
    c = cls(r['S5决策'])
    if c == '新建':
        if r['存量状态'] != '新建': contra.append((r['序号'], k[1], '新建但存量=' + r['存量状态']))
        if '暂缓' in r['挡位归属']: contra.append((r['序号'], k[1], '新建但挡位=' + r['挡位归属']))
        if '暂缓' in r['挂载状态']: contra.append((r['序号'], k[1], '新建但挂载状态=' + r['挂载状态']))
        if '决策=暂缓' in r['证据链']: contra.append((r['序号'], k[1], '证据链仍写暂缓'))
    elif c == '暂缓':
        if r['挡位归属'] == '挂载面·常规': contra.append((r['序号'], k[1], '暂缓但挡位=挂载面·常规'))
        if '建议挂载' in r['挂载状态']: contra.append((r['序号'], k[1], '暂缓但挂载状态=建议挂载'))
        if '决策=挂靠' in r['证据链']: contra.append((r['序号'], k[1], '证据链仍写挂靠'))
    if r['L4逻辑实体'] == '未定（S7 待定挂载）' and r['L4承载表数(本批)'] != '0':
        contra.append((r['序号'], k[1], '未定但承载=' + r['L4承载表数(本批)']))
rec('C1', 'C', '行内自洽（S5决策 vs S7 自有列/证据链）', '0 行矛盾',
    f'{len({x[0] for x in contra})} 行矛盾', not contra,
    '；'.join(f'{x[0]}:{x[2]}' for x in contra))

inp = rows(DELIV, f'{B}/产物/S7_挂载目录输入.csv')
itab = {(r['数据库名'], r['表名']) for r in inp}
mnt = {(k[0], k[1]) for k, r in S7d.items() if r['挡位归属'].startswith('挂载面')}
miss_in = sorted(x[1] for x in mnt - itab)
extra_in = sorted(x[1] for x in itab - mnt)
sol = [(r['序号'], k[1]) for k, r in S7d.items() if (k[0], k[1]) in itab and cls(r['S5决策']) == '暂缓']
def wait(no, item, expect, actual, ok_desc, evidence):
    OUT.append(OrderedDict([('编号', no), ('类', 'C'), ('检查项', item), ('期望', expect),
                            ('实测', actual), ('结论', '待裁' if not ok_desc else 'PASS'),
                            ('证据/复跑', evidence)]))
wait('C2', '导入面与挂载面同向（派生件一致性·G-2 边界外）', '两侧集合相等',
     f'导入面 {len(inp)}·挂载面 {len(mnt)}·缺 {len(miss_in)}·越界 {len(extra_in)}', False,
     f'缺位={miss_in}；越界={extra_in}；该件不在本单 ④ 2 件边界，未授权不动→待 lead 裁 G-2')
wait('C2b', '导入面不含「已暂缓」行（业务后果·G-2 边界外）', '0 行', f'{len(sol)} 行：{sol}', False,
     '导入面 × S5决策=暂缓；随 G-2 边界裁一并销')
new_und = [(r['序号'], k[1]) for k, r in S7d.items()
           if r['L4逻辑实体'] == '未定（S7 待定挂载）' and cls(r['S5决策']) == '新建']
rec('C3', 'C', '未定态仅落在暂缓/挂靠行', '0 行', f'{len(new_und)} 行', not new_und, '未定态 × S5决策 分类')

def fold(s):
    s = s.strip().replace('T6回炉·', '').replace('T6·', '').replace('EN·', '')
    if s.startswith('暂缓') or '暂缓面' in s or s.startswith('EXCLUDE'):
        return '__SUS__'
    return s
common = [k for k in S7d if k in SPn]
raw_eq = sum(1 for k in common if S7d[k]['S5决策'] == SPn[k]['终裁结论'])
norm_eq = sum(1 for k in common if fold(S7d[k]['S5决策']) == fold(SPn[k]['终裁结论']))
rec('C4', 'C', 'S5决策 对 SP3@%s 逐键口径（披露可复跑）' % SP3, '键覆盖 250/250；值级须披露为非 0',
    f'共同键 {len(common)}/{len(SPn)}·原文相等 {raw_eq}·归一后 {norm_eq}·残差 {len(common) - norm_eq}',
    len(common) == len(SPn) and (raw_eq, norm_eq) == (172, 241),
    '逐键比 S7 S5决策 vs SP3 终裁结论（交付声明 250 覆盖/原文 172/归一 241，与本席口径一致）')

# ── C5 上游模板面 ───────────────────────────────────────────
import pandas as _pd
def l4_new(rev):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{B}/产物/L4L5变更申请_第2.3批_卷1.xlsx'], capture_output=True)
    df = _pd.read_excel(io.BytesIO(r.stdout), dtype=str).fillna('')
    return {x for x in df.loc[df['*变更类型'] == 'L4新增', 'L4逻辑实体名称'] if x}
need = {SPn[k]['终裁L4'] for k in S7d if k in SPn and SPn[k]['L4在册'] == '新建（本批）' and SPn[k]['终裁L4']}
have = l4_new(DELIV); miss = sorted(need - have)
rec('C5', 'C', '卷1 L4新增 覆盖 SP3 判新建 L4', '差集 0',
    f'SP3 判新建 {len(need)} 个·卷1 有 {len(have)} 个·缺 {len(miss)}：{miss}', not miss,
    f'卷1@{DELIV} L4新增 × SP3@{SP3} 终裁L4(在册=新建)')

# ── C6 上游 T6 行8 状态 ─────────────────────────────────────
def t6_row8(rev):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{B}/产物/S5_T6回炉判定_第2.3批.csv'], capture_output=True)
    for x in csv.DictReader(io.StringIO(r.stdout.decode('utf-8-sig'))):
        if x['序号'] == '8':
            return x['新结论']
    return ''
rec('C6', 'C', 'T6 回炉判定 行8 现行结论', '记录现状', f'@83ffb2e={t6_row8("83ffb2e")}', True,
    'S5_T6回炉判定 行8')

bad = [r for r in OUT if r['结论'] == 'FAIL']
waits = [r for r in OUT if r['结论'] == '待裁']
print(f'MUL-313 QC 复检 @{DELIV}：{len(OUT)} 项，FAIL {len(bad)}，待裁 {len(waits)}')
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
    w.writeheader(); w.writerows(OUT)
print(f'\n落盘：{out}')
sys.exit(1 if bad else 0)
