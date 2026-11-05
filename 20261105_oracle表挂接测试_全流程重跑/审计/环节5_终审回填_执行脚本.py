# -*- coding: utf-8 -*-
"""环节5 人工裁决回填（幂等）：MUL-20 挂起清单45行经南山2026-11-05审核通过，终审标记列盖章。

触发：MUL-20 评论 01a1aa30（南山：「同意，审核通过」，2026-11-05T05:30:39Z），
批准对象＝环节5挂起清单登记的45行挂靠/沿用候选（见评论 01a1aa2c）。
本脚本只追加「终审标记（人工确认项）」列的裁决章，其余全列零旁损（断言B4可失败式）；
产物主表仍由 环节5_L3匹配_oracle_执行脚本.py 幂等再生，复跑后须重跑本脚本回填（见审计说明·复跑说明）。
"""
import csv
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # 工程仓库根
TASK = ROOT / "20261105_oracle表挂接测试_全流程重跑"
CSV_PATH = TASK / "产物" / "环节5_L3匹配_oracle.csv"
REC_PATH = TASK / "审计" / "自检记录_环节5_终审回填_oracle.csv"
T5_PATH = TASK / "产物" / "环节5_T5终审清单_oracle.csv"

PENDING_MARK = "已登记MUL-20挂起清单"
STAMP = "；人工已确认（南山 2026-11-05「同意，审核通过」·MUL-20评论01a1aa30）"
COL = "终审标记（人工确认项）"

results = []


def check(aid, ok, msg):
    results.append((aid, "PASS" if ok else "FAIL", msg))
    if not ok:
        for r in results:
            print(*r, sep=",")
        sys.exit(f"断言 {aid} 失败：{msg}")


rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
fields = list(rows[0].keys())
before = [dict(r) for r in rows]

# B1 主表行数守恒
check("B1", len(rows) == 52, f"主表52行实测{len(rows)}")

# B2 挂起登记行=45（幂等：重复运行时仍为45，其中已盖章45）
pending = [r for r in rows if PENDING_MARK in r[COL]]
check("B2", len(pending) == 45, f"挂起登记行45实测{len(pending)}")

# B3 盖章行通道构成＝T1×42/T4×3，且仅落在这两类
stamped0 = [r for r in rows if STAMP in r[COL]]
ch = Counter(r["匹配通道"] for r in pending)
check(
    "B3",
    ch == Counter({"T1挂靠既有对象": 42, "T4疑似沿用既有L3": 3})
    and all(r["匹配通道"] in ("T1挂靠既有对象", "T4疑似沿用既有L3") for r in pending),
    f"45行通道构成{dict(ch)}",
)

# 回填：仅pending行、原值为前缀、单次盖章（幂等）
for r in pending:
    if STAMP not in r[COL]:
        r[COL] = r[COL] + STAMP

# B4 全列零旁损：除终审标记列外逐格相等；非挂起行7行终审标记原样
diff_cols = {
    (i, c)
    for i, (a, b) in enumerate(zip(before, rows))
    for c in fields
    if a[c] != b[c] and c != COL
}
untouched = [b for b in before if PENDING_MARK not in b[COL]]
check(
    "B4",
    not diff_cols and len(untouched) == 7
    and all(b[COL] == r[COL] for b, r in zip(untouched, [x for x in rows if PENDING_MARK not in x[COL]])),
    f"非终审列diff={len(diff_cols)}处；非挂起行{len(untouched)}",
)

# B5 盖章完整性：45行均含章、原值为新值前缀、章仅一次
ok5 = all(
    STAMP in r[COL] and r[COL].count(STAMP) == 1 and r[COL].replace(STAMP, "") in before[i][COL]
    for i, r in enumerate(rows)
    if PENDING_MARK in r[COL]
)
check("B5", ok5, "45行盖章且原值前缀保持")

# B6 T5清单仍0候选（人工裁决不产生T5）
t5 = list(csv.reader(open(T5_PATH, encoding="utf-8")))
check("B6", len(t5) == 1, f"T5终审清单仅表头实测{len(t5)}行")

# 写回（csv全量再生，utf-8无BOM，与主表既有编码一致）
with open(CSV_PATH, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)

# B7 落盘回读核验：52行、盖章45、与内存一致
rr = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
check(
    "B7",
    len(rr) == 52 and sum(STAMP in r[COL] for r in rr) == 45 and rr == rows,
    "落盘回读一致",
)

# B8 自检记录落盘
with open(REC_PATH, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(results)
check("B8", len(results) >= 7, f"自检记录{len(results)}项")

print(f"回填完成：45行盖章，断言 {len(results)}/{len(results)} PASS → {REC_PATH.relative_to(ROOT)}")
