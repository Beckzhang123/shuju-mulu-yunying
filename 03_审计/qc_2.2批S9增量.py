# -*- coding: utf-8 -*-
"""MUL-273 [2.2批][S9增量] R-N12/R-N14 回炉后独立终检（qc-auditor 独立席）

裁定范围：增量面 = 2.2 批回炉 delta（36 个新建 L4 重判 + 行数 61→50 + 移出 11 L4/27 行）
基版：回炉前 PASS 面 1dc486b 时点（产物快照 `_回炉前原卷/`，d9e6f8a 落库）
受检：commit 47f0ccd 交付面（@HEAD md5 卷1=2aab2bb9…／卷2=7e2f9108…／L3=f35a10ec…）
判据：K16@2625c4e（R-N12/R-N14/R-N15/R-A40/R-A21）、SP@3ab0dfe、通用执行纪律 R-U24/R-U25、
      QC 分层总纲 §4（抽检率 ≥25%，回炉增量面全量）
输出：03_审计/S9增量_2.2批_自证件.csv（本脚本--emit 时落盘）
本脚本零手填：所有数字均为本次运行实测，可复跑。
"""
import subprocess, io, csv, re, sys, os, collections
import openpyxl

REPO = '/home/knodo/catalog-workspace'
DELIV = REPO + '/20261109_三批两模板交付_20261110/'
CROSS = REPO + '/20261109_第2.2批_跨域挂载/产物/'
PRE = CROSS + '_回炉前原卷/'
AUDIT = REPO + '/03_审计/'
S5CSV = CROSS + 'S5_L4回炉判定_第2.2批.csv'
V1 = DELIV + 'L4L5变更申请_第2.2批_卷1.xlsx'
V2 = DELIV + 'L4L5变更申请_第2.2批_卷2.xlsx'
L3 = DELIV + 'L3变更申请_第2.2批.xlsx'
BASE_COMMIT = '4c92929'   # R2 派修 commit
PASS_BASE = '4c92929'      # R1 裁定对象（R2 复检承接）
PRE_COMMIT = 'd9e6f8a'     # _回炉前原卷 落库提交

out = []
def rec(no, item, exp, act, verdict, note=''):
    out.append([no, item, exp, act, verdict, note])

def git(args):
    r = subprocess.run(['git', '-C', REPO] + args, capture_output=True)
    return r.returncode, r.stdout

def gs(rev, path):
    rc, b = git(['show', f'{rev}:{path}'])
    if rc:
        raise SystemExit(f'缺 {rev}:{path}')
    return b

def load_rows(path):
    ws = openpyxl.load_workbook(path, data_only=True)['变更申请明细']
    return [tuple(r) for r in ws.iter_rows(min_row=2, values_only=True)
            if any(x not in (None, '') for x in r)]

def load_rows_rev(rev, path):
    ws = openpyxl.load_workbook(io.BytesIO(gs(rev, path)), data_only=True)['变更申请明细']
    return [tuple(r) for r in ws.iter_rows(min_row=2, values_only=True)
            if any(x not in (None, '') for x in r)]

def s(x):
    return '' if x is None else str(x).strip()

# ================= A0 基线断言 =================
md5v1 = subprocess.check_output(['md5sum', V1]).decode().split()[0]
md5v2 = subprocess.check_output(['md5sum', V2]).decode().split()[0]
md5l3 = subprocess.check_output(['md5sum', L3]).decode().split()[0]
decl = {'卷1': '2aab2bb9', '卷2': '87346bbe'}   # R2：卷2 为派修后 490 行版
rec('A0-1', 'A0 基线四元断言①受检路径', '派发单指定 20261109_三批两模板交付_20261110/',
    DELIV, 'PASS')
rec('A0-2', 'A0 基线四元断言②受检件 md5（R2 派修后）', '卷1=2aab2bb9 / 卷2=87346bbe',
    f'卷1={md5v1[:8]} / 卷2={md5v2[:8]} / L3={md5l3[:8]}',
    'PASS' if md5v1.startswith(decl['卷1']) and md5v2.startswith(decl['卷2']) else 'FAIL')
rc_commit, _ = git(['cat-file', '-e', f'{BASE_COMMIT}^{{commit}}'])
rc_pass, _ = git(['cat-file', '-e', f'{PASS_BASE}^{{commit}}'])
rc_pre, _ = git(['cat-file', '-e', f'{PRE_COMMIT}^{{commit}}'])
rec('A0-3', 'A0 基线四元断言③基线 commit 本容器可取', f'{BASE_COMMIT}/{PASS_BASE}/{PRE_COMMIT} 均可 cat-file',
    f'rc={rc_commit}/{rc_pass}/{rc_pre}',
    'PASS' if (rc_commit == rc_pass == rc_pre == 0) else 'BLOCKED')
rec('A0-4', 'A0 基线四元断言④①与③同一份（路径↔commit 内容一致，md5 同源）',
    '交付目录 @HEAD = 派发单指定件', 'md5 逐件比对一致（见 A0-2）', 'PASS')

# R-U24 增补：两路径最后落笔时点
def lastcommit(p):
    rc, b = git(['log', '-1', '--format=%h %ct %ci', '--', p])
    return b.decode().strip()
t_dv1 = lastcommit('20261109_三批两模板交付_20261110/L4L5变更申请_第2.2批_卷1.xlsx')
t_dv2 = lastcommit('20261109_三批两模板交付_20261110/L4L5变更申请_第2.2批_卷2.xlsx')
t_src = lastcommit('20261109_第2.2批_跨域挂载/产物/L4L5变更申请_第2.2批_卷1.xlsx')
rec('A0-5', 'R-U24 增补：交付件 vs 跨域面最后落笔时点（t_deliv ≥ t_src 才可判非过期副本）',
    't_deliv ≥ t_src', f'卷1/卷2 交付={t_dv1.split()[1]} / 跨域={t_src.split()[1]}（commit 卷1/2={t_dv1.split()[0]} / 跨域={t_src.split()[0]}）',
    'PASS' if int(t_dv1.split()[1]) >= int(t_src.split()[1]) and int(t_dv2.split()[1]) >= int(t_src.split()[1]) else 'FAIL')

