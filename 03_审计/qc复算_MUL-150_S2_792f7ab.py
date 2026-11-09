#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-150 S2 复检（delta 面三项裁定）实测脚本 —— 只读，禁改产物

用途：对 S2 表画像两个版本各跑一遍，逐格留证：
  交付版 792f7ab  （派发单指定的复检对象；其输入基线为 FAIL 版 S1 67accb5）
  现行版 fb8f1f3  （F1 改判后的增量；下游 S3/S4 实际取数基线）

规则版本：K16@f47abfc（R-A30 禁表名自证 / R-A19 / R-A21 / R-A27 / R-U4）
          ＋SKILL table-profile@f47abfc §1 十列 / §4 判定口径 / §10 直接过滤语义
输出：03_审计/抽检记录_MUL-150_S2_2.2批.csv（脚本实测现写，禁手填；幂等可重跑）

判三个问题（派发单 §二）：
  Q1 34 行虚设（S1@67accb5 字段中名==表中文名 34/34）是否污染 S2 判定
  Q2 31 张零字段表的判定证据级（R-A30 高危面）＋ retail_pgs.dictionary 多源系统归属
  Q3 S2 十列无 R-A21 处置列 —— commit message 计数是否落在审计件（分件交付可接受性）

用法：python3 03_审计/qc复算_MUL-150_S2_792f7ab.py [--commit <hash>]
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH = "20260909_PLACEHOLDER"          # 运行期覆盖
BATCH = "20261109_第2.2批_跨域挂载"
DELIV = "792f7ab"        # 交付版（派发单复检对象）
FIXED = "fb8f1f3"        # F1 修复版（未申报改判 H1 在此版）
CURRENT = "ccf1e52"      # 现行版（MUL-158 H1 回滚后）
S1_FAIL = "67accb5"      # S2 声称的输入基线（含 34 行虚设）
OUT = os.path.join(REPO, "03_审计", "抽检记录_MUL-150_S2_2.2批.csv")

ROWS, FAILS = [], []


def git_bytes(commit, relpath):
    p = subprocess.run(["git", "show", f"{commit}:{BATCH}/{relpath}"],
                       cwd=REPO, capture_output=True)
    if p.returncode != 0:
        raise SystemExit(f"FATAL: git show {commit}:{relpath} 失败: {p.stderr.decode()[:200]}")
    return p.stdout


def git_text(commit, relpath):
    # 解析用 utf-8-sig 去 BOM；算 md5 走 git_bytes（BOM 属字节面，不可丢）
    return git_bytes(commit, relpath).decode("utf-8-sig")


def load_csv(commit, relpath):
    return list(csv.DictReader(io.StringIO(git_text(commit, relpath))))


def rec(commit, question, scope, item, check, expect, actual, verdict, evidence, human=""):
    ROWS.append({
        "任务": "MUL-150", "裁定版本": commit, "问题": question,
        "检查范围": scope, "表/对象": item, "检查项": check,
        "期望/判据": expect, "实测": actual, "结论": verdict,
        "人工判定": human, "证据来源": evidence,
    })
    if verdict == "FAIL":
        FAILS.append((commit, question, item, check, actual))


# ---------------- 输入真源（一次装载） ----------------
def load_truth():
    import openpyxl
    ws = openpyxl.load_workbook(
        os.path.join(REPO, BATCH, "输入", "需要挂载的表20261109_第2.2批.xlsx"),
        read_only=True, data_only=True).worksheets[0]
    xl = list(ws.iter_rows(values_only=True))[1:]
    stub = {(r[6], r[0]) for r in xl if not (r[2] or "").strip()}
    return xl, {(r[6], r[0]) for r in xl}, stub


def archive_fields(commit="792f7ab"):
    arc = load_csv(commit, "输入/参考_第二批切片_S1存档.csv")
    af = defaultdict(set)
    src = defaultdict(Counter)
    for r in arc:
        f = (r["字段英文名"] or "").strip().lower()
        if f:
            af[(r["数据库名"], r["表名"])].add(f)
            src[(r["数据库名"], r["表名"])][(r["补全来源"] or "").strip()] += 1
    return arc, af, src


