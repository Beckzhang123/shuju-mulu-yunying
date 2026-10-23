# -*- coding: utf-8 -*-
# B_源3a_cxn_reextract.py — B代理独立重提源3_锁定.pptx p1–p13 的 cxnSp 绑定（python-pptx+lxml）
# 纪律：不依赖A的结论，从源XML独立提取 stCxn/endCxn，再与 A_源3_facts.json 的 cxn_detail 逐条对账
import json, os, hashlib
from pptx import Presentation
from lxml import etree

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(W, "evidence", "源3_锁定.pptx")
A_FACTS = os.path.join(W, "analysis", "A_源3_facts.json")
OUT = os.path.join(W, "analysis", "B_tmp_cxn_源3_p1_13.json")

NS = {
 "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
 "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def num(v):
    if v is None:
        return None
    try:
        f = float(v)
        return int(f) if f == int(f) else f
    except (TypeError, ValueError):
        return v

def emu2pt(v):
    return None if v is None else round(int(v) / 12700.0, 2)

def get_xfrm(el, tag="a:xfrm"):
    return el.find(".//p:" + tag.replace("a:", "", 1), NS) if tag.startswith("a:") else el.find(tag, NS)

def parse_xfrm(xfrm):
    """Return dict of off/ext/rot/flipH/flipV (raw child-first)."""
    if xfrm is None:
        return {}
    off = xfrm.find("a:off", NS)
    ext = xfrm.find("a:ext", NS)
    return {
        "x_emu": num(off.get("x")) if off is not None else None,
        "y_emu": num(off.get("y")) if off is not None else None,
        "w_emu": num(ext.get("cx")) if ext is not None else None,
        "h_emu": num(ext.get("cy")) if ext is not None else None,
        "rot": num(xfrm.get("rot")),
        "flipH": xfrm.get("flipH"),
        "flipV": xfrm.get("flipV"),
    }

def walk(el, depth, group_ids, out_sp, out_cxn, parent_ch_off=None, parent_ch_ext=None, parent_xfrm=None):
    """Recursive walk over spTree children. Track group coordinate mapping (child offset/ext)."""
    for child in el:
        tag = etree.QName(child).localname
        if tag == "grpSp":
            nv = child.find(".//p:nvGrpSpPr/p:cNvPr", NS)
            gid = num(nv.get("id")) if nv is not None else None
            gname = nv.get("name") if nv is not None else ""
            gx = child.find("p:grpSpPr/a:xfrm", NS)
            gxf = parse_xfrm(gx)
            ch_off = gx.find("a:chOff", NS) if gx is not None else None
            ch_ext = gx.find("a:chExt", NS) if gx is not None else None
            out_sp.append({
                "kind": "group", "id": gid, "name": gname, "depth": depth,
                "group_ids": group_ids, "xfrm": gxf,
                "child_scale": None,
            })
            walk(child.find("p:spTree", NS) if child.find("p:spTree", NS) is not None else child,
                 depth + 1, group_ids + [gid], out_sp, out_cxn)
        elif tag == "sp":
            nv = child.find("p:nvSpPr/p:cNvPr", NS)
            sid = num(nv.get("id")) if nv is not None else None
            name = nv.get("name") if nv is not None else ""
            prst_el = child.find("p:spPr/a:prstGeom", NS)
            prst = prst_el.get("prst") if prst_el is not None else None
            custgeom = child.find("p:spPr/a:custGeom", NS) is not None
            xfrm = parse_xfrm(child.find("p:spPr/a:xfrm", NS))
            texts = [t.text or "" for t in child.findall(".//a:t", NS)]
            out_sp.append({
                "kind": "sp", "id": sid, "name": name, "prst": prst, "custGeom": custgeom,
                "depth": depth, "group_ids": group_ids, "xfrm": xfrm,
                "text": "".join(texts),
            })
        elif tag == "cxnSp":
            nv = child.find("p:nvCxnSpPr/p:cNvPr", NS)
            cid = num(nv.get("id")) if nv is not None else None
            name = nv.get("name") if nv is not None else ""
            prst_el = child.find("p:spPr/a:prstGeom", NS)
            prst = prst_el.get("prst") if prst_el is not None else None
            xfrm = parse_xfrm(child.find("p:spPr/a:xfrm", NS))
            # binding: p:nvCxnSpPr/p:cNvCxnSpPr/(a:stCxn|a:endCxn)
            cnv = child.find("p:nvCxnSpPr/p:cNvCxnSpPr", NS)
            st, en = None, None
            if cnv is not None:
                e_st = cnv.find("a:stCxn", NS)
                e_en = cnv.find("a:endCxn", NS)
                if e_st is not None:
                    st = {"id": num(e_st.get("id")), "idx": num(e_st.get("idx"))}
                if e_en is not None:
                    en = {"id": num(e_en.get("id")), "idx": num(e_en.get("idx"))}
            # head/tail arrow style
            ln = child.find("p:spPr/a:ln", NS)
            head, tail = None, None
            if ln is not None:
                h = ln.find("a:headEnd", NS)
                t = ln.find("a:tailEnd", NS)
                if h is not None:
                    head = {"type": h.get("type"), "w": h.get("w"), "len": h.get("len")}
                if t is not None:
                    tail = {"type": t.get("type"), "w": t.get("w"), "len": t.get("len")}
            # line color
            fill_rgb = None
            if ln is not None:
                srgb = ln.find(".//a:solidFill/a:srgbClr", NS)
                if srgb is not None:
                    fill_rgb = srgb.get("val")
                else:
                    srgb2 = ln.find(".//a:solidFill/a:schemeClr", NS)
                    if srgb2 is not None:
                        fill_rgb = "scheme:" + (srgb2.get("val") or "")
            out_cxn.append({
                "kind": "cxnSp", "id": cid, "name": name, "prst": prst,
                "depth": depth, "group_ids": group_ids, "xfrm": xfrm,
                "stCxn": st, "endCxn": en, "headEnd": head, "tailEnd": tail,
                "line_rgb": fill_rgb,
            })
        elif tag == "pic":
            nv = child.find("p:nvPicPr/p:cNvPr", NS)
            pid = num(nv.get("id")) if nv is not None else None
            xfrm = parse_xfrm(child.find("p:spPr/a:xfrm", NS))
            out_sp.append({"kind": "pic", "id": pid, "name": nv.get("name") if nv is not None else "",
                           "depth": depth, "group_ids": group_ids, "xfrm": xfrm, "text": ""})
        elif tag == "graphicFrame":
            nv = child.find("p:nvGraphicFramePr/p:cNvPr", NS)
            gid2 = num(nv.get("id")) if nv is not None else None
            xfrm = parse_xfrm(child.find("p:xfrm", NS))
            out_sp.append({"kind": "graphicFrame", "id": gid2,
                           "name": nv.get("name") if nv is not None else "",
                           "depth": depth, "group_ids": group_ids, "xfrm": xfrm, "text": ""})

prs = Presentation(SRC)
slides = list(prs.slides)
result = {
    "report_type": "B_independent_cxn_reextract",
    "source": SRC,
    "source_sha256": sha256(SRC),
    "engine": "python-pptx %s + lxml" % (__import__("pptx").__version__),
    "slide_count": len(slides),
    "pages": {},
}

for idx in range(13):  # p1..p13
    slide = slides[idx]
    spTree = slide.shapes._spTree
    out_sp, out_cxn = [], []
    walk(spTree, 0, [], out_sp, out_cxn)
    result["pages"]["p%d" % (idx + 1)] = {
        "slide_part": "/ppt/slides/slide%d.xml" % (idx + 1),
        "shapes": out_sp,
        "cxns": out_cxn,
    }

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print("written:", OUT)
print("sha256:", result["source_sha256"])

# ============ 对账：与 A_源3_facts.json cxn_detail 逐条 ============
A = json.load(open(A_FACTS, encoding="utf-8"))
diffs = []
for i in range(1, 14):
    pk = "p%d" % i
    a_cxn = A["pages"][pk]["cxn_detail"]
    b_cxn = result["pages"][pk]["cxns"]
    a_by_id = {c["cxn_id"]: c for c in a_cxn}
    b_by_id = {c["id"]: c for c in b_cxn}
    if set(a_by_id) != set(b_by_id):
        diffs.append(f"{pk}: cxn id集合差异 A-only={sorted(set(a_by_id)-set(b_by_id))} B-only={sorted(set(b_by_id)-set(a_by_id))}")
    for cid in sorted(set(a_by_id) & set(b_by_id)):
        a, b = a_by_id[cid], b_by_id[cid]
        # begin/end binding compare — A 存 {id,idx,target} 或 null；B 存 {id,idx} 或 None。只比 id。
        a_begin_raw = a.get("begin")
        a_begin = a_begin_raw.get("id") if isinstance(a_begin_raw, dict) else a_begin_raw
        a_end_raw = a.get("end")
        a_end = a_end_raw.get("id") if isinstance(a_end_raw, dict) else a_end_raw
        b_begin = b["stCxn"]["id"] if b["stCxn"] else None
        b_end = b["endCxn"]["id"] if b["endCxn"] else None
        if a_begin != b_begin:
            diffs.append(f"{pk} cxn{cid}: begin A={a_begin} B={b_begin}")
        if a_end != b_end:
            diffs.append(f"{pk} cxn{cid}: end A={a_end} B={b_end}")
        # geometry compare (pt)
        for ka, kb in (("x_pt", "x"), ("y_pt", "y"), ("w_pt", "w"), ("h_pt", "h")):
            av, bv = a.get(ka), b["xfrm"].get(kb)
            bv_pt = emu2pt(bv) if bv is not None else None
            if av is not None and bv_pt is not None and abs(av - bv_pt) > 0.05:
                diffs.append(f"{pk} cxn{cid}: {ka} A={av} B={round(bv_pt,2)}")
        if a.get("prst") != b["prst"]:
            diffs.append(f"{pk} cxn{cid}: prst A={a.get('prst')} B={b['prst']}")

print("\n=== 对账结果（A cxn_detail vs B 独立重提）===")
total_a = sum(len(A["pages"]["p%d"%i]["cxn_detail"]) for i in range(1,14))
total_b = sum(len(result["pages"]["p%d"%i]["cxns"]) for i in range(1,14))
print(f"A cxn_detail 总条数 p1-13: {total_a}; B 重提: {total_b}")
if diffs:
    print(f"差异 {len(diffs)} 条:")
    for d in diffs:
        print(" -", d)
else:
    print("差异 0 条：B 独立重提与 A cxn_detail 逐条一致")

# ============ 绑定统计 ============
print("\n=== B 重提绑定统计 p1-13 ===")
for i in range(1, 14):
    pk = "p%d" % i
    cxns = result["pages"][pk]["cxns"]
    if not cxns:
        print(f"{pk}: 0 cxnSp")
        continue
    both = [c["id"] for c in cxns if c["stCxn"] and c["endCxn"]]
    bo = [c["id"] for c in cxns if c["stCxn"] and not c["endCxn"]]
    eo = [c["id"] for c in cxns if not c["stCxn"] and c["endCxn"]]
    no = [c["id"] for c in cxns if not c["stCxn"] and not c["endCxn"]]
    print(f"{pk}: {len(cxns)} cxnSp | both={both} begin_only={bo} end_only={eo} none={no}")
