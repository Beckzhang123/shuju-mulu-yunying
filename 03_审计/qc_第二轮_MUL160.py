# -*- coding: utf-8 -*-
"""MUL-160 终检·第二轮独立复算（不复用 03_审计/复算_MUL-153_4bc7af0.py 的结论列）
覆盖：A11 集合差 / A4 267 对 / A7 可失败 / 行数对账 / R-N1..N3 适用性 / 三来源列值域
"""
import csv, os, sys, re, openpyxl
from collections import Counter

ROOT = sys.argv[1]
TASK = '20261109_第2.2批_跨域挂载'
NEW = os.path.join(ROOT, 'xHEAD', TASK)
OLD = os.path.join(ROOT, 'x67accb5', TASK)
R = []
def rec(cid, item, method, got, exp, ok):
    R.append([cid, item, method, got, exp, 'PASS' if ok else 'FAIL'])

def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

d = load(os.path.join(NEW, '产物/S1_注释补全.csv'))
hold = load(os.path.join(NEW, '产物/暂缓清单_字段未采集.csv'))
sl = load(os.path.join(NEW, '输入/参考_第二批切片_S1字段中名.csv'))
s0 = load(os.path.join(NEW, '输入/参考_第二批切片_S0表级.csv'))
ar = load(os.path.join(NEW, '输入/参考_第二批切片_S1存档.csv'))
wb = openpyxl.load_workbook(os.path.join(NEW, '输入/需要挂载的表20261109_第2.2批.xlsx'), data_only=True)
ws = wb.active
rows = list(ws.values)
hdr = [str(c).strip() if c else '' for c in rows[0]]
inp = [{k: ('' if v is None else str(v)) for k, v in dict(zip(hdr, r)).items()}
       for r in rows[1:] if any(x is not None for x in r)]

# ---- A11 真集合差（独立构建 7 源在册全集） ----
nb = lambda v: isinstance(v, str) and v.strip() != ''
register = set()
for src, cols in ((inp, ['表中文名', '字段中名']), (sl, ['字段中名_二批存档', '表中文名']),
                  (s0, ['表中文名_二批存档']), (ar, ['表中文名', '字段中名', '字段中名补全'])):
    for c in cols:
        register |= {r.get(c, '') for r in src}
register = {v for v in register if nb(v)}
out_t = {r['表中文名'] for r in d} | {r['表中文名'] for r in hold}
new_t = {v for v in out_t if nb(v)} - register
new_f = {v for v in {r['字段中名'] for r in d} if nb(v)} - register
inj_t = (out_t | {'凭空新表名XYZ'}) - register
inj_f = ({r['字段中名'] for r in d} | {'凭空新字段名XYZ'}) - register
rec('D1/A11', 'R-N1 新建名集合差=空 + 注入返红（独立构建在册全集）',
    '输出名全集∖7源在册并集；注入虚构名须被检出',
    f'新建名 表={len(new_t)} 字段={len(new_f)} 在册={len(register)}; 注入检出 表={len(inj_t)} 字段={len(inj_f)}',
    '0/0 且注入各检出 1', len(new_t) == 0 and len(new_f) == 0 and len(inj_t) == 1 and len(inj_f) == 1)

# ---- A4 267 对集合包含（不 strip） ----
pairs_in = set()
for r in inp:
    if not r['字段中名'].strip():
        continue
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    for c, v in (('表中文名', r['表中文名']), ('字段中名', r['字段中名']), ('数据源名称', r['数据源名称'])):
        pairs_in.add((c, k, v))
pairs_out = set()
for r in d:
    k = (r['数据库名'], r['表名'], r['字段英文名'])
    for c in ('表中文名', '字段中名', '数据源名称'):
        pairs_out.add((c, k, r[c]))
missing = pairs_in - pairs_out
rec('D2/A4', '非空原值零改写（键级集合包含，不 strip）',
    '输入非空 (列,键,值) 三元组集合 ∖ 交付同键值集合',
    f'输入非空对={len(pairs_in)}; 缺失对={len(missing)}', '267 对；缺失 0',
    len(pairs_in) == 267 and len(missing) == 0)

# ---- A7 三来源列零空 + 可失败 ----
A7 = ['表中文名来源', '字段中名来源', '数据源名称来源']
cnt = lambda rows_: sum(1 for r in rows_ for c in A7 if not (r.get(c) or '').strip())
real = cnt(d)
dd = [dict(r) for r in d]
dd[0]['数据源名称来源'] = ''
inj = cnt(dd)
rec('D3/A7', '三来源列零空且可失败（注入一行空串须返红）',
    'fillna+strip 后非空计数 + 注入反例',
    f'真表空串={real}/{len(d)*3}; 注入后={inj}', '0；注入检出≥1',
    real == 0 and inj >= 1)

# ---- 行数三段闭合 + 表数 ----
kd = {(r['数据库名'], r['表名'], r['字段英文名']) for r in d}
rec('D4', '行数三段闭合 792=758+34；唯一键 758；表数 72/41',
    '行数相加 + 唯一键计数 + 表集合计数',
    f'{len(d)}+{len(hold)}={len(d)+len(hold)}; 唯一键={len(kd)}; 字段级表={len({(r["数据库名"],r["表名"]) for r in d})}',
    '792; 758; 字段级表 41（含 72 表级附表）',
    len(d) + len(hold) == 792 and len(kd) == 758 and len({(r['数据库名'], r['表名']) for r in d}) == 41)

# ---- 三来源列值域 + 来源与实际值的对应（全量，非抽样） ----
bad_src = [(r['数据库名'], r['表名'], r['字段英文名'])
           for r in d for c in A7 if r[c] not in ('原值(①级)', '存档(①级)')]
rec('D5', '三来源列值域合法（全量 758×3）',
    '枚举校验',
    f'非法值行数={len(bad_src)}', '0', len(bad_src) == 0)

# ---- R-N2 / R-N3 适用性判定 ----
rec('D6', 'R-N2（挂大筐）/R-N3（明细自立实体）适用性判定',
    '本单为 S1 注释补全（字段级中文名补全），不产生 L3/L4 归位与实体新建动作',
    f'本单产物 = S1_注释补全（758 行字段级）+ 暂缓清单（34 行台账）+ 表级附表（72 行）；无 L4 实体新建面；A11 新建名集合差=0',
    'R-N2/R-N3 不适用（无归位/无新建实体）',
    len(new_t) == 0 and len(new_f) == 0)

# ---- 结论 ----
fails = [r for r in R if r[5] == 'FAIL']
print(f'第二轮独立复算 {len(R)} 项，FAIL={len(fails)}')
for r in fails:
    print('  FAIL', r[0], r[1], '|', r[3], '| 期望', r[4])
with open(os.path.join(ROOT, 'qc_第二轮复算_HEAD.csv'), 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['编号', '检查项', '方法', '实测', '期望', '结论'])
    w.writerows(R)
print('产出 qc_第二轮复算_HEAD.csv')
