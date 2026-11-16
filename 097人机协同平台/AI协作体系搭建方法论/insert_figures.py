#!/usr/bin/env python3
"""insert_figures.py — build_std.py 生成的 docx 不支持图片，本脚本做后处理插图。

用法：python3 insert_figures.py <in.docx> <out.docx> "图1=figures/fig1_七步法总框架.png:15cm" ["图2=figures/fig2_群治理三节点.png:13cm" ...]

规则：定位段落文本以"【图N】"开头的占位段 → 在其前插入居中图片段 → 占位段改为居中图注（宋体10.5pt，去首行缩进）。
"""
import sys, re
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


def add_picture_paragraph(doc, anchor_para, img_path, width_cm):
    """在 anchor 段之前插入一个居中的图片段。"""
    new_p = anchor_para._p.makeelement(qn('w:p'), {})
    anchor_para._p.addprevious(new_p)
    from docx.text.paragraph import Paragraph
    para = Paragraph(new_p, anchor_para._parent)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run()
    run.add_picture(img_path, width=Cm(width_cm))
    return para


def restyle_caption(para):
    """占位段改为居中图注样式。"""
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pPr = para._p.get_or_add_pPr()
    # 去首行缩进
    ind = pPr.find(qn('w:ind'))
    if ind is not None:
        pPr.remove(ind)
    for run in para.runs:
        run.font.size = Pt(10.5)
        run.font.bold = True
        run.font.name = '宋体'
        rPr = run._r.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = rPr.makeelement(qn('w:rFonts'), {})
            rPr.append(rFonts)
        rFonts.set(qn('w:eastAsia'), '宋体')


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    src, dst = sys.argv[1], sys.argv[2]
    figures = []
    for spec in sys.argv[3:]:
        m = re.match(r'^(图\d+)=(.+):([0-9.]+)cm$', spec)
        if not m:
            print(f'规格无法解析: {spec}')
            sys.exit(1)
        figures.append((m.group(1), m.group(2), float(m.group(3))))

    doc = Document(src)
    placed = []
    for tag, img, width in figures:
        hit = False
        for para in list(doc.paragraphs):
            text = para.text.strip()
            if text.startswith(f'【{tag}】'):
                add_picture_paragraph(doc, para, img, width)
                restyle_caption(para)
                placed.append((tag, text))
                hit = True
                break
        if not hit:
            print(f'警告: 未找到占位段 【{tag}】')
    doc.save(dst)
    print(f'完成: {dst}')
    for tag, text in placed:
        print(f'  已插图: {tag} ← {text}')


if __name__ == '__main__':
    main()
