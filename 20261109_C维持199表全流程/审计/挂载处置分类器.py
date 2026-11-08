#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""挂载处置分类器（R-A21·华为六分类映射，2026-11-08）
四类处置：EXCLUDE 技术表排除 / T1 报告数据挂靠 / T2 规则配置挂靠 / NORMAL 正常挂载
核心修正：华为"不视为业务对象"= 不建 L3，≠ 不挂载；排除面仅限无业务归属的技术表。
"""
import re
# ① 仅这类才算"排除"（无业务归属的技术表）
EXCLUDE=[
 (r'(日志|在线历史|_log$|history|时间戳表)', 'TECH-日志'),
 (r'(临时|备份|_bk|_2022\d{3}|迁移表|stop_capture)', 'AUX-临时/迁移'),
 (r'(sequence|序列号表|序列表)', 'TECH-序列'),
 (r'(附件表|_file$|file_info)', 'AUX-附件'),
 (r'(中间表|_tmp|temp_)', 'AUX-中间表'),
]
# ② 报告数据（T1）：业务表，不建 L3，L4 挂所述对象
REPORT_EN=re.compile(r'(^STA_|SNAP|FACT|^RP_|REPORT|^BI_|汇总|日结|简报)', re.I)
REPORT_CN=re.compile(r'(报表|统计|汇总|快照|简报|日结|月结|底稿|利润表|资产负债表|现金流量表|损益表|余额表)')
# ③ 规则/配置数据（T2）：业务表，不建 L3，L4 挂所属对象
RULE_EN=re.compile(r'(VALUE_CONF|DICT|PARAM|RULE|^SYS_|MODULE_|FMDM|RSV|_conf$)', re.I)
RULE_CN=re.compile(r'(配置|字典|参数|规则|设置|权限|角色|菜单)')
def classify(table_cn, table_en):
    name=f'{table_cn} {table_en}'
    for pat,why in EXCLUDE:
        if re.search(pat, name, re.I): return 'EXCLUDE', why
    if REPORT_EN.search(str(table_en or '')) or REPORT_CN.search(str(table_cn or '')):
        return 'T1', '报告数据'
    if RULE_EN.search(str(table_en or '')) or RULE_CN.search(str(table_cn or '')):
        return 'T2', '规则/配置数据'
    return 'NORMAL', '业务事实/主数据'
if __name__=='__main__':
    for cn,en in [('统计基础表：本部品牌','BI_REPORT_AREA'),('仓库存量日志','x_log'),('角色数据权限','por_privilege_info'),
                  ('仓库表','TBL_IIF_WAREHOUSE'),('职级表','itg_dutylevel'),('用户收藏夹','uc_favorite'),('利润表','lrb')]:
        print(f'{cn:14s} → {classify(cn,en)}')
