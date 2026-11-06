#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""断言_度量口径.py — 度量设计口径机械断言（MD 组）

运行：python3 审计/断言_度量口径.py（前置：先跑 审计/度量_契约落地.py）
产出：审计/自检结果_度量口径.json

覆盖：
MD-01 F5 智能体 CSV 列结构未变（12 列逐字）＋ 未被本任务改写（blob==e444779）
MD-02 逐智能体 token 复算 = F5 已发布值（11/11）
MD-03 双源核对差值 = 0（run 口径 == issue usage 口径）
MD-04 qc-auditor 基线 116,817,599 与占比 29.04%（本任务第一耗用方声明）
MD-05 三项超阈任务 cache_read 合计 134,564,608（33.45%）
MD-06 度量输出可 join、字段齐、状态枚举合法
MD-07 collect_f5.py 未被改写（blob==e444779）
MD-08 降幅模型算式自洽 + 仅①+②的并集降幅区间
MD-09 环节归属映射覆盖率可复算
MD-10 指标口径三问（可复采/可比较/可归因）逐条有落点
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

THIS = Path(__file__).resolve().parent
TASK = THIS.parent
REPO = THIS.parents[1]
RAW = REPO / "20261106_每周成本与用量报告" / "输入" / "raw"
F5_DIR = REPO / "20261106_每周成本与用量报告"
AGENT_CSV = F5_DIR / "产物" / "F5周报_智能体维度_2026-11-06.csv"
ISSUE_CSV = F5_DIR / "产物" / "F5周报_任务维度_2026-11-06.csv"
SUMMARY_JSON = F5_DIR / "审计" / "中间表_汇总_2026-11-06.json"
COLLECT_PY = F5_DIR / "审计" / "collect_f5.py"
BASE_COMMIT = "e444779"
DATE = "2026-11-06"

EXPECTED_COLUMNS = ["agent", "runs_total", "completed", "failed", "cancelled", "running",
                    "fail_rate", "issues", "tokens_in", "tokens_out", "cache_read", "avg_run_h"]
results = []


def check(aid, name, scope, expected_source, expected, actual, ok=None, evidence=""):
    passed = (expected == actual) if ok is None else ok
    results.append({"id": aid, "name": name, "scope": scope, "expected_source": expected_source,
                    "expected": expected, "actual": actual, "pass": bool(passed), "evidence": evidence})
    return passed


def blob(path, commit=BASE_COMMIT):
    p = subprocess.run(["git", "rev-parse", f"{commit}:{path}"], cwd=REPO, capture_output=True, text=True)
    return p.stdout.strip() if p.returncode == 0 else f"ERR:{p.stderr.strip()[:80]}"


def worktree_blob(path):
    p = subprocess.run(["git", "hash-object", str(path)], cwd=REPO, capture_output=True, text=True)
    return p.stdout.strip()


def run_rows():
    issues = json.loads((RAW / "issues_project.json").read_text(encoding="utf-8"))
    if isinstance(issues, dict):
        issues = issues["issues"]
    ident = {i["id"]: i["identifier"] for i in issues}
    rows = []
    for agent, rs in json.loads((RAW / "agent_runs.json").read_text(encoding="utf-8")).items():
        for r in rs:
            if r["issue_id"] not in ident:
                continue
            u = r.get("usage") or []
            rows.append({"agent": agent, "issue": ident[r["issue_id"]],
                         "tin": sum(m["input_tokens"] for m in u),
                         "tout": sum(m["output_tokens"] for m in u),
                         "cache": sum(m["cache_read_tokens"] for m in u)})
    return rows


