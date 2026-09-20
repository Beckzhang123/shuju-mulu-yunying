#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于《流程框架汇报旁白.md》生成可直接汇报的 6 页 PPT
使用母版：2026年PPT基础模版.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from datetime import date

# ===================== 路径配置 =====================
TEMPLATE_PATH = '/workspace/000skill沉淀/百丽PPT母版/百丽PPT母版/2026年PPT基础模版.pptx'
OUTPUT_PATH = '/workspace/005流程管理/百丽_业务流程框架汇报_v1.0_20260920.pptx'

# ===================== 颜色（母版主题色） =====================
C_DARK     = RGBColor(0x0D, 0x0D, 0x0D)  # dk1
C_WHITE    = RGBColor(0xFF, 0xFF, 0xFF)  # lt1
C_GRAY     = RGBColor(0x40, 0x40, 0x40)  # dk2
C_LT_GRAY  = RGBColor(0xD9, 0xD9, 0xD9)  # lt2
C_GREEN    = RGBColor(0x00, 0xB9, 0x00)  # accent2
C_BLUE     = RGBColor(0x40, 0x86, 0xEB)  # accent4
C_ORANGE   = RGBColor(0xFF, 0xB2, 0x00)  # accent6
C_RED_ORG  = RGBColor(0xEF, 0x56, 0x30)  # accent5
C_LT_GREEN = RGBColor(0xB4, 0xDE, 0xB3)  # accent1

FONT_NAME = '微软雅黑'
SLIDE_WIDTH = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)

# ===================== 工具函数 =====================
def set_text_style(run_or_paragraph, size=18, color=C_DARK, bold=False, align=PP_ALIGN.LEFT):
    """统一设置文本样式"""
    if hasattr(run_or_paragraph, 'font'):
        p = run_or_paragraph
    else:
        p = run_or_paragraph.paragraph
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = FONT_NAME
    p.alignment = align


def _apply_para_style(p, size, color, bold, align, font_name, line_spacing):
    """设置段落样式"""
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = align
    p.line_spacing = line_spacing


def fill_placeholder_by_idx(slide, idx, text, size=None, color=None, bold=None):
    """按占位符 idx 填充文本；支持多行（用 \\n 分隔）"""
    for shape in slide.shapes:
        if shape.is_placeholder:
            ph = shape.placeholder_format
            if ph.idx == idx:
                tf = shape.text_frame
                tf.clear()
                lines = text.split('\n')
                for i, line in enumerate(lines):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.text = line
                    if size:
                        p.font.size = Pt(size)
                    if color:
                        p.font.color.rgb = color
                    if bold is not None:
                        p.font.bold = bold
                    p.font.name = FONT_NAME
                return shape
    return None


def add_textbox(slide, left, top, width, height, text, size=18, color=C_DARK,
                bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
                line_spacing=1.2, font_name=FONT_NAME):
    """添加文本框；支持多行（用 \\n 分隔）"""
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split('\n')
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        _apply_para_style(p, size, color, bold, align, font_name, line_spacing)
    return shape


def add_bullet_textbox(slide, left, top, width, height, items, size=16, color=C_DARK,
                       bullet_color=None, line_spacing=1.3):
    """添加带项目符号的文本框"""
    shape = slide.shapes.add_textbox(left, top, width, height)
    tf = shape.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = FONT_NAME
        p.level = 0
        p.line_spacing = line_spacing
    return shape


def add_rounded_label(slide, left, top, width, height, text, fill_color, text_color=C_WHITE,
                      font_size=14, bold=True, line_spacing=1.1):
    """添加圆角矩形标签；支持多行（用 \\n 分隔）"""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = True
    lines = text.split('\n')
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(font_size)
        p.font.color.rgb = text_color
        p.font.bold = bold
        p.font.name = FONT_NAME
        p.alignment = PP_ALIGN.CENTER
        p.line_spacing = line_spacing
    return shape


def add_line(slide, x1, y1, x2, y2, color=C_GRAY, width=Pt(1)):
    """添加直线"""
    from pptx.enum.shapes import MSO_CONNECTOR
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x1, y1, x2, y2)
    line.line.color.rgb = color
    line.line.width = width
    return line


# ===================== 加载母版 =====================
prs = Presentation(TEMPLATE_PATH)

