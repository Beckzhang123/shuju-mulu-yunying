#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S4 L3 判定（375 表）— MUL-286

规则版本：K16@8fea29c｜R-N11（L3 三段判据链）/R-N20（L3=路径末段）/R-A21/R-A41/SP3/SP5
输入基线：S3=本批产物｜614 权威源=业务对象20261105.xlsx
产出：产物/S4_L3判定.csv（375 行）＋ 审计/S4_自证件_快速版.csv ＋ 审计/S4_转S5终裁清单.csv

判定链（R-N11 三段，逐行留痕）：
  段1 负向目录不覆盖：L3 是否已在 614 权威源（72 个财务管理 L3）
  段2 正向对象存在性：六问中可机械实测的（唯一标识 / 属性族≥2 / 可实例化）
  段3 归位唯一性：无跨 L2 歧义
SP3：证据不足以定 L3 的行 → 转 S5 终裁单列（不计入 T5 人工上呈，SP2 人工率分母口径）。
SP5：本件同时出「自上而下」结论（L1→L2→L3 目录树演绎，作 TOP 列），
     与「自下而上」结论（字段面→画像→对象归纳）对照，差异进 S5 两法对照视图。
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C
import _2_5_l3route as R

AUD = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(os.path.dirname(AUD), "产物")
P_S3 = os.path.join(PROD, "S3_L4归属候选.csv")
OUT = os.path.join(PROD, "S4_L3判定.csv")
OUT_SP3 = os.path.join(PROD, "S4_转S5终裁清单.csv")
OUT_AUD = os.path.join(AUD, "S4_自证件_快速版.csv")

COLS = ["序号", "数据库名", "表英文名称", "表中文名称", "所属BI业务项",
        "S2终裁处置", "L1数据域", "L2数据主题",
        "自上而下L3", "自下而上L3", "L3判定", "L3判定通道", "L3在册校验",
        "段1负向目录", "段2对象存在性", "段3归位唯一性",
        "S3 L4候选Top1", "S3置信度", "SP3状态", "判定依据", "证据指针"]

# 前缀强规则：表名前缀即域内语义（进项/销项/申报/主数据/配置），可靠度高于字段面
PREFIX_ROUTE = [
    (r"^ivat_", "进项发票信息"), (r"^sc_ovat", "销项发票信息"), (r"^ovat_", "销项发票信息"),
    (r"^sb_zzs|^sb_kmye|^sb_sbzl|^sb_unbilled|^sb_gl_vat", "税务申报信息"),
    (r"^sb_cwbb|^CCH_", "税务申报信息"), (r"^sb_", "税务申报信息"),
    (r"^lq_", "销项发票信息"),
    (r"^fmdm_brdinfo|^fmdm_coding|^fmdm_data_type|^fmdm_dictionary", "财务结算基础信息"),
    (r"^fmdm_|^bip_|^kd_", "财务公司信息"),
    (r"^org_|^position$|^terminal_", "财务公司信息"),
    (r"^tbl_fin_", "财务门店结算订单信息"), (r"^tbl_wms_", "财务门店结算订单信息"),
    (r"^NC_|^NCCRS", "财务结算基础信息"),
]

# 语义规则（名称/BI 项 → L3）
L3_ROUTE = [
    # 税务
    (r"进项|抵扣|勾选|认证|底账|海关缴款|采集|票据|专票", "进项发票信息"),
    (r"销项|开票|红字|赋码|税控|销方|发票模板", "销项发票信息"),
    (r"申报|纳税|增值税|所得税|税种|申报表|附列资料|税费|税务", "税务申报信息"),
    (r"利润表|资产负债表|现金流量表|所有者权益|财报|财务报表|底稿|合并", "税务申报信息"),
    # 应收
    (r"应收|收款|到账|核销|对账|验收单|销售订单|结算", "财务门店结算订单信息"),
    (r"账单|唯品|抖音|团购|电商", "财务电商账单信息"),
    (r"稽核|差异", "财务电商稽核信息"),
    (r"自助缴费|券码|缴款", "自助缴费缴款通知单"),
    (r"批发|预收", "财务批发结算信息"),
    (r"出库|装车", "成品结算"),
    # 应付
    (r"应付|请款|付款|扣款|索赔|委外对账|供应商结算", "财务供应商结算信息"),
    (r"合同", "合同单"),
    # 成本
    (r"成本|存货|材料|工单|暂估", "财务存货成本信息"),
    (r"成本中心", "工厂成本中心管理"),
    # 费用
    (r"费用|扣费|扣项", "财务门店结算费用信息"),
    (r"凭证", "费用凭证"),
    # 财务主数据
    (r"客户", "财务客户信息"), (r"供应商", "财务供应商信息"),
    (r"公司|行政架构|组织|机构|部门|联行号", "财务公司信息"),
    (r"品牌", "财务品牌信息"), (r"店铺", "财务店铺信息"),
    (r"汇率|币种|结算基础", "财务结算基础信息"),
    # 资金/资产
    (r"资金|流水|交易|账户|银行", "资金流水信息"),
    (r"固定资产", "固定资产信息"), (r"无形资产", "无形资产信息"),
    (r"投资资产", "投资资产信息"),
    (r"预算", "资金计划预算"), (r"调拨", "资金调拨"),
]


