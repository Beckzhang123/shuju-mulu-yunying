# -*- coding: utf-8 -*-
"""
A: 原生与结构取证 — 源1_锁定.pptx (三源复刻轮, 36页全量)
方法复刻上轮: /workspace/000百丽知识库/PPT交付/work/复刻_四代理_20261017/analysis/A_facts_build.py
引擎: python-pptx 1.0.2 + lxml (E2-LO, 无 WPS COM)。源只读。
纪律: 不按色相猜角色/不按编号猜先后; 读取失败保留 null 不补 0; 继承未展开保留 null。
上轮五坑修法 → 本轮输出原值字段:
  1) 组chOff/chExt变换  → 每对象 group_xfrm_chain 原值 + abs_* 绝对几何(逐级 chOff/chExt 换算)
  2) 连接线rot          → cxn_detail.rot / key_objects.rot / special_shapes.rot (xfrm 原始属性值)
  3) prst直写           → prst 仅取对象自身 spPr 的 prstGeom/@prst (不取后代)
  4) idx原值            → cxn begin/end.idx 为原始字符串
  5) 连接线 flipH/flipV  → cxn_detail.flipH/flipV 原值
输出: W/analysis/A_源1_facts.json (ensure_ascii=False) + W/analysis/A_源1_摘要.md
"""
import json, hashlib, colorsys
from pptx import Presentation
from pptx.util import Emu
from lxml import etree

SRC = "/workspace/000百丽知识库/PPT编写/000规范PPT/work_三源复刻/evidence/源1_锁定.pptx"
W = "/workspace/000百丽知识库/PPT编写/000规范PPT/work_三源复刻"
OUT = W + "/analysis/A_源1_facts.json"
OUT_MD = W + "/analysis/A_源1_摘要.md"

NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
}

