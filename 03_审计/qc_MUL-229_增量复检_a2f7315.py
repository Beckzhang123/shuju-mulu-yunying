# -*- coding: utf-8 -*-
"""MUL-229 增量复检 @a2f7315（qc-auditor 独立席）——判据全取字段源，禁手填
裁定范围：增量面 = 2.1卷1(492) + 2.2卷1(499) + 2.2卷2(318) + 2.3卷1(187) + 2.3卷2(149)
基版 757571a 已 FAIL，本轮为修订版首次取证（不承接任何已 PASS 面）
"""
import subprocess, io, csv, re, random
import openpyxl

REPO='/home/knodo/catalog-workspace'
D=REPO+'/20261110_三批收口_MUL229/产物/'
P23='20261109_第2.3批_跨域挂载/产物'
P21='20261109_第2.1批_零售ISP挂载/产物'

def gs(rev,p):
    r=subprocess.run(['git','-C',REPO,'show',f'{rev}:{p}'],capture_output=True)
    if r.returncode: raise SystemExit(f'缺 {rev}:{p}')
    return r.stdout
def rd(f):
    ws=openpyxl.load_workbook(f,data_only=True)['变更申请明细']
    return [tuple(r) for r in ws.iter_rows(min_row=2,values_only=True) if r[0] is not None]
def rdrev(rev,p):
    ws=openpyxl.load_workbook(io.BytesIO(gs(rev,p)),data_only=True)['变更申请明细']
    return [tuple(r) for r in ws.iter_rows(min_row=2,values_only=True) if r[0] is not None]

out=[]
def rec(cat,item,exp,act,verdict,note=''):
    out.append([cat,item,exp,act,verdict,note])

# ---- C1: R-N11 回炉终态一致性（本轮最重） ----
rn11=list(csv.DictReader(io.StringIO(gs('dd7520c',f'{P23}/S5_T6回炉判定_第2.3批.csv').decode('utf-8-sig'))))
truth={r['建议L3名']:(r['新结论'], r['挂点(L1/L2/L3)'].split('/')[-1].strip()) for r in rn11}
rev23=rd(D+'L4L5变更申请_第2.3批_卷1.xlsx')
L3NAME_OF_TABLE={
 'bas_billing_unit':'开票单位信息','bas_billing_unit_new':'开票单位信息',
 'btc_test_item':'检测项目信息','btc_test_item_category':'检测项目类型信息',
 'executive_standard':'执行标准信息','executive_standard_attr':'执行标准信息',
 'asn_deal_pool':'异步单据处理信息','asn_deal_pool_ok':'异步单据处理信息',
 'por_automate_primitive_position':'岗位定义信息','por_automate_position_info':'岗位矩阵信息',
 'platform_push_message':'平台消息对接信息','platform_push_message_history':'平台消息对接信息'}
for r in rev23:
    if r[1]!='L4新增': continue
    tb=str(r[7]); nm=L3NAME_OF_TABLE.get(tb)
    if not nm or nm not in truth: continue
    verdict_new, hang = truth[nm]
    if verdict_new=='降 EXCLUDE':
        rec('C1-R-N11','2.3 '+tb,'R-N11 判「降 EXCLUDE」→ 不应有 L4新增 行',f'存在行（L3={r[4]}）','FAIL','R-N11@dd7520c 序5')
    elif verdict_new=='降 T2 挂靠':
        ok = (str(r[4])==hang)
        rec('C1-R-N11','2.3 '+tb,f'R-N11 判降 T2，L3 应为「{hang}」',f'实测 L3={r[4]}','PASS' if ok else 'FAIL','R-N11@dd7520c')
    else:
        rec('C1-R-N11','2.3 '+tb,'R-N11 判保留新建',f'{r[4]}','PASS')

# ---- C2: 跨批五元组零重复 ----
v21=rd(D+'L4L5变更申请_第2.1批_卷1.xlsx')
v22a=rd(D+'L4L5变更申请_第2.2批_卷1.xlsx'); v22b=rd(D+'L4L5变更申请_第2.2批_卷2.xlsx')
v23b=rd(D+'L4L5变更申请_第2.3批_卷2.xlsx')
def tup(rs): return {(r[2],r[3],r[4],r[5],r[7]) for r in rs if r[1]=='L4新增'}
batches={'2.1':[v21],'2.2':[v22a,v22b],'2.3':[rev23,v23b]}
for a in batches:
    for b in batches:
        if a>=b: continue
        A={t for f in batches[a] for t in tup(f)}
        B={t for f in batches[b] for t in tup(f)}
        rec('C2-跨批',f'{a}∩{b}','0 组',f'{len(A&B)} 组 {sorted(x[4] for x in A&B)}','PASS' if not A&B else 'FAIL')

# ---- C3: 逐格 delta vs 757571a（零旁损) ----
prev={k:rdrev('757571a',f'20261110_三批收口_MUL229/产物/L4L5变更申请_{k}.xlsx')
      for k in ['第2.1批_卷1','第2.2批_卷1','第2.2批_卷2','第2.3批_卷1','第2.3批_卷2']}
cur={'第2.1批_卷1':v21,'第2.2批_卷1':v22a,'第2.2批_卷2':v22b,'第2.3批_卷1':rev23,'第2.3批_卷2':v23b}
for k in prev:
    a,b=prev[k],cur[k]
    if len(a)==len(b):
        difr=[(i,j) for i in range(len(a)) for j in range(12) if a[i][j]!=b[i][j]]
        rec('C3-delta',k,'仅记录在案变更',f'{len(a)}行｜差异格 {len(difr)}（列 {sorted({j for _,j in difr})}）','见明细')
    else:
        rec('C3-delta',k,'行数变化已在案',f'{len(a)}→{len(b)}行','见明细')

# ---- C4: 模板机械面 ----
for k,rs in cur.items():
    seq=[r[0] for r in rs]
    rec('C4-机械',k+' 序号自1连续','1..n',f'{seq[0]}..{seq[-1]} ok={seq==list(range(1,len(rs)+1))}','PASS' if seq==list(range(1,len(rs)+1)) else 'FAIL')
    rec('C4-机械',k+' 容量≤499','≤499',str(len(rs)),'PASS' if len(rs)<=499 else 'FAIL')
    bad=[r[7] for r in rs if r[7] and re.search(r'[@/、；;]',str(r[7]))]
    rec('C4-机械',k+' 物理表名纯表名','0 违例',f'{len(bad)} 违例','PASS' if not bad else 'FAIL')
    ty={r[1] for r in rs}
    ok=ty<= {'L4新增','L4下架','L4合并','L5新增','L5下架'}
    rec('C4-机械',k+' 变更类型枚举','∈五值',str(ty),'PASS' if ok else 'FAIL')
    dv=len(openpyxl.load_workbook(D+f'L4L5变更申请_{k}.xlsx')['变更申请明细'].data_validations.dataValidation)
    rec('C4-机械',k+' 下拉校验在位','3 项',f'{dv} 项','PASS' if dv==3 else 'FAIL')

with open('/tmp/qc229b/增量复检_MUL-229_a2f7315.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['类别','检查项','期望','实测','结论','备注']); w.writerows(out)
from collections import Counter
print('项',len(out),dict(Counter(o[4] for o in out)))
for o in out:
    if o[4]!='PASS': print(o[4],'|',o[0],o[1],'|',o[2],'|',o[3])
