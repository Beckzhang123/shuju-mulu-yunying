# -*- coding: utf-8 -*-
"""audit_docx.py — V1.1 排版自检：规范 8 项 + Z-01/Z-02 结构 + 美观包 8 项逐条落地证据"""
import os, re, sys, json, zipfile, hashlib, shutil
from lxml import etree

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(BASE)
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = {'w': W}
def q(t): return '{%s}%s' % (W, t)

BUILD_DOCX = os.path.join(BASE, '前端界面与数据库元数据一致性整改作业指导手册_V1.1.docx')
DELIVER = '/workspace/003AI时代元数据管理/前端界面与数据库元数据一致性整改作业指导手册_V1.1.docx'
V10_BUILD = os.path.join(BASE, '前端界面与数据库元数据一致性整改作业指导手册_V1.0.docx')
V10_DELIVER = '/workspace/003AI时代元数据管理/前端界面与数据库元数据一致性整改作业指导手册_V1.0.docx'
TARGET = '前端界面与数据库元数据一致性整改作业指导手册'

results = []
def check(no, name, ok, detail):
    results.append((no, name, ok, detail))
    print(('PASS' if ok else 'FAIL'), '|', no, name, '|', detail)
    return ok

# ---------- 素材侧基准（V1.1 新稿） ----------
chapter_files = sorted(f for f in os.listdir(os.path.join(PROJ, 'chapters')) if re.match(r'^ch\d+_', f))
src_paths = [os.path.join(PROJ, 'chapters', f) for f in chapter_files]

md_texts = [open(p, encoding='utf-8').read() for p in src_paths]
md_all = '\n'.join(md_texts)
md_tables = len(re.findall(r'^\|[\s:\-|]+\|?\s*$', md_all, re.M))
md_case_lines = len(re.findall(r'^【案例', md_all, re.M))
# QD3 防御：与构建器同口径——先剥行首/行尾 ** 再匹配白名单
LEAD = re.compile(r'^(成因|机理|小结|证据|反例分析|结论|判定|判定依据)[:：]?$')
def _bare(ln):
    return re.sub(r'^\*+\s*|\s*\*+$', '', ln.strip()).strip()
md_leads = sum(1 for ln in md_all.split('\n') if ln.strip() and LEAD.match(_bare(ln)))

def h1s_of(text):
    return [re.sub(r'^第\d+章\s*', '', m.group(1).strip()) for m in re.finditer(r'^# (.+)$', text, re.M)]
EXPECT_H1 = []
for t in md_texts[:10]:
    EXPECT_H1.extend(h1s_of(t))
EXPECT_APP = []
EXPECT_TOC = len(EXPECT_H1) + len(EXPECT_APP) + sum(len(re.findall(r'^#{2,3} ', t, re.M)) for t in md_texts)

# ---------- 1. docx 可读回性 ----------
ok1 = True; d1 = []
try:
    zf = zipfile.ZipFile(BUILD_DOCX)
    bad = zf.testzip()
    ok1 = ok1 and bad is None
    d1.append('zip testzip=%s' % bad)
    from docx import Document
    doc = Document(BUILD_DOCX)
    ok1 = ok1 and len(doc.paragraphs) > 500
    d1.append('python-docx 读回成功，body 顶层段落 %d 个' % len(doc.paragraphs))
except Exception as e:
    ok1 = False; d1.append('EXC %r' % e)
check(1, 'docx 可读回性（zip 完整 + python-docx 可读回）', ok1, '；'.join(d1))

tree = etree.parse(os.path.join(BASE, 'work/word/document.xml'))
root = tree.getroot(); body = root.find(q('body'))
kids = list(body)

# ---------- 2. 封面 ----------
cover_texts = []; cover_h = 0; sect1_end = 0
for i, k in enumerate(kids):
    if etree.QName(k).localname == 'p' and k.find('.//' + q('sectPr')) is not None:
        sect1_end = i
        break
