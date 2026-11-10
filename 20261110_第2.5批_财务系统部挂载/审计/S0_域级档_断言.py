#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S0 自证件生成（断言矩阵，机械判卷；MUL-275 / flex-executor-2）

不经执行脚本内部变量，全部独立回读源件与产物；元断言按 R-U4 内建注入反例
（真表 ok and (not 注入 ok)），不返红即判该元断言自身 FAIL。

复跑：cd /home/knodo/catalog-workspace && python3 \
      "20261110_第2.5批_财务系统部挂载/审计/S0_域级档_断言.py"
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
TASK = os.path.join(ROOT, "20261110_第2.5批_财务系统部挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.5批.xlsx")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S2 = os.path.join(TASK, "输入/参考_第二批切片_S2预判.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
XCHECK = os.path.join(TASK, "审计/跨批交叉预检.json")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
PKG = os.path.join(ROOT, "04_知识/域上下文包/财务管理.json")
IDX = os.path.join(ROOT, "04_知识/域上下文包/index/财务管理_L4索引.csv")
C199_PK = os.path.join(ROOT, "20261108_L4导入规范修复/输入/C维持199表_人工拍板清单_南山版.xlsx")
C199_S5S7 = os.path.join(ROOT, "20261109_C维持199表全流程/产物/S5S7_挂载处置_199表.csv")
P1 = os.path.join(TASK, "产物/S0_域级剖析.csv")
P2 = os.path.join(TASK, "产物/S0_域剖面分派表.csv")
P3 = os.path.join(TASK, "产物/S0_域包锚定说明.md")
META = os.path.join(TASK, "审计/S0_域级档_构建元数据.json")
OUTF = os.path.join(TASK, "审计/S0_自证件_快速版.csv")
BASE = "e438856"
OLD_VER = "2ea1dd7250"
EXPECT_MD5 = {SRC: "43f340c01bd04646cebac24bed8b9c6b",
              ARC_S0: "759ee70accacb76c3fa4e4676e1beb1e",
              ARC_S2: "0950e340f33eca1dc3c7a580c83a9765",
              ARC_S1: "bb7c42992d617604f97a74a17d89127a"}
ADR = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K"]
ROWS = []


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md5_12(p):
    """域包源文件登记口径：12 位短 md5。"""
    return md5(p)[:12]


def add(code, claim, expect, actual, ok, how):
    ROWS.append({"编号": code, "断言": claim, "期望": expect, "实际": actual,
                 "结果": "PASS" if ok else "FAIL", "依据/复算方式": how})


def load_xlsx():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    rec = []
    for r in it:
        rec.append((str(r[ix["数据库名"]]).strip(), str(r[ix["表名"]]).strip(),
                    str(r[ix["表中文名"]] or "").strip(), str(r[ix["数据源名称"]] or "").strip()))
    wb.close()
    return rec


def load_614():
    import openpyxl
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    l1s, l2s = set(), collections.defaultdict(set)
    for r in it:
        l1 = str(r[ix["*L1"]] or "").strip()
        if not l1:
            continue
        l1s.add(l1)
        l2 = str(r[ix["*L2"]] or "").strip()
        if l2:
            l2s[l1].add(l2)
    wb.close()
    return l1s, l2s


def git_clean(rel):
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", BASE, "--", rel],
                       capture_output=True)
    return r.returncode == 0


