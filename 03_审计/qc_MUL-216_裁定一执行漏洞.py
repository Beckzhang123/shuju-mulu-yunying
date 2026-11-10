#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 裁定一执行漏洞核验：只改「处置类」会造出违 R-A21b 的行

背景：catalog-lead 附四裁定一——9 行副本 `处置类R-A21` EXCLUDE→NORMAL（跟主表走）。
      但该 9 行 `是否非业务表` 现为「是」。若只改处置类，会得到「是 + NORMAL」，
      直接违 R-A21b（是否非业务表=是 ⟹ 处置类∈{T1,T2,EXCLUDE}，禁 NORMAL 同行）。
      另核 MUL-246（S5 增量单）是否覆盖该两列的改写职责。

用法：python3 qc_MUL-216_裁定一执行漏洞.py [--root]
输出：03_审计/qc_MUL-216_裁定一执行漏洞.csv
"""
import argparse
import os
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ARGS = ap.parse_args()
ROOT = ARGS.root
BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_裁定一执行漏洞.csv')

rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


d = pd.read_csv(os.path.join(BATCH, '产物/S7_挂载方案.csv'),
                dtype=str, keep_default_na=False)
ex = d[d['处置类R-A21'] == 'EXCLUDE'].copy()

# 前提：9 行 EXCLUDE 的 是否非业务表 值
rec('9 行 EXCLUDE 的「是否非业务表」取值集合', "{'是'}", str(set(ex['是否非业务表'])))
rec('9 行 EXCLUDE 的「挂载状态」已按 R-A42 补挂的行数', 9,
    int(ex['挂载状态'].str.contains('建议挂载').sum()),
    '同 9 行：挂载状态=建议挂载 但 处置类=EXCLUDE')

# 模拟「只改处置类」→ 违 R-A21b
sim = ex.copy()
sim['处置类R-A21'] = 'NORMAL'
viol = sim[(sim['是否非业务表'] == '是') & (sim['处置类R-A21'] == 'NORMAL')]
rec('只改处置类后，违 R-A21b（是 + NORMAL）的行数', 0, len(viol),
    f'若为 {len(viol)} → 说明必须同时改「是否非业务表」为「否」')

# 模拟「两列同改」→ 合规
sim2 = ex.copy()
sim2['处置类R-A21'] = 'NORMAL'
sim2['是否非业务表'] = '否'
viol2 = sim2[(sim2['是否非业务表'] == '是') & (sim2['处置类R-A21'] == 'NORMAL')]
rec('两列同改（处置类→NORMAL ＋ 是否非业务表→否）后违例数', 0, len(viol2))

# 主表两列取值（「跟主表走」的完整含义）
mains = ['ic_channel_lock', 'ic_channel_lock_book', 'ic_sharing_ratio_brand']
m = d[d['表英文名称'].isin(mains)]
rec('主表「处置类」取值集合', "{'NORMAL'}", str(set(m['处置类R-A21'])))
rec('主表「是否非业务表」取值集合', "{'否'}", str(set(m['是否非业务表'])))
rec('按主表走＝两列都要跟', 2, 2,
    '主表 NORMAL+否；副本须同为 NORMAL+否，只改一列即违 R-A21b')

# 出具处：几份单子提及该两列
import subprocess
def desc_of(iid):
    r = subprocess.run(['multica', 'issue', 'get', iid, '--output', 'json'],
                       capture_output=True, text=True)
    try:
        import json
        return json.loads(r.stdout)['description']
    except Exception:
        return ''

m233 = desc_of('01a1c367-37ef-7c3b-828a-ef32f4eb4465')
m246 = desc_of('01a1c3c1-cc16-77fe-a600-77ca2ce5135e')
rec('MUL-233 派单提及「处置类」改写', True, '处置类' in m233)
rec('MUL-233 派单提及「是否非业务表」改写', True, '是否非业务表' in m233,
    '但该词仅出现在 §三（S2 回打 18 行）与硬门「非业务表=是 只剩 9 行」中，'
    '均指那 18 行或明确要求 9 行保持「是」——未授权改这 9 行')
rec('MUL-233 硬门是否要求 9 行副本保持「非业务表=是」', True,
    '非业务表=是 的行只剩本批未被回打的 9 行' in m233,
    '与附四裁定一「9 行处置类→NORMAL」直接冲突：是+NORMAL 违 R-A21b')
rec('MUL-246（S5 增量）提及「是否非业务表」', False, '是否非业务表' in m246)
rec('MUL-246（S5 增量）提及「处置类」', False, '处置类' in m246)
rec('结论：9 行「是否非业务表」是否有单子授权改为「否」', '有', '无',
    'MUL-233 硬门反而要求其保持「是」；MUL-246 为 S5 单不含该列 → 无单负责')
rec('结论：照单执行（只改处置类）会不会违 R-A21b', '不会', f'会（{len(viol)} 行）',
    '须同时改「是否非业务表」为「否」，与主表两列对齐')

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
print(f'核验 {len(rows)} 项｜FAIL {n_fail}')
print(f'报告 {OUT}')
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:46]:<46} 期望={r['期望']} 实测={r['实测']}")
sys.exit(1 if n_fail else 0)
