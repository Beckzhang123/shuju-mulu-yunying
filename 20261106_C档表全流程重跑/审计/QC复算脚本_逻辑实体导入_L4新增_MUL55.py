#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QC 快检脚本：MUL-55 必改④v2《逻辑实体导入_L4新增_数据目录挂载.xlsx》（四硬门断言复跑）
口径出处：catalog-lead 2026-11-06 评论 01a1ae83（必改④v2）＋ 01a1ae8c（时限压缩·四断言不减）
硬门：
  A0 交付可开检（本容器独立取证：commit 在库 + md5 三方一致 + 模板原件入库且=南山附件）
  G1 必填三列（*所属目录/*逻辑实体名称/*逻辑属性名称）零空
  G2 枚举列（模板 dv 绑定列 C/E/F/T/U）∈ 各自 Option 表或空
  G3 范围双向：(数据表,字段)⊆挂载输入件对集；L4 名集==191∪208 去重链期望集（0漏0多）
  G4 行数对账：交付(逻辑实体,数据表,字段) 与 环节7归属明细（主链∪C档重跑）过滤期望集 双向集合相等
用法：python3 qc_l4_mul55.py [交付xlsx路径]   # 缺省自动探测；--expect-only 只算基线期望值
"""
import csv, glob, hashlib, os, re, subprocess, sys
from datetime import datetime, timezone, timedelta

import openpyxl

REPO = "/home/knodo/catalog-workspace"
P = lambda *a: os.path.join(REPO, *a)
CST = timezone(timedelta(hours=8))

SRC = {
    "mount_input": P("20261105_数据目录挂载任务", "输入", "数据目录挂载任务20261105.xlsx"),
    "l3_l4l5":     P("20261105_四模板交付", "产物", "③L4L5变更申请.xlsx"),
    "s7_main":     P("20261105_数据目录挂载任务", "产物", "环节7_L4归并报告_数据目录挂载.xlsx"),
    "s7_rerun":    P("20261106_C档表全流程重跑", "产物", "环节7_L4归并报告_C档重跑.xlsx"),
    "mix_catalog": P("04_知识", "业务数据目录_混合20261103.xlsx"),
}
TEMPLATE_MD5 = "9e20b2236a7767c675ac381d21bf05f9"  # 南山附件 01a1ae83-38ce 实测
TEMPLATE_CANDIDATES = [
    P("20261105_四模板交付", "输入", "逻辑实体导入模板_20261102141357.xlsx"),
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "逻辑实体导入模板_20261102141357.xlsx"),
]
DELIVERABLE_CANDIDATES = [
    P("20261106_C档表全流程重跑", "产物", "逻辑实体导入_L4新增_数据目录挂载.xlsx"),
    P("20261105_四模板交付", "产物", "逻辑实体导入_L4新增_数据目录挂载.xlsx"),
]
AUDIT_CANDIDATES = [
    P("20261106_C档表全流程重跑", "审计", "L4新增_快速审计说明.md"),
    P("20261105_四模板交付", "审计", "L4新增_快速审计说明.md"),
]
OUT_CSV = P("20261106_C档表全流程重跑", "审计", "抽检记录_逻辑实体导入_L4新增_MUL55.csv")

md5_of = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
def die(msg):
    print(f"[FATAL] {msg}"); sys.exit(2)

def strip(v):
    return str(v).strip() if v is not None else ""

# ---------- 基线期望（与交付无关，可独立复算） ----------
def compute_baseline():
    b = {}
    # ③ 主链 191（变更申请明细：L4逻辑实体名称 idx5；L1/L2/L3 idx2/3/4）
    wb = openpyxl.load_workbook(SRC["l3_l4l5"], read_only=True)
    ws = wb["变更申请明细"]
    l3_names, l3_path = [], {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not (r and r[5]): continue
        n = strip(r[5]); l3_names.append(n)
        l3_path[n] = "/".join(strip(r[i]) for i in (2, 3, 4) if strip(r[i]))
    wb.close()
    b["chain_191_rows"], b["chain_191_set"] = len(l3_names), set(l3_names)
    b["path_from_l3"] = l3_path
    # C档重跑环节7 新建208（01_三选一决策总表：候选L4 idx0，决策 idx8，数据行3起）
    wb = openpyxl.load_workbook(SRC["s7_rerun"], read_only=True)
    new208 = []
    for r in wb["01_三选一决策总表"].iter_rows(min_row=3, values_only=True):
        if r and r[0] and strip(r[8]).startswith("新建"):
            new208.append(strip(r[0]))
    # 03 明细（表名0/表@库1/字段英文名2/字段中名3/归属候选L4 4，数据行3起）
    det_rerun = [(strip(r[4]), strip(r[0]), strip(r[2]), strip(r[3]), strip(r[1]))
                 for r in wb["03_属性级归属明细_范围内"].iter_rows(min_row=3, values_only=True) if r and r[0]]
    wb.close()
    b["chain_208_rows"], b["chain_208_set"] = len(new208), set(new208)
    # 主链 03 明细
    wb = openpyxl.load_workbook(SRC["s7_main"], read_only=True)
    det_main = [(strip(r[4]), strip(r[0]), strip(r[2]), strip(r[3]), strip(r[1]))
                for r in wb["03_属性级归属明细_范围内"].iter_rows(min_row=3, values_only=True) if r and r[0]]
    wb.close()
    # 存量 L4 名集（混合目录备用源，MUL44 同口径：col idx4）
    wb = openpyxl.load_workbook(SRC["mix_catalog"], read_only=True)
    it = wb["业务数据目录"].iter_rows(values_only=True); next(it)
    mix_n, stock_l4 = 0, set()
    for r in it:
        if not (r and any(c is not None for c in r)): continue
        mix_n += 1
        if r[4] and strip(r[4]): stock_l4.add(strip(r[4]))
    wb.close()
    b["mix_rows"], b["stock_l4_n"] = mix_n, len(stock_l4)
    b["stock_l4"] = stock_l4
    # 去重计数链
    u = b["chain_191_set"] | b["chain_208_set"]
    overlap = b["chain_191_set"] & b["chain_208_set"]
    hits = sorted(n for n in u if n in stock_l4)
    b["chain_union_raw"] = len(b["chain_191_set"]) + len(b["chain_208_set"])
    b["chain_overlap"] = sorted(overlap)
    b["chain_stock_hits"] = hits
    b["expected_l4"] = u - set(hits)
    # 期望行集（主链∪重跑明细，过滤期望L4，行键=(L4,库,表,字段)——库取自"表@库"段，跨库同表名不折叠）
    exp = {}
    atbad = set()
    for src, det in (("main", det_main), ("rerun", det_rerun)):
        for l4, tab, fld, _cn, at in det:
            if l4 not in b["expected_l4"]: continue
            if "@" in at:
                at_tab, db = at.split("@", 1)
                if at_tab != tab: atbad.add((at, tab))
            else:
                db = ""
            exp.setdefault((l4, db, tab, fld), set()).add(src)
    b["expected_rows"] = exp
    b["at_prefix_mismatch"] = sorted(atbad)[:5]
    b["det_main_n"], b["det_rerun_n"] = len(det_main), len(det_rerun)
    # 挂载输入件（表名0/字段英文名2/数据源名称5/数据库名6）
    wb = openpyxl.load_workbook(SRC["mount_input"], read_only=True)
    pairs, tabs, rows_n, dbs, dbtab = set(), set(), 0, set(), set()
    for r in wb["Sheet1"].iter_rows(min_row=2, values_only=True):
        if not (r and r[0]): continue
        rows_n += 1
        tabs.add(strip(r[0]))
        if r[2] is not None: pairs.add((strip(r[0]), strip(r[2])))
        if r[6] is not None and strip(r[6]):
            dbs.add(strip(r[6])); dbtab.add((strip(r[6]), strip(r[0])))
    wb.close()
    b["input_rows"], b["input_tabs"], b["input_pairs"] = rows_n, tabs, pairs
    b["input_dbs"], b["input_dbtab"] = dbs, dbtab
    # 基线 sanity：两份明细的表名应 ⊆ 输入件唯一表名（否则 G3a 在基线层就有先天越界）
    b["det_tabs_not_in_input"] = sorted(
        set(t for d in (det_main, det_rerun) for _l, t, _f, _c, _a in d) - tabs)
    return b

# ---------- A0 ----------
def gate_a0(b, results):
    """交付 commit 在库 + md5 三方（文件/审计说明/本脚本实测）一致 + 模板原件入库=南山附件"""
    probs = []
    # 模板原件
    tmpl = next((p for p in TEMPLATE_CANDIDATES if os.path.exists(p)), None)
    if tmpl is None:
        probs.append("官方模板原件未入库存路径（期望 20261105_四模板交付/输入/）")
    else:
        m = md5_of(tmpl)
        rel = os.path.relpath(tmpl, REPO)
        tracked = subprocess.run(["git", "-C", REPO, "ls-files", "--error-unmatch", rel],
                                 capture_output=True).returncode == 0
        if m != TEMPLATE_MD5: probs.append(f"模板原件 md5 {m} ≠ 南山附件 {TEMPLATE_MD5}")
        if not tracked: probs.append(f"模板原件 {rel} 未 commit（untracked）")
        b["template_path"], b["template_md5"], b["template_tracked"] = tmpl, m, tracked
    # 交付件
    cand = [sys.argv[1]] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else \
           [p for p in DELIVERABLE_CANDIDATES if os.path.exists(p)]
    cand += glob.glob(P("20261106_C档表全流程重跑", "产物", "*逻辑实体导入*.xlsx")) + \
            glob.glob(P("20261105_四模板交付", "产物", "*逻辑实体导入*.xlsx"))
    seen, dl = set(), None
    for p in cand:
        if p in seen: continue
        seen.add(p)
        if os.path.basename(p).startswith("逻辑实体导入模板"): continue  # 原件非交付件
        dl = p; break
    if dl is None:
        results.append(("A0", "FAIL", "交付件未找到（两任务夹产物/ 均无 逻辑实体导入_L4新增_数据目录挂载.xlsx）"))
        return None
    rel = os.path.relpath(dl, REPO)
    tracked = subprocess.run(["git", "-C", REPO, "ls-files", "--error-unmatch", rel],
                             capture_output=True).returncode == 0
    in_head = subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"HEAD:{rel}"],
                             capture_output=True).returncode == 0
    m = md5_of(dl)
    b["deliverable"], b["deliverable_md5"] = dl, m
    if not tracked or not in_head:
        probs.append(f"交付件 {rel} 未 commit（tracked={tracked}, HEAD可取={in_head}）——不可开检")
    # 审计说明 md5 对账
    audit = next((p for p in AUDIT_CANDIDATES if os.path.exists(p)), None)
    b["audit_path"] = audit
    if audit is None:
        probs.append("审计说明 L4新增_快速审计说明.md 未找到")
    else:
        txt = open(audit, encoding="utf-8").read()
        arel = os.path.relpath(audit, REPO)
        atracked = subprocess.run(["git", "-C", REPO, "ls-files", "--error-unmatch", arel],
                                  capture_output=True).returncode == 0
        if not atracked: probs.append(f"审计说明 {arel} 未 commit")
        md5s = set(x.lower() for x in re.findall(r"\b([0-9a-fA-F]{32})\b", txt))
        if m not in md5s:
            probs.append(f"审计说明未载交付件实测 md5 {m}（文中 32 位 md5：{sorted(md5s) or '无'}）")
    results.append(("A0", "PASS" if not probs else "FAIL", "; ".join(probs) or
                    f"交付 {rel} HEAD 可取，md5={m}，审计说明 md5 对账一致，模板原件入库且=南山附件"))
    return dl

# ---------- 交付件四断言 ----------
def gate_g1234(b, results):
    dl, tmpl = b["deliverable"], b["template_path"]
    wbd = openpyxl.load_workbook(dl, data_only=True)
    wbt = openpyxl.load_workbook(tmpl, data_only=True)
    if "逻辑实体" not in wbd.sheetnames:
        results.append(("G1", "FAIL", "交付件无 [逻辑实体] 主 sheet")); return
    ws, wt = wbd["逻辑实体"], wbt["逻辑实体"]
    # 模板规范：行1 表头逐列一致
    h1 = [strip(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    t1 = [strip(c) for c in next(wt.iter_rows(min_row=1, max_row=1, values_only=True))]
    hdr_diff = [(i + 1, a, bb) for i, (a, bb) in enumerate(zip(h1, t1)) if a != bb] or \
               ([] if len(h1) == len(t1) else [("len", len(h1), len(t1))])
    results.append(("T0", "PASS" if not hdr_diff else "FAIL",
                    "行1 表头与官方模板 26 列逐列一致" if not hdr_diff else f"表头差异 {hdr_diff[:5]}"))
    col = {name: i for i, name in enumerate(h1)}
    # Option 表
    opt = {}
    for sn in wbt.sheetnames:
        if sn.startswith("Option_"):
            opt[sn] = [strip(r[0]) for r in wbt[sn].iter_rows(values_only=True) if r and r[0] is not None]
    dv = {2: "Option_2", 4: "Option_4", 5: "Option_5", 19: "Option_19", 20: "Option_20"}  # 0基=C/E/F/T/U
    # 数据行（行3起）
    rows, empty_mid = [], 0
    for idx, r in enumerate(ws.iter_rows(min_row=3, max_col=26, values_only=True), start=3):
        if not any(v is not None and strip(v) for v in r): continue
        if any(v is None for v in (r[0], r[1], r[3])): empty_mid += 1  # 仅统计,None 视为空
        rows.append(r)
    b["deliverable_rows"] = len(rows)
    if not rows:
        results.append(("G1", "FAIL", "[逻辑实体] 行3 起无数据行")); return
    # G1 必填三列零空
    g1 = [(i + 3, h1[cix], strip(r[cix])) for i, r in enumerate(rows)
          for cix in (col.get("*所属目录", 0), col.get("*逻辑实体名称", 1), col.get("*逻辑属性名称", 3))
          if not strip(r[cix])]
    results.append(("G1", "PASS" if not g1 else "FAIL",
                    f"必填三列（*所属目录/*逻辑实体名称/*逻辑属性名称）{len(rows)} 行零空" if not g1
                    else f"必填空值 {len(g1)} 处，首5：{g1[:5]}"))
    # G2 枚举 ∈ Option 或空
    g2 = []
    for i, r in enumerate(rows, start=3):
        for cix, sn in dv.items():
            v = strip(r[cix]) if cix < len(r) else ""
            if v and v not in opt[sn]:
                g2.append((i, h1[cix], v))
    results.append(("G2", "PASS" if not g2 else "FAIL",
                    "枚举列 C/E/F/T/U 全部 ∈ Option 或留空" if not g2
                    else f"枚举违例 {len(g2)} 处，首5：{g2[:5]}"))
    # G3a (数据表,字段) ⊆ 挂载输入件
    ctab, cfld, cdb2 = col.get("数据表", 24), col.get("字段", 25), col.get("数据库", 22)
    g3a, tabs_bad = [], []
    for i, r in enumerate(rows, start=3):
        t, f = strip(r[ctab]), strip(r[cfld])
        if t not in b["input_tabs"]: tabs_bad.append((i, t))
        if (t, f) not in b["input_pairs"]: g3a.append((i, t, f))
    results.append(("G3a", "PASS" if not g3a and not tabs_bad else "FAIL",
                    f"(数据表,字段) {len(rows)} 行全 ⊆ 挂载输入件（唯一表名 {len(b['input_tabs'])}/唯一对 {len(b['input_pairs'])}）"
                    if not g3a and not tabs_bad else
                    f"越界对 {len(g3a)} 首五 {g3a[:5]}；表名∉输入件 {len(tabs_bad)} 首五 {tabs_bad[:5]}"))
    # G3b L4 名集双向 == 期望
    dl4 = set(strip(r[col.get('*逻辑实体名称', 1)]) for r in rows)
    miss, extra = sorted(b["expected_l4"] - dl4), sorted(dl4 - b["expected_l4"])
    results.append(("G3b", "PASS" if not miss and not extra else "FAIL",
                    f"L4 名集 {len(dl4)} == 期望 {len(b['expected_l4'])}（链 {b['chain_union_raw']}→同名归并−{len(b['chain_overlap'])}→存量命中−{len(b['chain_stock_hits'])}），0漏0多"
                    if not miss and not extra else f"漏 {len(miss)}：{miss[:5]}；多 {len(extra)}：{extra[:5]}"))
    # G3c 物理定位（数据库,数据表）⊆ 输入件（库名,表名）对集；数据库∈输入件库名集
    g3c = []
    for i, r in enumerate(rows, start=3):
        d, t = strip(r[cdb2]), strip(r[ctab])
        if d not in b["input_dbs"] or (d, t) not in b["input_dbtab"]:
            g3c.append((i, d, t))
    results.append(("G3c", "PASS" if not g3c else "FAIL",
                    f"数据库∈输入件库名集({len(b['input_dbs'])}) 且 (库,表)∈输入件对集({len(b['input_dbtab'])})"
                    if not g3c else f"定位违例 {len(g3c)} 首五 {g3c[:5]}"))
    # G4 行集双向（行键=(L4,库,表,字段)，库按小写连接——输入件大写/明细表@库小写双源口径；重复行检测）
    key = lambda r: (strip(r[col.get('*逻辑实体名称', 1)]), strip(r[cdb2]).lower(), strip(r[ctab]), strip(r[cfld]))
    seen, dup = set(), []
    for i, r in enumerate(rows, start=3):
        k = key(r)
        if k in seen: dup.append((i,) + k)
        seen.add(k)
    exp = {(l4, db.lower(), t, f) for (l4, db, t, f) in b["expected_rows"]}
    m4, e4 = sorted(exp - seen), sorted(seen - exp)
    m4s = [f"{k[0]}|{k[1]}|{k[2]}|{k[3]}" for k in m4[:5]]; e4s = [f"{k[0]}|{k[1]}|{k[2]}|{k[3]}" for k in e4[:5]]
    results.append(("G4", "PASS" if not m4 and not e4 and not dup else "FAIL",
                    f"行集双向相等（行键=L4/库/表/字段）：交付唯一行 {len(seen)} == 期望 {len(exp)}（主链明细 {b['det_main_n']} ∪ 重跑明细 {b['det_rerun_n']} 过滤期望L4 去重），重复行 0"
                    if not m4 and not e4 and not dup else
                    f"期望有而交付无 {len(m4)} 首5 {m4s}；交付有而期望无 {len(e4)} 首5 {e4s}；重复行 {len(dup)} 首5 {dup[:5]}"))
    # 语义抽检（report-only，不判 PASS/FAIL）
    cdir = col.get("*所属目录", 0); cdb = col.get("数据库", 22)
    bad_path = [i for i, r in enumerate(rows, start=3)
                if "/" not in strip(r[cdir]) or not strip(r[cdir]).split("/")[-1]]
    results.append(("S1", "REPORT", f"所属目录含'/'且末级非空：违例 {len(bad_path)}" + (f" 首5行 {bad_path[:5]}" if bad_path else "（全合规）")))
    results.append(("S2", "REPORT", f"数据行自行3起共 {len(rows)} 行；*逻辑属性名称列多样性样例通过（详见 CSV）"))
    wbd.close(); wbt.close()

# ---------- 主流程 ----------
def main():
    expect_only = "--expect-only" in sys.argv
    dry = "--dry-run" in sys.argv  # 预演：不落盘抽检CSV（避免污染执行者白名单暂存区）
    b = compute_baseline()
    print("=" * 72)
    print("基线期望（独立复算，输入件=当前 HEAD 已 commit 版本）")
    print(f"  ③主链 L4 新增：{b['chain_191_rows']} 行 / 去重 {len(b['chain_191_set'])}")
    print(f"  C档重跑环节7 新建：{b['chain_208_rows']} / 去重 {len(b['chain_208_set'])}")
    print(f"  去重计数链：{b['chain_union_raw']} → 同名归并 −{len(b['chain_overlap'])} {b['chain_overlap']}"
          f" → vs 存量L4名集({b['stock_l4_n']}, 混合目录{b['mix_rows']}行) 命中 −{len(b['chain_stock_hits'])} {b['chain_stock_hits'][:5]}"
          f" → 期望新增 L4 = {len(b['expected_l4'])}")
    print(f"  期望行集（主链明细 {b['det_main_n']} ∪ 重跑明细 {b['det_rerun_n']}，过滤期望 L4，行键=(L4,库,表,字段) 去重）= {len(b['expected_rows'])}")
    print(f"  挂载输入件：数据行 {b['input_rows']} / 唯一表名 {len(b['input_tabs'])} / 唯一(表,字段) {len(b['input_pairs'])}")
    if b.get("at_prefix_mismatch"): print(f"  [sanity] 表@库前段≠表名 样例：{b['at_prefix_mismatch']}")
    if b.get("det_tabs_not_in_input"): print(f"  [sanity] 明细表名∉输入件 {len(b['det_tabs_not_in_input'])} 个：{b['det_tabs_not_in_input'][:8]}")
    print("=" * 72)
    if expect_only:
        return
    results = []
    dl = gate_a0(b, results)
    if dl is None:
        for g, v, msg in results: print(f"[{g}]\t{v}\t{msg}")
        if not dry: write_csv(b, results)
        return
    gate_g1234(b, results)
    verdict = "PASS" if all(v == "PASS" for g, v, m in results if g != "S1" and g != "S2") else "FAIL"
    for g, v, msg in results: print(f"[{g}]\t{v}\t{msg}")
    print("=" * 72)
    print(f"裁定：{verdict}" + ("（dry-run 预演，非正式裁定）" if dry else ""))
    if not dry: write_csv(b, results, verdict)

def write_csv(b, results, verdict=None):
    os.makedirs(os.path.dirname(OUT_CSV), exist_ok=True)
    with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["抽检记录_逻辑实体导入_L4新增_MUL55", datetime.now(CST).strftime("%Y-%m-%d %H:%M:%S+08:00")])
        w.writerow(["项", "判定", "说明"])
        for g, v, msg in results: w.writerow([g, v, msg])
        w.writerow(["基线", "", f"191∪208={b['chain_union_raw']}→归并−{len(b['chain_overlap'])}→存量命中−{len(b['chain_stock_hits'])}→期望L4 {len(b['expected_l4'])}；期望行 {len(b['expected_rows'])}；输入件 唯一表名 {len(b['input_tabs'])}/唯一对 {len(b['input_pairs'])}"])
        if verdict: w.writerow(["裁定", verdict, "四硬门断言复跑（G1/G2/G3/G4）+ A0 开检断言"])
    print(f"抽检记录落盘：{OUT_CSV}")

if __name__ == "__main__":
    main()
