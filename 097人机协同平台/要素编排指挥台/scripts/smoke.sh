#!/usr/bin/env bash
# smoke.sh — 端到端冒烟：起服→API全打→DRY发布→截图
set -e
cd "$(dirname "$0")/.."
PORT=${PORT:-8766}
python3 server.py --port $PORT --dry-run & SRV=$!
trap "kill $SRV 2>/dev/null" EXIT
sleep 1.2
echo "== 1 /api/state 注册表计数 =="
curl -s localhost:$PORT/api/state | python3 -c "
import json,sys
r=json.load(sys.stdin);c=r['registry_counts']
print('  counts:',c); assert c['seats']==15 and c['models']==9 and c['skills']==18 and c['rules']==158, '计数不符'
print('  ✅ 注册表OK')"
echo "== 2 对话全链 =="
for cmd in "建任务 冒烟批次 300表 域 跨域" "加工序 全部" "确认红线" "设分片 3" "设死线 2026-11-20" "查缺口"; do
  curl -s -X POST localhost:$PORT/api/chat -d "{\"text\": \"$cmd\"}" | python3 -c "
import json,sys; r=json.load(sys.stdin); print('  >', r['reply'].split(chr(10))[0][:80])"
done
echo "== 3 验证100% =="
curl -s -X POST localhost:$PORT/api/chat -d '{"text": "跑验证"}' | python3 -c "
import json,sys; r=json.load(sys.stdin); v=r['validate']; print('  percent:', v['percent']); assert v['percent']==100, '未达100'; print('  ✅ 100%解锁')"
echo "== 4 沙盘 =="
curl -s -X POST localhost:$PORT/api/simulate -d '{}' | python3 -c "
import json,sys; s=json.load(sys.stdin)['sim']; print('  events:',len(s['events']),'problems:',len(s['problems']),'window:',s['window']['total_h'],'h'); assert len(s['events'])>=13"
echo "== 5 派发单+DRY发布 =="
curl -s -X POST localhost:$PORT/api/manifest -d '{}' | python3 -c "
import json,sys; m=json.load(sys.stdin); assert '| 工序 |' in m['manifest']['md']; print('  ✅ 派发单', m['manifest']['md5'], 'diffs:', m['diffs'])"
curl -s -X POST localhost:$PORT/api/publish -d '{"dry": true}' | python3 -c "
import json,sys; r=json.load(sys.stdin); assert r['ok'], r.get('error')
cmds=r['record']['cmds']; print('  cmds:', len(cmds), '| 母任务:', cmds[0]['cmd'][:60], '...')
assert any('--stage' in c['cmd'] for c in cmds); print('  ✅ DRY发布 stage链构造OK')"
echo "== 5.5 v1.1: 场景/沿袭/实况 =="
curl -s -X POST localhost:$PORT/api/chat -d '{"text": "场景 轻量批"}' | python3 -c "
import json,sys; r=json.load(sys.stdin); assert len(r['state']['stations'])==3, r['state']['stations']; print('  ✅ 场景轻量批=3站')"
curl -s -X POST localhost:$PORT/api/chat -d '{"text": "沿袭 冒烟"}' | python3 -c "
import json,sys; r=json.load(sys.stdin); assert '沿袭' in r['state']['task'] and len(r['state']['stations'])==13; print('  ✅ 沿袭恢复13站')"
curl -s -X POST localhost:$PORT/api/live -d '{}' | python3 -c "
import json,sys; L=json.load(sys.stdin); assert L['ok'] and L['dry']; print('  ✅ 实况DRY演示态:', len(L['stations']), '站')"
echo "== 6 截图 =="
CHROME=/home/knodo/.cache/ms-playwright/chromium-1248/chrome-linux64/chrome
timeout 40 $CHROME --headless --no-sandbox --disable-gpu --virtual-time-budget=8000 --screenshot=/tmp/orch_smoke.png --window-size=1600,950 "http://127.0.0.1:$PORT/" 2>/dev/null || echo "  (截图跳过)"
python3 -c "from PIL import Image; im=Image.open('/tmp/orch_smoke.png'); print('  shot:', im.size)" 2>/dev/null || true
echo "== 冒烟完成 ✅ =="
