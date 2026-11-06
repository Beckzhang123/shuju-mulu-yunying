#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""F5 成本周报·聚合脚本（MUL-84 首期 2026-11-06）

从 输入/raw/ 读采集快照 → 产物/周报 md+csv、审计/中间表。可独立复跑（python3 审计/aggregate_f5.py）。

口径（与周报正文一致）：
- 日界=北京时间（UTC+8）；报告期=项目存续全量（2026-11-04 00:00 CST 起）至数据快照点。
- runs=multica agent tasks 运行记录；任务=issue；token=runs.usage 与 issue usage 双源交叉核对。
- 调用量：平台 CLI 不暴露原生模型调用次数；以 runs 为可复采口径，按 11-05 实证锚点
  （6,692 调用/164 runs ≈ 41 调用/run，V2.3 归因基线）折算估算值，仅用于阈值对照。
- σ：总体标准差（n=3，首期基线窗口，数学上 |z|≤(n-1)/√n≈1.15 → σ 分档仅记录不触发，
  与手册 F6「前 30 天仅记录建基线」一致）。
"""
import collections
import csv
import json
import statistics
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT / "20261106_每周成本与用量报告"
RAW, OUT, AUD = TASK / "输入" / "raw", TASK / "产物", TASK / "审计"
CST = timezone(timedelta(hours=8))
CALLS_PER_RUN = 41  # 11-05 实证锚点（V2.3：6,692 调用/164 runs）
CACHE_ALERT = 30_000_000
DAILY_CALL_ALERT = 1_500

issues = {i["id"]: i for i in json.loads((RAW / "issues_project.json").read_text())}
agents = {a["id"]: a["name"] for a in json.loads((RAW / "agents.json").read_text())}
usage = json.loads((RAW / "issue_usage.json").read_text())
agent_runs = json.loads((RAW / "agent_runs.json").read_text())
rt_usage = json.loads((RAW / "runtime_usage_30d.json").read_text())
rt_activity = json.loads((RAW / "runtime_activity_today.json").read_text())


def dt(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else None


def day(ts):
    return dt(ts).astimezone(CST).date().isoformat() if ts else None


# ---------- 扁平化运行记录（项目域 + 舰队） ----------
proj, fleet = [], []
for name, rs in agent_runs.items():
    for r in rs:
        rec = {
            "agent": name, "issue": r["issue_id"], "status": r["status"],
            "created": r["created_at"], "completed": r["completed_at"],
            "tokens_in": 0, "tokens_out": 0, "cache_read": 0, "cache_write": 0,
        }
        for m in r.get("usage") or []:
            rec["tokens_in"] += m["input_tokens"]
            rec["tokens_out"] += m["output_tokens"]
            rec["cache_read"] += m["cache_read_tokens"]
            rec["cache_write"] += m["cache_write_tokens"]
        fleet.append(rec)
        if r["issue_id"] in issues:
            proj.append(rec)

snapshot = max([r["completed"] or r["created"] for r in fleet])
snap_day = day(snapshot)
DAYS = sorted({day(r["created"]) for r in fleet})

# ---------- ① 日维度 ----------
daily = {}
for d in DAYS:
    daily[d] = {"runs_proj": 0, "runs_fleet": 0, "failed": 0, "cancelled": 0,
                "running": 0, "tin": 0, "tout": 0, "tcache": 0}
for r in fleet:
    d = day(r["created"])
    daily[d]["runs_fleet"] += 1
    if r["status"] == "running":
        daily[d]["running"] += 1
    elif r["status"] == "failed":
        daily[d]["failed"] += 1
    elif r["status"] == "cancelled":
        daily[d]["cancelled"] += 1
for r in proj:
    d = day(r["created"])
    if r["status"] != "running":
        daily[d]["runs_proj"] += 1
    d_end = day(r["completed"] or r["created"])
    daily[d_end]["tin"] += r["tokens_in"]
    daily[d_end]["tout"] += r["tokens_out"]
    daily[d_end]["tcache"] += r["cache_read"]

# ---------- ② 任务交付耗时（issue created→done，done=其 runs 最晚 completed_at） ----------
by_issue = collections.defaultdict(list)
for r in proj:
    by_issue[r["issue"]].append(r)
deliveries = []  # (done_day, identifier, hours)
for iid, rs in by_issue.items():
    it = issues[iid]
    if it["status"] != "done":
        continue
    comps = [dt(r["completed"]) for r in rs if r["completed"]]
    if not comps:
        continue
    done = max(comps)
    h = (done - dt(it["created_at"])).total_seconds() / 3600
    deliveries.append((day(done.isoformat()), it["identifier"], h))
deliv_by_day = collections.defaultdict(list)
for d, ident, h in deliveries:
    deliv_by_day[d].append(h)

# ---------- ③ 智能体维度 ----------
agent_rows = []
for name in sorted({r["agent"] for r in proj}):
    rs = [r for r in proj if r["agent"] == name]
    term = [r for r in rs if r["status"] in ("completed", "failed")]
    durs = [(dt(r["completed"]) - dt(r["created"])).total_seconds() / 3600
            for r in rs if r["completed"]]
    agent_rows.append({
        "agent": name,
        "runs_total": len(rs),
        "completed": sum(1 for r in rs if r["status"] == "completed"),
        "failed": sum(1 for r in rs if r["status"] == "failed"),
        "cancelled": sum(1 for r in rs if r["status"] == "cancelled"),
        "running": sum(1 for r in rs if r["status"] == "running"),
        "fail_rate": (sum(1 for r in rs if r["status"] == "failed") / len(term)) if term else 0.0,
        "issues": len({r["issue"] for r in rs}),
        "tokens_in": sum(r["tokens_in"] for r in rs),
        "tokens_out": sum(r["tokens_out"] for r in rs),
        "cache_read": sum(r["cache_read"] for r in rs),
        "avg_run_h": round(statistics.mean(durs), 2) if durs else 0.0,
    })
agent_rows.sort(key=lambda x: -(x["tokens_in"] + x["tokens_out"] + x["cache_read"]))

# ---------- ④ 任务维度（usage 双源） ----------
issue_rows = []
for ident, u in usage.items():
    it = next(i for i in issues.values() if i["identifier"] == ident)
    rs = by_issue.get(it["id"], [])
    done_h = ""
    comps = [dt(r["completed"]) for r in rs if r["completed"]]
    if it["status"] == "done" and comps:
        done_h = round((max(comps) - dt(it["created_at"])).total_seconds() / 3600, 1)
    issue_rows.append({
        "identifier": ident, "title": it["title"], "status": it["status"],
        "assignee": agents.get(it["assignee_id"], it["assignee_id"]),
        "created": it["created_at"][:10], "runs": u["task_count"],
        "tokens_in": u["total_input_tokens"], "tokens_out": u["total_output_tokens"],
        "cache_read": u["total_cache_read_tokens"],
        "done_h": done_h,
        "cache_alert": "Y" if u["total_cache_read_tokens"] > CACHE_ALERT else "",
    })
issue_rows.sort(key=lambda x: -x["cache_read"])

# ---------- ⑤ σ 判带（四指标，逐日 z，n=3 基线窗口） ----------
def zseries(vals):
    mu = statistics.mean(vals)
    sd = statistics.pstdev(vals)
    return mu, sd, [((v - mu) / sd if sd else 0.0) for v in vals]

fail_rate_day = {}
for d in DAYS:
    dd = daily[d]
    term = dd["runs_fleet"] - dd["running"]
    fail_rate_day[d] = dd["failed"] / term if term else 0.0

indicators = {
    "日模型调用量(runs口径)": ([daily[d]["runs_fleet"] for d in DAYS], "runs"),
    "日 token 消耗(项目域, 含cache_read)": ([daily[d]["tin"] + daily[d]["tout"] + daily[d]["tcache"] for d in DAYS], "tok"),
    "任务 FAIL 率(舰队终态)": ([fail_rate_day[d] for d in DAYS], "pct"),
    "平均交付耗时(h, 当日完结任务)": ([statistics.mean(deliv_by_day[d]) if deliv_by_day.get(d) else 0.0 for d in DAYS], "h"),
}
sigma_rows = []
for name, (vals, unit) in indicators.items():
    mu, sd, zs = zseries(vals)
    for d, v, z in zip(DAYS, vals, zs):
        band = "1σ(记录)" if abs(z) <= 1 else ("2σ" if abs(z) <= 2 else "3σ")
        sigma_rows.append({"indicator": name, "day": d, "value": round(v, 4),
                           "mean": round(mu, 4), "sigma": round(sd, 4),
                           "z": round(z, 3), "band": band})

# ---------- ⑥ 硬阈值异常 ----------
cache_hits = [r for r in issue_rows if r["cache_alert"] == "Y"]
call_hits = []
for d in DAYS:
    est = daily[d]["runs_fleet"] * CALLS_PER_RUN
    if est > DAILY_CALL_ALERT:
        call_hits.append({"day": d, "runs_fleet": daily[d]["runs_fleet"], "est_calls": est})

# ---------- ⑦ 派发→首产物（代理口径：议题创建→该议题首个完成 run） ----------
first_run_h = []
for iid, rs in by_issue.items():
    comps = sorted(dt(r["completed"]) for r in rs if r["completed"])
    if comps:
        first_run_h.append((comps[0] - dt(issues[iid]["created_at"])).total_seconds() / 3600)
first_run_stat = {
    "n_issues": len(first_run_h),
    "mean_h": round(statistics.mean(first_run_h), 2),
    "median_h": round(statistics.median(first_run_h), 2),
    "max_h": round(max(first_run_h), 2),
}

# ---------- 写 CSV ----------
def wcsv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

wcsv(OUT / "F5周报_日指标_2026-11-06.csv",
     [{"day": d, **{k: daily[d][k] for k in ("runs_proj", "runs_fleet", "failed", "cancelled", "running")},
       "est_calls": daily[d]["runs_fleet"] * CALLS_PER_RUN,
       "tokens_in": daily[d]["tin"], "tokens_out": daily[d]["tout"],
       "cache_read": daily[d]["tcache"],
       "tokens_total": daily[d]["tin"] + daily[d]["tout"] + daily[d]["tcache"],
       "fail_rate": round(fail_rate_day[d], 4),
       "avg_delivery_h": round(statistics.mean(deliv_by_day[d]), 2) if deliv_by_day.get(d) else "",
       "done_issues": len(deliv_by_day.get(d, []))} for d in DAYS],
     ["day", "runs_proj", "runs_fleet", "running", "failed", "cancelled", "est_calls",
      "tokens_in", "tokens_out", "cache_read", "tokens_total", "fail_rate", "avg_delivery_h", "done_issues"])
wcsv(OUT / "F5周报_智能体维度_2026-11-06.csv", agent_rows,
     ["agent", "runs_total", "completed", "failed", "cancelled", "running", "fail_rate",
      "issues", "tokens_in", "tokens_out", "cache_read", "avg_run_h"])
wcsv(OUT / "F5周报_任务维度_2026-11-06.csv", issue_rows,
     ["identifier", "title", "status", "assignee", "created", "runs", "tokens_in",
      "tokens_out", "cache_read", "done_h", "cache_alert"])
wcsv(AUD / "中间表_sigma判带_2026-11-06.csv", sigma_rows,
     ["indicator", "day", "value", "mean", "sigma", "z", "band"])

# ---------- 双源核对 ----------
run_tok = sum(r["tokens_in"] + r["tokens_out"] + r["cache_read"] for r in proj)
usage_tok = sum(u["total_input_tokens"] + u["total_output_tokens"] + u["total_cache_read_tokens"] for u in usage.values())
recon = {"run记录合计": run_tok, "issue usage合计": usage_tok, "差值": usage_tok - run_tok,
         "说明": "差值≈运行中runs未入usage快照+时点差(MUL-7类1条)"}

summary = {
    "snapshot_utc": snapshot, "days": DAYS,
    "project_runs": len(proj), "fleet_runs": len(fleet),
    "run_tok": run_tok, "usage_tok": usage_tok, "recon": recon,
    "daily": {d: {k: daily[d][k] for k in ("runs_proj", "runs_fleet", "failed", "cancelled", "running")} for d in DAYS},
    "call_hits": call_hits, "cache_hits": [{"identifier": r["identifier"], "cache_read": r["cache_read"], "runs": r["runs"]} for r in cache_hits],
    "sigma_max_abs_z": {name: max(abs(z) for z in zseries(v)[2]) for name, (v, _) in indicators.items()},
    "avg_delivery_overall_h": round(statistics.mean([h for _, _, h in deliveries]), 2),
    "done_issues": len(deliveries),
    "rt_usage_days_available": sorted({r["date"] for r in rt_usage}),
    "activity_today_runs": sum(a["count"] for a in rt_activity),
    "first_run_stat": first_run_stat,
}
(AUD / "中间表_汇总_2026-11-06.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
print(json.dumps(summary, ensure_ascii=False, indent=1))
