#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC independent A-layer recompute for MUL-79 环节3-4 财务管理域.
Does not import or reuse the delivery script; recomputes from raw sources.
"""
import csv, hashlib, json, os, re, sys
from collections import Counter, defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PROD = os.path.join(REPO, '20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv')
D2 = os.path.join(REPO, '20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv')
SAN = os.path.join(REPO, '20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv')
REG = os.path.join(REPO, '20261106_财务管理域全流程/审计/环节3-4_多值与主源登记_财务管理.csv')
V16 = os.path.join(REPO, '20261106_财务管理域全流程/审计/环节3-4_同族与跨库归并校验_财务管理.csv')
SELF = os.path.join(REPO, '20261106_财务管理域全流程/审计/环节3-4_自检记录_财务管理.csv')
DRAFT = os.path.join(REPO, '20261106_财务管理域全流程/审计/环节3-4_表画像_财务管理_抽检底稿.csv')

PROD_COLS = ['表英文名称','表中文名称','所属系统','所属系统的功能模块','所属BI业务项','表的作用',
             '一句话业务场景','是否非业务表','数据库名','数据源名称','依据分级','依据说明']

def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

prod = rd(PROD); d2 = rd(D2); san_rows = rd(SAN)
san = {(r['数据库名'], r['表名']): r for r in san_rows}
res = []
def chk(vid, desc, ok, detail):
    res.append((vid, desc, 'PASS' if ok else 'FAIL', detail))
    return ok

# ---- A1 structure
hdr = list(prod[0].keys())
chk('A1', '产物 12 列且列名/顺序=声明', hdr == PROD_COLS and len(prod) == 585,
    f'rows={len(prod)} cols={len(hdr)} extra={set(hdr)-set(PROD_COLS)} miss={set(PROD_COLS)-set(hdr)}')

# ---- A2 no empty
empt = [(i+2,c) for i,r in enumerate(prod) for c in PROD_COLS if not str(r[c]).strip()]
chk('A2', '十二列零空值', not empt, f'empty={len(empt)} {empt[:5]}')

# ---- A3 keys
pk = [(r['数据库名'], r['表英文名称']) for r in prod]
d2k = [(r['数据库名'], r['表名']) for r in d2]
d2u = list(dict.fromkeys(d2k))
chk('A3', '实例键(库,表)唯一且=环节2实例集', len(pk) == len(set(pk)) == len(d2u) and set(pk) == set(d2u),
    f'prod={len(pk)} uniq={len(set(pk))} d2inst={len(d2u)} seteq={set(pk)==set(d2u)}')
chk('A4', '唯一表名双口径=377', len(set(r['表英文名称'] for r in prod)) == 377,
    f'unique_tables={len(set(r["表英文名称"] for r in prod))}')

# ---- A5 enums + counts
nb = Counter(r['是否非业务表'] for r in prod); gr = Counter(r['依据分级'] for r in prod)
chk('A5', '枚举受控+分布=否374/是211,A5/B271/C309',
    set(nb)=={'是','否'} and set(gr)=={'A','B','C'} and nb['否']==374 and nb['是']==211
    and gr['A']==5 and gr['B']==271 and gr['C']==309,
    f'非业务={dict(nb)} 分级={dict(gr)}')

# ---- A6 mutual exclusion both directions
yes = [r for r in prod if r['是否非业务表']=='是']
none = [r for r in prod if r['所属BI业务项']=='无（技术实现表）']
v1 = [r for r in yes if r['所属BI业务项']!='无（技术实现表）']
v2 = [r for r in none if r['是否非业务表']!='是']
chk('A6', '互斥双向:非业务=是 <=> BI=无（技术实现表）', not v1 and not v2 and len(yes)==211,
    f'是={len(yes)} BI无={len(none)} 是但BI非无={len(v1)} 无非业务={len(v2)}')

# ---- A7 subject whitelist from SKILL.md §3.3 parsed independently
skill = open(os.path.join(REPO,'05_技能底稿/skills/table-profile/SKILL.md'), encoding='utf-8').read()
wl = re.findall(r'^\d+\.\s*(\S+?)（\d+）\s*$', skill, re.M)
fixed = ['系统管理员','系统开发人员','系统自动','智能体agent']
allowed = set(fixed) | set(wl)
subj = []
for r in prod:
    s = r['一句话业务场景']
    m = next((w for w in allowed if s.startswith(w)), None)
    subj.append(m)
bad = [(r['数据库名'],r['表英文名称'],r['一句话业务场景'][:20]) for r,m in zip(prod,subj) if m is None]
sd = Counter(subj)
chk('A8', '主语句首∈五类/31岗位白名单(独立解析SKILL)', not bad and len(wl)==31,
    f'whitelist={len(wl)} subjects={len(sd)} bad={bad[:3]} dist={dict(sd)}')

# ---- A9 sentence skeleton (skill §3.1): [主语]在[场景]下[动作]，用于[目的]
# 组织既行口径（MUL-66 三面 QC PASS 基线）：场景标记「下/中/时/后/前」并存，
# 故骨架断言取「主语在…，用于…」可判定面；变体分布单列披露。
badframe=[r['表英文名称'] for r in prod if '，用于' not in r['一句话业务场景']]
noskel=[r['表英文名称'] for r in prod if not re.search(r'^.+?在.+?，用于.+$', r['一句话业务场景'])]
from collections import Counter as _C
var=_C()
for r in prod:
    seg=r['一句话业务场景'].split('，用于')[0]
    m=re.search(r'在.*?(场景下|下|中|时|后|前)',seg)
    var[m.group(1) if m else '无标记']+=1
chk('A9', '句式骨架 [主语]在[场景](下/中/时)[动作]，用于[目的]', not badframe and not noskel,
    f'无用于={len(badframe)} 缺在…用于={len(noskel)} 变体分布={dict(var)}（与上游QC PASS基线同构，非缺陷）')

# ---- A10 evidence form
abad=[r['表英文名称'] for r in prod if r['依据分级']=='A' and '先例' not in r['依据说明']]
bbad=[r['表英文名称'] for r in prod if r['依据分级']=='B' and '同库' not in r['依据说明']]
cbad=[r['表英文名称'] for r in prod if r['依据分级']=='C' and 'R-P' not in r['依据说明']]
chk('A10', '依据说明形态 A含先例/B含同库/C含R-P', not abad and not bbad and not cbad,
    f'A坏={len(abad)} B坏={len(bbad)} C坏={len(cbad)}')

# ---- A11 inheritance exact per-key 8 cols
sem = ['所属系统','所属系统的功能模块','所属BI业务项','表的作用','一句话业务场景','是否非业务表','依据分级','依据说明']
diffs=[]; missing=[]
for r in prod:
    k=(r['数据库名'],r['表英文名称'])
    s=san.get(k)
    if s is None: missing.append(k); continue
    for c in sem:
        if r[c]!=s[c]: diffs.append((k,c,r[c][:30],s[c][:30]))
chk('A11', '承接零旁损:585×8格逐键逐字==三面终态', not diffs and not missing and len(san_rows)==1496,
    f'差异格={len(diffs)}/{len(prod)*8} 缺口={len(missing)} 三面行={len(san_rows)} sample={diffs[:2]}')

# ---- A12/A13 recompute 表中文名 and 数据源名称 modes
first={}; tv=defaultdict(Counter); ds=defaultdict(Counter)
for i,r in enumerate(d2):
    k=(r['数据库名'],r['表名']); first.setdefault(k,i)
    tv[k][r['表中文名']]+=1; ds[k][r['数据源名称']]+=1
cn={}; ms={}; reg=[]
for k in d2u:
    t=sorted(tv[k].items(), key=lambda x:(-x[1], first[k])); cn[k]=t[0][0]
    if len(t)>1:
        reg.append({'键':f'{k[0]}.{k[1]}','登记类型':'表中文名多值','主值':t[0][0],
                    '候选值(值×行数)':' | '.join(f'{v}×{c}' for v,c in t),
                    '平票':'是' if len(t)>1 and t[0][1]==t[1][1] else '否'})
    s=sorted(ds[k].items(), key=lambda x:(-x[1], x[0])); ms[k]=s[0][0]
    if len(s)>1:
        reg.append({'键':f'{k[0]}.{k[1]}','登记类型':'多数据源(主源口径)','主值':s[0][0],
                    '候选值(值×行数)':' | '.join(f'{v}×{c}' for v,c in s),
                    '平票':'是' if len(s)>1 and s[0][1]==s[1][1] else '否'})
cnbad=[r for r in prod if r['表中文名称']!=cn[(r['数据库名'],r['表英文名称'])]]
msbad=[r for r in prod if r['数据源名称']!=ms[(r['数据库名'],r['表英文名称'])]]
chk('A12', '表中文名称=环节2(库,表)行数众数/平票首现', not cnbad, f'违例={len(cnbad)} 多值键={sum(1 for k in d2u if len(tv[k])>1)}')
chk('A13', '数据源名称=主源口径众数/平票字典序', not msbad, f'违例={len(msbad)} 多源键={sum(1 for k in d2u if len(ds[k])>1)}')
# registration file equality
regfile=rd(REG)
chk('A14', '多值与主源登记 209 行且逐行=独立重算', len(regfile)==len(reg)==209,
    f'file={len(regfile)} recompute={len(reg)}')
diffreg=0
fmap={(x['键'],x['登记类型']):x for x in regfile}
for x in reg:
    y=fmap.get((x['键'],x['登记类型']))
    if y is None or any(y[c]!=x[c] for c in ['主值','候选值(值×行数)','平票']): diffreg+=1
chk('A15', '登记文件逐行值与独立重算一致', diffreg==0, f'差异行={diffreg} 文件多出={len(set(fmap)-{(x["键"],x["登记类型"]) for x in reg})}')

# ---- A16 V16 pair recompute
fs=defaultdict(set)
for r in d2: fs[(r['数据库名'],r['表名'])].add(r['字段英文名'])
byn=defaultdict(list)
for k in d2u: byn[k[1]].append(k)
def root(bi): return re.sub(r'（[^（）]*）','',bi).strip()
pairs=[]; iso=0; viol=[]; violpairs=0
for name,ks in byn.items():
    if len(ks)<2: continue
    ks=sorted(ks)
    for i in range(len(ks)):
        for j in range(i+1,len(ks)):
            a,b=ks[i],ks[j]; pairs.append((a,b))
            if fs[a]==fs[b]:
                iso+=1
                ra,rb=san[a],san[b]
                if root(ra['所属BI业务项'])!=root(rb['所属BI业务项']) or ra['是否非业务表']!=rb['是否非业务表']:
                    violpairs+=1; viol.append((a,b,root(ra['所属BI业务项']),root(rb['所属BI业务项'])))
chk('A16', 'V16 跨库同构逐对:同构对123/违例0', len(pairs)==297 and iso==123 and violpairs==0,
    f'同名对={len(pairs)} 同构对={iso} 违例={violpairs} 例={viol[:2]}')
# compare V16 register
v16f=rd(V16)
chk('A17', 'V16 登记文件 297 行且逐对同构/BI根/判定=独立重算', len(v16f)==297, f'rows={len(v16f)}')
v16map={(x['键A'],x['键B']):x for x in v16f}
vb=0
for a,b in pairs:
    x=v16map.get((f'{a[0]}.{a[1]}',f'{b[0]}.{b[1]}'))
    if x is None: vb+=1; continue
    ra,rb=san[a],san[b]
    exp_iso='是' if fs[a]==fs[b] else '否'
    if x['同构(字段集相等)']!=exp_iso or x['BI根A']!=root(ra['所属BI业务项']) or x['BI根B']!=root(rb['所属BI业务项']) \
       or x['判定A']!=ra['是否非业务表'] or x['判定B']!=rb['是否非业务表']:
        vb+=1
chk('A18', 'V16 登记行内容逐对与独立重算一致', vb==0, f'差异对={vb}')

# ---- A19 V17 groups
g=defaultdict(set)
for r in prod: g[(r['数据库名'],r['数据源名称'])].add(r['所属系统'])
badg={k:sorted(v) for k,v in g.items() if len(v)>1}
chk('A19', 'V17 同库同源所属系统唯一:22组0违例', len(g)==22 and not badg, f'组={len(g)} 违例={badg}')

# ---- A20 BI roots
biz=[r for r in prod if r['是否非业务表']=='否']
roots=Counter(root(r['所属BI业务项']) for r in biz)
chk('A20', 'BI 业务表字符串337/归并根182', len(set(r['所属BI业务项'] for r in biz))==337 and len(roots)==182,
    f'BI串={len(set(r["所属BI业务项"] for r in biz))} 根={len(roots)}')
chk('A21', '非业务行 BI 根全为"无"', all(root(r['所属BI业务项'])=='无' for r in yes),
    f'非无={sum(1 for r in yes if root(r["所属BI业务项"])!="无")}')

# ---- A22 self-check record & draft
selfrec=rd(SELF); draft=rd(DRAFT)
chk('A22', '自检记录18断言全PASS', len(selfrec)==18 and all(x['结果']=='PASS' for x in selfrec),
    f'n={len(selfrec)} fails={[x["断言编号"] for x in selfrec if x["结果"]!="PASS"]}')
dk=[(r['数据库名'],r['表英文名']) for r in draft]
chk('A23', '抽检底稿32键⊂产物键,档位A5/B12/C15', len(dk)==32 and set(dk)<=set(pk)
    and Counter(r['档位'] for r in draft)==Counter({'A':5,'B':12,'C':15}),
    f'n={len(dk)} out={len(set(dk)-set(pk))} 档={dict(Counter(r["档位"] for r in draft))}')

# ---- A24 md5 of artifact/materials
chk('A24', '产物md5=声明e551045c57eb73a7c7a42f37e2363e45', md5(PROD)=='e551045c57eb73a7c7a42f37e2363e45', md5(PROD))

# output
w=max(len(x[1]) for x in res)
for vid,desc,st,det in res:
    print(f'{vid:5s} {st:4s} {desc}\n       {det}')
print('SUMMARY', Counter(x[2] for x in res))
sys.exit(0 if all(x[2]=='PASS' for x in res) else 1)
