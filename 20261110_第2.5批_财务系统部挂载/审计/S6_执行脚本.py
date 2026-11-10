#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S6 两法对照视图（SP5 双签门）— MUL-286

SP5 实质：自上而下（L1→L2→L3→L4 目录树演绎）× 自下而上（物理表→画像→对象归纳）互证，
不一致即打回，禁人工调和掩盖分歧，每轮分歧点留痕。

本件只做**机械比对**（双签门断言化：机械比对归脚本，人只裁分歧带），产出：
  产物/S6_两法对照视图.csv    逐表：自上而下结论 vs 自下而上结论 vs 一致性判定 vs 分歧层级
  审计/S6_分歧带清单.csv      分歧带逐条（打回层级建议＝SP4 判定）
"""
import collections
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C

AUD = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(os.path.dirname(AUD), "产物")
P_S4 = os.path.join(PROD, "S4_L3判定.csv")
P_S5 = os.path.join(PROD, "S5_SP3终裁结果.csv")
P_L4 = os.path.join(PROD, "S5_L4归并表.csv")

OUT = os.path.join(PROD, "S6_两法对照视图.csv")
OUT_DIV = os.path.join(AUD, "S6_分歧带清单.csv")
OUT_AUD = os.path.join(AUD, "S6_自证件_快速版.csv")


def main():
    s4 = {(r["数据库名"], r["表英文名称"]): r for r in csv.DictReader(open(P_S4, encoding="utf-8-sig"))}
    s5 = {(r["数据库名"], r["表英文名称"]): r for r in csv.DictReader(open(P_S5, encoding="utf-8-sig"))}
    l4 = {x["L4逻辑实体"]: x for x in csv.DictReader(open(P_L4, encoding="utf-8-sig"))}

    rows, div = [], []
    for k, r5 in s5.items():
        r4 = s4[k]
        td, bu = r4["自上而下L3"], r4["自下而上L3"]
        # 自上而下 L4 面：本表终裁 L4 若为在册实体，则目录侧可证其归属；新建实体属自下而上派生物
        l4n = r5["终裁L4"]
        l4_state = r5["L4在册"]
        td_l4 = l4n if (l4n and l4_state == "在册") else "（目录无此实体·自下而上派生）"
        bu_l4 = l4n or "（未挂点）"
        if not td and not bu:
            cons, layer = "两法均无落点", "S0（L2 归属）/S4（L3 语义锚）"
        elif td and bu and td == bu:
            cons, layer = "一致", ""
        elif not td or not bu:
            cons, layer = "单侧无落点", ("S0（L2 归属过粗：本表语义不落该 L2）" if not bu
                                        else "S4（目录侧无属性证据，需补 L5 目录词汇）")
        else:
            cons, layer = "不一致", "S4（L3 判定分歧）"
        rows.append({
            "数据库名": k[0], "表英文名称": k[1], "表中文名称": r5["表中文名称"],
            "S2终裁处置": r5["S2终裁处置"],
            "自上而下L3": td or "（无落点）", "自下而上L3": bu or "（无落点）",
            "一致性判定": cons,
            "自上而下L4": td_l4, "自下而上L4": bu_l4,
            "L4一致性": ("一致" if (td_l4 == bu_l4) else
                        ("—（单侧）" if "（" in td_l4 else "不一致")),
            "终裁L3（S5）": r5["终裁L3"], "终裁L4（S5）": r5["终裁L4"],
            "L4在册": l4_state, "分歧层级（SP4 打回建议）": layer,
        })
        if cons != "一致":
            div.append({
                "数据库名": k[0], "表英文名称": k[1],
                "自上而下L3": td or "（无落点）", "自下而上L3": bu or "（无落点）",
                "分歧类型": cons, "打回层级（SP4）": layer,
                "处置": ("S5 已按自下而上/字段面证据终裁，分歧留痕待下轮回炉" if r5["终裁L4"]
                        else "转 S8 暂缓（无可靠落点）"),
            })

    _write(OUT, list(rows[0].keys()), rows)
    _write(OUT_DIV, list(div[0].keys()) if div else ["数据库名"], div)
    selfcheck(rows, div)


def _write(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def selfcheck(rows, div):
    A = []

    def asm(i, n, ok, note=""):
        A.append((i, n, "PASS" if ok else "FAIL", note))
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S6-A1", "375 行全覆盖", len(rows) == 375, f"{len(rows)}")
    asm("S6-A2", "逐行有一致性判定（禁空）", all(r["一致性判定"] for r in rows), "")
    asm("S6-A3", "分歧带清单 = 非一致行全集（双向相等）",
        {r["表英文名称"] for r in div} == {r["表英文名称"] for r in rows if r["一致性判定"] != "一致"},
        f"分歧 {len(div)}")
    asm("S6-A4", "反例门：存在一致行（A3 非恒真）",
        any(r["一致性判定"] == "一致" for r in rows),
        f"一致 {sum(1 for r in rows if r['一致性判定']=='一致')}")
    asm("S6-A5", "分歧行 100% 给出 SP4 打回层级",
        all(r["打回层级（SP4）"] for r in div), "")
    # 双签门结论：不一致项禁人工调和——凡不一致但已终裁的，须在 S5 留痕依据
    print("一致性:", dict(collections.Counter(r["一致性判定"] for r in rows)))
    print("分歧打回层级:", dict(collections.Counter(r["打回层级（SP4）"] for r in div)))
    with open(OUT_AUD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    print("自证件 →", OUT_AUD, "FAIL=", sum(1 for x in A if x[2] == "FAIL"))


if __name__ == "__main__":
    main()
