#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A14 关系表多对多判定（可脚本化）：零度量 + 双方外键均非唯一 → 独立成实体。"""
PUBLIC=re.compile if False else None
import re
PUB=re.compile(r'(主键|id$|创建人|创建时间|记录创建人|记录创建时间|更新人|更新时间|修改人|修改时间|记录更新人|记���更新时间|删除标识|删除标志|备注|时间戳)')
def judge(fields, left_vals, right_vals):
    biz=[f for f in fields if not PUB.search(str(f))]
    fk=[f for f in biz if re.search(r'(箱号|工厂|商家|仓库|品牌|项目)', str(f))]
    zero_metric = not any(re.search(r'(金额|数量|价格|税额|费率|比例)', str(f)) for f in biz)
    l_dup = len(left_vals)!=len(set(left_vals))
    r_dup = len(right_vals)!=len(set(right_vals))
    many2many = zero_metric and l_dup and r_dup
    return ('独立成实体' if many2many else '可作单侧属性'), {'零度量':zero_metric,'左外键有重复':l_dup,'右外键有重复':r_dup,'业务字段':biz}
if __name__=='__main__':
    f=['主键','箱号','工厂编码','工厂名称','工厂简称','删除标识','备注','记录创建人','记录创建时间','记录更新人','记录更新时间']
    print(judge(f, ['BX001','BX001','BX002'], ['F01','F02','F01']))
