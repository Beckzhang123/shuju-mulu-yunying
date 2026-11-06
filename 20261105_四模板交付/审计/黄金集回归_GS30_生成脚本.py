# -*- coding: utf-8 -*-
"""MUL-55 必改④v2：逻辑实体导入模板 L4新增（数据目录挂载域）— 构建+断言一体脚本
L4 集 = 主链③191 ∪ C档重跑环节7新建208 → 同名归并 → vs 存量L4名集(混合目录2964)剔除 → 新增
行粒度 = (逻辑实体×逻辑属性×物理字段)：03_属性级归属明细（主链+C档）中归属到新增L4的字段
填写列 = 必填三列 A/B/D + 物理定位 V,W,X(空),Y,Z（原件实测22~26；catalog-lead帖称21~25为差一，按原件执行）
选填枚举列（C/E/F/T/U 下拉）一律留空，禁造值。
"""
import openpyxl, hashlib, json, sys, os, shutil, datetime
from collections import defaultdict

ROOT = '/home/knodo/catalog-workspace'
Tmpl = f'{ROOT}/20261105_四模板交付/输入/逻辑实体导入模板_20261102141357.xlsx'
P3   = f'{ROOT}/20261105_四模板交付/产物/③L4L5变更申请.xlsx'
S7M  = f'{ROOT}/20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx'
S7C  = f'{ROOT}/20261106_C档表全流程重跑/产物/环节7_L4归并报告_C档重跑.xlsx'
S8M  = f'{ROOT}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
S8C  = f'{ROOT}/20261106_C档表全流程重跑/产物/环节8_挂接方案_C档重跑.xlsx'
MIX  = f'{ROOT}/04_知识/业务数据目录_混合20261103.xlsx'
MNT  = f'{ROOT}/20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx'
OUT  = os.environ.get('GS30_OUT', f'{ROOT}/20261105_四模板交付/审计/黄金集回归_GS30_回归产物/逻辑实体导入_L4新增_数据目录挂载.xlsx')  # GS-27/30 回归 OUT 改道（仅此一处，生成逻辑零改动）
R = defaultdict(list)  # 审计留痕

def rd(p, sheet, hdr_row=2):
    wb = openpyxl.load_workbook(p, read_only=True); ws = wb[sheet]
    rows = list(ws.iter_rows(values_only=True)); wb.close()
    return rows[hdr_row:], rows[hdr_row-1]

# ---- 1. 主链③ 191（L4新增行）----
d,_ = rd(P3, '变更申请明细', 1)
set191, p3path = set(), {}
for r in d:
    if r[1] == 'L4新增' and r[5]:
        set191.add(r[5]); p3path[r[5]] = (r[2], r[3], r[4])  # L1,L2,L3

# ---- 2. C档重跑 环节7 新建 208 ----
d,_ = rd(S7C, '01_三选一决策总表')
set208 = {r[0] for r in d if r[0] and str(r[8]).startswith('新建')}  # 决策列idx=8

# ---- 3. 存量 L4 名集（混合目录）----
wb = openpyxl.load_workbook(MIX, read_only=True); ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True); next(it)
stock = {r[4] for r in it if r and r[4]}
wb.close()

union = set191 | set208
ov = set191 & set208
hit_stock = union & stock
newL4 = union - stock

# ---- 4. L4→所属目录（环节8 高置信自动+复核建议，主链+C档；冲突回退③L1/L2/L3）----
l4path = defaultdict(set)
for p in (S8M, S8C):
    for sh in ('高置信自动', '复核建议'):
        d, h = rd(p, sh, 1)
        iL4 = h.index('候选L4'); iPa = h.index(next(c for c in h if c and '路径' in str(c)))
        for r in d:
            if r[iL4] and r[iPa]:
                l4path[str(r[iL4]).strip()].add(str(r[iPa]).strip())
path_ok, path_fb3, path_none = {}, {}, []
for l4 in sorted(newL4):
    ps = l4path.get(l4, set())
    if len(ps) == 1:
        path_ok[l4] = next(iter(ps))
    elif len(ps) > 1:
        R['path_multi'].append((l4, sorted(ps)))  # 多读留痕
        if l4 in p3path: path_fb3[l4] = '/'.join(p3path[l4])
        else: path_none.append(l4)
    else:
        if l4 in p3path: path_fb3[l4] = '/'.join(p3path[l4])
        else: path_none.append(l4)

