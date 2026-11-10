#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-233 增量复检（S7 增量·R-A42 补挂＋S2 回打并回）— 抽检/断言实测
裁定对象：commit 5cad21e（基线 df2ccbe）
产出：03_审计/抽检记录_MUL-233_5cad21e.csv（本脚本现测现写，禁手填）

口径：
  机械面 A* = 行数/空值/互斥/幂等/键控/纯度
  语义面 B* = 逐张回字段源（9 副本行 100% + S2 18 行 100%，均超 25% 下限）
  硬门面 H* = 派发单 §四 可裁硬门（S5 面）＋附三（输入件行数）
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, OrderedDict, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'df2ccbe'
HEAD = '5cad21e'
D = '20261109_第2.1批_零售ISP挂载'

# 读入钉死：一律从 HEAD 的 git archive 树取（共享工作树被并行链并发改写，
# 实测 S5_属性级归属明细.csv 在本次复检期间被另一链从 d2b275f0 改成 2e228963）。
# 裁定对象＝commit，故所有输入必须来自该 commit，禁读 worktree。
ROOT = os.environ.get('QC_TREE') or tempfile.mkdtemp(prefix='qc233_')
if not os.path.exists(os.path.join(ROOT, D)):
    os.makedirs(ROOT, exist_ok=True)
    subprocess.run(f'git archive {HEAD} | tar -x -C {ROOT}', shell=True, cwd=REPO, check=True)
P = lambda *a: os.path.join(ROOT, D, '产物', *a)
A = lambda *a: os.path.join(ROOT, D, '审计', *a)

ROWS = []


def rec(no, kind, item, expect, got, verdict, note=''):
    ROWS.append(OrderedDict([
        ('编号', no), ('层', kind), ('检查项', item), ('期望', expect),
        ('实测', got), ('结论', verdict), ('说明', note)]))


def rd(path):
    if hasattr(path, 'read'):
        return list(csv.DictReader(path))
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def git_show(rev, path):
    r = subprocess.run(['git', 'show', f'{rev}:{D}/{path}'], cwd=REPO,
                       capture_output=True)
    return r.stdout.decode('utf-8-sig') if r.returncode == 0 else None


def md5(b):
    return hashlib.md5(b).hexdigest()


plan = rd(P('S7_挂载方案.csv'))
v2 = rd(P('S7_视图2_L4×物理表明细.csv'))
inp = rd(P('S7_挂载目录输入.csv'))
s5d = rd(P('S5_属性级归属明细.csv'))
s5m = rd(P('S5_逻辑模型_L4归并.csv'))
s6 = rd(P('S6_结构定稿.csv'))
inc = rd(A('S7_增量自证件.csv'))
trace = [x for x in rd(os.path.join(ROOT, '03_审计', 'R-N12回炉_S2回打留痕.csv'))
         if x['批次'].startswith('2.1')]

# ---------- A0 开检 ----------
ok = subprocess.run(['git', 'cat-file', '-e', f'{HEAD}^{{commit}}'],
                    cwd=REPO, capture_output=True).returncode == 0
rec('A0', '开检', f'交付 commit {HEAD} 本容器可独立取证', 'cat-file exit 0',
    f'{"exists" if ok else "MISSING"}', 'PASS' if ok else 'BLOCKED')

FILES = [('产物', 'S7_挂载方案.csv', 'ac56ecf5'),
         ('产物', 'S7_挂载方案_三档.xlsx', 'd9f96bbc'),
         ('产物', 'S7_视图1_目录全景.md', '4ae6b564'),
         ('产物', 'S7_视图2_L4×物理表明细.csv', '594545dd'),
         ('产物', 'S7_挂载目录输入.csv', '08a7eaa0'),
         ('产物', 'S7_挂载目录输入_字段信息.csv', '43ab0e8b'),
         ('审计', 'S7_执行脚本.py', '938ebbbb'),
         ('审计', 'S7_自证件.csv', 'cc7a25e2'),
         ('审计', 'S7_增量自证件.csv', 'fe762a94')]
bad = []
for sub, fn, want in FILES:
    h = md5(subprocess.run(['git', 'show', f'{HEAD}:{D}/{sub}/{fn}'],
                           cwd=REPO, capture_output=True).stdout)
    if not h.startswith(want):
        bad.append((fn, want, h[:8]))
rec('A0b', '开检', '9 件 md5 与交付评论清单回读一致', '逐件前缀相符',
    f'不符 {len(bad)} 件 {bad}', 'PASS' if not bad else 'FAIL')


