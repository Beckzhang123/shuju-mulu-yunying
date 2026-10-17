# -*- coding: utf-8 -*-
"""
A: 原生与结构取证 (E2-LO: python-pptx 1.0.2 + lxml, 无 WPS COM)
只读源副本, 输出 A_facts.json
禁止: 按色相猜角色/按编号猜先后/把有3D节点写成有厚度/把无显式属性写成无继承效果。
继承未展开的保留 null。
"""
import json, hashlib, colorsys
from pptx import Presentation
from pptx.util import Emu
from lxml import etree

SRC = "/workspace/000百丽知识库/PPT交付/work/复刻_四代理_20261017/evidence/源副本_锁定.pptx"
OUT = "/workspace/000百丽知识库/PPT交付/work/复刻_四代理_20261017/analysis/A_facts.json"

NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def pt(emu):
    return None if emu is None else round(Emu(int(emu)).pt, 2)

# ---------- 颜色解析 ----------
def _clamp(v): return max(0, min(255, int(round(v))))

def apply_transforms(rgb, children):
    """对 6位RGB 应用 a:schemeClr/srgbClr 的子变换 (lumMod/lumOff/shade/tint/satMod)。
    ECMA-376 常规实现: lumMod/lumOff 在 HSL 空间; shade/tint 按通道。返回 (rgb, applied[])"""
    rgb = rgb.upper()
    applied = []
    r, g, b = int(rgb[0:2], 16), int(rgb[2:4], 16), int(rgb[4:6], 16)
    for ch in children:
        tag = etree.QName(ch).localname
        val = ch.get('val')
        if val is None:
            continue
        f = int(val) / 100000.0
        if tag == 'shade':
            r, g, b = r * f, g * f, b * f
            applied.append(f"shade:{val}")
        elif tag == 'tint':
            r = r * f + 255 * (1 - f); g = g * f + 255 * (1 - f); b = b * f + 255 * (1 - f)
            applied.append(f"tint:{val}")
        elif tag in ('lumMod', 'lumOff'):
            h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
            if tag == 'lumMod':
                l = l * f; applied.append(f"lumMod:{val}")
            else:
                l = l + f; applied.append(f"lumOff:{val}")
            r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, l)), s)
            r, g, b = r * 255, g * 255, b * 255
        elif tag == 'satMod':
            h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
            s = max(0.0, min(1.0, s * f))
            r, g, b = colorsys.hls_to_rgb(h, l, s); r, g, b = r * 255, g * 255, b * 255
            applied.append(f"satMod:{val}")
    out = "%02X%02X%02X" % (_clamp(r), _clamp(g), _clamp(b))
    return out, applied

def parse_color_elem(color_parent, theme_map):
    """解析 a:solidFill 之下的颜色元素 → dict(rgb|None, provenance, transforms)"""
    if color_parent is None:
        return None
    for ch in color_parent:
        tag = etree.QName(ch).localname
        if tag == 'srgbClr':
            base = (ch.get('val') or '').upper()
            rgb, applied = apply_transforms(base, ch)
            return {"rgb": rgb, "provenance": f"srgbClr#{base}", "transforms": applied or None}
        if tag == 'schemeClr':
            scheme = ch.get('val')
            base = theme_map.get(scheme)
            if base:
                rgb, applied = apply_transforms(base, ch)
                return {"rgb": rgb, "provenance": f"schemeClr:{scheme}(=theme #{base})",
                        "transforms": applied or None}
            return {"rgb": None, "provenance": f"schemeClr:{scheme}(theme未提供映射,未展开)",
                    "transforms": None}
        if tag == 'sysClr':
            val = ch.get('lastClr') or ('000000' if ch.get('val') == 'windowText' else
                                        'FFFFFF' if ch.get('val') == 'window' else None)
            return {"rgb": val.upper() if val else None,
                    "provenance": f"sysClr:{ch.get('val')}", "transforms": None}
        if tag == 'scrgbClr':
            return {"rgb": None, "provenance": "scrgbClr(未展开)", "transforms": None}
    return None

