# -*- coding: utf-8 -*-
"""MUL-160 终检：把本席四轮独立复算映射回原 31 项判据，落最终裁定件。
31 项编号 = 03_审计/复检_MUL-153_4bc7af0_20261109.csv 原判据编号。
附加项（A1/A2/B*/C*/D*）作为放大证据一并列出，不计入 31。
"""
import csv, os, hashlib

ROOT = '/home/knodo/multica_workspaces/belle-catal-7741f1d115a2/mul-160-397e6578db34/workdir'
SRC = {
    't1': os.path.join(ROOT, 'qc_snap/qc_terminal_b5c4a17.csv'),
    't2': os.path.join(ROOT, 'qc_snap/qc_第二轮复算_HEAD.csv'),
    't3': os.path.join(ROOT, 'qc_snap/qc_第三轮复算_HEAD.csv'),
    't4': os.path.join(ROOT, 'qc_snap/qc_第四轮复算_HEAD.csv'),
}
rows = []
for tag, p in SRC.items():
    for r in csv.DictReader(open(p, encoding='utf-8-sig')):
        rows.append((tag, r['编号'], r['检查项'], r['方法'], r['实测'], r['期望'], r['结论']))

idx = {}  # 占位，未使用
_unused = {cid.split('/')[0]: (tag, r) for tag, cid, _i, _m, _g, _e, _c in
       [(t, c, i, m, g, e, cc) for t, c, i, m, g, e, cc in
        [(t, c, i, m, g, e, cc) for t, c, i, m, g, e, cc in
         [(t, cid, item, method, got, exp, concl) for t, cid, item, method, got, exp, concl in rows]]]}

# 原 31 项 → 本席独立复算编号
MAP = [
    ('A0',      ['A0']),
    ('G1-1a',   ['G1-1a']),
    ('G1-1b',   ['G1-1b']),
    ('G1-2',    ['G1-2']),
    ('G1-3',    ['G1-3']),
    ('G2-F1',   ['G2-F1']),
    ('G2-F2',   ['D1/A11']),
    ('G2-F2b',  ['G2-F2b']),
    ('G2-F3a',  ['G2-F3a']),
    ('G2-F3b',  ['G2-F3b']),
    ('G2-F4',   ['G2-F4']),
    ('G2-F4b',  ['D2/A4']),
    ('G2-F5',   ['G2-F5']),
    ('G2-F6a',  ['G2-F6a']),
    ('G2-F6b',  ['G2-F6b']),
    ('G3-1',    ['G3-1']),
    ('G3-2',    ['G3-2']),
    ('G3-3',    ['G3-3']),
    ('G3-4',    ['B4', 'B5']),
    ('G3-5',    ['B6', 'B7']),
    ('G2-F6c',  ['G2-F6c']),
    ('G4-1',    ['C1']),
    ('G4-2',    ['C2']),
    ('G4-3',    ['G4-3', 'C3']),
    ('G4-4',    ['C4']),
    ('G4-5',    ['C5']),
    ('G3-6',    ['B1', 'B2', 'B3', 'C6']),
    ('G3-7',    ['C7']),
    ('G5-a',    ['G5-a']),
    ('G5-b',    ['G5-b']),
    ('G5-c',    ['G5-c']),
]

allrows = {}
for r in rows:
    allrows[r[1]] = r
    allrows.setdefault(r[1].split('/')[0], r)
final = []
for oid, mine_ids in MAP:
    got = []
    concl = 'PASS'
    for mid in mine_ids:
        if mid not in allrows:
            concl = 'FAIL'
            got.append(f'{mid}:缺证')
            continue
        r = allrows[mid]
        if r[6] != 'PASS':
            concl = 'FAIL'
        got.append(f'[{mid}] {r[4]}')
    src_desc = '+'.join(mine_ids)
    method = ' | '.join(f'{m}={allrows[m][3]}' for m in mine_ids if m in allrows)
    final.append([oid, f'本席独立复算 {src_desc}', method,
                  ' ‖ '.join(got),
                  '见各项期望列', concl])

nfail = sum(1 for r in final if r[-1] != 'PASS')
out = os.path.join(ROOT, 'qc_复检_MUL-160_HEAD_20261109.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['编号(原判据)', '本席复算项', '方法', '实测', '期望', '结论'])
    w.writerows(final)
print(f'31 项映射落盘：{len(final)} 行，非 PASS={nfail}')
print('md5', hashlib.md5(open(out, 'rb').read()).hexdigest()[:8])
for r in final:
    if r[-1] != 'PASS':
        print('  ', r[0], r[3])
