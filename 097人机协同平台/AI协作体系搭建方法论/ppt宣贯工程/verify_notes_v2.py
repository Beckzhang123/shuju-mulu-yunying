#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_notes_v2.py —— 备注列独立进程回读对账（被 inject_notes_v2.py 调用，也可独立运行）"""
import json, sys
from pathlib import Path
from pptx import Presentation

BASE = Path("/workspace/097人机协同平台/AI协作体系搭建方法论/ppt宣贯工程")
path = sys.argv[1]
TL = json.loads((BASE / "text_layout_v2.json").read_text(encoding="utf-8"))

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
prs = Presentation(path)
ok, bad, skipped = 0, [], []
for slide, p in zip(prs.slides, TL["pages"]):
    no = p["no"]
    want = NOTES.get(no, "")
    got = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
    if want:
        if got == want:
            ok += 1
        else:
            bad.append((no, want[:18], got[:18]))
    else:
        skipped.append(no)
print(f"readback: {ok} verified, {len(bad)} mismatch, {len(skipped)} pages without notes (upstream empty)")
for b in bad:
    print("  MISMATCH:", b)
sys.exit(1 if bad else 0)
