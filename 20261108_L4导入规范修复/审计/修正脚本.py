#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L4导入规范修复（2026-11-08）：三处系统缺陷修正 + 属性去重 + 输出可直接导入件。
用法: python3 修正脚本.py
输入: 输入/L4新增审核报告_20261106.xlsx（原始数据 sheet, 11397行）
输出: 产物/L4逻辑实体导入_可直接导入_20261108.xlsx（5487行 / 223实体）+ 产物/L4修正清单.csv
"""
import openpyxl, re, csv
from collections import Counter, defaultdict
REPO='/home/knodo/catalog-workspace'
TASK=f'{REPO}/20261108_L4导入规范修复'
# 目录索引
wb=openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True)
l3paths=defaultdict(set); l4parent=defaultdict(set)
for r in wb['0'].iter_rows(values_only=True):
    p=str(r[0]) if r[0] else ''
    seg=[x for x in p.replace('/业务数据目录/','').split('/') if x]
    if len(seg)>=4:
        l3paths[seg[2]].add('/'.join(seg[:3])); l4parent[seg[3]].add('/'.join(seg[:3]))
    elif len(seg)==3: l3paths[seg[2]].add('/'.join(seg[:3]))
wb.close()
# 原始数据
wb2=openpyxl.load_workbook(f'{TASK}/输入/L4新增审核报告_20261106.xlsx', read_only=True)
rows=list(wb2['原始数据'].iter_rows(values_only=True)); hdr=[str(c) for c in rows[0]]
iSrc=hdr.index('源行号'); iP=hdr.index('*所属目录'); iE=hdr.index('*逻辑实体名称'); iA=hdr.index('*逻辑属性名称')
ents={str(r[iE]).strip() for r in rows[1:] if r[iE]}
out_hdr=[h for h in hdr if h!='源行号']
fixrows=[]; seen=set(); out=[]; dup=[]
stats=Counter()
for r in rows[1:]:
    src=str(r[iSrc]); p=str(r[iP] or '').strip(); orig=p; steps=[]
    # 缺陷①双路径拼接
    if '｜' in p:
        p=max([x.strip() for x in p.split('｜') if x.strip()], key=lambda x: len(x.split('/'))); steps.append('拆双路径')
    # 缺陷②只建L4（挂靠X）→ 末段换 X（贪婪匹配修嵌套括号）
    m=re.search(r'只建L4（挂靠\s*(.*)）\s*$', p)
    if m:
        seg=p.split('/'); seg[-1]=m.group(1).strip(); p='/'.join(seg); steps.append('换L3')
    # 缺陷③路径层级（4段且末段为L4名 → 剥到3段；3段末段非L3 → 纠为父L3）
    seg=[x for x in p.split('/') if x]
    if len(seg)==4 and (seg[3] in l4parent or seg[3] in ents):
        p='/'.join(seg[:3]); steps.append('剥L4名')
    elif len(seg)==3 and seg[2] not in l3paths:
        if seg[2] in l4parent: p=list(l4parent[seg[2]])[0]; steps.append('L4名纠为父L3')
        else: steps.append('未在册')
    if steps: fixrows.append([src,orig,p,';'.join(steps),r[iE],r[iA]])
    stats[';'.join(steps) or '无需修正']+=1
    # 缺陷④同实体同属性重复（跨来源表合并导致）→ 去重
    key=(str(r[iE] or '').strip(), str(r[iA] or '').strip())
    if key in seen:
        dup.append([src,key[0],key[1]]); continue
    seen.add(key)
    row=[r[i] for i in range(len(hdr)) if i!=iSrc]
    row[out_hdr.index('*所属目录')]=p
    out.append(row)
# 输出
with open(f'{TASK}/产物/L4修正清单.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['源行号','原路径','修正后路径','修正步骤','实体','属性']); w.writerows(fixrows)
with open(f'{TASK}/审计/重复属性剔除清单.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['源行号','实体','属性']); w.writerows(dup)
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
wbo=openpyxl.Workbook(); ws=wbo.active; ws.title='逻辑实体'
ws.append(out_hdr)
for c in ws[1]: c.font=Font(bold=True); c.fill=PatternFill('solid',fgColor='DDEBF7')
for row in out: ws.append(row)
ws.freeze_panes='A2'
for i,h in enumerate(out_hdr,1): ws.column_dimensions[get_column_letter(i)].width=max(12,min(40,len(h)*1.6))
wbo.save(f'{TASK}/产物/L4逻辑实体导入_可直接导入_20261108.xlsx')
print(f'输入 {len(rows)-1} 行 → 输出 {len(out)} 行（剔除重复 {len(dup)}）| 实体 {len({str(r[out_hdr.index("*逻辑实体名称")]).strip() for r in out})}')
print('修正:',dict(stats))
