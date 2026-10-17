# -*- coding: utf-8 -*-
"""
consulting_shapes.py —— 咨询级逻辑图形库（v2 干净实现）

图形配方实测自《罗兰贝格PPT模板436页》653 页样本：
  矩阵/组合图 20% | 自由曲线逻辑图 19% | 多形状复杂页 18% | 流程/连接线图 10% | 组合图形 8%
  形状构成：FREEFORM 1634 / 组合图形 1038 / 连接线 1082，平均 18.7 形状/页。
  对比：本skill 旧版仅 6.5 形状/页（只有矩形+箭头），故图形单调空洞。

⚠️ 实现纪律（v1 踩坑总结，务必遵守）：
1. 所有坐标**一律用厘米数值**，由 SH() / TX() 两个入口统一转换成 Length。
   绝不能把裸浮点直接传给 add_shape/add_textbox —— 会被当作 EMU
   （0.9cm 变成 0.9 EMU），坐标错到天上，整个 pptx 结构损坏，python-pptx 都解析不了。
2. 绝不能用 Cm() 包装已经是数值的变量（Cm(0.9) 是 Length，再当数值用就错位）。
3. 绝不让 Length（int 子类）参与乘除运算 —— 会静默返回巨值。
   需要算术时先cmof() 转 float，算完交给 SH()/TX()。
4. 不用 build_freeform（custGeom 路径坐标语义不同，易损坏），
   异形块用标准 TRAPEZOID + adjustment 控制斜度。
"""
import math
from pathlib import Path
from pptx.util import Pt, Emu, Cm
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

# ==================== 百丽配色（实测自模板） ====================
G       = RGBColor(0x00, 0xB9, 0x00)   # 百丽绿主色
G_LT    = RGBColor(0xB4, 0xDE, 0xB3)   # 浅绿
G_BG    = RGBColor(0xE8, 0xF6, 0xE6)   # 极浅绿底
BLUE    = RGBColor(0x40, 0x86, 0xEB)   # 辅助蓝
GRAY    = RGBColor(0xD9, 0xD9, 0xD9)
GRAY_LT = RGBColor(0xF2, 0xF2, 0xF2)
INK     = RGBColor(0x0D, 0x0D, 0x0D)
INK2    = RGBColor(0x40, 0x40, 0x40)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
FONT    = "微软雅黑"
GREY_L  = RGBColor(0x8C, 0x8C, 0x8C)

PAGE_W_CM = 33.87
PAGE_H_CM = 19.05


def C(v):
    """厘米数值 → Length。"""
    return Emu(int(round(float(v) * 360000)))


def cmof(v):
    """把 Length / EMU / 数值统一转成**厘米浮点数**。"""
    if isinstance(v, float):
        return v
    if isinstance(v, int):
        return v / 360000.0
    try:
        return Emu(int(v)).cm
    except Exception:
        return float(v)


def SH(slide, shp, x, y, w, h):
    """唯一的形状创建入口。x/y/w/h 单位：**厘米数值**。"""
    return slide.shapes.add_shape(shp, C(x), C(y), C(w), C(h))


def TX(slide, x, y, w, h):
    """唯一的文本框创建入口。参数单位：厘米数值。"""
    tb = slide.shapes.add_textbox(C(x), C(y), C(w), C(h))
    tb.text_frame.word_wrap = True
    return tb, tb.text_frame


def _style(sh, fill=None, line=None, lw=0.75):
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line is not None:
        sh.line.color.rgb = line
        sh.line.width = Pt(lw)
    else:
        sh.line.fill.background()
    try:
        sh.shadow.inherit = False
    except Exception:
        pass
    return sh


def _txt(tf, text, size, color=INK, bold=False, align=PP_ALIGN.LEFT,
         space=4, line=1.25):
    tf.clear()
    for i, ln in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        try:
            p.line_spacing = line
        except Exception:
            pass
        r = p.add_run()
        r.text = ln
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = color


def _para(tf, text, size, color=INK2, bold=False, align=PP_ALIGN.LEFT,
          space=3, line=1.25):
    p = tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space)
    try:
        p.line_spacing = line
    except Exception:
        pass
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.name = FONT
    r.font.color.rgb = color
    return p


