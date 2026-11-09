#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片1 备料：从输入 xlsx 抽取 7 库 139 表字段清单，输出逐表紧凑视图供逐表判定。"""
import openpyxl, csv, json, hashlib, os
ROOT='/home/knodo/catalog-workspace'
BASE=f'{ROOT}/20261109_第2.3批_跨域挂载'
DBS=['db_scm','scs_cpp','scs_master_data','scs_qms','scs_scm','scs_ssp','scs_store_inspection']
XLSX=f'{BASE}/输入/需要挂载的表20261109_第2.3批.xlsx'

def md5(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1<<20), b''): h.update(b)
    return h.hexdigest()

wb=openpyxl.load_workbook(XLSX, read_only=True)
ws=wb['Sheet1']
rows=list(ws.iter_rows(values_only=True))
hdr=list(rows[0]); idx={h:i for i,h in enumerate(hdr)}
tables={}
for r in rows[1:]:
    db=r[idx['数据库名']]
    if db not in DBS: continue
    key=(db, r[idx['表名']])
    tables.setdefault(key, {'cn': r[idx['表中文名']], 'ds': r[idx['数据源名称']], 'dtype': r[idx['数据源类型']], 'fields': []})
    tables[key]['fields'].append((str(r[idx['字段英文名']] or ''), str(r[idx['字段中名']] or '')))

# S1 补全值（补全后中名，用于注释空白救活）
s1={}
p=f'{BASE}/输入/参考_第二批切片_S1存档.csv'
for r in csv.DictReader(open(p, encoding='utf-8-sig')):
    if r['数据库名'] in DBS:
        s1[(r['数据库名'], r['表名'], r['字段英文名'])]=r['字段中名补全']
# S2 存档
s2={}
for r in csv.DictReader(open(f'{BASE}/输入/参考_第二批切片_S2预判.csv', encoding='utf-8-sig')):
    if r['数据库名'] in DBS: s2[(r['数据库名'], r['表名'])]=r

out=[]
for key in sorted(tables):
    db,t=key; v=tables[key]
    flds=[]
    for en,cn in v['fields']:
        cn2 = cn or s1.get((db,t,en),'')
        flds.append(f'{en}={cn2}')
    rec={'db':db,'table':t,'cn':v['cn'],'ds':v['ds'],'dtype':v['dtype'],
         'nf':len(v['fields']),'fields':v['fields'],'fields_p':flds,
         's2':s2.get(key)}
    out.append(rec)
json.dump(out, open(f'{BASE}/审计/S2片1_备料.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('tables',len(out),'fieldrows',sum(x['nf'] for x in out))
print('xlsx md5', md5(XLSX))
# 打印紧凑视图：库|表|中文名|字段数|字段清单
for i,r in enumerate(out):
    print(f"[{i}] {r['db']}.{r['table']} | {r['cn']} | n={r['nf']}")
    print('   '+ ' ; '.join(r['fields_p']))
