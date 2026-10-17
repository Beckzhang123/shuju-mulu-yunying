#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第七批 P61-P70
P61指标盘 / P62五组件检测 / P63利用率价值 / P64防控实例网 / P65可视化选型 /
P66昆虫实例 / P67合同付款本体 / P68范式对比 / P69检索双法 / P70Prompt嵌入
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
OUT = "/workspace/000百丽知识库/PPT交付/work/A9-batch7.pptx"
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

# ============ P61 语义层核心指标盘 ============
s, add = new_slide(prs, "语义层核心指标：六盏健康灯", "查询性能 · 可用性 · 容量 · 逻辑健康 · 业务适配 · 异常发现", "总图集 61")
IDX = [("查询性能", "P95 延迟 ≤ 1 秒，QPS 达标", "A8DFA0"),
       ("服务可用性", "SLA ≥ 99.9%", "6AC464"),
       ("容量健康度", "磁盘使用率 ≤ 80%", "00B900"),
       ("逻辑健康度", "推理一致性检查 100% 通过", "008B00"),
       ("业务适配率", "核心查询结果准确率 ≥ 99.5%", "235C91"),
       ("异常发现及时率", "≥ 99%（10 分钟内预警）", "006D00")]
for i, (a_, b_, hc) in enumerate(IDX):
    x = 40 + (i % 3)*304
    y = 96 + (i // 3)*118
    cc = card(s, add, x, y, 284, 106, f"ix61_{i}", hc)
    box(cc, [(a_, 13, True, C("008B00") if hc not in ("235C91",) else BLUE_L), (b_, 11.5, True, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 338, 900, 34, "p61n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("第六盏灯：监控核心资产访问量，避免突降为 0——掉到零往往比慢更危险", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 380, 900, 110, "p61f"); solid(ft)
box(ft, [("看板建议：六指标同屏 + 红黄绿三色——绿灯也要看得见趋势（容量缓涨最易被忽视）", 10.5, False, GRAY),
         ("告警分级：SLA/一致性破线 = P0 立即处置；容量超线 = P1 限期内扩容", 10.5, False, GRAY),
         ("与 P60 呼应：数据层看性能容量，语义层看逻辑与适配——两页指标合成完整运维视图", 10.5, False, GRAY),
         ("复核节奏：准确率与一致性按周期抽检，不靠单次全量", 10.5, False, GRAY)])

# ============ P62 五类本体组件质量检测 ============
s, add = new_slide(prs, "五类本体组件：各自怎么测质量", "OWL/RDF · SKOS · SWRL · ODRL · Events——一类一策", "总图集 62")
D62 = [("OWL / RDF", "确保模型符合语法", "解析校验 + 结构合法性扫描"),
       ("SKOS 概念", "确保术语系统一致", "检测同义词环中的概念是否真正等价"),
       ("SWRL 规则", "确保业务规则无逻辑冲突", "模拟不同前件组合，检测规则集是否矛盾"),
       ("ODRL 权限", "确保权限策略无冲突", "分析不同策略应用于同一资源时的行为"),
       ("Events 事件", "确保事件驱动规则正确", "检查事件触发条件与状态转换")]
for k, (a_, b_, c_) in enumerate(D62):
    y = 96 + k*62
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 190, 52, f"d62_{k}")
    solid(d, C(LADDER[min(k+1, 4)])); box(d, [(a_, 11.5, True, C("1E5E20") if k == 0 else WHITE)])
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 242, y, 330, 52, f"r62_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(b_, 10.5, True, INK)])
    cb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 584, y, 356, 52, f"c62_{k}")
    solid(cb, C("EFF6FB"), C("B5D1EB"), 0.5); box(cb, [("检测法：" + c_, 9.5, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 414, 900, 34, "p62n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("一类一策：语法靠解析、术语靠等价检测、规则靠前件模拟、权限靠冲突分析、事件靠状态核查", 11, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 456, 900, 36, "p62f"); solid(ft)
box(ft, [("补充维度：流程模型与底层本体的一致性——流程引用的类/属性必须真实存在于本体层", 10.5, False, GRAY)])

# ============ P63 资产利用率与业务价值 ============
s, add = new_slide(prs, "本体资产用得好不好：利用率与价值指标", "从查了多少次，到养活了多少业务", "总图集 63")
h1 = add(MSO_SHAPE.RECTANGLE, 40, 96, 260, 36, "p63h1"); solid(h1, C("008B00"))
box(h1, [("指标类别", 12.5, True, WHITE)])
h2 = add(MSO_SHAPE.RECTANGLE, 320, 96, 620, 36, "p63h2"); solid(h2, C("008B00"))
box(h2, [("具体指标示例", 12.5, True, WHITE)])
R63 = [("资产利用率", ["日均查询量", "活跃命名图数量及占比"]),
       ("业务价值", ["关联业务系统数量", "基于本体的应用场景数量", "业务方满意度调查得分"])]
y = 144
for a_, rows in R63:
    hh = 40 + len(rows)*34
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 260, hh, f"d63_{a_[:2]}")
    solid(d, C("F1F5F8"), None); box(d, [(a_, 12.5, True, BLUE_L)])
    for k, r_ in enumerate(rows):
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 320, y+k*34, 620, 30, f"r63_{k}_{y}")
        solid(rb, C("EFF9EC"), C("CDDFC8"), 0.5); box(rb, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
    y += hh + 14
nb = add(MSO_SHAPE.RECTANGLE, 40, 356, 900, 34, "p63n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("价值度量三问：谁在用（系统数）？用在哪（场景数）？用得爽不爽（满意度）", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 398, 900, 92, "p63f"); solid(ft)
box(ft, [("读数姿势：日均查询量看趋势不看绝对值——与业务高峰对齐才健康", 10.5, False, GRAY),
         ("命名图占比：长期不活跃的图要审——是没价值，还是没人知道（推广问题）", 10.5, False, GRAY),
         ("满意度调查：建议半年一次，问卷 + 访谈结合，避免只看打分", 10.5, False, GRAY)])

# ============ P64 荔枝防控实例网 ============
s, add = new_slide(prs, "实例网：荔枝霜疫霉病怎么防", "病害 → 防治方法 → 推荐农药——本体实例间的语义连接", "总图集 64")
hub = add(MSO_SHAPE.OVAL, 400, 108, 160, 84, "p64hub"); solid(hub, C("00B900"))
box(hub, [("荔枝霜疫霉病", 13, True, WHITE), ("病害 · 实例", 9, False, C("E8F6E3"))])
for i, (a_, b_, x, y) in enumerate([("防治方法", "化学防治", 60, 110), ("生育期约束", "花蕾发育期实例", 60, 240),
                                     ("防控服务", "植保作业", 700, 110), ("角色", "农户 / 农技员", 700, 240)]):
    n = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 190, 64, f"n64_{i}")
    solid(n, C("F0F9EC"), C("A8DFA0"), 1.0); box(n, [(a_, 11.5, True, C("1E5E20")), (b_, 9.5, False, GRAY)])
    if x < 300 and y < 200:
        right_arrow(s, add, 258, y+22, 130, 18, f"na64_{i}", C("92D050"))
    elif x > 300 and y < 200:
        la = add(MSO_SHAPE.LEFT_ARROW, 570, y+22, 110, 18, f"na64_{i}"); solid(la, C("92D050"))
    elif x < 300:
        up = add(MSO_SHAPE.UP_ARROW, 140, 196, 18, 38, f"na64_{i}"); solid(up, C("92D050"))
    else:
        up2 = add(MSO_SHAPE.UP_ARROW, 786, 196, 18, 38, f"na64_{i}"); solid(up2, C("92D050"))
tt = add(MSO_SHAPE.RECTANGLE, 300, 330, 400, 22, "p64tt"); solid(tt)
box(tt, [("推荐农药（六种合剂实例）", 12, True, LGREEN)])
MED = ["吡唑醚菌酯·代森联", "精甲霜灵·代森锰锌", "氟吗啉·三乙膦酸铝", "甲霜灵·代森锰锌", "啶氧菌酯", "双酰菌胺"]
for k, m_ in enumerate(MED):
    x = 300 + (k % 3)*114
    y = 358 + (k // 3)*38
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 106, 32, f"md64_{k}")
    solid(b, C("FFF8E8"), C("FFD57A"), 0.5); box(b, [(m_, 8, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 444, 900, 30, "p64n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("实例网的意义：防治知识不再是文档段落，而是可查询、可推理的语义连接", 11, True, C("7A5C00"))])

# ============ P65 本体可视化选型 ============
s, add = new_slide(prs, "本体可视化：什么内容配什么图", "概念看力导向、层级看缩进树、规则看逻辑树——按内容选图式", "总图集 65")
V65 = [("核心概念 / 术语", "力导向图 · 环形布局图", "节点关系一目了然"),
       ("业务术语 · 资源描述", "缩进树 · 旭日图", "清晰展示类目层级"),
       ("分层约束", "层级图（公共/领域/实例）", "直观呈现三层划分"),
       ("属性详情（定义域/值域/类型）", "卡片式面板 · 表单", "聚焦单一对象的细节"),
       ("业务流程活动", "树状图（任务·顺序）", "流程步骤顺序可视"),
       ("业务控制规则（SWRL）", "逻辑树 · 决策表", "转成「如果-那么」呈现"),
       ("权限策略", "矩阵图 · 策略链", "角色-资产-权限三维")]
for k, (a_, b_, c_) in enumerate(V65):
    y = 96 + k*48
    d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 300, 40, f"v65d_{k}")
    solid(d, C(LADDER[min(k+1, 4)])); box(d, [(a_, 10, True, C("1E5E20") if k == 0 else WHITE)])
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 352, y, 260, 40, f"v65r_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(b_, 10.5, True, INK)])
    cb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 624, y, 316, 40, f"v65c_{k}")
    solid(cb, C("EFF6FB"), C("B5D1EB"), 0.5); box(cb, [("理由：" + c_, 9.5, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 440, 900, 30, "p65n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("选型铁律：先定要看什么内容，再选图——而不是先挑好看的图再塞内容", 11, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 478, 900, 14, "p65f"); solid(ft)
box(ft, [("评审提示：一张图只回答一个问题；要回答两个问题的，拆两张图", 9, False, GRAY)])

# ============ P66 昆虫本体实例（荔枝尺蠖） ============
s, add = new_slide(prs, "昆虫本体实例：type 与虫态", "拟小黄尺蛾的生活史——类归属与虫态关系的语义表达", "总图集 66")
cls = add(MSO_SHAPE.OVAL, 380, 120, 200, 80, "p66cls"); solid(cls, C("00B900"))
box(cls, [("昆虫（类）", 14, True, WHITE), ("type 归属目标", 9, False, C("E8F6E3"))])
INS = [("拟小黄尺蛾成虫", "成虫实例", 60, 130), ("尺卵", "卵实例", 60, 230), ("团角卷叶蛾", "近缘种实例", 60, 330),
       ("尺蛾成虫", "成虫（泛指）", 700, 130), ("虫态链", "卵→幼虫→蛹→成虫", 700, 230)]
for i, (a_, b_, x, y) in enumerate(INS):
    n = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 210, 64, f"n66_{i}")
    solid(n, C("F0F9EC"), C("A8DFA0"), 1.0); box(n, [(a_, 11.5, True, C("1E5E20")), (b_, 9, False, GRAY)])
la = add(MSO_SHAPE.LEFT_ARROW, 282, 152, 88, 16, "p66la"); solid(la, C("92D050"))
lb = add(MSO_SHAPE.LEFT_ARROW, 282, 252, 88, 16, "p66lb"); solid(lb, C("92D050"))
lc_ = add(MSO_SHAPE.LEFT_ARROW, 282, 352, 88, 16, "p66lc"); solid(lc_, C("92D050"))
ra = add(MSO_SHAPE.RIGHT_ARROW, 600, 152, 88, 16, "p66ra"); solid(ra, C("92D050"))
rb = add(MSO_SHAPE.RIGHT_ARROW, 600, 252, 88, 16, "p66rb"); solid(rb, C("92D050"))
tl = add(MSO_SHAPE.RECTANGLE, 296, 96, 368, 20, "p66tl"); solid(tl)
box(tl, [("边类型：type（是什么）· 具有虫态（处于什么阶段）", 10.5, True, LGREEN)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 414, 900, 34, "p66n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("两种边别混用：type 答「属于哪类」，虫态答「处于哪步」——一字之差，推理结果两样", 11, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 456, 900, 36, "p66f"); solid(ft)
box(ft, [("应用示例：查「当前有卵期的果园」→ 沿虫态边预警最佳防治窗口（卵孵化初期）", 10.5, False, GRAY)])

# ============ P67 合同付款本体 ============
s, add = new_slide(prs, "合同付款本体：事实-事理-动作贯通", "AI Agent 读得懂的付款条款——从合同到预付款的语义链", "总图集 67")
lc = card(s, add, 40, 96, 440, 250, "p67lc", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 106, 408, 24, "p67lt"); solid(lt)
box(lt, [("语义链（合同域）", 12.5, True, BLUE_L)], PP_ALIGN.LEFT)
CH = [("合同", "包含付款条款"), ("付款条款", "定义预付款规则"), ("预付款", "比例/时点/条件")]
for k, (a_, b_) in enumerate(CH):
    y = 140 + k*66
    n = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, y, 180, 52, f"ch67_{k}")
    solid(n, C("EFF6FB"), C("B5D1EB"), 0.9); box(n, [(a_, 12, True, INK)])
    d = add(MSO_SHAPE.RECTANGLE, 244, y+16, 220, 20, f"cd67_{k}"); solid(d)
    box(d, [(b_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
    if k < 2: down_arrow(s, add, 138, y+53, 14, 11, f"ca67_{k}", C("A8DFA0"))
rc = card(s, add, 520, 96, 440, 250, "p67rc", "008B00")
rt = add(MSO_SHAPE.RECTANGLE, 536, 106, 408, 24, "p67rt"); solid(rt)
box(rt, [("建模四要素", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("来源", "制度文件 · 业务共识"), ("领域", "合同管理域"),
                              ("实例", "具体合同的付款记录"), ("逻辑", "条款间的推导规则")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 536, 140+k*50, 408, 42, f"r67_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_ + "：" + b_, 10.5, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 362, 900, 34, "p67n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("贯通的价值：条款歧义在建模时消灭——「预付款」在人和 AI 眼里是同一个意思", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 404, 900, 88, "p67f"); solid(ft)
box(ft, [("Agent 应用：读合同 → 抽取条款实例 → 触发付款检查动作（条件满足才放行）", 10.5, False, GRAY),
         ("避免理解歧义：金额口径、时点定义统一在 ontology，Agent 不再各猜各的", 10.5, False, GRAY),
         ("落地提示：先建最小闭环（合同-付款两类），再扩展违约金、质保金等条款", 10.5, False, GRAY)])

# ============ P68 对齐范式 A：固定映射 vs 自主推理 ============
s, add = new_slide(prs, "对齐范式（上）：固定映射 vs 自主推理", "固化场景求快，模糊意图求活——两种范式各守一段", "总图集 68")
lp = card(s, add, 40, 100, 440, 280, "p68l", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 110, 408, 24, "p68lt"); solid(lt)
box(lt, [("直接固定映射", 13, True, BLUE_L)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("优势", "实现简单 · 响应迅速"), ("适用场景", "功能高度固化的场景"),
                              ("局限性", "灵活性差：本体更新需人工重新编排"), ("局限补充", "规则依赖专家经验，难覆盖模糊意图")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, 142+k*58, 408, 50, f"l68_{k}")
    solid(rb, C("EFF6FB"), C("B5D1EB"), 0.5); box(rb, [(a_, 10.5, True, INK), (b_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
rp = card(s, add, 520, 100, 440, 280, "p68r", "008B00")
rt = add(MSO_SHAPE.RECTANGLE, 536, 110, 408, 24, "p68rt"); solid(rt)
box(rt, [("本体层自主推理", 13, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("优势", "无须预设规则，可处理复杂意图"), ("适用场景", "意图多变 · 长尾场景"),
                              ("价值", "减少本体冗余，提升场景适配"), ("要求", "对本体质量与 Agent 能力要求高")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 536, 142+k*58, 408, 50, f"r68_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 10.5, True, INK), (b_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 396, 900, 44, "p68n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("选型口诀：流程稳如钟用固定映射，需求长草用自主推理——多数企业两者混用", 11.5, True, C("7A5C00")),
         ("系列导航：固定映射 / 自主推理（本页）→ 图检索 · 向量检索 → Prompt 嵌入 → 数据增训", 9.5, False, GRAY)])

# ============ P69 检索双法：图数据库 vs 图向量库 ============
s, add = new_slide(prs, "对齐范式（中）：图检索 × 向量检索", "精确可解释走图库，模糊快速走向量库——互补而非互替", "总图集 69")
lp = card(s, add, 40, 100, 440, 280, "p69l", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 110, 408, 24, "p69lt"); solid(lt)
box(lt, [("图数据库检索", 13, True, BLUE_L)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("优势", "精确 · 可解释"), ("适用", "规则明确、逻辑强依赖的问题"),
                              ("局限", "需要编写查询语句（门槛）"), ("短板", "非结构化意图支持有限")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, 142+k*58, 408, 50, f"l69_{k}")
    solid(rb, C("EFF6FB"), C("B5D1EB"), 0.5); box(rb, [(a_, 10.5, True, INK), (b_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
rp = card(s, add, 520, 100, 440, 280, "p69r", "008B00")
rt = add(MSO_SHAPE.RECTANGLE, 536, 110, 408, 24, "p69rt"); solid(rt)
box(rt, [("图向量库检索", 13, TRUE_GREEN := True, LGREEN)])
for k, (a_, b_) in enumerate([("优势", "快速 · 支持模糊与自然语言"), ("适用", "意图模糊、需语义相似匹配"),
                              ("特点", "上下文敏感 · 时序感知"), ("组合", "与图库联用：先向量召回再图上求证")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 536, 142+k*58, 408, 50, f"r69_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 10.5, True, INK), (b_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 396, 900, 44, "p69n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("联用范式（主流）：向量库接住「人话」→ 图库负责「求证」——准确与灵活兼得", 11.5, True, C("7A5C00")),
         ("系列导航：固定映射 / 自主推理 → 图检索 · 向量检索（本页）→ Prompt 嵌入 → 数据增训", 9.5, False, GRAY)])

# ============ P70 Prompt 嵌入 ============
s, add = new_slide(prs, "对齐范式（下）：Prompt 嵌入——最推荐的主流方法", "无须训练、即挂即用，覆盖绝大多数场景", "总图集 70")
hero = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 100, 560, 60, "p70hero"); solid(hero, C("00B900"))
box(hero, [("Prompt 嵌入 ｜ 主流方法 · 最推荐 · 最实用", 14, True, WHITE)])
for k, (a_, b_) in enumerate([("无须训练", "嵌入即可用，模型零改动"), ("覆盖面广", "覆盖绝大多数场景"),
                              ("适用", "高频、标准化任务效果最佳"), ("迭代", "效果提升靠多轮调整提示词")]):
    x = 40 + (k % 2)*288
    y = 178 + (k // 2)*88
    cc = card(s, add, x, y, 272, 76, f"p70_{k}", LADDER[min(k+1, 4)])
    box(cc, [(a_, 12, True, C("1E5E20") if k == 0 else WHITE), (b_, 10, False, GRAY if k == 0 else C("E8F6E3"))])
side = card(s, add, 624, 100, 336, 244, "p70side", "235C91")
st = add(MSO_SHAPE.RECTANGLE, 640, 110, 304, 22, "p70st"); solid(st)
box(st, [("定位与建议", 12, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["首选方法：任务一致性高、成本低", "通用模型直接可用，无须专用 AI",
                        "注意：提示词也需要版本管理", "进阶：与 RAG 组合效果更稳"]):
    rb = add(MSO_SHAPE.RECTANGLE, 640, 138+k*50, 304, 44, f"sr70_{k}"); solid(rb)
    box(rb, [("· " + r_, 10, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 360, 900, 34, "p70n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("一句话定位：会写提示词就能用本体——把门槛降到业务人员够得着", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 402, 900, 90, "p70f"); solid(ft)
box(ft, [("用法示例：把本体片段（类+关键属性）注入系统提示词，模型按定义回答业务问题", 10.5, False, GRAY),
         ("系列导航：固定映射 / 自主推理 → 图检索 · 向量检索 → Prompt 嵌入（本页）→ 数据增训", 10.5, False, GRAY),
         ("下页预告：数据增训嵌入——标注数据稀缺时的补充手段", 10.5, False, GRAY)])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch7 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