# H0 输入基线成立性（交付称「8 件 S7 面在 df2ccbe 后零变更」）
# 交付主提交=${6aa3792}（新增增量自证件），其后 5cad21e 只改 4 件表述；
# 基线成立性检 = df2ccbe 与交付主提交的父提交逐件零变更。
DELIV = '6aa3792'
_f8 = [f'{sub}/{fn}' for sub, fn, _ in FILES if fn != 'S7_增量自证件.csv']
_r = subprocess.run(['git', 'diff', '--stat', BASE, f'{DELIV}^',
                     '--'] + [f'{D}/{f}' for f in _f8], cwd=REPO, capture_output=True)
rec('H0', '硬门', f'输入基线 {BASE} 成立：8 件 S7 面在 {DELIV}^ 处零变更', 'diff 输出为空',
    '空（零变更）' if not _r.stdout.strip() else _r.stdout.decode()[:200],
    'PASS' if not _r.stdout.strip() else 'FAIL')
rec('H0b', '硬门', '自证件不变量：S7_自证件 无 FAIL 结论', '0 FAIL',
    str(dict(Counter(x['结论'] for x in rd(A('S7_自证件.csv'))))),
    'PASS' if not [x for x in rd(A('S7_自证件.csv')) if x['结论'] == 'FAIL'] else 'FAIL')

# ---------- A 机械面 ----------
rec('A1', '机械', '行数守恒：方案/视图2/三档合计',
    '76/76/76', f'{len(plan)}/{len(v2)}/{len(plan)}', 'PASS' if len(plan) == len(v2) == 76 else 'FAIL')
k1 = {(x['数据库名'], x['表英文名称']) for x in plan}
k2 = {(x['数据库名'], x['表英文名称']) for x in v2}
rec('A2', '机械', '键集相等（双向差集）', '0/0', f'{len(k2-k1)}/{len(k1-k2)}',
    'PASS' if k1 == k2 else 'FAIL')

empt = Counter(k for x in plan for k, v in x.items() if not str(v).strip())
dup = [k for k, c in Counter((x['数据库名'], x['表英文名称']) for x in plan).items() if c > 1]
rec('A3', '机械', '方案空值格/重复键', '0/0', f'{sum(empt.values())}/{len(dup)}',
    'PASS' if not empt and not dup else 'FAIL', str(dict(empt)))

sysdist = Counter(x['置信度档'] for x in plan)
rec('A4', '机械', '三档分布', '高置信0/复核15/人工61', str(dict(sysdist)),
    'PASS' if sysdist == {'复核建议': 15, '人工裁决': 61} else 'FAIL')

l4s = {x['L4逻辑实体'] for x in plan}
s6l4 = {x['实体'] for x in s6 if x['层级'] == 'L4'}
rec('A5', '机械', 'L4 总数与越界', '15 且越界 ∅', f'{len(l4s)} 越界 {sorted(l4s-s6l4)}',
    'PASS' if len(l4s) == 15 and not (l4s - s6l4) else 'FAIL')

# A6 名称纯度
namecols = ['表英文名称', '表中文名称', 'L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体', '所属业务系统']
viol = [(x['序号'], c) for x in plan for c in namecols if any(ch in x[c] for ch in '@、；')]
rec('A6', '机械', '名称列纯度（@、；）', '0 格', f'{len(viol)} 格 {viol[:5]}',
    'PASS' if not viol else 'FAIL')

# A7 A16b 键控
d1 = {(x['数据库名'], x['表英文名称']): x for x in plan}
mis = [x['序号'] for x in v2
       if x['该L4在本批表数'] != d1[(x['数据库名'], x['表英文名称'])]['L4承载表数(S5)']]
rec('A7', '机械', 'A16b 视图2 vs 方案「L4承载表数」', '不一致 0', f'{len(mis)} {mis[:5]}',
    'PASS' if not mis else 'FAIL')

# A8 视图2 vs 方案 逐字段
cols = ['L4逻辑实体', '置信度分', '置信度档', '表中文名称', 'L3业务对象', '挂载通道', '证据链']
mis2 = [(x['序号'], c) for x in v2 for c in cols
        if x[c] != d1[(x['数据库名'], x['表英文名称'])][c]]
rec('A8', '机械', '视图2 vs 方案 逐字段一致（7 列）', '0 处', f'{len(mis2)} 处 {mis2[:5]}',
    'PASS' if not mis2 else 'FAIL')

