# -*- coding: utf-8 -*-
"""MUL-160 终检·第四轮独立复算：补齐原 31 项中最后 6 项
（G1-1a 键集闭合 / G1-2 虚设行 / G2-F1 ai_label 值保真 / G2-F5 zone_year 源值保真 /
  G5-a 字段级可疑源值保真 / G5-b 表级可疑 2 表）
"""
import csv, os, sys, re
from collections import Counter

ROOT = sys.argv[1]
TASK = '20261109_第2.2批_跨域挂载'
NEW = os.path.join(ROOT, 'xHEAD', TASK)
B67 = os.path.join(ROOT, 'x67accb5', TASK)
R = []

def rec(cid, item, method, got, exp, ok):
    R.append([cid, item, method, got, exp, 'PASS' if ok else 'FAIL'])

def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

d = load(os.path.join(NEW, '产物/S1_注释补全.csv'))
hold = load(os.path.join(NEW, '产物/暂缓清单_字段未采集.csv'))
t = load(os.path.join(NEW, '产物/S1_表级中文名_72行.csv'))
d67 = load(os.path.join(B67, '产物/S1_注释补全.csv'))
sl = load(os.path.join(NEW, '输入/参考_第二批切片_S1字段中名.csv'))
s0 = load(os.path.join(NEW, '输入/参考_第二批切片_S0表级.csv'))
ar = load(os.path.join(NEW, '输入/参考_第二批切片_S1存档.csv'))
import openpyxl
wb = openpyxl.load_workbook(os.path.join(NEW, '输入/需要挂载的表20261109_第2.2批.xlsx'), data_only=True)
ws = wb.active
rows = list(ws.values)
hdr = [str(c).strip() if c else '' for c in rows[0]]
inp = [{k: ('' if v is None else str(v)) for k, v in dict(zip(hdr, r)).items()}
       for r in rows[1:] if any(x is not None for x in r)]

kf = lambda r: (r['数据库名'], r['表名'], r['字段英文名'])
kt = lambda r: (r['数据库名'], r['表名'])
ik = {kf(r): r for r in inp}
slk = {kf(r): r for r in sl}
ark = {kf(r): r for r in ar if r['字段英文名'].strip()}
s0k = {kt(r): r for r in s0}

# ---- G1-1a 键集闭合 ----
kd = {kf(r) for r in d}
ko = {kf(r) for r in d67 if r['字段英文名'].strip()}
rec('G1-1a', '交付 758 + 暂缓 34 = 792；交付键集 vs 67accb5 非空键集双向差集=0；唯一键 758',
    '行数相加 + 双向集合差 + 唯一键（独立实现）',
    f'{len(d)}+{len(hold)}={len(d)+len(hold)}; 键差={len(kd-ko)}/{len(ko-kd)}; 唯一键={len(kd)}',
    '792；差 0/0；唯一键 758',
    len(d) + len(hold) == 792 and kd == ko and len(kd) == 758)

# ---- G1-2 虚设行 0 ----
virt = [kf(r) for r in d if r['字段中名'].strip() and r['字段中名'].strip() == r['表中文名'].strip()]
rec('G1-2', '字段中名 == 表中文名 的虚设行 = 0（E4 撤销，全量非抽样）',
    '逐行等值比较',
    f'虚设行={len(virt)}/{len(d)}', '0', len(virt) == 0)

# ---- G2-F1 ai_label 89 行留痕且三列值零改写 ----
ai = [r for r in d if r['数据库名'] == 'ai_label']
ai_mark = [r for r in ai if '单实例采样' in r['备注']]
bad = []
for r in ai:
    src = ik[kf(r)]
    for co, ci in (('表中文名', '表中文名'), ('字段中名', '字段中名'), ('数据源名称', '数据源名称')):
        if r[co] != src.get(ci, ''):
            bad.append((kf(r), co, r[co], src.get(ci, '')))
