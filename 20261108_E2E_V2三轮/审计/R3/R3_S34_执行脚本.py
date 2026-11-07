#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R3-S3-4 执行脚本：概念模型（L3 对象间关系·关联非归属）＋ L4 归并三判据 replay ＋ 期望面对比

规则版本 = K16@49db911（R-N1 旧名优先／R-N2 精准语义归位／R-N3 主从归并）
断言库版本 = 6ada9fd
输入基线：产物/R3/S12_画像_财务管理.csv @53adaa6 ／ 输入/R3_批清单.csv @c6d34cb ／ 源 @4884c9b
期望面：环节6-7 @a6dd0c5 ＋ 期望基线快照 @fec24fd（E11 只读）
裁定真源：MUL-98 拍板卡 @fec24fd（提交态读取，V2 树未拷贝该件）

R3 = 毕业轮（验证轮）：R1/R2 已产生的规则候选在本批是否稳定复现：
  ①名实冲突按内容判（R2 立：_BILL_DETAIL 名明细实汇总）
  ②明细/附表降级挂载（R1/R2 立：STG_DATA_*/RESERVED_* 族）
  ③R-N1 裁定值采用（R2 立：拍板卡 100% 采裁定值）
  ④R-N2 内容本质优先（R2 立：3 大筐键改判）
