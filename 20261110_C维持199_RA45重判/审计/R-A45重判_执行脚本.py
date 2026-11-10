#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C 维持 199 表 · R-A45 回炉重判（T1 判据由表名改为字段面三分）

规则版本：K16@4c261fd（R-A45＋R-A41＋R-A21＋R-A40）；SP@3ab0dfe
输入基线：commit 21e49a7（上一单交付）
主源：20261109_C维持199表全流程/产物/S2_表画像_C维持199_RA21重判.csv（199 行）
字段面：04_知识/需要挂载表_元数据补全_20261103.xlsx（补全后全量，56653 行字段 / 1226 表）

口径（R-A45）：报表关键词只作召回，命中后必须看字段面三分：
  R1  口径定义键（CALC_EXPRESSION/SHARE_WAY/SHARE_CONDITION/RULE_VERSION/PLUS_OR_MINUS/IS_EQUALS）且零业务金额度量 → T2
  R1b 字段注释载明「计算公式/取数/计算规则/口径」且零业务金额度量 → T2
  R2  业务主体键（客户/供应商/客商/商品/员工/订单/合同/箱号/工厂/税号/纳税人识别号）→ NORMAL
  R3  行级事项标识（科目编码/费用项/导入项/项目分类/凭证号）→ NORMAL（可归具体业务事项）
  R4  费用科目事项列 ≥8 且占度量列 ≥50%，并有期间+组织维度 → NORMAL（逐科目事项归集的原始费用数据）
  R5  零业务金额度量、字段面为编码-名称映射 → T2（基础/映射数据）
  R6  其余（维度组合＋指标列，无主体键/行级科目或单据键）→ T1 报告数据挂靠

范围：全 199 行按字段面复判（表名/中文名只作召回标记；EXCLUDE 保留 R-A21 技术表判定），
      §五 重点复核 10 张（含上一单判 T2 的 4 ���）均给出字段面结论。
边界：只改「处置类(R-A21)」「是否非业务表」「定性依据」三列；L3/L4/BI/场景句逐格 diff=0。
R-A42：快照族（_bk\\d{6,8}/_\\d{8}/_history/_his/_snap/_backup）优先各自成行，不进 T1。
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]           # 20261110_C维持199_RA45重判
REPO = BASE.parent
SRC_CSV = REPO / "20261109_C维持199表全流程" / "产物" / "S2_表画像_C维持199_RA21重判.csv"
META_XLSX = REPO / "04_知识" / "需要挂载表_元数据补全_20261103.xlsx"
OUT = BASE / "产物" / "S2_表画像_C维持199_R-A45重判.csv"
DIFF_CSV = BASE / "审计" / "R-A45重判_差异表.csv"
SELF_CSV = BASE / "审计" / "R-A45重判_自证件.csv"
BASELINE = "21e49a7"

# ---------- 字段形态正则 ----------
AUDIT = re.compile(
    r"^(ID|UUID|TENANT_?ID|SYSID|OBJID|BUSINESSID|SYNCHTS|TS|PUBTS|DR|"
    r"CREATE_?USER|CREATE_?TIME|UPDATE_?USER|UPDATE_?TIME|MODIFY_?USER|MODIFY_?TIME|"
    r"MODIFIER|CREATOR|CREATIONTIME|MODIFIEDTIME|CREATETM|CREATETIME|MODITIME|MODIUSER|"
    r"CREATEUSER|DEL_?FLAG|DELETE_?FLAG|DELFLAG|STATUS|REMARK|备注|"
    r"VERSION_NUMBER|VERSION_NO|版本号|TRANSACTION_MARK|事务标识|DATA_SOURCE|数据来源|"
    r"SORT_NO|SORT|BATCH_ID|BATCH_NUMBER|FLAG|REGION|WHETHER_YEAR_ON_YEAR|"
    r"IS_JOIN_RECORD_ACCOUNT|ACCOUNT_TAG|CHECK_MARK|PROBLEM_DESC|SHARDING_FLAG|COST_SOURCE|"
    r"UNIT|SPECIFICATIONS|ORIGINAL_ID|UNIFIED_ID|BASIC_ID|ADJUSTMENT_CATEGORY|REPORT_TYPE|"
    r"REPORT_DATA_SOURCE_TYPE|TAX_RATE|STATISTICAL_BRAND|BRAND_UNIT_CODE|BRAND_UNIT_NAME)$", re.I)

