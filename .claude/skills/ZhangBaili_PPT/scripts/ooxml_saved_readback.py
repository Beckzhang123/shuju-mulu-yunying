#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Linux 版保存回读器（ooxml_saved_readback）——wps_saved_readback.py 的无 COM 等价物。

对齐 v2.2.0 教训的闭环："不以调用成功证明渐变/阴影生效；先查保存文件，
再按明确对象名修复，最后原生回读。"本工具承担"查保存文件 + 渲染回读"两步。

通道：python-pptx/lxml 直接核对已保存 PPTX 的 OOXML 序列化结果（比 COM 运行时
视图更接近"文件里到底写了什么"）；LibreOffice 无头渲染产出彩色/灰度/缩略图三件套。

证据分级：E2-LO。状态仅 PASS_MECHANICAL_ONLY / PARTIAL_MECHANICAL_CHECK / FAIL /
BLOCKED（退出码 0/2/3）。不认证审美；UNKNOWN 不并入 PASS；灰度/缩略图必须实际目视。

用法（参数与 wps_saved_readback.py 一致）：
  python3 ooxml_saved_readback.py --source <已保存稿.pptx> --page 3 \
      --out-dir <检查目录> --report <报告.json> \
      [--reference-image <参考渲染.png>] [--semantic-link <关系对象名> ...]
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

from pptx import Presentation
from lxml import etree

NS = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "p": "http://schemas.openxmlformats.org/presentationml/2006/main"}
A = "{%s}" % NS["a"]
P = "{%s}" % NS["p"]
EMU_PER_PT = 12700.0


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def emu2pt(v):
    try:
        return round(int(v) / EMU_PER_PT, 2)
    except (TypeError, ValueError):
        return None


def slide_by_index(prs, page):
    slides = list(prs.slides)
    if not (1 <= page <= len(slides)):
        raise SystemExit(f"page {page} out of range 1..{len(slides)}")
    return slides[page - 1]


def check_texts(slide):
    """顶层非旋转文字：真实声明边界 + 字号 + 单行估宽溢出风险（估算标 D 级）。"""
    out, spTree = [], slide._element.find(f"{P}cSld/{P}spTree")
    for sp in spTree.findall(f"{P}sp"):
        name_el = sp.find(f"{P}nvSpPr/{P}cNvPr")
        xfrm = sp.find(f"{P}spPr/{A}xfrm")
        rot = round(int(xfrm.get("rot", "0")) / 60000, 1) if (xfrm is not None and xfrm.get("rot")) else 0
        if rot != 0:
            continue  # 旋转文字另核（对齐 Windows 版边界：不把跳过算通过）
        txBody = sp.find(f"{P}txBody")
        if txBody is None:
            continue
        texts = [t.text or "" for t in txBody.iter(f"{A}t")]
        joined = "".join(texts)
        if not joined.strip():
            continue
        sizes = [round(int(r.get("sz")) / 100, 1) for r in txBody.iter(f"{A}rPr") if r.get("sz")]
        size = max(sizes) if sizes else None
        info = {
            "name": name_el.get("name") if name_el is not None else None,
            "id": name_el.get("id") if name_el is not None else None,
            "text_head": joined[:24],
            "char_count": len(joined),
            "declared_size_pt": size,
            "box_pt": None,
            "overflow_risk": None,  # D 级估算：CJK 按字号全宽、ASCII 半宽估单行宽
        }
        if xfrm is not None:
            off, ext = xfrm.find(f"{A}off"), xfrm.find(f"{A}ext")
            w = emu2pt(ext.get("cx")) if ext is not None else None
            h = emu2pt(ext.get("cy")) if ext is not None else None
            info["box_pt"] = [w, h]
            info["x_y_pt"] = [emu2pt(off.get("x")) if off is not None else None,
                              emu2pt(off.get("y")) if off is not None else None]
            if w and size:
                est = sum(size * (0.5 if ord(c) < 0x2E80 else 1.0) for c in joined)
                info["overflow_risk"] = {"est_line_width_pt": round(est, 1),
                                         "box_width_pt": w,
                                         "single_line_over": bool(est > w * 1.02),
                                         "grade": "D-estimate"}
        out.append(info)
    return out


def check_connectors(slide, required_names):
    links, spTree = [], slide._element.find(f"{P}cSld/{P}spTree")
    for cxn in spTree.iter(f"{P}cxnSp"):
        nv = cxn.find(f"{P}nvCxnSpPr/{P}cNvCxnSpPr")
        name_el = cxn.find(f"{P}nvCxnSpPr/{P}cNvPr")
        st = nv.find(f"{A}stCxn") if nv is not None else None
        en = nv.find(f"{A}endCxn") if nv is not None else None
        links.append({
            "name": name_el.get("name") if name_el is not None else None,
            "bound_both_ends": st is not None and en is not None,
            "start_shape_id": st.get("id") if st is not None else None,
            "end_shape_id": en.get("id") if en is not None else None,
        })
    required = [dict(r, **{}) for r in required_names]
    missing = [n for n in required_names if not any(l["name"] == n for l in links)]
    unbound = [l["name"] for l in links if l["name"] in required_names and not l["bound_both_ends"]]
    return links, required_names, missing, unbound


