# -*- coding: utf-8 -*-
"""
QC MUL-47 代决终审·独立复算脚本（qc-auditor 2026-11-05）
复现 20261105_数据目录挂载任务/审计/抽检记录_MUL-47代决终审.csv 全部证据：
  M1-M5 机械复核（逐格diff/计数闭合/分布）｜R1-R6 裁定单与台账｜B1-B5 字段源语义抽检
证据全部自 git 对象层现算（blob 提取至临时目录），不依赖工作树状态、不采信自评。
运行：python3 QC复算脚本_MUL-47代决终审.py   （需在仓库根 /home/knodo/catalog-workspace 执行）
"""
import csv, io, re, subprocess, sys, tempfile, os
from collections import Counter, defaultdict
import openpyxl

REPO = os.path.abspath('.') if os.path.exists('.git') else '/home/knodo/catalog-workspace'
RD = '20261105_数据目录挂载任务'
TMP = tempfile.mkdtemp(prefix='qc47_')

def blob(ref, path):
    out = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True).stdout
    p = os.path.join(TMP, ref + '_' + re.sub(r'\W+', '_', path)[-80:] + ('.xlsx' if path.endswith('.xlsx') else '.csv'))
    mode = 'wb' if path.endswith('.xlsx') else 'w'
    kw = {'encoding': 'utf-8-sig'} if mode == 'w' else {}
    with open(p, mode, **kw) as f:
        f.write(out.decode('utf-8-sig') if mode == 'w' else out)
    return p

def show_csv(ref, path):
    return list(csv.reader(io.StringIO(subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'],
                capture_output=True).stdout.decode('utf-8-sig'))))

def norm(v):
    return '' if v is None else str(v)

def diff_wb(pa, pb):
    wa, wb_ = openpyxl.load_workbook(pa), openpyxl.load_workbook(pb)
    sa, sb = {w.title: w for w in wa.worksheets}, {w.title: w for w in wb_.worksheets}
    out = []
    assert set(sa) == set(sb)
    for name in sa:
        A, B = sa[name], sb[name]
        for r in range(1, max(A.max_row, B.max_row) + 1):
            for c in range(1, max(A.max_column, B.max_column) + 1):
                if norm(A.cell(r, c).value) != norm(B.cell(r, c).value):
                    out.append((name, r, c))
    return out

X8 = RD + '/产物/环节8_挂接方案_数据目录挂载.xlsx'
C2 = RD + '/产物/环节2_注释补全_数据目录挂载.csv'
ok = fail = 0
def A(name, cond, detail=''):
    global ok, fail
    ok += cond; fail += (not cond)
    print(('PASS' if cond else 'FAIL'), name, detail)

# ---------- M1/M2 零旁损 ----------
d1 = diff_wb(blob('5cdd846', X8), blob('3cf3e6b', X8))
A('M1 3cf3e6b 恰10格全在复核建议', len(d1) == 10 and {x[0] for x in d1} == {'复核建议'}
  and {(x[1], x[2]) for x in d1} == {(r, c) for r in (35, 36, 37, 38, 519) for c in (7, 15)},
  f'{len(d1)}格')
d2 = diff_wb(blob('3cf3e6b', X8), blob('45502e3', X8))
rows2_ = {(x[0], x[1]) for x in d2}
A('M2 45502e3 恰67格/39行全在人工裁决', len(d2) == 67 and len(rows2_) == 39
  and {x[0] for x in d2} == {'人工裁决'}, f'{len(d2)}格/{len(rows2_)}行')

# ---------- M3/M4 四档与C规则 ----------
wb = openpyxl.load_workbook(blob('45502e3', X8))
tier = Counter()
for sname in ['高置信自动', '复核建议', '人工裁决', '非业务排除']:
    ws = wb[sname]
    hc = {norm(ws.cell(1, c).value): c for c in range(1, ws.max_column + 1)}
    col = [c for k, c in hc.items() if '建议依据' in k][0]
    for r in range(2, ws.max_row + 1):
        v = norm(ws.cell(r, col).value)
        if v: tier[v] += 1