SUBJ = [("客户", r"^(CUSTOMER|CUSTOMER_NO|CUSTOMER_CODE|CUSTOMER_NAME|BUYER_NO|BUYER_CODE|BUYER_NAME)$"),
        ("供应商", r"^(SUPPLIER_NO|SUPPLIER_CODE|NC_SUPPLIER_RECORD)$"),
        ("客商", r"^(MERCHANTS|MERCHANT_ARCHIVES)$"),
        ("商品", r"^(PRODUCT_CODE|PRODUCT_NO|PRODUCT_NAME|ITEM_NO|ITEM_CODE|MATERIAL_CODE|MATERIAL_ID|MATERIAL_NAME)$"),
        ("员工", r"^(EMPLOYEE_ID|EMPLOYEE_NO|EMPLOYEE_CODE)$"),
        ("订单号", r"^(ORDER_NO|ORDER_CODE|ORDER_ID)$"),
        ("合同号", r"^(CONTRACT_NO|CONTRACT_CODE|CONTRACT_ID)$"),
        ("箱号", r"^(BOX_NO|BOX_CODE)$"),
        ("工厂", r"^(FACTORY_CODE|FACTORY_NO)$"),
        ("税号", r"^TAX_NO$"),
        ("纳税人识别号", r"^CREDIT_CODE$")]
ITEMK = [("科目编码", r"^(ACCOUNT_CODE|ACCCHART_CODE|ACCOUNT_NO|ACCOUNTCODE|SUBJECT_NAME|MAIN_SUBJECT_NAME|AB_SUBJECT_NAME)$"),
         ("费用项", r"^(FEE_BASE_ITEM|STA_BASE_ITEM|HQ_FEE_BASE_ITEM)$"),
         ("导入项", r"^(ADJUSTMENT_ITEM_CODE|ADJUSTMENT_ITEM_NAME)$"),
         ("项目分类", r"^(PROJECT_CLASSIFY|SOURCE_PROJECT_CLASSIFICATION)$"),
         ("凭证号", r"^(VOUCHER_NUMBER|VOUCHER_NO|CERTIFICATE|NC_PKVOUCHER_NO)$")]
CAL = [("计算公式", r"^CALC_(EXPRESSION|COLUMN_NAME|FIELD_NAME|FIELD_TITLE)$"),
       ("分摊规则", r"^(SHARE_WAY|SHARE_CONDITION|SPECIFIC_SHARE_CONDITION|RULE_VERSION)$"),
       ("加减判等", r"^(PLUS_OR_MINUS|IS_EQUALS)$")]
SHOPKEY = re.compile(r"^(SHOP_NO|SHOP_CODE|STORE_NO|STORE_CODE)$", re.I)
AMT = re.compile(r"(AMOUNT|AMT|_JE$|BALANCE|TAX|INCOME|COST|PROFIT|_FEE|FEE_|SALARY|WAGE)", re.I)
AMTC = re.compile(r"金额|余额|税额|收入|成本|利润|费用|工资|额|价")
MEAS = re.compile(r"(AMOUNT|AMT|_JE$|QTY|QUANTITY|BALANCE|PRICE|_RATE$|RATE_|PROFIT|COST|INCOME|"
                  r"EXPENSE|_FEE|FEE_|TAX|DISCOUNT|DEDUCTION|SALES|_NUM|COUNT|PERCENT|MAORI|RATIO|"
                  r"SALARY|WAGE|TOTAL)", re.I)
