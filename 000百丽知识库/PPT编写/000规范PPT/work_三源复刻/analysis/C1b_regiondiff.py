# -*- coding: utf-8 -*-
"""C1b 评审辅助：源vs复刻 渲染图分块差异定位（只读）
用法: python3 analysis/C1b_regiondiff.py 31 [网格数(默认6x4)]
输出: 按差异率排序的块（含pt坐标，画布960x540），供 replica_verification.defects 精修定位
"""
import sys, os, json
import numpy as np
from PIL import Image

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RD = f"{W}/renders/源1全"

def find(pair_prefix_list, tag):
    for f in sorted(os.listdir(RD)):
        if f.startswith(pair_prefix_list) and f"_{tag}-" in f:
            return f"{RD}/{f}"
    return None

n = int(sys.argv[1]); gx = int(sys.argv[2]) if len(sys.argv) > 2 else 6
gy = int(sys.argv[3]) if len(sys.argv) > 3 else 4
src = find(f"p{n:02d}", "源"); rep = find(f"p{n:02d}", "刻")
a = np.asarray(Image.open(src).convert("L"), dtype=np.int16)
b = np.asarray(Image.open(rep).convert("L"), dtype=np.int16)
H, Wd = a.shape
rows = []
for iy in range(gy):
    for ix in range(gx):
        ys, ye = int(iy*H/gy), int((iy+1)*H/gy)
        xs, xe = int(ix*Wd/gx), int((ix+1)*Wd/gx)
        d = np.abs(a[ys:ye, xs:xe] - b[ys:ye, xs:xe])
        frac = float((d > 24).mean())
        rows.append((frac, ix, iy, xs, ys, xe, ye))
rows.sort(reverse=True)
sc_x, sc_y = 960.0/Wd, 540.0/H
print(f"page p{n} src={os.path.basename(src)} rep={os.path.basename(rep)} grid={gx}x{gy}")
for frac, ix, iy, xs, ys, xe, ye in rows[:10]:
    print(f"  blk({ix},{iy}) diff={frac*100:.1f}% px[{xs}:{xe},{ys}:{ye}] pt[{xs*sc_x:.0f},{ys*sc_y:.0f} ~ {xe*sc_x:.0f},{ye*sc_y:.0f}]")
