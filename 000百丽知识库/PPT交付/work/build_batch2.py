#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第二批 P11-P20（基于源页逻辑架构重建）
P11三栏数字化 / P12四层金字塔 / P13四层平台 / P14四栏同构 / P15轮辐+流程 /
P16双栏中缝 / P17三行递进 / P18五段流程 / P19四层架构 / P20双列对比表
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
OUT = "/workspace/000百丽知识库/PPT交付/work/A4-batch2.pptx"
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

# ============ P11 三栏数字化（源：对象/规则/过程三列+顶部挑战条+左竖标签） ============
s, add = new_slide(prs, "汇聚事实、贯穿事理：对象·规则·过程三线数字化", "从静态事实描述，转向业务因果与行动逻辑的动态建模", "总图集 11")
ch = add(MSO_SHAPE.RECTANGLE, 76, 96, 864, 30, "p11ch"); solid(ch, AMBER_T, AMBER, 0.5)
box(ch, [("转型挑战：从静态事实描述 → 对业务因果与行动逻辑的动态建模", 11.5, True, C("7A5C00"))])
vbar = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 138, 28, 306, "p11v"); solid(vbar, C("008B00"))
box(vbar, [(ch_, 10.5, True, WHITE) for ch_ in "汇聚事实"] + [(" ", 5, False, WHITE)] + [(ch_, 10.5, True, WHITE) for ch_ in "贯穿事理"])
D11 = [("对象数字化", "对象及属性、关系、约束、资源", ["客户 · 产品 · 合同", "主数据与关系网络", "描述「有什么」"], "D3F0CE"),
       ("规则数字化", "阈值、事件，描述规则变量", ["阈值触发 · 事件判定", "规则变量显式化", "描述「怎么判」"], "6AC464"),
       ("过程数字化", "项目主计划：步骤、路径", ["创建→审批→设计→生产", "步骤与路径可编排", "描述「怎么做」"], "008B00")]
for i, (name, sub, rows, hc) in enumerate(D11):
    x = 84 + i * 290
    tc = C("1E5E20") if i == 0 else WHITE
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 138, 276, 40, f"h11_{i}")
    solid(hd, C(hc)); box(hd, [(name, 14, True, tc)])
    cc = card(s, add, x, 186, 276, 258, f"c11_{i}", hc)
    tt = add(MSO_SHAPE.RECTANGLE, x+14, 198, 248, 34, f"t11_{i}"); solid(tt)
    box(tt, [(sub, 11, False, GRAY)])
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x+14, 240+k*64, 248, 56, f"r11_{i}_{k}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(r_, 11, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 456, 640, 38, "p11n"); solid(nb)
box(nb, [("三线贯通：对象给「有什么」，规则给「怎么判」，过程给「怎么做」——事实与事理在业务主线汇合", 10.5, True, C("1E5E20"))], PP_ALIGN.LEFT)
mon = add(MSO_SHAPE.ROUNDED_RECTANGLE, 696, 456, 244, 38, "p11mon"); solid(mon, AMBER_T, AMBER, 0.5)
box(mon, [("全过程监控 ｜ 步骤·路径·事件可追溯", 10.5, True, C("7A5C00"))])

# ============ P12 四层流水线（源：原料→精品数据→AI赋能→价值，带左层标） ============
s, add = new_slide(prs, "多源异构多模态数据：治理成「成品」赋能业务", "征信·工商·税务等多源输入，经标签治理与知识注入，输出体系化人群策略", "总图集 12")
def vlabel(y, h, name, key, hc, size=11):
    lb = add(MSO_SHAPE.RECTANGLE, 40, y, 64, h, name); solid(lb, C(hc))
    box(lb, [(ln_, size, True, WHITE) for ln_ in key])
    return lb
vlabel(96, 100, "p12L1", "数据原料", LADDER[4])
RAW = ["征信 · 工商 · 税务", "国结 · 信贷 · 行为标签", "文档 · 图片（非结构化）"]
for k, r_ in enumerate(RAW):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 116 + k*276, 96, 264, 100, f"raw{k}")
    solid(b, C("EFF9EC"), C("CDDFC8"), 0.5); box(b, [(r_, 11.5, False, INK), ("多源异构 · 多模态", 9, False, GRAY)])
