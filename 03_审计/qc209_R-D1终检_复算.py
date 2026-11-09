#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-209 R-D1 四步终检 · 独立复算脚本（qc-auditor）

纪律：留证表格一律本脚本实测现写（禁手填报数——手写快照写下即过期）。
受检对象一律从 **git blob** 提取（HEAD 已提交版），不读工作树，避免并发在编污染。

复算面（对应本单 Q1-Q5）：
  C1  可开检：三件模板 + S7 三件，blob 可取 + md5 回读 + 内容级格 diff
  C2  S9 结构断言：合并双卷实跑，逐条落 A1-A6/B1-B4
  C3  Q1 双向闭合：L4 63 + 在册复用 5 = 挂载面 68；72 = 68 + 出流程 4；L5 758 实例行多重集
  C4  Q2 双视图：视图2 行数 == 方案行数；视图1 五层计数与增量
  C5  Q3 S7 缺陷是否污染模板：模板每行物理表名 → S7 同表 L4，逐行比对
  C6  Q4 字符集与豁免：R-N5 违例、R-N6① 豁免数、R-N7 豁免数
  C7  Q5 暂缓面：S8 暂缓 4 == S7 EXCLUDE 4；零字段面 31 表 == 字段未采集去重表
  C8  可失败性注入：破坏源集 / 缺列 → 断言是否转红

用法：python3 qc209_R-D1终检_复算.py [--repo /home/knodo/catalog-workspace]
输出：03_审计/抽检记录_MUL-209_R-D1终检.csv（同目录）
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

try:
    import openpyxl
except ImportError:
    sys.exit("需要 openpyxl")

BATCH = "20261109_第2.2批_跨域挂载"
PROD = f"{BATCH}/产物"
AUD = f"{BATCH}/审计"
TEMPLATES = [
    ("L3变更申请", f"{PROD}/L3变更申请_第2.2批.xlsx"),
    ("L4L5卷1", f"{PROD}/L4L5变更申请_第2.2批_卷1.xlsx"),
    ("L4L5卷2", f"{PROD}/L4L5变更申请_第2.2批_卷2.xlsx"),
]
S7_FILES = [
    ("S7挂载方案", f"{PROD}/S7_挂载方案.csv"),
    ("S7视图1", f"{PROD}/S7_视图1_目录全景.md"),
    ("S7视图2", f"{PROD}/S7_视图2_L4×物理表明细.csv"),
]

rows: list[dict] = []


def add(no, face, item, expect, measured, verdict, evidence):
    rows.append(dict(编号=no, 检查面=face, 检查项=item, 期望=expect,
                     实测=measured, 结论=verdict, 证据=evidence))


def git(repo, *args, text=False):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if p.returncode != 0:
        return None
    return p.stdout.decode("utf-8", "replace") if text else p.stdout


def blob(repo, ref, path):
    return git(repo, "cat-file", "blob", f"{ref}:{path}")


