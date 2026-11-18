#!/usr/bin/env python3
# bpmn_export.py — bl要素卡 → 双层产物：①标准.bpmn(泳道+网关+lint体检) ②ProcessOn Mermaid DSL(V0.3配色)
# 用法: python3 bpmn_export.py <要素卡.json> --bpmn out.bpmn --mmd out.md
# 三类语义修复(成文策略,报告留痕)：
#   ①隐式分裂：非网关节点多后继→插 XOR 网关(BPMN纪律)
#   ②孤岛节点：无入无出(平台异步调用/旁路工具)→BPMN层建模为文本注释挂靠主链任务(不虚构控制流)；Mermaid层保留为普通节点
#   ③定时入口：无入非start任务(周期活动)→前置 timerStartEvent(BPMN正统多入口)
import json, sys, pathlib, re
from xml.sax.saxutils import escape as _esc

_ASCII = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 '

def short_name(name, limit=12, gw_limit=14):
    """规范流程图节点短名：切参数/说明段→去Step编号→去判定前缀→词边界截断。"""
    n = (name or '').strip()
    for sep in ['（', '(', '：', ':', '，', '、', '→', '/', '；', ';']:
        i = n.find(sep)
        if 3 <= i < len(n):
            n = n[:i]
            break
    n = re.sub(r'Step[\d.\-A-Za-z]*\s*', '', n)
    n = re.sub(r'^[A-Z]+\d+\s*', '', n)  # 卡名自带的编号前缀(label已有id)
    if n.startswith('判定'):
        n = n[2:]
    n = n.strip().rstrip('。。，、；;')
    if len(n) > limit:
        n = n[:limit].rstrip(_ASCII).rstrip()
    return n or (name or '')[:limit]

def escape(s):
    return _esc(s, {'"': '&quot;'})

# 孤岛节点挂靠表(卡片code→{孤岛id:主链任务id})——依据名称语义人工裁定
ISOLATED_ATTACH = {'D1': {'A0': 'A4'}, 'D8': {'A0': 'A4'}, 'S1': {'R7': 'R5'}}

