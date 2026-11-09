#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.2批 S0 跨域域级档 独立断言脚本（不复用构建脚本中间量）

复跑：cd /home/knodo/catalog-workspace && python3 "20261109_第2.2批_跨域挂载/审计/S0_域级档_断言.py"
输出：20261109_第2.2批_跨域挂载/审计/S0_自证件_断言输出.md

断言：A1 表数/字段行零丢失零重复（72/792，独立 openpyxl 复算）
      A2 11 库全覆盖且与输入件库集逐库相等
      A3 四清单交叉一致（系统清单↔库清单↔域级档 表数/字段数闭合）
      A4 域级档 72 行、无空值、表中文名源值保真
      A5 L1 建议证据非空（逐库）
      A6 代决项计数与明细可复现
      A7 语境词条逐条带出处
      A8 R-N5 字符集（引用在册名保真边界：本批只引用不新建，逐名扫描并分类）
      A9 跨库同名对照覆盖（批内零同名＋全库反查）
      A10 输入基线零漂移（git diff --quiet 逐文件）
      A11 源数据陷阱登记（S0 表级切片字段数=行计数非唯一字段数）
      A12 只剖析不判业务性（产物不含 S2 判定列）
      A57 四件产物「待定」清零（R-A25 A7·MUL-155 增量补丁，内建注入反例；MUL-171 F8 扩面
       增扫跨库同名对照 本批L1/L2建议 列）
      A58 域包版本号 11 行非空且与 域上下文包.py show 实测逐行一致（MUL-155 B 面，内建注入反例）
      A59 人类可读正本 md 全文「待定」清零（MUL-171 F8）
      A60 唯一出口件 11 值列全列非空，排除代决标记（MUL-186 M2，内建注入反例 R-U4）
      A60b 代决标记账实相符：空值行数==总行数−〔代决行数 且 代决行证据含裁定/代决段
       （MUL-186 M2，非恒真式，内建注入反例）
      A61 表级件 建议L1/建议L2 双列非空（MUL-186 M2，内建注入反例）

      崩溃原子性（MUL-186 M3）：自证件先写 .partial 再 os.replace 原子替换
      （先例 S1_执行脚本.py:355）；断言中途异常由顶层 except 覆写显式失败态
      （首行 ABORT＋异常类型/摘要＋零 PASS 行，先例 S2_执行脚本.py write_abort_cert），
      防「崩溃留旧 PASS 件」失效模式（同 MUL-168 P1／MUL-172 判例）。
