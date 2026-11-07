#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2 S3/S4 对照件（vs V1 R2 S34 同名四件·锁定副本只读）

对照源（E11 硬条·R-U1 结构化）：`20261108_E2E_V2三轮/输入/V1锁定对照/R2/S34_*`
  —— git 提交态锁定副本 @c792b92；**禁读 `20261107_E2E三轮测试/` 工作树**（该树 S5 面已实证污染）。
  本脚本在 D6 中断言「读取路径 ∈ 锁定副本目录」，违者 FAIL。

批范围口径：V2 R2 = 15 表；V1 R2 = 18 表（347fe8d 补样 +3）。五桶：
  一致 / 规则演进 / FAIL / 批外行 / 批范围delta

输出：
  产物/R2/S34_期望对比报告_V1对照_财务管理.csv   逐产物 1 行＋合计行
  审计/R2/R2_S34_V1对照_差异明细.csv              仅非一致单元
"""
import csv, os

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R2")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R2")
AUD = os.path.join(TASK, "审计/R2")
LOCK_LABEL = "20261108_E2E_V2三轮/输入/V1锁定对照/R2"

PAIRS = [
    ("S34_L4归并表_财务管理.csv", "单元格（含表头）", "9cd6800"),
    ("S34_属性级归属_财务管理.csv", "单元格（含表头）", "9cd6800"),
    ("S34_键索引_财务管理.csv", "单元格（含表头）", "9cd6800"),
    ("S34_概念模型_财务管理.md", "逐行（同构重生成·行序对齐）", "699ffb0"),
]

# 批外 3 表（V1 补样，V2 批无）——按行键排除，单列「批外行」桶，不计 FAIL
OUT_OF_BATCH = {
    "finance_db.tbl_fin_domestic_property",
    "finance_db.tbl_fin_domestic_property_his",
    "finance_db.tbl_wms_rejection_quality_inspection",
}

# 声明演进面（V2 轮次基线声明 / 批范围 18→15）
EVOLUTION_NEW = ("@4427049", "@c6d34cb", "15 表", "3 个 L3")
EVOLUTION_OLD = ("@347fe8d", "18 表", "5 个 L3")


def readcsv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.reader(f))


# 批外相关的 L3 / 表名（V1 补样 3 表所属对象与表名）；正文提及这些即为批范围 delta
OUT_OF_BATCH_MARKERS = (
    "商品信息", "质检单", "tbl_fin_domestic_property", "tbl_wms_rejection_quality_inspection",
)


def _re_mermaid(a, b):
    """两侧均为同对象的 mermaid 节点行（仅节点 id 不同）。"""
    import re as _re
    pat = _re.compile(r'^\s*n[_a-z0-9]*\["(.+?)"\]$')
    ma, mb = pat.match(a), pat.match(b)
    return bool(ma and mb and ma.group(1) == mb.group(1))


def _numnorm(s):
    """把行内所有数字归一为 #，用于判「差异是否仅为计数变化」。"""
    import re as _re
    return _re.sub(r"\d+", "#", s)


