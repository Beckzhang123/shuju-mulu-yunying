#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-211 必改① 独立复算：R-A30 实质口径。
自写实现（不复用交付脚本的 metrics/scan_report）；通用词表亦自建，仅与交付口径交叉对照。
输出：30 具体候选行的 ①级子树最大实质交集 → 应全部 >0；
      33 S5 行的同指标 → 应全部 =0（或子树真 0）。
"""
import csv, collections, math, os, re
import openpyxl

REPO = '/tmp/qc211/snap'
WS = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
CAT = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')

# ---- 自建通用词表（审计/状态/主外键/通用维度） ----
AUDIT_W = set('''create_time update_time create_user update_user create_user_id update_user_id
create_user_no update_user_no create_user_name update_user_name creator editor edittm createtm
del_flag delflag delete_flag delete_token syncupdatetime edit_flag approval_time approval_user
valid_flag version tenant_id remark remarks batch_time request_time review_time collect_date
statistics_date'''.split())
STATE_W = set('''state status doc_status task_status pay_status jd_status order_status
invoice_status image_status collect_status sync_state qyzt valid_flag'''.split())
KEY_W = set('''id code no type name name2 parent_code parent_code_type code_type code_type_name
label_item label_value field_name field_value dict_code text_flag personalization udf1 udf2
sort order_no sort_num xh seq index_id linenum rule_id rule_code rule_name path impl'''.split())
GRAIN_W = set('''zone_no zone_name zone_code brand_unit_no brand_unit_name brand_no brand_name
organ_no organ_name organ_type_no operate_no operate_name operate_zone_no
operate_managing_city_no managing_city_no managing_city_name manage_city_no manage_city_name
biz_city_no biz_city_name channel_no channel_name channel_level channel_level_name
shop_no shop_name mall_no mall_name store_no store_name store_id shop_lno region_no region_name
region_code region_id province_no city_no county_no years years_month month_no year_no months
fiscal_year period_sdate target_date company_no supplier_no supplier_name customer_no'''.split())
GEN_W = AUDIT_W | STATE_W | KEY_W | GRAIN_W

# ---- 目录：实体 -> 英文属性集合 + 路径 ----
ws = openpyxl.load_workbook(CAT, read_only=True).worksheets[0]
it = ws.iter_rows(values_only=True); hdr = list(next(it)); ix = {h: i for i, h in enumerate(hdr)}
ent_cols = collections.defaultdict(set)      # (name, path) -> {en}
ent_where = collections.defaultdict(list)    # (L1,L3) -> [((name,path), {en})]
for row in it:
    e = row[ix['*逻辑实体名称']]; p = row[ix['*所属目录']] or ''
    en = (row[ix['*逻辑属性名称']] or '').strip()
    fld = (row[ix['数据属性英文名称']] or '').strip()
    if not e: continue
    segs = [s for s in p.split('/') if s][1:]
    if len(segs) < 3: continue
    key = (str(e), '/'.join(segs))
    for cand in (fld, en):
        if cand and re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', cand):
            ent_cols[key].add(cand.lower())
    ent_where[(segs[0], segs[-1])].append(key)

# df 用 (名,路径) 实体
df = collections.Counter()
N = len(ent_cols)
for k, cols in ent_cols.items():
    for c in cols:
        if c not in AUDIT_W: df[c] += 1
print('目录实体(名,路径)数 =', N)

def substantive(cols):
    out = set()
    for c in cols:
        if c in AUDIT_W: continue
        if c in GEN_W and df.get(c, 0) > 20: continue
        out.add(c)
    return out

# ---- 本表字段面：S1 产物（>=3 字段优先）→ S1 存档切片兜底，与交付席同源策略 ----
s1 = list(csv.DictReader(open(os.path.join(WS, '产物/S1_注释补全.csv'), encoding='utf-8-sig')))
arch = list(csv.DictReader(open(os.path.join(WS, '输入/参考_第二批切片_S1存档.csv'), encoding='utf-8-sig')))
by_tbl_s1 = collections.defaultdict(set)
for r in s1:
    f = (r.get('字段英文名') or '').strip().lower()
    if f and re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', f):
        by_tbl_s1[(r['数据库名'], r['表名'])].add(f)
by_tbl_ar = collections.defaultdict(set)
for r in arch:
    f = (r.get('字段英文名') or '').strip().lower()
    if f and re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', f):
        by_tbl_ar[(r['数据库名'], r['表名'])].add(f)

def tbl_fields(k):
    if len(by_tbl_s1.get(k, ())) >= 3:
        return by_tbl_s1[k], 'S1产物'
    if len(by_tbl_ar.get(k, ())) >= 3:
        return by_tbl_ar[k], 'S1存档'
    return set(), '无字段证据'

print('S1产物覆盖表 %d ／存档覆盖表 %d' % (len(by_tbl_s1), len(by_tbl_ar)))

out_rows = list(csv.DictReader(open(os.path.join(WS, '产物/S3_L4归属候选.csv'), encoding='utf-8-sig')))
s5 = list(csv.DictReader(open(os.path.join(WS, '产物/S3_转S5终裁清单.csv'), encoding='utf-8-sig')))

def max_inter(db, tb, L1, L3):
    A, _src = tbl_fields((db, tb))
    A = substantive(A)
    best = (0, None)
    for key in ent_where.get((L1, L3), ()):
        B = substantive(ent_cols[key])
        s = len(A & B)
        if s > best[0]:
            best = (s, key[0])
    return best[0], best[1], len(A), len(ent_where.get((L1, L3), ()))

print('\n=== 30 具体候选行（在册L4/新建L4候选）①级最大实质交集 ===')
zero = []
n_con = 0
for x in out_rows:
    if x['候选类型'] not in ('在册L4', '新建L4候选'):
        continue
    n_con += 1
    L1 = x['本表所属L1'].strip(); L3 = x['614锚点L3'].strip().split('/')[-1]
    s, who, nA, nsub = max_inter(x['数据库名'], x['表英文名称'], L1, L3)
    if nsub > 0 and s == 0:
        zero.append((x['序号'], x['表英文名称'], nsub, nA))
    print('  #%-3s %-34s 子树%-4d 本表实质属性%-3d 最大交集=%-2d %s' % (
        x['序号'], x['表英文名称'], nsub, nA, s, who or ''))
print('具体候选行数 =', n_con, '／子树>0 且最大交集=0 的行 =', len(zero), zero)

print('\n=== 33 S5 行 ①级最大实质交集 ===')
nz = []
for x in s5:
    L1 = x['本表所属L1'].strip(); L3 = x['614锚点L3'].strip().split('/')[-1]
    s, who, nA, nsub = max_inter(x['数据库名'], x['表英文名称'], L1, L3)
    flag = 'NONZERO' if (nsub > 0 and s > 0) else ''
    if nsub > 0 and s > 0:
        nz.append((x['序号'], x['表英文名称'], s, who))
    print('  #%-3s %-34s 子树%-4d 本表实质属性%-3d 最大交集=%-2d %s %s' % (
        x['序号'], x['表英文名称'], nsub, nA, s, who or '', flag))
print('S5 行数 =', len(s5), '／其中子树>0 却仍有实质交集 =', len(nz), nz)
