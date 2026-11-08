# -*- coding: utf-8 -*-
"""MUL-120 L4 语义复核定稿（commit 75c91c4）·队长侧独立校验
只读校验，不改任何产物。复跑：python3 本文件 → 审计/L4定稿67_队长侧校验_断言.csv
口径说明：
- 属性数(去重) 的口径＝该实体全部物理表在元数据中的「字段英文名」并集（跨表同名计 1），
  与 L4语义复核.py A16 同口径；属性清单列为中文名，含括号内分号，条数不可直接 split(';') 计数。
"""
import csv, re, os, glob
import openpyxl
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, '产物')
A = os.path.join(ROOT, '审计')
META = os.path.join(os.path.dirname(ROOT), '04_知识', '需要挂载表_元数据补全_20261103.xlsx')

def rd(name):
    return list(csv.DictReader(open(os.path.join(P, name), encoding='utf-8-sig')))

def tabs(v):
    return [x.strip() for x in re.split(r'[；;、]', v or '') if x.strip()]

def split_attrs(v):
    out, buf, depth = [], '', 0
    for ch in v or '':
        if ch in '(（': depth += 1
        if ch in ')）': depth -= 1
        if ch == ';' and depth == 0:
            if buf.strip(): out.append(buf.strip())
            buf = ''
        else:
            buf += ch
    if buf.strip(): out.append(buf.strip())
    return out

src = rd('L4归并后_59对象.csv')
fin = rd('L4定稿清单_59对象.csv')
dec = rd('L4语义复核_裁决表.csv')
mech = rd('L4语义复核_机械合并复核.csv')

# 元数据字段英文名索引（剔除空行）
wb = openpyxl.load_workbook(META, read_only=True)
cols = defaultdict(set)
for row in wb['补全后全量'].iter_rows(min_row=2, values_only=True):
    if not row or not row[0]: continue
    e = str(row[2]).strip()
    if e and e != 'None':
        cols[str(row[0]).strip()].add(e)

R = []
def asrt(i, desc, got, exp):
    ok = str(got) == str(exp)
    R.append({'断言ID': i, '断言': desc, '实测值': got, '期望值': exp, '结论': 'PASS' if ok else 'FAIL'})

# V1 实体数 / L3
asrt('V1', '定稿 L4 实体数', len(fin), 67)
l3_src = {r['L3业务对象'] for r in src}
l3_fin = {r['L3业务对象'] for r in fin}
asrt('V2', '定稿 L3 数（禁 N:1）', len(l3_fin), 59)
asrt('V3', '孤儿 L3 数（源有定稿无）', len(l3_src - l3_fin), 0)
asrt('V4', '定稿 L4 名重复数', len(fin) - len({r['L4逻辑实体'] for r in fin}), 0)
ent_src = {r['L4逻辑实体']: r['L3业务对象'] for r in src}
asrt('V5', 'L3 错挂数（同名实体改挂）', sum(1 for r in fin if r['L4逻辑实体'] in ent_src and ent_src[r['L4逻辑实体']] != r['L3业务对象']), 0)

# V6 物理表零丢失
st = [t for r in src for t in tabs(r['物理表清单'])]
ft = [t for r in fin for t in tabs(r['物理表清单'])]
asrt('V6', '物理表数（源/定稿）', f'{len(set(st))}/{len(set(ft))}', f'{len(set(st))}/{len(set(st))}')
asrt('V7', '丢表数（源−定稿）', len(set(st) - set(ft)), 0)
asrt('V8', '多出表数（定稿−源）', len(set(ft) - set(st)), 0)