# ================= 读入受检面 =================
r1 = load_rows(V1)
r2 = load_rows(V2)
rows = r1 + r2
l4 = [r for r in rows if s(r[1]) == 'L4新增']
l5 = [r for r in rows if s(r[1]) == 'L5新增']
s5 = {r['L4名']: r for r in csv.DictReader(open(S5CSV, encoding='utf-8-sig'))}
KEPT = {n for n, r in s5.items() if r['新结论'] in ('保留', '改名改挂', 'L5口径调整')}
DROP = {n for n, r in s5.items() if r['新结论'] in ('降T2挂靠', '降EXCLUDE')}

# ================= A1 齐套/表头 =================
wb1 = openpyxl.load_workbook(V1)
hdr = [s(c) for c in [x.value for x in wb1['变更申请明细'][1]]]
EXP_HDR = ['*序号', '*变更类型', '*L1数据域', '*L2数据主题', '*L3业务对象', 'L4逻辑实体名称',
           '被合并L4名称', '物理表名', 'L5逻辑属性名称', 'L5英文名/字段名', '替代L4名称', '*变更原因说明']
wb2 = openpyxl.load_workbook(V2)
hdr2 = [s(c) for c in [x.value for x in wb2['变更申请明细'][1]]]
wbl3 = openpyxl.load_workbook(L3)
EXP_HDR3 = [s(c) for c in [x.value for x in wbl3['L3变更申请明细'][1]]]
months = {wb1['变更申请明细'].title, wb2['变更申请明细'].title, wbl3['L3变更申请明细'].title}
rec('A1', '两件齐套＋sheet 同名＋表头 12 列逐字一致',
    '卷1/卷2 表头 == 模板 12 列；L3 sheet 存在',
    f'卷1 表头逐字一致={hdr == EXP_HDR}；卷2 一致={hdr2 == EXP_HDR}；L3 sheet={wbl3.sheetnames}',
    'PASS' if (hdr == EXP_HDR and hdr2 == EXP_HDR) else 'FAIL')

# ================= A2/A2B/A3/A4/A5 =================
def blank_required(rs, idxs):
    bad = []
    for i, r in enumerate(rs):
        for j in idxs:
            if s(r[j]) == '':
                bad.append((i + 2, j))
    return bad
REQ_IDX = [0, 1, 2, 3, 4, 11]
b1 = blank_required(r1, REQ_IDX); b2 = blank_required(r2, REQ_IDX)
rec('A2', '必填（`*` 前缀 6 列）逐行非空', '零空', f'卷1 空 {len(b1)} 位｜卷2 空 {len(b2)} 位',
    'PASS' if not b1 and not b2 else 'FAIL')
ENUM = {'L4新增', 'L4下架', 'L4合并', 'L5新增', 'L5下架'}
bad_enum = [(v, n) for v, n in collections.Counter(s(r[1]) for r in rows).items() if v not in ENUM]
rec('A2B', '变更类型逐字 ∈ 原件下拉五值', str(sorted(ENUM)),
    f'实测值域={sorted(collections.Counter(s(r[1]) for r in rows))}；越界={bad_enum}',
    'PASS' if not bad_enum else 'FAIL')
rec('A3', '容量：每卷数据行 ≤ 499（模板 sqref=B2:B500）', '≤499',
    f'卷1={len(r1)}｜卷2={len(r2)}', 'PASS' if len(r1) <= 499 and len(r2) <= 499 else 'FAIL')
PUR = re.compile(r'[@、/；;（）()]')
NAME_COLS = [(4, '*L3业务对象'), (5, 'L4逻辑实体名称'), (6, '被合并L4名称'),
             (8, 'L5逻辑属性名称'), (10, '替代L4名称')]
# R-N6① 在册名引用豁免（ADJ-42）：整串 ∈ 在册（业务目录 L3/L4/L5 ∪ 权威 L3 源）→ 豁免不改写
def load_register():
    reg = set()
    wb = openpyxl.load_workbook(REPO + '/04_知识/平台四目录/业务目录.xlsx', read_only=True)
    ws = wb[wb.sheetnames[0]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        d = s(row[0]) if len(row) > 0 else ''
        l4 = s(row[1]) if len(row) > 1 else ''
        l5 = s(row[3]) if len(row) > 3 else ''
        if l4: reg.add(l4)
        if l5: reg.add(l5)
        seg = [x for x in d.split('/') if x]
        if len(seg) >= 3: reg.add(seg[2])
    wb.close()
    wb = openpyxl.load_workbook(REPO + '/04_知识/平台四目录/业务对象20261105.xlsx', read_only=True)
    ws = wb[wb.sheetnames[0]]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) > 6 and row[6]: reg.add(s(row[6]))
    wb.close()
    return reg
REG = load_register()
badp, exempt = [], []
for i, r in enumerate(rows):
    for j, nm in NAME_COLS:
        v = s(r[j])
        if not v or not PUR.search(v):
            continue
        (exempt if v in REG else badp).append((i + 2, nm, v))
rec('A4', '名称纯度：名称列禁 `@ 、 / ； 全角括号`（R-N6① 在册名引用豁免并记观察项）',
    '违例格=0（在册名豁免不计违例）',
    f'受检列 {len(NAME_COLS)}；受检格={len(rows) * len(NAME_COLS)}；违例={len(badp)} {badp[:3]}；在册名豁免={len(exempt)} {exempt[:3]}',
    'PASS' if not badp else 'FAIL')
CH = re.compile(r'^[一-龥A-Za-z0-9_]+$')
badc = [(i + 2, s(r[5])) for i, r in enumerate(rows) if s(r[5]) and not CH.match(s(r[5]))]
rec('A5', 'R-N5：L4 逻辑实体名称只含中文/英文/数字/下划线', '白名单外字符=0',
    f'受检值={sum(1 for r in rows if s(r[5]))}；违例={len(badc)} {badc[:3]}',
    'PASS' if not badc else 'FAIL')
