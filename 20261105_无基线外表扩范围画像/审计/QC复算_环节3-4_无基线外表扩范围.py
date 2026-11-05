# -*- coding: utf-8 -*-
"""QC 独立复算·MUL-39 环节3-4 表画像（无基线外表扩范围 898 表）
qc-auditor 独立质检：不采信执行方自评，全部从字段源/基线产物独立复算。
A 机械项 / B 语义深检备料 / C 全局一致性。
"""
import csv, sys, re, json, hashlib
from collections import defaultdict, Counter

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261105_无基线外表扩范围画像'
SRC  = f'{ROOT}/20261105_数据目录挂载任务'

def rd(p, enc='utf-8-sig'):
    with open(p, newline='', encoding=enc) as f:
        return list(csv.DictReader(f))

prod = rd(f'{TASK}/产物/环节3-4_表画像_无基线外表扩范围.csv')
keys = rd(f'{TASK}/输入/898键清单.csv')
base = rd(f'{SRC}/产物/环节3-4_表画像_数据目录挂载.csv')          # 593 基线
evid = rd(f'{SRC}/审计/逐表判定证据_环节3-4_表画像_数据目录挂载.csv')  # 逐表判定证据(4cbd381)

R = {}   # results
def rep(name, ok, detail):
    R[name] = (ok, detail)
    print(f'[{"PASS" if ok else "FAIL"}] {name}: {detail}')

# ---------- 基线/证据结构 ----------
print('== 基线结构 ==')
print('基线593列:', list(base[0].keys()))
print('证据列:', list(evid[0].keys()))
print('键清单列:', list(keys[0].keys()))
print('产物列:', list(prod[0].keys()))

# ---------- A 机械项 ----------
print('\n== A 机械项（独立复算） ==')
rep('A1 行数=898', len(prod)==898, f'{len(prod)}')
pk = [(r['表英文名称'].strip(), r['数据库名'].strip()) for r in prod]
rep('A1b 主键(表名+库名)唯一', len(set(pk))==898, f'唯一 {len(set(pk))}')
kpk = [(r['表名'].strip(), r['数据库名'].strip()) for r in keys]
rep('A1c 键集与898键清单全等', set(pk)==set(kpk), f'缺{len(set(kpk)-set(pk))} 多{len(set(pk)-set(kpk))}')

cols12 = list(prod[0].keys())
empt = defaultdict(list)
for i, r in enumerate(prod):
    for c in cols12:
        if not (r[c] or '').strip():
            empt[c].append(i+2)
rep('A2 12列无空值', not empt, dict(empt) if empt else '空值 0')

bad3 = [r['表英文名称'] for r in prod if r['是否非业务表'] not in ('是','否')]
rep('A3a 非业务∈{是,否}', not bad3, bad3[:10])
mx = [(r['表英文名称'],r['数据库名'],r['是否非业务表'],r['所属BI业务项']) for r in prod
      if (r['是否非业务表']=='是') != (r['所属BI业务项']=='无（技术实现表）')]
rep('A3b 互斥 非业务=是⇔BI=无（技术实现表）', not mx, mx[:10])

v6 = [r['表英文名称'] for r in prod if not ('，用于' in r['一句话业务场景'] and '在' in r['一句话业务场景'])]
rep('A4 句式骨架 在…，用于…', not v6, v6[:10])

WL5 = {'系统管理员','系统开发人员','系统自动','智能体agent'}
WL31 = ['商品管理员','补货专员','电商运营专员','营销运营专员','仓管员','调货专员','联盟运营专员','报关专员','商品企划专员','内容运营专员','核价专员','品牌管理员','商品数据管理员','库存管理员','库管员','财务专员','售后客服','物流专员','会员运营专员','商家运营专员','数据分析专员','品类运营专员','质检专员','采购专员','库存分析专员','结算专员','订单管理员','店铺店长','销售分析专员','培训管理员','商品主管']
subj_bad = []
subj_cnt = Counter()
for r in prod:
    s = r['一句话业务场景'].strip()
    hit = None
    for w in list(WL5)+WL31:
        if s.startswith(w): hit = w; break
    if hit is None: subj_bad.append(r['表英文名称'])
    else: subj_cnt[hit]+=1
rep('A5 主语∈五类31白名单且句首', not subj_bad, subj_bad[:15])
print('  主语分布:', dict(subj_cnt.most_common()))

bad7 = [r['表英文名称'] for r in prod if r['依据分级'] not in ('A','B','C')]
rep('A6a 依据分级∈{A,B,C}', not bad7, bad7[:10])
gc = Counter(r['依据分级'] for r in prod)
rep('A6b 分级计数 A14/B109/C775', gc=={'A':14,'B':109,'C':775}, dict(gc))
bc = Counter(r['是否非业务表'] for r in prod)
rep('A6c 业务503/非业务395', bc=={'否':503,'是':395}, dict(bc))

