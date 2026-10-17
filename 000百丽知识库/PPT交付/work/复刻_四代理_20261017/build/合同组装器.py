# -*- coding: utf-8 -*-
"""主控合同组装器 v2：合并 A_facts.json 与 B_relations.json 生成四页 page_plan 合同。
清洗规则：中文动词→Kimi英文关系枚举；复合形状引用(如"100,108")取首个int；节点/来源撞号去重；
reading_path 为 B 的叙述列表→映射到实际节点ID序列。binding 与 semantic 证据分层不混写。
"""
import json, sys, hashlib, re
from pathlib import Path

BASE = Path(__file__).parent.parent
A = json.load(open(BASE/'analysis/A_facts.json', encoding='utf8'))
B = json.load(open(BASE/'analysis/B_relations.json', encoding='utf8'))
SRC_SHA = A['source_sha256']
MASTER_LAYOUT = 'slide→slideLayout17→slideMaster2→theme2'

VERB_MAP = {'先后':'sequence','范围':'scope','依赖':'depends_on','汇聚':'converges','反馈':'feedback',
            '包含':'contains','并列':'parallel','映射':'maps_to','支持':'supports','判断':'decision','转化':'transforms'}

def first_shape(v):
    """"100,108" 或 100 或 None → 首个int或None"""
    if v is None: return None
    if isinstance(v, int): return v
    m = re.search(r'(\d+)', str(v))
    return int(m.group(1)) if m else None

