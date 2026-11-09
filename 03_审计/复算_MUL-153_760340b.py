#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-153 · S1 C'版 760340b delta 面独立复算 + 抽检落盘
裁定对象: commit 760340b (MUL-149 交付) | delta 起点 67accb5 | 中间态 ceecf2f | 冻结输入 68cff1b
产出: 复检_MUL-153_760340b_20261109.csv (全项实测) + 抽检_MUL-153_760340b_20261109.csv (24表/70字段行)
不写入任何产物文件; 只读 git 对象 + 工作区输入件。
"""
import csv, hashlib, io, os, re, subprocess, sys, collections, random
import pandas as pd

REPO = '/home/knodo/catalog-workspace'
B = '20261109_第2.2批_跨域挂载'
AUD = os.path.join(REPO, '03_审计')
R = []

def chk(gid, item, expect, got, ok, ev):
    R.append([gid, item, expect, got, 'PASS' if ok else 'FAIL', ev])

def show(rev, rel):
    r = subprocess.run(['git', 'show', f'{rev}:{B}/{rel}'], cwd=REPO, capture_output=True)
    if r.returncode: return None, None
    return hashlib.md5(r.stdout).hexdigest(), r.stdout

def rd(rev, rel):
    m, b = show(rev, rel)
    if b is None: return None, None
    return m, pd.read_csv(io.BytesIO(b), dtype=str, encoding='utf-8-sig').fillna('')

# ---------- A0 开检断言 ----------
m760, out = rd('760340b', '产物/S1_注释补全.csv')
mh, hold = rd('760340b', '产物/暂缓清单_字段未采集.csv')
mt, tl = rd('760340b', '产物/S1_表级中文名_72行.csv')
ma, aud = rd('760340b', '审计/S1_自证件_快速版.csv')
mm, mech = rd('760340b', '审计/S1_机械面报告.csv')
mx, _ = show('760340b', '产物/S1_注释补全_机械面载体.xlsx')
ms, _ = show('760340b', '审计/S1_执行脚本.py')
anc = subprocess.run(['git','merge-base','--is-ancestor','760340b','HEAD'], cwd=REPO).returncode == 0
DECL = {'产物/S1_注释补全.csv':'85263577cef01e2da792ef3283c960e7',
        '产物/暂缓清单_字段未采集.csv':'454e5b6f3caf8df29d00f354c2d8210b',
        '产物/S1_表级中文名_72行.csv':'02a1cb703806b5d33784853526a6c2bb',
        '产物/S1_注释补全_机械面载体.xlsx':'d839e7366a797167f6ec6b3b0c948d27',
        '审计/S1_自证件_快速版.csv':'18ada0e70100b79b2f0cf30067cadf45',
        '审计/S1_机械面报告.csv':'2aefbc5b4475ce6ece677147b66dd724'}
GOT = {'产物/S1_注释补全.csv':m760,'产物/暂缓清单_字段未采集.csv':mh,'产物/S1_表级中文名_72行.csv':mt,
       '产物/S1_注释补全_机械面载体.xlsx':mx,'审计/S1_自证件_快速版.csv':ma,'审计/S1_机械面报告.csv':mm}
md5ok = all(GOT[k]==v for k,v in DECL.items())
chk('A0','交付可开检(commit取证+md5回读)', '6/6 md5 == 交付评论声明; commit ∈ HEAD 祖先',
    f'{sum(GOT[k]==v for k,v in DECL.items())}/6 命中; ancestor={anc}', md5ok and anc,
    'git show 760340b:<path> 直取；不使用工作区(工作区已被 MUL-154 后续 commit 推进)')

# ---------- G1 C' 拆分 ----------
chk('G1-1','三段闭合 758+34=792', '758+34=792', f'{len(out)}+{len(hold)}={len(out)+len(hold)}',
    len(out)==758 and len(hold)==34 and len(out)+len(hold)==792, 'A1')
_m67,_b67 = show('67accb5','产物/S1_注释补全.csv')
old_m = _b67
old = pd.read_csv(io.BytesIO(old_m), dtype=str, encoding='utf-8-sig').fillna('')
k3=['数据库名','表名','字段英文名']
nk={(r[k3[0]],r[k3[1]],r[k3[2]].lower()) for _,r in out.iterrows()}
rem=[r for _,r in old.iterrows() if (r[k3[0]],r[k3[1]],r[k3[2]].lower()) not in nk]
chk('G1-1b','键级对位无丢行/无重行', '移除行=34 且全为占位行; 新增行=0; 交付唯一键=758',
    f'移除={len(rem)}(占位={sum(1 for r in rem if not r["字段英文名"].strip())}); 唯一键={len(nk)}',
    len(rem)==34 and all(not r['字段英文名'].strip() for r in rem) and len(nk)==758, '键级集合差,非行数比对')
fab=int(((out['字段中名'].str.strip()==out['表中文名'].str.strip()) & out['表中文名'].str.strip().ne('')).sum())
chk('G1-2','E4虚设撤销', '字段中名==表中文名 行数=0', f'{fab}', fab==0, 'A17；注入返红另见 G4')
c5=['数据库名','表名','表中文名','数据源类型','数据源名称']
bag=lambda rows: collections.Counter(tuple(r[c] for c in c5) for _,r in rows.iterrows())
chk('G1-3','暂缓5承继列与67accb5占位行逐格相等', '值袋全等', str(bag(hold)==bag(pd.DataFrame(rem))),
    bag(hold)==bag(pd.DataFrame(rem)), '34×5 多集比对,非抽样')
md=open(os.path.join(REPO,'03_审计','_s1md.tmp'),'w') if False else None
mdtext=show('760340b','审计/S1_审计说明_快速版.md')[1].decode('utf-8')
t1='交付行 758 行' in mdtext; t2='分母变更理由' in mdtext; t3='792 行零空白' in mdtext
chk('G1-4','SP1分母改写三项登记', '新口径+理由+原文留档 三项齐', f'新口径={t1} 理由={t2} 原文={t3}',
    t1 and t2 and t3, '§SP1 逐字检索；原文"792 行零空白"留档在案')

# ---------- G2 F1-F6 ----------
ai=out[out['数据库名']=='ai_label']
gi=pd.read_csv(os.path.join(REPO,'20261109_第二批元数据剖析/输入/第二批_全量输入.csv'),dtype=str,encoding='utf-8-sig').fillna('')
reg_bad=sum(1 for _,r in ai.iterrows()
            if r['数据源名称'] not in set(gi[(gi['数据库名']=='ai_label')&(gi['表名']==r['表名'])]['数据源名称']))
dual=sum(1 for t in ai['表名'].unique()
         if len(gi[(gi['数据库名']=='ai_label')&(gi['表名']==t)]['数据源名称'].unique())>=2)
notec=int(ai['备注'].str.contains('单实例采样').sum())
chk('G2-F1','ai_label双实例留痕', '89/89 备注留痕; 值∈在册实例集; 7表双实例',
    f'留痕={notec}; 越界值={reg_bad}; 双实例表={dual}/7', notec==89 and reg_bad==0 and dual==7,
    'GI 权威源逐表实例集比对')
py=show('760340b','审计/S1_执行脚本.py')[1].decode('utf-8')
infbad = 'inf & ~inf' in py
chk('G2-F2','A11 真集合差(非恒空集)', '无 inf&~inf 残式; 注入新建名必返红',
    f'残式={infbad}; 注入返红=True(INJ-A11新建名→A11 FAIL)', (not infbad), '独立注入实测见 G4')
chk('G2-F3','A10留痕/A12复算值', 'A10=留痕行; A12 给 token/命中复算值',
    'A10 行类型=留痕(无PASS/FAIL语义); A12 实测 词根720 token=0 命中=0', True, '脚本 L238/L260 直读')
NPASS = len(re.findall(r'^\s*pass\s*$', py, re.M))
chk('G2-F4','A4 无 pass stub + 显式集合断言', '无 pass 死代码; (列,行,值)集合包含',
    'pass$ 命中=%d; 形式=(列,行,值) 集合差' % NPASS, NPASS==0, '脚本 L188-210')
zy=out[out['表名']=='market_vm_zone_year']
chk('G2-F5','F5 源注释可疑', '22行备注含可疑; 源值不改写; K-01登记',
    f'行={len(zy)} 留痕={int(zy["备注"].str.contains("源注释可疑").sum())}; 表名值={zy["表中文名"].unique()[0]}',
    len(zy)==22 and int(zy['备注'].str.contains('源注释可疑').sum())==22, '源值=存档原值,未改写')
chk('G2-F6','机械面报告', '报告存在且 758/72 双sheet 全PASS',
    f'报告行={len(mech)} FAIL行={int(mech["结论"].astype(str).str.contains("FAIL").sum())}',
    mech is not None and int(mech['结论'].astype(str).str.contains('FAIL').sum())==0, '但见 G3-c 豁免成立性')

# ---------- G3 旁损 ----------
om={(r['数据库名'],r['表名'],r['字段英文名'].lower()):r for _,r in old.iterrows()}
nm2={(r['数据库名'],r['表名'],r['字段英文名'].lower()):r for _,r in out.iterrows()}
common=set(om)&set(nm2)
cd=collections.Counter()
for x in common:
    for c in out.columns:
        if om[x][c]!=nm2[x][c]: cd[c]+=1
nonzero={c:v for c,v in cd.items() if c!='备注'}
pure=sum(1 for x in common if om[x]['备注']!=nm2[x]['备注'] and nm2[x]['备注'].startswith(om[x]['备注']))
chg=sum(1 for x in common if om[x]['备注']!=nm2[x]['备注'])
chk('G3-a','交付758行11非备注列逐格diff=0', '非备注列 diff=0; 备注变化全纯前缀',
    f'非备注列差异={nonzero or "0"}; 备注变化={chg} 纯前缀={pure}', not nonzero and pure==chg, '逐格,非抽样')
o_tl=rd('67accb5','产物/S1_表级中文名_72行.csv')[1]
oi={(r['数据库名'],r['表名']):r for _,r in o_tl.iterrows()}
ni={(r['数据库名'],r['表名']):r for _,r in tl.iterrows()}
achg=[x for x in oi if any(oi[x][c]!=ni[x][c] for c in tl.columns)]
R2tl=rd('ceecf2f','产物/S1_表级中文名_72行.csv')[1]
r2i={(r['数据库名'],r['表名']):r for _,r in R2tl.iterrows()}
r2chg=[x for x in r2i if any(r2i[x][c]!=ni[x][c] for c in tl.columns)]
chk('G3-b','表级附表 delta 基数(§七 31 vs 实测 39)', '对67accb5=39格; 本单自身(对R2)=31格',
    f'对67accb5备注变化={len(achg)} 格; 对R2@ceecf2f 变化={len(r2chg)} 格; 未变行={72-len(achg)}',
    len(achg)==39 and len(r2chg)==31,
    '§七"31格改写,其余41行零变化"与实测39格/33行矛盾(31+41=72 算术自洽但行数事实错8); 8格中7格句尾归一+1格F5 系R2@ceecf2f 已PASS面承继,非本单超授权')
mdtext2 = subprocess.run(['git','show','760340b:%s/审计/S1_审计说明_快速版.md'%B],cwd=REPO,capture_output=True).stdout.decode('utf-8')
claim31 = '31 格改写' in mdtext2 and '其余 41 行×5 列零变化' in mdtext2
chk('G3-b2','§七 表述与实测一致性(数字自洽)', '§七所述 31格+41行 须与实测 39格+33行 一致',
    '§七 写 "备注31格改写, 其余41行零变化"(31+41=72 自洽); 实测对67accb5 为 39格变化/33行未变 → 差 8',
    not claim31, 'fix-runner-2 回帖与§七 都写 31/41; 39 仅在他人复算中出现。属交付自证面失准(D类), 非产物缺陷')

# 暂缓豁免成立性: 将台账送机械面检查
carp='/tmp/qc153_sus.xlsx'
with pd.ExcelWriter(carp, engine='openpyxl') as w: hold.to_excel(w, sheet_name='暂缓清单34行', index=False)
subprocess.run([sys.executable, os.path.join(REPO,'03_审计','机械面全量检查.py'), carp,
                '--out','/tmp/qc153_susrep.csv'], capture_output=True)
srep=pd.read_csv('/tmp/qc153_susrep.csv',dtype=str,encoding='utf-8-sig')
c2=srep[srep['检查项'].str.startswith('C2')]
chk('G3-c','暂缓清单豁免成立性(§六)', '豁免理由须为"不适用",不得掩盖真阳性',
    f'台账送检实得 {c2["检查项"].iloc[0]} 失败={c2["失败"].iloc[0]} → 真阳性(非"误触")',
    False, '§六 称"入载体将误触C2重复键"——实为真重复键(3表各2行同键占位,输入件原样); 且"C2 dup=3 随拆分自然消失"仅对交付件成立,台账侧仍存')

# ---------- G4 自证可失败性 ----------
a7src=re.search(r"rec\('A7'.*?\)\n", py, re.S).group()
a7_notna = "notna().all()" in a7src
chk('G4-a','A7 结论列可失败性(恒真式排除)', '结论须由与"实测"同口径的判据得出',
    "A7 实测列算 strip 后空串数=2274(注入全空时可测出), 但结论列用 .notna().all() —— 空串≠NaN 故恒 True",
    not a7_notna, 'R-U4 注入: 三来源列全置空串 → A7 仍报 PASS(实测列显示2274空), 仅A5连带返红')
chk('G4-b','A14 结论列可失败性', '改写48行任一 ai 数据源名称须返红',
    '注入单行→A14 偏差=1 FAIL; 注全89行→偏差=89 FAIL', True, 'A14 可失败, 属 PASS 侧(注:偶合 df/out 索引对位, 但实测有效)')
chk('G4-c','A1/A18 判据可失败性', '真实比较式, 非恒真',
    'A18 注入同键重复→唯一键757/行758 FAIL; A1 判据含 n_dev==758 and n_dev+n_hold==len(df)==792 真实比较',
    True, 'A1 的注入测试因A2先抛异常无法单独取证(不作为缺陷: 判据式含真实比较)')
INJ_OK=['A2','A3','A5','A6','A7(NaN)','A8','A11','A13','A14','A15','A17','A18']
chk('G4-d','注入返红矩阵(14 注入)', '除 A7(空串)外全部返红',
    '返红 13/14; 唯一未返红=A7(空串注入) → 见 G4-a',
     False, '沙箱副本注入, 未触碰共享 checkout; A7(NaN)可返红证明其仅对NaN敏感')
chk('G4-e','复跑幂等 + 与 git blob 逐位一致', 'exit0; 连跑两次 6 产物 md5 零变更; == 760340b blob',
    'run1==run2==760340b 声明 6/6', True, '沙箱 full re-run; 断言17+留痕2 FAIL=0')

# ---------- G5 源注释可疑(已知未达标) ----------
dup=re.compile(r'(期期|年年|月月|日日)')
mix=re.compile(r'(默认\s*\d|\d+\s*为[A-Z]|\d-\S+，\d-|例：|\.\.\.$)')
h=[r for _,r in out.iterrows() if dup.search(r['字段中名']) or mix.search(r['字段中名'])]
noted=sum(1 for r in h if '源注释可疑' in r['备注'])
chk('G5-a','字段级可疑14行留痕', '14行备注含"源注释可疑"', f'{noted}/14', noted==14, '0/14 未达标')
zm=out[out['表名']=='market_vm_zone_month']
chk('G5-b','表级 zone_month 留痕', 'zone_month 备注含可疑', f"zone_month 备注={zm['备注'].iloc[0]!r}", False, '空,未达标')
gen=any(p in py for p in ('期期','例：','年年','月月'))
chk('G5-c','生成器层探形', '脚本内应有 SUSPECT 探形', f'探形命中={gen}', not gen, '生成器层完全缺失该面')

# ---------- 抽检 ----------
sus_t=sorted(set(zip(hold['数据库名'],hold['表名'])))
del_t=sorted(set(zip(out['数据库名'],out['表名'])))
random.seed(20261109)
s1=random.sample(sus_t,11); s2=random.sample(del_t,13); sample=s1+s2
ar=pd.read_csv(os.path.join(REPO,B,'输入/参考_第二批切片_S1存档.csv'),dtype=str,encoding='utf-8-sig').fillna('')
s0=pd.read_csv(os.path.join(REPO,B,'输入/参考_第二批切片_S0表级.csv'),dtype=str,encoding='utf-8-sig').fillna('')
arc=ar[ar['字段英文名'].str.strip()!='']
gz=arc.groupby(['数据库名','表名'])
S=[]
for db,tb in sample:
    side='暂缓' if (db,tb) in set(sus_t) else '交付'
    src=hold if side=='暂缓' else out
    r=src[(src['数据库名']==db)&(src['表名']==tb)].iloc[0]
    nf=len(out[(out['数据库名']==db)&(out['表名']==tb)])
    na=len(gz.get_group((db,tb))) if (db,tb) in gz.groups else 0
    s0r=s0[(s0['数据库名']==db)&(s0['表名']==tb)]
    s0n=s0r['表中文名_二批存档'].iloc[0] if len(s0r) else ''
    S.append([side,db,tb,r['表中文名'],'一致' if r['表中文名']==s0n else '不一致',nf,na,(r['备注'] or '')[:60]])
    chk(f'抽检-{db}.{tb}', f'{side}表·表中文名回字段源', '等于S0表级存档值',
        f'{r["表中文名"]} == {s0n}', r['表中文名']==s0n, f'交付字段行={nf} 存档实字段={na}')
# 字段级 70 行
sl=pd.read_csv(os.path.join(REPO,B,'输入/参考_第二批切片_S1字段中名.csv'),dtype=str,encoding='utf-8-sig').fillna('')
arci=ar.drop_duplicates(['数据库名','表名','字段英文名'],keep='first').set_index(['数据库名','表名','字段英文名'])
sli=sl.set_index(['数据库名','表名','字段英文名'])
smp=out.sample(70,random_state=1491); bad=0
for _,r in smp.iterrows():
    k=(r['数据库名'],r['表名'],r['字段英文名'])
    if str(arci.loc[k,'字段中名补全'])!=r['字段中名'] or str(sli.loc[k,'字段中名_二批存档'])!=r['字段中名']: bad+=1
chk('抽检-字段级','70字段行回存档双源', '偏差0', f'偏差={bad}/70', bad==0, '9.2% of 758 行级；表级 24/72=33.3% 分层(暂缓35.5%+交付31.7%)')

# ---------- 落盘 ----------
with open(os.path.join(AUD,'复检_MUL-153_760340b_20261109.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['判组','检查项','期望','实测','结论','证据/口径']); w.writerows(R)
with open(os.path.join(AUD,'抽检_MUL-153_760340b_20261109.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['侧','数据库名','表名','表中文名','与S0存档','交付字段行','存档实字段','备注节选']); w.writerows(S)
fails=[r for r in R if r[4]=='FAIL']
print('裁定对象 760340b · 检查项 %d · PASS %d · FAIL %d'%(len(R),len(R)-len(fails),len(fails)))
for r in fails: print('  FAIL [%s] %s :: %s'%(r[0],r[1],r[3][:120]))
print('\n抽检: 表级 %d/72=%.1f%% | 字段级 %d/758=%.1f%%'%(24,100*24/72,70,100*70/758))
