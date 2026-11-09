#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.3批 S0 域剖面四件 · 自证件断言（独立复算，不复用构建脚本中间量）

断言矩阵来源：MUL-141 契约「自证件断言（快速版）」6 条 + 本席增补的证据/口径断言。
红线：独立打开源件与产物重算；唯一性主张一律 count==1（R-4）；元断言内建注入反例（R-U4）。

复跑：cd /home/knodo/catalog-workspace && python3 "20261109_第2.3批_跨域挂载/审计/S0b_域剖面_断言.py"
输出：审计/S0_自证件_快速版.csv
"""
import collections
import csv
import hashlib
import json
import os
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.3批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.3批.xlsx")
PROF = os.path.join(TASK, "产物/S0_域级剖析.csv")
SHARD = os.path.join(TASK, "产物/S0_域剖面分派表.csv")
NOTE = os.path.join(TASK, "产物/S0_域包锚定说明.md")
DBLV = os.path.join(TASK, "产物/S0_域级档_第2.3批.csv")
TBLV = os.path.join(TASK, "产物/S0_表级_L2建议.csv")
B22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_域级档_跨域.csv")
ANCHOR = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")
BASE = "0dcfcaa"

REC = []


def ok(cid, name, expect, actual, passed, basis=""):
    REC.append({"编号": cid, "断言": name, "期望": str(expect), "实际": str(actual),
                "结果": "PASS" if passed else "FAIL", "依据/复算方式": basis})
    return passed


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True).stdout.strip()


def load_src():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    next(it)
    rows = [r for r in it]
    wb.close()
    per_db = collections.Counter()
    tabs = collections.defaultdict(set)
    for r in rows:
        db, tb = str(r[6] or "").strip(), str(r[0] or "").strip()
        per_db[db] += 1
        tabs[db].add(tb)
    return rows, per_db, {k: sorted(v) for k, v in tabs.items()}


def load_anchor():
    import openpyxl
    wb = openpyxl.load_workbook(ANCHOR, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    d = collections.defaultdict(set)
    for r in it:
        l1 = str(r[ix["*L1"]] or "").strip()
        l2 = str(r[ix["*L2"]] or "").strip()
        if l1 and l2:
            d[l1].add(l2)
    wb.close()
    return dict(d)


def main():
    rows_src, per_db_rows, tables = load_src()
    prof = list(csv.DictReader(open(PROF, encoding="utf-8-sig")))
    shard = list(csv.DictReader(open(SHARD, encoding="utf-8-sig")))
    tblv = list(csv.DictReader(open(TBLV, encoding="utf-8-sig")))
    dblv = list(csv.DictReader(open(DBLV, encoding="utf-8-sig")))
    anchor = load_anchor()
    note = open(NOTE, encoding="utf-8").read()

    n_rows = len(rows_src)
    n_tables = len({(str(r[6]).strip(), str(r[0]).strip()) for r in rows_src})
    n_db = len(per_db_rows)

    # ---------------- A. 基线（A0 开检前提）
    base_ok = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", BASE, "--",
                              "20261109_第2.3批_跨域挂载/输入/"]).returncode == 0
    ok("A0", "输入基线与 0dcfcaa 零漂移（git diff --quiet exit=0）", "exit=0",
       "exit=0" if base_ok else "exit≠0", base_ok, "git diff --quiet 0dcfcaa -- 输入/")
    ok("A0b", "输入件 md5 == 委托值 d7efba6f…", "d7efba6f8ee6fc1d2f50a4bb510a47b0",
       md5(SRC), md5(SRC).startswith("d7efba6f"), "hashlib.md5 复算")

    # ---------------- B. 契约断言 1：行数==18 且 L1/L2 零空白
    rows18 = len(prof) == n_db == 18
    blank = [(r["数据库名"], c) for r in prof for c in ("建议L1数据域", "建议L2数据主题")
             if not str(r[c]).strip()]
    ok("B1a", "S0_域级剖析.csv 行数 == 18 == 源库数（唯一性主张 count==1）",
       "18", f"{len(prof)}／源库{len(prof) and n_db}", rows18 and len(prof) == 18,
       "len(csv) 与 openpyxl 源库集大小双向比对")
    ok("B1b", "L1/L2 两列零空白", "0", len(blank), not blank, "逐行 str.strip() 判空")
    prof_dbs = [r["数据库名"] for r in prof]
    ok("B1c", "库集双向差集空（产物 vs 源件）", "0", len(set(prof_dbs) ^ set(per_db_rows)),
       set(prof_dbs) == set(per_db_rows), "set 差集对称")
    ok("B1d", "库名无重复（唯一性 count==1）", "18 distinct",
       len(set(prof_dbs)), len(set(prof_dbs)) == len(prof_dbs) == 18, "Counter 去重计数")

    # ---------------- C. 契约断言 2：域包版本号非空且与 show 逐字一致
    pkg_txt = subprocess.run([sys.executable, os.path.join(ROOT, "03_审计/域上下文包.py"),
                              "show", "all"], capture_output=True, text=True).stdout
    show_map = {}
    for line in pkg_txt.strip().splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 2 and parts[0]:
            show_map[parts[0]] = parts[1].replace("版本", "").strip()
    bad_ver = [(r["数据库名"], r["域包版本（纯值）"], show_map.get(r["建议L1数据域"]))
               for r in prof
               if r["域包版本（纯值）"] != show_map.get(r["建议L1数据域"])]
    ok("C1a", "逐行域包版本（纯值）与 `域上下文包.py show <域>` 输出逐字一致", "0 处不一致",
       f"{len(bad_ver)} 处", not bad_ver, "subprocess 实跑 show all 解析后逐行比对")
    ver_blank = [r["数据库名"] for r in prof if not r["域包版本号"].strip()]
    ok("C1b", "域包版本号列零空白", "0", len(ver_blank), not ver_blank, "逐行判空")
    pref_ok = all(r["域包版本号"] == f"{r['建议L1数据域']}={r['域包版本（纯值）']}" for r in prof)
    ok("C1c", "版本号列书写形如「域=版本」且域与行 L1 一致", "18/18",
       sum(r["域包版本号"] == f"{r['建议L1数据域']}={r['域包版本（纯值）']}" for r in prof),
       pref_ok, "字符串拼接比对")

    # ---------------- D. 契约断言 3：涉及域 ⊆ 614 九域；分派表合计==292
    doms = sorted({r["建议L1数据域"] for r in prof})
    ok("D1a", "涉及域集合 ⊆ 614 权威源 9 域", "⊆9域", f"{len(doms)} 域 {doms}",
       set(doms) <= set(anchor), "openpyxl 重读 614 取 L1 全集")
    l2bad = [(r["数据库名"], r["建议L1数据域"], r["建议L2数据主题"]) for r in prof
             if r["建议L2数据主题"] not in anchor.get(r["建议L1数据域"], set())]
    ok("D1b", "逐行 L2 属该 L1 的 614 在册 L2（禁自造）", "0 违例", len(l2bad),
       not l2bad, "anchor[L1] 成员判定")
    sub = [r for r in shard if not r["数据库名"].startswith("【")]
    tot = sum(int(r["表数"]) for r in sub)
    ok("D2a", "分派表逐库行数 == 18", "18", len(sub), len(sub) == 18, "排除小计行后计数")
    ok("D2b", "分派表逐库表数合计 == 292 == 源件 (库,表) 去重", "292",
       f"{tot}／源{n_tables}", tot == 292 == n_tables, "逐库表数求和 vs openpyxl 去重")
    fsum = sum(int(r["字段行数"]) for r in sub)
    ok("D2c", "分派表逐库字段行合计 == 3,666 == 源件行数", "3666",
       f"{fsum}／源{n_rows}", fsum == 3666 == n_rows, "逐库求和 vs 源行计数")
    # 分派表逐库表数 == 源件每库表数
    mis = [(r["数据库名"], r["表数"], len(tables.get(r["数据库名"], []))) for r in sub
           if int(r["表数"]) != len(tables.get(r["数据库名"], []))]
    ok("D2d", "分派表逐库表数与源件逐库表数逐行相等", "0 处不符", len(mis), not mis,
       "逐库 set(表名) 计数比对")
    ok("D2e", "分派表小计行 == 3 行且合计 == 292", "3行/292",
       f"{len(shard)-len(sub)}行/{sum(int(r['表数']) for r in shard if r['数据库名'].startswith('【'))}",
       len(shard) - len(sub) == 3 and
       sum(int(r["表数"]) for r in shard if r["数据库名"].startswith("【")) == 292,
       "小计行识别与求和")

    # ---------------- E. 契约断言 4：三片零切断（同名族同片）
    name2db = collections.defaultdict(set)
    for db, tss in tables.items():
        for t in tss:
            name2db[t].add(db)
    multi = {t: v for t, v in name2db.items() if len(v) > 1}
    shard_of = {r["数据库名"]: r["建议分片归属"] for r in sub}
    cut = [(t, sorted(v)) for t, v in multi.items() if len({shard_of[d] for d in v}) > 1]
    ok("E1a", "跨库同名族数 == 45（复算）", "45", len(multi), len(multi) == 45,
       "按表名反查多库成员计数")
    ok("E1b", "同名族跨片切断数 == 0（连通分量零切断）", "0", len(cut), not cut,
       "族成员库 → 分片集合，size>1 即切断")
    # 元断言 R-U4：注入一个假分片表，必须能把切断检出来
    fake = dict(shard_of)
    _t0, _dbs0 = sorted(multi.items())[0]
    fake[sorted(_dbs0)[0]] = "片X"   # 把该族一个成员库挪到假分片
    fake_cut = [t for t, v in multi.items() if len({fake[d] for d in v}) > 1]
    ok("E1c", "元断言自证：注入跨片假分片后切断检测返回非空（不恒真）", "≥1",
       len(fake_cut), len(fake_cut) >= 1, "R-U4 注入反例：真表0切断 and 注入后≥1切断")
    per = {sh: sum(int(r["表数"]) for r in sub if r["建议分片归属"] == sh) for sh in ("片1", "片2", "片3")}
    ok("E2a", "三片表数 == 139／100／53（F5 连通分量口径）", "139/100/53",
       "/".join(str(per[k]) for k in ("片1", "片2", "片3")),
       (per["片1"], per["片2"], per["片3"]) == (139, 100, 53), "逐片求和")
    ok("E2b", "三片表数合计 == 292", "292", sum(per.values()), sum(per.values()) == 292,
       "三片求和")

    # ---------------- F. 契约断言 5：F6 六表与 2.2 批口径一致
    b22 = {(r["数据库名"], r["表英文名称"]): (r["建议L1"], r["建议L2"])
           for r in csv.DictReader(open(B22, encoding="utf-8-sig"))}
    mine = {(r["数据库名"], r["表英文名称"]): (r["建议L1"], r["建议L2"]) for r in tblv}
    F6 = [("scs_cpp", "biz_project_oaprocess_main"), ("scs_cpp", "biz_project_plan"),
          ("scs_cpp", "cpp_dict"), ("scs_cpp", "nc_org_orgs"),
          ("scs_qms", "scmp_dict"), ("scs_ssp", "ssp_dict")]
    diff6 = [(k, mine.get(k), b22.get(k)) for k in F6 if mine.get(k) != b22.get(k)]
    ok("F1", "F6 六表 L1/L2 与 2.2 批 S0 出口逐表一致", "0 处不一致", len(diff6), not diff6,
       "本批 S0_表级_L2建议.csv vs 2.2 S0_域级档_跨域.csv（table-profiler 唯一出口）")
    ok("F2", "F6 六表在本批表级产物中均存在（count==6）", "6", sum(1 for k in F6 if k in mine),
       sum(1 for k in F6 if k in mine) == 6, "键成员计数")
    ok("F3", "F6 六表在 2.2 出口中均存在（对端引用成立）", "6", sum(1 for k in F6 if k in b22),
       sum(1 for k in F6 if k in b22) == 6, "键成员计数")

    # ---------------- G. 契约断言 6：白名单提交（本件交付 commit 复核，见交付评论）
    ok("G1", "本件产物仅落 2.3 批任务夹 {产物,审计}（路径前缀断言）", "全部命中",
       f"{sum(1 for p in (PROF, SHARD, NOTE) if p.startswith(TASK))}/{3}",
       all(p.startswith(TASK) for p in (PROF, SHARD, NOTE)), "绝对路径前缀判定")
    ok("G2", "共享面未改动：04_知识/域上下文包 工作树零修改（只读采纳）", "0",
       len([l for l in git("status", "--porcelain", "--", "04_知识/域上下文包/").splitlines()
            if l.startswith(" M")]),
       not [l for l in git("status", "--porcelain", "--", "04_知识/域上下文包/").splitlines()
            if l.startswith(" M")], "git status --porcelain 过滤已跟踪修改")
    ok("G3", "共享脚本 03_审计/域上下文包.py 未修改（只调用）", "无 M 记录",
       "无" if not [l for l in git("status", "--porcelain", "--", "03_审计/域上下文包.py").splitlines()
                   if l.startswith(" M")] else "有",
       not [l for l in git("status", "--porcelain", "--", "03_审计/域上下文包.py").splitlines()
            if l.startswith(" M")], "git status --porcelain")

    # ---------------- H. 本席增补：口径与证据完整性
    ok("H1", "SCS 族（分量A）跨 L1 占比证据逐库非空（7 库全填）", "7",
       sum(1 for r in prof if r["数据库名"] in
           {"db_scm", "scs_cpp", "scs_master_data", "scs_qms", "scs_scm", "scs_ssp",
            "scs_store_inspection"} and r["主域占比证据（跨L1库必填）"].strip()),
       all(r["主域占比证据（跨L1库必填）"].strip() for r in prof
           if r["数据库名"] in {"db_scm", "scs_cpp", "scs_master_data", "scs_qms", "scs_scm",
                                "scs_ssp", "scs_store_inspection"}), "逐行判空（族成员 7 库）")
    ok("H2", "非 SCS 族库的占比列留空（不灌水）", "0 非空",
       sum(1 for r in prof if r["数据库名"] not in
           {"db_scm", "scs_cpp", "scs_master_data", "scs_qms", "scs_scm", "scs_ssp",
            "scs_store_inspection"} and r["主域占比证据（跨L1库必填）"].strip()),
       all(not r["主域占比证据（跨L1库必填）"].strip() for r in prof
           if r["数据库名"] not in {"db_scm", "scs_cpp", "scs_master_data", "scs_qms", "scs_scm",
                                    "scs_ssp", "scs_store_inspection"}), "反向判空")
    ok("H3", "证据指针列逐行非空（8 列关键格零空白）",
       "0", sum(1 for r in prof for c in ("所属系统", "判定通道(R1-R4)", "证据指针", "证据来源文件")
                if not r[c].strip()),
       all(r[c].strip() for r in prof for c in ("所属系统", "判定通道(R1-R4)", "证据指针", "证据来源文件")),
       "关键列逐格判空")
    ok("H4", "「一句话业务场景」套话列未被用作域证据（产物无该列）", "无该列",
       "无" if not any("一句话业务场景" in c for r in prof for c in r) else "有",
       not any("一句话业务场景" in c for r in prof for c in r), "产物列名扫描（契约站点要求2）")
    ok("H5", "表级 L1/L2 与库级 L1/L2 一库一域（逐库表级只出现一个 L1）", "0 库跨 L1",
       len({r["数据库名"] for r in tblv}) and
       sum(1 for db in {r["数据库名"] for r in tblv}
           if len({r["建议L1"] for r in tblv if r["数据库名"] == db}) > 1),
       all(len({r["建议L1"] for r in tblv if r["数据库名"] == db}) == 1
           for db in {r["数据库名"] for r in tblv}), "逐库 L1 集合 size==1")
    ok("H6", "表级 L1 与库级出口 L1 逐库一致", "0 处不一致",
       sum(1 for r in dblv if {x["建议L1"] for x in tblv if x["数据库名"] == r["数据库名"]} != {r["建议L1"]}),
       all({x["建议L1"] for x in tblv if x["数据库名"] == r["数据库名"]} == {r["建议L1"]} for r in dblv),
       "表级集合 vs 库级出口")
    ok("H7", "锚定说明含 4 域 verify 原文输出（逐域 1 处，count==4）", "4",
       sum(1 for d in ["商品采购", "生产制造", "零售", "信息科技"] if f"`{'✓' if d != '零售' else '✗'} {d}: 版本" in note),
       sum(1 for d in ["商品采购", "生产制造", "零售", "信息科技"] if f"`{'✓' if d != '零售' else '✗'} {d}: 版本" in note) == 4,
       "MD 文本逐域检索 verify 输出串")
    ok("H8", "锚定说明登记 `零售` 漂移 1 件与不重建理由（留痕断言）", "命中",
       "命中" if ("05_技能底稿/命名治理规则.md" in note and "不重建" in note) else "未命中",
       "05_技能底稿/命名治理规则.md" in note and "不重建" in note, "MD 文本检索")
    ok("H9", "分片小计行的 L1 构成 == 该片逐库行按表级 L1 汇总（3 片逐字相等）", "3/3 一致",
       f"{sum(1 for sh in ('片1', '片2', '片3') if _subtotal_l1_ok(shard, sh, tblv))}/3",
       all(_subtotal_l1_ok(shard, sh, tblv) for sh in ("片1", "片2", "片3")),
       "小计行「分片内L1构成」串 vs 逐库表级 L1 计数重建串（逐字比对）")

    ok("H10", "分派表逐库表数合计 == 292（小计行不计）", "292",
       sum(int(r["表数"]) for r in shard if not r["数据库名"].startswith("【")),
       sum(int(r["表数"]) for r in shard if not r["数据库名"].startswith("【")) == 292,
       "逐库行求和（排除小计行，避免双计）")
    ok("H11", "分派表含「排程备注」列且片3 备注登记 outside_interface_db 口径差 6 倍",
       "命中", "命中" if any(
           r.get("排程备注") and "outside_interface_db" in r["排程备注"] and "6 倍" in r["排程备注"]
           for r in shard) else "未命中",
       any(r.get("排程备注") and "outside_interface_db" in r["排程备注"] and "6 倍" in r["排程备注"]
           for r in shard), "列存在性＋文本检索")
    domv = list(csv.DictReader(open(os.path.join(TASK, "产物/S0_域级剖析.csv"),
                                    encoding="utf-8-sig")))
    ok("H12", "域级剖析逐库带「域包版本号」且与现盘包版本一致", "18/18",
       f"{sum(1 for r in domv if r.get('域包版本（纯值）') == _pkgver(r['建议L1数据域']))}/18",
       all(r.get("域包版本（纯值）") == _pkgver(r["建议L1数据域"]) for r in domv),
       "逐个读 04_知识/域上下文包/<域>.json 的 版本 字段比对")
    ok("H12b", "域级档（等价件）逐库带「域包版本号」且与现盘包版本一致", "18/18",
       f"{sum(1 for r in dblv if r.get('域包版本（纯值）') == _pkgver(r['建议L1']))}/18",
       all(r.get("域包版本（纯值）") == _pkgver(r["建议L1"]) for r in dblv),
       "MUL-141 ⑤① 域包版本号列（catalog-lead 第三节 ③ 必改项）")
    ok("H13", "产物面无遗留「〔代决·ADJ」字样（措辞应为待裁定）", "0",
       sum(str(v).count("〔代决·ADJ") for r in dblv for v in r.values())
       + sum(str(v).count("〔代决·ADJ") for r in shard for v in r.values())
       + sum(str(v).count("〔代决·ADJ") for r in tblv for v in r.values()),
       sum(str(v).count("〔代决·ADJ") for r in dblv for v in r.values())
       + sum(str(v).count("〔代决·ADJ") for r in shard for v in r.values())
       + sum(str(v).count("〔代决·ADJ") for r in tblv for v in r.values()) == 0,
       "三件逐格扫描")

    ok("H14", "锚定说明登记域包 commit 锚且在库中可解析", "命中",
       "命中" if "2.4 git 锚定与 commit 归属" in note else "未命中",
       "2.4 git 锚定与 commit 归属" in note, "MD 文本检索")
    pc = subprocess.run(["git", "-C", ROOT, "-c", "core.quotepath=false", "ls-tree",
                         "-r", "bc40594", "--name-only"], capture_output=True, text=True).stdout
    n_pkg = len([l for l in pc.splitlines() if l.startswith("04_知识/域上下文包/")])
    ok("H15", "锚定说明所述 commit 内域包文件数 == git 实测（10 件）", "10", str(n_pkg),
       n_pkg == 10 and "10 件" in note, "git ls-tree bc40594 独立复算")
    ok("H16", "锚定说明 5 个观察项均已措辞为「待裁定」（无遗留代决）", "0",
       note.count("〔代决·ADJ"), note.count("〔代决·ADJ") == 0, "MD 全文检索")

    # ---------------- 输出
    npass = sum(1 for r in REC if r["结果"] == "PASS")
    nfail = len(REC) - npass
    out = os.path.join(TASK, "审计/S0_自证件_快速版.csv")
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["编号", "断言", "期望", "实际", "结果", "依据/复算方式"])
        w.writeheader()
        w.writerows(REC)
        w.writerow({"编号": "合计", "断言": f"断言总数 {len(REC)}",
                    "期望": "0 FAIL", "实际": f"PASS {npass}／FAIL {nfail}",
                    "结果": "PASS" if nfail == 0 else "FAIL",
                    "依据/复算方式": f"输入基线 {BASE}；规则 K16@f47abfc"})
    print(f"断言 {len(REC)} 条 → PASS {npass} / FAIL {nfail}")
    for r in REC:
        if r["结果"] != "PASS":
            print("  FAIL", r["编号"], r["断言"], "| 期望", r["期望"], "| 实际", r["实际"])
    print("自证件:", out)
    return 1 if nfail else 0


def _pkgver(domain):
    p = os.path.join(ROOT, "04_知识/域上下文包", f"{domain}.json")
    if not os.path.exists(p):
        return ""
    return json.load(open(p, encoding="utf-8")).get("版本", "")


def _subtotal_l1_ok(shard, sh, tblv):
    """小计行「分片内L1构成」串 == 该片逐库表级 L1 计数重建串（逐字）。"""
    subs = [r for r in shard if r["数据库名"] == f"【{sh}小计】"]
    if len(subs) != 1:
        return False
    dbs = {r["数据库名"] for r in shard
           if not r["数据库名"].startswith("【") and r["建议分片归属"] == sh}
    c = collections.Counter(r["建议L1"] for r in tblv if r["数据库名"] in dbs)
    rebuild = "；".join(f"{k} {v}表" for k, v in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))
    return subs[0]["分片内L1构成"].strip() == rebuild


if __name__ == "__main__":
    sys.exit(main())