# ===================== 第 1 页：封面 =====================
slide_layout = prs.slide_layouts[0]  # 2026封面
slide = prs.slides.add_slide(slide_layout)
fill_placeholder_by_idx(slide, 13, '业务流程框架汇报', size=44, color=C_DARK, bold=True)
fill_placeholder_by_idx(slide, 11, '面向管理层与技术、业务同事', size=16, color=C_GRAY)

# 添加副标题和汇报信息
add_textbox(slide, Inches(0.93), Inches(2.2), Inches(11.47), Inches(0.5),
            '参考华为实践梳理 L1–L4 划分原则与颗粒度对齐方法', size=20, color=C_GRAY, align=PP_ALIGN.LEFT)
add_textbox(slide, Inches(0.93), Inches(6.5), Inches(11.47), Inches(0.4),
            f'百丽科技中心  |  {date.today().strftime("%Y年%m月%d日")}', size=14, color=C_GRAY, align=PP_ALIGN.LEFT)

slide.notes_slide.notes_text_frame.text = (
    "各位领导、各位同事，大家好。\n"
    "今天用 15 分钟左右，向大家汇报我们参考华为实践梳理的业务流程框架。流程框架不是画流程图，"
    "而是给公司所有业务活动建立一套统一的“地图坐标系”。\n"
    "今天的汇报重点回答两个问题：第一，流程框架的 L1 到 L4 分别按什么原则划分；"
    "第二，怎么保证每一层的颗粒度是一致的、可比对的。"
)

# ===================== 第 2 页：华为业务流程框架总览 =====================
slide_layout = prs.slide_layouts[5]  # 蓝白绿-新
slide = prs.slides.add_slide(slide_layout)
fill_placeholder_by_idx(slide, 0, '华为业务流程框架总览', size=28, color=C_DARK, bold=True)

# 金字塔五层（从下到上）；主色控制在蓝/绿/橙三种
levels = [
    ('L5 活动', '点', '业务操作、任务级', C_ORANGE),
    ('L4 子流程', '线', '工作流，最小活动单元', C_ORANGE),
    ('L3 流程', '块', '业务能力：动词+业务对象', C_GREEN),
    ('L2 流程组', '段', '运作模式，因场景差异化', C_BLUE),
    ('L1 流程分类', '链', '业务价值链，客户视角', C_GRAY),
]

pyramid_top = Inches(1.4)
pyramid_left = Inches(0.8)
pyramid_width = Inches(5.5)
level_height = Inches(0.72)
for i, (label, tag, desc, color) in enumerate(levels):
    # 梯形宽度：越往上越窄
    top_width = pyramid_width * (1 - 0.12 * i)
    left = pyramid_left + (pyramid_width - top_width) / 2
    top = pyramid_top + i * level_height
    width = top_width
    height = level_height - Inches(0.05)

    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    tf = shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f'{label}  ·  "{tag}"'
    p.font.size = Pt(15)
    p.font.color.rgb = C_WHITE
    p.font.bold = True
    p.font.name = FONT_NAME
    p.alignment = PP_ALIGN.CENTER

    # 右侧描述
    add_textbox(slide, Inches(7.0), top + Inches(0.1), Inches(5.5), Inches(0.5),
                f'「{tag}」{desc}', size=14, color=C_DARK)

# Why / What / How 分区
add_textbox(slide, Inches(0.7), Inches(5.4), Inches(12), Inches(0.4),
            '层级不是靠“大小”分的，是靠“回答什么问题”分的', size=16, color=C_DARK, bold=True)

# 三个小标签
why_x = Inches(0.8)
add_rounded_label(slide, why_x, Inches(5.9), Inches(3.5), Inches(0.6),
                  'Why to do\nL1 / L2：支撑战略与业务目标', C_BLUE, font_size=12)
add_rounded_label(slide, why_x + Inches(3.8), Inches(5.9), Inches(3.5), Inches(0.6),
                  'What to do\nL3：落实政策、创造客户价值', C_GREEN, font_size=12)
add_rounded_label(slide, why_x + Inches(7.6), Inches(5.9), Inches(3.5), Inches(0.6),
                  'How to do\nL4 / L5：落实到人和角色', C_ORANGE, font_size=12)

