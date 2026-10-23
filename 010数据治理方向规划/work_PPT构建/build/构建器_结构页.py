# -*- coding: utf-8 -*-
"""百丽数据治理方向汇报 41 页构建器（规格：讲演稿 V3.1 附录二）
纪律：图形优先（禁退化文字卡片）；族色/责任色统一；标题18加粗+左绿竖条；走读8列9-10.5pt
"""
import copy, json
from pptx import Presentation
from pptx.util import Cm, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

TPL = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/010数据治理方向规划/work_PPT构建/build/百丽数据治理方向汇报.pptx"

# —— 色板 ——
GREEN = "00B900"; DGREEN = "3D8C3A"; BLUE = "4086EB"; LGREEN = "6AC464"
ORANGE = "EF5630"; DBLUE = "1F5BB8"; AMBER = "FFB200"
BLACK = "0D0D0D"; GREY = "404040"; LGREY = "F0F0F0"; WHITE = "FFFFFF"
FAM_COLOR = {"A":GREEN,"B":GREEN,"C":GREEN,"D":DGREEN,"E":DGREEN,"F":BLUE,"G":BLUE,
             "H":LGREEN,"I":LGREEN,"J":LGREEN,"K":ORANGE,"L":DBLUE,"M":DBLUE,"N":AMBER}
RESP_COLOR = {"业务域":GREEN,"治理组":LGREEN,"平台组":BLUE}
FONT = "微软雅黑"

def rgb(hexs): return RGBColor.from_string(hexs)