def _label(sh, text, size=12, color=INK, bold=True, align=PP_ALIGN.CENTER,
           ml=0.25, mt=0.15):
    """形状内单块文字，垂直居中。ml/mt 为厘米数值。"""
    tf = sh.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = C(ml)
    tf.margin_right = C(ml)
    tf.margin_top = C(mt)
    tf.margin_bottom = C(mt)
    _txt(tf, text, size, color, bold, align, space=0, line=1.15)
    return sh


def _body_in(shape, title, body, t_size=13, t_color=INK, b_size=10,
             align=PP_ALIGN.LEFT):
    """形状内写「标题 + 多行正文」，垂直居中。"""
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = C(0.55)
    tf.margin_right = C(0.45)
    tf.margin_top = C(0.3)
    tf.margin_bottom = C(0.3)
    tf.clear()
    _txt(tf, title, t_size, t_color, True, align, space=6, line=1.15)
    for ln in (body or "").split("\n"):
        if ln.strip():
            _para(tf, ln, b_size, INK2, False, align, space=3, line=1.25)
    return shape


# ============================================================
# 1. 逻辑树（树状分解）
# ============================================================
def logic_tree(slide, root, branches, top=3.8, x0=1.6, total_w=30.0,
               root_h=1.5, node_h=1.25, gap=0.35):
    """根节点 → N 个分支（可带说明与叶子）。
    branches: [{"title","body","leaves":[str,...]}, ...]"""
    n = max(len(branches), 1)
    w = (total_w - gap * (n - 1)) / n
    y_branch = top + root_h + gap * 2
    mid = x0 + total_w / 2.0

    rw = total_w * 0.42
    rbox = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
              x0 + (total_w - rw) / 2.0, top, rw, root_h)
    try:
        rbox.adjustments[0] = 0.12
    except Exception:
        pass
    _label(_style(rbox, G, None), root, 15, WHITE, True)

    _style(SH(slide, MSO_SHAPE.RECTANGLE, mid - 0.04, top + root_h,
              0.08, gap * 2.0), G_LT, None)

    for i in range(n):
        cx = x0 + i * (w + gap) + w / 2.0
        _style(SH(slide, MSO_SHAPE.RECTANGLE, min(cx, mid),
                  y_branch - gap, max(abs(cx - mid), 0.08), 0.06), G_LT, None)

    for i, br in enumerate(branches):
        bx = x0 + i * (w + gap)
        b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, bx, y_branch, w, node_h)
        try:
            b.adjustments[0] = 0.1
        except Exception:
            pass
        _label(_style(b, G_LT, G, 1.0), br.get("title", ""), 13, INK, True)

        cy = y_branch + node_h + gap * 0.6
        if br.get("body"):
            _, tf = TX(slide, bx, cy, w, 1.3)
            _txt(tf, br["body"], 10, INK2, False, PP_ALIGN.LEFT, space=0, line=1.2)
            cy += 1.4
        for lf in (br.get("leaves") or []):
            lb = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, bx, cy, w, 0.9)
            try:
                lb.adjustments[0] = 0.2
            except Exception:
                pass
            _label(_style(lb, WHITE, GRAY, 0.75), lf, 10, INK2, False, ml=0.3)
            cy += 1.08
    return slide


# ============================================================
# 2. 递减金字塔
# ============================================================
def pyramid_freeform(slide, layers, top=3.8, height=10.5, x0=4.0, total_w=25.0):
    """自上而下逐层加宽。layers: [{"title","body"}, ...]"""
    n = max(len(layers), 1)
    lh = height / n
    # 严格单调递增：最窄 0.30 → 最宽 1.00
    widths = [total_w * (0.30 + 0.70 * i / float(max(n - 1, 1))) for i in range(n)]
    shade = [G, G, BLUE, RGBColor(0x6A, 0xC4, 0x64), GRAY, GRAY_LT]
    for i, l in enumerate(layers):
        w = widths[i]
        x = x0 + (total_w - w) / 2.0
        y = top + i * lh
        # 每层用「本层宽度」画，上边略窄形成锥度
        up_w = w * (0.88 if i < n - 1 else 0.94)
        up_x = x0 + (total_w - up_w) / 2.0
        bh = lh * 0.9
        adj = 0.12 + (1.0 - up_w / max(w, 0.01)) * 0.28
        sh = SH(slide, MSO_SHAPE.TRAPEZOID, up_x, y, up_w, bh)
        try:
            sh.adjustments[0] = max(0.0, min(0.45, adj))
        except Exception:
            pass
        fg = WHITE if i < 3 else INK
        sh2 = _style(sh, shade[min(i, len(shade) - 1)], None)
        if l.get("body"):
            # 标题与说明上下排布（避免同层重叠）
            _body_in(sh2, l.get("title", ""), l.get("body", ""), 13, fg, 10,
                     PP_ALIGN.CENTER)
        else:
            _label(sh2, l.get("title", ""), 13, fg, True, ml=0.4)
    return slide


