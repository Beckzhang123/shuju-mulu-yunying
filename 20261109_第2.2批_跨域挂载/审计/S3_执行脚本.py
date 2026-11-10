#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S3 目录语义匹配（L4 归属候选）· 第2.2批 跨12库72表
MUL-178 · object-matcher · 规则版本 K16@a6f9148 · SP@3ab0dfe
断言体系：MUL-213 第4轮（@be81be7 基线）改为「快照＋纯函数判据＋已注册突变」协议，A20 由 harness 实测翻转

只出 L4 归属候选，不做 L3 判定（S4 职责）。
证据三类（R-A30 禁表名自证）：
  E1 614权威源锚点（L1/L2/L3 三元组在册性）
  E2 业务目录路径（候选实体所属 L3 与本表锚点 L3 的层级关系）
  E3 属性集语义（剔通用审计/维度/状态键后的"实质属性"交集 jac/cov）
判据顺序：T1排除→T2已有→T3后出现→T4沿用→T5新增（五通道顺序不可倒）
SP3：无法判定 → 转 S5 终裁清单（不得挂起、不得写"待人工/暂缓"）
"""
import csv, re, collections, collections as C, hashlib, json, os, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(BASE)
WS   = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
OBJ_XLSX  = os.path.join(REPO, '04_知识/平台四目录/业务对象20261105.xlsx')
CAT_XLSX  = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')

# ---------------- 通用属性词表（不构成实体身份证据） ----------------
AUDIT = {
 'create_time','update_time','create_user','update_user','create_user_id','update_user_id',
 'create_user_no','update_user_no','create_user_name','update_user_name','creator','editor',
 'edittm','createtm','del_flag','delflag','delete_flag','delete_token','syncupdatetime',
 'edit_flag','approval_time','approval_user','valid_flag','version','tenant_id','remark','remarks',
 'batch_time','request_time','approval_time','review_time','collect_date','statistics_date',
}
STATE = {'state','status','doc_status','task_status','pay_status','jd_status','order_status',
         'invoice_status','image_status','collect_status','sync_state','qyzt','valid_flag'}
KEY   = {'id','code','no','type','name','name2','parent_code','parent_code_type','code_type',
         'code_type_name','label_item','label_value','field_name','field_value','dict_code',
         'text_flag','personalization','udf1','udf2','sort','order_no','sort_num','xh','seq',
         'index_id','linenum','rule_id','rule_code','rule_name','path','impl','version'}
GRAIN = {'zone_no','zone_name','zone_code','brand_unit_no','brand_unit_name','brand_no','brand_name',
 'organ_no','organ_name','organ_type_no','operate_no','operate_name','operate_zone_no',
 'operate_managing_city_no','managing_city_no','managing_city_name','manage_city_no','manage_city_name',
 'biz_city_no','biz_city_name','channel_no','channel_name','channel_level','channel_level_name',
 'shop_no','shop_name','mall_no','mall_name','store_no','store_name','store_id','shop_lno',
 'region_no','region_name','region_code','region_id','province_no','city_no','county_no',
 'years','years_month','month_no','year_no','months','fiscal_year','period_sdate','target_date',
 'company_no','supplier_no','supplier_name','customer_no'}
GENERIC = AUDIT | STATE | KEY | GRAIN

def norm(s):
    return re.sub(r'[\s\(\)（）\[\]【】,，、。;；:：\'"“”]', '', str(s or '')).strip()

def load_614():
    import openpyxl
    wb = openpyxl.load_workbook(OBJ_XLSX, read_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True); hdr = list(next(it)); ix = {h:i for i,h in enumerate(hdr)}
    objs = {}
    for row in it:
        k = (row[ix['*L1']], row[ix['*L2']], row[ix['*L3']])
        objs[k] = {'l21': row[ix['L2-1']], 'def': row[ix['业务对象的定义']],
                   'dept': row[ix['归口业务部门']], 'tech': row[ix['归口技术部门']]}
    return objs

def load_catalog():
    import openpyxl
    wb = openpyxl.load_workbook(CAT_XLSX, read_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True); hdr = list(next(it)); ix = {h:i for i,h in enumerate(hdr)}
    ents = {}
    for row in it:
        e = row[ix['*逻辑实体名称']]
        if not e: continue
        p = row[ix['*所属目录']] or ''
        segs = [s for s in p.split('/') if s][1:]
        d = ents.setdefault(e, {'path': p, 'segs': segs, 'en': set(), 'cn': set(), 'n': 0})
        d['path'] = p; d['segs'] = segs; d['n'] += 1
        v = row[ix['数据属性英文名称']]
        if v: d['en'].add(str(v).strip().lower())
        v = row[ix['数据属性中文名称']]
        if v: d['cn'].add(norm(v))
    for e, d in ents.items():
        d['L1'] = d['segs'][0] if len(d['segs'])>0 else ''
        d['L2'] = d['segs'][1] if len(d['segs'])>1 else ''
        d['L3'] = d['segs'][-1] if d['segs'] else ''
    return ents

def load_batch():
    s2 = list(csv.DictReader(open(os.path.join(WS,'产物/S2_表画像.csv'), encoding='utf-8-sig')))
    ev = list(csv.DictReader(open(os.path.join(WS,'审计/S2_判定证据_逐表.csv'), encoding='utf-8-sig')))
    s0 = list(csv.DictReader(open(os.path.join(WS,'产物/S0_表级L2建议_跨域.csv'), encoding='utf-8-sig')))
    s1 = list(csv.DictReader(open(os.path.join(WS,'产物/S1_注释补全.csv'), encoding='utf-8-sig')))
    arch = list(csv.DictReader(open(os.path.join(WS,'输入/参考_第二批切片_S1存档.csv'), encoding='utf-8-sig')))
    evm = {(x['数据库名'], x['表英文名称']): x for x in ev}
    s0m = {(x['数据库名'], x['表英文名称']): x for x in s0}
    s1f = collections.defaultdict(lambda: {'en': set(), 'cn': set(), 'rows': 0})
    for r in s1:
        d = s1f[(r['数据库名'], r['表名'])]
        d['rows'] += 1
        if r['字段英文名']: d['en'].add(r['字段英文名'].strip().lower())
        if r['字段中名']: d['cn'].add(norm(r['字段中名']))
    af = collections.defaultdict(lambda: {'en': set(), 'cn': set(), 'rows': 0})
    for r in arch:
        d = af[(r['数据库名'], r['表名'])]
        d['rows'] += 1
        if r['字段英文名']: d['en'].add(r['字段英文名'].strip().lower())
        cn = r['字段中名补全'] or r['字段中名']
        if cn: d['cn'].add(norm(cn))
    return s2, evm, s0m, s1f, af

# ---------------- 判据 ----------------
def attributes_for(k, s1f, af):
    """返回 (en集合, cn集合, 来源标签)。S1 产物优先，不足则取 S1 存档切片（同批 792 行输入的分表视图）。"""
    if k in s1f and len(s1f[k]['en']) >= 3:
        return s1f[k]['en'], s1f[k]['cn'], 'S1产物(758字段行)'
    if k in af and len(af[k]['en']) >= 3:
        return af[k]['en'], af[k]['cn'], 'S1存档切片(792行分表·与S1产物同源)'
    return set(), set(), '无字段证据'

def substance(fields):
    return {a for a in fields if a not in GENERIC}

def compare(tbl_sub, ent):
    inter = tbl_sub & ent['en']
    sub = {a for a in inter if a not in GENERIC}
    denom = len(tbl_sub | (ent['en'] - GENERIC))
    jac = len(sub) / denom if denom else 0.0
    covT = len(sub) / len(tbl_sub) if tbl_sub else 0.0
    covE = len(sub) / len(ent['en'] - GENERIC) if (ent['en'] - GENERIC) else 0.0
    return sub, jac, covT, covE

def tier(sub_n, jac, covT, covE, level):
    """四档：A高 / B中 / C低 / None 无命中。level=1 本L3子树, 2 同L2。"""
    if level == 1:
        if sub_n >= 3 and jac >= 0.22: return 'A'
        if sub_n >= 2 and (jac >= 0.16 or (covE >= 0.30 and covT >= 0.20)): return 'B'
        if sub_n >= 1 and (jac >= 0.10 or covT >= 0.15): return 'C'
    else:
        if sub_n >= 5 and jac >= 0.40: return 'A'
        if sub_n >= 4 and jac >= 0.30: return 'B'
        if sub_n >= 3 and jac >= 0.25: return 'C'
    return None

def scan(ents, tbl_sub, L1, L2, L3):
    """R-A8 分级检索：①本L3子树 → ②同L2 → ③同L1。返回各级命中。"""
    out = {1: [], 2: [], 3: []}
    for n, d in ents.items():
        if d['L1'] != L1: continue
        lvl = 1 if d['L3'] == L3 else (2 if d['L2'] == L2 else 3)
        sub, jac, covT, covE = compare(tbl_sub, d)
        t = tier(len(sub), jac, covT, covE, lvl)
        if t:
            out[lvl].append({'n': n, 'tier': t, 'sub': sorted(sub), 'jac': jac,
                             'covT': covT, 'covE': covE, 'path': d['path'], 'nattr': d['n']})
    for lvl in out:
        out[lvl].sort(key=lambda x: ({'A':0,'B':1,'C':2}[x['tier']], -x['jac'], -len(x['sub'])))
    return out

def subtree_count(ents, L1, L2, L3):
    return sum(1 for d in ents.values() if d['L1'] == L1 and d['L3'] == L3)


_CAT_PATH_INDEX = None


def load_catalog_path_index():
    """路径感知的目录索引：{(L1,L3): {(实体名, 所属目录), ...}}。

    M1（catalog-lead 复核指出）·口径修正：`业务目录.xlsx` 里有 **18 个 L4 名跨 2 条路径重名**
    （`索赔单`／`采购订单`／`扣款单明细`…）。`load_catalog()` 用 `ents[e] = ...` **全局按名去重、
    后写覆盖**，于是「同名但不同路径」的两个实体只留一个——同一棵树里少算一个、别的树里
    多算一个。子树计数是**目录侧事实**：同名的两个实体在目录里就是两个实体，合并计入会让
    「子树 N 个 L4」这个数在所有跨路径场景下都不可复算。

    故子树计数改走 (名, 路径) 键；`ents`（属性面比对用）维持原按名口径不动——E3 属性交集
    要的是「这个实体有哪些列」，按名取任一具代表性副本即可，且实测两种口径下 E2 列 33 行零差异。
    """
    global _CAT_PATH_INDEX
    if _CAT_PATH_INDEX is not None:
        return _CAT_PATH_INDEX
    import openpyxl
    ws = openpyxl.load_workbook(CAT_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); hdr = list(next(it)); ix = {h: i for i, h in enumerate(hdr)}
    idx = collections.defaultdict(set)
    for row in it:
        e = row[ix['*逻辑实体名称']]
        if not e: continue
        p = row[ix['*所属目录']] or ''
        segs = [s for s in p.split('/') if s][1:]
        if len(segs) < 3: continue
        idx[(segs[0], segs[-1])].add((str(e), '/'.join(segs)))
    _CAT_PATH_INDEX = idx
    return idx


# A22 子树口径「路径感知真值登记表」（MUL-211 FAIL-2 销项：不再是豁免通道）
#
# 旧实现是 fail-open 豁免：判据 `if claimed != real and (表,claimed,real) not in 白名单`
# ——任何人塞一条 `('data_batch_relation', 999, 2)` 就能把真实不符压成绿（qc 实证），
# 且唯一那条 `(…,24,24)` 因 claimed==real 永不命中（死登记）。
#
# 现改为**真值登记表**，与判定解耦：
#   · 判据面不再有任何豁免——声明值必须等于「按名去重」复算值，否则一律转红（fail-closed）；
#   · 本表只登记「按名去重值 ≠ 路径感知真值」的行，供 S5 定夺口径，**不能用于放行任何行**；
#   · A22 反向断言：登记表须与数据逐行复算出的差异集**集合身份相等**。漏登记 → 红；
#     多登记（伪造/过期死条目，如 ('data_batch_relation',999,2)）→ 红。
# 每条 = dict(表英文名称, 按名去重值, 路径感知真值, 成因, 登记)
_SUBTREE_KNOWN_DRIFT = (
    dict(table='biz_project_oaprocess_main', name_dedup=24, path_aware=25,
         cause='「扣款单明细」跨 2 条路径重名（财务管理/应付管理/应付对账 与 '
               '商品采购/工程项目采购/工程项目结算）；load_catalog 按名去重只留一份，'
               '故本表所在子树按名口径少算 1',
         registered='MUL-213 第4轮（FAIL-2 销项；产物值 24 按原口径保留，差异交 S5 定夺）'),
)


def _subtree_dedup(ents, L1, L3):
    """按名去重口径的子树在册数——与 `load_catalog()` / 已交付产物**同源**。

    A22 用它判「产物声明值是否与产物自身口径一致」（判据面 fail-closed，无任何豁免）；
    路径感知真值由 `subtree_l4_registered()` 另给，二者差异仅在 `_SUBTREE_KNOWN_DRIFT`
    **登记**供 S5 定夺，并由 A22 反向校验「登记集 == 数据差异集」——登记不产生放行效力。
    """
    return sum(1 for d in ents.values() if d['L1'] == L1 and d['L3'] == L3)


def subtree_l4_registered(ents, L1, L2, L3):
    """①本L3子树「在册 L4 数」——**与表自身字段面无关**的目录事实。

    缺陷修复（MUL-201 / MUL-193 Q2 同源）：旧实现把 `len(sc[1])` 当子树数，而 `scan()`
    对实质属性 <3 的表直接 continue、对未过档位的实体也不计入——于是薄字段表（正是走
    SP3 的那批）必然得 0，E2 列自证「子树 0 个 L4」，实为「有 N 个 L4 但无属性交集」的
    结构性假 0。E2 是**目录侧**证据（业务目录 xlsx 在册实体），不得由**表侧**字段质量决定。

    口径（M1 二轮）：按 **(实体名, 所属目录)** 计数，非按名去重。跨路径同名视为两个实体。
    """
    return len(load_catalog_path_index().get((L1, L3), set()))


# ==================== 证据计算（IDF 加权，可复算） ====================
import math
DF = None
N_ENT = 0

def build_df(ents):
    df = collections.Counter()
    for d in ents.values():
        for a in d['en']:
            if a not in AUDIT: df[a] += 1
    global DF, N_ENT
    DF, N_ENT = df, len(ents)
    return df, len(ents)

def enc(f): return math.log(N_ENT/DF[f]) if DF.get(f) else math.log(N_ENT)

def metrics(tbl_en, tbl_cn, ent):
    """E3 属性集语义：只在"实质属性"（剔审计＋通用维度/状态/主外键）面上量化。
    covIDF = IDF 加权覆盖（本表实质属性中被实体命中的权重占比）
    subN   = 实质属性交集个数
    rareN  = 交集中的稀有名属性个数（df<=15）
    另给全属性面 jac 仅作留痕参考，不参与判级（R-A30：禁以通用列冒充证据）。"""
    # 通用列判定：仅在"通用词表 ∧ 全目录出现频次 >20"时剔除。
    # 落在通用词表但实际罕见（df<=20）的列仍是特异证据（如 jd_status 仅 1 个实体有）。
    A = {x for x in tbl_en if x not in AUDIT}
    SA = {x for x in A if not (x in GENERIC and DF.get(x, 0) > 20)}
    B = {x for x in ent['en'] if x not in AUDIT}
    SB = {x for x in B if not (x in GENERIC and DF.get(x, 0) > 20)}
    inter = A & B
    sub = SA & SB
    tw = sum(enc(x) for x in SA)
    covIDF = (sum(enc(x) for x in sub) / tw) if tw else 0.0
    rare = sorted([x for x in sub if DF.get(x, 0) <= 15])
    return dict(covIDF=covIDF, subN=len(sub), sub=sorted(sub),
                rareN=len(rare), rare=rare, inter=sorted(inter), interN=len(inter),
                nA=len(SA), nB=len(SB),
                jac=(len(inter) / len(A | B)) if (A and B) else 0.0,
                covE=(len(sub) / len(SB)) if SB else 0.0)

def scan(ents, tbl_en, tbl_cn, L1, L2, L3):
    out = {1: [], 2: [], 3: []}
    for n, d in ents.items():
        if d['L1'] != L1: continue
        lvl = 1 if d['L3'] == L3 else (2 if d['L2'] == L2 else 3)
        m = metrics(tbl_en, tbl_cn, d)
        if m['nA'] < 3: continue                       # 本表实质属性不足，不参与打分
        m.update(n=n, lvl=lvl, path=d['path'], nattr=d['n'])
        out[lvl].append(m)
    for k in (1, 2, 3):
        out[k].sort(key=lambda x: (-x['covIDF'], -x['rareN'], -x['subN']))
    return out


def scan_report(ents, tbl_en, tbl_cn, L1, L2, L3):
    """**留痕用**扫描：不过滤本表实质属性数（≠ 判定用的 scan）。

    判定面的 `scan()` 对实质属性 <3 的表直接返回空——薄字段表（正是走 SP3 的那批）因此拿到
    「—」，被误读成「子树 0 个 L4」。E2 是目录侧事实，必须与表侧字段质量解耦，故留痕面另走
    本函数：逐级给出**真实**最近邻与其 IDF 覆盖/实质交集（0 就如实写 0）。
    """
    out = {1: [], 2: [], 3: []}
    for n, d in ents.items():
        if d['L1'] != L1: continue
        lvl = 1 if d['L3'] == L3 else (2 if d['L2'] == L2 else 3)
        m = metrics(tbl_en, tbl_cn, d)
        m.update(n=n, lvl=lvl, path=d['path'], nattr=d['n'])
        out[lvl].append(m)
    for k in (1, 2, 3):
        out[k].sort(key=lambda x: (-x['covIDF'], -x['rareN'], -x['subN'], x['n']))
    return out


def level1_has_substantive_evidence(sc):
    """①级子树内是否存在**实质属性证据**（R-A30：候选存在须 E1+E2+E3 支撑）。

    要求至少一个在册 L4 与本表有非零的实质属性交集（subN>0 ∧ covIDF>0）。全零 → 该子树内
    没有任何实体属性面可支撑本表，候选只能由表中文名产生 = R-A30 禁的表名自证。
    """
    return any(m['subN'] > 0 and m['covIDF'] > 0 for m in sc[1])

# 度量列词根：按 token 边界匹配（禁把 value/valid 误当 val；禁 amount 里重复计 amt）
MEASURE_PAT = re.compile(
    r'(?:^|_)(amt|amount|cost|qty|count|num|number|rate|ratio|score|sales|sale|price|'
    r'val|value|profit|turnover|expence|expense|budget|discount|rental)'
    r'(?:_|$)|(?:^|_)(amt|amount|cost|qty|count|rate|ratio|score|expence|expense|budget)$',
    re.I)
STOPTOK = {'create','update','time','user','state','status','tenant','remark','remarks','type','name','code','no','id','del','flag'}
STOPCORE = {'任务','流程','信息','数据','记录','状态','明细','关系','配置','设置','类型','接口','商家','商品','角色','用户'}

def is_relation_table(tbl_en):
    if len(tbl_en) > 14: return False
    return not [f for f in tbl_en if MEASURE_PAT.search(f) and f not in GRAIN and f not in AUDIT]

def fk_links(tbl_en, ents, L1, L2, L3):
    out = []
    for n, d in ents.items():
        if d['L1'] != L1 or d['L3'] != L3: continue
        if n in STOPCORE: continue
        shared = {x for x in (tbl_en & d['en']) if x not in AUDIT and x not in GENERIC}
        if len(shared) >= 2 and d['n'] >= 6:
            out.append((n, sorted(shared), d['n'], d['path']))
    out.sort(key=lambda x: -len(x[1]))
    return out

def core_of(name):
    c = name
    for suf in ['信息表','信息','表','管理','配置','记录']:
        if c.endswith(suf) and len(c) > len(suf) + 1:
            return c[:-len(suf)]
    return c

def tokens(fields):
    return {x for f in fields for x in f.lower().split('_') if len(x) > 2 and x not in STOPTOK}

def root_evidence(t_cn, t_en, ents, L1, L2, L3):
    """①表中文字段名逐字含在册 L4 名核；②英文属性词根有交集（双信号＝属性语义证据）。"""
    out = []
    ttok = tokens(t_en)
    for n, d in ents.items():
        if d['L1'] != L1: continue
        lvl = 1 if d['L3'] == L3 else (2 if d['L2'] == L2 else 3)
        if lvl == 3: continue
        c = core_of(n)
        if len(c) < 3 or c in STOPCORE: continue
        hits = [f for f in t_cn if c in f and len(f) <= len(c) + 6]
        if not hits: continue
        shared = ttok & tokens(d['en'])
        if shared:
            out.append(dict(lvl=lvl, n=n, core=c, fields=hits[:4],
                            shared=sorted(shared)[:6], path=d['path'], nattr=d['n']))
    out.sort(key=lambda x: (x['lvl'], -len(x['shared']), -len(x['core'])))
    return out

NAME_PREFIX_STRIP = [r'^rpa数据采集表', r'^rpa数据采集', r'^电商RPA', r'^rpa数据', r'^NC_', r'^org_']

def new_l4_name(cn):
    """新建 L4 候选定名：去括号/符号/系统前戳/报表后缀，过 R-N5 字符集（中文/英文/数字/下划线），名词短语。"""
    s = str(cn or '')
    s = re.sub(r'[（(][^）)]*[）)]', '', s)
    s = re.sub(r'[&＆]', '', s)
    s = re.sub(r'[-—/\\.]', '', s)
    for pat in NAME_PREFIX_STRIP:
        s = re.sub(pat, '', s)
    s = re.sub(r'报表$', '', s)
    s = re.sub(r'年度表$', '年度', s)
    s = re.sub(r'[^一-龥A-Za-z0-9_]', '', s)
    if s.startswith('IM') and s.endswith('项目表'):
        s = '项目信息表'
    return s.strip('_')

def norm_cn(s):
    s = re.sub(r'[（(][^）)]*[）)]', '', str(s or ''))
    s = re.sub(r'[-—&＆/\\.]', '', s)
    return s

# 报表族归并表：同族多表 → 一个 L4（R-N1 复用优先＋逻辑实体阶段不做水平拆分；
# 「按城市/按地区」「按月/按年」「汇总/进度/明细」属粒度层，留物理模型，不各立 L4）
FAMILY_RULES = [
    (r'^品宣|^品牌宣传', '品宣投放产出'),
    (r'^展卖分析', '展卖分级销额'),
    (r'^展卖明细', '展卖场次费用'),
    (r'^展卖月度效率', '展卖场次费用'),
    (r'^费用明细', '市场费用项目明细'),
    (r'^费用进度|^费用汇总', '市场费用执行汇总'),
    (r'^多品联动|^周年庆', '多品联动周年庆投入产出'),
    (r'^市场VM', '市场VM陈列投入'),
    (r'^竞品渠道', '竞品渠道结构'),
]

def family_of(cn):
    n = norm_cn(cn).strip()
    for pat, fam in FAMILY_RULES:
        if re.search(pat, n): return fam
    return None

# ==================== 裁决（五通道顺序不可倒：T1→T2→T3→T4→T5） ====================
# 阈值（本批实测标定，自证件 A9 复核）：均在"实质属性面"（剔审计＋通用维度/状态/主外键）上计算
TH_COV_T4_HI   = 0.30   # ①本L3子树 结构同构（高）
TH_RARE_T4_HI  = 2      #    稀有名属性（df<=15）下限
TH_COV_T4_MID  = 0.18   # ①本L3子树 中置信下限
TH_SUB_T4_MID  = 2
TH_COV_L2      = 0.40   # ②同L2 高覆盖
TH_RARE_L2     = 3
TH_COV_L3      = 0.55   # ③同L1跨L2（须 S5 判颗粒度）
TH_RARE_L3     = 5

def _alt_ev_note(rt):
    """R-A30 转 S5 时如实申报「本可补证据保留」的替代路径（qc 修法的第二选项）。

    有替代证据不等于证据充分：若字段中文名核同时点名 **≥2 个不同在册 L4**（双核同现），补任一侧
    都是替 S5 拍板，故仍转 S5 并把歧义随证据移交；英文属性交集若全是通用维度键则不计（R-A30）。
    """
    if not rt:
        return ''
    names = sorted({x['n'] for x in rt})
    if len(names) >= 2:
        return '｜⚠移交 S5 的歧义：字段中文名核同时点名 %d 个在册 L4（%s），三者互斥，' \
               '补任一侧即替 S5 拍板，故不自行保留候选；请 S5 依建模语境择一或判新族' % (
                   len(names), '／'.join(names[:4]))
    return '｜⚠移交 S5：字段中文名核仅点名「%s」一处（非属性交集证据，证据级低于 E3 实质交集）' % names[0]


def decide_raw(k, r, e, a, aok, en, cn, src, sc, ents, objs, s0r, sc_report=None):
    ch = e['终裁处置类']
    p = a.split('/'); L1, L2, L3 = (p + ['', '', ''])[:3]
    out_flow = '否' if ch in ('T2', 'EXCLUDE') else '是'
    # 子树在册数：维持**按名去重**口径（与已交付产物一致，本单不允许改产物值）。
    # 该口径的已知偏差见 A22 的白名单登记：跨路径同名实体（`扣款单明细`）只保留一份，
    # 使 biz_project_oaprocess_main 的声明 24 低于路径感知真值 25。口径取舍与理由在自证说明 §十二。
    sub_n = len([x for x in ents.values() if x['L1'] == L1 and x['L3'] == L3]) if aok else 0
    prov = (s0r.get('代决标记') or '').strip()

    # 闸0 EXCLUDE：无业务归属技术表 → 出流程不挂载（R-A21 判定顺序首位）
    if ch == 'EXCLUDE':
        return dict(cand='（出流程·不挂载）', candtype='—', src='—', conf='高',
                    channel='出流程（EXCLUDE）', sub='S2 终裁无业务归属技术表（R-A21）',
                    out_flow='否', attr_ev=False,
                    why='S2 终裁 EXCLUDE：S3 逐行登记，不做 L4 归属匹配；①级L3子树 %d 个在册 L4' % sub_n)

    # 闸1 E1 614 锚点在册性。失效时若字段形态明确为字典类，仍可按 T2 给"只建 L4"定位（不改锚点，问题留 S5）。
    if not aok:
        na0 = [x for x in en if x not in AUDIT]
        DC = {'code','name','name2','type','code_type','code_type_name','parent_code',
              'parent_code_type','status','order_no','remark','remarks','udf1','udf2',
              'state','dict_code','field_name','field_value','dictionary_key','dictionary_value'}
        dicty0 = [x for x in na0 if x in DC]
        if len(na0) >= 4 and len(dicty0)/len(na0) >= 0.70 and any(x in na0 for x in ('code','parent_code','dict_code')):
            return dict(cand='（T2字典类·挂所属对象）', candtype='L4槽位（T2 字典类）',
                        src='T2 只建 L4（R-A21 规则/配置数据·按字段形态判）', conf='低',
                        channel='T2只建L4', sub='字典类（E1锚点失效·L4 宿主待 S5 指定）',
                        out_flow=out_flow, attr_ev=False,
                        why='E1 依据失效：614锚点「%s」不在册，检索域不可定；但 E3 属性集语义明确——'
                            '非审计列 %d 项中字典骨架列 %d 项（%s），零度量列 → 仍判 T2 只建 L4；'
                            '宿主 L3 待 S5 随锚点纠错一并指定' % (a, len(na0), len(dicty0), sorted(dicty0)))

    # 闸2 域归属为代决待批（不单独拦截；作为"依据待批"提示追加到理由链，并压一档置信度）
    caveat = ''
    if prov:
        caveat = ('｜②依据待批：本表 L1/L2 出自 S0 〔代决·可推翻·明早补批〕（MUL-134 评论＋ADJ 待编号），'
                  '本行 L4 候选以该域子树为检索前提——若域归属被推翻，本行候选随之作废')

    # 闸3 T4 结构同构（①本L3子树 高/中 双档）
    for m in sc[1]:
        if (m['covIDF'] >= TH_COV_T4_HI and m['rareN'] >= TH_RARE_T4_HI) or \
           (m['covIDF'] >= 0.45 and m['subN'] >= 4):
            return dict(cand=m['n'], candtype='在册L4', src='目录在册（E2 ①本L3子树：%s）' % m['path'],
                        conf='高', channel='T4沿用既有L4', sub='结构同构（R-N1 复用优先＋E3 属性集语义）',
                        out_flow=out_flow, attr_ev=True,
                        why='E3 属性集语义：IDF加权覆盖 %.2f、稀有名属性 %d 个 %s、实质交集 %d 项 %s' % (
                            m['covIDF'], m['rareN'], m['rare'][:4], m['subN'], m['sub']))
    for m in sc[1]:
        if m['covIDF'] >= TH_COV_T4_MID and m['subN'] >= TH_SUB_T4_MID:
            return dict(cand=m['n'], candtype='在册L4', src='目录在册（E2 ①本L3子树：%s）' % m['path'],
                        conf='中', channel='T4沿用既有L4', sub='同L3子树中置信命中（交 S5 复核颗粒度）',
                        out_flow=out_flow, attr_ev=True,
                        why='E3 属性集语义：IDF加权覆盖 %.2f、实质交集 %d 项 %s（未达高门）' % (
                            m['covIDF'], m['subN'], m['sub']))
    # ②同L2
    for m in sc[2]:
        if m['covIDF'] >= TH_COV_L2 and m['rareN'] >= TH_RARE_L2:
            return dict(cand=m['n'], candtype='在册L4', src='目录在册（E2 ②同L2：%s）' % m['path'],
                        conf='中', channel='T4沿用既有L4', sub='同L2高覆盖命中（R-A8 ②级）',
                        out_flow=out_flow, attr_ev=True,
                        why='E3 属性集语义：跨L3但同L2，IDF加权覆盖 %.2f、稀有名属性 %d 个 %s' % (
                            m['covIDF'], m['rareN'], m['rare'][:4]))

    # 闸4 T3 关系表挂靠后出现对象（唯一宿主 + ≥2 共有业务列 + 零度量）
    if is_relation_table(en):
        fk = fk_links(en, ents, L1, L2, L3)
        if len(fk) == 1:
            n, shared, nn, path = fk[0]
            return dict(cand=n, candtype='在册L4',
                        src='目录在册（E2 ①本L3子树·外键指向：%s）' % path, conf='中',
                        channel='T3关系表挂靠', sub='关系实体归属后出现对象（书p.150）',
                        out_flow=out_flow, attr_ev=True,
                        why='E3 属性集语义：关系表形态（%d 字段、度量列 0），共有业务列 %s 为宿主实体主键' % (
                            len(en), shared))

    # 闸5 T4 词根同源（表中文属性名＋英文属性词根 双信号，唯一命中）
    rt = root_evidence(cn, en, ents, L1, L2, L3)
    if rt and len({x['n'] for x in rt}) == 1:
        b = rt[0]
        return dict(cand=b['n'], candtype='在册L4',
                    src='目录在册（E2 %s级·词根同源：%s）' % ('①' if b['lvl'] == 1 else '②', b['n']),
                    conf='中', channel='T4沿用既有L4', sub='词根同源（E3 属性语义唯一命中）',
                    out_flow=out_flow, attr_ev=True,
                    why='E3 属性集语义：表中文字段 %s 逐字含实体名核「%s」＋英文属性词根交集 %s' % (
                        b['fields'], b['core'], b['shared']))

    # 闸6 ③同L1跨L2（弱命中，须 S5 判颗粒度）
    for m in sc[3]:
        if m['covIDF'] >= TH_COV_L3 and m['rareN'] >= TH_RARE_L3:
            return dict(cand=m['n'], candtype='在册L4',
                        src='目录在册（E2 ③同L1跨L2：%s）' % m['path'], conf='低',
                        channel='T4疑似沿用', sub='跨L2高覆盖（R-A8 ③级·须 S5 判颗粒度）',
                        out_flow=out_flow, attr_ev=True,
                        why='E3 属性集语义：跨L2命中，IDF加权覆盖 %.2f、稀有名属性 %d 个 %s' % (
                            m['covIDF'], m['rareN'], m['rare'][:4]))

    # 闸6c 主数据兜底：本表若为维度/主数据形态（列多为通用维度键），维度键即其业务实质。
    # 退回"非审计列"面再判一次，阈值压严（覆盖≥0.45 且 交集≥3），命中即采信。
    n_sub = len([x for x in en if x not in AUDIT and x not in GENERIC])
    n_all = len([x for x in en if x not in AUDIT])
    if n_sub < 3 and n_all >= 3 and n_all > 0 and (n_all - n_sub) / n_all >= 0.60:
        best = None
        for n, d in ents.items():
            if d['L1'] != L1: continue
            lvl = 1 if d['L3'] == L3 else (2 if d['L2'] == L2 else 3)
            if lvl == 3: continue
            A = {x for x in en if x not in AUDIT}
            B = {x for x in d['en'] if x not in AUDIT}
            inter = A & B
            tw = sum(enc(x) for x in A)
            cov = (sum(enc(x) for x in inter) / tw) if tw else 0.0
            if cov >= 0.45 and len(inter) >= 3:
                if best is None or cov > best[1]:
                    best = (n, cov, sorted(inter), lvl, d['path'])
        if best:
            n, cov, inter, lvl, path = best
            return dict(cand=n, candtype='在册L4',
                        src='目录在册（E2 %s级·主数据兜底：%s）' % ('①' if lvl == 1 else '②', path),
                        conf='中', channel='T4沿用既有L4',
                        sub='主数据形态命中（维度键即业务实质）', out_flow=out_flow, attr_ev=True,
                        why='E3 属性集语义：本表 %d/%d 列为通用维度键（属主数据形态，维度键即其业务实质），'
                            '退回非审计面比对：覆盖 %.2f、共有列 %s' % (n_all - n_sub, n_all, cov, inter))

    # 闸6b T2 字典类定位：**按字段形态判**（禁表名自证），不按表名关键词。
    # 判据：非审计列 ≥4 且 字典骨架列（code/name/type/parent_code/code_type/status/order_no/remark）
    #       占比 ≥ 0.70，且 至少出现 code 与 parent_code 之一对层次键，且 零度量列。
    DICT_COLS = {'code', 'name', 'name2', 'type', 'code_type', 'code_type_name',
                 'parent_code', 'parent_code_type', 'status', 'order_no', 'remark', 'remarks',
                 'text_flag', 'personalization', 'udf1', 'udf2', 'state', 'dict_code',
                 'field_name', 'field_value', 'dictionary_key', 'dictionary_value'}
    na = [x for x in en if x not in AUDIT]
    dicty = [x for x in na if x in DICT_COLS]
    has_hier = any(x in na for x in ('code', 'parent_code', 'dict_code'))
    DICT_PAYLOAD = {'dictionary_value', 'field_value', 'dict_value', 'code_value', 'label_value'}
    has_meas = any(MEASURE_PAT.search(x) and x not in GRAIN and x not in DICT_PAYLOAD for x in na)
    if ch == 'T2' and len(na) >= 4 and len(dicty) / len(na) >= 0.70 and has_hier and not has_meas:
        return dict(cand='（T2字典类·挂所属对象）', candtype='L4槽位（T2 字典类）',
                    src='T2 只建 L4（R-A21 规则/配置数据）', conf='中',
                    channel='T2只建L4', sub='字典类：不建 L3，L4 挂所属对象',
                    out_flow=out_flow, attr_ev=False,
                    why='E2 目录路径：①本L3子树 %d 个在册 L4 中无"通用字典"实体（本域字典统一由平台层承载）；'
                        'E3 属性集语义：非审计列 %d 项中字典骨架列 %d 项（%s），零度量列 → '
                        '按 T2 只建 L4，挂本表所属 L3 的业务对象，交 S5 定宿主' % (
                            sub_n, len(na), len(dicty), sorted(dicty)))

    # 闸7 E3 属性证据不足（实质属性 <3）→ 无法判定，转 S5
    if n_sub < 3:
        return dict(cand='（无候选）', candtype='—', src='—', conf='—',
                    channel='SP3转S5', sub='E3依据不足：实质属性仅 %d 项' % n_sub,
                    out_flow=out_flow, attr_ev=False,
                    why='E3 属性集语义缺失：剔除审计与通用维度/状态/主外键后仅 %d 个实质属性（原 %d 字段），'
                        '无法计算覆盖；依 SP3 转 S5 终裁' % (n_sub, len(en)))

    # 闸8 T5 新建 L4 候选（族归并 → 聚合口径 → 单一主题；R-N5 字符集；终审交人工）
    named = sorted({x['n'] for x in rt})
    fam = family_of(r['表中文名称'])
    if fam:
        nm, tag = fam, '报表族归并（R-N1 复用优先：同族多粒度归一个 L4，粒度由 L5 维度承载）'
    elif len(named) >= 2:
        nm, tag = new_l4_name(r['表中文名称']), '聚合口径（字段同时点名 %s）' % '/'.join(named)
    else:
        nm, tag = new_l4_name(r['表中文名称']), '单一主题'
    if not nm or len(nm) < 2:
        return dict(cand='（无候选）', candtype='—', src='—', conf='—',
                    channel='SP3转S5', sub='定名无效（R-N5 归一后不足 2 字）', out_flow=out_flow,
                    attr_ev=False,
                    why='表中文名「%s」经 R-N5 字符集归一后不足 2 字，无法给出合格 L4 定名' % r['表中文名称'])
    # ── R-A30 实质闸（MUL-201 修复）：候选**存在与否**须 E1+E2+E3 三者支撑 ──
    # 「叫什么名」可依表中文名语义，但「有没有候选」不行。
    # 分两种子树形态，证据性质不同，必须分开处理（这是 MUL-190 Q2 与 S3 实质结论的分界）：
    #  (a) 子树在册 L4 > 0，但**无一个与本表有实质属性交集** → 候选只可能由表中文名产生，
    #      无 E3 支撑 = R-A30 禁的表名自证 → 转 S5 留全部证据（MUL-201 必改①，实测 28 行）。
    #  (b) 子树在册 L4 = 0（业务目录在该主题下无实体）→ 不覆盖证明由 E2 本身给足（客观目录事实：
    #      没有可比对的实体，故不存在"漏挂"），T5 新建候选正是该形态的正确出口。此为 cms 34 表
    #      所在的「目录真缺口」形态（catalog-lead 于 MUL-133 评论区已确认为真缺口而非匹配失败），
    #      不得因零交集而误转 S5。
    if sub_n > 0 and not level1_has_substantive_evidence(sc):
        rep = sc_report or sc
        t1 = rep[1][0] if rep[1] else None
        return dict(cand='（无候选）', candtype='—', src='—', conf='—',
                    channel='SP3转S5',
                    sub='R-A30 实质证据缺失：①级子树在册 %d 个 L4，最近邻实质交集 0 项' % sub_n,
                    out_flow=out_flow, attr_ev=False,
                    why='R-A30 禁表名自证：①本L3子树（%s/%s/%s）在册 L4 %d 个，最近邻%s的实质属性交集 %d 项、'
                        'IDF覆盖 %.3f，**①级零属性证据**——候选「%s」若成立只可能来自表中文名语义，'
                        '不构成本对象存在的 E3 支撑；依 SP3 转 S5 终裁（附全部证据，不回流悬置）%s' % (
                            L1, L2, L3, sub_n,
                            '「%s」' % t1['n'] if t1 else '（无）',
                            t1['subN'] if t1 else 0, t1['covIDF'] if t1 else 0.0, nm,
                            _alt_ev_note(root_evidence(cn, en, ents, L1, L2, L3))))
    m0 = (sc[1] or sc[2] or [None])[0]
    det = ('；①级最近邻「%s」IDF覆盖 %.2f、实质交集 %d 项，未达阈值' % (m0['n'], m0['covIDF'], m0['subN'])) \
          if m0 else '；①级无任一实体产生属性交集'
    CH_SEM = {
        'T1': 'R-A21 T1 报告数据：不建 L3，L4 挂靠/新建于所述业务对象（614锚点L3）之下；'
              '报告表携带派生度量（环比/同比/预算差额等），与事务实体属性面天然低重合，故置信度压为低',
        'T2': 'R-A21 T2 规则/配置数据：不建 L3，L4 挂所属对象',
        'NORMAL': 'R-A21 NORMAL 事务/主数据：可正常新建 L4',
    }
    det = CH_SEM.get(ch, '') + det
    return dict(cand=nm, candtype='新建L4候选',
                src='新建（①本L3子树 %d 个在册 L4 无同构实体；%s）' % (sub_n, tag),
                conf='低' if ch == 'T1' else '中',
                channel='T5新建L4候选', sub='无在册同构实体（终审交人工）',
                out_flow=out_flow, attr_ev=True,
                why='E3 属性集语义不足：①本L3子树 %d 个在册 L4%s → 无在册同构实体，R-N1 无旧名可复用，'
                    '依表中文名语义定名（R-N5 字符集已过），交 S5 核定颗粒度与主从（R-N3）' % (sub_n, det))

def decide_one(k, r, e, a, aok, en, cn, src, sc, ents, objs, s0r, sc_report=None):
    """裁决入口：调 decide_raw 后在理由链追加"依据待批"提示（S0 代决行）。"""
    d = decide_raw(k, r, e, a, aok, en, cn, src, sc, ents, objs, s0r, sc_report)
    prov = (s0r.get('代决标记') or '').strip()
    if prov and d['channel'] not in ('出流程（EXCLUDE）', 'SP3转S5'):
        d['why'] = d['why'] + ('｜②依据待批：本表 L1/L2 出自 S0 〔代决·可推翻·明早补批〕'
                               '（MUL-134 评论＋ADJ 待编号），本行 L4 候选以该域子树为检索前提——'
                               '域归属若被推翻，本行候选随之作废')
        if d['conf'] == '高': d['conf'] = '中'
    return d

# ==================== 主流程 ====================
OUT_COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项',
            'S2处置类', '是否出流程', '本表所属L1', '本表所属L2', '614锚点L3',
            'L4归属候选', '候选类型', '候选来源', '置信度',
            '证据指针', '证据类型', '通道', '通道裁决理由链', '检索留痕',
            '终审标记', '代决标记']

S5_COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', 'S2处置类',
           '本表所属L1', '本表所属L2', '614锚点L3', '转S5原因',
           'E1-614锚点在册性', 'E1-锚点定义摘要',
           'E2-①级子树在册L4数', 'E2-①级最近邻', 'E2-②同L2最近邻', 'E2-③同L1最近邻',
           'E3-本表实质属性清单', 'E3-与①级最近邻实质交集', 'E3-IDF加权覆盖', 'E3-稀有名属性',
           '全部证据留痕', '代决标记']

def build():
    objs = load_614(); ents = load_catalog()
    s2, evm, s0m, s1f, af = load_batch()
    build_df(ents)

    rows = []
    for i, r in enumerate(s2, 1):
        k = (r['数据库名'], r['表英文名称'])
        e = evm[k]; a = e['614锚点(L3)']; p = a.split('/')
        aok = len(p) == 3 and tuple(p) in objs
        en, cn, src = attributes_for(k, s1f, af)
        sc = scan(ents, en, cn, p[0], p[1], p[2]) if aok else {1: [], 2: [], 3: []}
        scr = scan_report(ents, en, cn, p[0], p[1], p[2]) if aok else {1: [], 2: [], 3: []}
        d = decide_one(k, r, e, a, aok, en, cn, src, sc, ents, objs, s0m[k], scr)
        d.update(i=i, k=k, r=r, e=e, a=a, aok=aok, en=en, cn=cn, fsrc=src, sc=sc, scr=scr)
        rows.append(d)
    return objs, ents, rows, s2, evm, s0m, s1f, af

def evidence_type(d):
    s = d['sub']
    if d['channel'] == 'SP3转S5': return 'E1+E2+E3（全留痕，结论=待S5）'
    if d['channel'] == '出流程（EXCLUDE）': return 'E1+E2（S2 终裁为处置前提）'
    if d['channel'] == 'T2只建L4': return 'E1+E2+E3'
    if d['attr_ev']: return 'E1+E2+E3（含属性集实质交集）'
    return 'E1+E2'

def search_trace(d):
    p = d['a'].split('/')
    L1, L2, L3 = (p + ['', '', ''])[:3]
    if not d['aok']: return '①—④ 未执行（614锚点不在册，检索域不可定）'
    n1 = len([x for x in d['sc'][1]]); n2 = len([x for x in d['sc'][2]]); n3 = len([x for x in d['sc'][3]])
    used = '%s（命中「%s」）' % ('①本L3子树', d['cand']) if d['channel'] in ('T4沿用既有L4', 'T3关系表挂靠', 'T5新建L4候选') else '—'
    if d['channel'] == 'T4疑似沿用': used = '③同L1（命中「%s」）' % d['cand']
    return ('①本L3子树（%s/%s/%s）候选 %d 个 → ②同L2（%s/%s）%d 个 → '
            '③同L1（%s）%d 个；裁决用层=%s') % (L1, L2, L3, n1, L1, L2, n2, L1, n3, used)

def final_mark(d):
    ch = d['channel']
    if ch == '出流程（EXCLUDE）': return '机裁（S2 终裁 EXCLUDE，S3 不改判）'
    if ch in ('T4沿用既有L4', 'T4疑似沿用') and d['conf'] in ('高', '中'):
        return '机裁可终审（高/中置信）' if d['conf'] == '高' else '机裁＋S5复核（中置信）'
    if ch == 'T3关系表挂靠': return '机裁＋S5复核（关系实体挂靠）'
    if ch == 'T2只建L4': return '机裁＋S5定宿主（T2 字典类）'
    if ch == 'T5新建L4候选': return '人工终审（T5 新建 L4 候选·已成表）'
    return 'S5 终裁（S3 无法判定·已附全部证据）'

def write_outputs(objs, ents, rows, s2, evm, s0m, s1f, af):
    os.makedirs(os.path.join(WS, '产物'), exist_ok=True)
    os.makedirs(os.path.join(WS, '审计'), exist_ok=True)
    p_out = os.path.join(WS, '产物/S3_L4归属候选.csv')
    p_s5  = os.path.join(WS, '产物/S3_转S5终裁清单.csv')

    with open(p_out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(OUT_COLS)
        for d in rows:
            r = d['r']; e = d['e']; p = d['a'].split('/')
            w.writerow([d['i'], d['k'][0], d['k'][1], r['表中文名称'], e['所属BI业务项'],
                        e['终裁处置类'], d['out_flow'],
                        p[0] if len(p) > 0 else '', p[1] if len(p) > 1 else '', d['a'],
                        d['cand'], d['candtype'], d['src'], d['conf'],
                        d['why'], evidence_type(d), d['channel'], d['sub'], search_trace(d),
                        final_mark(d), ((s0m[d['k']].get('代决标记') or '').strip() or '非代决（S0 已确定）')])

    with open(p_s5, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(S5_COLS)
        n = 0
        for d in rows:
            if d['channel'] != 'SP3转S5': continue
            n += 1
            r = d['r']; e = d['e']; p = d['a'].split('/')
            # E2 用留痕面（scr）：不过滤本表实质属性数，给出**真实**子树在册 L4 数与真实最近邻。
            # 旧实现取判定面 sc（nA<3 时为空），薄字段表因此自证「子树 0 个 L4」= 结构性假 0
            # （MUL-193 Q2 必改 3 / MUL-201 必改 ② 同源）。
            sc = d['scr']
            n1 = subtree_l4_registered(ents, p[0], p[1], p[2]) if d['aok'] else 0
            n2 = len([x for x in sc[2]]); n3 = len([x for x in sc[3]])
            t1 = sc[1][0] if sc[1] else None
            t2 = sc[2][0] if sc[2] else None
            t3 = sc[3][0] if sc[3] else None
            # 本表实质属性清单
            SA = sorted([x for x in d['en'] if x not in AUDIT and x not in GENERIC])
            inter = t1['sub'] if t1 else []
            w.writerow([n, d['k'][0], d['k'][1], r['表中文名称'], e['所属BI业务项'], e['终裁处置类'],
                        p[0] if len(p) > 0 else '', p[1] if len(p) > 1 else '', d['a'], d['sub'],
                        '在册' if d['aok'] else '不在册（锚点三元组无匹配）',
                        (objs.get(tuple(p), {}) or {}).get('def', '') if d['aok'] else '—',
                        n1,
                        ('%s（IDF覆盖 %.2f、实质交集 %d 项 %s）' % (t1['n'], t1['covIDF'], t1['subN'], t1['sub'])) if t1 else '—',
                        ('%s（IDF覆盖 %.2f、稀有名属性 %d）' % (t2['n'], t2['covIDF'], t2['rareN'])) if t2 else '—',
                        ('%s（IDF覆盖 %.2f、稀有名属性 %d）' % (t3['n'], t3['covIDF'], t3['rareN'])) if t3 else '—',
                        '; '.join(SA) if SA else '（零实质属性：全部为审计/通用维度/状态/主外键列）',
                        '; '.join(inter) if inter else '（无交集）',
                        '%.3f' % (t1['covIDF'] if t1 else 0),
                        ', '.join(t1['rare']) if (t1 and t1['rare']) else '—',
                        d['why'], ((s0m[d['k']].get('代决标记') or '').strip() or '非代决（S0 已确定）')])
    return p_out, p_s5, n

# ==================== 自证件（可失败断言，禁恒真式） ====================
# MUL-211 FAIL-1（致命）销项：断言体系由「布尔 ok ＋ 自述说明列」改为**可机验的可失败性协议**。
#
# 旧 A20 只读自证件自己写的「注入反例自测」列（`all(a['注入反例自测'] != '—' …)`），完全不触及
# 被检数据。qc 实证：把 A9 的条件换成字面量 True、说明文字原样保留 → 23 条 0 FAIL、exit=0，
# A20 没发现。断言标题里的「且断言体触及被检对象」没有任何代码实现。
#
# 新协议（每条断言三件套，缺一即 A20 转红）：
#   ① 快照 V：被检对象是数据（产物行／S5 清单／S2 画像／目录实体／对象键／**断言集自身**）。
#   ② ev(V) -> (ok, actual)：判据本体，纯函数，只经 V 取值。
#   ③ muts：已注册的数据突变（具名 V -> V'）。A20 逐条施加、用**同一份 ev** 重算，
#      要求 ok 由 True 翻成 False。一条都翻不动 → A20 FAIL 并点名该编号。
#   突变清单本身放进 V（V['specs']），因此「把某条断言的条件改成字面量 True」这个注入
#   可以被 A20 直接表达并检出——这正是 qc 对本单做的那一发。
#   A20 也注册在同一张表里，自指面见 A20 定义处注释（不读说明列、不给自己白名单）。

# ---------------------- 突变语料（从数据面导出，禁凭空捏造） ----------------------
def _foreign_L1(ents, own):
    """找一个真实在册、L1 与该行不同的实体名（A11 注入用）。"""
    for n, d in ents.items():
        if d['L1'] and d['L1'] != own and len(n) >= 2:
            return n
    return None


def _sub_tree_pat():
    return re.compile(r'①本L3子树\s*(?:（.*?）\s*)?(?:(\d+)\s*个在册\s*L4|在册\s*L4\s*(\d+)\s*个)')


def _redecl(text, num):
    """把「①本L3子树（…）在册 L4 N 个」/「①本L3子树 N 个在册 L4」里的 N 换成 num；
    无匹配时把声明整段追加到串首（保证突变一定落到字段面）。"""
    pat = _sub_tree_pat()

    def rep(mm):
        g = mm.group(1) or mm.group(2)
        return mm.group(0).replace(g, str(num), 1)
    if pat.search(text or ''):
        return pat.sub(rep, text)
    return '①本L3子树 %s 个在册 L4；%s' % (num, text or '') if False else ('①本L3子树（注入）在册 L4 %s 个；%s' % (num, text or ''))


def _drop_decl(text):
    """删掉声明句（用于「未声明集合换行」注入）。"""
    return _sub_tree_pat().sub('', text or '')


def _row_set(V, key, idx, field, val):
    L = list(V[key])
    if not L or idx >= len(L):
        return V
    L[idx] = dict(L[idx], **{field: val})
    return dict(V, **{key: L})


def _row_first(V, key, field, val, pred):
    L = list(V[key])
    for i, r in enumerate(L):
        if pred(r):
            L[i] = dict(r, **{field: val})
            return dict(V, **{key: L})
    return V


def _row_drop_last(V, key, n=1):
    return dict(V, **{key: list(V[key])[:-n] if n else list(V[key])})


def _row_dup_first(V, key):
    return dict(V, **{key: list(V[key]) + [dict(V[key][0])]} if V[key] else {key: []})


def _const_true(V):
    return (True, '（条件被替换为字面量 True）')


def build_audit(objs, ents, rows, s2, evm, s0m, s1f, af, out_rows, p_out):
    """返回 (断言列表, 指标字典)。"""
    import collections as C

    p_s5_rows = list(csv.DictReader(open(os.path.join(WS, '产物/S3_转S5终裁清单.csv'), encoding='utf-8-sig')))
    OUT_N, S5_N = len(out_rows), len(p_s5_rows)

    ctx = dict(
        legal_ch={'出流程（EXCLUDE）', 'SP3转S5', 'T4沿用既有L4', 'T4疑似沿用', 'T3关系表挂靠',
                  'T2只建L4', 'T5新建L4候选'},
        legal_conf={'高', '中', '低', '—'},
        banned=['待人工', '暂缓', '挂起', '待访谈', 'TBD', 'TODO'],
        ch2type={'出流程（EXCLUDE）': {'—'}, 'SP3转S5': {'—'},
                 'T2只建L4': {'L4槽位（T2 字典类）'}, 'T5新建L4候选': {'新建L4候选'},
                 'T4沿用既有L4': {'在册L4'}, 'T4疑似沿用': {'在册L4'}, 'T3关系表挂靠': {'在册L4'}},
        exp_dist={'cms': 34, 'etcloud': 9, 'ai_label': 7, 'rpa_db': 4, 'scs_cpp': 4,
                  'shop_ms_se': 4, 'lemai_db': 3, 'retail_pgs': 3, 'ias': 2, 'scs_qms': 1, 'scs_ssp': 1},
        # A22 未声明集合身份（不是数量）：这 5 行是原 SP3「E3 依据不足」行，措辞不同、
        # 子树数走 E2 列由 A21 逐行复算。集合身份校验 = 换一行即红（FAIL-3 销项）。
        und_s5={'27', '29', '30', '32', '33'},
        und_t5=set(),
        per_row_scan={},     # A9 的行级复算缓存（键=(库,表)；ents/evm/s1f 全程不变）
    )
    SPECS = []

    def spec(no, name, ev, expect, muts, note=''):
        SPECS.append(dict(编号=no, 断言=name, expect=expect, ev=ev, muts=muts, 注入说明=note))

    # ---------- A1 ----------
    def ev_a1(V):
        a, b = len(V['out_rows']), len(V['s2_rows'])
        return (a == b == OUT_N), '%d' % a
    spec('A1', '产物行数 = S2表画像行数 = 交付行数（72 全覆盖，逐物理表一行）', ev_a1, str(OUT_N), [
        ('删末行', lambda V: _row_drop_last(V, 'out_rows')),
        ('删首行', lambda V: dict(V, out_rows=list(V['out_rows'])[1:])),
        ('添重复行', lambda V: _row_dup_first(V, 'out_rows'))],
        '口径：行数须同时等于 S2 画像行数与交付基线行数（三向相等，非单向不等式）')

    # ---------- A2 ----------
    def ev_a2(V):
        got = {(x['数据库名'], x['表英文名称']) for x in V['out_rows']}
        want = {(x['数据库名'], x['表英文名称']) for x in V['s2_rows']}
        return got == want, '%d 键，差集 %d' % (len(got), len(got ^ want))
    spec('A2', '产物 (库,表) 成员集 = S2 成员集（无增无漏）', ev_a2, '72 键，差集 0', [
        ('改一行库名', lambda V: _row_set(V, 'out_rows', 0, '数据库名', '__MUT_DB__')),
        ('改一行表名', lambda V: _row_set(V, 'out_rows', 3, '表英文名称', '__MUT_TBL__')),
        ('S2 侧多一行', lambda V: _row_dup_first(V, 's2_rows'))])

    # ---------- A3 ----------
    def ev_a3(V):
        d = C.Counter(x['数据库名'] for x in V['out_rows'])
        return (dict(d) == ctx['exp_dist'] and len(d) == 11), '%d 库 / %s' % (len(d), dict(d))
    spec('A3', '11 库分布逐库相等（cms34/etcloud9/ai_label7/rpa_db4/scs_cpp4/shop_ms_se4/lemai_db3/retail_pgs3/ias2/scs_qms1/scs_ssp1）',
         ev_a3, '11 库 / 逐库相等', [
             ('一行 cms→ias', lambda V: _row_first(V, 'out_rows', '数据库名', 'ias', lambda r: r['数据库名'] == 'cms')),
             ('一行 ias→cms', lambda V: _row_first(V, 'out_rows', '数据库名', 'cms', lambda r: r['数据库名'] == 'ias'))])

    # ---------- A4 ----------
    def ev_a4(V):
        blanks = [(x['序号'], c) for x in V['out_rows'] for c in OUT_COLS
                  if str(x.get(c, '')).strip() == '']
        return len(blanks) == 0, '%d 空格 %s' % (len(blanks), blanks[:5])
    spec('A4', '必填列零空格（%d 列全部覆盖，非抽列）' % len(OUT_COLS), ev_a4,
         '0 / %d 格' % (OUT_N * len(OUT_COLS)), [
             ('末行末列清空', lambda V: _row_set(V, 'out_rows', OUT_N - 1, OUT_COLS[-1], '')),
             ('首行通道清空', lambda V: _row_set(V, 'out_rows', 0, '通道', '')),
             ('中间行证据指针清空', lambda V: _row_set(V, 'out_rows', 10, '证据指针', ''))])

    # ---------- A5 ----------
    def ev_a5(V):
        s = {x['通道'] for x in V['out_rows']}
        return s <= ctx['legal_ch'], '%d 类：%s' % (len(s), dict(C.Counter(x['通道'] for x in V['out_rows'])))
    spec('A5', '通道列取值 ∈ 七类合法枚举（T1/T2/T3/T4a/T4b/T5/SP3）', ev_a5, '⊆ 7 类', [
        ('首行通道写「待人工」', lambda V: _row_set(V, 'out_rows', 0, '通道', '待人工')),
        ('末行通道写未知值', lambda V: _row_set(V, 'out_rows', OUT_N - 1, '通道', '__UNKNOWN__'))])

    # ---------- A6 ----------
    def ev_a6(V):
        bad = [(x['序号'], x['通道'], x['候选类型']) for x in V['out_rows']
               if x['通道'] in ctx['ch2type'] and x['候选类型'] not in ctx['ch2type'][x['通道']]]
        return len(bad) == 0, '%d 处 %s' % (len(bad), bad[:3])
    spec('A6', '通道↔候选类型配套（每通道只允许其定义的候选类型；错配即红）', ev_a6, '0 处错配', [
        ('T5→在册L4', lambda V: _row_first(V, 'out_rows', '候选类型', '在册L4', lambda r: r['通道'] == 'T5新建L4候选')),
        ('T4→新建L4候选', lambda V: _row_first(V, 'out_rows', '候选类型', '新建L4候选', lambda r: r['通道'] == 'T4沿用既有L4')),
        ('EXCLUDE→在册L4', lambda V: _row_first(V, 'out_rows', '候选类型', '在册L4', lambda r: r['通道'] == '出流程（EXCLUDE）')),
        ('T2→新建L4候选', lambda V: _row_first(V, 'out_rows', '候选类型', '新建L4候选', lambda r: r['通道'] == 'T2只建L4')),
        ('SP3→在册L4', lambda V: _row_first(V, 'out_rows', '候选类型', '在册L4', lambda r: r['通道'] == 'SP3转S5')),
        ('T3→新建L4候选', lambda V: _row_first(V, 'out_rows', '候选类型', '新建L4候选', lambda r: r['通道'] == 'T3关系表挂靠'))])

    # ---------- A7 ----------
    def ev_a7(V):
        hitp = [(x['序号'], b) for x in V['out_rows'] for b in ctx['banned']
                if b in (x['证据指针'] + x['通道'] + x['通道裁决理由链'] + x['终审标记'])]
        hit5 = [(x['序号'], b, c) for x in V['s5_rows'] for c in x.keys() for b in ctx['banned']
                if b in str(x.get(c, ''))]
        return (len(hitp) == 0 and len(hit5) == 0), '主产物 %d 处 %s／S5清单 %d 处 %s' % (
            len(hitp), hitp[:2], len(hit5), hit5[:2])
    spec('A7', 'SP3 禁挂起词：主产物＋S5 清单两件均零出现「待人工/暂缓/挂起/待访谈/TBD/TODO」',
         ev_a7, '两件均 0 处', [
             ('主产物末行证据指针写「暂缓」', lambda V: _row_set(V, 'out_rows', OUT_N - 1, '证据指针', '暂缓')),
             ('主产物首行理由写「待人工」', lambda V: _row_set(V, 'out_rows', 0, '通道裁决理由链', '待人工')),
             ('S5清单首行写「暂缓」', lambda V: _row_set(V, 's5_rows', 0, '全部证据留痕', '暂缓')),
             ('S5清单末行转S5原因写「TBD」', lambda V: _row_set(V, 's5_rows', S5_N - 1, '转S5原因', 'TBD')),
             ('S5清单中间行代决标记写「挂起」', lambda V: _row_set(V, 's5_rows', S5_N // 2, '代决标记', '挂起'))])

    # ---------- A8 ----------
    def ev_a8(V):
        bad = [x['序号'] for x in V['out_rows']
               if (x['S2处置类'] in ('T2', 'EXCLUDE')) != (x['是否出流程'] == '否')]
        return len(bad) == 0, '%d 违例 %s' % (len(bad), bad[:5])
    spec('A8', '是否出流程 ⇔ S2处置类∈{T2,EXCLUDE}（跨列一致，R-A21b 同向）', ev_a8, '0 违例', [
        ('翻转一条流程行的出流程', lambda V: _row_first(V, 'out_rows', '是否出流程', '否', lambda r: r['是否出流程'] == '是')),
        ('翻转一类非流程行的出流程', lambda V: _row_first(V, 'out_rows', '是否出流程', '是', lambda r: r['是否出流程'] == '否'))])

    # ---------- A9（行级复算结果缓存：ents/evm/s1f 不变，只有「哪些行算具体候选」随 V 变） ----------
    def _a9_row_zero(k):
        if k in ctx['per_row_scan']:
            return ctx['per_row_scan'][k]
        res = False
        if k in evm:
            a = evm[k]['614锚点(L3)']; p = a.split('/')
            if len(p) == 3 and tuple(p) in objs:
                en2, cn2, _ = attributes_for(k, s1f, af)
                scr2 = scan_report(ents, en2, cn2, p[0], p[1], p[2])
                res = (subtree_l4_registered(ents, p[0], p[1], p[2]) > 0
                       and not level1_has_substantive_evidence(scr2))
        ctx['per_row_scan'][k] = res
        return res

    def ev_a9(V):
        concrete = [x for x in V['out_rows'] if x['候选类型'] in ('在册L4', '新建L4候选')]
        rezero = [x['序号'] for x in concrete
                  if _a9_row_zero((x['数据库名'], x['表英文名称']))]
        ratio = len(rezero) / len(concrete) if concrete else 0.0
        return len(rezero) == 0, '%d 行（比率 %.4f / 具体候选 %d）：%s' % (
            len(rezero), ratio, len(concrete), rezero[:6])
    spec('A9', '反表名自证①级实质口径：①级子树有在册L4却零实质属性证据的具体候选行 = 0（零容忍，非比例容差）',
         ev_a9, '0 行', [
             ('一条 SP3 行改回「新建L4候选」', lambda V: _row_first(
                 V, 'out_rows', '候选类型', '新建L4候选', lambda r: r['通道'] == 'SP3转S5')),
             ('两条 T2 槽位行改「新建L4候选」', lambda V: (
                 lambda W: _row_first(_row_first(W, 'out_rows', '候选类型', '新建L4候选',
                                                 lambda r: r['通道'] == 'T2只建L4'),
                                      'out_rows', '候选类型', '新建L4候选',
                                      lambda r: r['通道'] == 'T2只建L4'))(V))],
         '口径：分母=声明具体候选的行（在册L4＋新建L4候选），T2 槽位不声明对象存在不计入；零证据=子树在册>0 且无实质交集')

    # ---------- A9b ----------
    def ev_a9b(V):
        m = [x for x in V['out_rows'] if x['候选类型'] in ('在册L4', '新建L4候选', 'L4槽位（T2 字典类）')]
        bad = [x['序号'] for x in m if 'E1' not in x['证据类型'] or 'E2' not in x['证据类型']]
        return len(bad) == 0, '%d 缺（受检 %d 行）' % (len(bad), len(m))
    spec('A9b', '每条有候选行证据类型同时含 E1(614锚点)+E2(目录路径)', ev_a9b, '0', [
        ('在册L4 行证据类型置 E2', lambda V: _row_first(V, 'out_rows', '证据类型', 'E2',
                                                       lambda r: r['候选类型'] == '在册L4')),
        ('T2 槽位行证据类型置 E1', lambda V: _row_first(V, 'out_rows', '证据类型', 'E1',
                                                       lambda r: r['候选类型'] == 'L4槽位（T2 字典类）'))])

    # ---------- A10 ----------
    def ev_a10(V):
        n = sum(1 for x in V['out_rows']
                if x['614锚点L3'].count('/') == 2 and tuple(x['614锚点L3'].split('/')) in objs)
        return n == 71, '%d / %d' % (n, len(V['out_rows']))
    spec('A10', 'E1 614锚点在册率 = 71/72（唯一例外 scs_ssp.ssp_dict 已单列 S5）', ev_a10, '71 / 72', [
        ('在册锚点改成外部 L3', lambda V: _row_first(
            V, 'out_rows', '614锚点L3', '零售运营/门店运营/spu商品信息',
            lambda r: tuple(r['614锚点L3'].split('/')) in objs)),
        ('在册锚点截短为两段', lambda V: _row_first(
            V, 'out_rows', '614锚点L3', '/'.join(V['out_rows'][0]['614锚点L3'].split('/')[:2]),
            lambda r: tuple(r['614锚点L3'].split('/')) in objs))])

    # ---------- A11 ----------
    def ev_a11(V):
        bad = []
        for x in V['out_rows']:
            if x['候选类型'] != '在册L4':
                continue
            cand = ents.get(x['L4归属候选'])
            if cand and cand['L1'] != x['本表所属L1']:
                bad.append((x['序号'], x['L4归属候选'], cand['L1']))
        return len(bad) == 0, '%d 处 %s' % (len(bad), bad[:3])

    def _mut_a11(V):
        L = list(V['out_rows'])
        for i, r in enumerate(L):
            if r['候选类型'] != '在册L4':
                continue
            nm = _foreign_L1(ents, r['本表所属L1'])
            if nm:
                L[i] = dict(r, L4归属候选=nm)
                return dict(V, out_rows=L)
        return V
    spec('A11', '禁止跨 L1 域乱挂：在册 L4 候选的所属 L1 = 本表所属 L1', ev_a11, '0',
         [('在册L4 候选换真实他域实体', _mut_a11),
          ('在册L4 候选换成不在册名', lambda V: _row_first(V, 'out_rows', 'L4归属候选', '不存在的实体',
                                                       lambda r: r['候选类型'] == '在册L4'))],
         '注：换不在册名时 A11 本身不报（ents.get 取空），该形态由 A2/A12 与其后复算承重')

    # ---------- A12 ----------
    def ev_a12(V):
        bad = [x['序号'] for x in V['out_rows'] if x['候选类型'] == '在册L4' and
               x['L4归属候选'] not in x['检索留痕'] and '词根同源' not in x['证据指针']
               and '外键' not in x['证据指针']]
        return len(bad) == 0, '%d 处 %s' % (len(bad), bad[:3])
    spec('A12', 'R-A8 检索留痕：在册 L4 候选须在 ①/②级扫描面可溯源', ev_a12, '0', [
        ('在册L4 行检索留痕置空式', lambda V: _row_first(V, 'out_rows', '检索留痕', '①—④ 未执行',
                                                       lambda r: r['候选类型'] == '在册L4')),
        ('在册L4 行检索留痕换成无候选串', lambda V: _row_first(V, 'out_rows', '检索留痕', '①本L3子树 候选 0 个',
                                                          lambda r: r['候选类型'] == '在册L4'))])

    # ---------- A13 ----------
    def ev_a13(V):
        names = [x['L4归属候选'] for x in V['out_rows'] if x['候选类型'] == '新建L4候选']
        bad = [n for n in names if not re.match(r'^[一-龥A-Za-z0-9_]+$', n)]
        return len(bad) == 0, '%d 违例 / %d 名 %s' % (len(bad), len(names), bad[:5])
    spec('A13', 'R-N5 字符集：新建 L4 候选名 ⊆ 中文/英文/数字/下划线（零容忍）', ev_a13,
         '0 违例 / %d 名' % len([x for x in out_rows if x['候选类型'] == '新建L4候选']), [
             ('首条新建名加全角括号', lambda V: _row_first(V, 'out_rows', 'L4归属候选', '（新名）',
                                                       lambda r: r['候选类型'] == '新建L4候选')),
             ('首条新建名加空格', lambda V: _row_first(V, 'out_rows', 'L4归属候选', 'a b',
                                                   lambda r: r['候选类型'] == '新建L4候选'))])

    # ---------- A14 ----------
    def ev_a14(V):
        names = [x['L4归属候选'] for x in V['out_rows'] if x['候选类型'] == '新建L4候选']
        short = [n for n in names if len(n) < 2]
        return len(short) == 0, '%d 个 %s' % (len(short), short[:5])
    spec('A14', '新建 L4 候选名长度 ≥2 字（定名合格门）', ev_a14, '0', [
        ('首条新建名置 1 字', lambda V: _row_first(V, 'out_rows', 'L4归属候选', '甲',
                                                lambda r: r['候选类型'] == '新建L4候选')),
        ('首条新建名置空', lambda V: _row_first(V, 'out_rows', 'L4归属候选', '',
                                             lambda r: r['候选类型'] == '新建L4候选'))])

    # ---------- A15 ----------
    def ev_a15(V):
        prod = [(x['数据库名'], x['表英文名称']) for x in V['out_rows'] if x['通道'] == 'SP3转S5']
        t5k = {(x['数据库名'], x['表英文名称']) for x in V['out_rows'] if x['通道'] == 'T5新建L4候选'}
        fk = [(x['数据库名'], x['表英文名称']) for x in V['s5_rows']]
        only_p = set(prod) - set(fk); only_f = set(fk) - set(prod)
        t5in = t5k & set(fk); dup = len(fk) - len(set(fk))
        ok = len(prod) == len(fk) and not only_p and not only_f and not t5in and dup == 0
        return ok, '产物S5=%d／清单=%d；仅产物=%d、仅清单=%d；T5落入S5=%d；清单重复=%d' % (
            len(prod), len(fk), len(only_p), len(only_f), len(t5in), dup)
    spec('A15', 'T5/S5 互补闭合：产物 SP3 行键集 == S5 清单键集（双向差集 0），且 T5 键无一落入 S5 清单',
         ev_a15, '双向差集 0；T5∩S5清单=0；S5清单无重复键', [
             ('删一条 S5 清单行', lambda V: _row_drop_last(V, 's5_rows')),
             ('S5 清单添一条重复行', lambda V: _row_dup_first(V, 's5_rows')),
             ('产物一条 T5 行改通道为 SP3', lambda V: _row_first(V, 'out_rows', '通道', 'SP3转S5',
                                                             lambda r: r['通道'] == 'T5新建L4候选'))])

    # ---------- A16 ----------
    def _pv(row):
        rec = s0m.get((row['数据库名'], row['表英文名称']))
        if rec is None:
            return None
        v = (rec.get('代决标记') or '').strip()
        return v or '非代决（S0 已确定）'

    def ev_a16(V):
        bad = [x['序号'] for x in V['out_rows'] if _pv(x) is None or x['代决标记'] != _pv(x)]
        return len(bad) == 0, '%d 处 %s' % (len(bad), bad[:3])
    spec('A16', '代决标记逐行承袭 S0 表级 L2 建议（零改写）', ev_a16, '0', [
        ('改一行标记', lambda V: _row_first(V, 'out_rows', '代决标记', '__MUT_PROV__',
                                         lambda r: r['代决标记'] != '__MUT_PROV__')),
        ('清空一行标记', lambda V: _row_first(V, 'out_rows', '代决标记', '', lambda r: r['代决标记'] != '')),
        ('改一行库名使其脱离 S0', lambda V: _row_set(V, 'out_rows', 0, '数据库名', '__MUT_DB__'))])

    # ---------- A17 ----------
    def ev_a17(V):
        c = C.Counter(x['置信度'] for x in V['out_rows'])
        return set(c) <= ctx['legal_conf'], '%s' % dict(c)
    spec('A17', '置信度取值 ∈ {高,中,低,—}', ev_a17, '⊆ %d 值' % len(ctx['legal_conf']), [
        ('首行置信度写「较高」', lambda V: _row_set(V, 'out_rows', 0, '置信度', '较高')),
        ('末行置信度置空', lambda V: _row_set(V, 'out_rows', OUT_N - 1, '置信度', ''))])

    # ---------- A18 ----------
    def ev_a18(V):
        bad = [x['序号'] for x in V['out_rows'] if x['通道'] == 'SP3转S5' and not x['通道裁决理由链'].strip()]
        return len(bad) == 0, '%d 空理由 %s' % (len(bad), bad[:3])
    spec('A18', 'S5 转出行必附原因（禁空理由转出）', ev_a18, '0', [
        ('首条 SP3 行理由清空', lambda V: _row_first(V, 'out_rows', '通道裁决理由链', '',
                                                   lambda r: r['通道'] == 'SP3转S5')),
        ('末条 SP3 行理由清空', lambda V: (lambda W: _row_first(
            dict(W, out_rows=list(reversed(W['out_rows']))), 'out_rows', '通道裁决理由链', '',
            lambda r: r['通道'] == 'SP3转S5'))(V))])

    # ---------- A19 ----------
    def ev_a19(V):
        n5 = len([x for x in V['out_rows'] if x['通道'] == 'SP3转S5'])
        return len(V['s5_rows']) == n5, '%d vs %d' % (n5, len(V['s5_rows']))
    spec('A19', 'S3_转S5终裁清单行数 = 产物中通道=SP3转S5 的行数', ev_a19, str(S5_N), [
        ('删一条 S5 清单行', lambda V: _row_drop_last(V, 's5_rows')),
        ('改一条 SP3 行通道为 T4', lambda V: _row_first(V, 'out_rows', '通道', 'T4沿用既有L4',
                                                     lambda r: r['通道'] == 'SP3转S5'))])

    # ---------- A21 ----------
    def ev_a21(V):
        bad = []
        for x in V['s5_rows']:
            L1 = x['本表所属L1'].strip(); L3 = x['614锚点L3'].strip().split('/')[-1]
            if not L1 or not L3:
                continue
            exp = subtree_l4_registered(ents, L1, '', L3)
            if str(exp) != str(x['E2-①级子树在册L4数']).strip():
                bad.append((x['序号'], x['表英文名称'], x['E2-①级子树在册L4数'], exp))
        return len(bad) == 0, '%d 不符 / %d 行 %s' % (len(bad), len(V['s5_rows']), bad[:3])
    spec('A21', 'E2 子树在册L4数逐行 = 业务目录直方复算值（防结构性假 0）', ev_a21,
         '0 不符 / %d 行' % S5_N, [
             ('薄字段行 E2 改 0', lambda V: _row_set(V, 's5_rows', S5_N - 1, 'E2-①级子树在册L4数', '0')),
             ('中间行 E2 改 999', lambda V: _row_set(V, 's5_rows', S5_N // 2, 'E2-①级子树在册L4数', '999')),
             ('首行 E2 改 0', lambda V: _row_set(V, 's5_rows', 0, 'E2-①级子树在册L4数', '0'))])

    # ---------- A22（含 FAIL-2 白名单承重、FAIL-3 集合身份） ----------
    PAT = _sub_tree_pat()

    def _subtree_scan(V):
        """逐行读声明值并与两种口径复算；返回 (false_zero, und_t5, und_s5, declared, t5z, drift)。"""
        false_zero, und_t5, und_s5, drift = [], [], [], set()
        declared = 0
        for x in V['out_rows']:
            if x['通道'] != 'T5新建L4候选':
                continue
            mt = PAT.search(x.get('证据指针', '') or '')
            if not mt:
                und_t5.append((x['序号'], x['表英文名称'])); continue
            declared += 1
            claimed = int(mt.group(1) or mt.group(2))
            L1, L3 = x['本表所属L1'], x['614锚点L3'].split('/')[-1]
            real, rp = _subtree_dedup(ents, L1, L3), subtree_l4_registered(ents, L1, x['本表所属L2'], L3)
            if claimed != real:                       # 判据面无任何豁免：不等即红（fail-closed）
                false_zero.append(('T5#' + x['序号'], x['表英文名称'], claimed, real, rp))
            if real != rp:
                drift.add((x['表英文名称'], real, rp))
        for x in V['s5_rows']:
            mt = PAT.search(x.get('全部证据留痕', '') or '')
            if not mt:
                und_s5.append((x['序号'], x['表英文名称'])); continue
            declared += 1
            claimed = int(mt.group(1) or mt.group(2))
            L1, L3 = x['本表所属L1'], x['614锚点L3'].split('/')[-1]
            real, rp = _subtree_dedup(ents, L1, L3), subtree_l4_registered(ents, L1, x['本表所属L2'], L3)
            if claimed != real:
                false_zero.append(('S5#' + x['序号'], x['表英文名称'], claimed, real))
            if real != rp:
                drift.add((x['表英文名称'], real, rp))
        t5z = sum(1 for x in V['out_rows'] if x['通道'] == 'T5新建L4候选'
                  and subtree_l4_registered(ents, x['本表所属L1'], x['本表所属L2'],
                                            x['614锚点L3'].split('/')[-1]) == 0)
        return false_zero, und_t5, und_s5, declared, t5z, drift

    def _registry_set(V):
        """登记表 → {(表, 按名去重值, 路径感知真值)}；每条须带成因与登记 commit/单号。"""
        return {(e['table'], e['name_dedup'], e['path_aware']) for e in V['registry']}, \
               [e['table'] for e in V['registry']
                if not (e.get('cause') or '').strip() or not (e.get('registered') or '').strip()]

    def ev_a22(V):
        fz, und_t5, und_s5, declared, t5z, drift = _subtree_scan(V)
        reg, reg_bad = _registry_set(V)
        id_t5, id_s5 = {u[0] for u in und_t5}, {u[0] for u in und_s5}
        ok = (len(fz) == 0 and t5z > 0
              and id_t5 == ctx['und_t5'] and id_s5 == ctx['und_s5']
              and reg == drift and not reg_bad)
        return ok, ('%d 处不符 %s；已判 %d 行；T5 未声明 %d %s／S5 未声明 %d %s；T5 真 0 = %d 行；'
                    '登记表 %d 条 vs 数据差异 %d 条（相等=%s）%s' % (
                        len(fz), fz[:3], declared, len(und_t5), sorted(id_t5),
                        len(und_s5), sorted(id_s5), t5z, len(reg), len(drift), reg == drift,
                        '；缺成因/登记=%s' % reg_bad if reg_bad else ''))
    spec('A22', '子树数声明与目录直方一致（T5 产物＋S5 清单双句式逐行；未声明行校验**集合身份**；登记表须与数据差异集相等）',
         ev_a22, '0 处不符；T5 真 0 行 > 0；T5 未声明 = ∅；S5 未声明 = {27,29,30,32,33}；登记表 == 数据差异集',
         [('S5#1 声明改 999', lambda V: _row_set(V, 's5_rows', 0, '全部证据留痕',
                                              _redecl(V['s5_rows'][0]['全部证据留痕'], 999))),
          ('T5 末条声明改 7', lambda V: (lambda i: _row_set(V, 'out_rows', i, '证据指针',
                                                          _redecl(V['out_rows'][i]['证据指针'], 7)))(
              next(i for i in range(OUT_N - 1, -1, -1)
                   if V['out_rows'][i]['通道'] == 'T5新建L4候选'
                   and PAT.search(V['out_rows'][i]['证据指针'])))),
          ('未声明集合换行（#1 去声明 ＋ #27 补正确 116）', lambda V: _swap_undeclared(V)),
          ('登记表伪造 data_batch_relation 999/2', lambda V: dict(V, registry=list(V['registry']) + [dict(
              table='data_batch_relation', name_dedup=999, path_aware=2, cause='伪造', registered='伪造')])),
          ('S5#1 改 999 并在登记表同时伪造', lambda V: dict(
              _row_set(V, 's5_rows', 0, '全部证据留痕', _redecl(V['s5_rows'][0]['全部证据留痕'], 999)),
              registry=list(V['registry']) + [dict(table='data_batch_relation', name_dedup=999,
                                                   path_aware=2, cause='伪造', registered='伪造')])),
          ('登记表删掉唯一真条目', lambda V: dict(V, registry=[])),
          ('T5 首条声明行删掉声明句', lambda V: (lambda i: _row_set(
              V, 'out_rows', i, '证据指针', _drop_decl(V['out_rows'][i]['证据指针'])))(
              next(i for i, x in enumerate(V['out_rows'])
                   if x['通道'] == 'T5新建L4候选' and PAT.search(x['证据指针'])))),
          ('S5 首条声明行删掉声明句', lambda V: _row_set(
              V, 's5_rows', 0, '全部证据留痕', _drop_decl(V['s5_rows'][0]['全部证据留痕'])))],
         'FAIL-2/3 销项：白名单不再是豁免（判据面 fail-closed），改为「真值登记表」并由本断言反向校验**集合身份**；undeclared 亦校验集合身份而非数量')

    def _swap_undeclared(V):
        """FAIL-3 注入：S5#1 去声明（数量 +1）＋ S5#27 补**正确**声明 116（数量 −1）→ 数量仍 5。"""
        L = list(V['s5_rows'])
        for i, r in enumerate(L):
            if r['序号'] == '1':
                L[i] = dict(r, 全部证据留痕=_drop_decl(r['全部证据留痕']))
            elif r['序号'] == '27':
                L[i] = dict(r, 全部证据留痕='①本L3子树（信息科技/数据管理/组织架构）在册 L4 116 个；'
                                          + r['全部证据留痕'])
        return dict(V, s5_rows=L)

    # ---------- A20 元断言（跑在 harness 上；不自证、不自豁免） ----------
    # 自指面（MUL-213 第5轮·qc D1 销项，第4轮写法被实证证伪）：
    #   第4轮注释与自证件曾写「_mut_const('A20') 把本行 ev 换成恒真 → 本行 FAIL」。**实测不成立**：
    #   ev_a20 的值取自 _audit_all（遍历**他人** spec），自身 ev 换成常量后求值仍是 True，与基准同值，
    #   无从翻转；真正让 A20 转红的是 A9 那两发。把他人翻红记成「自指已验」，正是本单要消灭的自述失真。
    #   故本轮改为**固定坏样本自测**：判据体拆成纯函数 _a20_bad ＋ 4 个已知坏样本，
    #   每个样本必须被判 False；任一内部支路被删／被放宽，对应样本即「未被拦下」→ A20 转红。
    def _a20_bad(audit, expect, mutless):
        """A20 判据本体（纯函数）。audit=[(编号,base_ok,flips,err)]；expect=应被覆盖的编号集；
        mutless=未注册任何突变的断言编号。返回漏洞清单（空 = 无漏洞）。"""
        bad = []
        for no, base_ok, flips, err in audit:
            if base_ok is None:
                bad.append('%s(%s)' % (no, err))
            elif not base_ok:
                bad.append('%s(基准已 FAIL)' % no)
            elif not flips:
                bad.append('%s(无突变可翻红)' % no)
        covered = {no for no, _, _, _ in audit}
        if covered != set(expect):
            bad.append('覆盖集不符(缺 %s／多 %s)' % (sorted(set(expect) - covered),
                                                sorted(covered - set(expect))))
        if mutless:
            bad.append('无已注册突变：' + '/'.join(sorted(mutless)))
        return bad

    # 固定坏样本：每个只触发 **_a20_bad 的一条支路**，据此把各支路钉成承重面。
    # ① 断言恒真且无翻转      → 只由 `elif not flips` 拦下
    # ② 断言未注册任何突变    → 只由 `if mutless` 拦下（fixture 让该分支不再是死分支）
    # ③ 实测覆盖集缺一条      → 只由 `covered != expect` 拦下
    SELFTEST = [
        dict(name='①断言恒真且无翻转', audit=[('X1', True, [], None)], expect=['X1'], mutless=[]),
        dict(name='②断言未注册任何突变', audit=[('X2', True, ['m'], None)], expect=['X2'], mutless=['X2']),
        dict(name='③实测覆盖集缺一条', audit=[('X3', True, ['m'], None)], expect=['X3', 'X4'], mutless=[]),
    ]
    REQ_SELFTEST = tuple(s['name'] for s in SELFTEST)

    def _selftest4(V):
        """④ 登记表伪造条目：A22 必须判红。第6轮（qc v3-B）：伪造条目改由 V['forge'] 提供，
        于是「把伪造条目换成无害条目」可以作为 A20 的**已注册突变**施加——第5轮此样本没有对应突变，
        `_selftest4` 恒真时无人能发现。"""
        try:
            ok, _ = ev_a22(dict(V, registry=list(V['registry']) + [V['forge']]))
        except Exception:
            return False          # 求值崩溃不许算「已拦下」
        return not ok

    def _selftest(V):
        """固定坏样本自测：返回未被拦下的样本。空 = 4/4 全部按预期判 False。"""
        bad = []
        names = [s['name'] for s in V['selftest']]
        for r in REQ_SELFTEST:
            if r not in names:
                bad.append('自测样本缺失：' + r)
        for smp in V['selftest']:
            if not _a20_bad(smp['audit'], smp['expect'], smp['mutless']):
                bad.append('自测样本未被拦下：' + smp['name'])
        s4 = V.get('selftest4') or _selftest4
        # ④ 正负对照（第6轮·qc v3-C）：既要「坏输入判红」，也要「好输入判绿」。
        #   只测前者时，把 _selftest4 写成 `return True` 就能骗过全部检查（第5轮正是如此）。
        if not s4(V):
            bad.append('自测样本未被拦下：④登记表伪造条目')
        # 阳性对照：伪造条目换成本就在登记表里的条目（集合不变 → A22 应通过 → s4 应回 True）。
        # 该对照为真才说明 s4 有判别力；恒 True / 恒 False 都会在这里被抓。
        try:
            # 让「伪造条目」恰好等于一条**本就该在登记表里**的条目，并把 registry 同步成数据差异集
            # ＋该条目 —— 此时 A22 应通过（env 自洽），s4 应回 True。
            # 阳性对照的判据：A22 此时**通过**，故 s4 必须回 False（s4 = 「A22 被判红」）。
            # 恒 True   → s4(好样本)=True → 被抓
            # 恒 False  → 上面那条「坏样本必须被拦下」被抓
            # 只有真有判别力的 s4 才能同时满足两条。
            legit = dict(V['registry'][0]) if V.get('registry') else None
            pos_ok = False
            if legit is not None:
                pos_v = dict(V, forge=legit)
                ok_pos, _ = ev_a22(pos_v)
                pos_ok = bool(ok_pos) and (not bool(s4(pos_v)))
        except Exception:
            pos_ok = False
        if not pos_ok:
            bad.append('自测④无判别力（恒真/恒假，阳性对照未通过）')
        return bad

    def _flip_check(no, V):
        """对 V['specs'] 里编号为 no 的断言：基准 ok 及其已注册突变下的翻转。
        返回 (base_ok, flips, base_err, detail)；找不到该断言返回 (None,...)。"""
        sp = next((s for s in V['specs'] if s['编号'] == no), None)
        if sp is None:
            return None, [], 'SPEC-MISSING', []
        try:
            base_ok, _ = sp['ev'](V)
        except Exception as e:
            return None, [], 'EV-ERROR:' + str(e)[:60], []
        flips, detail = [], []
        for label, mut in sp['muts']:
            try:
                W = mut(V)
            except Exception as e:
                detail.append((label, 'MUT-ERROR:' + str(e)[:40])); continue
            sp2 = next((s for s in W.get('specs', []) if s['编号'] == no), sp)
            try:
                ok2, _ = sp2['ev'](W)
            except Exception as e:
                detail.append((label, 'EV-ERROR:' + str(e)[:40])); continue
            good = (base_ok and not ok2)
            detail.append((label, 'FLIP' if good else 'no-flip'))
            if good:
                flips.append(label)
        return base_ok, flips, None, detail

    def _audit_all(V):
        """逐条断言的翻转实测表。这是 A20 的**唯一输入**（不是 A20 自述的结论）。"""
        out = []
        for sp in V['specs']:
            if sp['编号'] == 'A20':
                continue
            base_ok, flips, err, _ = _flip_check(sp['编号'], V)
            out.append((sp['编号'], base_ok, flips, err))
        return out

    def ev_a20(V):
        """A20 判据 = 真实数据的逐条翻转实测表（外部见证）＋ 固定坏样本自测（4/4 必须判 False）。
        它不读任何断言的说明文字，也不给自己白名单分支。"""
        audit = _audit_all(V)
        expect = [sp['编号'] for sp in V['specs'] if sp['编号'] != 'A20']
        mutless = [sp['编号'] for sp in V['specs'] if sp['编号'] != 'A20' and not sp['muts']]
        bad = _a20_bad(audit, expect, mutless) + _selftest(V)
        return (not bad), ('依据为逐条翻转实测表（%d 条）＋固定坏样本自测 4 类；漏洞 %d 条%s' % (
            len(audit), len(bad), '：' + '、'.join(bad) if bad else ''))

    def _mut_const(no):
        """把编号为 no 的断言的 ev 换成字面量 True，说明文字原样保留 —— 即 qc 对 A9 做的那一发。"""
        def f(V):
            specs = []
            for s in V['specs']:
                if s['编号'] == no:
                    specs.append(dict(s, ev=_const_true))
                else:
                    specs.append(s)
            return dict(V, specs=specs)
        return f

    def _mut_forge_harmless(V):
        """把自测④的伪造条目换成「与数据差异集一致的无害条目」→ ④ 应当失守 → A20 必须转红。
        若某人把 _selftest4 写成恒返回 True，此突变就抓不住 → 下一发 _mut_selftest4_const 专抓它。"""
        # 「无害」的定义：伪造条目与登记表里那条**重复**（集合语义下不改变 reg）→ A22 仍通过
        # → s4 回 False（④ 未被拦下）→ A20 必须转红。
        legit = V['registry'][0] if V.get('registry') else dict(table='__X__', name_dedup=1, path_aware=1)
        return dict(V, forge=dict(legit, cause='无害', registered='无害'))

    def _mut_selftest4_const(V):
        """把 _selftest4 整个换成恒真（第5轮此削弱是绿的）→ A20 必须转红。"""
        return dict(V, selftest4=lambda _V: True)

    def _mut_selftest4_dead(V):
        """把 _selftest4 整个换成恒假（「什么都报错」的另一种伪安全）→ A20 必须转红。"""
        return dict(V, selftest4=lambda _V: False)

    def _mut_selftest_green(V):
        """把自测样本①改成「可拦下」形态（假绿）：样本不再被判 False → A20 必须转红。"""
        smp = list(V['selftest'])
        smp[0] = dict(smp[0], audit=[('X1', True, ['m'], None)])
        return dict(V, selftest=smp)

    def _mut_selftest_widen(V):
        """把自测样本③的期望覆盖集放宽到与实际一致（假绿）→ A20 必须转红。"""
        smp = list(V['selftest'])
        smp[2] = dict(smp[2], expect=['X3'])
        return dict(V, selftest=smp)

    def _mut_selftest_drop(V):
        """从样本集里摘掉样本②（少了一类自测）→ A20 必须转红。"""
        return dict(V, selftest=[s for s in V['selftest']
                                 if s['name'] != '②断言未注册任何突变'])

    spec('A20', '元断言自证（R-U4·可机验）：真实数据的逐条翻转实测表无漏洞 ＋ 固定坏样本自测 4/4 全部判 False；说明文字不计',
         ev_a20, '翻转实测表 22 条无漏洞；坏样本 ①恒真无翻转／②无已注册突变／③覆盖缺条／④登记表伪造 全部被拦下',
         [('A9 条件替换为字面量 True（保留说明）', _mut_const('A9')),
          ('摘掉 A9 的全部已注册突变', lambda V: dict(V, specs=[
              dict(s, muts=[]) if s['编号'] == 'A9' else s for s in V['specs']])),
          ('坏样本①改为可拦下形态（假绿）', _mut_selftest_green),
          ('坏样本③期望覆盖集放宽（假绿）', _mut_selftest_widen),
          ('坏样本②从样本集摘除', _mut_selftest_drop),
          ('坏样本④伪造条目换无害条目（假绿）', _mut_forge_harmless),
          ('_selftest4 整体恒真', _mut_selftest4_const),
          ('_selftest4 整体恒假（伪安全）', _mut_selftest4_dead)],
         '自指面＝固定坏样本自测（4 类各钉一条支路），不再使用「对自身 spec 施加数据突变」这一不可翻转的写法')

    # ---------------- 组装快照并求值 ----------------
    V0 = dict(out_rows=list(out_rows), s5_rows=p_s5_rows, s2_rows=list(s2),
              registry=list(_SUBTREE_KNOWN_DRIFT), specs=SPECS, selftest=list(SELFTEST),
              forge=dict(table='__SELFTEST_FORGED__', name_dedup=999, path_aware=2,
                         cause='自测样本', registered='自测样本'),
              selftest4=_selftest4)
    A = []
    # 「注入反例自测」列的实测依据统一来自本 harness（外部见证），A20 的结论也由此推导。
    # A20 同理：对它**自身**做一次翻转检查（核心看 mut「自身条件替换为字面量 True」）
    a20_self = _flip_check('A20', V0)      # 本行 ev 被换成常量时无人可翻 → 该检查即检出「A20 自身被削弱」
    a20_fx = _selftest(V0)                 # 固定坏样本自测的外部见证（独立于 ev_a20 的返回值）
    for sp in SPECS:
        try:
            ok, actual = sp['ev'](V0)
        except Exception as e:
            ok, actual = False, 'EV-ERROR:' + str(e)[:120]
        if sp['编号'] == 'A20' and ok:
            # A20 的结论 = ①本行 ev 在已注册突变下确有翻转（否则本行自己就是恒真项）
            #             ②固定坏样本自测 4/4 被拦下（外部见证，不经 ev_a20 返回）
            why = []
            if not a20_self[1]:
                why.append('本行 ev 在已注册突变下无翻转（本行自身即恒真项）')
            if a20_fx:
                why.append('固定坏样本未被拦下：' + '；'.join(a20_fx[:3]))
            if why:
                ok = False
                actual = '自指面未通过 → FAIL：' + '｜'.join(why)
        A.append(dict(编号=sp['编号'], 断言=sp['断言'], 期望=sp['expect'], 实测=actual,
                      结论='PASS' if ok else 'FAIL', 注入反例自测='—'))

    # 「注入反例自测」列 = A20 同一 harness 的**实测**结果（不是手写说明）
    for sp in SPECS:
        row = next(a for a in A if a['编号'] == sp['编号'])
        if sp['编号'] == 'A20':
            row['注入反例自测'] = ('实测：%d 条断言逐条施加已注册突变、由 harness 现算翻转；'
                               '自指面=固定坏样本自测 %d/%d 被拦下（①恒真无翻转／②无已注册突变／'
                               '③覆盖缺条／④登记表伪造）%s' % (
                                   len(SPECS) - 1, 4 - len(a20_fx), 4,
                                   '；本行 ev 的翻转 %d/%d 发：%s' % (
                                       len(a20_self[1]), len(a20_self[3]) if a20_self[3] else 0,
                                       '；'.join(a20_self[1])) if a20_self[1] else
                                   '；**本行 ev 无翻转 → A20 自指面失守**'))
            continue
        base_ok, flips, err, detail = _flip_check(sp['编号'], V0)
        if err:
            row['注入反例自测'] = 'EV-ERROR：' + err
            continue
        tag = '实测转红：' + ('；'.join(flips[:4]) if flips else '**无突变可翻红**')
        if len(flips) > 4:
            tag += '…（共 %d 处已验翻转）' % len(flips)
        if sp['注入说明']:
            tag += '｜' + sp['注入说明']
        row['注入反例自测'] = tag

    fail = [a for a in A if a['结论'] == 'FAIL']
    M = dict(dist=C.Counter(x['数据库名'] for x in out_rows),
             chans=C.Counter(x['通道'] for x in out_rows),
             confs=C.Counter(x['置信度'] for x in out_rows),
             n5=len([x for x in out_rows if x['通道'] == 'SP3转S5']),
             rezero=0,
             matched=len([x for x in out_rows if x['候选类型'] in ('在册L4', '新建L4候选', 'L4槽位（T2 字典类）')]),
             l4names=[x['L4归属候选'] for x in out_rows if x['候选类型'] == '新建L4候选'],
             n614=sum(1 for x in out_rows if x['614锚点L3'].count('/') == 2
                      and tuple(x['614锚点L3'].split('/')) in objs))
    return A, M


