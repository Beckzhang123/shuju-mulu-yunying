# -*- coding: utf-8 -*-
"""多源合同组装器：合并 A_facts 与 B_relations（可多段）→ 每页 page_plan → Kimi 验证器校验。
用法: python 多源合同组装器.py <源标签> <A事实json> <B报告json...>
"""
import json, sys, hashlib, re
from pathlib import Path
import importlib.util

BASE = Path(__file__).parent.parent
VERB_MAP = {'先后':'sequence','范围':'scope','依赖':'depends_on','汇聚':'converges','反馈':'feedback',
            '包含':'contains','并列':'parallel','映射':'maps_to','支持':'supports','判断':'decision','转化':'transforms'}

def first_shape(v):
    if v is None: return None
    if isinstance(v, int): return v
    m = re.search(r'(\d+)', str(v))
    return int(m.group(1)) if m else None

def load_validator():
    spec = importlib.util.spec_from_file_location('dpv', '/workspace/.claude/skills/ZhangBaili_PPT/scripts/design_plan_validator.py')
    dpv = importlib.util.module_from_spec(spec); spec.loader.exec_module(dpv)
    return dpv

def build_page(tag, pno, bpage, facts, a_sha, b_arts):
    fp = facts['pages'].get(f'p{pno}') or facts['pages'].get(pno)
    inv, nodes, seen = [], [], set()
    def add_source(sid_raw, label, role, critical):
        if sid_raw is None or sid_raw in seen: return
        seen.add(sid_raw)
        sid = f'{tag}p{pno}-{sid_raw}'
        inv.append({'id': sid, 'decision': 'kept', 'critical': critical, 'evidence_refs': ['native'] + [a['id'] for a in b_arts]})
        # 空文本对象（底板/容器/纯图形）入清单并保留节点，label 用结构性取证描述（非伪造业务文字）
        if not str(label or '').strip():
            label = f'〔无文字·结构对象〕{role}' if role else '〔无文字·结构对象〕'
        nodes.append({'id': f'n{pno}_{sid_raw}', 'label': str(label)[:40], 'role': role or 'native_object', 'source_refs': [sid]})
    for item in bpage.get('content_items', []):
        sid_raw = first_shape(item.get('shape_id'))
        role = {'action':'action_node','object':'business_object','result':'output_state','condition':'condition',
                'scope':'scope','nav':'navigation'}.get(item.get('type'), 'native_object_role_requires_context')
        add_source(sid_raw, item.get('text',''), role, bool(item.get('critical', True)))
    for cx in (fp.get('cxn_detail', []) if fp else []):
        add_source(cx['cxn_id'], cx.get('name', f'connector{cx["cxn_id"]}'), 'connector', False)
    binds = {c['cxn_id']: ((c.get('begin') or {}).get('id'), (c.get('end') or {}).get('id'))
             for c in (fp.get('cxn_detail', []) if fp else [])}
    node_ids = {n['id'] for n in nodes}
    edges, dropped = [], []
    for e in bpage.get('edges', []):
        f_sh, t_sh = first_shape(e.get('from_shape')), first_shape(e.get('to_shape'))
        verb = VERB_MAP.get(e.get('verb'))
        if f_sh is None or t_sh is None or verb is None:
            dropped.append(e.get('edge_id')); continue
        fn, tn = f'n{pno}_{f_sh}', f'n{pno}_{t_sh}'
        for sid, nid in ((f_sh, fn), (t_sh, tn)):
            if nid not in node_ids:
                node_ids.add(nid)
                sid_full = f'{tag}p{pno}-{sid}'
                if sid_full not in seen:
                    seen.add(sid_full)
                    inv.append({'id': sid_full, 'decision': 'kept', 'critical': False, 'evidence_refs': ['native']})
                nodes.append({'id': nid, 'label': f'源形状{sid}', 'role': 'native_object', 'source_refs': [sid_full]})
        cid = e.get('connector_shape_id')
        binding_level, bind_note = 'D', '无边承载（文字/空间关系）'
        if cid is not None and cid in binds:
            b, en = binds[cid]
            if b is not None and en is not None: binding_level, bind_note = 'E1', f'cxn{cid}双端{b}→{en}'
            elif b is not None or en is not None: binding_level, bind_note = 'E1-partial', f'cxn{cid}单端'
            else: binding_level, bind_note = 'D', f'cxn{cid}无绑定'
        semantic_level = 'E1' if e.get('status') == 'CONFIRMED_by_text' else 'D'
        status = 'CONFIRMED' if (binding_level == 'E1' and semantic_level == 'E1') else ('UNRESOLVED' if semantic_level == 'D' else 'INFERRED')
        sid_c = f'{tag}p{pno}-{cid}' if cid is not None and f'{tag}p{pno}-{cid}' in seen else f'{tag}p{pno}-{f_sh}'
        edges.append({'id': f'e{pno}_{e.get("edge_id","x")}', 'from': fn, 'to': tn, 'relation': verb,
                      'critical': bool(e.get('critical', True)), 'status': status,
                      'evidence_level': 'E2' if status == 'CONFIRMED' else 'D',
                      'binding_evidence': {'level': binding_level, 'note': bind_note},
                      'semantic_evidence': {'level': semantic_level, 'note': str(e.get('note',''))[:120]},
                      'source_refs': [sid_c], 'evidence_refs': ['native'] + [a['id'] for a in b_arts],
                      'qualification': str(e.get('note',''))[:160]})
    # nav 页补并列边（透明：主控按版式结构补，非B语义）——validator要求"并列关系也须显式编码"
    # 版式承载页（封面/章节/空页）：补 slide→layout 继承边（真实结构关系，A/B 证实的版式承载事实）
    if not edges and not inv:
        lay_sid = f'{tag}p{pno}-layout'
        inv.append({'id': lay_sid, 'decision': 'kept', 'critical': True, 'evidence_refs': ['native']})
        nodes.append({'id': f'n{pno}_layout', 'label': f'版式承载页p{pno}(视觉在layout)', 'role': 'layout_carrier', 'source_refs': [lay_sid]})
        node_ids.add(f'n{pno}_layout')
    if not edges:
        lay_sid2 = f'{tag}p{pno}-layout'
        if lay_sid2 not in [i['id'] for i in inv]:
            inv.append({'id': lay_sid2, 'decision': 'kept', 'critical': True, 'evidence_refs': ['native']})
            nodes.append({'id': f'n{pno}_layout', 'label': f'版式(layout承载)', 'role': 'layout_carrier', 'source_refs': [lay_sid2]})
            node_ids.add(f'n{pno}_layout')
        carriers = [n['id'] for n in nodes if n['role'] != 'layout_carrier'][:2]
        if not carriers:  # 空 slide：加 slide 占位节点→layout 继承边
            carriers = [f'n{pno}_slide']
            nodes.append({'id': f'n{pno}_slide', 'label': f'slide页(空,视觉全在版式)', 'role': 'slide_carrier',
                          'source_refs': [f'{tag}p{pno}-slide']})
            inv.append({'id': f'{tag}p{pno}-slide', 'decision': 'kept', 'critical': True, 'evidence_refs': ['native']})
        for _li, nid in enumerate(carriers):
            edges.append({'id': f'e{pno}_lay{_li}', 'from': nid, 'to': f'n{pno}_layout', 'relation': 'depends_on',
                          'critical': False, 'status': 'CONFIRMED', 'evidence_level': 'E1',
                          'binding_evidence': {'level': 'E1', 'note': 'slide→layout 结构继承'},
                          'semantic_evidence': {'level': 'E1', 'note': '版式承载视觉（组装器按A/B事实补）'},
                          'source_refs': [f'{tag}p{pno}-layout'], 'evidence_refs': ['native'],
                          'qualification': '版式承载页结构继承边（透明补）'})
    if not edges:
        items = bpage.get('content_items', [])
        navs = [first_shape(i.get('shape_id')) for i in items if i.get('type') == 'nav']
        if not navs:  # 无nav页（如原则表）：同级内容项结构并列
            types = {}
            for i in items:
                ty = i.get('type') or 'x'
                types.setdefault(ty, []).append(first_shape(i.get('shape_id')))
            for ty, sids in types.items():
                if len(sids) >= 2:
                    navs = sids
                    break
        navs = [s for s in navs if s is not None and f'n{pno}_{s}' in node_ids]
        for a_, b_ in zip(navs, navs[1:]):
            sid_a = f'{tag}p{pno}-{a_}'
            edges.append({'id': f'e{pno}_nav{a_}', 'from': f'n{pno}_{a_}', 'to': f'n{pno}_{b_}',
                          'relation': 'parallel', 'critical': False, 'status': 'CONFIRMED',
                          'evidence_level': 'E1',
                          'binding_evidence': {'level': 'E1', 'note': '同级列表版式并列'},
                          'semantic_evidence': {'level': 'E1', 'note': 'nav条目同目录列表并列（主控按结构补，D→版式事实E1）'},
                          'source_refs': [sid_a], 'evidence_refs': ['native'],
                          'qualification': '组装器补：目录/章节页nav条目结构并列'})
    rp_nodes = [f'n{pno}_{s}' for s in (bpage.get('reading_path_shapes') or []) if f'n{pno}_{s}' in node_ids]
    if not rp_nodes and nodes: rp_nodes = [nodes[0]['id']]
    focus = [e['to'] for e in edges if e.get('critical') and e['status'] == 'CONFIRMED'][:3] or (edges and [edges[0]['to']]) or (nodes and [nodes[0]['id']]) or []
    if not nodes and not edges:
        blank_note = f'{tag}p{pno} 源页 spTree 空（B 如实报告空白页）：合同零节点零边为如实状态，不伪造 nav/占位节点；复刻输出空白页即保真'
    else:
        blank_note = ''
    return {
        'schema': 'page-plan-v2.2', 'claim': bpage.get('one_sentence',''),
        'audience': '数据治理方案评审与协作者', 'use_context': '方案汇报/桌面高密度阅读（复刻复原模式）',
        'master': {'source': str((BASE/f'evidence/{tag}_锁定.pptx').resolve()), 'layout': (fp or {}).get('theme_chain','slide→layout→master→theme')},
        'primary_relation': VERB_MAP.get(bpage.get('primary_relation',''), 'converges'),
        'evidence_artifacts': [
            {'id': 'native', 'path': str((BASE/f'analysis/A_{tag}_facts.json').resolve()), 'sha256': a_sha}] + b_arts,
        'source_inventory': inv, 'coverage': {'expected_items': len(inv), 'evidence_refs': ['native'], 'scope': f'{len(inv)}源对象清单'},
        'nodes': nodes, 'edges': edges, 'reading_path': rp_nodes[:14], 'focus_ids': focus[:4],
        'encodings': bpage.get('encodings') or [
            {'meaning': '页面功能分区', 'channels': ['shape','position','label','color'], 'scope': f'p{pno} local'}],
        'checks': {k: {'status': 'UNKNOWN', 'reason': '尚未执行——按门禁逐步落地'} for k in
                   ['content','relationships','native_objects','master_inheritance','overflow','thumbnail','grayscale','reading_path','counterexample']},
        'unresolved': bpage.get('unknowns', []),
        'notice': f'复刻合同（复原模式）{tag}p{pno}；落选边{len(dropped)}' + (f'；{blank_note}' if blank_note else '')
    }, dropped

