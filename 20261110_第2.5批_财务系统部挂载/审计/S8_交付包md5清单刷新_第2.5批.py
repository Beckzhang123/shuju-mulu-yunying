#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 交付包 md5 清单刷新（MUL-286 修复轮·QC I1/I6/I7 重出实件后同步包级凭证）

R-U33（ADJ-128）包级凭证口径：md5 清单逐件**现算**回填，禁沿用旧值；只改本批 2.5 批行的值，
其余批次行**逐字节不动（含行序）**；修复轮新增卷（卷4/5）插入在既有 2.5 批卷行之后，不重排他行。
可重复执行（幂等：现算值不变则文件不变）。
"""
import csv
import hashlib
import os
import re

REPO = "/home/knodo/catalog-workspace"
DELIVER = os.path.join(REPO, "20261109_三批两模板交付_20261110")
MF = os.path.join(DELIVER, "md5清单.csv")


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def n_rows(p):
    import openpyxl
    ws = openpyxl.load_workbook(p).worksheets[0]
    return sum(1 for row in ws.iter_rows(min_row=2, values_only=True)
               if any(x not in (None, "") for x in row))


def main():
    rows = list(csv.reader(open(MF, encoding="utf-8-sig")))
    head, body = rows[0], [r for r in rows[1:] if r]
    have = {r[0] for r in body}
    # 交付目录里实有的 2.5 批卷清单（支持重分卷后卷数变化，如 5→6 卷）
    vols = sorted((f for f in os.listdir(DELIVER)
                   if re.match(r"L4L5变更申请_第2\.5批_卷\d+\.xlsx$", f)),
                  key=lambda f: int(re.search(r"卷(\d+)", f).group(1)))
    missing = [f for f in vols if f not in have]
    out = []
    ins = []
    for r in body:
        name = r[0]
        if re.match(r"L3变更申请_第2\.5批\.xlsx$", name):
            r[1], r[2] = "0", md5(os.path.join(DELIVER, name))
        elif re.match(r"L4L5变更申请_第2\.5批_卷\d+\.xlsx$", name):
            r[1], r[2] = str(n_rows(os.path.join(DELIVER, name))), md5(os.path.join(DELIVER, name))
        out.append(r)
    # 新增卷插在最后一个既有 2.5 批卷行之后（按卷序，保持 2.5 批行相邻，不动他批行）
    last = max(i for i, r in enumerate(out)
               if re.match(r"L4L5变更申请_第2\.5批_卷\d+\.xlsx$", r[0]))
    for nm in missing:
        p = os.path.join(DELIVER, nm)
        ins.append([nm, str(n_rows(p)), md5(p)])
    out = out[:last + 1] + ins + out[last + 1:]
    with open(MF, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(out)
    print(f"清单总行 {len(out)}（原 {len(body)}）；卷清单 {len(vols)}")
    for r in out:
        if "2.5" in r[0]:
            print("  ", r)


if __name__ == "__main__":
    main()
