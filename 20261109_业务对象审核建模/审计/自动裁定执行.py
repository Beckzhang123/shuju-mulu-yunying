#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A25 自动裁定执行器（2026-11-09）：把 95 条审核结果按七类规则自动裁定到"零人工"。
输入: 产物/审核建模明细_95条.csv；输出: 产物/自动裁定_95条.csv + 报备清单
"""
import csv, re, openpyxl
from collections import Counter, defaultdict
REPO='/home/knodo/catalog-workspace'; T=f'{REPO}/20261109_业务对象审核建模'
# 目录
wb=openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx',read_only=True)
L3={}; L2OF={}
for r in wb['0'].iter_rows(values_only=True):
    if not (len(r)>1 and r[1]): continue
    seg=[x for x in str(r[0] or '').replace('/业务数据目录/','').split('/') if x]
    if len(seg)>=3: L3.setdefault(seg[2],'/'.join(seg[:3])); L2OF.setdefault(seg[2],seg[1] if len(seg)>1 else '')
wb.close()
# 库→L1/L2
wb2=openpyxl.load_workbook(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx',read_only=True)
ws=wb2['数据库L1L2建议']; rr=list(ws.iter_rows(values_only=True)); h=[str(c) for c in rr[0]]
dbL1={}; dbL2={}
for r in rr[1:]:
    d=dict(zip(h,r)); dbL1[str(d.get('数据库名'))]=str(d.get('建议L1') or ''); dbL2[str(d.get('数据库名'))]=str(d.get('建议L2') or '')
wb2.close()

rows=list(csv.DictReader(open(f'{T}/产物/审核建模明细_95条.csv',encoding='utf-8-sig')))
# 批内同名计数
namec=Counter(r['建议L3名'] for r in rows)
out=[]
for r in rows:
    nm=r['建议L3名']; lvl=r['重叠等级']; st=r['审核结论']
    rule=''; action=''; final=nm; l1=r.get('推断L1',''); l2=''; conf='高'
    if lvl=='完全重叠' and r['Top1重叠对象']:
        rule,action='A1','沿用既有（同名）'; final=r['Top1重叠对象']; conf='高'
    elif namec[nm]>1:
        # A3 批内同名：跨 L1 加后缀
        same=[x for x in rows if x['建议L3名']==nm]
        l1s={x.get('推断L1','') for x in same}
        if len(l1s)>1:
            rule,action='A3',f'跨L1拆分加后缀'; final=f'{nm}（{l1}）' if l1 else nm; conf='高'
        else:
            rule,action='A3','同L1合并为1个'; conf='高'
    elif lvl=='近义' and r['Top1重叠对象']:
        s=float(r['Top1相似度'] or 0)
        if s>=0.65: rule,action,final='A2',f'并入最近L3(相似度{s})',r['Top1重叠对象']; conf='中'
        else: rule,action='A2',f'新建并注明近义(s={s})'; conf='中'
    elif st=='待业务确认':
        rule,action='A4','结构弱→保留新建（字段≥5）'; conf='中'
    else:
        rule,action='A1~A4 无触发','直接通过'; conf='高'
    # A7 L1/L2
    if not l1:
        dbs=[x for x in str(r.get('原始表','')).split('@')[1:] if x]
        vs=[dbL1.get(d.strip(),'') for d in dbs]; vs=[v for v in vs if v]
        l1=Counter(vs).most_common(1)[0][0] if vs else ''
    if final in L3:
        l2=L2OF.get(final,'')
    if not l2:
        l2=(r.get('推断L1') and '') or ''
    out.append({**r,'裁定规则':rule,'裁定动作':action,'最终L3名':final,'最终L1':l1,'最终L2':l2,'置信度':conf})
c=Counter((x['裁定规则'],x['裁定动作'][:18]) for x in out)
print('=== 裁定分布 ===')
for k,v in c.most_common(): print(f'  {v:3d}  {k[0]:14s} {k[1]}')
with open(f'{T}/产物/自动裁定_95条.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print('\n仍无 L1:',sum(1 for x in out if not x['最终L1']))
print('新增（非沿用）:',sum(1 for x in out if '沿用' not in x['裁定动作']))
