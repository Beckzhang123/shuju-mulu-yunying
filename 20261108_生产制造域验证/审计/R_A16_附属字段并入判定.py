#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A16 附属配置并入判定（可脚本化）：主体占比≥60% 且 附属字段<3 → 并入宿主。"""
import re
AUDIT=re.compile(r'(创建人|创建时间|更新人|更新时间|修改人|修改时间|建档人|建档时间|备注|排序|delete|status)')
def judge(main_fields, attach_fields, all_fields):
    biz=[f for f in all_fields if not AUDIT.search(str(f))]
    if not biz: return '无法判定', 0.0
    ratio=len(main_fields)/len(biz)
    merge = ratio>=0.6 and len(attach_fields)<3
    return ('并入宿主(扩属性)' if merge else '考虑独立建实体'), round(ratio,2)
if __name__=='__main__':
    main=['品牌编号','品牌名称','实际包含的品牌编码','实际包含的品牌名称']
    attach=['白名单上限份数','每份白名单上限条数']
    allf=main+attach+['创建人','创建时间','更新人','更新时间','备注','排序']
    print('por_edcp_brand_main:', judge(main,attach,allf))
