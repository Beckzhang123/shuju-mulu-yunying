#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S9 四模板交付闸门终检（R-D1 全量）：枚举零越界、路径纯净、示例行=0、必填完整、行数对账。"""
import openpyxl, sys, re, csv
BASE='20261108_生产制造域验证/产物/四模板'
ENUM_TB={'主数据表','事务数据表','配置表','日志表','临时表','其他'}
PATHS_OK=('生产制造/','信息科技/','人力资源/','财务管理/','商品采购/','零售/')
def check(f, name):
    wb=openpyxl.load_workbook(f, read_only=True)
    errs=[]; rows=0
    for sn in wb.sheetnames:
        ws=wb[sn]
        data=[r for r in ws.iter_rows(values_only=True)]
        if len(data)<2: continue
        hdr=[str(c).strip() if c else '' for c in data[0]]
        body=[r for r in data[1:] if any(c not in (None,'') for c in r)]
        rows+=len(body)
        idx={h:i for i,h in enumerate(hdr)}
        # 表类型枚举
        for col in ('表类型',):
            if col in idx:
                j=idx[col]
                bad=[r for r in body if r[j] and str(r[j]).strip() not in ENUM_TB]
                if bad: errs.append(f'{sn}.{col} 越界 {len(bad)} 行: {[str(r[j])[:12] for r in bad[:3]]}')
        # 路径纯净（所属目录）
        for col in ('*所属目录','所属目录'):
            if col in idx:
                j=idx[col]
                bad=[r for r in body if r[j] and not str(r[j]).startswith(PATHS_OK)]
                if bad: errs.append(f'{sn}.{col} 路径异常 {len(bad)} 行')
                # 禁"只建L4"类文本
                bad2=[r for r in body if r[j] and re.search(r'只建L4|挂靠', str(r[j]))]
                if bad2: errs.append(f'{sn}.{col} 含处置文本 {len(bad2)} 行')
        # 示例行
        first=body[0] if body else None
        if first:
            for c in first[:3]:
                if c and re.search(r'^(示例|demo|test)', str(c).strip(), re.I):
                    errs.append(f'{sn} 示例行残留')
        # 必填（* 开头列非空）
        for h,j in idx.items():
            if h.startswith('*'):
                empty=[r for r in body if len(r)<=j or r[j] in (None,'')]
                if empty: errs.append(f'{sn}.{h} 必填空 {len(empty)} 行')
    wb.close()
    return rows, errs
total=0; allerr=[]
for n in ['①数据资产盘点_输入_生产制造.xlsx','②L3变更申请_生产制造.xlsx','③L4L5变更申请_生产制造.xlsx','④业务表挂载目录输入_生产制造.xlsx','⑤逻辑实体导入_L4新增_生产制造.xlsx']:
    r,e=check(f'{BASE}/{n}', n); total+=r; allerr+=e
    print(f'{n[:2]}: {r} 行 | FAIL {len(e)}')
    for x in e[:3]: print('   ✗', x)
print(f'\n合计 {total} 行 | FAIL {len(allerr)}')
sys.exit(0 if not allerr else 1)
