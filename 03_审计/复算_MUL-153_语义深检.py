#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-153 B 语义深检：delta 面全量 + 漏检探形扫描 + 载体一致性"""
import csv, os, re, sys, openpyxl

ROOT = sys.argv[1]
T = '20261109_第2.2批_跨域挂载'
NEW = os.path.join(ROOT, 'x4bc7af0', T)

def load(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

d = load(os.path.join(NEW, '产物/S1_注释补全.csv'))
t = load(os.path.join(NEW, '产物/S1_表级中文名_72行.csv'))

print('=== 1. 载体 xlsx vs csv 一致性 ===')
wb = openpyxl.load_workbook(os.path.join(NEW, '产物/S1_注释补全_机械面载体.xlsx'), data_only=True)
print('sheets:', wb.sheetnames)
for sheet, ref in (('S1字段级758行', d), ('S1表级72行', t)):
    ws = wb[sheet]
    rows = list(ws.values)
    h = [str(c) if c is not None else '' for c in rows[0]]
    body = rows[1:]
    bad = 0
    for i, r in enumerate(ref):
        vals = ['' if v is None else str(v) for v in body[i]]
        rec_ = dict(zip(h, vals))
        for c in h:
            if c in r and r[c] != rec_.get(c, ''):
                bad += 1
    print(f'{sheet}: 载体行={len(body)} csv行={len(ref)} 单元格不一致={bad}')

print('\n=== 2. 漏检探形扫描（超出 qc C-6 正则的可能陷阱）===')
extra = {
    '含"默认"未命中正则': r'默认',
    '含"选"/"取值"枚举说明': r'选\d|取值[:：]|\d表示|\d代表',
    '括号内枚举': r'[（(]\s*\d+\s*[-－—]\s*[^\s）)]+[，,]\s*\d+',
    '英文缩写混入中文': r'[一-龥][A-Za-z]{2,}|[A-Za-z]{2,}[一-龥]',
    '异常标点': r'[？?。]{1,}',
    '歧义占位': r'待补|TODO|暂无|无意义|N/A',
}
for name, pat in extra.items():
    hits = [r for r in d if re.search(pat, r['字段中名'])]
    marked = [r for r in hits if '源注释可疑' in r['备注']]
    print(f'{name}: 命中={len(hits)} 已留痕={len(marked)}')
    for r in hits[:6]:
        print('   ', r['表名'] + '.' + r['字段英文名'], '=', repr(r['字段中名']), '| 备注留痕' if '源注释可疑' in r['备注'] else '| 无')

print('\n=== 3. delta 14 行逐行人工判据（分类正确性）===')
DUP = re.compile(r'期期|年年|月月|日日')
ENUM = re.compile(r'默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$')
sus = [r for r in d if DUP.search(r['字段中名']) or ENUM.search(r['字段中名'])]
for r in sus:
    kind = '叠字' if DUP.search(r['字段中名']) else '取值说明混入'
    note_kind = '叠字' if '(叠字)' in r['备注'] else ('取值说明混入' if '(取值说明混入)' in r['备注'] else '?')
    flag = 'OK' if kind == note_kind else 'MISMATCH'
    print(f'  [{flag}] {r["表名"]}.{r["字段英文名"]} 判={kind} 注={note_kind} val={r["字段中名"]!r}')

print('\n=== 4. 表级 2 表留痕语义核对 ===')
for name in ('market_vm_zone_month', 'market_vm_zone_year'):
    r = [x for x in t if x['表名'] == name][0]
    print(f'  {name} | {r["表中文名"]} | 备注={r["备注"][:120]}')
