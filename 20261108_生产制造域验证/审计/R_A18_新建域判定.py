#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A18 新建域判定（可脚本化）：按概念本质关键词匹配归属域。"""
import re
DOMAINS=[
 ('信息科技', r'(电脑|设备|服务器|应用|系统|IT|网络|终端)'),
 ('人力资源', r'(员工|部门|职级|岗位|工作地|考勤|薪酬|人员|组织)'),
 ('生产制造', r'(仓库|库存|调拨|箱号|工厂|生产|装箱|切割|质检|工艺)'),
 ('财务管理', r'(金额|费用|税|凭证|结算|扣费|汇率|发票|账)'),
 ('商品采购', r'(供应商|采购|合同|招标|核价)'),
 ('零售', r'(订单|门店|会员|促销|商品|店铺|导购)'),
]
FK=re.compile(r'(id|编号|ID|编码|表$)', re.I)
def judge(table_cn, fields):
    # 外键/标识字段不参与概念关键词判定（它们是引用，不是概念本身）
    own=[f for f in fields if not FK.search(str(f).strip())]
    text=str(table_cn)+' '+' '.join(str(f) for f in own)
    hits=[]
    for dom,pat in DOMAINS:
        n=len(re.findall(pat, text))
        if n: hits.append((dom,n))
    if not hits: return None, '无匹配→转人工', {}
    hits.sort(key=lambda x:-x[1])
    if len(hits)>1 and hits[0][1]==hits[1][1]: return None, '跨域歧义→转人工', dict(hits)
    return hits[0][0], '自动判定', dict(hits)
if __name__=='__main__':
    print('电脑号表:', judge('电脑号表',['行id','部门ID','员工ID','电脑号','是否有效']))
    print('工作地:', judge('工作地',['工作地id','工作地名称','地址','备注']))
