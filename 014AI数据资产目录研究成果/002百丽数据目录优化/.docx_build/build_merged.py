# -*- coding: utf-8 -*-
"""知识萃取五篇合并 word 生成器（百丽规范格式：封面/前置四表/TOC域/自动多级编号/页眉页脚/OPC标准包）"""
import os, re, shutil, subprocess
from lxml import etree

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(tag): return f'{{{W}}}{tag}'
XMLSPACE = '{http://www.w3.org/XML/1998/namespace}space'

SRC_TPL = '/tmp/spec_v2'
BUILD = '/tmp/kd_docx_build'
OUT = '/workspace/AI数据资产目录研究成果/百丽数据目录优化/知识萃取TRIZ研究报告_深化合集V2.0.docx'
BASE = '/workspace/AI数据资产目录研究成果/百丽数据目录优化'
DOCS = [
    ('知识萃取_TRIZ深化研究报告_总装版.md', '研究总览与口径裁定（总装）',
     '本章为五篇合集的索引与终审：三片接力关系、跨片整合发现、两项口径裁定（红线锚 102 个/A6-08 编号双义）与首批动作。'),
    ('知识萃取_TRIZ研究报告.md', '理论基础：外部权威资料全景与方法论解构（V1）',
     '本章为课题第一轮研究：四 K 之辨、六源流权威谱系、五族方法总表、中心物理矛盾四分离与九屏幕演化，及全部外部来源清单。'),
    ('知识萃取_深化A_TRIZ矛盾矩阵与求解.md', '技术矛盾提取与矩阵求解（深化A）',
     '本章补 V1 最大缺口：8 组技术矛盾正式查表（18 组合 55 命中）、热点格 (27↔25) 发现、物场分析与八条设计公理。'),
    ('知识萃取_深化B_LLM访谈员工作流设计.md', 'LLM 访谈员工作流工程化设计（深化B）',
     '本章把核心建议变成可执行工程：四阶段访谈协议（含百丽补货场景示例问题）、四道质量门禁、风险对策、评测集副产品与人机分工矩阵。'),
    ('知识萃取_深化C_百丽分批与试点方案.md', '百丽分批策略与试点方案（深化C）',
     '本章回答"何时萃哪些锚"：优先级算法与前 20 锚实录清单、三档提效时间预算、五批时序与六指标看板。'),
]
HEADER_TEXT = '知识萃取 TRIZ 研究报告（深化合集）'
USER = os.environ.get('JAVIS_LOGIN_USERNAME', '张北海')

# ---------------------------------------------------------------- md 解析
def parse_md(path):
    with open(path, encoding='utf-8') as f:
        lines = f.read().splitlines()
    blocks, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith('|'):
            buf = []
            while i < len(lines) and lines[i].startswith('|'):
                buf.append(lines[i]); i += 1
            rows = []
            for b in buf:
                cells = [c.strip() for c in b.strip().strip('|').split('|')]
                if all(re.fullmatch(r':?-{3,}:?', c) for c in cells if c):
                    continue
                rows.append(cells)
            if rows:
                blocks.append(('table', rows))
            continue
        if ln.strip().startswith('```'):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                buf.append(lines[i]); i += 1
            i += 1
            if buf:
                blocks.append(('code', buf))
            continue
        if ln.startswith('#### '):
            blocks.append(('h4', ln[5:].strip()))
        elif ln.startswith('### '):
            blocks.append(('h3', ln[4:].strip()))
        elif ln.startswith('## '):
            blocks.append(('h2', ln[3:].strip()))
        elif ln.startswith('# '):
            pass
        elif ln.strip() == '---':
            pass
        elif ln.startswith('> '):
            blocks.append(('quote', ln[2:].strip()))
        elif ln.startswith('- ') or ln.startswith('• '):
            blocks.append(('li', ln[2:].strip()))
        elif ln.strip():
            blocks.append(('p', ln.strip()))
        i += 1
    return blocks

def clean(s):
    s = s.replace('\\[', '[').replace('\\]', ']')
    s = re.sub(r'\|', '/', s)
    s = s.replace('{JAVIS_LOGIN_USERNAME}', USER)
    return s.strip()

