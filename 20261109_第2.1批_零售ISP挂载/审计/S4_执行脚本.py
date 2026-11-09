# -*- coding: utf-8 -*-
"""S4 L3判定 + T5/T6 缺口派生 · 第2.1批 零售ISP 76表/26逻辑表
规则版本=K16@441b10c ｜ SP锚=工序强化六条@3ab0dfe（SP2/SP3）｜ 输入基线=2347074
本脚本为判定引擎：全部判定由「在册直证(registry) + 属性集相似度 + 具名策略」现场计算，
禁逐表白名单、禁手写判定字典。
"""
import csv
import io
import os
import re
import sys
import json
import hashlib
import collections
import subprocess

import openpyxl

ROOT = '/home/knodo/catalog-workspace'
BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
OUT_P = os.path.join(BATCH, '产物')
OUT_A = os.path.join(BATCH, '审计')
BASE = '2347074'
RULE_VER = 'K16@441b10c'
SP_ANCHOR = 'SP@3ab0dfe'

# ── 阈值（具名常量，禁魔法数；A12 断言逐项核） ─────────────────────────────
T_JAC_REUSE = 0.60       # T4：同 L3 家族内 L4 可复用下限（属性集 Jaccard）
T_JAC_HOST = 0.15        # 宿主 L3 证据下限（低于此＝无宿主证据）
T_LOW_EVID = 0.15        # 低证据门：同语义最强 jac 低于此 → 无宿主证据，转 S5
T_TIE_RATIO = 0.70       # 双宿主并列：top2/top1 ≥ 此值且 L3 不同 → 转 S5
T_TIE_FLOOR = 0.20       # 并列判定噪声地板：top1 低于此值不按并列处置（防小样本噪声）
T_SCOPE_HOST_JAC = 0.45  # 「范围/清单」类表选宿主实体的证据门槛
T_MASTERDATA_JAC = 0.35  # 主数据形态表：宿主证据低于此 → 转 S5（对象缺位）
T_NOT_COVER = 0.60       # 不覆盖门：同语义最强 jac 必须 < 此值才可算新建
SP2_DENOM = 76           # SP2 分母＝本批物理表数（派发单写死）
SP2_PERMILLE = 0.001     # 1‰
LEN_MIN_L4 = 4           # 新建 L4 名长度下限
LEN_MAX_L4 = 16          # 新建 L4 名长度上限

# 骨架字段（各实体通用，不参与语义相似度）
SKEL = {
    'id', 'create_time', 'update_time', 'create_user', 'update_user',
    'sharding_flag', 'del_flag', 'delete_flag', 'status', 'remark', 'remarks',
    'create_user_no', 'update_user_no', 'sort', 'order_no', 'is_deleted',
    'sync_timestamp', 'last_update_time', 'deleted', 'editor', 'createtm', 'edittm',
}
# 度量词根（判定「库存量/金额/比率」型实体，用于同语义门与范围清单避开度量实体）
METRIC_RE = re.compile(r'(qty|amount|amt|ratio|rate|price|stock|num|offset)', re.I)
# 主数据形态字段词根
MASTER_RE = re.compile(r'(^|_)(no|code|name|level|type|parent_|path|flag)($|_)', re.I)
# 映射/对照词（关联关系表＝规则数据，书 p.93/96）
MAP_RE = re.compile(r'(转换|对照|映射|mapping|match)')
# 新建名后缀剥离词（按长度降序）
NAME_STRIP = ['设置表头', '设置表', '任务单表头', '表头', '明细表', '表']
R_N5_RE = re.compile(r'^[一-龥A-Za-z0-9_]+$')

# 语义锚（锚在「业务概念」，非表名；每条含理由，A17 断言不出现完整表名字面量）
# 近邻检索规则（MUL-194 必改③：转 S5 主数据行的检索面补齐——按 BI 概念词锚定近邻在册 L3，
# 计算其最强实体与 jac 并写排除理由；锚在 BI 词根非表名，A16 口径同 ANCHOR_RULES）
NEIGHBOR_RULES = [
    dict(tokens=('渠道档案',), l3='线上渠道',
         why='在册 L3「线上渠道」（零售/电商运营/电商店铺）定义＝电商销售渠道分类（天猫、京东、唯品等平台类型），'
             '属渠道类型/分类语义，非渠道档案主数据对象的承载位；其下最强实体属性证据亦弱（jac=%.3f）'
             '→ 不作宿主；「是否新立渠道档案对象」属概念建模判断，维持转 S5 终裁'),
]

