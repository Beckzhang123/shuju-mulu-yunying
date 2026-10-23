# -*- coding: utf-8 -*-
"""ZhangBaili_PPT 技能经验引擎（自我进化机制）
用法：
  追加经验:  python experience_engine.py add --kind 坑|修法|规则|参数 --title "..." \
             --detail "..." --evidence "文件路径" --verify "验证方式" [--page ...] [--task ...]
  生成摘要:  python experience_engine.py digest   → 输出最新未消化的规则摘要（供并入 SKILL.md）
  标记消化:  python experience_engine.py consume --ids id1,id2
  查询:      python experience_engine.py list [--kind 坑] [--task ...]
条目结构对齐 Kimi 规则沉淀卡七项（适用/问题/动作/验证/反例/边界在 detail 内自由文本+字段化）。
"""
import json, argparse, datetime, hashlib
from pathlib import Path

SKILL = Path('/workspace/.claude/skills/ZhangBaili_PPT')
LOG = SKILL/'assets/experience_log.json'

def load():
    if LOG.exists():
        return json.load(open(LOG, encoding='utf8'))
    return {'schema': 'zhangbaili-experience-log-1.0', 'entries': [], 'consumed': []}

def save(d):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    json.dump(d, open(LOG, 'w', encoding='utf8'), ensure_ascii=False, indent=1)

def add_entry(a):
    d = load()
    eid = 'EXP' + datetime.datetime.now().strftime('%y%m%d%H%M%S') + str(len(d['entries'])%97).zfill(2)
    d['entries'].append({
        'id': eid, 'kind': a.kind, 'title': a.title, 'detail': a.detail,
        'evidence': a.evidence, 'verify': a.verify,
        'page': a.page, 'task': a.task,
        'created': str(datetime.datetime.now()),
        'status': 'NEW'  # NEW → CONSUMED(已并入SKILL.md)
    })
    save(d)
    print(f'已追加 {eid}: [{a.kind}] {a.title}')
    print(f'  经验库累计 {len(d["entries"])} 条（未消化 {sum(1 for e in d["entries"] if e["status"]=="NEW")}）')

def digest():
    d = load()
    news = [e for e in d['entries'] if e['status'] == 'NEW']
    if not news:
        print('（无未消化条目）'); return
    print(f'=== 未消化经验 {len(news)} 条（按 Kimi 规则沉淀卡格式化，供并入 SKILL.md 增量节）===\n')
    for e in news:
        print(f"- **[{e['id']}][{e['kind']}]** {e['title']}")
        print(f"  - {e['detail']}")
        print(f"  - 验证: {e['verify']} | 证据: {e['evidence']} | 页: {e.get('page') or '-'} | 任务: {e.get('task') or '-'}")

def consume(ids):
    d = load()
    n = 0
    for e in d['entries']:
        if e['id'] in ids and e['status'] == 'NEW':
            e['status'] = 'CONSUMED'; e['consumed_at'] = str(datetime.datetime.now()); n += 1
    save(d)
    print(f'已标记消化 {n} 条')

def ls(a):
    d = load()
    es = d['entries']
    if a.kind: es = [e for e in es if e['kind'] == a.kind]
    if a.task: es = [e for e in es if e.get('task') == a.task]
    for e in es:
        print(f"{e['id']} [{e['kind']:2s}] {e['status']:8s} {e['title'][:50]}")

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('add')
    for k in ('--kind', '--title', '--detail'): p.add_argument(k, required=True)
    for k in ('--evidence', '--verify', '--page', '--task'): p.add_argument(k)
    sub.add_parser('digest')
    p = sub.add_parser('consume'); p.add_argument('--ids', required=True)
    p = sub.add_parser('list'); p.add_argument('--kind'); p.add_argument('--task')
    a = ap.parse_args()
    {'add': lambda: add_entry(a), 'digest': digest,
     'consume': lambda: consume(set(a.ids.split(','))), 'list': lambda: ls(a)}[a.cmd]()
