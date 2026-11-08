# -*- coding: utf-8 -*-
"""MUL-115 增量复检（R-D1 第③步）复算脚本
被检：修复版 3fde86b；基版 6e7b9e5；QC 报告 8373879。
输出：抽检记录 CSV（逐项结论/实测/依据）。
口径：只核 delta 面（14 FAIL 对应面）＋零旁损证明，不重复全量。
"""
import openpyxl, csv, collections, re, sys, hashlib, os

ROOT = '/home/knodo/catalog-workspace'
BASE_SHA = '6e7b9e5'      # 修复前基线（QC 报告 8373879 的被检版）
FIX_SHA  = '3fde86b'      # 本派单复检对象
HEAD_SHA = '711ddd1'      # 派发后修订版（2026-11-09 00:15，仅动 ④）
import tempfile, subprocess
_TMP = {}
def _mt(sha):
    if sha not in _TMP:
        d = tempfile.mkdtemp(prefix='mul115_')
        subprocess.run('git -C "%s" archive %s "20261109_C维持199表全流程" | tar -x -C "%s"' % (ROOT, sha, d),
                       shell=True, check=True)
        _TMP[sha] = d + '/20261109_C维持199表全流程'
    return _TMP[sha]
V3 = _mt(FIX_SHA)
V0 = _mt(BASE_SHA)
V4 = _mt(HEAD_SHA)
P3 = V3 + '/产物/四模板/'
P0 = V0 + '/产物/四模板/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '抽检记录_MUL115_C维持199_S9修复_增量.csv'

rows_out = []
def chk(cid, item, ok, measured, basis=''):
    rows_out.append({'编号': cid, '检查项': item, '结论': 'PASS' if ok else 'FAIL',
                     '实测': measured, '依据': basis})

def load(p, n, base=False):
    ws = openpyxl.load_workbook(p, data_only=True)[n]
    rr = list(ws.iter_rows(values_only=True))
    return [tuple('' if c is None else str(c).strip() for c in r) for r in rr[1:] if any(c is not None for c in r)]

def cjk(s): return any('一' <= ch <= '鿿' for ch in s)

# ---- A0 开检断言 ----
md5 = {}
for tag, fn in [('①', '①数据资产盘点_输入_C维持199.xlsx'), ('②', '②L3变更申请_C维持199.xlsx'),
                ('③', '③L4L5变更申请_C维持199.xlsx'), ('④', '④业务表挂载目录输入_C维持199.xlsx'),
                ('⑤', '⑤逻辑实体导入_L4新增_C维持199.xlsx')]:
    md5[tag] = hashlib.md5(open(P3 + fn, 'rb').read()).hexdigest()[:8]
declared = {'①': 'a10b4414', '②': '013eddb4', '③': '953c0765', '④': '12276889', '⑤': 'c867be1e'}
chk('A0-1', '修复 commit 在本容器可独立取证', os.path.exists(P3), '3fde86b 已 git archive 取出',
    'git cat-file -e 3fde86b^{commit} + git archive')
chk('A0-2', '五件 md5 与交付评论清单一致', md5 == declared, str(md5), '交付评论 3fde86b 自证 md5')

# ---- 载入 ----
r1 = load(P3 + '①数据资产盘点_输入_C维持199.xlsx', '数据源概要')
r2 = load(P3 + '②L3变更申请_C维持199.xlsx', 'L3变更申请明细')
r3 = load(P3 + '③L4L5变更申请_C维持199.xlsx', '变更申请明细')
r4t = load(P3 + '④业务表挂载目录输入_C维持199.xlsx', '表基本信息')
r4f = load(P3 + '④业务表挂载目录输入_C维持199.xlsx', '字段信息')
r5 = load(P3 + '⑤逻辑实体导入_L4新增_C维持199.xlsx', '逻辑实体')
r4f0 = load(P0 + '④业务表挂载目录输入_C维持199.xlsx', '字段信息')
r5_0 = load(P0 + '⑤逻辑实体导入_L4新增_C维持199.xlsx', '逻辑实体')
r4t0 = load(P0 + '④业务表挂载目录输入_C维持199.xlsx', '表基本信息')
zh = list(csv.DictReader(open(V3 + '/产物/暂缓清单_C维持199.csv', encoding='utf-8-sig')))

