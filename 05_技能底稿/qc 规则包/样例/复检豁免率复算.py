#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复检豁免率（M3）口径与复算脚本 —— 只读，可复跑。

口径定义（总纲 §5）：
  分子 = QC 评论中「零变更豁免」类帖数 + 关账/收讫确认类帖数
         （"非新增检查动作"帖；豁免帖 = 帖首或前 200 字内出现「复检豁免」）
  分母 = 全工作区全部议题上 qc-auditor 署名的评论总数
  另报：严格口径（帖首即「复检豁免」）／议题口径

用法：python3 复检豁免率复算.py [--output json]
依赖：multica CLI（只读 issue list / issue comment list）
"""
import json
import re
import subprocess
import sys

QC = '66d99b2a-3afd-4f66-bea8-f881a433f30d'


def run(args):
    p = subprocess.run(['multica', *args], capture_output=True, text=True)
    try:
        return json.loads(p.stdout)
    except Exception:
        return None


def norm(t):
    return re.sub(r'[\s#*【】`—\-|]+', '', t or '')


def all_issues():
    out, off = [], 0
    while True:
        d = run(['issue', 'list', '--limit', '100', '--offset', str(off), '--output', 'json'])
        if not d:
            break
        iss = d.get('issues', d)
        out += iss
        if not d.get('has_more') or not iss:
            break
        off += len(iss)
    return [i['identifier'] for i in out]


def main():
    issues = all_issues()
    comments = []
    for iid in issues:
        d = run(['issue', 'comment', 'list', iid, '--compact', '--output', 'json'])
        cs = d if isinstance(d, list) else (d or {}).get('comments', [])
        for c in cs:
            if c.get('author_id') == QC:
                comments.append({'issue': iid, 'id': c['id'],
                                 'created': c.get('created_at', ''),
                                 'content': c.get('content') or ''})
    N = len(comments)
    strict, loose, close = [], [], []
    for c in comments:
        h = norm(c['content'])
        if h.startswith('复检豁免'):
            strict.append(c)
        elif '复检豁免' in re.sub(r'\s', '', c['content'])[:200]:
            loose.append(c)
        if ('关账' in h[:60] or '收讫' in h[:60]) and '复检豁免' not in h[:60]:
            close.append(c)
    exempt = strict + loose
    iss_with_qc = {c['issue'] for c in comments}
    iss_exempt = {c['issue'] for c in exempt}
    res = {
        '分母·QC评论总数': N,
        '分母·有QC评论的议题数': len(iss_with_qc),
        '严格口径·帖首即复检豁免': len(strict),
        '严格口径占比': round(100 * len(strict) / N, 1) if N else 0,
        '含近邻口径·复检豁免': len(exempt),
        '含近邻占比': round(100 * len(exempt) / N, 1) if N else 0,
        '关账收讫类': len(close),
        '非新增检查动作合计': len(exempt) + len(close),
        '非新增检查动作占比': round(100 * (len(exempt) + len(close)) / N, 1) if N else 0,
        '议题口径·含豁免议题数': len(iss_exempt),
        '议题口径占比': round(100 * len(iss_exempt) / len(iss_with_qc), 1) if iss_with_qc else 0,
        '豁免帖清单': [{'issue': c['issue'], 'comment': c['id'], 'created': c['created']} for c in exempt],
        '目标': '≤5%（V3.1 §8）',
        '基线声明': 'ARCH-20261107-01 §5 记 22/122=18.0%；本脚本实算见上，分子分母口径见总纲 §5',
    }
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
