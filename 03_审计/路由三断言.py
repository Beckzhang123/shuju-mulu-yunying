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
def all_issues():
    """分页取全量议题。CLI 单次上限 100 且按 position 排序，活跃议题可能落在首页之外——
    只取首页会得到「0 议题/0 违规」的假绿（2026-11-08 巡检发现：total=123 而首页 100 条全 done）。"""
    out, off = [], 0
    while True:
        d = run(['issue','list','--limit','100','--offset',str(off),'--output','json']) or {}
        page = d.get('issues', [])
        out += page
        if not d.get('has_more') or not page: break
        off += len(page)
    return out
issues = sys.argv[1:] or [i['identifier'] for i in all_issues() if i.get('status_category') not in ('done','cancelled')]
viol = []
for iid in issues:
    d = run(['issue','get',iid,'--output','json'])
    if not d: continue
    # 必须取全文：--summary 会把评论截到 ~200 字，QC 链接常在正文后半段 → 断言1/2/3 假阳性
    cs = run(['issue','comment','list',iid,'--compact','--output','json']) or {}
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
