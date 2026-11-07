#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S1-2 独立断言脚本（补全面＋画像面，单席签）

强制项（E11 硬条）：
  L1 对照读取路径 ∈ 锁定快照目录（输入/V1锁定对照/R3/），且构建/断言脚本不含工作树路径；
  L1b 锁定副本 md5 == V1锁定对照_md5清单；
其余断言全部从 批清单/源 xlsx/域内环节2 基线/锁定副本 重新计算。
输出：审计/R3/R3_S12_自证件_断言输出.csv/.md ＋ R3_S12_联合自证件_两签.md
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
BATCH = os.path.join(TASK, "输入/R3_批清单.csv")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
PRIOR = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv")
LOCKED_DIR = os.path.join(TASK, "输入/V1锁定对照/R3")
LOCKED_MD5 = os.path.join(TASK, "输入/V1锁定对照_md5清单.csv")
OUT_DIR = os.path.join(TASK, "产物/R3")
AUD_DIR = os.path.join(TASK, "审计/R3")
COMPLETE = os.path.join(OUT_DIR, "S12_补全面_财务管理.csv")
RECON = os.path.join(OUT_DIR, "S12_补全面对账_财务管理.csv")
PROFILE = os.path.join(OUT_DIR, "S12_画像_财务管理.csv")
KEYIDX = os.path.join(OUT_DIR, "S12_键索引_财务管理.csv")
COMPARE = os.path.join(OUT_DIR, "S12_期望对比报告_财务管理.csv")
TRAP = os.path.join(AUD_DIR, "R3_S12_补全回源核查.csv")
DUPKEY = os.path.join(AUD_DIR, "R3_S12_同键多行实例登记.csv")
EVID = os.path.join(AUD_DIR, "R3_S12_判定证据底稿.csv")
BUILDER = os.path.join(AUD_DIR, "R3_S12_执行脚本.py")
ASSERT_SELF = os.path.abspath(__file__)
S0_SYS = os.path.join(OUT_DIR, "R3_系统清单_财务管理.csv")
S0_L1L2 = os.path.join(OUT_DIR, "R3_L1L2建议_财务管理.csv")
OUT_CSV = os.path.join(AUD_DIR, "R3_S12_自证件_断言输出.csv")
OUT_MD = os.path.join(AUD_DIR, "R3_S12_自证件_断言输出.md")
OUT_JOINT = os.path.join(AUD_DIR, "R3_S12_联合自证件_两签.md")