# 身份列（机械列）与键清单对账
kmap = {(r['表名'].strip(), r['数据库名'].strip()): r for r in keys}
idm = []
for r in prod:
    k = (r['表英文名称'].strip(), r['数据库名'].strip())
    kk = kmap.get(k)
    if kk is None: continue
    if r['表中文名称'] != kk['表中文名(本列采用)']: idm.append((k,'中文名',r['表中文名称'],kk['表中文名(本列采用)']))
    if r['数据源名称'] != kk['主源数据源名称']: idm.append((k,'源名',r['数据源名称'],kk['主源数据源名称']))
rep('A7 身份列与键清单零漂移(中文名=采用列/源名=主源)', not idm, idm[:8])

# BI 统计复算：业务表 BI 字符串数 / 归并根
def bi_root(s):
    return re.sub(r'（[^）]*）','',s).strip()
biz = [r for r in prod if r['是否非业务表']=='否']
bi_str = set(r['所属BI业务项'] for r in biz)
bi_roots = set(bi_root(r['所属BI业务项']) for r in biz)
rep('A8 BI字符串455/归并根267(修复轮随动)', (len(bi_str),len(bi_roots))==(455,267), f'字符串{len(bi_str)} 根{len(bi_roots)}')

# ---------- 证据与基线交叉 ----------
print('\n== 证据/基线交叉 ==')
print('证据行数:', len(evid), '基线行数:', len(base))
print('证据样例:', {k: evid[0][k] for k in list(evid[0])[:8]})
# 基线键集（593）
bkey = set((r['表英文名称'].strip(), r['数据库名'].strip()) for r in base)
bname = defaultdict(list)   # 表名(小写) -> [基线行]
for r in base: bname[r['表英文名称'].lower()].append(r)
bdb = defaultdict(set)      # 库名 -> 基线表名集合
for r in base: bdb[r['数据库名'].lower()].add(r['表英文名称'].lower())

# V11 复算：C 类=同库无基线表；B=同库有基线表但无同名/同族；A=同名或同族
PFX = ('dwd_','dws_','ods_','dim_','ads_','tbl_','tmp_')
SFX = ('_m','_mid','_t','_t1','_wm','0528')
def fam_root(n):
    n = n.lower()
    for p in PFX:
        if n.startswith(p): n = n[len(p):]
    for s in SFX:
        if n.endswith(s): n = n[:-len(s)]
    return n
lvl_bad = []
for r in prod:
    t = r['表英文名称'].lower(); db = r['数据库名'].lower(); lv = r['依据分级']
    same_name = t in bname and db not in [x['数据库名'].lower() for x in bname[t]]  # 跨库同名基线
    same_db_fam = any(fam_root(t)==fam_root(x) for x in bdb.get(db,()))
    if lv=='A' and not (same_name or same_db_fam): lvl_bad.append(('A虚标', r['表英文名称'], r['数据库名']))
    if lv=='B' and not bdb.get(db): lvl_bad.append(('B无同库基线', r['表英文名称'], r['数据库名']))
    if lv=='C' and bdb.get(db): lvl_bad.append(('C但同库有基线', r['表英文名称'], r['数据库名']))
rep('B0 分级先例条件独立复算(A有同名或同族/B同库有基线/C同库无基线)', not lvl_bad, lvl_bad[:12])

# V12 复算：主源同源基线系统提示 -> 所属系统逐字
src_sys = defaultdict(set)
for r in base: src_sys[r['数据源名称']].add(r['所属系统'])
v12 = []
for r in prod:
    s = r['数据源名称']
    if s in src_sys and r['所属系统'] not in src_sys[s]:
        v12.append((r['表英文名称'], s, r['所属系统'], sorted(src_sys[s])))
rep('B0b 同源系统提示逐字取值(V12)', not v12, v12[:10])
print('  有系统提示源数:', len([s for s in src_sys if any(r['数据源名称']==s for r in prod)]))

# ---------- C 全局一致性 ----------
print('\n== C 全局一致性 ==')
# C1 同库系统归属
db_sys = defaultdict(Counter)
for r in prod: db_sys[r['数据库名']][r['所属系统']] += 1
multi = {db: dict(c) for db,c in db_sys.items() if len(c)>1}
print('C1 同库多系统归属:', len(multi), '库')
for db,c in list(multi.items())[:20]: print('   ', db, c)

# C2 同族变体 BI 根统一（同库）
fam = defaultdict(set)
for r in prod:
    if r['是否非业务表']=='否':
        fam[(r['数据库名'].lower(), fam_root(r['表英文名称']))].add(bi_root(r['所属BI业务项']))
