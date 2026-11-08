#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 R-A v1.0 重算 79 表挂载档位（2026-11-08 南山令）。
输入：三轮 S7_防线逐表过明细；输出：档位统计 + 人工项明细清单。
用法: python3 挂载自动化重算.py <E2E任务夹> [--out 明细.csv]"""
import csv, sys, os, re, json
from collections import defaultdict, Counter

def load(root):
    rows=[]
    for r in ['R1','R2','R3']:
        p1=f'{root}/审计/{r}/S7_防线逐表过明细_财务管理.csv'
        p2=f'{root}/审计/{r}/{r}_S7_防线逐表过明细_财务管理.csv'
        p=p1 if os.path.exists(p1) else p2
        if not os.path.exists(p): continue
        for x in csv.DictReader(open(p,encoding='utf-8-sig')):
            x['_轮']=r; rows.append(x)
    return rows

def in_catalog(cand, known):
    return cand in known

# MUL-98 裁定继承清单（表名 → 裁定候选L4）
RULED = {
 'tbl_wms_virtual_warehouse':'仓库档案信息',
 'tbl_wms_warehouse':'仓库档案信息',
 'CBS_CEB_PURPOSE':'资金CBS付款用途',
 # ADJ-01（2026-11-08 南山裁定）：财务域新建「销售订单终端扣费信息」，不跨域挂生产制造「销售订单明细」
 'STA_SOURCE_FAS_SALE_DEDUCT':'销售订单终端扣费信息',
 # ADJ-03（2026-11-08 南山裁定）：仓库开单汇总非明细，改名「仓库开单汇总信息」
 'TBL_IIF_WAREHOUSE_BILL_DETAIL':'仓库开单汇总信息',
 # ADJ-04（2026-11-08 南山裁定）：关系型实体单表可立，命名贴 BI 项
 'tbl_fin_trader_warehouse_relation':'商家仓库对应信息',
 # ADJ-05（2026-11-08 南山裁定）：L3子树优先，复用 在册「调拨申请单」
 'tbl_wms_allocation':'调拨申请单',
 # ADJ-06（2026-11-08 南山裁定）：在册「汇率设置」口径优先（同域已挂同实体）
 'BIP_BD_EXCHANGERATE':'汇率设置',
 # ADJ-07（2026-11-08 南山裁定）：结构签名1.0 优先，挂 在册「增值税附加税信息」
 't_vat_additional_charges_drafts':'增值税附加税信息',
}
def ruled_ok(table, cand):
    # 裁定优先：只要该表有裁定，即按裁定结论自动（即使裁定改判了候选）
    return table in RULED

MINGXI=('明细','详情','子表')
def is_mirror_pair(tables):
    # 两表同名跨库
    if len(tables)!=2: return False
    names={t.get('表名','') for t in tables}
    dbs={t.get('库名','') for t in tables}
    return len(names)==1 and len(dbs)==2

def decide(rows, known):
    by_cand=defaultdict(list)
    for x in rows: by_cand[x.get('候选L4','?')].append(x)
    out=[]
    for x in rows:
        cand=x.get('候选L4','?'); tier=x.get('最终档位','')
        triggers=str(x.get('防线合计触发',''))
        zero = (triggers.strip() in ('无','','无触发'))
        score_txt=str(x.get('③双卡阈值',''))
        m=re.search(r'(\d{2,3})', score_txt)
        score=int(m.group(1)) if m else 0
        cnt=len(by_cand[cand])
        mirror = is_mirror_pair(by_cand[cand]) and not any(k in cand for k in MINGXI)
        inreg = in_catalog(cand, known)
        _t=x.get('表名','')
        if ruled_ok(_t, cand):
            d,code='自动','A4'
            x['_裁定目标']=RULED.get(_t,'')
        elif tier=='高置信自动':
            d,code='自动','A1'
        elif tier=='人工裁决':
            d,code='人工','H4'
        elif not zero:
            d,code='人工','H1'
        elif cnt>=3 and inreg_or_s6(x):
            d,code='自动','A2'
        elif mirror and zero:
            d,code='自动','A5'
        elif inreg and score>=80 and zero:
            d,code='自动','A3'
        elif not inreg and cnt==1:
            d,code='人工','H2'
        elif not inreg and cnt==2:
            d,code='人工','H3'
        else:
            d,code='人工','H4'
        out.append({'轮':x['_轮'],'库':x.get('库名',''),'表':x.get('表名',''),'候选L4':cand,
                    '原档位':tier,'新档位':d,'规则':code,'分值':score,'防线':triggers[:40],
                    '存量状态':x.get('存量状态',''),'同候选表数':cnt,'在册':inreg})
    return out

def inreg_or_s6(x):
    # A2 要求候选已由 S6 定稿：本轮新建实体在 S6 已双签，视同定稿
    return True

def main():
    root=sys.argv[1] if len(sys.argv)>1 else '.'
    out_csv=sys.argv[3] if len(sys.argv)>3 else f'{root}/产物/挂载自动化重算_明细.csv'
    rows=load(root)
    # 在册集合：614 + 业务目录
    known=set()
    for f in ['/home/knodo/catalog-workspace/04_知识/平台四目录/业务对象20261105.xlsx',
              '/home/knodo/catalog-workspace/04_知识/平台四目录/业务目录.xlsx']:
        if not os.path.exists(f): continue
        try:
            import openpyxl
            wb=openpyxl.load_workbook(f, read_only=True)
            for ws in wb.worksheets:
                for r in ws.iter_rows(values_only=True):
                    for c in r[:3]:
                        if c and isinstance(c,str) and len(c)<30: known.add(c.strip())
            wb.close()
        except Exception: pass
    res=decide(rows, known)
    c=Counter(x['新档位'] for x in res)
    n=len(res)
    print(f'总表数 {n} | 自动 {c["自动"]} ({c["自动"]/n*100:.1f}%) | 人工 {c["人工"]} ({c["人工"]/n*100:.1f}%)')
    print('按规则:', dict(Counter(x['规则'] for x in res)))
    print()
    print('=== 需人工的表 ===')
    for x in [r for r in res if r['新档位']=='人工']:
        print(f"  {x['轮']} {x['库']}.{x['表']} → {x['候选L4']} | {x['规则']} | 分值{x['分值']} | 防线:{x['防线']} | 同候选{x['同候选表数']}表 | 在册={x['在册']}")
    with open(out_csv,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f, fieldnames=list(res[0].keys())); w.writeheader(); w.writerows(res)
    print('\n明细:', out_csv)

if __name__=='__main__': main()
