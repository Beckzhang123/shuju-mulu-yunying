# -*- coding: utf-8 -*-
"""
MUL-191 语义深检抽检记录生成器（脚本实测现写，禁手填）
被审 commit：5b5818d｜质检席：qc-auditor

分层口径（qc 规则包 00_总纲 §4/§4.1）：
  本批属「高 FAIL 史环节」（MUL-177 FAIL／MUL-185 FAIL／MUL-190 FAIL）→ 下限 30%
  实取：定挂面 16 行（100%，判定承重面）＋EXCLUDE 26 行（100%，处置边界面）
       ＋余下按 md5(库.表) 定序补至 88 行 = 30.1%

跑法：python3 03_审计/qc抽检_MUL-191_5b5818d.py
输出：20261109_第2.3批_跨域挂载/审计/抽检记录_MUL-191_5b5818d.csv
"""
import collections
import csv
import hashlib
import os
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF_COMMIT = '5b5818d'
TARGET = 88          # 292 × 30.1%，满足 30% 下限


def git_show(relpath, commit=REF_COMMIT):
    p = subprocess.run(['git', '-c', 'core.quotepath=false', 'show',
                        f'{commit}:20261109_第2.3批_跨域挂载/{relpath}'],
                       capture_output=True, text=True, cwd=REPO)
    return p.stdout.lstrip('﻿')


def rd(relpath, commit=REF_COMMIT):
    return list(csv.DictReader(git_show(relpath, commit).splitlines()))


def main():
    rows = rd('产物/S3_L4归属候选.csv')
    s2 = {(r['数据库名'], r['表英文名称']): r for r in rd('产物/S2_表画像_全量292.csv')}
    s5 = {(r['数据库名'], r['表英文名称']): r for r in rd('产物/S3_转S5终裁清单.csv')}

    mounted = [r for r in rows if r['是否转S5'] == '否' and r['处置类'] != 'EXCLUDE']
    exclude = [r for r in rows if r['处置类'] == 'EXCLUDE']
    must = {id(r) for r in mounted + exclude}
    rest = [r for r in rows if id(r) not in must]
    rest.sort(key=lambda r: hashlib.md5(
        (r['数据库名'] + '.' + r['表英文名称']).encode()).hexdigest())
    need = max(0, TARGET - len(mounted) - len(exclude))
    sample = mounted + exclude + rest[:need]

    out = []
    for r in sample:
        k = (r['数据库名'], r['表英文名称'])
        s, w = s2[k], s5.get(k, {})
        out.append({
            '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
            '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'],
            '处置类': r['处置类'], '是否非业务表': r['是否非业务表'],
            '是否出流程': r['是否出流程'], '是否转S5': r['是否转S5'],
            'L4候选': r['L4候选'], '置信度': r['置信度'], '源片': r['源片'],
            '采纳候选证据类型': r['采纳候选证据类型'],
            'S2_BI': s['所属BI业务项'], 'S2_功能模块': s['所属系统的功能模块'],
            'S2_表作用': s['表的作用'][:80], 'S2_场景句': s['一句话业务场景'][:100],
            'S2_是否非业务表': s['是否非业务表'], 'S2_判据层': s['判据层'],
            'S5落选原因': w.get('落选原因', '')[:90],
            '证据指针': r['证据指针'][:220],
            '机械一致性': ('BI/非业务判定与 S2 一致' if
                       r['所属BI业务项'] == s['所属BI业务项']
                       and r['是否非业务表'] == s['是否非业务表'] else '★与 S2 不一致'),
        })

    dst = os.path.join(REPO, '20261109_第2.3批_跨域挂载/审计',
                       '抽检记录_MUL-191_5b5818d.csv')
    with open(dst, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()),
                           quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(out)

    rate = len(sample) / len(rows)
    print(f'[WRITE] {os.path.relpath(dst, REPO)}  {len(out)} 行')
    print(f'[采样率] {len(sample)}/{len(rows)} = {rate:.1%}（下限 30%，高 FAIL 史档）')
    print(f'  分层：定挂面 {len(mounted)}（100%）＋EXCLUDE {len(exclude)}（100%）'
          f'＋补抽 {len(rest[:need])}')
    print(f'  处置类分布 {dict(collections.Counter(r["处置类"] for r in sample))}')
    print(f'  源片分布 {dict(collections.Counter(r["源片"] for r in sample))}')
    bad = [r for r in out if r['机械一致性'] != 'BI/非业务判定与 S2 一致']
    print(f'  机械不一致 {len(bad)} 行')


if __name__ == '__main__':
    main()
