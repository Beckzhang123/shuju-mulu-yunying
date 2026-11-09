# -*- coding: utf-8 -*-
"""MUL-152 恒真断言注入实证（qc-auditor 独立复现，非采信队长脚本）
基线 1817fb3。做法：在临时 git worktree(1817fb3) 的副本里把输入件
字段中名/表中文名 整列改成同一纯名（制造 1377 行重名），重跑交付脚本，
读自证件 A7-A17 结论是否仍全 PASS。
可复跑：python3 03_审计/qc152_恒真断言注入实证_1817fb3.py
判据：若破坏后实测值全变而结论仍 PASS → 该断言恒真（R-2 违反）。
"""
import csv, io, os, shutil, subprocess, sys, tempfile, hashlib
from pathlib import Path
import openpyxl

REPO = Path("/home/knodo/catalog-workspace")
BASE = "1817fb3"
TASKNAME = "20261109_第2.1批_零售ISP挂载"
COLS = ["A7","A8","A9","A10","A11","A12","A14","A17"]

tmp = Path(tempfile.mkdtemp(prefix="qc152_inj_")) / "wt"
subprocess.run(["git","worktree","add","--detach",str(tmp),BASE,"-q"], cwd=REPO, check=True)
task = tmp / TASKNAME

def read_self():
    rows = list(csv.DictReader(open(task/"审计"/"S1_自证件_快速版.csv", encoding="utf-8-sig")))
    return {r["断言ID"]: (r["结论"], r["实测"]) for r in rows}

before = read_self()

xlsx = task/"输入"/"需要挂载的表20261109_第2.1批.xlsx"
wb = openpyxl.load_workbook(xlsx); ws = wb["Sheet1"]
h = [c.value for c in ws[1]]
ic, it = h.index("字段中名")+1, h.index("表中文名")+1
for r in range(2, ws.max_row+1):
    ws.cell(r, ic).value = "统一名称"
    ws.cell(r, it).value = "统一表名"
wb.save(xlsx)

run = subprocess.run([sys.executable, str(task/"审计"/"S1_执行脚本.py")],
                     cwd=str(tmp), capture_output=True, text=True)
after = read_self()

print(f"破坏后输入件 md5 = {hashlib.md5(xlsx.read_bytes()).hexdigest()}")
print(f"重跑 exit = {run.returncode}\n")
print(f"{'断言':<5}{'原结论':<7}{'破坏后结论':<10}{'原实测':<34}{'破坏后实测'}")
print("-"*110)
flipped = []
for a in COLS:
    b, f = before.get(a, ("-","-")), after.get(a, ("-","-"))
    mark = ""
    if b[0] == "PASS" and f[0] == "PASS" and b[1] != f[1]:
        mark = "  ← 恒真（实测翻盘仍 PASS）"
        flipped.append(a)
    print(f"{a:<5}{b[0]:<7}{f[0]:<10}{b[1][:32]:<34}{f[1][:32]}{mark}")
print("-"*110)
print(f"默认恒真断言 = {len(flipped)}/{len(COLS)}: {flipped}")
allp = [a for a in after if after[a][0] == "PASS"]
print(f"破坏后仍 PASS 的断言 = {len(allp)}/{len(after)}: {sorted(allp)}")
print(f"破坏后 FAIL = {[(a, after[a][1]) for a in after if after[a][0] != 'PASS']}")
shutil.rmtree(tmp.parent, ignore_errors=True)
