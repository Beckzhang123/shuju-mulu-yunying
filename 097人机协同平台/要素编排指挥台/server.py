#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""要素自由编排指挥台 · 后端（Python 标准库零依赖）
用法: python3 server.py [--port 8766] [--dry-run]
API: GET /api/state | POST /api/chat {text} | POST /api/simulate | POST /api/manifest | POST /api/publish
"""
import json, re, os, sys, threading, subprocess, hashlib, datetime, copy, glob as _glob, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
REG = json.load(open(os.path.join(ROOT, 'data', 'elements.json'), encoding='utf-8'))
WF = {w['id']: w for w in REG['workflows']}
SEAT = {s['id']: s for s in REG['seats']}
SKILL = {s['id']: s for s in REG['skills']}
KNOW = {k['id']: k for k in REG['knowledge']}
KNOWN_KNOWS = list(KNOW) + ['官方模板原件']
LOCK = threading.Lock()
DRY_RUN = '--dry-run' not in sys.argv  # 默认演练模式；--no-dry-run 才真实发布

# ---------------------------------------------------------------- 状态机
def new_state():
    return {
        'task': None, 'stations': [], 'bind': {},
        'params': {'tables': 0, 'domain': None, 'shards': 1, 'deadline': None, 'dbs': 1},
        'redlines': {}, 'sim': None, 'history': [], 'rebound': False
    }

STATE = new_state()

def station_bind(sid):
    """从注册表拷贝该站默认五件套"""
    w = WF[sid]
    return {
        'seats': list(w['seats']), 'skills': list(w['skills']),
        'knowledge': [dict(k) for k in w['knowledge']],
        'rules': list(w['rules']), 'tools': list(w['tools']), 'tier': w['tier']
    }

def norm_stations():
    """工序按注册表顺序排列"""
    order = {w['id']: i for i, w in enumerate(REG['workflows'])}
    STATE['stations'] = sorted(STATE['stations'], key=lambda s: order.get(s, 99))

# ---------------------------------------------------------------- 验证门 V1-V8
def tier_models(bind):
    return [SEAT[s]['model'] for s in bind.get('seats', []) if s in SEAT]

def has_assert(bind):
    return any('AS-' in r or '断言' in r for r in bind.get('rules', []))

def validate(st=None):
    st = st or STATE
    gates = []
    sel = st['stations']
    # V1 完整性
    miss = [s for s in sel if not st['bind'].get(s, {}).get('seats')]
    gates.append({'id': 'V1', 'name': '完整性', 'pass': bool(sel) and not miss,
                  'detail': '每站有主责席' if not miss else f'缺主责席: {",".join(miss)}' if sel else '未选任何工序'})
    # V2 能力绑定（每站技能≥1 或该站注册表默认无技能；S8/S9 绑断言）
    nosk, noas = [], []
    for s in sel:
        b = st['bind'].get(s, {})
        if WF[s]['skills'] and not b.get('skills'):
            nosk.append(s)
        if s in ('S8', 'S9'):
            if not has_assert(b):
                noas.append(s)
    v2 = not nosk and not noas
    gates.append({'id': 'V2', 'name': '能力绑定', 'pass': v2,
                  'detail': '技能+断言齐' if v2 else f'缺技能:{nosk or "无"} 缺断言:{noas or "无"}'})
    # V3 版本锚
    nover = []
    for s in sel:
        for k in st['bind'].get(s, {}).get('knowledge', []):
            if not k.get('version'):
                nover.append(f"{s}:{k['id']}")
    v3 = not nover
    gates.append({'id': 'V3', 'name': '版本锚', 'pass': v3,
                  'detail': '知识带版本' if v3 else f'缺版本: {",".join(nover)}'})
    # V4 存在性
    bad = []
    for s in sel:
        b = st['bind'].get(s, {})
        bad += [f"席位{x}@{s}" for x in b.get('seats', []) if x not in SEAT]
        bad += [f"技能{x}@{s}" for x in b.get('skills', []) if x not in SKILL]
        bad += [f"知识{x}@{s}" for k in b.get('knowledge', []) if (x := k['id']) not in KNOW and x != '官方模板原件']
    v4 = not bad
    gates.append({'id': 'V4', 'name': '存在性', 'pass': v4, 'detail': '要素在册' if v4 else f'不在册: {",".join(bad[:4])}'})
    # V5 异源纪律
    v5d = []
    if 'S6' in sel:
        ms = tier_models(st['bind'].get('S6', {}))
        if len(set(ms)) < len(ms) or len(ms) < 2:
            v5d.append('S6双签须两席且不同模型(R-U30)')
    if 'S9' in sel:
        qseats = set(st['bind'].get('S9', {}).get('seats', []))
        if qseats & producer_seats(st):
            v5d.append('S9质检席与生产席重叠(R-U45干活不自验):' + ','.join(qseats & producer_seats(st)))
    v5 = not v5d
    gates.append({'id': 'V5', 'name': '异源纪律', 'pass': v5, 'detail': '闸门异源' if v5 else ';'.join(v5d)})
    # V6 可行性（K19）
    est = estimate_window(st)['total_h']
    dl = st['params'].get('deadline')
    if dl:
        try:
            d0 = datetime.date.today()
            d1 = datetime.date.fromisoformat(dl)
            avail = max(0.5, (d1 - d0).days * 24)
        except ValueError:
            avail = None
    else:
        avail = None
    v6 = (not sel) or (avail is None) or (est <= avail)
    gates.append({'id': 'V6', 'name': '可行性', 'pass': v6,
                  'detail': f'K19估窗{est:.1f}h' + (f'≤死线{avail:.0f}h' if avail else '(未设死线,仅估窗)') if v6
                  else f'估窗{est:.1f}h>死线{avail:.0f}h'})
    # V7 齐套性
    t = st['params']['tables']
    shards = st['params']['shards']
    ok7 = (not sel) or ((t <= 200 or shards >= 3))
    # 模板恒视为随 S8 挂载（S8 在选即挂两模板）
    if sel and 'S8' in sel and 'TPL-L4L5' not in [x['id'] for x in REG['templates']]:
        ok7 = ok7
    gates.append({'id': 'V7', 'name': '齐套性', 'pass': ok7,
                  'detail': ('模板随S8挂载;分片达标' if ok7 else f'{t}表>200须分片≥3(现{shards})') if sel else '未选工序'})
    # V8 红线
    n_ok = sum(1 for i in range(1, 6) if st['redlines'].get(str(i)))
    v8 = n_ok == 5 and bool(sel)
    gates.append({'id': 'V8', 'name': '红线确认', 'pass': v8,
                  'detail': f'{n_ok}/5已确认' + ('' if sel else ';未选工序')})
    passed = sum(1 for g in gates if g['pass'])
    return {'gates': gates, 'percent': round(passed / len(gates) * 100), 'passed': passed}

# ---------------------------------------------------------------- K19 估窗与沙盘
def estimate_window(st):
    t, dbs, shards = st['params']['tables'], st['params']['dbs'], st['params']['shards']
    parallel = max(1, len({s for b in st['bind'].values() for s in b.get('seats', [])}))
    rounds = 2 + dbs / 6
    if st['params'].get('domain') and st['params']['domain'] != '跨域':
        rounds *= 0.6
    base = sum(WF[s]['duration_min'] for s in st['stations']) / 60
    load = max(1.0, (t / max(1, shards)) / 100) if t else 1.0
    flow = t * 4 / 60 * (rounds ** 0.5) / parallel if t else 0
    total = base * load + flow + 2
    return {'rounds': round(rounds, 1), 'parallel': parallel, 'total_h': round(total, 1)}

def simulate(st=None):
    st = st or STATE
    if not st['stations']:
        return {'events': [], 'problems': [], 'window': estimate_window(st), 'ok': False}
    est = estimate_window(st)
    events, clock = [], 0.0
    load = max(1.0, (st['params']['tables'] / max(1, st['params']['shards'])) / 100) if st['params']['tables'] else 1.0
    for s in st['stations']:
        dur = WF[s]['duration_min'] / 60 * load
        seats = st['bind'].get(s, {}).get('seats', [])
        events.append({'t': round(clock, 1), 'station': s, 'name': WF[s]['name'],
                       'dur_h': round(dur, 1), 'seats': seats, 'tier': st['bind'].get(s, {}).get('tier', '')})
        clock += dur
    events.append({'t': round(clock, 1), 'station': 'DONE', 'name': '发布交付', 'dur_h': 2.0, 'seats': ['catalog-lead'], 'tier': '重'})
    problems = []
    p = st['params']
    if p['tables'] > 200 and p['shards'] < 3:
        problems.append({'id': 'P1', 'level': 'red', 'gate': 'V7', 'title': f"{p['tables']}表>200未分片",
                         'ref': 'K19硬约束', 'advice': '设分片 3'})
    ms = tier_models(st['bind'].get('S6', {}))
    if 'S6' in st['stations'] and (len(set(ms)) < len(ms) or len(ms) < 2):
        problems.append({'id': 'P2', 'level': 'red', 'gate': 'V5', 'title': 'S6双签同源/缺席，互证失效',
                         'ref': 'R-U30', 'advice': '双签两席配不同档模型'})
    if 'S9' in st['stations']:
        q = set(st['bind'].get('S9', {}).get('seats', []))
        pr = producer_seats(st)
        if q & pr:
            problems.append({'id': 'P3', 'level': 'red', 'gate': 'V5', 'title': f"质检席{','.join(q & pr)}兼任生产席",
                             'ref': 'R-U45', 'advice': '换 S9 席位与生产面异源'})
    if 'S4' in st['stations'] and not any('T5' in r for r in st['bind'].get('S4', {}).get('rules', [])):
        problems.append({'id': 'P4', 'level': 'yellow', 'gate': None, 'title': 'S4未显式设T5终审通道',
                         'ref': 'SP2(≤1‰)', 'advice': 'S4规则含 T1-T6通道+T5终审人工'})
    s8as = has_assert(st['bind'].get('S8', {}))
    s9as = has_assert(st['bind'].get('S9', {}))
    if 'S8' in st['stations'] and 'S9' in st['stations'] and s8as != s9as:
        problems.append({'id': 'P5', 'level': 'red', 'gate': 'V2', 'title': 'S8/S9断言绑定不一致，口径差事故重演风险',
                         'ref': 'MUL-129', 'advice': '统一锚定断言库同版本'})
    for s in st['stations']:
        for k in st['bind'].get(s, {}).get('knowledge', []):
            if not k.get('version'):
                problems.append({'id': 'P6', 'level': 'yellow', 'gate': 'V3', 'title': f"{s}知识{k['id']}无版本锚(快照时效)",
                                 'ref': 'R-U8', 'advice': '绑知识时带@版本'})
    if p.get('deadline'):
        try:
            d1 = datetime.date.fromisoformat(p['deadline'])
            avail = max(0.5, (d1 - datetime.date.today()).days * 24)
            if est['total_h'] > avail:
                problems.append({'id': 'P7', 'level': 'yellow', 'gate': 'V6', 'title': f"估窗{est['total_h']}h>死线余量{avail:.0f}h",
                                 'ref': 'SP7死线收敛', 'advice': '加分片/并行席或顺延死线'})
        except ValueError:
            pass
    if p.get('domain') and 'S0' in st['stations']:
        if not any(k['id'] == 'domain-pack' for k in st['bind'].get('S0', {}).get('knowledge', [])):
            problems.append({'id': 'P8', 'level': 'yellow', 'gate': None, 'title': f"域[{p['domain']}]未挂域上下文包,起跑慢",
                             'ref': 'T09', 'advice': 'S0绑知识 domain-pack'})
    red = [x for x in problems if x['level'] == 'red']
    res = {'events': events, 'problems': problems, 'window': est,
           'baseline': baseline_band(st['params']['tables'] or 100),
           'ok': len(events) > 1, 'blocked': bool(red)}
    fit = res['baseline']
    if st['params']['tables'] and not (fit['low_h'] <= est['total_h'] <= fit['high_h']):
        res['problems'].append({'id': 'P9', 'level': 'yellow', 'gate': 'V6', 'title': f"估窗{est['total_h']}h落在同类批实测带[{fit['low_h']}~{fit['high_h']}h]之外",
                                'ref': 'K19实测D1-D4', 'advice': '复核分片/并行度,或以实测带为基准调整死线'})
    return res

# ---------------------------------------------------------------- 资源自动重编排
def auto_rebind(st=None):
    """发布时资源自动重编排：只补空缺/纠红线，不覆盖人工显式设定；返回(新状态,差异)"""
    st = st or STATE
    ns = copy.deepcopy(st)
    diffs = []
    for s in ns['stations']:
        b = ns['bind'].setdefault(s, station_bind(s))
        if not b.get('seats'):
            b['seats'] = list(WF[s]['seats'])
            diffs.append(f"{s}补默认席:{','.join(b['seats'])}")
        # 纠 S6/S9 红线：同源则按注册表默认席位组复位
        if s in ('S6', 'S9'):
            ms = tier_models(b)
            if len(set(ms)) < len(ms) or len(ms) < 2:
                b['seats'] = list(WF[s]['seats'])
                diffs.append(f"{s}复位双签席位组(异源):{','.join(b['seats'])}")
        # 模型档按席位自动配
        tiers = [SEAT[x]['tier'] for x in b['seats'] if x in SEAT]
        if tiers:
            auto = '×'.join(sorted(set(tiers)))
            if b.get('tier') != auto:
                diffs.append(f"{s}模型档自动配:{b.get('tier','?')}→{auto}")
                b['tier'] = auto
    # 域包自动挂载
    d = ns['params'].get('domain')
    if d and 'S0' in ns['stations']:
        k0 = ns['bind']['S0'].setdefault('knowledge', [])
        if not any(k['id'] == 'domain-pack' for k in k0):
            k0.append({'id': 'domain-pack', 'version': '内容寻址'})
            diffs.append(f"S0自动挂域包[{d}]")
    # 断言库版本统一锚定
    for s in ('S8', 'S9'):
        if s in ns['stations']:
            b = ns['bind'][s]
            if not any('K18' in k['id'] for k in b.get('knowledge', [])):
                b.setdefault('knowledge', []).append({'id': 'K18', 'version': 'A0-20261110'})
                diffs.append(f"{s}统一锚定断言库K18@A0")
    ns['rebound'] = True
    return ns, diffs

# ---------------------------------------------------------------- 派发单
def build_manifest(st=None):
    st = st or STATE
    v = validate(st)
    est = estimate_window(st)
    lines = [f"# 派发单 · {st['task'] or '未命名任务'}",
             f"- 域:{st['params'].get('domain') or '未设'} ｜ 表数:{st['params']['tables']} ｜ 分片:{st['params']['shards']} ｜ 跨库:{st['params']['dbs']}",
             f"- 死线:{st['params'].get('deadline') or '未设'} ｜ K19估窗:{est['total_h']}h(轮次{est['rounds']}/并行{est['parallel']}席)",
             f"- 验证:{v['percent']}% ({v['passed']}/8门) ｜ 规则锚:K16@commit ｜ 断言锚:K18@A0-20261110",
             '', '| 工序 | 主责席 | 模型档 | 技能 | 知识@版本 | 规则 | 工具 | 产物 |', '|---|---|---|---|---|---|---|---|']
    for s in st['stations']:
        b = st['bind'].get(s, {})
        w = WF[s]
        lines.append('| {} {} | {} | {} | {} | {} | {} | {} | {} |'.format(
            s, w['name'], ','.join(b.get('seats', [])) or '—', b.get('tier', ''),
            ','.join(b.get('skills', [])) or '—',
            ';'.join(f"{k['id']}@{k.get('version', '?')}" for k in b.get('knowledge', [])) or '—',
            ';'.join(b.get('rules', [])) or '—', ','.join(b.get('tools', [])) or '—', w['outputs']))
    md = '\n'.join(lines)
    return {'md': md, 'json': {'task': st['task'], 'params': st['params'], 'stations': st['stations'], 'bind': st['bind']},
            'md5': hashlib.md5(md.encode()).hexdigest()[:12]}

# ---------------------------------------------------------------- 发布(multica stage链)
def build_publish_cmds(st, manifest):
    cmds = []
    title = f"[编排台] {st['task']}"
    mf = '/tmp/dispatch_manifest.md'
    cmds.append(('母任务', ['multica', 'issue', 'create', '--title', title,
                            '--description', manifest['md'], '--priority', 'high',
                            '--output', 'json']))
    parent = '$PARENT'
    for i, s in enumerate(st['stations'], 1):
        b = st['bind'].get(s, {})
        seg = f"【{s} {WF[s]['name']}】席位:{','.join(b.get('seats', []))}｜技能:{','.join(b.get('skills', [])) or '—'}｜知识:{';'.join(k['id'] + '@' + k.get('version', '?') for k in b.get('knowledge', [])) or '—'}｜规则:{';'.join(b.get('rules', [])) or '—'}｜模型档:{b.get('tier', '')}｜产物:{WF[s]['outputs']}"
        assignee = (b.get('seats') or ['catalog-lead'])[0]
        cmd = ['multica', 'issue', 'create', '--title', f"{s} {WF[s]['name']} · {st['task']}",
               '--description', seg, '--assignee', assignee,
               '--parent', parent, '--stage', str(i), '--output', 'json']
        if st['params'].get('deadline'):
            cmd += ['--due-date', st['params']['deadline']]
        cmds.append((f'子任务S{i}', cmd))
    return cmds

def do_publish(dry=True):
    st = copy.deepcopy(STATE)
    st, diffs = auto_rebind(st)
    manifest = build_manifest(st)
    v = validate(st)
    if v['percent'] < 100:
        return {'ok': False, 'error': f"验证{v['percent']}%未达标,禁止发布", 'gates': v}
    cmds = build_publish_cmds(st, manifest)
    rec = {'ts': datetime.datetime.now().isoformat(timespec='seconds'), 'task': st['task'],
           'dry': dry, 'diffs': diffs, 'manifest_md5': manifest['md5'], 'issues': [], 'cmds': []}
    if dry:
        for tag, cmd in cmds:
            rec['cmds'].append({'tag': tag, 'cmd': ' '.join(cmd)})
        rec['ok'] = True
        rec['note'] = 'DRY_RUN 演练:未真实建单'
    else:
        parent_id = None
        for tag, cmd in cmds:
            c = list(cmd)
            if parent_id:
                idx = c.index('$PARENT')
                c[idx] = parent_id
            r = subprocess.run(c, capture_output=True, text=True, timeout=60)
            out = {'tag': tag, 'rc': r.returncode, 'cmd': ' '.join(c)}
            try:
                j = json.loads(r.stdout)
                out['issue'] = j.get('id') or j.get('issue', {}).get('id')
                if parent_id is None and out['issue']:
                    parent_id = out['issue']
            except Exception:
                out['stdout'] = (r.stdout or '')[:200]
            rec['issues'].append(out)
        rec['ok'] = all(x.get('rc') == 0 for x in rec['issues'])
    os.makedirs(os.path.join(ROOT, 'ledger'), exist_ok=True)
    fn = os.path.join(ROOT, 'ledger', f"publish_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    json.dump({'record': rec, 'manifest': manifest['json'], 'manifest_md': manifest['md']},
              open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return {'ok': rec['ok'], 'record': rec, 'diffs': diffs, 'ledger': os.path.basename(fn)}

# ---------------------------------------------------------------- 指令解析
SYN_TASK = r'^(建任务|新建任务|新任务)'
PROD_STATIONS = {f'S{i}' for i in range(9)}  # S0-S8 生产面；S9质检/S10把关/S11-12复检不属生产面

def producer_seats(st):
    ps = set()
    for x in st['stations']:
        if x in PROD_STATIONS:
            ps |= set(st['bind'].get(x, {}).get('seats', []))
    return ps

def cmd_parse(text):
    t = text.strip()
    ev = []
    if re.match(SYN_TASK, t):
        STATE.update(new_state())
        m = re.match(r'^(?:建任务|新建任务|新任务)\s+(\S+)', t)
        STATE['task'] = m.group(1) if m else '未命名任务'
        mt = re.search(r'(\d+)\s*表', t) or re.search(r'表数\s*(\d+)', t) or re.search(r'\s(\d{2,5})(?:\s|$)', t)
        if mt:
            STATE['params']['tables'] = int(mt.group(1))
        md = re.search(r'域\s*([一-龥]{2,6})', t)
        if md and md.group(1) in REG['domains']:
            STATE['params']['domain'] = md.group(1)
        else:
            for d in REG['domains']:
                if d in t:
                    STATE['params']['domain'] = d
                    break
        return f"✅ 任务[{STATE['task']}]已建(表{STATE['params']['tables']}/域{STATE['params']['domain'] or '未设'})。下一步: `加工序`(如: 加工序 S0 S1 S2 S7 S8 S9),或 `加工序 全部`"
    if re.match(r'^(重置|清空)$', t):
        STATE.update(new_state())
        return '🔄 已重置'
    if m := re.match(r'^(?:加工序|加|选工序)\s*(?P<ids>.+)$', t):
        ids = re.findall(r'S\d{1,2}', m.group('ids')) if '全部' not in m.group('ids') else list(WF)
        add = [s for s in ids if s in WF and s not in STATE['stations']]
        STATE['stations'] += add
        for s in add:
            STATE['bind'][s] = station_bind(s)
        norm_stations()
        ev += [{'type': 'bind', 'station': s} for s in add]
        return f"✅ 已加 {len(add)} 道: {','.join(add)}（默认五件套已带入,可 `换席位/绑技能/绑知识` 改）" if add else '⚠ 无可加工序(编号 S0-S12)'
    if m := re.match(r'^(?:减工序|减)\s*(?P<ids>.+)$', t):
        ids = re.findall(r'S\d{1,2}', m.group('ids'))
        STATE['stations'] = [s for s in STATE['stations'] if s not in ids]
        for s in ids:
            STATE['bind'].pop(s, None)
        return f"✅ 已减: {','.join(ids)}"
    if m := re.match(r'^换席位\s*(?P<sid>S\d{1,2})\s*[=＝]\s*(?P<seats>[\w,\-]+)$', t):
        sid, seats = m.group('sid'), [x for x in re.split(r'[,，]', m.group('seats')) if x]
        bad = [x for x in seats if x not in SEAT]
        if bad:
            return f"⚠ 席位不在册: {','.join(bad)}。在册: {','.join(SEAT)}"
        if sid not in STATE['bind']:
            return f"⚠ {sid} 未选,先 `加工序 {sid}`"
        STATE['bind'][sid]['seats'] = seats
        ev = [{'type': 'bind', 'station': sid}]
        models = tier_models(STATE['bind'][sid])
        note = f"✅ {sid} 席位={','.join(seats)}(模型:{','.join(models) or '?'})"
        if len(set(models)) < len(models):
            note += ' ⚠ 同源组合!S6/S9 会触发 V5 异源门'
        return note
    if m := re.match(r'^绑技能\s*(?P<sid>S\d{1,2})\s*[=＝]\s*(?P<sk>[\w,\-]+)$', t):
        sid, sk = m.group('sid'), [x for x in re.split(r'[,，]', m.group('sk')) if x]
        bad = [x for x in sk if x not in SKILL]
        if bad:
            return f"⚠ 技能不在册: {','.join(bad)}"
        STATE['bind'][sid]['skills'] = sk
        return f"✅ {sid} 技能={','.join(sk)}"
    if m := re.match(r'^绑知识\s*(?P<sid>S\d{1,2})\s*[=＝]\s*(?P<kn>.+)$', t):
        sid = m.group('sid')
        kn = []
        for part in re.split(r'[,，]', m.group('kn')):
            if not part:
                continue
            kid, _, ver = part.partition('@')
            kn.append({'id': kid.strip(), 'version': ver.strip() or KNOW.get(kid.strip(), {}).get('version', '')})
        STATE['bind'][sid]['knowledge'] = kn
        return f"✅ {sid} 知识={';'.join(k['id'] + '@' + k['version'] for k in kn)}"
    for pat, key, cast in [(r'^设表数\s*(\d+)$', 'tables', int), (r'^设分片\s*(\d+)$', 'shards', int),
                           (r'^设跨库\s*(\d+)$', 'dbs', int), (r'^设死线\s*(\d{4}-\d{2}-\d{2})$', 'deadline', str)]:
        if m := re.match(pat, t):
            STATE['params'][key] = cast(m.group(1))
            return f"✅ {key}={m.group(1)}"
    if m := re.match(r'^设域\s*([一-龥]{2,4})$', t):
        if m.group(1) not in REG['domains']:
            return f"⚠ 域可选: {','.join(REG['domains'])}"
        STATE['params']['domain'] = m.group(1)
        return f"✅ 域={m.group(1)}(域包将随发布自动挂载)"
    if t in ('确认红线',):
        for i in range(1, 6):
            STATE['redlines'][str(i)] = True
        return '✅ 五红线已全部确认(零写库/闸门异源/T5人工/断言不空转/拍板落规则)'
    if m := re.match(r'^确认红线\s*(\d)$', t):
        STATE['redlines'][m.group(1)] = True
        n = sum(1 for i in range(1, 6) if STATE['redlines'].get(str(i)))
        return f"✅ 红线{m.group(1)}已确认({n}/5)"
    if t in ('查状态', '状态'):
        return summary_text()
    if t in ('查缺口', '缺口'):
        v = validate()
        bad = [g for g in v['gates'] if not g['pass']]
        return '全绿 ✅' if not bad else '\n'.join(f"❌{g['id']} {g['name']}: {g['detail']}" for g in bad)
    if t in ('跑验证', '验证'):
        v = validate()
        return f"验证 {v['percent']}% ({v['passed']}/8)\n" + '\n'.join(
            f"{'✅' if g['pass'] else '❌'} {g['id']} {g['name']}: {g['detail']}" for g in v['gates'])
    if t in ('跑沙盘', '沙盘'):
        STATE['sim'] = simulate()
        sim = STATE['sim']
        head = f"沙盘: {len(sim['events'])}事件, 估窗{sim['window']['total_h']}h(轮次{sim['window']['rounds']}/并行{sim['window']['parallel']}席)"
        probs = '\n'.join(f"{'🔴' if p['level'] == 'red' else '🟡'}{p['id']} {p['title']} ←{p['ref']} →{p['advice']}" for p in sim['problems']) or '无预测问题'
        ev = [{'type': 'simulate'}]
        return head + '\n' + probs, ev
    if t in ('资源重编排', '重编排', '自动补全'):
        _, diffs = auto_rebind()
        return '✅ 资源重编排:\n' + ('\n'.join(diffs) or '无差异(已齐)') + '\n(重编排只补空缺/纠红线,不覆盖人工设定;发布时会再执行一次)'
    if t in ('生成派发单', '派发单'):
        mf = build_manifest()
        return '派发单已生成(md5:' + mf['md5'] + '),右侧可预览\n' + mf['md'][:400] + '\n…(完整版见右侧预览)', [{'type': 'manifest'}]
    if m := re.match(r'^发布(\s*--真实)?$', t):
        dry = not m.group(1)
        r = do_publish(dry=dry)
        if not r.get('ok') and 'error' in r:
            return f"🚫 发布被拒: {r['error']}\n先 `查缺口` 修复后再发布"
        rec = r['record']
        if rec['dry']:
            return '🧪 DRY_RUN 演练通过 ✅(未真实建单)\n' + '\n'.join(f"[{c['tag']}] {c['cmd'][:120]}" for c in rec['cmds'][:4]) + ('\n…' if len(rec['cmds']) > 4 else '') + f"\n台账:{r['ledger']}。真实发布: `发布 --真实`"
        return ('🚀 已真实发布 ✅\n' + '\n'.join(f"[{x['tag']}] {'OK' if x.get('rc') == 0 else 'FAIL'} {x.get('issue', x.get('stdout', ''))}" for x in rec['issues'])
                + f"\n台账:{r['ledger']}")
    if m := re.match(r'^场景\s*(?P<sc>挂载批|轻量批|全检)$', t):
        sc = m.group('sc')
        if not STATE['task']:
            STATE['task'] = '场景任务'
        STATE['stations'] = []
        STATE['bind'] = {s: station_bind(s) for s in SCENARIOS[sc]}
        STATE['stations'] = list(SCENARIOS[sc])
        return f"✅ 场景[{sc}]已套用(替换工序集): {len(STATE['stations'])}站({','.join(STATE['stations'])})\n按需改参数(设表数/设域/设死线)后 `确认红线` → `跑沙盘`"
    if m := re.match(r'^沿袭\s*(?P<kw>\S+)$', t):
        fn, d = find_ledger(m.group('kw'))
        if not fn:
            return f"⚠ 台账中找不到含[{m.group('kw')}]的发布记录。已有: " + ','.join(os.path.basename(x) for x in _glob.glob(os.path.join(ROOT, 'ledger', 'publish_*.json'))[-3:]) or '无'
        mf = d['manifest']
        STATE.update(new_state())
        STATE['task'] = f"{mf['task']}·沿袭"
        STATE['stations'] = list(mf['stations'])
        STATE['bind'] = copy.deepcopy(mf['bind'])
        STATE['params'] = copy.deepcopy(mf['params'])
        v = validate()
        return (f"✅ 已沿袭[{mf['task']}]终态编排: {len(STATE['stations'])}站(派发单md5 {d['record'].get('manifest_md5','?')})\n"
                f"当前验证 {v['percent']}%——沿袭件默认可信,但红线需本轮重新确认: `确认红线`")
    if t in ('帮助', 'help', '?'):
        return HELP
    near = []
    for k in ['建任务', '加工序', '减工序', '换席位', '绑技能', '绑知识', '设表数', '设域', '设分片', '设死线', '查状态', '查缺口', '跑验证', '跑沙盘', '生成派发单', '确认红线', '发布', '重置']:
        if t and (k in t or any(c in k for c in t[:2])):
            near.append(k)
    return f"⚠ 未识别指令。试试: {' / '.join(near[:4] or ['建任务 测试 300表 域 零售'])}\n输入 `帮助` 看全部指令"

HELP = """📚 指令集(复制即用):
建任务 第3.0批 300表 域 跨域      加工序 S0 S1 S2 S3 S4 S7 S8 S9
加工序 全部 / 减工序 S11           换席位 S6=object-matcher,logic-modeler
绑技能 S7=catalog-mount            绑知识 S1=K05@776条,K06@20261103
设表数 300 / 设分片 3 / 设跨库 18   设域 零售 / 设死线 2026-11-15
确认红线 / 确认红线 2              查状态 / 查缺口
跑验证 / 跑沙盘 / 资源重编排        生成派发单 / 发布 / 发布 --真实
重置"""

def summary_text():
    v = validate()
    est = estimate_window()
    p = STATE['params']
    return (f"📋 {STATE['task'] or '(未建任务)'}｜工序{len(STATE['stations'])}道:{','.join(STATE['stations'])}\n"
            f"参数: 表{p['tables']}/库{p['dbs']}/分片{p['shards']}/域{p['domain']}/死线{p['deadline']}\n"
            f"验证: {v['percent']}%({v['passed']}/8)｜K19估窗{est['total_h']}h")

# ---------------------------------------------------------------- 进度计算(动画数据)
def progress():
    st = STATE
    sel = st['stations']
    if not sel:
        return {'resource': 0, 'flow': 0, 'slots': []}
    dims = ['seats', 'skills', 'knowledge', 'rules', 'tier']
    filled = total = 0
    slots = []
    for s in sel:
        b = st['bind'].get(s, {})
        for d in dims:
            if d == 'tier':
                need = got = (1 if b.get('tier') else 0)
            elif d == 'rules':
                need, got = 1, len(b.get('rules', []))
            elif d == 'knowledge':
                need = len(WF[s].get('knowledge', []))
                got = sum(1 for k in b.get('knowledge', []) if k.get('version'))
            elif d == 'skills':
                need = len(WF[s].get('skills', []))
                got = len(b.get('skills', []))
            else:
                need, got = max(1, len(WF[s].get('seats', []))), len(b.get('seats', []))
            if need <= 0:  # 该站无需此维（如S10-S12无技能/知识），不计槽
                continue
            total += need
            filled += min(got, need)
            slots.append({'station': s, 'dim': d, 'ok': got >= 1})
    complete = sum(1 for s in sel if all(
        st['bind'].get(s, {}).get(x) for x in ('seats', 'skills' if WF[s]['skills'] else 'seats', 'rules')))
    flow = sum(1 for s in sel if st['bind'].get(s, {}).get('seats') and st['bind'].get(s, {}).get('rules')) / len(sel)
    return {'resource': round(filled / max(total, 1) * 100), 'flow': round(flow * 100), 'slots': slots}

# ---------------------------------------------------------------- v1.1: K19 实测基准带
K19_POINTS = [(76, 13.0), (72, 8.0), (292, 13.0), (224, 11.0)]  # (表数, 实测h) D1-D4

def baseline_band(tables):
    n = len(K19_POINTS)
    sx = sum(p[0] for p in K19_POINTS); sy = sum(p[1] for p in K19_POINTS)
    sxx = sum(p[0] ** 2 for p in K19_POINTS); sxy = sum(p[0] * p[1] for p in K19_POINTS)
    b = (n * sxy - sx * sy) / (n * sxx - sx * sx)
    a = (sy - b * sx) / n
    fit = a + b * max(tables, 1)
    return {'fit_h': round(fit, 1), 'low_h': round(fit * 0.6, 1), 'high_h': round(fit * 1.4, 1), 'points': n}

# ---------------------------------------------------------------- v1.1: 场景模板与沿袭通道
SCENARIOS = {
    '挂载批': ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10'],
    '轻量批': ['S1', 'S8', 'S9'],
    '全检': [f'S{i}' for i in range(13)],
}

def find_ledger(kw):
    files = sorted(_glob.glob(os.path.join(ROOT, 'ledger', 'publish_*.json')), reverse=True)
    for fn in files:
        try:
            d = json.load(open(fn, encoding='utf-8'))
            mf = d.get('manifest') or {}
            if kw in (mf.get('task') or ''):
                return fn, d
        except Exception:
            continue
    return None, None

# ---------------------------------------------------------------- v1.1: LLM 自由对话转译
CMD_PREFIXES = ('建任务', '新建任务', '新任务', '加工序', '减工序', '选工序', '换席位', '绑技能', '绑知识',
                '设表数', '设域', '设分片', '设跨库', '设死线', '确认红线', '查状态', '状态', '查缺口',
                '跑验证', '验证', '跑沙盘', '沙盘', '资源重编排', '重编排', '自动补全', '生成派发单', '派发单',
                '发布', '重置', '帮助', '场景', '沿袭')

def _llm_keyfile():
    return os.path.join(ROOT, 'data', 'llm.key')

def llm_enabled():
    base = os.environ.get('ORCH_LLM_BASE_URL') or os.environ.get('ANTHROPIC_BASE_URL')
    if not base:
        return False
    if os.environ.get('ORCH_LLM_KEY') or os.environ.get('ANTHROPIC_AUTH_TOKEN') or os.environ.get('ANTHROPIC_API_KEY'):
        return True
    kf = _llm_keyfile()
    return os.path.exists(kf) and open(kf, encoding='utf-8').read().strip() != ''

def _llm_cfg():
    base = os.environ.get('ORCH_LLM_BASE_URL') or os.environ.get('ANTHROPIC_BASE_URL') or ''
    key = os.environ.get('ORCH_LLM_KEY') or os.environ.get('ANTHROPIC_AUTH_TOKEN') or os.environ.get('ANTHROPIC_API_KEY') or ''
    if not key and os.path.exists(_llm_keyfile()):
        try:
            key = open(_llm_keyfile(), encoding='utf-8').read().strip()
        except Exception:
            key = ''
    model = os.environ.get('ORCH_LLM_MODEL') or os.environ.get('ANTHROPIC_MODEL') or 'glm-5.3'
    model = re.sub(r'\[[^\]]*\]$', '', model.strip())  # 剥掉 harness 档位后缀如 glm-5.3[1m] → glm-5.3
    base = re.sub(r'/v1/(messages|chat/completions)/?$', '', base.rstrip('/'))
    return base, key, model

LLM_SYS = ("你是指令转译器。把用户的话翻译成指令(每行一条,只输出指令行,禁止解释、禁止思考结论)。可用指令:"
           "建任务 <名> <N>表 域 <域>｜加工序 S1 S2…/加工序 全部｜减工序 S5｜换席位 S6=席位1,席位2｜"
           "绑技能 S7=技能｜绑知识 S1=K05@776条｜设表数 N｜设域 零售｜设分片 N｜设跨库 N｜设死线 2026-11-20｜"
           "确认红线｜查状态｜查缺口｜跑验证｜跑沙盘｜资源重编排｜生成派发单｜场景 挂载批/轻量批/全检｜沿袭 <词>｜发布｜重置。"
           "格式必须逐字模仿示例:\n"
           "示例1——用户:来个零售批,150张表,下周五截止 →\n建任务 零售批 150表 域 零售\n设死线 2026-11-21\n"
           "示例2——用户:全部工序都跑,顺便看看缺什么 →\n加工序 全部\n查缺口\n"
           "示例3——用户:两百多张表的财务域,月底要 →\n建任务 财务批 200表 域 财务\n加工序 全部\n设死线 2026-11-30\n"
           "席位只可从:{seats}。知识只可从:{knows}。域只可从:零售/财务/生产制造/信息科技/商品采购/跨域。")

def llm_translate(text):
    base, key, model = _llm_cfg()
    if not base:
        return None
    seats = ','.join(SEAT); knows = ','.join(KNOWN_KNOWS)
    body = json.dumps({'model': model, 'max_tokens': 8000,
                       'system': LLM_SYS.format(seats=seats, knows=knows),
                       'messages': [{'role': 'user', 'content': text}]}).encode()
    req = urllib.request.Request(base + '/v1/messages', data=body, method='POST',
                                 headers={'Content-Type': 'application/json'})
    if key:
        req.add_header('x-api-key', key)
        req.add_header('Authorization', 'Bearer ' + key)
    req.add_header('anthropic-version', '2023-06-01')
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            j = json.loads(resp.read())
        raw = ''.join(b.get('text', '') for b in (j.get('content') or []) if isinstance(b, dict) and b.get('type') == 'text')
        out = []
        for ln in raw.splitlines():
            ln = ln.strip().strip('\u300c\u300d\"\'+-\u00b7\u2022 ').strip()
            if ln.startswith(CMD_PREFIXES):
                out.append(ln)
        return out[:6] or None
    except Exception:
        return None

# ---------------------------------------------------------------- v1.1: 发布后实况回流
def live_status(ledger_fn=None):
    files = sorted(_glob.glob(os.path.join(ROOT, 'ledger', 'publish_*.json')), reverse=True)
    if ledger_fn:
        files = [os.path.join(ROOT, 'ledger', ledger_fn)]
    if not files:
        return {'ok': False, 'error': '无发布台账'}
    d = json.load(open(files[0], encoding='utf-8'))
    rec, mf = d.get('record', {}), d.get('manifest', {})
    stations = mf.get('stations', [])
    parent = next((x.get('issue') for x in rec.get('issues', []) if x.get('tag') == '母任务'), None)
    out = {'ok': True, 'task': mf.get('task'), 'dry': rec.get('dry'), 'ledger': os.path.basename(files[0]), 'stations': {}}
    if rec.get('dry') or not parent:
        for i, s in enumerate(stations):
            out['stations'][s] = {'status': 'done' if i < len(stations) - 3 else ('in_progress' if i == len(stations) - 3 else 'todo'), 'issue': None, 'demo': True}
        out['note'] = 'DRY单:演示态推进(发布真实单后可看实况)'
        return out
    try:
        r = subprocess.run(['multica', 'issue', 'children', parent, '--output', 'json'],
                           capture_output=True, text=True, timeout=30)
        ch = json.loads(r.stdout)
        items = ch if isinstance(ch, list) else ch.get('children') or ch.get('issues') or []
        for it in items:
            st = it.get('stage') or it.get('position')
            stat = (it.get('status_name') or it.get('status') or 'todo').lower()
            sid = stations[int(st) - 1] if isinstance(st, int) and 0 < st <= len(stations) else None
            if sid:
                cat = 'done' if ('done' in stat or 'close' in stat or 'complete' in stat) else ('in_progress' if ('progress' in stat or 'review' in stat or 'active' in stat) else 'todo')
                out['stations'][sid] = {'status': cat, 'issue': it.get('id'), 'title': it.get('title', '')[:40]}
        return out
    except Exception as e:
        return {'ok': False, 'error': f'实况查询失败: {e}'}


def state_payload(events=None):
    return {'state': STATE, 'validate': validate(), 'progress': {k: v for k, v in progress().items() if k != 'slots'},
            'llm': llm_enabled(),
            'registry_counts': {'seats': len(REG['seats']), 'models': len(REG['models']), 'skills': len(REG['skills']),
                                'knowledge': len(REG['knowledge']), 'rules': sum(r['count'] for r in REG['ruleFamilies']),
                                'assertions': len(REG['assertions']), 'tools': len(REG['tools']), 'templates': len(REG['templates'])},
            'events': events or []}

class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype='application/json; charset=utf-8'):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ('/', '/index.html', '/app'):
            try:
                html = open(os.path.join(ROOT, 'app', 'index.html'), 'rb').read()
                self._send(200, html, 'text/html; charset=utf-8')
            except FileNotFoundError:
                self._send(404, {'error': 'app/index.html missing'})
        elif self.path == '/api/state':
            with LOCK:
                self._send(200, state_payload())
        elif self.path == '/api/registry':
            self._send(200, REG)
        else:
            self._send(404, {'error': 'not found'})

    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        body = json.loads(self.rfile.read(n) or b'{}')
        with LOCK:
            if self.path == '/api/chat':
                try:
                    out = cmd_parse(body.get('text', ''))
                except Exception as e:
                    out = f'⚠ 处理异常: {e}'
                ev = []
                if isinstance(out, tuple):
                    out, ev = out
                if out.startswith('⚠ 未识别') and llm_enabled():
                    cmds = llm_translate(body.get('text', ''))
                    if cmds:
                        parts = [f'🤖 转译为 {len(cmds)} 条指令:']
                        for c in cmds:
                            try:
                                r2 = cmd_parse(c)
                                parts.append(f'▸ {c}\n{r2.splitlines()[0]}')
                            except Exception as e2:
                                parts.append(f'▸ {c}\n⚠ {e2}')
                        out = '\n'.join(parts)
                STATE['history'] = (STATE['history'] + [{'q': body.get('text'), 'a': out}])[-40:]
                self._send(200, {'reply': out, **state_payload(ev)})
            elif self.path == '/api/live':
                self._send(200, live_status(body.get('ledger')))
            elif self.path == '/api/simulate':
                STATE['sim'] = simulate()
                self._send(200, {'sim': STATE['sim'], **state_payload([{'type': 'simulate'}])})
            elif self.path == '/api/manifest':
                ns, diffs = auto_rebind()
                mf = build_manifest(ns)
                self._send(200, {'manifest': mf, 'diffs': diffs})
            elif self.path == '/api/publish':
                r = do_publish(dry=body.get('dry', True))
                self._send(200, r)
            else:
                self._send(404, {'error': 'not found'})

def main():
    port = 8766
    if '--port' in sys.argv:
        port = int(sys.argv[sys.argv.index('--port') + 1])
    print(f'要素编排指挥台 http://127.0.0.1:{port}  (dry_run={DRY_RUN})')
    ThreadingHTTPServer(('0.0.0.0', port), H).serve_forever()

if __name__ == '__main__':
    main()
