# -*- coding: utf-8 -*-
"""qc-2 · 2.3批 S9 交叉复查 · B 语义深检器（确定性·可复跑）
样本 = 审计/qc2_抽检_2.3批_样本.csv（93 行 / 316 = 29.4%，≥25% 硬下限）
逐张回字段源：
  S1  L5中文名 ← S1_注释补全「字段中名」（R-N6 四分支：整串在册 / 剥注释 / 剥后净化）
  S2  L5英文名 ← 该行变更原因说明所引物理表（「N 表：库.表/库.表」）的 S1 字段集
  S3  L1/L2 ← 权威源 业务对象20261105.xlsx 的 L3→(L1,L2) 父级（与闸门 A5C 同口径）
  S4  L4 主语 ← 该行所引源表「表中文名」与 L4 名的字面承接（语义需人工复核的另列）
凡 S1/S2 不过 = 张冠李戴（致命）；S3 不过 = 跨列矛盾（致命）；S4 不过 = 观察项（人工判）。
输出 审计/抽检记录_2.3批_qc2.csv
"""
import csv, re, collections
from pathlib import Path
import openpyxl

ROOT = Path('/home/knodo/catalog-workspace')
TASK = ROOT / '20261109_第2.3批_跨域挂载'
BASE = TASK / '审计/qc2_基线554dc6b'

s1 = list(csv.DictReader(open(TASK / '产物/S1_注释补全.csv', encoding='utf-8-sig')))
bytbl = collections.defaultdict(dict)
allbyeng = collections.defaultdict(set)
for r in s1:
    t = (r['表名'] or '').strip(); e = (r['字段英文名'] or '').strip()
    if t and e:
        cn = (r['字段中名'] or '').strip()
        bytbl[t][e] = cn
        allbyeng[e].add(cn)

wb = openpyxl.load_workbook(ROOT / '04_知识/平台四目录/业务对象20261105.xlsx', data_only=True)
ws = wb.worksheets[0]
l3parent = {}
for r in ws.iter_rows(min_row=2, values_only=True):
    v = [str(x).strip() if x else '' for x in r]
    if len(v) > 6 and v[6]:
        l3parent[v[6]] = (v[0], v[2])

PURGE = re.compile(r'[\s:：，,（）()、/；;。\.\-—]+')
norm = lambda s: PURGE.sub('', s or '')

def cited(txt):
    out = []
    for m in re.finditer(r'(\d+)\s*表[：:]\s*([^\s）)]+)', txt or ''):
        for t in re.split(r'[、，,/]', m.group(2)):
            t = t.strip().rstrip('。')
            if t:
                out.append(t.split('.')[-1])
    return [x for x in out if x]

def cn_ok(eng, cn):
    for v in allbyeng.get(eng, ()):
        if norm(cn) == norm(v):
            return True
        cut = re.split(r'[：:（(]', v)[0]
        if norm(cut) and (norm(cut).startswith(norm(cn)) or norm(cn).startswith(norm(cut))):
            return True
    return False

def load(p):
    sh = openpyxl.load_workbook(p, data_only=True)['变更申请明细']
    return [(i, r) for i, r in enumerate(sh.iter_rows(min_row=2, values_only=True), start=2)
            if any(c not in (None, '') for c in r)]

full = {('卷1', i): r for i, r in load(BASE / 'L4L5变更申请_第2.3批_卷1.xlsx')}
full.update({('卷2', i): r for i, r in load(BASE / 'L4L5变更申请_第2.3批_卷2.xlsx')})

sample = list(csv.DictReader(open(TASK / '审计/qc2_抽检_2.3批_样本.csv', encoding='utf-8-sig')))
rows = []
for s in sample:
    r = full[(s['卷'], int(s['行号']))]
    txt = r[11] or ''
    eng = (r[9] or '').strip(); cn = (r[8] or '').strip()
    tabs = cited(txt)
    fatal, obs = [], []

    if r[1] == 'L5新增':
        if not cn_ok(eng, cn):
            fatal.append(f'S1 中文名「{cn}」未对齐字段源（英文名 {eng}）')
        if tabs:
            if not any(eng in bytbl.get(t, {}) for t in tabs):
                fatal.append(f'S2 英文名 {eng} 不在所引表 {tabs} 的字段集')
        elif eng not in allbyeng:
            fatal.append(f'S2 英文名 {eng} 在 S1 全库无命中')

    p = l3parent.get((r[4] or '').strip())
    if p:
        if (r[2], r[3]) != p:
            fatal.append(f'S3 行内 {r[2]}/{r[3]} ≠ 权威父级 {p[0]}/{p[1]}')
    else:
        obs.append(f'S3 L3「{r[4]}」不在 614 权威源（本批新建，待入册）')

    if r[1] == 'L4新增':
        for t in tabs:
            tcn = next((x['表中文名'] for x in s1 if (x['表名'] or '').strip() == t), '')
            if tcn and norm(r[5]) and not (norm(tcn) in norm(r[5]) or norm(r[5]) in norm(tcn)):
                obs.append(f'S4 源表中文名「{tcn}」与 L4「{r[5]}」无字面承接，语义须人工确认')

    rows.append([s['卷'], s['行号'], r[1], r[2], r[3], r[4], r[5], r[9] or '',
                 'FAIL' if fatal else ('PASS' if not obs else 'PASS·观察'),
                 '｜'.join(fatal + obs)])

out = TASK / '审计/抽检记录_2.3批_qc2.csv'
with out.open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['卷', '行号', '变更类型', 'L1', 'L2', 'L3', 'L4', 'L5英文名', '结论', '问题'])
    w.writerows(rows)

c = collections.Counter(x[8] for x in rows)
print(f'语义抽检 {len(rows)} 行（占 316 的 {len(rows)/316:.1%}，下限 25%）: {dict(c)}')
for x in rows:
    if x[8] == 'FAIL':
        print('  FAIL', x[0], x[1], x[6], '|', x[9][:170])
print('落盘：', out.relative_to(ROOT))