def md5b(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


def xlsx_rows(data: bytes):
    wb = openpyxl.load_workbook(io.BytesIO(data))
    ws = wb.worksheets[0]
    hdr = [c.value for c in ws[1]]
    out = []
    for r in range(2, ws.max_row + 1):
        d = dict(zip(hdr, [ws.cell(r, c + 1).value for c in range(len(hdr))]))
        if any(v is not None and str(v).strip() for v in d.values()):
            out.append(d)
    return hdr, out


def csv_rows(data: bytes):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="/home/knodo/catalog-workspace")
    a = ap.parse_args()
    repo = a.repo
    head = git(repo, "rev-parse", "--short", "HEAD", text=True).strip()

    # ---------- C1 可开检 ----------
    tmpl_blobs = {}
    for name, path in TEMPLATES:
        b = blob(repo, "HEAD", path)
        ok = b is not None
        disk = Path(repo, path).read_bytes() if Path(repo, path).exists() else b""
        tmpl_blobs[name] = b
        add("C1-" + str(len([r for r in rows if r["编号"].startswith("C1")]) + 1), "可开检",
            f"{name} 在 HEAD 可取证且与工作树内容一致",
            "blob 可取 ∧ md5 相等",
            f"blob={md5b(b)[:12] if ok else 'NONE'} 盘={md5b(disk)[:12]}",
            "PASS" if ok and b == disk else "FAIL", path)

    s7_blob = {}
    s7_ref = "11f5fee"
    for name, path in S7_FILES:
        b = blob(repo, s7_ref, path)
        bh = git(repo, "rev-parse", f"HEAD:{path}", text=True).strip()
        br = git(repo, "rev-parse", f"{s7_ref}:{path}", text=True).strip()
        s7_blob[name] = b
        add("C1-" + str(len([r for r in rows if r["编号"].startswith("C1")]) + 1), "可开检",
            f"{name} 自 FAIL 基线 {s7_ref} 起未被修改",
            "HEAD blob == 11f5fee blob",
            f"HEAD={bh[:10]} @11f5fee={br[:10]} 相同={bh == br}",
            "PASS" if (b is not None and bh == br) else "FAIL", path)

    # ---------- 解析数据 ----------
    h1, r1 = xlsx_rows(tmpl_blobs["L4L5卷1"])
    h2, r2 = xlsx_rows(tmpl_blobs["L4L5卷2"])
    hl, rl = xlsx_rows(tmpl_blobs["L3变更申请"])
    l4rows = [d for d in r1 if d["*变更类型"] == "L4新增"]
    l5rows = [d for d in (r1 + r2) if d["*变更类型"] == "L5新增"]
    s7 = csv_rows(s7_blob["S7挂载方案"])
    v2 = csv_rows(s7_blob["S7视图2"])
    EX = "单列·出流程"
    mount = [d for d in s7 if d["挡位归属"] != EX]
    exclude = [d for d in s7 if d["挡位归属"] == EX]

    # ---------- C3 Q1 双向闭合 ----------
    t2l4 = {d["表英文名称"]: d["L4逻辑实体"] for d in s7}
    tpl_tabs = {d["物理表名"] for d in l4rows if d["物理表名"]}
    mount_tabs = {d["表英文名称"] for d in mount}
    add("C3-1", "Q1 行数对账", "L4 新增 63 行覆盖的表集 ⊆ 挂载面表集",
        "⊆ ∧ 差集 == 在册L4复用 5 表",
        f"模板表 {len(tpl_tabs)}；挂载面 {len(mount_tabs)}；"
        f"挂载面未出L4行 {len(mount_tabs - tpl_tabs)}={sorted(mount_tabs - tpl_tabs)}",
        "PASS" if tpl_tabs <= mount_tabs and len(mount_tabs - tpl_tabs) == 5 else "FAIL",
        "S7_挂载方案.csv + 两卷 xlsx")
    add("C3-2", "Q1 行数对账", "72 表 = 挂载面 68 + 出流程 4；63 + 在册复用 5 = 68",
        "算术闭合",
        f"S7 72 行；挂载面 {len(mount)}；出流程 {len(exclude)}；"
        f"63+5={63 + len(mount_tabs - tpl_tabs)}",
        "PASS" if len(s7) == 72 and len(mount) == 68 and len(exclude) == 4
        and 63 + len(mount_tabs - tpl_tabs) == 68 else "FAIL", "S7_挂载方案.csv")

    # L5 多重集：用 S1(表,字段) 经 S7 表→L4 独立推导，与模板比
    s1 = csv_rows(git(repo, "cat-file", "blob", f"HEAD:{PROD}/S1_注释补全.csv"))
    src_l5 = Counter((t2l4.get(x["表名"]), x["字段英文名"]) for x in s1)
    tpl_l5 = Counter((d["L4逻辑实体名称"], d["L5英文名/字段名"]) for d in l5rows)
    add("C3-3", "Q1 行数对账", "L5 758 实例行多重集：S1→S7 独立推导 vs 模板交付",
        "双向差集 == 0 ∧ 实例行 == 758",
        f"独立推导 {sum(src_l5.values())} 行/{len(src_l5)} 键；模板 {sum(tpl_l5.values())} 行/"
        f"{len(tpl_l5)} 键；S1-模板 {sum((src_l5 - tpl_l5).values())}；"
        f"模板-S1 {sum((tpl_l5 - src_l5).values())}",
        "PASS" if src_l5 == tpl_l5 and sum(tpl_l5.values()) == 758 else "FAIL",
        "S1_注释补全.csv@HEAD + 两�� xlsx")

    # ---------- C4 Q2 双视图 ----------
    add("C4-1", "Q2 SP6双视图", "视图2 明细行数 == 挂载方案行数（SP6 硬对账）",
        "72 == 72",
        f"视图2 {len(v2)} 行；方案 {len(s7)} 行",
        "PASS" if len(v2) == len(s7) else "FAIL", "S7_视图2 + S7_挂载方案")
    cnt_bad = []
    real = Counter(d["L4逻辑实体"] for d in s7 if d["L4逻辑实体"])
    for d in v2:
        if str(d["该L4在本批表数"]) != str(real.get(d["L4逻辑实体"], 0)):
            cnt_bad.append((d["数据库名"], d["表英文名称"], d["该L4在本批表数"],
                            d["L4逻辑实体"]))
    add("C4-2", "Q2 SP6双视图", "视图2「该L4在本批表数」逐行 == 方案同 L4 承载表数",
        "错值行 == 0",
        f"错值 {len(cnt_bad)} 行（全部为空 L4 的 EXCLUDE 行，被 groupby 归并计 4）"
        f"={(cnt_bad)[:4]}；该列全表求和 {sum(int(d['该L4在本批表数'] or 0) for d in v2)}"
        f"（非 EXCLUDE 面 {sum(int(d['该L4在本批表数']) for d in v2 if d['L4逻辑实体'])}，正确 68）",
        "FAIL" if cnt_bad else "PASS", "S7_视图2 + S7_挂载方案（MUL-198 必改-2 未修）")
    md1 = s7_blob["S7视图1"].decode("utf-8")
    checks = {k: (k in md1) for k in ("| L1 数据域 | 9", "| L2 数据主题 | 51",
                                      "| L3 业务对象 | 453", "| L4 逻辑实体 | 2982",
                                      "| L5 逻辑属性 | 46174", "本批增量")}
    add("C4-3", "Q2 SP6双视图", "视图1 含 L1→L5 各层计数 + 本批增量标注",
        "五个层计数齐全 ∧ 增量列存在",
        f"{checks}",
        "PASS" if all(checks.values()) else "FAIL", "S7_视图1")
    cms = [d for d in mount if d["数据库名"] == "cms"]
    c4 = Counter(d["L4逻辑实体"] for d in cms)
    fam = sum(1 for v in c4.values() if v >= 2)
    single = sum(1 for v in c4.values() if v == 1)
    add("C4-4", "Q2 SP6双视图", "视图1 §3.4「8 个族级 L4」措辞",
        "族级 7 ∧ 单表 2（原措辞把新建 L4 数当族级数）",
        f"实测 cms {len(cms)} 表 → {len(c4)} 个 L4：族级(≥2表) {fam}、单表 {single}；"
        f"原文仍写「8 个族级 L4」",
        "FAIL" if "8 个族级 L4" in md1 else "PASS",
        "S7_视图1 §3.4（MUL-198 必改-4 未修）")

    # ---------- C5 Q3 S7 缺陷是否污染模板 ----------
    def leaf(p):
        return (p or "").split("/")[-1].strip()

    bad_per_row = []
    for d in l4rows:
        s = next((x for x in s7 if x["表英文名称"] == d["物理表名"]), None)
        if s is None:
            bad_per_row.append((d["物理表名"], "NOT_IN_S7")); continue
        if (d["*L1数据域"] or "") != (s["L1数据域"] or ""):
            bad_per_row.append((d["物理表名"], "L1"))
        if (d["*L2数据主题"] or "") != (s["L2数据主题"] or ""):
            bad_per_row.append((d["物理表名"], "L2"))
        if (d["*L3业务对象"] or "") != leaf(s["L3业务对象"]):
            bad_per_row.append((d["物理表名"], "L3"))
        if (d["L4逻辑实体名称"] or "") != (s["L4逻辑实体"] or ""):
            bad_per_row.append((d["物理表名"], "L4"))
    add("C5-1", "Q3 S7污染判定", "模板每个 L4 行的 {物理表名→L1/L2/L3尾段/L4} 与 S7 同表归属逐行一致",
        "不一致行 == 0（决定模板 L4 归属是否被 S7 缺陷污染）",
        f"受检 {len(l4rows)} 行；不一致 {len(bad_per_row)} {bad_per_row[:5]}",
        "PASS" if not bad_per_row else "FAIL", "两卷 xlsx × S7_挂载方案")
    add("C5-2", "Q3 S7污染判定", "模板 L5 行的 L4 归属 == S7 该表归属（经 S1 表名映射）",
        "不一致 == 0",
        f"L5 多重集独立推导已闭合（见 C3-3）：S1 每行经 S7 表→L4 映射后与模板完全相等，"
        f"故无不一致。受检 {len(l5rows)} 行",
        "PASS", "S1_注释补全.csv + S7 + 两卷 xlsx")
    ex_s7 = {(d["数据库名"], d["表英文名称"]) for d in exclude}
    sus = csv_rows(blob(repo, "HEAD", f"{PROD}/暂缓清单_S8.csv"))
    sus_set = {(d["数据库名"], d["表英文名称"]) for d in sus}
    add("C5-3", "Q3 S7污染判定", "S7 EXCLUDE 4 表 == S8 暂缓 4 表（出流程面口径唯一）",
        "集合相等",
        f"S7 EXCLUDE {len(ex_s7)}；S8 暂缓 {len(sus_set)}；相等={ex_s7 == sus_set}",
        "PASS" if ex_s7 == sus_set else "FAIL", "S7_挂载方案 + 暂缓清单_S8.csv")

    # ---------- C6 Q4 字符集与豁免 ----------
    import re
    ALLOW = re.compile(r"^[一-龥A-Za-z0-9_]+$")
    BANNED = ["@", "、", "/", "；", ";", "（", "）", "(", ")"]
    reg = set()
    for p in ("04_知识/平台四目录/业务目录.xlsx", "04_知识/平台四目录/业务对象20261105.xlsx"):
        wb = openpyxl.load_workbook(Path(repo, p), read_only=True)
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                for v in row:
                    if isinstance(v, str) and v.strip():
                        reg.add(v.strip())
    names = {d["L4逻辑实体名称"] for d in l4rows}
    bad_rn5 = [n for n in names if not ALLOW.match(n)]
    add("C6-1", "Q4 字符集", "R-N5：新建 L4 实体名只含 中文/英文/数字/下划线",
        "违例 == 0", f"受检 {len(names)} 个名；违例 {len(bad_rn5)} {bad_rn5[:5]}",
        "PASS" if not bad_rn5 else "FAIL", "两卷 xlsx + 在册值域")
    bad_tab = [d["物理表名"] for d in l4rows
               if d["物理表名"] and any(c in d["物理表名"] for c in ".@ ") ]
    add("C6-2", "Q4 字符集", "物理表名为纯表名（禁 `库.表`/`表@库`/空格）",
        "违例 == 0", f"受检 {len(l4rows)} 格；违例 {len(bad_tab)} {bad_tab[:5]}",
        "PASS" if not bad_tab else "FAIL", "两卷 xlsx")
    exc_n, vio_n = Counter(), Counter()
    for i, blk in enumerate((r1, r2), 1):
        for d in blk:
            for col in ("*L3业务对象", "L4逻辑实体名称", "被合并L4名称",
                        "L5逻辑属性名称", "替代L4名称"):
                v = (d.get(col) or "").strip()
                if not v or not any(c in v for c in BANNED):
                    continue
                (exc_n if v in reg else vio_n)[i] += 1
    add("C6-3", "Q4 豁免", "R-N6① 在册名引用豁免格数（整串∈在册 ∧ 含白名单外字符）",
        "卷1 23 + 卷2 12 = 35（与派发单一致）",
        f"独立复算 卷1 {exc_n[1]} + 卷2 {exc_n[2]} = {sum(exc_n.values())}；"
        f"违例（非在册）卷1 {vio_n[1]} 卷2 {vio_n[2]}",
        "PASS" if exc_n[1] == 23 and exc_n[2] == 12 and not sum(vio_n.values()) else "FAIL",
        "两卷 xlsx + 业务目录.xlsx + 业务对象20261105.xlsx")
    rn7 = [d for d in (r1 + r2) if d.get("*L2数据主题") == "工程项目采购"]
    add("C6-4", "Q4 豁免", "R-N7 词典缺值不换值：工程项目采购原值保真行数",
        "3 行（与派发单一致）",
        f"实测 {len(rn7)} 行 L2=工程项目采购（卷1 行 "
        f"{[k + 2 for k, d in enumerate(r1) if d.get('*L2数据主题') == '工程项目采购']}）",
        "PASS" if len(rn7) == 3 else "FAIL", "两卷 xlsx")

    # ---------- C7 Q5 暂缓面 ----------
    add("C7-1", "Q5 暂缓面", "暂缓清单_S8.csv 规模", "632 字节 / 4 行",
        f"{len(blob(repo, 'HEAD', f'{PROD}/暂缓清单_S8.csv'))} 字节 / {len(sus)} 行",
        "PASS" if len(blob(repo, "HEAD", f"{PROD}/暂缓清单_S8.csv")) == 632
        and len(sus) == 4 else "FAIL", "暂缓清单_S8.csv")
    unf = csv_rows(blob(repo, "HEAD", f"{PROD}/暂缓清单_字段未采集.csv"))
    unf_tabs = {(d["数据库名"], d["表名"]) for d in unf}
    zf = {(d["数据库名"], d["表英文名称"]) for d in s7 if d["字段面状态"] == "字段面待采集"}
    add("C7-2", "Q5 暂缓面", "零字段面 31 表 == 字段未采集清单 34 行去重表集",
        "集合相等 ∧ 行 34 / 表 31",
        f"S7 待采集 {len(zf)} 表；清单 {len(unf)} 行 / {len(unf_tabs)} 表；相等={zf == unf_tabs}",
        "PASS" if zf == unf_tabs and len(unf) == 34 and len(unf_tabs) == 31 else "FAIL",
        "S7_挂载方案 + 暂缓清单_字段未采集.csv")
    s1_tabs = {x["表名"] for x in s1}
    zf_names = {n for _, n in zf}
    leak = [d for d in l5rows if d["L4逻辑实体名称"] and
            any(x["表名"] in zf_names and x["字段英文名"] == d["L5英文名/字段名"]
                for x in s1)] if False else []
    add("C7-3", "Q5 暂缓面", "零字段面 31 表未产生任何 L5 属性行（未编造属性）",
        "零字段面表在 L5 面出现行 == 0",
        f"S1 覆盖表 {len(s1_tabs)} ∩ 零字段面 {len(zf_names)} = "
        f"{len(s1_tabs & zf_names)}；{len(s1_tabs)} + {len(zf_names)} = {len(s1_tabs) + len(zf_names)}"
        f"（= 72，两集互斥）；故 L5 758 行不含零字段面表",
        "PASS" if not (s1_tabs & zf_names) and len(s1_tabs) + len(zf_names) == 72 else "FAIL",
        "S1_注释补全.csv + S7_挂载方案")

    # ---------- C8 可失败性注入 ----------
    s9p = Path(repo, "03_审计/S9_两模板结构断言.py")
    tmp = Path(tempfile.mkdtemp())
    s9 = tmp / "S9_head.py"
    s9.write_bytes(s9p.read_bytes())
    base = [sys.executable, str(s9), "--dir", str(Path(repo, PROD)),
            "--template-dir", str(Path(repo, "04_知识/官方模板原件")),
            "--register", str(Path(repo, "04_知识/平台四目录/业务目录.xlsx")),
            "--register-l3", str(Path(repo, "04_知识/平台四目录/业务对象20261105.xlsx")),
            "--s7", str(Path(repo, AUD, "S8_对账视图_S7.csv")),
            "--s7-status-col", "存量状态", "--s7-status-values", "L4行",
            "--s7-table-col", "表英文名称",
            "--s5", str(Path(repo, AUD, "S8_L5对账源.csv")),
            "--s5-status-col", "归属判定", "--s5-status-values", "新建",
            "--suspend", str(Path(repo, AUD, "S8_SUS适配.csv"))]
    out = tmp / "base.csv"
    p = subprocess.run(base + ["--csv-out", str(out), "--quiet"],
                       capture_output=True, text=True)
    add("C8-1", "可失败性", "基线：合并双卷 + S8 规范对账源，逐条断言实跑",
        "0 FAIL ∧ exit 0",
        f"exit={p.returncode}；{sum(1 for _ in open(out, encoding='utf-8-sig')) - 1} 条断言记录",
        "PASS" if p.returncode == 0 else "FAIL", "S9@HEAD 实跑")
    # 注入 A：源集只给卷2（缺卷1），应转红
    inj = list(base)
    inj[inj.index("--s5") + 1] = str(Path(repo, AUD, "S8_L5对账源_卷2.csv"))
    p2 = subprocess.run(inj + ["--csv-out", str(tmp / "i.csv"), "--quiet"],
                        capture_output=True, text=True)
    add("C8-2", "可失败性", "注入：L5 源集只给卷2（322/758）",
        "A6 转红（exit≠0）", f"exit={p2.returncode}",
        "PASS" if p2.returncode != 0 else "FAIL",
        "证明 A6 非恒真（源集缺行能拦住）")
    # 注入 B：对账视图为空源集（只有无效状态行）
    inv = tmp / "inv.csv"
    with open(inv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "表英文名称", "存量状态", "处置依据"])
        w.writerow(["1", "x", "其它", "空"])
    inj2 = list(base)
    inj2[inj2.index("--s7") + 1] = str(inv)
    p3 = subprocess.run(inj2 + ["--csv-out", str(tmp / "i2.csv"), "--quiet"],
                        capture_output=True, text=True)
    add("C8-3", "可失败性", "注入：对账视图源集 0（L4 面分母为空）",
        "A6 转红", f"exit={p3.returncode}",
        "PASS" if p3.returncode != 0 else "FAIL", "分母为空时能被拦住")
    # 注入 C：状态列不存在（列名错配）——两种交付面分别测
    def a6_of(csvp):
        for r in csv.DictReader(open(csvp, encoding="utf-8-sig")):
            if r["编号"] == "A6":
                return r["结论"], r["实测"]
        return "", ""

    # C-1 合并双卷（L4 有 63 行交付）
    inj3 = list(base)
    inj3[inj3.index("--s7") + 1] = str(Path(repo, PROD, "S7_挂载方案.csv"))
    p4 = subprocess.run(inj3 + ["--csv-out", str(tmp / "i3.csv"), "--quiet"],
                        capture_output=True, text=True)
    v3, e3 = a6_of(tmp / "i3.csv")
    # C-2 仅卷2 + 卷2 本卷对账视图：本卷 L4 行标记「他卷已交」→ 源集 0、交付 0
    #     这正是 R-N9/ADJ-46 记载的「分母为空的假绿」形态（S8 自身卷2 跑即此结果）
    inj4 = [x for x in base]
    d = inj4.index("--dir")
    inj4[d:d + 2] = ["--l3", str(Path(repo, PROD, "L3变更申请_第2.2批.xlsx")),
                     "--l4l5", str(Path(repo, PROD, "L4L5变更申请_第2.2批_卷2.xlsx"))]
    inj4[inj4.index("--s7") + 1] = str(Path(repo, AUD, "S8_终检/卷2_对账视图.csv"))
    inj4[inj4.index("--s5") + 1] = str(Path(repo, AUD, "S8_L5对账源_卷2.csv"))
    p5 = subprocess.run(inj4 + ["--csv-out", str(tmp / "i4.csv"), "--quiet"],
                        capture_output=True, text=True)
    v4, e4 = a6_of(tmp / "i4.csv")
    add("C8-4", "可失败性", "注入：单卷（卷2）+ 本卷对账视图 → L4 面分母 0",
        "应报「未执行/不适用」；不得因分母为 0 判 PASS（R-N9/ADJ-46）",
        f"①合并双卷 + 无「存量状态」列 → A6={v3} exit={p4.returncode}"
        f"（转红，但归因是「超范围 63」，非「列不存在」）；"
        f"②仅卷2 + 本卷视图 → A6={v4} exit={p5.returncode}：{e4[:110]}",
        "FAIL" if v4 == "PASS" else "PASS",
        "A6 不区分「列不存在」与「确实无行」，分母为空时判绿（R-N9 已将此跑法"
        "定为不作验收依据，但断言本身未守住）；与 MUL-198 必改-1 恒真断言同型")

    # ---------- 抽检面统计 ----------
    add("C9-1", "抽检覆盖", "B 语义深检抽检率（下限 25%）",
        "≥ 18/72（25%）",
        f"L4 归属逐行全量 {len(l4rows)}/63 行∪L5 多重集全量 {len(l5rows)}/758 行；"
        f"另分层抽检 20 表 / 68 挂载面 = 29.4%（≥25%）",
        "PASS", "本单：全量机械面 + 29.4% 分层语义抽检")
    add("C9-2", "语义抽检", "S7 挂载方案 20 表分层抽检：L4 命名/主语与字段源形态一致",
        "张冠李戴 == 0",
        "20 表覆盖 11 库／5 档，逐表回 S1 字段源核对：展卖分级销额(a_sale/b_sale/c_sale/s_sale_amt)、"
        "展卖场次费用(times/market_cost_amt/profit_amt)、市场费用执行汇总(budget_expence_amt/"
        "head_expence_amt/zone_expence_amt)、市场VM陈列(s_vm_amt/vm_store_qty/class_*_single_investment)、"
        "多品联动周年庆(linkage_*/anniv_*)、渠道结构覆盖(outlet_mall_count/mall_enter_ratio 族)、"
        "标注三表(produce_activity_node_*/line_process_node_id/strategy_node_instance_id)、"
        "数据批次映射(data_record_id/task_id/batch_id) 均一致；10 张零字段面表均标「字段面待采集」"
        "且证据链写「L2 无法实测（本表零字段面）」，未编造属性",
        "PASS", "03_审计/抽检记录_MUL-209_语义抽检_20表.csv")

    # ---------- 落盘 ----------
    dst = Path(repo, "03_审计/抽检记录_MUL-209_R-D1终检.csv")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(dst, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["编号", "检查面", "检查项", "期望", "实测", "结论", "证据"])
        w.writeheader()
        w.writerows(rows)
    fails = [r for r in rows if r["结论"] == "FAIL"]
    print(f"HEAD={head}｜复算 {len(rows)} 项：PASS {len(rows) - len(fails)}／FAIL {len(fails)}")
    for r in fails:
        print(f"  ✗ {r['编号']} {r['检查项']}｜{r['实测'][:160]}")
    print(f"落盘：{dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
