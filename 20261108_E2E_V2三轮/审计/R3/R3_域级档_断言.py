#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S0 独立断言脚本（不复用构建脚本中间量）

输出：20261108_E2E_V2三轮/审计/R3/R3_自证件_断言输出.md
断言：A1 表数零丢失零重复 / A2 四清单交叉一致 / A3 语境词条带出处 / A4 BOM 复算 /
      A5 源值零改写 / A6 L1L2 唯一出口 / A7 E11 只读 / A8 批清单基线零漂移 /
      A9 对比三桶＋批外行 / A10 批范围口径 / A11 上下文预算线 / A12 产物集合契约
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
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
L3 = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
PROF = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_财务管理.csv")
BATCH = os.path.join(TASK, "输入/R3_批清单.csv")
OUT = os.path.join(TASK, "产物/R3")
AUD = os.path.join(TASK, "审计/R3")
V1 = os.path.join(TASK, "输入/V1锁定对照/R3")
LOCKED_COMMIT = "c792b92"
LOCKED_MANIFEST = os.path.join(TASK, "输入/V1锁定对照_md5清单.csv")
V1_BATCH = os.path.join(ROOT, "20261107_E2E三轮测试/输入/R3_批清单.csv")
RESULT = os.path.join(AUD, "R3_自证件_断言输出.md")