# ---- 5. 挂载输入件：表集 + (表,字段)对 + 物理定位供给 ----
wb = openpyxl.load_workbook(MNT, read_only=True); ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True); mh = list(next(it))
iT, iF = mh.index('表名'), mh.index('字段英文名')
iTy, iDb = mh.index('数据源类型'), mh.index('数据库名')
mnt_pairs, mnt_tabs, mnt_raw, mnt_dbtabs = set(), set(), 0, set()
tab_info = defaultdict(set)  # 表名casefold -> {(类型,库名)}
for r in it:
    if not r[iT]: continue
    mnt_raw += 1
    t, f = str(r[iT]).strip(), str(r[iF]).strip() if r[iF] else ''
    mnt_tabs.add(t); mnt_pairs.add((t.casefold(), f.casefold()))
    mnt_dbtabs.add((str(r[iDb]).strip() if r[iDb] else '', t))
    tab_info[t.casefold()].add((str(r[iTy]).strip() if r[iTy] else '', str(r[iDb]).strip() if r[iDb] else ''))
wb.close()
R['mnt'] = dict(raw_rows=mnt_raw, tabs=len(mnt_tabs), tabs_ci=len({t.casefold() for t in mnt_tabs}), db_tab_pairs=len(mnt_dbtabs), pairs=len(mnt_pairs))

# ---- 6. 行装配（03_明细 主链+C档 → 归属到 newL4 的字段行）----
raw = []
for p, tag in ((S7M, '主链'), (S7C, 'C档')):
    d, h = rd(p, '03_属性级归属明细_范围内')
    for r in d:
        l4 = r[4]
        if l4 in newL4:
            raw.append((tag, l4, str(r[0]).strip(), str(r[1]).strip(), str(r[2]).strip(), r[3]))
R['raw_by_chain'] = {k: sum(1 for x in raw if x[0] == k) for k in ('主链', 'C档')}

# 去重（跨链同名归并后同物理字段唯一）
seen, rows, defer = set(), [], []
for tag, l4, tab, tabdb, fen, fzh in raw:
    dbpart = tabdb.split('@')[-1] if '@' in tabdb else ''
    key = (l4, tab.casefold(), dbpart.casefold(), fen.casefold())
    if key in seen: continue
    seen.add(key)
    def dfr(reason):
        defer.append(dict(L4=l4, 表=tab, 库=dbpart, 字段=fen, 中名=fzh, 链=tag, 原因=reason))
    if l4 in path_none:
        dfr(f'L4无环节8路径源（暂缓L4: {l4}）'); continue
    if not fzh or not str(fzh).strip():
        dfr('逻辑属性名称无源（字段中名缺失，禁以英文名代填）'); continue
    infos = [i for i in tab_info.get(tab.casefold(), ()) if i[1].casefold() == dbpart.casefold()]
    if not infos:
        infos = list(tab_info.get(tab.casefold(), ()))
    if len(infos) == 0:
        dfr('挂载输入件无该表（范围外字段行）'); continue
    if len(infos) > 1:
        dfr(f'挂载输入件物理定位多读（匹配{len(infos)}条）'); continue
    ty, dbn = infos[0]
    if (tab.casefold(), fen.casefold()) not in mnt_pairs:
        dfr('（数据表,字段）不在挂载输入件对集'); continue
    path = path_ok.get(l4) or path_fb3.get(l4)
    rows.append((path, l4, str(fzh).strip(), ty, dbn, '', tab, fen))
rows.sort(key=lambda r: (r[1], r[6].casefold(), r[7].casefold(), r[0]))

# ---- 7. 写件（模板原件复制→填行，行3起）----
shutil.copyfile(Tmpl, OUT)
wb = openpyxl.load_workbook(OUT); ws = wb['逻辑实体']
for i, (path, l4, attr, ty, dbn, sch, tab, fld) in enumerate(rows):
    rr = 3 + i
    ws.cell(rr, 1, path); ws.cell(rr, 2, l4); ws.cell(rr, 4, attr)
    ws.cell(rr, 22, ty); ws.cell(rr, 23, dbn); ws.cell(rr, 24, sch)
    ws.cell(rr, 25, tab); ws.cell(rr, 26, fld)
wb.properties.creator = 'template-formatter(MUL-55)'
wb.properties.lastModifiedBy = 'template-formatter(MUL-55)'
wb.properties.created = datetime.datetime(2026, 11, 6, 10, 0, 0)
wb.properties.modified = datetime.datetime(2026, 11, 6, 10, 0, 0)
wb.save(OUT); wb.close()

