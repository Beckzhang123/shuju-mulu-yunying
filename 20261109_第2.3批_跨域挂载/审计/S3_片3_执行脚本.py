#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第2.3批 S3 目录语义匹配（L4 归属候选）· 片3 · 53 表 ——【MUL-192 修复版】
派发单：MUL-183（分片拆出）→ MUL-185 独立质检裁定 FAIL@9ac763a → 本单 MUL-192（修复席 flex-executor-1）
受权范围：严格限于 MUL-185 必改清单 F1–F6；清单外拒单不扩权。

F1  9 条中置信采纳中 8 条转 S5（主语错配／零属性证据／R-A30 表名自证），
    sysmgt_belle_area 留任定挂，定挂面=1；
F2  R-A30 承重证据去常量：目录路径改分层区分度计分（按 (L1,L2) 桶在册实体数递减），
    同库既有降为零权重旁证（留证据指针、不入 comp），转 S5 行证据列不得称「采纳」
    ——主件列名 采纳候选证据类型 → 候选证据类型（自证件 A16 声明）；
F3  门控恢复固定席三重门（口径＝5b5818d:审计/S3_执行脚本.py 常量逐字引用）＋
    SKEL 骨架词表与固定席逐词 diff=0（补「主键」等；「唯一标识／是否可用」不入掩码表
    ——固定席亦未入库，由 TH_CI=3＋TH_MINOR=2 门控拦阻，不得凭印象增删，A13 留痕）；
    chain_jit_schedule 保持两路候选并存转 S5，不单独定挂（A14）；
F4  A10 补注入反例（ev 置为仅{'表名'}使 nameonly 占比超阈）——real and not inj；
F5  R-N5 校验面纳入 候选Top3（备查）解析名 与 S5 最优候选 两列（A5，四列闭合）；
F6  A6 改可执行判据：目录存在 ∧ version 声明 md5 == 614 权威源实测 md5 → 返红；
    目录不存在＝结构性 0（非实测 0），自证件措辞已改（MUL-185 Q9 fail 闭合）。

产出（白名单，仅此三件；另有四件白名单件由交付流程写入：本脚本／冒烟记录／修复记录／增量同步单）
  产物/S3_L4归属候选_片3.csv     53 行全覆盖（进面判定 + 出流程登记）
  产物/S3_转S5终裁清单_片3.csv   SP3：无法定挂项单列转 S5（禁"待人工/暂缓/挂起"）
  审计/S3_片3_自证件.csv         断言矩阵（每条断言可失败，附注入反例复跑结果）

边界（授权即边界）
  仅片3 连通分量 C+F+G+H+I2+J1+K1：outside_interface_db 30／crm_gateway 13／app_dcp 4／
  mdm_db 2／scs_tds 2／oauth_center 1／ai 1（与分派表逐库对账，禁碰片1/片2 任何行）。
  禁改 S0/S1/S2 产物；禁改 2.2 批任何件；禁改 MUL-187 主件七件（增量同步单交队长派发）。

铁律
  E1  终裁列权威    —— 一律 join 审计/S2_合流_终裁映射.csv 的 `终裁值` 列；
                        禁裸读 S2 画像 `处置类(R-A21)`（同名不同义）。
  R-A30 禁表名自证  —— 仅表名命中者不入候选；目录路径/同库既有不得作零区分度常量承重。
  SP3 不挂起        —— 无定挂候选单列转 S5 终裁清单，附全部证据；两路并存亦交 S5。
  门控来源          ＝固定席引擎@5b5818d（TH_* 常量逐字引用，见下方 FIXED_SEAT 声明）。
  R-N5 字符集       —— 名称列 ^[一-龥A-Za-z0-9_]+$；引用在册名保真（在册原名例外逐条留痕）。

