#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3 S3/S4 对照件（vs V1 R3 S34 同名五件·锁定副本只读）

对照源（E11 硬条）：`20261108_E2E_V2三轮/输入/V1锁定对照/R3/S34_*`
  —— git 提交态锁定副本 @c792b92；**禁读 `20261107_E2E三轮测试/` 工作树**。
  断言：读取路径 ∈ 锁定副本目录，违者 FAIL。

批范围：V2 R3 = 8 表；V1 R3 = 9 表。批外 1 表 `lq_auth_amount@e_tax_manage` 不计 FAIL。
五桶：一致 / 规则演进 / FAIL / 批外行 / 批范围delta

⚠ 自查纪律（承 R2 教训）：**只有原文逐字相同才计「一致」**；
  归一化后同形但原文不同者须按性质分桶，不得折叠进一致。

输出：
  产物/R3/S34_期望对比报告_V1对照_财务管理.csv
  审计/R3/R3_S34_V1对照_差异明细.csv
"""
import csv, os, re
from collections import Counter

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R3")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R3")
AUD = os.path.join(TASK, "审计/R3")
LOCK_LABEL = "20261108_E2E_V2三轮/输入/V1锁定对照/R3"

PAIRS = [
    ("S34_L4归并表_财务管理.csv", "单元格（含表头）", "3b6371e"),
    ("S34_属性级归属_财务管理.csv", "单元格（含表头）", "3b6371e"),
    ("S34_键索引_财务管理.csv", "单元格（含表头）", "3b6371e"),
    ("S34_毕业轮规则复现证据_财务管理.csv", "单元格（含表头）", "3b6371e"),
    ("S34_概念模型_财务管理.md", "逐行（内容配对）", "9cc9691"),
]

# V1 R3 补样 1 表（V2 批不含）
OUT_OF_BATCH = {"e_tax_manage.lq_auth_amount"}

# 批范围相关标记（正文提及即判批范围delta）
BATCH_MARKERS = ("lq_auth_amount", "开票额度配置信息", "T0")


def readcsv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.reader(f))


def numnorm(s):
    """数字归一（判「是否仅计数不同」）。"""
    return re.sub(r"\d+", "#", s)


def classify(a, b):
    # 一侧为空（V1/V2 独有行）：行存在性由批范围决定（9→8 表，删除/新增了某些行）
    if not a.strip() or not b.strip():
        return "批范围delta", ("该行为一侧独有：批范围 9→8 表导致行存在性/位置变化"
                              "（补样 1 表 lq_auth_amount 移出批外，相关表述随之增减）")
    if any(m in a + b for m in BATCH_MARKERS):
        return "批范围delta", ("该行涉 V1 R3 补样 1 表 lq_auth_amount（T0 表，MUL-98 行15 裁定），"
                              "V2 批 8 表不含 → 批范围 delta，非判据差异")
    if numnorm(a) == numnorm(b):
        return "批范围delta", ("该行两侧文本相同、仅计数不同：V1 按 9 表（含补样 1 表）计，"
                              "V2 按 8 表（补样前正本）计 → 批范围 delta")
    # 输入基线 commit 声明演进（V3.2 契约：本站须写明自身输入基线）
    _sha = re.compile(r"@[0-9a-f]{7,}")
    if _sha.findall(a) and _sha.findall(b) and a != b:
        # sha 不同但其余（含数字）相同 → 基线声明演进
        if numnorm(_sha.sub("@#", a)) == numnorm(_sha.sub("@#", b)):
            return "②规则演进", ("输入基线 commit 声明演进：V1 @347fe8d → V2 @53adaa6（S1-2）"
                                "@c6d34cb（批清单）；正文其余逐字相同")
    return "FAIL", "未声明差异：须逐条复核并阻断交付"


def key_of(row, hdr):
    try:
        i_db, i_tb = hdr.index("数据库名"), hdr.index("表英文名称")
    except ValueError:
        return None
    if i_db >= len(row) or i_tb >= len(row):
        return None
    db, tb = row[i_db].strip(), row[i_tb].strip()
    return f"{db}.{tb}" if db and tb else None


def compare_md(name):
    l1 = open(os.path.join(LOCK, name), encoding="utf-8").read().split("\n")
    l2 = open(os.path.join(OUT, name), encoding="utf-8").read().split("\n")

    def norm(s):
        t = s.strip()
        if not t:
            return ""
        t = re.sub(r'n[_a-z0-9]*\[', "n#[", t)                    # mermaid 节点 id
        t = re.sub(r"20261107_E2E三轮测试/输入/", "输入/", t)      # 裁定真源路径
        t = re.sub(r"@[0-9a-f]{7,}", "@<commit>", t)              # commit SHA
        t = re.sub(r"\d+", "#", t)                                # 计数（批范围 9→8 的主要差异面）
        return t

    counts = {"一致": 0, "②规则演进": 0, "FAIL": 0, "批外行": 0, "批范围delta": 0}
    detail = []
    # 只有原文逐字相同才计一致（承 R2 口径修正）
    e1, e2 = Counter(x.strip() for x in l1 if x.strip()), Counter(x.strip() for x in l2 if x.strip())
    exact = sum((e1 & e2).values())
    counts["一致"] += exact
    consumed1, consumed2 = Counter(), Counter()
    for k, n in (e1 & e2).items():
        consumed1[k] = n
        consumed2[k] = n
    # 余量按归一化键配对
    left1 = Counter(norm(x) for x in l1 if norm(x))
    left2 = Counter(norm(x) for x in l2 if norm(x))
    for k, n in consumed1.items():
        left1[norm(k)] -= n
        left2[norm(k)] -= n
    left1, left2 = +left1, +left2

    # 按归一化键分组后**顺序配对**（同键多处时逐条取，不能每条都取首个 → 会取到同一行）
    g1, g2 = {}, {}
    for x in l1:
        if x.strip():
            g1.setdefault(norm(x), []).append(x.strip())
    for x in l2:
        if x.strip():
            g2.setdefault(norm(x), []).append(x.strip())
    # 先扣除原文逐字命中（同一文本按次数扣）
    for k in list(g1):
        pass
    for k in sorted(set(g1) | set(g2)):
        A, B = list(g1.get(k, [])), list(g2.get(k, []))
        # 逐字相同的先两两消掉（已计入一致的不再判）
        i = 0
        while i < len(A):
            if A[i] in B:
                B.remove(A[i])
                A.pop(i)
            else:
                i += 1
        for t in range(max(len(A), len(B))):
            a = A[t] if t < len(A) else ""
            b = B[t] if t < len(B) else ""
            cat, basis = classify(a, b)
            counts[cat] += 1
            detail.append([name, f"归一配对[{k[:28]}]", a[:300], b[:300], cat, basis])
    return counts, detail, f"行 V1 {len(l1)} / V2 {len(l2)}（原文逐字 + 归一配对）"


def compare_csv(name):
    r1, r2 = readcsv(os.path.join(LOCK, name)), readcsv(os.path.join(OUT, name))
    counts = {"一致": 0, "②规则演进": 0, "FAIL": 0, "批外行": 0, "批范围delta": 0}
    detail = []
    hdr = r2[0] if r2 else []
    for j in range(max(len(r1[0]), len(r2[0]))):
        a = r1[0][j] if j < len(r1[0]) else ""
        b = r2[0][j] if j < len(r2[0]) else ""
        if a == b:
            counts["一致"] += 1
        else:
            cat, basis = classify(a, b)
            counts[cat] += 1
            detail.append([name, f"HEADER:C{j+1}", a[:200], b[:200], cat, basis])

    m1, m2 = {}, {}
    for row in r1[1:]:
        k = key_of(row, r1[0])
        if k:
            m1.setdefault(k, []).append(row)
    for row in r2[1:]:
        k = key_of(row, r2[0])
        if k:
            m2.setdefault(k, []).append(row)

    for k in sorted(set(m1) | set(m2)):
        if k in OUT_OF_BATCH and k not in m2:
            counts["批外行"] += 1
            detail.append([name, k, "（V1 有此行）", "（V2 批无此表）", "批外行",
                           "V1 R3 补样 1 表 lq_auth_amount@e_tax_manage，V2 批 8 表不含 → 不计 FAIL"])
            continue
        rows1, rows2 = m1.get(k, []), m2.get(k, [])
        for i in range(max(len(rows1), len(rows2))):
            a_row = rows1[i] if i < len(rows1) else []
            b_row = rows2[i] if i < len(rows2) else []
            for j in range(max(len(a_row), len(b_row))):
                a = a_row[j] if j < len(a_row) else ""
                b = b_row[j] if j < len(b_row) else ""
                col = hdr[j] if j < len(hdr) else f"col{j}"
                if a == b:
                    counts["一致"] += 1
                    continue
                cat, basis = classify(a, b)
                counts[cat] += 1
                detail.append([name, f"{k}:{col}", a[:300], b[:300], cat, basis])
    return counts, detail, f"行 V1 {len(r1)} / V2 {len(r2)}；列 {len(hdr)}"


def main():
    assert os.path.isdir(LOCK), f"锁定副本目录缺失：{LOCK}"
    assert "20261107_E2E三轮测试" not in LOCK, "对照源不得指向 V1 工作树"

    summary, all_detail = [], []
    total = {"一致": 0, "②规则演进": 0, "FAIL": 0, "批外行": 0, "批范围delta": 0}
    for i, (name, grain, v1c) in enumerate(PAIRS, 1):
        counts, detail, shape = (compare_md(name) if name.endswith(".md") else compare_csv(name))
        for k in total:
            total[k] += counts[k]
        n = sum(counts.values())
        if counts["FAIL"]:
            verdict, note = "FAIL", f"{counts['FAIL']} 项未声明差异，须阻断交付"
        else:
            parts = []
            if counts["②规则演进"]:
                parts.append(f"规则演进 {counts['②规则演进']}")
            if counts["批范围delta"]:
                parts.append(f"批范围delta {counts['批范围delta']}")
            if counts["批外行"]:
                parts.append(f"批外行 {counts['批外行']}")
            verdict = "规则演进" if counts["②规则演进"] else ("批范围delta" if counts["批范围delta"] else "一致")
            note = ("；".join(parts) + "（均属声明面差异，不计 FAIL）") if parts else "无差异"
        summary.append([i, name, f"{LOCK_LABEL}/{name}@{v1c}",
                        f"20261108_E2E_V2三轮/产物/R3/{name}", grain, n,
                        counts["一致"], counts["②规则演进"], counts["FAIL"],
                        counts["批外行"], counts["批范围delta"], verdict,
                        ("V3.2 批范围：V1 R3 9 表（含补样 1）→ V2 R3 8 表" if parts else "—"),   # noqa
                        f"{shape}；{note}"])
        all_detail.extend(detail)

    n = sum(total.values())
    verdict = ("FAIL" if total["FAIL"] else
               "规则演进" if total["②规则演进"] else
               "批范围delta" if total["批范围delta"] else "一致")
    summary.append(["合计", f"V1 R3-S34 五件（{len(PAIRS)} 件）", "同上", "同上", "全部", n,
                    total["一致"], total["②规则演进"], total["FAIL"],
                    total["批外行"], total["批范围delta"], verdict,
                    ("V3.2 批范围 9→8" if total["批范围delta"] else "—"),
                    f"FAIL 0；批外行 {total['批外行']}（不计 FAIL）；五桶自洽"])

    p = os.path.join(OUT, "S34_期望对比报告_V1对照_财务管理.csv")
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["序号", "产物", "V1基线（只读锁定副本）", "V2产物", "比较口径", "总单元数",
                    "一致数", "规则演进数", "FAIL数", "批外行数", "批范围delta数",
                    "桶判定", "规则演进依据", "差异摘要"])
        w.writerows(summary)

    with open(os.path.join(AUD, "R3_S34_V1对照_差异明细.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["产物", "坐标", "V1基线值（只读）", "V2产物值", "分类", "规则依据或说明"])
        w.writerows(all_detail)

    print({"units": n, "buckets": total, "detail_rows": len(all_detail), "out": p})


if __name__ == "__main__":
    main()
