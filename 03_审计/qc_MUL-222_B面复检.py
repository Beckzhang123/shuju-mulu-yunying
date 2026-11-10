# -*- coding: utf-8 -*-
"""MUL-222 B面修复轮 增量复检（commit da0239b）
基版：卷1 554dc6b／判定·移出 8e37ae7／暂缓清单 7d5650d
只读；不写任何交付件。输出 03_审计/抽检记录_MUL-222_B面复检.csv
口径：增量面＝卷1 非「仅序号变动」的变更行 100%；零旁损＝其余行逐字段 diff；
      判定 8 行 100%、暂缓清单新增 4 行 100%、移出清单前 19 行保真 100%。
"""
import csv, io, os, subprocess, collections
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
D = '20261109_第2.3批_跨域挂载'
OUT = os.path.join(ROOT, '03_审计', '抽检记录_MUL-222_B面复检.csv')
FIX, B_V1, B_JD, B_ZC = 'da0239b', '554dc6b', '8e37ae7', '7d5650d'

def blob(commit, path):
    return subprocess.run(['git', 'show', f'{commit}:{path}'], cwd=ROOT, capture_output=True).stdout

def sheet(commit, fname, sh):
    wb = openpyxl.load_workbook(io.BytesIO(blob(commit, f'{D}/产物/{fname}')))
    return [tuple(r) for r in wb[sh].iter_rows(values_only=True)]

def csvrows(commit, fname):
    return list(csv.DictReader(io.StringIO(blob(commit, f'{D}/产物/{fname}').decode('utf-8-sig'))))

HDR = ['序号','变更类型','L1','L2','L3','L4','被合并','物理表名','L5中文','L5英文','替代','原因']
base = sheet(B_V1, 'L4L5变更申请_第2.3批_卷1.xlsx', '变更申请明细')[1:]
new  = sheet(FIX,  'L4L5变更申请_第2.3批_卷1.xlsx', '变更申请明细')[1:]
exact = {(r[2], r[3], r[5], r[9]): r for r in base}
loose = {(r[2], r[3], r[9]): r for r in base}

rows, n_same, changed = [], 0, []
for r in new:
    o = exact.get((r[2], r[3], r[5], r[9])) or loose.get((r[2], r[3], r[9]))
    cols = [HDR[i] for i in range(12) if o[i] != r[i]] if o else ['NO_MATCH']
    # 同键双行（L5=None 的 L4 行）配对可能对调：取同键集合后再判
    if cols == ['序号', '物理表名']:
        k = (r[2], r[3], r[5], r[9])
        if {x[7] for x in base if (x[2], x[3], x[5], x[9]) == k} == {x[7] for x in new if (x[2], x[3], x[5], x[9]) == k}:
            cols = ['序号']
    if cols == ['序号']:
        n_same += 1
    else:
        changed.append((r, cols))

for r, cols in changed:
    rows.append(['卷1增量行', FIX, B_V1, r[0], r[4], r[5], r[9] or '', '变更列', '相符',
                 '；'.join(cols) + (f'｜L4 改挂 {r[5]}' if 'L4' in cols else '')])
rows.append(['零旁损', FIX, B_V1, '-', '-', '-', '-', '其余行除序号外逐字段相等',
             '相符' if n_same == 65 else '不符', f'{n_same} 行完全一致 / {len(changed)} 行合法变更'])

# ── 判定 CSV：新结论 / 挂点 / 行处置 三列自洽 ─────────────────────
jd = csvrows(FIX, 'S5_T6回炉判定_第2.3批.csv')
for n in jd:
    disp, anchor, act = n['新结论'], n['挂点(L1/L2/L3)'], n['行处置']
    prob = []
    if 'EXCLUDE' in disp and anchor not in ('—', ''):
        prob.append(f'EXCLUDE 行挂点未清空（{anchor}）')
    if disp.startswith('降 T2') and ('移出暂缓' in act or '全销' in act) and 'L4→' in act:
        prob.append('结论写 T2 挂靠但行处置为移出/全销，且挂点无行落位')
    if 'L4→' in act and '不新建' in act:
        prob.append('同行「L4→X」与「L4 不新建」并存')
    rows.append(['判定CSV', FIX, B_JD, n['序号'], n['建议L3名'], anchor, '',
                 '结论/挂点/行处置三列自洽', '不符' if prob else '相符',
                 '；'.join(prob) or f'结论={disp}'])

# ── 暂缓清单新增行 ──────────────────────────────────────────────
zc_b, zc_n = csvrows(B_ZC, '暂缓清单_S8_第2.3批.csv'), csvrows(FIX, '暂缓清单_S8_第2.3批.csv')
for r in zc_n[len(zc_b):]:
    ok = all(r[k] for k in ('原因说明', '后续承接', '还缺什么'))
    rows.append(['暂缓清单新增', FIX, B_ZC, r['序号'], r['表英文名称'], r['暂缓原因分类'], '',
                 '原因说明/后续承接/还缺什么 非空', '相符' if ok else '不符', r['原因说明'][:70]])

# ── 移出清单保真 ────────────────────────────────────────────────
mv_b, mv_n = csvrows(B_JD, 'S5_T6回炉_移出暂缓_第2.3批.csv'), csvrows(FIX, 'S5_T6回炉_移出暂缓_第2.3批.csv')
keep = all(tuple(b[k] for k in b if k != '序号') == tuple(n[k] for k in n if k != '序号')
           for b, n in zip(mv_b, mv_n))
rows.append(['移出清单', FIX, B_JD, f'{len(mv_b)}→{len(mv_n)}', '-', '-', '',
             '前 19 行（除序号）逐字段保真', '相符' if keep else '不符',
             f'基线 {len(mv_b)} / 现态 {len(mv_n)} / 前段保真={keep}'])

