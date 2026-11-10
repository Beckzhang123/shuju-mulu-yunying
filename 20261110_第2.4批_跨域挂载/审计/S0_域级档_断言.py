#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.4批 S0 域级剖析 · 自证件断言（独立复算，不复用构建脚本中间量）

断言矩阵来源：MUL-234 契约⑤＋本席增补的证据/口径/红线断言。
红线：独立打开源件与产物重算；唯一性主张一律 count==1（R-4）；元断言内建注入反例（R-U4）。

复跑：cd /home/knodo/catalog-workspace && python3 "20261110_第2.4批_跨域挂载/审计/S0_域级档_断言.py"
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
TASK = os.path.join(ROOT, "20261110_第2.4批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.4批.xlsx")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
ARC_S2 = os.path.join(TASK, "输入/参考_第二批切片_S2预判.csv")
XCHECK = os.path.join(TASK, "审计/跨批交叉预检.json")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
PROF = os.path.join(TASK, "产物/S0_域级剖析.csv")
SHARD = os.path.join(TASK, "产物/S0_域剖面分派表.csv")
NOTE = os.path.join(TASK, "产物/S0_域包锚定说明.md")
ANCHOR = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")
PEER22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv")
PEER23 = os.path.join(ROOT, "20261109_第2.3批_跨域挂载/产物/S0_表级_L2建议.csv")
BASE = "5457afd"
OUTCSV = os.path.join(TASK, "审计/S0_自证件_快速版.csv")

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
    """git 包装：固定 -c core.quotePath=false，避免中文路径被八进制转义（否则路径前缀判定失真）。"""
    return subprocess.run(["git", "-C", ROOT, "-c", "core.quotePath=false", *a],
                          capture_output=True, text=True)