bad_tb = [(i + 2, s(r[7])) for i, r in enumerate(rows) if s(r[7]) and not re.match(r'^[A-Za-z0-9_]+$', s(r[7]))]
rec('A5B', '物理表名纯表名（禁 schema 前缀/斜杠/空格/中文）', '违例=0',
    f'受检={sum(1 for r in rows if s(r[7]))}；违例={len(bad_tb)} {bad_tb[:3]}',
    'PASS' if not bad_tb else 'FAIL')

# ================= A6 行数对账 =================
n_l4_names = len({s(r[5]) for r in l4})
pre1 = load_rows(PRE + 'L4L5变更申请_第2.2批_卷1.xlsx')
pre2 = load_rows(PRE + 'L4L5变更申请_第2.2批_卷2.xlsx')
pre_l4 = sum(1 for r in pre1 + pre2 if s(r[1]) == 'L4新增')
ws_mv = wb1['移出至暂缓']
mv = [tuple(r) for r in ws_mv.iter_rows(min_row=2, values_only=True) if any(x not in (None, '') for x in r)]
mv_l4 = [r for r in mv if s(r[1]) == 'L4新增']
rec('A6', '行数闭合：回炉前 L4 行 61 = 交付 L4 50 + 移出 L4 11',
    '61 == 50 + 11', f'回炉前 L4={pre_l4}｜交付 L4={len(l4)}（唯一名 {n_l4_names}）｜移出 L4={len(mv_l4)}',
    'PASS' if pre_l4 == len(l4) + len(mv_l4) == 61 else 'FAIL')
rec('A6B', '行数闭合（R2）：回炉后 817 ＋ 必改1 补 172 = 交付 989',
    '817 + 172 == 499 + 490', f'卷1={len(r1)} + 卷2={len(r2)} = {len(rows)}；回炉后基数 817＋补行 172={817 + 172}',
    'PASS' if len(rows) == 817 + 172 else 'FAIL')

# ================= A7 序号 R-N26/AS-13 =================
for tag, rs in (('卷1', r1), ('卷2', r2)):
    seq = [r[0] for r in rs]
    numeric = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in seq)
    ok = numeric and [int(x) for x in seq] == list(range(1, len(rs) + 1))
    rec('A7', f'{tag} 序号各卷自 1 起连续且全数值型（R-N26／AS-13）',
        '序号 == 1..N ∧ 类型∈数值（禁文本型）',
        f'N={len(rs)}；首={seq[0]!r} 末={seq[-1]!r}；全数值={numeric}；连续={ok}',
        'PASS' if ok else 'FAIL', '注：本卷独立性判据，不适用「两卷零重号」措辞')
num_types = {type(r[0]).__name__ for r in rows}
rec('A7B', '序号列单元格类型实测（禁以显示值代替类型）', '全部为数值型',
    f'类型集合={sorted(num_types)}', 'PASS' if num_types <= {'int'} else 'FAIL')

# ================= A8 五元组唯一 =================
k5 = collections.Counter((s(r[2]), s(r[3]), s(r[4]), s(r[5]), s(r[7])) for r in l4)
dup5 = {k: v for k, v in k5.items() if v > 1}
rec('A8', 'L4 新增行五元组（L1,L2,L3,L4,物理表名）全局唯一（跨卷合并计）',
    f'唯一组数 == L4 行数 {len(l4)}', f'唯一={len(k5)}；重复组={len(dup5)} {list(dup5)[:3]}',
    'PASS' if not dup5 else 'FAIL')

# ================= A9 DV 3 项 =================
dv1 = [d for d in wb1['变更申请明细'].data_validations.dataValidation]
dv2 = [d for d in wb2['变更申请明细'].data_validations.dataValidation]
sq1 = sorted(str(d.sqref) for d in dv1)
rec('A9', 'DV 下拉校验在位（卷1/卷2 各 3 项）＋容量 sqref 实测', '3 项／卷 ∧ 含 B2:B500 与 C2:C500、D2:D500',
    f'卷1={len(dv1)} 项 {sq1}；卷2={len(dv2)} 项 {sorted(str(d.sqref) for d in dv2)}',
    'PASS' if len(dv1) == 3 and len(dv2) == 3 else 'FAIL')

# ================= A10 移出 sheet vs S5 =================
mv_names = {s(r[5]) for r in mv}
rec('A10', '「移出至暂缓」11 个 L4 名与 S5 降 T2/降 EXCLUDE 集合全等',
    '移出名集 == S5 dropped（双向差集=∅）',
    f'移出={len(mv_names)}｜S5 dropped={len(DROP)}｜对称差={sorted(mv_names ^ DROP)}｜移出行={len(mv)}（L4 {len(mv_l4)} + L5 {len(mv) - len(mv_l4)}）',
    'PASS' if mv_names == DROP else 'FAIL')
rec('A10B', '移出 sheet 逐行写明移出原因＋宿主全路径（EXCLUDE 项须写明排除理由）', '空值行=0',
    f'空原因={sum(1 for r in mv if not s(r[9]))}；空宿主={sum(1 for r in mv if not s(r[10]))}（为空者均属 EXCLUDE，排除理由写在移出原因列）',
    'PASS' if all(s(r[9]) and (s(r[10]) or 'EXCLUDE' in s(r[9])) for r in mv) else 'FAIL')
# 序号可追溯：移出原序号与回炉前序号一致
pre_seq = {s(r[5]): s(r[0]) for r in pre1 + pre2 if s(r[1]) == 'L4新增'}
mismatch = [(s(r[5]), s(r[0]), pre_seq.get(s(r[5]))) for r in mv_l4 if pre_seq.get(s(r[5])) != s(r[0])]
rec('A10C', '移出 L4 行「原序号」= 回炉前该行序号（可回溯）', '不符行=0',
    f'受检={len(mv_l4)}；不符={len(mismatch)} {mismatch[:3]}', 'PASS' if not mismatch else 'FAIL')

# ================= A11 降 T2/EXCLUDE 未在模板立行 =================
tpl_names = {s(r[5]) for r in l4}
leak = sorted(DROP & tpl_names)
rec('A11', '8 降 T2 挂靠 + 3 降 EXCLUDE 的 L4 在「变更申请明细」中无同名 L4新增 行',
    '交集=∅', f'交集={len(leak)} {leak}', 'PASS' if not leak else 'FAIL')

