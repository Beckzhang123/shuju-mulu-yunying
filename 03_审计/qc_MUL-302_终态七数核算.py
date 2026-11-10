#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-302 终态七数核算（qc-auditor）——可移植版，禁硬编码路径。
用法：python3 qc_MUL-302_终态七数核算.py [commit]
  默认 commit=e1fae9d；所有输入一律 git show <commit>:<path> 直读 blob，
  不读工作树（工作树与 commit 可能不一致，见 R-U17）。
输出：与脚本同目录的 抽检记录_MUL-302_S8_终态七数.csv
依赖：openpyxl（读 xlsx）
"""
import csv, io, os, re, sys, subprocess, collections
import openpyxl

# 仓库根 = 本脚本所在目录的上一级（03_审计/ → repo）
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = sys.argv[1] if len(sys.argv) > 1 else "e1fae9d"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "抽检记录_MUL-302_S8_终态七数.csv")
TASK = "20261110_第2.6批_跨域挂载"
P_L3 = f"{TASK}/产物/L3变更申请_第2.6批.xlsx"
P_L45 = f"{TASK}/产物/L4L5变更申请_第2.6批_卷1.xlsx"
P_ZH = f"{TASK}/产物/暂缓清单_S8_第2.6批.csv"
P_S4 = f"{TASK}/产物/S4_L3判定.csv"


def blob(path):
    r = subprocess.run(["git", "show", f"{C}:{path}"], cwd=REPO,
                       capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"[die] git show 取不到 {C}:{path}\n{r.stderr.decode()}")
    return r.stdout


def xrows(path, sheet):
    wb = openpyxl.load_workbook(io.BytesIO(blob(path)))
    ws = wb[sheet]
    return [r for r in ws.iter_rows(min_row=2, values_only=True)
            if any(v not in (None, "") for v in r)]


def rdcsv(path):
    return list(csv.DictReader(io.StringIO(blob(path).decode("utf-8-sig"))))


# ---------- 键集 ----------
s4 = list(csv.DictReader(io.StringIO(blob(P_S4).decode("utf-8-sig"))))  # 同样走 blob
ALL = {(r["数据库名"], r["表英文名称"]) for r in s4}

dbof = collections.defaultdict(set)
for r in s4:
    dbof[r["表英文名称"]].add(r["数据库名"])

l3 = xrows(P_L3, "L3变更申请明细")
v45 = xrows(P_L45, "变更申请明细")
zh = rdcsv(P_ZH)
KC = [k for k in zh[0] if k.startswith("暂缓原因分类")][0]
COL = [k for k in zh[0] if k.startswith("表英文名称")][0]
Z = {(r["数据库名"], r[COL]) for r in zh}

# L3 面：定义列 + 理由列里出现的 库.表（限定 S5 434 范围内）
F = set()
for r in l3:
    for col in (4, 8):
        for m in re.findall(r"([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)", r[col] or ""):
            if m in ALL:
                F.add(m)

# L4L5 面：L4 行的 H 列（承载表）按库展开
H = set()
for r in v45:
    if r[1] == "L4新增":
        for t in [x.strip() for x in str(r[7] or "").split("；")]:
            if t:
                for db in dbof.get(t, {"?"}):
                    H.add((db, t))
U = F | H

c = collections.Counter(r[KC] for r in zh)
n_rn37 = sum(v for k, v in c.items() if "挂靠面未定" in k)
n_fam = sum(v for k, v in c.items() if "随族出批" in k)
n_adj69 = sum(v for k, v in c.items() if "ADJ-69" in k)

checks = [
    ("进模板表数", len(U), 38, "db.table 键·并集(30∪33−交25)"),
    ("暂缓行数", len(Z), 401, "实例行·全量"),
    ("面∩暂缓", len(U & Z), 5, "DEFER334 恒入·设计非缺陷"),
    ("闭合式 (|U|−|U∩Z|)+|Z|", len(U) - len(U & Z) + len(Z), 434, "面账闭合"),
    ("直接并集 |U∪Z|", len(U | Z), 434, "独立第二算法"),
    ("434 全量基准", len(ALL), 434, "S5 全量"),
    ("挂靠面未定", n_rn37, 28, "26+2 EHR族"),
    ("随族出批", n_fam, 17, "B案新桶"),
    ("ADJ-69 未决", n_adj69, 16, "真未决·保留"),
    ("暂缓10桶合计", sum(c.values()), 401, "零未归类"),
]

rows, ok = [], True
for name, got, exp, cal in checks:
    v = "PASS" if got == exp else "FAIL"
    ok &= (got == exp)
    rows.append(dict(检查项=name, 实测值=got, 应然值=exp, 结论=v, 口径=cal))

with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["检查项", "实测值", "应然值", "结论", "口径"])
    w.writeheader(); w.writerows(rows)

print(f"[commit] {C}")
print(f"[面] |F|={len(F)} |H|={len(H)} |F∩H|={len(F & H)} |U|={len(U)} |Z|={len(Z)}")
print(f"[链路] (38−5)+401={len(U)-len(U&Z)+len(Z)}  |U∪Z|={len(U|Z)}  全量={len(ALL)}")
print(f"[53 出现在当前面] {53 in (len(F), len(H), len(U), len(U|Z))}")
for r in rows:
    print(f"  [{r['结论']}] {r['检查项']:26s} {r['实测值']:>4} / {r['应然值']}")
print(f"\n全部通过: {ok}   → 已写 {OUT}")
sys.exit(0 if ok else 1)
