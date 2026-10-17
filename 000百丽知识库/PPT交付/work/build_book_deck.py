#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《本体驱动的AI数据管理》全书解读 → 14页百丽风格可交付 PPT
E4 配方 + 四篇渐进绿 + 统一章节模板。v2.4.0 全纪律。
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
OUT = "/workspace/000百丽知识库/PPT交付/work/91-book-deck.pptx"

C = lambda h: RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER, AMBER_T = C("008B00"), C("00B900"), C("FFB200"), C("FFF0CC")
PIAN = [("战略认知篇", "008B00", WHITE), ("核心理论篇", "00B900", WHITE),
        ("落地实施篇", "6AC464", WHITE), ("未来展望篇", "A8DFA0", C("1E5E20"))]

def set_run(r, text, size, bold=False, color=INK):
    r.text = text
    f = r.font
    f.size, f.bold, f.name = Pt(size), bold, "微软雅黑"
    f.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn('a:ea'))
    if ea is None:
        ea = etree.SubElement(rPr, qn('a:ea'))
    ea.set('typeface', "微软雅黑")

def box(sh, lines, align=PP_ALIGN.CENTER):
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Pt(4)
    tf.margin_top = tf.margin_bottom = Pt(1)
    for i, spec in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        set_run(p.add_run(), spec[0], spec[1], spec[2] if len(spec) > 2 else False,
                spec[3] if len(spec) > 3 else INK)

def solid(sh, fill=None, line=None, lw=0.75):
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(lw)
    sh.shadow.inherit = False

def grad(sh):
    spPr = sh._element.spPr
    for tag in ('solidFill', 'noFill', 'gradFill'):
        for el in spPr.findall(qn('a:' + tag)):
            spPr.remove(el)
    g = etree.SubElement(spPr, qn('a:gradFill'))
    gsLst = etree.SubElement(g, qn('a:gsLst'))
    for pos, c in ((0, "FFFFFF"), (100000, "E8F6E3")):
        gs = etree.SubElement(gsLst, qn('a:gs'), pos=str(pos))
        etree.SubElement(gs, qn('a:srgbClr'), val=c)
    etree.SubElement(g, qn('a:lin'), ang="5400000", scaled="1")
    ln = spPr.find(qn('a:ln'))
    if ln is None:
        ln = etree.SubElement(spPr, qn('a:ln'))
    for ch in list(ln):
        ln.remove(ch)
    sf = etree.SubElement(ln, qn('a:solidFill'))
    etree.SubElement(sf, qn('a:srgbClr'), val="CDDFC8")
    ln.set('w', '9525')

def new_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    def add(st, x, y, w, h, name):
        sh = slide.shapes.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
        sh.name = name
        sh.shadow.inherit = False
        return sh
    return slide, add

def head(slide, add, title, subtitle, pian_idx=None):
    for ph in list(slide.placeholders):
        if ph.placeholder_format.idx == 0:
            ph.name = "标题 1"
            ph.width = Pt(660)
            box(ph, [(title, 18, True, INK)], PP_ALIGN.LEFT)
        else:
            ph._element.getparent().remove(ph._element)
    t = add(MSO_SHAPE.RECTANGLE, 44, 52, 700, 20, "page_subtitle"); solid(t)
    box(t, [(subtitle, 11, False, GRAY)], PP_ALIGN.LEFT)
    a = add(MSO_SHAPE.RECTANGLE, 44, 76, 42, 3, "brand_accent"); solid(a, BRAND)
    if pian_idx is not None:
        name, hexc, txtc = PIAN[pian_idx]
        c = add(MSO_SHAPE.ROUNDED_RECTANGLE, 768, 22, 156, 24, "pian_tag")
        solid(c, C(hexc))
        box(c, [(f"{pian_idx+1} {name}", 10, True, txtc)])