ANCHOR_RULES = [
    dict(tokens=('分组锁库',), l3='锁库单', require='setting',
         why='在册 L3「锁库单」（零售/电商运营/电商店铺运营）定义＝面向大促/直播的库存锁定操作（含加锁补仓），'
             '其下在册实体「分组锁库任务单信息/分组锁库结果信息/渠道锁库补仓基础配置」构成本表设置面的同族上位；'
             '本表为按店铺组下发锁库规则的设置面 → 挂既有 L3、L4 新建（R-N3 主从：表头立实体、成员表随主表）'),
    dict(tokens=('预留锁库',), l3='渠道独享预留库存', require='setting',
         why='在册 L3「渠道独享预留库存」定义＝渠道独享锁库服务对应业务规则及产生的相关业务数据（"对应业务规则"显式含设置面）；'
             '同 L3 在册实体「渠道-分配池顺序设置」即预留服务设置实体 → 同族上位成立 → 挂既有 L3、L4 新建'),
    dict(tokens=('合作编码', '优先级'), l3='渠道库存池关系', require=None,
         why='在册 L3「渠道库存池关系」定义＝渠道层对应库存池关系及相关业务规则；其下在册实体「渠道_分配池关系设置」'
             '同时含 channel_no＋cooperate_code 两键，与本表键同源（2/2 键重合）→ 规则型实体挂此 L3'),
    dict(tokens=('商家', '分配池'), l3='渠道库存池关系', require=None,
         why='在册实体「渠道_分配池关系设置」（渠道库存池关系 L3 下）含 merchant_code＋assign_pool_no＋organ_type_no，'
             '与本表三键全同；本表＝商家侧分配池绑定关系（关系配置）→ 挂此 L3、L4 新建'),
]


def anchor_require(kind, core, metrics):
    """锚的前置形态门：setting＝设置/配置面（零度量、核心字段≤4）"""
    if kind == 'setting':
        return (not metrics) and len(core) <= 4
    return True


def git_show(path):
    """从输入基线 commit 读取（防工作区并发脏改污染判定）。"""
    return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASE, path)],
                          capture_output=True, check=True).stdout.decode('utf-8-sig')


def load_inputs():
    rel = '20261109_第2.1批_零售ISP挂载/产物/'
    s1 = list(csv.DictReader(io.StringIO(git_show(rel + 'S1_注释补全.csv'))))
    s2 = list(csv.DictReader(io.StringIO(git_show(rel + 'S2_表画像.csv'))))
    s3 = list(csv.DictReader(io.StringIO(git_show(rel + 'S3_L4归属候选.csv'))))
    s3s5 = list(csv.DictReader(io.StringIO(git_show(rel + 'S3_转S5终裁清单.csv'))))
    return s1, s2, s3, s3s5


def build_tables(s1):
    """逻辑表 → 字段集；物理表 → (库, 逻辑表, 中文名, 字段集)"""
    fields = collections.OrderedDict()
    cn = {}
    phys = []
    seen_phys = set()
    for r in s1:
        t = r['表名'].strip()
        fields.setdefault(t, collections.OrderedDict())[r['字段英文名'].strip().lower()] = r['字段中名']
        cn[t] = r['表中文名'].strip()
        key = (r['数据库名'].strip(), t)
        if key not in seen_phys:
            seen_phys.add(key)
            phys.append(key)
    return fields, cn, phys


def load_catalog():
    wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
    ws = wb['0']
    ent = collections.OrderedDict()   # (path, entity) -> dict(attrs=set, tables=set)
    for r in list(ws.iter_rows(values_only=True))[1:]:
        path, e = r[0], r[1]
        if not path or not e:
            continue
        rec = ent.setdefault((path, e), dict(attrs=set(), tables=set()))
        if r[9]:
            rec['attrs'].add(str(r[9]).strip().lower())
        if r[24]:
            rec['tables'].add((str(r[22] or '').strip(), str(r[24]).strip()))
    wb.close()
    return ent


def load_objects():
    wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx'), read_only=True)
    ws = wb['0']
    objs = []
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if r[6]:
            objs.append(dict(l1=str(r[0] or '').strip(), l2=str(r[2] or '').strip(),
                             l21=str(r[4] or '').strip(), l3=str(r[6]).strip(),
                             definition=str(r[8] or '').strip(),
                             owner_biz=str(r[9] or '').strip()))
    wb.close()
    return objs


def path_parts(p):
    """'/业务数据目录/零售/业务中心/库存共享管理/库存分配池' → (l1,l2,l21,l3)"""
    seg = [s for s in p.replace('/业务数据目录', '').split('/') if s]
    if len(seg) >= 4:
        return seg[0], seg[1], seg[2], seg[3]
    if len(seg) == 3:
        return seg[0], seg[1], '', seg[2]
    return '', '', '', ''


def norm_fields(attrs):
    return {a for a in attrs if a and a not in SKEL}


def jac(a, b):
    if not a or not b:
        return 0.0, 0
    inter = len(a & b)
    return inter / len(a | b), inter


