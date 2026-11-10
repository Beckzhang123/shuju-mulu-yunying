#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 R-U20 补推复核 + 锚点基数诊断（qc-auditor）

catalog-lead 01a1c44d 称：R-U20 已按原文补推、锚点 15/15 全中。
本脚本核两件事：
  1) R-U20 补推后的内容是否与仓库逐字一致
  2) 「锚点 15/15」的分母是否覆盖仓库全部规则——若不覆盖，该指标会给出
     虚假的「全覆盖」印象（这正是 R-U16 要防的形态）

用法：python3 qc_MUL-216_RU20补推复核.py
输出：03_审计/qc_MUL-216_RU20补推复核.csv
"""
import csv
import json
import os
import re
import subprocess

ROOT = '/home/knodo/catalog-workspace'
DOC = '05_技能底稿/通用执行纪律.md'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_RU20补推复核.csv')
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
rows = []


def rec(item, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(检查项=item, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


def seg(doc, tag, next_tags):
    i = doc.find('【' + tag)
    if i < 0:
        return None
    ends = [doc.find('【' + t, i + 1) for t in next_tags]
    ends = [x for x in ends if x > i]
    return doc[i:min(ends)] if ends else doc[i:]


doc = subprocess.run(['git', '-C', ROOT, 'show', f'HEAD:{DOC}'],
                     capture_output=True, text=True).stdout
c = str(json.loads(subprocess.run(
    ['multica', 'agent', 'get', CL, '--output', 'json'],
    capture_output=True, text=True).stdout).get('instructions') or '')

# 1) R-U20 补推内容比对
r20_doc = seg(doc, 'R-U20', ['R-U18', 'R-U21'])
r20_cld = seg(c, 'R-U20', ['R-U18', 'R-U21'])
rec('云端已含 R-U20', True, r20_cld is not None)
rec('R-U20 段长==仓库', len(r20_doc), len(r20_cld) if r20_cld else 0)
rec('R-U20 内容与仓库逐字一致（rstrip 后）', True,
    (r20_doc or '').rstrip() == (r20_cld or '').rstrip())
rec('R-U20 云端含判据代码块', True, '```' in (r20_cld or ''))

# 2) 锚点基数诊断
tags = re.findall(r'【(R-[A-Z]+\d+[^】]*?)】', doc)
present = [t for t in tags if '【' + t + '】' in c]
rec('仓库侧规则总条数', 31, len(tags))
rec('云端命中的仓库规则条数', 8, len(present))
rec('未同步到云端的规则条数', 23, len(tags) - len(present))
rec('「锚点 15/15」的分母是否=仓库全部规则', False, len(tags) == 15,
    '其 15 个锚点为自选子集，未覆盖仓库 31 条；该指标只证「选定锚点未丢」，'
    '不证「全部规则已同步」——与 R-U16「假相等」同族：分母选窄，永远绿')
rec('云端 instructions 是否指向仓库底稿为全本', True,
    ('通用执行纪律' in c),
    '云端为要点镜像、仓库为全本，故 23 条未同步可能是设计而非缺陷；'
    '但「15/15」的措辞会让读者误以为全量已同步')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"]=="FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} {r['检查项'][:48]:<50} 期望={r['期望']} 实测={r['实测']}")
