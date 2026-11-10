# -*- coding: utf-8 -*-
"""MUL-220 急修：L4L5 三卷 *序号 列改为各卷自 1 起连续。

*序号 是模板内序号，不是全局编号。卷1 已是 1..499 不动；
卷2 500..998 → 1..499；卷3 999..1174 → 1..176。
只动 变更申请明细 A 列，其余 11 列逐格不变；幂等（重跑零变更）。
"""
import csv
import hashlib
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
PROD = ROOT / "产物"
VOLS = {"卷2": (500, 998), "卷3": (999, 1174)}  # 卷1 期望 1..499，校验不改
FILES = {v: PROD / f"L4L5变更申请_第2.1批_{v}.xlsx" for v in ["卷1", "卷2", "卷3"]}
REC = ROOT / "审计" / "修复记录_MUL-220_三卷序号各卷自1起.csv"


def md5(p):
    return hashlib.md5(p.read_bytes()).hexdigest()


def snapshot(ws):
    return {
        (r, c): ws.cell(r, c).value
        for r in range(1, ws.max_row + 1)
        for c in range(1, ws.max_column + 1)
    }


def main():
    rows = []  # 修复记录：卷,工作表,单元格,字段,前值,后值,字段证据
    for vol, path in FILES.items():
        wb = openpyxl.load_workbook(path)
        ws = wb["变更申请明细"]
        before = snapshot(ws)
        hdr = ws.cell(1, 1).value
        assert hdr == "*序号", f"{vol} A1 表头={hdr!r} 非 *序号，中止"
        n_data = ws.max_row - 1
        changed = 0
        for r in range(2, ws.max_row + 1):
            want = r - 1  # 各卷自 1 起连续
            cell = ws.cell(r, 1)
            old = cell.value
            if old != want:
                cell.value = want
                changed += 1
                rows.append([
                    vol, "变更申请明细", cell.coordinate, "*序号",
                    old, want,
                    f"模板内序号须各卷自1起连续1..{n_data}（S9 B4）；"
                    f"证据：{vol} 改前 A 列区间 {before[2,1]}..{before[ws.max_row,1]}",
                ])
        # 其余格零改动自证：改后逐格比对
        after_expect = dict(before)
        for r in range(2, ws.max_row + 1):
            after_expect[(r, 1)] = r - 1
        if changed:
            wb.save(path)
        wb2 = openpyxl.load_workbook(path)
        ws2 = wb2["变更申请明细"]
        after = snapshot(ws2)
        diff = {
            k for k in set(after_expect) | set(after)
            if after_expect.get(k) != after.get(k)
        }
        bad = [k for k in diff if k[1] != 1]
        a_vals = [ws2.cell(r, 1).value for r in range(2, ws2.max_row + 1)]
        ok_a = a_vals == list(range(1, len(a_vals) + 1))
        print(f"{vol}: 数据行={n_data} 改格={changed} 复读差异格={len(diff)} "
              f"非A列差异={len(bad)} A列1..N连续={ok_a} md5={md5(path)}")
        if bad or not ok_a:
            sys.exit(f"FAIL: {vol} 存在越界改动或 A 列不连续")
        assert all(isinstance(v, int) for v in a_vals), f"{vol} A 列出现非整数"
    if rows:
        REC.parent.mkdir(exist_ok=True)
        with open(REC, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["卷", "工作表", "单元格", "字段", "前值", "后值", "字段证据"])
            w.writerows(rows)
        print(f"修复记录: {REC} 共 {len(rows)} 条")
    else:
        print("幂等：零变更，修复记录不重写")


if __name__ == "__main__":
    main()