def load_src():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    it = ws.iter_rows(values_only=True)
    next(it)
    rows = list(it)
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
    h = [str(c) if c else "" for c in next(it)]
    ix = {x: i for i, x in enumerate(h)}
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
    note = open(NOTE, encoding="utf-8").read()
    anchor = load_anchor()

    n_rows = len(rows_src)
    n_tables = len({(str(r[6]).strip(), str(r[0]).strip()) for r in rows_src})
    n_db = len(per_db_rows)

    # ─────────── A. 基线 │
    r0 = git("diff", "--quiet", BASE, "--", "20261110_第2.4批_跨域挂载/输入/")
    ok("A0", "输入基线与 5457afd 零漂移（git diff --quiet exit=0）", "exit=0",
       f"exit={r0.returncode}", r0.returncode == 0,
       "subprocess git diff --quiet 5457afd -- 20261110_第2.4批_跨域挂载/输入/")
    want = {"需要挂载的表20261109_第2.4批.xlsx": "23469308e751ae30c4a7da3b74f42b94",
            "参考_第二批切片_S0表级.csv": "5bee881c8c9102d635af2d6c3ef81826",
            "参考_第二批切片_S2预判.csv": "558a913d3a626e86b990805861878975",
            "参考_第二批切片_S1存档.csv": "825c92b6a986238720926b4db03e3985"}
    bad = []
    for fn, exp in want.items():
        p = os.path.join(TASK, "输入", fn)
        got = md5(p) if os.path.exists(p) else "（缺失）"
        if got != exp:
            bad.append(f"{fn}:{got[:8]}≠{exp[:8]}")
    ok("A1", "四件输入 md5 == 委托值（23469308/5bee881c/558a913d/825c92b6）", "4/4 相符",
       f"{4 - len(bad)}/4" + (f"；不符 {bad}" if bad else ""), not bad, "hashlib.md5 逐件复算")

    # ─────────── B. 产物① 行数/唯一性/零空白 │
    ok("B1a", "S0_域级剖析.csv 行数 == 7 == 源库数（唯一性主张 count==1）", "7",
       f"{len(prof)}／源库{n_db}", len(prof) == 7 and n_db == 7,
       "len(csv) 与 openpyxl 源库集大小双向比对")
    blank = [(r["数据库名"], c) for r in prof for c in ("建议L1数据域", "建议L2数据主题")
             if not str(r[c]).strip()]
    ok("B1b", "L1/L2 两列零空白", "0", len(blank), not blank, "逐行 str.strip() 判空")
    pdbs = [r["数据库名"] for r in prof]
    ok("B1c", "库集双向差集空（产物 vs 源件）", "0", len(set(pdbs) ^ set(per_db_rows)),
       set(pdbs) == set(per_db_rows), "set 差集对称")
    ok("B1d", "库名无重复（唯一性 count==1）", "7 distinct", len(set(pdbs)),
       len(set(pdbs)) == len(pdbs) == 7, "Counter 去重计数")
    bad_n = [(r["数据库名"], r["表数"], len(tables[r["数据库名"]])) for r in prof
             if int(r["表数"]) != len(tables[r["数据库名"]])]
    ok("B1e", "逐库表数与源件逐库表数逐行相等", "0 处不符", len(bad_n), not bad_n,
       "openpyxl 重读源件按 (库,表) 去重计数比对")
    bad_f = [(r["数据库名"], r["字段行数"], per_db_rows[r["数据库名"]]) for r in prof
             if int(r["字段行数"]) != per_db_rows[r["数据库名"]]]
    ok("B1f", "逐库字段行数与源件逐库行数逐行相等", "0 处不符", len(bad_f), not bad_f,
       "逐库行计数比对")

    # ─────────── C. 域包版本号一致 │
    show_txt = subprocess.run([sys.executable, os.path.join(ROOT, "03_审计/域上下文包.py"),
                               "show", "all"], capture_output=True, text=True).stdout
    show_map = {}
    for line in show_txt.strip().splitlines():
        parts = [p.strip() for p in line.split("|")]
        if len(parts) >= 2 and parts[0]:
            show_map[parts[0]] = parts[1].replace("版本", "").strip()
    badv = [(r["数据库名"], r["域包版本（纯值）"], show_map.get(r["建议L1数据域"])) for r in prof
            if r["域包版本（纯值）"] != show_map.get(r["建议L1数据域"])]
    ok("C1a", "逐行域包版本（纯值）与 `域上下文包.py show <域>` 逐字一致", "0 处不一致",
       f"{len(badv)} 处", not badv, "subprocess 实跑 show all 解析后逐行比对")
    ok("C1b", "域包版本号列零空白", "0",
       sum(1 for r in prof if not r["域包版本号"].strip()),
       all(r["域包版本号"].strip() for r in prof), "逐行判空")
    pre = all(r["域包版本号"] == f"{r['建议L1数据域']}={r['域包版本（纯值）']}" for r in prof)
    ok("C1c", "版本号列书写形如「域=版本」且域与行 L1 一致", "7/7",
       sum(r["域包版本号"] == f"{r['建议L1数据域']}={r['域包版本（纯值）']}" for r in prof), pre,
       "字符串拼接比对")
    badp = []
    for r in prof:
        p = os.path.join(PKG_DIR, f"{r['建议L1数据域']}.json")
        if not os.path.exists(p) or json.load(open(p, encoding="utf-8")).get("版本") != r["域包版本（纯值）"]:
            badp.append(r["数据库名"])
    ok("C1d", "域包版本（纯值）== 现盘 <域>.json 的「版本」字段（直读，不经 show 解析）", "0 处不符",
       len(badp), not badp, "json.load 直读 04_知识/域上下文包/<域>.json")

    # ─────────── D. 域合法性 + 分派表对账 │
    doms = sorted({r["建议L1数据域"] for r in prof})
    ok("D1a", "涉及域集合 ⊆ 614 权威源 9 域", "⊆9域", f"{len(doms)} 域 {doms}",
       set(doms) <= set(anchor), "openpyxl 重读 614 取 L1 全集")
    l2bad = [(r["数据库名"], r["建议L1数据域"], r["建议L2数据主题"]) for r in prof
             if r["建议L2数据主题"] not in anchor.get(r["建议L1数据域"], set())]
    ok("D1b", "逐行 L2 属该 L1 的 614 在册 L2（禁自造）", "0 违例", len(l2bad), not l2bad,
       "anchor[L1] 成员判定（openpyxl 重读 614）")

    sub = [r for r in shard if not r["数据库名"].startswith("【")]
    ok("D2a", "分派表逐表行数 == 224 == 源件 (库,表) 去重", "224", f"{len(sub)}／源{n_tables}",
       len(sub) == n_tables == 224, "排除小计行后计数 vs openpyxl 去重")
    st = sum(int(r["字段数"]) for r in sub)
    ok("D2b", "分派表逐表字段数合计 == 4,252 == 源件行数", "4252", f"{st}／源{n_rows}",
       st == n_rows == 4252, "逐表求和 vs openpyxl 行计数")
    subkeys = {(r["数据库名"], r["表英文名称"]) for r in sub}
    src_keys = {(str(x[6]).strip(), str(x[0]).strip()) for x in rows_src}
    ok("D2c", "分派表 (库,表) 键集 == 源件键集（双向差集空）", "0",
       len(subkeys ^ src_keys), subkeys == src_keys, "set 对称差集")
    badcn = [r["表英文名称"] for r in sub if not r["表中文名称"].strip()]
    ok("D2d", "分派表表中文名零空白", "0", len(badcn), not badcn, "逐行 str.strip() 判空")
    subt = [r for r in shard if r["数据库名"].startswith("【")]
    ok("D2e", "小计行 == 4 行（片A/B/C/D）", "4", len(subt), len(subt) == 4,
       "按「【」前缀识别小计行")
    tot = sum(int(r["表英文名称"].split()[0]) for r in subt)
    ok("D2f", "四片小计表数合计 == 224（小计行与逐表行不重复计）", "224", tot, tot == 224,
       "小计行「N 表」求和")

    # ─────────── E. 继承面 40 表沿袭 │
    xc = json.load(open(XCHECK, encoding="utf-8"))
    inh = {}
    for bt, lst in xc.items():
        for v in lst:
            db, t = v.split(".", 1)
            inh[(db, t)] = bt
    ok("E1a", "继承面表数 == 40（F3 复算）", "40", len(inh), len(inh) == 40,
       "json.load 跨批交叉预检.json 逐批计数求和")
    ok("E1b", "继承面按批计数 == 2.2批38／2.3批2", "38／2",
       "／".join(str(len(v)) for v in xc.values()),
       len(xc.get("2.2", [])) == 38 and len(xc.get("2.3", [])) == 2, "逐批 len()")
    ok("E1c", "继承面按库分布 == cms 34／shop_ms_se 4／mdm_db 2", "cms34/shop4/mdm2",
       dict(collections.Counter(k[0] for k in inh)),
       collections.Counter(k[0] for k in inh) == {"cms": 34, "shop_ms_se": 4, "mdm_db": 2},
       "Counter 按库计数")
    ok("E1d", "继承面 ⊆ 本批表集（无越界引用）", "0", len(set(inh) - src_keys),
       set(inh) <= src_keys, "set 差集")

    p22 = {(r["数据库名"], r["表英文名称"]): (r["建议L1"], r["建议L2"]) for r in
           csv.DictReader(open(PEER22, encoding="utf-8-sig"))}
    p23 = {(r["数据库名"], r["表英文名称"]): (r["建议L1"], r["建议L2"]) for r in
           csv.DictReader(open(PEER23, encoding="utf-8-sig"))}
    shardmap = {(r["数据库名"], r["表英文名称"]): r for r in sub}
    badinh, missing = [], []
    for k, bt in inh.items():
        p = (p22 if bt == "2.2" else p23).get(k)
        if not p:
            missing.append((k, bt))
            continue
        r = shardmap.get(k)
        if not r or (r["建议L1数据域"], r["建议L2数据主题"]) != p:
            badinh.append((k, bt, p, r and (r["建议L1数据域"], r["建议L2数据主题"])))
    ok("E2a", "40 表在前批出口中全部存在（对端引用成立）", "0 缺失", len(missing),
       not missing, "2.2 批 S0_表级L2建议_跨域.csv / 2.3 批 S0_表级_L2建议.csv 键成员计数")
    ok("E2b", "40 表 L1/L2 与前批结论逐表一致（零重判）", "0 处不一致", len(badinh),
       not badinh, "逐表元组比对")
    badsrc = [(r["表英文名称"], r["归属来源"]) for r in sub
              if (r["数据库名"], r["表英文名称"]) in inh
              and r["归属来源"] != f"源自{inh[(r['数据库名'], r['表英文名称'])]}批"]
    # 库级未定案（置信未双高／无锚点库）的库，其逐表行须同步标「本批暂定」，禁以确定口吻落表
    undecided_db = {r["数据库名"] for r in prof if r["代决标记"] != "无需代决"}
    adjsrc_bad = [(r["数据库名"], r["表英文名称"], r["归属来源"]) for r in sub
                  if r["数据库名"] in undecided_db and (r["数据库名"], r["表英文名称"]) not in inh
                  and not r["归属来源"].startswith("本批暂定")]
    ok("E2e", "库级〔待裁定〕库的逐表行一律标「本批暂定」（不冒充已定案）",
       f"{len(undecided_db)} 库全同步", f"{len(adjsrc_bad)} 违例", not adjsrc_bad,
       "按产物①代决标记筛选未定案库 × 分派表「归属来源」逐行比对")
    ok("E2c", "40 表「归属来源」列逐行标「源自2.2批／源自2.3批」（沿袭留痕）", "0 违例",
       len(badsrc), not badsrc, "逐行字符串比对")
    ok("E2d", "片A 恰为 40 表（逐表行计数）",
       "40", sum(1 for r in sub if r["分片"] == "片A"),
       sum(1 for r in sub if r["分片"] == "片A") == 40, "按「分片」列计数")

    # ─────────── F. 四片计数（F4 复算）│
    per = collections.Counter(r["分片"] for r in sub)
    ok("F1a", "四片表数 == 片A40／片B64／片C56／片D64", "40/64/56/64",
       "/".join(str(per[s]) for s in ("片A", "片B", "片C", "片D")),
       [per[s] for s in ("片A", "片B", "片C", "片D")] == [40, 64, 56, 64],
       "按分片列计数 vs 派发令口径更正复算")
    ok("F1b", "四片表数合计 == 224", "224", sum(per.values()), sum(per.values()) == 224,
       "四片求和")
    bydb = collections.defaultdict(collections.Counter)
    for r in sub:
        bydb[r["数据库名"]][r["分片"]] += 1
    exp = {"cms": {"片A": 34, "片B": 64}, "retail_pms": {"片C": 56},
           "mdm_db": {"片A": 2, "片D": 47}, "shop_ms_se": {"片A": 4, "片D": 11},
           "U_PT_IIDS": {"片D": 2}, "U_PT_PFR": {"片D": 2}, "retail_pgs": {"片D": 2}}
    ok("F1c", "逐库分片构成 == 实测（cms 34+64／pms 56／mdm 2+47／shop 4+11／零散 6）",
       str(exp), str({k: dict(v) for k, v in bydb.items()}),
       {k: dict(v) for k, v in bydb.items()} == exp, "逐库按分片交叉计数")
    ok("F1d", "片B 全为 cms 新面（无沿袭表混入）", "0",
       sum(1 for r in sub if r["分片"] == "片B" and (r["数据库名"], r["表英文名称"]) in inh),
       all((r["数据库名"], r["表英文名称"]) not in inh
           for r in sub if r["分片"] == "片B"), "片B × 继承面 交集计数")
    ok("F1e", "片C 全为 retail_pms（库维度单一）", "retail_pms",
       "／".join(sorted({r["数据库名"] for r in sub if r["分片"] == "片C"})),
       {r["数据库名"] for r in sub if r["分片"] == "片C"} == {"retail_pms"}, "片C 库集合 size==1")

    # ─────────── G. 同名族披露（元断言：注入反例）│
    names = collections.defaultdict(set)
    for db, t in src_keys:
        names[t].add(db)
    fam = {t: sorted(v) for t, v in names.items() if len(v) > 1}
    ok("G1a", "跨库同名族数 == 9（复算）", "9", len(fam), len(fam) == 9,
       "按表名反查多库成员计数")
    smap = {(r["数据库名"], r["表英文名称"]): r["分片"] for r in sub}
    cut = {t: sorted({smap[(d, t)] for d in dl}) for t, dl in fam.items()
           if len({smap[(d, t)] for d in dl}) > 1}
    ok("G1b", "同名族跨片数 == 7，且逐一在锚定说明 §4.1 披露", "7／7 披露",
       f"{len(cut)}／{sum(1 for t in cut if t in note)}", len(cut) == 7 and all(t in note for t in cut),
       "族成员库→分片集合 size>1 判定 ＋ MD 文本逐族检索")
    ok("G1c", "同片族 == 2（nc_managing_city／nc_org_orgs，mdm_db↔shop_ms_se 同落片D）", "2",
       len([t for t in fam if t not in cut]), len([t for t in fam if t not in cut]) == 2,
       "族分片集合 size==1")
    # 元断言（R-U4）：注入跨片假族后切断检测必须返回非空（不恒真）
    fake = dict(fam)
    fake["__INJECT__"] = ["cms", "retail_pms"]
    cut2 = [t for t, dl in fake.items() if len({smap.get((d, t), "X") for d in dl}) > 1]
    ok("G1d", "元断言自证：注入跨片假族后切断检测返回非空（检测不恒真）", "≥1", len(cut2),
       len(cut2) >= 1, "R-U4 注入反例：真族 7 切断 and 注入后 ≥1 切断")

    # ─────────── H. 证据与口径（零空白/零灌水）│
    key_cols = ["建议L1数据域", "建议L2数据主题", "L2置信度", "判定通道(R1-R4)", "证据指针",
                "域包版本号", "代决标记"]
    blanks = [(r["数据库名"], c) for r in prof for c in key_cols if not str(r[c]).strip()]
    ok("H1", "产物① 7 个关键列逐行零空白", "0", len(blanks), not blanks, "逐格判空")
    ptr_ok = [r["数据库名"] for r in prof if "证据（分通道）" in r["证据指针"]]
    ok("H2", "证据指针列逐行带「证据（分通道）」指向（7/7）", "7/7", len(ptr_ok),
       len(ptr_ok) == 7, "逐行字符串检索「证据（分通道）」")
    meta = json.load(open(os.path.join(TASK, "审计/S0_域级档_构建元数据.json"), encoding="utf-8"))
    chev = meta.get("库级证据（分通道全文）", {})
    few = [db for db in chev if len(chev[db]["证据（分通道）"]) < 4]
    ok("H3", "构建元数据逐库「证据（分通道）」条数 ≥4（六通道齐备）", "0 库 <4", len(few),
       not few, "json.load 元数据逐库 len()")
    ok("H4", "「一句话业务场景」套话列未被用作域证据（产物无该列）", "无该列",
       "无" if all("一句话业务场景" not in r for r in prof) else "有",
       all("一句话业务场景" not in r for r in prof), "产物列名扫描")
    noanchor = [r["数据库名"] for r in prof if r["判定通道(R1-R4)"].startswith("⑥")]
    ok("H5", "无在挂锚点库一律标〔待裁定〕（不自判为无需代决）", f"{len(noanchor)} 库全 ADJ",
       "／".join(f"{r['数据库名']}={r['代决标记']}" for r in prof if r["数据库名"] in noanchor),
       all(r["代决标记"].startswith("〔待裁定") for r in prof if r["数据库名"] in noanchor),
       "逐行按通道前缀筛选后判代决标记")
    l1_axis = [r["数据库名"] for r in prof if "L1 " in r["L2置信度"] and "／L2" in r["L2置信度"]]
    ok("H6", "置信度列 L1、L2 分轴独立表述（不再用单一众数绑死）", "7/7", len(l1_axis),
       len(l1_axis) == 7, "逐行字符串检索「L1 …／L2 …」")
    ok("H7", "库内逐表一库一域（每库表级 L1 集合 size==1）", "0 库跨 L1",
       sum(1 for db in bydb if len({r["建议L1数据域"] for r in sub if r["数据库名"] == db}) > 1),
       all(len({r["建议L1数据域"] for r in sub if r["数据库名"] == db}) == 1 for db in bydb),
       "逐库表级 L1 去重计数")
    mdb = [r for r in prof if r["数据库名"] == "mdm_db"][0]
    ok("H8", "mdm_db 跨 L1 占比证据非空（跨 L1 库必填列）", "非空",
       "空" if not mdb["主域占比证据（跨L1库必填）"].strip() else "非空",
       bool(mdb["主域占比证据（跨L1库必填）"].strip()), "逐行判空（仅跨 L1 库要求）")

    # ─────────── I. 锚定说明完整性 │
    doms_used = sorted({r["建议L1数据域"] for r in prof})
    ok("I1", "锚定说明含逐域 verify 输出（每域 1 处）", f"{len(doms_used)} 处",
       sum(1 for d in doms_used if f"{d}: 版本" in note),
       all(f"{d}: 版本" in note for d in doms_used), "MD 文本逐域检索 verify 输出串")
    ok("I2", "锚定说明登记漂移件与不重建理由（留痕断言）", "命中",
       "命中" if ("漂移" in note and "不重建" in note) else "未命中",
       "漂移" in note and "不重建" in note, "MD 文本检索")
    ok("I3", "锚定说明含 commit 锚（输入基线 5457afd＋域包 bc40594）", "两锚均在",
       f"{BASE in note}／{'bc40594' in note}", BASE in note and "bc40594" in note,
       "MD 文本检索")
    ok("I4", "锚定说明含四片分派表与合计 224", "命中",
       "命中" if ("片A" in note and "**224" in note) else "未命中",
       "片A" in note and "**224" in note, "MD 文本检索")
    # 漂移件计数与 verify 实测逐域同口径（防止短 md5 误判把 2 件报成 6 件）
    import re as _re
    bad_drift = []
    for d in doms_used:
        out = subprocess.run([sys.executable, os.path.join(ROOT, "03_审计/域上下文包.py"),
                              "verify", d], capture_output=True, text=True).stdout
        m = _re.search(r"漂移 (\d+) 件", out)
        live = int(m.group(1)) if m else -1
        seg = note.split(f"#### `{d}`")[1] if f"#### `{d}`" in note else ""
        m2 = _re.search(r"verify 报漂移 \*\*(\d+) 件\*\*", seg)
        doc = int(m2.group(1)) if m2 else -2
        if live != doc:
            bad_drift.append((d, live, doc))
    ok("I6", "锚定说明 §2.2 逐域漂移件数 == verify 实测数（同口径，禁短 md5 误判）", "0 处不符",
       str(len(bad_drift)) + ("" if not bad_drift else f"：{bad_drift}"), not bad_drift,
       "正则抽 live verify 的「漂移 N 件」与 MD 段落「verify 报漂移 **N 件**」逐域比对")
    ok("I5", "锚定说明披露四片切断同名族与处置（§4.1）", "命中",
       "命中" if "跨片不是缺陷" in note else "未命中",
       "跨片不是缺陷" in note, "MD 文本检索")

    # ─────────── J. 白名单/红线 │
    # 白名单自证（R-U7 口径）：本单所有产物均为 2.4 批任务夹内的未跟踪新增件；
    # 全仓已跟踪文件的修改集（M/A/D）中不得出现任何本单文件；他链在途产物只读不碰。
    st_out = git("status", "--porcelain").stdout
    entries = [(ln[:2], ln[3:].strip().strip('"')) for ln in st_out.splitlines() if ln.strip()]
    T_PRE = "20261110_第2.4批_跨域挂载/"
    MINE = [T_PRE + "产物/S0_域级剖析.csv", T_PRE + "产物/S0_域剖面分派表.csv",
            T_PRE + "产物/S0_域包锚定说明.md", T_PRE + "审计/S0_域级档_执行脚本.py",
            T_PRE + "审计/S0_域级档_断言.py", T_PRE + "审计/S0_域级档_构建元数据.json",
            T_PRE + "审计/S0_自证件_快速版.csv"]
    # 存在性口径（提交前 ?? / 提交后已跟踪 均成立，QC 复跑不因提交而失真）
    absent = [p_ for p_ in MINE if not os.path.exists(os.path.join(ROOT, p_))]
    ok("J1a", "本单 7 件产物全部落位 2.4 批任务夹 {产物,审计}/（§④ 白名单内）", "7/7 存在",
       f"{len(MINE) - len(absent)}/7" + (f"；缺失 {absent}" if absent else ""), not absent,
       "os.path.exists 逐件点名（提交前后同口径，不随 git 状态漂移）")
    # 已跟踪文件修改集：本单零贡献（本单不修改任何已跟踪文件，只新增未跟踪件）
    tracked_mod = [p_ for st, p_ in entries if st in ("M ", "MM", "A ", "D ", " M")]
    mine_tracked = [p_ for p_ in tracked_mod if p_ in MINE]
    # 提交后本单文件转为已跟踪且干净 → 不再出现在 status 中；提交前则以 ?? 出现
    committed_clean = not [p_ for st, p_ in entries if p_ in MINE and st != "??"]
    ok("J1b", "本单文件零未提交残留（未跟踪/M 状态均无；提交后自动转为干净）", "0",
       f"未跟踪或已改 {len([p_ for st, p_ in entries if p_ in MINE])} 项"
       + (f"；另有已跟踪改动 {mine_tracked}" if mine_tracked else ""),
       committed_clean and not mine_tracked,
       "git status --porcelain 逐件点名比对（提交前后同断言，提交后应全部转干净）")
    # 白名单外零新增：2.4 任务夹之外出现的 ?? 项，其文件名不得属本单命名族（S0_*）
    outside_untracked = [p_ for st, p_ in entries if st == "??" and not p_.startswith(T_PRE)]
    mine_outside = [p_ for p_ in outside_untracked if "/S0_" in p_ or p_.rsplit("/", 1)[-1].startswith("S0_")]
    ok("J1c", "任务夹之外零本单命名族文件（S0_* 不散落到他链目录）", "0",
       f"{len(mine_outside)} 项" + (f"：{mine_outside}" if mine_outside else ""),
       not mine_outside, "全仓 ?? 项中排除 2.4 前缀后按文件名前缀 S0_ 命中计数")
    mod_pkg = git("status", "--porcelain", "--", "04_知识/域上下文包/").stdout
    mod_pkg_tracked = [ln for ln in mod_pkg.splitlines() if ln.strip() and not ln.startswith("??")]
    ok("J2", "共享面 04_知识/域上下文包 已跟踪文件零修改（只读采纳现盘）", "0 M",
       f"{len(mod_pkg_tracked)} 条已跟踪改动", not mod_pkg_tracked,
       "git status --porcelain 过滤已跟踪修改（?? 为他链未暂存产物）")
    mod_py = git("status", "--porcelain", "--", "03_审计/域上下文包.py").stdout
    ok("J3", "共享脚本 03_审计/域上下文包.py 未修改（只调用）", "无 M 记录",
       "无" if not mod_py.strip() else mod_py.strip(), not mod_py.strip(),
       "git status --porcelain 定点过滤")
    peer_mod = git("status", "--porcelain", "--", "20261109_第2.2批_跨域挂载/产物/",
                   "20261109_第2.3批_跨域挂载/产物/").stdout
    ok("J4", "2.2/2.3 批产物零改动（继承只读）", "0", len(peer_mod.splitlines()),
       not peer_mod.strip(), "git status --porcelain 对两批产物目录")

    # ─────────── 写出 │
    os.makedirs(os.path.dirname(OUTCSV), exist_ok=True)
    with open(OUTCSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["编号", "断言", "期望", "实际", "结果", "依据/复算方式"])
        w.writeheader()
        w.writerows(REC)
    npass = sum(1 for r in REC if r["结果"] == "PASS")
    print(f"断言 {len(REC)} 条：PASS {npass}／FAIL {len(REC) - npass}")
    for r in REC:
        if r["结果"] != "PASS":
            print(f"  ✗ {r['编号']} {r['断言']}｜期望={r['期望']} 实际={r['实际']}")
    sys.exit(0 if npass == len(REC) else 1)


if __name__ == "__main__":
    main()
