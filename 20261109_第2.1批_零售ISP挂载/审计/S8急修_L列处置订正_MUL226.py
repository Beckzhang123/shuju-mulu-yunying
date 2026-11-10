#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S8急修 L列处置订正（MUL-226 二轮·S8-06 B案·回炉后处理「最后一步」）

执行顺序（catalog-lead 2026-11-10 派单硬约束）：
  ① R-N12 回炉重出（MUL-224 线，d9e6f8a→47f0ccd/dd7520c 形态，自 _回炉前原卷 重出三卷）
  ② 本步：仅对回炉版三卷的 4 格 L 列做处置标签订正。
禁改回炉脚本：回炉重跑会从 _回炉前原卷 重出整卷盖掉本步；本步幂等，每次回炉重出后重跑即可（重跑零变更）。

订正内容（卷1 L140/L170/L493、卷2 L398，变更原因说明句尾）：
  「处置：合规直填。」
  →「处置：清洗后在册（源串内嵌换行致前后重复，清洗取单值「品牌名称」∈在册 L5，非整串原样引用）。」

判分叉结论（lead 派单§2 要求，已在 修复记录_MUL-226_品牌名称4行.csv 二轮行留证）：
  这 4 行是「清洗后才撞上在册」——S5 源 `字段中名` 原文含内嵌换行（'品牌名称\\n品牌名称'，
  blob@a6ae84c 第120/150/570/1072行实测仍脏，台账 S8-01 OPEN），经清洗（换行折叠＋偶数对半
  相同取前半）后才等于在册名「品牌名称」；非「真在册引用」。
  故不得用「在册整串原样」标签，本标签也不入 A12 禁用字符豁免集
  （豁免集＝{填入名 | 处置=="在册整串原样"}）；4 名实测无禁用字符，I 列继续受 A5 全量检查。

基线：commit a6ae84c（卷md5 f678a926/5b6064fc/e9a7c166）。
幂等自证：改前全簿逐格快照（三卷全部 sheet），改后 diff 必须==恰订正格且全在 L 列；
已订正态重跑＝零变更零写入。
"""
import openpyxl
import sys
from pathlib import Path

BATCH = Path(__file__).resolve().parent.parent
PROD = BATCH / "产物"
OLD = "处置：合规直填。"
NEW = "处置：清洗后在册（源串内嵌换行致前后重复，清洗取单值「品牌名称」∈在册 L5，非整串原样引用）。"
TARGETS = {"L4L5变更申请_第2.1批_卷1.xlsx": (140, 170, 493), "L4L5变更申请_第2.1批_卷2.xlsx": (398,)}


def snap(p: Path):
    wb = openpyxl.load_workbook(p)
    out = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    out[(ws.title, c.row, c.column)] = str(c.value)
    wb.close()
    return out


def main() -> int:
    pre = {f: snap(PROD / f) for f in TARGETS}
    changed = []
    for f, rows in TARGETS.items():
        wb = openpyxl.load_workbook(PROD / f)
        ws = wb["变更申请明细"]
        for r in rows:
            v = ws.cell(row=r, column=12).value
            s = "" if v is None else str(v)
            if NEW in s and OLD not in s:
                continue  # 已订正态：幂等跳过，零写入
            if not s.endswith(OLD):
                print(f"[阻断] {f} L{r} 句尾与派单基线不符（期望尾「{OLD}」）：…{s[-46:]}")
                return 2
            ws.cell(row=r, column=12, value=s[:-len(OLD)] + NEW)
            changed.append((f, r))
        wb.save(PROD / f)
        wb.close()

    post = {f: snap(PROD / f) for f in TARGETS}
    diffs = []
    for f in TARGETS:
        a, b = pre[f], post[f]
        for k in set(a) | set(b):
            if a.get(k) != b.get(k):
                diffs.append((f, k[0], k[1], k[2]))
    expect = {(f, "变更申请明细", r, 12) for f, rows in TARGETS.items() for r in rows}
    bad = [d for d in diffs if d not in expect]
    print(f"[订正] 本次写入 {len(changed)} 格：{changed}")
    print(f"[diff] 全簿变化 {len(diffs)} 格，越界 {len(bad)} 格")
    for x in bad:
        print("  [越界]", x)
    if bad:
        return 2
    if changed and set((f, "变更申请明细", r, 12) for f, r in changed) != set(diffs):
        print("[阻断] diff 集合与订正格不一致")
        return 2
    print("[幂等] 已订正态重跑＝零变更退出" if not changed else "[OK] vs 改前恰 4 格、全在 L 列")
    return 0


if __name__ == "__main__":
    sys.exit(main())
