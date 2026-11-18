#!/usr/bin/env python3
# gen_swimlane.py — bl技能库要素卡 → 泳道Mermaid DSL（V0.3样式：横向流程推进·纵向角色泳道）
# 用法: python3 gen_swimlane.py <要素卡.json> [--out xx.md]   # 不加--out打印到stdout
# 形状映射: start/end=圆端框 task=工序框 decision=菱形 approval=六边 system=圆柱(平台/系统)
# 泳道=subgraph(角色), 内部 direction LR; 异常处置台账不入图(写DSL尾部注释留痕)
import json, sys, re, pathlib

CUT = 24  # 节点文字截断长度（V0.3样式短文案）

def esc(s: str) -> str:
    return s.replace('"', "'").replace('\n', ' ')

def cut(s: str) -> str:
    return s if len(s) <= CUT else s[:CUT - 1] + '…'

def shape_of(a: dict) -> str:
    t = a.get('type', 'task')
    label = f'{a["id"]}·{cut(esc(a["name"]))}'
    if t in ('start', 'end'):
        return f'{a["id"]}(["{label}"])'
    if t == 'decision':
        return f'{a["id"]}{{"{label}"}}'
    if t == 'approval':
        return f'{a["id"]}{{{{"{label}"}}}}'
    if t == 'system':
        return f'{a["id"]}[("{label}")]'
    return f'{a["id"]}["{label}"]'

def gen(d: dict) -> str:
    roles = d.get('roles') or []
    acts = d.get('activities') or []
    by_role = {r: [] for r in roles}
    for a in acts:
        by_role.setdefault(a.get('role', roles[0] if roles else '未分配'), []).append(a)
    # 泳道顺序：按该角色首个活动在流程中的出现序
    order = []
    for a in acts:
        r = a.get('role', '')
        if r not in order:
            order.append(r)
    order += [r for r in roles if r not in order]

    # V0.3 配色：泳道带灰绿交替；节点白底彩边（工序绿/判定琥珀/审批红/平台蓝/端点绿底）
    LANE_FILLS = ['#f8fafc', '#f0fdf4', '#f8fafc', '#ecfdf5', '#f8fafc', '#f0fdf4', '#f8fafc']
    NODE_STYLE = {
        'start': 'fill:#ecfdf5,stroke:#10b981,color:#0f172a',
        'end': 'fill:#ecfdf5,stroke:#10b981,color:#0f172a',
        'task': 'fill:#ffffff,stroke:#10b981,color:#0f172a',
        'decision': 'fill:#fffbeb,stroke:#f59e0b,color:#0f172a',
        'approval': 'fill:#fef2f2,stroke:#ef4444,color:#0f172a',
        'system': 'fill:#eff6ff,stroke:#3b82f6,color:#0f172a',
    }
    L = ['flowchart LR']
    for ri, role in enumerate(order):
        L.append(f'  subgraph L{ri}["{esc(role)}"]')
        L.append('    direction LR')
        for a in by_role.get(role, []):
            L.append(f'    {shape_of(a)}')
        L.append('  end')
    for a in acts:
        for nxt in a.get('next') or []:
            L.append(f'  {a["id"]} --> {nxt}')
    for ri in range(len(order)):
        L.append(f'  style L{ri} fill:{LANE_FILLS[ri % len(LANE_FILLS)]},stroke:#cbd5e1')
    for a in acts:
        L.append(f'  style {a["id"]} {NODE_STYLE.get(a.get("type", "task"), NODE_STYLE["task"])}')
    # 异常处置台账 → 注释留痕（不入图）
    for e in d.get('exceptions') or []:
        L.append(f'  %% 异常[{e.get("id")}]: {esc(e.get("trigger",""))[:40]} → {esc(e.get("disposition",""))[:40]}')
    return '\n'.join(L) + '\n'

if __name__ == '__main__':
    src = pathlib.Path(sys.argv[1])
    d = json.load(open(src))
    dsl = gen(d)
    out = None
    for i, a in enumerate(sys.argv[2:], start=2):
        if a.startswith('--out='):
            out = a[6:]
        elif a == '--out' and i + 1 < len(sys.argv):
            out = sys.argv[i + 1]
    if out:
        pathlib.Path(out).write_text(dsl, encoding='utf-8')
        print(f'✅ {d["code"]} {d["name"]} → {out} ({len(d["activities"])}步/{len(d.get("roles") or [])}角色)')
    else:
        sys.stdout.write(dsl)
