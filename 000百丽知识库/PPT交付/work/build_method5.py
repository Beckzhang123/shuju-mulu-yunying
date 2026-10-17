#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据资产目录建设方法论（五阶段）—— ZhangBaili_PPT v2.3.3 全纪律版
TITLE占位符√ 删style√ Kimi色板√ 精绘图标√ lint预检√ 终点强调√ 明亮纪律√
"""
import shutil
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
import math

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/41-method5-draft.pptx"

C = lambda h: RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER = C("008B00"), C("00B900"), C("FFB200")
STAGE = [("D3F0CE", "008B00"), ("6AC464", "FFFFFF"), ("44BD35", "FFFFFF"),
         ("00B900", "FFFFFF"), ("008B00", "FFFFFF")]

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

def box(sh, lines, align=PP_ALIGN.CENTER):
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(3)
    tf.margin_top = tf.margin_bottom = Pt(0)
    for i, spec in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        set_run(p.add_run(), spec[0], spec[1], spec[2] if len(spec) > 2 else False,
                spec[3] if len(spec) > 3 else INK)

def solid(sh, fill=None, line=None, lw=0.75):
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)
    sh.shadow.inherit = False

def grad(sh, c2="6AC464", lum2=20000):
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for el in spPr.findall(qn('a:' + tag)):
            spPr.remove(el)
    g = etree.SubElement(spPr, qn('a:gradFill'))
    gsLst = etree.SubElement(g, qn('a:gsLst'))
    for pos, c, lum in ((0, "FFFFFF", None), (100000, c2, lum2)):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos))
        s = etree.SubElement(gs, qn('a:srgbClr'), val=c)
        if lum:
            etree.SubElement(s, qn('a:lumMod'), val=str(lum))
    etree.SubElement(g, qn('a:lin'), ang="5400000", scaled="1")
    sh.line.fill.background()

def add(st, x, y, w, h, name):
    sh = sp.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.name = name
    sh.shadow.inherit = False
    return sh

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)
slide = prs.slides.add_slide(prs.slide_layouts[9])
sp = slide.shapes

# ===== 标题：TITLE 占位符（纪律 0.6）=====
for ph in list(slide.placeholders):
    if ph.placeholder_format.idx == 0:
        ph.name = "标题 1"
        ph.width = Pt(660)
        box(ph, [("数据资产目录建设方法论：五阶段递进，实现业务与数据双向贯通", 18, True, INK)], PP_ALIGN.LEFT)
    else:
        ph._element.getparent().remove(ph._element)
t = add(MSO_SHAPE.RECTANGLE, 44, 52, 700, 20, "page_subtitle"); solid(t)
box(t, [("以数据资产目录为抓手，支撑业务数字化运营与数据管理能力提升", 11, False, GRAY)], PP_ALIGN.LEFT)
a = add(MSO_SHAPE.RECTANGLE, 44, 78, 42, 3, "brand_accent"); solid(a, BRAND)
c = add(MSO_SHAPE.RECTANGLE, 812, 22, 112, 22, "corner_tag"); solid(c, AMBER)
box(c, [("数据目录方法论", 9, True, C("0D0D0D"))])

# ===== 渐进阶段条（Pentagon + Chevron×4，终点深绿）=====
NAMES = ["顶层设计", "信息架构", "数据接入", "治理运营", "价值变现"]
SX, SY, SW, SH_ = 32, 108, 176, 42
for i, name in enumerate(NAMES):
    st = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
    x = SX + i * (SW - 10)
    ch = add(st, x, SY, SW, SH_, f"stage_{i}")
    solid(ch, C(STAGE[i][0]))  # 形状与文字分层：互扣箭头是设计特性，文字独立层防叠
    lb = add(MSO_SHAPE.RECTANGLE, x + 18, SY + 6, SW - 34, SH_ - 12, f"stage_txt_{i}")
    solid(lb)
    box(lb, [(f"0{i+1}  {name}", 13, True, C(STAGE[i][1]))])
# 阶段条下方锚点连线（阶段→卡，细线归属）
for i in range(5):
    cx = SX + i * (SW - 10) + SW / 2
    ln = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(cx), Pt(SY + SH_), Pt(cx), Pt(SY + SH_ + 18))
    ln.name = f"anchor_{i}"; ln.line.color.rgb = C("92D050"); ln.line.width = Pt(1)

# ===== 五张竖卡（图标上 + 标签 + 描述两行）=====
DESCS = ["明确目录建设目标、原则与总体蓝图", "构建目录分类体系与层级结构",
         "打通源系统，实现资产注册", "建立标准管控与持续运营机制",
         "驱动数据消费与业务价值输出"]
CW, CH, CY, GAP = 164, 158, 168, 10.6
def card(i):
    x = 32 + i * (CW + GAP)
    c = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, CY, CW, CH, f"vcard_{i}")
    grad(c)  # 白→浅绿签名渐变
    acc = add(MSO_SHAPE.RECTANGLE, x, CY, 3, CH, f"vacc_{i}")
    solid(acc, C("CDDFC8") if i < 4 else C("6AC464"))
    icon(i, x + CW / 2, CY + 34)
    lb = add(MSO_SHAPE.RECTANGLE, x + 4, CY + 66, CW - 8, 24, f"vlbl_{i}"); solid(lb)
    box(lb, [(NAMES[i], 16, True, LGREEN)])
    db = add(MSO_SHAPE.RECTANGLE, x + 10, CY + 94, CW - 20, 40, f"vdesc_{i}"); solid(db)
    box(db, [(DESCS[i], 12.4, False, GRAY)])

def icon(i, cx, cy):
    """精绘图标 5-8 微形状（hairline + 白填充 + 绿描边 + 不等距节奏）"""
    lc = LGREEN
    p = f"m5ic{i}_"
    def S(st, dx, dy, w, h, n, fill=WHITE, lw=1.0):
        s = add(st, cx + dx, cy + dy, w, h, p + n)
        solid(s, fill, lc, lw)
    def L(x1, y1, x2, y2, n):
        ln = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
        ln.name = p + n; ln.line.color.rgb = lc; ln.line.width = Pt(1.0)
    if i == 0:    # 靶心：3同心圆+心点+1箭
        S(MSO_SHAPE.OVAL, -13, -13, 26, 26, "o1")
        S(MSO_SHAPE.OVAL, -8, -8, 16, 16, "o2")
        S(MSO_SHAPE.OVAL, -3, -3, 6, 6, "o3", fill=lc)
        tri = add(MSO_SHAPE.ISOSCELES_TRIANGLE, cx + 6, cy - 16, 7, 8, p + "ar")
        solid(tri, lc, None)
        tri.rotation = 45
    elif i == 1:  # 层级树：1顶块+2斜线+3底块
        S(MSO_SHAPE.RECTANGLE, -8, -13, 16, 8, "top")
        S(MSO_SHAPE.RECTANGLE, -18, 6, 11, 8, "b0"); S(MSO_SHAPE.RECTANGLE, -5.5, 6, 11, 8, "b1"); S(MSO_SHAPE.RECTANGLE, 7, 6, 11, 8, "b2")
        L(cx, cy - 5, cx, cy - 1, "lv"); L(cx - 12.5, cy + 6, cx, cy - 1, "l0"); L(cx + 12.5, cy + 6, cx, cy - 1, "l1")
    elif i == 2:  # 数据接入：圆柱+右入箭头
        S(MSO_SHAPE.OVAL, -12, -10, 18, 8, "ct")
        S(MSO_SHAPE.RECTANGLE, -12, -6, 18, 13, "cb")
        S(MSO_SHAPE.OVAL, -12, 5, 18, 8, "cbt")
        ar = add(MSO_SHAPE.RIGHT_ARROW, cx + 4, cy - 4, 14, 8, p + "ar"); solid(ar, lc, None)
        for k in range(2):
            L(cx - 8, cy - 2 + k * 4, cx - 2, cy - 2 + k * 4, f"r{k}")
    elif i == 3:  # 齿轮：外圆+内圆+6齿+轴点
        S(MSO_SHAPE.OVAL, -11, -11, 22, 22, "go")
        S(MSO_SHAPE.OVAL, -5, -5, 10, 10, "gi", fill=lc)
        for k in range(6):
            ang = math.radians(k * 60)
            L(cx + 11 * math.cos(ang), cy + 11 * math.sin(ang),
              cx + 15 * math.cos(ang), cy + 15 * math.sin(ang), f"g{k}")
    else:         # 价值变现：基线+3段上升折线+端点箭头
        L(cx - 14, cy + 12, cx + 14, cy + 12, "base")
        L(cx - 14, cy + 10, cx - 5, cy + 1, "s1")
        L(cx - 5, cy + 1, cx + 2, cy + 6, "s2")
        L(cx + 2, cy + 6, cx + 13, cy - 8, "s3")
        tri = add(MSO_SHAPE.ISOSCELES_TRIANGLE, cx + 9, cy - 13, 8, 7, p + "up")
        solid(tri, lc, None); tri.rotation = 72
        S(MSO_SHAPE.OVAL, -15.5, 8.5, 4, 4, "d0", fill=lc); S(MSO_SHAPE.OVAL, 11.5, -9.5, 4, 4, "d1", fill=lc)

for i in range(5):
    card(i)

# ===== 底部贯通带（渐变横带 + 三段注解）=====
band = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 352, 892, 58, "link_band")
grad(band, lum2=30000)
t = add(MSO_SHAPE.RECTANGLE, 52, 360, 240, 40, "lb_left"); solid(t)
box(t, [("业务侧诉求", 12, True, LGREEN), ("找得到 · 看得懂 · 用得上", 10.5, False, GRAY)])
ar = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 306, 374, 90, 16, "lb_arrow"); solid(ar, C("6AC464"))
t = add(MSO_SHAPE.RECTANGLE, 412, 360, 240, 40, "lb_mid"); solid(t)
box(t, [("数据资产目录 · 双向贯通", 12, True, LGREEN), ("统一语义 · 资产注册 · 服务消费", 10.5, False, GRAY)])
ar = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 666, 374, 90, 16, "lb_arrow2"); solid(ar, C("6AC464"))
t = add(MSO_SHAPE.RECTANGLE, 772, 360, 140, 40, "lb_right"); solid(t)
box(t, [("数据侧能力", 12, True, LGREEN), ("标准 · 质量 · 安全", 10.5, False, GRAY)])

# ===== 页脚 =====
t = add(MSO_SHAPE.RECTANGLE, 32, 500, 300, 16, "footer"); solid(t)
box(t, [("百丽国际 ｜ 科技中心 ｜ 2026", 8.5, False, GRAY)], PP_ALIGN.LEFT)

# ===== 明亮纪律：删除全部主题 style 引用（防 effectRef 阴影）=====
for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
    _st.getparent().remove(_st)
prs.save(OUT)
print(f"built: {OUT}, shapes={len(slide.shapes)}")
