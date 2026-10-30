# -*- coding: utf-8 -*-
"""
make_docx_hq.py — 《高质量数据集深度研究报告》Word 规范成文
以百丽母版（数据开发规范 v1.6 规范化版）为基础复制改造（适配自 09 工程 make_docx.py）。
可复跑：每次从 build/master_copy.docx 全新解包到 build/work/ 再改造。
源稿：../chapters/ch01-ch11 + appendix_a.md + appendix_b.md
"""
import os, re, shutil, zipfile
from lxml import etree

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(BASE)
MASTER = os.path.join(BASE, 'master_copy.docx')
WORK = os.path.join(BASE, 'work')
OUT = os.path.join(BASE, '高质量数据集深度研究报告_V2.0.docx')
DELIVER_COPY = '/workspace/AI数据资产目录研究成果/高质量数据集/高质量数据集深度研究报告_V2.0.docx'

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
XML = 'http://www.w3.org/XML/1998/namespace'
NS = {'w': W}
def q(tag): return '{%s}%s' % (W, tag)

DOC_TITLE = '高质量数据集深度研究报告'
BELLE_GREEN = '00B900'
CASE_BG = 'F2F2F2'
ZEBRA = 'F7F7F7'          # 美观包①：隔行斑马纹
BORDER_GRAY = 'BFBFBF'    # 美观包①：细灰边框
CODE_FONT = 'NSimSun'
MONO = 'Consolas'
# 美观包③：引导词白名单（整段仅此词或词+冒号，防误伤）
LEAD_WORDS = re.compile(r'^(成因|机理|小结|证据|反例分析|结论|判定|判定依据)[:：]?$')

# ---------------------------------------------------------------- helpers
def E(tag, parent=None, **attrs):
    el = etree.SubElement(parent, q(tag)) if parent is not None else etree.Element(q(tag))
    for k, v in attrs.items():
        el.set(q(k), str(v))
    return el

def T(el, text, preserve=True):
    t = E('t', el)
    t.text = text
    if preserve:
        t.set('{%s}space' % XML, 'preserve')
    return t

def make_rpr(parent, bold=False, color=None, sz=None, font=None, east=None, italic=False):
    rPr = E('rPr', parent)
    if font or east:
        rf = E('rFonts', rPr)
        rf.set(q('hint'), 'eastAsia')
        if font:
            rf.set(q('ascii'), font); rf.set(q('hAnsi'), font)
            rf.set(q('cs'), font)
        if east:
            rf.set(q('eastAsia'), east)
        if font and not east:
            rf.set(q('eastAsia'), '微软雅黑')
    if bold: E('b', rPr); E('bCs', rPr)
    if italic: E('i', rPr)
    if color: E('color', rPr, val=color)
    if sz:
        E('sz', rPr, val=sz); E('szCs', rPr, val=sz)
    return rPr

def make_run(parent, text, **kw):
    r = E('r', parent)
    make_rpr(r, **kw)
    T(r, text)
    return r

def runs_from_inline(parent, text, base_sz=None):
    """md 行内格式 → runs：`code` → Consolas 等宽；**bold** → bold run。"""
    # 1) 先切 code span（保护内部星号）
    parts = re.split(r'(`[^`]+`)', text)
    for part in parts:
        if not part:
            continue
        if part.startswith('`') and part.endswith('`') and len(part) >= 2:
            make_run(parent, part[1:-1], font=MONO, sz=base_sz)
        else:
            for seg in re.split(r'(\*\*[^*]+\*\*)', part):
                if not seg:
                    continue
                if seg.startswith('**') and seg.endswith('**') and len(seg) > 4:
                    make_run(parent, seg[2:-2], bold=True, sz=base_sz)
                else:
                    make_run(parent, seg, sz=base_sz)

def cell_text_width(s):
    """粗算显示宽度：CJK/全角=2，其余=1"""
    w = 0
    for ch in s:
        w += 2 if ord(ch) > 0x2E7F else 1
    return w

# ---------------------------------------------------------------- md 解析
HR = re.compile(r'^-{3,}\s*$')
HEAD = re.compile(r'^(#{1,4})\s+(.*)$')
ORDERED = re.compile(r'^(\d+)\.\s+(.*)$')
BULLET = re.compile(r'^[-*]\s+(.*)$')
SEP_ROW = re.compile(r'^\|[\s:\-|]+\|?\s*$')

def strip_heading_prefix(text, level):
    t = re.sub(r'^第\d+章\s*', '', text)
    t = re.sub(r'^\d+(\.\d+)*\s*', '', t)
    return t.strip()

