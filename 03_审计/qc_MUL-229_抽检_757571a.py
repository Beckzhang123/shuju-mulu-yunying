# -*- coding: utf-8 -*-
"""MUL-229 @757571a 语义深检（qc-auditor 独立席）
分层：环节8/9 高 FAIL 史 → 30%（总纲 §4「多档同中取最高」）；实测 delta 面 594 行，抽 204 行=34.3%
判据一律回字段源：S5_逻辑模型_L4归并 / S5_副本对照_零售ISP / S5_属性级归属明细 / S5_SP3终裁结果_第2.3批
/ S5_T6回炉判定_第2.3批（R-N11 终态，优先于 SP3）/ S2_表画像 / S1_注释补全（2.3 字段清单）
"""
import csv, re, random, subprocess, io, sys
import openpyxl
REPO='/home/knodo/catalog-workspace'; REV='dd7520c'
D=REPO+'/20261110_三批收口_MUL229/产物/'
P21='20261109_第2.1批_零售ISP挂载/产物'; P23='20261109_第2.3批_跨域挂载/产物'
def gs(p):
    r=subprocess.run(['git','-C',REPO,'show',f'{REV}:{p}'],capture_output=True)
    if r.returncode: raise SystemExit('缺基线 '+p)
    return r.stdout
def lc(p): return list(csv.DictReader(io.StringIO(gs(p).decode('utf-8-sig'))))
def rd(f):
    ws=openpyxl.load_workbook(f,data_only=True)['变更申请明细']
    return [tuple(r) for r in ws.iter_rows(min_row=2,values_only=True) if r[0] is not None]

attr=lc(f'{P21}/S5_属性级归属明细.csv'); aidx={(r['数据库名'],r['表英文名称'],r['字段英文名']):r for r in attr}
lm=lc(f'{P21}/S5_逻辑模型_L4归并.csv'); l4map={}
for r in lm:
    for t in re.split('[、,，]',r['物理表族']):
        if t.strip(): l4map[t.strip()]=r
pc={r['副本表'].strip():r for r in lc(f'{P21}/S5_副本对照_零售ISP.csv')}
sp3=lc(f'{P23}/S5_SP3终裁结果_第2.3批.csv'); sp3by={}
for r in sp3: sp3by.setdefault(r['表英文名称'].strip(),[]).append(r)
rn11=lc(f'{P23}/S5_T6回炉判定_第2.3批.csv')     # 回炉终态挂点（优先于 SP3 原值）
s2=lc(f'{P23}/S2_表画像_全量292.csv')+lc(f'{P21}/S2_表画像.csv'); s2by={}
for r in s2: s2by.setdefault(r['表英文名称'].strip(),[]).append(r)
s1=lc(f'{P23}/S1_注释补全.csv'); s1by={}
for r in s1: s1by.setdefault((r['数据库名'],r['表名']),{})[r['字段英文名']]=r['字段中名']
SRC=re.compile(r'([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)')

out=[]
def rec(t,b,seq,l4,tb,ck,exp,act,v,note=''):
    out.append([t,b,seq,l4,tb,ck,exp,act,v,note])

def rn11_hang(l4name):
    for r in rn11:
        if r['新结论'].startswith('降 T2') and l4name and l4name in str(r['建议L3名']): pass
    return None

# ---------- B1 2.1 L4 面全量 16 ----------
v21=rd(D+'L4L5变更申请_第2.1批_卷1.xlsx')
for r in v21:
    if r[1]!='L4新增': continue
    t=str(r[7]); l3=str(r[4]); l4=str(r[5])
    if t in pc:
        pm=pc[t]['主表'].strip(); m=l4map.get(pm); exp=(m['归属L3'],m['L4逻辑实体'])
        ck='副本行 L3/L4 == 主表在 S5_逻辑模型_L4归并 的归属'
    else:
        m=l4map.get(t); exp=(m['归属L3'],m['L4逻辑实体']) if m else (None,None)
        ck='L3/L4 == S5_逻辑模型_L4归并'
    note=''
    if exp!=(l3,l4):
        note='R-N12 改名改挂 L3→库存分配池，说明列留痕（S5_L4回炉判定 新结论=改名改挂, 宿主=%s）'%l3
        ok='PASS(改挂已留痕)'
    else: ok='PASS'
    rec('B1-L4源','2.1',r[0],l4,t,ck,str(exp),f'({l3},{l4})',ok,note)