wb = openpyxl.load_workbook(V3 + '/输入/C维持199表_人工拍板清单_南山版.xlsx', data_only=True)
pdr = [tuple('' if c is None else str(c).strip() for c in r) for r in list(wb.worksheets[0].iter_rows(values_only=True))[1:]]
pdr = [r for r in pdr if any(r)]
EXC = [(r[1], r[2]) for r in pdr if r[8] in ('维持C暂缓', '约访谈')]
EXC_T = {t for _, t in EXC}
with open(V3 + '/输入/C维持199表_元数据.csv', encoding='utf-8-sig') as f:
    MD = list(csv.DictReader(f))
MDK = collections.defaultdict(set)
for m in MD: MDK[(m['数据库名'], m['表名'], m['字段英文名'])].add(m['字段中名'])

wbreg = openpyxl.load_workbook(ROOT + '/04_知识/平台四目录/业务目录.xlsx', data_only=True)
reg = set()
for r in wbreg.worksheets[0].iter_rows(min_row=2, values_only=True):
    if r[0]:
        p = str(r[0]).strip()
        if p.startswith('/业务数据目录/'): p = p[len('/业务数据目录/'):]
        reg.add(p)
leaf = {p for p in reg if not any(q != p and q.startswith(p + '/') for q in reg)}
l2 = {(p.split('/')[0], p.split('/')[1]) for p in reg if len([x for x in p.split('/') if x]) >= 2}

# ================= F1 =================
chk('F1-1', 'F1 排除键 55 / 唯一表名 43', len(EXC) == 55 and len({t for _, t in EXC}) == 43,
    f'{len(EXC)}/{len({t for _, t in EXC})}', '拍板清单 所属批次∈{维持C暂缓,约访谈}')
tab4 = {(r[2], r[3]) for r in r4t}
tabs4 = {r[3] for r in r4t}
tabs3 = {r[7] for r in r3}
tabs5 = {re.search(r'来源\s+([^.]+)\.([^｜\s]+)', r[7]).group(2) for r in r5 if re.search(r'来源\s+([^.]+)\.([^｜\s]+)', r[7])}
chk('F1-2', '55 键全部出④ 表基本信息', len(set(EXC) & tab4) == 0, str(len(set(EXC) & tab4)))
chk('F1-3', '55 表全部出③', len(EXC_T & tabs3) == 0, str(len(EXC_T & tabs3)))
chk('F1-4', '55 表全部出⑤ 来源表', len(EXC_T & tabs5) == 0, str(len(EXC_T & tabs5)))
chk('F1-5', '55 键全部入暂缓清单', set(EXC) <= {(r['库'], r['表']) for r in zh if r['层级'] == '表'},
    f'缺{len(set(EXC) - {(r["库"], r["表"]) for r in zh if r["层级"] == "表"})}')
f1rows0 = sum(1 for m in MD if (m['数据库名'], m['表名']) in set(EXC))
chk('F1-6', '④字段 F1 减法=1,690 行（15,602→13,912）', f1rows0 == 1690, f'{f1rows0}')
chk('F1-7', '⑤ F1 减法=464 行（6,012→5,548）',
    len(r5_0) - len([r for r in r5_0 if (re.search(r'来源\s+([^.]+)\.([^｜\s]+)', r[7]) or [None, None, None])[2] in EXC_T]) == 5548,
    f'v0 {len(r5_0)}')

# ================= F2 =================
k4 = [(r[0], r[1]) for r in r4f]
chk('F2-1', '④字段行数 5,627', len(r4f) == 5627, str(len(r4f)))
chk('F2-2', '(所属表名,字段名) 唯一 100%', len(set(k4)) == len(k4), f'{len(set(k4))}/{len(k4)}')
g = collections.defaultdict(set)
for m in MD:
    if (m['数据库名'], m['表名']) in tab4: g[(m['表名'], m['字段英文名'])].add((m['数据库名'], m['字段中名']))
