# -*- coding: utf-8 -*-
"""复刻构建·注入工具层：把源读取器提取的原始 DrawingML 注入新建原生对象。
原则（Kimi 纪律）：效果按源复原不发明；样式显式设置后删 p:style（明亮纪律）；
连接线注入 stCxn/endCxn 真绑定；文字走 txBody 保真通道。
"""
from lxml import etree
from pptx.oxml.ns import qn
from pptx.util import Pt, Emu

A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'

def _spPr(shape):
    for child in shape._element:
        if etree.QName(child).localname == 'spPr':
            return child
    return None

def strip_style(shape, src_style_xml=None):
    """复原模式样式处理：源对象有 <p:style> 则原样搬入（其 lnRef/effectRef 承载源视觉）；
    无则删除新建自带的 style（防 effectRef idx=2 渲染阴影）。"""
    el = shape._element
    st = el.find(qn('p:style'))
    if st is not None:
        el.remove(st)
    if src_style_xml:
        frag = etree.fromstring(src_style_xml)
        # style 位置：nvSpPr/spPr 之后、txBody 之前（cxnSp 同理）
        anchor = None
        for child in el:
            n = etree.QName(child).localname
            if n in ('spPr',):
                anchor = child
        if anchor is not None:
            anchor.addnext(frag)
        else:
            el.append(frag)

def source_style_xml(sh):
    """读取源对象 <p:style> 原始 XML。"""
    st = sh._element.find(qn('p:style'))
    return etree.tostring(st) if st is not None else None

def inject_xml(shape, xml_bytes):
    """把源对象的一段 DrawingML 原样注入新对象 spPr（先清同类）。
    位置：xfrm 之后；多属性按 schema 顺序统一排布见 inject_multi。"""
    if not xml_bytes: return False
    frag = etree.fromstring(xml_bytes)
    spPr = _spPr(shape)
    if spPr is None: return False
    tag = etree.QName(frag).localname
    for old in spPr.findall(f'{{{A}}}{tag}'):
        spPr.remove(old)
    xfrm = spPr.find(f'{{{A}}}xfrm')
    if xfrm is not None:
        xfrm.addnext(frag)
    else:
        spPr.insert(0, frag)
    return True

# OOXML CT_ShapeProperties 子元素 schema 顺序（几何→填充类→ln→效果→3D）
_SP_ORDER = ['xfrm','custGeom','prstGeom','noFill','solidFill','gradFill','blipFill','pattFill','grpFill','ln','effectLst','effectDag','scene3d','sp3d']

def _reorder_spPr(shape):
    """按 schema 顺序重排 spPr 全部子元素（含 xfrm/prstGeom）。"""
    spPr = _spPr(shape)
    if spPr is None: return
    frags = {}
    for child in list(spPr):
        tag = etree.QName(child).localname
        if tag in _SP_ORDER:
            frags[tag] = child
            spPr.remove(child)
    anchor = None
    for tag in _SP_ORDER:
        if tag in frags:
            if anchor is None:
                spPr.insert(0, frags[tag])
            else:
                anchor.addnext(frags[tag])
            anchor = frags[tag]

def inject_multi(shape, *, fill_xml=None, ln_xml=None, effect_xml=None, scene3d=None):
    """组合注入后统一按 schema 重排（xfrm→fill→ln→effect→scene3d）。"""
    ok = []
    if fill_xml: ok.append(inject_xml(shape, fill_xml))
    if ln_xml: ok.append(inject_xml(shape, ln_xml))
    if effect_xml:
        frag = etree.fromstring(effect_xml)
        spPr = _spPr(shape)
        if spPr is not None:
            for tag in ('effectLst','effectDag'):
                for old in spPr.findall(f'{{{A}}}{tag}'):
                    spPr.remove(old)
            spPr.append(frag); ok.append(True)
    if scene3d:
        spPr = _spPr(shape)
        if spPr is not None:
            for tag in ('scene3d','sp3d'):
                for old in spPr.findall(f'{{{A}}}{tag}'):
                    spPr.remove(old)
                if tag in scene3d:
                    spPr.append(etree.fromstring(scene3d[tag]))
            ok.append(True)
    _reorder_spPr(shape)
    return ok

def inject_txbody(shape, txbody_xml):
    """txBody 保真注入：先清空默认段落再放源 txBody（文字/字号/对齐/行距全保真）。"""
    if not txbody_xml: return False
    frag = etree.fromstring(txbody_xml)
    el = shape._element
    for old in el.findall(f'{{{P}}}txBody'):
        el.remove(old)
    # txBody 必须在 spPr 之后（sp/cxnSp schema: nvSpPr, spPr, txBody?）
    spPr = _spPr(shape)
    if spPr is not None: spPr.addnext(frag)
    else: el.append(frag)
    return True

def bind_connector(connector, begin_id, end_id, begin_idx='0', end_idx='0'):
    """真绑定：cxnSp 的 cNvCxnSpPr 注入 a:stCxn / a:endCxn。单端传 None。"""
    nv = connector._element.find(qn('p:nvCxnSpPr'))
    cp = nv.find(qn('p:cNvCxnSpPr'))
    for tag in ('a:stCxn','a:endCxn'):
        for old in cp.findall(qn(tag)):
            cp.remove(old)
    if begin_id is not None:
        st = etree.SubElement(cp, qn('a:stCxn')); st.set('id', str(begin_id)); st.set('idx', str(begin_idx))
    if end_id is not None:
        en = etree.SubElement(cp, qn('a:endCxn')); en.set('id', str(end_id)); en.set('idx', str(end_idx))

def arrow_head(connector, head=False, tail=True, size='med'):
    """尾箭头（a:tailEnd）——按源 ln 内容注入或此处补设。"""
    ln = _spPr(connector).find(f'{{{A}}}ln')
    if ln is None:
        ln = etree.SubElement(_spPr(connector), f'{{{A}}}ln')
    for tag, on in (('a:headEnd', head), ('a:tailEnd', tail)):
        for old in ln.findall(tag): ln.remove(old)
        if on:
            e = etree.SubElement(ln, tag); e.set('type','triangle'); e.set('w',size); e.set('len',size)

def set_prst(shape_el, prst_name):
    """改预设几何（如 roundRect 圆角量已含在源 spPr，重建时一般无需）。"""
    prst = shape_el.find(f'.//{{{A}}}prstGeom')
    if prst is not None:
        prst.set('prst', prst_name)