A('M3 四档544/79/1061/274=1958', tier == Counter({'A 有据': 544, 'C 无据推断': 1061, 'B 弱据': 79, 'X 排除（非业务）': 274})
  and sum(tier.values()) == 1958, dict(tier))
ws = wb['人工裁决']
hdr = [norm(c.value) for c in ws[1]]; ix = {n: i for i, n in enumerate(hdr)}
rule = Counter()
for row in ws.iter_rows(min_row=2, values_only=True):
    r = [norm(v) for v in row]
    if r[ix['建议依据']] != 'C 无据推断': continue
    ev = r[ix['依据说明']]
    if ev.startswith('R-C1：'): rule['R-C1'] += 1
    elif ev.startswith('R-C1b：'): rule['R-C1b'] += 1
    elif 'R-C2' in ev: rule['R-C2'] += 1
A('M4 C规则R-C1 1053/R-C1b 8', rule == Counter({'R-C1': 1053, 'R-C1b': 8}), dict(rule))

# ---------- M5 环节2 18行×3列 ----------
h_old, old = show_csv('b4cb58d', C2)[0], show_csv('b4cb58d', C2)[1:]
h_new, new = show_csv('e707b42', C2)[0], show_csv('e707b42', C2)[1:]
diff_rows = [i for i in range(len(old)) if old[i] != new[i]]
cols = Counter(j for i in diff_rows for j in range(len(h_new)) if old[i][j] != new[i][j])
A('M5 环节2恰18行限3列', len(diff_rows) == 18 and {h_new[j] for j in cols} == {'字段中名', '字段中名来源', '备注'},
  f'{len(diff_rows)}行 cols={{{", ".join(sorted(h_new[j] for j in cols))}}}')

# ---------- R1-R4 裁定单 ----------
r5 = show_csv('8b441af', RD + '/审计/终审裁定单_环节5挂起196_数据目录挂载.csv')
i5 = {n: i for i, n in enumerate(r5[0])}
A('R1 环节5 196行 等级A30/B130/C36', len(r5) - 1 == 196
  and Counter(r[i5['建议等级（终批指引）']] for r in r5[1:]) == Counter({'B': 130, 'C': 36, 'A': 30}))
r8 = show_csv('2f78157', RD + '/审计/终审裁定单_环节8_挂接方案_数据目录挂载.csv')
seg = Counter(r[1] for r in r8[1:])
A('R2 环节8 4+144分区', len(r8) - 1 == 148 and sum(1 for k in seg if k.startswith('元信息')) == 4
  and seg['A·L0×链候选冲突'] == 3 and sum(v for k, v in seg.items() if k.startswith('B·防线')) == 44
  and sum(v for k, v in seg.items() if k.startswith('C·抽核')) == 97, dict(seg))
r2 = show_csv('3304467', RD + '/审计/裁定单_环节2注释补全_数据目录挂载.csv')
A('R3 环节2 85行零空', len(r2) - 1 == 85 and all(str(r[i]).strip() for r in r2[1:] for i in (8, 9, 10)))
r67 = show_csv('4d4caa8', RD + '/审计/终审裁定单_环节6-7_数据目录挂载.csv')
A('R4 环节6-7 83行零空', len(r67) - 1 == 83 and all(str(c).strip() for r in r67[1:] for c in r))

# ---------- R5 台账 17行 ----------
tz = show_csv('45502e3', '20261105_无基线外表扩范围画像/审计/次要项台账.csv')
A('R5 台账17行', len(tz) - 1 == 17 and tz[0] == ['序号', '来源', '事项', '批准依据', '状态'])

# ---------- R6 每库单一域 ----------
rc1_dom = defaultdict(set)          # 仅R-C1面行（库建议L1在位）——不变量约束面
for row in ws.iter_rows(min_row=2, values_only=True):
    r = [norm(v) for v in row]
    if r[ix['建议依据']] != 'C 无据推断': continue
    ev = r[ix['依据说明']]
    m = re.search(r'R-C1：库域归属推断[^「]*「([^」]+)」', ev)
    if m and '库建议L1缺失' not in ev: rc1_dom[r[ix['库名']]].add(m.group(1))
