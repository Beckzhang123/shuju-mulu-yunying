#!/usr/bin/env bash
# 两轮辩论归纳 补充核查（2026-11-09，基线 f3a02cb）
set -u
cd "$(dirname "$0")/../.." || exit 1
python3 - <<'EOF'
import openpyxl,csv,glob,collections,os,re

print("== 1. 全仓暂缓聚合")
tot=0; bycal=collections.Counter(); files=0
for p in glob.glob('2026110*/**/*暂缓*.csv',recursive=True):
    try: rows=list(csv.DictReader(open(p,encoding='utf-8-sig')))
    except Exception: continue
    if not rows: continue
    files+=1; tot+=len(rows)
    if '原因分类' in rows[0]:
        for r in rows: bycal[r['原因分类']]+=1
s=sum(bycal.values())
tmiss=sum(v for k,v in bycal.items() if '类型外源' in k)
print(f"  文件 {files} 个 / 总行 {tot}")
for k,v in bycal.most_common(6): print(f"   {k}: {v} ({v/s:.2%})")
print(f"   「类型外源」类合计 {tmiss}/{s} = {tmiss/s:.1%}")

print("== 2. 财务域环节8 三档结构")
p='20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'
wb=openpyxl.load_workbook(p,read_only=True,data_only=True)
n={s:len(list(wb[s].iter_rows(min_row=2,values_only=True))) for s in ['高置信自动','复核建议','人工裁决','非业务排除']}
tot2=sum(n.values()); biz=tot2-n['非业务排除']
print(f"   {n}  合计 {tot2} 业务 {biz}")
print(f"   自动 {n['高置信自动']}/{biz} = {n['高置信自动']/biz:.2%}")
print(f"   有候选 (自动+复核) {(n['高置信自动']+n['复核建议'])}/{biz} = {(n['高置信自动']+n['复核建议'])/biz:.2%}")
rr=list(wb['复核建议'].iter_rows(values_only=True)); h=[str(x) for x in rr[0]]
j=h.index('建议'); i=h.index('候选L4')
print(f"   复核档标注「新建候选」: {sum(1 for r in rr[1:] if '新建候选' in str(r[j]))}/{len(rr)-1}")
cands=set(str(r[i]) for r in rr[1:]) | set(str(r[h.index('候选L4')]) for r in list(wb['高置信自动'].iter_rows(min_row=2,values_only=True)))
print(f"   不同 L4 候选数 {len(cands)}")

print("== 3. 平台 L4 在册率")
reg=openpyxl.load_workbook('04_知识/平台四目录/业务目录.xlsx',read_only=True,data_only=True)
ws=reg.worksheets[0]; rows=ws.iter_rows(values_only=True); hdr=[str(x) for x in next(rows)]
ei=hdr.index('*逻辑实体名称')
ent=set(str(r[ei]).strip() for r in rows if r[ei])
def core(x): return re.sub(r'(信息|表|明细)$','',x)
exact=[c for c in cands if c in ent]
fuzzy=[c for c in cands if c not in ent and core(c) and any(core(c) in e for e in ent)]
print(f"   平台在册 L4 {len(ent)}")
print(f"   候选 {len(cands)}：精确在册 {len(exact)} / 模糊可映射 {len(fuzzy)} / 无对应 {len(cands)-len(exact)-len(fuzzy)}")
print(f"   精确在册率 {len(exact)/len(cands):.2%}")

print("== 4. 最大暂缓件")
big=sorted(((os.path.getsize(p)/1048576,p) for p in glob.glob('2026110*/**/*暂缓*.csv',recursive=True)),reverse=True)[:3]
for mb,p in big: print(f"   {mb:.2f}MB {p}")
EOF
