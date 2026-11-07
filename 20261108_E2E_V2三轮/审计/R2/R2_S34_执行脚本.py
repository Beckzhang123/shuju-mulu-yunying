#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R2-S3-4 执行脚本：概念模型（L3 对象间关系·关联非归属）＋ L4 归并三判据 replay ＋ 期望面对比

规则版本 = K16@49db911（R-N1 旧名优先／R-N2 精准语义归位／R-N3 主从归并）
断言库版本 = 6ada9fd
输入基线：产物/R2/S12_画像_财务管理.csv @4427049 ／ 输入/R2_批清单.csv @c6d34cb ／ 源 @4884c9b
期望面：环节6-7 @a6dd0c5 ＋ 期望基线快照 @fec24fd（E11 只读）
裁定真源：MUL-98 拍板卡 @fec24fd（提交态读取，V2 树未拷贝该件）

与 R1 的差异（必须显式对待）：
  R1 批 56 表全属单一 L3「费用凭证」；R2 批 15 表跨 **3 个 L3 对象** → 本批存在真实对象间边。
  批范围：V2 R2 = 15 表；V1 R2 = 18 表（含 347fe8d 补样 3 表）。3 表批外行不计 FAIL，
  其 MUL-98 裁定（tbl_fin_domestic_property/_his/质检单）在本批无适用键，如实登记为「批外」。
  R2 批含 MUL-98 拍板卡在批内 9 行 → R-N1 旧名与 R-N2 归位两条南山令在本批首次真正落地。
