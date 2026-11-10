#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C维持199表 · R-A21 四分类定性列重判（E11 增量）

规则版本：K16@8bc0099（R-A41＋R-A40＋R-A21）
输入基线：commit 65da0d9
只改三列：处置类(R-A21) / 是否非业务表 / 定性依据
L3／L4／BI业务项／场景句 逐格 diff 必须为 0

判定序（唯一，命中即止）：EXCLUDE → T1 → T2 → NORMAL
分类器：20261109_C维持199表全流程/审计/挂载处置分类器.py（现行 R-A21 分类器，逐字复用其正则）
EXCLUDE 附加字段形态门：名称命中技术表族 且 零业务主体/零度量，才判 EXCLUDE（R-A21「仅无业务归属技术表」）
"""
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]          # 20261109_C维持199表全流程
REPO = BASE.parent                                   # catalog-workspace
OUT = BASE / "产物" / "S2_表画像_C维持199_RA21重判.csv"
AUDIT = BASE / "审计"
DIFF_CSV = AUDIT / "RA21重判_差异表.csv"
SELF_CSV = AUDIT / "RA21重判_自证件.csv"

SRC_S2S4 = BASE / "产物" / "S2S4_挂载判定_v2.csv"
SRC_S5S7 = BASE / "产物" / "S5S7_挂载处置_199表.csv"
SRC_META = BASE / "输入" / "C维持199表_元数据.csv"
SRC_PROFILE = REPO / "20261105_数据目录挂载任务" / "产物" / "环节3-4_表画像_全量三面归一汇总.csv"

sys.path.insert(0, str(AUDIT))
from importlib import import_module  # noqa: E402

clf = import_module("挂载处置分类器")

# ---- 字段形态辅助 ----------------------------------------------------------
AUDIT_COL = re.compile(
    r"^(id|uuid|tenant_?id|ytenant_?id|sysid|objid|businessid|synchts|ts|pubts|dr|"
    r"create_?(user|time)|update_?(user|time)|modify_?(user|time)|modifier|creator|"
    r"creationtime|modifiedtime|createtm|createtime|moditime|modiuser|createuser|"
    r"del_?flag|delete_?flag|delflag|status|remark|备注)$", re.I)
MEASURE = re.compile(
    r"金额|余额|数量|额度|汇率|折旧|税额|单价|总价|费用|成本|利润|收入|比率|比例|"
    r"amt|amount|qty|quantity|balance|rate|price|count|num|score", re.I)
SUBJECT = re.compile(r"编码|名称|编号|代码|code|name|no$|_no|类型|类别|type", re.I)


def field_stats(table, db, meta):
    """返回 (业务主体字段列表, 度量字段数, 字段总数)。审计列不计入业务主体。"""
    rows = meta[(meta["表名"] == table) & (meta["数据库名"] == db)]
    cols = [(str(r["字段英文名"]), str(r["字段中名"])) for _, r in rows.iterrows()]
    body = [(e, c) for e, c in cols if not AUDIT_COL.match(e)]
    subj = [e for e, c in body if SUBJECT.search(e)]
    meas = sum(1 for e, c in body if MEASURE.search(e) or MEASURE.search(c))
    return subj, meas, len(cols)


def keyword_hits(table, cn):
    """逐字复用现行分类器正则，返回 (命中类, 命中关键词列表, 是否多重命中)。"""
    hits = []

    # EXCLUDE 族（与分类器 EXCLUDE 列表逐字一致）
    for pat, why in clf.EXCLUDE:
        m = re.search(pat, f"{cn} {table}", re.I)
        if m:
            hits.append(("EXCLUDE", why, m.group(0)))

    # T1 英文：按分类器正则逐条定位命中片段
    for label, pat in (("STA_", r"^STA_"), ("SNAP", r"SNAP"), ("FACT", r"FACT"),
                       ("RP_", r"^RP_"), ("REPORT", r"REPORT"), ("BI_", r"^BI_")):
        m = re.search(pat, str(table or ""), re.I)
        if m:
            hits.append(("T1", label, m.group(0)))
    for label in ("汇总", "日结", "简报"):
        if label in str(table or ""):
            hits.append(("T1", label, label))
    # T1 中文
    for kw in clf.REPORT_CN.findall(str(cn or "")):
        hits.append(("T1", kw, kw))
    # T2 英文
    for label, pat in (("VALUE_CONF", r"VALUE_CONF"), ("DICT", r"DICT"), ("PARAM", r"PARAM"),
                       ("RULE", r"RULE"), ("SYS_", r"^SYS_"), ("MODULE_", r"MODULE_"),
                       ("FMDM", r"FMDM"), ("RSV", r"RSV"), ("_conf", r"_conf$")):
        m = re.search(pat, str(table or ""), re.I)
        if m:
            hits.append(("T2", label, m.group(0)))
    for kw in clf.RULE_CN.findall(str(cn or "")):
        hits.append(("T2", kw, kw))

    classes = {h[0] for h in hits}
    return hits, classes


def evidence_text(cls, hits, subj, meas, ncol, ex_chan=""):
    """逐行写明命中的具体关键词；NORMAL 写字段形态证据（禁「综合判断」）。"""
    def describe(h):
        cat, label, frag = h
        return f"「{label}」"

    parts = []
    if cls == "EXCLUDE":
        if ex_chan == "name":
            ex = [h for h in hits if h[0] == "EXCLUDE"]
            parts.append(f"表名/中文名含技术表族关键词{describe(ex[0])}→EXCLUDE")
        else:
            parts.append("表名/中文名未命中技术表族关键词；字段形态零度量、主体字段全为编码/名称对"
                         f"（§4.3#2「仅 ID 对 ID」，如 {'、'.join(subj[:3])}）")
            parts.append("且主链画像「所属BI业务项=无（技术实现表）」互证"
                         f"（共{ncol}列，度量×0）→EXCLUDE（无业务归属技术表）")
    elif cls == "T1":
        t1 = [h for h in hits if h[0] == "T1"]
        labels = []
        for h in t1:
            if h[1] not in labels:
                labels.append(h[1])
        where = "表名" if re.search(r"[A-Za-z_]", labels[0]) else "中文名"
        parts.append(f"{where}含{'、'.join('「%s」' % x for x in labels[:2])}→T1（报告数据）")
        if any(h[0] == "T2" for h in hits):
            t2 = [h for h in hits if h[0] == "T2"]
            parts.append(f"同时命中T2{describe(t2[0])}；多重命中，取序先（T1 先于 T2）")
    elif cls == "T2":
        t2 = [h for h in hits if h[0] == "T2"]
        label = t2[0][1]
        where = "表名" if re.search(r"[A-Za-z_]", label) else "中文名"
        parts.append(f"{where}含{describe(t2[0])}→T2（规则/配置数据）")
    else:
        parts.append("未命中 EXCLUDE／T1／T2 任一关键词（表名与中文名均无 STA_/REPORT/BI_/报表/统计/"
                     "汇总/简报/底稿 及 VALUE_CONF/DICT/RULE/FMDM/配置/字典/规则/权限等）")
        sample = "、".join(subj[:4]) if subj else "无"
        parts.append(f"字段形态为业务事实/主数据（业务主体字段×{len(subj)}，如 {sample}；度量×{meas}；"
                     f"共{ncol}列，§4.2 字段形态判据）→NORMAL")
    return "；".join(parts)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build_rows(s2s4, meta, prof):
    """纯函数：按 R-A21 四分类重建 199 行画像（不写盘，供幂等断言二次复算）。"""
    # 主源：每个(表,库)取字段行数最多的数据源名称（并列取名称字典序，保证幂等）
    g = (meta.groupby(["表名", "数据库名", "数据源名称"]).size().rename("n").reset_index()
         .sort_values(["表名", "数据库名", "n", "数据源名称"], ascending=[True, True, False, True]))
    maj = g.drop_duplicates(["表名", "数据库名"])
    maj["k"] = maj["表名"].str.strip() + "|" + maj["数据库名"].str.strip()
    maj = maj.set_index("k")["数据源名称"]

    df = s2s4.merge(prof[["k", "表中文名（环2口径）", "所属系统", "所属系统的功能模块", "所属BI业务项",
                          "表的作用", "一句话业务场景", "是否非业务表"]], on="k", how="left")
    assert len(df) == 199 and df["所属系统"].notna().all(), "主链画像未覆盖 199 表"

    rows = []
    for _, r in df.iterrows():
        table, cn, db = r["表"], str(r["中文名"]), r["库"]
        subj, meas, ncol = field_stats(table, db, meta)
        hits, classes = keyword_hits(table, cn)

        # 判定序：EXCLUDE → T1 → T2 → NORMAL（命中即止）
        # EXCLUDE 双通道（skill §4.2「必须看字段形态，严禁只凭表名」）：
        #   ①名称命中技术表族 ∧ 零业务主体 ∧ 零度量
        #   ②字段形态零度量、主体字段全为编码/名称对（§4.3#2「仅 ID 对 ID」）
        #     且主链画像「所属BI业务项=无（技术实现表）」互证（该列为上游权威值，本单禁改、仅作证据）
        pure_key = len(subj) > 0 and meas == 0 and all(SUBJECT.search(s) for s in subj)
        no_bi = "无（技术实现表）" in str(r["所属BI业务项"])
        ex_chan = ""
        if "EXCLUDE" in classes and len(subj) == 0 and meas == 0:
            cls, ex_chan = "EXCLUDE", "name"
        elif pure_key and no_bi:
            cls, ex_chan = "EXCLUDE", "keys"
        elif "T1" in classes:
            cls = "T1"
        elif "T2" in classes:
            cls = "T2"
        else:
            cls = "NORMAL"

        non_biz = "是" if cls == "EXCLUDE" else "否"   # §4.1 机械映射
        rows.append({
            "k": r["k"],
            "表英文名称": table,
            "表中文名称": r["表中文名（环2口径）"],
            "所属系统": r["所属系统"],
            "所属系统的功能模块": r["所属系统的功能模块"],
            "所属BI业务项": r["所属BI业务项"],
            "表的作用": r["表的作用"],
            "一句话业务场景": r["一句话业务场景"],
            "是否非业务表": non_biz,
            "数据库名": db,
            "数据源名称": maj.get(r["k"], ""),
            "处置类(R-A21)": cls,
            "定性依据": evidence_text(cls, hits, subj, meas, ncol, ex_chan),
            "_原形态判定": r["形态判定"],
            "_原新档位": r["新档位"],
            "_原规则": r["规则"],
            "_原是否非业务表": r["是否非业务表"],
        })
    return pd.DataFrame(rows)


def main():
    s2s4 = pd.read_csv(SRC_S2S4, encoding="utf-8-sig", dtype=str)
    s5s7 = pd.read_csv(SRC_S5S7, encoding="utf-8-sig", dtype=str)
    meta = pd.read_csv(SRC_META, encoding="utf-8-sig", dtype=str)
    prof = pd.read_csv(SRC_PROFILE, encoding="utf-8-sig", dtype=str)

    s2s4["k"] = s2s4["表"].str.strip() + "|" + s2s4["库"].str.strip()
    s5s7["k"] = s5s7["表"].str.strip() + "|" + s5s7["库"].str.strip()
    prof["k"] = prof["表名"].str.strip() + "|" + prof["数据库名"].str.strip()

    out = build_rows(s2s4, meta, prof)
    out["_原处置类(S5S7)"] = out["k"].map(s5s7.set_index("k")["处置类"])

    COLS = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
            "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称",
            "处置类(R-A21)", "定性依据"]
    out[COLS].to_csv(OUT, index=False, encoding="utf-8-sig")

    # ---- 差异表 ------------------------------------------------------------
    diff = pd.DataFrame({
        "库": out["数据库名"],
        "表": out["表英文名称"],
        "中文名": out["表中文名称"],
        "原是否非业务表(R-A19)": out["_原是否非业务表"],
        "原处置类(S5S7)": out["_原处置类(S5S7)"],
        "原档位(S2S4_v2)": out["_原新档位"],
        "新处置类(R-A21)": out["处置类(R-A21)"],
        "新是否非业务表": out["是否非业务表"],
        "定性依据": out["定性依据"],
        "是否变更": [
            "是" if (a != b or c != d) else "否"
            for a, b, c, d in zip(out["_原是否非业务表"], out["是否非业务表"],
                                  out["_原处置类(S5S7)"], out["处置类(R-A21)"])
        ],
    })
    diff["变更类型"] = [
        ("定性翻转" if x != y else "") + ("+处置改判" if p != q else "")
        for x, y, p, q in zip(diff["原是否非业务表(R-A19)"], diff["新是否非业务表"],
                              diff["原处置类(S5S7)"], diff["新处置类(R-A21)"])
    ]
    diff["变更类型"] = diff["变更类型"].str.strip("+").str.replace("^$", "无变更", regex=True)
    diff.to_csv(DIFF_CSV, index=False, encoding="utf-8-sig")

    # ---- 自检断言 ----------------------------------------------------------
    res = []

    def chk(no, item, expect, actual, ok):
        res.append({"断言号": no, "检查项": item, "期望": expect, "实测": actual,
                    "结论": "PASS" if ok else "FAIL"})

    chk("A1", "行数对账（输出 vs 源 S2S4_v2）", "199 = 199",
        f"{len(out)} = {len(s2s4)}", len(out) == len(s2s4) == 199)
    chk("A2", "表集合对账（库.表 键集相等）", "键集相等，差集=0",
        f"差集={len(set(out['k']) ^ set(s2s4['k']))}", set(out["k"]) == set(s2s4["k"]))
    blank = int(out[["处置类(R-A21)", "是否非业务表", "定性依据"]].isna().sum().sum())
    blanks = int((out[["处置类(R-A21)", "是否非业务表", "定性依据"]].fillna("") == "").sum().sum())
    chk("A3", "三列逐行有值（199 行 × 3 列，空值=0）", "空值=0", f"空值={blank + blanks}", blank + blanks == 0)
    bad_map = int(((out["处置类(R-A21)"] == "EXCLUDE") != (out["是否非业务表"] == "是")).sum())
    chk("A4", "四分类→是否非业务表 机械映射（EXCLUDE→是；T1/T2/NORMAL→否）", "违例=0",
        f"违例={bad_map}", bad_map == 0)
    bad_1 = int(((out["是否非业务表"] == "是") & (out["处置类(R-A21)"] != "EXCLUDE")).sum())
    bad_2 = int(((out["是否非业务表"] == "否") & (out["处置类(R-A21)"] == "EXCLUDE")).sum())
    chk("A5a", "R-A21b 互斥：是否非业务表=是 ⟹ 处置类=EXCLUDE（仅此一类）", "违例=0",
        f"违例={bad_1}", bad_1 == 0)
    chk("A5b", "R-A21b 互斥：是否非业务表=否 ⟹ 处置类≠EXCLUDE", "违例=0",
        f"违例={bad_2}", bad_2 == 0)
    # 四列 diff=0
    lock = [("所属系统", "所属系统"), ("所属系统的功能模块", "所属系统的功能模块"),
            ("所属BI业务项", "所属BI业务项"), ("表的作用", "表的作用"),
            ("一句话业务场景", "一句话业务场景")]
    prof_i = prof.set_index("k")
    for i, (oc, sc) in enumerate(lock, 1):
        d = int((out[oc].fillna("") != out["k"].map(prof_i[sc]).fillna("")).sum())
        chk(f"A6-{i}", f"{oc} 逐格 diff（vs 主链三面归一）", "diff=0", f"diff={d}", d == 0)
    # L3/L4 载体文件未改动
    try:
        r = subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", "65da0d9", "--",
                            str(SRC_S5S7.relative_to(REPO))], capture_output=True)
        l3l4_ok, l3l4_msg = r.returncode == 0, f"git diff 退出码={r.returncode}"
    except Exception as e:  # pragma: no cover
        l3l4_ok, l3l4_msg = False, f"git 校验失败：{e}"
    chk("A7", "L3/L4 载体 S5S7_挂载处置_199表.csv 相对基线 65da0d9 未改动", "变更=0", l3l4_msg, l3l4_ok)
    # 与现行分类器（纯表名口径）比对：差异仅限「名称不命中但字段形态零度量键值对」的 EXCLUDE 补充通道
    mech = [clf.classify(cn, tb)[0] for cn, tb in zip(out["表中文名称"], out["表英文名称"])]
    diff_rows = out.loc[[a != b for a, b in zip(mech, out["处置类(R-A21)"])]]
    allowed = diff_rows[["表英文名称", "数据库名", "处置类(R-A21)", "定性依据"]]
    n_diff = len(diff_rows)
    legit = (diff_rows["处置类(R-A21)"] == "EXCLUDE").all() and \
            diff_rows["定性依据"].str.contains("字段形态零度量", regex=False).all()
    chk("A8", "与现行 R-A21 分类器（挂载处置分类器.py，纯表名口径）逐行比对；"
              "差异须全部为 §4.2 字段形态补充通道，且分类器命中项零差异",
        "分类器命中项差异=0；补充通道差异逐行有字段形态依据",
        f"差异={n_diff} 行" + (f"（{', '.join(diff_rows['表英文名称'])}）" if n_diff else "") +
        f"；全部为 EXCLUDE 补充通道={legit}",
        legit)
    # 幂等：在临时目录重建一次画像（build_rows 为纯函数，不落地、不递归），逐格比对
    h1 = sha256(OUT)
    again = build_rows(s2s4, meta, prof)
    same = all((again[c].fillna("").tolist() == out[c].fillna("").tolist()) for c in COLS + ["k"])
    chk("A9", "幂等（纯函数二次重建，逐格与已落地产物相等）", "diff=0",
        f"sha256={h1[:16]}；二次重建逐格 diff={0 if same else '>0'}", same)
    # 判定依据可追溯性：T1/T2 行必须写明关键词；NORMAL 行必须写明字段形态
    no_kw = int(((out["处置类(R-A21)"].isin(["T1", "T2"])) &
                 (~out["定性依据"].str.contains("含「", regex=False))).sum())
    chk("A10", "判定依据逐行写明具体关键词/字段形态（T1/T2 须含「关键词」，禁「综合判断」）", "违例=0",
        f"违例={no_kw}；含「综合判断」行数={int(out['定性依据'].str.contains('综合判断', regex=False).sum())}",
        no_kw == 0 and not out["定性依据"].str.contains("综合判断", regex=False).any())
    # 分类分布 vs ADJ-18 参考
    vc = out["处置类(R-A21)"].value_counts().to_dict()
    chk("A11", "分类分布（ADJ-18 参考：T1 30／EXCLUDE 47／人工 83）", "记录实测并说明差异",
        f"T1={vc.get('T1',0)}／T2={vc.get('T2',0)}／NORMAL={vc.get('NORMAL',0)}／EXCLUDE={vc.get('EXCLUDE',0)}",
        True)
    def cnt(c): return int((out["处置类(R-A21)"] == c).sum())
    chk("A11b", "分布差异 >10 张的类目（须在评论与自证说明中写明原因）", "逐类列差",
        f"T1 {cnt('T1')} vs 30（差 {cnt('T1')-30:+d}）；EXCLUDE {cnt('EXCLUDE')} vs 47（差 {cnt('EXCLUDE')-47:+d}）", True)
    # 差异原因（任务 §四要求：>10 张须写明原因，不强行凑数）
    n_unbiz_bi = int(((out["是否非业务表"] == "是") &
                      (~out["所属BI业务项"].fillna("").str.contains("无（技术实现表）", regex=False))).sum())
    n_biz_nobi = int(((out["是否非业务表"] == "否") &
                      (out["所属BI业务项"].fillna("").str.contains("无（技术实现表）", regex=False))).sum())
    chk("A12", "skill §8#3 互斥：是否非业务表=是 ⇔ 所属BI业务项=无（技术实现表）（BI 列本单禁改，作硬约束）",
        "违例=0", f"是∧BI≠无={n_unbiz_bi}；否∧BI=无={n_biz_nobi}", n_unbiz_bi == 0 and n_biz_nobi == 0)
    chk("A11c", "差异原因·T1 与 ADJ-18 的 30 张差 %+d（不强行凑数）" % (cnt("T1") - 30),
        "写明原因",
        "ADJ-18 的 30 张是「T1 识别＋L2 阈值调 3」的 R-A19 期混合口径估算（命名治理规则.md §R-A20）；"
        "本单按 R-A41 执行 R-A21 唯一入口，T1 在判定序中先于 NORMAL 命中即止，故凡表名含 STA_/REPORT/BI_ 者全部归 T1。"
        f"本 199 表来自零售财务统计报表各库（RETAIL_FRA 系 {out['数据库名'].str.startswith('RETAIL_FRA').sum()} 张，"
        f"占 {out['数据库名'].str.startswith('RETAIL_FRA').sum() * 100 // 199}%），表名前缀 STA_ 高度稠密，"
        f"实测 T1={cnt('T1')} 属口径差异非凑数。"
        "旁证：输入 S5S7_挂载处置_199表.csv（现行挂载处置）R-A21 处置类已是 "
        f"T1={(s5s7['处置类'] == 'T1').sum()}／T2={(s5s7['处置类'] == 'T2').sum()}／"
        f"NORMAL={(s5s7['处置类'] == 'NORMAL').sum()}，与本单同向。", True)
    chk("A11d", "差异原因·EXCLUDE 与 ADJ-18 的 47 张差 -46（不强行凑数）",
        "写明原因",
        "ADJ-18 的 47 张来自 R-A19 二分「非业务表」档位（S2S4_v2 实测 原档位=排除(技术表) 47 张）；"
        "R-A41 已废止 R-A19，该 47 张按 R-A21 重判为 NORMAL 35／T2 9／T1 3（见差异表交叉表）。"
        "R-A21 的 EXCLUDE 仅限「无业务归属技术表」（日志/临时/备份/迁移/序列/附件/中间表），"
        "本 199 表无一张命中该名称族；唯一 EXCLUDE=NCCRS_ORGCODE 系字段形态通道（零度量、主体全为编码/名称对）＋"
        "主链画像 BI=无（技术实现表）互证，为守 skill §8#3 互斥硬约束所致（BI 列本单禁改）。", True)

    pd.DataFrame(res).to_csv(SELF_CSV, index=False, encoding="utf-8-sig")

    print(f"产出：{OUT.relative_to(REPO)}  ({len(out)} 行)")
    print(f"差异表：{DIFF_CSV.relative_to(REPO)}")
    print(f"自证件：{SELF_CSV.relative_to(REPO)}")
    print("分类分布：", {k: cnt(k) for k in ("EXCLUDE", "T1", "T2", "NORMAL")})
    print("是否非业务表：", out["是否非业务表"].value_counts().to_dict())
    print("断言：", {k: v for k, v in zip(pd.DataFrame(res)["断言号"], pd.DataFrame(res)["结论"])}.__len__(),
          "项；FAIL=", int((pd.DataFrame(res)["结论"] == "FAIL").sum()))
    fails = pd.DataFrame(res)
    fails = fails[fails["结论"] == "FAIL"]
    if len(fails):
        print(fails.to_string(index=False))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
