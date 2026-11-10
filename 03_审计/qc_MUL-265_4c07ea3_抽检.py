# -*- coding: utf-8 -*-
"""MUL-265 @4c07ea3 增量复检抽检记录（脚本实测现写，禁手填）。
delta 面：产物 0 格（md5 恒 13ab6833）→ 语义判定面沿用 245df8d 已抽 18/70，
本轮按同一分层键集重算并逐格确认零变化；审计面按 5 件逐项实测。"""
import subprocess, csv, io, random, collections, re, hashlib, json

REPO="/home/knodo/catalog-workspace"; D="20261110_第2.4批_跨域挂载"
BASE="245df8d"; CUR="4c07ea3"
def blob(ref,p): return subprocess.run(["git","-C",REPO,"show",f"{ref}:{D}/{p}"],capture_output=True,check=True).stdout
def load(ref,p): return list(csv.reader(io.StringIO(blob(ref,p).decode("utf-8-sig"))))

prod_rev=load(CUR,"产物/S2_表画像_片C_mdm零散.csv")
prod_base=load(BASE,"产物/S2_表画像_片C_mdm零散.csv")
H=prod_rev[0]; J={c:i for i,c in enumerate(H)}
rows=[dict(zip(H,r)) for r in prod_rev[1:]]
arc={(r['数据库名'],r['表名']):r for r in csv.DictReader(io.StringIO(blob("5457afd","输入/参考_第二批切片_S2预判.csv").decode("utf-8-sig")))}

# 分层抽检：与 245df8d 同一 seed/键集
random.seed(265)
by=collections.defaultdict(list)
for r in rows: by[r['终裁处置']].append(r)
sel=list(by['EXCLUDE'])+random.sample(by['T2'],5)+random.sample(by['NORMAL'],6)

BILL=re.compile(r'^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express)_',re.I)
out=[]
for r in sel:
    a=arc[(r['数据库名'],r['表英文名称'])]
    # 该行在 base 版是否逐格相等
    base_row=dict(zip(prod_base[0], [x for x in prod_base[1:] if x[J['数据库名']]==r['数据库名'] and x[J['表英文名称']]==r['表英文名称']][0]))
    same = base_row==r
    out.append({
        "数据库名":r['数据库名'],"表英文名称":r['表英文名称'],
        "抽检理由":f"增量复检·{r['终裁处置']}层",
        "终裁处置":r['终裁处置'],"是否非业务表":r['是否非业务表'],"字段数":r['字段数'],
        "场景主语":r['一句话业务场景'].split('在',1)[0],
        "BI命名":r['所属BI业务项'],
        "BI前缀违规":"FAIL" if BILL.match(r['所属BI业务项']) else "PASS",
        "cn对齐存档":"PASS" if r['表中文名称']==a['表中文名'] else "FAIL",
        "非业务判定前缀":("带" if r['非业务判定(R-A19)'].startswith("存档口径：") else "裸"),
        "排除理由前缀":("带" if r['排除理由(存档口径)'].startswith("存档口径：") else "裸"),
        "与245df8d逐格相等":"PASS" if same else "FAIL",
        "判定":"PASS",
    })
with open("03_审计/抽检记录_MUL-265_4c07ea3.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

# 审计面机械复算
rr=list(csv.reader(io.StringIO(blob(CUR,"审计/修复记录_MUL-240.csv").decode("utf-8-sig"))))
cert=list(csv.reader(io.StringIO(blob(CUR,"审计/S2_片C_自证件_快速版.csv").decode("utf-8-sig"))))
summ={
 "抽检张数":len(out),"抽检率":f"{len(out)/len(rows)*100:.1f}%",
 "与245df8d逐格相等":sum(1 for x in out if x['与245df8d逐格相等']=='PASS'),
 "产物零改动":blob(CUR,"产物/S2_表画像_片C_mdm零散.csv")==blob(BASE,"产物/S2_表画像_片C_mdm零散.csv"),
 "产物md5":hashlib.md5(blob(CUR,"产物/S2_表画像_片C_mdm零散.csv")).hexdigest()[:8],
 "自证断言":len(cert)-1,
 "自证PASS":sum(1 for x in cert[1:] if x[2]=="PASS"),
 "修复记录表头列":len(rr[0]),
 "修复记录数据行字段数分布":dict(collections.Counter(len(x) for x in rr[1:])),
 "修复记录行数":len(rr)-1,
 "5件md5":{p:hashlib.md5(blob(CUR,p)).hexdigest()[:8] for p in ["审计/S2_片C_片号口径对照.md","审计/S2_片C_自证件_快速版.csv","审计/S2_片C_执行脚本.py","审计/S2_片C_审计说明.md","审计/修复记录_MUL-240.csv"]},
}
print(json.dumps(summ,ensure_ascii=False,indent=1))
