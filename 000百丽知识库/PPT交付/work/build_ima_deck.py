#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ima 知识体系全景图谱 → 5页可交付 PPT（ZhangBaili_PPT v2.3.6 全纪律）
E4 配方复用 + 页脚避让(安全下界495) + 条目徽章 + 分区导航同色系。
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
OUT = "/workspace/000百丽知识库/PPT交付/work/81-ima-deck.pptx"

C = lambda h: RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
INK, GRAY, WHITE = C("0D0D0D"), C("52616B"), C("FFFFFF")
LGREEN, BRAND, AMBER, AMBER_T = C("008B00"), C("00B900"), C("FFB200"), C("FFF0CC")
ZONE = [("核心专业主线", "008B00"), ("工作支撑体系", "6AC464"), ("外部订阅源", "A8DFA0"), ("生活与工具", "D3F0CE")]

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

def new_slide(prs, title, subtitle, zone_idx=None):
    slide = prs.slides.add_slide(prs.slide_layouts[9])
    sp = slide.shapes
    def add(st, x, y, w, h, name):
        sh = sp.add_shape(st, Pt(x), Pt(y), Pt(w), Pt(h))
        sh.name = name
        sh.shadow.inherit = False
        return sh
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
    if zone_idx is not None:
        zname, zhex = ZONE[zone_idx]
        c = add(MSO_SHAPE.ROUNDED_RECTANGLE, 780, 22, 144, 24, "zone_tag")
        solid(c, C(zhex))
        box(c, [(f"{zone_idx+1} {zname}", 10, True, WHITE if zone_idx < 2 else C("1E5E20"))])
    return slide, add

def badge(add, x, y, text, w=86):
    b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, 16, f"bdg_{text}")
    solid(b, AMBER_T, AMBER, 0.5)
    box(b, [(text, 8.5, True, C("7A5C00"))])
    return b

shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)

# ============ P1 总览 ============
s1, add = new_slide(prs, "ima 知识体系全景：双轨沉淀，服务百丽数字化转型",
                    "20 个知识库 ｜ 约 13.5 万条内容 ｜ 数据来源：ima.qq.com OpenAPI 全量目录扫描（2026-09-28）")
goal = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 100, 892, 64, "goal_band"); grad(goal)
t = add(MSO_SHAPE.RECTANGLE, 52, 108, 520, 48, "goal_txt"); solid(t)
box(t, [("总目标：数据治理 → 知识工程 → AI 大模型", 14, True, LGREEN),
        ("专业纵深 × 企业实践（ima 线上库 + /workspace 工作空间双轨）", 11, False, GRAY)], PP_ALIGN.LEFT)
badge(add, 640, 118, "个人 7 库 · 1.7 万条", 120)
badge(add, 772, 118, "订阅 13 库 · 12 万条", 124)
NAV = [("核心专业主线", "4 个个人库", "数据治理 / 知识工程·本体 / AI 大模型", "008B00"),
       ("工作支撑体系", "3 个个人库", "项目库 / 笔记库 / 核心逻辑库", "6AC464"),
       ("外部订阅源", "13 库 ≈12 万条", "专业补给 / AI 前沿 / 安全情报 / 通识 / 工业", "A8DFA0"),
       ("个人生活与工具", "2 库", "公众号生活侧 / 百丽工具库", "D3F0CE")]
for i, (name, cnt, desc, hexc) in enumerate(NAV):
    x, y = 32 + (i % 2) * 456, 180 + (i // 2) * 128
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, 436, 116, f"nav_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, x, y, 4, 116, f"navbar_{i}"); solid(bar, C(hexc))
    t = add(MSO_SHAPE.RECTANGLE, x + 16, y + 10, 300, 26, f"navt_{i}"); solid(t)
    box(t, [(f"{i+1} {name}", 15, True, LGREEN)], PP_ALIGN.LEFT)
    t2 = add(MSO_SHAPE.RECTANGLE, x + 16, y + 42, 404, 60, f"navd_{i}"); solid(t2)
    box(t2, [(cnt, 11, True, INK), (desc, 10.5, False, GRAY)], PP_ALIGN.LEFT)
obs = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 444, 892, 40, "obs_band")
solid(obs, AMBER_T, AMBER, 0.5)
box(obs, [("观察：「物料主数据」沉淀最扎实（编号目录即方法论）｜「本体与知识工程」为差异化方向，四库贯穿", 11, True, C("7A5C00"))])

# ============ P2 核心专业主线 ============
s2, add = new_slide(prs, "核心专业主线：专业纵深的四大沉淀（4 个个人库）",
                    "数据治理 → 主数据 → 本体知识工程 → AI 大模型，与 workspace 004/005/007 目录一一对应", 0)