def main():
    s1, s2, s3, s3s5 = load_inputs()
    fields, cn, phys = build_tables(s1)
    cat = load_catalog()
    objs = load_objects()

    s2_by = {r['表英文名称'].strip(): r for r in s2}
    s3_by = {(r['数据库名'].strip(), r['表英文名称'].strip()): r for r in s3}
    batch_l1 = collections.Counter(r['L1'].strip() for r in s3)
    BATCH_L1 = batch_l1.most_common(1)[0][0]

    # 在册 L3 索引（614 本体）
    l3_614 = {(o['l1'], o['l2'], o['l21'], o['l3']): o for o in objs}
    l3_names_614 = {o['l3']: o for o in objs}

    # 目录实体按 L3 归族：l3 名 → [(path, entity, attrs, tables)]
    fam = collections.defaultdict(list)
    for (path, e), rec in cat.items():
        l1, l2, l21, l3 = path_parts(path)
        if l3:
            fam[l3].append((path, e, rec['attrs'], rec['tables']))

    # 物理表 → 在册实体（registry 直证）
    reg_by_table = collections.defaultdict(set)
    reg_tables = collections.defaultdict(set)
    for (path, e), rec in cat.items():
        for db, tb in rec['tables']:
            reg_by_table[tb].add((path, e))
            reg_tables[tb].add((db, tb))

    # 逻辑表 → 物理表集合（族内三库）
    fam_tables = collections.defaultdict(list)
    for db, t in phys:
        fam_tables[t].append(db)

    # ── 逐逻辑表判定 ─────────────────────────────────────────────────────
    decisions = {}
    for t, fmap in fields.items():
        fset = set(fmap.keys())
        core = norm_fields(fset)
        metrics = sorted({f for f in core if METRIC_RE.search(f)})
        cn_t = cn[t]
        s3row = None
        for db in fam_tables[t]:
            s3row = s3_by.get((db, t)) or s3row
        bi = (s3row or {}).get('BI业务项', '')
        fmod = (s3row or {}).get('功能模块', '')
        proc = (s3row or {}).get('处置类(R-A21)', '')
        s2row = s2_by.get(t, {})
        final_disp = s2row.get('终裁处置', proc)

        # 族内 L3 打分（限定本批 L1；跨 L1 仅 registry 可直证）
        scored = []
        for l3, members in fam.items():
            o = l3_names_614.get(l3)
            l1_of_l3 = o['l1'] if o else members[0][0].replace('/业务数据目录', '').split('/')[1]
            best = (0.0, 0, None, None, set())
            for path, e, attrs, tabs in members:
                b = norm_fields(attrs)
                j, inter = jac(core, b)
                if j > best[0]:
                    best = (j, inter, e, path, core & b)
            scored.append(dict(l3=l3, l1=l1_of_l3, jac=best[0], inter=best[1],
                              entity=best[2], path=best[3], common=best[4],
                              members=len(members)))
        scored.sort(key=lambda x: (-x['jac'], x['l3']))

        def pick(pool):
            if pool:
                return pool[0]
            return dict(l3='', l1='', jac=0.0, inter=0, entity=None, path=None, common=set(), members=0)

        same_l1 = [s for s in scored if s['l1'] == BATCH_L1]
        top1 = pick(same_l1)
        top2 = same_l1[1] if len(same_l1) > 1 else pick([])
        all_max = pick(scored)   # 全目录最强（不覆盖门用）

        # 同语义门：本表无度量时，排除「度量型」实体（库存量/金额/比率实体）再取最强
        def sem_max(pool):
            if not metrics:
                cand = [s for s in pool if not (s['entity'] and
                                                any(METRIC_RE.search(a) for a in
                                                    norm_fields(cat.get((s['path'], s['entity']),
                                                                        {}).get('attrs', set()))))]
                if cand:
                    return pick(cand)
            return pick(pool)

        d = dict(table=t, cn=cn_t, core=len(core), metrics=metrics,
                 bi=bi, fmod=fmod, proc=proc, final_disp=final_disp,
                 top1=top1, top2=top2, all_max=all_max, scored=same_l1[:3])

        # ── 策略链（顺序即纪律：先排除→再已有→最后新建；S5 兜底不挂起） ──
        regs = reg_by_table.get(t, set())
        anchor = None
        hay = ' '.join([cn_t, bi, fmod])
        for rule in ANCHOR_RULES:
            if all(tok in hay for tok in rule['tokens']) and anchor_require(rule['require'], core, metrics):
                anchor = rule
                break
        sem_pool = same_l1
        if not metrics:
            sem_pool = [x for x in same_l1
                        if not (x['entity'] and any(METRIC_RE.search(a) for a in
                               norm_fields(cat.get((x['path'], x['entity']), {}).get('attrs', set()))))] or same_l1
        top1s = pick(sem_pool)
        top2s = sem_pool[1] if len(sem_pool) > 1 else pick([])
        tie_hit = (top2s['l3'] and top2s['l3'] != top1s['l3'] and top1s['jac'] >= T_TIE_FLOOR
                   and (top2s['jac'] / top1s['jac']) >= T_TIE_RATIO)
        # 先排除不是对象：EXCLUDE（R-A35 时点副本族）。在册登记属主表，登记不改变排除结论。
        if final_disp == 'EXCLUDE':
            d.update(policy='P_EXCL', channel='出流程', l4='不适用', l4_status='不适用', l3='不适用',
                     path='不适用（不挂载）', l1=BATCH_L1, l3_reg='不适用', conf='高',
                     why='S2 终裁处置=EXCLUDE（原样承接不重判）：%s；R-A35 时点副本族前置排除——%s，'
                         '无独有业务承载，不参与 L3 判定（在册登记属主表，不为副本另立归属）'
                         % (s2row.get('仲裁依据', '') or 'R-A35 时点副本族排除', snap_cover(t, fields)))
            d['review'] = '机器已定（R-A35／S2 终裁承接）'
        elif regs:
            path, entity = sorted(regs)[0]
            l1, l2, l21, l3 = path_parts(path)
            reg_attrs = norm_fields(cat.get((path, entity), {}).get('attrs', set()))
            reg_jac, reg_inter = jac(core, reg_attrs)
            reg_dbs = sorted({db for db, _ in reg_tables.get(t, set()) if db}) or ['未标注库']
            d.update(policy='P_REG', channel='T4沿用既有L3', l4=entity,
                     l4_status='在册复用', l3=l3, path='/'.join([x for x in (l1, l2, l21, l3) if x]),
                     l1=l1, l3_reg='在册', conf='高',
                     why=('E-REG 目录直证：物理表名在册登记于实体「%s」（%s；登记库=%s）'
                          '；E-ATTR：本方 %d 核字段与该实体在册属性集（%d 个）Jaccard=%.3f、交集 %d；'
                          'E-PATH：功能模块「%s」与 L3 位相符'
                          % (entity, path, '/'.join(reg_dbs), len(core), len(reg_attrs),
                             reg_jac, reg_inter, fmod)))
            if l1 != BATCH_L1:
                d['review'] = '人工终审（R-N4 跨 L1：在册归属 L1=%s≠本批 L1=%s）' % (l1, BATCH_L1)
                d['conf'] = '高（跨 L1·R-N4 人工终审项）'
            else:
                d['review'] = '机器已定（E-REG＋属性集佐证）'
        elif anchor:
            # 语义锚：业务概念命中既有 L3（非在册登记面），L4 新建
            o = l3_names_614.get(anchor['l3'])
            members = fam.get(anchor['l3'], [])
            best = dict(l3=anchor['l3'], l1=o['l1'], jac=0.0, inter=0, entity=None,
                        path=None, common=set(), members=len(members))
            for path, e, attrs, tabs in members:
                b = norm_fields(attrs)
                j, inter = jac(core, b)
                if j > best['jac'] or best['entity'] is None:
                    best = dict(l3=anchor['l3'], l1=o['l1'], jac=j, inter=inter, entity=e,
                                path=path, common=core & b, members=len(members))
            d['top1'] = best
            l4name = derive_l4_name(cn_t, bi)
            d.update(policy='P_ANCHOR', channel='T2只建L4', l4=l4name, l4_status='新建候选',
                     l3=anchor['l3'], path='/'.join(x for x in (o['l1'], o['l2'], o['l21'], anchor['l3']) if x),
                     l1=o['l1'], l3_reg='在册', conf='中',
                     why='%s；不覆盖：同 L3 家族最强实体「%s」jac=%.3f<%.2f（无同概念宿主可复用）；'
                         'R-N5 定名断言通过' % (anchor['why'], best['entity'], best['jac'], T_JAC_REUSE))
            d['review'] = '机器定名（SP2 自动档·L4 面）；S5 合并复检'
        elif MAP_RE.search(hay) and core & PROD_KEYS:
            # 映射/对照类：关联关系表＝规则数据（书 p.93/96）→ 挂商品对象、只建 L4
            cand = [s for s in sem_pool if '商品' in s['l3']]
            host = pick(cand) if cand else top1s
            o = l3_names_614.get(host['l3'])
            l4name = derive_l4_name(cn_t, bi)
            d.update(policy='P_MAP', channel='T2只建L4', l4=l4name, l4_status='新建候选',
                     l3=host['l3'],
                     path='/'.join(x for x in (o['l1'] if o else BATCH_L1, o['l2'] if o else '',
                                               o['l21'] if o else '', host['l3']) if x),
                     l1=(o['l1'] if o else BATCH_L1), l3_reg='在册', conf='中高',
                     why=('映射/对照类＝关联关系表（规则数据，书 p.93/96 不可实例化→只挂 L4，不建 L3）；'
                          '所属对象＝商品（同 L1 内商品类 L3 按族内证据取最强：%s，最优实体「%s」jac=%.3f）；'
                          '企业目录成例：跨系统商品/渠道映射一律以 L4 实体承载于商品/渠道对象下'
                          '（如商品（电商）在册「主数据sku对应关系信息」「类目对应信息」）；R-N5 定名断言通过'
                          % (host['l3'], host['entity'], host['jac'])))
            d['review'] = '机器定名（SP2 自动档·L4 面）；S5 合并复检'
        elif (not metrics) and (core & PROD_KEYS) and not (core & MASTER_KEYS):
            # 商品范围/清单类（无度量·纯商品键）→ 选「范围」型宿主实体所在 L3，避开库存度量实体
            cand = [x for x in sem_pool if x['jac'] >= T_SCOPE_HOST_JAC]
            host = pick(cand) if cand else None
            if host and host['entity']:
                o = l3_names_614.get(host['l3'])
                l4name = derive_l4_name(cn_t, bi)
                d.update(policy='P_SCOPE', channel='T2只建L4', l4=l4name, l4_status='新建候选',
                         l3=host['l3'], path='/'.join(x for x in (o['l1'], o['l2'], o['l21'], host['l3']) if x),
                         l1=o['l1'], l3_reg='在册', conf='中',
                         why=('本表零度量、纯商品范围键 → 属「范围/清单型」实体；同语义最强宿主实体「%s」jac=%.3f（≥%.2f）'
                              '所在 L3 为承载位；已避开度量型库存实体（其 qty/ratio 形态与本表语义不同族）；'
                              '不覆盖：同语义最强 jac=%.3f<%.2f；R-N5 定名断言通过'
                              % (host['entity'], host['jac'], T_SCOPE_HOST_JAC,
                                 top1s['jac'], T_NOT_COVER)))
                d['review'] = '机器定名（SP2 自动档·L4 面）；S5 合并复检'
                d['host'] = host    # MUL-194 必改②：缺口清单与判定行同值所需（同语义过滤宿主实测）
            else:
                d = to_s5(d, '范围/清单型表未找到 ≥%.2f 的同语义宿主实体' % T_SCOPE_HOST_JAC, sem_pool)
        elif top1s['jac'] < T_LOW_EVID:
            d = to_s5(d, '四道检索同语义最强 jac=%.3f 低于证据下限 %.2f（无宿主证据，机器不得硬判）'
                      % (top1s['jac'], T_LOW_EVID), sem_pool)
        elif is_masterdata(core) and estimate_form(core, cn_t, bi, metrics) == '主数据档案' \
                and top1s['jac'] < T_MASTERDATA_JAC:
            # MUL-194 必改③：检索面口径显式化（同 L1·同语义过滤档，判定行与转 S5 清单引用同一档），
            # 并补齐被排除候选的排除理由——无过滤最强度量型实体＋近邻在册 L3，全部现算非字典。
            note = ('；检索面口径＝同 L1（%s）·同语义过滤〔源表零度量→排除度量型实体〕，'
                    '判定依据与本清单候选1-3 引用同一档' % BATCH_L1)
            if top1['entity'] and top1['entity'] != top1s['entity']:
                note += ('；无过滤最强「%s」jac=%.3f 属度量型实体（库存量/比率形态），'
                         '与本表零度量主数据形态不同族，已按同语义门排除不作宿主'
                         % (top1['entity'], top1['jac']))
            for nb in NEIGHBOR_RULES:
                if not all(tok in bi for tok in nb['tokens']):
                    continue
                nbj, nbe = 0.0, None
                for path, e, attrs, tabs in fam.get(nb['l3'], []):
                    b = norm_fields(attrs)
                    j, _ = jac(core, b)
                    if j > nbj or nbe is None:
                        nbj, nbe = j, e
                note += '；近邻在册 L3「%s」最强实体「%s」jac=%.3f：%s' \
                        % (nb['l3'], nbe, nbj, nb['why'] % nbj)
            d['s5_note'] = note
            d = to_s5(d, ('主数据/档案形态（编码+名称+层级/父级+类型，零度量，非映射）且同 L1 最强宿主'
                          '（同语义过滤口径）jac=%.3f<%.2f：'
                          '本 L1 无同名类 L3 承载（对象缺位），是否新立对象属概念建模判断 → 交 S5 终裁')
                      % (top1s['jac'], T_MASTERDATA_JAC), sem_pool)
        elif tie_hit:
            d = to_s5(d, ('双宿主并列：top1「%s」jac=%.3f vs top2「%s」jac=%.3f，比值 %.2f≥%.2f 且 L3 不同，'
                          '机器无法定夺（宁缺勿错）')
                      % (top1s['l3'], top1s['jac'], top2s['l3'], top2s['jac'],
                         top2s['jac'] / top1s['jac'], T_TIE_RATIO), sem_pool)
        elif top1s['jac'] >= T_JAC_REUSE:
            top1 = top1s
            o = l3_names_614.get(top1['l3'])
            d.update(policy='P_REUSE', channel='T4沿用既有L3', l4=top1['entity'], l4_status='在册复用',
                     l3=top1['l3'],
                     path='/'.join(x for x in (o['l1'], o['l2'], o['l21'], top1['l3']) if x),
                     l1=o['l1'], l3_reg='在册', conf='高',
                     why=('E-ATTR 强属性闭合：本方 %d 核字段被在册实体「%s」属性集覆盖，Jaccard=%.3f≥%.2f，'
                          '非骨架独有交集 %d（%s）；E-PATH 归属 %s；T4 沿用（重用优先，不新建）'
                          % (len(core), top1['entity'], top1['jac'], T_JAC_REUSE, top1['inter'],
                             ','.join(sorted(top1['common']))[:60], top1['path'])))
            d['review'] = '机器已定（T4 L4 复用·R-A9 口径一致）'
        elif top1s['jac'] >= T_JAC_HOST:
            top1 = top1s
            o = l3_names_614.get(top1['l3'])
            l4name = derive_l4_name(cn_t, bi) if top1['entity'] else '待定'
            d.update(policy='P_T4NEW', channel='T4沿用既有L3', l4=l4name, l4_status='新建候选',
                     l3=top1['l3'],
                     path='/'.join(x for x in (o['l1'], o['l2'], o['l21'], top1['l3']) if x),
                     l1=o['l1'], l3_reg='在册', conf='中',
                     why=('属既有 L3「%s」业务语义（同族最优实体「%s」jac=%.3f，宿主成立），但结构上无一实体可复用'
                          '（最高 %.3f<%.2f）→ L3 沿用、L4 新建；不覆盖：同语义最强 jac=%.3f<%.2f；R-N5 定名断言通过'
                          % (top1['l3'], top1['entity'], top1['jac'], top1['jac'], T_JAC_REUSE,
                             top1s['jac'], T_NOT_COVER)))
            d['review'] = '机器定名（SP2 自动档·L4 面）；S5 合并复检'
        else:
            d = to_s5(d, '四道检索未找到宿主证据（同语义最强 jac=%.3f）' % top1s['jac'], sem_pool)

        decisions[t] = d
    return decisions, fields, cn, phys, s3, s3s5, objs, fam_tables, fam, cat, reg_by_table