def main():
    # MD-01 列结构 + 未被改写
    header = next(csv.reader(open(AGENT_CSV, encoding="utf-8-sig")))
    rel = str(AGENT_CSV.relative_to(REPO))
    same_blob = blob(rel) == worktree_blob(AGENT_CSV)
    check("MD-01", "F5 智能体维度 CSV 列结构未变且文件未被本任务改写",
          "F5周报_智能体维度_2026-11-06.csv", "equality",
          (EXPECTED_COLUMNS, True), (header, same_blob),
          evidence=f"blob@{BASE_COMMIT}={blob(rel)[:12]} 工作树={worktree_blob(AGENT_CSV)[:12]}")

    # MD-02 逐 agent 复算
    f5 = {r["agent"]: int(r["tokens_in"]) + int(r["tokens_out"]) + int(r["cache_read"])
          for r in csv.DictReader(open(AGENT_CSV, encoding="utf-8-sig"))}
    rows = run_rows()
    rec = {}
    for r in rows:
        rec[r["agent"]] = rec.get(r["agent"], 0) + r["tin"] + r["tout"] + r["cache"]
    diff = {a: (f5[a], rec.get(a, 0)) for a in f5 if f5[a] != rec.get(a, 0)}
    check("MD-02", "逐智能体 token 复算 = F5 已发布值（run 级 usage 求和）",
          "11 智能体", "equality", {}, diff, evidence=f"复算源 {RAW.name}/agent_runs.json（项目域过滤后 220 runs）")

    # MD-03 双源核对
    summ = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    run_tot = sum(rec.values())
    check("MD-03", "双源核对差值=0（run 合计 == issue usage 合计）",
          "项目域全量", "count", 0, abs(summ["usage_tok"] - run_tot),
          evidence=f'run={run_tot:,} issue_usage={summ["usage_tok"]:,}')

    # MD-04 QC 基线
    qc = f5["qc-auditor"]
    share = qc / run_tot
    check("MD-04", "qc-auditor 基线 token 与占比（第一耗用方）",
          "agent=qc-auditor", "derivation", (116817599, 0.290374),
          (qc, round(share, 6)), ok=(qc == 116817599 and round(share, 6) == 0.290374),
          evidence="F5 周报 §二 qc-auditor 6.40M in + 1.39M out + 109.03M cache")

    # MD-05 三项超阈任务
    issue_cache = {r["identifier"]: int(r["cache_read"])
                   for r in csv.DictReader(open(ISSUE_CSV, encoding="utf-8-sig"))}
    top3 = ["MUL-32", "MUL-33", "MUL-47"]
    top3_sum = sum(issue_cache[i] for i in top3)
    check("MD-05", "三项超阈任务 cache_read 合计与占比", "MUL-32/33/47", "derivation",
          (134564608, 0.334488), (top3_sum, round(top3_sum / run_tot, 6)),
          evidence=" ".join(f"{i}={issue_cache[i]:,}" for i in top3))

    # MD-06 度量输出可 join
    mp = THIS / f"度量_契约落地_{DATE}.csv"
    metrics = list(csv.DictReader(open(mp, encoding="utf-8-sig")))
    ids = [m["metric_id"] for m in metrics]
    legal = {"ok", "pending", "target"}
    bad = [m["metric_id"] for m in metrics if m["status"] not in legal or not m["recompute"]]
    cross = list(csv.DictReader(open(THIS / f"度量_契约落地_智能体×环节_{DATE}.csv", encoding="utf-8-sig")))
    cross_total = sum(int(c["tokens_total"]) for c in cross)
    check("MD-06", "度量长表字段齐/状态合法/交叉表可对回总量",
          "度量_契约落地_*.csv", "equality",
          (15, 0, run_tot), (len(metrics), len(bad), cross_total),
          evidence=f"metric_ids={','.join(ids)}; cross_rows={len(cross)}")

    # MD-07 collect_f5.py 未改
    same = blob(str(COLLECT_PY.relative_to(REPO))) == worktree_blob(COLLECT_PY)
    check("MD-07", "collect_f5.py 未被本任务改写（接 F5 只读，不改其列结构）",
          "F5 采集脚本", "equality", True, same,
          evidence=f'blob@{BASE_COMMIT}={blob(str(COLLECT_PY.relative_to(REPO)))[:12]}')

    # MD-08 模型算式自洽
    model = json.loads((THIS / f"度量_契约落地_模型_{DATE}.json").read_text(encoding="utf-8"))
    base = model["baseline"]["total_tokens"]
    bad_calc, drops = [], []
    for u in model["union_bound"]:
        s = u["qc_saving"] + u["e10_nonqc_saving"]
        if s != u["union_saving"] or abs(u["drop_pct"] - round(s / base * 100, 2)) > 0.011:
            bad_calc.append(u["id"])
        drops.append(u["drop_pct"])
    in_range = [d for d in drops if 25.0 <= d <= 40.0]
    check("MD-08", "降幅模型：并集算式自洽且仅①+②即可落 25%-40% 区间（有情景）",
          "并集 4 情景", "derivation",
          (0, True), (len(bad_calc), len(in_range) >= 1),
          evidence=f"drop_pct={drops}；QC 与非QC 在 top3 上互不相交，可加；③④贡献另计")

    # MD-08b E10 基数守卫：② 的降幅必须乘 cache_read 基数，不得乘 total 基数
    # （v1.0 必改-1：并集把 cache 降幅乘到了 non-QC 的 total token 上，虚增 0.91~1.28pp）
    b = model["baseline"]
    bad_basis = []
    for u in model["union_bound"]:
        exp = round((b["top3_issue_cache"] - b["qc_on_top3_cache"]) * u["cut"])
        if u["e10_nonqc_saving"] != exp or u.get("e10_basis") != "nonqc_on_top3_cache":
            bad_basis.append(f'{u["id"]}: {u["e10_nonqc_saving"]} != {exp}')
    check("MD-08b", "E10 降幅基数为 cache_read（qc/非qc 相交面双口径分列）",
          "模型 baseline + 并集 4 情景", "derivation",
          (36014592, 98550016, 0),
          (b.get("qc_on_top3_cache"), b.get("nonqc_on_top3_cache"), len(bad_basis)),
          evidence=f"top3 cache {b['top3_issue_cache']:,} − QC cache {b.get('qc_on_top3_cache'):,} = 非QC cache {b.get('nonqc_on_top3_cache'):,}；"
                   f"total 相交 {b.get('qc_on_top3_tokens'):,} 仅作披露、不参与乘法")

    # MD-09 映射覆盖率
    m14 = [m for m in metrics if m["metric_id"] == "M14"][0]
    mapped = float(m14["value"])
    check("MD-09", "环节归属映射覆盖率可复算（v0 标题正则）", "51 项目任务", "derivation",
          0.803922, round(mapped, 6), evidence="41/51；新任务标题带 [环节N] 前缀后应为 1.0")

    # MD-10 口径三问落点
    doc = (TASK / "产物" / "03_度量设计_契约落地_v1.md")
    txt = doc.read_text(encoding="utf-8") if doc.exists() else ""
    need = ["可复采", "可比较", "可归因", "归属边界", "回退"]
    lack = [k for k in need if k not in txt]
    check("MD-10", "度量口径三问与归属边界在文档中有落点", "产物/03 度量设计", "doc", [], lack)

    n = len(results)
    passed = sum(1 for r in results if r["pass"])
    out = {"script": "断言_度量口径.py", "contract_version": "v1.0",
           "run_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "summary": {"total": n, "pass": passed, "fail": n - passed, "pass_rate": round(passed / n, 4)},
           "assertions": results}
    p = THIS / "自检结果_度量口径.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in results:
        print(f'[{"PASS" if r["pass"] else "FAIL"}] {r["id"]:<7} {r["name"]}')
        if not r["pass"]:
            print(f'        期望={r["expected"]} 实得={r["actual"]} | {r["evidence"][:200]}')
    print(f'\n合计 {passed}/{n} PASS → {p.name}')
    return 0 if passed == n else 1


if __name__ == "__main__":
    sys.exit(main())
