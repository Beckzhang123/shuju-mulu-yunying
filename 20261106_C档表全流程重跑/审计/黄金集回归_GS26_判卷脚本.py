#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""黄金集回归 GS-26 判卷脚本（零模型调用）。
基线：e40fc8f（C维持199表_人工拍板清单_南山版.xlsx，修订版；初版 b994352 已作废）。
判卷：回归产物 vs 黄金@基线 逐单元格 diff ＋ md5 三方一致。
用法：python3 黄金集回归_GS26_判卷脚本.py <回归产物目录>
"""
import hashlib, io, subprocess, sys
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
REV = "e40fc8f"
REL = "20261106_C档表全流程重跑/产物/C维持199表_人工拍板清单_南山版.xlsx"
NAME = "C维持199表_人工拍板清单_南山版.xlsx"

def grid(data):
    wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True)
    ws = wb.active
    return [["" if v is None else str(v) for v in r] for r in ws.iter_rows(values_only=True)]

def main(rundir):
    g = subprocess.run(["git", "-C", ROOT, "show", f"{REV}:{REL}"],
                       capture_output=True, check=True).stdout
    r = open(f"{rundir}/{NAME}", "rb").read()
    wt = open(f"{ROOT}/{REL}", "rb").read()
    mg, mr, mw = (hashlib.md5(x).hexdigest() for x in (g, r, wt))
    G, R = grid(g), grid(r)
    diffs = []
    for i in range(max(len(G), len(R))):
        a = G[i] if i < len(G) else []
        b = R[i] if i < len(R) else []
        for j in range(max(len(a), len(b))):
            x = a[j] if j < len(a) else "<<MISSING>>"
            y = b[j] if j < len(b) else "<<MISSING>>"
            if x != y:
                diffs.append(f"R{i+1}C{j+1}: gold={x!r} reg={y!r}")
    print(f"md5 黄金@e40fc8f ={mg}")
    print(f"md5 回归产物    ={mr}")
    print(f"md5 工作树存档  ={mw}")
    print(f"md5 三方一致={mg == mr == mw}")
    print(f"行数 gold={len(G)} reg={len(R)}")
    print(f"逐格 diff={len(diffs)}/{sum(len(x) for x in G)} cells")
    for x in diffs[:50]:
        print("  ", x)
    ok = (mg == mr == mw) and not diffs
    print(f"=== GS-26 判定：{'PASS' if ok else 'FAIL'} ===")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
