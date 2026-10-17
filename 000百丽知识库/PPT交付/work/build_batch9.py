#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第九批 P81-P90
P81荔枝框架 / P82猪瘟防治 / P83识别对照 / P84防治对照 / P85对比① /
P86对比② / P87系统实拍 / P88春耕统筹 / P89水稻矩阵 / P90荔枝体系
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
OUT = "/workspace/000百丽知识库/PPT交付/work/B2-batch9.pptx"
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

# ============ P81 荔枝 AI Agent 框架 ============
s, add = new_slide(prs, "AI+荔枝：四 Agent 协同的植保框架", "理解任务 → 规划步骤 → 交互协作 → 动态调整", "总图集 81")
FW = ["理解任务", "规划步骤", "交互协作", "动态调整"]
for i, f_ in enumerate(FW):
    x = 40 + i*176
    hd = add(MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, x, 96, 172, 38, f"fw81_{i}")
    solid(hd, C(LADDER[i])); box(hd, [(f_, 10.5, True, C("1E5E20") if i == 0 else WHITE)])
for x_ in (120, 296, 472, 648, 824):
    down_arrow(s, add, x_, 138, 16, 12, f"da81_{x_}", C("A8DFA0"))
AG81 = [("风险预警 Agent", "虫害/病害/气象风险"), ("生长调控 Agent", "物候与梢期管控"),
        ("防治方案 Agent", "用药与时机推荐"), ("安全审查 Agent", "剂量与禁忌把关")]
for k, (a_, b_) in enumerate(AG81):
    x = 40 + k*228
    cc = card(s, add, x, 156, 216, 84, f"ag81_{k}", LADDER[min(k+1, 4)])
    box(cc, [(a_, 11.5, True, C("008B00")), (b_, 9.5, False, GRAY)])
for x_ in (148, 376, 604, 832):
    down_arrow(s, add, x_, 244, 16, 12, f"db81_{x_}", C("6AC464"))
base = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 262, 900, 58, "p81base"); grad(base)
bb = add(MSO_SHAPE.RECTANGLE, 40, 262, 6, 58, "p81bb"); solid(bb, C("008B00"))
box(base, [("底座：荔枝业务本体模型（事实-事理-动作）＋ 土壤墒情数据 ＋ 水肥一体化系统", 12, True, C("008B00")),
           ("「12 月杀控冬梢 · 2～3 月杀菌剂 · 荔枝萌动」等农时规则均承载于本体", 9.5, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 336, 900, 34, "p81n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("框架要点：四 Agent 各管一段风险，本体统一供给语义——框架是通用骨架，本体是荔枝味道", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 378, 900, 114, "p81f"); solid(ft)
box(ft, [("运行方式：框架层负责任务理解与动态调整，业务 Agent 负责领域判断，底座负责任实数据供给", 10.5, False, GRAY),
         ("可复制性：换成柑橘/龙眼，只需替换本体模型与 Agent 领域词表，框架不动", 10.5, False, GRAY),
         ("与 P74 呼应：本页是运行支撑平台在荔枝场景的具体化实例", 10.5, False, GRAY)])

# ============ P82 猪瘟防治：乡村场景 ============
s, add = new_slide(prs, "从荔枝到猪瘟：同一套方法论换个领域", "村委办公室旁的防治决策——数据、资产、策略三段贯通", "总图集 82")
lc = card(s, add, 40, 96, 280, 280, "p82lc", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 106, 248, 24, "p82lt"); solid(lt)
box(lt, [("村数据源", 12, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["气候", "农田", "鱼塘 / 海洋牧场", "三资 / 三普 / 自然资源数据"]):
    rb = add(MSO_SHAPE.RECTANGLE, 56, 138+k*58, 248, 48, f"lr82_{k}"); solid(rb)
    box(rb, [("· " + r_, 10.5, False, INK)], PP_ALIGN.LEFT)
mc = card(s, add, 350, 96, 280, 280, "p82mc", "008B00")
mt = add(MSO_SHAPE.RECTANGLE, 366, 106, 248, 24, "p82mt"); solid(mt)
box(mt, [("资源 · 资产 · 资金", 12, True, LGREEN)])
for k, (a_, b_) in enumerate([("资源", "塘口、栏舍、设备"), ("资产", "存栏与在养台账"), ("资金", "补贴与保险账户")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 366, 138+k*78, 248, 66, f"mr82_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 11, True, INK), (b_, 9, False, GRAY)])
right_arrow(s, add, 324, 220, 22, 20, "p82a1", C("92D050"))
rc = card(s, add, 660, 96, 280, 280, "p82rc", "006D00")
rt = add(MSO_SHAPE.RECTANGLE, 676, 106, 248, 24, "p82rt"); solid(rt)
box(rt, [("猪瘟防治策略", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("症状观察", "食欲 · 体表发紫等"), ("隔离", "发现异常先隔离观察"),
                              ("扑杀掩埋", "确诊后防止扩散")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 676, 138+k*78, 248, 66, f"rr82_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 11, True, INK), (b_, 9, False, GRAY)])
right_arrow(s, add, 634, 220, 22, 20, "p82a2", C("92D050"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 390, 900, 34, "p82n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("迁移验证：本体+Agent 不绑定单一作物——换本体即换领域（荔枝 → 猪瘟防治）", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 432, 900, 60, "p82f"); solid(ft)
box(ft, [("场景要点：村级数据杂（塘口、三资台账）——先资源资产资金建模，再挂防治策略", 10.5, False, GRAY),
         ("策略链：观察 → 隔离 → 扑杀掩埋，每步触发条件显式写在事理本体", 10.5, False)])

# ============ P83 蒂蛀虫识别对照实验 ============
s, add = new_slide(prs, "本体增强识别：正反例对照实验", "同一张虫图，未用本体误判他种，使用本体精准识别", "总图集 83")
q = add(MSO_SHAPE.RECTANGLE, 40, 96, 900, 34, "p83q"); solid(q, AMBER_T, AMBER, 0.5)
box(q, [("实验问题：多模态大模型研判实时图片——「蒂蛀虫本体语义」能否提升研判精准性？", 11.5, True, C("7A5C00"))])
lp = card(s, add, 40, 142, 440, 200, "p83l", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 152, 408, 24, "p83lt"); solid(lt)
box(lt, [("① 未使用本体", 12.5, True, BLUE_L)])
lb1 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, 184, 408, 70, "p83lb1")
solid(lb1, C("EFF6FB"), C("B5D1EB"), 0.5); box(lb1, [("反例 ×", 12, True, C("B03A2E")), ("把「他种虫（一种模型）」误判为蒂蛀虫", 10, False, INK)])
lb2 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 56, 262, 408, 66, "p83lb2")
solid(lb2, C("F5F5F5"), C("D0D0D0"), 0.5); box(lb2, [("其典型特征与蒂蛀虫完全不匹配", 10, False, GRAY)])
rp = card(s, add, 520, 142, 440, 200, "p83r", "008B00")
rt = add(MSO_SHAPE.RECTANGLE, 536, 152, 408, 24, "p83rt"); solid(rt)
box(rt, [("② 使用本体", 12.5, True, LGREEN)])
rb1 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 536, 184, 408, 70, "p83rb1")
solid(rb1, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb1, [("正例 ✓", 12, True, C("1E7A1E")), ("（蒂蛀虫能识别 ✓）按本体特征精准判定", 10, False, INK)])
rb2 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 536, 262, 408, 66, "p83rb2")
solid(rb2, C("F0F9EC"), C("A8DFA0"), 0.75); box(rb2, [("利用蒂蛀虫本体 + 正反样例验证", 10, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 356, 900, 34, "p83n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("结论：本体语义把「像不像」变成「是不是」——特征定义先于识别，误判率显著下降", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 398, 900, 94, "p83f"); solid(ft)
box(ft, [("实验留痕：时间 2022.05.05 15:50 ｜ 地点 高州市 ｜ 经纬度 21.844229°N, 110.9955°E", 10, False, GRAY),
         ("复现要点：正反样例集 + 本体特征清单是实验资产，随版本管理（呼应 P44）", 10, False, GRAY),
         ("边界提示：图像里没有虫体时，本体增强模型应输出「无法判定」而非硬猜（见 P87 实例）", 10, False)])

# ============ P84 防治问答对照 ============
s, add = new_slide(prs, "同一问题，两种答案：本体增强的防治问答", "花蕾期高温高湿如何防霜疫霉病——从「全量返回」到「精准方案」", "总图集 84")
q = add(MSO_SHAPE.RECTANGLE, 40, 96, 900, 34, "p84q"); solid(q, BLUE_D)
box(q, [("问题：花蕾发育期高温高湿天气，如何防治荔枝霜疫霉病？", 12.5, True, WHITE)])
lp = card(s, add, 40, 142, 440, 152, "p84l", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 152, 408, 24, "p84lt"); solid(lt)
box(lt, [("未使用本体", 12.5, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["1. 无法识别「高温高湿」的风险含义", "2. 返回所有农药，无论是否适合当前阶段"]):
    rb = add(MSO_SHAPE.RECTANGLE, 56, 182+k*52, 408, 46, f"lr84_{k}"); solid(rb)
    box(rb, [("· " + r_, 10, False, INK)], PP_ALIGN.LEFT)
rp = card(s, add, 520, 142, 440, 152, "p84r", "008B00")
rt = add(MSO_SHAPE.RECTANGLE, 536, 152, 408, 24, "p84rt"); solid(rt)
box(rt, [("使用本体", 12.5, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["1. 触发 SWRL 规则，自动产生高风险预警", "2. 按适用生长阶段筛选，仅推荐花蕾期适用农药"]):
    rb = add(MSO_SHAPE.RECTANGLE, 536, 182+k*52, 408, 46, f"rr84_{k}"); solid(rb)
    box(rb, [("· " + r_, 10, False)], PP_ALIGN.LEFT)
tl = add(MSO_SHAPE.RECTANGLE, 40, 310, 900, 22, "p84tl"); solid(tl)
box(tl, [("实施要点与注意事项", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("预防为主", "高温高湿是明确预警信号（符合规则即触发）"), ("化学防控", "核心药剂浓度约 600mg/kg 级别，按方案执行"),
                              ("农业管理", "剪过密枝叶改善通风透光，增强树势"), ("措施强化", "预防措施提前加码，雨前抢晴施药")]):
    x = 40 + k*228
    cc = card(s, add, x, 338, 216, 84, f"ip84_{k}", LADDER[min(k+1, 4)])
    box(cc, [(a_, 11.5, True, C("008B00")), (b_, 9, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 432, 900, 30, "p84n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("增强的本质：风险先识别、药品先过滤——答案从「资料堆」变成「方案单」", 11, True, C("7A5C00"))])

# ============ P85/P86 原生 vs 本体增强（同构姊妹页） ============
def versus_page(prs, title, sub, tag, dims, rows, foot):
    s, add = new_slide(prs, title, sub, tag)
    lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 260, 96, 320, 42, "lhv"); solid(lh, BLUE_D)
    box(lh, [("原生大模型", 13.5, True, WHITE)])
    rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 620, 96, 320, 42, "rhv"); solid(rh, C("008B00"))
    box(rh, [("本体增强 Agent 推理", 13.5, True, WHITE)])
    for k, (dim, lv, rv) in enumerate(dims):
        y = 152 + k*120
        d = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, y, 200, 108, f"dv_{k}")
        solid(d, C("F1F5F8"), None); box(d, [(dim, 12.5, True, BLUE_L)])
        lb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 260, y, 320, 108, f"lv_{k}")
        solid(lb, C("EFF6FB"), C("B5D1EB"), 0.5)
        yy = y+12
        for r_ in rows[k][0]:
            rb = add(MSO_SHAPE.RECTANGLE, 274, yy, 292, 40, f"lvr_{k}_{yy}"); solid(rb)
            box(rb, [("· " + r_, 9.5, False, INK)], PP_ALIGN.LEFT)
            yy += 44
        ar = right_arrow(s, add, 588, y+44, 24, 20, f"arv_{k}", C("92D050"))
        rb_ = add(MSO_SHAPE.ROUNDED_RECTANGLE, 620, y, 320, 108, f"rv_{k}")
        solid(rb_, C("EFF9EC"), C("CDDFC8"), 0.5)
        yy = y+12
        for r_ in rows[k][1]:
            b2 = add(MSO_SHAPE.RECTANGLE, 634, yy, 292, 40, f"rvr_{k}_{yy}"); solid(b2)
            box(b2, [("· " + r_, 9.5, False, INK)], PP_ALIGN.LEFT)
            yy += 44
    nb = add(MSO_SHAPE.RECTANGLE, 40, 404, 900, 34, "nbv"); solid(nb, AMBER_T, AMBER, 0.5)
    box(nb, foot)
    return s, add
versus_page(prs, "原生 vs 增强（一）：知识与推理", "关键词匹配会错意，语义推理才有据", "总图集 85",
    [("知识理解", 0, 0), ("推理能力", 0, 0)],
    [(["关键词匹配，难以把握深层关系", "概念理解停留在字面"], ["理解概念间深层关系语义", "术语、同义、层级全对齐"]),
     (["缺乏精准推理，易产生幻觉", "答案看似通顺实则无据"], ["基于 SWRL 规则建模", "支持条件判断与逻辑推导"])],
    [("对比要点：深层关系 = 类层级 + 属性约束 + 规则链——原生模型看得见词，看不见关系", 11.5, True, C("7A5C00"))])
versus_page(prs, "原生 vs 增强（二）：过程与上下文", "检索结果不透明，流程建模可跟踪", "总图集 86",
    [("决策过程", 0, 0), ("上下文处理", 0, 0)],
    [(["静态查询和检索，过程不透明", "无法回答「为什么推荐这个」"], ["OWL-S 流程建模驱动的按步骤执行", "状态可跟踪、可中断、可回放"]),
     (["忽略生长阶段、环境等上下文", "答案与场景脱节"], ["结合病虫害、生长阶段、环境条件", "等多维度上下文给出方案"])],
    [("对比要点：可跟踪 = 每一步可审计——出了问题能定位到具体步骤（呼应 P76 原子流程）", 11.5, True, C("7A5C00"))])

# ============ P87 系统实拍研判页 ============
s, add = new_slide(prs, "系统实跑：一张地面照片的研判全过程", "数据进来 → 图片研判 → 依据留痕——误判也有原因可查", "总图集 87")
lc = card(s, add, 40, 96, 260, 300, "p87lc", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 106, 228, 24, "p87lt"); solid(lt)
box(lt, [("输入数据", 12, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["气象站 QX1910001", "雨量累计：0.00", "weather：多云", "areaCode：440981（高州）", "历史气象和墒情数据"]):
    rb = add(MSO_SHAPE.RECTANGLE, 56, 136+k*50, 228, 42, f"lr87_{k}"); solid(rb)
    box(rb, [("· " + r_, 9.5, False)], PP_ALIGN.LEFT)
mc = card(s, add, 330, 96, 300, 300, "p87mc", "008B00")
mt = add(MSO_SHAPE.RECTANGLE, 346, 106, 268, 24, "p87mt"); solid(mt)
box(mt, [("图片研判", 12, True, LGREEN)], PP_ALIGN.LEFT)
g1 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 346, 136, 268, 118, "p87g1")
solid(g1, C("F5F5F5"), C("D0D0D0"), 0.75)
box(g1, [("地面拍摄图片 · 误判", 11, True, C("B03A2E")), ("1. 没有拍到虫体", 9.5, False, INK), ("2. 花朵状态识别异常，导致误识蒂蛀虫", 9.5, False, INK)])
g2 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 346, 262, 268, 118, "p87g2")
solid(g2, C("F0F9EC"), C("A8DFA0"), 0.9)
box(g2, [("无人机拍摄图片 · 正确", 11, True, C("1E7A1E")), ("正确识别：没有荔枝病害", 9.5, False, INK), ("生长物候期识别同步输出", 9.5, False, INK)])
right_arrow(s, add, 304, 230, 20, 20, "p87a1", C("92D050"))
rc = card(s, add, 660, 96, 280, 300, "p87rc", "FFB200")
rt = add(MSO_SHAPE.RECTANGLE, 676, 106, 248, 24, "p87rt"); solid(rt)
box(rt, [("识别依据（留痕）", 11.5, True, C("7A5C00"))], PP_ALIGN.LEFT)
for k, r_ in enumerate(["花穗发育早期", "植株上可见多个棕褐色、", "结构紧凑的花穗；叶片浓绿", "推理文本与数据同步归档"]):
    rb = add(MSO_SHAPE.RECTANGLE, 676, 136+k*62, 248, 52, f"rr87_{k}"); solid(rb)
    box(rb, [("· " + r_, 9.5, False)], PP_ALIGN.LEFT)
right_arrow(s, add, 634, 230, 20, 20, "p87a2", C("92D050"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 410, 900, 34, "p87n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("可审计的误判：误判也给出原因（无虫体/花态异常）——系统敢露错，才可信", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 40, "p87f"); solid(ft)
box(ft, [("##推理 过程随输出一同返回：先依据、后结论——与 P83 实验的「正反样例验证」一脉相承", 10.5, False, GRAY),
         ("数据面：站点、雨量、区域码等原始 JSON 均入档，供复盘与二次训练使用", 10.5, False)])

# ============ P88 春耕统筹多 Agent ============
s, add = new_slide(prs, "春耕统筹：综合统筹 Agent 与子 Agent", "政府下发窗口，统筹协调分发，四类农事 Agent 执行", "总图集 88")
top = add(MSO_SHAPE.ROUNDED_RECTANGLE, 240, 96, 480, 52, "p88top"); solid(top, BLUE_D)
box(top, [("综合统筹 Agent", 14, True, WHITE)])
for k, (a_, b_) in enumerate([("整体育秧情况", "掌握进度"), ("春耕时间窗下发", "按农时推动"),
                              ("整体监管情况上报", "向政府汇报")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40+k*304, 162, 280, 48, f"tr88_{k}")
    solid(rb, C("EFF6FB"), C("B5D1EB"), 0.75); box(rb, [(a_, 10.5, False, INK), (b_, 8.5, False, GRAY)])
for x_ in (180, 480, 780):
    down_arrow(s, add, x_, 216, 16, 14, f"da88_{x_}", C("A8DFA0"))
SUB = [("深耕 Agent", "整地时机与深度"), ("育秧 Agent", "预计出圃时间等"), ("插秧 Agent", "适期移栽安排"), ("水肥 Agent", "灌溉施肥节奏")]
for k, (a_, b_) in enumerate(SUB):
    x = 40 + k*228
    cc = card(s, add, x, 238, 216, 84, f"sb88_{k}", LADDER[min(k+1, 4)])
    box(cc, [(a_, 11.5, True, C("008B00")), (b_, 9.5, False, GRAY)])
gov = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 340, 440, 44, "p88gov"); solid(gov, C("F1F5F8"), C("B5D1EB"), 0.9)
box(gov, [("政府：窗口政策与监管要求（输入）", 10.5, True, BLUE_L)])
man = add(MSO_SHAPE.ROUNDED_RECTANGLE, 500, 340, 440, 44, "p88man"); solid(man, AMBER_T, AMBER, 0.5)
box(man, [("人工确认：关键节点保留人审（如整地上冻线）", 10.5, True, C("7A5C00"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 396, 900, 34, "p88n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("两级结构：统筹 Agent 管全局节奏，子 Agent 管专业活——政府要报表，农户要指令", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 438, 900, 54, "p88f"); solid(ft)
box(ft, [("信息流：政府 → 统筹（窗口/监管）→ 子 Agent（执行）→ 统筹（汇总）→ 政府（上报）——闭环", 10.5, False, GRAY),
         ("下一页展开：水稻场景的完整多 Agent 分工矩阵（决策与协同成对出现）", 10.5, False)])

# ============ P89 水稻多 Agent 矩阵 ============
s, add = new_slide(prs, "水稻全场景：决策与协同 Agent 矩阵", "春耕统筹 · 育秧 · 施肥耕整 · 密植——决策与协同成对配置", "总图集 89")
inb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 900, 40, "p89in"); solid(inb, BLUE_D)
box(inb, [("输入：气象 ｜ 政府 ｜ 农户与农服组织", 12.5, True, WHITE)])
down_arrow(s, add, 470, 138, 20, 14, "p89a1")
top = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 158, 440, 44, "p89top"); solid(top, C("00B900"))
box(top, [("春耕统筹协调 Agent", 12.5, True, WHITE)])
top2 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 500, 158, 440, 44, "p89top2"); solid(top2, C("00B900"))
box(top2, [("春耕任务发放 Agent ｜ 收集及分析 Agent", 11, True, WHITE)])
for x_ in (150, 470, 790):
    down_arrow(s, add, x_, 204, 16, 12, f"da89_{x_}", C("A8DFA0"))
DM = [("水稻决策与协同 Agent", "全局协同"), ("育秧决策与协同 Agent", "秧苗与出圃"),
      ("测土配方施肥耕整地决策与协同 Agent", "施肥与整地"), ("合理密植决策与协同 Agent", "密度与栽插")]
for k, (a_, b_) in enumerate(DM):
    x = 40 + (k % 2)*460
    y = 222 + (k // 2)*92
    cc = card(s, add, x, y, 440, 80, f"dm89_{k}", LADDER[min(k+1, 4)])
    box(cc, [(a_, 10.5, True, C("008B00")), (b_, 9, False, GRAY)])
outb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 412, 900, 38, "p89out"); solid(outb, C("008B00"))
box(outb, [("输出：农事作业 · 农情预警 · 农技指导 · 统筹调度 · 决策支撑", 11.5, True, WHITE)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 458, 900, 34, "p89n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("命名规律：「决策与协同」成对出现——决策出方案，协同管落地，一个场景一对 Agent", 11, True, C("7A5C00"))])

# ============ P90 AI+荔枝体系总览 ============
s, add = new_slide(prs, "AI+荔枝体系：动态 Agent × 动态数据 × 动态连接", "三园试点 · 总体组 · 物联平台 · 本体库——一图看全盘", "总图集 90")
hub = add(MSO_SHAPE.OVAL, 390, 190, 180, 100, "p90hub"); solid(hub, C("00B900"))
box(hub, [("动态 AI Agent", 14, True, WHITE), ("动态决策 · 动态协同与行动", 9, False, C("E8F6E3"))])
N90 = [("三园试点", "东莞 · 从化 · 广州荔枝园", 60, 96),
       ("总体组", "整体节奏 · 评估价值 · 协调资源 · 复盘总结", 660, 96),
       ("物联网和数据连接平台", "物联接入 · 动态数据", 60, 300),
       ("本体库", "动态连接 · AI+荔枝业务/服务", 660, 300)]
for i, (a_, b_, x, y) in enumerate(N90):
    cc = card(s, add, x, y, 240, 92, f"n90_{i}", LADDER[min(i+1, 4)])
    box(cc, [(a_, 11, True, C("008B00")), (b_, 8.5, False, GRAY)])
    if x < 300 and y < 200:
        right_arrow(s, add, 306, y+38, 74, 16, f"na90_{i}", C("92D050"))
    elif x > 300 and y < 200:
        la = add(MSO_SHAPE.LEFT_ARROW, 576, y+38, 74, 16, f"na90_{i}"); solid(la, C("92D050"))
    elif x < 300:
        right_arrow(s, add, 306, y+38, 74, 16, f"na90_{i}", C("92D050"))
    else:
        la = add(MSO_SHAPE.LEFT_ARROW, 576, y+38, 74, 16, f"na90_{i}"); solid(la, C("92D050"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 408, 900, 34, "p90n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("三个「动态」：数据动态接入、本体动态连接、Agent 动态协同——体系活起来的前提", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 450, 900, 42, "p90f"); solid(ft)
box(ft, [("作业端在田间（三园），指挥端在总体组，连接靠物联平台与本体库——四象限各司其职", 10.5, False, GRAY),
         ("试点策略：多园多品种对比验证，成熟一个推广一片（呼应「点线面」路径）", 10.5, False)])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch9 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