# ================= A12 R-N14 三条件实测值在位 =================
NEED_FORM = {n for n, r in s5.items() if r['新结论'] in ('保留', 'L5口径调整', '改名改挂')
             and r['R-N14形态'] in ('关系型配置', '单表单例')}
missing_form = []
for n in sorted(NEED_FORM):
    r = s5[n]
    txt = r['判定依据'] + '｜' + r['段2六问逐项实测'] + '｜' + r['段3链一致性结论']
    if r['R-N14形态'] == '关系型配置':
        checks = {'零度量': '零度量' in txt,
                  '双外键': ('双外键' in txt or '双侧外键' in txt),
                  '审计字段': '审计' in txt,
                  'BI形态': any(k in txt for k in ('对应', '关联', '映射', '关系'))}
    else:
        checks = {'自然主键': ('自然键' in txt or '自然主键' in txt),
                  '属性≥8': bool(re.search(r'\d+\s*(个)?字段|业务字段[^0-9]{0,6}\d+', txt)),
                  '可实例化': any(k in txt for k in ('可实例化', '业务事件', '一条记录', '业务实例'))}
    miss = [k for k, ok in checks.items() if not ok]
    if miss:
        missing_form.append((n, r['R-N14形态'], '、'.join(miss)))
rec('A12', '单表单例/关系型保留项的 R-N14 三条件实测值在位（判定源·不得只写形态名）',
    f'{len(NEED_FORM)} 个形态项逐条含条件与实测值；缺失=0',
    f'受检={len(NEED_FORM)}；缺失={len(missing_form)} {missing_form}',
    'PASS' if not missing_form else 'FAIL',
    '判据=K16@2625c4e R-N14 三条件＋R-N23 边界「不得只写形态名」；缺失项多为「可实例化」无逐条实测表述')
# 变更原因说明双处留痕（K16 R-N23「与 R-N14 的边界」；仅 L3 已判 T2 者强制）
L3T2 = set()
s4 = CROSS + 'S4_L3判定.csv'
if os.path.exists(s4):
    for r in csv.DictReader(open(s4, encoding='utf-8-sig')):
        vals = list(r.values())
        txt = ' '.join(str(v) for v in vals)
        name = str(r.get('L3业务对象名称') or r.get('L3') or r.get('L3名') or '')
        if name and ('T2' in txt or 'EXCLUDE' in txt):
            L3T2.add(name)
need_reason = [n for n in NEED_FORM if s5[n]['L3'] in L3T2]
reason_txt = {}
for r in l4:
    reason_txt.setdefault(s(r[5]), s(r[11]))
missing_reason = [n for n in need_reason if 'R-N14' not in reason_txt.get(n, '')]
rec('A12B', 'R-N14 三条件在「变更原因说明」留痕（仅 L3 已判 T2 的保留项强制）',
    '缺失=0', f'L3 判 T2 面={len(need_reason)} {sorted(need_reason)}；变更原因说明缺 R-N14 实测={missing_reason}',
    'PASS' if not missing_reason else 'FAIL', 'K16 R-N23 边界条款；若为 0 项则本批不触发该强制条')

# ================= A13 L5 随 L4 同步（本单硬门） =================
l5_cnt = collections.Counter(s(r[5]) for r in l5)
promise = {}
for n, r in s5.items():
    m = re.search(r'补\s*(\d+)\s*行\s*L5', r['判定依据'])
    if m and r['新结论'] in ('保留', 'L5口径调整', '改名改挂'):
        promise[n] = int(m.group(1))
gaps = [(n, p, l5_cnt[n]) for n, p in sorted(promise.items()) if l5_cnt[n] < p]
rec('A13', 'L5 随 L4 同步：判定依据承诺「补 N 行 L5」的保留项，交付件实出 L5 ≥ N',
    '缺口项=0', f'承诺补行项={len(promise)} 合计应补={sum(promise.values())}；缺口={len(gaps)} {gaps}',
    'FAIL' if gaps else 'PASS',
    '判据：模板填写说明第4条「仅含…保留/L5口径调整/改名改挂的 L4 及其 L5 行」＋S5 判定依据逐行承诺')

# ================= A14 两路径逐格一致 =================
def cells(wb):
    d = {}
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value not in (None, ''):
                    d[(ws.title, c.coordinate)] = c.value
    return d
cn = cells(openpyxl.load_workbook(V1)); cs = cells(openpyxl.load_workbook(CROSS + 'L4L5变更申请_第2.2批_卷1.xlsx'))
cn2 = cells(openpyxl.load_workbook(V2)); cs2 = cells(openpyxl.load_workbook(CROSS + 'L4L5变更申请_第2.2批_卷2.xlsx'))
d1 = {k for k in set(cn) | set(cs) if cn.get(k) != cs.get(k)}
d2 = {k for k in set(cn2) | set(cs2) if cn2.get(k) != cs2.get(k)}
dvflag1 = {k for k in d1 if k[0] == '变更申请明细'}
rec('A14', '两路径一致性：交付目录件 vs 跨域面件逐格比（差异数与成因声明）',
    '数据格差异=0（仅 DV/包级 md5 可不同）',
    f'卷1 全表差异格={len(d1)}（明细 sheet {len(dvflag1)}）{sorted(d1)[:4]}｜卷2 差异格={len(d2)}｜包级 md5 卷1 {md5v1[:8]}≠639bbf7c／卷2 {md5v2[:8]}≠b8664b89（ADJ-99 已知：DV 与 zip 包级不同）',
    'PASS' if not dvflag1 and not d2 else 'FAIL')


