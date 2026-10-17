#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第五批 P41-P50
P41数据集构成 / P42责任链 / P43属性分类 / P44版本1.0 / P45版本策略 /
P46七加一全景 / P47七类语义 / P48速记矩阵 / P49实例上 / P50实例下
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
OUT = "/workspace/000百丽知识库/PPT交付/work/A7-batch5.pptx"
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

# ============ P41 AI 数据集构成 ============
s, add = new_slide(prs, "AI 数据集：企业知识的可训练形态", "结构化与非结构化资产经向量化加工，成为大模型的燃料", "总图集 41")
st = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 400, 44, "p41st"); solid(st, BLUE_D)
box(st, [("结构化数据（五类）", 13.5, True, WHITE)])
ST5 = [("事务数据", "交易与流程记录"), ("报告数据", "报表与分析沉淀"), ("观测数据", "传感与监测流"), ("规则数据", "校验与控制规则"), ("基础数据", "主数据与字典")]
for k, (a_, b_) in enumerate(ST5):
    x = 40 + (k % 3)*136
    y = 152 + (k // 3)*88
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 128, 78, f"s41_{k}")
    solid(cc, C("EFF6FB"), C("B5D1EB"), 0.75); box(cc, [(a_, 11, True, BLUE_L), (b_, 8.5, False, GRAY)])
ust = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 336, 400, 44, "p41ust"); solid(ust, C("006D00"))
box(ust, [("非结构化数据", 13.5, True, WHITE)])
for k, (a_, b_) in enumerate([("文档", "规程 · 报告 · 沉淀"), ("图片", "影像与扫描件")]):
    x = 40 + k*204
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 390, 196, 60, f"u41_{k}")
    solid(cc, C("F0F9EC"), C("CDDFC8"), 0.75); box(cc, [(a_, 11.5, True, LGREEN), (b_, 9, False, GRAY)])
