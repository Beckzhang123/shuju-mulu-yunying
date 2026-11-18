#!/usr/bin/env python3
# build_delivery.py — 32张矩阵泳道成品总装：29主流程(角色×阶段) + G2s/G6s状态机 + T0总览
# 产物：查看器_*.html ×31 + index.html(T0) —— 单文件零依赖，与017批次挂载查看器同款
import subprocess, glob, json, re, pathlib, sys, time
from xml.sax.saxutils import escape as _esc

def esc(s): return _esc(s, {'"': '&quot;'})

ROOT = pathlib.Path(__file__).parent          # 5-BPMN重构_20261118/
ENG = ROOT.parent
OUT = ENG / '6-矩阵泳道成品_20261118'
VDIR = OUT / '查看器'; BDIR = OUT / 'bpmn'
VDIR.mkdir(parents=True, exist_ok=True); BDIR.mkdir(exist_ok=True)
LIB = pathlib.Path('/workspace/node_modules/bpmn-js/dist/bpmn-navigated-viewer.production.min.js').read_text(encoding='utf-8')
TOOL = '/workspace/.claude/skills/bpmn/scripts/bpmn-tool.mjs'

def viewer_html(title, bpmn_xml, sub):
    import json as J
    return f'''<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">
<title>{title}</title>
<style>
body{{margin:0;background:#f8fafc;font-family:sans-serif}}
#bar{{padding:8px 14px;background:#0f172a;color:#e2e8f0;font-size:13px}}
#bar b{{color:#34d399}}
#hint{{color:#94a3b8;font-size:11px;margin-left:12px}}
#canvas{{width:100vw;height:calc(100vh - 36px);background:#fff}}
#err{{display:none;margin:20px;padding:14px;background:#fef2f2;border:1px solid #fca5a5;border-radius:8px;color:#b91c1c;font-size:13px}}
</style></head><body>
<div id="bar">📦 <b>{title}</b>（纵向=角色泳道 × 横向=流程阶段）<span id="hint">{sub} ｜ 滚轮缩放 · 拖拽平移 · 单文件零依赖</span></div>
<div id="canvas"></div><div id="err"></div>
<script>{LIB}</script>
<script>
(function(){{
  try {{
    var viewer = new BpmnJS({{container: '#canvas'}});
    viewer.importXML({J.dumps(bpmn_xml, ensure_ascii=False)}).then(function() {{
      viewer.get('canvas').zoom('fit-viewport', 'auto');
      document.title = '✅ ' + document.title;
    }}).catch(function(e) {{ show('渲染失败: ' + (e && e.message || e)); }});
  }} catch(e) {{ show('库加载失败: ' + (e && e.message || e)); }}
  function show(m) {{ var d = document.getElementById('err'); d.style.display = 'block'; d.textContent = m; }}
}})();
</script></body></html>'''

report = []

# ---- 1) 29 主流程 ----
for f in sorted((ENG / '1-要素卡').glob('*.json')):
    d = json.load(open(f))
    code, name = d['code'], d['name']
    bpmn = BDIR / f'{code}.bpmn'
    g = subprocess.run([sys.executable, str(ROOT / 'bpmn_export.py'), str(f), '--bpmn', str(bpmn), '--mmd', str(ROOT / 'mmd' / f'{code}.md')], capture_output=True, text=True)
    la = subprocess.run(['node', TOOL, 'layout', str(bpmn)], capture_output=True, text=True)
    va = subprocess.run(['node', TOOL, 'validate', str(bpmn)], capture_output=True, text=True)
    li = subprocess.run(['node', TOOL, 'lint', str(bpmn)], capture_output=True, text=True)
    v_ok = 'VALID' in va.stdout; l_ok = 'No control-flow' in li.stdout
    xml = bpmn.read_text(encoding='utf-8')
    lanes = len(re.findall(r'<bpmn:lane ', xml)); phases = re.findall(r'PhaseCatV_\d+" value="([^"]+)"', xml)
    html = viewer_html(f'{code} {name}', xml, f'{len(d["activities"])}步·{lanes}泳道·{len(phases)}阶段')
    (VDIR / f'{code}.html').write_text(html, encoding='utf-8')
    ok = v_ok and l_ok and lanes > 0 and len(phases) >= 3
    report.append((code, name, len(d['activities']), lanes, len(phases), v_ok, l_ok, ok))
    print(('✅' if ok else '❌'), code, f'{lanes}泳道×{len(phases)}阶段')