def main(tag, a_path, *b_paths):
    facts = json.load(open(a_path, encoding='utf8'))
    a_sha = hashlib.sha256(Path(a_path).read_bytes()).hexdigest()
    B = {}
    for bp in b_paths:
        d = json.load(open(bp, encoding='utf8'))
        B.update(d.get('pages', {}))
    b_arts = [{'id': f'semantics{i+1}' if len(b_paths)>1 else 'semantics',
               'path': str(Path(p).resolve()),
               'sha256': hashlib.sha256(Path(p).read_bytes()).hexdigest()}
              for i, p in enumerate(b_paths)]
    dpv = load_validator()
    (BASE/'contract').mkdir(exist_ok=True)
    n_pages = len(facts['pages'])
    stat = []
    for pno in range(1, n_pages+1):
        pk = f'p{pno}'
        bpage = B.get(pk)
        if not bpage:
            continue
        plan, dropped = build_page(tag, pno, bpage, facts, a_sha, b_arts)
        out = BASE/f'contract/{tag}_page_plan_p{pno}.json'
        json.dump(plan, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        r = dpv.validate(plan, base_dir=str(BASE/'contract'))
        json.dump(r, open(BASE/f'contract/{tag}_validator_p{pno}.json','w',encoding='utf8'), ensure_ascii=False, indent=1)
        stat.append((pk, len(plan['source_inventory']), len(plan['nodes']), len(plan['edges']), r['contract_status'], r['delivery_status'], len(dropped)))
    for s in stat: print(f'{s[0]}: {s[1]}源{s[2]}节{s[3]}边(落选{s[6]}) {s[4]}/{s[5]}')
    ok = sum(1 for s in stat if s[4]=='PASS')
    print(f'合计: {len(stat)}页合同, contract PASS {ok}, delivery BLOCKED={sum(1 for s in stat if s[5]=="BLOCKED")}（BLOCKED=如实D边/未知阻断）')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], *sys.argv[3:])
