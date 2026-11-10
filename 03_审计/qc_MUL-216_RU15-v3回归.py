#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 R-U15 v3 判据独立回归 + 边界试探（qc-auditor）

背景：catalog-lead cd44571 落 R-U15 v3：
        is_aux = lambda f: ('自证件' in f) or f.endswith('.py')
        B4 = {f for f in ④ if not is_aux(f)}; B5 = {f for f in ⑤ if not is_aux(f)}
        assert B4 == B5; assert any('自证件' in f for f in ⑤)

本席独立复跑其五用例，并试探其未覆盖的边界。

用法：python3 qc_MUL-216_RU15-v3回归.py
输出：03_审计/qc_MUL-216_RU15-v3回归.csv
"""
import csv
import os

ROOT = '/home/knodo/catalog-workspace'
OUT = os.path.join(ROOT, '03_审计', 'qc_MUL-216_RU15-v3回归.csv')

rows = []


def is_aux(f):
    return ('自证件' in f) or f.endswith('.py')


def v3(d4, d5):
    B4 = {f for f in d4 if not is_aux(f)}
    B5 = {f for f in d5 if not is_aux(f)}
    biz = (B4 == B5)
    cert = any('自证件' in f for f in d5)
    return biz and cert, sorted(B4 - B5), sorted(B5 - B4), cert


def rec(tag, case, expect, actual, note=''):
    ok = str(expect) == str(actual)
    rows.append(dict(组=tag, 用例=case, 期望=expect, 实测=actual,
                     结论='PASS' if ok else 'FAIL', 备注=note))


# ── 五用例（其回归表逐条独立复算）────────────────────────────
D4_REAL = {'S7_挂载方案.csv', 'S7_挂载方案_三档.xlsx', 'S7_视图1_目录全景.md',
           'S7_视图2_L4×物理表明细.csv', 'S7_挂载目录输入.csv',
           'S7_挂载目录输入_字段信息.csv', 'S5_属性级归属明细.csv',
           'S5_逻辑模型_L4归并.csv', 'S7_执行脚本.py', 'S7_自证件.csv'}
D5_REAL = {'S7_挂载方案.csv', 'S7_挂载方案_三档.xlsx', 'S7_视图1_目录全景.md',
           'S7_视图2_L4×物理表明细.csv', 'S7_挂载目录输入.csv',
           'S7_挂载目录输入_字段信息.csv', 'S5_属性级归属明细.csv',
           'S5_逻辑模型_L4归并.csv', 'S7_增量自证件.csv', 'S7_执行脚本.py'}

# 用例1：现行 MUL-233（④⑤ 均已含 S5 两件 —— 附四修订后）
r = v3(D4_REAL, D5_REAL)
rec('五用例', '①MUL-233 现行集（④⑤同含 S5 两件）', True, r[0],
    f'only_in_4={r[1]} only_in_5={r[2]}；catalog-lead 表内记 False 用的是修订前旧集')

# 用例1b：修订前旧集（④无 S5、⑤有 S5）—— 这是其表内那一行的真实所指
D4_OLD = {f for f in D4_REAL if not f.startswith('S5_')}
r1b = v3(D4_OLD, D5_REAL)
rec('五用例', '①b MUL-233 修订前旧集（④缺 S5）', False, r1b[0],
    f'only_in_5={r1b[2]}')

rec('五用例', '②格式正确 A', True, v3({'a', 'b'}, {'a', 'b', 'X_自证件.csv', 's.py'})[0])
rec('五用例', '③格式正确 B（两自证件齐）', True,
    v3({'a'}, {'a', 'S7_自证件.csv', 'S7_增量自证件.csv', 's.py'})[0])
rec('五用例', '④真漏交（④有 c ⑤无）', False,
    v3({'a', 'c.csv'}, {'a', 'X_自证件.csv'})[0],
    f'only_in_4={v3({"a","c.csv"},{"a","X_自证件.csv"})[1]}')
rec('五用例', '⑤无自证件', False, v3({'a'}, {'a'})[0])

# ── 边界试探（其五用例未覆盖）──────────────────────────────
r_e1 = v3({'a', 'S7_自证件.csv'}, {'a', 'S7_增量自证件.csv'})
rec('边界', 'E1 ④写存量自证件名、⑤用增量自证件名', '不应通过',
    '通过' if r_e1[0] else '不通过',
    '两件不同名，剔 aux 后业务集相等 → 判 True；但「交付面写哪个自证件」仍未验')

r_e2 = v3({'a', 's.py'}, {'a', 'X_自证件.csv'})
rec('边界', 'E2 ⑤漏脚本（④有 s.py）', '应报漏交',
    '漏检' if r_e2[0] else '报漏交',
    '脚本被 is_aux 剔出两侧 → 漏脚本不报')

r_e3 = v3({'etl.py'}, {'etl.py', 'X_自证件.csv'})
rec('边界', 'E3 业务产物本身是 .py', '不应被当辅助件',
    '被当辅助件剔除' if r_e3[0] else '正常',
    'is_aux 以 .py 结尾判辅助，若交付物本身就是 py 脚本则误剔')

rec('边界', 'E4 ④写区间式（如「S7 面 8 文件」）', '无法成集→应拒发',
    '需人工解析', '规则已要求显式清单，但判据式无法机械检出区间式')

print(f'共 {len(rows)} 项｜FAIL {sum(1 for r in rows if r["结论"] == "FAIL")}')
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['组', '用例', '期望', '实测', '结论', '备注'])
    w.writeheader()
    w.writerows(rows)
for r in rows:
    print(f"  {r['结论']:4s} [{r['组']}] {r['用例'][:40]:<42} 期望={r['期望']} 实测={r['实测']}")