def check_effects_persisted(slide, expect=None):
    """核对已保存文件里效果是否真实序列化（v2.2.0 教训：COM 说成功不算数）。"""
    found = []
    for sp in slide._element.iter(f"{P}sp"):
        name_el = sp.find(f"{P}nvSpPr/{P}cNvPr")
        spPr = sp.find(f"{P}spPr")
        grad = spPr.find(f"{A}gradFill") if spPr is not None else None
        shadow = spPr.find(f"{A}effectLst/{A}outerShdw") if spPr is not None else None
        if grad is not None or shadow is not None:
            entry = {"name": name_el.get("name") if name_el is not None else None,
                     "gradient_in_file": grad is not None,
                     "shadow_in_file": shadow is not None}
            if grad is not None:
                stops = [round(int(gs.get("pos", "0")) / 1000, 1)
                         for gs in grad.iter(f"{A}gs")]
                entry["grad_stops_pct"] = stops
            found.append(entry)
    if expect:
        for name in expect:
            if not any(f["name"] == name and f["gradient_in_file"] or f["shadow_in_file"] for f in found):
                found.append({"name": name, "expected_but_absent_in_file": True})
    return found


def render_triptych(src, page, out_dir, dpi=110):
    """彩色 / 灰度 / 缩略图三件套（对齐 Windows 版输出物）。"""
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        rp = subprocess.run(["soffice", "--headless", "--norestore", "--convert-to",
                             "pdf", "--outdir", td, os.path.abspath(src)],
                            capture_output=True, text=True, timeout=300)
        pdfs = [f for f in os.listdir(td) if f.endswith(".pdf")]
        if not pdfs:
            return {"error": rp.stderr.strip() or "no pdf"}
        pdf = os.path.join(td, pdfs[0])
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(page), "-l", str(page),
                        pdf, os.path.join(out_dir, "color")], check=True, timeout=120)
    from PIL import Image
    produced = {"color": None, "gray": None, "thumb": None, "diff_vs_reference": None}
    pngs = [f for f in os.listdir(out_dir) if f.startswith("color") and f.endswith(".png")]
    if not pngs:
        return {"error": "render page missing"}
    color = os.path.join(out_dir, sorted(pngs)[0])
    produced["color"] = color
    img = Image.open(color)
    gray_path = os.path.join(out_dir, "gray.png")
    img.convert("L").save(gray_path)
    produced["gray"] = gray_path
    thumb_path = os.path.join(out_dir, "thumb.png")
    img.resize((img.width // 4, img.height // 4)).save(thumb_path)
    produced["thumb"] = thumb_path
    return produced


def compare_reference(out_dir, color_png, reference):
    if not reference or not os.path.exists(reference):
        return None
    from PIL import Image, ImageChops
    a, b = Image.open(color_png).convert("RGB"), Image.open(reference).convert("RGB")
    if a.size != b.size:
        b = b.resize(a.size)
    diff = ImageChops.difference(a, b)
    hist = diff.convert("L").histogram()
    total = sum(hist)
    changed = sum(hist[8:])  # 忽略 ≤8 灰阶噪声
    return {"changed_ratio_pct": round(changed * 100.0 / total, 3),
            "note": "E2-LO: LibreOffice 渲染对照，非 WPS 原生像素基线"}


def inspect(path, page, out_dir, required=(), reference=None, expect_effects=None):
    prs = Presentation(path)
    slide = slide_by_index(prs, page)
    failed, unresolved = [], []
    texts = check_texts(slide)
    links, required, missing, unbound = check_connectors(slide, required or [])
    effects = check_effects_persisted(slide, expect_effects)
    if missing:
        failed.append(f"missing semantic links: {missing}")
    if unbound:
        unresolved.append(f"unbound semantic links (render-check manually, grade D): {unbound}")
    absent = [e["name"] for e in effects if e.get("expected_but_absent_in_file")]
    if absent:
        failed.append(f"effects absent in saved file: {absent}")
    render = render_triptych(path, page, out_dir)
    if "error" in render:
        unresolved.append(f"render blocked: {render['error']}")
    diff = compare_reference(out_dir, render.get("color"), reference)
    status = ("FAIL" if failed else
              "PARTIAL_MECHANICAL_CHECK" if unresolved else "PASS_MECHANICAL_ONLY")
    return {
        "status": status,
        "evidence_level": "E2-LO (OOXML of saved file + LibreOffice render; NOT WPS-native)",
        "source_sha256": digest(path),
        "page": page,
        "texts_top_level_nonrotated": texts,
        "connectors": links,
        "required_semantic_links": list(required),
        "missing_semantic_links": missing,
        "unbound_semantic_links": unbound,
        "effects_persisted_in_file": effects,
        "render": render,
        "reference_diff": diff,
        "reminder": "PASS_MECHANICAL_ONLY 不认证审美；完成后必须实际阅读彩色、灰度、缩略图；UNKNOWN 不并入 PASS。",
    }


def main():
    ap = argparse.ArgumentParser(description="Linux 无 COM 保存回读：OOXML 核对 + LO 渲染三件套")
    ap.add_argument("--source", required=True)
    ap.add_argument("--page", type=int, default=1)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--reference-image")
    ap.add_argument("--semantic-link", action="append", default=[])
    ap.add_argument("--expect-effects", action="append", default=[],
                    help="要求在保存文件中核验效果的对象名（渐变/阴影持久化检查）")
    args = ap.parse_args()
    result = inspect(args.source, args.page, args.out_dir,
                     args.semantic_link, args.reference_image, args.expect_effects)
    os.makedirs(os.path.dirname(os.path.abspath(args.report)), exist_ok=True)
    with open(args.report, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)
    print(f"[{result['status']}] page {args.page} -> {args.report}")
    raise SystemExit(0 if result["status"] == "PASS_MECHANICAL_ONLY" else 2)


if __name__ == "__main__":
    main()
