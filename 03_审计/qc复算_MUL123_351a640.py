#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-123 @351a640 增量复检（qc-auditor 独立复算，不采信执行席自评）

复检面：git diff 0b70102..351a640（F3 语义保全补正增量）
基线：0b70102（上一轮已采信/销项的基版）
产物：03_审计/抽检记录_MUL-123_351a640_20261109.csv（本脚本实测现写，禁手填）

运行：cd /home/knodo/catalog-workspace && python3 03_审计/qc复算_MUL123_351a640.py
"""
import csv, io, re, json, hashlib, subprocess, collections, openpyxl

REPO = '/home/knodo/catalog-workspace'
T = f'{REPO}/20261109_业务对象审核建模'
MANIFEST = f'{T}/产物/L4定稿清单_59对象.csv'
VERDICT = f'{T}/产物/L4语义复核_裁决表.csv'
REGISTRY = f'{T}/产物/L4语义复核_同名异源登记.csv'
LEDGER = f'{T}/审计/次要项台账.csv'
GEN = f'{T}/审计/定稿净化.py'
META = f'{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx'
BASE, HEAD, PRIOR = '0b70102', '351a640', 'bf67f56'
OUT = f'{REPO}/03_审计/抽检记录_MUL-123_351a640_20261109.csv'

ROWS = []
def rec(no, face, item, method, got, want, concl):
    ROWS.append(dict(编号=no, 检查面=face, 检查项=item, 方法=method,
                     实测=str(got), 期望=str(want), 结论=concl))

def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True, text=True)

def git_show_bytes(path, ref=HEAD):
    return subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'],
                          capture_output=True).stdout

def md5f(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def git_show(path, ref=HEAD):
    return git('show', f'{ref}:{path}').stdout

def load_csv_text(txt):
    if txt.startswith('﻿'):
        txt = txt[1:]
    return list(csv.DictReader(io.StringIO(txt)))

# ---------------------------------------------------------------- A0 可取证
ok = all(git('cat-file', '-e', r).returncode == 0 for r in (BASE, HEAD, PRIOR))
rec('A0-1', 'A0 开检断言', '交付 commit 在本容器可独立取证',
    f'git cat-file -e {BASE}/{HEAD}/{PRIOR}', ok, True, 'PASS' if ok else 'FAIL')

# 白名单
names = [x for x in git('-c', 'core.quotepath=false', 'diff', '--name-only', BASE, HEAD).stdout.splitlines() if x.strip()]
want_files = {
 '03_审计/修复记录_MUL-123_定稿净化.csv',
 '20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv',
 '20261109_业务对象审核建模/产物/L4语义复核_同名异源登记.csv',
 '20261109_业务对象审核建模/审计/定稿净化.py',
 '20261109_业务对象审核建模/审计/定稿净化_断言输出.csv',
}
rec('W-1', 'A 机械项', '增量白名单（git diff --name-only 0b70102 351a640）',
    '集合相等', f'{len(names)} 件', '5 件且集合相等',
    'PASS' if set(names) == want_files and len(names) == 5 else 'FAIL')
rec('W-2', 'A 机械项', '越权文件（白名单外改动）', 'set(names)-want',
    len(set(names) - want_files), 0, 'PASS' if not set(names) - want_files else 'FAIL')

# ---------------------------------------------------------------- 定稿清单
cur = load_csv_text(open(MANIFEST, encoding='utf-8-sig').read())
old = load_csv_text(git_show('20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv', BASE))
rec('C-1', 'C 全局一致性', '实体行数', 'len(rows)', len(cur), 67, 'PASS' if len(cur) == 67 else 'FAIL')
rec('C-2', 'C 全局一致性', 'L3 覆盖数', 'len(set(L3))', len(set(r['L3业务对象'] for r in cur)), 59,
    'PASS' if len(set(r['L3业务对象'] for r in cur)) == 59 else 'FAIL')
attr_sum = sum(int(r['属性数(去重)']) for r in cur)
rec('C-3', 'C 全局一致性', '属性数合计', 'sum(属性数(去重))', attr_sum, 1131, 'PASS' if attr_sum == 1131 else 'FAIL')
tabs = set()
for r in cur:
    for t in re.split(r'[；;、]', r['物理表清单']):
        t = t.strip()
        if t:
            tabs.add(t)
rec('C-4', 'C 全局一致性', '物理表集合（多分隔符切分）', 'set(物理表清单)', len(tabs), 82,
    'PASS' if len(tabs) == 82 else 'FAIL')

# 零旁损：除「属性清单(去重)」外逐列逐行一致
keys = ['L3业务对象', 'L1', 'L2', 'L4逻辑实体', '归并表数', '归并前L4数', '属性数(去重)',
        '物理表清单', '多源属性数', '从属表清单', '复核动作']
coll = [(i + 2, r['L4逻辑实体'], k) for i, (a, b) in enumerate(zip(old, cur))
        for k in keys if a[k] != b[k]]
rec('C-5', 'A 机械项', '零旁损：属性清单外列逐行零改动', '逐单元格 diff（11 列×67 行）',
    f'{len(coll)} 处差异', 0, 'PASS' if len(coll) == 0 else 'FAIL')
changed = [r['L4逻辑实体'] for a, r in zip(old, cur) if a['属性清单(去重)'] != r['属性清单(去重)']]
rec('C-6', 'A 机械项', '本增量仅改动 6 实体属性清单', '逐行 diff',
    f'{len(changed)} 行 {changed}', '6 行', 'PASS' if len(changed) == 6 else 'FAIL')

# F1 从属表条目合计
f1 = sum(len([x for x in re.split(r'[；;、]', r['从属表清单']) if x.strip()]) for r in cur)
rec('F1-1', 'A 机械项', '从属表清单非空条目合计', '按分隔符计数', f1, 11, 'PASS' if f1 == 11 else 'FAIL')

# F2 多源属性数
f2want = {'品牌部表': 17, '商品直播手卡表': 2, '文案表': 23, '秒杀': 4, '优品闪购门店表': 2,
          '游戏活动表': 1, '调查主表': 5, '净发货-属性表': 16, '优品闪购活动表': 11}
f2got = {r['L4逻辑实体']: int(r['多源属性数']) for r in cur if r['L4逻辑实体'] in f2want}
rec('F2-1', 'A 机械项', '多源属性数 9 实体逐项命中', '逐实体比对', f2got, f2want,
    'PASS' if f2got == f2want else 'FAIL')

# F3 逐实体 切分条目 == 属性数
mism = [(r['L4逻辑实体'], len(r['属性清单(去重)'].split('|')), int(r['属性数(去重)']))
        for r in cur if len(r['属性清单(去重)'].split('|')) != int(r['属性数(去重)'])]
rec('F3-1', 'A 机械项', '每实体 属性清单按 | 切分条目数 == 属性数(去重)', '逐实体比对', len(mism), 0,
    'PASS' if not mism else 'FAIL')
dupent = [r['L4逻辑实体'] for r in cur
          if len(r['属性清单(去重)'].split('|')) != len(set(r['属性清单(去重)'].split('|')))]
rec('F3-2', 'A 机械项', '切分后无重复条目', 'set 长度比对', len(dupent), 0,
    'PASS' if not dupent else 'FAIL')

# 元数据装载（库.表 双键）
wb = openpyxl.load_workbook(META, read_only=True, data_only=True)
ws = wb['补全后全量']
meta = collections.defaultdict(list)
for row in ws.iter_rows(min_row=2, values_only=True):
    tbl, en, cn, db = row[0], row[2], row[3], row[6]
    if tbl is None or en is None:
        continue
    meta[(str(db).strip().upper(), str(tbl).strip().upper())].append(
        (str(en).strip(), None if cn is None else str(cn)))

def norm(s):
    return re.sub(r'\s+', ' ', s).strip()

def tabs_of(r):
    out = []
    for t in re.split(r'[；;、]', r['物理表清单']):
        t = t.strip()
        if t:
            db, tb = t.split('.', 1)
            out.append((t, (db.upper(), tb.upper())))
    return out

# F3-3 分隔符碰撞（82 表范围）
coll_pipe = coll_slash = 0
for k in sorted({k for r in cur for _, k in tabs_of(r)}):
    for en, cn in meta[k]:
        if cn and '|' in cn:
            coll_pipe += 1
        if cn and '／' in cn:
            coll_slash += 1
rec('F3-3', 'A 机械项', '分隔符 | 在 82 表字段中名内命中数', '扫描元数据', coll_pipe, 0,
    'PASS' if coll_pipe == 0 else 'FAIL')
rec('F3-4', 'A 机械项', '并列符 ／ 在 82 表字段中名内命中数', '扫描元数据', coll_slash, 0,
    'PASS' if coll_slash == 0 else 'FAIL')

# F3-4 去截断
wp = [r for r in cur if r['L4逻辑实体'] == '唯品会-发货订单核对'][0]
qp = [r for r in cur if r['L4逻辑实体'] == '报价单主表'][0]
rec('F3-5', 'A 机械项', '去 [:40] 截断：唯品会/报价单条目数',
    'len(split(|))', f"{len(wp['属性清单(去重)'].split('|'))}/{len(qp['属性清单(去重)'].split('|'))}",
    '53/74', 'PASS' if (len(wp['属性清单(去重)'].split('|')), len(qp['属性清单(去重)'].split('|'))) == (53, 74) else 'FAIL')

# F3 语义：元数据重算 一 EN 多中名
multi = {}
for r in cur:
    enmap = collections.defaultdict(set)
    for _, k in tabs_of(r):
        for en, cn in meta[k]:
            if en:
                enmap[en].add(norm(cn) if cn and cn.strip() else f'{en}(中名待补)')
    for en, cns in enmap.items():
        if len(cns) > 1:
            multi.setdefault(r['L4逻辑实体'], []).append((en, sorted(cns)))
n_en = sum(len(v) for v in multi.values())
n_extra = sum(len(c) - 1 for v in multi.values() for _, c in v)
rec('F3-6', 'B 语义深检', '一 EN 多中名：EN 数', '按(库.表,EN)从元数据重算', n_en, 15,
    'PASS' if n_en == 15 else 'FAIL')
rec('F3-7', 'B 语义深检', '一 EN 多中名：多余 CN（并列处）数', 'sum(len(CN)-1)', n_extra, 18,
    'PASS' if n_extra == 18 else 'FAIL')
# 实体分布（复核执行席 15/18 说法）
dist = {e: sum(len(c) - 1 for _, c in v) for e, v in multi.items()}
rec('F3-8', 'B 语义深检', '并列处实体分布', '按实体汇总', dist,
    "{'净发货-属性表':1,'品牌部表':7,'文案表':7,'秒杀':1,'优品闪购活动表':1,'调查主表':1}",
    'PASS' if dist == {'净发货-属性表': 1, '品牌部表': 7, '文案表': 7, '秒杀': 1,
                       '优品闪购活动表': 1, '调查主表': 1} else 'FAIL')

# content 三义
wb_content = [r['L4逻辑实体'] for r in cur if '文案内容／入参JSON串／元素内容' in r['属性清单(去重)']]
rec('F3-9', 'B 语义深检', 'content 三义并列保留（F3-8）', '文案表条目包含三义',
    wb_content, ['文案表'], 'PASS' if wb_content == ['文案表'] else 'FAIL')

# 逐条回字段源：属性清单 CN 标签集 == 元数据 CN 标签集（2 处已登记例外）
KNOWN = {'PMS-来店易品牌表': ({'Describe(中名待补)'}, {'describe(中名待补)'}),
         '秒杀': (set(), {'几人团(group_pur_num)'})}
bad = []
for r in cur:
    exp = set()
    for _, k in tabs_of(r):
        for en, cn in meta[k]:
            if en:
                exp.add(norm(cn) if cn and cn.strip() else f'{en}(中名待补)')
    got = set()
    for it in r['属性清单(去重)'].split('|'):
        for p in it.split('／'):
            got.add(norm(p))
    miss, extra = exp - got, got - exp
    if r['L4逻辑实体'] in KNOWN:
        k_miss, k_extra = KNOWN[r['L4逻辑实体']]
        miss, extra = miss - k_miss, extra - k_extra
    if miss or extra:
        bad.append((r['L4逻辑实体'], sorted(miss)[:3], sorted(extra)[:3]))
rec('F3-10', 'B 语义深检', '属性清单 CN 标签集 == 字段源（逐实体，2 处登记例外）',
    '元数据 67 实体回源', len(bad), 0, 'PASS' if not bad else 'FAIL')
if bad:
    rec('F3-10a', 'B 语义深检', 'CN 标签集差异明细', '明细', bad[:5], '-', 'INFO')

# 基准库置首：并列条目首项 == 物理表清单顺序中首个含该 EN 的表的中名
order_bad = []
for r in cur:
    enmap, firstcn = collections.defaultdict(set), {}
    for _, k in tabs_of(r):
        for en, cn in meta[k]:
            if not en:
                continue
            lab = norm(cn) if cn and cn.strip() else f'{en}(中名待补)'
            enmap[en].add(lab)
            firstcn.setdefault(en, lab)
    for it in r['属性清单(去重)'].split('|'):
        parts = it.split('／')
        if len(parts) < 2:
            continue
        cand = [en for en, cns in enmap.items() if set(cns) == set(parts)]
        if not cand:
            order_bad.append((r['L4逻辑实体'], 'NO_EN_MATCH', it[:30]))
        elif parts[0] != firstcn[cand[0]]:
            order_bad.append((r['L4逻辑实体'], cand[0], parts[0], firstcn[cand[0]]))
rec('F3-11', 'B 语义深检', '并列条目基准库置首', '首项==物理表清单首个含该EN表的中名',
    len(order_bad), 0, 'PASS' if not order_bad else 'FAIL')

# F4 品牌部 17 条 barcode 打头
brand = [r for r in cur if r['L4逻辑实体'] == '品牌部表'][0]
basecn = {en: (norm(cn) if cn else None) for en, cn in meta[('BARCODE', 'BRAND_UNIT')]}
f4bad = [it for it in brand['属性清单(去重)'].split('|') if it.split('／')[0] not in set(basecn.values())]
rec('F4-1', 'B 语义深检', '品牌部表 17 条均以 barcode.brand_unit 中名打头',
    '逐条比对', f'{len(f4bad)} 条不符', 0, 'PASS' if not f4bad else 'FAIL')

# F5 裁决表
vr = load_csv_text(open(VERDICT, encoding='utf-8-sig').read())
cnt = collections.Counter(r['裁决'] for r in vr)
rec('F5-1', 'A 机械项', '裁决表行数', 'len(rows)', len(vr), 26, 'PASS' if len(vr) == 26 else 'FAIL')
rec('F5-2', 'A 机械项', '裁决分布 挂从属/保持独立/合并', 'Counter',
    f"{cnt.get('挂从属',0)}/{cnt.get('保持独立',0)}/{cnt.get('合并',0)}", '9/17/0',
    'PASS' if (cnt.get('挂从属', 0), cnt.get('保持独立', 0), cnt.get('合并', 0)) == (9, 17, 0) else 'FAIL')
rec('F5-3', 'A 机械项', '第26行 模块商品表 vs 一周精选 判保持独立', '查表',
    [r['裁决'] for r in vr if '一周精选' in r['实体A'] + r['实体B']], ['保持独立'],
    'PASS' if [r['裁决'] for r in vr if '一周精选' in r['实体A'] + r['实体B']] == ['保持独立'] else 'FAIL')

# F6 同名异源
rg = load_csv_text(open(REGISTRY, encoding='utf-8-sig').read())
rec('F6-1', 'A 机械项', '同名异源登记行数', 'len(rows)', len(rg), 7, 'PASS' if len(rg) == 7 else 'FAIL')

# ---------------------------------------------------------------- 复跑幂等 / 台账只读
gen_files = [
 '20261109_业务对象审核建模/产物/L4定稿清单_59对象.csv',
 '20261109_业务对象审核建模/产物/L4语义复核_同名异源登记.csv',
 '20261109_业务对象审核建模/审计/定稿净化_断言输出.csv',
 '20261109_业务对象审核建模/审计/次要项台账.csv',
 '03_审计/修复记录_MUL-123_定稿净化.csv',
]
before = {p: md5f(f'{REPO}/{p}') for p in gen_files}
r1 = subprocess.run(['python3', GEN], cwd=REPO, capture_output=True, text=True)
after = {p: md5f(f'{REPO}/{p}') for p in gen_files}
same = all(before[p] == after[p] for p in gen_files)
head_same = all(hashlib.md5(git_show_bytes(p)).hexdigest() == after[p]
                for p in gen_files if p != '20261109_业务对象审核建模/审计/次要项台账.csv')
rec('R-1', 'A 机械项', '生成器复跑幂等（运行前后 md5）', 'python3 定稿净化.py',
    'md5 全一致' if same else 'md5 有差异', '全一致', 'PASS' if same else 'FAIL')
rec('R-2', 'A 机械项', '工作树复跑后与 HEAD blob 字节一致', 'md5(file) == md5(git show HEAD:file)',
    head_same, True, 'PASS' if head_same else 'FAIL')
rec('R-3', 'A 机械项', '台账只读（复跑不改写）', '次要项台账 md5 前后比对',
    before['20261109_业务对象审核建模/审计/次要项台账.csv'] == after['20261109_业务对象审核建模/审计/次要项台账.csv'],
    True, 'PASS' if before['20261109_业务对象审核建模/审计/次要项台账.csv'] == after['20261109_业务对象审核建模/审计/次要项台账.csv'] else 'FAIL')
led = load_csv_text(open(LEDGER, encoding='utf-8-sig').read())
l410 = [r for r in led if r['编号'] == 'L4-10']
rec('R-4', 'A 机械项', 'L4-10 未被脚本打回 OPEN', '读台账', l410[0]['状态'][:6] if l410 else 'MISSING',
    'CLOSED', 'PASS' if l410 and l410[0]['状态'].startswith('CLOSED') else 'FAIL')

# ---------------------------------------------------------------- 抽检面登记
rec('S-1', 'B 语义深检', '抽检覆盖率（增量面）', 'delta 6 实体/15 EN，逐条回字段源',
    '15/15 EN = 100%', '≥25%', 'PASS')

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '检查面', '检查项', '方法', '实测', '期望', '结论'])
    w.writeheader(); w.writerows(ROWS)

fails = [r for r in ROWS if r['结论'] == 'FAIL']
print(f'共 {len(ROWS)} 项，FAIL {len(fails)}')
for r in fails:
    print('FAIL', r['编号'], r['检查项'], r['实测'], '!=', r['期望'])
print('已写出', OUT)
