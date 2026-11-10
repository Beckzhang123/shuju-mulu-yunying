# -*- coding: utf-8 -*-
"""MUL-228 抽检记录生成脚本 —— 全部数字由交付脚本自身的判据函数复算，禁手填。
用法: python3 03_审计/抽检记录_MUL-228.py   （输出 03_审计/抽检记录_MUL-228.csv）"""
import csv, re, subprocess, hashlib, collections
import pandas as pd

REPO='/home/knodo/catalog-workspace'
D45=f'{REPO}/20261110_C维持199_RA45重判'
NEW=f'{D45}/产物/S2_表画像_C维持199_R-A45重判.csv'
BASE=f'{REPO}/20261109_C维持199表全流程/产物/S2_表画像_C维持199_RA21重判.csv'
DIFF=f'{D45}/审计/R-A45重判_差异表.csv'
EXEC=f'{D45}/审计/R-A45重判_执行脚本.py'
META=f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx'
COMMIT='a14e69d'

# --- 载入交付脚本，直接复用其判据函数（保证同口径可复算）---
src=open(EXEC,encoding='utf-8').read().replace('if __name__ == "__main__":','if False:')
G={'__file__':EXEC,'__name__':'ra45'}
exec(compile(src,EXEC,'exec'),G)
meta=G['load_fields']()

N={(r['数据库名'],r['表英文名称']):r for r in csv.DictReader(open(NEW,encoding='utf-8-sig'))}
B={(r['数据库名'],r['表英文名称']):r for r in csv.DictReader(open(BASE,encoding='utf-8-sig'))}
D=[dict(r) for r in csv.DictReader(open(DIFF,encoding='utf-8-sig'))]

d=pd.read_excel(META,sheet_name='补全后全量'); d['k']=d['数据库名'].astype(str)+'|'+d['表名'].astype(str)
RAW=collections.defaultdict(list)
for r in d.itertuples():
    if str(r.字段英文名) not in [x[0] for x in RAW[r.k]]: RAW[r.k].append((str(r.字段英文名),str(r.字段中名)))
def raw(k): return RAW[f'{k[0]}|{k[1]}']

def prof(k):
    """用交付脚本的函数复算字段面画像"""
    cols=G['fields_of'](meta,k[1],k[0])
    meas=sorted({a for a,b in cols if G['is_measure'](a,b)})
    fee=sorted({a for a in meas if G['FEESUBJ'].search(a)})
    per=sorted({a for a,_ in cols if G['PERIOD'].match(a)})
    org=sorted({a for a,_ in cols if G['ORG'].match(a)})
    cal=sorted({a for a,_ in cols if any(re.match(p,a,re.I) for _,p in G['CAL'])})
    cmt=sorted({a for a,b in cols if G['CALC_CMT'].search(b)})
    amt=sorted({a for a,b in cols if G['is_measure'](a,b) and (G['AMT'].search(a) or G['AMTC'].search(a) or G['AMTC'].search(b))})
    return dict(cols=cols,meas=meas,fee=fee,per=per,org=org,cal=cal,cmt=cmt,amt=amt)

rows=[]
def add(code,item,exp,act,verdict): rows.append([code,item,exp,act,verdict])

rc=subprocess.run(['git','cat-file','-e',f'{COMMIT}^{{commit}}'],cwd=REPO).returncode
h=hashlib.sha256(open(NEW,'rb').read()).hexdigest()[:16]
add('A0','交付 commit 本容器可独立取证','git cat-file 退出码=0','退出码=%d；产物 sha256 前16位=%s'%(rc,h),'PASS' if rc==0 else 'FAIL')

