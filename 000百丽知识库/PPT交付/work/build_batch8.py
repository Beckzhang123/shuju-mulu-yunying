#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""总图集百丽重设计 · 第八批 P71-P80
P71数据增训 / P72四大组件 / P73多Agent决策 / P74运行平台 / P75平台能力 /
P76原子组合流程 / P77流程泳道 / P78选型对比 / P79供需调度 / P80保花保果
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
OUT = "/workspace/000百丽知识库/PPT交付/work/B1-batch8.pptx"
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

# ============ P71 数据增训嵌入 ============
s, add = new_slide(prs, "对齐范式（终）：数据增训嵌入——补充手段", "本体生成训练数据增广——标注稀缺时的第二选择", "总图集 71")
hero = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 100, 560, 60, "p71hero"); solid(hero, C("235C91"))
box(hero, [("数据增训嵌入 ｜ 主流方法 · 建议作为补充手段而非首选", 13, True, WHITE)])
for k, (a_, b_, hc) in enumerate([("适用场景", "真实标注数据稀缺的问题", "6AC464"),
                                  ("优点", "保证与逻辑严谨性", "A8DFA0"),
                                  ("缺点 ①", "需投入训练（标注）成本", "FFB200"),
                                  ("缺点 ②", "生成质量依赖本体完备性；可能削弱模型通用能力", "FFB200")]):
    x = 40 + (k % 2)*288
    y = 178 + (k // 2)*88
    cc = card(s, add, x, y, 272, 76, f"p71_{k}", hc)
    box(cc, [(a_, 12, True, C("008B00") if hc != "FFB200" else C("7A5C00")), (b_, 10, False, INK)])
side = card(s, add, 624, 100, 336, 244, "p71side", "008B00")
st = add(MSO_SHAPE.RECTANGLE, 640, 110, 304, 22, "p71st"); solid(st)
box(st, [("定位与建议", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["先用 Prompt 嵌入与检索对齐", "数据稀缺且场景稳定再考虑增训", "增训数据要经本体校验", "训练后回归测试通用能力"]):
    rb = add(MSO_SHAPE.RECTANGLE, 640, 138+k*50, 304, 44, f"sr71_{k}"); solid(rb)
    box(rb, [("· " + r_, 10, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 360, 900, 34, "p71n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("一句话定位：拿本体造数据救急可以，当主食有风险——通用能力可能被「训窄」", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 402, 900, 90, "p71f"); solid(ft)
box(ft, [("系列收束：固定映射 / 自主推理 → 图检索 · 向量检索 → Prompt 嵌入 → 数据增训（本页）", 10.5, False, GRAY),
         ("决策树：场景固化？→映射；要解释？→图检索；要模糊？→向量；都要？→Prompt+RAG；还缺数据？→增训", 10.5, False, GRAY),
         ("共同地基：五种范式都吃同一份本体——本体质量决定所有范式上限", 10.5, False, GRAY)])

# ============ P72 本体四大组件总述 ============
s, add = new_slide(prs, "本体四组件：以形式化语言定义业务领域", "术语统一 · 资源标定 · 分层关联 · 推理规范", "总图集 72")
C72 = [("业务术语", "统一领域核心术语的概念定义", "消除感知数据、事理知识与业务规则间的语义歧义", "A8DFA0"),
       ("业务资源", "统一资源语义标定与描述格式", "消除数据异构性对推理的干扰，奠定精准推理基础", "6AC464"),
       ("业务分层", "层级关联（公共/领域/实例）", "消除不同层级间的歧义，看清术语上下位", "00B900"),
       ("核心技术规范", "隐性判定逻辑显式化 + 执行约束", "为 AI Agent 提供操作规范，嵌入推理决策环节", "008B00")]
for i, (a_, b_, c_, hc) in enumerate(C72):
    x = 40 + (i % 2)*460
    y = 96 + (i // 2)*140
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 200, 116, f"h72_{i}"); solid(hd, C(hc))
    box(hd, [(a_, 13.5, True, C("1E5E20") if i == 0 else WHITE)])
    cc = card(s, add, x+212, y, 228, 116, f"c72_{i}", hc)
    dd = add(MSO_SHAPE.RECTANGLE, x+226, y+10, 200, 96, f"d72_{i}"); solid(dd)
    box(dd, [(b_, 10, True, INK), (c_, 9, False, GRAY)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 384, 900, 34, "p72n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("合规底线：规范确保 AI Agent 仅在授权范围内开展推理，规避合规风险", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 426, 900, 66, "p72f"); solid(ft)
box(ft, [("为 AI Agent 提供推理所需的感知数据语义底座——四组件合成一张「业务领域的形式化地图」", 10.5, False, GRAY),
         ("与前文呼应：术语/资源/分层即 P47 七类语义的前三类，规范即后四类的工程化", 10.5, False, GRAY)])

# ============ P73 多 Agent 联合决策 ============
s, add = new_slide(prs, "多 Agent 自主联合决策：人机分工的完整链路", "人类设立目标，Agent 感知规划推理，关键节点人确认", "总图集 73")
ST73 = [("设立目标", "人类设定任务目标", "235C91", WHITE),
        ("问题感知", "Agent 感知输入", "A8DFA0", C("1E5E20")),
        ("分析规划", "拆解与排序", "6AC464", C("1E5E20")),
        ("提供资源", "人类/系统供数", "235C91", WHITE),
        ("完成推理输出", "多 Agent 联合推理", "00B900", WHITE),
        ("结果通知", "推送决策建议", "6AC464", C("1E5E20")),
        ("决策执行", "AI 自主 / 人类确认", "008B00", WHITE),
        ("决策完成", "闭环归档", "A8DFA0", C("1E5E20"))]
for i, (a_, b_, hc, tc) in enumerate(ST73):
    x = 40 + (i % 4)*228
    y = 96 + (i // 4)*96
    hd = add(MSO_SHAPE.PENTAGON if i % 4 == 0 else MSO_SHAPE.CHEVRON, x, y, 224, 40, f"s73_{i}")
    solid(hd, C(hc)); box(hd, [(a_, 10.5, True, tc)])
    dd = add(MSO_SHAPE.RECTANGLE, x, y+44, 216, 40, f"d73_{i}"); solid(dd)
    box(dd, [(b_, 9, False, GRAY)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 300, 900, 34, "p73n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("分工原则：其中某些流程由 AI 全权代理，关键决策保留人类确认位", 11.5, True, C("7A5C00"))])
for k, (a_, b_) in enumerate([("√ 决策风险把控", "关键节点留人审，风险可控"), ("√ 决策高效传递", "链路自动化，传递不衰减")]):
    x = 40 + k*460
    cc = card(s, add, x, 344, 440, 62, f"adv73_{k}", "008B00")
    box(cc, [(a_, 12, True, C("008B00")), (b_, 10, False, GRAY)])
ft = add(MSO_SHAPE.RECTANGLE, 40, 418, 900, 74, "p73f"); solid(ft)
box(ft, [("读图提示：蓝块 = 人类环节，绿块 = Agent 环节——蓝绿相间即「人机协同」的可视化", 10.5, False, GRAY),
         ("执行分支：低风险动作 AI 自主执行；高风险动作转人类确认后执行", 10.5, False, GRAY),
         ("落地要点：全权代理的范围要显式声明在权限本体里（呼应 ODRL 页）", 10.5, False, GRAY)])

# ============ P74 AI Agent 运行支撑平台 ============
s, add = new_slide(prs, "AI Agent 运行支撑平台：语义逻辑地图", "为「人·应用·数据·知识·AI」提供 事实-事理-动作 贯通的底座", "总图集 74")
AG = ["识别型 Agent", "评估型 Agent", "推荐型 Agent", "报文型 Agent"]
for k, a_ in enumerate(AG):
    x = 40 + k*228
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 216, 44, f"ag74_{k}")
    solid(hd, C(LADDER[min(k+1, 4)])); box(hd, [(a_, 11.5, True, C("1E5E20") if k == 0 else WHITE)])
for x_ in (148, 376, 604, 832):
    down_arrow(s, add, x_, 142, 18, 14, f"da74_{x_}", C("A8DFA0"))
mid = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 162, 900, 50, "p74mid"); grad(mid)
mb = add(MSO_SHAPE.RECTANGLE, 40, 162, 6, 50, "p74mb"); solid(mb, C("008B00"))
box(mid, [("运行支撑平台 ｜ 语义逻辑地图：事实-事理-动作贯通 + 动态 Action 行动接口", 12.5, True, C("008B00"))])
for x_ in (148, 376, 604, 832):
    down_arrow(s, add, x_, 216, 18, 14, f"db74_{x_}", C("6AC464"))
eng = add(MSO_SHAPE.RECTANGLE, 60, 236, 200, 22, "p74et"); solid(eng)
box(eng, [("AI 大模型智能引擎", 12, True, LGREEN)], PP_ALIGN.LEFT)
LM = ["文本大模型", "视觉大模型", "语音大模型"]
for k, m_ in enumerate(LM):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 60, 262+k*44, 200, 36, f"lm74_{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(m_, 10.5, False, INK)])
st2 = add(MSO_SHAPE.RECTANGLE, 300, 236, 200, 22, "p74st"); solid(st2)
box(st2, [("本体服务支撑能力", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, m_ in enumerate(["本体模型（语义底座）", "结构化数据接入", "推理与查询服务"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 300, 262+k*44, 200, 36, f"sv74_{k}")
    solid(b, C("F0F9EC"), C("CDDFC8"), 0.5); box(b, [(m_, 10.5, False, INK)])
ac = add(MSO_SHAPE.RECTANGLE, 540, 236, 400, 22, "p74at"); solid(ac)
box(ac, [("动态 Action（行动接口）", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, m_ in enumerate(["系统调用 · API 编排", "工具执行与结果回写", "越权拦截（权限本体约束）"]):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, 540, 262+k*44, 400, 36, f"ac74_{k}")
    solid(b, C("EFF6FB"), C("B5D1EB"), 0.5); box(b, [(m_, 10.5, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 404, 900, 34, "p74n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("分层职责：上层 Agent 干活，中层地图指路，下层引擎与本体供能", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 446, 900, 46, "p74f"); solid(ft)
box(ft, [("选型提示：四类 Agent 按业务问题选型——识别问「是什么」、评估问「好不好」、推荐问「选哪个」、报文问「怎么说」", 10.5, False, GRAY),
         ("接口提示：动态 Action 的每一步都过权限校验，防止 Agent 越权动手", 10.5, False, GRAY)])

# ============ P75 本体+AI 平台能力 ============
s, add = new_slide(prs, "本体 + AI 平台：五大能力模块", "构建整合 · 可视化管控 · 推理资管 · 存储安全 · 运营", "总图集 75")
hub = add(MSO_SHAPE.OVAL, 400, 200, 160, 90, "p75hub"); solid(hub, C("00B900"))
box(hub, [("本体 + AI", 15, True, WHITE), ("平台能力", 11, False, C("E8F6E3"))])
MOD = [("本体构建与数据整合", ["转化为本体模型", "动态本体提取", "连接与对齐"], 60, 96, "A8DFA0"),
       ("本体可视化与质量管控", ["模型可视化", "快速看懂语义逻辑", "界面交互质量评估优化"], 660, 96, "6AC464"),
       ("智能推理与资产管理", ["本体 + AI 的推理", "查询、权限管理", "解决可复用难题"], 60, 310, "00B900"),
       ("本体存储与安全保障", ["存储与安全", "版本与备份", "访问控制"], 660, 310, "008B00")]
for i, (a_, rows, x, y, hc) in enumerate(MOD):
    cc = card(s, add, x, y, 240, 100, f"m75_{i}", hc)
    tt = add(MSO_SHAPE.RECTANGLE, x+14, y+8, 212, 22, f"m75t_{i}"); solid(tt)
    box(tt, [(a_, 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    yy = y+34
    for r_ in rows:
        rb = add(MSO_SHAPE.RECTANGLE, x+14, yy, 212, 20, f"m75r_{i}_{yy}"); solid(rb)
        box(rb, [("· " + r_, 8.5, False, INK)], PP_ALIGN.LEFT)
        yy += 22
    if x < 300 and y < 200:
        right_arrow(s, add, 306, y+40, 88, 16, f"ma75_{i}", C("92D050"))
    elif x > 300 and y < 200:
        la = add(MSO_SHAPE.LEFT_ARROW, 566, y+40, 88, 16, f"ma75_{i}"); solid(la, C("92D050"))
    elif x < 300:
        right_arrow(s, add, 306, y+40, 88, 16, f"ma75_{i}", C("92D050"))
    else:
        la = add(MSO_SHAPE.LEFT_ARROW, 566, y+40, 88, 16, f"ma75_{i}"); solid(la, C("92D050"))
op = add(MSO_SHAPE.ROUNDED_RECTANGLE, 330, 330, 300, 44, "p75op"); solid(op, C("FFF0CC"), AMBER, 0.5)
box(op, [("运营（持续）", 11.5, True, C("7A5C00"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 424, 900, 34, "p75n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("平台 = 能力集合 + 持续运营：建得起还要转得动——运营模块居中承运转", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 466, 900, 26, "p75f"); solid(ft)
box(ft, [("建设顺序建议：先构建整合（有米）→ 再可视化（看得见）→ 再推理（用得上）→ 全程安全与运营护航", 10, False, GRAY)])

# ============ P76 原子流程与组合流程 ============
s, add = new_slide(prs, "原子流程 → 组合流程：CTS 报告全链路", "小颗粒可复用，大流程按序编排——SequenceStep 串起四步", "总图集 76")
AT = [("原子流程 · 打开报告", "输入：报告 ID", "输出：CTS 报告已打开"),
      ("原子流程 · 提取记录", "输入：打开的 CTS 报告", "输出：屏蔽记录已提取"),
      ("原子流程 · 判定合理性", "输入：提取的屏蔽记录", "输出：屏蔽记录已判定")]
for i, (a_, b_, c_) in enumerate(AT):
    x = 40 + i*304
    cc = card(s, add, x, 96, 284, 116, f"at76_{i}", LADDER[i+1])
    tt = add(MSO_SHAPE.RECTANGLE, x+14, 106, 256, 22, f"at76t_{i}"); solid(tt)
    box(tt, [(a_, 10.5, True, LGREEN)], PP_ALIGN.LEFT)
    dd = add(MSO_SHAPE.RECTANGLE, x+14, 132, 256, 34, f"at76d_{i}"); solid(dd)
    box(dd, [(b_, 9, False, GRAY)], PP_ALIGN.LEFT)
    ee = add(MSO_SHAPE.RECTANGLE, x+14, 170, 256, 34, f"at76e_{i}"); solid(ee)
    box(ee, [(c_, 9, False, INK)], PP_ALIGN.LEFT)
    if i < 2: right_arrow(s, add, x+288, 144, 12, 16, f"aa76_{i}", C("92D050"))
tl = add(MSO_SHAPE.RECTANGLE, 40, 228, 500, 22, "p76tl"); solid(tl)
box(tl, [("组合流程（SequenceStep 顺序编排）", 11.5, True, LGREEN)], PP_ALIGN.LEFT)
SEQ = ["① 输入报告 ID", "② 报告已打开", "③ 记录已提取", "④ 记录已判定 · 全链路"]
for k, t_ in enumerate(SEQ):
    x = 40 + k*228
    hd = add(MSO_SHAPE.PENTAGON if k == 0 else MSO_SHAPE.CHEVRON, x, 258, 224, 42, f"sq76_{k}")
    solid(hd, C(LADDER[k])); box(hd, [(t_, 10.5, True, C("1E5E20") if k == 0 else WHITE)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 320, 900, 34, "p76n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("复用的关键：原子流程一次定义，多处编排——改一处原子，全链路同步生效", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 362, 900, 130, "p76f"); solid(ft)
box(ft, [("输入/输出对齐：上游的输出即下游的输入——接口不一致，编排时就地暴露", 10.5, False, GRAY),
         ("颗粒度建议：原子到「一个可验证的动作」为止，不要细到点击坐标", 10.5, False, GRAY),
         ("测试建议：每个原子流程单测 + 组合流程端到端测试，两层都要跑", 10.5, False, GRAY),
         ("监控建议：组合流程每步落日志，失败可定位到具体原子（呼应 P60 运维）", 10.5, False, GRAY)])

# ============ P77 流程申请多 Agent 协作 ============
s, add = new_slide(prs, "流程申请：多 Agent 协作泳道", "申请 → 信息收集（对话检索）→ 审批执行（API 自动）", "总图集 77")
LANE = [("用户", "提出申请 / 补充信息", "235C91"),
        ("流程申请 Agent", "理解意图 · 分派任务", "6AC464"),
        ("信息收集 Agent", "对话收集 · 检索判断", "00B900"),
        ("流程审批和执行 Agent", "审批 → 自动执行（系统 API）", "008B00")]
for k, (a_, b_, hc) in enumerate(LANE):
    x = 40 + k*228
    hd = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 96, 216, 52, f"ln77_{k}"); solid(hd, C(hc))
    box(hd, [(a_, 10.5, True, WHITE if k else WHITE), (b_, 8.5, False, C("E8F6E3") if k else C("D8E6F5"))])
    if k < 3: right_arrow(s, add, x+218, 112, 26, 20, f"la77_{k}", C("92D050"))
br1 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 60, 170, 340, 56, "p77br1")
solid(br1, C("F0F9EC"), C("CDDFC8"), 0.75); box(br1, [("对话：向用户收集缺失字段", 10.5, False, INK)])
br2 = add(MSO_SHAPE.ROUNDED_RECTANGLE, 60, 240, 340, 56, "p77br2")
solid(br2, C("F0F9EC"), C("CDDFC8"), 0.75); box(br2, [("检索：查现有系统已有信息", 10.5, False, INK)])
jd = add(MSO_SHAPE.DIAMOND, 440, 200, 110, 70, "p77jd"); solid(jd, C("FFF0CC"), AMBER, 1.0)
box(jd, [("判断", 10.5, True, C("7A5C00"))])
ok = add(MSO_SHAPE.ROUNDED_RECTANGLE, 580, 178, 180, 44, "p77ok"); solid(ok, C("00B900"))
box(ok, [("满足 → 提交审批", 10, True, WHITE)])
no = add(MSO_SHAPE.ROUNDED_RECTANGLE, 580, 248, 180, 44, "p77no"); solid(no, C("235C91"))
box(no, [("不满足 → 回用户", 10, True, WHITE)])
ap = add(MSO_SHAPE.ROUNDED_RECTANGLE, 790, 200, 150, 70, "p77ap"); solid(ap, C("008B00"))
box(ap, [("审批", 11, True, WHITE), ("自动执行", 10, False, C("E8F6E3"))])
nb = add(MSO_SHAPE.RECTANGLE, 40, 324, 900, 34, "p77n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("分工精髓：能检索的不问人，能判断的不打扰人，能自动的不等人", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 366, 900, 126, "p77f"); solid(ft)
box(ft, [("对话兜底：系统里没有的信息才回到对话收集——用户被打扰次数是核心体验指标", 10.5, False, GRAY),
         ("判断显式化：满足/不满足的条件写在事理本体里，不是藏在代码里", 10.5, False, GRAY),
         ("审批分层：低风险自动批，高风险转人审（与 P73 决策执行分支一致）", 10.5, False, GRAY),
         ("执行落系统：审批通过后经系统 API 自动执行——结果回写，全程留痕", 10.5, False, GRAY)])

# ============ P78 产品选型：人工 vs AI Agent ============
s, add = new_slide(prs, "产品选型：从平均 2 小时到大约 2 分钟", "同一链路，Agent 接管中间三步，人只做首尾", "总图集 78")
lh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 40, 96, 440, 42, "p78lh"); solid(lh, BLUE_D)
box(lh, [("人工 ｜ 平均 2 小时", 13, True, WHITE)])
MH = ["客户需求解析", "产品选型", "参数配置", "配置生成", "结果确认"]
for k, m_ in enumerate(MH):
    x = 40 + k*88
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 148, 80, 56, f"mh78_{k}")
    solid(b, C("EFF6FB"), C("B5D1EB"), 0.75); box(b, [(m_, 8.5, False, INK)])
mhlab = add(MSO_SHAPE.RECTANGLE, 40, 208, 440, 20, "p78ml"); solid(mhlab)
box(mhlab, [("全人工：熟悉产品才能选得快", 9.5, False, GRAY)], PP_ALIGN.LEFT)
rh = add(MSO_SHAPE.ROUNDED_RECTANGLE, 520, 96, 440, 42, "p78rh"); solid(rh, C("006D00"))
box(rh, [("AI Agent ｜ 大约 2 分钟", 13, True, WHITE)])
AH = [("客户需求解析", "人工"), ("产品选型", "Agent"), ("参数配置", "Agent"), ("配置生成", "Agent"), ("结果确认", "人工")]
for k, (m_, who) in enumerate(AH):
    x = 520 + k*88
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 148, 80, 56, f"ah78_{k}")
    if who == "人工": solid(b, C("EFF6FB"), C("B5D1EB"), 0.75)
    else: solid(b, C("F0F9EC"), C("A8DFA0"), 1.0)
    box(b, [(m_, 8.5, False, INK), (who, 8, True, BLUE_L if who == "人工" else LGREEN)])
ahlab = add(MSO_SHAPE.RECTANGLE, 520, 208, 440, 20, "p78al"); solid(ahlab)
box(ahlab, [("目标达成：人管需求与确认，Agent 管中间全部", 9.5, False, GRAY)], PP_ALIGN.LEFT)
vs = add(MSO_SHAPE.LEFT_RIGHT_ARROW, 452, 152, 56, 24, "p78vs"); solid(vs, C("FFB200"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 244, 900, 34, "p78n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("60 倍提速的秘密：不是人变快了，而是「熟悉产品」这个门槛被本体+Agent 接走了", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 286, 900, 206, "p78f"); solid(ft)
box(ft, [("环节对比：五步中三步（选型/参数/生成）由 Agent 完成——恰是知识最密集的环节", 10.5, False, GRAY),
         ("人的价值前移后移：开头把需求说清，结尾把结果确认——中间不再依赖老师傅记忆", 10.5, False, GRAY),
         ("质量保障：选型依据产品本体与配置规则，过程可解释、可追溯", 10.5, False, GRAY),
         ("推广提示：先在高频标准化选型场景跑通，再扩展到定制化需求", 10.5, False, GRAY)])

# ============ P79 供需调度 AI Agent 推理链 ============
s, add = new_slide(prs, "供需调度 AI Agent：一条推理链看懂", "从计划期次到目标时间——每步都有数据与规则支撑", "总图集 79")
R79 = [("明确计划期次", "确定要进行供需管理的期次"),
       ("判断是否成立", "S&OP 总量 · 取上周期数据核对"),
       ("分析缺货", "物料供需数据：缺货周次及数量"),
       ("BOM 分解", "产品 BOM 识别 → 物料编码拆解"),
       ("判断提拉量", "需要提拉的量（含未来时间窗）"),
       ("诊断与目标", "详细分析诊断 → 确定目标时间")]
for i, (a_, b_) in enumerate(R79):
    y = 96 + i*58
    lb = add(MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON, 40, y, 240, 46, f"r79_{i}")
    solid(lb, C(LADDER[min(i, 4)])); box(lb, [(f"{i+1} " + a_, 11, True, C("1E5E20") if i < 2 else WHITE)])
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 300, y, 400, 46, f"rr79_{i}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(b_, 10, False, INK)], PP_ALIGN.LEFT)
nb = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 0, "p79z"); solid(nb)
nb._element.getparent().remove(nb._element)
side = card(s, add, 720, 96, 220, 328, "p79side", "FFB200")
st = add(MSO_SHAPE.RECTANGLE, 736, 106, 188, 22, "p79st"); solid(st)
box(st, [("Agent 能力点", 11.5, True, C("7A5C00"))], PP_ALIGN.LEFT)
for k, r_ in enumerate(["读得懂 S&OP 口径", "查得到 BOM 关系", "算得出提拉量", "给得出目标建议"]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 736, 136+k*70, 188, 60, f"sr79_{k}")
    solid(rb, C("FFF8E8"), C("FFD57A"), 0.5); box(rb, [("· " + r_, 9.5, False, INK)])
nb = add(MSO_SHAPE.RECTANGLE, 40, 442, 660, 30, "p79n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("推理链的可贵：每一步都能回答「依据是什么」——调度建议可解释、可复盘", 10.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 478, 660, 14, "p79f"); solid(ft)
box(ft, [("与人工对比：老师傅凭经验拍板，Agent 凭数据+规则走链", 9, False, GRAY)])

# ============ P80 保花保果：状态→本体→方案 ============
s, add = new_slide(prs, "荔枝保花保果：实时状态 × 本体模型 → 行动方案", "露白点怎么变行动——数据、规则、动作三段贯通", "总图集 80")
lc = card(s, add, 40, 96, 280, 300, "p80lc", "235C91")
lt = add(MSO_SHAPE.RECTANGLE, 56, 106, 248, 24, "p80lt"); solid(lt)
box(lt, [("实时状态（输入）", 12, True, BLUE_L)], PP_ALIGN.LEFT)
for k, r_ in enumerate(["物候：露白点（春）", "温度 22～30℃", "湿度 > 90% · 持续 ≥18 小时",
                        "光照强度 · 太阳总辐射（EC）", "雄花比例", "土壤温度 / 湿度"]):
    rb = add(MSO_SHAPE.RECTANGLE, 56, 136+k*42, 248, 36, f"lr80_{k}"); solid(rb)
    box(rb, [("· " + r_, 9.5, False, INK)], PP_ALIGN.LEFT)
mc = card(s, add, 350, 96, 280, 300, "p80mc", "00B900")
mt = add(MSO_SHAPE.RECTANGLE, 366, 106, 248, 24, "p80mt"); solid(mt)
box(mt, [("本体模型（规则）", 12, True, LGREEN)], PP_ALIGN.LEFT)
for k, (a_, b_) in enumerate([("物候规则", "露白期 = 授粉窗口开启"), ("气象规则", "晴窗预判：温湿光阈值组合"),
                              ("农事规则", "叶肥时机 · 授粉条件"), ("安全规则", "用药与花期约束")]):
    rb = add(MSO_SHAPE.ROUNDED_RECTANGLE, 366, 136+k*62, 248, 54, f"mr80_{k}")
    solid(rb, C("F0F9EC"), C("CDDFC8"), 0.5); box(rb, [(a_, 10.5, True, INK), (b_, 9, False, GRAY)])
right_arrow(s, add, 324, 230, 22, 20, "p80a1", C("92D050"))
rc = card(s, add, 660, 96, 280, 300, "p80rc", "FFB200")
rt = add(MSO_SHAPE.RECTANGLE, 676, 106, 248, 24, "p80rt"); solid(rt)
box(rt, [("行动方案（输出）", 12, True, C("7A5C00"))], PP_ALIGN.LEFT)
act = add(MSO_SHAPE.ROUNDED_RECTANGLE, 676, 140, 248, 90, "p80act"); solid(act, C("FFF8E8"), C("FFD57A"), 0.75)
box(act, [("主动预判晴窗", 12, True, C("7A5C00")), ("抢晴提前授粉 + 叶肥", 11, True, INK), ("保花保果（春）", 10, False, GRAY)])
for k, r_ in enumerate(["触发条件全部来自左列状态", "动作合法性由中列规则校验"]):
    rb = add(MSO_SHAPE.RECTANGLE, 676, 244+k*36, 248, 30, f"rr80_{k}"); solid(rb)
    box(rb, [("· " + r_, 9.5, False, GRAY)], PP_ALIGN.LEFT)
right_arrow(s, add, 634, 230, 22, 20, "p80a2", C("92D050"))
nb = add(MSO_SHAPE.RECTANGLE, 40, 410, 900, 34, "p80n"); solid(nb, AMBER_T, AMBER, 0.5)
box(nb, [("三段贯通：状态是事实，本体是事理，方案是动作——Agent 的每一步都有据可依", 11.5, True, C("7A5C00"))])
ft = add(MSO_SHAPE.RECTANGLE, 40, 452, 900, 40, "p80f"); solid(ft)
box(ft, [("「主动」的含义：不是等农户发现落花才补救，而是本体预判窗口、Agent 提前行动", 10.5, False, GRAY),
         ("可扩展：同一框架换物候规则，即可迁移到夏梢控、秋梢促等场景", 10.5, False, GRAY)])

# ===== 明亮纪律 =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"batch8 built: {OUT}, {len(prs.slides._sldIdLst)} slides")