slide.notes_slide.notes_text_frame.text = (
    "这一页是整个框架的总纲。华为把业务流程分为五层，从 L1 到 L5 依次下钻，每一层的划分原则用五个字概括：链、段、块、线、点。\n"
    "L1 是“链”，以业务价值链映射；L2 是“段”，抽象业务运作模式；L3 是“块”，提炼业务能力；"
    "L4 是“线”，描述工作流；L5 是“点”，是业务操作。\n"
    "L1 和 L2 回答“为什么要做”，L3 回答“要做什么”，L4、L5 回答“具体怎么做”。"
    "层级不是靠“大小”分的，是靠“回答什么问题”分的。"
)

# ===================== 第 3 页：按框架解析流程，建立流程体系 =====================
slide_layout = prs.slide_layouts[6]  # 蓝灰绿-新
slide = prs.slides.add_slide(slide_layout)
fill_placeholder_by_idx(slide, 0, '按框架解析流程，建立流程体系', size=28, color=C_DARK, bold=True)

# 五层解析卡片
items = [
    ('L1 链', '业务价值链', '客户视角检验，边界清晰、覆盖全部业务'),
    ('L2 段', '运作模式 / 业务场景', '同一 L2 内场景同质，L2 之间差异化'),
    ('L3 块', '业务能力', '“动词+业务对象”，与 IT 系统选型无关'),
    ('L4 线', '工作流', '业务开展的最小活动单元，可结合系统交互'),
    ('L5 点', '业务操作', '基于特定 IT 系统的任务级操作步骤'),
]

colors = [C_GRAY, C_BLUE, C_GREEN, C_ORANGE, C_ORANGE]
card_w = Inches(2.2)
card_h = Inches(2.3)
start_x = Inches(0.5)
start_y = Inches(1.3)
for i, ((level, ruler, desc), color) in enumerate(zip(items, colors)):
    x = start_x + i * (card_w + Inches(0.2))
    # 色块标题
    title_h = Inches(0.55)
    title_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, start_y, card_w, title_h)
    title_shape.fill.solid()
    title_shape.fill.fore_color.rgb = color
    title_shape.line.fill.background()
    tf = title_shape.text_frame
    p = tf.paragraphs[0]
    p.text = level
    p.font.size = Pt(18)
    p.font.color.rgb = C_WHITE
    p.font.bold = True
    p.font.name = FONT_NAME
    p.alignment = PP_ALIGN.CENTER

    # 内容卡片
    body_shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, start_y + title_h, card_w, card_h - title_h)
    body_shape.fill.solid()
    body_shape.fill.fore_color.rgb = C_LT_GRAY if i % 2 == 0 else C_WHITE
    body_shape.line.color.rgb = C_LT_GRAY
    tf = body_shape.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f'划分依据：{ruler}'
    p.font.size = Pt(12)
    p.font.color.rgb = C_DARK
    p.font.bold = True
    p.font.name = FONT_NAME
    p2 = tf.add_paragraph()
    p2.text = desc
    p2.font.size = Pt(11)
    p2.font.color.rgb = C_GRAY
    p2.font.name = FONT_NAME
    p2.line_spacing = 1.2

# 底部核心口诀
add_textbox(slide, Inches(0.5), Inches(4.0), Inches(12), Inches(0.5),
            'L3 ↔ L4 边界口诀', size=18, color=C_DARK, bold=True)
add_textbox(slide, Inches(0.5), Inches(4.45), Inches(12), Inches(0.8),
            'L3 讲“要具备什么能力”，可以脱离系统讲清楚；\nL4 讲“这件事怎么流转”，开始体现系统交互。',
            size=15, color=C_GRAY, line_spacing=1.3)

slide.notes_slide.notes_text_frame.text = (
    "这一页是把框架变成操作手册。\n"
    "L1 看价值链：客户视角检验，边界清晰、覆盖全部业务。\n"
    "L2 看运作模式：同一 L2 内场景同质，L2 之间差异化。\n"
    "L3 看业务能力：命名用“动词+业务对象”，特别注意 L3 与 IT 系统选用不相关，描述的是“要做什么”。\n"
    "L4 看工作流：业务开展的最小活动单元。L5 看业务操作：基于特定 IT 系统的任务级步骤。\n"
    "L3 讲“要具备什么能力”，L4 讲“这件事怎么流转”。"
)

# ===================== 第 4 页：案例——华为 LTC 流程架构 =====================
slide_layout = prs.slide_layouts[8]  # 蓝灰背景+点
slide = prs.slides.add_slide(slide_layout)
fill_placeholder_by_idx(slide, 0, '案例：华为 LTC 流程架构', size=28, color=C_DARK, bold=True)

