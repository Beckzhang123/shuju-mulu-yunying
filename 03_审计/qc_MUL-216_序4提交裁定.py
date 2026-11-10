#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 序4「提交 vs 工作树」分歧裁定 + 云端单点复核（qc-auditor）

catalog-lead 01a1c3f1 称：`62b307c` 里序 4 已改对，工作树是被回灌的旧版。
本席上一轮据工作树判「序4 漏改」。本脚本以提交为准重裁定，并追查改动出处。

用法：python3 qc_MUL-216_序4提交裁定.py
输出：03_审计/qc_MUL-216_序4提交裁定.csv
"""
import csv
import hashlib
import io
import json
import os
import subprocess

import pandas as pd

ROOT = '/home/knodo/catalog-workspace'
B = '20261109_第2.1批_零售ISP挂载'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_序4提交裁定.csv')
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def show(rev, path):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{B}/{path}'],
                          capture_output=True).stdout


def l4_of(raw):
    return pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False)


# 1. 62b307c 实际改了什么
_raw = subprocess.run(
    ['git', '-C', ROOT, 'show', '62b307c', '--name-only', '-z', '--format='],
    capture_output=True, text=True).stdout
name_only = [x.strip('"') for x in _raw.split('\0') if x.strip()]
rec('62b307c 改动文件数', 1, len([x for x in name_only if x.strip()]),
    f'{name_only}')
rec('62b307c 是否含 S5_逻辑模型_L4归并.csv',
    False, any('S5_逻辑模型_L4归并' in x for x in name_only))
rec('62b307c 唯一改动文件是否为自证件件', True,
    len(name_only) == 1 and '自证件' in name_only[0], f'{name_only[0]}')

# 2. 62b307c 里序 3/4 的实际文字（以提交为准）
l4c = l4_of(show('62b307c', '产物/S5_逻辑模型_L4归并.csv'))
s3c = str(l4c.iloc[2]['_his/快照并入结论'])
s4c = str(l4c.iloc[3]['_his/快照并入结论'])
rec('提交 62b307c 序3 不含「判 EXCLUDE」', False, 'EXCLUDE' in s3c, s3c[:90])
rec('提交 62b307c 序4 不含「判 EXCLUDE」', False, 'EXCLUDE' in s4c, s4c[:110])

# 3. 工作树同列（本席上轮所读）
l4w = pd.read_csv(os.path.join(ROOT, B, '产物/S5_逻辑模型_L4归并.csv'),
                  dtype=str, keep_default_na=False)
s4w = str(l4w.iloc[3]['_his/快照并入结论'])
rec('工作树序4 是否含「判 EXCLUDE」', True, 'EXCLUDE' in s4w, s4w[:110])
rec('结论：提交与工作树不一致（提交对、工作树旧）', True, (not ('EXCLUDE' in s4c))
    and ('EXCLUDE' in s4w),
    '本席上轮据工作树判「序4漏改」，方向错；提交为准则序4 已改对')

# 4. 追查 S5 改动真正出处
hist = subprocess.run(['git', '-C', ROOT, 'log', '--format=%h',
                       '-6', '--', f'{B}/产物/S5_属性级归属明细.csv'],
                      capture_output=True, text=True).stdout.split()
counts = {}
for c in hist:
    raw = show(c, '产物/S5_属性级归属明细.csv')
    try:
        d = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False)
        counts[c] = int(d['归属类型'].str.contains('不挂载').sum())
    except Exception:
        counts[c] = -1
first_zero = [c for c, v in counts.items() if v == 0]
rec('S5 明细「不挂载」首次归零的提交（实测）', ['1666f94'], first_zero,
    f'各提交计数(新→旧)={counts}')
rec('该提交是否为 MUL-246 的 62b307c', False, '62b307c' in first_zero,
    '实际首现于 1666f94（Mika 配置提交夹带 S5 两件改动）；62b307c 仅补自证件')

# 5. 云端单点复核（按其要求不扫 15 个）
d = json.loads(subprocess.run(
    ['multica', 'agent', 'get', 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f',
     '--output', 'json'], capture_output=True, text=True).stdout)
s = str(d.get('instructions') or '')
rec('云端 catalog-lead 含 R-U15', True, 'R-U15' in s)
rec('云端 catalog-lead 含 R-U16', True, 'R-U16' in s)
rec('云端 catalog-lead 含 R-U17', True, 'R-U17' in s)
rec('云端 catalog-lead len == 其本轮声明 7740', 7740, len(s),
    f'实测 {len(s)} md5 {hashlib.md5(s.encode()).hexdigest()[:8]}；'
    f'7740 为 R-U17 写入前中间态')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']} 实测={r['实测']}")
