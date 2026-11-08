#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L3→L4→属性→物理表 四层联动展开（2026-11-09）
对 59 个新增业务对象，按"一表一 L4"原则展开逻辑实体、属性集与物理表来源。
规则：①单表 → 1 个 L4（名 = 表中文名归一）；②多表同结构 → 合并 1 个 L4；③多表不同结构 → 每表 1 个 L4。
"""
import csv, re, openpyxl
from collections import defaultdict, Counter
REPO='/home/knodo/catalog-workspace'; T=f'{REPO}/20261109_业务对象审核建模'
# 字段元数据
FLD=defaultdict(list); TCN={}
wb=openpyxl.load_workbook(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx',read_only=True)
ws=wb['补全后全量']; rr=ws.iter_rows(values_only=True); h=[str(c) for c in next(rr)]
iT=h.index('表名'); iDN=h.index('字段中名'); iEN=h.index('字段英文名'); iCN=h.index('表中文名'); iDB=h.index('数据库名')
for r in rr:
    t=str(r[iT] or '').strip()
    FLD[t].append({'db':str(r[iDB] or ''),'cn':str(r[iDN] or ''),'en':str(r[iEN] or '')})
    TCN.setdefault(t,str(r[iCN] or ''))
wb.close()

rows=list(csv.DictReader(open(f'{T}/产物/业务对象充分论证_75条.csv',encoding='utf-8-sig')))
final=[r for r in rows if '新建' in r['终裁']]

def l4_name(t):
    cn=TCN.get(t,'') or t
    cn=re.sub(r'[（(].*?[)）]','',cn).strip()
    return cn or t

out=[]
for r in final:
    pairs=re.findall(r'([A-Za-z0-9_]+)@([A-Za-z0-9_]+)', str(r['①表清单']))
    names={p[0] for p in pairs}
    # 分组：同名表（跨库）合并为 1 个 L4；不同名各 1 个
    groups=defaultdict(list)
    for tb,db in pairs: groups[tb].append(db)
    for i,(tb,dbs) in enumerate(sorted(groups.items()),1):
        flds=FLD.get(tb,[])
        uniq={}
        for f in flds:
            k=f['en'] or f['cn']
            if k and k not in uniq: uniq[k]=f
        out.append({
            'L3业务对象':r['L3名称'],'L1':r['L1'],'L2':r['L2'],
            'L4逻辑实体':f"{l4_name(tb)}",'L4序号':i,
            '属性数':len(uniq),'物理表数':len(dbs),'物理表清单':'、'.join(f'{db}.{tb}' for db in dbs),
            '表英文名':tb,'主键字段':next((f['cn'] for f in flds if '主键' in f['cn'] or f['en'].lower()=='id'),''),
            '属性清单':';'.join(f['cn'] or f['en'] for f in list(uniq.values())[:30]),
            '证据等级':r['⑤证据等级'],
        })
with open(f'{T}/产物/L3L4属性物理表联动_59对象.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print('L3 对象:',len({x['L3业务对象'] for x in out}))
print('L4 实体:',len(out))
print('物理表:',sum(x['物理表数'] for x in out))
print('属性合计:',sum(x['属性数'] for x in out))
c=Counter(x['L4序号'] for x in out)
print('多L4的对象数:',sum(1 for k,v in Counter(x['L3业务对象'] for x in out).items() if v>1))