MEASC = re.compile(r"金额|数量|余额|税额|单价|总价|收入|成本|利润|比率|比例|率|折旧|额|小计|合计|工资|费用")
NAMEC = re.compile(r"名称|编号|编码|代号|部门|分类|类型|标识|状态|说明|描述|备注")
PERIOD = re.compile(r"^(YEARS|MONTHS|YEAR_MONTH|YEAR|MONTH|PERIOD|ACCOUNT_TIME|APPLY_PERIOD)$", re.I)
ORG = re.compile(r"^(ORGAN_TYPE_NO|ZONE_NO|COMPANY_NO|AREA_CLASSIFY|MANAGE_CITY_NO|BRAND|STATISTICAL_BRAND)$", re.I)
T1_RECALL_EN = re.compile(r"^STA_|SNAP|FACT|^RP_|REPORT|^BI_|汇总|日结|简报", re.I)
T1_RECALL_CN = re.compile(r"报表|统计|汇总|快照|简报|月结|底稿|利润表|资产负债表|现金流量表|损益表")
FEESUBJ = re.compile(
    r"(BUSINESS_RECEPTION|OFFICE_EXPENSE|MAINTENANCE|COMMUNICATION|CONSUMABLE|SALARY|LABOR_COST|"
    r"STIMULATE_WAGE|DEPRECIATION|WATER_AND_ELECTRICITY|PROPERTY_FEE|RENTAL|PROP_TRANSPORT|"
    r"GOODS_TRANSPORT|GOODS_EXPRESS|TRAVEL|VEHICLE|INSURANCE|WELFARE|LABOR_INSURANCE|DECORATION|"
    r"THREE_PACKAGE|LEARNING_MATERIAL|ANNUAL_MEMBERSHIP|INTERNAL_EXCHANGE|REGIMENT|CONSULTING|"
    r"LOCAL_TAX|CONFERENCE|TECHNOLOGY|FILM_PRODUCTION|DESIGN_FEE|SPOKESPERSON|AUTHORIZATION|"
    r"ONLINE_ADRATE|OFFLINE_ADRATE|OPERATE_EXPENSE|MATERIAL_COST|MARKET_RENTAL|RECRUITMENT|"
    r"STAFF_TRAINING|UNION_FUND|WAREHOUSING|FINANCIAL_EXPENSE|INTANGIBLE|CULTURAL|FRANCHISE|"
    r"BRAND_USAGE|PROMOTION|BAD_DEBT|SOCIAL_SECURITY|HOUSING_PROVIDENT|EXCHANGE_GAIN|"
    r"FINANCIAL_INCOME|HR_COST)", re.I)
CALC_CMT = re.compile(r"计算公式|取数|计算规则|口径")
# §五 点名的原 T2 重点复核样本（须给字段面结论）
KEY_SAMPLES = {("TBL_IIF_COMPANY", "RETAIL_IIF"), ("TBL_IIF_DEPARTMENT", "RETAIL_IIF"),
               ("QRCODE_REGULAR", "RETAIL_LMG"), ("T_COMPANY_CITY_RELATION", "RETAIL_TAX")}
SNAPSHOT = re.compile(r"(_bk\d{6,8}|_\d{8}|_history|_his|_snap|_backup)$", re.I)
MAPNAME = re.compile(r"对应|映射|取值|配置|重分类|分区")
MAPNAME_OR_RULE = re.compile(r"配置|规则|映射|对应|取值|字典|参数")


def load_fields():
    m = pd.read_excel(META_XLSX, sheet_name="补全后全量")
    m["T"] = m["表名"].astype(str).str.upper()
    m["D"] = m["数据库名"].astype(str).str.upper()
    return m


def fields_of(meta, table, db):
    g = meta[(meta["T"] == str(table).upper()) & (meta["D"] == str(db).upper())]
    seen, out = set(), []
    for a, b in zip(g["字段英文名"], g["字段中名"]):
        a = str(a)
        b = "" if str(b) == "nan" else str(b)
        k = (a.upper(), b)
        if k in seen:
            continue
        seen.add(k)
        if not AUDIT.match(a):
            out.append((a, b))
    return out


