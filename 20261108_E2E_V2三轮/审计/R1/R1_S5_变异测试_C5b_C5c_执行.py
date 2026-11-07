#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C5b/C5c 断言可失败性变异测试（QC @5be8dfd 次要2/3 补证）
方法：在临时副本上注入三组变异，跑 C5b/C5c 判定逻辑，期望全部返 FAIL；复原后 PASS。
不修改任何入库产物。
"""
import csv, io, os, shutil, tempfile
from pathlib import Path

REPO = Path('/home/knodo/catalog-workspace')
OUT = REPO / '20261108_E2E_V2三轮/产物/R1'
SRC = OUT / 'S5_期望对比报告_V1对照_财务管理.csv'
FOUR = {'匹配通道', '结论L3对象', '结论对象归属', 'T5语义门'}


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def judge(rows):
    """复刻 C5b/C5c 判定逻辑，返回 (C5b, C5c)。"""
    units = [r for r in rows if r['序号'] != '合计']
    dimset = {}
    for r in units:
        dimset[r['维度']] = dimset.get(r['维度'], 0) + 1
    c5b = FOUR <= set(dimset) and dimset.get('T5语义门') == 50
    uniq = {d: len({r['簇键'] for r in units if r['维度'] == d}) for d in FOUR}
    c5c = all(v == 50 for v in uniq.values()) and set(uniq) == FOUR
    return c5b, c5c, dimset


def write(rows, path):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    base = load(SRC)
    tmpd = tempfile.mkdtemp()
    results = []
    try:
        # M0 基线
        c5b, c5c, dimset = judge(base)
        results.append(['M0 基线（未变异）', '—', 'PASS', 'PASS',
                        '—', 'C5b/C5c 均应 PASS'])
        assert c5b and c5c, f'基线应为 PASS，实测 {c5b}/{c5c}'

        # M1 删除 T5 全部 50 行（维数不足）
        m1 = [r for r in base if r['维度'] != 'T5语义门']
        p1 = os.path.join(tmpd, 'm1.csv'); write(m1, p1)
        b1, c1, d1 = judge(load(p1))
        results.append(['M1 删 T5 语义门全 50 行', '缺第 4 维', 'FAIL' if not b1 else 'PASS',
                        'FAIL' if not c1 else 'PASS', str(d1), 'C5b 应 FAIL（少一维）'])

        # M2 维名改名 T5语义门 → T5语义门X（同形异名）
        m2 = [dict(r, 维度='T5语义门X') if r['维度'] == 'T5语义门' else r for r in base]
        p2 = os.path.join(tmpd, 'm2.csv'); write(m2, p2)
        b2, c2, d2 = judge(load(p2))
        results.append(['M2 维名改 T5语义门→T5语义门X', '同形异名', 'FAIL' if not b2 else 'PASS',
                        'FAIL' if not c2 else 'PASS', str(sorted(d2)), 'C5b 应 FAIL（维集合不含标准名）'])

        # M3 T5 截半至 30 行（行数不足）
        t5 = [r for r in base if r['维度'] == 'T5语义门'][:30]
        m3 = [r for r in base if r['维度'] != 'T5语义门'] + t5
        p3 = os.path.join(tmpd, 'm3.csv'); write(m3, p3)
        b3, c3, d3 = judge(load(p3))
        results.append(['M3 T5 截半至 30 行', '行数不足', 'FAIL' if not b3 else 'PASS',
                        'FAIL' if not c3 else 'PASS', str(d3), 'C5b 应 FAIL（T5 单元≠50）'])

        # M4 行数够但只覆盖 25 簇（QC 次要3 的靶心：旧断言会漏）
        t5_all = [r for r in base if r['维度'] == 'T5语义门']
        clusters = []
        for r in t5_all:
            if r['簇键'] not in clusters:
                clusters.append(r['簇键'])
        keep = set(clusters[:25])
        t5_half = [r for r in t5_all if r['簇键'] in keep]
        # 补齐到 50 行：从已保留簇里复制（簇键重复但行数够）
        while len(t5_half) < 50:
            t5_half.append(dict(t5_half[len(t5_half) % len(t5_half)],
                                序号=str(900 + len(t5_half))))
        m4 = [r for r in base if r['维度'] != 'T5语义门'] + t5_half
        p4 = os.path.join(tmpd, 'm4.csv'); write(m4, p4)
        b4, c4, d4 = judge(load(p4))
        results.append(['M4 T5 保持 50 行但仅覆盖 25 簇', '行数够·簇不足',
                        'PASS（行数断言看不出）' if b4 else 'FAIL',
                        'FAIL' if not c4 else 'PASS', f'T5去重簇={len(keep)}',
                        'C5b 应仍 PASS（旧断言盲区）；C5c 应 FAIL（新增断言捕获）'])
    finally:
        shutil.rmtree(tmpd, ignore_errors=True)

    outp = OUT.parent.parent / '审计/R1/R1_S5_变异测试_C5b_C5c.csv'
    with open(outp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['变异编号', '变异内容', 'C5b 结果', 'C5c 结果', '关键实测', '期望'])
        w.writerows(results)
    for r in results:
        print(' | '.join(r[:4]), '¦', r[5])


if __name__ == '__main__':
    main()