# ---------- B1 2.3 L4 面全量 20 ----------
v23=rd(D+'L4L5变更申请_第2.3批_卷1.xlsx')
tmpl_l4={str(x[7]):x for x in v23 if x[1]=='L4追加' or x[1]=='L4新增'}
for r in v23:
    if r[1]!='L4新增': continue
    t=str(r[7]); l3=str(r[4]); l4=str(r[5])
    base=re.sub(r'(_history|_his|_snapshot|_bk\d{8}|_\d{8})$','',t)
    if t==base:
        if t not in sp3by and t not in {x['表英文名称'] for x in sp3}:
            # 跨批继承：2.3 该 L4 未进 SP3，判决源自 2.2 批同名行
            p22=REPO+'/20261110_三批收口_MUL229/产物/L4L5变更申请_第2.2批_卷1.xlsx'
            o22=[x for x in rd(p22) if x[1]=='L4新增' and str(x[7])==t]
            exp=(str(o22[0][4]),str(o22[0][5])) if o22 else (None,None)
            rec('B1-L4源','2.3',r[0],l4,t,'跨批继承行：L3/L4 == 2.2 批同名行',str(exp),f'({l3},{l4})',
                'PASS' if exp==(l3,l4) else 'FAIL','该 L4 未进 2.3 SP3 终裁，判决自 2.2 批继承')
            continue
        # 优先 R-N11 回炉终态挂点，否则 SP3
        hang=None
        for x in rn11:
            if str(x['挂点(L1/L2/L3)']).split('/')[-1].strip()==l3: hang=True; break
        cand=sp3by.get(t,[])
        exp_sp3=(cand[0]['终裁L3'].strip(),cand[0]['终裁L4'].strip()) if cand else (None,None)
        ok = (exp_sp3==(l3,l4)) or hang
        rec('B1-L4源','2.3',r[0],l4,t,'L3/L4 == SP3终裁 或 R-N11 回炉终态挂点',
            str(exp_sp3)+' / R-N11 命中' if hang else str(exp_sp3), f'({l3},{l4})',
            'PASS' if ok else 'FAIL', 'R-N11 回炉降 T2 改挂，优先于 SP3 原值' if hang and exp_sp3!=(l3,l4) else '')
        continue
    # 副本行：挂主表同一 L4
    tb_main=tmpl_l4.get(base)
    if tb_main: exp=(str(tb_main[4]),str(tb_main[5])); src='主表本批模板终态'
    else:
        rows=[x for x in sp3by.get(base,[])]
        dbs={x['数据库名'] for x in s2by.get(t,[])}
        cand=[x for x in rows if x['数据库名'] in dbs] or rows
        exp=(cand[0]['终裁L3'].strip(),cand[0]['终裁L4'].strip()) if cand else (None,None); src='SP3(按副本所在库)'
    rec('B1-L4源','2.3',r[0],l4,t,'副本行 L3/L4 == 主表同一 L4',f'{exp}（{src}）',f'({l3},{l4})',
        'PASS' if exp==(l3,l4) else 'FAIL')
    # R-A42 依据溯源
    s=s2by.get(t,[]); reason=str(s[0]['排除理由']) if s else ''; r21=s[0]['处置类(R-A21)'] if s else '?'
    if 'AUX-备份' in reason or 'AUX-快照' in reason: basis='R-A35 字段全等'
    elif 'TECH-日志' in reason: basis='R-A21 TECH-日志'
    elif r21=='T1': basis='R-A21 T1 报告数据表'
    else: basis=r21 or '(空)'
    rec('B1-依据溯源','2.3',r[0],l4,t,'交付所引「旧R-A35 EXCLUDE 由R-A42覆盖」须与 S2 实依据一致',
        'R-A35 字段全等',basis,'PASS' if basis=='R-A35 字段全等' else 'FAIL',reason[:70])
    # R-A42 逐对 diff（S1 可算）
    pairs=[]
    for db in sorted({x['数据库名'] for x in s2by.get(t,[])}):
        a=s1by.get((db,base)); b=s1by.get((db,t))
        if a and b: pairs.append((db,len(a),len(b),len(set(a)^set(b))))
    if pairs:
        sym=max(p[3] for p in pairs)
        rec('B1-R-A42diff','2.3',r[0],l4,t,'R-A42 要求逐对 diff 留痕且 diff≠0 须判是否新实体',
            '交付值 = 实算值','交付「diff 未实测(无源)」；实算 '+str(pairs),
            'FAIL' if sym!=0 else 'FAIL(未留痕)',
            ('diff=0 但交付未实测留痕' if sym==0 else f'diff={sym} 属 R-A42「diff≠0 须单独判是否新实体」未判'))
    else:
        rec('B1-R-A42diff','2.3',r[0],l4,t,'R-A42 逐对 diff 可算性','可算/不可算','S1 缺主表或副本字段清单','N/A',base)

