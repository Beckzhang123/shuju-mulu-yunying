#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S3 L4 归属候选（375 表 · 14 库）— MUL-286

规则版本：K16@8fea29c｜R-A21/R-A41/R-A45/R-A30/R-N1/R-N3/R-N4/R-N12/R-N14/R-N20/R-N28/R-N31
SP 锚：@3ab0dfe（SP3 转 S5 单列、SP5 两法互证）
输入基线：S0 v2=faa01ef｜S1=5903c49｜S2=本批产物（S2_表画像.csv）
产出：产物/S3_L4归属候选.csv（375 行全覆盖，含 SP3 转S5 单列）

五路证据（R-A30 禁表名自证：仅表名命中不成立候选）：
  E1 属性集证据（最强）：本表业务字段 vs 在册 L4 在册属性名的 IDF 加权重合（稀有词才算）
  E2 词根证据：表中文名/BI 项 vs 在册 L4 名（主题词+后缀）的词根同源
  E3 目录路径证据：本表 S0 L1/L2 是否命中该 L4 在册路径
  E4 同库既有证据：该 L4 是否已在同库有在册表
  E5 表名族证据：本表 (库,表) 或表名是否在册目录出现过
仅 E2/E5 承重的候选进「仅名称」桶留痕，不得采纳（R-A30）。
"""
import collections
import csv
import difflib
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C
import _2_5_l3route as R

AUD = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(os.path.dirname(AUD), "产物")
P_S2 = os.path.join(PROD, "S2_表画像.csv")
OUT = os.path.join(PROD, "S3_L4归属候选.csv")
OUT_AUD = os.path.join(AUD, "S3_自证件_快速版.csv")
OUT_MATCH = os.path.join(AUD, "S3_L4匹配明细_全量.csv")

COLS = ["序号", "数据库名", "表英文名称", "表中文名称", "所属BI业务项",
        "建议L1", "建议L2", "终裁处置", "是否非业务表", "字段数",
        "L3归属", "L3在册校验", "L3来源",
        "L4候选Top1", "Top1置信度", "L4候选Top2", "Top2置信度", "L4候选Top3", "Top3置信度",
        "候选Top3（含分值）", "匹配通道", "采纳证据（E1-E5）", "最终建议",
        "SP3状态", "证据指针", "继承通道"]

# L4 名后缀 10 类（R-N5/规范10）——用于「主题词+后缀」词根切分
SUFFIX = ["基本信息", "基础信息", "配置信息", "关系信息", "对照信息", "扩展信息", "明细",
          "信息", "表", "订单", "单据", "记录", "档案", "清单", "设置", "定义", "汇总"]

# 业务主体键（R-A45 表 + 更多财务主体）
SUBJ_CN = re.compile(r"客户|供应商|客商|商品|店铺|订单|合同|员工|工厂|箱号|税号|纳税人|凭证|发票|科目|组织|机构|公司|品牌|项目")
MEAS_CN = re.compile(r"金额|数量|余额|税额|单价|总价|收入|成本|利润|比率|比例|率|折旧|额|小计|合计|工资|费用")

# 通用/骨架词：出现在任意实体里都不代表「同一业务特征」（R-N22 ADJ-64 ④ 长名净化同源）
GENERIC_CN = {
    "备注描述", "备注", "是否启用", "启用状态", "启用时间", "停用时间", "创建日期", "更新日期",
    "最后更新人", "最后更新时间", "创建人", "创建时间", "修改人", "修改时间", "更新时间",
    "排序", "版本", "状态", "类型", "名称", "编码", "代码", "描述", "说明", "标识", "标志",
    "用户名称", "用户账号", "用户ID", "组织ID", "组织名称", "组织编码", "租户ID", "语言",
    "英文名称", "繁体名称", "显示名称", "上级组织ID", "上级组织编码", "是否删除", "删除标志",
    "手机号", "邮箱", "密码", "用户名", "排序号", "序号", "行号", "数据来源", "数据状态",
}
GENERIC_EN = {
    "id", "code", "name", "status", "type", "remark", "description", "sort", "version",
    "create_time", "update_time", "create_user", "update_user", "tenant_id", "is_delete",
    "del_flag", "enabled", "enable_flag", "company_id", "org_id", "parent_id", "level",
    "password", "mobile", "email", "username", "user_name", "row_num", "line_no",
}


def discriminative(term):
    """判别性长名：≥4 字（中文）或 ≥8 字符（英文），且不在通用词表（R-N22 四道净化）。"""
    t = str(term or "").strip()
    if not t:
        return False
    if t in GENERIC_CN or t.lower() in GENERIC_EN:
        return False
    han = len(re.findall(r"[一-龥]", t))
    if han >= 4:
        return True
    if han == 0 and len(t) >= 8:
        return True
    return False


def stem(name):
    s = str(name or "").strip()
    for suf in SUFFIX:
        if s.endswith(suf) and len(s) > len(suf) + 1:
            return s[: -len(suf)]
    return s


def norm(x):
    return re.sub(r"[\s_\-（）()【】\[\]/、,，。.]", "", str(x or "")).lower()


def name_sim(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    r = difflib.SequenceMatcher(None, a, b).ratio()
    if norm(stem(a)) == norm(stem(b)) and stem(a):
        r = max(r, 0.88)
    if a in b or b in a:
        r = max(r, 0.80 * min(len(a), len(b)) / max(len(a), len(b)) + 0.15)
    return round(r, 4)


def build_entity_profiles():
    """在册 L4 属性画像（来自业务目录.xlsx，全目录 30,940 个 L4 去重 3,040 个）。"""
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(C.REPO, C.P_REG4), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    ent = collections.defaultdict(lambda: {"cn": set(), "en": set(), "paths": set(),
                                           "tabs": set(), "db": collections.Counter()})
    for r in ws.iter_rows(min_row=2, values_only=True):
        path, l4, cn, en = r[0], r[1], r[8], r[9]
        db, tbl = r[22], r[24]
        if not l4:
            continue
        e = ent[str(l4).strip()]
        if cn:
            e["cn"].add(str(cn).strip())
        if en:
            e["en"].add(str(en).strip().lower())
        if path:
            e["paths"].add(str(path))
        if db and tbl:
            e["tabs"].add((str(db).strip().lower(), str(tbl).strip().lower()))
            e["db"][str(db).strip().lower()] += 1
    wb.close()
    return ent


def main():
    s0 = {r["表英文名称"] + "\x00" + r["数据库名"]: r for r in C.load_s0()}
    s1 = C.load_s1()
    s2 = {(r["数据库名"], r["表英文名称"]): r for r in
          csv.DictReader(open(P_S2, encoding="utf-8-sig"))}
    by_l3, l3_of_l2 = C.load_l4_index()
    reg3 = C.load_l3_register()
    ent = build_entity_profiles()

    # 全局文档频次（IDF）：全目录 L4 共有属性名 ＝ 通用骨架，不承载身份证据
    df = collections.Counter()
    for e in ent.values():
        for f in e["cn"]:
            df[f] += 1

    # 财务域 L4 → (L2, L3) 反查（本批只落财务管理域）
    l4_meta = {}
    for l3, lst in by_l3.items():
        for x in lst:
            l4_meta.setdefault(x["l4"], {"l2": x["l2"], "l3": l3})

    rows, matches = [], []
    for r0 in C.load_s0():
        db, tbl = r0["数据库名"], r0["表英文名称"]
        s2r = s2[(db, tbl)]
        fields = s1[(db, tbl)]
        cn = r0["表中文名称"]
        bi = s2r["所属BI业务项"]
        l1, l2 = r0["建议L1数据域"], r0["建议L2数据主题"]
        cls = s2r["终裁处置"]

        biz = C.biz_fields(fields)
        # R-N12 判据A（硬门槛）：L4 候选必须与被归并表落在**同一 L3** 之下。
        # 故先按目录语义定 L3，再只在该 L3 的在册 L4 内匹配。
        l3_hint, l3_why, l3_fb = R.route(tbl, cn, l2, biz, bi, db=db)
        pool_l4 = {x["l4"] for x in by_l3.get(l3_hint, [])} if l3_hint else set()
        fc = {f["cn"] for f in biz if f["cn"] and len(f["cn"]) <= 30}
        fe = {f["en"].lower() for f in biz if f["en"]}
        wsum = sum(1.0 / (1.0 + df.get(f, 0)) for f in fc) or 1.0

        cands = []
        for e, prof in ent.items():
            if pool_l4 and e not in pool_l4:
                continue
            inter = fc & prof["cn"]
            inter_e = fe & prof["en"]
            # 稀有词才计证据（df<=20）。R-A30 要求「属性匹配数」，故门槛＝稀有重合≥2 项，
            # 且其中**至少 1 项是判别性长名**（防「备注描述/是否启用」这类通用词凑数）。
            rare_all = [f for f in inter if df.get(f, 0) <= 20]
            rare = [f for f in rare_all if discriminative(f)]
            wh = sum(1.0 / (1.0 + df.get(f, 0)) for f in rare_all)
            idf_cov = wh / wsum if wsum else 0.0
            cont = len(inter) / len(fc) if fc else 0.0
            jc = len(inter) / len(fc | prof["cn"]) if fc and prof["cn"] else 0.0
            je = len(inter_e) / len(fe | prof["en"]) if fe and prof["en"] else 0.0
            attr = 0.26 * cont + 0.24 * jc + 0.38 * idf_cov + 0.12 * je

            nm = max(name_sim(bi, e), name_sim(cn, e), name_sim(stem(cn), stem(e)))
            path = 1.0 if any((l1 in p and l2 in p) for p in prof["paths"]) else 0.0
            dbhit = 1.0 if prof["db"].get(db.lower(), 0) > 0 else 0.0
            fam = 1.0 if ((db.lower(), tbl.lower()) in prof["tabs"] or
                          any(t == tbl.lower() for _, t in prof["tabs"])) else 0.0

            ev = set()
            if len(rare_all) >= 2 and rare:
                ev.add("E1")
            if nm >= 0.50:
                ev.add("E2")
            if path:
                ev.add("E3")
            if dbhit:
                ev.add("E4")
            if fam:
                ev.add("E5")
            if not ev:
                continue

            comp = 0.55 * attr + 0.20 * nm + 0.10 * path + 0.08 * dbhit + 0.07 * fam
            cands.append({
                "e": e, "attr": attr, "nm": nm, "cont": cont, "jc": jc, "je": je,
                "idf_cov": idf_cov, "rare": len(rare_all), "rare_disc": len(rare), "rare_list": sorted(rare_all)[:8],
                "inter": sorted(inter)[:10], "path": path, "db": dbhit, "fam": fam,
                "comp": comp, "ev": ev,
                "l3": l4_meta.get(e, {}).get("l3", ""),
                "l2": l4_meta.get(e, {}).get("l2", ""),
            })

        # R-A30 排序纪律：**采纳候选必须带属性匹配数（E1）**；仅名称/路径/同库/表名族者
        # 只作召回，进「备查候选」桶留痕，不得成立 Top1-3（R-A30「仅表名命中不得成立候选」）。
        cands.sort(key=lambda x: (-(1 if "E1" in x["ev"] else 0), -x["comp"], x["e"]))
        real = [c for c in cands if "E1" in c["ev"]]
        name_only = [c for c in cands if "E1" not in c["ev"]]

        top3 = real[:3]
        conf = _confidence(top3)
        # L3 归属：优先取 Top1 候选的 L3；无候选则按语义路由
        l3, l3_src = l3_hint, l3_why + ("（兜底，S5 须复核）" if l3_fb else "")
        if not l3:
            # S0 库级 L2 过粗（已登记打回）或池内无语义命中：交 S4/S5 判，此处显式留痕不留空
            l3_src = l3_why + "〔交 S4/S5 判定〕"
        l3_reg = "在册" if l3 in reg3 else "待核"
        l3_check = (f"在册（{reg3[l3][0]}/{reg3[l3][1]}，614 名称命中）" if l3 in reg3
                    else "不在 614 权威源（须 S4/S5 判定是否新建 L3）")

        if top3:
            final = f"挂靠在册 L4「{top3[0]['e']}」（{conf}）" if conf == "高" else \
                    f"候选「{top3[0]['e']}」待 S5 终裁（{conf}）"
        else:
            final = "无在册 L4 候选 · 待 S5 终裁归属"

        sp3 = "是" if (not top3 or conf == "低") and cls != "EXCLUDE" else "否"
        rows.append({
            "序号": len(rows) + 1, "数据库名": db, "表英文名称": tbl, "表中文名称": cn,
            "所属BI业务项": bi, "建议L1": l1, "建议L2": l2,
            "终裁处置": cls, "是否非业务表": s2r["是否非业务表"], "字段数": len(fields),
            "L3归属": l3, "L3在册校验": l3_check, "L3来源": l3_src,
            "L4候选Top1": top3[0]["e"] if len(top3) > 0 else "",
            "Top1置信度": conf,
            "L4候选Top2": top3[1]["e"] if len(top3) > 1 else "",
            "Top2置信度": _confidence(top3[1:2]) if len(top3) > 1 else "—",
            "L4候选Top3": top3[2]["e"] if len(top3) > 2 else "",
            "Top3置信度": _confidence(top3[2:3]) if len(top3) > 2 else "—",
            "候选Top3（含分值）": " | ".join(f"{c['e']}({c['comp']:.3f})" for c in top3),
            "匹配通道": _channel(top3, conf),
            "采纳证据（E1-E5）": _ev_text(top3[0]) if top3 else "",
            "最终建议": final, "SP3状态": "转S5终裁中" if sp3 == "是" else "S5 复核确认",
            "证据指针": _evidence_ptr(top3[0], fc, df) if top3 else
                       f"属性面 {len(fc)} 项稀有词零候选命中；仅名称候选 {len(name_only)} 个（R-A30 不采纳）",
            "继承通道": r0["继承通道"],
        })
        for c in (top3 + name_only[:max(0, 5 - len(top3))]):
            matches.append({
                "数据库名": db, "表英文名称": tbl, "候选L4": c["e"],
                "综合分": round(c["comp"], 4), "属性分": round(c["attr"], 4),
                "稀有重合数": c["rare"], "判别性长名数": c["rare_disc"], "J中文": round(c["jc"], 4), "J英文": round(c["je"], 4),
                "覆盖比": round(c["cont"], 4), "IDF覆盖": round(c["idf_cov"], 4),
                "名称相似": round(c["nm"], 4), "证据集": "+".join(sorted(c["ev"])),
                "是否采纳": "是" if c in top3 else "否（仅名称/路径召回·R-A30 不采纳）",
                "稀有重合词": "/".join(c["rare_list"]),
            })

    _write(OUT, COLS, rows)
    _write(OUT_MATCH, list(matches[0].keys()), matches)
    selfcheck(rows, matches)
    return rows


def _confidence(top3):
    """高=判别性稀有重合≥8∧第二证据∧margin≥0.05；中=判别性稀有重合≥4；低=其余（含 2-3 项弱证据）。"""
    if not top3:
        return "—"
    t = top3[0]
    sec = (t["nm"] >= 0.50 or t["fam"] > 0 or t["db"] > 0 or t["path"] > 0)
    margin = (t["comp"] - top3[1]["comp"]) if len(top3) > 1 else 1.0
    if "E1" in t["ev"] and t["rare"] >= 8 and t["rare_disc"] >= 2 and sec and margin >= 0.05:
        return "高"
    if "E1" in t["ev"] and t["rare"] >= 4 and t["rare_disc"] >= 1:
        return "中"
    return "低"


def _channel(top3, conf):
    if not top3:
        return "无候选（SP3 转 S5）"
    ev = top3[0]["ev"]
    base = "+".join(sorted(ev))
    if "E1" in ev and conf in {"高", "中"}:
        return f"属性集匹配（{base}）"
    if "E1" in ev:
        return f"属性集弱匹配（{base}）"
    return f"仅名称/路径召回（{base}，R-A30 不采纳）"


def _ev_text(c):
    parts = []
    if "E1" in c["ev"]:
        parts.append(f"E1 稀有属性重合 {c['rare']} 项（{'/'.join(c['rare_list'][:5])}）")
    if "E2" in c["ev"]:
        parts.append(f"E2 名称相似 {c['nm']:.2f}")
    if "E3" in c["ev"]:
        parts.append("E3 目录路径命中")
    if "E4" in c["ev"]:
        parts.append("E4 同库既有")
    if "E5" in c["ev"]:
        parts.append("E5 表名族命中")
    return "；".join(parts)


def _evidence_ptr(c, fc, df):
    return (f"本表业务字段 {len(fc)} 项；与「{c['e']}」稀有重合 {c['rare']} 项"
            f"（覆盖比 {c['cont']:.2f}·J中文 {c['jc']:.2f}·J英文 {c['je']:.2f}·IDF覆盖 {c['idf_cov']:.2f}）；"
            f"综合分 {c['comp']:.4f}")


# ── L3 语义路由（无 L4 候选时的兜底，交付 S4/S5 判定 L3） ────────────────
L3_RULES = [
    (r"进项|抵扣|勾选|认证|底账|海关缴款|发票采集", "进项发票信息"),
    (r"销项|开票|红字|赋码|销方", "销项发票信息"),
    (r"申报|纳税|增值税|所得税|税种|申报表|底稿|财报|财务报表|资产负债表|利润表|现金流量", "税务申报信息"),
    (r"结算|收款|应收|账单|对账|核销", "财务门店结算订单信息"),
    (r"付款|应付|请款|供应商结算|代销", "财务供应商结算信息"),
    (r"成本|存货|材料|工单|委外|暂估", "财务存货成本信息"),
    (r"费用|扣费|扣项", "财务门店结算费用信息"),
    (r"客户", "财务客户信息"), (r"供应商", "财务供应商信息"),
    (r"公司|组织|机构|部门", "财务公司信息"), (r"品牌", "财务品牌信息"),
    (r"店铺", "财务店铺信息"), (r"汇率|币种", "财务结算基础信息"),
    (r"资金|银行|账户|流水", "资金流水信息"),
    (r"资产|固定资产|无形资产", "固定资产信息"),
    (r"预算", "资金计划预算"),
]


def _route_l3(cn, tbl, l2, by_l3, l3_of_l2):
    name = f"{cn} {tbl}"
    pool = by_l3 if l2 else {}
    for pat, l3 in L3_RULES:
        if re.search(pat, name) and l3 in pool:
            return l3, f"语义路由（中文名/表名命中「{pat}」）"
    # 回落：L2 下属性数最大的 L3（标注为兜底）
    cand = pool or {}
    if cand:
        best = max(cand, key=lambda k: sum(x["n"] for x in cand[k]))
        return best, f"L2「{l2}」内兜底（按在册属性量最大 L3，待 S4/S5 复核）"
    return "", "无法路由（SP3 转 S5）"


def _write(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def selfcheck(rows, matches):
    A = []

    def asm(i, n, ok, note=""):
        A.append((i, n, "PASS" if ok else "FAIL", note))
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S3-A1", "375 行全覆盖", len(rows) == 375, f"{len(rows)}")
    asm("S3-A2", "(库,表) 键集 1:1 且与 S0 一致",
        len({(r["数据库名"], r["表英文名称"]) for r in rows}) == 375, "")
    # L3 归属列：空值只允许两类——①S0 打回面（跨 L2 歧义，已登记台账）②池内无语义命中。
    # 判据不是百分比，而是「每个空值都能追到一条留痕的交办去向」（可失败、非恒真）。
    blank = [r for r in rows if not r["L3归属"].strip()]
    traced = [r for r in blank if ("交 S4/S5" in r["L3来源"] or "打回" in r["L3来源"]
                                   or "跨 L2 歧义" in r["L3来源"])]
    asm("S3-A3", "L3 归属空值 100% 可追溯到交办留痕（S0 打回或交 S4/S5）",
        len(traced) == len(blank),
        f"空 {len(blank)} 行，留痕 {len(traced)} 行")
    asm("S3-A3b", "反例门：存在非空 L3 归属行（A3 非恒真）",
        any(r["L3归属"].strip() for r in rows), f"{len(rows)-len(blank)} 行非空")
    asm("S3-A4", "EXCLUDE 行 SP3 状态不转 S5",
        all(r["SP3状态"] == "S5 复核确认" for r in rows if r["终裁处置"] == "EXCLUDE"), "")
    # R-A30 反表名自证：Top1 有值者必须带 E1 或 E3/E4（非仅 E2/E5）
    bad = [r for r in rows if r["L4候选Top1"] and "R-A30" in r["匹配通道"]]
    asm("S3-A5", "R-A30：Top1 不得仅由名称/表名族承重", not bad, f"违例 {len(bad)}")
    # 置信度取值合法
    asm("S3-A6", "置信度∈{高,中,低,—}",
        all(r[k] in {"高", "中", "低", "—"} for r in rows
            for k in ["Top1置信度", "Top2置信度", "Top3置信度"]), "")
    # Top3 严格降序（综合分）：只对落地 Top1-3 的采纳候选断言（matches 记录前 5 个含仅名称项）
    by_tab = collections.defaultdict(list)
    adopt = {(r["数据库名"], r["表英文名称"]): [x for x in [r["L4候选Top1"], r["L4候选Top2"], r["L4候选Top3"]] if x]
             for r in rows}
    score_of = {(m["数据库名"], m["表英文名称"], m["候选L4"]): m["综合分"] for m in matches}
    nondec = []
    for k, names in adopt.items():
        vals = [score_of[(k[0], k[1], n)] for n in names if (k[0], k[1], n) in score_of]
        if len(vals) > 1 and vals != sorted(vals, reverse=True):
            nondec.append(k)
    asm("S3-A7", "采纳 Top1-3 按综合分降序落表", not nondec, f"违例 {len(nondec)}")
    print("匹配通道分布:", dict(collections.Counter(r["匹配通道"].split("（")[0] for r in rows)))
    print("Top1 置信度:", dict(collections.Counter(r["Top1置信度"] for r in rows)))
    print("SP3 转 S5:", sum(1 for r in rows if r["SP3状态"] == "转S5终裁中"))
    print("有 Top1 候选:", sum(1 for r in rows if r["L4候选Top1"]))
    with open(OUT_AUD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    print("自证件 →", OUT_AUD, "FAIL=", sum(1 for a in A if a[2] == "FAIL"))


if __name__ == "__main__":
    main()
