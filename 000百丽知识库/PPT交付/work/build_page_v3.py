#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""图1-4 对比页 v2（升级版）：按 A 版标准 + belle_design_system_v3 重制
升级点：结论式标题三层/非对称分栏/横幅头/投屏字号阶梯/横条图标卡+accent竖条/
图标描边深一档/栏内分隔线/四性浅底胶囊+垂直支撑箭头/it_result 独立结论行/右栏三层结构
"""
import shutil
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/21-draft-v3.pptx"

# 设计 token（belle_design_system_v3）
BLUE_D, BLUE_LINE = RGBColor(0x23, 0x5C, 0x91), RGBColor(0x2A, 0x66, 0x9B)
GREEN_D, GREEN_LINE = RGBColor(0x00, 0x6D, 0x00), RGBColor(0x2E, 0x7D, 0x2E)
ACC_BLUE, ACC_GREEN = RGBColor(0xB5, 0xD1, 0xEB), RGBColor(0xCD, 0xDF, 0xC8)
DIV_BLUE, DIV_GREEN = RGBColor(0xD3, 0xE2, 0xED), RGBColor(0xCD, 0xDF, 0xC8)
QUAD_BG = RGBColor(0xE3, 0xEE, 0xF7)
DIKW_BG, DIKW_END, DIKW_LN = RGBColor(0xDD, 0xED, 0xD5), RGBColor(0x00, 0x8B, 0x00), RGBColor(0x00, 0x8B, 0x00)
BRAND = RGBColor(0x00, 0xB9, 0x00)
INK, GRAY, WHITE = RGBColor(0x18, 0x18, 0x18), RGBColor(0x76, 0x76, 0x76), RGBColor(0xFF, 0xFF, 0xFF)
TITLE_BLUE, TITLE_GREEN = RGBColor(0x1F, 0x4E, 0x79), RGBColor(0x1E, 0x6B, 0x1E)

def set_run(r, text, size, bold=False, color=INK):
    r.text = text
    f = r.font
    f.size, f.bold, f.name = Pt(size), bold, "微软雅黑"
    f.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', "微软雅黑")

def box(shape, lines, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE):
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(6)
    tf.margin_top = tf.margin_bottom = Pt(1)
    for i, spec in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        set_run(p.add_run(), spec[0], spec[1], spec[2] if len(spec) > 2 else False,
                spec[3] if len(spec) > 3 else INK)

def solid(sh, color=None, line=None, lw=1.0):
    if color is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = color
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)

def add(shapes, st, x, y, w, h, name):
    sh = shapes.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.name = name
    sh.shadow.inherit = False
    return sh


def hair(cx, cy, w, h, lc, name):
    s = add(sp, MSO_SHAPE.RECTANGLE, cx, cy, w, h, name)
    solid(s, None, lc, 0.9)
    return s

def fine_icon(kind, cx, cy, lc):
    """精绘图标（Kimi 基准 5-8 微形状：白填充+色描边+hairline+不等距节奏）"""
    p = f"f{kind}_"
    if kind == 0:    # 交易记录：纸+3内线
        add(sp, MSO_SHAPE.RECTANGLE, cx - 8, cy - 10.5, 16, 21, p + "paper"); solid(sp[-1] if False else slide.shapes[-1], WHITE, lc, 1.1)
        for k in range(3):
            hair(cx - 4, cy - 5 + k * 4, 8, 0.05, lc, p + f"r{k}")
    elif kind == 1:  # 客户：卡+头像+身线+2信息线
        add(sp, MSO_SHAPE.RECTANGLE, cx - 10.5, cy - 9.5, 21, 19, p + "card"); solid(slide.shapes[-1], WHITE, lc, 1.1)
        add(sp, MSO_SHAPE.OVAL, cx - 6.5, cy - 6, 5, 5, p + "head"); solid(slide.shapes[-1], WHITE, lc, 0.9)
        hair(cx - 7.5, cy + 0.5, 7, 0.05, lc, p + "body")
        hair(cx + 2.5, cy - 5, 5, 0.05, lc, p + "i0")
        hair(cx + 2.5, cy - 1, 5, 0.05, lc, p + "i1")
    elif kind == 2:  # 库存：3箱品字+中线
        for dx, dy, n in ((-7.5, 1, "b0"), (7.5 - 10, 1, "b1"), (-2.5, -8, "b2")):
            add(sp, MSO_SHAPE.RECTANGLE, cx + dx, cy + dy, 10, 9, p + n); solid(slide.shapes[-1], WHITE, lc, 1.0)
            hair(cx + dx + 4, cy + dy, 0.05, 3, lc, p + n + "m")
    elif kind == 3:  # 日志：终端窗+顶线+2箭头+光标
        add(sp, MSO_SHAPE.RECTANGLE, cx - 11, cy - 9, 22, 18, p + "frame"); solid(slide.shapes[-1], WHITE, lc, 1.1)
        hair(cx - 11, cy - 4, 22, 0.05, lc, p + "top")
        add(sp, MSO_SHAPE.ISOSCELES_TRIANGLE, cx - 7, cy - 2.5, 3, 2, p + "c0"); solid(slide.shapes[-1], lc, None); sp[-1] if False else None
        add(sp, MSO_SHAPE.ISOSCELES_TRIANGLE, cx - 7, cy + 0.5, 3, 2, p + "c1"); solid(slide.shapes[-1], lc, None)
        hair(cx - 2, cy + 2.5, 6, 0.05, lc, p + "prompt")
    elif kind == 4:  # 流程：不等距3节点+连线（中节点大）
        add(sp, MSO_SHAPE.RECTANGLE, cx - 13, cy - 4, 9, 8, p + "a"); solid(slide.shapes[-1], WHITE, lc, 1.0)
        add(sp, MSO_SHAPE.RECTANGLE, cx - 5.5, cy - 5, 11, 10, p + "b"); solid(slide.shapes[-1], WHITE, lc, 1.1)
        add(sp, MSO_SHAPE.RECTANGLE, cx + 8, cy - 4, 9, 8, p + "c"); solid(slide.shapes[-1], WHITE, lc, 1.0)
        hair(cx - 4, cy, 0.05 and 5, 0.05, lc, p + "ab"); 
        hair(cx + 5.5, cy, 2.5, 0.05, lc, p + "bc")
    elif kind == 5:  # 决策：hub+4辐射+4端节点
        add(sp, MSO_SHAPE.OVAL, cx - 5, cy - 5, 10, 10, p + "hub"); solid(slide.shapes[-1], WHITE, lc, 1.1)
        for k, (dx, dy) in enumerate(((-11.5, -4), (5.5, -4), (-11.5, 3), (5.5, 3))):
            hair(cx + dx + 2.5, cy + dy + 2, 9, 0.05, lc, p + f"l{k}")
            add(sp, MSO_SHAPE.OVAL, cx + dx - 1.5, cy + dy - 2.5, 6, 6, p + f"n{k}"); solid(slide.shapes[-1], WHITE, lc, 0.9)
    else:            # 复用：双文档错位+传递线+文行
        add(sp, MSO_SHAPE.RECTANGLE, cx - 14, cy - 8.5, 13, 17, p + "old"); solid(slide.shapes[-1], WHITE, lc, 1.0)
        add(sp, MSO_SHAPE.RECTANGLE, cx + 1, cy - 8.5, 13, 17, p + "new"); solid(slide.shapes[-1], WHITE, lc, 1.1)
        hair(cx - 1, cy, 2 + 4, 0.05, lc, p + "pass")
        for k in range(2):
            hair(cx - 11, cy - 4 + k * 4, 7, 0.05, lc, p + f"or{k}")
            hair(cx + 4, cy - 4 + k * 4, 7, 0.05, lc, p + f"nr{k}")

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)
slide = prs.slides.add_slide(prs.slide_layouts[9])
sp = slide.shapes

# ===== 标题三层（结论式 + 灰引言 + 品牌绿 accent 线）=====
t = add(sp, MSO_SHAPE.RECTANGLE, 36, 21, 888, 39, "page_title"); solid(t)
box(t, [("传统数据与智能时代数据：从记录事实到驱动智能", 26, True, TITLE_BLUE)], PP_ALIGN.CENTER)
st = add(sp, MSO_SHAPE.RECTANGLE, 37, 63, 885, 22, "page_subtitle"); solid(st)
box(st, [("从业务静态事实的结构化记录，拓展为承载业务本质、驱动智能体持续进化的知识资产（图 1-4）", 13, False, GRAY)], PP_ALIGN.CENTER)
ac = add(sp, MSO_SHAPE.RECTANGLE, 37, 92, 42, 3, "title_brand_accent"); solid(ac, BRAND)

# ===== 非对称双栏（左 405 / 右 465）=====
lp = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 36, 117, 405, 374, "traditional_panel"); solid(lp, RGBColor(0xFA, 0xFC, 0xFE))
rp = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 459, 117, 465, 374, "intelligent_panel"); solid(rp, RGBColor(0xFC, 0xFD, 0xF9))
lh = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 36, 117, 405, 49, "traditional_header"); solid(lh, BLUE_D)
rh = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 459, 117, 465, 49, "intelligent_header"); solid(rh, GREEN_D)
lt = add(sp, MSO_SHAPE.RECTANGLE, 54, 118, 360, 33, "traditional_title"); solid(lt)
box(lt, [("传统数据", 23, True, WHITE)])
lpo = add(sp, MSO_SHAPE.RECTANGLE, 55, 150, 363, 16, "traditional_positioning"); solid(lpo)
box(lpo, [("业务静态事实的结构化记录与贯通", 12.5, False, WHITE)])
it_ = add(sp, MSO_SHAPE.RECTANGLE, 477, 118, 425, 33, "intelligent_title"); solid(it_)
box(it_, [("智能时代数据", 23, True, WHITE)])
ipo = add(sp, MSO_SHAPE.RECTANGLE, 478, 150, 426, 16, "intelligent_positioning"); solid(ipo)
box(ipo, [("承载业务本质，驱动智能体持续进化", 12.5, False, WHITE)])

# ===== 管理对象（双语式节标签）=====
lo = add(sp, MSO_SHAPE.RECTANGLE, 54, 180, 369, 19, "traditional_object_label"); solid(lo)
box(lo, [("管理对象 / 业务事实", 12, True, TITLE_BLUE)])
lo2 = add(sp, MSO_SHAPE.RECTANGLE, 54, 203, 369, 44, "traditional_object"); solid(lo2)
box(lo2, [("可量化、可结构化的事实记录——业务活动的“结果记录”，具有明确格式", 16.5, False, INK)])
io = add(sp, MSO_SHAPE.RECTANGLE, 477, 180, 429, 19, "intelligent_object_label"); solid(io)
box(io, [("管理对象 / 事实背后的业务本质", 12, True, TITLE_GREEN)])
io2 = add(sp, MSO_SHAPE.RECTANGLE, 477, 203, 429, 44, "intelligent_object"); solid(io2)
box(io2, [("因果关系、业务规则、决策逻辑、经验规律", 16.5, False, INK)])

# ===== 图标横条卡（accent 竖条 + 图标左 + 标签右 + 描边深一档）=====
def hcard(x, y, w, label, accent, line_c, note=None):
    c = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, 36, f"tile_{label}")
    solid(c, WHITE)
    a = add(sp, MSO_SHAPE.RECTANGLE, x, y, 3, 36, f"accent_{label}")
    solid(a, accent)
    if note:
        lb = add(sp, MSO_SHAPE.RECTANGLE, x + 52, y + 2, w - 58, 17, f"lbl_{label}")
        solid(lb)
        box(lb, [(label, 12, True, INK)])
        nb = add(sp, MSO_SHAPE.RECTANGLE, x + 52, y + 18, w - 58, 15, f"note_{label}")
        solid(nb)
        box(nb, [(note, 8.5, False, GRAY)])
    else:
        lb = add(sp, MSO_SHAPE.RECTANGLE, x + 52, y, w - 58, 36, f"lbl_{label}")
        solid(lb)
        box(lb, [(label, 16, True, INK)])
    return line_c

def icon_row(kind, cx, cy, lc):
    """线框图标（描边深一档）"""
    def S(st, dx, dy, w, h, i):
        s = add(sp, st, cx + dx, cy + dy, w, h, f"ic{kind}_{i}")
        solid(s, None, lc, 1.0)
    if kind == 0:   S(MSO_SHAPE.RECTANGLE, -8, -10, 16, 21, 0); [S(MSO_SHAPE.RECTANGLE, -5, -6 + k * 4, 10, 0.9, k+1) for k in range(3)]
    elif kind == 1: S(MSO_SHAPE.RECTANGLE, -10, -9, 21, 19, 0); S(MSO_SHAPE.OVAL, -4, -5, 5, 5, 1); S(MSO_SHAPE.RECTANGLE, -5, 2, 11, 8, 2)
    elif kind == 2: [S(MSO_SHAPE.ROUNDED_RECTANGLE, -11, -9 + k * 6.5, 22, 4.5, k) for k in range(3)]
    elif kind == 3: S(MSO_SHAPE.RECTANGLE, -8, -10, 16, 20, 0); [S(MSO_SHAPE.RECTANGLE, -5, -6 + k * 5, 10, 0.9, k+1) for k in range(3)]
    elif kind == 4: [S(MSO_SHAPE.RECTANGLE, -11 + k * 8, -3, 6, 6, k) for k in range(3)]; S(MSO_SHAPE.RECTANGLE, -5, -0.5, 4, 0.9, 3); S(MSO_SHAPE.RECTANGLE, 3, -0.5, 3, 0.9, 4)
    elif kind == 5: S(MSO_SHAPE.DIAMOND, -8, -8, 16, 16, 0); S(MSO_SHAPE.OVAL, -1.5, -1.5, 3, 3, 1)
    else:           S(MSO_SHAPE.RECTANGLE, -10, -6, 13, 15, 0); S(MSO_SHAPE.RECTANGLE, -3, -10, 13, 15, 1)

L = [("交易记录", "订单 · 流水 · 出入库"), ("客户信息", "档案 · 标签 · 联系方式"),
     ("库存数据", "在库 · 在途 · 周转"), ("系统日志", "操作 · 接口 · 异常")]
for i, (name, note) in enumerate(L):
    x, y = 54 + (i % 2) * 191, 260 + (i // 2) * 44
    hcard(x, y, 178, name, ACC_BLUE, BLUE_LINE, note)
    fine_icon(i, x + 28, y + 18, BLUE_LINE)
R = [("流程设计管理逻辑", "为什么某流程节点需要审批？"), ("业务决策逻辑", "某类客户流失率高深层原因是什么？"), ("知识复用逻辑", "成功项目的关键因素如何复用于新项目？")]
for i, (name, q) in enumerate(R):
    x = 477 + i * 147.5
    c = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, x, 256, 134, 89, f"rtile_{i}")
    solid(c, WHITE, None)
    a = add(sp, MSO_SHAPE.RECTANGLE, x, 256, 3, 89, f"raccent_{i}")
    solid(a, ACC_GREEN)
    fine_icon(i + 4, x + 67, 275, GREEN_LINE)
    lb = add(sp, MSO_SHAPE.RECTANGLE, x + 3, 285, 128, 22, f"rlbl_{i}")
    solid(lb)
    box(lb, [(name, 14, True, INK)], PP_ALIGN.CENTER)
    qb = add(sp, MSO_SHAPE.RECTANGLE, x + 3, 308, 128, 33, f"rq_{i}")
    solid(qb)
    box(qb, [(q, 12.4, False, GRAY)], PP_ALIGN.CENTER)

# ===== 栏内分隔线 =====
d1 = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(54), Pt(357), Pt(423), Pt(357)); d1.name = "traditional_divider"; d1.line.color.rgb = DIV_BLUE; d1.line.width = Pt(0.75)
d2 = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(477), Pt(357), Pt(906), Pt(357)); d2.name = "intelligent_divider"; d2.line.color.rgb = DIV_GREEN; d2.line.width = Pt(0.75)

# ===== 核心目标（双语式）=====
gl = add(sp, MSO_SHAPE.RECTANGLE, 54, 367, 369, 22, "traditional_goal_label"); solid(gl)
box(gl, [("核心目标 / 保障数据质量", 14, True, TITLE_BLUE)])
gr = add(sp, MSO_SHAPE.RECTANGLE, 477, 367, 429, 22, "intelligent_goal_label"); solid(gr)
box(gr, [("核心目标 / 形成可用数字模型", 14, True, TITLE_GREEN)])

# ===== 左栏：四性浅底胶囊 + 垂直支撑箭头 + it_result 独立结论行 =====
for i, p_ in enumerate(["准确性", "完整性", "一致性", "安全性"]):
    q = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 54 + i * 94, 394, 87, 29, f"quality_{i}")
    solid(q, QUAD_BG)
    box(q, [(p_, 16, False, TITLE_BLUE)], PP_ALIGN.CENTER)
va = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(238), Pt(423), Pt(238), Pt(441))
va.name = "quality_supports_it"; va.line.color.rgb = BLUE_LINE; va.line.width = Pt(1.2)
tri = add(sp, MSO_SHAPE.ISOSCELES_TRIANGLE, 234, 433, 8, 7, "quality_arrow_head"); solid(tri, BLUE_LINE)
ir = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 54, 441, 369, 38, "it_result"); solid(ir, RGBColor(0x23, 0x5C, 0x91))
irl = add(sp, MSO_SHAPE.RECTANGLE, 60, 445, 357, 30, "it_result_label"); solid(irl)
box(irl, [("支撑业务流程的 IT 化运行", 19, True, WHITE)], PP_ALIGN.CENTER)

# ===== 右栏三层：素材行 → 转化带 → DIWK 链 =====
ms = add(sp, MSO_SHAPE.RECTANGLE, 477, 391, 429, 22, "model_sources"); solid(ms)
box(ms, [("业务知识 · 经验判断 · 战略意图", 15.5, False, INK)], PP_ALIGN.CENTER)
mb = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 477, 417, 429, 29, "model_band"); solid(mb, RGBColor(0x00, 0x6E, 0x00))
ml = add(sp, MSO_SHAPE.RECTANGLE, 480, 418, 423, 27, "model_label"); solid(ml)
box(ml, [("转化为可计算 · 可迭代 · 可复用", 15, True, WHITE)], PP_ALIGN.CENTER)
CH = ["数据", "信息", "知识", "智慧"]
for i, cname in enumerate(CH):
    bg = DIKW_END if i == 3 else DIKW_BG
    q = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 477 + i * 114.5, 455, 85.5, 25, f"dikw_{i}")
    solid(q, bg)
    box(q, [(cname, 16, i == 3, WHITE if i == 3 else TITLE_GREEN)], PP_ALIGN.CENTER)
    if i < 3:
        ln = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(562.5 + i * 114.5), Pt(467.5), Pt(591.5 + i * 114.5), Pt(467.5))
        ln.name = f"dikw_link_{i}"; ln.line.color.rgb = DIKW_LN; ln.line.width = Pt(1.2)

prs.save(OUT)
print(f"v3 built: {OUT}, shapes={len(slide.shapes)}")