# L1
add_rounded_label(slide, Inches(0.8), Inches(1.2), Inches(11.5), Inches(0.55),
                  'L1 流程分类  ·  3.0 LTC（线索到回款）', C_GRAY, font_size=16)

# L2 流程组（7个）
l2_items = ['市场规划', '管理线索', '管理机会点', '管理合同执行', '管理授权', '管理项目群', '管理合同生命周期']
l2_x = Inches(0.8)
for i, item in enumerate(l2_items):
    x = l2_x + (i % 4) * Inches(3.0)
    y = Inches(2.0) + (i // 4) * Inches(0.65)
    add_rounded_label(slide, x, y, Inches(2.7), Inches(0.5), f'L2  {item}', C_BLUE, font_size=12)

# 强调 管理机会点 下的 L3 / L4
add_textbox(slide, Inches(0.8), Inches(3.45), Inches(3.5), Inches(0.4),
            '以“管理机会点”为例下钻：', size=15, color=C_DARK, bold=True)

# L3
l3_items = ['验证机会点', '标前引导', '管理标书', '谈判和生成合同', '管理决策链']
for i, item in enumerate(l3_items):
    add_rounded_label(slide, Inches(0.8) + i * Inches(2.4), Inches(3.95), Inches(2.2), Inches(0.5),
                      item, C_GREEN, font_size=11)

# 虚线
add_line(slide, Inches(3.5), Inches(4.55), Inches(3.5), Inches(4.85), C_GRAY, Pt(1))

# L4 验证机会点工作流
l4_items = ['确认机会点', '竞争分析', '分配机会点', '跟踪机会点', '关闭机会点']
for i, item in enumerate(l4_items):
    add_rounded_label(slide, Inches(0.8) + i * Inches(2.4), Inches(4.95), Inches(2.2), Inches(0.5),
                      item, C_ORANGE, font_size=11)
    if i < len(l4_items) - 1:
        add_line(slide, Inches(0.8) + i * Inches(2.4) + Inches(2.2), Inches(5.2),
                 Inches(0.8) + (i + 1) * Inches(2.4), Inches(5.2), C_ORANGE, Pt(2))

add_textbox(slide, Inches(0.8), Inches(5.8), Inches(11.5), Inches(0.5),
            '虚线表示“下钻路径”：从 L1 任何一条主干，都能逐级钻到 L4 的具体工作流。',
            size=13, color=C_GRAY, align=PP_ALIGN.LEFT)

slide.notes_slide.notes_text_frame.text = (
    "理论讲完，看华为自己的落地。\n"
    "L1 就一条：3.0 LTC。L2 拆成 7 个流程组：市场规划、管理线索、管理机会点、管理合同执行、管理授权、管理项目群、管理合同生命周期。\n"
    "L3 是每个流程组下的业务能力，命名都是“动词+业务对象”。\n"
    "L4 以“验证机会点”为例往下钻：确认机会点→竞争分析→分配机会点→跟踪机会点→关闭机会点。\n"
    "虚线表示“下钻路径”：从 L1 任何一条主干，都能逐级钻到 L4 的具体工作流，框架不是五张孤立的清单，而是一棵可追溯的树。"
)

# ===================== 第 5 页：案例——某离散制造企业 LTC =====================
slide_layout = prs.slide_layouts[9]  # 白绿渐变+点
slide = prs.slides.add_slide(slide_layout)
fill_placeholder_by_idx(slide, 0, '案例：某离散制造企业 LTC', size=28, color=C_DARK, bold=True)

# 左侧：L2 列表
add_textbox(slide, Inches(0.6), Inches(1.2), Inches(5.5), Inches(0.4),
            '同样是 LTC，L2 按自身业务场景重新定制：', size=15, color=C_DARK, bold=True)

l2_custom = [
    '3.1 市场规划与目标',
    '3.2 管理市场活动',
    '3.3 管理线索到合同',
    '3.4 管理合同执行',
    '3.5 管理授权与行权',
    '3.7 管理合同生命周期',
    '3.8 管理客户关系',
    '3.9 管理渠道与合作伙伴',
]
for i, item in enumerate(l2_custom):
    add_textbox(slide, Inches(0.8), Inches(1.7) + i * Inches(0.48), Inches(5.0), Inches(0.4),
                f'• {item}', size=13, color=C_GRAY)

# 右侧：核心观点
add_textbox(slide, Inches(6.6), Inches(1.2), Inches(6.0), Inches(0.4),
            '核心启示', size=18, color=C_DARK, bold=True)

insight_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.5), Inches(1.7), Inches(6.0), Inches(2.0))
insight_box.fill.solid()
insight_box.fill.fore_color.rgb = C_LT_GREEN
insight_box.line.fill.background()
tf = insight_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = '框架方法可迁移，L2 必须按本企业业务场景重新定义。'
p.font.size = Pt(16)
p.font.color.rgb = C_DARK
p.font.bold = True
p.font.name = FONT_NAME
p.line_spacing = 1.3
p2 = tf.add_paragraph()
p2.text = '参考华为不是照抄 L2 清单，而是套用 L1–L4 划分方法，用百丽自己的业务场景重新定义 L2。'
p2.font.size = Pt(13)
p2.font.color.rgb = C_GRAY
p2.font.name = FONT_NAME
p2.line_spacing = 1.3

