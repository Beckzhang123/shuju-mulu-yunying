#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A12 事务表拆分判定（可脚本化）：三判据任一成立即拆。"""
import re
ACTION={'入库':['入库','收货','领用'],'出库':['出库','发货','报废','退回'],'调拨':['调拨'],'盘点':['盘点']}
PUBLIC=re.compile(r'(单据编号|单号|单据状态|状态|创建人|创建时间|修改人|修改时间|审核人|审核时间|行id|主键|备注|数据同步标志|记录更新时间)')
def action_of(name):
    for k,ws in ACTION.items():
        if any(w in str(name) for w in ws): return k
    return None
def biz_fields(fields):
    return {f for f in fields if f and not PUBLIC.search(str(f))}
def decide(t1, f1, sys1, t2, f2, sys2):
    r={}
    a1,a2=action_of(t1),action_of(t2)
    r['①业务动作不同'] = bool(a1 and a2 and a1!=a2)
    r['②责任主体不同'] = bool(sys1 and sys2 and sys1!=sys2)
    b1,b2=biz_fields(f1),biz_fields(f2)
    r['③从表业务字段不同'] = bool(b1 and b2 and len(b1&b2)==0)
    return ('拆为两个实体' if any(r.values()) else '合并为一个实体'), r, (b1,b2)
if __name__=='__main__':
    in_f=['行id','单据编号','单号类型','单据状态','事业部编号','货主编号','仓库编号','入库类型','创建人','创建时间','修改人','修改时间','审核人','审核时间']
    out_f=['行id','单据编号','单号类型','单据状态','事业部编号','货主编号','仓库编号','出库类型','创建人','创建时间','修改人','修改时间','审核人','审核时间']
    in_d=['行id','单据编号','产品ID','尺码','小类','基本类型','入库储位','入库数量','备注','记录更新时间','数据同步标志']
    out_d=['行id','单据编号','产品ID','尺码','小类','基本类型','出库储位','当前库存','出库数量','备注','记录更新时间','数据同步标志']
    print('主表:', decide('福利鞋包入库单主表',in_f,'入库模块','福利鞋包出库单主表',out_f,'出库模块'))
    print('从表:', decide('福利鞋包入库单从表',in_d,'入库模块','福利鞋包出库单从表',out_d,'出库模块'))