def parse_md(text):
    """返回 block 列表：
    ('h', level, text, is_appendix)
    ('para', text) / ('caption', text)
    ('table', caption, header, rows)
    ('case', [lines]) / ('code', [lines])
    ('olist', [items]) / ('ulist', [items])
    """
    lines = text.split('\n')
    blocks = []
    appendix_mode = False
    pending_caption = None
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        m = HEAD.match(line)
        if m:
            level = len(m.group(1))
            raw = m.group(2).strip()
            if level == 1 and raw.startswith('附录'):
                appendix_mode = True
                blocks.append(('h', 1, raw, True))
            elif appendix_mode:
                blocks.append(('h', level, raw, True))
            else:
                blocks.append(('h', level, strip_heading_prefix(raw, level), False))
            pending_caption = None
            i += 1
            continue
        if line.strip().startswith('```'):
            i += 1
            code = []
            while i < n and not lines[i].strip().startswith('```'):
                code.append(lines[i].rstrip('\n'))
                i += 1
            i += 1  # 跳过收束 ```
            blocks.append(('code', code))
            continue
        if line.lstrip().startswith('|'):
            tbl = []
            while i < n and lines[i].lstrip().startswith('|'):
                tbl.append(lines[i].strip())
                i += 1
            header, rows = [], []
            for k, row in enumerate(tbl):
                cells = [c.strip() for c in re.split(r'(?<!\\)\|', row)]
                if cells and cells[0] == '': cells = cells[1:]
                if cells and cells[-1] == '': cells = cells[:-1]
                if k == 0:
                    header = cells
                elif SEP_ROW.match(row):
                    continue
                else:
                    rows.append(cells)
            while len(rows) and len(rows[-1]) < len(header):
                rows[-1].append('')
            blocks.append(('table', pending_caption, header, rows))
            pending_caption = None
            continue
        if line.startswith('>'):
            quote = []
            while i < n and lines[i].startswith('>'):
                qt = re.sub(r'^>\s?', '', lines[i].rstrip('\n'))
                quote.append(qt)
                i += 1
            blocks.append(('quote', quote))
            continue
        if line.startswith('【案例'):
            case_lines = [line]
            i += 1
            while i < n and lines[i].strip().startswith('·'):
                case_lines.append(lines[i].strip())
                i += 1
            blocks.append(('case', case_lines))
            continue
        m = ORDERED.match(line)
        if m:
            items = []
            first_no = int(m.group(1))
            items.append(m.group(2))
            prev = first_no
            i += 1
            while i < n:
                mm = ORDERED.match(lines[i].rstrip())
                if mm and int(mm.group(1)) == prev + 1:
                    items.append(mm.group(2))
                    prev += 1
                    i += 1
                else:
                    break
            blocks.append(('olist', items))
            continue
        m = BULLET.match(line)
        if m:
            items = [m.group(1)]
            i += 1
            while i < n:
                mm = BULLET.match(lines[i].rstrip())
                if mm:
                    items.append(mm.group(1))
                    i += 1
                else:
                    break
            blocks.append(('ulist', items))
            continue
        if HR.match(line):
            i += 1
            continue
        # 普通段落 / 表题
        if re.match(r'^(表|TABLE)\s', line):
            # 可能是表题（下一非空行是表格）也可能独立段落
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and lines[j].lstrip().startswith('|'):
                pending_caption = line
                i += 1
                continue
        blocks.append(('para', line.strip()))
        i += 1
    return blocks

# ---------------------------------------------------------------- Word 元素生成
CONTENT_W = 8306  # 11906 - 1800*2

def heading_p(text, level, appendix=False, page_break=False, bm_id=None, bm_name=None):
    p = E('p')
    pPr = E('pPr', p)
    style_map = {1: '2', 2: '3', 3: '4', 4: '5'}
    app_map = {1: '40', 2: '41', 3: '42', 4: '42'}
    sid = app_map[level] if appendix else style_map[level]
    E('pStyle', pPr, val=sid)
    if page_break:
        E('pageBreakBefore', pPr)
    # 美观包④：H1 段后距加大（400tw）、H2 段前 13pt、H3 段前 10pt（仅覆盖该属性，余承样式）
    if level == 1:
        E('spacing', pPr, after=400)
    elif level == 2:
        E('spacing', pPr, before=260)
    elif level == 3:
        E('spacing', pPr, before=200)
    if bm_name:
        bs = E('bookmarkStart', p)
        bs.set(q('id'), str(bm_id))
        bs.set(q('name'), bm_name)
    r = E('r', p)
    T(r, text)
    if bm_name:
        be = E('bookmarkEnd', p)
        be.set(q('id'), str(bm_id))
    return p

def body_p(text):
    p = E('p')
    pPr = E('pPr', p)
    ind = E('ind', pPr, firstLine=420, firstLineChars=200)
    # 美观包③：引导词独立行 → 百丽绿加粗（仅样式不改字）
    # QD3 防御：先剥行首/行尾 ** 等加粗标记，防 `**结论：**` 类漏网
    bare = re.sub(r'^\*+\s*|\s*\*+$', '', text).strip()
    if LEAD_WORDS.match(bare):
        make_run(p, bare, bold=True, color=BELLE_GREEN)
    else:
        runs_from_inline(p, text)
    return p

def caption_p(text):
    p = E('p')
    pPr = E('pPr', p)
    E('keepNext', pPr)
    E('spacing', pPr, before=120, after=60)
    E('jc', pPr, val='center')
    make_run(p, text, bold=True, sz=18)
    return p

def case_paras(case_lines):
    paras = []
    for idx, ln in enumerate(case_lines):
        p = E('p')
        pPr = E('pPr', p)
        pbdr = E('pBdr', pPr)
        E('left', pbdr, val='single', sz=12, space=4, color=BELLE_GREEN)
        E('shd', pPr, val='clear', color='auto', fill=CASE_BG)
        first = (idx == 0)
        last = (idx == len(case_lines) - 1)
        # 美观包②：框内段前段后距统一（段前 0.5 行；末段补段后 0.5 行）
        sp = {'line': 312, 'lineRule': 'auto', 'beforeLines': 50}
        if last:
            sp['afterLines'] = 50
        E('spacing', pPr, **sp)
        if first:
            E('ind', pPr, left=360)
        else:
            E('ind', pPr, left=600, hanging=240)
        if first:
            # 美观包②：案例首行整段百丽绿加粗
            make_run(p, ln, bold=True, color=BELLE_GREEN)
        else:
            runs_from_inline(p, ln)
        paras.append(p)
    return paras

