#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""F5 成本周报·数据采集脚本（MUL-84 首期 2026-11-06）

数据源=multica CLI 实拉（可复跑），全部落 输入/raw/。口径：
- 项目任务全集：multica issue list --project <反向目录重构>
- 单任务用量：multica issue usage <issue-id>（token/runs，任务=issue 维度）
- 运行明细：multica agent tasks <agent-id>（分页 --before 游标；status/timestamps/issue 关联）
- 运行时日用量：multica runtime usage <runtime-id> --days 30（按日×模型 token）
- 当日小时活动：multica runtime activity <runtime-id>（仅当日，runs 口径）
调用量口径说明：平台 CLI 不暴露原生模型调用次数（11-05 实证 6,692 次=容器日志口径，
不可复采）；本报告以 runs 为可复采口径，换算参考 11-05 实证 ≈41 调用/run。
"""
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "20261106_每周成本与用量报告" / "输入" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

PROJECT_ID = "f7235013-6c80-40e7-af08-683aa5a161c0"  # 反向目录重构
FLEET_RUNTIME = "c21f3652-0044-4cfe-95d4-5a409ea7fe80"  # 11 名智能体共同运行时（agent list 实查）


def run(args):
    """跑 multica，返回 (stdout_json_text, stderr_text)。JSON 解析失败即抛错终止。"""
    p = subprocess.run(["multica", *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"multica {' '.join(args)} 退出码 {p.returncode}\nstderr: {p.stderr[:2000]}")
    return p.stdout, p.stderr


def save(name, obj):
    path = RAW / name
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  saved {name}")


def collect():
    # 1) 项目任务全集
    issues, err = run(["issue", "list", "--project", PROJECT_ID, "--limit", "100", "--output", "json"])
    issues = json.loads(issues)
    if isinstance(issues, dict):  # 无 --fields 时响应包一层 {has_more, issues, ...}
        assert not issues.get("has_more"), "issue list 超过一页，需分页"
        issues = issues["issues"]
    save("issues_project.json", issues)
    print(f"issues: {len(issues)}")

    # 2) agents 映射（id→name，供分组与 mention 核验）
    agents, _ = run(["agent", "list", "--output", "json"])
    agents = json.loads(agents)
    save("agents.json", [{"id": a["id"], "name": a["name"], "runtime_id": a.get("runtime_id")} for a in agents])

    # 3) 逐任务 usage
    usage = {}
    for it in issues:
        out, _ = run(["issue", "usage", it["id"], "--output", "json"])
        usage[it["identifier"]] = json.loads(out)
    save("issue_usage.json", usage)
    print(f"issue usage: {len(usage)}")

    # 4) 逐智能体运行明细（分页拉全）
    all_runs = {}
    for a in agents:
        cursor, runs = None, []
        while True:
            args = ["agent", "tasks", a["id"], "--limit", "200", "--output", "json"]
            if cursor:
                args += ["--before", cursor]
            out, err = run(args)
            runs.extend(json.loads(out))
            m = re.search(r'--before "([^"]+)"', err)
            if not m:
                break
            cursor = m.group(1)
        all_runs[a["name"]] = runs
        print(f"  runs {a['name']}: {len(runs)}")
    save("agent_runs.json", all_runs)

    # 5) 运行时日用量（30 日）+ 当日小时活动
    out, _ = run(["runtime", "usage", FLEET_RUNTIME, "--days", "30", "--output", "json"])
    save("runtime_usage_30d.json", json.loads(out))
    out, _ = run(["runtime", "activity", FLEET_RUNTIME, "--output", "json"])
    save("runtime_activity_today.json", json.loads(out))
    print("done.")


if __name__ == "__main__":
    try:
        collect()
    except Exception as e:
        print(f"FAILED: {e}", file=sys.stderr)
        sys.exit(1)
