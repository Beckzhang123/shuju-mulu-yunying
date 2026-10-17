#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双页姊妹篇：业务数据目录框架 + 指标数据目录框架（v2 修复版）
修复：内容上移避开母版页脚(y≥503，安全下界495)/删自写页脚/粒度改DOWN_ARROW。
同构分层带图式，E4 配方复用。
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
OUT = "/workspace/000百丽知识库/PPT交付/work/71-framework-v2.pptx"

C = lambda h: RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER = C("008B00"), C("00B900"), C("FFB200")
LADDER_COLORS = ["008B00", "00B900", "6AC464", "A8DFA0", "D3F0CE"]
LADDER_TXT = [WHITE, WHITE, WHITE, C("1E5E20"), C("1E5E20")]
SAFE_BOTTOM = 495   # 母版页脚上沿 503，留 8pt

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

def grad_band(sh):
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

def build_slide(prs, title, subtitle, corner, ladder_labels, layer_items, info_lines):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    sp = slide.shapes
    def add(st, x, y, w, h, name):
        sh = sp.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
        sh.name = name
        sh.shadow.inherit = False
        return sh
    # 标题三层（占位符纪律）
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx == 0:
            ph.name = "标题 1"
            ph.width = Pt(660)
            box(ph, [(title, 18, True, INK)], PP_ALIGN.LEFT)
        else:
            ph._element.getparent().remove(ph._element)
    t = add(MSO_SHAPE.RECTANGLE, 44, 52, 700, 20, "page_subtitle"); solid(t)
    box(t, [(subtitle, 11, False, GRAY)], PP_ALIGN.LEFT)
    a = add(MSO_SHAPE.RECTANGLE, 44, 76, 42, 3, "brand_accent"); solid(a, BRAND)
    c = add(MSO_SHAPE.RECTANGLE, 812, 22, 112, 22, "corner_tag"); solid(c, AMBER)
    box(c, [(corner, 9, True, INK)])
    # 分层带（上移收窄：BY=102, BH=60, BG=5 → 底 422）
    BX, BY, BH, BG = 32, 102, 60, 5
    for i, label in enumerate(ladder_labels):
        y = BY + i * (BH + BG)
        lab = add(MSO_SHAPE.ROUNDED_RECTANGLE, BX, y, 78, BH, f"ladder_{i}")
        solid(lab, C(LADDER_COLORS[i]))
        box(lab, [(label, 11.5, True, LADDER_TXT[i])])
    BAND_STYLES = [("F0F9EC", "1E5E20", 11.5), ("F5FBF2", "1E5E20", 11.5),
                   ("FAFDF8", "52616B", 10.5), ("FDFFFC", "52616B", 10)]
    bw = 792  # 内容区 x120-912
    for i, items in enumerate(layer_items):
        y = BY + i * (BH + BG)
        if i == 0:  # L1 域彩块
            n = len(items)
            gap = 6
            w = min(128, (bw - (n - 1) * gap) / n)
            x0 = 120 + (bw - (n * w + (n - 1) * gap)) / 2
            for k, (name, fillc, txtc) in enumerate(items):
                b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x0 + k * (w + gap), y + 9, w, BH - 18, f"b1_{k}")
                solid(b, C(fillc), None)
                box(b, [(name, 12, True, C(txtc))])
        else:
            fillc, txtc, sz = BAND_STYLES[i - 1]
            n = len(items)
            gap = 5
            w = min(128, (bw - (n - 1) * gap) / n)
            x0 = 120 + (bw - (n * w + (n - 1) * gap)) / 2
            for k, it in enumerate(items):
                b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x0 + k * (w + gap), y + 11, w, BH - 22, f"b{i}_{k}")
                solid(b, C(fillc), C("CDDFC8"), 0.5)
                box(b, [(it, sz, it == "…", GRAY if it == "…" else C(txtc))])
    # 层间细化箭头
    for i in range(4):
        ay = BY + i * (BH + BG) + BH + 0.5
        tri = add(MSO_SHAPE.ISOSCELES_TRIANGLE, 512, ay, 12, 8, f"refine_{i}")
        solid(tri, C("92D050"), None)
        tri.rotation = 180
    # 粒度箭头（修复：DOWN_ARROW 过程表达，粗→细）
    ar = add(MSO_SHAPE.DOWN_ARROW, 924, BY, 16, 5 * BH + 4 * BG, "granularity_arrow")
    solid(ar, C("A8DFA0"), C("6AC464"), 0.75)
    gt = add(MSO_SHAPE.RECTANGLE, 896, BY - 14, 64, 12, "gran_top"); solid(gt)
    box(gt, [("粗粒度", 8.5, False, GRAY)])
    gb = add(MSO_SHAPE.RECTANGLE, 896, BY + 5 * BH + 4 * BG + 2, 64, 12, "gran_bot"); solid(gb)
    box(gb, [("细粒度", 8.5, False, GRAY)])
    # 说明带（432-476，安全下界 495 内；不写页脚——母版自带）
    band = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 432, 892, 44, "info_band")
    grad_band(band)
    t = add(MSO_SHAPE.RECTANGLE, 52, 438, 560, 32, "ib_text"); solid(t)
    box(t, info_lines)
    # 明亮纪律
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
    return slide

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)

