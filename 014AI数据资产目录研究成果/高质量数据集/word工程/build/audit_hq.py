# -*- coding: utf-8 -*-
"""audit_hq.py — 《高质量数据集深度研究报告》V2.0 排版自检（适配自 09 工程 audit_docx.py）
检查项：可读回性 / 章节完整性 / 表格对账 / TOC 对账 / 封面前置表 / updateFields /
页眉页脚换名 / 引用块渲染 / 双落位 md5 / md块级粗对账
"""
import os, re, sys, json, zipfile, hashlib
from lxml import etree

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(BASE)
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def q(t): return '{%s}%s' % (W, t)

BUILD_DOCX = os.path.join(BASE, '高质量数据集深度研究报告_V2.0.docx')
DELIVER = '/workspace/AI数据资产目录研究成果/高质量数据集/高质量数据集深度研究报告_V2.0.docx'
DOC_TITLE = '高质量数据集深度研究报告'

results = []
def check(no, name, ok, detail):
    results.append((no, name, ok, detail))
    print(('PASS' if ok else 'FAIL'), '|', no, name, '|', detail)
    return ok

# ---------- 素材侧基准 ----------
chapter_files = sorted(f for f in os.listdir(os.path.join(PROJ, 'chapters')) if re.match(r'^ch\d+_', f))
src_paths = [os.path.join(PROJ, 'chapters', f) for f in chapter_files]
for ax in ('appendix_a.md', 'appendix_b.md'):
    src_paths.append(os.path.join(PROJ, ax))
md_texts = [open(p, encoding='utf-8').read() for p in src_paths]
md_all = '\n'.join(md_texts)
md_tables = len(re.findall(r'^\|[^\n]*\n\|[\s:\-|]+\|?\s*$', md_all, re.M))
md_h1 = len(re.findall(r'^# ', md_all, re.M))
md_h23 = len(re.findall(r'^#{2,3} ', md_all, re.M))
md_code_blocks = len(re.findall(r'^```', md_all, re.M)) // 2
md_quote_lines = len([ln for ln in md_all.split('\n') if ln.startswith('>')])

def h1_titles(text):
    return [re.sub(r'^第\d+章\s*', '', m.group(1).strip()) for m in re.finditer(r'^# (.+)$', text, re.M)]
EXPECT_H1 = []
for t in md_texts:
    EXPECT_H1.extend(h1_titles(t))

# ---------- 1. docx 可读回性 ----------
ok1 = True; d1 = []
try:
    zf = zipfile.ZipFile(BUILD_DOCX)
    bad = zf.testzip()
    ok1 = ok1 and bad is None
    d1.append('zip testzip=%s' % bad)
    from docx import Document
    doc = Document(BUILD_DOCX)
    d1.append('python-docx 读回成功，段落 %d 个，表格 %d 个' % (len(doc.paragraphs), len(doc.tables)))
except Exception as e:
    ok1 = False; d1.append('EXC %r' % e)
check(1, 'docx 可读回性（zip 完整 + python-docx 可读回）', ok1, '；'.join(d1))

# ---------- 2. 章节完整性（H1 标题逐一对账） ----------
try:
    doc = Document(BUILD_DOCX)
    all_text = '\n'.join(p.text for p in doc.paragraphs)
    missing = [t for t in EXPECT_H1 if t.split('  ')[-1] not in all_text]
    check(2, '章节完整性（%d 个 H1 全部落文）' % len(EXPECT_H1), len(missing) == 0,
          '缺失: %s' % missing if missing else '%d 个 H1 标题全部存在' % len(EXPECT_H1))
except Exception as e:
    check(2, '章节完整性', False, 'EXC %r' % e)

# ---------- 3. 表格数量对账（docx 表 = 前置4 + md表格） ----------
try:
    n_tbl = len(doc.tables)
    check(3, '表格数量对账', n_tbl == 4 + md_tables,
          'docx %d 表 = 前置4 + md %d（期望 %d）' % (n_tbl, md_tables, 4 + md_tables))
except Exception as e:
    check(3, '表格数量对账', False, 'EXC %r' % e)

# ---------- 4. TOC 条目对账 ----------
try:
    doc_xml = zipfile.ZipFile(BUILD_DOCX).read('word/document.xml').decode('utf-8')
    toc_entries = doc_xml.count('PAGEREF _Toc')
    expect_toc = md_h1 + md_h23
    check(4, 'TOC 缓存条目对账', toc_entries == expect_toc,
          'TOC 条目 %d，期望 H1 %d + H2/H3 %d = %d' % (toc_entries, md_h1, md_h23, expect_toc))
    upd = 'updateFields' in zipfile.ZipFile(BUILD_DOCX).read('word/settings.xml').decode('utf-8')
    check(4.1, 'settings.xml updateFields', upd, 'updateFields 存在=%s' % upd)
