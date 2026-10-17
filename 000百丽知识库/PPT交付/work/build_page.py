#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图1-4 传统数据与智能时代数据 → 百丽原生双栏比较页（可交付稿）
基于 2026基础模版.pptx 副本，全部原生形状/文本，对象命名对齐 native_effects_example.json。
"""
import copy, shutil
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/01-draft.pptx"

# ---- 色板（联合编码：蓝=传统/IT，绿=智能/演进；文字标签始终在场承担语义）----
BLUE_D, BLUE_M, BLUE_P = RGBColor(0x23, 0x5C, 0x91), RGBColor(0x39, 0x7D, 0xB6), RGBColor(0xEA, 0xF2, 0xF9)
GREEN_D, GREEN_M, GREEN_P = RGBColor(0x00, 0x6D, 0x00), RGBColor(0x00, 0x9F, 0x00), RGBColor(0xED, 0xF6, 0xE8)
INK, GRAY = RGBColor(0x33, 0x33, 0x33), RGBColor(0x70, 0x70, 0x70)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

def set_run(r, text, size, bold=False, color=INK, name="微软雅黑"):
    r.text = text
    f = r.font
    f.size, f.bold, f.name = Pt(size), bold, name
    f.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', name)

def box(shape, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, wrap=True):
    tf = shape.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(4)
    tf.margin_top = tf.margin_bottom = Pt(2)
    for i, spec in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(1)
        set_run(p.add_run(), spec[0], spec[1], spec[2] if len(spec) > 2 else False,
                spec[3] if len(spec) > 3 else INK)

def solid(sh, color=None, line=None, line_w=None):
    if color is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = color
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w or 0.75)

def add(shapes, st, x, y, w, h, name):
    sh = shapes.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.name = name
    sh.shadow.inherit = False
    return sh

# ---- 建文稿：母版副本 → 清页 → 版式9 加一页 ----
shutil.copy(SRC, OUT)
prs = Presentation(OUT)
sldIdLst = prs.slides._sldIdLst
for sld in list(sldIdLst):
    prs.part.drop_rel(sld.get(qn('r:id')))
    sldIdLst.remove(sld)
slide = prs.slides.add_slide(prs.slide_layouts[9])
shapes = slide.shapes

# ---- 标题区（自绘，不占 TITLE 占位符以免版式字体干扰）----
t = add(shapes, MSO_SHAPE.RECTANGLE, 0, 18, 960, 40, "page_title_bar")
solid(t, None)
box(t, [("传统数据与智能时代数据", 20, True, RGBColor(0x1A, 0x3C, 0x6E))], PP_ALIGN.CENTER)
sub = add(shapes, MSO_SHAPE.RECTANGLE, 0, 54, 960, 16, "page_subtitle")
solid(sub, None)
box(sub, [("图 1-4 ｜ 资料来源：《本体驱动的AI数据管理》", 9, False, GRAY)], PP_ALIGN.CENTER)

# ---- 双栏面板 ----
PANEL_Y, PANEL_H = 82, 402
lp = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, 26, PANEL_Y, 446, PANEL_H, "traditional_panel")
solid(lp, BLUE_P, None)
rp = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, 488, PANEL_Y, 446, PANEL_H, "intelligent_panel")
solid(rp, GREEN_P, None)

lh = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, 42, PANEL_Y + 12, 414, 40, "traditional_header")
solid(lh, BLUE_D)
box(lh, [("传统数据 ｜ 业务静态事实的结构化记录和贯通", 12.5, True, WHITE)], PP_ALIGN.CENTER)
rh = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, 504, PANEL_Y + 12, 414, 40, "intelligent_header")
solid(rh, GREEN_D)
box(rh, [("智能时代数据 ｜ 驱动智能体持续进化的“燃料”", 12.5, True, WHITE)], PP_ALIGN.CENTER)

def section(shapes, x, y, title, color):
    s = add(shapes, MSO_SHAPE.RECTANGLE, x, y, 414, 18, f"sec_{title}_{x}")
    solid(s, None)
    box(s, [(title, 10.5, True, color)])
    return y + 20

# ---- 管理对象 ----
y = section(shapes, 42, PANEL_Y + 60, "管理对象", RGBColor(0x1F, 0x4E, 0x79))
lt = add(shapes, MSO_SHAPE.RECTANGLE, 42, y, 414, 34, "l_obj_text")
solid(lt, None)
box(lt, [("企业流程中可量化、可结构化的事实记录——业务活动的“结果记录”，具有明确格式", 9.5, False, INK)])
y2 = section(shapes, 504, PANEL_Y + 60, "管理对象", RGBColor(0x1E, 0x6B, 0x1E))
rt = add(shapes, MSO_SHAPE.RECTANGLE, 504, y2, 414, 34, "r_obj_text")
solid(rt, None)
box(rt, [("业务事实背后的业务本质：因果关系、业务规则、决策逻辑、经验规律", 9.5, False, INK)])

# ---- 图标卡行 ----
CARD_Y, CARD_H = 196, 86
L_CARDS = [("交易记录", "订单/流水/出入库"), ("客户信息", "档案/标签/联系方式"),
           ("库存数据", "在库/在途/周转"), ("系统日志", "操作/接口/异常")]
R_CARDS = [("流程设计管理逻辑", "流程节点为什么要审批？"),
           ("业务决策逻辑", "客户流失的深层原因？"),
           ("知识复用逻辑", "历史成功因素如何复用？")]

def icon(shapes, kind, cx, cy, accent):
    """简形线框图标（全原生形状，可编辑）。"""
    g = []
    if kind == 0:      # 交易记录：表格
        g = [(MSO_SHAPE.RECTANGLE, -11, -8, 22, 16), (MSO_SHAPE.RECTANGLE, -11, -3, 22, 0.8),
             (MSO_SHAPE.RECTANGLE, -3, -8, 0.8, 16)]
    elif kind == 1:    # 客户信息：人形
        g = [(MSO_SHAPE.OVAL, -4, -9, 8, 8), (MSO_SHAPE.ROUNDED_RECTANGLE, -7, 0, 14, 8)]
    elif kind == 2:    # 库存：三层
        g = [(MSO_SHAPE.ROUNDED_RECTANGLE, -11, -8, 22, 4.5),
             (MSO_SHAPE.ROUNDED_RECTANGLE, -11, -2.2, 22, 4.5),
             (MSO_SHAPE.ROUNDED_RECTANGLE, -11, 3.6, 22, 4.5)]
    elif kind == 3:    # 日志：文档+横线
        g = [(MSO_SHAPE.RECTANGLE, -8, -9, 16, 18), (MSO_SHAPE.RECTANGLE, -5, -5, 10, 0.8),
             (MSO_SHAPE.RECTANGLE, -5, -1, 10, 0.8), (MSO_SHAPE.RECTANGLE, -5, 3, 7, 0.8)]
    elif kind == 4:    # 流程：三方块连线
        g = [(MSO_SHAPE.RECTANGLE, -11, -2.5, 6, 5), (MSO_SHAPE.RECTANGLE, -3, -2.5, 6, 5),
             (MSO_SHAPE.RECTANGLE, 5, -2.5, 6, 5), (MSO_SHAPE.RECTANGLE, -5, -0.5, 2, 0.8),
             (MSO_SHAPE.RECTANGLE, 3, -0.5, 2, 0.8)]
    elif kind == 5:    # 决策：菱形
        g = [(MSO_SHAPE.DIAMOND, -8, -8, 16, 16)]
    else:              # 知识复用：双文档
        g = [(MSO_SHAPE.RECTANGLE, -9, -6, 12, 14), (MSO_SHAPE.RECTANGLE, -3, -9, 12, 14)]
    for i, (st, dx, dy, w, h) in enumerate(g):
        s = add(shapes, st, cx + dx, cy + dy, w, h, f"ic_{kind}_{i}")
        solid(s, None, accent, 1.1)

for i, (name, note) in enumerate(L_CARDS):
    x = 42 + i * 106
    c = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x, CARD_Y, 98, CARD_H, f"l_card_{i}")
    solid(c, WHITE, BLUE_M, 0.75)
    icon(shapes, i, x + 49, CARD_Y + 24, BLUE_M)
    lb = add(shapes, MSO_SHAPE.RECTANGLE, x + 2, CARD_Y + 40, 94, 14, f"l_card_lbl_{i}")
    solid(lb, None)
    box(lb, [(name, 9.5, True, RGBColor(0x1F, 0x4E, 0x79))], PP_ALIGN.CENTER)
    nb = add(shapes, MSO_SHAPE.RECTANGLE, x + 2, CARD_Y + 56, 94, 24, f"l_card_note_{i}")
    solid(nb, None)
    box(nb, [(note, 8, False, GRAY)], PP_ALIGN.CENTER)

for i, (name, q) in enumerate(R_CARDS):
    x = 504 + i * 140
    c = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x, CARD_Y, 132, CARD_H, f"r_card_{i}")
    solid(c, WHITE, GREEN_M, 0.75)
    icon(shapes, i + 4, x + 66, CARD_Y + 24, GREEN_M)
    lb = add(shapes, MSO_SHAPE.RECTANGLE, x + 4, CARD_Y + 40, 124, 14, f"r_card_lbl_{i}")
    solid(lb, None)
    box(lb, [(name, 9.5, True, RGBColor(0x1E, 0x6B, 0x1E))], PP_ALIGN.CENTER)
    qb = add(shapes, MSO_SHAPE.RECTANGLE, x + 4, CARD_Y + 56, 124, 24, f"r_card_q_{i}")
    solid(qb, None)
    box(qb, [(q, 8, False, GRAY)], PP_ALIGN.CENTER)

# ---- 核心目标 ----
y = section(shapes, 42, 292, "核心目标", RGBColor(0x1F, 0x4E, 0x79))
lt2 = add(shapes, MSO_SHAPE.RECTANGLE, 42, y, 414, 32, "l_goal_text")
solid(lt2, None)
box(lt2, [("准确性·完整性·一致性·安全性——支撑企业 IT 化运行", 9.5, False, INK)])
y2 = section(shapes, 504, 292, "核心目标", RGBColor(0x1E, 0x6B, 0x1E))
rt2 = add(shapes, MSO_SHAPE.RECTANGLE, 504, y2, 414, 32, "r_goal_text")
solid(rt2, None)
box(rt2, [("可计算·可迭代·可复用的数字模型——实现数据价值跃升", 9.5, False, INK)])

# ---- 底部图形带 ----
BAND_Y, BAND_H = 352, 118
ib = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, 42, BAND_Y, 414, BAND_H, "it_result")
solid(ib, BLUE_M)
iblbl = add(shapes, MSO_SHAPE.RECTANGLE, 54, BAND_Y + 6, 390, 14, "it_result_label")
solid(iblbl, None)
box(iblbl, [("数据治理四性 ｜ 支撑 IT 化运行", 9, True, WHITE)])
# 左：中心“数据”+四属性横排归属（细线表达归属，不表达流向）
center = add(shapes, MSO_SHAPE.OVAL, 96, BAND_Y + 34, 64, 56, "l_hub_data")
solid(center, WHITE, BLUE_D, 1.2)
box(center, [("数据", 13, True, BLUE_D)], PP_ALIGN.CENTER)
PROPS = ["准确性", "完整性", "一致性", "安全性"]
for i, pname in enumerate(PROPS):
    px = 196 + i * 62
    p = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, px, BAND_Y + 48, 56, 26, f"l_prop_{i}")
    solid(p, WHITE, BLUE_M, 0.9)
    box(p, [(pname, 8.5, False, RGBColor(0x1F, 0x4E, 0x79))], PP_ALIGN.CENTER)
    cn = shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(160), Pt(BAND_Y + 62), Pt(px), Pt(BAND_Y + 61))
    cn.name = f"l_prop_link_{i}"
    cn.line.color.rgb = BLUE_M
    cn.line.width = Pt(0.75)

# 右：数据➤信息➤知识➤智慧 渐进链条（model_band 带体）
mb = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, 504, BAND_Y, 414, BAND_H, "model_band")
solid(mb, GREEN_M)
mb_lbl = add(shapes, MSO_SHAPE.RECTANGLE, 516, BAND_Y + 6, 390, 14, "model_band_label")
solid(mb_lbl, None)
box(mb_lbl, [("“数据—信息—知识—智慧”跃升", 9, True, WHITE)])
CHAIN = [("数据", 0xE3, 0xF2, 0xDF), ("信息", 0xB8, 0xE6, 0xB0), ("知识", 0x5F, 0xC7, 0x5A), ("智慧", 0x00, 0x8B, 0x00)]
for i, (cname, r_, g_, b_) in enumerate(CHAIN):
    ch = add(shapes, MSO_SHAPE.CHEVRON, 516 + i * 100, BAND_Y + 40, 96, 42, f"r_chain_{i}")
    solid(ch, RGBColor(r_, g_, b_))
    dark_text = i < 2
    box(ch, [(cname, 11.5, True, RGBColor(0x1E, 0x4E, 0x1E) if dark_text else WHITE)], PP_ALIGN.CENTER)

# ---- 页脚品牌 ----
f1 = add(shapes, MSO_SHAPE.RECTANGLE, 26, 506, 300, 16, "footer_left")
solid(f1, None)
box(f1, [("百丽国际 ｜ 科技中心", 8.5, False, GRAY)])
f2 = add(shapes, MSO_SHAPE.RECTANGLE, 634, 506, 300, 16, "footer_right")
solid(f2, None)
box(f2, [("2026 ｜ 数据治理宣讲", 8.5, False, GRAY)], PP_ALIGN.RIGHT)

prs.save(OUT)
print(f"built: {OUT}, shapes={len(slide.shapes)}")
