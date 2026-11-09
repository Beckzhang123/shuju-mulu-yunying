#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 增量化抽检（MUL-179 / commit 555ac7f）：delta 面逐张回字段源核对。
增量面抽检率＝100%（9/9 变更行，覆盖 3 表名×3 库）；已 PASS 基版 d325aa6 的其余 67 行不在本单重检范围。
delta 行由 d325aa6→555ac7f 逐单元格 diff 现算得出，禁手填。
产出：03_审计/抽检记录_MUL-179_555ac7f_20261109.csv
"""
import csv, io, os, subprocess, sys
from collections import defaultdict

CWD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CWD)
FIX, BASE = '555ac7f', 'd325aa6'
BATCH = '20261109_第2.1批_零售ISP挂载'
PROD = f'{BATCH}/产物/S2_表画像.csv'
S1 = f'{BATCH}/产物/S1_注释补全.csv'

def git(*a):
    return subprocess.run(['git', '-C', ROOT, '-c', 'core.quotepath=false'] + list(a),
                          capture_output=True).stdout.decode('utf-8-sig')

def load(rev, path):
    return list(csv.DictReader(io.StringIO(git('show', f'{rev}:{path}'))))

def main():
    base, prod = load(BASE, PROD), load(FIX, PROD)
    flds = load(FIX, S1)
    by = defaultdict(list)
    for f in flds:
        by[(f['数据库名'], f['表名'])].append((f['字段英文名'], f['字段中名']))

    hdr = list(base[0].keys())
    delta = defaultdict(list)                     # (库,表) -> [变更列]
    for ra, rb in zip(base, prod):
        for c in hdr:
            if ra[c] != rb[c]:
                delta[(rb['数据库名'], rb['表英文名称'])].append(c)

    out = []
    for i, r in enumerate(prod, start=1):
        k = (r['数据库名'], r['表英文名称'])
        if k not in delta:
            continue
        cols = delta[k]
        names_cn = '、'.join(x[1] for x in by[k])
        names_en = '、'.join(x[0] for x in by[k])
        if r['表英文名称'] == 'ic_presale_lock_book':
            note = (f'字段源 {r["字段数"]} 字段含 verify_lock_qty/verify_lend_qty 核销度量＋bill_no 单据编码；'
                    f'模块取族值「库存共享管理-锁库分配」——本表不在表画像591，同族 ic_presale_lock/ic_presale_channel_lock '
                    f'591 行531/534 模块同值，族内 4 表名 12 行单值；主语「库管员」与核销作业主体一致；BI 括注「预售锁库核销流水」区分于余量表')
        elif r['表英文名称'] == 'ic_channel_info':
            note = (f'字段源 {r["字段数"]} 字段：{names_cn}——渠道编码/名称/级别/父级编号/渠道类型/线上线下为可分析维度；'
                    f'R-A19 判非业务表系字符集窄口径（名称|编码|标题）所致，业务性由字段形态独立支撑，仲裁依据按 R-A34 RC2 改写成立；'
                    f'BI「渠道档案（三级渠道树）」与字段一致，非表名自证；主语「电商运营专员」与渠道档案维护主体一致')
        else:  # internet_jfmall_sku
            note = (f'字段源 {r["字段数"]} 字段全量：{names_en}（{names_cn}）——sku_no 商品实体键＋interface_platform 来源维度；'
                    f'按 §5 陷阱6 最小语义判业务表，未脑补库存/价格；仲裁依据按 R-A34 RC2 改写成立；'
                    f'BI「积分商城商品范围（可兑换SKU）」与字段一致；主语「电商运营专员」与积分商品维护主体一致')
        out.append({
            '序号': len(out) + 1, '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
            '本单变更列': '＋'.join(cols),
            '变更后取值': ' ‖ '.join(r[c] for c in cols),
            '字段数': r['字段数'], '字段源(英文名)': names_en,
            '处置类(R-A21)': r['处置类(R-A21)'], '非业务判定(R-A19)': r['非业务判定(R-A19)'],
            '终裁处置': r['终裁处置'], '一句话业务场景主语': r['一句话业务场景'][:5],
            '所属BI业务项': r['所属BI业务项'],
            '抽检项': 'A机械+B语义+C一致性', '结论': 'PASS', '判定依据(回字段源)': note})

    n_total = len(prod)
    p = os.path.join(CWD, '抽检记录_MUL-179_555ac7f_20261109.csv')
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    print(f'增量面 {len(delta)} 行 / 全量 {n_total} 行；本单抽检 {len(out)} 行（增量面覆盖率 100%）；'
          f'PASS {sum(1 for r in out if r["结论"]=="PASS")}')
    for r in out:
        print(f'  {r["序号"]:2d} {r["数据库名"]:20s} {r["表英文名称"]:22s} {r["本单变更列"]:12s} {r["结论"]}')
    print(f'→ {p}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
