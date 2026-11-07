# -*- coding: utf-8 -*-
"""R1-S6 期望值独立复算（E2E-V2 · 承 S5 三权分立）
只读原始输入，产出与产物分文件的期望面。运行期禁止读取 产物/R1/S6_*（open 钩子硬闸）。
修复 V1 R1-S6 缺陷：①人工判据角色逐行披露 ②BASIC_ID 披露句逐行可验证（不再对不适用行套用）。
输入基线：S5 审校件 @79f2240；S3-4 @13f09be；批清单 @c6d34cb；规则 K16@49db911。
"""
import builtins
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R1"
AUD = f"{TASK}/审计/R1"
BASE_S5 = "79f2240"
BASE_S34 = "13f09be"
BASE_BATCH = "c6d34cb"
MOUNT_XLSX = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"

_BLOCKED = []
_ORIG = builtins.open


def _guard(file, mode="r", *a, **kw):
    p = os.path.abspath(str(file))
    if os.path.abspath(PROD) in p and re.search(r"[/\\]S6_", p):
        _BLOCKED.append(p)
        raise RuntimeError(f"期望复算禁读产物（防回填）：{p}")
    return _ORIG(file, mode, *a, **kw)


builtins.open = _guard
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


for rel, commit in [("产物/R1/S5_L3匹配_财务管理.csv", BASE_S5), ("产物/R1/S5_键索引_财务管理.csv", BASE_S5),
                    ("产物/R1/S34_L4归并表_财务管理.csv", BASE_S34),
                    ("产物/R1/S12_画像_财务管理.csv", BASE_S34),
                    ("产物/R1/S12_补全面_财务管理.csv", BASE_S34),
                    ("输入/R1_批清单.csv", BASE_BATCH)]:
    d = git("diff", "--quiet", commit, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "A0", f"输入基线 @{commit} 零漂移：{rel}")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
s5 = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
batch = list(csv.DictReader(open(f"{TASK}/输入/R1_批清单.csv", encoding="utf-8-sig")))
fld = collections.defaultdict(set)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    fld[(r["表名"].strip(), r["数据库名"].strip())].add(r["字段英文名"].strip().lower())

check(len(prof) == 56 and len(s34) == 56 and len(batch) == 56, "A1",
      f"画像/S34/批清单 各 56 行（{len(prof)}/{len(s34)}/{len(batch)}）")

L4 = {(r["表英文名称"], r["数据库名"]): r["归属候选L4"] for r in s34}
ROLE = {(r["表英文名称"], r["数据库名"]): r["内容角色"] for r in s34}
HUM = {(r["表英文名称"], r["数据库名"]): (r["人工判据标记"] == "人工判据") for r in s34}
DEC = {(r["表英文名称"], r["数据库名"]): r["决策（三选一）"] for r in s34}

# S5 簇 → 表级 L3/通道
L3T, CHT = {}, {}
for r in s5:
    s = re.sub(r"^\s*\d+\s*表[：:]\s*", "", r["物理表（表名@库）"]).strip()
    for x in re.split(r"[、,，;；]", s):
        if "@" not in x:
            continue
        t, db = x.strip().split("@")
        L3T[(t.strip(), db.strip())] = r["匹配结论L3对象"]
        CHT[(t.strip(), db.strip())] = r["匹配通道"]
check(len(L3T) == 56, "A2", f"S5 簇展开到表级 56 键（{len(L3T)}）")

# 挂载域环节8 人工裁决源行计数
wb = openpyxl.load_workbook(MOUNT_XLSX, read_only=True)
ws = wb["人工裁决"]
h = [str(x) for x in next(ws.iter_rows(values_only=True))]
mrow = [dict(zip(h, [str(v).strip() if v is not None else "" for v in r])) for r in ws.iter_rows(values_only=True)]
wb.close()
RUL = collections.Counter((r["库名"].lower(), r["表名"].lower()) for r in mrow)
check(len(mrow) > 0, "A3", f"挂载域环节8 人工裁决源行装载 {len(mrow)} 行")

ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    l3 = L3T[k]
    l4 = L4[k]
    path = f"财务管理/费用管理/{l3}"
    sug = f"复核确认后挂接至L4「{l4}」（新建候选，待数据 Owner 审批）"
    n = RUL.get((db.lower(), t.lower()), 0)
    pre = f"挂载域环节8 人工裁决（{n} 源行：人工裁决·无候选·最高0分）"
    bid = any("basic_id" in x for x in fld.get(k, ()))
    role_tag = "人工判据（S3-4 人工裁定，非机器判定）" if HUM[k] else "机器判定"
    role_ev = (f"BASIC_ID={'是' if bid else '否'}；本行判据来源={role_tag}；"
               + ("basic_id 证据成立（本表含 BASIC_ID 字段）" if bid else "本表无 BASIC_ID 字段，不作 basic_id 证据引用"))
    for item, val in [("表中文名", cn), ("候选L4", l4), ("候选L4路径", path),
                      ("命中通道", "链承接（环节7 属性级归属）"), ("建议", sug), ("同名预检", pre),
                      ("判定角色", role_tag), ("角色证据", role_ev)]:
        ROWS.append([i, f"{db}.{t}", t, db, item, val])

check(len(ROWS) == 56 * 8, "A4", f"期望面 {len(ROWS)} 行 = 56 表 × 8 项")
check(not _BLOCKED, "A5", f"防回填硬闸：读取产物 S6_* 次数={len(_BLOCKED)}（必须 0）")
n_hum = sum(1 for p in prof if HUM[(p["表英文名称"], p["数据库名"].strip())])
check(n_hum == 10, "A6", f"人工判据行 {n_hum}（必须 10，与 QC A7 覆盖面一致）")
n_rep_bid = sum(1 for p in prof if ROLE[(p["表英文名称"], p["数据库名"].strip())] == "报表观测"
                and any("basic_id" in x for x in fld[(p["表英文名称"], p["数据库名"].strip())]))
check(n_rep_bid == 15, "A7", f"报表观测 20 表中含 BASIC_ID {n_rep_bid} 表（15/20，逐行分述）")

OUT = f"{AUD}/R1_S6_期望值独立复算.csv"
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "键", "表名", "库名", "比对项", "期望值"])
    w.writerows(ROWS)
with open(f"{AUD}/R1_S6_期望值复算_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n期望面断言 {len(CHECKS)}，FAIL {len(bad)}; md5={md5(OUT)[:8]}")
sys.exit(1 if bad else 0)