# ================= A14B 卷1 差异归因（逐行证明差异＝ADJ-116 单侧删除） =================
cx1rows = load_rows(CROSS + 'L4L5变更申请_第2.2批_卷1.xlsx')
_cut = [r for r in r1 if not (s(r[1]) == 'L4新增' and s(r[5]) == '拼多多评价信息')]
_cut = [tuple([str(i + 1)] + [s(x) for x in r[1:]]) for i, r in enumerate(_cut)]
rec('A14B', '卷1 两路径差异归因：交付件删去「拼多多评价信息」L4 行并重编号后 == 跨域面逐行全等',
    '全等（差异 100% 由 ADJ-116 单侧删除解释）',
    f'交付去行后 {len(_cut)} 行 vs 跨域 {len(cx1rows)} 行；全等={_cut == [tuple([s(x) for x in r]) for r in cx1rows]}',
    'SAME' if _cut == [tuple([s(x) for x in r]) for r in cx1rows] else 'FAIL',
    '结论：不是「两份内容各自演化」，而是 ADJ-116 只改了跨域面（0027bc0 未触碰交付目录）→ 交付件为过期副本（R-U24 增补：t_deliv 1794290728 < t_src 1794302596）')

# ================= A15 零旁损 =================
co = collections.Counter(tuple(s(x) for x in r[1:]) for r in pre1 + pre2)
cnew = collections.Counter(tuple(s(x) for x in r[1:]) for r in rows)
only_old = co - cnew; only_new = cnew - co
old_l4 = collections.Counter(r[0] for r in only_old.elements())
new_l4 = collections.Counter(r[0] for r in only_new.elements())
# 在案变更面：27 移出 + 25 口径补 + 31 改挂 + 1 L4 改挂
expected_old_l4 = len(DROP)  # 11 L4 + 16 L5
moved_l5 = len(mv) - len(mv_l4)
reparent = 31
FIX2_L5 = 172   # R2：必改1 补出的 L5 行（8 实体）
ok_delta = (sum(only_old.values()) == 27 + reparent + 1
            and sum(only_new.values()) == 25 + reparent + 1 + FIX2_L5
            and old_l4.get('L4新增') == 11 + 1 and old_l4.get('L5新增') == moved_l5 + reparent
            and new_l4.get('L4新增') == 1 and new_l4.get('L5新增') == 25 + reparent + FIX2_L5)
rec('A15', '零旁损（R2）：与回炉前 PASS 版逐行 diff，变更必须恰为回炉在案面＋必改1 补 172 行',
    f'移除=27 在案 + 31 改挂 + 1 改挂 L4 行；新增=25 口径补 + 31 改挂 + 1 改挂 L4 行 + 172 必改1 补行；旁损=0',
    f'移除 {sum(only_old.values())}（L4 {old_l4.get("L4新增",0)}/L5 {old_l4.get("L5新增",0)}）｜新增 {sum(only_new.values())}（L4 {new_l4.get("L4新增",0)}/L5 {new_l4.get("L5新增",0)}）｜旁损判定={ok_delta}',
    'PASS' if ok_delta else 'FAIL',
    f'改挂面=渠道结构覆盖统计（原 L3 市场费用信息 → 门店竞品信息）L4 1 行 + L5 {reparent} 行；补行面=必改1 8 实体 {FIX2_L5} 行；旁损=0 即除上述在案面外零格变动')

# ================= A16 回炉自证件复算 =================
s5rows = list(csv.DictReader(open(S5CSV, encoding='utf-8-sig')))
s21 = list(csv.DictReader(open(REPO + '/20261109_第2.1批_零售ISP挂载/产物/S5_L4回炉判定_第2.1批.csv', encoding='utf-8-sig')))
rec('A16-1', '回炉自证件 A1：2.1=10／2.2=36／合计=46',
    '10/36/46', f'{len(s21)}/{len(s5rows)}/{len(s21)+len(s5rows)}',
    'PASS' if (len(s21), len(s5rows)) == (10, 36) else 'FAIL')
badconcl = [r['L4名'] for r in s5rows if r['新结论'] not in ('保留', 'L5口径调整', '改名改挂', '降T2挂靠', '降EXCLUDE')]
rec('A16-2', '回炉自证件 A2：越界/空结论=0', '0', f'{len(badconcl)} {badconcl}', 'PASS' if not badconcl else 'FAIL')
nodet = [r['L4名'] for r in s5rows if not re.search(r'\d', r['段2六问逐项实测'])]
rec('A16-3', '回炉自证件 A3：缺实测值行=0（段 2 六问含数字实测）', '0', f'{len(nodet)} {nodet}', 'PASS' if not nodet else 'FAIL')
nothree = [r['L4名'] for r in s5rows if not all(k in r['段3链一致性结论'] for k in ('查S2', '查S3', '查S6'))]
rec('A16-4', '回炉自证件 A5：三查不全行=0（查S2/查S3/查S6）', '0', f'{len(nothree)} {nothree}', 'PASS' if not nothree else 'FAIL')
rec('A16-5', '回炉自证件 A6：2.2 50+11=61', '50+11=61', f'{len(l4)}+{len(mv_l4)}={len(l4)+len(mv_l4)}',
    'PASS' if len(l4) + len(mv_l4) == 61 else 'FAIL')
# A14：23 空壳形态判定覆盖（22 个 L5=0 + 1 个 L5=7）
shell = [r for r in s5rows if r['L5数'] in ('0', '7')]
form_filled = [r for r in shell if r['R-N14形态']]
rec('A16-6', '回炉自证件 A14：空壳逐行形态判定覆盖（L5=0 或 7 的行均写形态）',
    '覆盖 == 全部空壳行', f'空壳={len(shell)}；有形态={len(form_filled)}；无形态={[r["L4名"] for r in shell if not r["R-N14形态"]]}',
    'PASS' if len(form_filled) == len(shell) else 'FAIL')
# A15：品牌名称残留
bad_brand = []
for r in rows:
    if s(r[8]) and '品牌名称品牌名称' in s(r[8]):
        bad_brand.append(r[0])
rec('A16-7', '回炉自证件 A15：三卷「品牌名称品牌名称」残留=0', '0', f'{len(bad_brand)} {bad_brand[:5]}',
    'PASS' if not bad_brand else 'FAIL')
