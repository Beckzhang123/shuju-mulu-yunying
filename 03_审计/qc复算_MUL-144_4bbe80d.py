# -*- coding: utf-8 -*-
"""MUL-144 S2 片1 独立复算（qc-auditor·可复跑·cwd 无关）
用法: python3 verify_MUL144.py <repo_root>
输出: out/机械面_MUL-144.csv, out/抽检_MUL-144.csv, out/断言汇总_MUL-144.csv
"""
import csv, sys, os, collections, re, hashlib, json, openpyxl
ROOT=sys.argv[1] if len(sys.argv)>1 else '/home/knodo/catalog-workspace'
BASE=os.path.join(ROOT,'20261109_第2.3批_跨域挂载')
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out')
os.makedirs(OUT,exist_ok=True)
LIBS={'db_scm','scs_cpp','scs_master_data','scs_qms','scs_scm','scs_ssp','scs_store_inspection'}
P=os.path.join(BASE,'产物/S2_表画像_片1.csv')
rows=list(csv.DictReader(open(P,encoding='utf-8-sig')))
HDR=list(rows[0].keys())
# ---------- 源数据 ----------
wb=openpyxl.load_workbook(os.path.join(BASE,'输入/需要挂载的表20261109_第2.3批.xlsx'),read_only=True)
ws=wb.active
SRC=collections.OrderedDict(); F=collections.defaultdict(list)
for i,row in enumerate(ws.iter_rows(values_only=True)):
    if i==0: continue
    t,cn,f,fc,dt,ds,db=row[0],row[1],row[2],row[3],row[4],row[5],row[6]
    if db not in LIBS: continue
    k=(str(db).strip(),str(t).strip())
    d=SRC.setdefault(k,{'cn':set(),'ds':set(),'n':0})
    d['cn'].add('' if cn is None else str(cn)); d['ds'].add('' if ds is None else str(ds)); d['n']+=1
    F[k].append((str(f).lower(), str(fc or '')))
mech=[]
def chk(cid,item,actual,expect,ok,note=''):
    mech.append(dict(编号=cid,检查项=item,实测=str(actual),期望=str(expect),结论='PASS' if ok else 'FAIL',备注=note))
C10=['表英文名称','表中文名称','所属系统','所属系统的功能模块','所属BI业务项','表的作用','一句话业务场景','是否非业务表','数据库名','数据源名称']
C4=['处置类(R-A21)','非业务判定(R-A19)','判据层','排除理由']
# A0
import subprocess
r=subprocess.run(['git','-C',ROOT,'cat-file','-e','4bbe80d^{commit}'],capture_output=True)
chk('A0-1','交付 commit 在本容器可独立取证','git cat-file -e 4bbe80d exit=%d'%r.returncode,'exit 0',r.returncode==0)
def md5(b): return hashlib.md5(b).hexdigest()
claims={'产物/S2_表画像_片1.csv':('663d767f','663d767ff6d858facc7e35b3644d140c'),
 '审计/S2_自证件_片1.csv':('cd0dbb8e','cd0dbb8e467268d1d13a8b1916671e48'),
 '审计/S2_族一致性_片1.csv':('3d7a97e0','3d7a97e0a40251a5ccce7550f3c465bb'),
 '审计/S2_观察项_片1.csv':('c542c15f','c542c15fb3c86eb1d42f3772aceb3ed6')}
okall=True; det=[]
for rel,(short,full) in claims.items():
    wt=md5(open(os.path.join(BASE,rel),'rb').read())
    cm=subprocess.run(['git','-C',ROOT,'show','4bbe80d:20261109_第2.3批_跨域挂载/'+rel],capture_output=True).stdout
    c=md5(cm)
    good = wt.startswith(short) and wt==c
    okall &= good
    det.append(f'{rel}:wt={wt[:8]},commit={c[:8]},声明={short}')
