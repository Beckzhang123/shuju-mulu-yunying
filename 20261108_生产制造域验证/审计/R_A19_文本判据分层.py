#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A19 文本判据分层（可脚本化）：L1系统通知→非业务；L2受控标识≥5→业务；L3自由长文≥1→业务；L4其余→非业务。"""
import re
NOTICE=re.compile(r'(公告|通知|消息|message|announcement)', re.I)
IDENT=re.compile(r'(名称|编码|标题)')
FREETEXT=re.compile(r'(内容|正文|问题|意见|诉求|标题)')
GENERIC=re.compile(r'^(备注|说明|remark|description|comment)$', re.I)
def judge(table_cn, table_en, fields):
    name=str(table_cn or '')+' '+str(table_en or '')
    biz=[f for f in fields if f and not GENERIC.match(str(f).strip())]
    ident=[f for f in biz if IDENT.search(str(f))]
    free=[f for f in biz if FREETEXT.search(str(f))]
    if NOTICE.search(name):
        return '非业务表','L1-系统通知类',{'标识':len(ident),'长文':len(free)}
    if len(ident)>=5:
        return '业务表','L2-受控标识≥5',{'标识':len(ident),'长文':len(free)}
    if len(free)>=1:
        return '业务表','L3-自由长文≥1',{'标识':len(ident),'长文':len(free)}
    return '非业务表','L4-其余',{'标识':len(ident),'长文':len(free)}
if __name__=='__main__':
    cases=[
     ('excel生成原始岗位表','por_automate_position_info',['主键','本部编码','系统名称','岗位名称','一级部门','二级部门','三级部门','岗位级别','品牌名称','大区名称','电商渠道名称','管理城市名称','利润指标','创建时间']),
     ('公告表','uc_announcement',['ID','标题','公告内容','公告日期','状态','建档人','建档时间','备注']),
     ('用户收藏夹','uc_favorite',['ID','用户编码','模块名称','链接地址','分组名称','建档人','建档时间','备注']),
     ('AI解读用户反馈表','t_ai_feedback',['主键','会话ID','用户ID','反馈类型','用户原始问题','解析出的品类名称','用户意见']),
    ]
    for cn,en,f in cases: print(f'{cn:20s} → {judge(cn,en,f)}')