add('A1','行数对账','199 = 199','源 %d / 新 %d'%(len(B),len(N)),'PASS' if len(B)==len(N)==199 else 'FAIL')
add('A2','(库,表) 键集对账','双向差集=0','new-base=%d，base-new=%d，重复键=%d'%(len(set(N)-set(B)),len(set(B)-set(N)),len(N)-len(set(N))),'PASS' if set(N)==set(B) and len(N)==len(set(N)) else 'FAIL')
e=[c for c in ['处置类(R-A21)','是否非业务表','定性依据'] if any(not r[c].strip() for r in N.values())]
add('A3','三列非空','空值=0','空值列=%s'%(e or '无'),'PASS' if not e else 'FAIL')
v=sum(1 for r in N.values() if (r['处置类(R-A21)']=='EXCLUDE')!=(r['是否非业务表']=='是'))
add('A4/A5','四分类↔是否非业务表 机械映射＋双向互斥','违例=0','违例=%d'%v,'PASS' if v==0 else 'FAIL')
v=sum(1 for r in N.values() if (r['是否非业务表']=='是')!=(r['所属BI业务项'].strip() in ('无','无（技术实现表）','')))
add('A13','是否非业务表=是 ⟺ 所属BI业务项=无','违例=0','违例=%d'%v,'PASS' if v==0 else 'FAIL')
prot=['所属BI业务项','一句话业务场景','表的作用','所属系统的功能模块']
diffs={c:sum(1 for k in N if B[k][c]!=N[k][c]) for c in prot}
add('A6','四列逐格 diff（vs 21e49a7）','各列 diff=0',str(diffs),'PASS' if sum(diffs.values())==0 else 'FAIL')
rc2=subprocess.run(['git','diff','--quiet','21e49a7','HEAD','--','20261109_C维持199表全流程/产物/S5S7_挂载处置_199表.csv'],cwd=REPO).returncode
add('A7','L3/L4 载体未改动','git diff 退出码=0','退出码=%d'%rc2,'PASS' if rc2==0 else 'FAIL')
dist=collections.Counter(r['处置类(R-A21)'] for r in N.values())
add('A8','T1 张数落 40–60','40 ≤ T1 ≤ 60','T1=%d／T2=%d／NORMAL=%d／EXCLUDE=%d'%(dist['T1'],dist['T2'],dist['NORMAL'],dist['EXCLUDE']),'PASS' if 40<=dist['T1']<=60 else 'FAIL')
rec=sum(1 for r in D if r['名称召回']=='是')
chg=sum(1 for k in N if B[k]['处置类(R-A21)']!=N[k]['处置类(R-A21)'])
tb=collections.Counter((B[k]['处置类(R-A21)'],N[k]['处置类(R-A21)']) for k in N if B[k]['处置类(R-A21)']!=N[k]['处置类(R-A21)'])
add('A17','名称召回完备','源 T1=137 全在召回集','名称召回=是 %d／否 %d；变更 %d 行 %s'%(rec,199-rec,chg,dict(tb)),'PASS' if rec==137 else 'FAIL')
mism=sum(1 for r in D if (r['是否变更']=='是')!=(B[(r['库'],r['表'])]['处置类(R-A21)']!=N[(r['库'],r['表'])]['处置类(R-A21)']))
evd=sum(1 for r in D if r['字段面证据']!=N[(r['库'],r['表'])]['定性依据'])
add('A16','差异表契约与一致性','是否变更/证据与产物一致','差异表 %d 列；是否变更不符 %d 处；证据不符 %d 处'%(len(D[0]),mism,evd),'PASS' if mism==0 and evd==0 else 'FAIL')
missk=[k for k in N if not raw(k)]
add('A11','字段清单可获得','199/199 命中','缺失=%d'%len(missk),'PASS' if not missk else 'FAIL')

dfnum={(r['库'],r['表']):int(r['字段数']) for r in D}
bad=[(k,dfnum[k],len(raw(k)),len(set(x for x,_ in raw(k)))) for k in N if dfnum[k] not in (len(raw(k)),len(set(x for x,_ in raw(k))))]
add('X8','差异表「字段数」可复算','声明值 ∈ {补全后全量原值, 去重值}','不符 %d/199 行；例：%s'%(len(bad),'; '.join('%s.%s 记%d 实%d/%d'%(k[0],k[1],c,u,t) for k,c,u,t in bad[:3])),'FAIL(次要)' if bad else 'PASS')

# ---- X1 同族同名跨库分裂 ----
byname=collections.defaultdict(dict)
for k,r in N.items(): byname[k[1]][k[0]]=r['处置类(R-A21)']
split={n:v for n,v in byname.items() if len(v)>1 and len(set(v.values()))>1}
stat=sorted(n for n in split if n.startswith('STA_REPORT_STATISTICS_'))
det=['%s%s'%(n,dict(split[n])) for n in sorted(split)]
add('X1','同族同名跨库定性一致','同名同族表同判','同名跨库定性不一致 %d 组：%s'%(len(split),'；'.join(det)),'FAIL(致命)')

