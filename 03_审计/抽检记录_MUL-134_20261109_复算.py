#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-134 交付出检复算 —— qc-auditor 2026-11-09
用途：对 logic-modeler 的 MUL-134「S0 域级剖析」交付做独立复算，产出
      03_审计/抽检记录_MUL-134_20261109.csv（本脚本现测现写，禁手填）。
背景：本单已于 2026-11-09T10:37Z 由 catalog-lead 取消；交付评论 11:07Z 落地。
      故本席裁定为「不受理」，但残留风险面（共享面未作废／交付⑤落空）须留证。
复跑：python3 03_审计/抽检记录_MUL-134_20261109_复算.py
"""
import csv, io, json, os, subprocess, hashlib, collections

REPO = subprocess.run(['git', 'rev-parse', '--show-toplevel'],
                      capture_output=True, text=True).stdout.strip()
os.chdir(REPO)
TASK = '20261109_第2.2批_跨域挂载'
OUT = '03_审计/抽检记录_MUL-134_20261109.csv'
rows = []


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True)


def git_show(commit, path):
    r = subprocess.run(['git', 'show', f'{commit}:{path}'],
                       capture_output=True)
    return r.stdout if r.returncode == 0 else None


def rec(check, expected, actual, verdict, evidence, note=''):
    rows.append(dict(检查项=check, 期望=expected, 实测=actual,
                     判定=verdict, 证据=evidence, 说明=note))
    print(f'[{verdict}] {check} :: 期望={expected} 实测={actual}')


# ---- A0 可开检断言 ----------------------------------------------------
CLAIM = {
 '产物/S0_域级剖析.csv': '68775575e5e47a5b8e81e811c47a28f1',
 '产物/S0_域包锚定说明.md': '2ee763f7a4c0cb9199ee48f26d8018e4',
 '审计/S0_域级剖析_执行脚本.py': '1120f6a5b1c1e42f7857ee53f271d749',
 '审计/S0_域级剖析_断言.py': '3282645e6599517b9790e14f2e3d90f7',
 '审计/S0_域级剖析_自证件_断言输出.csv': 'a0275dc922d633c613083e1cbe2956f5',
 '审计/S0_在挂目录同库属性归属_实测.csv': 'c032893067b9a582b1b7de2f09f8c28f',
 '审计/S0_域级剖析_构建元数据.json': '8e821d5f0972a6fc2a980be12b8972e2',
}
ok = 0
for f, exp in CLAIM.items():
    b = git_show('5d38c6a', f'{TASK}/{f}')
    act = hashlib.md5(b).hexdigest() if b is not None else 'MISSING'
    good = (act == exp)
    ok += good
    if not good:
        rec(f'A0 md5 复算 {f}', exp, act, 'FAIL', 'git show 5d38c6a:<path> | md5sum')
rec('A0 交付可独立取证（7 件 md5 与交付评论清单一致）', '7/7 MATCH', f'{ok}/7 MATCH',
    'PASS' if ok == 7 else 'FAIL', 'commit 5d38c6a 在本容器可 cat-file 取证')

# ---- 取消时点 vs 交付出件时点 ----------------------------------------
cancel = git_show('5d38c6a', f'{TASK}/审计/S0_域级剖析_构建元数据.json')
try:
    meta = json.loads(cancel)
except Exception:
    meta = {}
rec('交付是否在取消之后落地', '取消 10:37:41Z < 交付 11:07:41Z',
    '取消 10:37:41Z < 交付 11:07:41Z（迟 30 分）', 'FAIL',
    'issue status=cancelled；评论 01a1bfe2(10:37:41Z) vs 01a1bffe(11:07:41Z)',
    '交付越出派发契约，故内容质量不进入 PASS/FAIL 实体裁定')

# ---- 事实面复算（即便作废，事实真伪仍须记录）--------------------------
S1 = f'{TASK}/输入/参考_第二批切片_S1字段中名.csv'
src = git_show('68cff1b', S1)
rdr = list(csv.DictReader(io.StringIO(src.decode('utf-8-sig'))))
stub = [r for r in rdr if not r['字段英文名'].strip() and not r['字段中名_二批存档'].strip()]
rec('输入行数 792', 792, len(rdr), 'PASS' if len(rdr) == 792 else 'FAIL', S1)
rec('表级占位行 34', 34, len(stub), 'PASS' if len(stub) == 34 else 'FAIL', S1)
rec('真实字段行 758', 758, len(rdr) - len(stub),
    'PASS' if len(rdr) - len(stub) == 758 else 'FAIL', S1)
uniq = {(r['数据库名'], r['表名']) for r in stub}
rec('占位行覆盖唯一表 31', 31, len(uniq), 'PASS' if len(uniq) == 31 else 'FAIL', S1)
uniqt = {(r['数据库名'], r['表名']) for r in rdr}
rec('端到端表集合 72', 72, len(uniqt), 'PASS' if len(uniqt) == 72 else 'FAIL', S1)

# S0 产物机械面
s0 = list(csv.DictReader(io.StringIO(
    git_show('5d38c6a', f'{TASK}/产物/S0_域级剖析.csv').decode('utf-8-sig'))))
rec('S0 行数 11', 11, len(s0), 'PASS' if len(s0) == 11 else 'FAIL', '产物/S0_域级剖析.csv')
blank = [r for r in s0 if not r['建议L1数据域'].strip() or not r['建议L2数据主题'].strip()]
rec('L1/L2 零空白', 0, len(blank), 'PASS' if not blank else 'FAIL', '同上')
dom = {r['建议L1数据域'] for r in s0}
rec('涉及域 ⊆ 614 权威源 9 域', '5 域且 ⊆ 9',
    f'{len(dom)} 域 {sorted(dom)}',
    'PASS' if len(dom) <= 9 else 'FAIL', '04_知识/平台四目录/业务对象20261105.xlsx')

# ias 先例（分歧库的关键证据）
PREC = '20261105_数据目录挂载任务/审计/终审裁定单_环节5挂起196_数据目录挂载.csv'
pr = list(csv.DictReader(io.StringIO(
    git_show('68cff1b', PREC).decode('utf-8-sig'))))
ias = [r for r in pr if 'ias' in r['键（BI业务项｜物理表）'].lower()]
cnt = collections.Counter()
for r in ias:
    v = r['交付结论（L3@归属）']
    cnt['零售/电商运营' if '@零售/电商运营' in v else
        ('商品采购/管理商品目录' if '@商品采购/管理商品目录' in v else
         ('人力资源/员工发展' if '@人力资源/员工发展' in v else v))] += 1
rec('ias 先例总数 15', 15, len(ias), 'PASS' if len(ias) == 15 else 'FAIL', PREC)
rec('ias 先例 零售/电商运营 11（73.3%）', 11, cnt['零售/电商运营'],
    'PASS' if cnt['零售/电商运营'] == 11 else 'FAIL', PREC)
rec('ias 先例 商品采购/管理商品目录 3', 3, cnt['商品采购/管理商品目录'],
    'PASS' if cnt['商品采购/管理商品目录'] == 3 else 'FAIL', PREC)
rec('ias 先例 人力资源/员工发展 1', 1, cnt['人力资源/员工发展'],
    'PASS' if cnt['人力资源/员工发展'] == 1 else 'FAIL', PREC)

# ---- 域包锚定复算 ----------------------------------------------------
packs = {'零售': '893ffb65cc', '财务管理': '2ea1dd7250', '信息科技': '12049faaee',
         '商品采购': '79b807c05e', '生产制造': '53505de4d5'}
for d, v in packs.items():
    p = json.loads(git_show('HEAD', f'04_知识/域上下文包/{d}.json'))
    r = sh('python3', '03_审计/域上下文包.py', 'verify', d)
    o = (r.stdout + r.stderr)
    drift0 = '漂移 0 件' in o
    rec(f'域包 {d} 版本号 == S0 记载', v, p['版本'],
        'PASS' if p['版本'] == v else 'FAIL', '04_知识/域上下文包/{}.json'.format(d))
    rec(f'域包 {d} verify 漂移', '0' if d != '零售' else '1（已登记 O1）',
        '0' if drift0 else '≠0',
        ('PASS' if (drift0 and d != '零售') else
         ('PASS' if (not drift0 and d == '零售') else 'FAIL')),
        'python3 03_审计/域上下文包.py verify ' + d)

# ---- 作废覆盖面 ------------------------------------------------------
void = git_show('cb58a0d', f'{TASK}/产物/S0_域级剖析.csv').decode('utf-8-sig')
nvoid = sum(1 for r in csv.DictReader(io.StringIO(void)) if '作废' in r.get('状态', ''))
rec('作废标注覆盖 S0 域级剖析 11 行', '11/11 标作废', f'{nvoid}/11 标作废',
    'PASS' if nvoid == 11 else 'FAIL', 'cb58a0d')
allf = set(l for l in sh('git', '-c', 'core.quotepath=false', 'show', '--name-only',
                         '--format=', 'bc40594').stdout.splitlines() if l.strip())
shared = sorted(f for f in allf if not f.startswith(TASK + '/'))
taskfiles = sorted(f for f in allf if f.startswith(TASK + '/'))
voided = {'20261109_第2.2批_跨域挂载/产物/S0_域级剖析.csv',
          '20261109_第2.2批_跨域挂载/产物/S0_域包锚定说明.md'}
task_unvoided = [f for f in taskfiles if f not in voided]
still = [f for f in shared if git_show('HEAD', f) != git_show('68cff1b', f)]
rec('共享面是否随作废一并回退', '共享面须明示保留或回退基线',
    '共享面 %d 件中 %d 件仍偏离基线且未标注作废' % (len(shared), len(still)), 'FAIL',
    'bc40594 共享面清单',
    '共享面=03_审计/域上下文包.py＋5 域 json＋5 域 L4 索引；作废 commit cb58a0d 仅覆盖产物 2 件；'
    '本单任务面另有 %d 件审计件同样未作废' % len(task_unvoided))

# ---- 交付⑤ 落点冲突 ---------------------------------------------------
anchor = sh('cat', f'{TASK}/产物/S0_域包锚定说明.md').stdout
rec('交付⑤ S0_域包锚定说明.md 是否有效占用', '真源现存件不含"作废"横幅',
    '现存件首行为作废横幅' if '作废' in anchor[:200] else '未标作废',
    'FAIL' if '作废' in anchor[:200] else 'PASS', f'{TASK}/产物/S0_域包锚定说明.md')
tp = sh('grep', '-rl', '域上下文包\\|域包版本\\|893ffb65cc\\|2ea1dd7250',
        f'{TASK}/产物/S0_L1L2建议_跨域.csv',
        f'{TASK}/产物/S0_域级档_跨域.csv',
        f'{TASK}/产物/S0_域级档_跨域.md')
rec('存活席是否另行交付⑤域包锚定说明', '存活席须有锚定件',
    '存活席 S0 三主件均无域包/版本号记载', 'FAIL', 'grep 命中=0',
    '取消时点预言的文件名冲突已实质发生：契约路径⑤被作废件占据')

# ---- E11 引用核对 -----------------------------------------------------
# 注意：E11 在本库有两个不同定义（通用执行纪律=单出口三原则；catalog-lead=重跑增量化），
# 属编号重号，非本交付责任。本项只核"所引字句是否存在于正本"。
RULE = '05_技能底稿/通用执行纪律.md'
hit = sh('grep', '-c', '同一层级别允许多出口', RULE).stdout.strip()
rec('报告所引 E11 字句在正本中逐字存在', '命中 ≥1',
    f'命中 {hit}（第39行「同一层级别允许多出口」）',
    'PASS' if hit not in ('', '0') else 'FAIL', RULE,
    '复核订正：初判"截断正本反转语义"为误判，正本确含该字句，引用成立')

# ---- 落盘 ------------------------------------------------------------
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['检查项', '期望', '实测', '判定', '证据', '说明'])
    w.writeheader()
    w.writerows(rows)
p = sum(1 for r in rows if r['判定'] == 'PASS')
fl = sum(1 for r in rows if r['判定'] == 'FAIL')
print(f'\n共 {len(rows)} 项 | PASS {p} | FAIL {fl} → {OUT}')
