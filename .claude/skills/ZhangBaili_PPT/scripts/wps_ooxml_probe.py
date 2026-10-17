#!/usr/bin/env python3
"""Linux 版百丽PPT取证探针（wps_ooxml_probe）

对齐 scripts/wps_native_probe.py 的取证目的，替代 Windows+WPS COM 通道：
  对象清单/几何/旋转/Z序、填充(纯色+渐变停靠点+图片)、描边、阴影、3D 存在性、
  文字 runs 与 East Asian 字体、连接线端点(stCxn/endCxn)、
  slide→layout→master→theme 链与 clrMap、LibreOffice 无头渲染像素基线。

证据分级声明（对齐 SKILL.md 第 0 节）：
  本探针产出 = E2-LO（OOXML 声明值 + LibreOffice 渲染交叉核对）。
  LibreOffice 对 WPS 特有效果（材质/部分渐变阴影）保真度有限；
  它不等于 WPS 原生 E1 证据，不冒充、不升格。
  需要 WPS 原生保真时，请在 Windows+WPS 环境运行 wps_native_probe.py。

用法：
  python3 wps_ooxml_probe.py <源.pptx> --out <证据.json> [--render-dir <渲染目录>] [--masters]
  python3 wps_ooxml_probe.py <母版.pptx> --out <母版证据.json> --masters-only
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

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"a": A, "p": P, "r": R}
EMU_PER_PT = 12700.0


def qn(tag):
    pre, local = tag.split(":")
    return f"{{{NS[pre]}}}{local}"


def emu2pt(v):
    try:
        return round(int(v) / EMU_PER_PT, 2)
    except (TypeError, ValueError):
        return None


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def color_of(el):
    """解析 a:solidFill/a:srgbClr|schemeClr 等为可读串（含 lumMod/lumOff/alpha 修饰）。"""
    if el is None:
        return None
    val = el.get("val") or el.get("lastClr")
    mods = []
    for m in el:
        tag = etree.QName(m).localname
        mods.append(f"{tag}={m.get('val')}")
    return val + (f"({','.join(mods)})" if mods else "")


def parse_fill(spPr):
    """返回 {'kind': 'solid|grad|none|blip|grpFill|noFill', ...}，渐变保留停靠点。"""
    for child in (spPr if spPr is not None else []):
        tag = etree.QName(child).localname
        if tag == "noFill":
            return {"kind": "noFill"}
        if tag == "solidFill":
            c = child[0] if len(child) else None
            return {"kind": "solid", "color": color_of(c)}
        if tag == "gradFill":
            stops = []
            gsLst = child.find(qn("a:gsLst"))
            linear = child.find(qn("a:lin"))
            for gs in (gsLst if gsLst is not None else []):
                stops.append({
                    "pos_pct": round(int(gs.get("pos", "0")) / 1000, 1),
                    "color": color_of(gs[0]) if len(gs) else None,
                })
            info = {"kind": "grad", "stops": stops}
            if linear is not None:
                info["angle_deg"] = round(int(linear.get("ang", "0")) / 60000, 1)
            return info
        if tag == "blipFill":
            return {"kind": "blip"}
        if tag in ("grpFill", "pattFill"):
            return {"kind": tag}
    return None  # 继承自主题/母版（未显式声明）


def parse_line(spPr):
    ln = (spPr.find(qn("a:ln")) if spPr is not None else None)
    if ln is None:
        return None
    out = {"w_pt": emu2pt(ln.get("w"))}
    for child in ln:
        tag = etree.QName(child).localname
        if tag == "solidFill":
            out["color"] = color_of(child[0]) if len(child) else None
        elif tag == "noFill":
            out["color"] = "noFill"
        elif tag == "prstDash":
            out["dash"] = child.get("val")
    return out


def parse_effects(spPr):
    """effectLst/effectDag → 阴影/发光/3D 存在性与原始参数（不解读为审美结论）。"""
    eff = spPr.find(qn("a:effectLst")) if spPr is not None else None
    out = {}
    if eff is not None and len(eff):
        out["effectLst"] = []
        for e in eff:
            tag = etree.QName(e).localname
            params = {k: e.get(k) for k in e.attrib}
            if tag == "outerShdw":
                params["_pt"] = {
                    "blur_rad_pt": emu2pt(e.get("blurRad")),
                    "dist_pt": emu2pt(e.get("dist")),
                    "dir_deg": round(int(e.get("dir", "0")) / 60000, 1) if e.get("dir") else None,
                }
                srgb = e.find(qn("a:srgbClr"))
                if srgb is not None:
                    params["color"] = color_of(srgb)
            out["effectLst"].append({tag: params})
    sp3d = spPr.find(qn("a:sp3d")) if spPr is not None else None
    if sp3d is not None:
        out["sp3d"] = {k: sp3d.get(k) for k in sp3d.attrib} or {"present": True}
    scene3d = spPr.find(qn("a:scene3d")) if spPr is not None else None
    if scene3d is not None:
        out["scene3d"] = True
    return out or None


def parse_text(sp_xml):
    txBody = sp_xml.find(f".//{qn('p:txBody')}")
    if txBody is None:
        return None
    paras = []
    for para in txBody.findall(qn("a:p")):
        runs = []
        for run in para:
            tag = etree.QName(run).localname
            if tag not in ("r", "fld"):
                continue
            t = run.find(qn("a:t"))
            rPr = run.find(qn("a:rPr"))
            info = {"text": t.text if t is not None else ""}
            if rPr is not None:
                info["size_pt"] = round(int(rPr.get("sz", "0")) / 100, 1) or None
                info["bold"] = rPr.get("b") == "1"
                ea = rPr.find(qn("a:ea"))
                lat = rPr.find(qn("a:latin"))
                if ea is not None:
                    info["font_ea"] = ea.get("typeface")
                if lat is not None:
                    info["font_latin"] = lat.get("typeface")
                fill = rPr.find(qn("a:solidFill"))
                if fill is not None and len(fill):
                    info["color"] = color_of(fill[0])
            runs.append(info)
        if runs:
            paras.append(runs)
    return paras or None


def parse_connectors(slide_xml):
    out = []
    for cxn in slide_xml.iter(qn("p:cxnSp")):
        nv = cxn.find(f".//{qn('p:cNvCxnSpPr')}")
        st, en = nv.find(qn("a:stCxn")) if nv is not None else None, nv.find(qn("a:endCxn")) if nv is not None else None
        name_el = cxn.find(f".//{qn('p:cNvPr')}")
        out.append({
            "name": name_el.get("name") if name_el is not None else None,
            "id": name_el.get("id") if name_el is not None else None,
            "start": {"shape_id": st.get("id"), "conn_idx": st.get("idx")} if st is not None else None,
            "end": {"shape_id": en.get("id"), "conn_idx": en.get("idx")} if en is not None else None,
            "bound": st is not None and en is not None,
        })
    return out


def walk_shapes(tree_el, depth=0, prefix=""):
    """递归展开（含组），保持 Z 序顺序。"""
    result = []
    spTree = tree_el.find(qn("p:cSld") + "/" + qn("p:spTree")) if tree_el.tag == qn("p:sld") else tree_el
    for idx, sp in enumerate(list(spTree)):
        tag = etree.QName(sp).localname
        if tag not in ("sp", "pic", "graphicFrame", "cxnSp", "grpSp"):
            continue
        nv_holders = {
            "sp": "p:nvSpPr", "pic": "p:nvPicPr", "graphicFrame": "p:nvGraphicFramePr",
            "cxnSp": "p:nvCxnSpPr", "grpSp": "p:nvGrpSpPr",
        }
        nv = None
        holder = sp.find(qn(nv_holders.get(tag, "p:nvSpPr")))
        if holder is not None:
            nv = holder.find(qn("p:cNvPr"))
        xfrm = sp.find(f"{qn('p:spPr')}/{qn('a:xfrm')}")
        entry = {
            "z": idx,
            "id": nv.get("id") if nv is not None else None,
            "name": nv.get("name") if nv is not None else None,
            "type": tag,
            "depth": depth,
        }
        if xfrm is not None:
            off, ext = xfrm.find(qn("a:off")), xfrm.find(qn("a:ext"))
            if off is not None:
                entry["x_pt"], entry["y_pt"] = emu2pt(off.get("x")), emu2pt(off.get("y"))
            if ext is not None:
                entry["w_pt"], entry["h_pt"] = emu2pt(ext.get("cx")), emu2pt(ext.get("cy"))
            entry["rot_deg"] = round(int(xfrm.get("rot", "0")) / 60000, 1) if xfrm.get("rot") else 0
        spPr = sp.find(qn("p:spPr"))
        if spPr is not None:
            entry["fill"] = parse_fill(spPr)
            entry["line"] = parse_line(spPr)
            entry["effects"] = parse_effects(spPr)
        if tag == "sp":
            entry["text"] = parse_text(sp)
        result.append(entry)
        if tag == "grpSp":
            result.extend(walk_shapes(sp, depth + 1))
    return result


def master_chain(prs, slide):
    """slide → layout → master → theme 关系链 + clrMap（不默认 theme1）。"""
    layout = slide.slide_layout
    master = layout.slide_master
    theme_part = next((r.target_part for r in master.part.rels.values()
                       if "theme" in r.reltype), None)
    clrMap = dict(master.element.find(qn("p:clrMap")).attrib) \
        if master.element.find(qn("p:clrMap")) is not None else None
    return {
        "layout": {"name": layout.name, "part": layout.part.partname},
        "master": {"part": master.part.partname},
        "theme": {"part": str(theme_part.partname) if theme_part else None},
        "clrMap": clrMap,
    }


def render_pixels(src, render_dir, dpi=110):
    """LibreOffice 无头 → PDF → PNG。返回相对路径列表；失败返回原因。"""
    os.makedirs(render_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        cmd = ["soffice", "--headless", "--norestore", "--convert-to", "pdf",
               "--outdir", td, src]
        rp = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        pdfs = [f for f in os.listdir(td) if f.endswith(".pdf")]
        if not pdfs:
            return {"error": rp.stdout.strip() or rp.stderr.strip() or "no pdf produced"}
        pdf = os.path.join(td, pdfs[0])
        subprocess.run(["pdftoppm", "-png", "-r", str(dpi), pdf,
                        os.path.join(render_dir, "page")], check=True, timeout=300)
    pngs = sorted(f for f in os.listdir(render_dir) if f.endswith(".png"))
    return {"pages": pngs, "dpi": dpi, "engine": "LibreOffice 7.4 + pdftoppm"}


def probe(src, want_masters=True, render_dir=None, pages_limit=None):
    prs = Presentation(src)
    slides = list(prs.slides)
    report = {
        "tool": "wps_ooxml_probe v1.0 (Linux: python-pptx + lxml + LibreOffice)",
        "evidence_level": "E2-LO: OOXML declared values + LibreOffice render cross-check; NOT WPS-native E1",
        "source": {
            "path": os.path.abspath(src),
            "sha256": sha256_file(src),
            "bytes": os.path.getsize(src),
            "slide_count": len(slides),
            "slide_size_pt": [emu2pt(prs.slide_width), emu2pt(prs.slide_height)],
        },
        "slides": [],
    }
    for i, slide in enumerate(slides, 1):
        if pages_limit and i > pages_limit:
            break
        entry = {
            "index": i,
            "shapes": walk_shapes(slide._element),
            "connectors": parse_connectors(slide._element),
            "chain": master_chain(prs, slide) if want_masters else None,
        }
        report["slides"].append(entry)
    if want_masters:
        report["masters"] = []
        for m in prs.slide_masters:
            report["masters"].append({
                "shapes": walk_shapes(m.element),
                "layouts": [{"name": ly.name, "shapes": walk_shapes(ly.element)} for ly in m.slide_layouts],
            })
    if render_dir:
        report["render"] = render_pixels(src, render_dir)
        report["render"]["dir"] = os.path.abspath(render_dir)
    return report


def main():
    ap = argparse.ArgumentParser(description="Linux OOXML 取证探针（E2-LO）")
    ap.add_argument("source")
    ap.add_argument("--out", required=True)
    ap.add_argument("--render-dir")
    ap.add_argument("--masters", action="store_true")
    ap.add_argument("--masters-only", action="store_true")
    ap.add_argument("--pages", type=int, help="只取前 N 页")
    args = ap.parse_args()
    if not os.path.exists(args.source):
        sys.exit(f"source not found: {args.source}")
    rep = probe(args.source, want_masters=args.masters or args.masters_only,
                render_dir=args.render_dir, pages_limit=args.pages)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    n_shapes = sum(len(s["shapes"]) for s in rep["slides"])
    print(f"[E2-LO] {args.source}: {rep['source']['slide_count']} slides, "
          f"{n_shapes} shapes -> {args.out}")
    if "render" in rep and "pages" in rep.get("render", {}):
        print(f"render: {len(rep['render']['pages'])} PNG @ {args.render_dir}")


if __name__ == "__main__":
    main()
