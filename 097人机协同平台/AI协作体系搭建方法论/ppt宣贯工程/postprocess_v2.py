#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""postprocess_v2.py —— V2.0 builder输出 → 精确几何重绘（A6核心工序）
路线：builder负责母版版式路由（2026封面/目录/蓝白绿-新/2026结尾，外框与二维码在版式层保留）；
     本脚本删除各页builder txBox/图形，按 text_layout_v2.blocks 的精确 rect(pt) 重绘：
     ① 内容页公共件：标题区(45,28)/结论条(45,476,869,40)主绿白字/双页码（右上13.1+右下零填充11.9，仅P2-P21）
     ② 对比页族 M1/M2 镜像几何（灰头#BFBFBF+灰体#EFEFEF ↔ 绿头#00B900+浅绿体#E0F3DF，中心菱形#007900）
     ③ P4↔P7 镜像同刻度（8段x=89+103i，两页共用）；P15 四卡S形错位 x=70/280/490/700；P13 行高46pt
     ④ P14 爬升曲线自绘（基线细灰+爬升段深绿粗线+终点大点，仅两端实测值，无中段刻度——UNKNOWN-2声明）
     ⑤ P20 设计态水印 20% 透明
纪律：所有文字从 text_layout_v2.json 原文提取；Z3 页脚零文字行；零红；琥珀每页≤3。
"""
import json, copy
from pathlib import Path
from pptx import Presentation
from pptx.util import Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn

BASE = Path("/workspace/097人机协同平台/AI协作体系搭建方法论/ppt宣贯工程")
SRC = BASE / "_v2_base.pptx"
OUT = BASE / "七步法方法论宣贯_V2.0.pptx"

TL = json.loads((BASE / "text_layout_v2.json").read_text(encoding="utf-8"))
P = {p["no"]: p for p in TL["pages"]}
ORDER = TL["physical_order"]

# ---------- 色板（color_v2.json 权威） ----------
C = {
    "green":  "00B900",   # 主绿
    "green_d":"007900",   # 深绿 deep_block
    "green_l":"E0F3DF",   # 浅绿体
    "green_l2":"E8F6E3",  # 浅绿条底
    "green_bd":"D2EFCE",  # 浅绿描边
    "green_tx":"008B00",  # 绿字（标签/结论）
    "soft":   "6AC463",   # 柔绿描边
    "gray_h": "BFBFBF",   # 灰头（旧态）
    "gray_b": "EFEFEF",   # 灰体（旧态）
    "gray_z": "F7F7F7",   # 斑马灰
    "gray_ln":"D9D9D9",   # 分隔线
    "gray_fr":"8B8B8B",   # 外框灰/描边灰
    "amber":  "FFB100",   # 琥珀（警示）
    "ink":    "0D0D0D",
    "ink2":   "404040",
    "white":  "FFFFFF",
}
# ---------- 字号（typography_v2 权威） ----------
SZ = {"title": 20, "subtitle": 12.6, "label": 14, "label_sub": 12.6, "body": 13.2,
      "body_sm": 12.6, "note": 10.5, "cell": 12.6, "closure": 12.6, "toc_item": 15.9,
      "display_num": 36, "display_end": 36, "display_start": 20, "display_claim": 24,
      "water": 28, "display_cover": 36, "display": 44}
OVR = {"P9_display": 32, "P18_display": 28}  # typography page_overrides
FONT = "微软雅黑"

def rgb(h): return RGBColor.from_string(C.get(h, h))

def _alpha(font_color_elem, pct):
    """给 solidFill/srgbClr 加透明度 pct=透明百分比(0-100)"""
    clr = font_color_elem.find(qn('a:srgbClr'))
    if clr is not None:
        a = clr.makeelement(qn('a:alpha'), {'val': str(int((100 - pct) * 1000))})
        clr.append(a)

def shape(slide, prst, x, y, w, h, fill=None, line=None, lw=0.75, dash=None):
    s = slide.shapes.add_shape(prst, Pt(x), Pt(y), Pt(w), Pt(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = rgb(line); s.line.width = Pt(lw)
        if dash:
            ln = s.line._get_or_add_ln()
            d = ln.makeelement(qn('a:prstDash'), {'val': dash}); ln.append(d)
    s.shadow.inherit = False
    s.text_frame.word_wrap = True
    return s

def put_text(sh, text, size, color="ink", bold=False, align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, vert=False, line_spacing=1.15):
    tf = sh.text_frame
    tf.clear()
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(4); tf.margin_right = Pt(4)
    tf.margin_top = Pt(2); tf.margin_bottom = Pt(2)
    if vert:
        tf._txBody.bodyPr.set('vert', 'eaVert')
    for i, ln in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run(); r.text = ln
        f = r.font
        f.size = Pt(size); f.bold = bold; f.name = FONT
        f.color.rgb = rgb(color)
    return sh

def box(slide, x, y, w, h, text, size, color="ink", bold=False, fill=None,
        line=None, lw=0.75, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        prst=MSO_SHAPE.RECTANGLE, vert=False, dash=None, alpha=None, line_spacing=1.15):
    s = shape(slide, prst, x, y, w, h, fill, line, lw, dash)
    put_text(s, text, size, color, bold, align, anchor, vert, line_spacing)
    if alpha is not None:
        _alpha(s.text_frame.paragraphs[0].runs[0].font.color._xFill, alpha)
    return s

def conn(slide, x1, y1, x2, y2, color="green", lw=2.0, arrow=True, dash=None):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Pt(x1), Pt(y1), Pt(x2), Pt(y2))
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(lw)
    c.shadow.inherit = False
    ln = c.line._get_or_add_ln()
    if dash:
        d = ln.makeelement(qn('a:prstDash'), {'val': dash}); ln.append(d)
    if arrow:
        te = ln.makeelement(qn('a:tailEnd'), {'type': 'triangle', 'w': 'med', 'len': 'med'})
        ln.append(te)
    return c

def txt(slide, x, y, w, h, text, size, color="ink", bold=False,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.2):
    """无底文字块（textbox）——仅用于无容器散字。"""
    tb = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
    tf = tb.text_frame
    tf.clear(); tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Pt(2); tf.margin_right = Pt(2)
    tf.margin_top = Pt(1); tf.margin_bottom = Pt(1)
    for i, ln in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = line_spacing
        r = p.add_run(); r.text = ln
        f = r.font
        f.size = Pt(size); f.bold = bold; f.name = FONT
        f.color.rgb = rgb(color)
    return tb

def B(no, zone_prefix=None, levels=None):
    out = []
    for b in P[no].get("blocks", []):
        if zone_prefix and not b["zone"].startswith(zone_prefix):
            continue
        if levels and b["level"] not in levels:
            continue
        out.append(b)
    return out

def T(no, zone_prefix=None, levels=None):
    return [b["text"] for b in B(no, zone_prefix, levels)]

def R(no, zone_prefix=None, levels=None, idx=0):
    bs = B(no, zone_prefix, levels)
    return bs[idx]["rect"] if bs else None

# ============================================================
# 公共件
# ============================================================
def chrome(slide, no):
    """标题区 + 结论条 + 双页码（内容页 P2-P21）"""
    p = P[no]
    shape(slide, MSO_SHAPE.RECTANGLE, 45, 28, 5, 32, fill="green")
    box(slide, 59, 26, 815, 34, p["title"], SZ["title"], "ink", True,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
    if p.get("subtitle"):
        box(slide, 59, 60, 855, 34, p["subtitle"], SZ["subtitle"], "ink2",
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)
    cl = p.get("closure") or ""
    if cl:
        box(slide, 45, 476, 869, 40, cl, SZ["closure"], "white", True, fill="green")
    n = int(no[1:])
    box(slide, 872, 29, 42, 20, str(n), 13.1, "green", True,
        align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    box(slide, 862, 519, 50, 17, "%02d" % n, 11.9, "green", False,
        align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)

# ============================================================
# 结构页
# ============================================================
def draw_cover(slide):
    p = P["P1"]
    title = T("P1", "主标题槽", ["display_cover"])[0]
    sub_full = T("P1", "副标+meta槽", ["subtitle"])[0]
    segs = sub_full.split("｜")
    box(slide, 90, 148, 780, 56, title, SZ["display_cover"], "ink", True, align=PP_ALIGN.CENTER)
    box(slide, 90, 214, 780, 30, segs[0], 14, "green_tx", True, align=PP_ALIGN.CENTER)
    box(slide, 90, 250, 780, 64, "\n".join(segs[1:]), SZ["subtitle"], "ink2", False, align=PP_ALIGN.CENTER, line_spacing=1.5)
    agenda = B("P1", "三段议程条", ["label"])
    fills = ["E8F6E3", "D8F0D3", "C8E9C2"]
    for i, b in enumerate(agenda):
        x, y, w, h = b["rect"]
        box(slide, x, y, w, h, b["text"], SZ["label"], "green_tx", True, fill=fills[i])

def draw_toc(slide, no):
    hi = {"S0": "01", "S1": "02", "S2": "03"}[no]
    box(slide, 140, 78, 30, 40, "目录", SZ["title"], "ink", True,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
    shape(slide, MSO_SHAPE.RECTANGLE, 140, 120, 60, 5, fill="green")
    items = B(no, "三段条目", ["toc_item"])
    for b in items:
        x, y, w, h = b["rect"]
        head, _, body = b["text"].partition("｜")
        num, _, name = head.partition("  ")
        hot = num.strip() == hi
        col = "green_tx" if hot else "ink2"
        box(slide, x, y + 6, 56, 52, num, 28, col, True, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)
        box(slide, x + 64, y + 4, w - 64, 32, name.strip(), SZ["toc_item"],
            "green_tx" if hot else "ink", True, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)
        box(slide, x + 64, y + 38, w - 64, 30, body, 12.6, "ink2",
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP)
        shape(slide, MSO_SHAPE.RECTANGLE, x + 64, y + 76, w - 64, 1, fill="gray_ln")

def draw_end(slide):
    p = P["P22"]
    title = T("P22", "落版主张槽", ["display"])[0]
    sign = T("P22", "署名槽", ["subtitle"])[0]
    # R2目检修复：主张y205与母版宗旨图片(160-211)交叠6pt → 下移至V1先例位y220起
    box(slide, 90, 220, 780, 80, title, SZ["display"], "ink", True, align=PP_ALIGN.CENTER)
    box(slide, 90, 315, 780, 30, sign, 14, "green_tx", True, align=PP_ALIGN.CENTER)

# ============================================================
# 内容页绘制器（P2-P21）
# ============================================================
def versus_frame(slide, no, body_h=None, lrows=None, rrows=None):
    """对比转化族 M1/M2 镜像几何公共绘制：头/体/✕✓/菱形。"""
    lh = T(no, "左头", ["label"])[0]
    rh = T(no, "右头", ["label"])[0]
    mid = T(no, "中心菱形", ["label"])[0]
    if body_h:  # M2 变体（P2）
        by, bh = 138, body_h
        my = 206
    else:       # M1 标准（P9/P17）
        by, bh = 138, 290
        my = 234
    box(slide, 45, 100, 396, 38, lh, SZ["label"], "ink2", True, fill="gray_h")
    shape(slide, MSO_SHAPE.RECTANGLE, 45, by, 396, bh, fill="gray_b")
    box(slide, 518, 100, 396, 38, rh, SZ["label"], "white", True, fill="green")
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 518, by, 396, bh, fill="green_l", line="green_bd", lw=1.0)
    box(slide, 450, my, 60, 60, mid, SZ["label"], "white", True, fill="green_d", prst=MSO_SHAPE.DIAMOND)
    for b in B(no, "左体", levels=["body"]):
        x, y, w, h = b["rect"]
        box(slide, x, y, w, h, "✕  " + b["text"], SZ["body"], "ink2",
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
    for b in B(no, "右体", levels=["body"]):
        x, y, w, h = b["rect"]
        box(slide, x, y, w, h, "✓  " + b["text"], SZ["body"], "ink",
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)

def draw_P2(slide):
    versus_frame(slide, "P2", body_h=235)
    for i in (1, 2, 3):
        x = R("P2", f"数字条{i}·主数字")[0]
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, 388, 279, 72, fill="green")
        d = T("P2", f"数字条{i}·主数字")[0]
        s = T("P2", f"数字条{i}·小注")[0]
        box(slide, x + 6, 388, 267, 44, d, SZ["display_num"], "white", True)
        box(slide, x + 6, 432, 267, 24, s, SZ["note"], "white")

def draw_P3(slide):
    conn(slide, 45, 155, 914, 155, color="gray_ln", lw=1.5, arrow=False)
    fills = {1: "gray_b", 2: "gray_b", 3: "amber", 4: "gray_b", 5: "amber", 6: "amber", 7: "green_d"}
    tcols = {7: "white"}
    for i in range(1, 8):
        tsr = R("P3", f"节点{i}·时间戳") or R("P3", f"节点{i}·转折")
        evr = R("P3", f"节点{i}·事件")
        tst = (T("P3", f"节点{i}·时间戳") or T("P3", f"节点{i}·转折"))[0]
        evt = (T("P3", f"节点{i}·事件") or [""])[0]
        x = tsr[0]; w = max(tsr[2], (evr[2] if evr else 118))
        fill = fills[i]; tc = tcols.get(i, "ink2" if fill == "gray_b" else "ink")
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, 140, w, 108, fill=fill)
        box(slide, x + 4, 140, w - 8, 20, tst, SZ["label_sub"], tc, True)
        box(slide, x + 4, 162, w - 8, 84, evt, SZ["body_sm"], tc,
            align=PP_ALIGN.CENTER, line_spacing=1.25)
        dot = shape(slide, MSO_SHAPE.OVAL, x + w / 2 - 5, 150, 10, 10,
                    fill="green_d" if i == 7 else ("amber" if fills[i] == "amber" else "gray_fr"))
    r = R("P3", "复盘子条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="gray_b")
    box(slide, r[0] + 6, r[1], r[2] - 12, r[3], T("P3", "复盘子条")[0], SZ["body_sm"], "ink2",
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    r2 = R("P3", "复盘结论条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r2, fill="green_l2")
    box(slide, r2[0] + 8, r2[1], r2[2] - 16, r2[3], T("P3", "复盘结论条")[0], SZ["body"], "green_tx",
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.3)

def flow_nodes(slide, no, prefix, y0, h, fill, line, tcol, size):
    """按 8/若干段刻度画节点（P4 链 / P7 上泳道 mini）——x 取自 blocks，与 M4 同刻度。"""
    ns = B(no, prefix)
    xs = sorted({b["rect"][0] for b in ns})
    prev = None
    for x in xs:
        w = 100
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y0, w, h, fill=fill, line=line, lw=1.0)
        if prev is not None:
            conn(slide, prev + w, y0 + h / 2, x, y0 + h / 2, color="gray_fr", lw=1.5)
        prev = x
    return xs

def draw_P4(slide):
    r = R("P4", "泳道标签竖条")
    box(slide, *r, T("P4", "泳道标签竖条")[0], SZ["label_sub"], "ink2", True,
        fill="gray_h", vert=True)
    xs = sorted({b["rect"][0] for b in B("P4", "节点", ["label"])})
    for x in xs:
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, 106, 100, 70, fill="gray_b", line="gray_h", lw=1.0)
    for b in B("P4", "节点"):
        x, y, w, h = b["rect"]
        if b["level"] == "label":
            box(slide, x, y, w, h, b["text"], SZ["label"], "ink", True)
        else:
            box(slide, x, y, w, h, b["text"], SZ["note"], "ink2")
    for i in range(len(xs) - 1):
        conn(slide, xs[i] + 100, 141, xs[i + 1], 141, color="gray_fr", lw=1.5)
    for z, fillc, tc in (("基线灰条", "gray_b", "ink2"), ("interpret灰条", "gray_z", "ink2")):
        r = R("P4", z)
        shape(slide, MSO_SHAPE.RECTANGLE, *r, fill=fillc)
        box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P4", z)[0], SZ["body"], tc,
            anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.25)
    r = R("P4", "镜像预告条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_l2")
    box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P4", "镜像预告条")[0], SZ["body_sm"], "green_tx",
        anchor=MSO_ANCHOR.MIDDLE)

def draw_P5(slide):
    for i in range(1, 7):
        hr = R("P5", f"格{i}·名头"); br = R("P5", f"格{i}·现场")
        shape(slide, MSO_SHAPE.RECTANGLE, hr[0], hr[1], hr[2], br[1] + br[3] - hr[1], fill="gray_b")
        box(slide, *hr, T("P5", f"格{i}·名头")[0], SZ["label"], "ink2", True, fill="gray_h")
        box(slide, br[0] + 8, br[1] + 4, br[2] - 16, br[3] - 8, T("P5", f"格{i}·现场")[0],
            SZ["body"], "ink2", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.35)
    # 回环弧 ⑥→①（外缘三段琥珀虚线 + 箭头，真回边）
    # 弧线走线y=88：副标文字底(~77)之下、格区顶(95)之上的缝隙（R1目检修复：原y68穿副标文字行）
    conn(slide, 913, 346, 921, 346, color="amber", lw=2, arrow=False, dash="dash")
    conn(slide, 921, 346, 921, 88, color="amber", lw=2, arrow=False, dash="dash")
    conn(slide, 921, 88, 185, 88, color="amber", lw=2, arrow=False, dash="dash")
    conn(slide, 185, 88, 185, 93, color="amber", lw=2, arrow=True, dash="dash")
    r = R("P5", "回环弧标注")
    box(slide, *r, T("P5", "回环弧标注")[0], SZ["body_sm"], "ink2", True,
        fill="gray_z", anchor=MSO_ANCHOR.MIDDLE)

def draw_P6(slide):
    xs = []
    for i in range(1, 7):
        r = R("P6", f"mini格{i}")
        xs.append(r[0])
        box(slide, *r, T("P6", f"mini格{i}")[0], SZ["label_sub"], "ink2", True, fill="gray_b")
    for k, x in enumerate((173, 467, 761)):
        s = shape(slide, MSO_SHAPE.DOWN_ARROW, x, 156, 24, 14, fill="gray_h")
    for i in range(1, 4):
        hr = R("P6", f"硬伤{i}·名头"); br = R("P6", f"硬伤{i}·白话")
        shape(slide, MSO_SHAPE.RECTANGLE, hr[0], hr[1], hr[2], br[1] + br[3] - hr[1],
              fill="gray_b", line="gray_h", lw=0.75)
        box(slide, *hr, T("P6", f"硬伤{i}·名头")[0], SZ["label"], "ink2", True, fill="gray_h")
        box(slide, br[0] + 8, br[1] + 4, br[2] - 16, br[3] - 8, T("P6", f"硬伤{i}·白话")[0],
            SZ["body_sm"], "ink2", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.35)
    for x in (173, 467, 761):
        shape(slide, MSO_SHAPE.DOWN_ARROW, x, 326, 24, 14, fill="green")
    for i in range(1, 4):
        r = R("P6", f"治法三柱·柱{i}")
        box(slide, *r, T("P6", f"治法三柱·柱{i}")[0], SZ["label"], "white", True, fill="green_d")

def draw_P7(slide):
    # 上泳道（灰带 + 8 mini 复现，M4 同刻度）
    r = R("P7", "上泳道标签")
    box(slide, *r, T("P7", "上泳道标签")[0], SZ["label_sub"], "ink2", True, fill="gray_h", vert=True)
    shape(slide, MSO_SHAPE.RECTANGLE, 89, 100, 825, 86, fill="gray_z")
    xs = sorted({b["rect"][0] for b in B("P7", "上泳道·节点")})
    for x in xs:
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, 126, 100, 28, fill="gray_b", line="gray_h", lw=0.75)
    for b in B("P7", "上泳道·节点"):
        x, y, w, h = b["rect"]
        box(slide, x, y, w, h, b["text"], SZ["label_sub"], "ink2", True)
    cap = R("P7", "上泳道·全人角标")
    box(slide, *cap, T("P7", "上泳道·全人角标")[0], 9.5, "ink2", True)
    # 转化带
    shape(slide, MSO_SHAPE.RIGHT_ARROW, 340, 192, 280, 30, fill="green")
    box(slide, 368, 194, 224, 26, T("P7", "转化带")[0], SZ["label"], "white", True)
    # 下泳道（浅绿带 + 工序节点）
    r = R("P7", "下泳道标签")
    box(slide, *r, T("P7", "下泳道标签")[0], SZ["label"], "white", True, fill="green", vert=True)
    shape(slide, MSO_SHAPE.RECTANGLE, 89, 228, 825, 140, fill="green_l2")
    for b in B("P7", "下泳道·"):
        x, y, w, h = b["rect"]
        if b["zone"] == "下泳道·送检端":
            box(slide, x, y, w, h, b["text"], SZ["label"], "white", True, fill="green_d",
                prst=MSO_SHAPE.ROUNDED_RECTANGLE)
        elif b["zone"] == "下泳道·接活端":
            box(slide, x, y, w, h, b["text"], SZ["label"], "green_tx", True,
                fill="white", line="green", lw=1.5, prst=MSO_SHAPE.ROUNDED_RECTANGLE)
        else:
            box(slide, x, y, w, h, b["text"], SZ["label_sub"], "ink", True,
                fill="green_l", line="green", lw=1.0, prst=MSO_SHAPE.ROUNDED_RECTANGLE)
    # 三关口（琥珀菱形 + 标签，配额顶格3）
    for z, dx in (("关口1", -20), ("关口2", -20), ("关口3", -20)):
        r = R("P7", z)
        shape(slide, MSO_SHAPE.DIAMOND, r[0] + dx, r[1] - 3, 20, 20, fill="amber")
        box(slide, *r, T("P7", z)[0], SZ["label_sub"], "ink2", True,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
    # 收口条
    r = R("P7", "收口条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, r[0] + 10, r[1], r[2] - 20, r[3], T("P7", "收口条")[0], SZ["body"], "white", True,
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.3)

def draw_P8(slide):
    names = ["前台", "指挥", "工序专员", "质检", "修理工", "机动"]
    for i in range(1, 7):
        pr = R("P8", f"行{i}·{names[i-1]}pill")
        dr = R("P8", f"行{i}·职责条")
        if i == 1:
            box(slide, *pr, T("P8", f"行{i}·{names[i-1]}pill")[0], 12.6, "white", True, fill="green_d")
        else:
            box(slide, *pr, T("P8", f"行{i}·{names[i-1]}pill")[0], 12.6, "green_tx", True, fill="green_l")
        shape(slide, MSO_SHAPE.RECTANGLE, *dr, fill="white", line="gray_ln", lw=0.75)
        box(slide, dr[0] + 10, dr[1], dr[2] - 20, dr[3], T("P8", f"行{i}·职责条")[0],
            SZ["body_sm"], "ink", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
    r = R("P8", "成本条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P8", "成本条")[0], SZ["body_sm"], "white", True)

def draw_P9(slide):
    versus_frame(slide, "P9")
    # 右体加高容纳数字行（138→438：blocks 小注底 434）
    r = R("P9", "右体·数字行")
    box(slide, *r, T("P9", "右体·数字行")[0], OVR["P9_display"], "green_d", True)
    r2 = R("P9", "右体·数字小注")
    box(slide, *r2, T("P9", "右体·数字小注")[0], SZ["note"], "ink2")
    r3 = R("P9", "示例题注记")
    box(slide, *r3, T("P9", "示例题注记")[0], SZ["note"], "ink2", align=PP_ALIGN.CENTER)

def draw_P10(slide):
    r = R("P10", "顶部徽章条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, *r, T("P10", "顶部徽章条")[0], SZ["label"], "white", True)
    r = R("P10", "入口竖条")
    box(slide, *r, T("P10", "入口竖条")[0], SZ["label"], "green_tx", True,
        fill="white", line="green", lw=1.5, vert=True)
    r = R("P10", "出口竖条")
    box(slide, *r, T("P10", "出口竖条")[0], SZ["label"], "white", True, fill="green_d", vert=True)
    for i in range(1, 4):
        nr = R("P10", f"通道{i}·名"); wr = R("P10", f"通道{i}·白话")
        shape(slide, MSO_SHAPE.RECTANGLE, nr[0], nr[1], nr[2], wr[1] + wr[3] - nr[1],
              fill="green_l", line="green_bd", lw=1.0)
        box(slide, *nr, T("P10", f"通道{i}·名")[0], SZ["label"], "ink", True,
            align=PP_ALIGN.LEFT)
        box(slide, wr[0] + 10, wr[1], wr[2] - 20, wr[3], T("P10", f"通道{i}·白话")[0],
            SZ["body_sm"], "ink2", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
        conn(slide, 850, nr[1] + 40, 868, nr[1] + 40, color="green", lw=2)
    r = R("P10", "档线规矩条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_l2")
    box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P10", "档线规矩条")[0], SZ["body_sm"], "green_tx")

def draw_P11(slide):
    sr = R("P11", "起点块·名"); sn = R("P11", "起点块·小注")
    shape(slide, MSO_SHAPE.RECTANGLE, sr[0], sr[1], sr[2], sn[1] + sn[3] - sr[1],
          fill="white", line="gray_fr", lw=1.25)
    box(slide, *sr, T("P11", "起点块·名")[0], 12.6, "ink", True)
    box(slide, sn[0] + 4, sn[1], sn[2] - 8, sn[3], T("P11", "起点块·小注")[0], 9.5, "ink2", line_spacing=1.25)
    for i, nm in ((1, "一"), (2, "二"), (3, "三"), (4, "四")):
        nr = R("P11", f"关卡{nm}·名"); wr = R("P11", f"关卡{nm}·白话")
        shape(slide, MSO_SHAPE.RECTANGLE, nr[0], nr[1], nr[2], wr[1] + wr[3] - nr[1],
              fill="gray_z")
        if nm == "三":
            shape(slide, MSO_SHAPE.DIAMOND, nr[0] + 6, nr[1] + 6, 20, 20, fill="amber")
            box(slide, nr[0] + 28, nr[1] + 2, nr[2] - 30, 30, T("P11", f"关卡{nm}·名")[0],
                12.6, "ink", True, align=PP_ALIGN.LEFT)
        else:
            box(slide, *nr, T("P11", f"关卡{nm}·名")[0], 12.6, "ink2", True, fill="gray_h")
        box(slide, wr[0] + 6, wr[1], wr[2] - 12, wr[3], T("P11", f"关卡{nm}·白话")[0],
            9.5, "ink2", anchor=MSO_ANCHOR.TOP, line_spacing=1.3)
    er = R("P11", "终点块")
    box(slide, *er, T("P11", "终点块")[0], 14, "white", True, fill="green_d")
    # 链箭头（真时序 LR）
    for x1, x2 in ((173, 185), (323, 327), (465, 469), (607, 611), (749, 753)):
        conn(slide, x1, 215, x2, 215, color="green", lw=2.5)
    r = R("P11", "实测条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, r[0] + 10, r[1], r[2] - 20, r[3], T("P11", "实测条")[0], SZ["body"], "white", True,
        anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.3)

def draw_P12(slide):
    r = R("P12", "时间线起标")
    box(slide, *r, T("P12", "时间线起标")[0], 9.5, "ink2", align=PP_ALIGN.LEFT)
    conn(slide, 80, 160, 890, 160, color="gray_ln", lw=1.5, arrow=False)
    n1 = R("P12", "时间线·节点1")
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, *n1, fill="gray_b")
    box(slide, n1[0], n1[1] + 20, n1[2], n1[3] - 20, T("P12", "时间线·节点1")[0],
        SZ["label_sub"], "ink2", True)
    for i in (2, 3):
        nr = R("P12", f"时间线·节点{i}·名"); wr = R("P12", f"时间线·节点{i}·白话")
        fill = "green_d" if i == 3 else "gray_b"
        tc = "white" if i == 3 else "ink2"
        shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, nr[0], nr[1] - 4, nr[2], wr[1] + wr[3] - nr[1] + 4,
              fill=fill)
        box(slide, *nr, T("P12", f"时间线·节点{i}·名")[0], SZ["label_sub"], tc, True,
            align=PP_ALIGN.LEFT)
        box(slide, wr[0] + 6, wr[1], wr[2] - 12, wr[3], T("P12", f"时间线·节点{i}·白话")[0],
            SZ["note"], tc, align=PP_ALIGN.LEFT)
        shape(slide, MSO_SHAPE.DIAMOND, nr[0] - 10, 112, 16, 16, fill="amber")
    conn(slide, 280, 150, 330, 150, color="gray_fr", lw=1.5)
    conn(slide, 590, 150, 650, 150, color="green", lw=2)
    for i in range(1, 5):
        r = R("P12", f"登记卡{i}")
        box(slide, r[0], r[1], r[2], 92, T("P12", f"登记卡{i}")[0], SZ["label"], "ink", True,
            fill="white", line="soft", lw=1.5)
        box(slide, r[0], r[1] + 92, r[2], 38, "第%d件" % i, SZ["note"], "green_tx")
    r = R("P12", "登记卡尾注")
    box(slide, *r, T("P12", "登记卡尾注")[0], 9.5, "ink2", align=PP_ALIGN.CENTER)
    r = R("P12", "一页纸总结条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, r[0] + 10, r[1], r[2] - 20, r[3], T("P12", "一页纸总结条")[0], SZ["body"], "white", True,
        anchor=MSO_ANCHOR.MIDDLE)

def draw_P13(slide):
    for z, fillc, tc in (("列头·毛病列", "gray_h", "ink2"), ("列头·治法列", "green", "white"),
                         ("列头·效果列", "white", "green_tx")):
        r = R("P13", z)
        lw = 1.25 if z == "列头·效果列" else 0
        box(slide, *r, T("P13", z)[0], SZ["cell"], tc, True, fill=fillc,
            line="green" if z == "列头·效果列" else None, lw=1.25)
    for i in range(1, 7):
        zebra = "gray_z" if i % 2 == 0 else "white"
        shape(slide, MSO_SHAPE.RECTANGLE, 45, 129 + 48 * (i - 1), 869, 46, fill=zebra)
    shape(slide, MSO_SHAPE.RECTANGLE, 349, 129, 1, 276, fill="gray_ln")
    shape(slide, MSO_SHAPE.RECTANGLE, 658, 129, 1, 276, fill="gray_ln")
    for b in B("P13"):
        z = b["zone"]; x, y, w, h = b["rect"]
        if z.startswith("行"):
            if z.endswith("毛病"):
                box(slide, x + 6, y, w - 12, h, b["text"], SZ["cell"], "ink2",
                    align=PP_ALIGN.LEFT)
            elif z.endswith("治法"):
                box(slide, x + 6, y, w - 12, h, "→ " + b["text"], SZ["cell"], "ink",
                    align=PP_ALIGN.LEFT)
            else:
                box(slide, x + 6, y, w - 12, h, b["text"], SZ["cell"], "ink",
                    align=PP_ALIGN.LEFT)
    r = R("P13", "底通栏效果条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_d")
    box(slide, *r, T("P13", "底通栏效果条")[0], SZ["body"], "white", True)

def draw_P14(slide):
    # 自定义爬升曲线：基线细灰 + 爬升段深绿粗线（两段折线）+ 终点大点；仅两端实测，无中段刻度
    conn(slide, 85, 300, 140, 300, color="gray_fr", lw=2, arrow=False)
    conn(slide, 140, 300, 330, 240, color="green_d", lw=5, arrow=False)
    conn(slide, 330, 240, 552, 152, color="green_d", lw=5, arrow=True)
    shape(slide, MSO_SHAPE.OVAL, 546, 140, 22, 22, fill="green_d")
    conn(slide, 85, 316, 95, 316, color="gray_ln", lw=1, arrow=False)
    for b in B("P14"):
        z = b["zone"]; x, y, w, h = b["rect"]
        if z == "曲线·终点标注":
            box(slide, x, y, w, h, b["text"], SZ["display_end"], "green_d", True,
                anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT, line_spacing=1.1)
        elif z == "曲线·起点标注":
            box(slide, x, y, w, h, b["text"], SZ["display_start"], "gray_fr", True,
                anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT, line_spacing=1.1)
        elif z == "曲线·起点小注":
            box(slide, x, y, w, h, b["text"], SZ["note"], "ink2", align=PP_ALIGN.LEFT)
        elif z == "曲线·中部旗标":
            box(slide, x, y, w, h, b["text"], SZ["label"], "green_tx", True, fill="green_l2")
        elif "数字" in z:
            continue
        elif "小注" in z:
            shape(slide, MSO_SHAPE.RECTANGLE, x - 6, y - 6, w + 12, h + 12, fill="white",
                  line="soft", lw=1.5)
            box(slide, x, y, w, h, b["text"], SZ["note"], "ink2",
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.3)
    for i in (1, 2):
        dr = R("P14", f"旁挂卡{i}·数字")
        shape(slide, MSO_SHAPE.RECTANGLE, dr[0] - 6, 89, dr[2] + 12, 218, fill="white",
              line="soft", lw=1.5)
        box(slide, dr[0], dr[1], dr[2], dr[3], T("P14", f"旁挂卡{i}·数字")[0],
            SZ["display_num"], "green", True)
    r = R("P14", "前提条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, r[0] + 10, r[1], r[2] - 20, r[3], T("P14", "前提条")[0], SZ["body"], "white", True,
        anchor=MSO_ANCHOR.MIDDLE)

def draw_P15(slide):
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, 45, 95, 869, 330, fill="green_l2")
    for i in range(1, 5):
        dr = R("P15", f"数字卡{i}·数字")
        y0 = dr[1] - 20
        shape(slide, MSO_SHAPE.RECTANGLE, dr[0] - 8, y0, 223, 176, fill="white", line="soft", lw=1.5)
    for b in B("P15"):
        z = b["zone"]; x, y, w, h = b["rect"]
        if z.endswith("·数字"):
            box(slide, x, y, w, h, b["text"], SZ["display_num"], "green", True)
        elif z.endswith("·含义"):
            box(slide, x, y, w, h, b["text"], SZ["note"], "ink2",
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.3)
        else:  # 角标 快/省/稳
            box(slide, x, y - 2, w, h + 4, b["text"], 12.6, "white", True, fill="green")
    for x in (276, 486, 696):
        shape(slide, MSO_SHAPE.RIGHT_ARROW, x - 6, 195, 14, 18, fill="green")

def draw_P16(slide):
    r = R("P16", "比喻引导语")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_l2")
    box(slide, *r, T("P16", "比喻引导语")[0], SZ["body_sm"], "green_tx", True)
    for i in range(1, 4):
        gr = R("P16", f"行{i}·获得感句")
        box(slide, gr[0], gr[1] + 4, gr[2], gr[3] - 8, T("P16", f"行{i}·获得感句")[0],
            SZ["label"], "ink", True, fill="white", line="soft", lw=1.5)
        for kind, fillc, tc in (("以前", "gray_b", "ink2"), ("现在", "green_l", "green_tx")):
            cr = R("P16", f"行{i}·{kind}chip")
            box(slide, *cr, T("P16", f"行{i}·{kind}chip")[0], SZ["note"], tc, fill=fillc,
                align=PP_ALIGN.LEFT)
    r = R("P16", "资产化小条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_d")
    box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P16", "资产化小条")[0], SZ["body"], "white", True)

def draw_P17(slide):
    versus_frame(slide, "P17")
    r = R("P17", "底部转化条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P17", "底部转化条")[0], SZ["body_sm"], "white", True)

def draw_P18(slide):
    for i, nm in ((1, "可控"), (2, "可查"), (3, "可算")):
        pr = R("P18", f"行{i}·{nm}pill")
        box(slide, *pr, nm, SZ["label"], "green_tx", True, fill="green_l")
        mr = R("P18", f"行{i}·机制")
        shape(slide, MSO_SHAPE.RECTANGLE, *mr, fill="white", line="gray_ln", lw=0.75)
        box(slide, mr[0] + 8, mr[1], mr[2] - 16, mr[3], T("P18", f"行{i}·机制")[0],
            SZ["body_sm"], "ink", align=PP_ALIGN.LEFT, line_spacing=1.3)
        er = R("P18", f"行{i}·证据")
        shape(slide, MSO_SHAPE.RECTANGLE, *er, fill="white", line="gray_ln", lw=0.75)
        box(slide, er[0] + 8, er[1], er[2] - 16, er[3], T("P18", f"行{i}·证据")[0],
            SZ["body_sm"], "ink2", align=PP_ALIGN.LEFT, line_spacing=1.3)
    shape(slide, MSO_SHAPE.RECTANGLE, 790, 95, 124, 328, fill="green_d")
    r = R("P18", "汇聚竖条·主字")
    box(slide, *r, T("P18", "汇聚竖条·主字")[0], OVR["P18_display"], "white", True, vert=True)
    r = R("P18", "汇聚条·小字")
    box(slide, *r, T("P18", "汇聚条·小字")[0], SZ["note"], "white", vert=True, line_spacing=1.4)
    r = R("P18", "季度抓手条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_l2")
    box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P18", "季度抓手条")[0], SZ["body_sm"], "green_tx")

def draw_P19(slide):
    for i in range(1, 8):
        nr = R("P19", f"七步·{i}名")
        x = nr[0]
        last = (i == 7)
        prst = MSO_SHAPE.PENTAGON if i == 1 else MSO_SHAPE.CHEVRON
        shape(slide, prst, x - 4, 102, 130, 144,
              fill="009000" if last else "green_l")
        box(slide, x + 2, nr[1], 114, nr[3], T("P19", f"七步·{i}名")[0], SZ["label"],
            "white" if last else "ink", True)
        wr = R("P19", f"七步·{i}白话")
        box(slide, x + 4, wr[1], 110, wr[3], T("P19", f"七步·{i}白话")[0], SZ["note"],
            "white" if last else "ink2", anchor=MSO_ANCHOR.TOP, line_spacing=1.3)
    r = R("P19", "中缝小字")
    box(slide, *r, T("P19", "中缝小字")[0], SZ["body_sm"], "ink2", align=PP_ALIGN.CENTER)
    for i in range(1, 5):
        qr = R("P19", f"四问卡{i}·问")
        shape(slide, MSO_SHAPE.RECTANGLE, qr[0], qr[1] - 4, qr[2], 100, fill="white",
              line="soft", lw=1.5)
        box(slide, qr[0] + 6, qr[1], qr[2] - 12, qr[3], T("P19", f"四问卡{i}·问")[0],
            SZ["label_sub"], "ink", True, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
        sr2 = R("P19", f"四问卡{i}·打分")
        box(slide, *sr2, T("P19", f"四问卡{i}·打分")[0], SZ["note"], "green_tx")
    r = R("P19", "裁定条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_d")
    box(slide, *r, T("P19", "裁定条")[0], SZ["body"], "white", True)

def water_png(slide, x, y, w, h, text):
    """P20 设计态水印：PIL 渲染真透明 PNG 叠整页底层（灰字约22%不透明——
    设计语『灰字20%透明』的视觉意图实现；图片件不与内容文字框互扰）"""
    from PIL import Image, ImageDraw, ImageFont
    S = 4  # 4x 超采样
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype("/home/knodo/.fonts/msyhbd.ttc", SZ["water"] * S)
    bbox = d.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((w * S - tw) / 2 - bbox[0], (h * S - th) / 2 - bbox[1]), text,
           font=f, fill=(0x8B, 0x8B, 0x8B, 56))
    p = BASE / "_p20_water.png"
    img.save(p)
    slide.shapes.add_picture(str(p), Pt(x), Pt(y), Pt(w), Pt(h))
    return p

def draw_P20(slide):
    r = R("P20", "设计中水印")
    water_png(slide, r[0], r[1], r[2], r[3], T("P20", "设计中水印")[0])
    for i, nm in ((1, "备数段"), (2, "质量段"), (3, "资产段")):
        nr = R("P20", f"段{i}·{nm}·名")
        wr = R("P20", f"段{i}·{nm}·职责")
        shape(slide, MSO_SHAPE.RECTANGLE, nr[0], nr[1], nr[2], wr[1] + wr[3] - nr[1],
              fill="white", line="gray_fr", lw=1.25)
        box(slide, *nr, T("P20", f"段{i}·{nm}·名")[0], SZ["label"], "ink2", True, fill="gray_z")
        box(slide, wr[0] + 8, wr[1] + 4, wr[2] - 16, wr[3] - 8, T("P20", f"段{i}·{nm}·职责")[0],
            SZ["body_sm"], "ink2", align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.35)
    for x1, x2 in ((326, 338), (620, 632)):
        conn(slide, x1, 198, x2, 198, color="gray_fr", lw=2)
    for z in ("关卡1·挂载拍板", "关卡2·质量拍板", "关卡3·批次收官"):
        r = R("P20", z)
        shape(slide, MSO_SHAPE.DIAMOND, r[0] - 22, r[1] - 2, 20, 20, fill="amber")
        box(slide, *r, T("P20", z)[0], SZ["label_sub"], "ink2", True,
            align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
    r = R("P20", "11名编队注条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="white", line="gray_ln", lw=0.75)
    box(slide, r[0] + 10, r[1], r[2] - 20, r[3], T("P20", "11名编队注条")[0], SZ["body_sm"],
        "ink", anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.3)
    r = R("P20", "起步注条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="white", line="green", lw=1.0)
    box(slide, r[0] + 8, r[1], r[2] - 16, r[3], T("P20", "起步注条")[0], SZ["body_sm"], "green_tx")

def draw_P21(slide):
    for i in range(1, 5):
        qr = R("P21", f"四问格{i}·问")
        sr2 = R("P21", f"四问格{i}·打分")
        shape(slide, MSO_SHAPE.RECTANGLE, qr[0], qr[1] - 4, qr[2], sr2[1] + sr2[3] - qr[1] + 6,
              fill="white", line="soft", lw=1.5)
        box(slide, qr[0] + 8, qr[1], qr[2] - 16, qr[3], T("P21", f"四问格{i}·问")[0],
            SZ["label_sub"], "ink", True, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE)
        box(slide, *sr2, T("P21", f"四问格{i}·打分")[0], SZ["note"], "green_tx")
    r = R("P21", "主张条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green_d")
    box(slide, *r, T("P21", "主张条", ["display_claim"])[0], SZ["display_claim"], "white", True,
        line_spacing=1.5)
    r = R("P21", "联系指引条")
    shape(slide, MSO_SHAPE.RECTANGLE, *r, fill="green")
    box(slide, r[0] + 10, r[1], r[2] - 20, r[3], T("P21", "联系指引条")[0], SZ["body_sm"],
        "white", True, anchor=MSO_ANCHOR.MIDDLE)

DRAWERS = {"P2": draw_P2, "P3": draw_P3, "P4": draw_P4, "P5": draw_P5, "P6": draw_P6,
           "P7": draw_P7, "P8": draw_P8, "P9": draw_P9, "P10": draw_P10, "P11": draw_P11,
           "P12": draw_P12, "P13": draw_P13, "P14": draw_P14, "P15": draw_P15, "P16": draw_P16,
           "P17": draw_P17, "P18": draw_P18, "P19": draw_P19, "P20": draw_P20, "P21": draw_P21}
STRUCT = {"P1": draw_cover, "S0": draw_toc, "S1": draw_toc, "S2": draw_toc, "P22": draw_end}

def clear_slide(slide):
    for sh in list(slide.shapes):
        sh._element.getparent().remove(sh._element)

def main():
    prs = Presentation(str(SRC))
    assert len(prs.slides) == len(ORDER) == 25, \
        f"slides={len(prs.slides)} != 25"
    for slide, no in zip(prs.slides, ORDER):
        clear_slide(slide)
        if no == "P1":
            draw_cover(slide)
        elif no == "P22":
            draw_end(slide)
        elif no in ("S0", "S1", "S2"):
            draw_toc(slide, no)
        else:
            chrome(slide, no)
            DRAWERS[no](slide)
    prs.save(str(OUT))
    print("post-draw saved:", OUT)

if __name__ == "__main__":
    main()
