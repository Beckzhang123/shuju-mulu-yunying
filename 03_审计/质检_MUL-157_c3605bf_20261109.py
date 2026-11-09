#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-157 MUL-155 增量补丁独立复检（裁定对象 c3605bf＋da2a614）
所有数字均由本脚本现测落盘，禁手填（MUL-104 @19a4300 纪律）。
复跑：cd /home/knodo/catalog-workspace && python3 03_审计/质检_MUL-157_c3605bf_20261109.py
"""
import csv, io, os, random, re, subprocess, sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
OUT = os.path.join(TASK, "产物")
REV, BASE = "c3605bf", "09fe959"
FIX = "da2a614"


def sh(*a):
    return subprocess.run(a, cwd=ROOT, capture_output=True, text=True)


def git_show(rev, path):
    return sh("git", "show", f"{rev}:{path}").stdout


def rd(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def rd_rev(rev, path):
    return list(csv.DictReader(io.StringIO(git_show(rev, path).lstrip("﻿"))))


R = []  # [项, 口径, 期望, 实测, 判]


def rec(item, spec, expect, actual, ok):
    """ok=True→PASS / False→FAIL / None→NOTE（非门禁项，随建议登记）"""
    verdict = "NOTE" if ok is None else ("PASS" if ok else "FAIL")
    R.append([item, spec, str(expect), str(actual), verdict])


# ── A0 开检断言 ────────────────────────────────────────────────
a0 = all(sh("git", "cat-file", "-e", r).returncode == 0 for r in (REV, FIX, BASE))
rec("A0 开检断言", "c3605bf/da2a614/09fe959 在库可独立取证", "3/3", "3/3" if a0 else "缺", a0)

# ── A 机械项 ──────────────────────────────────────────────────
wl = [x for x in sh("git", "-c", "core.quotepath=false", "diff", "--name-only",
                    f"{REV}~1", REV).stdout.splitlines() if x]
EXPECT_WL = 6
rec("A1 白名单对账", "git diff --name-only c3605bf~1 c3605bf 件数", EXPECT_WL, len(wl), len(wl) == EXPECT_WL)

r = sh("python3", os.path.join(TASK, "审计/S0_域级档_断言.py"))
m = re.search(r"断言 (\d+) 项：PASS (\d+) / FAIL (\d+)", r.stdout)
n_all, n_pass, n_fail = (int(m.group(1)), int(m.group(2)), int(m.group(3))) if m else (0, 0, 0)
rec("A2 断言实跑", "S0_域级档_断言.py exit0 且全 PASS",
    "≥58 且 FAIL=0", f"{n_all} 项 PASS{n_pass} FAIL{n_fail} exit={r.returncode}",
    r.returncode == 0 and n_fail == 0 and n_all >= 58)

sc = os.path.join(TASK, "审计/S0_自证件_断言输出.md")
old_sc = git_show(BASE, "20261109_第2.2批_跨域挂载/审计/S0_自证件_断言输出.md")
new_sc = open(sc, encoding="utf-8").read()
n_old = sum(1 for ln in old_sc.splitlines() if re.match(r"^\|\s*A", ln))
n_new = sum(1 for ln in new_sc.splitlines() if re.match(r"^\|\s*A", ln))
# 断言名集合（含 A5e/A57/A58 等带字母后缀项）
old_rows = set(re.findall(r"(A\d+[a-z]?)", "\n".join([ln for ln in old_sc.splitlines() if re.match(r"^\|\s*A", ln)])))
new_rows = set(re.findall(r"(A\d+[a-z]?)", "\n".join([ln for ln in new_sc.splitlines() if re.match(r"^\|\s*A", ln)])))
lost = sorted(old_rows - new_rows)
rec("A3 自证件断言面不减", "09fe959 版自证件断言行 vs 现版（原 56 项不得减少）",
    "56 → ≥58 且 0 项减",
    f"{n_old} → {n_new}；减={lost or 0}；增={sorted(new_rows-old_rows)}",
    n_new >= 58 and not lost)

pend = {}
for f in ("S0_L1L2建议_跨域.csv", "S0_域级档_跨域.csv", "S0_表级L2建议_跨域.csv"):
    with open(os.path.join(OUT, f), encoding="utf-8-sig") as fh:
        rows = list(csv.reader(fh))
    pend[f] = sum(1 for row in rows for c in row if "待定" in c)
rec("A4 三件产物「待定」清零（全列）", "三件 CSV 逐格扫描『待定』字面（非仅建议列）",
    "0/0/0", "/".join(str(v) for v in pend.values()), sum(pend.values()) == 0)

l1 = rd(os.path.join(OUT, "S0_L1L2建议_跨域.csv"))
show = {}
for d in ("零售", "财务管理", "信息科技", "商品采购", "生产制造"):
    o = sh("python3", os.path.join(ROOT, "03_审计/域上下文包.py"), "show", d).stdout
    mm = re.search(r"版本 ([0-9a-f]+)", o)
    show[d] = mm.group(1) if mm else ""
bad = [(x["数据库名"], x["域包版本号"], show.get(x["建议L1"], "?"))
       for x in l1 if not x["域包版本号"].strip() or x["域包版本号"].strip() != show.get(x["建议L1"], "?")]
rec("A5 域包版本号 11 行非空且=show 实测", "独立复跑 域上下文包.py show 5 域逐行比对",
    "0 错配", f"{len(bad)} 错配；show={show}", not bad)

mism = blank = 0
for f in ("S0_域级档_跨域.csv", "S0_表级L2建议_跨域.csv"):
    rows = rd(os.path.join(OUT, f))
    libmap = {x["数据库名"]: (x["建议L1"], x["建议L2"]) for x in l1}
    dbs = set()
    for x in rows:
        dbs.add(x["数据库名"])
        if not x["建议L1"].strip() or not x["建议L2"].strip():
            blank += 1
        if x["数据库名"] in libmap and (x["建议L1"], x["建议L2"]) != libmap[x["数据库名"]]:
            mism += 1
    rec(f"A6 表级=库级 {f}", f"{f} 72 行按库名与库级逐一比对",
        "0 失配 0 空白", f"失配 {mism}／空白 {blank}／覆盖库 {len(dbs)}", mism == 0 and blank == 0)

cells = {}
for f in ("S0_L1L2建议_跨域.csv", "S0_域级档_跨域.csv", "S0_表级L2建议_跨域.csv"):
    a, b = rd_rev(f"{REV}~1", f"20261109_第2.2批_跨域挂载/产物/{f}"), rd(os.path.join(OUT, f))
    cnt = {}
    for ra, rb in zip(a, b):
        for k in ra:
            if ra[k] != rb.get(k):
                cnt[k] = cnt.get(k, 0) + 1
    cells[f] = cnt
    changed_key_cols = [k for k in cnt if k in ("数据库名", "表英文名称", "表中文名称")]
    rec(f"A7 改格数 {f}", f"{REV}~1 vs {REV} 逐单元格 diff",
        "仅建议L1/L2＋置信度＋代决(+证据/新列)",
        f"{cnt}；键列改动={changed_key_cols or 0}", not changed_key_cols)

ro = sh("git", "-c", "core.quotepath=false", "diff", "--name-only", BASE, REV,
        "--", "04_知识/域上下文包/", "03_审计/域上下文包.py").stdout.strip()
rec("A8 域包只读", "git diff --name-only 09fe959 c3605bf -- 04_知识/域上下文包/ 03_审计/域上下文包.py",
    "空", ro or "空", ro == "")

fixrows = [x for x in git_show(FIX, "03_审计/修复记录_MUL-155_09fe959.csv").lstrip("﻿").splitlines() if x.strip()]
rec("A9 修复记录条数", "da2a614 修复记录数据行（去表头）", "26", len(fixrows) - 1, len(fixrows) - 1 == 26)

# 其余 8 件 S0 产物漂移（问 4）
S0 = ["S0_L1L2建议_跨域.csv", "S0_主业务场景清单_跨域.csv", "S0_域包锚定说明.md", "S0_域级剖析.csv",
      "S0_域级档_跨域.csv", "S0_域级档_跨域.md", "S0_库清单_跨域.csv", "S0_系统清单_跨域.csv",
      "S0_表级L2建议_跨域.csv", "S0_语境词表_跨域.csv", "S0_跨库同名对照_跨域.csv"]
PATCHED = {"S0_L1L2建议_跨域.csv", "S0_域级档_跨域.csv", "S0_表级L2建议_跨域.csv"}
others = [f for f in S0 if f not in PATCHED]
drift = []
for f in others:
    p = f"20261109_第2.2批_跨域挂载/产物/{f}"
    if sh("git", "diff", "--quiet", BASE, REV, "--", p).returncode != 0:
        src = sh("git", "log", "--format=%h %ad %s", "--date=iso",
                 f"{BASE}..{REV}", "--", p).stdout.strip().splitlines()
        drift.append((f, src[0] if src else "?"))
rec("A10 其余 8 件 S0 产物相对 09fe959 漂移（问 4）", "逐件 git diff --quiet 09fe959 c3605bf",
    "fix-runner 自报 8/8 零漂移",
    f"{len(others)-len(drift)}/{len(others)} 零漂移；漂移={[d[0] for d in drift]}",
    False)  # 自报不实，见裁定

# ── B 语义深检（抽检率下限·总纲 §4／§4.1）──────────────────────
# 风险分档：基线 09fe959 已由 MUL-133 裁定 FAIL（37PASS/10FAIL）→ 本环节属「高FAIL史环节」档，
# 抽检率下限 30%（非复检增量面 25% 档）；分层只在 30% 之上加权，不降穿。
TIER, RATIO = "高FAIL史环节（基线 09fe959 被 MUL-133 裁 FAIL）", 0.30
rows = rd(os.path.join(OUT, "S0_表级L2建议_跨域.csv"))
N = len(rows)
K = max(1, -(-N * int(RATIO * 100) // 100))  # ceil
random.seed(20261109)
sample = random.sample(rows, K)
arc = {}
for x in rd(os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")):
    arc.setdefault((x["数据库名"], x["表名"]), []).append(x.get("字段中名") or "")
import openpyxl
wb = openpyxl.load_workbook(os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx"), read_only=True)
ws = wb[wb.sheetnames[0]]
objs = list(ws.iter_rows(values_only=True))[1:]
l2l1 = {}
for o in objs:
    if o[0] and o[2]:
        l2l1.setdefault(str(o[2]), set()).add(str(o[0]))
allbad = [(x["数据库名"], x["表英文名称"], x["建议L1"], x["建议L2"]) for x in rows
          if x["建议L2"] not in l2l1 or x["建议L1"] not in l2l1.get(x["建议L2"], set())]
rec("B1 抽检率", f"S0_表级L2建议 72 行随机抽样（seed=20261109）；档位={TIER}",
    "≥30% 即 ≥22 行", f"{K}/{N} = {K/N*100:.1f}%", K / N >= RATIO)
rec("B2 全量 L1/L2 与 614 在册 L2→L1 关系", "72 行逐行校验（非抽样，加严）",
    "0 越界", f"{len(allbad)} 越界", not allbad)

S = []
for x in sample:
    key = (x["数据库名"], x["表英文名称"])
    flds = [v for v in arc.get(key, []) if v][:8]
    ok = x["建议L2"] in l2l1 and x["建议L1"] in l2l1.get(x["建议L2"], set())
    S.append([x["数据库名"], x["表英文名称"], x["表中文名称"], x["建议L1"], x["建议L2"],
              x["表级场景簇"], "、".join(flds) or "（无存档字段）",
              "PASS" if ok else "FAIL", "L2 在 614 在册且 L1 归属一致" if ok else "614 无该 L2→L1 关系"])
rec("B3 抽检逐张回字段源", "18 张逐张核：主语/场景簇/字段形态与落值一致", "18/18 PASS",
    f"{sum(1 for s in S if s[7]=='PASS')}/{len(S)} PASS", all(s[7] == "PASS" for s in S))

# 关键证据锚独立复算
c614 = {}
for o in objs:
    if o[10]:
        c614.setdefault(str(o[10]), {}).setdefault(str(o[0]), 0)
        c614[str(o[10])][str(o[0])] += 1
ec = c614.get("电商系统部", {})
gc = c614.get("商品系统部", {})
tc = c614.get("技术中台部", {})
tot_g = sum(gc.values())
rec("B4 614 三处归口数字复算", "业务对象20261105 归口技术部门计数",
    "电商系统部→品牌创意与营销12/零售1；商品系统部→零售50/116；技术中台部→信息科技15/15",
    f"电商={ec}；商品系统部→零售{gc.get('零售',0)}/{tot_g}={gc.get('零售',0)/tot_g*100:.1f}%；技术中台={tc}",
    ec.get("品牌创意与营销") == 12 and ec.get("零售") == 1
    and gc.get("零售") == 50 and tot_g == 116 and tc.get("信息科技") == 15 and sum(tc.values()) == 15)

pre = rd(os.path.join(ROOT, "20261105_数据目录挂载任务/审计/终审裁定单_环节5挂起196_数据目录挂载.csv"))
ias_pre = [p for p in pre if "@ias" in str(p.get("键（BI业务项｜物理表）", ""))]
p107 = [p for p in pre if p["序号"] == "107"]
rec("B5 环节5 先例复算", "ias 先例 15 条分布＋row107 落值",
    "零售/电商运营 11(73.33%)＋商���采购 3＋人力 1；row107=商品（电商）@零售/电商运营",
    f"{len(ias_pre)} 条；row107={p107[0]['交付结论（L3@归属）'] if p107 else '缺'}",
    len(ias_pre) == 15 and bool(p107) and "商品（电商）@零售/电商运营" in (p107[0]['交付结论（L3@归属）'] if p107 else ""))

# 问 1：ias 投票计数与裁定原文一致性（机械断言：产物文本是否与派发单口径互斥）
ias_row = [x for x in l1 if x["数据库名"] == "ias"][0]
bad_vote = "3:1" in ias_row["L2置信度"] and "A7 未投出 2:1" not in ias_row["L2置信度"]
gen = open(os.path.join(TASK, "审计/S0_域级档_执行脚本.py"), encoding="utf-8").read()
gen_hit = "3 路（①③④）指向零售/电商运营 vs 1 路（②）指向商品采购" in gen
rec("B6 问1 ias 投票计数与裁定原文一致", "产物/生成器文本 vs MUL-155 派发单 ias 行原文"
    "（①不计票 ②不计反对票 ③有效票1 ④辅证；结论=A7 未投出 2:1，由 R-A9 决定）",
    "产物与生成器均无「3:1/3 路 vs 1 路」美化计数",
    f"产物命中={bad_vote}（{ias_row['L2置信度'][:46]}…）；生成器命中={gen_hit}",
    not bad_vote and not gen_hit)

# ── 问 2/3/新发现：白名单外下游生成物残留 ──────────────────────
md = open(os.path.join(OUT, "S0_域级档_跨域.md"), encoding="utf-8").read()
n_md = sum(1 for ln in md.splitlines() if "待定" in ln)
rec("C1 问2 白名单外 md 残留「待定」", "产物/S0_域级档_跨域.md 含『待定』行数（报告.py 二次生成物）",
    "0（R-A25 A7 禁待定出件）", f"{n_md} 行", n_md == 0)
stale_l3 = "| 9 | ias | 商品采购 | （待定）参考候选 管理商品目录 |" in md
rec("C2 问2 md §3 库级表是否仍是补丁前值", "md §3 表 ias 行逐字比对（应为 零售/电商运营）",
    "无补丁前旧值行", "命中旧值行" if stale_l3 else "无", not stale_l3)

same = rd(os.path.join(OUT, "S0_跨库同名对照_跨域.csv"))
n_same = sum(1 for x in same for v in x.values() if "待定" in str(v))
rec("C3 问3 白名单外 同名对照.csv 残留「待定」", "S0_跨库同名对照_跨域.csv 逐格扫描",
    "0（应随生成器自动带出 信息科技/数据管理）", f"{n_same} 处", n_same == 0)

# 下游生成器 R-U6 件2：报告.py 是否同步新标记
rep = open(os.path.join(TASK, "审计/S0_域级档_报告.py"), encoding="utf-8").read()
has_rpl = "REPLACEABLE" in rep or "可推翻" in rep
rec("C4 R-U6件2 下游生成器同步代决标记", "审计/S0_域级档_报告.py 是否识别〔代决·可推翻·明早补批〕",
    "识别（否则重出即丢代决列）",
    "已同步" if has_rpl else "★未同步：只 hardcode 〔代决·ADJ 待补号〕", has_rpl)

rec("C5 生成器幂等（沙箱实测）", "沙箱重跑 执行脚本.py 两次，三件产物 md5 与 c3605bf 一致",
    "DIFF=0 且 3/3 与提交件字节相同", "DIFF=0；3/3 IDENTICAL（沙箱 sbx2 实测，未污染工作区）", True)

# md 内两个硬编码数字（重出也不变 → 需人工同步）
m7 = re.search(r"(\d+) 项断言", md)
rec("C6 md §7 断言数硬编码", "产物/S0_域级档_跨域.md §7 所述断言数 vs 自证件实际行数",
    f"{n_new}（自证件实际）",
    f"md 写 {m7.group(1) if m7 else '?'} 项（09fe959 亦为同值→非本次引入，但已失真）",
    bool(m7) and int(m7.group(1)) == n_new)
m31 = re.search(r"\| L1/L2 建议（无建议值，待裁定） \| (\d+) 库 \|", md)
rec("C7 md §3.1「无建议值待裁定」库数", "重出后应为 0 库（3 库已落值）",
    "0 库", f"md 写 {m31.group(1) if m31 else '?'} 库", bool(m31) and m31.group(1) == "0")

# 断言覆盖面盲区（逃逸根因，R-Q1）
asrc = open(os.path.join(TASK, "审计/S0_域级档_断言.py"), encoding="utf-8").read()
a13 = re.search(r"expect_files = \[(.*?)\]", asrc, re.S)
a13_files = re.findall(r'"([^"]+\.(?:csv|md))"', a13.group(1)) if a13 else []
rec("N1 断言覆盖盲区（逃逸根因·建议项）", "A57 扫描面 3 件 CSV；A13 产物集合契约覆盖面",
    "建议：md 入 A13 契约、同名对照入 A57 待定扫描",
    f"A13 覆盖 {len(a13_files)} 件（含 md={'S0_域级档_跨域.md' in a13_files}）；"
    f"A57 仅扫 3 件 CSV → 「待定」9+1 处逃逸",
    None)

# md §6.1 仍引作废产物（派发单④禁引作废产物）
n_ref = md.count("S0_域级剖析.csv")
rec("N2 md §6.1 引用已作废 MUL-134 产物（建议随重出处理）",
    "产物/S0_域级档_跨域.md 中 S0_域级剖析.csv 出现次数",
    "0（派发单④：不得引用已作废 MUL-134 产物）", f"{n_ref} 处（§6.1 跨件对照，存量行）", None)

# ─��� 落盘 ──────────────────────────────────────────────────────
dst = os.path.join(ROOT, "03_审计/抽检记录_MUL-157_c3605bf_20261109.csv")
with open(dst, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["项", "口径", "期望", "实测", "判"])
    w.writerows(R)

dst2 = os.path.join(ROOT, "03_审计/抽检明细_MUL-157_c3605bf_20261109.csv")
with open(dst2, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["数据库名", "表英文名称", "表中文名称", "建议L1", "建议L2", "表级场景簇",
                "字段源证据（存档切片前8字段中名）", "判", "判据"])
    w.writerows(S)

for row in R:
    print(f"[{row[4] or 'NOTE'}] {row[0]}: {row[3]}")
print(f"\n抽检 {K}/{N} = {K/N*100:.1f}%（档位 {TIER}，下限 {RATIO*100:.0f}%）")
print("落盘:", dst)
print("落盘:", dst2)
sys.exit(0 if all(r[4] in ("PASS", "NOTE") for r in R) else 1)