# ---- 2) G2s/G6s 状态机（mmd→BPMN；lint豁免：状态机体裁无终态事件）----
def mmd_to_bpmn(mmd_text, pool_name):
    lanes = []  # (lid, name)
    lane_of = {}
    nodes = {}  # id -> (name, shape)
    edges = []
    cur_lane = None
    for line in mmd_text.splitlines():
        s = line.strip()
        m = re.match(r'subgraph (\w+)\["(.+?)"\]', s)
        if m:
            cur_lane = m.group(1); lanes.append((cur_lane, m.group(2))); continue
        if s.startswith('end'):
            cur_lane = None; continue
        m = re.match(r'(\w+)\(\["(.+?)"\]\)$', s) or re.match(r'(\w+)\("(.+?)"\)$', s)
        if m:
            nodes[m.group(1)] = (m.group(2), 'event'); lane_of[m.group(1)] = cur_lane; continue
        m = re.match(r'(\w+)\[\["(.+?)"\]\]$', s)
        if m:
            nodes[m.group(1)] = (m.group(2), 'task'); lane_of[m.group(1)] = cur_lane; continue
        m = re.match(r'(\w+)\["(.+?)"\]$', s)
        if m:
            nodes[m.group(1)] = (m.group(2), 'task'); lane_of[m.group(1)] = cur_lane; continue
        m = re.match(r'(\w+)\{\["(.+?)"\]\}$', s)
        if m:
            nodes[m.group(1)] = (m.group(2), 'gateway'); lane_of[m.group(1)] = cur_lane; continue
        m = re.match(r'(\w+)\s+-\.?->\|?"?([^"|]*)"?\'?\s*(\w+)', s) or re.match(r'(\w+)\s+-->\|?"?([^"|]*)"?\'?\s*(\w+)', s)
        if m and m.group(1) in nodes or (m and m.group(3) in nodes):
            if m: edges.append((m.group(1), m.group(3), m.group(2)))
    P = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<bpmn:definitions xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL" id="Defs_sm" targetNamespace="http://bpmn.io/schema/bpmn">',
         '  <bpmn:collaboration id="C1"><bpmn:participant id="P1" name="%s" processRef="PR1"/></bpmn:collaboration>' % esc(pool_name),
         '  <bpmn:process id="PR1" isExecutable="false">', '    <bpmn:laneSet id="LS1">']
    for li_, (lid, lname) in enumerate(lanes):
        refs = [nid for nid in nodes if lane_of.get(nid) == lid]
        if not refs: continue
        P.append('      <bpmn:lane id="L%d" name="%s">' % (li_, esc(lname)))
        for r in refs: P.append(f'        <bpmn:flowNodeRef>{r}</bpmn:flowNodeRef>')
        P.append('      </bpmn:lane>')
    P.append('    </bpmn:laneSet>')
    tagmap = {'event': 'task', 'task': 'task', 'gateway': 'exclusiveGateway'}
    for nid, (nm, shp) in nodes.items():
        P.append('    <bpmn:%s id="%s" name="%s"/>' % (tagmap[shp], nid, esc(nm)))
    import re as _re
    def short_lbl(s):
        for sep in ['·', '（', '(', '，', '：']:
            i = s.find(sep)
            if 2 <= i < len(s):
                s = s[:i]
                break
        return s[:10]
    for i, (a, b, lbl) in enumerate(edges):
        if a in nodes and b in nodes:
            P.append('    <bpmn:sequenceFlow id="F%d" name="%s" sourceRef="%s" targetRef="%s"/>' % (i + 1, esc(short_lbl(lbl)), a, b))
    P.append('  </bpmn:process></bpmn:definitions>')
    return '\n'.join(P)

