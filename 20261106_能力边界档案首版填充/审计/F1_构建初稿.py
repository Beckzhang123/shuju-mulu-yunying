#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""F1 实证提取 · 构建初稿（MUL-97）

输入：审计/F0_骨架_21行.csv（F0 产物）＋ 审计/F1_档案内容.py（提取内容）
输出：产物/能力边界档案_初稿_V1.0.xlsx（4 sheet）
      产物/证据索引.csv（02 §3.2 六列＋第7列「关联能力」，扩展已在字段说明声明）

本脚本同时执行：
  ① 骨架↔内容↔平台实查 三方一致性断言；
  ② 每条能力 ≥1 证据指针断言；
  ③ 每条指针实查可解析（commit/file/issue 三型，结果落「结果」列）。
"""
import csv
import importlib.util
import json
import os
import re
import subprocess
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

REPO = "/home/knodo/catalog-workspace"
TASK = os.path.join(REPO, "20261106_能力边界档案首版填充")
SKELETON = os.path.join(TASK, "审计/F0_骨架_21行.csv")
CONTENT = os.path.join(TASK, "审计/F1_档案内容.py")
XLSX_OUT = os.path.join(TASK, "产物/能力边界档案_初稿_V1.0.xlsx")
INDEX_OUT = os.path.join(TASK, "产物/证据索引.csv")
STATS_OUT = os.path.join(TASK, "审计/F1_构建统计.json")

TODAY = "2026-11-06"
MARKERS = "①②③④⑤⑥⑦⑧⑨⑩"


# ---------------------------------------------------------------- 平台实查
def run_json(args, retries=3):
    """平台查询带有限重试：仅对瞬时失败（非零退出/非 JSON）重试，持续失败仍返回 None。"""
    import time
    for attempt in range(retries):
        p = subprocess.run(args, capture_output=True, text=True)
        if p.returncode == 0:
            try:
                return json.loads(p.stdout)
            except json.JSONDecodeError:
                pass
        time.sleep(1.5 * (attempt + 1))
    return None


def live_issue_map():
    out = {}
    for off in (0, 100):
        d = run_json(["multica", "issue", "list", "--limit", "100",
                      "--offset", str(off), "--output", "json",
                      "--fields", "id,identifier,title"])
        items = d if isinstance(d, list) else (d or {}).get("issues", [])
        for i in items:
            out[i["identifier"]] = i
    return out


ISSUES = live_issue_map()
_comment_cache = {}


def comment_exists(issue_id, comment_id):
    key = (issue_id, comment_id)
    if key in _comment_cache:
        return _comment_cache[key]
    d = run_json(["multica", "issue", "comment", "list", issue_id,
                  "--thread", comment_id, "--tail", "100", "--output", "json"])
    items = d if isinstance(d, list) else (d or {}).get("comments", [])
    ok = any(c.get("id") == comment_id for c in items)
    _comment_cache[key] = ok
    return ok


# ---------------------------------------------------------------- 指针解析
def check_pointer(ptr):
    """返回 (证据类型, 校验命令, 结果, 说明)"""
    if ptr.startswith("commit:"):
        h = ptr.split(":", 1)[1]
        cmd = f"git -C {REPO} cat-file -e {h}^{{commit}}"
        p = subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{h}^{{commit}}"],
                           capture_output=True)
        return "commit", cmd, ("PASS" if p.returncode == 0 else "FAIL"), h

    if ptr.startswith("file:"):
        body = ptr.split(":", 1)[1]
        path, _, line = body.rpartition(":")
        full = os.path.join(REPO, path)
        cmd = f"test -f {path} && [ $(wc -l < {path}) -ge {line} ]"
        if not os.path.isfile(full):
            return "file", cmd, "FAIL", f"文件不存在: {path}"
        n = sum(1 for _ in open(full, encoding="utf-8", errors="replace"))
        if not line.isdigit() or not (1 <= int(line) <= n):
            return "file", cmd, "FAIL", f"行号越界: {path}:{line}（共 {n} 行）"
        return "file", cmd, "PASS", f"{path}:{line}"

    if ptr.startswith("issue:"):
        body = ptr.split(":", 1)[1]
        if "/comment:" in body:
            ident, cid = body.split("/comment:", 1)
            iss = ISSUES.get(ident)
            cmd = f"multica issue comment list <{ident}-id> --thread {cid} --output json  # 命中 id 即存在"
            if not iss:
                return "issue", cmd, "FAIL", f"议题不存在: {ident}"
            ok = comment_exists(iss["id"], cid)
            return "issue", cmd, ("PASS" if ok else "FAIL"), f"{ident}/comment:{cid}"
        ident = body
        cmd = f"multica issue get <{ident}-id> --output json"
        return "issue", cmd, ("PASS" if ident in ISSUES else "FAIL"), ident

    return "unknown", "", "FAIL", ptr


# ---------------------------------------------------------------- 主流程
def load_content():
    spec = importlib.util.spec_from_file_location("f1_content", CONTENT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ROWS


def main():
    with open(SKELETON, encoding="utf-8-sig") as f:
        skeleton = {r["档案号"]: r for r in csv.DictReader(f)}
    rows = load_content()

    # ---- 断言 A：21 行、编号集合与骨架相等 ----
    assert len(rows) == 21, f"内容行数≠21: {len(rows)}"
    assert {r["档案号"] for r in rows} == set(skeleton), "内容编号集合≠F0 骨架编号集合"
    order = [r["档案号"] for r in rows]
    assert order == [f"AA-{i:02d}" for i in range(1, 12)] + \
                    [f"SS-{i:02d}" for i in range(1, 11)], "编号顺序不符"

    # ---- 断言 B：席位/技能名与 F0（平台实查）一致 ----
    for r in rows:
        sk = skeleton[r["档案号"]]
        sk_name = sk.get("席位名") or sk.get("技能名")
        assert r["名称"] == sk_name, f"{r['档案号']} 名称≠平台实查: {r['名称']} / {sk_name}"
        if r["类别"] == "AA":
            assert sk["运行时档位"], f"{r['档案号']} 档位空"
        else:
            assert sk["正本路径/云端对象"].startswith("`05_技能底稿/skills/"), "SS 正本路径异常"

    # ---- 断言 C：15 字段齐（无空值） ----
    AA_FIELDS = ["档案号", "席位名", "运行时档位", "定位", "能力清单", "硬边界", "不适用场景",
                 "上游输入契约", "下游交付契约", "实证出处", "证据等级", "已知失败模式",
                 "最近验证", "维护人/复核日", "检索关键词"]
    SS_FIELDS = ["档案号", "技能名", "正本路径/云端对象", "触发条件", "能力范围", "红线",
                 "不适用场景", "依赖知识/工具/版本", "使用席位", "实证出处", "证据等级",
                 "已知失效/口径漂移", "最近验证/双层同步", "维护人/复核日", "检索关键词"]

    # 骨架三字段（平台实查值）优先回填，内容文件不得改写
    SKELETON_FIELDS = {"席位名", "技能名", "运行时档位", "正本路径/云端对象"}
    for r in rows:
        sk = skeleton[r["档案号"]]
        r["席位名"] = sk.get("席位名", "")
        r["技能名"] = sk.get("技能名", "")
        r["运行时档位"] = sk.get("运行时档位", "")
        r["正本路径/云端对象"] = sk.get("正本路径/云端对象", "")
        fields = AA_FIELDS if r["类别"] == "AA" else SS_FIELDS
        for f in fields:
            if f == "档案号" or f in SKELETON_FIELDS:
                continue
            if not str(r.get(f, "")).strip():
                raise AssertionError(f"{r['档案号']} 字段「{f}」为空")

    # ---- 断言 D：每条能力 ≥1 证据 ----
    for r in rows:
        caps = [m for m in MARKERS if m in (r["能力清单"] if r["类别"] == "AA" else "①")]
        if r["类别"] == "SS":
            assert any(e[0] == "能力范围" for e in r["证据"]), f"{r['档案号']} 能力范围无证据"
            continue
        tagged = {e[0] for e in r["证据"]}
        for m in caps:
            assert any(t.startswith(m) for t in tagged), \
                f"{r['档案号']} 能力 {m} 无证据指针"

    # ---- 证据索引（含实查） ----
    index_rows = []
    for r in rows:
        for cap, ptr in r["证据"]:
            etype, cmd, result, note = check_pointer(ptr)
            index_rows.append({
                "档案号": r["档案号"],
                "证据类型": etype,
                "指针": ptr,
                "校验命令": cmd,
                "校验日期": TODAY,
                "结果": result,
                "关联能力": cap,
            })

    bad = [x for x in index_rows if x["结果"] != "PASS"]
    if bad:
        for b in bad:
            print(f"[FAIL] {b['档案号']} {b['指针']} -> {b['证据类型']}")
        sys.exit(f"证据指针存在不可解析项 {len(bad)} 条，拒绝出包")

    os.makedirs(os.path.dirname(INDEX_OUT), exist_ok=True)
    with open(INDEX_OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["档案号", "证据类型", "指针", "校验命令",
                                          "校验日期", "结果", "关联能力"])
        w.writeheader()
        w.writerows(index_rows)

    # ---- 写 xlsx ----
    wb = openpyxl.Workbook()
    hdr_font = Font(bold=True, color="FFFFFF")
    hdr_fill = PatternFill("solid", fgColor="305496")
    wrap = Alignment(wrap_text=True, vertical="top")

    def style_sheet(ws, widths):
        for i, wd in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = wd
        for c in ws[1]:
            c.font = hdr_font
            c.fill = hdr_fill
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment = wrap
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions

    ws_aa = wb.active
    ws_aa.title = "智能体档案"
    ws_aa.append(AA_FIELDS)
    for r in rows:
        if r["类别"] == "AA":
            ws_aa.append([r[f] for f in AA_FIELDS])
    style_sheet(ws_aa, [9, 18, 24, 34, 46, 42, 42, 40, 38, 52, 26, 46, 32, 26, 30])

    ws_ss = wb.create_sheet("技能档案")
    ws_ss.append(SS_FIELDS)
    for r in rows:
        if r["类别"] == "SS":
            ws_ss.append([r[f] for f in SS_FIELDS])
    style_sheet(ws_ss, [9, 30, 44, 40, 46, 42, 40, 46, 28, 50, 24, 46, 38, 26, 30])

    ws_chg = wb.create_sheet("变更记录")
    ws_chg.append(["日期", "版本", "动作", "内容", "依据", "commit"])
    ws_chg.append([TODAY, "V1.0 初稿", "首版建档（F0 骨架＋F1 实证提取）",
                   "21 行×15 字段（AA-01…AA-11／SS-01…SS-10）；证据索引 "
                   f"{len(index_rows)} 条",
                   "05_技能底稿/mechanisms/02_能力边界档案框架_V1.0.md §4.1",
                   "见交付 comment"])
    style_sheet(ws_chg, [12, 12, 30, 60, 56, 14])

    ws_f = wb.create_sheet("字段说明")
    ws_f.append(["表", "序号", "字段", "定义", "机械可校验"])
    AA_DEF = [
        ("档案号", "`AA-01`…`AA-11`，与编目助理库 A01–A11 对齐", "是"),
        ("席位名", "平台 agent 名，与 `multica agent list` 逐字一致", "是"),
        ("运行时档位", "当前模型，与平台 `model` 一致", "是"),
        ("定位", "一句话职责，≤40 字", "否"),
        ("能力清单", "可独立完成的工序/动作，每条一个能力", "部分"),
        ("硬边界", "永远不做的动作（≥1 条）", "部分"),
        ("不适用场景", "看似适用实则不适用（≥1 条，写误派后果）", "部分"),
        ("上游输入契约", "开工必需件/缺件即拒单", "否"),
        ("下游交付契约", "交给谁/交什么", "否"),
        ("实证出处", "≥1 条证据指针（D 级可写无在册证据）", "是（D 豁免）"),
        ("证据等级", "A/B/C/D，按 §2.3 判定", "是"),
        ("已知失败模式", "历史 FAIL 归因＋防御落点", "否"),
        ("最近验证", "`YYYY-MM-DD / 方式`", "是"),
        ("维护人/复核日", "维护人=catalog-lead；复核人=architect/qc-auditor", "是"),
        ("检索关键词", "空格分隔，供派发检索", "否"),
    ]
    SS_DEF = [
        ("档案号", "`SS-01`…`SS-10`，与编目技能库 S01–S10 对齐", "是"),
        ("技能名", "平台 skill 名，与 `multica skill list` 逐字一致", "是"),
        ("正本路径/云端对象", "仓库路径＋云端名（仓库=真源，云端=读取端）", "是"),
        ("触发条件", "何时调用（可观察信号）", "否"),
        ("能力范围", "输入→输出，写产物形态与覆盖工序", "否"),
        ("红线", "技能内不可做（≥1 条）", "部分"),
        ("不适用场景", "误用会怎样（≥1 条）", "部分"),
        ("依赖知识/工具/版本", "必需知识件与版本，禁「最新」", "部分"),
        ("使用席位", "主责/协同，引用 AA 编号", "是"),
        ("实证出处", "同 AA 字段 10 格式", "是（D 豁免）"),
        ("证据等级", "A/B/C/D，同 §2.3", "是"),
        ("已知失效/口径漂移", "历史误用案例＋已落防御", "否"),
        ("最近验证/双层同步", "`日期/方式/双层diff`", "是"),
        ("维护人/复核日", "维护人=catalog-lead；复核人=architect/qc-auditor", "是"),
        ("检索关键词", "工序/别名，空格分隔", "否"),
    ]
    for i, (n, d, c) in enumerate(AA_DEF, 1):
        ws_f.append(["智能体档案（15 字段）", i, n, d, c])
    for i, (n, d, c) in enumerate(SS_DEF, 1):
        ws_f.append(["技能档案（15 字段）", i, n, d, c])
    ws_f.append(["证据索引.csv", "—", "关联能力",
                 "02 §3.2 六列（档案号/证据类型/指针/校验命令/校验日期/结果）后追加第 7 列"
                 "「关联能力」，使「每条能力 ≥1 证据指针」可机械校验；六列口径与顺序不变", "是"])
    style_sheet(ws_f, [24, 6, 24, 76, 14])

    wb.save(XLSX_OUT)

    # ---- 统计 ----
    grades = {}
    for r in rows:
        g = r["证据等级"][0]
        grades[g] = grades.get(g, 0) + 1
    n_ptr = len(index_rows)
    n_pass = sum(1 for x in index_rows if x["结果"] == "PASS")
    stats = {
        "rows": len(rows), "aa": sum(1 for r in rows if r["类别"] == "AA"),
        "ss": sum(1 for r in rows if r["类别"] == "SS"),
        "grade_dist": grades,
        "ab_ratio": f"{(grades.get('A', 0) + grades.get('B', 0))}/21",
        "pointers": n_ptr, "pointers_pass": n_pass,
        "pointer_types": {t: sum(1 for x in index_rows if x["证据类型"] == t)
                          for t in ("commit", "file", "issue")},
        "caps_with_evidence": "全部能力条目均 ≥1 指针",
    }
    with open(STATS_OUT, "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    print(f"[F1] 初稿 -> {os.path.relpath(XLSX_OUT, REPO)}")
    print(f"[F1] 证据索引 -> {os.path.relpath(INDEX_OUT, REPO)}（{n_ptr} 条，PASS {n_pass}）")
    print(f"[F1] 等级分布: {grades}；A/B 占比 = {stats['ab_ratio']}")
    print(f"[F1] 指针类型: {stats['pointer_types']}")


if __name__ == "__main__":
    main()
