#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R2/R3 替身覆盖补样 append-only（幂等）

派发依据：catalog-lead 2026-11-07 19:44「替身覆盖补样 delta」。
R2 15→18：tbl_fin_domestic_property / _his / tbl_wms_rejection_quality_inspection（finance_db）
R3 8→9：lq_auth_amount@e_tax_manage（替身行15 唯一 S5 面行）
规则：只在缺失时追加；已存在不重复追加；前 N 行零改动。
"""
import csv
import os

ROOT = "/home/knodo/catalog-workspace"
BASE = os.path.join(ROOT, "20261107_E2E三轮测试/输入")
HDR = ['序号', '表英文名称', '数据库名', '表中文名称', '数据源名称', '数据源类型', '字段数',
       '所属系统', '抽样纳入方式', '来源环节5序号', '匹配结论L3对象', '结论对象归属（L1/L2/L2-1）', '匹配通道']

R2_ADD = [
    ['16', 'tbl_fin_domestic_property', 'finance_db', '净发货-属性表',
     'dct_财务系统部_mysql_订单系统_p3306_src', 'mysql', '36', '电商订单财务结算系统（finance_db库）',
     '分层补样（替身覆盖）', '275', '商品信息', '商品采购/管理商品目录', 'T4疑似沿用既有L3'],
    ['17', 'tbl_fin_domestic_property_his', 'finance_db', '净发货-属性表',
     'dct_财务系统部_mysql_订单系统_p3306_src', 'mysql', '16', '电商订单财务结算系统（finance_db库）',
     '分层补样（替身覆盖）', '275', '商品信息', '商品采购/管理商品目录', 'T4疑似沿用既有L3'],
    ['18', 'tbl_wms_rejection_quality_inspection', 'finance_db', '拒收质检主表',
     'dct_财务系统部_mysql_订单系统_p3306_src', 'mysql', '38', '电商订单财务结算系统（finance_db库）',
     '分层补样（替身覆盖）', '274', '质检单', '零售/电商运营/电商客服', 'T4疑似沿用既有L3'],
]
R3_ADD = [
    ['9', 'lq_auth_amount', 'e_tax_manage', '授信额度表',
     'dct_财务系统部_mysql_财务辅助_p3306_src1', 'mysql', '17', '电子发票税务管理系统（e_tax_manage库）',
     '分层补样（替身覆盖）', '332', '—', '—', 'T0待访谈'],
]


def ensure(path, add):
    rows = list(csv.reader(open(path, encoding="utf-8-sig")))
    assert rows[0] == HDR, f"表头不符: {path}"
    have = {(r[1], r[2]) for r in rows[1:]}
    todo = [r for r in add if (r[1], r[2]) not in have]
    if todo:
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerows(rows + todo)
    now = list(csv.reader(open(path, encoding="utf-8-sig")))
    # append-only：旧行逐行不变
    assert now[:len(rows)] == rows, "append-only 校验失败"
    # 序号连续
    nums = [int(r[0]) for r in now[1:]]
    assert nums == list(range(1, len(nums) + 1)), f"序号不连续: {nums}"
    print(f"{os.path.basename(path)}: {len(rows)-1} -> {len(now)-1} 行；本次追加 {len(todo)}；append-only OK")


if __name__ == "__main__":
    ensure(os.path.join(BASE, "R2_批清单.csv"), R2_ADD)
    ensure(os.path.join(BASE, "R3_批清单.csv"), R3_ADD)