CORE = [("数据治理方法论", "★★★★★", [("笔记库 · 数据治理方法论(23) · 数据架构与数据中台(21)", ""),
          ("公众号库 · 数据治理与主数据(50+) ｜ 项目库 · 数据治理(50+)", "")]),
        ("主数据 / 物料数据", "605 条", [("01-09 编号全生命周期闭环（编号目录即方法论）", ""),
          ("数据字典(34) · 规则与标准(37) · 编码切换(8) · 交付文档(10) · 调研(12)", "")]),
        ("本体与知识工程", "差异化方向", [("笔记库(23) + 项目库(50+) + 公众号库(50+) 三库专目录", ""),
          ("对应 workspace：004 本体建设 / 005 本体建模 / 007 知识工程", "")]),
        ("AI 大模型 / 企业架构", "★★★★", [("项目库 · AI大模型(50+) · 企业架构与数据架构(50+)", ""),
          ("公众号库 · AI 与大模型(50+)", "")])]
for i, (name, stars, rows) in enumerate(CORE):
    y = 100 + i * 98
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, y, 892, 88, f"core_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, 32, y, 4, 88, f"corebar_{i}"); solid(bar, C("008B00"))
    t = add(MSO_SHAPE.RECTANGLE, 48, y + 8, 320, 24, f"coret_{i}"); solid(t)
    box(t, [(name, 14.5, True, LGREEN)], PP_ALIGN.LEFT)
    badge(add, 700, y + 10, stars, 110)
    t2 = add(MSO_SHAPE.RECTANGLE, 48, y + 36, 820, 46, f"cored_{i}"); solid(t2)
    box(t2, [(rows[0][0], 10.5, False, INK), (rows[1][0], 10.5, False, GRAY)], PP_ALIGN.LEFT)

# ============ P3 工作支撑体系 ============
s3, add = new_slide(prs, "工作支撑体系：日常运转的三个个人库",
                    "项目交付沉淀 + 日常台账 + 战略层逻辑，构成工作侧完整支撑", 1)
WORK = [("项目知识库", "12,294 条 · 最大个人库",
         ["制造业数字化", "数据治理", "企业架构与数据架构", "本体知识工程", "AI 大模型"],
         "五大交付板块"),
        ("笔记知识库", "268 条 · 日常台账",
         ["ERP 与业务系统(15)", "角色权限与身份治理(17)", "流程管理(19)", "数据安全(6)", "行业案例(9)"],
         "五类日常主题"),
        ("核心逻辑库", "10 条 · 战略层",
         ["季总讲话", "信息化→数字化→智能化 三部曲", "智能体驱动转型路径"],
         "百丽数字化核心逻辑")]
for i, (name, cnt, items, foot) in enumerate(WORK):
    x = 32 + i * 304
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 100, 284, 330, f"work_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, x, 100, 4, 330, f"workbar_{i}"); solid(bar, C("6AC464"))
    t = add(MSO_SHAPE.RECTANGLE, x + 14, 110, 256, 26, f"workt_{i}"); solid(t)
    box(t, [(name, 15, True, LGREEN)])
    badge(add, x + 70, 142, cnt, 190)
    for k, it in enumerate(items):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 14, 180 + k * 34, 256, 28, f"workr_{i}_{k}")
        solid(b, C("F0F9EC"), C("CDDFC8"), 0.5)
        box(b, [(it, 10.5, False, INK)])
    t = add(MSO_SHAPE.RECTANGLE, x + 14, 352 + (34 if i == 0 else 0) if False else 352, 256, 20, f"workf_{i}"); solid(t)
    box(t, [(foot, 9.5, False, GRAY)])
band = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 444, 892, 36, "p3_band"); grad(band)
box(band, [("项目库以「五大交付板块」为骨架；笔记库覆盖系统·权限·流程·安全日常；核心逻辑库锚定战略话语体系", 10.5, False, GRAY)])

# ============ P4 外部订阅源 ============
s4, add = new_slide(prs, "外部订阅源：13 库 ≈ 12 万条持续输入",
                    "从专业补给到安全情报，按主题聚合的六大信息通道", 2)