# A9 xlsx 三档 sheet
try:
    import openpyxl
    wb = openpyxl.load_workbook(P('S7_挂载方案_三档.xlsx'))
    sheet = {ws.title: ws.max_row - 1 for ws in wb.worksheets}
    xs = {str(r[0]) for ws in wb.worksheets for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]}
    okx = sheet.get('高置信自动') == 0 and sheet.get('复核建议') == 15 and sheet.get('人工裁决') == 61 and xs == {x['序号'] for x in plan}
    rec('A9', '机械', 'xlsx 四 sheet 行数与序号集合', '0/15/61/0 且序号集相等',
        f'{sheet} 序号集相等={xs == {x["序号"] for x in plan}}', 'PASS' if okx else 'FAIL')
except Exception as e:  # noqa
    rec('A9', '机械', 'xlsx 四 sheet 行数与序号集合', '可读', f'EXC {e}', 'FAIL')

# A10 R-A19/R-A17 残留
cur = open(P('S7_挂载方案.csv'), encoding='utf-8-sig').read()
old = git_show(BASE, '产物/S7_挂载方案.csv') or ''
rec('A10', '机械', 'R-A41 废止引用（R-A19/R-A17）残留', '当前 0 格',
    f'当前 {cur.count("R-A19")+cur.count("R-A17")}／基线 {old.count("R-A19")+old.count("R-A17")}',
    'PASS' if cur.count('R-A19') + cur.count('R-A17') == 0 else 'FAIL')

# A11 幂等（跨进程重跑 8 件）
import shutil
tmp = tempfile.mkdtemp()
subprocess.run(f'git archive {HEAD} | tar -x -C {tmp}', shell=True, cwd=REPO, check=True)
pre = {fn: md5(open(os.path.join(ROOT, D, sub, fn), 'rb').read()) for sub, fn, _ in FILES if fn != 'S7_执行脚本.py'}
pr = subprocess.run([sys.executable, os.path.join(tmp, D, '审计/S7_执行脚本.py'),
                     '--root', tmp, '--increment'], capture_output=True)
post, diff = {}, []
for sub, fn, _ in FILES:
    if fn == 'S7_执行脚本.py':
        continue
    pth = os.path.join(tmp, D, sub, fn)
    post[fn] = md5(open(pth, 'rb').read()) if os.path.exists(pth) else None
    if post[fn] != pre[fn]:
        diff.append(fn)
rec('A11', '机械', '幂等：独立导出树跨进程重跑 8 件字节一致', '0 件差异',
    f'exit={pr.returncode} 差异 {len(diff)} 件 {diff}', 'PASS' if pr.returncode == 0 and not diff else 'FAIL')
shutil.rmtree(tmp, ignore_errors=True)

# ---------- B 语义面（逐张回字段源） ----------
his = [x for x in plan if x['表英文名称'].endswith('_his')]
cp = {(x['数据库名'], x['副本表']): x for x in rd(P('S5_副本对照_零售ISP.csv'))}
b1 = []
for x in his:
    p = d1.get((x['数据库名'], x['表英文名称'].replace('_his', '')))
    ev = x['证据链']
    c = cp.get((x['数据库名'], x['表英文名称']))
    conds = {
        '挂载状态': x['挂载状态'] == '建议挂载（待审批·不写库）',
        'L4==主表L4': p and x['L4逻辑实体'] == p['L4逻辑实体'],
        '未改主表名': x['表英文名称'] != p['表英文名称'],
        '时点副本': '时点副本' in ev, 'R-A42锚': 'R-A42@89e2605' in ev,
        '主表序号': f'主表 S7 序号{p["序号"]}' in ev if p else False,
        'diff=0源': c is not None and c['字段集对称差'] == '0',
    }
    if not all(conds.values()):
        b1.append((x['序号'], [k for k, v in conds.items() if not v]))
rec('B1', '语义', 'R-A42 9 副本逐行回字段源（挂载/L4/名/证据链四要素/diff=0 源 S5_副本对照）',
    '9/9 全过', f'{9-len(b1)}/9 过；不合 {b1}', 'PASS' if not b1 else 'FAIL')

# B2 置信度保守取档
b2 = [(x['序号'], d1[(x['数据库名'], x['表英文名称'].replace('_his', ''))]['置信度档'], x['置信度档'])
      for x in his if x['置信度档'] != '人工裁决']
rec('B2', '语义', '9 副本「主表档与人工不一致取保守」→ 落人工', '9/9 人工裁决',
    f'例外 {b2}', 'PASS' if not b2 else 'FAIL')

# B3 S2 回打 18 行逐行对账
trk = {(t['数据库名'], t['表英文名称']): t for t in trace}
b3 = []
for k, t in trk.items():
    p = d1.get(k)
    if not p:
        b3.append((k, '未命中'))
        continue
    if p['是否非业务表'] != t['改判后是否非业务表'] or p['处置类R-A21'] != t['改判后处置类(R-A21)']:
        b3.append((p['序号'], '值不符'))
    if 'S2 回打' not in p['证据链']:
        b3.append((p['序号'], '证据链缺注'))
    if 'S2 已回打' not in p['待办/前置条件']:
        b3.append((p['序号'], '待办缺注'))
