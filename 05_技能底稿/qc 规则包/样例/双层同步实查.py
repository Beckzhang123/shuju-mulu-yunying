#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双层同步实查（P0）—— 逐文件实测生成，禁手写数值（R-6 同律）。

产出：样例/双层同步实查_20261107.csv（对象/类型/仓库路径/云端对象/比对方式/结果/备注）
用法：python3 双层同步实查.py

设计要点（2026-11-07 教训）：本表首版是手填报数，98 分钟后他链 commit 97ea677
改动了 3 份 SKILL，表内"DIFF=0"与字节数随即失真——手写快照 = 会撒谎的留证。
故改为脚本实测生成：任何时刻重跑都得当时的真值，不做跨时刻承诺。
"""
import csv
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))  # 仓库根
OUT = os.path.join(HERE, '双层同步实查_20261107.csv')
QC = '66d99b2a-3afd-4f66-bea8-f881a433f30d'
CL = 'a26a1fa5-1b4b-4d41-b1ed-264e5ff9ff8f'


def cli(args):
    p = subprocess.run(['multica', *args], capture_output=True, text=True)
    try:
        return json.loads(p.stdout)
    except Exception:
        return None


def main():
    skills = {s['name']: s['id'] for s in (cli(['skill', 'list', '--output', 'json']) or [])}
    rows = [['对象', '类型', '仓库路径', '云端对象', '比对方式', '结果', '备注']]
    n_same = n_diff = 0
    missing = []

    for name in sorted(os.listdir(os.path.join(REPO, '05_技能底稿/skills'))):
        rel = f'05_技能底稿/skills/{name}/SKILL.md'
        path = os.path.join(REPO, rel)
        if not os.path.exists(path):
            continue
        repo = open(path, encoding='utf-8').read()
        if name not in skills:
            rows.append([name, 'skill', rel, '（云端无同名对象）', '逐字节 diff', '云端缺失',
                         f'仓库 {len(repo)} 字符'])
            missing.append(name)
            continue
        cloud = (cli(['skill', 'get', skills[name], '--with-content', '--output', 'json']) or {}).get('content') or ''
        same = repo.strip() == cloud.strip()
        n_same += same
        n_diff += (not same)
        rows.append([name, 'skill', rel, f'multica skill get {skills[name][:8]}…', '逐字节 diff',
                     'DIFF=0' if same else 'DIFF!=0',
                     f'仓库 {len(repo)} 字符／云端 {len(cloud)} 字符'])

    for name, aid in (('qc-auditor', QC), ('catalog-lead', CL)):
        rel = f'05_技能底稿/agents/{name}.md'
        repo = open(os.path.join(REPO, rel), encoding='utf-8').read()
        ins = (cli(['agent', 'get', aid, '--output', 'json']) or {}).get('instructions') or ''
        same = repo == ins
        n_same += same
        n_diff += (not same)
        rows.append([name, 'agent', rel, f'multica agent get {aid[:8]}… (instructions)', '逐字节 diff',
                     'DIFF=0' if same else 'DIFF!=0',
                     f'仓库 {len(repo)} 字符／云端 {len(ins)} 字符'])

    out_dir = os.path.join(REPO, '05_技能底稿/qc 规则包')
    n_pack = len([f for f in os.listdir(out_dir) if f.endswith('.md')])
    rows.append([f'qc 规则包（{n_pack} 件）', '新增文档', '05_技能底稿/qc 规则包/*.md', '（云端无同名对象）',
                 '不适用 diff', '新增', '本包为新增文件；云端可读方案见交付评论待决项'])

    with open(OUT, 'w', newline='', encoding='utf-8-sig') as fh:
        csv.writer(fh).writerows(rows)

    print(f'写入 {OUT}')
    print(f'实测：DIFF=0 {n_same} 件／DIFF!=0 {n_diff} 件／云端缺失 {missing}')
    return 1 if (n_diff or missing) else 0


if __name__ == '__main__':
    sys.exit(main())