split = {k:v for k,v in fam.items() if len(v)>1}
rep('C2 同库同族 BI 根统一', not split, {f'{k[0]}:{k[1]}':v for k,v in list(split.items())[:10]}.keys() if split else '分裂 0')

# C3 跨库同名组：字段集相同 -> 根名+判定统一；字段集不同 -> 根名需可区分（括注）
xname = defaultdict(list)
for r in prod: xname[r['表英文名称'].lower()].append(r)
xdup = {k:v for k,v in xname.items() if len(v)>1}
print('C3 跨库同名键组:', len(xdup))

# C4 同根 BI 括注形态：同根不同全称（区分度由 L4 归并裁量，此处只报数）
root_full = defaultdict(set)
for r in prod:
    if r['是否非业务表']=='否':
        root_full[bi_root(r['所属BI业务项'])].add(r['所属BI业务项'])
print('C4 多括注根数:', sum(1 for v in root_full.values() if len(v)>1))

# ---------- 语义抽检备料 ----------
print('\n== B 语义抽检备料 ==')
import openpyxl
wb = openpyxl.load_workbook(f'{SRC}/输入/数据目录挂载任务20261105.xlsx', read_only=True)
ws = wb[wb.sheetnames[0]]
it = ws.iter_rows(values_only=True); next(it)
fields = defaultdict(list)          # (表名,库名) -> [(字段英文名,字段中名,数据源名称)]
for row in it:
    t, tc, fe, fc, dstype, dsname, db = row
    if t is None: continue
    fields[(str(t).strip(), str(db).strip())].append((str(fe or '').strip(), str(fc or '').strip(), str(dsname or '').strip()))
print('xlsx 物理键数:', len(fields))
# 键清单字段行对账
# 键清单字段行数对账（xlsx 库名/表名存在大小写多实例，小写归一聚合——与 Step0 同口径）
fln = defaultdict(int)
for k, v in fields.items():
    fln[(k[0].lower(), k[1].lower())] += len(v)
mis = [((r['表名']), r['数据库名'], fln.get((r['表名'].strip().lower(), r['数据库名'].strip().lower()), 0), r['字段行数(全源)'])
       for r in keys if fln.get((r['表名'].strip().lower(), r['数据库名'].strip().lower()), 0) != int(r['字段行数(全源)'])]
rep('A9 键清单字段行数与xlsx对账(小写归一,合计应=41804)', not mis and sum(int(r['字段行数(全源)']) for r in keys) == 41804, mis[:8])
with open(f'{TASK}/审计/_qc/_qc_fields.json','w',encoding='utf-8') as f:
    json.dump({f'{k[0]}|{k[1]}':v for k,v in fields.items()}, f, ensure_ascii=False)
print('字段源缓存落盘 _qc/_qc_fields.json（可再生缓存，不入库）')

# ---------- C 全局一致性（QC 层二：逐对口径，非整组全等） ----------
print('\n== C 全局一致性（QC 逐对复算） ==')
def fset(t, db):
    return frozenset((fe.lower() if fe else '') for fe,fc,src in fields.get((t, db), []))
xg = defaultdict(list)
for r in prod: xg[r['表英文名称'].lower()].append(r)
iso_viol, iso_pairs = [], 0
for name, rs in xg.items():
    if len(rs) < 2: continue
    for i in range(len(rs)):
        for j in range(i+1, len(rs)):
            a, b = rs[i], rs[j]
            if fset(a['表英文名称'], a['数据库名']) == fset(b['表英文名称'], b['数据库名']):
                iso_pairs += 1
                if bi_root(a['所属BI业务项']) != bi_root(b['所属BI业务项']) or a['是否非业务表'] != b['是否非业务表']:
                    iso_viol.append((name, a['数据库名'], b['数据库名'], a['所属BI业务项'], b['所属BI业务项']))
rep('C3a 跨库同构(字段集全等)逐对根名/判定统一', not iso_viol,
    f'同构对 {iso_pairs}，违例 {len(iso_viol)}：' + '；'.join(f'{v[0]}@{v[1]}↔{v[2]}「{v[3]}」vs「{v[4]}」' for v in iso_viol[:12]))

# 同库系统归属唯一（源驱动的多源库除外：按源分层后仍须每源唯一）
srcsplit = defaultdict(Counter)
for r in prod: srcsplit[(r['数据库名'], r['数据源名称'])][r['所属系统']] += 1
bad_src = {k: dict(c) for k,c in srcsplit.items() if len(c) > 1}
rep('C1b 同库同源系统归属唯一', not bad_src,
    '; '.join(f'{k[0]}@{k[1][-20:]}:{v}' for k,v in bad_src.items()))

print('\n== 汇总 ==')
fails = {k:v for k,v in R.items() if not v[0]}
print('FAIL项:', list(fails) if fails else '无（机械+分级条件+全局 全PASS）')

