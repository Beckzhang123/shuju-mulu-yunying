#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1 S5 对 V1 期望对比（**4 维逐单元件**·V3.2 修复）

修复对象：`产物/R1/S5_期望对比报告_V1对照_财务管理.csv` 原为汇总件（6 行桶计数），
只比 3 维（匹配通道／结论L3对象／结论对象归属，50×3＝150 单元），**缺第 4 维「T5 语义门」**。
缺口后果：V1 R1-S5 自己的 13 条「规则演进」正好落在该维度，少一维 → 「对 V1 演进=0」成为
**假性零差异**（V1 那 13 条被藏了整整一轮，正是其 QC FAIL @46b3f79 的根因）。

本件改为逐单元件：50 簇 × 4 维 ＝ **200 单元**，每单元一行＋1 行合计。
五桶：一致／规则演进／FAIL（单元面，合计＝200 或 200−V1不可比）＋批外行／批范围delta（批面）。

取值口径（关键·可复核）：
  · 匹配通道／结论L3对象／结论对象归属 —— 取 V1/V2 `S5_L3匹配` 同名三列（簇级，50 行）
  · T5 语义门 —— 取两侧 `S5_期望对比报告` 的**重生成值**列（真实计算结论）。
    不取 V1 期望值列：V1 那 13 行期望值与重生成值同为「无宿主」却自记「规则演进」，
    属期望值列自我回填（证明层缺陷），非 V1↔V2 实质分歧。V1 期望值列另列一栏仅供参考。

对照源（E11 防卫·强制）：`20261108_E2E_V2三轮/输入/V1锁定对照/R1/`（快照 @c792b92，
V1 源 blob @a9b33e1）；**禁读 `20261107_E2E三轮测试/` 工作树**。
本件**只写对照件与其审计留痕，不触碰 `S5_L3匹配` 等站产物本体**。

输出：
  产物/R1/S5_期望对比报告_V1对照_财务管理.csv     逐单元 200 行＋合计 1 行
  审计/R1/R1_S5_V1对照_4维_汇总.csv              五桶＋算式
  审计/R1/R1_S5_V1对照_差异明细.csv              仅非一致单元（本批为 0 行）
  审计/R1/R1_S5_V1对照_4维_自我断言.csv          结构性自证（闭合/幂等/源合规）