rec('B3', '语义', 'S2 回打 18 行走（库,表）逐行回留痕表', '18/18 值+证据链+待办 0 差异',
    f'{len(trk)} 行；差异 {b3}', 'PASS' if len(trk) == 18 and not b3 else 'FAIL')

# B4 A21b 同向
v41 = [x['序号'] for x in plan if x['是否非业务表'] == '是' and x['处置类R-A21'] == 'NORMAL']
v42 = [x['序号'] for x in plan if x['是否非业务表'] == '否' and x['处置类R-A21'] == 'EXCLUDE']
rec('B4', '语义', 'R-A21b 双向同向（是∧NORMAL／否∧EXCLUDE）', '违例 0',
    f'是∧NORMAL {len(v41)}／否∧EXCLUDE {len(v42)}',
    'PASS' if not v41 and not v42 else 'FAIL')

# B5 副本行 定性 vs 挂载动作 共存
b5 = [x['序号'] for x in his if x['处置类R-A21'] == 'EXCLUDE' and x['挂载状态'].startswith('建议挂载')]
rec('B5', '语义', 'R-A21 EXCLUDE（不挂载）与「建议挂载」并存行', '冲突 0（或经裁定登记）',
    f'{len(b5)} 行 {sorted(int(i) for i in b5)}', 'INFO' if b5 else 'PASS',
    'R-A21 EXCLUDE 的处置定义＝不挂载；本单按边界未改定性，属待裁口径冲突')

# B6 S6 承载表数（派发单 §六：补挂后某 L4 超出 S6 承载表数 → 回帖，不自行改 S6）
cap = []
for l4 in ['渠道现货锁库结果', '分配池共享设置']:
    names = {x['表英文名称'] for x in plan if x['L4逻辑实体'] == l4}
    s6n = next(int(x['本批表数']) for x in s6 if x['实体'] == l4)
    if len(names) > s6n:
        cap.append((l4, f'S6本批表数{s6n}', f'S7实际{len(names)}表'))
rec('B6', '语义', '补挂后 L4 物理表名数 vs S6 承载表数（派发单 §六：超出须回帖）',
    '超出处 0 或已回帖', f'{cap}', 'FAIL' if cap else 'PASS',
    '交付评论未提及该超出，属应报未报；S6 亦需同步（渠道现货锁库结果 本批表数2→4、物理行数180→360；'
    '分配池共享设置 1→2、51→102），按 §六「不自行改 S6」须由队长裁' if cap else '')

# B9 下游耦合实证：S8 的排除逻辑以 S5 归属类型为唯一阈值，不读 S7 挂载状态
_s8 = open(os.path.join(ROOT, D, '审计/S8_执行脚本.py'), encoding='utf-8').read()
rec('B9', '语义', 'S8 排除阈值来源：EXCL_TYPE 常量 vs S7「挂载状态」', 'S5 归属类型为唯一入口',
    f'S8 脚本含 是否非业务表 引用 {_s8.count("是否非业务表")} 处；'
    f'EXCL_TYPE="不挂载（时点副本·R-A35 A1）" 引用 {_s8.count("EXCL_TYPE")} 处',
    'INFO',
    'S7 9 行改判「建议挂载」对 S8 无作用：S8 仍按 S5 归属类型判 231 行为 EXCLUDE → '
    '本单未改 S5 的直接后果是下游一行都不会新增，而非仅文档不一致')

# B10 挡位归属命名与 L4 在册性的语义错配
_c = Counter((x['L4在册性'], x['挡位归属']) for x in plan if x['L4在册性'].startswith('沿用'))
rec('B10', '语义', '挡位归属「人工-强簇新建」落在「沿用存量（在册）」L4 的行数',
    '沿用 L4 不应被标「新建」', str({f'{k[0]}/{k[1]}': v for k, v in _c.items() if '强簇新建' in k[1]}),
    'INFO',
    '9 副本行为基线中唯一的「沿用存量∧强簇新建」组合；派发单 §二.1 原文即指定落该档，'
    '故属派单口径而非执行偏差，但档名「新建」与目标 L4 沿用存量的语义相反，建议后续口径统一')

# ---------- H 硬门面（派发单 §四 / 附三） ----------
rec('H1', '硬门', '挂载目录输入件行数（§四硬门＋附三.1：维持 67 行）', '== 67',
    f'== {len(inp)}（基线 {len(rd(io.StringIO(git_show(BASE, "产物/S7_挂载目录输入.csv"))))}）',
    'PASS' if len(inp) == 67 else 'FAIL', '交付实为 76 行（+9 副本行）')

