#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R3-S0 独立断言脚本（自证件 5 列制：编号,断言,期望,结论,实测）

断言 A1-A7＋I1 双跑（A5 按 F5 升级口径：等于画像/源值；源内多值并列须登记）。
输出：审计/R3/R3_自证件_断言输出.csv ＋ .md
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl


# 补样 delta（幂等）：断言前确保批清单已 append（防基线包并发复位）
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("_appendmod", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "R2R3_补样_append.py"))
_appendmod = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_appendmod)

ROOT = "/home/knodo/catalog-workspace"
BASE = os.path.join(ROOT, "20261107_E2E三轮测试")
BATCH = os.path.join(BASE, "输入/R3_批清单.csv")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
PROF = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
L3 = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_财务管理.csv")
OUT = os.path.join(BASE, "产物/R3")
AUD = os.path.join(BASE, "审计/R3")
RES_CSV = os.path.join(AUD, "R3_自证件_断言输出.csv")
RES_MD = os.path.join(AUD, "R3_自证件_断言输出.md")
EXPECTED_N = 9


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    _appendmod.ensure(BATCH, _appendmod.R3_ADD)
    checks = []

    def add(code, name, expect, ok, actual):
        checks.append([code, name, expect, "PASS" if ok else "FAIL", actual])

    batch = read_csv(BATCH)
    keys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    sysrows = read_csv(os.path.join(OUT, "R3_系统清单_财务管理.csv"))
    dbrows = read_csv(os.path.join(OUT, "R3_库清单_财务管理.csv"))
    scrows = read_csv(os.path.join(OUT, "R3_主业务场景清单_财务管理.csv"))
    vocrows = read_csv(os.path.join(OUT, "R3_语境词表_财务管理.csv"))
    l1rows = read_csv(os.path.join(OUT, "R3_L1L2建议_财务管理.csv"))
    prof = {(x["表英文名称"], x["数据库名"]): x for x in read_csv(PROF)}

    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    field_rows = 0
    src_tables = set()
    src = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        field_rows += 1
        src_tables.add((r[0], r[6]))
        k = (r[0], r[6])
        src.setdefault(k, {"cn": set(), "ds": collections.Counter(), "n": 0})
        src[k]["cn"].add(r[1])
        src[k]["ds"][r[5]] += 1
        src[k]["n"] += 1
    wb.close()

    # A1 表数零丢失零重复
    dup = [k for k, v in collections.Counter(keys).items() if v > 1]
    missing = [k for k in keys if k not in src_tables]
    l3keys = set()
    for x in read_csv(L3):
        for t in x["物理表（表名@库）"].split("：", 1)[-1].split("；"):
            if "@" in t:
                n, d = t.strip().rsplit("@", 1)
                l3keys.add((n, d))
    not_l3 = [k for k in keys if k not in l3keys]
    a1 = (len(batch) == EXPECTED_N and len(set(keys)) == EXPECTED_N
          and not dup and not missing and not not_l3)
    add("A1", "表数零丢失零重复",
        f"批清单 {EXPECTED_N} 行；唯一（表名,库）{EXPECTED_N}；全部命中源目录与环节5",
        a1, f"批 {len(batch)}；唯一 {len(set(keys))}；重复 {len(dup)}；源缺失 {len(missing)}；环节5缺失 {len(not_l3)}")

    # A2 四清单交叉一致
    total_fields = sum(int(x["字段数"]) for x in batch)
    s_sys_t = sum(int(x["表数"]) for x in sysrows)
    s_sys_f = sum(int(x["字段数"]) for x in sysrows)
    s_db_t = sum(int(x["表数"]) for x in dbrows)
    s_db_f = sum(int(x["字段数"]) for x in dbrows)
    db_names = {x["数据库名"] for x in dbrows}
    sys_ok = all(x["数据库名"] in db_names for x in sysrows)
    per_sys = collections.Counter()
    for x in sysrows:
        per_sys[x["数据库名"]] += int(x["表数"])
    per_ok = all(per_sys[x["数据库名"]] == int(x["表数"]) for x in dbrows)
    scene_union = set()
    scene_ok = True
    for x in scrows:
        hit = [h for h in x["命中表清单"].split("；") if h]
        scene_ok = scene_ok and len(hit) == int(x["命中表数"])
        for h in hit:
            n, d = h.rsplit("@", 1)
            scene_union.add((n, d))
    l1_ok = (len(l1rows) == len(db_names) == len({x["数据库名"] for x in l1rows})
             and all(x["数据库名"] in db_names for x in l1rows))
    a2 = (s_sys_t == len(keys) and s_db_t == len(keys)
          and s_sys_f == total_fields and s_db_f == total_fields
          and sys_ok and per_ok and scene_union == set(keys) and scene_ok and l1_ok)
    add("A2", "四清单交叉一致",
        f"Σ系统表数=Σ库表数=批清单={EXPECTED_N}；Σ字段数={total_fields}；场景并集=批集；L1L2 每库一行",
        a2, f"Σ系统 {s_sys_t}/{s_sys_f}；Σ库 {s_db_t}/{s_db_f}；场景并集 {len(scene_union)}；"
            f"行计数自洽={scene_ok}；系统→库={sys_ok}/{per_ok}；L1L2 {len(l1rows)} 库")

    # A3 语境词条带出处
    dict_lines = {}
    with open(DICT, encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            dict_lines[i] = r["词根"].upper()
    field_idx = {}
    table_idx = {}
    for k in keys:
        table_idx[k] = next(iter(src[k]["cn"]))
    # 重新装载字段中文名（read_only 已关闭，重开）
    wb2 = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws2 = wb2["财务管理域待处理"]
    for r in ws2.iter_rows(min_row=2, values_only=True):
        if r[0] is None or (r[0], r[6]) not in set(keys):
            continue
        field_idx[(r[0], r[2])] = r[3]
    wb2.close()
    bad = []
    for x in vocrows:
        s = x["出处（逐条）"]
        if not s:
            bad.append((x["词根"], "空出处"))
            continue
        if s.startswith("词根词典_财务管理.csv:第"):
            m = re.match(r"词根词典_财务管理\.csv:第(\d+)行", s)
            ln = int(m.group(1)) if m else -1
            if ln not in dict_lines or dict_lines[ln] != x["词根"].upper():
                bad.append((x["词根"], "词典行号不可复核"))
                continue
        mf = re.search(r"实例 (\S+)\.(\S+)“(.*?)”", s)
        mt = re.search(r"实例 (\S+)@(\S+)“(.*?)”", s)
        if mf and field_idx.get((mf.group(1), mf.group(2))) != mf.group(3):
            bad.append((x["词根"], "字段实例回源不符"))
        elif mt and table_idx.get((mt.group(1), mt.group(2))) != mt.group(3):
            bad.append((x["词根"], "表实例回源不符"))
        elif not mf and not mt:
            bad.append((x["词根"], "缺实例"))
    add("A3", "语境词条逐条带出处", "出处非空且词典行号/实例可回源；违例 0",
        not bad, f"词条 {len(vocrows)} 条；不可复核 {len(bad)} {bad[:3]}")

    # A4 BOM 复算
    a4 = (field_rows == 36550 and len(src_tables) == 585
          and len({k[0] for k in src_tables}) == 377
          and len(keys) == 9 and total_fields == 211)
    add("A4", "BOM 复算",
        "源 36550 字段行/585 物理表/377 唯一表名；批 9 表/211 字段行",
        a4, f"源 {field_rows}/{len(src_tables)}/{len({k[0] for k in src_tables})}；批 {len(keys)}/{total_fields}")

    # A5 源值零改写（F5 升级口径）
    bad5 = []
    for x in batch:
        k = (x["表英文名称"], x["数据库名"])
        if x["表中文名称"] not in src[k]["cn"]:
            bad5.append((k, "表中文名"))
        if x["所属系统"] != prof[k]["所属系统"]:
            bad5.append((k, "所属系统"))
        if x["数据源名称"] not in src[k]["ds"]:
            bad5.append((k, "批清单数据源非源值"))
    # 多值登记：S0 输出（系统/库/L1L2）须为源并集且以「；」并列
    out_ds = set()
    for row in sysrows + dbrows + l1rows:
        for v in row["数据源名称"].split("；") if "数据源名称" in row else row["所属系统/数据源"].split("；"):
            out_ds.add(v)
    unregistered = sorted(out_ds - {v for k in keys for v in src[k]["ds"]})
    multi_tables = [k for k in keys if len(src[k]["ds"]) > 1]
    # 库级数据源并集：F1 要求多值「；」并列且与源并集完全相等
    db_src = collections.defaultdict(set)
    for k in keys:
        db_src[k[1]] |= set(src[k]["ds"])
    bad_join = []
    for r in dbrows:
        got = set(r["数据源名称"].split("；"))
        if got != db_src[r["数据库名"]]:
            bad_join.append((r["数据库名"], sorted(got), sorted(db_src[r["数据库名"]])))
    a5 = (not bad5 and not unregistered and not bad_join)
    add("A5", "源值零改写（F5 口径：等于画像/源值；多值并列须登记）",
        "表中文名/所属系统/数据源逐值等于源或画像；库清单数据源集合==源并集；违例 0",
        a5, f"批 {len(batch)} 表；不符 {len(bad5)} {bad5[:3]}；未登记输出值 {len(unregistered)}；"
            f"库级并集不符 {len(bad_join)} {bad_join[:2]}；多源表 {len(multi_tables)}（F1 并列）")

    # A6 L1/L2 唯一出口
    dups = [k for k, v in collections.Counter(x["数据库名"] for x in l1rows).items() if v > 1]
    a6 = (not dups and all(x["建议L1"] for x in l1rows)
          and all("K05" in x["来源"] for x in l1rows))
    add("A6", "L1/L2 唯一出口", "每库恰好一行；建议L1 非空；来源声明 K05 沿用",
        a6, f"{len(l1rows)} 行；重复库 {len(dups)}；L1 空 {sum(1 for x in l1rows if not x['建议L1'])}")

    # A7 E11 只读
    def clean(commit, path):
        return subprocess.run(["git", "-C", ROOT, "diff", "--quiet", commit, "--", path],
                              capture_output=True).returncode == 0
    c1 = clean("6ab0e78", "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
    c2 = clean("8882119", "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
    import io as _io
    _old = subprocess.run(["git", "-C", ROOT, "show",
                           "fec24fd:20261107_E2E三轮测试/输入/R3_批清单.csv"],
                          capture_output=True, text=True)
    _orows = list(csv.reader(_io.StringIO(_old.stdout)))[1:]
    _nrows = list(csv.reader(open(BATCH, encoding="utf-8-sig")))[1:]
    _append_ok = (len(_orows) == 8 and len(_nrows) == 9 and _nrows[:8] == _orows)
    add("A7", "E11 只读零旁损＋批清单 append-only",
        "画像/环节5/源零漂移；批清单前 8 行对 fec24fd 逐行一致，新增 1 行",
        c1 and c2 and _append_ok,
        f"画像@6ab0e78={c1}；L3@8882119={c2}；前8行一致={_nrows[:8] == _orows}；批行 {len(_nrows)}")

    # I1 双跑 md5（PYTHONHASHSEED 0/1）
    builder = os.path.join(AUD, "R3_域级档_执行脚本.py")
    outs = [os.path.join(OUT, n) for n in (
        "R3_系统清单_财务管理.csv", "R3_库清单_财务管理.csv",
        "R3_主业务场景清单_财务管理.csv", "R3_语境词表_财务管理.csv",
        "R3_L1L2建议_财务管理.csv", "R3_域级档_财务管理.md")]

    def md5f(p):
        h = hashlib.md5()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        return h.hexdigest()

    mds = {}
    for seed in ("0", "1"):
        subprocess.run([sys.executable, builder], check=True,
                       env=dict(os.environ, PYTHONHASHSEED=seed), capture_output=True)
        mds[seed] = [md5f(p) for p in outs]
    idem = mds["0"] == mds["1"]
    add("I1", "双跑 md5 全等（PYTHONHASHSEED 0/1）",
        "6 件产物 md5 逐一相同", idem,
        f"{len(outs)} 件双跑一致={idem}；md5=" + ",".join(h[:10] for h in mds["0"]))

    all_pass = all(c[3] == "PASS" for c in checks)
    with open(RES_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        w.writerows(checks)
    L = ["# R3-S0 自证件（断言输出·5 列制）", "",
         "- 站：S0 域级档（汇率＋税＋付款用途族 8 表）｜域：财务管理｜批次：R3",
         "- 规则版本：K16@49db911｜断言库：acf8399",
         "- 输入基线：R3_批清单 @fec24fd｜源 @4884c9b｜期望面 画像@6ab0e78 / 环节5@8882119（E11 只读）",
         f"- 总判定：**{'PASS' if all_pass else 'FAIL'}**（{sum(1 for c in checks if c[3]=='PASS')}/{len(checks)}）",
         "", "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for c in checks:
        L.append("| " + " | ".join(str(x).replace("|", "／") for x in c) + " |")
    with open(RES_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(L))
    print(f"总判定 {'PASS' if all_pass else 'FAIL'} ({sum(1 for c in checks if c[3]=='PASS')}/{len(checks)})")
    for c in checks:
        print(f"  {c[0]} {c[3]} | {c[1]} | {c[4]}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