def _norm_actual(v):
    """归一「实测」列再做漂移比对：Counter 字面量（如置信度分布）序列化后键序不稳定，
    直接字符串比较会把同值判成漂移。这里把 {…} 里的键值对排序后重组，其余原样。"""
    s = str(v or '').strip()
    if s.startswith('{') and s.endswith('}'):
        pairs = re.findall(r"'([^']*)':\s*(\d+)", s)
        nums = re.findall(r'-?\d+\.?\d*', s)
        if pairs:
            return '{' + ', '.join(sorted('%s=%s' % (k, n) for k, n in pairs)) + '}'
        return '{' + ', '.join(sorted(nums)) + '}'
    return s


if __name__ == '__main__':
    verify_only = '--verify-only' in sys.argv
    objs, ents, rows, s2, evm, s0m, s1f, af = build()
    p_out = os.path.join(WS, '产物/S3_L4归属候选.csv')
    p_s5  = os.path.join(WS, '产物/S3_转S5终裁清单.csv')
    p_a = os.path.join(WS, '审计/S3_自证件_快速版.csv')
    if verify_only:
        # 只校验**磁盘上已交付的产物**，不重新生成——这是唯一能发现"交付件被改坏"的模式。
        # M3 修复：本模式**全程不写盘**。旧版虽不重生成产物，却在校验末尾无条件覆写自证件
        # （且失败时会用 FAIL 版覆盖已交付的 PASS 件），QC 复跑一次就改写交付件、断掉取证链。
        # 现在自证件只读：校验结果打印到 stdout，交付件与自证件均保持原字节。
        out_rows = list(csv.DictReader(open(p_out, encoding='utf-8-sig')))
        n5 = len([x for x in out_rows if x.get('通道') == 'SP3转S5'])
        print('校验模式（只读·不写任何文件）：直接读产物 %s（行数 %d）' % (p_out, len(out_rows)))
    else:
        p_out, p_s5, n5 = write_outputs(objs, ents, rows, s2, evm, s0m, s1f, af)
        out_rows = list(csv.DictReader(open(p_out, encoding='utf-8-sig')))
    A, M = build_audit(objs, ents, rows, s2, evm, s0m, s1f, af, out_rows, p_out)
    fails = [a for a in A if a['结论'] == 'FAIL']
    # ==================== 取证链校验（第7轮·qc v4 G1/G2/G3 销项） ====================
    CERT_COLS_REQUIRED = ('实测', '注入反例自测')
    # 取证链自测的**固定样本集**（G1）：与 A20 的 REQ_SELFTEST 同构——
    # 自测只遍历自己列出的样本时，「删掉一条样本」是零成本的；把应有样本集钉成常量，
    # 实际样本名集与它不等即失守（删样本 / 改名 / 增样本都会红）。
    CERT_CASES_REQ = ('①篡改实测列', '②删末行', '③添多行', '④改注入反例自测列',
                      '⑤结论翻转', '⑥等长错位', '⑦融合链路', '⑧阳性对照')
    # 负向样本（阳性对照单列，不参与 observed 列表）
    CERT_CASES_OBSERVED = CERT_CASES_REQ[:-1]
    CERT_ST_PREFIX = '取证链自测失守：'
    # 令牌（G2）：由 _cert_selftest 产出、由 _cert_audit 校验。
    # 「自测环节被摘除」不需要任何额外的升格语句——审计侧拿不到令牌就当场报，
    # 而审计侧本身无论如何都要保留（否则连交付件都不比对了）。
    CERT_TOKEN = object()
    # 样本调用用的「形状合法」令牌（只用于让被测断言进入正常分支，不参与令牌语义校验）。
    _SAMPLE_TOK = (CERT_TOKEN, tuple((n, True) for n in CERT_CASES_OBSERVED), True)

    def _cert_audit(A_, disk_, token=None, required=CERT_COLS_REQUIRED):
        """返回 findings 列表（空 = 交付件与现算一致）。只读两边的行，不改任何东西。"""
        out = []
        # 令牌 = (哨兵, 逐样本实测结果元组, 阳性对照结果)。它只能由**真的跑过那一圈样本**产出；
        # 掏空自测后想通过，必须把这份逐样本结果表完整手写出来——那是重写自测，不是删一行。
        tok_ok = (isinstance(token, tuple) and len(token) == 3 and token[0] is CERT_TOKEN
                  and isinstance(token[1], tuple) and isinstance(token[2], bool)
                  and tuple(n for n, _ in token[1]) == CERT_CASES_OBSERVED)
        if not tok_ok:
            out.append('审计未取得有效自测令牌：自测环节被摘除、被掏空或样本集不符（须显式伪造整份逐样本结果表才能绕过）')
        if len(disk_) != len(A_):
            out.append('自证件行数不符：磁盘 %d 行 / 现算 %d 行（禁 zip 截断）' % (len(disk_), len(A_)))
        compared = set()                       # 运行时真正比过的列（锁具自证用）
        for i, a in enumerate(A_):
            if i >= len(disk_):
                out.append('自证件缺行：%s（磁盘无此行）' % a['编号'])
                continue
            b = disk_[i]
            if a['编号'] != b.get('编号'):
                out.append('自证件行序/编号错位：现算 %s / 磁盘 %s' % (a['编号'], b.get('编号')))
                continue
            if a['结论'] != b.get('结论'):
                out.append('自证件漂移 %s·结论：磁盘 %r → 现算 %r' % (a['编号'], b.get('结论'), a['结论']))
            for col in required:
                compared.add(col)
                if _norm_actual(a[col]) != _norm_actual(b.get(col, '')):
                    out.append('自证件漂移 %s·%s：磁盘 %r → 现算 %r' % (
                        a['编号'], col, b.get(col, ''), a[col]))
        if compared != set(CERT_COLS_REQUIRED) or set(required) != set(CERT_COLS_REQUIRED):
            out.append('列面自检失败：运行时实际比对列 %s ／ 本次要求 %s ≠ 期望 %s（禁静默降级）' % (
                sorted(compared), sorted(required), sorted(CERT_COLS_REQUIRED)))
        return out

    def _st_always_fail():
        """⑦用的桩：恒返回一条自测 findings。合并链路被摘掉时，⑦ 看不到任何 ST_PREFIX 行。"""
        return ['桩'], (CERT_TOKEN, (), True)

    def _cert_findings(A_, disk_, st_fn=None):
        """取证链的唯一返回链路（G2）：自测与审计在**同一个表达式**里合并，
        且自测产出审计所需的令牌。删掉取得自测那一行 → 拿不到令牌 → 审计侧当场报「自测环节被摘除」。"""
        st, tok = (st_fn or _cert_selftest)()
        audit = _cert_audit(A_, disk_, tok)
        return audit + [CERT_ST_PREFIX + m for m in st]

    def _cert_selftest():
        """取证链校验器的自测。返回 (findings, token)；findings 为空才发令牌。"""
        base = [dict(编号='Z1', 结论='PASS', 实测='v1', 注入反例自测='i1'),
                dict(编号='Z2', 结论='PASS', 实测='v2', 注入反例自测='i2')]
        good = [dict(r) for r in base]
        # ⑥等长错位（G3）：长度不变、前 N 行不按序 —— 只由「行序/编号错位」支路拦下，
        # 与「行数不符」支路分离；③添多行只覆盖长度不等那一面。
        swapped = [dict(base[1]), dict(base[0])]
        # 极性写在样本元组里（不靠位置）：删掉中间某条时，其余样本极性不会整体错位。
        cases = [
            ('①篡改实测列', False, lambda: _cert_audit(base, [dict(base[0], 实测='X'), dict(base[1])], _SAMPLE_TOK)),
            ('②删末行', False, lambda: _cert_audit(base, [dict(base[0])], _SAMPLE_TOK)),
            ('③添多行', False, lambda: _cert_audit(base, [dict(r) for r in base] + [dict(base[0])], _SAMPLE_TOK)),
            ('④改注入反例自测列', False, lambda: _cert_audit(base, [dict(base[0], 注入反例自测='X'), dict(base[1])], _SAMPLE_TOK)),
            ('⑤结论翻转', False, lambda: _cert_audit(base, [dict(base[0], 结论='FAIL'), dict(base[1])], _SAMPLE_TOK)),
            ('⑥等长错位', False, lambda: _cert_audit(base, swapped, _SAMPLE_TOK)),
            ('⑦融合链路', False, lambda: [m for m in _cert_findings(base, good, st_fn=_st_always_fail)
                                        if m.startswith(CERT_ST_PREFIX)]),
            ('⑧阳性对照', True, lambda: _cert_audit(base, good, _SAMPLE_TOK)),
        ]
        bad = []
        names = [n for n, _, _ in cases]
        if tuple(names) != CERT_CASES_REQ:
            bad.append('样本集与固定清单不符：期望 %s ／ 实有 %s' % (list(CERT_CASES_REQ), names))
        observed, pos_ok = [], True       # 逐样本实测结果（令牌本体）
        for name, is_pos, run_ in cases:
            try:
                found = run_()
            except Exception as e:
                bad.append('%s 求值崩溃：%s' % (name, str(e)[:60])); continue
            if is_pos:
                pos_ok = not found
                if found:
                    bad.append('%s 被误判 → %s' % (name, found[:2]))
            else:
                observed.append((name, bool(found)))
                if not found:
                    bad.append('%s 未被拦下' % name)
        return bad, ((CERT_TOKEN, tuple(observed), pos_ok) if not bad else None)

    # G2（qc v4）：cert_fatal **没有独立初始化**，只在两个分支里各自定义一次。
    # 于是「删掉获取 findings 的那一行」不再是静默降级——后面的 print/exit 会直接 NameError → 非零退出。
    if verify_only:
        # 只读模式：与磁盘上已交付的自证件逐行比对，**不覆写**（M3 纪律不变）。
        try:
            disk = list(csv.DictReader(open(p_a, encoding='utf-8-sig')))
            _missing = []
        except FileNotFoundError:
            disk = []
            _missing = ['自证件缺失：%s' % p_a]
        cert_fatal = _missing + _cert_findings(A, disk)   # 定义即获取：删本行 → len(cert_fatal) NameError
        compared_note = '＋'.join(CERT_COLS_REQUIRED)
        print('自证件（只读比对，未写盘）:', p_a,
              '磁盘 %d 行 / 现算 %d 行，发现 %d 处；校验器自测 %s（比对列：%s）' % (
                  len(disk), len(A), len(cert_fatal),
                  'PASS' if not _cert_selftest()[0] else 'FAIL', compared_note))
        for m in cert_fatal:
            print('  FAIL 取证链', m)
    else:
        cert_fatal = []
        with open(p_a, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '实测', '结论', '注入反例自测'])
            w.writeheader(); w.writerows(A)
        print('自证件（已写盘）:', p_a)
    print('产物:', p_out)
    print('S5清单行数:', n5)
    print('断言 %d 条，FAIL %d 条；取证链断裂 %d 处' % (len(A), len(fails), len(cert_fatal)))
    for a in fails: print('  FAIL', a['编号'], a['断言'], '期望', a['期望'], '实测', a['实测'])
    print('指标:', {k: (dict(v) if isinstance(v, C.Counter) else v) for k, v in M.items() if k != 'l4names'})
    sys.exit(1 if (fails or cert_fatal) else 0)
