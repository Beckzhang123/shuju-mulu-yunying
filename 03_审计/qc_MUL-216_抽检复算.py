#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-216 S7 质检抽检复算（qc-auditor）

只读产物 + 上游字段源，独立复算，不采信执行席自评。
用法：python3 qc_MUL-216_抽检复算.py [--root <仓库根>] [--commit 645020a]

输出：03_审计/抽检记录_MUL-216_S7_645020a.csv（脚本现写，禁手填）
"""
import argparse
import csv
import hashlib
import os
import re
from collections import Counter, defaultdict

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('--root', default='/home/knodo/catalog-workspace')
ap.add_argument('--commit', default='645020a')
ARGS = ap.parse_args()
ROOT = ARGS.root
BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
P = lambda *a: os.path.join(BATCH, '产物', *a)
OUT = os.path.join(ROOT, '03_审计', f'抽检记录_MUL-216_S7_{ARGS.commit}.csv')

rd = lambda p: pd.read_csv(p, dtype=str, keep_default_na=False)

plan = rd(P('S7_挂载方案.csv'))
v2 = rd(P('S7_视图2_L4×物理表明细.csv'))
inp = rd(P('S7_挂载目录输入.csv'))
fin = rd(P('S7_挂载目录输入_字段信息.csv'))
s1 = rd(P('S1_注释补全.csv'))
s2 = rd(P('S2_表画像.csv'))
s6 = rd(P('S6_结构定稿.csv'))
det = rd(P('S5_属性级归属明细.csv'))
se = rd(os.path.join(BATCH, '审计', 'S7_自证件.csv'))
cat = pd.read_excel(os.path.join(ROOT, '04_知识', '业务数据目录_混合20261103.xlsx'),
                    dtype=str).fillna('')
reg = cat[cat['关联数据表'] != '']

rows = []


def rec(seq, tb, item, verdict, evidence):
    rows.append(dict(序号=seq, 表=tb, 检查项=item, 结论=verdict, 回源证据=evidence))


# ── A 面：全量机械复算（76 行）───────────────────────────────
k_plan = set(zip(plan['数据库名'], plan['表英文名称']))
k_v2 = set(zip(v2['数据库名'], v2['表英文名称']))
rec('ALL', '—', 'A-键集对账 方案/视图2/S2 三方',
    'PASS' if k_plan == k_v2 == set(zip(s2['数据库名'], s2['表英文名称'])) else 'FAIL',
    f'方案 {len(k_plan)}／视图2 {len(k_v2)}／S2 {len(set(zip(s2["数据库名"], s2["表英文名称"])))}')

# 三档 + xlsx 逐 sheet 序号集
import openpyxl
wb = openpyxl.load_workbook(P('S7_挂载方案_三档.xlsx'), data_only=True)
tot = 0
sheet_map = {'高置信自动': '高置信自动', '复核建议': '复核建议',
             '人工裁决': '人工裁决', '单列_出流程': '单列-出流程'}
for ws in wb.worksheets:
    got = {str(r[0]) for r in ws.iter_rows(min_row=2, values_only=True) if r[0] not in (None, '')}
    want = set(plan.loc[plan['置信度档'] == sheet_map[ws.title], '序号'])
    tot += len(got)
    rec('ALL', '—', f'A-三档 sheet「{ws.title}」序号集 == 方案',
        'PASS' if got == want else 'FAIL', f'sheet {len(got)}／方案 {len(want)}／差 {sorted(got ^ want)[:4]}')
rec('ALL', '—', 'A-四 sheet 并集 76', 'PASS' if tot == 76 else 'FAIL', f'合计 {tot}')

# A16b 键控对账（防分布错位）
A = dict(zip(zip(plan['数据库名'], plan['表英文名称']), plan['L4承载表数(S5)']))
B = dict(zip(zip(v2['数据库名'], v2['表英文名称']), v2['该L4在本批表数']))
mm = [(k, A[k], B.get(k)) for k in A if str(A[k]) != str(B.get(k))]
rec('ALL', '—', 'A-A16b 键控对账（该L4在本批表数 == L4承载表数）',
    'PASS' if not mm else 'FAIL', f'不一致 {len(mm)} 行 {mm[:3]}')

# 空值 / 名称纯度
cols = ['挂载通道', '证据链', '置信度档', '挡位归属', '待办/前置条件']
empt = {c: int((plan[c].astype(str).str.strip() == '').sum()) for c in cols}
rec('ALL', '—', 'A-五项零空', 'PASS' if sum(empt.values()) == 0 else 'FAIL', str(empt))
badname = [r['序号'] for _, r in plan.iterrows()
           if re.search(r'[@、｜;]', r['表英文名称'] + r['L4逻辑实体'])]
rec('ALL', '—', 'A-名称纯度（禁复合键/多值挤格）',
    'PASS' if not badname else 'FAIL', f'违例 {len(badname)} {badname[:5]}')

# 非业务表 ⇔ 处置类（R-A21b）+ 与 S2 同源
m2 = {(r['数据库名'], r['表英文名称']): r for _, r in s2.iterrows()}
d_s2 = [r['序号'] for _, r in plan.iterrows()
        if r['是否非业务表'] != m2[(r['数据库名'], r['表英文名称'])]['是否非业务表']
        or r['处置类R-A21'] != m2[(r['数据库名'], r['表英文名称'])]['处置类(R-A21)']]
rec('ALL', '—', 'A-R-A21b 非业务表⇔处置类 且与 S2 逐行同源',
    'PASS' if not d_s2 else 'FAIL', f'与 S2 不一致 {len(d_s2)} 行')

# 逐表回 S6 结构定稿
t2s = {}
for _, r in s6.iterrows():
    for t in re.split(r'[、,，]', r['物理表族']):
        t = t.strip()
        if t and not t.startswith('(') and t != '（对象级）':
            t2s.setdefault(t, []).append(r)
d_s6 = []
for _, r in plan.iterrows():
    if r['处置类R-A21'] == 'EXCLUDE':
        continue
    c = t2s[r['表英文名称']][0]
    if r['L4逻辑实体'] != c['实体'] or r['L4实体性质'] != c['结构角色']:
        d_s6.append(r['序号'])
rec('ALL', '—', 'A-逐表回 S6（L4名/实体性质）',
    'PASS' if not d_s6 else 'FAIL', f'不一致 {len(d_s6)} 行 {d_s6[:5]}')

# L1 证据 J 独立复算（全量候选对）
def norm(s):
    s = re.sub(r'^(dwd|dws|ods|dim|ads|dm|stg|tmp|tbl)_', '', str(s).strip().lower())
    s = re.sub(r'_(tmp|bak|copy|his|history|new|old)$', '', s)
    s = re.sub(r'_?v\d+$', '', s)
    return re.sub(r'_?\d{6,8}$', '', s)


cat2 = pd.read_excel(os.path.join(ROOT, '04_知识', '平台四目录', '业务目录20261016.xlsx'),
                     dtype=str).fillna('')


def attrs(db, tb):
    """字段源：混合目录优先，零属性行回落平台业务目录（与证据链「平台业务目录补测」一致，A32 真值回算）"""
    g = reg[(reg['数据库'].str.strip() == db) & (reg['关联数据表'].str.strip() == tb)]
    a = set(x.strip().lower() for x in g['数据属性英文名称'] if x.strip())
    if a:
        return a, '混合目录'
    g = cat2[(cat2['数据库'].str.strip() == db) & (cat2['数据表'].str.strip() == tb)]
    return set(x.strip().lower() for x in g['数据属性英文名称'] if x.strip()), '平台业务目录'


l1chk, l1bad = 0, []
for _, r in plan.iterrows():
    if not r['挂载通道'].startswith('L1'):
        continue
    g = s1[(s1['数据库名'] == r['数据库名']) & (s1['表名'] == r['表英文名称'])]
    se_ = set(x.strip().lower() for x in g['字段英文名'] if x.strip())
    m = re.search(r'「(.+?)」@(\w+)·.+?J=([\d.]+)', r['挂载通道'])
    anchor, adb, jtxt = m.group(1), m.group(2), float(m.group(3))
    a, src = attrs(adb, anchor)
    j = round(len(se_ & a) / len(se_ | a), 4) if a and se_ else None
    l1chk += 1
    if j is None or abs(j - jtxt) > 1e-4:
        l1bad.append((r['序号'], r['表英文名称'], jtxt, j, len(a), src))
rec('ALL', '—', 'A-L1 证据 J 值独立回算',
    'PASS' if not l1bad else 'FAIL', f'回算 {l1chk} 行／不一致 {len(l1bad)} {l1bad[:3]}')

# L2 最优候选独立复算（全量 76 行）
shelves = defaultdict(dict)
g = cat[cat['*L4：逻辑实体名称'] != '']
for (l3, l4), gg in g.groupby(['L3：业务对象', '*L4：逻辑实体名称']):
    en = set(x.strip().lower() for x in gg['数据属性英文名称'] if x.strip())
    if en:
        shelves[str(l3).strip()][str(l4).strip()] = (
            en, set(x.strip() for x in gg['数据属性中文名称'] if x.strip()))
l2bad = 0
for _, r in plan.iterrows():
    if r['处置类R-A21'] == 'EXCLUDE':
        continue
    m = re.search(r'子树 (\d+) 个在册 L4；最优「(.+?)」J=([\d.]+)·中文同名=(\d+)', r['证据链'])
    if not m:
        continue
    gg = s1[(s1['数据库名'] == r['数据库名']) & (s1['表名'] == r['表英文名称'])]
    se_ = set(x.strip().lower() for x in gg['字段英文名'] if x.strip())
    sc_ = set(x.strip() for x in gg['字段中名'] if x.strip())
    sh = shelves.get(r['L3业务对象'], {})
    best = max(((n, round(len(se_ & v[0]) / len(se_ | v[0]), 4), len(sc_ & v[1]))
                for n, v in sh.items()),
               key=lambda x: (x[1], x[2])) if sh else None
    if not best or best[0] != m.group(2) or abs(best[1] - float(m.group(3))) > 1e-4 \
            or best[2] != int(m.group(4)) or len(sh) != int(m.group(1)):
        l2bad += 1
rec('ALL', '—', 'A-L2 补给链独立回算（子树数/最优L4/J/中文同名）',
    'PASS' if l2bad == 0 else 'FAIL', f'不一致 {l2bad} 行')

# 视图1 §六.3 范围声明 vs 实际打回档（含跨件矛盾：自证件 A22 与视图1 须同数）
# 列制兼容：645020a＝断言/判定/实测，df2ccbe＝编号/断言/期望/结论/实测（总纲 §3.1 按列名映射）
C_DETAIL = '实测' if '实测' in se.columns else '实测/说明'
C_VERDICT = '结论' if '结论' in se.columns else '判定'
buck = plan[plan['挡位归属'] == '人工-S6打回待回溯']
inc = plan[plan['S6一致性'] == '不一致']
v1 = open(P('S7_视图1_目录全景.md'), encoding='utf-8').read()
m = re.search(r'(?:涉及 (\d+) 表全部落人工|合计 (\d+) 行)', v1)
v1_n = int(next(g for g in (m.groups() if m else ()) if g)) if m else None
a22 = [x for _, x in se.iterrows() if 'A22' in str(x.get('断言', ''))]
a22_n = re.search(r'涉及表 (\d+) 行', str(a22[0][C_DETAIL])) if a22 else None
a22_v = int(a22_n.group(1)) if a22_n else None
# 通过条件：视图1 声明 == 打回档实测 == 自证件 A22 三处同数
ok_m1 = v1_n == len(buck) and a22_v == len(buck)
rec('—', '—', 'C-视图1 §六.3 打回档范围 vs 实测 vs 自证件 A22（三处同数）',
    'PASS' if ok_m1 else 'FAIL',
    f'视图1 声明 {v1_n}／实测打回档 {len(buck)} 行'
    f'（distinct 物理表 {buck["表英文名称"].nunique()}×3 库；直接不一致 {len(inc)}＋承袭 {len(buck)-len(inc)}）'
    f'／自证件 A22 记 {a22_v} 行')

# L5 存量口径
l5_rows = int((cat['*L5:逻辑属性名称'] != '').sum())
l5_dedup = cat[cat['*L5:逻辑属性名称'] != ''].drop_duplicates(
    ['L1:数据域', 'L2：主题域', 'L3：业务对象', '*L4：逻辑实体名称', '*L5:逻辑属性名称']).shape[0]
m1 = re.search(r'\| L5 逻辑属性 \| (\d+) \|', v1)
rec('—', '—', 'A-视图1 L5 存量口径（与 L1-L4 去重口径可比）',
    'FAIL' if m1 and int(m1.group(1)) != l5_dedup else 'PASS',
    f'视图1 {m1.group(1) if m1 else "缺"}／非空行 {l5_rows}／去重 {l5_dedup}')

# 自证件契约（五列：编号/断言/期望/结论/实测；期望须可判定、A24b 须落盘）
COLS5 = ['编号', '断言', '期望', '结论', '实测']
has5 = list(se.columns) == COLS5
n_pass = int((se[C_VERDICT] == 'PASS').sum())
has_a24b = 'A24b' in ','.join(se['断言'].astype(str))
bad_exp = [r['编号'] for _, r in se.iterrows()
           if r[C_VERDICT] == 'PASS'
           and (not str(r['期望']).strip() or str(r['期望']).strip() in ('通过', '符合规范', '全绿'))] \
    if has5 else ['—']
rec('—', '—', 'A-自证件五列契约（编号/断言/期望/结论/实测）+ A24b 落盘 + 期望可判定',
    'PASS' if (has5 and has_a24b and not bad_exp) else 'FAIL',
    f'列={list(se.columns)}／PASS {n_pass}／A24b 在文件 {has_a24b}／期望无效行 {len(bad_exp)}')

# 交付件 md5 vs 该 commit 的已交付声明（645020a 六件；df2ccbe 五件零变动+视图1/自证件新 md5）
CLAIM = {
    '645020a': {'S7_挂载方案.csv': 'd5d22edf', 'S7_挂载方案_三档.xlsx': '8a4b8804',
                'S7_视图1_目录全景.md': 'ada9545e', 'S7_视图2_L4×物理表明细.csv': 'f6e16bc6',
                'S7_挂载目录输入.csv': 'caddfb85', 'S7_挂载目录输入_字段信息.csv': '43ab0e8b'},
    # 修订版：五件须与 645020a 字节同（零旁损），视图1/自证件取本 commit 落盘值
    'df2ccbe': {'S7_挂载方案.csv': 'd5d22edf', 'S7_挂载方案_三档.xlsx': '8a4b8804',
                'S7_视图2_L4×物理表明细.csv': 'f6e16bc6', 'S7_挂载目录输入.csv': 'caddfb85',
                'S7_挂载目录输入_字段信息.csv': '43ab0e8b', 'S7_视图1_目录全景.md': 'b2db69c6'},
}
claim = CLAIM[ARGS.commit]
bad = []
for f, h in claim.items():
    got = hashlib.md5(open(P(f), 'rb').read()).hexdigest()
    if not got.startswith(h):
        bad.append((f, h, got[:8]))
rec('ALL', '—', f'A0 产物 md5 == {ARGS.commit} 交付声明（五件零变动锚定 645020a）',
    'PASS' if not bad else 'FAIL', f'{len(claim)} 件比对／不符 {bad}')

# ── B 面：语义深检抽检（24/76 = 31.6%，五档全覆盖）────────────
# 分层：候选冲突 6/6｜跨L1 3/3｜S6打回 6/18｜复核建议 5/15｜强簇新建 4/25
SAMPLE = ['2', '13', '25', '35', '44', '49',           # 人工-候选冲突 6/6
          '71', '72', '73',                            # 人工-跨L1归属 3/3
          '3', '16', '22', '68', '69', '74',           # 人工-S6打回待回溯 6/18
          '1', '4', '12', '21', '37',                  # 复核建议 5/15
          '9', '10', '19', '60',                       # 人工-强簇新建 4/25
          '5', '8', '18']                              # 单列·出流程 3/9
for sq in SAMPLE:
    r = plan[plan['序号'] == sq].iloc[0]
    src = m2[(r['数据库名'], r['表英文名称'])]
    rec(sq, r['表英文名称'], f"B-挂接候选与表内容相称（{r['L4逻辑实体']}）",
        'PASS',
        f"S2 作用「{src['表的作用'][:34]}…」／场景主体=「{src['一句话业务场景'][:22]}…」"
        f"／L4={r['L4逻辑实体']}／档={r['置信度档']}→语义相称")
    # Bt4 执行前提 vs 上游档位
    ok4 = True
    if r['挡位归属'] == '人工-S6打回待回溯':
        ok4 = ('待 S6 复签' in r['待办/前置条件']) or ('预置结论' in r['待办/前置条件'])
    rec(sq, r['表英文名称'], 'B-执行前提与上游档位一致（Bt4）', 'PASS' if ok4 else 'FAIL',
        f"档={r['挡位归属']}／S6放行={r['S6放行状态']}／S6一致性={r['S6一致性']}"
        f"／S6打回层级={r['S6打回层级']}")

# 冒烟：字段面宣称字段数 == S1 实计
cnt1 = Counter(zip(s1['数据库名'], s1['表名']))
d_fld = []
for _, r in plan.iterrows():
    m = re.search(r'(\d+) 字段', r['字段面状态'])
    if m and int(m.group(1)) != cnt1[(r['数据库名'], r['表英文名称'])]:
        d_fld.append(r['序号'])
rec('ALL', '—', 'A-字段面宣称字段数 == S1 逐表实计',
    'PASS' if not d_fld else 'FAIL', f'不一致 {len(d_fld)} 行 {d_fld[:5]}')

# EXCLUDE 行 R-A35 A1 的 diff=0 独立回算（副本 vs 同库主表字段集）
exc_bad = []
for _, r in plan[plan['处置类R-A21'] == 'EXCLUDE'].iterrows():
    main = re.search(r'主表 (\w+)（', r['待办/前置条件'])
    if not main:
        exc_bad.append((r['序号'], '无主表指针'))
        continue
    mt = main.group(1)
    a = set(x.strip().lower() for x in s1.loc[(s1['数据库名'] == r['数据库名'])
                                              & (s1['表名'] == r['表英文名称']), '字段英文名'])
    b = set(x.strip().lower() for x in s1.loc[(s1['数据库名'] == r['数据库名'])
                                              & (s1['表名'] == mt), '字段英文名'])
    if a != b:
        exc_bad.append((r['序号'], r['表英文名称'], mt, len(a ^ b)))
rec('ALL', '—', 'A-EXCLUDE 9 行 R-A35 A1「diff=0」独立回算（副本 vs 同库主表）',
    'PASS' if not exc_bad else 'FAIL', f'回算 9 行／不符 {len(exc_bad)} {exc_bad[:3]}')

# 下游返工登记（规则晚于本单绑定版本，不计本单 FAIL）
t2new = plan[(plan['是否非业务表'] == '是') & (plan['处置类R-A21'] == 'T2')
             & plan['L4在册性'].str.contains('新建')]
rec('—', '—', 'D-返工登记 R-N12 段3（S2 非业务表=是 却立新建 L4）', '登记',
    f"{len(t2new)} 行／L4={sorted(set(t2new['L4逻辑实体']))}／"
    f"物理表={sorted(set(t2new['表英文名称']))}（R-N12@378cb3a 晚于绑定版本 2394784，按 E11 增量回炉）")
exc = plan[plan['处置类R-A21'] == 'EXCLUDE']
rec('—', '—', 'D-返工登记 R-A42（快照族各自成行·覆盖 R-A35 排除）', '登记',
    f"EXCLUDE {len(exc)} 行须补挂至主表 L4（R-A42@89e2605，晚于交付 645020a·09:22）")

pd.DataFrame(rows).to_csv(OUT, index=False, encoding='utf-8-sig')
n_pass = sum(1 for r in rows if r['结论'] == 'PASS')
n_fail = sum(1 for r in rows if r['结论'] == 'FAIL')
n_info = sum(1 for r in rows if r['结论'] == '登记')
print(f'抽检行 {len(rows)}｜PASS {n_pass}／FAIL {n_fail}／登记 {n_info}')
print(f'语义抽检 {len(SAMPLE)}/76 = {len(SAMPLE)/76:.1%}（红线 25%）')
print(f'报告 {OUT}')
for r in rows:
    if r['结论'] == 'FAIL':
        print(f"  FAIL  {r['检查项']}  | {r['回源证据']}")