# ============================================================
# 3. 横向列表（并列块 + 底部标签）
# ============================================================
def hbar_list(slide, items, top=4.2, x0=1.6, total_w=30.0,
              block_h=4.2, label_h=0.9, gap=0.3):
    """items: [{"title","body","tag"}]"""
    n = max(len(items), 1)
    w = (total_w - gap * (n - 1)) / n
    for i, it in enumerate(items):
        x = x0 + i * (w + gap)
        sh = SH(slide, MSO_SHAPE.TRAPEZOID, x, top, w, block_h * 0.86)
        try:
            sh.adjustments[0] = 0.08
        except Exception:
            pass
        _label(_style(sh, G if i == 0 else G_LT, None),
               it.get("title", ""), 13, WHITE if i == 0 else INK, True)
        if it.get("body"):
            _, tf = TX(slide, x + 0.3, top + block_h * 0.9, w - 0.6, block_h * 0.5)
            _txt(tf, it["body"], 10, INK2, False, space=0, line=1.2)
        lb = SH(slide, MSO_SHAPE.RECTANGLE, x, top + block_h, w, label_h)
        _label(_style(lb, GRAY_LT, GRAY, 0.5), it.get("tag", ""), 10, INK2, True, mt=0.05)
    return slide


# ============================================================
# 4. 矩阵 / 2×2 象限
# ============================================================
def matrix_2x2(slide, quads, top=4.0, x0=1.6, total_w=28.5, total_h=11.5,
               gap=0.4, axis_x=None, axis_y=None):
    """quads 顺序：[左上, 右上, 左下, 右下]"""
    qw = (total_w - gap) / 2.0
    qh = (total_h - gap) / 2.0
    pos = [(x0, top), (x0 + qw + gap, top),
           (x0, top + qh + gap), (x0 + qw + gap, top + qh + gap)]
    for (qx, qy), q in zip(pos, quads):
        hl = q.get("hl")
        b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, qx, qy, qw, qh)
        try:
            b.adjustments[0] = 0.04
        except Exception:
            pass
        _body_in(_style(b, G_BG if hl else WHITE, G if hl else GRAY,
                        1.5 if hl else 0.75),
                 q.get("title", ""), q.get("body", ""), 13,
                 G if hl else INK)
        if q.get("num"):
            nb = SH(slide, MSO_SHAPE.OVAL, qx + qw - 1.15, qy + 0.25, 0.75, 0.75)
            _label(_style(nb, G if hl else GRAY, None), q["num"], 11, WHITE, True, mt=0.05)
    if axis_y:
        _, tf = TX(slide, x0 - 1.6, top, 1.3, total_h)
        for i, t in enumerate(axis_y):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = PP_ALIGN.CENTER
            p.space_after = Pt(min(max(total_h * 14.0, 40), 300))
            r = p.add_run(); r.text = t
            r.font.size = Pt(10); r.font.name = FONT
            r.font.color.rgb = GREY_L; r.font.bold = True
    if axis_x:
        _, tf = TX(slide, x0, top + total_h + 0.2, total_w, 0.8)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = "　　".join(axis_x)
        r.font.size = Pt(10); r.font.name = FONT
        r.font.color.rgb = GREY_L; r.font.bold = True
    return slide


