#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复刻《数据目录方法论》P34（最复杂页：122 对象三泳道打通图）
纪律：标题走 TITLE 占位符（无残留）；坐标/色值/字号全部按取证地面真值；
渐变行 XML 直写（白→6AC464 lumMod20000，源签名）；图片以原生圆柱替代。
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
OUT = "/workspace/000百丽知识库/PPT交付/work/21-p34-draft.pptx"

GREEN, GREEN_MID = RGBColor(0x00, 0xB0, 0x50), RGBColor(0x6A, 0xC4, 0x64)
ACC1 = RGBColor(0xD3, 0xF0, 0xCE)          # theme2 accent1 浅绿（卡片头）
AMBER, AMBER_T = RGBColor(0xBC, 0xE2, 0x92), RGBColor(0xFF, 0xF0, 0xCC)
GREEN_L, ARROW_G = RGBColor(0x92, 0xD0, 0x50), RGBColor(0x92, 0xD0, 0x50)
INK, GRAY, WHITE = RGBColor(0x0D, 0x0D, 0x0D), RGBColor(0x76, 0x76, 0x76), RGBColor(0xFF, 0xFF, 0xFF)
SEC_BG = RGBColor(0xF7, 0xFA, 0xF2)        # lumMod95 近似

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

def box(sh, text, size, bold=False, color=INK, align=PP_ALIGN.CENTER):
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(2)
    tf.margin_top = tf.margin_bottom = Pt(0)
    p = tf.paragraphs[0]
    p.alignment = align
    set_run(p.add_run(), text, size, bold, color)

def solid(sh, color=None, line=None, lw=0.75):
    if color is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = color
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)

def grad_row(sh, c2="6AC464", lum2=20000, ang=5400000):
    """签名渐变：白→c2(lumMod)。角度默认 90°。"""
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for el in spPr.findall(qn('a:' + tag)):
            spPr.remove(el)
    grad = etree.SubElement(spPr, qn('a:gradFill'))
    gsLst = etree.SubElement(grad, qn('a:gsLst'))
    for pos, c, lum in ((0, "FFFFFF", None), (100000, c2, lum2)):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos))
        srgb = etree.SubElement(gs, qn('a:srgbClr'), val=c)
        if lum:
            etree.SubElement(srgb, qn('a:lumMod'), val=str(lum))
    etree.SubElement(grad, qn('a:lin'), ang=str(ang), scaled="1")
    ln = spPr.find(qn('a:ln'))
    if ln is not None:
        spPr.remove(ln); spPr.append(ln)
    sh.line.fill.background()
    sh.shadow.inherit = False

def add(shapes, st, x, y, w, h, name):
    sh = shapes.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.name = name
    sh.shadow.inherit = False
    return sh

def card(shapes, x, y, w, h, head, rows, name, rh=14.37, gap=18.55, head_h=20.08):
    """泳道/目录卡：白底 + accent1 头 + 渐变行序列（地面真值几何）"""
    c = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, f"{name}_card"); solid(c, WHITE)
    hd = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x + 10.6, y + 6.4, w - 21.8, head_h, f"{name}_head")
    solid(hd, ACC1); box(hd, head, 10, True, RGBColor(0x1E, 0x4E, 0x1E))
    for i, rtext in enumerate(rows):
        rr = add(shapes, MSO_SHAPE.ROUNDED_RECTANGLE, x + 10.6, y + 32.3 + i * gap, w - 21.8, rh, f"{name}_row{i}")
        grad_row(rr); box(rr, rtext, 9, False, INK)

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)
slide = prs.slides.add_slide(prs.slide_layouts[9])
sp = slide.shapes

# ===== 占位符纪律：填充 TITLE，删除其余占位符 =====
for ph in list(slide.placeholders):
    if ph.placeholder_format.type == 13 or 'TITLE' in str(ph.placeholder_format.type) or ph.placeholder_format.idx == 0:
        ph.name = "标题 1"
        box(ph, "通过数据目录打通业务-系统-数据一体化流转，实现业务数字化运营", 18, True, INK, PP_ALIGN.LEFT)
    else:
        ph._element.getparent().remove(ph._element)

