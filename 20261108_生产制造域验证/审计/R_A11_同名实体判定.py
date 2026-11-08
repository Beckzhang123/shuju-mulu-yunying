#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A11 零属性重合的同名实体判定（可脚本化）：S_attr=Jaccard，S_name=归一化包含关系。"""
import re
PREFIX=re.compile(r'^(hr|edcp|bip|cbs|por|uc|itg|t_|bl_)', re.I)
SUFFIX=re.compile(r'(主表|从表|明细表|表|信息|数据)$')
def norm_name(n):
    x=str(n or '').strip()
    x=SUFFIX.sub('', x)
    x=PREFIX.sub('', x)
    return x.strip()
def s_name(a,b):
    na,nb=norm_name(a),norm_name(b)
    if not na or not nb: return '弱'
    if na==nb: return '强'
    if na in nb or nb in na: return '强'
    # 去掉常用词后再比
    na2=re.sub(r'(管理|配置|基础|档案)','',na); nb2=re.sub(r'(管理|配置|基础|档案)','',nb)
    if na2 and nb2 and (na2==nb2 or na2 in nb2 or nb2 in na2): return '中'
    return '弱'
def s_attr(fields, attrs):
    A=set(str(f).strip() for f in fields if str(f).strip())
    B=set(str(a).strip() for a in attrs if str(a).strip())
    if not A or not B: return 0.0
    return len(A&B)/len(A|B)
def decide(fields, attrs, src_name, cat_name):
    sa=s_attr(fields,attrs); sn=s_name(src_name,cat_name)
    if sa>=0.8: return 'suggest_reuse','自动复用',sa,sn
    if sa<0.3 and sn=='强': return 'suggest_reuse_expand','自动复用+扩属性(报备)',sa,sn
    if sa<0.3: return 'manual','转人工(H2)',sa,sn
    return 'manual','转人工(H5属性半重合)',sa,sn
if __name__=='__main__':
    # 首例验证
    hr_attrs=['职级方案','BOID','职级顺序号','编码','启用状态','描述','简称','FJOBLEVELID','FSEQ','名称']
    itg=['职级ID','职级编号','职级名称','职级类型','最低工资级','最高工资级','最低工资等','最高工资等','备注','职级层级']
    r=decide(itg, hr_attrs, '职级表', 'HR职级')
    print('itg_dutylevel vs HR职级 →', r)