# ============================================================
# 5. 时间轴 / 流程（圆点 + 交替标签）
# ============================================================
def timeline(slide, steps, top=5.0, x0=2.0, total_w=29.0, dot=1.0, alt=True):
    """steps: [{"num","title","body"}] —— 步骤多时自动收窄标签，绝不超出内容区。"""
    n = max(len(steps), 1)
    bw = min(4.2, total_w / n - 0.5)          # 标签宽度自适应
    y = top + max(bw + 1.2, 2.6)
    _style(SH(slide, MSO_SHAPE.RECTANGLE, x0, y - 0.03, total_w, 0.06), GRAY, None)
    step = total_w / n
    for i, st in enumerate(steps):
        cx = x0 + step * (i + 0.5)
        d = SH(slide, MSO_SHAPE.OVAL, cx - dot / 2.0, y - dot / 2.0, dot, dot)
        last = (i == n - 1)
        _label(_style(d, G if last else G_LT, G, 1.0),
               st.get("num", str(i + 1)), 12, WHITE if last else INK, True, mt=0.05)
        up = alt and (i % 2 == 1)
        ty = (y - bw - 0.5) if up else (y + 0.8)
        b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, cx - bw / 2.0, ty, bw, bw * 0.62)
        try:
            b.adjustments[0] = 0.12
        except Exception:
            pass
        _body_in(_style(b, G_BG if last else WHITE, G_LT, 0.75),
                 st.get("title", ""), st.get("body", ""),
                 12, INK, 9, PP_ALIGN.CENTER)
        a = (y - bw - 0.5 + bw * 0.62) if up else y
        z = y if up else ty
        _style(SH(slide, MSO_SHAPE.RECTANGLE, cx - 0.03, min(a, z),
                  0.06, max(abs(z - a), 0.05)), GRAY, None)
    return slide


# ============================================================
# 6. VS 左右对照
# ============================================================
def versus(slide, left, right, mid="VS", top=4.0, x0=1.6, total_w=30.0,
           height=10.5):
    """left/right: {"title","items":[...]}"""
    gap = 3.2
    w = (total_w - gap) / 2.0
    for i, (d, col, sign) in enumerate([(left, G, "✕"), (right, BLUE, "✓")]):
        x = x0 + i * (w + gap)
        hd = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, top, w, 1.5)
        try:
            hd.adjustments[0] = 0.2
        except Exception:
            pass
        _label(_style(hd, col, None), d.get("title", ""), 14, WHITE, True)
        items = d.get("items", [])
        ih = (height - 1.5 - 0.3 * max(len(items) - 1, 0)) / max(len(items), 1)
        cy = top + 1.8
        for it in items:
            b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, cy, w, ih)
            try:
                b.adjustments[0] = 0.08
            except Exception:
                pass
            tf = b.text_frame
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = C(0.7); tf.margin_right = C(0.4)
            _txt(tf, sign + "  " + it, 12, INK, False, space=0, line=1.25)
            cy += ih + 0.3
    mx = x0 + w + (gap - 1.7) / 2.0
    c = SH(slide, MSO_SHAPE.OVAL, mx, top + height / 2.0 - 0.85, 1.7, 1.7)
    _label(_style(c, WHITE, GRAY, 1.25), mid, 14, G, True, mt=0.05)
    return slide


# ============================================================
# 7. 要点轨道
# ============================================================
def bullet_rail(slide, items, top=3.8, x0=1.6, total_w=30.0, row_h=3.4, cols=1):
    """items: [{"num","title","body"}]
    row_h 给 None 时按条目数自适应，保证不超出内容区（16.9cm）。"""
    n = max(len(items), 1)
    avail = 16.9 - top
    if cols > 1:
        rows = math.ceil(n / float(cols))
        w = (total_w - 1.0 * (cols - 1)) / cols
        if row_h is None or row_h * rows > avail:
            row_h = min(row_h or 3.4, avail / rows)
        for i, it in enumerate(items):
            r, c = divmod(i, cols)
            _rail_one(slide, it, x0 + c * (w + 1.0), top + r * (row_h + 0.4),
                      w, row_h)
    else:
        if row_h is None or row_h * n > avail:
            row_h = min(row_h or 3.4, avail / n)
        for i, it in enumerate(items):
            _rail_one(slide, it, x0, top + i * row_h, total_w, row_h)
    return slide