def load_model(path):
    d = json.load(open(path))
    acts = {a['id']: a for a in d.get('activities', [])}
    has_in = set(); has_out = set()
    for a in acts.values():
        for n in (a.get('next') or []):
            has_out.add(a['id']); has_in.add(n)
    attach = ISOLATED_ATTACH.get(d['code'], {})
    demoted = []
    for a in list(acts.values()):
        if a.get('type') == 'start' and a['id'] in has_in and (a.get('next') or a['id'] in has_out):
            a['type'] = 'task'
            demoted.append(a['id'])
    inserted_gw = []; timer_added = []
    # ①隐式分裂→显式网关
    for a in list(acts.values()):
        nxt = a.get('next') or []
        if a.get('type') not in ('decision', 'approval') and len(nxt) > 1 and a['id'] not in attach:
            gid = f'GX_{a["id"]}'
            acts[gid] = {'id': gid, 'name': f'{a["name"][:8]}？', 'role': a.get('role', ''), 'type': 'decision', 'next': list(nxt), 'inserted': True}
            a['next'] = [gid]
            inserted_gw.append((a['id'], gid, len(nxt)))
    # ③无入非start且非孤岛→前置定时启动
    for a in list(acts.values()):
        if a['id'] not in has_in and a.get('type') != 'start' and a['id'] not in attach:
            tid = f'TS_{a["id"]}'
            acts[tid] = {'id': tid, 'name': f'定时触发：{a["name"][:10]}', 'role': a.get('role', ''), 'type': 'timer_start', 'next': [a['id']]}
            timer_added.append((tid, a['id']))
    # ②孤岛→挂靠信息(注释形态)
    annotations = [{'id': k, 'attach': v, 'text': f'{acts[k]["name"]}（旁挂：由「{acts[v]["name"][:16]}」调用）'} for k, v in attach.items() if k in acts and v in acts]
    # BPMN节点表剔除孤岛本体(以注释呈现)；Mermaid节点表保留全部
    bpmn_acts = {k: v for k, v in acts.items() if k not in attach}
    mmd_acts = acts
    # 自动阶段分箱：BFS最短路深度→K分位（K=4,节点<9取3）；阶段名通用四段式
    PHASE_NAMES4 = ['受理与发起', '执行与流转', '判定与复核', '交付与收尾']
    K = 4 if len(acts) >= 9 else 3
    names = (PHASE_NAMES4 if K == 4 else ['受理与发起', '执行与流转', '交付与收尾'])
    from collections import deque
    depth = {aid: 0 for aid in acts}
    starts_q = deque(aid for aid, a in acts.items() if a.get('type') in ('start', 'timer_start') or (aid not in has_in and a['id'] not in attach))
    seen = set(starts_q)
    while starts_q:
        cur = starts_q.popleft()
        for n in (acts[cur].get('next') or []):
            if n in acts and n not in seen:
                depth[n] = depth[cur] + 1
                seen.add(n)
                starts_q.append(n)
    maxd = max(depth.values()) if depth else 0
    for aid, dv in depth.items():
        bin_i = min(K - 1, dv * K // (maxd + 1))
        acts[aid]['phase'] = names[bin_i]

    # 泳道序=活动首现序
    roles = []
    for aid in list(acts):
        r = acts[aid].get('role') or '未分配'
        if r not in roles: roles.append(r)
    for r in d.get('roles', []):
        if r not in roles: roles.append(r)
    return d, bpmn_acts, mmd_acts, roles, {'gw': inserted_gw, 'timer': timer_added, 'iso': annotations, 'demote': demoted}

def bpmn_xml(d, acts, roles, fixes):
    P = []
    P.append('<?xml version="1.0" encoding="UTF-8"?>')
    P.append('<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" id="Defs_%s" targetNamespace="http://bpmn.io/schema/bpmn">' % d['code'])
    P.append('  <bpmn:collaboration id="Collab_1">')
    P.append('    <bpmn:participant id="Pool_1" name="%s" processRef="Proc_1"/>' % escape(d['name']))
    P.append('  </bpmn:collaboration>')
    P.append('  <bpmn:process id="Proc_1" isExecutable="false">')
    P.append('    <bpmn:laneSet id="LS_1">')
    for ri, r in enumerate(roles):
        refs = [aid for aid, a in acts.items() if (a.get('role') or '未分配') == r]
        P.append('      <bpmn:lane id="Lane_%d" name="%s">' % (ri, escape(r)))
        for ref in refs: P.append('        <bpmn:flowNodeRef>%s</bpmn:flowNodeRef>' % ref)
        P.append('      </bpmn:lane>')
    P.append('    </bpmn:laneSet>')
    def tag(a):
        t = a.get('type', 'task')
        if t in ('start', 'timer_start'): return 'startEvent'
        if t == 'end': return 'endEvent'
        if t in ('decision', 'approval'): return 'exclusiveGateway'
        if t == 'system': return 'serviceTask'
        return 'task'
    flow_ids = {}
    def fid_of(s, t):
        if (s, t) not in flow_ids: flow_ids[(s, t)] = 'SF%d' % (len(flow_ids) + 1)
        return flow_ids[(s, t)]
    # 先登记全部边(保序编号)
    for aid, a in acts.items():
        for n in (a.get('next') or []):
            if n in acts: fid_of(aid, n)
    for aid, a in acts.items():
        el = tag(a)
        is_gw = a.get('type') in ('decision', 'approval')
        short = short_name(a.get('name', ''), 14 if is_gw else 12)
        if is_gw and not short.endswith(('？', '?', '！')):
            short += '？'
        P.append('    <bpmn:%s id="%s" name="%s">' % (el, aid, escape(f'{aid}·{short}')))
        if a.get('phase'):
            P.append('      <bpmn:documentation>PHASE:%s</bpmn:documentation>' % a['phase'])
        if a.get('name', '') and a['name'] != short:
            P.append('      <bpmn:documentation>FULL:%s</bpmn:documentation>' % escape(a['name']))
        if a.get('type') == 'timer_start':
            P.append('      <bpmn:timerEventDefinition id="Td_%s"/>' % aid)
        for (s, t), fid in flow_ids.items():
            if t == aid: P.append('      <bpmn:incoming>%s</bpmn:incoming>' % fid)
        for n in (a.get('next') or []):
            if n in acts: P.append('      <bpmn:outgoing>%s</bpmn:outgoing>' % fid_of(aid, n))
        P.append('    </bpmn:%s>' % el)
    for (s, t), fid in flow_ids.items():
        P.append('    <bpmn:sequenceFlow id="%s" sourceRef="%s" targetRef="%s"/>' % (fid, s, t))
    # ②孤岛→文本注释+关联(信息保留,不虚构控制流)
    for i, an in enumerate(fixes.get('iso', [])):
        P.append('    <bpmn:textAnnotation id="TA_%s">' % an['id'])
        P.append('      <bpmn:text>%s</bpmn:text>' % escape(an['text']))
        P.append('    </bpmn:textAnnotation>')
        P.append('    <bpmn:association id="AS_%d" sourceRef="TA_%s" targetRef="%s"/>' % (i + 1, an['id'], an['attach']))
    P.append('  </bpmn:process>')
    P.append('</bpmn:definitions>')
    return '\n'.join(P) + '\n'

CUT = 24
def esc_mmd(s): return s.replace('"', "'").replace('\n', ' ').replace(';', '；')
def cut(s): return s if len(s) <= CUT else s[:CUT-1] + '…'
def shape_mmd(a):
    t = a.get('type', 'task')
    is_gw = a.get('type') in ('decision', 'approval')
    lbl = short_name(a.get('name', ''), 14 if is_gw else 12)
    if is_gw and not lbl.endswith(('？', '?', '！')): lbl += '？'
    label = f'{a["id"]}·{esc_mmd(lbl)}'
    if t in ('start', 'end', 'timer_start'): return f'{a["id"]}(["{label}"])'
    if t in ('decision', 'approval'): return f'{a["id"]}{{"{label}"}}'
    if t == 'system': return f'{a["id"]}[("{label}")]'
    return f'{a["id"]}["{label}"]'

def mermaid_dsl(d, acts, roles):
    LANE_FILLS = ['#f8fafc', '#f0fdf4', '#f8fafc', '#ecfdf5', '#f8fafc', '#f0fdf4']
    NODE_STYLE = {
        'start': 'fill:#ecfdf5,stroke:#10b981,color:#0f172a', 'end': 'fill:#ecfdf5,stroke:#10b981,color:#0f172a',
        'timer_start': 'fill:#eff6ff,stroke:#3b82f6,color:#0f172a',
        'task': 'fill:#ffffff,stroke:#10b981,color:#0f172a', 'decision': 'fill:#fffbeb,stroke:#f59e0b,color:#0f172a',
        'approval': 'fill:#fef2f2,stroke:#ef4444,color:#0f172a', 'system': 'fill:#eff6ff,stroke:#3b82f6,color:#0f172a',
    }
    L = ['flowchart LR']
    for ri, r in enumerate(roles):
        L.append(f'  subgraph L{ri}["{esc_mmd(r)}"]')
        L.append('    direction LR')
        for aid, a in acts.items():
            if (a.get('role') or '未分配') == r:
                L.append(f'    {shape_mmd(a)}')
        L.append('  end')
    for aid, a in acts.items():
        for n in (a.get('next') or []):
            L.append(f'  {aid} --> {n}')
    for ri in range(len(roles)):
        L.append(f'  style L{ri} fill:{LANE_FILLS[ri % len(LANE_FILLS)]},stroke:#cbd5e1')
    for aid, a in acts.items():
        L.append(f'  style {aid} {NODE_STYLE.get(a.get("type","task"), NODE_STYLE["task"])}')
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    args = sys.argv[1:]
    src = pathlib.Path(args[0])
    d, bpmn_acts, mmd_acts, roles, fixes = load_model(src)
    bpmn_out = mmd_out = None
    for i, a in enumerate(args):
        if a.startswith('--bpmn='): bpmn_out = a[7:]
        elif a == '--bpmn' and i+1 < len(args): bpmn_out = args[i+1]
        elif a.startswith('--mmd='): mmd_out = a[6:]
        elif a == '--mmd' and i+1 < len(args): mmd_out = args[i+1]
    if bpmn_out: pathlib.Path(bpmn_out).write_text(bpmn_xml(d, bpmn_acts, roles, fixes), encoding='utf-8')
    if mmd_out: pathlib.Path(mmd_out).write_text(mermaid_dsl(d, mmd_acts, roles), encoding='utf-8')
    fx = f"｜修复:网关{len(fixes['gw'])}+定时{len(fixes['timer'])}+孤岛挂靠{len(fixes['iso'])}+起点降级{len(fixes['demote'])}"
    print(f'✅ {d["code"]} {d["name"]}｜{len(mmd_acts)}节点/{len(roles)}泳道{fx}｜bpmn={bpmn_out} mmd={mmd_out}')
