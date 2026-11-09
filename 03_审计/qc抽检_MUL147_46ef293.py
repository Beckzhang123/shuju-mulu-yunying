#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-147 S2片3 QC 抽检记录生成器（脚本实测现写，禁手填报数）
规则：qc 规则包/00_总纲_QC分层.md §4（25% 红线＋四档，取最高档）
档位判定：S2 环节近 3 份裁定含 FAIL（抽检记录_MUL113_P1S2{,-增量,-二次增量,-三次增量}.csv）
          → 「高 FAIL 史环节」30% 档 → 53×0.30=15.9 → 向上取整 16，本席实抽 18（34.0%）
"""
import csv, pickle, re, collections, hashlib, os

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261109_第2.3批_跨域挂载'
PROD = f'{TASK}/产物/S2_表画像_片3.csv'
SRC_XLSX = f'{TASK}/输入/需要挂载的表20261109_第2.3批.xlsx'
OUT = f'{ROOT}/03_审计/抽检记录_MUL-147_46ef293_20261109.csv'
DBS = ['outside_interface_db', 'crm_gateway', 'app_dcp', 'mdm_db', 'scs_tds', 'oauth_center', 'ai']

# ---- 字段源（输入 xlsx 实测）----
import openpyxl
ws = openpyxl.load_workbook(SRC_XLSX, read_only=True)['Sheet1']
SRC = collections.defaultdict(list)
for r in ws.iter_rows(min_row=2, values_only=True):
    if r[6] in DBS:
        SRC[(r[6], r[0])].append((str(r[2] or ''), str(r[3] or '')))

rows = list(csv.DictReader(open(PROD, encoding='utf-8-sig')))
IDX = {(r['数据库名'], r['表英文名称']): r for r in rows}

OP = re.compile(r'(create_?by|update_?by|create_?user|update_?user|created_?user|updated_?user'
                r'|creator|modifier|建档人|创建人|修改人|操作人|审核人)', re.I)
SYNC = re.compile(r'(sync|batch|is_sync)', re.I)
WRITE = re.compile(r'(登记|维护|录入|配置|新增|修改|填写)')
SENT = re.compile(r'^(.+?)在(.+?)下(.+?)，用于(.+)$')
HUMAN = set('电商运营专员 售后客服 物流专员 营销运营专员 商品数据管理员 商品管理员 核价专员 采购专员'.split())

# 抽检 18 张（30% 档下限 16，实抽 18）
SAMPLE = [
    ('outside_interface_db', 'tbl_platform_push_message'),
    ('outside_interface_db', 'platform_push_message'),
    ('outside_interface_db', 'platform_push_message_history'),
    ('crm_gateway', 'tbl_api_history'),
    ('scs_tds', 'tds_file'),
    ('outside_interface_db', 'sysmgt_user'),
    ('outside_interface_db', 'base_code_dict'),
    ('outside_interface_db', 'sysmgt_privilege'),
    ('app_dcp', 'dcp_mpush_sql_cfg'),
    ('crm_gateway', 'tbl_user'),
    ('crm_gateway', 'tbl_stage_info'),
    ('crm_gateway', 'tbl_group_stages'),
    ('crm_gateway', 'tbl_group_variables'),
    ('mdm_db', 'ecommerce_brand_detail_mdm_relation'),
    ('scs_tds', 'seal_info'),
    ('mdm_db', 'express_company'),
    ('outside_interface_db', 'sysmgt_belle_area'),
    ('outside_interface_db', 'taobao_consign'),
]
assert len(SAMPLE) == 18 and len(SAMPLE) / len(rows) >= 0.30


def fields(k):
    return SRC[k]


def has_op(k):
    return any(OP.search(a) or OP.search(b) for a, b in fields(k))


def assess(k):
    """四项（总纲 §4.1）：①主语/主体 ②BI 命名 ③非业务判定字段证据 ④场景句维度指标"""
    r = IDX[k]
    cn = [b for a, b in fields(k)]
    en = [a for a, b in fields(k)]
    m = SENT.match(r['一句话业务场景'])
    subj, act = (m.group(1), m.group(3)) if m else ('', '')
    fin, nb, bi = r['终裁处置'], r['是否非业务表'], r['所属BI业务项']

    # ①主语/主体
    if subj in HUMAN and WRITE.search(act) and not has_op(k):
        s1 = f'疑失配（{subj} 写动作「{act[:14]}…」但 0 个操作人字段）'
    elif subj in HUMAN and not has_op(k):
        s1 = f'可接受（{subj} 为业务口径主语，表为同步落库，字段有同步列）'
    else:
        s1 = f'匹配（{subj}）'

    # ②BI 命名
    if nb == '是':
        s2 = 'BI=无（技术实现表）·受互斥规则约束'
    elif r['表中文名称'].strip() == bi.strip():
        s2 = 'BI 与中文名逐字相同（F5 弱证据）'
    else:
        s2 = f'实质命名「{bi}」'

    # ③非业务判定是否有字段形态证据
    s3 = f'终裁={fin}｜R-A21={r["处置类(R-A21)"]}｜R-A19={r["非业务判定(R-A19)"]}｜层={r["判据层"]}｜字段 {len(cn)} 个'

    # ④场景句维度/指标是否在字段清单中可寻
    dims = [w for w in re.findall(r'[一-龥]{2,6}', act) if len(w) >= 2]
    miss = [d for d in dims if not any(d in c or c in d for c in cn if c)]
    s4 = f'字段可寻 {len(dims)-len(miss)}/{len(dims)}' + (f'；未直命中={miss}' if miss else '')

    return s1, s2, s3, s4, r


out = [['编号', '抽样分层', '数据库名', '表英文名称', '表中文名称', '终裁处置', '是否非业务表',
        '①主语/主体与表实际使用主体', '②BI 命名准确性', '③非业务判定的字段形态证据',
        '④场景句维度/指标与字段一致性', '本席判定', '证据摘要']]

VERD = {
    ('outside_interface_db', 'tbl_platform_push_message'): ('PASS', '9 字段无业务单号/店铺/单据状态，EXCLUDE 有字段证据；与同族 12 字段版本 diff 支持区别判定'),
    ('outside_interface_db', 'platform_push_message'): ('**FAIL·违 V16**', '与 platform_push_message_history 字段集 12/12 全等＝同构对，skill §8 断言6 要求「是否非业务表」与 BI 根名必须统一；本行=否/平台订单消息，对端=是/无 → 违例'),
    ('outside_interface_db', 'platform_push_message_history'): ('**FAIL·违 V16**', '同上，对端 platform_push_message 同构；本行=是/无'),
    ('crm_gateway', 'tbl_api_history'): ('PASS', 'history_version/is_in_service＋审计人时间，无业务内容字段，EXCLUDE 成立'),
    ('scs_tds', 'tds_file'): ('PASS', '文件存储元数据（路径/大小/OSS桶/分片）＋关联工单ID，无业务内容，EXCLUDE 成立'),
    ('outside_interface_db', 'sysmgt_user'): ('PASS', '§4.3#4 权限账户/登录凭据；字段 USER_NAME/PASSWORD/EMAIL/ENABLED_FLAG，T2 有字段证据'),
    ('outside_interface_db', 'base_code_dict'): ('PASS', 'code+value+sort+valid_flag 技术字典形态，T2 成立；R-A19=业务表仅信号（L2≥3 由「编码类型/编码key/编码值」命中，属正则过判）'),
    ('outside_interface_db', 'sysmgt_privilege'): ('PASS', '仅 USER_ID/ROLE_ID 双侧外键＋审计，纯关联表 T2 成立'),
    ('app_dcp', 'dcp_mpush_sql_cfg'): ('次要', 'T1→T2 推翻理由成立（无指标值/统计期，仅取数SQL）；但「是否非业务表」随 T2 改「是」，下游 catalog-mount 将剔除'),
    ('crm_gateway', 'tbl_user'): ('PASS', '仅 username/password 两字段，陷阱6 最小语义判，T2 成立'),
    ('crm_gateway', 'tbl_stage_info'): ('PASS', 'stage_code/stage_name/stage_address 环境字典，T2 成立'),
    ('crm_gateway', 'tbl_group_stages'): ('PASS', '与 tbl_stage_info 同中文名，diff 少 stage_address/tenant_id，同判 T2 族内一致'),
    ('crm_gateway', 'tbl_group_variables'): ('PASS', 'key-value＋status 配置表形态，T2 成立'),
    ('mdm_db', 'ecommerce_brand_detail_mdm_relation'): ('PASS', '两侧品牌编码＋状态＋转换标志，零度量，纯关联表 T2 成立'),
    ('scs_tds', 'seal_info'): ('PASS', '陷阱2 成立：中文名「报告模板表」与字段（field_type/position_keyword/open_corp_id 电子签章）不符；重判 T2 有字段证据'),
    ('mdm_db', 'express_company'): ('PASS', '614 在册 L3「快递公司」；§4.3#5 业务维度字典判业务表，NORMAL 成立'),
    ('outside_interface_db', 'sysmgt_belle_area'): ('次要', '字段仅省市区名+BELLE编码+两时间戳＝纯映射表，主语「电商运营专员…维护」与零操作人字段不符，建议「系统自动」或「系统管理员」'),
    ('outside_interface_db', 'taobao_consign'): ('次要', '字段 15 个含订单号/快递单���/发货时间/打包状态，NORMAL 成立；但主语「物流专员…登记」与表内无操作人字段不符（同步落库表），建议复核'),
}

for i, k in enumerate(SAMPLE, 1):
    s1, s2, s3, s4, r = assess(k)
    v, ev = VERD[k]
    out.append([f'S{i:02d}', 'EXCLUDE 全量' if r['终裁处置'] == 'EXCLUDE' else
                ('T2/挂靠' if r['终裁处置'] == 'T2' else 'NORMAL+族内'), k[0], k[1], r['表中文名称'],
                r['终裁处置'], r['是否非业务表'], s1, s2, s3, s4, v, ev])

with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    csv.writer(f).writerows(out)

print('written', OUT, 'rows', len(out) - 1)
print('抽样率', f'{len(SAMPLE)}/{len(rows)} = {len(SAMPLE)/len(rows)*100:.1f}%')
print('md5', hashlib.md5(open(OUT, 'rb').read()).hexdigest())
print('判定分布', collections.Counter(x[11] for x in out[1:]))
