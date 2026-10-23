#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZhangBaili_PPT 构建共享库 —— E4验收配方工程化 + v2.4.3 gradFill子序修正
《AI数据资产目录建设方法论》季总汇报版 28页 deck。
色彩/字号/版式Token见 work/01_架构与整体设计.md §三。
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
DECK = "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_季总汇报版/AI数据资产目录建设方法论_领导汇报版.pptx"

# ===== Token（E4验收配方）=====
C = lambda h: RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER = C("008B00"), C("00B900"), C("FFB200")
PALE, PALE2 = C("E8F6E3"), C("E1F3E0")
BLUE, BLUE_LBL, BLUE_BG = C("4086EB"), C("2A669B"), C("E3F3FF")
RED_TXT = C("9C1B1B")
STAGE = ["D3F0CE", "A8DFA0", "6AC464", "00B900", "008B00"]  # 渐进五值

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

def box(sh, lines, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE):
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(3)
    tf.margin_top = tf.margin_bottom = Pt(0)
    for i, spec in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        set_run(p.add_run(), spec[0], spec[1], spec[2] if len(spec) > 2 else False,
                spec[3] if len(spec) > 3 else INK)

def solid(sh, fill=None, line=None, lw=0.75, dash=None):
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)
        if dash:
            ln = sh.line._get_or_add_ln()
            d = ln.find(qn('a:prstDash'))
            if d is None:
                d = etree.SubElement(ln, qn('a:prstDash'))
            d.set('val', dash)
    sh.shadow.inherit = False

def grad(sh, c2="E8F6E3", border="CDDFC8"):
    """大面积浅渐变：白→浅绿。v2.4.3修正：gradFill 插到 effectLst 之前（schema合法序）。"""
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for el in spPr.findall(qn('a:' + tag)):
            spPr.remove(el)
    g = etree.Element(qn('a:gradFill'))
    gsLst = etree.SubElement(g, qn('a:gsLst'))
    for pos, c in ((0, "FFFFFF"), (100000, c2)):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos))
        etree.SubElement(gs, qn('a:srgbClr'), val=c)
    etree.SubElement(g, qn('a:lin'), ang="5400000", scaled="1")
    eff = spPr.find(qn('a:effectLst'))
    if eff is not None:
        eff.addprevious(g)          # ← 子序纪律：fill 必须在 effectLst 前
    else:
        spPr.append(g)
    ln = spPr.find(qn('a:ln'))
    if ln is None:
        ln = etree.SubElement(spPr, qn('a:ln'))
    for ch in list(ln):
        ln.remove(ch)
    sf = etree.SubElement(ln, qn('a:solidFill'))
    etree.SubElement(sf, qn('a:srgbClr'), val=border)
    ln.set('w', '9525')

# ===== deck 管理 =====
def new_deck(keep_struct=False):
    """keep_struct=True：保留母版结构页 P1封面/P3目录/P8结尾（SKILL v2.4.8 硬规则），删 P2/P4-P7 说明页。"""
    shutil.copy(SRC, DECK)
    prs = Presentation(DECK)
    lst = prs.slides._sldIdLst
    drop = [2, 4, 5, 6, 7] if keep_struct else [1, 2, 3, 4, 5, 6, 7, 8]
    for idx, s in enumerate(list(lst), 1):
        if idx in drop:
            prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)
    return prs

def fill_cover(prs, title, date="2026 年 10 月", subtitle=None):
    """填充母版封面（P1）：idx13=主标题区(826x57,36pt)、idx11=日期区(101x22,12pt)；
    subtitle 以自绘叠加行放在主标题下方左侧（避开 idx11@x459）。"""
    sl = prs.slides[0]
    for ph in sl.placeholders:
        i = ph.placeholder_format.idx
        if i == 13:
            ph.text_frame.clear()
            box(ph, [(title, 36, True, INK)], PP_ALIGN.LEFT)
        elif i == 11:
            ph.text_frame.clear()
            box(ph, [(date, 11, False, GRAY)])
    if subtitle:
        s_ = S(sl)
        t = s_.rect(67, 146, 380, 18, "cover_sub")
        box(t, [(subtitle, 11, False, GRAY)], PP_ALIGN.LEFT)
    return sl

def fill_toc(prs, items):
    """填充母版目录页（P3）五条目占位符 idx11-15（414x26，18pt 单行）；不足清空留占位。"""
    sl = prs.slides[1]
    for ph in sl.placeholders:
        i = ph.placeholder_format.idx
        if 11 <= i <= 15:
            k = i - 11
            ph.text_frame.clear()
            if k < len(items):
                box(ph, [(items[k], 18, True, INK)], PP_ALIGN.LEFT)
    return sl

def drop_slides(prs, positions):
    """按当前顺序删页（drop_rel；孤儿部件由 purge_orphans 清除）。positions=1-based列表。"""
    lst = prs.slides._sldIdLst
    for idx, s in enumerate(list(lst), 1):
        if idx in positions:
            prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)

def move_last(prs, idx):
    """把第 idx 页（1-based，指当前顺序）移到末尾——结尾页归位用。"""
    lst = prs.slides._sldIdLst
    ids = list(lst)
    el = ids[idx - 1]
    lst.remove(el); lst.append(el)

