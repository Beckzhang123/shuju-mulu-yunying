# -*- coding: utf-8 -*-
"""步骤1：全量文本提取。对 37 份 PDF 逐页提取文本 → work/<ID>/extract.txt，
页标记 `===== [原文第 N 页] =====`；统计每页字符数 → 提取统计.tsv + _state.json。
pdfplumber 失败（打不开或整本无文本）退回 PyPDF2。
"""
import os, sys, json, traceback
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import UNITS, WORK, STATE

PAGE_MARK = "===== [原文第 {} 页] ====="


def extract_pdfplumber(path):
    import pdfplumber
    pages = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            try:
                t = page.extract_text() or ""
            except Exception:
                t = ""
            pages.append(t)
    return pages


def extract_pypdf2(path):
    import PyPDF2
    pages = []
    r = PyPDF2.PdfReader(path)
    for p in r.pages:
        try:
            t = p.extract_text() or ""
        except Exception:
            t = ""
        pages.append(t)
    return pages


def do_one(u):
    uid, path = u["id"], u["pdf"]
    if u["is_zip"]:
        return {"id": uid, "note": "zip, handled by fhir_extract.py"}
    engine = "pdfplumber"
    try:
        pages = extract_pdfplumber(path)
        if not pages or sum(len(p) for p in pages) == 0:
            raise RuntimeError("pdfplumber got no text")
    except Exception:
        engine = "PyPDF2(fallback)"
        pages = extract_pypdf2(path)

    out = os.path.join(WORK, uid, "extract.txt")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for i, t in enumerate(pages, 1):
            f.write("\n" + PAGE_MARK.format(i) + "\n\n")
            f.write((t or "").strip() + "\n")
    chars = [len((t or "").strip()) for t in pages]
    n = len(pages)
    avg = round(sum(chars) / n, 1) if n else 0
    low = sum(1 for c in chars if c < 200)
    scanned = (avg < 300) or (n > 0 and low / n > 0.5)
    return {
        "id": uid, "pages": n, "avg_chars": avg, "low_pages": low,
        "engine": engine, "scanned_candidate": bool(scanned),
        "pages_expected": u["pages_expected"],
        "total_chars": sum(chars),
    }


if __name__ == "__main__":
    targets = [u for u in UNITS if not u["is_zip"]]
    with Pool(6) as pool:
        results = pool.map(do_one, targets)
    results.sort(key=lambda r: r["id"])

    # 提取统计.tsv
    tsv = os.path.join(os.path.dirname(WORK), "提取统计.tsv")
    with open(tsv, "w", encoding="utf-8") as f:
        f.write("单元ID\t总页数\t平均字符/页\t低于200字符的页数\n")
        for r in results:
            f.write(f"{r['id']}\t{r['pages']}\t{r['avg_chars']}\t{r['low_pages']}\n")

    # _state.json（后续分块/看板/报告共用）
    state = {"extract": {r["id"]: r for r in results}}
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)

    for r in results:
        flag = "  <-- SCAN-CANDIDATE" if r.get("scanned_candidate") else ""
        mismatch = ""
        if r.get("pages_expected") and r["pages"] != r["pages_expected"]:
            mismatch = f"  [页数与预期不符: 预期{r['pages_expected']}]"
        print(f"{r['id']} {r['pages']:>3}p avg={r['avg_chars']:>7} low={r['low_pages']:>3} "
              f"engine={r['engine']}{flag}{mismatch}")
    print(f"\nTSV -> {tsv}\nSTATE -> {STATE}")
