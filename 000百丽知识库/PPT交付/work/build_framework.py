#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""业务数据目录框架（L1-L5 分层带）—— ZhangBaili_PPT v2.3.5 E4 配方版
图式：多层归属→分层带+层级标签柱；全部纪律+§0.10 验收配方复用。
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
OUT = "/workspace/000百丽知识库/PPT交付/work/61-framework-draft.pptx"

C = lambda h: RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER = C("008B00"), C("00B900"), C("FFB200")
PALE_G = C("E8F6E3")
LADDER = [("L1 数据域", "008B00"), ("L2 数据主题", "00B900"), ("L3 业务对象", "6AC464"),
          ("L4 逻辑实体", "A8DFA0"), ("L5 属性", "D3F0CE")]
L1_DOMAINS = [("营销域", "FCE4EC", "8A2D4A"), ("供应链域", "E3F2FD", "1A4E79"),
              ("人力域", "FFF8E1", "7A5C00"), ("财务域", "E8F5E9", "1E5E20"),
              ("制造域", "F3E5F5", "5E3570"), ("IT域", "E0F7FA", "0F5A6B")]
L2 = ["客户管理", "订单管理", "营销活动", "库存管理", "供应商管理", "员工管理"]
L3 = ["客户", "订单", "商品", "门店", "供应商", "员工", "合同"]
L4 = ["客户主数据表", "订单明细表", "商品主数据表", "库存记录表", "…"]
L5 = ["客户ID", "客户名称", "订单号", "商品编码", "数量", "金额", "…"]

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
    tf.margin_left = tf.margin_right = Pt(2)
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

def grad(sh):
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for el in spPr.findall(qn('a:' + tag)):
            spPr.remove(el)
    g = etree.SubElement(spPr, qn('a:gradFill'))
    gsLst = etree.SubElement(g, qn('a:gsLst'))
    for pos, c in ((0, "FFFFFF"), (100000, "E8F6E3")):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos))
        etree.SubElement(gs, qn('a:srgbClr'), val=c)
    etree.SubElement(g, qn('a:lin'), ang="5400000", scaled="1")
    ln = spPr.find(qn('a:ln'))
    if ln is None:
        ln = etree.SubElement(spPr, qn('a:ln'))
    for ch in list(ln):
        ln.remove(ch)
    sf = etree.SubElement(ln, qn('a:solidFill'))
    etree.SubElement(sf, qn('a:srgbClr'), val="CDDFC8")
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

# ===== 标题三层（占位符纪律）=====
for ph in list(slide.placeholders):
    if ph.placeholder_format.idx == 0:
        ph.name = "标题 1"
        ph.width = Pt(660)
        box(ph, [("业务数据目录框架：五大层级逐层细化，支撑目录体系化设计", 18, True, INK)], PP_ALIGN.LEFT)
    else:
        ph._element.getparent().remove(ph._element)
t = add(MSO_SHAPE.RECTANGLE, 44, 52, 700, 20, "page_subtitle"); solid(t)
box(t, [("从数据域到属性，建立业务与数据的统一语言与结构化表达", 11, False, GRAY)], PP_ALIGN.LEFT)
a = add(MSO_SHAPE.RECTANGLE, 44, 78, 42, 3, "brand_accent"); solid(a, BRAND)
c = add(MSO_SHAPE.RECTANGLE, 812, 22, 112, 22, "corner_tag"); solid(c, AMBER)
box(c, [("数据目录方法论", 9, True, INK)])

# ===== 左侧层级标签柱（深绿渐进，L1深→L5浅）=====
BX, BY, BH, BG = 32, 108, 66, 6
for i, (label, hexc) in enumerate(LADDER):
    y = BY + i * (BH + BG)
    lab = add(MSO_SHAPE.ROUNDED_RECTANGLE, BX, y, 78, BH, f"ladder_{i}")
    solid(lab, C(hexc))
    box(lab, [(label, 11.5, True, WHITE if i < 3 else C("1E5E20"))])