# ===== 第1页：业务数据目录框架（修复版）=====
L1_BIZ = [("营销域", "FCE4EC", "8A2D4A"), ("供应链域", "E3F2FD", "1A4E79"),
          ("人力域", "FFF8E1", "7A5C00"), ("财务域", "E8F5E9", "1E5E20"),
          ("制造域", "F3E5F5", "5E3570"), ("IT域", "E0F7FA", "0F5A6B")]
s1 = build_slide(prs,
    "业务数据目录框架：五大层级逐层细化，支撑目录体系化设计",
    "从数据域到属性，建立业务与数据的统一语言与结构化表达",
    "数据目录方法论",
    ["L1 数据域", "L2 数据主题", "L3 业务对象", "L4 逻辑实体", "L5 属性"],
    [L1_BIZ,
     ["客户管理", "订单管理", "营销活动", "库存管理", "供应商管理", "员工管理"],
     ["客户", "订单", "商品", "门店", "供应商", "员工", "合同"],
     ["客户主数据表", "订单明细表", "商品主数据表", "库存记录表", "…"],
     ["客户ID", "客户名称", "订单号", "商品编码", "数量", "金额", "…"]],
    [("L1-L5 层层映射：业务语言（域/主题/对象）逐层对接技术实现（实体/属性）—— 消歧 · 关联 · 可检索", 11, True, LGREEN)])

# ===== 第2页：指标数据目录框架（新增）=====
L1_IDX = [("经营域", "E8F5E9", "1E5E20"), ("营销域", "FCE4EC", "8A2D4A"),
          ("供应链域", "E3F2FD", "1A4E79"), ("人力域", "FFF8E1", "7A5C00"),
          ("财务域", "F1F8E9", "33691E")]
s2 = build_slide(prs,
    "指标数据目录框架：从指标域到指标实例，五层贯通指标体系",
    "以指标定义为枢纽，统一口径与维度，支撑一致的经营度量",
    "数据目录方法论",
    ["L1 指标域", "L2 指标主题", "L3 指标分类", "L4 指标定义", "L5 指标实例"],
    [L1_IDX,
     ["经营分析", "客户分析", "销售分析", "库存分析", "供应分析", "人效分析"],
     ["原子指标", "派生指标", "复合指标", "一致性指标"],
     ["指标名称", "计算口径", "统计维度", "统计周期", "数据来源"],
     ["销售额", "同比增长率", "完成率", "库存周转率", "达成率"]],
    [("指标五层体系：域 → 主题 → 分类 → 定义（口径/维度/周期/来源）→ 实例 —— 一处定义 · 处处复用", 11, True, LGREEN)])

prs.save(OUT)
print(f"built: {OUT}, 2 slides, shapes={len(s1.shapes)}+{len(s2.shapes)}")