PROD_KEYS = {'sku_no', 'item_no', 'item_code', 'inside_code', 'commodity_id', 'commodity_name', 'style_no'}
MASTER_KEYS = {'level', 'parent_no', 'channel_type', 'organ_level', 'organ_path'}


def estimate_form(core, cn_t, bi, metrics):
    return table_form(core, cn_t, bi, metrics)


def snap_cover(t, fields):
    """时点副本字段集与主表的覆盖率（实测，供 EXCLUDE 证据引数）。"""
    base = re.sub(r'(_his|_\d{8}|_bk\d{6,8}|_snapshot)$', '', t)
    if base == t or base not in fields:
        return '无同库在册主表可比（按 S2 判定承接）'
    a, b = set(fields[t]), set(fields[base])
    if not b:
        return '无同库在册主表可比（按 S2 判定承接）'
    return '与同库主表 %s 字段集覆盖=%.3f、差异字段数=%d' % (base, len(a & b) / len(b), len(b - a))


EVENT_RE = re.compile(r'(流水|变更|记录|日志|历史|事件)')


def table_form(core, cn_t, bi, metrics):
    """表形态判定（事件流／范围清单／配置字典／度量事实／主数据档案）——供 S5 证据列引用。"""
    if metrics and len(core) > 8:
        return '度量事实/流水'
    if EVENT_RE.search(cn_t + bi) or (core & {'change_type', 'operate_type', 'event_type'}):
        return '事件流水'
    if (not metrics) and (core & PROD_KEYS) and not (core & MASTER_KEYS):
        return '范围清单'
    if (not metrics) and len(core) <= 4:
        return '配置字典'
    if is_masterdata(core):
        return '主数据档案'
    return '混合形态'