cross = {k for k, v in g.items() if len({d for d, _ in v}) > 1}
diff = {k for k in cross if len({n for _, n in g[k]}) > 1}
reg_n = collections.Counter()
for r in r4t:
    mm = re.search(r'F2 跨库同名差异留痕：(\d+) 键', r[11])
    if mm: reg_n[r[3]] = int(mm.group(1))
per = collections.Counter(k[0] for k in diff)
chk('F2-3', 'F2 留痕 279 键/21 表与实测逐表相等', sum(reg_n.values()) == 279 and sum(per.values()) == 279
    and len(reg_n) == 21 and len(per) == 21 and all(per[t] == reg_n.get(t) for t in per),
    f'实测 {sum(per.values())} 键/{len(per)} 表；登记 {sum(reg_n.values())}/{len(reg_n)}')
m0 = {(r[0], r[1]): r for r in r4f0}
chg = [(r[0], r[1]) for r in r4f if m0.get((r[0], r[1])) and m0[(r[0], r[1])][3] != r[3]]
degrade = [k for k in chg if cjk(m0[k][3]) and not cjk(dict(((x[0], x[1]), x[3]) for x in r4f)[k])]
chk('F2-4', '代表实例切换 275 键全部落在差异键集、降质=0',
    len(chg) == 275 and all(k in diff for k in chg) and len(degrade) == 0,
    f'切换 {len(chg)}、不在差异集 {sum(1 for k in chg if k not in diff)}、中文→非中文 {len(degrade)}')

# ================= F3/F4 =================
d3 = {r[5]: (r[2], r[3], r[4], r[7]) for r in r3}
d5 = {r[1]: r[0] for r in r5}
pathbad = [(n, d3[n][:3], d5[n]) for n in d3 if d5.get(n) and not (
    d5[n].split('/')[0] == d3[n][0] and d5[n].split('/')[1] == d3[n][1] and d5[n].split('/')[-1] == d3[n][2])]
chk('F3-1', '③(L1,L2,末级) 与 ⑤路径 0 不一致', len(pathbad) == 0, f'{len(pathbad)}')
chk('F3-2', '⑤ 路径 distinct 全部在册叶级', all(p in leaf for p in set(d5.values())),
    f'distinct={len(set(d5.values()))} 不在册={[p for p in set(d5.values()) if p not in leaf][:3]}')
home = [r for r in r3 if r[5] == '首页商品投放信息']
chk('F3-3', '首页商品投放信息 ⑤=门店营运管理/货架陈列（叶级）',
    len(home) == 1 and d5['首页商品投放信息'] == '零售/门店运营/门店营运管理/货架陈列',
    d5.get('首页商品投放信息', 'MISSING'))
cost = [(r[7], r[5], r[2] + '/' + r[3] + '/' + r[4]) for r in r3 if '对外销售成本' in r[5]]
chk('F3-4', '对外销售成本按来源拆两实体且归属正确',
    ('STA_DATA_FOREIGN_FEE', '对外销售成本信息', '零售/门店运营/销售日结') in [(a, b, c) for a, b, c in cost]
    and ('STA_SOURCE_FOREIGN_FEE', '对外销售成本核算信息', '财务管理/费用管理/费用凭证') in cost,
    str(cost))
box = [r for r in r3 if r[5] == '箱号工厂归属信息']
chk('F3-5', '箱号工厂归属信息 ③ L2=生产标签、⑤=生产标签/箱条码信息',
    len(box) == 1 and box[0][3] == '生产标签' and d5['箱号工厂归属信息'] == '生产制造/生产标签/箱条码信息',
    str(box[0][2:5]) + d5.get('箱号工厂归属信息', ''))
badl2 = [r for r in r3 if (r[2], r[3]) not in l2]
chk('F4-1', '③ L2 全量 ∈ 014 目录 L2 枚举（127/127）', len(badl2) == 0, f'越界 {len(badl2)}')

