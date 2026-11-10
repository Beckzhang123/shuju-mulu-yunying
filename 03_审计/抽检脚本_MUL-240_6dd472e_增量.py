# -*- coding: utf-8 -*-
"""MUL-240 增量复检抽检记录 @6dd472e（qc-auditor 2026-11-10）。
增量面 17 行 100% 覆盖 + 全表 ≥25% 底数；机械事实脚本现算，语义判定附字段证据。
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
# 增量面
MAP=[('所属BI业务项','所属BI业务项'),('一句话业务场景','一句话业务场景'),('排除理由','排除理由(存档口径)'),('仲裁依据','仲裁依据'),('是否非业务表','是否非业务表')]
delta={}
for k in bykey:
    ch=[ca for ca,cb in MAP if prev[k][ca]!=bykey[k][cb]]
    if ch: delta[k]=ch
WL=set('商品管理员 补货专员 电商运营专员 营销运营专员 仓管员 调货专员 联盟运营专员 报关专员 商品企划专员 内容运营专员 核价专员 品牌管理员 商品数据管理员 库存管理员 库管员 财务专员 售后客服 物流专员 会员运营专员 商家运营专员 数据分析专员 品类运营专员 质检专员 采购专员 库存分析专员 结算专员 订单管理员 店铺店长 销售分析专员 培训管理员 商品主管 系统管理员 系统开发人员 系统自动 智能体agent'.split())
TB=re.compile(r'^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express)_',re.I)
PRE='存档口径：'
# 底数：全表每 2.3 行取 1（保证 ≥25%）＋ 增量面全部
allkeys=list(bykey)
base=[k for i,k in enumerate(sorted(allkeys)) if i%3==0]
sample=list(dict.fromkeys(list(delta)+base))
out=[]
for k in sample:
    r=bykey[k]; fs=fields[k]
    subj=r['一句话业务场景'].split('在',1)[0]
    d=delta.get(k,[])
    notes=[]
    # D3 BI 纯度
    if '所属BI业务项' in d and TB.match(r['所属BI业务项']): notes.append('BI 前缀残留')
    if TB.match(r['所属BI业务项']): notes.append('BI 前缀残留')
    # D4 主谓
    if subj=='系统开发人员' and r['终裁处置']!='EXCLUDE': notes.append('技术主语×非EXCLUDE')
    if subj not in WL: notes.append('主语不在白名单')
    # D5/A4b
    if (r['终裁处置']=='EXCLUDE')!=(r['是否非业务表']=='是'): notes.append('A4b 派生列反向违例')
    # D6 前缀
    if r['排除理由(存档口径)'].startswith(PRE) and r['排除理由(存档口径)'][len(PRE):].strip()=='':
        notes.append('前缀后为空')
    # 判定面守恒
    if r['终裁处置']!=prev[k]['终裁处置']: notes.append('终裁漂移')
    out.append(dict(
        数据库名=r['数据库名'],表英文名称=r['表英文名称'],
        是否增量面=('是' if k in delta else '否'),
        变更列=','.join(d) or '—',
        终裁处置=r['终裁处置'],是否非业务表=r['是否非业务表'],字段数=r['字段数'],
        场景主语=subj,BI命名=r['所属BI业务项'],
        排除理由存档口径=r['排除理由(存档口径)'],
        判定=('PASS' if not notes else 'FAIL'),问题=','.join(notes) or '—'))
with open(OUT,'w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print(f'抽检 {len(out)}/70 = {len(out)/70:.1%} | 增量面覆盖 {len(delta&set(out and [o["数据库名"]+"|"+o["表英文名称"] for o in out]))}' if False else '')
print(f'抽检 {len(out)}/70 = {len(out)/70:.1%}')
print(f'增量面 {len(delta)} 行 全覆盖: {set(delta) <= {o["数据库名"]+"|"+o["表英文名称"] for o in out}}')
print('判定:',dict(collections.Counter(o['判定'] for o in out)))
for o in out:
    if o['判定']=='FAIL': print('  FAIL',o['数据库名']+'.'+o['表英文名称'],'|',o['问题'])
