#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第三批 P21-P30（基于源页逻辑架构重建）
P21三列DIKW / P22五维对比 / P23三循环DIKW / P24建模对比 / P25四要素案例 /
P26 FIBO映射 / P27 ODRL模型 / P28约束三列 / P29时间轴 / P30双核三连接
"""
import shutil, math
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/A5-batch3.pptx"
C = lambda h: RGBColor(int(h[0:2],16), int(h[2:4],16), int(h[4:6],16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER, AMBER_T = C("008B00"), C("00B900"), C("FFB200"), C("FFF0CC")
BLUE_D, BLUE_L = C("235C91"), C("2A669B")
LADDER = ["D3F0CE", "A8DFA0", "6AC464", "00B900", "008B00"]

def set_run(r, t, s, b=False, c=INK):
    r.text = t
    r.font.size, r.font.bold, r.font.name = Pt(s), b, "微软雅黑"
    r.font.color.rgb = c
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None: ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', "微软雅黑")

def box(sh, lines, align=PP_ALIGN.CENTER):
    tf = sh.text_frame
    tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(3); tf.margin_top = tf.margin_bottom = Pt(0)
    for i, sp_ in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        set_run(p.add_run(), sp_[0], sp_[1], sp_[2] if len(sp_)>2 else False, sp_[3] if len(sp_)>3 else INK)

def solid(sh, fill=None, line=None, lw=0.75):
    if fill is None: sh.fill.background()
    else: sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None: sh.line.fill.background()
    else: sh.line.color.rgb = line; sh.line.width = Pt(lw)
    sh.shadow.inherit = False

def grad(sh, c2="E8F6E3"):
    spPr = sh._element.spPr
    for tag in ('solidFill','noFill','gradFill'):
        for el in spPr.findall(qn('a:'+tag)): spPr.remove(el)
    g = etree.SubElement(spPr, qn('a:gradFill')); gsLst = etree.SubElement(g, qn('a:gsLst'))
    for pos, c in ((0,"FFFFFF"),(100000,c2)):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos)); etree.SubElement(gs, qn('a:srgbClr'), val=c)
    etree.SubElement(g, qn('a:lin'), ang="5400000", scaled="1")
    ln = spPr.find(qn('a:ln'))
    if ln is None: ln = etree.SubElement(spPr, qn('a:ln'))
    for ch in list(ln): ln.remove(ch)
    sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val="CDDFC8")
    ln.set('w','9525')
    eff = spPr.find(qn('a:effectLst'))
    if eff is not None:
        for el in (g, ln):
            spPr.remove(el); eff.addprevious(el)

def card(sp, add, x, y, w, h, name, bar_color="008B00"):
    c = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, name); grad(c)
    bar = add(MSO_SHAPE.RECTANGLE, x, y, 4, h, name+"_bar"); solid(bar, C(bar_color))
    return c

def new_slide(prs, title, subtitle, tag=None):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    def add(st, x, y, w, h, name):
        sh = slide.shapes.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h)); sh.name = name; sh.shadow.inherit = False
        return sh
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx == 0:
            ph.name = "标题 1"; ph.width = Pt(660)
            box(ph, [(title, 18, True, INK)], PP_ALIGN.LEFT)
        else: ph._element.getparent().remove(ph._element)
    t = add(MSO_SHAPE.RECTANGLE, 44, 52, 700, 20, "sub"); solid(t)
    box(t, [(subtitle, 11, False, GRAY)], PP_ALIGN.LEFT)
    a = add(MSO_SHAPE.RECTANGLE, 44, 76, 42, 3, "acc"); solid(a, BRAND)
    if tag:
        c = add(MSO_SHAPE.ROUNDED_RECTANGLE, 780, 22, 144, 24, "tag"); solid(c, AMBER)
        box(c, [(tag, 9.5, True, INK)])
    return slide, add

def down_arrow(sp, add, x, y, w, h, name, color=C("6AC464")):
    a = add(MSO_SHAPE.DOWN_ARROW, x, y, w, h, name); solid(a, color); return a

def right_arrow(sp, add, x, y, w, h, name, color=C("6AC464")):
    a = add(MSO_SHAPE.RIGHT_ARROW, x, y, w, h, name); solid(a, color); return a

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst): prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)

# ============ P21 三列：系统→AI(DIKW+本体)→业务结果 ============
s, add = new_slide(prs, "系统 × AI × 业务结果：DIKW 贯通链路", "感官—思考—行动的系统信号，经 AI 数据→智慧升华，产出业务结果", "总图集 21")
# 左：系统
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 100, 240, 48, "p21lh"); solid(lh, BLUE_D)
box(lh, [("系统（System）", 13, True, WHITE)])
SYS = [("感官（Sense）", "采集业务信号"), ("思考（Think）", "流转与加工"), ("行动（Act）", "执行与反馈")]
for k, (a_, b_) in enumerate(SYS):
    y = 164 + k*94
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 240, 82, f"l21_{k}")
    solid(cc, C("F1F5F8"), C("B5D1EB"), 0.75); box(cc, [(a_, 12.5, True, BLUE_L), (b_, 9.5, False, GRAY)])
er = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 446, 240, 40, "p21er"); solid(er, C("EFF6FB"), C("B5D1EB"), 0.75)
box(er, [("ERP 等企业系统", 11, True, BLUE_L)])
right_arrow(s, add, 288, 270, 30, 22, "p21a1", C("92D050"))
# 中：AI DIKW + 本体底座
mh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 330, 100, 300, 48, "p21mh"); solid(mh, C("008B00"))
box(mh, [("AI", 13, True, WHITE)])
DIKW = [("智慧（Intelligence）", "008B00", WHITE), ("知识（Knowledge）", "00B900", WHITE),
        ("信息（Information）", "6AC464", C("1E5E20")), ("数据（Data）", "A8DFA0", C("1E5E20"))]
for k, (t_, hc, tc) in enumerate(DIKW):
    y = 158 + k*66
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 330, y, 300, 56, f"dk{k}")
    solid(b, C(hc)); box(b, [(t_, 12, True, tc)])
    if k < 3: down_arrow(s, add, 472, y+57, 16, 8, f"dka{k}", C("A8DFA0"))
ont = add(MSO_SHAPE.ROUNDED_RECTANGLE, 330, 424, 300, 40, "p21ont"); solid(ont, C("FFF0CC"), AMBER, 0.5)
box(ont, [("本体（Ontology）语义底座", 11.5, True, C("7A5C00"))])
right_arrow(s, add, 640, 270, 30, 22, "p21a2", C("92D050"))
# 右：业务结果
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 680, 100, 260, 48, "p21rh"); solid(rh, C("006D00"))
box(rh, [("业务结果（Action）", 13, True, WHITE)])
ACT = [("智能决策", "智慧驱动的判断"), ("自主行动", "Agent 执行闭环"), ("价值沉淀", "结果反哺数据")]
for k, (a_, b_) in enumerate(ACT):
    y = 164 + k*94
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 680, y, 260, 82, f"r21_{k}")
    solid(cc, C("F0F9EC"), C("CDDFC8"), 0.75); box(cc, [(a_, 12.5, True, LGREEN), (b_, 9.5, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 446, 0, 0, "p21z"); solid(nb)
nb._element.getparent().remove(nb._element)
nb = add(MSO_SHAPE.RECTANGLE, 680, 446, 260, 40, "p21n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("从信号到结果：本体托底，DIKW 逐层升华", 10.5, True, C("7A5C00"))])

# ============ P22 五维对比：面向人 vs 面向AI 的语言 ============
s, add = new_slide(prs, "面向人的自然语言 vs 面向 AI 的形式化语言", "同一业务语义的两种表达——「一看就懂」与「机器可执行」", "总图集 22")
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 240, 96, 320, 42, "p22lh"); solid(lh, BLUE_D)
box(lh, [("面向人的自然语言", 13.5, True, WHITE)])
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 620, 96, 320, 42, "p22rh"); solid(rh, C("008B00"))
box(rh, [("面向 AI 的形式化语言", 13.5, True, WHITE)])
D22 = [("核心目标", "「一看就懂」", "让机器可解析、可执行"),
       ("表达形态", "自然语言文本、可视化", "类型化断言、逻辑规则、契约化行动"),
       ("解析方式", "人通过语义理解", "机器通过语法解析语义"),
       ("处理逻辑", "启发式、经验式", "演绎式、确定性推理"),
       ("执行方式", "人确认后触发", "满足条件自动执行")]
for k, (dim, lv, rv) in enumerate(D22):
    y = 150 + k*64
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 184, 52, f"d22_{k}")
    solid(d, C("F1F5F8"), None); box(d, [(dim, 12, True, BLUE_L)])
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 240, y, 320, 52, f"l22_{k}")
    solid(lb, C("EFF6FB"), C("B5D1EB"), 0.5); box(lb, [(lv, 11.5, False, INK)])
    ar = right_arrow(s, add, 566, y+16, 48, 20, f"ar22_{k}", C("92D050"))
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 620, y, 320, 52, f"r22_{k}")
    solid(rb, C("EFF9EC"), C("CDDFC8"), 0.5); box(rb, [(rv, 11.5, True, C("1E5E20"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 476, 900, 18, "p22n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("两种语言并存：人看自然语言，机器读形式化断言——本体是翻译层", 10, True, C("7A5C00"))])

# ============ P23 三循环 DIKW ============
s, add = new_slide(prs, "人、AI、人 + AI：三个 DIKW 循环", "数据→信息→知识→智慧逐层升华；人沉淀事理，AI 活化知识，人机连接事实", "总图集 23")
def dikw_cycle(x0, title, sub, echo):
    chd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x0, 100, 380, 260, f"cyc_{title}")
    grad(chd)
    ca = add(MSO_SHAPE.CIRCULAR_ARROW, x0+16, 112, 34, 30, f"cir_{title}"); solid(ca, C("6AC464"))
    tt = add(MSO_SHAPE.RECTANGLE, x0+58, 114, 300, 26, f"cyt_{title}"); solid(tt)
    box(tt, [(title, 14, True, LGREEN)], PP_ALIGN.LEFT)
    ts = add(MSO_SHAPE.RECTANGLE, x0+58, 142, 300, 18, f"cys_{title}"); solid(ts)
    box(ts, [(sub, 9.5, False, GRAY)], PP_ALIGN.LEFT)
    LV = [("智慧 Wisdom", "008B00", WHITE), ("知识 Knowledge", "00B900", WHITE),
          ("信息 Information", "A8DFA0", C("1E5E20")), ("数据 Data", "D3F0CE", C("1E5E20"))]
    for k, (t_, hc, tc) in enumerate(LV):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x0+20, 170+k*44, 188, 36, f"lv_{title}_{k}")
        solid(b, C(hc)); box(b, [(t_, 10, True, tc)])
    eb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x0+232, 170, 132, 172, f"echo_{title}")
    solid(eb, WHITE, C("A8DFA0"), 1.0); box(eb, [(echo[0], 11, True, C("1E5E20")), (echo[1], 9.5, False, GRAY)])
    return chd
diw_kw = [("智慧 Wisdom", "008B00", WHITE)]
dikw_cycle(40, "人的 DIKW 循环", "感知 · 经验 · 判断", ("沉淀事理", "把经验固化为规则"))
dikw_cycle(440, "AI 的 DIKW 循环", "解析 · 学习 · 推理", ("活化知识", "把存量知识用起来"))
for x_ in (228, 628):
    down_arrow(s, add, x_, 362, 20, 16, f"p23a_{x_}", C("6AC464"))
jnt = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 384, 900, 46, "p23j"); solid(jnt, C("008B00"))
box(jnt, [("人 + AI 的 DIKW 循环 ｜ 连接事实 · 联接语义——数据到智慧的共同升华", 13, True, WHITE)])
inb = add(MSO_SHAPE.RECTANGLE, 40, 436, 900, 16, "p23in"); solid(inb)
box(inb, [("输入：真实业务 → 感知 → 数据（传感器 · 文本解析）｜ 智慧层效果回流数据层，形成闭环", 8.5, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 456, 900, 34, "p23n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("三循环分工：人给规则，AI 给规模，人 + AI 给闭环——DIKW 不再是静态金字塔，而是运转的飞轮", 10.5, True, C("7A5C00"))])

# ============ P24 建模对比：传统建模 vs 本体建模 ============
s, add = new_slide(prs, "传统建模 vs 本体建模：四类信息的语义增强", "从「发生了什么」的静态记录，到带上文、可复用、可执行的语义资产", "总图集 24")
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 400, 42, "p24lh"); solid(lh, BLUE_D)
box(lh, [("传统建模", 13.5, True, WHITE)])
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 540, 96, 400, 42, "p24rh"); solid(rh, C("008B00"))
box(rh, [("本体建模", 13.5, True, WHITE)])
D24 = [("对象定义", "实体是什么（业务事实：发生了什么）", "将孤立概念增强为带上文的业务事实"),
       ("属性描述", "有什么特征", "将零散属性增强为可复用的语义资产"),
       ("规律逻辑", "遵循什么规则 + 为何如此", "将静态关系增强为动态关系约束"),
       ("行动链路", "如何触发 + 何时何地何种状态", "行动契约化：条件满足即可执行")]
for k, (dim, lv, rv) in enumerate(D24):
    y = 150 + k*72
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 130, 60, f"d24_{k}")
    solid(d, C("F1F5F8"), None); box(d, [(dim, 12, True, BLUE_L)])
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 182, y, 258, 60, f"l24_{k}")
    solid(lb, C("EFF6FB"), C("B5D1EB"), 0.5); box(lb, [(lv, 10.5, False, INK)])
    ar = right_arrow(s, add, 448, y+20, 84, 20, f"ar24_{k}", C("92D050"))
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 540, y, 400, 60, f"r24_{k}")
    solid(rb, C("EFF9EC"), C("CDDFC8"), 0.5); box(rb, [(rv, 11, True, C("1E5E20"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 442, 900, 46, "p24n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("核心价值：让业务知识从「静态描述」升级为「动态可执行」——四类信息全面增强为机器可用的语义资产", 11.5, True, C("7A5C00"))])

# ============ P25 Prompt 工程四要素（水稻案例） ============
s, add = new_slide(prs, "Prompt 工程四要素：植保专家助手实战", "立角色 → 述问题 → 补要求 → 执行方案，事实与事理双本体支撑", "总图集 25")
ST25 = [("① 立角色", "「你现在是农业水稻种植专家，以专业人士身份作答」"),
        ("② 述问题", "「用户说稻田有虫，请帮忙生成诊断与建议」"),
        ("③ 补要求", "「给出水稻病虫害防治建议，补充用药与时机要求」"),
        ("④ 执行方案", "「做一个作业工单，由植保无人机自动执行」")]
for k, (a_, b_) in enumerate(ST25):
    y = 96 + k*86
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 130, 74, f"h25_{k}")
    solid(hd, C(LADDER[min(k+1, 4)])); box(hd, [(a_, 12.5, True, C("1E5E20") if k == 0 else WHITE)])
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 182, y, 400, 74, f"c25_{k}")
    grad(cc); box(cc, [(b_, 11, False, INK)], PP_ALIGN.LEFT)
    if k < 3: down_arrow(s, add, 100, y+75, 14, 9, f"da25_{k}", C("A8DFA0"))
tl = add(MSO_SHAPE.RECTANGLE, 608, 96, 332, 22, "p25t"); solid(tl)
box(tl, [("双本体支撑", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
fact = add(MSO_SHAPE.ROUNDED_RECTANGLE, 608, 124, 332, 118, "p25fact")
solid(fact, C("EFF6FB"), C("B5D1EB"), 0.75)
box(fact, [("事实：地块资产 + 症状描述本体", 11.5, True, BLUE_L), ("地块实体 · 虫害症状观测记录", 10, False, GRAY)])
logic = add(MSO_SHAPE.ROUNDED_RECTANGLE, 608, 254, 332, 118, "p25logic")
solid(logic, C("F0F9EC"), C("CDDFC8"), 0.75)
box(logic, [("事理：病虫害 + 农药规则本体", 11.5, True, LGREEN), ("虫害→药剂→时机→剂量的规则链", 10, False, GRAY)])
for y_ in (242, 372):
    down_arrow(s, add, 762, y_, 18, 10, f"p25a_{y_}", C("A8DFA0"))
concl = add(MSO_SHAPE.ROUNDED_RECTANGLE, 608, 386, 332, 60, "p25con"); solid(concl, C("008B00"))
box(concl, [("让 Agent 基于事实、按照事理来行动", 12, True, WHITE), ("场景：「稻田病虫害防治」植保专家助手", 9.5, False, C("E8F6E3"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 440, 542, 52, "p25n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("四要素给的是骨架，双本体给的是业务脑子", 10.5, True, C("7A5C00")),
         ("落地效果：经验 → 可执行工单，专家知识直接驱动无人机作业", 9.5, False, GRAY)])

# ============ P26 FIBO：机构间本体对齐 ============
s, add = new_slide(prs, "机构间通过本体对齐业务语义：FIBO 实践", "三家用语各异，映射为金融行业业务本体，抵押品估值语义统一", "总图集 26")
BK = [("银行 A", "collateral"), ("银行 B", "mortgage · 银行B系统"), ("银行 C", "CKDY")]
for k, (bk, term) in enumerate(BK):
    x = 40 + k*304
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 284, 78, f"bk{k}")
    solid(cc, C("F1F5F8"), C("B5D1EB"), 0.75)
    box(cc, [(bk, 12.5, True, BLUE_L), ("抵押品估值：" + term, 10.5, False, INK)])
    up = add(MSO_SHAPE.UP_ARROW, x+130, 180, 24, 26, f"up26_{k}"); solid(up, C("92D050"))
fib = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 214, 900, 46, "p26fib"); grad(fib)
fibbar = add(MSO_SHAPE.RECTANGLE, 40, 214, 6, 46, "p26fibbar"); solid(fibbar, C("008B00"))
box(fib, [("FIBO 金融行业业务本体 ｜「映射为」——各家用语对齐到同一语义", 13.5, True, C("008B00"))])
BASE26 = [("顶层领域", "008B00"), ("目录", "00B900"), ("权益 + 关系约束", "6AC464"), ("日期 / 时间", "A8DFA0")]
tt = add(MSO_SHAPE.RECTANGLE, 40, 268, 900, 20, "p26bt"); solid(tt)
box(tt, [("FIBO 基础架构（分层底座，色条由深到浅）", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, (t_, hc) in enumerate(BASE26):
    y = 294 + k*40
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 560, 32, f"b26_{k}")
    grad(b)
    bar = add(MSO_SHAPE.RECTANGLE, 40, y, 6, 32, f"b26bar_{k}"); solid(bar, C(hc))
    box(b, [(t_, 11, True, C("1E5E20"))])
side = card(s, add, 624, 294, 316, 152, "p26side", "A8DFA0")
st = add(MSO_SHAPE.RECTANGLE, 640, 304, 284, 22, "p26st"); solid(st)
box(st, [("为什么能对齐？", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
for k, ln_ in enumerate(["同一概念，三种用语", "collateral / mortgage / CKDY", "统一映射到 FIBO 语义"]):
    sb = add(MSO_SHAPE.RECTANGLE, 640, 330+k*36, 284, 30, f"p26sr_{k}"); solid(sb)
    box(sb, [(ln_, 10, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 466, 900, 26, "p26n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("对齐价值：跨机构语义互通——抵押品估值不再因用语不同而割裂", 10.5, True, C("7A5C00"))])

# ============ P27 ODRL：数据使用控制 ============
s, add = new_slide(prs, "ODRL 本体语义模型：数据使用控制", "W3C 标准——从组织规则到技术执行，20+ 种使用控制落地", "总图集 27")
po = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 180, 64, "p27po"); solid(po, BLUE_D)
box(po, [("Policy（政策）", 12, True, WHITE), ("uid 标识", 9, False, C("D8E6F5"))])
oa = [("Offer（要约）", 260, 96), ("Agreement（协议）", 260, 168)]
for t_, x_, y_ in oa:
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x_, y_, 210, 56, f"oa_{t_[:3]}")
    grad(b); box(b, [(t_, 11.5, True, LGREEN)])
    ln = add(MSO_SHAPE.RIGHT_ARROW, 224, y_+20, 32, 16, f"ln_{t_[:3]}"); solid(ln, C("92D050"))
ap = [("Asset（资产）", 500, 96), ("Party（参与方）", 500, 168)]
for t_, x_, y_ in ap:
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x_, y_, 200, 56, f"ap_{t_[:3]}")
    solid(b, C("F1F5F8"), C("B5D1EB"), 0.75); box(b, [(t_, 11.5, True, BLUE_L)])
    ln2 = add(MSO_SHAPE.RIGHT_ARROW, 474, y_+20, 22, 16, f"p27ln2_{t_[:3]}"); solid(ln2, C("92D050"))
pp = [("Permission（许可）", 40, 168), ("Prohibition（禁止）", 40, 240)]
for t_, x_, y_ in pp:
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x_, y_, 180, 56, f"pp_{t_[:3]}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.75); box(b, [(t_, 11, True, C("1E5E20"))])
    ln3 = add(MSO_SHAPE.RIGHT_ARROW, 224, y_+20, 32, 16, f"ln3_{t_[:3]}"); solid(ln3, C("92D050"))
con = add(MSO_SHAPE.ROUNDED_RECTANGLE, 260, 240, 210, 56, "p27con")
solid(con, C("FFF0CC"), AMBER, 0.5); box(con, [("Logical / Set 约束", 11, True, C("7A5C00")), ("Condition · Constraint", 9.5, False, GRAY)])
ucc = card(s, add, 720, 96, 220, 200, "p27uc", "FFB200")
uct = add(MSO_SHAPE.RECTANGLE, 736, 106, 188, 24, "p27uct"); solid(uct)
box(uct, [("20+ 种数据使用控制", 11.5, True, C("7A5C00"))], PP_ALIGN.LEFT)
for k, ex_ in enumerate(["仅限内部使用", "禁止再分发", "时限内使用", "地域范围限制"]):
    ub = add(MSO_SHAPE.ROUNDED_RECTANGLE, 736, 136+k*38, 188, 32, f"p27ucr_{k}")
    solid(ub, C("FFF8E8"), C("FFD57A"), 0.5); box(ub, [(ex_, 10, False, INK)])
CH27 = ["组织规则 / 法律合同", "访问控制", "使用控制", "技术执行"]
for k, t_ in enumerate(CH27):
    x = 40 + k*228
    hd = add(MSO_SHAPE.PENTAGON if k == 0 else MSO_SHAPE.CHEVRON, x, 352, 220, 44, f"ch27_{k}")
    solid(hd, C(LADDER[k])); box(hd, [(t_, 11, True, C("1E5E20") if k == 0 else WHITE)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 416, 900, 34, "p27n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("落地链路：合同条款 → 权限判定 → 使用约束 → 代码执行——数据主权从纸面走进系统", 11, True, C("7A5C00"))])
nb2 = add(MSO_SHAPE.RECTANGLE, 40, 458, 900, 32, "p27m"); solid(nb2)
box(nb2, [("ODRL 为 W3C 标准；Permission/Prohibition 由 Policy 约束（Constraint），关联 Asset 与 Party", 9.5, False, GRAY)])

# ============ P28 本体约束三列 ============
s, add = new_slide(prs, "本体模型的三类约束：让 AI 懂规则", "类/属性/基数 · 查询逻辑 · 数据关系——约束即推理燃料", "总图集 28")
HD28 = [("约束类型", 40, 220), ("典型示例", 276, 400), ("推理价值", 696, 244)]
for t_, x_, w_ in HD28:
    h = add(MSO_SHAPE.RECTANGLE, x_, 96, w_, 36, f"hd28_{t_[:2]}"); solid(h, C("008B00"))
    box(h, [(t_, 12.5, True, WHITE)])
R28 = [("类 / 属性 / 基数约束", "苹果是水果，水果与蔬菜互斥", "减少人工标注，支持规则匹配"),
       ("查询逻辑约束", "客户隐私数据仅交易员可查", "精准联结数据，提升推理效率"),
       ("数据 / 关系约束", "库存低于安全线，触发补货提醒", "消除数据矛盾，保障结果一致")]
for k, (a_, b_, c_) in enumerate(R28):
    y = 144 + k*98
    for t_, x_, w_, tc, bold in ((a_, 40, 220, BLUE_L, True), (b_, 276, 400, INK, False), (c_, 696, 244, C("1E5E20"), True)):
        cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, x_, y, w_, 86, f"r28_{k}_{x_}")
        if x_ == 40: solid(cc, C("F1F5F8"), None)
        elif x_ == 276: solid(cc, WHITE, C("B5D1EB"), 0.75)
        else: solid(cc, C("EFF9EC"), C("CDDFC8"), 0.5)
        box(cc, [(t_, 11.5 if x_ != 276 else 11, bold, tc)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 442, 900, 46, "p28n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("约束即推理燃料：三类约束让 AI 从「查数据」进化为「懂规则」——查询更准、标注更省、结果更一致", 11.5, True, C("7A5C00"))])

# ============ P29 AI 发展时间轴 ============
s, add = new_slide(prs, "AI 四十年技术演进与业务应用", "1980 感知机 → 2022 多模态智能体——技术里程碑驱动应用浪潮", "总图集 29")
ax = add(MSO_SHAPE.RECTANGLE, 60, 268, 860, 3, "p29ax"); solid(ax, C("6AC464"))
tip = add(MSO_SHAPE.RIGHT_ARROW, 920, 262, 22, 15, "p29tip"); solid(tip, C("6AC464"))
T29 = [("1980", "感知机诞生", ""),
       ("1990", "反向传播算法", ""),
       ("2010", "统计机器学习 · 卷积神经网络", "智能网点 · 机器人客服"),
       ("2020", "大语言模型 · 知识图谱", "精准风险评估"),
       ("2022", "多模态大模型 · 智能体", "智能化应用全面展开")]
for k, (yr, tech, app) in enumerate(T29):
    x = 70 + k*178
    hc = LADDER[k] if k < 4 else "008B00"
    tc = C("1E5E20") if k < 2 else WHITE
    dot = add(MSO_SHAPE.OVAL, x+64, 259, 20, 20, f"dot{k}"); solid(dot, C(hc), WHITE, 1.5)
    yl = add(MSO_SHAPE.RECTANGLE, x, 284, 150, 22, f"yl{k}"); solid(yl)
    box(yl, [(yr, 13, True, C("235C91") if k < 2 else C("008B00"))])
    tb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x-6, 178, 162, 74, f"tb{k}")
    solid(tb, C("EFF6FB"), C("B5D1EB"), 0.75); box(tb, [(tech, 10, False, INK)])
    ln = add(MSO_SHAPE.RECTANGLE, x+73, 252, 2, 8, f"ln29_{k}"); solid(ln, C("A8DFA0"))
    if app:
        ab = add(MSO_SHAPE.ROUNDED_RECTANGLE, x-6, 314, 162, 60, f"ab{k}")
        solid(ab, C("F0F9EC"), C("CDDFC8"), 0.75); box(ab, [("应用", 8.5, True, LGREEN), (app, 9.5, False, INK)])
tt = add(MSO_SHAPE.RECTANGLE, 60, 150, 300, 20, "p29t1"); solid(tt)
box(tt, [("技术里程碑（上）", 11, True, BLUE_L)], PP_ALIGN.LEFT)
tt2 = add(MSO_SHAPE.RECTANGLE, 60, 386, 300, 20, "p29t2"); solid(tt2)
box(tt2, [("业务应用浪潮（下）", 11, True, LGREEN)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 40, "p29n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("四十年主线：算法每一次跃迁，都把「不可能的业务」变成「日常的应用」——智能体是最新一站", 11, True, C("7A5C00"))])

# ============ P30 双核三连接 ============
s, add = new_slide(prs, "本体模型 + 大模型：符号与联结的双核协同", "①人机协同连接 ②模型连接 ③内容连接——认知逻辑与经验逻辑统一", "总图集 30")
lc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 104, 340, 300, "p30lc"); solid(lc, C("EFF6FB"), C("B5D1EB"), 1.0)
lt = add(MSO_SHAPE.RECTANGLE, 56, 116, 308, 22, "p30lt"); solid(lt)
box(lt, [("本体模型", 15, True, BLUE_L)], PP_ALIGN.LEFT)
ls = add(MSO_SHAPE.RECTANGLE, 56, 140, 308, 18, "p30ls"); solid(ls)
box(ls, [("符号主义 · 表达业务本质", 10, False, GRAY)], PP_ALIGN.LEFT)
for k, it in enumerate(["市场洞察", "交易流程", "业务规则 · 事理逻辑"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, 168+k*74, 308, 62, f"li30_{k}")
    solid(b, WHITE, C("B5D1EB"), 0.75); box(b, [(it, 11.5, False, INK)])
rc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 620, 104, 340, 300, "p30rc"); solid(rc, C("F0F9EC"), C("CDDFC8"), 1.0)
rt = add(MSO_SHAPE.RECTANGLE, 636, 116, 308, 22, "p30rt"); solid(rt)
box(rt, [("大模型", 15, True, LGREEN)], PP_ALIGN.LEFT)
rs = add(MSO_SHAPE.RECTANGLE, 636, 140, 308, 18, "p30rs"); solid(rs)
box(rs, [("联结主义 · 智慧涌现", 10, False, GRAY)], PP_ALIGN.LEFT)
for k, it in enumerate(["神经网络 · Token 概率", "生成与泛化能力", "客户体验 · 市场洞察"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 636, 168+k*74, 308, 62, f"ri30_{k}")
    solid(b, WHITE, C("CDDFC8"), 0.75); box(b, [(it, 11.5, False, INK)])
BR = [("① 人机协同连接", "人类智能与机器智能的协同"),
      ("② 模型连接", "本体模型 + 大模型 = 事理逻辑 + Token"),
      ("③ 内容连接", "认知逻辑与经验逻辑的统一")]
for k, (a_, b_) in enumerate(BR):
    y = 128 + k*94
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 408, y, 184, 78, f"br30_{k}")
    solid(cc, WHITE, C("A8DFA0"), 1.2); box(cc, [(a_, 11, True, C("1E5E20")), (b_, 8.5, False, GRAY)])
    dou = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 386, y+30, 14, 18, f"dou_l{k}"); solid(dou, C("92D050"))
    dou2 = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 600, y+30, 14, 18, f"dou_r{k}"); solid(dou2, C("92D050"))
nb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 424, 920, 62, "p30n"); solid(nb, C("008B00"))
box(nb, [("人机协同多样智能体", 13, True, WHITE),
         ("市场洞察 · 交易流程 · 客户体验——本体给规则与可信，大模型给生成与泛化", 10.5, False, C("E8F6E3"))])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch3 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