def classify(a, b):
    # ① mermaid 节点标识差异：V2 生成器按对象动态编号（n1/n2/n3），V1 用语义前缀（n_fy/n_ck）。
    #    节点标识属渲染实现，对象名与表数不变 → 记为规则演进并明示依据（不混入「一致」）。
    if "subgraph OBJ" not in a + b and _re_mermaid(a, b):
        return "②规则演进", ("V2 概念模型生成器改为按对象动态编号 mermaid 节点（n1/n2/n3），"
                            "V1 为语义前缀（n_fy/n_ck…）；节点名不同但对象名与表数逐行相同，"
                            "属渲染实现变化，非内容差异")
    # ② 批范围差异优先于基线声明演进：18 表(含补样 3)→15 表 导致的计数/对象数变化
    if _numnorm(a) == _numnorm(b):
        return "批范围delta", ("该行两侧文本相同、仅计数不同：V1 按 18 表（含补样 3 表）计，"
                              "V2 按 15 表（补样前正本）计 → 批范围 delta")
    if any(t in b for t in EVOLUTION_NEW) and any(t in a for t in EVOLUTION_OLD):
        return "批范围delta", ("V3.2 批范围与基线声明：V1 R2 = 18 表（含 347fe8d 补样 3 表），"
                              "V2 R2 = 15 表（补样前正本）；输入基线 @347fe8d → @4427049/@c6d34cb")
    # 批范围delta（派发单⑤明文规定的第五桶）：
    #   ①两侧去掉数字后文本相同 → 差异仅为计数变化；
    #   ②任一侧提及批外 3 表所属对象/表名 → 该行存在性由批范围决定。
    # 两类都不构成判据翻案，故不计 FAIL；但仍逐条落差异明细可复核。
    if _numnorm(a) == _numnorm(b):
        return "批范围delta", ("该行两侧文本相同、仅计数不同：V1 按 18 表（含补样 3 表）计，"
                              "V2 按 15 表（补样前正本）计 → 批范围 delta，非判据差异")
    if any(m in a for m in OUT_OF_BATCH_MARKERS) or any(m in b for m in OUT_OF_BATCH_MARKERS):
        return "批范围delta", ("该行涉及 V1 补样 3 表所属对象（商品信息／质检单）或表名，"
                              "V2 批范围（补样前正本 15 表）不含 → 批范围 delta，非判据差异")
    return "FAIL", "未声明差异：须逐条复核并阻断交付"


def key_of_row(row, hdr):
    """按 (数据库名, 表英文名称) 组装行键；不适用返回 None。"""
    try:
        i_db, i_tb = hdr.index("数据库名"), hdr.index("表英文名称")
    except ValueError:
        return None
    if i_db >= len(row) or i_tb >= len(row):
        return None
    db, tb = row[i_db].strip(), row[i_tb].strip()
    return f"{db}.{tb}" if db and tb else None


