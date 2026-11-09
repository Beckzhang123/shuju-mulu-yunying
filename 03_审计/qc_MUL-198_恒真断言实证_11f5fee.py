#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-198 恒真断言实证（qc-auditor 2026-11-10·R-2／总纲 §3 铁律1）
对 11f5fee 的 A11／A14 两条断言做注入反证：破坏被检对象后结论是否仍 PASS。
独立于执行席脚本，按源码原式复现。
"""
import csv, collections, os
T = '/home/knodo/catalog-workspace/20261109_第2.2批_跨域挂载'
rows = list(csv.DictReader(open(os.path.join(T, '产物/S7_挂载方案.csv'), encoding='utf-8-sig')))

def a14(rs):
    """源码原式：task('A14 四档并集==72', sum(tiers.values())==72)"""
    return sum(collections.Counter(r['置信度档'] for r in rs).values()) == 72

def a11(rs):
    """源码原式：nc=plan.groupby(['数据库名','表英文名称']).size(); max(nc)==1 and len(nc)==72"""
    nc = collections.Counter((r['数据库名'], r['表英文名称']) for r in rs)
    return max(nc.values()) == 1 and len(nc) == 72

print('【A14】原式 sum(档位计数)==72')
print('  原样     :', a14(rows))
inj = [dict(r) for r in rows]
for r in inj[:5]:
    r['置信度档'] = '胡说档'          # 注入 1：枚举越界 5 行
for r in inj[5:9]:
    r['置信度档'] = ''                # 注入 2：4 行档位清空
print('  注入后   :', a14(inj), ' 档位取值 =', dict(collections.Counter(r['置信度档'] for r in inj)))
print('  ⇒ 结论：A14 恒真。档位计数之和恒等于行数 72，与「四档并集是否恰为法定四档」'
      '（即枚举越界/漏档/分档错配）无关。断言标题所述对象（并集）从未被校验。')

print('\n【A11】原式 max(每物理键行数)==1 且 键数==72')
print('  原样     :', a11(rows))
inj2 = [dict(r) for r in rows]
inj2[0]['挂载通道'] = '并列候选 A'    # 注入：制造候选并列面
inj2[0]['置信度分'] = '60'
print('  注入后   :', a11(inj2), '（候选并列面已注入）')
print('  ⇒ 结论：A11 恒真。nc 统计的是「同一物理键出现几行」，'
      'A2 已断言键唯一 ⇒ 恒为 1；「每表候选数」这一被检量在代码里从未被计数，'
      '故 S5 若出现 2 个并列候选 L4，本断言仍 PASS。')
print('\n两式均为 R-2／总纲 §3 铁律1 所列「恒真式断言＝未断言」。')
