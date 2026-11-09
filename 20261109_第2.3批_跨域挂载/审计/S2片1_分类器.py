#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片1 双分类器：R-A21 挂载处置四分类（表名/中文名）＋ R-A19 文本判据分层（字段形态）。
按 R-A34 仲裁两分类器分歧。判据出处：
  R-A21 = 05_技能底稿/命名治理规则.md §R-A21（华为六分类映射）
  R-A19 = 05_技能底稿/命名治理规则.md §R-A19（四层，命中即止）
  R-A34 = 05_技能底稿/自动裁定规则集.md §七
"""
import re, json, csv

# 名称信号（仅候选，须字段形态复核确认——skill §4.2 硬纪律：严禁只凭表名）
EXCLUDE_PATS = [
 (r'(日志|在线历史|_history$|history_)', 'TECH-日志'),
 (r'(临时|备份表|迁移表|stop_capture|(^|_)tmp(_|\d|$)|temp_)', 'AUX-临时/迁移'),
 (r'(sequence|序列号表|序列表)$|(^|_)sequence(_|$)', 'TECH-序列'),
 (r'(附件表|_file$|file_info)', 'AUX-附件'),
 (r'(中间表|_mid$)', 'AUX-中间表'),
]
REPORT_EN = re.compile(r'((^|_)(STA|SNAP|FACT|RP|REPORT|BI)(_|$)|汇总|日结|简报|^RP_|^BI_)', re.I)
REPORT_CN = re.compile(r'(报表|统计|汇总|快照|简报|日结|月结|底稿|利润表|资产负债表|现金流量表|损益表|余额表)')
RULE_EN   = re.compile(r'(VALUE_CONF|DICT|PARAM|RULE|^SYS_|MODULE_|FMDM|RSV|_conf$|_confg$)', re.I)
RULE_CN   = re.compile(r'(配置|字典|参数|规则|设置|权限|角色|菜单)')

def r_a21(cn, en):
    name = f'{cn or ""} {en or ""}'
    for pat, why in EXCLUDE_PATS:
        if re.search(pat, name, re.I): return 'EXCLUDE', why
    if REPORT_EN.search(str(en or '')) or REPORT_CN.search(str(cn or '')): return 'T1', '报告数据'
    if RULE_EN.search(str(en or '')) or RULE_CN.search(str(cn or '')): return 'T2', '规则/配置数据'
    return 'NORMAL', '业务事实/主数据'

# R-A19 四层（字段形态）
NOTICE = re.compile(r'(公告|通知|消息|message|announcement)', re.I)
TXT_L3 = re.compile(r'(内容|正文|问题|意见|诉求|标题)')
TXT_L3_EXCL = re.compile(r'(备注|说明)')
TXT_L2_CN = re.compile(r'(名称|编码|标题)')
TXT_L2_EXCL = re.compile(r'(备注|说明)')

def r_a19(cn, en, fields_cn):
    """fields_cn = 补全后字段中文名列表"""
    name = f'{cn or ""} {en or ""}'
    # L1 系统通知类
    if NOTICE.search(name): return '非业务表', 'L1-系统通知类'
    # L2 受控标识≥3（名称/编码/标题 且非备注说明）
    n2 = sum(1 for f in fields_cn if TXT_L2_CN.search(f or '') and not TXT_L2_EXCL.search(f or ''))
    if n2 >= 3: return '业务表', 'L2-受控标识≥3'
    # L3 自由长文≥1
    n3 = sum(1 for f in fields_cn if TXT_L3.search(f or '') and not TXT_L3_EXCL.search(f or ''))
    if n3 >= 1: return '业务表', 'L3-自由长文≥1'
    return '非业务表', 'L4-其余'

def r_a19_report(cn, en):
    """R-A20/R-A21 报告数据前置层（L1.5）：表名/中文名命中报告词即判报告数据"""
    if REPORT_EN.search(str(en or '')) or REPORT_CN.search(str(cn or '')): return True
    return False

def arbitrate(a21, a19):
    """R-A34 仲裁"""
    if a21 == 'EXCLUDE' and a19 == '业务表':   return 'NORMAL', 'R-A34 RC1（EXCLUDE↔业务→保守取业务）'
    if a21 == 'NORMAL'  and a19 == '非业务表': return 'NORMAL', 'R-A34 RC2（R-A19 仅信号不裁决）'
    if a21 == 'NORMAL'  and a19 == '报告数据表(T1)': return 'T1', 'R-A34 RC3（报告信号强→T1）'
    return a21, '一致'

if __name__ == '__main__':
    import sys
    import os
    ROOT='/home/knodo/catalog-workspace'
    tabs = json.load(open(f'{ROOT}/20261109_第2.3批_跨域挂载/审计/S2片1_备料.json', encoding='utf-8'))
    out = []
    for t in tabs:
        cn, en = t['cn'], t['table']
        fcn = [f[1] for f in t['fields']]
        a21, why21 = r_a21(cn, en)
        rep = r_a19_report(cn, en)
        if rep:
            a19, why19 = '报告数据表(T1)', 'L1.5-报告数据'
        else:
            a19, why19 = r_a19(cn, en, fcn)
        final, basis = arbitrate(a21, a19)
        out.append({'db': t['db'], 'table': en, 'cn': cn, 'a21': a21, 'why21': why21,
                    'a19': a19, 'layer': why19, 'final': final, 'basis': basis})
    json.dump(out, open(f'{ROOT}/20261109_第2.3批_跨域挂载/审计/S2片1_分类结果.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
    from collections import Counter
    print('R-A21:', Counter(x['a21'] for x in out))
    print('R-A19:', Counter(x['a19'] for x in out))
    print('终裁:', Counter(x['final'] for x in out))
    print('仲裁依据:', Counter(x['basis'] for x in out))
    for x in out:
        if x['basis'] != '一致':
            print('  ARB', x['db']+'.'+x['table'], x['cn'], x['a21'], x['a19'], '->', x['final'], x['basis'])
