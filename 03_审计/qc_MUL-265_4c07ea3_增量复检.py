# -*- coding: utf-8 -*-
"""MUL-265 G4-G7 增量复检 @4c07ea3：脚本实测现写，禁手填。"""
import subprocess, csv, io, json, hashlib, re

REPO="/home/knodo/catalog-workspace"
D="20261110_第2.4批_跨域挂载"
BASE="245df8d"; CUR="4c07ea3"
FILES=[
 "审计/S2_片C_片号口径对照.md",
 "审计/S2_片C_自证件_快速版.csv",
 "审计/S2_片C_执行脚本.py",
 "审计/S2_片C_审计说明.md",
 "审计/修复记录_MUL-240.csv",
]
def blob(ref, path):
    return subprocess.run(["git","-C",REPO,"show",f"{ref}:{D}/{path}"],capture_output=True,check=True).stdout
def md5b(b): return hashlib.md5(b).hexdigest()[:8]

res={}
res["commit_exists"]=subprocess.run(["git","-C",REPO,"cat-file","-e",CUR],capture_output=True).returncode==0
res["md5_5files"]={p:md5b(blob(CUR,p)) for p in FILES}
res["commit_name_only"]=subprocess.run(["git","-C",REPO,"show","--name-only","--format=",CUR],capture_output=True).stdout.decode().split()
res["product_md5_cur"]=md5b(blob(CUR,"产物/S2_表画像_片C_mdm零散.csv"))
res["product_md5_base"]=md5b(blob(BASE,"产物/S2_表画像_片C_mdm零散.csv"))
res["product_zero_diff"]=blob(CUR,"产物/S2_表画像_片C_mdm零散.csv")==blob(BASE,"产物/S2_表画像_片C_mdm零散.csv")

# A23 独立复算：pre 取 d18ae0a 提交内容，与 245df8d 逐格 diff
def load_product(ref):
    return list(csv.reader(io.StringIO(blob(ref,"产物/S2_表画像_片C_mdm零散.csv").decode("utf-8-sig"))))
a=load_product("d18ae0a"); b=load_product(BASE)
H=b[0]; J={c:i for i,c in enumerate(H)}
items=[]
if a[0]!=b[0]: items.append("HEADER")
for i in range(1,len(b)):
    key=f"{b[i][J['数据库名']]}.{b[i][J['表英文名称']]}"
    for j,c in enumerate(H):
        if a[i][j]!=b[i][j]: items.append(f"{key}|{c}")
res["a23_independent_items"]=len(items)
res["a23_by_column"]={}
for x in items:
    if '|' in x:
        c=x.split('|')[1]; res["a23_by_column"][c]=res["a23_by_column"].get(c,0)+1

# G4 真源计数（e7ad724）
raw=subprocess.run(["git","-C",REPO,"show",f"e7ad724:{D}/产物/S0_域剖面分派表.csv"],capture_output=True).stdout.decode("utf-8-sig")
s0=[r for r in csv.DictReader(io.StringIO(raw)) if r['分片'] in ('片A','片B','片C','片D')]
import collections
res["s0_by_piece"]={p:sum(1 for r in s0 if r['分片']==p) for p in ['片A','片B','片C','片D']}
res["s0_pieceD_by_db"]=dict(collections.Counter(r['数据库名'] for r in s0 if r['分片']=='片D'))

# G6 GS-06 产物 md5
gs="20261104_零售表挂接测试/审计/黄金集回归_GS06_回归产物_环节3-4_表画像_零售.csv"
res["gs06_md5_disk"]=md5b(open(f"{REPO}/{gs}","rb").read())
res["gs06_md5_cur"]=md5b(subprocess.run(["git","-C",REPO,"show",f"{CUR}:{gs}"],capture_output=True).stdout)

# G7 产物 cn 三行与存档逐字
prod={ (r['数据库名'],r['表英文名称']):r for r in csv.DictReader(io.StringIO(blob(CUR,"产物/S2_表画像_片C_mdm零散.csv").decode("utf-8-sig"))) }
arc={ (r['数据库名'],r['表名']):r for r in csv.DictReader(io.StringIO(subprocess.run(["git","-C",REPO,"show",f"5457afd:{D}/输入/参考_第二批切片_S2预判.csv"],capture_output=True).stdout.decode("utf-8-sig"))) }
fam=["asn_deal_pool","asn_deal_pool_ok","asn_deal_pool_ok_his"]
res["g7_cn"]={t:[prod[("mdm_db",t)]['表中文名称'], arc[("mdm_db",t)]['表中文名'], prod[("mdm_db",t)]['表中文名称']==arc[("mdm_db",t)]['表中文名']] for t in fam}

# 修复记录：表头列数 vs 行字段数
rr=list(csv.reader(io.StringIO(blob(CUR,"审计/修复记录_MUL-240.csv").decode("utf-8-sig"))))
res["repair_header_cols"]=len(rr[0])
res["repair_row_fieldcounts"]=[len(r) for r in rr]

print(json.dumps(res,ensure_ascii=False,indent=1))
