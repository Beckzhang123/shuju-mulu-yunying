#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""黄金集回归 GS-24 判卷脚本（零模型调用）。
基线：77c3e97（QC 复检 PASS，路径已按《路径迁移映射.csv》换算为 20261104_零售表挂接测试/产物/）。
判卷：回归产物 vs 黄金@基线逐单元格 diff ＋ zip 载荷同一性（解释字节 md5 差的来源）。
用法：python3 黄金集回归_GS24_判卷脚本.py <回归产物目录>
"""
import hashlib, io, subprocess, sys, zipfile
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
REV = "77c3e97"
ITEMS = [
    ("环节7_L4归并报告_零售.xlsx", "02_产物/环节7_L4归并报告_零售.xlsx"),
    ("环节8_挂接方案_零售.xlsx", "02_产物/环节8_挂接方案_零售.xlsx"),
]

def gold(path):
    return subprocess.run(["git", "-C", ROOT, "show", f"{REV}:{path}"],
                          capture_output=True, check=True).stdout

def grid(data):
    wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True)
    d = {}
    for ws in wb.worksheets:
        d[ws.title] = [["" if v is None else str(v) for v in r]
                       for r in ws.iter_rows(values_only=True)]
    return d

def cell_diff(a, b):
    A, B = grid(a), grid(b)
    out = []
    if list(A) != list(B):
        out.append(f"SHEET集合/顺序不同 gold={list(A)} reg={list(B)}")
    total = 0
    for s in A:
        if s not in B:
            continue
        ra, rb = A[s], B[s]
        if len(ra) != len(rb):
            out.append(f"{s} 行数不同 gold={len(ra)} reg={len(rb)}")
        for i in range(max(len(ra), len(rb))):
            va = ra[i] if i < len(ra) else ()
            vb = rb[i] if i < len(rb) else ()
            for j in range(max(len(va), len(vb))):
                total += 1
                x = va[j] if j < len(va) else "<<MISSING>>"
                y = vb[j] if j < len(vb) else "<<MISSING>>"
                if x != y:
                    out.append(f"{s}!R{i+1}C{j+1}: gold={x!r} reg={y!r}")
    return out, total

def payload_same(a, b):
    za, zb = zipfile.ZipFile(io.BytesIO(a)), zipfile.ZipFile(io.BytesIO(b))
    if za.namelist() != zb.namelist():
        return False, ["zip 条目集合不同"]
    diffs = [n for n in za.namelist() if za.read(n) != zb.read(n)]
    return not [d for d in diffs if d != "docProps/core.xml"], diffs

def main(rundir):
    bad = 0
    for name, gpath in ITEMS:
        g = gold(gpath)
        r = open(f"{rundir}/{name}", "rb").read()
        d, total = cell_diff(g, r)
        same_payload, diffs = payload_same(g, r)
        print(f"[{name}]")
        print(f"  md5 gold={hashlib.md5(g).hexdigest()}")
        print(f"  md5 reg ={hashlib.md5(r).hexdigest()}")
        print(f"  逐格 diff={len(d)}/{total} cells")
        print(f"  zip载荷仅时间戳差异={same_payload} (content-diff entries={diffs})")
        for x in d[:50]:
            print("   ", x)
        bad += len(d)
    print(f"=== GS-24 判定：{'PASS' if bad == 0 else 'FAIL'}（差异格={bad}）===")
    return 0 if bad == 0 else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
