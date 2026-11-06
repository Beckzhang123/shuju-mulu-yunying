#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节6 概念模型（零售试点）证据核验脚本。

验证 02_产物/环节6_概念模型_零售.md 中每条关系候选的四源证据在原始输入
（MUL-2/MUL-3 产物 + 混合目录 + 锚点）中真实存在，并做建模铁律结构自检。
断言失败即中止（exit 1），全绿输出 PASS 汇总。
"""
import csv
import re
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
MD = f"{ROOT}/20261104_零售表挂接测试/审计/黄金集回归_GS14_工作区/回归产物_环节6_概念模型_零售.md"
MUL2 = f"{ROOT}/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv"
MUL3 = f"{ROOT}/20261104_零售表挂接测试/产物/环节5_L3匹配_零售.csv"
PROFILE = f"{ROOT}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
ANCHOR = f"{ROOT}/04_知识/百丽目录锚点.txt"

_results = []


def check(name, ok, detail=""):
    _results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL"), name, ("| " + detail if detail else ""))
    if not ok:
        sys.exit(1)


# ---------- 输入加载 ----------
md = open(MD, encoding="utf-8").read()

with open(MUL2, encoding="utf-8-sig") as f:
    mul2 = list(csv.DictReader(f))
with open(MUL3, encoding="utf-8-sig") as f:
    mul3 = list(csv.DictReader(f))
with open(PROFILE, encoding="utf-8-sig") as f:
    profile = list(csv.DictReader(f))

wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["业务数据目录"]
rows = list(ws.iter_rows(values_only=True))[1:]
IL1, IL2, IL21, IL3, IL4 = 0, 1, 2, 3, 4
ICN, IEN, IDB, ITBL = 12, 13, 23, 25

anchor_text = open(ANCHOR, encoding="utf-8").read()
lines = anchor_text.splitlines()
idx = next(i for i, l in enumerate(lines) if l.startswith("## L3"))
anchor_l3 = set(lines[idx + 1].strip().split("、"))

# ---------- A1 MUL-3 裁决输入 ----------
t4 = [r for r in mul3 if r["匹配结论L3对象"] == "线上订单" and "T4" in r["匹配通道"]]
t5 = [r for r in mul3 if "T5" in r["匹配通道"] and "商家处罚与信用评级信息" in r["匹配结论L3对象"]]
check("A1 MUL-3输入=T4沿用线上订单×1+T5候选商家处罚与信用评级信息×1",
      len(t4) == 1 and len(t5) == 1 and len(mul3) == 2,
      f"行数={len(mul3)}")

# ---------- A2 存量参照对象层级 ----------
hier_expect = {
    "线上订单": ("零售", "电商运营", "电商订单"),
    "线上店铺": ("零售", "电商运营", "电商店铺"),
    "分销代发订单": ("零售", "其它运营", "分销运营"),
    "分销商": ("零售", "其它运营", "分销运营"),
    "分销预付款交易信息": ("零售", "其它运营", "分销运营"),
    "全渠道销售单": ("零售", "业务中心", "全渠道订单管理"),
    "供应商评估": ("商品采购", "供应商管理", None),
}
hier = {}
for r in rows:
    if r[IL3] and r[IL3] not in hier:
        hier[r[IL3]] = (r[IL1], r[IL2], r[IL21])
bad = {k: hier.get(k) for k, v in hier_expect.items() if hier.get(k) != v}
check("A2 参照对象L1/L2/L2-1与产物§1.2一致", not bad, f"不符={bad}" if bad else "7对象全符")

# ---------- A3 L4 族规模 ----------
l4_of = {}
for r in rows:
    if r[IL3] and r[IL4]:
        l4_of.setdefault(r[IL3], set()).add(r[IL4])
size_expect = {"线上订单": 44, "线上店铺": 10, "分销代发订单": 4, "分销商": 4,
               "分销预付款交易信息": 1, "全渠道销售单": 4, "供应商评估": 34}
bad = {k: len(l4_of.get(k, ())) for k, v in size_expect.items() if len(l4_of.get(k, ())) != v}
check("A3 L4族规模与产物§1.2一致", not bad, f"不符={bad}" if bad else "7族全符")

# ---------- A4 锚点口径：存量在册/候选不在册 ----------
in_anchor = {k: k in anchor_l3 for k in list(hier_expect) + ["商家处罚与信用评级信息"]}
need_in = [k for k in hier_expect if not in_anchor[k]]
check("A4 锚点453：7存量对象+线上订单在册；商家处罚与信用评级信息不在册(候选隔离)",
      not need_in and not in_anchor["商家处罚与信用评级信息"],
      f"应在册却缺失={need_in}")

# ---------- A5 E1 同库证据（订单表×店铺表成对共置） ----------
dbs = set()
for r in rows:
    if r[ITBL] and r[IDB]:
        dbs.add((str(r[ITBL]), str(r[IDB]), r[IL3], r[IL4]))
pairs = [
    ("taobao_order", "taobao_seller", "outside_interface_db"),
    ("chain_order", "chain_seller", "outside_interface_db"),
    ("chain_jit_order", "chain_jit_seller", "outside_interface_db"),
]
ok_e1 = all((t, db, "线上订单", "主订单信息") in dbs and (s, db, "线上店铺", "渠道店铺对接信息（Outside）") in dbs
            for t, s, db in pairs)
ok_e1b = any(t == "shops" and l3 == "线上店铺" and "Adaptor" in str(l4) and db == "adaptor_prod"
             for t, db, l3, l4 in dbs)
check("A5 E1同库证据：订单/店铺表对@outside_interface_db + shops@adaptor_prod",
      ok_e1 and ok_e1b)

# ---------- A5b E1 同库证据②（sys_std_trade@adaptor_prod ↔ shops@adaptor_prod 成对） ----------
# 产物 E1 证据-DB ②主张：主订单信息.sys_std_trade@adaptor_prod（混合目录唯一挂载行）
# ↔ 渠道店铺对接信息（Adaptor）shops@adaptor_prod 成对——A5 的 ok_e1b 仅断言 shops 侧，本条补齐 ② 全主张
ok_e1c = any(t == "sys_std_trade" and db == "adaptor_prod" and l3 == "线上订单" and l4 == "主订单信息"
             for t, db, l3, l4 in dbs)
check("A5b E1同库证据②：sys_std_trade@adaptor_prod（线上订单/主订单信息）↔ shops@adaptor_prod 成对",
      ok_e1c and ok_e1b)

# ---------- A6 E3 外键证据（EshopId 同名字段对） ----------
# 注：目录属性行质量不齐（分销族英文名列多为空、物理字段名落中文名列），双列并集取字段
def l4_fields(l4_name):
    fs = set()
    for r in rows:
        if r[IL4] == l4_name:
            fs |= {str(r[ICN]), str(r[IEN])} - {"None", ""}
    return fs

fx_fields = l4_fields("分销订单主信息")
check("A6 E3外键证据：分销订单主信息含 EshopId 与 Import_Order_From",
      "EshopId" in fx_fields and "Import_Order_From" in fx_fields,
      f"命中={sorted(f for f in fx_fields if f in ('EshopId', 'Import_Order_From'))}")

# ---------- A7 E4 同库证据（bc_oc 共置 + order_source） ----------
ok_oc_remark = any(t == "oc_order_remark" and db == "bc_oc" and l3 == "线上订单"
                   for t, db, l3, l4 in dbs)
ok_oc_main = any(t == "oc_order_main" and db == "bc_oc" and l3 == "全渠道销售单"
                 for t, db, l3, l4 in dbs)
oc_ext_fields = {str(r[ICN]) for r in rows if r[ITBL] == "oc_order_main_extend"}
check("A7 E4同库证据：oc_order_remark(线上订单)与oc_order_main(全渠道销售单)同@bc_oc；extend含order_source",
      ok_oc_remark and ok_oc_main and "order_source" in oc_ext_fields)

# ---------- A8 试点库零挂载 + E2 弱同族信号 ----------
pilot_dbs = ("honghu", "yitian", "promotion")
mounted = {str(r[IDB]).lower() for r in rows if r[IDB]}
leaked = [d for d in mounted if any(p in d for p in pilot_dbs)]
check("A8 Honghu/yitian/promotion 在存量目录零挂载", not leaked, f"泄漏={leaked}" if leaked else "")
ok_elp = any(t == "tbl_elp_shop_warning_config" and db == "report_db" and l3 == "线上店铺"
             and l4 == "店铺评分预警任务信息" for t, db, l3, l4 in dbs)
check("A8b E2弱同族信号：tbl_elp_shop_warning_config@report_db属线上店铺/店铺评分预警任务信息", ok_elp)

# ---------- A9 产物结构铁律自检 ----------
edges = [f"### E{i}" in md for i in range(1, 6)]
n1n5 = [f"| N{i} |" in md for i in range(1, 6)]
h1h4 = [f"H{i}" in md for i in range(1, 5)]
check("A9 结构：E1-E5五边+N1-N5不建边+H1-H4裁决项+mermaid图齐全",
      all(edges) and all(n1n5) and all(h1h4) and "```mermaid" in md)
check("A9b 铁律：方向建议×4+基数建议≥4（E5不建边无方向；文件头任务行另计）+候选⏳标记≥5处",
      md.count("方向建议") == 4 and md.count("基数建议") >= 4 and md.count("⏳") >= 5,
      f"方向={md.count('方向建议')} 基数={md.count('基数建议')} ⏳={md.count('⏳')}")

# ---------- A10 MUL-2 字段级证据 ----------
be = {r["字段英文名"] for r in mul2 if r["表名"] == "tbl_business_evaluation"}
itl = {r["字段英文名"] for r in mul2 if r["表名"] == "Import_Trade_List"}
need_be = {"shop_id", "penalty_possessed", "number_id"}
need_itl = {"Seller_nick", "Seller_name", "EshopId", "Import_From", "Payment", "Tid", "Status", "DunningStatus"}
check("A10 MUL-2字段证据：shop_id/penalty_possessed/number_id∈处罚表；8字段∈交易表",
      need_be <= be and need_itl <= itl,
      f"缺={ (need_be - be) | (need_itl - itl) }" if not (need_be <= be and need_itl <= itl) else "")
pend = [r for r in mul2 if r["表名"] == "tbl_business_evaluation" and r["字段英文名"] in ("penalty_possessed", "number_id")]
check("A10b penalty_possessed/number_id 标记待人工（环节7移交项依据）",
      all(r["字段中名来源"] == "待人工" for r in pend) and len(pend) == 2)

# ---------- A11 N3 证据：Fxs_Grade ----------
fxs_fields = l4_fields("分销商基础信息")
check("A11 N3不建边证据：分销商基础信息含 Fxs_Grade（词面陷阱防御）", "Fxs_Grade" in fxs_fields)

# ---------- A12 E1/N4 业务规则证据：订单来源（店铺）L4 挂线上店铺 ----------
ok_src = any(l3 == "线上店铺" and l4 and "订单来源（店铺）" in str(l4)
             for t, db, l3, l4 in dbs) or any(
    r[IL3] == "线上店铺" and r[IL4] and "订单来源（店铺）" in str(r[IL4]) for r in rows)
check("A12 E1/N4业务规则证据：订单来源（店铺）信息/分组关系信息 挂 线上店铺", ok_src)

# ---------- A13 表画像：业务2/非业务5，技术表仅作链路佐证 ----------
biz = [r for r in profile if r["是否非业务表"] == "否"]
nonbiz = [r for r in profile if r["是否非业务表"] == "是"]
wms = [r for r in profile if r["表英文名称"] == "WMS_GZCIQ_SyncPaybill"]
check("A13 表画像口径：业务表2/非业务表5；WMS_GZCIQ_SyncPaybill=技术表（仅E4弱佐证不参与模型）",
      len(biz) == 2 and len(nonbiz) == 5 and wms and wms[0]["是否非业务表"] == "是")

print()
print(f"=== 环节6 概念模型核验：{len(_results)} 项断言全绿 PASS ===")
