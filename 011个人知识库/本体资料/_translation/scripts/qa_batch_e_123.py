# -*- coding: utf-8 -*-
"""批次E QA 步骤1-3：看板对账 / 页标对账 / 占位符扫描"""
import json, re, sys
from pathlib import Path
from docx import Document

BASE = Path("/workspace/011个人知识库/本体资料")
BOARD = BASE / "_translation/board"
UNITS = ["U01", "U04", "U19", "U36", "U37", "U38"]
EXPECT_PAGES = {"U01": 102, "U04": 441, "U19": 142, "U36": 104, "U37": 88, "U38": 92}

results = {}
for uid in UNITS:
    r = {"id": uid, "issues": [], "board": {}, "pages": {}, "placeholder": {}}
    bj = json.loads((BOARD / f"{uid}.json").read_text(encoding="utf-8"))
    r["board"]["status"] = bj.get("status")
    r["board"]["status_ok"] = (bj.get("status") == "assembled")
    docx_path = Path(bj.get("output_docx", ""))
    r["board"]["docx_path"] = str(docx_path)
    r["board"]["docx_exists"] = docx_path.exists()
    # 与原 PDF 同目录检查
    src_dir = Path(bj["dir"])
    pdfs = sorted(src_dir.glob("*.pdf"))
    r["board"]["same_dir_as_pdf"] = docx_path.parent == src_dir if docx_path.exists() else False
    r["board"]["pdfs_in_dir"] = [p.name for p in pdfs]
    # python-docx 打开
    doc = None
    try:
        doc = Document(str(docx_path))
        r["board"]["docx_open"] = True
        r["board"]["n_paragraphs"] = len(doc.paragraphs)
        r["board"]["n_tables"] = len(doc.tables)
        total_chars = sum(len(p.text) for p in doc.paragraphs)
        for t in doc.tables:
            for row in t.rows:
                for c in row.cells:
                    total_chars += len(c.text)
        r["board"]["total_chars"] = total_chars
    except Exception as e:
        r["board"]["docx_open"] = f"FAIL: {e}"

    if doc is not None:
        # ---- 步骤2: 页标对账 ----
        markers = []
        for i, p in enumerate(doc.paragraphs):
            m = re.match(r"^\s*—{3,}\s*原文第\s*(\d+)\s*页\s*—{3,}\s*$", p.text.strip())
            if m:
                markers.append((int(m.group(1)), i))
        nums = [n for n, _ in markers]
        expect = EXPECT_PAGES[uid]
        r["pages"]["count"] = len(nums)
        r["pages"]["expected"] = expect
        r["pages"]["min"] = min(nums) if nums else None
        r["pages"]["max"] = max(nums) if nums else None
        r["pages"]["sorted_ok"] = (nums == sorted(nums))
        dup = sorted({n for n in nums if nums.count(n) > 1})
        missing = [n for n in range(1, expect + 1) if n not in set(nums)]
        extra = [n for n in set(nums) if n < 1 or n > expect]
        r["pages"]["duplicates"] = dup
        r["pages"]["missing"] = missing
        r["pages"]["out_of_range"] = extra
        r["pages"]["continuous_ok"] = (nums == list(range(1, expect + 1)))

        # ---- 步骤3: 占位符扫描 ----
        pats = {
            "TODO": re.compile(r"TODO", re.I),
            "待补": re.compile(r"待补"),
            "待译": re.compile(r"待译"),
            "（略）": re.compile(r"[（(【\[]?\s*略\s*[）)】\]]?"),
            "[TABLE]": re.compile(r"\[TABLE\]", re.I),
        }
        # 更精确的（略）：全角/半角括号包裹的"略"
        pats["（略）"] = re.compile(r"[（(【\[]略[）)】\]]")
        hits = {k: [] for k in pats}
        for i, p in enumerate(doc.paragraphs):
            t = p.text
            if not t.strip():
                continue
            for k, pat in pats.items():
                for m in pat.finditer(t):
                    ctx = t[max(0, m.start() - 30):m.end() + 30].replace("\n", " ")
                    # 记录所在页标
                    pg = None
                    for n, pi in markers:
                        if pi <= i:
                            pg = n
                    hits[k].append((pg, i, ctx))
        for t_ in doc.tables:
            for row in t_.rows:
                for c in row.cells:
                    for k, pat in pats.items():
                        if pat.search(c.text):
                            hits[k].append(("table", None, c.text[:60]))
        r["placeholder"] = {k: v for k, v in hits.items()}
        r["placeholder_counts"] = {k: len(v) for k, v in hits.items()}
    results[uid] = r

print(json.dumps(results, ensure_ascii=False, indent=1, default=str))