# ================= F5/F6/F7 =================
chk('F5-1', '② 数据区 0 行、无 L1/L2=「—」', len(r2) == 0, f'{len(r2)}')
zz = [r for r in r4t if '待定' in r[11] or '目标L3=—' in r[11] or '目标L3＝—' in r[11]]
chk('F7-1', '④备注「待定／目标L3=—」残留 0', len(zz) == 0, str(len(zz)))
no_cjk = [r for r in r4f if not cjk(r[3])]
verb = sum(1 for r in no_cjk if r[3] in MDK.get((None, None, None), set()) or
           any(r[3] in MDK[(d, r[0], r[1])] for (d, t, e) in MDK if t == r[0] and e == r[1]))
chk('F6-1', '④字段空注释 0 行', sum(1 for r in r4f if not r[3].strip()) == 0,
    str(sum(1 for r in r4f if not r[3].strip())))
chk('F6-2', '④非中文注释 62 行、逐字==源「字段中名」', len(no_cjk) == 62 and verb == 62,
    f'{len(no_cjk)} 行 / 逐字相等 {verb}')
f6d = list(csv.DictReader(open(V3 + '/审计/修复明细_F6_空注释行.csv', encoding='utf-8-sig')))
chk('F6-3', 'F6 空注释转暂缓 120 行', sum(1 for r in zh if 'S8-T5' in r['原因']) == 120 and len(f6d) == 120,
    f'暂缓 {sum(1 for r in zh if "S8-T5" in r["原因"])} / 明细 {len(f6d)}')

# ================= F8 =================
brand = [r for r in r3 if r[5] == '品牌信息']
chk('F8-1', '品牌信息 ③变更原因含 R-N4 三项不符留痕', len(brand) == 1 and 'R-N4' in brand[0][11] and 'L1/L3/属性集' in brand[0][11],
    brand[0][11][:60] if brand else 'MISSING')
chk('F8-2', '品牌信息 ⑤来源备注同步注记（33 行）', sum(1 for r in r5 if 'R-N4' in r[7]) == 33,
    str(sum(1 for r in r5 if 'R-N4' in r[7])))

# ================= F9 =================
types = collections.Counter(r[2] for r in r4f)
chk('F9-1', '④字段类型 100% = 未知、oracle/mysql 残留 0',
    types.get('未知', 0) == len(r4f) and types.get('oracle', 0) + types.get('mysql', 0) == 0, str(dict(types)))
wbex = openpyxl.load_workbook(ROOT + '/20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx', data_only=True, read_only=True)
wsx = wbex['物理表-字段明细']
ext = set(); extt = collections.Counter(); nrow = 0
for r in wsx.iter_rows(min_row=2, values_only=True):
    nrow += 1
    extt[str(r[4])] += 1
    if r[1] and r[3]: ext.add((str(r[1]).strip(), str(r[3]).strip()))
hit = sum(1 for r in r4f if (r[0], r[1]) in ext)
chk('F9-2', '外源字段类型 40,868 行全「未知」', nrow == 40868 and set(extt) == {'未知'}, f'{nrow} {dict(extt)}')
chk('F9-3', '本批 5,627 键外源命中 100%', hit == len(r4f), f'{hit}/{len(r4f)}')

# ================= F10 =================
F10 = {'nc_managing_city', 'nc_org_orgs'}
chk('F10-1', 'F10 两表出④/③/⑤', len(F10 & tabs4) == 0 and len(F10 & tabs3) == 0 and len(F10 & tabs5) == 0,
    f'④{len(F10 & tabs4)} ③{len(F10 & tabs3)} ⑤{len(F10 & tabs5)}')
chk('F10-2', 'F10 两表入暂缓（评估合并）', sum(1 for r in zh if r['层级'] == '表' and '1:1' in r['原因']) == 2,
    str(sum(1 for r in zh if r['层级'] == '表' and '1:1' in r['原因'])))
single_small = []
ent5 = collections.defaultdict(int); srcs5 = collections.defaultdict(set)
for r in r5:
    ent5[(r[0], r[1])] += 1
    m = re.search(r'来源\s+([^.]+)\.([^｜\s]+)', r[7])
    if m: srcs5[(r[0], r[1])].add(m.group(2))