def _rail_one(slide, it, x, y, w, h):
    _style(SH(slide, MSO_SHAPE.RECTANGLE, x, y, 0.09, h), G_LT, None)
    d = SH(slide, MSO_SHAPE.OVAL, x - 0.28, y + 0.1, 0.65, 0.65)
    _label(_style(d, G, None), it.get("num", ""), 11, WHITE, True, mt=0.05)
    _, tf = TX(slide, x + 0.75, y, w - 0.75, 1.0)
    _txt(tf, it.get("title", ""), 14, INK, True, space=3)
    if it.get("body"):
        _, tf2 = TX(slide, x + 0.75, y + 1.0, w - 0.75, max(h - 1.0, 0.6))
        _txt(tf2, it["body"], 11, INK2, False, space=0, line=1.3)


# ============================================================
# 8. 分层架构图
# ============================================================
def layered_arch(slide, layers, top=3.8, x0=1.6, total_w=30.0,
                 layer_h=3.4, gap=0.5):
    """layers: [{"title","modules":[...],"hl":bool}]"""
    for i, ly in enumerate(layers):
        y = top + i * (layer_h + gap)
        hl = ly.get("hl") or (i == 0)
        lb = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x0, y, 3.4, layer_h)
        try:
            lb.adjustments[0] = 0.12
        except Exception:
            pass
        _label(_style(lb, G if hl else INK2, None), ly.get("title", ""), 13, WHITE, True)
        mods = ly.get("modules") or []
        if mods:
            mx0 = x0 + 3.8
            mg = 0.3
            mw = (total_w - 3.8 - mg * (len(mods) - 1)) / len(mods)
            for j, m in enumerate(mods):
                b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                       mx0 + j * (mw + mg), y, mw, layer_h)
                try:
                    b.adjustments[0] = 0.08
                except Exception:
                    pass
                _label(_style(b, G_BG if hl else WHITE, G_LT if hl else GRAY, 0.75),
                       m, 11, INK, False)
        if i < len(layers) - 1:
            _style(SH(slide, MSO_SHAPE.DOWN_ARROW, x0 + 1.4, y + layer_h + 0.06,
                      0.6, 0.38), G_LT, None)
    return slide


# ============================================================
# 9. 漏斗
# ============================================================
def funnel(slide, stages, top=3.8, x0=6.0, total_w=22.0, total_h=11.0, gap=0.25):
    """stages: [{"title","value"}]"""
    n = max(len(stages), 1)
    h = (total_h - gap * (n - 1)) / n
    for i, st in enumerate(stages):
        w = total_w * (1.0 - i * (0.72 / n))
        x = x0 + (total_w - w) / 2.0
        y = top + i * (h + gap)
        col = G if i == 0 else (G_LT if i < n - 1 else INK2)
        b = SH(slide, MSO_SHAPE.RECTANGLE, x, y, w, h)
        _label(_style(b, col, None), st.get("title", ""), 13, WHITE, True)
        if st.get("value"):
            vb = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                    x0 + total_w + 0.6, y, 4.0, h)
            try:
                vb.adjustments[0] = 0.2
            except Exception:
                pass
            _label(_style(vb, WHITE, GRAY, 0.75), st["value"], 13, G, True)
    return slide