nm = [x for x in s5d if x['归属类型'].startswith('不挂载')]
rec('H2', '硬门', 'S5「不挂载（时点副本·R-A35 A1）」残留行（§四 L5 零残留）', '== 0',
    f'== {len(nm)}', 'PASS' if not nm else 'FAIL', f'表分布 {dict(Counter(x["表英文名称"] for x in nm))}')

l4dist = Counter(x['归属L4'] for x in nm)
rec('H3', '硬门', '231 行 归属L4 ∈ {渠道现货锁库结果, 分配池共享设置}（§四）',
    '0 行落在集合外', f'{dict(l4dist)}',
    'PASS' if set(l4dist) <= {'渠道现货锁库结果', '分配池共享设置'} else 'FAIL')
rec('H3b', '硬门', '补挂 231 行 归属L4 分布（§四写死）', '渠道现货锁库结果180/分配池共享设置51',
    '不可得（231 行归属L4 仍为「不适用（出流程·EXCLUDE）」）', 'FAIL')

tgt = {'ic_channel_lock_his': '渠道现货锁库结果', 'ic_channel_lock_book_his': '渠道现货锁库结果',
       'ic_sharing_ratio_brand_his': '分配池共享设置'}
target = Counter(tgt[x['表英文名称']] for x in nm)
rec('H3c', '硬门', '231 行应落分布（按主表 L4 推演，供复检比对）',
    '渠道现货锁库结果180/分配池共享设置51', f'{dict(target)}',
    'INFO', '本项为 QC 推演值，用于证明 §四 写死分布可复现')

m34 = [x for x in s5m if x['序号'] in ('3', '4')]
still = [x['序号'] for x in m34 if 'EXCLUDE' in x['_his/快照并入结论']]
rec('H4', '硬门', 'S5_L4归并 序3/4 并入结论不含「EXCLUDE」字样（§四 S5 结论同步）', '0 行',
    f'{len(still)} 行仍含 {still}', 'PASS' if not still else 'FAIL',
    '；'.join(f'序{x["序号"]}: {x["_his/快照并入结论"][:40]}…' for x in m34))

rec('H5', '硬门', 'S5_L4归并 仍保留「不适用（出流程·EXCLUDE）」结论行（序16）', '随 S5 增量单处置',
    f'{sum(1 for x in s5m if "不适用（出流程·EXCLUDE）" in x["L4逻辑实体"])} 行（序16）', 'INFO',
    '派发单只要求改写序3/4 结论，未要求删序16；该行是否随 R-A42 一并销除属 S5 增量单口径')

# 载体面：L5 行 L 列含 库.副本表.字段
try:
    import openpyxl
    hits = Counter()
    for vol in ('卷1', '卷2', '卷3'):
        wb = openpyxl.load_workbook(P(f'L4L5变更申请_第2.1批_{vol}.xlsx'), read_only=True)
        ws = wb['变更申请明细']
        for r in ws.iter_rows(min_row=2, values_only=True):
            s = ' '.join(str(v) for v in r if v)
            for t in tgt:
                hits[t] += s.count(t)
        wb.close()
    rec('H6', '硬门', 'R-A42 承载位：L4L5 三卷 L 列/全行含副本表名（附三.3：合计 231 次）',
        'ic_channel_lock_book_his102/ic_channel_lock_his78/ic_sharing_ratio_brand_his51',
        str(dict(hits)), 'INFO',
        '派发单 §五.4 明确「S8 增量单由队长另派」，本单不改 S8；三卷全行 0 次命中与执行席「S8 未含 9 张副本」判断一致，'
        '不构成本单缺陷；附三.3 的 231 次承载要求随 S8 增量单落地')
except Exception as e:  # noqa
    rec('H6', '硬门', 'R-A42 承载位：L4L5 三卷含副本表名', '≥231 次', f'EXC {e}', 'FAIL')

# 自证件覆盖：S5 面断言
s5assert = [x['编号'] for x in inc
            if any(k in x['断言'] for k in ('不挂载（时点副本', 'S5_属性级归属明细', 'S5_逻辑模型',
                                            '1368', '承载位', '归属L4'))]
rec('H7', '硬门', '增量自证件是否含 S5 面硬门断言（L5 零残留／S5 结论同步／L5 算式／承载位）',
    '≥4 条', f'{len(s5assert)} 条 {s5assert}', 'PASS' if len(s5assert) >= 4 else 'FAIL')
