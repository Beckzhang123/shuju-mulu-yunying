# -*- coding: utf-8 -*-
"""APQC 8.0 管理IT L1-L5 拆解 Excel 生成脚本"""
import importlib.util
import math
import os
import sys
from datetime import date

DATA_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_XLSX = os.path.join(DATA_DIR, "..", "APQC_8.0_管理IT_L1-L5流程拆解_V1.0.xlsx")

L1_NUM, L1_NAME = "8.0", "管理信息技术（IT）"
L1_DESC = ("管理组织内与信息技术业务相关的流程组。这些流程组包括“开发并管理 IT 客户关系”、"
           "“开发并管理 IT 业务战略”、“开发并管理 IT 韧性与风险”、“管理信息”、"
           "“开发并管理服务/解决方案”、“部署服务/解决方案”以及“创建并管理支持服务/解决方案”。")

MODULES = ["d08_1", "d08_2", "d08_3", "d08_4", "d08_6"]
L2_GROUPS = []
for m in MODULES:
    spec = importlib.util.spec_from_file_location(m, os.path.join(DATA_DIR, m + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    L2_GROUPS.extend(mod.L2_GROUPS)

# ---------- 校验 ----------
n_l3 = sum(len(g[3]) for g in L2_GROUPS)
l4_list = [(l3[0], l4) for g in L2_GROUPS for l3 in g[3] for l4 in l3[3]]
n_l4 = len(l4_list)
n_native_l5 = 0
n_l5_task = 0

def iter_l5(items):
    """展开 L4 下的条目：str 为拆解任务；list 内的 4 元组为 APQC 原生 L5（编号 5 段）。"""
    for it in items:
        if isinstance(it, str):
            yield None, it
        elif isinstance(it, list):
            for sub in it:
                yield sub, None
        else:
            yield it, None

for _, l4 in l4_list:
    for native, task in iter_l5(l4[3]):
        if native is None:
            n_l5_task += 1
            assert 4 <= len(task) <= 30, f"L5任务名称长度异常: {l4[0]} {task}"
        else:
            n_native_l5 += 1
            assert isinstance(native[0], str) and len(native[0].split(".")) == 5, f"原生L5编号异常: {native[0]}"
            n_l5_task += len(native[3])
print(f"校验通过: L2={len(L2_GROUPS)} L3={n_l3} L4={n_l4} 原生L5={n_native_l5} L5任务总数={n_l5_task}")
assert (len(L2_GROUPS), n_l3, n_l4) == (7, 44, 251), "层级数量与预期不符"

# ---------- openpyxl ----------
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(vertical="top", wrap_text=True)
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
HDR_FILL = PatternFill("solid", fgColor="1F4E79")
L1_FILL = PatternFill("solid", fgColor="DDEBF7")
L2_FILL = PatternFill("solid", fgColor="E2EFDA")
L3_FILL = PatternFill("solid", fgColor="FFF2CC")
HDR_FONT = Font(name="微软雅黑", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="微软雅黑", size=9)
BOLD_FONT = Font(name="微软雅黑", size=9, bold=True)

wb = Workbook()

# ========== Sheet1: 说明 ==========
ws0 = wb.active
ws0.title = "说明"
rows0 = [
    ("APQC PCF 8.0 管理信息技术（IT）L1-L5 流程拆解表", ""),
    ("", ""),
    ("版本 / 日期", f"V1.0 / {date.today().isoformat()}"),
    ("变更人", os.environ.get("JAVIS_LOGIN_USERNAME", os.environ.get("JAVIS_LOGIN_USER_EMAIL", "-"))),
    ("来源框架", "APQC 流程分类框架（PCF）8.0 管理信息技术（IT）"),
    ("拆解方法", "参照《业务流程框架汇报旁白_V1.0》链-段-块-线-点方法论"),
    ("", ""),
    ("层级划分原则（速查）", ""),
    ("L1 流程分类 = 链", "业务价值链，回答“为什么做”；对应 8.0 管理信息技术（IT）"),
    ("L2 流程组 = 段", "业务运作模式/场景，回答“按什么模式做”；对应 8.1-8.7 共 7 个流程组"),
    ("L3 流程 = 块", "业务能力，回答“要具备什么能力”，与 IT 系统选型无关；对应 44 个流程"),
    ("L4 子流程 = 线", "工作流，回答“具体怎么流转”，业务开展的最小活动单元；对应 251 个子流程"),
    ("L5 活动 = 点", "业务操作，回答“谁、在哪执行”，任务级操作步骤，基于特定系统；由 L4 含义描述拆解"),
    ("", ""),
    ("L5 拆解口径", "依据每个 L4 的含义描述，拆解为 2-4 个任务级操作步骤，统一“动宾结构”命名；编号形如 8.3.1.10.1 的 APQC 原生条目（共 22 条）以“◆”标注并列出其进一步操作步骤"),
    ("统计", f"L1×1｜L2×7｜L3×44｜L4×251｜APQC原生L5×22｜拆解L5任务×{n_l5_task}"),
]
for r, (a, b) in enumerate(rows0, 1):
    ws0.cell(r, 1, a).font = BOLD_FONT
    ws0.cell(r, 2, b).font = BODY_FONT
    ws0.cell(r, 1).alignment = WRAP
    ws0.cell(r, 2).alignment = WRAP
ws0["A1"].font = Font(name="微软雅黑", size=14, bold=True, color="1F4E79")
for r in (8, 16):
    ws0.cell(r, 1).fill = HDR_FILL
    ws0.cell(r, 1).font = HDR_FONT
ws0.column_dimensions["A"].width = 26
ws0.column_dimensions["B"].width = 100

# ========== Sheet2: L1-L5 拆解明细（每行一个 L4） ==========
ws = wb.create_sheet("L1-L5拆解明细")
headers = ["L1编号", "L1流程分类", "L2编号", "L2流程组", "L2含义描述",
           "L3编号", "L3流程", "L3含义描述",
           "L4编号", "L4子流程", "L4含义描述", "L5活动拆解（任务级操作步骤）"]
widths = [7, 16, 7, 20, 38, 9, 20, 42, 11, 22, 48, 44]
for c, (h, w) in enumerate(zip(headers, widths), 1):
    cell = ws.cell(1, c, h)
    cell.font = HDR_FONT
    cell.fill = HDR_FILL
    cell.alignment = CENTER
    cell.border = BORDER
    ws.column_dimensions[get_column_letter(c)].width = w

SEQ = "①②③④⑤⑥⑦⑧⑨⑩"

def l5_text(items):
    parts = []
    plain = [it for it in items if isinstance(it, str)]
    if plain:
        parts.append("\n".join(f"{SEQ[i]} {t}" for i, t in enumerate(plain)))
    for it in items:
        if isinstance(it, list):
            for sub in it:
                steps = "；".join(f"{SEQ[j]} {s}" for j, s in enumerate(sub[3]))
                parts.append(f"◆ {sub[0]} {sub[1]}\n{steps}")
    return "\n".join(parts)

row = 2
merge_jobs = []  # (c1, c2, r1, r2, fill)
for g in L2_GROUPS:  # L2
    r2_start = row
    for l3 in g[3]:  # L3
        r3_start = row
        for l4 in l3[3]:  # L4
            vals = [L1_NUM, L1_NAME, g[0], g[1], g[2],
                    l3[0], l3[1], l3[2], l4[0], l4[1], l4[2], l5_text(l4[3])]
            for c, v in enumerate(vals, 1):
                cell = ws.cell(row, c, v)
                cell.font = BODY_FONT
                cell.alignment = WRAP
                cell.border = BORDER
            row += 1
        merge_jobs.append((6, 8, r3_start, row - 1, L3_FILL))
    merge_jobs.append((3, 5, r2_start, row - 1, L2_FILL))
merge_jobs.append((1, 2, 2, row - 1, L1_FILL))
for c1, c2, r1, r2, fill in merge_jobs:
    ws.merge_cells(start_row=r1, start_column=c1, end_row=r2, end_column=c2)
    for rr in range(r1, r2 + 1):
        for cc in range(c1, c2 + 1):
            ws.cell(rr, cc).border = BORDER
            ws.cell(rr, cc).fill = fill
    ws.cell(r1, c1).alignment = CENTER
    if c2 > c1 + 1:  # 含义描述列保持顶端对齐
        ws.cell(r1, c1 + 2).alignment = WRAP

def est_height(vals, widths):
    lines = 1
    for v, w in zip(vals, widths):
        if v is None:
            continue
        n = 0
        for seg in str(v).split("\n"):
            n += max(1, math.ceil(len(seg) / max(w - 1, 4)))
        lines = max(lines, n)
    return min(lines * 13.8 + 6, 409)

for rr in range(2, row):
    ws.row_dimensions[rr].height = est_height(
        [ws.cell(rr, c).value for c in (5, 8, 11, 12)], [widths[i] for i in (4, 7, 10, 11)])
ws.freeze_panes = "C2"
ws.sheet_view.zoomScale = 85
print(f"明细表: {row - 2} 行 L4")

# ========== Sheet3: 层级结构总览 ==========
ws2 = wb.create_sheet("层级结构总览")
h2 = ["层级", "定位（链段块线点）", "编号", "名称", "含义描述", "上级编号", "直接子项数"]
w2 = [8, 16, 12, 30, 80, 10, 10]
for c, (h, w) in enumerate(zip(h2, w2), 1):
    cell = ws2.cell(1, c, h)
    cell.font = HDR_FONT
    cell.fill = HDR_FILL
    cell.alignment = CENTER
    cell.border = BORDER
    ws2.column_dimensions[get_column_letter(c)].width = w

POS = {1: "链", 2: "段", 3: "块", 4: "线", 5: "点"}
LEVEL_FILL = {1: L1_FILL, 2: L2_FILL, 3: L3_FILL, 4: None, 5: PatternFill("solid", fgColor="FBE5D6")}

def tree_row(level, num, name, desc, parent, nchild, fill):
    global trow
    vals = [f"L{level}", POS[level], num, name, desc, parent, nchild]
    for c, v in enumerate(vals, 1):
        cell = ws2.cell(trow, c, v)
        cell.font = BODY_FONT if level > 1 else BOLD_FONT
        cell.alignment = CENTER if c in (1, 2, 3, 6, 7) else WRAP
        cell.border = BORDER
        if fill:
            cell.fill = fill
    trow += 1

trow = 2
tree_row(1, L1_NUM, L1_NAME, L1_DESC, "-", len(L2_GROUPS), L1_FILL)
for g in L2_GROUPS:
    tree_row(2, g[0], g[1], g[2], L1_NUM, len(g[3]), L2_FILL)
    for l3 in g[3]:
        tree_row(3, l3[0], l3[1], l3[2], g[0], len(l3[3]), L3_FILL)
        for l4 in l3[3]:
            native_count = sum(len(it) for it in l4[3] if isinstance(it, list))
            tree_row(4, l4[0], l4[1], l4[2], l3[0], len(l4[3]), None)
            for it in l4[3]:
                if isinstance(it, list):
                    for sub in it:
                        tree_row(5, sub[0], sub[1], sub[2], l4[0], len(sub[3]), LEVEL_FILL[5])
ws2.freeze_panes = "A2"
ws2.sheet_view.zoomScale = 85
ws2.auto_filter.ref = f"A1:G{trow - 1}"
print(f"总览表: {trow - 2} 行")

wb.save(OUT_XLSX)
print(f"已生成: {os.path.abspath(OUT_XLSX)}")
