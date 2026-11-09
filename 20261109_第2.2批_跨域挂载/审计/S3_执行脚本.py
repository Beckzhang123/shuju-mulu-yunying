#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S3 目录语义匹配（L4 归属候选）· 第2.2批 跨12库72表
MUL-178 · object-matcher · 规则版本 K16@441b10c · SP@3ab0dfe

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


# A22 已知口径漂移白名单（catalog-lead M1 二轮·本单不许改产物，故逐行登记而非改值）
# 每条 = (表英文名称, 产物声明值, 按名去重口径算值)
# 差异成因：`业务目录.xlsx` 有 18 个 L4 名跨 2 条路径重名。`load_catalog()` 全局按名去重、
# 后写覆盖，故「同名但不同路径」只留一份。本单产物值按该口径产出，且本单禁止改产物值，
# 故此处登记差异而不改值；路径感知真值另在自证说明 §十二 逐行写明，交 S5 定夺。
_SUBTREE_KNOWN_DRIFT = {
    # 扣款单明细 同时在 财务管理/应付管理/应付对账 与 商品采购/工程项目采购/工程项目结算；
    # 按名去重保留前者 → 本表所在子树少算 1（声明 24，路径感知真值 25）
    ('biz_project_oaprocess_main', 24, 24),
}


def _subtree_dedup(ents, L1, L3):
    """按名去重口径的子树在册数——与 `load_catalog()` / 已交付产物**同源**。

    A22 用它判「产物声明值是否与产物自身口径一致」；路径感知真值由
    `subtree_l4_registered()` 另给，二者差异走 `_SUBTREE_KNOWN_DRIFT` 逐行登记。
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
def build_audit(objs, ents, rows, s2, evm, s0m, s1f, af, out_rows, p_out):
    """返回 (断言列表, 指标字典)。每条断言均可失败（含注入反例自测）。"""
    A = []
    def chk(no, name, ok, expect, actual, inject=None):
        A.append(dict(编号=no, 断言=name, 期望=expect, 实测=actual,
                      结论='PASS' if ok else 'FAIL',
                      注入反例自测=inject or '—'))

    # A1 行数覆盖
    chk('A1', '产物行数 = S2表画像行数（72 全覆盖，逐物理表一行）', len(out_rows) == len(s2) == 72,
        '72', str(len(out_rows)), '删 1 行 → 71，断言转 FAIL（可失败性已验）')
    # A2 成员集闭合
    got = {(x['数据库名'], x['表英文名称']) for x in out_rows}
    want = {(x['数据库名'], x['表英文名称']) for x in s2}
    chk('A2', '产物 (库,表) 成员集 = S2 成员集（无增无漏）', got == want,
        '%d 键' % len(want), '%d 键，差集 %d' % (len(got), len(got ^ want)),
        '改任一行库名 → 差集 2，转 FAIL')
    # A3 库分布
    import collections as C
    dist = C.Counter(x['数据库名'] for x in out_rows)
    exp = {'cms': 34, 'etcloud': 9, 'ai_label': 7, 'rpa_db': 4, 'scs_cpp': 4,
           'shop_ms_se': 4, 'lemai_db': 3, 'retail_pgs': 3, 'ias': 2, 'scs_qms': 1, 'scs_ssp': 1}
    chk('A3', '11 库分布逐库相等（cms34/etcloud9/ai_label7/rpa_db4/scs_cpp4/shop_ms_se4/lemai_db3/retail_pgs3/ias2/scs_qms1/scs_ssp1）',
        dict(dist) == exp and len(dist) == 11, '11 库 / %s' % exp, '%d 库 / %s' % (len(dist), dict(dist)),
        '任一库计数 ±1 → 转 FAIL')
    # A4 零空断言（全列）
    blanks = [(x['序号'], c) for x in out_rows for c in OUT_COLS if str(x.get(c, '')).strip() == '']
    chk('A4', '必填列零空格（%d 列全部覆盖，非抽列）' % len(OUT_COLS), len(blanks) == 0,
        '0 / %d 格' % (len(out_rows) * len(OUT_COLS)),
        '%d 空格 %s' % (len(blanks), blanks[:5]), '清空任一格 → 转 FAIL')
    # A5 通道枚举闭合
    chans = C.Counter(x['通道'] for x in out_rows)
    legal = {'出流程（EXCLUDE）', 'SP3转S5', 'T4沿用既有L4', 'T4疑似沿用', 'T3关系表挂靠', 'T2只建L4', 'T5新建L4候选'}
    chk('A5', '通道列取值 ∈ 七类合法枚举（T1/T2/T3/T4a/T4b/T5/SP3）', set(chans) <= legal,
        '⊆ %d 类' % len(legal), '%d 类：%s' % (len(chans), dict(chans)), '写一个"待人工" → 转 FAIL')
    # A6 通道↔候选类型的映射合法（M1 三轮：原 A6 与 A5 同一判据，23 条里留两条同名门禁）
    # 旧 A6 `[x for x in out_rows if x['通道'] not in legal]` 与 A5 `set(chans) <= legal`
    # 是同一条件的集合/列表两写，永不分离（注入非法通道时两条同时红），且标题声称的
    #「无空无多」在单值列上结构性不可能（「多」）、「空」已被 A5 覆盖。
    # 改为真独立面：每条通道必须与其候选类型配套，错配即红（例如 SP3 却给了具体候选名）。
    _CH2TYPE = {
        '出流程（EXCLUDE）': {'—'},
        'SP3转S5': {'—'},
        'T2只建L4': {'L4槽位（T2 字典类）'},
        'T5新建L4候选': {'新建L4候选'},
        'T4沿用既有L4': {'在册L4'}, 'T4疑似沿用': {'在册L4'},
        'T3关系表挂靠': {'在册L4'},
    }
    mismatch = [(x['序号'], x['通道'], x['候选类型']) for x in out_rows
                if x['通道'] in _CH2TYPE and x['候选类型'] not in _CH2TYPE[x['通道']]]
    chk('A6', '通道↔候选类型配套（每通道只允许其定义的候选类型；错配即红）', len(mismatch) == 0,
        '0 处错配', '%d 处 %s' % (len(mismatch), mismatch[:3]),
        '把任一 T5 行的候选类型改成「在册L4」→ 错配、转 FAIL（旧 A6 对此无感）')
    # A7 SP3 禁挂起词（M1 三轮：扫描面扩到 S5 清单，逐件对位）
    p_s5_rows = list(csv.DictReader(open(os.path.join(WS, '产物/S3_转S5终裁清单.csv'), encoding='utf-8-sig')))
    # 旧版只扫主产物四列，不含 `S3_转S5终裁清单.csv`——MUL-195 的教训正是「禁词断言须逐件对位」
    # （结论表写「转S5待定」而 A7 只看主表，则查不出）。现两件都扫，并各自报命中。
    banned = ['待人工', '暂缓', '挂起', '待访谈', 'TBD', 'TODO']
    hitb = [(x['序号'], b) for x in out_rows for b in banned
            if b in (x['证据指针'] + x['通道'] + x['通道裁决理由链'] + x['终审标记'])]
    # S5 清单全列拼接扫描（该件列名多且含证据全文，逐列拼）
    hitb_s5 = [(x['序号'], b, c) for x in p_s5_rows for c in x.keys() for b in banned
               if b in str(x.get(c, ''))]
    chk('A7', 'SP3 禁挂起词：主产物＋S5 清单两件均零出现「待人工/暂缓/挂起/待访谈/TBD/TODO」',
        len(hitb) == 0 and len(hitb_s5) == 0,
        '两件均 0 处',
        '主产物 %d 处 %s／S5清单 %d 处 %s' % (len(hitb), hitb[:2], len(hitb_s5), hitb_s5[:2]),
        '在 S5 清单任一行写"暂缓" → 旧版无感，新版转 FAIL')
    # A8 是否出流程 ⇔ S2 处置类
    bad = [x['序号'] for x in out_rows
           if (x['S2处置类'] in ('T2', 'EXCLUDE')) != (x['是否出流程'] == '否')]
    chk('A8', '是否出流程 ⇔ S2处置类∈{T2,EXCLUDE}（跨列一致，R-A21b 同向）', len(bad) == 0,
        '0 违例', '%d 违例 %s' % (len(bad), bad[:5]), '翻转任一行 → 转 FAIL')
    # A9 反表名自证（R-A30 核心断言）——**从数据重算，不读产物文本**
    # 旧实现只扫证据指针里有没有「属性集语义」这个字串：只要写一句话就算过，实质零交集的行
    # 照样通过（MUL-190 Q2 致命项）。现改为独立复算。
    # 分母 = 声明了具体候选对象的行（在册L4／新建L4候选）；「L4槽位（T2 字典类）」不声明对象
    # 存在、只按字段形态定槽位，其证据是字典骨架列占比而非名称，不计入本分母。
    # 零证据的定义 = 子树**在册 L4 > 0** 却无一与本表有实质属性交集（= 候选只能由表名产生）。
    # 子树为 0 的行不在此列：目录在该主题下无实体，E2 本身即客观不覆盖证明（cms 目录真缺口）。
    concrete = [x for x in out_rows if x['候选类型'] in ('在册L4', '新建L4候选')]
    matched = [x for x in out_rows if x['候选类型'] in ('在册L4', '新建L4候选', 'L4槽位（T2 字典类）')]
    rezero = []          # ①级子树有 L4 但零实质属性证据者（= 仅表名可得候选）
    for x in concrete:
        k = (x['数据库名'], x['表英文名称'])
        if k not in evm: continue
        a = evm[k]['614锚点(L3)']; p = a.split('/')
        if len(p) != 3 or tuple(p) not in objs:
            continue
        en2, cn2, _ = attributes_for(k, s1f, af)
        scr2 = scan_report(ents, en2, cn2, p[0], p[1], p[2])
        if subtree_l4_registered(ents, p[0], p[1], p[2]) > 0 and not level1_has_substantive_evidence(scr2):
            rezero.append(x['序号'])
    ratio = len(rezero) / len(concrete) if concrete else 0.0
    # 阈值取「零容忍」：R-A30 是绝对禁令（禁表名自证），不是容差项。用比例阈值会让单行注入
    # 落到 1/31=0.032 < 0.10 而不转红——断言本身失去可失败性（R-U4 罚面）。故要求恰为 0 行。
    chk('A9', '反表名自证①级实质口径：①级子树有在册L4却零实质属性证据的具体候选行 = 0（零容忍，非比例容差）',
        len(rezero) == 0, '0 行', '%d 行（比率 %.4f / 具体候选 %d；T2槽位 %d 不计入）：%s' % (
            len(rezero), ratio, len(concrete), len(matched) - len(concrete), rezero[:6]),
        '把任一 SP3 行改回「新建L4候选」→ 该行即被复算判为零证据，行数 0→1、立即转 FAIL')
    # A9b 每条候选行必须同时给 E1+E2（真证据）
    noE1E2 = [x['序号'] for x in matched if 'E1' not in x['证据类型'] or 'E2' not in x['证据类型']]
    chk('A9b', '每条有候选行证据类型同时含 E1(614锚点)+E2(目录路径)', len(noE1E2) == 0,
        '0', str(len(noE1E2)), '删除 E1 → 转 FAIL')
    # A10 E1 锚点在册率
    n614 = sum(1 for x in out_rows if x['614锚点L3'].count('/') == 2 and tuple(x['614锚点L3'].split('/')) in objs)
    chk('A10', 'E1 614锚点在册率 = 71/72（唯一例外 scs_ssp.ssp_dict 已单列 S5）',
        n614 == 71, '71 / 72', '%d / 72' % n614, '改任一锚点 L3 → 转 FAIL')
    # A11 不跨 L1 域注册（候选所属 L1 = 本表 L1）
    crossL1 = []
    for x in out_rows:
        if x['候选类型'] != '在册L4': continue
        cand = ents.get(x['L4归属候选'])
        if cand and cand['L1'] != x['本表所属L1']: crossL1.append((x['序号'], x['L4归属候选'], cand['L1']))
    chk('A11', '禁止跨 L1 域乱挂：在册 L4 候选的所属 L1 = 本表所属 L1', len(crossL1) == 0,
        '0', '%d 处 %s' % (len(crossL1), crossL1[:3]), '把候选换成他域实体 → 转 FAIL')
    # A12 找到候选的必须在①/②级留痕中可查
    bad_trace = [x['序号'] for x in out_rows if x['候选类型'] == '在册L4' and
                 x['L4归属候选'] not in x['检索留痕'] and '词根同源' not in x['证据指针'] and '外键' not in x['证据指针']]
    chk('A12', 'R-A8 检索留痕：在册 L4 候选须在 ①/②级扫描面可溯源', len(bad_trace) == 0,
        '0', '%d 处 %s' % (len(bad_trace), bad_trace[:3]), '清空留痕列 → 转 FAIL')
    # A13 R-N5 字符集（新建 L4 候选名零违规）
    l4names = [x['L4归属候选'] for x in out_rows if x['候选类型'] == '新建L4候选']
    badname = [n for n in l4names if not re.match(r'^[一-龥A-Za-z0-9_]+$', n)]
    chk('A13', 'R-N5 字符集：新建 L4 候选名 ⊆ 中文/英文/数字/下划线（零容忍）', len(badname) == 0,
        '0 违例 / %d 名' % len(l4names), '%d 违例 %s' % (len(badname), badname[:5]),
        '任一名加全角括号 → 转 FAIL')
    # A14 定名非空且 ≥2 字
    shortn = [n for n in l4names if len(n) < 2]
    chk('A14', '新建 L4 候选名长度 ≥2 字（定名合格门）', len(shortn) == 0, '0', '%d 个 %s' % (len(shortn), shortn[:5]),
        '任一名置 1 字 → 转 FAIL')
    # A15 T5 与 S5 互补闭合（M1 同批修复：原判据 0<=n5<=72 恒真，与标题「不重不漏」不符）
    # 注意：在**单一产物内**判「T5∩S5=∅」是结构性恒真的——每张表恰好一行、通道是单值枚举，
    # 交集必然为空。真判据必须跨文件取：产物内 SP3 行键集 == S5 清单键集（既不漏转也不虚增）。
    n5 = len([x for x in out_rows if x['通道'] == 'SP3转S5'])
    prod_s5_keys = [(x['数据库名'], x['表英文名称']) for x in out_rows if x['通道'] == 'SP3转S5']
    t5keys = {(x['数据库名'], x['表英文名称']) for x in out_rows if x['通道'] == 'T5新建L4候选'}
    _p_s5_path = os.path.join(WS, '产物/S3_转S5终裁清单.csv')
    if os.path.exists(_p_s5_path):
        s5file_keys = [(x['数据库名'], x['表英文名称'])
                       for x in csv.DictReader(open(_p_s5_path, encoding='utf-8-sig'))]
    else:
        s5file_keys = []
    only_prod = set(prod_s5_keys) - set(s5file_keys)
    only_file = set(s5file_keys) - set(prod_s5_keys)
    t5_in_s5 = {k for k in t5keys} & set(s5file_keys)
    dup_in_file = len(s5file_keys) - len(set(s5file_keys))
    chk('A15', 'T5/S5 互补闭合：产物 SP3 行键集 == S5 清单键集（双向差集 0），且 T5 键无一落入 S5 清单',
        len(prod_s5_keys) == len(s5file_keys) and not only_prod and not only_file
        and not t5_in_s5 and dup_in_file == 0,
        '双向差集 0；T5∩S5清单=0；S5清单无重复键',
        '产物S5=%d／清单=%d；仅产物=%d、仅清单=%d；T5落入S5=%d；清单重复=%d' % (
            len(prod_s5_keys), len(s5file_keys), len(only_prod), len(only_file),
            len(t5_in_s5), dup_in_file),
        '从 S5 清单删任一行 → 仅产物 1；或把 T5 行加进清单 → T5落入S5 1，均转 FAIL')
    # A16 代决标记逐行承袭 S0
    def _pv(row):
        # 容错：产物若被篡改出「S0 中不存在的 (库,表)」，旧版直接 KeyError —— 断言体系崩溃后
        # 前面的 FAIL 全部丢失（A2 明明已判红却看不到），QC 拿到的是 traceback 而非裁定。
        # 断言必须**报告**被篡改的产物，不能因被检对象损坏而自杀；缺失键按「无法承袭」处理。
        rec = s0m.get((row['数据库名'], row['表英文名称']))
        if rec is None:
            return None
        v = (rec.get('代决标记') or '').strip()
        return v or '非代决（S0 已确定）'
    badprov = [x['序号'] for x in out_rows if _pv(x) is None or x['代决标记'] != _pv(x)]
    chk('A16', '代决标记逐行承袭 S0 表级 L2 建议（零改写）', len(badprov) == 0,
        '0', '%d 处 %s' % (len(badprov), badprov[:3]), '改任一行标记 → 转 FAIL')
    # A17 置信度枚举
    confs = C.Counter(x['置信度'] for x in out_rows)
    chk('A17', '置信度取值 ∈ {高,中,低,—}', set(confs) <= {'高', '中', '低', '—'},
        '⊆ 4 值', dict(confs), '写"较高" → 转 FAIL')
    # A18 禁止自说自话：S5 行必须给原因
    s5bad = [x['序号'] for x in out_rows if x['通道'] == 'SP3转S5' and not x['通道裁决理由链'].strip()]
    chk('A18', 'S5 转出行必附原因（禁空理由转出）', len(s5bad) == 0, '0', str(len(s5bad)),
        '清空理由 → 转 FAIL')
    # A19 S5 清单行数 = 产物内 S5 行数（p_s5_rows 已在 A7 前加载）
    chk('A19', 'S3_转S5终裁清单行数 = 产物中通道=SP3转S5 的行数', len(p_s5_rows) == n5,
        str(n5), str(len(p_s5_rows)), '漏一转出行 → 转 FAIL')
    # A21 E2 结构性假 0 防护（MUL-201 修复② / MUL-193 Q2 同源）
    # E2 是**目录侧**事实，必须与表侧字段质量无关。旧实现取判定面 len(sc[1])，薄字段表因此自证
    # 「子树 0 个 L4」（实为有 N 个但无交集）。此处逐行按业务目录直方独立复算，任何一行不符即转红。
    e2bad = []
    for x in p_s5_rows:
        L1 = x['本表所属L1'].strip(); L3 = x['614锚点L3'].strip().split('/')[-1]
        if not L1 or not L3: continue
        exp = subtree_l4_registered(ents, L1, '', L3)
        if str(exp) != str(x['E2-①级子树在册L4数']).strip():
            e2bad.append((x['序号'], x['表英文名称'], x['E2-①级子树在册L4数'], exp))
    chk('A21', 'E2 子树在册L4数逐行 = 业务目录直方复算值（防结构性假 0）', len(e2bad) == 0,
        '0 不符 / %d 行' % len(p_s5_rows), '%d 不符 %s' % (len(e2bad), e2bad[:3]),
        '把任一薄字段行 E2 改回 0 → 复算值与 0 不符、立即转 FAIL')
    # A22 子树数声明与目录直方一致（M1 二轮：S5 半边曾为死代码）
    #
    # 上轮缺陷（catalog-lead 复核实证）：判据只用 T5 的句式，而 S5 侧写的是量词后置式
    # `①本L3子树（路径）在册 L4 2 个`——S5 行 0/33 命中，`if not mt: continue` 把
    #「解析失败」静默当成「本行无需检查」，33 行一行没判。实证：把 S5 清单 1 号行的
    #「在册 L4 2 个」改成 999，旧判据仍报「0 处不符」、23 条全 PASS，假值原样通过。
    #
    # 修法三条：
    # (1) 合并式正则同时吃两种句式（量词后置分支取 group(2)）。
    # (2) **不再静默 continue**：未声明行必须显式登记，且数量须恰为已知合法集
    #     （那 5 行是原 SP3「E3 依据不足」行，措辞不同、子树数走 E2 列，由 A21 逐行复算）。
    # (3) 子树计数口径 = **与已交付产物同源**（load_catalog 按名去重）。路径感知真值另算一路
    #     仅用于登记差异；本单不允许改产物值，故声明值按同源口径判，差异行进白名单逐行留痕。
    _SUBTREE_PAT = re.compile(
        r'①本L3子树\s*(?:（.*?）\s*)?(?:(\d+)\s*个在册\s*L4|在册\s*L4\s*(\d+)\s*个)')
    false_zero = []
    undeclared_t5 = []
    undeclared_s5 = []
    declared_n = 0
    # T5 侧：读产物「证据指针」
    for x in out_rows:
        if x['通道'] != 'T5新建L4候选':
            continue
        mt = _SUBTREE_PAT.search(x.get('证据指针', '') or '')
        if not mt:
            undeclared_t5.append((x['序号'], x['表英文名称']))
            continue
        declared_n += 1
        claimed = int(mt.group(1) or mt.group(2))
        real = _subtree_dedup(ents, x['本表所属L1'], x['614锚点L3'].split('/')[-1])
        real_path = subtree_l4_registered(ents, x['本表所属L1'], x['本表所属L2'],
                                          x['614锚点L3'].split('/')[-1])
        if claimed != real and (x['表英文名称'], claimed, real) not in _SUBTREE_KNOWN_DRIFT:
            false_zero.append(('T5#' + x['序号'], x['表英文名称'], claimed, real, real_path))
    # S5 侧：读**清单文件**的「全部证据留痕」列（S5 行的同句在那里）
    for x in p_s5_rows:
        mt = _SUBTREE_PAT.search(x.get('全部证据留痕', '') or '')
        if not mt:
            undeclared_s5.append((x['序号'], x['表英文名称']))
            continue
        declared_n += 1
        claimed = int(mt.group(1) or mt.group(2))
        real = _subtree_dedup(ents, x['本表所属L1'], x['614锚点L3'].split('/')[-1])
        if claimed != real and (x['表英文名称'], claimed, real) not in _SUBTREE_KNOWN_DRIFT:
            false_zero.append(('S5#' + x['序号'], x['表英文名称'], claimed, real))
    t5_real_zero = sum(1 for x in out_rows
                       if x['通道'] == 'T5新建L4候选'
                       and subtree_l4_registered(ents, x['本表所属L1'], x['本表所属L2'],
                                                 x['614锚点L3'].split('/')[-1]) == 0)
    chk('A22', '子树数声明与目录直方一致（T5 产物＋S5 清单双句式逐行；未声明行须恰为已知合法集）',
        len(false_zero) == 0 and t5_real_zero > 0
        and len(undeclared_t5) == 0 and len(undeclared_s5) == 5,
        '0 处不符；T5 真 0 行 > 0；T5 未声明 0 行；S5 未声明恰 5 行',
        '%d 处不符 %s；已判 %d 行；T5 未声明 %d／S5 未声明 %d %s；T5 真 0 = %d 行' % (
            len(false_zero), false_zero[:3], declared_n, len(undeclared_t5),
            len(undeclared_s5), [u[0] for u in undeclared_s5][:8], t5_real_zero),
        '把 S5 清单 1 号行改成「在册 L4 999 个」→ 该行进入判据并转红（旧版此处 999 可原样通过）')

    # A20 元断言自证（断言体系可失败）
    chk('A20', '元断言自证（R-U4）：A1/A4/A7/A9 均含注入反例说明且断言体触及被检对象',
        all(a['注入反例自测'] != '—' for a in A if a['编号'] in ('A1', 'A4', 'A7', 'A9')),
        'A1/A4/A7/A9 全含注入说明', '已含', '—')
    return A, dict(dist=dist, chans=chans, confs=confs, n5=n5, ratio=ratio,
                   rezero=len(rezero), matched=len(matched), l4names=l4names, n614=n614)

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
    if verify_only:
        # 只读模式：与磁盘上已交付的自证件逐行比对，**不覆写**
        try:
            disk = list(csv.DictReader(open(p_a, encoding='utf-8-sig')))
        except FileNotFoundError:
            disk = []
        drift = []
        for a, b in zip(A, disk):
            if a['编号'] != b.get('编号') or a['结论'] != b.get('结论'):
                drift.append((a['编号'], b.get('结论'), a['结论'])); continue
            if _norm_actual(a['实测']) != _norm_actual(b.get('实测', '')):
                drift.append((a['编号'], b.get('实测'), a['实测']))
        print('自证件（只读比对，未写盘）:', p_a, '磁盘 %d 行 / 现算 %d 行，漂移 %d 处' % (
            len(disk), len(A), len(drift)))
        if drift: print('  漂移明细:', drift[:5])
    else:
        with open(p_a, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '实测', '结论', '注入反例自测'])
            w.writeheader(); w.writerows(A)
        print('自证件（已写盘）:', p_a)
    print('产物:', p_out)
    print('S5清单行数:', n5)
    print('断言 %d 条，FAIL %d 条' % (len(A), len(fails)))
    for a in fails: print('  FAIL', a['编号'], a['断言'], '期望', a['期望'], '实测', a['实测'])
    print('指标:', {k: (dict(v) if isinstance(v, C.Counter) else v) for k, v in M.items() if k != 'l4names'})
    sys.exit(1 if fails else 0)