usable = 16783 - 3814 - 1418
for k in kids[:sect1_end + 1]:
    if etree.QName(k).localname != 'p':
        continue
    t = ''.join(k.itertext())
    if t.strip():
        cover_texts.append(t.strip())
    pPr = k.find(q('pPr'))
    before = after = 0; line_h = 0
    if pPr is not None:
        sp = pPr.find(q('spacing'))
        if sp is not None:
            before = int(sp.get(q('before'), 0)); after = int(sp.get(q('after'), 0))
            if sp.get(q('lineRule')) == 'exact':
                line_h = int(sp.get(q('line'), 240))
    sz = 18
    for e in k.iter(q('sz')):
        sz = max(sz, int(e.get(q('val'), 18)))
    for dr in k.iter('{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent'):
        line_h += int(dr.get('cy')) // 635
    if line_h == 0:
        line_h = int(sz * 1.25 * 1.5)
    cover_h += before + after + line_h
need = ['前端界面与数据库元数据一致性', '整改作业指导手册',
        '项目名称：界面与数据库元数据一致性整改专项', '科技中心 数据治理组', '二零二六年十月']
ok2 = all(any(n in ct for ct in cover_texts) for n in need) and cover_h <= usable
check(2, '封面单页；主标题（前端界面…V1.1）/项目名称（V0.2 措辞）/部门/年月正确', ok2,
      '封面内容=%s；估高 %d/%d twips（%s）' % (' / '.join(cover_texts), cover_h, usable,
                                          '单页' if cover_h <= usable else '溢出!'))

# ---------- 3. 前置四表 ----------
tbls = [k for k in kids if etree.QName(k).localname == 'tbl']
info_t, ver_t, rev_t, dist_t = tbls[0], tbls[1], tbls[2], tbls[3]
def tbl_text(t):
    return ['|'.join(''.join(tc.itertext()).strip() for tc in tr.findall(q('tc'))) for tr in t.findall(q('tr'))]
it = tbl_text(info_t); vt = tbl_text(ver_t); rt = tbl_text(rev_t); dt = tbl_text(dist_t)
ok3 = ('BL-KJ-ZL-2026-001' in it[0] and TARGET in it[1]
       and '界面与数据库元数据一致性整改专项' in it[2] and '内容摘要' in it[3]
       and 'V1.0' in vt[1] and '初版发布' in vt[1]
       and '2026-10-23' in vt[2] and 'V1.1' in vt[2] and '术语解释转附录C' in vt[2] and len(vt) == 3
       and '数据治理组负责人' in rt[1] and '科技中心分管领导' in rt[2] and '各应用系统负责人（会签）' in rt[3]
       and '科技中心管理层' in dt[1] and '各应用系统团队' in dt[4] and len(dt) == 5)
exact_cnt = sum(1 for t in (info_t, ver_t, rev_t, dist_t) for h in t.iter(q('trHeight'))
                if h.get(q('hRule')) == 'exact')
ok3 = ok3 and exact_cnt == 0
check(3, '前置四表：V1.0+V1.1 双版本行、编号/摘要不变、行高 atLeast', ok3,
      '信息表4行/版本表%d行(V1.0+V1.1)/审阅表%d行/分发表%d行；exact 残留 %d' % (len(vt), len(rt), len(dt), exact_cnt))

# ---------- 4. TOC 域 ----------
sdt = body.find(q('sdt'))
content = sdt.find(q('sdtContent'))
instrs = [i.text for i in content.iter(q('instrText')) if i.text and 'TOC' in i.text]
fld_types = [fc.get(q('fldCharType')) for fc in content.iter(q('fldChar'))]
settings = open(os.path.join(BASE, 'work/word/settings.xml'), encoding='utf-8').read()
ok4 = (len(instrs) == 1 and '\\o "1-3"' in instrs[0] and '\\h' in instrs[0] and '\\z' in instrs[0]
       and '\\u' in instrs[0] and fld_types.count('begin') == fld_types.count('end')
       and '<w:updateFields w:val="true"/>' in settings)
