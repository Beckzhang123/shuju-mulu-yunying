# -*- coding: utf-8 -*-
"""MUL-240 补件增量复检 @245df8d（qc-auditor 2026-11-10）。
增量面=表头1+28格(非业务判定列) 100%覆盖；底数保证全表 ≥25%。
判据独立实现，不采信执行席脚本。
"""
import sys,csv,re,collections,openpyxl
DELIV,XLSX,PREV,OUT=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
rows=list(csv.DictReader(open(DELIV,encoding='utf-8-sig')))
prev={r['数据库名']+'|'+r['表英文名称']:r for r in csv.DictReader(open(PREV,encoding='utf-8-sig'))}
wb=openpyxl.load_workbook(XLSX,read_only=True); ws=wb['Sheet1']
fields=collections.defaultdict(list)
for r in ws.iter_rows(min_row=2,values_only=True):
    fields[f'{r[6]}|{r[0]}'].append((r[2] or '').strip())
bykey={r['数据库名']+'|'+r['表英文名称']:r for r in rows}
PRE='存档口径：'
MAP=[('所属BI业务项','所属BI业务项'),('一句话业务场景','一句话业务场景'),('排除理由(存档口径)','排除理由(存档口径)'),
     ('非业务判定','非业务判定(R-A19)'),('仲裁依据','仲裁依据'),('是否非业务表','是否非业务表')]
delta={}
for k in bykey:
    ch=[ca for ca,cb in MAP if prev[k][ca]!=bykey[k][cb]]
    if ch: delta[k]=ch
WL=set('商品管理员 补货专员 电商运营专员 营销运营专员 仓管员 调货专员 联盟运营专员 报关专员 商品企划专员 内容运营专员 核价专员 品牌管理员 商品数据管理员 库存管理员 库管员 财务专员 售后客服 物流专员 会员运营专员 商家运营专员 数据分析专员 品类运营专员 质检专员 采购专员 库存分析专员 结算专员 订单管理员 店铺店长 销售分析专员 培训管理员 商品主管 系统管理员 系统开发人员 系统自动 智能体agent'.split())
TB=re.compile(r'^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express)_',re.I)
base=[k for i,k in enumerate(sorted(bykey)) if i%3==0]
sample=list(dict.fromkeys(list(delta)+base))
out=[]
for k in sample:
    r=bykey[k]; d=delta.get(k,[]); notes=[]
    subj=r['一句话业务场景'].split('在',1)[0]
    if r['终裁处置']!=prev[k]['终裁处置']: notes.append('终裁漂移')
    if r['字段数']!=prev[k]['字段数']: notes.append('字段数漂移')
    if TB.match(r['所属BI业务项']): notes.append('BI 前缀残留')
    if subj not in WL: notes.append('主语不在白名单')
    if subj=='系统开发人员' and r['终裁处置']!='EXCLUDE': notes.append('技术主语×非EXCLUDE')
    if (r['终裁处置']=='EXCLUDE')!=(r['是否非业务表']=='是'): notes.append('A4b 派生列反向')
    # D6 独立判据：非业务判定反向必须带前缀
    raw=r['非业务判定(R-A19)']; has=raw.startswith(PRE); val=raw[len(PRE):] if has else raw
    if (val=='非业务表')!=(r['是否非业务表']=='是') and not has: notes.append('D6 非业务判定反向裸值')
    # D6 还原：剥前缀后剥空
    if has and val.strip()=='': notes.append('D6 前缀后为空')
    out.append(dict(
        数据库名=r['数据库名'],表英文名称=r['表英文名称'],
        是否增量面=('是' if k in delta else '否'),变更列=','.join(d) or '—',
        终裁处置=r['终裁处置'],是否非业务表=r['是否非业务表'],字段数=r['字段数'],
        场景主语=subj,所属BI业务项=r['所属BI业务项'],
        非业务判定存档=r['非业务判定(R-A19)'],
        判定=('PASS' if not notes else 'FAIL'),问题=','.join(notes) or '—'))
with open(OUT,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
cov={o['数据库名']+'|'+o['表英文名称'] for o in out}
print(f'抽检 {len(out)}/70 = {len(out)/70:.1%}')
print(f'增量面 {len(delta)} 行 全覆盖: {set(delta) <= cov}')
print('判定:',dict(collections.Counter(o['判定'] for o in out)))
for o in out:
    if o['判定']=='FAIL': print('  FAIL',o['数据库名']+'.'+o['表英文名称'],'|',o['问题'])