chk('A0-2','4 件产物 md5 与交付评论回读一致且工作树==commit',f'全对={okall}','全对',okall,' | '.join(det))
# A1..A14 复算
chk('A1','行数==139',len(rows),139,len(rows)==139)
chk('A2','十列列头齐全（逐字）',[c for c in C10 if c not in HDR],[],all(c in HDR for c in C10))
chk('A2b','4 判据列列头齐全',[c for c in C4 if c not in HDR],[],all(c in HDR for c in C4))
tmpl=sum(1 for x in rows if x['一句话业务场景'].startswith('业务人员在系统功能中查看并维护'))
chk('A3','场景句非模板（模板首串命中==0）',tmpl,0,tmpl==0)
nn=sum(1 for x in rows if x['所属系统'].strip())
chk('A4','所属系统非空率≥99%',f'{nn}/{len(rows)}={nn/len(rows):.2%}','≥99%',nn/len(rows)>=0.99)
exc=[x for x in rows if x['处置类(R-A21)']=='EXCLUDE']
chk('A5','EXCLUDE 排除理由非空率==100%',f'{sum(1 for x in exc if x["排除理由"].strip())}/{len(exc)}==100%',f'{len(exc)}/{len(exc)}',all(x['排除理由'].strip() for x in exc))
dist=collections.Counter(x['处置类(R-A21)'] for x in rows)
chk('A6','处置类合计==139 且类别合法',dict(dist),'合计139',sum(dist.values())==139 and set(dist)<={'NORMAL','T1','T2','EXCLUDE'})
v1=sum(1 for x in rows if (x['是否非业务表']=='是')!=(x['所属BI业务项'].strip()=='无（技术实现表）'))
chk('A7','非业务表⇔BI=无 互斥（双向）',v1,0,v1==0)
PAT=re.compile(r'^([^，。]{1,12}?)在')
WL={'系统管理员','系统开发人员','系统自动','智能体agent','商品管理员','补货专员','电商运营专员','营销运营专员','仓管员','调货专员','联盟运营专员','报关专员','商品企划专员','内容运营专员','核价专员','品牌管理员','商品数据管理员','库存管理员','库管员','财务专员','售后客服','物流专员','会员运营专员','商家运营专员','数据分析专员','品类运营专员','质检专员','采购专员','库存分析专员','结算专员','订单管理员','店铺店长','销售分析专员','培训管理员','商品主管'}
badS=[]
for x in rows:
    m=PAT.match(x['一句话业务场景'])
    if not m or m.group(1) not in WL: badS.append((x['数据库名'],x['表英文名称'],m.group(1) if m else 'NO_PATTERN'))
chk('A8','主语合规（五类＋31岗位白名单）',len(badS),0,len(badS)==0,str(badS[:5]))
badF=[x['表英文名称'] for x in rows if '，用于' not in x['一句话业务场景'] or '下' not in x['一句话业务场景']]
chk('A9','句式 [主语]在[场景]下[做什么]，用于[价值]',len(badF),0,len(badF)==0,str(badF[:5]))
empt=sum(1 for x in rows for c in C10 if not x[c].strip())
chk('A10','十列零空值',empt,0,empt==0)
ok=set((x['数据库名'],x['表英文名称']) for x in rows)
chk('A11','(库,表) 与源精确对账',f'源{len(SRC)} 产出{len(ok)} 缺{len(set(SRC)-ok)} 多{len(ok-set(SRC))}','缺0多0',set(SRC)==ok)
bn=sum(1 for x in rows if x['表中文名称'] not in SRC[(x['数据库名'],x['表英文名称'])]['cn'])
dsn=sum(1 for x in rows if x['数据源名称'] not in SRC[(x['数据库名'],x['表英文名称'])]['ds'])
chk('A12','表中文名保持源值',bn,0,bn==0); chk('A13','数据源名称保持源值',dsn,0,dsn==0)
g=collections.defaultdict(set)
for x in rows: g[(x['数据库名'],x['数据源名称'])].add(x['所属系统'])
multi={k:v for k,v in g.items() if len(v)>1}
chk('A14','同库同源「所属系统」单值（V17）',len(multi),0,len(multi)==0,str(multi))
# V16 同构逐对
fam=collections.defaultdict(list)
for k in ok: fam[k[1]].append(k)
fams={t:v for t,v in fam.items() if len(v)>1}
def biroot(v): return re.sub(r'（.*?）|\(.*?\)','',v).strip()
viol=[]
for t,ks in fams.items():
    parent={k:k for k in ks}
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]]; a=parent[a]
        return a
    for i in range(len(ks)):
        for j in range(i+1,len(ks)):
            if {a for a,_ in F[ks[i]]}=={a for a,_ in F[ks[j]]}: parent[find(ks[i])]=find(ks[j])
    comp=collections.defaultdict(list)
    for k in ks: comp[find(k)].append(k)
    idx={(x['数据库名'],x['表英文名称']):x for x in rows}
    for c in comp.values():
        if len(c)<2: continue
        for fld,get in [('处置类',lambda k:idx[k]['处置类(R-A21)']),('非业务',lambda k:idx[k]['是否非业务表']),('BI根名',lambda k:biroot(idx[k]['所属BI业务项']))]:
            vals={get(k) for k in c}
            if len(vals)>1: viol.append((t,fld,[(k,get(k)) for k in c]))
chk('A15','V16 同构对（逐对口径）三项一致',len(viol),0,len(viol)==0,str(viol[:3]))
chk('A15b','跨库同名族数量',len(fams),'交付称 24',len(fams)==24,str(sorted(fams)))
# --- 交付方未声��的新增检查（B 面机械��---
m={'业务表':'否','非业务表':'是','报告数据表(T1)':'否'}
lbl_bad=[]
for x in rows:
    arb=x['仲裁依据'].strip()
    a_ok = m[x['非业务判定(R-A19)']]==x['是否非业务表']
    if arb=='一致' and not a_ok: lbl_bad.append((x['数据库名'],x['表英文名称'],x['非业务判定(R-A19)'],x['是否非业务表']))
