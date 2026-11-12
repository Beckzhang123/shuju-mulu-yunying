#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""test_core.py — 核心逻辑单测（不依赖HTTP）：python3 tests/test_core.py"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import importlib
import server
importlib.reload(server)

PASS = FAIL = 0
def check(name, cond, extra=''):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f'  ✅ {name}')
    else:
        FAIL += 1
        print(f'  ❌ {name} {extra}')

S = server

print('== T1 注册表 ==')
r = S.REG
check('15席', len(r['seats']) == 15)
check('9模型', len(r['models']) == 9)
check('18技能', len(r['skills']) == 18)
check('12知识', len(r['knowledge']) == 12)
check('6规则族158条', len(r['ruleFamilies']) == 6 and sum(x['count'] for x in r['ruleFamilies']) == 158)
check('23断言', len(r['assertions']) == 23)
check('13工序S0-S12', len(r['workflows']) == 13 and [w['id'] for w in r['workflows']] == [f'S{i}' for i in range(13)])
check('8验证门', len(r['gates']) == 8)
check('5红线', len(r['redlines']) == 5)

print('== T2 指令解析 ==')
S.STATE.update(S.new_state())
out = S.cmd_parse('建任务 第3.0批 300表 域 跨域')
check('建任务', S.STATE['task'] == '第3.0批')
check('表数解析', S.STATE['params']['tables'] == 300)
check('域解析', S.STATE['params']['domain'] == '跨域')
out = S.cmd_parse('加工序 S0 S1 S7 S9')
check('加工序', S.STATE['stations'] == ['S0', 'S1', 'S7', 'S9'], str(S.STATE['stations']))
check('默认席位带入', S.STATE['bind']['S7']['seats'] == ['mount-matcher'])
out = S.cmd_parse('减工序 S0')
check('减工序', 'S0' not in S.STATE['stations'])
out = S.cmd_parse('设分片 3')
check('设分片', S.STATE['params']['shards'] == 3)
out = S.cmd_parse('设死线 2099-01-01')
check('设死线', S.STATE['params']['deadline'] == '2099-01-01')
out = S.cmd_parse('绑知识 S1=K05@776条,K06@20261103')
kn = S.STATE['bind']['S1']['knowledge']
check('绑知识带版本', kn[0]['id'] == 'K05' and kn[0]['version'] == '776条' and kn[1]['id'] == 'K06')
out = S.cmd_parse('换席位 S9=qc-auditor,qc-2')
check('换席位', S.STATE['bind']['S9']['seats'] == ['qc-auditor', 'qc-2'])
out = S.cmd_parse('不存在的指令xyz')
check('未识别指令有提示', '未识别' in out)
out = S.cmd_parse('帮助')
check('帮助列出指令', '建任务' in out and '发布' in out)

print('== T3 验证门 ==')
S.STATE.update(S.new_state())
v = S.validate()
check('空状态6/8=75%', v['percent'] == 75, str(v['percent']))
S.cmd_parse('建任务 快乐路径 100表 域 零售')
S.cmd_parse('加工序 全部')
v = S.validate()
check('默认编排只差红线', all(g['pass'] for g in v['gates'] if g['id'] != 'V8'))
S.cmd_parse('确认红线')
v = S.validate()
check('快乐路径100%', v['percent'] == 100, json.dumps([g['id'] for g in v['gates'] if not g['pass']], ensure_ascii=False))
# 负路径: S6同源
S.cmd_parse('换席位 S6=qc-auditor,Mika')  # 双双 Qwen3.5-122B → 同源
v = S.validate()
g5 = [g for g in v['gates'] if g['id'] == 'V5'][0]
check('S6同源被V5拦截', not g5['pass'] and 'R-U30' in g5['detail'])
# 负路径: S9质检席兼生产席
S.cmd_parse('换席位 S6=object-matcher,logic-modeler')
S.cmd_parse('换席位 S9=object-matcher,qc-auditor')
v = S.validate()
g5 = [g for g in v['gates'] if g['id'] == 'V5'][0]
check('S9兼产被V5拦截', not g5['pass'] and 'R-U45' in g5['detail'])
S.cmd_parse('换席位 S9=qc-auditor,qc-2')
# 负路径: 300表分片1
S.cmd_parse('设表数 300')
S.cmd_parse('设分片 1')
v = S.validate()
g7 = [g for g in v['gates'] if g['id'] == 'V7'][0]
check('300表未分片被V7拦截', not g7['pass'])
S.cmd_parse('设分片 3')
# 负路径: 死线不足
S.cmd_parse('设死线 2026-11-12')
v = S.validate()
g6 = [g for g in v['gates'] if g['id'] == 'V6'][0]
check('死线不足被V6拦截', not g6['pass'])
S.cmd_parse('设死线 2099-01-01')
v = S.validate()
check('修复后重回100%', v['percent'] == 100)