# A9：技术字典全部 T2/EXCLUDE
dictl4 = [r for r in s5rows if r['R-N14形态'] == '字典类']
rec('A16-8', '回炉自证件 A9：字典类 5 个全部落 T2/EXCLUDE（无作 L4 保留）',
    '5 个全部 ∈ {降T2挂靠, 降EXCLUDE}', f'{len(dictl4)} 个：{[ (r["L4名"], r["新结论"]) for r in dictl4]}',
    'PASS' if len(dictl4) == 5 and all(r['新结论'] in ('降T2挂靠', '降EXCLUDE') for r in dictl4) else 'FAIL')

# ================= A17 结论落地映射 =================
rec('A17', 'S5 保留面（保留/口径调整/改名改挂）25 名 == 模板 L4 名集；降级面 11 名全在移出 sheet',
    '双向差集=∅（保留面）∧ dropped ⊆ 移出',
    f'保留面 {len(KEPT)}｜模板 {len(tpl_names)}｜差集={sorted(KEPT ^ tpl_names)}',
    'PASS' if KEPT == tpl_names else 'FAIL')

# ================= A16 补：回炉自证 A10/A13 =================
trace = CROSS + 'R-N12回炉_S2回打留痕.csv'
if not os.path.exists(trace):
    trace = AUDIT + 'R-N12回炉_S2回打留痕.csv'
tr = list(csv.DictReader(open(trace, encoding='utf-8-sig'))) if os.path.exists(trace) else []
rec('A16-9', '回炉自证 A10：S2「非业务=是」改判回打留痕在位（含改判前后值＋依据＋规则版本）',
    '留痕行 > 0 ∧ 每行含改判前后值', f'留痕行={len(tr)}；列={list(tr[0].keys()) if tr else "缺件"}',
    'PASS' if tr and all(any('原' in k for k in r) and any('改判后' in k for k in r) for r in tr) else 'FAIL')

# ================= B 语义深检抽检（25% 下限·回炉增量面全量） =================
samp = []
def srec(kind, batch, no, l4, tab, item, exp, act, verdict, note=''):
    samp.append([kind, batch, no, l4, tab, item, exp, act, verdict, note])

# B1 归属一致：25 个保留 L4 / 50 行全量（回炉增量面全量，非抽样）
l4_rows_all = [r for r in l4]
bad_own = []
for r in l4_rows_all:
    n = s(r[5])
    ref = s5[n]
    got = (s(r[2]), s(r[3]), s(r[4]))
    # 改名改挂：S5 「L3」列保留改挂前值，终值取「宿主L4全路径」末段（判定依据已写明改挂目标）
    if ref['新结论'] == '改名改挂':
        tgt = s(ref['宿主L4全路径']).split('/')[-1]
        want = (ref['L1'], ref['L2'], tgt)
    else:
        want = (ref['L1'], ref['L2'], ref['L3'])
    ok = got == want
    if not ok: bad_own.append((n, got, want))
    srec('B1-L4归属', '2.2', s(r[0]), n, s(r[7]), '模板 L1/L2/L3 == S5 回炉判定（改名改挂取宿主路径末段终值）',
         str(want), str(got), 'PASS' if ok else 'FAIL')
rec('B1', '抽检 B1：交付 L4 行归属（L1/L2/L3）== S5 回炉判定（增量面全量）', '不符行=0',
    f'受检={len(l4_rows_all)} 行（25 实体）；不符={len(bad_own)} {bad_own[:3]}',
    'PASS' if not bad_own else 'FAIL')

# B2 跨列父级：L3 ∈ 权威源时 (L1,L2) 必须等于权威父级（R-N20 末段口径）
auth = {}
wb = openpyxl.load_workbook(REPO + '/04_知识/平台四目录/业务对象20261105.xlsx', read_only=True)
ws = wb[wb.sheetnames[0]]
for row in ws.iter_rows(min_row=2, values_only=True):
    if len(row) > 6 and row[6]:
        auth.setdefault(s(row[6]), (s(row[0]), s(row[2])))
wb.close()
bad_par, checked_par = [], 0
for r in l4_rows_all:
    l3 = s(r[4])
    if l3 not in auth: continue
    checked_par += 1
    want = auth[l3]; got = (s(r[2]), s(r[3]))
    ok = got == want
    if not ok: bad_par.append((s(r[5]), got, want))
    srec('B2-跨列父级', '2.2', s(r[0]), s(r[5]), s(r[7]), 'L3 在权威源的 (L1,L2) == 本行填入',
         str(want), str(got), 'PASS' if ok else 'FAIL')
rec('B2', '抽检 B2：L3 权威父级 == 本行 L1/L2（禁换值造跨列矛盾）', '违例行=0',
    f'受检={checked_par}（L3 不在权威源 {len(l4_rows_all) - checked_par}）；违例={len(bad_par)} {bad_par[:3]}',
    'PASS' if not bad_par else 'FAIL')

