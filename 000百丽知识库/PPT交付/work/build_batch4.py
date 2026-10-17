#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第四批 P31-P40（文本真值+已验证图式；取证通道受限批注见交付说明）
P31中文房间类比 / P32三区汇聚 / P33MCP四作用 / P34语义Web引文 / P35实体vs本体 /
P36 SaaS双轨 / P37数据分层 / P38分层姊妹页 / P39语义资产 / P40植保pipeline
"""
import shutil
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/A6-batch4.pptx"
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

# ============ P31 中文房间类比 ============
s, add = new_slide(prs, "中文房间：会答题 ≠ 真懂得", "规则手册让房间「显得」懂中文——本体让大模型真正懂业务", "总图集 31")
RM = [("中文房间", BLUE_D, BLUE_L, [("输入：中文纸条", "房间里的人不懂中文"),
        ("查找：规则手册", "机械地按规则匹配"), ("输出：中文回答", "房间整体「显得」懂")]),
      ("大模型", C("006D00"), LGREEN, [("输入：业务问题", "模型并不懂业务"),
        ("查找：概率推理", "基于 Token 概率预测"), ("输出：流畅回答", "看似专业，未必正确")])]
for i, (name, hc, tc, rows) in enumerate(RM):
    x = 40 + i*460
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 420, 44, f"h31_{i}"); solid(hd, hc)
    box(hd, [(name, 14, True, WHITE)])
    for k, (a_, b_) in enumerate(rows):
        y = 152 + k*78
        cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 420, 68, f"r31_{i}_{k}")
        if i == 0: solid(cc, C("EFF6FB"), C("B5D1EB"), 0.75)
        else: solid(cc, C("F0F9EC"), C("CDDFC8"), 0.75)
        box(cc, [(a_, 12, True, tc), (b_, 10, False, GRAY)])
eq = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 464, 238, 32, 24, "p31eq"); solid(eq, C("92D050"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 396, 900, 44, "p31n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("破局：给房间一本「业务规则手册」——本体把企业规则与事理写进模型可查的手册，AI 才算真懂业务", 11.5, True, C("7A5C00"))])
tb = card(s, add, 40, 448, 900, 44, "p31t", "FFB200")
box(tb, [("共同点：按规则生成正确输出 ≠ 理解；理解 = 规则 + 语义 + 业务上下文", 11, True, C("1E5E20"))])

# ============ P32 企业智能体 ============
s, add = new_slide(prs, "企业本体 + 通用大模型 = 企业智能体", "显式表达业务本质 × 最优化预测概率，互补成企业级智能", "总图集 32")
ent = card(s, add, 40, 96, 400, 130, "p32ent", "008B00")
tt = add(MSO_SHAPE.RECTANGLE, 56, 106, 368, 24, "p32entt"); solid(tt)
box(tt, [("企业本体模型", 14, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["显式表达业务本质", "业务事实 + 业务事理结构化", "企业合同：交付风险等真规则"]):
    b = add(MSO_SHAPE.RECTANGLE, 56, 136+k*28, 368, 24, f"p32er_{k}"); solid(b)
    box(b, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
llm = card(s, add, 540, 96, 400, 130, "p32llm", "235C91")
tt = add(MSO_SHAPE.RECTANGLE, 556, 106, 368, 24, "p32llmt"); solid(tt)
box(tt, [("通用大模型", 14, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["最优化预测概率", "语言能力与常识泛化", "通用合同模板：行业惯例"]):
    b = add(MSO_SHAPE.RECTANGLE, 556, 136+k*28, 368, 24, f"p32lr_{k}"); solid(b)
    box(b, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
plus = add(MSO_SHAPE.MATH_PLUS, 458, 140, 44, 44, "p32plus"); solid(plus, C("6AC464"))
down_arrow(s, add, 470, 232, 20, 18, "p32a1")
ag = add(MSO_SHAPE.ROUNDED_RECTANGLE, 240, 258, 480, 48, "p32ag"); solid(ag, C("008B00"))
box(ag, [("企业智能体 ｜ 业务事实 × 预测能力", 14, True, WHITE)])
case = card(s, add, 40, 318, 440, 116, "p32case", "A8DFA0")
ct = add(MSO_SHAPE.RECTANGLE, 56, 328, 408, 22, "p32ct"); solid(ct)
box(ct, [("案例：合同审查", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["企业合同条款 → 本体抽取风险项", "通用模型生成审查意见"]):
    b = add(MSO_SHAPE.RECTANGLE, 56, 354+k*32, 408, 26, f"p32cr_{k}"); solid(b)
    box(b, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
ops = card(s, add, 500, 318, 440, 116, "p32ops", "6AC464")
ot = add(MSO_SHAPE.RECTANGLE, 516, 328, 408, 22, "p32ot"); solid(ot)
box(ot, [("持续运营", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["业务逻辑 / 建模 / 更新闭环", "微调：模型侧吸收企业知识"]):
    b = add(MSO_SHAPE.RECTANGLE, 516, 354+k*32, 408, 26, f"p32or_{k}"); solid(b)
    box(b, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 448, 900, 44, "p32n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("互补结构：本体管「对不对」，大模型管「顺不顺」——两者结合才有能落地做事的企业智能体", 11.5, True, C("7A5C00"))])

# ============ P33 MCP：本体的四重作用 ============
s, add = new_slide(prs, "MCP（模型上下文协议）：AI 的 USB 接口", "本体在协议两侧供给语义：RAG 索引 · CoT 规范 · Agent 说明书 · 微调边界", "总图集 33")
hub = add(MSO_SHAPE.ROUNDED_RECTANGLE, 350, 100, 260, 56, "p33hub"); solid(hub, BLUE_D)
box(hub, [("MCP ｜ Model Context Protocol", 13, True, WHITE), ("统一连接模型与外部能力", 9.5, False, C("D8E6F5"))])
FOUR = [("RAG · 检索增强生成", "提供精准语义索引", "检索命中业务语境"),
        ("CoT · 思维链", "提供推理逻辑规范", "让步骤合乎事理"),
        ("AI Agent · 智能体", "提供触发使用「说明书」", "自主决策有章可循"),
        ("微调 Fine-tune", "划定微调边界", "避免越界改坏模型")]
for i, (a_, b_, c_) in enumerate(FOUR):
    x = 40 + (i % 2)*460
    y = 176 + (i // 2)*118
    cc = card(s, add, x, y, 440, 104, f"f33_{i}", LADDER[i+1])
    tt = add(MSO_SHAPE.RECTANGLE, x+16, y+10, 408, 24, f"f33t_{i}"); solid(tt)
    box(tt, [(a_, 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    b1 = add(MSO_SHAPE.RECTANGLE, x+16, y+40, 408, 24, f"f33b_{i}"); solid(b1)
    box(b1, [("本体作用：" + b_, 11, False, INK)], PP_ALIGN.LEFT)
    b2 = add(MSO_SHAPE.RECTANGLE, x+16, y+68, 408, 22, f"f33c_{i}"); solid(b2)
    box(b2, [("效果：" + c_, 10, False, GRAY)], PP_ALIGN.LEFT)
mca = add(MSO_SHAPE.DOWN_ARROW, 470, 158, 20, 16, "p33mca"); solid(mca, C("92D050"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 424, 900, 30, "p33n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("本体是知识图谱的语义底座：KG 供结构，本体供含义——MCP 让它们即插即用", 11, True, C("7A5C00"))])
kb = add(MSO_SHAPE.RECTANGLE, 40, 462, 900, 30, "p33k"); solid(kb)
box(kb, [("本体 × KG × Prompt 工程：三层协作——语义定义、结构存储、任务编排", 10.5, True, C("1E5E20"))])

# ============ P34 W3C 语义 Web ============
s, add = new_slide(prs, "W3C 语义 Web：让数据自己说话", "「Web of Data」愿景——机器可读、可推理的全球数据网络", "总图集 34")
qt = card(s, add, 40, 96, 560, 200, "p34q", "235C91")
qh = add(MSO_SHAPE.RECTANGLE, 56, 106, 528, 22, "p34qh"); solid(qh)
box(qh, [("W3C 愿景（要点转述）", 12, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["Web of Data：不只是文档的网，更是数据的网",
                        "用统一技术栈支撑网络级数据交互",
                        "让机器完成更有效的工作",
                        "Linked Data + 数据库级数据处理"]):
    b = add(MSO_SHAPE.RECTANGLE, 56, 132+k*38, 528, 32, f"p34qr_{k}"); solid(b)
    box(b, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
tec = card(s, add, 624, 96, 316, 200, "p34t", "008B00")
th = add(MSO_SHAPE.RECTANGLE, 640, 106, 284, 22, "p34th"); solid(th)
box(th, [("技术栈", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("RDF", "资源描述框架"), ("OWL", "本体语言"), ("SKOS", "知识组织"), ("Linked Data", "关联数据")]):
    bb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 640, 132+k*38, 284, 32, f"p34tr_{k}")
    solid(bb, C("F0F9EC"), C("CDDFC8"), 0.5); box(bb, [(a_ + " · " + b_, 10.5, False, INK)])
down_arrow(s, add, 470, 300, 20, 16, "p34a1")
sp2 = add(MSO_SHAPE.RECTANGLE, 40, 324, 900, 20, "p34sp"); solid(sp2)
box(sp2, [("对企业数据治理的启示", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("统一语义", "跨系统互操作的前提"), ("机器可读", "AI 消费数据的基础"),
                              ("标准先行", "RDF/OWL 已是成熟工业标准"), ("企业落地", "本体 = 企业级语义 Web")]):
    x = 40 + k*228
    cc = card(s, add, x, 350, 216, 88, f"p34e_{k}", LADDER[min(k+1,4)])
    box(cc, [(a_, 12.5, True, C("1E5E20") if k == 0 else WHITE), (b_, 10, False, GRAY if k == 0 else C("E8F6E3"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 448, 900, 44, "p34n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("一脉相承：语义 Web 的全球愿景，在企业内落地的形态就是业务本体——同一套标准思想，收窄到可治理的边界", 11.5, True, C("7A5C00"))])

# ============ P35 实体建模 vs 本体建模 ============
s, add = new_slide(prs, "实体建模事实，本体建模事理", "实体-属性-值 记录「发生了什么」；类-关系-约束 表达「为何如此、如何行动」", "总图集 35")
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 400, 42, "p35lh"); solid(lh, BLUE_D)
box(lh, [("实体建模（事实）", 13.5, True, WHITE)])
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 540, 96, 400, 42, "p35rh"); solid(rh, C("008B00"))
box(rh, [("本体建模（事理）", 13.5, True, WHITE)])
D35 = [("建模对象", "实体 - 属性 - 值（EAV）", "类 - 关系 - 约束"),
       ("表达内容", "业务事实：发生了什么", "业务本质：变量、状态与规则"),
       ("存储形态", "表节点 + 属性节点", "类节点 + 语义边（has / a state）"),
       ("应用方式", "查询、统计、报表", "推理、约束校验、行动触发")]
for k, (dim, lv, rv) in enumerate(D35):
    y = 150 + k*68
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 120, 56, f"d35_{k}")
    solid(d, C("F1F5F8"), None); box(d, [(dim, 12, True, BLUE_L)])
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 172, y, 268, 56, f"l35_{k}")
    solid(lb, C("EFF6FB"), C("B5D1EB"), 0.5); box(lb, [(lv, 10.5, False, INK)])
    ar = right_arrow(s, add, 448, y+18, 84, 20, f"ar35_{k}", C("92D050"))
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 540, y, 400, 56, f"r35_{k}")
    solid(rb, C("EFF9EC"), C("CDDFC8"), 0.5); box(rb, [(rv, 11, True, C("1E5E20"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 428, 900, 30, "p35n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("案例：××项目服务合同——实体建模记录合同要素，本体建模表达交付状态机与风险规则", 10.5, True, C("7A5C00"))])
stg = add(MSO_SHAPE.RECTANGLE, 40, 464, 900, 28, "p35s"); solid(stg)
box(stg, [("建模范式：建模 → 存储 → 应用，两线并行不悖；事实给报表，事理给推理", 10.5, False, GRAY)])

# ============ P36 本体 × SaaS × AI Agent ============
s, add = new_slide(prs, "本体利用 SaaS 元数据，赋能 AI Agent", "面向人的可配置应用沉淀元数据——Agent 借同一套语义快速连接业务", "总图集 36")
top = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 900, 44, "p36top"); solid(top, BLUE_D)
box(top, [("SaaS：面向人的可配置应用 ｜ 元数据多租户", 13.5, True, WHITE)])
PH = ["设计", "构建", "运行"]
for i, ph in enumerate(PH):
    x = 60 + i*300
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 152, 280, 60, f"ph36_{i}")
    solid(b, C("EFF6FB"), C("B5D1EB"), 0.75); box(b, [(ph + "（人配置）", 12, True, BLUE_L), ("表单 · 流程 · 权限元数据", 9.5, False, GRAY)])
    if i < 2: right_arrow(s, add, x+284, 172, 12, 16, f"pa36_{i}", C("92D050"))
down_arrow(s, add, 470, 218, 20, 18, "p36a1")
mid = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 244, 900, 52, "p36mid"); grad(mid)
mb = add(MSO_SHAPE.RECTANGLE, 40, 244, 6, 52, "p36mb"); solid(mb, C("00B900"))
box(mid, [("本体层：把 SaaS 元数据升维为业务语义（对象 · 关系 · 规则）", 13, True, C("008B00"))])
down_arrow(s, add, 470, 300, 20, 18, "p36a2")
for i, ph in enumerate(PH):
    x = 60 + i*300
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 324, 280, 60, f"ah36_{i}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.75); box(b, [(ph + "（Agent 执行）", 12, True, LGREEN), ("读同一套元数据直接干活", 9.5, False, GRAY)])
    if i < 2: right_arrow(s, add, x+284, 344, 12, 16, f"aa36_{i}", C("92D050"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 404, 900, 40, "p36n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("「超级伙伴」：业务人员配置什么，Agent 就能连接什么——零胶水集成，语义即接口", 11.5, True, C("7A5C00"))])
sb = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 40, "p36s"); solid(sb)
box(sb, [("双轨同源：人用 SaaS 界面，Agent 用本体语义——同一元数据，两种消费方式", 11, False, GRAY)])

# ============ P37/P38 数据分层（同构姊妹页） ============
def layer_page(prs, no, title, sub, L2, L3, L5, case_rows, tag):
    s, add = new_slide(prs, title, sub, tag)
    lv = [("L2", L2, "主题域分组", "008B00", WHITE),
          ("L3", L3, "主题域", "00B900", WHITE),
          ("L5", L5, "业务对象 / 明细", "6AC464", C("1E5E20"))]
    for i, (code, name, desc, hc, tc) in enumerate(lv):
        y = 96 + i*104
        lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 90, 88, f"lb37_{i}"); solid(lb, C(hc))
        box(lb, [(code, 16, True, tc)])
        cc = card(s, add, 142, y, 480, 88, f"c37_{i}", hc)
        tt = add(MSO_SHAPE.RECTANGLE, 158, y+10, 448, 24, f"t37_{i}"); solid(tt)
        box(tt, [(name, 13, True, LGREEN)], PP_ALIGN.LEFT)
        dd = add(MSO_SHAPE.RECTANGLE, 158, y+38, 448, 42, f"d37_{i}"); solid(dd)
        box(dd, [(desc, 10.5, False, GRAY)], PP_ALIGN.LEFT)
        if i < 2: down_arrow(s, add, 82, y+89, 14, 14, f"da37_{i}", C("A8DFA0"))
    side = card(s, add, 644, 96, 296, 296, "p37side", "FFB200")
    st = add(MSO_SHAPE.RECTANGLE, 660, 106, 264, 24, "p37st"); solid(st)
    box(st, [("举例：" + "客户合同", 12, True, C("7A5C00"))], PP_ALIGN.LEFT)
    for k, r_ in enumerate(case_rows):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 660, 136+k*62, 264, 54, f"p37sr_{k}")
        solid(b, C("FFF8E8"), C("FFD57A"), 0.5); box(b, [(r_, 10.5, False, INK)])
    nb = add(MSO_SHAPE.RECTANGLE, 40, 408, 900, 34, "p37n"); solid(nb, AMBER_T, AMBER, 0.5)
    box(nb, [("分层即语义骨架：上层定关注域，下层挂业务对象——自上而下逐层细化、互不重叠", 11, True, C("7A5C00"))])
    ft = add(MSO_SHAPE.RECTANGLE, 40, 448, 900, 44, "p37f"); solid(ft)
    box(ft, [("口径统一：主题域分组 = 公司最高层级分类（数据视角）；主题域 = 其下互不重叠的数据分类", 10.5, False, GRAY)])
    return s, add
layer_page(prs, 37, "数据分层结构：从主题域到业务对象", "L2 主题域分组 → L3 主题域 → L5 业务对象，数据视角的公司分类骨架", "按业务领域分组", "互不重叠的数据分类", "客户合同等业务对象",
           ["基本信息（L3 属性示例）", "金额 · BOQ（明细）", "主题域：客户合同分析"], "总图集 37")
layer_page(prs, 38, "数据分层架构：客户合同分析主题实例", "以客户合同分析为例——L2/L3/L5 逐层落到可用的数据资产", "区域（L2 示例）", "区部/地区部主题域", "中文列名与业务字段",
           ["区域系统中文列（L2）", "区部中文 · 地区部中文名称（L3）", "主题域中文列（L5）"], "总图集 38")

# ============ P39 语义资产分层 ============
s, add = new_slide(prs, "数仓分层 × 语义资产：供 AI 消费的新货架", "L2 模型 / L3 指标 / L4 宽表 / L5 文件——再往上一层是 Token 与三元组", "总图集 39")
LV39 = [("L2", "模型层", "业务模型与语义定义", "A8DFA0", C("1E5E20")),
        ("L3", "指标层", "指标口径与计算逻辑", "6AC464", WHITE),
        ("L4", "宽表层", "面向主题的整合宽表", "00B900", WHITE),
        ("L5", "文件 / Chunk", "文档与切片资产", "008B00", WHITE)]
for i, (code, name, desc, hc, tc) in enumerate(LV39):
    y = 96 + i*74
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 84, 62, f"lb39_{i}"); solid(lb, C(hc))
    box(lb, [(code, 15, True, tc)])
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 138, y, 500, 62, f"c39_{i}")
    grad(cc); box(cc, [(name, 12.5, True, LGREEN), (desc, 10, False, GRAY)])
    if i < 3: down_arrow(s, add, 78, y+63, 12, 10, f"da39_{i}", C("A8DFA0"))
ai = card(s, add, 664, 96, 276, 296, "p39ai", "FFB200")
at = add(MSO_SHAPE.RECTANGLE, 680, 106, 244, 24, "p39at"); solid(at)
box(at, [("AI 消费层", 12.5, True, C("7A5C00"))], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("Token", "大模型的原料形态"), ("三元组", "事实的最小语义单元"), ("语义对齐", "分层资产 ↔ AI 可读")]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 680, 136+k*82, 244, 72, f"p39ar_{k}")
    solid(b, C("FFF8E8"), C("FFD57A"), 0.5); box(b, [(a_, 11.5, True, C("7A5C00")), (b_, 9.5, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 408, 900, 34, "p39n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("货架逻辑：数仓分层管「存得清楚」，语义资产管「用得起来」——Token 与三元组是 AI 的取货口", 11, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 448, 900, 44, "p39f"); solid(ft)
box(ft, [("对齐路径：L3 指标 → 语义定义；L5 文件/Chunk → Token；业务对象关系 → 三元组（语义层统一登记）", 10.5, False, GRAY)])

# ============ P40 荔枝植保 pipeline ============
s, add = new_slide(prs, "荔枝植保：多源监测到防治方案的全链路", "气象 · 土壤 · 虫情多源输入，风险分析定向，方案审查护航", "总图集 40")
IN40 = [("气象", "气象站数据"), ("土壤", "土壤墒情"), ("虫害", "虫情监测")]
for k, (a_, b_) in enumerate(IN40):
    y = 96 + k*84
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 200, 72, f"in40_{k}")
    solid(cc, C("EFF6FB"), C("B5D1EB"), 0.75); box(cc, [(a_, 12.5, True, BLUE_L), (b_, 9.5, False, GRAY)])
    right_arrow(s, add, 248, y+26, 22, 18, f"ia40_{k}", C("92D050"))
mon = card(s, add, 282, 96, 200, 240, "p40mon", "6AC464")
mt = add(MSO_SHAPE.RECTANGLE, 298, 106, 168, 24, "p40mt"); solid(mt)
box(mt, [("监测", 13, True, LGREEN)])
for k, r_ in enumerate(["荔枝物候期识别", "苗情分析结果", "病情分析结果"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 298, 138+k*64, 168, 56, f"mr40_{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(r_, 10, False, INK)])
right_arrow(s, add, 492, 206, 22, 18, "p40a2", C("92D050"))
ana = card(s, add, 526, 96, 200, 240, "p40ana", "00B900")
at = add(MSO_SHAPE.RECTANGLE, 542, 106, 168, 24, "p40at"); solid(at)
box(at, [("风险分析", 13, True, LGREEN)])
for k, r_ in enumerate(["虫害风险评估", "病害风险评估", "病害风险报告"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 542, 138+k*64, 168, 56, f"ar40_{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(r_, 10, False, INK)])
right_arrow(s, add, 736, 206, 22, 18, "p40a3", C("92D050"))
plan = card(s, add, 770, 96, 170, 240, "p40plan", "008B00")
pt = add(MSO_SHAPE.RECTANGLE, 784, 106, 142, 24, "p40pt"); solid(pt)
box(pt, [("方案输出", 12.5, True, WHITE)])
for k, r_ in enumerate(["防治方案规划", "农事方案推荐", "安全审查"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 784, 138+k*64, 142, 56, f"pr40_{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(r_, 10, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 348, 900, 44, "p40n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("闭环植保：多源监测 → 物候/苗情/病情识别 → 虫害病害双风险评估 → 方案规划推荐与安全审查", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 400, 900, 40, "p40f"); solid(ft)
box(ft, [("落地要点：防治方案安全审查前置——农药规则本体约束推荐结果，兼顾效果与合规", 10.5, False, GRAY)])
sp2 = add(MSO_SHAPE.RECTANGLE, 40, 448, 900, 44, "p40s"); solid(sp2, C("E8F6E3"), C("A8DFA0"), 0.75)
box(sp2, [("数据 → 分析 → 方案：每一步都有本体语义支撑（物候期、风险规则、药剂约束）", 11, True, C("1E5E20"))])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch4 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