# ---------------------------------------------------------------- XML 构件
def runs_from(text, size=18, mono=False):
    """**粗体** 行内解析，返回 run 列表"""
    out = []
    for j, seg in enumerate(re.split(r'\*\*', text)):
        if not seg:
            continue
        r = etree.Element(q('r'))
        rPr = etree.SubElement(r, q('rPr'))
        if j % 2 == 1:
            etree.SubElement(rPr, q('b'))
        rf = etree.SubElement(rPr, q('rFonts'))
        fname = 'Consolas' if mono else '微软雅黑'
        rf.set(q('ascii'), fname); rf.set(q('eastAsia'), '微软雅黑'); rf.set(q('hAnsi'), fname)
        for tag in ('sz', 'szCs'):
            e = etree.SubElement(rPr, q(tag)); e.set(q('val'), str(size))
        t = etree.SubElement(r, q('t')); t.set(XMLSPACE, 'preserve')
        t.text = seg
        out.append(r)
    return out or [etree.SubElement(etree.Element(q('p')), q('r'))]

def make_para(text, style=None, size=18, align=None, after=40, mono=False, shade=None, indent=None, line=260):
    p = etree.Element(q('p'))
    pPr = etree.SubElement(p, q('pPr'))
    if style:
        st = etree.SubElement(pPr, q('pStyle')); st.set(q('val'), style)
    if shade:
        sh = etree.SubElement(pPr, q('shd')); sh.set(q('val'), 'clear'); sh.set(q('fill'), shade)
    if indent:
        ind = etree.SubElement(pPr, q('ind')); ind.set(q('left'), str(indent))
    if align:
        jc = etree.SubElement(pPr, q('jc')); jc.set(q('val'), align)
    sp = etree.SubElement(pPr, q('spacing')); sp.set(q('after'), str(after)); sp.set(q('line'), str(line)); sp.set(q('lineRule'), 'auto')
    for r in runs_from(text, size=size, mono=mono):
        p.append(r)
    return p

def cell_text_runs(p, text, size, bold):
    for r in runs_from(text, size=size):
        if bold:
            rPr = r.find(q('rPr'))
            if rPr is None:
                rPr = etree.Element(q('rPr')); r.insert(0, rPr)
            if rPr.find(q('b')) is None:
                etree.SubElement(rPr, q('b'))
        p.append(r)

def make_cell(text, width, size=18, bold=False, shade=None, align=None):
    tc = etree.Element(q('tc'))
    tcPr = etree.SubElement(tc, q('tcPr'))
    tcW = etree.SubElement(tcPr, q('tcW')); tcW.set(q('w'), str(width)); tcW.set(q('type'), 'dxa')
    if shade:
        shd = etree.SubElement(tcPr, q('shd')); shd.set(q('val'), 'clear'); shd.set(q('color'), 'auto'); shd.set(q('fill'), shade)
    va = etree.SubElement(tcPr, q('vAlign')); va.set(q('val'), 'center')
    p = etree.SubElement(tc, q('p'))
    pPr = etree.SubElement(p, q('pPr'))
    if align:
        jc = etree.SubElement(pPr, q('jc')); jc.set(q('val'), align)
    sp = etree.SubElement(pPr, q('spacing')); sp.set(q('after'), '20'); sp.set(q('line'), '240'); sp.set(q('lineRule'), 'auto')
    # <br/> 换行支持
    parts = re.split(r'<br\s*/?>', clean(text))
    for idx, part in enumerate(parts):
        if idx > 0:
            prev_p = tc.findall(q('p'))[-1]
            br_r = etree.SubElement(prev_p, q('r'))
            etree.SubElement(br_r, q('br'))
        cell_text_runs(p if idx == 0 else tc.findall(q('p'))[-1], part, size, bold)
    return tc

def widths_for(rows):
    n = max(len(r) for r in rows)
    TOTAL = 9360
    if n == 2: return [1900, 7460]
    if n == 3: return [1700, 2100, 5560]
    if n == 4: return [1180, 1800, 3500, 2880]
    # 通用：按表头+首行内容长度加权，最小列宽 8%
    header = rows[0] + (rows[1] if len(rows) > 1 else [])
    lens = []
    for ci in range(n):
        txt = clean(header[ci]) if ci < len(header) else ''
        lens.append(max(len(txt), 4))
    s = sum(lens)
    ws = [max(int(TOTAL * 0.08), int(TOTAL * L / s)) for L in lens]
    k = TOTAL / sum(ws)
    return [int(w * k) for w in ws]