down_arrow(s, add, 470, 200, 26, 16, "p12a1", C("A8DFA0"))
vlabel(220, 74, "p12L2", "精品数据", LADDER[3])
FINE = ["标签体系", "语义对齐", "质量校验", "事实汇聚", "口径统一"]
for k, r_ in enumerate(FINE):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 116 + k*166, 220, 152, 74, f"fine{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(r_, 11, False, INK)])
down_arrow(s, add, 470, 298, 26, 16, "p12a2", C("6AC464"))
vlabel(318, 74, "p12L3", "AI赋能", LADDER[2])
FUS = [("标签数据", "「原材料」治理成「半成品、成品」"), ("业务知识", "规则与经验注入"), ("零散知识", "萃取 · 结构化")]
for k, (a_, b_) in enumerate(FUS):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 116 + k*276, 318, 264, 74, f"fus{k}")
    solid(b, C("E8F6E3"), C("A8DFA0"), 0.75); box(b, [(a_, 12, True, LGREEN), (b_, 9.5, False, GRAY)])
down_arrow(s, add, 470, 396, 26, 16, "p12a3", C("00B900"))
lb4 = add(MSO_SHAPE.RECTANGLE, 40, 414, 64, 38, "p12L4"); solid(lb4, C(LADDER[4]))
box(lb4, [("价值输出", 9, True, WHITE)])
VAL = ["全局客户洞察", "体系化人群策略", "场景化客户分群", "全链路精准运营"]
for k, a_ in enumerate(VAL):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 116 + k*206, 414, 196, 38, f"val{k}")
    solid(b, C("008B00")); box(b, [(a_, 11, True, WHITE)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 458, 900, 36, "p12n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("事实与事理赋能 AI：从「原料」到「成品」再到「价值」——数据治理即价值流水线", 11, True, C("7A5C00"))])

# ============ P13 四层平台（源：3场景→数智平台→能力节点→数据底座） ============
s, add = new_slide(prs, "Data for BI & Service × Data for AI：数智平台整合", "业务本体 + 数据融合 + 存储计算，分层整合企业数据能力", "总图集 13")
TOP13 = [("Data for BI & Service", ["BI 报表", "批量查询", "交互式查询"]),
         ("Data for AI", ["辅助建模 & 质检", "辅助数据语义对齐", "精准业务理解"]),
         ("AI for Data", ["实时分析", "可解释性", "决策精准度"])]
for i, (t_, rows) in enumerate(TOP13):
    x = 40 + i*304
    c = card(s, add, x, 96, 284, 120, f"t13_{i}", LADDER[i*2])
    tt = add(MSO_SHAPE.RECTANGLE, x+14, 106, 256, 26, f"t13t_{i}"); solid(tt)
    box(tt, [(t_, 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.RECTANGLE, x+14, 138+k*24, 256, 20, f"t13r_{i}_{k}"); solid(rb)
        box(rb, [("· " + r_, 10, False, INK)], PP_ALIGN.LEFT)
for x_ in (182, 486, 790):
    down_arrow(s, add, x_, 220, 22, 14, f"d13_{x_}", C("A8DFA0"))
plat = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 238, 900, 44, "p13plat"); solid(plat, C("00B900"))
box(plat, [("数智平台整合 ｜ 统一入口 · 统一语义 · 统一服务", 14, True, WHITE)])
down_arrow(s, add, 470, 286, 26, 14, "p13a2", C("6AC464"))
CAP = ["业务本体", "数据融合", "存储", "AI 数据治理平台"]
for k, cp in enumerate(CAP):
    x = 40 + k*228
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 304, 216, 60, f"cap{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(cp, 11.5, True, C("1E5E20"))])
down_arrow(s, add, 470, 368, 26, 14, "p13a3", C("008B00"))
base = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 386, 900, 54, "p13base"); grad(base)
tt = add(MSO_SHAPE.RECTANGLE, 60, 394, 860, 20, "p13bt"); solid(tt)
box(tt, [("面向 AI 的数据底座", 13, True, LGREEN)])
bb = add(MSO_SHAPE.RECTANGLE, 60, 416, 860, 18, "p13bb"); solid(bb)
box(bb, [("鲲鹏 + 昇腾 · 数据连接 · 本体模型 · 赋能 AI 自主理解与执行", 10.5, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 36, "p13n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("整合逻辑：三类场景共享一套平台能力——用业务本体统一语义，用数据底座统一供给", 11, True, C("7A5C00"))])

# ============ P14 四栏同构问题（源：①-④胶囊标题+示意区+要点框） ============
s, add = new_slide(prs, "知识赋能 AI 的四大挑战", "从知识分散到治理风险——逐项拆解智能时代知识难题", "总图集 14")
CH14 = [("① 知识分散", "AI 难获取", ["知识散落在系统与人员", "AI 缺少统一获取入口"], "A8DFA0"),
        ("② 缺乏语义标准", "AI 认知混淆", ["同一概念多种表达", "AI 理解产生歧义"], "00B900"),
        ("③ 缺少事理连接", "AI 推理无依据", ["事实与规则彼此割裂", "推理链条无法建立"], "008B00"),
        ("④ 安全隐私风险", "治理能力不足", ["行内行外边界模糊", "安全·隐私·风险承压"], "1E5E20")]
for i, (t_, sub, rows, hc) in enumerate(CH14):
    x = 40 + i*228
    light = (i == 0)
    tc = C("1E5E20") if light else WHITE
    sc = C("3E6B35") if light else C("E8F6E3")
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 216, 44, f"h14_{i}")
    solid(hd, C(hc)); box(hd, [(t_, 12, True, tc), (sub, 9, False, sc)])
    cc = card(s, add, x, 148, 216, 240, f"c14_{i}", hc)
    gx, gy = x+58, 166
    if i == 0:
        for ddx, ddy in [(0,0),(52,6),(26,44),(70,40)]:
            d = add(MSO_SHAPE.OVAL, gx+ddx, gy+ddy, 16, 16, f"g14_{i}_{ddx}_{ddy}"); solid(d, WHITE, C("A8DFA0"), 1.0)
    elif i == 1:
        tr = add(MSO_SHAPE.ISOSCELES_TRIANGLE, gx+18, gy+6, 40, 46, f"g14_{i}_tr"); solid(tr, WHITE, C("A8DFA0"), 1.0)
        for ddx in (0, 40):
            d = add(MSO_SHAPE.OVAL, gx+ddx, gy+50, 18, 12, f"g14_{i}_{ddx}"); solid(d, WHITE, C("A8DFA0"), 1.0)
    elif i == 2:
        l1 = add(MSO_SHAPE.OVAL, gx-6, gy+18, 22, 22, f"g14_{i}_a"); solid(l1, WHITE, C("A8DFA0"), 1.0)
        l2 = add(MSO_SHAPE.OVAL, gx+62, gy+18, 22, 22, f"g14_{i}_b"); solid(l2, WHITE, C("A8DFA0"), 1.0)
        brk = add(MSO_SHAPE.RECTANGLE, gx+22, gy+27, 32, 4, f"g14_{i}_x"); solid(brk, C("FFB200"))
        xx = add(MSO_SHAPE.RECTANGLE, gx+34, gy+22, 4, 14, f"g14_{i}_x2"); solid(xx, C("FFB200"))
    else:
        sh_ = add(MSO_SHAPE.PENTAGON, gx+14, gy+2, 44, 40, f"g14_{i}_sh"); solid(sh_, WHITE, C("A8DFA0"), 1.0)
        ck = add(MSO_SHAPE.RECTANGLE, gx+28, gy+16, 16, 12, f"g14_{i}_ck"); solid(ck, C("FFB200"))
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x+14, 268+k*56, 188, 48, f"r14_{i}_{k}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(r_, 10.5, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 420, 900, 44, "p14n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("四个挑战同源：知识没有被结构化、语义化、连接化——治理重塑必须同时回应安全与隐私", 11.5, True, C("7A5C00"))])

# ============ P15 轮辐+流程双区（源：左AI轮辐+右纵向流程+双向协同） ============
s, add = new_slide(prs, "业务 × AI 双向协同进化机制", "基于多轮对话：AI 生成方案，业务审核执行，彼此吸收优化", "总图集 15")
cx, cy = 235, 290
ring = add(MSO_SHAPE.OVAL, cx-118, cy-70, 236, 140, "p15ring"); solid(ring, None, C("D3F0CE"), 1.2)
SPO = [("提出业务请求", -90), ("AI 识别意图 · 语义统一", -18), ("AI 生成方案", 54), ("协同决策 · 优化调整", 126), ("业务吸收建议 · 提升能力", 198)]
for i, (t_, angdeg) in enumerate(SPO):
    ang = math.radians(angdeg)
    nx, ny = cx + 118*math.cos(ang), cy + 70*math.sin(ang)
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, nx-75, ny-26, 150, 52, f"spo{i}")
    solid(b, WHITE, C("A8DFA0"), 1.0)
    box(b, [(t_, 10, True, C("1E5E20"))])
hub = add(MSO_SHAPE.OVAL, cx-52, cy-52, 104, 104, "p15hub"); solid(hub, C("00B900"))
box(hub, [("AI", 20, True, WHITE), ("认知中枢", 9.5, False, C("E8F6E3"))])
dou = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 370, 140, 56, 20, "p15dou"); solid(dou, C("92D050"))
lp = add(MSO_SHAPE.RECTANGLE, 470, 96, 470, 22, "p15lt"); solid(lp)
box(lp, [("业务流程侧（人）", 12, True, BLUE_L)], PP_ALIGN.LEFT)
FLOW = ["提出业务请求", "AI 识别意图 · 语义统一", "AI 生成方案", "业务审核并落地执行", "协同决策 · 优化调整"]
for k, f_ in enumerate(FLOW):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 470, 124+k*66, 470, 52, f"f15_{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(f_, 11.5, False, INK)])
    if k < 4: down_arrow(s, add, 697, 176+k*66, 16, 12, f"fa15_{k}", C("A8DFA0"))