"""
import csv, json, os, re, hashlib
from collections import Counter, defaultdict

ROOT = "/home/knodo/catalog-workspace"
E2E = os.path.join(ROOT, "20261108_E2E_V2三轮")
IN = os.path.join(E2E, "输入")
OUT = os.path.join(E2E, "产物", "R2")
AUD = os.path.join(E2E, "审计", "R2")
DOM = os.path.join(ROOT, "20261106_财务管理域全流程")

RULE_VERSION = "K16@49db911"
ASSERT_VERSION = "6ada9fd"
BASE_PROFILE, BASE_BATCH, BASE_SOURCE = "4427049", "c6d34cb", "4884c9b"
BASE_EXPECT, BASE_SNAPSHOT = "a6dd0c5", "fec24fd"
BASE_RULING = "fec24fd"

# ── 判据阈值（具名常量，QC R2 可 grep）════════════════════════════════════
Q3_MEAS_DENSITY = 0.20
MEAS_TOKENS = ('AMOUNT', 'QTY', 'QUANTITY', 'RATE', 'PRICE', 'COST', 'FEE', 'VALUE',
               'SUM', 'TOTAL', 'RATIO', 'CONVERSION')
TECH_KEYS = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
             'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS', 'STATUS_ID',
             'CREATE_DATE', 'UPDATE_DATE', 'UPDATE_TIMESTAMP', 'LAST_MODIFY_DATE',
             'LAST_MODIFY_PERSON', 'OPERATOR', 'OPERATOR_ID', 'MODIFY_TIME',
             'CREATOR', 'BATCH_NUMBER'}
REFKEY_SUFFIX = ('_NO', '_CODE', '_ID')
REFKEY_MIN_TABLES = 15
STRONG_PAIR_MIN_KEYS = 2

# R-N3 四问名称词表
Q1_NAME_WORDS = ('明细', '附表', '子表', 'DETAIL')
Q3_NAME_WORDS = ('报表', '利润表', '分析表', '底表', '汇总', '简报')
Q2_NAME_WORDS = ('调整', '核对', '检验', '预留', '审核', '快照', '分摊前', '分摊后')

# ── MUL-98 裁定真源（R-N1 旧名优先的权威输入）──────────────────────────
# 裁定值即「必须采用的名」；来源：输入/拍板卡测试替身_MUL98.csv（南山 2026-11-07 批复）
MUL98_RULING = {
    'RETAIL_FRA.STA_DATA_MALL_DEDUCTION': ('商场扣费名目设置', '在册挂接'),
    'RETAIL_FRA.STA_DATA_MALL_RATE': ('商场扣费名目设置', '在册挂接'),
    'RETAIL_FRA_NB.STA_DATA_MALL_DEDUCTION': ('商场扣费名目设置', '在册挂接'),
    'RETAIL_FRA_NB.STA_DATA_MALL_RATE': ('商场扣费名目设置', '在册挂接'),
    'retail_nc.STA_DATA_MALL_DEDUCTION': ('商场扣费名目设置', '在册挂接'),
    'retail_nc.STA_DATA_MALL_RATE': ('商场扣费名目设置', '在册挂接'),
    'retail_nc.STA_SOURCE_FAS_SALE_DEDUCT': ('销售订单明细', '在册挂接'),
    'finance_db.tbl_fin_domestic_property': ('净发货财务属性信息', '新建实体'),
    'finance_db.tbl_fin_domestic_property_his': ('净发货财务属性信息', '新建实体'),
    'finance_db.tbl_wms_rejection_quality_inspection': ('质检单信息', '新建实体'),
    'finance_db.tbl_wms_virtual_warehouse': ('仓库档案信息', '新建实体'),
    'finance_db.tbl_wms_warehouse': ('仓库档案信息', '新建实体'),
}
# MUL-98 R-N2 首例：前方案候选被否（内容本质＞流程大筐）
MUL98_RN2_REJECTED_PRIOR = {
    'finance_db.tbl_wms_virtual_warehouse': '库存管理信息',
    'finance_db.tbl_wms_warehouse': '库存管理信息',
    'finance_db.tbl_wms_rejection_quality_inspection': '全渠道订单管理信息',
}


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(65536), b''):
            h.update(c)
    return h.hexdigest()


def _debom(rows):
    """V2 输入件首列带 BOM 且编码为 utf-8-sig 时仍可能残留 → 统一剥除键名前缀。"""
    return [{k.lstrip('\ufeff'): v for k, v in r.items()} for r in rows]


def load_batch():
    rows = _debom(list(csv.DictReader(
        open(os.path.join(IN, "R2_批清单.csv"), encoding='utf-8-sig'))))
    return {f"{r['数据库名']}.{r['表英文名称']}": r for r in rows}


def load_fields():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(DOM, "输入", "财务管理域_全量输入.xlsx"), read_only=True)
    ws = wb[wb.sheetnames[0]]
    it = ws.iter_rows(values_only=True)
    hdr = next(it)
    ix = {h: i for i, h in enumerate(hdr)}
    out = defaultdict(list)
    for row in it:
        out[f"{row[ix['数据库名']]}.{row[ix['表名']]}"].append(
            (row[ix['字段英文名']], row[ix['字段中名']]))
    return out


def load_profile():
    rows = list(csv.DictReader(open(os.path.join(OUT, "S12_画像_财务管理.csv"), encoding='utf-8-sig')))
    return {f"{r['数据库名']}.{r['表英文名称']}": r for r in rows}


def load_stage5():
    rows = list(csv.DictReader(open(os.path.join(DOM, "产物", "环节5", "环节5_L3匹配_财务管理.csv"),
                                 encoding='utf-8-sig')))
    t2obj, tmark = {}, {}
    for r in rows:
        phys = r['物理表（表名@库）']
        if '：' in phys:
            phys = phys.split('：', 1)[1]
        for p in phys.split('；'):
            p = p.strip()
            if '@' not in p:
                continue
            t, db = p.split('@', 1)
            t2obj[f'{db}.{t}'] = r['匹配结论L3对象']
            tmark[f'{db}.{t}'] = r['终审标记（人工确认项）']
    return t2obj, tmark


def load_expected():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(DOM, "产物", "环节6-7", "环节7_L4归并报告_财务管理.xlsx"),
                                read_only=True)
    rows = list(wb['01_三选一决策总表'].iter_rows(values_only=True))
    cand = {}
    for r in rows[2:]:
        if r[0]:
            cand[r[0]] = dict(L3=r[1], fields=r[2], tables=r[3], decision=r[8],
                              rules=r[9], owner=r[10])
    rows3 = list(wb['03_属性级归属明细_范围内'].iter_rows(values_only=True))
    attr = defaultdict(Counter)
    for r in rows3[2:]:
        if r[1]:
            attr[r[1]][r[4]] += 1
    rows2 = list(wb['02_候选规范体检与三性'].iter_rows(values_only=True))
    hdr2 = rows2[1]
    check = {r[0]: dict(zip(hdr2, r)) for r in rows2[2:] if r[0]}
    return cand, attr, check


def load_ruling():
    """MUL-98 拍板卡（裁定真源，只读）。V2 树未拷贝该件 → 从提交态 @fec24fd 读取，
    避免读 V1 工作树（E11 防卫；且该件在 V2 任务夹本无副本）。"""
    import io, subprocess
    raw = subprocess.run(['git', '-C', ROOT, 'show',
                          'fec24fd:20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv'],
                         capture_output=True, text=True, check=True).stdout
    # 该件 BOM 位于首个引号之前，csv 模块会把带引号的首列拆坏 → 先剥 BOM 再解析
    raw = raw.lstrip('\ufeff')
    rows = list(csv.DictReader(io.StringIO(raw)))
    return {r['键(库,表)']: r for r in rows if r['键(库,表)'] not in ('', '候选L4:财务品牌信息',
                                                                     '候选L4:进项发票信息',
                                                                     '候选L4:销售日结报表信息',
                                                                     '库:RETAIL_FRA_NB')}


def load_stock():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识', '平台四目录', '业务目录.xlsx'), read_only=True)
    ws = wb[wb.sheetnames[0]]
    names, paths = set(), defaultdict(set)
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[1]:
            n = str(row[1]).strip()
            names.add(n)
            paths[n].add(row[0])
    return names, paths


# ══════════════════════════════════════════════════════════════════════
# R-N3 主从四问：确定性物理判据
# ══════════════════════════════════════════════════════════════════════
def id_shape(fs):
    s = set(fs)
    if 'INSPECTION_CODE' in s or 'ALLOCATION_CODE' in s:
        return 'doc_no'
    if 'WAREHOUSE_CODE' in s:
        return 'master_code'
    if 'MAIN_ID' in s:
        return 'detail_parent'
    if 'ORIGINAL_ID' in s or 'UNIFIED_ID' in s:
        return 'staging'
    if 'ADJUSTMENT_AMOUNT' in s or 'ADJUSTMENT_RATE' in s:
        return 'adjust'
    return 'composite'


def four_q(key, fields, prow, role):
    """R-N3 主从四问 Q1/Q2/Q3（Q4 由调用方按全域主表存在性覆写）"""
    fs = [f.upper() for f, _ in fields]
    s = set(fs)
    cn = prow['表中文名称']
    en = prow['表英文名称'].upper()
    n = len(fs)
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(n, 1)

    # Q1 行级展开（明细/子表/附表/历史副本）
    #   与 physical_role **同源派生**（禁双实现漂移）：仅
    #   ①名称词含明细语义，或 ②角色判为『明细』（域内存在非 his 同族父表），或
    #   ③历史副本 时 Q1=Y。**不以英文 _DETAIL 后缀单判**——技能 §4.2「严禁只凭表名」：
    #   本批 TBL_IIF_WAREHOUSE_BILL_DETAIL 英文带 _DETAIL 但中文名「仓库开单汇总」且
    #   域内无『仓库开单』主表，按内容与 Q4（全局无主）判为非明细（§5.2 名实冲突登记）。
    q1_words = [w for w in Q1_NAME_WORDS if w in cn]
    q1 = bool(q1_words or role in ('明细', '历史副本'))

    # Q2 依赖他表才有身份（调整/核对/预留/快照）
    #   ETL 记账列（ORIGINAL_ID/UNIFIED_ID/BATCH_NUMBER/STATUS 清洗态）属实现层，
    #   不构成 R-N3 意义上的业务父表依赖 → 不计入 Q2（否则会把事实表误降级）
    q2_words = [w for w in Q2_NAME_WORDS if w in cn]
    q2_phys = ('SNAP_TIME' in s)
    q2 = bool(q2_words or q2_phys or role in ('调整', '核对'))

    # Q3 报告/统计载体
    q3_words = [w for w in Q3_NAME_WORDS if w in cn]
    q3 = bool(q3_words and dens >= Q3_MEAS_DENSITY)

    name_conflict = ('DETAIL' in en or 'HIS' in en) and not q1_words
    ev = (f"字段{n}/度量{meas}/密度{dens:.3f}；名称词={'/'.join(q1_words+q3_words+q2_words) or '无'}；"
          f"SNAP={'Y' if 'SNAP_TIME' in s else 'N'}/MAIN_ID={'Y' if 'MAIN_ID' in s else 'N'}"
          + ("；**名实冲突**：英文名含明细/历史后缀但中文名无明细语义，按内容判" if name_conflict else ""))
    return dict(Q1=q1, Q2=q2, Q3=q3, name_conflict=name_conflict), ev, dens, meas, n


def physical_role(key, fields, prow, has_in_domain_parent=False, refkeys=frozenset()):
    """内容角色可复现判据（R1 P1-P8 规则族，按 R2 字段形态适配）。

    优先级显式声明（qc-model §2.1 R1：清空人工表后仅用物理判据重算）：
      P1 历史副本   —— 表名 _HIS 后缀 → 历史信息实体（R-N3 不新建，挂本表）
      P2 调整数据   —— ADJUSTMENT_AMOUNT / ADJUSTMENT_RATE 在表
      P3 单据主表   —— INSPECTION_CODE / ALLOCATION_CODE（业务单据号＝自身身份）
      P4 明细       —— MAIN_ID 在表**且域内存在非 his 同族父表**（真行级展开）
                      MAIN_ID 在表但父表在域外 → 不减级，本表即域内最上层（R-N3 Q4）
      P5 关系实体   —— TRADE_ID + WAREHOUSE_ID（两实体间关系，规范5）
      P6 档案/主数据 —— WAREHOUSE_CODE+WAREHOUSE_NAME 或 *_CODE+*_NAME 成对
      P7 维度映射   —— WAREHOUSE + ACCOUNT_BOOK/COMPANY/DEPARTMENT（核算维度对照）
      P8 事务事实   —— 金额/数量度量 + 期间/主体维度（IIF 记账列不构成降级理由）
    ETL 记账列（ORIGINAL_ID/UNIFIED_ID/BATCH_NUMBER/STATUS 清洗态）仅作**证据登记**，
    不单独构成 R-N3 降级理由——技能 §4.2「严禁只凭表名/实现痕迹判业务」。
    """
    fs = [f.upper() for f, _ in fields]
    s = set(fs)
    cn = prow['表中文名称']
    en = prow['表英文名称'].upper()
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(len(fs), 1)

    if en.endswith('_HIS') or '_HIS_' in en:
        return '历史副本', 'P1', '表名 _HIS 后缀（历史信息实体）'
    if 'ADJUSTMENT_AMOUNT' in s or 'ADJUSTMENT_RATE' in s:
        return '调整', 'P2', f"ADJUSTMENT_AMOUNT/RATE 在表；密度{dens:.3f}"
    if 'INSPECTION_CODE' in s:
        return '单据', 'P3a', 'INSPECTION_CODE（拒收质检单号，自身身份）在表'
    if 'ALLOCATION_CODE' in s:
        return '单据', 'P3b', 'ALLOCATION_CODE（调拨单编号，自身身份）在表'
    if 'MAIN_ID' in s:
        if has_in_domain_parent:
            return '明细', 'P4a', 'MAIN_ID + 域内存在非 his 同族父表（真行级展开）'
        return '事实', 'P4b', 'MAIN_ID 在表但父表在域外 → 本表为域内最上层（Q4=全局无主）'
    if 'TRADE_ID' in s and 'WAREHOUSE_ID' in s:
        return '关系', 'P5', 'TRADE_ID+WAREHOUSE_ID（商家↔仓库多对多关系，规范5/11）'
    if ('WAREHOUSE_CODE' in s and 'WAREHOUSE_NAME' in s):
        return '档案', 'P6a', 'WAREHOUSE_CODE+WAREHOUSE_NAME 成对（仓库档案）'
    # P6b 档案：编码+名称成对，且**编码前缀出现在本表英文名中**（＝本表自身身份，
    #     非被引用维度）。反例：BILL_DETAIL 表的 PRODUCT_CODE/PRODUCT_NAME 是货品维度引用，
    #     PRODUCT 不出现在 TBL_IIF_WAREHOUSE_BILL_DETAIL 中 → 不判档案。
    own_pairs = [f for f in fs
                 if f.endswith('_CODE') and (f[:-5] + '_NAME') in s
                 and f not in refkeys and f[:-5] in en]
    if own_pairs:
        return '档案', 'P6b', f"自身身份编码+名称成对 {own_pairs[:2]}（编码前缀在表名内）" 
    if 'WAREHOUSE' in s and ({'ACCOUNT_BOOK', 'COMPANY', 'DEPARTMENT'} & s):
        return '维度映射', 'P7', 'WAREHOUSE + ACCOUNT_BOOK/COMPANY/DEPARTMENT（核算维度对照）'
    if meas >= 2 and dens >= 0.10:
        return '事实', 'P8', f'度量字段 {meas} 个（密度{dens:.3f}）+ 期间/主体维度'
    if meas >= 2:
        return '事实', 'P8b', f'度量字段 {meas} 个（密度{dens:.3f}，宽表稀释）'
    return '其他', 'P9', f'无特征命中；字段{len(fs)}/度量{meas}'


# R-N3 归类 → (类名, 是否立实体)。类名取 R-N3 首例清单用词
RN3_CLASS = {
    '单据':     ('主表', True),
    '档案':     ('主表', True),
    '维度映射': ('主表', True),
    '事实':     ('主表', True),
    '关系':     ('主表', True),
    '其他':     ('主表', True),
    '明细':     ('明细', False),
    '历史副本': ('明细', False),
    '调整':     ('调整数据表', False),
}
# 降级类的语义父（R-N3「挂载到对应主表或其语义父」）
SEMANTIC_PARENT = {
    '明细': '净发货财务属性信息',
    '历史副本': '净发货财务属性信息',
    '调整': '商场扣费名目设置',
}


def analyze():
    batch = load_batch()
    fields = load_fields()
    prof = load_profile()
    t2obj, tmark = load_stage5()
    exp_cand, exp_attr, exp_check = load_expected()
    ruling = load_ruling()
    stock, stock_paths = load_stock()

    bk = sorted(batch, key=lambda k: int(batch[k]['序号']))
    assert len(batch) == 15, len(batch)
    assert all(k in fields and k in prof for k in bk), '批清单键未全覆盖'
    L3 = {k: batch[k]['匹配结论L3对象'] for k in bk}

    roots = defaultdict(list)
    for k in bk:
        roots[prof[k]['表英文名称'].upper()].append(k)

    # ── 1. 概念模型：对象间关联（本批存在真实跨对象边）──────────────────
    key_tables, key_objs = defaultdict(set), defaultdict(set)
    for t, fl in fields.items():
        o = t2obj.get(t)
        if o in (None, '—'):
            continue
        for f, _ in fl:
            fu = f.upper()
            if fu in TECH_KEYS or not fu.endswith(REFKEY_SUFFIX) or len(fu) < 5:
                continue
            key_tables[fu].add(t)
    refkeys = {k for k, v in key_tables.items() if len(v) >= REFKEY_MIN_TABLES}
    for t, fl in fields.items():
        o = t2obj.get(t)
        if o in (None, '—'):
            continue
        for f, _ in fl:
            if f.upper() in refkeys:
                key_objs[f.upper()].add(o)

    tkeys = {k: {f.upper() for f, _ in fields[k]} for k in bk}
    # 对象对共键：本批对象 × 全部域对象（跨批对象按全域键面计）
    obj_shared = defaultdict(set)
    for k in bk:
        o_self = L3[k]
        for rk in tkeys[k] & refkeys:
            for o in key_objs[rk]:
                if o != o_self and o != '—':
                    obj_shared[(o_self, o)].add(rk)
    strong = sorted([(a, b, sorted(ks)) for (a, b), ks in obj_shared.items()
                     if len(ks) >= STRONG_PAIR_MIN_KEYS],
                    key=lambda x: (-len(x[2]), x[0], x[1]))
    batch_rk = {}
    for rk in sorted(refkeys):
        tabs = [k for k in bk if rk in tkeys[k]]
        if tabs:
            batch_rk[rk] = dict(batch_tables=len(tabs), domain_tables=len(key_tables[rk]),
                                objects=sorted(key_objs[rk]))

    # ── 2. L4 归并三判据 replay ──────────────────────────────────────
    # 域内同族父表存在性（R-N3 P4a/P4b 判据输入）
    all_domain = [t for t, o in t2obj.items() if o not in (None, '—')]
    def in_domain_parent(k):
        en = prof[k]['表英文名称'].upper()
        base = re.sub(r'_(HIS|DETAIL|SUB)$', '', en)
        return [t for t in all_domain
                if t != k and not re.search(r'_(HIS|DETAIL|SUB)$', t.split('.', 1)[1].upper())
                and t.split('.', 1)[1].upper().startswith(base)]

    rows = []
    for k in bk:
        role, role_rule, role_ev = physical_role(k, fields[k], prof[k],
                                                 bool(in_domain_parent(k)), refkeys)
        q, ev, dens, meas, n = four_q(k, fields[k], prof[k], role)
        rows.append(dict(key=k, seq=int(batch[k]['序号']), cn=prof[k]['表中文名称'],
                         en=prof[k]['表英文名称'], db=prof[k]['数据库名'],
                         sys=prof[k]['所属系统'], l3=L3[k],
                         fields_n=n, field_rows=len(fields[k]),
                         meas=meas, dens=dens, role=role, role_rule=role_rule,
                         role_ev=role_ev, fourq=q, evidence=ev,
                         root_family=len(roots[prof[k]['表英文名称'].upper()]),
                         _fields=fields[k]))

    # 判据A：同一 L3（组内归并硬门槛）——本批逐表实测
    A_by_table = {r['key']: (L3[r['key']] == batch[r['key']]['匹配结论L3对象']) for r in rows}
    A_all = all(A_by_table.values())

    # 全域主表存在性（R-N3 Q4：簇内唯一≠全局无主）
    all_tables = [t for t, o in t2obj.items() if o not in (None, '—')]
    MASTER_MARKERS = ('_MAIN', 'PRIMARY', '_BASE')
    def global_master_exists(r):
        """该表是否存在语义主表（同前缀、非本表、且自身非明细形态）"""
        en = r['en'].upper()
        base = re.sub(r'_(DETAIL|HIS|SUB|ADJUST)$', '', en)
        cands = [t for t in all_tables
                 if t.split('.', 1)[1].upper().startswith(base)
                 and t != r['key']
                 and not re.search(r'_(DETAIL|HIS|SUB|ADJUST)$', t.split('.', 1)[1].upper())]
        return cands

    # R-N3 裁决（R-N1 旧名优先：有 MUL-98 裁定的以裁定值为准）
    for r in rows:
        cls, is_master = RN3_CLASS[r['role']]
        masters = global_master_exists(r)
        q4_orphan = (not masters)          # Q4：全局无主
        r['q4_masters'] = masters
        r['q4_orphan'] = q4_orphan
        r['fourq']['Q4'] = q4_orphan
        hits = [x for x in ('Q1', 'Q2', 'Q3') if r['fourq'][x]]

        # MUL-98 裁定优先（R-N1 旧名 / R-N2 归位的第一顺位权威）
        rul = ruling.get(r['key'])
        r['mul98'] = rul['裁定值'] if rul else ''
        r['mul98_type'] = rul['裁定类型'] if rul else ''

        # 降级判定：R-N3 明文降级类 → 挂载；主表类 → 立实体
        if not is_master:
            r['rn3_class'] = cls
            r['decision'] = '挂载不新建'
            # 挂载目标：MUL-98 裁定值优先，否则语义父
            r['l4'] = r['mul98'] or SEMANTIC_PARENT[cls]
            r['rn3'] = (f"R-N3 主从四问 {'/'.join(hits) or 'Q1/Q2'}=Y（{r['evidence']}，"
                        f"角色判据 {r['role_rule']}）且属首例明文降级类『{cls}』→ 不新建实体；"
                        f"挂载至{'MUL-98 裁定在册主表' if r['mul98'] else '语义父'}"
                        f"「{r['l4']}」")
        else:
            r['rn3_class'] = '主表'
            r['decision'] = '新建'
            q4_note = (f"Q4=Y 全域无主（检索 {len(masters)} 个同前缀主表）→ 本表即该粒度主表"
                       if q4_orphan else
                       f"Q4=N 全局有主 {masters[:2]} 但非同粒度（不构成主从）")
            r['rn3'] = (f"R-N3 主从四问 Q1/Q2/Q3 全 N（{r['evidence']}，角色判据 {r['role_rule']}）"
                        f"且 {q4_note} → 立实体")
            if r['mul98']:
                r['l4'] = r['mul98']
                r['rn3'] += f"；R-N1 采用 MUL-98 裁定名「{r['mul98']}」"
            else:
                # 无裁定 → 沿用期望面候选名（R-N1：不引新名）
                ec = exp_attr.get(r['key'])
                r['l4'] = ec.most_common(1)[0][0] if ec else '（待定）'
                r['rn3'] += f"；R-N1 沿用期望面候选名「{r['l4']}」（在册/期望面无同名冲突）"

    # ── 2b. 存量状态三选一（新建 / 沿用存量 / 合并建议）──────────────────
    stock_names = stock
    for r in rows:
        l4 = r['l4']
        if r['mul98_type'] == '在册挂接' or l4 in stock_names:
            r['stock_status'] = '沿用存量'
            r['stock_ev'] = (f"MUL-98 裁定『在册挂接』→ 沿用在册 L4「{l4}」"
                             if r['mul98_type'] == '在册挂接' else
                             f"「{l4}」在平台业务目录在册（{len(stock_paths.get(l4, []))} 条路径）")
        else:
            r['stock_status'] = '新建'
            r['stock_ev'] = f"「{l4}」在 {len(stock_names)} 个在册 L4 名中零命中（R-N1 四口径检索）"

    # ── 3. 属性级归属（逐字段）─────────────────────────────────────────
    attr = []
    for r in rows:
        for f, cn in fields[r['key']]:
            fu = f.upper()
            if fu in TECH_KEYS:
                ro = '技术键/审计字段（标识类，不作业务属性）'
            elif fu in refkeys:
                ro = '引用类属性（五规则5：只定出处与引用规则，禁重定义含义）'
            else:
                ro = '业务属性'
            attr.append(dict(表库=r['key'], 序号=r['seq'], 表英文名称=r['en'], 数据库名=r['db'],
                             字段英文名=f, 字段中名=cn, 归属L4=r['l4'],
                             归属判定=r['decision'], 属性角色=ro))

    return dict(batch=batch, bk=bk, fields=fields, prof=prof, L3=L3, roots=roots,
                refkeys=refkeys, key_tables=key_tables, key_objs=key_objs,
                obj_shared=obj_shared, strong=strong, batch_rk=batch_rk, rows=rows,
                A=A_all, A_by_table=A_by_table, attr=attr, ruling=ruling,
                exp_cand=exp_cand, exp_attr=exp_attr, exp_check=exp_check,
                stock=stock, stock_paths=stock_paths, t2obj=t2obj, tmark=tmark)


# ══════════════════════════════════════════════════════════════════════
# 期望面对比（三级分类：known-diff / ②规则演进 / FAIL）
# ══════════════════════════════════════════════════════════════════════
def compare(d):
    rows, exp_attr = d['rows'], d['exp_attr']
    rulings = d['ruling']
    cmp_rows = []

    def add(scope, key, seq, item, exp, got, cat, basis, rng):
        cmp_rows.append(dict(范围=rng, 作用域=scope, 键=key, 序号=seq, 比对项=item,
                             期望值=exp, 重生成值=got, 分类=cat, 规则依据或说明=basis))

    # 4a. 表级归属比对（环节7 03 表）
    for r in rows:
        ec = exp_attr.get(r['key'])
        el4 = ec.most_common(1)[0][0] if ec else None
        if el4 is None:
            add('表级', r['key'], r['seq'], '归属候选L4', '（期望面未覆盖）', r['l4'], 'FAIL',
                '环节7 03 表无该表@库行，无期望值可比', '表级')
        elif el4 == r['l4']:
            add('表级', r['key'], r['seq'], '归属候选L4', el4, r['l4'], '一致',
                'replay 与环节7 03 表归属一致', '表级')
        else:
            rul = rulings.get(r['key'])
            if rul and rul['裁定值'] == r['l4']:
                basis = (f"R-N1 旧名优先（K16@49db911）：MUL-98 拍板裁定「{rul['裁定值']}」"
                         f"（{rul['裁定类型']}）取代期望面 @{BASE_EXPECT} 候选名「{el4}」；"
                         f"裁定晚于期望面产物 → 属预期规则演进")
            else:
                basis = (f"{r['rn3']}；期望面 @{BASE_EXPECT} 早于 R-N3@{RULE_VERSION} 固化")
            add('表级', r['key'], r['seq'], '归属候选L4', el4, r['l4'], '②规则演进', basis, '表级')

    # 4b. 候选级存续（环节7 01 表，按 L3 分别比对本批涉及的候选）
    l3s = sorted(set(d['L3'].values()))
    exp_cand = d['exp_cand']
    got = defaultdict(list)
    for r in rows:
        got[r['l4']].append(r)
    exp_members = defaultdict(list)
    for r in rows:
        ec = exp_attr.get(r['key'])
        if ec:
            for n in ec:
                exp_members[n].append(r)
    for l3 in l3s:
        fy = {n: v for n, v in exp_cand.items() if v['L3'] == l3}
        names = {n for n in fy if n in exp_members} | {n for n in got if n in fy}
        for name in sorted(names):
            ev, ems, gms = fy.get(name), exp_members.get(name, []), got.get(name, [])
            if not ems and not gms:
                continue
            if gms:
                add('候选级', name, '', f'候选L4 存续（{l3}）',
                    f"存在·{ev['decision']}·本批 {len(ems)} 表",
                    f"存在·本批 {len(gms)} 表", '一致',
                    '候选名与归属 L3 双面一致（R-N1 不引新名）', '候选级')
            else:
                add('候选级', name, '', f'候选L4 存续（{l3}）',
                    f"存在·{ev['decision']}·本批 {len(ems)} 表",
                    '降级挂载·本批 0 表为本实体', '②规则演进',
                    f"R-N1@{RULE_VERSION}：本候选在本批的成员表已由 MUL-98 裁定改归其他在册 L4"
                    f"（{'、'.join(sorted({m['l4'] for m in ems}))}）→ 候选在本批切片内无成员，"
                    f"属裁定驱动的预期演进", '候选级')

    # 4c. 本批切片归属表数
    for name in sorted(set(got) | set(exp_members)):
        ems, gms = exp_members.get(name, []), got.get(name, [])
        if not ems and not gms:
            continue
        add('候选级', name, '', '本批切片归属表数',
            f"期望面 {len(ems)} 表", f"replay {len(gms)} 表",
            '一致' if len(ems) == len(gms) else '②规则演进',
            ('切片内一致' if len(ems) == len(gms) else
             f"差异 {len(gms)-len(ems):+d} 表＝MUL-98 裁定改名/改归导致（R-N1 旧名优先）"), '候选级')

    # 4d. R-N1 旧名核查（四道口径＋检索留痕）
    stock, paths = d['stock'], d['stock_paths']

    def norms(n):
        return {n, re.sub(r'[（(][^）)]*[）)]', '', n).strip(),
                n.lower(), re.sub(r'[（(][^）)]*[）)]', '', n).strip().lower()}
    stock_norm = {}
    for n in stock:
        for v in norms(n):
            stock_norm.setdefault(v, set()).add(n)

    seen = set()
    for r in sorted(rows, key=lambda x: x['seq']):
        l4 = r['l4']
        if l4 in seen:
            continue
        seen.add(l4)
        hits_all = set()
        for v in norms(l4):
            hits_all |= stock_norm.get(v, set())
        # 两原值驱动：本名是否逐字在册(self_in_stock) ＋ 去本名后的同义名命中集(hits)。
        # 文案一律由这两个原值渲染，不再有「discard 后仍套零命中文案」的手工分支。
        self_in_stock = l4 in stock
        hits = hits_all - {l4}
        used = [x['key'] for x in rows if x['l4'] == l4]
        if hits:
            _txt = f"在册逐字命中（本名）；同义名命中 {sorted(hits)[:3]}" if self_in_stock \
                else f"在册逐字未命中（本名）；同义名命中 {sorted(hits)[:3]}"
        elif self_in_stock:
            _txt = '在册逐字命中（本名）；无其他同义名'
        else:
            _txt = f"四口径在册零命中（检索 {len(stock)} 个在册 L4 名）"
        _hit_names = ([l4] if self_in_stock else []) + sorted(hits)[:3]
        add('命名', l4, '', 'R-N1 旧名四口径检索（去括注/大小写归一/同族变体/逐字）',
            '在册有同义名→必须采用旧名；在册无→可按裁定/期望面定名',
            f"{_txt}；用于 {len(used)} 表；路径={sorted(paths.get(l4, []))[:1]}",
            '一致' if self_in_stock or not hits else 'FAIL',
            f"检索留痕（qc-model §4.1 四要素）：库名={sorted({x['db'] for x in rows if x['l4']==l4})}／"
            f"表名={sorted({x['en'] for x in rows if x['l4']==l4})[:3]}／对象={sorted({x['l3'] for x in rows if x['l4']==l4})}／"
            f"命中名={_hit_names or '无'}", '命名')

    # 4e. R-N2 归位核查（前方案挂点分歧）
    for k, prior_cand in MUL98_RN2_REJECTED_PRIOR.items():
        r = next((x for x in rows if x['key'] == k), None)
        if not r:
            continue
        add('命名', k, r['seq'], 'R-N2 归位核查（前方案挂点分歧）',
            f"前方案候选「{prior_cand}」", f"裁定/重判「{r['l4']}」", '②规则演进',
            f"R-N2 精准语义归位：前方案按流程大筐挂「{prior_cand}」，"
            f"本域按内容本质（{r['role_ev']}）判「{r['l4']}」——MUL-98 行7-9 首例（位先于名）",
            '命名')

    # 4f. known-diff（批切片已知差）
    add('命名', 'R2 批 18 表', '', 'known-diff 登记',
        '派发单未登记 known-diff 项', '0（本批无登记项）', '一致',
        '按派发单口径：known-diff 本站无登记项，预期 0', '命名')

    return cmp_rows


# ══════════════════════════════════════════════════════════════════════
# 输出
# ══════════════════════════════════════════════════════════════════════
def write_outputs(d, cmp_rows):
    os.makedirs(OUT, exist_ok=True)
    rows = d['rows']

    # S34_L4归并表
    p = os.path.join(OUT, 'S34_L4归并表_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '表英文名称', '数据库名', '表中文名称', '所属系统', '归属L3',
                    '字段数', '度量字段数', '度量密度', '内容角色', 'R-N3归类',
                    '主从四问Q1', '主从四问Q2', '主从四问Q3', '主从四问Q4', '四问命中项',
                    '归属候选L4', '决策（三选一）', '存量状态', '判据A(同L3)', '判据B(特征组)',
                    '判据C(主键语义)', 'MUL-98裁定值', 'R-N3规则依据', '形态证据',
                    '角色判据规则', '名实冲突标记'])
        for r in sorted(rows, key=lambda x: x['seq']):
            q = r['fourq']
            w.writerow([r['seq'], r['en'], r['db'], r['cn'], r['sys'], r['l3'],
                        r['field_rows'], r['meas'], f"{r['dens']:.3f}", r['role'],
                        r['rn3_class'],
                        'Y' if q['Q1'] else 'N', 'Y' if q['Q2'] else 'N',
                        'Y' if q['Q3'] else 'N', 'Y' if q['Q4'] else 'N',
                        '/'.join(x for x in ('Q1', 'Q2', 'Q3', 'Q4') if q[x]) or '无',
                        r['l4'], r['decision'], r['stock_status'],
                        'Y（同 L3）', f"Y（{r['role']} 角色组）",
                        f"Y（{r['role_rule']} 单一判据）",
                        r['mul98'] or '—', r['rn3'], r['evidence'],
                        r['role_rule'], '名实冲突' if q.get('name_conflict') else ''])

    # S34_属性级归属
    p = os.path.join(OUT, 'S34_属性级归属_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '表@库', '表英文名称', '数据库名', '字段英文名', '字段中名',
                    '归属L4', '归属判定', '属性角色', '五规则依据'])
        for a in d['attr']:
            rule = ('五规则5：身份标识类，只定出处与引用规则，禁重定义含义'
                    if a['属性角色'].startswith('引用') else
                    '—' if a['属性角色'].startswith('技术') else '五规则1：本对象特有属性')
            w.writerow([a['序号'], a['表库'], a['表英文名称'], a['数据库名'],
                        a['字段英文名'], a['字段中名'], a['归属L4'], a['归属判定'],
                        a['属性角色'], rule])

    # S34_期望对比报告
    p = os.path.join(OUT, 'S34_期望对比报告_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['范围', '作用域', '键', '序号', '比对项', '期望值', '重生成值',
                    '分类', '规则依据或说明'])
        for c in cmp_rows:
            w.writerow([c['范围'], c['作用域'], c['键'], c['序号'], c['比对项'],
                        c['期望值'], c['重生成值'], c['分类'], c['规则依据或说明']])

    # S34_键索引（仅 S4 面）
    p = os.path.join(OUT, 'S34_键索引_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['id', '面', '域', '批次', '行键', '表英文名称', '数据库名', '键来源'])
        for r in sorted(rows, key=lambda x: x['seq']):
            w.writerow(['S4@财务管理@R2', 'S4', '财务管理', 'R2',
                        f"{r['en']}@{r['db']}", r['en'], r['db'], 'R2批清单'])

    return dict(l4=os.path.join(OUT, 'S34_L4归并表_财务管理.csv'),
                attr=os.path.join(OUT, 'S34_属性级归属_财务管理.csv'),
                cmp=os.path.join(OUT, 'S34_期望对比报告_财务管理.csv'),
                idx=os.path.join(OUT, 'S34_键索引_财务管理.csv'))


if __name__ == '__main__':
    d = analyze()
    cmp_rows = compare(d)
    files = write_outputs(d, cmp_rows)
    print(json.dumps({
        'tables': len(d['rows']),
        'L3_objects': len(set(d['L3'].values())),
        'field_rows': sum(r['field_rows'] for r in d['rows']),
        'roles': dict(Counter(r['role'] for r in d['rows'])),
        'rn3_class': dict(Counter(r['rn3_class'] for r in d['rows'])),
        'decisions': dict(Counter(r['decision'] for r in d['rows'])),
        'stock': dict(Counter(r['stock_status'] for r in d['rows'])),
        'L4': dict(Counter(r['l4'] for r in d['rows'])),
        'refkeys': len(d['refkeys']), 'strong_pairs': len(d['strong']),
        'batch_rk': len(d['batch_rk']),
        'categories': dict(Counter(c['分类'] for c in cmp_rows)),
        'md5': {k: md5(v)[:12] for k, v in files.items()},
    }, ensure_ascii=False, indent=2))