# ===== 右上角标 =====
c = add(sp, MSO_SHAPE.RECTANGLE, 703, 20, 211, 37.5, "cap_platform"); solid(c, AMBER_T)
box(c, "数据平台能力", 9)
c = add(sp, MSO_SHAPE.RECTANGLE, 839, 28, 66.6, 24, "cap_product"); solid(c, AMBER)
box(c, "数据目录产品能力", 9)

# ===== 顶部：数据资产门户绿区 =====
g = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 453, 70, 304, 80.5, "portal_bg"); solid(g, GREEN)
hd = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 529, 75, 165, 19.2, "portal_head"); solid(hd, ACC1)
box(hd, "数据资产门户", 10, True, RGBColor(0x1E, 0x4E, 0x1E))
for i, t in enumerate(["数据资产概览", "数据资产检索"]):
    rr = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 466.7, 99.2 + i * 23.9, 127.9, 20.7, f"portal_row{i}")
    grad_row(rr); box(rr, t, 9)
for i, t in enumerate(["应用情况分析", "资产变更分析"]):
    rr = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 612.3, 99.2 + i * 23.9, 127.9, 20.7, f"portal_row2{i}")
    grad_row(rr); box(rr, t, 9)
for x, y in ((583.7, 145.9), (466.7, 180.8)):
    a = add(sp, MSO_SHAPE.UP_ARROW, x, y, 23.6, 15.6, f"portal_arrow_{x}"); solid(a, ARROW_G)

# ===== 右上：数据安全 =====
c = add(sp, MSO_SHAPE.RECTANGLE, 757.3, 81.2, 169.8, 67.5, "security"); solid(c, AMBER_T)
box(c, "数据安全", 9, True, INK, PP_ALIGN.LEFT)
for i, t in enumerate(["分类分级", "数据加密", "数据审计"]):
    rr = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 769.3, 100.2 + i * 15.1, 145.4, 12.9, f"sec_row{i}")
    solid(rr, SEC_BG); box(rr, t, 8, False, INK)
t = add(sp, MSO_SHAPE.RECTANGLE, 753.5, 65.6, 182.6, 15.7, "sec_note"); solid(t)
box(t, "基于安全等级控制资产查阅", 7, False, GRAY)

# ===== 服务能力长条 =====
c = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 453.4, 161.5, 473.7, 20.3, "service_bar"); solid(c, AMBER_T)
box(c, "数据服务能力（注册、发布）—— API、标签、算法", 9)
a = add(sp, MSO_SHAPE.UP_ARROW, 826.7, 184.5, 23.6, 24.1, "service_arrow"); solid(a, ARROW_G)

# ===== 中部：绿底多边形 + 目录维护 + 双目录卡 =====
poly = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 323.5, 208.4, 311.6, 200, "catalog_bg")
solid(poly, GREEN)
t = add(sp, MSO_SHAPE.RECTANGLE, 419.1, 216.4, 120, 22, "catalog_maintain"); solid(t)
box(t, "数据目录维护", 13, True, WHITE)
t = add(sp, MSO_SHAPE.RECTANGLE, 283.7, 214.2, 137.6, 15.7, "note_design"); solid(t)
box(t, "基于方法论进行高阶数据目录设计", 7, False, GRAY)
t = add(sp, MSO_SHAPE.RECTANGLE, 195.5, 100.4, 151.5, 15.7, "note_opt"); solid(t)
box(t, "基于数据分析结果进行业务操作优化", 7, False, GRAY)

card(sp, 330.6, 243.4, 146.9, 158.3, "业务数据目录", ["数据域", "数据主题", "业务对象", "逻辑实体", "属性"], "biz_catalog")
idx_rows = ["数据域", "数据主题", "指标（标准定义）"]
card(sp, 486.8, 243.9, 150, 157.8, "指标数据目录", idx_rows, "idx_catalog", rh=27.6, gap=40.85)
for i in range(4):
    cn = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(404), Pt(297.5 + i * 24.3), Pt(404), Pt(306 + i * 24.3))
    cn.name = f"catalog_varrow{i}"; cn.line.color.rgb = GRAY; cn.line.width = Pt(0.75)