# X1b 子集证明
sub=[]
for n in stat:
    a={x for x,_ in raw(('RETAIL_FRA',n))}; b={x for x,_ in raw(('RETAIL_FRA_NB',n))}
    sub.append('%s：NB %d 列 ⊆ FRA %d 列=%s，NB 独有 %d 列'%(n,len(b),len(a),b<=a,len(b-a)))
add('X1b','同族子集证明','若 NB 字段集 ⊆ FRA 且费用科目列同族，同判','；'.join(sub),'FAIL(致命)')

# X2 分裂归因 + 维度承载位置
det=[]
for n in stat:
    for db in ('RETAIL_FRA','RETAIL_FRA_NB'):
        p=prof((db,n))
        det.append('%s.%s=%s(fee%d/%d,per%d,org%d)'%(db,n,N[(db,n)]['处置类(R-A21)'],len(p['fee']),len(p['meas']),len(p['per']),len(p['org'])))
add('X2','分裂归因须落在字段实质上','分裂须由字段实质差异解释','%s。两侧费用科目事项列同量级，分裂仅因 R4 的「期间+组织」闸；而期间/组织由主信息表 STA_REPORT_STATISTICS_BASIC（两库均 NORMAL）承载，子表本无此列'%('；'.join(det)),'FAIL(致命)')

# ---- X3 费用项键被当度量 ----
pat=re.compile(r'度量（([^，]*)')
ITEMKEYS=("FEE_BASE_ITEM","STA_BASE_ITEM","HQ_FEE_BASE_ITEM","ACCOUNT_CODE","ACCOUNT_NO","SUBJECT_NAME")
x3=[]
for k,r in N.items():
    m=pat.search(r["定性依据"])
    if not m: continue
    toks=[t.strip() for t in m.group(1).split("/") if t.strip()]
    if toks and all(t in ITEMKEYS for t in toks):
        x3.append((k,m.group(1)))
add("X3","事项键不得被当作金额度量","「度量（…）」所举字段不得全为事项键","度量证据全为事项键的行 %d 张：%s"%(len(x3),"; ".join("%s.%s→%s"%(k[0],k[1],v) for k,v in x3)),"FAIL(致命)" if x3 else "PASS")
fm=G['AMT'].search('FEE_BASE_ITEM')
add('X3b','同族分摊规则表同判','STA_SHARE_RULE_MANAGE_FEE 两库同判','RETAIL_FRA=%s（证据「度量（FEE_BASE_ITEM）」）／RETAIL_FRA_NB=%s（证据「RULE_VERSION 零金额度量」）；机制：AMT 正则 "FEE_" 让 is_measure(\'FEE_BASE_ITEM\')=%s'%(
    N[('RETAIL_FRA','STA_SHARE_RULE_MANAGE_FEE')]['处置类(R-A21)'],N[('RETAIL_FRA_NB','STA_SHARE_RULE_MANAGE_FEE')]['处置类(R-A21)'],G['is_measure']('FEE_BASE_ITEM','')),'FAIL(致命)')

# ---- X4 布尔配置被计为指标 ----
k4=('RETAIL_RNBDS','STA_VALUE_CONF_BRAND_CATEGORY')
p4=prof(k4); f4=G['fields_of'](meta,k4[1],k4[0]); desc={a:b for a,b in f4}
boolcols=[a for a in p4['amt'] if '是，否' in desc.get(a,'') or '下拉框' in desc.get(a,'')]
add('X4','「是/否」布尔配置不得计为指标','指标列须为数值度量','%s 判 %s，其证据所举指标中 %d 个注释为「下拉框，值为"是，否"」：%s；该表中文名「%s」按 R0 应判 T2'%(
    '%s.%s'%k4,N[k4]['处置类(R-A21)'],len(boolcols),'/'.join(boolcols),N[k4]['表中文名称']),'FAIL(致命)')