def chapter(prs, pian_idx, ch_no, title, subtitle, points, insight):
    """统一章节模板：标题三层+篇色角标+要点卡2×2+底部insight带。points=[(题,2行说明)]"""
    slide, add = new_slide(prs)
    head(slide, add, f"第{ch_no}章 {title}", subtitle, pian_idx)
    n = len(points)
    for i, (pt, desc) in enumerate(points):
        x, y = 32 + (i % 2) * 456, 100 + (i // 2) * 118
        card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 436, 108, f"pt_{i}"); grad(card)
        bar = add(MSO_SHAPE.RECTANGLE, x, y, 4, 108, f"ptbar_{i}"); solid(bar, C(PIAN[pian_idx][1]))
        t = add(MSO_SHAPE.RECTANGLE, x + 16, y + 8, 404, 22, f"ptt_{i}"); solid(t)
        box(t, [(pt, 13.5, True, LGREEN)], PP_ALIGN.LEFT)
        d = add(MSO_SHAPE.RECTANGLE, x + 16, y + 34, 404, 68, f"ptd_{i}"); solid(d)
        box(d, [(line, 10.5, False, GRAY) for line in desc], PP_ALIGN.LEFT)
    ib = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 446 if n <= 4 else 452, 892, 38, "insight_band")
    solid(ib, AMBER_T, AMBER, 0.5)
    box(ib, [(insight, 11, True, C("7A5C00"))])
    return slide

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)

# ============ P1 封面 ============
s1, add = new_slide(prs)
for ph in list(s1.placeholders):
    ph._element.getparent().remove(ph._element)
band = add(MSO_SHAPE.ROUNDED_RECTANGLE, 120, 100, 720, 300, "cover_band"); grad(band)
t = add(MSO_SHAPE.RECTANGLE, 160, 150, 640, 60, "cover_title"); solid(t)
box(t, [("本体驱动的AI数据管理", 34, True, INK)])
a = add(MSO_SHAPE.RECTANGLE, 440, 218, 80, 4, "cover_accent"); solid(a, BRAND)
t = add(MSO_SHAPE.RECTANGLE, 160, 240, 640, 90, "cover_sub"); solid(t)
box(t, [("让数据从「人读文档」升级为「机器可执行的知识」", 15, True, LGREEN),
        ("机械工业出版社 · 2026年5月 · 4篇10章 · 186千字", 11, False, GRAY),
        ("《本体驱动的AI数据管理》编写组 编著", 10.5, False, GRAY)])
bt = add(MSO_SHAPE.ROUNDED_RECTANGLE, 356, 344, 248, 34, "cover_badge"); solid(bt, AMBER_T, AMBER, 0.5)
box(bt, [("全书解读 · 读书汇报 · 2026", 12, True, C("7A5C00"))])

# ============ P2 全书框架 ============
s2, add = new_slide(prs)
head(s2, add, "全书框架：四篇十章，从认知到落地的完整路径",
     "战略认知 → 核心理论 → 落地实施 → 未来展望（篇色渐进绿编码演进）")
FW = [("战略认知篇", "第1-3章", ["第1章 智能时代重构业务管理逻辑", "第2章 智能时代驱动数据治理重塑", "第3章 破局之道：统一结构化"], "008B00"),
      ("核心理论篇", "第4-5章", ["第4章 本体论基础与统一语义层", "第5章 企业AI数据管理体系（7+1）"], "00B900"),
      ("落地实施篇", "第6-8章", ["第6章 本体建模工程化方法（点线面）", "第7章 本体增强AI Agent工程", "第8章 典型应用场景与策略"], "6AC464"),
      ("未来展望篇", "第9-10章", ["第9章 碳硅协同的智能体治理", "第10章 三重世界与企业新范式"], "A8DFA0")]
for i, (name, chs, items, hexc) in enumerate(FW):
    x, y = 32 + (i % 2) * 456, 96 + (i // 2) * 176
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 436, 164, f"fw_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, x, y, 4, 164, f"fwbar_{i}"); solid(bar, C(hexc))
    t = add(MSO_SHAPE.RECTANGLE, x + 16, y + 10, 320, 24, f"fwt_{i}"); solid(t)
    box(t, [(f"{i+1} {name}（{chs}）", 14, True, LGREEN)], PP_ALIGN.LEFT)
    for k, it in enumerate(items):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 14, y + 42 + k * 38, 408, 32, f"fwr_{i}_{k}")
        solid(b, C("F0F9EC"), C("CDDFC8"), 0.5)
        box(b, [(it, 10.5, False, INK)], PP_ALIGN.LEFT)

