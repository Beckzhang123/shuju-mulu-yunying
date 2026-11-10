# -*- coding: utf-8 -*-
"""MUL-223 独立复检：S5 语义抽检（分层 30%）＋ 记录落盘。
只读；不写任何产物。输出：03_审计/抽检记录_MUL-223_S5语义.csv
"""
import pandas as pd, openpyxl, re, random, os

ROOT = '/home/knodo/catalog-workspace'
P = os.path.join(ROOT, '20261109_第2.3批_跨域挂载/产物/')

s5 = pd.read_csv(P + 'S5_SP3终裁结果_第2.3批.csv', dtype=str)
s1 = pd.read_csv(P + 'S1_注释补全.csv', dtype=str)
s0 = pd.read_csv(P + 'S0_域级剖析.csv', dtype=str)
lib1 = dict(zip(s0['数据库名'], s0['建议L1数据域']))
lib2 = dict(zip(s0['数据库名'], s0['建议L2数据主题']))

wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx'), read_only=True)
rows = list(wb[wb.sheetnames[0]].iter_rows(values_only=True)); h = rows[0]
i1, i2, i3 = h.index('*L1'), h.index('*L2'), h.index('*L3')
pair_l3, l3all = {}, set()
for r in rows[1:]:
    if r[i3]:
        pair_l3.setdefault((str(r[i1]).strip(), str(r[i2]).strip()), set()).add(str(r[i3]).strip())
        l3all.add(str(r[i3]).strip())

wb2 = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
ws2 = wb2[wb2.sheetnames[0]]
l4path = {}
for i, r in enumerate(ws2.iter_rows(values_only=True)):
    if i == 0:
        continue
    if r[1]:
        l4path.setdefault(str(r[1]).strip(), str(r[0]).strip())


def bg(s):
    s = re.sub(r'[（(].*?[)）]', '', str(s))
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) > 1 else {s}


def rel(a, b):
    A, B = bg(a), bg(b)
    return round(len(A & B) / min(len(A), len(B)), 3) if A and B else 0.0


random.seed(20261110)
sample = []
for c, g in s5.groupby('终裁结论'):
    n = max(1, round(len(g) * 0.30))
    idx = list(g.index); random.shuffle(idx); sample += idx[:n]

out = []
for i in sorted(sample):
    r = s5.loc[i]
    txt = str(r['裁定依据与规则']); ev = str(r['证据（E1-E4）'])
    subj = [x for x in [r['所属BI业务项'], r['表中文名称'], r['表英文名称'], r['终裁L3']] if x and str(x) in txt]
    s1r = s1[(s1['数据库名'] == r['数据库名']) & (s1['表名'] == r['表英文名称'])]
    l3o = str(r['终裁L3'] or ''); l4o = str(r['终裁L4'] or '')
    issues = []
    if not subj:
        issues.append('主语无自指(依据文本未点名本行主体)')
    if r['L3在册'] == '在册' and l3o and l3o not in l3all:
        issues.append('L3声明在册但614零命中:%s' % l3o)
    pr = (str(r['终裁L1']), str(r['终裁L2']))
    if r['终裁结论'] != '暂缓（SP3单列）':
        if pr not in pair_l3:
            issues.append('L1L2对不在614:%s' % (pr,))
        elif l3o and r['L3在册'] == '在册' and l3o not in pair_l3[pr]:
            issues.append('L3不在该L1L2子树:%s' % l3o)
    if r['L4在册'] == '在册' and l4o and l4o not in l4path:
        issues.append('L4声明在册但业务目录零命中:%s' % l4o)
    rl = rel(r['表中文名称'], l4o) if l4o and l4o != 'nan' else None
    m = re.search(r'名称相似([\d.]+)', ev); ns = float(m.group(1)) if m else None
    fa = pd.to_numeric(r['属性集分'], errors='coerce')
    fa = None if pd.isna(fa) else float(fa)
    if r['终裁结论'].startswith('挂靠') and rl == 0.0 and (fa is None or fa < 0.20) and (ns is None or ns < 0.5):
        issues.append('语义主语可疑:表"%s"→L4"%s"字面0相关·属性集分%s·名称相似%s' % (r['表中文名称'], l4o, fa, ns))
    out.append(dict(序号=r['序号'], 数据库名=r['数据库名'], 表英文名称=r['表英文名称'], 表中文名称=r['表中文名称'],
                    所属BI业务项=r['所属BI业务项'], S2处置类=r['S2处置类'], 终裁结论=r['终裁结论'],
                    终裁L1=r.iloc[10], 终裁L2=r.iloc[11], 终裁L3=l3o, 终裁L4=l4o,
                    属性集分=r['属性集分'], 簇规模=r['簇规模'], 置信度_s5=r['置信度'], 字段数_S1=len(s1r),
                    库域L1=lib1.get(r['数据库名']), 库域L2=lib2.get(r['数据库名']),
                    主语自指='是' if subj else '否', 表中文_L4字面相关=rl, 名称相似=ns,
                    本L1L2对在614='是' if pr in pair_l3 else '否', 问题='; '.join(issues) or 'OK'))

d = pd.DataFrame(out)
dst = os.path.join(ROOT, '03_审计/抽检记录_MUL-223_S5语义.csv')
d.to_csv(dst, index=False, encoding='utf-8-sig')
print('抽检 %d 行 = %.1f%%' % (len(d), 100 * len(d) / len(s5)))
print('问题行 %d' % (d['问题'] != 'OK').sum())
print(d['问题'].value_counts().to_string()[:2000])
print('saved ->', dst)
