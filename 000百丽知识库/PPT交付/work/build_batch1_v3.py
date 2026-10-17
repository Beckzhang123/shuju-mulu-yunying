#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第一批 P1-P10（基于源页逻辑架构重建，非换色）
每页图式忠实源页：P1能力递进+双例 / P2三阶段演进 / P3沙盘循环 / P4双栏对比 /
P5事实事理关系 / P6三层+三问 / P7四需求 / P8治理对比 / P9四维对比 / P10三段汇聚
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
OUT = "/workspace/000百丽知识库/PPT交付/work/A3-batch1v3.pptx"
C = lambda h: RGBColor(int(h[0:2],16), int(h[2:4],16), int(h[4:6],16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER, AMBER_T = C("008B00"), C("00B900"), C("FFB200"), C("FFF0CC")
BLUE_D, BLUE_L = C("235C91"), C("2A669B")
PALE = C("E8F6E3")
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
    sp = slide.shapes
    def add(st, x, y, w, h, name):
        sh = sp.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h)); sh.name = name; sh.shadow.inherit = False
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

def arrow(add, x1, y1, x2, y2, name, color="6AC464", lw=1.6):
    cn = None
    return None

def down_arrow(sp, add, x, y, w, h, name, color=C("6AC464")):
    a = add(MSO_SHAPE.DOWN_ARROW, x, y, w, h, name); solid(a, color); return a

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst): prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)

# ============ P1 思维过程（源架构：左能力递进链+右双例卡） ============
s, add = new_slide(prs, "大模型思维过程：在回答之前思考", "千亿参数大模型的能力递进——从感知到自主决策，目标由人类设定", "总图集 01")
chain = [("千亿参数大模型", LADDER[4], WHITE), ("文本 / 视频感知", LADDER[3], WHITE),
         ("自主理解", LADDER[2], WHITE), ("自主决策", LADDER[1], C("1E5E20")), ("人类设定目标", LADDER[0], C("1E5E20"))]
for i, (t_, hc, tc) in enumerate(chain):
    y = 100 + i * 74
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 250, 44, f"c1_{i}")
    solid(b, C(hc)); box(b, [(t_, 13.5, True, tc)])
    if i < 4: down_arrow(s, add, 152, y + 45, 26, 26, f"a1_{i}")
for i, (t_, rows) in enumerate([("思维过程 1 · 视频输入", ["输入一段视频，模型先识别内容", "再思考推理，输出理解结论"]),
                                 ("思维过程 2 · 文本问题", ["输入文本问题", "「在回答之前思考」逐步推理后给出答案"])]):
    x = 330 + i * 300
    c = card(s, add, x, 100, 286, 180, f"ex{i}")
    tt = add(MSO_SHAPE.RECTANGLE, x+16, 112, 254, 24, f"ext{i}"); solid(tt)
    box(tt, [(t_, 13, True, LGREEN)], PP_ALIGN.LEFT)
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x+16, 148+k*52, 254, 44, f"exr{i}_{k}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(r_, 11, False, INK)])
# 右下：思维链三步横带（层次：输入例→过程步→结论）
tk = add(MSO_SHAPE.RECTANGLE, 330, 296, 586, 20, "p1_tk"); solid(tk)
box(tk, [("思维链三步（先思考，再回答）", 12, True, LGREEN)], PP_ALIGN.LEFT)
STEPS1 = [("① 先识别", "感知输入内容", LADDER[0]), ("② 再推理", "逐步思考关联", LADDER[2]), ("③ 后回答", "输出可信结论", LADDER[4])]
for k, (t_, d_, hc) in enumerate(STEPS1):
    x = 330 + k * 198
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 322, 182, 66, f"tk{k}")
    solid(b, C(hc), None)
    box(b, [(t_, 13, True, WHITE if k == 2 else C("1E5E20")), (d_, 9.5, False, WHITE if k == 2 else GRAY)])
    if k < 2:
        ar = add(MSO_SHAPE.RIGHT_ARROW, x + 184, 345, 12, 14, f"tka{k}"); solid(ar, C("92D050"))
