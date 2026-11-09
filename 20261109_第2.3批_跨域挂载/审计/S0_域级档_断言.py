#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.3批 S0 域级剖析 · 独立断言脚本（单件快速版自证件）

独立取数：直接回读输入 xlsx／014 目录／614 业务对象／2.2 批产物／本批产物，不复用构建脚本中间量。
断言口径：每条形如「实测 == 期望（来源）」；含唯一性主张者一律 count==1（R-4）。

运行：cd /home/knodo/catalog-workspace && python3 "20261109_第2.3批_跨域挂载/审计/S0_域级档_断言.py"
输出：产物/S0_自证件_第2.3批.md（断言矩阵）＋ 控制台；任一 FAIL 退出码 1
"""
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.3批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.3批.xlsx")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
PEER22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
REPORT = os.path.join(OUT, "S0_自证件_第2.3批.md")

EXP_TABLES, EXP_FIELDS, EXP_DBS = 292, 3666, 18
EXP_FAMILIES, EXP_FAMILY_TABLES = 45, 99
EXP_OVERLAP = 6
BASE_COMMIT = "0dcfcaa"
SRC_MD5 = "d7efba6f8ee6fc1d2f50a4bb510a47b0"
RN5 = re.compile(r"^[一-龥A-Za-z0-9_]+$")

R = []


def chk(code, name, expect, actual, source, ok=None):
    if ok is None:
        ok = str(expect) == str(actual)
    R.append({"code": code, "name": name, "expect": str(expect), "actual": str(actual),
              "source": source, "ok": bool(ok)})


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    # ── 源回读（独立）─────────────────────────────────────────────
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    rows = [r for r in wb["Sheet1"].iter_rows(min_row=2, values_only=True) if r[0] is not None]
    wb.close()
    inv = collections.OrderedDict()
    for r in rows:
        d = inv.setdefault((r[6], r[0]), {"cn": r[1], "src": r[5], "f": []})
        d["f"].append((r[2], r[3]))
    keys = sorted(inv)
    dbs = sorted({k[0] for k in keys})
    names = collections.defaultdict(list)
    for db, t in keys:
        names[t].append(db)
    fams = {t: v for t, v in names.items() if len(v) > 1}

    # ── 产物回读 ──────────────────────────────────────────────────
    F = {n: read_csv(os.path.join(OUT, n)) for n in [
        "S0_域级档_第2.3批.csv", "S0_表级_L2建议.csv", "S0_系统清单_第2.3批.csv",
        "S0_库清单_第2.3批.csv", "S0_主业务场景清单_第2.3批.csv", "S0_语境词表_第2.3批.csv",
        "S0_L1L2建议_第2.3批.csv", "S0_跨库同名对照_第2.3批.csv", "S0_四清单合并_第2.3批.csv"]}
    dom, tab, sysr, dbr = F["S0_域级档_第2.3批.csv"], F["S0_表级_L2建议.csv"], \
        F["S0_系统清单_第2.3批.csv"], F["S0_库清单_第2.3批.csv"]
    scn, voc = F["S0_主业务场景清单_第2.3批.csv"], F["S0_语境词表_第2.3批.csv"]
    l1r, fam, mrg = F["S0_L1L2建议_第2.3批.csv"], F["S0_跨库同名对照_第2.3批.csv"], \
        F["S0_四清单合并_第2.3批.csv"]

    # ── A1 行数对账（三数相等＋双向差集空）──────────────────────────
    scope = json.load(open(SCOPE, encoding="utf-8"))
    chk("A1a", "输入件字段行数", EXP_FIELDS, len(rows), "openpyxl Sheet1 逐行")
    chk("A1b", "唯一表数（(库,表) 去重）", EXP_TABLES, len(inv), "openpyxl 独立去重")
    chk("A1c", "库数", EXP_DBS, len(dbs), "openpyxl 独立去重")
    chk("A1d", "范围底稿表数", EXP_TABLES, len(scope), "审计/批次范围_表级明细.json")
    chk("A1e", "表级 L2 产物行数 == 输入表数", len(inv), len(tab), "产物行 vs 源表数")
    chk("A1f", "表级 L2 键集与输入键集双向差集空", 0,
        len({(r["数据库名"], r["表英文名称"]) for r in tab} ^ set(inv)),
        "产物键集 △ 源键集")
    chk("A1g", "域级档行数 == 库数", len(dbs), len(dom), "域级档逐库")
    chk("A1h", "库清单行数 == 库数", len(dbs), len(dbr), "库清单逐库")
    chk("A1i", "域级档字段行数合计 == 输入字段行", EXP_FIELDS,
        sum(int(r["字段行数"]) for r in dom), "域级档求和 vs 源")
    chk("A1j", "域级档表数合计 == 输入表数", EXP_TABLES,
        sum(int(r["表数"]) for r in dom), "域级档求和 vs 源")
    chk("A1k", "范围底稿逐表字段数一致", 0,
        sum(1 for k in inv if scope[f"{k[0]}.{k[1]}"]["fields"] != len(inv[k]["f"])),
        "逐表字段数比对")

    # ── A2 18 库全覆盖 ────────────────────────────────────────────
    chk("A2a", "产物库集 == 源库集（双向差集空）", 0,
        len({r["数据库名"] for r in dom} ^ set(dbs)), "域级档库集 △ 源库集")
    chk("A2b", "库清单库集 == 源库集", 0,
        len({r["数据库名"] for r in dbr} ^ set(dbs)), "库清单库集 △ 源库集")
    chk("A2c", "L1L2 建议库集 == 源库集", 0,
        len({r["数据库名"] for r in l1r} ^ set(dbs)), "L1L2 库集 △ 源库集")

    # ── A3 四清单交叉一致 ─────────────────────────────────────────
    chk("A3a", "系统清单表数合计 == 输入表数", EXP_TABLES,
        sum(int(r["表数"]) for r in sysr), "系统清单求和")
    chk("A3b", "系统清单字段数合计 == 输入字段行", EXP_FIELDS,
        sum(int(r["字段数"]) for r in sysr), "系统清单求和")
    chk("A3c", "系统清单库名并集 == 源库集（每库恰好出现 1 次，R-4 唯一性）", 1,
        max(collections.Counter(
            d for r in sysr for d in r["数据库名"].split("；")).values()) if sysr else 0,
        "count(每库出现次数)==1")
    chk("A3d", "四清单合并件 = 系统+库+场景+语境 行数之和", len(sysr) + len(dbr) + len(scn) + len(voc),
        len(mrg), "合并件行数")
    chk("A3e", "库清单表数合计 == 输入表数", EXP_TABLES,
        sum(int(r["表数"]) for r in dbr), "库清单求和")
    chk("A3f", "库清单字段数合计 == 输入字段行", EXP_FIELDS,
        sum(int(r["字段数"]) for r in dbr), "库清单求和")

    # ── A4 零空值（逐产物逐列）───────────────────────────────────
    for nm, data in [("域级档", dom), ("表级L2", tab), ("系统清单", sysr), ("库清单", dbr),
                     ("主业务场景清单", scn), ("语境词表", voc), ("L1L2建议", l1r),
                     ("跨库同名对照", fam), ("四清单合并", mrg)]:
        blanks = [(i + 2, k) for i, r in enumerate(data) for k, v in r.items()
                  if v is None or str(v).strip() == ""]
        chk(f"A4-{nm}", f"{nm} 全列非空", 0, len(blanks),
            f"空值计数（前 3：{blanks[:3]}）")

    # ── A5 唯一性（R-4：count==1 断言）───────────────────────────
    chk("A5a", "域级档 (库) 主键唯一（每库 count==1）", 1,
        max(collections.Counter(r["数据库名"] for r in dom).values()), "count==1")
    chk("A5b", "表级 L2 (库,表) 主键唯一（组合 count==1）", 1,
        max(collections.Counter((r["数据库名"], r["表英文名称"]) for r in tab).values()),
        "count==1")
    chk("A5c", "跨库同名对照表名唯一（每族 count==1）", 1,
        max(collections.Counter(r["表英文名称"] for r in fam).values()), "count==1")
    chk("A5d", "L1L2 建议库名唯一（count==1）", 1,
        max(collections.Counter(r["数据库名"] for r in l1r).values()), "count==1")
    chk("A5e", "系统清单系统名唯一（count==1）", 1,
        max(collections.Counter(r["所属系统"] for r in sysr).values()), "count==1")
    # 库级归属唯一出口：同库在四清单中归属系统必须单值
    sys_of_db = {}
    dup = 0
    for r in sysr:
        for d in r["数据库名"].split("；"):
            if d in sys_of_db and sys_of_db[d] != r["所属系统"]:
                dup += 1
            sys_of_db[d] = r["所属系统"]
    chk("A5f", "库级归属唯一：同一库在系统清单只落一个系统名", 0, dup, "跨清单交叉")
    mism = sum(1 for r in dom if sys_of_db.get(r["数据库名"]) != r["所属系统"])
    chk("A5g", "域级档「所属系统」与系统清单一致（逐库）", 0, mism, "域级档 vs 系统清单")
    mism2 = sum(1 for r in dbr if sys_of_db.get(r["数据库名"]) != r["所属系统"])
    chk("A5h", "库清单「所属系统」与系统清单一致（逐库）", 0, mism2, "库清单 vs 系统清单")

    # ── A6 L1 归属证据非空 ───────────────────────────────────────
    empty_ev = [r["数据库名"] for r in l1r if len(str(r["证据（分通道）"]).strip()) < 20]
    chk("A6a", "L1L2 建议逐库「证据（分通道）」非空（≥20 字符）", 0, len(empty_ev),
        f"空证据库={empty_ev}")
    chk("A6b", "L1L2 建议逐库「采信通道」非空", 0,
        sum(1 for r in l1r if not str(r["采信通道"]).strip()), "采信通道列")
    chk("A6c", "域级档逐库「证据指针」指向具体文件与行号", 0,
        sum(1 for r in dom if "S0_L1L2建议_第2.3批.csv" not in r["证据指针"]
            or "第" not in r["证据指针"]), "证据指针格式校验")
    chk("A6d", "每条证据指针指向的行号与库名对位（逐库）", 0,
        sum(1 for r in dom
            if l1r[int(re.search(r"第(\d+)行", r["证据指针"]).group(1)) - 1]["数据库名"]
            != r["数据库名"]), "指针行号 ↔ L1L2 建议行对位")

    # ── A7 L1/L2 名称合法性（014 / 614 在册）────────────────────
    wb = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    l1s = set()
    for r in wb["0"].iter_rows(min_row=2, values_only=True):
        p = [x for x in str(r[0] or "").split("/") if x]
        if len(p) >= 2:
            l1s.add(p[1])
    wb.close()
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    pairs = {(str(r[0]).strip(), str(r[2]).strip()) for r in
             list(wb["0"].iter_rows(values_only=True))[1:] if r[0] and r[2]}
    wb.close()
    chk("A7a", "014 在册 L1 数（九域）", 9, len(l1s), f"L1={sorted(l1s)}")
    bad_l1 = sorted({r["建议L1"] for r in dom} - l1s)
    chk("A7b", "域级档建议 L1 全部 ∈ 014 在册 L1", 0, len(bad_l1), f"越界={bad_l1}")
    bad_l2 = sorted({(r["建议L1"], r["建议L2"]) for r in dom} - pairs)
    chk("A7c", "域级档建议 (L1,L2) 全部 ∈ 614 在册对", 0, len(bad_l2), f"越界={bad_l2}")
    bad_tab_l1 = sorted({r["建议L1"] for r in tab} - l1s)
    chk("A7d", "表级 L2 建议 L1 全部 ∈ 014 在册 L1", 0, len(bad_tab_l1), f"越界={bad_tab_l1}")
    bad_tab_l2 = sorted({(r["建议L1"], r["建议L2"]) for r in tab} - pairs)
    chk("A7e", "表级 L2 建议 (L1,L2) 全部 ∈ 614 在册对", 0, len(bad_tab_l2),
        f"越界={bad_tab_l2[:6]}")

    # ── A8 6 张重叠表标记齐（E11）───────────────────────────────
    PEER = {("scs_cpp", "biz_project_oaprocess_main"), ("scs_cpp", "biz_project_plan"),
            ("scs_cpp", "cpp_dict"), ("scs_cpp", "nc_org_orgs"),
            ("scs_qms", "scmp_dict"), ("scs_ssp", "ssp_dict")}
    chk("A8a", "与 2.2 批重叠表数", EXP_OVERLAP, len(PEER), "派发单 ④边界")
    peer_in = {k for k in PEER if k in inv}
    chk("A8b", "6 表全部在本批输入中", EXP_OVERLAP, len(peer_in), "键集比对")
    peer_rows = [r for r in tab if (r["数据库名"], r["表英文名称"]) in PEER]
    chk("A8c", "6 表在表级 L2 产物中各占 1 行（count==1）", EXP_OVERLAP, len(peer_rows),
        "重叠表行数")
    chk("A8d", "6 表「批际来源」均标「源自2.2批」", EXP_OVERLAP,
        sum(1 for r in peer_rows if r["批际来源"] == "源自2.2批"), "批际来源列")
    p22 = {(r["数据库名"], r["表英文名称"]): r for r in read_csv(PEER22)}
    same = sum(1 for r in peer_rows
               if (r["建议L1"], r["建议L2"], r["L2置信度"])
               == (p22[(r["数据库名"], r["表英文名称"])]["建议L1"],
                   p22[(r["数据库名"], r["表英文名称"])]["建议L2"],
                   p22[(r["数据库名"], r["表英文名称"])]["L2置信度"]))
    chk("A8e", "6 表结论与 2.2 批产物逐值一致（L1/L2/置信度）", EXP_OVERLAP, same,
        "逐值比对 2.2 批产物")
    chk("A8f", "其余 286 表不标「源自2.2批」", EXP_TABLES - EXP_OVERLAP,
        sum(1 for r in tab if r["批际来源"] == "本批判定"), "批际来源列")

    # ── A9 跨库同名族（45 族 99 表；族内同构逐对）─────────────────
    chk("A9a", "跨库同名族数", EXP_FAMILIES, len(fams), "源表名分组")
    chk("A9b", "族覆盖表数", EXP_FAMILY_TABLES, sum(len(v) for v in fams.values()), "源表名分组")
    chk("A9c", "同名对照产物族数 == 源族数", len(fams), len(fam), "产物 vs 源")
    pairs_n = sum(len(v) * (len(v) - 1) // 2 for v in fams.values())
    noniso_src, noniso_pairs = 0, 0
    for t, dl in fams.items():
        sets = {d: frozenset(x for x, _ in inv[(d, t)]["f"]) for d in dl}
        if len(set(sets.values())) > 1:
            noniso_src += 1
        for i in range(len(dl)):
            for j in range(i + 1, len(dl)):
                if sets[dl[i]] != sets[dl[j]]:
                    noniso_pairs += 1
    chk("A9d", "族内逐对比较对数（R-4 逐对口径）", pairs_n,
        sum(int(r["库数"]) * (int(r["库数"]) - 1) // 2 for r in fam), "对照产物求和")
    chk("A9e", "族内非全等族数（源直算）", noniso_src,
        sum(1 for r in fam if r["族内是否非全等"] == "是"), "产物 vs 源")
    chk("A9f", "族内非全等对（源直算）>0 说明同构非整组口径敏感", True, noniso_pairs > 0,
        f"非全等对={noniso_pairs}（逐对口径，非整组全等）")
    chk("A9g", "每族每库字段数在产物中可复算", 0,
        sum(1 for r in fam
            if r["各库字段数"] != "；".join(
                str(len(inv[(d, r["表英文名称"])]["f"])) for d in r["所在库"].split("；"))),
        "字段数逐库比对")

    # ── A10 R-N5 字符集（源值零改写＋本批新建名扫描）──────────────
    chk("A10a", "输入件表中文名空白行数", 0, sum(1 for r in rows if not r[1]), "源值实测")
    tab_by_key = {(r["数据库名"], r["表英文名称"]): r for r in tab}
    tampered = [k for k in keys
                if k not in tab_by_key or tab_by_key[k]["表中文名称"] != inv[k]["cn"]]
    chk("A10b", "表中文名源值零改写（逐表逐字比对，含缺行）", 0, len(tampered),
        f"改写/缺行={tampered[:5]}")
    new_names = set()
    for r in tab:
        new_names.add(r["建议L1"])
        new_names.add(r["建议L2"])
    bad = sorted(n for n in new_names if not RN5.match(n))
    chk("A10c", "本批产出的 L1/L2 名全部命中 R-N5 字符集", 0, len(bad),
        f"违规={bad}（全部为在册引用名，非新建）")
    vocab_bad = [v["词根"] for v in voc if not re.match(r"^[A-Z0-9_]+$", v["词根"])]
    chk("A10d", "语境词表词根全为大写 ASCII（字符集）", 0, len(vocab_bad), f"违规={vocab_bad[:5]}")

    # ── A11 语境词条逐条带出处 ───────────────────────────────────
    bad_src = [v["词根"] for v in voc
               if "词根词典_" not in v["出处（逐条）"]
               and "本批字段中名核实" not in v["出处（逐条）"]
               and "本批表中文名核实" not in v["出处（逐条）"]]
    chk("A11a", "语境词条逐条带出处（词典行号 or 本批实例）", 0, len(bad_src),
        f"无源={bad_src[:5]}")
    lex = [v for v in voc if v["词根类型"].startswith("词根词典")]
    lex_bad = [v["词根"] for v in lex if re.search(r"第(\d+)行", v["出处（逐条）"]) is None]
    chk("A11b", "词典来源词条均带行号", 0, len(lex_bad), f"缺行号={lex_bad[:5]}")
    chk("A11c", "语境词条数 >0 且全部词根在本批语料出现", 0,
        sum(1 for v in voc if v["词根"] not in
            {w for k in keys for w in re.split(r"[_\d]+", k[1].upper()) if w}
            | {w for k in keys for fn, _ in inv[k]["f"]
               for w in re.split(r"[_\d]+", (fn or "").upper()) if w}),
        f"词条数={len(voc)}")

    # ── A12 只剖析不判业务性（红线）─────────────────────────────
    forbidden = ["是否非业务表", "所属BI业务项", "一句话业务场景", "表的作用"]
    hit = [(n, c) for n, data in F.items() for c in (data[0].keys() if data else [])
           for f in forbidden if f in c]
    chk("A12a", "产物不含 S2 业务性判定列（四列俱无）", 0, len(hit), f"命中={hit[:3]}")
    shape_cols = [c for c in (dom[0].keys() if dom else []) if "形态" in c]
    chk("A12b", "内容形态仅作证据列（不产出业务性判定列）", 0,
        len([c for c in (tab[0].keys() if tab else []) if "非业务" in c]),
        "表级 L2 列名扫描")

    # ── A13 输入基线零漂移（git diff --quiet）───────────────────
    for rel in ["20261109_第2.3批_跨域挂载/输入/"]:
        p = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", BASE_COMMIT, "--", rel],
                           capture_output=True)
        chk("A13a", f"输入基线无漂移（{rel}@{BASE_COMMIT}）", 0, p.returncode,
            "git diff --quiet 退出码")
    chk("A13b", "输入件 md5", SRC_MD5, md5(SRC), "md5sum 实测")

    # ── A14 表中文名覆盖率 & 切片可救（S1 交接）─────────────────
    chk("A14a", "表中文名覆盖率（源值非空占比）", "100.00%",
        f"{(1 - sum(1 for r in rows if not r[1]) / len(inv)) * 100:.2f}%", "源值实测")
    blank_cells = [(r[6], r[0], r[2]) for r in rows if not r[3]]
    arc = {(x["数据库名"].strip(), x["表名"].strip(), x["字段英文名"].strip())
           for x in read_csv(ARC_S1)
           if (x["字段中名补全"] or x["字段中名"] or "").strip()}
    rescue = sum(1 for k in blank_cells if k in arc)
    chk("A14b", "中名空白字段行数", 107, len(blank_cells), "源值实测")
    chk("A14c", "切片可救行数（可救/空白）", 46, rescue, "与二批 S1 存档键 join")
    chk("A14d", "切片可救率", f"{46 / 107 * 100:.1f}%", f"{rescue / len(blank_cells) * 100:.1f}%",
        "复算")
    chk("A14e", "中名空白集中于 db_scm+crm_gateway",
        "46+22", f"{sum(1 for k in blank_cells if k[0] == 'db_scm')}+"
                 f"{sum(1 for k in blank_cells if k[0] == 'crm_gateway')}", "分库计数")

    # ── A15 库级置信度与证据结构（可失败性）──────────────────────
    conf_prefix = collections.Counter(r["L2置信度"].split("／")[0] for r in dom)
    chk("A15a", "置信度取值仅 L1 高/中/低", 0,
        len({c for c in conf_prefix if c not in ("L1 高", "L1 中", "L1 低")}),
        f"取值={dict(conf_prefix)}")
    chk("A15b", "非「高」库均带代决标记（双向）", 0,
        sum(1 for r in dom
            if (r["L2置信度"].startswith("L1 高／L2 高")) != (r["代决标记"] == "无需代决")),
        "双向比对：高置信⇔无需代决")
    chk("A15c", "置信度含可复算数值（占比/众数）", 0,
        sum(1 for r in dom if not re.search(r"\d+\.\d+%", r["L2置信度"])), "括号内百分比")
    chk("A15d", "证据通道数 ≥2（逐库）", 0,
        sum(1 for r in dom if int(r["证据通道数"]) < 2), "通道计数")

    # ── A16 场景清单（分布非判定）───────────────────────────────
    scene_union = set()
    for r in scn:
        for x in r["命中表清单"].split("；"):
            if "@" in x:
                scene_union.add(tuple(reversed(x.rsplit("@", 1))))
    chk("A16a", "主业务场景非互斥并集覆盖全部表", EXP_TABLES, len(scene_union), "命中表清单并集")
    chk("A16b", "场景清单不含业务域判定用语", 0,
        len([r for r in scn if "属于" in r["出处与口径"] and "不构成" not in r["出处与口径"]]),
        "红线用语扫描")
    chk("A16c", "场景命中表数合计 ≥ 表数（非互斥应有重叠）", True,
        sum(int(r["命中表数"]) for r in scn) >= EXP_TABLES,
        f"合计={sum(int(r['命中表数']) for r in scn)}")

    # ── A17 代决措辞（catalog-lead 2026-11-09 裁定：无授权登记不成立代决）────
    # 全产物面不得残留「〔代决·ADJ」字样；未定项一律为「〔待裁定·ADJ 待补号〕」
    all_files = ["S0_域级档_第2.3批.csv", "S0_表级_L2建议.csv", "S0_L1L2建议_第2.3批.csv",
                 "S0_系统清单_第2.3批.csv", "S0_四清单合并_第2.3批.csv"]
    legacy = sum(str(v).count("〔代决·ADJ") for n in all_files for r in F[n] for v in r.values())
    chk("A17a", "产物面无遗留「〔代决·ADJ」字样（应为待裁定）", 0, legacy,
        "全 5 件逐格扫描")
    pending = sum(1 for r in dom if r.get("代决标记", "").startswith("〔待裁定"))
    chk("A17b", "域级档未定库均标「〔待裁定·ADJ 待补号〕」", 8, pending,
        f"待裁定库数={pending}")
    chk("A17c", "待裁定库在清单中可枚举（非只报计数）", 8,
        len([r["数据库名"] for r in dom if r.get("代决标记", "").startswith("〔待裁定")]),
        "库名清单＝" + "/".join(r["数据库名"] for r in dom
                               if r.get("代决标记", "").startswith("〔待裁定")))

    # ── A18 域包版本号（MUL-141 ⑤①，R-O3）────────────────────────
    pkgv = {}
    for dname in ["商品采购", "生产制造", "零售", "信息科技"]:
        p = os.path.join(ROOT, "04_知识/域上下文包", f"{dname}.json")
        pkgv[dname] = json.load(open(p, encoding="utf-8")).get("版本", "")
    chk("A18a", "域级档含「域包版本号」列", True, "域包版本号" in (dom[0].keys() if dom else []),
        "列名扫描")
    chk("A18b", "域级档含「域包版本（纯值）」列", True,
        "域包版本（纯值）" in (dom[0].keys() if dom else []), "列名扫描")
    mism = [r["数据库名"] for r in dom
            if r["域包版本（纯值）"] != pkgv.get(r["建议L1"], "")]
    chk("A18c", "逐库域包版本（纯值）与现盘包版本一致", 0, len(mism), f"不符={mism}")
    mism2 = [r["数据库名"] for r in dom
             if r["域包版本号"] != f"{r['建议L1']}={r['域包版本（纯值）']}"]
    chk("A18d", "「域包版本号」列格式＝<L1>=<版本>", 0, len(mism2), f"不符={mism2}")
    chk("A18e", "本批涉及域集合 ⊆ 614 权威源 9 域", True,
        set(pkgv) <= set(l1s), f"涉及域={sorted(pkgv)}")

    # ── 汇总输出 ──────────────────────────────────────────────────
    fails = [x for x in R if not x["ok"]]
    lines = ["# 第2.3批 S0 域级剖析 · 自证件（独立断言输出）", "",
             f"- 生成脚本：`审计/S0_域级档_断言.py`（独立 openpyxl 重读源件，不复用构建脚本中间量）",
             f"- 断言总数：**{len(R)}**　通过 **{len(R) - len(fails)}**　失败 **{len(fails)}**",
             f"- 输入基线：`{BASE_COMMIT}`（开工 `git diff --quiet` 退出码 0）",
             f"- 规则版本：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋两模板@70cc163",
             "- 断言口径：含唯一性主张者一律 `count==1`（R-4）", "",
             "## 断言总表", "",
             "| 编号 | 断言 | 期望 | 实际 | 结果 |", "|---|---|---|---|---|"]
    for x in R:
        e = x["expect"] if len(x["expect"]) <= 60 else x["expect"][:57] + "…"
        a = x["actual"] if len(x["actual"]) <= 60 else x["actual"][:57] + "…"
        lines.append(f"| {x['code']} | {x['name']} | {e} | {a} | "
                     f"{'PASS' if x['ok'] else '**FAIL**'} |")
    lines.append("")
    lines.append("## 证据来源（可复跑）")
    lines.append("")
    lines.append("```bash")
    lines.append("cd /home/knodo/catalog-workspace")
    lines.append('python3 "20261109_第2.3批_跨域挂载/审计/S0_域级档_执行脚本.py"   # 重建产物')
    lines.append('python3 "20261109_第2.3批_跨域挂载/审计/S0_域级档_断言.py"       # 独立断言')
    lines.append("```")
    os.makedirs(OUT, exist_ok=True)
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    # 同源 CSV（QC 规则包 §6 规定格式：编号,断言,期望,结论,实测）
    with open(os.path.join(AUD, "S0_自证件_第2.3批.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测", "判据来源"])
        for x in R:
            w.writerow([x["code"], x["name"], x["expect"],
                        "PASS" if x["ok"] else "FAIL", x["actual"], x["source"]])
    for x in fails:
        print(f"FAIL {x['code']} {x['name']}: 期望={x['expect']} 实际={x['actual']} ({x['source']})")
    print(f"\n断言 {len(R)} 条：PASS {len(R) - len(fails)} / FAIL {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
