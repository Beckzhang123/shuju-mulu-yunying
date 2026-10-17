#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P34 复刻 v2 —— 分区块精雕版（吸取 v1 平铺翻车教训）
策略：7 区块独立构建；白卡组按组变换真值挂胶囊右侧；连接符收敛为主干箭头
（直线+三角箭头头）；6 工具胶囊配精绘小图标；构建后跑 text_fit_lint。
坐标源：probe-方法论.json + 组变换绝对坐标 p34-absolute.txt + 原版渲染目视交叉验证。
"""
import shutil, sys
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/31-p34v2-draft.pptx"

GREEN, ACC1 = RGBColor(0x00, 0xB0, 0x50), RGBColor(0xD3, 0xF0, 0xCE)
AMBER, AMBER_T = RGBColor(0xBC, 0xE2, 0x92), RGBColor(0xFF, 0xF0, 0xCC)
ARROW_G, GREEN_L = RGBColor(0x92, 0xD0, 0x50), RGBColor(0xB8, 0xE6, 0xB0)
INK, GRAY, WHITE = RGBColor(0x0D, 0x0D, 0x0D), RGBColor(0x52, 0x61, 0x6B), RGBColor(0xFF, 0xFF, 0xFF)
LBLUE, LGREEN = RGBColor(0x2A, 0x66, 0x9B), RGBColor(0x00, 0x8B, 0x00)  # Kimi 左右栏文字色
DGREEN, SEC_BG = RGBColor(0x00, 0x80, 0x00), RGBColor(0xF5, 0xF7, 0xF0)
BLUE_LN, GREEN_LN = RGBColor(0x2A, 0x66, 0x9B), RGBColor(0x2E, 0x7D, 0x2E)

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
    sh.shadow.inherit = False

def grad_row(sh):
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for el in spPr.findall(qn('a:' + tag)):
            spPr.remove(el)
    grad = etree.SubElement(spPr, qn('a:gradFill'))
    gsLst = etree.SubElement(grad, qn('a:gsLst'))
    for pos, c, lum in ((0, "FFFFFF", None), (100000, "6AC464", 20000)):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos))
        srgb = etree.SubElement(gs, qn('a:srgbClr'), val=c)
        if lum:
            etree.SubElement(srgb, qn('a:lumMod'), val=str(lum))
    etree.SubElement(grad, qn('a:lin'), ang="5400000", scaled="1")
    sh.line.fill.background()

def add(st, x, y, w, h, name):
    sh = sp.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
    sh.name = name
    sh.shadow.inherit = False
    return sh

def arrow_line(x1, y1, x2, y2, name, color=GRAY, lw=1.2):
    cn = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
    cn.name = name
    cn.line.color.rgb = color
    cn.line.width = Pt(lw)
    ln = cn.line._get_or_add_ln()
    tail = etree.SubElement(ln, qn('a:tailEnd'), type="triangle", w="med", len="med")
    return cn

def fine_icon(kind, cx, cy, lc, tag):
    """工具胶囊小图标（3-5 微形状 hairline）"""
    def S(st, dx, dy, w, h, i, fill=WHITE):
        s = add(type(st) if False else st, cx + dx, cy + dy, w, h, f"{tag}_ic{i}")
        solid(s, fill, lc, 1.0)
    if kind == 0:      # 元数据采集：文档+下箭头
        S(MSO_SHAPE.RECTANGLE, -8, -9, 14, 18, 0)
        a = add(MSO_SHAPE.DOWN_ARROW, 8, -6, 7, 12, f"{tag}_ica"); solid(a, lc, None)
    elif kind == 1:    # 资产挂载：标签+勾
        S(MSO_SHAPE.ROUNDED_RECTANGLE, -9, -7, 18, 13, 0)
        S(MSO_SHAPE.RECTANGLE, -9, -7, 5, 5, 1, fill=lc)
        h1 = add(MSO_SHAPE.RECTANGLE, 1, -3, 2, 6, f"{tag}_ich1"); solid(h1, None, lc, 1.2)
        h2 = add(MSO_SHAPE.RECTANGLE, 3, -1, 4, 2, f"{tag}_ich2"); solid(h2, None, lc, 1.2)
    elif kind == 2:    # 数据集成：双向箭头
        a1 = add(MSO_SHAPE.RIGHT_ARROW, -10, -8, 16, 6, f"{tag}_ia1"); solid(a1, lc, None)
        a2 = add(MSO_SHAPE.LEFT_ARROW, -6, 2, 16, 6, f"{tag}_ia2"); solid(a2, ARROW_G, None)
    elif kind == 3:    # ETL：齿轮（圆+6齿线）
        S(MSO_SHAPE.OVAL, -7, -7, 14, 14, 0)
        S(MSO_SHAPE.OVAL, -3, -3, 6, 6, 1, fill=lc)
        for k in range(6):
            ang = k * 60
            import math
            r1, r2 = 8, 11
            x1m, y1m = r1 * math.cos(math.radians(ang)), r1 * math.sin(math.radians(ang))
            x2m, y2m = r2 * math.cos(math.radians(ang)), r2 * math.sin(math.radians(ang))
            cn = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(cx + x1m), Pt(cy + y1m), Pt(cx + x2m), Pt(cy + y2m))
            cn.name = f"{tag}_icg{k}"; cn.line.color.rgb = lc; cn.line.width = Pt(1.2)
    elif kind == 4:    # 数据标准：文档+星标
        S(MSO_SHAPE.RECTANGLE, -9, -9, 13, 18, 0)
        st_ = add(MSO_SHAPE.STAR_5_POINT, 3, -4, 9, 9, f"{tag}_icst"); solid(st_, lc, None)
    else:              # 数据质量：盾+勾
        S(MSO_SHAPE.PENTAGON, -8, -9, 16, 18, 0)
        h1 = add(MSO_SHAPE.RECTANGLE, -3, -2, 2, 5, f"{tag}_ich1"); solid(h1, None, lc, 1.4)
        h2 = add(MSO_SHAPE.RECTANGLE, -1, 0, 5, 2, f"{tag}_ich2"); solid(h2, None, lc, 1.4)

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)
slide = prs.slides.add_slide(prs.slide_layouts[9])
sp = slide.shapes

# ============ 区块1：标题 + 角标 ============
for ph in list(slide.placeholders):
    if ph.placeholder_format.idx == 0:
        ph.name = "标题 1"
        ph.width = Pt(640)
        box(ph, "通过数据目录打通业务-系统-数据一体化流转，实现业务数字化运营", 18, True, INK, PP_ALIGN.LEFT)
    else:
        ph._element.getparent().remove(ph._element)
c = add(MSO_SHAPE.RECTANGLE, 703, 20, 126, 24, "cap_platform"); solid(c, AMBER_T)
box(c, "数据平台能力", 9)
c = add(MSO_SHAPE.RECTANGLE, 837, 20, 84, 24, "cap_product"); solid(c, AMBER)
box(c, "数据目录产品能力", 9)

# ============ 区块2：门户绿区 + 安全区 + 服务条 ============
g = add(MSO_SHAPE.ROUNDED_RECTANGLE, 453, 70, 304, 80.5, "portal_bg"); solid(g, GREEN)
hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, 529, 75, 165, 19.2, "portal_head"); solid(hd, ACC1)
box(hd, "数据资产门户", 10, True, LGREEN)
for i, t in enumerate(["数据资产概览", "资产变更分析"]):
    rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, 466.7, 99.2 + i * 23.9, 127.9, 20.7, f"portal_L{i}")
    grad_row(rr); box(rr, t, 9)
for i, t in enumerate(["应用情况分析", "数据资产检索"]):
    rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, 612.3, 99.2 + i * 23.9, 127.9, 20.7, f"portal_R{i}")
    grad_row(rr); box(rr, t, 9)
for x, y, h_ in ((583.7, 145.9, 15.6), (466.7, 180.8, 20.3)):
    a = add(MSO_SHAPE.UP_ARROW, x, y, 23.6, h_, f"par_{x}"); solid(a, ARROW_G)
c = add(MSO_SHAPE.RECTANGLE, 757.3, 81.2, 169.8, 67.5, "security"); solid(c, AMBER_T)
box(c, "数据安全", 9, True, INK, PP_ALIGN.LEFT)
for i, t in enumerate(["分类分级", "数据加密", "数据审计"]):
    rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, 769.3, 100.2 + i * 15.1, 145.4, 12.9, f"sec{i}")
    solid(rr, SEC_BG); box(rr, t, 8)
t = add(MSO_SHAPE.RECTANGLE, 753.5, 65.6, 182.6, 15.7, "sec_note"); solid(t)
box(t, "基于安全等级控制资产查阅", 7, False, GRAY, PP_ALIGN.CENTER)
c = add(MSO_SHAPE.ROUNDED_RECTANGLE, 453.4, 161.5, 473.7, 20.3, "service_bar"); solid(c, AMBER_T)
box(c, "数据服务能力（注册、发布）—— API、标签、算法", 9)
a = add(MSO_SHAPE.UP_ARROW, 826.7, 184.5, 23.6, 24.1, "svc_arrow"); solid(a, ARROW_G)

# ============ 区块3：左泳道（业务/系统） ============
def lane(x, y, w, h, head, rows, name):
    c = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, f"{name}_card"); solid(c, WHITE)
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 10.6, y + 6.4, w - 21.8, 20.1, f"{name}_head")
    solid(hd, ACC1); box(hd, head, 10, True, LGREEN)
    for i, rtext in enumerate(rows):
        rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 10.6, y + 32.3 + i * 18.55, w - 21.8, 14.37, f"{name}_r{i}")
        grad_row(rr); box(rr, rtext, 9)

lane(67.7, 125.7, 122, 142.8, "业务", ["价值链", "运作模型", "业务活动", "业务流程", "业务操作"], "biz")
lane(67.7, 334.7, 121.9, 126.1, "系统", ["信息流", "产品集", "功能集", "功能模块", "功能点"], "sys")
c = add(MSO_SHAPE.RECTANGLE, 102.6, 256, 52.1, 18.1, "chip_flow"); solid(c, RGBColor(0xC9, 0xC9, 0xC9))
box(c, "流程平台", 9)
t = add(MSO_SHAPE.RECTANGLE, 50, 276.9, 90, 24.2, "note_ddl"); solid(t)
box(t, "基于业务的表结构设计", 7, False, GRAY)
t = add(MSO_SHAPE.RECTANGLE, 145, 100.4, 165, 15.7, "note_opt"); solid(t)
box(t, "基于数据分析结果进行业务操作优化", 7, False, GRAY)

# ============ 区块4：中部绿底 + 双目录卡 ============
poly = add(MSO_SHAPE.ROUNDED_RECTANGLE, 323.5, 208.4, 311.6, 200, "catalog_bg"); solid(poly, GREEN)
t = add(MSO_SHAPE.RECTANGLE, 444, 216, 95, 22, "catalog_maintain"); solid(t)
box(t, "数据目录维护", 13, True, WHITE)
t = add(MSO_SHAPE.RECTANGLE, 240, 214.2, 150, 15.7, "note_design"); solid(t)
box(t, "基于方法论进行高阶数据目录设计", 7, False, GRAY)

def catcard(x, y, w, h, head, rows, name, rh, gap):
    c = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, f"{name}_card"); solid(c, WHITE)
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 14.6, y + 8.8, 117.6, 23.8, f"{name}_head")
    solid(hd, ACC1); box(hd, head, 10, True, LGREEN)
    for i, rtext in enumerate(rows):
        rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 14.6, y + 38.3 + i * gap, w - 29.2, rh, f"{name}_r{i}")
        grad_row(rr); box(rr, rtext, 9)

catcard(330.6, 243.4, 146.9, 158.3, "业务数据目录", ["数据域", "数据主题", "业务对象", "逻辑实体", "属性"], "bizcat", 15.79, 24.3)
catcard(486.8, 243.9, 150, 157.8, "指标数据目录", ["数据域", "数据主题", "指标（标准定义）"], "idxcat", 27.6, 40.85)
c = add(MSO_SHAPE.RECTANGLE, 564.7, 210.5, 58.6, 27.6, "tool_idxc"); solid(c, AMBER_T); box(c, "指标中心", 9, True)
t = add(MSO_SHAPE.RECTANGLE, 623.3, 212.7, 100, 24.2, "note_idx"); solid(t)
box(t, "基于业务分析需求定义指标", 7, False, GRAY)

# ============ 区块5：数据仓库 + 大箭头 + 模型组 ============
c = add(MSO_SHAPE.ROUNDED_RECTANGLE, 754.7, 208.4, 172.3, 206, "dw_card"); solid(c, WHITE)
hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, 783.4, 220.6, 114.4, 21.1, "dw_head"); solid(hd, ACC1)
box(hd, "数据仓库", 10, True, DGREEN)
add(MSO_SHAPE.OVAL, 791, 258, 100, 26, "dw_top"); solid(sp[-1] if False else slide.shapes[-1], GREEN_L)
add(MSO_SHAPE.RECTANGLE, 791, 271, 100, 80, "dw_body"); solid(slide.shapes[-1], GREEN_L)
add(MSO_SHAPE.OVAL, 791, 338, 100, 26, "dw_bot"); solid(slide.shapes[-1], GREEN_L)
for i in range(3):
    ln = sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(791), Pt(300 + i * 22), Pt(891), Pt(300 + i * 22))
    ln.name = f"dwring{i}"; ln.line.color.rgb = WHITE; ln.line.width = Pt(1.2)
t = add(MSO_SHAPE.RECTANGLE, 848, 191.3, 90, 15.7, "note_api"); solid(t)
box(t, "API、标签、算法", 7, False, GRAY)
big = add(MSO_SHAPE.RIGHT_ARROW, 642.8, 333.1, 106.3, 37, "big_arrow"); solid(big, AMBER)
t = add(MSO_SHAPE.RECTANGLE, 548, 418, 88, 24, "note_model2"); solid(t)
box(t, "基于指标和业务数据进行数仓模型设计", 7, False, GRAY)

# ============ 区块6：中部工具（数据标准 + 白卡组） ============
c = add(MSO_SHAPE.RECTANGLE, 216.8, 329.1, 61.7, 74.8, "tool_std"); solid(c, AMBER_T)
fine_icon(4, 247, 350, GREEN_LN, "std")
box(c, "数据标准", 9, True)
t = add(MSO_SHAPE.RECTANGLE, 190, 311, 112, 15.7, "note_std"); solid(t)
box(t, "从源头规范系统数据", 7, False, GRAY)
for i, tx in enumerate(["标准管理", "标准检查", "标准推荐"]):
    rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, 283, 326 + i * 19, 60, 16.5, f"stdw{i}")
    solid(rr, WHITE, GREEN_LN, 0.75); box(rr, tx, 7.5)

# ============ 区块7：底部工具带（胶囊 + 图标 + 右挂白卡组） ============
def bottom_tool(x, y, w, h, text, name, icon_kind=None, sub=None, subx_off=17.5):
    c = add(MSO_SHAPE.RECTANGLE, x, y, w, h, name); solid(c, AMBER_T)
    if icon_kind is not None:
        fine_icon(icon_kind, x + 16, y + h / 2 - 2, GREEN_LN, name)
        box(c, text, 9, True)
    else:
        box(c, text, 9, True)
    if sub:
        for i, tx in enumerate(sub):
            sx = x + subx_off + 2 if subx_off < 0 else x + subx_off + 2
            rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, sx, y + 2 + i * 20, 66, 17.5, f"{name}_s{i}")
            solid(rr, WHITE, GREEN_LN, 0.75); box(rr, tx, 7.5)

t = add(MSO_SHAPE.RECTANGLE, 80, 459.9, 112, 15.7, "note_meta"); solid(t)
box(t, "自动化获取最新数据结构", 7, False, GRAY)
bottom_tool(108, 478, 78, 27.6, "元数据采集", "tool_meta", icon_kind=0)
arrow_line(148, 478, 128.7, 462, "arr_meta")
c = add(MSO_SHAPE.RECTANGLE, 196, 478, 88, 27.6, "mount_sys"); solid(c, AMBER)
fine_icon(1, 228, 491, GREEN_LN, "mount")
box(c, "（系统表）资产挂载", 8.5, True)
t = add(MSO_SHAPE.RECTANGLE, 198, 460.1, 84, 15.7, "note_mount"); solid(t)
box(t, "推荐+人工确认", 7, False, GRAY)
t = add(MSO_SHAPE.RECTANGLE, 292, 453, 96, 15.7, "note_integ"); solid(t)
box(t, "数据入湖与整合", 7, False, GRAY)
bottom_tool(300, 471, 70, 62.9, "数据集成", "tool_integ", icon_kind=2, sub=["离线集成", "实时集成", "运维监控"], subx_off=76)
bottom_tool(452, 471, 70, 62.2, "ETL管理", "tool_etl", icon_kind=3, sub=["ETL Mapping", "监控预警", "调度配置"], subx_off=76)
t = add(MSO_SHAPE.RECTANGLE, 596, 443.5, 88, 26, "note_std2"); solid(t)
box(t, "符合数据标准的数据允许入湖", 7, False, GRAY)
bottom_tool(604, 471, 70, 62.2, "数据标准", "tool_std2", icon_kind=4, sub=["标准管理", "标准检查", "标准推荐"], subx_off=76)
t = add(MSO_SHAPE.RECTANGLE, 692, 444.8, 138, 15.7, "note_qual"); solid(t)
box(t, "入湖数据做初步质量探查和问题识别", 7, False, GRAY)
bottom_tool(756, 471, 70, 62.2, "数据质量", "tool_qual", icon_kind=5, sub=["质量概览", "质量规则", "质量监控"], subx_off=76)
t = add(MSO_SHAPE.RECTANGLE, 250, 418, 78, 24.2, "note_auto2"); solid(t)
box(t, "系统数据半自动化更新", 7, False, GRAY)
t = add(MSO_SHAPE.RECTANGLE, 398, 420, 105, 32.6, "note_lake"); solid(t)
box(t, "以数据入湖作为管控点，逐步进行数据质量提升", 7, False, GRAY)

# 数据模型组（右侧中部）
c = add(MSO_SHAPE.RECTANGLE, 657.6, 362.4, 62.2, 67.9, "tool_model"); solid(c, AMBER_T)
box(c, "数据模型", 9, True)
for i, tx in enumerate(["逻辑模型", "物理模型", "模型校验"]):
    rr = add(MSO_SHAPE.ROUNDED_RECTANGLE, 723, 378 + i * 20, 62, 17.5, f"mdl_s{i}")
    solid(rr, WHITE, GREEN_LN, 0.75); box(rr, tx, 7.5)

# （指标）资产挂载文字
t = add(MSO_SHAPE.RECTANGLE, 649.4, 282.9, 82.3, 16, "mount_idx"); solid(t)
box(t, "（指标）资产挂载", 9)
t = add(MSO_SHAPE.RECTANGLE, 650, 303.6, 100, 24.2, "note_idxdev"); solid(t)
box(t, "数仓完成指标开发，形成业务可直接使用指标资产", 7, False, GRAY)

# ============ 区块8：主干动线箭头 + 编号 ============
arrow_line(189.7, 197, 322, 258, "arr_biz2cat")
arrow_line(189.6, 397, 322, 340, "arr_sys2cat")
arrow_line(636, 306, 753, 306, "arr_idx2dw")
for ch, x, y in [("①", 400, 222), ("②", 336, 404), ("③", 310, 292), ("③", 462, 386),
                 ("④", 624.2, 336.5), ("⑤", 640, 252), ("⑥", 425, 186), ("⑦", 700, 184)]:
    t = add(MSO_SHAPE.RECTANGLE, x, y, 32.4, 29, f"step{x}_{ch}")
    solid(t)
    box(t, ch, 18, True, LGREEN)

# 清除全部主题 style 引用（effectRef 阴影元凶；fill/line 已显式设置，style 纯属多余）
from lxml import etree as _E
_sld = slide._element
for _st in _sld.findall(f'.//{{{_sld.nsmap["p"]}}}style'):
    _st.getparent().remove(_st)
prs.save(OUT)
print(f"P34v2: {OUT}, shapes={len(slide.shapes)}")