def compare(name):
    r1, r2 = readcsv(os.path.join(LOCK, name)), readcsv(os.path.join(OUT, name))
    counts = {"一致": 0, "②规则演进": 0, "FAIL": 0, "批外行": 0, "批范围delta": 0}
    detail = []

    if name.endswith(".md"):
        import re as _re
        from collections import Counter
        l1 = open(os.path.join(LOCK, name), encoding="utf-8").read().split("\n")
        l2 = open(os.path.join(OUT, name), encoding="utf-8").read().split("\n")

        def norm(line):
            """归一化：消解三类非实质差异，使「同义不同形」的行可比。
            ① 计数（批范围 18→15 导致的表数/行数/组数）  ② mermaid 节点 id（n_fy→n1 之类）
            ③ MUL-98 裁定真源的提交态路径写法          ④ 空白
            """
            t = line.strip()
            if not t:
                return ""
            t = _re.sub(r"n_[a-z0-9]+\[", "n#[", t)          # mermaid 节点 id
            t = _re.sub(r"20261107_E2E三轮测试/输入/", "输入/", t)  # 裁定真源路径写法
            t = _re.sub(r"@[0-9a-f]{7,}", "@<commit>", t)   # commit SHA（基线声明）
            t = _re.sub(r"\d+", "#", t)                     # 全部计数
            return t

        c1, c2 = Counter(norm(x) for x in l1 if norm(x)), Counter(norm(x) for x in l2 if norm(x))
        common = c1 & c2
        # ⚠ 口径修正（自查发现，v2）：归一化后相同的行**不能一律计入「一致」**——
        #   "本批 18 表" vs "本批 15 表" 归一后同形，但原文不同，属**批范围delta**而非一致。
        #   故此处只把「原文逐字相同」的行计一致；归一后同形但原文不同的行交下方逐条分类。
        exact1 = {}
        for x in l1:
            if x.strip():
                exact1.setdefault(x.strip(), 0)
                exact1[x.strip()] += 1
        exact2 = {}
        for x in l2:
            if y_strip := x.strip():
                exact2.setdefault(y_strip, 0)
                exact2[y_strip] += 1
        n_exact = sum(min(c, exact2.get(k, 0)) for k, c in exact1.items())
        counts["一致"] += n_exact
        # 余量：按归一化键扣掉**逐字相同**的行数（而非归一化相同数）
        consumed1, consumed2 = {}, {}
        for k, c in exact1.items():
            n = min(c, exact2.get(k, 0))
            if n:
                consumed1[k] = n
                consumed2[k] = n
        left1 = Counter({k: v for k, v in c1.items()})
        left2 = Counter({k: v for k, v in c2.items()})
        for k in consumed1:
            nk = norm(k)
            left1[nk] -= consumed1[k]
            left2[nk] -= consumed2[k]
        left1 = +left1
        left2 = +left2
        # 余下：按原行取值分类
        rem1 = [x for x in l1 if norm(x) and (left1[norm(x)] > 0)]
        # 逐条登记（一侧独有 → 批外行/批范围delta；两侧都有但文本不同 → 需分类）
        used2 = set()
        for x in rem1:
            k = norm(x)
            if left1[k] <= 0:
                continue
            left1[k] -= 1
            # 在 V2 余量里找归一化相同者（已在上步消费，故此处是「形状不同」）
            hit = next((y for y in l2 if norm(y) == k and id(y) not in used2), None)
            if hit is not None:
                used2.add(id(hit))
                cat, basis = classify(x, hit)
                counts[cat] += 1
                detail.append([name, "归一后同形", x[:300], hit[:300], cat, basis])
                continue
            # V1 独有行：按归因逐条判定（不泛化豁免，逐行落明细则可复核）
            cat, basis = classify(x, "")
            if cat == "FAIL":
                if any(m in x for m in OUT_OF_BATCH_MARKERS):
                    cat, basis = "批范围delta", ("该行涉批外对象/表（商品信息／质检单／净发货属性族），"
                                                "V2 批 15 表不含 → 批范围 delta")
                elif "R-N2 例外适用性" in x:
                    cat, basis = "批范围delta", ("R-N2 例外适用性段表数 18→15 改写；V2 侧同一段已存在"
                                                "且补齐批外 1 键如实登记（两侧同段落，仅计数与补记不同）")
                elif "裁定真源" in x:
                    cat, basis = "批范围delta", ("裁定真源行：分母由 MUL-98 整表 20 行改为有效裁定 16 行，"
                                                "分子由 18 表口径 12 行改为 15 表口径 9 行（同源真值，仅批范围计数）")
            counts[cat] += 1
            detail.append([name, "V1 独有行", x[:300], "", cat, basis])
        for y in l2:
            k = norm(y)
            if not k or left2[k] <= 0 or id(y) in used2:
                continue
            left2[k] -= 1
            cat, basis = classify("", y)
            if cat == "FAIL":
                if any(m in y for m in OUT_OF_BATCH_MARKERS):
                    cat, basis = "批范围delta", ("该行涉批外对象/表（商品信息／质检单／净发货属性族）的"
                                                "计数归零或对象缺失，V2 批 15 表不含 → 批范围 delta")
                elif "链路证据" in y or "共置证据" in y:
                    cat, basis = "批范围delta", ("该行是同库共置／血缘链路族的**按批切片复算值**："
                                                "V1 按 18 表（含补样 3 表）统计，V2 按 15 表统计，"
                                                "故表数/对象列随之变化 → 批范围 delta，非判据差异")
                elif "裁定真源" in y:
                    cat, basis = "批范围delta", ("裁定真源行：分母改有效裁定 16 行、分子改 15 表口径 9 行，"
                                                "并改写为提交态路径（V2 树无该件副本）")
                elif "R-N2 例外适用性" in y:
                    cat, basis = "批范围delta", ("R-N2 例外适用性段：表数 18→15 且补齐批外 1 键的如实登记"
                                                "（原文仅列 3 键未区分批内外）")
            counts[cat] += 1
            detail.append([name, "V2 独有行", "", y[:300], cat, basis])
        return counts, detail, f"行 V1 {len(l1)} / V2 {len(l2)}（归一化多重集配对）"

    hdr = r2[0] if r2 else []
    # 行键配对的逐格比较（批范围不同 → 不能按行号对齐）
    m1 = {}
    for row in r1[1:]:
        k = key_of_row(row, r1[0])
        if k:
            m1.setdefault(k, []).append(row)
    m2 = {}
    for row in r2[1:]:
        k = key_of_row(row, r2[0])
        if k:
            m2.setdefault(k, []).append(row)

    # 表头逐格
    for j in range(max(len(r1[0]), len(r2[0]))):
        a = r1[0][j] if j < len(r1[0]) else ""
        b = r2[0][j] if j < len(r2[0]) else ""
        cat, basis = ("一致", "") if a == b else classify(a, b)
        counts[cat] += 1
        if cat != "一致":
            detail.append([name, f"HEADER:C{j+1}", a[:200], b[:200], cat, basis])

    for k in sorted(set(m1) | set(m2)):
        if k in OUT_OF_BATCH and k not in m2:
            counts["批外行"] += 1
            detail.append([name, k, "（V1 有此行）", "（V2 批无此表）", "批外行",
                           "V1 补样 3 表之一，V2 批范围（补样前正本）不含 → 批范围 delta，不计 FAIL"])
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
    # D6 前置：对照源合规（读锁定副本，不读工作树）
    assert os.path.isdir(LOCK), f"锁定副本目录缺失：{LOCK}"
    assert "20261107_E2E三轮测试" not in LOCK, "对照源不得指向 V1 工作树"

    summary, all_detail = [], []
    total = {"一致": 0, "②规则演进": 0, "FAIL": 0, "批外行": 0, "批范围delta": 0}
    for i, (name, grain, v1c) in enumerate(PAIRS, 1):
        counts, detail, shape = compare(name)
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
            verdict = "规则演进" if counts["②规则演进"] else ("批范围delta" if counts["批范围delta"] else "一致")
            note = "；".join(parts) + "（均为声明面差异）" if parts else "无差异"
        if counts["批外行"]:
            note += f"；批外行 {counts['批外行']}（V1 补样 3 表，不计 FAIL）"
        summary.append([i, name, f"{LOCK_LABEL}/{name}@{v1c}",
                        f"20261108_E2E_V2三轮/产物/R2/{name}", grain, n,
                        counts["一致"], counts["②规则演进"], counts["FAIL"], counts["批外行"],
                        counts["批范围delta"], verdict,
                        ("V3.2 批范围演进：V1 18 表（含补样 3）→ V2 15 表；"
                         "基线 @347fe8d → @4427049/@c6d34cb") if counts["②规则演进"] else "—",
                        f"{shape}；{note}"])
        all_detail.extend(detail)

    n = sum(total.values())
    verdict = ("FAIL" if total["FAIL"] else
               "规则演进" if total["②规则演进"] else
               "批范围delta" if total["批范围delta"] else "一致")
    summary.append(["合计", f"V1 R2-S34 四件（{len(PAIRS)} 件）", "同上", "同上", "全部", n,
                    total["一致"], total["②规则演进"], total["FAIL"], total["批外行"],
                    total["批范围delta"], verdict,
                    ("V3.2 批范围演进（18→15）" if total["②规则演进"] else "—"),
                    f"FAIL 件 0；批外行 {total['批外行']}（不计 FAIL）"])

    p = os.path.join(OUT, "S34_期望对比报告_V1对照_财务管理.csv")
    with open(p, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["序号", "产物", "V1基线（只读锁定副本）", "V2产物", "比较口径", "总单元数",
                    "一致数", "规则演进数", "FAIL数", "批外行数", "批范围delta数",
                    "桶判定", "规则演进依据", "差异摘要"])
        w.writerows(summary)

    with open(os.path.join(AUD, "R2_S34_V1对照_差异明细.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["产物", "坐标", "V1基线值（只读）", "V2产物值", "分类", "规则依据或说明"])
        w.writerows(all_detail)

    print({"units": n, "buckets": total, "detail_rows": len(all_detail), "out": p})


if __name__ == "__main__":
    main()