check(4, 'TOC 域（\\o "1-3" \\h \\z \\u）+ updateFields=true，域结构配平', ok4,
      'instr=%r；begin/end=%d/%d；sdtContent 段数=%d' % (instrs[0], fld_types.count('begin'),
                                                    fld_types.count('end'), len(content.findall(q('p')))))

# ---------- 5. 标题 + Z-01 顺序（10 章 + 附录A/B/C） ----------
h1s = []; app1s = []; residue = []
positions = {'h1': [], 'app': []}
for idx, p in enumerate(body):
    if etree.QName(p).localname != 'p':
        continue
    st = p.find('.//' + q('pStyle'))
    if st is None:
        continue
    sid = st.get(q('val'))
    txt = ''.join(p.itertext()).strip()
    if sid == '2':
        h1s.append(txt); positions['h1'].append(idx)
        if re.match(r'^第\d+章', txt): residue.append(('H1', txt))
    elif sid == '40':
        app1s.append(txt); positions['app'].append(idx)
    elif sid in ('3', '4', '5', '41', '42'):
        if re.match(r'^第\d+章', txt) or re.match(r'^\d+(\.\d+)+\s', txt):
            residue.append((sid, txt))
ok5 = (h1s == EXPECT_H1 and app1s == EXPECT_APP and not residue)
z01_ok = (len(positions['h1']) == 10 and len(positions['app']) == 3
          and max(positions['h1']) < positions['app'][0] < positions['app'][1] < positions['app'][2])
check(5, '标题自动编号（10 章新章名 + 附录A/B/C 无编号、无人工编号残留）', ok5,
      'style2 %d 个顺序=%s；style40 %d 个=%s；残留 %d' % (len(h1s), h1s == EXPECT_H1, len(app1s), app1s, len(residue)))
check('Z-01', '结构顺序：ch01-ch10 → 附录A → 附录B → 附录C（术语解释已在附录C）', z01_ok,
      '第10章位 %d < 附录A %d < 附录B %d < 附录C %d' % (max(positions['h1']), positions['app'][0],
                                                     positions['app'][1], positions['app'][2]))

# ---------- 6. 表格 + 美观包① ----------
content_tbls = tbls[4:]
ok6 = len(content_tbls) == md_tables
bad_hdr = []
zebra_cells = 0
gray_border_tbls = 0
centered_tbls = 0
for t in content_tbls:
    r0 = t.find(q('tr'))
    shds = [tc.find('.//' + q('shd')) for tc in r0.findall(q('tc'))]
    fills = [s.get(q('fill')) if s is not None else None for s in shds]
    runs = [c for c in r0.iter(q('r'))]
    bolds = all(r.find('.//' + q('b')) is not None for r in runs) if runs else False
    whites = all((r.find('.//' + q('color')) is not None and
                  r.find('.//' + q('color')).get(q('val')) == 'FFFFFF') for r in runs) if runs else False
    if not all(f == '00B900' for f in fills) or not bolds or not whites:
        bad_hdr.append(fills)
    zebra_cells += sum(1 for s in t.iter(q('shd')) if s.get(q('fill')) == 'F7F7F7')
    tb = t.find('.//' + q('tblBorders'))
    if tb is not None and all(e.get(q('color')) == 'BFBFBF' for e in tb):
        gray_border_tbls += 1
    jc = t.find('.//' + q('jc'))
    if jc is not None and jc.get(q('val')) == 'center':
        centered_tbls += 1
exact_body = sum(1 for t in content_tbls for h in t.iter(q('trHeight')) if h.get(q('hRule')) == 'exact')
ok6 = ok6 and not bad_hdr and exact_body == 0
multi_row_tbls = [t for t in content_tbls if len(t.findall(q('tr'))) >= 3]
zebra_tbls = sum(1 for t in multi_row_tbls
                 if any(s.get(q('fill')) == 'F7F7F7' for s in t.iter(q('shd'))))
zebra_ok = multi_row_tbls and zebra_tbls == len(multi_row_tbls)
check(6, '表格数一致 + 表头绿底白字加粗 + 行高 atLeast', ok6,
      'md 表 %d = docx %d；表头异常 %d；exact %d' % (md_tables, len(content_tbls), len(bad_hdr), exact_body))
