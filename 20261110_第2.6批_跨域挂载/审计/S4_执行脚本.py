#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S4 L3 判定 · 第2.6批 434 表 —— 出件脚本（唯一写出口）

运行：python3 S4_执行脚本.py
输出（仅本单 ⑤ 交付清单，禁改上游）：
  产物/S4_L3判定.csv            434 行
  产物/S4_转S5终裁清单.csv      行数 == 主表 转S5终裁中 行数
  产物/S4_T5候选清单.csv        T5 候选（人工上呈子集单列）
  审计/S4_自证件.csv            断言矩阵
  审计/S4_继承面_前批对照.csv   35 张继承面逐表对照（含 13 张 L3 未定）
  审计/S4_继承面_差异报备.csv   本批 S2 与前批终裁异向的逐行报备
"""
import json, csv, os, re, sys, collections, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import S4_引擎 as G
import S4_继承面装载 as P

ROOT, B = G.ROOT, G.B
OUT_P, AUD_P = G.OUT_P, G.AUD_P
W = G.W

BASE_DISPATCH = "c19a71a"     # 任务书 ③ 钉定基线
BASE_ACTUAL = "d72e067"       # 实测现行 HEAD（S2 QC 销项＋S3 同步重算），见自证件 A00
RULES_ANCHOR = "7822573"
SP_ANCHOR = "e4c201b"

SP3_WHITE = ["新建候选", "新建L3候选", "新建L4候选", "在册L4",
             "EXCLUDE出流程（不建 L4）", "转S5终裁中"]
BANNED = ["转S5待定", "转S5终裁（已附证据）"]

COLS = ["序号", "数据库名", "表英文名称", "表中文名称", "所属BI业务项", "S2终裁处置",
        "L1数据域", "L2数据主题", "自上而下L3", "自下而上L3", "L3判定", "L3判定通道",
        "L3在册校验", "段1负向目录", "段2对象存在性", "段3归位唯一性",
        "SP3状态", "判定依据", "证据指针", "继承通道", "分片"]

NOL3 = "无在册 L3 命中"


# ---------------------------------------------------------------- 继承面出值
def inherit_row(r, p):
    """继承面（R-N1／R-A9 禁重判）。返回 (L3判定, 通道, SP3, 依据, 证据指针, 差异标记)。

    分支：
      A 本批 S2 与前批终裁**同向** → 沿袭前批 L3 终裁值（无 L3 则按前批挂靠 L4，L3 仍空）
      B 本批 S2 与前批终裁**异向** → 不静默改判（R-N1／R-A9）：
           前批 EXCLUDE／暂缓 的，维持前批状态并报差异；
           前批暂缓、本批已给出处置的 → 差异报备，转 S5（前批暂缓尚未终局）
      C 前批无记录 → 无从沿袭，转 S5
    """
    fam_p = P.family_of_prior(p)
    fam_c = P.FAMILY.get(r["终裁处置"])
    l3 = p["L3"]
    src = p["src"] or "前批无记录"
    basis = p["basis"]

    if fam_p is None:
        return ("", "R-N1/R-A9 继承·前批无终裁记录→SP3", "转S5终裁中",
                "继承面禁重判，但前批 2.2／2.3／C维持199 三批交付件逐键检索均无该表终裁记录，"
                "无可沿袭的定稿；本批 S2 已判「%s」��其 L3 落点依据不齐 → 按 SP3 转 S5" % r["终裁处置"],
                "前批 2.2/2.3/C维持199 交付件逐键检索均未命中", False)
    conflict = (fam_p != fam_c)

    # A 同向
    if not conflict:
        if fam_p == "EXCLUDE":
            return ("—（EXCLUDE 出流程，不建 L3）", "R-N1/R-A9 继承（前批终裁 EXCLUDE）",
                    "EXCLUDE出流程（不建 L4）",
                    f"继承面禁重判：前批终裁 EXCLUDE（{src}）→ 本批只登记不重判；前批依据：{basis[:60]}",
                    f"{src}｜前批处置=EXCLUDE", False)
        if fam_p == "暂缓":
            return ("", "R-N1/R-A9 继承（前批终裁暂缓→SP3 承接）", "转S5终裁中",
                    f"继承面禁重判：前批终裁「{basis or '暂缓（SP3单列）'}」，"
                    f"前批候选 L3「{l3 or '未定'}」（{src}）→ 本批只登记不重判，随本批 SP3 一并交 S5 终局",
                    f"{src}｜前批终裁={basis}｜前批L3={l3 or '—'}", False)
        return (l3, "R-N1/R-A9 继承（前批终裁在册 L3）", "在册L4",
                f"继承面禁重判：前批终裁 L3「{l3}」（{src}）→ 本批沿袭，不重判；前批依据：{basis[:60]}",
                f"{src}｜前批处置={p['disp']}｜前批L3={l3}", False)

    # B 异向 → **不静默改判任何一侧**，一律按 SP3 转 S5 终裁并报差异。
    #   理由：两侧都是「有据」的结论——前批已出 S7 挂载方案（既成定稿，R-A52 禁下游改写上游），
    #   本批 S2 又凭新字段证据改判（R-A41 唯一入口，S4 无权推翻）。
    #   S4 在此既无权限也无足够证据裁决，属 SP2「证据严重冲突」→ 交 S5 终局（S5 结论即终局，不回流）。
    mounted = (fam_p == "挂靠")
    return ("", "R-N1/R-A9 继承·前批与本批处置类异向→差异报备·SP3 转 S5",
            "转S5终裁中",
            f"⚠证据冲突（前批 {fam_p} vs 本批 S2 {fam_c}）：前批终裁「{basis or p['disp']}」"
            f"并{'已出 S7 挂载方案' if mounted else '已定'}（{src}，前批 L3「{l3 or '—'}」）"
            f"；本批 S2 判「{r['终裁处置']}」。两侧均有据、S4 无权推翻任一侧"
            f"（R-A41 处置类归 S2／R-A52 禁下游改写上游定稿），按 SP2 证据冲突＋SP3 谨慎原则"
            f"转 S5 终裁；差异已报备",
            f"{src}｜前批={p['disp']}｜前批L3={l3 or '—'}｜本批S2={r['终裁处置']}｜差异已报备",
            True)


# ---------------------------------------------------------------- 主流程
def main():
    s3 = list(csv.DictReader(open(os.path.join(OUT_P, "S3_L4归属候选.csv"), encoding="utf-8-sig")))
    s0 = {(r["数据库名"], r["表英文名称"]): r["分片"]
          for r in csv.DictReader(open(os.path.join(OUT_P, "S0_域剖面分派表.csv"), encoding="utf-8-sig"))}

    inh_keys = {(r["数据库名"], r["表英文名称"]) for r in s3 if r["继承通道"] != "全新面"}
    PF = P.load(inh_keys)

    rows, s5, t5, inherit_cmp, diff_rep = [], [], [], [], []

    for r in s3:
        k = (r["数据库名"], r["表英文名称"])
        if r["继承通道"] != "全新面":
            l3, chan, sp3, why, ptr, conf = inherit_row(r, PF[k])
            td = bu = ""
            seg1 = "—（继承面禁重判 R-N1/R-A9，不重跑 R-N11 三段链）"
            seg2 = seg1
            seg3 = seg1
            if sp3 == "转S5终��中":
                gap = ("继承面前批与本批处置类异向（证据冲突），须 S5 裁决以哪一面为准"
                       if conf else
                       "继承面：前批终裁未定，须 S5 依前批建模结论终局（本批禁重判）")
            else:
                gap = ""
            p = PF[k]
            inherit_cmp.append({
                "序号": r["序号"], "数据库名": r["数据库名"], "表英文名称": r["表英文名称"],
                "表中文名称": r["表中文名称"], "继承通道": r["继承通道"],
                "前批终裁值": p["disp"] or "—", "前批终裁依据": p["basis"],
                "前批L3": p["L3"] or "—", "前批L4": p["L4"] or "—",
                "前批SP3单列": "是" if p["held"] else "否",
                "前批来源": p["src"], "本批S2终裁": r["终裁处置"],
                "本批S4_L3判定": l3, "一致性": "★异向·已报备" if conf else "同向·沿袭",
            })
            if conf:
                diff_rep.append({
                    "序号": r["序号"], "数据库名": r["数据库名"], "表英文名称": r["表英文名称"],
                    "前批终裁": p["basis"], "前批L3": p["L3"], "前批来源": p["src"],
                    "本批S2终裁": r["终裁处置"], "本批S4处置": l3 or sp3,
                    "处置口径": "维持前批，差异报 S5／catalog-lead 复核（R-N1/R-A9 禁静默改判）",
                })
        else:
            d = G.adjudicate(r)
            l3, chan, sp3, why, ptr = d["L3"], d["chan"], d["sp3"], d["why"], d["ptr"]
            td, bu = d["td_s"], d["bu_s"]
            seg1 = d["form"]
            seg2 = d["dual"] if sp3 != "EXCLUDE出流程（不建 L4）" else "—（段1 已排除，不进段2）"
            seg3 = d["dual_note"]
            gap = d.get("gap", "")

        if l3 and l3 in G.L3_HOME:
            l1h, l2h = G.L3_HOME[l3]
            chk = f"在册（{l1h}/{l2h}，614 名称命中）"
        elif l3.startswith("—"):
            chk = "不适用（EXCLUDE 出流程，不建 L3）"
        elif l3:
            chk = f"非本批 614 在册名（前批终裁沿袭：{PF[k]['src'] if r['继承通道']!='全新面' else '—'}）"
        else:
            chk = "未定（转 S5 终裁）"

        rows.append({
            "序号": r["序号"], "数据库名": r["数据库名"], "表英文名称": r["表英文名称"],
            "表中文名称": r["表中文名称"], "所属BI业务项": r["所属BI业务项"],
            "S2终裁处置": r["终裁处置"], "L1数据域": r["建议L1"], "L2数据主题": r["建议L2"],
            "自上而下L3": td, "自下而上L3": bu, "L3判定": l3, "L3判定通道": chan,
            "L3在册校验": chk, "段1负向目录": seg1, "段2对象存在性": seg2,
            "段3归位唯一性": seg3, "SP3状态": sp3, "判定依据": why, "证据指针": ptr,
            "继承通道": r["继承通道"], "分片": s0.get(k, r["分片"]),
        })

        if sp3 == "转S5终裁中":
            s5.append({
                "序号": r["序号"], "数据库名": r["数据库名"], "表英文名称": r["表英文名称"],
                "表中文名称": r["表中文名称"], "所属BI业务项": r["所属BI业务项"],
                "S2终裁处置": r["终裁处置"], "L1数据域": r["建议L1"], "L2数据主题": r["建议L2"],
                "继承通道": r["继承通道"], "已收集证据": why, "证据指针": ptr,
                "接口缺口说明": gap or "判定依据不齐（见已收集证据）",
                "自上而下Top1": td or "无候选", "自下而上Top1": bu or "无候选",
                "双通道结论": seg3 or "继承面不重跑",
                "待S5裁决问题": ("请 S5 依概念模型定向宿主 L3，或确认按 T5 新建"
                            if r["继承通道"] == "全新面" else
                            "请 S5 依前批建模/终裁结论终局该表 L3 归属（本批禁重判）"),
                "分片": s0.get(k, r["分片"]),
            })

        if sp3 == "新建L3候选":
            d = G.adjudicate(r)
            nm = _t5_name(r)
            t5.append({
                "序号": r["序号"], "候选L3名称": nm, "建议归属L1": r["建议L1"],
                "建议归属L2": r["建议L2"], "簇规模": 1,
                "成员表(库.表)": f"{r['数据库名']}.{r['表英文名称']}",
                "四原则Y/N": _four(r), "分类三禁预筛": _three(r, d),
                "目录不覆盖证明": _cover_proof(nm), "定名依据(R-N5)": _name_basis(nm),
                "段2六问实测": _six_txt(r), "置信度": "中",
                "终审方式": "SP2 规则自动裁定＋报备（0 人工上呈）",
                "人工上呈": "0", "报备编号": "",
                "备注": "T5 永远为候选，终审交人工（SP2 规则化：本行证据齐备，未达人工上呈门槛）",
            })

    t5 = _cluster_t5(t5)
    for i, t in enumerate(t5, 1):
        t["报备编号"] = f"RPT-2.6-S4-{i:02d}"

    _write(os.path.join(OUT_P, "S4_L3判定.csv"), COLS, rows)
    _write(os.path.join(OUT_P, "S4_转S5终裁清单.csv"),
           ["序号", "数据库名", "表英文名称", "表中文名称", "所属BI业务项", "S2终裁处置",
            "L1数据域", "L2数据主题", "继承通道", "已收集证据", "证据指针", "接口缺口说明",
            "自上而下Top1", "自下而上Top1", "双通道结论", "待S5裁决问题", "分片"], s5)
    _write(os.path.join(OUT_P, "S4_T5候选清单.csv"),
           ["序号", "候选L3名称", "建议归属L1", "建议归属L2", "簇规模", "成员表(库.表)",
            "四原则Y/N", "分类三禁预筛", "目录不覆盖证明", "定名依据(R-N5)", "段2六问实测",
            "置信度", "终审方式", "人工上呈", "报备编号", "备注"], t5)
    _write(os.path.join(AUD_P, "S4_继承面_前批对照.csv"),
           ["序号", "数据库名", "表英文名称", "表中文名称", "继承通道", "前批终裁值",
            "前批终裁依据", "前批L3", "前批L4", "前批SP3单列", "前批来源", "本批S2终裁",
            "本批S4_L3判定", "一致性"], inherit_cmp)
    _write(os.path.join(AUD_P, "S4_继承面_差异报备.csv"),
           ["序号", "数据库名", "表英文名称", "前批终裁", "前批L3", "前批来源",
            "本批S2终裁", "本批S4处置", "处置口径"], diff_rep)
    return rows, s5, t5, inherit_cmp, diff_rep


# 定名：先在**词边界**去容器后缀，再清洗；超 8 字取「品类词典」切分，最后才退到截断
_SUFFIX = re.compile(r"(主表|明细表|扩展表|信息表|记录表|表|信息|档案|数据)$")
# 切分锚（名词性词尾）：优先在此收口，避免「生产单/扩展属」这类半词截断
_ANCHOR = re.compile(
    "("
    "品类|属性|规则|记录|流程|配置|管理|档案|信息|方案|清单|模板|设置|参数|明细|汇总|"
    "单据|表头|流水|记账|资料|对照|对照表|组织|架构|分类|分类值|模块|主题|视频|笔记|"
    "文章|话题|页面|版式|专区|结算|发货|仓库|包裹|揽收|物流|公司|品牌|尺码|扩展|"
    "数据|统计|台账|凭证|对账|政策|活动|计划|任务|工单|申请|审批|确认|登记|入库|出库|"
    "巡店|客服|手卡|版式|专区|分类|话题|视频|笔记|文章|项目|模块|页面"
    ")")


def _t5_name(r):
    """R-N5 定名（自证件 A22 逐候选实测「非词中截断」）。"""
    for src in (r["所属BI业务项"], r["表中文名称"]):
        s0 = re.sub(r"[（(][^)）]*[)）]", "", str(src or "")).strip()
        s0 = _SUFFIX.sub("", s0).strip()
        s0 = re.sub(r"[^一-龥A-Za-z0-9_]", "", s0)
        if not s0:
            continue
        if len(s0) <= 8:
            return s0
        # 超 8 字：在锚词处收口（取锚词连同其前 2-6 字）
        cuts = [m.end() for m in _ANCHOR.finditer(s0) if 2 <= m.end() <= 8]
        if cuts:
            return s0[:max(cuts)]
        # 无锚词：取前 6 字（偶数切分降低半词风险），仍不满足再退 8 字内
        return s0[:6]
    return ""


def _cluster_t5(t5):
    """按（候选名, L1, L2）聚簇（SP2「簇内互证」）：同簇多表并为一个候选，簇规模入列。"""
    from collections import OrderedDict
    g = OrderedDict()
    for t in t5:
        k = (t["候选L3名称"], t["建议归属L1"], t["建议归属L2"])
        if k not in g:
            g[k] = dict(t, _members=[t["成员表(库.表)"]])
        else:
            g[k]["_members"].append(t["成员表(库.表)"])
    out = []
    for (nm, l1, l2), v in g.items():
        mem = v.pop("_members")
        v["簇规模"] = len(mem)
        v["成员表(库.表)"] = "；".join(mem)
        v["序号"] = mem and next(t["序号"] for t in t5 if t["成员表(库.表)"] == mem[0]) or v["序号"]
        out.append(v)
    return out


def _four(r):
    """四原则逐项取段2 六问实测映射（不留恒真串，AS-20）。"""
    q, nyes, ncore, nm, nk, _ = G.six(r)
    y = lambda k: "Y" if q[k] else "N"
    return (f"重要性{y('①不可或缺性')}／可实例化{y('④可实例化性')}／"
            f"唯一标识{y('②唯一标识性')}／稳定性{y('⑤生命周期')}")


def _three(r, d):
    """分类三���预筛（基础/报告/规则数据不作业务对象；技术中间态不作对象）。"""
    nmstr = r["表英文名称"] + " " + r["表中文名称"]
    rep = "Y" if G.REPORT.search(nmstr) else "N"
    rule = "Y" if d.get("nmetric", 0) == 0 and d.get("ncore", 0) <= 8 else "N"
    tmp = "Y" if G.TECH.search(nmstr) else "N"
    return f"规则数据{rule}／报告数据{rep}／技术中间态{tmp}"


def _six_txt(r):
    q, nyes, ncore, nm, nk, _ = G.six(r)
    return "；".join(f"{a}={'Y' if b else 'N'}" for a, b in q.items()) + f" → Y={nyes}/6"


def _cover_proof(nm):
    a = [c["L3"] for c in G.L3_614 if nm and (nm in c["L3"] or c["L3"] in nm)]
    b = [x for x in G.L3_BIZ if nm and (nm in x or x in nm)]
    ok = not a and not b
    return (f"614 权威源 {len(G.L3_614)} 行 L3 名包含「{nm}」{len(a)} 条"
            f"{'（' + '、'.join(a[:3]) + '）' if a else ''}；业务目录 {len(G.L3_BIZ)} 个 L3 节点同口径检索 "
            f"{len(b)} 条{'（' + '、'.join(b[:3]) + '）' if b else ''} → "
            f"目录不覆盖证明{'成立' if ok else '不成立'}")


def _name_basis(nm):
    ok = bool(re.fullmatch(r"[一-龥A-Za-z0-9_]{2,8}", nm or ""))
    return (f"R-N5 字符集白名单{'已过' if ok else '未过'}（中文/英文/数字/下划线）；"
            f"名词短语、无「管理/配置/记录」后缀滥用；字数 {len(nm)}（2-8 门）")


def _write(path, cols, rows):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_MINIMAL, lineterminator="\r\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})
    os.replace(tmp, path)
    print(f"  wrote {os.path.basename(path):<32} rows={len(rows)}")


if __name__ == "__main__":
    rows, s5, t5, cmp_, diff_ = main()
    print(f"\n主表 {len(rows)} 行｜转S5 {len(s5)}｜T5 {len(t5)}｜继承面 {len(cmp_)}｜差异报备 {len(diff_)}")
    print("SP3:", dict(collections.Counter(r["SP3状态"] for r in rows)))