# ============ P3 核心命题（序言三问） ============
s3, add = new_slide(prs)
head(s3, add, "核心命题：智能时代的三个根本问题",
     "摘自本书序言——技术越先进，业务根基越要扎实（华为数字化转型实践视角）")
Q3 = [("人怎么用？", ["老专家隐性经验折旧快、新人成长周期长", "以结构化知识沉淀替代师徒制传承",
        "把人看得懂的知识转为机器能理解可复用的形式"]),
      ("流程怎么变？", ["流程执行不再只是人的事", "AI 学会调用流程、执行任务、辅助决策",
        "业务管理系统逻辑需重构为智能体可操作"]),
      ("数据怎么管？", ["数据消费主体从「人」转向「机器学习」", "语义一致性成为 AI 应用的前提",
        "沉淀了几十年的流程/IT/数据家底需语义化激活"])]
for i, (q, rows) in enumerate(Q3):
    x = 32 + i * 304
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 100, 284, 300, f"q_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, x, 100, 4, 300, f"qbar_{i}"); solid(bar, C("008B00"))
    t = add(MSO_SHAPE.RECTANGLE, x + 14, 112, 256, 30, f"qt_{i}"); solid(t)
    box(t, [(q, 17, True, LGREEN)])
    for k, r in enumerate(rows):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 14, 152 + k * 78, 256, 70, f"qr_{i}_{k}")
        solid(b, C("F0F9EC"), C("CDDFC8"), 0.5)
        box(b, [(r, 10.5, False, INK)])
ib = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 428, 892, 56, "p3_band")
solid(ib, AMBER_T, AMBER, 0.5)
box(ib, [("回答三个问题的共同答案：让业务知识「结构化、语义化、机器可执行」——这正是本体（Ontology）的使命", 12, True, C("7A5C00"))])

# ============ P4-P6 第一篇 ============
chapter(prs, 0, 1, "智能时代重构业务管理逻辑", "开启智能新纪元：数据成为基石与核心驱动力",
    [("1.1 开启智能新纪元", ["AI 重写商业底层逻辑，力度不亚于工业革命", "既不盲目卷技术，也不固守成规——价值变现是核心"]),
     ("1.2 智能体成为业务新主体", ["业务执行主体从人扩展到人机协同", "智能体承担调用、执行、辅助决策的新角色"]),
     ("1.3 数据是核心驱动力", ["数据是智能时代的生产要素与燃料", "数据质量与语义直接决定智能上限"]),
     ("1.4 本章小结", ["管理逻辑重构是数据治理重塑的前提", "认知先行：先理解智能时代再谈治理"])],
     "金句：技术越先进，业务根基越要扎实——不能像猴子掰苞谷一样扔掉几十年的流程与数据家底")
chapter(prs, 0, 2, "智能时代驱动数据治理重塑", "从被动管控到主动赋能的四重转变",
    [("2.1 关键需求", ["AI 应用爆发带来语义、质量、权限新要求", "治理对象从表结构扩展到知识语义"]),
     ("2.2 四重转变", ["目标：合规管控 → 业务价值创造", "对象：结构化数据 → 全域知识资产", "方式：人工治理 → 人机协同治理", "形态：文档制度 → 机器可执行语义"]),
     ("2.3 转变难点", ["隐性知识难萃取、口径难统一", "组织协同与人才缺口"])],
     "四重转变环环相扣：目标决定对象，对象决定方式，方式决定形态——重塑不是修补而是体系升级")
chapter(prs, 0, 3, "破局之道：统一结构化", "连接业务数据、逻辑与行动的人机通用表达",
    [("3.1 智能时代的业务建模", ["业务建模是数据治理破局的支点", "模型要同时服务人理解与机器执行"]),
     ("3.2 连接数据·逻辑·行动", ["打通「数据是什么—逻辑怎么判—行动怎么做」", "消除三者割裂导致的 AI 落地断层"]),
     ("3.3 人机通用结构化表达", ["一套语义，人机共用", "为第4章本体论出场铺垫"])],
     "统一结构化 = 破局钥匙：只有人机共用一套语义，AI 才能真正读懂业务")

