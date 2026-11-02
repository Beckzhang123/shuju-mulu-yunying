# -*- coding: utf-8 -*-
"""V2.1 报告终审：可读/封面/四表/TOC域/标题结构/页眉页脚"""
import zipfile, re
from docx import Document

F = '薄语义中枢建设总体规划_中台变薄项目立项研究报告_V2.1.docx'
ok = fail = 0
def chk(no, name, passed, detail=''):
    global ok, fail
    print(('PASS' if passed else 'FAIL'), '|', no, name, '|', detail)
    ok += passed; fail += (not passed)

# 1 zip 完整 + docx 可读
zf = zipfile.ZipFile(F); bad = zf.testzip()
d = Document(F)
chk(1, 'zip/docx 可读', bad is None and len(d.paragraphs) > 50, f'坏文件={bad}, 段数={len(d.paragraphs)}')

full_xml = zf.read('word/document.xml').decode('utf-8')
heads = [p.text for p in d.paragraphs if p.style.name.startswith('Heading') and p.text.strip()]
h1 = [h for h in heads if re.match(r'^\d+(\.\d+)?\s', h) and '.' not in h.split()[0]]
# 2 封面要素
cover_txt = '\n'.join(p.text for p in d.paragraphs[:40])
chk(2, '封面要素(标题/部门/年月)', ('薄语义中枢建设总体规划' in cover_txt) and ('数据中台部' in cover_txt or '科技中心' in cover_txt) and ('二零二六' in cover_txt),
    '标题在封面' if '薄语义中枢建设总体规划' in cover_txt else '缺标题')
# 3 前置四表
vt = None
for tbl in d.tables[:6]:
    cells = [c.text for c in tbl.rows[0].cells] if tbl.rows else []
    if any('版本' in c for c in cells) or (len(tbl.rows)>1 and 'V2.1' in tbl.rows[1].cells[-1].text if len(tbl.rows[1].cells)>0 else False):
        vt = tbl; break
ver_found = any('V2.1' in row.cells[2].text for row in vt.rows[1:]) if vt and len(vt.rows)>1 and len(vt.rows[1].cells)>2 else False
chk(3, '版本表含 V1.0/V2.1', ver_found, f'前置表数={len(d.tables[:6])}')
# 4 TOC 域
has_toc = 'TOC \\o "1-3"' in full_xml and 'updateFields' in zf.read('word/settings.xml').decode('utf-8')
chk(4, 'TOC 域+updateFields', has_toc)
# 5 章结构
expect_kw = ['管理摘要', '意图理解', '课题一', '课题二', 'TRIZ', '风险', '结论', '附 A', '附 B']
body_txt = '\n'.join(heads)
missing = [k for k in expect_kw if k not in body_txt]
chk(5, '九章+附录结构齐', not missing, f'缺={missing}' if missing else f'标题数={len(heads)}')
# 6 表格数
chk(6, '表格数>=10(九体系/项目/折算/验收等)', len(d.tables) >= 10, f'{len(d.tables)} 表')
# 7 页眉页脚
hdr = d.sections[0].header.paragraphs[0].text if d.sections[0].header.paragraphs else ''
chk(7, '页眉含标题', '薄语义中枢' in hdr or DOC_TITLE if False else ('薄语义中枢' in hdr), hdr[:30])
print(f'\n通过 {ok} / 失败 {fail}')
