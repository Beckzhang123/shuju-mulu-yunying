#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 S2_QC修复delta面.csv：变更类型由**实测变更列自动推导**，不手写摘要。

（QC R2 次要9：上一轮「仅依据重写」实际还改了判据层/BI/场景，摘要与实测偏差。
本脚本按变更列集合自动归类，禁止人工填「类型」。）

用法：python3 S2_delta生成.py [基线commit]
      基线默认 d72e067（上一轮交付），输出对比「当前工作区产物」。
"""
import csv
import os
import subprocess
import sys

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261110_第2.6批_跨域挂载')
PROD = os.path.join(TASK, '产物/S2_表画像.csv')
OUT = os.path.join(TASK, '审计/S2_QC修复delta面.csv')
BASE = sys.argv[1] if len(sys.argv) > 1 else 'd72e067'

# 列 → 变更类型权重（终裁最重，其次定性派生列，再次依据/表述列）
FINAL_COLS = {'终裁处置', '是否非业务表', '所属BI业务项', '判据层', '排除理由'}
TEXT_COLS = {'一句话业务场景', '表的作用', '所属系统的功能模块', '表中文名称'}
PROOF_COLS = {'仲裁依据', '存档终裁处置(存档口径)'}


def load_from_commit(rev):
    raw = subprocess.run(['git', '-C', ROOT, 'show', f'{rev}:{os.path.relpath(PROD, ROOT)}'],
                         capture_output=True)
    if raw.returncode != 0:
        raise SystemExit(f'无法从 {rev} 取基线产物：{raw.stderr.decode()[:200]}')
    import io
    return {(r['数据库名'], r['表英文名称']): r
            for r in csv.DictReader(io.StringIO(raw.stdout.decode('utf-8-sig')))}


def main():
    old = load_from_commit(BASE)
    with open(PROD, encoding='utf-8-sig') as fh:
        new = {(r['数据库名'], r['表英文名称']): r for r in csv.DictReader(fh)}
    if set(old) != set(new):
        raise SystemExit(f'表集合不一致 old={len(old)} new={len(new)}')

    cols = list(next(iter(new.values())).keys())
    rows = []
    for k in sorted(new):
        changed = [c for c in cols if old[k][c] != new[k][c]]
        if not changed:
            continue
        cs = set(changed)
        # 类型由实测变更列自动推导（多类型并存时按最强类型标注，并在「变更列」列保留全貌）
        if old[k]['终裁处置'] != new[k]['终裁处置']:
            typ = '终裁改判'
        elif cs & FINAL_COLS:
            typ = '定性列变更（终裁未变）'
        elif cs & TEXT_COLS:
            typ = '表述改写'
        elif cs & PROOF_COLS:
            typ = '依据/证据重写'
        else:
            typ = '其他'
        rows.append({
            '数据库名': k[0], '表英文名称': k[1], '变更类型': typ,
            '旧终裁': old[k]['终裁处置'], '新终裁': new[k]['终裁处置'],
            '终裁是否变化': '是' if old[k]['终裁处置'] != new[k]['终裁处置'] else '否',
            '变更列数': len(changed), '变更列': '/'.join(changed),
        })

    import collections
    typ = collections.Counter(r['变更类型'] for r in rows)
    fin = sum(1 for r in rows if r['终裁是否变化'] == '是')
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['数据库名', '表英文名称', '变更类型', '旧终裁', '新终裁',
                                           '终裁是否变化', '变更列数', '变更列'])
        w.writeheader()
        w.writerows(rows)

    print(f'[out] {OUT}')
    print(f'  基线 {BASE} → 当前：变更 {len(rows)} 行 / 未变 {len(new) - len(rows)} 行')
    print(f'  终裁变化 {fin} 行；类型分布 {dict(typ)}')
    for r in rows:
        if r['终裁是否变化'] == '是':
            print(f"    {r['数据库名']}.{r['表英文名称']:44s} {r['旧终裁']:8s} → {r['新终裁']}")


if __name__ == '__main__':
    main()
