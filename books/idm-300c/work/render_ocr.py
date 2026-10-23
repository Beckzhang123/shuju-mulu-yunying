#!/usr/bin/env python3
"""渲染+OCR 流水线: 逐页 PyMuPDF 渲染 → Tesseract chi_sim OCR"""
import pymupdf, subprocess, os, time

PDF = '/workspace/011个人知识库/本体资料/智能化数据管理 知识体系指南 300C P506.pdf'
PAGES = '/workspace/books/idm-300c/work/pages'
TEXT = '/workspace/books/idm-300c/work/text'
TOTAL = 506
doc = pymupdf.open(PDF)
mat = pymupdf.Matrix(2.0, 2.0)
t0 = time.time()

for i in range(1, TOTAL + 1):
    png, txt = f'{PAGES}/p{i:03d}.png', f'{TEXT}/p{i:03d}.txt'
    if not os.path.exists(png):
        doc[i-1].get_pixmap(matrix=mat).save(png)
    if not os.path.exists(txt):
        subprocess.run(['tesseract', png, txt[:-4], '-l', 'chi_sim'],
                       capture_output=True, timeout=120)
    if i % 25 == 0:
        print(f'进度 {i}/{TOTAL} 用时{time.time()-t0:.0f}s', flush=True)
print(f'完成: {TOTAL}页 总用时{time.time()-t0:.0f}s')