# ============ P7-P8 第二篇 ============
chapter(prs, 1, 4, "本体论基础：统一语义的哲学与工程", "联结主义+符号主义的企业AI必然选择",
    [("4.1 本体的前世今生", ["从哲学概念到信息科学的形式化知识表示", "实体、属性、关系的严格定义体系"]),
     ("4.2 联结+符号双主义", ["大模型（联结）擅长感知生成但缺约束", "本体（符号）提供可验证的规则语义", "二者结合 = 可信 AI 的技术底座"]),
     ("4.3 统一结构化标准", ["以本体建模标准实现人机通用表达", "对齐 W3C RDF/OWL 技术体系"]),
     ("4.4 融入企业架构", ["本体嵌入 4A 架构构筑统一语义层", "与流程/数据/应用架构深度融合"])],
     "本体不是学术装饰：它是联结主义与符号主义的桥，是企业统一语义层的工程实体")
chapter(prs, 1, 5, "基于本体的企业AI数据管理体系", "三类目录 + 7+1 语义规范 + AI 三重能力",
    [("5.1 三类数据资产目录", ["作业目录（流程执行）/ 分析目录（经营决策）", "AI 目录（智能消费）——同源引用不重建"]),
     ("5.2/5.3 AI 数据资产管理", ["增强训练资产：语料、特征、标注规范", "推理资产：事理模型、规则、知识图谱"]),
     ("5.4 「7+1」语义规范", ["7 类：业务事理→结构化语义转化规范", "1 类：本体与 AI 目标对齐的评估规范"]),
     ("5.5 AI 三重能力", ["明事实（数据语义）· 懂事理（业务规则）", "会行动（决策到执行的知识闭环）"])],
     "「7+1」是全书枢纽：业务事理经 7 类规范转化为机器语义，第 1 类保证本体始终服务于 AI 目标")

# ============ P9-P11 第三篇 ============
chapter(prs, 2, 6, "本体建模工程化方法", "低门槛快速落地：「点线面」迭代路径",
    [("6.1 预处理：全类型知识表征", ["四类来源：显性载体/隐性经验/结构化数据/非结构化内容"]),
     ("6.2 AI建模+专家审核", ["AI 精准建模降本（周级→分钟级）", "专家可视化审核保真"]),
     ("6.3 模型资产入库", ["可运营、可复用的本体资产管理体系"]),
     ("6.4 端到端工具平台", ["本体库 1.0→3.0：从工具集到认知中心统一库"]),
     ("6.5 点线面路径", ["点：高价值小切口 MVP 快速验证", "线：跨场景流程贯通 / 面：企业级全覆盖", "避免「大而全」顶层设计陷阱"])] if False else
    [("6.1 预处理 + 6.2 AI建模专家审核", ["四类知识来源统一表征", "AI 建模（分钟级）+ 专家可视化审核"]),
     ("6.3/6.4 资产入库与工具平台", ["可运营可复用的本体资产库", "本体库 1.0→3.0 演进"]),
     ("6.5 「点线面」实施路径", ["点：小切口 MVP（荔枝病虫害案例）", "线：跨场景贯通 → 面：企业级覆盖"]),
     ("落地原则", ["不推倒重来，随业务节奏持续演进", "将宏大知识化愿景转为可执行蓝图"])],
     "「点线面」是工程灵魂：从业务痛点的小切口起步，用 MVP 验证价值，渐进式生长为企业知识体系")
chapter(prs, 2, 7, "本体增强 AI Agent 工程", "从意图理解到行动执行的完整链路",
    [("7.1 基于意图的本体调用", ["Agent 理解用户意图后按需调用本体语义"]),
     ("7.2 本体驱动增强推理", ["基于事理模型的可解释、可约束推理"]),
     ("7.3 决策到行动转化", ["推理结果映射为可执行动作与系统调用"]),
     ("7.4/7.5 构建与能力路径", ["本体增强型 Agent 的工程构建方法", "能力建设的分阶段实施路线"])],
     "本体是 Agent 的「大脑知识库」：没有本体约束的 Agent 会生成，但不一定对；有本体才有可信行动")
chapter(prs, 2, 8, "典型应用场景与落地策略", "场景选择×应用模式×整体策略",
    [("8.1 场景选择", ["高价值、高重复、强规则场景优先", "知识密集型流程是最佳切入点"]),
     ("8.2 协同应用模式", ["本体与 AI 的核心协同模式（检索/推理/执行）"]),
     ("8.3 整体落地策略", ["小场景验证 → 规模化复制 → 体系化运营"]),
     ("选型原则", ["场景价值 × 知识成熟度 × 数据就绪度三维评估"])],
     "落地不是技术问题而是场景问题：选对第一个场景，成功了一半")

