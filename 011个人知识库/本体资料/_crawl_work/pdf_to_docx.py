#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PDF → 规范 Word（pdfplumber 提取 + python-docx 构建，图片全嵌入）
用法: python3 pdf_to_docx.py <pdf> <docx_out> <meta_json>"""
import io, json, sys, time
import pdfplumber
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from PIL import Image
import fitz  # pymupdf 提图更稳，若无则回退 pdfplumber

def set_cjk(doc):
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    rPr = st.element.get_or_add_rPr()
    rf = rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = rPr.makeelement(qn("w:rFonts"), {}); rPr.append(rf)
    rf.set(qn("w:eastAsia"), "微软雅黑")

def main():
    pdf_path, docx_out, meta_path = sys.argv[1], sys.argv[2], sys.argv[3]
    meta = json.load(open(meta_path, encoding="utf-8"))
    doc = Document()
    set_cjk(doc)
    # 封面元信息
    doc.add_heading(f"{meta['name']}（PDF 标准文档 Word 转档）", 0)
    t = doc.add_table(rows=0, cols=2)
    t.style = "Light Grid Accent 1"
    for k, v in [("原文标题", meta["title"]), ("来源 URL", meta["url"]),
                 ("页面类型", "PDF 标准文档"), ("所属分类", meta["cat"]),
                 ("说明", meta["note"]), ("抓取时间", time.strftime("%Y-%m-%d %H:%M")),
                 ("转换方式", "pdfplumber/pymupdf 全文+图片提取 → python-docx 构建")]:
        row = t.add_row().cells
        row[0].text = k; row[1].text = str(v)
    doc.add_heading("正文（全文照录，按页标记）", 1)
    img_count = 0
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            p = doc.add_paragraph()
            r = p.add_run(f"——— 原文第 {i+1} 页 ———")
            r.bold = True
            txt = page.extract_text() or ""
            for line in txt.split("\n"):
                line = line.strip()
                if line:
                    doc.add_paragraph(line)
            # 图片提取（pymupdf 优先）
            try:
                pdoc = fitz.open(pdf_path)
                pg = pdoc[i]
                for xref, *_ in pg.get_images(full=True):
                    try:
                        pix = fitz.Pixmap(pdoc, xref)
                        if pix.n > 4:
                            pix = fitz.Pixmap(fitz.csRGB, pix)
                        data = pix.tobytes("png")
                        if len(data) < 800:
                            continue
                        im = Image.open(io.BytesIO(data))
                        if im.width < 60 or im.height < 60:
                            continue
                        img_count += 1
                        doc.add_picture(io.BytesIO(data), width=Inches(5.8))
                        cap = doc.add_paragraph(f"图（第{i+1}页提取）")
                        cap.runs[0].italic = True
                    except Exception:
                        continue
            except ImportError:
                for im_obj in page.images:
                    try:
                        data = im_obj["stream"].get_data()
                        im = Image.open(io.BytesIO(data))
                        if im.width < 60 or im.height < 60:
                            continue
                        img_count += 1
                        buf = io.BytesIO()
                        im.convert("RGB").save(buf, "PNG")
                        doc.add_picture(buf, width=Inches(5.8))
                    except Exception:
                        continue
    doc.save(docx_out)
    print(f"OK {docx_out} 图片{img_count}张")

if __name__ == "__main__":
    main()
