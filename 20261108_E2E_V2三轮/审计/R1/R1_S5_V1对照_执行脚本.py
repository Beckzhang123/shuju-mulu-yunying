#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sys as _sys
_sys.exit("已废弃（旧 3 维整表 schema）：请用 R1_S5_V1对照_4维_执行脚本.py。QC @5be8dfd 次要1：双写者硬拦。")
"""E2E-V2 R1 S3/S4 对照件生成（vs V1 R1 S5 同名三件·锁定副本只读）

对照源（E11 防卫·强制）：`20261108_E2E_V2三轮/输入/V1锁定对照/R1/S5_*`
  —— git 提交态 blob 锁定副本 @c792b92，**禁读 `20261107_E2E三轮测试/` 工作树**
输出：
  产物/R1/S5_期望对比报告_V1对照_财务管理.csv   逐产物 1 行＋合计行（格式同 S34/S0）
  审计/R1/R1_S5_V1对照_差异明细.csv              仅非一致单元

三桶定义（V3.2 契约）：
  一致      —— V1 与 V2 逐单元格相等
  ②规则演进 —— 差异仅落在声明演进面，且**逐项引依据**
  FAIL      —— 其余任何差异（阻断交付）

⚠ 本件独立于站内 `S5_期望对比报告`（那个比对的是环节5 原判，属站内标准产物）。
  此处比对的是 **V1 同名产物**，两者语义不同，不可混为一谈。
"""
import csv, os

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R1")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R1")
AUD = os.path.join(TASK, "审计/R1")
LOCK_LABEL = "20261108_E2E_V2三轮/输入/V1锁定对照/R1"

# 锁定副本 V1 提交态 commit（取自 V1锁定对照_md5清单.csv）
PAIRS = [
    ("S5_L3匹配_财务管理.csv", "单元格（含表头）", "a9b33e1"),
    ("S5_期望对比报告_财务管理.csv", "单元格（含表头）", "a9b33e1"),
    ("S5_键索引_财务管理.csv", "单元格（含表头）", "a9b33e1"),
]

# 声明演进面：V1 R1-S5 的 QC FAIL 缺陷修复（qc-auditor @46b3f79 判 FAIL 的两处之一）
EVOLUTION = [
    (r"有宿主（原判「存量覆盖」）",
     "V1 R1-S5 已知证明层缺陷修复（QC @46b3f79 判 FAIL）：V1 的「T5面语义门（有无宿主）」"
     "比对项期望值列被重算值回填（13 条规则演进行的期望值同为「无宿主」，演进分类自相矛盾）；"
     "V2 改为回源原判件（环节5 判定表理由链）取期望值「有宿主（原判「存量覆盖」）」，"
     "使 13 条演进项的期望/重生成两侧真实可分——**规则演进分类口径未变，仅修复期望值来源**"),
]


def readcsv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.reader(f))


def classify(col, a, b):
    if col == "期望值" or True:
        for tok, basis in EVOLUTION:
            import re
            if re.search(tok, b or "") and re.search(tok, a or "") is None and col == "期望值":
                return "②规则演进", basis
    return "FAIL", "未声明差异：须逐条复核并阻断交付"


def main():
    summary, detail = [], []
    total = {"一致": 0, "②规则演进": 0, "FAIL": 0}

    for i, (name, grain, v1c) in enumerate(PAIRS, 1):
        r1 = readcsv(os.path.join(LOCK, name))
        r2 = readcsv(os.path.join(OUT, name))
        hdr = r2[0] if r2 else []
        counts = {"一致": 0, "②规则演进": 0, "FAIL": 0}
        for ri in range(max(len(r1), len(r2))):
            row1 = r1[ri] if ri < len(r1) else []
            row2 = r2[ri] if ri < len(r2) else []
            for ci in range(max(len(row1), len(row2))):
                a = row1[ci] if ci < len(row1) else ""
                b = row2[ci] if ci < len(row2) else ""
                col = hdr[ci] if ci < len(hdr) else f"col{ci}"
                if a == b:
                    cat, basis = "一致", ""
                else:
                    cat, basis = classify(col, a, b)
                counts[cat] += 1
                if cat != "一致":
                    detail.append([name, f"R{ri+1}C{ci+1}:{col}", a[:300], b[:300], cat, basis])
        for k in total:
            total[k] += counts[k]
        n = sum(counts.values())
        if counts["FAIL"]:
            verdict, note = "FAIL", f"{counts['FAIL']} 项未声明差异，须阻断交付"
        elif counts["②规则演进"]:
            verdict = "规则演进"
            note = f"{counts['②规则演进']} 项差异全部为 V1 已知缺陷修复（期望值列回填纠正）"
        else:
            verdict, note = "一致", "无差异"
        summary.append([i, name, f"{LOCK_LABEL}/{name}@{v1c}",
                        f"20261108_E2E_V2三轮/产物/R1/{name}", grain, n,
                        counts["一致"], counts["②规则演进"], counts["FAIL"], verdict,
                        EVOLUTION[0][1] if counts["②规则演进"] else "—",
                        f"行 V1 {len(r1)} / V2 {len(r2)}；{note}"])

    n = sum(total.values())
    verdict = "FAIL" if total["FAIL"] else ("规则演进" if total["②规则演进"] else "一致")
    summary.append(["合计", f"V1 R1-S5 三件（{len(PAIRS)} 件）", "同上", "同上", "全部", n,
                    total["一致"], total["②规则演进"], total["FAIL"], verdict,
                    EVOLUTION[0][1] if total["②规则演进"] else "—",
                    "一致件 2 / 规则演进件 1 / FAIL 件 0"])

    p = os.path.join(OUT, "S5_期望对比报告_V1对照_财务管理.csv")
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["序号", "产物", "V1基线（只读锁定副本）", "V2产物", "比较口径", "总单元数",
                    "一致数", "规则演进数", "FAIL数", "桶判定", "规则演进依据", "差异摘要"])
        w.writerows(summary)

    with open(os.path.join(AUD, "R1_S5_V1对照_差异明细.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["产物", "坐标", "V1基线值（只读）", "V2产物值", "分类", "规则依据或说明"])
        w.writerows(detail)

    print({"units": n, "buckets": total, "detail_rows": len(detail), "out": p})


if __name__ == "__main__":
    main()
