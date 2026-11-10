#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""财务管理域 L3 路由（S3/S4 共用单点·MUL-286）

为什么要有这个单点：S3（L4 归属候选）必须先知道 L3 才能只在同一 L3 下找 L4
（R-N12 判据A：同一 L3 之下）；S4（L3 判定）若各写一套规则，两法必然大面积冲突。
故把「表 → L3」抽成单一函数，S3/S4 同源调用；SP5 的「自上而下」再独立走目录树
演绎，与这里的结果对照。

路由依据（优先级从高到低）：
  P1 表名前缀族（域内命名契约，如 ivat_=进项 ovat_=销项 sb_=申报 fmdm_=主数据）——可靠度最高
  P2 中文名语义关键词
  P3 字段面主体键语义
  P4 L2 内兜底（标「兜底」并要求 S5 复核）

所有结果都受 **L2 约束**：L3 必须 ∈ 该表 S0 L2 的在册 L3 池（R-N11 段3 归位唯一性）。
"""
import collections
import re

import _2_5_common as C

# L2 → 该 L2 下允许的 L3 池（来自域上下文包索引，与 614 权威源交集）
# 说明：S0 的 L2 只有 税务管理/财务主数据/应收管理 三个有本批表；其余 L2 的 L3 池照索引全量保留。
L2_POOL = None   # 运行时从 load_l4_index() 填充


def _pool():
    global L2_POOL
    if L2_POOL is None:
        _, l3_of_l2 = C.load_l4_index()
        L2_POOL = {k: set(v) for k, v in l3_of_l2.items()}
    return L2_POOL


# ── P1 前缀族（仅财务管理域 14 库的实测表名族；一条一个 L3） ──────────────
PREFIX = [
    # ① 进项发票（etcloud 进项采集子系统）
    (r"^ivat_", "进项发票信息"),
    # ② 销项发票（销项开票子系统 / 乐企 / 供应商单据）
    (r"^ovat_", "销项发票信息"),
    (r"^sc_ovat", "销项发票信息"),
    (r"^lq_", "销项发票信息"),
    # ③ 税务申报（申报表与底稿）
    (r"^sb_zzs", "税务申报信息"),
    (r"^sb_kmye", "税务申报信息"),
    (r"^sb_gl_vat", "税务申报信息"),
    (r"^sb_sbzl", "税务申报信息"),
    (r"^sb_unbilled", "税务申报信息"),
    (r"^sb_mb", "税务申报信息"),
    (r"^sb_org_mb", "税务申报信息"),
    (r"^sb_swkjkm", "税务申报信息"),
    (r"^sb_", "税务申报信息"),
    (r"^ods_01_kmye", "税务申报信息"),
    (r"^t_vat", "税务申报信息"),
    (r"^t_real_small_vat", "税务申报信息"),
    (r"^t_archive", "税务申报信息"),
    (r"^ods_", "税务申报信息"),
    # ③b 申报侧台账/系统表（bi_ 指标告警、sys_ 平台、lic_ 许可、uims_ 采集客户端、wf_ 审批）
    (r"^lic_|^belle_register|^uims_client|^uims_server", "财务客户信息"),
    (r"^bi_|^sys_|^uims_|^wf_|^url_long_request|^auth_|^sms$", "税务申报信息"),
    # ④ 财报（合并报表底稿 / 财务报表申报表）
    (r"^sb_cwbb", "财报"),
    (r"^CCH_", "财报"),
    (r"^p0000\d_", "财报"),
    (r"^p00\d00_", "财报"),
    (r"^static_report", "财报"),
    (r"^merge_", "财报"),
    (r"^data_aduit", "财报"),
    (r"^finance_cadre", "财报"),
    (r"^system_conf_zone", "财报"),
    # ⑤ 财务主数据（fmdm / bip）
    (r"^fmdm_brdinfo", "财务结算基础信息"),
    (r"^fmdm_coding|^fmdm_data_type|^fmdm_dictionary|^fmdm_mapping|^fmdm_file_module|"
     r"^fmdm_minio|^fmdm_eseal|^fmdm_seal|^fmdm_qxmall|^fmdm_seller_blacklist|^fmdm_department_rule", "财务结算基础信息"),
    (r"^fmdm_department|^fmdm_org_|^fmdm_unit_", "财务公司信息"),
    (r"^fmdm_bip_brand|^fmdm_nc_brand|^fmdm_brand|^fmdm_sales_channel", "财务品牌信息"),
    (r"^fmdm_", "财务公司信息"),
    (r"^bip_bd_exchangerate", "财务结算基础信息"),
    (r"^bip_", "财务公司信息"),
    (r"^kd_", "财务公司信息"),
    # ⑥ 应收（收款/结算/稽核）
    (r"^tbl_fin_domestic_statement", "财务门店结算订单信息"),
    (r"^tbl_fin_already_income", "财务门店结算订单信息"),
    (r"^tbl_fin_domestic_property", "财务门店结算订单信息"),
    (r"^tbl_fin_domestic_today_report", "财务电商稽核信息"),
    (r"^tbl_wms_", "财务门店结算订单信息"),
    (r"^tbl_fin_", "财务门店结算订单信息"),
    (r"^NC_", "财务结算基础信息"),
    (r"^NCCRS", "财务结算基础信息"),
    (r"^FSP_", "财务结算基础信息"),
    (r"^SOURCE_SYSTEM", "财务结算基础信息"),
    (r"^org_", "财务公司信息"),
    (r"^position$", "财务公司信息"),
    (r"^terminal_", "财务公司信息"),
    (r"^module_|^role_|^authority|^real_estate|^notice_|^sys_msg|^task_center|^pay_email|^coding_rule",
     "财务结算基础信息"),
]

# ── P2/P3 关键词（中文名 / 字段面） ────────────────────────────────────
KEYWORD = [
    (r"进项|抵扣|勾选|认证|底账|海关缴款|专票|票据采集", "进项发票信息"),
    (r"销项|开票|红字|赋码|税控|销方|发票模板|乐企", "销项发票信息"),
    (r"申报|纳税|增值税|所得税|税种|申报表|附列资料|税费|税务", "税务申报信息"),
    (r"利润表|资产负债表|现金流量表|所有者权益|财报|财务报表|底稿|合并报表|合并|总账|科目余额", "财报"),
    (r"应收|收款|到账|核销|对账|验收单|销售订单|结算单", "财务门店结算订单信息"),
    (r"账单|唯品|抖音|团购|电商账", "财务电商账单信息"),
    (r"稽核|差异", "财务电商稽核信息"),
    (r"自助缴费|券码|缴款", "自助缴费缴款通知单"),
    (r"批发|预收|客户余额", "财务批发结算信息"),
    (r"出库|装车", "成品结算"),
    (r"应付|请款|付款|扣款|索赔|委外对账|供应商结算", "财务供应商结算信息"),
    (r"合同", "合同单"),
    (r"成本|存货|材料|工单|暂估", "财务存货成本信息"),
    (r"成本中心", "工厂成本中心管理"),
    (r"费用|扣费|扣项", "财务门店结算费用信息"),
    (r"凭证", "费用凭证"),
    (r"客户", "财务客户信息"), (r"供应商", "财务供应商信息"),
    (r"公司|行政架构|组织|机构|部门|联行号", "财务公司信息"),
    (r"品牌", "财务品牌信息"), (r"店铺", "财务店铺信息"),
    (r"汇率|币种|结算基础|计量单位|资产类别|会计科目|科目体系|现金流量项目", "财务结算基础信息"),
    (r"资金|流水|交易|账户|银行", "资金流水信息"),
    (r"固定资产", "固定资产信息"), (r"无形资产", "无形资产信息"),
    (r"投资资产", "投资资产信息"),
    (r"预算", "资金计划预算"), (r"调拨", "资金调拨"),
]


# ── P0 库级默认（同一物理库的 T2/技术表归其所属业务面；库→主业务 L3） ─────
# 与 S0 域级剖析的「所属系统」一致：etcloud=纳税申报采集 → 申报面；
# finance_db=电商订单财务结算 → 电商账单面；retail_crs=合并报表 → 财报底稿面；
# retail_sspay=公共资源 → 财务结算基础；config 两库=财务辅助配置平台 → 财务结算基础。
DB_DEFAULT = {
    "etcloud": ("税务申报信息", "库级归属：etcloud＝企业纳税申报采集（S0 域级剖析）"),
    "etcloud_his": ("税务申报信息", "库级归属：etcloud_his＝纳税申报采集历史库"),
    "etcloud_bi": ("税务申报信息", "库级归属：etcloud_bi＝申报侧 BI 数据集市"),
    "e_tax_manage": ("销项发票信息", "库级归属：e_tax_manage＝税务管理（销项开票/乐企）"),
    "retail_crs": ("财报", "库级归属：retail_crs＝合并报表系统"),
    "finance_db": ("财务电商账单信息", "库级归属：finance_db＝电商订单财务结算"),
    "retail_sspay": ("财务结算基础信息", "库级归属：retail_sspay＝财务公共资源"),
    "etcloud_config_service": ("财务结算基础信息", "库级归属：配置中心（财务辅助）"),
    "etcloud_config_portal": ("财务结算基础信息", "库级归属：开放平台门户（财务辅助）"),
    "fas_interface": ("财务结算基础信息", "库级归属：FAS 公共接口"),
    "retail_tax": ("税务申报信息", "库级归属：retail_tax＝财务公共服务（税务）"),
    "retail_fmdm": ("财务公司信息", "库级归属：retail_fmdm＝财务主数据"),
    "RETAIL_NC": ("财务结算基础信息", "库级归属：RETAIL_NC＝零售NC财务核算"),
    "RETAIL_NC_REPORT": ("财报", "库级归属：RETAIL_NC_REPORT＝NC报表系统"),
}


def route(tbl, cn, l2, biz_fields, bi="", allow_fallback=True, db=""):
    """表 → (L3, 通道说明, 是否兜底)。所有结果受 L2 池约束。"""
    pool = _pool().get(l2) or set()

    def ok(l3):
        return l3 in pool if pool else True

    for pat, l3 in PREFIX:
        if re.search(pat, tbl, re.I) and ok(l3):
            return l3, f"表名前缀族 {pat}", False
    for pat, l3 in KEYWORD:
        if re.search(pat, cn or "") and ok(l3):
            return l3, f"中文名关键词「{pat}」", False
    if bi:
        for pat, l3 in KEYWORD:
            if re.search(pat, bi) and ok(l3):
                return l3, f"BI 业务项关键词「{pat}」", False
    ftext = " ".join(f"{f['en']} {f['cn']}" for f in (biz_fields or [])[:40])
    for pat, l3 in KEYWORD:
        if re.search(pat, ftext) and ok(l3):
            return l3, f"字段面关键词「{pat}」", False
    # P0 库级默认（技术/配置表归所属业务面，非兜底——有系统级依据）
    if db in DB_DEFAULT:
        cand, why = DB_DEFAULT[db]
        if ok(cand):
            return cand, why, False
        # 库级默认 L3 不在本表 L2 池内 → 跨 L2 歧义，交 S0 复核，不硬塞
        return "", f"{why}，但该 L3「{cand}」不在 S0 给的 L2「{l2}」池内（跨 L2 歧义）", False
    # 无兜底：宁可留空交 S5 判，也不按「属性量最大」硬塞一个语义无关的 L3
    return "", f"L2「{l2}」池内无一 L3 可语义命中（转 S5）", False


def cross_l2_probe(tbl, cn, l2, biz_fields, bi=""):
    """跨 L2 探测：不受 L2 池约束地跑语义路由，看它是否落到别的 L2 的 L3。

    用于识别「S0 的库级 L2 归属对本表过粗」——此时应打回 S0 复核，禁在 S4/S5 静默改写 L2
    （R-N11 段3 归位唯一性 / SP4 打回权）。
    """
    for pat, l3 in PREFIX:
        if re.search(pat, tbl, re.I):
            return l3, f"表名前缀族 {pat}"
    for pat, l3 in KEYWORD:
        if re.search(pat, cn or ""):
            return l3, f"中文名关键词「{pat}」"
    if bi:
        for pat, l3 in KEYWORD:
            if re.search(pat, bi):
                return l3, f"BI 业务项关键词「{pat}」"
    return "", ""
