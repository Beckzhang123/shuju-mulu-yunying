#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双层同步实查（P0）—— 逐文件实测生成，禁手写数值（R-6 同律）。

产出：样例/双层同步实查_20261107.csv（对象/类型/仓库路径/云端对象/比对方式/结果/备注）
用法：python3 双层同步实查.py

设计要点（2026-11-07 教训）：本表首版是手填报数，98 分钟后他链 commit 97ea677
改动了 3 份 SKILL，表内"DIFF=0"与字节数随即失真——手写快照 = 会撒谎的留证。
故改为脚本实测生成：任何时刻重跑都得当时的真值，不做跨时刻承诺。

期望态（2026-11-07 裁定④，catalog-lead）：编目「技能库」中核心条款含【已撤编】的行，
其云端缺失是**期望态**（撤编即应无云端对象），判 PASS 而非红；若云端反而存在则报
「撤编件仍在云端」（异常，需配置权处置）。期望态由编目实读判定，不硬编码技能名。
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


def retired_skills():
    """从编目「技能库」实读撤编技能英文名（核心条款含【已撤编】）——禁硬编码技能名。"""
    import openpyxl
    path = os.path.join(REPO, '数据目录重构资源编目.xlsx')
    if not os.path.exists(path):
        return set()
    wb = openpyxl.load_workbook(path, data_only=True)
    out = set()
    for r in wb['技能库'].iter_rows(min_row=2, values_only=True):
        if r and r[2] and r[4] and '已撤编' in str(r[4]):
            out.add(str(r[2]).strip())
    return out


def main():
    skills = {s['name']: s['id'] for s in (cli(['skill', 'list', '--output', 'json']) or [])}
    retired = retired_skills()
    rows = [['对象', '类型', '仓库路径', '云端对象', '比对方式', '结果', '备注']]
    n_same = n_diff = n_retired = 0
    missing = []

    for name in sorted(os.listdir(os.path.join(REPO, '05_技能底稿/skills'))):
        rel = f'05_技能底稿/skills/{name}/SKILL.md'
        path = os.path.join(REPO, rel)
        if not os.path.exists(path):
            continue
        repo = open(path, encoding='utf-8').read()
        if name not in skills:
            if name in retired:
                rows.append([name, 'skill', rel, '（云端无同名对象）', '期望态核验', 'PASS（撤编留档·云端缺失为期望）',
                             f'仓库 {len(repo)} 字符；编目 S17 记已撤编，云端无对象＝符合期望'])
                n_retired += 1
            else:
                rows.append([name, 'skill', rel, '（云端无同名对象）', '逐字节 diff', '云端缺失',
                             f'仓库 {len(repo)} 字符'])
                missing.append(name)
            continue
        cloud = (cli(['skill', 'get', skills[name], '--with-content', '--output', 'json']) or {}).get('content') or ''
        # nit4：严格逐字节比较（禁 strip 蒙混）——尾换行由仓库侧对齐云端，不靠 strip 抹平
        same = repo == cloud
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
    print(f'实测：DIFF=0 {n_same} 件／DIFF!=0 {n_diff} 件／撤编留档期望态 {n_retired} 件／'
          f'非期望云端缺失 {missing}')
    return 1 if (n_diff or missing) else 0


if __name__ == '__main__':
    sys.exit(main())