chk('C1','仲裁依据「一致」与两分类实测相符',len(lbl_bad),0,len(lbl_bad)==0,str(lbl_bad[:6]))
t2=[x for x in rows if x['处置类(R-A21)']=='T2']
t2no=sum(1 for x in t2 if x['所属BI业务项']=='无（技术实现表）')
chk('C2','T2 挂靠行列 BI=无 比例（下游无 L4 宿主锚点）',f'{t2no}/{len(t2)}',f'见说明',t2no<len(t2),'T2 需 L4 挂靠，BI=无则下游无法定位宿主')
with open(os.path.join(OUT,'机械面_MUL-144.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['编号','检查项','实测','期望','结论','备注']); w.writeheader(); w.writerows(mech)
# ---------- 抽检明细 ----------
keys=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sample_keys.json')))
idx={(x['数据库名'],x['表英文名称']):x for x in rows}
trip=re.compile(r'(retry|failure|error|alarm|^pull_|send_status|send_flag|send_result|^sync|batch_no|check_status|check_result|ref_id|target_system|sync_type)')
samp=[]
for kk in keys:
    k=tuple(kk)
    x=idx[k]; fl=F[k]
    hits=[a for a,_ in fl if trip.search(a)]
    verdict='人工核'
    if hits and x['处置类(R-A21)'] in ('NORMAL','T1'): verdict='疑似技术过程表'
    samp.append(dict(数据库名=k[0],表英文名称=k[1],表中文名称=x['表中文名称'],处置类=x['处置类(R-A21)'],
        非业务=x['是否非业务表'],A19=x['非业务判定(R-A19)'],判据层=x['判据层'],BI=x['所属BI业务项'],
        字段数=len(fl),技术过程字段命中=';'.join(hits),初判=verdict,字段清单=';'.join('%s=%s'%(a,b) for a,b in F[k])[:400]))
with open(os.path.join(OUT,'抽检_MUL-144.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(samp[0])); w.writeheader(); w.writerows(samp)

# ---------- 语义深检：全片穷尽追踪（不只抽检面） ----------
sem=[]
def schk(cid,item,actual,expect,ok,note=''):
    sem.append(dict(编号=cid,检查项=item,实测=str(actual),期望=str(expect),结论='PASS' if ok else 'FAIL',备注=note))
# S1 技术过程字段簇：NORMAL/T1 行中含 >=2 个技术过程字段
trip2=re.compile(r'(retry_count|failure_count|failure_reason|error_msg|send_status|send_flag|send_result|alarm_message|^pull_id$|^pull_status$|^check_status$|^check_result$|^ref_id$|^target_system$|^sync_type$)')
clust=[]
for x in rows:
    k=(x['数据库名'],x['表英文名称'])
    if x['处置类(R-A21)'] in ('EXCLUDE',): continue
    hit=[a for a,_ in F[k] if trip2.search(a)]
    if len(hit)>=2: clust.append((k,x['表中文名称'],x['处置类(R-A21)'],x['是否非业务表'],hit))
normal_clust=[c for c in clust if c[2] in ('NORMAL','T1')]
t2_clust=[c for c in clust if c[2]=='T2']
schk('S1','技术过程字段簇(>=2)全片扫描',f'命中{len(clust)} 其中NORMAL/T1 {len(normal_clust)}/T2 {len(t2_clust)}','同形同判',len(normal_clust)==0,
     '; '.join(f'{c[0][0]}.{c[0][1]}={c[2]}({",".join(c[4])})' for c in normal_clust)+' || T2: '+'; '.join(f'{c[0][0]}.{c[0][1]}' for c in t2_clust))
# S2 BI 机械派生率（与三方对照）
def mechbi(cn,bi):
    base=re.sub(r'(表|主表|明细表)$','',cn)
    return bi in (cn, base+'信息', base+'数据', base+'资料', base+'记录')
biz=[x for x in rows if x['所属BI业务项']!='无（技术实现表）']
mechrows=[x for x in biz if mechbi(x['表中文名称'],x['所属BI业务项'])]
schk('S2','BI 项＝中文名机械派生（禁继承/须实测重写）',f'{len(mechrows)}/{len(biz)}={len(mechrows)/len(biz):.0%}','同批对照 片2/片3/2.2批≈0%',len(mechrows)/len(biz)<=0.10,
     '样例: '+'; '.join(f'{x["表中文名称"]}->{x["所属BI业务项"]}' for x in mechrows[:4]))
# S3 BI 括注率
br=sum(1 for x in biz if re.search(r'（|\(',x['所属BI业务项']))
schk('S3','BI 项带括注比例（SKILL §2.3 自明写法）',f'{br}/{len(biz)}={br/len(biz):.0%}','同批片2 100%/片3 89%',True,'风格差异，非 FAIL')
# S4 系统证据可复核：scs_master_data 的「在挂目录 340 属性行」在业务目录中是否存在本库行
import openpyxl as ox
wb2=ox.load_workbook(os.path.join(ROOT,'04_知识/平台四目录/业务目录.xlsx'),read_only=True); ws2=wb2[wb2.sheetnames[0]]
hdr2=[str(c) for c in next(ws2.iter_rows(min_row=1,max_row=1,values_only=True))]
di=hdr2.index('数据库')
cnt=collections.Counter()
for row in ws2.iter_rows(min_row=2,values_only=True):
    cnt[row[di]]+=1
sm=cnt.get('scs_master_data',0)
schk('S4','scs_master_data 证据「在挂目录 340 属性行」可复核',f'业务目录.xlsx 本库行数={sm}','>0 且 ≈340',sm>0,
     '21 行 scs_master_data 交付行均携此证据串，源头不可复核' if sm==0 else '')
# S5 所属系统在册性：2.2 册内 scs_qms 置信度
reg=list(csv.DictReader(open(os.path.join(ROOT,'20261109_第2.2批_跨域挂载/产物/S0_系统清单_跨域.csv'),encoding='utf-8-sig')))
r10=[x for x in reg if x['序号']=='10'][0]
schk('S5','scs_qms 引 2.2 在册但置信度被抬升',f'2.2 册 序号10 置信度={r10["系统名置信度"]}；本站 38 行填=中，并称「QC PASS」',f'引原值（低）或注明升档依据',r10['系统名置信度']!='低',
     '2.2 册原文：库名 qms 推断·置信度低·〔代决·ADJ 待补号〕；「QC PASS」与在册未经确认状态不符；38 行受影响')
# S6 12 张 factory 误判陈述与实际张数
z=[x for x in csv.DictReader(open(os.path.join(BASE,'输入/参考_第二批切片_S2预判.csv'),encoding='utf-8-sig')) if x['数据库名'] in LIBS]
l15=[x for x in z if x['判据层']=='L1.5-报告数据']
fac=[x for x in l15 if re.search('factory',x['表名'],re.I)]
schk('S6','「存档 12 张 L1.5 中 8 张 factory 误命中」陈述',f'本站切片 判据层L1.5={len(l15)} 其中 factory={len(fac)}','12/8',len(l15)==12 and len(fac)==8,
     '全 292 行口径 L1.5=14/factory=8，与陈述的 12 混合了两种口径')
# S7 备份/副本表处置
baks=[(x['数据库名'],x['表英文名称'],x['表中文名称'],x['处置类(R-A21)'],x['是否非业务表']) for x in rows if re.search(r'(bak|backup|copy\d|_2025\d{4}$|history)',x['表英文名称'],re.I)]
schk('S7','备份/副本/历史表无统一口径（族内不一致）',len(baks),'同类同判',True,
     '; '.join(f'{b[0]}.{b[1]}={b[3]}/非业务{b[4]}' for b in baks))
schk('S8','备份副本表处置口径：bak202404 与 _history 同形不同判',str([b for b in baks if 'bak' in b[1]]),'同形同判或注明差异依据',
     not any('bak' in b[1] and b[3]=='NORMAL' for b in baks),
     'brand_evaluation_sheet_bak202404 判 NORMAL、im_msg_config_receiving_record_history 判 EXCLUDE；两表同属「PI 命名治理明列『备份』技术形态」，但一线判业务、一线判排除，且 bak 行理由未提备份形态')
with open(os.path.join(OUT,'语义抽检_MUL-144.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=['编号','检查项','实测','期望','结论','备注']); w.writeheader(); w.writerows(sem)
print()
print('语义/穷尽追踪',len(sem),'项')
for x in sem: print('  ',x['结论'],x['编号'],x['检查项'],'|',x['实测'][:150])

p=sum(1 for x in mech if x['结论']=='PASS')
print('机械/结构断言', len(mech),'PASS',p,'FAIL',len(mech)-p)
for x in mech:
    if x['结论']=='FAIL': print('  FAIL',x['编号'],x['检查项'],'|',x['实测'][:200])
print('抽检表数',len(samp),f'{len(samp)/139:.1%}')
print('疑似技术过程表（NORMAL/T1 命中）:')
for s in samp:
    if s['初判']=='疑似技术过程表': print('  ',s['数据库名']+'.'+s['表英文名称'],s['表中文名称'],s['处置类'],s['技术过程字段命中'])
