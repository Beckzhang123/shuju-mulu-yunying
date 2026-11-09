# -*- coding: utf-8 -*-
"""
2.3批 S2 合流·终裁列语义映射表（MUL-159 附产）

背景（E1，architect ARCH-20261109-03 / ADJ-33 取列纪律）：
  三片同名/近名处置列语义不同——
    片1: `处置类(R-A21)` = 终裁列（无 `分类器R-A21` 之外的终裁列）
    片2: `处置类(R-A21)` = 存档/分类器口径列；终裁列 = `终裁处置`
    片3: `处置类(R-A21)` == `终裁处置`（A6b 自洽）
  合流件为「结构归一、判定值原样搬运」，故 `终裁处置` 列在片1 139 行按派发单
  「缺值留空·禁编造」留空。为免 S3 按列名统一读而误取片2 存档口径列（E1 实测
  差 5 表），本表提供 (库,表) → 终裁值 的机械解析出口。

本件不新增判定、不改判定值——只做「终裁值出自哪一列」的登记。
"""
import csv, os, collections

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
OUT = os.path.join(AUD, 'S2_合流_终裁映射.csv')

SLICES = [
    ('片1', 'S2_表画像_片1.csv', '处置类(R-A21)'),
    ('片2', 'S2_表画像_片2.csv', '终裁处置'),
    ('片3', 'S2_表画像_片3.csv', '终裁处置'),
]


def main():
    rows = []
    for label, fn, term in SLICES:
        with open(os.path.join(PROD, fn), encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f):
                rows.append({
                    '数据库名': r['数据库名'],
                    '表英文名称': r['表英文名称'],
                    '源片': label,
                    '终裁值列': term,
                    '终裁值': r[term],
                    '该片处置类(R-A21)': r['处置类(R-A21)'],
                    '两列是否同值': '是' if r['处置类(R-A21)'] == r[term] else '否',
                    '合流件终裁处置列取值': r[term] if '终裁处置' in r else '（片1无此列·留空）',
                })
    rows.sort(key=lambda x: (x['源片'], x['数据库名'], x['表英文名称']))
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL,
                           lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'[WRITE] {OUT} {len(rows)} 行')
    print('[终裁分布]', dict(collections.Counter(r['终裁值'] for r in rows)))
    diff = [r for r in rows if r['两列是否同值'] == '否']
    print(f'[两列不同值] {len(diff)} 行（全部在片2/片3，属终裁层覆盖）')
    for lab in ('片1', '片2', '片3'):
        sub = [r for r in rows if r['源片'] == lab]
        print(f'  {lab}: {len(sub)} 行 / 终裁列={sub[0]["终裁值列"]} / 分布={dict(collections.Counter(r["终裁值"] for r in sub))}')


if __name__ == '__main__':
    main()