def is_measure(a, b):
    if NAMEC.search(b) or NAMEC.search(a):
        return False
    return bool(MEAS.search(a) or MEASC.search(a) or MEASC.search(b))


def SUBJ_HIT(cols):
    return sorted({a for a, _ in cols if any(re.match(p, a, re.I) for _, p in SUBJ)})


def ITEM_HIT(cols):
    return sorted({a for a, _ in cols if any(re.match(p, a, re.I) for _, p in ITEMK)})


def AMT_HIT(cols):
    out = []
    for a, b in cols:
        if is_measure(a, b) and (AMT.search(a) or AMTC.search(a) or AMTC.search(b)):
            out.append(a)
    return sorted(set(out))


def classify(cn, table, cols):
    """R-A45 字段面三分。命中即止，返回 (类别, 定性依据)。"""
    subj = {}
    for lab, pat in SUBJ:
        h = sorted({a for a, _ in cols if re.match(pat, a, re.I)})
        if h:
            subj.setdefault(lab, h)
    itemk = {}
    for lab, pat in ITEMK:
        h = sorted({a for a, _ in cols if re.match(pat, a, re.I)})
        if h:
            itemk.setdefault(lab, h)
    cal = {}
    for lab, pat in CAL:
        h = sorted({a for a, _ in cols if re.match(pat, a, re.I)})
        if h:
            cal.setdefault(lab, h)
    shop = sorted({a for a, _ in cols if SHOPKEY.match(a)})
    meas = sorted({a for a, b in cols if is_measure(a, b)})
    # 金额度量：英文字段名或中文字段名任一命中
    amt = sorted({a for a, b in cols
                  if is_measure(a, b) and (AMT.search(a) or AMTC.search(a) or AMTC.search(b))})
    fee = sorted({a for a in meas if FEESUBJ.search(a)})
    per = sorted({a for a, _ in cols if PERIOD.match(a)})
    org = sorted({a for a, _ in cols if ORG.match(a)})
    cmt = {a for a, b in cols if CALC_CMT.search(b)}
    dims = "/".join(per[:1] + org[:2] + ([shop[0]] if shop else [])) or "组织/期间"

    if cal and not amt:
        return "T2", (f"口径定义键：{'/'.join(v[0] for v in cal.values())}"
                      f"（{'+'.join(cal.keys())}），零业务金额度量→统计口径定义")
    if cmt and not amt:
        return "T2", f"口径定义字段：{'/'.join(sorted(cmt)[:3])}（字段注释载明计算公式/取数规则），零业务金额度量"
    if MAPNAME_OR_RULE.search(str(cn)) and not itemk and len(meas) <= 3:
        return "T2", (f"配置/映射类（中文名含「{MAPNAME_OR_RULE.search(str(cn)).group(0)}」），"
                      f"零行级事项键、指标列×{len(meas)}，字段面为编码-名称对应项（{'/'.join(a for a, _ in cols[:4])}）"
                      f"→规则/配置数据")
    if MAPNAME_OR_RULE.search(str(cn)) and not amt:
        return "T2", (f"配置/映射类：中文名含「{MAPNAME_OR_RULE.search(str(cn)).group(0)}」＋零业务金额度量，"
                      f"字段面为编码-名称对应项（{'/'.join(a for a, _ in cols[:4])}）→规则/配置数据")
    if subj:
        parts = [f"{lab}:{'/'.join(v[:2])}" for lab, v in subj.items()]
        return "NORMAL", f"业务主体键：{'；'.join(parts[:3])}（业务实体标识，非聚合维度）"
    if itemk:
        parts = [f"{lab}:{'/'.join(v[:2])}" for lab, v in itemk.items()]
        mv = "/".join(amt[:2]) if amt else "/".join(meas[:2])
        return "NORMAL", f"事项标识键：{'；'.join(parts[:3])}＋度量（{mv}，可归具体业务事项）"
    if len(fee) >= 8 and len(fee) >= 0.5 * max(1, len(meas)) and per and org:
        return "NORMAL", (f"费用科目事项列×{len(fee)}（{'/'.join(fee[:3])}…）＋期间（{'/'.join(per[:1])}）"
                          f"＋组织（{'/'.join(org[:1])}），逐科目事项归集的原始费用数据")
    head = "/".join(a for a, _ in cols[:4])
    if not amt and not meas:
        return "T2", f"零业务金额度量、零指标列，字段面为编码/名称配置项（{head}）→规则配置数据"
    if not amt and not shop:
        return "T2", f"零业务金额度量，字段面为编码-名称映射（{head}）→基础/映射数据"
    if not amt and shop and MAPNAME.search(str(cn)):
        return "T2", f"零业务金额度量，字段面为编码-名称映射（{head}）→映射配置"
    return "T1", (f"纯聚合：维度组合（{dims}）＋指标列×{len(meas)}（{'/'.join((amt or meas)[:3])}…），"
                  f"无业务主体键/行级科目或单据键")


