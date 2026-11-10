#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-243 增量复检（qc-auditor 本席）：修复 commit 7710352（承接本席 FAIL@f85806e 的必改 1/2）
裁定范围（增量面）＝ 差异表「行号列」＋「附页 B1 清单」＋零旁损；已 PASS 面（492 行交付件本体、N2 处置、硬门）承接 f85806e 裁定不重检。
全部实测现写。输出 03_审计/抽检记录_MUL-243_7710352_增量_qc-auditor.csv
"""
import os, re, csv, subprocess, hashlib
from collections import Counter

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
os.chdir(REPO)

FIX   = '7710352'      # 修复 commit
BASE  = 'f85806e'      # 本席上一轮裁定钉的交付 commit
XLSX  = '20261109_三批两模板交付_20261110/L4L5变更申请_第2.1批_卷1.xlsx'
DIFF  = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_差异表.csv'
FIXREC= '03_审计/修复记录_MUL-243_S9销项N1N2.csv'
CERT  = '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_自证件.csv'
REG   = '04_知识/平台四目录/业务目录.xlsx'
OUT   = '03_审计/抽检记录_MUL-243_7710352_增量_qc-auditor.csv'

import openpyxl
WL = re.compile(r'^[一-龥A-Za-z0-9_]+$')

def gitshow(rev, path):
    return subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, cwd=REPO).stdout
def md5b(b): return hashlib.md5(b).hexdigest()
def md5f(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()

cert = []
def add(cid, cls, method, n, res, detail):
    cert.append([cid, cls, method, n, res, detail])

tmp = os.path.join(REPO, '03_审计')
def load(rev):
    p = os.path.join(tmp, f'_tmp_243_{rev}.xlsx')
    open(p, 'wb').write(gitshow(rev, XLSX))
    wb = openpyxl.load_workbook(p, data_only=True)
    rows = list(wb['变更申请明细'].iter_rows(values_only=True))
    os.remove(p)
    return rows

rows_base = load(BASE)
rows_fix  = load(FIX)
body_base, body_fix = rows_base[1:], rows_fix[1:]
hdr = rows_base[0]

diff_base = list(csv.reader(open(os.devnull) if False else __import__('io').StringIO(
    gitshow(BASE, DIFF).decode('utf-8-sig'))))
diff_fix_raw = gitshow(FIX, DIFF).decode('utf-8-sig')
diff_fix = list(csv.reader(__import__('io').StringIO(diff_fix_raw)))

rec_base = gitshow(BASE, FIXREC)
rec_fix  = gitshow(FIX, FIXREC)
xlsx_base_md5 = md5b(gitshow(BASE, XLSX))
xlsx_fix_md5  = md5b(gitshow(FIX, XLSX))

# ---------- A0 开检断言 ----------
have = subprocess.run(['git', 'cat-file', '-e', f'{FIX}^{{commit}}'], cwd=REPO).returncode == 0
anc = subprocess.run(['git', 'merge-base', '--is-ancestor', BASE, FIX], cwd=REPO).returncode == 0
add('A0-1 修复 commit 在本容器独立可取', 'A0', 'git cat-file -e / merge-base', 1,
    'PASS' if have and anc else 'FAIL', f'{FIX} 存在={have}；{BASE} 为其祖先={anc}')
changed_files = [l for l in subprocess.run(['git', 'diff', '--name-only', f'{FIX}^', FIX],
                                           capture_output=True, text=True, cwd=REPO).stdout.splitlines() if l.strip()]
def unquote(s):
    s = s.strip()
    if s.startswith('"'):
        return s.strip('"').encode().decode('unicode_escape').encode('latin1').decode('utf-8')
    return s
norm = {unquote(c) for c in changed_files}
EXPECT = {DIFF, FIXREC}
add('A0-2 修复面恰为裁定边界内 2 件（xlsx 零触碰）', 'A0', 'git diff --name-only', len(changed_files),
    'PASS' if norm == EXPECT else 'FAIL', f'实改 {sorted(norm)}；越界 {sorted(norm - EXPECT)}')
xlsx_parent_md5 = md5b(gitshow(f'{FIX}^', XLSX))
add('A0-3 xlsx 在修复 commit 内零改动（对比本 commit 的直接父）', 'A0', 'md5(blob@7710352^) vs md5(blob@7710352)', 1,
    'PASS' if xlsx_parent_md5 == xlsx_fix_md5 else 'FAIL',
    f'{FIX}^={xlsx_parent_md5}；{FIX}={xlsx_fix_md5}（注：{BASE} 面为 {xlsx_base_md5}，差异由他链 a2f7315 引入，非本修复席）')
add('A0-4 自证件/md5清单 零触碰', 'A0', 'git diff 文件集', 2,
    'PASS' if CERT not in norm and '20261109_三批两模板交付_20261110/md5清单.csv' not in norm else 'FAIL',
    'CERT 未改=' + str(CERT not in norm) + '；md5清单未改=' + str('20261109_三批两模板交付_20261110/md5清单.csv' not in norm))

# ---------- B-20 行号可定位（增量面 100%） ----------
seq2row = {r[0]: i + 2 for i, r in enumerate(body_fix)}
bad = []
n_loc = 0
for r in csv.DictReader(__import__('io').StringIO(diff_fix_raw)):
    m = re.match(r'行(\d+)·序(\d+)$', r['Excel行号·序号'])
    if not m: continue
    n_loc += 1
    xl, sq = int(m.group(1)), int(m.group(2))
    if seq2row.get(sq) != xl: bad.append((r['项'][:2], r['Excel行号·序号'], seq2row.get(sq)))
add('B-20 差异表「行X·序Y」全部可定位（77 N1＋28 N2＝105 条）', 'B', '序号→Excel行 回算（对 7710352 面 xlsx）', n_loc,
    'PASS' if not bad else 'FAIL',
    f'错位 {len(bad)}/{n_loc}；样例 {bad[:3]}' if bad else f'{n_loc}/{n_loc} 可定位；N1 首「行417·序416」末「行493·序492」')

# ---------- B-21 附页 B1 清单完整性 ----------
reg = openpyxl.load_workbook(REG, read_only=True)['0']
_it = reg.iter_rows(values_only=True); next(_it)
REG_ATTR = {str(r[3]).strip() for r in _it if r[3]}
for tag, body in (('f85806e面', body_base), ('7710352面', body_fix)):
    b1 = [i + 2 for i, r in enumerate(body) if r[1] == 'L5新增'
          and str(r[8]).strip() in REG_ATTR and not WL.match(str(r[8]).strip())]
    listed = sorted(int(re.match(r'行(\d+)$', r['Excel行号·序号']).group(1))
                    for r in csv.DictReader(__import__('io').StringIO(diff_fix_raw))
                    if r['项'].startswith('附页') and re.match(r'行(\d+)$', r['Excel行号·序号']))
    add(f'B-21 附页 B1 清单完整性（{tag}）', 'B', '附页行号集 vs 在册口径实测 B1 行集', len(b1),
        'PASS' if set(listed) == set(b1) else 'FAIL',
        f'实测 B1 {len(b1)} 行／附页 {len(listed)} 行；集合全等={set(listed) == set(b1)}；缺 {sorted(set(b1)-set(listed))}；多 {sorted(set(listed)-set(b1))}')
# 附页名值逐一回读交付件
body_map = {'f85806e面': body_base, '7710352面': body_fix}
for tag, body in body_map.items():
    badname = []
    for r in csv.DictReader(__import__('io').StringIO(diff_fix_raw)):
        if not r['项'].startswith('附页'): continue
        m = re.match(r'行(\d+)$', r['Excel行号·序号'])
        if not m: continue
        x = int(m.group(1))
        if str(body[x - 2][8]).strip() != r['修复前']: badname.append(x)
    add(f'B-21b 附页名值逐字＝交付件（{tag}）', 'B', '行号回读比对', len(body),
        'PASS' if not badname else 'FAIL', f'不一致 {len(badname)} 行 {badname[:5]}')

# ---------- 零旁损：差异表逐单元格 diff ----------
EXPECT_COLS = {'Excel行号·序号'}
bmap = {(r[0], r[2], r[3]): r for r in diff_base[1:]}
cell_changes = []
for r in diff_fix[1:]:
    k = (r[0], r[2], r[3])
    if k in bmap:
        for j, (x, y) in enumerate(zip(bmap[k], r)):
            if x != y: cell_changes.append((r[0][:2], r[2], diff_base[0][j], x, y))
add('B-22 零旁损：差异表既有行逐格 diff 仅行号列变更', 'B', '逐单元格 diff（135 行×7 列）', len(diff_base) - 1,
    'PASS' if cell_changes and all(c[2] in EXPECT_COLS for c in cell_changes) else ('FAIL' if cell_changes else 'PASS'),
    f'变更单元格 {len(cell_changes)}，列分布 {dict(Counter(c[2] for c in cell_changes))}'
    + ('' if cell_changes else '（无既有行变更）'))
n2_old = [r for r in diff_base[1:] if r[0].startswith('N2')]
n2_new = [r for r in diff_fix[1:] if r[0].startswith('N2')]
add('B-23 零旁损：N2 段 28 条逐字未动', 'B', '整行比对', len(n2_old),
    'PASS' if n2_old == n2_new else 'FAIL', f'字节全等={n2_old == n2_new}')
ap_old = [r for r in diff_base[1:] if r[0].startswith('附页')]
ap_new = [r for r in diff_fix[1:] if r[0].startswith('附页')]
add('B-24 附页既有 28 行逐字保留＋恰增 9 行', 'B', '整行比对＋集合差', len(ap_old),
    'PASS' if all(x in ap_new for x in ap_old) and len(ap_new) - len(ap_old) == 9 else 'FAIL',
    f'旧 {len(ap_old)}／新 {len(ap_new)}；旧行全保留={all(x in ap_new for x in ap_old)}；新增 {len(ap_new)-len(ap_old)}')
# N1 行只改行号列
old_n1 = {int(re.search(r'序(\d+)$', r[2]).group(1)): r for r in diff_base[1:] if r[0].startswith('N1')}
new_n1 = {int(re.search(r'序(\d+)$', r[2]).group(1)): r for r in diff_fix[1:] if r[0].startswith('N1')}
badn1 = [(s, j) for s in old_n1 for j, (x, y) in enumerate(zip(old_n1[s], new_n1[s]))
         if x != y and diff_base[0][j] != 'Excel行号·序号']
add('B-25 零旁损：N1 段 77 条仅行号列变更（值列逐字未动）', 'B', '逐单元格 diff', len(old_n1),
    'PASS' if not badn1 and set(old_n1) == set(new_n1) else 'FAIL',
    f'非行号列变更 {len(badn1)}；序号集全等={set(old_n1) == set(new_n1)}')

# ---------- 副本与体量 ----------
add('B-26 修复记录副本与差异表字节全等', 'B', 'blob md5 比对（原始字节）', 2,
    'PASS' if md5b(rec_fix) == md5b(gitshow(FIX, DIFF)) else 'FAIL',
    f'diff={md5b(gitshow(FIX, DIFF))}；fixrec={md5b(rec_fix)}')
add('B-27 修复后体量：N1 77／N2 28／附页 37（含表头 38）／数据行 143', 'B', '分组计数', len(diff_fix) - 1,
    'PASS' if (len(diff_fix) - 1 == 143
               and sum(1 for r in diff_fix[1:] if r[0].startswith('N1')) == 77
               and sum(1 for r in diff_fix[1:] if r[0].startswith('N2')) == 28
               and sum(1 for r in diff_fix[1:] if r[0].startswith('附页')) == 38) else 'FAIL',
    f'数据行 {len(diff_fix)-1}；N1 77／N2 28／附页 {sum(1 for r in diff_fix[1:] if r[0].startswith("附页"))}')

# ---------- 交付件本体承接（不重检，确认本轮未碰） ----------
rows_parent = load(f'{FIX}^'); body_parent = rows_parent[1:]
same_rows = sum(1 for i in range(len(body_parent)) if body_parent[i] == body_fix[i])
add('C-1 承接：交付件 492 行在本 commit 内逐行未动（父版 vs 本版）', 'C', '逐行比对', len(body_parent),
    'PASS' if body_parent == body_fix else 'FAIL', f'一致 {same_rows}/{len(body_parent)}')
# f85806e → 现行版 的差异归因（他链 a2f7315），逐格列明
delta = [(i + 2, hdr[j], body_base[i][j], body_fix[i][j])
         for i in range(len(body_base)) for j in range(len(hdr)) if body_base[i][j] != body_fix[i][j]]
add('C-1b f85806e→现行 xlsx 差异归因（他链 a2f7315·非本修复席）', 'C', '逐单元格 diff', len(body_base),
    'PASS' if len(delta) == 3 and all(d[1] == '*变更原因说明' and d[0] in (15, 16, 17) for d in delta) else 'FAIL',
    f'变更单元格 {len(delta)}：行 {[(d[0], d[1]) for d in delta]}；191 行新增面与 14 行 N2 面逐字未动')

# ---------- 执行脚本可复跑性（登记项核验） ----------
script = gitshow(FIX, '20261109_三批两模板交付_20261110/审计/S9销项_N1N2_执行脚本.py').decode('utf-8')
resid = ('行{s+415}' in script) or ("行{s+415}" in script) or ('s+415' in script)
ap_end = "for i, r in enumerate(body):" in script
add('C-2 差异表生成脚本是否已同步修复（防回灌）', 'C', '脚本源读取（行号式/附页面）', 2,
    'FAIL' if resid else 'PASS',
    f'脚本仍含 s+415 生成式={resid}；附页仍从修复前 body 生成={ap_end}；'
    '→ 复跑旧脚本将回灌 +414 行号与 28 行附页（修件本身不受影响，已由本席独立复算复核）')

# ---------- 写盘 ----------
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '类别', '实测方法', '覆盖数', '结论', '实测明细'])
    w.writerows(cert)
fails = [c for c in cert if c[4] == 'FAIL']
print(f'记录 {len(cert)} 条 → {OUT}')
print(f"PASS {sum(1 for c in cert if c[4]=='PASS')} / FAIL {len(fails)}")
for c in fails: print('FAIL:', c[0], '|', c[5][:260])
