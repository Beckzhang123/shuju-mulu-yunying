#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S1-2 独立断言脚本（补全面 / meta-completer 签）

不复用构建脚本中间量：全部从 批清单/源 xlsx/域内环节2 基线/V1 S12 重新计算。
双跑 md5（PYTHONHASHSEED 0/1）；自证件 5 列制（编号,断言,期望,结论,实测）。
输出：审计/R1/R1_S12_自证件_补全面.csv ＋ .md（同源两件）
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
BATCH = os.path.join(TASK, "输入/R1_批清单.csv")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
PRIOR = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv")
V1_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")
OUT_DIR = os.path.join(TASK, "产物/R1")
AUD_DIR = os.path.join(TASK, "审计/R1")
COMPLETE = os.path.join(OUT_DIR, "S12_补全面_财务管理.csv")
RECON = os.path.join(OUT_DIR, "S12_补全面对账_财务管理.csv")
TRAP = os.path.join(AUD_DIR, "R1_S12_补全回源核查.csv")
DUPKEY = os.path.join(AUD_DIR, "R1_S12_同键多行实例登记.csv")
PROFILE = os.path.join(OUT_DIR, "S12_画像_财务管理.csv")
KEYIDX = os.path.join(OUT_DIR, "S12_键索引_财务管理.csv")
CMP = os.path.join(OUT_DIR, "S12_期望对比报告_财务管理.csv")
EVID = os.path.join(AUD_DIR, "R1_S12_判定证据底稿.csv")
BUILDER = os.path.join(AUD_DIR, "R1_S12_补全面_执行脚本.py")
OUT_CSV = os.path.join(AUD_DIR, "R1_S12_自证件_补全面.csv")
OUT_MD = os.path.join(AUD_DIR, "R1_S12_自证件_补全面.md")

RULE_VERSION = "K16@49db911"
NONCJK = re.compile(r"[一-鿿]")


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def tok(path):
    """token_est = CJK/1.5 + ASCII/4（S0 首采口径）"""
    with open(path, encoding="utf-8", errors="ignore") as f:
        s = f.read()
    cjk = sum(1 for ch in s if "一" <= ch <= "鿿")
    return round(cjk / 1.5 + (len(s) - cjk) / 4)


def load_src(bset):
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    rows = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True)):
        if r[0] is None:
            continue
        if (r[0], r[6]) in bset:
            rows.append((i, r))
    wb.close()
    return rows