note = add(MSO_SHAPE.ROUNDED_RECTANGLE, 330, 400, 586, 72, "p1_note")
solid(note, AMBER_T, AMBER, 0.5)
box(note, [("人类设定目标 → 大模型自主理解与决策", 12, True, C("7A5C00")),
           ("思维链让「先思考再回答」成为可编排、可信赖的过程", 10.5, False, GRAY)])

# ============ P2 三阶段演进（源架构：三列对比+演进） ============
s, add = new_slide(prs, "从信息化到智能化：协作方式的三级演进", "人定规范 IT 支撑 → 数据积累驱动分析 → AI 自主规划与进化", "总图集 02")
EV = [("信息化", "人 + IT 应用", ["预设规则", "人定规范，IT 工具支撑", "执行人 · 标准化流程"], LADDER[0], C("1E5E20")),
      ("数字化", "数据分析师 + 工具", ["数据积累", "数据积累带来新的分析工具", "IT 工程师 · 数据驱动"], LADDER[2], WHITE),
      ("智能化", "人 + AI Agent", ["AI 自主规划行动", "机器学习持续进化", "业务数字模型注入 AI"], LADDER[4], WHITE)]
for i, (name, collab, rows, hc, tc) in enumerate(EV):
    x = 40 + i * 300
    hd = add(MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, x, 100, 290, 46, f"ev{i}")
    solid(hd, C(hc))
    lb = add(MSO_SHAPE.RECTANGLE, x + 18, 107, 250, 32, f"evl{i}"); solid(lb)
    box(lb, [(name, 15, True, tc)])
    c = card(s, add, x, 158, 280, 240, f"evc{i}", LADDER[i] if i else "A8DFA0")
    tt = add(MSO_SHAPE.RECTANGLE, x+16, 170, 248, 26, f"evt{i}"); solid(tt)
    box(tt, [(collab, 13, True, LGREEN)])
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x+16, 206+k*60, 248, 52, f"evr{i}_{k}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(r_, 11, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 418, 880, 34, "p2n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("演进主线：规则的执行者 → 数据的分析者 → 业务认知的智能代理——数字模型成为新的「员工」", 11.5, True, C("7A5C00"))])

# ============ P3 沙盘循环（源架构：环形循环+外四角色） ============
s, add = new_slide(prs, "业务沙盘：战略意图驱动的配置-择优-复盘循环", "以模型沙盘推演业务方案，择优执行并复盘迭代，持续对准战略", "总图集 03")
import math
# 循环图形化：CIRCULAR_ARROW 大环（逆时针循环语义）
ringar = add(MSO_SHAPE.CIRCULAR_ARROW, 300, 140, 340, 250, "ringar")
solid(ringar, C("B8E6B0"), C("6AC464"), 1.2)
hub = add(MSO_SHAPE.OVAL, 385, 205, 170, 120, "hub3"); solid(hub, C("00B900"))
box(hub, [("业务沙盘", 14, True, WHITE), ("推演·择优", 10, False, WHITE)])
# 五节点沿环外缘分布（半径加大避开环与彼此）
cyc = [("战略意图", "多打粮食·增土壤肥力"), ("配置模型", "沙盘参数化"), ("择优模型", "推演优选"),
       ("形成业务结果", "执行落地"), ("复盘迭代", "反哺战略")]
POS3 = [(430, 90), (690, 165), (660, 336), (180, 336), (150, 165)]
for i, ((t_, d_), (nx, ny)) in enumerate(zip(cyc, POS3)):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, nx, ny, 150, 58, f"cy{i}")
    solid(b, C(LADDER[i % 5]), None)
    box(b, [(t_, 12.5, True, WHITE if i in (0, 2, 4) else C("1E5E20")), (d_, 8.5, False, WHITE if i in (0,2,4) else C("1E5E20"))])