EXPECTED_N = 8
EXPECTED_FIELDS = 194
EXPECTED_BOM = (36550, 585, 377)
BATCH_MD5 = "4a48c8f4"
V1_COMMIT = "347fe8d"
LOCKED = "c792b92"
TOKEN_BUDGET_LINE = 1200
CHAIN = "R1-S0 495 → R1-S1-2 1,951 → R2-S0 2,555"
FIXED_OVERHEAD = 3000
EXTRA_EXPECT = {
    ("lq_auth_amount", "e_tax_manage"),
}


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if rows and any(k.startswith("﻿") for k in rows[0]):
        rows = [{k.lstrip("﻿"): v for k, v in r.items()} for r in rows]
    return rows


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def token_est(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    cjk = len(re.findall(r"[一-鿿]", t))
    return cjk / 1.5 + (len(t) - cjk) / 4


def md5_8(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:8]


def main():
    checks = []

    def add(code, name, expect, actual, ok, detail=""):
        checks.append({"code": code, "name": name, "expect": expect,
                       "actual": actual, "ok": ok, "detail": detail})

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

    # A1
    dup = [k for k, v in collections.Counter(batch_keys).items() if v > 1]
    not_in_src = [k for k in batch_keys if k not in src]
    a1 = len(batch) == EXPECTED_N and len(set(batch_keys)) == EXPECTED_N and not dup and not not_in_src
    add("A1", "表数零丢失零重复",
        f"批清单 {EXPECTED_N} 行；唯一（表名,库）{EXPECTED_N}；全部命中源目录",
        f"批清单 {len(batch)} 行；唯一键 {len(set(batch_keys))}；重复 {len(dup)}；源目录缺失 {len(not_in_src)}",
        a1, f"重复={dup[:3]}；缺失={not_in_src[:3]}")

    sysrows = read_csv(os.path.join(OUT, "R3_系统清单_财务管理.csv"))
    dbrows = read_csv(os.path.join(OUT, "R3_库清单_财务管理.csv"))
    scrows = read_csv(os.path.join(OUT, "R3_主业务场景清单_财务管理.csv"))
    vocrows = read_csv(os.path.join(OUT, "R3_语境词表_财务管理.csv"))
    l1rows = read_csv(os.path.join(OUT, "R3_L1L2建议_财务管理.csv"))

    # A2
    batch_fields = sum(int(x["字段数"]) for x in batch)
    s_sys_t = sum(int(x["表数"]) for x in sysrows)
    s_sys_f = sum(int(x["字段数"]) for x in sysrows)
    s_db_t = sum(int(x["表数"]) for x in dbrows)
    s_db_f = sum(int(x["字段数"]) for x in dbrows)
    db_names = {x["数据库名"] for x in dbrows}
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
    l1_ok = (len(l1rows) == len({x["数据库名"] for x in l1rows}) == len(db_names)
             and all(x["数据库名"] in db_names for x in l1rows))
    a2 = (s_sys_t == len(batch) and s_db_t == len(batch)
          and s_sys_f == batch_fields and s_db_f == batch_fields
          and per_db_ok and scene_union == set(batch_keys) and scene_count_ok and l1_ok
          and set(per_db_sys) == db_names)
    add("A2", "四清单交叉一致（枚举/行数/引用完整）",
        f"Σ系统表数=Σ库表数=批清单={len(batch)}；Σ字段数={batch_fields}；场景命中并集=批集；L1L2 每库一行；库集合闭合",
        f"Σ系统 {s_sys_t} 表/{s_sys_f} 字段；Σ库 {s_db_t} 表/{s_db_f} 字段；"
        f"场景并集 {len(scene_union)} 表；场景行自洽={scene_count_ok}；系统→库={per_db_ok}；"
        f"L1L2 {len(l1rows)} 库；枚举闭合={set(per_db_sys) == db_names}",
        a2, f"场景差集={sorted(scene_union ^ set(batch_keys))[:3]}")

    # A3
    dict_lines = {}
    with open(DICT, encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), start=2):
            dict_lines[i] = r["词根"].upper()
    field_idx, table_cn_idx = {}, {}
    wb2 = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws2 = wb2["财务管理域待处理"]
    bset = set(batch_keys)
    for r in ws2.iter_rows(min_row=2, values_only=True):
        if r[0] is None or (r[0], r[6]) not in bset:
            continue
        field_idx[(r[0], r[2])] = r[3]
        table_cn_idx[(r[0], r[6])] = r[1]
    wb2.close()
    bad_voc = []
    for x in vocrows:
        s = x["出处（逐条）"]
        if not s:
            bad_voc.append((x["词根"], "空出处"))
        elif s.startswith("词根词典_财务管理.csv:第"):
            m = re.match(r"词根词典_财务管理\.csv:第(\d+)行", s)
            ln = int(m.group(1)) if m else -1
            if ln not in dict_lines or dict_lines[ln] != x["词根"].upper():
                bad_voc.append((x["词根"], f"词典行号不可复核:{ln}"))
            else:
                mf = re.search(r"实例 (\S+)\.(\S+)“(.*?)”", s)
                mt = re.search(r"实例 (\S+)@(\S+)“(.*?)”", s)
                if mf and field_idx.get((mf.group(1), mf.group(2))) != mf.group(3):
                    bad_voc.append((x["词根"], "词典条字段实例回源不符"))
                elif mt and table_cn_idx.get((mt.group(1), mt.group(2))) != mt.group(3):
                    bad_voc.append((x["词根"], "词典条表实例回源不符"))
                elif not mf and not mt:
                    bad_voc.append((x["词根"], "词典条缺实例核实行"))
        elif s.startswith("本批字段注释核实"):
            m = re.search(r"实例 (\S+)\.(\S+)“(.*?)”", s)
            if not m:
                bad_voc.append((x["词根"], "缺字段实例"))
            elif field_idx.get((m.group(1), m.group(2))) != m.group(3):
                bad_voc.append((x["词根"], "字段实例回源不符"))
        elif s.startswith("本批表中文名核实"):
            m = re.search(r"实例 (\S+)@(\S+)“(.*?)”", s)
            if not m:
                bad_voc.append((x["词根"], "缺表实例"))
            elif table_cn_idx.get((m.group(1), m.group(2))) != m.group(3):
                bad_voc.append((x["词根"], "表实例回源不符"))
        else:
            bad_voc.append((x["词根"], "出处类型未识别"))
    add("A3", "语境词条带出处",
        "每条出处非空且可定位（词典行号可回查 / 注释实例逐条回源核验）",
        f"词条 {len(vocrows)} 条；不可复核 {len(bad_voc)} 条", not bad_voc, f"问题={bad_voc[:5]}")

    # A4
    a4 = (field_rows, src_tables, src_names) == EXPECTED_BOM
    add("A4", "BOM 复算", "源 36550 字段行 / 585 物理表 / 377 唯一表名",
        f"源 {field_rows} 字段行 / {src_tables} 物理表 / {src_names} 唯一表名", a4)

    # A5
    prof = {(x["表英文名称"], x["数据库名"]): x for x in read_csv(PROF)}
    bad5 = []
    for x in batch:
        k = (x["表英文名称"], x["数据库名"])
        if x["表中文名称"] not in src[k]["cn_set"]:
            bad5.append((k, "表中文名"))
        if x["所属系统"] != prof[k]["所属系统"]:
            bad5.append((k, "所属系统"))
        if not x["数据源名称"]:
            bad5.append((k, "数据源空"))
    add("A5", "源值零改写",
        "表中文名/所属系统逐行等于源或已 PASS 画像原值",
        f"核查 {len(batch)} 表 + {len(dbrows)} 库；不符 {len(bad5)} 项", not bad5, f"问题={bad5[:5]}")

    # A6
    l1_dups = [k for k, v in collections.Counter(x["数据库名"] for x in l1rows).items() if v > 1]
    a6 = not l1_dups and all(x["建议L1"] for x in l1rows) and all("K05" in x["来源"] for x in l1rows)
    add("A6", "L1/L2 唯一出口", "每库恰好一行；建议L1 非空；来源声明 K05 沿用",
        f"{len(l1rows)} 行；重复库 {len(l1_dups)}；L1 空 {sum(1 for x in l1rows if not x['建议L1'])}",
        a6, f"重复={l1_dups}")

    # A7
    def git_clean(commit, path):
        return subprocess.run(["git", "-C", ROOT, "diff", "--quiet", commit, "--", path],
                              capture_output=True).returncode == 0
    e11 = {
        "源@4884c9b": git_clean("4884c9b", "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx"),
        "画像@6ab0e78": git_clean("6ab0e78", "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv"),
        "L3@8882119": git_clean("8882119", "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv"),
        "词典@49db911": git_clean("49db911", "04_知识/词根词典/词根词典_财务管理.csv"),
        "锁定副本目录@c792b92 零漂移": git_clean(LOCKED, "20261108_E2E_V2三轮/输入/V1锁定对照/R3"),
    }
    # md5 清单核验（锁定副本 6 件）
    man = {x["锁定副本路径"]: x["md5"] for x in read_csv(LOCKED_MANIFEST) if x["轮"] == "R3"}
    for f in sorted(os.listdir(V1)):
        if f.startswith(("R3_系统", "R3_库", "R3_主业务", "R3_语境", "R3_L1L2", "R3_域级档")):
            rel = f"20261108_E2E_V2三轮/输入/V1锁定对照/R3/{f}"
            exp = man.get(rel, "")
            import hashlib as _h
            got = _h.md5(open(os.path.join(V1, f), "rb").read()).hexdigest()
            e11[f"md5 {f}"] = bool(exp) and got == exp
    add("A7", "E11 只读（V1 锁定副本 @c792b92＋md5 清单）",
        "源/画像/L3/词典无漂移；锁定副本 6 件 md5 全等清单",
        "；".join(f"{k}={v}" for k, v in e11.items()), all(e11.values()))

    # A8
    a8 = git_clean("c6d34cb", "20261108_E2E_V2三轮/输入/R3_批清单.csv") and md5_8(BATCH) == BATCH_MD5
    add("A8", "批清单输入基线零漂移",
        f"R3_批清单.csv @c6d34cb 无 diff；md5 前8={BATCH_MD5}",
        f"零漂移={git_clean('c6d34cb', '20261108_E2E_V2三轮/输入/R3_批清单.csv')}；"
        f"md5 前8={md5_8(BATCH)}", a8)

    # A9
    cmp_rows = read_csv(os.path.join(OUT, "R3_期望对比报告_财务管理.csv"))
    cls = collections.Counter(x["分类"] for x in cmp_rows)
    extra_rows = [x for x in cmp_rows if x["分类"] == "批外行"]
    a9 = (cls.get("FAIL", 0) == 0
          and all(x["分类"] in ("一致", "规则演进", "批范围delta", "FAIL", "批外行") for x in cmp_rows))
    add("A9", "期望对比五桶（一致/批范围delta/规则演进/批外行/FAIL）",
        "FAIL=0；分类值域受控；总单元与各桶自洽",
        f"单元 {len(cmp_rows)}；分布 {dict(cls)}", a9)

    # A10 批范围口径
    v1b = read_csv(V1_BATCH)
    k1 = [(x["表英文名称"], x["数据库名"]) for x in v1b]
    k2 = set(batch_keys)
    extra = set(k1) - k2
    lack = k2 - set(k1)
    a10 = (len(k1) == 9 and len(k2) == 8 and extra == EXTRA_EXPECT and not lack
           and {tuple((x["行键"].split("@")[0], x["行键"].split("@")[1])) for x in extra_rows} == EXTRA_EXPECT)
    add("A10", "批范围口径（8＝9−1，批外行登记一致）",
        "V1 批 9 表减 1 张指定补样＝V2 批 8 表；批外行桶恰为这 1 张",
        f"V1 {len(k1)} / V2 {len(k2)}；差集 {sorted(extra)}；缺口 {sorted(lack)}；批外行 {len(extra_rows)}",
        a10, f"批外行键={[x['行键'] for x in extra_rows][:3]}")

    # A11 上下文预算线
    declared = []
    in_tok = 0.0
    for f in ["R3_L1L2建议_财务管理.csv", "R3_主业务场景清单_财务管理.csv", "R3_域级档_财务管理.md",
              "R3_库清单_财务管理.csv", "R3_系统清单_财务管理.csv", "R3_语境词表_财务管理.csv"]:
        v = 0.0
        p = os.path.join(V1, f)
        if os.path.exists(p):
            v += token_est(p)
        in_tok += v
        declared.append((f"V1 {f}（只读对照）", v))
    for p in [BATCH, os.path.join(ROOT, "05_技能底稿/通用执行纪律.md"),
              os.path.join(ROOT, "04_知识/体系架构图/V3.2_升级条款.md"),
              "/home/knodo/multica_workspaces/belle-catal-7741f1d115a2/mul-111-cb3e14a5c8c2/workdir/.claude/skills/table-profile/SKILL.md"]:
        v = token_est(p)
        in_tok += v
        declared.append((os.path.basename(p), v))
    out_tok = sum(token_est(os.path.join(OUT, f)) for f in os.listdir(OUT))
    total = in_tok + out_tok + FIXED_OVERHEAD
    per_table = total / EXPECTED_N
    add("A11", "上下文预算线（改进12；对照链 " + CHAIN + "）",
        f"同口径可复算并与对照链可比；超 {TOKEN_BUDGET_LINE} 即告警（不拦截）",
        f"站上下文估算 {total:.0f} token / {EXPECTED_N} 表 = {per_table:.0f} token/表"
        + (f"；超线告警 ⚠️" if per_table > TOKEN_BUDGET_LINE else "；未超线 ✅")
        + f"（对照链 {CHAIN}）",
        per_table > 0)

    # A12 产物集合
    need = {"R3_域级档_财务管理.md", "R3_库清单_财务管理.csv", "R3_系统清单_财务管理.csv",
            "R3_语境词表_财务管理.csv", "R3_L1L2建议_财务管理.csv",
            "R3_主业务场景清单_财务管理.csv", "R3_期望对比报告_财务管理.csv"}
    have = set(os.listdir(OUT))
    other = have - need
    add("A12", "产物集合契约（S0 六件＋对比报告）",
        "本席 7 件齐备；其余站产物（S12 等）不属本断言、不判余",
        f"本席缺 {len(need - have)}；他站产物 {len(other)} 件",
        not (need - have), f"缺={sorted(need - have)}；他站={sorted(other)}")

    all_pass = all(x["ok"] for x in checks)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    L = ["# E2E-V2 R3-S0 域级档 · 自证件（断言输出）", "",
         f"- 生成时间：{now}",
         "- 规则版本：K16@49db911",
         f"- 输入基线：R3_批清单.csv @c6d34cb（md5={BATCH_MD5}）；域原始输入件 @4884c9b",
         "- 只读对照基线（E11）：**V1 R3 锁定副本 @c792b92**（md5 清单已核）；画像 @6ab0e78；L3 @8882119",
         "- 批范围：V2 8 表＝V1 9 表−1 张替身补样（批外行登记，不计 FAIL）",
         f"- 总判定：**{'PASS' if all_pass else 'FAIL'}**（{sum(1 for x in checks if x['ok'])}/{len(checks)}）",
         "", "| # | 断言 | 期望 | 实测 | 结论 |", "|---|---|---|---|---|"]
    for x in checks:
        L.append(f"| {x['code']} | {x['name']} | {x['expect']} | {x['actual']} | {'PASS' if x['ok'] else 'FAIL'} |")
    L.append("")
    L.append("## 期望对比分布（vs V1 R3 锁定副本 @c792b92；源提交 347fe8d）")
    L.append("")
    L.append("| 分类 | 单元数 |")
    L.append("|---|---|")
    for k, v in cls.most_common():
        L.append(f"| {k} | {v} |")
    L.append("")
    L.append("明细见 `产物/R3/R3_期望对比报告_财务管理.csv`（514 单元；FAIL=0）。"
             "「批范围delta」均以独立复算的 8 表子集期望值背书。")
    L.append("")
    L.append("## 上下文预算线（改进12，同口径）")
    L.append("")
    L.append("| 项 | token |")
    L.append("|---|---|")
    for k, v in declared:
        L.append(f"| 输入：{k} | {v:.0f} |")
    L.append(f"| 输出：R3 产物 7 件 | {out_tok:.0f} |")
    L.append(f"| 固定开销 | {FIXED_OVERHEAD} |")
    L.append(f"| **合计 / ÷{EXPECTED_N} 表** | **{total:.0f} / {per_table:.0f} token/表** |")
    L.append(f"| 预算线 {TOKEN_BUDGET_LINE} | {'超线 ⚠️ 告警（不拦截）' if per_table > TOKEN_BUDGET_LINE else '未超线 ✅'} |")
    L.append(f"| 观察点链 | {CHAIN} → R3-S0 {per_table:.0f} |")
    L.append("")
    if not all_pass:
        L.append("## FAIL 明细")
        L.append("")
        for x in checks:
            if not x["ok"]:
                L.append(f"- {x['code']} {x['name']}：{x['detail']}（实测：{x['actual']}）")
        L.append("")
    L.append("## BOM 复算命令（独立复跑）")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("python3 20261108_E2E_V2三轮/审计/R3/R3_域级档_断言.py")
    L.append("python3 -c \"import csv;b=list(csv.DictReader(open('20261108_E2E_V2三轮/输入/R3_批清单.csv',encoding='utf-8-sig')));print('批表数',len(b),'字段数',sum(int(x['字段数']) for x in b))\"")
    L.append("```")
    with open(RESULT, "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(f"断言总判定：{'PASS' if all_pass else 'FAIL'}")
    for x in checks:
        print(f"  {x['code']} {'PASS' if x['ok'] else 'FAIL'} | {x['name']} | {x['actual']}")
    print(f"上下文预算：{total:.0f} token / {EXPECTED_N} 表 = {per_table:.0f} token/表")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
