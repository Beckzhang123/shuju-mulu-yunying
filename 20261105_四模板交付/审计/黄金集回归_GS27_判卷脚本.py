# -*- coding: utf-8 -*-
"""GS-27 黄金集回归判卷：四模板冒烟六产物 回归产物 vs 黄金@7768cf9 vs 工作树存档 三方 md5 + 字节级 diff
口径：派发 P3（零模型调用）；diff 列逐件（行/列不适用——六件为整件字节比对）。
用法：python3 黄金集回归_GS27_判卷脚本.py
"""
import csv, hashlib, os, subprocess

ROOT = "/home/knodo/catalog-workspace"
BASELINE = "7768cf9"
GOLD = "20261105_四模板交付/产物/冒烟"
OUT = "20261105_四模板交付/审计/黄金集回归_GS27_回归产物"
FILES = ["①数据资产盘点_输入_填充.xlsx", "②L3变更申请.xlsx", "③L4L5变更申请.xlsx",
         "④业务表挂载目录输入.xlsx", "填写说明.md", "暂缓清单.csv"]

def md5b(b): return hashlib.md5(b).hexdigest()

rows, all_eq = [], True
for f in FILES:
    blob = subprocess.run(["git", "-C", ROOT, "show", f"{BASELINE}:{GOLD}/{f}"],
                          capture_output=True, check=True).stdout
    golden = open(os.path.join(ROOT, GOLD, f), "rb").read()
    rerun = open(os.path.join(ROOT, OUT, f), "rb").read()
    m_blob, m_gold, m_run = md5b(blob), md5b(golden), md5b(rerun)
    eq = (m_blob == m_gold == m_run) and (blob == golden == rerun)
    all_eq &= eq
    rows.append([f, m_run, m_blob, m_gold, "0" if rerun == golden else "1", "PASS" if eq else "FAIL"])
    print(f"{f}\trerun={m_run}\tblob@{BASELINE}={m_blob}\tworktree={m_gold}\tbyte-diff={'0' if rerun==golden else 'non-zero'}\t{'PASS' if eq else 'FAIL'}")

with open(os.path.join(ROOT, OUT, "..", "黄金集回归_GS27_判卷记录.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["产物", "回归md5", f"git-blob@{BASELINE}", "工作树存档md5", "字节diff", "判定"]); w.writerows(rows)
print("VERDICT:", "PASS 6/6 diff=0" if all_eq else "FAIL")
