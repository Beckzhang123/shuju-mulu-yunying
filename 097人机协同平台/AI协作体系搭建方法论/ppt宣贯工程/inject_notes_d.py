#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
inject_notes_d.py —— 备注列注入（复刻A6链：按physical_order取text_layout.notes；
spec页新增"notes"字段者优先——本修复轮P18备注"新席→新助理"经spec承载）。
生成与回读分进程执行（design_gates §三验收层配方）。
"""
import json, sys
from pptx import Presentation

BASE = "/workspace/097人机协同平台/AI协作体系搭建方法论/ppt宣贯工程"
PPTX = f"{BASE}/七步法方法论宣贯_V1.0.pptx"

spec = json.load(open(f"{BASE}/spec.json", encoding="utf-8"))
tl = json.load(open(f"{BASE}/text_layout.json", encoding="utf-8"))
tl_notes = {p["no"]: p.get("notes", "") for p in tl["pages"]}
order = tl["physical_order"]

prs = Presentation(PPTX)
assert len(prs.slides) == len(spec["pages"]) == len(order), \
    f"count mismatch: slides={len(prs.slides)} spec={len(spec['pages'])} order={len(order)}"

injected = 0
for i, (slide, sp, key) in enumerate(zip(prs.slides, spec["pages"], order), 1):
    txt = sp.get("notes") or tl_notes.get(key, "")
    if not txt.strip():
        continue
    slide.notes_slide.notes_text_frame.text = txt
    injected += 1

out = PPTX + ".noted.tmp"
prs.save(out)

# 独立回读验证
prs2 = Presentation(out)
ok, mismatch = 0, []
for i, (slide, sp, key) in enumerate(zip(prs2.slides, spec["pages"], order), 1):
    want = sp.get("notes") or tl_notes.get(key, "")
    got = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
    if want:
        if got == want: ok += 1
        else: mismatch.append((i, key, want[:20], got[:20]))
print(f"notes injected: {injected}, verified {ok} in-place, mismatch {len(mismatch)}")
for m in mismatch: print("  MISMATCH:", m)
if mismatch: sys.exit(1)
import os, shutil
shutil.move(out, PPTX)
print("saved:", PPTX)