vec = add(MSO_SHAPE.ROUNDED_RECTANGLE, 500, 96, 200, 130, "p41vec"); solid(vec, C("FFF0CC"), AMBER, 0.75)
box(vec, [("向量知识库", 13.5, True, C("7A5C00")), ("Embedding 加工", 10, False, GRAY)])
right_arrow(s, add, 448, 240, 22, 20, "p41a0", C("92D050"))
ds = add(MSO_SHAPE.ROUNDED_RECTANGLE, 500, 254, 200, 130, "p41ds"); solid(ds, C("00B900"))
box(ds, [("AI 数据集", 15, True, WHITE), ("可训练 · 可评估", 10, False, C("E8F6E3"))])
right_arrow(s, add, 706, 306, 22, 20, "p41a1", C("92D050"))
llm = add(MSO_SHAPE.ROUNDED_RECTANGLE, 758, 254, 182, 130, "p41llm"); solid(llm, C("008B00"))
box(llm, [("大模型", 15, True, WHITE), ("训练 · 微调 · 对齐", 10, False, C("E8F6E3"))])
down_arrow(s, add, 592, 228, 18, 24, "p41a2", C("6AC464"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 462, 640, 30, "p41n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("加工主线：数据/知识 → 向量化 → 数据集 → 模型；三原则护航资产质量", 10.5, True, C("7A5C00"))])
pz = add(MSO_SHAPE.RECTANGLE, 696, 462, 244, 30, "p41pz"); solid(pz)
box(pz, [("原则 1 责任人单一 · 原则 2 来源清晰合规 · 原则 4 类别归一", 8.5, False, GRAY)])

# ============ P42 AI 数据集责任人机制 ============
s, add = new_slide(prs, "AI 数据集责任人：从授权到使用的治理链", "资产业主授权产生，使用方授权消费——责任边界两段式", "总图集 42")
CH42 = [("业务数据 / 知识资产", "资产归属方", BLUE_D, C("EFF6FB"), C("B5D1EB")),
        ("AI 数据集责任人", "划分阶段 · 界定责任范围", C("00B900"), C("F0F9EC"), C("CDDFC8")),
        ("AI 数据集产生 / 使用", "产出与消费全周期", C("008B00"), C("F0F9EC"), C("CDDFC8")),
        ("AI 数据集使用责任人", "经授权的使用方", BLUE_D, C("EFF6FB"), C("B5D1EB"))]
for k, (a_, b_, hc, fc, lc) in enumerate(CH42):
    x = 40 + k*234
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 160, 200, 100, f"c42_{k}")
    solid(hd, fc, lc, 0.9); box(hd, [(a_, 12, True, hc if k in (0,3) else C("008B00")), (b_, 9.5, False, GRAY)])
    if k < 3:
        ar = right_arrow(s, add, x+204, 196, 26, 24, f"a42_{k}", C("92D050"))
        lb = add(MSO_SHAPE.RECTANGLE, x+186, 138, 62, 18, f"l42_{k}"); solid(lb)
        box(lb, [("授权" if k in (0, 2) else "责任", 8.5, True, C("52616B"))])
tl = add(MSO_SHAPE.RECTANGLE, 40, 96, 900, 22, "p42t"); solid(tl)
box(tl, [("两段授权 · 一个闭环", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
top = add(MSO_SHAPE.RECTANGLE, 40, 300, 900, 20, "p42top"); solid(top)
box(top, [("治理要点", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("责任人单一", "每个数据集有且只有一个责任人"), ("阶段划分", "产生与使用阶段责任各异"), ("范围界定", "责任范围随授权明确"), ("全程可溯", "授权链路留痕可审计")]):
    x = 40 + k*228
    cc = card(s, add, x, 326, 216, 92, f"m42_{k}", LADDER[min(k+1,4)])
    box(cc, [(a_, 12.5, True, C("1E5E20") if k == 0 else WHITE), (b_, 9.5, False, GRAY if k == 0 else C("E8F6E3"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 434, 900, 58, "p42n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("治理逻辑：资产有人管，使用有授权——数据集从诞生到消费，责任不断链", 11.5, True, C("7A5C00")),
         ("示例：业务部门授权数据集责任人产出台账 → 分析团队经授权取用训练", 10, False, GRAY)])

# ============ P43 AI 数据集属性体系 ============
s, add = new_slide(prs, "AI 数据集三维属性：基本 · 治理 · 消费", "内容性质、组织范围、安全密级多维刻画，供 RAG 精准检索", "总图集 43")
GRP = [("基本属性", "身份刻画", [("数据集名称 / 编号", ""), ("版本与责任人", ""), ("更新周期", "")], "A8DFA0"),
       ("治理属性", "管控刻画", [("按内容性质：事实类 / 政策规范类", ""), ("按组织范围：内部 / 采购 / 外部公开", "组织通用 / 内部通用 / 岗位通用 / 个人经验"), ("按安全密级：秘密 / 机密", "")], "6AC464"),
       ("消费属性", "使用刻画", [("适用模型与场景", ""), ("检索与调用方式", ""), ("配额与计费", "")], "00B900")]
for i, (name, sub, rows, hc) in enumerate(GRP):
    x = 40 + i*304
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 284, 44, f"h43_{i}"); solid(hd, C(hc))
    box(hd, [(name, 13.5, True, C("1E5E20") if i == 0 else WHITE), (sub, 9, False, C("3E6B35") if i == 0 else C("E8F6E3"))])
    cc = card(s, add, x, 148, 284, 186, f"c43_{i}", hc)
    yy = 160
    for a_, b_ in rows:
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x+14, yy, 256, 50 if not b_ else 54, f"r43_{i}_{yy}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5)
        box(rb, [(a_, 10.5, False, INK)] + ([(b_, 8.5, False, GRAY)] if b_ else []))
        yy += 58 if b_ else 54
down_arrow(s, add, 470, 340, 20, 18, "p43a1")
rag = add(MSO_SHAPE.ROUNDED_RECTANGLE, 240, 364, 480, 48, "p43rag"); solid(rag, C("008B00"))
box(rag, [("RAG 向量知识库 ｜ 属性即检索条件", 13.5, True, WHITE)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 424, 900, 68, "p43n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("属性即语义：三维属性给数据集贴准标签——RAG 按属性精准召回，权限按密级硬约束", 11.5, True, C("7A5C00")),
         ("密级示例：机密数据集仅限授权模型调用；个人经验类限岗位内共享", 10, False, GRAY)])

# ============ P44 版本 1.0（极简章节页） ============
s, add = new_slide(prs, "AI 数据集 1.0：第一个正式发布版本", "版本号 1.0 = 首个经过完整治理流程的正式版", "总图集 44")
big = add(MSO_SHAPE.ROUNDED_RECTANGLE, 60, 110, 280, 300, "p44big"); grad(big)
bt = add(MSO_SHAPE.RECTANGLE, 76, 150, 248, 40, "p44bt"); solid(bt)
box(bt, [("版本号 1.0", 30, True, C("008B00"))])
ba = add(MSO_SHAPE.RECTANGLE, 166, 200, 68, 4, "p44ba"); solid(ba, BRAND)
bd = add(MSO_SHAPE.RECTANGLE, 76, 218, 248, 60, "p44bd"); solid(bd)
box(bd, [("AI 数据集的第一个", 13, False, GRAY), ("正式发布版本", 13, False, GRAY)])
vs = card(s, add, 380, 110, 560, 300, "p44vs", "008B00")
vt = add(MSO_SHAPE.RECTANGLE, 396, 120, 528, 24, "p44vt"); solid(vt)
box(vt, [("版本说明", 13, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("里程碑意义", "从资产盘点走向正式供给——数据集成为可引用的版本化资产"),
                              ("治理就绪", "责任人、来源、类别归一等原则在首版全部落地"),
                              ("消费起点", "1.0 是所有下游引用与比对的基线版本")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 396, 152+k*82, 528, 74, f"vr44_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5)
    box(rb, [(a_, 11.5, True, C("1E5E20")), (b_, 10, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 424, 900, 30, "p44n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("版本即承诺：1.0 之后每一次变更都有版本可查、有责任可追", 11, True, C("7A5C00"))])

# ============ P45 版本策略：小版本 vs 大版本 ============
s, add = new_slide(prs, "版本策略：小版本微调，大版本扩容", "1.1 = 同集内容修改；2.0 = 增加文件的大版本", "总图集 45")
mv = card(s, add, 40, 104, 440, 280, "p45mv", "6AC464")
mt = add(MSO_SHAPE.RECTANGLE, 56, 114, 408, 26, "p45mt"); solid(mt)
box(mt, [("小版本 1.0 → 1.1", 14, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("文件范围", "与 1.0 版本内文件相同"), ("变更内容", "仅对部分文件的内容修改"), ("版本语义", "修订不扩容，平滑迭代")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, 148+k*76, 408, 66, f"mr45_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 11.5, True, C("1E5E20")), (b_, 10, False, GRAY)])
bv = card(s, add, 520, 104, 440, 280, "p45bv", "008B00")
bt2 = add(MSO_SHAPE.RECTANGLE, 536, 114, 408, 26, "p45bt"); solid(bt2)
box(bt2, [("大版本 1.x → 2.0", 14, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("文件范围", "在既有基础上增加部分文件"), ("变更内容", "内容集合扩展，规模跃迁"), ("版本语义", "能力扩容，重新发布")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 536, 148+k*76, 408, 66, f"br45_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 11.5, True, C("1E5E20")), (b_, 10, False, GRAY)])
vs = add(MSO_SHAPE.RECTANGLE, 40, 400, 900, 22, "p45vs"); solid(vs)
box(vs, [("判别口诀", 12, True, LGREEN)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 426, 900, 64, "p45n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("改内容 → 小版本；加文件 → 大版本——版本号告诉消费者：要不要重新做适配", 11.5, True, C("7A5C00")),
         ("示例：1.1 修正若干标注错误；2.0 新增三个月的观测数据与两类文档", 10, False, GRAY)])

# ============ P46 本体语义「7+1」规范全景 ============
s, add = new_slide(prs, "本体语义「7+1」规范：增强 AI 的完整体系", "七类语义规范 + 一类目标对齐评估——让 AI 理解业务而非记忆文案", "总图集 46")
hub = add(MSO_SHAPE.ROUNDED_RECTANGLE, 380, 96, 200, 52, "p46hub"); solid(hub, C("008B00"))
box(hub, [("本体语义 7+1 规范", 13.5, True, WHITE)])
SEVEN = [("业务资源描述", "说清业务里有什么"),
         ("业务分层约束", "对象归类 · 属性约束"),
         ("业务控制规则", "如果-那么 跨领域协同"),
         ("权限管控策略", "谁对什么资产有何权限"),
         ("CRUD 数据操作", "数据怎么查、怎么改"),
         ("流程活动语义", "BPMN2.0 + OWL-S 步骤组合"),
         ("术语与同义", "统一词义 · 首选/替代标签")]
for i, (a_, b_) in enumerate(SEVEN):
    x = 40 + (i % 4)*228
    y = 166 + (i // 4)*104
    cc = card(s, add, x, y, 216, 92, f"sv46_{i}", LADDER[min(i+1, 4)])
    tt = add(MSO_SHAPE.RECTANGLE, x+14, y+10, 188, 22, f"sv46t_{i}"); solid(tt)
    box(tt, [(f"{i+1} {a_}", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
    dd = add(MSO_SHAPE.RECTANGLE, x+14, y+36, 188, 46, f"sv46d_{i}"); solid(dd)
    box(dd, [(b_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
ev = card(s, add, 724, 270, 216, 92, "p46ev", "FFB200")
et = add(MSO_SHAPE.RECTANGLE, 738, 280, 188, 22, "p46et"); solid(et)
box(et, [("+1 目标对齐评估", 11.5, True, C("7A5C00"))], PP_ALIGN.LEFT)
ed = add(MSO_SHAPE.RECTANGLE, 738, 306, 188, 46, "p46ed"); solid(ed)
box(ed, [("本体始终服务于 AI 目标的评估规范", 9.5, False, GRAY)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 386, 900, 30, "p46n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("+1 的意义：七类规范做对不够，还要持续评估「本体是否服务 AI 目标」——防止为建模而建模", 11, True, C("7A5C00"))])
ap = add(MSO_SHAPE.RECTANGLE, 40, 422, 900, 68, "p46ap"); solid(ap)
box(ap, [("标准底座：RDFS 基础分类约束 · SKOS 统一词义 · OWL 逻辑公理——典型应用：流程自动化 / 专家经验沉淀 / 知识解析-自主推理", 10.5, False, GRAY),
         ("术语示例：「已揽收」与「已收件」同义归一；业务步骤：下单→付钱→查库存→发货", 10, False, GRAY)])

# ============ P47 七类语义定义 ============
s, add = new_slide(prs, "七类语义规范：各自回答什么业务问题", "从「有什么」到「怎么动」——机器可推理的业务表达", "总图集 47")
DEF47 = [("业务资源描述", "说清「业务里有什么」", "定义业务资源对象与属性"),
         ("业务分层约束", "对象间如何归类约束", "如订单与库存的层级规则"),
         ("业务控制规则", "跨领域协同逻辑", "「如果…那么…」规则公理"),
         ("权限管控策略", "谁能动什么资产", "访问及使用权限定义"),
         ("CRUD 数据操作", "数据怎么查怎么改", "如查某商品的仓库库存"),
         ("流程活动语义", "步骤如何组合编排", "BPMN 2.0 + OWL-S 动作定义")]
for i, (a_, q_, d_) in enumerate(DEF47):
    x = 40 + (i % 3)*304
    y = 96 + (i // 3)*128
    cc = card(s, add, x, y, 284, 116, f"d47_{i}", LADDER[min(i+1, 4)])
    tt = add(MSO_SHAPE.RECTANGLE, x+14, y+10, 256, 24, f"d47t_{i}"); solid(tt)
    box(tt, [(f"{i+1} {a_}", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    qq = add(MSO_SHAPE.RECTANGLE, x+14, y+38, 256, 34, f"d47q_{i}"); solid(qq)
    box(qq, [(q_, 11.5, True, INK)], PP_ALIGN.LEFT)
    dd = add(MSO_SHAPE.RECTANGLE, x+14, y+76, 256, 30, f"d47d_{i}"); solid(dd)
    box(dd, [(d_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 366, 900, 34, "p47n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("通过逻辑公理支持机器推理——AI 是「理解」业务，而不是背诵业务文案", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 408, 900, 82, "p47f"); solid(ft)
box(ft, [("逐类拆解（右页起）：打牢语义地基（术语）→ 定资源 → 定关系 → 定规则 → 定权限 → 定操作 → 编排流程", 10.5, False, GRAY),
         ("七类相互咬合：没有术语统一则推理歧义，没有权限约束则推理失控", 10.5, False, GRAY),
         ("工程提示：先做 1/2/3 打地基，再上 4/5/6 落行动", 10.5, False, GRAY)])

# ============ P48 七类语义速记矩阵 ============
s, add = new_slide(prs, "七类语义速记：两句话记住每类规范", "编号 + 动作短语——评审与考试都能直接用", "总图集 48")
KEYS = [("1 语义管理", "统一分类逻辑 · 统一对外口径"),
        ("2 对象与关系", "给对象分层 · 定属性关系规则 · 定义对象关系"),
        ("3 权限操作", "明确权限操作 · 拆原子操作"),
        ("4 复用模板", "复用本体模板 · 定义数据属性"),
        ("5 组合服务", "组合复杂服务"),
        ("6 复杂数据", "查复杂本体数据"),
        ("7 一致口径", "2 句话讲清 · 3.1/6.4 细则锚点")]
for i, (a_, b_) in enumerate(KEYS):
    y = 96 + i*46
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 220, 38, f"k48l_{i}")
    solid(lb, C(LADDER[min(i+1, 4)])); box(lb, [(a_, 11.5, True, C("1E5E20") if i == 0 else WHITE)])
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 272, y, 668, 38, f"k48r_{i}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(b_, 10.5, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 424, 900, 66, "p48n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("速记用法：先记七个名词，再记各自两句话——需要细节时按编号回到对应规范章节", 11.5, True, C("7A5C00")),
         ("例：评审问「权限怎么管」→ 第 3 类：明确权限操作 + 拆原子操作", 10, False, GRAY)])

# ============ P49/P50 语义规范实例（荔枝植保，上下两页） ============
def lichi_page(prs, title, sub, tag, blocks, foot):
    s, add = new_slide(prs, title, sub, tag)
    for i, (h_, rows, hc) in enumerate(blocks):
        x = 40 + (i % 2)*460
        y = 96 + (i // 2)*112
        cc = card(s, add, x, y, 440, 100, f"b49_{i}", hc)
        tt = add(MSO_SHAPE.RECTANGLE, x+14, y+8, 412, 22, f"b49t_{i}"); solid(tt)
        box(tt, [(h_, 11.5, True, LGREEN)], PP_ALIGN.LEFT)
        yy = y+34
        for r_ in rows:
            rb = add(MSO_SHAPE.RECTANGLE, x+14, yy, 412, 20, f"b49r_{i}_{yy}"); solid(rb)
            box(rb, [("· " + r_, 9.5, False, INK)], PP_ALIGN.LEFT)
            yy += 22
    nb = add(MSO_SHAPE.RECTANGLE, 40, 430, 900, 60, "p49n"); solid(nb, AMBER_T, AMBER, 0.5)
    box(nb, foot)
    return s, add
lichi_page(prs, "语义规范实例（上）：术语 · 动作 · 顺序", "荔枝虫害防治场景——规范如何落到条目", "总图集 49",
    [("术语复用规范", ["首选标签 + 替代标签（建立用规范）", "「蒂蛀虫」与「幼虫」共享「幼虫危害」特性", "同名词按上下文消解（害虫/天敌）"], "A8DFA0"),
     ("原子动作拆解", ["「虫情监测」→ 识别虫种 → 查询特征", "整流程拆解为可执行原子动作", "每步 CRUD：查询果（部位/世代）"], "6AC464"),
     ("动作顺序规则", ["先诊断后用药，顺序约束显式化", "异常顺序触发告警或回退", "流程编排 = 顺序 + 条件分支"], "00B900"),
     ("层级与边界", ["对象层级：部位 · 发生世代划分", "不同层级语义边界界定避免冲突", "跨层复用须声明约束关系"], "008B00")],
    [("上篇要点：术语统一（说什么）+ 动作拆解（做什么）+ 顺序约束（什么顺序）——语义规范前三类落地", 11, True, C("7A5C00")),
     ("实例锚点：当前温/湿度下蒂蛀虫风险评估 = 事实类语义 + 控制规则的组合查询", 10, False, GRAY)])
lichi_page(prs, "语义规范实例（下）：权限 · 禁忌 · 控制规则", "同一场景的硬约束——谁可做、什么不可做、何时触发", "总图集 50",
    [("角色权限划分", ["农户：可查询防治方案", "农技员：可修改防治方案", "农药经销商：按授权范围供货"], "A8DFA0"),
     ("操作限制", ["禁止农户自行编辑农药剂量", "越权操作在语义层直接拒绝", "操作限制随角色-资产关系声明"], "6AC464"),
     ("用药禁忌规则", ["花期禁止使用菊酯类药剂", "保护蜜蜂与天敌，按上下文消解", "禁忌规则挂接对象与时期条件"], "00B900"),
     ("核心控制规则", ["新梢幼虫 ≥0.3 头/梢 → 二龄高峰期喷药", "喷施杀虫剂 1～2 次（老熟之前）", "阈值触发 + 时机窗口双约束"], "008B00")],
    [("下篇要点：权限（谁）+ 禁忌（否）+ 控制规则（何时何度）——语义规范后几类把「安全」写进推理", 11, True, C("7A5C00")),
     ("对照上页：术语/动作/顺序管「做得对」，权限/禁忌/阈值管「不越界」", 10, False, GRAY)])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch5 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