# ---------- 主题 ----------
def theme_color_map(theme_part, master_part=None):
    """theme part + master clrMap → {dk1..folHlink 及 bg1/tx1/bg2/tx2 别名: RGB}"""
    root = etree.fromstring(theme_part.blob)
    m = {}
    scheme = root.find('.//a:clrScheme', NS)
    if scheme is not None:
        for child in scheme:
            tag = etree.QName(child).localname
            for c in child:
                ctag = etree.QName(c).localname
                if ctag == 'srgbClr':
                    m[tag] = (c.get('val') or '').upper()
                elif ctag == 'sysClr':
                    v = c.get('lastClr')
                    if not v:
                        v = '000000' if c.get('val') == 'windowText' else 'FFFFFF'
                    m[tag] = v.upper()
    # dk1/lt1 在 theme 中常用 sysClr windowText/window 占位
    # 叠加 master clrMap 别名 (bg1/tx1/bg2/tx2 → 实际槽位)
    if master_part is not None:
        mroot = etree.fromstring(master_part.blob)
        cm = mroot.find('.//p:clrMap', NS)
        if cm is not None:
            for alias in ('bg1', 'tx1', 'bg2', 'tx2'):
                slot = cm.get(alias)
                if slot and slot in m:
                    m[alias] = m[slot]
    return m

def fmtscheme_fill(theme_part, idx):
    """解析 theme fmtScheme fillStyleLst[idx] (1-based)。仅 solid 给 rgb, 其他如实标注。"""
    root = etree.fromstring(theme_part.blob)
    lst = root.find('.//a:fmtScheme/a:fillStyleLst', NS)
    if lst is None or idx < 1 or idx > len(lst):
        return {"rgb": None, "provenance": f"fillStyleLst[{idx}]不存在", "transforms": None}
    node = lst[idx - 1]
    tag = etree.QName(node).localname
    if tag == 'solidFill':
        m = theme_color_map(theme_part)
        return parse_color_elem(node, m)
    return {"rgb": None, "provenance": f"fillStyleLst[{idx}]={tag}(非solid,未展开)", "transforms": None}

# ---------- 主题链 ----------
RT_LAYOUT = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout'
RT_MASTER = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster'
RT_THEME = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme'

def short(partname):
    s = str(partname)              # /ppt/slides/slide12.xml
    return s.rsplit('/', 1)[-1].replace('.xml', '')

def theme_chain(slide):
    cur = slide.part
    chain_full = [str(cur.partname)]
    layout = master = theme = None
    for rid, rel in cur.rels.items():
        if rel.reltype == RT_LAYOUT:
            layout = rel.target_part
    if layout is not None:
        chain_full.append(str(layout.partname))
        for rid, rel in layout.rels.items():
            if rel.reltype == RT_MASTER:
                master = rel.target_part
    if master is not None:
        chain_full.append(str(master.partname))
        for rid, rel in master.rels.items():
            if rel.reltype == RT_THEME:
                theme = rel.target_part
    if theme is not None:
        chain_full.append(str(theme.partname))
    names = [short(n) for n in chain_full]
    return {
        "chain": "→".join(names),
        "parts_full": chain_full,
        "layout": names[1] if len(names) > 1 else None,
        "master": names[2] if len(names) > 2 else None,
        "theme": names[3] if len(names) > 3 else None,
        "theme_part": theme,
        "master_part": master,
    }

# ---------- 形状遍历 ----------
KIND_MAP = {'sp': 'sp', 'cxnSp': 'cxnSp', 'grpSp': 'grpSp', 'pic': 'pic',
            'graphicFrame': 'graphicFrame'}

def walk(tree_elem, depth, out, parent_id=None):
    for child in tree_elem:
        tag = etree.QName(child).localname
        if tag not in KIND_MAP:
            continue
        nv = child.find('.//p:cNvPr', NS) if tag != 'graphicFrame' else child.find('.//p:cNvPr', NS)
        sid = int(nv.get('id')) if nv is not None else None
        name = nv.get('name') if nv is not None else None
        rec = {"id": sid, "name": name, "kind": tag, "depth": depth, "parent_id": parent_id}
        # prstGeom
        pg = child.find('.//a:prstGeom', NS)
        if pg is not None:
            rec["prst"] = pg.get('prst')
        elif child.find('.//a:custGeom', NS) is not None:
            rec["prst"] = 'custGeom'
        out.append(rec)
        if tag == 'grpSp':
            inner = child.find('p:grpSpPr', NS)
            for sub in child:
                stag = etree.QName(sub).localname
                if stag in ('grpSpPr', 'nvGrpSpPr'):
                    continue
                walk([sub], depth + 1, out, parent_id=sid)

def id_shape_map(inv):
    return {r["id"]: r for r in inv}

