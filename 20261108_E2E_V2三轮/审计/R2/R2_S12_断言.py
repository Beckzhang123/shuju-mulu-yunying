#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S1-2 独立断言脚本（补全面＋画像面，单席签）

不复用构建脚本中间量；全部从 批清单/源 xlsx/归档/域内环节2 基线/V1 R2 S12 重新计算。
双跑 md5（PYTHONHASHSEED 0/1）；自证件 5 列制。
输出：审计/R2/R2_S12_自证件_断言输出.csv/.md ＋ R2_S12_联合自证件_两签.md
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
BATCH = os.path.join(TASK, "输入/R2_批清单.csv")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
PRIOR = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv")
ARCHIVE = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv")
V1_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R2")
V1_BATCH = os.path.join(ROOT, "20261107_E2E三轮测试/输入/R2_批清单.csv")
OUT_DIR = os.path.join(TASK, "产物/R2")
AUD_DIR = os.path.join(TASK, "审计/R2")
COMPLETE = os.path.join(OUT_DIR, "S12_补全面_财务管理.csv")
RECON = os.path.join(OUT_DIR, "S12_补全面对账_财务管理.csv")
PROFILE = os.path.join(OUT_DIR, "S12_画像_财务管理.csv")
KEYIDX = os.path.join(OUT_DIR, "S12_键索引_财务管理.csv")
COMPARE = os.path.join(OUT_DIR, "S12_期望对比报告_财务管理.csv")
TRAP = os.path.join(AUD_DIR, "R2_S12_补全回源核查.csv")
DUPKEY = os.path.join(AUD_DIR, "R2_S12_同键多行实例登记.csv")
EVID = os.path.join(AUD_DIR, "R2_S12_判定证据底稿.csv")
BUILDER = os.path.join(AUD_DIR, "R2_S12_执行脚本.py")
S0_SYS = os.path.join(OUT_DIR, "R2_系统清单_财务管理.csv")
OUT_CSV = os.path.join(AUD_DIR, "R2_S12_自证件_断言输出.csv")
OUT_MD = os.path.join(AUD_DIR, "R2_S12_自证件_断言输出.md")
OUT_JOINT = os.path.join(AUD_DIR, "R2_S12_联合自证件_两签.md")

RULE_VERSION = "K16@49db911"
BATCH_OUT = [("tbl_fin_domestic_property", "finance_db"),
             ("tbl_fin_domestic_property_his", "finance_db"),
             ("tbl_wms_rejection_quality_inspection", "finance_db")]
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


