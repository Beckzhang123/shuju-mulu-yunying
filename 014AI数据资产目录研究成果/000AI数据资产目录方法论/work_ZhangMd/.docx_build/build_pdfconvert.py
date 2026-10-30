# -*- coding: utf-8 -*-
"""单研究报告 word 生成器（百丽规范格式）——参数化复用版"""
import os, re, shutil, subprocess, sys, zipfile
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(tag): return f'{{{W}}}{tag}'
XMLSPACE = '{http://www.w3.org/XML/1998/namespace}space'
SRC_TPL = '/tmp/spec_v2'
USER = os.environ.get('JAVIS_LOGIN_USERNAME', '张北海')

def build(md_path, out_path, cover_project, cover_sub, doc_no, doc_title, doc_content,
          header_text, versions, dists, intro_text):
    BUILD = '/tmp/one_docx_build'
    if os.path.exists(BUILD): shutil.rmtree(BUILD)
    shutil.copytree(SRC_TPL, BUILD)
    doc_path = os.path.join(BUILD, 'word', 'document.xml')
    tree = etree.parse(doc_path)
    body = tree.getroot().find(q('body'))
    children = list(body)

    def replace_para(p, old, new):
        for t in p.findall(f'.//{q("t")}'):
            if t.text and old in t.text:
                t.text = t.text.replace(old, new); return True
        return False

    replace_para(children[1], '百丽大数据平台', cover_project)
    replace_para(children[2], '数据开发规范', cover_sub)
    p8 = children[8]; runs = p8.findall(q('r'))
    if runs:
        proto = runs[0].find(q('rPr'))
        for r in runs: p8.remove(r)
        nr = etree.Element(q('r'))
        if proto is not None: nr.append(etree.fromstring(etree.tostring(proto)))
        t = etree.SubElement(nr, q('t')); t.text = '二零二八年十月'.replace('八','六')
        p8.append(nr)

    def runs_from(text, size=18, mono=False):
        out = []
        for j, seg in enumerate(re.split(r'\*\*', text)):
            if not seg: continue
            r = etree.Element(q('r')); rPr = etree.SubElement(r, q('rPr'))
            if j % 2 == 1: etree.SubElement(rPr, q('b'))
            rf = etree.SubElement(rPr, q('rFonts'))
            fname = 'Consolas' if mono else '微软雅黑'
            rf.set(q('ascii'), fname); rf.set(q('eastAsia'), '微软雅黑'); rf.set(q('hAnsi'), fname)
            for tag in ('sz','szCs'):
                e = etree.SubElement(rPr, q(tag)); e.set(q('val'), str(size))
            t = etree.SubElement(r, q('t')); t.set(XMLSPACE, 'preserve'); t.text = seg
            out.append(r)
        return out

    def make_para(text, style=None, size=18, after=40, mono=False, shade=None, indent=None, line=260):
        p = etree.Element(q('p')); pPr = etree.SubElement(p, q('pPr'))
        if style:
            st = etree.SubElement(pPr, q('pStyle')); st.set(q('val'), style)
        if shade:
            sh = etree.SubElement(pPr, q('shd')); sh.set(q('val'),'clear'); sh.set(q('fill'), shade)
        if indent:
            ind = etree.SubElement(pPr, q('ind')); ind.set(q('left'), str(indent))
        sp = etree.SubElement(pPr, q('spacing')); sp.set(q('after'), str(after)); sp.set(q('line'), str(line)); sp.set(q('lineRule'),'auto')
        for r in runs_from(text, size=size, mono=mono): p.append(r)
        return p

    def clean(s):
        s = s.replace('\\[','[').replace('\\]',']').replace('|','/').replace('{JAVIS_LOGIN_USERNAME}', USER)
        return s.strip()

    def make_cell(text, width, size=18, bold=False, shade=None, align=None):
        tc = etree.Element(q('tc')); tcPr = etree.SubElement(tc, q('tcPr'))
        tcW = etree.SubElement(tcPr, q('tcW')); tcW.set(q('w'), str(width)); tcW.set(q('type'),'dxa')
        if shade:
            shd = etree.SubElement(tcPr, q('shd')); shd.set(q('val'),'clear'); shd.set(q('color'),'auto'); shd.set(q('fill'), shade)
        va = etree.SubElement(tcPr, q('vAlign')); va.set(q('val'),'center')
        p = etree.SubElement(tc, q('p')); pPr = etree.SubElement(p, q('pPr'))
        if align:
            jc = etree.SubElement(pPr, q('jc')); jc.set(q('val'), align)
        sp = etree.SubElement(pPr, q('spacing')); sp.set(q('after'),'20'); sp.set(q('line'),'240'); sp.set(q('lineRule'),'auto')
        for r in runs_from(clean(text), size=size):
            if bold:
                rPr = r.find(q('rPr'))
                if rPr is None:
                    rPr = etree.Element(q('rPr')); r.insert(0, rPr)
                if rPr.find(q('b')) is None: etree.SubElement(rPr, q('b'))
            p.append(r)
        return tc

    def widths_for(rows):
        n = max(len(r) for r in rows); TOTAL = 9360
        if n == 2: return [1900, 7460]
        if n == 3: return [1700, 2100, 5560]
        if n == 4: return [1180, 1800, 3500, 2880]
        header = rows[0] + (rows[1] if len(rows)>1 else [])
        lens = [max(len(clean(header[ci])) if ci < len(header) else 0, 4) for ci in range(n)]
        s = sum(lens)
        ws = [max(int(TOTAL*0.08), int(TOTAL*L/s)) for L in lens]
        k = TOTAL/sum(ws)
        return [int(w*k) for w in ws]

    def make_table(rows):
        n = max(len(r) for r in rows); widths = widths_for(rows)
        size = 16 if n >= 7 else (17 if n >= 5 else 18)
        tbl = etree.Element(q('tbl')); tblPr = etree.SubElement(tbl, q('tblPr'))
        st = etree.SubElement(tblPr, q('tblStyle')); st.set(q('val'),'17')
        tw = etree.SubElement(tblPr, q('tblW')); tw.set(q('w'),'5000'); tw.set(q('type'),'pct')
        borders = etree.SubElement(tblPr, q('tblBorders'))
        for edge in ('top','left','bottom','right','insideH','insideV'):
            b = etree.SubElement(borders, q(edge)); b.set(q('val'),'single'); b.set(q('sz'),'4'); b.set(q('space'),'0'); b.set(q('color'),'7F7F7F')
        look = etree.SubElement(tblPr, q('tblLook')); look.set(q('firstRow'),'1'); look.set(q('noHBand'),'0'); look.set(q('noVBand'),'1')
        grid = etree.SubElement(tbl, q('tblGrid'))
        for wd in widths:
            gc = etree.SubElement(grid, q('gridCol')); gc.set(q('w'), str(wd))
        for ri, row in enumerate(rows):
            tr = etree.SubElement(tbl, q('tr')); trPr = etree.SubElement(tr, q('trPr'))
            if ri == 0: etree.SubElement(trPr, q('tblHeader'))
            th = etree.SubElement(trPr, q('trHeight')); th.set(q('val'),'320'); th.set(q('hRule'),'atLeast')
            for ci in range(n):
                txt = row[ci] if ci < len(row) else ''
                hdr = (ri == 0)
                tr.append(make_cell(txt, widths[ci], size=size, bold=hdr or (ci==0 and n<=3),
                                    shade='E2EFDA' if hdr else None, align='center' if hdr else None))
        return tbl

    def rewrite(tbl, vals, clear_rows=None):
        for tr in tbl.findall(q('tr')):
            th = tr.find(f'{q("trPr")}/{q("trHeight")}')
            if th is not None: th.set(q('hRule'),'atLeast')
        for ri, tr in enumerate(tbl.findall(q('tr'))):
            tcs = tr.findall(q('tc'))
            if clear_rows and ri in clear_rows:
                for tc in tcs:
                    for t in tc.findall(f'.//{q("t")}'): t.text = ''
            for ci, tc in enumerate(tcs):
                new = vals.get(ri, {}).get(ci)
                if new is None: continue
                p = tc.find(q('p'))
                for r in p.findall(q('r')): p.remove(r)
                for r in runs_from(new, size=18): p.append(r)

    rewrite(children[12], {0:{1:doc_no}, 1:{1:doc_title}, 2:{1:cover_project}, 3:{1:doc_content}})
    vr = {i+1: {0:d[0],1:d[1],2:d[2],3:d[3]} for i,d in enumerate(versions)}
    clear = list(range(len(versions)+1, 8))
    rewrite(children[15], vr, clear_rows=clear)
    rewrite(children[18], {'clear_rows':[1,2,3]})
    rewrite(children[21], dists, clear_rows=[2,3])

    for ch in children[23:-1]: body.remove(ch)
    sdt = children[22]; content = sdt.find(q('sdtContent'))
    sdt_ps = content.findall(q('p'))
    for p in sdt_ps[2:-1]: content.remove(p)

    anchor = body.find(q('sectPr')); idx = list(body).index(anchor)
    def add(el):
        nonlocal idx
        body.insert(idx, el); idx += 1

    # 图片资源注册
    import glob as _glob
    img_files = sorted(_glob.glob('/tmp/pdf_imgs/img_*.png'))
    img_map = {}   # 路径 -> (rId, 文件名, emu_w, emu_h)
    rels_path = os.path.join(BUILD, 'word', '_rels', 'document.xml.rels')
    rtree = etree.parse(rels_path)
    rroot = rtree.getroot()
    RNS = 'http://schemas.openxmlformats.org/package/2006/relationships'
    rids = [int(rel.get('Id')[3:]) for rel in rroot if rel.get('Id', '').startswith('rId')]
    next_rid = (max(rids) + 1) if rids else 1
    from PIL import Image
    os.makedirs(os.path.join(BUILD, 'word', 'media'), exist_ok=True)
    for n, ip in enumerate(img_files, start=1):
        arc = f'image_kd{n}.png'
        shutil.copy(ip, os.path.join(BUILD, 'word', 'media', arc))
        rel = etree.SubElement(rroot, f'{{{RNS}}}Relationship')
        rel.set('Id', f'rId{next_rid}'); rel.set('Type', 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/image')
        rel.set('Target', f'media/{arc}')
        with Image.open(ip) as im:
            wpx, hpx = im.size
        w_in = min(wpx / 170.0, 5.6)
        h_in = hpx / 170.0 * (w_in / (wpx / 170.0))
        img_map[ip] = (f'rId{next_rid}', arc, int(w_in * 914400), int(h_in * 914400))
        next_rid += 1
    rtree.write(rels_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    ct_path = os.path.join(BUILD, '[Content_Types].xml')
    ctree = etree.parse(ct_path)
    croot = ctree.getroot()
    CTNS = croot.nsmap.get(None) or 'http://schemas.openxmlformats.org/package/2006/content-types'
    has_png = any(d.get('Extension') == 'png' for d in croot if d.tag.endswith('Default'))
    if not has_png:
        d = etree.SubElement(croot, f'{{{CTNS}}}Default')
        d.set('Extension', 'png'); d.set('ContentType', 'image/png')
    ctree.write(ct_path, xml_declaration=True, encoding='UTF-8', standalone=True)

    def make_image_para(ip):
        rid, arc, emu_w, emu_h = img_map[ip]
        p = etree.Element(q('p'))
        pPr = etree.SubElement(p, q('pPr'))
        jc = etree.SubElement(pPr, q('jc')); jc.set(q('val'), 'center')
        sp = etree.SubElement(pPr, q('spacing')); sp.set(q('after'), '120')
        r = etree.SubElement(p, q('r'))
        drawing_xml = (
            f'<w:drawing xmlns:w="{W}" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
            f'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
            f'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
            f'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{emu_w}" cy="{emu_h}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{abs(hash(arc)) % 100000}" name="{arc}"/>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic><pic:nvPicPr><pic:cNvPr id="0" name="{arc}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{emu_w}" cy="{emu_h}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            f'</wp:inline></w:drawing>')
        frag = etree.fromstring(drawing_xml)
        r.append(frag)
        return p

    # 解析 md
    lines = open(md_path, encoding='utf-8').read().splitlines()
    add(make_para(intro_text, after=160))
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('|'):
            buf = []
            while i < len(lines) and lines[i].startswith('|'):
                buf.append(lines[i]); i += 1
            rows = []
            for b in buf:
                cells = [c.strip() for c in b.strip().strip('|').split('|')]
                if all(re.fullmatch(r':?-{3,}:?', c) for c in cells if c): continue
                rows.append(cells)
            if rows:
                add(make_table(rows)); add(make_para('', after=60))
            continue
        if ln.strip().startswith('```'):
            buf = []; i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                buf.append(lines[i]); i += 1
            i += 1
            for cl in buf:
                add(make_para(cl if cl.strip() else ' ', size=15, mono=True, after=0, shade='F2F2F2', line=240))
            add(make_para('', after=80))
            continue
        m_img = re.match(r'^!\[插图\]\((.+)\)$', ln.strip())
        if m_img:
            add(make_image_para(m_img.group(1)))
        elif ln.startswith('#### '): add(make_para(clean(ln[5:]), style='4'))
        elif ln.startswith('### '): add(make_para(clean(ln[4:]), style='3'))
        elif ln.startswith('## '): add(make_para(clean(ln[3:]), style='2'))
        elif ln.startswith('# '): pass
        elif ln.strip() == '---': pass
        elif ln.startswith('> '): add(make_para(clean(ln[2:]), size=17, after=60, indent=360))
        elif ln.startswith('- '): add(make_para('· '+clean(ln[2:]), after=20))
        elif ln.strip(): add(make_para(clean(ln)))
        i += 1

    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    sp = os.path.join(BUILD, 'word', 'settings.xml')
    stree = etree.parse(sp)
    uf = stree.getroot().find(q('updateFields'))
    if uf is None:
        uf = etree.Element(q('updateFields')); stree.getroot().insert(0, uf)
    uf.set(q('val'),'true')
    stree.write(sp, xml_declaration=True, encoding='UTF-8', standalone=True)
    hp = os.path.join(BUILD, 'word', 'header1.xml')
    htree = etree.parse(hp); done = False
    for t in htree.iter(q('t')):
        if t.text and '数据开发规范' in t.text:
            t.text = t.text.replace('数据开发规范', header_text); done = True
    if not done:
        for t in htree.iter(q('t')):
            if t.text and t.text.strip() and '百丽国际' not in t.text and '科技中心' not in t.text and '页' not in t.text:
                t.text = header_text; break
    htree.write(hp, xml_declaration=True, encoding='UTF-8', standalone=True)

    if os.path.exists(out_path): os.remove(out_path)
    order_first = ['[Content_Types].xml', '_rels/.rels', 'word/document.xml']
    names = []
    for root, dirs, files in os.walk(BUILD):
        for f in files: names.append(os.path.relpath(os.path.join(root,f), BUILD))
    rest = sorted(n for n in names if n not in order_first)
    with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc in order_first + rest:
            z.write(os.path.join(BUILD, arc), arc)
    print('生成完成:', out_path, os.path.getsize(out_path), 'bytes')

if __name__ == '__main__':
    BASE = '/workspace/AI数据资产目录研究成果/000AI数据资产目录方法论/work_ZhangMd'
    build(
        md_path = f'{BASE}/research_R12_金融AI监管借鉴研究.md',
        out_path = f'{BASE}/金融AI监管借鉴研究报告_R12.docx',
        cover_project = 'AI 数据资产目录建设课题',
        cover_sub = '金融行业 AI 监管与合规自查借鉴研究（R12）',
        doc_no = 'BL-AI-CAT-2026-012',
        doc_title = '金融行业 AI 监督与合规自查对百丽建立 AI 数据资产目录的借鉴研究',
        doc_content = '基于《金融业AI监管与合规自查-最佳实践之数据安全篇》（21页）的 TRIZ 研究：全景取材×矛盾查表×四类借鉴映射×分级行动建议',
        header_text = '金融 AI 监管借鉴研究（R12）',
        versions = [
            ('2026-10-28', USER, 'V1.0', '创建：底本三轨取材（OCR+视觉+文本层）、TRIZ 查表（热点格 27↔25 同构）、四类借鉴映射与分级行动建议'),
        ],
        dists = {1: {0:'2026-10-28', 1:'数据治理组、商品运营部', 2:'V1.0', 3:'课题评审与试点启动参考'}},
        intro_text = '本报告以 TRIZ 方法研究金融行业 AI 监督与合规自查最佳实践（数据安全篇）对百丽 AI 数据资产目录建设的借鉴作用。'
                     '底本为 21 页图像型课程讲义，经 200dpi 渲染+Tesseract OCR+视觉模型三轨取材；'
                     '研究结论：金融实践的核心价值是"合规检测工程化"的成套范式——四件直接可搬（上线准入清单制度/AI 应用资产安全视图/六类风险对抗测试/证据链模板）、'
                     '两件改造适配、一项战略预警（TC260 智能体强标）、一项四源收敛互证（法规→检测项映射=规则机器可读）。',
    )

if __name__ == '__main__':
    build(
        md_path = '/workspace/从传统数据治理到本体驱动的数据治理_转换.md',
        out_path = '/workspace/从传统数据治理到本体驱动的数据治理.docx',
        cover_project = '数据治理方法论系列',
        cover_sub = '从传统数据治理到本体驱动的数据治理（PDF 忠实转换版）',
        doc_no = 'BL-CONV-2026-001',
        doc_title = '从传统数据治理到本体驱动的数据治理',
        doc_content = 'PDF 忠实转换：摘要+十一章+附录A-E，含 8 幅插图与全部表格。原文来源：微信公众号"数据思考"（版权所有，转载请注明）',
        header_text = '从传统数据治理到本体驱动的数据治理',
        versions = [('2026-10-28', USER, 'V1.0', 'PDF→Word 忠实转换：文本结构化/表格提取/插图嵌入（结构识别自动完成，内容未增删）')],
        dists = {1: {0:'2026-10-28', 1:'个人知识库存档', 2:'V1.0', 3:'阅读检索用'}},
        intro_text = '本文档为《从传统数据治理到本体驱动的数据治理》PDF 的忠实转换版：原 39 页（含封面图/摘要/十一章正文/附录A-E/8 幅插图）转为可编辑 Word，'
                     '章节层级自动识别（17 个一级标题/50+ 二级标题），表格以原生表格重建，插图按原位置嵌入。'
                     '内容忠实原文、未作增删；原文版权所有：微信公众号"数据思考"。',
    )