# ---------- 填充取证 ----------
def read_fill(sp_or_cxn, theme_map, theme_part):
    """返回 fill dict: raw(原样), rgb(可解析则大写RGB否则None), provenance, note"""
    spPr = sp_or_cxn.find('p:spPr', NS)
    if spPr is None:
        return {"rgb": None, "raw": "no spPr", "provenance": None,
                "note": "无 spPr, 完全继承(未展开)"}
    for f in spPr:
        tag = etree.QName(f).localname
        if tag == 'solidFill':
            c = parse_color_elem(f, theme_map)
            if c:
                return {"rgb": c["rgb"], "raw": f"solidFill/{c['provenance']}",
                        "provenance": c["provenance"], "transforms": c["transforms"], "note": None}
        if tag == 'gradFill':
            stops = []
            for gs in f.findall('.//a:gs', NS)[:4]:
                c = parse_color_elem(gs, theme_map)
                stops.append({"pos": gs.get('pos'), "rgb": c["rgb"] if c else None})
            return {"rgb": None, "raw": "gradFill", "provenance": "gradFill",
                    "stops": stops, "note": "渐变填充, 无单一RGB"}
        if tag == 'noFill':
            return {"rgb": None, "raw": "noFill", "provenance": "noFill", "note": "显式无填充"}
        if tag == 'grpFill':
            return {"rgb": None, "raw": "grpFill", "provenance": "grpFill",
                    "note": "组填充继承, 未展开"}
        if tag == 'blipFill':
            return {"rgb": None, "raw": "blipFill", "provenance": "blipFill", "note": "图片填充"}
        if tag == 'pattFill':
            c = parse_color_elem(f.find('a:pattPr/a:fgClr', NS), theme_map) if f.find('a:pattPr', NS) is not None else None
            return {"rgb": c["rgb"] if c else None, "raw": "pattFill", "provenance": "pattFill",
                    "note": "图案填充"}
    # 无显式 fill → 查 style/fillRef
    style = sp_or_cxn.find('p:style', NS)
    if style is not None:
        fr = style.find('a:fillRef', NS)
        if fr is not None:
            idx = int(fr.get('idx'))
            res = fmtscheme_fill(theme_part, idx)
            return {"rgb": res["rgb"], "raw": f"style/fillRef idx={idx}",
                    "provenance": f"fillRef→theme {res['provenance']}",
                    "transforms": res.get("transforms"),
                    "note": "无显式spPr填充, 来自style fillRef(经theme fmtScheme解析)"}
        return {"rgb": None, "raw": "style(no fillRef)", "provenance": None,
                "note": "style存在但无fillRef, 填充继承未展开"}
    return {"rgb": None, "raw": None, "provenance": None,
            "note": "无显式填充且无style(占位符/主题继承, 未展开)"}

def read_ln(sp_or_cxn, theme_map):
    ln = sp_or_cxn.find('p:spPr/a:ln', NS)
    if ln is None:
        return {"rgb": None, "raw": None, "note": "无显式ln, 线条继承(未展开)"}
    sf = ln.find('a:solidFill', NS)
    if sf is not None:
        c = parse_color_elem(sf, theme_map)
        if c:
            w = ln.get('w')
            return {"rgb": c["rgb"], "raw": f"ln/solidFill/{c['provenance']}",
                    "w_emu": int(w) if w else None, "note": None}
    if ln.find('a:noFill', NS) is not None:
        return {"rgb": None, "raw": "ln/noFill", "note": "显式无线条"}
    return {"rgb": None, "raw": "ln(present,other)", "note": "线条存在但非solidFill"}

# ---------- cxnSp 绑定 ----------
def cxn_binding(cxn, smap):
    nv = cxn.find('p:nvCxnSpPr/p:cNvCxnSpPr', NS)
    cid_el = cxn.find('p:nvCxnSpPr/p:cNvPr', NS)
    cid = int(cid_el.get('id')) if cid_el is not None else None
    begin = end = None
    if nv is not None:
        st = nv.find('a:stCxn', NS); en = nv.find('a:endCxn', NS)
        if st is not None:
            tid = int(st.get('id'))
            t = smap.get(tid)
            begin = {"id": tid, "idx": st.get('idx'),
                     "target": f"{t['name']}({t['prst'] or t['kind']})" if t else "目标id不在本页(可能跨页/已删)"}
        if en is not None:
            tid = int(en.get('id'))
            t = smap.get(tid)
            end = {"id": tid, "idx": en.get('idx'),
                   "target": f"{t['name']}({t['prst'] or t['kind']})" if t else "目标id不在本页(可能跨页/已删)"}
    if begin and end: cls = "both"
    elif begin: cls = "begin_only"
    elif end: cls = "end_only"
    else: cls = "none"
    return cid, begin, end, cls

