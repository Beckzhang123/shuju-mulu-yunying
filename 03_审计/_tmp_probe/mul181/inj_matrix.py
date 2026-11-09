#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-181 附加核对点 B：S0 唯一出口件「逐列空值可检出性矩阵」。
逐列把 row1 置空串，跑一次断言脚本，记录是否有 FAIL 命中。
判据：任一列注入后 FAIL=0 → 该列零空值无断言覆盖（出件面逃逸口）。
"""
import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from _common import sandbox, run, TASK

TARGETS = ["S0_L1L2建议_跨域.csv", "S0_表级L2建议_跨域.csv"]
out_rows = []

for fname in TARGETS:
    src = os.path.join(TASK, "产物", fname)
    hdr = list(csv.reader(io.StringIO(open(src, encoding="utf-8-sig").read())))[0]
    for col in hdr:
        if col == "序号":
            continue
        tag = "m_%s_%d" % (fname.split("_")[1], hdr.index(col))
        sbx = sandbox(tag)
        p = os.path.join(sbx, "产物", fname)
        rows = list(csv.reader(io.StringIO(open(p, encoding="utf-8-sig").read())))
        j = rows[0].index(col)
        old = rows[1][j]
        rows[1][j] = ""
        csv.writer(open(p, "w", encoding="utf-8", newline="")).writerows(rows)
        fails, rc = run(sbx)
        out_rows.append([fname, col, "row1", old[:40].replace("\n", " "), len(fails), rc,
                         "PASS(可检出)" if fails else "FAIL(零空值无断言覆盖)"])

dest = os.path.join(os.path.dirname(__file__), "..", "..", "..",
                    "03_审计", "逐列空值可检出性_MUL-181_f60ba65.csv")
dest = os.path.abspath(dest)
with open(dest, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["件", "列", "注入位置", "原值", "FAIL数", "exit", "判"])
    w.writerows(out_rows)

uncovered = [r for r in out_rows if r[4] == 0]
print("逐列注入总列数=%d  可检出=%d  不可检出=%d"
      % (len(out_rows), len(out_rows) - len(uncovered), len(uncovered)))
for r in uncovered:
    print("   未覆盖：%s | %s（原值 %s）" % (r[0], r[1], r[3]))
print("落盘 → %s" % dest)