class B:  # builder
    def __init__(self):
        self.prs = Presentation(TPL)
        # 清空 8 个示范页（保留版式链）
        xml_slides = self.prs.slides._sldIdLst
        for sld in list(xml_slides):
            xml_slides.remove(sld)
        self.W = self.prs.slide_width; self.H = self.prs.slide_height
    def slide(self, layout="蓝白绿-新"):
        lay = next(l for m in self.prs.slide_masters for l in m.slide_layouts if l.name == layout)
        s = self.prs.slides.add_slide(lay)
        # 清版式带来的占位符（保留背景装饰）
        for ph in list(s.shapes):
            if ph.has_text_frame and not ph.text_frame.text.strip():
                pass  # 背景装饰多为非占位符；占位符空则后续覆盖
        return s
    # —— 基元 ——
    def box(self, s, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE, shadow_off=True):
        sp = s.shapes.add_shape(shape, Cm(x), Cm(y), Cm(w), Cm(h))
        if fill is None: sp.fill.background()
        else: sp.fill.solid(); sp.fill.fore_color.rgb = rgb(fill)
        if line is None: sp.line.fill.background()
        else: sp.line.color.rgb = rgb(line); sp.line.width = Pt(lw)
        if shadow_off: sp.shadow.inherit = False
        return sp
    def text(self, s, x, y, w, h, runs, size=11, color=BLACK, bold=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, wrap=True, line_spacing=1.0):
        """runs: str 或 [(txt,{size,color,bold}),...] 或 [para1,para2] 每para可为str或runlist"""
        tb = s.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h)); tf = tb.text_frame
        tf.word_wrap = wrap; tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = Cm(0.05); tf.margin_top = tf.margin_bottom = Cm(0.02)
        paras = runs if isinstance(runs, list) else [runs]
        for i, para in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align; p.line_spacing = line_spacing
            prl = para if isinstance(para, list) else [(para, {})]
            for txt, st in prl:
                r = p.add_run(); r.text = txt
                r.font.name = FONT; r.font.size = Pt(st.get("size", size))
                r.font.bold = st.get("bold", bold); r.font.color.rgb = rgb(st.get("color", color))
                rPr = r._r.get_or_add_rPr()
                ea = rPr.makeelement(qn('a:ea'), {'typeface': FONT}); rPr.append(ea)
        return tb
    def arrow(self, s, x, y, w, h, fill=GREEN, shape=MSO_SHAPE.RIGHT_ARROW):
        return self.box(s, x, y, w, h, fill=fill, shape=shape)
    # —— 内容页标题（左绿竖条+18pt结论句）——
    def title(self, s, txt, sub=None):
        self.box(s, 0.6, 0.55, 0.18, 0.95, fill=GREEN)
        self.text(s, 1.0, 0.5, 31.5, 1.0, txt, size=18, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        if sub: self.text(s, 1.0, 1.42, 31.5, 0.6, sub, size=10, color=GREY)
    def footnote(self, s, txt):
        self.text(s, 0.8, 18.35, 32, 0.5, txt, size=8, color=GREY)

# ============ 结构页 ============
def p_cover(b):
    s = b.slide("2026封面")
    b.text(s, 2.5, 6.2, 28.7, 2.6, "让百丽的数据成为 AI 可消费、可信任的资产", size=30, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.box(s, 14.2, 9.3, 5.6, 1.0, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 14.2, 9.3, 5.6, 1.0, "2026年10月", size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.text(s, 2.5, 10.8, 28.7, 1.0, "—— 数据治理方向全景调研 × 百丽五大治理方向汇报 ——", size=13, color=GREY, align=PP_ALIGN.CENTER)
    b.text(s, 2.5, 12.0, 28.7, 0.8, "数据中台部 · 数据治理组", size=11, color=GREY, align=PP_ALIGN.CENTER)
def p_toc(b):
    s = b.slide("目录")
    items = [("01","行业全景","数据治理正在发生什么（含 14 族逐一走读）"),
             ("02","百丽总纲","一个总纲，五个方向"),
             ("03","五方向详解","目录 · 知识 · 血缘 · 质量 · 特征"),
             ("04","落地路径","推进顺序 · 角色分工 · 价值度量")]
    for i, (num, t, d) in enumerate(items):
        y = 2.6 + i*3.9
        b.box(s, 3.2, y, 2.6, 2.6, fill=GREEN, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, 3.2, y, 2.6, 2.6, num, size=26, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        b.text(s, 7.0, y+0.25, 22, 1.1, t, size=17, bold=True)
        b.text(s, 7.0, y+1.5, 22, 0.8, d, size=10.5, color=GREY)
def p_chapter(b, num, name, subs):
    s = b.slide("章节页")
    b.text(s, 2.2, 4.8, 10, 8.5, num, size=88, bold=True, color=GREEN, anchor=MSO_ANCHOR.MIDDLE)
    b.text(s, 11.5, 6.6, 12, 2.0, name, size=27, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    for i, t in enumerate(subs):
        y = 9.2 + i*1.15
        b.box(s, 11.9, y+0.16, 0.5, 0.16, fill=GREEN)
        b.text(s, 12.7, y, 18, 0.9, t, size=11.5, color=GREY)
def p_end(b):
    s = b.slide("2026结尾")
    b.text(s, 2.5, 3.2, 28.7, 1.6, [[("装得下",{"bold":True,"size":28,"color":GREEN}),(" · ",{"size":28}),("填得满",{"bold":True,"size":28,"color":LGREEN}),(" · ",{"size":28}),("连得上",{"bold":True,"size":28,"color":BLUE}),(" · ",{"size":28}),("信得过",{"bold":True,"size":28,"color":DGREEN}),(" · ",{"size":28}),("用得上",{"bold":True,"size":28,"color":ORANGE})]], align=PP_ALIGN.CENTER)
    b.text(s, 2.5, 5.4, 28.7, 1.0, "让百丽的数据成为 AI 可消费、可信任的资产", size=14, color=GREY, align=PP_ALIGN.CENTER)
    b.text(s, 2.5, 7.6, 28.7, 0.8, "下一步（建议 30 天内启动）", size=13, bold=True, align=PP_ALIGN.CENTER)
    acts = ["① 方向一启动：高频资产语义补充 + 就绪度评级首发","② 确认各方向试点范围（买手 / 核心指标 / 经营分析域 / 选品推荐）","③ 治理组产出第一批方法论模板并排培训"]
    for i, a in enumerate(acts):
        b.box(s, 6.2, 8.8+i*1.25, 21.5, 1.05, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, 6.6, 8.8+i*1.25, 20.8, 1.05, a, size=11, anchor=MSO_ANCHOR.MIDDLE)
    b.text(s, 2.5, 13.6, 28.7, 0.8, "谢谢 ｜ 数据中台部 · 数据治理组", size=11, color=GREY, align=PP_ALIGN.CENTER)

if __name__ == "__main__":
    b = B()
    p_cover(b); p_toc(b)
    print("结构页 2 ✓")
    b.prs.save(OUT)