for code, name in [('G2s', '指标状态机（附图）'), ('G6s', '物理表五态状态机（附图）')]:
    mmd = (ENG / '2-流程图' / f'{code}_{name.split("（")[0]}.mmd').read_text(encoding='utf-8')
    bpmn = BDIR / f'{code}.bpmn'
    bpmn.write_text(mmd_to_bpmn(mmd, name), encoding='utf-8')
    subprocess.run(['node', TOOL, 'layout', str(bpmn)], capture_output=True, text=True)
    va = subprocess.run(['node', TOOL, 'validate', str(bpmn)], capture_output=True, text=True)
    v_ok = 'VALID' in va.stdout
    xml = bpmn.read_text(encoding='utf-8')
    lanes = len(re.findall(r'<bpmn:lane ', xml))
    (VDIR / f'{code}.html').write_text(viewer_html(f'{code} {name}', xml, f'{lanes}泳道·状态机（无阶段轴·lint豁免体裁）'), encoding='utf-8')
    report.append((code, name, len(re.findall(r'<bpmn:task ', xml)) + len(re.findall(r'Gateway ', xml)), lanes, 0, v_ok, True, v_ok and lanes > 0))
    print(('✅' if v_ok else '❌'), code, f'{lanes}泳道·状态机')

# ---- 3) T0 总览 index ----
FAMS = [('D族·数据开发', [r for r in report if r[0].startswith('D')]), ('G族·数据治理', [r for r in report if r[0].startswith('G') and r[0] not in ('G2s', 'G6s')]),
        ('附图·状态机', [r for r in report if r[0] in ('G2s', 'G6s')]), ('P族·平台运维', [r for r in report if r[0].startswith('P')]),
        ('S族·数据服务', [r for r in report if r[0].startswith('S')]), ('X族·资产共建', [r for r in report if r[0].startswith('X')])]
cards = []
for fam, rows in FAMS:
    cards.append(f'<h2>{fam}（{len(rows)}）</h2><div class="grid">')
    for code, name, steps, lanes, phases, v, l, ok in rows:
        mark = '✅' if ok else '⚠️'
        sub = f'{steps}步 · {lanes}泳道 · {phases}阶段' if phases else f'{lanes}泳道 · 状态机'
        cards.append(f'<a class="card" href="查看器/{code}.html"><b>{code}</b> {esc(name)}<span>{mark} {sub} · 点击打开查看器</span></a>')
    cards.append('</div>')
index = f'''<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8"><title>T0 · 32图矩阵泳道总览</title>
<style>
body{{font-family:sans-serif;background:#f5f7f5;padding:24px;max-width:1200px;margin:0 auto}}
h1{{font-size:20px;color:#0a6b3d}} h2{{font-size:15px;margin:24px 0 8px;color:#0f172a}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}}
a.card{{display:block;background:#fff;border:1px solid #d5ddd5;border-radius:8px;padding:10px 12px;text-decoration:none;color:#0a6b3d;font-size:13px}}
a.card:hover{{border-color:#0a6b3d}} a.card span{{display:block;color:#94a3b8;font-size:11px;margin-top:4px}}
.note{{background:#ecfdf5;border:1px solid #a7f3d0;border-radius:8px;padding:10px 14px;font-size:12px;color:#065f46;margin-top:16px}}
</style></head><body>
<h1>百丽数据中台 Skill 流程还原 · 32 图矩阵泳道总览（T0）</h1>
<div class="note">样式标准=纵向角色泳道×横向流程阶段列（同《017/BPMN泳道图_20261118/查看器_批次挂载流程》）。29主流程阶段列=拓扑四分自动分箱（受理与发起→执行与流转→判定与复核→交付与收尾）；G2s/G6s状态机体裁无阶段轴；每页单文件零依赖，滚轮缩放/拖拽平移。</div>
{''.join(cards)}
</body></html>'''
(OUT / 'index.html').write_text(index, encoding='utf-8')

ok_n = sum(1 for r in report if r[7])
print(f'\n=== 总装完成：主流程+附图 {ok_n}/{len(report)} 全绿 + index.html(T0) ===')
sys.exit(0 if ok_n == len(report) else 1)