# 上轮基线 (A_facts.json, 源sha e7308e4c…): 位置→(part, top, rec, cxn, both, bonly, eonly, none)
BASELINE = {
    "p12": ("slide12.xml", 60, 62, 20, 13, 1, 1, 5),
    "p13": ("slide13.xml", 45, 47, 0, 0, 0, 0, 0),
    "p15": ("slide15.xml", 70, 70, 17, 15, 2, 0, 0),
    "p34": ("slide34.xml", 102, 122, 12, 8, 1, 0, 3),
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def pt(emu):
    return None if emu is None else round(Emu(int(emu)).pt, 2)

def ln_(t): return '{%s}%s' % (NS['p'], t)
def an_(t): return '{%s}%s' % (NS['a'], t)

# ---------- 颜色解析 (复刻上轮) ----------
def _clamp(v): return max(0, min(255, int(round(v))))

def apply_transforms(rgb, children):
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

# ---------- 主题 (复刻上轮 + 缓存) ----------
def theme_color_map(theme_part, master_part=None):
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
    if master_part is not None:
        mroot = etree.fromstring(master_part.blob)
        cm = mroot.find('.//p:clrMap', NS)
        if cm is not None:
            for alias in ('bg1', 'tx1', 'bg2', 'tx2'):
                slot = cm.get(alias)
                if slot and slot in m:
                    m[alias] = m[slot]
    return m

_fmt_cache = {}
def fmtscheme_fill(theme_part, idx):
    key = (str(theme_part.partname), idx)
    if key in _fmt_cache:
        return _fmt_cache[key]
    root = etree.fromstring(theme_part.blob)
    lst = root.find('.//a:fmtScheme/a:fillStyleLst', NS)
    if lst is None or idx < 1 or idx > len(lst):
        res = {"rgb": None, "provenance": f"fillStyleLst[{idx}]不存在", "transforms": None}
    else:
        node = lst[idx - 1]
        tag = etree.QName(node).localname
        if tag == 'solidFill':
            res = parse_color_elem(node, theme_color_map(theme_part))
        else:
            res = {"rgb": None, "provenance": f"fillStyleLst[{idx}]={tag}(非solid,未展开)", "transforms": None}
    _fmt_cache[key] = res
    return res

# ---------- 主题链 (复刻上轮) ----------
RT_LAYOUT = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout'
RT_MASTER = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster'
RT_THEME = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme'

def short(partname):
    return str(partname).rsplit('/', 1)[-1].replace('.xml', '')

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

# ---------- 遍历 (带组变换链) ----------
KIND_MAP = {'sp': 'sp', 'cxnSp': 'cxnSp', 'grpSp': 'grpSp', 'pic': 'pic',
            'graphicFrame': 'graphicFrame'}
NV_PATH = {'sp': 'p:nvSpPr/p:cNvPr', 'cxnSp': 'p:nvCxnSpPr/p:cNvPr',
           'pic': 'p:nvPicPr/p:cNvPr', 'graphicFrame': 'p:nvGraphicFramePr/p:cNvPr',
           'grpSp': 'p:nvGrpSpPr/p:cNvPr'}
XFRM_PATH = {'sp': 'p:spPr/a:xfrm', 'cxnSp': 'p:spPr/a:xfrm', 'pic': 'p:spPr/a:xfrm',
             'grpSp': 'p:grpSpPr/a:xfrm', 'graphicFrame': 'p:xfrm'}

def read_xfrm_raw(el, kind):
    """xfrm 原值: off/ext/chOff/chExt/rot/flipH/flipV 全部原始字符串, 缺省为 None"""
    x = el.find(XFRM_PATH[kind], NS)
    if x is None:
        return None
    def two(t):
        e = x.find('a:' + t, NS)
        return None if e is None else (e.get('x') or e.get('cx'), e.get('y') or e.get('cy'))
    return {"off": two('off'), "ext": two('ext'), "chOff": two('chOff'), "chExt": two('chExt'),
            "rot": x.get('rot'), "flipH": x.get('flipH'), "flipV": x.get('flipV')}

def abs_geom(xfrm_raw, gxfrms_raw):
    """逐级 chOff/chExt 变换取绝对 EMU; 任一环节缺失/除零 → None (如实不可算)"""
    if xfrm_raw is None or xfrm_raw["off"] is None or xfrm_raw["ext"] is None:
        return None
    try:
        x, y = int(xfrm_raw["off"][0]), int(xfrm_raw["off"][1])
        cx, cy = int(xfrm_raw["ext"][0]), int(xfrm_raw["ext"][1])
    except (TypeError, ValueError):
        return None
    for g in reversed(gxfrms_raw):
        if g["off"] is None or g["ext"] is None or g["chOff"] is None or g["chExt"] is None:
            return None
        try:
            ox, oy = int(g["off"][0]), int(g["off"][1])
            ex, ey = int(g["ext"][0]), int(g["ext"][1])
            chx, chy = int(g["chOff"][0]), int(g["chOff"][1])
            cex, cey = int(g["chExt"][0]), int(g["chExt"][1])
        except (TypeError, ValueError):
            return None
        if cex == 0 or cey == 0:
            return None
        sx, sy = ex / cex, ey / cey
        x = ox + (x - chx) * sx
        y = oy + (y - chy) * sy
        cx = cx * sx; cy = cy * sy
    return x, y, cx, cy

def own_prst(el, kind):
    if kind not in ('sp', 'cxnSp', 'pic'):
        return None
    spPr = el.find('p:spPr', NS)
    if spPr is None:
        return None
    pg = spPr.find('a:prstGeom', NS)
    if pg is not None:
        return pg.get('prst')
    if spPr.find('a:custGeom', NS) is not None:
        return 'custGeom'
    return None

def walk_full(children, depth, out, parent_id, gxfrms_raw, gx_ids):
    for child in children:
        tag = etree.QName(child).localname
        if tag not in KIND_MAP:
            continue
        nv = child.find(NV_PATH[tag], NS)
        sid = int(nv.get('id')) if nv is not None else None
        name = nv.get('name') if nv is not None else None
        xraw = read_xfrm_raw(child, tag)
        ab = abs_geom(xraw, gxfrms_raw)
        rec = {
            "id": sid, "name": name, "kind": tag, "depth": depth, "parent_id": parent_id,
            "prst": own_prst(child, tag),
            "xfrm_raw": xraw,
            "group_ids": list(gx_ids),
            "group_xfrm_chain": [dict(g) for g in gxfrms_raw],
            "x_pt": pt(xraw["off"][0]) if xraw and xraw["off"] else None,
            "y_pt": pt(xraw["off"][1]) if xraw and xraw["off"] else None,
            "w_pt": pt(xraw["ext"][0]) if xraw and xraw["ext"] else None,
            "h_pt": pt(xraw["ext"][1]) if xraw and xraw["ext"] else None,
            "abs_x_pt": pt(ab[0]) if ab else None,
            "abs_y_pt": pt(ab[1]) if ab else None,
            "abs_w_pt": pt(ab[2]) if ab else None,
            "abs_h_pt": pt(ab[3]) if ab else None,
            "rot": xraw["rot"] if xraw else None,
            "flipH": xraw["flipH"] if xraw else None,
            "flipV": xraw["flipV"] if xraw else None,
        }
        out.append(rec)
        out[-1]["__el"] = child  # 内部用, 序列化前剔除
        if tag == 'grpSp':
            ng = dict(xraw) if xraw else {"off": None, "ext": None, "chOff": None, "chExt": None,
                                          "rot": None, "flipH": None, "flipV": None}
            subs = [sub for sub in child
                    if etree.QName(sub).localname not in ('grpSpPr', 'nvGrpSpPr')]
            walk_full(subs, depth + 1, out, sid, gxfrms_raw + [ng], gx_ids + [sid])

# ---------- 填充/线条 (复刻上轮) ----------
def read_fill(sp_or_cxn, theme_map, theme_part):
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
            c = parse_color_elem(f.find('a:pattPr/a:fgClr', NS), theme_map) if f.find('a:pattPr/a:fgClr', NS) is not None else None
            return {"rgb": c["rgb"] if c else None, "raw": "pattFill", "provenance": "pattFill",
                    "note": "图案填充"}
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

# ---------- cxnSp 绑定 (idx 原值) ----------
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

# ---------- 对象详情 (关键对象/特殊形状共用) ----------
def build_detail(rec, theme_map, theme_part, slide_part):
    el = rec["__el"]
    kind = rec["kind"]
    prstGeom = el.find('p:spPr/a:prstGeom', NS) if kind in ('sp', 'cxnSp', 'pic') else None
    adj = None
    if prstGeom is not None:
        av = prstGeom.find('a:avLst', NS)
        if av is not None:
            adj = [{"name": gd.get('name'), "fmla": gd.get('fmla')} for gd in av.findall('a:gd', NS)]
    fill = None
    if kind == 'pic':
        blip = el.find('p:blipFill/a:blip', NS)
        embed = blip.get('{%s}embed' % NS['r']) if blip is not None else None
        fill = {"rgb": None, "raw": "pic/blipFill", "provenance": "blipFill",
                "note": "图片填充", "embed_rid": embed}
    else:
        fill = read_fill(el, theme_map, theme_part)
    d = {
        "id": rec["id"], "name": rec["name"], "element": "p:" + kind, "prst": rec["prst"],
        "x_pt": rec["x_pt"], "y_pt": rec["y_pt"], "w_pt": rec["w_pt"], "h_pt": rec["h_pt"],
        "abs_x_pt": rec["abs_x_pt"], "abs_y_pt": rec["abs_y_pt"],
        "abs_w_pt": rec["abs_w_pt"], "abs_h_pt": rec["abs_h_pt"],
        "rot": rec["rot"], "flipH": rec["flipH"], "flipV": rec["flipV"],
        "group_ids": rec["group_ids"], "group_xfrm_chain": rec["group_xfrm_chain"],
        "adj": adj,
        "fill_rgb": fill["rgb"], "fill_raw": fill["raw"],
        "fill_provenance": fill.get("provenance"), "fill_transforms": fill.get("transforms"),
        "fill_note": fill.get("note"),
        "ln": read_ln(el, theme_map) if kind != 'graphicFrame' else None,
    }
    if kind == 'cxnSp':
        _, begin, end, cls = cxn_binding(el, {})
        d["stCxn"] = ({"id": begin["id"], "idx": begin["idx"]} if begin else None)
        d["endCxn"] = ({"id": end["id"], "idx": end["idx"]} if end else None)
        d["binding_class"] = cls
    if kind == 'graphicFrame':
        gd = el.find('a:graphic/a:graphicData', NS)
        uri = gd.get('uri') if gd is not None else None
        d["graphic_uri"] = (uri.rsplit('/', 1)[-1].rsplit('.', 1)[-1] if uri else None)
    txts = [t.text for t in el.findall('.//a:t', NS) if t.text]
    if txts:
        d["text_hint"] = ("".join(txts))[:36]
    spPr = el.find('p:spPr', NS)
    d["has_scene3d"] = spPr is not None and spPr.find('a:scene3d', NS) is not None
    d["has_sp3d"] = spPr is not None and spPr.find('a:sp3d', NS) is not None
    sp3d = spPr.find('a:sp3d', NS) if spPr is not None else None
    d["sp3d_attrs"] = dict(sp3d.attrib) if sp3d is not None else None
    eff = spPr.find('a:effectLst', NS) if spPr is not None else None
    d["effectLst_children"] = [etree.QName(c).localname for c in eff] if eff is not None else []
    d["effectLst_detail"] = ([{"tag": etree.QName(c).localname, "attrs": dict(c.attrib)}
                              for c in eff] if eff is not None else None)
    return d

# ---------- 图片 ----------
def picture_detail(rec, slide_part):
    el = rec["__el"]
    d = {k: rec[k] for k in ("id", "name", "x_pt", "y_pt", "w_pt", "h_pt",
                             "abs_x_pt", "abs_y_pt", "abs_w_pt", "abs_h_pt",
                             "rot", "flipH", "flipV", "group_ids")}
    blip = el.find('p:blipFill/a:blip', NS)
    embed = blip.get('{%s}embed' % NS['r']) if blip is not None else None
    d["embed_rid"] = embed
    d["media_part"] = d["content_type"] = d["ext"] = None
    d["blob_bytes"] = None; d["px_w"] = d["px_h"] = None; d["error"] = None
    if embed:
        try:
            part = slide_part.rels[embed].target_part
            d["media_part"] = str(part.partname)
            d["content_type"] = part.content_type
            d["blob_bytes"] = len(part.blob)
            d["ext"] = str(part.partname).rsplit('.', 1)[-1].lower()
            try:
                img = part.image
                d["px_w"], d["px_h"] = img.size
            except Exception:
                pass
        except Exception as ex:
            d["error"] = repr(ex)
    return d

# ---------- 主流程 ----------
prs = Presentation(SRC)

# 1) 页序映射: presentation.xml sldIdLst → rels → slide part (不假设同名)
pres_el = prs.part._element
sldIdLst = pres_el.find('p:sldIdLst', NS)
page_order_map = []
for pos, sldId in enumerate(sldIdLst, 1):
    rid = sldId.get('{%s}id' % NS['r'])
    rel = prs.part.rels[rid]
    page_order_map.append({
        "position": pos, "sldId": sldId.get('id'), "rid": rid,
        "slide_part": str(rel.target_part.partname),
    })
assert len(page_order_map) == len(prs.slides), "sldIdLst 数与 slides 数不一致"

result = {
    "report_type": "A_native_facts",
    "role": "A",
    "source_label": "源1_锁定.pptx",
    "engine": "python-pptx 1.0.2 + lxml (E2-LO, 无WPS COM)",
    "source_sha256": sha256(SRC),
    "slide_count": len(prs.slides),
    "page_order_map": page_order_map,
    "pages": {},
    "source_summary": {},
    "unknowns": [],
    "read_failures": [],
}

prst_combined, prst_sp, prst_cxn = {}, {}, {}
custGeom_total = 0; no_prst_total = 0
font_hist = {}; runs_without_sz = 0; fld_with_sz = 0
theme_dist = {}; chain_dist = {}; layout_usage = {}
totals = {"top_level": 0, "recursive_total": 0, "group_containers": 0, "pictures": 0,
          "graphic_frames": 0, "cxnSp_recursive": 0, "cxnSp_top_level": 0, "cxnSp_in_group": 0,
          "sp_recursive": 0}
bind_totals = {"both": 0, "begin_only": 0, "end_only": 0, "none": 0}

for idx, slide in enumerate(prs.slides):
    pno = "p%d" % (idx + 1)
    pm = page_order_map[idx]
    root = slide._element
    spTree = root.find('p:cSld/p:spTree', NS)
    inv = []
    walk_full(spTree, 0, inv, None, [], [])
    smap = {r["id"]: r for r in inv}
    top = [r for r in inv if r["depth"] == 0]
    grp = [r for r in inv if r["kind"] == 'grpSp']
    pics = [r for r in inv if r["kind"] == 'pic']
    gf = [r for r in inv if r["kind"] == 'graphicFrame']
    cxns = [r for r in inv if r["kind"] == 'cxnSp']

    tc = theme_chain(slide)
    theme_part = tc.pop("theme_part"); master_part = tc.pop("master_part")
    tmap = theme_color_map(theme_part, master_part) if theme_part is not None else {}
    accents = {k: tmap.get(k) for k in ('bg1', 'tx1', 'bg2', 'tx2', 'dk1', 'lt1', 'dk2', 'lt2',
                                        'accent1', 'accent2', 'accent3', 'accent4',
                                        'accent5', 'accent6', 'hlink', 'folHlink') if k in tmap}
    th_key = tc["theme"]
    theme_dist.setdefault(th_key, {"pages": [], "palette": accents,
                                   "parts_full": tc["parts_full"][-1] if tc["parts_full"] else None})
    theme_dist[th_key]["pages"].append(pno)
    chain_dist.setdefault(tc["chain"], []).append(pno)
    lay_key = tc["layout"] or "?"
    layout_usage.setdefault(lay_key, []).append(pno)

    # cxn 详情 (含 rot/flipH/flipV/stCxn/endCxn idx 原值)
    cxn_detail, both, bonly, eonly, none_c = [], [], [], [], []
    for r in cxns:
        el = r["__el"]
        cid, begin, end, cls = cxn_binding(el, smap)
        row = {"cxn_id": cid, "name": r["name"], "prst": r["prst"],
               "begin": begin, "end": end, "class": cls,
               "rot": r["rot"], "flipH": r["flipH"], "flipV": r["flipV"],
               "x_pt": r["x_pt"], "y_pt": r["y_pt"], "w_pt": r["w_pt"], "h_pt": r["h_pt"],
               "abs_x_pt": r["abs_x_pt"], "abs_y_pt": r["abs_y_pt"],
               "abs_w_pt": r["abs_w_pt"], "abs_h_pt": r["abs_h_pt"],
               "depth": r["depth"], "in_group": r["depth"] > 0, "group_ids": r["group_ids"]}
        cxn_detail.append(row)
        if cls == 'both': both.append([cid, begin["id"], end["id"]])
        elif cls == 'begin_only': bonly.append([cid, begin["id"], None])
        elif cls == 'end_only': eonly.append([cid, None, end["id"]])
        else: none_c.append(cid)
        bind_totals[cls] += 1

    # prst 统计
    for r in inv:
        pv = r["prst"]
        if pv is None:
            no_prst_total += 1
        else:
            prst_combined[pv] = prst_combined.get(pv, 0) + 1
            if pv == 'custGeom':
                custGeom_total += 1
            if r["kind"] == 'sp':
                prst_sp[pv] = prst_sp.get(pv, 0) + 1
            elif r["kind"] == 'cxnSp':
                prst_cxn[pv] = prst_cxn.get(pv, 0) + 1

    # 字号直方图 (a:r/a:rPr@sz, 百分之一点→pt; 无sz=继承, 单独计)
    for rr in root.iter(an_('r')):
        rPr = rr.find('a:rPr', NS)
        if rPr is not None and rPr.get('sz') is not None:
            k = "%.1f" % (int(rPr.get('sz')) / 100.0)
            font_hist[k] = font_hist.get(k, 0) + 1
        else:
            runs_without_sz += 1
    for rr in root.iter(an_('fld')):
        rPr = rr.find('a:rPr', NS)
        if rPr is not None and rPr.get('sz') is not None:
            fld_with_sz += 1

    # 视觉主体 top8: 面积×填充非白权重 (sp/pic/graphicFrame; 面积用绝对几何)
    fill_cache = {}
    def weight(rec_):
        if rec_["id"] not in fill_cache:
            try:
                fill_cache[rec_["id"]] = read_fill(rec_["__el"], tmap, theme_part) \
                    if rec_["kind"] != 'pic' else {"rgb": None}
            except Exception:
                fill_cache[rec_["id"]] = {"rgb": None}
        frgb = fill_cache[rec_["id"]].get("rgb")
        return 2.0 if (frgb and frgb != "FFFFFF") else 1.0
    cands = [r for r in inv if r["kind"] in ('sp', 'pic', 'graphicFrame')]
    scored = []
    for r in cands:
        area = (r["abs_w_pt"] or 0) * (r["abs_h_pt"] or 0)
        scored.append((area * weight(r), area, -r["depth"], r["id"], r))
    scored.sort(key=lambda t: (-t[0], -t[1], t[2], t[3]))
    top8 = [t[4] for t in scored[:8]]

    # 特殊形状: prst 非 rect/roundRect (全量, 含 cxnSp)
    special = [r for r in inv if r["prst"] is not None and r["prst"] not in ('rect', 'roundRect')]

    page = {
        "slide_part": pm["slide_part"],
        "slide_position_1based": idx + 1,
        "sldId": pm["sldId"], "rid": pm["rid"],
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
            "sp_top_level": len([r for r in inv if r["kind"] == 'sp' and r["depth"] == 0]),
            "sp_in_group": len([r for r in inv if r["kind"] == 'sp' and r["depth"] > 0]),
            "special_prst_recursive": len(special),
        },
        "cxn_bindings": {"both": both, "begin_only": bonly, "end_only": eonly, "none": none_c},
        "cxn_detail": cxn_detail,
        "theme_chain": tc["chain"],
        "theme_parts_full": tc["parts_full"],
        "theme_accents": accents,
        "key_objects": [],
        "key_objects_ranking_rule": "score=abs面积(pt²)×(填充解析RGB且≠FFFFFF→2, 否则1); 仅sp/pic/graphicFrame; 取前8",
        "special_shapes": [],
        "pictures": [],
        "top_level_objects": [
            {"id": r["id"], "name": r["name"], "kind": r["kind"], "prst": r.get("prst")}
            for r in top],
    }
    for r in top8:
        try:
            page["key_objects"].append(build_detail(r, tmap, theme_part, slide.part))
        except Exception as ex:
            result["read_failures"].append({"page": pno, "id": r["id"], "error": repr(ex)})
            page["key_objects"].append({"id": r["id"], "error": repr(ex)})
    for r in special:
        try:
            page["special_shapes"].append(build_detail(r, tmap, theme_part, slide.part))
        except Exception as ex:
            result["read_failures"].append({"page": pno, "id": r["id"], "error": repr(ex)})
    for r in pics:
        try:
            page["pictures"].append(picture_detail(r, slide.part))
        except Exception as ex:
            result["read_failures"].append({"page": pno, "id": r["id"], "error": repr(ex)})
    for k in totals:
        totals[k] += page["counts"][k]
    result["pages"][pno] = page