def purge_orphans(path):
    """zip 级清除未被 presentation.xml.rels 引用的 slide 部件（兼容相对/绝对 Target）。"""
    import zipfile, re as _re, shutil as _sh
    tmp = path + ".purge"
    with zipfile.ZipFile(path) as zin:
        names = set(zin.namelist())
        pres_rels = zin.read("ppt/_rels/presentation.xml.rels").decode("utf-8")
        referenced = set()
        for m in _re.finditer(r'Target="([^"]+)"', pres_rels):
            t = m.group(1)
            t = t[1:] if t.startswith("/") else ("ppt/" + t if not t.startswith("ppt/") else t)
            t = t.replace("../", "")
            if _re.fullmatch(r"ppt/slides/slide\d+\.xml", t):
                referenced.add(t)
        slide_parts = set(n for n in names if _re.fullmatch(r"ppt/slides/slide\d+\.xml", n))
        orphans = slide_parts - referenced
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for n in sorted(names):
                if n in orphans:
                    continue
                m2 = _re.fullmatch(r"ppt/slides/_rels/(slide\d+\.xml)\.rels", n)
                if m2 and ("ppt/slides/" + m2.group(1)) in orphans:
                    continue
                zout.writestr(n, zin.read(n))
    _sh.move(tmp, path)
    return len(orphans)

def add_slide(prs):
    """内容版式（layouts[9]）+ TITLE占位符纪律：填idx0、删其余占位符。"""
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx == 0:
            ph.name = "标题 1"; ph.width = Pt(680)
        else:
            ph._element.getparent().remove(ph._element)
    return slide

def strip_styles(slide):
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)

class S:
    """页内形状工厂（绑定slide.shapes）。"""
    def __init__(self, slide):
        self.sp = slide.shapes
    def add(self, st, x, y, w, h, name):
        sh = self.sp.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
        sh.name = name
        sh.shadow.inherit = False
        return sh
    def rect(self, x, y, w, h, name, fill=None, line=None, lw=0.75, rnd=None):
        st = MSO_SHAPE.ROUNDED_RECTANGLE if rnd else MSO_SHAPE.RECTANGLE
        sh = self.add(st, x, y, w, h, name)
        if rnd:
            try: sh.adjustments[0] = rnd
            except Exception: pass
        solid(sh, fill, line, lw)
        return sh
    def line(self, x1, y1, x2, y2, name, color=None, lw=1.0, dash=None, arrow=None):
        ln = self.sp.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
        ln.name = name
        ln.line.color.rgb = color or GRAY; ln.line.width = Pt(lw)
        ln.shadow.inherit = False
        if dash:
            lnel = ln.line._get_or_add_ln()
            d = etree.SubElement(lnel, qn('a:prstDash')); d.set('val', dash)
        if arrow:
            lnel = ln.line._get_or_add_ln()
            he = etree.SubElement(lnel, qn('a:tailEnd')); he.set('type', 'triangle'); he.set('w', 'med'); he.set('len', 'med')
        return ln

# ===== 页级构件 =====
def page_header(s, title, subtitle, tag, tag_w=112):
    """标准标题区 y16-96：TITLE占位符18pt + 副题11pt灰 + 品牌accent线 + 琥珀角标。"""
    for ph in list(s.sp.placeholders):
        if ph.placeholder_format.idx == 0:
            box(ph, [(title, 18, True, INK)], PP_ALIGN.LEFT)
    t = s.rect(44, 52, 700, 20, "page_subtitle")
    box(t, [(subtitle, 11, False, GRAY)], PP_ALIGN.LEFT)
    a = s.rect(44, 78, 42, 3, "brand_accent", fill=BRAND)
    c = s.rect(812, 22, tag_w, 22, "corner_tag", fill=AMBER, rnd=0.3)
    box(c, [(tag, 9, True, INK)])

def stage_strip(s, names, x=32, y=112, w=176, h=44, notes=None):
    """E4渐进阶段条：Pentagon+Chevron互扣，终点唯一深绿。notes=每段下方小注。"""
    ends = []
    for i, name in enumerate(names):
        st = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
        cx = x + i * (w - 10)
        ch = s.add(st, cx, y, w, h, f"stage_{i}")
        solid(ch, C(STAGE[min(i, 4)]))
        lb = s.rect(cx + 18, y + 7, w - 34, h - 14, f"stage_txt_{i}")
        box(lb, [(name, 13, True, C("008B00") if i == 0 else WHITE)])
        ends.append(cx + w / 2)
    if notes:
        for i, nt in enumerate(notes):
            if not nt: continue
            s.line(ends[i], y + h, ends[i], y + h + 12, f"anchor_{i}", C("92D050"), 1)
            tb = s.rect(ends[i] - 70, y + h + 14, 140, 26, f"stage_note_{i}")
            box(tb, [(nt, 9, False, GRAY)])
    return ends

def hband(s, x, y, w, h, name, c2="E8F6E3"):
    b = s.rect(x, y, w, h, name, rnd=0.08)
    grad(b, c2)
    return b

def qmark(s, x, y, size, name, color=RED_TXT, char="✕"):
    """判定/对错标记（非色备份：✕✓字符在场）。"""
    t = s.rect(x, y, size, size, name)
    box(t, [(char, 13, True, color)])
    return t

def src_note(s, text, x=32, y=500, w=880, name="src_note"):
    """页底出处小注（y=500 与页脚品牌带之间安全带，9pt灰）。"""
    t = s.rect(x, y, w, 14, name)
    box(t, [(text, 8.5, False, GRAY)], PP_ALIGN.LEFT)