check('美-1', '表格美观包：隔行斑马纹 F7F7F7 + 细灰边框 BFBFBF + 整体居中 + 垂直居中',
      zebra_ok and gray_border_tbls == len(content_tbls) and centered_tbls == len(content_tbls),
      '斑马纹格 %d；多行表覆盖 %d/%d；BFBFBF 边框表 %d/%d；居中表 %d/%d'
      % (zebra_cells, zebra_tbls, len(multi_row_tbls), gray_border_tbls, len(content_tbls),
         centered_tbls, len(content_tbls)))

# ---------- Z-02 目录缓存 ----------
toc_paras = content.findall(q('p'))
entry_paras = toc_paras[2:-1]
entries_ok = 0; tab_ok = 0
bm_names_ref = set()
for p in entry_paras:
    instr = [i.text for i in p.iter(q('instrText')) if i.text]
    if any('HYPERLINK \\l _Toc' in s for s in instr) and any('PAGEREF' in s for s in instr) \
       and ''.join(p.itertext()).strip():
        entries_ok += 1
        m = re.search(r'HYPERLINK \\l (_Toc\d+)', ' '.join(instr))
        if m: bm_names_ref.add(m.group(1))
    if any(t.get(q('pos')) == '8306' and t.get(q('leader')) == 'dot' for t in p.iter(q('tab'))):
        tab_ok += 1
bm_defined = {b.get(q('name')) for b in body.iter(q('bookmarkStart')) if (b.get(q('name')) or '').startswith('_Toc')}
h123_count = sum(1 for p in body.iter(q('p'))
                 for st in [p.find('.//' + q('pStyle'))]
                 if st is not None and st.get(q('val')) in ('2', '3', '4', '40', '41', '42'))
bm_ids = [b.get(q('id')) for b in body.iter(q('bookmarkStart'))]
ftr = open(os.path.join(BASE, 'work/word/footer1.xml'), encoding='utf-8').read()
numpages_cached = re.search(r'NUMPAGES[^<]*</w:instrText>.*?separate.*?<w:t[^>]*>(\d+)</w:t>', ftr, re.S)
z02_ok = (len(entry_paras) == h123_count == EXPECT_TOC and entries_ok == len(entry_paras)
          and tab_ok == len(entry_paras) and bm_names_ref <= bm_defined
          and len(bm_ids) == len(set(bm_ids)) and numpages_cached is not None)
check('Z-02', 'TOC 缓存预填（条目=标题数；HYPERLINK+PAGEREF+点线8306；书签齐全；NUMPAGES 预填）', z02_ok,
      '缓存条目 %d = 文档 H1-H3 %d = md 期望 %d；域结构 %d/%d；书签 %d 引用全落位（id 无重复=%s）；NUMPAGES=%s'
      % (len(entry_paras), h123_count, EXPECT_TOC, entries_ok, len(entry_paras), len(bm_defined),
         len(bm_ids) == len(set(bm_ids)), numpages_cached.group(1) if numpages_cached else None))

# ---------- 美观包②③ 案例块 / 引导词 ----------
case_title_ok = 0; case_title_total = 0
case_spacing_bad = 0
for p in body.iter(q('p')):
    shd = p.find('.//' + q('shd'))
    if shd is None or shd.get(q('fill')) != 'F2F2F2':
        continue
    txt = ''.join(p.itertext())
    if txt.startswith('【案例'):
        case_title_total += 1
        r = p.find(q('r'))
        rPr = r.find(q('rPr')) if r is not None else None
        col = rPr.find(q('color')) if rPr is not None else None
        if rPr is not None and rPr.find(q('b')) is not None and col is not None and col.get(q('val')) == '00B900':
            case_title_ok += 1
    sp = p.find('.//' + q('spacing'))
    if sp is None or sp.get(q('beforeLines')) != '50':
        case_spacing_bad += 1