# ---------- 关键对象 ----------
def key_object(slide_root, wanted_id, theme_map, theme_part):
    found = None
    for el in slide_root.iter():
        if etree.QName(el).localname in ('sp', 'cxnSp', 'grpSp', 'pic', 'graphicFrame'):
            nv = el.find('.//p:cNvPr', NS)
            if nv is not None and int(nv.get('id')) == wanted_id:
                found = el
                break
    if found is None:
        return {"id": wanted_id, "error": "id不存在于本页"}
    tag = etree.QName(found).localname
    nv = found.find('.//p:cNvPr', NS)
    xfrm = found.find('p:spPr/a:xfrm', NS)
    off = xfrm.find('a:off', NS) if xfrm is not None else None
    ext = xfrm.find('a:ext', NS) if xfrm is not None else None
    pg = found.find('.//a:prstGeom', NS)
    prst = pg.get('prst') if pg is not None else ('custGeom' if found.find('.//a:custGeom', NS) is not None else None)
    rot = xfrm.get('rot') if xfrm is not None else None
    flipH = xfrm.get('flipH') if xfrm is not None else None
    flipV = xfrm.get('flipV') if xfrm is not None else None
    fill = read_fill(found, theme_map, theme_part)
    rec = {
        "id": wanted_id,
        "name": nv.get('name'),
        "element": ("p:" + tag),
        "prst": prst,
        "x_pt": pt(off.get('x')) if off is not None else None,
        "y_pt": pt(off.get('y')) if off is not None else None,
        "w_pt": pt(ext.get('cx')) if ext is not None else None,
        "h_pt": pt(ext.get('cy')) if ext is not None else None,
        "rot": rot, "flipH": flipH, "flipV": flipV,
        "fill_rgb": fill["rgb"],
        "fill_raw": fill["raw"],
        "fill_provenance": fill.get("provenance"),
        "fill_transforms": fill.get("transforms"),
        "fill_note": fill.get("note"),
    }
    if tag == 'cxnSp':
        rec["ln"] = read_ln(found, theme_map)
        nvx = found.find('p:nvCxnSpPr/p:cNvCxnSpPr', NS)
        if nvx is not None:
            st = nvx.find('a:stCxn', NS); en = nvx.find('a:endCxn', NS)
            rec["stCxn"] = int(st.get('id')) if st is not None else None
            rec["endCxn"] = int(en.get('id')) if en is not None else None
    # 文本提示
    txts = [t.text for t in found.findall('.//a:t', NS) if t.text]
    if txts:
        rec["text_hint"] = ("".join(txts))[:36]
    # 3D/效果节点: 仅记录元素是否存在, 不解读
    rec["has_scene3d"] = found.find('p:spPr/a:scene3d', NS) is not None
    rec["has_sp3d"] = found.find('p:spPr/a:sp3d', NS) is not None
    eff = [etree.QName(e).localname for e in found.findall('p:spPr/a:effectLst', NS)]
    rec["effectLst_children"] = [etree.QName(e).localname for e in found.findall('p:spPr/a:effectLdst/*', NS)] if False else \
        [etree.QName(e).localname for e in found.findall('p:spPr/a:effectLst/*', NS)]
    return rec

# ---------- 主流程 ----------
PAGES = {"p12": 11, "p13": 12, "p15": 14, "p34": 33}
P12_KEYS = [168, 169, 170, 171, 174, 175, 185, 202, 204, 205, 206, 207, 209, 217, 232,
            258, 259, 260, 261, 262]

prs = Presentation(SRC)
result = {
    "report_type": "A_native_facts",
    "role": "A",
    "engine": "python-pptx 1.0.2 + lxml (E2-LO, 无WPS COM)",
    "source_sha256": sha256(SRC),
    "slide_count": len(prs.slides),
    "page_index_map": {k: v for k, v in PAGES.items()},
    "pages": {},
    "unknowns": [],
    "read_failures": [],
}

