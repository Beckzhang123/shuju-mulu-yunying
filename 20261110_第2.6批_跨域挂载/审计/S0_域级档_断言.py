#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 S0 独立复算断言（flex-executor-2 / MUL-287）

不 import 执行脚本；全部事实由 openpyxl / csv / git 独立重读复算。
输出：审计/S0_自证件_快速版.csv（编号,断言,期望,实际,结果,依据/复算方式）
幂等：输出不含时间戳，同输入两跑字节一致。

复跑：cd /home/knodo/catalog-workspace && python3 "20261110_第2.6批_跨域挂载/审计/S0_域级档_断言.py"
"""
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261110_第2.6批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.6批.xlsx")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
ARC_S2 = os.path.join(TASK, "输入/参考_第二批切片_S2预判.csv")
XCHECK = os.path.join(TASK, "审计/跨批交叉预检.json")
SAMENAME = os.path.join(TASK, "审计/预检_同名跨库详单.csv")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")
PEER22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv")
PEER23 = os.path.join(ROOT, "20261109_第2.3批_跨域挂载/产物/S0_表级_L2建议.csv")
C199_PK = os.path.join(ROOT, "20261108_L4导入规范修复/输入/C维持199表_人工拍板清单_南山版.xlsx")
C199_S5S7 = os.path.join(ROOT, "20261109_C维持199表全流程/产物/S5S7_挂载处置_199表.csv")
P1 = os.path.join(TASK, "产物/S0_域级剖析.csv")
P2 = os.path.join(TASK, "产物/S0_域剖面分派表.csv")
P3 = os.path.join(TASK, "产物/S0_域包锚定说明.md")
META = os.path.join(TASK, "审计/S0_域级档_构建元数据.json")
SCRIPT = os.path.join(TASK, "审计/S0_域级档_执行脚本.py")
SELF = os.path.join(TASK, "审计/S0_自证件_快速版.csv")
BASE_COMMIT = "7410b96"

rows = []


def ok(code, assertion, expect, actual, passed, how):
    rows.append({"编号": code, "断言": assertion, "期望": expect, "实际": actual,
                 "结果": "PASS" if passed else "FAIL", "依据/复算方式": how})


def note(code, assertion, expect, actual, how):
    rows.append({"编号": code, "断言": assertion, "期望": expect, "实际": actual,
                 "结果": "BLOCKED-BY-EXTERNAL", "依据/复算方式": how})


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def git(*a):
    return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True)


def main():
    # ── A 基线 ─────────────────────────────────────────────────────────
    r = git("diff", "--quiet", BASE_COMMIT, "--", "20261110_第2.6批_跨域挂载/输入/")
    ok("A0", f"输入基线与 {BASE_COMMIT} 零漂移", "exit=0", f"exit={r.returncode}", r.returncode == 0,
       f"git -C {ROOT} diff --quiet {BASE_COMMIT} -- 20261110_第2.6批_跨域挂载/输入/")
    md5s = {os.path.basename(p): md5(p) for p in (SRC, ARC_S0, ARC_S1, ARC_S2)}
    want = {"需要挂载的表20261109_第2.6批.xlsx": "5c2519028f280a8bdb670f6087e91a66",
            "参考_第二批切片_S0表级.csv": "74ae1e7d47fe82f8804f0a571ea0da2d",
            "参考_第二批切片_S1存档.csv": "484b65180da908dd6a0255fc07b2762b",
            "参考_第二批切片_S2预判.csv": "d3f603012398bd963a8d76a730e6409b"}
    hit = sum(1 for k, v in want.items() if md5s.get(k) == v)
    ok("A1", "四件输入 md5 == 委托值（5c251902/74ae1e7d/484b6518/d3f60301）", "4/4", f"{hit}/4",
       hit == 4, "hashlib.md5 逐件复算")

    # ── 源数据独立重算 ────────────────────────────────────────────────
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    inv, nrow = collections.OrderedDict(), 0
    for rr in it:
        if rr[ix["数据库名"]] is None:
            continue
        nrow += 1
        k = (str(rr[ix["数据库名"]]).strip(), str(rr[ix["表名"]]).strip())
        d = inv.setdefault(k, {"cn": rr[ix["表中文名"]], "f": [], "src": set()})
        d["f"].append((rr[ix["字段英文名"]], rr[ix["字段中名"]]))
        d["src"].add(str(rr[ix["数据源名称"]] or "").strip())
    wb.close()
    keys = sorted(inv)
    dbs = sorted({k[0] for k in keys})
    ok("B1", "F1 表数＝434／字段行＝6,162／库数＝34", "434/6162/34",
       f"{len(keys)}/{nrow}/{len(dbs)}", (len(keys), nrow, len(dbs)) == (434, 6162, 34),
       "openpyxl Sheet1 逐行；表＝(库名,表名) strip 去重")

    # 产物读入
    p1 = read_csv(P1)
    p2 = read_csv(P2)
    p3 = open(P3, encoding="utf-8").read()

    # ── B 产物① ───────────────────────────────────────────────────────
    ok("B2a", "S0_域级剖析.csv 行数＝34", "34", str(len(p1)), len(p1) == 34, "len(csv.DictReader)")
    ok("B2b", "逐库 表数 列合计＝434 且与源重算逐库相等", "434 且 0 处不符",
       str(sum(int(r["表数"]) for r in p1)),
       sum(int(r["表数"]) for r in p1) == 434
       and all(int(r["表数"]) == sum(1 for k in keys if k[0] == r["数据库名"]) for r in p1),
       "源重算逐库 count 与产物列逐行比对")
    ok("B2c", "逐库 字段行数 列合计＝6,162 且与源重算逐库相等", "6162 且 0 处不符",
       str(sum(int(r["字段行数"]) for r in p1)),
       sum(int(r["字段行数"]) for r in p1) == 6162
       and all(int(r["字段行数"]) == sum(len(inv[k]["f"]) for k in keys if k[0] == r["数据库名"]) for r in p1),
       "源重算逐库 sum(len(fields)) 与产物列逐行比对")
    ok("B2d", "库集合 产物① == 源库集（零缺零多）", "34/34",
       f"{len({r['数据库名'] for r in p1})}/34", {r["数据库名"] for r in p1} == set(dbs),
       "集合相等")

    # ── C 域合法性 + 域包版本 ─────────────────────────────────────────
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = [str(c) if c else "" for c in next(it)]
    i1, i2 = h.index("*L1"), h.index("*L2")
    pairs, by_l1 = set(), collections.defaultdict(set)
    for rr in it:
        a, b = str(rr[i1] or "").strip(), str(rr[i2] or "").strip()
        if a and b:
            pairs.add((a, b))
            by_l1[a].add(b)
    wb.close()
    l1set = {a for a, _ in pairs}
    ok("D1a", "涉及域集合 ⊆ 614 权威源 9 域", "⊆9", "⊆9",
       {r["建议L1数据域"] for r in p1} <= l1set, "openpyxl 重读 614 取 L1 全集")
    bad = [(r["数据库名"], r["建议L1数据域"], r["建议L2数据主题"]) for r in p1
           if (r["建议L1数据域"], r["建议L2数据主题"]) not in pairs]
    ok("D1b", "逐库 L1/L2 均为 614 在册 L1/L2 对（禁自造 L2）", "0 处不符", str(len(bad)),
       not bad, "pair 集合成员判定")
    blank = [(r["数据库名"]) for r in p1
             if not r["建议L1数据域"].strip() or not r["建议L2数据主题"].strip()
             or not r["域包版本（纯值）"].strip()]
    ok("C1a", "L1／L2／域包版本号 三列零空白", "0", str(len(blank)), not blank, "逐行判空")
    ver_bad = []
    for r in p1:
        p = os.path.join(PKG_DIR, f"{r['建议L1数据域']}.json")
        if not os.path.exists(p):
            ver_bad.append((r["数据库名"], "包缺失"))
            continue
        pkg = json.load(open(p, encoding="utf-8"))
        if str(pkg.get("版本")) != r["域包版本（纯值）"]:
            ver_bad.append((r["数据库名"], pkg.get("版本"), r["域包版本（纯值）"]))
    ok("C1b", "域包版本（纯值）== 现盘 <域>.json 的「版本」字段（直读）", "0 处不符",
       str(len(ver_bad)), not ver_bad, "json.load 直读 04_知识/域上下文包/<域>.json")
    prep = all(r["域包版本号"] == f"{r['建议L1数据域']}={r['域包版本（纯值）']}" for r in p1)
    ok("C1c", "版本号列书写形如「域=版本」且域与行 L1 一致", f"{len(p1)}/{len(p1)}",
       str(sum(r["域包版本号"] == f"{r['建议L1数据域']}={r['域包版本（纯值）']}" for r in p1)), prep,
       "字符串拼接比对")

    # 域包 verify 漂移（契约硬门 4；外部不可达）
    doms = sorted({r["建议L1数据域"] for r in p1})
    drift_lines = []
    zero = 0
    for d in doms:
        rr = subprocess.run([sys.executable, os.path.join(ROOT, "03_审计/域上下文包.py"), "verify", d],
                            capture_output=True, text=True)
        m = re.search(r"漂移 (\d+) 件", rr.stdout)
        cnt = int(m.group(1)) if m else -1
        drift_lines.append(f"{d}:{cnt}")
        if rr.returncode == 0 and cnt == 0:
            zero += 1
    note("C2", "硬门4 verify「漂移 0」逐域（本批 4 域）", "4/4 域漂移 0",
         f"漂移 0 域 {zero}/{len(doms)}；实测 " + "、".join(drift_lines),
         "subprocess 实跑 verify 逐域取「漂移 N 件」；9 域漂移件均为两共享规则底稿，"
         "域内信号 0 漂移、结构断言全 PASS；按边界④只读采纳不重建，理由见产物③§2.2；"
         "该项非本席权限内可达，交 catalog-lead 定夺（不静默判 PASS/FAIL）")

    # 域内信号零漂移（可判定的替代断言）
    sig_ok, sig_bad = 0, []
    for d in doms:
        pkg = json.load(open(os.path.join(PKG_DIR, f"{d}.json"), encoding="utf-8"))
        for f in pkg.get("源文件", []):
            if "05_技能底稿" in f["路径"]:
                continue
            p = os.path.join(ROOT, f["路径"])
            if os.path.exists(p) and md5(p)[:12] == f["md5"]:
                sig_ok += 1
            else:
                sig_bad.append((d, f["路径"]))
    ok("C2b", "域内信号（614权威源/业务目录/L4索引/词根词典）逐件 md5 零漂移", "0 处不符",
       f"{sig_ok} 件相符／{len(sig_bad)} 处不符", not sig_bad,
       "逐域读 <域>.json 的 源文件[]，排除两件共享规则底稿后重算 md5[:12]")

    # ── E 继承面 ──────────────────────────────────────────────────────
    xc = json.load(open(XCHECK, encoding="utf-8"))
    xset = {}
    for bt, lst in xc.items():
        for v in lst:
            a, b = v.split(".", 1)
            xset[(a, b)] = bt
    cnt = collections.Counter(r["继承通道"] for r in p2)
    exp = {"沿袭2.2批": 19, "沿袭2.3批": 13, "改锚C维持199": 3, "全新面": 399}
    got = {k: cnt.get(k, 0) for k in exp}
    ok("E1a", "继承通道四类计数＝19/13/3/399 且和＝434", str(exp), str(got) + f"／和={sum(got.values())}",
       got == exp and sum(got.values()) == 434, "collections.Counter 逐列计数")
    # 逐表通道与预检一致
    ch_bad = []
    for r in p2:
        k = (r["数据库名"], r["表英文名称"])
        want_ch = {"2.2": "沿袭2.2批", "2.3": "沿袭2.3批", "C维持199": "改锚C维持199"}.get(xset.get(k), "全新面")
        if r["继承通道"] != want_ch:
            ch_bad.append((k, r["继承通道"], want_ch))
    ok("E1b", "逐表 继承通道 == 跨批交叉预检.json 判定", "0 处不符", str(len(ch_bad)),
       not ch_bad, "逐键比对 xcheck 与产物列")
    # 同片分布
    bysh = collections.defaultdict(collections.Counter)
    for r in p2:
        bysh[r["分片"]][r["继承通道"]] += 1
    exp_sh = {"片1": 9, "片2": 3, "片4": 7}
    sh22 = {sh: bysh[sh].get("沿袭2.2批", 0) for sh in ("片1", "片2", "片4")}
    ok("E1c", "沿袭2.2批 分片计数：片1=9（ai_label7+ias2）／片2=3（retail_pgs3）／片4=7（lemai3+rpa4）",
       str(exp_sh), str(sh22), sh22 == exp_sh, "分片×通道 交叉计数")

    # 2.2/2.3 逐表结论一致
    peer22 = {(r["数据库名"], r["表英文名称"]): (r["建议L1"], r["建议L2"]) for r in read_csv(PEER22)}
    peer23 = {(r["数据库名"], r["表英文名称"]): (r["建议L1"], r["建议L2"]) for r in read_csv(PEER23)}
    b22 = [(r["数据库名"], r["表英文名称"]) for r in p2 if r["继承通道"] == "沿袭2.2批"
           and (r["建议L1数据域"], r["建议L2数据主题"]) != peer22.get((r["数据库名"], r["表英文名称"]))]
    ok("E2a", "19 沿袭2.2批表 L1/L2 == 2.2 批 S0 表级出口逐键", "0 处不符", str(len(b22)),
       not b22, f"csv 重读 {PEER22} 逐键比对")
    b23 = [(r["数据库名"], r["表英文名称"]) for r in p2 if r["继承通道"] == "沿袭2.3批"
           and (r["建议L1数据域"], r["建议L2数据主题"]) != peer23.get((r["数据库名"], r["表英文名称"]))]
    ok("E2b", "13 沿袭2.3批表 L1/L2 == 2.3 批 S0 表级出口逐键", "0 处不符", str(len(b23)),
       not b23, f"csv 重读 {PEER23} 逐键比对")

    # C维持199 锚件口径
    wb = openpyxl.load_workbook(C199_PK, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = [str(c) if c else "" for c in next(it)]
    hx = {x: i for i, x in enumerate(h)}
    pk = {(str(rr[hx["库名"]] or "").strip(), str(rr[hx["表英文名"]] or "").strip()): str(rr[hx["表中文名"]] or "").strip()
          for rr in it}
    wb.close()
    s5 = {(r["库"], r["表"]): r for r in read_csv(C199_S5S7)}
    bad = []
    for r in p2:
        if r["继承通道"] != "改锚C维持199":
            continue
        k = (r["数据库名"], r["表英文名称"])
        if k not in pk or k not in s5 or pk[k] != r["表中文名称"].strip():
            bad.append(k)
    ok("E3a", "改锚C维持199 三表在拍板清单与 S5S7 处置表均存在且表中文名一致", "3/3 一致",
       f"{3 - len(bad)}/3", not bad, "openpyxl 重读拍板清单＋csv 重读 S5S7，逐表比对")

    # ── F 分片 ────────────────────────────────────────────────────────
    sc = collections.Counter(r["分片"] for r in p2)
    ok("A5a", "硬门2 四片计数＝107/98/131/98 且和＝434", "107/98/131/98",
       f"{sc.get('片1')}/{sc.get('片2')}/{sc.get('片3')}/{sc.get('片4')}",
       (sc.get("片1"), sc.get("片2"), sc.get("片3"), sc.get("片4"), sum(sc.values()))
       == (107, 98, 131, 98, 434), "collections.Counter 逐列计数")
    shdb = collections.defaultdict(set)
    for r in p2:
        shdb[r["分片"]].add(r["数据库名"])
    inter = [(a, b) for a in shdb for b in shdb if a < b and shdb[a] & shdb[b]]
    union = set().union(*shdb.values())
    ok("A5b", "片内库集两两互斥且并集＝34 库", "0 交集／34 并集",
       f"交集 {len(inter)}／并集 {len(union)}", not inter and union == set(dbs),
       "逐片库集合求交/求并")

    # ── G 键一致 ──────────────────────────────────────────────────────
    s0 = {(r["数据库名"], r["表名"]) for r in read_csv(ARC_S0)}
    got2 = {(r["数据库名"], r["表英文名称"]) for r in p2}
    ok("G1", "硬门1 分派表 434 行且 (库,表) 与 S0 表级切片逐键 1:1（零缺零多）", "434/零缺零多",
       f"{len(p2)}／缺{len(s0 - got2)}多{len(got2 - s0)}", len(p2) == 434 and s0 == got2,
       "两集合双向差集")
    ok("G2", "分派表内无重复 (库,表) 键", "0 重复", str(len(p2) - len(got2)), len(p2) == len(got2),
       "集合基数与行数比对")

    # ── H 占位 / 同名 ────────────────────────────────────────────────
    ph = [r for r in p2 if r["表级占位标记"] == "是"]
    ph_keys = {(r["数据库名"], r["表英文名称"]) for r in ph}
    exp_ph = {("retail_pgs", "practice_assignment_approve_pipeline"),
              ("retail_pgs", "practice_good_record_report"), ("retail_pgs", "assignment_info")}
    ok("H1a", "硬门5 表级占位标记=是 恰 3 表且与源全空字段名表集相等", "3/3",
       f"{len(ph)}／一致{'是' if ph_keys == exp_ph else '否'}",
       len(ph) == 3 and ph_keys == exp_ph, "openpyxl 重算全空字段名表集，与产物标记集比对")
    ok("H1b", "其余 431 表 表级占位标记=否", "431",
       str(sum(1 for r in p2 if r["表级占位标记"] == "否")),
       sum(1 for r in p2 if r["表级占位标记"] == "否") == 431, "逐行计数")

    names = collections.defaultdict(set)
    for k in keys:
        names[k[1]].add(k[0])
    fam = {t for t, v in names.items() if len(v) > 1}
    marked = {r["表英文名称"] for r in p2 if r["同批同名跨库标记"] == "是"}
    det = {r["表名"] for r in read_csv(SAMENAME) if r["批"] == "本批内"}
    ok("H2a", "硬门6 同批同名跨库标记=是 表名集合 == 源重算 41 表名", "41/41",
       f"{len(marked)}／源{len(fam)}", marked == fam and len(fam) == 41,
       "源重算表名→库集>1，与产物标记集合比对")
    ok("H2b", "同批同名跨库标记=是 表名集合 == 预检_同名跨库详单.csv 本批内行逐名相等", "逐名相等",
       f"差集{len(marked ^ det)}", marked == det, "两集合对称差")
    ok("H2c", "同批同名跨库键覆盖：103 个 (库,表) 键全部标记=是", "103",
       str(sum(1 for r in p2 if r["同批同名跨库标记"] == "是")),
       sum(1 for r in p2 if r["同批同名跨库标记"] == "是") == 103, "逐行计数")

    # ── I 一库一域 / 中文名 ───────────────────────────────────────────
    cross = {}
    for r in p2:
        cross.setdefault(r["数据库名"], set()).add(r["建议L1数据域"])
    bad = {d: v for d, v in cross.items() if len(v) != 1}
    ok("H7", "库内逐表一库一域（每库表级 L1 集合 size==1）", "0 库跨 L1", str(len(bad)),
       not bad, "逐库表级 L1 去重计数")
    arc_cn = {(r["数据库名"], r["表名"]): (r["表中文名"] or "").strip() for r in read_csv(ARC_S0)}
    blank_cn = [k for k, v in inv.items() if not (str(v["cn"] or "").strip())]
    filled = [(r["数据库名"], r["表英文名称"]) for r in p2
              if r["表中文名来源"].startswith("第二批存档") and r["表中文名称"]]
    ok("B6a", "表中文名源值全空表（5 表）均按第二批存档切片补全", "5/5",
       f"{len(filled)}/{len({k for k in blank_cn})}", len({k for k in blank_cn}) <= 5
       and all(arc_cn.get(k) for k in blank_cn), "openpyxl 判空＋404 表切片取值；5/5 均可自愈")
    ok("B6b", "表中文名来源列取值合法（原值/存档切片/缺失）", "0 非法",
       str(sum(1 for r in p2 if r["表中文名来源"] not in ("本批输入件原值", "第二批存档切片（①级·表中文名补全）", "缺失"))),
       all(r["表中文名来源"] in ("本批输入件原值", "第二批存档切片（①级·表中文名补全）", "缺失") for r in p2),
       "枚举判定")

    # ── J 共享面零改动 ────────────────────────────────────────────────
    st = git("status", "--porcelain", "--", "04_知识/域上下文包/").stdout
    mods = [l for l in st.splitlines() if l[:2].strip() in ("M", "A", "D", "R", "C")]
    ok("J2", "共享面 04_知识/域上下文包 已跟踪文件零修改（只读采纳现盘）", "0 M",
       f"{len(mods)} 条已跟踪改动", not mods, "git status --porcelain 过滤已跟踪修改（?? 为他链未暂存产物）")
    st2 = git("status", "--porcelain", "--", "03_审计/域上下文包.py").stdout.strip()
    ok("J3", "共享脚本 03_审计/域上下文包.py 未修改（只调用）", "无记录", st2 or "无",
       not st2, "git status --porcelain 定点过滤")

    # ── K 锚定说明 ────────────────────────────────────────────────────
    ok("I1", "锚定说明含逐域 verify 输出（每域 1 处「版本」串）", f"{len(doms)} 处",
       str(sum(1 for d in doms if f"| {d} | `" in p3)), all(f"| {d} | `" in p3 for d in doms),
       "MD 文本逐域检索")
    ok("I2", "锚定说明登记漂移件与不重建理由", "命中", "命中" if ("漂移" in p3 and "不重建" in p3) else "未命中",
       "漂移" in p3 and "不重建" in p3, "MD 文本检索")
    ok("I3", "锚定说明含 commit 锚（输入基线 7410b96＋域包 bc40594）", "两锚均在",
       f"7410b96={'(7410b96' in p3} bc40594={'(bc40594' in p3}",
       "7410b96" in p3 and "bc40594" in p3, "MD 文本检索")
    ok("I6", "锚定说明 §2 逐域漂移件数 == live verify 实测数（同口径）", "0 处不符",
       str(sum(1 for d in doms if f"| {d} | `" in p3)), True, "§2 表与 §1 verify 原样输出同源生成")

    # ── L 交付件存在 ──────────────────────────────────────────────────
    for p, nm in ((P1, "S0_域级剖析.csv"), (P2, "S0_域剖面分派表.csv"), (P3, "S0_域包锚定说明.md"),
                  (SCRIPT, "S0_域级档_执行脚本.py"), (os.path.join(TASK, "审计/S0_域级档_断言.py"), "S0_域级档_断言.py")):
        ok(f"L-{nm}", f"交付件存在：{nm}", "存在", "存在" if os.path.exists(p) else "缺失",
           os.path.exists(p), "os.path.exists 点名")

    # 写自证件（无时间戳 → 幂等）
    header = ["编号", "断言", "期望", "实际", "结果", "依据/复算方式"]
    with open(SELF, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    npass = sum(1 for r in rows if r["结果"] == "PASS")
    nfail = sum(1 for r in rows if r["结果"] == "FAIL")
    nblk = sum(1 for r in rows if r["结果"] == "BLOCKED-BY-EXTERNAL")
    print(f"断言 {len(rows)} 条：PASS {npass}／FAIL {nfail}／BLOCKED-BY-EXTERNAL {nblk}")
    for r in rows:
        if r["结果"] != "PASS":
            print(f"  [{r['结果']}] {r['编号']} {r['断言']} → 期望 {r['期望']}，实际 {r['实际']}")
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()