ev = add(MSO_SHAPE.ROUNDED_RECTANGLE, 470, 454, 470, 38, "p15ev"); solid(ev, C("008B00"))
box(ev, [("进化机制：AI 学习反馈优化模型 ⇄ 业务吸收建议提升能力", 10.5, True, WHITE)])
nb = add(MSO_SHAPE.RECTANGLE, 48, 454, 366, 38, "p15n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("双向进化：人给 AI 反馈，AI 给人建议", 10.5, True, C("7A5C00"))])

# ============ P16 双栏中缝（源：左现状IT栈+右智能体系+中垂直连接条） ============
s, add = new_slide(prs, "嵌入而非侵入：AI 对接真实业务", "AI 作为认知中枢嵌入企业现有业务与 IT 系统，生长出智能化体系", "总图集 16")
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 380, 48, "p16lh"); solid(lh, BLUE_D)
box(lh, [("企业现有业务和 IT 系统", 13, True, WHITE)])
LT = [("业务系统", "流程 · 单据 · 规则"), ("数据库和数据湖", "业务数字化的数据"), ("文档与知识", "真实业务记录（PDF 等）")]
for k, (a_, b_) in enumerate(LT):
    y = 156 + k*100
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 380, 86, f"l16_{k}")
    solid(cc, C("F1F5F8"), C("B5D1EB"), 0.75); box(cc, [(a_, 12.5, True, BLUE_L), (b_, 10, False, GRAY)])
