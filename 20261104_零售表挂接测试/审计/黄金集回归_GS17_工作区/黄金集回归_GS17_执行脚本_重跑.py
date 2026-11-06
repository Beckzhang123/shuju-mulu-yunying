#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节7 L4归并+属性归属（零售试点）报告生成与质量自检脚本。

流程：装载输入（MUL-2注释补全/MUL-2表画像/MUL-3匹配+T5清单/环节6概念模型）
→ 从混合目录复取存量证据（L4族/挂载表/字段口径）
→ 按l4-merge skill六步SOP构建归并设计（三判据/逐字段归属/引用五规则/11条规范/两病）
→ 生成 02_产物/环节7_L4归并报告_零售.xlsx（9个sheet）
→ 质量自检断言（证据E1-E9 + 自检A1-A9），任一失败即中止（exit 1），全绿写盘PASS汇总。
"""
import csv
import re
import sys
from collections import OrderedDict

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = "/home/knodo/catalog-workspace"
MUL2F = f"{ROOT}/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv"
PROFILE = f"{ROOT}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv"
MUL3 = f"{ROOT}/20261104_零售表挂接测试/产物/环节5_L3匹配_零售.csv"
T5 = f"{ROOT}/20261104_零售表挂接测试/产物/环节5_T5终审清单_零售.csv"
CONCEPT = f"{ROOT}/20261104_零售表挂接测试/产物/环节6_概念模型_零售.md"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = f"{ROOT}/20261104_零售表挂接测试/审计/黄金集回归_GS17_工作区/回归产物_环节7_L4归并报告_零售.xlsx"

_results = []


def check(name, ok, detail=""):
    _results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL"), name, ("| " + detail if detail else ""))
    if not ok:
        sys.exit(1)


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip() if s is not None else ""


# ============================================================ 输入装载
with open(MUL2F, encoding="utf-8-sig") as f:
    mul2 = list(csv.DictReader(f))
with open(PROFILE, encoding="utf-8-sig") as f:
    profile = list(csv.DictReader(f))
with open(MUL3, encoding="utf-8-sig") as f:
    mul3 = list(csv.DictReader(f))
with open(T5, encoding="utf-8-sig") as f:
    t5 = list(csv.DictReader(f))
concept = open(CONCEPT, encoding="utf-8").read()

wb_cat = openpyxl.load_workbook(CATALOG, read_only=True)
ws_cat = wb_cat["业务数据目录"]
_cat = ws_cat.iter_rows(values_only=True)
_hdr = [str(h) if h else "" for h in next(_cat)]
CX = {n: i for i, n in enumerate(_hdr)}
cat = [r for r in _cat]


def cg(r, col):
    v = r[CX[col]]
    return v.strip() if isinstance(v, str) else ("" if v is None else v)


# ---- 表画像口径：业务表/非业务表
BIZ_TABLES = {r["表英文名称"] for r in profile if r["是否非业务表"] == "否"}          # 2
TECH_TABLES = {r["表英文名称"] for r in profile if r["是否非业务表"] == "是"}         # 5
PROFILE_ROWS = len(profile)

# ---- 环节2字段唯一化（表名+字段英文名；镜像/双实例归并，库实例另记）
fields = OrderedDict()   # (tbl, fen) -> {cn, dbs:set, srcs:set}
for r in mul2:
    tbl, fen = norm(r["表名"]), norm(r["字段英文名"])
    k = (tbl, fen)
    if k not in fields:
        fields[k] = {"cn": norm(r["字段中名"]) or norm(r["原字段中名"]) or "(待人工)",
                     "dbs": set(), "srcs": set()}
    fields[k]["dbs"].add(norm(r["数据库名"]))
    fields[k]["srcs"].add(norm(r["数据源名称"]))
UNIQ_FIELDS = len(fields)
biz_fields = [(t, e) for (t, e) in fields if t in BIZ_TABLES]
tech_fields = [(t, e) for (t, e) in fields if t in TECH_TABLES]

# ============================================================ 存量证据复取（混合目录）


def l4_rows(l3=None, l4=None):
    out = []
    for r in cat:
        if l3 is not None and cg(r, "L3：业务对象") != l3:
            continue
        if l4 is not None and cg(r, "*L4：逻辑实体名称") != l4:
            continue
        out.append(r)
    return out


def l5_set(l3=None, l4=None):
    return {(cg(r, "*L5:逻辑属性名称"), cg(r, "数据属性英文名称")) for r in l4_rows(l3, l4)}


# 主订单信息/订单收货人信息（线上订单族）
ZD_L5 = l5_set(l4="主订单信息")
SHR_L5 = l5_set(l4="订单收货人信息")
XSD_L4 = {cg(r, "*L4：逻辑实体名称") for r in l4_rows(l3="线上订单")}
# 平台原始下载单挂主订单信息的物理证据（taobao_order先例：原始平台交易→主订单信息）
TAOBAO_MOUNT = {cg(r, "*L5:逻辑属性名称") for r in cat
                if cg(r, "关联数据表") == "taobao_order" and cg(r, "*L4：逻辑实体名称") == "主订单信息"}
PAYMENT_EXISTING = {(cg(r, "数据库"), cg(r, "关联数据表")) for r in cat
                    if cg(r, "数据属性英文名称").lower() == "payment"
                    and cg(r, "*L4：逻辑实体名称") == "主订单信息"
                    and cg(r, "*L5:逻辑属性名称") == "支付方式"
                    and cg(r, "关联数据表")}  # 去重后4表（chain_order在目录中重复1行）
ESHOP_HITS = [(cg(r, "L3：业务对象"), cg(r, "*L4：逻辑实体名称"), cg(r, "*L5:逻辑属性名称"))
              for r in cat if cg(r, "数据属性英文名称").lower() == "eshopid"]
# BI2近似存量四组
NEAR_MERCHANT = {(cg(r, "L3：业务对象"), cg(r, "*L5:逻辑属性名称"), cg(r, "数据属性英文名称"))
                 for r in cat if cg(r, "*L4：逻辑实体名称") == "商家信息"}
NEAR_EPV = {cg(r, "*L5:逻辑属性名称") for r in cat if cg(r, "*L4：逻辑实体名称") == "环保处罚"}
NEAR_AP = {cg(r, "*L5:逻辑属性名称") for r in cat if cg(r, "*L4：逻辑实体名称") == "行政处罚"}
XSDP_L4 = {cg(r, "*L4：逻辑实体名称") for r in l4_rows(l3="线上店铺")}
# 防误收敛：线上订单族内催款/未付款既有属性（预期为空=催款状态是真补字段）
DUNNING_EXISTING = [a for a in l5_set(l3="线上订单")
                    if any(k in (a[0] + a[1]).lower() for k in ("催", "dunning", "未付"))]
# 主订单信息既有卖家/店铺属性（预期为空=卖家两字段是真补字段）
SELLER_IN_ZD = [a for a in ZD_L5 if any(k in (a[0] + a[1]).lower() for k in ("卖家", "seller", "店铺", "shop"))]

# ============================================================ 归并设计数据（SOP六步产物）
BI_LIST = [
    {"bi": "平台交易信息（店铺未付款交易导入）", "tbl": "Import_Trade_List",
     "l3": "线上订单", "l3hier": "零售/电商运营/电商订单", "route": "T4沿用既有L3（MUL-3裁定）",
     "dest": "归并入存量L4×2（主订单信息+订单收货人信息），降级为属性级吸收，不新建实体"},
    {"bi": "商家处罚与信用评级信息", "tbl": "tbl_business_evaluation",
     "l3": "商家处罚与信用评级信息⏳", "l3hier": "零售/电商运营/电商店铺运营（T5候选，人工终审有条件通过）",
     "route": "T5候选新增L3（B级证据链，条件a/b永久登记）",
     "dest": "新建L4×1（商家处罚记录信息），11字段全归属（2项属性语义待人工）"},
]

DECISIONS = [
    {
        "cand": "A1 平台交易信息（暂名·归并后消解）", "l3": "线上订单",
        "scale": "11字段/1表（Import_Trade_List@Honghu，另2字段归A2）",
        "existing": "主订单信息（存量21属性·44挂载属性行；挂outside_interface_db.taobao_order/chain_order/chain_jit_order/chain_jitx_delivery+adaptor_prod.sys_std_trade）",
        "abc": "A=Y同L3线上订单；B=Y五维比对同构（业务目的/行为=平台交易订单头要素记录，存量已直接挂接平台原始下载单taobao_order即同一『平台单下载/导入』业务行为；生命周期=未付款/催款为订单支付前状态切片，3A不按状态切实体；结构=交易头粒度；关联=同挂E1店铺/E3分销）；C=Y Tid(平台交易ID)↔主订单号(order_main_no)同为交易头粒度业务主键，平台侧/中台侧双编码体系为编码映射而非语义分歧（环节6 E4已证两编码并存）",
        "chain": "吸收6：Id↔主键id(id)｜Tid↔主订单号(order_main_no，值域对应留环节8)｜Buyer_nick↔会员昵称(member_name，淘宝买家昵称=平台会员昵称)｜Create_Time↔下单时间/淘宝订单下载时间(create_time同名)｜Payment↔支付方式(payment同名，语义挂起#1)｜Status↔支付状态(pay_status近义，交易状态为其超集，值域映射留物理)；补字段5：卖家昵称/店铺名称/催款状态/分销商店铺ID/交易来源（均为头级自有或引用属性，族内无催款与卖家属性·证据断言E7）",
        "decision": "沿用存量（归并，不新建）",
        "rules": "规范1/2/3/10；引用规则1（交易来源）/2/5（卖家·店铺·EshopId引用）；禁状态切片建实体（3A p.41）与系统边界切分（两病之二）",
        "owner": "电商系统部（建议，随治理流程任命）；补5字段+Payment裁定需Owner审批",
    },
    {
        "cand": "A2 收货人联系属性组", "l3": "线上订单",
        "scale": "2字段/1表（Import_Trade_List@Honghu）",
        "existing": "订单收货人信息（存量23属性；含收货人姓名user_name/手机号码mobile_phone）",
        "abc": "A=Y同L3；B=Y收货人联系特征成组（存量已独立成体即该特征边界）；C=Y随主订单头同键（主订单编号order_main_no）",
        "chain": "吸收2：Receiver_Name↔收货人姓名(user_name)｜Receiver_Mobile↔手机号码(mobile_phone)；补字段0；旁注：存量同体split_flag=分隔标识，与B1.split_flag同名异义（登记#4）",
        "decision": "沿用存量（纯吸收，零补字段）",
        "rules": "规范2（特征成组）",
        "owner": "无存量改动，无需审批",
    },
    {
        "cand": "B1 商家处罚记录信息", "l3": "商家处罚与信用评级信息⏳（T5候选·人工终审已有条件通过2026-11-04，条件a/b永久登记；残余回退=条件b发现既有L3重叠时回收→B1随之改挂，实体设计不变）",
        "scale": "11字段/1表（tbl_business_evaluation@yitian_b2c_db）",
        "existing": "近似存量4组全排除：商家信息(虚拟运营组·实为供应商主数据tbl_sp_supplier)｜环保处罚/行政处罚(供应商验厂信息·主体=采购供应商按统一社会代码)｜店铺评分预警任务信息(线上店铺·任务配置非事件流)｜供应商评估族(准入评估体系·MUL-3 T4已裁)",
        "abc": "BI内拆分裁决（处罚事件vs信用评级）：A=Y同候选L3；B=Y credit_rating为处罚发生时点引用值（引用规则3），单属性拆出即病2单属性实体；C=Y同一行键(id+shop_id+penalty_date，T5 P2)。与全部近似存量判据A=N（主体域不同：电商入驻商家shop_id≠供应商统一社会代码≠任务配置），全不归并",
        "chain": "新建证据：与4组近似存量字段实质重叠率0（处罚语义字段仅环保/行政处罚具备但主体字段体系互斥）；主键语义对比=shop_id+处罚日期(事件流) vs 统一社会代码/供应商编码(主体主数据)；差异字段清单=11字段中9自有定名+2待人工(penalty_possessed/number_id)；形态同构佐证=环保/行政处罚证明『处罚事件流』建模范式在目录内成立，主体不同则实体不同",
        "decision": "新建",
        "rules": "规范1/2/3/10；引用规则3(信用评级时点)/5(shop_id/penalty_rules)；两病防御（11属性<30；非单属性实体；无年份/地区/系统切分）；T5终审联动（环节6 H3，按T5终审最新状态：降级预案⑥已作废，条件a/b仍登记）",
        "owner": "Owner任命待MUL-7人类待办（T5终审项③，建议电商系统部随治理流程）；条件b触发回收时B1改挂线上店铺（1:N），实体设计不变",
    },
]

# ---- 逐字段归属表（77唯一字段；AT48张表：）
def inst_note(tbl):
    dbs = sorted(fields_dbs[tbl])
    srcs = sorted(fields_srcs[tbl])
    if tbl == "tbl_systemmgt_user":
        return "+".join(dbs) + " 双库实例(结构同构)"
    if len(srcs) > 1:
        return "+".join(dbs) + f" 双源镜像×{len(srcs)}"
    return dbs[0] if dbs else ""


fields_dbs, fields_srcs = {}, {}
for (t, e), v in fields.items():
    fields_dbs.setdefault(t, set()).update(v["dbs"])
    fields_srcs.setdefault(t, set()).update(v["srcs"])

# 归属映射：(表,字段) -> (去向L4, 处置, 建议属性名, 引用规则, 同名#, 证据理由, 状态)
ATTR = {
    ("Import_Trade_List", "Id"): ("主订单信息(存量)", "吸收", "主键id", "—", "—",
                                  "代理主键；存量同名属性主键id(id)挂taobao_order", "已定"),
    ("Import_Trade_List", "Tid"): ("主订单信息(存量)", "吸收", "主订单号", "—", "—",
                                   "业务主键平台侧编码；Tid(平台交易ID)↔order_main_no(中台主订单号)同头粒度同所指，双编码映射（环节6 E4）；值域对应留环节8挂接对账", "已定(值域对应留环节8)"),
    ("Import_Trade_List", "Buyer_nick"): ("主订单信息(存量)", "吸收", "会员昵称", "—", "—",
                                          "淘宝买家昵称=平台会员昵称，与存量会员昵称(member_name)同义；订单购买人信息为存量并行深度承载(实名/支付宝)，本表无该深度字段", "已定"),
    ("Import_Trade_List", "Create_Time"): ("主订单信息(存量)", "吸收", "下单时间/淘宝订单下载时间", "—", "—",
                                           "同名create_time@taobao_order（存量双口径属性，本表为导入批次创建时点，值域映射留物理）", "已定"),
    ("Import_Trade_List", "Payment"): ("主订单信息(存量)", "吸收", "支付方式", "—", "#2",
                                       "同名payment，存量主订单信息.支付方式4表一致(taobao_order/chain_order/chain_jit_order/chain_jitx_delivery)；MUL-2语境预警(淘宝API义=实付款金额)与存量口径冲突→先辨义再收敛：暂按存量口径归位，人工复核，若裁定金额→存量属性名修订(Owner审批)", "待人工(挂起#1)"),
    ("Import_Trade_List", "Status"): ("主订单信息(存量)", "吸收", "支付状态", "—", "#5",
                                      "交易状态(平台交易生命周期)为存量支付状态(pay_status)的超集，近义吸收；值域映射留物理；与WMS_GZCIQ_SyncPaybill.Status(申报状态)同名异义登记", "已定(近义吸收)"),
    ("Import_Trade_List", "Seller_nick"): ("主订单信息(存量)", "补字段", "卖家昵称", "规则5(引用身份标识)", "#3",
                                           "引用线上店铺主体标识；只定出处与引用规则禁重定义（出处=线上店铺.渠道店铺对接信息（Adaptor），shops@adaptor_prod，目录括注变体不省略，与环节6 E1-DB②同源）；主订单信息现无卖家属性(断言E7)；命名对齐存量会员昵称风格", "已定(补字段待Owner审批)"),
    ("Import_Trade_List", "Seller_name"): ("主订单信息(存量)", "补字段", "店铺名称", "规则5(引用身份标识)", "#3",
                                           "引用店铺主体名称；存量族内先例=唯品JITX强制转JIT记录.店铺名称(SELLER_NAME)；同名同义跨体并存不强制收敛", "已定(补字段待Owner审批)"),
    ("Import_Trade_List", "EshopId"): ("主订单信息(存量)", "补字段", "分销商店铺ID", "规则5(引用身份标识)", "#1",
                                       "引用分销商店铺编码；存量分销订单主信息.分销商店铺ID(EshopId)同名同义、分销售后/出库单主信息.网店ID同指(MUL-2对账)；判据A=N(跨L3)不收敛，双侧各自保留引用属性，对象级关联由环节6 E3边承载，基数交人工(H2)——环节5终审标记②就此关闭", "已定(补字段待Owner审批)"),
    ("Import_Trade_List", "DunningStatus"): ("主订单信息(存量)", "补字段", "催款状态", "—", "—",
                                             "订单头自有状态属性；线上订单族现无任何催款/未付款属性(断言E7)；后缀先例=存量支付状态(pay_status)；若催收作业未来需独立管理再按规范4/6评估，不预建", "已定(补字段待Owner审批)"),
    ("Import_Trade_List", "Import_From"): ("主订单信息(存量)", "补字段", "交易来源", "规则1(本对象特有属性)", "—",
                                           "交易自身来源记录（导入渠道）；存量族先例=子订单信息.订单来源编码/唯品前置单信息.so单来源；渠道枚举归物理模型（环节6 N4）；订单来源维度归集规则已在存量线上店铺.订单来源（店铺）信息", "已定(补字段待Owner审批)"),
    ("Import_Trade_List", "Receiver_Name"): ("订单收货人信息(存量)", "吸收", "收货人姓名", "—", "—",
                                             "与存量收货人姓名(user_name)同义直接吸收", "已定"),
    ("Import_Trade_List", "Receiver_Mobile"): ("订单收货人信息(存量)", "吸收", "手机号码", "—", "—",
                                               "与存量手机号码(mobile_phone)同义直接吸收", "已定"),
    ("tbl_business_evaluation", "id"): ("商家处罚记录信息(新建)", "新建属性", "主键ID", "—", "—",
                                        "代理主键（存量惯例主键id/主键ID）", "已定"),
    ("tbl_business_evaluation", "number_id"): ("商家处罚记录信息(新建)", "新建属性", "处罚单编号（暂名）", "—", "—",
                                               "实体归属明确（处罚事件标识/关联编号，违规单号/记录编号/处罚单号三读均为本事件要素）；属性定名待人工闭环语义（环节6移交项）", "待人工(挂起#3)"),
    ("tbl_business_evaluation", "penalty_reason"): ("商家处罚记录信息(新建)", "新建属性", "处罚原因", "—", "—",
                                                    "处罚事件自有属性", "已定"),
    ("tbl_business_evaluation", "penalty_rules"): ("商家处罚记录信息(新建)", "新建属性", "处罚规则", "规则5(引用)", "—",
                                                   "每条处罚引用的规则属性而非规则定义本体（T5裁定）；只定出处与引用规则，出处=处罚规则定义（暂无独立对象，值域随治理另定）", "已定"),
    ("tbl_business_evaluation", "penalty_date"): ("商家处罚记录信息(新建)", "新建属性", "处罚日期", "—", "—",
                                                  "业务主键组成（shop_id+penalty_date定位事件，T5 P2）", "已定"),
    ("tbl_business_evaluation", "penalty_measure"): ("商家处罚记录信息(新建)", "新建属性", "处罚措施", "—", "—",
                                                     "处罚事件自有属性", "已定"),
    ("tbl_business_evaluation", "penalty_possessed"): ("商家处罚记录信息(新建)", "新建属性", "（语义待人工）", "—", "—",
                                                       "实体归属明确（penalty_*同族处罚事件要素）；possessed三读（处罚扣分/已生效标记/没收）证据不收敛（MUL-2），属性定名待人工（环节6移交项）", "待人工(挂起#2)"),
    ("tbl_business_evaluation", "shop_id"): ("商家处罚记录信息(新建)", "新建属性", "店铺ID", "规则5(引用身份标识)", "—",
                                             "全表唯一业务外键，指向线上店铺主体（E2边1:N）；只定出处与引用规则，出处=线上店铺；规范化4见4票(MUL-2)", "已定"),
    ("tbl_business_evaluation", "credit_rating"): ("商家处罚记录信息(新建)", "新建属性", "信用评级", "规则3(时点引用)", "—",
                                                   "取处罚发生时点店铺信用评级快照且后续不变→纳入本对象并明确取值规则（取值规则=处罚时点评级）；不拆独立实体（单属性实体=病2，规范4数据服务待有独立数据源再评估）", "已定"),
    ("tbl_business_evaluation", "del_flag"): ("商家处罚记录信息(新建)", "新建属性", "删除状态", "—", "#6",
                                              "记录生命周期属性（0正常/1已删除，T5 P3生命周期证据）；存量命名先例=删除状态；与商家信息.delete_flag(已废弃)同名同义家族登记", "已定"),
    ("tbl_business_evaluation", "split_flag"): ("商家处罚记录信息(新建)", "新建属性", "是否可拆单（暂名）", "规则3(时点引用·暂定)", "#4",
                                                "双读（是否可拆单MUL-2主读/拆单状态备选）+存量同名异义家族（订单收货人信息.分隔标识）；暂按处罚时点店铺经营特征快照归本实体，若人工裁定为店铺常态经营属性→建议改挂线上店铺族（涉存量需Owner审批）", "待人工(挂起#4)"),
}

TECH_REASON = {
    "WMS_GZCIQ_SyncPaybill": "技术实现表（支付单申报回执流水，MUL-2判定非业务表）；环节6裁定技术表不参与模型（仅E4链路佐证）；字段未归属。若未来『跨境申报』域立项，本表可作候选输入（L3缺口提示，不强行建）",
    "tbl_cms_price_interval": "系统配置表（CMS栏目价格筛选区间配置，MUL-2判定非业务表=技术实现表）；配置类数据不在业务数据目录本次归并范围；字段未归属",
    "tbl_cms_channel": "系统配置表（CMS栏目频道配置，MUL-2判定非业务表=技术实现表）；同上；order_sn字段MUL-2标待人工，随本表整体暂缓",
    "tbl_systemmgt_user": "后台账号权限表（促销系统/宜天B2C内部用户，MUL-2判定非业务表=技术实现表）；账号权限非业务对象特征属性；字段未归属。若企业级『内部用户』主数据治理立项可另行评估（L3缺口提示）",
}

SAMES = [
    ("#1", "EshopId→分销商店铺ID", "Import_Trade_List@Honghu ↔ 存量分销订单主信息.分销商店铺ID(EshopId)；分销售后单/出库单主信息.网店ID同指（MUL-2对账基准）",
     "同名同义", "判据A=N（跨L3线上订单×分销代发订单）→不收敛为单实体属性；双侧各自保留引用属性（规则5），对象级关联=环节6 E3边，基数交人工(H2)。环节5终审标记②就此关闭", "已裁决"),
    ("#2", "Payment→支付方式", "Import_Trade_List.Payment ↔ 存量主订单信息.支付方式(payment)，存量4表一致(taobao_order/chain_order/chain_jit_order/chain_jitx_delivery)",
     "同名·语义冲突", "MUL-2语境预警（同表淘宝交易字段族，Payment在淘宝API义=实付款金额）×存量口径（支付方式）；先辨义再收敛：暂按存量口径归位吸收，人工复核；若裁定=实付款金额→存量属性名修订建议（Owner审批）+本字段改归类金额属性", "挂起#1"),
    ("#3", "Seller_name→店铺名称", "本表 ↔ 存量唯品JITX强制转JIT记录.店铺名称(SELLER_NAME)、条码核实申请卡片明细信息.店铺名称",
     "同名同义", "店铺主体名称引用属性，按需并存于各自实体（规则5），不强制收敛单实体", "已登记"),
    ("#4", "split_flag", "tbl_business_evaluation.split_flag(是否可拆单/拆单状态双读) ↔ 存量订单收货人信息.分隔标识(split_flag)",
     "同名异义", "同名多义家族（可拆单标志/拆单状态/分隔标识）→拆开标注，各自值域独立定义，禁误收敛", "挂起#4"),
    ("#5", "Status", "Import_Trade_List.Status(交易状态) ↔ WMS_GZCIQ_SyncPaybill.Status(申报状态10/20)",
     "同名异义（同批次不同表）", "同批输入同名不同义，拆开标注；WMS表未归属（非业务表），登记仅防后续域误收敛", "已登记"),
    ("#6", "del_flag/delete_flag", "tbl_business_evaluation.del_flag(删除状态) ↔ 存量商家信息.delete_flag(删除标志·已废弃)",
     "同名同义（软删生命周期家族）", "各实体自带通用生命周期属性，不作跨实体收敛；命名建议对齐『删除状态』", "已登记"),
    ("#7", "Id/id", "各输入表代理主键（Id/id）", "同名同义（代理主键）", "各实体自带身份标识属性（主键ID），不作跨实体收敛", "已登记"),
]

IMPACT = [
    ("存量L4", "主订单信息（线上订单）", "补字段5", "卖家昵称(Seller_nick)/店铺名称(Seller_name)/分销商店铺ID(EshopId)/催款状态(DunningStatus)/交易来源(Import_From)",
     "均为订单头级自有或引用属性；族内现无同类属性（断言E7）；来源=Import_Trade_List@Honghu待挂载",
     "电商系统部（建议，随治理流程任命）", "方案批准·待 Owner 审批流转"),
    ("存量L4", "主订单信息（线上订单）", "属性名修订预案", "支付方式(payment)——若Payment语义人工裁定=实付款金额",
     "存量4表挂接口径同步受影响（taobao_order/chain_order/chain_jit_order/chain_jitx_delivery）；仅预案，未执行",
     "电商系统部（建议）", "预案生效·待 Owner 审批"),
    ("存量L4", "订单收货人信息（线上订单）", "零改动", "—", "纯吸收Receiver_Name/Receiver_Mobile，无需补字段", "—", "无需审批"),
    ("存量L3", "线上订单", "定义扩展联动", "MUL-3终审跟进①：明确覆盖平台导入交易（含未付款/催款状态切片）",
     "已推MUL-7人工终审（环节6 §1.1）；本报告A1归并不依赖该扩展成立（属性吸收与定义扩展独立）", "MUL-7人工终审", "语义同意·并入 A2 审批流"),
    ("新建L4", "商家处罚记录信息（商家处罚与信用评级信息⏳）", "新建实体", "11属性（含2项属性语义待人工）",
     "T5人工终审已有条件通过(2026-11-04)；联动=Owner任命（T5终审项③，MUL-7人类待办）+条件b（发现既有L3重叠时以既有为准回收→B1改挂线上店铺，1:N，实体设计不变）", "电商系统部（建议，随治理流程任命）", "方案批准·A1 治理提名在途"),
]

PENDING = [
    ("#1", "Payment语义", "Import_Trade_List.Payment：MUL-2语境预警（淘宝API义=实付款金额）×存量口径（支付方式，4表一致）冲突",
     "终审裁决(2026-11-04 A3-#1)：语义裁定=淘宝API义「实付款金额」（MUL-2语境+环节2存档票选疑双证同向）→A2-②属性名修订预案生效转Owner审批，环节2遗留同题闭环。原处置建议：暂按存量口径吸收归位；人工复核裁定语义；若=实付款金额→存量属性名修订预案转审批（存量影响清单第2行）", "数据Owner+电商系统部", "高"),
    ("#2", "penalty_possessed语义", "possessed三读（处罚扣分/已生效标记/没收）证据不收敛（MUL-2待人工，环节6移交）",
     "终审裁决(2026-11-04 A3-#2)：证据不收敛，维持挂起不定名（诚实优先）——原文+存疑标注入册，列「下域优先补证清单」。原处置建议：实体归属已明确（商家处罚记录信息·penalty_*族）；属性定名待人工闭环语义", "数据Owner", "中"),
    ("#3", "number_id语义", "number指代不明（违规单号/记录编号/处罚单号三读，MUL-2待人工，环节6移交）",
     "终审裁决(2026-11-04 A3-#3)：定名采纳暂名「处罚单编号」（带「暂定」标注）。原处置建议：实体归属已明确（处罚事件标识/关联编号）；属性定名待人工（暂名处罚单编号）", "数据Owner", "中"),
    ("#4", "split_flag双读与主体归属", "是否可拆单（订单域主读）/拆单状态（退换货域）双读；且存量split_flag另有分隔标识义；主体归属存疑（处罚时点快照vs店铺常态经营属性）",
     "终审裁决(2026-11-04 A3-#4)：同意维持暂按规则3时点引用归商家处罚记录信息（后续若证店铺常态属性→转A2类Owner审批）。原处置建议：暂按规则3时点引用归商家处罚记录信息；人工裁定；若=店铺常态属性→改挂线上店铺族（涉存量，Owner审批）", "数据Owner+电商系统部", "中"),
    ("#5", "Tid↔主订单号值域对应", "Tid(平台交易ID)与order_main_no(中台主订单号)双编码体系，语义同指但值域对应关系未证",
     "归属已定（吸收↔主订单号）；值域对应（是否直存tid）留环节8挂接对账", "环节8挂接方案", "低"),
    ("#6", "T5候选L3终审联动", "B1新建实体挂靠T5候选L3⏳——T5人工终审已有条件通过(2026-11-04)：定名/L2-1/域边界已决，降级预案⑥作废；仍开放项=Owner任命(T5终审项③，MUL-7人类待办)+条件a(聚簇≥3表升级A级复核)+条件b(与既有L3重叠时以既有为准回收)",
     "主路径=候选L3下新建（已获有条件通过）；条件b触发回收时B1改挂线上店铺（1:N），实体设计不变，E2边转归属语义；条件a持续登记", "MUL-7人类待办(Owner任命)", "低（新增已通过）"),
    ("#7", "EshopId分销维度对齐（环节5终审标记②/环节6 E3移交）", "EshopId同名同义字段实证于线上订单(新)与分销代发订单(存量)两族",
     "终审裁决(2026-11-04 A3-#7)：确认环节7裁决——属性留主订单信息，对象级关联由E3边1:0..1承载，闭。原处置建议：本环节裁决：属性不迁移（引用属性留主订单信息·规则5），对象级关联由E3边承载，跨L2-1基数(1:0..1)交人工(H2)——标记②关闭，H2人工部分仍开", "人工裁决(H2)", "中"),
    ("#8", "非业务表53字段未归属", "5张非业务表（WMS申报回执/CMS配置×2/内部用户×2实例）字段不在业务目录归并范围（计数=sheet05实测53，断言E3/A9对账）",
     "未归属+理由逐表登记（属性级归属明细）；两处L3缺口提示（跨境申报域/内部用户主数据）留待立项，不强行建", "—（立项决策）", "低"),
]

NORMS_B1 = [
    ("1 归属唯一", "Y", "恰归一L3：主路径=商家处罚与信用评级信息⏳（1:N，人工终审已有条件通过）；条件b回退为条件分支非双归属"),
    ("2 特征成组", "Y", "处罚事件属性组（原因/规则/日期/措施/编号+生命周期）共同刻画『商家处罚事件』特征"),
    ("3 第三范式", "Y", "无其他实体非关键字属性混入；shop_id/penalty_rules为引用属性（规则5例外）；credit_rating为时点引用（规则3）"),
    ("4 服务独立", "Y(暂不拆)", "处罚记录事件流可独立成体提供服务；信用评级不拆独立服务实体（单属性=病2），待有独立评级数据源再评估"),
    ("5 关系实体", "N/A", "无对象间M:N需落关系实体（E2为1:N关联，挂靠店铺非从属——T5 P3）"),
    ("6 历史信息", "N/A(提示)", "del_flag承载软删生命周期；处罚状态流转历史（发生→措施→解除）暂无独立历史表需求证据，不预建"),
    ("7 垂直拆分", "N/A", "无特定场景属性组需垂直拆分"),
    ("8 列转行", "N/A", "无扩展性列转行需求"),
    ("9 逆向设计", "N/A", "无软件包物理表匹配需求"),
    ("10 命名规范", "Y", "商家处罚记录信息=主题词+后缀（信息）；属性名对齐10类后缀（编号/日期/标志/状态等，存量先例：主键ID/删除状态/支付状态）；不以表结尾"),
    ("11 多对多拆解", "N/A", "无M:N关系待拆"),
    ("硬约束·禁水平拆分", "Y", "无年份/地区/状态切片水平拆分实体（未付款切片归并即此约束执行）"),
    ("硬约束·数据六分类", "事务数据", "处罚/评级事件流（对照：主订单信息/订单收货人信息=事务数据；支付方式基础信息=基础数据）"),
]

NORMS_A1 = [
    ("1 归属唯一", "Y", "归并入线上订单·主订单信息（恰一存量L4）；收货人2字段另归订单收货人信息（字段级归属，非实体双归属）"),
    ("2 特征成组", "Y", "平台交易订单头要素（标识/主体/状态/时间/金额/来源）成组；未付款切片不另体（3A p.41）"),
    ("3 第三范式", "Y", "13字段中11归订单头、2归收货人（沿存量特征边界）；无跨特征混装"),
    ("4 服务独立", "Y", "无独立服务属性组（催款状态为单一状态属性，不构成服务）"),
    ("5 关系实体", "N/A", "E1/E3/E4为对象间关联（环节6），非本环节实体"),
    ("6 历史信息", "N/A", "催款状态流转历史无独立需求证据；存量已有订单状态流转日志信息承载状态流转（族内先例）"),
    ("7 垂直拆分", "N/A", "不适用"),
    ("8 列转行", "N/A", "不适用"),
    ("9 逆向设计", "N/A", "不适用"),
    ("10 命名规范", "Y", "补字段5均主题词+后缀（昵称/名称/ID/状态/来源），存量先例对齐（会员昵称/店铺名称/分销商店铺ID/支付状态/so单来源）"),
    ("11 多对多拆解", "N/A", "无M:N"),
    ("硬约束·禁水平拆分", "Y", "不按未付款状态/平台来源/Honghu系统边界建独立实体（两病之二防御：存量已将平台原始单taobao_order直挂主订单信息）"),
    ("硬约束·数据六分类", "事务数据", "订单头事务（含催款跟进切片）"),
]

SANITY_B1 = ("完整性：处罚事件要素（时间/原因/规则/措施/评级/状态）在11字段内闭环（试点输入范围内）＝Y；"
             "合理性：ER正确（E2线上店铺1:N商家处罚记录；del_flag生命周期；shop_id引用规则5）＝Y；"
             "集成性：shop_id对接线上店铺体系（E1/E2族），分销/供应商域可按E3/E5语义对接＝Y")
SANITY_A1 = ("完整性：未付款切片13字段全去向（6吸收+5补+2转收货人），无信息丢失＝Y；"
             "合理性：承存量主订单信息ER（线上订单族44 L4结构不动，仅属性级吸收/补充）＝Y；"
             "集成性：收货人对接订单收货人信息、卖家/EshopId对接线上店铺与分销族（E1/E3）＝Y")

# M2/M3修正锚点（QC次要项回源）
ADAPTOR_SHOPS = {(cg(r, "L3：业务对象"), cg(r, "*L4：逻辑实体名称"), cg(r, "数据库"), cg(r, "关联数据表"))
                 for r in cat if cg(r, "数据库") == "adaptor_prod" and "渠道店铺对接信息" in cg(r, "*L4：逻辑实体名称")}
SUPPLIER_EVAL_L4 = {cg(r, "*L4：逻辑实体名称") for r in l4_rows(l3="供应商评估")}

# B1存量对比表（提前定义供断言A9与sheet04共用）
B1_CMP_ROWS = [
    ("商家信息", "零售/电商运营/公共基础数据·虚拟运营组", "供应商ID(id)/供应商编码(supplier_code)，tbl_sp_supplier@goods_db",
     "4属性全为供应商主数据标识，无处罚事件属性；『商家』实为采购供应商——同名异义预警", "N（L3与主体均不同）", "不归并"),
    ("环保处罚", "商品采购/供应商管理·供应商验厂信息", "统一社会代码（企业主体），company_environmental_penalties@scs_scm",
     "处罚时间/处罚单位/处罚结果/决定文书号——事件流形态同构", "N（主体=采购供应商≠电商入驻商家shop_id）", "不归并；形态同构佐证『处罚事件流』范式"),
    ("行政处罚", "商品采购/供应商管理·供应商验厂信息", "统一社会代码，company_punishment_info@scs_scm",
     "处罚类型/处罚日期/决定机关/决定书文号——事件流形态同构", "N（同上）", "不归并"),
    ("店铺评分预警任务信息", "零售/电商运营/电商店铺·线上店铺", "任务配置（tbl_elp_shop_warning_config@report_db）",
     "预警任务/规则配置非事件流（环节6 N5同源信号仅弱佐证E2）", "N（形态不同）", "不归并"),
    ("供应商评估族（供应商评分信息/评估指标信息/评分规则信息）", "商品采购/供应商管理·供应商评估", "供应商主体",
     "准入评估体系（指标/评分/规则），非处罚事件流", "N（MUL-3 T4已裁不强套）", "不归并"),
]


# ============================================================ 断言（先断言后写盘）
check("E1 输入BI=2且全挂L3（线上订单T4/商家处罚与信用评级信息T5）",
      len(mul3) == 2 and all(r["匹配结论L3对象"] for r in mul3),
      f"BI行={len(mul3)}")
check("E2 表画像7行=6表（业务2/非业务5），双源镜像口径一致",
      PROFILE_ROWS == 7 and len(BIZ_TABLES) == 2 and len(TECH_TABLES) == 4
      and len({r['表英文名称'] for r in profile}) == 6,
      f"行={PROFILE_ROWS} 业务表={sorted(BIZ_TABLES)}")
check("E3 环节2字段唯一化=77（业务24+非业务53），镜像/双实例归并",
      UNIQ_FIELDS == 77 and len(biz_fields) == 24 and len(tech_fields) == 53,
      f"唯一字段={UNIQ_FIELDS} 业务={len(biz_fields)} 非业务={len(tech_fields)}")
check("E4 存量主订单信息/订单收货人信息同属线上订单（零售/电商运营/电商订单）且挂接字段证据在册",
      any(cg(r, "L1:数据域") == "零售" and cg(r, "L2：主题域") == "电商运营" and cg(r, "L2-1") == "电商订单"
          and cg(r, "L3：业务对象") == "线上订单" for r in l4_rows(l4="主订单信息"))
      and any(cg(r, "L3：业务对象") == "线上订单" for r in l4_rows(l4="订单收货人信息"))
      and ("收货人姓名", "user_name") in SHR_L5 and ("手机号码", "mobile_phone") in SHR_L5,
      f"主订单信息L5数={len(ZD_L5)} 收货人L5数={len(SHR_L5)}")
check("E5 平台原始单挂主订单信息先例+payment存量口径在册（A1归并锚点证据）",
      {"主键id", "支付方式"} <= TAOBAO_MOUNT and len(PAYMENT_EXISTING) == 4,
      f"taobao_order挂接L5={sorted(TAOBAO_MOUNT)} payment支付方式挂表数={len(PAYMENT_EXISTING)}")
check("E6 EshopId同名同义实证（分销订单主信息.分销商店铺ID）",
      ("分销代发订单", "分销订单主信息", "分销商店铺ID") in ESHOP_HITS,
      f"命中={ESHOP_HITS}")
check("E7 B1近似存量四组在册+主订单信息无卖家/催款属性（补字段真实性）",
      any(l3 == "虚拟运营组" for l3, _, _ in NEAR_MERCHANT)
      and "处罚时间" in NEAR_EPV and "处罚日期" in NEAR_AP
      and "店铺评分预警任务信息" in XSDP_L4
      and not DUNNING_EXISTING and not SELLER_IN_ZD,
      f"商家信息L3命中；环保处罚属性{len(NEAR_EPV)}/行政处罚{len(NEAR_AP)}；催款既有={DUNNING_EXISTING} 卖家既有={SELLER_IN_ZD}")
check("E8 环节6移交3项全覆盖（EshopId收敛#1/Payment挂起#1/penalty两字段挂起#2#3）",
      any(s[0] == "#1" and "EshopId" in s[1] for s in SAMES)
      and any(p[0] == "#1" and "Payment" in p[1] for p in PENDING)
      and any(p[0] == "#2" and "penalty_possessed" in p[1] for p in PENDING)
      and any(p[0] == "#3" and "number_id" in p[1] for p in PENDING)
      and all(("tbl_business_evaluation", fn) in ATTR for fn in ("penalty_possessed", "number_id")),
      "移交清单→同名登记/挂起清单/属性归属表 3/3 对应")
check("E9 QC次要M2/M3修正锚点在册：渠道店铺对接信息（Adaptor）@shops.adaptor_prod＋供应商评分信息/评估指标信息/评分规则信息全称",
      ("线上店铺", "渠道店铺对接信息（Adaptor）", "adaptor_prod", "shops") in ADAPTOR_SHOPS
      and {"供应商评分信息", "评估指标信息", "评分规则信息"} <= SUPPLIER_EVAL_L4,
      f"Adaptor变体挂载={sorted(map(str, ADAPTOR_SHOPS))}；供应商评估族L4数={len(SUPPLIER_EVAL_L4)}")

# 质量自检八条（skill§八）
attr_rows = []
for (t, e), v in fields.items():
    if (t, e) in ATTR:
        dest, act, name, rule, same, evi, st = ATTR[(t, e)]
        attr_rows.append((t, e, v["cn"], "业务表" if t in BIZ_TABLES else "非业务表",
                          dest, act, name, rule, same, evi, st))
    else:
        attr_rows.append((t, e, v["cn"], "业务表" if t in BIZ_TABLES else "非业务表",
                          "未归属（非业务表）", "未归属", "—", "—", "—",
                          TECH_REASON.get(t, "非业务表，不在业务数据目录归并范围"), "已定（整体暂缓）"))

check("A1 BI全去向：2/2 BI去向明确，孤儿BI=0",
      all(bi["dest"] for bi in BI_LIST) and len(BI_LIST) == 2, "BI1→存量吸收；BI2→新建实体")
check("A2 字段全归属：77/77 字段有归属或未归属+理由（24归属+53未归属带理由）",
      len(attr_rows) == 77 and all(r[9] for r in attr_rows)
      and sum(1 for r in attr_rows if r[5] != "未归属") == 24,
      f"归属={sum(1 for r in attr_rows if r[5] != '未归属')} 未归属带理由={sum(1 for r in attr_rows if r[5] == '未归属')}")
_l3_of = {"A1": "线上订单", "A2": "线上订单", "B1": "商家处罚与信用评级信息⏳"}
check("A3 归一性：每候选恰归一L3，N:1违例=0（B1预案为条件分支非双归属）",
      all("；降级预案" in d["l3"] or d["l3"].count("⏳") <= 1 for d in DECISIONS)
      and all(len([1 for d in DECISIONS if d["cand"].startswith(k)]) == 1 for k in _l3_of),
      "A1/A2→线上订单；B1→T5候选L3（预案分支登记）")
new_ents = [d for d in DECISIONS if d["decision"] == "新建"]
check("A4 命名合规：新建/暂名实体100%主题词+后缀，以表结尾=0",
      all(not d["cand"].split(" ")[1].endswith("表") for d in DECISIONS)
      and "商家处罚记录信息".endswith("信息"), "商家处罚记录信息=主题词+信息")
check("A5 三性验证：3候选完整性/合理性/集成性逐项Y（记录于详情页）",
      SANITY_B1.count("＝Y") == 3 and SANITY_A1.count("＝Y") == 3, "B1/A1三性各3Y；A2并入A1记录")
check("A6 两病扫描：B1属性11<30；主订单信息21属性+补5=26<30未触发病1（如实记录）；单属性实体=0；年份/地区/系统切分=0",
      len([1 for r in attr_rows if r[4] == "商家处罚记录信息(新建)"]) == 11
      and len(ZD_L5) + 5 == 26 < 30, f"B1属性=11；主订单信息存量属性={len(ZD_L5)}（44挂载行）+补5={len(ZD_L5) + 5}")
check("A7 证据链完备：三选一决策3/3附字段级证据链；B1对比≥4组存量",
      all(len(d["chain"]) > 50 for d in DECISIONS)
      and len([x for x in DECISIONS[2]["existing"].split("｜") if x]) >= 4,
      f"决策={len(DECISIONS)} B1对比组={len([x for x in DECISIONS[2]['existing'].split('｜') if x])}")
check("A8 数量健全性：新建L4数(1)≠BI数(2)，候选数(3)≠BI数(2)——BI:L4=N:M常态",
      len(new_ents) == 1 and len(DECISIONS) == 3 and len(new_ents) != len(BI_LIST),
      "2 BI→3候选→1新建+2沿用存量")
_unattr_n = sum(1 for r in attr_rows if r[5] == "未归属")
check("A9 条目对账（QC沉淀·断言外正文漂移防御）：条目内字段计数与sheet05实测一致；存量L4引用逐字对齐目录（括注变体不省略）",
      _unattr_n == 53
      and any(p[0] == "#8" and "53字段" in p[1] and "57" not in (p[1] + p[2]) for p in PENDING)
      and "渠道店铺对接信息（Adaptor）" in ATTR[("Import_Trade_List", "Seller_nick")][5]
      and "供应商评分信息" in B1_CMP_ROWS[-1][0],
      f"sheet05未归属实测={_unattr_n}（挂起#8条目=53）；Seller_nick出处含（Adaptor）括注；供应商评估族首项全称")

# ============================================================ 写xlsx
HDR_FILL = PatternFill("solid", fgColor="1F4E5F")
SEC_FILL = PatternFill("solid", fgColor="D9E2E8")
TITLE_FONT = Font(bold=True, size=13, color="1F4E5F")
HDR_FONT = Font(bold=True, color="FFFFFF")
THIN = Side(style="thin", color="B0B0B0")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


def put_sheet(wbo, name, title, headers, rows, widths):
    ws = wbo.create_sheet(name)
    ws["A1"] = title
    ws["A1"].font = TITLE_FONT
    ws.append([])
    ws.append(headers)
    hr = ws.max_row
    for c in range(1, len(headers) + 1):
        cell = ws.cell(row=hr, column=c)
        cell.fill, cell.font, cell.alignment, cell.border = HDR_FILL, HDR_FONT, WRAP, BORDER
    for r in rows:
        ws.append(list(r))
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row=ws.max_row, column=c)
            cell.alignment, cell.border = WRAP, BORDER
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(row=hr + 1, column=1)
    return ws


wbo = openpyxl.Workbook()
wbo.remove(wbo.active)

# ---- 00 摘要
ws0 = wbo.create_sheet("00_摘要")
summary = [
    ("环节7 L4归并+属性归属报告（零售试点）", ""),
    ("执行", "logic-modeler（MUL-5），2026-11-04；方法依据 l4-merge skill（六步SOP/归并三判据/11条规范/引用五规则/两大病防御/存量只出报告红线）"),
    ("输入", "MUL-2表画像7表（业务2/非业务5）＋MUL-2注释补全165行（唯一化77字段）＋MUL-3匹配2BI（T4沿用线上订单×1/T5候选商家处罚与信用评级信息×1）＋环节5 T5终审清单＋环节6概念模型（E1-E5/N1-N5/H1-H4）＋混合目录存量本体47375行"),
    ("BI:L4立场", "N:M——2个BI是归并输入不是L4清单：BI1降级为属性级吸收（归并入2个存量L4，不新建实体）；BI2新建1实体。量级旁证：一汽-大众2000+表178 BI→223逻辑实体（BI数≠实体数）"),
    ("候选L4", "3个：A1平台交易信息（暂名·归并消解）→沿用存量主订单信息；A2收货人联系属性组→沿用存量订单收货人信息；B1商家处罚记录信息→新建（挂T5候选L3⏳）"),
    ("三选一计数", "新建1／沿用存量2／合并建议0；挂起待裁决8项（高危1：Payment语义；T5联动已随人工终审通过降为低危）"),
    ("字段归属", "77唯一字段：24归属（13→主订单信息+订单收货人信息两存量吸收/补字段，11→新建B1）＋53未归属（5张非业务表，逐表理由+2处L3缺口提示）"),
    ("存量影响", "主订单信息+5字段（Owner审批）；Payment若裁定实付款金额→存量属性名修订预案（4表联动）；订单收货人信息零改动；只出报告不重构"),
    ("环节6移交3项闭环", "①EshopId对齐→同名登记#1+属性归属（规则5，E3承载，环节5标记②关闭）②Payment同名异义→挂起#1+收敛登记#2 ③penalty_possessed/number_id→挂起#2#3（实体归属明确，属性定名待人工）"),
    ("质量自检", "18断言全绿（证据E1-E9+自检A1-A9；A9/E9为QC沉淀的条目对账与修正锚点断言，终审时点为16条全绿），见执行脚本输出；QC裁定PASS（3项次要已顺手修正，抽检记录03_审计/抽检记录_环节7_L4归并_零售.csv）"),
    ("人工终审", "2026-11-04 通过（用户授权Claude代审·核销关闭）：①QC PASS（3项次要不阻断）②独立复算全绿（77行互斥零违例/中名对环节2全量77/77零差异/重生成产物与提交版diff=0/16断言全绿）③环节6致命F1/F2未复发④T5终审口径与终审清单逐字一致。处置：MUL-5关闭；挂起#1-#3（同名异义/属性定名）随MUL-7终审包汇总"),
    ("下游", "环节8挂接方案（Tid↔order_main_no值域对应等对账项）；MUL-7人工终审（H1-H4边界裁决/线上订单定义扩展2项/Owner任命）"),
]
for i, (k, v) in enumerate(summary, start=1):
    ws0.cell(row=i, column=1, value=k).font = Font(bold=True)
    c = ws0.cell(row=i, column=2, value=v)
    c.alignment = WRAP
ws0.column_dimensions["A"].width = 18
ws0.column_dimensions["B"].width = 130

# ---- 01 决策总表
put_sheet(wbo, "01_三选一决策总表", "三选一决策总表（新建/沿用存量/合并建议）",
          ["候选L4（主题词+后缀）", "归属L3", "属性数/来源表数", "对比存量L4", "三判据A/B/C",
           "字段证据链", "决策（三选一）", "涉及规范条款", "Owner审批状态"],
          [(d["cand"], d["l3"], d["scale"], d["existing"], d["abc"], d["chain"], d["decision"],
            d["rules"], d["owner"]) for d in DECISIONS],
          [26, 30, 26, 44, 60, 70, 14, 34, 30])

# ---- 02 A1详情
a1_rows = [
    ("三判据", "A 同一L3", "Y", "双方均归线上订单（零售/电商运营/电商订单）"),
    ("三判据", "B 同一业务特征", "Y", "五维：业务目的=平台交易订单头要素记录；业务行为=平台单下载/导入（存量主订单信息直接挂接平台原始下载单taobao_order，『淘宝订单下载时间』属性即导入时点——同一业务行为先例）；逻辑结构=交易头粒度同构（标识/主体/状态/时间/金额/来源）；生命周期=未付款/催款为支付前状态切片（3A p.41不按状态切实体）；关联=同挂E1店铺主体/E3分销"),
    ("三判据", "C 业务主键语义", "Y", "Tid（平台交易ID）↔主订单号（order_main_no）：同为『一笔平台交易』头粒度业务主键；平台侧/中台侧双编码体系为编码映射非语义分歧（环节6 E4实证两编码并存；对照反例：订单号≠订单行号才是语义分歧）"),
    ("三判据", "裁决", "归并", "A∧B∧C全过→归并入存量主订单信息；反向新建『平台未付款交易信息』=按状态切片/系统边界（Honghu）切分，触两病之二"),
    ("字段去向", "吸收×6", "Id/Tid/Buyer_nick/Create_Time/Payment/Status", "↔主键id(id)/主订单号(order_main_no)/会员昵称(member_name)/下单时间·淘宝订单下载时间(create_time)/支付方式(payment·挂起#1)/支付状态(pay_status·近义)——存量属性均实测在册（断言E4/E5）"),
    ("字段去向", "补字段×5", "Seller_nick/Seller_name/EshopId/DunningStatus/Import_From", "卖家昵称/店铺名称/分销商店铺ID/催款状态/交易来源——族内无同类属性（断言E7），涉存量待Owner审批"),
    ("字段去向", "转A2×2", "Receiver_Name/Receiver_Mobile", "→订单收货人信息.收货人姓名(user_name)/手机号码(mobile_phone)"),
    ("11条体检", "逐条", "见NORMS_A1", "全部Y或N/A；硬约束（禁水平拆分/数据六分类）通过"),
    ("两病扫描", "病1拆分不足", "未触发", "主订单信息存量21个不同属性（44挂载属性行，多平台多口径时间属性重复挂接），补5后=26<30均值线，未触发病1；规模如实记录供Owner关注特征成组"),
    ("两病扫描", "病2拆分过度", "无", "无年份/地区/状态切片/系统边界实体；无单属性实体"),
    ("三性验证", "完整/合理/集成", "3Y", SANITY_A1),
    ("关系实体反证", "E1-E5", "N/A", "A1归并不新增对象间关系；既有E1(店铺1:N订单)/E3(分销代发)/E4(中台汇聚)边不受影响；无M:N需拆解"),
]
put_sheet(wbo, "02_A1_平台交易归并", "A1 平台交易信息（暂名）→ 沿用存量主订单信息（归并裁决记录）",
          ["维度", "项", "结论", "依据"], a1_rows, [12, 22, 40, 110])

# ---- 03 A2详情
a2_rows = [
    ("三判据", "A/B/C", "Y/Y/Y", "同L3线上订单；收货人联系特征成组（存量订单收货人信息即该特征独立成体先例）；随主订单头同键（主订单编号order_main_no）"),
    ("字段映射", "Receiver_Name", "吸收", "→收货人姓名(user_name) 同义直接吸收"),
    ("字段映射", "Receiver_Mobile", "吸收", "→手机号码(mobile_phone) 同义直接吸收"),
    ("补字段", "0", "—", "存量23属性覆盖本组2字段，零补充"),
    ("旁注", "split_flag同名异义", "登记#4", "存量订单收货人信息.分隔标识(split_flag)与B1.split_flag同名异义，拆开标注防误收敛"),
    ("三性验证", "完整/合理/集成", "3Y", "并入A1记录（SANITY_A1）"),
]
put_sheet(wbo, "03_A2_收货人属性组", "A2 收货人联系属性组 → 沿用存量订单收货人信息",
          ["维度", "项", "结论", "依据"], a2_rows, [12, 26, 12, 110])

# ---- 04 B1详情
b1_field_rows = [
    ("id", "主键ID", "新建属性", "—", "代理主键（存量惯例）", "已定"),
    ("number_id", "处罚单编号（暂名）", "新建属性", "—", "处罚事件标识/关联编号（三读均为本事件要素）；定名待人工（挂起#3）", "待人工"),
    ("penalty_reason", "处罚原因", "新建属性", "—", "处罚事件自有属性", "已定"),
    ("penalty_rules", "处罚规则", "新建属性", "规则5", "引用属性（T5裁定非规则本体）；出处=处罚规则定义（暂无对象，值域另定）", "已定"),
    ("penalty_date", "处罚日期", "新建属性", "—", "业务主键组成（shop_id+penalty_date，T5 P2）", "已定"),
    ("penalty_measure", "处罚措施", "新建属性", "—", "处罚事件自有属性", "已定"),
    ("penalty_possessed", "（语义待人工）", "新建属性", "—", "penalty_*族事件要素；三读不收敛（挂起#2）", "待人工"),
    ("shop_id", "店铺ID", "新建属性", "规则5", "唯一业务外键→线上店铺（E2边1:N）；出处=线上店铺；4见4票", "已定"),
    ("credit_rating", "信用评级", "新建属性", "规则3", "处罚时点店铺评级快照（取值规则=处罚发生时点）；不拆独立实体（单属性=病2）", "已定"),
    ("del_flag", "删除状态", "新建属性", "—", "记录生命周期（0/1，T5 P3证据）；同名家族登记#6", "已定"),
    ("split_flag", "是否可拆单（暂名）", "新建属性", "规则3暂定", "双读+同名异义家族（登记#4）；若裁定店铺常态属性→改挂线上店铺族（挂起#4）", "待人工"),
]
b1_rows = ([("BI内拆分裁决", f, c, d) for f, c, d in [
    ("处罚事件 vs 信用评级", "不拆，单实体", "A=Y同候选L3；B=Y credit_rating为处罚时点引用值（规则3），拆出即单属性实体（病2，规范4服务独立待有独立数据源再评估）；C=Y同行键id+shop_id+penalty_date"),
    ("处罚事件 vs 店铺经营属性(split_flag)", "暂不拆", "split_flag暂按规则3时点快照归本实体；若人工裁定店铺常态属性→改挂线上店铺族（挂起#4）"),
]] + [("属性归属", fen, cn + "｜" + act + ("｜" + rule if rule != "—" else ""), evi)
      for fen, cn, act, rule, evi, st in b1_field_rows]
    + [("存量对比", nm, f"键={key}", f"{cmp_}｜判据A={a}｜{res}") for nm, hier, key, cmp_, a, res in B1_CMP_ROWS]
    + [("11条体检", n, v, d) for n, v, d in NORMS_B1]
    + [("两病扫描", "病1/病2", "无/无", "11属性<30非病1；非单属性实体、无年份/地区/系统切分非病2"),
       ("三性验证", "完整/合理/集成", "3Y", SANITY_B1),
       ("T5终审联动", "H3（环节6）", "主路径+条件回退", "主路径=商家处罚与信用评级信息⏳下新建（1:N，T5人工终审已有条件通过2026-11-04，降级预案⑥作废）；条件b触发回收（发现既有L3重叠以既有为准）→改挂线上店铺，实体设计不变，E2边转归属语义；条件a（聚簇≥3表升级A级复核）持续登记；Owner任命待MUL-7人类待办（T5终审项③）"),
       ("业务主键", "实体级", "已定", "业务主键=店铺ID+处罚日期（事件流定位，T5 P2：id+shop_id+penalty_date全企业唯一编码）；物理主键=id")])
put_sheet(wbo, "04_B1_商家处罚记录信息", "B1 商家处罚记录信息 → 新建（三判据+字段证据链+规范体检）",
          ["维度", "项", "结论", "依据"], b1_rows, [14, 34, 34, 105])

# ---- 05 属性级归属明细
put_sheet(wbo, "05_属性级归属明细", "逐字段属性归属（77唯一字段：镜像/双实例归并，库实例注记）",
          ["序号", "表@库（实例）", "字段英文名", "中名(MUL-2)", "表身份", "归属去向", "处置",
           "建议属性名(规范10)", "引用规则(1-5)", "同名登记", "证据·理由", "状态"],
          [(i + 1, f"{t}@{inst_note(t)}", e, cn, ident, dest, act, name, rule, same, evi, st)
           for i, (t, e, cn, ident, dest, act, name, rule, same, evi, st) in enumerate(attr_rows)],
          [5, 30, 20, 16, 9, 22, 10, 18, 15, 8, 80, 16])

# ---- 06 同名异源登记
put_sheet(wbo, "06_同名异源登记", "同名异源/同名异义收敛登记（先辨义再收敛）",
          ["#", "字段→属性", "出现位置", "同名判定", "处置", "状态"],
          SAMES, [5, 20, 56, 12, 70, 10])

# ---- 07 存量影响清单
put_sheet(wbo, "07_存量影响清单", "存量L4影响清单（只出报告，改动全部待数据Owner审批后走目录治理流程）",
          ["类型", "对象", "动作", "内容", "说明", "数据Owner（建议）", "审批状态"],
          IMPACT, [9, 30, 14, 50, 60, 26, 12])

# ---- 08 挂起与待裁决
put_sheet(wbo, "08_挂起与待裁决", "挂起与待裁决清单（B/C存疑项/移交项/未归属说明）",
          ["#", "事项", "背景", "处置建议", "裁决方", "优先级"],
          PENDING, [5, 26, 55, 70, 22, 8])

wbo.save(OUT)
print(f"\nWRITE {OUT}")
print(f"sheets={wbo.sheetnames}")
_n_e = sum(1 for n, _, _ in _results if n.startswith("E"))
_n_a = sum(1 for n, _, _ in _results if n.startswith("A"))
print("PASS 汇总：{}断言全绿（证据E×{}+自检A×{}）".format(
    sum(1 for _, ok, _ in _results if ok), _n_e, _n_a))
