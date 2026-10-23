#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""审计：每项 clean.html 正文量 vs 源页面 body 全文量；docx 图片数 vs media 文件数"""
import json, os, zipfile, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs4 import BeautifulSoup

WORK = "/workspace/011个人知识库/本体资料/_crawl_work"
recs = [json.loads(l) for l in open(os.path.join(WORK, "results.jsonl"), encoding="utf-8")]
# 去重（保留最后一条）
last = {}
for r in recs:
    last[r["id"]] = r
rows = []
for rid, r in sorted(last.items()):
    if r.get("status") != "OK":
        rows.append((rid, r.get("status"), "-", "-", "-", r.get("docx_size", 0) // 1024))
        continue
    wd = os.path.join(WORK, rid)
    # 源页面全文量
    src_len = None
    for f in ("page.html", "browser.html"):
        p = os.path.join(wd, f)
        if os.path.exists(p):
            s = BeautifulSoup(open(p, encoding="utf-8").read(), "lxml")
            if s.body:
                # 剔除 script/style 后统计，避免 JS 代码虚高
                for x in s.find_all(["script", "style", "noscript"]):
                    x.decompose()
                src_len = len(s.body.get_text(" ", strip=True))
            break
    # 产出正文量（clean.html 去掉元信息头约300字）
    out_len = r.get("text_len", 0)
    ratio = (out_len / src_len) if src_len else None
    # docx 图片
    media_files = len([x for x in os.listdir(os.path.join(wd, "media"))]
                      if os.path.isdir(os.path.join(wd, "media")) else [])
    dx = r.get("docx", "")
    docx_imgs = 0
    if dx and os.path.exists(dx):
        try:
            with zipfile.ZipFile(dx) as z:
                docx_imgs = len([n for n in z.namelist()
                                 if n.startswith("word/media/") and not n.endswith("/")])
        except Exception:
            docx_imgs = -1
    flag = ""
    if ratio is not None and ratio < 0.55:
        flag = "⚠正文疑缺"
    if media_files and docx_imgs < media_files:
        flag += "⚠图缺"
    rows.append((rid, r.get("status"), f"{src_len}", f"{out_len}",
                 f"{ratio:.0%}" if ratio is not None else "-", r.get("docx_size", 0) // 1024,
                 media_files, docx_imgs, flag))
print(f"{'ID':4}{'状态':10}{'源文本':>9}{'产文本':>9}{'比':>5}{'KB':>7}{'med':>5}{'dcx':>5}  备注")
for row in rows:
    print(("{:<4}{:<11}{:>9}{:>9}{:>5}{:>7}{:>5}{:>5}  {}"
           .format(*row)) if len(row) == 9 else
          f"{row[0]:<4}{row[1]:<11}{'-':>9}{row[3] if len(row)>3 else '-':>9}")