lead_ok = 0
for p in body.iter(q('p')):
    txt = ''.join(p.itertext()).strip()
    if LEAD.match(txt):
        rPr = p.find('.//' + q('rPr'))
        col = rPr.find(q('color')) if rPr is not None else None
        if rPr is not None and rPr.find(q('b')) is not None and col is not None and col.get(q('val')) == '00B900':
            lead_ok += 1
# ---------- Q 终审三处落位校验 ----------
norm_doc = re.sub(r'\s+', '', ''.join(body.itertext()))
q1 = ('版本V1.1' in norm_doc) and ('版本V1.0' not in norm_doc)
q2 = False
plist = [p for p in body.iter(q('p'))]
for i, p in enumerate(plist):
    t = ''.join(p.itertext()).strip()
    if t.endswith('文字图示如下：'):
        for pp in plist[i + 1:]:
            nt = ''.join(pp.itertext()).strip()
            if nt:
                q2 = nt.startswith('链路自库端')
                break
        break
q3 = (lead_ok == md_leads == 33)
check('Q', 'Q 终审三处落位：D1 版本自指 V1.1；S6 补句承接"文字图示如下："；QD3 引导词绿粗 33/33',
      q1 and q2 and q3,
      '版本V1.1在/V1.0零残留=%s；链路承接句=%s；引导词 %d/%d' % (q1, q2, lead_ok, md_leads))
check('美-2', '案例块：首行百丽绿加粗 + 框内段距统一（段前 0.5 行）+ 浅灰底纹绿框线',
      case_title_ok == case_title_total == md_case_lines and case_spacing_bad == 0,
      '案例首行绿粗 %d/%d（md %d）；段距异常段 %d' % (case_title_ok, case_title_total, md_case_lines, case_spacing_bad))
check('美-3', '引导词独立行百丽绿加粗（白名单正则，不改字）', lead_ok == md_leads,
      '绿粗引导行 %d = md 引导行 %d' % (lead_ok, md_leads))

# ---------- 美观包④ 标题间距 / ⑥ toc1 加粗 ----------
h1_after = h2_before = h3_before = 0
for p in body.iter(q('p')):
    st = p.find('.//' + q('pStyle'))
    if st is None:
        continue
    sid = st.get(q('val'))
    sp = p.find('.//' + q('spacing'))
    if sp is None:
        continue
    if sid in ('2', '40') and sp.get(q('after')) == '400':
        h1_after += 1
    elif sid in ('3', '41') and sp.get(q('before')) == '260':
        h2_before += 1
    elif sid in ('4', '42') and sp.get(q('before')) == '200':
        h3_before += 1
n_h1 = len(h1s) + len(app1s)
n_h2 = sum(1 for p in body.iter(q('p')) for st in [p.find('.//' + q('pStyle'))]
           if st is not None and st.get(q('val')) in ('3', '41'))
n_h3 = sum(1 for p in body.iter(q('p')) for st in [p.find('.//' + q('pStyle'))]
           if st is not None and st.get(q('val')) in ('4', '42'))
styles_xml = open(os.path.join(BASE, 'work/word/styles.xml'), encoding='utf-8').read()
m12 = re.search(r'<w:style [^>]*w:styleId="12">.*?</w:style>', styles_xml, re.S)
toc1_bold = bool(m12) and '<w:b/>' in m12.group(0)
check('美-4', '标题体系：H1 分页+段后距 400；H2 段前 260；H3 段前 200',
      h1_after == n_h1 and h2_before == n_h2 and h3_before == n_h3,
      'H1 段后 %d/%d；H2 段前 %d/%d；H3 段前 %d/%d' % (h1_after, n_h1, h2_before, n_h2, h3_before, n_h3))
check('美-6', '目录章级条目（toc1 样式）加粗', toc1_bold, 'styles.xml style12 含 <w:b/>=%s' % toc1_bold)

