#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 独立复算（MUL-84 / F5首期）——不 import 交付方脚本，独立从 raw 快照重算并比对报告口径"""
import json, statistics, csv
from datetime import datetime, timezone, timedelta
from pathlib import Path

RAW = Path("/home/knodo/catalog-workspace/20261106_每周成本与用量报告/输入/raw")
CST = timezone(timedelta(hours=8))
ok, bad = [], []
def chk(name, got, want, tol=0):
    good = (abs(got-want) <= tol) if isinstance(got,(int,float)) and isinstance(want,(int,float)) else (got==want)
    (ok if good else bad).append(f"{'PASS' if good else 'FAIL'} {name}: got={got} want={want}")

issues = json.loads((RAW/"issues_project.json").read_text())
agents = json.loads((RAW/"agents.json").read_text())
usage  = json.loads((RAW/"issue_usage.json").read_text())
runs   = json.loads((RAW/"agent_runs.json").read_text())

# —— 范围断言 ——
chk("任务数=51", len(issues), 51)
chk("智能体数=11", len(agents), 11)

# —— 扁平化 runs（独立实现）——
CSTd = lambda ts: datetime.fromisoformat(ts.replace("Z","+00:00")).astimezone(CST).date().isoformat() if ts else None
iid2id = {i["identifier"]: i["id"] for i in issues}
rows = []
for ag, rs in runs.items():
    for r in rs:
        u = r.get("usage") or []
        ti = sum(m["input_tokens"] for m in u); to = sum(m["output_tokens"] for m in u)
        cr = sum(m["cache_read_tokens"] for m in u)
        rows.append(dict(ag=ag, iid=r["issue_id"], st=r["status"], d=CSTd(r["created_at"]), ti=ti, to=to, cr=cr))

proj = [r for r in rows if r["iid"] in {i["id"] for i in issues}]
chk("舰队runs=447", len(rows), 447)
chk("项目runs(含running)=220", len(proj), 220)

# —— 日维度 ——
days = ["2026-11-04","2026-11-05","2026-11-06"]
fleet_d = {d: [r for r in rows if r["d"]==d] for d in days}
chk("fleet日runs 72/224/151", [len(fleet_d[d]) for d in days].__str__(), "[72, 224, 151]")
chk("failed 2/0/0", [sum(1 for r in fleet_d[d] if r["st"]=="failed") for d in days].__str__(), "[2, 0, 0]")
chk("cancelled 1/3/3", [sum(1 for r in fleet_d[d] if r["st"]=="cancelled") for d in days].__str__(), "[1, 3, 3]")
chk("running 0/0/3", [sum(1 for r in fleet_d[d] if r["st"]=="running") for d in days].__str__(), "[0, 0, 3]")
chk("proj终态 66/122/29", [sum(1 for r in fleet_d[d] if r["iid"] in {i['id'] for i in issues} and r["st"]!="running") for d in days].__str__(), "[66, 122, 29]")

# 日 token（终态日归属=completed 日；无 completed 的用 created）
def dend(r):
    key = {(x["id"]): x for x in issues}.get(r["iid"])
    return r["d"]
# 按 run 终态日归属：需要 completed_at —— 重新取
rows2 = []
for ag, rs in runs.items():
    for r in rs:
        u = r.get("usage") or []
        rows2.append(dict(iid=r["issue_id"], st=r["status"],
            de=CSTd(r["completed_at"] or r["created_at"]),
            ti=sum(m["input_tokens"] for m in u), to=sum(m["output_tokens"] for m in u),
            cr=sum(m["cache_read_tokens"] for m in u), ca=r["created_at"], co=r["completed_at"]))
proj2 = [r for r in rows2 if r["iid"] in {i["id"] for i in issues}]
tok_d = {d: sum(r["ti"]+r["to"]+r["cr"] for r in proj2 if r["de"]==d and r["st"]!="running") for d in days}
chk("日token 85183461/288342619/28773781", str([tok_d[d] for d in days]), "[85183461, 288342619, 28773781]")

# —— 双源核对 ——
run_tok = sum(r["ti"]+r["to"]+r["cr"] for r in proj2 if r["st"]!="running")
usage_tok = sum(u["total_input_tokens"]+u["total_output_tokens"]+u["total_cache_read_tokens"] for u in usage.values())
chk("run侧合计=402299861", run_tok, 402299861)
chk("usage侧合计=402299861", usage_tok, 402299861)

