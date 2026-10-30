#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
规范化研究报告 Word 构建脚本（可复跑）
用法: python3 build_docx.py <input.md> <output.docx> [--title 标题] [--subtitle 副标题] [--dept 部门] [--author 作者] [--date 日期] [--version V2.0]
功能: 封面 + 文档信息/版本记录/审阅记录前置表 + TOC域(打开自动更新) + 多级编号正文 + 页眉页脚(第X页共N页)
"""
import sys, re, argparse
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def set_font(run, name_ea='宋体', name_ascii='Times New Roman', size=None, bold=None, color=None):
    run.font.name = name_ascii
    r = run._element.rPr.rFonts
    r.set(qn('w:eastAsia'), name_ea)
    if size: run.font.size = Pt(size)
    if bold is not None: run.font.bold = bold
    if color: run.font.color.rgb = RGBColor(*color)

def add_field(paragraph, instr, placeholder=''):
    """插入 Word 域 (PAGE/NUMPAGES/TOC)"""
    r1 = paragraph.add_run(); fc = OxmlElement('w:fldChar'); fc.set(qn('w:fldCharType'), 'begin'); r1._element.append(fc)
    r2 = paragraph.add_run(); it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = instr; r2._element.append(it)
    r3 = paragraph.add_run(); fc2 = OxmlElement('w:fldChar'); fc2.set(qn('w:fldCharType'), 'separate'); r3._element.append(fc2)
    if placeholder:
        r4 = paragraph.add_run(placeholder)
    r5 = paragraph.add_run(); fc3 = OxmlElement('w:fldChar'); fc3.set(qn('w:fldCharType'), 'end'); r5._element.append(fc3)

def shade_cell(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd'); shd.set(qn('w:val'), 'clear'); shd.set(qn('w:fill'), hexcolor)
    tcPr.append(shd)

def style_setup(doc, title):
    """正文与标题样式"""
    st = doc.styles['Normal']
    st.font.name = 'Times New Roman'; st._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    st.font.size = Pt(12)  # 小四
    st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    st.paragraph_format.space_after = Pt(4)
    for name, size, before, after in [('Heading 1', 16, 14, 8), ('Heading 2', 14, 10, 6), ('Heading 3', 12.5, 8, 4)]:
        h = doc.styles[name]
        h.font.name = 'Arial'; h._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0)
        h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(after)
        h.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    # 页眉：文档标题；页脚：第 X 页 共 N 页
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.6); sec.top_margin, sec.bottom_margin = Cm(2.8), Cm(2.5)
    hp = sec.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(hp.add_run(title), '微软雅黑', 'Arial', 9, color=(89, 89, 89))
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(fp.add_run('第 '), '宋体', 'Times New Roman', 9, color=(89, 89, 89))
    add_field(fp, ' PAGE ')
    set_font(fp.add_run(' 页, 共 '), '宋体', 'Times New Roman', 9, color=(89, 89, 89))
    add_field(fp, ' NUMPAGES ')
    set_font(fp.add_run(' 页'), '宋体', 'Times New Roman', 9, color=(89, 89, 89))
    for r in fp.runs:
        r.font.size = Pt(9); r.font.color.rgb = RGBColor(89, 89, 89)

def cover(doc, meta):
    for _ in range(5): doc.add_paragraph()
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p.add_run(meta['title']), '微软雅黑', 'Arial', 26, bold=True)
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_font(p2.add_run(meta['subtitle']), '微软雅黑', 'Arial', 15, bold=False, color=(64, 64, 64))
    for _ in range(6): doc.add_paragraph()
    for line in [f"编制部门：{meta['dept']}", f"编 制 人：{meta['author']}", f"版    本：{meta['version']}", f"编制日期：{meta['date']}"]:
        p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_font(p.add_run(line), '宋体', 'Times New Roman', 14)
    doc.add_page_break()

def front_matter(doc, meta, version_rows, review_rows):
    h = doc.add_paragraph(); set_font(h.add_run('文档控制'), '微软雅黑', 'Arial', 16, bold=True); h.style = doc.styles['Heading 1']
    info = doc.add_table(rows=5, cols=2); info.style = 'Table Grid'; info.alignment = WD_TABLE_ALIGNMENT.CENTER
    rows = [('文档标题', meta['title'] + '——' + meta['subtitle']), ('文档编号', meta.get('docno', 'TDS-RES-2026-001')),
            ('文档类型', '研究过程文档（深度研究报告）'), ('密级', '内部公开'), ('适用范围', '数据中台部 · 数据治理组及目录建设相关方')]
    for i, (k, v) in enumerate(rows):
        set_font(info.rows[i].cells[0].paragraphs[0].add_run(k), '微软雅黑', 'Arial', 10.5, bold=True)
        set_font(info.rows[i].cells[1].paragraphs[0].add_run(v), '宋体', 'Times New Roman', 10.5)
        shade_cell(info.rows[i].cells[0], 'E8F0E8'); info.rows[i].cells[0].width = Cm(3.2); info.rows[i].cells[1].width = Cm(12.8)
    doc.add_paragraph()
    p = doc.add_paragraph(); set_font(p.add_run('版本记录'), '微软雅黑', 'Arial', 12, bold=True)
    vt = doc.add_table(rows=len(version_rows) + 1, cols=5); vt.style = 'Table Grid'
    for j, htxt in enumerate(['版本', '日期', '修订内容', '修订人', '备注']):
        set_font(vt.rows[0].cells[j].paragraphs[0].add_run(htxt), '微软雅黑', 'Arial', 10, bold=True); shade_cell(vt.rows[0].cells[j], 'E8F0E8')
    for i, row in enumerate(version_rows, 1):
        for j, v in enumerate(row):
            set_font(vt.rows[i].cells[j].paragraphs[0].add_run(v), '宋体', 'Times New Roman', 10)
    doc.add_paragraph()
    p = doc.add_paragraph(); set_font(p.add_run('审阅记录（多Agent协作研究与质量把关过程）'), '微软雅黑', 'Arial', 12, bold=True)
    rt = doc.add_table(rows=len(review_rows) + 1, cols=4); rt.style = 'Table Grid'
    for j, htxt in enumerate(['环节', '执行者', '职责', '结论']):
        set_font(rt.rows[0].cells[j].paragraphs[0].add_run(htxt), '微软雅黑', 'Arial', 10, bold=True); shade_cell(rt.rows[0].cells[j], 'E8F0E8')
    for i, row in enumerate(review_rows, 1):
        for j, v in enumerate(row):
            set_font(rt.rows[i].cells[j].paragraphs[0].add_run(v), '宋体', 'Times New Roman', 10)
    doc.add_page_break()

def toc(doc):
    h = doc.add_paragraph(); h.style = doc.styles['Heading 1']
    set_font(h.add_run('目  录'), '微软雅黑', 'Arial', 16, bold=True)
    p = doc.add_paragraph()
    add_field(p, ' TOC \\o "1-3" \\h \\z \\u ', '（目录域：请在 Word/WPS 中按 Ctrl+A → F9 或打开文档时确认更新）')
    # 打开文档时自动更新域
    settings = doc.settings.element
    uf = settings.find(qn('w:updateFields'))
    if uf is None:
        uf = OxmlElement('w:updateFields'); uf.set(qn('w:val'), 'true'); settings.append(uf)
    doc.add_page_break()

INLINE = re.compile(r'(\*\*.+?\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))')
def add_inline(par, text, base_ea='宋体', base_size=12, bold_all=False):
    for seg in INLINE.split(text):
        if not seg: continue
        if seg.startswith('**') and seg.endswith('**'):
            set_font(par.add_run(seg[2:-2]), base_ea, 'Times New Roman', base_size, bold=True)
        elif seg.startswith('`') and seg.endswith('`'):
            r = par.add_run(seg[1:-1]); set_font(r, base_ea, 'Consolas', base_size - 0.5)
        elif seg.startswith('[') and '](' in seg:
            label = seg[1:seg.index(']')]
            set_font(par.add_run(label), base_ea, 'Times New Roman', base_size, bold=bold_all)
        else:
            set_font(par.add_run(seg), base_ea, 'Times New Roman', base_size, bold=bold_all)

def add_md_table(doc, lines):
    rows = [[c.strip() for c in re.findall(r'([^|]+)\|', '|' + ln.strip().strip('|') + '|')] for ln in lines]
    # 去掉分隔行
    rows = [r for r in rows if not all(re.fullmatch(r':?-{2,}:?', c) for c in r)]
    if not rows: return
    ncol = max(len(r) for r in rows)
    t = doc.add_table(rows=len(rows), cols=ncol); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, r in enumerate(rows):
        for j in range(ncol):
            cell = t.rows[i].cells[j]
            txt = r[j] if j < len(r) else ''
            add_inline(cell.paragraphs[0], txt, base_size=9.5, bold_all=(i == 0))
            if i == 0: shade_cell(cell, 'E8F0E8')
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

def body_from_md(doc, md_path):
    lines = open(md_path, encoding='utf-8').read().splitlines()
    i, in_code, code_buf, table_buf = 0, False, [], []
    def flush_table():
        nonlocal table_buf
        if table_buf: add_md_table(doc, table_buf); table_buf = []
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith('```'):
            flush_table()
            if in_code:
                for cl in code_buf:
                    p = doc.add_paragraph(); p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                    set_font(p.add_run(cl if cl else ' '), '宋体', 'Consolas', 9)
                code_buf = []
            in_code = not in_code; i += 1; continue
        if in_code: code_buf.append(ln); i += 1; continue
        if ln.strip().startswith('|'):
            table_buf.append(ln); i += 1; continue
        flush_table()
        s = ln.strip()
        if not s: i += 1; continue
        m = re.match(r'^(#{1,4})\s+(.*)', s)
        if m:
            lvl = min(len(m.group(1)), 3)
            p = doc.add_paragraph(); p.style = doc.styles[f'Heading {lvl}']
            add_inline(p, m.group(2), base_ea='微软雅黑', base_size={1: 16, 2: 14, 3: 12.5}[lvl], bold_all=True)
            for r in p.runs: r.font.color.rgb = RGBColor(0, 0, 0); r.font.name = 'Arial'; r._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑'); r.font.bold = True; r.font.size = Pt({1: 16, 2: 14, 3: 12.5}[lvl])
        elif s.startswith('>'):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.75)
            add_inline(p, s.lstrip('> ').strip(), base_size=11)
            pPr = p._p.get_or_add_pPr(); pbdr = OxmlElement('w:pBdr'); left = OxmlElement('w:left')
            left.set(qn('w:val'), 'single'); left.set(qn('w:sz'), '18'); left.set(qn('w:color'), '5B8C5A'); left.set(qn('w:space'), '8')
            pbdr.append(left); pPr.append(pbdr)
        elif re.match(r'^[-*]\s+', s):
            p = doc.add_paragraph(style='List Bullet'); add_inline(p, re.sub(r'^[-*]\s+', '', s))
        elif re.match(r'^\d+[.、]\s+', s):
            p = doc.add_paragraph(style='List Number'); add_inline(p, re.sub(r'^\d+[.、]\s+', '', s))
        elif s.startswith('---'):
            pass  # md 分隔线跳过（Word 用分页与标题分节）
        else:
            p = doc.add_paragraph(); add_inline(p, s)
            if s.startswith('#'): pass
        i += 1
    flush_table()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('input'); ap.add_argument('output')
    ap.add_argument('--title', default='可信数据空间深度研究报告'); ap.add_argument('--subtitle', default='基于TRIZ的全景解构与AI数据资产目录建设借鉴')
    ap.add_argument('--dept', default='数据中台部 · 数据治理组'); ap.add_argument('--author', default='张北海')
    ap.add_argument('--date', default='2026年10月'); ap.add_argument('--version', default='V2.0'); ap.add_argument('--docno', default='TDS-RES-2026-001')
    a = ap.parse_args()
    meta = dict(title=a.title, subtitle=a.subtitle, dept=a.dept, author=a.author, date=a.date, version=a.version, docno=a.docno)
    doc = Document()
    style_setup(doc, meta['title'])
    cover(doc, meta)
    version_rows = [
        ('V1.0', '2026-10-26', '初稿：目录内6份资料研读+外部调研+TRIZ三工具分析，十问框架成稿', '张北海（Claude协作）', 'md/docx已交付'),
        ('V2.0', '2026-10-26', '多Agent深化：事实核查（纠错8项）、TRIZ矩阵/功能模型/九宫格补强、字段级差距分析、魔鬼代言人批判（P0×5/P1×7/P2×6处置）', '张北海（多Agent协作）', '结构性修订'),
        ('V2.1', '2026-10-26', '独立质量终审处置：3项P1（矩阵统计/吻合表述/标注失守）+8项P2全部修复，终审结论有条件通过并回填附录D', '张北海（质量Agent协作）', '本版·放行版'),
    ]
    review_rows = [
        ('资料研读', '研读Agent×3', '6份目录资料全文研读（含图片版PDF全文OCR），结构化摘要与交叉比对', '完成，口径差异已标注'),
        ('外部调研', '调研Agent×1', '20项权威来源检索与官方原文核验（国家数据局/TC609/信通院/IDSA等）', '完成，关键数字双源以上'),
        ('事实核查', '核查Agent（独立）', '对V1全部引用逐条回源验证+外部承重事实抽验', '缺陷清单已回灌修订'),
        ('TRIZ深化', 'TRIZ专家Agent', '技术矛盾矩阵查证、功能模型、九宫格、分离映射严格性检验', '两处映射表述已修正'),
        ('启示深化', '咨询专家Agent', '评价规范字段级对照、百丽术语核对、三阶段路线图', '已集成第八、九章'),
        ('魔鬼代言人', '批判Agent（独立）', '十问覆盖度、逻辑漏洞、平衡性、受众适配、TRIZ严谨性七维批判', 'P0/P1清单已全部处置'),
        ('质量把关', '质量Agent（独立终审）', 'V2全稿独立评审：十问覆盖度/事实标注纪律/逻辑严谨性/TRIZ使用质量/结构适配五维评分与放行判定', '有条件通过（7.9/10），P1×3+P2×8已全部处置，放行V2.1'),
    ]
    front_matter(doc, meta, version_rows, review_rows)
    toc(doc)
    body_from_md(doc, a.input)
    doc.save(a.output)
    print(f'OK: {a.output}')

if __name__ == '__main__':
    main()