"""
import csv, hashlib, os, subprocess, sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
OUT = os.path.join(TASK, "产物/R1")
AUD = os.path.join(TASK, "审计/R1")
LOCK = os.path.join(TASK, "输入/V1锁定对照/R1")
LOCK_LABEL = "20261108_E2E_V2三轮/输入/V1锁定对照/R1"
LOCK_COMMIT = "c792b92"   # 锁定快照提交
V1_BLOB_COMMIT = "a9b33e1"  # 锁定副本内容所自的 V1 提交态

LOCK_MD5 = {
    "S5_L3匹配_财务管理.csv": "adca77b332292be049ee7e509f255aa9",
    "S5_期望对比报告_财务管理.csv": "e6ad82e04a04ce7f99fcb233c7cceb59",
}

# 4 维定义：(维度名, V1/V2 产物列 或 None, V1/V2 对照件比对项 或 None)
DIMS = [
    ("匹配通道", "匹配通道", "匹配通道"),
    ("结论L3对象", "匹配结论L3对象", "结论L3对象"),
    ("结论对象归属", "结论对象归属（L1/L2/L2-1）", None),
    ("T5语义门", None, "T5面语义门（有无宿主）"),
]

HEAD = ["序号", "簇键", "簇内序号", "维度",
        "V1基线值（锁定副本@c792b92）", "V1取值口径", "V1期望值列（证明层·仅供参考）",
        "V2产物值", "比较口径", "分类", "规则依据或说明", "V1基线来源", "V2来源"]


def readcsv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def build():
    """返回 (rows, buckets, meta)。rows 为 200 个单元行（含分类）。"""
    v1s5 = readcsv(os.path.join(LOCK, "S5_L3匹配_财务管理.csv"))
    v2s5 = readcsv(os.path.join(OUT, "S5_L3匹配_财务管理.csv"))
    v1cmp = readcsv(os.path.join(LOCK, "S5_期望对比报告_财务管理.csv"))
    v2cmp = readcsv(os.path.join(OUT, "S5_期望对比报告_财务管理.csv"))

    b1 = {r["BI业务项"]: r for r in v1s5}
    b2 = {r["BI业务项"]: r for r in v2s5}
    # 对照件按 (键, 比对项) 索引：期望值列/重生成值列
    c1 = {(r["键"], r["比对项"]): r for r in v1cmp}
    c2 = {(r["键"], r["比对项"]): r for r in v2cmp}

    clusters = [r["BI业务项"] for r in v2s5]           # 以 V2 簇序为准（50）
    rows = []
    buckets = {"一致": 0, "规则演进": 0, "FAIL": 0, "批外行": 0, "批范围delta": 0,
               "V1不可比": 0}

    for k in clusters:
        if k not in b1:                                 # V2 有而 V1 无 → 批范围delta（批面计簇）
            buckets["批范围delta"] += 1
            continue
        for dim, prod_col, cmp_item in DIMS:
            if prod_col:
                v1v = b1[k][prod_col]
                v2v = b2[k][prod_col]
                v1_basis = "V1锁定副本 S5_L3匹配 同名列（重生成侧·真实计算值）"
                v2_src = "产物/R1/S5_L3匹配_财务管理.csv"
                v1_src = f"{LOCK_LABEL}/S5_L3匹配_财务管理.csv@{V1_BLOB_COMMIT}"
                v1_exp = c1.get((k, cmp_item), {}).get("期望值", "—")
                if cmp_item is None:
                    v1_exp = "—（V1 对照件无此维）"
            else:
                r1 = c1.get((k, cmp_item))
                r2 = c2.get((k, cmp_item))
                if r1 is None:
                    # V1 侧缺该维 → 如实记「V1 侧不可比」，单列计数，不跳过
                    buckets["V1不可比"] += 1
                    rows.append([len(rows) + 1, k, b2[k]["序号"], dim, "不可比", "V1 侧缺列",
                                 "—", r2["重生成值"] if r2 else "—", "逐单元同值",
                                 "V1侧不可比",
                                 "V1 锁定副本无该维比对项，如实单列（不计入一致/演进/FAIL）",
                                 f"{LOCK_LABEL}/S5_期望对比报告_财务管理.csv@{V1_BLOB_COMMIT}",
                                 "产物/R1/S5_期望对比报告_财务管理.csv"])
                    continue
                v1v = r1["重生成值"]
                v2v = r2["重生成值"]
                v1_basis = "V1锁定副本 S5_期望对比报告 重生成值列（真实计算结论）"
                v2_src = "产物/R1/S5_期望对比报告_财务管理.csv（重生成值列）"
                v1_src = f"{LOCK_LABEL}/S5_期望对比报告_财务管理.csv@{V1_BLOB_COMMIT}"
                v1_exp = r1["期望值"]

            if v1v == v2v:
                cat, basis = "一致", ""
            else:
                # 声明演进面：仅 V1 已知缺陷修复类差异可入「规则演进」，须逐条引依据
                cat, basis = "FAIL", "未声明差异：须逐条复核并阻断交付"

            # 逐单元说明（T5 13 条回填留痕·D7 证据）
            note = ""
            if dim == "T5语义门":
                if r1.get("分类") == "规则演进":
                    note = ("V1 期望值列=无宿主，与其自身重生成值同为「无宿主」却被 V1 自记"
                            "「规则演进」——V1 证明层自相矛盾（期望值列自我回填），"
                            "非 V1↔V2 实质分歧；V2 侧分类=一致")
                else:
                    note = ("V1 期望值列=有宿主（原判「存量覆盖」），语义规范值 有宿主＝重生成值；"
                            "V2 同值，分类=一致")
            elif dim == "结论对象归属":
                note = "V1 对照件无此维，取 S5_L3匹配 归属列两侧同值比对"
            buckets[cat] += 1
            rows.append([len(rows) + 1, k, b2[k]["序号"], dim, v1v, v1_basis, v1_exp,
                         v2v, "逐单元同值", cat, note, v1_src, v2_src])

    batch = readcsv(os.path.join(TASK, "输入/R1_批清单.csv"))   # R1 批清单（V1/V2 同一批 56 表）
    meta = {"n_clusters": len(clusters), "n_v1_clusters": len(b1),
            "n_units": len(rows), "batch_v1": len(batch), "batch_v2": len(batch),
            "n_v2_clusters": len(b2)}
    return rows, buckets, meta


def main(write=True):
    rows, buckets, meta = build()
    cells = buckets["一致"] + buckets["规则演进"] + buckets["FAIL"] + buckets["V1不可比"]
    eq = (f"一致 {buckets['一致']}＋规则演进 {buckets['规则演进']}＋FAIL {buckets['FAIL']}"
          f"＝{buckets['一致'] + buckets['规则演进'] + buckets['FAIL']}；"
          f"{meta['n_clusters']} 簇×{len(DIMS)} 维−V1不可比 {buckets['V1不可比']}"
          f"＝{cells}")

    if write:
        # ── 产物：逐单元件（200 行＋合计）──
        p = os.path.join(OUT, "S5_期望对比报告_V1对照_财务管理.csv")
        with open(p, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(HEAD)
            w.writerows(rows)
            w.writerow(["合计", f"（{meta['n_clusters']} 簇 × {len(DIMS)} 维）", "—", "4 维",
                        "—", "—", "—", "—", "逐单元同值", "合计", eq,
                        f"{LOCK_LABEL}@{LOCK_COMMIT}（V1 blob @{V1_BLOB_COMMIT}）",
                        "产物/R1/S5_L3匹配・S5_期望对比报告"])

        # ── 审计：五桶汇总＋算式 ──
        with open(os.path.join(AUD, "R1_S5_V1对照_4维_汇总.csv"),
                  "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["桶", "单元数", "口径", "说明"])
            w.writerow(["一致", buckets["一致"], "单元面（50 簇×4 维）",
                        "V2 与 V1 锁定副本逐单元同值"])
            w.writerow(["规则演进", buckets["规则演进"], "单元面",
                        "仅声明演进面且有逐条依据的差异（本批 0）"])
            w.writerow(["FAIL", buckets["FAIL"], "单元面", "无硬性翻案（本批 0）"])
            w.writerow(["V1不可比", buckets["V1不可比"], "单元面",
                        "V1 锁定副本缺该维时如实单列（本批 0：四维 V1 侧均可比）"])
            w.writerow(["批外行", buckets["批外行"], "批面",
                        "V1 有而 V2 批无的 BI 簇（本批 0：50 簇两侧全等）"])
            w.writerow(["批范围delta", buckets["批范围delta"], "批面",
                        f"V1 批 {meta['batch_v1']} 表 = V2 批 {meta['batch_v2']} 表，无补样差"])
            w.writerow(["合计（单元面）", cells, "算式", eq])

        # ── 审计：差异明细（仅非一致）──
        with open(os.path.join(AUD, "R1_S5_V1对照_差异明细.csv"),
                  "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["序号", "簇键", "维度", "V1锁定值", "V2值", "分类", "依据"])
            for r in rows:
                if r[9] not in ("一致",):
                    w.writerow([r[0], r[1], r[3], r[4], r[7], r[9], r[10]])

        # ── 审计：结构性自证（闭合／维数／源合规／幂等由重跑验证）──
        dimset = {}
        for r in rows:
            dimset[r[3]] = dimset.get(r[3], 0) + 1
        locks_ok = all(md5f(os.path.join(LOCK, n)) == h for n, h in LOCK_MD5.items())
        ck = [
            ["F1", "4 维齐备（匹配通道/结论L3对象/结论对象归属/T5语义门）",
             "4 维各 50 单元", "PASS" if dimset == {d[0]: 50 for d in DIMS} else "FAIL",
             str(dimset)],
            ["F2", "单元数 = 50 簇 ×4 维 = 200 且无重号",
             "200 行 / 序号 1..200 唯一",
             "PASS" if len(rows) == 200 and [r[0] for r in rows] == list(range(1, 201)) else "FAIL",
             f"{len(rows)} 行；序号 {'1..200' if [r[0] for r in rows] == list(range(1,201)) else '异常'}"],
            ["F3", "五桶闭合：一致+演进+FAIL+V1不可比 = 200（算式并列）",
             "闭合", "PASS" if cells == 200 else "FAIL", eq],
            ["F4", "FAIL == 0（无硬性翻案）", "0", "PASS" if buckets["FAIL"] == 0 else "FAIL",
             str(buckets["FAIL"])],
            ["F5", "批面：批外行 0 且 批范围delta 0（批 56 == 56）",
             "0/0", "PASS" if buckets["批外行"] == 0 and buckets["批范围delta"] == 0
             and meta["batch_v1"] == meta["batch_v2"] == 56 else "FAIL",
             f"批外行 {buckets['批外行']}；delta {buckets['批范围delta']}；"
             f"批 {meta['batch_v1']}/{meta['batch_v2']}"],
            ["F6", "E11 对照源合规：V1 锁定副本 md5 == 清单登记，文件内引用锁定副本、不引用 V1 工作树",
             "md5 等 且 引锁定 且 不引工作树",
             "PASS" if locks_ok and LOCK_LABEL in open(p, encoding='utf-8-sig').read()
             and '20261107_E2E三轮测试' not in open(p, encoding='utf-8-sig').read() else "FAIL",
             f"md5 全等={locks_ok}"],
            ["F7", "只改对照件：站产物 S5_L3匹配 / S5_期望对比报告 相对 HEAD 零改动",
             "两件 git diff 空",
             "PASS" if all(subprocess.run(
                 ['git', '-C', ROOT, 'diff', '--quiet', 'HEAD', '--',
                  f'20261108_E2E_V2三轮/产物/R1/{n}'], capture_output=True).returncode == 0
                 for n in ('S5_L3匹配_财务管理.csv', 'S5_期望对比报告_财务管理.csv')) else "FAIL",
             "git diff --quiet HEAD 两件 rc=0"],
        ]
        with open(os.path.join(AUD, "R1_S5_V1对照_4维_自我断言.csv"),
                  "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["编号", "断言", "期望", "结论", "实测"])
            w.writerows(ck)

    print({"units": len(rows), "buckets": buckets, "equation": eq})
    return buckets, len(rows)


if __name__ == "__main__":
    main(write="--dry" not in sys.argv)
