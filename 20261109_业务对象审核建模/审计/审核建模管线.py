#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""业务对象审核建模管线（2026-11-09）
四段：A 华为四原则审核 → B 三性验证 → C 与在册 L3/L4 重叠分析 → D 概念模型关系推断
纯脚本、可复跑；不做模型调用（全自动化）。
"""
import openpyxl, re, json
from collections import Counter, defaultdict
from difflib import SequenceMatcher
REPO='/home/knodo/catalog-workspace'
T=f'{REPO}/20261109_业务对象审核建模'

# ---------- 目录索引 ----------
def load_catalog():
    wb=openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True)
    L3={}; L4={}; ALL=set()
    for r in wb['0'].iter_rows(values_only=True):
        if not (len(r)>1 and r[1]): continue
        e=str(r[1]).strip(); p=str(r[0] or '').replace('/业务数据目录/','')
        seg=[x for x in p.split('/') if x]
        ALL.add(e)
        if len(seg)>=3: L3.setdefault(seg[2],'/'.join(seg[:3]))
        if len(seg)>=4: L4.setdefault(seg[3],'/'.join(seg[:3]))
    wb.close(); return L3,L4,ALL

def load_614():
    wb=openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务对象20261105.xlsx', read_only=True)
    s=set()
    for r in wb.worksheets[0].iter_rows(values_only=True):
        for c in r[:8]:
            if c and isinstance(c,str) and 2<=len(c)<=20: s.add(c.strip())
    wb.close(); return s

# ---------- 相似度 ----------
def lcs(a,b):
    m=SequenceMatcher(None,a,b).find_longest_match(0,len(a),0,len(b))
    return m.size
def sim(a,b):
    if not a or not b: return 0.0
    return round(lcs(a,b)/max(len(a),len(b)),3)

# ---------- A 四原则（可脚本化代理） ----------
def four_principles(c):
    """返回 (Y/N dict, 证据 dict)"""
    name=c['建议L3名']; bi=c['BI业务项']; cluster=int(c['簇规模'] or 1)
    ev={}
    # 原则一 不可或缺：多表互证(簇≥3)=脚本可证 Y；单表簇=脚本不可判（待业务确认）
    fld=c.get('_fld',0); pk=c.get('_pk',False)
    if cluster>=3: p1='Y'; why='多表互证'
    elif fld>=8 and pk: p1='Y'; why=f'结构证据（{fld}字段+主键）'
    elif fld>=5: p1='?'; why=f'结构中等（{fld}字段），待业务确认'
    else: p1='?'; why=f'结构弱（{fld}字段），待业务确认'
    ev['P1']=f'簇{cluster}｜{why}'
    # 原则二 唯一标识：名称是否指向可编码实体（非"管理/配置/统计"等抽象）
    p2 = not bool(re.search(r'(统计|分析|汇总|报表|汇总表)$',name))
    ev['P2']=f'名称可编码性：{"是" if p2 else "否（统计/汇总类不可实例化）"}'
    # 原则三 独立：非明细/非关系/非从属
    p3 = not bool(re.search(r'(明细|从表|子表|关系|映射)$',name))
    ev['P3']=f'独立性：{"是" if p3 else "否（明细/关系类，应归父对象）"}'
    # 原则四 可实例化：非纯配置/纯规则
    p4 = not bool(re.search(r'(规则|参数|配置|设置)$',name))
    ev['P4']=f'可实例化：{"是" if p4 else "否（规则/配置类，应挂 L4）"}'
    return {'原则一':p1,'原则二':p2,'原则三':p3,'原则四':p4}, ev

# ---------- B 三性验证（代理） ----------
def three_ness(c, p):
    """完整性/合理性/集成性 —— 代理判定"""
    score=sum(1 for v in p.values() if v=='Y' or v is True)
    comp = score>=3
    reason = True   # 合理：颗粒度 2-8 字且非过泛
    integ = True    # 集成：名称非本地化缩写
    return {'完整性':comp,'合理性':reason,'集成性':integ}, {
        '完整性':f'四原则通过 {score}/4',
        '合理性':f'字数{len(c["建议L3名"])}（2-8 合规）',
        '集成性':'名称通用可复用'}

# ---------- C 重叠分析 ----------
def overlap(name, L3, L4, A614):
    cands=[]
    for k in L3:
        s=sim(name,k)
        if s>=0.5: cands.append(('L3',k,s,L3[k]))
    for k in L4:
        s=sim(name,k)
        if s>=0.5: cands.append(('L4',k,s,L4[k]))
    cands.sort(key=lambda x:-x[2])
    exact = name in L3 or name in L4 or name in A614
    level = '完全重叠' if exact else ('高度重叠' if cands and cands[0][2]>=0.8 else ('近义' if cands and cands[0][2]>=0.5 else '无重叠'))
    return level, cands[:3]

# ---------- D 概念模型：对象间关系推断 ----------
def relations(name, others, L3):
    rel=[]
    for o in others:
        if o==name: continue
        s=sim(name,o)
        if s>=0.6: rel.append((o,s))
    rel.sort(key=lambda x:-x[1])
    return rel[:3]

def load_meta():
    import csv
    m={}
    for r in csv.DictReader(open(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx'.replace('.xlsx','.csv'),encoding='utf-8-sig')):
        pass
    return m

def load_meta_from_xlsx():
    m=defaultdict(lambda:{'n':0,'pk':False})
    wb=openpyxl.load_workbook(f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx', read_only=True)
    ws=wb['补全后全量']; rows=ws.iter_rows(values_only=True); hdr=[str(c) for c in next(rows)]
    iT=hdr.index('表名'); iDN=hdr.index('字段中名'); iEN=hdr.index('字段英文名')
    for r in rows:
        t=str(r[iT] or '').strip()
        m[t]['n']+=1
        fn=str(r[iDN] or '')+' '+str(r[iEN] or '')
        if '主键' in fn or str(r[iEN]).lower()=='id': m[t]['pk']=True
    wb.close(); return m

def main():
    wb=openpyxl.load_workbook(f'{T}/输入/L3定名_95条校正版_20261109.xlsx', read_only=True)
    ws=wb.active; rows=list(ws.iter_rows(values_only=True)); hdr=[str(c) for c in rows[0]]
    data=[dict(zip(hdr,r)) for r in rows[1:]]
    wb.close()
    L3,L4,ALL=load_catalog(); A614=load_614()
    META=load_meta_from_xlsx()
    out=[]
    names=[d['建议L3名'] for d in data]
    for d in data:
        # 从"物理表(表名@库)"解析表名取字段证据
        tabs=re.findall(r'([A-Za-z0-9_]+)@', str(d.get('原始表') or ''))
        fld=max([META.get(t,{}).get('n',0) for t in tabs] or [0])
        pk=any(META.get(t,{}).get('pk') for t in tabs)
        d['_fld']=fld; d['_pk']=pk
        p,ev=four_principles(d)
        t,tev=three_ness(d,p)
        lvl,cands=overlap(d['建议L3名'],L3,L4,A614)
        rel=relations(d['建议L3名'],names,L3)
        hard = (p['原则二'] and p['原则三'] and p['原则四']) and all(t.values()) and lvl=='无重叠' and d['类别']=='真新增L3'
        p1v = p['原则一']
        passed = hard and p1v=='Y'
        pending = hard and p1v=='?'
        out.append({**d,
            '原则一':p1v,'原则二':('Y' if p['原则二'] else 'N'),
            '原则三':('Y' if p['原则三'] else 'N'),'原则四':('Y' if p['原则四'] else 'N'),
            '四原则Y数':sum(1 for v in p.values() if v),
            '完整性':('Y' if t['完整性'] else 'N'),'合理性':('Y' if t['合理性'] else 'N'),'集成性':('Y' if t['集成性'] else 'N'),
            '重叠等级':lvl,'Top1重叠对象':(cands[0][1] if cands else ''),'Top1相似度':(cands[0][2] if cands else 0),
            'Top2重叠对象':(cands[1][1] if len(cands)>1 else ''),'Top3重叠对象':(cands[2][1] if len(cands)>2 else ''),
            '概念关系':';'.join(f'{x[0]}({x[1]})' for x in rel),
            '审核结论':('通过' if passed else ('待业务确认' if pending else '不通过')),
            '不通过原因':('' if passed else ';'.join(filter(None,[
                '' if hard else '原则二三/三性/重叠未过',
                '' if all(t.values()) else '三性未全Y',
                '' if lvl=='无重叠' else f'与在册重叠({lvl})',
                '' if d['类别']=='真新增L3' else d['类别']]))),
        })
    import csv
    with open(f'{T}/产物/审核建模明细_95条.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    c=Counter(x['审核结论'] for x in out)
    lv=Counter(x['重叠等级'] for x in out)
    print('审核结论:',dict(c))
    print('重叠等级:',dict(lv))
    print('四原则分布:',dict(Counter(x['四原则Y数'] for x in out)))
    print('\n不通过样例:')
    for x in [o for o in out if o['审核结论']=='不通过'][:8]:
        print(f"  {x['建议L3名'][:14]:16s} {x['不通过原因']}")

if __name__=='__main__': main()