# ============================================================
# 10. 闭环循环
# ============================================================
def cycle(slide, items, cx=17.0, cy=9.5, r=4.6, box_w=5.4, box_h=1.9,
          center_text=""):
    """items: [{"title","body"}] 环绕中心圆 + 旋转箭头。"""
    n = max(len(items), 1)
    c = SH(slide, MSO_SHAPE.OVAL, cx - 2.2, cy - 2.2, 4.4, 4.4)
    _label(_style(c, G_BG, G, 1.5), center_text, 13, G, True)
    for i, it in enumerate(items):
        ang = -90 + i * (360.0 / n)
        rad = math.radians(ang)
        bx = cx + r * math.cos(rad) - box_w / 2.0
        by = cy + r * math.sin(rad) - box_h / 2.0
        b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, bx, by, box_w, box_h)
        try:
            b.adjustments[0] = 0.16
        except Exception:
            pass
        _body_in(_style(b, WHITE, G, 1.25), it.get("title", ""),
                 it.get("body", ""), 13, INK, align=PP_ALIGN.CENTER)
        # 箭头贴着模块外侧，指向下一个模块方向
        nxt = items[(i + 1) % n]
        nang = -90 + (i + 1) * (360.0 / n)
        nrad = math.radians(nang)
        nx = cx + r * math.cos(nrad)
        ny = cy + r * math.sin(nrad)
        # 箭头放在「本模块」与「下个模块」连线的中点，朝向下个模块
        mx_ = (bx + box_w / 2.0 + nx) / 2.0
        my_ = (by + box_h / 2.0 + ny) / 2.0
        dx, dy = nx - (bx + box_w / 2.0), ny - (by + box_h / 2.0)
        mag = math.hypot(dx, dy) or 1.0
        ux, uy = dx / mag, dy / mag
        px_, py_ = -uy, ux          # 垂直方向
        ar = SH(slide, MSO_SHAPE.RIGHT_ARROW,
                mx_ - 0.45 + px_ * 0.45, my_ - 0.2 + py_ * 0.45, 0.9, 0.4)
        try:
            ar.rotation = math.degrees(math.atan2(uy, ux)) % 360
        except Exception:
            pass
        _style(ar, G_LT, None)
    return slide


# ============================================================
# 11. 箭头流程
# ============================================================
def arrow_flow(slide, steps, top=5.0, x0=1.6, total_w=30.0, h=3.2, gap=0.15):
    """steps: [{"title","body"}]"""
    n = max(len(steps), 1)
    w = (total_w - gap * (n - 1)) / n
    for i, st in enumerate(steps):
        x = x0 + i * (w + gap)
        shp = MSO_SHAPE.PENTAGON if i == 0 else MSO_SHAPE.CHEVRON
        b = SH(slide, shp, x, top, w, h)
        last = (i == n - 1)
        _body_in(_style(b, G if last else G_LT, None),
                 st.get("title", ""), st.get("body", ""), 13,
                 WHITE if last else INK, 9.5, PP_ALIGN.CENTER)
    return slide


# ============================================================
# 12. 中心辐射（要素关系）
# ============================================================
def hub_spokes(slide, center, spokes, cx=17.0, cy=9.5, rx=9.0, ry=5.0):
    """spokes: [{"title","body"}]"""
    c = SH(slide, MSO_SHAPE.OVAL, cx - 3.0, cy - 2.0, 6.0, 4.0)
    _label(_style(c, G, None), center, 16, WHITE, True)
    n = max(len(spokes), 1)
    bw, bh = 6.2, 2.4
    for i, sp in enumerate(spokes):
        ang = -90 + i * (360.0 / n)
        rad = math.radians(ang)
        bx = cx + rx * math.cos(rad) - bw / 2.0
        by = cy + ry * math.sin(rad) - bh / 2.0
        b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, bx, by, bw, bh)
        try:
            b.adjustments[0] = 0.14
        except Exception:
            pass
        _body_in(_style(b, WHITE, G_LT, 1.0), sp.get("title", ""),
                 sp.get("body", ""), 12, INK, 9, PP_ALIGN.CENTER)
        ex = bx + bw / 2.0
        _style(SH(slide, MSO_SHAPE.RECTANGLE, min(ex, cx), by + bh / 2.0 - 0.02,
                  abs(ex - cx), 0.05), G_LT, None)
    return slide


