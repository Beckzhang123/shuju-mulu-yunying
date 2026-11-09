# -*- coding: utf-8 -*-
"""
MUL-173 B 语义深检件（qc-auditor）：对 delta 面 11 行逐行回字段源核对（抽检率 = delta 面 100%，
远高于总纲 §4 的 25% 下限；判定面不重判，走 Q4 字节级回归）。

逐行核四件事：
  ① 主语/主体 —— 新值所述表主体与合流件该行「数据库名/表英文名称」一致
  ② 字段形态证据 —— 新值列举的字段名逐个回输入 xlsx 实测存在（禁张冠李戴）
  ③ L3/L4 在册 —— L3 名回 614 `*L3`（614 名）、L4 名回域上下文包 L4 索引；未在册须显式标注「非在册」
  ④ 括号/句式 —— 全串括号配平、无嵌套错位

用法：python3 03_审计/qc抽检_MUL-170_a444c6c.py    # exit 0 = 11/11 PASS
"""
import csv, io, os, re, subprocess, sys, collections, glob
import openpyxl

REPO = '/home/knodo/catalog-workspace'
B = '20261109_第2.3批_跨域挂载/'
MERGED = B + '产物/S2_表画像_全量292.csv'
S2 = B + '产物/S2_表画像_片2.csv'
NEW = 'a444c6c'
INPUT = B + '输入/需要挂载的表20261109_第2.3批.xlsx'
D614 = '04_知识/平台四目录/业务对象20261105.xlsx'

KEYS = ['db_uc_new.bas_photo_maintence', 'db_uc_scm.uc_user_online',
        'db_uc_scm.bl_wms_welfare_shoe_out', 'db_uc_scm.itg_dutylevel',
        'portal.por_edcp_brand_main', 'portal_02.por_edcp_brand_main',
        'portal.por_privilege_info_bk20230717', 'portal_02.por_privilege_info_bk20230717',
        'portal.por_privilege_info_20221101', 'portal.por_privilege_info_bk20240508',
        'portal.por_user_index_privilege_20221201']

# 新值中列举的字段名（逐行来自该行文本，人工转录后在脚本内逐个回源核对）
CLAIM_FIELDS = {
    'db_uc_new.bas_photo_maintence': ['brand_no', 'style', 'file_id'],
    'db_uc_scm.uc_user_online': ['sessionID', 'host', 'user_agent', 'timeout', 'last_access_time'],
    'db_uc_scm.bl_wms_welfare_shoe_out': ['bill_no', 'bill_status', 'out_store_type'],
    'db_uc_scm.itg_dutylevel': [],
    'portal.por_edcp_brand_main': ['brand_no', 'brand_name', 'include_brand_no', 'include_brand_name'],
    'portal_02.por_edcp_brand_main': ['brand_no', 'brand_name', 'include_brand_no', 'include_brand_name'],
    'portal.por_privilege_info_bk20230717': [],
    'portal_02.por_privilege_info_bk20230717': [],
    'portal.por_privilege_info_20221101': [],
    'portal.por_privilege_info_bk20240508': [],
    'portal.por_user_index_privilege_20221201': [],
}
# 同构断言（行 → (比照主表, 声称字段数, 声称侧片)）
ISO = {
    'portal.por_privilege_info_bk20230717': ('por_privilege_info', 14),
    'portal_02.por_privilege_info_bk20230717': ('por_privilege_info', 14),
    'portal.por_privilege_info_20221101': ('por_privilege_info', 14),
    'portal.por_privilege_info_bk20240508': ('por_privilege_info', 14),
    'portal.por_user_index_privilege_20221201': ('por_user_index_privilege', 10),
}
# 语义落点（行 → 期望 L3 名 / 期望 L4 名或 None）
LAND = {
    'portal.por_edcp_brand_main': ('财务品牌信息', '主品牌与子品牌对应信息'),
    'portal_02.por_edcp_brand_main': ('财务品牌信息', '主品牌与子品牌对应信息'),
    'db_uc_scm.bl_wms_welfare_shoe_out': ('出库管理', '福利鞋包出库单信息'),
    'db_uc_scm.itg_dutylevel': ('内部职位', 'HR职级'),
}


def git_show(rev, path):
    return subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (rev, path)],
                          capture_output=True, check=True).stdout


def rows_of(rev, path):
    txt = git_show(rev, path).decode('utf-8-sig')
    rd = csv.DictReader(io.StringIO(txt))
    return list(rd)


# ---------- 取数 ----------
rn = rows_of(NEW, MERGED)
new_by = {(r['数据库名'], r['表英文名称']): r for r in rn}
s2 = rows_of('c03d582', S2)
s2_by = {(r['数据库名'], r['表英文名称']): r for r in s2}

wb = openpyxl.load_workbook(os.path.join(REPO, INPUT), data_only=True, read_only=True)
ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True)
h = list(next(it))
ix = {n: i for i, n in enumerate(h)}
fields = collections.defaultdict(list)
for r in it:
    if r and r[ix['表名']]:
        fields[(str(r[ix['数据库名']]), str(r[ix['表名']]))].append(
            (str(r[ix['字段英文名']] or ''), str(r[ix['字段中名']] or '')))

wb6 = openpyxl.load_workbook(os.path.join(REPO, D614), data_only=True, read_only=True)
w6 = wb6.worksheets[0]
r6 = list(w6.iter_rows(values_only=True))
h6 = [str(x) if x else '' for x in r6[0]]
i1, i2, i3 = h6.index('*L1'), h6.index('*L2'), h6.index('*L3')
L3PATH = {}
for r in r6[1:]:
    if r[i3]:
        L3PATH.setdefault(str(r[i3]).strip(), set()).add((str(r[i1]).strip(), str(r[i2]).strip()))
