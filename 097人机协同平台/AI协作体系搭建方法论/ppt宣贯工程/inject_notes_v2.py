#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""inject_notes_v2.py —— V2.0 备注列注入（分进程回读对账，G5配方）
备注 = 【口径与出处】note 字段 + 【口播提示】notes 字段（speech_note）；
closure 已上页面结论条，不重复注入。生成与回读分进程执行。
"""
import json, shutil, subprocess, sys
from pathlib import Path
from pptx import Presentation

BASE = Path("/workspace/097人机协同平台/AI协作体系搭建方法论/ppt宣贯工程")
PPTX = BASE / "七步法方法论宣贯_V2.0.pptx"
TL = json.loads((BASE / "text_layout_v2.json").read_text(encoding="utf-8"))
ORDER = TL["physical_order"]

CLEAN = [("，无演讲稿块", ""), ("无演讲稿块——", "")]

def compose(p):
    parts = []
    if p.get("note"):
        parts.append("【口径与出处】\n" + p["note"])
    if p.get("notes"):
        parts.append("【口播提示】\n" + p["notes"])
    out = "\n\n".join(parts)
    for a, b in CLEAN:
        out = out.replace(a, b)
    return out

NOTES = {p["no"]: compose(p) for p in TL["pages"]}

prs = Presentation(str(PPTX))
assert len(prs.slides) == len(ORDER) == 25, "slide count != 25"
injected = 0
for slide, no in zip(prs.slides, ORDER):
    txt = NOTES.get(no, "")
    if not txt.strip():
        continue
    slide.notes_slide.notes_text_frame.text = txt
    injected += 1
tmp = str(PPTX) + ".noted.tmp"
prs.save(tmp)

# 独立进程回读对账
subprocess.run([sys.executable, str(BASE / "verify_notes_v2.py"), tmp], check=True)
shutil.move(tmp, str(PPTX))
print(f"notes injected {injected}/25 pages, saved: {PPTX}")