# ============ P12-P13 第四篇 ============
chapter(prs, 3, 9, "碳硅协同的智能体治理", "当智能体成为员工：治理体系必须升级",
    [("9.1 区块链+本体高阶治理", ["本体定义规则，区块链保障可信执行", "构建高阶治理框架"]),
     ("9.2 智能体可信体系", ["身份、权限、行为审计的可信基础设施"]),
     ("9.3 建模范式演进", ["智能驱动的本体建模持续进化"])],
     "碳基（人）与硅基（智能体）协同共治：既释放智能体生产力，又用可信体系约束其行为边界")
chapter(prs, 3, 10, "企业发展新范式：三重世界", "物理×逻辑×智能世界的协同演进",
    [("10.1 三重世界协同模型", ["物理世界（现实业务）/ 逻辑世界（规则流程）", "智能世界（AI 认知与行动）全域数字化", "构建企业完整数字孪生"]),
     ("10.2 业务与管理新形态", ["AI 双重学习形成知行合一的认知判断", "破解「懂规则却脱离实际」的矛盾"]),
     ("10.3 终局图景", ["从信息化→数字化→智能化的三部曲收官", "迈向智能原生企业"])],
     "三重世界是全书的星辰大海：本体驱动的语义底座，最终支撑企业在三个世界协同演进")

# ============ P14 总结 ============
s14, add = new_slide(prs)
head(s14, add, "全书总结：一条从数据到智能原生企业的主线",
     "核心观点链——每一步都以下一步为目标，每一层都以上一层为地基")
CHAIN = [("数据", "智能时代\n生产要素", "D3F0CE"), ("语义", "统一结构化\n人机共通", "A8DFA0"),
         ("本体", "7+1 规范\n知识底座", "6AC464"), ("Agent", "明事实懂事理\n会行动", "00B900"),
         ("智能原生\n企业", "三重世界\n协同演进", "008B00")]
for i, (name, desc, hexc) in enumerate(CHAIN):
    x = 32 + i * 182
    ch = add(MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON, x, 110, 190, 76, f"sum_ch_{i}")
    solid(ch, C(hexc))
    lb = add(MSO_SHAPE.RECTANGLE, x + 20, 118, 150, 60, f"sumt_{i}"); solid(lb)
    white_txt = i >= 2
    box(lb, [(name, 14.5, True, WHITE if white_txt else C("1E5E20")), (desc.replace("\n", " · "), 9, False, WHITE if white_txt else C("52616B"))])
KPTS = [("认知重塑", "数据治理四重转变，统一结构化是破局钥匙"),
        ("理论内核", "联结+符号双主义，本体是统一语义层的工程实体"),
        ("工程落地", "「点线面」渐进路径 + AI建模专家审核的工程方法"),
        ("未来图景", "碳硅协同治理，三重世界迈向智能原生企业")]
for i, (t_, d_) in enumerate(KPTS):
    x, y = 32 + (i % 2) * 456, 216 + (i // 2) * 100
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 436, 88, f"kp_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, x, y, 4, 88, f"kpbar_{i}"); solid(bar, C("008B00"))
    t = add(MSO_SHAPE.RECTANGLE, x + 16, y + 8, 404, 22, f"kpt_{i}"); solid(t)
    box(t, [(t_, 13.5, True, LGREEN)], PP_ALIGN.LEFT)
    d = add(MSO_SHAPE.RECTANGLE, x + 16, y + 34, 404, 46, f"kpd_{i}"); solid(d)
    box(d, [(d_, 11, False, GRAY)], PP_ALIGN.LEFT)
ib = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 430, 892, 48, "sum_band")
solid(ib, AMBER_T, AMBER, 0.5)
box(ib, [("一句话读懂本书：让业务知识从「人读的文档」变成「机器执行的知识」——本体是桥，Agent 是船，智能原生企业是彼岸", 12, True, C("7A5C00"))])

# ===== 明亮纪律（全部页） =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"built: {OUT}, {len(prs.slides._sldIdLst)} slides")
