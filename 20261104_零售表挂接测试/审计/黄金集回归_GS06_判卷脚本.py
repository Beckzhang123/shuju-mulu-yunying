# -*- coding: utf-8 -*-
"""
GS-06 黄金集回归机器判卷（零模型调用）
回归产物 vs 黄金@3236c3f 逐格 diff ＋ md5 三方一致。
判卷口径：逐格字符串严格相等（不做空白/措辞归一）；表头+行序+单元格全等才计 diff=0。
"""
import csv
import hashlib
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
GOLD = f"{REPO}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv"
REG = f"{REPO}/20261104_零售表挂接测试/审计/黄金集回归_GS06_回归产物_环节3-4_表画像_零售.csv"
GOLD_COMMIT = "3236c3f"
GOLD_OLD_PATH = "02_产物/环节3-4_表画像_零售.csv"


def md5_file(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def md5_blob(commit, path):
    data = subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"],
                          capture_output=True).stdout
    return hashlib.md5(data).hexdigest()


def load(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


def main():
    gold, reg = load(GOLD), load(REG)
    diffs = []
    if gold[0] != reg[0]:
        diffs.append(("表头", "", "", gold[0], reg[0]))
    gh, rh = gold[0], reg[0]
    gbody, rbody = gold[1:], reg[1:]
    n = max(len(gbody), len(rbody))
    for i in range(n):
        if i >= len(gbody):
            diffs.append((f"行{i+2}", "整行", "", "无", rbody[i]))
            continue
        if i >= len(rbody):
            diffs.append((f"行{i+2}", "整行", "", gbody[i], "无"))
            continue
        for j, col in enumerate(gh):
            gv = gbody[i][j] if j < len(gbody[i]) else "<缺列>"
            rv = rbody[i][j] if j < len(rbody[i]) else "<缺列>"
            if gv != rv:
                diffs.append((f"行{i+2}", col, gbody[i][0], gv, rv))

    md5_reg = md5_file(REG)
    md5_gold_worktree = md5_file(GOLD)
    md5_gold_blob = md5_blob(GOLD_COMMIT, GOLD_OLD_PATH)

    print(f"黄金行数(含表头)={len(gold)} 回归行数(含表头)={len(reg)}")
    print(f"diff={len(diffs)}格 / 比较{len(gbody)}行×{len(gh)}列")
    print(f"md5 回归工作树={md5_reg}")
    print(f"md5 黄金工作树={md5_gold_worktree}")
    print(f"md5 黄金blob@{GOLD_COMMIT}={md5_gold_blob}")
    print(f"黄金工作树 vs 黄金blob@基线: {'MATCH' if md5_gold_worktree == md5_gold_blob else 'DIFF'}")
    if diffs:
        print("\n--- 差异明细 ---")
        for row, col, tbl, gv, rv in diffs:
            print(f"{row} | {tbl} | {col}\n  黄金: {gv!r}\n  回归: {rv!r}")
    else:
        print("逐格 diff=0：回归产物与黄金@基线完全一致（表头/行序/单元格）")


if __name__ == "__main__":
    main()