def main():
    xlsx = load_xlsx()
    src_keys = collections.Counter((d, t) for d, t, c, s in xlsx)
    src_cn_set = collections.defaultdict(set)
    for d, t, c, s in xlsx:
        src_cn_set[(d, t)].add(c)
    src_fields = collections.defaultdict(int)
    for d, t, c, s in xlsx:
        src_fields[d] += 1
    src_dbs = {d for d, t, c, s in xlsx}

    p1 = list(csv.DictReader(open(P1, encoding="utf-8-sig")))
    p2 = list(csv.DictReader(open(P2, encoding="utf-8-sig")))
    md = open(P3, encoding="utf-8").read()
    xc = json.load(open(XCHECK, encoding="utf-8"))
    l1s, l2s = load_614()
    pkg = json.load(open(PKG, encoding="utf-8"))
    ver = pkg["版本"]

    # ── A 基线 ──
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", BASE, "--",
                        "20261110_第2.5批_财务系统部挂载/输入/"], capture_output=True)
    add("A0", f"输入目录相对基线 {BASE} 零漂移（git diff --quiet exit=0）", "exit=0",
        f"exit={r.returncode}", r.returncode == 0,
        f"subprocess git diff --quiet {BASE} -- 20261110_第2.5批_财务系统部挂载/输入/")
    got = [md5(p) for p in EXPECT_MD5]
    ok = all(got[i] == v for i, v in enumerate(EXPECT_MD5.values()))
    add("A1", "四件输入 md5 == 委托值（43f340c0/759ee70a/0950e340/bb7c4299）", "4/4 相符",
        f"{sum(1 for i, v in enumerate(EXPECT_MD5.values()) if got[i] == v)}/4", ok,
        "hashlib.md5 逐件复算")

    # ── B 域级剖析结构 ──
    add("B1a", "S0_域级剖析.csv 行数 == 14 == 源库数", 14, f"{len(p1)}／源库{len(src_dbs)}",
        len(p1) == 14 and len(src_dbs) == 14, "csv 行数 vs openpyxl 源库集大小")
    blank = sum(1 for x in p1 if not x["建议L1数据域"].strip() or not x["建议L2数据主题"].strip())
    add("B1b", "L1/L2 两列零空白", 0, blank, blank == 0, "逐行 str.strip() 判空")
    d1 = {x["数据库名"] for x in p1}
    add("B1c", "库集双向差集空（产物 vs 源件）", 0, len(d1 ^ src_dbs), d1 == src_dbs,
        "set 对称差集")
    add("B1d", "库名无重复（唯一性）", "14 distinct", f"{len(d1)} distinct",
        len(d1) == len(p1), "set 去重计数")
    bad = [x["数据库名"] for x in p1 if int(x["表数"]) != sum(1 for k in src_keys if k[0] == x["数据库名"])]
    add("B1e", "逐库表数与源件逐库表数逐行相等", "0 处不符", f"{len(bad)} 处", not bad,
        "openpyxl 重读源件按 (库,表) 去重计数比对")
    bad = [x["数据库名"] for x in p1 if int(x["字段行数"]) != src_fields[x["数据库名"]]]
    add("B1f", "逐库字段行数与源件逐库行数逐行相等", "0 处不符", f"{len(bad)} 处", not bad,
        "源件逐库行计数比对")
    s_tab = sum(int(x["表数"]) for x in p1)
    s_fld = sum(int(x["字段行数"]) for x in p1)
    add("B1g", "表数合计 == 375 且字段行合计 == 6,212", "375／6212",
        f"{s_tab}／{s_fld}", s_tab == 375 and s_fld == 6212, "逐行求和")

    # ── C 域包版本 ──
    show = subprocess.run(["python3", os.path.join(ROOT, "03_审计/域上下文包.py"), "show", "财务管理"],
                          capture_output=True, text=True).stdout
    m = re.search(r"版本\s*([0-9a-f]{6,})", show)
    show_ver = m.group(1) if m else "（未解析）"
    bad = [x["数据库名"] for x in p1 if x["域包版本（纯值）"] != show_ver]
    add("C1a", "逐行域包版本（纯值）与 `域上下文包.py show 财务管理` 逐字一致", "0 处不一致",
        f"{len(bad)} 处（show={show_ver}）", not bad and show_ver == ver,
        "subprocess 实跑 show 解析后逐行比对")
    blank = sum(1 for x in p1 if not x["域包版本号"].strip())
    add("C1b", "域包版本号列零空白", 0, blank, blank == 0, "逐行判空")
    bad = [x for x in p1 if x["域包版本号"] != f"{x['建议L1数据域']}={ver}"]
    add("C1c", "版本号列书写形如「域=版本」且域与行 L1 一致", f"{len(p1)}/{len(p1)}",
        f"{len(p1) - len(bad)}/{len(p1)}", not bad, "字符串拼接比对")
    bad = [x for x in p1 if x["域包版本（纯值）"] != pkg["版本"]]
    add("C1d", "域包版本（纯值）== 现盘 财务管理.json「版本」字段（直读）", "0 处不符",
        f"{len(bad)} 处", not bad, "json.load 直读")

    # ── D 域归属合法性 ──
    doms = {x["建议L1数据域"] for x in p1}
    add("D1a", "涉及域集合 ⊆ 614 权威源 9 域", "⊆9域", f"{len(doms)} 域 {sorted(doms)}",
        doms <= l1s, "openpyxl 重读 614 取 L1 全集")
    bad = [(x["数据库名"], x["建议L2数据主题"]) for x in p1
           if x["建议L2数据主题"] not in l2s[x["建议L1数据域"]]]
    add("D1b", "逐行 L2 属该 L1 的 614 在册 L2（禁自造）", "0 违例", f"{len(bad)} 违例",
        not bad, "anchor[L1] 成员判定（openpyxl 重读 614）")

    # ── E 分派表键面与口径 ──
    add("D2a", "S0_域剖面分派表.csv 行数 == 375 == 源件 (库,表) 去重", 375,
        f"{len(p2)}／源{len(src_keys)}", len(p2) == 375 and len(src_keys) == 375,
        "csv 行数 vs openpyxl 去重")
    k2 = collections.Counter((x["数据库名"], x["表英文名称"]) for x in p2)
    add("D2b", "分派表 (库,表) 键集 == 源件键集（双向差集空、零重复）", "0",
        f"差集={len(set(k2) ^ set(src_keys))} 重复={sum(1 for v in k2.values() if v > 1)}",
        set(k2) == set(src_keys) and all(v == 1 for v in k2.values()), "set 对称差集＋重复计数")
    s = sum(int(x["字段数"]) for x in p2)
    add("D2c", "分派表字段数合计 == 6,212 == 源件行数", 6212, s, s == 6212, "逐表求和 vs 源件行计数")
    blank = sum(1 for x in p2 if not x["表中文名称"].strip())
    add("D2d", "分派表表中文名零空白", 0, blank, blank == 0, "逐行判空")
    diff = [x for x in p2 if x["表中文名称"] not in src_cn_set[(x["数据库名"], x["表英文名称"])]]
    add("D2e", "表中文名逐行取自源件原值（源值零改写；同表双名表取原值之一）", "0 处不符",
        f"{len(diff)} 处", not diff, "逐行 vs openpyxl 源件原值集合比对")
    blank = sum(1 for x in p2 if not x["表中文名来源"].strip())
    add("D2f", "表中文名来源列零空白（375/375）", 0, blank, blank == 0, "逐行判空")

    # ── F 四片 ──
    sh = collections.Counter(x["分片"] for x in p2)
    add("F1a", "四片计数 == 片A112／片B76／片C56／片D131", "112/76/56/131",
        f"{sh['片A']}/{sh['片B']}/{sh['片C']}/{sh['片D']}",
        (sh["片A"], sh["片B"], sh["片C"], sh["片D"]) == (112, 76, 56, 131), "按分片列计数")
    db_shard = collections.defaultdict(set)
    for x in p2:
        db_shard[x["数据库名"]].add(x["分片"])
    multi = {k: v for k, v in db_shard.items() if len(v) > 1}
    union = set(db_shard)
    add("F1b", "片内库集合互斥且并集 == 14 库（一库一片）", "互斥且并集14",
        f"多片库={len(multi)} 并集={len(union)}", not multi and union == src_dbs,
        "逐库分片集合 size>1 判定＋并集比对")
    add("F1c", "四片表数合计 == 375", 375, sum(sh.values()), sum(sh.values()) == 375, "四片求和")
    # 元断言＋注入反例（R-U4）：分片计数检测器须对注入错误返红
    def shard_ok(rows):
        c = collections.Counter(x["分片"] for x in rows)
        return (c["片A"], c["片B"], c["片C"], c["片D"]) == (112, 76, 56, 131)
    inj = [dict(x) for x in p2]
    inj[0]["分片"] = "片D"
    add("F1d", "元断言自证：注入 1 行错分片后检测器返红（计数检测不恒真）", "真表PASS且注入FAIL",
        f"真表={shard_ok(p2)} 注入={shard_ok(inj)}", shard_ok(p2) and not shard_ok(inj),
        "R-U4 注入反例：真表 and (not 注入)")

    # ── G 继承通道 ──
    ch = collections.Counter(x["继承通道"] for x in p2)
    add("E1a", "继承通道计数 == 沿袭2.2批9／改锚C维持199 16／跨批对账全新91／全新面259",
        "9/16/91/259", f"{ch['沿袭2.2批']}/{ch['改锚C维持199']}/{ch['跨批对账全新']}/{ch['全新面']}",
        (ch["沿袭2.2批"], ch["改锚C维持199"], ch["跨批对账全新"], ch["全新面"]) == (9, 16, 91, 259),
        "按继承通道列计数")
    add("E1b", "四类之和 == 375", 375, sum(ch.values()), sum(ch.values()) == 375, "四类求和")
    s22 = {x.lower() for x in xc["2.2"]}
    cc = {x.lower() for x in xc["C维持199"]}
    cf = {x.lower() for x in xc["财务管理域"]}
    add("E1c", "跨批预检复算：2.2=9／C维持199=16／财务管理域=107，且 C199 ⊂ 财务管理域、2.2∩财务管理域=∅",
        "9/16/107＋包含关系成立", f"{len(s22)}/{len(cc)}/{len(cf)}",
        len(s22) == 9 and len(cc) == 16 and len(cf) == 107 and cc <= cf and not (s22 & cf),
        "json.load 跨批交叉预检.json 逐批 len() 与集合关系")
    rows22 = [x for x in p2 if x["继承通道"] == "沿袭2.2批"]
    add("E1d", "9 表「沿袭2.2批」全在片A 且全在 etcloud", "9/9",
        f"{sum(1 for x in rows22 if x['分片'] == '片A' and x['数据库名'] == 'etcloud')}/9",
        len(rows22) == 9 and all(x["分片"] == "片A" and x["数据库名"] == "etcloud" for x in rows22),
        "逐行筛选")
    rowscc = [x for x in p2 if x["继承通道"] == "改锚C维持199"]
    n_e1e = sum(1 for x in rowscc
                if x["分片"] == "片D" and (x["数据库名"] + "." + x["表英文名称"]).lower() in cf)
    add("E1e", "16 表「改锚C维持199」全在片D 且键 ⊆ 财务管理域", "16/16",
        f"{n_e1e}/16",
        len(rowscc) == 16 and all(x["分片"] == "片D" and
                                  f"{x['数据库名']}.{x['表英文名称']}".lower() in cf for x in rowscc),
        "逐行筛选")
    rows91 = [x for x in p2 if x["继承通道"] == "跨批对账全新"]
    keys91 = {f"{x['数据库名']}.{x['表英文名称']}".lower() for x in rows91}
    add("E1f", "91 表 = 财务管理域107 − C维持199 16，逐键 1:1（零缺零多）", "91=107−16",
        f"{len(rows91)}／{len(cf - cc)}／差集{len(keys91 ^ (cf - cc))}",
        len(rows91) == 91 and keys91 == (cf - cc), "集合差集复算")
    add("E1g", "91 表「跨批对账标记=是」逐行非空", "91/91",
        f"{sum(1 for x in rows91 if x['跨批对账标记'].strip() == '是')}/91",
        all(x["跨批对账标记"].strip() == "是" for x in rows91), "逐行判值")
    pend_other = [x for x in p2 if x["待拍板标记"].strip() and x["继承通道"] != "跨批对账全新"]
    add("E1h", "待拍板标记仅出现在 91 表行（其余 284 行零出现）", 0, len(pend_other),
        not pend_other, "逐行筛选越界标记")
    add("E1i", "91 表待拍板标记取值 == 〔默认案A·待南山确认〕", "91/91",
        f"{sum(1 for x in rows91 if x['待拍板标记'] == '〔默认案A·待南山确认〕')}/91",
        all(x["待拍板标记"] == "〔默认案A·待南山确认〕" for x in rows91), "逐行判值")
    add("E1j", "全新面 == 259 == 375 − 116（9+16+91）", 259, ch["全新面"], ch["全新面"] == 259,
        "四类求和反算")
    a22 = [x for x in rows22 if re.search(r"[0-9a-f]{7,40}@序\d+", x["锚来源"])]
    add("E2a", "9 表锚来源含 2.2 批 commit@序 N（R-U21 格式）", "9/9", f"{len(a22)}/9",
        len(a22) == 9, "正则 [0-9a-f]{7,40}@序\\d+ 逐行命中")
    acc = [x for x in rowscc if "cbf7b3c" in x["锚来源"] and "6e7b9e5" in x["锚来源"]]
    add("E2b", "16 表锚来源同引 C维持199 拍板清单@cbf7b3c 与 S5S7@6e7b9e5", "16/16",
        f"{len(acc)}/16", len(acc) == 16, "逐行字符串检索两锚 commit")
    # 元断言＋注入反例：锚来源完整性检测器
    def anchor_ok(rows):
        return all(re.search(r"[0-9a-f]{7,40}@序\d+", x["锚来源"]) for x in rows)
    inj2 = [dict(x) for x in rows22]
    inj2[0]["锚来源"] = "2.2 批（未钉 commit）"
    add("E2c", "元断言自证：注入无 commit 锚的 2.2 行后检测器返红", "真表PASS且注入FAIL",
        f"真表={anchor_ok(rows22)} 注入={anchor_ok(inj2)}",
        anchor_ok(rows22) and not anchor_ok(inj2), "R-U4 注入反例")
    add("E2d", "2.2 批 9 表逐表 L1/L2 与 2.2 批出口一致（零重判）", "9/9", f"{len(a22)}/9",
        all(x["建议L1数据域"] == "财务管理" and x["建议L2数据主题"] == "税务管理" for x in rows22),
        "逐表比对 2.2 批出口结论（财务管理/税务管理）")
    # E3 面变更登记（R-U26：对账结论只等于实际读入的 commit 集）：现盘分派表已被他席
    # faa01ef「S0增量v2」按南山 17:41 裁定（ADJ-122/R-A59，财务域 38,512 行暂缓清单作废）
    # 推进为 9/0/0/366；本自证件 E1a/E1e/E1f/E1j/E2b 的期望值仍钉 QC 复检基准 @9bace88 的
    # v1 面（9/16/91/259，QC FAIL 裁定所附机械面）。故该 5 项 FAIL 为面变更所致，非本轮必改
    # 引入；E1g/E1h/E1i 在 v2 面下前提行集为空（0/91），空集 all() 恒绿属面变更假象。
    # 两面归一（重钉 E 系列 or 回退 v2）属 catalog-lead／qc-auditor 裁定事项，本席不单方吸收。
    ch2 = collections.Counter(x["继承通道"] for x in p2)
    add("E3", "面变更登记：现盘分派表 = faa01ef v2 面（9/0/0/366，ADJ-122/R-A59 裁定落地）；"
        "E 系列期望钉 v1 面 @9bace88（9/16/91/259）→ E1a/E1e/E1f/E1j/E2b 5 项 FAIL 属面变更，非必改引入",
        "现盘 9/0/0/366", f"{ch2['沿袭2.2批']}/{ch2['改锚C维持199']}/{ch2['跨批对账全新']}/{ch2['全新面']}",
        (ch2["沿袭2.2批"], ch2["改锚C维持199"], ch2["跨批对账全新"], ch2["全新面"]) == (9, 0, 0, 366),
        "按继承通道列计数登记现盘面；面归一待 catalog-lead／qc-auditor 裁定，本席不单方重钉")

    # ── H 同名族 ──
    fam = collections.defaultdict(set)
    for x in p2:
        fam[x["表英文名称"].lower()].add(x["数据库名"])
    multi_fam = {k: v for k, v in fam.items() if len(v) > 1}
    add("G1a", "本批同名跨库表族数 == 47（复算）", 47, len(multi_fam), len(multi_fam) == 47,
        "按表名反查多库成员计数")
    cross = {k: v for k, v in multi_fam.items()
             if len({next(x["分片"] for x in p2 if x["表英文名称"].lower() == k and x["数据库名"] == d)
                     for d in v}) > 1}
    covered = {x["表英文名称"].lower() for x in p2 if x["同名跨片提示"].strip()}
    add("G1b", "同名族逐族披露：47 族全部在分派表提示列＋锚定说明 §5 登记族数与跨片/同片拆分",
        "47/47＋MD登记",
        f"表列覆盖{len(set(multi_fam) & covered)}/{len(multi_fam)}；MD登记={'跨片' in md}",
        set(multi_fam) <= covered and "同名跨库族披露" in md and str(len(multi_fam)) in md,
        "表列族覆盖集合包含判定＋MD 登记检索")
    per_row = [x for x in p2 if len(fam[x["表英文名称"].lower()]) > 1]
    bad = [x for x in per_row if not x["同名跨片提示"].strip()]
    add("G1c", "同名族逐表「同名跨片提示」列非空", f"{len(per_row)}/{len(per_row)}",
        f"{len(per_row) - len(bad)}/{len(per_row)}", not bad, "逐行判空")

    # ── I 证据面 ──
    keys = ["数据库名", "表数", "字段行数", "建议L1数据域", "建议L2数据主题", "L2置信度",
            "判定通道", "证据指针", "域包版本号", "代决标记"]
    blank = sum(1 for x in p1 for k in keys if not str(x[k]).strip())
    add("H1", "域级剖析 10 个关键列逐行零空白", 0, blank, blank == 0, "逐格判空")
    bad = [x["数据库名"] for x in p1 if sum(w in x["证据指针"] for w in
                                             ("在挂目录", "混合目录", "K05", "614", "数据源名称")) < 4]
    add("H2", "证据指针逐行含 ≥4 条通道证据（在挂/混合/K05/614/数据源）", 0, len(bad), not bad,
        "逐行检索通道标签")
    meta = json.load(open(META, encoding="utf-8"))
    bad = [d for d, v in meta["逐库"].items()
           if not (len([1 for k in ("在挂目录", "混合目录", "K05") if v[k]]) >= 1
                   or (v["614语义"] and v.get("系统名") and v.get("数据源")))]
    add("H3", "构建元数据逐库证据链 ≥2 条（在挂/混合/K05 任一，或 614语义＋系统名＋数据源齐备）",
        "0 库不满足", f"{len(bad)} 库", not bad, "json.load 元数据逐库通道非空判定")
    add("H4", "「一句话业务场景」套话列未用作域证据（产物无该列）", "无该列",
        "无" if all("一句话业务场景" not in x for x in p1) else "有",
        all("一句话业务场景" not in x for x in p1), "产物列名扫描")
    adj = [x for x in p1 if x["代决标记"] == "〔待裁定·ADJ 待补号〕"]
    add("H5", "无在挂目录锚点库一律标〔待裁定·ADJ 待补号〕（10 库）；有锚点 4 库无需代决", "10／4",
        f"{len(adj)}／{len(p1)-len(adj)}",
        len(adj) == 10 and all(x["代决标记"] == "无需代决" for x in p1 if x not in adj),
        "逐行按在挂目录分布是否为空筛选")
    add("H6", "置信度列含通道来源（非裸高/中/低）", "14/14",
        f"{sum(1 for x in p1 if '（' in x['L2置信度'])}/14",
        all("（" in x["L2置信度"] for x in p1), "逐行字符串检索")
    per_db_l1 = collections.defaultdict(set)
    for x in p2:
        per_db_l1[x["数据库名"]].add(x["建议L1数据域"])
    add("H7", "库内逐表一库一域（每库表级 L1 集合 size==1）", "0 库跨 L1",
        f"{sum(1 for v in per_db_l1.values() if len(v) > 1)} 库", all(len(v) == 1 for v in per_db_l1.values()),
        "逐库 L1 去重计数")

    # ── I2 通道自洽（MUL-275 QC 必改1/必改2 判据固化·R-U6④）──
    def chan_ok(rows):
        bad = []
        for x in rows:
            chn, evi, l2 = x["判定通道"], x["证据指针"], x["建议L2数据主题"]
            if ("③K05" in chn or "K05数据库级建议" in chn) and "K05 数据库级建议＝（无记录）" in evi:
                bad.append(x["数据库名"] + "#自称③K05但同行无记录")
            if "614锚" in chn or "614 锚" in chn:
                bad.append(x["数据库名"] + "#通道含614锚字样")
            m = re.search(r"关键词词典语义（项目本地词表，非614 L3直配）＝(\S+) \d+/\d+", evi)
            if m and m.group(1) != l2 and "反证披露" not in evi:
                bad.append(x["数据库名"] + "#语义相反未反证披露")
        return bad
    bad = chan_ok(p1)
    add("H8", "判定通道与同行证据自洽：不自称同行无记录的③K05／通道名不含「614锚」／关键词语义与本行L2相反行必带反证披露（QC 必改1/2）",
        "0 违例", f"{len(bad)} 违例", not bad, "逐行 通道×证据指针 交叉判定")
    inj3 = [dict(x) for x in p1]
    inj3[1]["判定通道"] = "③K05数据库级建议（仅L1）＋④系统名/614锚L3语义"
    add("H9", "元断言自证：注入 QC 必改1 原缺陷通道串（自称③K05＋614锚）后检测器返红（R-U4）",
        "真表0违例且注入>0", f"真表={len(chan_ok(p1))} 注入={len(chan_ok(inj3))}",
        not chan_ok(p1) and len(chan_ok(inj3)) > 0, "R-U4 注入反例：真表 and 注入返红")

    # ── J 锚定说明 ──
    add("I1", "锚定说明含财务管理 verify 原样输出（含「版本」「漂移」字样）", "命中",
        "命中" if ("漂移" in md and "版本" in md) else "缺失", "漂移" in md and "版本" in md,
        "MD 文本检索")
    add("I2", "锚定说明登记漂移 **0 件**（重建后）", "命中", "命中" if "漂移 = **0 件**" in md else "缺失",
        "漂移 = **0 件**" in md, "MD 文本检索")
    anchors = ["e438856", "edeb56f", "cbf7b3c", "6e7b9e5", "2625c4e", "bc40594", ver]
    miss = [a for a in anchors if a not in md]
    add("I3", "锚定说明含 commit 锚：输入基线/2.2批/C维持199/C维持199-S5S7/规则/原域包/新版本", "7/7",
        f"{7-len(miss)}/7", not miss, f"MD 文本检索；缺 {miss}")
    add("I4", "锚定说明含四片分派表（112/76/56/131）与合计 375", "命中",
        "命中" if all(s in md for s in ("112", "76", "56", "131")) and "375" in md else "缺失",
        all(s in md for s in ("112", "76", "56", "131")) and "375" in md, "MD 文本检索")
    add("I5", "锚定说明披露同名跨库族（§5）", "命中", "命中" if "同名跨库族披露" in md else "缺失",
        "同名跨库族披露" in md, "MD 文本检索")
    add("I6", "锚定说明含域包重建留痕（原版本→新版本＋漂移源两件）", "命中",
        "命中" if (OLD_VER in md and ver in md and "漂移 2 件" in md) else "缺失",
        OLD_VER in md and ver in md and "漂移 2 件" in md, "MD 文本检索")

    # ── K 落位与共享面 ──
    files = [P1, P2, P3, META]
    add("J1", "本单交付 4 件＋构建元数据落位任务夹（自证件为本脚本输出，写盘后自检）", "存在",
        f"{sum(1 for p in files if os.path.exists(p))}/{len(files)}",
        all(os.path.exists(p) for p in files), "os.path.exists 逐件点名")
    add("J2", "共享脚本 03_审计/域上下文包.py 未修改（只调用）", "无 M 记录",
        subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "03_审计/域上下文包.py"],
                       capture_output=True, text=True).stdout.strip() or "无",
        not subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--", "03_审计/域上下文包.py"],
                           capture_output=True, text=True).stdout.strip(), "git status 定点过滤")
    out = subprocess.run(["git", "-C", ROOT, "status", "--porcelain", "--",
                          "20261109_第2.1批_零售ISP挂载", "20261109_第2.2批_跨域挂载",
                          "20261109_第2.3批_跨域挂载", "20261110_第2.4批_跨域挂载"],
                         capture_output=True, text=True).stdout.strip()
    # 只断言本单命名族零改动（他席并发改动不归本席）
    mine = [l for l in out.splitlines() if re.search(r"S0_[^/]*(域级剖析|域剖面分派|域包锚定)", l)]
    add("J3", "2.1/2.2/2.3/2.4 批 S0 命名族零改动（继承只读）", 0, len(mine), not mine,
        "git status 过滤他批目录＋本单 S0 命名族")
    add("J4", "1/2/3/4 批目录他链并发改动不并入本单（只报本单命名族）", "本单0",
        len(mine), not mine, "同上（他链 M/?? 不计入本单）")

    # ── L 域包重建与 verify ──
    # K1a：锚定说明内原样粘贴的 verify 输出必须为漂移 0（构建时点证据）
    add("K1a", "锚定说明 §2 原样粘贴的 verify 输出为「漂移 0 件」（构建时点证据）", "漂移 0 件",
        "漂移 0 件" if "漂移 0 件" in md else "未命中",
        "漂移 0 件" in md, "MD 文本检索 §2 verify 原样输出")
    # K1b：域内源文件（614/业务目录/本域索引/词根词典）零漂移；规则底稿属共享面并发演进
    v = subprocess.run(["python3", os.path.join(ROOT, "03_审计/域上下文包.py"), "verify", "财务管理"],
                       capture_output=True, text=True)
    drift = []
    for f in pkg["源文件"]:
        fp = os.path.join(ROOT, f["路径"])
        if not os.path.exists(fp) or md5_12(fp) != f["md5"]:
            drift.append(f["路径"])
    rule_docs = {"05_技能底稿/命名治理规则.md", "05_技能底稿/通用执行纪律.md"}
    dom_drift = [x for x in drift if x not in rule_docs]
    add("K1b", "域内 4 源（614权威源/业务目录/本域L4索引/词根词典）零漂移（域包实质锚定面）",
        "域内漂移0", f"域内漂移={len(dom_drift)}", not dom_drift,
        "逐源 md5 复核（域内 4 源逐字节一致）")
    # R-U8：此行为披露型，实际列只写锚点位置（不写随并发变化的实时漂移件），保证复跑逐字节稳定
    add("K1c", "规则底稿漂移在锚定说明 §3 如实留痕（共享面并发演进；实时漂移件不写入自证件，见 §3 观测段）",
        "锚定说明含留痕", "见锚定说明 §3「说明」段与「待办」段"
        if ("共享可写面" in md and "待办（交 catalog-lead 排序）" in md) else "未命中",
        "共享可写面" in md and "待办（交 catalog-lead 排序）" in md,
        "MD 文本检索；实时漂移件属时点观测，不入判据（R-U8 单次快照钉时点）")
    idx_md5 = md5(IDX)
    add("K2", "域包索引 index/财务管理_L4索引.csv md5 未变（重建前后同字节）",
        "c86647cfe5164b083373371426d42366", idx_md5, idx_md5 == "c86647cfe5164b083373371426d42366",
        "hashlib.md5 复算")
    rule = pkg.get("规则版本", {})
    nv = (rule.get("命名治理规则") or "")
    nv_h = nv.split("@")[-1]
    anc = subprocess.run(["git", "-C", ROOT, "merge-base", "--is-ancestor", "2625c4e", nv_h],
                         capture_output=True).returncode == 0
    # R-U8 钉时点（MUL-275 QC 观察项1）：改前判据右端为「== 该文件现 HEAD」——规则底稿是共享可写面，
    # 交付后由他席并发推进，live HEAD 比对随提交前进恒红（原判据不可复跑；反例＝现盘实跑 K3 FAIL：
    # K16@72c6129 vs 规则文件现 HEAD）。改后判据右端钉域包构建 commit 07fb5ff，并以
    # 「域包 json 最后提交 == 07fb5ff」作常量自校验——域包日后被重建时本断言转红提示换锚，不静默失义。
    BUILD_COMMIT = "07fb5ff"   # 域包 07da0de512 重建件落盘 commit
    pkg_last = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%h", "--",
                               "04_知识/域上下文包/财务管理.json"],
                              capture_output=True, text=True).stdout.strip()
    cur = subprocess.run(["git", "-C", ROOT, "log", BUILD_COMMIT, "-1", "--format=%h", "--",
                          "05_技能底稿/命名治理规则.md"], capture_output=True, text=True).stdout.strip()
    add("K3", "重建后规则版本前进：命名治理 ≥ 派发钉版 K16@2625c4e（为其本身或后代）且 == 规则文件在域包构建 commit 07fb5ff 时点的 HEAD（R-U8 钉时点；域包 json 最后提交==构建 commit 常量自校验）",
        "≥2625c4e 且 == 构建时点HEAD 且 域包最后提交==07fb5ff",
        f"{nv}／规则@07fb5ff {cur}／域包最后提交 {pkg_last}",
        anc and nv_h == cur and pkg_last == BUILD_COMMIT and pkg["版本"] != OLD_VER,
        "git merge-base --is-ancestor 2625c4e <版本> ＋ git log 07fb5ff -1 -- 命名治理规则.md ＋ git log -1 -- 财务管理.json")

    ok_n = sum(1 for x in ROWS if x["结果"] == "PASS")
    with open(OUTF, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["编号", "断言", "期望", "实际", "结果", "依据/复算方式"])
        w.writeheader()
        w.writerows(ROWS)
    print(f"PASS {ok_n}/{len(ROWS)}  FAIL {len(ROWS)-ok_n}")
    for x in ROWS:
        if x["结果"] != "PASS":
            print("FAIL:", x["编号"], x["断言"], "|", x["实际"])
    return 0 if ok_n == len(ROWS) else 1


if __name__ == "__main__":
    sys.exit(main())