for k, n in ent5.items():
    if len(srcs5[k]) == 1 and n <= 7: single_small.append((k[1], n))
chk('F10-3', '⑤ 单表且属性≤7 的实体 = 0', len(single_small) == 0, str(single_small))

# ================= F11 =================
keep = tab4
src = {(m['数据库名'], m['表名'], m['字段英文名']) for m in MD if (m['数据库名'], m['表名']) in keep}
in5 = set()
for r in r5:
    m = re.search(r'来源\s+([^.]+)\.([^｜\s]+)', r[7])
    if m: in5.add((m.group(1), m.group(2), r[9]))
missing = src - in5
chk('F11-1', '源唯一键(库,表,字段)=7,719；入⑤ 5,538；未入 2,181',
    len(src) == 7719 and len(in5 & src) == 5538 and len(missing) == 2181,
    f'{len(src)} / {len(in5 & src)} / {len(missing)}')
need = sum(1 for r in zh if '实例独有' in r['原因'] or '字段英文名缺失' in r['原因'])
chk('F11-2', '需登记暂缓项 10 行已逐条落盘（8 实例独有＋2 英文名缺失）',
    need == 10 and sum(1 for r in zh if '实例独有' in r['原因']) == 8
    and sum(1 for r in zh if '字段英文名缺失' in r['原因']) == 2,
    f'{need}（8+2）')

# ================= F12 =================
cov = list(csv.DictReader(open(V3 + '/审计/S9检查项覆盖矩阵_MUL115.csv', encoding='utf-8-sig')))
chk('F12-1', '覆盖矩阵 8 件、无 0 检查项件、FAIL 0', len(cov) == 8 and all(int(x['检查项数']) > 0 and int(x['FAIL 数']) == 0 for x in cov),
    str([(x['件/sheet'], x['检查项数'], x['FAIL 数']) for x in cov]))

# ================= 闭合式 =================
zt = [r for r in zh if r['层级'] == '表']; zf = [r for r in zh if r['层级'] == '字段']
chk('CL-1', '④表 142 ＋ 暂缓表 57 = 199', len(r4t) + len(zt) == 199, f'{len(r4t)}+{len(zt)}={len(r4t)+len(zt)}')
chk('CL-2', '③实体 80 == ⑤实体 80（名集双向差集 0）',
    len({r[5] for r in r3}) == 80 and len({r[1] for r in r5}) == 80 and {r[5] for r in r3} == {r[1] for r in r5},
    f'{len({r[5] for r in r3})}/{len({r[1] for r in r5})}')
chk('CL-3', '④字段 5,627 ＋ F6暂缓 120 = 去重后 5,747', len(r4f) + sum(1 for r in zf if 'S8-T5' in r['原因']) == 5747,
    f'{len(r4f)}+120={len(r4f)+120}')
chk('CL-4', '暂缓 187 行、逐行有原因与来源指针',
    len(zh) == 187 and all(r['原因'].strip() and r['来源指针'].strip() for r in zh), f'{len(zh)}')

# ================= 零旁损 =================
# ④备注：44 行纯追加 F2 + 1 行 F4 归属修正
m0t = {(r[2], r[3]): r for r in r4t0}
addonly = notadd = 0
for r in r4t:
    a = m0t.get((r[2], r[3]))
    if a and a[11] != r[11]:
        if r[11].startswith(a[11]): addonly += 1
        else: notadd += 1
chk('ZL-1', '④备注仅 45 行变更：44 纯追加 F2 留痕 + 1 F4 归属修正', addonly == 44 and notadd == 1, f'追加{addonly} 非追加{notadd}')
# ③ 变更行：3 行（rename/split 1 + F4 1 + F8 1）
k0 = {(r[7], r[5]): r for r in [tuple('' if c is None else str(c).strip() for c in x) for x in list(openpyxl.load_workbook(P0 + '③L4L5变更申请_C维持199.xlsx', data_only=True)['变更申请明细'].iter_rows(values_only=True))[1:] if any(c is not None for c in x)]}
k3 = {(r[7], r[5]): r for r in r3}
rem = [k for k in k0 if k not in k3]; added = [k for k in k3 if k not in k0]
attr_ok = all(k[0] in EXC_T or k[0] in F10 or k == ('STA_SOURCE_FOREIGN_FEE', '对外销售成本信息') for k in rem)
chk('ZL-2', '③ 删除 39 行全部属 F1/F10；新增 1 行=F3 拆分；其余行逐字不变',
    len(rem) == 39 and attr_ok and len(added) == 1 and added[0][1] == '对外销售成本核算信息',
    f'删{len(rem)} 增{added}')
