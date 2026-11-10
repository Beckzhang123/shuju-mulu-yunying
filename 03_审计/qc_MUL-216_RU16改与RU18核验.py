#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 R-U16改/R-U18 落规则核验 + 旧句残留检出（qc-auditor）

catalog-lead 称 cf1db5a 已把 R-U16 改为相对锚点、新增 R-U18、云端 7 锚点全在。
本席实测规则正文与云端，核两件事：
  1) 新判据（相对锚点 assert push_segment in cloud）是否真的写进去
  2) 旧死数字句是否已删——若同段内新旧并存，读者会照旧句判

用法：python3 qc_MUL-216_RU16改与RU18核验.py
输出：03_审计/qc_MUL-216_RU16改与RU18核验.csv
"""
import csv
import hashlib
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_RU16改与RU18核验.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def seg(doc, a, b):
    i, j = doc.find(a), doc.find(b)
    return doc[i:j] if i >= 0 and j > i else ''


# ── 仓库底稿 ────────────────────────────────────────────
doc = subprocess.run(['git', '-C', ROOT, 'show',
                      'cf1db5a:05_技能底稿/通用执行纪律.md'],
                     capture_output=True, text=True).stdout
r16 = seg(doc, '【R-U16', '【R-U17')
r18 = doc[doc.find('【R-U18'):] if doc.find('【R-U18') >= 0 else ''
rec('cf1db5a 含 R-U18 条', True, 'R-U18' in doc)
rec('R-U18 要求核 git show --name-only', True, '--name-only' in r18)

# 新判据是否写入
rec('R-U16 段含相对锚点判据（push_segment in cloud）', True,
    'push_segment in cloud_instructions' in r16 or 'push_segment' in r16)
rec('R-U16 段明确「长度/md5 不入规则正文」', True, '不入规则正文' in r16)

# 旧死数字句是否残留（关键）
old_sentence = '云端 7,068 B 含 R-U15/is_cert 均 True，才算真同步'
rec('R-U16 段内旧死数字句「…7,068 B…才算真同步」是否已删', False,
    old_sentence in r16,
    '若 True → 同段内新旧并存：前半句按死数字判同步，后半句说死数字不该写')
rec('R-U16 段内 7,068 出现次数（含教训引用）', 2, r16.count('7,068'),
    '一次为旧实证残留、一次为「初版写死…随后失效」的教训引用')

# ── 云端 ────────────────────────────────────────────────
d = json.loads(subprocess.run(['multica', 'agent', 'get', CL, '--output', 'json'],
                              capture_output=True, text=True).stdout)
s = str(d.get('instructions') or '')
rec('云端 len/md5', '9326/2cac86e8', f'{len(s)}/{hashlib.md5(s.encode()).hexdigest()[:8]}')
for kw in ['R-U15', 'R-U16', 'R-U17', 'R-U18', '队列疏导', 'SP7']:
    rec(f'云端含 {kw}', True, kw in s)
rec('云端 R-U16 段内旧死数字句是否残留', False,
    '云端 7,068 B 含 R-U15/is_cert 均 True，才算真同步' in s,
    '与仓库底稿同步残留')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:48]:<50} 期望={r['期望']} 实测={r['实测']}")