# ===== 五层带内容 =====
def band_row(i, items, style):
    """style: ('domain',) 六彩 | ('plain', 底色hex, 字色, 字号)"""
    y = BY + i * (BH + BG)
    bw = 800  # 层带总宽 x120-928 里内容区
    n = len(items)
    gap = 6
    w = min(128, (bw - (n - 1) * gap) / n)
    x0 = 120 + (bw - (n * w + (n - 1) * gap)) / 2
    for k, it in enumerate(items):
        x = x0 + k * (w + gap)
        if style[0] == 'domain':
            _, fillc, txtc = it and (it[0], it[1], it[2])
            b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 10, w, BH - 20, f"b1_{k}")
            solid(b, C(fillc), None)
            box(b, [(it[0], 12.5, True, C(txtc))])
        else:
            _, fillc, txtc, sz = style
            b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y + 12, w, BH - 24, f"b{i}_{k}")
            solid(b, C(fillc), C("CDDFC8"), 0.5)
            box(b, [(it, sz, k == len(items) - 1 and it == "…", C(txtc) if it != "…" else GRAY)])

band_row(0, [(d, f, tc) for d, f, tc in L1_DOMAINS], ('domain',))
band_row(1, L2, ('plain', "F0F9EC", "1E5E20", 11.5))
band_row(2, L3, ('plain', "F5FBF2", "1E5E20", 11.5))
band_row(3, L4, ('plain', "FAFDF8", "52616B", 10.5))
band_row(4, L5, ('plain', "FDFFFC", "52616B", 10))

# ===== 层间细化箭头（归属示意，1:N）=====
for i in range(4):
    ay = BY + i * (BH + BG) + BH + 1
    tri = add(MSO_SHAPE.ISOSCELES_TRIANGLE, 524, ay, 12, 8, f"refine_{i}")
    solid(tri, C("92D050"), None)
    tri.rotation = 180
t = add(MSO_SHAPE.RECTANGLE, 540, BY + 3 * (BH + BG) + BH + 4, 88, 14, "refine_note"); solid(t)
box(t, [("逐层细化 1 : N", 8.5, False, GRAY)], PP_ALIGN.LEFT)

# ===== 右侧粒度轴（顶粗底细，体现递进）=====
axis = add(MSO_SHAPE.RECTANGLE, 930, BY + 4, 5, 5 * BH + 4 * BG - 8, "granularity_axis")
grad_axis = add(MSO_SHAPE.RECTANGLE, 930, BY + 4, 5, 5 * BH + 4 * BG - 8, "granularity_bar")
solid(grad_axis, C("D3F0CE"))
gt = add(MSO_SHAPE.RECTANGLE, 900, 96, 64, 12, "gran_top"); solid(gt)
box(gt, [("粗粒度", 8.5, False, GRAY)])
gb = add(MSO_SHAPE.RECTANGLE, 900, BY + 5 * BH + 4 * BG - 6, 64, 12, "gran_bot"); solid(gb)
box(gb, [("细粒度", 8.5, False, GRAY)])

# ===== 底部说明带（垂直配平：内容底边 522，页脚并入）=====
band = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 470, 892, 52, "info_band")
grad(band)
t = add(MSO_SHAPE.RECTANGLE, 52, 478, 380, 36, "ib_text"); solid(t)
box(t, [("L1-L5 层层映射：业务语言（域/主题/对象）", 11.5, True, LGREEN),
        ("逐层对接技术实现（实体/属性）—— 消歧 · 关联 · 可检索", 10.5, False, GRAY)])
t = add(MSO_SHAPE.RECTANGLE, 500, 484, 300, 24, "ib_footer"); solid(t)
box(t, [("百丽国际 ｜ 科技中心 ｜ 2026", 8.5, False, GRAY)], PP_ALIGN.RIGHT)

# ===== 明亮纪律：删全部 style =====
for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
    _st.getparent().remove(_st)
prs.save(OUT)
print(f"built: {OUT}, shapes={len(slide.shapes)}")
