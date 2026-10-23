# -*- coding: utf-8 -*-
"""统一模板：走读表（p6-19）· 转变图（p27-37奇）· 流水线（p28-36偶）"""
from 构建器_结构页 import B, GREEN, DGREEN, BLUE, LGREEN, ORANGE, DBLUE, AMBER, BLACK, GREY, LGREY, WHITE, FAM_COLOR, RESP_COLOR, rgb
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Cm, Pt

# ============ 走读表（统一版式） ============
def walk_table(b, letter, fam_name, n_dir, scope, rows, note, hl=False):
    c = FAM_COLOR[letter]
    s = b.slide()
    b.title(s, f"族 {letter} · {fam_name}（{n_dir} 个方向）", "行业调研走读 · 内容取自《数据治理方向全景调研（14 族编排版）》")
    # 左侧大字母块
    b.box(s, 0.7, 2.6, 2.9, 13.8, fill=c, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 0.7, 3.2, 2.9, 4.5, letter, size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    b.text(s, 0.8, 8.0, 2.7, 3.2, fam_name, size=11.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    b.text(s, 0.8, 12.6, 2.7, 1.2, f"{n_dir} 个方向", size=11, color=WHITE, align=PP_ALIGN.CENTER)
    # 覆盖范围行
    b.box(s, 4.0, 2.55, 29.0, 1.0, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 4.2, 2.55, 28.6, 1.0, [[("覆盖范围：",{"bold":True,"size":9.5,"color":c}),(scope,{"size":9,"color":BLACK})]], anchor=MSO_ANCHOR.MIDDLE)
    # 8 列表格
    widths = [1.7, 4.3, 5.6, 3.9, 3.6, 5.3, 2.9, 1.7]
    hdrs = ["编号","方向名称","核心工作内容","关键难点","最佳实践组织","最佳实践案例","支撑理论","价值评估"]
    x0, y0, rowh = 4.0, 3.9, 0.78 if len(rows) > 5 else 0.92
    # 表头
    xx = x0
    for w, h in zip(widths, hdrs):
        b.box(s, xx, y0, w, 0.9, fill=c)
        b.text(s, xx+0.06, y0, w-0.12, 0.9, h, size=8.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        xx += w
    # 数据行
    for i, row in enumerate(rows):
        y = y0 + 0.9 + i*rowh
        bg = WHITE if i % 2 == 0 else LGREY
        xx = x0
        for j, (w, cell) in enumerate(zip(widths, row)):
            b.box(s, xx, y, w, rowh, fill=bg, line=LGREY, lw=0.5)
            bold = j in (0,1)
            size = 8.5 if j in (0,6,7) else 8.8
            al = PP_ALIGN.CENTER if j in (0,7) else PP_ALIGN.LEFT
            b.text(s, xx+0.08, y, w-0.16, rowh, str(cell), size=size, bold=bold, align=al, anchor=MSO_ANCHOR.MIDDLE)
            xx += w
    # 注释行
    b.text(s, 4.0, 16.6, 28.8, 0.7, note, size=8, color=GREY)
    if hl:
        b.box(s, 3.9, 2.45, 29.2, 14.6, fill=None, line=c, lw=2.5, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    return s

# ============ 转变图（统一版式） ============
def transform(b, num, name, color, pains, gains, judge, evid, boundary, motto):
    s = b.slide()
    b.title(s, f"方向{num} · {name}", motto)
    # 现在（灰区）
    b.box(s, 0.8, 2.7, 9.6, 9.2, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 0.8, 2.9, 9.6, 0.9, "现在 ✗", size=15, bold=True, color=GREY, align=PP_ALIGN.CENTER)
    for i, p_ in enumerate(pains):
        y = 4.0 + i*2.55
        b.box(s, 1.15, y, 8.9, 2.2, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, 1.4, y+0.15, 8.4, 1.9, p_, size=10, color=BLACK, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.15)
    # 中央箭头
    b.box(s, 10.9, 4.2, 10.2, 5.6, fill=color, shape=MSO_SHAPE.RIGHT_ARROW)
    b.text(s, 12.2, 5.3, 7.2, 1.2, f"方向{num}", size=12, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    b.text(s, 11.4, 6.6, 8.6, 1.8, name, size=13.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    # 将来（绿区）
    b.box(s, 21.7, 2.7, 11.4, 9.2, fill="E8F5E9", shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 21.7, 2.9, 11.4, 0.9, "将来 ✓", size=15, bold=True, color=GREEN, align=PP_ALIGN.CENTER)
    for i, g in enumerate(gains):
        y = 4.0 + i*2.55
        b.box(s, 22.05, y, 10.7, 2.2, fill=WHITE, line=GREEN, lw=1.2, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, 22.3, y+0.15, 10.2, 1.9, g, size=10, color=BLACK, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.15)
    # 底部：判据卡 + 边界框
    b.box(s, 0.8, 12.3, 19.6, 4.4, fill=WHITE, line=GREY, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 1.05, 12.45, 6.0, 0.7, "成功判据", size=10.5, bold=True, color=BLACK)
    chips = judge.split(" · ")
    for i, jc in enumerate(chips):
        x = 1.05 + (i%4)*4.75; y = 13.25 + (i//4)*1.15
        b.box(s, x, y, 4.5, 1.0, fill=color, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x, y, 4.5, 1.0, jc, size=8.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    b.text(s, 1.05, 15.7, 18.5, 0.9, [[("证据锚点：",{"bold":True,"size":8.5,"color":DGREEN}),(evid,{"size":8.5,"color":GREY})]])
    b.box(s, 21.0, 12.3, 12.1, 4.4, fill=ORANGE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 21.3, 12.45, 11.5, 0.7, "边界（不做）", size=10.5, bold=True, color=WHITE)
    b.text(s, 21.3, 13.25, 11.5, 3.3, boundary.split(" · "), size=9.5, color=WHITE, line_spacing=1.35)
    return s

# ============ 流水线（统一版式） ============
def pipeline(b, num, name, steps, produces, note_key):
    s = b.slide()
    b.title(s, f"方向{num} · {name}：六步实施流水线", "节点颜色 = 责任方（绿=业务域 · 浅绿=治理组 · 蓝=平台组）")
    # 责任图例
    for i, (rn, rc) in enumerate([("业务域",GREEN),("治理组",LGREEN),("平台组",BLUE)]):
        x = 22.6 + i*3.6
        b.box(s, x, 2.6, 0.8, 0.55, fill=rc, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x+0.9, 2.58, 2.6, 0.6, rn, size=9, color=GREY)
    # 六节点
    for i, (t, resp, desc) in enumerate(steps):
        c = RESP_COLOR[resp]
        x = 0.9 + i*5.45
        b.box(s, x, 4.4, 4.6, 4.6, fill=c, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x, 4.55, 4.6, 0.8, f"第{'①②③④⑤⑥'[i]}步", size=9, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        b.text(s, x+0.15, 5.5, 4.3, 1.5, t, size=10.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.1)
        b.text(s, x+0.15, 7.2, 4.3, 1.6, resp, size=9, color=WHITE, align=PP_ALIGN.CENTER)
        if i < 5: b.arrow(s, x+4.62, 6.3, 0.82, 0.8, fill=GREY)
        b.box(s, x-0.1, 9.6, 4.8, 4.3, fill=WHITE, line=LGREY, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x+0.12, 9.75, 4.35, 4.0, desc, size=8.8, color=GREY, line_spacing=1.25)
    # 产出条
    b.box(s, 0.9, 14.4, 32.1, 1.7, fill="E8F5E9", shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    b.text(s, 1.1, 14.5, 3.2, 1.5, "方法论\n产出", size=10, bold=True, color=GREEN, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.2)
    for i, pr in enumerate(produces):
        x = 4.5 + i*9.6
        b.box(s, x, 14.7, 9.2, 1.1, fill=WHITE, line=GREEN, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        b.text(s, x+0.15, 14.7, 8.9, 1.1, pr, size=8.8, anchor=MSO_ANCHOR.MIDDLE)
    b.footnote(s, note_key)
    return s