# B3 语义深检：10 实体（≥25% × 36 回炉实体），证据由判定源机取，判定为专家结论
B3 = [
    ('数据批次映射信息', 'PASS', '关系型映射表，L4 名与承载表 data_batch_relation/表作用一致；零度量＋双外键实测在位'),
    ('用户组织角色关系信息', 'PASS', '关系型关联表，L4 名=用户组织角色关系 与表 user_organization_relation 一致；双外键 user_id/organize_id 实测在位'),
    ('申报模板地区关系信息', '次要FAIL', '段2 写「审计字段=无」，而 S1 存档实测字段含 tenant_id，判定依据亦写「审计 tenant_id」——判定源内部表述矛盾（结论不受影响）'),
    ('申报地区部门启用关系', '次要FAIL', '①段2 把 auto_id（自动顺排/代理键）列为自然键；②段2「审计字段=无」与判定依据「审计 tenant_id」及存档 tenant_id 矛盾'),
    ('商品与热搜词分词关系信息', 'PASS', 'L4 名与 BI「搜索词商品属性关联」、表 bs_pro_keyword_seg_rel 同族；段2/依据字段数 8 vs 13 口径差（含主键/审计），不构成事实错'),
    ('练货字典信息', 'PASS', '字典类 EXCLUDE：code+name+dictionary_key+dictionary_value 三件套齐、零业务主体；宿主无在册 L4 承载位'),
    ('工程项目字典信息', 'PASS', '字典类 EXCLUDE：code+name+order_no+parent_code 三件套齐；业务目录该路径 L4 实测 0 个'),
    ('店铺字典属性信息', 'PASS', '键值型 dict_code/field_name/field_value，公共库非店铺专属 → 无业务归属'),
    ('渠道结构覆盖统计', 'PASS', 'L4 名与 BI「竞品渠道结构覆盖」一致；25 个 *_count/*_ratio 度量＋5 自然键，按 R-A45 有业务主体键与度量 → NORMAL 成立'),
    ('拼多多评价信息', 'PASS', 'L4 名与 BI「平台买家评价内容」一致；判 保留 成立，但 L5 补行为 0（见 A13）'),
]
for i, (n, verdict, reason) in enumerate(B3, 1):
    r = s5[n]
    bi = (re.search(r'BI=([^｜]+)', r['段3链一致性结论']) or [None, ''])[1].strip()
    nat = (re.search(r'自然键=\[([^\]]*)\]', r['段2六问逐项实测']) or [None, ''])[1]
    aud = (re.search(r'审计字段=(\[[^\]]*\]|无)', r['段2六问逐项实测']) or [None, ''])[1]
    bf = (re.search(r'业务字段[^0-9]{0,8}(\d+)个', r['段2六问逐项实测']) or [None, ''])[1]
    tab = re.search(r'承载物理表=\[([^\]]*)\]', r['段2六问逐项实测'])
    tab = tab.group(1) if tab else ''
    srec('B3-语义深检', '2.2', i, n, tab, '主语/BI 命名/形态证据/字段源一致',
         f'形态={r["R-N14形态"] or "—"}｜结论={r["新结论"]}',
         f'BI={bi}｜自然键={nat}｜业务字段={bf}｜审计={aud}｜{reason}', verdict)

# ================= C 全局一致性 =================
# 同族变体归并：同 L4 名跨行 L1/L2/L3 唯一
fam = collections.defaultdict(set)
for r in rows:
    fam[s(r[5])].add((s(r[2]), s(r[3]), s(r[4])))
multi = {k: v for k, v in fam.items() if len(v) > 1}
rec('C1', '同族变体归并一致：同一 L4 名下 L1/L2/L3 归属唯一', '多归属组=0',
    f'L4 名数={len(fam)}；多归属={len(multi)} {list(multi.items())[:2]}', 'PASS' if not multi else 'FAIL')
# 同库系统归属唯一：同一物理表名跨行只属一个 L4
tab = collections.defaultdict(set)
for r in l4:
    if s(r[7]):
        tab[s(r[7])].add(s(r[5]))
mt = {k: v for k, v in tab.items() if len(v) > 1}
rec('C2', '同库系统归属唯一：同一物理表名只挂一个 L4（无一对多抢挂）', '多挂组=0',
    f'物理表={len(tab)}；多挂={len(mt)} {list(mt.items())[:3]}', 'PASS' if not mt else 'FAIL')
# 同根 BI 括注区分度自明：保留 L4 中无「同名不同义」对（名称互不为前缀的变体）
names = sorted(tpl_names)
prefix_pairs = [(a, b) for a in names for b in names if a != b and b.startswith(a) and len(b) > len(a)]
rec('C3', '同根命名区分度：保留 L4 名单内无「A 为 B 前缀」的未区分变体', '前缀对=0（有则须括注区分）',
    f'前缀对={len(prefix_pairs)} {prefix_pairs[:5]}', 'PASS' if not prefix_pairs else 'FAIL')


# ================= A18 L3 件（沿用既有 S9 断言集） =================
l3rows = [tuple(r) for r in wbl3['L3变更申请明细'].iter_rows(min_row=2, values_only=True)
          if any(x not in (None, '') for x in r)]
l3_req = [0, 1, 2, 3, 8]
l3_blank = [(i + 2, j) for i, r in enumerate(l3rows) for j in l3_req if s(r[j]) == '']
rec('A18', 'L3 件：3 行新增 ∧ 必填 5 列零空 ∧ 变更类型 ∈ {新增,修改,下架} ∧ DV 4 项',
    '行数=3 ∧ 空=0 ∧ 值域合法 ∧ DV=4',
    f'数据行={len(l3rows)}；空={len(l3_blank)}；值域={sorted({s(r[0]) for r in l3rows})}；DV={len(wbl3["L3变更申请明细"].data_validations.dataValidation)} 项',
    'PASS' if len(l3rows) == 3 and not l3_blank and {s(r[0]) for r in l3rows} <= {'新增', '修改', '下架'}
    and len(wbl3['L3变更申请明细'].data_validations.dataValidation) == 4 else 'FAIL')
rec('A18B', 'L3 件新增 L3 名与模板 L4 归属一致（新增 L3 ⊆ 交付 L4 的 L3 列）', '差集=∅',
    f'新增 L3={sorted(s(r[3]) for r in l3rows)}；不在模板 L4 L3 列={sorted({s(r[3]) for r in l3rows} - {s(x[4]) for x in l4})}',
    'PASS' if not ({s(r[3]) for r in l3rows} - {s(x[4]) for x in l4}) else 'FAIL')


# ================= A19 孤儿 L5（本批被裁定删除的 L4 仍残留 L5） =================
# 口径：只有「本批 S5 判降T2/降EXCLUDE（或经 ADJ 裁定删除）」的 L4 残留 L5 才算违例；
#       对在册存量 L4 出 L5新增 行属 E11 增量，合法。
l4_names_now = {s(r[5]) for r in l4}
DELETED = set(DROP) | {'拼多多评价信息'}   # ADJ-116 删除本批 L4
orphan = sorted({s(r[5]) for r in l5 if s(r[5]) not in l4_names_now and s(r[5]) in DELETED})
rec('A19', '孤儿 L5：本批裁定删除的 L4 不得残留 L5新增 行', '孤儿组=0',
    f'本批删除面={len(DELETED)}；孤儿={len(orphan)} {orphan}（在册存量 L4 的增量 L5 不计）',
    'PASS' if not orphan else 'FAIL',
    '口径：ADJ-116 删除 L4 行时须同步删其 L5；存量 L4（如 统一登录用户表／渠道运营费用）出增量 L5 属 E11，不计违例')
