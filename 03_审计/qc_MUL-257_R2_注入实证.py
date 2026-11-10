#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-257 R2 注入实证：A6 可失败性 + pin_check 拦截（全部脚本实测现写，禁手填）

四个注入，每个都实际改写输入并调用被测件，结论从被测件输出解析后落盘：
  I1 基准多一张表         → 期望 FAIL（缺行 1）
  I2 基准少一张表         → 期望 FAIL（超范围 1）
  I3 交付删一条 L4新增行   → 期望 FAIL（缺行 1）
  I4 钉点改到上游旧版本    → 期望 pin_check exit≠0（混版拦截）
"""
import csv
import io
import os
import re
import shutil
import subprocess
import tempfile

import openpyxl

ROOT = '/home/knodo/catalog-workspace'
B = '20261109_第2.3批_跨域挂载'
R2 = 'a102532'
WORK = os.path.join(ROOT, '03_审计')
OUT = os.path.join(WORK, 'qc_MUL-257_R2_A6注入实证.csv')
S9 = os.path.join(ROOT, '03_审计', 'S9_两模板结构断言.py')


def blob(commit, rel):
    r = subprocess.run(['git', '-C', ROOT, 'show', f'{commit}:{B}/{rel}'],
                       capture_output=True)
    assert r.returncode == 0, r.stderr[:200]
    return io.BytesIO(r.stdout)


def dump(commit, rel, dst):
    with open(dst, 'wb') as f:
        f.write(blob(commit, rel).read())
    return dst


def write_base(path, tables):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['表英文名称', '存量状态', 'L4逻辑实体'])
        for t in tables:
            w.writerow([t, '新建', '检验执行标准信息'])


def run_a6(base, l4l5s, suspend, csv_out):
    cmd = ['python3', S9, '--l3', L3, '--s7', base,
           '--s7-table-col', '表英文名称', '--s7-status-col', '存量状态',
           '--s7-status-values', '新建', '--s7-l4-col', 'L4逻辑实体',
           '--suspend', suspend, '--csv-out', csv_out, '--quiet']
    for p in l4l5s:
        cmd += ['--l4l5', p]
    r = subprocess.run(cmd, capture_output=True, text=True)
    concl, meas = '', ''
    if os.path.exists(csv_out):
        for row in csv.DictReader(open(csv_out, encoding='utf-8-sig')):
            if row['编号'] == 'A6':
                concl, meas = row['结论'], row['实测']
    return r.returncode, concl, meas


def main():
    tmp = tempfile.mkdtemp(prefix='qc257_inj_')
    try:
        global L3
        L3 = dump('8e37ae7', '产物/L3变更申请_第2.3批.xlsx', os.path.join(tmp, 'l3.xlsx'))
        v1 = dump('da0239b', '产物/L4L5变更申请_第2.3批_卷1.xlsx', os.path.join(tmp, 'v1.xlsx'))
        v2 = dump('804b93c', '产物/L4L5变更申请_第2.3批_卷2.xlsx', os.path.join(tmp, 'v2.xlsx'))
        sus = dump('da0239b', '产物/暂缓清单_S8_第2.3批.csv', os.path.join(tmp, 'sus.csv'))
        import pandas as pd
        s = pd.read_csv(sus, encoding='utf-8-sig', dtype=str).fillna('')
        s['对象'] = s['表英文名称']
        sus_mapped = os.path.join(tmp, 'sus_mapped.csv')
        s.to_csv(sus_mapped, index=False, encoding='utf-8-sig')

        rows = []
        base_ok = os.path.join(tmp, 'base_ok.csv')
        write_base(base_ok, ['executive_standard', 'executive_standard_attr'])
        rc0, c0, m0 = run_a6(base_ok, [v1, v2], sus_mapped, os.path.join(tmp, 'o0.csv'))
        rows.append(['I0 无注入（对照）', 'R2 钉点基准＋在盘两卷', 'rc=0 ∧ A6=PASS',
                     f'rc={rc0}｜{c0}', m0[:220]])

        b1 = os.path.join(tmp, 'base_extra.csv')
        write_base(b1, ['executive_standard', 'executive_standard_attr', 'dummy_not_in_delivery'])
        rc1, c1, m1 = run_a6(b1, [v1, v2], sus_mapped, os.path.join(tmp, 'o1.csv'))
        rows.append(['I1 基准多一张表', '基准加 dummy_not_in_delivery（新建）', 'FAIL（缺行 1）',
                     f'rc={rc1}｜{c1}', m1[:220]])

        b2 = os.path.join(tmp, 'base_miss.csv')
        write_base(b2, ['executive_standard'])
        rc2, c2, m2 = run_a6(b2, [v1, v2], sus_mapped, os.path.join(tmp, 'o2.csv'))
        rows.append(['I2 基准少一张表', '基准仅留 executive_standard（删 _attr）', 'FAIL（超范围 1）',
                     f'rc={rc2}｜{c2}', m2[:220]])

        v1x = os.path.join(tmp, 'v1_del.xlsx')
        wb = openpyxl.load_workbook(v1)
        ws = wb.active
        for i, row in enumerate(ws.iter_rows(min_row=2), start=2):
            if str(row[1].value).strip() == 'L4新增':
                ws.delete_rows(i)
                break
        wb.save(v1x)
        rc3, c3, m3 = run_a6(base_ok, [v1x, v2], sus_mapped, os.path.join(tmp, 'o3.csv'))
        rows.append(['I3 交付删一条 L4新增行', '卷1 删 executive_standard 行', 'FAIL（缺行 1）',
                     f'rc={rc3}｜{c3}', m3[:220]])

        # I4 钉点漂移：复制交付脚本，把卷2 钉点改成上游旧版 c100d55，跑 pin_check
        src = blob(R2, '审计/S7_执行脚本.py').read().decode('utf-8', 'replace')
        neg = os.path.join(tmp, 'pin_neg.py')
        patched = src.replace("'L4L5变更申请_第2.3批_卷2.xlsx': '804b93c',",
                              "'L4L5变更申请_第2.3批_卷2.xlsx': 'c100d55',")
        open(neg, 'w', encoding='utf-8').write(patched)
        r4 = subprocess.run(['python3', neg, '--root', ROOT, '--batch', B],
                            capture_output=True, text=True)
        msg = (r4.stderr or r4.stdout).strip().splitlines()
        rows.append(['I4 钉点改到上游旧版本', '卷2 钉 c100d55（链上末触 804b93c）',
                     'pin_check 拦截 exit≠0', f'exit={r4.returncode}',
                     ' / '.join(msg[:2])[:220]])

        with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['注入', '构造', '期望', '实测', '实测摘要'])
            w.writerows(rows)
        for r in rows:
            print(' | '.join(r)[:260])
        print('\n落盘：', OUT)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
