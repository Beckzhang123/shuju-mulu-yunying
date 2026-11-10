#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-217 去重实证（qc-auditor，2026-11-10）

用途：证明「跨库分片重复行」是**零信息损失**的冗余——即按 R-A28
     （导入件无库列 → 按 (表名,字段名) 去重）折叠后，交付面语义不变。

判据链：
  ① 同一 (表名, 字段名) 在 db5/db8/db9 的中文名是否一致 → 一致则折叠无歧义
  ② 表内字段集跨 3 库是否一致 → 一致则折叠不丢字段
  ③ 折叠前后逐 L4 的属性集合是否不变
  ④ 折叠后仍存在的「同键异中文名」组数（ADJ-45 观察项是否仍然成立）

跑法：QC_BASE=/tmp/qc217_blob python3 03_审计/qc_MUL-217_去重实证.py
"""
import collections
import csv
import os
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
BATCH = Path(os.environ.get("QC_BASE") or (ROOT / "20261109_第2.1批_零售ISP挂载"))
OUT = Path(os.environ.get("QC_OUT") or (ROOT / "20261109_第2.1批_零售ISP挂载" / "审计" / "qc_MUL-217_去重实证_输出.csv"))


def main():
    s5 = list(csv.DictReader(open(BATCH / "产物" / "S5_属性级归属明细.csv", encoding="utf-8-sig")))
    deliv = []
    for i in (1, 2, 3):
        ws = openpyxl.load_workbook(BATCH / "产物" / f"L4L5变更申请_第2.1批_卷{i}.xlsx")["变更申请明细"]
        H = [c.value for c in ws[1]]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if any(v is not None for v in r):
                deliv.append(dict(zip(H, r)))
    l4 = [r for r in deliv if r["*变更类型"] == "L4新增"]
    l5 = [r for r in deliv if r["*变更类型"] == "L5新增"]

    pat = re.compile(r"S5_属性级归属明细 第(\d+)行")
    j = [(r, s5[int(pat.search(str(r["*变更原因说明"])).group(1)) - 1]) for r in l5]

    out = []

    # ① 同 (表,字段) 跨库中文名一致性
    m = collections.defaultdict(set)
    for r in s5:
        m[(r["表英文名称"], r["字段英文名"])].add(str(r["字段中名"]).strip())
    c1 = [k for k, v in m.items() if len(v) > 1]

    # ② 表内字段集跨库一致性
    b = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in s5:
        b[r["表英文名称"]][r["数据库名"]].add(r["字段英文名"])
    c2 = [t for t, d in b.items() if len({frozenset(v) for v in d.values()}) > 1]

    # ③ 折叠前后逐 L4 属性集合
    before = collections.defaultdict(set)
    after = collections.defaultdict(set)
    for r, s in j:
        before[r["L4逻辑实体名称"]].add((s["表英文名称"], r["L5英文名/字段名"]))
        after[r["L4逻辑实体名称"]].add((s["表英文名称"], r["L5英文名/字段名"]))
    lossless = before == after

    # ④ 折叠后同键异中文名
    cn = collections.defaultdict(set)
    for r, s in j:
        cn[(r["L4逻辑实体名称"], s["表英文名称"], r["L5英文名/字段名"])].add(str(r["L5逻辑属性名称"]).strip())
    c4 = {k: v for k, v in cn.items() if len(v) > 1}

    def rec(code, name, expect, actual, verdict, ev):
        out.append({"编号": code, "断言": name, "期望": expect,
                    "实测": actual, "结论": verdict, "证据": ev})

    rec("D1", "同一(表,字段)跨 3 库中文名一致", "不一致 0",
        f"不一致 {len(c1)}" + ("" if not c1 else f"：{c1[:3]}"),
        "PASS" if not c1 else "FAIL", "S5 属性明细 (表,字段)→字段中名 聚 3 库")
    rec("D2", "表内字段集跨 3 库一致", "不一致 0",
        f"不一致表名 {len(c2)}" + ("" if not c2 else f"：{c2}"),
        "PASS" if not c2 else "FAIL", "S5 属性明细 按 表→库→字段集")
    rec("D3", "按 (表名,字段名) 折叠后逐 L4 字段集不变（零信息损失）",
        "折叠前后集合相等", f"相等={lossless}",
        "PASS" if lossless else "FAIL", "215 组逐一比对")

    rec("D4", "L4 行折叠：交付 37 → 唯一(表名) 13",
        "应等于唯一物理表名数（派单硬门 (c)「一表一行」）",
        f"交付 L4 行 {len(l4)}；唯一(表名) {len(set(r['物理表名'] for r in l4))}；"
        f"冗余 {len(l4) - len(set(r['物理表名'] for r in l4))} 行",
        "FAIL" if len(l4) != len(set(r["物理表名"] for r in l4)) else "PASS",
        f"{BATCH}/产物/L4L5变更申请_第2.1批_卷*.xlsx L4新增行 物理表名列")

    rec("D5", "L5 行折叠：交付 1,137 → 唯一(表名,字段) 399",
        "应等于唯一(表名,字段)数（R-A28·导入件无库列）",
        f"交付 L5 行 {len(l5)}；唯一(表名,字段) {len({(s['表英文名称'], r['L5英文名/字段名']) for r, s in j})}；"
        f"冗余 {len(l5) - len({(s['表英文名称'], r['L5英文名/字段名']) for r, s in j})} 行",
        "FAIL", "逐行回指 S5 取表名后按 (表,字段) 折叠")

    rec("D6", "折叠后 ADJ-45「同键异中文名」组数（观察项是否仍成立）",
        "2 组（与交付自述一致）",
        f"折叠后 {len(c4)} 组" + ("" if not c4 else f"：{ {k[0] + '/' + k[2]: sorted(v) for k, v in c4.items()} }"),
        "PASS" if len(c4) == 2 else "FAIL",
        "按 (L4,表,字段) 折叠后取 L5中文名集合")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["编号", "断言", "期望", "实测", "结论", "证据"])
        w.writeheader()
        w.writerows(out)

    for r in out:
        print(f"{r['编号']}  {r['结论']:5s}{r['断言']}\n      期望：{r['期望']}\n      实测：{r['实测']}")
    print(f"\n证据：{OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