# 底部 L4 说明
add_textbox(slide, Inches(6.6), Inches(4.0), Inches(6.0), Inches(0.4),
            'L4 是流程与系统的交界面', size=16, color=C_DARK, bold=True)
add_textbox(slide, Inches(6.6), Inches(4.45), Inches(6.0), Inches(1.0),
            '具体到能看清业务步骤、角色分工和系统交互，可直接作为流程建设和系统需求的输入。',
            size=14, color=C_GRAY, line_spacing=1.3)

slide.notes_slide.notes_text_frame.text = (
    "这一页是同一张地图在另一家离散制造企业的落地。\n"
    "同样是 LTC，这家企业的 L2 和华为不一样，因为它有渠道、有合作伙伴，业务场景不同，L2 就不同。"
    "这正说明“段”的含义：因业务场景而差异化。\n"
    "对我们的启示：参考华为不是照抄华为的 L2 清单，而是套用 L1 到 L4 的划分方法，用百丽自己的业务场景重新定义 L2。"
)

# ===================== 第 6 页：结尾 =====================
slide_layout = prs.slide_layouts[3]  # 2026结尾
slide = prs.slides.add_slide(slide_layout)

# 结尾没有占位符，全部自定义
add_textbox(slide, Inches(0.8), Inches(2.0), Inches(11.5), Inches(1.0),
            '聚焦顾客 · 服务用户\n呈现过程 · 保障终端',
            size=38, color=C_DARK, bold=True, align=PP_ALIGN.CENTER, line_spacing=1.2)

add_textbox(slide, Inches(1.5), Inches(3.4), Inches(10.5), Inches(1.4),
            '流程框架建设就是这四句话的载体：\n以 L1 的客户价值链保证“聚焦顾客”；\n以 L4、L5 把流程落到人和系统，保证“服务用户、保障终端”；\n而“呈现过程”，正是这套 L1–L4 分层框架本身。',
            size=16, color=C_GRAY, align=PP_ALIGN.CENTER, line_spacing=1.4)

add_textbox(slide, Inches(0.8), Inches(5.5), Inches(11.5), Inches(0.5),
            '感谢聆听，欢迎提问', size=20, color=C_GREEN, bold=True, align=PP_ALIGN.CENTER)

slide.notes_slide.notes_text_frame.text = (
    "最后回到我们自己的定位。百丽科技中心的宗旨是：聚焦顾客，服务用户；呈现过程，保障终端。\n"
    "流程框架建设就是这四句话的载体：以 L1 的客户价值链保证“聚焦顾客”；"
    "以 L4、L5 把流程落到人和系统，保证“服务用户、保障终端”；"
    "而“呈现过程”，正是这套 L1–L4 分层框架本身——让每一条业务流程从战略到执行全程可视、可管、可追溯。"
)

# ===================== 删除母版自带示例页，只保留新生成的 6 页 =====================
# 母版原有 8 页示例，新生成的 6 页在最后；删除前 8 页
while len(prs.slides) > 6:
    rId = prs.slides._sldIdLst[0].rId
    prs.part.drop_rel(rId)
    del prs.slides._sldIdLst[0]

# ===================== 保存 =====================
prs.save(OUTPUT_PATH)
print(f'PPT 已生成：{OUTPUT_PATH}')
print(f'总页数：{len(prs.slides)}')
