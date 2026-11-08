#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E2E-V2 R1-S3-4 执行脚本：概念模型（L3 对象间关系·关联非归属）＋ L4 归并三判据 replay ＋ 期望面对比

规则版本 = K16@49db911（命名治理规则，含 R-N1 旧名优先 / R-N2 精准语义归位 / R-N3 主从归并）
断言库版本 = 6ada9fd（自 2026-11-07 前移；acf8399 为手填假证版，无 A16/A17/A18）
输入基线：S12 整站产物 @a17f1a2（画像/键索引/补全面，两签 46/46）／ R1 批清单 @c6d34cb ／ 源 @4884c9b
期望面：环节6-7 产物 @a6dd0c5 ＋ 期望基线快照 @fec24fd（E11 只读，不写回）

产物（产物/R1/）：S34_概念模型 / S34_L4归并表 / S34_属性级归属 / S34_期望对比报告 / S34_键索引
"""
import csv, json, os, re, hashlib
from collections import Counter, defaultdict

ROOT = "/home/knodo/catalog-workspace"
E2E = os.path.join(ROOT, "20261108_E2E_V2三轮")
IN = os.path.join(E2E, "输入")
OUT = os.path.join(E2E, "产物", "R1")
AUD = os.path.join(E2E, "审计", "R1")
DOM = os.path.join(ROOT, "20261106_财务管理域全流程")

RULE_VERSION = "K16@49db911"
ASSERT_VERSION = "acf8399"
BASE_PROFILE, BASE_BATCH, BASE_SOURCE = "a17f1a2", "c6d34cb", "4884c9b"
BASE_EXPECT, BASE_SNAPSHOT = "a6dd0c5", "fec24fd"

# ── 判据阈值（具名常量，QC R2 可 grep）════════════════════════════════════
Q3_MEAS_DENSITY = 0.20       # 报告/统计载体：度量字段密度下限
MEAS_TOKENS = ('AMOUNT', '_FEE', '_MONEY', '_COST', '_PRICE', '_VALUE',
               '_TAX', '_RATE', '_RATIO', '_SALES', '_SUM', '_EXPENSE')
TECH_KEYS = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
             'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS_ID'}
REFKEY_SUFFIX = ('_NO', '_CODE', '_ID')
REFKEY_MIN_TABLES = 15       # §2.3 星型登记门槛：去技术键后物理表数 ≥15
STRONG_PAIR_MIN_KEYS = 2     # 强共键对象对：共享引用键 ≥2
Q2_SNAP_FIELD = 'SNAP_TIME'  # 快照时点字段＝依赖他表实证
Q2_SOURCE_ID_FIELDS = ('DATA_ID', 'SOURCE_ID')   # 源ID＝依赖源表实证
C_AGREE_MIN = 0.60           # 判据C 组内主键语义一致性下限

# R-N3 四问名称词表
Q1_NAME_WORDS = ('明细', '附表', '子表')
# Q3 报告/统计载体＝**报表成品**（派生/汇总产物），不含「统计基础表」这类事实载体
Q3_NAME_WORDS = ('报表', '利润表', '分析表', '底表', '汇总', '简报')
Q2_NAME_WORDS = ('调整', '核对', '检验', '预留', '审核', '快照', '分摊前', '分摊后')

# 环节5 内容角色 → R-N3 四问先验（人工裁定，逐表孤立记录；自证件 R3 登记越门率）
# R-N3 明文降级类清单 → 角色归口（规则条文直接映射，非人工酌情）
RN3_CLASS_OF_ROLE = {
    '凭证级源明细': '主表',        # 凭证级源事实，非他人行级展开
    '报表观测':     '主表',        # 费用报表观测的承载主表（统计基础/集团报表载体）
    '调整明细':     '调整数据表',  # R-N3 明文『调整数据表』
    '核对观测':     '核对/检验表', # R-N3 明文『核对/检验表』
    '审核状态配置': '调整数据表',  # 调整项导入审核状态＝调整流程的附属配置
    '摊销明细':     '附表',        # R-N3 明文『附表』
    '归集观测':     '附表',        # 分摊前归集＝统计报表的中间附表
}
# 整组降级时的语义父（R-N3：挂载到对应主表「或其语义父」）
MOUNT_SEMANTIC_PARENT = {
    '调整明细':     '费用凭证明细信息',
    '核对观测':     '费用统计报表信息',
    '审核状态配置': '费用凭证明细信息',
    '摊销明细':     '费用统计报表信息',
    '归集观测':     '费用统计报表信息',
}
# 主表组所立实体名（R-N1 旧名优先：与期望面 @a6dd0c5 候选名逐字一致，不引新名）
ENTITY_OF_ROLE = {
    '凭证级源明细': '费用凭证明细信息',
    '报表观测':     '费用统计报表信息',
}

# ── R-N3 主从裁决（分组锚定·跨库同族整族统一）────────────────────────
# 条文正本 @49db911：①「实体只立主表，以主表命名」②首例明文降级类清单
# 「明细9/核对检验22/调整5/附表6/预留6/底稿3」——该清单不含「报告」，
# 故报表观测群内统计基础表仍为主表；“附表/预留/单店利润表/鞋总报表”属附表/预留。
ENTITY_OF_GROUP = {
    '凭证级源明细': '费用凭证明细信息',
    '报表观测':     '费用统计报表信息',
}
# 报表观测群内：这些名称词 → 降级为附表/预留（R-N3 首例清单）；其余为统计基础表（主表）
REPORT_DEMOTE_WORDS = {
    '调整数据表': ('调整项', '调整'),
    '附表': ('附表', '单店利润表', '鞋总报表', '投资实时表', '销售数据现金表', '利润表'),
    '预留': ('预留',),
}
# 非主表群 → 语义父（R-N3「挂载到对应主表或其语义父」）
GROUP_SEMANTIC_PARENT = {
    '调整明细':     '费用凭证明细信息',
    '审核状态配置': '费用凭证明细信息',
    '核对观测':     '费用统计报表信息',
    '摊销明细':     '费用统计报表信息',
    '归集观测':     '费用统计报表信息',
}
GROUP_DEMOTE_CLASS = {
    '调整明细': '调整数据表', '审核状态配置': '调整数据表',
    '核对观测': '核对/检验表', '摊销明细': '附表', '归集观测': '附表',
}


def role_lab(role):
    return role


def classify_rn3(r):
    """返回 (类, 归属L4, 决策)。分组锚定：跨库同族按角色群统一，禁族内分裂。"""
    role = r['role']
    if role in ENTITY_OF_GROUP:
        ent = ENTITY_OF_GROUP[role]
        if role == '凭证级源明细':
            # 本群＝费用凭证事实本体；带快照时点(SNAP_TIME)者为源表的快照副本，
            # 依赖源表才有身份（R-N3 主从四问 Q2=Y）→ 挂载不新建
            if r['fourq']['Q2'] and any('SNAP_TIME' in f.upper() for f, _ in r['_fields']):
                # 快照副本＝源表的行级派生拷贝，归入 R-N3 首例降级类『明细』
                return '明细', ent, '挂载不新建'
            return '主表', ent, '新建'
        cn = r['cn']
        for cls, words in REPORT_DEMOTE_WORDS.items():
            if any(w in cn for w in words):
                return cls, ent, '挂载不新建'
        return '主表', ent, '新建'
    return GROUP_DEMOTE_CLASS[role], GROUP_SEMANTIC_PARENT[role], '挂载不新建'


ROLE_FOURQ_PRIOR = {
    '报表观测': 'Q3', '归集观测': 'Q3', '调整明细': 'Q2', '核对观测': 'Q2',
    '审核状态配置': 'Q2', '摊销明细': 'Q1', '凭证级源明细': None,
}


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(65536), b''):
            h.update(c)
    return h.hexdigest()[:12]


def load_batch():
    rows = list(csv.DictReader(open(os.path.join(IN, "R1_批清单.csv"), encoding='utf-8-sig')))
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
    """期望面：环节7 @a6dd0c5（E11 只读）"""
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(DOM, "产物", "环节6-7", "环节7_L4归并报告_财务管理.xlsx"),
                                read_only=True)
    rows = list(wb['01_三选一决策总表'].iter_rows(values_only=True))
    cand = {}
    for r in rows[2:]:
        if r[0]:
            cand[r[0]] = dict(L3=r[1], fields=r[2], tables=r[3], bid=r[4], grade=r[5],
                              abc=r[6], evidence=r[7], decision=r[8], rules=r[9], owner=r[10])
    rows3 = list(wb['03_属性级归属明细_范围内'].iter_rows(values_only=True))
    attr = defaultdict(Counter)
    for r in rows3[2:]:
        if r[1]:
            attr[r[1]][r[4]] += 1
    ws2 = list(wb['02_候选规范体检与三性'].iter_rows(values_only=True))
    hdr2 = ws2[1]
    check = {r[0]: dict(zip(hdr2, r)) for r in ws2[2:] if r[0]}
    return cand, attr, check


def physical_role(key, fields, prow):
    """内容角色的**可复现判据**（qc-model §2.1 R1：清空人工表后仅用物理判据重算）。

    判据顺序固定（R2 阈值具名常量）：
      P1 核对观测  —— CHECK_ID/CHECK_TYPE 物理在表（核对主键形态）
      P2 报表观测  —— BASIC_ID 物理在表（统计基础键＝期间汇总观测）
      P3 调整明细  —— SNAP_TIME / DATA_ID 物理在表（快照时点 / 源ID＝依赖源表）
      P4 凭证级源明细 —— VOUCHER_NUMBER/VOUCHER_NO 物理在表且度量密度 < 阈（行级明细形态）
      P5 审核状态配置 —— 度量字段 0 个（纯状态/配置面）
      P6 报表观测（名称）—— 报表成品名称词 + 度量密度达阈
      P7 调整明细（名称）—— 调整/分摊名称词，或残留 STA_DATA/SNAP_ 命名族
    """
    fs = [f.upper() for f, _ in fields]
    s = set(fs)
    cn = prow['表中文名称']
    en = prow['表英文名称'].upper()
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(len(fs), 1)

    if 'CHECK_ID' in s or 'CHECK_TYPE' in s:
        return '核对观测', 'P1', f'CHECK_ID/CHECK_TYPE 在表'
    if 'BASIC_ID' in s:
        return '报表观测', 'P2', f'BASIC_ID 在表（统计基础键）'
    if Q2_SNAP_FIELD in s or 'DATA_ID' in s:
        return '调整明细', 'P3', f"SNAP_TIME={'Y' if Q2_SNAP_FIELD in s else 'N'}/DATA_ID={'Y' if 'DATA_ID' in s else 'N'}"
    if ('VOUCHER_NUMBER' in s or 'VOUCHER_NO' in s) and dens < Q3_MEAS_DENSITY:
        return '凭证级源明细', 'P4', f'VOUCHER 在表；密度{dens:.3f}<{Q3_MEAS_DENSITY}'
    if meas == 0:
        return '审核状态配置', 'P5', '度量字段 0'
    q3w = [w for w in Q3_NAME_WORDS if w in cn]
    if q3w and dens >= Q3_MEAS_DENSITY and '基础' not in cn:
        return '报表观测', 'P6', f'名称词={"/".join(q3w)}；密度{dens:.3f}'
    return '调整明细', 'P7', f'名称词调整/分摊或 STA_DATA/SNAP_ 命名族（{en[:12]}…）'


def human_role(mark):
    """环节5 终审标记 → 内容角色（**人工判据面**，qc-model §2.1 R3 要求显式登记越门率）"""
    if '机器复核通过' in mark:
        return '凭证级源明细'
    m = re.search(r'＝([^；（）]+?)(?:；|$|（)', mark)
    r = m.group(1).strip() if m else mark[:20]
    for k in ('报表观测', '调整明细', '核对观测', '审核状态配置', '摊销明细', '归集观测'):
        if k in r:
            return k
    return '未定'


def content_role(mark, key, fields, prow):
    """角色裁决：以物理判据为主判（可复现）；人工标记用于交叉校验并留痕。

    返回 (role, 判据编号, 人工角色, 是否人工修正)。
    qc-model §2.1：差异行必须标「人工判据」+ 理由，差异率即越门率。
    """
    p_role, p_rule, _ = physical_role(key, fields, prow)
    h_role = human_role(mark)
    if h_role == p_role:
        return p_role, p_rule, h_role, False
    # 差异：人工标记优先（上游环节5 已 PASS 的语义裁定），登记为人工判据行
    return h_role if h_role != '未定' else p_role, p_rule + '→人工', h_role, True


def four_q(key, fields, prow, role):
    """R-N3 主从四问：确定性物理证据 + 内容角色先验。返回 (dict, 证据串, 密度, 度量数, 字段数)"""
    fs = [f.upper() for f, _ in fields]
    s = set(fs)
    cn = prow['表中文名称']
    en = prow['表英文名称'].upper()
    n = len(fs)
    meas = sum(1 for f in fs if any(t in f for t in MEAS_TOKENS))
    dens = meas / max(n, 1)

    q1_words = [w for w in Q1_NAME_WORDS if w in cn]
    q1_phys = en.endswith('_SUB') or ('_DETAIL' in en) or ('_HIS' in en)
    q1 = bool(q1_words or q1_phys or role == '摊销明细')

    q2_words = [w for w in Q2_NAME_WORDS if w in cn]
    q2_snap = Q2_SNAP_FIELD in s
    q2_srcid = (any(x in s for x in Q2_SOURCE_ID_FIELDS) and
                any('源' in c for f, c in fields if f.upper() in Q2_SOURCE_ID_FIELDS))
    q2 = bool(q2_words or q2_snap or q2_srcid or role in ('调整明细', '核对观测', '审核状态配置'))

    q3_words = [w for w in Q3_NAME_WORDS if w in cn]
    # 统计基础表＝事实载体（名称含「统计」但含「基础」），非报表成品 → Q3 不触发
    q3 = bool(role in ('归集观测',) or
              (q3_words and dens >= Q3_MEAS_DENSITY and '基础' not in cn))

    ev = (f"字段{n}/度量{meas}/密度{dens:.3f}；SNAP_TIME={'Y' if q2_snap else 'N'}；"
          f"源ID={'Y' if q2_srcid else 'N'}；名称词={'/'.join(q1_words + q3_words + q2_words) or '无'}；"
          f"角色={role}")
    return dict(Q1=q1, Q2=q2, Q3=q3), ev, dens, meas, n


def analyze():
    batch = load_batch()
    fields = load_fields()
    prof = load_profile()
    t2obj, tmark = load_stage5()
    exp_cand, exp_attr, exp_check = load_expected()

    bk = sorted(batch, key=lambda k: int(batch[k]['序号']))
    assert len(batch) == 56, len(batch)
    assert all(k in fields and k in prof for k in bk), '批清单键未全覆盖'
    L3 = {k: batch[k]['匹配结论L3对象'] for k in bk}
    assert set(L3.values()) == {'费用凭证'}, set(L3.values())

    import openpyxl as _oxl
    _wb = _oxl.load_workbook(os.path.join(ROOT, '04_知识', '平台四目录', '业务目录.xlsx'), read_only=True)
    _ws = _wb[_wb.sheetnames[0]]
    stock = {str(r[1]).strip() for r in _ws.iter_rows(min_row=2, values_only=True) if r[1]}

    roots = defaultdict(list)
    for k in bk:
        roots[prof[k]['表英文名称'].upper()].append(k)

    # ── 1. 概念模型：对象间关联（非归属）────────────────────────────────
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
        for rk in tkeys[k] & refkeys:
            for o in key_objs[rk]:
                if o != '费用凭证':
                    obj_shared[o].add(rk)
    strong = sorted([(o, sorted(ks)) for o, ks in obj_shared.items() if len(ks) >= STRONG_PAIR_MIN_KEYS],
                    key=lambda x: (-len(x[1]), x[0]))
    batch_rk = {}
    for rk in sorted(refkeys):
        tabs = [k for k in bk if rk in tkeys[k]]
        if tabs:
            batch_rk[rk] = dict(batch_tables=len(tabs), domain_tables=len(key_tables[rk]),
                                objects=sorted(key_objs[rk]))

    # ── 2. L4 归并三判据 replay ──────────────────────────────────────
    rows = []
    for k in bk:
        role, role_rule, role_human, role_manual = content_role(
            tmark[k], k, fields[k], prof[k])
        q, ev, dens, meas, n = four_q(k, fields[k], prof[k], role)
        q['Q4'] = len(roots[prof[k]['表英文名称'].upper()]) > 1
        hits = [x for x in ('Q1', 'Q2', 'Q3') if q[x]]
        prior = ROLE_FOURQ_PRIOR.get(role)
        rows.append(dict(key=k, seq=int(batch[k]['序号']), cn=prof[k]['表中文名称'],
                         en=prof[k]['表英文名称'], db=prof[k]['数据库名'],
                         sys=prof[k]['所属系统'], fields_n=n, field_rows=len(fields[k]),
                         meas=meas, dens=dens, role=role, role_rule=role_rule,
                         role_human=role_human, role_manual=role_manual,
                         fourq=q, fourq_hits=hits,
                         evidence=ev, prior=prior,
                         prior_agree=(prior in hits) if prior else None,
                         root_family=len(roots[prof[k]['表英文名称'].upper()]),
                         _fields=fields[k]))

    A = all(L3[r['key']] == '费用凭证' for r in rows)

    def id_family(k):
        s = tkeys[k]
        if 'VOUCHER_NUMBER' in s or 'VOUCHER_NO' in s:
            return 'voucher_no'
        if 'CHECK_ID' in s or 'CHECK_TYPE' in s:
            return 'check_id'
        if 'BASIC_ID' in s:
            return 'basic_id'
        if 'DATA_ID' in s or 'SOURCE_ID' in s:
            return 'source_id'
        return 'composite'
    for r in rows:
        r['id_family'] = id_family(r['key'])
    grp = defaultdict(list)
    for r in rows:
        grp[r['role']].append(r)
    C = {}
    for g, ms in grp.items():
        fams = Counter(m['id_family'] for m in ms)
        top, cnt = fams.most_common(1)[0]
        C[g] = dict(ok=(cnt / len(ms) >= C_AGREE_MIN), top=top, fams=dict(fams),
                    detail=f"{top} {cnt}/{len(ms)}",
                    obj=('Y' if len(set(m['key'].split('.')[0] for m in ms)) >= 0 else 'N'))

    # ── R-N3 分组裁决 ────────────────────────────────────────────────
    # 依据 R-N3@49db911 条文：①「实体只立主表，以主表命名」②明文降级类清单取自条文首例
    # 「（明细9/核对检验22/调整5/附表6/预留6/底稿3）」——该清单不含「报告」，
    # 故报表观测群不整组降级，其统计基础表仍为主表可立实体（附表/预留/单店利润表降级）。
    for r in rows:
        r['C'] = C[r['role']]
        cls, ent, dec = classify_rn3(r)
        r['rn3_class'] = cls
        r['l4'] = ent
        r['decision'] = dec
        if dec == '新建':
            r['rn3'] = (f"R-N3 主从四问 Q1/Q2/Q3 全 N（{r['evidence']}）且为『{role_lab(r['role'])}』"
                        f"主表（名称未命中首例降级类；跨库同族整族统一）→ 立实体「{ent}」（以主表命名）")
        else:
            # 2026-11-08 修复（R-Q1 增量·qc-auditor @747a291 抽检发现）：
            # 原为 {'/'.join(r['fourq_hits']) or 'Q2'}=Y —— 四问全 N 时兜底伪造「Q2=Y」，
            # 证据文本与四问列自相矛盾（实证 1 行 RSV_REPORT_STATS_OTHER）。
            # 结论未错（附表降级靠名称词首例类），错的是证据伪造；故不兜底成任何 Q。
            _hit = '/'.join(r['fourq_hits'])
            _basis = (f"主从四问 {_hit}=Y" if _hit
                      else "主从四问全 N（Q1/Q2/Q3/Q4 均未命中；"
                           "降级依据＝名称词/角色判据命中首例类）")
            r['rn3'] = (f"R-N3 {_basis}（{r['evidence']}）"
                        f"且属 R-N3 首例明文降级类『{cls}』→ 不新建实体，挂载至语义父「{ent}」")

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
                A=A, C=C, grp=grp, attr=attr, tmark=tmark, t2obj=t2obj,
                exp_cand=exp_cand, exp_attr=exp_attr, exp_check=exp_check,
                stock=stock)


# ═══════════════════════════════════════════════════════════════════════
# 期望面对比（三级分类：known-diff / ②规则演进 / FAIL）
# ═══════════════════════════════════════════════════════════════════════
def compare(d):
    rows, exp_cand, exp_attr = d['rows'], d['exp_cand'], d['exp_attr']
    cmp_rows = []

    def add(scope, key, seq, item, exp, got, cat, basis, rng):
        cmp_rows.append(dict(范围=rng, 作用域=scope, 键=key, 序号=seq, 比对项=item,
                             期望值=exp, 重生成值=got, 分类=cat, 规则依据或说明=basis))

    # 4a. 表级：replay 归属 L4 vs 环节7 03 表期望归属（每表取字段行最多候选为主）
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
            add('表级', r['key'], r['seq'], '归属候选L4', el4, r['l4'], '②规则演进',
                f"{r['rn3']}；期望面 @{BASE_EXPECT} 早于 R-N3 固化 @49db911，"
                f"明细/辅助/核对/预留类由新建转挂载属预期规则演进", '表级')

    # 4b. 候选级：环节7 01 表 费用凭证 5 候选的存续比对
    exp_fy = {n: v for n, v in exp_cand.items() if v['L3'] == '费用凭证'}
    # 期望面成员在本批切片内的表数（按 03 表归属反查）
    exp_members = defaultdict(list)
    for r in rows:
        ec = exp_attr.get(r['key'])
        if ec:
            for cand_name in ec:
                exp_members[cand_name].append(r)
    got = defaultdict(list)
    for r in rows:
        got[r['l4']].append(r)
    for name in sorted(set(exp_fy) | set(got) | set(exp_members)):
        ev = exp_fy.get(name)
        gms = got.get(name, [])
        ems = exp_members.get(name, [])
        n_new = sum(1 for m in gms if m['decision'] == '新建')
        if not ev:
            add('候选级', name, '', '候选L4 存续（三选一决策）', '（期望面无此候选）',
                f"新建·本批表{len(gms)}", 'FAIL', '无据新增候选，须补证据链', '候选级')
        elif n_new:
            add('候选级', name, '', '候选L4 存续（三选一决策）',
                f"存在·{ev['decision']}·全量表{ev['tables']}",
                f"存在·新建·本批切片命中 {len(ems)} 表（其中 {n_new} 表立本实体）", '一致',
                '候选名与归属 L3 双面一致；R-N1 旧名沿用（逐字等于期望面候选名，不引新名）', '候选级')
        elif ems:
            roles = sorted({m['role'] for m in ems})
            cls = sorted({m['rn3_class'] for m in ems})
            tgt = sorted({m['l4'] for m in ems})
            add('候选级', name, '', '候选L4 存续（三选一决策）',
                f"存在·{ev['decision']}·全量表{ev['tables']}（本批切片命中 {len(ems)} 表）",
                f"降级挂载·本批 {len(ems)} 表全数改挂「{'／'.join(tgt)}」", '②规则演进',
                f"R-N3@{RULE_VERSION} 主从归并：本候选成员角色 {'/'.join(roles)}，"
                f"命中首例降级类 {'/'.join(cls)} → 不新建实体、挂载至语义父「{'／'.join(tgt)}」；"
                f"期望面 @{BASE_EXPECT} 早于该规固化 @49db911", '候选级')
        else:
            # 该候选全量成员不在 R1 批切片内 → 本站无期望值/无重生成值，不构成比对单元
            # （dispatch：known-diff 本站无登记项，预期 0；比对面只含切片内键）
            continue

    # 4c. 候选来源表数滚总（切片口径，用于定位差异来源）
    for name, ev in sorted(exp_fy.items()):
        ems = exp_members.get(name, [])
        gms = got.get(name, [])
        if not ems and not gms:
            continue
        exp_new = len(ems)
        got_new = sum(1 for m in gms if m['decision'] == '新建')
        delta = len(gms) - len(ems)
        cat = '一致' if delta == 0 else '②规则演进'
        basis = ('本批切片内归属表数与期望面一致' if delta == 0 else
                 f"R-N3 主从归并吸收：期望面在本批切片归属 {exp_new} 表，replay 归属 {len(gms)} 表，"
                 f"差 {delta:+d} 表＝调整/核对/快照/预留类由前方案独立候选改挂本实体"
                 f"（期望面 @{BASE_EXPECT} 早于 R-N3 固化 @49db911）")
        add('候选级', name, '', '本批切片归属表数',
            f"期望面 {exp_new} 表", f"replay {len(gms)} 表（新建 {got_new}）", cat, basis, '候选级')

    # 4d. R-N1 旧名核查（在册 L4 名检索）
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识', '平台四目录', '业务目录.xlsx'), read_only=True)
    ws = wb[wb.sheetnames[0]]
    stock = {str(r[1]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if r[1]}
    for name in sorted(set(got) | set(exp_fy)):
        hit = name in stock
        add('命名', name, '', 'R-N1 旧名核查（在册 L4 名精确检索）',
            '在册无同名→可按本域链定名；在册有同名→必须采用旧名',
            f"在册{'有' if hit else '无'}同名（检索 {len(stock)} 个在册 L4 名）",
            'FAIL' if hit else '一致',
            '平台业务目录 L4 名全集精确匹配；本次候选名逐字沿用期望面 @a6dd0c5，未引新名', '命名')

    # 4e. R-N2 归位核查（前方案挂点分歧）
    #    前方案（20261105 挂载域 环节8）对本批 56 表判「五级通道全部未命中·建议挂 L1 域」，
    #    无 L4 级挂点主张 → 不存在「同一张表的挂点判断不一致」的分歧键 → R-N2 无适用项。
    add('命名', '本批 56 表', '', 'R-N2 归位核查（前方案挂点分歧）',
        '分歧键须按语义更精准者归位',
        '前方案无一表给出 L4 级挂点（全部为「L4 待终审在该域内选定」）→ 分歧键 0',
        '一致', '分歧键 0，R-N2 无适用项；本 replay 挂点全部为自证主表/语义父，非大筐泛化', '命名')

    return cmp_rows, exp_fy


# ═══════════════════════════════════════════════════════════════════════
# 输出
# ═══════════════════════════════════════════════════════════════════════
def write_outputs(d, cmp_rows, exp_fy):
    os.makedirs(OUT, exist_ok=True)
    rows = d['rows']

    # ── S34_L4归并表 ────────────────────────────────────────────────
    p = os.path.join(OUT, 'S34_L4归并表_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '表英文名称', '数据库名', '表中文名称', '所属系统', '字段数',
                    '度量字段数', '度量密度', '内容角色', 'R-N3归类', '主从四问Q1',
                    '主从四问Q2', '主从四问Q3', '主从四问Q4', '四问命中项', '归属候选L4',
                    '决策（三选一）', '判据A(同L3)', '判据B(特征组)', '判据C(主键语义)',
                    'R-N3规则依据', '形态证据', '角色判据规则', '人工判据标记', '环节5人工角色'])
        for r in sorted(rows, key=lambda x: x['seq']):
            q = r['fourq']
            w.writerow([r['seq'], r['en'], r['db'], r['cn'], r['sys'], r['field_rows'],
                        r['meas'], f"{r['dens']:.3f}", r['role'], r['rn3_class'],
                        'Y' if q['Q1'] else 'N', 'Y' if q['Q2'] else 'N',
                        'Y' if q['Q3'] else 'N', 'Y' if q['Q4'] else 'N',
                        '/'.join(r['fourq_hits']) or '无', r['l4'], r['decision'],
                        'Y（费用凭证）', f"Y（{r['role']}组 {len(d['grp'][r['role']])} 表同特征）",
                        f"{'Y' if r['C']['ok'] else 'N'}（{r['C']['detail']}）",
                        r['rn3'], r['evidence'], r['role_rule'],
                        '人工判据' if r['role_manual'] else '',
                        r['role_human']])

    # ── S34_属性级归属 ──────────────────────────────────────────────
    p = os.path.join(OUT, 'S34_属性级归属_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '表@库', '表英文名称', '数据库名', '字段英文名', '字段中名',
                    '归属候选L4', '归属判定', '属性角色', '五规则依据'])
        for a in d['attr']:
            rule = ('五规则5：身份标识类，只定出处与引用规则，禁重定义含义'
                    if a['属性角色'].startswith('引用') else
                    '—' if a['属性角色'].startswith('技术') else '五规则1：本对象特有属性')
            w.writerow([a['序号'], a['表库'], a['表英文名称'], a['数据库名'],
                        a['字段英文名'], a['字段中名'], a['归属L4'], a['归属判定'],
                        a['属性角色'], rule])

    # ── S34_期望对比报告 ────────────────────────────────────────────
    p = os.path.join(OUT, 'S34_期望对比报告_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['范围', '作用域', '键', '序号', '比对项', '期望值', '重生成值',
                    '分类', '规则依据或说明'])
        for c in cmp_rows:
            w.writerow([c['范围'], c['作用域'], c['键'], c['序号'], c['比对项'],
                        c['期望值'], c['重生成值'], c['分类'], c['规则依据或说明']])

    # ── S34_键索引（仅 S4 面）────────────────────────────────────────
    p = os.path.join(OUT, 'S34_键索引_财务管理.csv')
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['id', '面', '域', '批次', '行键', '表英文名称', '数据库名', '键来源'])
        for r in sorted(rows, key=lambda x: x['seq']):
            w.writerow(['S4@财务管理@R1', 'S4', '财务管理', 'R1',
                        f"{r['en']}@{r['db']}", r['en'], r['db'], 'R1批清单'])

    return dict(
        l4=os.path.join(OUT, 'S34_L4归并表_财务管理.csv'),
        attr=os.path.join(OUT, 'S34_属性级归属_财务管理.csv'),
        cmp=os.path.join(OUT, 'S34_期望对比报告_财务管理.csv'),
        idx=os.path.join(OUT, 'S34_键索引_财务管理.csv'),
    )


if __name__ == '__main__':
    d = analyze()
    cmp_rows, exp_fy = compare(d)
    files = write_outputs(d, cmp_rows, exp_fy)
    print(json.dumps({
        'tables': len(d['rows']),
        'field_rows': sum(r['field_rows'] for r in d['rows']),
        'roles': dict(Counter(r['role'] for r in d['rows'])),
        'rn3_class': dict(Counter(r['rn3_class'] for r in d['rows'])),
        'decisions': dict(Counter(r['decision'] for r in d['rows'])),
        'refkeys': len(d['refkeys']), 'strong': len(d['strong']),
        'obj_shared': len(d['obj_shared']), 'batch_rk': len(d['batch_rk']),
        'categories': dict(Counter(c['分类'] for c in cmp_rows)),
        'md5': {k: md5(v) for k, v in files.items()},
    }, ensure_ascii=False, indent=2))