# 剔除内部元素引用
for pg in result["pages"].values():
    pass  # inv 未序列化, 无需处理

result["source_summary"] = {
    "theme_distribution": theme_dist,
    "theme_chain_distribution": chain_dist,
    "layout_usage": layout_usage,
    "prst_stats": {"combined": prst_combined, "sp": prst_sp, "cxnSp": prst_cxn,
                   "custGeom_total": custGeom_total, "objects_without_prst": no_prst_total},
    "font_size_histogram_pt": dict(sorted(font_hist.items(), key=lambda kv: float(kv[0]))),
    "runs_with_sz_total": sum(font_hist.values()),
    "runs_without_sz_inherited": runs_without_sz,
    "fld_runs_with_sz": fld_with_sz,
    "binding_totals": bind_totals,
    "totals": totals,
}

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print("written:", OUT)

# ---------- 控制台总表 + 对账 ----------
print("\n=== 36页计数总表 ===")
print("p | part | top rec grp pic gf | cxn(t/g) | B b e n")
for i in range(1, 38):
    pno = "p%d" % i
    if pno not in result["pages"]:
        break
    pg = result["pages"][pno]; c = pg["counts"]; b = pg["cxn_bindings"]
    print("%s | %s | %d %d %d %d %d | %d(%d/%d) | %d %d %d %d" % (
        pno, pg["slide_part"].rsplit('/', 1)[-1], c["top_level"], c["recursive_total"],
        c["group_containers"], c["pictures"], c["graphic_frames"],
        c["cxnSp_recursive"], c["cxnSp_top_level"], c["cxnSp_in_group"],
        len(b["both"]), len(b["begin_only"]), len(b["end_only"]), len(b["none"])))
