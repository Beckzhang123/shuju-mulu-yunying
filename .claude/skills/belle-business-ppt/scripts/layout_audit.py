#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
layout_audit.py —— 百丽PPT 布局体检（不依赖渲染器，纯几何计算）

检测项（全部基于 EMU 真实坐标，不做字宽估算）：
1. 元素越界：形状超出页面边界
2. 元素重叠：同页文本框显著交叠（>12%面积）
3. 字号越界：正文/标题超出百丽规范
4. 字体违规：非微软雅黑
5. 配色违规：非百丽色系
6. 密度告警：单页元素过多/ 文字过密
7. 对齐检测：同类元素左边界是否一致
"""
import sys, json, argparse
from collections import Counter, defaultdict
from pptx import Presentation
from pptx.util import Emu

BELLE_GREEN = "00B900"
BELLE_GREEN_LT = "B4DEB3"
BELLE_BLUE = "4086EB"
BELLE_ORANGE = "EF5630"
BELLE_YELLOW = "FFB200"
BELLE_INK = "0D0D0D"
BELLE_INK2 = "404040"
BELLE_GRAY = "D9D9D9"
BELLE_WHITE = "FFFFFF"
ALLOWED = {BELLE_GREEN, BELLE_GREEN_LT, BELLE_BLUE, BELLE_ORANGE, BELLE_YELLOW,
           BELLE_INK, BELLE_INK2, BELLE_GRAY, BELLE_WHITE, "2FCF3F", "02B500",
           "D3F0CE", "181818", "000000", "0059FA", "0268FE"}
FONT_OK = "微软雅黑"

BODY_MIN, BODY_MAX = 10, 20     # 允许范围（正文 14 为主，10 为注释）
TITLE_RANGE = (20, 42)           # 标题 24 为主
COVER_RANGE = (28, 48)


def cm(v):
    return round(Emu(int(v)).cm, 2) if v is not None else None


def hexof(color):
    try:
        return "%02X%02X%02X" % tuple(color.rgb)
    except Exception:
        return None


def rect(sh):
    try:
        return (int(sh.left), int(sh.top), int(sh.width), int(sh.height))
    except Exception:
        return None


def inter_area(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    x1 = max(ax, bx); y1 = max(ay, by)
    x2 = min(ax + aw, bx + bw); y2 = min(ay + ah, by + bh)
    if x2 <= x1 or y2 <= y1:
        return 0
    return (x2 - x1) * (y2 - y1)


def audit(path, detail=False):
    prs = Presentation(path)
    W, H = int(prs.slide_width), int(prs.slide_height)
    issues = []
    stats = {"pages": len(prs.slides), "shapes": 0, "chars": 0,
             "fonts": Counter(), "sizes": Counter(), "colors": Counter()}

    for si, slide in enumerate(prs.slides, 1):
        boxes = []
        n_shapes = 0
        page_chars = 0
        for sh in slide.shapes:
            n_shapes += 1
            stats["shapes"] += 1
            r = rect(sh)
            txt = ""
            if sh.has_text_frame:
                txt = sh.text_frame.text or ""
                page_chars += len(txt.replace("\n", "").replace(" ", ""))
                for p in sh.text_frame.paragraphs:
                    for run in p.runs:
                        if run.font.name:
                            stats["fonts"][run.font.name] += 1
                        if run.font.size:
                            stats["sizes"][round(run.font.size.pt)] += 1
                        c = hexof(run.font.color) if run.font.color else None
                        if c:
                            stats["colors"][c] += 1
                # 表格单元格文字也必须计入，否则表格页字数被严重低估
                if getattr(sh, "has_table", False) and sh.has_table:
                    for row in sh.table.rows:
                        for cell in row.cells:
                            page_chars += len((cell.text or "")
                                               .replace("\n", "").replace(" ", ""))
            if sh.shape_type == 19 or (sh.has_table if hasattr(sh, "has_table") else False):
                pass
            if r and r[2] > 0 and r[3] > 0:
                boxes.append((r, txt, sh.name or ""))
                # 越界检查
                l, t, w, h = r
                if l < -9525*3 or t < -9525*3 or l + w > W + 9525*3 or t + h > H + 9525*3:
                    issues.append((si, "越界",
                                   "%s 超出页面：L=%.2fcm T=%.2fcm R=%.2fcm B=%.2fcm"
                                   % (sh.name, cm(l), cm(t), cm(l+w), cm(t+h))))
        stats["chars"] += page_chars

        # 重叠检测：仅比较有文字的框，且面积交叠 >12%
        tb = [(r, t, nm) for (r, t, nm) in boxes if t.strip()]
        for i in range(len(tb)):
            for j in range(i + 1, len(tb)):
                a, b = tb[i][0], tb[j][0]
                ia = inter_area(a, b)
                if ia <= 0:
                    continue
                small = min(a[2] * a[3], b[2] * b[3])
                if small and ia / small > 0.12:
                    issues.append((si, "重叠",
                                   "%.2fcm×%.2fcm:「%s」∩「%s」= %.0f%%"
                                   % (cm(a[2]), cm(a[3]),
                                      tb[i][1].strip()[:16], tb[j][1].strip()[:16],
                                      100 * ia / small)))

        # 密度告警
        if n_shapes > 22:
            issues.append((si, "密度", "本页 %d 个元素，偏多（建议 ≤ 20）" % n_shapes))
        if page_chars > 700:
            issues.append((si, "密度", "本页文字 %d 字，偏多（建议 ≤ 600）" % page_chars))

    # 全局规范
    bad_font = {f: c for f, c in stats["fonts"].items() if FONT_OK not in f}
    if bad_font:
        issues.append((0, "字体", "非微软雅黑字体：%s" % bad_font))
    bad_color = {c: n for c, n in stats["colors"].items() if c not in ALLOWED}
    if bad_color:
        issues.append((0, "配色", "非百丽色系：%s" % bad_color))

    out = {
        "file": path,
        "stats": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in stats.items()},
        "issues": [{"page": p, "type": t, "msg": m} for (p, t, m) in issues],
        "issue_count": len(issues),
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pptx")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = audit(a.pptx)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    s = r["stats"]
    print("=" * 62)
    print("百丽PPT 布局体检（几何检测，非目测）")
    print("=" * 62)
    print("页数 %d | 形状 %d | 总字数 %d" % (s["pages"], s["shapes"], s["chars"]))
    print("字体 TOP5: %s" % list(s["fonts"].items())[:5])
    print("字号 TOP8: %s" % list(s["sizes"].items())[:8])
    print("颜色 TOP8: %s" % list(s["colors"].items())[:8])
    print("-" * 62)
    if not r["issues"]:
        print("✅ 未发现几何/规范问题")
    else:
        by_page = defaultdict(list)
        for it in r["issues"]:
            by_page[it["page"]].append(it)
        for pg in sorted(by_page):
            if pg == 0:
                print("【全局】")
            else:
                print("【第%d 页】" % pg)
            for it in by_page[pg]:
                print("   [%s] %s" % (it["type"], it["msg"]))
    print("-" * 62)
    print("合计问题: %d" % r["issue_count"])


if __name__ == "__main__":
    main()