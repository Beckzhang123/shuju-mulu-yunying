#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-141 S0 域级剖析·QC 独立复算（qc-auditor）
裁定对象：d277c9c（最新修订版）＋ 7f2304d（初版，本轮触发交付）
产物：
  1) 机械面复算打印（行数/库集/逐库对账/版本号/域集/分片零切断/F6/白名单/基线）
  2) 缺陷探测：D1 SCS 逐库占比标签错配 / D2 其余5域漂移描述不实 / D3 通道数虚高 / D4 分派表行数自述
  3) 抽检记录 CSV：03_审计/抽检记录_MUL-141_d277c9c_20261109.csv
用法：python3 qc复算_MUL-141_d277c9c.py
"""
import csv, io, json, hashlib, subprocess, os, re, collections, sys

REPO = "/home/knodo/catalog-workspace"
TASK = "20261109_第2.3批_跨域挂载"
C7 = "d277c9c"      # 修订版
C1 = "7f2304d"      # 初版
OUT_CSV = os.path.join(REPO, "03_审计", "抽检记录_MUL-141_d277c9c_20261109.csv")

def sh(*a, **kw):
    return subprocess.run(a, cwd=REPO, capture_output=True, **kw)

def blob(path, commit):
    r = sh("git", "show", f"{commit}:{path}")
    return r.stdout.decode("utf-8-sig") if r.returncode == 0 else None

def blob_md5(path, commit):
    r = sh("git", "show", f"{commit}:{path}")
    return hashlib.md5(r.stdout).hexdigest() if r.returncode == 0 else None

def rows_of(text):
    return list(csv.DictReader(io.StringIO(text)))

def xlsx_input():
    import openpyxl
    p = os.path.join(REPO, TASK, "输入", "需要挂载的表20261109_第2.3批.xlsx")
    ws = openpyxl.load_workbook(p, read_only=True, data_only=True).worksheets[0]
    return list(ws.values)[1:]

def main():
    fails = []
    print("=" * 78)
    print("MUL-141 S0 域级剖析 · QC 独立复算  (对象 %s / 初版 %s)" % (C7, C1))
    print("=" * 78)

    # ---------- A0 开检 ----------
    r = sh("git", "cat-file", "-e", f"{C7}^{{commit}}")
    r2 = sh("git", "merge-base", "--is-ancestor", C7, "HEAD")
    print(f"[A0] commit {C7} 可取证={r.returncode==0} 在master祖先链={r2.returncode==0}")

    zs = rows_of(blob(f"{TASK}/产物/S0_域级剖析.csv", C7))
    fs = rows_of(blob(f"{TASK}/产物/S0_域剖面分派表.csv", C7))
    tl = rows_of(blob(f"{TASK}/产物/S0_表级_L2建议.csv", C7))
    src = rows_of(blob(f"{TASK}/产物/S0_L1L2建议_第2.3批.csv", C7))
    sc = rows_of(blob(f"{TASK}/审计/S0_自证件_快速版.csv", C7))

    inp = xlsx_input()
    lib_rows = collections.Counter(r[6] for r in inp)
    lib_tabs = collections.defaultdict(set)
    tab_libs = collections.defaultdict(set)
    for r_ in inp:
        lib_tabs[r_[6]].add(r_[0]); tab_libs[r_[0]].add(r_[6])

    # ---------- A1 行数/零空 ----------
    blank = [r_["数据库名"] for r_ in zs if not r_["建议L1数据域"].strip() or not r_["建议L2数据主题"].strip()]
    print(f"[A1] 域级剖析行数={len(zs)} (期望18) L1/L2空白={len(blank)} (期望0)")
    if len(zs) != 18: fails.append("A1 行数")
    if blank: fails.append("A1 空白")

    # ---------- A2 库集双向差集 ----------
    a, b = set(lib_rows), {r_["数据库名"] for r_ in zs}
    print(f"[A2] 库集 源-剖析={sorted(a-b)} 剖析-源={sorted(b-a)} 库数={len(a)}")
    if a != b: fails.append("A2 库集")

    # ---------- A3 逐库表数/字段行对账 ----------
    bad = []
    for r_ in zs:
        if int(r_["表数"]) != len(lib_tabs[r_["数据库名"]]): bad.append(("表数", r_["数据库名"]))
        if int(r_["字段行数"]) != lib_rows[r_["数据库名"]]: bad.append(("字段行", r_["数据库名"]))
    print(f"[A3] 逐库不符={len(bad)} (期望0) 合计表={sum(int(r_['表数']) for r_ in zs)} 字段={sum(int(r_['字段行数']) for r_ in zs)}")

    # ---------- A4 版本号 == show ----------
    shown = {}
    for d in ["商品采购", "生产制造", "零售", "信息科技"]:
        out = subprocess.run([sys.executable, "03_审计/域上下文包.py", "show", d],
                             cwd=REPO, capture_output=True).stdout.decode()
        m = re.search(r"版本\s+([0-9a-f]{10})", out)
        shown[d] = m.group(1) if m else None
    vbad = [(r_["数据库名"], r_["建议L1数据域"], r_["域包版本（纯值）"], shown.get(r_["建议L1数据域"]))
            for r_ in zs if r_["域包版本（纯值）"] != shown.get(r_["建议L1数据域"])]
    print(f"[A4] 版本号与 show 不一致={len(vbad)} (期望0) 实测 {shown}")
    if vbad: fails.append("A4 版本")

    # ---------- A5 域集 ⊆ 9 域 / L2 属该 L1 ----------
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(REPO, "04_知识/平台四目录/业务对象20261105.xlsx"),
                                read_only=True, data_only=True).worksheets[0]
    obj = list(ws.values)[1:]
    pairs = collections.defaultdict(set)
    for r_ in obj:
        if r_[0] and r_[2]: pairs[r_[0]].add(r_[2])
    doms = {r_["建议L1数据域"] for r_ in zs}
    lbad = [(r_["数据库名"], r_["建议L1数据域"], r_["建议L2数据主题"])
            for r_ in zs if r_["建议L2数据主题"] not in pairs.get(r_["建议L1数据域"], set())]
    print(f"[A5] 涉及域={sorted(doms)} ⊆9域={doms <= set(pairs)} L2不在册={len(lbad)} (期望0)")
    if not (doms <= set(pairs)): fails.append("A5 域集")
    if lbad: fails.append("A5 L2在册")

    # ---------- A6 分派表合计 / 小计 ----------
    flib = [r_ for r_ in fs if not r_["数据库名"].startswith("【")]
    fsub = [r_ for r_ in fs if r_["数据库名"].startswith("【")]
    print(f"[A6] 分派表 数据行={len(fs)} 库行={len(flib)} 小计行={len(fsub)} 表数合计={sum(int(r_['表数']) for r_ in flib)}")
    if len(flib) != 18 or len(fsub) != 3: fails.append("A6 分派行数")
    if sum(int(r_["表数"]) for r_ in flib) != 292: fails.append("A6 合计")

    # ---------- A7 三片零切断 ----------
    shard = {r_["数据库名"]: r_["建议分片归属"] for r_ in flib}
    viol = [(t, sorted(s), sorted({shard[d] for d in s}))
            for t, s in tab_libs.items() if len(s) >= 2 and len({shard[d] for d in s}) > 1]
    cnt = collections.Counter(shard.values())
    shsum = collections.Counter()
    for r_ in tl: shsum[shard[r_["数据库名"]]] += 1
    print(f"[A7] 跨库同名族={sum(1 for s in tab_libs.values() if len(s)>=2)} 切断={len(viol)} 片表数={dict(shsum)}")
    if viol: fails.append("A7 切断")

    # ---------- A8 F6 六表 vs 2.2 ----------
    F6 = [("scs_cpp", "biz_project_oaprocess_main"), ("scs_cpp", "biz_project_plan"),
          ("scs_cpp", "cpp_dict"), ("scs_cpp", "nc_org_orgs"),
          ("scs_qms", "scmp_dict"), ("scs_ssp", "ssp_dict")]
    t22 = {(r_["数据库名"], r_["表英文名称"]): r_ for r_ in
           rows_of(open(os.path.join(REPO, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv"),
                        encoding="utf-8-sig").read())}
    t23 = {(r_["数据库名"], r_["表英文名称"]): r_ for r_ in tl}
    f6bad = [k for k in F6 if k not in t23 or k not in t22 or
             (t23[k]["建议L1"], t23[k]["建议L2"]) != (t22[k]["建议L1"], t22[k]["建议L2"])]
    print(f"[A8] F6 六表与2.2批���一致={len(f6bad)} (期望0)")

    # ---------- A9 基线 / 白名单 ----------
    base = sh("git", "diff", "--quiet", "0dcfcaa", "--", f"{TASK}/输入/").returncode
    names = sh("git", "-c", "core.quotepath=false", "show", "--name-only", "--format=", C7).stdout.decode().strip().split("\n")
    names = [n for n in names if n.strip()]
    out_scope = [n for n in names if not n.startswith(TASK + "/")]
    pkg_hit = [n for n in names if "域上下文包" in n]
    print(f"[A9] 基线0dcfcaa diff exit={base}(期望0) | {C7} 件数={len(names)} 越界={len(out_scope)} 域包命中={len(pkg_hit)}")
    if base != 0: fails.append("A9 基线")

    # ---------- D1 SCS 逐库占比标签错配（缺陷探测）----------
    print("\n" + "-" * 78)
    print("[D1] SCS 逐库「本库内表级占比」标签 vs 实算")
    zs_ord = {r_["数据库名"]: r_ for r_ in zs}
    d1 = []
    for db in ["db_scm", "scs_cpp", "scs_master_data", "scs_qms", "scs_scm", "scs_ssp", "scs_store_inspection"]:
        sub = [r_ for r_ in tl if r_["数据库名"] == db]
        l1 = zs_ord[db]["建议L1数据域"]; l2 = zs_ord[db]["建议L2数据主题"]
        l1n = sum(1 for r_ in sub if r_["建议L1"] == l1)
        prn = sum(1 for r_ in sub if r_["建议L1"] == l1 and r_["建议L2"] == l2)
        m = re.search(r"本库内表级占比：(\S+) (\d+)/(\d+)", zs_ord[db]["主域占比证据（跨L1库必填）"])
        claim = (m.group(1), int(m.group(2)), int(m.group(3))) if m else None
        bad = claim and (claim[0] != l1 or claim[1] != l1n)
        d1.append((db, claim, l1, l1n, prn, len(sub), bool(bad)))
        print(f"    {db:22s} 标注={claim[0]} {claim[1]}/{claim[2]}  实L1计={l1n}/{len(sub)}  实(L1∧L2)计={prn}/{len(sub)}  {'✗错配' if bad else 'OK'}")
    n_d1 = sum(1 for x in d1 if x[-1])
    print(f"    → 错配库 {n_d1}/7（同一错误另见 锚定说明 §4 表 7 行）")

    # ---------- D2 「其余5域」漂移描述 ----------
    print("\n[D2] 锚定说明 §2.3「其余 5 域均报漂移1件·均为15:27构建」逐域实测")
    d2 = []
    for d in ["财务管理", "人力资源", "品牌创意与营销", "商品企划及设计研发", "预算与经营计划"]:
        o = json.load(open(os.path.join(REPO, f"04_知识/域上下文包/{d}.json"), encoding="utf-8"))
        drift = []
        for s in o["源文件"]:
            h = blob_md5(s["路径"], C1)
            # verify() 读磁盘：该 commit 未跟踪的文件按现盘取值（本项目 L4 索引入库不全）
            src_md5 = h if h else (hashlib.md5(open(os.path.join(REPO, s["路径"]), "rb").read()).hexdigest()
                                   if os.path.exists(os.path.join(REPO, s["路径"])) else "")
            if not src_md5.startswith(s["md5"]):
                drift.append(s["名"])
        d2.append((d, o["生成时间"], o["规则版本"]["命名治理规则"], drift))
        print(f"    {d:14s} 生成{o['生成时间'][:16]} {o['规则版本']['命名治理规则']:14s} 交付时漂移={len(drift)} {drift}")
    # 文档原话：「亦报漂移 1 件」「同源同因，均为 15:27 构建」→ 逐域核两条
    n_d2 = sum(1 for x in d2 if len(x[3]) != 1 or not x[0] or not x[1].startswith("2026-11-09T15:27"))
    print(f"    → 与「漂移1件∧15:27构建」不符 {n_d2} 域："
          + "；".join(f"{x[0]}({x[1][:16]},{len(x[3])}件)" for x in d2
                     if len(x[3]) != 1 or not x[1].startswith("2026-11-09T15:27")))

    # ---------- D3 「N 条通道」虚高 ----------
    print("\n[D3] 证据指针「N 条通道」vs 证据（分通道）实际行/去重通道")
    srcs = {r_["数据库名"]: r_ for r_ in src}
    d3 = []
    for r_ in zs:
        n = int(re.search(r"（(\d+) 条通道）", r_["证据指针"]).group(1))
        ev = srcs[r_["数据库名"]]["证据（分通道）"]
        lines = [l for l in ev.split("\n") if l.strip()]
        marks = set(re.findall(r"(?:^|\n)\s*([①②③④⑤⑥⑦⑧])", ev))
        d3.append((r_["数据库名"], n, len(lines), len(marks)))
    over = sum(1 for x in d3 if x[1] > x[3])
    print(f"    声明=行数者 {sum(1 for x in d3 if x[1]==x[2])}/18；声明>去重通道者 {over}/18；��计虚高 {sum(x[1]-x[3] for x in d3)}")

    # ---------- D4 分派表行数自述 ----------
    print(f"\n[D4] 修订评论自述「分派表 20 行」，实测数据行 {len(fs)}（18库+3小计）")

    # ---------- 抽检 30% 分层 ----------
    print("\n" + "=" * 78)
    import random
    random.seed(141)
    by = collections.defaultdict(list)
    for r_ in tl: by[r_["数据库名"]].append(r_)
    samp = []
    for db in sorted(by):
        k = max(1, round(len(by[db]) * 0.30))
        samp += random.sample(by[db], min(k, len(by[db])))
    print(f"[B] 抽检 {len(samp)}/{len(tl)} = {len(samp)/len(tl)*100:.1f}%（首交付域 30% 档）")

    out = []
    for r_ in samp:
        db, t, cn = r_["数据库名"], r_["表英文名称"], r_["表中文名称"]
        lib_l1 = zs_ord[db]["建议L1数据域"]
        ev = r_["证据"]
        checks = []
        checks.append(("L1==库级L1", r_["建议L1"] == lib_l1, f"{r_['建议L1']} vs {lib_l1}"))
        checks.append(("L2属614该L1", r_["建议L2"] in pairs.get(r_["建议L1"], set()), r_["建议L2"]))
        checks.append(("证据非空", bool(ev.strip()), f"{len(ev)}字"))
        fallback = "落库级 L2" in ev
        checks.append(("有独立映射或显式fallback", (not fallback) or "无同域映射" in ev,
                       "落库级L2" if fallback else "形态映射"))
        ok = all(c[1] for c in checks)
        verdict = "PASS" if ok else "FAIL"
        note = "；".join(f"{n}={('是' if v else '否')}" for n, v, _ in checks)
        out.append([db, t, cn, r_["建议L1"], r_["建议L2"], len(ev), verdict,
                    ("库级L2回退" if fallback else "独立形态映射"), note])

    with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["序号", "数据库名", "表英文名称", "表中文名称", "抽检L1", "抽检L2",
                    "证据长度", "抽检结论", "证据形态", "断言明细"])
        for i, row in enumerate(out, 1):
            w.writerow([i] + row)
    npass = sum(1 for x in out if x[6] == "PASS")
    print(f"[B] 抽检结论：PASS {npass} / FAIL {len(out)-npass}；落盘 {OUT_CSV}")

    print("\n" + "=" * 78)
    print("缺陷汇总：D1 SCS占比标签错配 %d库×2件 / D2 其余5域描述失实 %d域 / D3 通道数虚高 / D4 行数自述" % (n_d1, n_d2))
    print("机械面 FAIL 项：", fails if fails else "无")
    return 0

if __name__ == "__main__":
    sys.exit(main())
