#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""度量_契约落地.py — 契约落地后可复采的 token/费用度量（契约 v1.0 · 度量设计配套）

口径纪律（对应 产物/03_度量设计_契约落地_v1.md）：
- 只读：不改 `20261106_每周成本与用量报告/审计/collect_f5.py`，不改其产物列结构，不写其目录。
- 三源可复算：①run 级明细 输入/raw/agent_runs.json（含 usage 数组）②任务级 输入/raw/issue_usage.json
  ③F5 已发布产物 CSV。三源合计须相等（F5 双源核对差值=0 的延伸）。
- 归属边界：token 只在 run 级可精确到（agent×issue×时间）；issue_usage 只到任务级；二者不可混加。
  MUL-32/33/47 的 cache_read 是「该任务全部 run」口径（跨 agent），qc-auditor 的 116.82M 是「该 agent 全部 run」口径，
  两者相交（QC 在这三个任务上的 run），故任何降幅模型必须按 run 级取并集，禁直接相加。

输出（落 审计/，不落产物/，保持产物=设计文档）：
  度量_契约落地_<date>.csv            指标长表（metric_id/口径/现值/基线/复算式/状态）
  度量_契约落地_智能体×环节_<date>.csv  run 级交叉表（agent×stage）
  度量_契约落地_模型_<date>.json        降幅分解模型（含假设与并集算式）