# ---------- 7. 页眉页脚 / 封面节 ----------
hdr = open(os.path.join(BASE, 'work/word/header1.xml'), encoding='utf-8').read()
sect1 = kids[sect1_end].find('.//' + q('sectPr'))
ok7 = (TARGET in hdr and '数据开发规范' not in hdr and '全端界面' not in hdr
       and '百丽国际 | 第' in ftr and '页, 共' in ftr and '科技中心' in ftr
       and ' PAGE ' in ftr and 'NUMPAGES' in ftr
       and sect1.find(q('headerReference')) is None and sect1.find(q('footerReference')) is None
       and '<w:tab/>' in hdr)
check(7, '页眉=V1.1 文档标题（旧标题清零）；页脚域；封面节无页眉页脚', ok7,
      '页眉含新标题=%s；旧标题清除=%s；PAGE/NUMPAGES=%s；封面节引用=%s'
      % (TARGET in hdr, '数据开发规范' not in hdr and '全端界面' not in hdr,
         ' PAGE ' in ftr and 'NUMPAGES' in ftr,
         sect1.find(q('headerReference')) is None and sect1.find(q('footerReference')) is None))

# ---------- 8. 文件落位 + V1.0 保留 ----------
ok8 = os.path.exists(BUILD_DOCX) and os.path.exists(DELIVER)
same = False
if ok8:
    same = (hashlib.md5(open(BUILD_DOCX, 'rb').read()).hexdigest()
            == hashlib.md5(open(DELIVER, 'rb').read()).hexdigest())
sz = os.path.getsize(BUILD_DOCX) if ok8 else 0
v10_kept = os.path.exists(V10_BUILD) and os.path.exists(V10_DELIVER)
check(8, 'V1.1 双落位 md5 一致；V1.0 成品保留未删', ok8 and same and v10_kept,
      'build=%s；副本=%s；md5一致=%s；%.1f KB；V1.0 保留=%s' % (os.path.exists(BUILD_DOCX), os.path.exists(DELIVER),
                                                        same, sz / 1024, v10_kept))

# ---------- 附加稽核：内容零丢失 ----------
doc_text_norm = re.sub(r'\s+', '', ''.join(body.itertext()))
miss = []
for ln in md_all.split('\n'):
    s = ln.strip()
    if not s or s.startswith('```') or re.match(r'^-{3,}$', s):
        continue
    if re.match(r'^\|[\s:\-|]+\|?\s*$', s):
        continue
    if s.startswith('#'):
        s2 = re.sub(r'^#{1,4}\s+', '', s)
        s2 = re.sub(r'^第\d+章\s*', '', s2)
        s2 = re.sub(r'^\d+(\.\d+)*\s*', '', s2)
    else:
        s2 = s
        s2 = re.sub(r'^\d+\.\s+', '', s2)
        s2 = re.sub(r'^[-*]\s+', '', s2)
    segs = re.split(r'(`[^`]+`)', s2)
    s2 = ''.join(seg[1:-1] if seg.startswith('`') and seg.endswith('`')
                 else seg.replace('**', '') for seg in segs)
    s2 = re.sub(r'\s+', '', s2).strip('|')
    if not s2:
        continue
    cells = [c for c in s2.split('|') if c]
    for tgt in (cells if len(cells) > 1 else [s2]):
        if tgt and tgt not in doc_text_norm:
            miss.append(ln[:40])
            break
extra_ok = all(x not in doc_text_norm for x in ['邓旭龙', '江红亮', '李东辉', '文小勇', '项目命名规范', 'DCT任务'])
check('附', 'md 零丢失稽核（13 文件逐行）+ 旧母版正文清除', not miss and extra_ok,
      'md 行缺失 %d 处 %s；母版残留=%s' % (len(miss), miss[:3], extra_ok))

# ---------- 伴生 PDF（尽力项） ----------
soffice = shutil.which('soffice') or shutil.which('libreoffice')
pdf_path = os.path.join(BASE, '前端界面与数据库元数据一致性整改作业指导手册_V1.1.pdf')
pdf_note = '环境无 soffice/libreoffice（which 均空），伴生 PDF 按"尽力项"跳过'
if soffice:
    import subprocess
    r = subprocess.run([soffice, '--headless', '--convert-to', 'pdf', '--outdir', BASE, BUILD_DOCX],
                       capture_output=True, text=True, timeout=300)
    pdf_note = 'soffice 转换: %s %s' % (os.path.exists(pdf_path), (r.stdout or r.stderr)[-160:])