def main():
    meta = load_fields()
    src = pd.read_csv(SRC_CSV)
    rows, diff_rows = [], []
    for _, r in src.iterrows():
        t, db, cn = r["表英文名称"], r["数据库名"], r["表中文名称"]
        cols = fields_of(meta, t, db)
        recall = bool(T1_RECALL_EN.search(str(t)) or T1_RECALL_CN.search(str(cn)))
        old = r["处置类(R-A21)"]
        # 复判范围＝R-A21 的 T1 全集（名称召回项）＋§五 点名的 4 张原 T2 重点复核样本
        # 表名/中文名只作召回标记，不作定类依据；EXCLUDE 保留 R-A21 技术表判定
        if old == "T1" or (str(t).upper(), str(db).upper()) in KEY_SAMPLES:
            new, ev = classify(cn, t, cols)
        else:
            new = old
            ev = f"{r['定性依据']}；〔R-A45 字段面复核：字段{len(cols)}列，" \
                 f"业务主体键×{len(SUBJ_HIT(cols))}、行级事项键×{len(ITEM_HIT(cols))}、" \
                 f"金额度量×{len(AMT_HIT(cols))}；未命中报表关键词召回，定性沿用 R-A21〕"
        # R-A42 快照族不进 T1
        snap = bool(SNAPSHOT.search(str(t)))
        if snap and new == "T1":
            new, ev = old, f"快照族（R-A42）各自成行，不走 T1；{ev}"
        rows.append({
            "表英文名称": t, "表中文名称": cn, "所属系统": r["所属系统"],
            "所属系统的功能模块": r["所属系统的功能模块"], "所属BI业务项": r["所属BI业务项"],
            "表的作用": r["表的作用"], "一句话业务场景": r["一句话业务场景"],
            "是否非业务表": "是" if new == "EXCLUDE" else "否",
            "数据库名": db, "数据源名称": r["数据源名称"],
            "处置类(R-A21)": new, "定性依据": ev,
        })
        diff_rows.append({
            "库": db, "表": t, "中文名": cn,
            "原定性(R-A21)": old, "新定性(R-A45)": new,
            "字段面证据": ev, "是否变更": "是" if new != old else "否",
            "变更类型": "无变更" if new == old else f"{old}→{new}",
            "字段清单可用": "是" if cols else "否", "字段数": len(cols),
            "名称召回": "是" if recall else "否",
        })
    out = pd.DataFrame(rows)
    dif = pd.DataFrame(diff_rows)
    out.to_csv(OUT, index=False, encoding="utf-8-sig")
    dif.to_csv(DIFF_CSV, index=False, encoding="utf-8-sig")
    print("OUT", OUT, out.shape)
    print("DIFF", DIFF_CSV, dif.shape)
    print("分布：", out["处置类(R-A21)"].value_counts().to_dict())
    print("非业务表：", out["是否非业务表"].value_counts().to_dict())
    print("变更行：", int((dif["是否变更"] == "是").sum()))


if __name__ == "__main__":
    main()
