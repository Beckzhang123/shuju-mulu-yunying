#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""F0 骨架生成 · 能力边界档案首版填充（MUL-97）

依据：05_技能底稿/mechanisms/02_能力边界档案框架_V1.0.md §4.1 F0
基线：02 框架 @6d18a56、资源编目 @f90cc19

动作：
  1. 实查 `multica agent list` / `multica skill list`（平台真源）
  2. 与资源编目五库 助理库 A01–A11 / 技能库 S01–S10 逐行对齐
  3. 建 21 行骨架：字段 1–4＋15（证据等级先标 C，§4.1 F0 规定）
  4. 输出 审计/F0_骨架_21行.csv（F1 填充的输入）

只读平台与编目，不写任何共享件。
"""
import csv
import json
import os
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
OUT = os.path.join(REPO, "20261106_能力边界档案首版填充/审计/F0_骨架_21行.csv")
CATALOG = os.path.join(REPO, "数据目录重构资源编目.xlsx")

SKILL_DIR = os.path.join(REPO, "05_技能底稿/skills")
AGENT_DIR = os.path.join(REPO, "05_技能底稿/agents")


def run_json(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"命令失败: {' '.join(args)}\n{p.stderr}")
    return json.loads(p.stdout)


def load_catalog():
    wb = openpyxl.load_workbook(CATALOG, data_only=True)
    agents = []   # (A01, name)
    for r in wb["助理库"].iter_rows(min_row=2, values_only=True):
        if r[0]:
            agents.append((str(r[0]).strip(), str(r[1]).strip()))
    skills = []   # (S01, name)
    for r in wb["技能库"].iter_rows(min_row=2, values_only=True):
        if r[0]:
            skills.append((str(r[0]).strip(), str(r[2]).strip()))
    return agents, skills


def main():
    live_agents = run_json(["multica", "agent", "list", "--output", "json"])
    live_skills = run_json(["multica", "skill", "list", "--output", "json"])

    live_agent_by_name = {a["name"]: a for a in live_agents if not a.get("archived_at")}
    live_skill_by_name = {s["name"]: s for s in live_skills}

    cat_agents, cat_skills = load_catalog()

    # ---- 断言 1：编目编号数与平台实查数一致 ----
    assert len(live_agent_by_name) == 11, f"平台 agent 数≠11: {len(live_agent_by_name)}"
    assert len(live_skill_by_name) == 10, f"平台 skill 数≠10: {len(live_skill_by_name)}"
    assert len(cat_agents) == 11, f"编目助理库行数≠11: {len(cat_agents)}"
    assert len(cat_skills) == 10, f"编目技能库行数≠10: {len(cat_skills)}"

    # ---- 断言 2：编目编号与英文名逐行对齐平台（编号↔席位名） ----
    for code, name in cat_agents:
        assert name in live_agent_by_name, f"编目 {code}={name} 平台无此席位"
    for code, name in cat_skills:
        assert name in live_skill_by_name, f"编目 {code}={name} 平台无此技能"
    assert {n for _, n in cat_agents} == set(live_agent_by_name), "编目助理集合≠平台实查集合"
    assert {n for _, n in cat_skills} == set(live_skill_by_name), "编目技能集合≠平台实查集合"

    rows = []

    # ---- AA 行：字段 1–4 ＋ 15（骨架阶段；等级 C 占位） ----
    for code, name in cat_agents:
        a = live_agent_by_name[name]
        aa = "AA-" + code[1:]
        skill_path = os.path.join(AGENT_DIR, f"{name}.md")
        rows.append({
            "档案号": aa,
            "席位名": name,
            "运行时档位": a.get("model") or "",
            "定位": "",                    # F1 填
            "能力清单": "",                # F1 填
            "硬边界": "",                  # F1 填
            "不适用场景": "",              # F1 填
            "上游输入契约": "",            # F1 填
            "下游交付契约": "",            # F1 填
            "实证出处": "",                # F1 填
            "证据等级": "C",               # F0 占位
            "已知失败模式": "",            # F1 填
            "最近验证": "",                # F1 填
            "维护人/复核日": "",           # F1 填
            "检索关键词": "",              # F1 填
            "_指令底稿": os.path.relpath(skill_path, REPO),
            "_云端id": a["id"],
        })

    # ---- SS 行：字段 1–4 ＋ 15 ----
    for code, name in cat_skills:
        s = live_skill_by_name[name]
        ss = "SS-" + code[1:]
        skill_md = f"05_技能底稿/skills/{name}/SKILL.md"
        assert os.path.isfile(os.path.join(REPO, skill_md)), f"正本缺失: {skill_md}"
        rows.append({
            "档案号": ss,
            "技能名": name,
            "正本路径/云端对象": f"`{skill_md}` / `multica skill list` 同名在册",
            "触发条件": "",                # F1 填
            "能力范围": "",                # F1 填
            "红线": "",                    # F1 填
            "不适用场景": "",              # F1 填
            "依赖知识/工具/版本": "",      # F1 填
            "使用席位": "",                # F1 填
            "实证出处": "",                # F1 填
            "证据等级": "C",               # F0 占位
            "已知失效/口径漂移": "",       # F1 填
            "最近验证/双层同步": "",       # F1 填
            "维护人/复核日": "",           # F1 填
            "检索关键词": "",              # F1 填
            "_正本": skill_md,
            "_云端id": s["id"],
        })

    # ---- 断言 3：21 行、编号序列齐 ----
    assert len(rows) == 21, f"骨架行数≠21: {len(rows)}"
    assert [r["档案号"] for r in rows if r["档案号"].startswith("AA-")] == \
           [f"AA-{i:02d}" for i in range(1, 12)], "AA 编号序列不齐"
    assert [r["档案号"] for r in rows if r["档案号"].startswith("SS-")] == \
           [f"SS-{i:02d}" for i in range(1, 11)], "SS 编号序列不齐"

    cols = ["档案号", "席位名", "技能名", "正本路径/云端对象", "运行时档位", "定位", "能力清单",
            "硬边界", "不适用场景", "上游输入契约", "下游交付契约", "触发条件", "能力范围",
            "红线", "依赖知识/工具/版本", "使用席位", "实证出处", "证据等级", "已知失败模式",
            "已知失效/口径漂移", "最近验证", "最近验证/双层同步", "维护人/复核日",
            "检索关键词", "_指令底稿", "_正本", "_云端id"]

    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

    print(f"[F0] 骨架 21 行已生成 -> {os.path.relpath(OUT, REPO)}")
    print(f"[F0] 平台实查：agents={len(live_agent_by_name)} skills={len(live_skill_by_name)}")
    print(f"[F0] 断言：编号序列/集合相等/正本存在 全绿")
    for r in rows:
        print(f"  {r['档案号']}  {r.get('席位名') or r.get('技能名')}  "
              f"档位={r.get('运行时档位', '-')}  等级=C(占位)")


if __name__ == "__main__":
    main()