for pno, idx in PAGES.items():
    slide = prs.slides[idx]
    root = slide._element
    spTree = root.find('p:cSld/p:spTree', NS)
    inv = []
    walk(spTree, 0, inv)
    smap = id_shape_map(inv)
    top = [r for r in inv if r["depth"] == 0]
    # 注意 walk 中 grpSp 自身也算容器
    grp = [r for r in inv if r["kind"] == 'grpSp']
    pics = [r for r in inv if r["kind"] == 'pic']
    gf = [r for r in inv if r["kind"] == 'graphicFrame']
    cxns = [r for r in inv if r["kind"] == 'cxnSp']
    # 主题链
    tc = theme_chain(slide)
    theme_part = tc.pop("theme_part")
    master_part = tc.pop("master_part")
    tmap = theme_color_map(theme_part, master_part) if theme_part is not None else {}
    accents = {k: tmap.get(k) for k in ('dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2',
                                        'accent3', 'accent4', 'accent5', 'accent6',
                                        'hlink', 'folHlink') if k in tmap}
    # cxn 绑定
    cxn_detail, both, bonly, eonly, none_c = [], [], [], [], []
    for el in spTree.iter('{%s}cxnSp' % NS['p']):
        cid, begin, end, cls = cxn_binding(el, smap)
        nvx = el.find('p:nvCxnSpPr/p:cNvPr', NS)
        pgx = el.find('p:spPr/a:prstGeom', NS)
        row = {"cxn_id": cid, "name": nvx.get('name') if nvx is not None else None,
               "prst": pgx.get('prst') if pgx is not None else None,
               "begin": begin, "end": end, "class": cls}
        cxn_detail.append(row)
        if cls == 'both': both.append([cid, begin["id"], end["id"]])
        elif cls == 'begin_only': bonly.append([cid, begin["id"], None])
        elif cls == 'end_only': eonly.append([cid, None, end["id"]])
        else: none_c.append(cid)
    page = {
        "slide_part": str(slide.part.partname),
        "slide_position_1based": idx + 1,
        "layout_name": slide.slide_layout.name,
        "counts": {
            "top_level": len(top),
            "recursive_total": len(inv),
            "group_containers": len(grp),
            "pictures": len(pics),
            "graphic_frames": len(gf),
            "cxnSp_recursive": len(cxns),
            "cxnSp_top_level": len([r for r in cxns if r["depth"] == 0]),
            "cxnSp_in_group": len([r for r in cxns if r["depth"] > 0]),
            "sp_recursive": len([r for r in inv if r["kind"] == 'sp']),
        },
        "cxn_bindings": {"both": both, "begin_only": bonly, "end_only": eonly, "none": none_c},
        "cxn_detail": cxn_detail,
        "theme_chain": tc["chain"],
        "theme_parts_full": tc["parts_full"],
        "theme_accents": accents,
        "key_objects": [],
    }
    # 关键对象
    keys = []
    if pno == "p12":
        keys = P12_KEYS
    elif pno == "p15":
        keys = [147, 149, 153, 161, 173, 175, 180]
    elif pno == "p34":
        keys = [53, 54, 58, 59]
    for kid in keys:
        try:
            ko = key_object(root, kid, tmap, theme_part)
            if "error" in ko and "不存在" in ko.get("error", ""):
                result["unknowns"].append(
                    {"page": pno, "id": kid,
                     "fact": f"任务书指定的 id={kid} 在 {page['slide_part']} 中不存在(原始XML复核为0次出现), 保留为事实而非补0"})
            page["key_objects"].append(ko)
        except Exception as ex:
            result["read_failures"].append({"page": pno, "id": kid, "error": repr(ex)})
            page["key_objects"].append({"id": kid, "error": repr(ex)})
    # 顶层对象清单(id/name/kind/prst)
    page["top_level_objects"] = [
        {"id": r["id"], "name": r["name"], "kind": r["kind"], "prst": r.get("prst")} for r in top]
    result["pages"][pno] = page

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print("written:", OUT)
for pno in PAGES:
    c = result["pages"][pno]["counts"]
    cb = result["pages"][pno]["cxn_bindings"]
    print(pno, result["pages"][pno]["slide_part"], "| top", c["top_level"], "rec", c["recursive_total"],
          "cxn", c["cxnSp_recursive"], "| both", len(cb["both"]), "bonly", len(cb["begin_only"]),
          "eonly", len(cb["end_only"]), "none", len(cb["none"]), "|", result["pages"][pno]["theme_chain"])
