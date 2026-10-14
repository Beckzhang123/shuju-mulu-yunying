# -*- coding: utf-8 -*-
"""VI Build v2 · 图形化重构版
原则：逻辑用图说话（漏斗/时间轴/流水线/循环/矩阵/自绘图），文字降为图注；每页一眼看懂
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR
from pptx_designer.tools.text import text, multiline
from pptx_designer.tools.shapes import rrect, rect, arrow, oval, chevron
from pptx_designer.tools.layout import clean_save
from pptx_designer.diagrams import (
    DiagramStyle, Region, FunnelDiagram, FlowchartDiagram,
    TimelineDiagram, CycleDiagram, MatrixDiagram,
)

TPL = '/workspace/000百丽知识库/2026年PPT基础模版.pptx'
OUT = '/workspace/ppt_tasks/belle-dg-five-directions/build/百丽数据治理五方向汇报_2026.pptx'

FONT = '微软雅黑'
C = {'text_dark': '#0D0D0D', 'text_body': '#333333', 'text_muted': '#767676'}
G, GM, GL, GP = '#00B900', '#6AC464', '#B4DEB3', '#EAF6EA'
DG = '#3D8C3A'   # 深绿（浅底上的文字用）
BL, BP = '#4086EB', '#E8F1FD'
DB = '#1F5BB8'   # 深蓝
OR, OP = '#EF5630', '#FDEEE7'
AM = '#FFB200'
INK, BODY, MUT, LN = '#0D0D0D', '#333333', '#767676', '#D9D9D9'

prs = Presentation(TPL)

# ---------- 通用工具 ----------
def layout(name):
    for l in prs.slide_layouts:
        if l.name == name:
            return l
    raise KeyError(name)

def delete_slides(idx_list):
    for i in sorted(idx_list, reverse=True):
        xml_slides = prs.slides._sldIdLst
        slds = list(xml_slides)
        rId = slds[i].get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
        prs.part.drop_rel(rId)
        xml_slides.remove(slds[i])

def _rgb(h):
    return RGBColor.from_string(h.lstrip('#'))

def set_title(slide, txt, size=23):
    ph = slide.shapes.title
    ph.left, ph.top = Inches(0.66), Inches(0.34)
    ph.width, ph.height = Inches(9.6), Inches(0.58)
    ph.text_frame.clear(); ph.text_frame.text = txt
    ph.text_frame.vertical_anchor = 1
    for p in ph.text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.size = Pt(size); r.font.bold = True; r.font.name = FONT
            r.font.color.rgb = _rgb(INK)

def chapter_tag(slide, txt, color=G):
    rrect(slide, 10.85, 0.42, 1.82, 0.4, color, C=C)
    text(slide, 10.85, 0.47, 1.82, 0.3, txt, font_size=11, color='text_dark', bold=True, align='center', font_name=FONT, C=C)

def sub_note(slide, txt):
    text(slide, 0.68, 0.98, 11.5, 0.32, txt, font_size=11.5, color='text_muted', font_name=FONT, C=C)

def notes(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt

def chip(slide, x, y, w, h, txt, fill, tcolor='text_dark', size=12, bold=True, line=None):
    rrect(slide, x, y, w, h, fill, line=line, C=C)
    text(slide, x + 0.06, y + h/2 - 0.155, w - 0.12, 0.31, txt, font_size=size, color=tcolor, bold=bold, align='center', font_name=FONT, C=C)

def badge(slide, x, y, txt, fill, tcolor='text_dark', w=1.5):
    chip(slide, x, y, w, 0.36, txt, fill, tcolor, 9.5, False)

def num_circle(slide, cx, cy, d, n, fill, tcolor='text_dark', size=15):
    oval(slide, cx - d/2, cy - d/2, d, d, fill, C=C)
    text(slide, cx - d/2, cy - 0.16, d, 0.32, n, font_size=size, color=tcolor, bold=True, align='center', font_name=FONT, C=C)

def line(slide, x1, y1, x2, y2, color=LN, w=1.5, dash=None):
    ln = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = _rgb(color)
    ln.line.width = Pt(w)
    return ln

DST = lambda **kw: DiagramStyle(node_font_name=FONT if 'node_font_name' in DiagramStyle.__dataclass_fields__ else None, **kw) if False else DiagramStyle(**kw)
# DiagramStyle 不支持字体参数时用默认；统一用下面构造器
def dstyle(**kw):
    base = dict(node_fill=G, node_font_color='#0D0D0D', connector_color='#9CC19A',
                node_font_size_pt=13, node_corner_radius='rounded', arrow_enabled=True)
    base.update(kw)
    return DiagramStyle(**base)

def new_content(title_txt, subtitle='', ch=''):
    s = prs.slides.add_slide(layout('蓝白绿-新'))
    set_title(s, title_txt)
    if ch:
        chapter_tag(s, ch)
    if subtitle:
        sub_note(s, subtitle)
    return s

def section_slide(no, title, subs):
    s = prs.slides.add_slide(layout('章节页'))
    phs = sorted(s.placeholders, key=lambda p: p.placeholder_format.idx)
    head = phs[0]
    head.text_frame.clear(); head.text_frame.text = f'{no}  {title}'
    for p in head.text_frame.paragraphs:
        for r in p.runs:
            r.font.size = Pt(28); r.font.bold = True; r.font.name = FONT
    for i, sub in enumerate(subs):
        phs[i + 1].text_frame.text = '· ' + sub
    for ph in phs[len(subs) + 1:]:
        ph._element.getparent().remove(ph._element)
    return s

# ---------- 1. 框架页 ----------
cover = prs.slides[0]
cps = sorted(cover.placeholders, key=lambda p: p.top)
cps[0].text_frame.clear()
cps[0].text_frame.text = '让百丽的数据成为 AI 可消费、可信任的资产'
for p in cps[0].text_frame.paragraphs:
    for r in p.runs:
        r.font.size = Pt(30); r.font.bold = True; r.font.name = FONT
cps[1].text_frame.text = '2026年10月'
text(cover, 0.8, 2.78, 11.73, 0.4, '—— 数据治理方向全景调研 × 百丽五大治理方向汇报 ——',
     font_size=15, color='text_muted', align='center', font_name=FONT, C=C)
text(cover, 0.8, 3.32, 11.73, 0.35, '数据中台部 · 数据治理组', font_size=13, color='text_body', align='center', font_name=FONT, C=C)
notes(cover, '开场定调：今天只讲一件事——如何让百丽的数据，从给人看升级为 AI 能用且可信的资产。')

toc = prs.slides[2]
items = ['01  行业全景 —— 数据治理正在发生什么',
         '02  百丽总纲 —— 一个总纲，五个方向',
         '03  五方向详解 —— 目录 · 知识 · 血缘 · 质量 · 特征',
         '04  落地路径 —— 推进顺序 · 角色分工 · 价值度量']
phs = sorted(toc.placeholders, key=lambda p: p.placeholder_format.idx)
for i, ph in enumerate(phs):
    if i < 4:
        ph.text_frame.text = items[i]
    else:
        ph._element.getparent().remove(ph._element)
notes(toc, '四篇：先看行业全貌，再讲主张，逐个拆五方向，最后回答谁来做、怎么衡量。')

# ---------- 2. 第一篇 行业全景 ----------
section_slide('01', '行业全景', ['三条主线：传统现代化 · AI 数据治理兴起 · 架构重构',
                                '全景地图：14 族 · 398 方向', '价值实现路径（CDO 视角）', '与百丽最相关的五大行业信号'])

# ---- p4 三条主线：时间轴图形 ----
s = new_content('2025–2026 三条主线', '数据治理从单点工具，演变为分层、跨域、传统与前沿交织的能力体系', '01 行业全景')
TimelineDiagram({'events': [
    {'year': '主线一', 'title': '传统治理的现代化', 'label': 'DCMM 2.0 施行\n新增"数据资产"域 · 9 域 33 项\n过程合规 → 价值实现'},
    {'year': '主线二', 'title': 'AI 数据治理兴起', 'label': '结构化数据 → 多模态知识\n本体 / RAG / 向量 / Agent 记忆\nAI 反向赋能治理'},
    {'year': '主线三', 'title': '架构范式重构', 'label': 'Fabric / Mesh / 契约\n语义层 / 数据产品化\n重塑组织形态与底座'},
]}, dstyle(node_fill=G, node_font_color='#0D0D0D'), Region(0.5, 1.55, 12.3, 4.3)).render(s)
chip(s, 2.7, 6.5, 7.93, 0.52, '老治理升级标准 · 新治理长出 AI 专属领域 · 底座换范式', GP, 'text_body', 13, False)
notes(s, '三条主线：老治理升级标准、新治理长出AI专属领域、底座换范式。对百丽最重要的是主线二——直接决定五个方向选题。')

# ---- p5 全景地图：14 族积木墙 ----
s = new_content('全景地图：14 族 · 398 方向', '任何企业都不可能全做——必须做减法', '01 行业全景')
zones = [
    ('治理基础', G, [('A', 22, '顶层与体系'), ('B', 37, '架构与工程'), ('C', 38, '元数据语义')]),
    ('质量信任', DG, [('D', 17, '数据质量'), ('E', 37, '安全合规')]),
    ('资产流通', BL, [('F', 25, '资产与要素'), ('G', 14, '共享流通')]),
    ('融合工程', GM, [('H', 9, '流程融合'), ('I', 16, '标签知识'), ('J', 13, '平台工程')]),
    ('AI 双域', DB, [('L', 45, 'AI 数据治理'), ('M', 23, 'AI 治理')]),
    ('前沿', AM, [('N', 21, '新兴与前沿')]),
]
x0, y = 0.66, 1.5
col_x = x0 + 1.32
tile_w, tile_h, gap = 2.32, 1.02, 0.14
for zname, zc, tiles in zones:
    total_w = len(tiles) * tile_w + (len(tiles) - 1) * gap
    chip(s, x0, y + (tile_h - 0.5) / 2, 1.2, 0.5, zname, zc, 'text_dark' if zc not in (AM,) else 'text_dark', 11)
    tx = col_x
    for letter, cnt, nm in tiles:
        rrect(s, tx, y, tile_w, tile_h, '#FFFFFF', line=LN, C=C)
        rect(s, tx, y, 0.09, tile_h, zc, C=C)
        text(s, tx + 0.16, y + 0.08, 0.62, 0.5, letter, font_size=24, color=zc if zc != AM else '#B77E00', bold=True, font_name=FONT, C=C)
        text(s, tx + 0.72, y + 0.14, 1.0, 0.42, str(cnt), font_size=20, color='text_dark', bold=True, align='right', font_name=FONT, C=C)
        text(s, tx + 0.72, y + 0.56, 1.5, 0.32, nm, font_size=10, color='text_muted', align='right', font_name=FONT, C=C)
        tx += tile_w + gap
    y += tile_h + 0.16
# K 大条 + 398 数字块
rrect(s, col_x, y, 5 * tile_w + 4 * gap, 0.92, OP, line=None, C=C)
text(s, col_x + 0.2, y + 0.13, 1.6, 0.5, 'K', font_size=22, color=OR, bold=True, font_name=FONT, C=C)
text(s, col_x + 0.72, y + 0.2, 0.9, 0.42, '81', font_size=18, color='text_dark', bold=True, font_name=FONT, C=C)
text(s, col_x + 1.7, y + 0.28, 9.4, 0.4, '专业领域治理 —— 金融 / 零售 / 制造 / 鞋服等 46 个行业域', font_size=12, color='text_body', font_name=FONT, C=C)
rrect(s, 11.05, 1.5, 1.62, 1.7, G, C=C)
text(s, 11.05, 1.66, 1.62, 0.8, '398', font_size=40, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, 11.05, 2.56, 1.62, 0.5, '个方向', font_size=12, color='text_dark', align='center', font_name=FONT, C=C)
notes(s, '14个族398个方向，只要一个印象：地图很大，必须做减法。百丽的减法答案在第二篇。')

# ---- p6 价值路径：上升阶梯 ----
s = new_content('价值实现路径（CDO 视角）', '治理投入必须落到四个价值层次', '01 行业全景')
steps = [
    ('降本', G, '475 万小时', '招行节约人工（提效代表值）', '安踏一致性 65%→92% · 国网释放 110TB'),
    ('提效', DG, '94–99%', 'Atlan 上下文层 Text-to-SQL 准确率', '从 10–31% 提升 · 招行 475 万小时'),
    ('控险', BL, '30 亿$', 'SEC off-channel 累计罚款', 'EU AI Act 最高罚 7% 营收'),
    ('增值', OR, '37.86 亿', 'A 股 136 家数据入表金额', 'Mastercard 数据服务占比约 40%'),
]
base_y = 6.35
sw, sh = 2.9, 1.15
for i, (name, ac, big, biglab, cases) in enumerate(steps):
    x = 0.66 + i * 3.05
    h = sh + i * 1.05
    rrect(s, x, base_y - h, sw, h, ac, C=C)
    text(s, x, base_y - h + 0.06, sw, 0.4, name, font_size=16, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    text(s, x, base_y - h + 0.44, sw, 0.5, big, font_size=24, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    text(s, x, base_y - h + 0.94, sw, 0.32, biglab, font_size=9, color='text_body', align='center', font_name=FONT, C=C)
    if i < 3:
        arrow(s, x + sw + 0.03, base_y - h - 0.34, 0.34, 0.3, GL, C=C)
    text(s, x - 0.05, base_y + 0.12, sw + 0.1, 0.62, cases, font_size=9.5, color='text_muted', align='center', font_name=FONT, C=C)
chip(s, 0.66, 1.5, 12.0, 0.44, 'v6 补充层：断点消解 · 制造数据致效 · AI 语义基座', '#F4F6F4', 'text_muted', 11, False)
notes(s, '重点看提效：上下文层让Text-to-SQL从百分之十几到九成以上——目录AI化的商业证据，方向一的底气。')

# ---- p7 筛选漏斗：398→5（自绘漏斗，品牌色可控）----
s = new_content('从 398 到 5：百丽怎么做减法', '不是拍脑袋选题——每个方向背后都有 S / A 级证据锚点', '01 行业全景')
fstages = [('14 族 · 398 个方向', BL, '#FFFFFF', 11.4), ('S / A 级行业证据', GM, '#0D0D0D', 9.3),
           ('× 百丽现状匹配', G, '#0D0D0D', 7.2), ('5 个方向', DG, '#FFFFFF', 5.1)]
fy = 1.42
for label, fill, tc, w in fstages:
    rrect(s, 6.67 - w/2, fy, w, 0.62, fill, C=C)
    text(s, 6.67 - w/2, fy + 0.13, w, 0.36, label, font_size=14.5, color=tc, bold=True, align='center', font_name=FONT, C=C)
    fy += 0.71
sig = [('C15 语义上下文层 · A', '① 目录升级', G), ('I8 RAG 知识库 · A', '② 知识治理', GM),
       ('C3 血缘影响分析 · S', '③ 血缘解析', BL), ('D17 ISO 5259 · S', '④ 质量准入', DG),
       ('I15 特征商店治理 · S', '⑤ 特征治理', OR)]
for i, (sg, d, ac) in enumerate(sig):
    x = 0.7 + i * 2.44
    chip(s, x, 4.5, 2.3, 0.48, sg, '#FFFFFF', 'text_body', 9.5, False, line=LN)
    arrow(s, x + 1.0, 5.04, 0.3, 0.26, GL, C=C)
    chip(s, x, 5.34, 2.3, 0.58, d, ac, 'text_dark', 13)
text(s, 0.66, 6.35, 12.0, 0.4, '筛选逻辑：398 方向 × 证据等级 × 百丽现状 → 五个信号一一对应五个方向', font_size=12, color='text_muted', align='center', font_name=FONT, C=C)
notes(s, '398个方向用证据等级和百丽现状交叉筛选，收敛到五个信号，正好一一对应五个方向。')

# ---------- 3. 第二篇 百丽总纲 ----------
section_slide('02', '百丽总纲', ['一个总纲：AI 可消费、可信任', '总体架构图', '五方向总览'])

# ---- p9 总纲：链式五步 ----
s = prs.slides.add_slide(layout('白绿渐变+点'))
text(s, 0.8, 1.55, 11.73, 0.4, '总纲', font_size=15, color='text_muted', bold=True, align='center', font_name=FONT, C=C)
text(s, 0.8, 2.0, 11.73, 0.8, '让百丽的数据成为 AI 可消费、可信任的资产', font_size=31, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
caps = [('装得下', '目录', G), ('填得满', '知识', GM), ('连得上', '血缘', BL), ('信得过', '质量', DG), ('用得上', '特征', OR)]
for i, (k, v, ac) in enumerate(caps):
    x = 1.02 + i * 2.32
    rrect(s, x, 3.35, 1.9, 1.42, '#FFFFFF', line=ac, C=C)
    text(s, x, 3.55, 1.9, 0.5, k, font_size=19, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    text(s, x, 4.2, 1.9, 0.35, f'（{v}）', font_size=12.5, color='text_muted', align='center', font_name=FONT, C=C)
    if i < 4:
        arrow(s, x + 1.94, 3.93, 0.34, 0.28, ac if ac != DG else GL, C=C)
text(s, 0.8, 5.35, 11.73, 0.4, '五个方向 = 这一件事的五个侧面', font_size=14, color='text_body', align='center', font_name=FONT, C=C)
notes(s, '记住五个词：装得下、填得满、连得上、信得过、用得上。目录载体、知识内容、血缘连接、质量信任、特征供给。')

# ---- p10 架构图（增强版）----
s = new_content('总体架构：一件事的五个侧面', '', '02 百丽总纲')
rrect(s, 2.4, 1.4, 8.53, 0.92, G, C=C)
text(s, 2.4, 1.58, 8.53, 0.5, '总纲：让百丽的数据成为 AI 可消费、可信任的资产', font_size=18, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
arrow(s, 6.47, 2.42, 0.4, 0.44, GM, C=C)
dirs5 = [('1', '目录升级', '装得下 · 载体', G), ('2', '知识治理', '填得满 · 内容', GM),
         ('3', '血缘解析', '连得上 · 连接', BL), ('4', '质量准入', '信得过 · 信任', DG),
         ('5', '特征治理', '用得上 · 供给', OR)]
for i, (n, t, sub, ac) in enumerate(dirs5):
    x = 0.72 + i * 2.44
    rrect(s, x, 3.0, 2.24, 2.0, '#FFFFFF', line=ac, C=C)
    num_circle(s, x + 1.12, 3.38, 0.5, n, ac, 'text_dark', 16)
    text(s, x, 3.72, 2.24, 0.4, t, font_size=15, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    text(s, x, 4.2, 2.24, 0.35, sub, font_size=11.5, color='text_muted', align='center', font_name=FONT, C=C)
    line(s, x + 1.12, 5.0, x + 1.12, 5.42, ac if ac != DG else GM, 1.8)
    line(s, 0.72 + 1.12 if i == 0 else 12.96 - 0.6 if i == 4 else x + 1.12, 5.42, 6.67, 5.42, '#FFFFFF', 0.1)  # 占位避免
line(s, 1.84, 5.42, 11.5, 5.42, GM, 2.2)
arrow(s, 6.47, 5.44, 0.4, 0.4, GM, C=C)
rrect(s, 2.4, 5.95, 8.53, 0.78, BP, C=C)
text(s, 2.4, 6.12, 8.53, 0.45, '共同角色：治理组输出方法论 + 策划，交付部门执行', font_size=15, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
notes(s, '从上往下：总纲定方向，五方向分工互不重叠，底部组织保障——治理组当大脑，交付部门当手脚。')

# ---- p11 五方向总览：循环图 ----
s = new_content('五方向总览', '五个侧面转成一个飞轮——缺一不可', '02 百丽总纲')
CycleDiagram({'nodes': [
    {'label': '① 目录升级\n装得下 · 载体', 'fill_role': G, 'font_color_role': '#0D0D0D'},
    {'label': '② 知识治理\n填得满 · 内容', 'fill_role': GM, 'font_color_role': '#0D0D0D'},
    {'label': '③ 血缘解析\n连得上 · 连接', 'fill_role': BL, 'font_color_role': '#FFFFFF'},
    {'label': '④ 质量准入\n信得过 · 信任', 'fill_role': DG, 'font_color_role': '#FFFFFF'},
    {'label': '⑤ 特征治理\n用得上 · 供给', 'fill_role': OR, 'font_color_role': '#FFFFFF'},
]}, dstyle(node_font_size_pt=13), Region(3.9, 1.35, 5.6, 5.3)).render(s)
text(s, 0.66, 3.4, 3.1, 1.6, '一个目标\nAI 可消费\n可信任的资产', font_size=16, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, 9.9, 3.4, 2.8, 1.6, '统一展开格式\n定位（痛点/目标/\n度量/边界）\n＋ 六大工作模块', font_size=12, color='text_body', align='center', font_name=FONT, C=C)
notes(s, '五个方向转成飞轮：目录承载、知识填充、血缘连接、质量背书、特征供给，缺一角就转不动。')

# ---------- 4. 第三篇 五方向详解 ----------
section_slide('03', '五方向详解', ['统一格式：方向定位（痛点 / 目标 / 度量 / 边界）＋ 六大工作模块',
                                   '方向一 目录 · 方向二 知识 · 方向三 血缘',
                                   '方向四 质量 · 方向五 特征'])

def position_page(no, title, kw, pains, goals, metrics, evidence, boundary, accent):
    """转变图：现在(灰) → 大箭头 → 将来(绿)，底部判据/证据/边界"""
    ac = accent
    s = new_content(f'方向{"一二三四五"[no-1]} · {title}', kw, '03 五方向详解')
    # 现在（灰区）
    rrect(s, 0.66, 1.42, 4.4, 3.4, '#F2F3F2', line=LN, C=C)
    chip(s, 0.9, 1.56, 1.5, 0.42, '现在', '#B9BDB9', 'text_dark', 12)
    for i, p in enumerate(pains):
        y = 2.12 + i * 0.86
        rrect(s, 0.92, y, 3.88, 0.7, '#FFFFFF', line=LN, C=C)
        text(s, 1.08, y + 0.07, 0.4, 0.5, '✗', font_size=15, color=OR, bold=True, font_name=FONT, C=C)
        text(s, 1.45, y + 0.11, 3.28, 0.52, p, font_size=11.5, color='text_body', font_name=FONT, C=C)
    # 中央箭头
    chevron(s, 5.28, 2.55, 2.78, 1.5, ac, C=C)
    text(s, 5.24, 2.82, 2.4, 0.45, f'方向{ "一二三四五"[no-1] }', font_size=15, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    text(s, 5.24, 3.3, 2.4, 0.4, title, font_size=13, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    # 将来（绿区）
    rrect(s, 8.28, 1.42, 4.4, 3.4, GP, line=GL, C=C)
    chip(s, 8.52, 1.56, 1.5, 0.42, '将来', ac, 'text_dark', 12)
    for i, g in enumerate(goals):
        y = 2.12 + i * 0.86
        rrect(s, 8.54, y, 3.88, 0.7, '#FFFFFF', line=GL, C=C)
        text(s, 8.7, y + 0.07, 0.4, 0.5, '✓', font_size=15, color=ac if ac != OR else DG, bold=True, font_name=FONT, C=C)
        text(s, 9.06, y + 0.11, 3.28, 0.52, g, font_size=11.5, color='text_dark', bold=True, font_name=FONT, C=C)
    # 底部：判据 / 证据 / 边界
    rrect(s, 0.66, 5.05, 7.6, 1.72, '#FFFFFF', line=LN, C=C)
    text(s, 0.88, 5.16, 2.0, 0.32, '成功判据', font_size=12.5, color='text_dark', bold=True, font_name=FONT, C=C)
    mx = 0.88
    for m in metrics:
        w = 0.36 + len(m) * 0.115
        chip(s, mx, 5.55, w, 0.44, m, GP, 'text_body', 10.5, False)
        mx += w + 0.16
    text(s, 0.88, 6.16, 7.14, 0.5, '证据：' + evidence, font_size=9.5, color='text_muted', font_name=FONT, C=C)
    rrect(s, 8.44, 5.05, 4.24, 1.72, OP, line=None, C=C)
    text(s, 8.64, 5.16, 2.4, 0.32, '⚠ 边界（不做）', font_size=12.5, color='text_dark', bold=True, font_name=FONT, C=C)
    multiline(s, 8.64, 5.55, 3.9, 1.1, boundary, font_size=10.5, color='text_body', font_name=FONT, C=C, line_spacing=1.3)
    return s

def pipeline_page(no, title, subtitle, mods, outputs, accent, ch='03 五方向详解'):
    """六模块：自绘流水线（责任方着色）+ 产出物条"""
    s = new_content(f'方向{"一二三四五"[no-1]} · {title}：实施流水线', subtitle, ch)
    stage_colors = {'业务域': G, '治理组': GM, '平台组': BL}
    # 责任图例
    lx = 0.66
    for owner, c in stage_colors.items():
        chip(s, lx, 1.5, 1.72, 0.4, owner, c, '#0D0D0D' if c != BL else '#FFFFFF', 10.5)
        lx += 1.9
    text(s, 6.5, 1.55, 6.2, 0.36, '→ 六步依次推进，颜色 = 责任方', font_size=10.5, color='text_muted', font_name=FONT, C=C)
    # 流水线节点
    x0, y0, nw, nh, gp = 0.66, 2.3, 1.87, 1.06, 0.16
    for i, (n, t, owner) in enumerate(mods):
        x = x0 + i * (nw + gp)
        c = stage_colors[owner]
        tc = '#FFFFFF' if owner == '平台组' else '#0D0D0D'
        rrect(s, x, y0, nw, nh, c, C=C)
        text(s, x + 0.06, y0 + 0.1, nw - 0.12, 0.56, f'{n} {t}', font_size=11.5, color=tc, bold=True, align='center', font_name=FONT, C=C)
        text(s, x + 0.06, y0 + 0.7, nw - 0.12, 0.3, '· ' + owner + ' ·', font_size=9, color=tc, align='center', font_name=FONT, C=C)
        if i < len(mods) - 1:
            arrow(s, x + nw + 0.015, y0 + nh/2 - 0.12, 0.13, 0.24, '#9CC19A', C=C)
    # 每步说明
    for i, (n, t, owner) in enumerate(mods):
        x = x0 + i * (nw + gp)
        text(s, x, 3.62, nw, 1.0, outputs[i], font_size=9.5, color='text_body', font_name=FONT, C=C)
    # 产出物条
    rrect(s, 0.66, 5.35, 12.0, 1.3, GP, C=C)
    text(s, 0.88, 5.5, 11.5, 0.35, '方法论产出（治理组 → 交付部门）', font_size=12, color='text_dark', bold=True, font_name=FONT, C=C)
    ox = 0.88
    for o in outputs[6:]:
        w = 0.4 + len(o) * 0.14
        chip(s, ox, 5.95, w, 0.46, o, '#FFFFFF', 'text_body', 10.5, False, line=GL)
        ox += w + 0.22
    return s

# ---- 方向一 ----
position_page(1, '数据资产目录升级', '目录从"给人用"升级为"也给 AI 消费"',
    ['有目录、无地图：业务词 ↔ 表字段对不上', '字段无业务含义，AI 读不懂"人看的 UI"', '指标 / 标签 / 非结构化各自孤立'],
    ['机器可读、语义明确、关联完整', 'Agent 通过 API/MCP 消费"已认证资产"', '消费遥测驱动目录持续迭代'],
    ['认证资产数', 'Agent 问数命中率', '推荐采纳率', 'S/A 级占比'],
    'C14 目录运营（A）· C15 语义上下文层（A）· I27 AI 就绪度（B）',
    ['不全量覆盖（挑高频）', '不重建 / 不采购平台'], G)
notes(prs.slides[-1], 'Atlan 94-99%准确率来自这一层。三个不做：挑高频做深、自研轻量、不买重型平台。')

pipeline_page(1, '目录升级', '补语义 → 建标准 → 开接口 → 让目录活起来',
    [('①', '语义补充', '业务域'), ('②', '属性扩展', '业务域'), ('③', '就绪度评级', '治理组'),
     ('④', '资产一页', '治理组'), ('⑤', '服务化 API/MCP', '平台组'), ('⑥', '消费遥测', '平台组')],
    ['术语表双向映射\n指标"户口页"',
     'AI 适配四类属性\n（模型/特征/格式/关联）',
     'S/A/B/C 四级\n+ 时效/漂移/追溯/权限',
     '按 L3 业务对象\n整合四类资产',
     'Agent 可调认证指标\n三级权限',
     '热度/采纳率\n无访问清单'],
    ['《资产语义补充指南》', '《AI 就绪度评级标准》', '《目录服务化实施指南》'], G)
notes(prs.slides[-1], '六步流水线：①②业务域补语义，③④治理组建标准，⑤平台组开接口，⑥遥测让它活起来。')

# ---- 方向二 ----
position_page(2, '知识治理', '构建知识资产目录（非结构化侧内容底座）',
    ['知识散落在文档、工作群、人脑', '文档未治理 → RAG 没语料', '买手经验随人走、沉淀不下'],
    ['文档→知识→规则→经验 四级递进', '人机共用知识资产目录，可被 AI 调用', 'AI 生成内容可溯源、可信'],
    ['目录覆盖率', 'RAG 检索命中率', '条目复用率', '问答采纳率', '新鲜度达标率'],
    'I8 RAG 知识库（A）· M7 知识资产目录（S）· C37 制度规则本体（A）· I40 隐性经验（A）',
    ['只管制度与业务文档', '隐性经验单岗位试点（买手）', '不建重型知识平台'], GM)
notes(prs.slides[-1], '文档治理就是RAG的数据治理——没有入库规范和新鲜度标准，RAG就是无米之炊。隐性经验先选买手。')

pipeline_page(2, '知识治理', '文档 → 知识 → 规则 → 经验，一条流水线',
    [('①', '文档知识化', '业务域'), ('②', '知识资产目录', '治理组'), ('③', 'RAG 语料治理', '治理组'),
     ('④', '制度规则化', '治理组'), ('⑤', '隐性经验编码', '业务域'), ('⑥', '知识溯源', '平台组')],
    ['分段/摘要/密级\n生效失效管理',
     '人机共用分类\n权威度/新鲜度',
     '分块/Embedding\n检索与更新',
     '条款级规则结构化\n对接质量规则',
     '买手问答\n→ 结构化条目',
     '来源标识\nAIGC 标注'],
    ['《知识资产目录规范》', '《RAG 语料治理指南》', '《隐性经验萃取模板》'], GM)
notes(prs.slides[-1], '六模块一条流水线，每环都有标准产出，共五份规范指南。')

# ---- 方向三 ----
position_page(3, '血缘自动解析', '让指标目录与业务目录建立连接',
    ['指标与表无映射，血缘未成体系', '口径变更下游不知情', '"数从何来、错在哪层"说不清'],
    ['指标 ↔ 业务对象自动关联', '口径变更 → 自动影响分析', '溯源链路清晰可见'],
    ['字段级血缘覆盖率', '口径唯一率 100%', '变更影响响应时长', '解析准确率'],
    'C3 血缘与影响分析（S）· C27 指标全生命周期（S）· 恒丰银行解析准确率 98%',
    ['AI 解析保留人工复核', '非 SQL 逻辑放二期', '不追求一次全量'], BL)
notes(prs.slides[-1], '技术风险最低、见效最直观——恒丰已做到98%。AI解析必须留人工复核，先啃核心指标。')

pipeline_page(3, '血缘解析', '从"事后救火"到"改前知影响"',
    [('①', '血缘自动解析', '平台组'), ('②', '指标-业务映射', '治理组'), ('③', '指标关系图谱', '平台组'),
     ('④', '变更影响分析', '治理组'), ('⑤', '变更通知', '平台组'), ('⑥', '解析质量校验', '治理组')],
    ['SQL 解析 + LLM\n对标恒丰 98%',
     '指标→口径→字段\n→表→源系统',
     '派生/同义/替代\n互斥关系',
     '改口径 → 自动列出\n受影响报表/看板',
     'Schema 变更\n自动通知下游',
     '准确率抽检\n人工补录通道'],
    ['《血缘自动解析方法论》', '《指标-业务对象映射规范》', '《口径变更影响分析指南》'], BL)
notes(prs.slides[-1], '核心价值在第④步影响分析：谁改口径，系统自动告诉他下游有多少报表要跟着改。')

# ---- 方向四 ----
position_page(4, 'AI 数据质量准入', '为 AI 重新定义数据质量标准 + 闭环',
    ['质量强理念、弱度量', '"供得出 → 供得准"之间是真空', '数据不真实 → AI 幻觉放大'],
    ['6-8 项 AI 质量准入标准', '发现→评估→整改→复评 闭环', '质量结果回流就绪度评级'],
    ['A/S 级数据源占比', '问数质量失败率 ↓', '告警 72h 响应率', '漂移检出率'],
    'D17 AI 数据质量标准（S，ISO/IEC 5259）· D11 规则自动发现（A）',
    ['15 项度量裁到 6-8 项', '不做全量质量工程', '与方向一评级打通'], DG)
notes(prs.slides[-1], '给AI设进场安检。ISO 5259裁剪到6-8项落地——标准太重没人执行。质量结果回流方向一。')

pipeline_page(4, '质量准入', '一道闸门 + 一个闭环',
    [('①', '标准定义', '治理组'), ('②', '准入分级', '治理组'), ('③', '规则自动生成', '平台组'),
     ('④', '动态监控', '平台组'), ('⑤', '闭环整改', '业务域'), ('⑥', '评级打通', '治理组')],
    ['ISO 5259 裁剪\n6-8 项度量',
     'B/C 级禁止直接喂 AI\n硬闸门',
     'SQL/日志解析\n→ 规则初稿',
     '训练/推理/漂移\n三类规则告警',
     '72h 响应\n修复/降级/复评',
     '质量结果 →\nS/A/B/C 评级输入'],
    ['《AI 数据质量准入标准》', '《质量提升闭环指南》', '《AI 数据源分级准入清单》'], DG)
notes(prs.slides[-1], '最有力是第②步：B/C级数据禁止直接喂AI——硬闸门。72小时响应让闭环有牙齿。')

# ---- 方向五 ----
position_page(5, '特征工程与特征商店治理', '特征可发现、可复用、可治理，防两本账',
    ['标签目录（BI）与特征库（ML）两本账', '特征定义/版本/血缘无治理', '模型因特征质量失败、重复开发'],
    ['标签-特征一体目录（同源）', '训练与推理特征一致', '先"说得清"，再"存得住"'],
    ['特征复用率', '模型特征失败率 ↓', '特征-标签一致率', '训练-推理一致性'],
    'I15 特征商店治理（S）· Feast（Linux 基金会）· Tecton（企业级一致性）',
    ['不建重型特征平台', '无 AI 场景消费的特征不建'], OR)
notes(prs.slides[-1], '最重要纪律：无场景不建特征——没有消费方的特征就是库存。先目录+血缘，后商店。')

pipeline_page(5, '特征治理', '先"说得清"，再"存得住、复用得了"',
    [('①', '特征目录', '平台组'), ('②', '特征血缘', '平台组'), ('③', '特征版本', '业务域'),
     ('④', '标签-特征一体', '治理组'), ('⑤', '特征质量', '平台组'), ('⑥', '特征商店治理', '平台组')],
    ['定义/分类/发现\n与指标标签挂接',
     '特征 → 来源\n字段/指标追溯',
     '版本管理\n训练推理一致',
     '同源同目录\n全局架构红线',
     '缺失率/漂移\n合理性规则',
     '复用/权限/SLA\n自研轻量'],
    ['《特征治理方法论》', '《标签-特征一体目录规范》', '《特征质量规则标准》'], OR)
notes(prs.slides[-1], '第④步标签-特征同源同目录是全局架构红线——五方向里唯一要防重复建设的地方。')

# ---------- 5. 第四篇 落地路径 ----------
section_slide('04', '落地路径', ['五方向的内在关系', '推进顺序与试点选择', '治理组角色与价值度量', '结语与下一步'])

# ---- p24 内在关系：中心辐射生态图 ----
s = new_content('五方向的内在关系', '一个中心 · 五个侧面 · 缺一不可', '04 落地路径')
import math
cx, cy, rx, ry = 6.67, 4.15, 4.15, 2.25
sats = [
    ('1 目录升级', '承载', '所有资产与知识\n挂进目录供 AI 消费', G, -90),
    ('2 知识治理', '填充', '知识资产目录\n= 目录的知识延伸', GM, -18),
    ('3 血缘解析', '连接', '打通指标 ↔ 业务目录\n目录"可用"的前提', BL, 54),
    ('4 质量准入', '背书', '质量闸门 + 结果\n反哺就绪度评级', DG, 126),
    ('5 特征治理', '供给', '指标/标签加工成\n模型可消费特征', OR, 198),
]
# 中心
oval(s, cx - 1.35, cy - 1.05, 2.7, 2.1, G, C=C)
text(s, cx - 1.35, cy - 0.75, 2.7, 0.5, 'AI 可消费', font_size=17, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, cx - 1.35, cy - 0.25, 2.7, 0.5, '可信任的资产', font_size=17, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
for name, role, desc, ac, ang in sats:
    a = math.radians(ang)
    sx, sy = cx + rx * math.cos(a), cy + ry * math.sin(a)
    line(s, cx + 1.1 * math.cos(a), cy + 0.85 * math.sin(a), sx - 0.95 * math.cos(a), sy - 0.42 * math.sin(a), GL, 2.2)
    rrect(s, sx - 0.98, sy - 0.44, 1.96, 0.88, ac, C=C)
    text(s, sx - 0.98, sy - 0.36, 1.96, 0.34, name, font_size=12.5, color='#0D0D0D' if ac not in (BL, DG) else '#FFFFFF', bold=True, align='center', font_name=FONT, C=C)
    text(s, sx - 0.98, sy + 0.02, 1.96, 0.3, '· ' + role + ' ·', font_size=10, color='#0D0D0D' if ac not in (BL, DG) else '#E8F1FD', align='center', font_name=FONT, C=C)
    # 角色说明放外侧
    if ang in (-90, -18):
        text(s, sx - 1.1, sy + 0.5, 2.2, 0.62, desc, font_size=9, color='text_muted', align='center', font_name=FONT, C=C)
    else:
        text(s, sx - 1.1, sy - 1.12, 2.2, 0.62, desc, font_size=9, color='text_muted', align='center', font_name=FONT, C=C)
rrect(s, 0.66, 6.6, 12.0, 0.5, OP, C=C)
text(s, 0.66, 6.68, 12.0, 0.34, '⚠ 全局架构红线：标签-特征同源同目录，防止 BI / ML 两本账', font_size=12, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
notes(s, '目录承载、知识填充、血缘连接、质量背书、特征供给——砍掉任何一个，AI可消费可信任就缺一角。')

# ---- p25 推进路线：时间轴 + 试点 ----
s = new_content('推进顺序与试点选择', '目录先行 · 单点验证 · 滚动展开', '04 落地路径')
TimelineDiagram({'events': [
    {'year': '第 1 步', 'title': '目录升级先行', 'label': '试点：高频资产语义补充\nAI 就绪度评级首发'},
    {'year': '第 2 步', 'title': '血缘 + 质量搭车', 'label': '试点：核心指标血缘\n经营分析域质量准入'},
    {'year': '第 3 步', 'title': '知识治理轻启动', 'label': '试点：买手岗位\n隐性经验萃取'},
    {'year': '第 4 步', 'title': '特征治理跟进', 'label': '试点：选品 / 推荐场景\n先目录血缘后商店'},
]}, dstyle(node_fill=G), Region(0.62, 1.6, 12.1, 4.2)).render(s)
chip(s, 0.66, 6.15, 12.0, 0.5, '每个方向只选一个最小可验证试点，成功后再放大——避免大兵团作战', GP, 'text_body', 12, False)
notes(s, '节奏：目录先行、单点验证、滚动展开。每个方向选最小试点，成功再放大。')

# ---- p26 治理组角色：矩阵 + 大脑/手脚 ----
s = new_content('治理组的角色：大脑 + 手脚', '治理组输出方法论与策划，交付部门执行', '04 落地路径')
# 顶部：大脑→手脚 流
rrect(s, 0.66, 1.45, 2.5, 1.05, G, C=C)
text(s, 0.66, 1.62, 2.5, 0.4, '治理组', font_size=16, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, 0.66, 2.06, 2.5, 0.32, '（大脑 · 3 人）', font_size=11, color='text_dark', align='center', font_name=FONT, C=C)
arrow(s, 3.3, 1.82, 0.55, 0.32, GM, C=C)
outs4 = ['方法论手册', '实施指南/模板', '落地策划', '赋能培训']
for i, o in enumerate(outs4):
    chip(s, 4.0 + i * 1.72, 1.5, 1.6, 0.48, o, GL, 'text_dark', 10.5)
arrow(s, 11.05, 1.82, 0.55, 0.32, GM, C=C)
rrect(s, 11.7, 1.45, 0.96, 1.05, BL, C=C)
text(s, 11.7, 1.68, 0.96, 0.6, '交付\n部门', font_size=13, color='#FFFFFF', bold=True, align='center', font_name=FONT, C=C)
rows26 = [
    ('① 目录', G, '目录 AI 化方法论 + 就绪度评级', '升级试点 + 部门培训', '业务域 + 平台组'),
    ('② 知识', GM, '知识治理方法论 + 目录规范', '买手知识试点', '知识库 + 制度归口'),
    ('③ 血缘', BL, '血缘解析方法论 + 映射规范', '核心指标试点', '数仓组 + 平台组'),
    ('④ 质量', DG, '质量准入标准 + 闭环指南', '经营分析域试点', '数仓组 + 业务域'),
    ('⑤ 特征', OR, '特征治理方法论 + 一体目录', '选品/推荐试点', 'AI 模型组 + 平台组'),
]
coldefs = [('方法论（大脑产出）', 2.52, 4.35), ('落地策划（推动产出）', 7.07, 2.9), ('主要执行方', 10.13, 2.53)]
for t, x, w in coldefs:
    text(s, x, 2.62, w, 0.3, t, font_size=11, color='text_muted', bold=True, font_name=FONT, C=C)
ry = 2.98
for name, ac, m, p2, ex in rows26:
    chip(s, 0.66, ry, 1.7, 0.56, name, ac, 'text_dark', 11.5)
    for (t, x, w), val in zip(coldefs, [m, p2, ex]):
        rrect(s, x, ry, w, 0.56, '#FFFFFF', line=LN, C=C)
        text(s, x + 0.14, ry + 0.13, w - 0.24, 0.34, val, font_size=10.5, color='text_body', font_name=FONT, C=C)
    ry += 0.64
rrect(s, 0.66, 6.28, 12.0, 0.78, GP, C=C)
text(s, 0.66, 6.38, 12.0, 0.36, '价值度量：不是"管了多少数据"，而是"输出了多少套被采纳执行的方法论"', font_size=12.5, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, 0.66, 6.74, 12.0, 0.28, '方法论采纳率 · 部门执行覆盖率 · 复盘迭代次数', font_size=11, color='text_body', align='center', font_name=FONT, C=C)
notes(s, '治理组只有几个人，必须当大脑而非手脚。考核看三个数：采纳率、覆盖率、迭代次数。')

# ---- p27 结语 ----
s = prs.slides.add_slide(layout('2026结尾'))
text(s, 0.8, 1.7, 11.73, 0.7, '装得下 · 填得满 · 连得上 · 信得过 · 用得上', font_size=30, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, 0.8, 2.55, 11.73, 0.5, '让百丽的数据成为 AI 可消费、可信任的资产', font_size=18, color='text_body', align='center', font_name=FONT, C=C)
text(s, 0.8, 3.35, 11.73, 0.35, '下一步（建议 30 天内启动）', font_size=14, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
steps = ['① 方向一启动：高频资产语义补充 + AI 就绪度评级首发',
         '② 确认各方向试点范围（买手 / 核心指标 / 经营分析域 / 选品推荐）',
         '③ 治理组产出第一批方法论模板并排培训']
multiline(s, 1.8, 3.85, 9.73, 1.4, steps, font_size=13.5, color='text_body', align='center', font_name=FONT, C=C, line_spacing=1.6)
text(s, 0.8, 5.85, 11.73, 0.4, '谢谢 ｜ 数据中台部 · 数据治理组', font_size=13, color='text_muted', align='center', font_name=FONT, C=C)
notes(s, '收尾：五个方向、二十个字、一件事。恳请确认试点范围、指定对接人。')

# ---------- 收尾 ----------
delete_slides([1, 3, 4, 5, 6, 7])
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print(f'OK: {OUT} | {len(prs.slides)} slides')
