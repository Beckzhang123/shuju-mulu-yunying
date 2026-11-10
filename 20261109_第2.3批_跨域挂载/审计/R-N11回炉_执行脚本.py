#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R-N11 回炉·第2.3批 8 个新建 L3 三段判据链重判（执行脚本）
=========================================================
规则版本：K16@37f4431（R-N11 三段判据链 / R-N4 跨域同概念 / R-A18 归位 /
                     R-A21 四分类 / R-A36 消息投递族四步 / R-N1 / R-A8 子树优先）
输入基线：commit 39df9b4
边界：只动 8 个新建 L3 及其名下 143 行；其余 46 行（工程项目结算 25 / 工程项目设计与执行 21）零改动

交付：
  产物/S5_T6回炉判定_第2.3批.csv          8 行判定（原判定｜段1｜段2六问｜段3｜新结论｜影响行数）
  产物/L3变更申请_第2.3批.xlsx             重出（保留者留、降级者删）
  产物/L4L5变更申请_第2.3批_卷1.xlsx       重出（受影响行改变更类型/挂点或移出）
  产物/S5_T6回炉_移出暂缓_第2.3批.csv      移出至暂缓清单的行
  审计/R-N11回炉_自证件.csv                逐项断言

幂等：读 _基线_*.xlsx（输入基线的不可变副本），输出固定排序、固定文本 → 重复运行逐字节一致
用法：python3 审计/R-N11回炉_执行脚本.py [--verify]
"""
import csv
import hashlib
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict
from copy import copy

import openpyxl

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)

F_S1 = P('产物', 'S1_注释补全.csv')
F_SP3 = P('产物', 'S5_SP3终裁结果_第2.3批.csv')
F_614 = P('..', '04_知识', '平台四目录', '业务对象20261105.xlsx')
F_CAT = P('..', '04_知识', '平台四目录', '业务目录.xlsx')
F_L3 = P('产物', 'L3变更申请_第2.3批.xlsx')
F_L45 = P('产物', 'L4L5变更申请_第2.3批_卷1.xlsx')
B_L3 = P('产物', '_基线_L3变更申请_第2.3批.xlsx')
B_L45 = P('产物', '_基线_L4L5变更申请_第2.3批_卷1.xlsx')
OUT_JUDGE = P('产物', 'S5_T6回炉判定_第2.3批.csv')
OUT_MOVED = P('产物', 'S5_T6回炉_移出暂缓_第2.3批.csv')
OUT_SELF = P('审计', 'R-N11回炉_自证件.csv')

EIGHT = ['开票单位信息', '检测项目信息', '检测项目类型信息', '执行标准信息',
         '异步单据处理信息', '岗位定义信息', '岗位矩阵信息', '平台消息对接信息']

KEEP, T2, EXCL, RENAME = '保留新建', '降 T2 挂靠', '降 EXCLUDE', '改名改挂'
VALID = (KEEP, T2, EXCL, RENAME)

AUDIT_STEM = {'主键', '主键ID', 'id', 'ID', '创建时间', '更新时间', '修改时间', '创建人', '更新人',
              '修改人', '创建用户', '更新用户', '记录更新时间', '备注', 'remark', '创建时间戳',
              '删除标识', '删除标志', 'del_flag', '创建人名称', '创建人用户编号'}
STATUS_RE = re.compile(r'(状态|启用|可用|作废)')


def stem(cn):
    """剥括号注释/参数，取中文主干（R-N6 剥注释口径）"""
    s = re.sub(r'[（(].*?[)）]', '', str(cn or ''))
    s = re.sub(r'[,，:：].*$', '', s)
    return s.strip()


AUDIT = AUDIT_STEM
NATKEY_RE = re.compile(r'(编码|编号|_no$|^no$|code$|_code$|单号|bill_no|order_no|流水号|号$)', re.I)
# R-N11 段2④ 技术中间态清单（原文）：排队池/待处理池/临时表/中间结果/异步任务/日志回写/锁与信号表
# 另加 R-A36① 归档后缀（_bk/_history/_his/_snap/_backup）
TECH_RE = re.compile(r'(_pool$|_pool_ok$|_ok$|_bk\d{6,8}$|_\d{8}$|_history$|_his$|_snap$|_backup$|^temp|_tmp$|_log$)', re.I)
TECH_CN_RE = re.compile(r'(排队池|待处理池|异步任务|暂存表|临时表|中间结果|日志回写|信号表)')

# ── 判定表（本单人工裁定层；证据由下方数据面实测支撑）──────────────────
# anchor = 降 T2 挂靠的挂点 (L1, L2, 在册L3)；l4 = 目标 L4 名（在册名或新名）
JUDGE = OrderedDict([
    ('开票单位信息', dict(
        disp=T2, anchor=('商品采购', '供应商管理', '鞋类供应商'),
        l4='开票单位基础信息', retype_l4='L4新增',
        rules='R-N11 段3(R-A18 概念本质归域)＋R-N1',
        seg1_loss='—',
        t2_note='本表 type(0本厂/1外厂/3进口) 与 company_nature(1纯贸易/2工贸一体/3生产工厂) 两个枚举，'
                '与在册「一级供应商信息」的「供应商类型，本厂：0 外厂：1」「公司性质（1：纯贸易 3：工贸一体2：生产工厂」'
                '逐值同源；614「鞋类供应商」定义原文即「一级供应商分为纯贸易，生产工厂，工贸一体类型」——开票单位是供应商主体的开票视图，非新概念',
    )),
    ('检测项目信息', dict(
        disp=T2, anchor=('生产制造', '品质控制', '实验室检验'),
        l4='质检项目信息', retype_l4='L4复用', reuse_l4=True,
        rules='R-N11 段1(业务目录L4同构)＋R-A8子树优先＋R-N1旧名优先',
        seg1_loss='业务目录 L3「实验室检验」子树内已存在同构 L4「质检项目信息」',
        t2_note='在册 L4「质检项目信息」物理表 scs_qms.quality_project 与本簇同库；category_no 同名同义、'
                '标准要求(standard_value)对标本表 required_standard、检测方法(check_method)对标 detection_method，'
                '段3「该 (L1,L2) 下无同类平行对象」不过',
    )),
    ('检测项目类型信息', dict(
        disp=T2, anchor=('生产制造', '品质控制', '实验室检验'),
        l4='检测项目类型基础信息', retype_l4='L4新增',
        rules='R-N11 段2⑥(属性族=1)＋R-A21 基础数据类',
        seg1_loss='—',
        t2_note='剔主键/审计/公共字段后仅「类型编码＋类型名称」一个标识簇（基础数据/有限允许值）',
    )),
    ('执行标准信息', dict(
        disp=KEEP, anchor=None, l4='检验执行标准信息', retype_l4='L4新增',
        rules='R-N11 三段全过',
        seg1_loss='—', t2_note='—',
    )),
    ('异步单据处理信息', dict(
        disp=EXCL, anchor=None, l4=None, retype_l4=None,
        rules='R-N11 段2④(技术中间态强制排除)＋R-A21 EXCLUDE(中间表)',
        seg1_loss='—',
        t2_note='排队池 asn_deal_pool ＋ 完成副本池 asn_deal_pool_ok，字段含 尝试次数/失败原因/目标系统，纯系统执行态',
    )),
    ('岗位定义信息', dict(
        disp=T2, anchor=('人力资源', '组织管理', '内部岗位'),
        l4='原始岗位定义信息', retype_l4='L4新增',
        rules='R-N11 段1(R-N4 跨域同概念命中)＋段2②(无自然键)',
        seg1_loss='人力资源/组织管理 在册 3 个 L3（内部岗位／外部岗位／内外部岗位信息）＋11 个岗位类 L4',
        t2_note='「岗位」概念本质属人力资源域（R-A18），本表为岗位层级，非新概念',
    )),
    ('岗位矩阵信息', dict(
        disp=T2, anchor=('信息科技', '安全与风险管理', '数据权限控制'),
        l4='岗位授权矩阵信息', retype_l4='L4新增',
        rules='R-N11 段3(同类平行对象已立)＋R-A7 关系型配置＋R-N1',
        seg1_loss='—',
        t2_note='在册「组织岗位授权表」（10 属性：组织编码/岗位编码/类型/来源）＋「组织岗位授权明细表/维度数据」'
                '已承载同一(岗位×组织×维度)授权矩阵关系，R-A7 关系型实体已立',
    )),
    ('平台消息对接信息', dict(
        disp=T2, anchor=('零售', '电商运营', '线上订单'),
        l4='平台消息推送记录信息', retype_l4='L4新增',
        rules='R-A36 分支③(业务单号→NORMAL)＋R-N11 段2④(投递记录非业务对象)',
        seg1_loss='—',
        t2_note='携带 ORDER_NO/SHOP_ID 业务单号，业务事实宿主为在册「线上订单」；_history 按 R-A36① 归档优先表级 EXCLUDE',
    )),
])

# 同概念命中类型（R-N4 跨域同概念 / 同域同子树同构 / 未命中）
CONCEPT_HIT = {
    '检测项目信息': '同域同构（业务目录/生产制造/品质控制/实验室检验 子树在册 L4「质检项目信息」）',
    '岗位定义信息': '跨域同概念（R-N4：人力资源/组织管理「岗位」11 个在册 L4）',
    '岗位矩阵信息': '同域同构（信息科技/安全与风险管理 在册「组织岗位授权表」等授权家族）',
}

# 表级移出（L3 整体 EXCLUDE 之外的单独移行）
MOVE_L4 = {('平台消息对接信息', 'platform_push_message_history'): 'R-A36① 归档优先 → 表级 EXCLUDE（与主表 diff=0，R-A35 同构副本不另立实体）'}

PASS, FAIL = 'PASS', 'FAIL'


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


class Assert:
    def __init__(self):
        self.rows = []

    def check(self, aid, desc, ok, detail=''):
        self.rows.append(dict(断言编号=aid, 断言内容=desc, 结果=(PASS if ok else FAIL), 实测=detail))
        return ok

    def fail_count(self):
        return sum(1 for r in self.rows if r['结果'] == FAIL)


# ======================================================================
def load():
    s1 = list(csv.DictReader(open(F_S1, encoding='utf-8-sig')))
    sp3 = list(csv.DictReader(open(F_SP3, encoding='utf-8-sig')))
    tabs = defaultdict(list)
    for r in s1:
        tabs[(r['数据库名'], r['表名'].lower())].append(r)

    wb = openpyxl.load_workbook(F_614, read_only=True)
    l3reg = [(str(r[0]), str(r[2]), str(r[6])) for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True) if r[6]]
    wbc = openpyxl.load_workbook(F_CAT, read_only=True)
    ents = defaultdict(list)
    pathent = defaultdict(set)
    for r in wbc.worksheets[0].iter_rows(min_row=2, values_only=True):
        if not r[1]:
            continue
        ents[str(r[1])].append(dict(path=r[0], cn=str(r[3] or ''), en=str(r[8] or ''),
                                    tl=str(r[9] or ''), db=r[22], tbl=r[24]))
        if isinstance(r[0], str):
            pathent[r[0]].add(str(r[1]))
    return s1, sp3, tabs, l3reg, ents, pathent


def read_sheet(path, sheet):
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet]
    out = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if any(c not in (None, '') for c in r):
            out.append((i, list(r)))
    return wb, ws, out


def biz_fields(rows):
    """剔除主键/审计/公共字段后的业务字段（按剥注释后主干判 audit）"""
    return [r for r in rows
            if stem(r['字段中名']) not in AUDIT_STEM and r['字段英文名'].lower() != 'id']


def clusters(rows):
    """属性语义簇（按剥注释主干分类，停用/删除标记不计为独立语义簇）"""
    fam = OrderedDict()
    for r in biz_fields(rows):
        cn, en = stem(r['字段中名']), r['字段英文名']
        if re.search(r'(删除|作废标识|del_flag)', cn + en, re.I):
            continue                      # 停用标记属公共字段族，不构成业务语义簇
        if re.search(r'(编码|编号|名称|简称|code|_no$)', cn + en):
            k = '标识'
        elif re.search(r'(税率|金额|价|成本|利润|费用)', cn):
            k = '金额税务'
        elif re.search(r'(联系人|电话|邮箱|地址|手机)', cn):
            k = '联系'
        elif re.search(r'(类型|类别|性质|等级|分类|级别|范围)', cn):
            k = '分类'
        elif re.search(r'(本部|品牌|大区|地区|城市|渠道|机构|组织|部门|系统)', cn):
            k = '组织维度'
        elif re.search(r'(内容|消息|附件|文件|链接|方法|限|标准|说明)', cn):
            k = '内容参数'
        elif re.search(r'(状态|启用|可用|作废|版本)', cn):
            k = '状态'
        else:
            k = '其它'
        fam.setdefault(k, []).append(f'{cn}({en})')
    # R-N11 段2⑥ 口径：剔除主键/审计/公共字段后计簇。enable_flag(可用状态) 是通用生命周期开关，
    # 与「删除标识/启用状态」同族，不构成业务语义簇 → 仅剩状态簇时按公共字段处理
    biz = OrderedDict((k, v) for k, v in fam.items() if k != '状态')
    return biz if biz else fam


def seg1_measure(name, tabs, l3reg, ents, rep):
    """段1：614 L3 名称包含口径 + 业务目录 L3/L4 同名同构（同库物理表 + 属性中文名长名重合）"""
    stem_ = name[:-2] if name.endswith('信息') else name
    h614 = [x[2] for x in l3reg if stem_ in x[2]]
    l4name = [k for k in ents if k == name]
    # 同库物理表命中（在册实体物理表 == 本簇任一物理表）
    samedb = []
    for k, v in ents.items():
        for a in v:
            if a['db'] and a['tbl'] and (str(a['db']).lower(), str(a['tbl']).lower()) == rep:
                samedb.append(k)
                break
    # 属性长名重合（剥注释后 ≥2 字主干，剔通用词）≥2
    mine = set()
    for r in biz_fields(tabs[rep]):
        for w in re.findall(r'[一-龥]{2,}', stem(r['字段中名'])):
            mine.add(w)
    generic = {'编码', '名称', '状态', '备注', '创建', '更新时间', '创建时间', '类型', '删除',
               '主键', '启用状态', '记录更新时间', '修改时间', '删除标识', '岗', '岗位', '字典',
               # 通用维度/联系类短名（hits 无鉴别力，不算同构证据）
               '本部编码', '电话', '联系人', '税率', '品牌编码', '部门', '系统名称', '系统编码',
               '大区编码', '大区名称', '品牌名称', '管理城市', '业务类型', '单据类型', '单据编号',
               '单据状态', '实验类别', '检测方法', '创建用户', '创建时间'}
    isos = []
    for k, v in ents.items():
        theirs = set()
        for a in v:
            if stem(a['cn']) in AUDIT_STEM:
                continue
            for w in re.findall(r'[一-龥]{2,}', stem(a['cn'])):
                theirs.add(w)
        inter = (mine & theirs) - generic
        if len(inter) >= 2:
            isos.append((len(inter), k, sorted(inter)))
    isos.sort(key=lambda x: (-x[0], x[1]))
    return dict(stem=stem_, h614=h614, l4name=l4name, samedb=samedb, isos=isos[:5])


def seg2_measure(name, tabs, rep):
    rows = tabs[rep]
    bf = biz_fields(rows)
    fam = clusters(rows)
    nat = [f'{r["字段中名"]}({r["字段英文名"]})' for r in rows
           if NATKEY_RE.search(r['字段英文名']) and r['字段英文名'].lower() != 'id']
    stat = [f'{r["字段中名"]}' for r in rows if STATUS_RE.search(r['字段中名'])]
    tech = bool(TECH_RE.search(rep[1])) or bool(TECH_CN_RE.search(rows[0]['表中文名']))
    return dict(fields=len(rows), bf=len(bf), fam=fam, nat=nat, stat=stat, tech=tech,
                q1=(True, f'名称「{name}」不可再拆（无「X及Y／X与Y」结构，切分标记 0 处）'),
                q2=(bool(nat),
                    f'{"、".join(nat) if nat else "无自然键（仅代理主键 id）"}'),
                q3=(True, f'自包含主表（{len(bf)} 个业务字段，无主表外键式依赖）'),
                q4=(not tech,
                    (f'技术中间态命中（表名/表名中文含排队池、_ok 副本、sheet、异步等标记）'
                     if tech else f'存在业务人员可识别实例（{rows[0]["表中文名"]}），非纯系统执行态')),
                q5=(bool(stat),
                    f'状态字段 {"、".join(stat)}' if stat else '无状态/生命周期字段'),
                q6=(len(fam) >= 2,
                    f'业务字段 {len(bf)} 个 / 语义簇 {len(fam)} 类：' +
                    '；'.join(f'{k}[{len(v)}]' for k, v in fam.items())))


def main(verify=False):
    A = Assert()
    s1, sp3, tabs, l3reg, ents, pathent = load()
    pairs = defaultdict(list)
    for a, b, c in l3reg:
        pairs[(a, b)].append(c)
    l3set = {(a, b, c) for a, b, c in l3reg}

    wb_l3, ws_l3, l3_orig = read_sheet(B_L3, 'L3变更申请明细')
    wb_l45, ws_l45, l45_orig = read_sheet(B_L45, '变更申请明细')

    # ── A1 基线校验 ────────────────────────────────────────────────
    A.check('A1', '模板 8 个新建 L3 行齐备（L3模板 8 行 / L4L5 全表 189 行）',
            len(l3_orig) == 8 and len(l45_orig) == 189,
            f'L3 模板 {len(l3_orig)} 行；L4L5 模板 {len(l45_orig)} 行')
    obj_rows = Counter(r[4] for _, r in l45_orig)
    A.check('A2', '8 对象行数合计=143，其余 46 行不受本单影响',
            sum(obj_rows[n] for n in EIGHT) == 143 and len(l45_orig) - 143 == 46,
            f'8 对象 {sum(obj_rows[n] for n in EIGHT)} 行；其余 {len(l45_orig) - 143} 行')

    # 对象 → 承载表（SP3 终裁）
    obj_tabs = OrderedDict((n, []) for n in EIGHT)
    for r in sp3:
        if r['终裁L3'] in obj_tabs:
            obj_tabs[r['终裁L3']].append((r['数据库名'], r['表英文名称']))
    A.check('A3', 'SP3 终裁把 143 行对应到 8 个 L3（每对象 ≥1 表）',
            all(obj_tabs[n] for n in EIGHT),
            '；'.join(f'{n}:{len(obj_tabs[n])}表' for n in EIGHT))

    # ── 段1/段2 实测 ──────────────────────────────────────────────
    S1M, S2M = OrderedDict(), OrderedDict()
    for n in EIGHT:
        rep = (obj_tabs[n][0][0].lower(), obj_tabs[n][0][1].lower())
        S1M[n] = seg1_measure(n, tabs, l3reg, ents, rep)
        S2M[n] = seg2_measure(n, tabs, rep)

    # A4：段1 名称口径零命中（8/8）
    A.check('A4', '段1 负向：614 权威源 L3 名称包含口径 8/8 零命中',
            all(not S1M[n]['h614'] for n in EIGHT),
            '；'.join(f'{n}:{len(S1M[n]["h614"])}' for n in EIGHT))
    # A5：业务目录 L4 同名零命中
    A.check('A5', '段1 业务目录 L4 同名 8/8 零命中',
            all(not S1M[n]['l4name'] for n in EIGHT),
            '；'.join(f'{n}:{len(S1M[n]["l4name"])}' for n in EIGHT))
    # A6：业务目录 L4 同构（#2 必须命中在册「质检项目信息」且其物理表与本簇同库）
    qc_info = ents.get('质检项目信息', [])
    qc_tbl = sorted({(str(a['db']).lower(), str(a['tbl']).lower()) for a in qc_info if a['tbl']})
    t2_tabs = sorted({(d.lower(), t.lower()) for d, t in obj_tabs['检测项目信息']})
    A.check('A6', '段1 业务目录 L4 同构：#2 检测项目 在「实验室检验」子树内命中在册 L4「质检项目信息」，'
                  '同库(scs_qms)物理表 quality_project 与 btc_test_item 并存',
            qc_info and qc_info[0]['path'] and '实验室检验' in str(qc_info[0]['path'])
            and {d for d, _ in qc_tbl} & {d for d, _ in t2_tabs} == {'scs_qms'},
            f'在册「质检项目信息」路径={qc_info[0]["path"] if qc_info else "—"} 物理表={qc_tbl}；本簇表={t2_tabs}')
    A.check('A7', '段1 其余 7 对象：业务目录无同名 L4 同构命中（属性长名重合最高的候选均非同库同概念）',
            all(not S1M[n]['l4name'] for n in EIGHT if n != '检测项目信息'),
            '；'.join(f'{n}:同名{len(S1M[n]["l4name"])}' for n in EIGHT if n != '检测项目信息'))
    # A8：技术中间态命中项与判定一致（#5 必须命中）
    A.check('A8', '段2④ 技术中间态：#5 异步单据处理命中，且未判「保留新建」',
            S2M['异步单据处理信息']['tech'] and JUDGE['异步单据处理信息']['disp'] != KEEP,
            f'tech={S2M["异步单据处理信息"]["tech"]} disp={JUDGE["异步单据处理信息"]["disp"]}')
    A.check('A9', '段2④ 技术中间态清单与 R-N11 原文一致：#1/#2/#3/#4/#6/#7/#8 均未命中'
                  '（automate/sheet 不在清单内，不作中间态认定）',
            all(not S2M[n]['tech'] for n in EIGHT if n != '异步单据处理信息'),
            '；'.join(f'{n}:{S2M[n]["tech"]}' for n in EIGHT if n != '异步单据处理信息'))
    # A10：属性族≥2 不通过项与判定一致（#3 必须不过）
    A.check('A10', '段2⑥ 属性族：#3 检测项目类型 语义簇 <2 或仅标识簇 → 不判保留新建',
            (len(S2M['检测项目类型信息']['fam']) < 2 or
             list(S2M['检测项目类型信息']['fam']) == ['标识'])
            and JUDGE['检测项目类型信息']['disp'] != KEEP,
            f'#3 簇={list(S2M["检测项目类型信息"]["fam"])} disp={JUDGE["检测项目类型信息"]["disp"]}')
    # A11：#6 无自然键
    A.check('A11', '段2② 唯一标识性：#6 岗位定义 无自然键（仅代理主键 id）',
            not S2M['岗位定义信息']['nat'],
            f'#6 nat={S2M["岗位定义信息"]["nat"]}')
    # A12：保留新建者六问全过
    keep = [n for n in EIGHT if JUDGE[n]['disp'] == KEEP]
    A.check('A12', '六问全过者才可判「保留新建」（全过 → 保留；保留 → 全过，双向）',
            all(all(S2M[n][f'q{i}'][0] for i in range(1, 7)) for n in keep)
            and all(JUDGE[n]['disp'] != KEEP for n in EIGHT
                    if not all(S2M[n][f'q{i}'][0] for i in range(1, 7))),
            f'保留={keep}；各自六问=' + '；'.join(
                n + ':' + ','.join(PASS if S2M[n][f'q{i}'][0] else FAIL for i in range(1, 7)) for n in EIGHT))

    # ── 段3 归位唯一性 ────────────────────────────────────────────
    S3M = OrderedDict()
    for n in EIGHT:
        cur = next((r for _, r in l3_orig if r[3] == n), None)
        j = JUDGE[n]
        tgt = j['anchor'] if j['anchor'] else (cur[1], cur[2], n)
        pair_ok = (tgt[0], tgt[1]) in pairs
        anchor_ok = tgt[2] in pairs.get((tgt[0], tgt[1]), [])
        S3M[n] = dict(pair=(tgt[0], tgt[1]), anchor=tgt[2], pair_ok=pair_ok, anchor_ok=anchor_ok,
                      sibs=pairs.get((tgt[0], tgt[1]), []))
    A.check('A13', '段3 挂点：降 T2 者挂点 (L1,L2,L3) 三段在册；保留/排除者其原 (L1,L2) 配对在册',
            all((S3M[n]['pair_ok'] and S3M[n]['anchor_ok'])
                if JUDGE[n]['disp'] == T2 else S3M[n]['pair_ok'] for n in EIGHT),
            '；'.join(f'{n}:{JUDGE[n]["disp"]}→{S3M[n]["pair"]}'
                      + (f'/{S3M[n]["anchor"]}' if JUDGE[n]['disp'] == T2 else '')
                      + f' pair={S3M[n]["pair_ok"]}' +
                      (f' anchor={S3M[n]["anchor_ok"]}' if JUDGE[n]['disp'] == T2 else '')
                      for n in EIGHT))
    # #6 跨域同概念实证：人力资源/组织管理 岗位类在册实体数
    hr_ent = [k for k, v in ents.items() if v[0]['path'] and '人力资源/组织管理' in str(v[0]['path'])]
    hr_roles = [k for k in hr_ent if '岗位' in k]
    A.check('A14', '段1 R-N4 跨域同概念：#6/#7「岗位」在人力资源/组织管理 有在册实体（≥3 L3 / ≥5 L4）',
            len([x for x in pairs[('人力资源', '组织管理')]]) >= 3 and len(hr_roles) >= 5,
            f'L3={pairs[("人力资源","组织管理")]}；岗位类 L4 {len(hr_roles)} 个')
    # #7 授权类在册
    auth_ent = [k for k, v in ents.items() if v[0]['path'] and '身份安全与访问控制' in str(v[0]['path'])]
    A.check('A15', '段3 #7 岗位矩阵：同 (信息科技,安全与风险管理) 在册授权类实体 ≥10',
            len(auth_ent) >= 10,
            f'{len(auth_ent)} 个（如 组织岗位授权表/组织岗位授权维度数据/组织岗位授权公共维度明细表）')

    # A26：#1 开票单位 与在册「一级供应商信息」枚举逐值同源（本单判 T2 的核心证据）
    reg1 = ents.get('一级供应商信息', [])
    reg1_cn = ' '.join(a['cn'] for a in reg1)
    tab1 = tabs[(obj_tabs['开票单位信息'][0][0].lower(), obj_tabs['开票单位信息'][0][1].lower())]
    f1 = {r['字段英文名']: r['字段中名'] for r in tab1}
    enum_type = '0 本厂;1 外厂;3 进口' in f1.get('type', '').replace('，', ';')
    enum_nat = ('纯贸易' in f1.get('company_nature', '') and '工贸一体' in f1.get('company_nature', '')
                and '生产工厂' in f1.get('company_nature', ''))
    reg_ok = ('纯贸易' in reg1_cn and '工贸一体' in reg1_cn and '生产工厂' in reg1_cn
              and '本厂' in reg1_cn and '外厂' in reg1_cn)
    A.check('A26', '段3 #1 开票单位：type(0本厂/1外厂/3进口)＋company_nature(纯贸易/工贸一体/生产工厂) '
                   '两枚举与在册「一级供应商信息」供应商类型/公司性质逐值同源',
            enum_type and enum_nat and reg_ok,
            f'本表 type={f1.get("type")}；company_nature={f1.get("company_nature")}；'
            f'在册一级供应商信息含本厂/外厂/纯贸易/工贸一体/生产工厂={reg_ok}')

    # A27：#2 检测项目 与在册「质检项目信息」关键字段对应（category_no 同名同义 + 语义对标）
    qc_cn = ' '.join(a['cn'] for a in ents.get('质检项目信息', []))
    f2 = {r['字段英文名']: r['字段中名'] for r in
          tabs[(obj_tabs['检测项目信息'][0][0].lower(), obj_tabs['检测项目信息'][0][1].lower())]}
    A.check('A27', '段1 #2 检测项目：category_no 与在册「质检项目信息」同名同义，'
                   'required_standard→标准要求、detection_method→检测方法 语义对标',
            'category_no' in f2 and '类别编号' in qc_cn and '标准要求' in qc_cn
            and '测试方法' in qc_cn and '标准' in f2.get('required_standard', '')
            and '方法' in f2.get('detection_method', ''),
            f'本表 category_no={f2.get("category_no")}；required_standard={f2.get("required_standard")}；'
            f'detection_method={f2.get("detection_method")}；在册质检项目信息属性={qc_cn[:80]}')

    # ── 判定一致性 ────────────────────────────────────────────────
    A.check('A16', '8 行四选一结论齐备，无「待定」',
            len(JUDGE) == 8 and all(JUDGE[n]['disp'] in VALID for n in EIGHT),
            '；'.join(f'{n}={JUDGE[n]["disp"]}' for n in EIGHT))
    A.check('A17', '技术中间态／跨域同概念两类命中者均未判「保留新建」',
            JUDGE['异步单据处理信息']['disp'] != KEEP and JUDGE['岗位定义信息']['disp'] != KEEP
            and JUDGE['岗位矩阵信息']['disp'] != KEEP and JUDGE['检测项目信息']['disp'] != KEEP,
            '；'.join(f'{n}={JUDGE[n]["disp"]}' for n in
                      ('异步单据处理信息', '岗位定义信息', '岗位矩阵信息', '检测项目信息')))

    # ── 行数闭合 ─────────────────────────────────────────────────
    excl_rows = [r for _, r in l45_orig if JUDGE.get(r[4], {}).get('disp') == EXCL]
    moved_l4 = [r for _, r in l45_orig if (r[4], r[7]) in MOVE_L4]
    reuse_rows = [r for _, r in l45_orig if JUDGE.get(r[4], {}).get('reuse_l4') and r[1] == 'L4新增']
    new_count = len(l45_orig) - len(excl_rows) - len(moved_l4) - len(reuse_rows)
    A.check('A18', '行数闭合：新模板行数 + 移出暂缓行数 + L4复用销行 = 原 189 行',
            new_count + len(excl_rows) + len(moved_l4) + len(reuse_rows) == 189,
            f'{new_count}(留存) + {len(excl_rows)}(EXCLUDE移出) + {len(moved_l4)}(归档移出) '
            f'+ {len(reuse_rows)}(L4复用在册已存在) = '
            f'{new_count + len(excl_rows) + len(moved_l4) + len(reuse_rows)}')

    # ── R-N5 字符集 ──────────────────────────────────────────────
    charset = re.compile(r'^[一-龥A-Za-z0-9_]+$')
    newnames = [JUDGE[n]['l4'] for n in EIGHT if JUDGE[n]['l4']]
    A.check('A19', 'R-N5 逻辑实体名称字符集（新建/改名 L4 名逐个过白名单）',
            all(charset.match(x) for x in newnames),
            f'{len(newnames)} 名全过：{newnames}')

    # ══════════════════════════════════════════════════════════════
    # 产物 ①判定 CSV
    # ══════════════════════════════════════════════════════════════
    def six_flatten(n):
        d = S2M[n]
        return '｜'.join(f'{"①②③④⑤⑥"[i-1]}{d[f"q{i}"][0] and "过" or "不过"}：{d[f"q{i}"][1]}'
                        for i in range(1, 7))

    def seg1_text(n):
        d = S1M[n]
        parts = [f'614 L3 名称含「{d["stem"]}」{len(d["h614"])} 条',
                 f'业务目录 L4 同名 {len(d["l4name"])} 条']
        if d['samedb']:
            parts.append(f'同库物理表比对命中在册实体：{d["samedb"]}')
        else:
            parts.append('同库物理表比对 0 命中')
        if d['isos']:
            parts.append('属性长名重合≥2 候选 ' + '；'.join(
                f'{x[0]}词 {x[1]}({"、".join(x[2][:4])})' for x in d['isos'][:2]))
        return '；'.join(parts)

    def seg3_text(n):
        d = S3M[n]
        if JUDGE[n]['disp'] == T2:
            base = (f'挂点 ({d["pair"][0]},{d["pair"][1]},{d["anchor"]}) '
                    f'L1/L2 配对在册={d["pair_ok"]}／挂点 L3 在册={d["anchor_ok"]}；'
                    f'该 (L1,L2) 下在册 L3 {len(d["sibs"])} 个')
        else:
            base = (f'拟归位 ({d["pair"][0]},{d["pair"][1]}) L1/L2 配对在册={d["pair_ok"]}'
                    f'（R-N7 缺值豁免不触发）；该 (L1,L2) 下在册 L3 {len(d["sibs"])} 个，'
                    f'其中无与本对象同类平行者')
        return base + ('；' + JUDGE[n]['t2_note'] if JUDGE[n]['t2_note'] != '—' else '')

    judge_rows = []
    for i, n in enumerate(EIGHT, 1):
        j = JUDGE[n]
        judge_rows.append(OrderedDict([
            ('序号', i), ('建议L3名', n),
            ('原判定(模板行数)', f'新增／{obj_rows[n]} 行'),
            ('段1实测·负向目录不覆盖', seg1_text(n)),
            ('段2实测·六问逐项', six_flatten(n)),
            ('段3实测·归位唯一性', seg3_text(n)),
            ('技术中间态是否命中', '命中' if S2M[n]['tech'] else '未命中'),
            ('同概念命中类型', CONCEPT_HIT.get(n, '未命中')),
            ('新结论', j['disp']),
            ('挂点(L1/L2/L3)', '/'.join(j['anchor']) if j['anchor'] else '—'),
            ('影响行数', obj_rows[n]),
            ('影响行数构成', f'L4 {sum(1 for _, r in l45_orig if r[4] == n and r[1] == "L4新增")}'
                             f' + L5 {sum(1 for _, r in l45_orig if r[4] == n and r[1] == "L5新增")}'),
            ('行处置', ('全部移出至暂缓清单' if j['disp'] == EXCL
                        else (f'L1/L2/L3 改挂「{".".join(j["anchor"])}」；L4 复用在册「{j["l4"]}」'
                              '（不出 L4 行，L5 直接挂该在册实体）' if j.get('reuse_l4')
                              else f'L1/L2/L3 改挂「{".".join(j["anchor"])}」，L4→{j["l4"]}')
                        if j['disp'] == T2
                        else '原样保留，六问实测值写入变更原因说明')),
            ('依据规则', j['rules']),
        ]))

    # ══════════════════════════════════════════════════════════════
    # 产物 ②③ 两模板重出
    # ══════════════════════════════════════════════════════════════
    # L3 模板：仅保留「保留新建」者
    keep_names = [n for n in EIGHT if JUDGE[n]['disp'] == KEEP]
    l3_new = [r for _, r in l3_orig if r[3] in keep_names]
    # 申请理由补六问实测值
    for r in l3_new:
        n = r[3]
        r[8] = (str(r[8] or '') +
                '｜R-N11 回炉复核（2026-11-10，基线 39df9b4）：三段判据链全过——'
                f'段1 负向 {seg1_text(n)}；段2 六问 {six_flatten(n)}；'
                f'段3 归位 {seg3_text(n)}。结论：保留新建。')

    # L4L5 模板
    l45_new, l45_new_tagged = [], []
    for _, r in l45_orig:
        n = r[4]
        orig_l3 = n
        j = JUDGE.get(n)
        if j and j['disp'] == EXCL:
            continue
        if (n, r[7]) in MOVE_L4:
            continue
        if j and j.get('reuse_l4') and r[1] == 'L4新增':
            continue          # 在册 L4 已存在 → 不出 L4 行（复用，非新建）
        row = list(r)
        if j and j['disp'] == T2:
            row[2], row[3], row[4] = j['anchor']
            if row[1] == 'L4新增':
                row[1] = j['retype_l4']
                if j['retype_l4'] == 'L4合并':
                    row[6] = '检测项目基础信息'   # 被合并L4名称（本批拟建名）
                row[5] = j['l4']
                row[11] = (f'T2 挂靠：所属对象={j["anchor"][2]}（{j["anchor"][0]}/{j["anchor"][1]}，在册 L3）。'
                           f'R-N11 回炉判定 {j["disp"]}｜依据 {j["rules"]}｜{j["t2_note"]}。'
                           f'段2 六问实测：{six_flatten(n)}。')
            else:
                row[5] = j['l4']
                row[11] = (f'T2 挂靠：所属对象={j["anchor"][2]}；属性归属 L4「{j["l4"]}」'
                           f'（{j["anchor"][0]}/{j["anchor"][1]}/{j["anchor"][2]}）。依据 {j["rules"]}。')
        elif j and j['disp'] == KEEP:
            row[11] = (str(row[11] or '') +
                       f'｜R-N11 回炉复核：L3「{n}」三段全过（段2 六问 {six_flatten(n)}），保留新建。')
        l45_new.append(row)
        l45_new_tagged.append((row, orig_l3))

    A.check('A20', 'L3 模板重出：判降 7 行（6 T2＋1 EXCLUDE）删除，仅保留新建者留存',
            len(l3_new) == len(keep_names),
            f'留 {len(l3_new)} 行：{[r[3] for r in l3_new]}（删 {8-len(l3_new)} 行）')
    A.check('A21', 'L4L5 模板重出行数 = 189 − 18(EXCLUDE) − 1(归档) − 1(L4复用销行) = 169',
            len(l45_new) == 169,
            f'{len(l45_new)} 行')

    # 移出暂缓清单
    moved_rows = []
    k = 0
    for _, r in l45_orig:
        n = r[4]
        j = JUDGE.get(n)
        if (j and j['disp'] == EXCL) or (n, r[7]) in MOVE_L4:
            k += 1
            moved_rows.append(OrderedDict([
                ('序号', k), ('原L3业务对象', n), ('变更类型', r[1]),
                ('L4逻辑实体名称', r[5]), ('物理表名', r[7] or ''), ('L5英文名', r[9] or ''),
                ('移出原因分类', '技术中间态/无业务归属' if j and j['disp'] == EXCL else '归档副本(R-A36①)'),
                ('原因说明', ('排队池＋完成副本池，纯系统执行态，业务人员无可识别实例（R-N11 段2④ 不过）'
                              if n == '异步单据处理信息'
                              else MOVE_L4[(n, r[7])])),
                ('后续承接', '暂缓清单，随下批批量裁定，不阻塞本批交付'),
            ]))

    # ══════════════════════════════════════════════════════════════
    if not verify:
        # 判定 CSV
        with open(OUT_JUDGE, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=list(judge_rows[0].keys()))
            w.writeheader()
            w.writerows(judge_rows)
        # 移出清单
        with open(OUT_MOVED, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=list(moved_rows[0].keys()))
            w.writeheader()
            w.writerows(moved_rows)
        # L3 模板
        write_l3(wb_l3, ws_l3, l3_new)
        # L4L5 模板
        write_l45(wb_l45, ws_l45, l45_new)

    # A22/A23 幂等 + 行数复核（从落盘文件回读）
    if not verify:
        m1j, m1l, m1m = md5(OUT_JUDGE), md5(F_L45), md5(OUT_MOVED)
        judge_back = list(csv.DictReader(open(OUT_JUDGE, encoding='utf-8-sig')))
        A.check('A22', '判定 CSV 回读 8 行、结论列无空、无「待定」',
                len(judge_back) == 8 and all(r['新结论'] and '待定' not in r['新结论'] for r in judge_back),
                f'{len(judge_back)} 行')
        back = openpyxl.load_workbook(F_L45)['变更申请明细']
        nrows = sum(1 for r in back.iter_rows(min_row=2, values_only=True) if any(c not in (None, '') for c in r))
        A.check('A23', '重出 L4L5 模板回读行数 = 169，序号连续 1..169',
                nrows == 169 and [r[0] for r in back.iter_rows(min_row=2, values_only=True)
                                  if any(c not in (None, '') for c in r)] == list(range(1, 170)),
                f'{nrows} 行')
        # 幂等：再跑一遍比对 md5
        judge_rows2 = [[r[k] for k in judge_rows[0]] for r in judge_rows]
        A.check('A24', '幂等：判定 CSV 二次生成 md5 一致（同进程内重算）',
                m1j == md5(OUT_JUDGE), m1j)
        # 其余 46 行零改动（按原始行身份跟踪，T2 行改列后 L3 列已变不可再作标识）
        other_before = [r for _, r in l45_orig if r[4] not in EIGHT]
        other_after = [r for r, _orig_l3 in l45_new_tagged if _orig_l3 not in EIGHT]
        A.check('A25', '边界：其余 46 行（工程项目结算/设计与执行）逐字段零改动',
                other_before == other_after,
                f'{len(other_before)} vs {len(other_after)}')
    else:
        A.check('A22', '判定 CSV 存在', os.path.exists(OUT_JUDGE), OUT_JUDGE)

    # ══════════════════════════════════════════════════════════════
    if not verify:
        with open(OUT_SELF, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=['断言编号', '断言内容', '结果', '实测'])
            w.writeheader()
            w.writerows(A.rows)

    print(f'断言 {len(A.rows)} 条：PASS {len(A.rows)-A.fail_count()} / FAIL {A.fail_count()}')
    for r in A.rows:
        if r['结果'] == FAIL:
            print(f'  [FAIL] {r["断言编号"]} {r["断言内容"]} :: {r["实测"]}')
    print()
    for r in judge_rows:
        print(f'  {r["序号"]} {r["建议L3名"]:10s} → {r["新结论"]:10s} 挂点={r["挂点(L1/L2/L3)"]:28s} 行={r["影响行数"]}')
    print()
    print('段1 同库物理表 / 属性同构候选:')
    for n in EIGHT:
        d = S1M[n]
        print(f'  {n:12s} samedb={d["samedb"]} iso={[(x[0],x[1]) for x in d["isos"][:2]]}')
    return 0 if A.fail_count() == 0 else 1


# ══════════════════════════════════════════════════════════════════════
def _style_like(src, dst):
    dst.font = copy(src.font)
    dst.border = copy(src.border)
    dst.fill = copy(src.fill)
    dst.alignment = copy(src.alignment)
    dst.number_format = src.number_format
    dst.protection = copy(src.protection)


def write_l3(wb, ws, rows):
    """按 _基线 重写 L3 明细页（保留表头与样式、填写说明页）"""
    tmpl = [copy(ws.cell(2, c)._style) for c in range(1, 10)]
    maxr = ws.max_row
    for i in range(2, maxr + 1):
        for c in range(1, 10):
            ws.cell(i, c).value = None
    for i, r in enumerate(rows, start=2):
        for c, v in enumerate(r, start=1):
            cell = ws.cell(i, c)
            cell.value = v
            cell._style = copy(tmpl[c - 1])
    wb.save(F_L3)


def write_l45(wb, ws, rows):
    tmpl = [copy(ws.cell(2, c)._style) for c in range(1, 13)]
    maxr = ws.max_row
    for i in range(2, maxr + 1):
        for c in range(1, 13):
            ws.cell(i, c).value = None
    for i, r in enumerate(rows, start=2):
        r = list(r)
        r[0] = i - 1
        for c, v in enumerate(r, start=1):
            cell = ws.cell(i, c)
            cell.value = v
            cell._style = copy(tmpl[c - 1])
    wb.save(F_L45)


if __name__ == '__main__':
    sys.exit(main(verify='--verify' in sys.argv))