# zip 时间戳归一化（幂等：openpyxl 默认写入当前时间导致 md5 不稳）
import zipfile
buf = {}
with zipfile.ZipFile(OUT) as z:
    for n in z.namelist():
        buf[n] = z.read(n)
import re
buf['docProps/core.xml'] = re.sub(
    rb'(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)',
    rb'\g<1>2026-11-06T10:00:00Z\g<2>', buf['docProps/core.xml'])
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for n, b in buf.items():
        zi = zipfile.ZipInfo(n, date_time=(1980, 1, 1, 0, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(zi, b)

# ---- 8. 四条硬门断言（独立回读复算）----
wb = openpyxl.load_workbook(OUT, read_only=True); ws = wb['逻辑实体']
it = ws.iter_rows(values_only=True); next(it); next(it)
prod = [r for r in it if any(c not in (None, '') for c in r)]
wb.close()
OPT = {}
for sn, col in (('Option_2', 3), ('Option_4', 5), ('Option_5', 6), ('Option_19', 20), ('Option_20', 21)):
    w2 = openpyxl.load_workbook(Tmpl, read_only=True); w3 = w2[sn]
    OPT[col] = {str(c[0]).strip() for c in w3.iter_rows(values_only=True) if c[0]}
    w2.close()
G = {}
G['G1_必填三列零空'] = all(str(r[0]).strip() and str(r[1]).strip() and str(r[3]).strip() for r in prod)
bad = [ (i+3, col, r[col-1]) for i, r in enumerate(prod) for col in (3,5,6,20,21)
        if r[col-1] not in (None, '') and str(r[col-1]).strip() not in OPT[col] ]
G['G2_枚举∈Option或空'] = not bad
fwd_bad = [(r[24], r[25]) for r in prod if (str(r[24]).casefold(), str(r[25]).casefold()) not in mnt_pairs]
tab_bad = [r[24] for r in prod if str(r[24]).casefold() not in {t.casefold() for t in mnt_tabs}]
l4_bad = {r[1] for r in prod} - union
G['G3_范围双向⊆挂载输入件'] = not fwd_bad and not tab_bad and not l4_bad
n_out_l4 = len({r[1] for r in prod})
G['G4_行数对账可复算'] = (len(prod) == len(rows) and len(prod) + len(defer) == len(seen))
l4_delivered = {r[1] for r in prod}
l4_full_defer = newL4 - l4_delivered
chain_of = {}
for l4 in newL4:
    inch = {t for t, l, *_ in [(x[0], x[1]) for x in raw] if l == l4}
    chain_of[l4] = 'both' if inch == {'主链', 'C档'} else ('主链' if '主链' in inch else 'C档')
stats = dict(
    set191=len(set191), set208=len(set208), overlap=len(ov), overlap_names=sorted(ov),
    union=len(union), stock=len(stock), hit_stock=len(hit_stock), hit_stock_names=sorted(hit_stock),
    newL4=len(newL4), path_ok=len(path_ok), path_fb3=sorted(path_fb3), path_none=len(path_none),
    raw_rows=len(raw), dedup_seen=len(seen), prod_rows=len(prod), defer=len(defer),
    defer_by_reason={}, out_l4=n_out_l4,
    l4_full_defer=sorted(l4_full_defer), l4_delivered_by_chain={}, l4_full_defer_by_chain={},
    g3_fwd_bad=len(fwd_bad), g3_tab_bad=len(tab_bad), g3_l4_bad=sorted(l4_bad),
    path_multi=R.get('path_multi', []), mnt=R['mnt'], raw_by_chain=R['raw_by_chain'],
    defer_l4_rows={}, mnt_raw_rows=0,
)
mnt_keys = list(tab_info.keys())
from collections import Counter
stats['defer_by_reason'] = dict(Counter(d['原因'].split('（')[0] for d in defer))
stats['l4_delivered_by_chain'] = dict(Counter(chain_of[l] for l in l4_delivered))
stats['l4_full_defer_by_chain'] = dict(Counter(chain_of[l] for l in l4_full_defer))
dl = defaultdict(int)
for d in defer:
    dl[(d['L4'], d['原因'].split('（')[0])] += 1
stats['defer_l4_rows'] = sorted([dict(L4=k[0], 原因=k[1], rows=v) for k, v in dl.items()], key=lambda x: -x['rows'])
md5 = hashlib.md5(open(OUT, 'rb').read()).hexdigest()
print(json.dumps({'GATES': G, 'md5': md5, 'stats': stats}, ensure_ascii=False, indent=1))
sys.exit(0 if all(G.values()) else 1)
