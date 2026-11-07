#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双层同步硬断言（改进3）：diff 仓库 skills/agents 底稿 vs 云端对象；漂移自动修复+报告。可复跑。"""
import json, subprocess, glob, os
REPO='/home/knodo/catalog-workspace'
def run(a):
    p=subprocess.run(['multica',*a],capture_output=True,text=True)
    try: return json.loads(p.stdout)
    except Exception: return None
agents={a['name']:a['id'] for a in (run(['agent','list','--output','json']) or [])}
skills={s['name']:s['id'] for s in (run(['skill','list','--output','json']) or [])}
drift=[]; fixed=[]
# agents
for p in glob.glob(f'{REPO}/05_技能底稿/agents/*.md'):
    name=os.path.basename(p)[:-3]
    if name not in agents: drift.append(('agent',name,'云端缺失（未建）')); continue
    content=open(p,encoding='utf-8').read()
    cloud=(run(['agent','get',agents[name],'--output','json']) or {}).get('instructions','')
    if cloud!=content:
        run(['agent','update',agents[name],'--instructions',content,'--output','json'])
        fixed.append(('agent',name))
# skills（自研，仓库有 SKILL.md 的）
RETIRED='【已撤编'   # 撤编留档：底稿保留为历史存档，云端删除属预期态，不报漂移（MUL-38 2026-11-08 巡检修）
for d in sorted(glob.glob(f'{REPO}/05_技能底稿/skills/*/SKILL.md')):
    name=os.path.basename(os.path.dirname(d))
    content=open(d,encoding='utf-8').read()
    if RETIRED in '\n'.join(content.splitlines()[:3]):   # 撤编标记可落在引用块/前几行
        if name in skills: drift.append(('skill',name,'已撤编留档但云端仍在（应删云端）'))
        continue
    if name not in skills: drift.append(('skill',name,'云端缺失（未建）')); continue
    body=(run(['skill','get',skills[name],'--with-content','--output','json']) or {}).get('content','')
    if body!=content:
        run(['skill','update',skills[name],'--content',content,'--output','json'])
        fixed.append(('skill',name))
print(f'双层同步断言：修复 {len(fixed)} 项，未决漂移 {len(drift)} 项')
for t in fixed: print('  已修复:', t)
for t in drift: print('  ⚠ 未决:', t)
