#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S8 终检执行：按卷切对账键集子集（G3）＋S9 按卷实跑。

G3（catalog-lead 03:15）：分卷后每卷只跑自己的 --l4l5，A6 必须拿**该卷键集子集**，
否则全量源集对单卷 → 每卷报缺行全红。本脚本机械投影，不产生新语义：
  卷视图 = S8_对账视图_S7.csv 中「该卷实际含有的物理表」标 L4行，其余保持原判；
  卷L5源 = S8_L5对账源.csv 中该卷实际交付的 (实体,字段) 对；
S9 判据零改动，只换输入子集。幂等。
"""
import csv
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl

BATCH = Path(__file__).resolve().parent.parent
AUD = BATCH / "审计"
FIN = AUD / "S8_终检"
PROD = BATCH / "产物"
ROOT = BATCH.parent
S9 = ROOT / "03_审计" / "S9_两模板结构断言.py"

L3 = PROD / "L3变更申请_第2.2批.xlsx"
# lead 04:20 裁定：L5 回退 758 行实例口径 → 恢复 **2 卷**（卷1=499 恰满、卷2=322）
VOLS = [PROD / "L4L5变更申请_第2.2批_卷1.xlsx", PROD / "L4L5变更申请_第2.2批_卷2.xlsx"]
# 闸门锚定：S9 用 **HEAD 已提交版**（20883ac·MUL-207 定稿；工作树 M 态含未定稿 A5B/A5C，
# lead 明示「QC 不按未定稿断言判」→ 终检证据只认已提交断言）
S9 = None  # 占位，main() 内解析


def vol_l4_tables(vpath: Path) -> set:
    wb = openpyxl.load_workbook(vpath, read_only=True)
    ws = wb[wb.sheetnames[0]]
    hdr = [str(c).strip() if c else "" for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    it = {h.lstrip("*").strip(): i for i, h in enumerate(hdr)}
    tabs = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        t = str(row[it["变更类型"]] or "").strip() if "变更类型" in it else ""
        if t == "L4新增":
            tabs.add(str(row[it["物理表名"]]).strip())
    wb.close()
    return tabs


def vol_l5_pairs(vpath: Path) -> set:
    wb = openpyxl.load_workbook(vpath, read_only=True)
    ws = wb[wb.sheetnames[0]]
    hdr = [str(c).strip() if c else "" for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
    it = {h.lstrip("*").strip(): i for i, h in enumerate(hdr)}
    pairs = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        t = str(row[it["变更类型"]] or "").strip() if "变更类型" in it else ""
        if t == "L5新增":
            pairs.add((str(row[it["L4逻辑实体名称"]]).strip(), str(row[it["L5英文名/字段名"]]).strip()))
    wb.close()
    return pairs


def main() -> int:
    global S9
    FIN.mkdir(exist_ok=True)
    _head = subprocess.run(["git", "rev-parse", "HEAD:03_审计/S9_两模板结构断言.py"],
                           cwd=ROOT, capture_output=True, text=True).stdout.strip()[:12]
    S9 = FIN / f"S9_已提交版@{_head}.py"
    if not S9.exists():
        blob = subprocess.run(["git", "show", f"HEAD:03_审计/S9_两模板结构断言.py"],
                              cwd=ROOT, capture_output=True, check=True).stdout
        S9.write_bytes(blob)
    full_view = list(csv.DictReader(open(AUD / "S8_对账视图_S7.csv", encoding="utf-8-sig")))
    codes = []
    for vi, vp in enumerate(VOLS, 1):
        l4t = vol_l4_tables(vp)
        with open(FIN / f"卷{vi}_对账视图.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["序号", "表英文名称", "存量状态", "处置依据"])
            for r in full_view:
                st = r["存量状态"]
                if st == "L4行" and r["表英文名称"] not in l4t:
                    st = "他卷已交"
                w.writerow([r["序号"], r["表英文名称"], st, r["处置依据"]])
        # L5 对账源＝管线切片直出（实例口径），键成员法弃用（04:4x 假缺行教训）
        shutil.copy(AUD / f"S8_L5对账源_卷{vi}.csv", FIN / f"卷{vi}_L5对账源.csv")
        cmd = [sys.executable, str(S9),
               "--l3", str(L3), "--l4l5", str(vp),
               "--register", str(ROOT / "04_知识" / "平台四目录" / "业务目录.xlsx"),
               "--s7", str(FIN / f"卷{vi}_对账视图.csv"),
               "--s7-table-col", "表英文名称", "--s7-status-col", "存量状态",
               "--s7-status-values", "L4行",
               "--s5", str(FIN / f"卷{vi}_L5对账源.csv"),
               "--s5-field-col", "字段英文名", "--s5-status-col", "归属判定",
               "--s5-status-values", "新建", "--s5-role", "业务属性",
               "--suspend", str(AUD / "S8_SUS适配.csv"),
               "--csv-out", str(FIN / f"卷{vi}_断言.csv"),
               "--md-out", str(FIN / f"卷{vi}_报告.md")]
        p = subprocess.run(cmd, capture_output=True, text=True)
        codes.append(p.returncode)
        print(f"--- 卷{vi} exit={p.returncode}（单卷＝明细留痕，R-N9/ADJ-46：不作验收依据）")
        tail = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
        print("\n".join(tail[-4:]))

    # ---- 合并验收跑（R-N9/ADJ-46@a6f9148：分卷交付的 A6 必须合并全卷对账；
    #      单卷结果无论 PASS/FAIL 都不得作验收依据）----
    mcmd = [sys.executable, str(S9),
            "--l3", str(L3),
            *sum([["--l4l5", str(v)] for v in VOLS], []),
            "--register", str(ROOT / "04_知识" / "平台四目录" / "业务目录.xlsx"),
            "--s7", str(AUD / "S8_对账视图_S7.csv"),
            "--s7-table-col", "表英文名称", "--s7-status-col", "存量状态",
            "--s7-status-values", "L4行",
            "--s5", str(AUD / "S8_L5对账源.csv"),
            "--s5-field-col", "字段英文名", "--s5-status-col", "归属判定",
            "--s5-status-values", "新建", "--s5-role", "业务属性",
            "--suspend", str(AUD / "S8_SUS适配.csv"),
            "--csv-out", str(FIN / "卷合并_断言.csv"),
            "--md-out", str(FIN / "卷合并_报告.md")]
    p = subprocess.run(mcmd, capture_output=True, text=True)
    codes.append(p.returncode)
    print(f"--- 卷合并（验收依据·R-N9） exit={p.returncode}")
    tail = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()]
    print("\n".join(tail[-6:]))
    return 0 if all(c == 0 for c in codes) else 1


if __name__ == "__main__":
    sys.exit(main())
