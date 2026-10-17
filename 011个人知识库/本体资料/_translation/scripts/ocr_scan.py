# -*- coding: utf-8 -*-
"""步骤3：扫描件识别与 OCR。
判据（提取统计）：平均字符/页 < 300 或 低文本页(<200字符)占比 > 50%。
处理策略：
  - 整本无文本（真扫描件）：全部页 OCR，替换 extract.txt（原文件存 extract.native.txt）
  - 混合型（有文本层但多图页）：仅对 <200 字符的页 OCR，其余页保留原生文本；
    OCR 页页标记加 [OCR] 后缀
工具：pdftoppm 300dpi 灰度渲染 + tesseract -l eng。缺工具则记录"OCR不可用"不卡死。
"""
import os, sys, json, re, shutil, subprocess, tempfile
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import UNITS, BY_ID, WORK, STATE

OCR_MARK = "===== [原文第 {n} 页] [OCR] ====="
PAGE_MARK = "===== [原文第 {n} 页] ====="


def split_pages(extract_path):
    """返回 [(page_no, mark_line, body)]"""
    txt = open(extract_path, encoding="utf-8").read()
    parts = re.split(r"(===== \[原文第 (\d+) 页\](?: \[OCR\])? =====\n)", txt)
    out, i = [], 1
    while i < len(parts) - 1:
        mark, n, body = parts[i], int(parts[i + 1]), parts[i + 2]
        out.append((n, mark.strip(), body.strip()))
        i += 3
    return out


def ocr_page(args):
    """渲染单页 300dpi 并 OCR，返回 (page_no, text|None)"""
    pdf, n, tmpdir = args
    try:
        import glob as _g
        prefix = os.path.join(tmpdir, f"p{n:05d}")
        r = subprocess.run(["pdftoppm", "-f", str(n), "-l", str(n), "-r", "300",
                            "-gray", "-png", pdf, prefix],
                           capture_output=True, timeout=180)
        cands = [p for p in _g.glob(prefix + "*.png")
                 if re.fullmatch(re.escape(prefix) + r"-\d+\.png", p)]
        if r.returncode != 0 or not cands:
            return n, None
        png = cands[0]
        r = subprocess.run(["tesseract", png, "stdout", "-l", "eng"],
                           capture_output=True, timeout=300)
        if r.returncode != 0:
            return n, None
        return n, r.stdout.decode("utf-8", "replace").strip()
    except Exception:
        return n, None


def process_unit(u, pages_data, state):
    uid, pdf = u["id"], u["pdf"]
    wd = os.path.join(WORK, uid)
    extract = os.path.join(wd, "extract.txt")
    if not os.path.exists(extract):
        return None
    pg = split_pages(extract)
    if not pg:
        return None
    native_chars = {n: len(b) for n, _, b in pg}
    total_native = sum(native_chars.values())
    # 真扫描件：几乎无文本；混合型：部分页无文本
    full_scan = total_native < 50 * len(pg)
    todo = [n for n, _, _ in pg if (native_chars[n] < 200)]
    if not todo:
        return None

    tmpdir = tempfile.mkdtemp(prefix=f"ocr_{uid}_")
    jobs = [(pdf, n, tmpdir) for n in todo]
    ocr_text = {}
    with ProcessPoolExecutor(max_workers=4) as ex:
        for n, t in ex.map(ocr_page, jobs):
            if t is not None:
                ocr_text[n] = t
    shutil.rmtree(tmpdir, ignore_errors=True)

    # 原生版备份
    shutil.copy2(extract, os.path.join(wd, "extract.native.txt"))

    replaced, kept = 0, 0
    with open(extract, "w", encoding="utf-8") as f:
        for n, mark, body in pg:
            if n in ocr_text and len(ocr_text[n]) > len(body):
                f.write("\n" + OCR_MARK.format(n=n) + "\n\n" + ocr_text[n] + "\n")
                replaced += 1
            else:
                f.write("\n" + PAGE_MARK.format(n=n) + "\n\n" + body + "\n")
                if n in todo:
                    kept += 1  # OCR 未跑出更好结果，保留原生

    chars = []
    for n, _, _ in pg:
        c = len(ocr_text.get(n, "")) if (n in ocr_text and len(ocr_text[n]) > native_chars[n]) else native_chars[n]
        chars.append(c)
    N = len(pg)
    avg = round(sum(chars) / N, 1)
    low = sum(1 for c in chars if c < 200)
    st = state["extract"][uid]
    st.update({"pages": N, "avg_chars": avg, "low_pages": low,
               "ocr": True, "ocr_pages": replaced, "ocr_mode": "full" if full_scan else "hybrid",
               "ocr_kept_native": kept,
               "scanned_candidate": (avg < 300) or (low / N > 0.5)})
    print(f"{uid}: OCR {replaced}/{len(todo)} 页（{'整本扫描' if full_scan else '混合型'}，"
          f"{kept} 页保留原生）→ avg={avg} low={low}")
    return st


if __name__ == "__main__":
    state = json.load(open(STATE, encoding="utf-8"))
    if os.environ.get("TOOLS_MISSING"):
        for uid, st in state["extract"].items():
            st.setdefault("ocr", False)
        json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        sys.exit("OCR不可用（缺 pdftoppm/tesseract），已标记跳过")
    for u in UNITS:
        st = state["extract"].get(u["id"])
        if st and st.get("scanned_candidate") and not u["is_zip"]:
            process_unit(u, None, state)
        elif st is not None:
            st.setdefault("ocr", False)
    json.dump(state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("state updated ->", STATE)
