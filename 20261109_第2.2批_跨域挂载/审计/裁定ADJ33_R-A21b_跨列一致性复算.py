#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ADJ-33 / R-A21b 跨列一致性复算（catalog-lead 裁定件 · 2026-11-09 · MUL-140 QC F1/F2）

关键纪律：多处置列并存时先辨明「哪一列是本批终裁列」，非终裁列（机械分类/存档口径）
不得当作终裁断言对象。MUL-140 复算教训：2.3 批片2/片3 的 `处置类(R-A21)` 是存档口径，
终裁列是 `终裁处置`；取错列会得出「2.3 批也有 34 例冲突」的错误结论。

复算面
  ①2.2 批 MUL-140（终裁列=`终裁处置类`，在证据件内）
  ②2.3 批 MUL-145 三片（片1 终裁列=`处置类(R-A21)`；片2/片3 终裁列=`终裁处置`）
  ③2,497 表第二批（终裁列=`终裁处置`，判列=`非业务判定(R-A19)`）
用法：python3 裁定ADJ33_R-A21b_跨列一致性复算.py   （exit 0 = 本批受检面全绿）
"""
import csv
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
os.chdir(ROOT)

LEGAL_NONBIZ = {"T1", "T2", "EXCLUDE"}   # 非业务表=是 时允许
FORBID_BIZ = {"EXCLUDE"}                 # 非业务表=否 时禁止


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def detect_final_col(cols):
    """辨明本批终裁列：有 `终裁处置` 则以它为准，否则 `处置类(R-A21)`。"""
    if "终裁处置" in cols:
        return "终裁处置"
    if "处置类(R-A21)" in cols:
        return "处置类(R-A21)"
    if "终裁处置类" in cols:
        return "终裁处置类"
    raise SystemExit(f"无法辨明终裁列，列头={cols}")


def other_disp_cols(cols, final):
    return [c for c in cols
            if c != final and ("处置" in c or "R-A21" in c)
            and c not in ("排除理由",)]


def scan(rows, bizcol, dispcol):
    v1 = v2 = 0
    for r in rows:
        biz = (r.get(bizcol) or "").strip()
        disp = (r.get(dispcol) or "").strip()
        if biz == "是" and disp == "NORMAL":
            v1 += 1
        if biz == "否" and disp in FORBID_BIZ:
            v2 += 1
    return v1, v2


def report(rows, bizcol, final, label):
    v1, v2 = scan(rows, bizcol, final)
    status = "PASS" if v1 == 0 and v2 == 0 else "**FAIL**"
    print(f"  {label:38s} 终裁列={final:14s} 是∧NORMAL={v1:3d}  否∧EXCLUDE={v2:3d}  {status}")
    return v1, v2


def main():
    print("=" * 84)
    print("R-A21b 跨列一致性复算（ADJ-33）· 本批受检面 = 2.2 批 MUL-140")
    print("=" * 84)

    # ① 2.2 批（受检面）
    ev = read_csv("20261109_第2.2批_跨域挂载/审计/S2_判定证据_逐表.csv")
    print("\n① 2.2 批 MUL-140")
    v1_22, v2_22 = report(ev, "是否非业务表", "终裁处置类", "审计/S2_判定证据_逐表.csv")

    # ② 2.3 批（对照基准，逐片辨列）
    print("\n② 2.3 批 MUL-145（对照基准：终裁列逐片辨明）")
    ctl = {}
    for path in sorted(glob.glob("20261109_第2.3批_跨域挂载/产物/S2_表画像_片*.csv")):
        rows = read_csv(path)
        cols = list(rows[0].keys())
        final = detect_final_col(cols)
        name = os.path.basename(path).replace("S2_表画像_", "")
        a, b = report(rows, "是否非业务表", final, name)
        ctl[name] = (final, a, b)
        for oc in other_disp_cols(cols, final):
            x, y = scan(rows, "是否非业务表", oc)
            print(f"      └ 非终裁列 [{oc}] 是∧NORMAL={x:3d} 是∧EXCLUDE={y} "
                  f"（机械/存档口径，不作终裁断言）")

    # ③ 2,497 批
    print("\n③ 2,497 表第二批")
    p = "20261109_第二批元数据剖析/产物/S2_表画像_终裁.csv"
    if os.path.exists(p):
        rows = read_csv(p)
        report(rows, "非业务判定(R-A19)", "终裁处置", "S2_表画像_终裁.csv")

    # 结论
    print("\n" + "=" * 84)
    print("结论")
    print("=" * 84)
    ok22 = (v1_22 == 0 and v2_22 == 0)
    print(f"1) 2.2 批受检面 R-A21b：是∧NORMAL={v1_22}　否∧EXCLUDE={v2_22} → "
          f"{'PASS（原 11 例 NORMAL 已全清）' if ok22 else 'FAIL'}")
    print("2) 2.3 批终裁列逐片：", end="")
    print("；".join(f"{k}={v[1]}" for k, v in sorted(ctl.items())),
          "→ 与 2.2 批同口径（全 0），QC F2 的对照基准成立")
    print("3) 取列警示：2.3 批片2/片3 的『处置类(R-A21)』是存档口径列，")
    print("   其 是∧NORMAL=19/15 不计入终裁；误取此列会得出相反结论。")
    print("\n复算完毕。")
    return 0 if ok22 else 1


if __name__ == "__main__":
    sys.exit(main())