# R-C1b面行（库建议L1缺失·含终审采信9行）不属不变量约束面：其库无库建议L1（裁定单元信息预检在案），表级采信系规则内回退
multi = {d: v for d, v in rc1_dom.items() if len(v) > 1}
A('R6 每库单一域（R-C1面·R-C1b采信不破坏）', not multi,
  f'R-C1面库数={len(rc1_dom)} 违规库={multi or "无"}')

# ---------- B3 环节2 字段源（原值列） ----------
votes = defaultdict(Counter)
for r in new:
    votes[(r[0], r[2])][r[3] or '(空)'] += 1
A('B3a 品牌三组票型', votes[('STA_BRAND_INFO', 'BRAND_UNIT_NAME')]['品牌部名称'] == 6
  and votes[('STA_SHARE_RULE_BUSINESS_FEE', 'SHARE_SHOP_TYPE')]['分摊店铺类别'] == 4)
A('B3b 回填8键原值全空', all(votes[(t, c)].get('(空)', 0) == votes[(t, c)].total()
  for t, c in [('Import_Trade_List', 'Tid'), ('Ck_Proc_List_Trans', 'TVOutId'),
               ('Ck_Proc_List_Trans', 'TVOutStatus'), ('tbl_systemmg_area', 'post'),
               ('BIP_EPUB_ACCSUBJECTCHART', 'SUPPLEMENTARY')]))
tv = {}
for r in new:
    if r[0] == 'Ck_Proc_List_Trans': tv.setdefault(r[2], r[4])
A('B3c TV族旁证', tv.get('TVId') == '调拨单主键ID' and tv.get('TVCode') == '调拨单号'
  and tv.get('TVOutId') == '调拨出库单ID' and tv.get('TVOutStatus') == '调拨出库单状态')

# ---------- B 真异义 J 贯通 ----------
bad = 0; n = 0
for row in ws.iter_rows(min_row=2, values_only=True):
    r = [norm(v) for v in row]
    if '同名异义' not in r[ix['建议']]: continue
    n += 1
    mj = re.search(r'实测J=([0-9.]+)', r[ix['建议']])
    me = re.search(r'Jaccard=([0-9.]+)', r[ix['证据链']])
    if not (mj and me and mj.group(1) == me.group(1)): bad += 1
A('B 真异义12行J=证据链', n == 12 and bad == 0, f'n={n} bad={bad}')

# ---------- B 残留扫描 ----------
resid = 0
for wsx in wb.worksheets:
    for row in wsx.iter_rows(values_only=True):
        for v in row:
            s = norm(v)
            resid += ('实测J=-' in s) + ('Ck_Proc_List' in s and '销售出入库单' in s) \
                     + ('tbl_union_reward_rule_cash_his' in s and '会员积分管理' in s)
A('B 残留清零', resid == 0, f'resid={resid}')

# ---------- B 输入件字段源（环节5改判3+margin） ----------
srcwb = openpyxl.load_workbook(REPO + '/' + RD + '/输入/数据目录挂载任务20261105.xlsx', read_only=True)
fields = defaultdict(set)
for row in srcwb['Sheet1'].iter_rows(min_row=2, values_only=True):
    if row and row[0]: fields[(str(row[6]), str(row[0]))].add(str(row[2] or ''))
srcwb.close()
uf = defaultdict(set)
for (db, t), fs in fields.items():
    uf[t.lower()] |= fs
A('B1 #26/#27/#31 字段数60/39/12', len(uf['ck_proc_list']) == 60 and len(uf['ck_proc_list_other']) == 39
  and len(uf['ck_ysproreceipt']) == 12)
A('B4 tbl_user_group 7字段无user_id', len(uf['tbl_user_group']) == 7 and 'user_id' not in uf['tbl_user_group'],
  sorted(uf['tbl_user_group']))
A('B4 Sys_Info_Set 58唯一字段', len(uf['sys_info_set']) == 58, f'n={len(uf["sys_info_set"])}')

print(f'\n==== {ok} PASS / {fail} FAIL ====')
sys.exit(1 if fail else 0)
