#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-181 终裁回推 · MUL-186 第五轮修复件（86053c3 ＋ ce897b4 ＋ f60ba65）独立复检
被检基线 f60ba65；上一裁定 FAIL@c0ec364（MUL-181 / 留证 5a7ec60）。
本脚本每个数字均现测落盘，禁手填（MUL-104 @19a4300 纪律）。
复跑：cd /home/knodo/catalog-workspace && python3 03_审计/质检_MUL-181_f60ba65_20261110.py
"""
import collections
import csv
import hashlib
import io
import math
import os
import random
import re
import subprocess

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")
BASE_NOW = "f60ba65"          # 本单被检基线
BASE_PREV = "c0ec364"         # 上一裁定对象（FAIL）
BASE_DATA = "c3605bf"         # 数据面锚（队长裁死落值）
FIXES = ["86053c3", "ce897b4", "f60ba65"]
R = []


def sh(*a):
    args = a[1:] if a and a[0] == "git" else a
    return subprocess.run(("git",) + args, cwd=ROOT, capture_output=True, text=True)


def shb(*a):
    args = a[1:] if a and a[0] == "git" else a
    return subprocess.run(("git",) + args, cwd=ROOT, capture_output=True).stdout


def shpy(*a, timeout=900):
    return subprocess.run(("python3",) + a, cwd=ROOT, capture_output=True, text=True, timeout=timeout)


def rec(item, spec, expect, actual, ok):
    R.append([item, spec, str(expect), str(actual),
              "NOTE" if ok is None else ("PASS" if ok else "FAIL")])


def rd(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def rd_rev(rev, rel):
    out = shb("show", f"{rev}:20261109_第2.2批_跨域挂载/{rel}")
    return list(csv.DictReader(io.StringIO(out.decode("utf-8-sig"))))


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


# ══ A0 开检 ══════════════════════════════════════════════════════
objs = {r: sh("cat-file", "-e", r).returncode == 0 for r in [BASE_NOW, BASE_PREV, BASE_DATA] + FIXES}
rec("A0 开检断言", f"{BASE_NOW}/{BASE_PREV}/{BASE_DATA}/三修复 commit 在库可取证",
    f"{len(objs)}/{len(objs)}", f"{sum(objs.values())}/{len(objs)}", all(objs.values()))
anc = sh("merge-base", "--is-ancestor", BASE_NOW, "HEAD").returncode == 0
rec("A0b 基线在 HEAD 链上", f"{BASE_NOW} 是 HEAD 祖先", "是", "是" if anc else "否", anc)
mod = [l for l in sh("status", "--porcelain", "--", "20261109_第2.2批_跨域挂载").stdout.splitlines()
       if l[:2].strip() == "M"]
rec("A0c 工作区已跟踪件零改动", "git status M 类条数", 0, len(mod), not mod)

# ══ 数据面零变更（队长裁死落值）════════════════════════════════
tot_val = 0
val_detail = []
for rel in ("产物/S0_L1L2建议_跨域.csv", "产物/S0_表级L2建议_跨域.csv", "产物/S0_域级档_跨域.csv"):
    a, b = rd_rev(BASE_DATA, rel), rd(os.path.join(TASK, rel))
    assert len(a) == len(b), rel
    for i, (ra, rb) in enumerate(zip(a, b), 1):
        for c in ("建议L1", "建议L2"):
            if c in ra and ra[c] != rb[c]:
                tot_val += 1
                val_detail.append((rel.split("/")[-1], i, c, ra[c], rb[c]))
rec("D0 数据面零变更", f"建议L1/建议L2 对 {BASE_DATA} 逐格（11＋72＋72 行）", 0, tot_val,
    tot_val == 0)

# 增量面：c0ec364 → f60ba65（本三轮实际改了什么）
inc = []
for rel in ("产物/S0_L1L2建议_跨域.csv", "产物/S0_表级L2建议_跨域.csv",
            "产物/S0_域级档_跨域.csv", "产物/S0_跨库同名对照_跨域.csv"):
    a, b = rd_rev(BASE_PREV, rel), rd(os.path.join(TASK, rel))
    for i, (ra, rb) in enumerate(zip(a, b), 1):
        for c in ra:
            if ra[c] != rb[c]:
                inc.append((rel.split("/")[-1], i, c))
rec("D1 增量面（c0ec364→f60ba65）", "产物 CSV 改格清单（应仅 rpa_db/ias 两格证据列）", "2 格证据列",
    f"{len(inc)} 格 {inc}", len(inc) == 2 and all(c == "证据（分通道）" for _, _, c in inc))

# ══ M1 闭合：三句矛盾表述清零 + 生成器按库条件化 ════════════════
PAT = ["不作建议值", "建议值保留编目 K05", "≠ 建议 L1（商品采购）"]
prod_files = ["产物/S0_L1L2建议_跨域.csv", "产物/S0_域级档_跨域.csv",
              "产物/S0_表级L2建议_跨域.csv", "产物/S0_跨库同名对照_跨域.csv",
              "产物/S0_域级档_跨域.md", "审计/S0_域级档_报告.py",
              "审计/S0_域级档_断言.py", "审计/S0_自证件_断言输出.md"]
hits = {}
for rel in prod_files:
    t = open(os.path.join(TASK, rel), encoding="utf-8", errors="ignore").read()
    n = sum(t.count(p) for p in PAT)
    if n:
        hits[rel] = n
rec("M1a 三句式产物面清零", "产物4件＋md＋报告/断言/自证件 中三句命中", 0, hits or 0, not hits)
# 生成器：命中处必须全部位于 A7_RULING 条件化的「过去时」分支或注释里
gen = open(os.path.join(AUD, "S0_域级档_执行脚本.py"), encoding="utf-8").read()
gen_lines = gen.splitlines()
gen_hits = [(i, l.strip()) for i, l in enumerate(gen_lines, 1) if any(p in l for p in PAT)]
guarded = []
for i, l in gen_hits:
    ctx = "\n".join(gen_lines[max(0, i - 14):i])
    ok = ("db in A7_RULING" in ctx) or l.startswith("#") or "已裁" in l or "未采为" in l
    guarded.append((i, ok, l[:70]))
rec("M1b 生成器命中处均按库条件化", "生成器中三句的字面命中：须位于 A7_RULING 条件分支/注释内",
    "全部 guard", f"{len(guarded)} 处，未 guard：{[g for g in guarded if not g[1]]}",
    all(g[1] for g in guarded))
# 非 A7 库未被一刀切：cms 等正常行逐字未变
norm = []
for rel in ("产物/S0_L1L2建议_跨域.csv",):
    a, b = rd_rev(BASE_PREV, rel), rd(os.path.join(TASK, rel))
    for ra, rb in zip(a, b):
        if ra["数据库名"] not in ("rpa_db", "ias") and ra["证据（分通道）"] != rb["证据（分通道）"]:
            norm.append(ra["数据库名"])
rec("M1c 非 A7 库未被一刀切", "cms/etcloud/scs_cpp/shop_ms_se/lemai_db/retail_pgs/scs_qms/scs_ssp 证据列零改动",
    0, norm, not norm)
# 改后证据列：四条原矛盾位置应改为过去时＋已裁口吻
l1 = rd(os.path.join(OUT, "S0_L1L2建议_跨域.csv"))
rpa = [x for x in l1 if x["数据库名"] == "rpa_db"][0]
ias = [x for x in l1 if x["数据库名"] == "ias"][0]
past_ok = all(k in rpa["证据（分通道）"] for k in ("A7 裁定前", "未采为建议值", "已裁零售/电商运营"))
past_ok2 = all(k in ias["证据（分通道）"] for k in ("当时编目 K05", "A7 裁定前曾"))
rec("M1d 改后为过去时＋已裁口吻", "rpa_db/ias 证据列含「A7 裁定前…已裁」句式且不再有互斥陈述",
    "含且无互斥", f"rpa={past_ok} ias={past_ok2}", past_ok and past_ok2)
# 落值仍与证据同向
L_RETAIL = "\u96f6\u552e"  # 零售（避免编辑器字符集损坏：用转义常量）
same_dir = (rpa["\u5efa\u8baeL1"] == L_RETAIL and "\u5df2\u88c1" + L_RETAIL + "/\u7535\u5546\u8fd0\u8425" in rpa["\u8bc1\u636e\uff08\u5206\u901a\u9053\uff09"]
            and ias["\u5efa\u8baeL1"] == L_RETAIL and "\u5df2\u88c1" + L_RETAIL + "/\u7535\u5546\u8fd0\u8425" in ias["\u8bc1\u636e\uff08\u5206\u901a\u9053\uff09"])
rec("M1e 证据与落值同向", "两行落值=零售/电商运营 且证据句末指向同一值", "同向",
    f"rpa={rpa['建议L1']}/{rpa['建议L2']} ias={ias['建议L1']}/{ias['建议L2']}", same_dir)

# ══ M2 闭合：值列空值可失败性 ══════════════════════════════════
r = shpy("03_审计/_tmp_probe/mul181/inj_l1_l2.py", timeout=900)


def _probe(rr):
    line = next((l for l in rr.stdout.splitlines() if l.startswith("RESULT ")), "")
    m = re.search(r"FAIL=(\d+)", line)
    return (int(m.group(1)) if m else -1), rr.returncode, line


nf, rc, _ = _probe(r)
rec("M2a 注入返红·出口件建议L2", "建议L2 置空串 1 行 → 断言 FAIL 数>0（原为 FAIL=0）", ">0",
    f"FAIL={nf} exit={rc}", nf > 0)
r2 = shpy("03_审计/_tmp_probe/mul181/inj_dom_blank.py", timeout=900)
nf2, rc2, _ = _probe(r2)
rec("M2b 注入返红·域级档空列（回归）", "域级档 row1 四列置空 → FAIL>0", ">0",
    f"FAIL={nf2} exit={rc2}", nf2 > 0)
r3 = shpy("03_审计/_tmp_probe/mul181/inj_pend.py", timeout=900)
nf3, rc3, _ = _probe(r3)
rec("M2c 注入返红·A57/A59 待定（回归）", "同名对照＋md 注入待定 → FAIL>0", ">0",
    f"FAIL={nf3} exit={rc3}", nf3 > 0)
# 全量断言实跑
ra_ = shpy(os.path.join(TASK, "审计/S0_域级档_断言.py"))
m = re.search(r"断言 (\d+) 项：PASS (\d+) / FAIL (\d+)", ra_.stdout)
n_all, n_ok, n_bad = (int(m.group(i)) for i in (1, 2, 3)) if m else (0, 0, 0)
rec("M2d 断言全量实跑", "S0_域级档_断言.py exit0 且 FAIL=0，项数=62", "62/0/exit0",
    f"{n_all} 项 PASS{n_ok} FAIL{n_bad} exit={ra_.returncode}",
    ra_.returncode == 0 and n_bad == 0 and n_all == 62)
# 逐列矩阵（脚本产，只读汇总——若尚未生成则沿用本次已跑结果文件）
mx = os.path.join(ROOT, "03_审计", "逐列空值可检出性_MUL-181_f60ba65.csv")
if os.path.exists(mx):
    mxrows = list(csv.DictReader(open(mx, encoding="utf-8-sig")))
    cov = sum(1 for x in mxrows if int(x["FAIL数"]) > 0)
    unc = [(x["件"], x["列"]) for x in mxrows if int(x["FAIL数"]) == 0]
    rec("M2e 逐列空值可检出性", "21 列逐列注空：可检出列数（基线 c0ec364 时 3/21）", "≥12",
        f"可检出 {cov}/{len(mxrows)}；未覆盖 {len(unc)}：{[u[1] for u in unc]}", cov >= 12)
else:
    rec("M2e 逐列空值可检出性", "矩阵件未生成（需 inj_matrix.py）", "存在", "缺失", None)


# ══ M2 残余缺口定性（表级件非值列）═════════════════════════════
# 分辨「真实孤立缺口」与「由域级档 A4a 间接覆盖」：表级件与域级档同循环同键生成，
# 7 列中有 5 列与域级档 A4a 面逐行字节相同（同源冗余），故只有 2 列真正无任何断言。
MAP = {"数据库名": "数据库名", "表英文名称": "表英文名称", "表中文名称": "表中文名称",
       "字段数": "输入字段行数", "L2置信度": "L2置信度", "表级场景簇": "表级场景簇",
       "证据": "证据通道"}
A4A_COLS = {"数据库名", "表英文名称", "表中文名称", "输入字段行数", "实字段行数", "所属系统",
            "建议L1", "建议L2", "L2置信度", "证据通道", "表中文名来源"}
t2r = rd(os.path.join(OUT, "S0_表级L2建议_跨域.csv"))
domr = rd(os.path.join(OUT, "S0_域级档_跨域.csv"))
indirect, isolated = [], []
for tc, dc in MAP.items():
    same = all(str(a[tc]) == str(b[dc]) for a, b in zip(t2r, domr))
    (indirect if (same and dc in A4A_COLS) else isolated).append(tc)
rec("M2f 表级件残余缺口定性", "表级件 7 非值列中「真实孤立缺口」（无任何断言覆盖且非域级档同源冗余）",
    "≤2 列（表级场景簇/证据）", f"孤立={isolated}；间接覆盖={indirect}", len(isolated) <= 2)
# 键面缺口实测：表级件 数据库名 错配 / 行序互换 是否能检出（A3h 只查行数，不查键集）
import shutil as _sh
def _mk(tag):
    b = os.path.join("/tmp/mul181inq", tag)
    if os.path.exists(b):
        _sh.rmtree(b)
    os.makedirs(b)
    for dd in ("审计", "产物"):
        _sh.copytree(os.path.join(TASK, dd), os.path.join(b, dd),
                     ignore=_sh.ignore_patterns("__pycache__"))
    ap = os.path.join(b, "审计", "S0_域级档_断言.py")
    ss = open(ap, encoding="utf-8").read()
    ss = ss.replace('OUT = os.path.join(TASK, "产物")', 'OUT = "%s/产物"' % b)
    ss = ss.replace('RESULT = os.path.join(AUD, "S0_自证件_断言输出.md")', 'RESULT = "%s/zj.md"' % b)
    open(ap, "w", encoding="utf-8").write(ss)
    return b


keygap = []
for tag, mut in (("swap_db", "db"), ("swaprow", "row")):
    b = _mk(tag)
    fp = os.path.join(b, "产物", "S0_表级L2建议_跨域.csv")
    rws = list(csv.reader(io.StringIO(open(fp, encoding="utf-8-sig").read())))
    if mut == "db":
        rws[1][rws[0].index("数据库名")] = "cms"
    else:
        rws[1], rws[2] = rws[2], rws[1]
    csv.writer(open(fp, "w", encoding="utf-8", newline="")).writerows(rws)
    rr = subprocess.run(["python3", os.path.join(b, "审计", "S0_域级档_断言.py")],
                        capture_output=True, text=True)
    nfail = sum(1 for l in rr.stdout.splitlines() if l.strip().startswith("FAIL "))
    keygap.append((tag, nfail))
rec("M2g 表级件键面注入（R-U4 通道外）", "表级件「数据库名错配」/「行序互换」注入后 FAIL 数",
    ">0", f"{keygap}", all(n > 0 for _, n in keygap))
# 该缺口的实际风险定级：真表键面/继承/覆盖是否成立（缺口是「可失败性」不足，非数据错）
import openpyxl as _oxl
_wb = _oxl.load_workbook(os.path.join(TASK, "输入/需要挂载的表20261109_第2.2批.xlsx"), read_only=True)
_input_keys = {(r_[6], str(r_[0])) for r_ in _wb["Sheet1"].iter_rows(min_row=2, values_only=True) if r_[0]}
_tk = {(x["数据库名"], x["表英文名称"]) for x in t2r}
_dk = {(x["数据库名"], x["表英文名称"]) for x in domr}
_libl1 = {x["数据库名"]: (x["建议L1"], x["建议L2"]) for x in l1}
_inh = [x["序号"] for x in t2r if (x["建议L1"], x["建议L2"]) != _libl1[x["数据库名"]]]
rec("M2h 表级件键面/继承真值", "表级件键集==输入件/域级档键集 且 72 行 L1/L2 全部继承库级", "全成立",
    f"键集==输入件:{_tk == _input_keys}；键集==域级档:{_tk == _dk}；继承不符:{len(_inh)}",
    _tk == _input_keys and _tk == _dk and not _inh)

# ══ M3 闭合：崩溃原子性 ════════════════════════════════════════
r4 = shpy("03_审计/_tmp_probe/mul181/inj_crash.py", timeout=900)
c4 = next((l for l in r4.stdout.splitlines() if l.startswith("RESULT ")), "")
rec("M3 自证件崩溃原子性", "删 md 触发异常后不得残留旧 PASS 件（基线为 CRASH_LEAVES_STALE_PASS）",
    "clean", c4.replace("RESULT ", "")[:60], "clean" in c4 and "STALE" not in c4)

# ══ NOTE 面：静态数字动态化（N1–N4）═════════════════════════════
mdtxt = open(os.path.join(OUT, "S0_域级档_跨域.md"), encoding="utf-8").read()
rpt = open(os.path.join(AUD, "S0_域级档_报告.py"), encoding="utf-8").read()
static_pat = ["47 项", "5 库 L1/L2", "72 行×16", "16 列"]
sh_ = {p: mdtxt.count(p) + rpt.count(p) for p in static_pat}
rec("N1 静态数字清零", "md＋报告.py 中 47项/5库L1L2/72行×16/16列 命中", 0,
    {k: v for k, v in sh_.items() if v} or 0, not any(sh_.values()))
domcsv = rd(os.path.join(OUT, "S0_域级档_跨域.csv"))
ncol = len(domcsv[0])
mdcol = re.search(r"(\d+) 列", mdtxt)
rec("N2 md 列数与数据面一致", "md「N 列」== 域级档 CSV 实际列数", str(ncol),
    f"md={mdcol.group(1) if mdcol else '—'} 实={ncol}",
    bool(mdcol) and int(mdcol.group(1)) == ncol)
m_n = re.search(r"(\d+) 项断言", mdtxt)
n_self = sum(1 for l in open(os.path.join(AUD, "S0_自证件_断言输出.md"), encoding="utf-8")
             if l.startswith("| A"))
rec("N3 断言数三方一致", "md「N 项断言」== 自证件 ^| A 行数 == 断言脚本实跑项数", str(n_all),
    f"md={m_n.group(1) if m_n else '—'} 自证件={n_self} 实跑={n_all}",
    bool(m_n) and int(m_n.group(1)) == n_self == n_all)

# ══ 代决面口径复核 ═════════════════════════════════════════════
RPL = "〔代决·可推翻·明早补批〕"
ADJ = "〔代决·ADJ 待补号〕"
sysr = rd(os.path.join(OUT, "S0_系统清单_跨域.csv"))
same = rd(os.path.join(OUT, "S0_跨库同名对照_跨域.csv"))
rpl_l1 = [x["数据库名"] for x in l1 if RPL in x["代决标记"]]
adj_l1 = [x["数据库名"] for x in l1 if ADJ in x["代决标记"]]
adj_sys = [x["数据库名"] for x in sysr if ADJ in x["代决标记"]]
adj_same = [x["表英文名称"] for x in same if "代决" in x["分歧内容/代决"]]
union = sorted(set(rpl_l1) | set(adj_sys))
line = [l for l in mdtxt.splitlines() if l.startswith("| 代决面")]
claim = line[0] if line else ""
per_face = f"{len(rpl_l1)} 库 L1/L2 ＋ {len(adj_sys)} 库系统名 ＋ {len(adj_same)} 处同名"
rec("K1 代决面逐面计数可复算", "「3 库 L1/L2 ＋ 4 库系统名 ＋ 2 处同名」逐项 == 数据面实算",
    f"{len(rpl_l1)}/{len(adj_sys)}/{len(adj_same)}",
    f"件={len(rpl_l1)}/{len(adj_sys)}/{len(adj_same)}；md 句含「{per_face}」={per_face in claim}",
    (len(rpl_l1), len(adj_sys), len(adj_same)) == (3, 4, 2) and per_face in claim)
rec("K2 ∪ 去重口径差", "三面 ∪ 去重库数（若误读为并集则为该数，非 md 所述 3/4/2）", "登记",
    f"∪={len(union)} 库 {union}", None)

# ══ F7 面：本轮交付陈述真实性抽查 ═══════════════════════════════
# 队长自报「inj_matrix 可检出 3→12、不可检出 18→9」——由 M2e 独立复算比对，此处只登记 statement
rec("F7 交付陈述（待 M2e 比对）", "队长自报「可检出 12/不可检出 9」须与本席 M2e 实测一致",
    "一致", "见 M2e 行", None)

# ══ 语义抽检（高 FAIL 史档 30%）════════════════════════════════
t2 = rd(os.path.join(OUT, "S0_表级L2建议_跨域.csv"))
A7_ROWS = {"ai_label", "rpa_db", "ias"}
affected = [x for x in t2 if x["数据库名"] in A7_ROWS]
need_total = math.ceil(len(t2) * 0.30)
random.seed(181)
rest = [x for x in t2 if x["数据库名"] not in A7_ROWS]
sample = affected + random.sample(rest, max(0, need_total - len(affected)))
rate = len(sample) / len(t2)

import openpyxl
wb = openpyxl.load_workbook(os.path.join(TASK, "输入/需要挂载的表20261109_第2.2批.xlsx"), read_only=True)
ws = wb["Sheet1"]
src = collections.defaultdict(list)
for r_ in ws.iter_rows(min_row=2, values_only=True):
    if r_[0]:
        src[(r_[6], str(r_[0]))].append(r_)
arc = {(x["数据库名"], x["表名"]): x["表中文名_二批存档"]
       for x in rd(os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv"))}
libl1 = {x["数据库名"]: (x["建议L1"], x["建议L2"]) for x in l1}
bad = []
for x in sample:
    k = (x["数据库名"], x["表英文名称"])
    if k not in src:
        bad.append((k, "输入件无此表"))
        continue
    if (x["建议L1"], x["建议L2"]) != libl1[x["数据库名"]]:
        bad.append((k, "L1/L2 未继承库级"))
    if str(x["字段数"]) != str(len(src[k])):
        bad.append((k, f"字段数 {x['字段数']}≠输入行 {len(src[k])}"))
    if arc.get(k) != x["表中文名称"]:
        bad.append((k, "表中文名≠存档"))
rec("S1 语义抽检（表级）", f"72 表分层抽 {need_total} 张（A7 面13全抽＋随机9）", 0,
    f"抽 {len(sample)} 张（{rate*100:.1f}%），不符 {len(bad)}：{bad[:3]}", not bad)
rec("S2 抽检率", "表级抽检率 ≥25%（高FAIL史 30%）", "≥25%", f"{rate*100:.1f}%", rate >= 0.25)

# 明细落盘
det = os.path.join(ROOT, "03_审计", "抽检明细_MUL-181_f60ba65_20261110.csv")
with open(det, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "数据库名", "表英文名称", "件表中文名", "存档表中文名",
                "件字段数", "输入件字段行数", "件建议L1/L2", "库级建议L1/L2", "判"])
    for x in sample:
        k = (x["数据库名"], x["表英文名称"])
        okv = (k in src and (x["建议L1"], x["建议L2"]) == libl1[x["数据库名"]]
               and str(x["字段数"]) == str(len(src.get(k, []))) and arc.get(k) == x["表中文名称"])
        w.writerow([x["序号"], x["数据库名"], x["表英文名称"], x["表中文名称"], arc.get(k, ""),
                    x["字段数"], len(src.get(k, [])), f'{x["建议L1"]}/{x["建议L2"]}',
                    "/".join(libl1[x["数据库名"]]), "PASS" if okv else "FAIL"])

# ══ 落盘 ═════════════════════════════════════════════════════════
dest = os.path.join(ROOT, "03_审计", "抽检记录_MUL-181_f60ba65_20261110.csv")
with open(dest, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["项", "口径", "期望", "实测", "判"])
    w.writerows(R)
np_ = sum(1 for r_ in R if r_[4] == "PASS")
nf_ = sum(1 for r_ in R if r_[4] == "FAIL")
nn_ = sum(1 for r_ in R if r_[4] == "NOTE")
print(f"复检 {len(R)} 项：PASS {np_} / FAIL {nf_} / NOTE {nn_}")
for r_ in R:
    if r_[4] != "PASS":
        print(f"  {r_[4]} {r_[0]} — {r_[1]}：期望={r_[2]} 实测={r_[3]}")
print(f"落盘 → {dest}  md5={md5f(dest)[:8]}")
print(f"抽检明细 → {det}  md5={md5f(det)[:8]}")
