# -*- coding: utf-8 -*-
"""三源复刻构建器（继承上轮五坑修法全部成果）
坑1 spPr全序重排 | 坑2 prst直写 | 坑3 组chOff/chExt变换链 | 坑4 连接线rot/flip回填 | 坑5 idx原值回填
新增：36页批处理、交错对照布局（p1源,p1刻,p2源,p2刻…）、id_map全量落盘、嵌入字体保留。
用法: python 三源构建器.py <源标签> <A事实json> [页码列表|all]
"""
import sys, json, shutil, io
from pathlib import Path
from lxml import etree

BASE = Path(__file__).parent.parent
SKILL_LIB = Path('/workspace/000百丽知识库/PPT交付/work/复刻_四代理_20261017/build')
sys.path.insert(0, str(SKILL_LIB))
from 源读取器 import SourceReader, A_NS
from 注入工具 import strip_style, source_style_xml, inject_multi, inject_txbody, bind_connector, _spPr

from pptx import Presentation
from pptx.util import Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
PNS = 'http://schemas.openxmlformats.org/presentationml/2006/main'

CTYPE = {'bentConnector2': MSO_CONNECTOR.ELBOW, 'bentConnector3': MSO_CONNECTOR.ELBOW,
         'bentConnector4': MSO_CONNECTOR.ELBOW, 'bentConnector5': MSO_CONNECTOR.ELBOW,
         'curvedConnector3': MSO_CONNECTOR.CURVE, 'straightConnector1': MSO_CONNECTOR.STRAIGHT,
         'line': MSO_CONNECTOR.STRAIGHT}

def set_prst(shape, prst_name, src_prst_el=None):
    el = shape._element
    prst = el.find(f'.//{{{A_NS}}}prstGeom')
    if src_prst_el is not None:
        # 坑13：整元素克隆保 avLst（adj 圆角量/箭头弯曲/图案相位全保真）
        import copy as _copy
        frag = _copy.deepcopy(src_prst_el)
        if prst is not None:
            prst.getparent().replace(prst, frag)
        return
    if prst is not None and prst_name:
        prst.set('prst', prst_name)

