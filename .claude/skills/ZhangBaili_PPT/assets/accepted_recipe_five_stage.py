#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据资产目录建设方法论 v2 —— ZhangBaili_PPT v2.3.4 全纪律版
修复：大面积填充全浅色（lumMod≥85000）；垂直配平（内容底边 496/页脚 508，差12≤40）；
卡内充实（图标放大+要点拆分）；保留获表扬的绿色渐进语义与精绘图标。
"""
import shutil, math
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/51-method5v2-draft.pptx"

C = lambda h: RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER = C("008B00"), C("00B900"), C("FFB200")
PALE = C("E8F6E3")  # 大面积浅绿（面积-亮度规则）
STAGE = [("D3F0CE", "008B00"), ("A8DFA0", "0D0D0D"), ("6AC464", "FFFFFF"),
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

def grad(sh, c2="E8F6E3", lum2=None):
    """大面积浅渐变：白→浅绿hex（面积-亮度规则：填充区亮度≥230）。"""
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
    ln = spPr.find(qn('a:ln'))
    if ln is None:
        ln = etree.SubElement(spPr, qn('a:ln'))
    for ch in list(ln):
        ln.remove(ch)
    ln.append(etree.Element(qn('a:solidFill')))
    ln[0].append(etree.Element(qn('a:srgbClr'), val=C('CDDFC8') and 'CDDFC8'))
    ln.set('w', '9525')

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

# ===== 标题（TITLE 占位符，占位符纪律）=====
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
box(c, [("数据目录方法论", 9, True, INK)])

# ===== 渐进阶段条（获表扬的绿色渐进语义，中面积合法）=====
NAMES = ["顶层设计", "信息架构", "数据接入", "治理运营", "价值变现"]
SX, SY, SW, SH_ = 32, 112, 176, 44
for i, name in enumerate(NAMES):
    st = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
    x = SX + i * (SW - 10)
    ch = add(st, x, SY, SW, SH_, f"stage_{i}")
    solid(ch, C(STAGE[i][0]))
    lb = add(MSO_SHAPE.RECTANGLE, x + 18, SY + 7, SW - 34, SH_ - 14, f"stage_txt_{i}")
    solid(lb)
    box(lb, [(f"0{i+1}  {name}", 13, True, C(STAGE[i][1]))])
for i in range(5):
    cx = SX + i * (SW - 10) + SW / 2
    ln = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(cx), Pt(SY + SH_), Pt(cx), Pt(SY + SH_ + 14))
    ln.name = f"anchor_{i}"; ln.line.color.rgb = C("92D050"); ln.line.width = Pt(1)

# ===== 五张竖卡（垂直配平：172-412，卡高 240）=====
DESCS = ["明确目录建设目标、原则与总体蓝图", "构建目录分类体系与层级结构",
         "打通源系统，实现资产注册", "建立标准管控与持续运营机制",
         "驱动数据消费与业务价值输出"]
POINTS = [["定目标 · 定原则", "绘目录总体蓝图"], ["设计目录分类体系", "定义层级结构"],
          ["源系统连通", "资产注册上线"], ["数据标准管控", "持续运营机制"],
          ["驱动数据消费", "输出业务价值"]]
CW, CH, CY, GAP = 164, 240, 172, 10.6

def icon(i, cx, cy):
    lc = LGREEN
    p = f"m5ic{i}_"
    def S(st, dx, dy, w, h, n, fill=WHITE, lw=1.1):
        s = add(st, cx + dx, cy + dy, w, h, p + n)
        solid(s, fill, lc, lw)
    def L(x1, y1, x2, y2, n):
        ln = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
        ln.name = p + n; ln.line.color.rgb = lc; ln.line.width = Pt(1.1)
    if i == 0:
        S(MSO_SHAPE.OVAL, -15, -15, 30, 30, "o1"); S(MSO_SHAPE.OVAL, -9, -9, 18, 18, "o2")
        S(MSO_SHAPE.OVAL, -3.5, -3.5, 7, 7, "o3", fill=lc)
        tri = add(MSO_SHAPE.ISOSCELES_TRIANGLE, cx + 7, cy - 18, 8, 9, p + "ar"); solid(tri, lc, None); tri.rotation = 45
    elif i == 1:
        S(MSO_SHAPE.RECTANGLE, -9, -15, 18, 9, "top")
        S(MSO_SHAPE.RECTANGLE, -21, 7, 12, 9, "b0"); S(MSO_SHAPE.RECTANGLE, -6, 7, 12, 9, "b1"); S(MSO_SHAPE.RECTANGLE, 9, 7, 12, 9, "b2")
        L(cx, cy - 6, cx, cy - 2, "lv"); L(cx - 15, cy + 7, cx, cy - 2, "l0"); L(cx + 15, cy + 7, cx, cy - 2, "l1")
    elif i == 2:
        S(MSO_SHAPE.OVAL, -14, -12, 20, 9, "ct"); S(MSO_SHAPE.RECTANGLE, -14, -7, 20, 15, "cb"); S(MSO_SHAPE.OVAL, -14, 6, 20, 9, "cbt")
        ar = add(MSO_SHAPE.RIGHT_ARROW, cx + 5, cy - 5, 16, 9, p + "ar"); solid(ar, lc, None)
        for k in range(2): L(cx - 9, cy - 3 + k * 5, cx - 2, cy - 3 + k * 5, f"r{k}")
    elif i == 3:
        S(MSO_SHAPE.OVAL, -13, -13, 26, 26, "go"); S(MSO_SHAPE.OVAL, -6, -6, 12, 12, "gi", fill=lc)
        for k in range(6):
            ang = math.radians(k * 60)
            L(cx + 13 * math.cos(ang), cy + 13 * math.sin(ang), cx + 18 * math.cos(ang), cy + 18 * math.sin(ang), f"g{k}")
    else:
        L(cx - 17, cy + 14, cx + 17, cy + 14, "base")
        L(cx - 17, cy + 12, cx - 6, cy + 1, "s1"); L(cx - 6, cy + 1, cx + 2, cy + 7, "s2"); L(cx + 2, cy + 7, cx + 15, cy - 9, "s3")
        tri = add(MSO_SHAPE.ISOSCELES_TRIANGLE, cx + 11, cy - 15, 9, 8, p + "up"); solid(tri, lc, None); tri.rotation = 72
        S(MSO_SHAPE.OVAL, -19, 10, 4.5, 4.5, "d0", fill=lc); S(MSO_SHAPE.OVAL, 13, -11, 4.5, 4.5, "d1", fill=lc)

for i in range(5):
    x = 32 + i * (CW + GAP)
    c = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, CY, CW, CH, f"vcard_{i}")
    grad(c)  # 白→6AC464(lum85000) 浅绿，大面积合法
    acc = add(MSO_SHAPE.RECTANGLE, x, CY, 3, CH, f"vacc_{i}")
    solid(acc, C("CDDFC8") if i < 4 else C("A8DFA0"))
    icon(i, x + CW / 2, CY + 46)                     # 图标区 y+30~62
    lb = add(MSO_SHAPE.RECTANGLE, x + 4, CY + 84, CW - 8, 26, f"vlbl_{i}"); solid(lb)
    box(lb, [(NAMES[i], 17, True, LGREEN)])
    db = add(MSO_SHAPE.RECTANGLE, x + 10, CY + 114, CW - 20, 36, f"vdesc_{i}"); solid(db)
    box(db, [(DESCS[i], 12.4, False, GRAY)])
    dv = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x + 24), Pt(CY + 160), Pt(x + CW - 24), Pt(CY + 160))
    dv.name = f"vdiv_{i}"; dv.line.color.rgb = C("CDDFC8"); dv.line.width = Pt(0.75)
    for k, pt_ in enumerate(POINTS[i]):
        dot = add(MSO_SHAPE.OVAL, x + 18, CY + 176 + k * 26, 5, 5, f"vpt_d{i}_{k}")
        solid(dot, C("6AC464") if i < 4 else C("008B00"))
        tb = add(MSO_SHAPE.RECTANGLE, x + 28, CY + 170 + k * 26, CW - 40, 17, f"vpt_t{i}_{k}"); solid(tb)
        box(tb, [(pt_, 12.5, False, INK)], PP_ALIGN.LEFT)

# ===== 底部贯通带（428-496，浅绿大面积）=====
band = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 428, 892, 68, "link_band")
grad(band)
t = add(MSO_SHAPE.RECTANGLE, 52, 438, 240, 48, "lb_left"); solid(t)
box(t, [("业务侧诉求", 12.5, True, LGREEN), ("找得到 · 看得懂 · 用得上", 11, False, GRAY)])
ar = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 306, 454, 90, 16, "lb_arrow"); solid(ar, C("6AC464"))
t = add(MSO_SHAPE.RECTANGLE, 412, 438, 240, 48, "lb_mid"); solid(t)
box(t, [("数据资产目录 · 双向贯通", 12.5, True, LGREEN), ("统一语义 · 资产注册 · 服务消费", 11, False, GRAY)])
ar = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 666, 454, 90, 16, "lb_arrow2"); solid(ar, C("6AC464"))
t = add(MSO_SHAPE.RECTANGLE, 772, 438, 140, 48, "lb_right"); solid(t)
box(t, [("数据侧能力", 12.5, True, LGREEN), ("标准 · 质量 · 安全", 11, False, GRAY)])

# ===== 页脚（内容底边496 → 页脚508，差12 ≤40 配平达标）=====
t = add(MSO_SHAPE.RECTANGLE, 32, 508, 300, 16, "footer"); solid(t)
box(t, [("百丽国际 ｜ 科技中心 ｜ 2026", 8.5, False, GRAY)], PP_ALIGN.LEFT)

# ===== 明亮纪律：删全部主题 style =====
for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
    _st.getparent().remove(_st)
prs.save(OUT)
print(f"built: {OUT}, shapes={len(slide.shapes)}")
