#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
belle_ppt_builder.py —— 百丽风格商业 PPT 生成器

设计理念（源自《向咨询顾问学习商业PPT》课程 + 百丽模板实测）：
1. 内置百丽母版作为基底，保留官方封面/目录/章节页/背景版式
2. 规范驱动：字号、配色、对齐全部按百丽标准硬编码，不靠调用者自觉
3. 结论先行：每页强制「结论式标题 + 支撑内容」结构
4. 模块化：PageSpec 描述内容，Builder 负责落地，保证风格一致性

用法：
    python belle_ppt_builder.py --spec spec.json --out 输出.pptx
    python belle_ppt_builder.py --demo out.pptx        # 生成内置示范
"""
import os
import sys
import json
import argparse
import copy
from pathlib import Path

from pptx import Presentation
from pptx.util import Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ============================================================
# 百丽风格 DNA（由 2026年PPT基础模版/模版库 实测提取）
# ============================================================
BELLE = {
    "green":     RGBColor(0x00, 0xB9, 0x00),   # 百丽绿主色 accent2
    "green_lt":  RGBColor(0xB4, 0xDE, 0xB3),   # 浅绿 accent1
    "blue":      RGBColor(0x40, 0x86, 0xEB),   # 辅助蓝 accent4
    "orange":    RGBColor(0xEF, 0x56, 0x30),   # 橙 accent5（仅警示）
    "yellow":    RGBColor(0xFF, 0xB2, 0x00),   # 黄 accent6（仅警示）
    "ink":       RGBColor(0x0D, 0x0D, 0x0D),   # 主文字 dk1
    "ink2":      RGBColor(0x40, 0x40, 0x40),   # 次文字 dk2
    "gray":      RGBColor(0xD9, 0xD9, 0xD9),   # 分隔线 lt2
    "gray_lt":   RGBColor(0xF2, 0xF2, 0xF2),   # 浅底
    "white":     RGBColor(0xFF, 0xFF, 0xFF),
    "font":      "微软雅黑",
}

# 字号体系（课程规范 + 百丽模板实测校准）
SZ = {
    "cover_title": 40,
    "cover_sub":   18,
    "toc":         16,
    "chapter_num": 60,
    "chapter_t":   28,
    "h1":          24,     # 页面标题（结论句）
    "h2":          16,     # 小标题
    "body":        14,     # 正文主字号
    "body_sm":     12,     # 辅助正文
    "note":        10,     # 注释/来源
}

PAGE_W = Emu(12192000)   # 16:9
PAGE_H = Emu(6858000)

# 版式名 → 在母版中的匹配关键词
LAYOUT_MAP = {
    "cover":    ["2026封面"],
    "cover2":   ["2026封面2"],
    "toc":      ["目录"],
    "chapter":  ["章节页"],
    "end":      ["2026结尾"],
    "content":  ["蓝白绿-新", "底部蓝绿-新", "蓝灰绿-新"],
    "bg":       ["默认背景", "蓝灰背景", "白绿渐变"],
}


def find_layout(prs, kind):
    """按关键词在母版中找版式，找不到退化为默认。"""
    keys = LAYOUT_MAP.get(kind, LAYOUT_MAP["content"])
    layouts = prs.slide_master.slide_layouts
    for key in keys:
        for lay in layouts:
            if key in lay.name:
                return lay
    return layouts[6] if len(layouts) > 6 else layouts[0]


def add_slide(prs, kind):
    lay = find_layout(prs, kind)
    s = prs.slides.add_slide(lay)
    # 清掉版式自带占位符，避免空框
    for ph in list(s.placeholders):
        try:
            ph._element.getparent().remove(ph._element)
        except Exception:
            pass
    return s


def txbox(slide, x, y, w, h):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    return tb, tf


def set_text(tf, text, size, color=None, bold=False, align=PP_ALIGN.LEFT,
             space_after=6, line=1.25):
    """写单段文本。text 支持 \n 分段。"""
    tf.clear()
    color = color or BELLE["ink"]
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        try:
            p.line_spacing = line
        except Exception:
            pass
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = BELLE["font"]
        r.font.color.rgb = color
    return tf


def page_title(slide, title, sub=None):
    """结论式标题区：左侧绿色竖条 + 标题 + 副标题。"""
    # 绿色竖条
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(1.6), Cm(1.35), Cm(0.16), Cm(1.0))
    bar.fill.solid(); bar.fill.fore_color.rgb = BELLE["green"]
    bar.line.fill.background(); bar.shadow.inherit = False
    # 标题
    tb, tf = txbox(slide, Cm(2.05), Cm(1.25), Cm(28.5), Cm(1.3))
    set_text(tf, title, SZ["h1"], BELLE["ink"], bold=True, space_after=0)
    if sub:
        tb2, tf2 = txbox(slide, Cm(2.05), Cm(2.45), Cm(28.5), Cm(0.9))
        set_text(tf2, sub, SZ["body_sm"], BELLE["ink2"], space_after=0)
    return slide


def footer(slide, page=None, note=None):
    """页脚：左=来源/注释，右=页码。"""
    if note:
        tb, tf = txbox(slide, Cm(1.6), Cm(17.35), Cm(24), Cm(0.7))
        set_text(tf, note, SZ["note"], BELLE["ink2"], space_after=0, line=1.0)
    if page is not None:
        tb, tf = txbox(slide, Cm(30.5), Cm(17.3), Cm(2), Cm(0.7))
        set_text(tf, str(page), SZ["note"], BELLE["green"], align=PP_ALIGN.RIGHT,
                 space_after=0, line=1.0)


# ============================================================
# 页面构件（对应课程的 9 种逻辑图形）
# ============================================================
def est_card_height(it, card_w_cm):
    """按内容估算卡片所需高度（cm），避免固定高度造成大片留白。"""
    # 卡内可用宽度 ≈ 卡宽 - 左右边距(1.0)
    usable = max(card_w_cm - 1.0, 3.0)
    # 16pt 中文每字宽约 0.62cm，14pt 约 0.54cm
    title_lines = 1
    if it.get("title"):
        title_lines = max(1, int(len(it["title"]) * 0.78 / usable) + 1)
    body_lines = 0
    for ln in (it.get("body", "") or "").split("\n"):
        if not ln.strip():
            continue
        per = max(int(usable / 0.54), 1)
        body_lines += max(1, -(-len(ln) // per))
    h = 0.72 + title_lines * 0.78 + body_lines * 0.72 + 0.55
    return max(h, 2.5)


def auto_height(items, cols, total_w_cm=30.0, gap_cm=0.5, mode="cards"):
    """按内容自动计算整组高度。"""
    n = max(len(items), 1)
    cols = max(min(cols or n, n), 1)
    rows = -(-n // cols)
    cw = (total_w_cm - gap_cm * (cols - 1)) / cols
    hs = []
    for it in items:
        if mode == "cards":
            hs.append(est_card_height(it, cw))
        else:
            hs.append(4.2)
    row_max = []
    for r in range(rows):
        seg = hs[r * cols:(r + 1) * cols]
        row_max.append(max(seg) if seg else 3.0)
    return sum(row_max) + gap_cm * (rows - 1)


def cards(slide, items, top=Cm(3.6), height=None, cols=None, x0=Cm(1.6),
          total_w=Cm(30.0), gap=Cm(0.5), numbered=True, auto=True):
    """卡片组：并列关系 / 步骤 / 要素。height 传 None 时按内容自适应并垂直居中。"""
    n = len(items)
    cols = max(min(cols or n, n), 1)
    rows = (n + cols - 1) // cols
    TW_CM = 30.0            # 可用总宽（cm）
    GAP_CM = 0.5
    LEFT_CM = 1.6
    BOTTOM_CM = 16.9        # 内容区下边界（页脚之上）
    w_cm = (TW_CM - GAP_CM * (cols - 1)) / cols

    if height is None or auto:
        need = auto_height(items, cols, TW_CM, GAP_CM)
        top_cm = Emu(int(top)).cm
        avail = BOTTOM_CM - top_cm
        if need < avail:
            # 内容少时：上对齐并略下移（避免贴标题、也避免悬在页中间）
            top_cm += min(1.2, (avail - need) * 0.18)
        h_cm = (need - GAP_CM * (rows - 1)) / rows
    else:
        top_cm = Emu(int(top)).cm
        h_cm = (Emu(int(height)).cm - GAP_CM * (rows - 1)) / rows

    w = Cm(w_cm)
    h = Cm(h_cm)
    for i, it in enumerate(items):
        r, c = divmod(i, cols)
        x = Cm(LEFT_CM) + c * (w + Cm(GAP_CM))
        y = Cm(top_cm) + r * (h + Cm(GAP_CM))
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        card.adjustments[0] = 0.06
        card.fill.solid()
        card.fill.fore_color.rgb = BELLE["gray_lt"]
        card.line.color.rgb = BELLE["gray"]
        card.line.width = Pt(0.75)
        card.shadow.inherit = False
        card.text_frame.clear()
        tf = card.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Cm(0.5); tf.margin_right = Cm(0.5)
        tf.margin_top = Cm(0.35); tf.margin_bottom = Cm(0.35)
        # 标题
        p = tf.paragraphs[0]
        run = p.add_run()
        head = it.get("title", "")
        if numbered and it.get("num"):
            head = "%s  %s" % (it["num"], head)
        run.text = head
        run.font.size = Pt(SZ["h2"]); run.font.bold = True
        run.font.name = BELLE["font"]; run.font.color.rgb = BELLE["ink"]
        p.space_after = Pt(9); p.line_spacing = 1.15
        # 正文
        for line in (it.get("body", "") or "").split("\n"):
            if not line.strip():
                continue
            p2 = tf.add_paragraph()
            r2 = p2.add_run(); r2.text = line
            r2.font.size = Pt(SZ["body"]); r2.font.name = BELLE["font"]
            r2.font.color.rgb = BELLE["ink2"]
            p2.space_after = Pt(3); p2.line_spacing = 1.28
    return slide


def quadrants(slide, title_x, title_y, title_w, q_title_h, quads,
              x0=Cm(1.6), y0=Cm(3.7), total_w=Cm(30.0), total_h=None, gap=Cm(0.45)):
    """象限分析法（田字格）：2×2 或 1×n 象限。"""
    n = len(quads)
    if n == 4:
        rows, cols = 2, 2
    elif n == 3:
        rows, cols = 1, 3
    elif n == 2:
        rows, cols = 1, 2
    else:
        rows, cols = 1, n
    w_cm = (30.0 - 0.45 * (cols - 1)) / cols
    # 自适应高度
    per = max(int(w_cm - 1.2), 6)
    need_row = 0.0
    for q in quads:
        ls = 1
        for ln in (q.get("body", "") or "").split("\n"):
            if ln.strip():
                ls += max(1, -(-len(ln) // per))
        need_row = max(need_row, 1.9 + ls * 0.62)
    y0_cm = Emu(int(y0)).cm
    avail = 16.9 - y0_cm
    need = need_row * rows + 0.45 * (rows - 1)
    if total_h is not None:
        need = min(need, Emu(int(total_h)).cm)
    if need < avail:
        y0_cm += min(1.0, (avail - need) * 0.22)
    y0 = Cm(y0_cm)
    w = Cm(w_cm)
    h = Cm((need - 0.45 * (rows - 1)) / rows)
    for i, q in enumerate(quads):
        r, c = divmod(i, cols)
        x = x0 + c * (w + gap)
        y = y0 + r * (h + gap)
        bx = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
        bx.adjustments[0] = 0.04
        bx.fill.solid(); bx.fill.fore_color.rgb = BELLE["white"]
        bx.line.color.rgb = BELLE["green"] if q.get("hl") else BELLE["gray"]
        bx.line.width = Pt(1.5 if q.get("hl") else 0.75)
        bx.shadow.inherit = False
        tf = bx.text_frame; tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Cm(0.6); tf.margin_right = Cm(0.5)
        tf.margin_top = Cm(0.35); tf.margin_bottom = Cm(0.35)
        p = tf.paragraphs[0]; r_ = p.add_run()
        r_.text = q.get("axis", "") + q.get("title", "")
        r_.font.size = Pt(SZ["h2"]); r_.font.bold = True
        r_.font.name = BELLE["font"]
        r_.font.color.rgb = BELLE["green"] if q.get("hl") else BELLE["ink"]
        p.space_after = Pt(8)
        for line in (q.get("body", "") or "").split("\n"):
            if not line.strip(): continue
            p2 = tf.add_paragraph(); r2 = p2.add_run(); r2.text = line
            r2.font.size = Pt(SZ["body"]); r2.font.name = BELLE["font"]
            r2.font.color.rgb = BELLE["ink2"]
            p2.space_after = Pt(4); p2.line_spacing = 1.3
    return slide


def chevrons(slide, steps, top=Cm(4.2), height=Cm(3.4), x0=Cm(1.6),
             total_w=Cm(30.0), gap=Cm(0.25)):
    """阶段跳跃式 / 生命周期：箭头流程。"""
    n = len(steps)
    w = (total_w - gap * (n - 1)) / n
    for i, st in enumerate(steps):
        shp = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
        x = x0 + i * (w + gap)
        s = slide.shapes.add_shape(shp, x, top, w, height)
        s.fill.solid()
        s.fill.fore_color.rgb = BELLE["green"] if i == n - 1 else BELLE["green_lt"]
        s.line.fill.background(); s.shadow.inherit = False
        tf = s.text_frame; tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Cm(0.5); tf.margin_right = Cm(0.7)
        tf.margin_top = Cm(0.2); tf.margin_bottom = Cm(0.2)
        p = tf.paragraphs[0]; r = p.add_run(); r.text = st.get("title", "")
        r.font.size = Pt(SZ["h2"]); r.font.bold = True
        r.font.name = BELLE["font"]
        r.font.color.rgb = BELLE["white"] if i == n - 1 else BELLE["ink"]
        p.space_after = Pt(5)
        for ln in (st.get("body", "") or "").split("\n"):
            if not ln.strip(): continue
            p2 = tf.add_paragraph(); r2 = p2.add_run(); r2.text = ln
            r2.font.size = Pt(SZ["body_sm"]); r2.font.name = BELLE["font"]
            r2.font.color.rgb = BELLE["white"] if i == n - 1 else BELLE["ink2"]
            p2.space_after = Pt(2); p2.line_spacing = 1.2
    return slide


def pyramid(slide, layers, top=Cm(3.9), height=Cm(9.0), x0=Cm(3.2), total_w=Cm(26.0)):
    """金字塔：结论先行（自上而下收敛）。"""
    n = len(layers)
    lh = (height / n) * 0.82
    for i, l in enumerate(layers):
        ratio = 1 - i * (0.62 / n)
        w = total_w * ratio
        x = x0 + (total_w - w) / 2
        y = top + i * (height / n)
        shp = MSO_SHAPE.TRAPEZOID if i < n - 1 else MSO_SHAPE.RECTANGLE
        s = slide.shapes.add_shape(shp, x, y, w, lh)
        try:
            if i < n - 1 and len(s.adjustments):
                s.adjustments[0] = min(0.45, 0.12 + i * 0.06)
        except Exception:
            pass
        shade = [BELLE["green"], BELLE["green"], BELLE["blue"], BELLE["ink2"], BELLE["gray"]]
        s.fill.solid(); s.fill.fore_color.rgb = shade[min(i, len(shade) - 1)]
        s.line.color.rgb = BELLE["white"]; s.line.width = Pt(1.5)
        s.shadow.inherit = False
        tf = s.text_frame; tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Cm(0.3); tf.margin_right = Cm(0.3)
        tf.margin_top = Cm(0.1); tf.margin_bottom = Cm(0.1)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = l.get("title", "")
        r.font.size = Pt(SZ["h2"]); r.font.bold = True
        r.font.name = BELLE["font"]; r.font.color.rgb = BELLE["white"]
        p.space_after = Pt(3)
        if l.get("body"):
            p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
            r2 = p2.add_run(); r2.text = l["body"]
            r2.font.size = Pt(SZ["body_sm"]); r2.font.name = BELLE["font"]
            r2.font.color.rgb = BELLE["white"]
    return slide


def table(slide, headers, rows, top=Cm(4.0), x0=Cm(1.6), total_w=Cm(30.0),
          height=Cm(9.0), first_col_left=True):
    """规范表格：必须带标题行样式（课程规范15）。"""
    nr, nc = len(rows) + 1, len(headers)
    h = height / (nr)
    gt = slide.shapes.add_table(nr, nc, x0, top, total_w, height).table
    # 关闭默认带状样式，改用主题绿
    tbl = gt._tbl
    tblPr = tbl.find('{http://schemas.openxmlformats.org/drawingml/2006/main}tblPr')
    if tblPr is not None:
        tblPr.set('firstRow', '1')
        tblPr.set('bandRow', '0')
    for j, htxt in enumerate(headers):
        cell = gt.cell(0, j)
        cell.text = ""
        cell.fill.solid(); cell.fill.fore_color.rgb = BELLE["green"]
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if (j == 0 and first_col_left) else PP_ALIGN.CENTER
        r = p.add_run(); r.text = htxt
        r.font.size = Pt(SZ["h2"]); r.font.bold = True
        r.font.name = BELLE["font"]; r.font.color.rgb = BELLE["white"]
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = gt.cell(i, j)
            cell.text = ""
            cell.fill.solid()
            cell.fill.fore_color.rgb = BELLE["white"] if i % 2 else BELLE["gray_lt"]
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            # 课程规范：长文本左对齐，短文本居中
            p = cell.text_frame.paragraphs[0]
            long_txt = len(str(val)) > 8
            p.alignment = PP_ALIGN.LEFT if (long_txt or (j == 0 and first_col_left)) else PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(val)
            r.font.size = Pt(SZ["body"]); r.font.name = BELLE["font"]
            r.font.color.rgb = BELLE["ink"]
    return slide


def bullets(slide, items, top=Cm(4.0), x0=Cm(1.6), total_w=Cm(30.0),
            height=None, marker="green"):
    """要点列表：结论 + 论据。高度按内容自适应。"""
    n = max(len(items), 1)
    # 估高：标题 0.8 + 论据行数*0.62 + 行间距 0.5
    tw = 29.0
    per = max(int(tw / 0.55), 10)
    needs = []
    for it in items:
        ls = 0
        for ln in (it.get("body", "") or "").split("\n"):
            if ln.strip():
                ls += max(1, -(-len(ln) // per))
        needs.append(1.35 + ls * 0.60)
    need = sum(needs) + 0.6 * (n - 1)
    top_cm = Emu(int(top)).cm
    avail = 16.9 - top_cm
    if height is not None:
        need = min(need, Emu(int(height)).cm)
    if need < avail:
        top_cm += min(1.0, (avail - need) * 0.22)
    y = top_cm
    for it, nh in zip(items, needs):
        d = slide.shapes.add_shape(MSO_SHAPE.OVAL, Cm(1.6), Cm(y + 0.10), Cm(0.62), Cm(0.62))
        d.fill.solid(); d.fill.fore_color.rgb = BELLE["green"]
        d.line.fill.background(); d.shadow.inherit = False
        tf = d.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_ = tf.paragraphs[0]; p_.alignment = PP_ALIGN.CENTER
        r_ = p_.add_run(); r_.text = it.get("num", "")
        r_.font.size = Pt(SZ["body"]); r_.font.bold = True
        r_.font.name = BELLE["font"]; r_.font.color.rgb = BELLE["white"]
        tb, tf2 = txbox(slide, Cm(2.75), Cm(y), Cm(tw), Cm(0.9))
        set_text(tf2, it.get("title", ""), SZ["h2"], BELLE["ink"], bold=True, space_after=4)
        if it.get("body"):
            tb3, tf3 = txbox(slide, Cm(2.75), Cm(y + 0.92), Cm(tw), Cm(nh - 0.92))
            set_text(tf3, it["body"], SZ["body"], BELLE["ink2"], space_after=0)
        y += nh + 0.6
    return slide


def compare(slide, bad, good, top=Cm(3.9), height=None):
    """对比页：左边错误做法，右边专业做法（课程核心教学法）。高度按内容自适应。"""
    TW_CM, GAP_CM = 30.0, 0.8
    n = max(len(bad.get("items", [])), len(good.get("items", [])), 1)
    # 每条按 14pt 估：可用宽 14cm，中文每行约 21字
    per = 20
    def est(items):
        lines = 0
        for s_ in items:
            lines += max(1, -(-(len(s_) + 3) // per))
        return lines
    maxl = max(est(bad.get("items", [])), est(good.get("items", [])), 1)
    need = 1.5 + maxl * 0.72 + 0.9
    top_cm = Emu(int(top)).cm
    avail = 16.9 - top_cm
    if height is not None:
        need = min(need, Emu(int(height)).cm)
    if need < avail:
        top_cm += min(1.0, (avail - need) * 0.25)
    w_cm = (TW_CM - GAP_CM) / 2
    for i, (head, items, col) in enumerate([
            (bad["title"], bad["items"], BELLE["orange"]),
            (good["title"], good["items"], BELLE["green"])]):
        x = Cm(1.6) + i * (Cm(w_cm) + Cm(GAP_CM))
        hd = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, Cm(top_cm), Cm(w_cm), Cm(1.3))
        hd.fill.solid(); hd.fill.fore_color.rgb = col
        hd.line.fill.background(); hd.shadow.inherit = False
        tfh = hd.text_frame
        tfh.vertical_anchor = MSO_ANCHOR.MIDDLE
        tfh.word_wrap = True
        p_ = tfh.paragraphs[0]; p_.alignment = PP_ALIGN.CENTER
        r_ = p_.add_run(); r_.text = head
        r_.font.size = Pt(SZ["h2"]); r_.font.bold = True
        r_.font.name = BELLE["font"]; r_.font.color.rgb = BELLE["white"]
        bx = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x,
                                     Cm(top_cm + 1.5), Cm(w_cm), Cm(need - 1.5))
        try:
            bx.adjustments[0] = 0.03
        except Exception:
            pass
        bx.fill.solid(); bx.fill.fore_color.rgb = BELLE["white"]
        bx.line.color.rgb = col; bx.line.width = Pt(1.0)
        bx.shadow.inherit = False
        tf = bx.text_frame; tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Cm(0.8); tf.margin_right = Cm(0.5)
        tf.margin_top = Cm(0.4); tf.margin_bottom = Cm(0.4)
        for k, ln in enumerate(items):
            p2 = tf.paragraphs[0] if k == 0 else tf.add_paragraph()
            r2 = p2.add_run(); r2.text = ("✕  " if i == 0 else "✓  ") + ln
            r2.font.size = Pt(SZ["body"]); r2.font.name = BELLE["font"]
            r2.font.color.rgb = BELLE["ink"] if i else BELLE["ink2"]
            p2.space_after = Pt(12); p2.line_spacing = 1.35
    return slide


def kpi_row(slide, items, top=Cm(3.9), height=Cm(4.2)):
    """指标条：并列关系 + 数字强调。"""
    n = len(items)
    gap = Cm(0.5)
    w = (Cm(30.0) - gap * (n - 1)) / n
    for i, it in enumerate(items):
        x = Cm(1.6) + i * (w + gap)
        bx = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, top, w, height)
        bx.adjustments[0] = 0.08
        bx.fill.solid(); bx.fill.fore_color.rgb = BELLE["green"] if i == 0 else BELLE["white"]
        bx.line.color.rgb = BELLE["green"]; bx.line.width = Pt(1.25)
        bx.shadow.inherit = False
        tf = bx.text_frame; tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_top = Cm(0.2); tf.margin_bottom = Cm(0.2)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = it.get("value", "")
        r.font.size = Pt(32); r.font.bold = True
        r.font.name = BELLE["font"]
        r.font.color.rgb = BELLE["white"] if i == 0 else BELLE["green"]
        p.space_after = Pt(4)
        p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
        r2 = p2.add_run(); r2.text = it.get("label", "")
        r2.font.size = Pt(SZ["body"]); r2.font.name = BELLE["font"]
        r2.font.color.rgb = BELLE["white"] if i == 0 else BELLE["ink2"]
    return slide


# ============================================================
# ============================================================
try:
    import consulting_shapes as _CS
except Exception:
    _CS = None


def _adapt(kind):
    """返回 fn(slide, data, top, height)；图形库不可用时返回 None。"""
    if _CS is None:
        return None

    def run(s, d, top, height):
        if kind == "logic_tree":
            _CS.logic_tree(s, d.get("root", ""), d.get("branches", []), top=top)
        elif kind == "cs_pyramid":
            _CS.pyramid_freeform(s, d.get("layers", []), top=top, height=height)
        elif kind == "cs_hbar":
            _CS.hbar_list(s, d.get("items", []), top=top)
        elif kind == "cs_matrix":
            _CS.matrix_2x2(s, d.get("quads", []), top=top, total_h=height,
                            axis_x=d.get("axis_x"), axis_y=d.get("axis_y"))
        elif kind == "cs_timeline":
            _CS.timeline(s, d.get("steps", []), top=top)
        elif kind == "cs_versus":
            _CS.versus(s, d.get("bad", d.get("left", {})),
                       d.get("good", d.get("right", {})),
                       mid=d.get("mid", "VS"), top=top, height=height)
        elif kind == "cs_rail":
            _CS.bullet_rail(s, d.get("items", []), top=top)
        elif kind == "cs_arch":
            _CS.layered_arch(s, d.get("layers", []), top=top)
        elif kind == "cs_funnel":
            _CS.funnel(s, d.get("stages", []), top=top, total_h=height)
        elif kind == "cs_cycle":
            _CS.cycle(s, d.get("items", []), center_text=d.get("center", ""),
                      cy=top + 4.4)
        elif kind == "cs_flow":
            _CS.arrow_flow(s, d.get("steps", []), top=top, h=min(height, 3.6))
        elif kind == "cs_hub":
            _CS.hub_spokes(s, d.get("center", ""), d.get("spokes", []),
                           cy=top + 4.4)
        elif kind == "cs_contain":
            _CS.contain_blocks(s, d.get("items", []), top=top)
        elif kind == "cs_two_eight":
            _CS.two_eight(s, d.get("core", {}), d.get("support", []), top=top)
    return run


CS_FUNCS = {}
CS_TOP = {}
CS_HEIGHT = {}
_CS_SPEC = [
    ("logic_tree", 3.8, 11.0),
    ("cs_pyramid", 3.8, 10.5),
    ("cs_hbar", 4.2, 8.0),
    ("cs_matrix", 4.0, 11.5),
    ("cs_timeline", 5.0, 9.0),
    ("cs_versus", 4.0, 10.5),
    ("cs_rail", 3.8, 11.0),
    ("cs_arch", 3.8, 11.0),
    ("cs_funnel", 3.8, 11.0),
    ("cs_cycle", 4.8, 12.0),
    ("cs_flow", 5.0, 3.6),
    ("cs_hub", 5.0, 12.0),
    ("cs_contain", 4.0, 11.5),
    ("cs_two_eight", 4.0, 11.5),
]
for _k, _t, _h in _CS_SPEC:
    _f = _adapt(_k)
    if _f:
        CS_FUNCS[_k] = _f
        CS_TOP[_k] = _t
        CS_HEIGHT[_k] = _h


# ============================================================
# 页面类型分发
# ============================================================
def render(prs, spec):
    kind = spec.get("type", "content")
    if kind == "cover":
        s = add_slide(prs, "cover")
        # 绿色装饰条
        deco = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(3.2), Cm(4.9), Cm(4.6), Cm(0.2))
        deco.fill.solid(); deco.fill.fore_color.rgb = BELLE["green"]
        deco.line.fill.background(); deco.shadow.inherit = False
        tb, tf = txbox(s, Cm(3.2), Cm(5.6), Cm(28), Cm(4.6))
        set_text(tf, spec.get("title", ""), 44, BELLE["ink"],
                 bold=True, space_after=14, line=1.12)
        tb2, tf2 = txbox(s, Cm(3.2), Cm(10.9), Cm(28), Cm(2.2))
        set_text(tf2, spec.get("subtitle", ""), 20, BELLE["green"],
                 bold=True, space_after=6)
        if spec.get("meta"):
            tb3, tf3 = txbox(s, Cm(3.2), Cm(14.4), Cm(28), Cm(2.2))
            set_text(tf3, spec["meta"], 13, BELLE["ink2"], space_after=5, line=1.4)
        return s

    if kind == "toc":
        s = add_slide(prs, "toc")
        tb, tf = txbox(s, Cm(3.2), Cm(3.0), Cm(27.5), Cm(2.0))
        set_text(tf, spec.get("title", "目录"), SZ["chapter_t"], BELLE["ink"],
                 bold=True, space_after=0)
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(3.2), Cm(4.9), Cm(4.2), Cm(0.16))
        bar.fill.solid(); bar.fill.fore_color.rgb = BELLE["green"]
        bar.line.fill.background(); bar.shadow.inherit = False
        items = spec.get("items", [])
        n = max(len(items), 1)
        rowh = Cm(11.2) / n
        for i, it in enumerate(items):
            y = Cm(6.0) + i * rowh
            num = s.shapes.add_shape(MSO_SHAPE.OVAL, Cm(3.3), y, Cm(1.15), Cm(1.15))
            num.fill.solid(); num.fill.fore_color.rgb = BELLE["green"]
            num.line.fill.background(); num.shadow.inherit = False
            num.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = num.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(i + 1)
            r.font.size = Pt(SZ["body"]); r.font.bold = True
            r.font.name = BELLE["font"]; r.font.color.rgb = BELLE["white"]
            tb2, tf2 = txbox(s, Cm(5.1), y - Cm(0.12), Cm(24), Cm(0.9))
            set_text(tf2, it.get("title", ""), SZ["h2"], BELLE["ink"], bold=True, space_after=3)
            if it.get("body"):
                tb3, tf3 = txbox(s, Cm(5.1), y + Cm(0.82), Cm(24),
                                 max(rowh - Cm(1.0), Cm(0.6)))
                set_text(tf3, it["body"], SZ["body_sm"], BELLE["ink2"], space_after=0)
        return s

    if kind == "chapter":
        s = add_slide(prs, "chapter")
        tb, tf = txbox(s, Cm(3.2), Cm(5.6), Cm(10), Cm(4.0))
        set_text(tf, spec.get("num", ""), SZ["chapter_num"], BELLE["green"],
                 bold=True, space_after=0)
        tb2, tf2 = txbox(s, Cm(3.2), Cm(9.8), Cm(26), Cm(3.4))
        set_text(tf2, spec.get("title", ""), SZ["chapter_t"], BELLE["ink"],
                 bold=True, space_after=8, line=1.2)
        if spec.get("sub"):
            tb3, tf3 = txbox(s, Cm(3.2), Cm(13.0), Cm(26), Cm(2.0))
            set_text(tf3, spec["sub"], SZ["body"], BELLE["ink2"], space_after=0)
        return s

    if kind == "end":
        s = add_slide(prs, "end")
        tb, tf = txbox(s, Cm(3.2), Cm(7.6), Cm(27.5), Cm(3.6))
        set_text(tf, spec.get("title", ""), 36, BELLE["ink"], bold=True,
                 space_after=10, align=PP_ALIGN.CENTER)
        if spec.get("sub"):
            tb2, tf2 = txbox(s, Cm(3.2), Cm(11.2), Cm(27.5), Cm(2.4))
            set_text(tf2, spec["sub"], SZ["body"], BELLE["green"],
                     align=PP_ALIGN.CENTER, space_after=0)
        return s

    # ---- 内容页 ----
    s = add_slide(prs, "content")
    page_title(s, spec.get("title", ""), spec.get("sub"))
    body_type = spec.get("body_type", "cards")
    data = spec.get("data", {})
    if body_type == "cards":
        cards(s, data.get("items", []), top=Cm(spec.get("top", 3.6)),
              height=Cm(spec["height"]) if spec.get("height") else None,
              cols=spec.get("cols"), numbered=spec.get("numbered", True))
    elif body_type == "quadrants":
        quadrants(s, None, None, None, None, data.get("quads", []),
                  y0=Cm(spec.get("top", 3.7)),
                  total_h=Cm(spec["height"]) if spec.get("height") else Cm(10.5))
    elif body_type == "chevrons":
        chevrons(s, data.get("steps", []), top=Cm(spec.get("top", 4.2)),
                 height=Cm(spec.get("height", 3.4)))
    elif body_type == "pyramid":
        pyramid(s, data.get("layers", []), top=Cm(spec.get("top", 3.9)),
                height=Cm(spec.get("height", 9.0)))
    elif body_type == "table":
        table(s, data.get("headers", []), data.get("rows", []),
              top=Cm(spec.get("top", 4.0)), height=Cm(spec.get("height", 9.0)))
    elif body_type == "bullets":
        bullets(s, data.get("items", []), top=Cm(spec.get("top", 4.0)),
                height=Cm(spec["height"]) if spec.get("height") else None)
    elif body_type == "compare":
        compare(s, data.get("bad", {}), data.get("good", {}),
                top=Cm(spec.get("top", 3.9)), height=Cm(spec.get("height", 10.5)))
    elif body_type == "kpi":
        kpi_row(s, data.get("items", []), top=Cm(spec.get("top", 3.9)))
    elif body_type == "text":
        tb, tf = txbox(s, Cm(1.6), Cm(spec.get("top", 4.0)), Cm(30.0), Cm(spec.get("height", 10.0)))
        set_text(tf, data.get("text", ""), SZ["body"], BELLE["ink2"], space_after=8)
    # ---------- 咨询级逻辑图形（来自 consulting_shapes.py） ----------
    elif body_type in CS_FUNCS:
        fn = CS_FUNCS[body_type]
        fn(s, data, float(spec.get("top", CS_TOP[body_type])),
           float(spec.get("height", CS_HEIGHT[body_type])))
    footer(s, spec.get("page"), spec.get("note"))
    return s


def build(spec, out_path, master=None):
    here = Path(__file__).resolve().parent
    master = master or (here.parent / "assets" / "百丽母版.pptx")
    prs = Presentation(str(master))
    # 清掉母版自带示例页
    xml_slides = prs.slides._sldIdLst
    for sld in list(xml_slides):
        rId = sld.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
        prs.part.drop_rel(rId)
        xml_slides.remove(sld)
    for page in spec.get("pages", []):
        render(prs, page)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return out


def main():
    # 先把 --demo 后紧跟的裸路径识别为输出路径
    argv = sys.argv[1:]
    i = argv.index("--demo") if "--demo" in argv else -1
    if i >= 0:
        pos_args = [x for x in argv if not x.startswith("-")]
        if pos_args and ("--out" not in argv and "-o" not in argv):
            argv = [x for x in argv if x != pos_args[0]] + ["--out", pos_args[0]]

    ap = argparse.ArgumentParser()
    ap.add_argument("--spec")
    ap.add_argument("--out", "-o", dest="out", required=True)
    ap.add_argument("--master")
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from demo_spec import DEMO
        spec = DEMO
    elif a.spec:
        spec = json.load(open(a.spec, encoding="utf-8"))
    else:
        ap.error("需要 --spec 或 --demo")
    p = build(spec, a.out, a.master)
    print("生成成功:", p, os.path.getsize(p), "bytes |", len(spec.get("pages", [])), "页")


if __name__ == "__main__":
    main()