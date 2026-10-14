#!/usr/bin/env python3
# v8 证据等级批量标注脚本（确定性规则，可复现）
# 规则优先级：D(证据不足) > C(探索/间接) > B(厂商口径) > S(制度标准级) > A(公开可溯源)
import re, sys

SRC = sys.argv[1]
DST = sys.argv[2]

D_PAT = re.compile(r'未检索到|未提供.{0,6}(量化|新鲜度)|未披露量化|未检索到具名客户|未检索到可靠来源')
C_PAT = re.compile(r'探索|试点|PoC|beta|early access|preview|相邻实践')
B_PAT = re.compile(r'厂商口径|厂商披露|官方称|厂商自述|联合方案口径|厂商关联|企业名未披露|厂商发布|(来源为官方)')
S_ORG = re.compile(r'局|部|国务院|委员会|总局|署（|办公室|中国人民银行|中国人民银行|ISO|IEC|W3C|NIST|信通院|中国电子技术标准化研究院|中国电子信息行业联合会|联合会|协会|学会|DAMA|The Open Group|CNCF|Linux 基金会|OWASP|UNESCO|OECD|巴塞尔|EDM Council|CMMI|国家数据局|工业和信息化部|网信办|国家互联网信息办公室|海关总署|税务总局|审计署|统计局|气象局|民航局|档案局|文物局|药监局|医保局|卫生健康委|教育部|科技部|人社部|自然资源部|交通运输部|住房城乡建设部|水利部|应急管理部|国家能源局|铁路局|邮政局|烟草专卖局|林草局|农村农业部|国资委|公安部|最高人民法院|Open Group|Sparx')
_S_CASE_UNUSED = re.compile(r'发布|印发|施行|出台|建成|印发|条例|办法|指引|技术标准|行业标准|国家标准|团体标准|规范（|规范（|数据模型|编码标准')

stats = {'A':0,'B':0,'C':0,'D':0,'S':0}
in_table1 = False
out_lines = []
header_old = '| 编号 | 方向名称 | 核心工作内容 | 关键难点 | 最佳实践代表组织 | 最佳实践代表案例 | 支撑理论 | 价值评估 |'
TITLE_OLD = '**表 1 · 方向画像（八维）**'
TITLE_NEW = '**表 1 · 方向画像（九维）**'
header_new = '| 编号 | 方向名称 | 核心工作内容 | 关键难点 | 最佳实践代表组织 | 最佳实践代表案例 | 支撑理论 | 价值评估 | 证据等级 |'
sep_old = '| --- | --- | --- | --- | --- | --- | --- | --- |'
sep_new = '| --- | --- | --- | --- | --- | --- | --- | --- | --- |'

for line in open(SRC, encoding='utf-8'):
    l = line.rstrip('\n')
    if l.strip() == TITLE_OLD:
        out_lines.append(TITLE_NEW); continue
    if l.strip() == header_old:
        out_lines.append(header_new); in_table1 = True; continue
    if l.strip() == sep_old and in_table1:
        out_lines.append(sep_new); continue
    if in_table1 and l.startswith('|'):
        parts = l.split('|')
        if len(parts) == 10 and re.match(r'\s*\|?\s*[A-O]\d+', l):
            case = parts[6]; org = parts[5]
            if D_PAT.search(case): g = 'D'
            elif C_PAT.search(case): g = 'C'
            elif B_PAT.search(case): g = 'B'
            elif S_ORG.search(org): g = 'S'
            else: g = 'A'
            stats[g] += 1
            out_lines.append(l + f' {g} |')
            continue
        if not l.startswith('| ---'):
            # 离开表1（遇到非数据表格行）
            if not re.match(r'\s*[A-O]\d+', l.replace('|','').strip()):
                in_table1 = False
        out_lines.append(l)
    else:
        if in_table1 and l.strip() and not l.startswith('|'):
            in_table1 = False
        out_lines.append(l)

open(DST, 'w', encoding='utf-8').write('\n'.join(out_lines) + '\n')
total = sum(stats.values())
print(f'标注行数: {total}（应为 341）')
print(f'分布: A={stats["A"]} B={stats["B"]} C={stats["C"]} D={stats["D"]} S={stats["S"]}')
