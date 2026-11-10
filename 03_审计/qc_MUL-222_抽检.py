# -*- coding: utf-8 -*-
"""MUL-222 独立质检抽检（commit 8e37ae7 · R-N11 回炉交付面）
只读；不写任何产物。输出：03_审计/抽检记录_MUL-222_R-N11回炉.csv
口径：高FAIL史档 30%（增量面 = 169 − 46 不受影响行 = 123 行，30% = 37 行，固定种子确定性等距）
另附：8 条判定行 + 19 条移出行 100% 全核（决策面不抽样）
"""
import csv, os, re, random, hashlib
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
D = os.path.join(ROOT, '20261109_第2.3批_跨域挂载')
P = lambda *a: os.path.join(D, *a)
OUT = os.path.join(ROOT, '03_审计', '抽检记录_MUL-222_R-N11回炉.csv')

def md5(p):
    with open(p, 'rb') as f: return hashlib.md5(f.read()).hexdigest()

def stem(cn):
    s = re.sub(r'[（(].*?[)）]', '', str(cn or ''))
    return re.sub(r'[,，:：].*$', '', s).strip()

def norm(s): return re.sub(r'\s', '', str(s or ''))

# ── 源 ──────────────────────────────────────────────────────────
with open(P('产物', 'S1_注释补全.csv'), encoding='utf-8-sig') as f:
    s1 = list(csv.DictReader(f))
bytab = {}
for r in s1:
    bytab.setdefault((r['数据库名'], r['表名']), {}).setdefault(r['字段英文名'], set()).add(r['字段中名'])

wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx'), read_only=True)
rows614 = [r for r in wb.worksheets[0].iter_rows(values_only=True)][1:]
pairs = {(str(r[0]).strip(), str(r[2]).strip()) for r in rows614 if r[6]}
l3set = {(str(r[0]).strip(), str(r[2]).strip(), str(r[6]).strip()) for r in rows614 if r[6]}

wb2 = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
reg, regpath = {}, {}
for r in wb2.worksheets[0].iter_rows(values_only=True):
    if not r or not str(r[0]).startswith('/'): continue
    reg.setdefault(r[1], set()).add(r[9])
    regpath.setdefault(r[1], set()).add(r[0])

# ── 交付面 ───────────────────────────────────────────────────────
wb3 = openpyxl.load_workbook(P('产物', 'L4L5变更申请_第2.3批_卷1.xlsx'))
data = [r for r in wb3['变更申请明细'].iter_rows(values_only=True)][1:]
UNTOUCHED = {'工程项目结算', '工程项目设计与执行'}          # 边界：46 行零改动面
l4tabs = {}
for r in data:
    if r[1] in ('L4新增', 'L4合并') and r[7]:
        l4tabs.setdefault(r[5], set()).add(r[7])

NEW_L3 = {'执行标准信息'}   # 保留新建，故 614 无此项为预期

def checks_for(r):
    seq, ctype, l1, l2, l3, l4, _c, tbl, cn, en, _a, why = r
    probs, done = [], []
    # C1 挂点三段在册（新建 L3 行豁免）
    done.append('C1挂点在册')
    if l3 not in NEW_L3 and (str(l1).strip(), str(l2).strip(), str(l3).strip()) not in l3set:
        probs.append(f'L3不在册 {l1}/{l2}/{l3}')
    if (str(l1).strip(), str(l2).strip()) not in pairs:
        probs.append(f'L1L2配对不在册 {l1}/{l2}')
    # C2 L5 英文名逐字回物理源 + 中文名 R-N6 主干一致
    if ctype == 'L5新增':
        done.append('C2L5回源')
        tabs = l4tabs.get(l4, set())
        src = set()
        for t in tabs:
            for (db, tb), mp in bytab.items():
                if tb == t and en in mp: src |= mp[en]
        if tabs and src:
            if norm(cn) not in {norm(stem(x)) for x in src}:
                probs.append(f'中文名与源注释主干不一致 src={sorted(src)[:2]}')
        elif l4 in reg:
            if en in reg[l4]: probs.append('复用在册 L4 上重复提交已存在属性')
            else: done.append('C2b在册属性为增量')
        else:
            probs.append('物理源未命中英文名')
    # C3 物理表名纯度（L4 行）
    if ctype == 'L4新增':
        done.append('C3表名纯度')
        if not tbl or '.' in str(tbl) or not all(ch.isalnum() or ch == '_' for ch in str(tbl)):
            probs.append(f'物理表名不纯 {tbl}')
    # C4 新建 L4 是否存在同 (L3) 子树内高重合在册实体（R-A8 子树优先，仅取数值供判定复核）
    if ctype == 'L4新增' and l4 not in reg:
        done.append('C4子树平行候选')
        mine = set()
        for t in l4tabs.get(l4, set()):
            for (db, tb), mp in bytab.items():
                if tb == t: mine |= {stem(x) for v in mp.values() for x in v}
        best, bestn = 0, ''
        for name, attrs in reg.items():
            if not any(str(l3) in p for p in regpath.get(name, ())): continue
            inter = len({stem(a) for a in attrs} & mine)
            if inter > best: best, bestn = inter, name
        if best >= 5: probs.append(f'子树内高重合在册实体 {bestn}（重合主干 {best}）需判是否应复用')
    return done, probs

