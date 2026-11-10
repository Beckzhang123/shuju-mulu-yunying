import csv,io,subprocess,openpyxl,collections,re,hashlib
REPO="/home/knodo/catalog-workspace"; C="e1fae9d"
blob=lambda p: subprocess.run(["git","show",f"{C}:{p}"],cwd=REPO,capture_output=True).stdout
def xr(p,sh):
    w=openpyxl.load_workbook(io.BytesIO(blob(p))); ws=w[sh]
    return [r for r in ws.iter_rows(min_row=2,values_only=True) if any(v not in (None,"") for v in r)]
def rc(p): return list(csv.DictReader(io.StringIO(blob(p).decode("utf-8-sig"))))
l3=xr("20261110_第2.6批_跨域挂载/产物/L3变更申请_第2.6批.xlsx","L3变更申请明细")
v1=xr("20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷1.xlsx","变更申请明细")
zh=rc("20261110_第2.6批_跨域挂载/产物/暂缓清单_S8_第2.6批.csv")
KC=[k for k in zh[0] if k.startswith("暂缓原因分类")][0]; COL=[k for k in zh[0] if k.startswith("表英文名称")][0]
Z={(r["数据库名"],r[COL]) for r in zh}
s4=list(csv.DictReader(open(f"{REPO}/20261110_第2.6批_跨域挂载/产物/S4_L3判定.csv",encoding="utf-8-sig")))
allt={(r["数据库名"],r["表英文名称"]) for r in s4}
dbof=collections.defaultdict(set)
for r in s4: dbof[r["表英文名称"]].add(r["数据库名"])
F=set()
for r in l3:
    for col in (4,8):
        for m in re.findall(r"([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)", r[col] or ""):
            if m in allt: F.add(m)
H=set()
for r in v1:
    if r[1]=="L4新增":
        for t in [x.strip() for x in str(r[7]).split("；")]:
            if t:
                for db in dbof.get(t,{"?"}): H.add((db,t))
U=F|H
c=collections.Counter(r[KC] for r in zh)
n_rn37=sum(v for k,v in c.items() if '挂靠面未定' in k)
n_fam=sum(v for k,v in c.items() if '随族出批' in k)
n_adj69=sum(v for k,v in c.items() if 'ADJ-69' in k)
checks=[
 ("进模板 38", len(U), 38),
 ("暂缓 401", len(Z), 401),
 ("面∩暂缓 5", len(U&Z), 5),
 ("闭合 (38−5)+401", len(U)-len(U&Z)+len(Z), 434),
 ("直接并集 |U∪Z|", len(U|Z), 434),
 ("434 全量", len(allt), 434),
 ("挂靠面未定 28", n_rn37, 28),
 ("随族出批 17", n_fam, 17),
 ("ADJ-69 16", n_adj69, 16),
 ("10桶合计 401", sum(v for k,v in c.items()), 401),
]
print("=== lead §四 最终值逐项验证 @e1fae9d ===")
ok=True
for name,got,exp in checks:
    s = "PASS" if got==exp else "FAIL"
    if got!=exp: ok=False
    print(f"  [{s}] {name:24s} 实测 {got:4d} / 应 {exp}")
print()
print("覆盖 434 缺 0:", len(allt-(U|Z))==0, "| 缺:",len(allt-(U|Z)))
print("53 是否出现在当前面:", len(U)==53 or len(U|Z)==53 or any('53' == str(x) for x in [len(F),len(H)]))
print("\n全部通过:", ok)
