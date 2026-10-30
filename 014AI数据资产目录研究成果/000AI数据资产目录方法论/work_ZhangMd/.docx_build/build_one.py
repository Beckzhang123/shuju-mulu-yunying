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

    def strip_no(s):
        # 标题手写编号剥离（样式已挂 numId=1 自动多级编号，避免"1 1 引言"双重编号）
        if s.startswith('附录'):
            return s  # 附录章保留"附录 A/B"前缀作为正文交叉引用锚点（其 numId=0 不参与自动编号，无双重编号）
        s = re.sub(r'^\d+(\.\d+)*\s+', '', s)
        return s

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
        if ln.startswith('#### '): add(make_para(strip_no(clean(ln[5:])), style='4'))
        elif ln.startswith('### '): add(make_para(strip_no(clean(ln[4:])), style='3'))
        elif ln.startswith('## '):
            raw = clean(ln[3:]); htxt = strip_no(raw)
            hp = make_para(htxt, style='2')
            if htxt == '摘要' or raw.startswith('附录'):
                # 无编号章（摘要/附录）：numId=0 覆盖样式自动编号，保证 1-11 章编号与正文交叉引用一致
                pPr = hp.find(q('pPr'))
                st_el = pPr.find(q('pStyle')); pidx = list(pPr).index(st_el) + 1 if st_el is not None else 0
                numPr = etree.Element(q('numPr'))
                etree.SubElement(numPr, q('ilvl')).set(q('val'), '0')
                etree.SubElement(numPr, q('numId')).set(q('val'), '0')
                pPr.insert(pidx, numPr)
            add(hp)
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
