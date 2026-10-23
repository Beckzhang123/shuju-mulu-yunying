#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""B代理独立重提：源3_锁定.pptx p14-p25 连接符绑定+全形状文本+几何。
纪律：XML绑定级证据（cxnSp stCxn/endCxn），python-pptx+lxml 直接读XML，不经A事实转手。
"""
import json, hashlib
from pptx import Presentation
from lxml import etree

SRC = "/workspace/000百丽知识库/PPT编写/000规范PPT/work_三源复刻/evidence/源3_锁定.pptx"
OUT = "/workspace/000百丽知识库/PPT编写/000规范PPT/work_三源复刻/analysis/B_源3b_cxn_reextract.json"
NS = {
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
}

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

def num(el, tag, ns={'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}):
    e = el.find(f'a:{tag}', ns)
    return None if e is None else float(e.get('val'))

# ——绝对几何：自顶向下传递 group 变换（off/ext vs chOff/chExt 含缩放）——
def walk(el, ancestors_xfrm, out, ancestors_rot=None):
    ancestors_rot = ancestors_rot or []
    tag = etree.QName(el).localname
    if tag in ('sp', 'pic', 'cxnSp', 'graphicFrame'):
        nv = el.find(f'.//{{{NS["p"]}}}cNvPr')
        if nv is None:
            nv = el.find(f'.//{{{NS["a"]}}}cNvPr')
        sid = int(nv.get('id')) if nv is not None else None
        name = nv.get('name') if nv is not None else ''
        sp_pr = el.find(f'p:spPr', NS) if tag in ('sp', 'cxnSp') else el.find(f'p:spPr', NS)
        if sp_pr is None:
            sp_pr = el.find(f'{{{NS["p"]}}}spPr')
        xfrm = sp_pr.find(f'a:xfrm', NS) if sp_pr is not None else None
        x=y=w=h=None; rot=None; flipH=None; flipV=None
        if xfrm is not None:
            off = xfrm.find(f'a:off', NS); ext = xfrm.find(f'a:ext', NS)
            if off is not None: x,y = float(off.get('x'))/12700, float(off.get('y'))/12700
            if ext is not None: w,h = float(ext.get('cx'))/12700, float(ext.get('cy'))/12700
            rot = xfrm.get('rot'); flipH = xfrm.get('flipH'); flipV = xfrm.get('flipV')
        # prstGeom
        prst = None
        pg = sp_pr.find(f'a:prstGeom', NS) if sp_pr is not None else None
        if pg is not None: prst = pg.get('prst')
        # 绝对几何：级联祖先变换
        ax, ay, aw, ah = x, y, w, h
        if ax is not None:
            for (gx, gy, gw, gh, _gid, gcx, gcy, gcw, gch) in reversed(ancestors_xfrm):
                if gcw == 0 or gch == 0:
                    continue
                sx = gw/gcw if gcw else 1.0; sy = gh/gch if gch else 1.0
                # 子坐标先归一到 child 系再映射到 group 系
                nx = (ax - gcx) * sx + gx
                ny = (ay - gcy) * sy + gy
                aw = (aw if aw is not None else 0) * sx
                ah = (ah if ah is not None else 0) * sy
                ax, ay = nx, ny
        # 文本
        text = None
        if tag in ('sp', 'cxnSp'):
            tx = el.find(f'p:txBody', NS)
            if tx is None:
                tx = el.find(f'{{{NS["p"]}}}txBody')
            if tx is not None:
                parts = []
                for t in tx.iter(f'{{{NS["a"]}}}t'):
                    parts.append(t.text or '')
                text = ''.join(parts) or None
        # cxnSp 绑定 + 箭头 + 线色
        rec = {'id': sid, 'name': name, 'kind': tag, 'prst': prst,
               'group_rot_chain': ancestors_rot,
               'x': x, 'y': y, 'w': w, 'h': h,
               'abs_x': ax, 'abs_y': ay, 'abs_w': aw, 'abs_h': ah,
               'rot': rot, 'flipH': flipH, 'flipV': flipV,
               'depth': len(ancestors_xfrm),
               'group_ids': [g[4] for g in []],
               'parent_groups': [a[4] for a in ancestors_xfrm],
               'text': text}
        if tag == 'cxnSp':
            ln = el.find(f'.//{{{NS["p"]}}}ln')
            if ln is None:
                ln = sp_pr.find(f'a:ln', NS) if sp_pr is not None else None
            head = tail = None; color = None
            if ln is not None:
                he = ln.find(f'a:headEnd', NS); te = ln.find(f'a:tailEnd', NS)
                if he is not None: head = he.get('type')
                if te is not None: tail = te.get('type')
                clr = ln.find(f'a:solidFill/a:srgbClr', NS)
                if clr is None:
                    clr = ln.find(f'a:solidFill/a:schemeClr', NS)
                if clr is not None:
                    color = clr.get('val')
                    if color and color not in ('FFFFFF',):
                        color = color.upper()
            nvsp = el.find(f'p:nvCxnSpPr', NS)
            if nvsp is None:
                nvsp = el.find(f'{{{NS["p"]}}}nvCxnSpPr')
            stCxn = endCxn = None
            if nvsp is not None:
                cpr = nvsp.find(f'p:cNvCxnSpPr', NS)
                if cpr is not None:
                    s = cpr.find(f'a:stCxn', NS); e = cpr.find(f'a:endCxn', NS)
                    if s is not None: stCxn = {'id': int(s.get('id')), 'idx': s.get('idx')}
                    if e is not None: endCxn = {'id': int(e.get('id')), 'idx': e.get('idx')}
            rec.update({'headEnd': head, 'tailEnd': tail, 'line_color': color,
                        'stCxn': stCxn, 'endCxn': endCxn})
        out.append(rec)
        return
    if tag == 'grpSp':
        nv = el.find(f'p:nvGrpSpPr/p:cNvPr', NS)
        gid = int(nv.get('id')) if nv is not None else None
        gname = nv.get('name') if nv is not None else ''
        gxf = el.find(f'p:grpSpPr/a:xfrm', NS)
        entry = None
        if gxf is not None:
            off = gxf.find(f'a:off', NS); ext = gxf.find(f'a:ext', NS)
            cho = gxf.find(f'a:chOff', NS); che = gxf.find(f'a:chExt', NS)
            if off is not None and ext is not None and cho is not None and che is not None:
                entry = (float(off.get('x'))/12700, float(off.get('y'))/12700,
                         float(ext.get('cx'))/12700, float(ext.get('cy'))/12700,
                         gid,
                         float(cho.get('x'))/12700, float(cho.get('y'))/12700,
                         float(che.get('cx'))/12700, float(che.get('cy'))/12700)
        grot = gxf.get('rot') if gxf is not None else None
        gflipH = gxf.get('flipH') if gxf is not None else None
        gflipV = gxf.get('flipV') if gxf is not None else None
        # 注意：anc 元组结构：(gx,gy,gw,gh,gid,gcx,gcy,gcw,gch) —— 组合自带rot/flip记在sidecar
        new_anc = ancestors_xfrm + ([(entry[0],entry[1],entry[2],entry[3],gid,entry[5],entry[6],entry[7],entry[8])] if entry else [])
        rot_chain = ancestors_rot + ([{'id': gid, 'rot': grot, 'flipH': gflipH, 'flipV': gflipV}] if (grot or gflipH or gflipV) else [])
        gsp = el.find(f'p:grpSpPr', NS)
        gx = gy = gw = gh = None
        if gxf is not None:
            off = gxf.find(f'a:off', NS); ext = gxf.find(f'a:ext', NS)
            if off is not None: gx,gy = float(off.get('x'))/12700, float(off.get('y'))/12700
            if ext is not None: gw,gh = float(ext.get('cx'))/12700, float(ext.get('cy'))/12700
        out.append({'id': gid, 'name': gname, 'kind': 'grpSp', 'prst': None,
                    'x': gx, 'y': gy, 'w': gw, 'h': gh,
                    'abs_x': gx, 'abs_y': gy, 'abs_w': gw, 'abs_h': gh,
                    'rot': grot, 'flipH': gflipH, 'flipV': gflipV,
                    'depth': len(ancestors_xfrm), 'parent_groups': [a[4] for a in ancestors_xfrm],
                    'text': None, 'group': True})
        for child in el:
            ctag = etree.QName(child).localname
            if ctag in ('sp', 'pic', 'cxnSp', 'graphicFrame', 'grpSp'):
                walk(child, new_anc, out, rot_chain)
        return
    for child in el:
        ctag = etree.QName(child).localname
        if ctag in ('sp', 'pic', 'cxnSp', 'graphicFrame', 'grpSp'):
            walk(child, ancestors_xfrm, out)

prs = Presentation(SRC)
result = {'source': SRC, 'source_sha256': sha256(SRC), 'pages': {}}
# slide 顺序 = prs.slides 顺序
for idx, slide in enumerate(prs.slides, start=1):
    if idx < 14 or idx > 25:
        continue
    shapes = []
    spTree = slide.shapes._spTree
    for el in spTree:
        tag = etree.QName(el).localname
        if tag in ('sp', 'pic', 'cxnSp', 'graphicFrame', 'grpSp'):
            walk(el, [], shapes, [])
    cxns = [s for s in shapes if s['kind'] == 'cxnSp']
    texts = [s for s in shapes if s.get('text')]
    pics_meta = [s for s in shapes if s['kind'] == 'pic']
    arrows_like = [s for s in shapes if s['kind'] == 'sp' and s.get('prst') and
                   ('Arrow' in s['prst'] or 'arrow' in s['prst'] or s['prst'] in ('mathPlus','plus','flowChartDelay','chevron','homePlate'))]
    result['pages'][f'p{idx}'] = {
        'slide_part': f'/ppt/slides/slide{idx}.xml',
        'shape_total': len(shapes),
        'cxns': cxns,
        'text_shapes': texts,
        'arrow_like_shapes': arrows_like,
        'pictures_meta': [{'id': p_['id'], 'name': p_['name'], 'rot': p_['rot'], 'flipH': p_['flipH'], 'flipV': p_['flipV'], 'group_rot_chain': p_['group_rot_chain'], 'parent_groups': p_['parent_groups'], 'abs_x': p_['abs_x'], 'abs_y': p_['abs_y'], 'abs_w': p_['abs_w'], 'abs_h': p_['abs_h']} for p_ in pics_meta],
    }

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=1)
print('written', OUT)
for k, v in result['pages'].items():
    st = sum(1 for c in v['cxns'] if c['stCxn'])
    en = sum(1 for c in v['cxns'] if c['endCxn'])
    bo = sum(1 for c in v['cxns'] if c['stCxn'] and c['endCxn'])
    print(f"{k}: shapes={v['shape_total']} cxnSp={len(v['cxns'])} st={st} en={en} both={bo} arrowlike={len(v['arrow_like_shapes'])} textshapes={len(v['text_shapes'])}")