mid = add(MSO_SHAPE.ROUNDED_RECTANGLE, 438, 96, 104, 346, "p16mid"); grad(mid)
mt = add(MSO_SHAPE.RECTANGLE, 446, 104, 88, 44, "p16mt"); solid(mt)
box(mt, [("AI", 15, True, LGREEN), ("认知中枢", 9.5, False, GRAY)])
for k, m_ in enumerate(["嵌入", "而非", "侵入", "对接", "真实", "业务"]):
    mb = add(MSO_SHAPE.RECTANGLE, 448, 158+k*30, 84, 26, f"m16_{k}"); solid(mb, None)
    box(mb, [(m_, 10.5, True, C("1E5E20"))])
ra1 = right_arrow(s, add, 448, 356, 84, 15, "p16ra1", C("92D050"))
la1 = add(MSO_SHAPE.LEFT_ARROW, 448, 380, 84, 15, "p16la1"); solid(la1, C("92D050"))
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 560, 96, 380, 48, "p16rh"); solid(rh, C("006D00"))
box(rh, [("企业智能化体系", 13, True, WHITE)])
RT = [("AI 智能应用", "感知 · 规划 · 执行"), ("数据快速连接", "AI 的数据快速连接"), ("业务 + 数据应用", "双轮驱动的应用形态")]
for k, (a_, b_) in enumerate(RT):
    y = 156 + k*100
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 560, y, 380, 86, f"r16_{k}")
    solid(cc, C("F0F9EC"), C("CDDFC8"), 0.75); box(cc, [(a_, 12.5, True, LGREEN), (b_, 10, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 38, "p16n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("对接原则：不推翻现有系统——AI 嵌入业务链路，把存量数据与知识变成智能的燃料", 11.5, True, C("7A5C00"))])

# ============ P17 三行递进（源：事实Data/事理Logic/行动Action+行间箭头） ============
s, add = new_slide(prs, "事实 → 事理 → 行动：业务知识的三级表达", "what exists → what happens → what could be，支撑决策与行动", "总图集 17")
TRI = [("事实", "Data", "what exists", ["业务基本要素", "定义实体和关系", "真实对象及分层约束"], "A8DFA0", C("1E5E20")),
       ("事理", "Logic", "what happens", ["建模行为和状态变化", "事理逻辑与控制规则", "多步骤假设推理和规划"], "00B900", WHITE),
       ("行动", "Action", "what could be", ["执行与反馈", "支持决策和行动", "从认知走向改变"], "008B00", WHITE)]
for i, (zh, en, ww, rows, hc, tc) in enumerate(TRI):
    y = 96 + i*118
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 120, 102, f"lb17_{i}"); solid(lb, C(hc))
    box(lb, [(zh, 16, True, tc), (en, 10.5, False, tc), (ww, 8.5, False, tc)])
    cc = card(s, add, 172, y, 768, 102, f"c17_{i}", hc)
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 188 + k*252, y+22, 240, 58, f"r17_{i}_{k}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(r_, 11, False, INK)])
    if i < 2:
        va = add(MSO_SHAPE.DOWN_ARROW, 86, y+103, 28, 14, f"v17_{i}"); solid(va, C("A8DFA0"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 38, "p17n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("三级递进：事实定义「存在什么」，事理定义「如何运转」，行动定义「可以怎样」——知识因此可计算", 11.5, True, C("7A5C00"))])

# ============ P18 五段流程+反馈回路（源：输入→汇聚→提取→存储→应用+顶部反馈） ============
s, add = new_slide(prs, "多模态知识汇聚：增强 AI 应用的全流程", "从农户经验到无人机数据——知识提取、存储复用、反馈优化闭环", "总图集 18")
fb = add(MSO_SHAPE.RECTANGLE, 40, 92, 900, 26, "p18fb"); solid(fb, C("FFF0CC"), AMBER, 0.5)
box(fb, [("反馈与优化：应用效果回流知识库，持续增强（金融 · 农户场景实证）", 10.5, True, C("7A5C00"))])
ST18 = [("① 数据源", ["农户经验（多模态）", "土壤墒情等外部数据", "无人机 · 遥感影像"], "D3F0CE", C("1E5E20")),
        ("② 知识汇聚", ["多模态汇聚", "结构化与非结构化", "统一知识池"], "A8DFA0", C("1E5E20")),
        ("③ 知识提取", ["知识提取", "语义对齐", "形成知识模型"], "6AC464", C("1E5E20")),
        ("④ 存储复用", ["整合存储", "知识库沉淀", "可检索可复用"], "00B900", WHITE),
        ("⑤ 增强 AI 应用", ["业务感知 Agent", "知识模型增强 AI", "防治效果验证"], "008B00", WHITE)]
for i, (t_, rows, hc, tc) in enumerate(ST18):
    x = 40 + i*176
    hd = add(MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, x, 132, 172, 40, f"h18_{i}")
    solid(hd, C(hc)); box(hd, [(t_, 10.5, True, tc)])
    cc = card(s, add, x, 180, 164, 200, f"c18_{i}", hc)
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.RECTANGLE, x+10, 192+k*62, 144, 54, f"r18_{i}_{k}"); solid(rb)
        box(rb, [(r_, 9.5, False, INK)])
lo = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 396, 900, 44, "p18lo"); solid(lo, C("E8F6E3"), C("A8DFA0"), 0.75)
tt = add(MSO_SHAPE.RECTANGLE, 56, 402, 868, 18, "p18lt"); solid(tt)
box(tt, [("闭环要义", 11, True, LGREEN)], PP_ALIGN.LEFT)
bb = add(MSO_SHAPE.RECTANGLE, 56, 422, 868, 14, "p18lb"); solid(bb)
box(bb, [("数据源 → 汇聚 → 提取 → 存储 → 应用，再由应用反馈优化知识——知识资产越用越厚", 10, False, GRAY)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 38, "p18n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("多模态价值：把老师傅的经验和无人机的数据放进同一条知识流水线", 11, True, C("7A5C00"))])

# ============ P19 四层架构（源：左层名索引+四层堆叠+顶部角色胶囊带） ============
s, add = new_slide(prs, "AI Agent 分层能力架构：从连接到价值呈现", "基础连接 → 本体业务模型 → AI Agent 应用 → 价值呈现，四层递进", "总图集 19")
ROLE = ["多模态 Multimodal", "开源 OpenSource", "商用 Commercial", "自动化 Operators", "开发者 Developers", "产品 Product&SDK"]
for k, r_ in enumerate(ROLE):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40 + k*151, 92, 143, 24, f"role19_{k}")
    solid(b, C("F1F5F8"), C("B5D1EB"), 0.75); box(b, [(r_, 8.5, True, BLUE_D)])
LAY19 = [("价值呈现层", ["全局看板", "业务洞察", "决策支持"], "008B00", WHITE),
         ("AI Agent 应用层", ["自动化执行", "多模态交互", "商用与开源生态"], "00B900", WHITE),
         ("本体业务模型层", ["本体模型", "业务语义", "规则与事理"], "6AC464", WHITE),
         ("基础连接层", ["数据连接", "系统集成", "鲲鹏 + 昇腾算力"], "A8DFA0", C("1E5E20"))]
for i, (name, rows, hc, tc) in enumerate(LAY19):
    y = 126 + i*84
    lb = add(MSO_SHAPE.RECTANGLE, 40, y, 96, 72, f"lb19_{i}"); solid(lb, C(hc))
    box(lb, [(name, 9.5, True, tc)])
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 148, y, 792, 72, f"c19_{i}")
    solid(cc, C("F0F9EC"), C("CDDFC8"), 0.6)
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 162 + k*260, y+16, 248, 40, f"r19_{i}_{k}")
        solid(rb, WHITE, C(hc), 0.9); box(rb, [(r_, 10.5, False, INK)])
    if i < 3: down_arrow(s, add, 82, y+73, 12, 10, f"d19_{i}", C("A8DFA0"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 468, 900, 26, "p19n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("架构逻辑：连接供数据，本体供语义，应用供执行，呈现供价值——四层各就其位", 10.5, True, C("7A5C00"))])

# ============ P20 双列对比表（源：4行维度+中缝箭头+底部结论） ============
s, add = new_slide(prs, "传统数据治理 vs 基于本体的 AI 数据治理", "从支撑人的分析决策，到赋能 AI 自主理解、决策与执行", "总图集 20")
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 396, 42, "p20lh"); solid(lh, BLUE_D)
box(lh, [("传统数据治理", 14, True, WHITE)])
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 544, 96, 396, 42, "p20rh"); solid(rh, C("008B00"))
box(rh, [("基于本体的 AI 数据治理", 14, True, WHITE)])
D20 = [("治理内容", "数据资源（表、字段、指标）", "业务认知（对象、关系、规则、行动、权限）"),
       ("核心目标", "支撑人的分析决策", "赋能 AI 自主理解、决策与执行"),
       ("数据架构", "ETL 流水线、数据湖仓", "数据连接 · 本体模型 · 快速供给"),
       ("数据服务", "报表、指标、取数", "业务 + 数据应用对接，业务「取用」")]
for k, (dim, lv, rv) in enumerate(D20):
    y = 152 + k*76
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 120, 64, f"d20_{k}")
    solid(d, C("F1F5F8"), None); box(d, [(dim, 12, True, BLUE_L)])
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 172, y, 264, 64, f"l20_{k}")
    solid(lb, C("EFF6FB"), C("B5D1EB"), 0.5); box(lb, [(lv, 11, False, INK)])
    ar = right_arrow(s, add, 444, y+22, 92, 20, f"ar20_{k}", C("92D050"))
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 544, y, 396, 64, f"r20_{k}")
    solid(rb, C("EFF9EC"), C("CDDFC8"), 0.5); box(rb, [(rv, 11, True, C("1E5E20"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 462, 900, 32, "p20n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("升级本质：治理对象从「数据资源」升维到「业务认知」——同一套本体，人用于决策，AI 用于执行", 11.5, True, C("7A5C00"))])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch2 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
