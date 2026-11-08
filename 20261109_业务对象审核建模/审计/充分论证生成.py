#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""新增业务对象充分论证（2026-11-09 南山令）
五步法：①聚簇画像 ②不覆盖证明 ③四原则逆向 ④反例比对 ⑤证据分级
输出：产物/业务对象充分论证_75条.csv
"""
import csv, re, openpyxl
from collections import defaultdict, Counter
from difflib import SequenceMatcher
REPO='/home/knodo/catalog-workspace'; T=f'{REPO}/20261109_业务对象审核建模'
def lcs(a,b):
    return SequenceMatcher(None,a,b).find_longest_match(0,len(a),0,len(b)).size
def sim(a,b):
    return round(lcs(a,b)/max(len(a),len(b)),3) if a and b else 0.0
# 目录
wb=openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx',read_only=True)
L3={}
for r in wb['0'].iter_rows(values_only=True):
    seg=[x for x in str(r[0] or '').replace('/业务数据目录/','').split('/') if x]
    if len(seg)>=3: L3.setdefault(seg[2],'/'.join(seg[:3]))
wb.close()
# 元数据
META=defaultdict(lambda:{'n':0,'pk':False,'biz':0,'meas':0,'text':0})
wbm=openpyxl.load_workbook(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx',read_only=True)
ws=wbm['补全后全量']; rr=ws.iter_rows(values_only=True); h=[str(c) for c in next(rr)]
iT=h.index('表名'); iDN=h.index('字段中名'); iEN=h.index('字段英文名')
for r in rr:
    t=str(r[iT] or '').strip(); fn=str(r[iDN] or ''); en=str(r[iEN] or '')
    m=META[t]; m['n']+=1
    if '主键' in fn or en.lower()=='id': m['pk']=True
    if re.search(r'(金额|数量|比例|率|额|分数|得分)', fn): m['meas']+=1
    if re.search(r'(名称|描述|标题|内容|意见|诉求)', fn): m['text']+=1
    if not re.search(r'(创建|修改|更新|删除|时间戳|id|备注)', fn, re.I): m['biz']+=1
wbm.close()

rows=list(csv.DictReader(open(f'{T}/产物/自动裁定_最终导入集.csv',encoding='utf-8-sig')))
# 反例库（华为11条）
COUNTER=[
 (r'(明细|从表|子表)$','反例2 订单行/明细：依赖主表，非对象'),
 (r'(关系|映射|对应)$','反例3 依赖物：关系表非对象'),
 (r'(类型|分类|状态)$','反例1 分类值不可实例化'),
 (r'(规则|配置|参数|设置)$','反例7 规则数据：只能挂L4'),
 (r'(统计|汇总|报表|分析)$','反例8 报告数据：一般不视为业务对象'),
 (r'(名称|金额|编号)$','反例9 属性非对象'),
 (r'(管理|处理)$','反例10 动词非名词'),
]
out=[]
for r in rows:
    nm=r['最终L3名']
    tabs=re.findall(r'([A-Za-z0-9_]+)@', str(r.get('原始表','')))
    metas=[META[t] for t in tabs]
    nf=sum(m['n'] for m in metas); pk=any(m['pk'] for m in metas)
    meas=sum(m['meas'] for m in metas); txt=sum(m['text'] for m in metas); biz=sum(m['biz'] for m in metas)
    # ② 不覆盖证明：top3 最近 L3
    top=sorted(((sim(nm,k),k) for k in L3), reverse=True)[:3]
    nocov = all(s<0.5 for s,_ in top)
    excl=[f'{k}({s})' for s,k in top if s>0] 
    # ③ 四原则逆向
    P1 = int(r['簇规模'] or 1)>=2 or (nf>=8 and pk)
    P2 = pk
    P3 = not bool(re.search(r'(明细|从表|子表|关系|映射|对应)$', nm))
    P4 = not bool(re.search(r'(规则|参数|配置|设置)$', nm))
    # ④ 反例比对
    hit=[why for pat,why in COUNTER if re.search(pat,nm)]
    # ⑤ 证据分级
    if len(tabs)>=2 and pk and not hit and nocov: grade='A'
    elif pk and not hit: grade='B'
    else: grade='C'
    verdict='通过' if (P1 and P2 and P3 and P4 and not hit and nocov) else '需复核'
    out.append({
        '序号':r['序号'],'L3名称':nm,'L1':r['最终L1'],'L2':r['最终L2'],
        '①表清单':r.get('原始表',''),'①表数':len(tabs),'①字段总数':nf,'①业务属性数':biz,'①度量数':meas,'①文本数':txt,'①有主键':('Y' if pk else 'N'),
        '②最近L3_Top1':(top[0][1] if top else ''),'②相似度':(top[0][0] if top else 0),
        '②Top2':(top[1][1] if len(top)>1 else ''),'②Top3':(top[2][1] if len(top)>2 else ''),
        '②不覆盖证明':('成立（top3全<0.5）' if nocov else '不成立（存在≥0.5近邻）'),
        '③原则一不可或缺':('Y' if P1 else 'N'),'③原则二唯一标识':('Y' if P2 else 'N'),
        '③原则三独立':('Y' if P3 else 'N'),'③原则四可实例化':('Y' if P4 else 'N'),
        '④反例命中':(';'.join(hit) if hit else '无'),
        '⑤证据等级':grade,'论证结论':verdict,
        '裁定依据':f"{r['裁定规则']}｜{r['裁定动作']}",
    })
with open(f'{T}/产物/业务对象充分论证_75条.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print('论证条数:',len(out))
print('结论:',dict(Counter(x['论证结论'] for x in out)))
print('证据等级:',dict(Counter(x['⑤证据等级'] for x in out)))
print('不覆盖成立:',sum(1 for x in out if x['②不覆盖证明'].startswith('成立')))
print('反例命中:',sum(1 for x in out if x['④反例命中']!='无'))
for x in [o for o in out if o['论证结论']!='通过'][:8]:
    print(f"  需复核: {x['L3名称'][:14]:16s} 原则={x['③原则一不可或缺']}{x['③原则二唯一标识']}{x['③原则三独立']}{x['③原则四可实例化']} 覆盖={x['②不覆盖证明'][:6]} 反例={x['④反例命中'][:14]}")