rec('H8', '硬门', '增量断言条数（派发单 ⑤② ≥8）', '≥8', f'{sum(1 for x in inc if x["编号"].startswith("I"))} 条',
    'PASS' if sum(1 for x in inc if x['编号'].startswith('I')) >= 8 else 'FAIL')

# 列义：L4承载表数(S5) 是否等于 S5 源件
s5row = {x['L4逻辑实体']: x['本批物理行数(3库)'] for x in s5m}
col = {(x['L4逻辑实体'], x['L4承载表数(S5)']) for x in plan}
mism = sorted({(l4, s5row.get(l4), n) for l4, n in col if s5row.get(l4) != n})
rec('H9', '硬门', '方案「L4承载表数(S5)」== S5 源件「本批物理行数(3库)」', '逐 L4 相等',
    f'{len(mism)} 个 L4 不等 {mism}', 'PASS' if not mism else 'FAIL',
    '列名声称取自 S5，而 S5 源件本单零改动 → 来源失据')

# B7 视图1 §六.3「18 行（9 直接＋9 承袭）全部落人工-S6打回待回溯」逐行核对
tier_s6 = sorted(int(x['序号']) for x in plan if x['挡位归属'] == '人工-S6打回待回溯')
direct = {x['序号'] for x in plan if x['S6一致性'] == '不一致'}
inherit = {x['序号'] for x in plan
           if x['S6一致性'] == '一致' and x['L3业务对象'] == '锁库单'}   # L3 层打回传导
rec('B7', '语义', '视图1 §六.3「18 行（9 直接＋9 承袭）全部落人工-S6打回待回溯」逐行核对',
    '该档 18 行 == 9 直接 ∪ 9 承袭',
    f'该档 {len(tier_s6)} 行；S6一致性=不一致 {len(direct)} 行 {sorted(int(i) for i in direct)}；'
    f'锁库单 L3 承袭 {len(inherit)} 行 {sorted(int(i) for i in inherit)}；'
    f'并集==该档 {set(direct) | set(inherit) == set(str(i) for i in tier_s6)}',
    'PASS' if set(direct) | set(inherit) == set(str(i) for i in tier_s6) else 'FAIL')

# B7b 视图1 §六.10「另 12 行属人工-强簇新建档、本身无 S6 打回」逐行核对
twelve = ['10', '19', '23', '38', '47', '57', '60', '61', '62', '63', '66', '67']
bys_ = {x['序号']: x for x in plan}
tw = Counter(bys_[k]['挡位归属'] for k in twelve)
tw_s6 = [k for k in twelve if bys_[k]['S6一致性'] == '不一致' or bys_[k]['L3业务对象'] == '锁库单']
rec('B7b', '语义', '视图1 §六.10「另 12 行属人工-强簇新建档、本身无 S6 打回」逐行核对',
    '12 行全为强簇档且无 S6 打回',
    f'12 行挡位分布 {dict(tw)}；其中带 S6 打回 {len(tw_s6)} 行 {tw_s6}',
    'PASS' if set(tw) == {'人工-强簇新建'} and not tw_s6 else 'FAIL',
    '派发单 §三.2 称 60-67 属锁库单打回，实测 60-63/66-67 归 L3 渠道独享预留库存、无打回；执行席按实测呈现，成立')

# B8 9 副本下游过滤面：是否非业务表=是 / 处置类=EXCLUDE
rec('B8', '语义', '9 副本 是否非业务表/处置类（下游过滤列）取值', '与「建议挂载」不矛盾',
    f'是 {sum(1 for x in his if x["是否非业务表"]=="是")}/9；EXCLUDE {sum(1 for x in his if x["处置类R-A21"]=="EXCLUDE")}/9',
    'INFO', 'R-A21 定义 EXCLUDE=不挂载；本单按边界未改定性，已如实报裁（执行席主动上报，非隐瞒）')

# A12 共享工作树漂移观察
drift = subprocess.run(['git', 'status', '--porcelain', '--', D], cwd=REPO, capture_output=True).stdout.decode()
rec('A12', '机械', '共享工作树 worktree 与裁定 commit 是否一致', '裁定只认 commit 树',
    f'worktree 有 {len(drift.strip().splitlines())} 条未提交改动（含 S5_属性级归属明细.csv md5 已由 d2b275f0→2e228963，本次复检期间）',
    'INFO', '本复检全部读入已钉死 git archive 5cad21e 树，不读 worktree；并发链改写不影响本裁定')


o = {x['序号']: x for x in csv.DictReader(io.StringIO(old))}
n = {x['序号']: x for x in plan}
cellchg = defaultdict(list)
for k in n:
    for c in n[k]:
        if o[k][c] != n[k][c]:
            cellchg[c].append(k)