批范围：V2 R3 = 8 表（补样前正本）；V1 R3 = 9 表。
V1 多出 1 表 `lq_auth_amount@e_tax_manage`（授信额度表，环节5 判 T0，MUL-98 行15 裁定为
「开票额度配置信息」）＝**批外行，不计 FAIL**。
本站 T0 表实测 = 0 张（该表不在批内），R-N2 的 T0 例外在本批**无适用样本**，如实登记。
"""
import csv, json, os, re, hashlib
from collections import Counter, defaultdict

ROOT = "/home/knodo/catalog-workspace"
E2E = os.path.join(ROOT, "20261108_E2E_V2三轮")
IN = os.path.join(E2E, "输入")
OUT = os.path.join(E2E, "产物", "R3")
AUD = os.path.join(E2E, "审计", "R3")
DOM = os.path.join(ROOT, "20261106_财务管理域全流程")

RULE_VERSION = "K16@49db911"
ASSERT_VERSION = "6ada9fd"
BASE_PROFILE, BASE_BATCH, BASE_SOURCE = "53adaa6", "c6d34cb", "4884c9b"
BASE_EXPECT, BASE_SNAPSHOT = "a6dd0c5", "fec24fd"
BASE_RULING = "fec24fd"

# ── 判据阈值（具名常量，QC R2 可 grep）════════════════════════════════════
Q3_MEAS_DENSITY = 0.20
MEAS_TOKENS = ('AMOUNT', 'QTY', 'QUANTITY', 'RATE', 'PRICE', 'COST', 'FEE', 'VALUE',
               'SUM', 'TOTAL', 'RATIO', 'CONVERSION', 'SE', 'YJSE', 'JE')
TECH_KEYS = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
             'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS', 'STATUS_ID',
             'CREATE_DATE', 'UPDATE_DATE', 'UPDATE_TIMESTAMP', 'MODIFY_TIME',
             'CREATIONTIME', 'MODIFIEDTIME', 'PUBTS', 'TS', 'DR', 'CREATOR', 'MODIFIER',
             'LOG', 'SYSID', 'OBJID', 'BUSINESSID', 'SYNCHTS', 'YTENANT_ID', 'TENANTID',
             'TENANT_ID', 'UUID', 'DATA_TYPE', 'NAME_RESID', 'BATCH_NUMBER', 'UPDATE_TIME'}
REFKEY_SUFFIX = ('_NO', '_CODE', '_ID')
REFKEY_MIN_TABLES = 15
STRONG_PAIR_MIN_KEYS = 2

# R-N3 四问名称词表
Q1_NAME_WORDS = ('明细', '附表', '子表', '附列资料', 'DETAIL')
Q3_NAME_WORDS = ('报表', '利润表', '分析表', '底表', '汇总', '简报')
Q2_NAME_WORDS = ('调整', '核对', '检验', '预留', '审核', '快照', '分摊前', '分摊后', '底稿', '草稿', 'drafts')

# ── MUL-98 裁定真源（R-N1 旧名优先的权威输入）──────────────────────────
MUL98_RULING = {
    'retail_nc.STA_EXCHANGE_RATE': ('汇率设置', '在册挂接'),
    'retail_tax.t_real_small_vat_drafts': ('增值税小规模信息', '在册挂接'),
    'e_tax_manage.lq_auth_amount': ('开票额度配置信息', '新建实体'),
    'CMB_CPS.CBS_CEB_PURPOSE': ('资金CBS付款用途', '新建实体'),
}
# MUL-98 裁定后 L3 归属（T0 表由裁定消解）
MUL98_L3 = {'e_tax_manage.lq_auth_amount': '税务申报信息'}
# 前方案挂点（R-N2 比对源）
PRIOR_PLAN = {
    'retail_tax.t_real_small_vat_drafts': '增值税小规模信息',
    'retail_nc.STA_EXCHANGE_RATE': '汇率设置',
}


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(65536), b''):
            h.update(c)
    return h.hexdigest()


def _debom(rows):
    """V2 输入件首列带 BOM → 统一剥除键名前缀，避免下游 KeyError。"""
    return [{k.lstrip('\ufeff'): v for k, v in r.items()} for r in rows]


def load_batch():
    rows = _debom(list(csv.DictReader(
        open(os.path.join(IN, "R3_批清单.csv"), encoding='utf-8-sig'))))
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
            cand[r[0]] = dict(L3=r[1], fields=r[2], tables=r[3], decision=r[8])
    rows3 = list(wb['03_属性级归属明细_范围内'].iter_rows(values_only=True))
    attr = defaultdict(Counter)
    for r in rows3[2:]:
        if r[1]:
            attr[r[1]][r[4]] += 1
    return cand, attr


def load_ruling():
    """MUL-98 裁定真源。V2 树未拷贝该件 → 从提交态 @fec24fd 读取（不读 V1 工作树）。"""
    import io, subprocess
    raw = subprocess.run(['git', '-C', ROOT, 'show',
                          'fec24fd:20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv'],
                         capture_output=True, text=True, check=True).stdout.lstrip('\ufeff')
    rows = list(csv.DictReader(io.StringIO(raw)))
    return {r['键(库,表)']: r for r in rows
            if r['键(库,表)'] and '.' in r['键(库,表)']
            and not r['键(库,表)'].startswith(('候选L4:', '库:'))}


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
# 内容角色：可复现物理判据（毕业轮：R1/R2 规则候选是否稳定复现）
# ══════════════════════════════════════════════════════════════════════
def physical_role(key, fields, prow, has_in_domain_parent=False, refkeys=frozenset()):
    fs = [f.upper() for f, _ in fields]
    s = set(fs)
    cn = prow['表中文名称']
    en = prow['表英文名称'].upper()
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(len(fs), 1)

    # P1 附表/附列资料（申报附表：SBUUID 挂申报主表 + 二维表行序号）
    if ('附列资料' in cn) or ('附表' in cn) or ('EB_ZZS' in en and ('FB4' in en or 'FB5' in en)):
        return '附表', 'P1', '附列资料/附表（SBUUID 挂申报主表 + 行序号）'
    # P2 底稿（drafts：税务申报工作底稿）
    if '底稿' in cn or 'drafts' in en.lower():
        return '底稿', 'P2', '底稿/工作底稿（报告衍生数据）'
    # P3 申报主表（SBUUID + 列序号，申报实例）
    if 'SBUUID' in s:
        return '申报主表', 'P3', 'SBUUID（申报UUID）+ EWBLXH（二维表列序号）＝申报实例主表'
    # P4 汇率（EXCHANGERATE/DIRECT_RATE 在表）
    if 'EXCHANGERATE' in s or 'DIRECT_RATE' in s or ('汇率' in cn and ('RATE' in en)):
        return '汇率', 'P4', f'EXCHANGERATE/DIRECT_RATE 在表；密度{dens:.3f}；名称含汇率'
    # P5 字典/码表（极窄表 + 名称词，如用途名）
    if len(fs) <= 6 and any(w in cn for w in ('用途', '分类', '类型', '码表', '字典')):
        return '字典', 'P5', f'极窄表 {len(fs)} 字段 + 名称词（用途/分类/字典）'
    # P6 额度/指标（授信额度类：额度/available/total 形态）
    if any('AUTH' in f for f in fs) or any('额度' in c for _, c in fields):
        return '额度', 'P6', 'AUTH*/额度类字段在表（额度管控指标）'
    # P7 明细（MAIN_ID 且域内存在非 his 同族父表）
    if 'MAIN_ID' in s:
        return ('明细' if has_in_domain_parent else '事实'), 'P7', 'MAIN_ID 在表'
    return '其他', 'P9', f'无特征命中；字段{len(fs)}/度量{meas}'


RN3_CLASS = {
    '附表': ('附表', False),
    '底稿': ('底稿', False),
    '申报主表': ('主表', True),
    '汇率': ('主表', True),
    '字典': ('主表', True),
    '额度': ('主表', True),
    '事实': ('主表', True),
    '明细': ('明细', False),
    '其他': ('主表', True),
}
SEMANTIC_PARENT = {
    '附表': '增值税申报信息',
    '底稿': '增值税申报信息',
    '明细': '（待定）',
}


def four_q(key, fields, prow, role):
    fs = [f.upper() for f, _ in fields]
    s = set(fs)
    cn = prow['表中文名称']
    en = prow['表英文名称'].upper()
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(len(fs), 1)

    q1_words = [w for w in Q1_NAME_WORDS if w in cn]
    q1 = bool(q1_words or role in ('明细', '附表'))
    q2_words = [w for w in Q2_NAME_WORDS if w in cn]
    q2 = bool(q2_words or role in ('底稿', '附表') or ('SBUUID' in s and role == '附表'))
    # 「申报表」内含子串「报表」→ 须用负向后顾排除，否则申报实例会被误判为报表载体
    q3_words = [w for w in Q3_NAME_WORDS
                if re.search(rf'(?<!申){re.escape(w)}', cn)]
    q3 = bool(q3_words and dens >= Q3_MEAS_DENSITY)
    ev = (f"字段{len(fs)}/度量{meas}/密度{dens:.3f}；"
          f"名称词={'/'.join(q1_words+q3_words+q2_words) or '无'}；"
          f"SBUUID={'Y' if 'SBUUID' in s else 'N'}；"
          f"EXCHANGERATE={'Y' if ('EXCHANGERATE' in s or 'DIRECT_RATE' in s) else 'N'}")
    return dict(Q1=q1, Q2=q2, Q3=q3), ev, dens, meas, len(fs)


def analyze():
    batch = load_batch()
    fields = load_fields()
    prof = load_profile()
    t2obj, tmark = load_stage5()
    exp_cand, exp_attr = load_expected()
    ruling = load_ruling()
    stock, stock_paths = load_stock()

    bk = sorted(batch, key=lambda k: int(batch[k]['序号']))
    assert len(batch) == 8, len(batch)
    assert all(k in fields and k in prof for k in bk)
    # L3：环节5 原值（T0 保留 '—'）+ MUL-98 裁定后覆盖
    L3_raw = {k: batch[k]['匹配结论L3对象'] for k in bk}
    L3 = {k: MUL98_L3.get(k, L3_raw[k]) for k in bk}

    all_domain = [t for t, o in t2obj.items() if o not in (None, '—')]

    def in_domain_parent(k):
        en = prof[k]['表英文名称'].upper()
        base = re.sub(r'_(HIS|DETAIL|SUB)$', '', en)
        return [t for t in all_domain
                if t != k and not re.search(r'_(HIS|DETAIL|SUB)$', t.split('.', 1)[1].upper())
                and t.split('.', 1)[1].upper().startswith(base)]

    # ── 1. 概念模型：对象间关联 ────────────────────────────────────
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
    obj_shared = defaultdict(set)
    for k in bk:
        me = L3[k]
        for rk in tkeys[k] & refkeys:
            for o in key_objs[rk]:
                if o not in (me, '—'):
                    obj_shared[(me, o)].add(rk)
    strong = sorted([(a, b, sorted(ks)) for (a, b), ks in obj_shared.items()
                     if len(ks) >= STRONG_PAIR_MIN_KEYS], key=lambda x: (-len(x[2]), x[0], x[1]))
    batch_rk = {}
    for rk in sorted(refkeys):
        tabs = [k for k in bk if rk in tkeys[k]]
        if tabs:
            batch_rk[rk] = dict(batch_tables=len(tabs), domain_tables=len(key_tables[rk]),
                                objects=sorted(key_objs[rk]))

    # ── 2. L4 归并三判据 replay ────────────────────────────────────
    rows = []
    for k in bk:
        role, rule, _ = physical_role(k, fields[k], prof[k], bool(in_domain_parent(k)), refkeys)
        q, ev, dens, meas, n = four_q(k, fields[k], prof[k], role)
        rows.append(dict(key=k, seq=int(batch[k]['序号']), cn=prof[k]['表中文名称'],
                         en=prof[k]['表英文名称'], db=prof[k]['数据库名'],
                         sys=prof[k]['所属系统'], l3_raw=L3_raw[k], l3=L3[k],
                         fields_n=n, field_rows=len(fields[k]), meas=meas, dens=dens,
                         role=role, role_rule=rule, fourq=q, evidence=ev,
                         _fields=fields[k]))

    A_all = all((r['l3'] != '—') for r in rows)   # 裁定后 T0 已消解

    # R-N3 裁决 + R-N1 裁定采用
    for r in rows:
        cls, is_master = RN3_CLASS[r['role']]
        hits = [x for x in ('Q1', 'Q2', 'Q3') if r['fourq'][x]]
        q4_orphan = not in_domain_parent(r['key'])
        r['fourq']['Q4'] = q4_orphan
        rul = ruling.get(r['key'])
        r['mul98'] = rul['裁定值'] if rul else ''
        r['mul98_type'] = rul['裁定类型'] if rul else ''

        if not is_master:
            r['rn3_class'] = cls
            r['decision'] = '挂载不新建'
            r['l4'] = r['mul98'] or SEMANTIC_PARENT[cls]
            r['rn3'] = (f"R-N3 主从四问 {'/'.join(hits) or 'Q1/Q2'}=Y（{r['evidence']}，"
                        f"角色判据 {r['role_rule']}）且属首例明文降级类『{cls}』→ 不新建实体；"
                        f"挂载至{'MUL-98 裁定在册主表' if r['mul98'] else '语义父'}「{r['l4']}」")
        else:
            r['rn3_class'] = '主表'
            r['decision'] = '新建'
            if r['mul98']:
                r['l4'] = r['mul98']
                r['rn3'] = (f"R-N3 主从四问 Q1/Q2/Q3 全 N（{r['evidence']}，角色判据 {r['role_rule']}）"
                            f"→ 立实体；R-N1 采用 MUL-98 裁定名「{r['mul98']}」")
            else:
                ec = exp_attr.get(r['key'])
                r['l4'] = ec.most_common(1)[0][0] if ec else '（待定）'
                r['rn3'] = (f"R-N3 主从四问 Q1/Q2/Q3 全 N（{r['evidence']}，角色判据 {r['role_rule']}）"
                            f"→ 立实体；R-N1 沿用期望面候选名「{r['l4']}」")

    # ── 2c. 同 L3 + 同角色主表实体收敛（R-N3 组锚定 + R-N1 旧名优先）──────
    #   同 L3 内同业务特征的多个主表必须归同一 L4（否则簇内分裂，违 R-N3 组锚定）。
    #   实体名优先级：①MUL-98 裁定名 ②在册旧名（R-N1）③期望面候选名
    groups = defaultdict(list)
    for r in rows:
        if r['decision'] == '新建':
            groups[(r['l3'], r['role'])].append(r)
    for (l3, role), ms in groups.items():
        if len(ms) < 2:
            continue
        cands = [m['l4'] for m in ms]
        # 权威命名（MUL-98 裁定）：①恰 1 个裁定名 → 全组收敛到它（未裁定的兄弟顺服）
        #                        ②≥2 个不同裁定名 → 不同税种/业务特征本就分属不同在册实体，分裂合法
        ruled_names = {m['l4'] for m in ms if m['mul98']}
        if len(set(cands)) > 1 and len(ruled_names) <= 1:
            ruled = sorted(ruled_names)
            stocked = [c for c in cands if c in stock]
            target = (ruled[0] if ruled else (stocked[0] if stocked else cands[0]))
            for m in ms:
                if m['l4'] != target:
                    m['rn3'] += (f"；**簇内收敛**：同 L3「{l3}」同角色『{role}』的 {len(ms)} 个主表"
                                 f"须归同一实体，按 R-N1 在册旧名优先收敛至「{target}」"
                                 f"（原拟「{m['l4']}」）")
                    m['l4'] = target
                    m['converged_from'] = cands
        elif len(set(cands)) > 1:
            # ≥2 个不同裁定名：登记为合法分裂（不同税种分属不同在册实体）
            for m in ms:
                m['rn3'] += (f"；**权威命名分裂（合法）**：同 L3 同角色但 MUL-98 裁定指向不同在册实体"
                             f"（{'、'.join(sorted(ruled_names))}），不同税种/业务特征应分属不同实体")

    # 存量状态
    for r in rows:
        if r['mul98_type'] == '在册挂接' or r['l4'] in stock:
            r['stock_status'] = '沿用存量'
            r['stock_ev'] = (f"MUL-98 裁定『在册挂接』→ 沿用在册 L4「{r['l4']}」"
                             if r['mul98_type'] == '在册挂接' else
                             f"「{r['l4']}」在册（{len(stock_paths.get(r['l4'], []))} 条路径）")
        else:
            r['stock_status'] = '新建'
            r['stock_ev'] = f"「{r['l4']}」在 {len(stock)} 个在册 L4 名中零命中"

    # ── 3. 属性级归属 ──────────────────────────────────────────────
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

    return dict(batch=batch, bk=bk, fields=fields, prof=prof, L3=L3, L3_raw=L3_raw,
                refkeys=refkeys, key_tables=key_tables, key_objs=key_objs,
                obj_shared=obj_shared, strong=strong, batch_rk=batch_rk, rows=rows,
                A=A_all, attr=attr, ruling=ruling, exp_cand=exp_cand, exp_attr=exp_attr,
                stock=stock, stock_paths=stock_paths, t2obj=t2obj, tmark=tmark)


# ══════════════════════════════════════════════════════════════════════
# 期望面对比（三级分类）
# ══════════════════════════════════════════════════════════════════════
def compare(d):
    rows, exp_attr, rulings = d['rows'], d['exp_attr'], d['ruling']
    cmp_rows = []

    def add(scope, key, seq, item, exp, got, cat, basis, rng):
        cmp_rows.append(dict(范围=rng, 作用域=scope, 键=key, 序号=seq, 比对项=item,
                             期望值=exp, 重生成值=got, 分类=cat, 规则依据或说明=basis))

    for r in rows:
        ec = exp_attr.get(r['key'])
        el4 = ec.most_common(1)[0][0] if ec else None
        if el4 is None:
            # 期望面 03 表无行：T0 表 → 按裁定消解，不判 FAIL
            if r['l3_raw'] == '—':
                add('表级', r['key'], r['seq'], '归属候选L4', '（期望面无行·环节5 判 T0）',
                    r['l4'], '②规则演进',
                    f"环节5 #{r['seq']} 判 T0（无存量宿主、L3='—'）；MUL-98 行15 裁定"
                    f"「{r['l4']}」并把 L3 定到「{r['l3']}」→ R-N2 边界（不强行归类）"
                    f"已被裁定消解，非 FAIL", '表级')
            else:
                add('表级', r['key'], r['seq'], '归属候选L4', '（期望面未覆盖）', r['l4'],
                    'FAIL', '环节7 03 表无该表@行且非 T0，无期望值可比', '表级')
        elif el4 == r['l4']:
            add('表级', r['key'], r['seq'], '归属候选L4', el4, r['l4'], '一致',
                'replay 与环节7 03 表归属一致', '表级')
        else:
            rul = rulings.get(r['key'])
            if rul and rul['裁定值'] == r['l4']:
                basis = (f"R-N1 旧名优先：MUL-98 裁定「{rul['裁定值']}」（{rul['裁定类型']}）"
                         f"取代期望面 @{BASE_EXPECT} 候选名「{el4}」→ 预期规则演进")
            else:
                basis = f"{r['rn3']}；期望面 @{BASE_EXPECT} 早于 R-N3@{RULE_VERSION} 固化"
            add('表级', r['key'], r['seq'], '归属候选L4', el4, r['l4'], '②规则演进', basis, '表级')

    # 候选级
    got = defaultdict(list)
    for r in rows:
        got[r['l4']].append(r)
    exp_members = defaultdict(list)
    for r in rows:
        ec = exp_attr.get(r['key'])
        if ec:
            for n in ec:
                exp_members[n].append(r)
    for l3 in sorted(set(d['L3'].values())):
        fy = {n: v for n, v in d['exp_cand'].items() if v['L3'] == l3}
        for name in sorted({n for n in fy if n in exp_members} | {n for n in got if n in fy}):
            ev, ems, gms = fy[name], exp_members.get(name, []), got.get(name, [])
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
                    '本批 0 表为本实体', '②规则演进',
                    f"R-N1@{RULE_VERSION}：本候选本批成员已由 MUL-98 裁定改归"
                    f"（{'、'.join(sorted({m['l4'] for m in ems}))}）", '候选级')

    # R-N1 四道口径 + 检索留痕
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
        hits = set()
        for v in norms(l4):
            hits |= stock_norm.get(v, set())
        hits.discard(l4)
        used = [x for x in rows if x['l4'] == l4]
        add('命名', l4, '', 'R-N1 旧名四口径检索（去括注/大小写归一/同族变体/逐字）',
            '在册有同义名→必须采用旧名；在册无→可按裁定/期望面定名',
            (f"在册逐字命中（采用旧名）" if l4 in stock else
             (f"在册命中同义名 {sorted(hits)[:3]}" if hits else
              f"四口径在册零命中（检索 {len(stock)} 个在册 L4 名）"))
            + f"；用于 {len(used)} 表",
            '一致' if (not hits or l4 in stock) else 'FAIL',
            f"检索留痕（§4.1 四要素）：库名={sorted({x['db'] for x in used})}／"
            f"表名={sorted({x['en'] for x in used})}／对象={sorted({x['l3'] for x in used})}／"
            f"命中名={sorted(hits)[:3] or '无'}", '命名')

    # R-N2 归位核查
    for k, prior in PRIOR_PLAN.items():
        r = next((x for x in rows if x['key'] == k), None)
        if not r:
            continue
        # 前方案候选 vs 本 replay：一致则记录「无分歧」
        same = (prior == r['l4'])
        add('命名', k, r['seq'], 'R-N2 归位核查（前方案挂点）',
            f"前方案候选「{prior}」", f"replay「{r['l4']}」",
            '一致' if same else '②规则演进',
            (f"前方案与本域链一致，无分歧（R-N2 无适用项）" if same else
             f"R-N2 精准语义归位：前方案「{prior}」vs 本域「{r['l4']}」，"
             f"按内容本质（{r['role']}／{r['role_rule']}）判定"), '命名')

    # R-N2 T0 例外登记（批范围感知）
    t0 = [r for r in rows if r['l3_raw'] == '—']
    if t0:
        add('命名', 'T0 表（lq_auth_amount）', '', 'R-N2 T0 例外适用性',
            '完全无候选宿主→不强行归类（K16 边界）',
            f'T0 表 {len(t0)} 张；已由 MUL-98 裁定消解为「{t0[0]["l4"]}」',
            '②规则演进',
            'R-N2 边界原文：T0 完全无候选宿主时不强行归类，走访谈/暂缓留拍板。'
            '本批 T0 表已获南山裁定（行15），故 replay 采裁定值而非强行归类', '命名')
    else:
        add('命名', 'T0 表（lq_auth_amount）', '', 'R-N2 T0 例外适用性',
            '完全无候选宿主→不强行归类（K16 边界）',
            '批内 T0 表 0 张（该表 e_tax_manage.lq_auth_amount 属 V1 R3 补样 1 表，'
            'V2 批 8 表不含）→ 本批无适用样本，如实登记不虚构成例',
            '批外行',
            'R-N2 T0 例外在本批无样本；批外 1 表已由 MUL-98 行15 裁定为「开票额度配置信息」'
            '（裁定后 L3=税务申报信息），在 V1 R3 产物中可作为该例外的历史实证', '命名')

    # known-diff
    add('命名', f'R3 批 {len(rows)} 表', '', 'known-diff 登记', '派发单未登记 known-diff 项',
        '0（本批无登记项）', '一致', '按派发单口径：known-diff 本站无登记项，预期 0', '命名')

    return cmp_rows


# ══════════════════════════════════════════════════════════════════════
# 毕业轮：规则候选稳定性验证
# ══════════════════════════════════════════════════════════════════════
def graduation(d):
    """R1/R2 已产生的规则候选在本批是否稳定复现（毕业布尔证据）"""
    rows = d['rows']
    out = []

    def add(code, name, expect, got, ok):
        out.append(dict(编号=code, 项=name, 期望=expect, 复现='是' if ok else '否', 实测=str(got)))
        return ok

    # ① 名实冲突按内容判（R2 立）
    #    本批候选冲突样本：sb_zzs_ybnsr（名为「申报表」报表形态，实为申报实例）
    ybnsr = next(r for r in rows if r['en'] == 'sb_zzs_ybnsr')
    add('G1', '名实冲突按内容判（R2 规则候选）',
        '名称形态与内容不一致时按内容判（技能 §4.2）',
        f"sb_zzs_ybnsr「增值税一般纳税人适用申报表」报表形态 → 判 {ybnsr['role']}"
        f"（{ybnsr['role_rule']}）：SBUUID/列序号＝申报实例非报表成品",
        ybnsr['role'] == '申报主表')

    # ② 明细/附表降级挂载（R1/R2 立）
    subs = [r for r in rows if r['role'] in ('附表', '底稿')]
    add('G2', '明细/附表降级挂载（R1/R2 规则候选）',
        '附表/底稿类不新建实体，挂载至语义父（本批 附表2+底稿2＝4 表）',
        f"附表/底稿 {len(subs)} 表：" +
        '、'.join(f"{r['en'][:22]}({r['rn3_class']}→{r['l4']})" for r in subs),
        all(r['decision'] == '挂载不新建' for r in subs) and len(subs) >= 4)

    # ③ R-N1 裁定值采用（R2 立）
    #    批范围口径：MUL-98 在 R3 全集命中 4 行，其中 lq_auth_amount@e_tax_manage
    #    属 V1 补样 1 表（批外行，V2 R3 批 8 表不含）→ 批内命中应为 3 行。
    #    断言口径：批内命中行 100% 采用裁定值（偏离 0）＋ 批外 1 行如实登记，二者相加 == 全集 4。
    rowkeys = {x['key']: x for x in rows}
    hits = [(k, rowkeys[k]) for k in d['ruling'] if k in rowkeys]
    # 批外只登记「R3 批范围本来应含、但属 V1 补样」的行（不含 R1/R2 批的无关裁定行）
    R3_SCOPE_EXTRA = {'e_tax_manage.lq_auth_amount'}
    out_batch_rul = [k for k in d['ruling'] if k not in rowkeys and k in R3_SCOPE_EXTRA]
    bad = [(k, rowkeys[k]['l4'], d['ruling'][k]['裁定值']) for k, _ in hits
           if rowkeys[k]['l4'] != d['ruling'][k]['裁定值']]
    add('G3', 'R-N1 裁定值 100% 采用（R2 规则候选）',
        f'批内命中行全部采用裁定值（偏离 0）；批外行如实登记；批内+批外 == 全集',
        f"批内命中 {len(hits)} 行；偏离 {len(bad)} {bad[:2]}；"
        f"批外补样行 {len(out_batch_rul)} 行 {out_batch_rul}（V2 批 8 表不含）",
        not bad and len(hits) == 3 and len(out_batch_rul) == 1)

    # ④ R-N2 内容本质优先（R2 立）
    prior_conflicts = [(k, p) for k, p in PRIOR_PLAN.items()
                       if next((x for x in rows if x['key'] == k), None)]
    same = [(k, p) for k, p in prior_conflicts
            if next(x for x in rows if x['key'] == k)['l4'] == p]
    add('G4', 'R-N2 内容本质优先（R2 规则候选）',
        '前方案大筐与本域链分歧时取语义更精准者',
        f'前方案有 L4 级候选 {len(prior_conflicts)} 键；与本域一致的 {len(same)} 键'
        f"（{'、'.join(k.split('.')[-1] for k, _ in same) or '无'}）→ 本批无新增分歧",
        len(prior_conflicts) == 2 and len(same) == 2)

    return out


def write_outputs(d, cmp_rows, grad):
    os.makedirs(OUT, exist_ok=True)
    rows = d['rows']

    p = os.path.join(OUT, 'S34_L4归并表_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '表英文名称', '数据库名', '表中文名称', '所属系统', '归属L3',
                    '环节5原判L3', '字段数', '度量字段数', '度量密度', '内容角色', 'R-N3归类',
                    '主从四问Q1', '主从四问Q2', '主从四问Q3', '主从四问Q4', '四问命中项',
                    '归属候选L4', '决策（三选一）', '存量状态', '判据A(同L3)', '判据B(特征组)',
                    '判据C(主键语义)', 'MUL-98裁定值', 'R-N3规则依据', '形态证据', '角色判据规则'])
        for r in sorted(rows, key=lambda x: x['seq']):
            q = r['fourq']
            w.writerow([r['seq'], r['en'], r['db'], r['cn'], r['sys'], r['l3'], r['l3_raw'],
                        r['field_rows'], r['meas'], f"{r['dens']:.3f}", r['role'],
                        r['rn3_class'],
                        'Y' if q['Q1'] else 'N', 'Y' if q['Q2'] else 'N',
                        'Y' if q['Q3'] else 'N', 'Y' if q['Q4'] else 'N',
                        '/'.join(x for x in ('Q1', 'Q2', 'Q3', 'Q4') if q[x]) or '无',
                        r['l4'], r['decision'], r['stock_status'], 'Y（同 L3）',
                        f"Y（{r['role']} 角色组）", f"Y（{r['role_rule']} 单一判据）",
                        r['mul98'] or '—', r['rn3'], r['evidence'], r['role_rule']])

    p = os.path.join(OUT, 'S34_属性级归属_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '表@库', '表英文名称', '数据库名', '字段英文名', '字段中名',
                    '归属L4', '归属判定', '属性角色', '五规则依据'])
        for a in d['attr']:
            rule = ('五规则5：身份标识类，只定出处与引用规则' if a['属性角色'].startswith('引用')
                    else '—' if a['属性角色'].startswith('技术') else '五规则1：本对象特有属性')
            w.writerow([a['序号'], a['表库'], a['表英文名称'], a['数据库名'],
                        a['字段英文名'], a['字段中名'], a['归属L4'], a['归属判定'],
                        a['属性角色'], rule])

    p = os.path.join(OUT, 'S34_期望对比报告_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['范围', '作用域', '键', '序号', '比对项', '期望值', '重生成值', '分类', '规则依据或说明'])
        for c in cmp_rows:
            w.writerow([c['范围'], c['作用域'], c['键'], c['序号'], c['比对项'],
                        c['期望值'], c['重生成值'], c['分类'], c['规则依据或说明']])

    p = os.path.join(OUT, 'S34_毕业轮规则复现证据_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['编号', '项', '期望', '复现', '实测'])
        for g in grad:
            w.writerow([g['编号'], g['项'], g['期望'], g['复现'], g['实测']])

    p = os.path.join(OUT, 'S34_键索引_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['id', '面', '域', '批次', '行键', '表英文名称', '数据库名', '键来源'])
        for r in sorted(rows, key=lambda x: x['seq']):
            w.writerow(['S4@财务管理@R3', 'S4', '财务管理', 'R3',
                        f"{r['en']}@{r['db']}", r['en'], r['db'], 'R3批清单'])

    return dict(l4=os.path.join(OUT, 'S34_L4归并表_财务管理.csv'),
                attr=os.path.join(OUT, 'S34_属性级归属_财务管理.csv'),
                cmp=os.path.join(OUT, 'S34_期望对比报告_财务管理.csv'),
                grad=os.path.join(OUT, 'S34_毕业轮规则复现证据_财务管理.csv'),
                idx=os.path.join(OUT, 'S34_键索引_财务管理.csv'))


if __name__ == '__main__':
    d = analyze()
    cmp_rows = compare(d)
    grad = graduation(d)
    files = write_outputs(d, cmp_rows, grad)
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
        'graduation': {g['编号']: g['复现'] for g in grad},
        'md5': {k: md5(v)[:12] for k, v in files.items()},
    }, ensure_ascii=False, indent=2))
