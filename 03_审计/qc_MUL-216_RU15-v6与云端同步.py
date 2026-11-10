#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 R-U15 v6 判据回归 + 云端双层同步实查（qc-auditor）

两部分：
  Part A：独立实现 v6 判据式，跑八用例（含 E1/E2/E3 三处 v3 盲区）。
  Part B：实查云端各 agent instructions 是否含 R-U15（P0 双层同步）。

用法：python3 qc_MUL-216_RU15-v6与云端同步.py
输出：03_审计/qc_MUL-216_RU15-v6与云端同步.csv
"""
import csv
import json
import os
import subprocess

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_RU15-v6与云端同步.csv')

rows = []


def rec(part, item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(部=part, 检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# ── Part A：v6 判据式（按其 f3f801b 规则正文实现）──────────────
is_cert = lambda f: ('自证件' in f)
is_scr = lambda f: f.endswith('.py')


def v6(d4, d5):
    B4 = {f for f in d4 if not is_cert(f) and not is_scr(f)}
    B5 = {f for f in d5 if not is_cert(f) and not is_scr(f)}
    c4 = {f for f in d4 if is_cert(f)}
    c5 = {f for f in d5 if is_cert(f)}
    checks = {
        '①业务集相等': B4 == B5,
        '②交付面恰一件自证件': len(c5) == 1,
        '③④所列自证件须同名': (not c4) or (c4 == c5),
        '④④声明的脚本必进⑤': {f for f in d4 if is_scr(f)} <= set(d5),
    }
    return all(checks.values()), [k for k, v in checks.items() if not v]


CASES = [
    # (名称, ④, ⑤, 期望)
    ('1 MUL-233 现行集（同名自证件）',
     {'S7_挂载方案.csv', 'S5_属性级归属明细.csv', 'S7_执行脚本.py', 'S7_增量自证件.csv'},
     {'S7_挂载方案.csv', 'S5_属性级归属明细.csv', 'S7_执行脚本.py', 'S7_增量自证件.csv'},
     True),
    ('1b MUL-233 旧集（④缺 S5）',
     {'S7_挂载方案.csv', 'S7_执行脚本.py', 'S7_增量自证件.csv'},
     {'S7_挂载方案.csv', 'S5_属性级归属明细.csv', 'S7_执行脚本.py', 'S7_增量自证件.csv'},
     False),
    ('2 格式正确', {'a', 's.py', 'X_自证件.csv'}, {'a', 's.py', 'X_自证件.csv'}, True),
    ('3 真漏交', {'a', 'c.csv', 's.py', 'X_自证件.csv'}, {'a', 's.py', 'X_自证件.csv'}, False),
    ('4 无自证件', {'a'}, {'a'}, False),
    ('E1 自证件错配', {'a', 'S7_自证件.csv'}, {'a', 'S7_增量自证件.csv'}, False),
    ('E2 ⑤漏脚本', {'a', 's.py', 'X_自证件.csv'}, {'a', 'X_自证件.csv'}, False),
    ('E3 py 产物漏交', {'a', 'S9_断言.py', 'X_自证件.csv'}, {'a', 'X_自证件.csv'}, False),
]
for name, d4, d5, exp in CASES:
    ok, failed = v6(d4, d5)
    rec('A-v6', name, exp, ok, f'未过项={failed}')

# E4 射程边界：区间式无法成集，判据式检测不出（规则已明示不声称覆盖）
rec('A-v6', 'E4 区间式表述（射程外）', '不声称覆盖', '不声称覆盖',
    '规则 f3f801b 已明写「不得声称判据式已覆盖 E4」')

# ── Part B：云端双层同步实查 ────────────────────────────────
repo_doc = subprocess.run(
    ['git', '-C', ROOT, 'show', 'f3f801b:05_技能底稿/通用执行纪律.md'],
    capture_output=True, text=True).stdout
rec('B-同步', '仓库底稿 f3f801b 含 R-U15', True, 'R-U15' in repo_doc)
rec('B-同步', '仓库底稿含 v6 判据（is_cert/is_scr 四断言）', True,
    'is_cert' in repo_doc and 'is_scr' in repo_doc)

r = subprocess.run(['multica', 'agent', 'list', '--output', 'json'],
                   capture_output=True, text=True)
items = json.loads(r.stdout)
items = items if isinstance(items, list) else items.get('agents', items.get('data', []))
hits = []
sizes = []
for a in items:
    s = str(a.get('instructions') or '')
    if not s:
        continue
    sizes.append((a.get('name'), len(s)))
    if 'R-U15' in s:
        hits.append(a.get('name'))

rec('B-同步', '云端含 R-U15 的 agent 数', '>=1', len(hits),
    f'实测含 R-U15 的 agent={hits or "无"}；各 agent 长度={sizes}')

# catalog-lead 专项：其自称合并回写 7107B 且含 R-U15
cid = [a['id'] for a in items if a.get('name') == 'catalog-lead'][0]
d = json.loads(subprocess.run(['multica', 'agent', 'get', cid, '--output', 'json'],
                              capture_output=True, text=True).stdout)
s = str(d.get('instructions') or '')
rec('B-同步', 'catalog-lead 云端含 R-U15（其自称已合并回写）', True, 'R-U15' in s,
    f'实测 len={len(s)}（其称 7107）｜含队列疏导={"队列疏导" in s}｜updated_at={d.get("updated_at")}')
rec('B-同步', 'catalog-lead 云端长度 == 其声称 7107', 7107, len(s))

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['部', '检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for x in rows:
    print(f"  {x['结论']:4s} [{x['部']}] {x['检查项'][:40]:<42} 期望={x['期望']} 实测={x['实测']}")