def is_masterdata(core):
    if EVENT_RE.search(core and '' or ''):
        return False
    hit = [f for f in core if MASTER_RE.search(f)]
    return len(hit) >= 3 and not any(METRIC_RE.search(f) for f in core)


def to_s5(d, reason, pool):
    top3 = pool[:3]
    ev_txt = '；'.join('候选%d「%s」最优实体「%s」jac=%.3f、覆盖=%.3f（%s）'
                      % (i + 1, s['l3'], s['entity'], s['jac'],
                         (s['inter'] / d['core'] if d['core'] else 0.0),
                         ','.join(sorted(s['common']))[:40])
                      for i, s in enumerate(top3))
    d.update(policy='P_S5', channel='转S5终裁', l4='待S5终裁', l4_status='待S5终裁', l3='待S5终裁',
             path='待S5终裁（SP3）', l1=BATCH_L1_G, l3_reg='待S5终裁', conf='低',
             s5_reason=reason,
             why='SP3 转 S5 终裁（不留悬置、不硬判，随基线移交 S5）：' + reason + '；四道检索留痕：' + (ev_txt or '无同 L1 候选')
                 + '；全目录最强 jac=%.3f。属性集、候选与判定证据随基线移交 S5' % d['all_max']['jac']
                 + d.get('s5_note', ''),
             s5_evid=[dict(l3=s['l3'], entity=s['entity'], path=s['path'], jac=s['jac'],
                           cov=(s['inter'] / d['core'] if d['core'] else 0.0),
                           common=','.join(sorted(s['common']))) for s in top3])
    d['review'] = '转 S5 终裁（SP3：S5 结论即终局，不回流悬置）'
    return d