def code_paras(code_lines):
    paras = []
    for idx, ln in enumerate(code_lines):
        p = E('p')
        pPr = E('pPr', p)
        E('shd', pPr, val='clear', color='auto', fill='FAFAFA')
        E('spacing', pPr, line=276, lineRule='auto')
        E('ind', pPr, left=360)
        make_run(p, ln if ln else ' ', font=CODE_FONT, east=CODE_FONT, sz=18)
        paras.append(p)
    return paras

def quote_paras(quote_lines):
    """md 引用块（> ...）→ 百丽绿左边框强调段（合并为一个视觉块）"""
    paras = []
    last = len(quote_lines) - 1
    for idx, ln in enumerate(quote_lines):
        p = E('p')
        pPr = E('pPr', p)
        pbdr = E('pBdr', pPr)
        E('left', pbdr, val='single', sz=12, space=4, color=BELLE_GREEN)
        E('shd', pPr, val='clear', color='auto', fill='F2FBF2')
        sp = {'line': 312, 'lineRule': 'auto', 'beforeLines': 40 if idx == 0 else 0}
        if idx == last:
            sp['afterLines'] = 40
        E('spacing', pPr, **sp)
        E('ind', pPr, left=360)
        runs_from_inline(p, ln if ln else ' ')
        paras.append(p)
    return paras

def list_p(item_text, num_id, ordered):
    p = E('p')
    pPr = E('pPr', p)
    numPr = E('numPr', pPr)
    E('ilvl', numPr, val=0)
    E('numId', numPr, val=num_id)
    if ordered:
        E('ind', pPr, left=845, hanging=425)
    else:
        E('ind', pPr, left=480, hanging=360)
    runs_from_inline(p, item_text)
    return p

def set_cell_borders(tcPr):
    tb = E('tcBorders', tcPr)
    for side in ('top', 'left', 'bottom', 'right'):
        E(side, tb, val='single', sz=4, space=0, color=BORDER_GRAY)

def make_table(header, rows):
    tbl = E('tbl')
    tblPr = E('tblPr', tbl)
    E('tblStyle', tblPr, val='18')
    E('tblW', tblPr, w=CONTENT_W, type='dxa')
    E('jc', tblPr, val='center')  # 美观包①：表格整体居中
    tb = E('tblBorders', tblPr)
    for side in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        E(side, tb, val='single', sz=4, space=0, color=BORDER_GRAY)
    E('tblLayout', tblPr, type='fixed')
    cm = E('tblCellMar', tblPr)
    E('top', cm, w=40, type='dxa')
    E('left', cm, w=108, type='dxa')
    E('bottom', cm, w=40, type='dxa')
    E('right', cm, w=108, type='dxa')
    # 列宽：按各列最大内容宽加权，限最小/最大
    ncol = len(header)
    maxw = []
    for c in range(ncol):
        w = cell_text_width(header[c])
        for r in rows:
            if c < len(r):
                w = max(w, cell_text_width(r[c]))
        maxw.append(max(w, 4))
    lo, hi = 850, 3600
    clamped = [min(max(v * 105, lo), hi) for v in maxw]
    scale = CONTENT_W / sum(clamped)
    widths = [int(round(x * scale)) for x in clamped]
    widths[-1] += CONTENT_W - sum(widths)
    grid = E('tblGrid', tbl)
    for wd in widths:
        E('gridCol', grid, w=wd)
    # 表头行
    tr = E('tr', tbl)
    trPr = E('trPr', tr)
    E('trHeight', trPr, val=400, hRule='atLeast')
    E('tblHeader', trPr)
    for c in range(ncol):
        tc = E('tc', tr)
        tcPr = E('tcPr', tc)
        E('tcW', tcPr, w=widths[c], type='dxa')
        set_cell_borders(tcPr)
        E('shd', tcPr, val='clear', color='auto', fill=BELLE_GREEN)
        E('vAlign', tcPr, val='center')
        p = E('p', tc)
        pPr = E('pPr', p)
        E('spacing', pPr, line=276, lineRule='auto')
        E('jc', pPr, val='center')
        make_run(p, header[c], bold=True, color='FFFFFF', sz=18)
    # 数据行（美观包①：隔行斑马纹 F7F7F7）
    for ri, row in enumerate(rows):
        tr = E('tr', tbl)
        trPr = E('trPr', tr)
        E('trHeight', trPr, val=340, hRule='atLeast')
        zebra = (ri % 2 == 1)
        for c in range(ncol):
            tc = E('tc', tr)
            tcPr = E('tcPr', tc)
            E('tcW', tcPr, w=widths[c], type='dxa')
            set_cell_borders(tcPr)
            if zebra:
                E('shd', tcPr, val='clear', color='auto', fill=ZEBRA)
            E('vAlign', tcPr, val='center')
            p = E('p', tc)
            pPr = E('pPr', p)
            E('spacing', pPr, line=276, lineRule='auto')
            E('jc', pPr, val='left')
            txt = row[c] if c < len(row) else ''
            runs_from_inline(p, txt, base_sz=18)
    return tbl