rec('G2-F1', 'ai_label 89 行备注逐行留痕「单实例采样」且三列原值零改写',
    '备注子串回读 + 回输入件三列逐格比对（独立实现）',
    f'ai 行={len(ai)}; 留痕={len(ai_mark)}; 值改写格={len(bad)}',
    '89/89 留痕；改写 0', len(ai) == 89 and len(ai_mark) == 89 and len(bad) == 0)

# ---- G2-F5 zone_year 22 行留痕且源值未改写 ----
zy = [r for r in d if r['表名'] == 'market_vm_zone_year']
zy_mark = [r for r in zy if '源注释可疑' in r['备注']]
badz = [kf(r) for r in zy if r['字段中名'] != slk[kf(r)]['字段中名_二批存档']]
rec('G2-F5', 'market_vm_zone_year 22 行备注含「源注释可疑」且源值未改写',
    '备注子串 + 回 S1 切片存档列逐行比对（独立实现）',
    f'行={len(zy)}; 留痕={len(zy_mark)}; 源值改写={len(badz)}',
    '22/22；改写 0', len(zy) == 22 and len(zy_mark) == 22 and len(badz) == 0)

# ---- G5-a 字段级可疑 14 行留痕且源值保真 ----
DUP = re.compile(r'期期|年年|月月|日日')
ENUM = re.compile(r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$')
fs = [r for r in d if DUP.search(r['字段中名']) or ENUM.search(r['字段中名'])]
fs_mark = [r for r in fs if '源注释可疑' in r['备注']]
badf = []
for r in fs:
    k = kf(r)
    truth = ik[k]['字段中名'] if r['字段中名来源'] == '原值(①级)' else slk[k]['字段中名_二批存档']
    if r['字段中名'] != truth:
        badf.append((k, r['字段中名'], truth))
rec('G5-a', '字段级源注释可疑 14 行逐行留痕且源值保真',
    'C-6 同款正则全量扫描 + 备注子串 + 回字段源比对（独立实现）',
    f'可疑={len(fs)}; 留痕={len(fs_mark)}; 源值改写={len(badf)}',
    '14/14；改写 0', len(fs) == 14 and len(fs_mark) == 14 and len(badf) == 0)

# ---- G5-b 表级可疑 2 表 ----
def sfx(tb):
    return 'month' if tb.endswith('_month') else ('year' if tb.endswith('_year') else None)
c1 = {(r['表名'], r['表中文名']) for r in t
      if (sfx(r['表名']) == 'month' and '按年' in r['表中文名'])
      or (sfx(r['表名']) == 'year' and '按月' in r['表中文名'])
      or (sfx(r['表名']) == 'month' and '按月' not in r['表中文名'])
      or (sfx(r['表名']) == 'year' and '按年' not in r['表中文名'])}
dup_cn = {k for k, v in Counter(r['表中文名'] for r in t).items() if v > 1}
ts = [r for r in t if (r['表名'], r['表中文名']) in c1 or r['表中文名'] in dup_cn]
ts_mark = [r for r in ts if '源注释可疑' in r['备注']]
rec('G5-b', '表级源注释可疑 2 表（zone_month / zone_year）均留痕',
    '月/年族冲突 ∪ 中文名重复筛 + 备注回读（独立实现）',
    f'可疑表={len(ts)} 留痕={len(ts_mark)} 明细={[(r["表名"], "有" if "源注释可疑" in r["备注"] else "无") for r in ts]}',
    '2/2 留痕', len(ts) == 2 and len(ts_mark) == 2)

fails_ = [r for r in R if r[5] == 'FAIL']
print(f'第四轮独立复算 {len(R)} 项，FAIL={len(fails_)}')
for r in fails_:
    print('  FAIL', r[0], r[1], '|', r[3], '| 期望', r[4])
with open(os.path.join(ROOT, 'qc_第四轮复算_HEAD.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['编号', '检查项', '方法', '实测', '期望', '结论'])
    w.writerows(R)
print('产出 qc_第四轮复算_HEAD.csv')
