# -*- coding: utf-8 -*-
"""VI Build · 百丽数据治理五方向汇报 PPT
母版：/workspace/000百丽知识库/2026年PPT基础模版.pptx（2026 版）
引擎：pptx-designer 1.0.0b11（skill venv）
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx_designer.tools.text import text, multiline
from pptx_designer.tools.shapes import rrect, rect, arrow
from pptx_designer.tools.layout import page_number

TPL = '/workspace/000百丽知识库/2026年PPT基础模版.pptx'
OUT = '/workspace/ppt_tasks/belle-dg-five-directions/build/百丽数据治理五方向汇报_2026.pptx'

FONT = '微软雅黑'
C = {  # 百丽 2026 品牌色（theme1.xml 提取）
    'text_dark': '#0D0D0D', 'text_body': '#333333', 'text_muted': '#767676',
    'brand': '#00B900', 'brand_mid': '#6AC464', 'brand_light': '#B4DEB3',
    'brand_pale': '#EAF6EA', 'blue': '#4086EB', 'blue_pale': '#E8F1FD',
    'orange': '#EF5630', 'amber': '#FFB200', 'card': '#FFFFFF',
    'line': '#D9D9D9', 'gray_pale': '#F4F6F4',
}
G = C['brand']; GM = C['brand_mid']; GL = C['brand_light']; GP = C['brand_pale']
BL = C['blue']; BP = C['blue_pale']; OR = C['orange']; INK = C['text_dark']
BODY = C['text_body']; MUT = C['text_muted']; LN = C['line']

prs = Presentation(TPL)

# ---------- 基础工具 ----------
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

def set_title(slide, txt, size=24, color=INK):
    ph = slide.shapes.title
    ph.left, ph.top = Inches(0.66), Inches(0.38)
    ph.width, ph.height = Inches(12.0), Inches(0.62)
    ph.text_frame.clear()
    ph.text_frame.text = txt
    ph.text_frame.vertical_anchor = 1  # top
    for p in ph.text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.size = Pt(size); r.font.bold = True
            r.font.name = FONT; r.font.color.rgb = RGBColor.from_string(color.replace('#', ''))

def sub_note(slide, txt):
    text(slide, 0.66, 1.06, 12.0, 0.3, txt, font_size=11, color='text_muted', font_name=FONT, C=C)

def notes(slide, txt):
    slide.notes_slide.notes_text_frame.text = txt

def chip(slide, x, y, w, h, txt, fill, tcolor, size=12, bold=True, radius=True):
    (rrect if radius else rect)(slide, x, y, w, h, fill, line=None, C=C)
    text(slide, x, y + h/2 - 0.16, w, 0.32, txt, font_size=size, color=tcolor if tcolor in C else 'text_dark',
         bold=bold, align='center', font_name=FONT, C=C)

def card(slide, x, y, w, h, fill='#FFFFFF', border=None):
    rrect(slide, x, y, w, h, fill, line=border, C=C)

def num_badge(slide, x, y, n, fill=G, size=12):
    rrect(slide, x, y, 0.34, 0.34, fill, C=C)
    text(slide, x, y + 0.015, 0.34, 0.3, n, font_size=size, color='text_dark', bold=True,
         align='center', font_name=FONT, C=C)

def new_content(title_txt, subtitle=''):
    s = prs.slides.add_slide(layout('蓝白绿-新'))
    set_title(s, title_txt)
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

# ---------- 1. 框架页改造 ----------
# 封面（模板 s1）
cover = prs.slides[0]
cps = sorted(cover.placeholders, key=lambda p: p.top)  # 上：标题 下：日期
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

# 目录（模板 s3，改 4 项）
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

# 示例页（s2,s4-s8）推迟到所有新页追加完成后再删除，避免部件名冲突

# ---------- 2. 第一篇 行业全景 ----------
section_slide('01', '行业全景', ['三条主线：传统现代化 · AI 数据治理兴起 · 架构重构',
                                '全景地图：14 族 · 398 方向', '价值实现路径（CDO 视角）', '与百丽最相关的五大行业信号'])

# p4 三条主线
s = new_content('2025–2026 三条主线', '数据治理已从单点工具，演变为分层、跨域、传统与前沿交织的能力体系')
mains = [
    ('传统治理的现代化', G, ['DCMM 2.0（GB/T 36073-2025）2026-07-01 施行', '能力域 8→9、能力项 28→33，新增"数据资产"域', '重心：过程合规 → 价值实现']),
    ('AI 数据治理的兴起', BL, ['治理对象：结构化数据 → 多模态知识', '催生：本体建模 / RAG 治理 / 向量 / 训练数据 / Agent 记忆', 'AI 反向赋能治理（AI 辅助治理）']),
    ('架构范式的重构', OR, ['Fabric / Mesh / 可观测性 / 数据契约', '语义层 / 数据产品化', '重塑治理的组织形态与技术底座']),
]
for i, (t, ac, lines) in enumerate(mains):
    x = 0.66 + i * 4.10
    card(s, x, 1.55, 3.86, 4.55, '#FFFFFF', LN)
    rect(s, x, 1.55, 3.86, 0.10, ac, C=C)
    text(s, x + 0.25, 1.85, 3.4, 0.4, f'主线{ "一二三"[i] }', font_size=12, color='text_muted', bold=True, font_name=FONT, C=C)
    text(s, x + 0.25, 2.18, 3.4, 0.45, t, font_size=16, color='text_dark', bold=True, font_name=FONT, C=C)
    multiline(s, x + 0.25, 2.9, 3.42, 3.0, lines, font_size=12, color='text_body', font_name=FONT, C=C, line_spacing=1.5)
chip(s, 0.66, 6.45, 12.0, 0.5, '一句话：老治理在升级标准、新治理长出 AI 专属领域、底座架构换范式', GP, 'text_body', 12, False)
notes(s, '三条主线一句话概括：老治理升级标准、新治理长出AI专属领域、底座换范式。对百丽最重要的是主线二，它直接决定了五个方向的选题。')

# p5 14族全景地图
s = new_content('全景地图：14 族 · 398 方向', '任何企业都不可能全做，必须做减法')
bands = [
    ('治理基础层', G, 'A 治理顶层与体系（22）｜ B 数据架构与工程（37）｜ C 元数据·语义与主数据（38）'),
    ('质量与信任层', GM, 'D 数据质量（17）｜ E 安全·隐私与合规（37）'),
    ('资产与流通层', BL, 'F 数据资产与要素（25）｜ G 共享·开放与流通（14）'),
    ('融合与工程层', GM, 'H 流程·业务融合（9）｜ I 标签·非结构化与知识（16）｜ J 平台与工程化（13）'),
    ('专业领域', OR, 'K 专业领域治理（81）—— 金融/零售/制造/鞋服等 46 个行业域'),
    ('AI 双域', BL, 'L AI 数据治理（45）｜ M AI 治理（23）'),
    ('前沿', G, 'N 新兴与前沿（21）—— 产品化 / 治理即代码 / 数字孪生 / 数据向善'),
]
y = 1.52
for name, ac, desc in bands:
    chip(s, 0.66, y, 1.95, 0.56, name, ac if ac != GM else '#4C9E47', 'text_dark' if ac in (G, BL, OR) else 'text_dark', 12)
    card(s, 2.78, y, 7.6, 0.56, '#FFFFFF', LN)
    text(s, 2.95, y + 0.12, 7.3, 0.34, desc, font_size=11, color='text_body', font_name=FONT, C=C)
    y += 0.70
card(s, 10.62, 1.52, 2.05, 4.2, GP, None)
text(s, 10.62, 2.6, 2.05, 0.9, '398', font_size=54, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, 10.62, 3.55, 2.05, 0.6, '个方向\n14 个族', font_size=13, color='text_body', align='center', font_name=FONT, C=C)
text(s, 0.66, 6.55, 12.0, 0.4, '数据治理已经是一张很大的地图——百丽的减法答案见第二篇', font_size=12, color='text_muted', font_name=FONT, C=C)
notes(s, '14个族398个方向，不用记细节，只要一个印象：地图很大，必须做减法。百丽怎么做减法？第二篇回答。')

# p6 价值实现路径
s = new_content('价值实现路径（CDO 视角）', '治理投入必须落到四个价值层次')
vals = [
    ('降本', G, '主数据 · 数据质量 · FinOps · 生命周期', '安踏一致性 65%→92%｜Datadog 年省 150 万美元｜国网释放 110TB'),
    ('提效', BL, '元数据/血缘 · 语义层 · 产品化 · DataOps', '招行节约人工 475 万小时｜Text-to-SQL 准确率 10-31%→94-99%'),
    ('控险', OR, '分类分级 · 隐私合规 · AI 合规', 'SEC off-channel 罚款逾 30 亿美元｜EU AI Act 最高 7% 营收'),
    ('增值', '#C9A200', '入表 · 交易 · 质押 · ABS · 变现', 'A 股 136 家入表 37.86 亿元｜Mastercard 数据服务占比约 40%'),
]
y = 1.55
for name, ac, dirs, cases in vals:
    chip(s, 0.66, y, 1.15, 0.85, name, ac, 'text_dark', 16)
    card(s, 1.98, y, 5.4, 0.85, '#FFFFFF', LN)
    text(s, 2.15, y + 0.26, 5.1, 0.36, dirs, font_size=12, color='text_body', bold=True, font_name=FONT, C=C)
    card(s, 7.53, y, 5.14, 0.85, GP if ac == G else ('#FBF4E3' if ac == '#C9A200' else (BP if ac == BL else '#FDEEE7')), None)
    text(s, 7.7, y + 0.14, 4.85, 0.6, cases, font_size=11, color='text_body', font_name=FONT, C=C)
    y += 1.02
text(s, 0.66, 6.7, 12.0, 0.35, '调研 v6 补充层：断点消解（流程挖掘）· 制造数据致效（编码/BOM/分类树）· AI 语义基座（词根库/本体）',
     font_size=11, color='text_muted', font_name=FONT, C=C)
notes(s, '特别看提效行：上下文层让Text-to-SQL从百分之十几到九成以上——这就是目录AI化的商业证据，是方向一敢投入的底气。')

# p7 五大信号
s = new_content('与百丽最相关的五个行业信号', '不是拍脑袋选题——每个方向背后都有 S / A 级证据锚点')
sigs = [
    ('① 目录正升级为"语义上下文层"', 'C15 · 证据 A', '方向一 目录升级', G),
    ('② RAG 知识库治理成为必答题', 'I8 · 证据 A', '方向二 知识治理', GM),
    ('③ 血缘与影响分析是信任的技术底座', 'C3 · 证据 S', '方向三 血缘解析', BL),
    ('④ ISO/IEC 5259 为 AI 数据质量立标准', 'D17 · 证据 S', '方向四 质量准入', '#4C9E47'),
    ('⑤ 特征商店治理防止 BI/ML 两本账', 'I15 · 证据 S', '方向五 特征治理', OR),
]
y = 1.58
for sig, ev, direction, ac in sigs:
    card(s, 0.66, y, 6.1, 0.78, '#FFFFFF', LN)
    text(s, 0.86, y + 0.22, 5.7, 0.36, sig, font_size=13, color='text_dark', bold=True, font_name=FONT, C=C)
    chip(s, 6.9, y + 0.13, 1.5, 0.5, ev, GP, 'text_body', 10.5, False)
    arrow(s, 8.52, y + 0.22, 0.62, 0.34, GL, C=C)
    chip(s, 9.28, y + 0.08, 3.38, 0.6, direction, ac, 'text_dark', 13)
    y += 0.98
text(s, 0.66, 6.6, 12.0, 0.4, '筛选逻辑：398 方向 × 证据等级 × 百丽现状 → 收敛为五个信号，一一对应五个方向',
     font_size=12, color='text_muted', font_name=FONT, C=C)
notes(s, '398个方向用证据等级和百丽现状交叉筛选，收敛到五个信号，正好一一对应五个方向。')

# ---------- 3. 第二篇 百丽总纲 ----------
section_slide('02', '百丽总纲', ['一个总纲：AI 可消费、可信任', '总体架构图', '五方向总览'])

# p9 总纲（白绿渐变+点 版式）
s = prs.slides.add_slide(layout('白绿渐变+点'))
text(s, 1.2, 1.75, 10.93, 0.45, '总纲', font_size=15, color='text_muted', bold=True, align='center', font_name=FONT, C=C)
text(s, 0.8, 2.25, 11.73, 0.85, '让百丽的数据成为 AI 可消费、可信任的资产', font_size=32, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
caps = [('装得下', '目录'), ('填得满', '知识'), ('连得上', '血缘'), ('信得过', '质量'), ('用得上', '特征')]
for i, (k, v) in enumerate(caps):
    x = 1.05 + i * 2.30
    card(s, x, 3.6, 2.1, 1.5, '#FFFFFF', GL)
    text(s, x, 3.82, 2.1, 0.5, k, font_size=20, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    text(s, x, 4.5, 2.1, 0.35, f'（{v}）', font_size=13, color='text_muted', align='center', font_name=FONT, C=C)
text(s, 0.8, 5.5, 11.73, 0.4, '五个方向，是这一件事的五个侧面', font_size=14, color='text_body', align='center', font_name=FONT, C=C)
notes(s, '请记住五个词：装得下、填得满、连得上、信得过、用得上。目录是载体、知识是内容、血缘是连接、质量是信任、特征是供给。')

# p10 总体架构图
s = new_content('总体架构：一件事的五个侧面')
card(s, 2.4, 1.5, 8.53, 0.85, G, None)
text(s, 2.4, 1.7, 8.53, 0.45, '总纲：让百丽的数据成为 AI 可消费、可信任的资产', font_size=17, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
arrow(s, 6.45, 2.5, 0.42, 0.45, GM, C=C)
dirs5 = [('① 目录升级', '装得下 · 载体', G), ('② 知识治理', '填得满 · 内容', GM),
         ('③ 血缘解析', '连得上 · 连接', BL), ('④ 质量准入', '信得过 · 信任', '#4C9E47'),
         ('⑤ 特征治理', '用得上 · 供给', OR)]
for i, (t, sub, ac) in enumerate(dirs5):
    x = 0.72 + i * 2.44
    card(s, x, 3.1, 2.24, 1.9, '#FFFFFF', ac)
    rect(s, x, 3.1, 2.24, 0.09, ac, C=C)
    text(s, x, 3.42, 2.24, 0.4, t, font_size=15, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
    text(s, x, 3.95, 2.24, 0.4, sub, font_size=12, color='text_muted', align='center', font_name=FONT, C=C)
arrow(s, 6.45, 5.12, 0.42, 0.45, GM, C=C)
card(s, 2.4, 5.7, 8.53, 0.8, BP, None)
text(s, 2.4, 5.9, 8.53, 0.45, '共同角色：治理组输出方法论 + 策划，交付部门执行', font_size=15, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
notes(s, '从上往下看：总纲定方向，五方向分工互不重叠，底部组织保障——治理组当大脑，交付部门当手脚。')

# p11 五方向总览
s = new_content('五方向总览', '一页看全：每个方向一句话定位')
rows = [
    ('1', '数据资产目录升级', '让目录成为 AI 可消费的上下文服务（从"给人用"到"也给 AI 消费"）', G),
    ('2', '知识治理', '文档→知识→规则→经验，形成可被 AI 调用的知识资产', GM),
    ('3', '血缘自动解析', '指标与业务对象打通，口径变更可追溯', BL),
    ('4', 'AI 数据质量准入', '为 AI 设一道质量闸门 + 一个闭环', '#4C9E47'),
    ('5', '特征工程与特征商店治理', '为 AI 模型提供统一可信的特征供给，防止 BI/ML 两本账', OR),
]
y = 1.55
for n, t, d, ac in rows:
    num_badge(s, 0.72, y + 0.16, n, ac)
    chip(s, 1.25, y + 0.10, 3.3, 0.62, t, ac, 'text_dark', 13.5)
    card(s, 4.75, y, 7.92, 0.82, '#FFFFFF', LN)
    text(s, 4.95, y + 0.23, 7.55, 0.4, d, font_size=13, color='text_body', font_name=FONT, C=C)
    y += 0.99
text(s, 0.66, 6.6, 12.0, 0.4, '展开格式统一：方向定位（痛点/目标/度量/边界）＋ 六大工作模块', font_size=12, color='text_muted', font_name=FONT, C=C)
notes(s, '每个方向用统一格式展开两页：一页为什么做、做到什么算成功；一页具体做哪六件事。')

# ---------- 4. 第三篇 五方向详解 ----------
section_slide('03', '五方向详解', ['统一格式：方向定位（痛点 / 目标 / 度量 / 边界）＋ 六大工作模块',
                                   '方向一 目录升级 · 方向二 知识治理 · 方向三 血缘解析',
                                   '方向四 质量准入 · 方向五 特征治理'])

def position_page(no, title, positioning, pain, goal_metrics, evidence, boundary, accent):
    """goal_metrics：前面若干行=目标状态，最后一行=成功判据"""
    s = new_content(f'方向{ "一二三四五"[no-1] } · {title}', positioning)
    # 左列：痛点 → 目标
    card(s, 0.66, 1.5, 6.15, 2.1, '#FFFFFF', LN)
    chip(s, 0.85, 1.64, 1.3, 0.45, '痛点', '#E5E5E5', 'text_body', 12)
    multiline(s, 0.88, 2.2, 5.72, 1.3, pain, font_size=11.5, color='text_body', font_name=FONT, C=C, line_spacing=1.3)
    arrow(s, 3.55, 3.7, 0.4, 0.34, GL, C=C)
    card(s, 0.66, 4.12, 6.15, 2.28, GP, None)
    chip(s, 0.85, 4.26, 1.3, 0.45, '目标', accent, 'text_dark', 12)
    multiline(s, 0.88, 4.85, 5.72, 1.4, goal_metrics[:-1], font_size=12.5, color='text_dark', bold=True, font_name=FONT, C=C, line_spacing=1.45)
    # 右列：判据 / 证据 / 边界 三卡等分
    card(s, 7.05, 1.5, 5.62, 1.56, '#FFFFFF', LN)
    text(s, 7.25, 1.6, 5.2, 0.32, '成功判据', font_size=12.5, color='text_dark', bold=True, font_name=FONT, C=C)
    text(s, 7.25, 1.98, 5.22, 1.0, goal_metrics[-1], font_size=11, color='text_body', font_name=FONT, C=C)
    card(s, 7.05, 3.22, 5.62, 1.56, '#FFFFFF', LN)
    text(s, 7.25, 3.32, 5.2, 0.32, '证据锚点', font_size=12.5, color='text_dark', bold=True, font_name=FONT, C=C)
    text(s, 7.25, 3.7, 5.22, 1.0, evidence, font_size=11, color='text_body', font_name=FONT, C=C)
    card(s, 7.05, 4.94, 5.62, 1.46, '#FDEEE7', None)
    text(s, 7.25, 5.04, 5.2, 0.32, '边界（不做）', font_size=12.5, color='text_dark', bold=True, font_name=FONT, C=C)
    text(s, 7.25, 5.42, 5.22, 0.92, boundary, font_size=11, color='text_body', font_name=FONT, C=C)
    return s

def grid_page(no, title, positioning, mods, accent):
    s = new_content(f'方向{ "一二三四五"[no-1] } · {title}：六大工作模块', positioning)
    for i, (n, t, d) in enumerate(mods):
        x = 0.66 + (i % 3) * 4.10
        y = 1.6 + (i // 3) * 2.5
        card(s, x, y, 3.86, 2.3, '#FFFFFF', LN)
        rect(s, x, y, 3.86, 0.09, accent, C=C)
        num_badge(s, x + 0.22, y + 0.3, n, accent)
        text(s, x + 0.68, y + 0.3, 3.0, 0.4, t, font_size=14, color='text_dark', bold=True, font_name=FONT, C=C)
        text(s, x + 0.24, y + 0.95, 3.42, 1.2, d, font_size=11, color='text_body', font_name=FONT, C=C)
    return s

# 方向一 目录升级
s = position_page(1, '数据资产目录升级',
    '目录从"给人用"升级为"不仅给人用、还要给 AI 消费"',
    ['"有目录、无地图"——业务说"退货率"、库里是 T_AFT_SALE_RTN',
     '字段无业务含义；指标/标签/非结构化各自独立呈现',
     '目录是"人看的 UI"，AI 读不懂'],
    ['目录资产机器可读、语义明确、关联完整',
     'AI / Agent 可通过 API 直接消费"已认证资产"',
     'AI 可调用认证资产数 · Agent 问数命中率 · 推荐采纳率 · S/A 级占比'],
    'C14 目录运营（A）· C15 语义上下文层（A）· I27 AI 就绪度（B）· C24 模型→本体（B）',
    '不全量覆盖（挑高频）· 不重建平台 · 不采购平台', G)
notes(s, '行业证据里94-99%的准确率来自这一层。三个不做：挑高频做深、自研轻量、不买重型平台。')

s = grid_page(1, '数据资产目录升级', '补语义 → 建标准 → 开接口 → 让目录活起来',
    [('①', '语义补充', '术语表（业务词↔字段双向映射）· 指标"户口页"· 表"三句话自我介绍"'),
     ('②', '属性扩展', '补 AI 适配属性：适用模型类型 / 特征重要性 / 数据格式 / 关联关系'),
     ('③', 'AI 就绪度评级', 'S/A/B/C 四级 + 时效性 / 漂移稳定性 / 可追溯性 / 权限可用性'),
     ('④', '资产一页', '按业务对象（L3）整合指标+维度+标签+非结构化，图谱穿透'),
     ('⑤', '服务化', '目录 API / MCP 化，Agent 可调"已认证指标"；三级权限'),
     ('⑥', '消费遥测', '访问热度 · 推荐采纳率 · 无访问资产清单 → 驱动迭代')], G)
notes(s, '六模块有先后：①②补语义（业务域出人），③④建标准（治理组出方法），⑤开口子（平台组自研），⑥让它活起来。')

# 方向二 知识治理
s = position_page(2, '知识治理',
    '构建知识资产目录（非结构化侧的内容底座）',
    ['知识散落在制度文档、工作群、人脑',
     '文档未治理（RAG 没语料）；经验沉淀不下来'],
    ['文档→知识→规则→经验 四级递进',
     '形成人机共用的知识资产目录，可被 AI 调用',
     '目录覆盖率 · RAG 检索命中率 · 条目复用率 · AI 问答采纳率 · 新鲜度达标率'],
    'I8 RAG 知识库（A）· M5 文档 ECM（A）· M7 知识资产目录（S）· C37 制度规则本体（A）· I40 隐性经验（A）',
    '治理组只出方法论并检查成果 · 只管制度与业务文档 · 隐性经验单岗位（买手）试点 · 不建重型知识平台', GM)
notes(s, '关键认知：文档治理就是RAG的数据治理——没有入库规范和新鲜度标准，RAG就是无米之炊。隐性经验先选买手一个岗位。')

s = grid_page(2, '知识治理', '文档 → 知识 → 规则 → 经验，一条流水线',
    [('①', '文档知识化', '制度/流程/合同：分段、摘要、生效/失效时间、密级、脱敏'),
     ('②', '知识资产目录', '知识分类体系（人机共用）· 权威度 / 新鲜度 / 去重'),
     ('③', 'RAG 语料治理', '分块策略 · Embedding · 检索策略 · 更新机制'),
     ('④', '制度规则化', '条款级规则结构化（可对接质量规则）'),
     ('⑤', '隐性经验编码', '买手决策问答 → 结构化知识条目'),
     ('⑥', '知识溯源', '来源标识 · AI 生成内容标注（联动 AIGC 溯源）')], GM)
notes(s, '六模块串成一条流水线，每一环都有标准产出物，共五份规范指南。')

# 方向三 血缘解析
s = position_page(3, '血缘自动解析',
    '让指标目录与业务目录建立连接（两个目录之间的"路网"）',
    ['指标与表无映射、血缘未成体系；口径变更下游不知情',
     '"数从何来、错在哪层"说不清'],
    ['血缘打通指标与业务对象，关联关系自动化显现',
     '指标溯源清晰；口径变更可自动影响分析',
     '字段级血缘覆盖率 · 口径唯一率（100%）· 变更影响响应时长 · 解析准确率'],
    'C3 血缘与影响分析（S）· C25 口径一致性（B）· C27 指标全生命周期（S）｜ 恒丰银行"恒智理"解析准确率 98%',
    'AI 解析保留人工复核 · 非 SQL 逻辑（BI 计算字段）二期 · 不追求一次全量', BL)
notes(s, '技术风险最低、见效最直观——恒丰已把AI解析准确率做到98%。AI解析必须留人工复核通道，先啃核心指标。')

s = grid_page(3, '血缘自动解析', '从"救火"到"改前知影响"',
    [('①', '血缘自动解析', 'SQL 解析 + LLM 辅助（对标恒丰 98%）'),
     ('②', '指标-业务映射', '指标→口径→字段→表→源系统，挂到业务对象（L3）'),
     ('③', '指标关系图谱', '原子 / 派生（DerivedFrom）· 同义 · 替代 · 互斥'),
     ('④', '影响分析', '改原子指标口径 → 自动列出受影响的派生指标 / 报表 / 看板 / API'),
     ('⑤', '变更通知', 'Schema 变更自动通知下游（联动"数据在群"）'),
     ('⑥', '质量校验', '解析准确率抽检 · 人工补录通道')], BL)
notes(s, '核心价值在第④个影响分析：谁改口径，系统自动告诉他下游有多少报表要跟着改。')

# 方向四 质量准入
s = position_page(4, 'AI 数据质量准入',
    '重新为"AI 可用"的数据质量定义标准，并构建闭环',
    ['质量强理念、弱度量；"供得出→供得准"之间是真空',
     '数据不真实 → AI 幻觉与偏差被放大'],
    ['有明确的 AI 数据质量准入标准',
     '有"发现→评估→整改→复评"闭环',
     'AI 数据源 A/S 级占比 · 问数质量失败率 ↓ · 告警 72h 响应率 · 漂移检出率'],
    'D17 AI 数据质量标准（S，ISO/IEC 5259 系列）· D11 质量规则自动发现（A）',
    '15 项度量裁到 6-8 项（够用即可）· 不做全量质量工程 · 与方向 1 就绪度评级打通', '#4C9E47')
notes(s, '给AI设进场安检。ISO 5259有15项度量，我们裁剪到6-8项落地——标准太重没人执行。质量结果回流方向一就绪度评级。')

s = grid_page(4, 'AI 数据质量准入', '一道闸门 + 一个闭环',
    [('①', '标准定义', 'ISO 5259-2 裁剪映射 6-8 项：代表性 / 完整性 / 时效性 / 口径唯一 / 准确性 / 分布稳定性'),
     ('②', '准入分级', 'B/C 级数据禁止直接喂 AI；考核 AI 数据源 S/A 级占比'),
     ('③', '规则自动生成', '解析 SQL / 日志 → 生成初版质量规则 → 业务核对'),
     ('④', '动态监控', '训练 / 推理 / 漂移三类规则生效；异常告警 → 工单'),
     ('⑤', '闭环整改', '告警 → 72h 响应 → 修复 / 降级 → 复评；超期升级'),
     ('⑥', '与就绪度打通', '质量结果作为 S/A/B/C 评级输入')], '#4C9E47')
notes(s, '最有力的是第②条：B/C级数据禁止直接喂AI——硬闸门，把质量从口号变成准入条件。72小时响应让闭环有牙齿。')

# 方向五 特征治理
s = position_page(5, '特征工程与特征商店治理',
    '构建特征资产目录：可发现、可复用、可治理，防止 BI/ML 两本账',
    ['标签/指标目录是 BI 视角、特征库是 ML 视角——两本账',
     '特征定义 / 版本 / 血缘无治理；模型因特征质量失败；特征重复开发'],
    ['标签-特征一体目录；训练与推理特征一致',
     '特征复用率 · 模型因特征质量失败率 · 特征-标签一致率 · 训练-推理一致性'],
    'I15 特征工程与特征商店治理（S）｜ Feast（Linux 基金会开源标杆）· Tecton（企业级一致性）',
    '不建重型特征平台（自研轻量）· 无明确 AI 场景消费的特征不建 ｜ 起步：先特征目录+血缘，后特征商店', OR)
notes(s, '最重要的一条纪律：无场景不建特征——特征是给模型吃的，没有消费方的特征就是库存。先把特征说得清，再谈存得住。')

s = grid_page(5, '特征工程与特征商店治理', '先"说得清"，再"存得住、复用得了"',
    [('①', '特征目录', '特征定义、分类、发现；与指标 / 标签挂接'),
     ('②', '特征血缘', '特征 → 来源字段 / 指标的追溯'),
     ('③', '特征版本', '版本管理 · 训练 / 推理一致性保障'),
     ('④', '标签-特征一体', '同源同目录，防止 BI / ML 两本账（全局架构红线）'),
     ('⑤', '特征质量', '缺失率 · 分布漂移 · 取值合理性规则'),
     ('⑥', '特征商店治理', '复用机制 · 权限 · SLA · 上线/下线（自研轻量）')], OR)
notes(s, '第④模块标签-特征同源同目录，建议提升为全局架构红线——五个方向里唯一需要防重复建设的地方。')

# ---------- 5. 第四篇 落地路径 ----------
section_slide('04', '落地路径', ['五方向的内在关系', '推进顺序与试点选择', '治理组角色与价值度量', '结语与下一步'])

# p24 内在关系
s = new_content('五方向的内在关系', '为什么是"五个侧面"而不是五个孤立项目')
rows = [
    ('1 目录升级', '载体与入口', '是 2/3/4/5 的承载面——资产与知识都要"挂进目录、供 AI 消费"', G),
    ('2 知识治理', '内容（非结构化侧）', '知识资产目录 = 目录升级在知识上的延伸', GM),
    ('3 血缘解析', '连接', '打通指标目录 ↔ 业务目录，是目录"可用"的前提', BL),
    ('4 质量准入', '信任', '为 AI 消费设闸门；质量结果反哺方向 1 的就绪度评级', '#4C9E47'),
    ('5 特征治理', '供给', '把指标/标签加工成模型可消费的特征；与标签同源同目录', OR),
]
y = 1.52
for t, role, conn, ac in rows:
    chip(s, 0.66, y, 2.0, 0.62, t, ac, 'text_dark', 12.5)
    chip(s, 2.83, y, 2.2, 0.62, role, '#F0F0F0', 'text_body', 11.5, False)
    card(s, 5.2, y, 7.47, 0.62, '#FFFFFF', LN)
    text(s, 5.4, y + 0.16, 7.1, 0.36, conn, font_size=12, color='text_body', font_name=FONT, C=C)
    y += 0.78
card(s, 0.66, 6.35, 12.0, 0.62, '#FDEEE7', None)
text(s, 0.9, 6.5, 11.6, 0.36, '⚠ 跨方向红线：标签-特征同源同目录，防止 BI / ML 两本账', font_size=13, color='text_dark', bold=True, font_name=FONT, C=C)
notes(s, '目录是承载面，血缘让目录可用，质量给目录背书，知识和特征是两种供给。砍掉任何一个，AI可消费可信任就缺一角。')

# p25 推进顺序
s = new_content('推进顺序与试点选择', '目录先行 · 单点验证 · 滚动展开')
chip(s, 0.66, 1.6, 5.9, 0.75, '第 1 步  目录优化（方向一）打底', G, 'text_dark', 14)
chip(s, 0.66, 2.55, 5.9, 0.75, '第 2 步  其余方向随目录底座就位依次展开', '#F0F0F0', 'text_body', 13, False)
card(s, 0.66, 3.7, 5.9, 2.8, '#FFFFFF', LN)
text(s, 0.9, 3.85, 5.4, 0.4, '试点选择（最小可验证范围）', font_size=14, color='text_dark', bold=True, font_name=FONT, C=C)
pilots = [('方向二 知识治理', '买手岗位'), ('方向三 血缘解析', '核心指标'),
          ('方向四 质量准入', '经营分析域'), ('方向五 特征治理', '选品 / 推荐')]
for i, (d, p) in enumerate(pilots):
    x = 0.9 + (i % 2) * 2.85
    y2 = 4.35 + (i // 2) * 1.0
    card(s, x, y2, 2.7, 0.85, GP, None)
    text(s, x + 0.15, y2 + 0.12, 2.45, 0.32, d, font_size=11.5, color='text_muted', font_name=FONT, C=C)
    text(s, x + 0.15, y2 + 0.44, 2.45, 0.35, p, font_size=13.5, color='text_dark', bold=True, font_name=FONT, C=C)
card(s, 7.05, 1.6, 5.62, 4.9, BP, None)
text(s, 7.35, 1.85, 5.0, 0.4, '为什么这个顺序？', font_size=15, color='text_dark', bold=True, font_name=FONT, C=C)
multiline(s, 7.35, 2.4, 5.05, 3.9,
    ['· 目录是 2/3/4/5 的承载面——底座不就位，其他方向没有挂载点',
     '· 方向五内部：先特征目录（①）+ 特征血缘（②），再特征商店（⑥）',
     '· 每个方向只选一个最小试点范围，成功后再放大，避免大兵团作战',
     '· 方向四与方向一打通：质量结果直接作为就绪度评级输入'],
    font_size=12.5, color='text_body', font_name=FONT, C=C, line_spacing=1.5)
notes(s, '节奏一句话：目录先行、单点验证、滚动展开。每个方向都选了最小可验证试点，成功再放大。')

# p26 治理组角色
s = new_content('治理组的角色：方法论 + 策划', '治理组当大脑，交付部门当手脚')
heads = [('方向', 0.66, 1.72), ('方法论（大脑产出）', 2.55, 3.85), ('落地策划（推动产出）', 6.55, 3.3), ('主要执行方', 10.0, 2.67)]
for t, x, w in heads:
    text(s, x + 0.1, 1.32, w - 0.2, 0.3, t, font_size=11, color='text_muted', bold=True, font_name=FONT, C=C)
rows = [
    ('1 目录升级', '目录 AI 化方法论 + 就绪度评级标准', '目录升级试点 + 部门培训', '业务域 + 数据平台组', G),
    ('2 知识治理', '知识库治理方法论 + 目录规范', '买手知识试点策划', '知识库团队 + 制度归口', GM),
    ('3 血缘解析', '血缘解析方法论 + 映射规范', '血缘试点策划（核心指标）', '数仓组 + 数据平台组', BL),
    ('4 质量准入', 'AI 质量准入标准 + 闭环指南', '质量试点策划（经营分析域）', '数仓组 + 业务域', '#4C9E47'),
    ('5 特征治理', '特征治理方法论 + 一体目录规范', '特征试点策划（选品/推荐）', 'AI 模型组 + 数据平台组', OR),
]
y = 1.5
for t, m, p2, ex, ac in rows:
    chip(s, 0.66, y, 1.72, 0.6, t, ac, 'text_dark', 11)
    card(s, 2.55, y, 3.85, 0.6, '#FFFFFF', LN)
    text(s, 2.7, y + 0.16, 3.6, 0.34, m, font_size=10.5, color='text_body', font_name=FONT, C=C)
    card(s, 6.55, y, 3.3, 0.6, '#FFFFFF', LN)
    text(s, 6.7, y + 0.16, 3.05, 0.34, p2, font_size=10.5, color='text_body', font_name=FONT, C=C)
    card(s, 10.0, y, 2.67, 0.6, GP, None)
    text(s, 10.12, y + 0.16, 2.45, 0.34, ex, font_size=10.5, color='text_dark', font_name=FONT, C=C)
    y += 0.76
outs = ['方法论手册', '实施指南/模板', '落地策划', '赋能材料']
text(s, 0.66, 5.5, 3.0, 0.35, '产出物四形态', font_size=13, color='text_dark', bold=True, font_name=FONT, C=C)
for i, o in enumerate(outs):
    chip(s, 0.66 + i * 1.62, 5.9, 1.5, 0.5, o, '#F0F0F0', 'text_body', 10.5, False)
card(s, 7.05, 5.5, 5.62, 1.15, GP, None)
text(s, 7.3, 5.62, 5.15, 0.35, '价值度量', font_size=13, color='text_dark', bold=True, font_name=FONT, C=C)
text(s, 7.3, 5.98, 5.05, 0.6, '不是"管了多少数据"，而是"输出了多少套被采纳执行的方法论"\n采纳率 · 执行覆盖率 · 复盘迭代次数',
     font_size=10, color='text_body', font_name=FONT, C=C)
notes(s, '治理组只有几个人，必须当大脑而非手脚：我们产出方法论、模板、策划和培训，部门执行，我们验收。考核看三个数。')

# p27 结语（2026结尾版式）
s = prs.slides.add_slide(layout('2026结尾'))
text(s, 0.8, 1.7, 11.73, 0.7, '装得下 · 填得满 · 连得上 · 信得过 · 用得上', font_size=30, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
text(s, 0.8, 2.55, 11.73, 0.5, '让百丽的数据成为 AI 可消费、可信任的资产', font_size=18, color=G.replace('#','') and 'text_body', align='center', font_name=FONT, C=C)
text(s, 0.8, 3.35, 11.73, 0.35, '下一步（建议 30 天内启动）', font_size=14, color='text_dark', bold=True, align='center', font_name=FONT, C=C)
steps = ['① 方向一启动：高频资产语义补充 + AI 就绪度评级首发',
         '② 确认各方向试点范围（买手 / 核心指标 / 经营分析域 / 选品推荐）',
         '③ 治理组产出第一批方法论模板并排培训']
multiline(s, 1.8, 3.85, 9.73, 1.4, steps, font_size=13.5, color='text_body', align='center', font_name=FONT, C=C, line_spacing=1.6)
text(s, 0.8, 5.85, 11.73, 0.4, '谢谢 ｜ 数据中台部 · 数据治理组', font_size=13, color='text_muted', align='center', font_name=FONT, C=C)
notes(s, '收尾：五个方向、二十个字、一件事。恳请支持两件事——确认试点范围、指定对接人。')

# ---------- 删除模板示例页（s2,s4-s8），保留 s1 封面与 s3 目录 ----------
delete_slides([1, 3, 4, 5, 6, 7])

# ---------- 页码：沿用模板自带页脚品牌件，不再自绘（避免与模板页脚冲突） ----------
total = len(prs.slides)

import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print(f'OK: {OUT} | {total} slides')