SUBS = [("专业纵深补给", "≈5,100 条", "AI 时代数据治理实战(943)：DAMA/CDMP/CDGA 认证 · RAG 治理 · 知识图谱本体\n数据要素方案库(4,131)：各行业方案 PPT/DOC ｜ 数据模型决策(39)"),
        ("AI 前沿追踪", "≈3,900 条", "AI 人工智能(1,533，按年归档 2020-2026) · AI 技术与应用(2,265，Coding/Agent)\nAI 知识工程(61，本体/LLMWiki/RAG/图谱)"),
        ("安全情报", "104,609 条 · 每日更新", "信息安全备份：网络安全资讯流（规模最大的订阅库）"),
        ("管理与通识", "≈3,600 条", "识干家管理专家团(907)：战略/组织/营销/供应链/财务\n得到精选(2,738)：商业管理·经济金融·人文历史·听书书单"),
        ("技术与工业", "≈4,500 条", "万事屋的阿虚(4,090，数字生活工具) · 工业优品(337，IOT/工业 AI/预测性维护)\nHarbor 镜像仓库(49) · 流程管理(32，APQC/华为)")]
for i, (name, cnt, desc) in enumerate(SUBS):
    x, y = 32 + (i % 2) * 456, 100 + (i // 2) * 96
    w = 436
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, 86, f"sub_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, x, y, 4, 86, f"subbar_{i}"); solid(bar, C("A8DFA0"))
    t = add(MSO_SHAPE.RECTANGLE, x + 14, y + 8, 250, 24, f"subt_{i}"); solid(t)
    box(t, [(name, 14, True, LGREEN)], PP_ALIGN.LEFT)
    badge(add, x + 300, y + 10, cnt, 124)
    t2 = add(MSO_SHAPE.RECTANGLE, x + 14, y + 36, w - 28, 44, f"subd_{i}"); solid(t2)
    box(t2, [(line, 9.5, False, GRAY) for line in desc.split("\n")], PP_ALIGN.LEFT)
if True:
    x, y = 32 + 456, 100 + 2 * 96
    t6 = add(MSO_SHAPE.RECTANGLE, x, y, 436, 86, "sub_note"); solid(t6)
    box(t6, [("订阅策略", 13, True, LGREEN),
             ("专业纵深 × 前沿追踪 × 规模化安全备份，", 10.5, False, GRAY),
             ("与个人七库形成「输入—沉淀—输出」闭环", 10.5, False, GRAY)])

# ============ P5 生活与工具 + 总结 ============
s5, add = new_slide(prs, "个人生活与工具 & 体系总结",
                    "生活侧沉淀与工具资产，收束全图谱", 3)
LIFE = [("微信公众号库 · 生活侧", "3,662 条", ["历史与国学(25)", "法律实务(47)", "金融与银行(50+)", "健康医疗(7)", "职场与管理(50+)"]),
        ("百丽工具库", "4 项", ["2025 PPT 模版库", "2026 PPT 模版库", "2025/2026 基础模版", "日常交付直接复用"])]
for i, (name, cnt, items) in enumerate(LIFE):
    x = 32 + i * 456
    card = add(MSO_SHAPE.ROUNDED_RECTANGLE, x, 100, 436, 210, f"life_{i}"); grad(card)
    bar = add(MSO_SHAPE.RECTANGLE, x, 100, 4, 210, f"lifebar_{i}"); solid(bar, C("D3F0CE"))
    t = add(MSO_SHAPE.RECTANGLE, x + 14, 110, 300, 26, f"lifet_{i}"); solid(t)
    box(t, [(name, 14.5, True, LGREEN)], PP_ALIGN.LEFT)
    badge(add, x + 330, 112, cnt, 92)
    for k, it in enumerate(items):
        b = add(MSO_SHAPE.ROUNDED_RECTANGLE, x + 14, 146 + k * 30, 408, 26, f"lifer_{i}_{k}")
        solid(b, C("F5FBF2"), C("CDDFC8"), 0.5)
        box(b, [(it, 10.5, False, INK)], PP_ALIGN.LEFT)
concl = add(MSO_SHAPE.ROUNDED_RECTANGLE, 32, 336, 892, 100, "concl_band"); grad(concl)
t = add(MSO_SHAPE.RECTANGLE, 52, 344, 852, 84, "concl_txt"); solid(t)
box(t, [("体系总结：双轨四区，专业纵深为核心资产", 14, True, LGREEN),
        ("个人 7 库（≈1.7 万条）承载专业纵深与企业实践，订阅 13 库（≈12 万条）提供持续输入；", 11, False, INK),
        ("「物料主数据」沉淀最扎实（编号目录即方法论），「本体与知识工程」为差异化方向——四库贯穿、线上线下双轨合一。", 11, False, GRAY)])
foot = add(MSO_SHAPE.RECTANGLE, 32, 452, 892, 20, "src_foot"); solid(foot)
box(foot, [("生成：Javis · ima OpenAPI 扫描 · 2026-09-28", 9, False, GRAY)], PP_ALIGN.RIGHT)

# ===== 明亮纪律（全部页） =====
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print(f"built: {OUT}, {len(prs.slides.__iter__.__self__._sldIdLst)} slides")
