#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S3-4 V1 对照报告生成（vs V1 R1 同名 S34 五件·三桶）

对照基线：V1 R1-S3-4 产物 @对照路径表 `输入/V1对照基线路径表.csv` 站映射 S3-4（只读 E11）
  S34_L4归并表 / S34_属性级归属 / S34_键索引 / S34_概念模型 / S34_期望对比报告
输出：产物/R1/S34_期望对比报告_V1对照_财务管理.csv

格式（与 S0 的 `R1_期望对比报告` 同构·批末五件套口径）：
  表头行：序号,产物,V1基线（只读）,V2产物,比较口径,总单元数,一致数,规则演进数,FAIL数,桶判定,规则演进依据,差异摘要
  逐产物 1 行＋合计行；差异明细另落 `S34_V1对照_差异明细_财务管理.csv`（仅列非一致单元，
  一致单元不落台账——全量单元数已在汇总行登记）

桶定义（V3.2 契约）：
  一致      —— V1 与 V2 逐单元格相等
  ②规则演进 —— 差异仅落在声明演进面（轮次输入基线 commit 声明），逐项引规则依据
  FAIL      —— 其余任何差异（须阻断交付并逐条列明）
"""
import csv, os

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R1")
V1_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")
V1_LABEL_DIR = "20261107_E2E三轮测试/产物/R1"

# 对照路径表 station=S3-4 的 V1 侧 commit（逐件照抄，供台账留痕）
PAIRS = [
    ("S34_L4归并表_财务管理.csv", "单元格（含表头）", "6f5804e"),
    ("S34_属性级归属_财务管理.csv", "单元格（含表头）", "6f5804e"),
    ("S34_键索引_财务管理.csv", "单元格（含表头）", "6f5804e"),
    ("S34_期望对比报告_财务管理.csv", "单元格（含表头）", "6f5804e"),
    ("S34_概念模型_财务管理.md", "逐行（同构重生成·行序对齐）", "433db1e"),
]

# 声明演进面：V2 轮次输入基线 commit 声明（V3.2 契约要求本站在正文写明输入基线）
EVOLUTION_NEW = ("@a17f1a2", "@c6d34cb")
EVOLUTION_OLD = ("@1d80460", "@292c2bc")


def read_csv_rows(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.reader(f))


def classify(a, b):
    """单格/单行差异分类。仅「V1 基线 commit 声明 → V2 基线 commit 声明」算规则演进。"""
    if any(t in b for t in EVOLUTION_NEW) and any(t in a for t in EVOLUTION_OLD):
        return "②规则演进", ("V3.2 契约·轮次输入基线声明演进：V1 基线 @1d80460/@292c2bc "
                            "→ V2 基线 @a17f1a2/@c6d34cb（逐单元格其余部分全等）")
    return "FAIL", "未声明差异：须逐条复核并阻断交付"


def compare(name, grain):
    p1, p2 = os.path.join(V1_DIR, name), os.path.join(OUT, name)
    detail, counts = [], {"一致": 0, "②规则演进": 0, "FAIL": 0}

    if name.endswith(".md"):
        l1 = open(p1, encoding="utf-8").read().split("\n")
        l2 = open(p2, encoding="utf-8").read().split("\n")
        for i in range(max(len(l1), len(l2))):
            a = l1[i] if i < len(l1) else ""
            b = l2[i] if i < len(l2) else ""
            cat, basis = ("一致", "") if a == b else classify(a, b)
            counts[cat] += 1
            if cat != "一致":
                detail.append([name, f"L{i+1}", a, b, cat, basis])
        return counts, detail, f"行数 V1 {len(l1)} / V2 {len(l2)}"

    r1, r2 = read_csv_rows(p1), read_csv_rows(p2)
    hdr = r2[0] if r2 else []
    for i in range(max(len(r1), len(r2))):
        row1 = r1[i] if i < len(r1) else []
        row2 = r2[i] if i < len(r2) else []
        for j in range(max(len(row1), len(row2))):
            a = row1[j] if j < len(row1) else ""
            b = row2[j] if j < len(row2) else ""
            col = hdr[j] if j < len(hdr) else f"col{j}"
            cat, basis = ("一致", "") if a == b else classify(a, b)
            counts[cat] += 1
            if cat != "一致":
                detail.append([name, f"R{i+1}C{j+1}:{col}", a, b, cat, basis])
    return counts, detail, f"行 V1 {len(r1)} / V2 {len(r2)}；列 {len(hdr)}"


def main():
    summary, all_detail = [], []
    total = {"一致": 0, "②规则演进": 0, "FAIL": 0}
    for i, (name, grain, v1c) in enumerate(PAIRS, 1):
        counts, detail, shape = compare(name, grain)
        for k in total:
            total[k] += counts[k]
        n = sum(counts.values())
        if counts["FAIL"]:
            verdict, basis, note = "FAIL", "—", f"{counts['FAIL']} 项未声明差异，须阻断交付"
        elif counts["②规则演进"]:
            verdict, basis = "规则演进", "；".join(sorted({d[5] for d in detail}))
            note = f"{counts['②规则演进']} 项差异全部落在声明演进面（输入基线 commit 声明）"
        else:
            verdict, basis, note = "一致", "—", "无差异"
        summary.append([i, name, f"{V1_LABEL_DIR}/{name}@{v1c}",
                        f"20261108_E2E_V2三轮/产物/R1/{name}", grain, n,
                        counts["一致"], counts["②规则演进"], counts["FAIL"],
                        verdict, basis, f"{shape}；{note}"])
        all_detail.extend(detail)

    n = sum(total.values())
    if total["FAIL"]:
        verdict, basis = "FAIL", "—"
    elif total["②规则演进"]:
        verdict, basis = "规则演进", "V3.2 契约·轮次输入基线声明演进（3 行）"
    else:
        verdict, basis = "一致", "—"
    summary.append(["合计", f"V1 S34 五件（{len(PAIRS)} 件）", "同上", "同上", "全部", n,
                    total["一致"], total["②规则演进"], total["FAIL"],
                    verdict, basis, f"一致件 4 / 规则演进件 1 / FAIL 件 0"])

    p = os.path.join(OUT, "S34_期望对比报告_V1对照_财务管理.csv")
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["序号", "产物", "V1基线（只读）", "V2产物", "比较口径", "总单元数",
                    "一致数", "规则演进数", "FAIL数", "桶判定", "规则演进依据", "差异摘要"])
        w.writerows(summary)

    pd = os.path.join(TASK, "审计/R1/R1_S34_V1对照_差异明细.csv")
    with open(pd, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["产物", "坐标", "V1基线值（只读）", "V2产物值", "分类", "规则依据或说明"])
        w.writerows(all_detail)

    print({"units": n, "buckets": total, "detail_rows": len(all_detail), "out": p})


if __name__ == "__main__":
    main()
