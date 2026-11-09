#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""队长模型红线断言（MUL-38 评论 01a1bfc9·南山令 2026-11-09 第四笔）。

约束：catalog-lead 在死线冲刺窗内（至 2026-11-10 06:00 +0800）及一切夜间轮询/巡检/
里程碑播报类 run，锁定 deepseek-v4.1-flash-1017，禁 glm-5.3（完整版）——成本红线。
窗口外只报不判（退出码 0），窗口内漂移退出码 1 并打印回切命令。可复跑。
"""
import json, subprocess, sys, datetime

LEAD = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'
LOCKED = 'deepseek-v4.1-flash-1017'
WINDOW_END = datetime.datetime.fromisoformat('2026-11-10T06:00:00+08:00')

def cli(*a):
    p = subprocess.run(['multica', *a], capture_output=True, text=True)
    try: return json.loads(p.stdout)
    except Exception: return None

d = cli('agent', 'get', LEAD, '--output', 'json') or {}
model = d.get('model', '')
now = datetime.datetime.now(datetime.timezone.utc)
in_window = now < WINDOW_END.astimezone(datetime.timezone.utc)

ok = (model == LOCKED)
tag = '窗内' if in_window else '窗外(只报)'
print(f"队长模型红线 [{tag}]：实测={model} 期望={LOCKED} → {'PASS' if ok else 'FAIL'}")
if not ok:
    print(f"  回切命令：multica agent update {LEAD} --model {LOCKED}")
sys.exit(0 if (ok or not in_window) else 1)
