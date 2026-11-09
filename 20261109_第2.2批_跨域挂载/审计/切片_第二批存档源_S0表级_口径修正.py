#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""切片_第二批存档源_S0表级_口径修正.py —— E5 缺陷修复（2026-11-09，MUL-133 卡点C 终裁配套）

缺陷：原 `输入/参考_第二批切片_S0表级.csv` 的「字段数_二批」取存档**行数**，而第二批 S1 存档把
「原值 + ②同表回填」两行并列存放于同一字段键，导致字段数膨胀 1.64x（2,205 行 / 1,342 唯一键；
44 表有重复键，807 个非空键重复）。军师 ADV-20261109-02 E5 报告，队长复算确认。

修正：S0 表级切片改为四列分口径 + 字段面状态分类：
  本批输入字段行数 / 本批输入唯一字段数 / 存档行数 / 存档唯一字段数
  字段面状态 = 有字段面(41 表) | 仅存档有字段(本批缺采)(31 表)

断言（本脚本内建，跑完须全 PASS）：
  A1 表数 == 72（= 批次范围底稿唯一表数）
  A2 本批输入唯一字段合计 == 758（= E1 真实字段行）
  A3 字段面状态 ∈ {有字段面, 仅存档有字段(本批缺采)}，两桶计数 41/31
  A4 「仅存档有字段」桶的存档唯一字段合计 == 413（= C'' 候选面，军师 E2/E3 交叉验证点）
  A5 有字段面的表：本批输入唯一字段数 > 0；缺采桶：本批输入唯一字段数 == 0
  A6 本批输入唯一字段数合计 + 缺采桶存档唯一字段数 != 混淆（分列，禁合并）

用法：python3 切片_第二批存档源_S0表级_口径修正.py <任务夹路径>
QC 复跑：本脚本幂等（重跑 md5 不变）。
"""
import csv, collections, hashlib, os, sys
import openpyxl

B = sys.argv[1] if len(sys.argv) > 1 else '20261109_第2.2批_跨域挂载'
INP = os.path.join(B, '输入/需要挂载的表20261109_第2.2批.xlsx')
ARC = os.path.join(B, '输入/参考_第二批切片_S1存档.csv')
OUT = os.path.join(B, '输入/参考_第二批切片_S0表级.csv')

# ---- 本批输入 ----
ws = openpyxl.load_workbook(INP, read_only=True).worksheets[0]
inp_fields = collections.defaultdict(set)
inp_rows = collections.Counter()
inp_keys = []
for r in list(ws.iter_rows(values_only=True))[1:]:
    k = (str(r[6]).strip(), str(r[0]).strip())
    if k not in inp_rows:
        inp_keys.append(k)
    inp_rows[k] += 1
    f = (r[2] or '').strip().lower()
    if f:
        inp_fields[k].add(f)

# ---- 存档（唯一键去重）----
arc_uniq = collections.defaultdict(set)
arc_rows = collections.Counter()
with open(ARC, encoding='utf-8-sig') as fh:
    for r in csv.DictReader(fh):
        k = (r['数据库名'].strip(), r['表名'].strip())
        arc_rows[k] += 1
        f = (r.get('字段英文名') or '').strip().lower()
        if f:
            arc_uniq[k].add(f)

# ---- 保留旧表中文名/数据源 ----
old = {}
if os.path.exists(OUT):
    with open(OUT, encoding='utf-8-sig') as fh:
        for r in csv.DictReader(fh):
            old[(r['数据库名'], r['表名'])] = r

HDR = ['数据库名', '表名', '表中文名_二批存档', '本批输入字段行数', '本批输入唯一字段数',
       '存档行数', '存档唯一字段数', '字段面状态', '数据源_二批', '口径说明']
rows = []
for k in sorted(inp_keys):
    iu = len(inp_fields.get(k, set()))
    au = len(arc_uniq.get(k, set()))
    st = '有字段面' if iu > 0 else ('仅存档有字段(本批缺采)' if au > 0 else '无字段面')
    note = ''
    if au > iu:
        note = '存档唯一字段数>本批输入唯一字段数=存档含本批未采集字段(C\'\'候选面)'
    rows.append([k[0], k[1], old.get(k, {}).get('表中文名_二批存档', ''),
                 inp_rows.get(k, 0), iu, arc_rows.get(k, 0), au, st,
                 old.get(k, {}).get('数据源_二批', ''), note])

with open(OUT, 'w', newline='', encoding='utf-8-sig') as fh:
    w = csv.writer(fh)
    w.writerow(HDR)
    w.writerows(rows)

# ---- 断言 ----
def check():
    res = []
    res.append(('A1', '表数==72', len(rows) == 72, len(rows)))
    tot_inp = sum(int(r[4]) for r in rows)
    res.append(('A2', '本批输入唯一字段合计==758', tot_inp == 758, tot_inp))
    n_have = sum(1 for r in rows if r[7] == '有字段面')
    n_stub = sum(1 for r in rows if r[7] == '仅存档有字段(本批缺采)')
    res.append(('A3', '字段面状态两桶 41/31', n_have == 41 and n_stub == 31, f'{n_have}/{n_stub}'))
    stub_arc = sum(int(r[6]) for r in rows if r[7] == '仅存档有字段(本批缺采)')
    res.append(('A4', '缺采桶存档唯一字段合计==413', stub_arc == 413, stub_arc))
    ok5 = all((int(r[4]) > 0) == (r[7] == '有字段面') for r in rows)
    res.append(('A5', '有字段面⇔输入唯一字段>0', ok5, 'ok' if ok5 else 'violation'))
    # 注入反例（R-U4）：故意把一行改成矛盾状态，A5 必须返红
    probe = [list(r) for r in rows]
    probe[0][4] = 0 if probe[0][4] > 0 else 5
    inj_bad = not all((int(r[4]) > 0) == (r[7] == '有字段面') for r in probe)
    res.append(('A6', 'A5 注入反例返红（R-U4）', inj_bad, 'red' if inj_bad else 'STILL GREEN=FAIL'))
    return res

res = check()
fails = [x for x in res if not x[2]]
md5 = hashlib.md5(open(OUT, 'rb').read()).hexdigest()
print(f'输出：{OUT}')
print(f'md5：{md5}')
for a, d, ok, v in res:
    print(f'  {a} {"PASS" if ok else "FAIL"} | {d} | 实测={v}')
print(f'\n断言合计 {len(res)}，FAIL={len(fails)}')
sys.exit(1 if fails else 0)
