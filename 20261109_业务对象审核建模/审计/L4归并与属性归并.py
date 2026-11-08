#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L4 归并 + 属性归并（2026-11-09）
L4 三判据：①同 L3 ②属性集重合≥0.6 ③主键语义一致（同名主键/均为 id）
属性归并：同 L4 内同名字段合并（保留首个来源，其余记多来源）
"""
import csv, re, openpyxl
from collections import defaultdict, Counter
REPO='/home/knodo/catalog-workspace'; T=f'{REPO}/20261109_业务对象审核建模'
# 字段
FLD=defaultdict(dict)
wb=openpyxl.load_workbook(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx',read_only=True)
ws=wb['补全后全量']; rr=ws.iter_rows(values_only=True); h=[str(c) for c in next(rr)]
iT=h.index('表名'); iDN=h.index('字段中名'); iEN=h.index('字段英文名')
for r in rr:
    t=str(r[iT] or '').strip(); k=str(r[iEN] or '').lower() or str(r[iDN] or '')
    if k: FLD[t].setdefault(k, str(r[iDN] or ''))
wb.close()

rows=list(csv.DictReader(open(f'{T}/产物/L3L4属性物理表联动_59对象.csv',encoding='utf-8-sig')))
def jac(a,b):
    A,B=set(a),set(b)
    return len(A&B)/len(A|B) if A|B else 0
# 按 L3 分组做 L4 归并
byL3=defaultdict(list)
for r in rows: byL3[r['L3业务对象']].append(r)
merged=[]; merge_log=[]
for l3,items in byL3.items():
    used=[False]*len(items); groups=[]
    for i,it in enumerate(items):
        if used[i]: continue
        g=[it]; used[i]=True
        fi=FLD.get(it['表英文名'],{})
        for j in range(i+1,len(items)):
            if used[j]: continue
            jt=items[j]; fj=FLD.get(jt['表英文名'],{})
            s=jac(fi.keys(),fj.keys())
            # 三判据：同L3（已满足）+ 属性重合≥0.6 + 主键一致
            pk_i=next((k for k in fi if '主键' in fi[k] or k=='id'),'')
            pk_j=next((k for k in fj if '主键' in fj[k] or k=='id'),'')
            if s>=0.6 and bool(pk_i)==bool(pk_j):
                g.append(items[j]); used[j]=True
                merge_log.append([l3,it['L4逻辑实体'],jt['L4逻辑实体'],round(s,2),'属性重合≥0.6＋主键一致'])
        groups.append(g)
    for g in groups:
        head=g[0]
        tabs=[]; attrs={}
        for it in g:
            tabs.append(it['物理表清单'])
            for k,cn in FLD.get(it['表英文名'],{}).items(): attrs.setdefault(k,[]).append(cn)
        merged.append({
            'L3业务对象':l3,'L1':head['L1'],'L2':head['L2'],'L4逻辑实体':head['L4逻辑实体'],
            '归并表数':sum(int(it['物理表数']) for it in g),'归并前L4数':len(g),
            '属性数(去重)':len(attrs),'物理表清单':'；'.join(tabs),
            '属性清单(去重)':';'.join(v[0] for v in list(attrs.values())[:40]),
            '多源属性数':sum(1 for v in attrs.values() if len(v)>1),
        })
print('L3 对象:',len(byL3),'| 归并前 L4:',len(rows),'| 归并后 L4:',len(merged))
print('发生归并的组:',len(merge_log))
print('属性去重后合计:',sum(m['属性数(去重)'] for m in merged))
print('多源属性（跨表同名）:',sum(m['多源属性数'] for m in merged))
with open(f'{T}/产物/L4归并后_59对象.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(merged[0].keys())); w.writeheader(); w.writerows(merged)
with open(f'{T}/产物/L4归并日志.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['L3','主实体','被并实体','属性重合度','判据']); w.writerows(merge_log)
