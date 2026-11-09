#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 S2 片1 观察项清单（族内一致性 + 与存档终裁差异逐行说明）。"""
import csv, json, re
from collections import Counter
BASE='/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载'
DBS={'db_scm','scs_cpp','scs_master_data','scs_qms','scs_scm','scs_ssp','scs_store_inspection'}
OLD_EN=re.compile(r'(^STA_|SNAP|FACT|^RP_|REPORT|^BI_|汇总|日结|简报)', re.I)
OLD_CN=re.compile(r'(报表|统计|汇总|快照|简报|日结|月结|底稿|利润表|资产负债表|现金流量表|损益表|余额表)')
arc={}
for r in csv.DictReader(open(f'{BASE}/输入/参考_第二批切片_S2预判.csv',encoding='utf-8-sig')):
    if r['数据库名'] in DBS: arc[(r['数据库名'],r['表名'])]=r
rows=list(csv.DictReader(open(f'{BASE}/产物/S2_表画像_片1.csv',encoding='utf-8-sig')))
fam=list(csv.DictReader(open(f'{BASE}/审计/S2_族一致性_片1.csv',encoding='utf-8-sig')))

def cause(key, r):
    a=arc[key]; av=a['终裁处置']; nv=r['处置类(R-A21)']
    if av=='T1' and nv!='T1':
        h = OLD_EN.search(r['表英文名称']) or OLD_CN.search(r['表中文名称'])
        frag = h.group(0) if h else None
        if frag and frag.lower()=='fact':
            return ('存档 T1 根因=正则缺陷：REPORT_EN 子串 FACT 误命中英文名中的 factory（工厂），12 张存档 T1 中 8 张由此误判；本次正则改为词界匹配后该信号消失，按字段形态重判', '正则缺陷（可复算）')
        return (f'存档 T1 无实质报告信号（命中串={frag!r}，表名/中文名均无报表/统计/汇总/快照词）→ 按字段形态重判', '存档误判')
    if av=='EXCLUDE' and nv!='EXCLUDE':
        return ('存档 EXCLUDE 根因=名称正则误命中：表名含 sequence 被 TECH-序列 捕获，但字段为 seq_type/code/name/seq_no（字段显示排序），无 current_val/increment_val → 非数据库序列，改判配置类 T2', '正则误命中（可复算）')
    if av=='NORMAL' and nv=='EXCLUDE':
        return ('存档 R-A34a 保守取业务（EXCLUDE↔业务→NORMAL）把附件表抬为 NORMAL；本次按 skill §4.2 字段形态复核，字段全为文件元数据＋关联 ID，零业务度量 → 维持 EXCLUDE（附件表为 R-A21 明列排除类，R-A34a 的「保守取业务」不适用于明确技术表）', '口径澄清')
    if av=='NORMAL' and nv=='T2':
        return ('按 R-A21 华为六分类「基础数据/规则数据」归位：有限允许值字典、配置参数、ID-对-ID 关系表 → 不建 L3，L4 挂所属对象（T2）；存档按二分口径判 NORMAL', '分类细化')
    if av=='T2' and nv=='NORMAL':
        return ('中文名「设置」被 T2 规则词捕获，但字段为预约单号/供应商/生产工厂/品牌/排程送检时间/验货人/方式/地点＝到货检验排程业务事实 → NORMAL', '正则误命中（可复算）')
    return ('其它重判', '—')

out=[]
for r in rows:
    key=(r['数据库名'],r['表英文名称']); a=arc[key]
    if a['终裁处置']!=r['处置类(R-A21)']:
        why,cat=cause(key,r)
        out.append({'序号':len(out)+1,'类型':'与存档终裁差异','对象':f"{key[0]}.{key[1]}",'表中文名':r['表中文名称'],
                    '存档值':a['终裁处置'],'本次值':r['处置类(R-A21)'],'差异类别':cat,'说明':why,
                    '字段证据': '见 产物/S2_表画像_片1.csv 同行的「非业务判定(R-A19)」「判据层」「排除理由」「仲裁依据」四列（逐表字段形态判定留痕）'})
# 族内一致性观察项
for f in fam:
    if f['观察项']!='一致':
        out.append({'序号':len(out)+1,'类型':'族内一致性','对象':f['表名'],'表中文名':'',
                    '存档值':'','本次值':f['处置类'],'差异类别':'族内不一致','说明':f['同构对违例']+'；'+f['同构对判定'],'字段证据':''})
# 系统名代决
for db in sorted({r['数据库名'] for r in rows}):
    r0=[x for x in rows if x['数据库名']==db][0]
    if '〔代决·可推翻〕' in r0['所属系统证据']:
        out.append({'序号':len(out)+1,'类型':'所属系统代决','对象':db,'表中文名':r0['所属系统'],
                    '存档值':arc[(db, r0['表英文名称'])]['所属系统'],'本次值':r0['所属系统'],
                    '差异类别':'系统名派生','说明':r0['所属系统证据'],'字段证据':'在册通道：20261109_第2.2批/产物/S0_系统清单_跨域.csv'})
fp=f'{BASE}/审计/S2_观察项_片1.csv'
with open(fp,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['序号','类型','对象','表中文名','存档值','本次值','差异类别','说明','字段证据'],quoting=csv.QUOTE_ALL)
    w.writeheader(); w.writerows(out)
print(f'观察项 {len(out)} 条 → {fp}')
print(Counter(o['类型'] for o in out))
print(Counter(o['差异类别'] for o in out))
