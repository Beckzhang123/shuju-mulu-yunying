#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 画像确定性预判（生产制造域 62 表）：不调模型，按表名/字段数/中文名做形态分类与候选检索。
仅用于跑批前摸底，不作为交付判定。"""
import openpyxl, csv, re, os
from collections import Counter
REPO='/home/knodo/catalog-workspace'
def norm(s):
    s=re.sub(r'[（(].*?[)）]','',str(s or ''))
    s=re.sub(r'(主表|从表|明细表|表|信息|数据)$','',s.strip())
    return s.strip()
def shape(cn,en,nf):
    c=cn or ''; e=(en or '').lower()
    if re.search(r'明细|从表|子表|dtl|_detail',c+e): return '明细/从表'
    if re.search(r'关系|对应|映射|关联|relation|mapping|_map',c+e): return '关系型'
    if re.search(r'日志|在线历史|log$|_log|history',c+e): return '技术/日志'
    if re.search(r'权限|收藏|配置|设置|字典|privilege|favorite|config|dict',c+e): return '配置/权限'
    if nf>=15: return '主表/档案'
    return '一般'
def load_catalog():
    wb=openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx',read_only=True)
    ents={}
    for r in wb['0'].iter_rows(values_only=True):
        if len(r)>1 and r[1]:
            e=str(r[1]).strip()
            if e and e not in ents: ents[e]=str(r[0])
    wb.close()
    return ents
def main():
    rows=list(csv.DictReader(open(f'{REPO}/20261108_生产制造域验证/输入/生产制造域_全量输入.csv',encoding='utf-8-sig')))
    tabs={}
    for r in rows:
        k=(r['数据库名'],r['表名'])
        tabs.setdefault(k,{'cn':r['表中文名'],'f':0}); tabs[k]['f']+=1
    ents=load_catalog()
    PM={e:p for e,p in ents.items() if p.startswith('/业务数据目录/生产制造')}
    out=[]
    for k,v in tabs.items():
        n=norm(v['cn']); cand=None; rule=''; path=''
        if n:
            c1=[e for e in PM if n==norm(e) or n in e or norm(e) in n]
            if c1: cand,rule,path=c1[0],'A8-子树命中',PM[c1[0]]
            else:
                c2=[e for e in ents if n==norm(e) or (len(n)>=3 and n in e)]
                if c2: cand,rule,path=c2[0],'A3-全目录命中',ents[c2[0]]
        if not cand: rule='H2-无候选'
        out.append({'库':k[0],'表':k[1],'中文名':v['cn'],'字段数':v['f'],'形态':shape(v['cn'],k[1],v['f']),
                    '候选L4':cand or '','规则':rule,'路径':str(path)[:46]})
    cnt=Counter(x['候选L4'] for x in out if x['候选L4'])
    for x in out:
        if x['候选L4'] and cnt[x['候选L4']]>=3 and x['规则'].startswith('A8'): x['规则']='A2-簇内互证'
    with open(f'{REPO}/20261108_生产制造域验证/产物/S2_画像预判.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print('表数',len(out))
    print('形态:',dict(Counter(x['形态'] for x in out)))
    print('规则:',dict(Counter(x['规则'] for x in out)))
    auto=sum(1 for x in out if x['规则'].startswith(('A8','A2','A3')))
    print(f'确定性预判自动: {auto}/{len(out)} = {auto/len(out)*100:.1f}%')
if __name__=='__main__': main()
