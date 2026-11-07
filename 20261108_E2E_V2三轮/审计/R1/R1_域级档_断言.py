#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1 S0 域级档 独立断言脚本（不复用构建脚本中间量，全部从源与产物重新计算）

输出：20261108_E2E_V2三轮/审计/R1/R1_自证件_断言输出.md
断言：A1 表数零丢失零重复 / A2 四清单交叉一致 / A3 语境词条带出处 / A4 BOM 复算 /
      A5 源值零改写 / A6 L1L2 唯一出口 / A7 E11 只读 / A8 批清单输入基线零漂移 /
      A9 期望对比报告三桶 / A10 黄金集冒烟 GS-06 / A11 上下文预算线 / A12 产物集合契约
"""
import collections
import csv
import datetime
import hashlib
import os
import re
import subprocess

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
L3 = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
PROF = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_财务管理.csv")
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
BATCH = os.path.join(TASK, "输入/R1_批清单.csv")
OUT = os.path.join(TASK, "产物/R1")
AUD = os.path.join(TASK, "审计/R1")
V1 = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")
RESULT = os.path.join(AUD, "R1_自证件_断言输出.md")

EXPECTED_N = 56
EXPECTED_FIELDS = 5896
EXPECTED_BOM = (36550, 585, 377)
BATCH_MD5 = "c5d9c7c5"
V1_COMMIT = "292c2bc"
SMOKE_MD5 = "39e3d829fa795ec20b4979270518e700"
TOKEN_BUDGET_LINE = 1200  # 改进12 首采预算线（token/表，超线告警）
FIXED_OVERHEAD = 3000     # 议题/评论/工具输出往返固定开销（token 估算）


def read_csv(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig")))


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def token_est(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    cjk = len(re.findall(r"[一-鿿]", t))
    other = len(t) - cjk
    return cjk / 1.5 + other / 4, cjk, other


def md5_8(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:8]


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
    src_field_chars = 0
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
    a1 = (len(batch) == EXPECTED_N and len(set(batch_keys)) == EXPECTED_N
          and not dup and not not_in_src)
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
    enum_ok = set(per_db_sys) == db_names  # 枚举闭合：系统清单库集合=库清单库集合
    a2 = (s_sys_t == len(batch) and s_db_t == len(batch)
          and s_sys_f == batch_fields and s_db_f == batch_fields
          and sys_ok and per_db_ok and scene_ok and scene_count_ok and l1_ok and enum_ok)
    add("A2", "四清单交叉一致（枚举/行数/引用完整）",
        f"Σ系统表数=Σ库表数=批清单={len(batch)}；Σ字段数={batch_fields}；场景命中并集=批集；L1L2 每库一行；库集合闭合",
        f"Σ系统 {s_sys_t} 表/{s_sys_f} 字段；Σ库 {s_db_t} 表/{s_db_f} 字段；"
        f"场景并集 {len(scene_union)} 表；场景行计数自洽={scene_count_ok}；系统→库映射={sys_ok}/{per_db_ok}；"
        f"L1L2 {len(l1rows)} 库；枚举闭合={enum_ok}",
        a2, f"场景差集={sorted(scene_union ^ set(batch_keys))[:3]}")

    # ---------- A3 语境词条带出处 ----------
    dict_lines = {}
    with open(DICT, encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            dict_lines[i] = r["词根"].upper()
    field_idx = {}
    table_cn_idx = {}
    wb2 = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws2 = wb2["财务管理域待处理"]
    batch_set = set(batch_keys)
    for r in ws2.iter_rows(min_row=2, values_only=True):
        if r[0] is None or (r[0], r[6]) not in batch_set:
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
    a3 = not bad_voc and all(x["词根"] and x["中文义"] for x in vocrows)
    add("A3", "语境词条带出处",
        "每条出处非空且可定位（词典行号可回查 / 注释实例逐条回源核验）",
        f"词条 {len(vocrows)} 条；不可复核 {len(bad_voc)} 条", a3, f"问题={bad_voc[:5]}")

    # ---------- A4 BOM 复算 ----------
    a4 = (field_rows, src_tables, src_names) == EXPECTED_BOM
    add("A4", "BOM 复算",
        "源 36550 字段行 / 585 物理表 / 377 唯一表名",
        f"源 {field_rows} 字段行 / {src_tables} 物理表 / {src_names} 唯一表名", a4)

    # ---------- A5 源值零改写 ----------
    prof = {(x["表英文名称"], x["数据库名"]): x for x in read_csv(PROF)}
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
        ok_src = set(x["数据源名称"].split("；"))
        if not ok_src:
            bad5.append((x["数据库名"], "库清单数据源空"))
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
    a7_items = {
        "源输入@4884c9b": git_clean("4884c9b", "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx"),
        "画像@6ab0e78": git_clean("6ab0e78", "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv"),
        "L3@8882119": git_clean("8882119", "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv"),
        "词根词典@49db911": git_clean("49db911", "04_知识/词根词典/词根词典_财务管理.csv"),
    }
    for f in sorted(os.listdir(V1)):
        if f.startswith(("R1_系统", "R1_库", "R1_主业务", "R1_语境", "R1_L1L2", "R1_域级档")):
            a7_items[f"V1 {f}"] = git_clean(V1_COMMIT, f"20261107_E2E三轮测试/产物/R1/{f}")
    a7 = all(a7_items.values())
    add("A7", "E11 只读（已 PASS/V1 产物零改动）",
        "源输入、画像、L3、词根词典与 V1 S0 六件均无漂移",
        "；".join(f"{k}={v}" for k, v in a7_items.items()), a7)

    # ---------- A8 批清单输入基线零漂移 ----------
    a8_diff = git_clean("c6d34cb", "20261108_E2E_V2三轮/输入/R1_批清单.csv")
    a8_md5 = md5_8(BATCH) == BATCH_MD5
    a8 = a8_diff and a8_md5
    add("A8", "批清单输入基线零漂移",
        f"R1_批清单.csv @c6d34cb 无 diff；md5 前8={BATCH_MD5}",
        f"零漂移={a8_diff}；实测 md5 前8={md5_8(BATCH)}", a8)

    # ---------- A9 期望对比报告三桶 ----------
    cmp_rows = read_csv(os.path.join(OUT, "R1_期望对比报告_财务管理.csv"))
    body = [x for x in cmp_rows if x["序号"] != "合计"]
    total_row = [x for x in cmp_rows if x["序号"] == "合计"]
    a9 = (len(body) == 6
          and all(x["桶判定"] in ("一致", "规则演进", "FAIL") for x in body)
          and sum(int(x["FAIL数"]) for x in body) == 0
          and bool(total_row) and total_row[0]["桶判定"] != "FAIL"
          and sum(int(x["总单元数"]) for x in body) == int(total_row[0]["总单元数"]))
    add("A9", "期望对比报告三桶",
        "6 件同名产物全覆盖；桶∈{一致,规则演进,FAIL}；FAIL 合计=0；合计行与明细行总和一致",
        f"明细 {len(body)} 件；FAIL 合计 {sum(int(x['FAIL数']) for x in body)}；"
        f"桶分布=" + "、".join(f"{k} {v}" for k, v in collections.Counter(x['桶判定'] for x in body).most_common()), a9)

    # ---------- A10 黄金集冒烟 GS-06 ----------
    smoke_prod = os.path.join(AUD, "R1_黄金集冒烟_GS-06_产物.csv")
    smoke_rec = os.path.join(AUD, "R1_黄金集冒烟_GS-06_记录.md")
    a10 = (os.path.exists(smoke_prod) and os.path.exists(smoke_rec)
           and hashlib.md5(open(smoke_prod, "rb").read()).hexdigest() == SMOKE_MD5)
    add("A10", "黄金集冒烟（GS-06 零售/3-4 画像，快档）",
        f"复跑产物存在且 md5={SMOKE_MD5}（与已 PASS 零售产物逐字节一致）；冒烟记录在册",
        f"产物存在={os.path.exists(smoke_prod)}；记录存在={os.path.exists(smoke_rec)}；"
        f"md5 前8={md5_8(smoke_prod) if os.path.exists(smoke_prod) else 'NA'}", a10)

    # ---------- A11 上下文预算线 ----------
    declared_inputs = [
        "20261108_E2E_V2三轮/审计/派发草稿_R1S0_首单.md",
        "05_技能底稿/通用执行纪律.md",
        "04_知识/体系架构图/V3.2_升级条款.md",
        "20261108_E2E_V2三轮/输入/R1_批清单.csv",
    ]
    skill_path = os.path.join(
        "/home/knodo/multica_workspaces/belle-catal-7741f1d115a2/mul-111-cb3e14a5c8c2/workdir",
        ".claude/skills/table-profile/SKILL.md")
    in_tok = 0.0
    breakdown = []
    for rel in declared_inputs:
        p = os.path.join(ROOT, rel)
        t, cjk, oth = token_est(p)
        in_tok += t
        breakdown.append((rel, t))
    if os.path.exists(skill_path):
        t, cjk, oth = token_est(skill_path)
        in_tok += t
        breakdown.append(("skills/table-profile/SKILL.md", t))
    v1_tok = 0.0
    for f in sorted(os.listdir(V1)):
        if f.startswith(("R1_系统", "R1_库", "R1_主业务", "R1_语境", "R1_L1L2", "R1_域级档")):
            t, _, _ = token_est(os.path.join(V1, f))
            v1_tok += t
    out_tok = 0.0
    for f in sorted(os.listdir(OUT)):
        t, _, _ = token_est(os.path.join(OUT, f))
        out_tok += t
    total_tok = in_tok + v1_tok + out_tok + FIXED_OVERHEAD
    per_table = total_tok / EXPECTED_N
    a11 = per_table <= TOKEN_BUDGET_LINE
    add("A11", "上下文预算线（改进12 首采）",
        f"token/表 ≤ {TOKEN_BUDGET_LINE}（首采临时线，超线告警）",
        f"站上下文估算 {total_tok:.0f} token / {EXPECTED_N} 表 = {per_table:.0f} token/表",
        a11,
        "；".join(f"{k} {v:.0f}" for k, v in breakdown)
        + f"；V1 对照件 {v1_tok:.0f}；V2 产物 {out_tok:.0f}；固定开销 {FIXED_OVERHEAD}")

    # ---------- A12 产物集合契约 ----------
    need = {
        "R1_域级档_财务管理.md", "R1_库清单_财务管理.csv", "R1_系统清单_财务管理.csv",
        "R1_语境词表_财务管理.csv", "R1_L1L2建议_财务管理.csv",
        "R1_主业务场景清单_财务管理.csv", "R1_期望对比报告_财务管理.csv",
    }
    have = set(os.listdir(OUT))
    missing = need - have
    extra = have - need
    a12 = not missing and not extra
    add("A12", "产物集合契约（V3.2：S0 标准产物＋对比报告）",
        "产物/R1 恰为 6 件 S0 标准产物 + 1 件期望对比报告，无缺无余",
        f"实有 {len(have)} 件；缺 {len(missing)}；余 {len(extra)}", a12,
        f"缺={sorted(missing)}；余={sorted(extra)}")

    all_pass = all(x["ok"] for x in checks)

    # ---------- 输出自证件 ----------
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    L = []
    L.append("# E2E-V2 R1 S0 域级档 · 自证件（断言输出）")
    L.append("")
    L.append(f"- 生成时间：{now}")
    L.append("- 规则版本：K16@49db911")
    L.append(f"- 输入基线：R1_批清单.csv @c6d34cb（md5=c5d9c7c5）；域原始输入件 @4884c9b")
    L.append("- 只读对照基线（E11）：环节3-4 画像 @6ab0e78；环节5 L3 @8882119；V1 S0 六件 @292c2bc")
    L.append("- 性质：独立复算（不引用构建脚本中间量）")
    L.append("")
    L.append(f"## 总判定：{'PASS ✅' if all_pass else 'FAIL ❌'}（{sum(1 for x in checks if x['ok'])}/{len(checks)}）")
    L.append("")
    L.append("| # | 断言 | 期望 | 实测 | 结论 |")
    L.append("|---|---|---|---|---|")
    for x in checks:
        L.append(f"| {x['code']} | {x['name']} | {x['expect']} | {x['actual']} | {'PASS' if x['ok'] else 'FAIL'} |")
    L.append("")
    L.append("## 上下文预算线（改进12 口径首采）")
    L.append("")
    L.append("口径：token_est = CJK字符数/1.5 + ASCII字符数/4；站上下文 = 声明输入件 ＋ V1 对照件（只读载入）"
             "＋ 本批产物（生成与自证）＋ 固定开销（议题/评论/工具输出往返 3,000 token）。")
    L.append(f"数据处理等价量不计入上下文（由脚本执行，不进入模型上下文）。")
    L.append("")
    L.append("| 项 | token 估算 |")
    L.append("|---|---|")
    for k, v in breakdown:
        L.append(f"| 输入：{k} | {v:.0f} |")
    L.append(f"| 输入：V1 S0 六件（只读对照） | {v1_tok:.0f} |")
    L.append(f"| 输出：V2 产物 {len(os.listdir(OUT))} 件 | {out_tok:.0f} |")
    L.append(f"| 固定开销（议题/评论/工具往返） | {FIXED_OVERHEAD} |")
    L.append(f"| **合计** | **{total_tok:.0f}** |")
    L.append(f"| **单位成本（÷{EXPECTED_N} 表）** | **{per_table:.0f} token/表** |")
    L.append(f"| 预算线（首采临时线） | {TOKEN_BUDGET_LINE} token/表 |")
    L.append(f"| 判定 | {'未超线 ✅' if a11 else '超线 ⚠️'} |")
    L.append("")
    L.append("## 断言明细说明")
    L.append("")
    for x in checks:
        if x["detail"]:
            L.append(f"- {x['code']} {x['name']}：{x['detail']}")
    L.append("")
    L.append("## BOM 复算命令（独立复跑）")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("# ① 源字段行/物理表/唯一表名")
    L.append("python3 -c \"import openpyxl;wb=openpyxl.load_workbook('20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx',read_only=True);ws=wb['财务管理域待处理'];rs=[r for r in ws.iter_rows(min_row=2,values_only=True) if r[0] is not None];print('字段行',len(rs),'物理表',len({(r[0],r[6]) for r in rs}),'唯一表名',len({r[0] for r in rs}))\"")
    L.append("# ② 批清单表数/唯一键/字段数/md5")
    L.append("python3 -c \"import csv,hashlib;b=list(csv.DictReader(open('20261108_E2E_V2三轮/输入/R1_批清单.csv',encoding='utf-8-sig')));print('批表数',len(b),'唯一键',len({(x['表英文名称'],x['数据库名']) for x in b}),'字段数',sum(int(x['字段数']) for x in b),'md5',hashlib.md5(open('20261108_E2E_V2三轮/输入/R1_批清单.csv','rb').read()).hexdigest()[:8])\"")
    L.append("# ③ 产物行数")
    L.append("python3 -c \"import csv,glob;[print(p,len(list(csv.DictReader(open(p,encoding='utf-8-sig'))))) for p in sorted(glob.glob('20261108_E2E_V2三轮/产物/R1/*.csv'))]\"")
    L.append("```")
    L.append("")
    L.append("## 实测复算输出")
    L.append("")
    L.append("```text")
    L.append(f"① 字段行 {field_rows} / 物理表 {src_tables} / 唯一表名 {src_names}")
    L.append(f"② 批表数 {len(batch)} / 唯一键 {len(set(batch_keys))} / 字段数 {batch_fields} / md5 {md5_8(BATCH)}")
    L.append(f"③ 系统清单 {len(sysrows)} 行 / 库清单 {len(dbrows)} 行 / 场景清单 {len(scrows)} 行 / 语境词表 {len(vocrows)} 条 / L1L2 {len(l1rows)} 行 / 对比报告 {len(cmp_rows)} 行")
    L.append("```")
    L.append("")
    if not all_pass:
        L.append("## FAIL 明细")
        L.append("")
        for x in checks:
            if not x["ok"]:
                L.append(f"- {x['code']} {x['name']}：{x['detail']}（实测：{x['actual']}）")
        L.append("")

    with open(RESULT, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(f"断言总判定：{'PASS' if all_pass else 'FAIL'}")
    for x in checks:
        print(f"  {x['code']} {'PASS' if x['ok'] else 'FAIL'} | {x['name']} | {x['actual']}")
    print(f"上下文预算：{total_tok:.0f} token / {EXPECTED_N} 表 = {per_table:.0f} token/表")
    print(f"自证件已写：{RESULT}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