except Exception as e:
    check(4, 'TOC 缓存条目对账', False, 'EXC %r' % e)

# ---------- 5. 封面与前置四表字段抽查 ----------
try:
    # doc.paragraphs 不含表格内段落，需并入表格文本
    tbl_text = '\n'.join(c.text for t in doc.tables for r in t.rows for c in r.cells)
    full_text = all_text + '\n' + tbl_text
    cover_ok = DOC_TITLE[:6] in full_text and 'AI数据资产目录建设专项' in full_text
    ver_ok = 'V2.0' in full_text and 'AI-SJZC-2026-001' in full_text
    date_ok = '二零二六年十月' in full_text
    check(5, '封面/前置表字段', cover_ok and ver_ok and date_ok,
          '标题/项目名称=%s 版本V2.0+编号=%s 日期=%s' % (cover_ok, ver_ok, date_ok))
except Exception as e:
    check(5, '封面/前置表字段', False, 'EXC %r' % e)

# ---------- 6. 页眉换名与残留检查 ----------
try:
    hdr = zipfile.ZipFile(BUILD_DOCX).read('word/header1.xml').decode('utf-8')
    core = zipfile.ZipFile(BUILD_DOCX).read('docProps/core.xml').decode('utf-8')
    hdr_ok = DOC_TITLE in hdr and '数据开发规范' not in hdr
    core_ok = DOC_TITLE in core
    resid = '数据开发规范' in doc_xml
    check(6, '页眉/core 标题换名', hdr_ok and core_ok and not resid,
          'header1=%s core=%s 正文残留旧名=%s' % (hdr_ok, core_ok, resid))
except Exception as e:
    check(6, '页眉/core 标题换名', False, 'EXC %r' % e)

# ---------- 7. 引用块渲染（绿边框属性 + 浅绿底） ----------
try:
    # 边框/底色绿色为 XML 属性形式（w:color="00B900" / w:fill="00B900"），rPr 中才是元素形式
    n_green = doc_xml.count('w:color="00B900"') + doc_xml.count('w:fill="00B900"') + doc_xml.count('<w:color w:val="00B900"')
    quote_bg = doc_xml.count('F2FBF2')
    check(7, '引用块/引导词绿色元素', n_green > 30 and quote_bg >= md_quote_lines,
          '绿色属性/元素=%d 处（含28表头绿底），浅绿底段=%d（md引用行 %d）' % (n_green, quote_bg, md_quote_lines))
except Exception as e:
    check(7, '引用块渲染', False, 'EXC %r' % e)

# ---------- 8. 双落位 md5 一致 ----------
try:
    m1 = hashlib.md5(open(BUILD_DOCX, 'rb').read()).hexdigest()
    m2 = hashlib.md5(open(DELIVER, 'rb').read()).hexdigest()
    check(8, '双落位 md5 一致', m1 == m2, '%s / %s' % (m1[:12], m2[:12]))
except Exception as e:
    check(8, '双落位 md5', False, 'EXC %r' % e)

# ---------- 9. md 块级粗对账（段落文本抽检：md 纯文本行在 docx 中存在率） ----------
try:
    sample_lines = []
    for ln in md_all.split('\n'):
        s = ln.strip()
        if (s and not s.startswith(('#', '|', '>', '```', '-', '*', '·', '【案例'))
                and not re.match(r'^\d+\.\s', s) and len(s) > 30):
            sample_lines.append(re.sub(r'\*\*|`', '', s))
    hit = sum(1 for s in sample_lines if s[:30] in all_text)
    ratio = hit / max(1, len(sample_lines))
    check(9, 'md→docx 内容保真（长段落抽检命中率）', ratio > 0.97,
          '抽检 %d 行，命中 %d（%.1f%%）' % (len(sample_lines), hit, ratio * 100))
except Exception as e:
    check(9, '内容保真抽检', False, 'EXC %r' % e)

n_fail = sum(1 for _, _, ok, _ in results if not ok)
print('\n==== 审计结果：%d 项检查，%d 项 FAIL ====' % (len(results), n_fail))
sys.exit(1 if n_fail else 0)
