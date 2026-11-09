# -*- coding: utf-8 -*-
"""
MUL-191 注入实测：判 5b5818d 的 12 条断言有无恒真式（R-U4）
质检席：qc-auditor｜被审 commit：5b5818d

只读复算。对每条断言做「独立注入」（不重跑执行席注入逻辑，自建注入体），
核 real=True ∧ inj=False。凡 inj=True 即该断言在当前数据形态下不承重。

跑法：python3 03_审计/qc注入_MUL-191_5b5818d.py
输出：stdout 逐条 ＋ 03_审计/qc注入_MUL-191_5b5818d_结果.csv
"""
import collections
import copy
import csv
import hashlib
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_COMMIT = '5b5818d'

ROWS = []


def rec(no, kind, real, inj, detail):
    verdict = 'PASS（承重）' if (real and not inj) else (
        'FAIL（恒真/不承重）' if real else 'N/A（真表即 false）')
    ROWS.append({'断言': no, '注入方式': kind, '真表判据': real,
                 '注入后判据': inj, '结论': verdict, '备注': detail})
    print(f'  {no:4s} {kind[:46]:46s} real={str(real):5s} inj={str(inj):5s} → {verdict}')


def git_show(relpath, commit=REF_COMMIT):
    p = subprocess.run(['git', '-c', 'core.quotepath=false', 'show',
                        f'{commit}:20261109_第2.3批_跨域挂载/{relpath}'],
                       capture_output=True, text=True, cwd=REPO)
    return p.stdout.lstrip('﻿')


def rd(relpath, commit=REF_COMMIT):
    return list(csv.DictReader(git_show(relpath, commit).splitlines()))


# ── 判据复刻（与 S3_断言.py 同式，但注入体自建） ────────────────────────
def p_a1(rows, s2keys):
    k3 = {(r['数据库名'], r['表英文名称']) for r in rows}
    return (len(rows) == 292 and len(k3) == 292
            and not (k3 - s2keys) and not (s2keys - k3))


def p_a3(rows):
    row_ok = all((r['是否出流程'] == '是') == (r['处置类'] == 'EXCLUDE') for r in rows)
    flow = sum(1 for r in rows if r['是否出流程'] == '是')
    return row_ok and flow == 26 and sum(1 for r in rows if r['是否出流程'] == '否') == 266


def p_a5(rows):
    hits = [r for r in rows if r['L4候选']]
    if not hits:
        return False
    rate = sum(1 for r in hits if r['采纳候选证据类型'] == '表名') / len(hits)
    return rate < 0.05 and all(r['采纳候选证据类型'] and r['采纳候选证据类型'] != '表名'
                               for r in hits)


def p_a6(rows):
    n1 = sum(1 for r in rows if r['挂靠型'] == 'T1')
    n2 = sum(1 for r in rows if r['挂靠型'] == 'T2')
    ok = all(({'T1': 'T1', 'T2': 'T2'}.get(r['处置类'], '')) == r['挂靠型'] for r in rows)
    return ok and n1 == 2 and n2 == 143


def p_a9(count):
    return count == 13


def p_a12(observed, whitelist):
    return observed == whitelist


