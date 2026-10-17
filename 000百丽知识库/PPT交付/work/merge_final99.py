#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""合并 10 批 build 脚本页面段为 99 页终稿（共享 helpers+prs 依次 exec）"""
import shutil, math
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

SRC = "/workspace/000百丽知识库/2026年PPT基础模版.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/C1-final99.pptx"
BATCHES = ["build_batch1_v3.py"] + [f"build_batch{i}.py" for i in range(2, 11)]

hdr = open(BATCHES[1], encoding='utf-8').read()
HELPERS = hdr.split("shutil.copy(SRC, OUT)")[0]
shutil.copy(SRC, OUT)
prs = Presentation(OUT)
lst = prs.slides._sldIdLst
for s in list(lst):
    prs.part.drop_rel(s.get(qn('r:id'))); lst.remove(s)
G = {}
exec(HELPERS, G)
G.update(dict(prs=prs, SRC=SRC, OUT=OUT, shutil=shutil, math=math, Pt=Pt, RGBColor=RGBColor,
              MSO_SHAPE=MSO_SHAPE, PP_ALIGN=PP_ALIGN, MSO_ANCHOR=MSO_ANCHOR, qn=qn,
              etree=etree, Presentation=Presentation))
for bf in BATCHES:
    src = open(bf, encoding='utf-8').read()
    seg = src[src.index("# ============ P"):src.index("# ===== 明亮纪律")]
    exec(seg, G)
    print(bf, "->", len(prs.slides._sldIdLst))
for slide in prs.slides:
    for _st in slide._element.findall(f'.//{{{slide._element.nsmap["p"]}}}style'):
        _st.getparent().remove(_st)
prs.save(OUT)
print("final:", OUT, len(prs.slides._sldIdLst), "slides")