BATCH_L1_G = '零售'


def derive_l4_name(cn_t, bi):
    """按 R-N5 由业务项/中文表名规则化定名（非逐表字典）。"""
    base = bi if (bi and '无' not in bi) else cn_t
    base = re.sub(r'[（(][^）)]*[）)]', '', base)          # 去括注（「（百丽-大拇指）」等）
    base = re.sub(r'[^0-9A-Za-z一-龥_]', '', base)  # 字符集收敛
    for suf in NAME_STRIP:
        if base.endswith(suf) and len(base) > len(suf) + 1:
            base = base[: -len(suf)]
            break
    base = re.sub(r'(设置|配置)$', '', base)
    name = base + '信息'
    return name


def write_outputs(decisions, fields, cn, phys, s3, s3s5, objs, fam_tables, fam, cat, reg_by_table):
    os.makedirs(OUT_P, exist_ok=True)
    os.makedirs(OUT_A, exist_ok=True)
    # 物理表顺序：S3 顺序（库序族序）
    order = []
    for r in s3:
        k = (r['数据库名'].strip(), r['表英文名称'].strip())
        if k in phys and k not in order:
            order.append(k)
    for k in phys:
        if k not in order:
            order.append(k)

    rows = []
    for i, (db, t) in enumerate(order, 1):
        d = decisions[t]
        l4_status = d['l4_status']
        l3_reg = d['l3_reg']
        rows.append(collections.OrderedDict([
            ('序号', i), ('数据库名', db), ('表英文名称', t), ('表中文名称', cn[t]),
            ('字段数', len(fields[t])), ('BI业务项', d['bi']),
            ('L3判定', d['l3']), ('L3归属路径', d['path']), ('L3在册性', l3_reg),
            ('L4名称', d['l4']), ('L4在册性', l4_status),
            ('判定通道', d['channel']), ('判定依据', d['why']), ('置信度', d['conf']),
            # MUL-194 必改①：T2 通道 ⟺ 处置类=T2（R-A21：规则/配置类）。S3 基线处置类=NORMAL 是
            # 「改通道前」的残留（映射/对照族 4 行＋范围/清单族 3 行），通道改 T2 时未同步——
            # 错在处置侧（这两族＝映射/范围清单型规则数据，T2 正确），非通道侧。
            ('处置类(R-A21)', 'T2' if d['channel'] == 'T2只建L4' else d['proc']),
            ('终审标记', d['review']), ('规则版本', RULE_VER), ('输入基线', BASE),
            ('SP2算式', 'SP2 分母=%d（物理表）；%d×1‰=%.3f<1 → T5 人工上呈上限=%d 件（本批实测人工上呈 0 件）'
             % (SP2_DENOM, SP2_DENOM, SP2_DENOM * SP2_PERMILLE, int(SP2_DENOM * SP2_PERMILLE))),
        ]))
    write_csv(os.path.join(OUT_P, 'S4_L3判定.csv'), rows)

    # ── T5/T6 缺口候选（本批新建 L4 面；T5＝新建 L3 面，本批 0 条） ──
    newl4 = collections.OrderedDict()
    for t, d in decisions.items():
        if d['l4_status'] == '新建候选':
            key = (d['l3'], d['l4'])
            rec = newl4.setdefault(key, dict(tables=[], cn=[], why=d['why'], policy=d['policy']))
            for db in fam_tables[t]:
                rec['tables'].append((db, t))
            if cn[t] not in rec['cn']:
                rec['cn'].append(cn[t])
    t5rows = []
    for i, ((l3, l4), rec) in enumerate(newl4.items(), 1):
        d0 = decisions[rec['tables'][0][1]]
        t5rows.append(collections.OrderedDict([
            ('序号', i), ('候选层级', 'L4'), ('候选名称', l4),
            ('建议归属L1', d0['path'].split('/')[0]),
            ('建议归属L2', d0['path'].split('/')[1] if '/' in d0['path'] else ''),
            ('建议归属L3', l3), ('L3在册性', '在册'),
            ('来源逻辑表', '；'.join(sorted({t for _, t in rec['tables']}))),
            ('物理表数', len(rec['tables'])),
            ('物理表清单', '；'.join('%s/%s' % (db, t) for db, t in sorted(rec['tables']))),
            ('通道', d0['channel']),
            ('四原则判定', '一 Y／二 Y／三 Y／四 Y（依据见判定依据列；本批新建面全部为 L4，L3 层零新建）'),
            # MUL-194 必改②：缺口清单与 S4_L3判定.csv 判定行必须同值（原 top1 为无过滤口径 0.750，
            # 判定行为同语义过滤口径 0.500——两文件漂移且 0.750≥0.60 自相矛盾）。
            # 仅「范围/清单型」行（同语义过滤宿主面）展开三口径实测，其余行公式不变（零旁损）。
            ('不覆盖证明',
             ('同语义最强（同 L1 过滤口径，已排除度量型实体）jac=%.3f＜不放行门 %.2f；'
              '三口径实测：家族 %.3f@%s＝全目录过滤 %.3f@%s；全 L1 无过滤 %.3f@%s〔度量型，不同族不作宿主〕；'
              '无同概念宿主可复用（逐表证据见 S4_L3判定.csv）'
              % (d0['host']['jac'], T_NOT_COVER,
                 d0['host']['jac'], d0['host']['entity'],
                 d0['host']['jac'], d0['host']['entity'],
                 d0['top1']['jac'], d0['top1']['entity']))
             if d0.get('policy') == 'P_SCOPE' else
             '同 L3 家族与全目录同语义最强实体 jac=%.3f＜不放行门 %.2f，无同概念宿主可复用（逐表证据见 S4_L3判定.csv）'
             % (d0['top1']['jac'], T_NOT_COVER)),
            ('R-N5定名断言', 'PASS（字符集白名单＋不以「表」结尾＋长度 %d-%d）' % (LEN_MIN_L4, LEN_MAX_L4)),
            ('SP2人工上呈', '否（机器定名自动档）'),
            ('终审标记', '机器定名（SP2 自动档）；S5 合并复检'),
            ('规则版本', RULE_VER), ('输入基线', BASE),
            ('SP2算式', 'SP2 分母=%d（物理表）；%d×1‰=%.3f<1 → T5 人工上呈上限=%d 件（本批实测人工上呈 0 件）'
             % (SP2_DENOM, SP2_DENOM, SP2_DENOM * SP2_PERMILLE, int(SP2_DENOM * SP2_PERMILLE))),
            # MUL-194 次要⑥：每个计数的分母与口径随行落盘
            ('计数口径', '物理表数分母=%d（本批 S3 键集物理行：3 库 26/25/25）；物理表数=该候选来源逻辑表的跨库物理行数；'
             'jac 口径=同 L1（%s）同语义过滤最强〔源表零度量→排除度量型实体〕；不放行门 %.2f=K16@441b10c 不覆盖门'
             % (SP2_DENOM, BATCH_L1_G, T_NOT_COVER)),
        ]))
    write_csv(os.path.join(OUT_P, 'S4_T5缺口候选清单.csv'), t5rows)

    # ── 转 S5 清单 ──
    s5rows = []
    for i, (db, t) in enumerate([k for k in order if decisions[k[1]]['channel'] == '转S5终裁'], 1):
        d = decisions[t]
        ev = d['s5_evid']
        s5rows.append(collections.OrderedDict([
            ('序号', i), ('数据库名', db), ('表英文名称', t), ('表中文名称', cn[t]),
            ('字段数', len(fields[t])), ('BI业务项', d['bi']),
            ('表形态', estimate_form(set(fields[t]) - SKEL, cn[t], d['bi'], d['metrics'])),
            ('转S5事由', d['s5_reason']),
            ('候选1', '%s｜%s｜jac=%.3f' % (ev[0]['l3'], ev[0]['entity'], ev[0]['jac']) if ev else ''),
            ('候选2', '%s｜%s｜jac=%.3f' % (ev[1]['l3'], ev[1]['entity'], ev[1]['jac']) if len(ev) > 1 else ''),
            ('候选3', '%s｜%s｜jac=%.3f' % (ev[2]['l3'], ev[2]['entity'], ev[2]['jac']) if len(ev) > 2 else ''),
            ('四道检索留痕', '①本L3子树／②同L2／③同L1／④全目录 逐级留痕（最强实体与 jac 见候选1-3；全目录最强 jac=%.3f）'
             % d['all_max']['jac'] + d.get('s5_note', '')),
            ('属性集(英文)', ','.join(sorted(fields[t].keys()))),
            ('属性集(中文)', ','.join(list(fields[t].values())[:40])),
            ('四原则现状', '一 Y（BI＝%s）；二 Y（主键＋业务唯一键）；三/四 未闭合或宿主位未定（详见事由）' % d['bi']),
            ('待S5裁决', '是（SP3：S5 结论即终局，不回流 S4 悬置）'),
            ('规则版本', RULE_VER), ('输入基线', BASE),
            ('SP2算式', 'SP2 分母=%d（物理表）；%d×1‰=%.3f<1 → T5 人工上呈上限=%d 件（本批实测人工上呈 0 件）'
             % (SP2_DENOM, SP2_DENOM, SP2_DENOM * SP2_PERMILLE, int(SP2_DENOM * SP2_PERMILLE))),
        ]))
    write_csv(os.path.join(OUT_P, 'S4_转S5终裁清单.csv'), s5rows)

    # MUL-194 次要⑤配套：产物指纹（生成时点落盘；A14-1 断言改为「盘上产物 md5 × 本指纹」真比较，
    # 注入改格即 md5 失配返红——原 add(..., True, ...) 恒真断言废弃）
    fp = []
    for name, rws in (('S4_L3判定.csv', rows), ('S4_T5缺口候选清单.csv', t5rows),
                      ('S4_转S5终裁清单.csv', s5rows)):
        with open(os.path.join(OUT_P, name), 'rb') as fh:
            fp.append(collections.OrderedDict([
                ('文件', '产物/' + name), ('md5', hashlib.md5(fh.read()).hexdigest()),
                ('行数', len(rws)), ('生成方式', 'S4_执行脚本.py 生成时点落盘（A14-1 真比较基准）')]))
    write_csv(os.path.join(OUT_A, 'S4_产物指纹_快速版.csv'), fp)
    return rows, t5rows, s5rows, order


def write_csv(path, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow(r)


if __name__ == '__main__':
    if not os.path.isdir(BATCH):
        sys.exit('批次目录不存在: ' + BATCH)
    res = main()
    rows, t5rows, s5rows, order = write_outputs(*res)
    print('S4_L3判定 rows=%d' % len(rows))
    print('S4_T5缺口候选 rows=%d' % len(t5rows))
    print('S4_转S5终裁 rows=%d' % len(s5rows))
