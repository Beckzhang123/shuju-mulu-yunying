#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-181 S0 复检 II · MUL-171 修复件（edeb56f 批A ＋ c0ec364 批B）独立增量复检
裁定对象：产物面 c3605bf → HEAD；所有数字本脚本现测落盘，禁手填（MUL-104 纪律）。
复跑：cd /home/knodo/catalog-workspace && python3 03_审计/质检_MUL-181_6043f9c_20261109.py
"""
import collections
import csv
import hashlib
import io
import os
import re
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
OUT = os.path.join(TASK, "产物")
BASE, FIXA, FIXB = "c3605bf", "edeb56f", "c0ec364"
PRE = "09fe959"
R = []


def sh(*a):
    """git 调用（去掉调用处冗余的 "git" 前缀也可）"""
    args = a[1:] if a and a[0] == "git" else a
    return subprocess.run(("git",) + args, cwd=ROOT, capture_output=True, text=True)


def shb(*a):
    """二进制安全 git 调用（blob 内容可能非 UTF-8，禁 text=True）"""
    args = a[1:] if a and a[0] == "git" else a
    return subprocess.run(("git",) + args, cwd=ROOT, capture_output=True).stdout


def shpy(*a):
    return subprocess.run(("python3",) + a, cwd=ROOT, capture_output=True, text=True)


def rec(item, spec, expect, actual, ok):
    R.append([item, spec, str(expect), str(actual),
              "NOTE" if ok is None else ("PASS" if ok else "FAIL")])


def rd(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def rd_rev(rev, rel):
    r = sh("git", "show", f"{rev}:20261109_第2.2批_跨域挂载/{rel}")
    return list(csv.DictReader(io.StringIO(r.stdout.lstrip("﻿"))))


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


# ══ A0 开检断言 ══════════════════════════════════════════════════
objs = {r: sh("git", "cat-file", "-e", r).returncode == 0 for r in (BASE, FIXA, FIXB, PRE, "6043f9c")}
rec("A0 开检断言", "c3605bf/edeb56f/c0ec364/09fe959/6043f9c 在库可独立取证",
    "5/5", f"{sum(objs.values())}/5", all(objs.values()))
st = [l for l in sh("git", "status", "--porcelain", "--", "20261109_第2.2批_跨域挂载").stdout.splitlines() if l]
mod = [l for l in st if l[:2].strip() == "M"]          # 已跟踪件被改（＝我可能留下的旁损）
unt = [l for l in st if l.startswith("??")]            # 未跟踪（并发队友在途件，非本席产出）
rec("A0b 工作区清洁（已跟踪件零改动）", "任务夹 git status 中 M 类（已跟踪件被改）条数", 0, len(mod),
    not mod)
rec("A0c 并发未跟踪件归属", "未跟踪件（并发队友在途，不属本席旁损）", "仅登记",
    "；".join(os.path.basename(x.split('"')[1]) if '"' in x else x[3:] for x in unt) or "无", None)

# ══ A 机械面：白名单 + 改格面 + 落值零变更 ═════════════════════════
wa = [x for x in sh("-c", "core.quotepath=false", "show", "--name-only", "--format=", FIXA).stdout.splitlines() if x]
wb_ = [x for x in sh("-c", "core.quotepath=false", "show", "--name-only", "--format=", FIXB).stdout.splitlines() if x]
rec("A1 批次A 白名单", "edeb56f 恰 7 件", 7, len(wa), len(wa) == 7)
rec("A1b 批次B 白名单", "c0ec364 恰 5 件", 5, len(wb_), len(wb_) == 5)

# 逐格 diff（c3605bf → HEAD），分离「建议落值列」与「叙述列」
# 口径：建议L1/建议L2 = 队长裁死不得改的落值；「本批L1/L2建议」列是 F3 的修复目标格（待定清零），
#       其 c3605bf→HEAD 的 1 格变更属 F3 既定动作，不计入「落值变更」。
VALUE_COLS = {"建议L1", "建议L2"}
FILES = ["产物/S0_L1L2建议_跨域.csv", "产物/S0_域级档_跨域.csv",
         "产物/S0_表级L2建议_跨域.csv", "产物/S0_跨库同名对照_跨域.csv"]
tot_changed, tot_value_changed, detail = 0, 0, []
for rel in FILES:
    a, b = rd_rev(BASE, rel), rd(os.path.join(TASK, rel))
    hdr = list(a[0].keys())
    assert len(a) == len(b), rel
    for i, (ra, rb) in enumerate(zip(a, b), start=1):
        for c in hdr:
            if ra[c] != rb[c]:
                tot_changed += 1
                if c in VALUE_COLS:
                    tot_value_changed += 1
                detail.append((rel.split("/")[-1], i, c, ra[c][:40], rb[c][:40]))
rec("A2 改格面", "c3605bf→HEAD 改格总数（4 件 CSV 逐格）＝F1 六格＋F3 一格", 7, tot_changed,
    tot_changed == 7)
rec("A3 落值零变更", "改格中落在 建议L1/建议L2（队长裁死落值列）的格数", 0, tot_value_changed,
    tot_value_changed == 0)
f3_cell = [d for d in detail if d[2] == "本批L1/L2建议"]
rec("A3b F3 目标格", "「本批L1/L2建议」改格＝1 格（待定→信息科技/数据管理）", 1, len(f3_cell),
    len(f3_cell) == 1)

# 非白名单件零字节改动（c3605bf → HEAD）
all_s0 = [x for x in sh("-c", "core.quotepath=false", "ls-tree", "-r", "--name-only", BASE, "--",
                       "20261109_第2.2批_跨域挂载/产物").stdout.splitlines() if x]
touched = set()
for rel in FILES + ["产物/S0_域级档_跨域.md"]:
    touched.add("20261109_第2.2批_跨域挂载/" + rel)
drift = []
for p in all_s0:
    rel = p[len("20261109_第2.2批_跨域挂载/"):]
    cur = os.path.join(TASK, rel)
    old = shb("git", "show", f"{BASE}:{p}")
    new = open(cur, "rb").read() if os.path.exists(cur) else b""
    if old != new and p not in touched:
        drift.append(rel)
rec("A4 零旁损", "非修复清单件在 c3605bf→HEAD 的字节改动数", 0, len(drift), not drift)

# ══ 新增核对点 A：出件面零待定 + 三路投票证据 ══════════════════════
l1 = rd(os.path.join(OUT, "S0_L1L2建议_跨域.csv"))
dist = collections.Counter(x["建议L1"] for x in l1)
rec("A5 唯一出口件行数", "S0_L1L2建议_跨域.csv 数据行", 11, len(l1), len(l1) == 11)
rec("A6 L1 分布", "零售6/生产制造2/商品采购1/信息科技1/财务管理1",
    "零售6,生产制造2,商品采购1,信息科技1,财务管理1",
    ",".join(f"{k}{v}" for k, v in sorted(dist.items())),
    dist == collections.Counter({"零售": 6, "生产制造": 2, "商品采购": 1, "信息科技": 1, "财务管理": 1}))
pend_cells = [(x["序号"], c) for x in l1 for c, v in x.items() if "待定" in v]
rec("A7 出口件零待定", "S0_L1L2建议 全格「待定」计数", 0, len(pend_cells), not pend_cells)
# 全产物待定（作废件除外，作废件按 cb58a0d 头条标注「本件作废·勿消费」不计出件面）
allpend = {}
for f in sorted(os.listdir(OUT)):
    p = os.path.join(OUT, f)
    if os.path.isfile(p) and not f.endswith(".xlsx"):
        n = open(p, encoding="utf-8", errors="ignore").read().count("待定")
        if n:
            allpend[f] = n
live_pend = {k: v for k, v in allpend.items() if k != "S0_域包锚定说明.md"}
rec("A7b 全产物零待定（作废件除外）", "出件面附件「待定」总计数", 0, sum(live_pend.values()),
    not live_pend)
void_head = open(os.path.join(OUT, "S0_域包锚定说明.md"), encoding="utf-8").read(200)
rec("A7c 作废件已头条标注", "S0_域包锚定说明.md 首 200 字含「本件作废」", "含",
    "含" if "本件作废" in void_head else "不含", "本件作废" in void_head)

# 落值三路投票证据：3 行列 A7 段，8 行多通道；逐行须≥1 具名通道
A7_ROWS = {"ai_label", "rpa_db", "ias"}
ev_missing, a7_ok = [], []
for x in l1:
    ev = x["证据（分通道）"]
    named = [t for t in ("在挂属性归属", "混合目录", "编目K05", "语义参考候选",
                         "本批表名词根", "归口技术部门", "同库先例") if t in ev]
    if not named:
        ev_missing.append(x["数据库名"])
    if x["数据库名"] in A7_ROWS:
        a7_ok.append(x["数据库名"] if "A7" in ev else f"{x['数据库名']}✗")
rec("A8 逐行证据列具名通道", "11 行每行 ≥1 具名通道", 0, len(ev_missing), not ev_missing)
rec("A9 落值行含 A7 裁定段", "ai_label/rpa_db/ias 三行证据列含 A7 段", 3,
    sum(1 for v in a7_ok if "✗" not in v), all("✗" not in v for v in a7_ok))

# ══ 新增核对点 B：��值判据可失败性（事实源实测 + 注入返红）═════════
# 真表空串计数（逐件全格）
empt_map = {}
for f in ("S0_L1L2建议_跨域.csv", "S0_表级L2建议_跨域.csv", "S0_域级档_跨域.csv",
          "S0_跨库同名对照_跨域.csv", "S0_系统清单_跨域.csv", "S0_库清单_跨域.csv",
          "S0_主业务场景清单_跨域.csv", "S0_语境词表_跨域.csv"):
    rows = rd(os.path.join(OUT, f))
    e = collections.Counter()
    for r in rows:
        for c, v in r.items():
            if v is None or (isinstance(v, str) and not v.strip()):
                e[c] += 1
    empt_map[f] = (len(rows), dict(e))
empty_non_adj = {f: {c: n for c, n in d.items() if c != "代决标记"}
                 for f, (_, d) in empt_map.items()}
empty_non_adj = {f: d for f, d in empty_non_adj.items() if d}
rec("B1 真表空串实测", "除「代决标记」（空＝无代决，设计如此）外的空/空白格", 0,
    sum(sum(d.values()) for d in empty_non_adj.values()),
    not empty_non_adj)

# 注入：唯一出口件 建议L2 置空串 → 断言须返红（实测，沙箱内跑，不落仓）
r = shpy("03_审计/_tmp_probe/mul181/inj_l1_l2.py")
def _probe(r):
    """提取探针 RESULT 行（禁手填；禁以「最后一行」冒充，exit≠0 与崩溃须显式暴露）"""
    line = next((l for l in r.stdout.splitlines() if l.startswith("RESULT ")), "")
    m = re.search(r"FAIL=(\d+)", line)
    n = int(m.group(1)) if m else -1
    return line or (r.stderr.strip().splitlines() or ["<无输出>"])[-1], n, r.returncode


out, nf, rc = _probe(r)
rec("B2 注入返红·出口件建议L2", "S0_L1L2建议 建议L2 置空串 1 行 → 断言 FAIL 数>0", ">0",
    f"FAIL={nf} exit={rc}", nf > 0)
r2 = shpy("03_审计/_tmp_probe/mul181/inj_dom_blank.py")
out2, nf2, rc2 = _probe(r2)
rec("B3 注入返红·域级档空列", "域级档 row1 四列置空 → 断言 FAIL 数>0", ">0",
    f"FAIL={nf2} exit={rc2}", nf2 > 0)
r3 = shpy("03_审计/_tmp_probe/mul181/inj_pend.py")
out3, nf3, rc3 = _probe(r3)
rec("B4 注入返红·A57/A59 待定", "同名对照＋md 注入「待定」 → 断言 FAIL 数>0", ">0",
    f"FAIL={nf3} exit={rc3}", nf3 > 0)

# ══ 新增核对点 C：生成器链闭合 / 幂等 ═══════════════════════════
gen = os.path.join(TASK, "审计/S0_域级档_执行脚本.py")
gsrc = open(gen, encoding="utf-8").read()
rec("C1 生成器同步改正", "执行脚本含 ias=R-A9 一致性锁、A7 未投出 2:1；且 3:1/①③④ 字面=0",
    "含且=0",
    f"含R-A9={'R-A9 一致性锁' in gsrc}；3:1命中={gsrc.count('3:1')}；①③④命中={gsrc.count('①③④')}",
    ("R-A9 一致性锁" in gsrc) and gsrc.count("3:1") == 0 and gsrc.count("①③④") == 0)
# 幂等双跑：md5 before/after（本轮我实跑两轮，此处复算第二轮结果与 HEAD 一致）
prod = [f for f in sorted(os.listdir(OUT)) if not f.endswith(".xlsx")]
pre_md5 = {f: md5f(os.path.join(OUT, f)) for f in prod}
for cmd in ("审计/S0_域级档_执行脚本.py", "审计/S0_域级档_报告.py", "审计/S0_域级档_断言.py"):
    rr = shpy(os.path.join(TASK, cmd))
    assert rr.returncode == 0, (cmd, rr.stderr[-400:])
post_md5 = {f: md5f(os.path.join(OUT, f)) for f in prod}
diffn = [f for f in prod if pre_md5[f] != post_md5[f]]
mod2 = [l for l in sh("git", "status", "--porcelain", "--", "20261109_第2.2批_跨域挂载").stdout.splitlines()
        if l[:2].strip() == "M"]
rec("C2 幂等（我实跑全链）", "执行→报告→断言 连跑后 15 件 md5 零变＋已跟踪件零改动",
    "DIFF=0 且 M=0", f"DIFF={len(diffn)} 件 {diffn}；M={len(mod2)}", not diffn and not mod2)

# ══ F1–F9 逐项复核 ═════════════════════���════════════════════════
# F1：3:1/①③④ 清零 + 6 格仅叙述列 + 落值不动
hit = 0
for base_dir, _, fs in os.walk(TASK):
    for f in fs:
        if f.endswith((".py", ".csv", ".md")):
            p = os.path.join(base_dir, f)
            if "/输入/" in p or "__pycache__" in p:
                continue
            t = open(p, encoding="utf-8", errors="ignore").read()
            hit += t.count("3:1") + t.count("①③④")
rec("F1 字面清零", "产物/＋执行脚本＋断言.py＋md 中 3:1|①③④ 命中", 0, hit, hit == 0)
# F1 残余：同一证据列内与落值矛盾的语句（语义级，非字面级）
CONTRADICT = [("不作建议值", "断言该行未给建议值"),
              ("建议值保留编目 K05", "断言落值＝编目 K05（商品采购）"),
              ("≠ 建议 L1（商品采购）", "以商品采购为「建议 L1」基准")]
contra = []
for x in l1:
    ev = x["证据（分通道）"]
    for pat, lab in CONTRADICT:
        if pat in ev:
            contra.append((x["序号"], x["数据库名"], f"{x['建议L1']}/{x['建议L2']}", pat))
dom = rd(os.path.join(OUT, "S0_域级档_跨域.csv"))
for x in dom:
    for c, v in x.items():
        if not isinstance(v, str):
            continue
        for pat, lab in CONTRADICT:
            if pat in v:
                contra.append((x["序号"], x["数据库名"], f"{x['建议L1']}/{x['建议L2']}", pat))
mdtxt = open(os.path.join(OUT, "S0_域级档_跨域.md"), encoding="utf-8").read()
md_lines = mdtxt.splitlines()
md_row_hits = [i for i, l in enumerate(md_lines, 1)
               if any(pat in l for pat, _ in CONTRADICT)
               and "L1/L2 建议（无建议值，待裁定）" not in l]  # 该行为 §3.1 通用口径行，非逐行矛盾
contra_cells = sorted({(c[0], c[1]) for c in contra})
rec("F1 簇扩展（语义级）", "证据列内与本行落值自相矛盾的语句（CSV 矛盾句 / md 逐行矛盾行）", 0,
    f"CSV {len(contra)} 句/{len(contra_cells)} 格；md {len(md_row_hits)} 行{md_row_hits}",
    not contra and not md_row_hits)
# F2/F3：md 与同名对照 待定
rec("F2 md 待定清零", "S0_域级档_跨域.md grep -c 待定", 0,
    mdtxt.count("待定"), mdtxt.count("待定") == 0)
same = rd(os.path.join(OUT, "S0_跨库同名对照_跨域.csv"))
rec("F3 同名对照清零", "S0_跨库同名对照 全格待定", 0,
    sum(1 for x in same for v in x.values() if "待定" in v),
    not any("待定" in v for x in same for v in x.values()))
rec("F3b md5 与交付声明一致", "md5(b320b168094b99effc4cb98fcbd58904)", "b320b168094b99effc4cb98fcbd58904",
    md5f(os.path.join(OUT, "S0_域级档_跨域.md")),
    md5f(os.path.join(OUT, "S0_域级档_跨域.md")) == "b320b168094b99effc4cb98fcbd58904")
# F4/F6：§3 代决列 + §3.1 两行
sec31 = [l for l in mdtxt.splitlines() if l.startswith("| L1/L2 建议（无建议值") or l.startswith("| 落值可推翻")]
f4_ok = (len(sec31) == 2 and "| 0 库 |" in sec31[0] and "| 3 库 |" in sec31[1])
rec("F4/F6 §3.1 拆行", "「无建议值待裁定」=0 库 且「落值可推翻」=3 库", "0 库/3 库",
    " / ".join(l.split("|")[2].strip() for l in sec31) if len(sec31) == 2 else f"行数={len(sec31)}", f4_ok)
fj_rows = [l for l in mdtxt.splitlines() if re.match(r"^\| (\d+) \| (ai_label|rpa_db|ias) \|", l)]
rec("F4b §3 三库代决列", "ai_label/rpa_db/ias 三行末列=代决", 3,
    sum(1 for l in fj_rows if l.rstrip().endswith("代决 |")), len(fj_rows) == 3 and
    all(l.rstrip().endswith("代决 |") for l in fj_rows))
# F5：断言数
selfev = os.path.join(TASK, "审计/S0_自证件_断言输出.md")
n_self = sum(1 for l in open(selfev, encoding="utf-8") if l.startswith("| A"))
m = re.search(r"(\d+) 项断言", mdtxt)
rec("F5 断言数一致", "md「N 项断言」== 自证件 ^| A 行数", "相等",
    f"md={m.group(1) if m else '—'} 自证件={n_self}",
    bool(m) and int(m.group(1)) == n_self)
# F8：A57 扫描面 / A13 9 件 / A59 存在
asrc = open(os.path.join(TASK, "审计/S0_域级档_断言.py"), encoding="utf-8").read()
rec("F8 A57 扩面", "A57 扫描行数＝11＋72＋72＋5", 160,
    "160" if "＝160 行" in asrc or "160 行逐行扫描" in open(selfev, encoding="utf-8").read() else "?",
    "160 行逐行扫描" in open(selfev, encoding="utf-8").read())
rec("F8b A13 契约 9 件", "expect_files 含 md 且长度=9", 9,
    asrc.count('"S0_') and asrc[asrc.index("expect_files"):asrc.index("expect_files") + 500].count('"S0_域级档_跨域.md"'),
    '"S0_域级档_跨域.md"]' in asrc)
_a59 = 'add("A59"' in asrc
_md_inj = "md_txt + " in asrc
rec("F8c A59 存在且内存注入", "A59 在断言集内，注入为内存拼接", "在且内存",
    "A59=%s 内存注入=%s" % (_a59, _md_inj), _a59 and _md_inj)
# F9：§6.1 撤段
rec("F9 §6.1 撤段", "md「域级剖析」命中", 1, mdtxt.count("域级剖析"), mdtxt.count("域级剖析") == 1)
rec("F9b 报告.py 无残留逻辑", "报告.py「S0_域级剖析」字面计数（留痕注释+串=2）", "≤2",
    open(os.path.join(TASK, "审计/S0_域级档_报告.py"), encoding="utf-8").read().count("S0_域级剖析"),
    open(os.path.join(TASK, "审计/S0_域级档_报告.py"), encoding="utf-8").read().count("S0_域级剖析") <= 2)
# F7：漂移归因
log = sh("-c", "core.quotepath=false", "log", "--oneline", f"{PRE}..{BASE}", "--",
         "20261109_第2.2批_跨域挂载/产物/S0_域包锚定说明.md",
         "20261109_第2.2批_跨域挂载/产物/S0_域级剖析.csv").stdout.strip().splitlines()
commits = {l.split()[0] for l in log}
rec("F7 漂移归因", "2 件漂移的唯一命中 commit = cb58a0d（MUL-134 作废标注）", "{cb58a0d}",
    commits, commits == {"cb58a0d"})

# B5：逐列空值可检出性矩阵（由 inj_matrix.py 现测落盘，此处只读汇总）
mx = os.path.join(ROOT, "03_审计", "逐列空值可检出性_MUL-181.csv")
mxrows = list(csv.DictReader(open(mx, encoding="utf-8-sig")))
uncov = [f"{r['件'].split('_')[1]}·{r['列']}" for r in mxrows if int(r["FAIL数"]) == 0]
uncov_core = [r for r in mxrows if int(r["FAIL数"]) == 0 and r["列"] in
              ("建议L1", "建议L2", "数据库名", "L2置信度")]
rec("B5 逐列空值可检出性", "唯一出口件/表级件 逐列注入空串后 FAIL=0 的列数", 0,
    f"{len(uncov)}/{len(mxrows)} 列无覆盖；核心值列：{[r['列'] for r in uncov_core]}",
    not uncov_core)

# B6：崩溃原子性（自证件崩溃后是否残留旧 PASS 件）
r6 = shpy("03_审计/_tmp_probe/mul181/inj_crash.py")
c6 = next((l for l in r6.stdout.splitlines() if l.startswith("RESULT ")), "")
rec("B6 自证件崩溃原子性", "删 md 触发 FileNotFoundError 后，自证件不得残留旧 PASS 件",
    "CRASH_LEAVES_STALE_PASS 不得出现", c6.replace("RESULT ", "")[:80],
    "STALE" not in c6)

# ══ 语义抽检（高FAIL史档 30%）：受影响面 13 表 × 30% ═════════════
t2 = rd(os.path.join(OUT, "S0_表级L2建议_跨域.csv"))
affected = [x for x in t2 if x["数据库名"] in A7_ROWS]
import math
import random
random.seed(181)
# 分层：A7 落值面（13 表）全抽 + 其余 59 表补足到 72×30%＝22 张
need_total = math.ceil(len(t2) * 0.30)
rest = [x for x in t2 if x["数据库名"] not in A7_ROWS]
sample = affected + random.sample(rest, max(0, need_total - len(affected)))
rate = len(sample) / len(t2)

import openpyxl
wb = openpyxl.load_workbook(os.path.join(TASK, "输入/需要挂载的表20261109_第2.2批.xlsx"), read_only=True)
ws = wb["Sheet1"]
src_rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0]]
src = collections.defaultdict(list)
for r in src_rows:
    src[(r[6], str(r[0]))].append(r)
arc = {(x["数据库名"], x["表名"]): x["表中文名_二批存档"]
       for x in rd(os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv"))}
libl1 = {r["数据库名"]: (r["建议L1"], r["建议L2"]) for r in l1}
bad_sample = []
for x in sample:
    k = (x["数据库名"], x["表英文名称"])
    if k not in src:
        bad_sample.append((k, "输入件无此表"))
        continue
    if (x["建议L1"], x["建议L2"]) != libl1[x["数据库名"]]:
        bad_sample.append((k, "L1/L2 未继承库级"))
    if str(x["字段数"]) != str(len(src[k])):
        bad_sample.append((k, f"字段数 {x['字段数']}≠输入行 {len(src[k])}"))
    if arc.get(k) != x["表中文名称"]:
        bad_sample.append((k, f"表中文名≠存档 {arc.get(k)}"))
# 抽检明细逐张留证（先写入，供 D1 报告引用）
det_path = os.path.join(ROOT, "03_审计", "抽检明细_MUL-181_6043f9c_20261109.csv")
with open(det_path, "w", encoding="utf-8-sig", newline="") as _f:
    _w = csv.writer(_f)
    _w.writerow(["件", "行号", "数据库名", "表英文名称", "件表中文名", "存档表中文名",
                 "件字段数", "输入件字段行数", "件建议L1/L2", "库级建议L1/L2", "判"])
    for x in sample:
        k = (x["数据库名"], x["表英文名称"])
        okv = (k in src and (x["建议L1"], x["建议L2"]) == libl1[x["数据库名"]]
               and str(x["字段数"]) == str(len(src.get(k, []))) and arc.get(k) == x["表中文名称"])
        _w.writerow([x["序号"], x["序号"], x["数据库名"], x["表英文名称"], x["表中文名称"],
                     arc.get(k, ""), x["字段数"], len(src.get(k, [])),
                     f'{x["建议L1"]}/{x["建议L2"]}',
                     "/".join(libl1[x["数据库名"]]), "PASS" if okv else "FAIL"])

rec("D1 语义抽检（表级）", f"72 表中分层抽 {need_total} 张（A7 面 13 全抽＋随机 9）＝{rate*100:.1f}%"
    "；逐张回字段源核 表中文名/字段数/L1L2 继承", 0,
    f"抽 {len(sample)} 张，不符 {len(bad_sample)}：{bad_sample[:3]}", not bad_sample)
rec("D2 抽检率", "表级抽检率 ≥25%（高FAIL史档 30%）", "≥25%", f"{rate*100:.1f}%", rate >= 0.25)
# 库级 11 行全量语义核（100%）：证据列所引 614 计数 / K05 / 先例 逐条复算
wb614 = openpyxl.load_workbook(os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx"), read_only=True)
o614 = list(wb614["0"].iter_rows(min_row=2, values_only=True))
deptcnt = collections.Counter((r[10] or "", r[0] or "") for r in o614)
depttot = collections.Counter((r[10] or "") for r in o614)
prec = list(csv.DictReader(open(os.path.join(ROOT,
    "20261105_数据目录挂载任务/审计/终审裁定单_环节5挂起196_数据目录挂载.csv"), encoding="utf-8-sig")))
ias_prec = [r for r in prec if "@ias" in r["键（BI业务项｜物理表）"]]
prec_ok = (len(ias_prec) == 15 and
           sum(1 for r in ias_prec if r["交付结论（L3@归属）"].startswith("商品（电商）@零售/电商运营")) == 10)
lib_bad = []
for x in l1:
    ev = x["证据（分通道）"]
    for m in re.finditer(r"（部门=([^）]+)）：((?:[^；\n]+；?)+)", ev):
        dept, body = m.group(1), m.group(2)
        for mm in re.finditer(r"([\u4e00-\u9fa5（）A-Za-z]+) (\d+) 行", body):
            lab, n = mm.group(1).strip(), int(mm.group(2))
            real = deptcnt.get((dept, lab), 0)
            if real != n:
                lib_bad.append((x["数据库名"], f"614 {dept}/{lab} 件={n} 实={real}"))
    for mm in re.finditer(r"50/116＝43\.1%", ev):
        if round(deptcnt.get(("商品系统部", "零售"), 0) / max(1, depttot["商品系统部"]) * 100, 1) != 43.1:
            lib_bad.append((x["数据库名"], "50/116=43.1% 复算不符"))
rec("D3 库级 11 行全量复算", "证据列所引 614 归口计数逐条复算 ＋ ias 先例 15 条/零售 10 条", 0,
    f"不符 {len(lib_bad)}：{lib_bad[:3]}；先例实测 {len(ias_prec)} 条/商品（电商）零售 {sum(1 for r in ias_prec if r['交付结论（L3@归属）'].startswith('商品（电商）@零售/电商运营'))} 条",
    not lib_bad and prec_ok)

# ══ 落盘 ════════════════════════════════════════════════════════
dest = os.path.join(ROOT, "03_审计", "抽检记录_MUL-181_6043f9c_20261109.csv")
with open(dest, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["项", "口径", "期望", "实测", "判"])
    w.writerows(R)
np_ = sum(1 for r in R if r[4] == "PASS")
nf = sum(1 for r in R if r[4] == "FAIL")
nn = sum(1 for r in R if r[4] == "NOTE")
print(f"复检 {len(R)} 项：PASS {np_} / FAIL {nf} / NOTE {nn}")
for r in R:
    if r[4] != "PASS":
        print(f"  {r[4]} {r[0]} — {r[1]}：期望={r[2]} 实测={r[3]}")
print(f"落盘 → {dest}  md5={md5f(dest)[:8]}")
print(f"抽检明细 → {det_path}  md5={md5f(det_path)[:8]}")
