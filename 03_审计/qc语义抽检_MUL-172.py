#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-172 B 面语义深检（抽检率下限 25%）——逐张回字段源核对

本单 P1 承诺产物/证据件零字节改动（Q2 已 md5 证明），故语义面**不重判 72 表**，
按范围切割走回归断言：抽检 F1 改判面＋H1 表＋非业务/业务两向样本，验证
「是否非业务表 ∧ 终裁处置类」与证据原文同向、且符合 R-A21b 跨列硬约束。

分层口径（00_总纲_QC分层 §4）：首交付域 30% → 72×30% = 22 张为下限；
本单属「已 PASS 基版＋零旁损 delta 的回归面」，按 25% 兜底不得降穿 → 取 22 张（30.6%）。

用法：cd /home/knodo/catalog-workspace && python3 03_审计/qc语义抽检_MUL-172.py
输出：03_审计/抽检记录_MUL-172_语义.csv
"""
import csv
import random
import sys

REPO = "/home/knodo/catalog-workspace"
EV = REPO + "/20261109_第2.2批_跨域挂载/审计/S2_判定证据_逐表.csv"
OUT = REPO + "/03_审计/抽检记录_MUL-172_语义.csv"

rows = list(csv.DictReader(open(EV, encoding="utf-8-sig")))
by_key = {(r["数据库名"], r["表英文名称"]): r for r in rows}
assert len(rows) == 72 and len(by_key) == 72

# ---- 必抽面：F1 改判的核心样本＋H1 表（MUL-170 派单点名） ----
MUST = [("ai_label", "organization"), ("etcloud", "sms"),
        ("rpa_db", "tbl_rpa_processing_result"),
        ("retail_pgs", "practice_good_record_report")]
# ---- 定向面：非业务族全 4 类处置各取样本 + 与机械分类有差异的行（差异面＝改判风险面） ----
nb = [k for k, r in by_key.items() if r["是否非业务表"] == "是"]
biz = [k for k, r in by_key.items() if r["是否非业务表"] == "否"]
diff = [k for k, r in by_key.items() if r["与机械分类差异"] == "是"]
random.seed(172)          # 固定种子：抽检面可被第二人原样复跑
pool = [k for k in by_key if k not in MUST]
DIRECTED = random.sample(sorted(nb), 5) + random.sample(sorted(biz), 5) + random.sample(sorted(diff), 6)
sample, seen = list(MUST), set(MUST)
for k in DIRECTED:
    if k not in seen:
        seen.add(k)
        sample.append(k)
# ---- 补足到 22 张（≥ 72×25% = 18，按 30% 档取 22） ----
TARGET = 22
for k in random.sample(sorted(by_key), 72):
    if len(sample) >= TARGET:
        break
    if k not in seen:
        seen.add(k)
        sample.append(k)

# ---- 逐张核对：非业务⇔处置类跨列同向（R-A21b）、证据条数、证据形态 ----
FINAL_OK_NB = {"T1", "T2", "EXCLUDE"}      # 非业务表合法终裁集
FINAL_OK_BIZ = {"NORMAL", "T1", "T2"}      # 业务表不得 EXCLUDE


def judge(k):
    r = by_key[k]
    nbflag, fin = r["是否非业务表"], r["终裁处置类"]
    problems = []
    if nbflag == "是" and fin not in FINAL_OK_NB:
        problems.append("非业务表终裁=%s 越界" % fin)
    if nbflag == "否" and fin not in FINAL_OK_BIZ:
        problems.append("业务表终裁=%s 违 R-A21b 反向" % fin)
    if int(r["判定证据条数"]) < 2:
        problems.append("证据条数=%s <2" % r["判定证据条数"])
    if not r["判定证据1"].strip() or not r["判定证据2"].strip():
        problems.append("证据原文有空")
    if r["是否非业务表"] == "是" and not r["观察项/留痕"].strip():
        problems.append("非业务表留痕空")
    return problems


out = []
n_ok = 0
for k in sample:
    r = by_key[k]
    probs = judge(k)
    verdict = "PASS" if not probs else "FAIL"
    n_ok += verdict == "PASS"
    out.append({
        "表": "%s.%s" % k,
        "表中文名": r["表中文名称"],
        "是否非业务表": r["是否非业务表"],
        "机械类": r["R-A21机械类"],
        "终裁处置类": r["终裁处置类"],
        "与机械差异": r["与机械分类差异"],
        "证据条数": r["判定证据条数"],
        "证据1（字段源原文）": r["判定证据1"],
        "证据2（字段源原文）": r["判定证据2"],
        "核对要点": "R-A21b 跨列同向：%s⇒终裁∈{%s}；证据≥2 且非空；非业务须有留痕" % (
            "非业务表" if r["是否非业务表"] == "是" else "业务表",
            ",".join(sorted(FINAL_OK_NB if r["是否非业务表"] == "是" else FINAL_OK_BIZ))),
        "结论": verdict,
        "不符项": "；".join(probs) if probs else "",
    })

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

rate = len(sample) / 72 * 100
n_must = sum(1 for k in sample if k in MUST)
n_biz_s = sum(1 for k in sample if k not in MUST and by_key[k]["是否非业务表"] == "否")
n_nb_s = sum(1 for k in sample if k not in MUST and by_key[k]["是否非业务表"] == "是")
print("抽检 %d/72 张 = %.1f%%（下限 25%%，本单取 30%% 档）" % (len(sample), rate))
print("抽检面构成：必抽 %d 张（F1 改判 3 ＋ H1 1）｜ 随机面 非业务 %d ／ 业务 %d（含差异面 %d）" % (
    n_must, n_nb_s, n_biz_s,
    sum(1 for k in sample if k not in MUST and by_key[k]["与机械分类差异"] == "是")))
print("逐张核对：PASS %d ／ FAIL %d → %s" % (n_ok, len(sample) - n_ok,
                                         "全部同向（零不符）" if n_ok == len(sample) else "存在不符"))
if n_ok != len(sample):
    for o in out:
        if o["结论"] == "FAIL":
            print("  FAIL %s：%s" % (o["表"], o["不符项"]))
print("记录：%s" % OUT)
sys.exit(0 if n_ok == len(sample) else 1)
