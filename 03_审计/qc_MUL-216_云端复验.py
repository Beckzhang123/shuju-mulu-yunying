#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 云端 R-U15/R-U16 同步复验 + R-U16 规则的时效局限（qc-auditor）

背景：catalog-lead 称本轮云端已真同步（其回读：len 7,740 md5 257ef8b1、含 R-U15/R-U16）。
      本席独立回读复验，并观察云端是否稳定。

用法：python3 qc_MUL-216_云端复验.py
输出：03_审计/qc_MUL-216_云端复验.csv
"""
import csv
import hashlib
import json
import os
import subprocess
import time

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_云端复验.csv')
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
    return s, len(s), hashlib.md5(s.encode()).hexdigest()


def all_agents_with(kw):
    d = json.loads(subprocess.run(
        ['multica', 'agent', 'list', '--output', 'json'],
        capture_output=True, text=True).stdout)
    items = d if isinstance(d, list) else d.get('agents', d.get('data', []))
    return [a['name'] for a in items if kw in str(a.get('instructions') or '')]


s1, n1, m1 = cloud()
rec('云端含 R-U15 的 agent', "['catalog-lead']", str(all_agents_with('R-U15')))
rec('云端含 R-U16 的 agent', "['catalog-lead']", str(all_agents_with('R-U16')))
rec('catalog-lead 云端含 R-U15', True, 'R-U15' in s1)
rec('catalog-lead 云端含 R-U16', True, 'R-U16' in s1)
rec('catalog-lead 云端含队列疏导调令', True, '队列疏导' in s1)

# 其声明的快照 vs 本席实测
rec('catalog-lead 云端 len == 其声明 7740', 7740, n1,
    f'本席实测 {n1}；其 md5 257ef8b1 vs 本席 {m1[:8]}')
rec('catalog-lead 云端 md5 == 其声明 257ef8b1', '257ef8b1', m1[:8])

# 稳定性：连读三次
seen = []
for _ in range(3):
    _, nn, mm = cloud()
    seen.append((nn, mm[:8]))
    time.sleep(2)
rec('连读 3 次云端是否稳定', 1, len(set(seen)), f'{seen}')

# R-U16 正文的实证数字是否仍与云端一致（时效性）
doc = subprocess.run(['git', '-C', ROOT, 'show', 'b41e36c:05_技能底稿/通用执行纪律.md'],
                     capture_output=True, text=True).stdout
import re
m = re.search(r'云端 \*\*?([\d,]+) B', doc)
claimed = m.group(1).replace(',', '') if m else '?'
rec('R-U16 正文所记云端字节 == 当前云端', claimed, str(n1),
    f'规则写于 b41e36c，其后云端被继续写入（含 R-U17），故规则内数字必然过期')

rec('云端当前是否已含 R-U17（晚于 R-U16 的规则）', True, 'R-U17' in s1,
    '说明云端在 R-U16 之后仍被写入 → 「一次相等」有时效边界')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:44]:<46} 期望={r['期望']} 实测={r['实测']}")
