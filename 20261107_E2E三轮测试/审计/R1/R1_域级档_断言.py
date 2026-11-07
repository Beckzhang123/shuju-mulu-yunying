#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R1 S0 域级档 独立断言脚本（不复用构建脚本中间量，全部从源与产物重新计算）

输出：审计/R1/R1_自证件_断言输出.md
断言：A1 表数零丢失零重复 / A2 四清单交叉一致 / A3 语境词条带出处 /
      A4 BOM 复算 / A5 源值零改写 / A6 L1L2 唯一出口 / A7 E11 只读。
"""
import collections
import csv
import datetime
import io
import os
import re
import subprocess

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
L3 = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
PROF = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_财务管理.csv")
BASE = os.path.join(ROOT, "20261107_E2E三轮测试")
BATCH = os.path.join(BASE, "输入/R1_批清单.csv")
OUT = os.path.join(BASE, "产物/R1")
AUD = os.path.join(BASE, "审计/R1")
RESULT = os.path.join(AUD, "R1_自证件_断言输出.md")


def read_csv(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def main():
    checks = []

    def add(code, name, expect, actual, ok, detail=""):
        checks.append({"code": code, "name": name, "expect": expect,
                       "actual": actual, "ok": ok, "detail": detail})

    # ---------- 源重算 ----------
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    field_rows = 0
    src = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        field_rows += 1
        key = (r[0], r[6])
        if key not in src:
            src[key] = {"cn": r[1], "src": r[5], "fields": 0, "cn_set": set()}
        src[key]["fields"] += 1
        src[key]["cn_set"].add(r[1])
    wb.close()
    src_tables = len(src)
    src_names = len({k[0] for k in src})

    batch = read_csv(BATCH)
    batch_keys = [(x["表英文名称"], x["数据库名"]) for x in batch]

    # ---------- A1 表数零丢失零重复 ----------
    dup = [k for k, v in collections.Counter(batch_keys).items() if v > 1]
    not_in_src = [k for k in batch_keys if k not in src]
    EXPECTED_N = 56
    a1 = (len(batch) == EXPECTED_N and len(set(batch_keys)) == EXPECTED_N and not dup and not not_in_src)
    add("A1", "表数零丢失零重复",
        f"批清单 {EXPECTED_N} 行；唯一（表名,库）{EXPECTED_N}；全部命中源目录",
        f"批清单 {len(batch)} 行；唯一键 {len(set(batch_keys))}；重复 {len(dup)}；源目录缺失 {len(not_in_src)}",
        a1, f"重复键={dup[:3]}；缺失={not_in_src[:3]}")

    # ---------- 产物装载 ----------
    sysrows = read_csv(os.path.join(OUT, "R1_系统清单_财务管理.csv"))
    dbrows = read_csv(os.path.join(OUT, "R1_库清单_财务管理.csv"))
    scrows = read_csv(os.path.join(OUT, "R1_主业务场景清单_财务管理.csv"))
    vocrows = read_csv(os.path.join(OUT, "R1_语境词表_财务管理.csv"))
    l1rows = read_csv(os.path.join(OUT, "R1_L1L2建议_财务管理.csv"))

    # ---------- A2 四清单交叉一致 ----------
    batch_fields = sum(int(x["字段数"]) for x in batch)
    s_sys_t = sum(int(x["表数"]) for x in sysrows)
    s_sys_f = sum(int(x["字段数"]) for x in sysrows)
    s_db_t = sum(int(x["表数"]) for x in dbrows)
    s_db_f = sum(int(x["字段数"]) for x in dbrows)
    db_names = {x["数据库名"] for x in dbrows}
    sys_ok = all(x["数据库名"] in db_names for x in sysrows)
    per_db_sys = collections.Counter()
    for x in sysrows:
        per_db_sys[x["数据库名"]] += int(x["表数"])
    per_db_ok = all(per_db_sys[x["数据库名"]] == int(x["表数"]) for x in dbrows)
    scene_union = set()
    scene_count_ok = True
    for x in scrows:
        hit = [h for h in x["命中表清单"].split("；") if h]
        scene_count_ok = scene_count_ok and len(hit) == int(x["命中表数"])
        for h in hit:
            n, d = h.rsplit("@", 1)
            scene_union.add((n, d))
    scene_ok = scene_union == set(batch_keys)
    l1_ok = (len(l1rows) == len({x["数据库名"] for x in l1rows}) == len(db_names)
             and all(x["数据库名"] in db_names for x in l1rows))
    a2 = (s_sys_t == len(batch) and s_db_t == len(batch)
          and s_sys_f == batch_fields and s_db_f == batch_fields
          and sys_ok and per_db_ok and scene_ok and scene_count_ok and l1_ok)
    add("A2", "四清单交叉一致",
        f"Σ系统表数=Σ库表数=批清单={len(batch)}；Σ字段数={batch_fields}；场景命中并集=批集；L1L2 每库一行",
        f"Σ系统 {s_sys_t} 表/{s_sys_f} 字段；Σ库 {s_db_t} 表/{s_db_f} 字段；"
        f"场景并集 {len(scene_union)} 表；场景行计数自洽={scene_count_ok}；系统→库映射={sys_ok}/{per_db_ok}；L1L2 {len(l1rows)} 库",
        a2, f"场景差集={sorted(scene_union ^ set(batch_keys))[:3]}")

    # ---------- A3 语境词条带出处 ----------
    dict_lines = {}
    with open(DICT, encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            dict_lines[i] = r["词根"].upper()
    # 批内字段与表中文名索引，用于实例回源核验
    field_idx = {}
    table_cn_idx = {}
    wb2 = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws2 = wb2["财务管理域待处理"]
    for r in ws2.iter_rows(min_row=2, values_only=True):
        if r[0] is None or (r[0], r[6]) not in set(batch_keys):
            continue
        field_idx[(r[0], r[2])] = r[3]
        table_cn_idx[(r[0], r[6])] = r[1]
    wb2.close()
    bad_voc = []
    for x in vocrows:
        src_txt = x["出处（逐条）"]
        if not src_txt:
            bad_voc.append((x["词根"], "空出处"))
            continue
        if src_txt.startswith("词根词典_财务管理.csv:第"):
            m = re.match(r"词根词典_财务管理\.csv:第(\d+)行", src_txt)
            ln = int(m.group(1)) if m else -1
            if ln not in dict_lines or dict_lines[ln] != x["词根"].upper():
                bad_voc.append((x["词根"], f"词典行号不可复核:{ln}"))
            else:
                mf = re.search(r"本批实例核实：(\S+)\.(\S+)“(.*?)”", src_txt)
                mt = re.search(r"本批实例核实：(\S+)@(\S+)“(.*?)”", src_txt)
                if mf and field_idx.get((mf.group(1), mf.group(2))) != mf.group(3):
                    bad_voc.append((x["词根"], f"词典条实例回源不符:{mf.group(0)}"))
                elif mt and table_cn_idx.get((mt.group(1), mt.group(2))) != mt.group(3):
                    bad_voc.append((x["词根"], f"词典条表实例回源不符:{mt.group(0)}"))
                elif not mf and not mt:
                    bad_voc.append((x["词根"], "词典条缺本批实例核实行"))
        elif src_txt.startswith("本批字段注释核实"):
            m = re.search(r"实例 (\S+)\.(\S+)“(.*?)”", src_txt)
            if not m:
                bad_voc.append((x["词根"], "缺字段实例"))
            elif field_idx.get((m.group(1), m.group(2))) != m.group(3):
                bad_voc.append((x["词根"], f"字段实例回源不符:{m.group(0)}"))
        elif src_txt.startswith("本批表中文名核实"):
            m = re.search(r"实例 (\S+)@(\S+)“(.*?)”", src_txt)
            if not m:
                bad_voc.append((x["词根"], "缺表实例"))
            elif table_cn_idx.get((m.group(1), m.group(2))) != m.group(3):
                bad_voc.append((x["词根"], f"表实例回源不符:{m.group(0)}"))
        else:
            bad_voc.append((x["词根"], "出处类型未识别"))
    a3 = not bad_voc
    add("A3", "语境词条带出处",
        "每条出处非空且可定位（词典行号可回查 / 注释实例逐条回源核验）",
        f"词条 {len(vocrows)} 条；不可复核 {len(bad_voc)} 条", a3, f"问题={bad_voc[:5]}")

    # ---------- A4 BOM 复算 ----------
    a4 = (field_rows == 36550 and src_tables == 585 and src_names == 377)
    add("A4", "BOM 复算",
        "源 36550 字段行 / 585 物理表 / 377 唯一表名",
        f"源 {field_rows} 字段行 / {src_tables} 物理表 / {src_names} 唯一表名", a4)

    # ---------- A5 源值零改写 ----------
    prof = {(x["表英文名称"], x["数据库名"]): x
            for x in read_csv(PROF)}
    bad5 = []
    for x in batch:
        k = (x["表英文名称"], x["数据库名"])
        if x["表中文名称"] not in src[k]["cn_set"]:
            bad5.append((k, "表中文名"))
        if x["数据源名称"] != src[k]["src"]:
            bad5.append((k, "数据源名称"))
        if x["所属系统"] != prof[k]["所属系统"]:
            bad5.append((k, "所属系统"))
    for x in dbrows:
        srcs = {src[k]["src"] for k in src if k[1] == x["数据库名"]}
        got = set(x["数据源名称"].split("；"))
        if not got <= srcs:
            bad5.append((x["数据库名"], "库清单数据源"))
    a5 = not bad5
    add("A5", "源值零改写",
        "表中文名/数据源名称/所属系统逐行等于源或已 PASS 画像原值",
        f"核查 {len(batch)} 表 + {len(dbrows)} 库；不符 {len(bad5)} 项", a5, f"问题={bad5[:5]}")

    # ---------- A6 L1L2 唯一出口 ----------
    l1_dups = [k for k, v in collections.Counter(x["数据库名"] for x in l1rows).items() if v > 1]
    a6 = (not l1_dups and all(x["建议L1"] for x in l1rows)
          and all("K05" in x["来源"] for x in l1rows))
    add("A6", "L1/L2 唯一出口",
        "每库恰好一行；建议L1 非空；来源声明 K05 沿用",
        f"{len(l1rows)} 行；重复库 {len(l1_dups)}；L1 空 {sum(1 for x in l1rows if not x['建议L1'])}",
        a6, f"重复={l1_dups}")

    # ---------- A7 E11 只读 ----------
    def git_clean(commit, path):
        p = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", commit, "--", path],
                           capture_output=True)
        return p.returncode == 0
    c1 = git_clean("6ab0e78", "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
    c2 = git_clean("8882119", "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
    a7 = c1 and c2
    add("A7", "E11 只读（已 PASS 产物零改动）",
        "环节3-4 画像 @6ab0e78、环节5 L3 @8882119 均无漂移",
        f"画像零漂移={c1}；L3 零漂移={c2}", a7)

    # ---------- A8 append-only（原 50 行零改动） ----------
    old = subprocess.run(["git", "-C", ROOT, "show",
                          "df812ad:20261107_E2E三轮测试/输入/R1_批清单.csv"],
                         capture_output=True, text=True)
    old_rows = list(csv.reader(io.StringIO(old.stdout)))[1:]
    new_rows = list(csv.reader(open(BATCH, encoding="utf-8-sig")))[1:]
    append_rows = [r for r in new_rows if r[8] == "分层补样（校准）"]
    a8 = (len(old_rows) == 50 and len(new_rows) == len(old_rows) + 6
          and new_rows[:50] == old_rows and len(append_rows) == 6)
    add("A8", "append-only（原 50 行零改动）",
        "df812ad 版批清单 50 行逐行等于现文件前 50 行；新增 6 行且纳入方式=分层补样（校准）",
        f"旧 50 行；新 {len(new_rows)} 行；前 50 行逐行一致={new_rows[:50] == old_rows}；补样行 {len(append_rows)}",
        a8)

    # ---------- A9 补样来源可核（序号/表实例/费用凭证/T1T4） ----------
    l3rows = read_csv(L3)
    by_no = {x["序号"]: x for x in l3rows}
    expect_ch = {"30": "T1挂靠既有对象", "20": "T4疑似沿用既有L3",
                 "105": "T4疑似沿用既有L3", "165": "T4疑似沿用既有L3"}
    bad9 = []
    for r in append_rows:
        no = r[9]
        row = by_no.get(no)
        inst = f"{r[1]}@{r[2]}"
        if not row:
            bad9.append((r[1], r[2], f"序号{no}不存在"))
        elif inst not in row["物理表（表名@库）"]:
            bad9.append((r[1], r[2], "实例不在该序号行"))
        elif "费用凭证" not in (row["匹配结论L3对象"] or ""):
            bad9.append((r[1], r[2], "结论非费用凭证"))
        elif row["匹配通道"] != expect_ch.get(no):
            bad9.append((r[1], r[2], f"通道不符:{row['匹配通道']}"))
    a9 = (len(append_rows) == 6 and not bad9
          and len({(r[1], r[2]) for r in append_rows}) == 6)
    add("A9", "补样来源可核（序号/实例/结论/通道）",
        "6 行均命中对应环节5序号行、结论=费用凭证、通道=派发指定值（30→T1；20/105/165→T4）",
        f"补样 {len(append_rows)} 行；不符 {len(bad9)}", a9, f"问题={bad9[:5]}")

    all_pass = all(x["ok"] for x in checks)

    # ---------- 输出自证件 ----------
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    L = []
    L.append("# R1 S0 域级档 · 自证件（断言输出）")
    L.append("")
    L.append(f"- 生成时间：{now}")
    L.append("- 规则版本：K16@49db911")
    L.append("- 输入基线：财务管理域_全量输入.xlsx @4884c9b；批清单源 环节5_L3匹配_财务管理.csv @8882119")
    L.append("- 性质：独立复算（不引用构建脚本中间量）")
    L.append("")
    L.append(f"## 总判定：{'PASS ✅' if all_pass else 'FAIL ❌'}（{sum(1 for x in checks if x['ok'])}/{len(checks)}）")
    L.append("")
    L.append("| # | 断言 | 期望 | 实测 | 结论 |")
    L.append("|---|---|---|---|---|")
    for x in checks:
        L.append(f"| {x['code']} | {x['name']} | {x['expect']} | {x['actual']} | {'PASS' if x['ok'] else 'FAIL'} |")
    L.append("")
    L.append("## BOM 复算命令（独立复跑）")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("# ① 源字段行/物理表/唯一表名")
    L.append("python3 -c \"import openpyxl;wb=openpyxl.load_workbook('20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx',read_only=True);ws=wb['财务管理域待处理'];rs=[r for r in ws.iter_rows(min_row=2,values_only=True) if r[0] is not None];print('字段行',len(rs),'物理表',len({(r[0],r[6]) for r in rs}),'唯一表名',len({r[0] for r in rs}))\"")
    L.append("# ② 批清单表数/唯一键/字段数")
    L.append("python3 -c \"import csv;b=list(csv.DictReader(open('20261107_E2E三轮测试/输入/R1_批清单.csv',encoding='utf-8-sig')));print('批表数',len(b),'唯一键',len({(x['表英文名称'],x['数据库名']) for x in b}),'字段数',sum(int(x['字段数']) for x in b))\"")
    L.append("# ③ 四清单与 L1/L2 行数")
    L.append("python3 -c \"import csv,glob;[print(p,len(list(csv.DictReader(open(p,encoding='utf-8-sig'))))) for p in sorted(glob.glob('20261107_E2E三轮测试/产物/R1/*.csv'))]\"")
    L.append("```")
    L.append("")
    L.append("## 实测复算输出")
    L.append("")
    L.append("```text")
    L.append(f"① 字段行 {field_rows} / 物理表 {src_tables} / 唯一表名 {src_names}")
    L.append(f"② 批表数 {len(batch)} / 唯一键 {len(set(batch_keys))} / 字段数 {batch_fields}")
    L.append(f"③ 系统清单 {len(sysrows)} 行 / 库清单 {len(dbrows)} 行 / 场景清单 {len(scrows)} 行 / 语境词表 {len(vocrows)} 条 / L1L2 {len(l1rows)} 行")
    L.append("```")
    L.append("")
    if not all_pass:
        L.append("## FAIL 明细")
        L.append("")
        for x in checks:
            if not x["ok"]:
                L.append(f"- {x['code']} {x['name']}：{x['detail']}")
        L.append("")

    with open(RESULT, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(f"断言总判定：{'PASS' if all_pass else 'FAIL'}")
    for x in checks:
        print(f"  {x['code']} {'PASS' if x['ok'] else 'FAIL'} | {x['name']} | {x['actual']}")
    print(f"自证件已写：{RESULT}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