def make_table(rows):
    n = max(len(r) for r in rows)
    widths = widths_for(rows)
    size = 16 if n >= 7 else (17 if n >= 5 else 18)
    tbl = etree.Element(q('tbl'))
    tblPr = etree.SubElement(tbl, q('tblPr'))
    st = etree.SubElement(tblPr, q('tblStyle')); st.set(q('val'), '17')
    tw = etree.SubElement(tblPr, q('tblW')); tw.set(q('w'), '5000'); tw.set(q('type'), 'pct')
    borders = etree.SubElement(tblPr, q('tblBorders'))
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        b = etree.SubElement(borders, q(edge))
        b.set(q('val'), 'single'); b.set(q('sz'), '4'); b.set(q('space'), '0'); b.set(q('color'), '7F7F7F')
    look = etree.SubElement(tblPr, q('tblLook'))
    look.set(q('firstRow'), '1'); look.set(q('noHBand'), '0'); look.set(q('noVBand'), '1')
    grid = etree.SubElement(tbl, q('tblGrid'))
    for wd in widths:
        gc = etree.SubElement(grid, q('gridCol')); gc.set(q('w'), str(wd))
    for ri, row in enumerate(rows):
        tr = etree.SubElement(tbl, q('tr'))
        trPr = etree.SubElement(tr, q('trPr'))
        if ri == 0:
            etree.SubElement(trPr, q('tblHeader'))
        th = etree.SubElement(trPr, q('trHeight')); th.set(q('val'), '320'); th.set(q('hRule'), 'atLeast')
        for ci in range(n):
            txt = row[ci] if ci < len(row) else ''
            hdr = (ri == 0)
            tc = make_cell(txt, widths[ci], size=size,
                          bold=hdr or (ci == 0 and n <= 3),
                          shade='E2EFDA' if hdr else None,
                          align='center' if hdr else None)
            tr.append(tc)
    return tbl

