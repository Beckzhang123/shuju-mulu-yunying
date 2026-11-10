# -*- coding: utf-8 -*-
"""qc-2 · 2.3批 · 交付模板 vs S5 v2 判定面 逐表核对（确定性·可复跑）
对 8 张 L4新增 物理表，比对三处口径：
  A 交付件（卷1/卷2 @554dc6b 的 L4新增 行）
  B S5 v2（@7d5650d，MUL-231 重定后的终裁主表）
  C 暂缓清单（@7d5650d 的产物件）
输出 审计/qc2_冲突表核对_2.3批.csv
"""
import csv, collections
from pathlib import Path
import openpyxl

ROOT = Path('/home/knodo/catalog-workspace')
TASK = ROOT / '20261109_第2.3批_跨域挂载'
BASE = TASK / '审计/qc2_基线554dc6b'

def load(p):
    sh = openpyxl.load_workbook(p, data_only=True)['变更申请明细']
    return [r for r in sh.iter_rows(min_row=2, values_only=True)
            if any(c not in (None, '') for c in r)]

rows = load(BASE / 'L4L5变更申请_第2.3批_卷1.xlsx') + load(BASE / 'L4L5变更申请_第2.3批_卷2.xlsx')
l4_new = [r for r in rows if r[1] == 'L4新增']
per_l4 = collections.Counter(r[5] for r in rows)

s5 = list(csv.DictReader(open(TASK / '产物/S5_SP3终裁结果_第2.3批.csv', encoding='utf-8-sig')))
sus = list(csv.DictReader(open(TASK / '产物/暂缓清单_S8_第2.3批.csv', encoding='utf-8-sig')))
s5_by_tbl = collections.defaultdict(list)
for r in s5:
    s5_by_tbl[r['表英文名称']].append((r['数据库名'], r['终裁结论'], r['终裁通道']))
sus_by_tbl = collections.defaultdict(list)
for r in sus:
    sus_by_tbl[r['表英文名称']].append((r['数据库名'], r['暂缓原因分类']))

out_rows = []
for r in l4_new:
    tbl, l4 = r[7], r[5]
    verdicts = {v[1] for v in s5_by_tbl.get(tbl, [])}
    in_sus = bool(sus_by_tbl.get(tbl))
    if not verdicts:
        status = 'S5v2 无此表'
    elif verdicts == {'新建L3+新建L4'}:
        status = '一致（新建）'
    elif all(v.startswith('暂缓') for v in verdicts) and in_sus:
        status = '★冲突（S5v2/暂缓清单均判暂缓，模板仍立 L4新增）'
    else:
        status = '△需核 ' + '、'.join(sorted(verdicts))
    out_rows.append([tbl, l4, per_l4[l4], status,
                     '；'.join(f'{d}:{v}' for d, v, _ in s5_by_tbl.get(tbl, [])),
                     '；'.join(f'{d}:{c}' for d, c in sus_by_tbl.get(tbl, []))])

out = TASK / '审计/qc2_冲突表核对_2.3批.csv'
with out.open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['物理表名', 'L4逻辑实体名称', '该L4在模板行数', '核对结论', 'S5v2判定', '暂缓清单分类'])
    w.writerows(out_rows)

conf = [x for x in out_rows if x[3].startswith('★')]
print(f'L4新增 8 表：一致 {sum(1 for x in out_rows if x[3].startswith("一致"))}｜冲突 {len(conf)}｜其它 {len(out_rows)-len(conf)-sum(1 for x in out_rows if x[3].startswith("一致"))}')
print(f'冲突表受影响模板行合计：{sum(x[2] for x in conf)} / {len(rows)}')
for x in out_rows:
    print(f'  {x[0]:32s} {x[1]:20s} 行{x[2]:3d}  {x[3]}')
print('落盘：', out.relative_to(ROOT))