for i, (t_, d_) in enumerate([("聚焦战略", "意图先行"), ("对准业务", "贴近实战"), ("看清业务", "全貌透明"), ("合理使用资源", "全貌调度")]):
    x, y = [(60,100),(700,100),(60,400),(700,400)][i]
    c = card(s, add, x, y, 200, 60, f"role{i}", "A8DFA0")
    box(c, [(t_, 12, True, LGREEN), (d_, 9, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 60, 470, 840, 26, "p3n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("闭环要义：配置模型沙盘化 → 择优模型可比较 → 复盘迭代可沉淀——让战略在循环中逼近最优", 11, True, C("7A5C00"))])

# ============ P4 传统vs智能数据（源架构：双栏对比——按已验收V3配方） ============
s, add = new_slide(prs, "传统数据与智能时代数据：管理对象的根本迁移", "从记录静态事实的「结果记录」，到承载业务本质的「智能体燃料」", "总图集 04")
lp = add(MSO_SHAPE.ROUNDED_RECTANGLE, 30, 96, 445, 380, "trad"); grad(lp)
rp = add(MSO_SHAPE.ROUNDED_RECTANGLE, 490, 96, 445, 380, "intel"); grad(rp)
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 30, 96, 445, 48, "trh"); solid(lh, BLUE_D)
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 490, 96, 445, 48, "inh"); solid(rh, C("006D00"))
box(lh, [("传统数据 ｜ 业务静态事实的结构化记录与贯通", 12.5, True, WHITE)])
box(rh, [("智能时代数据 ｜ 驱动智能体持续进化的「燃料」", 12.5, True, WHITE)])
for side, (x0, lab_c, head) in enumerate([(44, BLUE_L, "管理对象 / 业务事实"), (504, LGREEN, "管理对象 / 事实背后的业务本质")]):
    t = add(MSO_SHAPE.RECTANGLE, x0, 156, 410, 20, f"mo{side}"); solid(t)
    box(t, [(head, 12, True, lab_c)], PP_ALIGN.LEFT)
    d = add(MSO_SHAPE.RECTANGLE, x0, 180, 410, 44, f"mo_d{side}"); solid(d)
    box(d, [("可量化、可结构化的事实记录——业务活动的结果记录" if side==0 else "因果关系、业务规则、决策逻辑、经验规律", 13.5, False, INK)], PP_ALIGN.LEFT)
L4 = [("交易记录","订单·流水·出入库"),("客户信息","档案·标签·联系方式"),("库存数据","在库·在途·周转"),("系统日志","操作·接口·异常")]
for i, (n_, note_) in enumerate(L4):
    x, y = 44+i*108, 236
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 100, 64, f"t4_{i}")
    solid(cc, WHITE, C("B5D1EB"), 0.75); box(cc, [(n_, 11, True, BLUE_L), (note_, 7.5, False, GRAY)])
R3 = [("流程设计管理逻辑","为什么要审批？"),("业务决策逻辑","流失深层原因？"),("知识复用逻辑","成功因素复用？")]
for i, (n_, q_) in enumerate(R3):
    x, y = 504+i*140, 236
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 132, 64, f"r3_{i}")
    solid(cc, WHITE, C("CDDFC8"), 0.75); box(cc, [(n_, 10.5, True, LGREEN), (q_, 8, False, GRAY)])
for side, (x0, lab_c, goal, objs, tc) in enumerate([(44, BLUE_L, "核心目标 / 保障数据质量", ["准确性","完整性","一致性","安全性"], BLUE_L),
                                                      (504, LGREEN, "核心目标 / 形成数字模型", ["数据→信息","→知识","→智慧","价值跃升"], LGREEN)]):
    t = add(MSO_SHAPE.RECTANGLE, x0, 316, 410, 20, f"cg{side}"); solid(t)
    box(t, [(goal, 12, True, lab_c)], PP_ALIGN.LEFT)
    for k, o_ in enumerate(objs):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x0+k*104, 344, 96, 30, f"q4_{side}_{k}")
        solid(b, C("E3EEF7") if side==0 else C("DDEDD5"), None); box(b, [(o_, 11.5, False, tc)])
ir = add(MSO_SHAPE.ROUNDED_RECTANGLE, 44, 396, 410, 44, "itr"); solid(ir, BLUE_D)
box(ir, [("支撑业务流程的 IT 化运行", 15, True, WHITE)])
mb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 504, 396, 410, 44, "mbd"); solid(mb, C("006E00"))
box(mb, [("可计算·可迭代·可复用的数字模型", 13, True, WHITE)])