# ===== 左侧：业务 / 系统 泳道卡 =====
card(sp, 67.7, 125.7, 122, 142.8, "业务", ["价值链", "运作模型", "业务活动", "业务流程", "业务操作"], "biz_lane")
card(sp, 67.7, 334.7, 121.9, 126.1, "系统", ["信息流", "产品集", "功能集", "功能模块", "功能点"], "sys_lane", head_h=20.1)
cn = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(128.7), Pt(268.5), Pt(128.7), Pt(347))
cn.name = "biz_sys_link"; cn.line.color.rgb = GRAY; cn.line.width = Pt(1)
t = add(sp, MSO_SHAPE.RECTANGLE, 63.8, 276.9, 75.6, 24.2, "note_ddl"); solid(t)
box(t, "基于业务的表结构设计", 7, False, GRAY)
t = add(sp, MSO_SHAPE.RECTANGLE, 102.6, 256, 52.1, 18.1, "chip_flow"); solid(t, RGBColor(0xBF, 0xBF, 0xBF))
box(t, "流程平台", 9)

# ===== 右侧：数据仓库卡（圆柱替代原图图片）=====
c = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 754.7, 208.4, 172.3, 206, "dw_card"); solid(c, WHITE)
hd = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, 783.4, 220.6, 114.4, 21.1, "dw_head"); solid(hd, ACC1)
box(hd, "数据仓库", 10, True, RGBColor(0x1E, 0x4E, 0x1E))
cy1 = add(sp, MSO_SHAPE.OVAL, 791, 258, 100, 26, "dw_cyl_top"); solid(cy1, GREEN_L)
cy2 = add(sp, MSO_SHAPE.RECTANGLE, 791, 271, 100, 80, "dw_cyl_body"); solid(cy2, RGBColor(0xB8, 0xE6, 0xB0))
cy3 = add(sp, MSO_SHAPE.OVAL, 791, 338, 100, 26, "dw_cyl_bot"); solid(cy3, GREEN_L)
for i in range(3):
    ln = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(791), Pt(300 + i * 22), Pt(891), Pt(300 + i * 22))
    ln.name = f"dw_ring{i}"; ln.line.color.rgb = WHITE; ln.line.width = Pt(1.2)
t = add(sp, MSO_SHAPE.RECTANGLE, 854.7, 191.3, 68.9, 15.7, "note_api"); solid(t)
box(t, "API、标签、算法", 7, False, GRAY)

# ===== 底部：平台工具带（琥珀胶囊 + 白卡组）=====
def amber(x, y, w, h, text, name, note=None):
    c = add(sp, MSO_SHAPE.RECTANGLE, x, y, w, h, name); solid(c, AMBER_T); box(c, text, 9, True, INK)
    if note:
        t = add(sp, MSO_SHAPE.RECTANGLE, x - 6, y - 18.3, w + 40, 15.7, f"{name}_note"); solid(t)
        box(t, note, 7, False, GRAY, PP_ALIGN.CENTER)

