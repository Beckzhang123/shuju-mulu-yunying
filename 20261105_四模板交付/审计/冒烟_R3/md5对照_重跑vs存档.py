# -*- coding: utf-8 -*-
"""MUL-76 冒烟R3·六产物 md5 对照（重跑 vs MUL-46 存档@7768cf9）
存档md5＝git show 7768cf9:<路径> 流式复算（blob 级独立取证，不依赖工作树副本）；
另附工作树存档md5＝交付后末次复算，自证重跑全程未触碰存档目录。
全等=零漂移 PASS；任一不等=FAIL 非零退出（禁擅改存档，升级 @catalog-lead）。
"""
import csv, hashlib, subprocess, sys

REPO = "/home/knodo/catalog-workspace"
RERUN = f"{REPO}/20261105_四模板交付/审计/冒烟_R3/重跑输出"
ARCH_DIR = "20261105_四模板交付/产物/冒烟"
ARCH_COMMIT = "7768cf9"
SIX = ["①数据资产盘点_输入_填充.xlsx", "②L3变更申请.xlsx", "③L4L5变更申请.xlsx",
       "④业务表挂载目录输入.xlsx", "暂缓清单.csv", "填写说明.md"]

def md5_file(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()

def md5_blob(commit, path):
    h = hashlib.md5()
    r = subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"],
                       capture_output=True, check=True)
    h.update(r.stdout)
    return h.hexdigest()

rows, n_eq = [], 0
for name in SIX:
    m_run = md5_file(f"{RERUN}/{name}")
    m_arc = md5_blob(ARCH_COMMIT, f"{ARCH_DIR}/{name}")
    m_wt = md5_file(f"{REPO}/{ARCH_DIR}/{name}")
    eq = m_run == m_arc == m_wt
    n_eq += eq
    rows.append([name, m_run, m_arc, m_wt, "零漂移·三方一致" if eq else "漂移!!"])

out_csv = f"{REPO}/20261105_四模板交付/审计/冒烟_R3/md5对照表_重跑vs7768cf9.csv"
with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["产物", "重跑md5（审计/冒烟_R3/重跑输出/）",
                "存档md5（git show 7768cf9 复算）", "工作树存档md5（末次自证）", "结论"])
    w.writerows(rows)
    w.writerow(["合计", f"{n_eq}/6", ARCH_COMMIT, "存档目录全程未写", "全等=零漂移 PASS" if n_eq == 6 else "FAIL·禁擅改存档·升级@catalog-lead"])
print(f"MD5-COMPARE {n_eq}/6 eq; details in {out_csv}")
for r in rows:
    print(("EQ " if r[4].startswith("零漂移") else "NEQ") , r[0], r[1])
sys.exit(0 if n_eq == 6 else 1)
