# -*- coding: utf-8 -*-
"""GS-17 判卷：回归产物 vs 黄金标准产物@1b5823e 逐格 diff（零模型调用）"""
import hashlib
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace/20261104_零售表挂接测试"
GOLD = f"{ROOT}/产物/环节7_L4归并报告_零售.xlsx"
NEW = f"{ROOT}/审计/黄金集回归_GS17_回归产物_环节7_L4归并报告_零售.xlsx"


def md5(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


wg = openpyxl.load_workbook(GOLD)
wn = openpyxl.load_workbook(NEW)

print(f"golden md5={md5(GOLD)}  sheets={len(wg.sheetnames)}")
print(f"reg    md5={md5(NEW)}  sheets={len(wn.sheetnames)}")

diff_cells = 0
total_cells = 0
cell_detail = []
sheet_rows = {}

if wg.sheetnames != wn.sheetnames:
    print("!! sheet 名称/顺序不一致")
    print("  golden:", wg.sheetnames)
    print("  reg   :", wn.sheetnames)
    sys.exit(2)

for name in wg.sheetnames:
    gs, ns = wg[name], wn[name]
    gr, gc = gs.max_row, gs.max_column
    nr, nc = ns.max_row, ns.max_column
    sheet_rows[name] = (gr, gc)
    if (gr, gc) != (nr, nc):
        print(f"!! [{name}] 尺寸不一致 golden={gr}x{gc} reg={nr}x{nc}")
        diff_cells += abs(gr - nr) * max(gc, nc) + abs(gc - nc) * max(gr, nr)
    mr, mc = max(gr, nr), max(gc, nc)
    for r in range(1, mr + 1):
        for c in range(1, mc + 1):
            total_cells += 1
            gv = gs.cell(r, c).value
            nv = ns.cell(r, c).value
            if gv != nv:
                diff_cells += 1
                cell_detail.append((name, r, c, gv, nv))

print("\n各 sheet 尺寸（golden=reg）：")
for n, d in sheet_rows.items():
    print(f"  {n}: {d[0]}行×{d[1]}列")
print(f"\n总格数={total_cells} 差异格数={diff_cells} 差异率={diff_cells / total_cells:.4%}")

if cell_detail:
    print("\n差异明细（sheet/行/列/黄金值/回归值）：")
    for name, r, c, gv, nv in cell_detail[:200]:
        print(f"  [{name}] R{r}C{c} golden={gv!r} reg={nv!r}")
    if len(cell_detail) > 200:
        print(f"  ... 共 {len(cell_detail)} 处，仅列前 200")
    sys.exit(1)

print("\n== 逐格 diff = 0：回归产物与黄金标准产物单元格完全一致 ==")

# 样式面抽检：合并单元格集合一致性
merge_diff = 0
for name in wg.sheetnames:
    gm = {str(x) for x in wg[name].merged_cells.ranges}
    nm = {str(x) for x in wn[name].merged_cells.ranges}
    if gm != nm:
        merge_diff += len(gm ^ nm)
        print(f"!! [{name}] 合并单元格差异 {len(gm ^ nm)} 处：golden={sorted(gm)} reg={sorted(nm)}")
print(f"合并单元格差异={merge_diff}")
sys.exit(0 if merge_diff == 0 else 1)
