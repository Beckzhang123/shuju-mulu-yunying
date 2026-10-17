# -*- coding: utf-8 -*-
"""批次E QA 步骤4(拼接边界)+重复段落扫描+步骤6(尾部对账)"""
import json, re
from pathlib import Path
from collections import Counter
from docx import Document

BASE = Path("/workspace/011个人知识库/本体资料")
BOARD = BASE / "_translation/board"
UNITS = {
    "U01": {"pages": 102, "bounds": [50]},          # chunk1:1-50, chunk2:51-102
    "U04": {"pages": 441, "bounds": [74, 146, 218, 292, 366]},
    "U19": {"pages": 142, "bounds": [70]},
    "U36": {"pages": 104, "bounds": [46]},
    "U37": {"pages": 88,  "bounds": [42]},
    "U38": {"pages": 92,  "bounds": [44]},
}

def docx_pages(doc):
    """返回 {page_num: [段落文本...]}"""
    pages = {}
    cur = None
    for p in doc.paragraphs:
        t = p.text.strip()
        m = re.match(r"^—{3,}\s*原文第\s*(\d+)\s*页\s*—{3,}$", t)
        if m:
            cur = int(m.group(1))
            pages.setdefault(cur, [])
        elif cur is not None and t:
            pages[cur].append(t)
    return pages

def extract_pages(txt):
    pages = {}
    cur = None
    for line in txt.split("\n"):
        m = re.match(r"^=====\s*\[原文第\s*(\d+)\s*页\]\s*=====\s*$", line.strip())
        if m:
            cur = int(m.group(1))
            pages.setdefault(cur, [])
        elif cur is not None and line.strip():
            pages[cur].append(line.strip())
    return pages

out = {}
for uid, cfg in UNITS.items():
    bj = json.loads((BOARD / f"{uid}.json").read_text(encoding="utf-8"))
    doc = Document(bj["output_docx"])
    dpages = docx_pages(doc)
    epages = extract_pages((BASE / "_translation" / bj["input"][0].replace("chunk-01.txt", "extract.txt").replace("work/", "work/")).read_text(encoding="utf-8"))
    rep = {"id": uid, "bounds": {}, "dup_paras": [], "tail": {}}

    # ---- 步骤4: 边界衔接 ----
    for b in cfg["bounds"]:
        tail_d = "\n".join(dpages.get(b, [])[-6:])
        head_d = "\n".join(dpages.get(b + 1, [])[:6])
        tail_e = "\n".join(epages.get(b, [])[-5:])
        head_e = "\n".join(epages.get(b + 1, [])[:5])
        rep["bounds"][f"{b}/{b+1}"] = {
            "docx_p_tail": tail_d[-400:],
            "docx_p1_head": head_d[:400],
            "extract_p_tail": tail_e[-300:],
            "extract_p1_head": head_e[:300:],
        }

    # ---- 重复段落扫描（>60字的段落出现>1次）----
    cnt = Counter()
    for p in doc.paragraphs:
        t = re.sub(r"\s+", "", p.text)
        if len(t) > 60:
            cnt[t] += 1
    dup = {k[:50]: v for k, v in cnt.items() if v > 1}
    rep["dup_paras"] = dup

    # ---- 步骤6: 尾部对账 ----
    full_e = (BASE / "_translation" / bj["input"][0].replace("chunk-01.txt", "extract.txt")).read_text(encoding="utf-8")
    tail_e500 = full_e[-500:].strip()
    last_pages_e = {n: "\n".join(epages[n]) for n in sorted(epages)[-2:]}
    # docx 末 8 段
    tail_d_paras = [p.text for p in doc.paragraphs if p.text.strip()][-8:]
    rep["tail"] = {
        "extract_last500": tail_e500,
        "extract_last2pages": {str(k): v[-350:] for k, v in last_pages_e.items()},
        "docx_tail8": tail_d_paras,
    }
    out[uid] = rep

print(json.dumps(out, ensure_ascii=False, indent=1))
