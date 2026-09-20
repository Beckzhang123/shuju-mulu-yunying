#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
百丽「业务流程框架汇报」VI Build 构建脚本
Theme Lock v1 | 模板: 2026年PPT基础模版.pptx | pptx-designer 1.0.0b11
结构: 12 页（封面/目录/3章节页/结尾用模板版式，6 内容页自由构建）
"""
import copy
from pptx import Presentation as RawPresentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx_designer.tools.layout import add_slide, copy_decorations, page_header, page_number
from pptx_designer.tools.shapes import rect, rrect, chevron, arrow, oval
from pptx_designer.tools.text import text, multiline

TPL = "/workspace/000skill沉淀/百丽PPT母版/百丽PPT母版/2026年PPT基础模版.pptx"
OUT = "/workspace/output/业务流程框架汇报-百丽母版版.pptx"

# ---- 品牌色（模板锁定） ----
GREEN   = "00B900"  # 主色-绿
GREEN2  = "6AC464"  # 淡绿
YELLOW  = "FFB200"  # 辅色-黄
RED     = "DD613E"  # 辅色-红
BLUE    = "4086EB"  # 辅色-蓝
LBLUE   = "8CB6F3"  # 淡蓝
INK     = "181818"  # 深文字
GRAY    = "5A5A5A"
LGRAY   = "F2F7F2"  # 浅绿灰卡片底
BORDER  = "D9E5D9"
WHITE   = "FFFFFF"
# L1→L5 同源绿色阶
L_BAND = ["00B900", "4CBE4C", "6AC464", "95D695", "C4E8C4"]
L_BAND_DARK_TEXT = [WHITE, WHITE, WHITE, INK, INK]  # 各层上文字色

FONT = "微软雅黑"

def C(hexstr):
    return RGBColor.from_string(hexstr)

# ---- 打开模板 ----
prs = RawPresentation(TPL)
L_COVER, L_TOC, L_CHAPTER, L_END, L_CONTENT = 0, 1, 2, 3, 4  # 版式索引

notes_store = {}  # slide_idx -> note text

def set_note(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt

def add_content_slide(prs, title, kicker=None):
    """默认背景版式 + 标题占位符填充"""
    slide = add_slide(prs, L_CONTENT)
    # 标题占位符填充
    for ph in slide.placeholders:
        if ph.placeholder_format.idx == 0:
            ph.text = title
            for para in ph.text_frame.paragraphs:
                for run in para.runs:
                    run.font.name = FONT
                    run.font.size = Pt(26)
                    run.font.bold = True
                    run.font.color.rgb = C(INK)
            break
    return slide

def tx(slide, l, t, w, h, s, size=12, color=INK, bold=False, align="left", anchor="top", spacing=1.0):
    """原生可编辑文本框"""
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = {"top": MSO_ANCHOR.TOP, "middle": MSO_ANCHOR.MIDDLE, "bottom": MSO_ANCHOR.BOTTOM}[anchor]
    lines = s.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        p.line_spacing = spacing
        r = p.add_run()
        r.text = line
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = C(color)
    return box

# ============================================================
# P1 封面（模板 2026封面 版式）
# ============================================================
s = prs.slides.add_slide(prs.slide_layouts[L_COVER])
for ph in s.placeholders:
    if ph.placeholder_format.idx == 13:
        ph.text = "业务流程框架汇报"
        for para in ph.text_frame.paragraphs:
            for run in para.runs:
                run.font.name = FONT; run.font.size = Pt(40); run.font.bold = True
    elif ph.placeholder_format.idx == 11:
        ph.text = "参考华为实践 · 建立公司业务的「地图坐标系」｜ 2026年9月"
        for para in ph.text_frame.paragraphs:
            for run in para.runs:
                run.font.name = FONT; run.font.size = Pt(14)
set_note(s, "各位领导、各位同事，大家好。今天用15分钟左右，汇报我们参考华为实践梳理的业务流程框架。价值先说在前面：流程框架不是画流程图，而是给公司所有业务活动建立一套统一的「地图坐标系」。今天重点回答两个问题：一是L1到L4分别按什么原则划分；二是怎么保证每一层的颗粒度一致、可比对。")

# ============================================================
# P2 目录（模板目录版式）
# ============================================================
s = prs.slides.add_slide(prs.slide_layouts[L_TOC])
toc = ["01  框架总览：五层金字塔", "02  案例印证：华为 LTC 与离散制造", "03  颗粒度对齐与常见误区", "04  收尾：宗旨落地与讨论", ""]
# 目录版式占位符 idx 11-15
phs = sorted([ph for ph in s.placeholders], key=lambda p: p.placeholder_format.idx)
toc_items = ["01  框架总览：五层金字塔", "02  案例印证：两个 LTC 落地", "03  颗粒度对齐与常见误区", "04  宗旨落地与开放讨论"]
for ph, item in zip(phs, toc_items + [""] * max(0, len(phs) - len(toc_items))):
    if item:
        ph.text = item
        for para in ph.text_frame.paragraphs:
            for run in para.runs:
                run.font.name = FONT; run.font.size = Pt(16)
set_note(s, "汇报分四章：先看华为五层金字塔总览；再用华为LTC和一家离散制造企业的落地做印证；然后讲大家最关心的颗粒度对齐方法和四个常见误区；最后回到我们科技中心宗旨收尾。")

# ============================================================
# 辅助：章节页生成（模板章节页版式）
# ============================================================
def chapter(num, title, sub, note):
    s = prs.slides.add_slide(prs.slide_layouts[L_CHAPTER])
    phs = sorted([ph for ph in s.placeholders], key=lambda p: p.placeholder_format.idx)
    vals = [f"{num:02d}  {title}", sub, "", "", "", ""]
    for ph, v in zip(phs, vals):
        if v:
            ph.text = v
            for para in ph.text_frame.paragraphs:
                for run in para.runs:
                    run.font.name = FONT
                    run.font.size = Pt(18 if phs.index(ph) == 0 else 13)
    set_note(s, note)
    return s

# ============================================================
# P3 章节页 01
# ============================================================
chapter(1, "框架总览", "华为业务流程框架 · 五层金字塔 · 链段块线点",
        "先看整个框架的总纲——华为的五层金字塔。")

# ============================================================
# P4 五层金字塔（内容页）
# ============================================================
s = add_content_slide(prs, "华为业务流程五层金字塔：链 · 段 · 块 · 线 · 点")
# 左侧金字塔（居中梯形堆叠，宽度递增）
cx = 3.4
widths = [3.0, 3.8, 4.6, 5.4, 6.2]
labels = [("L1 流程分类 · 链", "业务价值链主干"), ("L2 流程组 · 段", "运作模式差异化"),
          ("L3 流程 · 块", "业务能力"), ("L4 子流程 · 线", "最小活动单元"),
          ("L5 活动 · 点", "任务级操作")]
y = 1.75
for i, ((t1, t2), w) in enumerate(zip(labels, widths)):
    rect(s, cx - w/2, y, w, 0.72, L_BAND[i])
    tx(s, cx - w/2, y + 0.08, w, 0.3, t1, 13, L_BAND_DARK_TEXT[i], True, "center")
    tx(s, cx - w/2, y + 0.38, w, 0.28, t2, 10, L_BAND_DARK_TEXT[i], False, "center")
    y += 0.82
tx(s, 0.93, 6.15, 5.0, 0.35, "逐级下钻：从战略主干到岗位操作", 12, GRAY, False, "center")
# 右侧：每层回答什么问题（三块）
blocks = [
    ("Why to do — L1 / L2", "为什么要做：支撑公司战略与业务目标，体现业务模型，覆盖全部业务", GREEN, WHITE),
    ("What to do — L3", "要做什么：落实政策与管控要求，聚焦创造客户价值的主业务流", GREEN2, WHITE),
    ("How to do — L4 / L5", "具体怎么做：落实到人和角色，使流程要求可执行", "95D695", INK),
]
by = 1.75
for t1, t2, bg, fg in blocks:
    rrect(s, 7.3, by, 5.1, 1.05, bg)
    tx(s, 7.55, by + 0.14, 4.6, 0.32, t1, 14, fg, True)
    tx(s, 7.55, by + 0.5, 4.6, 0.5, t2, 11, fg, False, "left", "top", 1.05)
    by += 1.25
# 金句条
rrect(s, 7.3, 5.6, 5.1, 0.85, "FFF6E0")
tx(s, 7.5, 5.72, 4.7, 0.6, "层级不是靠「大小」分的，\n是靠「回答什么问题」分的", 14, "B87400", True, "center", "middle", 1.1)
page_number(s, 4, 12)
set_note(s, "华为把业务流程分为五层：L1链以业务价值链映射是主干，出发点是客户价值；L2段抽象运作模式，因业务场景不同而差异化；L3块提炼业务能力；L4线是业务开展的最小活动单元；L5点是任务级操作。右半重点是Why/What/How对照：L1、L2回答为什么做，L3回答要做什么，L4、L5回答具体怎么做。金句：层级不是靠大小分的，是靠回答什么问题分的。")

# ============================================================
# P5 划分原则表（内容页·最核心）
# ============================================================
s = add_content_slide(prs, "划分原则：每一层只用一把尺子")
rows = [
    ("L1 链", "业务价值链", "价值链上相对独立的价值创造过程，客户可感知；边界清晰、不多不重", "LTC"),
    ("L2 段", "运作模式/场景", "同一 L2 内场景同质，L2 之间差异化；不按部门分", "管理线索"),
    ("L3 块", "业务能力", "实现运作模式所需能力；★与 IT 系统选用不相关——架构稳定的锚点", "验证机会点"),
    ("L4 线", "工作流", "业务开展的最小活动单元；再往下是「动作」不是「一件事」；可结合系统描述交互", "分配机会点"),
    ("L5 点", "业务操作", "基于特定系统的任务级操作步骤，直接对应岗位", "机会点归属判断"),
]
col_x = [0.93, 2.1, 3.9, 9.6, 11.5]
col_w = [1.17, 1.8, 5.7, 1.9, 1.4]
# 表头
rect(s, 0.93, 1.5, 11.47, 0.42, GREEN)
for x, w, h_ in zip(col_x, col_w, ["层级", "划分依据", "颗粒度原则", "案例（LTC）", "回答"]):
    pass
headers = ["层级", "划分依据（尺子）", "颗粒度原则", "案例（LTC）", "回答"]
# 调整列：层级/依据/原则/案例/回答
col_x = [0.93, 2.0, 3.7, 9.5, 11.4]
col_w = [1.07, 1.7, 5.8, 1.9, 1.0]
for x, w, hd in zip(col_x, col_w, headers):
    tx(s, x + 0.08, 1.53, w - 0.1, 0.36, hd, 12, WHITE, True, "center", "middle")
ry = 1.92
rh = 0.78
for i, (lv, basis, rule, case) in enumerate(rows):
    bg = WHITE if i % 2 == 0 else LGRAY
    hl = (i == 2)  # L3 行高亮
    rect(s, 0.93, ry, 11.47, rh, "FFF6E0" if hl else bg)
    rect(s, 0.93, ry, 0.08, rh, L_BAND[i])
    tx(s, col_x[0] + 0.1, ry + 0.08, col_w[0], 0.3, lv.split()[0], 13, INK, True)
    tx(s, col_x[0] + 0.1, ry + 0.4, col_w[0], 0.3, lv.split()[1], 11, GRAY)
    tx(s, col_x[1] + 0.05, ry, col_w[1] - 0.1, rh, basis, 12, INK, False, "left", "middle")
    tx(s, col_x[2] + 0.05, ry + 0.06, col_w[2] - 0.15, rh - 0.1, rule, 11, RED if hl else INK, hl, "left", "middle", 1.05)
    tx(s, col_x[3] + 0.05, ry, col_w[3] - 0.1, rh, case, 11, BLUE, False, "left", "middle")
    tx(s, col_x[4] + 0.05, ry, col_w[4] - 0.05, rh, ["Why", "Why", "What", "How", "How"][i], 12, GRAY, True, "center", "middle")
    ry += rh + 0.04
# 底部口诀
rrect(s, 0.93, 6.1, 11.47, 0.75, GREEN)
tx(s, 1.2, 6.18, 11.0, 0.3, "L3 → L4 边界口诀（全框架最容易划错的地方）", 11, "C4E8C4")
tx(s, 1.2, 6.46, 11.0, 0.32, "L3 讲「要具备什么能力」可脱离系统讲清；L4 讲「这件事怎么流转」开始体现系统交互", 13, WHITE, True)
page_number(s, 5, 12)
set_note(s, "这是今天最核心的一页。L1按价值链，每条都是客户可感知的独立价值创造过程；L2按运作模式，同质内聚、差异外分，不按部门分；L3按业务能力，请技术同事特别注意：L3与IT系统选用不相关，这条保证业务架构稳定，系统换了L3不返工；L4按工作流，是最小活动单元；L5是系统里的任务级操作。L3到L4的边界口诀：L3讲要具备什么能力、可脱离系统；L4讲怎么流转、开始体现系统交互。")

# ============================================================
# P6 章节页 02
# ============================================================
chapter(2, "案例印证", "华为 LTC 全景 · 离散制造企业落地",
        "理论讲完，看两个落地案例。")

# ============================================================
# P7 华为 LTC 下钻树
# ============================================================
s = add_content_slide(prs, "案例一：华为 LTC——从 L1 到 L4 的可追溯下钻")
# L1
rrect(s, 0.93, 1.5, 3.2, 0.62, L_BAND[0])
tx(s, 1.05, 1.5, 3.0, 0.62, "L1 · 3.0 LTC 线索到回款（仅一条）", 13, WHITE, True, "left", "middle")
# 连接线
rect(s, 2.5, 2.12, 0.03, 0.25, BORDER)
rect(s, 1.15, 2.36, 5.4, 0.03, BORDER)
# L2 七组（两行）
l2_items = ["市场规划", "管理线索", "管理机会点", "管理合同执行", "管理授权", "管理项目群", "管理合同生命周期"]
l2x, l2y = 0.93, 2.5
for i, name in enumerate(l2_items[:4]):
    w = 1.42
    rrect(s, l2x, l2y, w, 0.52, L_BAND[1])
    tx(s, l2x, l2y, w, 0.52, name, 10.5, WHITE, True, "center", "middle")
    rect(s, l2x + w/2 - 0.015, 2.36, 0.03, 0.14, BORDER)
    l2x += w + 0.06
l2x, l2y = 0.93, 3.12
for i, name in enumerate(l2_items[4:]):
    w = 1.42
    rrect(s, l2x, l2y, w, 0.52, L_BAND[1])
    tx(s, l2x, l2y, w, 0.52, name, 10.5, WHITE, True, "center", "middle")
    l2x += w + 0.06
tx(s, 6.85, 2.55, 2.0, 0.9, "L2 × 7\n每种是相对独立的\n运作模式", 11, GRAY, False, "left", "top", 1.1)
# 下钻虚线（L2管理机会点 -> L3）
rect(s, 3.66, 3.04, 0.03, 0.5, YELLOW)
rect(s, 3.69, 3.52, 0.5, 0.03, YELLOW)
# L3 区
rrect(s, 0.93, 3.72, 8.0, 0.98, "EAF6EA")
tx(s, 1.1, 3.8, 7.7, 0.28, "L3 ·「管理机会点」下的业务能力 —— 命名统一：动词＋业务对象", 11.5, "2E7D2E", True)
l3_items = ["验证机会点", "标前引导", "管理标书", "谈判和生成合同", "管理决策链"]
l3x = 1.1
for name in l3_items:
    w = 1.46
    rrect(s, l3x, 4.12, w, 0.44, L_BAND[2])
    tx(s, l3x, 4.12, w, 0.44, name, 10.5, WHITE, True, "center", "middle")
    l3x += w + 0.06
# 下钻：L3验证机会点 -> L4
rect(s, 1.82, 4.7, 0.03, 0.32, YELLOW)
rect(s, 1.85, 5.0, 0.4, 0.03, YELLOW)
# L4 工作流（chevron）
tx(s, 0.93, 5.06, 3.5, 0.28, "L4 ·「验证机会点」工作流", 11.5, "2E7D2E", True)
l4_items = ["确认机会点", "竞争分析", "分配机会点", "跟踪机会点", "关闭机会点"]
l4x = 0.93
for i, name in enumerate(l4_items):
    chevron(s, l4x, 5.4, 1.62, 0.5, L_BAND[3])
    tx(s, l4x + 0.12, 5.4, 1.45, 0.5, name, 10.5, INK, True, "center", "middle")
    l4x += 1.56
# 右侧要点卡
rrect(s, 9.25, 1.5, 3.15, 4.4, LGRAY)
tx(s, 9.45, 1.68, 2.8, 0.3, "图上看什么", 13, INK, True)
pts = ["L1 一条完整价值链", "L2 七组 = 七种运作模式", "L3 命名高度统一", "L4 完整工作流逐步可执行", "框架是一棵可追溯的树，\n不是五张孤立清单"]
py = 2.1
for p_ in pts:
    rrect(s, 9.45, py, 0.14, 0.14, YELLOW, )
    tx(s, 9.72, py - 0.06, 2.6, 0.6, p_, 11, GRAY, False, "left", "top", 1.1)
    py += 0.75 if "\n" in p_ else 0.62
# 底部黄条
rrect(s, 0.93, 6.15, 11.47, 0.6, "FFF6E0")
tx(s, 1.2, 6.15, 11.0, 0.6, "黄色连线 = 下钻路径：从 L1 任何一条主干，都能逐级钻到 L4 的具体工作流", 12.5, "B87400", True, "left", "middle")
page_number(s, 7, 12)
set_note(s, "华为LTC的L1只有一条：线索到回款。L2拆成七个流程组，每组是一种相对独立的运作模式。L3以管理机会点为例，下面有验证机会点、标前引导、管理标书、谈判和生成合同、管理决策链五项能力，命名统一都是动词加业务对象。L4以验证机会点为例往下钻：确认、竞争分析、分配、跟踪、关闭，是完整工作流。黄色下钻路径说明框架是一棵可追溯的树。")

# ============================================================
# P8 离散制造案例
# ============================================================
s = add_content_slide(prs, "案例二：离散制造企业 LTC——同一地图，另一次落地")
# 上：L1 + L2 八组
rrect(s, 0.93, 1.5, 3.4, 0.55, L_BAND[0])
tx(s, 1.05, 1.5, 3.2, 0.55, "L1 · 3.0 LTC 线索到回款", 12.5, WHITE, True, "left", "middle")
l2b = ["市场规划与目标", "管理市场活动", "管理线索到合同", "管理合同执行",
       "管理授权与行权", "管理合同生命周期", "管理客户关系", "管理渠道与合作伙伴★"]
bx, by = 0.93, 2.2
for i, name in enumerate(l2b):
    w = 2.85
    hl = name.endswith("★")
    rrect(s, bx, by, w, 0.44, RED if hl else L_BAND[1])
    tx(s, bx + 0.1, by, w - 0.15, 0.44, name, 10.5, WHITE, True, "left", "middle")
    bx += w + 0.08
    if (i + 1) % 4 == 0:
        bx = 0.93; by += 0.54
tx(s, 0.93, 3.3, 11.5, 0.3, "★「管理渠道与合作伙伴」为华为清单所无——因业务场景不同，L2 必须差异化定制（这正是「段」的含义）", 11, RED, True)
# 左下：L4 泳道
rrect(s, 0.93, 3.75, 7.3, 2.9, LGRAY)
tx(s, 1.13, 3.88, 6.9, 0.3, "右下角嵌图：L4 级流程泳道图（示意）", 12, INK, True)
lanes = ["销售角色", "渠道角色", "系统支撑"]
ly = 4.3
for ln in lanes:
    rrect(s, 1.13, ly, 1.0, 0.55, WHITE, line=BORDER)
    tx(s, 1.13, ly, 1.0, 0.55, ln, 10, GRAY, False, "center", "middle")
    rect(s, 2.2, ly + 0.26, 5.85, 0.02, BORDER)
    ly += 0.66
# 泳道节点
def lane_node(l, t, w, name, fill, fg=WHITE, size=9.5):
    rrect(s, l, t, w, 0.4, fill)
    tx(s, l, t, w, 0.4, name, size, fg, True, "center", "middle")
lane_node(2.45, 4.38, 1.1, "线索录入", L_BAND[3], INK)
lane_node(3.85, 4.38, 1.1, "商机确认", L_BAND[3], INK)
lane_node(5.25, 4.38, 1.1, "报价审批", L_BAND[3], INK)
lane_node(2.75, 5.04, 1.2, "渠道报备", L_BAND[3], INK)
lane_node(4.25, 5.04, 1.2, "返利核算", L_BAND[3], INK)
lane_node(3.6, 5.7, 1.8, "CRM 系统交互", L_BAND[2], WHITE, 10)
tx(s, 1.13, 6.32, 6.9, 0.28, "L4 已能看清业务步骤、角色分工与系统交互 → 直接作为流程建设与系统需求输入", 10, GRAY)
# 右下：两点 + 启示
rrect(s, 8.45, 3.75, 3.95, 1.32, "EAF6EA")
tx(s, 8.65, 3.86, 3.6, 0.28, "① 框架行业可迁移，L2 必须定制", 11.5, "2E7D2E", True)
tx(s, 8.65, 4.16, 3.6, 0.85, "有渠道、有合作伙伴，场景不同\nL2 就与华为不同——「段」因场景而差异化", 10, GRAY, False, "left", "top", 1.1)
rrect(s, 8.45, 5.2, 3.95, 1.45, "FFF6E0")
tx(s, 8.65, 5.32, 3.6, 0.28, "② 对我们的启示", 11.5, "B87400", True)
tx(s, 8.65, 5.62, 3.6, 0.95, "参考华为 ≠ 照抄华为的 L2 清单\n而是套用 L1–L4 划分方法，\n用百丽自己的业务场景重新定义 L2", 10.5, "B87400", True, "left", "top", 1.12)
page_number(s, 8, 12)
set_note(s, "同是LTC，这家离散制造企业拆出的L2和华为不一样：多了管理渠道与合作伙伴，因为它有渠道场景。这说明框架行业可迁移，但L2必须按本企业运作模式定制。左下L4泳道图能看清步骤、角色、系统交互，可直接作为流程建设与系统需求输入。对我们的启示：套用L1到L4的划分方法，用百丽自己的业务场景重新定义L2，不照抄清单。")

# ============================================================
# P9 章节页 03
# ============================================================
chapter(3, "颗粒度与误区", "三环节保证对齐 · 四个「想当然」避坑",
        "回答大家最关心的问题：怎么保证颗粒度一致、可比对。")

# ============================================================
# P10 颗粒度三环节
# ============================================================
s = add_content_slide(prs, "颗粒度对齐：事前定规则 · 事中做校验 · 事后做检查")
cols = [
    ("事前 · 三条铁律", GREEN, [
        ("每层只用一把尺子", "L1 价值链 / L2 运作模式 / L3 能力 / L4 工作流，禁止混用"),
        ("每层回答一个固定问题", "按 Why / What / How 分层，不按工作量、周期、人数"),
        ("同层同一句话描述", "句式不统一 = 划错了层"),
    ]),
    ("事中 · 三条校验线", GREEN2, [
        ("纵向校验", "向上支撑上级目标，向下可分解或是叶子"),
        ("横向校验", "同层任意两节点抽象程度相当"),
        ("边界校验（MECE）", "不重不漏；L3 必须脱离 IT 系统讲得清"),
    ]),
    ("事后 · 健康度检查", "95D695", [
        ("节点数量分布", "父节点下 3–9 个子节点（7±2）；数量级差 10 倍 = 信号"),
        ("命名规范审计", "句式不统一的节点逐一核对是否放错层"),
        ("变更追溯", "任何 L4 调整须能回答影响哪个 L3、L2"),
    ]),
]
cx = 0.93
for title, accent, items in cols:
    rrect(s, cx, 1.5, 3.75, 4.55, LGRAY)
    rect(s, cx, 1.5, 3.75, 0.55, accent)
    tcolor = WHITE if accent != "95D695" else INK
    tx(s, cx + 0.18, 1.5, 3.4, 0.55, title, 14, tcolor, True, "left", "middle")
    iy = 2.25
    for it, desc in items:
        rrect(s, cx + 0.18, iy + 0.05, 0.1, 0.1, YELLOW)
        tx(s, cx + 0.4, iy - 0.04, 3.2, 0.3, it, 12, INK, True)
        tx(s, cx + 0.4, iy + 0.26, 3.2, 0.85, desc, 10.5, GRAY, False, "left", "top", 1.1)
        iy += 1.24
    cx += 3.93
# 底部结论
rrect(s, 0.93, 6.25, 11.47, 0.6, GREEN)
tx(s, 1.2, 6.25, 11.0, 0.6, "核心：颗粒度由「性质」决定，不由「大小」决定——性质=回答哪类问题、用哪把尺子", 13, WHITE, True, "left", "middle")
page_number(s, 10, 12)
set_note(s, "事前三条铁律：每层只用一把尺子；每层回答一个固定问题；同层同一句话描述。事中三条校验线：纵向支撑上下、横向抽象程度相当、边界MECE不重不漏，且L3必须脱离IT系统讲得清，换了系统就得改的描述说明越界进了L4、L5。事后健康度检查：父节点下3到9个子节点较健康，7±2原则；数量级差出10倍是颗粒度不均的信号。核心：颗粒度由性质决定，不由大小决定。")

# ============================================================
# P11 四误区 2×2
# ============================================================
s = add_content_slide(prs, "常见误区：四个「想当然」")
mis = [
    ("✗ 按部门职责划分流程", "组织一调整，框架就得推倒重来", "✓ 按业务价值链和运作模式划分——组织是流程的承担者，不是流程的边界"),
    ("✗ L3 写成操作说明书", "绑死操作细节，系统一换就返工", "✓ L3 只讲要做什么能力，怎么操作是 L4 / L5 的事"),
    ("✗ L4 写成岗位任务分工", "按岗位切分后工作流被打断", "✓ L4 描述工作流的流转，不按岗位切分"),
    ("✗ 参考标杆照抄 L2 清单", "别家场景照搬，与自身业务对不上", "✓ 框架方法可迁移，L2 必须按本企业业务场景重新定义"),
]
positions = [(0.93, 1.5), (6.85, 1.5), (0.93, 3.95), (6.85, 3.95)]
for (t1, t2, t3), (px, py) in zip(mis, positions):
    rrect(s, px, py, 5.55, 2.28, LGRAY)
    rect(s, px, py, 5.55, 0.52, RED)
    tx(s, px + 0.2, py, 5.2, 0.52, t1, 13, WHITE, True, "left", "middle")
    tx(s, px + 0.2, py + 0.62, 5.2, 0.32, t2, 11, GRAY)
    rrect(s, px + 0.2, py + 1.0, 5.15, 1.1, "EAF6EA")
    tx(s, px + 0.38, py + 1.12, 4.85, 0.9, t3, 11, "2E7D2E", True, "left", "top", 1.12)
# 底部
rrect(s, 0.93, 6.4, 11.47, 0.5, GREEN)
tx(s, 1.2, 6.4, 11.0, 0.5, "共同根源：把「层级」当成组织/文档视角，而不是「回答什么问题」的视角", 12, WHITE, True, "left", "middle")
page_number(s, 11, 12)
set_note(s, "四个误区：一，按部门划流程——组织是流程的承担者不是边界；二，L3写成操作说明书——L3只讲能力；三，L4写成岗位分工——L4讲流转不按岗位切；四，照抄标杆L2清单——方法可迁移，L2必须按自己场景重新定义。共同根源是把层级当成组织或文档视角，而不是回答什么问题的视角。")

# ============================================================
# P12 结尾（模板结尾版式 + 宗旨副文案）
# ============================================================
s = prs.slides.add_slide(prs.slide_layouts[L_END])
tx(s, 0.93, 2.3, 11.47, 0.7, "谢谢 · 欢迎提问", 36, INK, True, "center")
tx(s, 0.93, 3.15, 11.47, 0.4, "特别欢迎就「各层划分原则」与「颗粒度对齐」展开讨论", 15, GRAY, False, "center")
rrect(s, 2.67, 4.0, 8.0, 1.5, LGRAY)
tx(s, 2.87, 4.15, 7.6, 0.3, "百丽科技中心宗旨", 12, "2E7D2E", True, "center")
tx(s, 2.87, 4.5, 7.6, 0.5, "聚焦顾客 · 服务用户 · 呈现过程 · 保障终端", 19, GREEN, True, "center")
tx(s, 2.87, 5.05, 7.6, 0.35, "流程框架正是这四句话的载体：L1 保证聚焦顾客，L4/L5 落到人与系统，分层框架本身即「呈现过程」", 10.5, GRAY, False, "center")
set_note(s, "最后回到我们自己的定位：百丽科技中心宗旨——聚焦顾客，服务用户；呈现过程，保障终端。流程框架建设就是这四句话的载体：以L1客户价值链保证聚焦顾客；以L4、L5落到人和系统保证服务用户、保障终端；呈现过程正是这套L1到L4分层框架本身，让业务流程从战略到执行全程可视、可管、可追溯。我的汇报到这里，欢迎提问。")

# ============================================================
# 保存
# ============================================================
prs.save(OUT)
print(f"[OK] saved -> {OUT}, slides={len(prs.slides.__iter__.__self__._sldIdLst)}")
