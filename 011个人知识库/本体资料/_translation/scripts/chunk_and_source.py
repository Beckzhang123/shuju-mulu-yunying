# -*- coding: utf-8 -*-
"""步骤4：分块 + source 源文件准备。
- >85 页的单元：按每块 ≤80 页切 extract.txt → chunk-01.txt, chunk-02.txt, ...
  边界在目标页附近 ±12 页窗口内取"章节起始页"（按首页行首样式打分），无匹配则取整页边界。
- ≤85 页单元：不切块。
- 02-基础设施 各单元若有 source 源文件：md 直接复制为 work/<ID>/source.md；
  html 用 pandoc 转 gfm markdown（去图片行/导航噪声）→ source.md。
结果写入 _state.json（chunks / source_prepared）。
"""
import os, sys, re, json, shutil, subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import UNITS, BY_ID, WORK, STATE

MAX_CHUNK = 80        # 每块 ≤80 页
SPLIT_OVER = 85       # >85 页才切块
WINDOW = 12           # 边界搜索窗口


def split_pages(extract_path):
    txt = open(extract_path, encoding="utf-8").read()
    parts = re.split(r"(===== \[原文第 (\d+) 页\]( \[OCR\])? =====\n)", txt)
    out, i = [], 1
    while i < len(parts) - 1:
        n = int(parts[i + 1])
        ocr = parts[i + 2] is not None and parts[i + 2].strip() == "[OCR]"
        body = parts[i + 3]
        out.append((n, ocr, body))
        i += 4
    return out


def heading_score(body):
    for ln in body.splitlines():
        s = ln.strip()
        if s:
            break
    else:
        return 0
    if re.match(r"^(Chapter|CHAPTER|chapter)\s+\d+", s):
        return 6
    if re.match(r"^(Appendix|APPENDIX|Appendix|Annex|ANNEX)\s+([A-Z\d])", s):
        return 6
    if re.match(r"^(Part|PART)\s+([A-Z\dIVX])", s):
        return 5
    if re.match(r"^\d+(\.\d+)*\.?\s+\S", s) and len(s) < 90:
        return 4      # "3 Security" / "3.1 Foo Bar"
    if re.match(r"^\d+\s+[A-Z]", s) and len(s) < 90:
        return 3
    if len(s) < 60 and s == s.upper() and re.search(r"[A-Z]{3}", s):
        return 3      # ALL CAPS 标题
    if re.match(r"^[A-Z][A-Za-z ,\-&:]+$", s) and len(s) < 60:
        return 1
    return 0


def plan_boundaries(pages, total):
    """pages: [(n, ocr, body)]，返回 1-based 页码边界列表。
    保证：每块 ≤ MAX_CHUNK 页（含最后一块），边界在目标附近窗口内尽量取章节起始页。"""
    n_chunks = -(-total // MAX_CHUNK)
    if n_chunks <= 1:
        return []
    size = total / n_chunks
    scores = {n: heading_score(b) for n, _, b in pages}
    bounds, start = [], 1
    for k in range(1, n_chunks):
        t = round(k * size)
        # 可行域：本块 ≤80；剩余页数必须能被剩余块数装下（保证尾块 ≤80）
        lo = max(start + 1, t - WINDOW, total - MAX_CHUNK * (n_chunks - k) + 1)
        hi = min(start + MAX_CHUNK, t + 4)
        if lo > hi:
            lo = hi = min(max(lo, start + 1), start + MAX_CHUNK)
        best, best_s = None, -1e9
        for n in range(lo, hi + 1):
            s = scores.get(n, 0) - 0.02 * abs(n - t)   # 同分取靠近目标者
            if s > best_s:
                best, best_s = n, s
        if best is None:
            best = t
        bounds.append(best)
        start = best
    return bounds


def chunk_unit(u, state):
    uid = u["id"]
    extract = os.path.join(WORK, uid, "extract.txt")
    if not os.path.exists(extract):
        return None
    pages = split_pages(extract)
    total = len(pages)
    if total <= SPLIT_OVER:
        return None
    bounds = plan_boundaries(pages, total)
    # 校正：确保严格递增且每块 ≤80 页
    fixed, prev = [], 1
    for b in bounds:
        b = max(b, prev + 1)
        b = min(b, prev + MAX_CHUNK)
        if b <= prev:
            continue
        fixed.append(b)
        prev = b
    segs, start = [], 1
    for b in fixed + [total + 1]:
        segs.append((start, b - 1))
        start = b
    chunks = []
    for i, (a, b) in enumerate(segs, 1):
        fname = f"chunk-{i:02d}.txt"
        with open(os.path.join(WORK, uid, fname), "w", encoding="utf-8") as f:
            for n, ocr, body in pages:
                if a <= n <= b:
                    mark = f"===== [原文第 {n} 页]" + (" [OCR] =====" if ocr else " =====")
                    f.write("\n" + mark + "\n\n" + body.strip() + "\n")
        chunks.append({"file": fname, "pages": b - a + 1, "from": a, "to": b})
    st = state["extract"][uid]
    st["chunks"] = chunks
    print(f"{uid}: {total}p -> {len(chunks)} chunks " +
          " ".join(f"[{c['from']}-{c['to']}]" for c in chunks))


def prep_source(u, state):
    uid = u["id"]
    if not u["source_path"] or not os.path.exists(u["source_path"]):
        return None
    dst = os.path.join(WORK, uid, "source.md")
    src = u["source_path"]
    if src.endswith(".md"):
        shutil.copy2(src, dst)
        n = len(open(dst, encoding="utf-8").read())
        note = "copied"
    else:
        r = subprocess.run(["pandoc", "-f", "html", "-t", "gfm-raw_html", "--wrap=none",
                            "-o", dst, src], capture_output=True, timeout=300)
        if r.returncode != 0:
            print(f"{uid}: pandoc FAILED: {r.stderr.decode()[:200]}")
            return None
        # 去噪：纯图片行、空链接行
        lines = open(dst, encoding="utf-8").read().splitlines()
        keep = [ln for ln in lines
                if not re.fullmatch(r"\s*!\[[^\]]*\]\([^)]*\)\s*", ln)]
        open(dst, "w", encoding="utf-8").write("\n".join(keep) + "\n")
        n = len("\n".join(keep))
        note = "pandoc html->gfm"
    state["extract"].setdefault(uid, {})["source_prepared"] = {
        "from": os.path.relpath(src, os.path.dirname(WORK)), "bytes": n, "how": note}
    print(f"{uid}: source.md prepared ({note}, {n} chars)")


if __name__ == "__main__":
    state = json.load(open(STATE, encoding="utf-8"))
    for u in UNITS:
        if u["is_zip"]:
            continue
        prep_source(u, state)
        chunk_unit(u, state)
    json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("state updated ->", STATE)