# ---------------------------------------------------------------- 主流程
def main():
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    shutil.copytree(SRC_TPL, BUILD)
    doc_path = os.path.join(BUILD, 'word', 'document.xml')
    tree = etree.parse(doc_path)
    body = tree.getroot().find(q('body'))
    children = list(body)

    def replace_para(p, old, new):
        for t in p.findall(f'.//{q("t")}'):
            if t.text and old in t.text:
                t.text = t.text.replace(old, new)
                return True
        return False

    # 1. 封面
    replace_para(children[1], '百丽大数据平台', '知识萃取课题研究')
    replace_para(children[2], '数据开发规范', 'TRIZ 研究深化合集（五篇合并·V2.0）')
    p8 = children[8]
    runs = p8.findall(q('r'))
    if runs:
        proto = runs[0].find(q('rPr'))
        for r in runs:
            p8.remove(r)
        nr = etree.Element(q('r'))
        if proto is not None:
            nr.append(etree.fromstring(etree.tostring(proto)))
        t = etree.SubElement(nr, q('t')); t.text = '二零二六年十月'
        p8.append(nr)

    # 2. 前置四表
    def rewrite(tbl, vals, clear_rows=None):
        for tr in tbl.findall(q('tr')):
            th = tr.find(f'{q("trPr")}/{q("trHeight")}')
            if th is not None:
                th.set(q('hRule'), 'atLeast')
        for ri, tr in enumerate(tbl.findall(q('tr'))):
            tcs = tr.findall(q('tc'))
            if clear_rows and ri in clear_rows:
                for tc in tcs:
                    for t in tc.findall(f'.//{q("t")}'):
                        t.text = ''
            for ci, tc in enumerate(tcs):
                new = vals.get(ri, {}).get(ci)
                if new is None:
                    continue
                p = tc.find(q('p'))
                for r in p.findall(q('r')):
                    p.remove(r)
                for r in runs_from(new, size=18):
                    p.append(r)

    rewrite(children[12], {
        0: {1: 'BL-KD-TRIZ-2026-001'},
        1: {1: '知识萃取 TRIZ 研究报告——外部全景×矩阵求解×工程落地（深化合集 V2.0）'},
        2: {1: 'AI 数据资产目录建设支撑课题·知识萃取'},
        3: {1: '五篇合并：V1 外部全景 + 深化A 矛盾矩阵求解 + 深化B LLM访谈员工作流 + 深化C 分批试点 + 总装裁定'},
    })
    rewrite(children[15], {
        1: {0: '2026-10-27', 1: USER, 2: 'V1.0', 3: '外部权威资料全景与方法论解构（第一轮）'},
        2: {0: '2026-10-27', 1: USER, 2: 'V2.0', 3: '三 agent 并行深化：矩阵求解/工作流工程化/分批经济学，总装终审'},
        3: {0: '2026-10-28', 1: USER, 2: 'V2.1', 3: '五篇合并排版成册（本集）'},
    }, clear_rows=[4, 5, 6, 7])
    rewrite(children[18], {'clear_rows': []})
    rewrite(children[21], {
        1: {0: '2026-10-28', 1: '数据治理组、商品运营部', 2: 'V2.1', 3: '课题评审与试点启动依据'},
    }, clear_rows=[2, 3])

    # 3. 删旧正文（规范化版正文从索引 23 起，保留结尾 sectPr）
    for ch in children[23:-1]:
        body.remove(ch)

    # 4. 清 TOC 缓存（保留域结构）
    sdt = children[22]
    content = sdt.find(q('sdtContent'))
    sdt_ps = content.findall(q('p'))
    for p in sdt_ps[2:-1]:
        content.remove(p)

    # 5. 追加正文
    anchor = body.find(q('sectPr'))
    idx = list(body).index(anchor)
    def add(el):
        nonlocal idx
        body.insert(idx, el); idx += 1

    add(make_para('本合集汇编知识萃取课题两轮研究共五篇成果：第一轮（V1）完成外部权威资料全景收集与方法论 TRIZ 解构；'
                  '第二轮由三个研究代理并行深化——矛盾矩阵正式求解、LLM 访谈员工作流工程化、百丽 291 锚分批经济学——'
                  '并由总装版完成跨片裁定（红线锚 102 个口径、A6-08 编号双义澄清）。'
                  '课题定位：知识萃取是 AI 数据资产目录事理本体库瓶颈（R9-G1，291 锚建模完成数≈0）的上游工艺。',
                  after=160))
    for fn, chap, intro in DOCS:
        add(make_para(chap, style='2'))
        add(make_para(intro, size=18, after=120))
        for kind, val in parse_md(os.path.join(BASE, fn)):
            if kind == 'h2':
                add(make_para(clean(val), style='3'))
            elif kind == 'h3':
                add(make_para(clean(val), style='4'))
            elif kind == 'h4':
                add(make_para(clean(val), style='5'))
            elif kind == 'p':
                add(make_para(clean(val)))
            elif kind == 'li':
                add(make_para('· ' + clean(val), after=20))
            elif kind == 'quote':
                add(make_para(clean(val), size=17, after=60, indent=360))
            elif kind == 'code':
                for cl in val:
                    add(make_para(cl if cl.strip() else ' ', size=15, mono=True, after=0, shade='F2F2F2', line=240))
                add(make_para('', after=80))
            elif kind == 'table':
                rows = val
                add(make_table(rows))
                add(make_para('', after=60))

    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)

    # 6. settings updateFields
    sp = os.path.join(BUILD, 'word', 'settings.xml')
    stree = etree.parse(sp)
    uf = stree.getroot().find(q('updateFields'))
    if uf is None:
        uf = etree.Element(q('updateFields')); stree.getroot().insert(0, uf)
    uf.set(q('val'), 'true')
    stree.write(sp, xml_declaration=True, encoding='UTF-8', standalone=True)

    # 7. 页眉
    hp = os.path.join(BUILD, 'word', 'header1.xml')
    htree = etree.parse(hp)
    done = False
    for t in htree.iter(q('t')):
        if t.text and '数据开发规范' in t.text:
            t.text = t.text.replace('数据开发规范', HEADER_TEXT); done = True
    if not done:
        for t in htree.iter(q('t')):
            if t.text and t.text.strip() and '百丽国际' not in t.text and '科技中心' not in t.text and '页' not in t.text:
                t.text = HEADER_TEXT; break
    htree.write(hp, xml_declaration=True, encoding='UTF-8', standalone=True)

    # 8. OPC 标准重打包（[Content_Types].xml 首位、无目录条目）
    if os.path.exists(OUT):
        os.remove(OUT)
    order_first = ['[Content_Types].xml', '_rels/.rels', 'word/document.xml']
    names = []
    for root, dirs, files in os.walk(BUILD):
        for f in files:
            names.append(os.path.relpath(os.path.join(root, f), BUILD))
    rest = sorted(n for n in names if n not in order_first)
    import zipfile
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for arc in order_first + rest:
            z.write(os.path.join(BUILD, arc), arc)
    print('生成完成:', OUT, os.path.getsize(OUT), 'bytes')

if __name__ == '__main__':
    main()
