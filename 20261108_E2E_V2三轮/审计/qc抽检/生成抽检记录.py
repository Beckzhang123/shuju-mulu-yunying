#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 批末语义抽检 · 逐表判定记录生成器（判定为人工核读结论，数据取自动计算）
复跑：python3 生成抽检记录.py
"""
import csv, collections, re

D = "/home/knodo/catalog-workspace/20261108_E2E_V2三轮"
OUT = f"{D}/审计/E2E_V2_批末语义抽检_20261108.csv"
sel = list(csv.DictReader(open(f"{D}/审计/qc抽检/抽检_抽样清单.csv", encoding="utf-8-sig")))

# 判定表（本席逐表核读结论）：(判断, 依据, 风险等级)
VERDICT = {
 # ── R1 ──
 ("R1","retail_nc","FR_INVEST_REALTIME_FEE"): (
   "存疑",
   "L4=费用统计报表信息/附表合理（投资摊销明细，非独立业务对象）；但标签选『附表』而非『明细』——ROLE→CLASS 映射把『摊销明细』固定映射为附表，"
   "R-N3 条文下『明细』同样属降级类，两者结论一致（挂载不新建），仅类名粒度可商榷。不影响挂接结果。",
   "低"),
 ("R1","retail_nc","SNAP_SOURCE_BIZ_REVENUES_FEE"): (
   "合理",
   "NC 营业外收支凭证快照 → 明细/凭证级源明细 → 挂『费用凭证明细信息』；带 SNAP_TIME 且有源ID，判为源表行级快照副本，语义准确（快照非独立实体）。",
   "低"),
 ("R1","retail_nc","SNAP_SOURCE_BUSINESS_FEE"): (
   "合理",
   "NC 营业费用凭证快照，同上；明细降级与 SNAP_TIME=Y 形态证据一致。",
   "低"),
 ("R1","retail_nc","FR_REPORT_SALES_CASH_FEE"): (
   "合理",
   "销售数据现金表（报表成品，103字段/46度量/密度0.447）→ 报表观测/附表 → 挂『费用统计报表信息』；报表不立实体符合 R-N3『报告数据不视为业务对象』。",
   "低"),
 ("R1","retail_nc","RESERVED_REPORT_STATS_FEE"): (
   "合理",
   "单店利润表-费用（379字段/214度量）→ 附表；名称词『利润表』命中降级词与 Q3=Y（报告载体）双重证据一致。",
   "低"),
 ("R1","retail_nc","RESERVED_SHARE_BEFORE_BFEE"): (
   "合理",
   "分摊前管理费用-B类费用预留字段表（116字段/0度量）→ 归集观测/附表；无度量列＝纯归集载体，符合『非独立业务对象』语义。",
   "低"),
 ("R1","RETAIL_FRA","STA_DATA_BIZ_REVENUES_FEE"): (
   "合理",
   "营业外收支调整数据（按店铺/年月/品牌部调整金额）→ 调整明细/调整数据表 → 挂『费用凭证明细信息』；调整数据依附主表成立，降级正确。",
   "低"),
 ("R1","RETAIL_FRA","STA_DATA_BUSINESS_FEE"): (
   "合理",
   "营业费用调整数据，同型；四问 Q2=Y（依赖他表才有身份）成立。",
   "低"),
 ("R1","retail_nc","SNAP_SOURCE_FOREIGN_FEE"): (
   "合理",
   "NC 对外销售成本凭证快照 → 明细 → 费用凭证明细信息；SNAP_TIME=Y 形态与『快照＝源表副本』判定一致。",
   "低"),
 ("R1","retail_nc","SNAP_SOURCE_MANAGE_FEE"): (
   "合理",
   "NC 管理费用凭证快照 → 明细 → 费用凭证明细信息，同上。",
   "低"),
 ("R1","RETAIL_FRA","STA_DATA_HQ_SUPPORT_FEE"): (
   "合理",
   "总部支持费用调整数据 → 调整数据表 → 费用凭证明细信息；调整项依附主表，语义成立。",
   "低"),
 ("R1","RETAIL_FRA","STA_DATA_MANAGE_FEE"): (
   "合理",
   "管理费用调整数据 → 调整数据表 → 费用凭证明细信息，同上。",
   "低"),
 # ── R2 ──
 ("R2","RETAIL_FRA","STA_DATA_MALL_DEDUCTION"): (
   "存疑",
   "L3=财务门店结算费用信息 正确。但 L4『商场扣费名目设置』在 014 的 19 个属性是【扣费配置字典】（扣费编码/扣费名称/扣费类型/会计科目编码/是否预付费用），"
   "而本表内容是【店铺×年月×NC品牌部 的调整金额】——把调整数据挂到配置字典下，语义父不吻合。"
   "同 L3 另有『商场门店结算扣费』(105属性，含店铺编码/结算单据编号/调整日期/本次结算金额/费率)，语义更贴近。"
   "**但此为 MUL-98 人工裁定值（在册挂接→商场扣费名目设置），QC 不翻案，提请 Owner 复核。**",
   "中"),
 ("R2","RETAIL_FRA","STA_DATA_MALL_RATE"): (
   "存疑",
   "同上：扣率调整数据（调整扣率字段）挂『商场扣费名目设置』（配置字典）。与 DEDUCTION 同源同判，MUL-98 裁定值，提请复核。",
   "中"),
 ("R2","RETAIL_IIF","TBL_IIF_WAREHOUSE"): (
   "合理",
   "仓库表（仓库与部门/公司/核算账簿/NC品牌事业部厂区对应）→ 维度映射/主表 → 新建『仓库核算档案信息』；映射类单表成实体，R-N3 未命中降级类，成立。",
   "低"),
 ("R2","RETAIL_IIF","TBL_IIF_WAREHOUSE_BILL_DETAIL"): (
   "存疑",
   "表中文名『仓库开单汇总』而 L4 名为『仓库开单汇总明细信息』——汇总 vs 明细 名称张力；实测字段为货品级（货品编码/名称/规格/金额/数量）确属明细粒度，"
   "故 L4 名中的『明细』反而更贴内容。判『主表/新建』可议：明细粒度表按 R-N3 宜降级，但其为货品级唯一事实载体、且带导入批次/原始ID/统一ID（清洗中间态特征）。",
   "中"),
 ("R2","finance_db","tbl_wms_allocation"): (
   "存疑但可解释",
   "表中文名自带『（无业务含义）』，而画像判『非业务表=否』并给出完整业务语义。核实字段（调拨单编号/出入库仓库/调拨日期/库存类型/审批状态/供应商账套）"
   "确为业务单据形态——『无业务含义』应理解为**表名无语义**而非**表无业务内容**，画像判定与依据说明（字段形态支撑）自洽，可解释。建议下游注明该歧义。",
   "低"),
 # ── R3 ──
 ("R3","retail_tax","t_real_small_vat_drafts"): (
   "合理",
   "增值税小规模底稿 → 底稿 → 挂『增值税小规模信息』（014 在 55 属性，含计税方法/申报周期/小型微利企业，与小规模口径一致）；底稿降级符合 R-N3『底稿3』首例。",
   "低"),
 ("R3","retail_nc","STA_EXCHANGE_RATE"): (
   "合理",
   "汇率表（业务版块/地区/年月/源目标币种/直接间接汇率）→ 主表 → 新建『汇率设置』；014 已有『汇率设置』9属性（源货币/目标货币/华融丰汇率/转换系数），语义紧合。",
   "低"),
 ("R3","retail_tax","t_vat_additional_charges_drafts"): (
   "存疑（处置正确）",
   "**H1 处置核验：正确**——④ 内保留该行、备注写『挂接目标待裁（H1）…本件不填 L4』、无 L4 箭头、③ 未造行、暂缓清单单列。"
   "语义上本席独立取证支持 H1 的另一候选：本表字段（增值税税额/免抵税额/留抵退税本期扣除额/税类型/税率/本期应纳税额）与 014『增值税附加税信息』23 属性高度同构，"
   "而 S6 链承接的『增值税申报信息』34 属性是申报表状态面（申报状态/缴款状态/销项进项）。**即：H1 的申报方向有字段证据支撑，交付席不代裁、留待 Owner 的处置正确。**",
   "中"),
}

rows = []
for s in sel:
    k = (s["轮"], s["库"], s["表名"])
    j, basis, risk = VERDICT[k]
    rows.append([s["轮"], s["库"], s["表名"], s["L3结论"],
                 f"L4={s['槽位'] and ''}{dict((x[0],x) for x in []) or ''}".strip() or "",  # placeholder
                 "", "", "", ""])

# 重算并填充产品结论列
import openpyxl
for i, s in enumerate(sel):
    r = s["轮"]
    l4 = {(x["数据库名"], x["表英文名称"]): x for x in csv.DictReader(
        open(f"{D}/产物/{r}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig"))}
    prof = {(x["数据库名"], x["表英文名称"]): x for x in csv.DictReader(
        open(f"{D}/产物/{r}/S12_画像_财务管理.csv", encoding="utf-8-sig"))}
    k = (s["库"], s["表名"])
    g, p = l4[k], prof[k]
    concl = (f"L3={s['L3结论']}｜L4={g['归属候选L4']}｜R-N3={g['R-N3归类']}｜决策={g['决策（三选一）']}｜"
             f"BI项={p['所属BI业务项']}｜非业务表={p['是否非业务表']}")
    j, basis, risk = VERDICT[(r, s["库"], s["表名"])]
    rows[i] = [r, s["库"], s["表名"], "L3/L4归并+画像+挂接（综合）", concl, j, basis, risk]

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["轮", "库", "表名", "抽检维度", "产品结论", "我的判断", "依据", "风险等级"])
    w.writerows(rows)

c = collections.Counter(x[5] for x in rows)
print(f"写出 {len(rows)} 行 → {OUT}")
print("判定分布:", dict(c))
for x in rows:
    if x[5] not in ("合理",):
        print(f"  ⚠ {x[0]} {x[2]}: {x[5]}")
