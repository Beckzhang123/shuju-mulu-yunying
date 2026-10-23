# -*- coding: utf-8 -*-
"""嵌套组克隆通用清理（复现脚本：E2 复现性缺口修复，效果已经 E2 全量对账验证）
现象: 深拷贝嵌套组时外层组也被平铺克隆到顶层（重叠不可见、渲染无差，但对象账虚增：
      源3 p5 曾多 341 sp/48 组）。
修法: 以源组树为准——源里为嵌套（非顶层）的组名集合，复刻页顶层直属同名组、
      且组内存在同名嵌套真身 → 删顶层克隆。
用法: python replica_group_clone_cleanup.py <源标签> <任务根目录> [页码逗号列表|auto]
纪律: 删前双重防御（嵌套真身存在才删）；删后必须复验递归 sp/grpSp/cxnSp 与 A facts 对账 + 复渲染。
"""
import sys, json
from pathlib import Path
from pptx import Presentation

BASE = Path(sys.argv[2]) if len(sys.argv) > 2 else None  # 任务根目录（含 analysis/build/evidence）
if BASE is None:
    print("用法: python replica_group_clone_cleanup.py <源标签> <任务根目录> [页码|auto]"); raise SystemExit(1)
NS = '{http://schemas.openxmlformats.org/presentationml/2006/main}'

def nested_names(tree):
    names = set()
    def walk(parent, depth):
        for g in parent.findall(f'{NS}grpSp'):
            if depth >= 1:
                names.add(g.find(f'.//{NS}cNvPr').get('name'))
            walk(g, depth + 1)
    walk(tree, 0)
    return names

def find_clone_pages(tag, facts, R, S, n):
    """自动定位克隆页：复刻递归 sp 数 != A counts.sp_recursive"""
    bad = []
    for pno in range(1, n + 1):
        c = (facts['pages'].get(f'p{pno}', {}) or {}).get('counts', {})
        rec = c.get('sp_recursive')
        r_sp = len(R[2*pno-1]._element.findall(f'.//{NS}sp'))
        if rec is not None and r_sp != rec:
            bad.append(pno)
    return bad

def main(tag, pages_arg='auto'):
    facts = json.load(open(BASE/f'analysis/A_{tag}_facts.json', encoding='utf8'))
    n = len(facts['pages'])
    rep_path = BASE/f'build/{tag}_复刻对照稿.pptx'
    prs = Presentation(str(rep_path))
    S = list(Presentation(str(BASE/f'evidence/{tag}_锁定.pptx')).slides)
    R = list(prs.slides)
    pages = find_clone_pages(tag, facts, R, S, n) if pages_arg == 'auto' else sorted(int(x) for x in pages_arg.split(','))
    print(f'{tag} 待清理页: {pages}')
    removed = {}
    for pno in pages:
        stree = S[pno-1]._element.find(f'{NS}cSld/{NS}spTree')
        rtree = R[2*pno-1]._element.find(f'{NS}cSld/{NS}spTree')
        nested = nested_names(stree)
        tops = rtree.findall(f'{NS}grpSp')
        for g in tops:
            gname = g.find(f'.//{NS}cNvPr').get('name')
            if gname in nested:
                has_real = any(
                    g2.find(f'.//{NS}cNvPr').get('name') == gname
                    for tg_ in tops if tg_ is not g
                    for g2 in tg_.findall(f'.//{NS}grpSp'))
                if has_real:
                    rtree.remove(g)
                    removed.setdefault(f'p{pno}', []).append(gname)
    if removed:
        prs.save(str(rep_path))
        print(f'{tag} 已删克隆: {removed}')
    # 复验
    prs2 = Presentation(str(rep_path))
    R2 = list(prs2.slides)
    bad = [(pno, (facts['pages'].get(f'p{pno}', {}) or {}).get('counts', {}).get('sp_recursive'),
            len(R2[2*pno-1]._element.findall(f'.//{NS}sp')))
           for pno in range(1, n+1)
           if (facts['pages'].get(f'p{pno}', {}) or {}).get('counts', {}).get('sp_recursive') is not None
           and len(R2[2*pno-1]._element.findall(f'.//{NS}sp')) != (facts['pages'].get(f'p{pno}', {}) or {}).get('counts', {}).get('sp_recursive')]
    print(f'{tag} 复验 sp 不一致页: {bad or "无✓"}（若仍有，为非克隆类差异，单独诊断勿重跑本脚本）')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else 'auto')