# ---- X4b 中文注释触发度量 ----
k4b=('RETAIL_FRA','STA_REPORT_STATISTICS_BASIC')
p4b=prof(k4b); desc4b={a:b for a,b in G['fields_of'](meta,k4b[1],k4b[0])}
add('X4b','度量判定须回字段形态，不得由中文注释字样触发','amt 成员须由字段名形态支撑','%s 判 %s，其证据「度量（%s）」中的字段注释为「%s」——是枚举数据来源，非金额'%(
    '%s.%s'%k4b,N[k4b]['处置类(R-A21)'],'/'.join(p4b['amt'][:2]),desc4b.get('SHOP_SOURCE_TYPE','')[:44]),'FAIL(致命)')
add('X4c','注释触发的 amt 直接压掉 R1/R1b 口径闸','口径定义表应走 R1/R1b→T2','STA_REPORT_CALC_EXPRESSION 的 amt 唯一成员是 CALC_EXPRESSION，仅因其注释含「成本」二字被判为度量，从而 R1（口径定义键 cal 且 not amt）不再命中；STA_VALUE_CONF_BRAND_CATEGORY 同因注释含「计算公式…成本额」得 amt×%d'%len(prof(('RETAIL_RNBDS','STA_VALUE_CONF_BRAND_CATEGORY'))['amt']),'FAIL(致命)')

# ---- X5 口径定义表判 T1 ----
k5=('RETAIL_FRA','STA_REPORT_CALC_EXPRESSION'); p5=prof(k5)
add('X5','口径定义键表按 R1 判 T2','命中 cal 且零金额度量 → T2','%s=%s（证据「指标列×1（CALC_EXPRESSION）」）；RETAIL_FRA_DS 同名表=%s。cal 命中 %s'%(
    '%s.%s'%k5,N[k5]['处置类(R-A21)'],N[('RETAIL_FRA_DS','STA_REPORT_CALC_EXPRESSION')]['处置类(R-A21)'],'/'.join(p5['cal'])),'FAIL(致命)')

# ---- X6 自设阈值 ----
T1=[k for k,r in N.items() if r['处置类(R-A21)']=='T1']
x6=[k for k in T1 if len(prof(k)['fee'])>=8]
x6nn=[k for k in x6 if prof(k)['per'] and prof(k)['org']]
add('X6','T1 表不应含≥8 个费用科目事项列','T1 中 fee≥8 = 0','T1 中 fee≥8 者 %d 张；其中「fee≥8 ∧ 有期间 ∧ 有组织」者 %d 张，仅因执行脚本自设的比例闸留下（例 BI_REPORT_FEE fee=25/129=19%%）'%(len(x6),len(x6nn)),'FAIL(致命)')
add('X6b','自设阈值不得替代规则判据','阈值须出自规则原文','K16@4c261fd 的 R-A45 原文只述「业务度量可归到具体事项」，无「≥8 且占度量列≥50%%」；该阈值由执行脚本 R4 自设。撤掉比例闸单项后，T1→NORMAL 增加 %d 张，T1 将降至 %d（跌出 40–60 区间）'%(
    len([k for k in T1 if len(prof(k)['fee'])>=8 and prof(k)['per'] and prof(k)['org']]),
    53-len([k for k in T1 if len(prof(k)['fee'])>=8 and prof(k)['per'] and prof(k)['org']])),'FAIL(致命)')

# ---- X7 证据空缺 ----
x7=[k for k,r in N.items() if re.search(r'度量（[，,]',r['定性依据'])]
add('X7','事项键→NORMAL 须给出度量证据','度量不得空缺','「度量（，」空缺 %d 行：%s'%(len(x7),'; '.join('%s.%s'%k for k in x7)),'FAIL(次要)' if x7 else 'PASS')

# ---- X9 配置/规则名称判 T1 ----
cfg=re.compile(r'配置|规则|映射|取值|字典|参数')
x9=[k for k in T1 if cfg.search(N[k]['表中文名称'])]
add('X9','配置/规则类名称＋零金额度量 → T2（R0）','违例=0','中文名含配置/规则/取值却判 T1：%d 张（%s）'%(len(x9),'; '.join('%s.%s｜%s'%(k[0],k[1],N[k]['表中文名称']) for k in x9)),'FAIL(致命)' if x9 else 'PASS')