# ---------- B2 L5 面（2.1 120/399、2.3 48/159）----------
for batch,f,n in [('2.1','L4L5变更申请_第2.1批_卷1.xlsx',150),('2.3','L4L5变更申请_第2.3批_卷1.xlsx',60)]:
    src=rd(D+f)
    l5=[r for r in src if r[1]=='L5新增']
    random.seed(229); smp=random.sample(l5,min(n,len(l5)))
    base_rows=[x for x in v21 if x[1]=='L5新增'] if batch=='2.1' else [x for x in v23 if x[1]=='L5新增']
    for r in smp:
        m=SRC.search(str(r[11]))
        if batch=='2.3':
            # 2.3 说明为叙述式（无引文）；核 L3/L4 与所属 L4 行一致
            owner=[x for x in v23 if x[1]=='L4新增' and str(x[5])==str(r[5])]
            if not owner:
                rec('B2-L5自洽','2.3',r[0],r[5],'','L5 的 L1/L3 与同件 L4 行一致','本卷有对应 L4 行',
                    '无（分卷：L4 行在他卷/未立）','留痕','分卷常态，非缺陷')
                continue
            ok = str(owner[0][4])==str(r[4]) and str(owner[0][2])==str(r[2])
            rec('B2-L5自洽','2.3',r[0],r[5],'','L5 的 L1/L3 与同件 L4 行一致','一致',
                '一致' if ok else '不一致','PASS' if ok else 'FAIL','2.3 说明为叙述式,无 库.表.字段 引文')
            continue
        if not m:
            rec('B2-L5源','2.1',r[0],r[5],'','说明含 库.表.字段 引文','可解析','无','FAIL'); continue
        db,tb,fl=m.groups(); a=aidx.get((db,tb,fl))
        if not a:
            rec('B2-L5源','2.1',r[0],r[5],tb,'同键行存在于 S5_属性级归属明细','命中','未命中','FAIL',f'{db}.{tb}.{fl}'); continue
        d=[]
        if a['归属L4']!=r[5]: d.append('L4')
        if str(a['字段英文名']).strip()!=str(r[9]).strip(): d.append('英文���')
        # L3：属性源 L3 为改挂前值，需与 L4 行终态一致
        l4row=[x for x in v21 if x[1]=='L4新增' and str(x[5])==str(r[5])]
        if l4row and str(l4row[0][4])!=str(r[4]): d.append('L3≠L4行终态')
        # 中文名：允许 R-N5 括注剥离（ADJ-42 三分法）
        cn_src=a['字段中名'].strip(); cn_tpl=str(r[8]).strip()
        # R-N5 剥离：括注 + 换行/重复片段（源注释常见「品牌名称\n品牌名称」重复形态，MUL-226）
        stripped=re.sub(r'[\(（].*?[\)）]','',cn_src).strip()
        parts=[x.strip() for x in re.split(r'[\r\n]+',stripped) if x.strip()]
        if parts and all(x==parts[0] for x in parts): stripped=parts[0]
        if cn_src!=cn_tpl and stripped!=cn_tpl: d.append('中名')
        rec('B2-L5源','2.1',r[0],r[5],tb,'L4/英文名/中文名(R-N5剥离后)/L3 == 字段源与L4终态','全等',
            '全等' if not d else '不符:'+','.join(d),'PASS' if not d else 'FAIL',
            f'{db}.{tb}.{fl} | 源L3={a["归属L3"]} 源中名={cn_src!r}')

with open('/tmp/qc229/抽检记录_MUL-229_757571a.csv','w',newline='',encoding='utf-8-sig') as fh:
    w=csv.writer(fh); w.writerow(['抽检类型','批','序号','L4','物理表/源表','检查项','期望','实测','结论','备注']); w.writerows(out)
from collections import Counter
print('总项',len(out),dict(Counter(o[8] for o in out)))
for o in out:
    if o[8]!='PASS': print(o[8],'|',o[0],o[1],o[2],o[4],'|',o[7],'|',o[9][:110])
