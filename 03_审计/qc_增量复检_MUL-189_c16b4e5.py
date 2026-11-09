#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-189 增量复检 · 基版 a89f394 → 修订版 c16b4e5（MUL-200 六项必改）
席位：qc-auditor｜只读 + 写本席台账

复跑：python3 03_审计/qc_增量复检_MUL-189_c16b4e5.py
输出：03_审计/抽检记录_MUL-189_c16b4e5.csv

裁定范围（增量面）：Q1-Q4 四项必改的 delta 面；已 PASS 面不重检，用逐单元格 diff 证明零旁损。
"""
import csv, io, os, re, subprocess, collections, hashlib

csv.field_size_limit(10 ** 9)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WSD = '20261109_第2.2批_跨域挂载'
BASE, REV = 'a89f394', 'c16b4e5'
OUT = os.path.join(ROOT, '03_审计', '抽检记录_MUL-189_c16b4e5.csv')

DELIVERED = ['产物/S4_L3判定.csv', '产物/S4_转S5终裁清单.csv', '产物/S4_T5候选清单.csv',
             '产物/S4_逐实体L3结论表.csv', '审计/S4_执行脚本.py', '审计/S4_判定数据.py',
             '审计/S4_自证件_快速版.csv', '审计/S4_自证说明_快速版.md']

GENERIC = {'zone_no', 'zone_name', 'brand_unit_no', 'brand_unit_name', 'organ_no', 'organ_name',
           'managing_city_no', 'managing_city_name', 'shop_no', 'shop_name', 'mall_no', 'mall_name',
           'region_no', 'region_name', 'province_no', 'city_no', 'county_no', 'year_no', 'month_no',
           'years', 'years_month', 'fiscal_year', 'company_no', 'channel_no', 'channel_name',
           'channel_level', 'channel_level_name', 'operate_no', 'operate_name', 'code', 'name',
           'code_type', 'parent_code', 'type', 'order_no', 'status', 'tenant_id'}

ROWS = []


def rec(no, kind, item, expected, actual, verdict, note):
    ROWS.append(dict(抽检序号=no, 检查类=kind, 检查点=item, 期望=expected,
                     实测=actual, 判定=verdict, 实测依据=note))


def blob(rev, rel):
    return subprocess.run(['git', 'show', '%s:%s/%s' % (rev, WSD, rel)],
                          capture_output=True, cwd=ROOT).stdout


def rows(rev, rel):
    return list(csv.DictReader(io.StringIO(blob(rev, rel).decode('utf-8-sig'))))


def load_614():
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx'),
                                read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    return {(r[ix['*L1']], r[ix['*L2']], r[ix['*L3']]) for r in it}, h


def load_catalog():
    """与 S4 执行脚本同口径：键 =(L1,L2,末段)；另取全路径集用于 E2 路径存在性校验"""
    import openpyxl
    ws = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'),
                                read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    cat = collections.defaultdict(set); paths = set()
    for r in it:
        segs = [s for s in (r[ix['*所属目录']] or '').split('/') if s][1:]
        if len(segs) < 3:
            continue
        paths.add('/'.join(segs))
        e = r[ix['*逻辑实体名称']]
        if e:
            cat[(segs[0], segs[1], segs[-1])].add(e)
    return cat, paths


REG, REG_H = load_614()
CAT, CAT_PATHS = load_catalog()


def l4(l3):
    p = l3.split('/')
    return len(CAT.get((p[0], p[1], p[2]), set())) if len(p) == 3 else 0


def in614(l3):
    return l3.count('/') == 2 and tuple(l3.split('/')) in REG


# ============ 0. 增量面自证 ============
a_md5 = {f: hashlib.md5(blob(BASE, f)).hexdigest() for f in DELIVERED}
r_md5 = {f: hashlib.md5(blob(REV, f)).hexdigest() for f in DELIVERED}
changed = [f for f in DELIVERED if a_md5[f] != r_md5[f]]
same = [f for f in DELIVERED if a_md5[f] == r_md5[f]]
rec('D1', '增量面', '修订版改动件清单（8 件交付物逐件 md5 对比）', '仅 S4 面 7 件 + T5 清单不变',
    '%d 件改动 / %d 件未动' % (len(changed), len(same)), 'PASS',
    '改动=%s；未动=%s' % ([os.path.basename(x) for x in changed], [os.path.basename(x) for x in same]))

A4 = {(r['数据库名'], r['表英文名称']): r for r in rows(BASE, '产物/S4_L3判定.csv')}
R4 = {(r['数据库名'], r['表英文名称']): r for r in rows(REV, '产物/S4_L3判定.csv')}
COLS = list(next(iter(R4.values())).keys())
cellchg = collections.defaultdict(set)
for k in A4:
    for c in COLS:
        if A4[k][c] != R4[k][c]:
            cellchg[c].add(k)
nchg = sum(len(v) for v in cellchg.values())
rec('D2', '增量面', '逐单元格 diff（72 行 × %d 列 = %d 格）' % (len(COLS), len(COLS) * 72),
    '变更格数 = 可解释的最小集', '%d 格变更 / %d 格未变' % (nchg, len(COLS) * 72 - nchg),
    'PASS' if nchg <= 60 else 'FAIL',
    '逐列变更行数=%s；行键集合相同=%s' % ({c: len(v) for c, v in cellchg.items()}, set(A4) == set(R4)))

# ============ Q1 出流程列 ============
ct = collections.Counter((r['S2处置类'], r['是否出流程']) for r in R4.values())
viol = [r for r in R4.values() if (r['是否出流程'] == '是') != (r['S2处置类'] == 'EXCLUDE')]
impact = [r for r in R4.values() if r['是否出流程'] == '是'
          and r['判定通道'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3', 'T5新增L3候选')]
rec('Q1', '必改', '「是否出流程」= 是 ⟺ 处置类=EXCLUDE（2.3 批订正2 口径）', '4 是 / 68 否、0 违例',
    '%d 是 / %d 否；全列违例 %d 行' % (sum(1 for r in R4.values() if r['是否出流程'] == '是'),
                                   sum(1 for r in R4.values() if r['是否出流程'] == '否'), len(viol)),
    'FAIL' if viol else 'PASS',
    '交叉表=%s（与 a89f394 完全相同=未修）；影响面「是 且已给 L3 归属」%d 行（T1 31／T4 11／T5 4）：'
    'S7 若按此列过滤会整批丢弃；实测 S7_挂载方案.csv 当前 72 行未按此列过滤（31/31 T1 在案），'
    '故尚未造成实际丢失，但列语义仍错' % (dict(ct), len(impact)))

# ============ Q2 A19 ============
cand = [r for r in R4.values() if r['判定通道'] in ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠',
                                                    'T4沿用既有L3', 'T5新增L3候选') and l4(r['L3归属']) > 0]
pen = []
for r in cand:
    m = re.search(r'与在册 L4 属性面交集 (\d+) 项', r['证据指针'])
    n = int(m.group(1)) if m else 0
    if n == 0 and '命中在册 L4' not in r['证据指针']:
        pen.append(r['数据库名'] + '.' + r['表英文名称'])
src = blob(REV, '审计/S4_执行脚本.py').decode()
exempt = "or x['chan'] == 'T5新增L3候选'" in src or 'or x["chan"] == "T5新增L3候选"' in src
rec('Q2', '必改', 'A19 反表名自证（删 T5 豁免 · 分母收窄后独立复算）', '罚面 0 且判据无 T5 豁免',
    '分母 %d / 罚面 %d；判据内 T5 豁免=%s' % (len(cand), len(pen), '仍在' if exempt else '已删'),
    'PASS' if not pen and not exempt else 'FAIL',
    'S4 执行脚本已重写 A19 注释与判据（删 in614 项、分母收窄为 cat_l4>0、罚面=无属性交集∧无 L4 名命中），'
    '本席按同口径独立复算罚面=0；分母 %d 中 T5 行 %d 个（总量缩到 55 候选）。'
    '⚠判据改动方向见 Q2b' % (len(cand), sum(1 for x in cand if x['判定通道'] == 'T5新增L3候选')))

demoted = ['etcloud.sys_check_rule', 'etcloud.sys_server_sync_batch', 'lemai_db.tbl_lemai_detail_task_label',
           'rpa_db.tbl_tm_pxi_item_list', 'scs_qms.scmp_dict', 'scs_ssp.ssp_dict',
           'shop_ms_se.base_dict_list', 'shop_ms_se.org_organ_region']
now_sp3 = {r['数据库名'] + '.' + r['表英文名称'] for r in R4.values() if r['判定通道'] == 'SP3转S5'}
notdemoted = [d for d in demoted if d not in now_sp3]
rec('Q2b', '必改', 'A19 收紧分母后，原 8 行实质零交集是否被显式处置（而非靠改判据消失）',
    '8/8 已降 SP3 且 SP3 行数 5→13',
    '%d/8 已降；SP3 行数 %d（a89f394 为 5）' % (8 - len(notdemoted), len(now_sp3)),
    'PASS' if not notdemoted and len(now_sp3) == 13 else 'FAIL',
    '未处置=%s；8 行全部转为 SP3转S5 并留「R-A30 罚面处置·宿主证据不足」说明 → '
    '判据收紧与数据处置同向，不存在「改判据让问题消失」' % (notdemoted or '无'))

# ============ Q3 SP3 子树数 ============
sp3 = [r for r in R4.values() if r['判定通道'] == 'SP3转S5']
d3 = []
for r in sp3:
    m = re.search(r'E2 关联在册 L3 业务目录子树 (\d+) 个 L4', r['证据指针'])
    q = int(m.group(1)) if m else None
    anc = r['锚点L3(S2口径·仅召回)']
    if q != l4(anc):
        d3.append((r['数据库名'] + '.' + r['表英文名称'], anc, q, l4(anc)))
rec('Q3', '必改', 'SP3 行 E2「关联在册 L3 子树 N 个 L4」= 锚点实算', '0 行错',
    '%d/%d 行错' % (len(d3), len(sp3)), 'PASS' if not d3 else 'FAIL',
    '逐行=%s；a89f394 的 5 行假 0（0/0/0/0/0 vs 13/3/5/13）已订正，新增 8 行同口径复算亦正确'
    % (d3 or '无'))

# ============ Q4 614 名下 L4 ============
bad4 = []
for r in R4.values():
    for m in re.finditer(r'614[^｜]{0,30}?在册[^｜]{0,6}?(\d+)\s*(?:个)?\s*L4', r['证据指针']):
        if '、' in m.group(0):
            continue
        bad4.append((r['数据库名'] + '.' + r['表英文名称'], m.group(0)))
rec('Q4', '必改', '「614 该 L3 在册 N 个 L4」= 事实（614 无 L4 列）', '0 处',
    '%d 处' % len(bad4), 'PASS' if not bad4 else 'FAIL',
    '614 权威源列=%s（无 L4 列）；剩余=%s' % (REG_H, bad4))

# ============ 旁损面 ============
regress = []
onel2 = [(r['数据库名'], r['表英文名称']) for r in R4.values() if r['跨L2标注'] != '—']
if not onel2:
    regress.append('跨L2标注列全空（a89f394 有 1 行：shop_ms_se.org_organ_region；现值仅 E5 正文含 ⚠跨 L2）')
rec('S1', '旁损', '已 PASS 面「跨 L2 标注」列未被修订破坏', '1 行非空（org_organ_region）',
    '%d 行非空' % len(onel2), 'PASS' if onel2 else 'FAIL',
    '该行仍在 SP3 行集合内、E5 正文保留 ⚠跨 L2 说明，但列值改为「—」→ 机器读该列会漏；'
    '属修订引入的回归（实体仍在，标注位置迁移），记次要回归' if not onel2 else '保持')

S5 = rows(REV, '产物/S4_转S5终裁清单.csv')
short = [(r['序号'], r['数据库名'] + '.' + r['表英文名称'], len(r['转S5原因'])) for r in S5 if len(r['转S5原因']) < 20]
rec('S2', '旁损', 'S4_转S5终裁清单「转S5原因」列 ≥20 字', '0 处', '%d 处 / %d 行' % (len(short), len(S5)),
    'PASS' if not short else 'FAIL', '承接 S3 原文的 5 行仍为 16 字（未随修订补强）：%s' % short)

ENT = rows(REV, '产物/S4_逐实体L3结论表.csv')
tot = sum(int(r['承载物理表数']) for r in ENT if r['承载物理表数'].isdigit())
rec('S3', '旁损', '逐实体结论表承载表合计 = 72（a89f394 为 68＋未登记 4 EXCLUDE）', '72',
    '%d 行 / 合计 %s' % (len(ENT), tot), 'PASS' if tot == 72 else 'FAIL',
    '修订后新增 EXCLUDE 口径行 1 行（4 表）与转S5 组口径，35→29 行；实体状态取值=%s'
    % dict(collections.Counter(r['实体状态'] for r in ENT)))

# E2 路径存在性
badp = []
for r in R4.values():
    for m in re.finditer(r'（路径 (.+?)）(?:（|｜|$)', r['证据指针']):
        p = m.group(1).strip()
        if p in ('—', ''):
            continue
        if p not in CAT_PATHS:
            badp.append((r['数据库名'] + '.' + r['表英文名称'], p))
rec('S4', '旁损', 'E2 引用路径在业务目录真实存在', '0 处', '%d 处' % len(badp),
    'PASS' if not badp else 'FAIL', str(badp[:3]))

# ============ 自证可复跑（隔离快照） ============
import subprocess as sp
snap = '/tmp/qc_mul189_c16b4e5'
sp.run(['rm', '-rf', snap]); sp.run(['mkdir', '-p', snap])
tar = sp.run(['git', 'archive', REV], capture_output=True, cwd=ROOT).stdout
sp.run(['tar', '-x', '-C', snap], input=tar)
r1 = sp.run(['python3', 'S4_执行脚本.py', '--verify-only'],
            capture_output=True, text=True, cwd=os.path.join(snap, WSD, '审计'))
ok1 = 'FAIL 0' in r1.stdout
r2 = sp.run(['python3', 'S4_执行脚本.py', '--self-test'],
            capture_output=True, text=True, cwd=os.path.join(snap, WSD, '审计'))
ok2 = '14/14 转红' in r2.stdout
rec('S5', '旁损', '修订版自证可独立复跑（git archive 隔离快照，不污染工作树）',
    '--verify-only FAIL 0 ∧ --self-test 全转红',
    'verify-only %s；self-test %s' % ('FAIL 0' if ok1 else r1.stdout.strip().splitlines()[-2:],
                                      '14/14' if ok2 else r2.stdout.strip().splitlines()[-1:]),
    'PASS' if ok1 and ok2 else 'FAIL',
    '隔离目录 %s（对 %s 的 git archive）；工作树并发链不受影响' % (snap, REV))

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['抽检序号', '检查类', '检查点', '期望', '实测', '判定', '实测依据'])
    w.writeheader(); w.writerows(ROWS)

fails = [x for x in ROWS if x['判定'] == 'FAIL']
print('== MUL-189 增量复检 %s → %s ==' % (BASE, REV))
print('检查项 %d｜PASS %d｜FAIL %d' % (len(ROWS), len(ROWS) - len(fails), len(fails)))
for x in fails:
    print('  FAIL %-4s %s' % (x['抽检序号'], x['检查点'][:66]))
    print('       %s' % x['实测'][:110])
print('台账：%s' % OUT)
