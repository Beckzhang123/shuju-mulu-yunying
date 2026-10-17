#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
preview_render.py —— 无Office 环境下的 PPT 视觉预览渲染器

原理：读取真实 EMU 坐标 + 真实字号 + 真实填充色，用 PIL 绘制成 PNG。
按 EMU→像素等比映射，能真实反映版式、层级、色彩、溢出。
目的：在没有 Office/WPS 的机器上做目视验证（几何 + 排版 + 配色）。

用法：
  python preview_render.py <file.pptx> --outdir 目录 [--pages 1,2,3] [--scale 120]
"""
import os, sys, argparse, glob
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Emu

EMU_PER_CM = 360000
SCALE = 120.0 /EMU_PER_CM   # 默认 120 px/cm

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    # Linux：用户级与系统级常见字体路径
    os.path.expanduser("~/.local/share/fonts/msyh.ttc"),
    os.path.expanduser("~/.fonts/msyh.ttc"),
    "/usr/share/fonts/msyh.ttc",
    "/usr/share/fonts/chinese/msyh.ttc",
    "/usr/share/fonts/truetype/msyh.ttc",
]
FONT_CANDIDATES_BOLD = [
    r"C:\Windows\Fonts\msyhbd.ttc",
    os.path.expanduser("~/.local/share/fonts/msyhbd.ttc"),
    os.path.expanduser("~/.fonts/msyhbd.ttc"),
    "/usr/share/fonts/msyhbd.ttc",
    "/usr/share/fonts/chinese/msyhbd.ttc",
    "/usr/share/fonts/truetype/msyhbd.ttc",
]
_font_cache = {}


def get_font(px, bold=False):
    px = max(int(px), 7)
    key = (px, bold)
    if key in _font_cache:
        return _font_cache[key]
    path = None
    for cand in (FONT_CANDIDATES_BOLD if bold else FONT_CANDIDATES):
        if os.path.exists(cand):
            path = cand
            break
    if path is None:
        return None
    try:
        f = ImageFont.truetype(path, px)
    except Exception:
        return None
    _font_cache[key] = f
    return f


def emu2px(v):
    return int(round(int(v) * SCALE))


def rgb_of(color, default=(60, 60, 60)):
    try:
        return tuple(color.rgb)
    except Exception:
        return default


def wrap_cn(text, font, maxw, draw):
    """按像素宽度折行（中文逐字，西文按词）。"""
    lines = []
    for para in text.split("\n"):
        if not para:
            lines.append("")
            continue
        cur = ""
        for ch in para:
            trial = cur + ch
            w = draw.textlength(trial, font=font)
            if w > maxw and cur:
                lines.append(cur)
                cur = ch
            else:
                cur = trial
        if cur:
            lines.append(cur)
    return lines


def render_slide(slide, W_px, H_px, idx, outdir, bg=(255, 255, 255)):
    img = Image.new("RGB", (W_px, H_px), bg)
    d = ImageDraw.Draw(img, "RGBA")

    for sh in slide.shapes:
        try:
            l, t = emu2px(sh.left), emu2px(sh.top)
            w, h = emu2px(sh.width), emu2px(sh.height)
        except Exception:
            continue

        # 填充
        fill = None
        try:
            if sh.fill.type == 1:
                fill = rgb_of(sh.fill.fore_color)
        except Exception:
            pass
        # 线条
        line = None
        try:
            if sh.line.fill.type == 1:
                line = rgb_of(sh.line.color)
        except Exception:
            pass

        # 归一化矩形（负宽/负高会让 PIL 报错）
        try:
            _x1, _y1 = min(l, l + w), min(t, t + h)
            _x2, _y2 = max(l, l + w), max(t, t + h)
            box = (int(_x1), int(_y1), int(max(_x2, _x1 + 1)), int(max(_y2, _y1 + 1)))
            w = box[2] - box[0]
            h = box[3] - box[1]
            l, t = box[0], box[1]
        except Exception:
            continue

        # 归一化矩形（负宽/负高会让 PIL 报错）
        x1, y1 = min(l, l + w), min(t, t + h)
        is_textbox = sh.has_text_frame and not fill
        try:
            if fill or line:
                if sh.shape_type is not None and "ROUNDED" in str(sh.shape_type):
                    d.rounded_rectangle(box, radius=max(6, min(w, h) // 12),
                                        fill=fill, outline=line, width=2 if line else 0)
                else:
                    d.rectangle(box, fill=fill, outline=line, width=2 if line else 0)
        except Exception:
            # Freeform / 复杂路径 PIL 可能不支持，跳过填充不影响目视判断
            try:
                if fill:
                    d.rectangle(box, fill=fill)
            except Exception:
                pass

        # 表格：逐格绘制（否则预览空白，无法目视验证表格页）
        if getattr(sh, "has_table", False) and sh.has_table:
            tbl = sh.table
            nr, nc = len(tbl.rows), len(tbl.columns)
            cw = w / nc
            chh = h / nr
            for ri, row in enumerate(tbl.rows):
                for ci in range(nc):
                    cell = row.cells[ci]
                    cx = l + ci * cw
                    cy = t + ri * chh
                    cx1, cy1 = min(cx, cx + cw), min(cy, cy + chh)
                    cx2, cy2 = max(cx, cx + cw), max(cy, cy + chh)
                    cbox = (cx1, cy1, max(cx2, cx1 + 1), max(cy2, cy1 + 1))
                    cf = None
                    try:
                        if cell.fill.type == 1:
                            cf = rgb_of(cell.fill.fore_color, (255, 255, 255))
                    except Exception:
                        pass
                    d.rectangle(cbox, fill=cf or (255, 255, 255),
                                outline=(200, 200, 200), width=1)
                    ct = (cell.text or "").strip()
                    if not ct:
                        continue
                    f = get_font(max(int(9 * 1.34), 8), False)
                    ct_lines = ct.split("\n")
                    lh_ = int(f.size * 1.25) if hasattr(f, "size") else 12
                    ty = cy + chh / 2 - len(ct_lines) * lh_ / 2
                    for ln_ in ct_lines:
                        try:
                            tw_ = d.textlength(ln_, font=f)
                            d.text((cx + (cw - tw_) / 2, ty), ln_, font=f,
                                   fill=(40, 40, 40))
                        except Exception:
                            pass
                        ty += lh_
            continue

        if not sh.has_text_frame:
            continue
        tf = sh.text_frame
        if not (tf.text or "").strip():
            continue
        ml = emu2px(tf.margin_left or 0)
        mr = emu2px(tf.margin_right or 0)
        maxw = max(w - ml - mr, 10)
        cur_px = 12

        # 段落渲染（支持垂直居中）
        anchor = str(tf.vertical_anchor or "")
        # 先量出总高度用于居中
        blocks = []
        y_cursor = 0
        for p in tf.paragraphs:
            runs = [r for r in p.runs if (r.text or "").strip()]
            if not runs:
                y_cursor += 8
                blocks.append((None, None, None, None, 8))
                continue
            r0 = runs[0]
            sz_pt = r0.font.size.pt if r0.font.size else 14
            px = max(int(sz_pt * 1.34), 8)
            f = get_font(px, bool(r0.font.bold))
            col = rgb_of(r0.font.color, (40, 40, 40)) if r0.font.color else (40, 40, 40)
            text = "".join(r.text for r in runs)
            lh = int(px * 1.38)
            lines = wrap_cn(text, f, maxw, d)
            al = str(p.alignment or "")
            blocks.append((lines, f, col, al, len(lines) * lh + 5))
            cur_px = px
            y_cursor += len(lines) * lh + 5

        y = t + 4
        if "MIDDLE" in anchor:
            y = t + max((h - y_cursor) / 2.0, 0)
        for lines, f, col, al, blk_h in blocks:
            if lines is None:
                y += blk_h
                continue
            lh = int(cur_px * 1.38)
            for line in lines:
                try:
                    lw = d.textlength(line, font=f)
                    if "CENTER" in al:
                        x = l + (w - lw) / 2
                    elif "RIGHT" in al:
                        x = l + w - mr - lw
                    else:
                        x = l + ml
                    d.text((x, y), line, font=f, fill=col)
                except Exception:
                    pass
                y += lh
            y += 5
            if y > H_px:
                break

    out = Path(outdir) / ("slide_%02d.png" % idx)
    img.save(str(out))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--pages", default="")
    ap.add_argument("--scale", type=float, default=120.0)
    a = ap.parse_args()
    global SCALE
    SCALE = a.scale / EMU_PER_CM

    prs = Presentation(a.pptx)
    W = emu2px(prs.slide_width)
    H = emu2px(prs.slide_height)
    Path(a.outdir).mkdir(parents=True, exist_ok=True)

    if a.pages:
        want = set(int(x) for x in a.pages.split(",") if x.strip())
    else:
        want = None

    n = 0
    for i, s in enumerate(prs.slides, 1):
        if want and i not in want:
            continue
        p = render_slide(s, W, H, i, a.outdir)
        print("rendered:", p)
        n += 1
    print("done: %d 页 -> %s" % (n, a.outdir))


if __name__ == "__main__":
    main()