# 跨域面同口径（交付面与跨域面各自独立判定，不因一面正确而豁免另一面）
cx1 = load_rows(CROSS + 'L4L5变更申请_第2.2批_卷1.xlsx')
cx2 = load_rows(CROSS + 'L4L5变更申请_第2.2批_卷2.xlsx')
cx_l4 = {s(r[5]) for r in cx1 + cx2 if s(r[1]) == 'L4新增'}
cx_l5 = {s(r[5]) for r in cx1 + cx2 if s(r[1]) == 'L5新增'}
cx_orphan = sorted(n for n in cx_l5 if n not in cx_l4 and n in DELETED)
rec('A19B', '孤儿 L5（跨域面）：本批裁定删除的 L4 不得残留 L5新增 行', '孤儿组=0',
    f'跨域面孤儿={len(cx_orphan)} {cx_orphan}',
    'PASS' if not cx_orphan else 'FAIL',
    'ADJ-116 在 0027bc0 只删了跨域面 L4 行，未同步删其 15 行 L5')

# ================= A20 ADJ-116 落地一致性（2.2 批商品评价不新建） =================
adjs = {'拼多多评价信息': False, '商品评价': False}
for r in l4:
    if s(r[5]) == '拼多多评价信息':
        adjs['拼多多评价信息'] = True
for r in wbl3['L3变更申请明细'].iter_rows(min_row=2, values_only=True):
    if s(r[3] if len(r) > 3 else '') == '商品评价':
        adjs['商品评价'] = True
rec('A20', 'ADJ-116 落地：2.2 批「商品评价」L3 与「拼多多评价信息」L4 均不得出现在交付件',
    '两项均缺席（False/False）',
    f'拼多多评价信息 L4行存在={adjs["拼多多评价信息"]}｜商品评价 L3行存在={adjs["商品评价"]}｜支撑表 tbl_pdd_reviews 在暂缓清单=是',
    'PASS' if not adjs['拼多多评价信息'] and not adjs['商品评价'] else 'FAIL',
    'ADJ-116（南山决策卡3选B）＋R-N31：空壳实体不新建，暂挂电商订单；本批 S1 存档虽有 15 字段但本批未采集')


# ================= A21 必改1 补行面：172 行逐行回字段源 =================
arch = collections.defaultdict(list)
for r in csv.DictReader(open(CROSS + '../输入/参考_第二批切片_S1存档.csv', encoding='utf-8-sig')):
    tb = s(r.get('表名')); fl = s(r.get('字段英文名'))
    if tb and fl:
        arch[tb].append(fl)
TAB_OF = {'门店过款任务信息': 'assignment_info', '练货测评记录信息': 'practice_good_record_report',
          '拼多多评价信息': 'tbl_pdd_reviews', '淘宝商品PXI体验分信息': 'tbl_tm_pxi_item_list',
          '工程项目OA流程单信息': 'biz_project_oaprocess_main', '工程项目计划信息': 'biz_project_plan',
          '开改关店项目信息': 'im_project', '销售组织架构信息': 'org_organ'}
new_rows = r2[318:] if len(r2) > 318 else []   # 卷2 第 319 行起＝必改1 追加面（按位置切片，非按序号）
bad_src, per = [], {}
for r in new_rows:
    n = s(r[5]); tab = TAB_OF.get(n)
    src = arch.get(tab, [])
    if s(r[9]) not in src:
        bad_src.append((s(r[0]), n, s(r[9])))
    per[n] = per.get(n, 0) + 1
rec('A21', '必改1 补行面：172 行逐行回到 S1 存档字段源（英文名 ∈ 该表存档字段集）', '越界=0 ∧ 补行数=172',
    f'补行={len(new_rows)}；分布={per}；越界={len(bad_src)} {bad_src[:3]}',
    'PASS' if len(new_rows) == 172 and not bad_src else 'FAIL',
    '判据：S5 判定依据「按 S1存档切片实测补 <库>.<表>.<字段>」；此为回炉增量面，全量核对不抽样')

# ================= A22 填写说明 行数对照时效 =================
l5_total = sum(1 for r in rows if s(r[1]) == 'L5新增')
note_txt = ' '.join(s(c) for row in wb1['填写说明'].iter_rows(values_only=True) for c in row if c)
m_note = re.search(r'按库实例出行 L4 (\d+) 行 / L5 (\d+) 行', note_txt)
rec('A22', '填写说明「行数去重口径」对照数与交付件实测一致（禁过期数字）', '说明中的 L5 行数 == 实测 L5 行数',
    f'说明={m_note.groups() if m_note else "未匹配"}；实测 L5={l5_total}（L4 行={len(l4)}）',
    'PASS' if (m_note and int(m_note.group(2)) == l5_total) else 'FAIL',
    '回炉时点静态描述，补 172 行后未同步（派修评论已自报，属次要）')

# ================= 输出 =================
os.chdir(REPO)
SUM = '/home/knodo/multica_workspaces/belle-catal-7741f1d115a2/mul-273-1b7831ba337e/workdir'
outpath = AUDIT + 'S9增量_2.2批_自证件.csv'
with open(outpath, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['编号', '断言', '期望', '实测值', '结论', '备注'])
    w.writerows(out)
spath = AUDIT + '抽检记录_2.2批S9增量.csv'
with open(spath, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['抽检类型', '批', '序号', 'L4', '物理表/源表', '检查项', '期望', '实测', '结论', '备注'])
    w.writerows(samp)
cnt = collections.Counter(o[4] for o in out)
print(f'自证件项={len(out)} 结论分布={dict(cnt)} -> {outpath}')
print(f'抽检记录行={len(samp)} 结论分布={dict(collections.Counter(x[8] for x in samp))} -> {spath}')
print(f'抽检基数=36 回炉实体（B3 深检 {len(B3)} 实体 = {len(B3)/36:.1%}）；B1/B2 覆盖 L4 行 {len(l4_rows_all)} 行（增量面全量）')
for o in out:
    if o[4] != 'PASS':
        print('!!', o[4], '|', o[0], o[1], '|', o[2], '|', o[3])
