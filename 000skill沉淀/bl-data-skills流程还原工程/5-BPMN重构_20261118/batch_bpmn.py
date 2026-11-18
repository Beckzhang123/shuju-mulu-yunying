#!/usr/bin/env python3
# batch_bpmn.py — 29张要素卡全量BPMN化：导出→layout→validate→lint(全绿门槛)→汇总报告
import subprocess, glob, pathlib, sys, time

ROOT = pathlib.Path(__file__).parent
CARDS = ROOT.parent / '1-要素卡'
TOOL = '/workspace/.claude/skills/bpmn/scripts/bpmn-tool.mjs'

rows = []
fails = []
for f in sorted(CARDS.glob('*.json')):
    code = f.name.split('_')[0]
    bpmn = ROOT / 'bpmn' / f'{code}.bpmn'
    mmd = ROOT / 'mmd' / f'{code}.md'
    g = subprocess.run([sys.executable, str(ROOT / 'bpmn_export.py'), str(f), '--bpmn', str(bpmn), '--mmd', str(mmd)],
                       capture_output=True, text=True)
    info = g.stdout.strip().split('｜') if g.stdout else ['❌导出失败', g.stderr[:80]]
    la = subprocess.run(['node', TOOL, 'layout', str(bpmn)], capture_output=True, text=True)
    va = subprocess.run(['node', TOOL, 'validate', str(bpmn)], capture_output=True, text=True)
    li = subprocess.run(['node', TOOL, 'lint', str(bpmn)], capture_output=True, text=True)
    v_ok = 'VALID' in va.stdout
    l_ok = 'No control-flow anti-patterns' in li.stdout
    status = '✅' if (v_ok and l_ok) else '❌'
    if not (v_ok and l_ok): fails.append((code, va.stdout[:100] + li.stdout[:200]))
    rows.append((code, info[1] if len(info) > 1 else '', info[2] if len(info) > 2 else '',
                 'V✓' if v_ok else 'V✗', 'L✓' if l_ok else 'L✗', status))
    print(status, code, (info[1] if len(info) > 1 else ''), (info[2] if len(info) > 2 else ''))
    time.sleep(0.3)

report = ['# 29图 BPMN 化质检报告（2026-11-18）', '', '| 码 | 规模 | 修复 | validate | lint | 结果 |', '|---|---|---|---|---|---|']
for r in rows:
    report.append(f'| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |')
report.append('')
report.append(f'## 小计：{"全绿 ✅" if not fails else "失败 " + str(len(fails))}（{sum(1 for r in rows if r[5]=="✅")}/{len(rows)}）')
for c, msg in fails:
    report.append(f'\n### {c}\n```\n{msg}\n```')
(ROOT / '质检报告_BPMN化.md').write_text('\n'.join(report), encoding='utf-8')
print(f'\n=== {sum(1 for r in rows if r[5]=="✅")}/{len(rows)} 全绿，报告 → 质检报告_BPMN化.md ===')
sys.exit(1 if fails else 0)
