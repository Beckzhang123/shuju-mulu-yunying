# -*- coding: utf-8 -*-
"""预处理终检：看板 schema、引用文件存在性、页标记连续性、分块覆盖、U31 预算、OCR 标记。"""
import os, sys, json, re

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import UNITS, WORK, BOARD

TR = os.path.dirname(WORK)
errors = []
KEYS = {"id", "title", "dir", "input", "input_kind", "pages", "chunks", "output_docx", "qa"}
CKEYS = {"id", "file", "pages", "status"}


def pages_of(path):
    txt = open(path, encoding="utf-8").read()
    return [int(n) for n in re.findall(r"^===== \[原文第 (\d+) 页\]", txt, re.M)], txt


def main():
    total_chunks = 0
    bf = sorted(f for f in os.listdir(BOARD) if f.endswith(".json"))
    if len(bf) != 38:
        errors.append(f"board count = {len(bf)}")
    for f in bf:
        b = json.load(open(os.path.join(BOARD, f), encoding="utf-8"))
        uid = b.get("id", f[:-5])
        if set(b.keys()) != KEYS:
            errors.append(f"{uid}: board keys diff {set(b.keys()) ^ KEYS}")
        if b.get("qa") != {"status": "pending"}:
            errors.append(f"{uid}: qa != pending")
        if b.get("input_kind") not in ("source", "extract"):
            errors.append(f"{uid}: bad input_kind")
        for inp in b["input"]:
            if not os.path.exists(os.path.join(TR, inp)):
                errors.append(f"{uid}: missing input {inp}")
        if not os.path.isdir(b["dir"]):
            errors.append(f"{uid}: dir missing")
        od = b["output_docx"]
        if not (od.startswith(b["dir"]) and od.endswith("（中文全译）.docx")):
            errors.append(f"{uid}: output_docx {od}")
        total_chunks += len(b["chunks"])
        for c in b["chunks"]:
            if not CKEYS <= set(c.keys()):
                errors.append(f"{uid}: chunk keys {sorted(set(c.keys()) - CKEYS)}")
            if c["status"] != "ready":
                errors.append(f"{uid}: chunk status")
            if not os.path.exists(os.path.join(TR, c["file"])):
                errors.append(f"{uid}: missing chunk {c['file']}")
        if sorted(b["input"]) != sorted(c["file"] for c in b["chunks"]):
            errors.append(f"{uid}: input/chunks mismatch")

    for u in UNITS:
        uid = u["id"]
        if u["is_zip"]:
            continue
        nums, txt = pages_of(os.path.join(WORK, uid, "extract.txt"))
        if nums != list(range(1, len(nums) + 1)):
            errors.append(f"{uid}: 页标记不连续 head={nums[:3]} tail={nums[-3:]}")
        if f"===== [原文第 {len(nums)} 页]" not in txt[-16000:]:
            errors.append(f"{uid}: 末页标记不在文件尾部（疑似截断）")
        cs = sorted(x for x in os.listdir(os.path.join(WORK, uid))
                    if re.fullmatch(r"chunk-\d+\.txt", x))
        if cs:
            spans = []
            for c in cs:
                cn, _ = pages_of(os.path.join(WORK, uid, c))
                if not cn:
                    errors.append(f"{uid}/{c}: no page marks")
                    continue
                if cn != list(range(cn[0], cn[-1] + 1)):
                    errors.append(f"{uid}/{c}: 块内页码有洞")
                spans.append((cn[0], cn[-1]))
            full = [n for a, b in spans for n in range(a, b + 1)]
            if len(full) != len(set(full)):
                errors.append(f"{uid}: 块之间重叠 {spans}")
            if set(full) != set(range(1, len(nums) + 1)):
                errors.append(f"{uid}: 块未完整覆盖 1..{len(nums)}: {spans}")
            if any(b - a + 1 > 80 for a, b in spans):
                errors.append(f"{uid}: 存在 >80 页的块 {spans}")
            # 块文件首行必须是页标记
            for c in cs:
                first = open(os.path.join(WORK, uid, c), encoding="utf-8").read(200)
                if "===== [原文第" not in first:
                    errors.append(f"{uid}/{c}: 文件头不是页标记")

    # U31
    u31files = sorted(x for x in os.listdir(os.path.join(WORK, "U31")) if x.endswith(".md"))
    b31 = json.load(open(os.path.join(BOARD, "U31.json"), encoding="utf-8"))
    words = sum(len(open(os.path.join(WORK, "U31", s["file"].split("/")[-1]),
                          encoding="utf-8").read().split()) for s in b31["chunks"])
    if len(u31files) != 10:
        errors.append(f"U31: {len(u31files)} files")
    if words > 30000:
        errors.append(f"U31: 超预算 {words} 词")
    print(f"U31: {len(u31files)} 节 / {words} 词")

    # source.md
    for uid in ["U11", "U12", "U13", "U14", "U15", "U16", "U17"]:
        p = os.path.join(WORK, uid, "source.md")
        if not os.path.exists(p):
            errors.append(f"{uid}: source.md 缺失")
        else:
            print(f"{uid}: source.md {os.path.getsize(p)} bytes")

    # OCR
    for uid in os.listdir(WORK):
        ex = os.path.join(WORK, uid, "extract.txt")
        if os.path.isfile(ex):
            n = len(re.findall(r"\[OCR\]", open(ex, encoding="utf-8").read()))
            if n:
                print(f"{uid}: OCR 标记 {n} 页")

    print(f"\nboard 总块数 = {total_chunks}")
    print("ERRORS:", len(errors))
    for e in errors:
        print("  -", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