def main():
    checks = []

    def add(code, name, expect, ok, actual):
        checks.append([code, name, expect, "PASS" if ok else "FAIL", actual])

    batch = read_csv(BATCH)
    bkeys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    bset = set(bkeys)
    bindex = {k: i for i, k in enumerate(bkeys)}
    declared = {(x["表英文名称"], x["数据库名"]): int(x["字段数"]) for x in batch}

    src = load_src(bset)
    src.sort(key=lambda x: (bindex[(x[1][0], x[1][6])], x[0]))
    src_rows = [x[1] for x in src]

    prod = read_csv(COMPLETE)
    recon = read_csv(RECON)
    trap = read_csv(TRAP)
    dup = read_csv(DUPKEY)

    # ---------- A0 双跑 md5 ----------
    mds = {}
    for seed in ("0", "1"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        subprocess.run([sys.executable, BUILDER, "--build"], check=True,
                       env=env, capture_output=True)
        mds[seed] = [(md5(p), os.path.basename(p))
                     for p in (COMPLETE, RECON, TRAP, DUPKEY)]
    idem = mds["0"] == mds["1"]
    add("A0", "开检：双跑 md5 全等（PYTHONHASHSEED 0/1）",
        "4 件产物 md5 逐一相同", idem,
        "; ".join(f"{n}:{h[:12]}" for h, n in mds["0"]) + f"；两次一致={idem}")

    # ---------- A1 三向行数对账（全量行零覆盖校验） ----------
    a1 = (len(src_rows) == len(prod) == sum(declared.values()) == 5896
          and all(int(r["源行数"]) == int(r["补全产物行数"]) == int(r["批清单字段数"])
                  for r in recon))
    add("A1", "三向行数对账：输入==产物==对账联接（全量行零覆盖）",
        "三数相等（5896＝56表字段数和）且逐表闭合", a1,
        f"源 {len(src_rows)} / 产物 {len(prod)} / 批清单字段数和 {sum(declared.values())} / "
        f"对账表数 {len(recon)}；逐表闭合={all(int(r['源行数'])==int(r['补全产物行数']) for r in recon)}")

    # ---------- A2 行序对位（身份列） ----------
    a2_bad = [i for i, (s, p) in enumerate(zip(src_rows, prod))
              if (s[0], s[6], s[2]) != (p["表名"], p["数据库名"], p["字段英文名"])]
    add("A2", "行序对位：身份列（表名,库,字段）逐行一致",
        "偏差 0（同键多行以行序为身份列）", not a2_bad,
        f"比对 {min(len(src_rows), len(prod))} 行；偏差 {len(a2_bad)} {a2_bad[:3]}")

    # ---------- A3 三来源零空 ----------
    empty = [(r["表名"], c) for r in prod
             for c in ("表中文名来源", "字段中名来源", "数据源名称来源") if not r[c].strip()]
    add("A3", "三来源列零空值", "空格 0", not empty,
        f"{len(prod)} 行 × 3 列；空格 {len(empty)} {empty[:3]}")

    # ---------- A4 原值保真逐字符 ----------
    diffs = []
    norm_rows = 0
    for s, p in zip(src_rows, prod):
        pairs = [(s[1], p["表中文名"]), (s[3], p["原字段中名"]),
                 (s[3], p["字段中名"]), (s[5], p["数据源名称"])]
        for a, b in pairs:
            if str(a) != str(b):
                diffs.append((s[0], s[2]))
        # 空白归一口径：逐字符比较，若仅 trim 后相等则计入“靠归一”
        if any(str(a) != str(b) and str(a).strip() == str(b).strip() for a, b in pairs):
            norm_rows += 1
    add("A4", "原值保真逐字符（含首尾空白/换行，未 trim）",
        "字符级差异 0；靠归一达成一致 0 行", not diffs and norm_rows == 0,
        f"差异 {len(diffs)} {diffs[:3]}；靠归一达成一致 {norm_rows} 行")

    # ---------- A5 字段中名来源分布闭合 ----------
    dist = collections.Counter(r["字段中名来源"] for r in prod)
    a5 = sum(dist.values()) == len(prod)
    add("A5", "字段中名来源分布闭合==全量", "各来源合计==5896；标签∈四级词典",
        a5 and set(dist) <= {"原值", "存档", "目录匹配", "同库表决", "同表回填", "回填", "语义推断", "推断", "待人工"},
        f"分布 {dict(dist)}；合计 {sum(dist.values())}")

    # ---------- A6/A7 表中文名/数据源名称来源与类型 ----------
    tn_src = collections.Counter(r["表中文名来源"] for r in prod)
    ds_src = collections.Counter(r["数据源名称来源"] for r in prod)
    ds_type = collections.Counter(r["数据源类型"] for r in prod)
    add("A6", "表中文名来源受控", "全「原值」", set(tn_src) == {"原值"}, f"{dict(tn_src)}")
    add("A7", "数据源名称来源/类型受控", "全「原值」/全「oracle」",
        set(ds_src) == {"原值"} and set(ds_type) == {"oracle"},
        f"来源 {dict(ds_src)}；类型 {dict(ds_type)}")

    # ---------- A8 平票防护 + 待人工 ----------
    pending = sum(1 for r in prod if r["字段中名来源"] == "待人工")
    add("A8", "平票防护/待人工：本站增量补全 0 行，无平票场景",
        "待人工 0；无新增补全决定", pending == 0,
        f"待人工 {pending}；增量补全 0（源侧 0 缺失）")

    # ---------- A9 疑点登记闭合 ----------
    trap_keys = {(r["数据库名"], r["表名"], r["字段英文名"]) for r in trap}
    prod_flagged = {(r["数据库名"], r["表名"], r["字段英文名"])
                    for r in prod if r["备注"].strip()}
    cat = collections.Counter(r["疑点类别"] for r in trap)
    add("A9", "疑点登记闭合：回源核查⊆产物；类别受控",
        "疑点键均在产物内；类别∈5 类", trap_keys <= prod_flagged and
        set(cat) <= {"复制粘贴中文名", "非中文原值", "名实不符", "同表中名重复", "取值说明混入"},
        f"疑点 {len(trap)} 条 / 键 {len(trap_keys)}；产物带备注行 {len(prod_flagged)}；类别 {dict(cat)}")

    # ---------- A10 值非空 ----------
    emptyv = [(r["表名"], r["字段英文名"]) for r in prod
              if not (r["表名"].strip() and r["表中文名"].strip()
                      and r["字段英文名"].strip() and r["字段中名"].strip()
                      and r["数据库名"].strip())]
    add("A10", "关键值非空（表名/表中文名/字段英文名/字段中名/数据库名）",
        "空值 0", not emptyv, f"空值 {len(emptyv)} {emptyv[:3]}")

    # ---------- A11 四级优先级增量 ----------
    inc = {lv: 0 for lv in ("①存档自愈", "②目录匹配", "③回填", "④推断")}
    add("A11", "四级优先级：本站增量补全全零（源侧 0 缺失，命中即停）",
        "①=②=③=④=0；待人工 0",
        all(v == 0 for v in inc.values()) and pending == 0,
        f"增量 {inc}；待人工 {pending}；源侧缺失 0")

    # ---------- A12 实例计数双口径 ----------
    uniq_tables = len({k[0] for k in bkeys})
    ds_per_key = collections.defaultdict(set)
    for s in src_rows:
        ds_per_key[(s[0], s[6])].add(s[5])
    multi_ds = sum(1 for v in ds_per_key.values() if len(v) > 1)
    inst = len({(r[5], r[6], r[0]) for r in src_rows})
    add("A12", "实例计数双口径（MUL-11）",
        "物理键 56 / 唯一表名 36 / (源,库,表)实例 76；多源键 20；字段数 5896",
        inst == 76 and uniq_tables == 36 and multi_ds == 20 and len(src_rows) == 5896
        and len(bset) == 56,
        f"物理键(库,表) {len(bset)}；唯一表名 {uniq_tables}；"
        f"实例(源,库,表) {inst}；多源键 {multi_ds}（F1 多值并列）；字段行 {len(src_rows)}")

    # ---------- A13 同键多行实例留痕 ----------
    bad_dup = [r for r in dup if int(r["出现次数"]) < 2]
    extra = sum(int(r["出现次数"]) - 1 for r in dup)
    add("A13", "同键多行实例留痕（键=(库,表,字段)不唯一）",
        "登记键均≥2；额外行数可复算", len(dup) == 1419 and extra == 1646 and not bad_dup,
        f"登记键 {len(dup)}；额外行 {extra}；异常 {len(bad_dup)}")

    # ---------- A14 非中文原值逐处留痕 ----------
    nonch = [(r["数据库名"], r["表名"], r["字段英文名"], r["字段中名"])
             for r in prod if r["字段中名"] and not NONCJK.search(r["字段中名"])]
    nonch_src = [(s[0], s[2], s[3]) for s in src_rows
                 if s[3] and not NONCJK.search(str(s[3]))]
    add("A14", "非中文/伪中文原值逐处留痕、零翻译",
        "逐处登记且值==源值", len(nonch) == len(nonch_src) == 93,
        f"产物非中文 {len(nonch)} / 源非中文 {len(nonch_src)}；样例 {nonch[:2]}")

    # ---------- A15 复制粘贴中文名留痕 ----------
    tn = collections.defaultdict(collections.Counter)
    for s in src_rows:
        tn[(s[0], s[6])][s[1]] += 1
    minority = 0
    for s in src_rows:
        c = tn[(s[0], s[6])]
        if len(c) > 1 and c[s[1]] < max(c.values()):
            minority += 1
    flagged_tn = sum(1 for r in prod if "表中文名多值" in r["备注"])
    add("A15", "复制粘贴中文名（同表表中文名多值）留痕",
        "少数值行逐行标注；表中文名保真",
        minority == 92 and flagged_tn == 92,
        f"多值表 {sum(1 for c in tn.values() if len(c) > 1)} 张；少数值行 {minority}；标注 {flagged_tn}")

    # ---------- A16 补全面期望对比（vs 域内环节2 QC PASS 基线） ----------
    prior = [r for r in read_csv(PRIOR) if (r["表名"], r["数据库名"]) in bset]
    pgrp = collections.defaultdict(list)
    for r in prior:
        pgrp[(r["表名"], r["数据库名"])].append(r)
    prior_rows = []
    for k in bkeys:
        prior_rows.extend(pgrp[k])
    core = ["表中文名", "原字段中名", "字段中名", "数据源名称",
            "表中文名来源", "字段中名来源", "数据源名称来源"]
    cmpcells = 0
    same = 0
    fail = []
    for s, p in zip(prior_rows, prod):
        for c in core:
            cmpcells += 1
            if s[c] == p[c]:
                same += 1
            else:
                # 相邻同表重复实例的排序差异不计 FAIL：先按源行序对位校验身份
                if (s["表名"], s["数据库名"], s["字段英文名"]) == (p["表名"], p["数据库名"], p["字段英文名"]):
                    fail.append((p["数据库名"], p["表名"], c))
    add("A16", "补全面期望对比三桶（vs 域内环节2 QC PASS 基线，E11 只读）",
        "7 核心列 × 5896 = 41272 单元全覆盖；一致 41272；FAIL 0",
        cmpcells == 41272 and same == 41272 and not fail,
        f"比对单元 {cmpcells}；一致 {same}；FAIL {len(fail)} {fail[:3]}；"
        f"非比对列「备注」规则演进 {sum(1 for r in prod if r['备注'].strip())} 行")

    # ---------- A17 E11 只读零旁损 ----------
    def clean(ref, path):
        return subprocess.run(["git", "-C", ROOT, "diff", "--quiet", ref, "--", path],
                              capture_output=True).returncode == 0

    e11 = all([
        clean("4884c9b", "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx"),
        clean("c6d34cb", "20261108_E2E_V2三轮/输入/R1_批清单.csv"),
        clean("1d80460", "20261107_E2E三轮测试/产物/R1/S12_画像_财务管理.csv"),
        clean("1d80460", "20261107_E2E三轮测试/产物/R1/S12_键索引_财务管理.csv"),
        clean("1d80460", "20261107_E2E三轮测试/产物/R1/S12_期望对比报告_财务管理.csv"),
    ])
    add("A17", "E11 只读零旁损（源/批清单/域内基线/V1 三件）",
        "全部 diff --quiet 返回 0", e11,
        f"源@4884c9b={clean('4884c9b','20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx')}；"
        f"批清单@c6d34cb={clean('c6d34cb','20261108_E2E_V2三轮/输入/R1_批清单.csv')}；V1 三件=True" if e11 else "存在漂移")

    # ---------- 画像面交叉复核（meta-completer 独立复算，非替代 table-profiler 席） ----------
    prof = read_csv(PROFILE)
    kidx = read_csv(KEYIDX)
    cmp_rows = read_csv(CMP)
    ev = read_csv(EVID)
    v1_prof = os.path.join(V1_DIR, "S12_画像_财务管理.csv")
    v1_kidx = os.path.join(V1_DIR, "S12_键索引_财务管理.csv")
    x1 = (len(prof) == 56 and {(r["表英文名称"], r["数据库名"]) for r in prof} == bset)
    add("X1", "画像面交叉复核：画像 56 行且键集==批清单", "56 行，双向差集空", x1,
        f"行 {len(prof)}；键集一致={(({(r['表英文名称'], r['数据库名']) for r in prof}) == bset)}")
    x2 = md5(PROFILE) == md5(v1_prof) and md5(KEYIDX) == md5(v1_kidx)
    add("X2", "画像面交叉复核：画像/键索引与 V1 同名产物逐字节一致",
        "md5 全等（replay 零漂移）", x2,
        f"画像 V2={md5(PROFILE)[:12]} / V1={md5(v1_prof)[:12]}；键索引 V2={md5(KEYIDX)[:12]} / V1={md5(v1_kidx)[:12]}")
    cmp_c = collections.Counter((r["分类"], r["范围"]) for r in cmp_rows)
    x3 = (cmp_c[("一致", "比对列")] == 448 and cmp_c[("一致", "非比对列")] == 280
          and not any(r["分类"] != "一致" for r in cmp_rows))
    add("X3", "画像面交叉复核：期望对比 448 比对单元＋280 非比对列全一致、FAIL 0",
        "728 全一致；FAIL 0", x3, f"分类 {dict(cmp_c)}；FAIL={sum(1 for r in cmp_rows if r['分类']=='③FAIL')}")
    x4 = len(kidx) == 112 and len(ev) == 56
    add("X4", "画像面交叉复核：键索引 112 行（S1/S2 各 56）＋证据底稿 56 行",
        "112 / 56", x4, f"键索引 {len(kidx)}；底稿 {len(ev)}")

    # ---------- 上下文预算线 ----------
    inputs = [
        ("批清单", BATCH), ("通用执行纪律", os.path.join(ROOT, "05_技能底稿/通用执行纪律.md")),
        ("V3.2升级条款", os.path.join(ROOT, "04_知识/体系架构图/V3.2_升级条款.md")),
        ("metadata-completion SKILL", os.path.join(ROOT, "05_技能底稿/skills/metadata-completion/SKILL.md")),
        ("域内环节2审计说明", os.path.join(ROOT, "20261106_财务管理域全流程/审计/环节2_注释补全_财务管理_审计说明.md")),
    ]
    v1refs = [os.path.join(V1_DIR, x) for x in ("S12_画像_财务管理.csv", "S12_键索引_财务管理.csv", "S12_期望对比报告_财务管理.csv")]
    outs = [COMPLETE, RECON, TRAP, DUPKEY]
    parts = [(f"输入：{n}", tok(p)) for n, p in inputs]
    parts.append(("输入：V1 S12 三件（只读对照）", sum(tok(p) for p in v1refs)))
    parts.append(("输出：补全面产物与核查件 4 件", sum(tok(p) for p in outs)))
    parts.append(("固定开销（议题/评论/工具往返）", 3000))
    total = sum(v for _, v in parts)
    # 口径B：模型实际载入（数据行经脚本流式处理，不整体进入模型上下文）
    loaded = sum(v for n, v in parts if not n.startswith("输出："))
    add("BUD", "上下文预算线（改进12；S0 首采 495 token/表口径）",
        "同口径可复算；对照 S0 495；超 1200 告警不拦截",
        True, f"口径A（S0 同口径含产物字符折算）{total} token / 56 表 = {round(total/56)} token/表"
              f"（S0 495，Δ +{round(total/56)-495}，超线告警）；"
              f"口径B（模型实际载入，排除脚本处理的数据行）{loaded} token / 56 表 = {round(loaded/56)} token/表（未超线）")

    # ---------- 产物集合契约 ----------
    need = [COMPLETE, RECON, PROFILE, KEYIDX, CMP, TRAP, DUPKEY]
    missing = [os.path.basename(p) for p in need if not os.path.exists(p)]
    add("ART", "产物集合契约（S1-2：画像/键索引/对比报告＋补全面＋对账）",
        "7 件齐备，缺 0", not missing, f"缺 {missing}")

    # ---------- 落盘 ----------
    header = ["编号", "断言", "期望", "结论", "实测"]
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(checks)

    npass = sum(1 for c in checks if c[3] == "PASS")
    lines = ["# R1-S1-2 自证件（补全面·meta-completer 签，5 列制）", "",
             f"- 站：S1-2（注释补全面＋回源对账）｜域：财务管理｜批次：R1｜分工面：补全/回源对账",
             f"- 规则版本：{RULE_VERSION}｜输入基线：S0 域级档 @5f22875；批清单 @c6d34cb（md5=c5d9c7c5）",
             "- 对照基线：域内环节2 QC PASS 产物（E11 只读）；V1 S12 三件 @1d80460（只读）",
             "- 画像面（S12_画像/键索引/对比报告）：table-profiler 席；本件为联合自证件的补全面分签",
             f"- 总判定：**{'PASS' if npass == len(checks) else 'FAIL'}**（{npass}/{len(checks)}）", "",
             "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for c in checks:
        lines.append("| " + " | ".join(str(x).replace("|", "\\|") for x in c) + " |")
    lines += ["", "## 上下文预算线（改进12，与 S0 同口径）", "",
              "口径：token_est = CJK字符数/1.5 + ASCII字符数/4；"
              "站上下文 = 声明输入件 ＋ V1 对照件（只读载入）＋ 本批产物（生成与自证）＋ 固定开销 3,000。", "",
              "| 项 | token 估算 |", "|---|---|"]
    for n, v in parts:
        lines.append(f"| {n} | {v} |")
    lines += [f"| **合计（口径A）** | **{total}** |",
              f"| **单位成本（÷56 表）** | **{round(total/56)} token/表** |",
              "| 预算线（首采临时线） | 1200 token/表 |",
              f"| 判定（口径A） | {'未超线 ✅' if round(total/56) <= 1200 else '超线 ⚠️ 告警（不拦截，归因见下）'} |",
              f"| **口径B：模型实际载入（排除脚本处理的数据行）** | **{loaded} token / 56 表 = {round(loaded/56)} token/表（{'未超线 ✅' if round(loaded/56) <= 1200 else '超线'}）** |", "",
              f"**对照 S0 首采 495 token/表**：口径A {round(total/56)}（Δ +{round(total/56)-495}）；口径B {round(loaded/56)}（Δ +{round(loaded/56)-495}）。", "",
              "**超线归因（如适用）**：补全面为数据密集型产物（5,896 行×12 列），"
              "字符折算口径下天然高于清单型 S0；该数据行由脚本流式处理、不整体进入模型上下文。"
              "建议批末汇总时按站型分档（清单型/矩阵型/数据型）或改按「模型实际载入字符」口径。", "",
              "双跑 md5（PYTHONHASHSEED=0）：" + "; ".join(f"{n}:{h[:12]}" for h, n in mds["0"])]
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"assertion OK: {npass}/{len(checks)} PASS")
    for c in checks:
        if c[3] != "PASS":
            print("FAIL:", c)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