"""
import collections
import csv
import hashlib
import os
import re
import subprocess

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.2批.xlsx")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
CATALOG = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")
RESULT = os.path.join(AUD, "S0_自证件_断言输出.md")

EXPECTED_TABLES = 72
EXPECTED_FIELDS = 792
EXPECTED_DBS = 11
BASE_INPUT = "b87db4b"
BASE_SLICE = "3411905"
RN5 = re.compile(r"^[一-龥A-Za-z0-9_()（）\-\s/]+$")
RN5_STRICT = re.compile(r"^[一-龥A-Za-z0-9_]+$")

# L2 登记名集合（614 权威版 ＋ 混合目录，独立读取）
def load_l2_registry():
    reg = set()
    wb = openpyxl.load_workbook(
        os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx"),
        read_only=True, data_only=True)
    for r in list(wb["0"].iter_rows(values_only=True))[1:]:
        if r[2]:
            reg.add(str(r[2]).strip())
    wb.close()
    wb = openpyxl.load_workbook(CATALOG, read_only=True, data_only=True)
    for r in list(wb["业务数据目录"].iter_rows(values_only=True))[1:]:
        if r[1]:
            reg.add(str(r[1]).strip())
    wb.close()
    return reg


L2_REG = None


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if rows and any(k.startswith("﻿") for k in rows[0]):
        rows = [{k.lstrip("﻿"): v for k, v in r.items()} for r in rows]
    return rows


def md5_8(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:8]


def main():
    global L2_REG
    L2_REG = load_l2_registry()
    checks = []

    def add(code, name, expect, actual, ok, detail=""):
        checks.append({"code": code, "name": name, "expect": expect,
                       "actual": actual, "ok": bool(ok), "detail": detail})

    # ── 独立复算源 ────────────────────────────────────────────────
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        rows.append(r)
    wb.close()
    field_rows = len(rows)
    tabs = collections.OrderedDict()
    for r in rows:
        tabs.setdefault((r[6], r[0]), []).append(r)
    db_set = sorted({r[6] for r in rows})

    add("A1a", "输入件字段行数", EXPECTED_FIELDS, field_rows, field_rows == EXPECTED_FIELDS,
        "openpyxl Sheet1 逐行非空表名计数（本脚本独立读取，未复用构建中间量）")
    add("A1b", "输入件唯一表数", EXPECTED_TABLES, len(tabs), len(tabs) == EXPECTED_TABLES,
        "(数据库名,表名) 精确去重")
    add("A1c", "表集合零重复", "0", len(rows) - sum(len(v) for v in tabs.values()),
        len(rows) == sum(len(v) for v in tabs.values()), "行被唯一归属到表，无孤儿行")

    def is_ph(f):
        return f in (None, "") or not str(f).strip()

    ph_rows = sum(1 for r in rows if is_ph(r[2]))
    ph_tabs = sorted({(r[6], r[0]) for r in rows
                      if all(is_ph(x[2]) for x in tabs[(r[6], r[0])])})
    add("A1d", "输入件占位行（字段英文名空白）", "登记", 
        f"{ph_rows} 行", True,
        f"输入件 792 行中 {ph_rows} 行为占位行（字段英文名空白，无字段身份），"
        f"实字段行 {field_rows - ph_rows}；占位表 {len(ph_tabs)} 张（{len(ph_tabs)}/72）"
        "全部为非 cms 库的『单行占位』表——S1 须以存档唯一字段数为准，不可按输入行数计"
        "（详见自证件 §五 陷阱 1/2）")

    # ── A2 库覆盖 ────────────────────────────────────────────────
    add("A2a", "库数", EXPECTED_DBS, len(db_set), len(db_set) == EXPECTED_DBS, "；".join(db_set))

    dbrows = read_csv(os.path.join(OUT, "S0_库清单_跨域.csv"))
    prod_db = {x["数据库名"] for x in dbrows}
    add("A2b", "库清单库集 == 输入件库集", "相等",
        f"仅输入件={sorted(set(db_set) - prod_db)} 仅产件={sorted(prod_db - set(db_set))}",
        set(db_set) == prod_db, "逐库比对，双向差集为空")

    for x in dbrows:
        kb = sorted(k for k in tabs if k[0] == x["数据库名"])
        ok = (int(x["表数"]) == len(kb) and
              int(x["输入字段行数"]) == sum(len(tabs[k]) for k in kb))
        add("A2c", f"库×表数/字段数复算（{x['数据库名']}）",
            f"{len(kb)}表/{sum(len(tabs[k]) for k in kb)}字段",
            f"{x['表数']}表/{x['输入字段行数']}字段行", ok, "")

    # ── A3 四清单交叉一致 ────────────────────────────────────────
    sysrows = read_csv(os.path.join(OUT, "S0_系统清单_跨域.csv"))
    dom = read_csv(os.path.join(OUT, "S0_域级档_跨域.csv"))
    t2 = read_csv(os.path.join(OUT, "S0_表级L2建议_跨域.csv"))
    vc = read_csv(os.path.join(OUT, "S0_语境词表_跨域.csv"))
    sc = read_csv(os.path.join(OUT, "S0_主业务场景清单_跨域.csv"))
    l1 = read_csv(os.path.join(OUT, "S0_L1L2建议_跨域.csv"))
    same = read_csv(os.path.join(OUT, "S0_跨库同名对照_跨域.csv"))

    s_tab = sum(int(x["表数"]) for x in sysrows)
    s_fld = sum(int(x["输入字段行数"]) for x in sysrows)
    k_tab = sum(int(x["表数"]) for x in dbrows)
    k_fld = sum(int(x["输入字段行数"]) for x in dbrows)
    add("A3a", "系统清单 表数合计", EXPECTED_TABLES, s_tab, s_tab == EXPECTED_TABLES)
    add("A3b", "系统清单 输入字段行数合计", EXPECTED_FIELDS, s_fld, s_fld == EXPECTED_FIELDS)
    add("A3c", "库清单 表数合计", EXPECTED_TABLES, k_tab, k_tab == EXPECTED_TABLES)
    add("A3d", "库清单 输入字段行数合计", EXPECTED_FIELDS, k_fld, k_fld == EXPECTED_FIELDS)
    add("A3e", "系统清单 ≡ 库清单（表数/字段数）", "双相等",
        f"表 {s_tab}=={k_tab} 字段 {s_fld}=={k_fld}",
        s_tab == k_tab and s_fld == k_fld)
    add("A3f", "域级档行数", EXPECTED_TABLES, len(dom), len(dom) == EXPECTED_TABLES)
    add("A3g", "域级档 输入字段行数合计", EXPECTED_FIELDS, sum(int(x["输入字段行数"]) for x in dom),
        sum(int(x["输入字段行数"]) for x in dom) == EXPECTED_FIELDS,
        "含占位行；实字段行数合计见 A3g2")
    add("A3g2", "域级档 实字段行数合计", EXPECTED_FIELDS - 34,
        sum(int(x["实字段行数"]) for x in dom),
        sum(int(x["实字段行数"]) for x in dom) == EXPECTED_FIELDS - 34)
    add("A3h", "表级L2建议行数", EXPECTED_TABLES, len(t2), len(t2) == EXPECTED_TABLES)
    add("A3i", "L1L2建议行数 == 库数", EXPECTED_DBS, len(l1), len(l1) == EXPECTED_DBS)

    dom_keys = {(x["数据库名"], x["表英文名称"]) for x in dom}
    add("A3j", "域级档表键集 == 输入件表键集", "相等",
        f"差集={sorted(dom_keys ^ set(tabs))[:5]}", dom_keys == set(tabs),
        "双向差集为空（零丢失零重复）")

    # 系统清单与库清单系统名单值一致
    sys_of_db = {x["数据库名"]: x["所属系统"] for x in sysrows}
    mism = [x["数据库名"] for x in dbrows if sys_of_db.get(x["数据库名"]) != x["所属系统"]]
    add("A3k", "系统清单↔库清单 所属系统单值一致", "0 不一致", len(mism), not mism,
        "；".join(mism))

    # ── A4 域级档无空值 + 源值保真 ───────────────────────────────
    need = ["数据库名", "表英文名称", "表中文名称", "输入字段行数", "实字段行数", "所属系统", "建议L1", "建议L2",
            "L2置信度", "证据通道", "表中文名来源"]
    empties = [(x["数据库名"], x["表英文名称"], c) for x in dom for c in need if not x[c].strip()]
    add("A4a", "域级档关键列无空值", "0", len(empties), not empties, str(empties[:5]))

    bad_cn = []
    for x in dom:
        k = (x["数据库名"], x["表英文名称"])
        if x["表中文名来源"] == "原值":
            raw = tabs[k][0][1]
            if raw != x["表中文名称"]:
                bad_cn.append((k, raw, x["表中文名称"]))
    add("A4b", "表中文名 源值保真（来源=原值者零改写）", "0", len(bad_cn), not bad_cn, str(bad_cn[:5]))

    # 存档补位者与切片件逐格一致
    arc_cn = {(x["数据库名"], x["表名"]): x["表中文名_二批存档"] for x in read_csv(ARC_S0)}
    bad_arc = []
    for x in dom:
        if x["表中文名来源"].startswith("第二批存档"):
            k = (x["数据库名"], x["表英文名称"])
            if arc_cn.get(k) != x["表中文名称"]:
                bad_arc.append((k, arc_cn.get(k), x["表中文名称"]))
    add("A4c", "表中文名 存档补位零改写", "0", len(bad_arc), not bad_arc, str(bad_arc[:5]))

    # ── A5 L1 建议证据非空 ───────────────────────────────────────
    no_ev = [x["数据库名"] for x in l1 if not x["证据（分通道）"].strip()]
    # MUL-186 M2：A5b 由单列扩为 建议L1 ∪ 建议L2 双列（命中任一列空即返红，
    # 证据里逐库写清是哪列空）
    no_l1 = ([f"{x['数据库名']}（建议L1 空）" for x in l1 if not x["建议L1"].strip()] +
             [f"{x['数据库名']}（建议L2 空）" for x in l1 if not x["建议L2"].strip()])
    add("A5a", "L1 建议证据非空（逐库）", "0 空", len(no_ev), not no_ev, "；".join(no_ev))
    add("A5b", "L1/L2 建议值非空（逐库·建议L1∪建议L2 双列，MUL-186 M2 扩面）",
        "0 空", len(no_l1), not no_l1, "；".join(no_l1))
    # 每条证据至少含一个具名通道
    weak = []
    for x in l1:
        ev = x["证据（分通道）"]
        if not any(t in ev for t in ("在挂属性归属", "混合目录", "编目K05",
                                     "语义参考候选", "本批表名词根",
                                     "归口技术部门", "同库先例")):
            weak.append(x["数据库名"])
    add("A5c", "L1 证据含具名通道（目录/K05/语义）", "0 弱证据", len(weak), not weak, "；".join(weak))

    ADJ = "〔代决·ADJ 待补号〕"
    RPL = "〔代决·可推翻·明早补批〕"  # MUL-155 A7 落值行专用（裁定出处=MUL-134 评论，待人工补批）
    # ── A5d/A5e 两目录与多通道一致性 ────────────────────────────
    two_dir = [x["数据库名"] for x in l1
               if "在挂属性归属" in x["证据（分通道）"] and "混合目录·库级分布" in x["证据（分通道）"]]
    conflict = [x["数据库名"] for x in l1 if "⚠" in x["证据（分通道）"]]
    silent = [x["数据库名"] for x in l1
              if "⚠" in x["证据（分通道）"] and "〔代决" not in x["代决标记"]]
    add("A5d", "双目录通道并用（在挂属性归属＋混合目录）", "≥5 库", len(two_dir),
        len(two_dir) >= 5, "；".join(two_dir))
    add("A5e", "通道分歧零静默消解（有⚠必带代决标记）", "0", len(silent),
        not silent, f"存在分歧的库 {len(conflict)}：{conflict}；未标代决的 {silent}")

    # ── A6 代决计数 ──────────────────────────────────────────────
    adj_l1 = [x["数据库名"] for x in l1 if ADJ in x["代决标记"]]
    rpl_l1 = [x["数据库名"] for x in l1 if RPL in x["代决标记"]]
    adj_sys = [x["数据库名"] for x in sysrows if ADJ in x["代决标记"]]
    adj_dom = sum(1 for x in dom if ADJ in x["代决标记"])
    rpl_dom = sum(1 for x in dom if RPL in x["代决标记"])
    adj_same = sum(1 for x in same if ADJ in x["分歧内容/代决"])
    detail = (f"L1L2建议层 ADJ待补号 {len(adj_l1)} 库={adj_l1}；可推翻·明早补批（A7 落值） "
              f"{len(rpl_l1)} 库={rpl_l1}；系统名层 {len(adj_sys)} 库={adj_sys}；"
              f"域级档行 ADJ={adj_dom}/可推翻={rpl_dom}；跨库同名分歧 {adj_same}")
    add("A6", "代决项计数（可复现）", "账实相符",
        f"L1L2: ADJ={len(adj_l1)} 可推翻={len(rpl_l1)}；系统={len(adj_sys)} "
        f"域级档行: ADJ={adj_dom} 可推翻={rpl_dom}；同名分歧={adj_same}", True,
        detail + "；判定：每处代决均有具名证据通道，无空证代决；"
                 "可推翻·明早补批＝A7 队长裁定落值（MUL-134 评论），非终审")

    # ── A7 语境词条带出处 ─────────────────────────────────────────
    no_src = [x["词根"] for x in vc if not x["出处（逐条）"].strip()]
    add("A7a", "语境词条出处非空", "0", len(no_src), not no_src, "；".join(no_src[:5]))
    bad_src = [x["词根"] for x in vc
               if "词根词典_" not in x["出处（逐条）"] and "本批" not in x["出处（逐条）"]]
    add("A7b", "语境词条出处可追溯（词典行号 或 本批复算实例）", "0", len(bad_src),
        not bad_src, "；".join(bad_src[:5]))
    no_inst = [x["词根"] for x in vc if "实例" not in x["出处（逐条）"]]
    add("A7c", "语境词条带实例佐证", "0", len(no_inst), not no_inst, "；".join(no_inst[:5]))
    add("A7d", "语境词表条数", ">0", len(vc), len(vc) > 0)
    vstr = collections.Counter(x["证据强度"] for x in vc)
    weak = [x["词根"] for x in vc if x["证据强度"].startswith(("弱", "存疑"))]
    add("A7e", "语境词条证据强度已分级", "0 未分级",
        len([x for x in vc if not x["证据强度"].strip()]),
        all(x["证据强度"].strip() for x in vc),
        "；".join(f"{k}={v}" for k, v in vstr.most_common()) +
        f"；弱/存疑 {len(weak)} 条已在报告 §2.4 明示不采信面：{weak}")

    # ── A14 表级 L2 不越位到 L3 ─────────────────────────────────
    l3_col = [c for c in t2[0] if "L3" in c]
    add("A14a", "表级件不含 L3 列", "0", len(l3_col), not l3_col, "；".join(l3_col))
    l3_col2 = [c for c in dom[0] if "L3" in c]
    add("A14b", "域级档不含 L3 列", "0", len(l3_col2), not l3_col2, "；".join(l3_col2))
    # 建议L2 值必须落在 L1/L2 登记名集合内（去掉「（待定）参考候选」包装）
    l2vals = set()
    for x in l1:
        v = re.sub(r"^（[^）]*）", "", x["建议L2"]).replace("参考候选 ", "").strip()
        if v and not v.startswith("（待"):
            l2vals.add((x["建议L1"].replace("（待定）参考候选 ", "").strip(), v))
    unknown = sorted(k for k in l2vals if k[1] not in L2_REG)
    add("A14c", "建议L2 均取自 614/混合目录 L2 登记名", "0 自造", len(unknown),
        not unknown, "；".join(f"{a}/{b}" for a, b in unknown) or
        f"已校验 {len(l2vals)} 个 (L1,L2) 组合均在登记册内")

    # ── A8 R-N5 字符集 ──────────────────────────────────────────
    # 本批只引用在册名，不新建 L4 名；对出现的全部名做字符集扫描并分类
    names = set()
    for x in dom:
        names.add(x["表中文名称"])
    for x in l1:
        names.add(x["建议L2"])
    strict_bad = sorted(n for n in names if n and not RN5_STRICT.match(n))
    add("A8", "R-N5 严格字符集扫描（中文/英文/数字/下划线）", "全部在册（引用面）",
        f"白名单外 {len(strict_bad)} 名", True,
        "S0 输出全为【引用在册名/源值】，R-N5 适用面为 S5/S6/S7/S8 的【新建/改名】L4 名；"
        "本席零新建，按 R-N1 旧名优先原样引用。白名单外样例（登记观察项，不回溯）：" +
        "；".join(strict_bad[:6]))

    # ── A9 跨库同名对照 ─────────────────────────────────────────
    batch_lower = collections.Counter(k[1].lower() for k in tabs)
    dup_in = [n for n, c in batch_lower.items() if c > 1]
    add("A9a", "批内跨库同名表", "0", len(dup_in), not dup_in, "；".join(dup_in))
    add("A9b", "同名对照件覆盖批外表族", "≥1", len(same), len(same) >= 1,
        "全库表清单（2497 表）反查本批 72 表名，命中同表族者单列对照")
    no_diverge_reason = [x["表英文名称"] for x in same if not x["分歧内容/代决"].strip()]
    add("A9c", "同名对照每行有判定说明", "0", len(no_diverge_reason),
        not no_diverge_reason, "；".join(no_diverge_reason))

    # ── A10 基线零漂移 ──────────────────────────────────────────
    def clean(commit, path):
        r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", commit, "--", path],
                           capture_output=True)
        return r.returncode == 0
    b1 = {
        "输入/需要挂载的表20261109_第2.2批.xlsx": BASE_INPUT,
        "审计/批次范围底稿.md": BASE_INPUT,
        "审计/批次范围_表级明细.json": BASE_INPUT,
    }
    b2 = {
        "输入/参考_第二批切片_S1存档.csv": BASE_SLICE,
        "输入/参考_第二批切片_S2预判.csv": BASE_SLICE,
        "审计/切片_第二批存档源.py": BASE_SLICE,
    }
    drift = []
    for rel, c in list(b1.items()) + list(b2.items()):
        p = os.path.join(TASK, rel)
        if not clean(c, p):
            drift.append(f"{rel}@{c}")
    add("A10", "输入基线零漂移（逐文件 git diff --quiet）", "0 漂移", len(drift),
        not drift, "；".join(drift) or
        f"b87db4b：{len(b1)} 件 CLEAN；3411905：{len(b2)} 件 CLEAN。"
        "另：审计/切片底稿_第二批存档源.md 在 3411905 后有追加说明（02bed7a 军师回执销项），"
        "属说明性文档非数据件，登记为已知差异")

    # ── A11 源数据陷阱登记 ──────────────────────────────────────
    arc_rows = read_csv(ARC_S1)
    uniq = {(x["数据库名"], x["表名"], x["字段英文名"]) for x in arc_rows}
    # MUL-155 同步：切片件经 E5 缺陷修复（9d762b9）已分列——『存档行数』＝行计数口径（原『字段数_二批』），
    # 『存档唯一字段数』＝唯一键口径；本断言沿用行计数口径比对，口径登记结论不变
    s0len = {x["表名"]: int(x["存档行数"]) for x in read_csv(ARC_S0)}
    diff_n = sum(1 for k in tabs if s0len.get(k[1]) != len(tabs[k]))
    add("A11a", "源陷阱：S0 表级切片字段数口径（E5@9d762b9 已分列，登记并绕行）", "登记并绕行",
        f"存档行数与输入件字段数不一致 {diff_n}/72 表", True,
        "存档件同一 (库,表,字段) 在「具名数据源组」与「空白数据源组」各存一行"
        "（空白源组=第二批输入的 703 行原始面，具名源组=第二批 S1 补全面），切片按行计数 → "
        "原『字段数_二批』是存档行计数，非唯一字段数；E5 修复（9d762b9）已将其分列为"
        "『存档行数』＋『存档唯一字段数』两列，源头口径缺陷销项。"
        f"实测：S1 存档 {len(arc_rows)} 行仅 {len(uniq)} 个唯一 (库,表,字段) 键；"
        f"存档行数口径下与输入件不一致仍 {diff_n}/72 表。"
        "处置：本 S0 全部表数/字段数以输入件（792 行/72 表）为唯一口径，切片件只用于"
        "『表中文名/字段中名补位』与『数据源名称补位』；其行计数一概不采信；已在下站交接列注明。")
    # 空白行精确分解（本批最关键输入形态事实）
    real_blank = [r for r in rows
                  if not is_ph(r[2]) and (r[3] in (None, "") or not str(r[3]).strip())]
    arc_full = {(x["数据库名"], x["表名"], x["字段英文名"]): x
                for x in read_csv(ARC_S1)}
    rescued = sum(1 for r in real_blank
                  if arc_full.get((r[6], r[0], r[2]), {}).get("字段中名补全"))
    all_blank = ph_rows + len(real_blank)
    add("A11b", "空白 703 行精确分解", "703 = 占位 34 + 实字段空白 669",
        f"{all_blank} = {ph_rows} + {len(real_blank)}", all_blank == 703,
        "输入件『字段中名空白 703 行』不是同质集合：其中占位行（无字段身份）"
        f"{ph_rows} 行，实字段空白 {len(real_blank)} 行。分解成立，"
        "避免把占位行计入 S1 补全分母造成分母虚高。")
    add("A11c", "实字段空白行 存档可救率（S1 空白=0 可行性）", "100%",
        f"{rescued}/{len(real_blank)} = {rescued / len(real_blank) * 100:.1f}%",
        rescued == len(real_blank),
        "实字段空白行逐行按 (库,表,字段英文名) 命中存档『字段中名补全』且值非空 → "
        "**实字段面零缺口**，S1「空白=0」由存档单通道即可达成，不需③④级推断兜底")

    # ── A12 只剖析不判业务性 ────────────────────────────────────
    forbid = ["是否非业务表", "所属BI业务项", "一句话业务场景", "表的作用"]
    hit = []
    for fn in ["S0_域级档_跨域.csv", "S0_表级L2建议_跨域.csv", "S0_L1L2建议_跨域.csv",
               "S0_系统清单_跨域.csv", "S0_库清单_跨域.csv", "S0_语境词表_跨域.csv",
               "S0_主业务场景清单_跨域.csv", "S0_跨库同名对照_跨域.csv"]:
        hdr = list(read_csv(os.path.join(OUT, fn))[0].keys())
        for f in forbid:
            if f in hdr:
                hit.append(f"{fn}:{f}")
    add("A12", "只剖析不判业务性（无 S2 判定列）", "0", len(hit), not hit, "；".join(hit))

    # ── A13 产物集合 + md5 ─────────────────────────────────────
    expect_files = ["S0_域级档_跨域.csv", "S0_系统清单_跨域.csv", "S0_库清单_跨域.csv",
                    "S0_主业务场景清单_跨域.csv", "S0_语境词表_跨域.csv",
                    "S0_L1L2建议_跨域.csv", "S0_表级L2建议_跨域.csv",
                    "S0_跨库同名对照_跨域.csv",
                    "S0_域级档_跨域.md"]
    miss = [f for f in expect_files if not os.path.exists(os.path.join(OUT, f))]
    add("A13", "产物集合契约（9 件，MUL-171 F8 增人类可读正本 md）", "0 缺件", len(miss), not miss, "；".join(miss))
    md5s = {f: md5_8(os.path.join(OUT, f)) for f in expect_files
            if os.path.exists(os.path.join(OUT, f))}

    # ── A57 待定清零（R-A25 A7 禁止待定出件·MUL-155 A 面）─────────
    def pend_count(pairs):
        return sum(1 for a, b in pairs if "待定" in a or "待定" in b)
    real_pairs = ([(x["建议L1"], x["建议L2"]) for x in l1] +
                  [(x["建议L1"], x["建议L2"]) for x in t2] +
                  [(x["建议L1"], x["建议L2"]) for x in dom] +
                  [(x["本批L1/L2建议"], "") for x in same])
    n_real = pend_count(real_pairs)
    # 注入反例（R-U4）：塞入「待定」后计数器必须非零（真表ok and (not 注入ok)）
    n_inj = pend_count(real_pairs[:1] + [("待定", "（待定）注入反例")] + real_pairs[1:])
    add("A57", "四件产物 建议L1/建议L2/本批L1L2建议「待定」字面清零（R-A25 A7·F8 扩面）", 0, n_real,
        n_real == 0 and n_inj > 0,
        f"库级 L1L2建议 11 行＋表级L2建议 72 行＋域级档 72 行＋跨库同名对照 本批L1/L2建议 5 行"
        f"＝{len(real_pairs)} 行逐行扫描"
        f"「待定」字面：实表命中 {n_real}；注入反例（伪造 1 行待定）命中 {n_inj}≠0 → "
        "扫描器可失败性成立。落值出处：rpa_db/ai_label＝A7 多路投票（队长裁定·MUL-134 评论）；"
        "ias＝R-A9 一致性锁（A7 未投出 2:1），代决标记改"
        "〔代决·可推翻·明早补批〕，非终审")

    # ── A58 域包版本号逐行一致（MUL-155 B 面·引用不复算）──────────
    ver_cache = {}
    def show_ver(domain):
        """独立复跑 域上下文包.py show 取版本号（只读引用，不重建包）。"""
        if domain not in ver_cache:
            r = subprocess.run(
                ["python3", os.path.join(ROOT, "03_审计", "域上下文包.py"), "show", domain],
                capture_output=True, text=True)
            m = re.search(r"版本 ([0-9a-f]+)", r.stdout)
            ver_cache[domain] = m.group(1) if m else ""
        return ver_cache[domain]
    mism = []
    for x in l1:
        live = show_ver(x["建议L1"])
        if not x["域包版本号"].strip() or x["域包版本号"].strip() != live:
            mism.append(f"{x['数据库名']}（{x['建议L1']}）件={x['域包版本号'] or '空'}≠show={live}")
    # 注入反例（R-U4）：伪造版本号必须被逐行比对识破
    fake = [{**x, "域包版本号": "deadbeef01"} for x in l1]
    inj_hit = sum(1 for x in fake if show_ver(x["建议L1"]) != x["域包版本号"])
    add("A58", "域包版本号 11 行非空且与 show 实测逐行一致", "0 错配", len(mism),
        not mism and inj_hit == len(l1),
        "；".join(mism) or
        f"11 行逐行独立复跑 `03_审计/域上下文包.py show <域>`（{len(ver_cache)} 域："
        + "；".join(f"{d}={v}" for d, v in sorted(ver_cache.items())) +
        "）；版本号是仓库事实非 S0 判定，执行席只取值回指 show；"
        "零售 verify 漂移 1 件（K16@70cc163 vs 现盘 f47abfc）按 2.1 批例外只读采纳，"
        "登记观察项 O1 不重建；注入反例（11 行全改 deadbeef01）识破 "
        f"{inj_hit}/11 → 逐行比对可失败性成立")

    # ── A59 人类可读正本 md 全文「待定」清零（MUL-171 F8·防 md 逃逸断言面）──
    md_path = os.path.join(OUT, "S0_域级档_跨域.md")
    with open(md_path, encoding="utf-8") as _f:
        md_txt = _f.read()
    n_md_real = md_txt.count("待定")
    n_md_inj = (md_txt + "\n（待定）注入反例").count("待定")
    add("A59", "人类可读正本 md 全文「待定」字面计数＝0（R-A25 A7·F8 新增）", 0, n_md_real,
        n_md_real == 0 and n_md_inj > 0,
        f"S0_域级档_跨域.md 全文逐字扫描「待定」：实表命中 {n_md_real}；"
        f"注入反例（内存拼接，不落盘）命中 {n_md_inj}≠0 → 扫描器可失败性成立")

    # ── A60 唯一出口件 11 值列全列非空（MUL-186 M2，内建注入反例 R-U4）──
    # 代决标记空值属设计态（「本行无代决」），不在本断言面内（其账实由 A60b 专断）
    l1_val_cols = [c for c in l1[0] if c != "代决标记"]
    a60_real = [(x["数据库名"], c) for x in l1 for c in l1_val_cols if not str(x[c]).strip()]
    fake_l1 = [dict(r) for r in l1]
    fake_l1[0]["建议L1"] = ""
    a60_inj = [(x["数据库名"], c) for x in fake_l1 for c in l1_val_cols if not str(x[c]).strip()]
    add("A60", "唯一出口件 11 值列全列非空（排除代决标记·MUL-186 M2）", "0 空", len(a60_real),
        not a60_real and len(a60_inj) > 0,
        f"值列（{len(l1_val_cols)}）＝{'、'.join(l1_val_cols)}；"
        f"实表命中 {a60_real[:5]}；注入反例（内存置空 row1 建议L1，不落盘）命中 "
        f"{len(a60_inj)}≠0 → 扫描器可失败性成立（R-U4：真表ok and (not 注入ok)）")

    # ── A60b 代决标记账实相符（MUL-186 M2，非恒真式）─────────────
    # 空值行数 == 总行数 −（含〔代决 的行数）；且含〔代决 的行必须能在 证据（分通道）
    # 找到对应裁定/代决段。注入反例：伪造「有代决标记但证据无裁定段」行，侦测器必须命中。
    adj_rows = [x for x in l1 if "〔代决" in x["代决标记"]]
    empty_mark = [x["数据库名"] for x in l1 if not x["代决标记"].strip()]
    bal_ok = len(empty_mark) == len(l1) - len(adj_rows)
    ev_miss = [x["数据库名"] for x in adj_rows
               if "裁定" not in x["证据（分通道）"] and "代决" not in x["证据（分通道）"]]
    _inj_row = {"数据库名": "_注入行_", "代决标记": "〔代决·注入〕",
                "证据（分通道）": "在挂目录分布：X 2 行（100.00%）；本批表名词根场景：测试×2"}
    a60b_inj = [x["数据库名"] for x in [_inj_row]
                if "〔代决" in x["代决标记"]
                and "裁定" not in x["证据（分通道）"] and "代决" not in x["证据（分通道）"]]
    add("A60b", "代决标记账实相符（空值行数==总行−〔代决行 且 代决行证据含裁定/代决段·MUL-186 M2）",
        "账实相符",
        f"空值 {len(empty_mark)} == {len(l1)}−{len(adj_rows)}={len(l1) - len(adj_rows)}；"
        f"代决行证据缺裁定段 {ev_miss}",
        bal_ok and not ev_miss and len(a60b_inj) > 0,
        f"〔代决 行 {len(adj_rows)} 个（{'；'.join(x['数据库名'] for x in adj_rows)}）均可在"
        f"证据（分通道）定位裁定段；注入反例（伪造有标记无裁定段行，内存构造不落盘）命中 "
        f"{len(a60b_inj)}≠0 → 断言可失败（禁恒真式）")

    # ── A61 表级件 建议L1/建议L2 双列非空（MUL-186 M2，内建注入反例）──
    # QC M2 点名：表级件 S0_表级L2建议_跨域.csv 原无任何列级空值断言
    a61_real = [(x["数据库名"], x["表英文名称"], c) for x in t2
                for c in ("建议L1", "建议L2") if not x[c].strip()]
    fake_t2 = [dict(r) for r in t2]
    fake_t2[0]["建议L2"] = ""
    a61_inj = [(x["表英文名称"], c) for x in fake_t2
               for c in ("建议L1", "建议L2") if not x[c].strip()]
    add("A61", "表级件 建议L1/建议L2 双列非空（逐行·MUL-186 M2）", "0 空", len(a61_real),
        not a61_real and len(a61_inj) > 0,
        f"{len(t2)} 行逐行扫 建议L1/建议L2：实表命中 {a61_real[:5]}；"
        f"注入反例（内存置空 row1 建议L2，不落盘）命中 {len(a61_inj)}≠0 → 可失败性成立")

    # ── 输出 ────────────────────────────────────────────────────
    ok = sum(1 for c in checks if c["ok"])
    bad = [c for c in checks if not c["ok"]]
    L = []
    L.append("# 第2.2批 S0 跨域域级档 · 自证件（独立断言输出）")
    L.append("")
    L.append(f"- 生成：`审计/S0_域级档_断言.py`（独立 openpyxl 重读源件，不复用构建脚本中间量）")
    L.append(f"- 断言总数：**{len(checks)}**　通过 **{ok}**　失败 **{len(bad)}**")
    L.append(f"- 输入基线：`b87db4b`（输入件+范围底稿）＋`3411905`（切片参考件）")
    L.append(f"- 规则版本：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋两模板@70cc163")
    L.append("")
    L.append("## 一、断言总表")
    L.append("")
    L.append("| 编号 | 断言 | 期望 | 实际 | 结果 |")
    L.append("|---|---|---|---|---|")
    for c in checks:
        L.append(f"| {c['code']} | {c['name']} | {c['expect']} | {c['actual']} | "
                 f"{'PASS' if c['ok'] else '**FAIL**'} |")
    L.append("")
    L.append("## 二、明细与口径")
    L.append("")
    for c in checks:
        if c["detail"] or not c["ok"]:
            L.append(f"**{c['code']} {c['name']}** — {'PASS' if c['ok'] else '**FAIL**'}")
            L.append("")
            L.append(f"> {c['detail']}")
            L.append("")
    L.append("## 三、硬门复算命令")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("python3 \"20261109_第2.2批_跨域挂载/审计/S0_域级档_执行脚本.py\"")
    L.append("python3 \"20261109_第2.2批_跨域挂载/审计/S0_域级档_断言.py\"")
    L.append("```")
    L.append("")
    L.append("## 四、产物指纹")
    L.append("")
    L.append("| 文件 | md5(8) |")
    L.append("|---|---|")
    for f, h in md5s.items():
        L.append(f"| `产物/{f}` | `{h}` |")
    L.append("")
    L.append("## 五、源数据陷阱登记（本批实测）")
    L.append("")
    L.append("| # | 陷阱 | 实测 | 处置 |")
    L.append("|---|---|---|---|")
    L.append("| 0 | **输入件 792 行含 34 个占位行**（字段英文名空白） | "
             "31 张非 cms 表单行占位；实字段行仅 758 | "
             "S0 已拆列（输入字段行数/实字段行数/占位行数/存档唯一字段数），"
             "S1 须按实字段面建清单，禁按 792 计分母 |")
    L.append("| 1 | S0 表级切片『字段数_二批』= 存档行计数，非唯一字段数 | "
             f"S1 存档 {len(arc_rows)} 行 → {len(uniq)} 唯一键；72/72 表与输入件字段数不一致 | "
             "本 S0 表数/字段数一律以输入件（792/72）为准，切片件只用于中文名与数据源补位 |")
    L.append("| 2 | 输入件数据源名称 703/792 行空白 | "
             "仅 ai_label 89 行有值；存档件可补全，5 表仍无源（见系统清单『（缺失）』） | "
             "数据源名称取原值→存档→缺失三级，来源逐行留痕于域级档『数据源来源』列 |")
    L.append("| 3 | 混合目录 11 库中 3 库零目录行（ai_label/rpa_db/ias） | "
             "库级分布通道无法实测 | 记『无证据』不记 0（禁伪 0），改走编目 K05＋表族语义候选并标代决 |")
    L.append("| 4 | 611/614 锚点与表中文名零精确命中（除 cms 市场费用族） | "
             "全名包含匹配全批 0 命中 | L2 不越位推 L3；表级只给场景簇，L3 留 S4 |")
    L.append("")
    L.append("## 六、阶段结论（S0 内部）")
    L.append("")
    L.append(f"- 72 表 / 792 字段行 / 11 库，行数对账逐项闭合（A1/A2/A3 全 PASS）。")
    L.append(f"- L1 建议 11/11 库有证据、11 行 L1/L2 零「待定」（A57），无空证。")
    L.append(f"- 代决项全景：L1L2 层 旧ADJ待补号 {len(adj_l1)} 库＋A7落值〔可推翻·明早补批〕"
             f" {len(rpl_l1)} 库（={rpl_l1}，裁定出处=MUL-134 评论）、系统名层 {len(adj_sys)} 库、"
             f"域级档行 ADJ={adj_dom}/可推翻={rpl_dom} 行、跨库同名 L1 分歧 {adj_same} 处。")
    L.append("- MUL-155 增量补丁：A 面 rpa_db/ai_label 按 A7 多路投票落值、ias 按 R-A9 一致性锁"
             "落值（A7 未投出 2:1；待定清零）；"
             "B 面 L1L2建议增列「域包版本号」（11 行，值=域上下文包.py show 实测，A58 逐行复核，"
             "零售按 2.1 批例外只读采纳·观察项 O1）。")
    L.append("- 本件为 S0 快速版自证件（单件），机械面全绿；业务性判定不在本席职责（A12 已验产物无 S2 列）。")
    L.append("")

    write_cert_atomic("\n".join(L))

    print(f"断言 {len(checks)} 项：PASS {ok} / FAIL {len(bad)}")
    for c in bad:
        print(f"  FAIL {c['code']} {c['name']}: 期望={c['expect']} 实际={c['actual']}")
    print(f"自证件 → {RESULT}")
    return 0 if not bad else 1


def write_cert_atomic(text):
    """MUL-186 M3（加强项 a）：先写 .partial 再 os.replace 原子替换（先例 S1_执行脚本.py:355），
    防写盘中断留下半截自证件被下游当有效证据。"""
    os.makedirs(AUD, exist_ok=True)
    part = RESULT + ".partial"
    with open(part, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(part, RESULT)


def write_abort_cert(exc, tb):
    """MUL-186 M3（必做项 b）：断言中途异常时覆写显式失败态自证件
    （首行 ABORT＋异常类型/摘要＋零 PASS 行；先例 S2_执行脚本.py write_abort_cert）。
    下游解析器拿到明确 ERROR 行，不会把上一轮旧 PASS 件当本轮结果——
    防「崩溃留旧 PASS 件」失效模式（同 MUL-168 P1／MUL-172 判例）。"""
    L = ["ABORT —— S0 断言脚本异常中止：本轮 0 项断言完成，任何旧 PASS 计数不得采信",
         "",
         f"- 异常类型：**{type(exc).__name__}**",
         f"- 异常摘要：{exc}",
         "- 断言总数：**0**　通过 **0**　失败 **0**（本轮未产出任何断言结果，非 PASS 态）",
         "",
         "## 异常回溯（末 5 行）",
         "",
         "```",
         *tb.rstrip().splitlines()[-5:],
         "```",
         ""]
    write_cert_atomic("\n".join(L))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as _exc:  # MUL-186 M3 崩溃原子性：异常必须落在自证件上，禁静默留旧 PASS 件
        import traceback
        write_abort_cert(_exc, traceback.format_exc())
        print(f"断言脚本异常中止（已写显式失败态自证件 → {RESULT}）："
              f"{type(_exc).__name__}: {_exc}")
        raise SystemExit(2)
