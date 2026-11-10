#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-230 [环节8][2.3批跨批去重] M1 跨批重复上呈删除＋44 条 L5 补披露＋M11 跨卷序号重编
依据：MUL-223 QC 裁定（留证 commit 5a856e4）；基线 卷1=8e37ae7／卷2=afcea7d；
2.2 批对照=20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx
幂等设计：删除/披露/重编均有已应用探测；复跑模式不落盘、仅复验＋md5 对账。
"""
import csv, datetime, hashlib, os, subprocess, sys
import openpyxl

BATCH = '20261109_第2.3批_跨域挂载'
V1 = os.path.join(BATCH, '产物', 'L4L5变更申请_第2.3批_卷1.xlsx')
V2 = os.path.join(BATCH, '产物', 'L4L5变更申请_第2.3批_卷2.xlsx')
REF = os.path.join('20261109_第2.2批_跨域挂载', '产物', 'L4L5变更申请_第2.2批_卷1.xlsx')
AUD = os.path.join(BATCH, '审计')
CSV_DUP = os.path.join(AUD, 'M1跨批去重_MUL223.csv')
CSV_SELF = os.path.join(AUD, 'M1跨批去重_MUL223_自证件.csv')
CSV_FIX = os.path.join('03_审计', '修复记录_MUL-230.csv')
PIN = datetime.datetime(2026, 11, 10, 3, 30, 0)  # 固定 docProps modified

T_OA, T_PLAN = '工程项目OA流程单信息', '工程项目计划信息'
P_OA, P_PLAN = 'biz_project_oaprocess_main', 'biz_project_plan'
DISC = {T_OA: 'L4 已于 2.2 批立（该批卷1 序 47），本行仅补录 L5 属性，不重立实体',
        T_PLAN: 'L4 已于 2.2 批立（该批卷1 序 48），本行仅补录 L5 属性，不重立实体'}
MARK = '已于 2.2 批立'

def md5f(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def die(msg):
    print('ABORT:', msg); sys.exit(2)

def ck(cond, msg):
    if not cond:
        die(msg)

def rows_of(ws):
    return [list(r) for r in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=12, values_only=True)]

def snap(wb):
    d = {}
    for sn in wb.sheetnames:
        for row in wb[sn].iter_rows():
            for c in row:
                if c.value is not None:
                    d[(sn, c.row, c.column)] = c.value
    return d

# ── P0 基线防竞态（仅首轮；复跑由自证件 md5 对账承担） ─────────
wb1, wb2 = openpyxl.load_workbook(V1), openpyxl.load_workbook(V2)
ws1, ws2 = wb1['变更申请明细'], wb2['变更申请明细']
ck(len(ws1.merged_cells.ranges) == 0 and len(ws2.merged_cells.ranges) == 0, '存在合并单元格，删除行有损')
snap1, snap2 = snap(wb1), snap(wb2)
r1, r2 = rows_of(ws1), rows_of(ws2)
first = not (any(x[7] in (P_OA, P_PLAN) and x[1] == 'L4新增' for x in r1) is False
             and all(MARK in (x[11] or '') for x in r1 if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN)))
if first:
    for commit, path in (('8e37ae7', V1), ('afcea7d', V2)):
        ck(subprocess.call(['git', 'diff', '--quiet', commit, '--', path]) == 0,
           f'基线漂移 {path} vs {commit}')
md5_v1_before, md5_v2_before = md5f(V1), md5f(V2)
# 首轮态断言（复跑时卷内已是改后态，跳过）
if first:
    ck(len(r1) == 169, f'卷1 行数 {len(r1)}≠169')
    ck([x[0] for x in r1] == list(range(1, 170)), '卷1 序号非 1..169 连续')
    cn0 = {}
    for x in r1:
        cn0[x[1]] = cn0.get(x[1], 0) + 1
    ck(cn0 == {'L4新增': 10, 'L5新增': 159}, f'卷1 变更类型计数 {cn0}')

def as_int_seq(xs):
    return [int(x) if isinstance(x, str) and str(x).isdigit() else x for x in xs]

ck(len(r2) == 149, f'卷2 行数 {len(r2)}≠149')
ck(all(x[1] == 'L5新增' for x in r2), '卷2 存在非 L5新增行')
if first:
    ck(as_int_seq([x[0] for x in r2]) == list(range(190, 339)), '卷2 序号非 190..338 连续')
    ck(all(isinstance(x[0], str) for x in r2), '卷2 原序号含非文本型（与实测基线不符）')

# ── P1 定位两 L4 行（按物理表名，不依赖序号） ─────────────────
idx_oa = [i for i, x in enumerate(r1) if x[7] == P_OA and x[1] == 'L4新增']
idx_pl = [i for i, x in enumerate(r1) if x[7] == P_PLAN and x[1] == 'L4新增']
ck(len(idx_oa) <= 1 and len(idx_pl) <= 1, f'L4 重复定位 oa={idx_oa} plan={idx_pl}')
ck(len(idx_oa) + len(idx_pl) == (2 if first else 0), 'L4 行定位数与轮次不符')
if first:
    i_oa, i_pl = idx_oa[0], idx_pl[0]
    ck(r1[i_oa][0] == 9 and r1[i_pl][0] == 10, f'必改清单序号漂移: oa 序 {r1[i_oa][0]}, plan 序 {r1[i_pl][0]}')
    ck(r1[i_oa][5] == T_OA and r1[i_pl][5] == T_PLAN, 'L4 名称不符')
    for i in (i_oa, i_pl):
        ck(all(r1[i][j] in (None, '') for j in (8, 9, 10)), 'L4 行带 L5 属性列，非纯实体行')

# ── P2 2.2 批对照逐字段核验（对应行实际＝卷1 序 47/48） ────────
wbR = openpyxl.load_workbook(REF); wsR = wbR['变更申请明细']
rR = rows_of(wsR)
ref_oa = [x for x in rR if x[7] == P_OA and x[1] == 'L4新增']
ref_pl = [x for x in rR if x[7] == P_PLAN and x[1] == 'L4新增']
ck(len(ref_oa) == 1 and len(ref_pl) == 1, '2.2 批同名 L4 定位失败')
if first:
    for new, ref, tag in ((r1[i_oa], ref_oa[0], 'OA流程单'), (r1[i_pl], ref_pl[0], '计划信息')):
        ck(new[2] == ref[2] and new[3] == ref[3] and new[4] == ref[4]
           and new[5] == ref[5] and new[7] == ref[7], f'2.2 批对照 {tag} 字段并非逐字段一致')
        ck(ref[0] in (47, 48), f'2.2 批对照 {tag} 序号={ref[0]}，非 47/48')
n_l5_ref = sum(1 for x in rR if x[5] in (T_OA, T_PLAN) and x[1] == 'L5新增')
ck(n_l5_ref == 0, f'2.2 批该两 L4 名下已有 {n_l5_ref} 行 L5，与裁定前提矛盾')
attr44 = [(x[5], x[8]) for x in r1 if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN)]
ck(len(attr44) == 44, f'两 L4 名下 L5 行 {len(attr44)}≠44')
ck(len(set(attr44)) == 44, '44 条 L5 属性名在卷1 内重名')
ref_names = {(x[5], x[8]) for x in rR if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN)}
ck(not (set(attr44) & ref_names), '44 条 L5 中有与 2.2 批同 L4 已立属性重名者（须回帖，不自行删）')
n_oa = sum(1 for l4, a in attr44 if l4 == T_OA); n_pl = sum(1 for l4, a in attr44 if l4 == T_PLAN)
ck((n_oa, n_pl) == (24, 20), f'44 构成 {n_oa}+{n_pl}≠24+20')

# ── P3 复跑探测 ──────────────────────────────────────────────
rerun = not first
if rerun:
    ck([x[0] for x in r1] == list(range(1, 168)), '复跑：卷1 序号非 1..167')
    ck(as_int_seq([x[0] for x in r2]) == list(range(1, 150)), '复跑：卷2 序号非 1..149')
    ck(all(MARK in (x[11] or '') for x in r1 if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN)),
       '复跑：44 行披露缺失')
    ck(os.path.exists(CSV_SELF) and os.path.exists(CSV_DUP) and os.path.exists(CSV_FIX),
       '复跑模式但首轮交付 CSV 缺失（先恢复 git 记录再复跑）')

# ── P4 期望态构建（逐格比对基准） ─────────────────────────────
exp1 = [list(x) for x in r1]
if first:
    del_pos = sorted((i_oa, i_pl), reverse=True)
    for i in del_pos:
        exp1.pop(i)
else:
    del_pos = []
for x in exp1:
    if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN) and MARK not in (x[11] or ''):
        x[11] = (x[11] or '') + '；' + DISC[x[5]]
for x in exp1:
    ck(len(x[11] or '') >= 20, '变更原因说明 <20 字')
for k, x in enumerate(exp1, 1):
    x[0] = k
exp2 = [list(x) for x in r2]
for k, x in enumerate(exp2, 1):
    x[0] = k

if first:
    # 期望差异格（改前→期望）：A 列 159 格（原序 11..169 平移-2），L 列 44 格，删整行 2×12
    exp_diff1 = set()
    for k in range(len(exp1)):
        old = r1[k] if k < min(i_oa, i_pl) else r1[k + 2]
        if old[0] != exp1[k][0]:
            exp_diff1.add((k + 2, 1))
        if (old[11] or '') != (exp1[k][11] or ''):
            exp_diff1.add((k + 2, 12))
    ck(sum(1 for _, c in exp_diff1 if c == 1) == 159, f'A 列期望差异≠159')
    ck(sum(1 for _, c in exp_diff1 if c == 12) == 44, f'L 列期望差异≠44')
    ck(all(r + 2 > 0 for r, _ in exp_diff1), '差异坐标异常')

# ── P5 变换与落盘（首轮；复跑不落盘） ─────────────────────────
if first:
    for i in del_pos:
        ws1.delete_rows(i + 2, 1)
    for ri, x in enumerate(exp1, 2):
        ws1.cell(row=ri, column=1, value=x[0])
        ws1.cell(row=ri, column=12, value=x[11])
    for ri, x in enumerate(exp2, 2):
        ws2.cell(row=ri, column=1, value=x[0])
    for wb in (wb1, wb2):
        wb.properties.modified = PIN
    wb1.save(V1); wb2.save(V2)

# ── P6 改后重读逐格比对＋硬门复验 ─────────────────────────────
wb1b, wb2b = openpyxl.load_workbook(V1), openpyxl.load_workbook(V2)
got1, got2 = snap(wb1b), snap(wb2b)
renum1 = {k + 2: exp1[k] for k in range(len(exp1))}
del_xl = sorted((i_oa + 2, i_pl + 2)) if first else []
exp_snap1 = {}
for (sn, rw, cl), v in snap1.items():
    if sn == '变更申请明细':
        if rw in del_xl:
            continue
        nr = rw - 2 if (first and rw > max(del_xl)) else rw
        if cl == 1 and rw >= 2:
            v = renum1[nr][0]
        elif cl == 12 and rw >= 2:
            v = renum1[nr][11]
        exp_snap1[(sn, nr, cl)] = v
    else:
        exp_snap1[(sn, rw, cl)] = v
bad1 = {k: (exp_snap1.get(k), got1.get(k)) for k in set(exp_snap1) | set(got1)
        if exp_snap1.get(k) != got1.get(k)}
ck(not bad1, f'卷1 逐格比对旁损 {len(bad1)} 格: {list(bad1.items())[:5]}')
exp_snap2 = {}
for (sn, rw, cl), v in snap2.items():
    if sn == '变更申请明细' and cl == 1 and rw >= 2:
        v = exp2[rw - 2][0]
    exp_snap2[(sn, rw, cl)] = v
bad2 = {k: (exp_snap2.get(k), got2.get(k)) for k in set(exp_snap2) | set(got2)
        if exp_snap2.get(k) != got2.get(k)}
ck(not bad2, f'卷2 逐格比对旁损 {len(bad2)} 格: {list(bad2.items())[:5]}')

nr1, nr2 = rows_of(wb1b['变更申请明细']), rows_of(wb2b['变更申请明细'])
ck(len(nr1) == 167 and len(nr2) == 149, f'改后行数 卷1={len(nr1)} 卷2={len(nr2)}')
ck([x[0] for x in nr1] == list(range(1, 168)), '卷1 改后序号非 1..167 连续')
ck(as_int_seq([x[0] for x in nr2]) == list(range(1, 150)), '卷2 改后序号非 1..149 连续')
cn = {}
for x in nr1:
    cn[x[1]] = cn.get(x[1], 0) + 1
ck(cn == {'L4新增': 8, 'L5新增': 159}, f'卷1 改后类型计数 {cn}')
ck(not any(x[7] in (P_OA, P_PLAN) and x[1] == 'L4新增' for x in nr1), '卷1 仍含两表 L4 新增行')
keep = [x for x in nr1 if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN)]
ck(len(keep) == 44 and all('2.2 批' in (x[11] or '') for x in keep), '44 条 L5 未全保留或未全含「2.2 批」')
ck(all(len(x[11] or '') >= 20 for x in nr1 + nr2), '存在原因列 <20 字行')
for x in nr1 + nr2:
    if x[7]:
        ck('.' not in str(x[7]), f'物理表名含 schema 前缀: {x[7]}')

md5_v1_after, md5_v2_after = md5f(V1), md5f(V2)

# ── P7 落盘三件 CSV（首轮；复跑仅自证件追记） ──────────────────
if first:
    pos = {T_OA: 47, T_PLAN: 48}
    phys = {T_OA: P_OA, T_PLAN: P_PLAN}
    with open(CSV_DUP, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '库.表', '变更类型', '动作', '依据', '2.2批对应位置', 'L5属性(如适用)'])
        for i, p, t4, seq in ((i_oa, P_OA, T_OA, 47), (i_pl, P_PLAN, T_PLAN, 48)):
            w.writerow([f'改前{r1[i][0]}', f'scs_cpp.{p}', 'L4新增', '整行删除',
                        'MUL-223 M1-D1：2.2 批已立同名同构 L4（L1/L2/L3/L4名/物理表名逐字段一致），本批再上呈=导入撞重名',
                        f'2.2批卷1 序{seq}', ''])
        for k, x in enumerate(exp1):
            if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN):
                w.writerow([f'改前{r1[k + 2][0]}→改后{x[0]}', f'scs_cpp.{phys[x[5]]}',
                            'L5新增', '保留＋原因列补披露',
                            'MUL-223 M1-F5：净新增属性（2.2 批同 L4 名下 L5=0），逐行披露不重立实体',
                            f'2.2批卷1 序{pos[x[5]]}（L4 行）', x[8] or ''])
    with open(CSV_FIX, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['修复项', '卷', '改前坐标', '改后坐标', '动作', '改前值', '改后值', '字段证据/依据'])
        for i, t4, seq in ((i_oa, T_OA, 47), (i_pl, T_PLAN, 48)):
            w.writerow([f'M1-①删跨批重复L4 {t4}', '卷1', f'变更申请明细!A{i + 2}:L{i + 2}(序{r1[i][0]})',
                        '（整行删除）', '删行',
                        ' | '.join('' if v is None else str(v) for v in r1[i])[:300], '（已删除）',
                        f'2.2批卷1 序{seq} 逐字段一致（L1/L2/L3/L4名/物理表名）；MUL-223 D1；裁定留证 5a856e4'])
        for k, x in enumerate(exp1):
            if x[1] == 'L5新增' and x[5] in (T_OA, T_PLAN):
                w.writerow([f'M1-②L5补披露 {x[8]}', '卷1', f'变更申请明细!L{r1[k + 2][0] + 1}(序{r1[k + 2][0]})',
                            f'变更申请明细!L{x[0] + 1}(序{x[0]})', '追加', r1[k + 2][11] or '', x[11],
                            f'2.2批卷1 序{pos[x[5]]} 已立 L4、其名下 L5=0（净新增属性）；MUL-223 F5'])
        for k in range(len(exp2)):
            if r2[k][0] != exp2[k][0]:
                w.writerow(['M11卷2序号重编', '卷2', f'变更申请明细!A{k + 2}(序{r2[k][0]})',
                            f'变更申请明细!A{k + 2}(序{exp2[k][0]})', '重编', r2[k][0], exp2[k][0],
                            'MUL-220 先例：各卷自 1 起、卷内连续、两卷零重号；MUL-223 M11'])
        for k in range(8, len(exp1)):
            if r1[k + 2][0] != exp1[k][0]:
                w.writerow(['M11卷1序号重编', '卷1', f'变更申请明细!A{k + 2}(改前序{r1[k + 2][0]})',
                            f'变更申请明细!A{k + 2}(改后序{exp1[k][0]})', '重编',
                            r1[k + 2][0], exp1[k][0], 'MUL-220 先例：各卷自 1 起；删 2 行后平移-2 保持连续'])
    first_md5 = {}
else:
    first_md5 = {}
    prev_rows = []
    if rerun and os.path.exists(CSV_SELF):
        prev_rows = list(csv.reader(open(CSV_SELF, encoding='utf-8-sig')))
        for row in prev_rows:
            if len(row) >= 3 and row[0] in ('改后md5-卷1', '改后md5-卷2'):
                first_md5[row[0]] = row[2]
    ck(len(first_md5) == 2, '自证件缺首轮改后 md5 记录')

with open(CSV_SELF, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    if rerun:
        for row in prev_rows:
            w.writerow(row)
        w.writerow(['幂等复跑md5-卷1', '卷1', md5_v2_after if False else md5_v1_after,
                    first_md5.get('改后md5-卷1', ''),
                    '一致' if first_md5.get('改后md5-卷1') == md5_v1_after else '不一致'])
        w.writerow(['幂等复跑md5-卷2', '卷2', md5_v2_after,
                    first_md5.get('改后md5-卷2', ''),
                    '一致' if first_md5.get('改后md5-卷2') == md5_v2_after else '不一致'])
        w.writerow(['复跑落盘', '两卷', '未写入（已应用探测命中）', 'md5 与首轮落盘一致', 'PASS'])
        ck(first_md5.get('改后md5-卷1') == md5_v1_after and first_md5.get('改后md5-卷2') == md5_v2_after,
           '复跑 md5 与首轮落盘不一致')
    else:
        w.writerow(['对账项', '卷', '改前', '改后', '结果'])
        w.writerow(['行数闭合', '卷1', '169（10 L4新增＋159 L5新增）', '167（8 L4新增＋159 L5新增）', 'PASS'])
        w.writerow(['行数闭合', '卷2', '149（全 L5新增，内容不变）', '149（全 L5新增，仅 A 列重编）', 'PASS'])
        w.writerow(['序号连续性', '卷1', '1..169 连续', '1..167 连续零重号', 'PASS'])
        w.writerow(['序号连续性', '卷2', '190..338 连续', '1..149 连续零重号', 'PASS'])
        w.writerow(['M1-①删行', '卷1', '序9=scs_cpp.biz_project_oaprocess_main；序10=scs_cpp.biz_project_plan',
                    '两行已删', 'PASS'])
        w.writerow(['M1-②L5披露', '卷1', '44 行原因列无 2.2 批字样', '44 行全含「2.2 批」且全行 ≥20 字', 'PASS'])
        w.writerow(['逐格比对-卷1', '卷1', '差异格=203（A列159＋L列44），删整行2×12', '改后重读与期望快照 0 偏差', 'PASS'])
        w.writerow(['逐格比对-卷2', '卷2', '差异格=149（仅A列）', '改后重读与期望快照 0 偏差', 'PASS'])
        w.writerow(['改前md5-卷1', '卷1', md5_v1_before, '', ''])
        w.writerow(['改前md5-卷2', '卷2', md5_v2_before, '', ''])
        w.writerow(['改后md5-卷1', '卷1', md5_v1_after, '', ''])
        w.writerow(['改后md5-卷2', '卷2', md5_v2_after, '', ''])
        w.writerow(['2.2批对照', '对照卷', '必改清单引用=2.2批卷1 序53/54',
                    '实测=同卷 序47/48，L1/L2/L3/L4名/物理表名逐字段一致；清单序号引用偏差已报 catalog-lead', 'PASS'])
        w.writerow(['2.2批该两L4名下L5', '对照卷', '0 行', '44 条 L5 净新增属性成立，无重名冲突', 'PASS'])

print('MODE:', '复跑(幂等)' if rerun else '首轮')
print('卷1 md5:', md5_v1_before, '->', md5_v1_after)
print('卷2 md5:', md5_v2_before, '->', md5_v2_after)
print('ALL CHECKS PASS')