# ---------------------------------------------------------------- 主流程
def rewrite_para_text(p, text, sz=None):
    """坑·封面 run 拆分：清空全部 run，按首 run 的 rPr 重写。"""
    runs = p.findall(q('r'))
    first_rPr = None
    if runs:
        r0 = runs[0].find(q('rPr'))
        if r0 is not None:
            first_rPr = etree.fromstring(etree.tostring(r0))
    for r in runs:
        p.remove(r)
    r = E('r', p)
    if first_rPr is not None:
        r.append(first_rPr)
        if sz:
            for tag in ('sz', 'szCs'):
                e = first_rPr.find(q(tag))
                if e is not None:
                    e.set(q('val'), str(sz))
    T(r, text)
    return p

def build():
    if os.path.exists(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK)
    with zipfile.ZipFile(MASTER) as z:
        z.extractall(WORK)
    print('[1] master unpacked ->', WORK)

    doc_path = os.path.join(WORK, 'word/document.xml')
    tree = etree.parse(doc_path)
    root = tree.getroot()
    body = root.find(q('body'))

    # ---------- 封面（children 0-9） ----------
    kids = list(body)
    logo_p, title_p, sub_p = kids[0], kids[1], kids[2]
    spacers = [kids[3], kids[4], kids[5], kids[6]]
    dept_p, date_p = kids[7], kids[8]
    # 主标题 sz=52（26pt，6字短标题规格；长名才降 40）
    rewrite_para_text(title_p, '高质量数据集', sz=52)
    # 段落 pPr 内 rPr 同步改字号
    for p in (title_p,):
        pPr = p.find(q('pPr'))
        if pPr is not None:
            prPr = pPr.find(q('rPr'))
            if prPr is not None:
                for tag in ('sz', 'szCs'):
                    e = prPr.find(q(tag))
                    if e is not None:
                        e.set(q('val'), '52')
    rewrite_para_text(sub_p, '—深度研究报告')
    # 插入 项目名称 行（副标题之后），并删掉一个占位空段控制版面高度
    proj_p = etree.fromstring(
        '<w:p xmlns:w="%s"><w:pPr><w:autoSpaceDE w:val="0"/><w:autoSpaceDN w:val="0"/>'
        '<w:spacing w:after="156" w:afterLines="50" w:line="360" w:lineRule="auto"/>'
        '<w:jc w:val="right"/><w:rPr><w:rFonts w:hint="eastAsia" w:ascii="微软雅黑" w:hAnsi="微软雅黑" w:cs="微软雅黑"/>'
        '<w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:ascii="微软雅黑" w:hAnsi="微软雅黑" w:cs="微软雅黑"/>'
        '<w:b/><w:bCs/><w:color w:val="000000"/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr>'
        '<w:t>项目名称：AI数据资产目录建设专项</w:t></w:r></w:p>' % W)
    sub_idx = list(body).index(sub_p)
    body.insert(sub_idx + 1, proj_p)
    body.remove(spacers[0])  # 删第一个占位空段
    rewrite_para_text(dept_p, '数据中台部 数据治理组')
    rewrite_para_text(date_p, '二零二六年十月')
    print('[2] cover rewritten')

    # ---------- 前置四表 ----------
    kids = list(body)
    tbls = [k for k in kids if etree.QName(k).localname == 'tbl']
    info_t, ver_t, rev_t, dist_t = tbls[0], tbls[1], tbls[2], tbls[3]

    def fill_cell(tc, text, bold=False, center=False):
        p = tc.find(q('p'))
        if p is None:
            p = E('p', tc)
        for r in p.findall(q('r')):
            p.remove(r)
        pPr = p.find(q('pPr'))
        if pPr is None:
            pPr = E('pPr', p); p.insert(0, pPr)
        jc = pPr.find(q('jc'))
        if jc is None:
            jc = E('jc', pPr)
        jc.set(q('val'), 'center' if center else 'both')
        make_run(p, text, bold=bold, sz=18)

    def tbl_rows(t):
        return t.findall(q('tr'))

    # 文档信息表
    rows = tbl_rows(info_t)
    fill_cell(rows[0].findall(q('tc'))[1], 'AI-SJZC-2026-001')
    # 文档标题行含 DOCPROPERTY 域 → 清空段落（含域 run）写静态文本
    title_cell = rows[1].findall(q('tc'))[1]
    tp = title_cell.find(q('p'))
    for child in list(tp):
        tp.remove(child)
    pPr = E('pPr', tp)
    E('jc', pPr, val='both')
    make_run(tp, DOC_TITLE, sz=18)
    fill_cell(rows[2].findall(q('tc'))[1], 'AI数据资产目录建设专项')
    fill_cell(rows[3].findall(q('tc'))[0], '内容摘要')
    fill_cell(rows[3].findall(q('tc'))[1],
              '基于TC609系列技术文件、国家数据局《高质量数据集建设指引》与三甲医院应用案例，'
              '运用TRIZ方法论系统回答高质量数据集十问——是什么、为何诞生、解决什么、没有行不行、'
              '是否必建、不建怎样、怎么建设、与企业数据资产目录的关系及建设启示，'
              '为AI数据资产目录建设提供国家标准施工图。')
    # 版本记录表：表头 + V1.0 行 + V2.0 行，删除其余
    vrows = tbl_rows(ver_t)
    fill_cell(vrows[1].findall(q('tc'))[0], '2026-10-26')
    fill_cell(vrows[1].findall(q('tc'))[1], '数据中台部数据治理组')
    fill_cell(vrows[1].findall(q('tc'))[2], 'V1.0')
    fill_cell(vrows[1].findall(q('tc'))[3], '初版发布（Markdown研究报告，十问十答）')
    fill_cell(vrows[2].findall(q('tc'))[0], '2026-10-26')
    fill_cell(vrows[2].findall(q('tc'))[1], '数据中台部数据治理组')
    fill_cell(vrows[2].findall(q('tc'))[2], 'V2.0')
    fill_cell(vrows[2].findall(q('tc'))[3],
              '多Agent协作深化分析（内容/逻辑/事实核查三路）、独立质量审校销号、规范化Word成文')
    for r in vrows[3:]:
        ver_t.remove(r)
    # 审阅记录表：预留三行会签位
    rrows = tbl_rows(rev_t)
    reviewers = ['数据治理组负责人', '数据中台部分管领导', 'AI数据资产目录项目组（会签）']
    for r, name in zip(rrows[1:], reviewers):
        fill_cell(r.findall(q('tc'))[1], name)
    # 分发记录表：四行分发对象，不足则补行
    drows = tbl_rows(dist_t)
    targets = ['数据中台部', '数据治理组', 'AI数据资产目录项目组', 'AI数据资产目录研究成果协作方']
    tmpl = drows[1]
    while len(drows) - 1 < len(targets):
        clone = etree.fromstring(etree.tostring(tmpl))
        dist_t.append(clone)
        drows = tbl_rows(dist_t)
    for r, name in zip(drows[1:], targets):
        fill_cell(r.findall(q('tc'))[1], name)
    # 全文档表格行高 hRule exact → atLeast（防长文本裁切）
    for t in (info_t, ver_t, rev_t, dist_t):
        for trh in t.iter(q('trHeight')):
            trh.set(q('hRule'), 'atLeast')
    print('[3] front tables filled (4), exact->atLeast done')

    # ---------- 目录 sdt：清缓存（保留首两段与末段），域改 \o 1-3 ----------
    sdt = body.find(q('sdt'))
    content = sdt.find(q('sdtContent'))
    cps = content.findall(q('p'))
    for p in cps[2:-1]:
        content.remove(p)
    for it in content.iter(q('instrText')):
        if it.text and 'TOC' in it.text:
            it.text = 'TOC \\o "1-3" \\h \\z \\u '
    # 保留 dirty 标记确保打开时重建
    for fc in content.iter(q('fldChar')):
        if fc.get(q('fldCharType')) == 'separate':
            fc.set(q('dirty'), 'true')
    print('[4] TOC sdt: cached entries removed, field -> \\o "1-3" \\h \\z \\u')

    # ---------- 正文置换 ----------
    kids = list(body)
    doc_title_p = None
    for k in kids:
        if etree.QName(k).localname == 'p' and ''.join(k.itertext()).strip() == '数据开发规范':
            doc_title_p = k
            break
    assert doc_title_p is not None, 'master doc-title paragraph not found'
    start_idx = list(body).index(doc_title_p)
    final_sect = [k for k in body if etree.QName(k).localname == 'sectPr'][-1]
    for k in list(body)[start_idx:]:
        if k is not final_sect:
            body.remove(k)

    # 解析 11 章（第1章研究概述 + 十问十章）+ 附录A + 附录B
    chapter_files = sorted(
        [f for f in os.listdir(os.path.join(PROJ, 'chapters')) if re.match(r'^ch\d+_', f)])
    assert len(chapter_files) == 11, chapter_files
    src_files = [os.path.join(PROJ, 'chapters', f) for f in chapter_files]
    src_files.append(os.path.join(PROJ, 'appendix_a.md'))
    src_files.append(os.path.join(PROJ, 'appendix_b.md'))
    md_all = [open(f, encoding='utf-8').read() for f in src_files]

    all_blocks = []
    for md in md_all:
        all_blocks.extend(parse_md(md))

    # 统计有序列表个数 → numbering.xml 生成 numId
    olists = [b for b in all_blocks if b[0] == 'olist']
    num_start = 100
    o_num_ids = list(range(num_start, num_start + len(olists)))
    BULLET_NUMID = 99

    body_anchor = list(body).index(final_sect)
    new_elems = []
    oi = 0
    # —— Z-02：标题登记（自动编号文本 + _Toc 书签 + 目录条目）与页高估算并行记录 ——
    toc_registry = []   # (level, display_text, bm_name, elem_idx)
    bm_seq = 0
    bm_id_seq = 700
    c1 = c2 = c3 = 0
    est_h = []           # 与 new_elems 平行：估算高度(twips)
    est_brk = []         # 与 new_elems 平行：是否新起一页
    est_head_idx = []    # 与 new_elems 平行：对应 toc_registry 下标或 -1
    PAGE_H = 13958       # A4 正文区可用高度（16838-1440*2）
    UNITS_PER_LINE = 92  # 9pt 半字符单位/行（正文区 8306 twips）

    def est_lines(text, units=UNITS_PER_LINE):
        w = 0
        for ch in text:
            w += 2 if ord(ch) > 0x2E7F else 1
        return max(1, -(-w // units))

    HEAD_SP = {1: (340, 260), 2: (280, 200), 3: (240, 160), 4: (200, 140)}
    for b in all_blocks:
        kind = b[0]
        base = len(new_elems)
        if kind == 'h':
            _, level, text, appendix = b
            h1_new_page = (level == 1)
            if appendix:
                disp = text
            else:
                if level == 1:
                    c1 += 1; c2 = 0; c3 = 0
                    disp = '%d  %s' % (c1, text)
                elif level == 2:
                    c2 += 1; c3 = 0
                    disp = '%d.%d  %s' % (c1, c2, text)
                elif level == 3:
                    c3 += 1
                    disp = '%d.%d.%d  %s' % (c1, c2, c3, text)
            bm = None
            if level <= 3:  # \o "1-3"：仅 H1-H3 入目录
                bm_seq += 1; bm_id_seq += 1
                bm = '_Toc9%05d' % bm_seq
                toc_registry.append((level, disp, bm, base))
            new_elems.append(heading_p(text, level, appendix=appendix,
                                       page_break=h1_new_page,
                                       bm_id=bm_id_seq if bm else None, bm_name=bm))
            before, after = HEAD_SP[level]
            est_h.append(before + after + est_lines(disp, 88) * 624)
            est_brk.append(h1_new_page)
            est_head_idx.append(len(toc_registry) - 1 if bm else -1)
        elif kind == 'para':
            new_elems.append(body_p(b[1]))
            est_h.append(est_lines(b[1]) * 624); est_brk.append(False); est_head_idx.append(-1)
        elif kind == 'caption':
            new_elems.append(caption_p(b[1]))
            est_h.append(492); est_brk.append(False); est_head_idx.append(-1)
        elif kind == 'code':
            for ln in b[1]:
                new_elems.extend(code_paras([ln]))
                est_h.append(est_lines(ln, 86) * 312); est_brk.append(False); est_head_idx.append(-1)
        elif kind == 'quote':
            qps = quote_paras(b[1])
            new_elems.extend(qps)
            for idx, ln in enumerate(b[1]):
                hgt = est_lines(ln, 88) * 312 + (80 if idx == 0 else 0) + (80 if idx == len(b[1]) - 1 else 0)
                est_h.append(hgt); est_brk.append(False); est_head_idx.append(-1)
        elif kind == 'case':
            cps = case_paras(b[1])
            new_elems.extend(cps)
            for idx, ln in enumerate(b[1]):
                hgt = est_lines(ln, 90) * 312 + (120 if idx == 0 else 0) + (120 if idx == len(b[1]) - 1 else 0)
                est_h.append(hgt); est_brk.append(False); est_head_idx.append(-1)
        elif kind == 'table':
            _, cap, header, rows_ = b
            if cap:
                new_elems.append(caption_p(cap))
                est_h.append(492); est_brk.append(False); est_head_idx.append(-1)
            new_elems.append(make_table(header, rows_))
            # 表高估算：按首行权重列宽粗算行数
            ncol = len(header)
            weights = [max(4, max([cell_text_width(header[c])] + [cell_text_width(r[c]) if c < len(r) else 0 for r in rows_])) for c in range(ncol)]
            tot = sum(weights)
            th = 460
            for r in [header] + rows_:
                lines = 1
                for c in range(ncol):
                    cap_units = max(6, int(weights[c] / tot * CONTENT_W / 90) - 2)
                    cw = cell_text_width(r[c] if c < len(r) else '')
                    lines = max(lines, -(-cw // cap_units))
                th += lines * 312 + 80
            est_h.append(th); est_brk.append(False); est_head_idx.append(-1)
            tail = E('p')
            pPr = E('pPr', tail)
            E('spacing', pPr, line=120, lineRule='exact')
            new_elems.append(tail)
            est_h.append(120); est_brk.append(False); est_head_idx.append(-1)
        elif kind == 'olist':
            for item in b[1]:
                new_elems.append(list_p(item, o_num_ids[oi], True))
                est_h.append(est_lines(item, 86) * 624); est_brk.append(False); est_head_idx.append(-1)
            oi += 1
        elif kind == 'ulist':
            for item in b[1]:
                new_elems.append(list_p(item, BULLET_NUMID, False))
                est_h.append(est_lines(item, 86) * 624); est_brk.append(False); est_head_idx.append(-1)
    for el in new_elems:
        body.insert(body_anchor, el)
        body_anchor += 1
    print('[5] body rebuilt: %d chapters + appendixA/B, %d elements' % (len(chapter_files), len(new_elems)))

    # —— Z-02：页码估算 → TOC 缓存条目 ——
    toc_pages = -(-(len(toc_registry) * 624 + 1500) // PAGE_H)
    base_page = 1 + 1 + toc_pages  # 封面 + 前置四表 + 目录
    page = base_page
    used = 0
    head_pages = [0] * len(toc_registry)
    for i, hgt in enumerate(est_h):
        if est_brk[i] and used > 0:
            page += 1
            used = 0
        while used + hgt > PAGE_H and hgt > 0:
            page += 1
            used = 0
            hgt -= PAGE_H
        used += max(0, hgt)
        hi = est_head_idx[i]
        if hi >= 0:
            head_pages[hi] = page
    est_total_pages = page

    def toc_entry_p(level, disp, bm, pg):
        style = {1: '12', 2: '14', 3: '9'}[level]
        lc, lf = {1: (0, 0), 2: (210, 441), 3: (420, 882)}[level]
        p = E('p')
        pPr = E('pPr', p)
        E('pStyle', pPr, val=style)
        tabs = E('tabs', pPr)
        E('tab', tabs, val='right', leader='dot', pos=8306)
        E('ind', pPr, leftChars=lc, left=lf, right=0, rightChars=0)
        r = E('r', p); E('fldChar', r, fldCharType='begin')
        r = E('r', p)
        it = E('instrText', r); it.set('{%s}space' % XML, 'preserve'); it.text = ' HYPERLINK \\l %s ' % bm
        r = E('r', p); E('fldChar', r, fldCharType='separate')
        r = E('r', p); T(r, disp)
        r = E('r', p); E('fldChar', r, fldCharType='end')
        r = E('r', p); E('tab', r)
        r = E('r', p); E('fldChar', r, fldCharType='begin')
        r = E('r', p)
        it = E('instrText', r); it.set('{%s}space' % XML, 'preserve'); it.text = ' PAGEREF %s \\h ' % bm
        r = E('r', p); E('fldChar', r, fldCharType='separate')
        r = E('r', p); T(r, str(pg), preserve=False)
        r = E('r', p); E('fldChar', r, fldCharType='end')
        return p

    # TOC 缓存条目插入 sdtContent（首两段与末段之间）
    scps = content.findall(q('p'))
    ins_anchor = list(content).index(scps[-1])
    for k, (level, disp, bm, _i) in enumerate(toc_registry):
        content.insert(ins_anchor + k, toc_entry_p(level, disp, bm, head_pages[k]))
    print('[5b] TOC cached entries prefilled: %d (est. body start p%d, total ~%dp, toc ~%dp)'
          % (len(toc_registry), base_page, est_total_pages, toc_pages))

    tree.write(doc_path, xml_declaration=True, encoding='UTF-8', standalone=True)

    # ---------- numbering.xml：追加有序/无序 num ----------
    num_path = os.path.join(WORK, 'word/numbering.xml')
    ntree = etree.parse(num_path)
    nroot = ntree.getroot()
    for e in nroot.findall(q('num')):
        assert int(e.get(q('numId'))) not in o_num_ids + [BULLET_NUMID]
    # 无序：num 99 -> abstract 26（bullet）
    etree.SubElement(nroot, q('num'))
    nroot[-1].set(q('numId'), str(BULLET_NUMID))
    etree.SubElement(nroot[-1], q('abstractNumId')).set(q('val'), '26')
    for nid in o_num_ids:
        num = etree.SubElement(nroot, q('num'))
        num.set(q('numId'), str(nid))
        etree.SubElement(num, q('abstractNumId')).set(q('val'), '10')
        lo = etree.SubElement(num, q('lvlOverride'))
        lo.set(q('ilvl'), '0')
        so = etree.SubElement(lo, q('startOverride'))
        so.set(q('val'), '1')
    ntree.write(num_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print('[6] numbering.xml: %d ordered-list numIds + 1 bullet numId' % len(olists))

    # ---------- styles.xml：附录标题样式（无编号） ----------
    sty_path = os.path.join(WORK, 'word/styles.xml')
    stree = etree.parse(sty_path)
    sroot = stree.getroot()
    def app_style(sid, name, based, lvl, sz):
        xml = ('<w:style xmlns:w="%s" w:type="paragraph" w:styleId="%s">'
               '<w:name w:val="%s"/><w:basedOn w:val="%s"/><w:next w:val="1"/><w:qFormat/>'
               '<w:pPr><w:keepNext/><w:keepLines/>'
               '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr>'
               '<w:spacing w:before="340" w:after="260" w:line="360" w:lineRule="auto"/>'
               '<w:outlineLvl w:val="%d"/></w:pPr>'
               '<w:rPr><w:rFonts w:ascii="微软雅黑" w:hAnsi="微软雅黑" w:eastAsia="微软雅黑" w:cs="微软雅黑"/>'
               '<w:b/><w:bCs/><w:sz w:val="%d"/><w:szCs w:val="%d"/></w:rPr></w:style>') % (W, sid, name, based, lvl, sz, sz)
        sroot.append(etree.fromstring(xml))
    app_style('40', 'Appendix Heading 1', '2', 0, 32)
    app_style('41', 'Appendix Heading 2', '3', 1, 28)
    app_style('42', 'Appendix Heading 3', '4', 2, 24)
    # 美观包⑥：toc1（章级条目）加粗
    for s in sroot.findall(q('style')):
        if s.get(q('styleId')) == '12':
            rPr = s.find(q('rPr'))
            if rPr is None:
                rPr = E('rPr', s)
            if rPr.find(q('b')) is None:
                b = etree.SubElement(rPr, q('b'))
                rPr.remove(b)
                rPr.insert(list(rPr).index(rPr.find(q('sz'))) if rPr.find(q('sz')) is not None else 0, b)
    stree.write(sty_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print('[7] styles.xml: appendix styles 40/41/42 + toc1 bold')

    # ---------- 页眉：文档标题（logo 右侧 tab 定位） ----------
    hdr_path = os.path.join(WORK, 'word/header1.xml')
    htree = etree.parse(hdr_path)
    hp = htree.getroot().find(q('p'))
    hruns = hp.findall(q('r'))
    # hruns: [空格run, logo run(含drawing), 长空格run, 标题run]
    assert len(hruns) >= 3
    title_run = hruns[-1]
    tt = title_run.find(q('t'))
    assert tt is not None and tt.text == '数据开发规范'
    tt.text = DOC_TITLE
    # 长空格 run 换成 tab（右制表位 9180 已在 pPr 中）
    spaces_run = hruns[-2]
    st = spaces_run.find(q('t'))
    assert st is not None and st.text.strip() == ''
    for child in list(spaces_run):
        spaces_run.remove(child)
    E('tab', spaces_run)
    htree.write(hdr_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print('[8] header rewritten')

    # ---------- 页脚：百丽国际 | 第 X 页, 共 N 页 | 科技中心 ----------
    ftr_path = os.path.join(WORK, 'word/footer1.xml')
    ftree = etree.parse(ftr_path)
    for t in ftree.getroot().iter(q('t')):
        if t.text and '百丽国际' in t.text:
            t.text = '百丽国际 | 第'
        elif t.text and t.text.startswith('页，共'):
            t.text = '页, 共'
        elif t.text and t.text == '页':
            t.text = '页 |'
        elif t.text is not None and t.text.strip() == '' and len(t.text) > 5:
            t.text = ' '
    # Z-02④：NUMPAGES 域缓存值预填估算总页数（域打开时刷新）
    seen_numpages_instr = False
    seen_sep_after_np = False
    for r in ftree.getroot().iter(q('r')):
        instr = r.find(q('instrText'))
        fc = r.find(q('fldChar'))
        if instr is not None and instr.text and 'NUMPAGES' in instr.text:
            seen_numpages_instr = True
        elif seen_numpages_instr and not seen_sep_after_np and fc is not None and fc.get(q('fldCharType')) == 'separate':
            seen_sep_after_np = True
        elif seen_sep_after_np:
            tt = r.find(q('t'))
            if tt is not None and fc is None:
                tt.text = str(est_total_pages)
                seen_numpages_instr = seen_sep_after_np = False  # 只改第一个（NUMPAGES 缓存）
            elif fc is not None and fc.get(q('fldCharType')) == 'end':
                seen_numpages_instr = seen_sep_after_np = False
    ftree.write(ftr_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print('[9] footer rewritten (NUMPAGES cached=%d)' % est_total_pages)

    # ---------- settings.xml：确认 updateFields ----------
    set_path = os.path.join(WORK, 'word/settings.xml')
    stree2 = etree.parse(set_path)
    sroot2 = stree2.getroot()
    uf = sroot2.find(q('updateFields'))
    if uf is None:
        uf = etree.SubElement(sroot2, q('updateFields'))
    uf.set(q('val'), 'true')
    stree2.write(set_path, xml_declaration=True, encoding='UTF-8', standalone=True)
    print('[10] settings.xml updateFields=true')

    # ---------- docProps/core.xml 标题 ----------
    core_path = os.path.join(WORK, 'docProps/core.xml')
    ctree = etree.parse(core_path)
    croot = ctree.getroot()
    dc = 'http://purl.org/dc/elements/1.1/'
    title_el = croot.find('{%s}title' % dc)
    if title_el is None:
        title_el = etree.SubElement(croot, '{%s}title' % dc)
    title_el.text = DOC_TITLE
    ctree.write(core_path, xml_declaration=True, encoding='UTF-8', standalone=True)

    # ---------- fontTable 补 NSimSun/Consolas ----------
    ft_path = os.path.join(WORK, 'word/fontTable.xml')
    fttree = etree.parse(ft_path)
    ftroot = fttree.getroot()
    have = {f.find(q('name')).get(q('val')) for f in ftroot.findall(q('font')) if f.find(q('name')) is not None}
    for fname in ('NSimSun', 'Consolas'):
        if fname not in have:
            fe = etree.SubElement(ftroot, q('font'))
            fe.set(q('name'), fname)
            etree.SubElement(fe, q('charset')).set(q('val'), '86' if fname == 'NSimSun' else '00')
            etree.SubElement(fe, q('family')).set(q('val'), 'modern')
            etree.SubElement(fe, q('pitch')).set(q('val'), 'fixed')
    fttree.write(ft_path, xml_declaration=True, encoding='UTF-8', standalone=True)

    # ---------- 打包 ----------
    if os.path.exists(OUT):
        os.remove(OUT)
    with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
        for base_dir, _, files in os.walk(WORK):
            for f in files:
                full = os.path.join(base_dir, f)
                rel = os.path.relpath(full, WORK)
                z.write(full, rel)
    shutil.copy2(OUT, DELIVER_COPY)
    print('[11] packed -> %s' % OUT)
    print('[11] copied -> %s' % DELIVER_COPY)
    # 统计信息返回
    n_tables = sum(1 for b in all_blocks if b[0] == 'table')
    n_cases = sum(1 for b in all_blocks if b[0] == 'case')
    n_olists = len(olists)
    stats = dict(tables=n_tables, cases=n_cases, olists=n_olists,
                 elems=len(new_elems), chapters=len(chapter_files),
                 toc_entries=len(toc_registry), est_total_pages=est_total_pages,
                 est_body_start=base_page, est_toc_pages=toc_pages,
                 appendix_order='ch01-ch11 -> appendix_a -> appendix_b')
    import json
    json.dump(stats, open(os.path.join(BASE, 'build_stats.json'), 'w'))
    print('[stats]', stats)

if __name__ == '__main__':
    build()