幂等：产物已存在时与本次再生结果逐格比对，不一致即断言 FAIL（A9）。
注入模式：python3 S3_片3_执行脚本.py --selfcheck 逐条复跑注入反例（A1–A16），验证每条断言可失败。
"""
import csv
import collections
import difflib
import hashlib
import os
import re
import sys
import tempfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # 任务夹 20261109_第2.3批_跨域挂载
ROOT = os.path.dirname(BASE)                                          # 仓库根
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
CATALOG = os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx')
REG614 = os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx')
VECTOR_DIR = os.path.join(ROOT, '04_知识/目录向量索引')

IN_S2 = os.path.join(PROD, 'S2_表画像_全量292.csv')
IN_TERM = os.path.join(AUD, 'S2_合流_终裁映射.csv')
IN_S1 = os.path.join(PROD, 'S1_注释补全.csv')
IN_L2 = os.path.join(PROD, 'S0_表级_L2建议.csv')
IN_DISPATCH = os.path.join(PROD, 'S0_域剖面分派表.csv')

OUT_MAIN = os.path.join(PROD, 'S3_L4归属候选_片3.csv')
OUT_S5 = os.path.join(PROD, 'S3_转S5终裁清单_片3.csv')
OUT_AUD = os.path.join(AUD, 'S3_片3_自证件.csv')

# 输入件 md5 锁（引用件漂移即中止回帖——派发令③输入基线纪律）
INPUT_MD5 = {
    IN_S2: 'ac0f35988fd57890bbe7452f7448e633',
    IN_S1: '26308ab36219a2f34d6c5c62748a55fd',
    IN_TERM: '3ce1ddb85df99515dc2b8605dcd4d32f',
    IN_L2: 'fbe975550d3a22b0e281a42bb26ee75d',
    IN_DISPATCH: '4213bf753120a5cd28a0c3cdb09ef0ba',
    CATALOG: '7a314607fa0f5209d9dd62731e54f8eb',
    REG614: '6b90e1cd8809e231a009f86fd9906dbf',
}

# ══ 门控常量：固定席引擎@5b5818d（20261109_第2.3批_跨域挂载/审计/S3_执行脚本.py 第 118-126 行）逐字引用 ══
FIXED_SEAT_TH = {   # 来源注释：git show 5b5818d:20261109_第2.3批_跨域挂载/审计/S3_执行脚本.py
    'TH_ATTR_HI': 0.60,       # 属性集语义分：高置信线
    'TH_ATTR_MID': 0.45,      # 属性集语义分：中置信线
    'TH_ATTR_LOW': 0.40,      # 属性集语义分：已具实质属性的低置信线
    'TH_CI': 3,               # 中文实质字段重合数下限（<3 易撞骨架/通用词）
    'TH_MINOR': 2,            # 长度≥3 的实质重合字段数下限（排除 2 字通用词）
    'TH_NAME_CTX': 0.50,      # 名称为「第二证据」的相似度线
    'TH_NAME_ONLY_MAX': 0.05, # R-A30 反表名自证：仅表名命中行 / 总命中行 阈值
    'TH_MARGIN_HI': 0.05,     # 高置信：top1−top2 合成分差
    'TH_MARGIN_MID': 0.03,    # 中置信：top1−top2 合成分差
}
TH = dict(FIXED_SEAT_TH)      # 运行期门控（A12 断言与固定席逐键相等；注入改值即返红）

# ══ F2 修复：计分权重与分层表（同库既有出 comp＝MUL-185 必改；其余权重沿用固定席 comp 结构） ══
W = {'attr': 0.44, 'nm': 0.20, 'path': 0.14, 'db': 0.00, 'fam': 0.10}
# 固定席 comp=0.44attr+0.20nm+0.14path+0.12db+0.10fam；本修复 db 权重=0（旁证不计分，F2.2），
# path 权重位保留 0.14 但作用对象由 1.0/0.5 常量改为下述分层区分度分（F2.1）。
PATH_L1_ONLY = 0.15          # 仅同 L1（面级弱锚，不构成「目录路径」证据事件）
PATH_TIERS = [(20, 0.90), (100, 0.65), (250, 0.45), (float('inf'), 0.30)]  # (桶在册实体数上限, 权重)

def path_tier(n):
    for cap, w in PATH_TIERS:
        if n <= cap:
            return w
    return PATH_TIERS[-1][1]

# ══ 固定席 SKEL 骨架词表（@5b5818d 第 150-159 行逐字引用；A13 与固定席逐词 diff=0） ══
FIXED_SEAT_SKEL_RAW_CN = ['主键', '自增', 'id', '主键id', '自增id', '行id', '用户id', '创建人', '创建者',
                          '建档人', '创建时间', '建档时间', '修改人', '修改时间', '更新人', '更新时间',
                          '最后修改人', '最后修改时间', '记录更新时间', '备注', '删除标识', '删除状态',
                          '是否删除', '租户id', '图片', '创建时', '修改时', '更新时', '状态']
FIXED_SEAT_SKEL_EN = {
    'id', 'user_id', 'creator', 'create_user', 'update_user', 'create_time', 'create_user_id',
    'update_user_id', 'modifier', 'modify_time', 'update_time', 'remarks', 'remark', 'status',
    'enable_flag', 'created_time', 'updated_time', 'create_by', 'update_by', 'is_deleted',
    'delete_flag', 'del_flag', 'sort', 'sort_no', 'version', 'tenant_id', 'picture',
}
SKEL_RAW_CN = list(FIXED_SEAT_SKEL_RAW_CN)   # 运行期掩码表（A13 注入增词即返红）
SKEL_EN = set(FIXED_SEAT_SKEL_EN)

# 词根同源归并表（固定席@5b5818d 第 130-147 行逐字引用）
SYN = [
    ('检测', '检'), ('检验', '检'), ('质检', '检'), ('检查', '检'), ('稽查', '检'),
    ('抽检', '检'), ('验货', '检'), ('复检', '检'),
    ('测试', '测'), ('试验', '测'), ('实验', '测'), ('化验', '测'),
    ('编号', '号'), ('编码', '号'), ('代号', '号'), ('号码', '号'), ('单号', '号'),
    ('类型', '类'), ('类别', '类'), ('分类', '类'), ('种类', '类'),
    ('名称', '名'), ('简称', '名'), ('全称', '名'),
    ('标准', '标'), ('要求', '标'), ('规范', '标'), ('规格', '标'),
    ('标识', '识'), ('标志', '识'), ('标记', '识'),
    ('数量', '量'), ('数目', '量'), ('个数', '量'),
    ('金额', '额'), ('价格', '价'), ('单价', '价'), ('报价', '价'),
    ('日期', '日'), ('时间', '时'),
    ('部门', '部'), ('机构', '部'), ('单位', '部'), ('组织', '部'),
    ('备注', '注'), ('说明', '注'), ('描述', '注'),
    ('序号', '序'), ('排序', '序'), ('顺位', '序'), ('自增', '序'),
    ('地址', '址'), ('地点', '址'), ('位置', '址'),
    ('状态', '态'), ('情况', '态'),
]

NAME_SUFFIX = ('主表', '主信息', '信息', '表', '数据', '记录', '资料')
RN5 = re.compile(r'^[一-龥A-Za-z0-9_]+$')

# ══ F1 降级表：MUL-185 必改 8 行（中置信采纳撤销 → SP3 转 S5；sysmgt_belle_area 留任） ══
# 原值＝9ac763a 主件（L4候选／候选Top3／综合分）；落选原因按派发令§一归类措辞。
F1_DOWNGRADE = {
    ('outside_interface_db', 'sysmgt_user'): dict(
        cat='主语错配', orig_cand='渠道sku扩展信息', orig_comp=0.39, orig_attr=0.11,
        reason='【MUL-185 F1·主语错配】账号凭证表（用户名/密码/邮箱/是否可用）判入商品SKU域；'
               '属性交集仅{唯一标识,是否可用}2 项通用词，实质字段重合 2<TH_CI 3，中置信采纳不成立 → 撤销采纳，转 S5（SP3）'),
    ('outside_interface_db', 'base_code_dict'): dict(
        cat='零属性证据', orig_cand='唯品JITX仓店编码映射信息', orig_comp=0.39, orig_attr=0.00,
        reason='【MUL-185 F1·零属性证据＋主语错配】attr=0.00：通用编码字典（编码类型/key/value/描述）'
               '判入唯品JITX仓店编码映射，零属性重合，仅同库连坐＋名称撞字 0.25 → 撤销采纳，转 S5（SP3）'),
    ('outside_interface_db', 'chain_activity_aikucun'): dict(
        cat='零属性证据', orig_cand='百丽-平台地址库映射信息', orig_comp=0.41, orig_attr=0.00,
        reason='【MUL-185 F1·零属性证据＋主语错配】attr=0.00：平台活动表（活动ID/编号/名称/起止/状态/品牌）'
               '判入百丽-平台地址库映射，零属性重合，纯同库连坐 → 撤销采纳，转 S5（SP3）'),
    ('outside_interface_db', 'sysmgt_privilege'): dict(
        cat='主语错配', orig_cand='渠道sku扩展信息', orig_comp=0.40, orig_attr=0.12,
        reason='【MUL-185 F1·主语错配】权限域表（USER_ID/ROLE_ID/ENABLED_FLAG）判入商品SKU域；'
               '属性交集仅通用词，实质字段重合<TH_CI 3 → 撤销采纳，转 S5（SP3）'),
    ('outside_interface_db', 'sysmgt_resource_category'): dict(
        cat='主语错配', orig_cand='渠道sku扩展信息', orig_comp=0.39, orig_attr=0.11,
        reason='【MUL-185 F1·主语错配】权限域资源类别表（类别名称/编码/描述）判入商品SKU域；'
               '属性交集仅通用词，实质字段重合<TH_CI 3 → 撤销采纳，转 S5（SP3）'),
    ('outside_interface_db', 'taobao_area2'): dict(
        cat='R-A30 表名自证', orig_cand='百丽-平台地址库映射信息', orig_comp=0.44, orig_attr=0.05,
        reason='【MUL-185 F1·R-A30 表名自证】域方向相符但承重为表名相似：attr 0.05 仅来自骨架词「主键」，'
               '零实质属性证据，禁以表名像 XX 直接定归属（R-A30）→ 撤销采纳，转 S5（SP3）'),
    ('outside_interface_db', 'sysmgt_authorization'): dict(
        cat='主语错配', orig_cand='渠道sku扩展信息', orig_comp=0.39, orig_attr=0.11,
        reason='【MUL-185 F1·主语错配】权限域角色授权表（ROLE_ID/RESOURCE_ID/RESOURCE_CATEGORY_CODE）判入商品SKU域；'
               '属性交集仅通用词，实质字段重合<TH_CI 3 → 撤销采纳，转 S5（SP3）'),
    ('outside_interface_db', 'chain_area_jingdong2'): dict(
        cat='R-A30 表名自证', orig_cand='百丽-平台地址库映射信息', orig_comp=0.44, orig_attr=0.05,
        reason='【MUL-185 F1·R-A30 表名自证】域方向相符但承重为表名相似：attr 0.05 仅来自骨架词「主键」，'
               '零实质属性证据，禁以表名像 XX 直接定归属（R-A30）→ 撤销采纳，转 S5（SP3）'),
}
F1_STAY = {('outside_interface_db', 'sysmgt_belle_area')}   # 留任定挂（attr 省市区名称＋主数据地址编码重合）
STAY_NOTE = ('【MUL-185 F1 留任·政策裁定行】QC 掩通用骨架词重评分＋主语匹配复核 PASS（Q7），'
             'MUL-187 必改5 同口径留任中置信；本席重跑实测 attr=0.64、实质重合{省名,市名,区名}3 项'
             '（覆盖比 0.75·J英文 0.50）＋同库既有旁证；门控面长名重合 0<TH_MINOR 2（重合字段均 2 字词）'
             '与留任裁定存在偏差，已逐字留痕——采信面＝MUL-185 Q7 复核结论＋B4 验收口径（定挂面=1 行）')

# chain_jit_schedule：两路候选并存交 S5（MUL-187 必改2-4 口径，本席保持一致，不单独定挂）
DUAL_KEY = ('outside_interface_db', 'chain_jit_schedule')
DUAL_NOTE = ('【两路候选并存·MUL-187 必改2-4 口径】9ac763a 判「唯品JITX强制转JIT记录」（低·转S5）；'
             '23ac2fc 曾判「唯品会档期信息」（中·档期id/上线时/下线时/档期名）——两路证据均保留，最终采信交 S5')

# 政策裁定行集合：派发令明令结果优先于纯引擎输出（先例＝MUL-187 必改2-4 chain_jit_schedule），逐行留痕
POLICY_KEYS = set(F1_DOWNGRADE) | F1_STAY | {DUAL_KEY}

S5_HANDOVER = 'S5 终裁（SP3：依据齐备才定挂；本项证据不足以定挂，随基线移交 S5 由 logic-modeler 在概念/逻辑建模中定论，不回流悬置）'

MAIN_COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项',
             '建议L1', '建议L2', '处置类', '处置类来源片', '终裁值列名',
             '是否非业务表', '字段数', '挂靠型',
             'L4候选', '候选来源', '置信度', '证据指针', '是否出流程', '是否转S5',
             '候选L3锚', '候选Top3（备查）', '候选证据类型']
S5_COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2',
           '处置类', '挂靠型', '字段数', '候选Top3（含分值，全部证据）', '最优候选',
           '最优候选综合分', '最优候选证据类型', '落选原因', '移交层级', '证据明细']
AUD_COLS = ['断言号', '断言内容', '结果', '实测值/证据', '注入反例', '注入复跑结果']

INJECTIONS = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9', 'A10',
              'A11', 'A12', 'A13', 'A14', 'A15', 'A16']

# ── 工具 ────────────────────────────────────────────────────────────────────

def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def check_inputs():
    for path, want in INPUT_MD5.items():
        got = md5(path)
        if got != want:
            raise SystemExit(f'[ABORT] 引用件漂移：{os.path.basename(path)} md5 {got} ≠ 锁定 {want}；'
                             f'上游已变更，中止并回帖报 catalog-lead（派发令③输入基线纪律）')
    print('[REF] 输入件 md5 全部命中（7 件锁定）')


def canon(x):
    """规范化：去括注→去标点/空白→小写→词根归并（固定席@5b5818d 同款）。"""
    x = re.sub(r'[（(].*?[)）]', '', x or '')
    x = re.sub(r'[：:，,；;、\s\|/\\\-_.]', '', x).lower()
    for a, b in SYN:
        x = x.replace(a, b)
    return x


SKEL_CN = {canon(x) for x in SKEL_RAW_CN}


def mk_cn(cn_set):
    out = set()
    for c in cn_set:
        x = canon(c)
        if x and x not in SKEL_CN:
            out.add(x)
    return out


def mk_en(en_set):
    out = set()
    for e in en_set:
        x = e.strip().lower()
        if not x or x in SKEL_EN:
            continue
        for a, b in SYN:
            x = x.replace(a, b)
        if x in SKEL_CN:
            continue
        out.add(x)
    return out


def root_name(x):
    x = canon(x)
    changed = True
    while changed:
        changed = False
        for suf in NAME_SUFFIX:
            if x.endswith(suf) and len(x) > len(suf) + 1:
                x = x[:-len(suf)]
                changed = True
    return x


def name_sim(a, b):
    a, b = root_name(a), root_name(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.85
    return difflib.SequenceMatcher(None, a, b).ratio()


# ── 载入 ────────────────────────────────────────────────────────────────────

def load_catalog():
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True)
    ws = wb.worksheets[0]
    ent = collections.defaultdict(lambda: {
        'cn': set(), 'en': set(), 'db': collections.Counter(),
        'l1': set(), 'l2': set(), 'l3node': set(), 'tabs': set(), 'paths': set(),
    })
    for r in ws.iter_rows(min_row=2, values_only=True):
        e = (r[1] or '').strip()
        if not e:
            continue
        p = [x for x in (r[0] or '').split('/') if x]
        s = ent[e]
        db = (r[22] or '').strip()
        s['paths'].add((r[0] or '').strip())
        s['db'][db] += 1
        if len(p) >= 3:
            s['l1'].add(p[1])
            s['l2'].add((p[1], p[2]))
        if len(p) >= 4:
            s['l3node'].add(p[3])
        if r[24]:
            s['tabs'].add((db + '.' + str(r[24]).strip().lower()).lower())
        if r[9]:
            s['en'].add(str(r[9]).strip().lower())
        if r[8]:
            s['cn'].add(str(r[8]).strip())
    wb.close()
    return dict(ent)


def load_reg614():
    import openpyxl
    wb = openpyxl.load_workbook(REG614, read_only=True)
    ws = wb.worksheets[0]
    r1, r2, r3path = set(), set(), {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        l1 = (r[0] or '').strip()
        l2 = (r[2] or '').strip()
        l3 = (r[6] or '').strip()
        if not l3:
            continue
        r1.add(l1)
        r2.add((l1, l2))
        r3path[l3] = (l1, l2)
    wb.close()
    return r1, r2, r3path


def load_fields():
    tab = collections.defaultdict(lambda: {'cn': set(), 'en': set(), 'rows': 0})
    for r in read_csv(IN_S1):
        k = (r['数据库名'], r['表名'])
        tab[k]['rows'] += 1
        if r['字段英文名']:
            tab[k]['en'].add(r['字段英文名'].strip())
        if r['字段中名']:
            tab[k]['cn'].add(r['字段中名'].strip())
    return tab


def load_slice_scope():
    scope = {}
    for r in read_csv(IN_DISPATCH):
        if r['建议分片归属'] == '片3' and r['数据库名'] and not r['数据库名'].startswith('【'):
            scope[r['数据库名']] = int(r['表数'])
    return scope

# ── 匹配引擎（门控＝固定席@5b5818d；计分＝本单 F2 修复面） ──────────────────

def evaluate(table_row, field_sets, ent, l2map, bucket_n, ecn, een):
    lib, tbl = table_row['数据库名'], table_row['表英文名称']
    l1, l2 = l2map[(lib, tbl)]
    cn, en = mk_cn(field_sets['cn']), mk_en(field_sets['en'])
    tab_key = (lib + '.' + tbl).lower()
    bi = table_row['所属BI业务项']
    cn_name = table_row['表中文名称']
    bn = bucket_n.get((l1, l2), 0)

    out = []
    for e, v in ent.items():
        vcn, ven = ecn[e], een[e]
        if not vcn and not ven:
            continue
        inter = cn & vcn
        ci = len(inter)
        ei = len(en & ven)
        cont = ci / len(cn) if cn else 0.0
        jc = ci / len(cn | vcn) if cn and vcn else 0.0
        je = ei / len(en | ven) if en and ven else 0.0
        # 属性集语义分：固定席@5b5818d evaluate() 同款公式（0.45cont+0.25jc+0.20je+0.10ecov）
        attr = 0.45 * cont + 0.25 * jc + 0.20 * je + 0.10 * (ei / len(en) if en else 0)

        nm = max(name_sim(bi, e), name_sim(cn_name, e))
        # F2.1：目录路径分层区分度计分——(L1,L2) 桶在册实体数越多，命中的区分度越低
        bucket_hit = (l1, l2) in v['l2']
        if bucket_hit:
            path_score, path_n = path_tier(bucket_n[(l1, l2)]), bucket_n[(l1, l2)]
        elif l1 in v['l1']:
            path_score, path_n = PATH_L1_ONLY, 0
        else:
            path_score, path_n = 0.0, 0
        db_hit = 1.0 if v['db'].get(lib, 0) > 0 else 0.0      # F2.2：旁证事件（comp 零权重）
        fam_hit = 1.0 if tab_key in v['tabs'] else 0.0

        ev = set()
        if ci >= 2:
            ev.add('属性集')
        if bucket_hit:
            ev.add('目录路径')
        if db_hit > 0:
            ev.add('同库既有')
        if fam_hit > 0:
            ev.add('目录表名族')
        if nm >= TH['TH_NAME_CTX']:
            ev.add('表名')
        if not ev:
            continue
        non_name = ev - {'表名'}
        if not non_name:
            continue   # R-A30：仅表名命中不入候选

        # F2 计分：db 零权重；path 用分层区分度分
        comp = (W['attr'] * attr + W['nm'] * nm + W['path'] * path_score
                + W['db'] * db_hit + W['fam'] * fam_hit)
        out.append(dict(entity=e, attr=attr, cont=cont, jc=jc, je=je, ci=ci, ei=ei, nm=nm,
                        path=path_score, path_n=path_n, bucket_hit=bucket_hit,
                        db=db_hit, db_rows=v['db'].get(lib, 0), fam=fam_hit, ev=ev,
                        non_name=non_name, comp=comp,
                        inter=sorted(inter),
                        minor=sorted(x for x in inter if len(x) >= 3),
                        paths=sorted(v['paths'])[:3],
                        anchor=''))

    elig = sorted(out, key=lambda x: (-x['comp'], -x['attr'], -x['nm'], x['entity']))
    return elig


def anchor_l3(cand, reg614):
    _, _, r3path = reg614
    for p in cand['paths']:
        segs = [x for x in p.split('/') if x]
        if len(segs) >= 4 and segs[3] in r3path:
            return segs[3]
    return ''


def decide(cands, th=None):
    """固定席@5b5818d decide() 同款三重门：定挂=高/中；低→S5。"""
    th = th or TH
    if not cands:
        return '', '无候选', True
    t = cands[0]
    margin = (t['comp'] - cands[1]['comp']) if len(cands) > 1 else 1.0
    has_minor = len(t['minor']) >= th['TH_MINOR']
    context = (t['nm'] >= th['TH_NAME_CTX']) or (t['fam'] > 0) or (t['db'] > 0)

    if (t['attr'] >= th['TH_ATTR_HI'] and t['ci'] >= th['TH_CI'] and has_minor and context
            and (margin >= th['TH_MARGIN_HI'] or (t['nm'] >= 0.999 and t['attr'] >= 0.90))):
        return '高', 'T4·属性集×第二证据互证', False
    if (t['attr'] >= th['TH_ATTR_MID'] and t['ci'] >= th['TH_CI'] and has_minor and context
            and margin >= th['TH_MARGIN_MID']):
        return '中', 'T4·属性集×第二证据互证', False
    if (t['attr'] >= th['TH_ATTR_LOW'] and t['ci'] >= th['TH_CI'] and has_minor and context):
        return '低', 'T4·证据链偏弱（候选保留供S5参考）', True
    return '低', 'T4·证据链不足以定挂（候选保留供S5参考）', True


def evidence_text(t, reg614):
    if not t:
        return ''
    anc = anchor_l3(t, reg614)
    if t.get('bucket_hit'):
        path_txt = f"目录路径命中（(L1,L2)桶在册{t['path_n']}实体·分层权重{t['path']:.2f}）"
    elif t['path'] > 0:
        path_txt = f"目录路径仅同L1（弱锚{t['path']:.2f}，不构成证据事件）"
    else:
        path_txt = '目录路径未命中'
    db_txt = (f"同库既有登记{t['db_rows']}行（旁证·零权重）" if t['db'] > 0
              else '同库无既有登记')
    parts = [
        f"属性集 实质重合{t['ci']}/{t.get('n_cn', 0)}"
        f"（覆盖比{t['cont']:.2f}·J中文{t['jc']:.2f}·J英文{t['je']:.2f}·综合{t['attr']:.2f}）",
        '重合字段=' + '、'.join(t['minor'][:6]) if t['minor'] else '无长名字段重合',
        path_txt,
        db_txt,
        '目录表名族命中' if t['fam'] > 0 else '目录表名族未命中',
        f"名称相似{t['nm']:.2f}",
    ]
    if anc:
        parts.append(f"614锚点L3「{anc}」")
    parts.append('证据类型=' + '+'.join(sorted(t['ev'])))
    parts.append('在册路径=' + (t['paths'][0] if t['paths'] else '—'))
    return '；'.join(parts)

# ── 向量通道（F6：结构性 0 ＋ 可执行版本判据） ───────────────────────────────

def vector_state(ctx):
    vdir = ctx.get('vector_dir_override') or VECTOR_DIR
    present = os.path.isdir(vdir)
    ver_ok = False
    if present:
        for fn in ('version.json', 'version.txt'):
            p = os.path.join(vdir, fn)
            if os.path.exists(p):
                try:
                    txt = open(p, encoding='utf-8').read()
                except OSError:
                    continue
                m = re.search(r'md5"?\s*[:=]\s*"?([0-9a-fA-F]{32})', txt)
                if m and m.group(1).lower() == ctx['reg614_md5']:
                    ver_ok = True
    return present, ver_ok


DECL_TEXT = ('向量通道：结构性 0（索引未建，通道不存在；此为结构性 0，非实测 0 结论）——'
             '04_知识/目录向量索引/ 目录不存在，build_catalog_index.py 全仓 0 命中，'
             '本批判定不依赖向量召回，只走规则通道＋目录锚点（614 权威源＋业务目录在册 L4）。'
             'R-U4 可执行反例：若该目录出现且其 version.json 声明的索引 md5 == 614 权威源'
             '（业务对象20261105.xlsx）运行期实测 md5 时，本声明返红失效，'
             '本批须改走「向量召回×规则加权」双通道互证并重跑本片。')

# ── 断言框架 ────────────────────────────────────────────────────────────────

class Checker:
    def __init__(self):
        self.checks = []

    def check(self, cond, code, msg):
        self.checks.append((code, 'PASS' if cond else 'FAIL', msg))
        return bool(cond)

# ── 主管道 ──────────────────────────────────────────────────────────────────

def pipeline(ctx):
    rows, s5rows = [], []
    surfaces = {}
    stat_flow = collections.Counter()
    stat_tier = collections.Counter()
    nameonly_cnt = 0
    hit_cnt = 0

    bucket_n = ctx['bucket_n']
    s2 = ctx['s2_slice']
    term = ctx['term']
    l2map = ctx['l2map']
    fields = ctx['fields']
    ent = ctx['ent']
    reg614 = ctx['reg614']

    for idx, r in enumerate(s2, 1):
        key = (r['数据库名'], r['表英文名称'])
        t = term[key]
        final = t['终裁值']
        src_slice = t['源片']
        final_col = t['终裁值列']
        l1, l2 = l2map[key]
        in_flow = final in ('NORMAL', 'T2', 'T1')
        attach = final if final in ('T1', 'T2') else ''

        rec = {
            '序号': idx,
            '数据库名': r['数据库名'],
            '表英文名称': r['表英文名称'],
            '表中文名称': r['表中文名称'],
            '所属BI业务项': r['所属BI业务项'],
            '建议L1': l1,
            '建议L2': l2,
            '处置类': final,
            '处置类来源片': src_slice,
            '终裁值列名': final_col,
            '是否非业务表': r['是否非业务表'],
            '字段数': len(fields[key]['en']),
            '挂靠型': attach,
        }

        if not in_flow:
            rec.update({
                'L4候选': '',
                '候选来源': '出流程（R-A21）',
                '置信度': '不适用',
                '证据指针': (f'处置类={final} → 按 R-A21 不出 L4 匹配面；'
                            f'非业务判定={r["非业务判定(R-A19)"]}；判据层={r["判据层"]}；'
                            f'排除理由={r["排除理由"] or r["仲裁依据"] or "—"}'),
                '是否出流程': '是',
                '是否转S5': '否',
                '候选L3锚': '',
                '候选Top3（备查）': '',
                '候选证据类型': '',
            })
            stat_flow[final] += 1
            rows.append(rec)
            continue

        stat_flow[final] += 1
        cands = evaluate(r, fields[key], ent, l2map, bucket_n, ctx['ecn'], ctx['een'])
        for c in cands:
            c['n_cn'] = len(mk_cn(fields[key]['cn']))
        th_eff = dict(TH)
        if ctx.get('inj_thci2'):
            th_eff['TH_CI'] = 2          # A12 注入：门控常量回归 TH_CI=2
        level, channel, to_s5 = decide(cands, th_eff)
        top = cands[0] if cands else None
        entity = top['entity'] if top else ''
        surfaces[key] = cands
        # A10 注入钩（管线期投毒）：前 4 个有候选行的 top 证据置为仅{'表名'}
        if ctx.get('inj_nameonly') and cands and nameonly_cnt < 4:
            top['ev'] = {'表名'}
            top['non_name'] = set()

        if entity:
            hit_cnt += 1
            if top is not None and top['ev'] == {'表名'}:
                nameonly_cnt += 1

        # F1：8 行撤销中置信采纳 → 转 S5（引擎门控本身亦不再放行；此处落 mandated 原因）
        f1 = F1_DOWNGRADE.get(key)
        # F1 留任：sysmgt_belle_area 按派发令§一/B4 定挂（政策裁定，先例＝MUL-187 必改2-4，留痕见 STAY_NOTE）
        stay = key in F1_STAY
        if stay:
            level, to_s5 = '中', False
            channel = 'T4·属性集×第二证据互证（MUL-185 QC 留任）'
        if f1:
            level, to_s5 = '低', True
            channel = 'T4·证据链不足以定挂（候选保留供S5参考）'
        # F3.4：chain_jit_schedule 两路并存，不单独定挂
        if key == DUAL_KEY and not to_s5:
            to_s5 = True
            level = '低'
            channel = 'T4·两路候选并存（交S5采信）'

        stat_tier[level or '无候选'] += 1

        top3 = ' | '.join(f"{c['entity']}({c['comp']:.2f})" for c in cands[:3]) or '—'

        ev_ptr = evidence_text(top, reg614) if top else (
            f'全目录 {len(ent)} 个在册 L4 均无属性集/目录路径/同库/表名族证据支撑；'
            f'字段面 {len(fields[key]["en"])} 项、BI=「{r["所属BI业务项"]}」')
        if len(fields[key]['en']) < 3:
            ev_ptr += ('；【证据级标注】字段面薄弱（' + str(len(fields[key]['en'])) + '项<3)，'
                       '属性集证据权重受限，判定依赖路径/同库/表名族通道，证据级降为间接')
        if f1:
            ev_ptr += '；' + f1['reason']
        if stay:
            ev_ptr += '；' + STAY_NOTE
        if key == DUAL_KEY:
            ev_ptr += '；' + DUAL_NOTE

        rec.update({
            'L4候选': entity,
            '候选来源': channel,
            '置信度': level,
            '证据指针': ev_ptr,
            '是否出流程': '否',
            '是否转S5': '是' if to_s5 else '否',
            '候选L3锚': anchor_l3(top, reg614) if (top and not to_s5) else '',
            '候选Top3（备查）': top3,
            '候选证据类型': '+'.join(sorted(top['ev'])) if top else '',
        })
        rows.append(rec)

        if to_s5:
            s5rows.append(build_s5_row(rec, key, r, final, attach, l1, l2,
                                       fields, cands, top, entity, top3, f1))

    stats = dict(stat_flow=stat_flow, stat_tier=stat_tier,
                 hit_cnt=hit_cnt, nameonly_cnt=nameonly_cnt,
                 surfaces=surfaces)
    return rows, s5rows, stats


def build_s5_row(rec, key, r, final, attach, l1, l2, fields, cands, top, entity, top3, f1):
    reason = ''
    if f1:
        reason = f1['reason']
        if key == DUAL_KEY:
            reason += '；' + DUAL_NOTE
        return {
            '序号': 0,  # 落盘前统一编号
            '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
            '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'],
            '建议L1': l1, '建议L2': l2,
            '处置类': final, '挂靠型': attach,
            '字段数': len(fields[key]['en']),
            # F1 注：转 S5 时把 9ac763a 原候选名与原分值写入（派发令§一注；MUL-187 同口径）
            '候选Top3（含分值，全部证据）': top3,
            '最优候选': f1['orig_cand'],
            '最优候选综合分': f"{f1['orig_comp']:.4f}",
            '最优候选证据类型': '同库既有+目录路径',
            '落选原因': reason,
            '移交层级': S5_HANDOVER,
            '证据明细': rec['证据指针'],
        }
    if not top:
        reason = '全目录无满足候选准入的在册 L4（无属性集重合、无目录表名族、无目录路径证据）'
    elif len(top['minor']) < TH['TH_MINOR']:
        reason = (f"长名字段重合 {len(top['minor'])} < TH_MINOR {TH['TH_MINOR']}"
                  f"（仅通用短词撞车，不构成实质证据）")
    elif top['attr'] < TH['TH_ATTR_MID']:
        reason = f"属性集语义分 {top['attr']:.2f} < 中置信线 {TH['TH_ATTR_MID']}"
    elif top['ci'] < TH['TH_CI']:
        reason = f"实质字段重合 {top['ci']} < 定挂下限 TH_CI {TH['TH_CI']}"
    else:
        m = top['comp'] - (cands[1]['comp'] if len(cands) > 1 else 0)
        reason = f"缺第二证据（表名/表名族/同库既有）或 top1−top2 分差 {m:.2f} 不足"
    if key == DUAL_KEY:
        reason = DUAL_NOTE
    return {
        '序号': 0,
        '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
        '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'],
        '建议L1': l1, '建议L2': l2,
        '处置类': final, '挂靠型': attach,
        '字段数': len(fields[key]['en']),
        '候选Top3（含分值，全部证据）': top3,
        '最优候选': entity or '（无）',
        '最优候选综合分': f"{top['comp']:.4f}" if top else '0.0000',
        '最优候选证据类型': '+'.join(sorted(top['ev'])) if top else '（无）',
        '落选原因': reason,
        '移交层级': S5_HANDOVER,
        '证据明细': rec['证据指针'],
    }

# ── 断言组（MUL-192 验收断言 B1–B11 映射见各断言首注） ──────────────────────

def run_assertions(ctx, rows, s5rows, stats):
    ck = Checker()
    scope = ctx['scope']
    term = ctx['term']
    ent = ctx['ent']
    reg614 = ctx['reg614']
    s2_keys = {(r['数据库名'], r['表英文名称']) for r in ctx['s2_slice']}
    stat_flow = stats['stat_flow']

    by_db = collections.Counter(r['数据库名'] for r in rows)
    exp_total = sum(scope.values())

    # B1 —— A1 行数=53 且逐库计数与分派表一致
    ck.check(len(rows) == exp_total and len(rows) == 53, 'A1',
             f'行数 {len(rows)}=={exp_total}(分派表合计)==53')
    ck.check(all(by_db[d] == n for d, n in scope.items()), 'A1b',
             '逐库计数 ' + '，'.join(f'{d}={by_db.get(d,0)}/{n}' for d, n in sorted(scope.items())))
    # B1 —— A1c 键集与 S2 片3 双向差集=0
    row_keys = {(r['数据库名'], r['表英文名称']) for r in rows}
    d_ab = s2_keys - row_keys
    d_ba = row_keys - s2_keys
    ck.check(not d_ab and not d_ba, 'A1c',
             f'键集与 S2 片3 双向差集 主件缺{len(d_ab)}/主件多{len(d_ba)}（须双 0）')

    # B2 —— A2 join 终裁值 53/53 mismatch 0；分布 NORMAL29/T2 21/EXCLUDE 3/T1 0
    mism = [r['表英文名称'] for r in rows
            if term[(r['数据库名'], r['表英文名称'])]['终裁值'] != r['处置类']]
    ck.check(not mism and sum(stat_flow.values()) == len(rows) == 53, 'A2',
             f"join 权威列终裁值 53/53 mismatch={len(mism)}；分布 "
             f"NORMAL={stat_flow.get('NORMAL',0)}/T1={stat_flow.get('T1',0)}/"
             f"T2={stat_flow.get('T2',0)}/EXCLUDE={stat_flow.get('EXCLUDE',0)} 合计 53")

    # B3 —— A3 出流程=3（仅 EXCLUDE）＋逐行排除理由＋候选面留空；进面 50
    out_rows = [r for r in rows if r['是否出流程'] == '是']
    a3_bad = []
    for r in out_rows:
        if r['处置类'] != 'EXCLUDE' or r['L4候选'] or r['候选L3锚'] or not r['证据指针']:
            a3_bad.append((r['表英文名称'], '出流程行口径违例'))
        if '排除理由=' in r['证据指针'] and r['证据指针'].endswith('排除理由=—'):
            a3_bad.append((r['表英文名称'], '排除理由空'))
    in_flow_rows = [r for r in rows if r['是否出流程'] == '否']
    ck.check(len(out_rows) == 3 and not a3_bad and len(in_flow_rows) == 50, 'A3',
             f'出流程 {len(out_rows)} 行（仅 EXCLUDE）逐行有排除理由且候选面留空；进面 {len(in_flow_rows)} 行'
             + ('；违例=' + str(a3_bad[:3]) if a3_bad else ''))

    # B4 —— A4 定挂面=1 行（sysmgt_belle_area）；转S5=49；S5 键集与主件相等且行证据必填非空
    fixed_rows = [r for r in rows if r['是否转S5'] == '否' and r['是否出流程'] == '否'
                  and r['L4候选']]
    s5_keys = [(r['数据库名'], r['表英文名称']) for r in s5rows]
    main_s5 = [(r['数据库名'], r['表英文名称']) for r in rows if r['是否转S5'] == '是']
    s5_full = all(all(x.get(c) for c in ('表英文名称', '表中文名称', '候选Top3（含分值，全部证据）',
                                         '落选原因', '移交层级', '证据明细')) for x in s5rows)
    stay_ok = (len(fixed_rows) == 1 and fixed_rows[0]['L4候选'] == '百丽-平台地址库映射信息'
               and {(r['数据库名'], r['表英文名称']) for r in fixed_rows} == F1_STAY)
    ck.check(stay_ok and len(s5_keys) == 49 and set(s5_keys) == set(main_s5)
             and len(s5_keys) == len(set(s5_keys)) and s5_full, 'A4',
             f'定挂面 {len(fixed_rows)} 行==sysmgt_belle_area（留任）；转S5 {len(main_s5)} 行；'
             f'S5 清单 {len(s5_keys)} 行键集相等不重不漏；S5 行证据必填校验='
             + ('全非空' if s5_full else '存在空缺'))

    # B7/F5 —— A5 R-N5 四列校验（L4候选／候选L3锚／候选Top3解析名／S5最优候选）＋在册例外逐条留痕
    bad_names, preserved = [], []
    def rn5(col, v, in_reg_fn):
        if not v:
            return
        if RN5.match(v):
            return
        if in_reg_fn(v):
            preserved.append((col, v))
        else:
            bad_names.append((col, v))
    for r in rows:
        rn5('L4候选', r['L4候选'], lambda v: v in ent)
        rn5('候选L3锚', r['候选L3锚'], lambda v: v in reg614[2])
        for seg in (r['候选Top3（备查）'] or '').split(' | '):
            seg = seg.strip()
            if not seg or seg == '—':
                continue
            nm = re.sub(r'\([\d.]+\)$', '', seg).strip()
            rn5('候选Top3（备查）', nm, lambda v: v in ent)
    for r in s5rows:
        v = (r['最优候选'] or '').strip()
        if v and not v.startswith('（'):
            rn5('最优候选', v, lambda x: x in ent)
    ok5 = not bad_names
    ck.check(ok5, 'A5',
             'R-N5 ^[一-龥A-Za-z0-9_]+$ 四列闭合校验：违规 ' + str(len(bad_names))
             + '；引用在册名保真例外 ' + str(len(preserved)) + ' 条'
             + ('：' + '；'.join(f'{c}=「{v}」' for c, v in preserved) if preserved else '')
             + ('；违规=' + str(bad_names[:3]) if bad_names else ''))

    # F6/Q9 —— A6 向量通道结构性 0 ＋ 可执行版本判据（禁恒真）
    vec_present, ver_ok = vector_state(ctx)
    decl_ok = ('结构性 0' in ctx['decl_text'] and '非实测 0' in ctx['decl_text']
               and '反例' in ctx['decl_text'])
    ok6 = decl_ok and ctx['build_script_hits'] == 0 and not (vec_present and ver_ok)
    ck.check(ok6, 'A6',
             f'向量通道＝结构性 0（目录存在={vec_present}，版本判据 md5==614 权威源实测 '
             f'{ctx["reg614_md5"][:8]}… 命中={ver_ok}）；build_catalog_index.py 全仓命中='
             f'{ctx["build_script_hits"]}；声明含结构性 0 措辞与可执行反例={decl_ok}；'
             f'注入返红条件：目录出现且 version 声明 md5==614 权威源实测 md5 → 本条 FAIL')

    # A7 进出流程口径：出流程=仅EXCLUDE；进面=NORMAL+T2+T1
    a7_bad = [r['表英文名称'] for r in rows
              if (r['是否出流程'] == '是') != (r['处置类'] == 'EXCLUDE')]
    ck.check(not a7_bad, 'A7',
             '进出流程口径（进面=NORMAL+T2+T1／出流程=仅EXCLUDE）：违例 ' + str(len(a7_bad))
             + (str(a7_bad[:3]) if a7_bad else '')
             + f"；出流程 {stat_flow.get('EXCLUDE',0)} 行全部登记排除理由")

    # A8 挂靠型列：T1/T2 行记型，其余留空
    a8_bad = []
    for r in rows:
        exp = r['处置类'] if r['处置类'] in ('T1', 'T2') else ''
        if r['挂靠型'] != exp:
            a8_bad.append((r['表英文名称'], r['挂靠型'], exp))
    ck.check(not a8_bad, 'A8',
             f"挂靠型列：T1={stat_flow.get('T1',0)}／T2={stat_flow.get('T2',0)} 行记型；"
             + ('违例=' + str(a8_bad[:3]) if a8_bad else '逐行合格'))

    # B9 —— A9 幂等：与盘上在件逐格比对（首跑无在件则登记，由交付前双跑复核）
    prev = ctx.get('prev_main')
    if prev is None:
        ck.check(True, 'A9', '幂等：本次为首跑（盘上无在件），幂等由交付前连跑两次 md5 一致复核')
    else:
        same = (len(prev) == len(rows) and all(
            all(str(prev[i].get(k, '')) == str(rows[i].get(k, '')) for k in MAIN_COLS)
            for i in range(len(prev))))
        ck.check(same, 'A9', f'幂等：与盘上在件 {len(prev)} 行×{len(MAIN_COLS)} 列逐格比对（str 归一）='
                             + ('一致' if same else '存在差异'))

    # B5/F4 —— A10 R-A30：仅表名承重行=0（注入：≥4 行 ev 置仅{'表名'} → 占比超阈返红）
    hits = stats['hit_cnt']
    ratio = (stats['nameonly_cnt'] / hits) if hits else 0.0
    ck.check(stats['nameonly_cnt'] == 0 and ratio <= TH['TH_NAME_ONLY_MAX'], 'A10',
             f'R-A30 反表名自证：有候选行 {hits}，仅表名承重 {stats["nameonly_cnt"]} 行'
             f'（占比 {ratio:.3f} ≤ {TH["TH_NAME_ONLY_MAX"]}）；'
             f'注入反例：把候选 ev 置为仅{{表名}}×4 → 占比 4/{hits}>0.05 → 返红')

    # B5/§二.4 —— A11 attr<TH_ATTR_MID 候选不得入中置信＋去常量结构不变量
    surfaces = stats['surfaces']
    mid_bad = []
    for r in rows:
        if r['置信度'] == '中' and (r['数据库名'], r['表英文名称']) not in POLICY_KEYS:
            c = surfaces[(r['数据库名'], r['表英文名称'])][0]
            if c['attr'] < TH['TH_ATTR_MID']:
                mid_bad.append((r['表英文名称'], c['attr']))
    stay_rows = [r['表英文名称'] for r in rows
                 if (r['数据库名'], r['表英文名称']) in F1_STAY]
    low_in = []
    for r in rows:
        srf = surfaces.get((r['数据库名'], r['表英文名称'])) or []
        if r['是否出流程'] == '否' and r['置信度'] in ('中', '高') and srf \
                and srf[0]['attr'] < TH['TH_ATTR_LOW']:
            low_in.append((r['表英文名称'], r['置信度'], r['是否转S5']))
    probe_bad = 0
    if surfaces:
        some_key = next(iter(surfaces))
        if surfaces[some_key]:
            c0 = surfaces[some_key][0]
            recomputed = (W['attr'] * c0['attr'] + W['nm'] * c0['nm'] + W['path'] * c0['path']
                          + W['db'] * c0['db'] + W['fam'] * c0['fam'])
            if abs(recomputed - c0['comp']) > 1e-9:
                probe_bad += 1
    struct_ok = (W['db'] == 0.0 and max(w for _, w in PATH_TIERS) < 1.0 and probe_bad == 0)
    zero_attr = []
    for r in rows:
        srf = surfaces.get((r['数据库名'], r['表英文名称'])) or []
        if r['是否出流程'] == '否' and srf and srf[0]['attr'] < 0.05:
            zero_attr.append((r['表英文名称'], srf[0]['attr']))
    ck.check(not mid_bad and not low_in and struct_ok, 'A11',
             f'attr<TH_ATTR_MID {TH["TH_ATTR_MID"]} 候选不得入中置信：违例 {len(mid_bad)}'
             f'（引擎判定面；政策裁定行 {len(stay_rows)} 行单列留痕，政策行依 R-A37 @bdb2bd4）；'
             f'attr<TH_ATTR_LOW 行入定挂面：{len(low_in)}；attr<0.05 弱属性候选 {len(zero_attr)} 行'
             f'全部转S5；去常量结构：同库既有权重={W["db"]:.2f}（0.00=旁证），'
             f'路径分层最大档 {max(w for _, w in PATH_TIERS):.2f}<1.0，comp 探针失配 {probe_bad}；'
             f'注入反例（B5 原文）：把同库既有权重调回 0.15＋路径回 1.0 常量 → 结构失配+底分回归 → 返红')

    # B6/F3.1 —— A12 门控三重门：常量与固定席@5b5818d 逐键相等＋重放一致（政策裁定行单列）
    th_diff = {k: (TH[k], FIXED_SEAT_TH[k]) for k in FIXED_SEAT_TH if TH[k] != FIXED_SEAT_TH[k]}
    replay_bad = []
    sens = 0
    policy_checked = 0
    for r in rows:
        k = (r['数据库名'], r['表英文名称'])
        if r['是否出流程'] == '否' and k in surfaces:
            if k in POLICY_KEYS:
                policy_checked += 1
                continue
            lv, _, t5 = decide(surfaces[k], FIXED_SEAT_TH)
            lv2, _, t52 = decide(surfaces[k], dict(FIXED_SEAT_TH, TH_CI=2))
            if lv != r['置信度'] or t5 != (r['是否转S5'] == '是'):
                replay_bad.append(k[1])
            if (lv, t5) != (lv2, t52):
                sens += 1
    ck.check(not th_diff and not replay_bad, 'A12',
             f'门控来源＝固定席引擎@5b5818d：常量逐键 diff={len(th_diff)}'
             + (str(th_diff) if th_diff else '')
             + f'；三重门（TH_ATTR_HI/MID/LOW={TH["TH_ATTR_HI"]}/{TH["TH_ATTR_MID"]}/'
               f'{TH["TH_ATTR_LOW"]}＋TH_CI={TH["TH_CI"]}＋TH_MINOR={TH["TH_MINOR"]}）'
               f'重放引擎判定行与落盘一致={len(replay_bad) == 0}'
               f'（政策裁定行 {policy_checked} 行单列留痕，不进重放）；'
               f'TH_CI 3→2 敏感行 {sens}；'
               f'注入反例：TH_CI 调回 2 → 常量一致性失配（＋敏感行改判）→ 返红')

    # B6/F3.2 —— A13 SKEL 与固定席逐词 diff=0
    dcn = set(SKEL_RAW_CN) ^ set(FIXED_SEAT_SKEL_RAW_CN)
    den = SKEL_EN ^ FIXED_SEAT_SKEL_EN
    ck.check(not dcn and not den, 'A13',
             f'SKEL 与固定席@5b5818d 逐词 diff：CN 多/少 {sorted(dcn) if dcn else 0}，'
             f'EN 差 {sorted(den) if den else 0}（须双 0）；'
             f'「唯一标识/是否可用」未入掩码表——固定席亦未入库，依据 R-A38 @bdb2bd4，'
             f'由 TH_CI=3＋TH_MINOR=2 门控拦阻'
             f'（逐词 diff=0 优先，不凭印象增删）；注入反例：掩码表增词「唯一标识」→ diff≠0 → 返红')

    # F3.4 —— A14 chain_jit_schedule 两路并存转 S5，不单独定挂
    dual_rows = [r for r in rows if (r['数据库名'], r['表英文名称']) == DUAL_KEY]
    dual_ok = (len(dual_rows) == 1 and dual_rows[0]['是否转S5'] == '是'
               and dual_rows[0]['置信度'] == '低'
               and '两路候选并存' in dual_rows[0]['证据指针'])
    ck.check(dual_ok, 'A14',
             'chain_jit_schedule 两路候选并存转 S5（不单独定挂，与 MUL-187 必改2-4 口径一致）；'
             '注入反例：该行改定挂（转S5=否）→ 返红')

    # F1 —— A15 8 行降级落选原因归类词逐条在位
    f1_missing = []
    for r in s5rows:
        k = (r['数据库名'], r['表英文名称'])
        if k in F1_DOWNGRADE:
            cat = F1_DOWNGRADE[k]['cat']
            if cat.split('＋')[0] not in r['落选原因'] and cat not in r['落选原因']:
                f1_missing.append((k[1], cat))
            if r['最优候选'] != F1_DOWNGRADE[k]['orig_cand']:
                f1_missing.append((k[1], '原候选名未保留'))
    ck.check(len(f1_missing) == 0 and all(
        (k in {(x['数据库名'], x['表英文名称']) for x in s5rows}) for k in F1_DOWNGRADE), 'A15',
             'F1 降级 8 行全部在 S5 清单且落选原因带归类（主语错配/零属性证据/R-A30 表名自证）'
             '与原候选名留档；缺失=' + str(f1_missing[:3]))

    # F2.3 —— A16 证据列语义自洽：主件列名=候选证据类型（未采纳不称「采纳」）
    ck.check('采纳候选证据类型' not in MAIN_COLS and '候选证据类型' in MAIN_COLS
             and all(('候选证据类型' in r) for r in rows), 'A16',
             '主件证据列已改名「候选证据类型」（MUL-185 F2.3：转 S5 行不得称「采纳」），'
             '列语义＝候选（含未采纳转S5 行）的证据类型，自证件 A16 声明；'
             '注入反例：恢复旧列名「采纳候选证据类型」→ 返红')

    return ck

# ── 注入反例（每条断言一个可失败性证明；管线期投毒＋落盘面投毒两段） ──────────

def apply_ctx_injection(inj, ctx):
    if inj == 'A6':
        d = tempfile.mkdtemp(prefix='inj_vec_', dir=ctx.get('tmp_dir'))
        with open(os.path.join(d, 'version.json'), 'w', encoding='utf-8') as f:
            f.write('{"source": "业务对象20261105.xlsx", "md5": "' + ctx['reg614_md5'] + '"}')
        ctx['vector_dir_override'] = d
    elif inj == 'A10':
        ctx['inj_nameonly'] = True
    elif inj == 'A11':
        W['db'] = 0.15                      # B5 原文注入：同库既有权重调回 0.15
        PATH_TIERS[:] = [(float('inf'), 1.0)]   # 路径回 1.0 常量（9ac763a 回归）
    elif inj == 'A12':
        ctx['inj_thci2'] = True
        TH['TH_CI'] = 2
    elif inj == 'A13':
        SKEL_RAW_CN.append('唯一标识')       # 掩码表增词 → 与固定席 diff≠0
        SKEL_CN.add(canon('唯一标识'))
    elif inj == 'A16':
        MAIN_COLS[MAIN_COLS.index('候选证据类型')] = '采纳候选证据类型'


def apply_row_injection(inj, ctx, rows, s5rows):
    if inj == 'A1':
        if rows:
            rows.pop()
    elif inj == 'A2':
        for r in rows:
            if r['处置类'] == 'EXCLUDE':
                r['处置类'] = 'NORMAL'
                break
    elif inj == 'A3':
        for r in rows:
            if r['是否出流程'] == '是':
                r['证据指针'] = r['证据指针'].rsplit('排除理由=', 1)[0] + '排除理由=—'
                break
    elif inj == 'A4':
        if s5rows:
            s5rows.pop()
    elif inj == 'A5':
        for r in rows:
            if r['是否出流程'] == '否' and r['L4候选']:
                r['L4候选'] = '伪名@X#'
                break
    elif inj == 'A7':
        for r in rows:
            if r['处置类'] == 'EXCLUDE':
                r['是否出流程'] = '否'
                break
    elif inj == 'A8':
        for r in rows:
            if r['处置类'] == 'NORMAL':
                r['挂靠型'] = 'T2'
                break
    elif inj == 'A9':
        if not ctx.get('prev_main'):
            ctx['prev_main'] = [{k: r.get(k, '') for k in MAIN_COLS} for r in rows]
        for r in ctx['prev_main']:
            r['证据指针'] = r.get('证据指针', '') + '（注入扰动）'
            break
    elif inj == 'A14':
        for r in rows:
            if (r['数据库名'], r['表英文名称']) == DUAL_KEY:
                r['是否转S5'] = '否'
                break
    elif inj == 'A15':
        for r in s5rows:
            if (r['数据库名'], r['表英文名称']) in F1_DOWNGRADE:
                r['落选原因'] = '证据不足'
                break

# ── 写盘（白名单路径唯一出口） ──────────────────────────────────────────────

def write_outputs(rows, s5rows, checks, inj_results):
    cols = MAIN_COLS
    with open(OUT_MAIN, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows([{k: r.get(k, '') for k in cols} for r in rows])

    with open(OUT_S5, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=S5_COLS, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        for i, r in enumerate(s5rows, 1):
            r['序号'] = i
            w.writerow({k: r.get(k, '') for k in S5_COLS})

    with open(OUT_AUD, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=AUD_COLS, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        for code, status, msg in checks:
            inj = f'python3 审计/S3_片3_执行脚本.py --inject {code}' if code in INJECTIONS else '—'
            w.writerow({'断言号': code, '断言内容': msg, '结果': status,
                        '实测值/证据': '见断言内容', '注入反例': inj,
                        '注入复跑结果': inj_results.get(code, '（本次未复跑）')})

# ── 装载上下文 ──────────────────────────────────────────────────────────────

_STORE = {}   # 进程级缓存：重型输入（Excel 目录/CSV）进程内只读一次，注入间共享（均只读面）


def _load_store():
    if _STORE:
        return _STORE
    scope = load_slice_scope()
    assert set(scope) == {'outside_interface_db', 'crm_gateway', 'app_dcp', 'mdm_db',
                          'scs_tds', 'oauth_center', 'ai'}, f'片3 库集异常：{sorted(scope)}'
    assert scope == {'outside_interface_db': 30, 'crm_gateway': 13, 'app_dcp': 4,
                     'mdm_db': 2, 'scs_tds': 2, 'oauth_center': 1, 'ai': 1}, f'分派表逐库计数异常：{scope}'

    s2_all = read_csv(IN_S2)
    assert len(s2_all) == 292, f'S2 行数异常 {len(s2_all)}'
    s2_slice = [r for r in s2_all if r['数据库名'] in scope]
    assert len(s2_slice) == 53, f'片3 抽取行数异常 {len(s2_slice)}'

    term_all = read_csv(IN_TERM)
    term = {(r['数据库名'], r['表英文名称']): r for r in term_all}
    assert len(term_all) == 292 and len(term) == 292, '终裁映射行数异常'
    miss = [k for k in ((r['数据库名'], r['表英文名称']) for r in s2_slice) if k not in term]
    assert not miss, f'键不齐（命中<53）：{miss[:5]}'

    l2map = {(r['数据库名'], r['表英文名称']): (r['建议L1'], r['建议L2'])
             for r in read_csv(IN_L2)}
    ent = load_catalog()
    # F2.1：每 (L1,L2) 桶的在册实体数（区分度分母）
    bucket_n = collections.Counter()
    for v in ent.values():
        for k2 in v['l2']:
            bucket_n[k2] += 1
    _STORE.update(scope=scope, s2_slice=s2_slice, term=term, l2map=l2map,
                  fields=load_fields(), ent=ent, reg614=load_reg614(),
                  bucket_n=bucket_n,
                  ecn={e: mk_cn(v['cn']) for e, v in ent.items()},
                  een={e: mk_en(v['en']) for e, v in ent.items()},
                  reg614_md5=md5(REG614),
                  build_script_hits=sum(len(files) for _, _, files in os.walk(ROOT)
                                        for fn in files if fn == 'build_catalog_index.py'))
    return _STORE


def build_ctx(tmp_dir=None):
    ctx = dict(_load_store())
    ctx.update(reg614_md5=_STORE['reg614_md5'],
               build_script_hits=_STORE['build_script_hits'],
               decl_text=DECL_TEXT, prev_main=None,
               inj_vector_present=False, tmp_dir=tmp_dir)
    return ctx

# ── 入口 ────────────────────────────────────────────────────────────────────

def load_prev_main():
    if not os.path.exists(OUT_MAIN):
        return None
    return read_csv(OUT_MAIN)


def run_one(ctx, inj=None):
    if inj:
        apply_ctx_injection(inj, ctx)
    rows, s5rows, stats = pipeline(ctx)
    if inj:
        apply_row_injection(inj, ctx, rows, s5rows)
    ck = run_assertions(ctx, rows, s5rows, stats)
    return rows, s5rows, stats, ck


ctx_inj_result = {}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    tmp_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_inj_tmp')
    os.makedirs(tmp_dir, exist_ok=True)
    try:
        _main_body(mode, tmp_dir)
    finally:
        import shutil
        shutil.rmtree(tmp_dir, ignore_errors=True)   # 注入临时文件零残留（B10）


def _main_body(mode, tmp_dir):
    check_inputs()

    if mode == '--inject':
        inj = sys.argv[2]
        assert inj in INJECTIONS, f'未知注入号 {inj}'
        ctx = build_ctx(tmp_dir)
        ctx['prev_main'] = None
        rows, s5rows, stats, ck = run_one(ctx, inj=inj)
        fails = {c for c, s, m in ck.checks if s == 'FAIL'}
        hit = 'PASS' if inj in fails else 'FAIL'
        print(f'[注入 {inj}] 预期使 {inj} 转FAIL → 实际转FAIL={inj in fails}，'
              f'本注入引发 FAIL 集={sorted(fails)} → 注入验证={hit}')
        sys.exit(0 if inj in fails else 1)

    if mode == '--selfcheck':
        results = {}
        for inj in INJECTIONS:
            reset_runtime()
            c2 = build_ctx(tmp_dir)
            r2, s52, st2, ck2 = run_one(c2, inj=inj)
            fails = {c for c, s, m in ck2.checks if s == 'FAIL'}
            results[inj] = ('如期FAIL' if inj in fails else '未FAIL(断言恒真风险!)') + \
                f"｜引发 FAIL 集={','.join(sorted(fails))}"
            print(f'[注入 {inj}] {results[inj]}')
        reset_runtime()
        ctx_inj_result.update(results)
        ctx_inj_result['A1b'] = results['A1'].replace('如期FAIL', '如期FAIL(A1 同注入：删行使键集同失)')
        base_ctx = build_ctx(tmp_dir)
        base_ctx['prev_main'] = load_prev_main()
        rows, s5rows, stats, ck = run_one(base_ctx)
        fails = [c for c, s, m in ck.checks if s == 'FAIL']
        write_outputs(rows, s5rows, ck.checks, ctx_inj_result)
        print(f"[BASE] 断言 {len(ck.checks)} 条，FAIL={fails if fails else '无（全绿）'}")
        print('[WRITE] ' + OUT_MAIN)
        print('[WRITE] ' + OUT_S5)
        print('[WRITE] ' + OUT_AUD)
        sys.exit(1 if fails else 0)

    # 正式跑
    ctx = build_ctx(tmp_dir)
    ctx['prev_main'] = load_prev_main()
    rows, s5rows, stats, ck = run_one(ctx)
    fails = [c for c, s, m in ck.checks if s == 'FAIL']
    write_outputs(rows, s5rows, ck.checks, ctx_inj_result)
    print(f'[WRITE] {OUT_MAIN} {len(rows)} 行')
    print(f'[WRITE] {OUT_S5} {len(s5rows)} 行')
    print(f'[WRITE] {OUT_AUD} {len(ck.checks)} 条断言')
    print('[处置类终裁分布（join 权威列）]', dict(stats['stat_flow']))
    print('[置信度分布]', dict(stats['stat_tier']))
    in_flow = sum(1 for r in rows if r['是否出流程'] == '否')
    print(f"[命中] {stats['hit_cnt']}/{in_flow} · 仅表名承重 {stats['nameonly_cnt']}")
    print(f'[断言] FAIL={fails if fails else "无（全绿）"}')
    sys.exit(1 if fails else 0)


def reset_runtime():
    """selfcheck 注入间复位：门控/权重/掩码表/列名回申报态。"""
    TH.update(FIXED_SEAT_TH)
    W['db'] = 0.0
    PATH_TIERS[:] = [(20, 0.90), (100, 0.65), (250, 0.45), (float('inf'), 0.30)]
    SKEL_RAW_CN[:] = list(FIXED_SEAT_SKEL_RAW_CN)
    SKEL_EN.clear()
    SKEL_EN.update(FIXED_SEAT_SKEL_EN)
    global SKEL_CN
    SKEL_CN = {canon(x) for x in SKEL_RAW_CN}
    if '候选证据类型' not in MAIN_COLS:
        MAIN_COLS[MAIN_COLS.index('采纳候选证据类型')] = '候选证据类型'


if __name__ == '__main__':
    main()