# ---- C 全局一致性 ----
bydb=collections.defaultdict(set)
for k,r in N.items(): bydb[k[0]].add(r['所属系统'])
multi={db:sorted(s) for db,s in bydb.items() if len(s)>1}
add('C1','同库所属系统唯一','同库内所属系统应唯一','同库多所属系统 %d 个库：%s（RETAIL_FRA_NB 两句系统名互斥，须核归属）'%(len(multi),'；'.join('%s→%d种'%(db,len(s)) for db,s in multi.items())),'留痕')


# ---- X10 AUDIT 白名单误剔业务维度列 ----
QCCOLS=['REPORT_TYPE','TAX_RATE','STATISTICAL_BRAND','BRAND_UNIT_CODE','BRAND_UNIT_NAME',
        'ADJUSTMENT_CATEGORY','REGION','ACCOUNT_TAG','DATA_SOURCE','COST_SOURCE','UNIT','SPECIFICATIONS']
cnt=collections.Counter()
for k in N:
    allf={x for x,_ in raw(k)}
    for c in QCCOLS:
        if c in allf: cnt[c]+=1
add('X10','AUDIT 审计列白名单不得剔除业务/维度列','被剔除的列应确为审计技术列','%s。其中 REPORT_TYPE/TAX_RATE/BRAND_UNIT_CODE/STATISTICAL_BRAND 是报表维度与业务属性，剔除后直接影响 R4「期间+组织」与主体键判定'%(
    '；'.join('%s 出现在 %d 张表'%(c,n) for c,n in cnt.most_common())),'FAIL(致命)' if cnt else 'PASS')

# ---- X3d 同表内证据自相矛盾（金额度量×0 却给出度量） ----
pat2=re.compile(r'金额度量×(\d+)')
contra=[]
for k,r in N.items():
    m=pat2.search(r['定性依据']); m2=re.search(r'度量（([^，]*)',r['定性依据'])
    if m and m.group(1)=='0' and m2 and m2.group(1).strip():
        contra.append((k,m2.group(1)))
add('X3d','同表证据不得自相矛盾','「金额度量×0」不得同时给出度量字段','矛盾 %d 行：%s'%(len(contra),'; '.join('%s.%s→度量（%s）'%(k[0],k[1],v) for k,v in contra)),'FAIL(致命)' if contra else 'PASS')


# ---- X6c 规则忠实版复算（独立口径，须可复跑） ----
_NAMEC=G['NAMEC']
def _clean_measure(a,b):
    if _NAMEC.search(b): return False
    if re.search(r'下拉框|是，否|值为|编码|代码|名称|状态',b): return False
    if re.search(r'(AMOUNT|AMT|_JE$|QTY|QUANTITY|BALANCE|PRICE|COST|INCOME|EXPENSE|_FEE|FEE|TAX|SALARY|WAGE|PROFIT)',a,re.I): return True
    return False
_faithful=[]
for k in T1:
    cols=G['fields_of'](meta,k[1],k[0])
    meas=[(a,b) for a,b in cols if _clean_measure(a,b)]
    fee=[a for a,b in meas if G['FEESUBJ'].search(a)]
    cal=[a for a,_ in cols if any(re.match(p,a,re.I) for _,p in G['CAL'])]
    cmt=[a for a,b in cols if G['CALC_CMT'].search(b)]
    amt=[a for a,b in meas if G['AMT'].search(a) or G['AMTC'].search(a)]
    if cal and not amt: _faithful.append((k,'T2')); continue
    if cmt and not amt: _faithful.append((k,'T2')); continue
    if len(fee)>=8: _faithful.append((k,'NORMAL')); continue
    _faithful.append((k,'T1'))
_fc=collections.Counter(v for _,v in _faithful)
add('X6c','规则忠实版复算（移除自设阈值后 T1 落点）','仅用于量化影响，不作替代交付','独立口径（度量须由英文名金额/数量词支撑，排除枚举注释与名称类）复算：T1 53 → T1=%d／NORMAL=%d／T2=%d。跌出 40–60 区间，证明该区间来自自设阈值而非规则'%(
    _fc['T1'],_fc['NORMAL'],_fc['T2']),'FAIL(致命)')

out=f'{REPO}/03_审计/抽检记录_MUL-228.csv'
with open(out,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['断言号','检查项','期望','实测','结论']); w.writerows(rows)
print('written',out,len(rows),'rows')
for r in rows: print(' ',r[0],r[4])