amber(173.6, 478.1, 80.4, 27.6, "元数据采集", "tool_meta", "自动化获取最新数据结构")
amber(216.8, 329.1, 61.7, 74.8, "数据标准", "tool_std", note=None)
t = add(sp, MSO_SHAPE.RECTANGLE, 207.8, 313.1, 122.1, 15.7, "note_std"); solid(t)
box(t, "从源头规范系统数据", 7, False, GRAY)
amber(433.8, 471, 82.4, 62.9, "数据集成", "tool_integ", "数据入湖与整合")
amber(528.3, 471.7, 82.4, 62.2, "ETL管理", "tool_etl", None)
amber(645.9, 470.7, 82.4, 62.2, "数据标准", "tool_std2", None)
amber(684.3, 339.2, 62.2, 67.9, "数据模型", "tool_model", None)
t = add(sp, MSO_SHAPE.RECTANGLE, 642.8, 340.2, 96.4, 24.2, "note_model"); solid(t)
box(t, "基于指标和业务数据进行数仓模型设计", 7, False, GRAY)
amber(738.5, 470.9, 82.4, 62.2, "数据质量", "tool_qual", None)
amber(564.7, 210.5, 58.6, 27.6, "指标中心", "tool_idxc", None)
t = add(sp, MSO_SHAPE.RECTANGLE, 623.3, 212.7, 58.6, 24.2, "note_idx"); solid(t)
box(t, "基于业务分析需求定义指标", 7, False, GRAY)
c = add(sp, MSO_SHAPE.RECTANGLE, 280.1, 478.1, 98.2, 27.6, "mount_sys"); solid(c, AMBER)
box(c, "（系统表）资产挂载", 9)
t = add(sp, MSO_SHAPE.RECTANGLE, 308.4, 460.1, 64, 15.7, "note_mount"); solid(t)
box(t, "推荐+人工确认", 7, False, GRAY)
c = add(sp, MSO_SHAPE.RECTANGLE, 649.4, 282.9, 82.3, 16, "mount_idx"); solid(c, None)
box(c, "（指标）资产挂载", 9, False, INK)
t = add(sp, MSO_SHAPE.RECTANGLE, 652.7, 303.6, 96.6, 24.2, "note_idxdev"); solid(t)
box(t, "数仓完成指标开发，形成业务可直接使用指标资产", 7, False, GRAY)

def white_stack(x, y, items, name):
    bg = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, x - 6, y - 6, 80, len(items) * 27 + 12, f"{name}_bg"); solid(bg, WHITE)
    for i, t_ in enumerate(items):
        rr = add(sp, MSO_SHAPE.ROUNDED_RECTANGLE, x, y + i * 27.4, 68.8, 25.3, f"{name}_{i}")
        solid(rr, WHITE, RGBColor(0x9C, 0xC, 0x9C) if False else RGBColor(0x6A, 0xC4, 0x64), 0.75)
        box(rr, t_, 8)

white_stack(204.4, 211.5, ["标准管理", "标准检查", "标准推荐"], "stack_std")
t = add(sp, MSO_SHAPE.RECTANGLE, 340.4, 413.5, 54.2, 24.2, "note_auto"); solid(t)
box(t, "系统数据半自动化更新", 7, False, GRAY)
t = add(sp, MSO_SHAPE.RECTANGLE, 438.9, 411.1, 77.1, 32.6, "note_lake"); solid(t)
box(t, "以数据入湖作为管控点，逐步进行数据质量提升", 7, False, GRAY)

# ===== 箭头与编号 =====
big = add(sp, MSO_SHAPE.RIGHT_ARROW, 642.8, 333.1, 106.3, 37, "big_arrow"); solid(big, AMBER)
for i, (x1, y1, x2, y2) in enumerate([(236.8, 293.6, 296, 569), (128.7, 110.6, 453.4, 131.5),
                                       (189.6, 197.1, 555.7, 252.1), (189.6, 197.1, 404, 252.1)]):
    cn = sp.add_connector(MSO_CONNECTOR.ELBOW, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
    cn.name = f"elbow{i}"; cn.line.color.rgb = GRAY; cn.line.width = Pt(1)
cn = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(621.1), Pt(304), Pt(748.2), Pt(304))
cn.name = "straight_idx"; cn.line.color.rgb = GRAY; cn.line.width = Pt(1)
for ch, x, y in [("①", 378.2, 220.6), ("②", 377.8, 406.6), ("③", 293.8, 300.1), ("③", 417.4, 407.4),
                 ("④", 624.2, 336.5), ("⑤", 628, 276.2), ("⑥", 434.3, 177.9), ("⑦", 558.6, 137.9)]:
    t = add(sp, MSO_SHAPE.RECTANGLE, x, y, 32.4, 29, f"step_{ch}_{x}"); solid(t)
    box(t, ch, 18, True, RGBColor(0x00, 0x80, 0x00))

prs.save(OUT)
print(f"P34 复刻: {OUT}, shapes={len(slide.shapes)}")
