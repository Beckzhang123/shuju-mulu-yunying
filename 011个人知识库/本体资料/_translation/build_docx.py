#!/usr/bin/env python3
"""统一翻译稿构建器：.zh.md → 规范 Word 文档
用法:
  python3 build_docx.py in.zh.md out.docx --title "中文译名" --orig "原文件名" [--source "来源"]
特性: 封面、术语表节、标题样式、宋体/黑体、代码块等宽、页面对照标记、Markdown 表格转 Word 表格
"""
import sys, os, re, datetime
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn

def style_run(run, size=10.5, bold=False, latin='Times New Roman', ea='宋体', color=None, mono=False):
    if mono:
        latin = 'Consolas'
    run.font.name = latin
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = rpr.makeelement(qn('w:rFonts'), {})
        rpr.append(rf)
    rf.set(qn('w:eastAsia'), ea)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_inline(p, text, size=10.5, base_bold=False):
    parts = re.split(r'(\*\*.+?\*\*|`[^`]+`)', text)
    for part in parts:
        if not part:
            continue
        if part.startswith('**') and part.endswith('**') and len(part) > 4:
            r = p.add_run(part[2:-2]); style_run(r, size=size, bold=True)
        elif part.startswith('`') and part.endswith('`') and len(part) > 2:
            r = p.add_run(part[1:-1]); style_run(r, size=size-1, mono=True)
        else:
            r = p.add_run(part); style_run(r, size=size, bold=base_bold)

def add_heading(doc, text, level):
    sizes = {1: 16, 2: 14, 3: 12, 4: 11}
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level <= 2 else 6)
    p.paragraph_format.space_after = Pt(6)
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    style_run(r, size=sizes.get(level, 11), bold=True, latin='Arial', ea='黑体')
    if level <= 2:
        p.style = doc.styles[f'Heading {level}']
        for run in p.runs:
            style_run(run, size=sizes.get(level, 11), bold=True, latin='Arial', ea='黑体')
    return p

PAGE_MARK = re.compile(r'^=*\s*\[原文第\s*(\d+)\s*页\]\s*=*$')

def parse_table_block(lines):
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        if all(re.fullmatch(r':?-{2,}:?', c) for c in cells if c != ''):
            continue  # 分隔行
        rows.append(cells)
    return rows

def add_table(doc, rows):
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol)
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, r in enumerate(rows):
        for j in range(ncol):
            cell = t.cell(i, j)
            cell.paragraphs[0].text = ''
            txt = r[j] if j < len(r) else ''
            add_inline(cell.paragraphs[0], txt, size=9, base_bold=(i == 0))

def build(md_path, out_path, title, orig, source=''):
    here = os.path.dirname(os.path.abspath(__file__))
    user = os.environ.get('JAVIS_LOGIN_USERNAME', 'AI 翻译（Claude）')
    lines = open(md_path, encoding='utf-8').read().splitlines()

    doc = Document()
    for sec in doc.sections:
        sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
        sec.top_margin = sec.bottom_margin = Cm(2.5)
        sec.left_margin = sec.right_margin = Cm(2.8)

    # ===== 封面 =====
    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title); style_run(r, size=26, bold=True, latin='Arial', ea='黑体')
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f'原文：{orig}'); style_run(r, size=14, ea='楷体')
    if source:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(f'来源：{source}'); style_run(r, size=12, ea='楷体')
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f'中文全译本 ｜ {datetime.date.today().strftime("%Y-%m-%d")}'); style_run(r, size=12, ea='楷体')
    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f'翻译整理：{user}（AI 辅助翻译）'); style_run(r, size=11)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run('本译本由 AI 辅助生成，仅供学习参考，规范性内容以官方原文为准。'); style_run(r, size=9, color=(128, 128, 128))
    doc.add_page_break()

    # ===== 术语表节 =====
    nt = os.path.join(os.path.dirname(md_path), 'new_terms.md')
    add_heading(doc, '本篇术语表（新增/关键术语）', 1)
    p = doc.add_paragraph()
    r = p.add_run('以下为译文采用的关键术语定译（全部术语见库级《术语表.md》）：'); style_run(r, size=10)
    gloss_rows = [['英文', '中文定译']]
    gpath = os.path.join(here, '术语表.md')
    core = {'ontology': '本体', 'class': '类', 'axiom': '公理', 'entity': '实体',
            'continuant': '连续体', 'occurrent': '发生体', 'process': '过程',
            'knowledge base': '知识库', 'semantics': '语义', 'vocabulary': '词汇表'}
    gloss_rows += [[k, v] for k, v in core.items()]
    if os.path.exists(nt):
        for ln in open(nt, encoding='utf-8'):
            m = re.match(r'^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|', ln)
            if m and m.group(1).strip() not in ('英文', '---'):
                gloss_rows.append([m.group(1).strip(), m.group(2).strip()])
    add_table(doc, gloss_rows)
    doc.add_page_break()

    # ===== 正文 =====
    add_heading(doc, title, 1)
    i, in_code, code_buf, table_buf = 0, False, [], []
    def flush_table():
        nonlocal table_buf
        if table_buf:
            add_table(doc, parse_table_block(table_buf))
            table_buf = []
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('```'):
            flush_table()
            if not in_code:
                in_code = True
            else:
                in_code = False
                for cl in code_buf:
                    p = doc.add_paragraph()
                    p.paragraph_format.space_after = Pt(0)
                    r = p.add_run(cl if cl else ' ')
                    style_run(r, size=9, mono=True)
                code_buf = []
            i += 1; continue
        if in_code:
            code_buf.append(ln); i += 1; continue
        if ln.strip().startswith('|'):
            table_buf.append(ln); i += 1; continue
        flush_table()
        m = PAGE_MARK.match(ln.strip())
        if m:
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(f'——— 原文第 {m.group(1)} 页 ———')
            style_run(r, size=8.5, color=(150, 150, 150))
            i += 1; continue
        if ln.startswith('####'):
            add_heading(doc, ln.lstrip('#').strip(), 4)
        elif ln.startswith('###'):
            add_heading(doc, ln.lstrip('#').strip(), 3)
        elif ln.startswith('##'):
            add_heading(doc, ln.lstrip('#').strip(), 2)
        elif ln.startswith('#'):
            add_heading(doc, ln.lstrip('#').strip(), 1)
        elif ln.startswith('> '):
            p = doc.add_paragraph()
            add_inline(p, ln[2:].strip(), size=9.5)
            for run in p.runs:
                run.font.color.rgb = RGBColor(90, 90, 90)
        elif re.match(r'^\s*[-*] ', ln):
            p = doc.add_paragraph(style='List Bullet')
            add_inline(p, re.sub(r'^\s*[-*] ', '', ln))
        elif re.match(r'^\s*\d+\. ', ln):
            p = doc.add_paragraph(style='List Number')
            add_inline(p, re.sub(r'^\s*\d+\. ', '', ln))
        elif ln.strip() == '':
            pass
        else:
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Pt(21)
            add_inline(p, ln.strip())
        i += 1
    flush_table()
    doc.save(out_path)
    print(f'OK built: {out_path}')

if __name__ == '__main__':
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(1)
    md, out = sys.argv[1], sys.argv[2]
    title = orig = source = ''
    args = sys.argv[3:]
    for k, v in zip(args, args[1:]):
        if k == '--title': title = v
        elif k == '--orig': orig = v
        elif k == '--source': source = v
    build(md, out, title or os.path.basename(md), orig or md, source)