print("\ntotals:", json.dumps(totals, ensure_ascii=False))
print("bindings:", json.dumps(bind_totals, ensure_ascii=False))
print("themes:", {k: len(v["pages"]) for k, v in theme_dist.items()})
print("chains:", {k: len(v) for k, v in chain_dist.items()})
print("\n=== 对账 (上轮 e7308e4c… vs 本轮 f178466b…) ===")
for pno, (part, top, rec, cxn, B, bo, eo, nn) in BASELINE.items():
    pg = result["pages"].get(pno)
    if pg is None:
        print(pno, "本轮缺失!"); continue
    c = pg["counts"]; b = pg["cxn_bindings"]
    same_part = pg["slide_part"].rsplit('/', 1)[-1] == part
    def cmp3(name, a, b_):
        return "%s %s%s" % (name, a, "=✓" if a == b_ else "→%sΔ" % b_)
    print(pno, cmp3("part", part, pg["slide_part"].rsplit('/', 1)[-1] if not same_part else part),
          "|", cmp3("top", top, c["top_level"]), cmp3("rec", rec, c["recursive_total"]),
          cmp3("cxn", cxn, c["cxnSp_recursive"]),
          "| B %d→%d b %d→%d e %d→%d n %d→%d" % (B, len(b["both"]), bo, len(b["begin_only"]),
                                                  eo, len(b["end_only"]), nn, len(b["none"])))
