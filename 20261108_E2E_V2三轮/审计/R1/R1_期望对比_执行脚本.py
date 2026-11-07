#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1 · S0 期望对比报告生成（vs V1 同名产物，只读）

对照基线：20261107_E2E三轮测试/产物/R1/ @292c2bc（S0 六件，见 输入/V1对照基线路径表.csv）
E11：V1 产物只读，本脚本只读不写。
三桶：一致 / 规则演进（V3.2 契约与轮次基线标签导致的声明式差异） / FAIL（不可解释差异）
"""
import csv
import difflib
import os
import re

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
V1_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")
V2_DIR = os.path.join(TASK, "产物/R1")
OUT = os.path.join(V2_DIR, "R1_期望对比报告_财务管理.csv")
V1_COMMIT = "292c2bc"

# 声明式规则演进列（仅版本/轮次标签类列；内容列不允许演进）
EVOLUTION_COLS = {"R1_语境词表_财务管理.csv": {"版本"}}

# md 行级规则演进白名单（任一命中即判规则演进；未命中→FAIL）
MD_RULE_PATTERNS = [
    r"E2E-V2",
    r"E2E 第1轮校准批",
    r"^- \*\*输入基线",
    r"^- \*\*批清单源",
    r"^- \*\*只读对照基线",
    r"^- \*\*生成日期",
    r"^- \*\*红线",
    r"^- \*\*V3\.2 契约",
    r"^## 1\. 批清单口径",
    r"^- 批清单为\*\*输入基线\*\*",
    r"^- 构成（实测）",
    r"^- 候选域：",
    r"^- 抽样规则：",
    r"^- 同族纳入：",
    r"^- \*\*分层补样",
    r"20261108_E2E_V2三轮",
    r"自证件（断言输出",
    r"期望对比报告",
    r"\| `输入/R1_批清单\.csv`",
    r"\| `产物/R1/R1_期望对比报告_财务管理\.csv`",
]
MD_RULE_RE = [re.compile(p) for p in MD_RULE_PATTERNS]

CSV_FILES = [
    "R1_系统清单_财务管理.csv",
    "R1_库清单_财务管理.csv",
    "R1_主业务场景清单_财务管理.csv",
    "R1_语境词表_财务管理.csv",
    "R1_L1L2建议_财务管理.csv",
]
MD_FILE = "R1_域级档_财务管理.md"


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def classify_md_line(line):
    return "规则演进" if any(r.search(line) for r in MD_RULE_RE) else "FAIL"


def compare_csv(name):
    h1, r1 = read_csv(os.path.join(V1_DIR, name))
    h2, r2 = read_csv(os.path.join(V2_DIR, name))
    evo_cols = EVOLUTION_COLS.get(name, set())
    total = evo = fail = same = 0
    details = []
    if h1 != h2:
        fail += 1
        details.append("表头不一致")
    n = max(len(r1), len(r2))
    for i in range(n):
        a = r1[i] if i < len(r1) else []
        b = r2[i] if i < len(r2) else []
        if len(a) != len(b):
            fail += 1
            details.append(f"行{i + 2}列数={len(a)}/{len(b)}")
            continue
        for j, col in enumerate(h2):
            total += 1
            if a[j] == b[j]:
                same += 1
            elif col in evo_cols:
                evo += 1
            else:
                fail += 1
                if len(details) < 5:
                    details.append(f"行{i + 2}列{col}:{a[j]!r}->{b[j]!r}")
    bucket = "FAIL" if fail else ("规则演进" if evo else "一致")
    basis = ("版本/轮次标签列演进：" + "、".join(sorted(evo_cols))) if evo else "—"
    return {
        "name": name, "v1": f"20261107_E2E三轮测试/产物/R1/{name}@{V1_COMMIT}",
        "v2": f"20261108_E2E_V2三轮/产物/R1/{name}",
        "method": "逐单元格（含表头）", "total": total, "same": same,
        "evo": evo, "fail": fail, "bucket": bucket, "basis": basis,
        "details": "；".join(details) if details else (
            f"{evo} 格差异全部落在声明演进列（{ '、'.join(sorted(evo_cols)) }）" if evo else "无差异"),
    }


def compare_md():
    name = MD_FILE
    l1 = open(os.path.join(V1_DIR, name), encoding="utf-8").read().splitlines()
    l2 = open(os.path.join(V2_DIR, name), encoding="utf-8").read().splitlines()
    sm = difflib.SequenceMatcher(None, l1, l2)
    total = same = evo = fail = 0
    details = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            k = i2 - i1
            total += k
            same += k
            continue
        # 变更段逐行分类；replace 段两侧成对并入同一次判定
        pairs = max(i2 - i1, j2 - j1)
        for k in range(pairs):
            total += 1
            a = l1[i1 + k] if i1 + k < i2 else ""
            b = l2[j1 + k] if j1 + k < j2 else ""
            verdict = "规则演进"
            if classify_md_line(a) != "规则演进" and classify_md_line(b) != "规则演进":
                verdict = "FAIL"
                if len(details) < 5:
                    details.append(f"L{i1 + k + 1}:{a[:40]!r}->{b[:40]!r}")
            if verdict == "规则演进":
                evo += 1
            else:
                fail += 1
    bucket = "FAIL" if fail else ("规则演进" if evo else "一致")
    return {
        "name": name, "v1": f"20261107_E2E三轮测试/产物/R1/{name}@{V1_COMMIT}",
        "v2": f"20261108_E2E_V2三轮/产物/R1/{name}",
        "method": "逐行（difflib，段内成对）", "total": total, "same": same,
        "evo": evo, "fail": fail, "bucket": bucket,
        "basis": "V3.2 契约声明（V2 轮次基线/生成日期/对比报告入口）与批清单输入基线口径段" if evo else "—",
        "details": "；".join(details) if details else (
            f"{evo} 行差异全部命中声明演进规则（V3.2 契约/轮次基线）" if evo else "无差异"),
    }


def main():
    rows = [compare_csv(f) for f in CSV_FILES] + [compare_md()]
    out = []
    for i, r in enumerate(rows, 1):
        out.append([i, r["name"], r["v1"], r["v2"], r["method"], r["total"], r["same"],
                    r["evo"], r["fail"], r["bucket"], r["basis"], r["details"]])
    totals = [sum(r[k] for r in rows) for k in ("total", "same", "evo", "fail")]
    overall = "FAIL" if totals[3] else ("规则演进" if totals[2] else "一致")
    out.append(["合计", "S0 六件", "同上", "同上", "全部", totals[0], totals[1], totals[2],
                totals[3], overall,
                f"一致件 {sum(1 for r in rows if r['bucket'] == '一致')} / "
                f"规则演进件 {sum(1 for r in rows if r['bucket'] == '规则演进')} / "
                f"FAIL件 {sum(1 for r in rows if r['bucket'] == 'FAIL')}", "—"])
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "产物", "V1基线（只读）", "V2产物", "比较口径", "总单元数",
                    "一致数", "规则演进数", "FAIL数", "桶判定", "规则演进依据", "差异摘要"])
        w.writerows(out)
    print(f"对比报告 -> {OUT}")
    for r in rows:
        print(f"  {r['bucket']:6s} {r['name']}: 总{r['total']} 一致{r['same']} 演进{r['evo']} FAIL{r['fail']}")
    print(f"  合计: 总{totals[0]} 一致{totals[1]} 演进{totals[2]} FAIL{totals[3]} -> {overall}")
    return 0 if totals[3] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