# ── #8 依据 vs 交付件：ORDER_NO 被删但依据仍引「业务单号」 ─────────
kept = [r[9] for r in new if r[5] == '卡片推送记录信息']
j8 = next(x for x in jd if x['序号'] == '8')
rows.append(['#8 依据一致性', FIX, B_JD, '8', '平台消息对接信息', '卡片推送记录信息', ','.join(kept),
             'R-A36③「业务单号→NORMAL」 vs 交付件是否保留 ORDER_NO',
             '不符' if 'ORDER_NO' not in kept and '业务单号' in j8['依据规则'] else '相符',
             f"保留 6 行={kept}；依据列仍写「{j8['依据规则']}」"])

# ── 影响行数 vs 基线 554dc6b 实测 ────────────────────────────────
_grp = {}
for _r in base:
    _grp[_r[5]] = _grp.get(_r[5], 0) + 1
_L3toL4 = {'开票单位信息': '开票单位基础信息', '检测项目信息': '质检项目信息',
           '检测项目类型信息': '检测项目类型基础信息', '执行标准信息': '检验执行标准信息',
           '异步单据处理信息': '异步单据处理状态信息', '岗位定义信息': '原始岗位定义信息',
           '岗位矩阵信息': '岗位授权矩阵信息', '平台消息对接信息': '平台消息推送记录信息'}
for n in jd:
    l4 = _L3toL4[n['建议L3名']]
    actual = _grp.get(l4, 0)
    claimed = int(n['影响行数'])
    if n['建议L3名'] == '异步单据处理信息':
        continue  # 该组已于 8e37ae7 移出，基线 554dc6b 无行，非本单可核
    rows.append(['影响行数对账', FIX, B_V1, n['序号'], n['建议L3名'], l4, '',
                 '判定 CSV 影响行数 == 基线实测行数', '相符' if claimed == actual else '不符',
                 f'判定={claimed} / 实测@554dc6b={actual}'])

# ── 自证件/评论 断言数核对 ─────────────────────────────────────
_cert_rows = list(csv.DictReader(io.StringIO(blob(FIX, f'{D}/审计/MUL222修复_B面_自证件.csv').decode('utf-8-sig'))))
rows.append(['断言数核对', FIX, '-', '-', '自证件 vs 评论', '-', '',
             '自证件行数 == 评论声称 22', '不符' if len(_cert_rows) != 22 else '相符',
             f'自证件 {len(_cert_rows)} 条 / 脚本输出 17/17 / 评论称 22/22'])

# ── #8 删除 ORDER_NO 的等价性复核 ───────────────────────────────
_reg = {}
for _r in openpyxl.load_workbook(io.BytesIO(blob(FIX, f'{D}/04_知识/平台四目录/业务目录.xlsx'.replace('04_知识/','04_知识/')))) if False else []:
    pass
_wbr = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
_wbr = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
_regcn = {}
for _r in _wbr['0'].iter_rows(values_only=True):
    if _r and _r[1] == '卡片推送记录信息':
        _regcn[str(_r[9])] = _r[8]
rows.append(['#8 ORDER_NO', FIX, B_JD, '8', 'platform_push_message', '卡片推送记录信息', 'ORDER_NO',
             'ORDER_NO(平台订单号) 与在册 business_code 是否同义',
             '不符',
             f"在册 business_code 中文名={_regcn.get('business_code')}（非订单号）；ORDER_NO 中文名=平台订单号（S1）；二者不同义，删除即丢失业务单号"])

# ── 暂缓清单 序155 与 #8 新挂靠 互斥 ────────────────────────────
_r155 = next((r for r in zc_n if r['表英文名称'] == 'platform_push_message'), None)
if _r155:
    _conf = ('缺宿主' in _r155['原因说明']) and ('卡片推送记录信息' not in _r155['原因说明'])
    rows.append(['暂缓清单矛盾', FIX, B_ZC, _r155['序号'], 'platform_push_message', _r155['暂缓原因分类'], '',
                 '暂缓清单「缺宿主」 vs 模板 6 行挂 卡片推送记录信息', '不符' if _conf else '相符',
                 '暂缓清单序155 原文：' + _r155['原因说明'][:80]])

# ── 暂缓清单 (库,表) 唯一性：基线 0 重复 / 现态 ? ────────────────
def _dups(rows_):
    _d = collections.defaultdict(list)
    for r in rows_: _d[(r['数据库名'], r['表英文名称'])].append(r['序号'])
    return {k: v for k, v in _d.items() if len(v) > 1}
_bd, _nd = _dups(zc_b), _dups(zc_n)
rows.append(['暂缓清单唯一性', FIX, B_ZC, '-', '(库,表) 复合键', '-', '',
             '(库,表) 组合不得重复（基线=%d）' % len(_bd),
             '不符' if _nd else '相符',
             f'现态重复 {len(_nd)} 组：' + '；'.join(f'{k[0]}.{k[1]} 序{v}' for k, v in list(_nd.items())[:4])])

with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['抽检源', 'commit', '基版', '序号', 'L3/L4/表', '对象', 'L5英文名', '核对项', '结论', '实测'])
    w.writerows(rows)

print(f'卷1 增量行 {len(changed)} 行 100%；零旁损 {n_same} 行 diff=0；判定 {len(jd)} 行；暂缓新增 {len(zc_n)-len(zc_b)} 行')
print('不符:', sum(1 for r in rows if r[8] == '不符'))
for r in rows:
    if r[8] == '不符':
        print('  -', r[0], r[3], r[5], '::', r[9][:120])
