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
DECK = "/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/PPT_全集团宣贯版/AI数据资产目录建设方法论_全集团宣贯版.pptx"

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


# ================= 宣贯版通用渲染器（61块 × 8图式） =================
def head(s, no, title, sub, tag):
    page_header(s, title, sub, tag, 118)

def quote_pg(prs, title, sub, tag, big_lines, quote_src, minis=None, src=None):
    """金句页：大字金句 + 来源 + 可选mini回顾卡"""
    slide = add_slide(prs); s = S(slide)
    page_header(s, title, sub, tag, 130)
    a = s.rect(80, 140, 56, 4, "qa_acc", fill=BRAND)
    t = s.rect(80, 168, 800, 30 * len(big_lines), "qa_big")
    box(t, [(ln, 24, True, INK if i < len(big_lines) - 1 else LGREEN) for i, ln in enumerate(big_lines)], PP_ALIGN.LEFT)
    t = s.rect(80, 178 + 34 * len(big_lines), 700, 22, "qa_src")
    box(t, [(quote_src, 11, False, GRAY)], PP_ALIGN.LEFT)
    if minis:
        for i, (n, d) in enumerate(minis):
            x = 80 + i * ((880 - 80) // max(len(minis), 1))
            w = (880 - 80) // max(len(minis), 1) - 12
            c = s.rect(x, 380, w, 58, f"qa_m_{i}", fill=PALE2, rnd=0.10)
            t = s.rect(x + 10, 388, w - 20, 20, f"qa_mn_{i}"); box(t, [(n, 11, True, LGREEN)])
            t = s.rect(x + 10, 410, w - 20, 22, f"qa_md_{i}"); box(t, [(d, 8.5, False, GRAY)])
    if src:
        src_note(s, src, y=480)
    strip_styles(slide)

def cards_pg(prs, title, sub, tag, cards, footer=None, src=None, big_row=True):
    """渐变卡片阵列：cards=[(名称, 大字值, 描述)]，2-6卡自适应"""
    slide = add_slide(prs); s = S(slide)
    page_header(s, title, sub, tag, 130)
    n = len(cards)
    if n <= 3:
        cw, gap = 280, 16
    elif n == 4:
        cw, gap = 212, 12
    else:
        cw, gap = min(172, 860 // n), max(8, (860 - 172 * n) // max(n - 1, 1))
    total = cw * n + gap * (n - 1)
    x0 = 32 + max(0, (896 - total) // 2)
    for i, (nm, val, d) in enumerate(cards):
        x = x0 + i * (cw + gap)
        c = s.rect(x, 128, cw, 250 if big_row else 200, f"cd_{i}", rnd=0.07)
        grad(c)
        s.rect(x, 128, 3, 250 if big_row else 200, f"cd_acc_{i}", fill=C("CDDFC8") if i < n - 1 else C("A8DFA0"))
        t = s.rect(x + 12, 140, cw - 24, 22, f"cd_n_{i}"); box(t, [(nm, 12.5 if n <= 4 else 11, True, LGREEN)])
        t = s.rect(x + 10, 168, cw - 20, 56, f"cd_v_{i}")
        box(t, [(val, 15 if n <= 4 else 13, True, C("BF8500") if i == 0 and big_row else INK)])
        t = s.rect(x + 12, 228, cw - 24, 86, f"cd_d_{i}"); box(t, [(d, 9.5, False, GRAY)])
    if footer:
        b = hband(s, 32, 404 if big_row else 356, 896, 30, "cd_ft")
        t = s.rect(48, 409 if big_row else 361, 860, 20, "cd_ftt"); box(t, [(footer, 10, True, LGREEN)], PP_ALIGN.LEFT)
    if src:
        src_note(s, src, y=452 if footer else 400)
    strip_styles(slide)

def table_pg(prs, title, sub, tag, cols, widths, rows, note=None, src=None, hl_col=None):
    """对照总表：rows[0]=表头；hl_col=高亮列(0-based，绿粗)"""
    slide = add_slide(prs); s = S(slide)
    page_header(s, title, sub, tag, 130)
    n_r, n_c = len(rows), len(cols)
    y0, H = 126, min(330, 44 * n_r)
    gt = s.sp.add_table(n_r, n_c, Pt(32), Pt(y0), Pt(sum(widths)), Pt(H))
    tb = gt.table
    for i, wd in enumerate(widths):
        tb.columns[i].width = Pt(wd)
    for r in range(n_r):
        tb.rows[r].height = Pt(max(24, H // n_r - 2))
        for c in range(n_c):
            cell = tb.cell(r, c)
            cell.margin_left = cell.margin_right = Pt(6); cell.margin_top = cell.margin_bottom = Pt(2)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
            txt = rows[r][c]
            if r == 0:
                set_run(p.add_run(), txt, 11, True, WHITE)
                cell.fill.solid(); cell.fill.fore_color.rgb = LGREEN
            else:
                bold = c == 0 or (hl_col is not None and c == hl_col)
                col_ = LGREEN if (hl_col is not None and c == hl_col) else (INK if c == 0 else INK)
                set_run(p.add_run(), txt, 9.5 if n_c > 3 else 10.5, bold, col_)
                cell.fill.solid(); cell.fill.fore_color.rgb = WHITE if r % 2 else PALE2
    if note:
        b = hband(s, 32, y0 + H + 10, 896, 28, "tb_note")
        t = s.rect(48, y0 + H + 13, 860, 20, "tb_nt"); box(t, [(note, 9.5, True, LGREEN)], PP_ALIGN.LEFT)
    if src:
        src_note(s, src, y=min(478, y0 + H + (46 if note else 18)))
    strip_styles(slide)

def versus_pg(prs, title, sub, tag, lt, ld, rt, rd, footer=None, src=None, lbad=True):
    """cs_versus：左（✕蓝/✓蓝）右（✓绿）各2-3镜像行"""
    slide = add_slide(prs); s = S(slide)
    page_header(s, title, sub, tag, 130)
    mark_l = "✕" if lbad else "✓"
    lc = s.rect(32, 122, 424, 300, "vs_l", fill=BLUE_BG if lbad else C("F1F5F8"), rnd=0.05)
    t = s.rect(52, 132, 384, 24, "vs_lt"); box(t, [(f"{mark_l}  {lt}", 13, True, BLUE_LBL)], PP_ALIGN.LEFT)
    rc = s.rect(516, 122, 412, 300, "vs_r", fill=PALE2, rnd=0.05)
    t = s.rect(532, 132, 380, 24, "vs_rt"); box(t, [(f"✓  {rt}", 13, True, LGREEN)], PP_ALIGN.LEFT)
    y = 166
    for i, (h, d) in enumerate(ld):
        node(s, 52, y, 384, 74, f"vl_{i}", [(h, 11.5, True, BLUE_LBL), (d[:26], 9, False, INK)], fill=WHITE, line=C("B5D1EB"), align=PP_ALIGN.LEFT)
        y += 82
    y = 166
    for i, (h, d) in enumerate(rd):
        c = node(s, 532, y, 380, 74, f"vr_{i}", [(h, 11.5, True, LGREEN), (d[:26], 9, False, INK)], fill=WHITE, line=C("A8DFA0"), align=PP_ALIGN.LEFT)
        s.rect(532, y, 3, 74, f"vr_acc_{i}", fill=C("6AC464"))
        y += 82
    o = s.rect(462, 250, 44, 44, "vs_mid", fill=WHITE, line=AMBER, lw=1.5, rnd=0.5)
    box(o, [("VS", 13, True, C("BF8500"))])
    if footer:
        b = hband(s, 32, 434, 896, 26, "vs_ft")
        t = s.rect(48, 437, 860, 20, "vs_ftt"); box(t, [(footer, 10, True, LGREEN)], PP_ALIGN.LEFT)
    if src:
        src_note(s, src, y=470)
    strip_styles(slide)

def steps_pg(prs, title, sub, tag, steps, done_std=None, errors=None, src=None):
    """Step操作表：steps=[(Step号, 动作, 工具/判据, 产出)]"""
    slide = add_slide(prs); s = S(slide)
    page_header(s, title, sub, tag, 130)
    rows = [("Step", "动作", "工具 / 判据", "产出")] + steps
    table_pg_rows = rows
    n = len(rows)
    y0, rh = 126, min(56, 330 // n)
    for i, row in enumerate(rows):
        y = y0 + i * rh
        for c, (wd, txt) in enumerate(zip([80, 300, 320, 196], row)):
            if i == 0:
                cc = s.rect(32 + sum([80, 300, 320, 196][:c]), y, wd - 3, rh - 3, f"st_h{c}", fill=LGREEN, rnd=0.06)
                box(cc, [(txt, 10.5, True, WHITE)], PP_ALIGN.LEFT)
            else:
                bg = WHITE if i % 2 else PALE2
                cc = s.rect(32 + sum([80, 300, 320, 196][:c]), y, wd - 3, rh - 3, f"st_{i}_{c}", fill=bg, rnd=0.04)
                box(cc, [(txt[:24 if c == 1 else 22 if c == 2 else 14], 9, c == 0, INK if c else LGREEN)], PP_ALIGN.LEFT)
    yb = min(y0 + n * rh + 8, 462)
    if done_std and errors:
        b = hband(s, 32, yb, 448, 26, "st_done")
        t = s.rect(42, yb + 3, 428, 20, "st_dt"); box(t, [(f"✓ {done_std[:34]}", 8.5, True, LGREEN)], PP_ALIGN.LEFT)
        b2 = s.rect(488, yb, 440, 26, "st_err", fill=C("FFF0CC"), rnd=0.08)
        t = s.rect(498, yb + 3, 420, 20, "st_et"); box(t, [(f"✕ {errors[:34]}", 8.5, True, C("BF8500"))], PP_ALIGN.LEFT)
    else:
        if done_std:
            b = hband(s, 32, yb, 896, 26, "st_done")
            t = s.rect(48, yb + 3, 860, 20, "st_dt"); box(t, [(f"完成标准：{done_std}", 9.5, True, LGREEN)], PP_ALIGN.LEFT)
        if errors:
            b = s.rect(32, yb, 896, 26, "st_err", fill=C("FFF0CC"), rnd=0.08)
            t = s.rect(48, yb + 3, 860, 20, "st_et"); box(t, [(f"常见错误：{errors}", 9.5, True, C("BF8500"))], PP_ALIGN.LEFT)
    if src:
        src_note(s, src, y=min(478, yb + 32))
    strip_styles(slide)

def loop_pg(prs, title, sub, tag, nodes, labels, center=None, footer=None, src=None):
    """环形闭环：4节点矩形循环 + 边标签（上下横箭头+两侧竖线）"""
    slide = add_slide(prs); s = S(slide)
    page_header(s, title, sub, tag, 130)
    P = [(60, 150, 220, 60), (640, 150, 220, 60), (640, 330, 220, 60), (60, 330, 220, 60)]
    for i, (x, y, w, h) in enumerate(P):
        col = PALE2 if i % 2 == 0 else WHITE
        nd = nodes[i]
        lines = [(nd[0], 11.5, True, INK)] if isinstance(nd[0], str) and len(nd) == 1 else (
            [(nd[0], 11.5, True, INK), (str(nd[1])[:24], 8, False, GRAY)] if len(nd) == 2 else list(nd))
        node(s, x, y, w, h, f"lp_{i}", lines, fill=col, line=C("A8DFA0"), lw=1.1)
    a1 = s.add(MSO_SHAPE.RIGHT_ARROW, 300, 162, 320, 22, "lp_a1"); solid(a1, C("6AC464"))
    box(a1, [(labels[0], 9, True, WHITE)])
    s.line(750, 210, 750, 330, "lp_e2", C("46AB34"), 1.6, arrow=True)
    t = s.rect(764, 252, 130, 30, "lp_l2"); box(t, [(labels[1], 8.5, False, INK)], PP_ALIGN.LEFT)
    a3 = s.add(MSO_SHAPE.LEFT_ARROW, 300, 342, 320, 22, "lp_a3"); solid(a3, C("008B00"))
    box(a3, [(labels[2], 9, True, WHITE)])
    s.line(170, 330, 170, 210, "lp_e4", C("008B00"), 1.6, arrow=True)
    t = s.rect(184, 252, 110, 30, "lp_l4"); box(t, [(labels[3], 8.5, False, INK)], PP_ALIGN.LEFT)
    if center:
        cc = s.rect(350, 236, 220, 60, "lp_c", fill=C("F1F5F8"), rnd=0.15)
        box(cc, center)
    if footer:
        b = hband(s, 32, 416, 896, 28, "lp_ft")
        t = s.rect(48, 420, 860, 20, "lp_ftt"); box(t, [(footer, 10, True, LGREEN)], PP_ALIGN.LEFT)
    if src:
        src_note(s, src, y=456)
    strip_styles(slide)

def tree_pg(prs, title, sub, tag, root, mids, leaves, footer=None, src=None):
    """根因树：根→中→叶"""
    slide = add_slide(prs); s = S(slide)
    page_header(s, title, sub, tag, 130)
    node(s, 380, 126, 200, 40, "tr_root", [(root, 13, True, WHITE)], fill=C("008B00"))
    mw = 896 // len(mids)
    for i, (nm, d) in enumerate(mids):
        x = 32 + i * mw
        node(s, x + 8, 196, mw - 16, 48, f"tr_m_{i}", [(nm, 11.5, True, LGREEN), (d[:16], 8, False, GRAY)])
        s.line(480, 166, x + mw // 2, 196, f"tr_me_{i}", C("46AB34"), 1.1, arrow=True)
    lw = 896 // len(leaves)
    for i, (nm, parent) in enumerate(leaves):
        x = 32 + i * lw
        node(s, x + 8, 288, lw - 16, 40, f"tr_l_{i}", [(nm, 9, False, INK)], fill=WHITE, line=C("CDDFC8"))
        px = 32 + parent * mw + mw // 2
        s.line(px, 244, x + lw // 2, 288, f"tr_le_{i}", C("92D050"), 0.9)
    if footer:
        qc = s.rect(32, 352, 896, 46, "tr_ft", fill=PALE2, rnd=0.08)
        t = s.rect(48, 360, 864, 32, "tr_ftt"); box(t, [(footer, 10, True, INK)], PP_ALIGN.LEFT)
    if src:
        src_note(s, src, y=414)
    strip_styles(slide)

def divider11(prs, no, name, sub, items, quote, ch_idx):
    """11章节隔页"""
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    for ph in list(slide.placeholders): ph._element.getparent().remove(ph._element)
    s = S(slide)
    t = s.rect(60, 118, 210, 92, "d11_bg"); box(t, [(no, 58, True, C("D3F0CE"))], PP_ALIGN.LEFT)
    t = s.rect(58, 122, 206, 88, "d11_no"); box(t, [(no, 54, True, LGREEN)], PP_ALIGN.LEFT)
    t = s.rect(64, 222, 480, 40, "d11_nm"); box(t, [(name, 26, True, INK)], PP_ALIGN.LEFT)
    t = s.rect(64, 268, 520, 22, "d11_sb"); box(t, [(sub, 12, False, GRAY)], PP_ALIGN.LEFT)
    y = 316
    for i, x in enumerate(items):
        s.rect(68, y + 5, 5, 5, f"d11_dot_{i}", fill=C("6AC464"))
        t = s.rect(84, y, 560, 20, f"d11_it_{i}"); box(t, [(x, 10.5, False, INK)], PP_ALIGN.LEFT)
        y += 27
    t = s.rect(700, 122, 228, 30, "d11_pg", fill=WHITE, line=C("CDDFC8"), rnd=0.2)
    box(t, [(f"第 {ch_idx} 章 / 共 11 章", 10, True, GRAY)])
    b = hband(s, 60, 440, 836, 48, "d11_bd")
    t = s.rect(80, 449, 796, 30, "d11_q"); box(t, [(quote, 11, True, LGREEN)], PP_ALIGN.LEFT)
    strip_styles(slide)


# ===== 语义四构件（源自图集词汇，v2 沉淀） =====
def zone(s, x, y, w, h, name, color, title, tcolor, sub=None):
    c = s.rect(x, y, w, h, name, fill=color, rnd=0.03)
    t = s.rect(x + 14, y + 8, w - 28, 22, f"{name}_t"); box(t, [(title, 13.5, True, tcolor)], PP_ALIGN.LEFT)
    if sub:
        t2 = s.rect(x + 14, y + 30, w - 28, 16, f"{name}_s"); box(t2, [(sub, 8.5, False, GRAY)], PP_ALIGN.LEFT)
    return c

def anchor(s, cx, cy, d, name, label, fill=WHITE, line=None, tc=None, fs=15):
    if line is None: line = C("008B00")
    if tc is None: tc = C("008B00")
    o = s.rect(cx - d/2, cy - d/2, d, d, name, fill=fill, line=line, lw=1.5, rnd=0.5)
    box(o, [(label, fs, True, tc)])
    return o

def node(s, x, y, w, h, name, lines, fill=WHITE, line=None, lw=0.9, rnd=0.12, align=PP_ALIGN.CENTER):
    if line is None: line = C("CDDFC8")
    c = s.rect(x, y, w, h, name, fill=fill, line=line, lw=lw, rnd=rnd)
    box(c, lines, align)
    return c

def edge(s, x1, y1, x2, y2, name, label=None, color=None, lw=1.1, dash=None, arrow=True, lab_dy=-13, lab_w=96):
    ln = s.line(x1, y1, x2, y2, name, color or C("46AB34"), lw, dash, arrow)
    if label:
        mx, my = (x1 + x2)/2, (y1 + y2)/2 + lab_dy
        t = s.rect(mx - lab_w/2, my - 8, lab_w, 15, f"{name}_lab", fill=WHITE)
        box(t, [(label, 8, False, color or C("46AB34"))])
    return ln