# V9 裁决全集＝真实两两组合
g = defaultdict(list)
for r in src: g[r['L3业务对象']].append(r['L4逻辑实体'])
pairs = sum(len(v) * (len(v) - 1) // 2 for v in g.values())
asrt('V9', '多实体 L3 两两组合真实数＝裁决表行数', f'{pairs}/{len(dec)}', f'{pairs}/{pairs}')
dist = {}
for r in dec: dist[r['裁决']] = dist.get(r['裁决'], 0) + 1
asrt('V10', '裁决分布 挂从属/保持独立/合并', f"{dist.get('挂从属',0)}/{dist.get('保持独立',0)}/{dist.get('合并',0)}", '9/16/0')
nofk = [r for r in dec if r['裁决'] == '挂从属' and '→' not in (r['外键证据'] or '')]
asrt('V11', '挂从属无外键证据行数', len(nofk), 0)
kids = {r['实体B'] for r in dec if r['裁决'] == '挂从属'} | {r['实体A'] for r in dec if r['裁决'] == '挂从属'} - {x for r in dec for x in []}
kids = {r['实体B'] for r in dec if r['裁决'] == '挂从属'}
asrt('V12', '挂从属子表去重数', len(kids), 8)
asrt('V13', '实体数闭合 74 − 8 + 1', 74 - len(kids) + 1, len(fin))

# V14 从属表清单
sub_all = [t for r in fin for t in tabs(r['从属表清单'])]
asrt('V14', '从属表登记合计', len(sub_all), 8)
asrt('V15', '从属表 ⊄ 物理表清单 的行数', sum(1 for r in fin if not set(tabs(r['从属表清单'])) <= set(tabs(r['物理表清单']))), 0)

# V16 M1/M2/M4 改判主从后，被并历史表/轨迹表是否回写进「从属表清单」
MECH_EXPECT = [
    ('净发货-属性表', 'finance_db.tbl_fin_domestic_property_his'),
    ('文案表', 'lemai_db.tbl_lemai_copywriting_track'),
    ('优品闪购活动表', 'promotion_db.tbl_active_flashbuy_history'),
]
finmap = {r['L4逻辑实体']: r for r in fin}
miss_sub = []
for ent, tbl in MECH_EXPECT:
    if tbl not in tabs(finmap[ent]['从属表清单']):
        miss_sub.append(f'{ent}←{tbl.split(".")[-1]}')
asrt('V16', 'M1/M2/M4 改判主从但「从属表清单」未回写的表数', len(miss_sub), 0)

# V17 属性零丢失（按 L3 属性名集合）
g1, g2 = defaultdict(set), defaultdict(set)
for r in src: g1[r['L3业务对象']] |= set(split_attrs(r['属性清单(去重)']))
for r in fin: g2[r['L3业务对象']] |= set(split_attrs(r['属性清单(去重)']))
lost = {k: g1[k] - g2.get(k, set()) for k in g1 if g1[k] - g2.get(k, set())}
asrt('V17', '定稿丢失属性名的 L3 数', len(lost), 0)
asrt('V18', '属性数合计（源/定稿）', f"{sum(int(r['属性数(去重)']) for r in src)}/{sum(int(r['属性数(去重)']) for r in fin)}", '1154/1131')
asrt('V19', '账目闭合 1154 − 71 + 44 + 4', 1154 - 71 + 44 + 4, 1131)

# V20 逐实体属性数＝元数据英文名并集
mism = []
for r in fin:
    u = set()
    for t in tabs(r['物理表清单']):
        n = t.split('.')[-1]
        if n in cols: u |= cols[n]
        else: u.add('__MISSING__' + n)
    if sum(1 for x in u if x.startswith('__MISSING__')):
        mism.append((r['L4逻辑实体'], '表不在元数据'))
    elif len(u) != int(r['属性数(去重)']):
        mism.append((r['L4逻辑实体'], int(r['属性数(去重)']), len(u)))
asrt('V20', '逐实体属性数≠元数据英文名并集的行数', len(mism), 0)

# V21 同名异义必须拆列（M2 的 content）
wen = [x for x in split_attrs(finmap['文案表']['属性清单(去重)'])]
asrt('V21', '文案表 content 同名异义已拆两枚（文案内容+入参JSON串）',
     f"{int(any('文案内容' in x for x in wen))}/{int(any('入参' in x for x in wen))}", '1/1')

# V22 M3 拆回后两实体各自独立
both = [e for e in ('分类商品表', '一周精选品牌预告商品表') if e in finmap]
asrt('V22', 'M3 拆回后两实体均在定稿且各 1 表', f"{len(both)}/{[{e: len(tabs(finmap[e]['物理表清单'])) for e in both}]}", "2/[{'分类商品表': 1, '一周精选品牌预告商品表': 1}]")

# V23 机械归并 4 组复核覆盖与分布
asrt('V23', '机械归并复核 维持/拆回', f"{sum(1 for m in mech if m['复核结论'].startswith('维持'))}/{sum(1 for m in mech if m['复核结论']=='拆回')}", '3/1')

# V24 两病扫描留理由
sick = rd('L4语义复核_两病扫描.csv')
asrt('V24', '两病扫描行数/理由非空行数', f"{len(sick)}/{sum(1 for s in sick if (s['复核结论'] or '').strip())}", f'{len(sick)}/{len(sick)}')

# V25 待 Owner 裁决项数
pend = [r for r in dec if (r['待裁标记'] or '').strip()]
asrt('V25', '待数据 Owner 裁决项数', len(pend), 5)

# V26 模板 v2 是否已按 67 出件
tpl = os.path.join(P, '四模板_v2', '⑤逻辑实体导入_主表56_20261109.xlsx')
n_ent = None
if os.path.exists(tpl):
    w = openpyxl.load_workbook(tpl, read_only=True)
    ws = w[w.sheetnames[0]]
    rows = list(ws.iter_rows(values_only=True))
    h = rows[0]; iE = h.index('*逻辑实体名称')
    n_ent = len({r[iE] for r in rows[1:] if r[iE]})
asrt('V26', '模板 v2 ⑤ 实体数（定稿 67，须重出）', n_ent, 67)

# V27 乱码残留（源数据带入）
moj = 0
for r in fin:
    for k, v in r.items():
        if re.search(r'[ÃÂåæçèéêëìíîïðñòóôõöøùúûüýþ]{3,}', v or ''):
            moj += 1
asrt('V27', '定稿清单乱码单元格数（源数据 metadata 带入，非本次引入）', moj, 0)

# V28 主实体计数
main = [r for r in fin if tabs(r['从属表清单'])]
asrt('V28', '收挂从属的主实体数/从属子表数', f"{len(main)}/{len(sub_all)}", '6/8')

out = os.path.join(A, 'L4定稿67_队长侧校验_断言.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['断言ID', '断言', '实测值', '期望值', '结论'])
    w.writeheader(); w.writerows(R)

fails = [r for r in R if r['结论'] == 'FAIL']
for r in R:
    print(f"{r['结论']:4s} {r['断言ID']:4s} {r['断言']} | 实测={r['实测值']} 期望={r['期望值']}")
print(f'\n合计 {len(R)} 条，FAIL {len(fails)} 条')
if miss_sub:
    print('V16 明细:', miss_sub)