L3NAMES = set(L3PATH)

L4 = set()
for f in glob.glob(os.path.join(REPO, '04_知识/域上下文包/index/*_L4索引.csv')):
    with open(f, encoding='utf-8-sig') as fh:
        rd = csv.reader(fh)
        next(rd, None)
        for row in rd:
            if len(row) >= 4:
                L4.add(row[3].strip())


def paren_ok(s):
    d, mn = 0, 0
    for ch in s:
        if ch == '（':
            d += 1
        elif ch == '）':
            d -= 1
            mn = min(mn, d)
    return d == 0 and mn >= 0


def leaf(s):
    s = s.split('／L4')[0].strip()
    while s.endswith('）'):
        d = 0
        cut = None
        for i in range(len(s) - 1, -1, -1):
            if s[i] == '）':
                d += 1
            elif s[i] == '（':
                d -= 1
                if d == 0:
                    cut = i
                    break
        if cut is None:
            break
        s = s[:cut].rstrip()
    d, last = 0, -1
    for i, ch in enumerate(s):
        if ch == '（':
            d += 1
        elif ch == '）':
            d -= 1
        elif ch == '/' and d == 0:
            last = i
    return s[last + 1:].strip()


rec = []
ok_all = True
for k in KEYS:
    db, t = k.split('.', 1)
    row = new_by[(db, t)]
    txt = row['仲裁依据']
    src = s2_by[(db, t)]['仲裁依据']

    c1 = (txt == src)                                    # ① 来源逐字
    fl = [x.lower() for x, _ in fields[(db, t)]]
    missing = [c for c in CLAIM_FIELDS[k]
               if c.lower() not in fl and not any(c.lower() in cn.lower() for _, cn in fields[(db, t)])]
    c2 = not missing                                     # ② 字段形态
    l3s = re.findall(r'L3[＝「]([^」]*)', txt)
    l3res = []
    for s in l3s:
        nm = leaf(s)
        l3res.append((nm, nm in L3NAMES))
    c3 = all(x[1] for x in l3res) if l3res else True
    # 未在册 L4 必须显式标注「非在册」（禁假在册）
    fake = []
    for m in re.finditer(r'L4＝([^）／]+)（([^）]*)）', txt):
        nm, note = m.group(1).strip(), m.group(2)
        if nm in L4:
            if '非在册' in note:
                fake.append((nm, '在册却标非在册'))
        else:
            if '非在册' not in note:
                fake.append((nm, '未在册却未标'))
    c4 = not fake
    c5 = paren_ok(txt)                                   # ④ 括号配平
    iso_ok, iso_note = True, ''
    if k in ISO:
        base, n = ISO[k]
        fa = sorted(x.lower() for x, _ in fields[(db, t)])
        fb = sorted(x.lower() for x, _ in fields[(db, base)])
        iso_ok = fa == fb and len(fa) == n
        iso_note = '%s %d/%d 集合==%s' % (base, len(fa), len(fb), fa == fb)
    land_ok, land_note = True, ''
    if k in LAND:
        l3exp, l4exp = LAND[k]
        land_ok = ('L3＝' + l3exp) in txt
        land_note = 'L3=%s 命中=%s' % (l3exp, land_ok)
        if l4exp:
            inreg = l4exp in L4
            if inreg:
                land_ok = land_ok and (l4exp in txt)
                land_note += '；L4=%s 在册且在文=%s' % (l4exp, l4exp in txt)
            else:
                # 非在册须显式标注，且不得写「在册 L4」
                bad = re.search(re.escape(l4exp) + r'（[^）]*在册 L4[^）]*）', txt) is not None
                land_ok = land_ok and (not bad) and ('非在册' in txt)
                land_note += '；L4=%s 未在册，标「非在册」且未假在册=%s' % (l4exp, (not bad) and ('非在册' in txt))
    ok = all([c1, c2, c3, c4, c5, iso_ok, land_ok])
    ok_all &= ok
    rec.append([k, 'PASS' if ok else 'FAIL',
                '来源逐字=%s' % c1,
                '字段形态=%s%s' % (c2, '' if c2 else ' 缺:%s' % missing),
                'L3在册=%s(%s)' % (c3, l3res),
                'L4标注=%s%s' % (c4, '' if c4 else ' %s' % fake),
                '括号配平=%s' % c5,
                '同构=%s %s' % (iso_ok, iso_note),
                '语义落点=%s %s' % (land_ok, land_note)])
    print('[%s] %s\n      %s' % ('PASS' if ok else 'FAIL', k, rec[-1][2:]))

out = os.path.join(REPO, '03_审计', '抽检记录_MUL-170_a444c6c.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['键', '结果', '①来源逐字', '②字段形态证据', '③L3在册', '③L4标注', '④括号配平', '同构断言', '语义落点'])
    for x in rec:
        w.writerow(x)
    w.writerow(['TOTAL', '%d/%d PASS' % (sum(1 for x in rec if x[1] == 'PASS'), len(rec)),
                '抽检率=delta面 11/11=100%（≥总纲 §4 下限 25%）', '', '', '', '', '', ''])
print('\nTOTAL %d/%d PASS（delta 面抽检率 100%% ≥ 25%% 下限）→ %s'
      % (sum(1 for x in rec if x[1] == 'PASS'), len(rec), out))
sys.exit(0 if ok_all else 1)
