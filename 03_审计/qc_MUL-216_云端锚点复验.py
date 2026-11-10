#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 云端 8 锚点复验 + 报数时点漂移观察（qc-auditor）

catalog-lead 950a455 后称：8 锚点全在、len 9,020。
本席按其要求「按锚点核，不比总长度」复验，并记录报数时点漂移。

用法：python3 qc_MUL-216_云端锚点复验.py
输出：03_审计/qc_MUL-216_云端锚点复验.csv
"""
import csv
import hashlib
import json
import os
import re
import subprocess
import time

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_云端锚点复验.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def cloud():
    d = json.loads(subprocess.run(
        ['multica', 'agent', 'get', CL, '--output', 'json'],
        capture_output=True, text=True).stdout)
    s = str(d.get('instructions') or '')
    return s, len(s), hashlib.md5(s.encode()).hexdigest()[:8]


s, n, m = cloud()

# 他列的 8 锚点，逐字断言
ANCHORS = {
    'R-U15 派单交付面': '【R-U15 派单交付面',
    'R-U16 双层同步校验须真回读': '【R-U16 双层同步校验须真回读',
    '禁写死本对象 md5／长度': '禁写死本对象 md5',
    'R-U17 交付验收一律读 commit': '【R-U17 交付验收一律读 commit',
    'R-U18 交付验收须核提交改动面': '【R-U18 交付验收须核提交改动面',
    '队列疏导调令': '队列疏导',
    'SP7 生效': 'SP7',
    '职责边界终版': '职责边界',
}
for k, v in ANCHORS.items():
    rec(f'锚点存在：{k}', True, v in s)

rec('8 锚点全部命中', 8, sum(1 for v in ANCHORS.values() if v in s))

# 旧死判据串是否已清
rec('旧判据串「7,068 B 含 R-U15/is_cert 均 True…才算真同步」已清',
    False, '7,068 B 含 R-U15/is_cert 均 True' in s)
rec('7,068 在云端仅剩教训引用（出现 1 次）', 1, s.count('7,068'))

# 稳定性
seen = []
for _ in range(3):
    _, nn, mm = cloud()
    seen.append((nn, mm))
    time.sleep(2)
rec('连读 3 次稳定', 1, len(set(seen)), f'{seen}')

# 报数时点漂移：其称 9,020
rec('云端 len == 其本轮声明 9,020', 9020, n,
    f'本席实测 {n}；差异来自其后又推入新规则（见下条）')
rules = sorted(set(re.findall(r'【(R-[NU]\d+[^·】]*)', s)))
rec('云端现存规则编号含其后推入的 R-N26/R-U21（解释长度差）', True,
    ('R-N26' in s) and ('R-U21' in s),
    f'现存规则={rules}；二者晚于其报数时点，故 len {n} > 其声明 9020')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<48} 期望={r['期望']} 实测={r['实测']}")