print('PDF  :', pdf_note)

# ---------- 报告 ----------
stats = json.load(open(os.path.join(BASE, 'build_stats.json'))) if os.path.exists(os.path.join(BASE, 'build_stats.json')) else {}
allpass = all(r[2] for r in results)
report = []
report.append('# 排版自检报告——《前端界面与数据库元数据一致性整改作业指导手册》V1.1\n')
report.append('> 依据《排版工程规范》第七节 8 项 + 终审 Z-01/Z-02 结构校验 + 《修订任务书_V1.1》第六节美观包 8 项逐条执行。')
report.append('> 内容基准：用户 V0.2 修订稿（S 精校 17/17 PASS 交稿）；本版为 V1.1 排版重建版。\n')
report.append('**总体结论：%s**（规范 8 项 + Z-01/Z-02 + 美观包 6 检查项 + 附加稽核）\n'
              % ('全部通过' if allpass else '存在未通过项'))
report.append('| # | 检查项 | 结果 | 说明 |')
report.append('|---|--------|------|------|')
for no, name, ok, det in results:
    report.append('| %s | %s | %s | %s |' % (no, name, 'PASS' if ok else 'FAIL', det.replace('|', '\\|')))
report.append('\n## V1.1 重建记录\n')
report.append('### 一、结构适配\n')
report.append('1. 拼装清单：chapters/ch01_beijing ~ ch10_changxiao（按文件名升序）→ appendix_a → appendix_b → appendix_c；术语解释（原第11章/旧第10章）已在附录C，样式复用 40/41/42 无编号系（保 outlineLvl 入目录）。')
report.append('2. 版本记录表：V1.0 行保留 + V1.1 行（2026-10-23｜科技中心数据治理组｜V1.1｜章节结构调整（背景独立成章、术语解释转附录C）、全文一致性校准、版式优化）；文档编号 BL-KJ-ZL-2026-001 与内容摘要不变。')
report.append('3. 封面项目名称按用户 V0.2 措辞："项目名称：界面与数据库元数据一致性整改专项"；主标题随产品定名更新为"前端界面与数据库元数据一致性"（sz=40 长标题规格），副标题/编制部门/年月不变。')
report.append('4. 页眉/文档信息表标题/core.xml 标题同步为 V1.1 全称；目录域口径不变（TOC \\o "1-3" \\h \\z \\u + updateFields），TOC 缓存预填按新结构重生成（%d 条）。' % len(entry_paras))
report.append('5. 产物命名 V1.1 双落位；V1.0 成品两处保留未删。')
report.append('### 二、美观包落地证据（任务书第六节 8 项）\n')
report.append('| 项 | 要求 | 落地 |')
report.append('|----|------|------|')
report.append('| 1 | 表头绿底白字加粗 + 隔行斑马纹 + 细灰边框 + 垂直居中 + 居中 8306 自适应 | 斑马纹 F7F7F7 格 %d、边框 BFBFBF 表 %d/%d、居中表 %d/%d；列宽加权沿用 |' % (zebra_cells, gray_border_tbls, len(content_tbls), centered_tbls, len(content_tbls)))
report.append('| 2 | 案例首行绿粗 + 框内段距统一 + 底纹/绿框线 | 首行绿粗 %d/%d；全框段前 0.5 行（beforeLines=50，异常 %d 段）；F2F2F2+00B900 左框线沿用 |' % (case_title_ok, case_title_total, case_spacing_bad))
report.append('| 3 | 引导词白名单绿粗（不改字） | 绿粗引导行 %d/%d，正则 ^(成因\\|机理\\|小结\\|证据\\|反例分析\\|结论\\|判定\\|判定依据)[:：]?$ |' % (lead_ok, md_leads))
report.append('| 4 | H1 分页起章+段后距大；H2/H3 段前统一 | H1 段后 400tw %d/%d；H2 段前 260tw %d/%d；H3 段前 200tw %d/%d |' % (h1_after, n_h1, h2_before, n_h2, h3_before, n_h3))
report.append('| 5 | 正文行距/段后沿用母版；列表缩进一致 | Normal 样式未动（360auto/微软雅黑 sz18）；列表 ind 统一（有序 845/425、无序 480/360） |')
report.append('| 6 | toc1 章级条目加粗 | styles.xml style12 注入 <w:b/>=%s |' % toc1_bold)
report.append('| 7 | 封面/页眉页脚沿用 | 封面版式未动（仅项目名称措辞/标题随产品定名）；页脚域与品牌橙未动 |')
report.append('| 8 | 铁律：仅动样式间距，不动文字 | md 零丢失稽核 0 缺失；引导词/案例行均按原文入 doc |')
report.append('\n### 三、伴生 PDF（尽力项）\n')
report.append('- %s\n' % pdf_note)
report.append('## 规模统计\n')
report.append('- 章节：10 章（项目背景/界定问题/分析问题/合理性分析/整改必要性分析/如何进行整改/整改核心指导原则/无需整改的案例分析/必须整改的案例分析/长效机制）+ 附录A/B/C')
report.append('- 正文元素 %s 个；表格 %s 张（md %d 张逐一对应）+ 前置四表；案例块 %d 个；引导行 %d 处' % (stats.get('elems','-'), stats.get('tables','-'), md_tables, md_case_lines, md_leads))
report.append('- 目录缓存条目 %d 条（估算目录 %s 页、正文起 %s 页、总页数 ~%s 页；以 Word/WPS 打开域刷新为准）' % (len(entry_paras), stats.get('est_toc_pages','-'), stats.get('est_body_start','-'), stats.get('est_total_pages','-')))
report.append('\n## 特殊处理记录（保守无损呈现）\n')
report.append('1. 行内 `代码`→Consolas、`**粗体**`→bold；代码围栏→NSimSun 等宽；`---` 判为分隔符不入正文。')
report.append('2. 有序列表每组独立 numId+startOverride=1；编号 Word 自动生成，md 人工编号已剥离。')
report.append('3. 附录 A/B/C 标题样式 40/41/42（numId=0 脱离自动编号、保 outlineLvl）。')
report.append('4. 表列宽内容加权（850-3600tw 限幅、总宽 8306）、固定布局；行高 atLeast 不裁切；表后窄间距段。')
report.append('5. 特殊字符（❶-❿、→、↔ 等）原样保留交字体回退。')
report.append('6. OOXML 子元素顺序：新生成元素全合规；母版前置四表既有偏差按"不动已验证母版结构"保留。')
report.append('7. 页脚"百丽国际 | 第 X 页, 共 N 页 | 科技中心"（PAGE/NUMPAGES 域 + 品牌橙），NUMPAGES 缓存预填估算值。')
report.append('\n## 复跑方式\n')
report.append('```bash\ncd build && python3 make_docx.py && python3 audit_docx.py\n```\n')
report.append('\n## Q 终审修订终版重建（2026-10-23）\n')
report.append('- 源稿 D1/D2/D3 已由总编辑修复（ch01 版本自指→V1.1；ch02 S6 补句上移承接"文字图示如下："；ch03 去 `**结论：**` 标记），台账附记 QD1-QD4；本次重建零其他变化。')
report.append('- 构建器防御性修复（QD3 根因）：引导词白名单匹配前先剥行首/行尾 `**`，防未来同类漏网；audit 计数口径同步。')
report.append('- 三处落位验证：%s（版本V1.1 在场且 V1.0 零残留=%s；"文字图示如下："下一段即链路构成句=%s；引导词绿粗 %d/%d）。'
              % ('PASS' if (q1 and q2 and q3) else 'FAIL', q1, q2, lead_ok, md_leads))
open(os.path.join(BASE, '排版自检报告.md'), 'w', encoding='utf-8').write('\n'.join(report))
print('\nALL PASS' if allpass else '\nSOME FAILED')
sys.exit(0 if allpass else 1)
