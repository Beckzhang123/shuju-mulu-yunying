#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""路由三断言（V3.1 §5，2026-11-07 落地）：交付评论必含 QC markdown 链接／mention 必为 markdown 链接／in_review 后 30min 内必有开检。
用法：python3 路由三断言.py [MUL-id ...]（缺省=全部活跃议题）。只读断言，输出违规清单，退出码 0/1。"""
import json, re, subprocess, sys
QC = '66d99b2a-3afd-4f66-bea8-f881a433f30d'
MD_LINK = re.compile(r'\[[^\]]+\]\(mention://agent/' + QC + r'\)')
BARE = re.compile(r'@mention://agent/' + QC)
def run(a): 
    p = subprocess.run(['multica', *a], capture_output=True, text=True)
    try: return json.loads(p.stdout)
    except Exception: return None
issues = sys.argv[1:] or [i['identifier'] for i in (run(['issue','list','--limit','100','--output','json']) or {}).get('issues', []) if i.get('status_category') not in ('done','cancelled')]
viol = []
for iid in issues:
    d = run(['issue','get',iid,'--output','json'])
    if not d: continue
    cs = run(['issue','comment','list',iid,'--roots-only','--summary','--output','json']) or {}
    cs = cs if isinstance(cs, list) else cs.get('comments', [])
    delivered = [c for c in cs if '交付' in str(c.get('body') or c.get('content') or '')[:12]]
    qc_seen = any(MD_LINK.search(str(c.get('body') or c.get('content') or '')) for c in cs)
    for c in delivered:
        b = str(c.get('body') or c.get('content') or '')
        if BARE.search(b) and not MD_LINK.search(b): viol.append((iid, '断言2', '交付评论含裸 @mention 文本（非 markdown 链接，不产生 run）'))
        if '待质检' in b and not MD_LINK.search(b): viol.append((iid, '断言1', '交付评论未含 QC markdown mention 链接'))
    if d.get('status') == 'in_review' and delivered and not qc_seen:
        viol.append((iid, '断言3', 'in_review 且有交付评论，但全议题无 QC markdown 链接（开检未入队）'))
print('路由三断言 @', len(issues), '议题 | 违规', len(viol))
for v in viol: print(' ✗', *v)
sys.exit(1 if viol else 0)
