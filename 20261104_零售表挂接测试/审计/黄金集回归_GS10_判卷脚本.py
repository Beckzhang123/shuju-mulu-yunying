# -*- coding: utf-8 -*-
"""
GS-10 黄金集回归·机器判卷脚本（零模型调用）
条目：零售环节5 L3匹配（2 BI）
黄金：02_产物/环节5_L3匹配_零售.csv + 02_产物/环节5_T5终审清单_零售.csv @295df0b
      （迁移后工作树对应 20261104_零售表挂接测试/产物/ 同名文件，git mv 文件名不变）
回归：本脚本同目录下 黄金集回归_GS10_回归产物_*.csv（deepseek-v4.1-flash 轮现跑）

判卷口径（三层）：
  L1 字节级 cmp：回归文件 vs 黄金工作树存档逐字节相等
  L2 逐格 diff：CSV 行列展开，逐单元格比对；diff≠0 时逐格列出（行/列/黄金值/回归值），
                 只报告不修复（差异判定权归南山）
  L3 md5 + git blob 三方：回归 md5=黄金工作树 md5；回归 git blob=黄金@295df0b blob=工作树 HEAD blob
用法：PYTHONHASHSEED=99 python3 黄金集回归_GS10_判卷脚本.py
"""
import csv
import hashlib
import os
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
GOLD_DIR = f"{REPO}/20261104_零售表挂接测试/产物"
HERE = os.path.dirname(os.path.abspath(__file__))
GOLD_COMMIT = "295df0b"
GOLD_FLAT = {
    "环节5_L3匹配_零售.csv": "02_产物/环节5_L3匹配_零售.csv",
    "环节5_T5终审清单_零售.csv": "02_产物/环节5_T5终审清单_零售.csv",
}
FILES = list(GOLD_FLAT)
fail = 0


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True).stdout.strip()


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))


for name in FILES:
    reg = f"{HERE}/黄金集回归_GS10_回归产物_{name}"
    gold = f"{GOLD_DIR}/{name}"
    print(f"\n===== {name} =====")
    if not os.path.exists(reg):
        print(f"[FAIL] 回归产物缺失: {reg}")
        fail += 1
        continue

    # L1 字节级
    with open(reg, "rb") as a, open(gold, "rb") as b:
        byte_same = a.read() == b.read()
    print(f"[L1 字节级 cmp] {'PASS' if byte_same else 'FAIL'} 回归 vs 黄金工作树存档"
          f"（{os.path.getsize(reg)} bytes）")
    fail += 0 if byte_same else 1

    # L2 逐格 diff
    R, G = read_csv(reg), read_csv(gold)
    diffs = []
    nrow = max(len(R), len(G))
    for i in range(nrow):
        r = R[i] if i < len(R) else []
        g = G[i] if i < len(G) else []
        for j in range(max(len(r), len(g))):
            rv = r[j] if j < len(r) else "<缺失行/列>"
            gv = g[j] if j < len(g) else "<缺失行/列>"
            if rv != gv:
                diffs.append((i + 1, j + 1, gv, rv))
    cells = sum(max(len(r), len(g)) for r, g in zip(R, G))
    print(f"[L2 逐格 diff] rows={len(G)}(gold)/{len(R)}(reg) cells={cells} diff={len(diffs)}")
    if diffs:
        print("  行,列,黄金值,回归值")
        for i, j, gv, rv in diffs:
            print(f"  {i},{j},{gv!r},{rv!r}")
        fail += 1
    else:
        print("  diff=0：逐格完全一致（零差异，无需南山裁定）")

    # L3 md5 + git blob 三方
    reg_md5, gold_md5 = md5(reg), md5(gold)
    reg_blob = git("hash-object", "--", reg)
    gold_blob, head_blob = git("rev-parse", f"{GOLD_COMMIT}:{GOLD_FLAT[name]}"), git("rev-parse", f"HEAD:20261104_零售表挂接测试/产物/{name}")
    md5_ok = reg_md5 == gold_md5
    blob_ok = reg_blob == gold_blob == head_blob
    print(f"[L3 md5] 回归={reg_md5} 黄金={gold_md5} {'MATCH' if md5_ok else 'MISMATCH'}")
    print(f"[L3 blob] 回归={reg_blob} 黄金@{GOLD_COMMIT}={gold_blob} HEAD={head_blob} "
          f"{'MATCH' if blob_ok else 'MISMATCH'}")
    fail += 0 if (md5_ok and blob_ok) else 1

print(f"\n===== 判卷结论：{'PASS 2/2 文件 diff=0' if fail == 0 else f'FAIL（{fail} 项不符）'} =====")
sys.exit(0 if fail == 0 else 1)
