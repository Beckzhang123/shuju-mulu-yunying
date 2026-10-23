# -*- coding: utf-8 -*-
"""绑定前向引用回填补丁（修 E1 P1：单遍顺序构建时 cxn 先于绑定目标 → stCxn/endCxn 丢失）
独立补丁：不修改 三源构建器.py 本体；对已建对照稿直接回填（幂等，可重跑）。
用法: python replica_binding_backfill.py <源标签> <任务根目录>
原理: 以 A_facts cxn_detail 为地面真值，按 id_map 定位复刻页对应 cxnSp，缺失的 stCxn/endCxn
      按 A 原值（id 经 id_map 映射、idx 原值）lxml 注入；A 里本就单端/无绑定的保持原样（不补绑）。
"""
import json, sys
from pathlib import Path
from lxml import etree
from pptx import Presentation

BASE = Path(sys.argv[2]) if len(sys.argv) > 2 else None  # 任务根目录（含 analysis/build/evidence）
if BASE is None:
    print("用法: python replica_binding_backfill.py <源标签> <任务根目录>"); raise SystemExit(1)
NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}

def main(tag):
    facts = json.load(open(BASE/f'analysis/A_{tag}_facts.json', encoding='utf8'))
    id_maps = json.load(open(BASE/f'build/{tag}_id_maps.json', encoding='utf8'))
    doc = BASE/f'build/{tag}_复刻对照稿.pptx'
    prs = Presentation(str(doc))
    slides = list(prs.slides)
    n = len(facts['pages'])
    fixed = missing_map = 0
    report = []
    for pno in range(1, n+1):
        pk = f'p{pno}'
        fp = facts['pages'].get(pk) or facts['pages'].get(pno)
        if not fp or not fp.get('cxn_detail'): continue
        rep = slides[2*pno-1]
        smap = (id_maps.get(pk) or {}).get('src_to_new', {})
        # 复刻页 cxnSp 清单（按文档序）
        rep_cxns = rep._element.findall(f'.//{{{NS["p"]}}}cxnSp')
        rep_ids = []
        for c in rep_cxns:
            cnv = c.find(f'.//{{{NS["p"]}}}cNvCxnSpPr')
            rep_ids.append(c.find(f'.//{{{NS["p"]}}}cNvPr').get('id'))
        for c in fp['cxn_detail']:
            cid = str(c['cxn_id'])
            new_cid = smap.get(cid)
            if not new_cid:
                missing_map += 1; continue
            # 找复刻 cxnSp（新生成 id）
            target = None
            for rc in rep_cxns:
                if rc.find(f'.//{{{NS["p"]}}}cNvPr').get('id') == str(new_cid):
                    target = rc; break
            if target is None: continue
            cnv = target.find(f'.//{{{NS["p"]}}}cNvCxnSpPr')
            if cnv is None: continue
            # 复刻页全对象 id 清单（含组深拷贝成员 +100000 偏移）
            rep_obj_ids = {x.get('id') for x in rep._element.findall(f'.//{{{NS["p"]}}}cNvPr')}
            for side in ('begin', 'end'):
                ax = (c.get(side) or {})
                src_id, idx = ax.get('id'), ax.get('idx', '0')
                if src_id is None: continue          # 源本就单端/无绑定——不补绑
                tagname = 'stCxn' if side == 'begin' else 'endCxn'
                if cnv.find(f'{{{NS["a"]}}}{tagname}') is not None: continue  # 已有
                new_target = smap.get(str(src_id))
                if not new_target:
                    # 情形1: 深拷贝组原样带入源 id（未进 id_map）——原值直寻
                    # 情形2: 坑8 组深拷贝 id 偏移 +100000
                    cand_order = [str(src_id), str(int(src_id) + 100000)]
                    new_target = next((c for c in cand_order if c in rep_obj_ids), None)
                    if not new_target:
                        missing_map += 1; continue
                el = etree.SubElement(cnv, f'{{{NS["a"]}}}{tagname}')
                el.set('id', str(new_target)); el.set('idx', str(idx))
                fixed += 1
                report.append(f'{pk} cxn{cid} {tagname}→对象{src_id}(复刻{new_target}{"·组内" if str(new_target)!=smap.get(str(src_id)) else ""}) idx={idx}')
    prs.save(str(doc))
    print(f'{tag}: 回填 {fixed} 个绑定端点（源无绑定不补：纪律；映射缺失 {missing_map}）')
    (BASE/f'build/{tag}_绑定回填记录.txt').write_text('\n'.join(report) or '无需回填', encoding='utf8')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '源1')
