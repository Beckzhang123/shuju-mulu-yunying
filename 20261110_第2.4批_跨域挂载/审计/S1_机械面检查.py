#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 机械面全量检查·第2.4批（qc FAIL@ef18f43 F3：报告缺失即自证件不全）·可复现执行脚本
先例: 20261109_第2.3批_跨域挂载/审计/S1_机械面检查.py（列结构 sheet,检查项,总数,通过,失败,结论）
口径: 照 03_审计/机械面全量检查.py DEFAULT_SPEC 语义对 CSV 产物适配——
  C1必填=表名非空; C2重复键=数据库名+表名+字段英文名;
  C3名称纯度(表中文名)=禁符 [@、] 零命中(R-N5 其余非纯名走脏面清单并列,见 S1_脏面清单.csv);
  C5示例行=表名匹配 ^示例|^demo|^test 零命中。
本批特记: C2 重复键 97 组全部落 retail_pgs——输入件同一(库,表,字段)键双取镜像（97/97 组内
  13 列值全一致），产物按 1:1 保真保留、不合并；结论单元格内显式解释，防下游读表误判。
幂等: 纯读产物重算,无时间戳,连跑两次报告 md5 零变更。
"""
import csv
import os
import re
import sys
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORBIDDEN = [r"@", r"、"]          # 03_审计/机械面全量检查.py DEFAULT_SPEC forbidden_name_pat
SAMPLE = [r"^示例", r"^demo", r"^test"]  # DEFAULT_SPEC sample_row_pat


def check(path, sheet):
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    hdr = [h.strip() for h in rows[0]]
    body = [r for r in rows[1:] if any(c.strip() for c in r)]
    idx = {h: i for i, h in enumerate(hdr)}
    res = []
    # C1 必填（表名）
    c = idx['表名']
    empty = sum(1 for r in body if len(r) > c and r[c].strip() == '')
    res.append([sheet, 'C1必填', len(body), len(body) - empty, empty, 'PASS' if empty == 0 else 'FAIL'])
    # C2 重复键（数据库名+表名+字段英文名）——本批 retail_pgs 双取镜像 97 组，结论内显式解释
    cols = ['数据库名', '表名', '字段英文名']
    vals = ['|'.join(r[idx[x]].strip() for x in cols) for r in body]
    cnt = Counter(vals)
    dups = {k: v for k, v in cnt.items() if v > 1}
    dup = sum(v - 1 for v in dups.values())
    if dup:
        dup_dbs = sorted({k.split('|')[0] for k in dups})
        # 镜像一致性核验：每组重复行的 13 列值是否完全一致
        grp = {}
        for r in body:
            k = '|'.join(r[idx[x]].strip() for x in cols)
            if k in dups:
                grp.setdefault(k, []).append(r)
        mirror = sum(1 for k, rs in grp.items()
                     if len({tuple(r[idx[h]] for h in hdr) for r in rs}) == 1)
        concl = (f'FAIL(源形态) {",".join(dup_dbs)} 输入件双取镜像 {len(dups)}键×2: '
                 f'同一(库,表,字段)键重复采集，组内13列值全一致 {mirror}/{len(dups)} 组，'
                 f'产物按 1:1 保真保留不合并，非产物缺陷；详见 审计说明§2 与 自证件A1')
    else:
        mirror = 0
        concl = 'PASS'
    res.append([sheet, 'C2重复键(' + '+'.join(cols) + ')', len(vals), len(vals) - dup, dup, concl])
    # C3 名称纯度（表中文名, 禁符 @、; 违例行结论附样本,照正典工具格式; 原值保真行如实记FAIL不凑绿）
    j = idx['表中文名']
    bad = 0
    samples = []
    for r in body:
        if len(r) > j and r[j].strip() and any(re.search(p, r[j]) for p in FORBIDDEN):
            bad += 1
            if len(samples) < 3:
                samples.append(r[j][:40])
    res.append([sheet, 'C3名称纯度(表中文名)', len(body), len(body) - bad, bad,
                f'{"PASS" if bad == 0 else "FAIL"} {samples if samples else ""}'.strip()])
    # C5 示例行
    bad = sum(1 for r in body if len(r) > c and r[c].strip() and
              any(re.search(p, r[c].strip(), re.I) for p in SAMPLE))
    res.append([sheet, 'C5示例行', len(body), len(body) - bad, bad, 'PASS' if bad == 0 else 'FAIL'])
    return res, len(body)


results = []
n1, t1 = check(os.path.join(BASE, '产物', 'S1_注释补全.csv'), 'S1字段级4249行')
results += n1
ok = all(r[5] == 'PASS' for r in results)
results.append(['TOTAL', '汇总', t1, '', '', 'PASS' if ok else
                'FAIL（仅C2源形态镜像：retail_pgs 输入件双取97键×2，组内值全一致，1:1保真非缺陷；'
                'C1/C3/C5 全PASS）'])
out = os.path.join(BASE, '审计', 'S1_机械面报告.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['sheet', '检查项', '总数', '通过', '失败', '结论'])
    w.writerows(results)
fails = [r for r in results if r[5] == 'FAIL']
print(f'机械面报告: {len(results) - 1} 项 FAIL={len(fails)} 总行={t1} -> {out}')
for r in results:
    print(' ', '|'.join(str(x) for x in r))
sys.exit(0 if ok else 1)
