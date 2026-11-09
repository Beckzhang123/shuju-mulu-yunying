#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S1 机械面全量检查·第2.3批（MUL-151 必改F6）·可复现执行脚本
先例: 20261109_第2.2批_跨域挂载/审计/S1_机械面报告.csv（列结构 sheet,检查项,总数,通过,失败,结论）
口径: 照 03_审计/机械面全量检查.py DEFAULT_SPEC 语义对 CSV 产物适配——
  C1必填=requirement候选首列(表名)非空; C2重复键=数据库名+表名+字段英文名(字段级)/数据库名+表名(表级);
  C3名称纯度(表中文名)=禁符 [@、] 零命中(R-N5 其余非纯名走脏面清单并列,见 S1_脏面清单.csv);
  C5示例行=表名匹配 ^示例|^demo|^test 零命中。
幂等: 纯读产物重算,无时间戳,连跑两次报告 md5 零变更。
"""
import csv, re, sys, os
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FORBIDDEN = [r"@", r"、"]          # 03_审计/机械面全量检查.py DEFAULT_SPEC forbidden_name_pat
SAMPLE = [r"^示例", r"^demo", r"^test"]  # DEFAULT_SPEC sample_row_pat

def check(path, sheet, fld_key):
    rows = list(csv.reader(open(path, encoding='utf-8-sig')))
    hdr = [h.strip() for h in rows[0]]
    body = [r for r in rows[1:] if any(c.strip() for c in r)]
    idx = {h: i for i, h in enumerate(hdr)}
    res = []
    # C1 必填（表名）
    c = idx['表名']
    empty = sum(1 for r in body if len(r) > c and r[c].strip() == '')
    res.append([sheet, 'C1必填', len(body), len(body) - empty, empty, 'PASS' if empty == 0 else 'FAIL'])
    # C2 重复键
    cols = ['数据库名', '表名'] + (['字段英文名'] if fld_key else [])
    vals = ['|'.join(r[idx[x]].strip() for x in cols) for r in body]
    dup = sum(v - 1 for v in Counter(vals).values() if v > 1)
    res.append([sheet, 'C2重复键(' + '+'.join(cols) + ')', len(vals), len(vals) - dup, dup,
                'PASS' if dup == 0 else 'FAIL'])
    # C3 名称纯度（表中文名, 禁符 @、; 违例行结论附样本,照正典工具格式; 原值保真行如实记FAIL不凑绿）
    j = idx['表中文名']
    bad = 0; samples = []
    for r in body:
        if len(r) > j and r[j].strip() and any(re.search(p, r[j]) for p in FORBIDDEN):
            bad += 1
            if len(samples) < 3: samples.append(r[j][:40])
    res.append([sheet, 'C3名称纯度(表中文名)', len(body), len(body) - bad, bad,
                f'{"PASS" if bad == 0 else "FAIL"} {samples if samples else ""}'.strip()])
    # C5 示例行
    bad = sum(1 for r in body if len(r) > c and r[c].strip() and
              any(re.search(p, r[c].strip(), re.I) for p in SAMPLE))
    res.append([sheet, 'C5示例行', len(body), len(body) - bad, bad, 'PASS' if bad == 0 else 'FAIL'])
    return res, len(body)

results = []
n1, t1 = check(os.path.join(BASE, '产物', 'S1_注释补全.csv'), f'S1字段级3666行', True)
n2, t2 = check(os.path.join(BASE, '产物', 'S1_表级中文名_292行.csv'), 'S1表级292行', False)
results += n1 + n2
ok = all(r[5] == 'PASS' for r in results)
results.append(['TOTAL', '汇总', t1 + t2, '', '', 'PASS' if ok else 'FAIL'])
out = os.path.join(BASE, '审计', 'S1_机械面报告.csv')
with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(['sheet', '检查项', '总数', '通过', '失败', '结论'])
    w.writerows(results)
fails = [r for r in results if r[5] == 'FAIL']
print(f'机械面报告: {len(results) - 1} 项 FAIL={len(fails)} 总行={t1 + t2} -> {out}')
sys.exit(0 if ok else 1)