# —— cache_read 总量（373.9M 之谜）——
cr_runs = sum(r["cr"] for r in proj2 if r["st"]!="running")
cr_usage = sum(u["total_cache_read_tokens"] for u in usage.values())
print(f"INFO cache_read: runs终态={cr_runs} ({cr_runs/1e6:.1f}M)  usage侧={cr_usage} ({cr_usage/1e6:.1f}M)")
chk("cache_read占比≈93%", round(cr_runs/usage_tok, 2), 0.93)

# —— σ 复算（pstdev, n=3）——
vals_runs = [len(fleet_d[d]) for d in days]
mu, sd = statistics.mean(vals_runs), statistics.pstdev(vals_runs)
chk("runs均值149", round(mu), 149); chk("runs σ62.07", round(sd,2), 62.07)
vals_tok = [tok_d[d] for d in days]
mu2, sd2 = statistics.mean(vals_tok), statistics.pstdev(vals_tok)
chk("token均值134099953.67", round(mu2,2), 134099953.67); chk("token σ111470811.89", round(sd2,1), 111470811.9)
fr = [2/72, 0.0, 0.0]
mu3, sd3 = statistics.mean(fr), statistics.pstdev(fr)
chk("FAIL率均值0.0093", round(mu3,4), 0.0093); chk("FAIL率σ0.0131", round(sd3,4), 0.0131)
chk("max|z|=√2≈1.4142", round(max(abs((v-mu3)/sd3) for v in fr),4), 1.4142)

# —— 硬阈值 ——
big = {k: u["total_cache_read_tokens"] for k,u in usage.items() if u["total_cache_read_tokens"]>30_000_000}
chk("cache>3000万恰3项", sorted(big).__str__(), str(sorted(['MUL-33','MUL-32','MUL-47'])))
chk("MUL-32=48674496", big.get("MUL-32"), 48674496)
chk("MUL-33=45568320", big.get("MUL-33"), 45568320)
chk("MUL-47=40321792", big.get("MUL-47"), 40321792)
chk("折算calls 2952/9184/6191", str([len(fleet_d[d])*41 for d in days]), "[2952, 9184, 6191]")

# —— 交付耗时（issue created→最晚completed, done态）——
id2issue = {i["id"]: i for i in issues}
byi = {}
for r in proj2: byi.setdefault(r["iid"], []).append(r)
deliv = []
for iid, rs in byi.items():
    it = id2issue[iid]
    if it["status"] != "done": continue
    comps = [datetime.fromisoformat(c["co"].replace("Z","+00:00")) for c in rs if c["co"]]
    if not comps: continue
    h = (max(comps) - datetime.fromisoformat(it["created_at"].replace("Z","+00:00"))).total_seconds()/3600
    deliv.append((CSTd(max(comps).isoformat()), h))
chk("done任务=33", len(deliv), 33)
allsorted = sorted(deliv, key=lambda x:-x[1])[:3]
d47 = [h for d,h in deliv if d=="2026-11-05"]
chk("11-05均交付3.86h", round(statistics.mean(d47),2), 3.86)
d06 = [h for d,h in deliv if d=="2026-11-06"]
chk("11-06均交付1.49h", round(statistics.mean(d06),2), 1.49)
chk("11-06完结7件", len(d06), 7)
chk("总均交付2.75h", round(statistics.mean([h for _,h in deliv]),2), 2.75)

# —— 智能体维度 top1 ——
ag_tok = {}
for r in proj2:
    if r["st"]=="running": continue
    ag_tok[r_ := None] = 0 if False else None
# 重算（上面的写法防误用，直接重算）
ag_sum = {}
for ag, rs in runs.items():
    tot = 0
    for r in rs:
        iid = r["issue_id"]
        if iid not in id2issue or r["status"]=="running": continue
        u = r.get("usage") or []
        tot += sum(m["input_tokens"]+m["output_tokens"]+m["cache_read_tokens"] for m in u)
    ag_sum[ag] = tot
top = sorted(ag_sum.items(), key=lambda x:-x[1])[:3]
chk("第一耗用方=qc-auditor", top[0][0], "qc-auditor")
chk("qc-auditor≈116.8M(6.4+1.39+109.03)", round(top[0][1]/1e6,1), 116.8)

print("\n".join(ok)); print("---"); print("\n".join(bad) if bad else "ALL-ASSERTIONS-GREEN")