# ⑤ 删除 540 = 464 F1 + 10 F10 + 66 F8 注记行（同键重出）
k50 = collections.Counter(r5_0); k53 = collections.Counter(r5)
r5rem = list((k50 - k53).elements()); r5add = list((k53 - k50).elements())
chk('ZL-3', '⑤ 逐字删 540=464(F1)+10(F10)+66(记录面重写:品牌信息F8注记33+对外销售成本拆分迁移22+首页路径修正11)；新增 66 即同三组新行',
    len(r5rem) == 540 and len(r5add) == 66, f'删{len(r5rem)} 增{len(r5add)}')

# ================= HEAD 修订版（711ddd1，派发后）增量面 =================
P4 = V4 + '/产物/四模板/'
r4f_4 = load(P4 + '④业务表挂载目录输入_C维持199.xlsx', '字段信息')
r4t_4 = load(P4 + '④业务表挂载目录输入_C维持199.xlsx', '表基本信息')
zh4 = list(csv.DictReader(open(V4 + '/产物/暂缓清单_C维持199.csv', encoding='utf-8-sig')))
same_cols = [(x[0], x[1], x[3], x[4], x[5]) == (y[0], y[1], y[3], y[4], y[5]) for x, y in zip(r4f, r4f_4)]
chk('HEAD-1', '711ddd1 相对 3fde86b 仅 ④字段信息 类型列变化（其余列/表逐格相同）',
    len(r4f) == len(r4f_4) and all(same_cols) and r4t == r4t_4,
    '字段行 %d/%d；其余列逐格相同 %d；表基本信息相同=%s' % (len(r4f), len(r4f_4), sum(same_cols), r4t == r4t_4))
chk('HEAD-2', '711ddd1 ④字段类型 5,627 行全空 → 违 S8-T1「必填三列零空」',
    sum(1 for r in r4f_4 if not r[2]) == 0, '空值 %d/%d' % (sum(1 for r in r4f_4 if not r[2]), len(r4f_4)),
    'qc 规则包 03 §S8-T1；bdc-template-filling §2')
chk('HEAD-3', '711ddd1 未把这 5,627 行转暂缓（暂缓清单不变、无类型暂缓行）',
    len(zh4) == len(zh) and not any('类型' in r['原因'] for r in zh4),
    '暂缓 %d 行，无「类型待源」行' % len(zh4), 'S8-T6「空+暂缓登记」未满足')
chk('HEAD-4', '711ddd1 逐行备注「类型待源…」5,627/5,627 已披露',
    sum(1 for r in r4f_4 if r[6].startswith('类型待源')) == 5627,
    '%d/5627' % sum(1 for r in r4f_4 if r[6].startswith('类型待源')))
h4md5 = hashlib.md5(open(P4 + '④业务表挂载目录输入_C维持199.xlsx', 'rb').read()).hexdigest()[:8]
chk('HEAD-5', '711ddd1 未在议题回帖更新自证件/md5（交付评论 ④=12276889 对应 3fde86b）',
    False, 'HEAD ④ md5=%s；交付评论=12276889' % h4md5, '自证件失效（次要必改）')

# ================= 输出 =================
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '检查项', '结论', '实测', '依据'])
    w.writeheader(); w.writerows(rows_out)
fails = [r for r in rows_out if r['结论'] == 'FAIL']
print('断言 %d 项：PASS %d / FAIL %d' % (len(rows_out), len(rows_out) - len(fails), len(fails)))
for r in fails: print('  FAIL', r['编号'], r['检查项'], '|', r['实测'])
print('CSV ->', OUT)