# ============================================================
# 自检
# ============================================================
# ============================================================
# 13. 整体-包含结构（官方「整体-包含分析法」）
# ============================================================
def contain_blocks(slide, items, top=4.0, x0=1.6, total_w=30.0,
                   row_h=2.4, gap=0.45):
    """层层包含：上为大块（标题），下方容器内放 N 个小块。
    items: [{"title","body","subs":[str,...]}, ...]
    行高与容器高度均按子项数量自适应，保证不超出内容区。"""
    n = max(len(items), 1)
    w = (total_w - gap * (n - 1)) / n
    max_subs = max((len(it.get("subs") or []) for it in items), default=0)
    # 容器与子块高度自适应
    avail = 16.9 - top - row_h - 1.2
    inner_h = min(1.5, max(0.9, (avail - 0.25 * max(max_subs - 1, 0)) / max(max_subs, 1)))
    box_top = top + row_h + 0.9
    box_h = min(16.9 - box_top, inner_h * max_subs + 0.25 * max(max_subs - 1, 0) + 0.5)

    for i, it in enumerate(items):
        x = x0 + i * (w + gap)
        hl = it.get("hl") or (i == 0)
        outer = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, top, w, row_h)
        try:
            outer.adjustments[0] = 0.08
        except Exception:
            pass
        _body_in(_style(outer, G if hl else WHITE, G if hl else GRAY,
                        1.25 if hl else 0.75),
                 it.get("title", ""), it.get("body", ""), 13,
                 WHITE if hl else INK, 10)
        subs = it.get("subs") or []
        if not subs:
            continue
        # 包含指示（向下小三角）
        _style(SH(slide, MSO_SHAPE.ISOSCELES_TRIANGLE,
                  x + w / 2.0 - 0.55, top + row_h + 0.12, 1.1, 0.5),
               G_LT, None)
        # 外层容器
        outer2 = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                    x, box_top, w, box_h)
        try:
            outer2.adjustments[0] = 0.05
        except Exception:
            pass
        _style(outer2, G_BG if hl else GRAY_LT, G_LT, 0.75)
        # 子块（等分容器高度）
        ih = (box_h - 0.5 - 0.22 * (len(subs) - 1)) / len(subs)
        sy = box_top + 0.25
        for sub in subs:
            sb = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
                    x + 0.4, sy, w - 0.8, max(ih, 0.7))
            try:
                sb.adjustments[0] = 0.12
            except Exception:
                pass
            _label(_style(sb, WHITE, GRAY, 0.5), sub, 11, INK, False, ml=0.3)
            sy += max(ih, 0.7) + 0.22
    return slide


# ============================================================
# 14. 2/8 法则（分层：2成核心 + 8成支撑）
# ============================================================
def two_eight(slide, core, support, top=4.0, x0=1.6, total_w=30.0):
    """2/8 法则：左侧 20% 宽为核心结论，右侧 80% 为支撑论据。"""
    gap = 0.6
    cw = total_w * 0.22
    sw = total_w - cw - gap
    # 核心块（左侧，绿底强调）
    c = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x0, top, cw, 11.5)
    try:
        c.adjustments[0] = 0.06
    except Exception:
        pass
    _body_in(_style(c, G, None), core.get("title", ""), core.get("body", ""),
             14, WHITE, 11, PP_ALIGN.CENTER)
    # 分隔标注
    _, tf = CS_TXT(slide, x0 + cw + 0.05, top + 5.2, gap, 1.2)
    _txt(tf, "2/8", 10, GREY_L, True, PP_ALIGN.CENTER, space=0)
    # 支撑块（右侧，分条）
    n = max(len(support), 1)
    hh = (11.5 - 0.25 * (n - 1)) / n
    sy = top
    for i, s in enumerate(support):
        b = SH(slide, MSO_SHAPE.ROUNDED_RECTANGLE,
               x0 + cw + gap, sy, sw, hh)
        try:
            b.adjustments[0] = 0.1
        except Exception:
            pass
        tfb = b.text_frame
        tfb.word_wrap = True
        tfb.vertical_anchor = MSO_ANCHOR.MIDDLE
        tfb.margin_left = C(0.8)
        tfb.margin_right = C(0.5)
        tfb.clear()
        _txt(tfb, s.get("title", ""), 12, INK, True,
             PP_ALIGN.LEFT, space=3, line=1.2)
        if s.get("body"):
            _para(tfb, s["body"], 10, INK2, False, PP_ALIGN.LEFT, space=0)
        _style(b, WHITE, GRAY, 0.75)
        sy += hh + 0.25
    return slide


def CS_TXT(slide, x, y, w, h):
    return TX(slide, x, y, w, h)


