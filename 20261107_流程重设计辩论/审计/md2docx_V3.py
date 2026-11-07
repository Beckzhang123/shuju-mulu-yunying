# -*- coding: utf-8 -*-
"""md -> docx builder for 设计报告 V3.0 (constrained subset: #/##/###, tables, bullets, **bold**)."""
import re, sys
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

SRC = '20261107_流程重设计辩论/产物/设计报告_南山新流程_V3.0.md'
DST = '20261107_流程重设计辩论/产物/设计报告_南山新流程_V3.0.docx'

def set_cjk(style, name='等线'):
    style.font.name = 'Calibri'
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = rpr.makeelement(qn('w:rFonts'), {}); rpr.append(rfonts)
    rfonts.set(qn('w:eastAsia'), name)

def add_runs(par, text):
    for i, seg in enumerate(re.split(r'\*\*(.+?)\*\*', text)):
        if not seg:
            continue
        run = par.add_run(seg)
        if i % 2 == 1:
            run.bold = True

def main():
    lines = open(SRC, encoding='utf-8').read().splitlines()
    doc = Document()
    for s in ('Normal', 'Title', 'Heading 1', 'Heading 2', 'Heading 3'):
        try: set_cjk(doc.styles[s])
        except KeyError: pass
    doc.styles['Normal'].font.size = Pt(10.5)
    i, first_h1 = 0, True
    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip() == '---':
            i += 1; continue
        if ln.startswith('# '):
            doc.add_paragraph(ln[2:].strip(), style='Title')
        elif ln.startswith('## '):
            doc.add_heading(ln[3:].strip(), level=1)
        elif ln.startswith('### '):
            doc.add_heading(ln[4:].strip(), level=2)
        elif ln.startswith('|'):
            block = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells):
                    block.append(cells)
                i += 1
            t = doc.add_table(rows=len(block), cols=len(block[0]))
            t.style = 'Light Grid Accent 1'
            for r, row in enumerate(block):
                for c, cell in enumerate(row[:len(t.columns)]):
                    p = t.cell(r, c).paragraphs[0]
                    add_runs(p, cell)
                    if r == 0:
                        for run in p.runs: run.bold = True
            doc.add_paragraph()
            continue
        elif ln.lstrip().startswith('- '):
            p = doc.add_paragraph(style='List Bullet')
            add_runs(p, ln.lstrip()[2:])
        elif re.match(r'^\d+\. ', ln):
            p = doc.add_paragraph(style='List Number')
            add_runs(p, re.sub(r'^\d+\. ', '', ln))
        else:
            p = doc.add_paragraph()
            add_runs(p, ln)
        i += 1
    doc.save(DST)
    print('saved', DST)

if __name__ == '__main__':
    main()
