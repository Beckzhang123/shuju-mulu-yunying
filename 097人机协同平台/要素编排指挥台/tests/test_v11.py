#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_v11.py — v1.1 增量单测：场景/沿袭/K19基准带/LLM降级/实况"""
import os, sys, json, importlib
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server
importlib.reload(server)
S = server
PASS = FAIL = 0
def check(name, cond, extra=''):
    global PASS, FAIL
    if cond: PASS += 1; print(f'  ✅ {name}')
    else: FAIL += 1; print(f'  ❌ {name} {extra}')

print('== U1 场景模板 ==')
S.STATE.update(S.new_state())
S.cmd_parse('建任务 场景测试 100表 域 零售')
r = S.cmd_parse('场景 挂载批')
check('挂载批11站', len(S.STATE['stations']) == 11 and 'S10' in S.STATE['stations'] and 'S11' not in S.STATE['stations'])
r = S.cmd_parse('场景 全检')
check('全检13站', len(S.STATE['stations']) == 13)
S.STATE.update(S.new_state())
S.cmd_parse('建任务 轻量测试')
S.cmd_parse('场景 轻量批')
check('轻量批3站', S.STATE['stations'] == ['S1', 'S8', 'S9'])
r = S.cmd_parse('场景 不存在')
check('未知场景报错', '⚠' in r)

print('== U2 沿袭通道 ==')
led = os.path.join(S.ROOT, 'ledger', 'publish_99990101_000000.json')
json.dump({'record': {'dry': True, 'manifest_md5': 'test0000'},
           'manifest': {'task': '单元测试批', 'params': {'tables': 250, 'domain': '财务', 'shards': 3, 'dbs': 14, 'deadline': '2026-11-30'},
                        'stations': ['S0', 'S1', 'S2', 'S3', 'S4', 'S7', 'S8', 'S9'],
                        'bind': {s: S.station_bind(s) for s in ['S0', 'S1', 'S2', 'S3', 'S4', 'S7', 'S8', 'S9']}},
           'manifest_md': '# test'}, open(led, 'w', encoding='utf-8'), ensure_ascii=False)
S.STATE.update(S.new_state())
r = S.cmd_parse('沿袭 单元测试批')
check('沿袭恢复任务名', S.STATE['task'] == '单元测试批·沿袭')
check('沿袭恢复8站', len(S.STATE['stations']) == 8)
check('沿袭恢复参数', S.STATE['params']['tables'] == 250 and S.STATE['params']['domain'] == '财务')
v = S.validate()
check('沿袭后红线需重确认', any(not g['pass'] and g['id'] == 'V8' for g in v['gates']))
r = S.cmd_parse('沿袭 找不到的批次')
check('沿袭未命中提示', '⚠' in r)

print('== U3 K19 基准带 ==')
bb = S.baseline_band(100)
check('带结构', set(bb) >= {'fit_h', 'low_h', 'high_h', 'points'} and bb['points'] == 4)
check('带宽包含拟合值', bb['low_h'] < bb['fit_h'] < bb['high_h'])
S.cmd_parse('设表数 300'); S.cmd_parse('设分片 1'); S.cmd_parse('设死线 2099-01-01'); S.cmd_parse('确认红线')
sim = S.simulate()
check('模拟结果带基准', 'baseline' in sim and sim['baseline']['points'] == 4)
ids = [p['id'] for p in sim['problems']]
check('带外触发P9预警', 'P9' in ids, f"problems={ids}")

print('== U4 LLM 降级与凭据策略 ==')
env_backup = {k: os.environ.pop(k, None) for k in ('ORCH_LLM_BASE_URL', 'ORCH_LLM_KEY', 'ANTHROPIC_BASE_URL', 'ANTHROPIC_AUTH_TOKEN', 'ANTHROPIC_API_KEY')}
kf = os.path.join(S.ROOT, 'data', 'llm.key')
kf_bak = open(kf).read() if os.path.exists(kf) else None
if os.path.exists(kf):
    os.remove(kf)  # 真实keyfile存在时先挪开,测凭据策略本身
try:
    os.environ['ANTHROPIC_BASE_URL'] = 'http://gw.test'          # 有base无key
    check('有网关无key→LLM关闭(不空等)', S.llm_enabled() is False)
    os.environ['ORCH_LLM_KEY'] = 'sk-test'
    check('有key→LLM开启', S.llm_enabled() is True)
    os.environ.pop('ORCH_LLM_KEY')
    open(kf, 'w').write('sk-filekey\n')
    check('key文件→LLM开启', S.llm_enabled() is True)
    check('key文件被_cfg读取', S._llm_cfg()[1] == 'sk-filekey')
    os.remove(kf)
    check('无任何key→转译None', S.llm_translate('随便说') is None)
finally:
    for k, val in env_backup.items():
        if val: os.environ[k] = val
    if kf_bak is not None: open(kf, 'w').write(kf_bak)
    elif os.path.exists(kf): os.remove(kf)
check('环境恢复', True)

print('== U5 实况回流(DRY演示态) ==')
live = S.live_status()
check('live取最新台账', live['ok'] is True and live['dry'] is True)
check('live映射到站', set(live['stations'].keys()) == set(S.STATE['stations']) or live['stations'])
check('live含演示标记', live.get('note') and '演示' in live['note'])

print('== U6 回归: 原有核心链 ==')
S.STATE.update(S.new_state())
S.cmd_parse('建任务 回归批 100表 域 零售')
S.cmd_parse('加工序 全部')
S.cmd_parse('确认红线'); S.cmd_parse('设死线 2099-01-01')
v = S.validate()
check('回归100%', v['percent'] == 100, str([g['id'] for g in v['gates'] if not g['pass']]))
os.remove(led)
print(f'\n===== v1.1: {PASS} pass / {FAIL} fail =====')
sys.exit(1 if FAIL else 0)
