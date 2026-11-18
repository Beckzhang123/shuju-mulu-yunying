#!/usr/bin/env python3
# batch_update.py — 28张主流程泳道化批量更新（串行·逐张校验·日志落盘）
# 用法: python3 batch_update.py            # 全量执行
#       python3 batch_update.py D2 G3      # 只跑指定码
import subprocess, re, pathlib, sys, time, glob, html as H

ROOT = pathlib.Path(__file__).parent
NAV = ROOT.parent / '3-ProcessOn上传记录' / '流程图导航.html'
CARDS = ROOT.parent / '1-要素卡'
DSL_DIR = ROOT / 'dsl'
SKIP = {'T0', 'G2s', 'G6s', 'D1'}  # D1已完成; T0走导图; G2s/G6s不动

# 从导航html解析 code → (title, chartId)
nav_text = NAV.read_text(encoding='utf-8')
items = []
for m in re.finditer(r'<a id="po-\d+" href="https://www\.processon\.com/(?:mindmap|diagraming)/(\w+)"[^>]*><b>(\w+)</b>\s*([^<]+)</a>', nav_text):
    chart_id, code, name = m.group(1), m.group(2), m.group(3).strip()
    items.append((code, f'百丽Skill流程还原·{code}_{name}' if code != 'T0' else '百丽Skill流程还原·T0 流程全景地图', chart_id))
by_code = {c: (t, i) for c, t, i in items}

targets = [a for a in sys.argv[1:]] or [c for c, _, _ in items if c not in SKIP]
log = ['# 32图泳道化批量更新日志（2026-11-18）', '', '| 码 | 标题 | chartId | 步/角色 | 结果 |', '|---|---|---|---|---|']
ok = fail = 0
for code in targets:
    if code in SKIP:
        log.append(f'| {code} | — | — | — | 跳过（{"试点已完成" if code == "D1" else "特例处置"}） |')
        continue
    title, chart_id = by_code[code]
    card = glob.glob(str(CARDS / f'{code}_*.json'))
    if not card:
        log.append(f'| {code} | {title} | {chart_id} | — | ❌ 要素卡缺失 |'); fail += 1
        continue
    dsl_path = DSL_DIR / f'{code}.md'
    g = subprocess.run([sys.executable, str(ROOT / 'gen_swimlane.py'), card[0], '--out', str(dsl_path)], capture_output=True, text=True)
    info = g.stdout.strip()
    r = subprocess.run(['cli-anything-processon', 'update', 'content', '--chart-id', chart_id,
                        '--title', title, '--dsl-file', str(dsl_path), '--execute', '--json'],
                       capture_output=True, text=True, timeout=60)
    success = '更新成功' in r.stdout
    if success: ok += 1
    else: fail += 1
    mark = '✅' if success else f'❌ {r.stdout[:120] + r.stderr[:120]}'
    log.append(f'| {code} | {title} | {chart_id} | {info.split("（")[-1].rstrip("）") if "（" in info else ""} | {mark} |')
    print(f'{"✅" if success else "❌"} {code} {title}')
    time.sleep(1.5)

log.append('')
log.append(f'## 小计：成功 {ok} / 失败 {fail}（目标 {len(targets)} 张）')
(ROOT / '批量更新日志.md').write_text('\n'.join(log) + '\n', encoding='utf-8')
print(f'\n=== 完成：成功{ok} 失败{fail}，日志 → 批量更新日志.md ===')
