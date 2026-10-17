# -*- coding: utf-8 -*-
"""通用复刻构建器 v2（prst 直写模式）。
改进：① 不再做 MSO_SHAPE 枚举映射——创建后把源 prst 名直写 prstGeom（覆盖全部 OOXML 预设）
     ② pic 图片迁移（源 rels 提取 blob → add_picture）
     ③ 无 prstGeom 的 sp 按 txBox 处理（add_textbox）
绑定：A_facts.cxn_detail 数据驱动；单端/无绑定原样保持（D 边证据保留）。
"""
import sys, json, shutil
from pathlib import Path
from lxml import etree
sys.path.insert(0, str(Path(__file__).parent))
from 源读取器 import SourceReader, A_NS
from 注入工具 import strip_style, source_style_xml, inject_multi, inject_txbody, bind_connector, _spPr
from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_CONNECTOR

BASE = Path(__file__).parent.parent
A = json.load(open(BASE/'analysis/A_facts.json', encoding='utf8'))
PAGE_IDX = {'p12': 11, 'p13': 12, 'p15': 14, 'p34': 33}
CTYPE = {'bentConnector2': MSO_CONNECTOR.ELBOW, 'bentConnector3': MSO_CONNECTOR.ELBOW,
         'bentConnector4': MSO_CONNECTOR.ELBOW, 'bentConnector5': MSO_CONNECTOR.ELBOW,
         'curvedConnector3': MSO_CONNECTOR.CURVE, 'straightConnector1': MSO_CONNECTOR.STRAIGHT,
         'line': MSO_CONNECTOR.STRAIGHT}

def set_prst(shape, prst_name):
    el = shape._element
    prst = el.find(f'.//{{{A_NS}}}prstGeom')
    if prst is not None and prst_name:
        prst.set('prst', prst_name)

def build_page(sr, page_key, tgt_slide):
    idx = PAGE_IDX[page_key]
    binds = {c['cxn_id']: ((c.get('begin') or {}).get('id'), (c.get('end') or {}).get('id'))
             for c in A['pages'][page_key].get('cxn_detail', [])}
    id_map = {}
    made = {'shape': 0, 'connector': 0, 'picture': 0, 'textbox': 0}

    def flip_fix(src_sh, new_shape):
        sx = src_sh._element.find(f'.//{{{A_NS}}}xfrm')
        if sx is not None and (sx.get('flipH') or sx.get('flipV')):
            nx = _spPr(new_shape).find(f'{{{A_NS}}}xfrm')
            if nx is not None:
                if sx.get('flipH'): nx.set('flipH', '1')
                if sx.get('flipV'): nx.set('flipV', '1')

    for sh, d, p, tfs in sr.objects(idx):
        tag = etree.QName(sh._element).localname
        g = sr.geo(sh, tfs)
        if tag == 'grpSp':
            continue  # 组容器视觉保真策略：成员独立重建
        if tag == 'pic':
            try:
                import io
                blob = io.BytesIO(sh.image.blob)
                np_ = tgt_slide.shapes.add_picture(blob, Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
                np_.name = f'复刻_{sh.name}'
                id_map[sh.shape_id] = np_.shape_id
                made['picture'] += 1
            except Exception as e:
                print(f'  ! pic{sh.shape_id} 迁移失败: {e}')
            continue
        if tag == 'graphicFrame':
            continue  # 四页无表格（A实测0）
        if tag == 'cxnSp':
            prstEl = sh._element.find(f'.//{{{A_NS}}}prstGeom')
            prst = prstEl.get('prst') if prstEl is not None else 'straightConnector1'
            nc = tgt_slide.shapes.add_connector(CTYPE.get(prst, MSO_CONNECTOR.STRAIGHT),
                                                 Pt(g['x']), Pt(g['y']), Pt(g['x']+g['w']), Pt(g['y']+g['h']))
            nc.name = f'复刻_{sh.name}'
            strip_style(nc, source_style_xml(sh))
            inject_multi(nc, fill_xml=sr.fill_xml(sh), ln_xml=sr.ln_xml(sh))
            b, e = binds.get(sh.shape_id, (None, None))
            bind_connector(nc, id_map.get(b) if b is not None else None,
                           id_map.get(e) if e is not None else None)
            flip_fix(sh, nc)
            id_map[sh.shape_id] = nc.shape_id
            made['connector'] += 1
            continue
        # sp：区分 txBox（无prstGeom）与预设形状
        prstEl = sh._element.find(f'.//{{{A_NS}}}prstGeom')
        prst = prstEl.get('prst') if prstEl is not None else None
        if prst is None:
            ns = tgt_slide.shapes.add_textbox(Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
            made['textbox'] += 1
        else:
            from pptx.enum.shapes import MSO_SHAPE
            ns = tgt_slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
            set_prst(ns, prst)  # prst 直写：flowChartDecision/leftBrace/rightArrow/upArrow 全支持
        ns.name = f'复刻_{sh.name}'
        ns.rotation = g.get('rot') or 0
        strip_style(ns, source_style_xml(sh))
        inject_multi(ns, fill_xml=sr.fill_xml(sh), ln_xml=sr.ln_xml(sh),
                     effect_xml=sr.effect_xml(sh), scene3d=sr.scene3d_xml(sh))
        inject_txbody(ns, sr.body_xml(sh))
        flip_fix(sh, ns)
        id_map[sh.shape_id] = ns.shape_id
        if prst is not None: made['shape'] += 1
    return made, id_map

if __name__ == '__main__':
    pages = [f'p{p}' for p in (sys.argv[1:] or ['12','13','15','34'])]
    sr = SourceReader(str(BASE/'evidence/源副本_锁定.pptx'))
    out = BASE/'build/复刻交付稿_四页对照.pptx'
    shutil.copy(BASE/'build/制作底稿_4页_字节保真.pptx', out)
    prs = Presentation(str(out))
    for pk in pages:
        src_slide = list(prs.slides)[list(PAGE_IDX).index(pk)]
        new_slide = prs.slides.add_slide(src_slide.slide_layout)
        for ph in list(new_slide.shapes):
            if ph.is_placeholder:
                ph._element.getparent().remove(ph._element)
        made, id_map = build_page(sr, pk, new_slide)
        import json as _j
        _all = {}
        _p = BASE/'build/id_maps.json'
        if _p.exists(): _all = _j.load(open(_p))
        _all[pk] = {'src_to_new': {str(k): v for k, v in id_map.items()}}
        _j.dump(_all, open(_p,'w'), ensure_ascii=False, indent=1)
        print(f'{pk}: {made}')
    prs.save(str(out))
    print('交付稿:', out)
