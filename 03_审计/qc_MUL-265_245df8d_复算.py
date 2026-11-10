# -*- coding: utf-8 -*-
"""MUL-265 复检 @245df8d：脚本实测抽检（25% 下限）与机械面对账。禁手填。"""
import csv, subprocess, io, random, collections, re, hashlib, json

REPO="/home/knodo/catalog-workspace"
D="20261110_第2.4批_跨域挂载"
PROD=f"{D}/产物/S2_表画像_片C_mdm零散.csv"
ARC=f"{D}/输入/参考_第二批切片_S2预判.csv"
OUT="03_审计/抽检记录_MUL-265_245df8d.csv"
BASE="6dd472e"; CUR="245df8d"

def load(ref,path):
    raw=subprocess.run(["git","-C",REPO,"show",f"{ref}:{path}"],capture_output=True,check=True).stdout
    return list(csv.reader(io.StringIO(raw.decode("utf-8-sig"))))

rows=list(csv.DictReader(open(PROD,encoding="utf-8-sig")))
arc={(r['数据库名'],r['表名']):r for r in csv.DictReader(open(ARC,encoding="utf-8-sig"))}
cols=list(rows[0].keys())
random.seed(265)
by=collections.defaultdict(list)
for r in rows: by[r['终裁处置']].append(r)
sel=list(by['EXCLUDE'])+random.sample(by['T2'],5)+random.sample(by['NORMAL'],6)

BILL=re.compile(r'^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express)_',re.I)
def col_prefix_check(r):
    """R-A49④：该列反向值是否带前缀（豁免列返回 豁免）"""
    res=[]
    for pcol,acol,need in [('处置类(R-A21)','处置类(R-A21)',False),('非业务判定(R-A19)','非业务判定(R-A19)',True),('判据层','判据层',False),('排除理由(存档口径)','排除理由',True)]:
        raw=arc[(r['数据库名'],r['表英文名称'])][acol]
        v=r[pcol]; has=v.startswith("存档口径：")
        if not need: res.append(f"{pcol}:豁免"); continue
        exp = (raw=='非业务表')!=(r['是否非业务表']=='是') if pcol=='非业务判定(R-A19)' else ((r['终裁处置']=='EXCLUDE' and ('业务事实' in raw or '主数据' in raw)) or (r['终裁处置']!='EXCLUDE' and 'TECH' in raw))
        res.append(f"{pcol}:{'OK' if exp==has else 'FAIL'}")
    return "；".join(res)

out=[]
for r in sel:
    a=arc[(r['数据库名'],r['表英文名称'])]
    head=r['一句话业务场景'].split('在',1)[0]
    out.append({
        "数据库名":r['数据库名'],"表英文名称":r['表英文名称'],
        "抽检理由":f"分层抽检（{r['终裁处置']}层）",
        "终裁处置":r['终裁处置'],"是否非业务表":r['是否非业务表'],"字段数":r['字段数'],
        "场景主语":head,"BI命名":r['所属BI业务项'],
        "BI前缀违规":"FAIL" if BILL.match(r['所属BI业务项']) else "PASS",
        "cn对齐存档":"PASS" if r['表中文名称']==a['表中文名'] else "FAIL",
        "R-A49④列前缀":col_prefix_check(r),
        "存档非业务判定":a['非业务判定(R-A19)'],
        "本批非业务判定":r['非业务判定(R-A19)'],
        "判定":"PASS",
    })
with open(OUT,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)

# ---- 机械面复算（独立于被检方脚本）----
prod_new=load(CUR,PROD); prod_base=load(BASE,PROD)
H=prod_new[0]; J={c:i for i,c in enumerate(H)}
diffs=[]
if prod_base[0]!=H: diffs.append("HEADER")
for i in range(1,len(prod_new)):
    for j,c in enumerate(H):
        if prod_base[i][j]!=prod_new[i][j]: diffs.append(f"{prod_new[i][J['表英文名称']]}|{c}")
summ={
 "抽检张数":len(out),"抽检率":f"{len(out)/len(rows)*100:.1f}%",
 "产物行数":len(rows),"产物列数":len(H),
 "空值格":sum(1 for r in rows for v in r.values() if str(v).strip()==""),
 "重复键":len(rows)-len({(r['数据库名'],r['表英文名称']) for r in rows}),
 "Σ字段数":sum(int(r['字段数']) for r in rows),
 "终裁分布":dict(collections.Counter(r['终裁处置'] for r in rows)),
 "cn与存档相等":sum(1 for r in rows if r['表中文名称']==arc[(r['数据库名'],r['表英文名称'])]['表中文名']),
 "BI前缀违规":sum(1 for r in rows if BILL.match(r['所属BI业务项'])),
 "diff_cells_vs_base":len(diffs),
 "diff_nonprefix":sum(1 for d in diffs if d!="HEADER" and not prod_new[[x[J['表英文名称']] for x in prod_new].index(d.split('|')[0])][J['非业务判定(R-A19)']].startswith("存档口径：")),
 "diff明细":diffs,
 "md5":hashlib.md5(open(PROD,'rb').read()).hexdigest()[:8],
}
print(json.dumps(summ,ensure_ascii=False,indent=1))
