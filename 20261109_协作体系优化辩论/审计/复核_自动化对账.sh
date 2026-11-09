#!/usr/bin/env bash
# 全自动化目标对账 数字复算（2026-11-09，基线 8add77e）
set -u
cd "$(dirname "$0")/../.." || exit 1
python3 - <<'EOF'
import openpyxl,glob,csv,collections,subprocess,os
print("== ③ L5 填充率（全部历史件）")
tot=fill=0
for p in sorted(glob.glob('2026110*/产物/**/③*.xlsx',recursive=True)):
    ws=openpyxl.load_workbook(p,read_only=True,data_only=True).worksheets[0]
    rows=list(ws.iter_rows(values_only=True)); h=[str(x) for x in rows[0]]
    i=[k for k,x in enumerate(h) if 'L5逻辑属性名称' in x]
    if i:
        f=sum(1 for r in rows[1:] if r[i[0]]); tot+=len(rows)-1; fill+=f
        print(f'  {p.split("/")[-1]}: {f}/{len(rows)-1}')
print(f'  合计 {fill}/{tot} = {fill/tot:.2%}')
print("== 模板填充率（生产制造 S8）")
for p in sorted(glob.glob('20261108_生产制造域验证/产物/S8_*.xlsx')):
    wb=openpyxl.load_workbook(p,read_only=True,data_only=True)
    for ws in wb.worksheets:
        rows=list(ws.iter_rows(values_only=True))
        if not rows or len(rows)<2: continue
        h=[str(x) for x in rows[0]]
        if '字段类型' in h:
            i=h.index('字段类型'); f=sum(1 for r in rows[1:] if i<len(r) and r[i])
            print(f'  {os.path.basename(p)}[{ws.title}] 字段类型 {f}/{len(rows)-1}')
print("== 暂缓原因分布（财务域）")
rows=list(csv.DictReader(open('20261106_财务管理域全流程/产物/收官/暂缓清单_财务管理.csv',encoding='utf-8-sig')))
c=collections.Counter(r['原因分类'] for r in rows)
for k,v in c.most_common(): print(f'  {k}: {v} ({v/len(rows):.2%})')
print('  总', len(rows))
print("== S7 三档（生产制造）")
for r in csv.DictReader(open('20261108_生产制造域验证/产物/S7_三档明细_生产制造.csv',encoding='utf-8-sig')):
    print('  ',r['档位'],r['行数'],r['规则编号'])
EOF
echo "== 平台导入反馈闭环（期望 0 条真实记录）"
grep -rn '导入失败\|被平台拒绝\|OA退回' --include='*.md' --include='*.csv' . 2>/dev/null | grep -v 20261109_协作 | grep -vc '_Import_Error\|Import_Error' || true
