#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S1-2 独立断言脚本（画像面 / table-profiler）

不复用构建脚本中间量；双跑 md5（PYTHONHASHSEED 0/1）；全部从源/批清单/S0/V1 对照件重新计算。
输出：审计/R1/R1_S12_自证件_画像面.csv ＋ .md（两件同源，5 列制）
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
BATCH = os.path.join(TASK, "输入/R1_批清单.csv")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
SAN = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv")
S0_DIR = os.path.join(TASK, "产物/R1")
V1_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")
PROF = os.path.join(S0_DIR, "S12_画像_财务管理.csv")
CMP = os.path.join(S0_DIR, "S12_期望对比报告_财务管理.csv")
KIDX = os.path.join(S0_DIR, "S12_键索引_财务管理.csv")
EVID = os.path.join(TASK, "审计/R1/R1_S12_判定证据底稿.csv")
BUILDER = os.path.join(TASK, "审计/R1/R1_S12_执行脚本_画像面.py")
OUT_CSV = os.path.join(TASK, "审计/R1/R1_S12_自证件_画像面.csv")
OUT_MD = os.path.join(TASK, "审计/R1/R1_S12_自证件_画像面.md")

EXPECTED_N = 56
S0_COMMIT = "5f22875"
V1_COMMIT = "1d80460"
V1_BATCH_COMMIT = "292c2bc"
TOKEN_BUDGET_LINE = 1200   # 与 S0 首采同线（改进12）
S0_TOKEN_BASE = 495        # S0 首采实测（token/表）
FIXED_OVERHEAD = 3000

SUBJECTS = ['系统管理员', '系统开发人员', '系统自动', '智能体agent',
            '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
            '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
            '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
            '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
            '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员',
            '商品主管']
COMPARE_COLS = ["表英文名称", "表中文名称", "所属系统", "所属BI业务项", "表的作用",
                "是否非业务表", "数据库名", "依据分级"]
EXTRA_COMPARE_COLS = ["所属系统的功能模块", "一句话业务场景", "数据源名称", "依据说明", "id"]
METRIC = re.compile(r'(量|数|额|率|金额|销量|销售|占比|比|score|qty|amt|rate)', re.I)
DATE = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
ENTITY = re.compile(r'(商品|品名|店铺|门店|颜色|尺码|品类|类|品牌|供应商|会员|客户|订单|'
                    r'仓库|部门|组织|机构|城市|地区|区域|国家|币种|单位|款|仓)', re.I)
