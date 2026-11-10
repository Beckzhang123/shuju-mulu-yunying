# -*- coding: utf-8 -*-
"""qc-2 · 2.3批 S9 交叉复查 · B语义深检抽检器（确定性·可复跑）
抽检率 25% 下限：316 行 × 25% = 79 行。分层（只在 25% 之上加权，不降穿）：
  L1 模板承载 L4新增 8 行（全量，致命面）
  L2 卷2 增强轮 149 行 → 30%（45 行，首交付域）
  L3 卷1 基面 159 行 → 25%（40 行）
  合计 8 + 45 + 40 = 93 行（≥79）
固定随机种子 20261110，样本可复现。
"""
import csv, random, sys
from pathlib import Path
import openpyxl

ROOT = Path('/home/knodo/catalog-workspace')
TASK = ROOT / '20261109_第2.3批_跨域挂载'
BASE = TASK / '审计/qc2_基线554dc6b'

def load_book(p):
    wb = openpyxl.load_workbook(p, data_only=True)
    ws = wb['变更申请明细']
    out = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if any(c not in (None, '') for c in r):
            out.append((i, r))
    return out

v1 = load_book(BASE / 'L4L5变更申请_第2.3批_卷1.xlsx')
v2 = load_book(BASE / 'L4L5变更申请_第2.3批_卷2.xlsx')

random.seed(20261110)
l4rows = [(f'卷1', i, r) for i, r in v1 if r[1] == 'L4新增']
v2rows = [(f'卷2', i, r) for i, r in v2]
v1rows = [(f'卷1', i, r) for i, r in v1 if r[1] != 'L4新增']

n_v2 = 45   # 149 × 30% = 44.7 → 45
n_v1 = 40   # 159 × 25% = 39.75 → 40
sample = l4rows + random.sample(v2rows, n_v2) + random.sample(v1rows, n_v1)

out = TASK / '审计/qc2_抽检_2.3批_样本.csv'
with out.open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['卷', '行号', '变更类型', 'L1', 'L2', 'L3', 'L4', '物理表名', 'L5中文名', 'L5英文名', '说明摘要'])
    for vol, i, r in sample:
        w.writerow([vol, i, r[1], r[2], r[3], r[4], r[5], r[7] or '', r[8] or '', r[9] or '', (r[11] or '')[:120]])

print(f'总行 316｜抽样 {len(sample)} 行 = {len(sample)/316:.1%}（下限 25%）')
print(f'  L4新增 全量 {len(l4rows)}｜卷2 {n_v2}/149={n_v2/149:.1%}｜卷1 {n_v1}/159={n_v1/159:.1%}')
print(f'样本落盘：{out.relative_to(ROOT)}')
