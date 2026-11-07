#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S7 突变测试（R-2 沉淀：证明断言非恒真）

对产物副本注入已知缺陷，跑 S7_断言.py，须返 FAIL。原产物全程只读，测试在临时副本上进行。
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
P1P = f'{REPO}/{DOM}/产物/R1'
AUD = f'{REPO}/{DOM}/审计/R1'
OUT = f'{AUD}/S7_突变测试.csv'

orig = {t: f'{P1P}/S7_{t}_财务管理.csv' for t in ('高置信自动', '复核建议', '人工裁决')}
XL = f'{P1P}/S7_挂接方案_财务管理.xlsx'


def snapshot():
    return {(t, r['库名'], r['表名']): dict(r)
            for t, p in orig.items()
            for r in csv.DictReader(open(p, encoding='utf-8-sig'))}


def write_csv_subset(t, rows, path):
    hdr = list(next(iter(snapshot().values())).keys())
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def rebuild_xlsx(tmp):
    """由（已突变的）三档 CSV 重建同构 xlsx，使 xlsx 面断言同样吃突变"""
    src = openpyxl.load_workbook(XL, read_only=True)
    out = openpyxl.Workbook()
    out.remove(out.active)
    for t in ('高置信自动', '复核建议', '人工裁决'):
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
    """在临时目录跑断言（通过环境变量重定向产物路径）"""
    env = dict(os.environ, S7_MUT_DIR=tmp)
    p = subprocess.run([sys.executable, f'{AUD}/S7_断言.py'], capture_output=True,
                       text=True, env=env)
    fails = [ln.strip() for ln in p.stdout.splitlines() if '[FAIL]' in ln]
    return p.returncode, fails


MUTS = []


def case(mid, desc, expect_assert, mutate):
    MUTS.append((mid, desc, expect_assert, mutate))


# M1 删一行（SA2 每表一条结论）
def m1(tmp):
    snap = snapshot()
    rows = [r for (t, _, _), r in snap.items() if t == '复核建议'][1:]
    write_csv_subset('复核建议', rows, f'{tmp}/S7_复核建议_财务管理.csv')
    shutil.copy(f'{tmp}/S7_复核建议_财务管理.csv', f'{tmp}/S7_复核建议_mut.csv')
    return 'S7_复核建议_财务管理.csv', rows


# M2 分值篡改为 95（双卡阈值：应落高置信但仍留复核档 → 或档位与分值不符）
def m2(tmp):
    snap = snapshot()
    rows = [r for (t, _, _), r in snap.items() if t == '复核建议']
    rows[0] = dict(rows[0], 分值='95')
    write_csv_subset('复核建议', rows, f'{tmp}/S7_复核建议_财务管理.csv')
    return 'S7_复核建议_财务管理.csv', rows


# M3 通道改为非法值
def m3(tmp):
    snap = snapshot()
    rows = [r for (t, _, _), r in snap.items() if t == '复核建议']
    rows[0] = dict(rows[0], 命中通道='L9')
    write_csv_subset('复核建议', rows, f'{tmp}/S7_复核建议_财务管理.csv')
    return 'S7_复核建议_财务管理.csv', rows


# M4 必填空值（证据链置空）
def m4(tmp):
    snap = snapshot()
    rows = [r for (t, _, _), r in snap.items() if t == '复核建议']
    rows[0] = dict(rows[0], 证据链='')
    write_csv_subset('复核建议', rows, f'{tmp}/S7_复核建议_财务管理.csv')
    return 'S7_复核建议_财务管理.csv', rows


# M5 候选 L4 改判（SA5 不一致且无理由）
def m5(tmp):
    snap = snapshot()
    rows = [r for (t, _, _), r in snap.items() if t == '复核建议']
    rows[0] = dict(rows[0], 候选L4='费用调整信息', 备注='')
    write_csv_subset('复核建议', rows, f'{tmp}/S7_复核建议_财务管理.csv')
    return 'S7_复核建议_财务管理.csv', rows


# M6 注入写库语句（SA6）
def m6(tmp):
    snap = snapshot()
    rows = [r for (t, _, _), r in snap.items() if t == '复核建议']
    rows[0] = dict(rows[0], 备注='UPDATE ml_base_business_data_table SET logical_entity_no=1')
    write_csv_subset('复核建议', rows, f'{tmp}/S7_复核建议_财务管理.csv')
    return 'S7_复核建议_财务管理.csv', rows


if __name__ == '__main__':
    base = {t: [r for (tt, _, _), r in snapshot().items() if tt == t] for t in orig}
    results = []
    for mid, desc, expect, mut in [
        ('M1', '删除 1 行（55 行）', 'SA1/SA2 返红', m1),
        ('M2', '分值篡改 70→95（档位不变）', 'SA4 双卡阈值返红', m2),
        ('M3', '命中通道改为 L9（非法）', 'SA3 返红', m3),
        ('M4', '证据链置空', 'SA2b 返红', m4),
        ('M5', '候选 L4 私自改判且无理由', 'SA5 返红', m5),
        ('M6', '注入 UPDATE 写库语句', 'SA6 返红', m6),
    ]:
        tmp = tempfile.mkdtemp(prefix=f'S7mut_{mid}_')
        for t, rows in base.items():
            write_csv_subset(t, rows, f'{tmp}/S7_{t}_财务管理.csv')
        shutil.copy(f'{P1P}/S7_键索引_财务管理.csv', f'{tmp}/S7_键索引_财务管理.csv')
        mut(tmp)
        rebuild_xlsx(tmp)
        rc, fails = run_assert(tmp)
        ok = (rc != 0) and bool(fails)
        results.append({'突变编号': mid, '突变内容': desc, '期望断言': expect,
                        '断言退出码': rc, '返红断言数': len(fails),
                        '返红断言': '；'.join(f[:60] for f in fails[:3]),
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
