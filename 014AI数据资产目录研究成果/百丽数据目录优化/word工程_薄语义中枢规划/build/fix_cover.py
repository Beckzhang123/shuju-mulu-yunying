# -*- coding: utf-8 -*-
"""V2.2 封面残留修复后处理（可复跑，附于 make_docx_v2 之后）"""
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy, sys

F = sys.argv[1] if len(sys.argv) > 1 else '薄语义中枢建设总体规划_中台变薄项目立项研究报告_V2.2.docx'
d = Document(F)

def rewrite_para(p, new_text):
    runs = list(p.runs)
    first = runs[0] if runs else None
    W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    rPr = copy.deepcopy(first._element.find(W+'rPr')) if first is not None else None
    for r in runs:
        r._element.getparent().remove(r._element)
    nr = OxmlElement('w:r')
    if rPr is not None: nr.append(rPr)
    t = OxmlElement('w:t'); t.text = new_text; t.set(qn('xml:space'), 'preserve')
    nr.append(t); p._element.append(nr)

paras = d.paragraphs
n = 0
if '前端界面' in paras[1].text or '薄语义中枢' not in paras[1].text:
    rewrite_para(paras[1], '薄语义中枢建设总体规划'); n += 1
if paras[2].text.strip() != '——中台变薄的项目立项研究':
    rewrite_para(paras[2], '——中台变薄的项目立项研究'); n += 1
for p in paras[:10]:
    if p.text.startswith('项目名称：') and '中台变薄与新体系建设' not in p.text:
        rewrite_para(p, '项目名称：中台变薄与新体系建设立项规划专项'); n += 1; break
for p in paras[:12]:
    if '数据治理组' in p.text or '数据中台部' not in p.text and p.text.strip().startswith('科技中心'):
        rewrite_para(p, '科技中心 数据中台部'); n += 1; break
t0 = d.tables[0]
if '双通道准入标尺' not in t0.rows[3].cells[1].text:
    c = t0.rows[3].cells[1]; c.text = ''
    r = c.paragraphs[0].add_run('回答"数据中台怎样越做越薄"与"新体系如何建立"双课题：双通道准入标尺、七接口协议、四层方法论栈、九大新体系、五层验收框架与八个项目的立项规划，经三阶段质量流程销号定稿。')
    r.font.size = Pt(9); n += 1
d.save(F)
print('fix_cover 修复处数:', n)