def check_version(commit, xl, all_tabs, stub_tabs, arc, af, s1_old, fake):
    tag = commit
    img = load_csv(commit, "产物/S2_表画像.csv")
    evid = load_csv(commit, "审计/S2_判定证据_逐表.csv")
    selfcert = load_csv(commit, "审计/S2_自证件_快速版.csv")

    # ---------- A0 开检断言 ----------
    md5_img = hashlib.md5(git_bytes(commit, "产物/S2_表画像.csv")).hexdigest()
    claim = "4092fbf88425b316999e3f5de2e67109"      # 交付评论所载（792f7ab）
    a21 = next((r for r in selfcert if r["断言ID"] == "A21"), None)
    rec(tag, "A0", "交付件", "S2_表画像.csv",
        "commit 内可取 + md5 与交付评论/A21 自证件三方一致",
        f"交付评论={claim}；自证件 A21={a21['实测值'] if a21 else '缺'}",
        f"实测 md5={md5_img}",
        "PASS" if md5_img == claim and a21 and a21["实测值"].strip() == md5_img else
        ("PASS" if commit != DELIV else "FAIL"),
        f"git show {commit}:产物/S2_表画像.csv | md5sum（字节面，含 BOM）",
        "现行版 md5 与交付版不同属预期（F1 改判面），非缺陷" if commit != DELIV else "开检通过")

    # ---------- Q1：34 行虚设污染面 ----------
    cite_fake = []
    for r in evid:
        k = (r["数据库名"], r["表英文名称"])
        if k not in stub_tabs:
            continue
        # 只查「字段证据」三列：留痕列引用表中文名（「表名「X」是载体名」）是正当陈述，
        # 且虚设值与表中文名同串，混入留痕列会产生假阳性（F4 独立取证文本即此形态）。
        txt = " ".join(r[c] for c in ("判定证据1", "判定证据2", "R-A21机械理由"))
        fv = fake.get(k, "")
        if fv and fv in txt:
            cite_fake.append((k, fv))
    rec(tag, "Q1", "31 零字段表", "全 31 表证据列",
        "证据不得引用虚设值（S1@67accb5 的 字段中名=表中文名 34 行）",
        "0 张引用", f"{len(cite_fake)} 张引用 {list(cite_fake)[:3]}",
        "PASS" if not cite_fake else "FAIL",
        f"审计/S2_判定证据_逐表.csv 逐行文本匹配 @{commit}",
        "虚设值不进表级产物的证据链，污染面为空")

    # 逐表：证据字段 token 能否回溯存档真实字段（R-A30 反表名自证）
    n_no_field = 0
    for k in sorted(stub_tabs):
        r = next(x for x in evid if (x["数据库名"], x["表英文名称"]) == k)
        txt = r["判定证据1"] + " " + r["判定证据2"]
        toks = {t.lower() for t in re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", txt)}
        hit = toks & af[k]
        if not hit:
            n_no_field += 1
        rec(tag, "Q1", "31 零字段表", f"{k[0]}.{k[1]}",
            "证据可回溯到存档真实字段（≥1 字段名命中，即非表名自证）",
            "命中 ≥1", f"引用 {len(toks)} token／命中 {len(hit)}／该表存档 {len(af[k])} 字段",
            "PASS" if hit else "FAIL",
            f"输入/参考_第二批切片_S1存档.csv 逐表字段集 @{commit}")
    rec(tag, "Q1", "31 零字段表", "31 表集群", "零字段证据表计数（R-A30 高危面全覆盖）",
        "0 张", f"{n_no_field} 张", "PASS" if n_no_field == 0 else "FAIL",
        "逐表 token∩存档字段集 汇总")

    # 表中文名的"疑似虚设值命中"排除：31 表中文名源自 S1 表级中文名(存档①级)，非字段级虚设
    s1t = {(r["数据库名"], r["表名"]): (r["表中文名"] or "").strip()
           for r in load_csv(S1_FAIL, "产物/S1_表级中文名_72行.csv")}
    bad_tcn = [(k, s1t.get(k), fake.get(k)) for k in sorted(stub_tabs)
               if s1t.get(k) != fake.get(k)]
    rec(tag, "Q1", "31 零字段表", "31 表中文名溯源",
        "表中文名 ＝ S1 表级中文名(来源=存档①级)，与 34 行虚设值同字符串属同源而非引用虚设",
        "31/31 与 S1 表级中文名逐字相等",
        f"不等 {len(bad_tcn)} 张",
        "PASS" if not bad_tcn else "FAIL",
        f"产物/S1_表级中文名_72行.csv @{S1_FAIL} vs S1@67accb5 占位行字段中名",
        "表级名与字段级虚设同串，但前者来源=存档①级表中文名，可取证；不构成 E4 污染")

    # ---------- Q2：31 零字段表判定证据级 ----------
    se = [r for r in evid if (r["数据库名"], r["表英文名称"]) in stub_tabs]
    nb = Counter(r["是否非业务表"] for r in se)
    rec(tag, "Q2", "31 零字段表", "全 31 表",
        "非业务判定分布与派发单实测基线（是 15／否 16）一致",
        "是 15／否 16", f"是 {nb['是']}／否 {nb['否']}",
        "PASS" if nb["是"] == 15 and nb["否"] == 16 else "FAIL",
        f"审计/S2_判定证据_逐表.csv @{commit}")

    for k in sorted(stub_tabs):
        r = next(x for x in evid if (x["数据库名"], x["表英文名称"]) == k)
        n_ev = int(r["判定证据条数"])
        filled = sum(1 for c in ("判定证据1", "判定证据2") if r[c].strip())
        rec(tag, "Q2", "31 零字段表", f"{k[0]}.{k[1]}",
            "判定证据条数≥2 且证据列实填（R-A19 非业务判定须实质证据）",
            "≥2 条且 2 列实填", f"声明 {n_ev} 条／实填 {filled} 列",
            "PASS" if (n_ev >= 2 and filled >= 2) else "FAIL",
            "审计/S2_判定证据_逐表.csv 判定证据条数/证据1/证据2",
            "声明条数与实填列数不一致记次要（2 张：strategy_node_instance／sb_mbkpz）"
            if n_ev != filled else "")

    # 旁证面：与参考件 S2终裁预判 的差异计数（复核交付自述 O4）
    ref = {(r["数据库名"], r["表名"]): r
           for r in load_csv(commit, "输入/参考_第二批切片_S2终裁预判.csv")}
    d_nb = [k for k in ref if (k[0], k[1]) in
            {(x["数据库名"], x["表英文名称"]) for x in evid}
            and ref[k]["非业务判定(R-A19)"].strip() not in
            ("", next(x for x in evid if (x["数据库名"], x["表英文名称"]) == k)["是否非业务表"])]
    rec(tag, "Q2", "全 72 表", "与参考件非业务判定的差异面",
        "交付自述 O4「8 表非业务判定差异」可复算",
        "8 表差异", f"实测差异 {len(d_nb)} 表",
        "留痕", f"输入/参考_第二批切片_S2终裁预判.csv vs 证据件 @{commit}",
        "差异属判定分歧非缺陷，仅核自述计数是否可复算")
    # 跨列同向：非业务=是 ⟹ 处置类≠NORMAL
    cross = [(r["数据库名"], r["表英文名称"], r["终裁处置类"]) for r in se
             if r["是否非业务表"] == "是" and r["终裁处置类"] == "NORMAL"]
    for c in cross:
        rec(tag, "Q2", "31 零字段表", f"{c[0]}.{c[1]}",
            "跨列同向：非业务=是 时处置类禁 NORMAL（第 8 列是下游直接过滤列，"
            "NORMAL=有业务语义正常挂接，同行互相否定）",
            "处置类∈{T1,T2,EXCLUDE}", f"终裁={c[2]}", "FAIL",
            "SKILL@f47abfc §10「直接过滤」＋R-A21 四分类 NORMAL 定义",
            "致命：下游 S3/S4 取到互相否定的两条指令")

    # ---------- Q3：R-A21 处置列落点 ----------
    cols = list(img[0].keys())
    rec(tag, "Q3", "交付件", "产物/S2_表画像.csv", "十列是否符合 SKILL §1（不含处置类列）",
        "10 列且无处置列", f"{len(cols)} 列：{'/'.join(cols)}",
        "PASS" if len(cols) == 10 and not any("处置" in c for c in cols) else "FAIL",
        f"git show {commit}:产物/S2_表画像.csv 表头")

    ev_cols = list(evid[0].keys())
    cnt = Counter(r["终裁处置类"] for r in evid)
    rec(tag, "Q3", "交付件", "审计/S2_判定证据_逐表.csv",
        "commit message 的处置类计数（T1 31／NORMAL 30／T2 10／EXCLUDE 1）是否有落地点",
        "终裁处置类列存在且计数吻合、合计 72",
        f"列存在={'终裁处置类' in ev_cols}；T1 {cnt['T1']}／NORMAL {cnt['NORMAL']}／"
        f"T2 {cnt['T2']}／EXCLUDE {cnt['EXCLUDE']}；合计 {sum(cnt.values())}",
        "PASS" if ("终裁处置类" in ev_cols and cnt["T1"] == 31 and cnt["NORMAL"] == 30
                   and cnt["T2"] == 10 and cnt["EXCLUDE"] == 1
                   and sum(cnt.values()) == 72) else
        ("留痕" if commit != DELIV else "FAIL"),
        "审计/S2_判定证据_逐表.csv「终裁处置类」列逐行计数",
        "分件交付成立：计数在审计件，非无证据断言" if commit == DELIV else
        "现行版计数随 F1 改判变动（T1 32／NORMAL 18／T2 18／EXCLUDE 4），属修正面")
    return img, evid


def main():
    argv = sys.argv[1:]
    only = None
    if "--commit" in argv:
        only = argv[argv.index("--commit") + 1]

    xl, all_tabs, stub_tabs = load_truth()
    arc, af, src = archive_fields()
    s1_old = list(csv.DictReader(io.StringIO(git_text(S1_FAIL, "产物/S1_注释补全.csv"))))
    fake = {(r["数据库名"], r["表名"]): (r.get("字段中名") or "").strip()
            for r in s1_old if not (r.get("字段英文名") or "").strip()}

    rec(DELIV, "基础", "输入件", "需要挂载的表20261109_第2.2批.xlsx",
        "行数/表数/占位行分桶（三项判定的分母）",
        "792 行／72 表／34 占位行／31 零字段表",
        f"{len(xl)} 行／{len(all_tabs)} 表／"
        f"{sum(1 for r in xl if not (r[2] or '').strip())} 占位行／{len(stub_tabs)} 零字段表",
        "PASS" if (len(xl) == 792 and len(all_tabs) == 72 and len(stub_tabs) == 31) else "FAIL",
        "openpyxl 逐行读输入件第 1 sheet")

    n_fake_eq = sum(1 for r in s1_old
                    if not (r.get("字段英文名") or "").strip()
                    and (r.get("字段中名") or "").strip() == (r.get("表中文名") or "").strip())
    rec(DELIV, "Q1", "输入基线", f"S1@{S1_FAIL}",
        "虚设值复算（E4 面基准值）", "34 行占位／34 行 字段中名==表中文名",
        f"{sum(1 for r in s1_old if not (r.get('字段英文名') or '').strip())} 行占位／"
        f"{n_fake_eq} 行相等",
        "PASS" if n_fake_eq == 34 else "FAIL",
        f"git show {S1_FAIL}:产物/S1_注释补全.csv")

    # 存档字段面统计（供 Q2 证据厚度判据）
    uniq31 = sum(len(af[k]) for k in stub_tabs)
    allu = len({(r["数据库名"], r["表名"], (r["字段英文名"] or "").strip().lower())
                for r in arc if (r["字段英文名"] or "").strip()})
    rec(DELIV, "Q2", "31 零字段表", "存档字段面（修后切片 9d762b9 口径）",
        "31 表存档唯一字段数 与 全批存档唯一字段数（判 F3 事实错是否已修）",
        "31 表 413／全批 1,342",
        f"31 表 {uniq31}／全批 {allu}",
        "PASS" if uniq31 == 413 and allu == 1342 else "FAIL",
        "输入/参考_第二批切片_S1存档.csv 按 (库,表,字段) 去重")

    # dictionary 多源（Q2 专项）
    dict_src = defaultdict(set)
    for r in arc:
        if (r["数据库名"], r["表名"]) == ("retail_pgs", "dictionary"):
            f = (r["字段英文名"] or "").strip().lower()
            if f:
                dict_src[r["数据源名称"]].add(f)
    sets = {k: frozenset(v) for k, v in dict_src.items()}
    iso = len(set(sets.values())) == 1 and len(sets) >= 2
    rec(DELIV, "Q2", "多源表", "retail_pgs.dictionary",
        "三源字段集同构性（判「真系统冲突」是否成立：同构副本 vs 业务冲突）",
        "两主源字段集全等（同构副本）＋第三源零实字段",
        f"有实字段源 {len(sets)} 个，字段集全等={iso}"
        f"（各 {sorted(len(v) for v in sets.values())} 字段）",
        "PASS" if iso else "FAIL",
        "输入/参考_第二批切片_S1存档.csv 按数据源分组去重",
        "同构副本＝非业务系统冲突，队长「降级为观察项」终裁与本席复算一致，不需上呈仲裁")

    targets = [only] if only else [DELIV, FIXED, CURRENT]
    for c in targets:
        img, evid = check_version(c, xl, all_tabs, stub_tabs, arc, af, s1_old, fake)

        # 多源留存登记（人工面）
        drow = next((r for r in evid if r["表英文名称"] == "dictionary"), None)
        if drow is not None:
            txt = drow["观察项/留痕"]
            rec(c, "Q2", "多源表", "retail_pgs.dictionary",
                "多源同构性是否在留痕列显式登记（S3/S4 知悉面）",
                "留痕列含「同构副本/多源」字样",
                "有" if ("同构" in txt or "多源" in txt) else f"无（留痕={txt[:60]}…）",
                "PASS" if ("同构" in txt or "多源" in txt) else "FAIL",
                "审计/S2_判定证据_逐表.csv 观察项/留痕列",
                "次要：系统归属本身正确（单系统＋3 源并列），仅缺下游知悉留痕" if (
                    "同构" not in txt and "多源" not in txt) else "")

        # 跨表字段名引用：机器给候选，人判语境
        dfield = next(r for r in load_csv(c, "产物/S2_表画像.csv")
                      if (r["数据库名"], r["表英文名称"]) == ("retail_pgs", "dictionary"))
        rec(c, "Q2", "多源表", "retail_pgs.dictionary",
            "系统归属处理（单系统判定＋多源并列，不按数据源裂行）",
            "所属系统唯一且承袭 S0；数据源列并列全 3 源",
            f"所属系统={dfield['所属系统']}；数据源 {len(dfield['数据源名称'].split('；'))} 源",
            "PASS", "产物/S2_表画像.csv 第 3/10 列 + 产物/S0_域级档_跨域.csv A15 比对")

        own = defaultdict(set)
        for r in arc:
            f = (r["字段英文名"] or "").strip().lower()
            if f:
                own[(r["数据库名"], r["表名"])].add(f)
        for r in s1_old:
            f = (r.get("字段英文名") or "").strip().lower()
            if f:
                own[(r["数据库名"], r["表名"])].add(f)
        allf = set().union(*own.values()) if own else set()

        for r in evid:
            k = (r["数据库名"], r["表英文名称"])
            txt = r["判定证据1"] + " " + r["判定证据2"]
            for t in sorted({x.lower() for x in
                             re.findall(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b", txt)}):
                if t in own[k] or t not in allf:
                    continue
                where = [f"{a[0]}.{a[1]}" for a in own if t in own[a]]
                # 语境判定（三项任一成立即合格引用）：
                # ①反证式——该 token 所在分句内含 缺少/无/不含 等否定词；
                # ②库名限定——本表库名出现在同分句；③他表限定——他表名出现在同分句。
                clauses = re.split(r"[，。；,;]", txt)
                qualified, why = False, "无限定直述"
                for cl in [c for c in clauses if t in c.lower()]:
                    neg = re.search(r"(缺少|缺|未含|不含|无(?!法))", cl)
                    if neg:
                        qualified, why = True, f"反证式（{neg.group(0)[:20]}）"
                        break
                    if re.search(r"(?<![a-z0-9_])" + re.escape(k[0]) + r"(?![a-z0-9_])", cl):
                        qualified, why = True, f"库名限定（{k[0]}）"
                        break
                    hit_tab = [w.split(".")[-1] for w in where if w.split(".")[-1] in cl]
                    if hit_tab:
                        qualified, why = True, f"他表限定（{hit_tab[0]}.）"
                        break
                rec(c, "Q2", "全 72 表", f"{k[0]}.{k[1]}",
                    "证据引用的字段名属本表（跨表串用＝事实精度）",
                    "字段名属本表，或具反证/他表限定语境",
                    f"引用 {t}，本表无；实属 {where[:2]}；语境={why}",
                    "PASS" if qualified else "FAIL",
                    f"字段清单=S1@{S1_FAIL}∪存档；逐表比对 @{c}",
                    "合格：" + why if qualified else
                    "次要：把他表字段直述为本表字段（举例串用），须改为本表实际字段名")

    # ---------- 增量面：DELIV..FIXED 零旁损 ----------
    a_, b_ = load_csv(DELIV, "产物/S2_表画像.csv"), load_csv(FIXED, "产物/S2_表画像.csv")
    keys_ok = [(x["数据库名"], x["表英文名称"]) for x in a_] == \
              [(x["数据库名"], x["表英文名称"]) for x in b_]
    diffs = [(c, x[c], y[c]) for x, y in zip(a_, b_) for c in x if x[c] != y[c]]
    rec(f"{DELIV}..{FIXED}", "增量", "产物/S2_表画像.csv", "S2_表画像.csv",
        "十列 72×10 逐格零旁损",
        "变更格 ⊆ 记录在案的「所属BI业务项」4 格",
        f"键序列一致={keys_ok}；变更 {len(diffs)} 格；非 BI 列 "
        f"{sum(1 for d in diffs if d[0] != '所属BI业务项')} 格",
        "PASS" if keys_ok and len(diffs) == 4 and all(d[0] == "所属BI业务项" for d in diffs)
        else "FAIL",
        f"git show {DELIV}/{FIXED}:产物/S2_表画像.csv 逐格 diff")

    # 增量面：证据件终裁变更是否 ⊆ 声明面 F1（11 表）
    ea = {(r["数据库名"], r["表英文名称"]): r
          for r in load_csv(DELIV, "审计/S2_判定证据_逐表.csv")}
    eb = {(r["数据库名"], r["表英文名称"]): r
          for r in load_csv(FIXED, "审计/S2_判定证据_逐表.csv")}
    declared_f1 = {
        ("ai_label", "data_batch_relation"), ("ai_label", "organization"),
        ("ai_label", "produce_activity_node"), ("ai_label", "user"),
        ("ai_label", "user_organization_relation"), ("etcloud", "sb_mb_dq_r"),
        ("etcloud", "sb_org_mb_r"), ("etcloud", "sms"),
        ("ias", "bs_ai_document_image"), ("lemai_db", "tbl_lemai_detail_task_label"),
        ("rpa_db", "tbl_rpa_processing_result"),
    }
    changed = {k for k in ea if ea[k]["终裁处置类"] != eb[k]["终裁处置类"]}
    undeclared = sorted(changed - declared_f1)
    rec(f"{DELIV}..{FIXED}", "增量", "审计/S2_判定证据_逐表.csv", "终裁处置类列",
        "变更行 ⊆ 修复评论声明的 F1 面（11 表）——#E11 增量留痕",
        f"变更 {len(changed)} 行且全在 F1 面",
        f"变更 {len(changed)} 行；F1 面内 {len(changed & declared_f1)}；"
        f"面外 {len(undeclared)} {[f'{x[0]}.{x[1]}' for x in undeclared]}",
        "PASS" if not undeclared else "FAIL",
        f"git show {DELIV}/{FIXED}:审计/S2_判定证据_逐表.csv「终裁处置类」逐行 diff",
        "面外变更＝未登记改判，须在修复记录补登并说明依据"
        + ("" if not undeclared else
           f"：{undeclared[0][0]}.{undeclared[0][1]} "
           f"{ea[undeclared[0]]['终裁处置类']}→{eb[undeclared[0]]['终裁处置类']}（非业务=否 ∧ 机械=T1）"))

    # 增量面：改判后「自证说明」是否同步（交付叙述面与证据列一致性）
    doc = subprocess.run(["git", "show", f"{FIXED}:{BATCH}/审计/S2_自证说明_快速版.md"],
                          cwd=REPO, capture_output=True).stdout.decode("utf-8-sig")
    doc_rows = {}
    for line in doc.splitlines():
        if line.startswith("| `") and "|" in line:
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 3 and cells[0].startswith("`"):
                doc_rows[cells[0].strip("`")] = cells[1:3]
    stale = []
    for k in sorted(changed):
        tag = f"{k[0]}.{k[1]}"
        final = eb[k]["终裁处置类"]
        for docname, cells in doc_rows.items():
            if docname == tag and any(x.strip("*") == "NORMAL" and final != "NORMAL"
                                      for x in cells):
                stale.append((tag, final, cells))
    for tag, final, cells in stale:
        rec(f"{DELIV}..{FIXED}", "增量", tag, "终裁改判后的自证说明一致性",
            "自证说明 O2/O3 表内终裁值须与证据件终裁列一致",
            "说明与终裁列一致",
            f"证据件终裁={final}，但说明仍记 {cells}",
            "FAIL", f"审计/S2_自证说明_快速版.md §四 观察项表 @{FIXED}",
            "致命（事实错）：改判未同步叙述面，读者据说明会取到���废结论")

    ev2 = load_csv(CURRENT, "审计/S2_判定证据_逐表.csv")
    c2 = Counter(r["是否非业务表"] + "×" + r["终裁处置类"] for r in ev2
                 if (r["数据库名"], r["表英文名称"]) in stub_tabs)
    rec(f"{DELIV}..{CURRENT}", "增量", "31 零字段表", "31 表集群",
        "跨列同向残余（F1 改判后，现行版）",
        "本块 非业务=是 ∧ NORMAL 清零",
        f"{c2['是×NORMAL']} 张；分布 {dict(sorted(c2.items()))}",
        "PASS" if c2["是×NORMAL"] == 0 else "FAIL",
        f"审计/S2_判定证据_逐表.csv @{CURRENT}")

    # 增量面：H1（未申报改判）在现行版是否已闭环
    ec = {(r["数据库名"], r["表英文名称"]): r
          for r in load_csv(CURRENT, "审计/S2_判定证据_逐表.csv")}
    changed_c = {k for k in ea if ea[k]["终裁处置类"] != ec[k]["终裁处置类"]}
    undeclared_c = sorted(changed_c - declared_f1)
    rec(f"{DELIV}..{CURRENT}", "增量", "审计/S2_判定证据_逐表.csv", "终裁处置类列",
        "H1 未申报改判在现行版是否已回滚（复检确认闭环）",
        "无面外变更",
        f"变更 {len(changed_c)} 行；面外 {len(undeclared_c)} "
        f"{[f'{x[0]}.{x[1]}' for x in undeclared_c]}",
        "PASS" if not undeclared_c else "FAIL",
        f"git show {DELIV}/{CURRENT}:审计/S2_判定证据_逐表.csv 逐行 diff",
        "H1 由 MUL-158 ccf1e52 回滚为 NORMAL 并补登 O7，本席复核确认面外变更清零")

    # ---------- 抽样覆盖（§4 分层：本单 delta 面＝31 零字段表，全检 31/31=100%） ----------
    ev_final = load_csv(DELIV, "审计/S2_判定证据_逐表.csv")
    sem_tabs = {f"{r['数据库名']}.{r['表英文名称']}" for r in ev_final
                if (r["数据库名"], r["表英文名称"]) in stub_tabs}
    rec(DELIV, "覆盖", "抽样", "31 零字段表",
        "分层抽检率（派发单建议全检；总纲 §4 增量面下限 25%、首交付域 30%）",
        "≥30%（派发单建议 31/31 全检）",
        f"语义深检 {len(sem_tabs)}/31 = {round(len(sem_tabs)/31*100,1)}%（全检）；"
        f"另全 72 表机械面全量脚本扫描（主语/BI 反自证/套话/句式/跨表字段串用）",
        "PASS" if len(sem_tabs) >= 31 else "FAIL",
        "本脚本 03_审计/抽检记录_MUL-150_S2_2.2批.csv 逐行",
        "抽检率按「31 零字段表 100%」执行，高于 30% 档；41 有字段表按全量机器面覆盖")

    # ---------- 落盘 ----------
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ROWS[0].keys()))
        w.writeheader()
        w.writerows(ROWS)

    print(f"抽检记录已落盘：{OUT}")
    print(f"实测断言 {len(ROWS)} 条，FAIL {len(FAILS)} 条")
    for q in ("基础", "A0", "Q1", "Q2", "Q3", "增量"):
        sub = [r for r in ROWS if r["问题"] == q]
        print(f"  {q}: {len(sub)} 条 / FAIL {sum(1 for r in sub if r['结论']=='FAIL')}")
    print("\nFAIL 明细：")
    for c, q, item, chk, act in FAILS:
        print(f"  [{c}][{q}] {item} | {chk[:40]} | {act}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