# ============ P5 事实×事理赋能（源架构：中心关系+案例） ============
s, add = new_slide(prs, "事实 × 事理：让知识像数据一样可计算", "业务事实与业务事理结合，触发 AI Agent 的理解、匹配与行动", "总图集 05")
facts = add(MSO_SHAPE.ROUNDED_RECTANGLE, 50, 110, 260, 130, "facts"); grad(facts)
fbar = add(MSO_SHAPE.RECTANGLE, 50, 110, 4, 130, "facts_bar"); solid(fbar, C("2A669B"))
box(facts, [("业务事实", 15, True, C("2A669B")), ("客户 · 需求 · 产品 · 标签", 11, False, GRAY), ("（数据记录）", 9.5, False, GRAY)])
logic = add(MSO_SHAPE.ROUNDED_RECTANGLE, 50, 270, 260, 130, "logic"); grad(logic)
lbar = add(MSO_SHAPE.RECTANGLE, 50, 270, 4, 130, "logic_bar"); solid(lbar, C("008B00"))
box(logic, [("业务事理", 15, True, LGREEN), ("触发 · 匹配 · 挖掘 · 制定战略", 11, False, GRAY), ("（规则与经验）", 9.5, False, GRAY)])
hub = add(MSO_SHAPE.OVAL, 380, 170, 200, 170, "hub"); solid(hub, C("00B900"))
box(hub, [("AI Agent", 17, True, WHITE), ("理解事实 · 应用事理", 10.5, False, WHITE)])
for y1 in (175, 335):
    ar = add(MSO_SHAPE.RIGHT_ARROW, 316, y1-14, 58, 28, f"ar{y1}"); solid(ar, C("92D050"))