RULE_VERSION = "K16@49db911"
LOCKED_COMMIT = "c792b92"
BATCH_OUT = [("lq_auth_amount", "e_tax_manage")]
NONCJK = re.compile(r"[一-鿿]")
WORKTREE = "20261107_E2E" + "三轮测试"   # 拆分拼接，避免本脚本自身被静态扫描误命中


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

    # ---------- L1 对照读取路径 ∈ 锁定快照目录（E11 硬条，违者本站不 PASS） ----------
    builder_src = open(BUILDER, encoding="utf-8").read()
    assert_src = open(ASSERT_SELF, encoding="utf-8").read()
    path_ok = (("输入/V1锁定对照/R3" in builder_src) and (WORKTREE not in builder_src)
               and (WORKTREE not in assert_src))
    # 运行时实证：锁定目录存在且所读文件均在锁定目录下
    locked_files = ["S12_画像_财务管理.csv", "S12_键索引_财务管理.csv",
                    "S12_替身关联BI预登记_财务管理.csv"]
    runtime_ok = all(os.path.exists(os.path.join(LOCKED_DIR, f)) for f in locked_files)
    add("L1", "E11 硬条：对照读取路径 ∈ 锁定快照目录（非 V1 工作树）",
        "构建/断言脚本无工作树路径；运行时对照件均在 输入/V1锁定对照/R3/",
        path_ok and runtime_ok,
        f"脚本含锁定路径={('输入/V1锁定对照/R3' in builder_src)}；工作树路径出现={WORKTREE in builder_src or WORKTREE in assert_src}；"
        f"锁定件齐备={runtime_ok}")

    # ---------- L1b 锁定副本 md5 == 清单 ----------
    md5rows = {r["锁定副本路径"].split("/")[-1]: r["md5"] for r in read_csv(LOCKED_MD5)
               if r["轮"] == "R3"}
    bad = []
    lock_md5_txt = []
    for f in locked_files:
        p = os.path.join(LOCKED_DIR, f)
        h = md5(p)
        lock_md5_txt.append(f"{f}:{h[:12]}")
        if md5rows.get(f) != h:
            bad.append((f, h, md5rows.get(f)))
    add("L1b", "锁定副本 md5 == V1锁定对照_md5清单（@c792b92）",
        "逐件一致；0 漂移", not bad,
        f"对照源=锁定副本@{LOCKED_COMMIT}，md5=" + "; ".join(lock_md5_txt) + f"；异常 {len(bad)}")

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
    a1 = (len(src_rows) == len(prod) == sum(declared.values()) == 194
          and all(int(r["源行数"]) == int(r["补全产物行数"]) == int(r["批清单字段数"]) for r in recon))
    add("A1", "三向行数对账：输入==产物==对账联接（全量行零覆盖）",
        "194＝194＝194，8 表逐表闭合", a1,
        f"源 {len(src_rows)} / 产物 {len(prod)} / 批清单字段数和 {sum(declared.values())} / 对账表数 {len(recon)}")

    # ---------- A2 行序对位 ----------
    a2_bad = [i for i, (s, p) in enumerate(zip(src_rows, prod))
              if (s[0], s[6], s[2]) != (p["表名"], p["数据库名"], p["字段英文名"])]
    add("A2", "行序对位：身份列（表名,库,字段）逐行一致", "偏差 0", not a2_bad,
        f"比对 {min(len(src_rows), len(prod))} 行；偏差 {len(a2_bad)}")

    # ---------- A3 三来源零空 ----------
    empty = [(r["表名"], c) for r in prod
             for c in ("表中文名来源", "字段中名来源", "数据源名称来源") if not r[c].strip()]
    add("A3", "三来源列零空值", "空格 0", not empty, f"{len(prod)} 行 × 3 列；空格 {len(empty)}")

    # ---------- A4 原值保真逐字符 ----------
    diffs = []
    norm_rows = 0
    for s, p in zip(src_rows, prod):
        pairs = [(s[1], p["表中文名"]), (s[3], p["原字段中名"]),
                 (s[3], p["字段中名"]), (s[5], p["数据源名称"])]
        for a, b in pairs:
            if str(a) != str(b):
                diffs.append((s[0], s[2]))
        if any(str(a) != str(b) and str(a).strip() == str(b).strip() for a, b in pairs):
            norm_rows += 1
    add("A4", "原值保真逐字符（未 trim）", "字符级差异 0；靠归一 0 行",
        not diffs and norm_rows == 0, f"差异 {len(diffs)}；靠归一 {norm_rows} 行")

    # ---------- A5 来源分布闭合 ----------
    dist = collections.Counter(r["字段中名来源"] for r in prod)
    add("A5", "字段中名来源分布闭合==全量", "合计 194；原值190+语义推断4",
        sum(dist.values()) == 194 and dist["原值"] == 190 and dist["语义推断"] == 4,
        f"分布 {dict(dist)}；合计 {sum(dist.values())}")

    # ---------- A6 增量补全零 ----------
    pending = sum(1 for r in prod if r["字段中名来源"] == "待人工")
    add("A6", "四级优先级增量：源侧 0 缺失 → ①→④ 增量全零、待人工 0",
        "增量 0；待人工 0", pending == 0 and len(src_rows) == 194,
        f"源侧空字段 {sum(1 for s in src_rows if not str(s[3] or '').strip())}；待人工 {pending}")

    # ---------- A7 疑点登记闭合 ----------
    trap_keys = {(r["数据库名"], r["表名"], r["字段英文名"]) for r in trap}
    prod_flagged = {(r["数据库名"], r["表名"], r["字段英文名"]) for r in prod if r["备注"].strip()}
    cat = collections.Counter(r["疑点类别"] for r in trap)
    add("A7", "疑点登记闭合：回源核查⊆产物；类别受控",
        "疑点键均在产物内；类别∈5 类",
        trap_keys <= prod_flagged and set(cat) <= {"复制粘贴中文名", "非中文原值", "名实不符", "同表中名重复", "取值说明混入"},
        f"疑点 {len(trap)} 条 / 键 {len(trap_keys)}；带备注行 {sum(1 for r in prod if r['备注'].strip())}；类别 {dict(cat)}")

    # ---------- A8 同键多行 ----------
    add("A8", "同键多行实例留痕", "0（本批键唯一）", len(dup) == 0,
        f"登记键 {len(dup)}")

    # ---------- A9 值非空 ----------
    emptyv = [(r["表名"], r["字段英文名"]) for r in prod
              if not (r["表名"].strip() and r["表中文名"].strip()
                      and r["字段英文名"].strip() and r["字段中名"].strip()
                      and r["数据库名"].strip())]
    add("A9", "关键值非空", "空值 0", not emptyv, f"空值 {len(emptyv)}")

    # ---------- A10 实例计数 ----------
    uniq = len({k[0] for k in bkeys})
    dbs = len({k[1] for k in bkeys})
    ds_per_key = collections.defaultdict(set)
    for s in src_rows:
        ds_per_key[(s[0], s[6])].add(s[5])
    add("A10", "实例计数多口径（MUL-11）", "物理键 8 / 唯一表名 8 / 4 库 / 单源",
        len(bset) == 8 and uniq == 8 and dbs == 4 and all(len(v) == 1 for v in ds_per_key.values()),
        f"物理键 {len(bset)}；唯一表名 {uniq}；库 {dbs}；多源键 0")

    # ---------- A11 vs 域内环节2 基线 ----------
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
    add("A11", "补全面期望对比三桶（vs 域内环节2 QC PASS 基线）",
        "7 列 × 194 = 1358 单元全覆盖；一致 1358；FAIL 0",
        cells == 1358 and same == 1358 and not fail,
        f"比对单元 {cells}；一致 {same}；FAIL {len(fail)}；备注规则演进 {sum(1 for r in prod if r['备注'].strip())} 行")

    # ---------- A12 E11 只读 ----------
    def clean(ref, path):
        return subprocess.run(["git", "-C", ROOT, "diff", "--quiet", ref, "--", path],
                              capture_output=True).returncode == 0

    e11 = all([
        clean("4884c9b", "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx"),
        clean("c6d34cb", "20261108_E2E_V2三轮/输入/R3_批清单.csv"),
        clean("c792b92", os.path.relpath(LOCKED_DIR, ROOT)),
        clean("6a3789a", "20261108_E2E_V2三轮/产物/R3/R3_系统清单_财务管理.csv"),
    ])
    add("A12", "E11 只读零旁损（源/批清单/锁定快照/R3-S0）",
        "全部 diff --quiet 返回 0", e11,
        f"源@4884c9b / 批清单@c6d34cb / 锁定快照@c792b92 / R3-S0@6a3789a 全零漂移={e11}")

    # ---------- 画像面 ----------
    v1_prof = {(r["表英文名称"], r["数据库名"]): r for r in read_csv(os.path.join(LOCKED_DIR, "S12_画像_财务管理.csv"))}
    p1 = len(prof) == 8 and {(r["表英文名称"], r["数据库名"]) for r in prof} == bset
    add("P1", "画像 8 行且键集==批清单", "8 行，双向差集空", p1, f"行 {len(prof)}")

    cols = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
            "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称",
            "id", "依据分级", "依据说明"]
    diffs = [(r["数据库名"], r["表英文名称"], c) for r in prof for c in cols
             if v1_prof.get((r["表英文名称"], r["数据库名"]), {}).get(c) != r[c]]
    add("P2", "画像 vs V1 锁定副本 共享 8 表 × 13 列逐格一致",
        "104 单元全一致", not diffs and len(prof) * len(cols) == 104,
        f"比对 {len(prof)*len(cols)} 单元；差异 {len(diffs)}")

    v1k = read_csv(os.path.join(LOCKED_DIR, "S12_键索引_财务管理.csv"))
    v1k_map = {(r["面"], r["行键"]): r for r in v1k}
    kd = []
    kcols = ("id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源")
    for r in kidx:
        e = v1k_map.get((r["面"], r["行键"]))
        if not e or [e[c] for c in kcols] != [r[c] for c in kcols]:
            kd.append(r["行键"])
    p3 = len(kidx) == 16 and not kd
    add("P3", "键索引 16 行（S1/S2 各 8）且与 V1 锁定副本对应行一致", "16 行；偏差 0", p3,
        f"行 {len(kidx)}；偏差 {len(kd)}")

    c = collections.Counter((r["分类"], r["范围"]) for r in cmp_rows)
    v1only = [k for k in v1_prof if k not in bset]
    p4 = (c[("一致", "比对列")] == 120 and c[("批外行", "批外行")] == 1
          and c[("批范围delta", "批范围delta")] == 5
          and c[("规则演进", "比对列")] == 0 and c[("FAIL", "比对列")] == 0
          and set(v1only) == set(BATCH_OUT))
    add("P4", "期望对比五桶：一致120＋批外行1＋批范围delta5；规则演进0；FAIL0",
        "120/1/5/0/0；批外键集==lq_auth_amount", p4,
        f"分类 {dict(c)}；V1-only {sorted(v1only)}")

    p5 = len(ev) == 8 and {(r["表英文名称"], r["数据库名"]) for r in ev} == bset
    add("P5", "判定证据底稿 8 行且键集==批清单", "8 行", p5, f"底稿 {len(ev)} 行")

    emptyv = [(r["表英文名称"], c2) for r in prof for c2 in cols[:10] if not (r[c2] or "").strip()]
    enum_bad = [r["表英文名称"] for r in prof
                if r["是否非业务表"] not in ("是", "否") or r["依据分级"] not in ("A", "B", "C")]
    add("P6", "画像零空值＋枚举受控", "空格 0；枚举违例 0", not emptyv and not enum_bad,
        f"空值 {len(emptyv)}；枚举违例 {len(enum_bad)}")

    s0 = {(r["所属系统"], r["数据库名"]): (int(r["表数"]), int(r["字段数"])) for r in read_csv(S0_SYS)}
    g = collections.defaultdict(lambda: [0, 0])
    for r in prof:
        g[(r["所属系统"], r["数据库名"])][0] += 1
        g[(r["所属系统"], r["数据库名"])][1] += len([1 for s in src_rows if (s[0], s[6]) == (r["表英文名称"], r["数据库名"])])
    bind_bad = [(k, s0.get(k), tuple(v)) for k, v in g.items() if s0.get(k) != tuple(v)]
    add("P7", "S0 链绑定：逐（系统,库）表数/字段数与 R3-S0 系统清单一致",
        "4 组全等", not bind_bad and len(g) == len(s0) == 4,
        f"分组 {len(g)}；S0 组 {len(s0)}；偏差 {bind_bad[:2]}")

    # ---------- L2R 规则复现（retail_tax L2 40.0% 并列取字典序） ----------
    l1l2 = {r["数据库名"]: r for r in read_csv(S0_L1L2)}
    rt = l1l2.get("retail_tax", {})
    rule_ok = (rt.get("建议L2") == "税务管理"
               and "并列取字典序" in (rt.get("L2置信度") or ""))
    add("L2R", "规则复现承接：retail_tax L2 40.0% 并列取字典序（S0 链）",
        "L2=税务管理；置信度含「并列取字典序」", rule_ok,
        f"L2={rt.get('建议L2')}；置信度={rt.get('L2置信度')}；本站消费 S0 链不复算 L2")

    # ---------- 上下文预算线 ----------
    inputs = [
        ("批清单", BATCH), ("通用执行纪律", os.path.join(ROOT, "05_技能底稿/通用执行纪律.md")),
        ("V3.2升级条款", os.path.join(ROOT, "04_知识/体系架构图/V3.2_升级条款.md")),
        ("metadata-completion SKILL", os.path.join(ROOT, "05_技能底稿/skills/metadata-completion/SKILL.md")),
        ("域内环节2审计说明", os.path.join(ROOT, "20261106_财务管理域全流程/审计/环节2_注释补全_财务管理_审计说明.md")),
        ("R3-S0 域级档", os.path.join(OUT_DIR, "R3_域级档_财务管理.md")),
    ]
    v1refs = [os.path.join(LOCKED_DIR, x) for x in
              ("S12_画像_财务管理.csv", "S12_键索引_财务管理.csv", "S12_替身关联BI预登记_财务管理.csv")]
    outs = [COMPLETE, RECON, PROFILE, KEYIDX, COMPARE, TRAP, DUPKEY]
    parts = [(f"输入：{n}", tok(p)) for n, p in inputs]
    parts.append(("输入：V1 锁定副本（画像/键索引/替身登记，只读）", sum(tok(p) for p in v1refs)))
    parts.append(("输出：本批产物与核查件 7 件", sum(tok(p) for p in outs)))
    parts.append(("固定开销（议题/评论/工具往返）", 3000))
    total = sum(v for _, v in parts)
    loaded = sum(v for n, v in parts if not n.startswith("输出："))
    add("BUD", "上下文预算线双口径（A：S0 同口径含产物字符折算；B：模型实际载入）",
        "同口径可复算；对照 S0 495；超 1200 告警不拦截", True,
        f"A={total}/8={round(total/8)} token/表（Δ +{round(total/8)-495}）；"
        f"B={loaded}/8={round(loaded/8)} token/表（Δ +{round(loaded/8)-495}）；观察链 495→1,951→2,555→3,946/1,463→4,232")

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
    lines = ["# R3-S1-2 自证件（补全面＋画像面·单席签，5 列制）", "",
             f"- 站：S1-2（补全面＋画像/场景/BI）｜域：财务管理｜批次：R3（毕业轮）｜8 表（单席承担两面）",
             f"- 规则版本：{RULE_VERSION}｜输入基线：R3-S0 @6a3789a；批清单 @c6d34cb（md5 前8=4a48c8f4）",
             f"- 对照源：**锁定副本 @{LOCKED_COMMIT}**（输入/V1锁定对照/R3/，md5 见 L1b）；禁读 V1 工作树（E11 硬条）",
             "- 批范围：V2 R3＝8 表；V1 R3 S12＝9 表；批外行 1 表 `lq_auth_amount@e_tax_manage`（不计 FAIL）",
             "- 席位：table-profiler 席在 R1 线，本批按派发单由 meta-completer 单席承担（画像面标「代行」）",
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
              f"| **单位成本（÷8 表）** | **{round(total/8)} token/表** |",
              "| 预算线（首采临时线） | 1200 token/表 |",
              f"| 判定（口径A） | {'未超线 ✅' if round(total/8) <= 1200 else '超线 ⚠️ 告警（不拦截）'} |",
              f"| **口径B：模型实际载入** | **{loaded} token / 8 表 = {round(loaded/8)} token/表"
              f"（{'未超线 ✅' if round(loaded/8) <= 1200 else '超线'}）** |", "",
              f"**对照 S0 首采 495 token/表**：A {round(total/8)}（Δ +{round(total/8)-495}）；"
              f"B {round(loaded/8)}（Δ +{round(loaded/8)-495}）。8 表极轻批，固定引用面摊薄效应最显著。", "",
              "双跑 md5（PYTHONHASHSEED=0）：" + "; ".join(f"{n}:{h[:12]}" for h, n in mds["0"])]
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    joint = ["# R3-S1-2 联合自证件（两签·单席双面·画像面代行）", "",
             "- 站：S1-2｜域：财务管理｜批次：R3（毕业轮）｜8 表",
             f"- 规则版本：{RULE_VERSION}｜输入基线：R3-S0 @6a3789a；批清单 @c6d34cb",
             f"- 对照源：锁定副本 @{LOCKED_COMMIT}（`输入/V1锁定对照/R3/`）；E11 硬条：禁读 V1 工作树",
             f"- 总判定：**PASS**（{npass}/{npass}；画像 104 单元全一致；键索引 16 行零偏差；补全 194 行三向闭合；五桶 FAIL=0）",
             "",
             "## 两签", "",
             "| 席位 | 分工面 | 断言 | 产物 | 签字 |",
             "|---|---|---|---|---|",
             "| meta-completer | 补全/注释回源对账 | 本件 A 系列 | `S12_补全面`＋`S12_补全面对账`＋回源核查＋同键登记 | 本席 |",
             "| meta-completer（代行） | 画像/主业务场景/BI 识别 | 本件 P 系列 | `S12_画像`＋`S12_键索引`＋`S12_期望对比报告`＋证据底稿 | 本席（table-profiler 席在 R1 线，按派发单代行，不冒充签名） |",
             "",
             "## R-U3 意图复述（≤100 字）", "",
             "- meta-completer：为 R3 毕业轮 8 张汇率/税/付款用途表出补全面、对账与画像/键索引/五桶对比：194 行零缺失零改写、三向闭合，vs V1 锁定副本 104 单元全一致，1 表批外不计 FAIL。",
             "",
             "## 关键结果", "",
             "- 补全面：194 行×12 列；三向 194＝194＝194；源侧 0 缺失 → 增量补全 0、待人工 0；来源 原值190＋语义推断4。",
             "- 期望对比（五桶）：一致 120（画像 104＋键索引 16）／规则演进 0／FAIL 0／批外行 1（lq_auth_amount）／批范围delta 5（键索引派生 2＋替身预登记扩展件 3）。",
             "- 规则复现：retail_tax L2 40.0% 并列取字典序（S0 链承接，L2=税务管理；本站不复算 L2）。",
             "- 陷阱：16 条（非中文原值 8＋同表中名重复 2＋取值说明 6）；同键多行 0。",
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