print('== T4 沙盘 ==')
S.cmd_parse('设表数 300'); S.cmd_parse('设分片 1')
S.cmd_parse('换席位 S6=qc-auditor,Mika')
sim = S.simulate()
ids = [p['id'] for p in sim['problems']]
check('P1未分片预测', 'P1' in ids)
check('P2同源预测', 'P2' in ids)
check('沙盘红线级阻断标记', sim['blocked'] is True)
check('时间线含DONE', sim['events'][-1]['station'] == 'DONE')
check('K19估窗>0', sim['window']['total_h'] > 0)
S.cmd_parse('设分片 3'); S.cmd_parse('换席位 S6=object-matcher,logic-modeler')
sim = S.simulate()
check('修复后无红线问题', not [p for p in sim['problems'] if p['level'] == 'red'])

print('== T5 资源重编排 ==')
S.STATE.update(S.new_state())
S.cmd_parse('建任务 重编排测试 250表 域 财务')
S.cmd_parse('加工序 S0 S6 S7 S8 S9')
S.cmd_parse('换席位 S6=qc-auditor,qc-2')  # 两个都非默认双签且同源(qc-auditor重,qc-2省) → 异源OK不纠
ns, diffs = S.auto_rebind()
d = ' '.join(diffs)
check('域包自动挂载', 'domain-pack' in json.dumps(ns['bind']['S0']['knowledge'], ensure_ascii=False))
check('断言库统一锚定S8', any(k['id'] == 'K18' for k in ns['bind']['S8']['knowledge']))
check('模型档自动配', any('模型档自动配' in x for x in diffs))

print('== T6 派发单 ==')
S.STATE.update(S.new_state())
S.cmd_parse('建任务 派发单测试 100表 域 零售')
S.cmd_parse('加工序 全部')
mf = S.build_manifest()
check('含表头', '| 工序 |' in mf['md'])
check('含K16锚', 'K16@commit' in mf['md'])
check('md5存在', len(mf['md5']) == 12)
check('13站齐全', mf['md'].count('\n| S') >= 13)

print('== T7 发布 ==')
r = S.do_publish(dry=True)
check('未100%拒发布', r['ok'] is False and '禁止发布' in r.get('error', ''))
S.cmd_parse('确认红线')
S.cmd_parse('设死线 2099-01-01')
r = S.do_publish(dry=True)
rec = r['record']
check('DRY发布ok', r['ok'] is True)
check('母任务命令', any(c['tag'] == '母任务' and 'multica issue create' in c['cmd'] for c in rec['cmds']))
check('stage链命令', any("'--stage', '1'" in c['cmd'] or '--stage 1' in c['cmd'].replace(',', '') for c in rec['cmds']))
check('子任务数=13', sum(1 for c in rec['cmds'] if c['tag'].startswith('子任务')) == 13)
check('台账落盘', os.path.exists(os.path.join('ledger', r['ledger'])))
check('重编排差异随发布', isinstance(r['diffs'], list))

print('== T8 进度 ==')
p = S.progress()
check('资源进度100', p['resource'] == 100, str(p))
check('流程进度100', p['flow'] == 100, str(p))

print(f'\n===== 结果: {PASS} pass / {FAIL} fail =====')
sys.exit(1 if FAIL else 0)