# 中心 → 案例输出连线（AI Agent 生成方案的输出关系）
outl = s.shapes.add_connector(MO_SHAPE_CONNECTOR := __import__("pptx").enum.shapes.MSO_CONNECTOR.STRAIGHT, Pt(580), Pt(255), Pt(620), Pt(255))
outl.name = "hub_to_case"; outl.line.color.rgb = C("6AC464"); outl.line.width = Pt(1.6)
case = card(s, add, 620, 110, 300, 290, "case")
tt = add(MSO_SHAPE.RECTANGLE, 636, 122, 268, 24, "caset"); solid(tt)
box(tt, [("示例：客户需求匹配", 13, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["客户提出需求（事实）", "事理：风险偏好→产品规则", "匹配：产品 R2 固收", "AI Agent 输出建议方案"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 636, 156+k*56, 268, 46, f"caser{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(r_, 11, False, INK)], PP_ALIGN.LEFT)
    if k < 3: down_arrow(s, add, 758, 202+k*56, 14, 10, f"cda{k}", C("A8DFA0"))
nb = add(MSO_SHAPE.RECTANGLE, 50, 420, 870, 32, "p5n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("「让知识像数据一样可计算」——事实供给数据，事理供给规则，AI Agent 完成理解到行动的闭环", 12, True, C("7A5C00"))])

# ============ P6 大模型三层能力+挑战（源架构：左三层带+右三问） ============
s, add = new_slide(prs, "AI 三层技术栈与知识赋能挑战", "应用—模型—算力三层架构成熟，知识赋能质量成为竞争关键", "总图集 06")
LAYERS = [("应用层", ["智能客服","智能风控","辅助研发","AI Agent"], LADDER[0]),
          ("模型层", ["通用大模型","垂直大模型"], LADDER[2]),
          ("算力层", ["AI 芯片","AI 算法框架","算力虚拟化"], LADDER[4])]
# 自底向上支撑语义（右侧竖向支撑带）
sup = add(MSO_SHAPE.UP_ARROW, 610, 130, 16, 300, "support_arrow"); solid(sup, C("A8DFA0"))
supl = add(MSO_SHAPE.RECTANGLE, 560, 420, 120, 16, "support_lab"); solid(supl)
box(supl, [("自底向上支撑", 9.5, False, GRAY)])
for i, (name, items, hc) in enumerate(LAYERS):
    y = 104 + i * 118
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 96, 100, f"ly{i}")
    solid(lb, C(hc), None); box(lb, [(name, 13.5, True, WHITE if i == 2 else C("1E5E20"))])
    for k, it in enumerate(items):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 150 + k * 112, y + 10, 104, 34, f"ly{i}_{k}")
        solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(it, 10, False, INK)])

    if i < 2: down_arrow(s, add, 82, y + 101, 14, 15, f"lya{i}")
qs = [("大模型不理解复杂任务？", "语义粒度不足，缺乏业务上下文"),
      ("解题深度和精度不够？", "缺少事理约束，推理无依据"),
      ("如何提升知识赋能 AI 质量？", "竞争关键：企业私域知识结构化")]
for k, (q_, a_) in enumerate(qs):
    c = card(s, add, 640, 104 + k * 110, 290, 96, f"q{k}", "FFB200")
    tt = add(MSO_SHAPE.RECTANGLE, 656, 114 + k * 110, 258, 26, f"qt{k}"); solid(tt)
    box(tt, [(q_, 12, True, C("7A5C00"))], PP_ALIGN.LEFT)
    dd = add(MSO_SHAPE.RECTANGLE, 656, 144 + k * 110, 258, 44, f"qd{k}"); solid(dd)
    box(dd, [(a_, 10.5, False, GRAY)], PP_ALIGN.LEFT)

# ============ P7 四大需求（源架构：2×2需求+结论带） ============
s, add = new_slide(prs, "智能时代的四大数据需求", "从私域资产赋能到可信决策——企业级 AI 的四项刚需", "总图集 07")
NEEDS = [("① 需求 1 · 赋能大模型掌握企业私域资产", ["「基础大模型 + 企业私域资产」松耦合架构", "外挂企业知识适配，基础大模型快速迭代"]),
         ("② 需求 2 · 破除知识壁垒，消除数据孤岛", ["企业知识模型化，构建统一语义标准", "依托私域数据和知识动态校准 AI"]),
         ("③ 需求 3 · 让 AI Agent 遵循企业逻辑", ["通过事理建模让 Agent 按业务逻辑", "完成感知、规划与执行"]),
         ("④ 需求 4 · 降低模型幻觉，提升决策可信", ["以企业流程与决策「事理」为支撑", "输出匹配企业需求与业务语境"])]
for i, (t_, rows) in enumerate(NEEDS):
    x, y = 40 + (i % 2) * 456, 104 + (i // 2) * 150
    c = card(s, add, x, y, 436, 138, f"nd{i}")
    tt = add(MSO_SHAPE.RECTANGLE, x+16, y+10, 404, 26, f"ndt{i}"); solid(tt)
    box(tt, [(t_, 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.RECTANGLE, x+16, y+42+k*40, 404, 36, f"ndr{i}_{k}"); solid(rb)
        box(rb, [(r_, 11, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 420, 880, 44, "p7n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("四项需求的共同答案：可信、可控、可用于关键决策的企业级智能——事理建模是基石", 12.5, True, C("7A5C00"))])

# ============ P8 传统vs智能治理（源架构：双栏三行对比） ============
s, add = new_slide(prs, "传统数据治理 → 智能时代数据治理", "从零散功能叠加到业务认知的结构化建模", "总图集 08")
PAIRS = [("零散功能叠加", "业务认知的结构化建模"), ("工具支撑", "协同伙伴（赋能 AI）"),
         ("数据记录事实", "汇聚事实 + 贯穿事理"), ("面向业务人员", "面向 AI 与人双主体")]
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 100, 400, 40, "l8"); solid(lh, BLUE_D)
box(lh, [("传统数据治理", 14, True, WHITE)])
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 520, 100, 400, 40, "r8"); solid(rh, C("008B00"))
box(rh, [("智能时代数据治理", 14, True, WHITE)])
for k, (a_, b_) in enumerate(PAIRS):
    y = 156 + k * 74
    ca = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 400, 62, f"l8_{k}")
    grad(ca); box(ca, [(a_, 13, False, INK)])
    cab = add(MSO_SHAPE.RECTANGLE, 40, y, 4, 62, f"l8b_{k}"); solid(cab, C("B5D1EB"))
    ar = add(MSO_SHAPE.RIGHT_ARROW, 448, y + 20, 64, 22, f"ar8_{k}"); solid(ar, C("92D050"))
    cb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 520, y, 400, 62, f"r8_{k}")
    grad(cb); box(cb, [(b_, 13, True, C("1E5E20"))])
    cbb = add(MSO_SHAPE.RECTANGLE, 520, y, 4, 62, f"r8b_{k}"); solid(cbb, C("A8DFA0"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 462, 880, 30, "p8n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("治理对象升级：不止管好「数据」，更要管好数据背后的「业务认知」", 11.5, True, C("7A5C00"))])

# ============ P9 人+IT vs 人+Agent（源架构：四维对比表） ============
s, add = new_slide(prs, "人 + IT 应用 vs 人 + AI Agent：四维对比", "从功能模块叠加到认知代理协同", "总图集 09")
DIMS = ["协作对象", "协作方式", "数据角色", "治理核心"]
VALS = [("人 + IT 应用", ["IT 功能模块", "人想、系统算", "事实输入", "数据与流程正确"]),
        ("人 + AI Agent", ["业务认知代理", "人与 AI 共同推理", "事实+事理输入驱动推理", "推理与判断一致"])]
for k, dim in enumerate(DIMS):
    y = 156 + k * 76
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 150, 64, f"d9_{k}")
    solid(d, C("F1F5F8"), None); box(d, [(dim, 12.5, True, GRAY)])
for j, (col_name, vals) in enumerate(VALS):
    x = 210 + j * 360
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 100, 340, 40, f"h9_{j}")
    solid(hd, BLUE_D if j == 0 else C("008B00")); box(hd, [(col_name, 13.5, True, WHITE)])
    for k, v_ in enumerate(vals):
        y = 156 + k * 76
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 340, 64, f"v9_{j}_{k}")
        grad(b); box(b, [(v_, 12.5, j == 1, INK if j == 0 else C("1E5E20"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 470, 880, 26, "p9n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("本质差异：IT 执行人的指令，AI Agent 参与推理——治理核心从「流程正确」升级为「判断一致」", 11, True, C("7A5C00"))])

# ============ P10 事实事理打通（源架构：三段垂直汇聚，色阶：输入浅→中枢中→输出深） ============
for lx, lt_ in [(40,"输入层 · 浅"), (40,"中枢层 · 中"), (40,"输出层 · 深")]:
    pass
s, add = new_slide(prs, "事实与事理打通：赋能 AI 懂事理、会做事", "多源输入 → 围绕业务本质统一建模 → AI 大模型与业务智能体输出", "总图集 10")
SRC10 = [("数据源 / 数据湖", "事实数据供给"), ("传统知识库", "知识检索与沉淀"),
         ("业务流程与复盘总结", "经验萃取来源"), ("数据/运营管理部门", "事理逻辑定义")]
for i, (t_, d_) in enumerate(SRC10):
    x = 40 + i * 228
    c = card(s, add, x, 100, 212, 80, f"s10_{i}", "A8DFA0")
    box(c, [(t_, 11.5, True, LGREEN), (d_, 9, False, GRAY)])
    down_arrow(s, add, x + 100, 182, 14, 16, f"sda{i}", C("A8DFA0"))
mid = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 204, 880, 120, "mid10"); grad(mid, "DCF3D3")
tt = add(MSO_SHAPE.RECTANGLE, 60, 214, 840, 26, "midt"); solid(tt)
box(tt, [("围绕业务本质统一建模", 15, True, LGREEN)])
for k, r_ in enumerate(["提供知识来源 · 萃取事理", "定义事理逻辑语义", "事实与事理数据打通"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 66 + k * 284, 250, 270, 56, f"midr{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(r_, 11.5, False, INK)])
for x in (250, 710):
    down_arrow(s, add, x, 326, 14, 18, f"mda{x}", C("6AC464"))
OUT10 = [("AI 大模型", ["懂业务语义", "推理有依据"]), ("业务智能体", ["会做事", "行动可执行"])]
for i, (t_, rows) in enumerate(OUT10):
    x = 120 + i * 420
    c = card(s, add, x, 350, 300, 100, f"o10_{i}", "008B00")
    tt = add(MSO_SHAPE.RECTANGLE, x+16, 360, 268, 26, f"o10t{i}"); solid(tt)
    box(tt, [(t_, 14, True, LGREEN)])
    bb = add(MSO_SHAPE.RECTANGLE, x+16, 390, 268, 48, f"o10b{i}"); solid(bb)
    box(bb, [(rows[0] + " · " + rows[1], 12, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 468, 880, 28, "p10n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("打通的价值：数据不再只是「查出来看」，而是被 AI「用来推理和行动」", 11.5, True, C("7A5C00"))])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch1 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