STATUS = re.compile(r'(状态|flag|status|标识|标记)', re.I)
STOP = set('用于 场景 进行 按 与 及 各 在 中 下 的 了 和 对 将 为 等 后 前 上 至 从'.split())


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def token_est(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    cjk = len(re.findall(r"[一-鿿]", t))
    return cjk / 1.5 + (len(t) - cjk) / 4


def bi_root(bi):
    return re.sub(r"（[^（）]*）", "", bi or "").strip()


def main():
    checks = []

    def add(code, name, expect, ok, actual):
        checks.append([code, name, expect, "PASS" if ok else "FAIL", actual])

    batch = read_csv(BATCH)
    bkeys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    prof = read_csv(PROF)
    pkeys = [(x["表英文名称"], x["数据库名"]) for x in prof]
    v1 = {(x["表英文名称"], x["数据库名"]): x for x in read_csv(os.path.join(V1_DIR, "S12_画像_财务管理.csv"))}
    cmp_rows = read_csv(CMP)
    kidx = read_csv(KIDX)
    san = {(r["表名"], r["数据库名"]): r for r in read_csv(SAN)}

    # 源字段
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    fields = collections.defaultdict(set)
    fmeta = collections.defaultdict(list)
    ds = collections.defaultdict(collections.Counter)
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        k = (r[0], r[6])
        if k in set(bkeys):
            fields[k].add(r[2])
            fmeta[k].append((r[2], r[3]))
            ds[k][r[5]] += 1
    wb.close()

    # ---------- A0 双跑 md5 ----------
    mds = {}
    for seed in ("0", "1"):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        subprocess.run([sys.executable, BUILDER, "--build"], check=True,
                       env=env, capture_output=True)
        mds[seed] = [(md5(p), os.path.basename(p)) for p in (PROF, CMP, KIDX, EVID)]
    idem = mds["0"] == mds["1"]
    md5_txt = "; ".join(f"{n}:{h[:12]}" for h, n in mds["0"])
    add("A0", "开检：双跑 md5 全等（PYTHONHASHSEED 0/1）",
        "4 件产物 md5 逐一相同", idem, md5_txt + f"；两次一致={idem}")

    # ---------- A1 行数对账 ----------
    a1 = len(prof) == len(bkeys) == EXPECTED_N and set(pkeys) == set(bkeys)
    add("A1", "行数对账：产物==批清单==S0 批次",
        "三数相等（56）且双向差集空", a1,
        f"产物 {len(prof)} / 批清单 {len(bkeys)} / S0 批次 {len(read_csv(BATCH))}；"
        f"双向差集 {sorted(set(pkeys) ^ set(bkeys))}")

    # ---------- A2 零空值 ----------
    ten = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
           "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称"]
    empty = [(x["表英文名称"], c) for x in prof for c in ten if not (x[c] or "").strip()]
    add("A2", "零空值：十列全量非空", "空格 0",
        not empty, f"{len(prof)} 行 × {len(ten)} 列；空格 {len(empty)} {empty[:3]}")

    # ---------- A3 键唯一 ----------
    dup = [k for k, v in collections.Counter(pkeys).items() if v > 1]
    add("A3", "键唯一：物理键集合==行数", "重复 0",
        len(pkeys) == len(set(pkeys)) == EXPECTED_N and not dup,
        f"{len(prof)} 行 / {len(set(pkeys))} 唯一键；重复 {len(dup)}")

    # ---------- A4 枚举受控 ----------
    v6_bad = [x["表英文名称"] for x in prof if x["是否非业务表"] not in ("是", "否")]
    vg_bad = [x["表英文名称"] for x in prof if x["依据分级"] not in ("A", "B", "C")]
    add("A4", "枚举受控：是否非业务表/依据分级", "违例 0",
        not v6_bad and not vg_bad,
        f"违例 {len(v6_bad)}/{len(vg_bad)}；值域 {sorted({x['是否非业务表'] for x in prof})}/"
        f"{sorted({x['依据分级'] for x in prof})}")

    # ---------- A5 引用完整 ----------
    not_in_batch = [k for k in pkeys if k not in set(bkeys)]
    add("A5", "引用完整：产物键逐行回指批清单", "未命中 0",
        not not_in_batch, f"未命中 {len(not_in_batch)} {not_in_batch[:3]}")

    # ---------- A6 范围双向 ----------
    add("A6", "范围双向：产物键集==批清单键集", "超范围 0；缺口 0",
        set(pkeys) == set(bkeys) and len(pkeys) == EXPECTED_N,
        f"超范围 {len(set(pkeys) - set(bkeys))}；缺口 {len(set(bkeys) - set(pkeys))}")

    # ---------- A7 判定证据底稿 ----------
    ev = read_csv(EVID)
    ev_keys = {(x["表英文名称"], x["数据库名"]) for x in ev}
    ev_ok = (len(ev) == EXPECTED_N and ev_keys == set(bkeys)
             and all(x["BI根名"] and x["字段总数"] for x in ev))
    add("A7", "判定证据底稿完整（Bq2/Bq3/Bq4 回源载体）",
        "56 行且键集==批清单；BI根名/字段数字段非空",
        ev_ok, f"底稿 {len(ev)} 行；键集一致={ev_keys == set(bkeys)}；"
               f"空 BI 根 {sum(1 for x in ev if not x['BI根名'])}")

    # ---------- V6 互斥 ----------
    v6 = [x["表英文名称"] for x in prof
          if (x["是否非业务表"] == "是") != (x["所属BI业务项"] == "无（技术实现表）")]
    add("V6", "互斥：非业务=是 ⇔ BI=无（技术实现表）", "双向无一例外",
        not v6, f"违例 {len(v6)} {v6[:3]}")

    # ---------- V16 逐对同构统一 ----------
    fam = collections.defaultdict(list)
    for k in pkeys:
        fam[k[0]].append(k)
    v16 = []
    pairs = iso_pairs = 0
    pmap = {(x["表英文名称"], x["数据库名"]): x for x in prof}
    for n, ks in fam.items():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i], ks[j]
                pairs += 1
                if fields[a] == fields[b]:
                    iso_pairs += 1
                    ra = bi_root(pmap[a]["所属BI业务项"])
                    rb = bi_root(pmap[b]["所属BI业务项"])
                    if ra != rb or pmap[a]["是否非业务表"] != pmap[b]["是否非业务表"]:
                        v16.append((a, b, ra, rb))
    add("V16", "跨库同构逐对统一（BI 根名+业务性）", "同构对违例 0",
        not v16, f"同名对 {pairs}；同构对 {iso_pairs}；违例 {len(v16)} {v16[:2]}")

    # ---------- V17 同库同源系统唯一 ----------
    grp = collections.defaultdict(set)
    for x in prof:
        k = (x["表英文名称"], x["数据库名"])
        primary = sorted(ds[k].items(), key=lambda t: (-t[1], t[0]))[0][0]
        grp[(x["数据库名"], primary)].add(x["所属系统"])
    v17 = {k: v for k, v in grp.items() if len(v) > 1}
    add("V17", "同库同源系统唯一（主源驱动多名须留痕）", "多名组 0（或已留痕）",
        not v17, f"分组 {len(grp)}；多名组 {len(v17)} {list(v17)[:2]}")

    # ---------- Bq1 主语 ----------
    bad_subj = [(x["表英文名称"], x["一句话业务场景"][:12]) for x in prof
                if not any(x["一句话业务场景"].startswith(s) for s in SUBJECTS)]
    subj_dist = collections.Counter(
        next((s for s in SUBJECTS if x["一句话业务场景"].startswith(s)), "OTHER") for x in prof)
    add("Bq1", "主语五类硬规范", "违例 0；白名单岗位",
        not bad_subj, f"违例 {len(bad_subj)}；分布 {dict(subj_dist)}")

    # ---------- Bq2 BI 命名 ----------
    syswords = ("系统", "平台", "BI系统", "主题域")
    bad_bi = []
    for x in prof:
        bi = x["所属BI业务项"]
        k = (x["表英文名称"], x["数据库名"])
        names = x["表中文名称"] + " " + " ".join(c for _, c in fmeta[k] if c)
        toks = set()
        for seg in re.findall(r"[一-鿿]{2,}", re.sub(r"[（）]", "|", bi)):
            for i in range(len(seg) - 1):
                toks.add(seg[i:i + 2])
        toks = {t for t in toks if t not in ("信息", "数据", "明细", "记录", "业务", "财务")}
        if any(w in bi for w in syswords) or not any(t in names for t in toks):
            bad_bi.append((x["表英文名称"], bi))
    add("Bq2", "BI 命名规范（名词短语·非系统名·字段/表名可佐证）", "违例 0",
        not bad_bi, f"核查 {len(prof)}；违例 {len(bad_bi)} {bad_bi[:3]}")

    # ---------- Bq3 非业务判定字段形态证据 ----------
    bad_biz = []
    for x in prof:
        k = (x["表英文名称"], x["数据库名"])
        names = [c for _, c in fmeta[k] if c]
        m = sum(1 for c in names if METRIC.search(c))
        d = sum(1 for c in names if DATE.search(c))
        e = sum(1 for c in names if ENTITY.search(c))
        s = sum(1 for c in names if STATUS.search(c))
        business_shape = (m >= 1) or (s >= 1 and e >= 1) or (d >= 1 and e >= 1)
        if x["是否非业务表"] == "否" and not business_shape:
            bad_biz.append((x["表英文名称"], m, d, e, s))
    add("Bq3", "非业务判定须字段形态证据",
        "业务表均有 度量/状态流转/日期+主体 形态证据；违例 0",
        not bad_biz, f"业务表 {sum(1 for x in prof if x['是否非业务表']=='否')}；"
                     f"证据不足 {len(bad_biz)} {bad_biz[:2]}")

    # ---------- Bq4 场景句维度可回源 ----------
    bad_dim = []
    for x in prof:
        k = (x["表英文名称"], x["数据库名"])
        names = x["表中文名称"] + " " + " ".join(c for _, c in fmeta[k] if c)
        toks = set()
        for seg in re.findall(r"[一-鿿]{2,}", x["一句话业务场景"]):
            for i in range(len(seg) - 1):
                toks.add(seg[i:i + 2])
        hit = [t for t in toks if t in names and t not in STOP]
        if len(hit) < 3:
            bad_dim.append((x["表英文名称"], len(hit)))
    add("Bq4", "场景句维度可回源（句内≥3 个二字词命中字段/表中文名）", "违例 0",
        not bad_dim, f"核查 {len(prof)}；违例 {len(bad_dim)} {bad_dim[:3]}")

    # ---------- K1 键索引守恒 ----------
    k_s1 = {(r["表英文名称"], r["数据库名"]) for r in kidx if r["面"] == "S1"}
    k_s2 = {(r["表英文名称"], r["数据库名"]) for r in kidx if r["面"] == "S2"}
    new_keys = {r["表英文名称"] + "@" + r["数据库名"] for r in kidx if r["键来源"] == "未登记新增"}
    add("K1", "键守恒：S1/S2 面键集 ⊆ 批清单键集 ∪ 已登记新增",
        "零丢失·零未登记新增；两面各 56",
        k_s1 == set(bkeys) and k_s2 == set(bkeys) and not new_keys and len(kidx) == 112,
        f"S1 面 {len(k_s1)} / S2 面 {len(k_s2)} / 批清单 {len(bkeys)}；"
        f"未登记新增 {len(new_keys)}；索引行 {len(kidx)}")

    # ---------- C1 同族归并一致 ----------
    add("C1", "同族归并一致（BI 根名+业务性）", "同名族根名分裂 0",
        not v16, f"与 V16 同源：同名族 {sum(1 for n, ks in fam.items() if len(ks) > 1)} 组；违例 {len(v16)}")

    # ---------- S0B 链绑定 + 零漂移 ----------
    def git_clean(commit, path):
        return subprocess.run(["git", "-C", ROOT, "diff", "--quiet", commit, "--", path],
                              capture_output=True).returncode == 0
    s0_sys = read_csv(os.path.join(S0_DIR, "R1_系统清单_财务管理.csv"))
    s0_map = {(x["所属系统"], x["数据库名"]): int(x["表数"]) for x in s0_sys}
    prof_map = collections.Counter((x["所属系统"], x["数据库名"]) for x in prof)
    bind_ok = dict(prof_map) == s0_map
    s0_drift = git_clean(S0_COMMIT, "20261108_E2E_V2三轮/产物/R1")
    add("S0B", "S0 链绑定与输入基线零漂移",
        "逐（系统,库）表数与 S0 系统清单一致；S0 产物 @5f22875 无漂移",
        bind_ok and s0_drift,
        f"绑定一致={bind_ok}（{len(s0_map)} 组）；S0 零漂移={s0_drift}")

    # ---------- CMP V2 vs V1 三桶 ----------
    cls = collections.Counter(r["分类"] for r in cmp_rows)
    compared = [r for r in cmp_rows if r["范围"] == "比对列"]
    extra = [r for r in cmp_rows if r["范围"] == "非比对列"]
    cmp_ok = (len(compared) == EXPECTED_N * len(COMPARE_COLS)
              and len(extra) == EXPECTED_N * len(EXTRA_COMPARE_COLS)
              and cls.get("FAIL", 0) == 0)
    add("CMP", "V2 产物 vs V1 S12 同名产物（三桶）",
        "比对单元 448＋非比对列 280 全覆盖；FAIL=0",
        cmp_ok, f"比对单元 {len(compared)}；非比对列 {len(extra)}；分类 {dict(cls)}")

    # ---------- I2 E11 只读 ----------
    e11 = {
        "V1 S12 画像@1d80460": git_clean(V1_COMMIT, "20261107_E2E三轮测试/产物/R1/S12_画像_财务管理.csv"),
        "V1 S12 键索引@1d80460": git_clean(V1_COMMIT, "20261107_E2E三轮测试/产物/R1/S12_键索引_财务管理.csv"),
        "V1 S12 对比报告@1d80460": git_clean(V1_COMMIT, "20261107_E2E三轮测试/产物/R1/S12_期望对比报告_财务管理.csv"),
        "源@4884c9b": git_clean("4884c9b", "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx"),
        "域画像@6ab0e78": git_clean("6ab0e78", "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv"),
        "V1 批清单@292c2bc": git_clean(V1_BATCH_COMMIT, "20261107_E2E三轮测试/输入/R1_批清单.csv"),
    }
    add("I2", "E11 只读零旁损", "V1 S12 三件/源/域画像/V1 批清单均无漂移",
        all(e11.values()), "；".join(f"{k}={v}" for k, v in e11.items()))

    # ---------- BUD 上下文预算线 ----------
    declared = []
    # S0 链输入仅计 S0 域级档 7 件（不把本站正在生成的 S12 产物当输入，避免自引用重复计）
    s0_files = ["R1_L1L2建议_财务管理.csv", "R1_主业务场景清单_财务管理.csv",
                "R1_域级档_财务管理.md", "R1_库清单_财务管理.csv",
                "R1_期望对比报告_财务管理.csv", "R1_系统清单_财务管理.csv",
                "R1_语境词表_财务管理.csv"]
    in_tok = 0.0
    for f in s0_files:
        in_tok += token_est(os.path.join(S0_DIR, f))
    declared.append((f"S0 域级档 {len(s0_files)} 件", in_tok))
    extra_inputs = [
        os.path.join(TASK, "输入/R1_批清单.csv"),
        os.path.join(ROOT, "05_技能底稿/通用执行纪律.md"),
        os.path.join(ROOT, "04_知识/体系架构图/V3.2_升级条款.md"),
        "/home/knodo/multica_workspaces/belle-catal-7741f1d115a2/mul-111-cb3e14a5c8c2/workdir/.claude/skills/table-profile/SKILL.md",
    ]
    for p in extra_inputs:
        v = token_est(p)
        in_tok += v
        declared.append((os.path.basename(p), v))
    v1_tok = sum(token_est(os.path.join(V1_DIR, f)) for f in
                 ("S12_画像_财务管理.csv", "S12_键索引_财务管理.csv", "S12_期望对比报告_财务管理.csv"))
    out_tok = sum(token_est(p) for p in (PROF, KIDX, CMP, EVID, OUT_CSV, OUT_MD) if os.path.exists(p))
    total = in_tok + v1_tok + out_tok + FIXED_OVERHEAD
    per_table = total / EXPECTED_N
    over = per_table > TOKEN_BUDGET_LINE
    add("BUD", "上下文预算线（改进12；超线＝告警不拦截）",
        f"同口径可复算并与 S0 首采 {S0_TOKEN_BASE} 可比；超 {TOKEN_BUDGET_LINE} 即告警",
        per_table > 0,
        f"站上下文估算 {total:.0f} token / {EXPECTED_N} 表 = {per_table:.0f} token/表"
        f"（S0 首采 {S0_TOKEN_BASE}，Δ {per_table - S0_TOKEN_BASE:+.0f}）"
        + (f"；超线告警 ⚠️（矩阵型产物：728 单元对比报告＋56×13 画像）" if over else "；未超线 ✅"))

    # ---------- ART 产物集合（画像面）----------
    need = {"S12_画像_财务管理.csv", "S12_键索引_财务管理.csv", "S12_期望对比报告_财务管理.csv"}
    have = set(os.listdir(S0_DIR))
    missing = need - have
    add("ART", "画像面产物集合（补全面由 meta-completer 另出）",
        "S12 画像/键索引/对比报告 三件齐备",
        not missing, f"实有 {len(have)} 件（含 S0 7 件）；缺 {sorted(missing)}")

    all_pass = all(c[3] == "PASS" for c in checks)

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        w.writerows(checks)
    L = ["# R1-S1-2 自证件（画像面·table-profiler 签，5 列制）", "",
         "- 站：S1-2（十列表画像＋BI 业务项）｜域：财务管理｜批次：R1｜分工面：画像/主业务场景/BI",
         "- 规则版本：K16@49db911",
         f"- 输入基线：S0 域级档 @{S0_COMMIT}；批清单 @c6d34cb（md5=c5d9c7c5）",
         f"- 对照基线：V1 S12 三件 @{V1_COMMIT}（E11 只读）；源 @4884c9b；域画像 @6ab0e78",
         "- 补全面（注释/回源对账）：meta-completer 席；本件为联合自证件的画像面分签",
         f"- 总判定：**{'PASS' if all_pass else 'FAIL'}**（{sum(1 for c in checks if c[3]=='PASS')}/{len(checks)}）",
         "", "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for c in checks:
        L.append("| " + " | ".join(str(x).replace("|", "／") for x in c) + " |")
    L.append("")
    L.append("## 上下文预算线（改进12，与 S0 同口径）")
    L.append("")
    L.append("口径：token_est = CJK/1.5 + ASCII/4；站上下文 = S0 链输入（只读）＋声明输入件"
             "＋V1 对照件（只读）＋本批产物＋固定开销 3,000。")
    L.append("")
    L.append("| 项 | token |")
    L.append("|---|---|")
    for k, v in declared:
        L.append(f"| 输入：{k} | {v:.0f} |")
    L.append(f"| 输入：V1 S12 三件（只读对照） | {v1_tok:.0f} |")
    L.append(f"| 输出：本批产物与自证件 | {out_tok:.0f} |")
    L.append(f"| 固定开销 | {FIXED_OVERHEAD} |")
    L.append(f"| **合计 / ÷56 表** | **{total:.0f} / {per_table:.0f} token/表** |")
    L.append(f"| 预算线 {TOKEN_BUDGET_LINE}；S0 首采 {S0_TOKEN_BASE} | "
             f"{'未超线 ✅' if per_table <= TOKEN_BUDGET_LINE else '超线 ⚠️ 告警（不拦截）'} |")
    L.append("")
    if per_table > TOKEN_BUDGET_LINE:
        L.append("**超线告警与归因（改进12 首轮第二站观测）**：本站 token/表 约为 S0 首采的 "
                 f"{per_table / S0_TOKEN_BASE:.1f} 倍，主因是产物形态而非上下文膨胀——S0 为清单型（数十行），"
                 "S1-2 为矩阵型（56×13 画像 ＋ 728 单元对比报告），字符折算口径下天然更高。"
                 "建议：预算线按站型分档（清单型/矩阵型），或以「模型实际载入字符」替代「产物字符折算」口径；"
                 "本条作为首轮第二站观测点提交批末汇总。")
    L.append("")
    L.append("双跑 md5（PYTHONHASHSEED=0）：" + md5_txt)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(f"总判定 {'PASS' if all_pass else 'FAIL'} "
          f"({sum(1 for c in checks if c[3]=='PASS')}/{len(checks)})")
    for c in checks:
        print(f"  {c[0]} {c[3]} | {c[1]} | {c[4]}")
    print(f"上下文预算：{total:.0f} token / {EXPECTED_N} 表 = {per_table:.0f} token/表（S0 首采 {S0_TOKEN_BASE}）")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
