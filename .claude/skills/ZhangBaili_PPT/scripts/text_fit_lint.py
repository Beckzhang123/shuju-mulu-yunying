#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""text_fit_lint —— 文字边界预检（v2.3.2 硬规则的工具化）

规则（源自交付翻车教训）：
  单行估宽 = Σ(CJK 1.0×字号 + ASCII 0.55×字号)
  可用宽 = 框宽 - 左右边距(6pt)
  估宽 > 可用宽 × 1.02 → 报 OVERFLOW（必须先改布局/拆行/缩文案，禁止只缩字号硬塞）
  同时检测同层级文本框几何重叠（>2pt 交叠即报）

用法：python3 text_fit_lint.py <pptx> [--slide 1]
退出码：0=干净 2=存在问题
"""
import sys, json
from pptx import Presentation
from pptx.util import Pt

def est_width(text, size_pt):
    return sum(size_pt * (0.55 if ord(c) < 0x2E80 else 1.0) for c in text)

def main():
    path = sys.argv[1]
    slide_no = 1
    if '--slide' in sys.argv:
        slide_no = int(sys.argv[sys.argv.index('--slide') + 1])
    prs = Presentation(path)
    slide = list(prs.slides)[slide_no - 1]
    problems = []
    from pptx.oxml.ns import qn
    for sh in slide.shapes:
        if not sh.has_text_frame or sh.width is None:
            continue
        w_pt = sh.width / 12700.0
        h_pt = (sh.height or 0) / 12700.0
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if not r.text.strip() or r.font.size is None:
                    continue
                sz = r.font.size.pt
                ew = est_width(r.text, sz)
                avail = w_pt - 6
                if ew > avail * 1.02:
                    lines_needed = ew / avail
                    lines_fit = max(1, int(h_pt / (sz * 1.25))) if h_pt else 1
                    sev = "OVERFLOW" if lines_needed > lines_fit else "WRAP"
                    problems.append(f"{sev} {sh.name}: {r.text[:18]!r} 需{lines_needed:.1f}行/容{lines_fit}行 ({sz}pt, 框{w_pt:.0f}×{h_pt:.0f})")
    # 文本框重叠
    tb = [(s.name, s.left / 12700.0, s.top / 12700.0, s.width / 12700.0, s.height / 12700.0)
          for s in slide.shapes if s.has_text_frame and s.left is not None and s.text_frame.text.strip()]
    for i in range(len(tb)):
        for j in range(i + 1, len(tb)):
            a, b = tb[i], tb[j]
            ox = min(a[1]+a[3], b[1]+b[3]) - max(a[1], b[1])
            oy = min(a[2]+a[4], b[2]+b[4]) - max(a[2], b[2])
            if ox > 2 and oy > 2:
                # 豁免：完全包含关系（父容器承载子元素，设计内布局）
                contains_ab = (a[1] <= b[1]+1 and a[2] <= b[2]+1 and a[1]+a[3] >= b[1]+b[3]-1 and a[2]+a[4] >= b[2]+b[4]-1)
                contains_ba = (b[1] <= a[1]+1 and b[2] <= a[2]+1 and b[1]+b[3] >= a[1]+a[3]-1 and b[2]+b[4] >= a[2]+a[4]-1)
                if contains_ab or contains_ba:
                    continue
                problems.append(f"OVERLAP {a[0]} × {b[0]}: 交叠{ox:.0f}×{oy:.0f}pt")
    real_fail = [p for p in problems if p.startswith(("OVERFLOW", "OVERLAP"))]
    if real_fail:
        print(f"[LINT FAIL] {len(real_fail)} 个阻断问题")
        for p_ in real_fail:
            print(" ", p_)
        sys.exit(2)
    if problems:
        print(f"[LINT PASS] {len(problems)} 个换行提示（两行内装下，可接受）")
        for p_ in problems:
            print(" ", p_)
    else:
        print("[LINT PASS] 文字边界与文本框几何全部干净")

if __name__ == "__main__":
    main()