def main():
    rows = rd('产物/S3_L4归属候选.csv')
    s2 = rd('产物/S2_表画像_全量292.csv')
    s2keys = {(r['数据库名'], r['表英文名称']) for r in s2}

    print('=== 12 条断言的独立注入实测（注入体由本席自建，不复用执行席注入代码） ===\n')

    # A1
    rec('A1', '删末行（291 行）', p_a1(rows, s2keys), p_a1(rows[:-1], s2keys),
        '键集与行数双条件')
    rec('A1', '★等价交换：删 1 行＋复制另 1 行（行数 292 守恒、键集出现重复）',
        p_a1(rows, s2keys),
        p_a1(rows[:-1] + [dict(rows[1])], s2keys),
        '检验是否只靠 len(rows)==292 单条件承重')

    # A3
    inj = [dict(r) for r in rows]
    next(r for r in inj if r['处置类'] == 'EXCLUDE')['是否出流程'] = '否'
    rec('A3', '1 行 EXCLUDE→出流程=否（派发单指定反例）', p_a3(rows), p_a3(inj), '行级+计数')

    inj2 = [dict(r) for r in rows]
    next(r for r in inj2 if r['处置类'] == 'EXCLUDE')['是否出流程'] = '否'
    next(r for r in inj2 if r['处置类'] == 'T1')['是否出流程'] = '是'
    flow2 = sum(1 for r in inj2 if r['是否出流程'] == '是')
    rec('A3', '★★等价交换：EXCLUDE↓＋T1↑（出流程计数守恒 26）', p_a3(rows), p_a3(inj2),
        f'计数项仍真（flow={flow2}），仅行级互斥项返红 → 证明 A3 未被弱化为纯计数断言')

    # A5
    inj = [dict(r) for r in rows]
    next(r for r in inj if r['L4候选'])['采纳候选证据类型'] = '表名'
    hits = [r for r in inj if r['L4候选']]
    rate = sum(1 for r in hits if r['采纳候选证据类型'] == '表名') / len(hits)
    rec('A5', '1 价行改「仅表名」', p_a5(rows), p_a5(inj),
        f'率项={rate:.4f}<0.05 不返红，返红由 all(证据类型≠表名) 承担')
    mounted = [r for r in rows if r['是否转S5'] == '否' and r['处置类'] != 'EXCLUDE']
    # 口径对照（非注入）：说明审计说明所用的 16 分母与断言实际 68 分母的差别
    note_rate68, note_rate16 = 1 / len(hits), 1 / len(mounted)
    ROWS.append({'断言': 'A5(口径对照)', '注入方式': '不属注入：审计说明分母 16 vs 断言分母 68',
                 '真表判据': '—', '注入后判据': '—',
                 '结论': '记录',
                 '备注': f'注入 1 行后：率项 1/68={note_rate68:.4f}（<0.05，率项不返红）；'
                         f'若用审计说明的 1/16={note_rate16:.4f}（≥0.05）。'
                         f'实际返红由 all(证据类型≠表名) 承担 → 判据可失败但描述错'})
    print(f'  A5(口径对照) 1/68={note_rate68:.4f} / 1/16={note_rate16:.4f} → 记录')

    # A6
    inj = [dict(r) for r in rows]
    next(r for r in inj if r['处置类'] == 'T2')['挂靠型'] = ''
    rec('A6', '清空 1 行 T2 的挂靠型（T2 计数 142）', p_a6(rows), p_a6(inj), '计数+逐行同向')

    inj2 = [dict(r) for r in rows]
    a = next(r for r in inj2 if r['处置类'] == 'T2' and r['挂靠型'] == 'T2')
    b = next(r for r in inj2 if r['处置类'] == 'NORMAL' and not r['挂靠型'])
    a['挂靠型'], b['挂靠型'] = '', 'T2'
    rec('A6', '★★等价交换：T2 行清空＋NORMAL 行填 T2（计数 2/143 守恒）', p_a6(rows), p_a6(inj2),
        '计数项守恒，逐行同向项返红 → A6 未弱化为纯计数')

    # A9
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
    names, pairs = set(), set()
    for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
        if r[24]:
            tn = str(r[24]).strip().lower()
            names.add(tn)
            pairs.add(((r[22] or '').strip().lower() + '.' + tn))
    wb.close()
    cnt_name = sum(1 for r in rows if r['表英文名称'].lower() in names)
    cnt_pair = sum(1 for r in rows if (r['数据库名'].lower() + '.' + r['表英文名称'].lower()) in pairs)
    rec('A9', '改回仅 (库.表) 键（派发单指定反例）', p_a9(cnt_name), p_a9(cnt_pair),
        f'表名级={cnt_name}／对级={cnt_pair}')

    # A12：两种状态各测一次
    wl = {'产物/S3_L4归属候选.csv', '产物/S3_转S5终裁清单.csv', '审计/S3_自证件_快速版.csv',
          '审计/S3_执行脚本.py', '审计/S3_断言.py', '审计/S3_审计说明_快速版.md',
          '审计/S3_修复记录_20261110.csv'}
    committed = {l.split('\t', 1)[1].split('/', 1)[1]
                 for l in subprocess.run(
                     ['git', '-c', 'core.quotepath=false', 'show', '--name-status',
                      '--format=', REF_COMMIT], capture_output=True, text=True,
                     cwd=REPO).stdout.splitlines() if l.strip()}
    gp = subprocess.run(['git', '-c', 'core.quotepath=false', 'status', '--porcelain', '--',
                         '20261109_第2.3批_跨域挂载/产物', '20261109_第2.3批_跨域挂载/审计'],
                        capture_output=True, text=True, cwd=REPO)
    observed = set()
    for line in gp.stdout.splitlines():
        path = line[3:].strip().strip('"')
        parts = path.split('/', 1)
        if len(parts) == 2 and '__pycache__' not in path:
            observed.add(parts[1])
    rec('A12', '提交前（staged 态）', p_a12(committed, wl), p_a12(committed | {'审计/__inj.csv'}, wl),
        '提交前可承重')
    rec('A12', '★提交后（porcelain 观测态）', p_a12(observed, wl), p_a12(observed, wl),
        f'porcelain 实测 {len(observed)} 件；交付后恒为空集 → 该断言在交付态必然 FAIL（状态依赖，非恒真但不可复跑）')

    # ── 输出 ──────────────────────────────────────────────────────────
    out = os.path.join(REPO, '20261109_第2.3批_跨域挂载/审计',
                       'qc注入_MUL-191_5b5818d_结果.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['断言', '注入方式', '真表判据', '注入后判据', '结论', '备注'],
                           quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(ROWS)
    print(f'\n[WRITE] {os.path.relpath(out, REPO)} {len(ROWS)} 条')
    bad = [r for r in ROWS if r['结论'].startswith('FAIL')]
    print(f'[RESULT] 不承重/不可复跑 {len(bad)} 条')


if __name__ == '__main__':
    main()
