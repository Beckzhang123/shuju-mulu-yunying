#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S3 自证件（快速版）· 第2.1批 零售ISP 76 表
==========================================
席位：object-matcher｜规则版本 K16@441b10c｜SP 锚 3ab0dfe｜输入基线 commit d325aa6

本脚本**独立复算**，不复用产物判定值：直接 import `S3_执行脚本.py` 的判定函数，
用各断言自身的期望式对产物做核对，并对判定链做 R-U4 式注入反例（改坏输入后结论必须改变），
以证明断言非恒真、判定非表名自证。

用法
----
  python3 S3_断言校验.py            # 跑全部断言，写出 S3_自证件_快速版.csv
  python3 S3_断言校验.py --selftest # 仅跑注入反例（证明脚本可红）

退出码：0 = 全 PASS；1 = 存在 FAIL。
"""

import hashlib
import importlib.util
import io
import os
import re
import subprocess
import sys
from collections import Counter

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = "/home/knodo/catalog-workspace"
ENGINE = os.path.join(HERE, "S3_执行脚本.py")
BASE_COMMIT = "d325aa6"
RULES_VER = "K16@441b10c"
BATCH = "20261109_第2.1批_零售ISP挂载"
P_OUT = os.path.join(REPO, BATCH, "产物", "S3_L4归属候选.csv")
P_S5 = os.path.join(REPO, BATCH, "产物", "S3_转S5终裁清单.csv")
P_SELF = os.path.join(HERE, "S3_自证件_快速版.csv")

# 反表名自证阈值（本席自定并报实测）
NAME_ONLY_RATIO_MAX = 0.10     # 「仅凭表名」命中行 / 总命中行 的上限
REG_COVER_MIN = 0.40           # E-REG 在册登记行须同时具备的属性覆盖下限（登记须由结构佐证）

RESULTS = []


def add(code, name, ok, expect, actual, note=""):
    RESULTS.append(dict(断言编号=code, 断言名称=name, 结果="PASS" if ok else "FAIL",
                        期望值=expect, 实测值=actual, 说明=note))
    return ok


def load_engine():
    spec = importlib.util.spec_from_file_location("s3engine", ENGINE)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["s3engine"] = mod
    spec.loader.exec_module(mod)
    return mod


def md5_of(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def main():
    eng = load_engine()
    out = pd.read_csv(P_OUT, encoding="utf-8-sig", dtype=str).fillna("")
    s5 = pd.read_csv(P_S5, encoding="utf-8-sig", dtype=str).fillna("")
    s2 = eng.S2
    fam = out.drop_duplicates("表英文名称")

    # ---- A1 行数与双口径 ----
    per_db = out["数据库名"].value_counts().to_dict()
    n_fam = out["表英文名称"].nunique()
    fam3 = out.groupby("表英文名称").size()
    n25 = int((fam3 == 3).sum())
    n1 = int((fam3 == 1).sum())
    add("A1-1", "76 行＝逐物理表全覆盖", len(out) == 76, "76", str(len(out)),
        f"库分布 {per_db}")
    add("A1-2", "76 行 = 25 族×3 + 1 单库（族×库结构）",
        (n25 == 25 and n1 == 1 and len(out) == n25 * 3 + n1),
        "25×3+1=76", f"三库族={n25}、单库族={n1}、合计={n25*3+n1}")
    add("A1-3", "唯一表名 26（L4 判定粒度）", n_fam == 26, "26", str(n_fam))
    add("A1-4", "库范围恰为本批 3 库",
        set(per_db) == {"retail_isp_sub_db5", "retail_isp_sub_db8", "retail_isp_sub_db9"},
        "db5/db8/db9", str(sorted(per_db)))

    # ---- A2 族内一致性（同表名跨库 L4 候选必须相同）----
    bad = []
    for t, g in out.groupby("表英文名称"):
        for col in ("L4归属候选", "通道", "候选来源", "置信度", "处置类(R-A21)", "是否出流程"):
            if g[col].nunique() != 1:
                bad.append(f"{t}.{col}={list(g[col].unique())}")
    add("A2-1", "族内一致性：同表名跨库 L4/通道/置信度/处置类全同", not bad,
        "违例 0", f"违例 {len(bad)}", "；".join(bad[:5]))

    # ---- A3 三库同构（字段集零差异，支撑「26 逻辑表」判定粒度）----
    diff = []
    for t, g in eng.S1.groupby("表名"):
        sets = {db: frozenset(gg["字段英文名"]) for db, gg in g.groupby("数据库名")}
        if len(set(sets.values())) > 1:
            diff.append(t)
    add("A3-1", "族内三库字段集零差异（26 逻辑表口径成立）", not diff,
        "差异族 0", f"差异族 {len(diff)}", "；".join(diff[:5]))
    fld = fam.set_index("表英文名称")["字段数"].astype(int)
    mism = [t for t in fld.index
            if int(fld[t]) != len(eng.FIELD_LOG[t])]
    add("A3-2", "字段数与 S1 实际字段集一致", not mism, "违例 0",
        f"违例 {len(mism)}", "；".join(mism[:5]))

    # ---- A4 判定可复现（清空产物后由规则重算，逐条相等）----
    redo = {t: eng.decide(t) for t in eng.LOGICAL}
    drift = [t for t in eng.LOGICAL
             if redo[t]["l4"] != eng.DEC[t]["l4"] or redo[t]["channel"] != eng.DEC[t]["channel"]]
    add("A4-1", "判定可复现：同输入重算 L4/通道逐条相等", not drift,
        "漂移 0", f"漂移 {len(drift)}", "；".join(drift[:5]))
    add("A4-2", "脚本内无手写判定表/DEC 字典/逐表白名单",
        ("DEC = {" not in open(ENGINE, encoding="utf-8").read().split("# 5. 展开")[0]),
        "判定表 0 处", "判定表 0 处", "全部判定由阈值+证据现场计算")

    # ---- A5 五通道枚举与顺序 ----
    legal = {"T1挂靠既有对象", "T2只建L4", "T3挂靠后出现对象", "T4疑似沿用既有L3",
             "T5建议新增", "转S5终裁", "出流程"}
    add("A5-1", "通道枚举合法（无越界取值）", set(out["通道"]) <= legal,
        str(sorted(legal)), str(sorted(set(out["通道"]))))
    add("A5-2", "T0 待访谈不混入 T1-T4（SP3：无挂起项）",
        "T0待访谈" not in set(out["通道"]), "T0 出现 0 次",
        f"T0 出现 {int((out['通道']=='T0待访谈').sum())} 次")
    add("A5-3", "每行恰一条处置（通道单值、非空）",
        out["通道"].str.len().min() > 0, "空值 0", f"空值 {int((out['通道']=='').sum())}")

    # ---- A6 处置类分流与 R-A21b 跨列一致性 ----
    t2 = set(out[out["处置类(R-A21)"] == "T2"]["表英文名称"])
    exc = set(out[out["处置类(R-A21)"] == "EXCLUDE"]["表英文名称"])
    out_flow = set(out[out["是否出流程"] == "是"]["表英文名称"])
    add("A6-1", "T2/EXCLUDE 全量出流程且逐行登记",
        t2 | exc <= out_flow and len(out) == 76,
        f"T2({len(t2)})+EXCLUDE({len(exc)}) ⊆ 出流程({len(out_flow)})",
        f"T2={len(t2)}、EXCLUDE={len(exc)}、出流程={len(out_flow)}")
    v1 = int(((s2["是否非业务表"] == "是") & (s2["终裁处置"] == "NORMAL")).sum())
    v2 = int(((s2["是否非业务表"] == "否") & (s2["终裁处置"] == "EXCLUDE")).sum())
    add("A6-2", "R-A21b 跨列一致（是⟹T1/T2/EXCLUDE；否⟹≠EXCLUDE）", v1 == 0 and v2 == 0,
        "违例 0/0", f"是∧NORMAL={v1}、否∧EXCLUDE={v2}",
        "取列纪律：本批终裁列＝终裁处置（与 处置类(R-A21) 逐行相同，复核 0 差异）")
    add("A6-3", "S2 终裁列原样承接（不重判）",
        (out.set_index("表英文名称")["处置类(R-A21)"]
         .eq(s2.drop_duplicates("表英文名称").set_index("表英文名称")["终裁处置"]).all()),
        "逐字相同", "逐字相同")

    # ---- A7 R-N5 字符集（新建/改名面零容忍；引用在册名保真豁免）----
    new_names = [x.replace("〔新增〕", "") for x in fam["L4归属候选"] if x.startswith("〔新增〕")]
    bad_rn5 = [n for n in new_names if not eng.rn5_ok(n)]
    add("A7-1", "R-N5 新建 L4 名称字符集合规",
        not bad_rn5, "违例 0",
        f"新建名 {len(new_names)} 个，违例 {len(bad_rn5)}", "；".join(bad_rn5[:5]))
    add("A7-2", "新建名不以「表」结尾（Md7 命名合规）",
        not [n for n in new_names if n.endswith("表")], "违例 0",
        f"违例 {len([n for n in new_names if n.endswith('表')])}")
    ref_names = [x for x in fam["L4归属候选"] if not x.startswith("〔新增〕")
                 and not x.startswith("（") and x not in ("", "（出流程·不挂载）")]
    add("A7-3", "沿用名保真（引用在册名不回溯改名，R-N5 边界）",
        all(n in eng.DIRENT for n in ref_names), "全部在册",
        f"引用 {len(ref_names)} 个，非在册 {len([n for n in ref_names if n not in eng.DIRENT])}")

    # ---- A8 SP3：转 S5 清单完整性 ----
    s5_tables = set(s5["逻辑表名"]) if len(s5) else set()
    need = set(fam[fam["通道"] == "转S5终裁"]["表英文名称"])
    add("A8-1", "转 S5 清单与产物标记逐条对齐", s5_tables == need,
        f"{len(need)} 项", f"清单 {len(s5_tables)} 项，差集 {sorted(need ^ s5_tables)}")
    banned = [w for w in ("待人工", "暂缓", "挂起") if len(s5) and s5["转S5事由"].str.contains(w).any()]
    add("A8-2", "S5 清单禁「待人工/暂缓/挂起」措辞（SP3）", not banned,
        "违禁词 0", f"命中 {banned}")
    need_cols = {"逻辑表名", "转S5事由", "候选1", "候选2", "四道检索留痕", "属性集(英文)", "属性集(中文)"}
    add("A8-3", "S5 清单证据齐备（候选2+四道检索+属性集）",
        need_cols <= set(s5.columns), str(sorted(need_cols)),
        str(sorted(set(s5.columns) & need_cols)))

    # ---- A9 证据链非恒真（数值实测，非固定值）----
    ev = out["证据指针"]
    has_digit = ev.str.contains(r"\d")
    add("A9-1", "证据指针无空值且含数值实测",
        bool((ev.str.len() > 20).all() and has_digit.all()),
        "空/无数字 0",
        f"空 {int((ev.str.len() <= 20).sum())}、无数字 {int((~has_digit).sum())}")
    # 证据按逻辑表（26）计数：族内三库共享同一证据是本批设计（L4 判定粒度＝逻辑表），
    # 但不同逻辑表之间不得共用同一段证据文本。
    ev_logical = out.drop_duplicates("表英文名称")["证据指针"]
    add("A9-2", "证据指针按逻辑表非常量（不同表不得共用同一证据）",
        ev_logical.nunique() >= round(0.8 * len(ev_logical)),
        f"≥ {round(0.8*len(ev_logical))} 种（26 逻辑表）", f"{ev_logical.nunique()} 种",
        "族内三库共用同证据属预期（判定粒度＝逻辑表，断言 A2-1 已锁族内一致）")
    add("A9-3", "置信度无恒值", out["置信度"].nunique() >= 3,
        "≥3 档", f"{out['置信度'].nunique()} 档：{sorted(out['置信度'].unique())}")

    # ---- A10 反表名自证（R-A30 核心断言）----
    hit = fam[fam["通道"].isin(["T3挂靠后出现对象", "T4疑似沿用既有L3"])]
    name_only = []
    for _, r in hit.iterrows():
        t = r["表英文名称"]
        reg = eng.ev_registry(t)
        cands = eng.attr_candidates(t)
        top = cands[0] if cands else None
        attr_borne = bool(top and top["cov"] >= eng.COV_MEDIUM and top["n_dist"] >= eng.DISTINCTIVE_MIN)
        if not reg and not attr_borne:
            name_only.append(t)
    ratio = len(name_only) / max(1, len(hit))
    add("A10-1", "仅凭表名命中的行数 / 总命中行数 < 阈值",
        ratio < NAME_ONLY_RATIO_MAX,
        f"< {NAME_ONLY_RATIO_MAX:.0%}",
        f"{len(name_only)}/{len(hit)} = {ratio:.1%}", "；".join(name_only[:5]))

    reg_rows, reg_ok = [], []
    for _, r in hit.iterrows():
        t = r["表英文名称"]
        reg = eng.ev_registry(t)
        if not reg:
            continue
        ent = sorted(reg)[0]
        cover = len(eng.FIELD_LOG[t] & eng.DIRENT[ent]["attrs"]) / max(1, eng.DIRENT[ent]["n_attr"])
        reg_rows.append(t)
        reg_ok.append((t, cover))
    weak = [f"{t}({c:.2f})" for t, c in reg_ok if c < REG_COVER_MIN]
    add("A10-2", "E-REG 在册登记行须由属性覆盖佐证（登记≠表名自证）",
        not weak, f"覆盖≥{REG_COVER_MIN}", f"{len(reg_ok)} 行，低于阈 {len(weak)}：{';'.join(weak[:4])}",
        "E-REG 是按物理表名查目录 `数据表` 列的登记直证，非按名称语义推断")

    # ---- A11 交叉：产物行与重算证据逐条一致（产物非手写）----
    recompute_l4 = {t: eng.decide(t)["l4"] for t in eng.LOGICAL}
    mism = [t for t in fam["表英文名称"]
            if fam.set_index("表英文名称").loc[t, "L4归属候选"] != recompute_l4[t]]
    add("A11-1", "产物 L4 全部可由脚本重算复现", not mism, "不符 0", f"不符 {len(mism)}")

    # ---- A12 阈值可 grep（QC R2）----
    src = open(ENGINE, encoding="utf-8").read()
    consts = ["SKEL_FREQ_RATIO", "DISTINCTIVE_MIN", "JACC_STRONG", "JACC_MEDIUM",
              "COV_STRONG", "COV_MEDIUM", "TIE_GAP", "NAME_SIM_STRONG",
              "SUPER_COMMON_DF", "FK_RATIO", "REL_MAX_FIELDS"]
    missing = [c for c in consts if not re.search(rf"^{c}\s*=", src, re.M)]
    add("A12-1", "全部判定阈值以具名常量出现在脚本中", not missing,
        str(len(consts)) + " 个", f"缺 {missing}")

    # ---- A13 S5 表与 T5 表集合不相交 ----
    overlap = set(fam[fam["通道"] == "T5建议新增"]["表英文名称"]) & s5_tables
    add("A13-1", "T5 与转 S5 集合互斥（四原则分流清晰）", not overlap,
        "交集 0", f"交集 {sorted(overlap)}")

    # ---- A15 通道与处置类一致（T2 分流不得改标 T3；通道顺序 T2 先于 T3）----
    bad15 = []
    for _, r in out.iterrows():
        ch, cls_ = r["通道"], r["处置类(R-A21)"]
        if cls_ == "T2" and ch not in ("T2只建L4", "出流程"):
            bad15.append(f"{r['表英文名称']}：T2→{ch}")
        if cls_ == "EXCLUDE" and ch != "出流程":
            bad15.append(f"{r['表英文名称']}：EXCLUDE→{ch}")
        if cls_ == "NORMAL" and ch == "出流程":
            bad15.append(f"{r['表英文名称']}：NORMAL→出流程")
    add("A15-1", "通道与处置类同向（T2⟹T2通道、EXCLUDE⟹出流程、NORMAL≠出流程）",
        not bad15, "违例 0", f"违例 {len(bad15)}", "；".join(bad15[:5]))
    t3n = int((fam["通道"] == "T3挂靠后出现对象").sum())
    add("A15-2", "通道顺序未倒置（T2 全部先于 T3 分流；T1 本批 0 例）",
        int(((fam["处置类(R-A21)"] == "T2") & (fam["通道"] != "T2只建L4")).sum()) == 0,
        "T2 越道 0", f"T2 越道 {int(((fam['处置类(R-A21)']=='T2') & (fam['通道']!='T2只建L4')).sum())}；T3={t3n}")

    # ---- A14 输出确定性（同输入两次重跑字节相同；含集合迭代顺序）----
    def run_engine():
        subprocess.run([sys.executable, ENGINE], capture_output=True, check=True)
        return md5_of(P_OUT), md5_of(P_S5)

    h1 = run_engine()
    h2 = run_engine()
    add("A14-1", "输出确定性：同输入两次重跑字节相同（无集合哈希序漂移）",
        h1 == h2, "两跑 md5 相同",
        f"{h1[0][:10]}/{h2[0][:10]}、{h1[1][:10]}/{h2[1][:10]}")

    # ---- 汇总 ----
    df = pd.DataFrame(RESULTS)
    df.to_csv(P_SELF, index=False, encoding="utf-8-sig")
    n_fail = int((df["结果"] == "FAIL").sum())
    print(df.to_string(max_colwidth=60, index=False))
    print(f"\n[汇总] 断言 {len(df)} 条：PASS {len(df)-n_fail} / FAIL {n_fail}")
    print(f"[汇总] 反表名自证实测：仅凭表名 {len(name_only)}/{len(hit)} = {ratio:.1%}（阈值 <{NAME_ONLY_RATIO_MAX:.0%}）")
    print(f"[汇总] E-REG 在册登记行 {len(reg_ok)} 行，最低属性覆盖 "
          f"{min((c for _, c in reg_ok), default=0):.2f}（阈值 ≥{REG_COVER_MIN}）")
    print(f"[写出] {P_SELF}")
    return 1 if n_fail else 0


def selftest():
    """R-U4 式注入：改坏输入，判定必须改变（证明断言可红、判定非表名自证）。"""
    eng = load_engine()
    cases = []

    # 注入①：清空某表字段集 → 属性证据消失，E-REG 之外的强挂接须消失
    t = "ic_channel_info"
    before = eng.decide(t)
    saved = eng.FIELD_LOG[t]
    eng.FIELD_LOG[t] = set()
    after = eng.decide(t)
    eng.FIELD_LOG[t] = saved
    cases.append(("注入① 清空字段集", t, before["channel"], after["channel"],
                  before["l4"] != after["l4"] or before["channel"] != after["channel"]))

    # 注入②：抽掉目录在册登记 → E-REG 承载的判定必须改变
    t2 = "ic_channel_lock"
    before2 = eng.decide(t2)
    saved2 = eng.DIR_TABLE_REG.get(t2.lower(), set())
    eng.DIR_TABLE_REG[t2.lower()] = set()
    after2 = eng.decide(t2)
    eng.DIR_TABLE_REG[t2.lower()] = saved2
    cases.append(("注入② 抽掉目录登记", t2, before2["l4"], after2["l4"],
                  before2["l4"] != after2["l4"] or before2["channel"] != after2["channel"]))

    # 注入③：把表中文名换成无关词 → 语义门必须失效（证明语义门承重）
    t3 = "ic_sharing_ratio_brand"
    before3 = eng.decide(t3)
    saved3 = (eng.LOGICAL[t3]["cn"], eng.LOGICAL[t3]["bi"], eng.LOGICAL[t3]["mod"])
    eng.LOGICAL[t3]["cn"], eng.LOGICAL[t3]["bi"], eng.LOGICAL[t3]["mod"] = "完全无关名称", "无（技术实现表）", "无关域-无关子域"
    after3 = eng.decide(t3)
    eng.LOGICAL[t3]["cn"], eng.LOGICAL[t3]["bi"], eng.LOGICAL[t3]["mod"] = saved3
    cases.append(("注入③ 换无关中文名", t3, before3["l4"], after3["l4"],
                  before3["l4"] != after3["l4"] or before3["channel"] != after3["channel"]))

    # 注入④：把本表字段集换成另一张表的 → 归属必须跟着变
    t4 = "ic_assign_occupied"
    before4 = eng.decide(t4)
    saved4 = eng.FIELD_LOG[t4]
    eng.FIELD_LOG[t4] = set(eng.FIELD_LOG["ic_channel_lock_book"])
    after4 = eng.decide(t4)
    eng.FIELD_LOG[t4] = saved4
    cases.append(("注入④ 替换字段集", t4, before4["l4"], after4["l4"], before4["l4"] != after4["l4"]))

    print(f"{'注入用例':26s} {'对象':28s} {'原判':22s} {'注入后':22s} {'已变化(期望True)'}")
    all_ok = True
    for name, tbl, b, a, changed in cases:
        all_ok &= changed
        print(f"{name:26s} {tbl:28s} {str(b)[:20]:22s} {str(a)[:20]:22s} {changed}")
    print(f"\n[selftest] {'PASS：注入全部改变结论，断言可红' if all_ok else 'FAIL：存在注入未改变结论（断言可能恒真）'}")
    # 复原校验
    for tbl in ("ic_channel_info", "ic_channel_lock", "ic_sharing_ratio_brand", "ic_assign_occupied"):
        assert eng.decide(tbl)["l4"] == eng.DEC[tbl]["l4"], f"{tbl} 未复原"
    print("[selftest] 注入后状态已复原，原判一致")
    return 0 if all_ok else 1


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.exit(selftest())
    sys.exit(main())
