#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S7 突变测试（证明断言非恒真 · 承 R1-S7 6/6 做法）

对产物副本注入已知缺陷 → 重建同构 xlsx → 跑 R2_S7_断言.py，须返 FAIL。
原产物全程只读，测试在临时目录进行（S7_MUT_DIR 仅重定向 S7 产物，不改输入）。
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
P2P = f'{REPO}/{DOM}/产物/R2'
AUD = f'{REPO}/{DOM}/审计/R2'
OUT = f'{AUD}/R2_S7_突变测试.csv'
XL = f'{P2P}/S7_挂接方案_财务管理.xlsx'
T = ('高置信自动', '复核建议', '人工裁决')


def snapshot():
    return {t: rcsv(f'{P2P}/S7_{t}_财务管理.csv') for t in T}


def rcsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(t, rows, path):
    hdr = list(rows[0].keys()) if rows else list(snapshot()['复核建议'][0].keys())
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
    p = subprocess.run([sys.executable, f'{AUD}/R2_S7_断言.py'], capture_output=True,
                       text=True, env=env)
    fails = [ln.strip() for ln in p.stdout.splitlines() if '[FAIL]' in ln]
    return p.returncode, fails


def base_copy(tmp):
    for t in T:
        shutil.copy(f'{P2P}/S7_{t}_财务管理.csv', f'{tmp}/S7_{t}_财务管理.csv')
    shutil.copy(f'{P2P}/S7_键索引_财务管理.csv', f'{tmp}/S7_键索引_财务管理.csv')


# ---- 6 类突变 ----
def m1(tmp):                      # 删一行 → SA1/SA2
    rows = rcsv(f'{tmp}/S7_复核建议_财务管理.csv')[1:]
    write_csv('复核建议', rows, f'{tmp}/S7_复核建议_财务管理.csv')
    return '删除 1 行（14 行）'


def m2(tmp):                      # 分值篡改 → 分值口径
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['分值'] = '99'
    write_csv('复核建议', rows, p)
    return '分值篡改 70→99（存量口径不符）'


def m3(tmp):                      # 通道非法 → SA3
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['命中通道'] = 'L9'
    write_csv('复核建议', rows, p)
    return '命中通道改为 L9（非法）'


def m4(tmp):                      # 证据链置空 → SA2b/SA3b
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['证据链'] = ''
    write_csv('复核建议', rows, p)
    return '证据链置空'


def m5(tmp):                      # 候选私改 → SA5
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    for r in rows:
        if r['表名'] == 'TBL_IIF_WAREHOUSE':
            r['候选L4'] = '库存管理信息'
            break
    write_csv('复核建议', rows, p)
    return '候选 L4 私自改判（TBL_IIF_WAREHOUSE→库存管理信息）'


def m6(tmp):                      # 注入写库 → SA6
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['备注'] = 'UPDATE ml_base_business_data_table SET logical_entity_no=1'
    write_csv('复核建议', rows, p)
    return '注入 UPDATE 写库语句'


def m7(tmp):                      # MUL-98 角色抹除 → ⑤
    p = f'{tmp}/S7_高置信自动_财务管理.csv'
    rows = rcsv(p)
    rows[0]['判定角色'] = '机器判定（链承接 S3-4/S5）'
    write_csv('高置信自动', rows, p)
    return '抹除 MUL-98 人工拍板角色（改机器判定）'


def m8(tmp):                      # L0 伪 0 → SA3c
    p = f'{tmp}/S7_复核建议_财务管理.csv'
    rows = rcsv(p)
    rows[0]['证据链'] = 'L0=实时登记无本键、混合目录无物理映射；' + rows[0]['证据链'].split('；', 1)[1]
    write_csv('复核建议', rows, p)
    return 'L0 伪 0（源零覆盖库仍登「无本键」）'


MUTS = [
    ('M1', '删除 1 行', 'SA1/SA2 返红', m1),
    ('M2', '分值篡改（存量口径不符）', 'SA4 分值口径返红', m2),
    ('M3', '命中通道非法 L9', 'SA3 返红', m3),
    ('M4', '证据链置空', 'SA2b/SA3b 返红', m4),
    ('M5', '候选 L4 私自改判', 'SA5 返红', m5),
    ('M6', '注入 UPDATE 写库语句', 'SA6 返红', m6),
    ('M7', '抹除 MUL-98 人工拍板角色', '⑤ 返红', m7),
    ('M8', 'L0 伪 0（A32 违例）', 'SA3c 返红', m8),
]

if __name__ == '__main__':
    results = []
    for mid, desc, expect, fn in MUTS:
        tmp = tempfile.mkdtemp(prefix=f'R2S7mut_{mid}_')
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