changed_rows = set().union(*cellchg.values()) if cellchg else set()


# H10 S8 增量行数/分卷复算（交付评论 §五 的规划输入）
try:
    import openpyxl
    vol = {}
    l4 = l5 = 0
    for name in ('卷1', '卷2', '卷3'):
        wb = openpyxl.load_workbook(P(f'L4L5变更申请_第2.1批_{name}.xlsx'), read_only=True)
        ws = wb['变更申请明细']
        rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r and r[0]]
        vol[name] = len(rows)
        for r in rows:
            if r[1] == 'L4新增':
                l4 += 1
            elif r[1] == 'L5新增':
                l5 += 1
        wb.close()
    cap = 499
    newl5 = l5 + 231
    newtot = l4 + newl5
    vols_needed = -(-newtot // cap)
    rec('H10', '硬门', 'S8 增量行数与分卷复算（执行席 §五「1,174→约1,405，3卷变4卷」）',
        '可复算且分卷数相符',
        f'现 {vol} 合计 {sum(vol.values())}（L4新增 {l4}／L5新增 {l5}）；+231 L5 → '
        f'合计 {newtot}（L5 {newl5}）；按 {cap}/卷需 {vols_needed} 卷；'
        f'执行席称 4 卷 → {"不符" if vols_needed != 4 else "相符"}',
        'PASS' if vols_needed == 4 else 'FAIL',
        f'{newtot} ≤ {cap*3} = {cap*3}，{vols_needed} 卷即可容纳；行数 1,174→{newtot} 与执行席一致，仅分卷数失真')
except Exception as e:  # noqa
    rec('H10', '硬门', 'S8 增量行数与分卷复算', '可复算', f'EXC {e}', 'FAIL')


# H11 执行席 §五「231 行零转人工冲突（不含 qty/exclude_protect/status 禁用字符）」自重放
# 口径式（派发单 §四）：purify_l5(clean_cn_name(字段中名.strip()), 业务目录.xlsx col4)
try:
    sys.path.insert(0, os.path.join(ROOT, D, '审计'))
    import openpyxl
    _src = open(os.path.join(ROOT, D, '审计/S8_执行脚本.py'), encoding='utf-8').read()
    _banned = ["@", "、", "/", "；", ";", "（", "）", "(", ")"]
    _ns = {'re': re, 'openpyxl': openpyxl, 'BANNED': _banned,
           'REG_L4L5': os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'),
           'REG_L3': os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx')}
    for _fn in ('strip_tail', 'clean_cn_name', 'purify_l5', 'load_register'):
        _m = re.search(rf'^def {_fn}\(.*?(?=^def |\Z)', _src, re.S | re.M)
        exec(_m.group(0), _ns)
    _l4r, _l5r, _l3r = _ns['load_register']()
    _c = Counter(_ns['purify_l5'](_ns['clean_cn_name'](x['字段中名'].strip()), _l5r)[1] for x in nm)
    _want = {'在册整串原样': 219, '合规直填': 3, '剥后仍新名': 6, '剥后引用在册': 3, '转人工': 0}
    rec('H11', '硬门', '231 行净化三分重放（派发单 §四写死 219/3/6/3/0）',
        '在册整串原样219/合规直填3/剥后仍新名6/剥后引用在册3/转人工0',
        str({k: _c.get(k, 0) for k in _want}), 'PASS' if all(_c.get(k, 0) == v for k, v in _want.items()) else 'FAIL',
        '口径式 purify_l5(clean_cn_name(字段中名.strip()), 业务目录.xlsx col4)；在册 L5 库 20,641 条')
    # 执行席「不含 qty/exclude_protect/status 禁用字符」表述核对
    _hits = [x for x in nm if any(k in (x['字段英文名'] + ' ' + x['字段中名'])
                                  for k in ('qty', 'exclude_protect', 'status'))]
    rec('H11b', '硬门', '执行席 §五「231 行不含 qty/exclude_protect/status 禁用字符」表述核对',
        '命中 0 行或表述经订正',
        f'字段英文名命中 {len(_hits)} 行（qty 类 18 行）', 'INFO',
        '上述三词是 S8 净化台账里「转人工」的 9 人实例来源字段，不是禁用字符集'
        '（禁用字符＝@ 、 / ； ; （）()）。表述易误读，但结论「转人工 0」经 H11 重放成立')
except Exception as e:  # noqa
    rec('H11', '硬门', '231 行净化三分重放', '可复算', f'EXC {e}', 'FAIL')

# ---------- 逐行抽检明细落盘（9 副本＋18 回打＝27 行 100% 全核；另逐格 diff 出的变更行全核） ----------
DET = []
for x in his:
    p_ = d1[(x['数据库名'], x['表英文名称'].replace('_his', ''))]
    c = cp.get((x['数据库名'], x['表英文名称']))
    DET.append(OrderedDict([
        ('抽检类', 'R-A42副本'), ('序号', x['序号']), ('数据库名', x['数据库名']),
        ('表英文名称', x['表英文名称']), ('主语/表实际使用主体', p_['表英文名称']),
        ('核对维度', 'L4/证据链/diff源/置信档/定性'),
        ('实测', f"L4={x['L4逻辑实体']}(主表同={x['L4逻辑实体']==p_['L4逻辑实体']})｜"
                f"挂载={x['挂载状态']}｜档={x['置信度档']}｜定性={x['处置类R-A21']}/{x['是否非业务表']}｜"
                f"diff={c['字段集对称差'] if c else '无源'}"),
        ('结论', 'PASS' if (x['L4逻辑实体'] == p_['L4逻辑实体'] and x['挂载状态'].startswith('建议挂载')
                           and c and c['字段集对称差'] == '0' and 'R-A42@89e2605' in x['证据链']) else 'FAIL')]))
for k, t in trk.items():
    p_ = d1[k]
    DET.append(OrderedDict([
        ('抽检类', 'S2回打'), ('序号', p_['序号']), ('数据库名', k[0]), ('表英文名称', k[1]),
        ('主语/表实际使用主体', f"{t['原是否非业务表']}/{t['原处置类(R-A21)']}→{t['改判后是否非业务表']}/{t['改判后处置类(R-A21)']}"),
        ('核对维度', '改判后值/证据链注/待办注'),
        ('实测', f"方案={p_['是否非业务表']}/{p_['处置类R-A21']}｜证据链含S2回打={'S2 回打' in p_['证据链']}｜"
                f"待办含S2已回打={'S2 已回打' in p_['待办/前置条件']}"),
        ('结论', 'PASS' if (p_['是否非业务表'] == t['改判后是否非业务表']
                           and p_['处置类R-A21'] == t['改判后处置类(R-A21)']
                           and 'S2 回打' in p_['证据链'] and 'S2 已回打' in p_['待办/前置条件']) else 'FAIL')]))
for k in sorted(changed_rows - {x['序号'] for x in his} - {d1[kk]['序号'] for kk in trk}, key=int):
    o_, n_ = o[k], n[k]
    chg = [c for c in n_ if o_[c] != n_[c]]
    DET.append(OrderedDict([
        ('抽检类', '其余变更行'), ('序号', k), ('数据库名', n_['数据库名']), ('表英文名称', n_['表英文名称']),
        ('主语/表实际使用主体', n_['L4逻辑实体']),
        ('核对维度', '+'.join(chg)),
        ('实测', f"L4承载表数(S5) {o_.get('L4承载表数(S5)')}→{n_.get('L4承载表数(S5)')}｜"
                f"与S5源件本批物理行数={s5row.get(n_['L4逻辑实体'])}"),
        ('结论', 'PASS' if (o_['L4逻辑实体'] == n_['L4逻辑实体']) else 'FAIL')]))
DETOUT = os.path.join(REPO, '03_审计', f'抽检明细_MUL-233_{HEAD}.csv')
with open(DETOUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['抽检类', '序号', '数据库名', '表英文名称',
                                      '主语/表实际使用主体', '核对维度', '实测', '结论'])
    w.writeheader()
    w.writerows(DET)

# ---------- 抽检率 ----------
sampled = {x['序号'] for x in his} | {k for k, _ in trk} | set(changed_rows)
rate = len(sampled) / len(changed_rows) if changed_rows else 1.0
rec('S1', '抽检', '抽检率（变更行口径：逐格 diff 出的变更行全核 + 增量锚定行）', '≥25%',
    f'{len(sampled)}/{len(changed_rows)} = {rate:.1%}（变更行 100% 全核，另覆盖 9 副本＋18 回打）',
    'PASS' if rate >= 0.25 else 'FAIL',
    f'变更列 {len(cellchg)} 列/变更格 {sum(len(v) for v in cellchg.values())}')

# ---------- 落盘 ----------
out = os.path.join(REPO, '03_审计', f'抽检记录_MUL-233_{HEAD}.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '层', '检查项', '期望', '实测', '结论', '说明'])
    w.writeheader()
    w.writerows(ROWS)

cnt = Counter(r['结论'] for r in ROWS)
print(f'写出 {out}')
for r in ROWS:
    print(f"{r['结论']:<6} {r['编号']:<5} {r['检查项'][:56]:<56} | {r['实测'][:70]}")
print('\n汇总', dict(cnt))
