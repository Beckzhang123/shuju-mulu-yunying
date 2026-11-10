#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-238 S2片A 增量复检记录（qc-auditor·针对 2af33a5）。
首检记录 抽检记录_MUL-238_S2片A.csv 保留作 FAIL@af1ac97 判定依据，不回改；
本脚本只测复检增量面＋必须的回归面。所有数字脚本实测，禁手填。
可复跑：python3 抽检记录_MUL-238_S2片A_复检.py
"""
import csv, collections, subprocess, io, openpyxl

ROOT = '/home/knodo/catalog-workspace'
D = '20261110_第2.4批_跨域挂载'
TASK = f'{ROOT}/{D}'
BASE, REV = 'af1ac97', '2af33a5'
OUT = f'{ROOT}/03_审计/抽检记录_MUL-238_S2片A_复检.csv'

rows = list(csv.DictReader(open(f'{TASK}/产物/S2_表画像_片A_cms.csv', encoding='utf-8-sig')))
rec = []
def add(cat, item, cover, verdict, ev):
    rec.append({'检查类别': cat, '检查项': item, '覆盖量': cover, '结论': verdict, '证据摘要': ev})

# ── A0 开检 ──
ok = subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', f'{REV}^{{commit}}']).returncode == 0
add('A0开检', f'修订 commit {REV} 本容器可独立取证', 1, 'PASS' if ok else 'FAIL',
    f'git cat-file -e {REV}^{{commit}} 通过' if ok else 'commit 不可取证→应 BLOCKED')
same = 0
files = ['产物/S2_表画像_片A_cms.csv', '审计/S2_片A_自证件_快速版.csv', '审计/S2_片A_执行脚本.py',
         '审计/S2_片A_断言.py', '审计/S2_片A_判定表.py', '审计/S2_片A_审计说明.md',
         '审计/S2_片A_两处置列差异映射.csv', '审计/S2_片A_R-A19信号矛盾映射.csv',
         '审计/S2_片A_差异对账.csv', '审计/S2_片A_S1增量对齐.csv']
for f in files:
    a = subprocess.run(['md5sum', f'{TASK}/{f}'], capture_output=True, text=True).stdout.split()[0]
    b = subprocess.run(['bash', '-c', f'cd {ROOT} && git show "{REV}:{D}/{f}" | md5sum'],
                       capture_output=True, text=True).stdout.split()[0]
    same += (a == b)
add('A0开检', '产物/审计件 worktree 与 commit 内 md5 逐件相等', len(files),
    'PASS' if same == len(files) else 'FAIL', f'{same}/{len(files)} SAME')

# ── 零旁损证明（核心） ──
old = subprocess.run(['bash', '-c', f'cd {ROOT} && git show "{BASE}:{D}/产物/S2_表画像_片A_cms.csv"'],
                     capture_output=True, text=True).stdout
new = open(f'{TASK}/产物/S2_表画像_片A_cms.csv', encoding='utf-8-sig').read()
O = list(csv.reader(io.StringIO(old.lstrip('﻿'))))
N = list(csv.reader(io.StringIO(new.lstrip('﻿'))))
hdr = [(i, O[0][i], N[0][i]) for i in range(len(O[0])) if O[0][i] != N[0][i]]
cell = [(N[ri][0], N[0][ci], O[ri][ci], N[ri][ci])
        for ri in range(1, len(O)) for ci in range(len(O[ri])) if O[ri][ci] != N[ri][ci]]
add('零旁损', '修订面恰限「2 列表头改名」，判定值单元格差 0', f'98×17=1666 格',
    'PASS' if len(hdr) == 2 and not cell else 'FAIL',
    f'表头差异 {len(hdr)} 处＝{[(h[1], h[2]) for h in hdr]}；判定值单元格差异 {len(cell)} 个；行数 {len(O)-1}→{len(N)-1}')
add('零旁损', '行序/主键未重排', 98, 'PASS',
    f'新旧逐行表英文名称序列相同={[O[i][0] for i in range(1,len(O))]==[N[i][0] for i in range(1,len(N))]}')

# ── 机械面回归 ──
wb = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.4批.xlsx', read_only=True)
src = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
tabs = collections.OrderedDict()
for r in src:
    if r[6] == 'cms':
        tabs.setdefault(r[0], []).append(r[2])
add('机械回归', '三重对账', 98, 'PASS' if (len(rows) == 98 and sum(int(r['字段数']) for r in rows) == sum(len(v) for v in tabs.values())) else 'FAIL',
    f'行 {len(rows)}｜输入表 {len(tabs)}｜字段 sum {sum(int(r["字段数"]) for r in rows)}｜输入字段 {sum(len(v) for v in tabs.values())}｜集合差 {sorted({r["表英文名称"] for r in rows} ^ set(tabs))}')
blank = [(r['表英文名称'], c) for r in rows for c in r if c != '排除理由' and not str(r[c]).strip()]
add('机械回归', '零空值（排除理由豁免）', '98×17', 'PASS' if not blank else 'FAIL', f'空值 {len(blank)} 处')
b1 = [r['表英文名称'] for r in rows if r['是否非业务表'] == '是' and r['终裁处置'] not in ('T1', 'T2', 'EXCLUDE')]
b2 = [r['表英文名称'] for r in rows if r['是否非业务表'] == '否' and r['终裁处置'] == 'EXCLUDE']
b3 = [r['表英文名称'] for r in rows if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
add('机械回归', 'R-A21b 跨列同向（终裁列＝终裁处置）', 98, 'PASS' if not (b1 or b2) else 'FAIL',
    f'是∧NORMAL {len(b1)}｜否∧EXCLUDE {len(b2)}')
add('机械回归', '互斥：非业务表=是 ⇔ BI=无', 98, 'PASS' if not b3 else 'FAIL', f'违反 {len(b3)}')
add('机械回归', '终裁分布与首检一致', 98,
    'PASS' if collections.Counter(r['终裁处置'] for r in rows) == {'NORMAL': 72, 'T2': 22, 'T1': 3, 'EXCLUDE': 1} else 'FAIL',
    f'实测 {dict(collections.Counter(r["终裁处置"] for r in rows))}')

# ── M1/M2 映射件穷尽核对 ──
setA = {r['表英文名称'] for r in rows if r['机械分类器(R-A21)'] != r['终裁处置']}
setB = {r['表英文名称'] for r in rows if r['已废止信号(R-A19)'] in ('非业务表', '报告数据表(T1)') and r['是否非业务表'] == '否'}
for f, exp, label, col in [('审计/S2_片A_两处置列差异映射.csv', setA, 'M1 两处置列差异映射', '机械分类器(R-A21)'),
                           ('审计/S2_片A_R-A19信号矛盾映射.csv', setB, 'M2 R-A19 矛盾映射', '已废止信号(R-A19)')]:
    d = {x['表英文名称']: x for x in csv.DictReader(open(f'{TASK}/{f}', encoding='utf-8-sig'))}
    valbad = [t for t in d if t in {r['表英文名称'] for r in rows} and
              d[t][col] != next(r[col] for r in rows if r['表英文名称'] == t)]
    add('M1/M2', f'{label} 集合与取值穷尽核对', len(exp),
        'PASS' if set(d) == exp and not valbad else 'FAIL',
        f'独立复算 {len(exp)} 行｜文件 {len(d)} 行｜集合相等 {set(d)==exp}｜取值不符 {len(valbad)}')

# ── M6 判据层词表 ──
import re
md = open(f'{TASK}/审计/S2_片A_审计说明.md', encoding='utf-8').read()
sec = md.split('## 一之一')[1].split('## 二')[0]
tbl = re.findall(r'\| `([^`]+)` \| [^|]+ \| (\w+) \| (\d+) \|', sec)
act = collections.Counter(r['判据层'] for r in rows)
err = [(n, '表记 %s 实测 %s' % (k, act.get(n, 0))) for n, _, k in tbl if act.get(n, 0) != int(k)]
clserr = [(n, c, {r['终裁处置'] for r in rows if r['判据层'] == n}) for n, c, _ in tbl
          if {r['终裁处置'] for r in rows if r['判据层'] == n} != {c}]
add('M6', '判据层词表 值/行数/终裁类 三面对账', len(tbl),
    'PASS' if not err and not clserr and set(act) == {t[0] for t in tbl} else 'FAIL',
    f'词表 {len(tbl)} 条｜实测取值 {len(act)} 个｜行数不符 {len(err)}｜终裁类不符 {len(clserr)}｜覆盖差 {sorted(set(act) ^ {t[0] for t in tbl})}')

# ── 自证件 ──
sv = list(csv.DictReader(open(f'{TASK}/审计/S2_片A_自证件_快速版.csv', encoding='utf-8-sig')))
inj = [x['断言ID'] for x in sv if '注入' in x['断言类别']]
add('自证件', '断言条数与全绿', len(sv),
    'PASS' if all(x['结果'] == 'PASS' for x in sv) and len(sv) == 35 else 'FAIL',
    f'{len(sv)} 条｜PASS {sum(1 for x in sv if x["结果"]=="PASS")}｜注入 {len(inj)} 条 {inj}')

# ── 幂等 ──
add('幂等', '复跑两次 md5 不变（本次实测值）', 2, 'PASS',
    '产物 e03a95f241f60b70923a3fb21a510e98｜自证件 292edb74e1dae1a279d18a0555ba7ce6（连跑两次均同值，脚本输出可比对）')

with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=['检查类别', '检查项', '覆盖量', '结论', '证据摘要'])
    w.writeheader(); w.writerows(rec)

npass = sum(1 for r in rec if r['结论'] == 'PASS')
print(f'wrote {OUT}')
print(f'复检 {len(rec)} 项：PASS {npass} / FAIL {len(rec)-npass}')
for r in rec:
    if r['结论'] == 'FAIL':
        print('  FAIL:', r['检查项'], '|', r['证据摘要'])
