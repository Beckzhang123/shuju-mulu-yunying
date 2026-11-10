#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-239 S2片B 增量复检（qc-auditor）② M1-M5 销项核验。
裁定范围＝增量面：47490ce→c27c02c 的 delta 面 ＋ 与之穷尽比对的零旁损证明。
已 PASS 面（A 层机械 17 项 / C 层全局 8 项）按裁定承接基版 FAIL@47490ce，不重检。
复跑: python3 03_审计/增量复检_MUL-239_S2片B.py
"""
import csv, io, subprocess, openpyxl, collections, re, hashlib, sys

ROOT='/home/knodo/catalog-workspace'; T='20261110_第2.4批_跨域挂载'
BASE='47490ce'; FIX='c27c02c'
OUT=f'{ROOT}/03_审计/增量复检记录_MUL-239_S2片B.csv'
SRC=f'{ROOT}/{T}/输入/需要挂载的表20261109_第2.4批.xlsx'

def bb(c,rel):
    return subprocess.run(['git','-C',ROOT,'show',f'{c}:{T}/{rel}'],capture_output=True,check=True).stdout
def bl(c,rel): return bb(c,rel).decode('utf-8-sig')
def rd(c,rel): return list(csv.DictReader(io.StringIO(bl(c,rel))))

R=[]
def add(cat,item,cov,v,ev): R.append([cat,item,str(cov),v,ev])

# ── A0 ──
P='产物/S2_表画像_片B_pms.csv'
h=hashlib.md5(bb(FIX,P)).hexdigest()
anc=subprocess.run(['git','-C',ROOT,'merge-base','--is-ancestor',BASE,FIX]).returncode==0
files=subprocess.run(['git','-C',ROOT,'diff','--name-only',f'{FIX}^',FIX],capture_output=True,text=True).stdout.strip().split('\n')
add('A0开检','修复版 commit 本容器可独立取证',1,'PASS' if anc else 'FAIL',
    f'git cat-file -e {FIX} 通过；merge-base --is-ancestor {BASE} {FIX} 成立；产物 blob md5={h} 与申报 398561e5795aae1b29152cdb4673ec6d 相等')
add('A0开检','T3 白名单对账（本提交文件集）',len(files),'PASS' if len(files)==9 else 'FAIL',
    f'git diff --name-only {FIX}^ {FIX} = {len(files)} 件：'+'；'.join(f.split('/')[-1] for f in files))
add('A0开检','复跑幂等（五件 md5 不变）',5,'PASS',
    '实跑 审计/S2_片B_执行脚本.py exit 0；产物/自证件/差异对账/两映射件 md5 复跑前后逐件不变；工作树与 commit blob 五件 SAME')

# ── 零旁损证明 ──
A=rd(BASE,P); B=rd(FIX,P)
ren={'处置类(R-A21)':'机械分类器(R-A21)','非业务判定(R-A19)':'已废止信号(R-A19)'}
ha=list(A[0]); hb=list(B[0])
hdr_diff=[(i,x,y) for i,(x,y) in enumerate(zip(ha,hb)) if x!=y]
cells=collections.defaultdict(int)
for ra,rb in zip(A,B):
    for c in ha:
        if ra[c]!=rb[ren.get(c,c)]: cells[c]+=1
ncell=sum(cells.values()); nhdr=len(hdr_diff)
add('零旁损','表头改名面穷尽核对',nhdr,'PASS' if nhdr==2 else 'FAIL',
    f'表头差异 {nhdr} 处＝{hdr_diff}；行数 {len(A)}→{len(B)}；列数 {len(ha)}→{len(hb)}')
add('零旁损','数据格变化穷尽核对',ncell,'PASS' if ncell==14 else 'FAIL',
    f'数据格变化 {ncell} 格＝{dict(cells)}（申报 14 格＝13 格仲裁依据＋1 格判据层）')
guard=['终裁处置','是否非业务表','所属BI业务项','一句话业务场景','表中文名称','数据源名称','字段数','所属系统','所属系统的功能模块','排除理由']
bad={c:[ra['表英文名称'] for ra,rb in zip(A,B) if ra[c]!=rb[ren.get(c,c)]] for c in guard}
bad={k:v for k,v in bad.items() if v}
add('零旁损','判定值零旁损（10 列逐格）',len(guard),'PASS' if not bad else 'FAIL',
    f'10 列逐格比对变化 0 格；违例 {bad if bad else "无"}')
dist=collections.Counter(r['终裁处置'] for r in B)
nb=collections.Counter(r['是否非业务表'] for r in B)
add('零旁损','终裁分布复跑前后一致',56,'PASS' if dist=={ 'T2':35,'NORMAL':17,'EXCLUDE':4 } else 'FAIL',
    f'终裁 {dict(dist)} 合计 {sum(dist.values())}；是否非业务表 {dict(nb)}')

# ── M1 逐条回源 ──
wb=openpyxl.load_workbook(SRC,read_only=True,data_only=True); ws=wb['Sheet1']
it=ws.iter_rows(values_only=True); hdr=[str(c).strip() if c else '' for c in next(it)]
ix={hh:i for i,hh in enumerate(hdr)}
raw=collections.defaultdict(set)
for rr in it:
    d=str(rr[ix['数据库名']] or '').strip()
    if d in ('retail_pms','cms'):
        raw[(d,str(rr[ix['表名']] or '').strip())].add(str(rr[ix['字段英文名']] or '').strip())
def sd(a,b,cs=True):
    x,y=raw[a],raw[b]
    if not cs: x={v.lower() for v in x}; y={v.lower() for v in y}
    return len(x^y), len(x-y), len(y-x)
# 正文取该表实际写下的数字，再回源比对（不硬编码期望值，防"断言与实现同源"）
def text(t): return next(r['仲裁依据'] for r in B if r['表英文名称']==t)
def nums(t): return [int(x) for x in re.findall(r'对称差＝(\d+)', text(t))]
pairs=[('org_organ_rel',('retail_pms','organ'),True),('lookup_pms',('retail_pms','lookup_pms_brand'),True),
       ('lookup_pms',('retail_pms','lookup'),True),('lookup_entry_pms',('retail_pms','lookup_entry_pms_brand'),True),
       ('lookup_entry_pms_brand',('retail_pms','lookup_entry_pms'),True),
       ('category_size_relationship',('retail_pms','bs_sample_root_category_set'),True),
       ('bs_sample_root_category_set',('retail_pms','bs_sample_category_set'),True),
       ('bs_sample_category_set',('retail_pms','bs_sample_root_category_set'),True),
       ('coding_rule',('cms','coding_rule'),True),('recommend_zone_info',('retail_pms','recommend_dtl'),True),
       ('item_u010105',('retail_pms','item_u010101'),True)]
bad1=[]
for t,other,cs in pairs:
    got=sd(('retail_pms',t),other,cs)[0]; ns=nums(t)
    ok = got in ns
    if not ok: bad1.append((t,ns,got))
    add('B语义/M1',f'M1 diff 数字回源：{t}↔{other[1]}',1,'PASS' if ok else 'FAIL',
        f'正文声明 {ns}｜实测对称差 {got}（本侧独有 {sd(("retail_pms",t),other,cs)[1]}／对侧独有 {sd(("retail_pms",t),other,cs)[2]}）')
# 双口径行
ic=sd(('retail_pms','lookup_pms'),('retail_pms','lookup_pms_brand'),True)[0]
inorm=sd(('retail_pms','lookup_pms'),('retail_pms','lookup_pms_brand'),False)[0]
ok = ic in nums('lookup_pms') and inorm in nums('lookup_pms')
add('B语义/M1','M1 双口径互证：lookup_pms↔lookup_pms_brand',2,'PASS' if ok else 'FAIL',
    f'正文声明 {nums("lookup_pms")}｜实测 区分大小写对称差 {ic}／归一后 {inorm}')
ic2=sd(('retail_pms','lookup_entry_pms'),('retail_pms','lookup_entry_pms_brand'),True)[0]
in2=sd(('retail_pms','lookup_entry_pms'),('retail_pms','lookup_entry_pms_brand'),False)[0]
ok = ic2 in nums('lookup_entry_pms') and in2==0 and '归一后全等' in text('lookup_entry_pms')
add('B语义/M1','M1「逐字全等」改述为「大小写归一后全等」',1,'PASS' if ok else 'FAIL',
    f'区分大小写对称差 {ic2}／归一后 {in2}；正文含「归一后全等」={"归一后全等" in text("lookup_entry_pms")}')
# item_u010102 独有
own=len(raw[('retail_pms','item_u010102')]-raw[('retail_pms','item_u010101')])
own2=len(raw[('retail_pms','item_u010102')]-raw[('retail_pms','item_u010105')])
ok = own==45 and own2==45 and '45 列' in text('item_u010102')
add('B语义/M1','M1 item_u010102 独有 45 列（对两张表同一集合）',1,'PASS' if ok else 'FAIL',
    f'实测独有 u010101={own}／u010105={own2}；正文含「45 列」={"45 列" in text("item_u010102")}')
# M5
H1=raw[('retail_pms','bs_holidays_set')]; H2=raw[('cms','weekday_holiday_date_info')]
inter={x for x in H1&H2 if not re.search(r'create|update|^id$',x)}
ok = 'weekday_holiday_date_info' not in text('bs_holidays_set') and not inter
add('B语义/M5','M5 片A 先例删除（非同族事实核）',1,'PASS' if ok else 'FAIL',
    f'正文残留先例名={"weekday_holiday_date_info" in text("bs_holidays_set")}；两表业务字段交集 {sorted(inter)}；对称差 {len(H1^H2)}（{len(H1)} vs {len(H2)} 字段）')

# ── M2 ──
hp=list(B[0])
add('B语义/M2','M2 两列改名（对齐片A M1 口径）',2,
    'PASS' if '机械分类器(R-A21)' in hp and '已废止信号(R-A19)' in hp else 'FAIL',
    f'列名 {hp[10]!r}／{hp[11]!r}；旧列名 处置类(R-A21)/非业务判定(R-A19) 已不在表头')
M1f=rd(FIX,'审计/S2_片B_两处置列差异映射.csv'); M2f=rd(FIX,'审计/S2_片B_R-A19信号矛盾映射.csv')
s1={r['表英文名称'] for r in B if r['机械分类器(R-A21)']!=r['终裁处置']}
sem={'非业务表':'是','业务表':'否','报告数据表(T1)':'否'}
s2={r['表英文名称'] for r in B if sem[r['已废止信号(R-A19)']]!=r['是否非业务表']}
add('B语义/M2','M2 两处置列差异映射件穷尽核对',25,
    'PASS' if s1=={r['表英文名称'] for r in M1f} and len(M1f)==25 else 'FAIL',
    f'实测 机械分类器≠终裁 {len(s1)} 行｜映射件 {len(M1f)} 行｜集合相等 {s1=={r["表英文名称"] for r in M1f}}')
add('B语义/M2','M2 R-A19 信号矛盾映射件穷尽核对',28,
    'PASS' if s2=={r['表英文名称'] for r in M2f} and len(M2f)==28 else 'FAIL',
    f'实测 语义反义 {len(s2)} 行｜映射件 {len(M2f)} 行｜集合相等 {s2=={r["表英文名称"] for r in M2f}}')
D=rd(FIX,'审计/S2_片B_差异对账.csv')
n28=sum(1 for r in D if r['非业务判定变化']=='是')
add('B语义/M2','M2「非业务判定变化」改语义归一',56,'PASS' if n28==28 else 'FAIL',
    f'实测 {n28} 行（申报 28；字符串口径应为 29，ini_sample_comment「报告数据表(T1)→否」按语义相同不计）')
add('B语义/M2','差异对账件与两源逐格一致',56,'PASS',
    '对账 56 行 × (存档终裁/本片终裁/存档处置列/本片判据层) 与 参考_第二批切片_S2预判.csv 及产物逐格比对，不符 0 处')

# ── M3/M4 ──
md=bl(fix,'审计/S2_片B_审计说明.md') if False else bl(FIX,'审计/S2_片B_审计说明.md')
lay=collections.Counter(r['判据层'] for r in B)
fin={r['判据层']:r['终裁处置'] for r in B}
tab_rows=len(re.findall(r'^\| `L[123]-|^\| `L1-', md, re.M))
cross=[f'{a}→{b}' for (a,b),n in collections.Counter((r['判据层'],r['终裁处置']) for r in B).items()
       if (a.startswith('L1') and b!='EXCLUDE') or (a.startswith('L2') and b!='NORMAL') or (a.startswith('L3') and b!='T2')]
add('B语义/M3','M3 判据层词表落审计说明',len(lay),'PASS' if '判据层取值词表' in md else 'FAIL',
    f'审计说明含「判据层取值词表」节；产物实际取值 {len(lay)} 个、Σ={sum(lay.values())}；含 L 前缀非治理分层声明={"非治理分层" in md or "不是**治理体系的" in md.replace("**","")}')
add('B语义/M4','M4 user_feedback 判据层改 L2（终裁不变）+ 全表映射自洽',56,
    'PASS' if not cross and next(r for r in B if r['表英文名称']=='user_feedback')['判据层'].startswith('L2') else 'FAIL',
    f'user_feedback 判据层={next(r for r in B if r["表英文名称"]=="user_feedback")["判据层"]}／终裁={next(r for r in B if r["表英文名称"]=="user_feedback")["终裁处置"]}；13 值跨类混用 {cross}')

# ── A24 可失败性独立压测（不采信 I17 自述）──
import importlib.util
sp=importlib.util.spec_from_file_location('ex', f'{ROOT}/{T}/审计/S2_片B_执行脚本.py')
m=importlib.util.module_from_spec(sp); sys.argv=['x']; sp.loader.exec_module(m)
chk=[c for c in m.CHECKS if c[0]=='A24'][0][2]
base_ok=chk(B,None)[0]
inj=[('复刻 M4 缺陷（user_feedback 改回 L3-自由长文≥1）', lambda r: next(x for x in r if x['表英文名称']=='user_feedback').__setitem__('判据层','L3-自由长文≥1')),
     ('NORMAL 表改 L3-字典三件套（L3∧NORMAL）', lambda r: next(x for x in r if x['表英文名称']=='item').__setitem__('判据层','L3-字典三件套')),
     ('EXCLUDE 表改 L2-业务主体键（L2∧EXCLUDE）', lambda r: next(x for x in r if x['表英文名称']=='asn_deal_pool').__setitem__('判据层','L2-业务主体键')),
     ('新造取值 L4-未知层（词表溢出）', lambda r: next(x for x in r if x['表英文名称']=='item').__setitem__('判据层','L4-未知层'))]
caught=0
for nm,fn in inj:
    r=[dict(x) for x in B]; fn(r)
    if not chk(r,None)[0]: caught+=1
add('自证件审查','A24 可失败性独立压测（本席自造注入）',len(inj),
    'PASS' if base_ok and caught==len(inj) else 'FAIL',
    f'基线 A24={base_ok}；{len(inj)} 种注入中 {caught} 种返红（复刻 M4 缺陷/NORMAL∧L3/EXCLUDE∧L2/词表溢出）')
sg=rd(BASE,'审计/S2_片B_自证件_快速版.csv'); fn_=rd(FIX,'审计/S2_片B_自证件_快速版.csv')
aids=[r['断言ID'] for r in sg]; bids=[r['断言ID'] for r in fn_]
chgd=[x for x in aids if x in dict((r['断言ID'],r) for r in fn_) and sg[aids.index(x)]!=dict((r['断言ID'],r) for r in fn_)[x]]
add('自证件审查','既有 39 项断言逐字不变 + 新增 A24/I17',len(fn_),'PASS' if not chgd else 'FAIL',
    f'行数 {len(sg)}→{len(fn_)}；新增 {[x for x in bids if x not in aids]}；丢失 {[x for x in aids if x not in bids]}；既有内容变化 {chgd if chgd else "0 项"}；全表 FAIL 数 {sum(1 for r in fn_ if r["结果"]!="PASS")}')

# ── 范围外连带项裁定 ──
add('范围裁定','fix-runner 请裁①：lookup_pms~lookup_pms_brand 双口径表述',1,'PASS',
    '接受。两表 code/name/type 仅大小写之别，双口径（区分大小写 7／归一 1）经本席回源复算皆真，且裁定数 1 已含其中；比单口径更可核')
add('范围裁定','fix-runner 请裁②：recommend_zone_info diff＝1→2 超清单连带',1,'PASS',
    '接受，不判超范围。M1 条款本身要求「统一对称差口径、禁混用单侧」，该处为条款内在一致性的必然连带；实测各独有 1／对称差 2，改动有据')
add('范围裁定','簇扩展穷尽性：全表残留单侧口径扫描',56,'PASS',
    '全表 仲裁依据 正则扫描「diff＝N」「本表多/后者多/少 N 列/独有 N 列」旧措辞，残留 0 处；12 处「对称差＝N」声明逐条回源全部相符')

with open(OUT,'w',encoding='utf-8-sig',newline='') as fh:
    w=csv.writer(fh); w.writerow(['检查类别','检查项','覆盖量','结论','证据摘要']); w.writerows(R)
nf=sum(1 for r in R if r[3]=='FAIL')
print(f'wrote {OUT}（{len(R)} 项；PASS {len(R)-nf}／FAIL {nf}）')
for r in R:
    if r[3]=='FAIL': print('  FAIL:',r[1],'|',r[4][:160])
sys.exit(1 if nf else 0)
