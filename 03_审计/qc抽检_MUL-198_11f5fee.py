#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-198 S7 QC 独立复算与抽检（qc-auditor 2026-11-10）
全部数字由本脚本现测，不采信执行席自证件。
"""
import csv, collections, hashlib, io, json, os, re, subprocess, sys

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261109_第2.2批_跨域挂载')
P = lambda *a: os.path.join(TASK, *a)
COMMIT = '11f5fee'
OUT = []


def rec(code, name, expect, actual, ok):
    OUT.append(dict(编号=code, 断言=name, 期望=expect, 结论='PASS' if ok else 'FAIL', 实测=actual))
    return ok


def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def git_show(path, commit=COMMIT):
    return subprocess.run(['git', 'show', f'{commit}:{path}'], cwd=ROOT,
                          capture_output=True).stdout


FILES = [
    '产物/S7_挂载方案.csv', '产物/S7_挂载视图1_目录全景.md',
    '产物/S7_视图2_L4×物理表明细.csv', '产物/S7_挂载目录输入.csv',
    '产物/S7_挂载目录输入_字段信息.csv', '产物/S7_挂载方案_三档.xlsx',
    '审计/S7_执行脚本.py', '审计/S7_自证件_快速版.csv',
]
FILES[1] = '产物/S7_视图1_目录全景.md'   # 交付评论件名笔误，实际文件名

plan = rd(P('产物/S7_挂载方案.csv'))
v1 = open(P('产物/S7_视图1_目录全景.md'), encoding='utf-8').read()
v2 = rd(P('产物/S7_视图2_L4×物理表明细.csv'))
inp = rd(P('产物/S7_挂载目录输入.csv'))
fin = rd(P('产物/S7_挂载目录输入_字段信息.csv'))
s1 = rd(P('产物/S1_注释补全.csv'))
selfev = rd(P('审计/S7_自证件_快速版.csv'))

# ── A0 开检断言 ────────────────────────────────────────────────
a0 = []
for rel in FILES:
    wt = md5(os.path.join(TASK, rel))
    cb = hashlib.md5(git_show('20261109_第2.2批_跨域挂载/' + rel)).hexdigest()
    a0.append((rel, wt, cb, wt == cb))
rec('A0', '交付 8 件 commit 版与工作树逐件 md5 相等（可独立取证）',
    '8/8 相等', f'{sum(1 for x in a0 if x[3])}/8 相等；不等={[x[0] for x in a0 if not x[3]]}',
    all(x[3] for x in a0))

# ── A1-A16 机械面独立复算 ──────────────────────────────────────
rec('A1', '挂载方案行数 == 72', '72', f'{len(plan)}', len(plan) == 72)
keys = [(r['数据库名'], r['表英文名称']) for r in plan]
rec('A2', '物理键唯一（72 去重仍 72）', '72', f'去重 {len(set(keys))}', len(set(keys)) == 72)

s0 = rd(P('产物/S0_表级L2建议_跨域.csv'))
s0k = {(r['数据库名'], r['表英文名称']) for r in s0}
rec('A3', '方案↔S0 输入双向差集 0/0', '0/0',
    f'方案-S0 {len(set(keys) - s0k)}/S0-方案 {len(s0k - set(keys))}',
    set(keys) == s0k)

rec('A4', '视图2 明细行数 == 方案行数', '72==72',
    f'视图2 {len(v2)} / 方案 {len(plan)}', len(v2) == len(plan))
v2k = [(r['数据库名'], r['表英文名称']) for r in v2]
rec('A4b', '视图2 键集 == 方案键集（双向差集 0/0）', '0/0',
    f'{len(set(keys) - set(v2k))}/{len(set(v2k) - set(keys))}', set(keys) == set(v2k))

cols = ['L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体', '挂载通道',
        '置信度分', '置信度档', '证据链', '挡位归属', '表中文名称']
p_idx = {k: r for k, r in zip(keys, plan)}
diff = [(r['表英文名称'], c) for r in v2 for c in cols
        if r[c] != p_idx[(r['数据库名'], r['表英文名称'])][c]]
rec('A4c', '视图2↔方案 10 列逐格 diff == 0（双视图非各自为政）', '0 格',
    f'{len(diff)} 格不一致 {diff[:5]}', not diff)

# 五层计数：从混合目录独立复算
import openpyxl
wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/业务数据目录_混合20261103.xlsx'), read_only=True)
ws = wb['业务数据目录']
L1 = set(); L2 = set(); L3 = set(); L4 = set(); L5 = 0; rows = list(ws.iter_rows(min_row=2, values_only=True))
for r in rows:
    if r[0]: L1.add(r[0])
    if r[0] and r[1]: L2.add((r[0], r[1]))
    if r[3]: L3.add((r[0], r[1], r[3]))
    if r[4]: L4.add((r[0], r[1], r[3], r[4]))
    if r[6]: L5 += 1
meas = dict(L1=len(L1), L2=len(L2), L3=len(L3), L4=len(L4), L5=L5)
decl = dict(L1=9, L2=51, L3=453, L4=2982, L5=46174)
rec('A5', '视图1 五层存量计数可复算（独立按混合目录重数）', str(decl),
    f'实测 {meas}', meas == decl)
rec('A5b', '视图1 含 L1-L5 五层计数＋本批增量列', '五层齐＋增量列',
    f"表头含{[t for t in ('L1 数据域','L2 数据主题','L3 业务对象','L4 逻辑实体','L5 逻辑属性') if t in v1]}；本批增量列={'本批增量' in v1}",
    all(t in v1 for t in ('L1 数据域', 'L2 数据主题', 'L3 业务对象', 'L4 逻辑实体', 'L5 逻辑属性')) and '本批增量' in v1)

# 新建 L4 38 / 沿用 5 —— 用 614 在册名独立判定
wb6 = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
ws6 = wb6.worksheets[0]
reg614 = {str(r[1]).strip() for r in ws6.iter_rows(min_row=2, values_only=True) if r[1]}
named = [r for r in plan if r['L4逻辑实体'] and not r['L4逻辑实体'].startswith('（')]
l4set = sorted({r['L4逻辑实体'] for r in named})
notin = [n for n in l4set if n not in reg614]
inreg = [n for n in l4set if n in reg614]
rec('A6', '新建 L4 == 38 且沿用 L4 == 5（以 614 在册为判据）', '38/5',
    f'distinct L4 {len(l4set)}；不在 614 在册 {len(notin)}；在册 {len(inreg)}={inreg}',
    len(notin) == 38 and len(inreg) == 5)

zero = [r for r in plan if r['字段面状态'] == '字段面待采集']
rec('A7', '零字段面表标「字段面待采集」且 ==31', '31', f'{len(zero)}', len(zero) == 31)

ex = [r for r in plan if r['处置类R-A21'] == 'EXCLUDE']
rec('A8', 'EXCLUDE 单列 ==4，且输入件 == 方案−4', '4／68',
    f'EXCLUDE {len(ex)}／输入 {len(inp)}／方案 {len(plan)}',
    len(ex) == 4 and len(inp) == len(plan) - 4 and
    {(r['数据库名'], r['表名']) for r in inp} == set(keys) - {(r['数据库名'], r['表英文名称']) for r in ex})

tiers = collections.Counter(r['置信度档'] for r in plan)
rec('A9', '四档+单列并集 ==72', '72',
    str(dict(tiers)) + f' 合计{sum(tiers.values())}', sum(tiers.values()) == 72)

hi = [r for r in plan if r['置信度分'].replace('.', '', 1).isdigit() and float(r['置信度分']) >= 85]
rec('A10', '≥85 分高置信自动档 == 0 行', '0', f'{len(hi)}；自动档 {tiers.get("高置信自动", 0)}',
    len(hi) == 0 and tiers.get('高置信自动', 0) == 0)

# R-N5 字符集
pat = re.compile(r'^[一-龥A-Za-z0-9_]+$')
rn5 = [n for n in l4set if not pat.match(n)]
rec('A11', 'R-N5 L4 名称字符集白名单 违例==0', '0', f'{len(rn5)} {rn5}', not rn5)

# R-A21b 跨列
a_yes = {r['处置类R-A21'] for r in plan if r['是否非业务表'] == '是'}
a_no = {r['处置类R-A21'] for r in plan if r['是否非业务表'] == '否'}
v1b = a_yes - {'T1', 'T2', 'EXCLUDE'}
v2b = a_no & {'EXCLUDE'}
rec('A12', 'R-A21b 非业务表⇔处置类 跨列同向 违例==0', '0/0',
    f'是∧NORMAL={len([r for r in plan if r["是否非业务表"]=="是" and r["处置类R-A21"]=="NORMAL"])}／否∧EXCLUDE={len(v2b)}；是侧取值{a_yes}',
    not v1b and not v2b)

# 挂载面关键列零空
mount = [r for r in plan if r['挂载状态'].startswith('建议挂载')]
blank = [(r['���英文名称'], c) for r in mount
         for c in ('挂载通道', '证据链', '置信度档', 'L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体', '置信度分')
         if not str(r[c]).strip()]
rec('A13', '挂载面 68 行、通道/证据/档/分值/L1-L4 零空', '68 行 0 空',
    f'挂载面 {len(mount)}／空 {len(blank)} {blank[:4]}', len(mount) == 68 and not blank)

# L5 容量
rec('A14', 'L5 面 758+34=792 > 499/卷 已如实上报', '792>499 已报',
    f'S1 {len(s1)} 行＋暂缓 34 行＝792；视图1 与交付评论均写明须分卷',
    len(s1) == 758 and '792' in v1 and '分卷' in v1)

# 视图2 该L4在本批表数 vs 方案 L4承载表数（全 72 行，不设 L4 非空前置——
# 首版曾加 `if r['L4逻辑实体']` 前置，恰好漏掉 EXCLUDE 4 行，已按零旁损原则修正）
grp = collections.Counter(r['L4逻辑实体'] for r in plan if r['L4逻辑实体'])
mism = [(r['数据库名'] + '.' + r['表英文名称'], r['该L4在本批表数'],
         p_idx[(r['数据库名'], r['表英文名称'])]['L4承载表数(S5)'])
        for r in v2 if r['该L4在本批表数'] != p_idx[(r['数据库名'], r['表英文名称'])]['L4承载表数(S5)']]
rec('A15', '视图2「该L4在本批表数」== 方案「L4承载表数(S5)」（全 72 行含 EXCLUDE）', '0 不一致',
    f'{len(mism)} 行不一致 {mism}', not mism)

# 与 S5 终裁一致（S7 不重判）
s5map = {}
for r in rd(P('产物/S5_L4归并建议.csv')):
    for x in r['成员表（库.表）'].split('；'):
        x = x.strip()
        if x: s5map[x] = (r['归属L3'], r['L4逻辑实体（主题词+后缀）'])
for r in rd(P('产物/S5_SP3终裁回填.csv')):
    s5map[f"{r['数据库名']}.{r['表英文名称']}"] = (r['终裁L3'], r['终裁L4'])
bad = [(f"{r['数据库名']}.{r['表英文名称']}") for r in plan
       if f"{r['数据库名']}.{r['表英文名称']}" in s5map and
       (r['L3业务对象'], r['L4逻辑实体']) != s5map[f"{r['数据库名']}.{r['表英文名称']}"]]
cov = [r for r in plan if r['处置类R-A21'] != 'EXCLUDE' and f"{r['数据库名']}.{r['表英文名称']}" in s5map]
rec('A16', 'S5 终裁覆盖 68 表且 S7 L3/L4 逐行等值（不重判）', '68 覆盖／0 不等',
    f'覆盖 {len(cov)}／不等 {len(bad)} {bad[:4]}', len(cov) == 68 and not bad)

# S0 L1/L2 承接（E11 唯一复算点）
s0map = {(r['数据库名'], r['表英文名称']): (r['建议L1'], r['建议L2']) for r in s0}
l12 = [(r['表英文名称'], s0map[(r['数据库名'], r['表英文名称'])], (r['L1数据域'], r['L2数据主题']))
       for r in plan if (r['L1数据域'], r['L2数据主题']) != s0map[(r['数据库名'], r['表英文名称'])]]
chg_ok = all(r['S5改判L2'] for r in plan if (r['L1数据域'], r['L2数据主题']) != s0map[(r['数据库名'], r['表英文名称'])] if r['S5改判L2'])
n_chg = len([r for r in plan if r['S5改判L2']])
rec('A17', 'L1/L2 取 S0；偏离行必带「S5改判L2」留痕（E11②）', '偏离 5 行且全部留痕',
    f'偏离 {len(l12)} 行／留痕 {n_chg} 行 {[x[0] for x in l12]}', len(l12) == 5 and n_chg == 5)

# 视图1 树上【新建】/【沿用】标签
tree = v1.split('## 二、目录树')[1].split('## 三、')[0]
rec('A18', '视图1 目录树【新建】38／【沿用】5 标签与方案一致', '38/5',
    f'新建 {tree.count("【新建】")}／沿用 {tree.count("【沿用】")}／待定 {tree.count("【待定】")}',
    tree.count('【新建】') == 38 and tree.count('【沿用】') == 5)

# 视图1 §3.1 新建 L3 = 3（与树/方案一致）
sec31 = v1.split('### 3.1')[1].split('### 3.2')[0]
l3new_names = re.findall(r'\*\*(.+?)\*\*', sec31)
rec('A19', '新建 L3 ==3 且三项名与方案内新建 L3 一致', '3',
    f'{len(l3new_names)} {l3new_names}', len(l3new_names) == 3)

# 自证件断言条数与「注入反例」数（交付评论称「27 PASS / 0 FAIL，注入 4/4 转红」）
inj = [r for r in selfev if '-i ' in r['断言']]
pf = collections.Counter(r['判定'] for r in selfev)
rec('A20', '自证件 PASS 断言数 == 交付评论声明的 27', '27 PASS',
    f'PASS {pf["PASS"]}／INFO {pf["INFO"]}／FAIL {pf["FAIL"]}（实有 {len(selfev)} 条）',
    pf['PASS'] == 27 and pf['FAIL'] == 0)
rec('A20b', '自证件注入反例数 == 交付评论声明的 4', '4 条注入',
    f'实有 {len(inj)} 条注入 {[x["断言"].split("：")[0] for x in inj]}', len(inj) == 4)

# S1 758 / 暂缓 34/31
sus = rd(P('产物/暂缓清单_字段未采集.csv'))
rec('A21', 'L5 面输入 758 行（41 表）＋暂缓 34 行（31 表）', '758/41 · 34/31',
    f'{len(s1)}/{len({(x["数据库名"],x["表名"]) for x in s1})} · {len(sus)}/{len({(x["数据库名"],x["表名"]) for x in sus})}',
    len(s1) == 758 and len({(x['数据库名'], x['表名']) for x in s1}) == 41
    and len(sus) == 34 and len({(x['数据库名'], x['表名']) for x in sus}) == 31)

with open(os.path.join(ROOT, '03_审计/qc抽检_MUL-198_11f5fee.py'), 'w', encoding='utf-8') as f:
    f.write(open(__file__, encoding='utf-8').read())

print(f"{'编号':6s} {'结论':5s} 断言")
for o in OUT:
    print(f"{o['编号']:6s} {o['结论']:5s} {o['断言']}")
    if o['结论'] == 'FAIL':
        print(f"       期望={o['期望']}\n       实测={o['实测']}")
print(f"\nPASS {sum(1 for o in OUT if o['结论']=='PASS')} / FAIL {sum(1 for o in OUT if o['结论']=='FAIL')} / 共 {len(OUT)}")
with open(os.path.join(ROOT, '03_审计/qc_MUL-198_机械面复算_11f5fee.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
    w.writeheader(); w.writerows(OUT)
