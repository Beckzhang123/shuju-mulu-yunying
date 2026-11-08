#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R-A17 文本判据（可脚本化）：业务文本字段≥2 → 业务表；用于翻判非业务表结论。"""
import re, sys
BIZ_TEXT=re.compile(r'(问题|名称|描述|意见|诉求|内容|标题)')
GENERIC=re.compile(r'^(备注|说明|remark|description|comment)$', re.I)
def count_biz_text(fields):
    hits=[f for f in fields if f and BIZ_TEXT.search(str(f)) and not GENERIC.match(str(f).strip())]
    return len(hits), hits
def judge(fields):
    n,hits=count_biz_text(fields)
    return ('业务表' if n>=2 else '非业务表/待定'), n, hits
if __name__=='__main__':
    f=['主键','会话ID','对话轮次ID','用户ID','用户名','反馈类型','用户原始问题','解析出的品类名称','删除标识','创建人','创建时间','更新人','更新时间','用户意见']
    print('t_ai_feedback:', judge(f))
