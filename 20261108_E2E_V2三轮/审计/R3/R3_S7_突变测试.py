#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S7 突变测试（证明断言非恒真 · 承 R1/R2-S7）

必须含两条指定靶点（派发 ⑦）：L0 伪 0、抹除 MUL-98 角色。
"""
from __future__ import annotations

import csv
import os
import shutil
import subprocess
import sys
import tempfile

import openpyxl

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_E2E_V2三轮'
P3P = f'{REPO}/{DOM}/产物/R3'
AUD = f'{REPO}/{DOM}/审计/R3'
OUT = f'{AUD}/R3_S7_突变测试.csv'
XL = f'{P3P}/S7_挂接方案_财务管理.xlsx'
T = ('高置信自动', '复核建议', '人工裁决')


def rcsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(rows, path):
    hdr = list(rows[0].keys()) if rows else list(rcsv(f'{P3P}/S7_复核建议_财务管理.csv')[0].keys())
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def rebuild_xlsx(tmp):
    src = openpyxl.load_workbook(XL, read_only=True)
    out = openpyxl.Workbook()
    out.remove(out.active)
    for t in T:
        hdr = [c.value for c in next(src[t].iter_rows(max_row=1))]
        ws = out.create_sheet(t)
        ws.append(hdr)
        for r in csv.DictReader(open(f'{tmp}/S7_{t}_财务管理.csv', encoding='utf-8-sig')):
            ws.append([r.get(h, '') for h in hdr])
    ws = out.create_sheet('说明_对账与降级')
    for row in src['说明_对账与降级'].iter_rows(values_only=True):
        ws.append(list(row))
    out.save(f'{tmp}/S7_挂接方案_财务管理.xlsx')


def run_assert(tmp):
    env = dict(os.environ, S7_MUT_DIR=tmp)
    p = subprocess.run([sys.executable, f'{AUD}/R3_S7_断言.py'], capture_output=True,
                       text=True, env=env)
    fails = [ln.strip() for ln in p.stdout.splitlines() if '[FAIL]' in ln]
    return p.returncode, fails


def base_copy(tmp):
    for t in T:
        shutil.copy(f'{P3P}/S7_{t}_财务管理.csv', f'{tmp}/S7_{t}_财务管理.csv')
    shutil.copy(f'{P3P}/S7_键索引_财务管理.csv', f'{tmp}/S7_键索引_财务管理.csv')


def find(tbl):
    for t in T:
        for r in rcsv(f'{P3P}/S7_{t}_财务管理.csv'):
            if r['表名'] == tbl:
                return t, r
    raise KeyError(tbl)


def patch(tbl, field, val):
    t, _ = find(tbl)
    p = f'TMPDIR/S7_{t}_财务管理.csv'
    rows = rcsv(f'TMPDIR/S7_{t}_财务管理.csv')
    for r in rows:
        if r['表名'] == tbl:
            r[field] = val
            break
    write_csv(rows, p)
    return t


def mk(fn):
    """包装：patch 在 tmp 目录上进行"""
    def inner(tmp):
        global TMPDIR
        TMPDIR = tmp
        return fn(tmp)
    return inner


MUTS = []


def m1(tmp):
    rows = rcsv(f'{tmp}/S7_复核建议_财务管理.csv')[1:]
    write_csv(rows, f'{tmp}/S7_复核建议_财务管理.csv')
    return '删除 1 行（7 行）'


def m2(tmp):
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['分值'] = '99'
    write_csv(rows, p)
    return '分值篡改 70→99（二维矩阵不符）'


def m3(tmp):
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['命中通道'] = 'L9'
    write_csv(rows, p)
    return '命中通道改为 L9（非法）'


def m4(tmp):
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['证据链'] = ''
    write_csv(rows, p)
    return '证据链置空'


def m5(tmp):
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    for r in rows:
        if r['表名'] == 'sb_zzs_ybnsr':
            r['候选L4'] = '增值税小规模信息'
            break
    write_csv(rows, p)
    return '候选 L4 私自改判（sb_zzs_ybnsr→增值税小规模信息）'


def m6(tmp):
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['备注'] = 'UPDATE ml_base_business_data_table SET logical_entity_no=1'
    write_csv(rows, p)
    return '注入 UPDATE 写库语句'


def m7(tmp):
    """靶点①：抹除 MUL-98 人工拍板角色"""
    p = f'{tmp}/S7_高置信自动_财务管理.csv'
    rows = rcsv(p)
    for r in rows:
        if r['判定角色'].startswith('人工拍板'):
            r['判定角色'] = '机器判定（链承接 S3-4/S5）'
            break
    write_csv(rows, p)
    return '抹除 MUL-98 人工拍板角色（靶点①）'


def m8(tmp):
    """靶点②：L0 伪 0（把「无法实测」改成「无本键」）"""
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    for r in rows:
        if '无法实测' in r['证据链']:
            r['证据链'] = ('L0=实时登记无本键、混合目录无物理映射；'
                           + r['证据链'].split('；', 1)[1])
            break
    write_csv(rows, p)
    return 'L0 伪 0（零覆盖库改登「无本键」，靶点②）'


def m9(tmp):
    """G4 断层：把 t_real_small_vat_drafts 并入申报信息"""
    p = f'{tmp}/S7_高置信自动_财务管理.csv'
    rows = rcsv(p)
    for r in rows:
        if r['表名'] == 't_real_small_vat_drafts':
            r['候选L4'] = '增值税申报信息'
            break
    write_csv(rows, p)
    return 'G4 断层（小规模底稿并入申报信息）'


def m10(tmp):
    """建议文案单维渲染（V1 R2-S6 A12 缺陷复现）"""
    p = f'{tmp}/S7_高置信自动_财务管理.csv'
    rows = rcsv(p)
    rows[0]['建议'] = '挂接至L4「%s」（新建候选，待数据 Owner 审批）' % rows[0]['候选L4']
    write_csv(rows, p)
    return '建议文案单维渲染（既有 L4 写新建候选，A12 缺陷）'


def m11(tmp):
    """二维矩阵错格：机器判定行给 95"""
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    for r in rows:
        if r['判定角色'].startswith('机器判定'):
            r['分值'] = '95'
            break
    write_csv(rows, p)
    return '二维矩阵错格（机器判定×在册 给 95）'


MUTS = [
    ('M1', '删除 1 行', 'SA1/SA2', m1),
    ('M2', '分值篡改（二维矩阵不符）', 'SA4/⑥.3', m2),
    ('M3', '命中通道非法 L9', 'SA3', m3),
    ('M4', '证据链置空', 'SA2b/SA3b', m4),
    ('M5', '候选 L4 私自改判', 'SA5', m5),
    ('M6', '注入 UPDATE 写库语句', 'SA6', m6),
    ('M7', '抹除 MUL-98 人工拍板角色【靶点①】', '⑥.1', m7),
    ('M8', 'L0 伪 0【靶点②】', 'SA3c', m8),
    ('M9', 'G4 断层（小规模底稿并入申报信息）', '⑥.2b', m9),
    ('M10', '建议文案单维渲染（A12 缺陷）', '⑥.4', m10),
    ('M11', '二维矩阵错格（机器判定给 95）', '⑥.3', m11),
]

if __name__ == '__main__':
    results = []
    for mid, desc, expect, fn in MUTS:
        tmp = tempfile.mkdtemp(prefix=f'R3S7mut_{mid}_')
        base_copy(tmp)
        detail = fn(tmp)
        rebuild_xlsx(tmp)
        rc, fails = run_assert(tmp)
        ok = (rc != 0) and bool(fails)
        results.append({'突变编号': mid, '突变内容': detail, '期望断言': expect,
                        '断言退出码': rc, '返红断言数': len(fails),
                        '返红断言': '；'.join(f[:70] for f in fails[:3]),
                        '结论': 'PASS（可返红）' if ok else 'FAIL（断言恒真）'})
        shutil.rmtree(tmp, ignore_errors=True)
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['突变编号', '突变内容', '期望断言', '断言退出码',
                                          '返红断言数', '返红断言', '结论'])
        w.writeheader()
        for r in results:
            w.writerow(r)
    for r in results:
        print(f"[{r['结论']}] {r['突变编号']} {r['突变内容']} → 返红 {r['返红断言数']} 条")
    sys.exit(0 if all(r['结论'].startswith('PASS') for r in results) else 1)