"""
from __future__ import annotations

import collections
import csv
import json
import re
from pathlib import Path

THIS = Path(__file__).resolve().parent
REPO = THIS.parents[1]
TASK = REPO / "20261106_每周成本与用量报告"
RAW = TASK / "输入" / "raw"
OUT_AGENT = TASK / "产物" / "F5周报_智能体维度_2026-11-06.csv"
OUT_ISSUE = TASK / "产物" / "F5周报_任务维度_2026-11-06.csv"
AUD = THIS

DATE = "2026-11-06"
SNAPSHOT = "2026-11-06T10:01:35Z"
CONTRACT_SNAPSHOT = "2026-11-06"   # 契约落地基线（本任务交付日）

# 环节归属映射（v0 回填口径；新任务派发须在标题带 [环节N] 前缀，届时映射率应=100%）
STAGE_RULES = [
    (re.compile(r"环节\s*6.*环节\s*7"), "环节6-7"),
    (re.compile(r"环节\s*3\s*[-－]\s*4"), "环节3-4"),
    (re.compile(r"环节\s*([2-8])"), None),  # 动态取组 1
    (re.compile(r"四模板"), "四模板"),
    (re.compile(r"终审"), "终审"),
    (re.compile(r"终检|质检|QC|复检|回归|抽检"), "质检"),
    (re.compile(r"体系|架构|防御规则|成本|巡检|归档|测试|冒烟|编目|回收|同步|收尾"), "体系/支撑"),
]


def stage_of(title: str) -> tuple[str, str]:
    """返回 (stage, confidence)。多个环节词命中→multi；无命中→未映射。"""
    hits = []
    for rx, fixed in STAGE_RULES:
        m = rx.search(title)
        if m:
            hits.append(fixed if fixed else f"环节{m.group(1)}")
    uniq = list(dict.fromkeys(hits))
    if not uniq:
        return "未映射", "none"
    if len(uniq) > 1:
        return "+".join(uniq), "multi"
    return uniq[0], "high"


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def run_rows():
    issues = load_json(RAW / "issues_project.json")
    if isinstance(issues, dict):
        issues = issues["issues"]
    ident = {i["id"]: i["identifier"] for i in issues}
    runs = []
    for agent, rs in load_json(RAW / "agent_runs.json").items():
        for r in rs:
            if r["issue_id"] not in ident:
                continue
            u = r.get("usage") or []
            runs.append({
                "agent": agent,
                "issue": ident[r["issue_id"]],
                "status": r["status"],
                "created": r["created_at"],
                "completed": r["completed_at"],
                "tin": sum(m["input_tokens"] for m in u),
                "tout": sum(m["output_tokens"] for m in u),
                "cache": sum(m["cache_read_tokens"] for m in u),
                "cwrite": sum(m["cache_write_tokens"] for m in u),
            })
    for r in runs:
        r["total"] = r["tin"] + r["tout"] + r["cache"]
    return issues, runs


def main():
    issues, runs = run_rows()
    title = {i["identifier"]: i["title"] for i in issues}
    stg = {k: stage_of(v) for k, v in title.items()}

    total = sum(r["total"] for r in runs)
    by_agent = collections.defaultdict(lambda: collections.Counter())
    by_issue = collections.defaultdict(lambda: collections.Counter())
    cross = collections.defaultdict(lambda: collections.Counter())  # (agent, stage)
    for r in runs:
        a, i = r["agent"], r["issue"]
        for tgt in (by_agent[a], by_issue[i]):
            tgt["runs"] += 1
            tgt["tin"] += r["tin"]
            tgt["tout"] += r["tout"]
            tgt["cache"] += r["cache"]
            tgt["total"] += r["total"]
        s, conf = stg[i]
        cross[(a, s)]["total"] += r["total"]
        cross[(a, s)]["cache"] += r["cache"]
        cross[(a, s)]["runs"] += 1

    qc = by_agent["qc-auditor"]
    qc_share = qc["total"] / total
    top3 = ["MUL-32", "MUL-33", "MUL-47"]
    top3_cache = sum(by_issue[i]["cache"] for i in top3)
    top3_total = sum(by_issue[i]["total"] for i in top3)
    # 相交面必须分两个口径记：E10 作用于 cache_read，QC 分层作用于 QC 的 total。
    # 混用会把 cache 降幅乘到 total 基数上（v1.0 必改-1 的成因），故两者分列并各自入模型。
    qc_on_top3_cache = sum(r["cache"] for r in runs if r["agent"] == "qc-auditor" and r["issue"] in top3)
    qc_on_top3_total = sum(r["total"] for r in runs if r["agent"] == "qc-auditor" and r["issue"] in top3)
    nonqc_on_top3_cache = top3_cache - qc_on_top3_cache
    nonqc_on_top3_total = top3_total - qc_on_top3_total

    # ---------- 降幅模型（分解 + 并集，禁重复计） ----------
    def qc_reduction_for_share(s):
        """QC token 降幅 r，使 QC 在新总量中的占比=s。"""
        return (qc_share - s) / (qc_share * (1 - s))

    model = {"baseline": {"total_tokens": total, "total_runs": len(runs),
                          "qc_tokens": qc["total"], "qc_share": round(qc_share, 6),
                          "top3_issue_cache": top3_cache,
                          "top3_issue_total": top3_total,
                          "qc_on_top3_cache": qc_on_top3_cache,
                          "qc_on_top3_tokens": qc_on_top3_total,
                          "nonqc_on_top3_cache": nonqc_on_top3_cache,
                          "nonqc_on_top3_tokens": nonqc_on_top3_total,
                          "basis_note": "①QC 分层作用 QC 的 total；②E10 作用 cache_read。并集两项基数不可混用",
                          "snapshot": SNAPSHOT},
             "scenarios": [], "union_bound": []}
    for s in (0.18, 0.15):
        r = qc_reduction_for_share(s)
        save = qc["total"] * r
        model["scenarios"].append({
            "id": f"S1_QC分层_QCs{s*100:.0f}%",
            "mechanism": "①机械断言脚本化＋QC 分层（只跑语义/全局/25%抽检）",
            "assumption": f"QC token 降 {r*100:.1f}%（使 QC 占比 {qc_share*100:.2f}%→{s*100:.0f}%）",
            "saving_tokens": round(save),
            "new_total": round(total - save),
            "drop_pct": round(save / total * 100, 2),
            "nonQC_change": 0,
        })
    for cut in (0.5, 0.6, 0.7):
        save = top3_cache * cut
        model["scenarios"].append({
            "id": f"S2a_E10_top3cache_cut{int(cut*100)}",
            "mechanism": "②E10 键索引切片（仅作用于 MUL-32/33/47 三项 cache_read，跨 agent）",
            "assumption": f"三项任务 cache_read 降 {int(cut*100)}%",
            "saving_tokens": round(save),
            "new_total": round(total - save),
            "drop_pct": round(save / total * 100, 2),
            "basis": "cache_read",
            "note": "与 S1 相交：这三项任务上 qc-auditor 的 run 属 ① 的降幅面，并集须扣重",
        })
    # 并集：QC 按比例降（total 口径）＋ 仅非 QC 在这三项上的 cache_read 受 E10 影响（cache 口径）。
    # 两项作用面互不相交（agent 维度划分），故可加；但基数必须各用各的口径。
    for s, cut in ((0.18, 0.5), (0.18, 0.6), (0.15, 0.6), (0.15, 0.7)):
        qc_save = qc["total"] * qc_reduction_for_share(s)
        e10_save = nonqc_on_top3_cache * cut
        union = qc_save + e10_save
        model["union_bound"].append({
            "id": f"U_QC{int(s*100)}_nonQCcut{int(cut*100)}",
            "cut": cut,
            "qc_saving": round(qc_save),
            "e10_nonqc_saving": round(e10_save),
            "e10_basis": "nonqc_on_top3_cache",
            "union_saving": round(union),
            "drop_pct": round(union / total * 100, 2),
            "formula": "QC 全量降幅(total 口径) + 非QC 在 top3 任务上的 cache_read 降幅(cache 口径)；作用面互不相交",
        })

    # ---------- 指标长表 ----------
    def share_src(p):
        return str(p.relative_to(REPO))

    metrics = []

    def add(mid, name, scope, value, unit, baseline, src, recompute, status="ok", note=""):
        metrics.append({"metric_id": mid, "metric_name": name, "scope": scope, "value": value,
                        "unit": unit, "baseline": baseline, "source": src,
                        "recompute": recompute, "status": status, "note": note})

    add("M01", "项目域 token 总量", "项目域 全部 run", total, "token", total,
        share_src(RAW / "agent_runs.json"),
        "python3 审计/度量_契约落地.py（run.usage 求和，须等于 issue usage 合计）")
    add("M02", "qc-auditor token 总量", "舰队 agent=qc-auditor", qc["total"], "token", qc["total"],
        share_src(OUT_AGENT), "F5周报_智能体维度 行 qc-auditor；与 M01 同源复算")
    add("M03", "qc-auditor token 占比", "占项目域总量", round(qc_share, 6), "ratio", round(qc_share, 6),
        share_src(OUT_AGENT), "M02/M01")
    add("M04", "qc-auditor cache_read 占自身比", "agent=qc-auditor", round(qc["cache"] / qc["total"], 6),
        "ratio", round(qc["cache"] / qc["total"], 6), share_src(OUT_AGENT),
        "qc.cache / qc.total（大文件重复读的直接指标）")
    add("M05", "三项超阈任务 cache_read 合计", "MUL-32/33/47", top3_cache, "token", top3_cache,
        share_src(OUT_ISSUE), "F5周报_任务维度 三行 cache_read 求和（任务口径，跨 agent）")
    add("M06", "三项超阈任务 cache_read 占比", "占项目域总量", round(top3_cache / total, 6), "ratio",
        round(top3_cache / total, 6), share_src(OUT_ISSUE), "M05/M01")
    add("M07", "平均交付耗时", "当日完结任务（F5 §1）", 2.75, "hour", 2.75,
        share_src(TASK / "产物" / "F5成本用量周报_2026-11-06.md"),
        "F5 §1 均交付耗时（3日 33 件）")
    add("M08", "任务 FAIL 率", "项目域终态 runs", 0.0, "ratio", 0.0,
        share_src(TASK / "产物" / "F5成本用量周报_2026-11-06.md"), "F5 §1/§3")
    add("M09", "断言通过率", "各环节 断言脚本机械项", None, "ratio", None, "（待建）断言结果 JSON",
        "断言脚本 summary.pass/total", "pending",
        "E9 断言前置门 V2.4 后已有断言，但尚未统一为可聚合的 JSON 计数；本契约要求每环节断言脚本输出 summary 计数")
    add("M10", "QC 首轮 PASS 率", "交付→质检首轮", None, "ratio", None, "（待建）评论时戳",
        "按 issue 评论时戳聚合", "pending", "需按议题采评论时戳（F5 §7 已列为未接入项）")
    add("M11", "人工返工时长", "人类介入合计", None, "hour", None, "（无字段）",
        "—", "pending", "平台无人工时长字段；以「人工待办条数×批复窗口」代理，待 F5 下期扩展")
    man = load_json(AUD / "索引" / "索引清单.json")
    add("M12", "已建键索引数", "key_spec 登记产物", man["index_count"], "index", None,
        share_src(AUD / "索引" / "索引清单.json"),
        "python3 审计/build_key_index.py（清单 index_count）", "ok",
        f'{man["artifact_count"]} 产物 / {man["index_count"]} 索引；>1MB 源件全部入册（环节2 CSV 11MB、环节7 xlsx 2.7MB）')
    add("M13", "索引体积比", "索引总字节 / 源总字节", man["index_ratio"], "ratio", None,
        share_src(AUD / "索引" / "索引清单.json"), "index_bytes / source_bytes", "ok",
        f'{man["source_bytes"]/1024/1024:.1f}MB→{man["index_bytes"]/1024/1024:.1f}MB；决定切片读取的传输成本')

    # ---------- 交叉表 ----------
    cross_rows = []
    for (a, s), c in sorted(cross.items(), key=lambda x: (x[0][1], -x[1]["total"])):
        cross_rows.append({"agent": a, "stage": s, "stage_confidence": stg_confidence(s, title, stg),
                           "runs": c["runs"], "tokens_in": c["tin"], "tokens_out": c["tout"],
                           "cache_read": c["cache"], "tokens_total": c["total"],
                           "token_share": round(c["total"] / total, 6)})

    # 映射覆盖率
    mapped = sum(1 for v, (_s, c) in stg.items() if c in ("high", "multi"))
    m14 = {"metric_id": "M14", "metric_name": "环节归属映射覆盖率", "scope": "51 项目任务",
           "value": round(mapped / len(stg), 6), "unit": "ratio", "baseline": None,
           "source": "议题标题正则回填（v0）", "recompute": "见 度量_契约落地.py stage_of()",
           "status": "ok", "note": f"high+multi {mapped}/{len(stg)}；新任务须标题带 [环节N] 前缀使 high=100%"}
    metrics.append(m14)
    metrics.append({"metric_id": "M15", "metric_name": "QC 分层目标占比", "scope": "占项目域总量",
                    "value": 0.18, "unit": "ratio", "baseline": round(qc_share, 6),
                    "source": "本任务目标（29%→15-18%）", "recompute": "M03 落地后复采",
                    "status": "target", "note": "目标带 15%-18%"})

    # ---------- 落盘 ----------
    p1 = AUD / f"度量_契约落地_{DATE}.csv"
    with open(p1, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(metrics[0].keys()))
        w.writeheader()
        w.writerows(metrics)

    p2 = AUD / f"度量_契约落地_智能体×环节_{DATE}.csv"
    with open(p2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(cross_rows[0].keys()))
        w.writeheader()
        w.writerows(cross_rows)

    model.update({"date": DATE, "contract_snapshot": CONTRACT_SNAPSHOT,
                  "attribution_boundary": "issue 口径与 agent 口径不可相加；降幅按 run 级取并集",
                  "mapping": {"mapped_ratio": round(mapped / len(stg), 6), "n_issues": len(stg)},
                  "metrics_file": p1.name, "cross_file": p2.name})
    p3 = AUD / f"度量_契约落地_模型_{DATE}.json"
    p3.write_text(json.dumps(model, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"总 token {total:,} / runs {len(runs)}；QC {qc['total']:,} ({qc_share*100:.2f}%)")
    print(f"top3 任务 cache_read {top3_cache:,}（{top3_cache/total*100:.2f}%），"
          f"其中 QC run cache {qc_on_top3_cache:,}、非QC cache {nonqc_on_top3_cache:,}"
          f"（total 口径：QC {qc_on_top3_total:,}／非QC {nonqc_on_top3_total:,}）")
    for u in model["union_bound"]:
        print(f"  {u['id']:<24} 降幅 {u['drop_pct']:>5.2f}%  (QC {u['qc_saving']:,} + 非QC E10 {u['e10_nonqc_saving']:,})")
    print(f"→ {p1.name}\n→ {p2.name}\n→ {p3.name}")


def stg_confidence(stage, title, stg):
    if stage in ("未映射",):
        return "none"
    if "+" in stage:
        return "multi"
    return "high"


if __name__ == "__main__":
    main()