def build_page(pno, bpage):
    facts = A['pages'][f'p{pno}']
    inv, nodes, seen = [], [], set()

    def add_source(sid, label, role, critical=True):
        if sid in seen: return
        seen.add(sid)
        inv.append({'id': sid, 'decision': 'kept', 'critical': critical, 'evidence_refs': ['native', 'semantics']})
        nodes.append({'id': f'n{pno}_{sid.split("-")[1]}', 'label': str(label)[:40], 'role': role, 'source_refs': [sid]})

    for item in bpage['content_items']:
        sid_raw = first_shape(item.get('shape_id'))
        if sid_raw is None: continue
        role = {'action':'action_node','object':'business_object','result':'output_state','condition':'condition',
                'scope':'scope','nav':'navigation'}.get(item.get('type'), 'native_object_role_requires_context')
        add_source(f'p{pno}-{sid_raw}', item['text'], role, bool(item.get('critical', True)))
    for cx in facts.get('cxn_detail', []):
        add_source(f'p{pno}-{cx["cxn_id"]}', cx.get('name', f'connector{cx["cxn_id"]}'), 'connector', False)

    bind_map = {cx['cxn_id']: cx for cx in facts.get('cxn_detail', [])}
    node_ids = {n['id'] for n in nodes}
    edges, dropped = [], []
    for e in bpage['edges']:
        f_sh, t_sh = first_shape(e.get('from_shape')), first_shape(e.get('to_shape'))
        verb = VERB_MAP.get(e['verb'])
        if f_sh is None or t_sh is None or verb is None:
            dropped.append(e['edge_id']); continue
        fn, tn = f'n{pno}_{f_sh}', f'n{pno}_{t_sh}'
        if fn not in node_ids or tn not in node_ids:
            # 端点形状未入清单（如复合第二段）——补影子节点
            for sid, nid in ((f_sh, fn), (t_sh, tn)):
                if nid not in node_ids:
                    node_ids.add(nid)
                    sid_full = f'p{pno}-{sid}'
                    if sid_full not in seen:
                        seen.add(sid_full)
                        inv.append({'id': sid_full, 'decision': 'kept', 'critical': False, 'evidence_refs': ['native']})
                    nodes.append({'id': nid, 'label': f'源形状{sid}', 'role': 'native_object', 'source_refs': [sid_full]})
        cid = e.get('connector_shape_id')
        binding_level, bind_note = 'D', '无边承载（文字/空间关系）'
        if cid is not None:
            cx = bind_map.get(cid)
            if cx is not None:
                b, en = (cx.get('begin') or {}).get('id'), (cx.get('end') or {}).get('id')
                if b is not None and en is not None:
                    binding_level, bind_note = 'E1', f'cxn{cid}双端绑定{b}→{en}'
                elif b is not None or en is not None:
                    binding_level, bind_note = 'E1-partial', f'cxn{cid}单端({cx.get("class")})'
                else:
                    binding_level, bind_note = 'D', f'cxn{cid}无绑定,视觉指向D'
        semantic_level = 'E1' if e['status'] == 'CONFIRMED_by_text' else 'D'
        status = 'CONFIRMED' if (binding_level == 'E1' and semantic_level == 'E1') else ('UNRESOLVED' if semantic_level == 'D' else 'INFERRED')
        edges.append({
            'id': f'e{pno}_{e["edge_id"]}', 'from': fn, 'to': tn, 'relation': verb,
            'critical': bool(e.get('critical', True)), 'status': status,
            'evidence_level': 'E2' if status == 'CONFIRMED' else 'D',
            'binding_evidence': {'level': binding_level, 'note': bind_note},
            'semantic_evidence': {'level': semantic_level, 'note': str(e.get('note',''))[:120]},
            'source_refs': [f'p{pno}-{cid}'] if cid is not None and f'p{pno}-{cid}' in seen else [f'p{pno}-{f_sh}'],
            'evidence_refs': ['native', 'semantics'],
            'qualification': str(e.get('note',''))[:160]
        })
    # reading_path: 叙述列表 → 节点序列（取关键形状序列：沿 must_preserve 与核心边的骨架）
    rp_nodes = [n['id'] for n in nodes if n['role'] in ('navigation',)][:1] + \
               [f'n{pno}_{s}' for s in (bpage.get('reading_path_shapes') or []) if f'n{pno}_{s}' in node_ids]
    if not rp_nodes:
        rp_nodes = [edges[0]['from'], edges[0]['to']] if edges else (node_ids and [list(node_ids)[0]])
    focus = [e['to'] for e in edges if e.get('critical') and e['status'] == 'CONFIRMED'][:3] or \
            (edges and [edges[0]['to']])
    plan = {
        'schema': 'page-plan-v2.2', 'claim': bpage['one_sentence'],
        'audience': '数据治理方法设计与业务协作者', 'use_context': '桌面高密度方法论阅读（复刻复原模式）',
        'master': {'source': str(BASE/'evidence/源副本_锁定.pptx'), 'layout': MASTER_LAYOUT},
        'primary_relation': VERB_MAP.get(bpage.get('primary_relation',''), 'converges'),
        'evidence_artifacts': [
            {'id': 'native', 'path': str(BASE/'analysis/A_facts.json'),
             'sha256': hashlib.sha256((BASE/'analysis/A_facts.json').read_bytes()).hexdigest()},
            {'id': 'semantics', 'path': str(BASE/'analysis/B_relations.json'),
             'sha256': hashlib.sha256((BASE/'analysis/B_relations.json').read_bytes()).hexdigest()},
        ],
        'source_inventory': inv, 'coverage': {'expected_items': len(inv), 'evidence_refs': ['native'],
            'scope': f'{len(inv)}个源对象清单（含连接器）；不是业务概念数'},
        'nodes': nodes, 'edges': edges, 'reading_path': rp_nodes[:14], 'focus_ids': focus[:4],
        'encodings': bpage.get('encodings') or [
            {'meaning': '阶段导航', 'channels': ['shape','position','label','color'], 'scope': f'p{pno} local'},
            {'meaning': '动作与成果区分', 'channels': ['label','proximity','container'], 'scope': f'p{pno} local'},
        ],
        'checks': {k: {'status': 'UNKNOWN', 'reason': '尚未执行——按门禁逐步落地'} for k in
                   ['content','relationships','native_objects','master_inheritance','overflow',
                    'thumbnail','grayscale','reading_path','counterexample']},
        'unresolved': bpage.get('unknowns', []),
        'notice': f'复刻合同（复原模式）p{pno}：保留源稿方向/绑定/角色；由A/B证据组装，D推断保留不补绑；落选边{len(dropped)}条'
    }
    return plan, dropped

import importlib.util
spec = importlib.util.spec_from_file_location('dpv', '/workspace/.claude/skills/ZhangBaili_PPT/scripts/design_plan_validator.py')
dpv = importlib.util.module_from_spec(spec); spec.loader.exec_module(dpv)

for pno_str, bpage in B['pages'].items():
    pno = int(pno_str[1:])
    plan, dropped = build_page(pno, bpage)
    out = BASE/f'contract/page_plan_p{pno}.json'
    json.dump(plan, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    r = dpv.validate(plan, base_dir=str(BASE/'contract'))
    print(f"p{pno}: {len(plan['source_inventory'])}来源 {len(plan['nodes'])}节点 {len(plan['edges'])}边(落选{len(dropped)}) | contract={r['contract_status']} delivery={r['delivery_status']} blocking={len(r['blocking'])}")
    for err in r['errors'][:4]: print('   ERR:', err)
    json.dump(r, open(BASE/f'contract/validator_p{pno}.json','w',encoding='utf8'), ensure_ascii=False, indent=1)