# ============================================================
# 自检
# ============================================================
CASES = {
    "logic_tree": lambda s: logic_tree(s, "R", [{"title": "A", "leaves": ["a"]},
                                                 {"title": "B", "leaves": ["b"]}]),
    "pyramid": lambda s: pyramid_freeform(s, [{"title": "a"}, {"title": "b"},
                                               {"title": "c"}, {"title": "d"}]),
    "hbar_list": lambda s: hbar_list(s, [{"title": "A", "tag": "t"},
                                          {"title": "B", "tag": "t"}]),
    "matrix": lambda s: matrix_2x2(s, [{"title": "a", "hl": True}, {"title": "b"},
                                       {"title": "c"}, {"title": "d"}],
                                   axis_x=["x", "y"], axis_y=["p", "q"]),
    "timeline": lambda s: timeline(s, [{"num": "1", "title": "a"},
                                        {"num": "2", "title": "b"},
                                        {"num": "3", "title": "c"}]),
    "versus": lambda s: versus(s, {"title": "L", "items": ["a"]},
                               {"title": "R", "items": ["b"]}),
    "bullet_rail": lambda s: bullet_rail(s, [{"num": "1", "title": "a"},
                                               {"num": "2", "title": "b"}]),
    "layered": lambda s: layered_arch(s, [{"title": "L1", "modules": ["m1", "m2"]},
                                           {"title": "L2", "modules": ["m3"]}]),
    "funnel": lambda s: funnel(s, [{"title": "a", "value": "1"},
                                   {"title": "b", "value": "2"}]),
    "cycle": lambda s: cycle(s, [{"title": "a"}, {"title": "b"}, {"title": "c"},
                                 {"title": "d"}], center_text="X"),
    "arrow_flow": lambda s: arrow_flow(s, [{"title": "a"}, {"title": "b"},
                                            {"title": "c"}]),
    "hub": lambda s: hub_spokes(s, "C", [{"title": "a"}, {"title": "b"},
                                         {"title": "c"}, {"title": "d"}]),
    "contain": lambda s: contain_blocks(s, [
        {"title": "整体", "body": "包含全部", "subs": ["子项A", "子项B"], "hl": True},
        {"title": "并列项", "body": "同级", "subs": ["X", "Y"]},
        {"title": "并列项2", "body": "同级", "subs": ["Z"]}]),
    "two_eight": lambda s: two_eight(s,
        {"title": "核心结论", "body": "2成篇幅"},
        [{"title": "支撑1", "body": "b1"}, {"title": "支撑2", "body": "b2"},
         {"title": "支撑3", "body": "b3"}, {"title": "支撑4", "body": "b4"}]),
}


def self_test(verbose=True):
    """跑一遍全部图形，校验坐标是否在页面内。返回失败列表。"""
    from pptx import Presentation as _P
    M = str(Path(__file__).resolve().parent.parent / "assets" / "百丽母版.pptx")
    if verbose:
        print("%-14s %5s %9s %s" % ("图形", "形状", "最大cm", "状态"))
        print("-" * 46)
    bad = []
    for name, fn in CASES.items():
        prs = _P(M)
        xml = prs.slides._sldIdLst
        for sld in list(xml):
            rId = sld.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
            prs.part.drop_rel(rId)
            xml.remove(sld)
        sl = prs.slides.add_slide(prs.slide_master.slide_layouts[6])
        try:
            fn(sl)
            mx = 0.0
            for sh in sl.shapes:
                v = max(abs(cmof(sh.left)), abs(cmof(sh.top)),
                        cmof(sh.width), cmof(sh.height))
                mx = max(mx, v)
            ok = mx <= PAGE_W_CM
            if verbose:
                print("%-14s %5d %9.1f %s" % (name, len(sl.shapes), mx,
                                              "OK" if ok else "!! 超界"))
            if not ok:
                bad.append((name, round(mx, 1)))
        except Exception as e:
            if verbose:
                print("%-14s %5s %9s ERROR %s" % (name, "-", "-", str(e)[:32]))
            bad.append((name, "ERR:%s" % str(e)[:24]))
    if verbose:
        print("-" * 46)
        print("失败: %s" % (bad if bad else "无✓"))
    return bad


if __name__ == "__main__":
    import sys
    sys.exit(1 if self_test() else 0)