def build_page(sr, page_idx0, binds, tgt_slide):
    """单页全对象原生重建。binds: cxn_id → (begin_id, end_id, begin_idx, end_idx)。"""
    id_map = {}
    made = {'shape': 0, 'connector': 0, 'picture': 0, 'textbox': 0}

    def flip_rot_fix(src_sh, new_shape, geo, tfs=()):
        # 坑4：rot/flip 原值回填——仅限顶层对象；组内成员的 rot/flip 是组坐标系语义，
        # 直接复制到页面级会旋转/镜像错乱（坑8），组内只按换算后几何放置
        if tfs:
            return
        sx = src_sh._element.find(f'.//{{{A_NS}}}xfrm')
        nx = _spPr(new_shape).find(f'{{{A_NS}}}xfrm') if _spPr(new_shape) is not None else None
        if sx is not None and nx is not None:
            for attr in ('rot', 'flipH', 'flipV'):
                v = sx.get(attr)
                if v: nx.set(attr, v)

    cloned_group_members = set()
    cloned_nested_groups = set()
    # 第一遍预扫描：整组克隆的组成员 id 集合（稍后跳过独立重建）
    # 坑11：嵌套组——外层组克隆已含内层组整树；内层组不得再次克隆（双重克隆=子树重复渲染）
    def _deep_ids(grp):
        ids = set()
        for m in grp.shapes:
            ids.add(m.shape_id)
            if m.shape_type == 6:
                ids.add(m.shape_id)
                cloned_nested_groups.add(m.shape_id)
                ids |= _deep_ids(m)
        return ids
    for sh, d, p, tfs in sr.objects(page_idx0):
        if etree.QName(sh._element).localname == 'grpSp':
            if sh.shape_id in cloned_nested_groups or sh.shape_id in cloned_group_members:
                continue  # 已随外层组克隆
            cloned_group_members |= _deep_ids(sh)
    for sh, d, p, tfs in sr.objects(page_idx0):
        tag = etree.QName(sh._element).localname
        if sh.shape_id in cloned_group_members and tag != 'grpSp':
            continue  # 已随组整组克隆
        g = sr.geo(sh, tfs)
        if tag == 'grpSp':
            # 坑8 终解：组对象整组 XML 深拷贝——保留组内坐标系（组级rot/flip/缩放原样），
            # 全部成员仍为原生可编辑对象；仅重指组内 pic 的 rId 与解决 id 冲突
            import copy as _copy
            frag = _copy.deepcopy(sh._element)
            # 组内 pic 的 rId 重指（源 image part → 目标页新 part）
            for blip in frag.findall(f'.//{{{A_NS}}}blip'):
                old_rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                if not old_rid: continue
                try:
                    src_part = sh.part.related_part(old_rid)
                    new_rid = tgt_slide.part.relate_to(src_part, 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
                    blip.set('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed', new_rid)
                except Exception:
                    pass
            # id 冲突规避：组内所有 cNvPr id 若与页级已有 id 撞，统一加 100000 偏移（组内绑定引用同步）
            used = set(id_map.values()) | {2}
            inner_ids = [int(e.get('id')) for e in frag.findall(f'.//{{{PNS}}}cNvPr')]
            if any(i in used for i in inner_ids):
                shift = 100000
                for e in frag.findall(f'.//{{{PNS}}}cNvPr'):
                    e.set('id', str(int(e.get('id')) + shift))
                # 组内 stCxn/endCxn 引用同步
                for cn in frag.findall(f'.//{{{A_NS}}}stCxn') + frag.findall(f'.//{{{A_NS}}}endCxn'):
                    if cn.get('id'): cn.set('id', str(int(cn.get('id')) + shift))
            tgt_slide.shapes._spTree.append(frag)
            id_map[sh.shape_id] = int(frag.find(f'.//{{{PNS}}}cNvPr').get('id'))
            made.setdefault('group_clone', 0)
            made['group_clone'] += 1
            continue
        if tag == 'graphicFrame':
            # 坑9：表格整 graphicFrame XML 深拷贝（全 DrawingML 保真：gridCol/trHeight/合并/tcPr/文本）
            import copy as _copy
            frag = _copy.deepcopy(sh._element)
            used = set(id_map.values()) | {2}
            inner = [int(e.get('id')) for e in frag.findall(f'.//{{{PNS}}}cNvPr')]
            if any(i in used for i in inner):
                shift = 200000
                for e in frag.findall(f'.//{{{PNS}}}cNvPr'):
                    e.set('id', str(int(e.get('id')) + shift))
            tgt_slide.shapes._spTree.append(frag)
            id_map[sh.shape_id] = int(frag.find(f'.//{{{PNS}}}cNvPr').get('id'))
            made.setdefault('table_clone', 0)
            made['table_clone'] += 1
            continue
        if tag == 'pic':
            try:
                np_ = tgt_slide.shapes.add_picture(io.BytesIO(sh.image.blob),
                                                    Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
                np_.name = f'复刻_{sh.name}'
                # emf 纠偏：python-pptx 误识别为 image/x-wmf → LibreOffice 渲染空白
                try:
                    src_ct = sh.image.content_type
                    if 'emf' in (sh.image.filename or '') or 'emf' in str(getattr(sh.image, 'ext', '')):
                        src_ct = 'image/x-emf'
                    rid = np_._element.blipFill.blip.embed
                    part = tgt_slide.part.related_part(rid)
                    if src_ct == 'image/x-emf':
                        part._content_type = 'image/x-emf'
                except Exception:
                    pass
                # 坑12：pic duotone 等 blip 效果克隆——add_picture 只搬原始图，丢失 blipFill 效果链
                try:
                    src_blip = sh._element.find(f'.//{{{A_NS}}}blip')
                    new_blip = np_._element.find(f'.//{{{A_NS}}}blip')
                    if src_blip is not None and new_blip is not None:
                        import copy as _copy
                        for eff in src_blip.findall(f'{{{A_NS}}}duotone') + src_blip.findall(f'{{{A_NS}}}alphaModFix') + src_blip.findall(f'{{{A_NS}}}lumMod'):
                            new_blip.append(_copy.deepcopy(eff))
                except Exception:
                    pass
                id_map[sh.shape_id] = np_.shape_id
                made['picture'] += 1
            except Exception:
                pass
            continue
        if tag == 'cxnSp':
            prstEl = sh._element.find(f'.//{{{A_NS}}}prstGeom')
            prst = prstEl.get('prst') if prstEl is not None else 'straightConnector1'
            nc = tgt_slide.shapes.add_connector(CTYPE.get(prst, MSO_CONNECTOR.STRAIGHT),
                                                 Pt(g['x']), Pt(g['y']), Pt(g['x']+g['w']), Pt(g['y']+g['h']))
            if prstEl is not None:
                set_prst(nc, prst, prstEl)  # 坑13：连接线 prstGeom+adj 保真（bentConnector4→3 降级修复）
            nc.name = f'复刻_{sh.name}'
            strip_style(nc, source_style_xml(sh))
            inject_multi(nc, fill_xml=sr.fill_xml(sh), ln_xml=sr.ln_xml(sh))
            b, e, bidx, eidx = binds.get(sh.shape_id, (None, None, '0', '0'))
            bind_connector(nc, id_map.get(b) if b is not None else None,
                           id_map.get(e) if e is not None else None, bidx or '0', eidx or '0')
            flip_rot_fix(sh, nc, g, tfs)
            id_map[sh.shape_id] = nc.shape_id
            made['connector'] += 1
            continue
        # sp
        prstEl = sh._element.find(f'.//{{{A_NS}}}prstGeom')
        custEl = sh._element.find(f'.//{{{A_NS}}}custGeom')
        prst = prstEl.get('prst') if prstEl is not None else None
        if prst is None and custEl is None:
            ns = tgt_slide.shapes.add_textbox(Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
            made['textbox'] += 1
        else:
            ns = tgt_slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(g['x']), Pt(g['y']), Pt(g['w']), Pt(g['h']))
            if prst is not None:
                set_prst(ns, prst, prstEl)  # 坑2+13：prst 直写 + avLst 整元素保真
                made['shape'] += 1
            elif custEl is not None:
                # 坑7：custGeom 自定义几何克隆（否则被当 txBox 丢形状）
                import copy as _copy
                spPr_new = _spPr(ns)
                old_prst = spPr_new.find(f'{{{A_NS}}}prstGeom')
                if old_prst is not None: spPr_new.remove(old_prst)
                xfrm = spPr_new.find(f'{{{A_NS}}}xfrm')
                frag = _copy.deepcopy(custEl)
                if xfrm is not None: xfrm.addnext(frag)
                else: spPr_new.insert(0, frag)
                made['shape'] += 1
                made.setdefault('custgeom', 0)
                made['custgeom'] += 1
            else:
                made['shape'] += 1
        ns.name = f'复刻_{sh.name}'
        ns.rotation = g.get('rot') or 0
        strip_style(ns, source_style_xml(sh))
        inject_multi(ns, fill_xml=sr.fill_xml(sh), ln_xml=sr.ln_xml(sh),
                     effect_xml=sr.effect_xml(sh), scene3d=sr.scene3d_xml(sh))
        inject_txbody(ns, sr.body_xml(sh))
        flip_rot_fix(sh, ns, g, tfs)
        id_map[sh.shape_id] = ns.shape_id
    # 绑定二次回填遍（E1发现的P1：单遍构建的前向引用缺陷——目标晚于连线时 id_map 未就绪）
    rev = {v: int(k) for k, v in id_map.items()}
    for ns in tgt_slide.shapes:
        if ns._element.tag != qn('p:cxnSp'):
            continue
        sid = rev.get(ns.shape_id)
        if sid is None or sid not in binds:
            continue
        b, e, bidx, eidx = binds[sid]
        bind_connector(ns,
                       id_map.get(b) if b is not None else None,
                       id_map.get(e) if e is not None else None,
                       bidx or '0', eidx or '0')
    return made, id_map

def parse_binds(facts_page):
    binds = {}
    for c in facts_page.get('cxn_detail', []):
        b = (c.get('begin') or {})
        e = (c.get('end') or {})
        binds[c['cxn_id']] = (b.get('id'), e.get('id'), b.get('idx') or '0', e.get('idx') or '0')
    return binds

def main(tag, facts_path, pages_arg):
    facts = json.load(open(facts_path, encoding='utf8'))
    sr = SourceReader(str(BASE/f'evidence/{tag}_锁定.pptx'))
    out = BASE/f'build/{tag}_复刻对照稿.pptx'
    shutil.copy(BASE/f'evidence/{tag}_锁定.pptx', out)
    prs = Presentation(str(out))
    n_pages = len(list(prs.slides))
    pages = list(range(1, n_pages+1)) if pages_arg == 'all' else sorted(int(x) for x in pages_arg.split(','))
    all_maps, made_pages = {}, {}
    for pno in pages:
        pk = f'p{pno}'
        fp = facts['pages'].get(pk) or facts['pages'].get(pno)
        binds = parse_binds(fp) if fp else {}
        new_slide = prs.slides.add_slide(list(prs.slides)[pno-1].slide_layout)
        for ph in list(new_slide.shapes):
            if ph.is_placeholder:
                ph._element.getparent().remove(ph._element)
        made, id_map = build_page(sr, pno-1, binds, new_slide)
        all_maps[pk] = {'src_to_new': {str(k): v for k, v in id_map.items()}}
        made_pages[pk] = made
    # 交错对照重排：最终序 = p1源,(p1刻),p2源,(p2刻)…
    sldIdLst = prs.slides._sldIdLst
    ids = list(sldIdLst)
    new_ids = ids[n_pages:]                    # add_slide 追加序 == pages 升序
    nid_by_pno = dict(zip(pages, new_ids))
    final_order = []
    for i, sid in enumerate(ids[:n_pages], 1):
        final_order.append(sid)
        if i in nid_by_pno: final_order.append(nid_by_pno[i])
    for x in list(sldIdLst): sldIdLst.remove(x)
    for x in final_order: sldIdLst.append(x)
    for pk, made in made_pages.items(): print(f'{pk}: {made}')
    json.dump(all_maps, open(BASE/f'build/{tag}_id_maps.json','w',encoding='utf8'), ensure_ascii=False, indent=1)
    prs.save(str(out))
    import hashlib
    print(f'交付稿: {out} | SHA256 {hashlib.sha256(open(out,"rb").read()).hexdigest()[:16]}…')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'all')
