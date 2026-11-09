#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.1批 S0 域级档 · 独立断言脚本（单件快速版自证件）

与执行脚本独立取数：本脚本直接回读输入 xlsx 与四清单产物，不复用执行脚本的中间变量。
断言口径：每条形如「实测 == 期望（来源）」，含唯一性主张者一律 count==1（R-4）。

运行：python3 20261109_第2.1批_零售ISP挂载/审计/S0_域级档_断言.py
输出：审计/S0_自证件_零售ISP.md ＋ 控制台；任一 FAIL 退出码 1
"""
import collections
import csv
import hashlib
import json
import os
import re
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.1批_零售ISP挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.1批.xlsx")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
REG591 = os.path.join(ROOT, "04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx")

PURE = re.compile(r"^[一-龥A-Za-z0-9_]+$")
EXP_TABLES, EXP_FIELDS, EXP_DBS = 76, 1377, 3

RESULTS = []


def check(code, name, expect, actual, source, ok=None):
    if ok is None:
        ok = (expect == actual) if not isinstance(expect, float) else abs(expect - actual) < 1e-9
    RESULTS.append({
        "code": code, "name": name,
        "expect": str(expect), "actual": str(actual),
        "source": source, "ok": bool(ok),
    })


def read_csv(name):
    p = os.path.join(OUT, name)
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    # ── 源回读 ───────────────────────────────────────────────
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    src_rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None]
    wb.close()
    inv = collections.OrderedDict()
    for r in src_rows:
        d = inv.setdefault((r[6], r[0]), {"cn": r[1], "src": r[5], "f": []})
        d["f"].append((r[2], r[3]))
    n_tab, n_fld = len(inv), len(src_rows)
    dbc = collections.Counter(k[0] for k in inv)
    names = collections.defaultdict(set)
    for db, t in inv:
        names[t].add(db)

    with open(SCOPE, encoding="utf-8") as f:
        scope = json.load(f)

    # 产物回读
    sysrows = read_csv("S0_系统清单_零售ISP.csv")
    dbrows = read_csv("S0_库清单_零售ISP.csv")
    scenerows = read_csv("S0_主业务场景清单_零售ISP.csv")
    vocabrows = read_csv("S0_语境词表_零售ISP.csv")
    l1rows = read_csv("S0_L1L2建议_零售ISP.csv")
    merged = read_csv("S0_域级档_零售ISP.csv")

    # ── A1 行数对账（三数相等 + 双向差集空，Mq1）───────────────
    scope_keys = set(scope)
    inv_keys = {f"{db}.{t}" for db, t in inv}
    check("A1-a", "表数对账：输入/范围底稿/期望 三数相等",
          EXP_TABLES, n_tab, "openpyxl 逐行 (库,表) 去重",
          ok=(n_tab == len(scope) == len(scope_keys) == EXP_TABLES))
    check("A1-b", "双向差集空（输入⊆范围底稿 ∧ 范围底稿⊆输入）",
          0, len(inv_keys ^ scope_keys), "键集合对称差")
    check("A1-c", "字段行数对账", EXP_FIELDS, n_fld, "Sheet1 数据区逐行计数")
    check("A1-d", "库数对账", EXP_DBS, len(dbc), "库名去重")
    check("A1-e", "逐表字段数与范围底稿一致",
          0, sum(1 for k, v in inv.items() if scope[f"{k[0]}.{k[1]}"]["fields"] != len(v["f"])),
          "批次范围_表级明细.json 逐键比对")

    # ── A2 零空值（Mq2）────────────────────────────────────
    req = {
        "S0_系统清单_零售ISP.csv": ["所属系统", "数据库名", "表数", "字段数", "表数占比"],
        "S0_库清单_零售ISP.csv": ["数据库名", "表数", "字段数", "原值覆盖率", "数据源名称"],
        "S0_主业务场景清单_零售ISP.csv": ["场景（词根簇）", "命中表数", "占本批表数比（非互斥）"],
        "S0_语境词表_零售ISP.csv": ["词根", "中文义", "词根类型", "出处（逐条）"],
        "S0_L1L2建议_零售ISP.csv": ["数据库名", "建议L1", "建议L2", "L2判定证据"],
        "S0_域级档_零售ISP.csv": ["清单类型", "主键值", "清单内容", "出处与口径"],
    }
    blanks = []
    for fn, cols in req.items():
        rows = read_csv(fn)
        for i, r in enumerate(rows, 2):
            for c in cols:
                if not str(r.get(c, "")).strip():
                    blanks.append(f"{fn}:{i}:{c}")
    check("A2", "必填列零空值（六件全量逐格）", 0, len(blanks),
          "逐文件×逐必填列×逐行", ok=(len(blanks) == 0))
    if blanks:
        print("BLANKS:", blanks[:10], file=sys.stderr)

    # ── A3 族同构（派发单硬门：25 族×3 库同构）─────────────────
    fam3 = sorted(t for t, dbs in names.items() if len(dbs) == 3)
    solo = sorted(t for t, dbs in names.items() if len(dbs) == 1)
    check("A3-a", "跨库同名族数＝25（唯一性主张，count==25）", 25, len(fam3), "表名按库数分组")
    check("A3-b", "独有表数＝1 且为 ic_item_match_20240319（唯一性主张，count==1）",
          ["ic_item_match_20240319"], solo, "表名按库数分组")
    mismatch = []
    for t in fam3:
        sets = {db: frozenset(x for x, _ in inv[(db, t)]["f"]) for db in names[t]}
        if len(set(sets.values())) != 1:
            mismatch.append(t)
    check("A3-c", "族内字段集不一致族数", 0, len(mismatch), "逐族 frozenset(字段英文名) 比对")
    check("A3-d", "族内逐字段行数全等（75 表两两同槽）", 0,
          sum(1 for t in fam3 if len({len(inv[(db, t)]["f"]) for db in names[t]}) != 1),
          "逐族字段行数集合大小")

    # ── A4 快照表 diff（不得整族默认同构）─────────────────────
    base = {x for x, _ in inv[("retail_isp_sub_db5", "ic_item_match")]["f"]}
    snap = {x for x, _ in inv[("retail_isp_sub_db5", "ic_item_match_20240319")]["f"]}
    check("A4-a", "快照表相对主表仅少 1 字段（唯一性主张 count==1）", 1, len(base - snap),
          "ic_item_match − ic_item_match_20240319")
    check("A4-b", "快照表无主表外新增字段", 0, len(snap - base), "反向差集")
    check("A4-c", "减少字段名＝sync_timestamp", ["sync_timestamp"], sorted(base - snap), "差集取值")

    # ── A5 历史表（_his）字段集全等 ──────────────────────────
    his = []
    for t in sorted(names):
        if t.endswith("_his"):
            b = t[:-4]
            if b in names:
                his.append((b, t))
    check("A5-a", "_his 历史表族数（唯一性主张 count==3）", 3, len(his), "表名后缀聚类")
    hdiff = [b for b, h in his
             if {x for x, _ in inv[("retail_isp_sub_db5", b)]["f"]}
             != {x for x, _ in inv[("retail_isp_sub_db5", h)]["f"]}]
    check("A5-b", "_his 与主表字段集差异族数", 0, len(hdiff), "db5 基准族逐字段集比对")

    # ── A6 主业务场景：分布非判定 + 覆盖闭合 ─────────────────
    covered = set()
    for r in scenerows:
        for x in r["命中表清单"].split("；"):
            x = x.strip()
            if x:  # 产物格式「表名@库名」→ 断言侧归一为「库名.表名」
                n, _, d = x.partition("@")
                covered.add(f"{d}.{n}")
    check("A6-a", "场景命中并集覆盖全批表数", n_tab, len(covered), "命中表清单解析并集（表名@库→库.表）")
    check("A6-b", "场景表覆盖差集为空（双向）", 0, len(covered ^ inv_keys), "与输入键集对称差")
    rewrit = [r["场景（词根簇）"] for r in scenerows
              if any(k in "".join(r.values()) for k in ("该域属于", "本域属于", "归属业务域", "判定为"))]
    check("A6-c", "主业务场景清单无业务域判定语句（只剖析不判业务性）", 0, len(rewrit),
          "全文关键词扫描")
    check("A6-d", "场景非互斥计数自洽：命中表数 == 命中表清单条数", 0,
          sum(1 for r in scenerows
              if int(r["命中表数"]) != len([x for x in r["命中表清单"].split("；") if x.strip()])),
          "逐行 命中表数 vs 清单条数")

    # ── A7 语境词条逐条带出处（Mq0-2）────────────────────────
    nosrc = [r["词根"] for r in vocabrows
             if not re.search(r"(词根词典_零售\.csv:第\d+行|本批字段中名核实|本批表中文名核实|本批表名层核实)",
                              r["出处（逐条）"])]
    check("A7-a", "语境词条零无源（每条指向词典行号或本批实例核实）", 0, len(nosrc),
          "逐条出处正则匹配")
    _vtype = collections.Counter(r["词根类型"] for r in vocabrows)
    check("A7-b", "语境词条数（D1 定标钉值；nit3 后 21 正条 + 9 场景专用 = 30）", 30, len(vocabrows),
          f"基线钉值 2026-11-09 复标；非恒真：产物增删词条即 FAIL。分型 {dict(_vtype)}")
    check("A7-c", "场景专用词根类条数（nit3 闭合：HIS/SKU/INFO/MATCH/ORG/PRIORITY/INTERNET/JFMALL/20240319）",
          9, _vtype.get("场景专用词根（仅表名层）", 0), "按词根类型计数")

    # ── A8 L1/L2 建议（库级唯一出口 + 证据非空）──────────────
    wb14 = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    it = wb14["0"].iter_rows(values_only=True)
    h14 = list(next(it))
    i_dir = h14.index("*所属目录")
    l1s, l2_set = set(), set()
    for r in it:
        p = [x for x in str(r[i_dir] or "").split("/") if x]
        if len(p) >= 2:
            l1s.add(p[1])
        if len(p) >= 4 and p[1] == "零售":
            l2_set.add((p[2], p[3]))
    wb14.close()
    check("A8-a", "L1 建议取值 ∈ 014 在册九域", 0,
          sum(1 for r in l1rows if r["建议L1"] not in l1s), "014 业务目录 L1 取值域")
    check("A8-b", "L1 建议单值＝零售（唯一性主张 count==1）", 1,
          len({r["建议L1"] for r in l1rows}), "逐库 L1 去重")
    check("A8-c", "L2 建议非空", 0, sum(1 for r in l1rows if not r["建议L2"].strip()),
          "L2 列逐行")
    check("A8-d", "L2 判定证据非空", 0, sum(1 for r in l1rows if not r["L2判定证据"].strip()),
          "L2判定证据列逐行")
    check("A8-e", "库级归属唯一：每库恰 1 行（count==3）", len(dbc), len(l1rows),
          "L1L2 建议件行数 vs 库数")
    check("A8-f", "L1L2 建议库集合 == 库清单库集合（双向差集空）", 0,
          len({r["数据库名"] for r in l1rows} ^ set(dbc)), "库名集合对称差")
    # 层位校验：建议L2 必须是 014 在册 L2 位名（防 L3 串层——本批首建即撞出的缺陷）
    l2_names = set()
    for (l2, _l3) in l2_set:
        l2_names.add(l2)
    check("A8-g", "建议L2 取值 ∈ 014 在册「零售」L2 位名集合（L3 不得串层）", 0,
          sum(1 for r in l1rows if r["建议L2"] not in l2_names),
          "014 *所属目录 第3段 L2 集合 vs 产物建议L2 列")
    check("A8-h", "L3 参考候选非空且带两法标注", 0,
          sum(1 for r in l1rows
              if not r["L3参考候选（非S0判定）"].strip()
              or "关键词加权法" not in r["L3参考候选（非S0判定）"]),
          "L3参考候选列逐行")

    # ── A9 表数零丢失零重复（Mq0-1）─────────────────────────
    sys_sum = sum(int(r["表数"]) for r in sysrows)
    db_sum = sum(int(r["表数"]) for r in dbrows)
    sys_fld = sum(int(r["字段数"]) for r in sysrows)
    db_fld = sum(int(r["字段数"]) for r in dbrows)
    check("A9-a", "系统清单表数总和", n_tab, sys_sum, "逐行求和")
    check("A9-b", "库清单表数总和", n_tab, db_sum, "逐行求和")
    check("A9-c", "系统清单字段数总和", n_fld, sys_fld, "逐行求和")
    check("A9-d", "库清单字段数总和", n_fld, db_fld, "逐行求和")
    check("A9-e", "库清单库名无重复", len(dbc), len({r["数据库名"] for r in dbrows}), "库名去重")

    # ── A10 库级归属唯一 / 系统名＝数据源别名 ───────────────
    check("A10-a", "系统清单每行数据库名不重叠", 0,
          len([d for r in sysrows for d in r["数据库名"].split("；")]) -
          len({d for r in sysrows for d in r["数据库名"].split("；")}),
          "展开数据库名列后查重")
    src_names = {v["src"] for v in inv.values()}
    # 在册系统名集（591 表画像所属系统 去重）——M3 修复：断言从「构造必真」改为可失败
    wbr = openpyxl.load_workbook(REG591, read_only=True, data_only=True)
    wsr = wbr["表画像591"]
    itr = wsr.iter_rows(values_only=True)
    hr = list(next(itr))
    isys = hr.index("所属系统")
    reg_systems = {str(r[isys]).strip() for r in itr if r[isys]}
    wbr.close()
    # 口径：(所属系统 ∈ 在册系统名集) OR (所属系统 ∈ 输入数据源别名集 AND 该行代决标记含〔代决〕)
    # 非在册且无代决标注 = FAIL（防「忽略在册名直接用别名」这类缺陷，正是 F1 的形态）
    bad_sys = []
    for r in sysrows:
        name = r["所属系统"]
        if name in reg_systems:
            continue
        if name in src_names and "〔代决" in (r.get("代决标记") or ""):
            continue
        bad_sys.append(name)
    check("A10-b", "所属系统 ∈（在册系统名集 ∪ 数据源别名集∩带〔代决〕标注）——非在册须留痕",
          0, len(bad_sys), "在册 591 表画像所属系统集 ∪ 输入数据源名集∩代决标记列；只查∈数据源集为构造必真，已弃")
    check("A10-b2", "在册同族名必须被显式引用（F1 防御）：系统清单证据列含在册系统名",
          0, sum(1 for r in sysrows if "零售IIS系统" not in r.get("系统名证据", "")),
          "591 表画像同名表→在册系统名，须出现在「系统名证据」列")
    check("A10-c", "系统清单行数＝数据源数（唯一性主张 count==2）", len(src_names), len(sysrows),
          "数据源去重 vs 系统清单行数")
    check("A10-d", "系统名置信度/证据/代决标记三列齐备非空", 0,
          sum(1 for r in sysrows
              if not r.get("系统名置信度", "").strip()
              or not r.get("系统名证据", "").strip()
              or not r.get("代决标记", "").strip()),
          "M4 补列后逐行非空")

    # ── A11 源值零改写 ─────────────────────────────────────
    # 表中文名：输入源值集合 == 语料中出现的集合（产物不含表中文名列，故验 md5 与行数）
    check("A11-a", "输入件 md5（源值未改写的锚）", "f01e334c0fc4811c18003aae412e3fa4", md5(SRC),
          "hashlib.md5")
    tcn = {v["cn"] for v in inv.values()}
    check("A11-b", "表中文名 distinct（D1 定标钉值，变动即须重审）", 22, len(tcn),
          "基线钉值 2026-11-09；非恒真：源值改写即 FAIL")

    # ── A12 R-N5 脏面（S1 增补留痕，非门禁）──────────────────
    imp = [r for r in src_rows if not PURE.match(r[3])]
    check("A12-a", "非纯名字段行数（R-N5 正则取反；D1 定标钉值）", 272, len(imp),
          "基线钉值 2026-11-09；非恒真：输入变更即 FAIL")
    check("A12-b", "非纯名 distinct（D1 定标钉值）", 48, len({r[3] for r in imp}),
          "基线钉值 2026-11-09；非恒真")
    check("A12-c", "首尾空白行数（D1 定标钉值）", 60,
          sum(1 for r in src_rows if r[3] != r[3].strip()), "基线钉值 2026-11-09；非恒真")
    check("A12-d", "含换行行数（D1 定标钉值）", 4,
          sum(1 for r in src_rows if "\n" in r[3]), "基线钉值 2026-11-09；非恒真")
    check("A12-e", "库清单非纯名行合计与实测一致", len(imp),
          sum(int(r["非纯名字段行数"]) for r in dbrows), "库清单逐行求和")

    # ── A12-f 双口径标注（M2：未 strip vs strip 必须都能复算）──
    imp_strip = [r for r in src_rows if not PURE.match(r[3].strip())]
    check("A12-f", "strip 后非纯名行数（ADV 件口径 212，须可与未 strip 272 并列复算）",
          212, len(imp_strip), "逐行 strip(字段中名) 后正则取反；与 A12-a(272) 构成双口径")

    # ── A15 场景词根 ↔ 语境词表闭合（QC nit3）──────────────
    vocab_roots = {r["词根"].upper() for r in vocabrows}
    scene_roots = set()
    for r in scenerows:
        for tok in re.findall(r"([A-Z0-9]+)×\d+", r["证据词根（本批表名命中次数）"]):
            scene_roots.add(tok)
    missing = sorted(scene_roots - vocab_roots)
    check("A15", "场景清单证据词根 ⊆ 语境词表词根（不闭合者须在词表显式标注「场景专用」）", 0,
          len(missing), f"差集 {missing}；词表第 X 类须标注")

    # ── A13 合并件四清单齐套 ────────────────────────────────
    kinds = collections.Counter(r["清单类型"] for r in merged)
    check("A13-a", "合并件清单类型数（唯一性主张 count==4）", 4, len(kinds), "清单类型去重")
    check("A13-b", "合并件行数 == 四清单行数之和", len(sysrows) + len(dbrows) + len(scenerows) + len(vocabrows),
          len(merged), "行数求和比对")
    states = {
        "①系统清单": len(sysrows), "②库清单": len(dbrows),
        "③主业务场景清单": len(scenerows), "④语境词表": len(vocabrows),
    }
    check("A13-c", "合并件各清单类型行数与单件一致", 0,
          sum(1 for k, v in states.items() if v != kinds.get(k, 0)), "逐类型比对")

    # ── A14 观察项：域包锚漂移（只登记不修）───────────────────
    pack = os.path.join(ROOT, "04_知识/域上下文包/零售.json")
    with open(pack, encoding="utf-8") as f:
        pk = json.load(f)
    check("A14-a", "域包登记锚（应为滞后锚，登记即通过）", "K16@70cc163",
          pk["规则版本"]["命名治理规则"], "域上下文包/零售.json 规则版本")
    cur = md5(os.path.join(ROOT, "05_技能底稿/命名治理规则.md"))
    check("A14-b", "现行命名治理规则 md5 与包内登记值不同（证明漂移真实存在）",
          True, cur != "12e4e836fb66"[:len(cur)] and not cur.startswith("12e4e836"),
          "md5sum 05_技能底稿/命名治理规则.md")

    # ── 输出自证件 ─────────────────────────────────────────
    npass = sum(1 for r in RESULTS if r["ok"])
    L = []
    L.append("# 第2.1批 S0 域级档 · 自证件（单件快速版）")
    L.append("")
    L.append(f"- 执行席：table-profiler ｜ 生成：2026-11-09 ｜ 规则版本：K16@f47abfc")
    L.append(f"- 输入基线：d38fd66（输入件 md5 `{md5(SRC)}`）＋ 3411905（切片参考，本批不采信）")
    L.append(f"- 断言总数 **{len(RESULTS)}** ｜ PASS **{npass}** ｜ FAIL **{len(RESULTS) - npass}**")
    L.append(f"- 唯一性主张一律 count==1（或明确计数）口径，见 A3-b/A4-a/A5-a/A8-b/A10-c/A13-a（R-4）")
    L.append("")
    L.append("| 编号 | 断言 | 期望 | 实测 | 结论 | 取数来源 |")
    L.append("|---|---|---|---|---|---|")
    for r in RESULTS:
        L.append(f"| {r['code']} | {r['name']} | `{r['expect']}` | `{r['actual']}` | "
                 f"{'PASS' if r['ok'] else '**FAIL**'} | {r['source']} |")
    L.append("")
    L.append("## 复算命令")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("python3 20261109_第2.1批_零售ISP挂载/审计/S0_域级档_断言.py")
    L.append("```")
    L.append("")
    L.append("## 硬门对账（派发单 ⑤）")
    L.append("")
    L.append("| 硬门 | 断言 | 状态 |")
    L.append("|---|---|---|")
    L.append("| 行数对账 76 表 / 1,377 行 | A1-a/A1-b/A1-c/A1-d/A1-e | "
             f"{'PASS' if all(r['ok'] for r in RESULTS if r['code'].startswith('A1')) else 'FAIL'} |")
    L.append("| 族同构（25 族×3 库） | A3-a/A3-b/A3-c/A3-d | "
             f"{'PASS' if all(r['ok'] for r in RESULTS if r['code'].startswith('A3')) else 'FAIL'} |")
    L.append("| L2 建议证据非空 | A8-c/A8-d | "
             f"{'PASS' if all(r['ok'] for r in RESULTS if r['code'] in ('A8-c', 'A8-d')) else 'FAIL'} |")
    L.append("| 表数零丢失零重复 | A9-a/A9-b/A9-c/A9-d | "
             f"{'PASS' if all(r['ok'] for r in RESULTS if r['code'].startswith('A9')) else 'FAIL'} |")
    L.append("| 语境词条逐条带出处 | A7-a | "
             f"{'PASS' if all(r['ok'] for r in RESULTS if r['code'] == 'A7-a') else 'FAIL'} |")
    L.append("| 只剖析不判业务性 | A6-c | "
             f"{'PASS' if all(r['ok'] for r in RESULTS if r['code'] == 'A6-c') else 'FAIL'} |")
    L.append("")
    with open(os.path.join(AUD, "S0_自证件_零售ISP.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

    for r in RESULTS:
        if not r["ok"]:
            print(f"FAIL {r['code']} {r['name']}: expect={r['expect']} actual={r['actual']}")
    print(f"S0 assertions: {npass}/{len(RESULTS)} PASS")
    return 0 if npass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