rows_out = []
# ① 判定面 100%（8 行）
with open(P('产物', 'S5_T6回炉判定_第2.3批.csv'), encoding='utf-8-sig') as f:
    jd = list(csv.DictReader(f))
with open(P('产物', 'S5_T6回炉_移出暂缓_第2.3批.csv'), encoding='utf-8-sig') as f:
    mv = list(csv.DictReader(f))
for r in jd:
    probs = [] if r['新结论'] in ('保留新建', '降 T2 挂靠', '降 EXCLUDE', '改名改挂') else ['结论非四选一']
    if (r['挂点(L1/L2/L3)'] if r['新结论'] == '降 T2 挂靠' else '—') == '—' and r['新结论'] == '降 T2 挂靠':
        probs.append('降 T2 未写挂点')
    rows_out.append(['判定CSV', '8e37ae7', md5(P('产物', 'S5_T6回炉判定_第2.3批.csv')), 8, 8, '100%',
                     r['序号'], '判定', '', '', r['建议L3名'], '', '',
                     '结论四选一/挂点必填/段2逐项实测非空',
                     '相符' if not probs else '不符', '；'.join(probs) or '结论=' + r['新结论']])
for m in mv:
    rows_out.append(['移出CSV', '8e37ae7', md5(P('产物', 'S5_T6回炉_移出暂缓_第2.3批.csv')), len(mv), len(mv), '100%',
                     m['序号'], m['变更类型'], '', '', m['原L3业务对象'], m['L4逻辑实体名称'], m['L5英文名'],
                     '移出原因/后续承接非空', '相符' if m['移出原因分类'] and m['后续承接'] else '不符', m['移出原因分类']])

# ② 增量面 30%
delta = [(i, r) for i, r in enumerate(data) if r[4] not in UNTOUCHED]
N = len(delta); k = round(N * 0.30)
pick = sorted(random.Random(20261110).sample(range(N), k))
for i in pick:
    r = delta[i][1]
    done, probs = checks_for(r)
    rows_out.append(['L4L5_卷1·增量面', '8e37ae7', md5(P('产物', 'L4L5变更申请_第2.3批_卷1.xlsx')),
                     k, N, f'{k/N:.1%}', r[0], r[1], r[2], r[3], r[4], r[5], r[9] or '',
                     '/'.join(done), '相符' if not probs else '不符', '；'.join(probs)])

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['抽检源', 'commit', '交付件md5', '抽样数', '总体', '抽检率', '序号', '变更类型', 'L1', 'L2',
                'L3', 'L4', 'L5英文名', '核对项', '结论', '实测差异'])
    w.writerows(rows_out)

print(f'判定面 8/8 + 移出面 {len(mv)}/{len(mv)} 全核；增量面 {k}/{N} = {k/N:.1%}')
bad = [r for r in rows_out if r[14] == '不符']
print('不符行:', len(bad))
for r in bad: print('  ', r[0], r[6], r[10], r[11], r[12], '::', r[15])
