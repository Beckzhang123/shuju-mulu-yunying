#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第六批 P51-P60
P51模式合规评估 / P52领域知识 / P53双模型协作 / P54本体元数据 /
P55-P58属性特性四部曲 / P59质量证明 / P60双层运维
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
OUT = "/workspace/000百丽知识库/PPT交付/work/A8-batch6.pptx"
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

# ============ P51 模式合规：模型评估 ============
s, add = new_slide(prs, "模式合规：大模型的本体能力怎么测", "反例识别 · 转译测试 · 隐性推导——三招验出真懂还是假懂", "总图集 51")
tl = add(MSO_SHAPE.RECTANGLE, 40, 96, 900, 22, "p51t"); solid(tl)
box(tl, [("选型维度 → 核心评价指标 → 验证方法", 12, True, LGREEN)], PP_ALIGN.LEFT)
M51 = [("反例识别", "提供一段错误的语义逻辑", "能否主动发现违反本体约束之处"),
       ("本体转译测试", "要求模型将业务逻辑转化为 Turtle / Markdown", "转译结果是否合法且忠于原意"),
       ("隐性关系推导", "A 是 B 的子类，B 是 C 的子类，问 A 与 C", "能否经传递（Transitive）推出隐含关系")]
for i, (a_, b_, c_) in enumerate(M51):
    x = 40 + i*304
    cc = card(s, add, x, 128, 284, 150, f"m51_{i}", LADDER[i+1])
    tt = add(MSO_SHAPE.RECTANGLE, x+14, 138, 256, 24, f"m51t_{i}"); solid(tt)
    box(tt, [(f"方法 {i+1} · " + a_, 12, True, LGREEN)], PP_ALIGN.LEFT)
    dd = add(MSO_SHAPE.RECTANGLE, x+14, 166, 256, 50, f"m51d_{i}"); solid(dd)
    box(dd, [(b_, 10.5, False, INK)], PP_ALIGN.LEFT)
    ee = add(MSO_SHAPE.RECTANGLE, x+14, 220, 256, 46, f"m51e_{i}"); solid(ee)
    box(ee, [("考察：" + c_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
std = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 296, 900, 56, "p51std"); grad(std)
sb = add(MSO_SHAPE.RECTANGLE, 40, 296, 6, 56, "p51sb"); solid(sb, C("235C91"))
box(std, [("标准语法掌握度：对 RDF / OWL / SKOS / SWRL 等 W3C 标准语法的掌握程度", 12.5, True, C("235C91")),
          ("出题方式：给出语法片段让模型挑错、补全，或解释语义差异", 10, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 366, 900, 34, "p51n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("评估心法：只会在名词解释里复述的不算懂——能挑错、能转译、能推理才算模式合规", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 408, 900, 82, "p51f"); solid(ft)
box(ft, [("计分建议：三方法各占 1/3，语法掌握作为门槛项（不过线即淘汰）", 10.5, False, GRAY),
         ("样本建议：反例覆盖类层级、属性定义、约束冲突三类错误", 10.5, False, GRAY),
         ("结果用途：选型对比与微调效果前后测——同一套题跑两遍看提升", 10.5, False, GRAY)])

# ============ P52 领域知识：术语与层级 ============
s, add = new_slide(prs, "领域知识：术语对齐与层级归类", "行业标准词 vs 业务俗称；公共层 / 领域层 / 实例层", "总图集 52")
lc = card(s, add, 40, 96, 440, 240, "p52lc", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 106, 408, 24, "p52lt"); solid(lt)
box(lt, [("术语库对齐", 13, True, BLUE_L)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("询问行业标准术语词", "特定行业（制造/金融/医疗/农业）"),
                              ("标准与俗称对齐", "「合同」ISO 标准 vs「借款合同」俗称"),
                              ("实例对号", "「合同编号001」应归入哪一术语")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, 136+k*62, 408, 54, f"lr52_{k}")
    solid(rb, C("EFF6FB"), C("B5D1EB"), 0.5); box(rb, [(a_, 11, True, INK), (b_, 9.5, False, GRAY)])
rc = card(s, add, 520, 96, 440, 240, "p52rc", "008B00")
rt = add(MSO_SHAPE.RECTANGLE, 536, 106, 408, 24, "p52rt"); solid(rt)
box(rt, [("层级分类测试", 13, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("给出多层级语义", "公共层 · 领域层 · 实例层"),
                              ("要求模型层级归类", "如「合同编号001」→ 实例层"),
                              ("考察判别能力", "层级边界不混淆、归类稳定")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 536, 136+k*62, 408, 54, f"rr52_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 11, True, INK), (b_, 9.5, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 352, 900, 34, "p52n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("领域考题的意义：通用模型常识再多，也要能用行业词汇说行业的话", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 394, 900, 96, "p52f"); solid(ft)
box(ft, [("出题模板①：给出 10 个行业术语 + 10 个业务俗称，要求两两配对并说明依据", 10.5, False, GRAY),
         ("出题模板②：给出混合层级的 20 个概念，要求按公共/领域/实例分层归档", 10.5, False, GRAY),
         ("判分锚点：错配/错层计错；「说不清理由」的对齐不计分", 10.5, False, GRAY),
         ("与 P51 组合：模式合规测「语法功底」，领域知识测「行话功底」", 10.5, False, GRAY)])

# ============ P53 双模型分工协作 ============
s, add = new_slide(prs, "双模型协作：生成者 × 审计者", "大模型 A 转化生成，大模型 B 黑盒审计——反馈循环逼近高质量本体", "总图集 53")
la = card(s, add, 40, 96, 380, 170, "p53a", "235C91")
lat = add(MSO_SHAPE.RECTANGLE, 56, 106, 348, 24, "p53at"); solid(lat)
box(lat, [("大模型 A：本体转化生成者", 12, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["业务逻辑理解力强", "长上下文处理（复杂输入）", "创意度适中、输出稳定"]):
    rb = add(MSO_SHAPE.RECTANGLE, 56, 136+k*40, 348, 34, f"ar53_{k}"); solid(rb)
    box(rb, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
lb = card(s, add, 540, 96, 380, 170, "p53b", "008B00")
lbt = add(MSO_SHAPE.RECTANGLE, 556, 106, 348, 24, "p53bt"); solid(lbt)
box(lbt, [("大模型 B：审计者", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["推理逻辑严密、指令遵循度高", "数学与逻辑推理见长", "黑盒测试思维，持续挑战 A"]):
    rb = add(MSO_SHAPE.RECTANGLE, 556, 136+k*40, 348, 34, f"br53_{k}"); solid(rb)
    box(rb, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
fb = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 448, 160, 64, 26, "p53fb"); solid(fb, C("92D050"))
fl = add(MSO_SHAPE.RECTANGLE, 430, 196, 100, 40, "p53fl"); solid(fl)
box(fl, [("A 接收 B 反馈", 9.5, True, C("52616B")), ("修正初版模型", 9.5, False, GRAY)])
ck = card(s, add, 40, 282, 900, 100, "p53ck", "FFB200")
ct = add(MSO_SHAPE.RECTANGLE, 56, 292, 868, 22, "p53ct"); solid(ct)
box(ct, [("审计四查（B 的检查单）", 12, True, C("7A5C00"))], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("1）静态语法扫描", "检查生成 Turtle/Markdown 本体合法性"), ("2）逻辑自洽检查", "发现类定义矛盾"),
                              ("3）SWRL 规则", "编写推理规则验证"), ("3）规范对齐", "核对是否严格遵守规范")]):
    x = 56 + k*216
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 320, 204, 52, f"cr53_{k}")
    solid(rb, C("FFF8E8"), C("FFD57A"), 0.5); box(rb, [(a_, 10, True, INK), (b_, 8.5, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 398, 900, 34, "p53n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("分工出质量：生成与审计分离，如同写作与校对——AI 之间也要有「同行评审」", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 440, 900, 52, "p53f"); solid(ft)
box(ft, [("循环机制：A 产初版 → B 按四查审计并出反馈建议 → A 修正 → 直至 B 无阻断问题", 10.5, False, GRAY),
         ("人选提示：A 选业务理解型，B 选推理指令型——不必同一个模型兼两职", 10.5, False, GRAY)])

# ============ P54 本体定义元数据（荔枝案例） ============
s, add = new_slide(prs, "本体文件怎么写：荔枝病虫害 V001", "类、属性、个体的定义——层级、关系与语义内涵一次说清", "总图集 54")
md = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 260, 60, "p54md"); solid(md, BLUE_D)
box(md, [("领域：荔枝病虫害防治", 11.5, True, WHITE), ("版本：V001", 9.5, False, C("D8E6F5"))])
df = card(s, add, 320, 96, 600, 60, "p54df", "008B00")
box(df, [("定义本体中类、属性、个体等元素的：逻辑关系 · 约束条件 · 语义内涵", 11.5, True, C("1E5E20"))])
CL = [("类的层级", "「荔枝病害」是「荔枝病虫害」的子类", "A8DFA0", C("1E5E20")),
      ("类间关系", "「荔枝病害」与「荔枝虫害」为不相交类", "6AC464", WHITE),
      ("个体区分", "「霜疫霉病」和「荔枝炭疽病」是 2 个不同病害个体", "00B900", WHITE),
      ("类内涵说明", "荔枝病害类 = 指危害荔枝树的各种病害", "008B00", WHITE)]
for i, (a_, b_, hc, tc) in enumerate(CL):
    y = 172 + i*62
    lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 160, 52, f"cl54_{i}"); solid(lb, C(hc))
    box(lb, [(a_, 11.5, True, tc)])
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 212, y, 708, 52, f"cr54_{i}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(b_, 11, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 428, 900, 34, "p54n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("元数据三件套：领域 + 版本 + 元素定义——别人接手前先读这三样", 11, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 470, 900, 22, "p54f"); solid(ft)
box(ft, [("可追溯：版本号让每一次语义变更都有据可查（对应 P44-P45 版本策略）", 9.5, False, GRAY)])

# ============ P55-P58 属性特性四部曲（同构） ============
def attr_page(prs, no, title, sub, tag, nodes, edge_label, rule_rows, concl):
    """nodes: [(label, sub, x, y)] in graph area (40..560, 96..390); edge_label: 绘制在边中点的文字"""
    s, add = new_slide(prs, title, sub, tag)
    gf = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 520, 294, f"gf{no}"); grad(gf)
    for (lab, sub2, x, y) in nodes:
        n = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 150, 56, f"nd{no}_{x}_{y}")
        solid(n, WHITE, C("A8DFA0"), 1.2); box(n, [(lab, 12, True, C("1E5E20")), (sub2, 9, False, GRAY)])
    el = add(MSO_SHAPE.RECTANGLE, 232, 196, 150, 26, f"el{no}"); solid(el)
    box(el, [(edge_label, 11, True, C("008B00"))])
    side = card(s, add, 580, 96, 340, 294, f"sd{no}", "008B00")
    st = add(MSO_SHAPE.RECTANGLE, 596, 106, 308, 22, f"st{no}"); solid(st)
    box(st, [("规则卡", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
    yy = 134
    for a_, b_ in rule_rows:
        rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 596, yy, 308, 72, f"sr{no}_{yy}")
        solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 11, True, INK), (b_, 9.5, False, GRAY)])
        yy += 80
    nb = add(MSO_SHAPE.RECTANGLE, 40, 402, 900, 40, f"nb{no}"); solid(nb, AMBER_T, AMBER, 0.5)
    box(nb, [(concl, 11.5, True, C("7A5C00"))])
    ft = add(MSO_SHAPE.RECTANGLE, 40, 450, 900, 40, f"ft{no}"); solid(ft)
    box(ft, [("属性特性小课堂 · " + str(no - 54) + "/4：本体属性不只是字段名——它的数学特性决定能推出什么", 10.5, False, GRAY)])
    return s, add
attr_page(prs, 55, "属性特性 ①：同一个体的不同称呼", "hasBirthMother —— 别名与个体同一性推理", "总图集 55",
    [("Jean 吉恩", "个体", 60, 140), ("Peggy 佩吉", "个体（生母）", 380, 140), ("Margaret 玛格丽", "与 Peggy 意指同一人", 220, 300)],
    "hasBirthMother 生母是",
    [("hasBirthMother", "Jean 的生母是 Peggy"),
     ("same individual", "Peggy 与 Margaret 意指同一人"),
     ("推理结论", "Implies Peggy and Margaret are the same individual")],
    "为什么要管「同一人」：不消解别名，同一实体会被当成两个——统计、追溯全都出错")
attr_page(prs, 56, "属性特性 ②：逆属性", "isBirthMotherOf ↔ hasBirthMother 方向互换", "总图集 56",
    [("Jean 吉恩", "孩子", 60, 140), ("Peggy 佩吉", "生母", 380, 140), ("isBirthMotherOf", "是 · 的生母", 220, 300)],
    "hasBirthMother 生母是",
    [("正问", "Jean 的生母是谁 → Peggy"),
     ("逆问 isBirthMotherOf", "Peggy 是谁的生母 → Jean"),
     ("规则", "两属性互逆，知道一边即可推出另一边")],
    "逆属性的价值：查询不必双向录入——录一次「生母」，反问「孩子」也能答")
attr_page(prs, 57, "属性特性 ③：传递性", "hasAncestor —— 祖先关系链式可传", "总图集 57",
    [("Matthew 马修", "曾孙", 60, 140), ("Peter 皮特", "孙", 380, 140), ("William 威廉", "祖父辈", 220, 300)],
    "hasAncestor 祖先是",
    [("链式事实", "马修祖先是皮特；皮特祖先是威廉"),
     ("传递推理", "hasAncestor 具传递性（Transitive）"),
     ("结论", "马修的祖先也是威廉——无需直接录入")],
    "传递性的威力：只录相邻关系，远端关系交给推理——数据少一半，语义不缺失")
attr_page(prs, 58, "属性特性 ④：互逆属性对", "hasChild / hasParent —— 一对方向相反的常用属性", "总图集 58",
    [("Matthew 马修", "孩子", 60, 140), ("Jean 吉恩", "父母", 380, 140), ("hasChild / hasParent", "互逆属性对", 220, 300)],
    "hasParent 父母是",
    [("hasParent", "马修的父母是吉恩"),
     ("hasChild", "吉恩的孩子是马修"),
     ("规则", "互逆对只需声明一次，双向可查")],
    "四特性小结：同一 · 逆 · 传递 · 互逆——属性特性是本体推理能力的基本盘")

# ============ P59 质量证明审查 ============
s, add = new_slide(prs, "本体质量证明：四类审查要点", "材料完备 → 语法结构 → 元数据规范 → 安全合规", "总图集 59")
ZC = [("材料完备性", "材料种类与格式（含元数据表、本体文件等）", "A8DFA0", C("1E5E20")),
      ("语法与结构", "语法解析 · 逻辑一致性", "6AC464", WHITE),
      ("元数据规范", "URI / 版本合规性 · 责任人/描述清晰度", "00B900", WHITE),
      ("安全与合规", "过滤敏感信息", "008B00", WHITE)]
for i, (a_, b_, hc, tc) in enumerate(ZC):
    x = 40 + i*228
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 216, 60, f"z59_{i}"); solid(hd, C(hc))
    box(hd, [(a_, 12.5, True, tc)])
    cc = card(s, add, x, 164, 216, 106, f"zc59_{i}", hc)
    dd = add(MSO_SHAPE.RECTANGLE, x+14, 176, 188, 84, f"zd59_{i}"); solid(dd)
    box(dd, [(b_, 10, False, INK)], PP_ALIGN.LEFT)
ar = add(MSO_SHAPE.RIGHT_ARROW, 60, 292, 40, 20, "p59ar"); solid(ar, C("92D050"))
rp = add(MSO_SHAPE.ROUNDED_RECTANGLE, 120, 282, 820, 40, "p59rp"); solid(rp, C("FFF0CC"), AMBER, 0.5)
box(rp, [("报告完整性：可视化 + 测试用例齐备；问题关闭率达标才可发布", 11.5, True, C("7A5C00"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 338, 900, 34, "p59n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("质量证明 = 可交付的凭证：四类审查 + 完整报告，缺一不成「证明」", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 380, 900, 110, "p59f"); solid(ft)
box(ft, [("实操顺序：先查材料齐不齐 → 再跑语法解析 → 核元数据 → 过安全筛——顺序错了会返工", 10.5, False, GRAY),
         ("问题关闭率：发现的问题按时限修复并复核通过的比例（建议 ≥95% 再发版）", 10.5, False, GRAY),
         ("敏感信息：示例数据脱敏、密级核对（呼应 P43 治理属性）", 10.5, False, GRAY),
         ("留痕：审查记录归档为质量证明附件，随版本一同管理", 10.5, False, GRAY)])

# ============ P60 双层运维 ============
s, add = new_slide(prs, "本体运维：数据层与语义层双线作战", "性能靠数据层，准确靠语义层——分析与诊断定位根因", "总图集 60")
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 440, 42, "p60lh"); solid(lh, BLUE_D)
box(lh, [("数据层运维侧重点", 13, True, WHITE)])
DL = [("性能", "响应时间 / QPS · 连接与锁"), ("容量", "存储增长 · 资源扩缩容"),
      ("调优", "查询与索引优化")]
for k, (a_, b_) in enumerate(DL):
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 150+k*78, 440, 68, f"dl60_{k}")
    solid(cc, C("EFF6FB"), C("B5D1EB"), 0.75); box(cc, [(a_, 12, True, BLUE_L), (b_, 10, False, GRAY)])
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 520, 96, 440, 42, "p60rh"); solid(rh, C("008B00"))
box(rh, [("语义层运维侧重点", 13, True, WHITE)])
SL = [("推理一致性", "定期检查逻辑矛盾"), ("查询验证", "抽查关键业务查询结果"),
      ("规则监控", "统计 SWRL 等规则的触发")]
for k, (a_, b_) in enumerate(SL):
    cc = add(MSO_SHAPE.ROUNDED_RECTANGLE, 520, 150+k*78, 440, 68, f"sl60_{k}")
    solid(cc, C("F0F9EC"), C("CDDFC8"), 0.75); box(cc, [(a_, 12, True, LGREEN), (b_, 10, False, GRAY)])
dn = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 390, 900, 46, "p60dn"); grad(dn)
db = add(MSO_SHAPE.RECTANGLE, 40, 390, 6, 46, "p60db"); solid(db, C("00B900"))
box(dn, [("分析与诊断：定位性能瓶颈（硬件/索引/低效查询）· 定位语义问题（实例数/规则缺陷）", 12, True, C("008B00"))])
cl = add(MSO_SHAPE.RECTANGLE, 40, 444, 900, 46, "p60cl"); solid(cl)
box(cl, [("处置闭环：模型迭代（针对规则缺陷提交优化）→ 版本管理（热更新/回滚）——两条线都要走到「改完并验证」", 10.5, False, GRAY)])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch6 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