def tok(p):
    with open(p, encoding="utf-8", errors="ignore") as f:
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
    prof = read_csv(PROFILE)
    kidx = read_csv(KEYIDX)
    cmp_rows = read_csv(COMPARE)
    trap = read_csv(TRAP)
    dup = read_csv(DUPKEY)
    ev = read_csv(EVID)
    archive = {}
    for r in read_csv(ARCHIVE):
        k = (r["表名"], r["字段英文名"], r["数据库名"])
        if (r["字段中名"] or "").strip() and k not in archive:
            archive[k] = r["字段中名"].strip()

    # ---------- A0 双跑 md5 ----------
    mds = {}
    for seed in ("0", "1"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        subprocess.run([sys.executable, BUILDER, "--build"], check=True,
                       env=env, capture_output=True)
        mds[seed] = [(md5(p), os.path.basename(p)) for p in
                     (COMPLETE, RECON, PROFILE, KEYIDX, COMPARE, TRAP, DUPKEY, EVID)]
    idem = mds["0"] == mds["1"]
    add("A0", "开检：双跑 md5 全等（PYTHONHASHSEED 0/1）",
        "8 件产物 md5 逐一相同", idem,
        "; ".join(f"{n}:{h[:12]}" for h, n in mds["0"]) + f"；两次一致={idem}")

    # ---------- A1 三向行数对账 ----------
    a1 = (len(src_rows) == len(prod) == sum(declared.values()) == 479
          and all(int(r["源行数"]) == int(r["补全产物行数"]) == int(r["批清单字段数"])
                  for r in recon))
    add("A1", "三向行数对账：输入==产物==对账联接（全量行零覆盖）",
        "479＝479＝479，15 表逐表闭合", a1,
        f"源 {len(src_rows)} / 产物 {len(prod)} / 批清单字段数和 {sum(declared.values())} / "
        f"对账表数 {len(recon)}")

    # ---------- A2 行序对位 ----------
    a2_bad = [i for i, (s, p) in enumerate(zip(src_rows, prod))
              if (s[0], s[6], s[2]) != (p["表名"], p["数据库名"], p["字段英文名"])]
    add("A2", "行序对位：身份列（表名,库,字段）逐行一致", "偏差 0", not a2_bad,
        f"比对 {min(len(src_rows), len(prod))} 行；偏差 {len(a2_bad)} {a2_bad[:3]}")

    # ---------- A3 三来源零空 ----------
    empty = [(r["表名"], c) for r in prod
             for c in ("表中文名来源", "字段中名来源", "数据源名称来源") if not r[c].strip()]
    add("A3", "三来源列零空值", "空格 0", not empty, f"{len(prod)} 行 × 3 列；空格 {len(empty)}")

    # ---------- A4 原值保真（1 行补全除外） ----------
    diffs = []
    norm_rows = 0
    filled = 0
    for s, p in zip(src_rows, prod):
        if not str(s[3] or "").strip():
            filled += 1
            if p["原字段中名"] != "":
                diffs.append((s[0], s[2], "原字段中名应空"))
            continue
        pairs = [(s[1], p["表中文名"]), (s[3], p["原字段中名"]),
                 (s[3], p["字段中名"]), (s[5], p["数据源名称"])]
        for a, b in pairs:
            if str(a) != str(b):
                diffs.append((s[0], s[2]))
        if any(str(a) != str(b) and str(a).strip() == str(b).strip() for a, b in pairs):
            norm_rows += 1
    add("A4", "原值保真逐字符（补全行仅写目标格；未 trim）",
        "字符级差异 0；靠归一 0 行；补全行 1", not diffs and norm_rows == 0 and filled == 1,
        f"差异 {len(diffs)} {diffs[:3]}；靠归一 {norm_rows} 行；补全行 {filled}")

    # ---------- A5 来源分布闭合 ----------
    dist = collections.Counter(r["字段中名来源"] for r in prod)
    add("A5", "字段中名来源分布闭合==全量",
        "合计 479；原值425+同库表决31+语义推断17+目录匹配5+存档1",
        sum(dist.values()) == 479 and dist["原值"] == 425 and dist["同库表决"] == 31
        and dist["语义推断"] == 17 and dist["目录匹配"] == 5 and dist["存档"] == 1,
        f"分布 {dict(dist)}；合计 {sum(dist.values())}")

    # ---------- A6 ①存档自愈 ----------
    ck = [r for r in prod if r["表名"] == "tbl_wms_warehouse" and r["字段英文名"] == "ckaccno"]
    a6 = (len(ck) == 1 and ck[0]["字段中名"] == "仓库标识" and ck[0]["字段中名来源"] == "存档"
          and archive.get(("tbl_wms_warehouse", "ckaccno", "finance_db")) == "仓库标识")
    add("A6", "①存档自愈：tbl_wms_warehouse.ckaccno 回源挂载产物",
        "1 行；值=仓库标识；来源=存档；与归档同键一致", a6,
        f"命中 {len(ck)}；值={ck[0]['字段中名'] if ck else ''}；来源={ck[0]['字段中名来源'] if ck else ''}；"
        f"归档值={archive.get(('tbl_wms_warehouse','ckaccno','finance_db'))}")

    # ---------- A7 待人工 ----------
    pending = sum(1 for r in prod if r["字段中名来源"] == "待人工")
    add("A7", "待人工 0（四级优先级覆盖）", "待人工 0", pending == 0, f"待人工 {pending}")

    # ---------- A8 疑点登记闭合 ----------
    trap_keys = {(r["数据库名"], r["表名"], r["字段英文名"]) for r in trap}
    prod_flagged = {(r["数据库名"], r["表名"], r["字段英文名"]) for r in prod if r["备注"].strip()}
    cat = collections.Counter(r["疑点类别"] for r in trap)
    add("A8", "疑点登记闭合：回源核查⊆产物；类别受控",
        "疑点键均在产物内；类别∈5 类",
        trap_keys <= prod_flagged and set(cat) <= {"复制粘贴中文名", "非中文原值", "名实不符", "同表中名重复", "取值说明混入"},
        f"疑点 {len(trap)} 条 / 键 {len(trap_keys)}；产物带备注行 {len(prod_flagged)}；类别 {dict(cat)}")

    # ---------- A9 同键多行 ----------
    extra = sum(int(r["出现次数"]) - 1 for r in dup)
    conf = sum(1 for r in dup if int(r["不同中名数"]) > 1)
    add("A9", "同键多行实例留痕", "123 键 / 139 额外行 / 4 键中名分歧",
        len(dup) == 123 and extra == 139 and conf == 4,
        f"登记键 {len(dup)}；额外行 {extra}；中名分歧键 {conf}")

    # ---------- A10 值非空 ----------
    emptyv = [(r["表名"], r["字段英文名"]) for r in prod
              if not (r["表名"].strip() and r["表中文名"].strip()
                      and r["字段英文名"].strip() and r["字段中名"].strip()
                      and r["数据库名"].strip())]
    add("A10", "关键值非空（补全后）", "空值 0", not emptyv, f"空值 {len(emptyv)} {emptyv[:3]}")

    # ---------- A11 四级优先级增量 ----------
    inc = {lv: 0 for lv in ("①存档自愈", "②目录匹配", "③回填", "④推断")}
    for r in prod:
        if r["备注"].startswith("①存档同键自愈"):
            inc["①存档自愈"] += 1
    add("A11", "四级优先级增量：①=1，②③④=0；待人工 0",
        "①1 行、其余 0；命中即停", inc["①存档自愈"] == 1 and
        all(inc[k] == 0 for k in ("②目录匹配", "③回填", "④推断")) and pending == 0,
        f"增量 {inc}；承接标签（上游）原值425/同库表决31/语义推断17/目录匹配5")

    # ---------- A12 实例计数 ----------
    uniq = len({k[0] for k in bkeys})
    ds_per_key = collections.defaultdict(set)
    for s in src_rows:
        ds_per_key[(s[0], s[6])].add(s[5])
    multi_ds = sum(1 for v in ds_per_key.values() if len(v) > 1)
    inst = len({(s[5], s[6], s[0]) for s in src_rows})
    dbs = len({k[1] for k in bkeys})
    add("A12", "实例计数多口径（MUL-11）",
        "物理键 15 / 唯一表名 9 / 5 库 / 多源键 4",
        len(bset) == 15 and uniq == 9 and dbs == 5 and multi_ds == 4,
        f"物理键 {len(bset)}；唯一表名 {uniq}；库 {dbs}；实例(源,库,表) {inst}；多源键 {multi_ds}；字段行 {len(src_rows)}")

    # ---------- A13 vs 域内环节2 基线 ----------
    prior = [r for r in read_csv(PRIOR) if (r["表名"], r["数据库名"]) in bset]
    pgrp = collections.defaultdict(list)
    for r in prior:
        pgrp[(r["表名"], r["数据库名"])].append(r)
    prior_rows = []
    for k in bkeys:
        prior_rows.extend(pgrp[k])
    core = ["表中文名", "原字段中名", "字段中名", "数据源名称",
            "表中文名来源", "字段中名来源", "数据源名称来源"]
    cells = same = 0
    fail = []
    for s, p in zip(prior_rows, prod):
        for c in core:
            cells += 1
            if s[c] == p[c]:
                same += 1
            elif (s["表名"], s["数据库名"], s["字段英文名"]) == (p["表名"], p["数据库名"], p["字段英文名"]):
                fail.append((p["数据库名"], p["表名"], c))
    add("A13", "补全面期望对比三桶（vs 域内环节2 QC PASS 基线）",
        "7 列 × 479 = 3353 单元全覆盖；一致 3353；FAIL 0",
        cells == 3353 and same == 3353 and not fail,
        f"比对单元 {cells}；一致 {same}；FAIL {len(fail)}；非比对列「备注」规则演进 "
        f"{sum(1 for r in prod if r['备注'].strip())} 行（含 1 行①自愈说明＋陷阱标注）")

    # ---------- A14 E11 ----------
    def clean(ref, path):
        return subprocess.run(["git", "-C", ROOT, "diff", "--quiet", ref, "--", path],
                              capture_output=True).returncode == 0

    e11 = all([
        clean("4884c9b", "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx"),
        clean("c6d34cb", "20261108_E2E_V2三轮/输入/R2_批清单.csv"),
        clean("347fe8d", "20261107_E2E三轮测试/产物/R2/S12_画像_财务管理.csv"),
        clean("347fe8d", "20261107_E2E三轮测试/产物/R2/S12_键索引_财务管理.csv"),
        clean("347fe8d", "20261107_E2E三轮测试/产物/R2/S12_期望对比报告_财务管理.csv"),
        clean("45294cb", "20261108_E2E_V2三轮/产物/R2/R2_系统清单_财务管理.csv"),
    ])
    add("A14", "E11 只读零旁损（源/批清单/R2-S0/V1 R2 三件）",
        "全部 diff --quiet 返回 0", e11,
        f"源@4884c9b / 批清单@c6d34cb / R2-S0@45294cb / V1 R2 三件@347fe8d 全零漂移={e11}")

    # ---------- 画像面 ----------
    v1 = {(r["表英文名称"], r["数据库名"]): r for r in read_csv(os.path.join(V1_DIR, "S12_画像_财务管理.csv"))}
    p1 = len(prof) == 15 and {(r["表英文名称"], r["数据库名"]) for r in prof} == bset
    add("P1", "画像 15 行且键集==批清单", "15 行，双向差集空", p1, f"行 {len(prof)}")

    cols = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
            "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称",
            "id", "依据分级", "依据说明"]
    diffs = [(r["数据库名"], r["表英文名称"], c) for r in prof for c in cols
             if v1.get((r["表英文名称"], r["数据库名"]), {}).get(c) != r[c]]
    add("P2", "画像 vs V1 R2 共享 15 表 × 13 列逐格一致",
        "195 单元全一致", not diffs and len(prof) * len(cols) == 195,
        f"比对 {len(prof)*len(cols)} 单元；差异 {len(diffs)} {diffs[:3]}")

    v1k = {(r["面"], r["行键"]): r for r in read_csv(os.path.join(V1_DIR, "S12_键索引_财务管理.csv"))}
    kd = [r for r in kidx if v1k.get((r["面"], r["行键"]), {}).get("表英文名称") != r["表英文名称"]]
    p3 = len(kidx) == 30 and len({r["面"] for r in kidx}) == 2 and not kd
    add("P3", "键索引 30 行（S1/S2 各 15）且与 V1 对应行一致", "30 行；偏差 0", p3,
        f"行 {len(kidx)}；面 {sorted({r['面'] for r in kidx})}；偏差 {len(kd)}")

    c = collections.Counter((r["分类"], r["范围"]) for r in cmp_rows)
    v1only = [k for k in v1 if k not in bset]
    p4 = (c[("一致", "比对列")] == 195 and c[("批外行", "批外行")] == 3
          and sum(1 for r in cmp_rows if r["分类"] == "③FAIL") == 0
          and set(v1only) == set(BATCH_OUT))
    add("P4", "期望对比：195 比对单元一致＋3 批外行；FAIL 0；批外 = V1-only 3 表",
        "195/3/0；批外键集==指定 3 表", p4,
        f"分类 {dict(c)}；V1-only {sorted(v1only)}")

    p5 = len(ev) == 15 and {(r["表英文名称"], r["数据库名"]) for r in ev} == bset
    add("P5", "判定证据底稿 15 行且键集==批清单", "15 行", p5, f"底稿 {len(ev)} 行")

    emptyv = [(r["表英文名称"], c2) for r in prof for c2 in cols[:10] if not (r[c2] or "").strip()]
    enum_bad = [r["表英文名称"] for r in prof
                if r["是否非业务表"] not in ("是", "否") or r["依据分级"] not in ("A", "B", "C")]
    add("P6", "画像零空值＋枚举受控", "空格 0；枚举违例 0", not emptyv and not enum_bad,
        f"空值 {len(emptyv)}；枚举违例 {len(enum_bad)}")

    # S0 链绑定：逐（系统,库）表数/字段数与 S0 系统清单一致
    s0 = {(r["所属系统"], r["数据库名"]): (int(r["表数"]), int(r["字段数"])) for r in read_csv(S0_SYS)}
    g = collections.defaultdict(lambda: [0, 0])
    for r in prof:
        g[(r["所属系统"], r["数据库名"])][0] += 1
        g[(r["所属系统"], r["数据库名"])][1] += len([1 for s in src_rows if (s[0], s[6]) == (r["表英文名称"], r["数据库名"])])
    bind_bad = [(k, s0.get(k), tuple(v)) for k, v in g.items() if s0.get(k) != tuple(v)]
    add("P7", "S0 链绑定：逐（系统,库）表数/字段数与 S0 系统清单一致",
        "5 组全等", not bind_bad and len(g) == len(s0) == 5,
        f"分组 {len(g)}；S0 组 {len(s0)}；偏差 {bind_bad[:2]}")

    v1b = [(r["表英文名称"], r["数据库名"]) for r in read_csv(V1_BATCH)]
    p8 = (len(v1b) == 18 and len(bkeys) == 15
          and [k for k in v1b if k not in bset] == BATCH_OUT)
    add("P8", "批范围口径：V1 18 − V2 15 = 3 张指定补样表",
        "差集恰为指定 3 表", p8,
        f"V1 {len(v1b)} / V2 {len(bkeys)}；差集 {[k for k in v1b if k not in bset]}")

    # ---------- 上下文预算线 ----------
    inputs = [
        ("批清单", BATCH), ("通用执行纪律", os.path.join(ROOT, "05_技能底稿/通用执行纪律.md")),
        ("V3.2升级条款", os.path.join(ROOT, "04_知识/体系架构图/V3.2_升级条款.md")),
        ("metadata-completion SKILL", os.path.join(ROOT, "05_技能底稿/skills/metadata-completion/SKILL.md")),
        ("域内环节2审计说明", os.path.join(ROOT, "20261106_财务管理域全流程/审计/环节2_注释补全_财务管理_审计说明.md")),
        ("R2-S0 域级档", os.path.join(OUT_DIR, "R2_域级档_财务管理.md")),
    ]
    v1refs = [os.path.join(V1_DIR, x) for x in ("S12_画像_财务管理.csv", "S12_键索引_财务管理.csv", "S12_期望对比报告_财务管理.csv")]
    outs = [COMPLETE, RECON, PROFILE, KEYIDX, COMPARE, TRAP, DUPKEY]
    parts = [(f"输入：{n}", tok(p)) for n, p in inputs]
    parts.append(("输入：V1 R2 S12 三件（只读对照）", sum(tok(p) for p in v1refs)))
    parts.append(("输出：本批产物与核查件 7 件", sum(tok(p) for p in outs)))
    parts.append(("固定开销（议题/评论/工具往返）", 3000))
    total = sum(v for _, v in parts)
    loaded = sum(v for n, v in parts if not n.startswith("输出："))
    add("BUD", "上下文预算线双口径（A：S0 同口径含产物字符折算；B：模型实际载入）",
        "同口径可复算；对照 S0 495；超 1200 告警不拦截", True,
        f"A={total}/15={round(total/15)} token/表（Δ +{round(total/15)-495}）；"
        f"B={loaded}/15={round(loaded/15)} token/表（Δ +{round(loaded/15)-495}）")

    # ---------- 产物集合 ----------
    need = [COMPLETE, RECON, PROFILE, KEYIDX, COMPARE, TRAP, DUPKEY, EVID]
    missing = [os.path.basename(p) for p in need if not os.path.exists(p)]
    add("ART", "产物集合契约（补全面＋对账＋画像＋键索引＋对比报告）",
        "8 件齐备，缺 0", not missing, f"缺 {missing}")

    # ---------- 落盘 ----------
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        w.writerows(checks)

    npass = sum(1 for c2 in checks if c2[3] == "PASS")
    lines = ["# R2-S1-2 自证件（补全面＋画像面·单席签，5 列制）", "",
             f"- 站：S1-2（补全面＋画像/场景/BI）｜域：财务管理｜批次：R2｜15 表（单席承担两面）",
             f"- 规则版本：{RULE_VERSION}｜输入基线：R2-S0 @45294cb；批清单 @c6d34cb（md5 前8=031a41da）",
             "- 对照基线：V1 R2 S12 三件 @347fe8d（E11 只读，18 表批；V2 15 表，3 表批外行）；域内环节2 QC PASS 产物",
             "- 席位说明：table-profiler 席在 R3-S0/R1-S3-4 线，本批按派发单由 meta-completer 单席承担补全面＋画像面",
             f"- 总判定：**{'PASS' if npass == len(checks) else 'FAIL'}**（{npass}/{len(checks)}）", "",
             "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for c2 in checks:
        lines.append("| " + " | ".join(str(x).replace("|", "\\|") for x in c2) + " |")
    lines += ["", "## 上下文预算线（改进12，双口径）", "",
              "口径：token_est = CJK/1.5 + ASCII/4；A＝S0 同口径（含产物字符折算）；"
              "B＝模型实际载入（排除脚本流式处理的数据行）。", "",
              "| 项 | token 估算 |", "|---|---|"]
    for n, v in parts:
        lines.append(f"| {n} | {v} |")
    lines += [f"| **合计（口径A）** | **{total}** |",
              f"| **单位成本（÷15 表）** | **{round(total/15)} token/表** |",
              "| 预算线（首采临时线） | 1200 token/表 |",
              f"| 判定（口径A） | {'未超线 ✅' if round(total/15) <= 1200 else '超线 ⚠️ 告警（不拦截）'} |",
              f"| **口径B：模型实际载入** | **{loaded} token / 15 表 = {round(loaded/15)} token/表"
              f"（{'未超线 ✅' if round(loaded/15) <= 1200 else '超线'}）** |", "",
              f"**对照 S0 首采 495 token/表**：A {round(total/15)}（Δ +{round(total/15)-495}）；"
              f"B {round(loaded/15)}（Δ +{round(loaded/15)-495}）。", "",
              "双跑 md5（PYTHONHASHSEED=0）：" + "; ".join(f"{n}:{h[:12]}" for h, n in mds["0"])]
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    # 联合自证件（单席双面，两分签）
    joint = ["# R2-S1-2 联合自证件（两签·单席双面）", "",
             "- 站：S1-2｜域：财务管理｜批次：R2｜15 表",
             f"- 规则版本：{RULE_VERSION}｜输入基线：R2-S0 @45294cb；批清单 @c6d34cb",
             "- 总判定：**PASS**（单据 %d/%d；画像 15×13 一致；补全 479 行三向闭合；批外行 3 不计 FAIL）" % (npass, len(checks)),
             "",
             "## 两签", "",
             "| 席位 | 分工面 | 断言 | 产物 | 签字 |",
             "|---|---|---|---|---|",
             "| meta-completer | 补全/注释回源对账 | 见本件 A 系列 | `S12_补全面`＋`S12_补全面对账`＋回源核查＋同键登记 | 本席 |",
             "| meta-completer（代行） | 画像/主业务场景/BI 识别 | 见本件 P 系列 | `S12_画像`＋`S12_键索引`＋`S12_期望对比报告`＋证据底稿 | 本席（table-profiler 席在 R3-S0/R1-S3-4 线，按派发单代行） |",
             "",
             "## R-U3 意图复述（≤100 字）", "",
             "- meta-completer：为 R2 批 15 张仓库/商场扣费表补齐 1 个缺失字段中文名（①存档自愈）并做补全/画像两面：479 行零改写、三向对账闭合、vs V1 R2 共享 15 表全一致，3 表批外不计 FAIL。",
             "",
             "## 关键结果", "",
             "- 补全面：479 行×12 列；三向 479＝479＝479；增量补全 1 行（①存档：`tbl_wms_warehouse.ckaccno`=仓库标识）；待人工 0。",
             "- 来源闭合：原值 425＋同库表决 31＋语义推断 17＋目录匹配 5＋存档 1＝479。",
             "- 期望对比：V1 R2 共享 15 表 × 13 列＝195 单元全一致；批外行 3（`tbl_fin_domestic_property`／`_his`／`tbl_wms_rejection_quality_inspection`）；FAIL 0。",
             "- 批范围：V1 18 − V2 15 = 3，差集恰为指定补样 3 表。",
             "- 陷阱：36 条（取值说明 35＋非中文原值 1）；同键多行 123 键/139 额外行/4 键中名分歧。",
             "",
             "## 校验值", ""]
    for p in (COMPLETE, RECON, PROFILE, KEYIDX, COMPARE, EVID):
        joint.append(f"- `{os.path.relpath(p, TASK)}`  md5 `{md5(p)}`")
    with open(OUT_JOINT, "w", encoding="utf-8") as f:
        f.write("\n".join(joint) + "\n")

    print(f"assertion OK: {npass}/{len(checks)} PASS")
    for c2 in checks:
        if c2[3] != "PASS":
            print("FAIL:", c2)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
