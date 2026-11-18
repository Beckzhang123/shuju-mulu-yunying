#!/usr/bin/env python3
# publish_processon.py — 29张BPMN重构版Mermaid发布到ProcessOn(chartId不变·零点数·逐张回执)
import subprocess, re, pathlib, sys, time
ROOT = pathlib.Path(__file__).parent
NAV = ROOT.parent / '3-ProcessOn上传记录' / '流程图导航.html'
nav = NAV.read_text(encoding='utf-8')
items = re.findall(r'<a id="po-\d+" href="https://www\.processon\.com/diagraming/(\w+)"[^>]*><b>(\w+)</b>\s*([^<]+)</a>', nav)
by_code = {c: (f'百丽Skill流程还原·{c}_{n.strip()}', i) for i, c, n in items}
log = ['# ProcessOn 发布日志·BPMN重构版（2026-11-18）', '', '| 码 | chartId | 回执 |', '|---|---|---|']
ok = fail = 0
for code in sorted(by_code):
    if code in ('T0', 'G2s', 'G6s'): continue
    title, cid = by_code[code]
    mmd = ROOT / 'mmd' / f'{code}.md'
    r = subprocess.run(['cli-anything-processon', 'update', 'content', '--chart-id', cid,
                        '--title', title, '--dsl-file', str(mmd), '--execute', '--json'],
                       capture_output=True, text=True, timeout=60)
    success = '更新成功' in r.stdout
    log.append(f'| {code} | {cid} | {"✅更新成功" if success else "❌" + (r.stdout[:80] + r.stderr[:80])} |')
    print('✅' if success else '❌', code)
    ok += success; fail += (not success)
    time.sleep(1.5)
log.append(f'\n## 小计：成功{ok}/失败{fail}（T0导航树与G2s/G6s状态机维持现状，不参与BPMN化）')
(ROOT / 'ProcessOn发布日志.md').write_text('\n'.join(log), encoding='utf-8')
print(f'\n=== 发布完成 {ok}/{ok+fail} ===')
sys.exit(1 if fail else 0)