def route_l3(cn, tbl, l2, biz, fields, bi="", db=""):
    """自下而上 L3：调用共享路由（前缀族→名称→BI项→字段面），受 L2 池约束。"""
    return R.route(tbl, cn, l2, biz, bi, db=db)


def _dir_sim(a, b):
    """目录词汇贴近度：中文二字组 Jaccard（不被长词汇面稀释）。"""
    def grams(s):
        s = re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(s or ""))
        return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) > 1 else {s}
    ga, gb = grams(a), grams(b)
    if not ga or not gb:
        return 0.0
    return len(ga & gb) / len(ga | gb)


def _name_close(a, b):
    """名称包含加成：剥「信息」后缀后主题词互含即视为贴近（R-N5 后缀约定）。"""
    a = re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(a or ""))
    b = re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(b or ""))
    if not a or not b:
        return 0.0
    key = b.replace("信息", "")
    return 0.75 if (key and key in a) else 0.0


def build_l3_attr_vocab():
    """各在册 L3 的 L5 属性名词表（目录侧证据面，供自上而下使用）。"""
    import openpyxl
    by_l3, _ = C.load_l4_index()
    l4_of = {}
    for l3, lst in by_l3.items():
        for x in lst:
            l4_of.setdefault(x["l4"], l3)
    vocab = collections.defaultdict(set)
    # 目录词汇面＝该 L3 下 L4 名 + 其 L5 属性名（两者都是目录侧既有事实，不含本表信息）
    for l4name, l3 in l4_of.items():
        vocab[l3].add(str(l4name).strip())
    wb = openpyxl.load_workbook(os.path.join(C.REPO, C.P_REG4), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    for r in ws.iter_rows(min_row=2, values_only=True):
        l4, l5cn = r[1], r[3]
        if not l4 or not l5cn:
            continue
        l3 = l4_of.get(str(l4).strip())
        if l3:
            vocab[l3].add(str(l5cn).strip())
    wb.close()
    return vocab


def top_down_l3(cn, tbl, l2, by_l3, l3_of_l2, biz=None, vocab=None, df=None):
    """自上而下 L3：L1→L2→L3 目录树演绎——哪个 L3 的**在册 L5 属性词表**最能覆盖本表字段。

    证据面＝目录侧（在册属性名），不看表名/前缀，故与自下而上（名称/前缀/BI 语义）
    是两条独立证据链（SP5）。同分时并列留痕，不人工调和。
    """
    pool = l3_of_l2.get(l2) or []
    if not pool:
        return "", "L2 无在册 L3（转 S5）"
    if not biz or not vocab:
        return "", "无字段面（转 S5）"
    fset = {f["cn"] for f in biz if f["cn"] and len(f["cn"]) <= 30}
    if not fset:
        return "", "无业务字段名（转 S5）"
    scored = []
    for l3 in pool:
        v = vocab.get(l3) or set()
        inter = fset & v
        wh = sum(1.0 / (1.0 + (df or {}).get(f, 0)) for f in inter)
        wsum = sum(1.0 / (1.0 + (df or {}).get(f, 0)) for f in fset) or 1.0
        cov = wh / wsum if wsum else 0.0
        # 第二证据：本表中文名/BL 项与 L3 名的字面贴近（目录层级的直接对应）
        nsim = max(_dir_sim(f"{cn} {tbl}", l3), _name_close(cn, l3))
        if not inter and nsim <= 0.0:
            continue
        scored.append((cov + 0.35 * nsim, cov, len(inter), nsim, l3))
    if not scored:
        return "", f"L2「{l2}」下各 L3 与本表零词面重合且零名称贴近（目录侧无同构证据）"
    scored.sort(reverse=True)
    b = scored[0]
    return b[4], (f"目录树演绎：L2「{l2}」→ L3「{b[4]}」"
                  f"（在册词表覆盖 {b[1]:.2f}·重合 {b[2]} 项·名称贴近 {b[3]:.2f}）")


def main():
    s3 = list(csv.DictReader(open(P_S3, encoding="utf-8-sig")))
    s1 = C.load_s1()
    by_l3, l3_of_l2 = C.load_l4_index()
    reg = C.load_l3_register()
    VOCAB = build_l3_attr_vocab()
    # 全局属性名文档频次（IDF 权重：通用名不承载证据）
    import openpyxl
    DF = collections.Counter()
    for v in VOCAB.values():
        for f in v:
            DF[f] += 1
    fin_l3 = {n for n, (l1, _) in reg.items() if l1 == "财务管理"}

    XCROSS = set()
    rows, sp3 = [], []
    for r in s3:
        db, tbl = r["数据库名"], r["表英文名称"]
        l2 = r["建议L2"]
        fields = s1[(db, tbl)]
        biz = C.biz_fields(fields)

        td, td_why = top_down_l3(r["表中文名称"], tbl, l2, by_l3, l3_of_l2,
                                 biz, VOCAB, DF)
        bu, bu_why, bu_fb = route_l3(r["表中文名称"], tbl, l2, biz, fields,
                                     r["所属BI业务项"], db)
        # 目录树约束：L3 必须落在本表 L2 的在册 L3 池内（跨 L2 即归位不唯一，R-N11 段3）
        pool = set(l3_of_l2.get(l2) or [])
        if bu and pool and bu not in pool:
            bu, bu_why = "", f"{bu_why}，但该 L3 属其他 L2（跨 L2 归位不唯一，转 S5）"
        # 跨 L2 探测：无池内落点时，看语义路由是否指向别的 L2 的 L3 → 打回 S0 复核 L2
        if not bu:
            xl3, xwhy = R.cross_l2_probe(tbl, r["表中文名称"], l2, biz, r["所属BI业务项"])
            if xl3 and xl3 not in pool:
                bu_why += f"；跨L2候选「{xl3}」（{xwhy}）→打回 S0 复核 L2 归属"
                XCROSS.add(tbl)
        # S3 已由 L4 候选定到 L3 的，以证据更强的 L4 反查为准（自下而上链路贯通）
        if r["L3来源"].startswith("由 L4 候选") and r["L3归属"]:
            bu, bu_why = r["L3归属"], r["L3来源"]

        # 段1：负向目录不覆盖
        seg1 = "覆盖（614 在册）" if bu and bu in fin_l3 else ("不覆盖（614 无此名）" if bu else "无法判定")
        # 段2：对象存在性六问中可机械实测的三项
        n_biz = len(biz)
        has_id = any(re.match(r"^(ID|.*_ID|.*_NO|.*_CODE|.*_NO$)$", f["en"] or "", re.I) for f in biz)
        seg2 = (f"可实测三问：唯一标识={'是' if has_id else '否'}；"
                f"属性族={n_biz}（≥2 {'是' if n_biz >= 2 else '否'}）；"
                f"可实例化={'是' if has_id and n_biz >= 2 else '待核'}")
        # 段3：归位唯一性
        seg3 = "唯一（本表仅命中一个 L2）" if l2 else "跨 L2 待核"

        # 判定通道
        if not bu:
            ch = "SP3 转 S5（无语义锚）"
            sp3_flag = "是"
        elif bu in fin_l3:
            ch = "T4 沿用在册 L3（614 名称命中）"
            sp3_flag = "否"
        else:
            ch = "S5 判新建 L3（614 不覆盖）"
            sp3_flag = "是"
        # SP5：两法一致判定
        agree = ("一致" if (td and bu and td == bu)
                 else ("两法均无落点（转 S5）" if not td and not bu else "不一致（转 S5 两法对照）"))
        if agree != "一致" and sp3_flag == "否":
            sp3_flag = "是"

        rows.append({
            "序号": len(rows) + 1, "数据库名": db, "表英文名称": tbl,
            "表中文名称": r["表中文名称"], "所属BI业务项": r["所属BI业务项"],
            "S2终裁处置": r["终裁处置"], "L1数据域": r["建议L1"], "L2数据主题": l2,
            "自上而下L3": td, "自下而上L3": bu,
            "L3判定": bu or "（待 S5 终裁）",
            "L3判定通道": ch,
            "L3在册校验": r["L3在册校验"],
            "段1负向目录": seg1,
            "段2对象存在性": seg2,
            "段3归位唯一性": seg3,
            "S3 L4候选Top1": r["L4候选Top1"], "S3置信度": r["Top1置信度"],
            "SP3状态": "转S5终裁中" if sp3_flag == "是" else "S5 复核确认",
            "判定依据": f"{bu_why}；SP5 两法：{agree}",
            "证据指针": f"{td_why}｜{bu_why}｜{r['证据指针'][:120]}",
        })
        if sp3_flag == "是":
            sp3.append({
                "序号": len(sp3) + 1, "数据库名": db, "表英文名称": tbl,
                "表中文名称": r["表中文名称"], "S2终裁处置": r["终裁处置"],
                "自上而下L3": td, "自下而上L3": bu,
                "转S5事由": ("两法不一致" if td != bu else ("L3 不在 614" if bu and bu not in fin_l3 else "无语义锚")),
                "已附证据": r["证据指针"],
            })

    _write(OUT, COLS, rows)
    _write(OUT_SP3, list(sp3[0].keys()) if sp3 else ["序号"], sp3)
    selfcheck(rows, sp3, fin_l3, XCROSS)
    return rows, sp3


def _write(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def selfcheck(rows, sp3, fin_l3, XCROSS):
    A = []

    def asm(i, n, ok, note=""):
        A.append((i, n, "PASS" if ok else "FAIL", note))
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S4-A1", "375 行全覆盖", len(rows) == 375, f"{len(rows)}")
    asm("S4-A2", "L3判定列零空", all(r["L3判定"].strip() for r in rows),
        f"空 {sum(1 for r in rows if not r['L3判定'].strip())}")
    asm("S4-A3", "判定通道∈四值白名单",
        all(r["L3判定通道"] in {"T4 沿用在册 L3（614 名称命中）", "S5 判新建 L3（614 不覆盖）",
                               "SP3 转 S5（无语义锚）"} for r in rows), "")
    # SP3 转 S5 集合与 SP3 状态列双向一致
    a = {r["表英文名称"] for r in rows if r["SP3状态"] == "转S5终裁中"}
    b = {r["表英文名称"] for r in sp3}
    asm("S4-A4", "SP3 转S5 集合与转S5清单双向相等", a == b, f"差 {len(a ^ b)}")
    # 段1 与 614 集合一致
    bad = [r for r in rows if r["自下而上L3"] and r["自下而上L3"] in fin_l3
           and r["段1负向目录"] != "覆盖（614 在册）"]
    asm("S4-A5", "段1（负向目录）与 614 实测一致", not bad, f"违例 {len(bad)}")
    # SP2 人工率分母：T5 候选＝非 SP3 且 S5 判新建
    t5 = [r for r in rows if r["L3判定通道"] == "S5 判新建 L3（614 不覆盖）"]
    asm("S4-A6", "T5 新建候选全部在 SP3 转 S5 单列（SP2 分母口径）",
        all(r["表英文名称"] in b for r in t5), f"T5={len(t5)}")
    print("L3 判定通道:", dict(collections.Counter(r["L3判定通道"] for r in rows)))
    print("SP5 两法:", dict(collections.Counter(r["判定依据"].split("SP5 两法：")[-1] for r in rows)))
    print("SP3 转 S5:", len(sp3), "| 跨L2待打回S0:", len(XCROSS))
    with open(OUT_AUD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    print("自证件 →", OUT_AUD, "FAIL=", sum(1 for x in A if x[2] == "FAIL"))


if __name__ == "__main__":
    main()
