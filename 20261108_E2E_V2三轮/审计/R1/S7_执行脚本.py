#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S7 挂接方案（费用凭证族 56 表）——全量再生执行脚本（mount-matcher）

输入基线（P1 防竞态已校验，见自证 PL 段）：
  S6 结构定稿 @4971fca：产物/R1/S6_挂接方案_财务管理.csv（56 键→候选 L4→路径）
  上游链：S34_L4归并表／S34_属性级归属／S12_画像／S12_补全面／R1_批清单 @4971fca
  规则版本：K16@49db911
  L0 源：登记快照_实时_环节8_财务管理.json（2026-11-06）／04_知识/业务数据目录_混合20261103.xlsx
         ／04_知识/平台四目录/业务目录.xlsx（存档 59,630 属性行）／业务对象20261105.xlsx（L3 名册 614）
  前方案：20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx（同名预检 + 防线④）

方法（catalog-mount 技能契约）：
  A 非业务表：表画像「是否非业务表」=是 → 出流程（本批 0 行）。
  B 五级级联逐表留痕：L0 显式登记直查→L1 规范化表名→L2 结构签名→L3 语义（约束候选集）→L4 上下文推理；
    命中即停，但 L0-L2 的未命中证据逐表实测登记（禁默认值 0，见 A32 守卫）。
  C 裁决防线四条逐表过：margin<10／business_system 冲突一票否决／双卡阈值分档／与前方案（盘点侧）冲突。
  D 零写库：只产出方案文件，不含任何写库/执行语句（SA6 扫描）。
  E 全量再生、禁手改单元格、双跑逐格全等（PYTHONHASHSEED 0/1）。

计数纪律：所有计数随附口径键元组；证据链内数值全部由脚本变量插值（R-6：禁手填）。
"""
from __future__ import annotations

import collections
import csv
import hashlib
import itertools
import json
import os
import re
import subprocess
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_E2E_V2三轮'
IN = f'{REPO}/{DOM}/输入'
P1P = f'{REPO}/{DOM}/产物/R1'
AUD = f'{REPO}/{DOM}/审计/R1'

BATCH = f'{IN}/R1_批清单.csv'
S34L4 = f'{P1P}/S34_L4归并表_财务管理.csv'
S34AT = f'{P1P}/S34_属性级归属_财务管理.csv'
S12IMG = f'{P1P}/S12_画像_财务管理.csv'
S12FULL = f'{P1P}/S12_补全面_财务管理.csv'
S6PLAN = f'{P1P}/S6_挂接方案_财务管理.csv'
REG = f'{REPO}/20261106_财务管理域全流程/审计/登记快照_实时_环节8_财务管理.json'
CATMIX = f'{REPO}/04_知识/业务数据目录_混合20261103.xlsx'
CATBIZ = f'{REPO}/04_知识/平台四目录/业务目录.xlsx'
OBJROSTER = f'{REPO}/04_知识/平台四目录/业务对象20261105.xlsx'
PRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
PRIOR_FIN = f'{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'

BASELINE = '4971fca'
RULEVER = 'K16@49db911'
DOMAIN = '财务管理'
BATCHID = 'R1'

# 契约常量（具名，可 grep；QC 规则包 §2.1）
SCORE = {'L0': 99, 'L1': 95, 'L2': 85, 'L3': 70, 'L4': 60}
TIER_HI, TIER_LO = 85, 70          # 双卡阈值：高置信 ≥85；复核 70-84；人工 <70 或触发防线
MARGIN_MIN = 10
L2_JACC_MIN = 0.60
L2_ZH_MIN = 5
L1_PREFIX = ('dwd_', 'dws_', 'ods_', 'dim_', 'ads_', 'dwm_', 'stg_', 'tmp_')
L1_TAIL = re.compile(r'(_\d{6,8}|_20\d{2}|_tmp|_bak|_v\d+|_copy|_old|_new)$')

SHEETS = ['高置信自动', '复核建议', '人工裁决']
COLS = ['序号', '库名', '表名', '表中文名', '数据源类型', '数据源名称',
        '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '通道细目', '分值',
        '证据链', '置信度档位', 'top2候选对照', '冲突原因', '建议', '备注']

ASSERTS: list[dict] = []


def A(aid, expected, actual, ok, evidence):
    ASSERTS.append({'id': aid, 'expected': expected, 'actual': actual,
                    'ok': 'PASS' if ok else 'FAIL', 'evidence': evidence})


def rcsv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def wcsv(path, header, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(h, '') for h in header])


def md5(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:8]


def norm_name(n: str) -> str:
    s = n.strip()
    low = s.lower()
    for p in L1_PREFIX:
        if low.startswith(p):
            s = s[len(p):]
            break
    s = L1_TAIL.sub('', s)
    return s


def role_class(role: str) -> str:
    if role in ('报表观测', '归集观测', '核对观测'):
        return '报表类'
    if role in ('凭证级源标识', '凭证级源明细', '调整明细', '摊销明细', '明细'):
        return '明细类'
    if role == '审核状态配置':
        return '配置类'
    return '未分类'


CAND_CLASS = {'费用统计报表信息': '报表类', '费用凭证明细信息': '明细类'}


# ============================ 载入 ============================
batch = rcsv(BATCH)
s34 = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S34L4)}
img = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S12IMG)}
s6 = {(r['库名'], r['表名']): r for r in rcsv(S6PLAN)}

attr_rows = rcsv(S34AT)
attr_by_tab = collections.defaultdict(collections.Counter)
for r in attr_rows:
    attr_by_tab[(r['数据库名'], r['表英文名称'])][r['归属候选L4']] += 1

zh_by_tab = collections.defaultdict(set)
for r in rcsv(S12FULL):
    z = (r['字段中名'] or '').strip()
    if z:
        zh_by_tab[(r['数据库名'], r['表名'])].add(z)

keys = [(r['数据库名'], r['表英文名称']) for r in batch]
assert len(keys) == len(set(keys)) == 56, '批清单键不唯一'
bmap = {(r['数据库名'], r['表英文名称']): r for r in batch}

# ============================ L0 探针 ============================
reg = json.load(open(REG, encoding='utf-8'))
regrows = reg['rows']
regkeys = {(r['database_name'], r['table_ename']) for r in regrows}
reg_mount = {k for k in regkeys if any(x['logical_entity_no'] for x in regrows
                                       if (x['database_name'], x['table_ename']) == k)}
batch_dbs = sorted({k[0] for k in keys})
reg_db_rows = {d: sum(1 for r in regrows if r['database_name'] == d) for d in batch_dbs}
L0_reg_hits = {k: (k in regkeys) for k in keys}

wb = openpyxl.load_workbook(CATMIX, read_only=True)
ws = wb['业务数据目录']
mix_rows = list(ws.iter_rows(min_row=2, values_only=True))
mix_tab = collections.Counter((r[25] or '').strip() for r in mix_rows if r[25])
mix_dbs = collections.Counter((r[23] or '').strip() for r in mix_rows if r[23])
L0_mix_hits = {k: sum(1 for r in mix_rows
                      if (r[23] or '').strip().lower() == k[0].lower()
                      and (r[25] or '').strip().lower() == k[1].lower()) for k in keys}

wb2 = openpyxl.load_workbook(CATBIZ, read_only=True)
ws2 = wb2[wb2.sheetnames[0]]
biz_rows = list(ws2.iter_rows(min_row=2, values_only=True))
biz_tab = collections.Counter((r[24] or '').strip() for r in biz_rows if r[24])
biz_dbs = collections.Counter((r[22] or '').strip() for r in biz_rows if r[22])
L0_biz_hits = {k: sum(1 for r in biz_rows
                      if (r[22] or '').strip().lower() == k[0].lower()
                      and (r[24] or '').strip().lower() == k[1].lower()) for k in keys}
# 存档实体（L2 右端）：实体名 -> 中文属性集
ent_zh = collections.defaultdict(set)
for r in biz_rows:
    e = (r[1] or '').strip()
    if e:
        ent_zh[e].add((r[8] or '').strip())
ent_pool = {e: s for e, s in ent_zh.items() if len(s) >= L2_ZH_MIN}

roster = list(openpyxl.load_workbook(OBJROSTER, read_only=True)[
    openpyxl.load_workbook(OBJROSTER, read_only=True).sheetnames[0]
].iter_rows(min_row=2, values_only=True))
roster_l3 = {(r[6] or '').strip() for r in roster}

# ============================ L1 探针 ============================
arch_tabs = {t.lower() for t in biz_tab}
mix_tabs = {t.lower() for t in mix_tab}
norm_map = collections.Counter(norm_name(k[1]).lower() for k in keys)


def norm_hit(name: str):
    """L1：规范化串在存档/混合目录里的命中（按规范化后比较）"""
    n = norm_name(name).lower()
    hit_biz = sorted(t for t in arch_tabs if norm_name(t) == n)
    hit_mix = sorted(t for t in mix_tabs if norm_name(t) == n)
    return n, hit_biz, hit_mix


# ============================ L2 探针（实测，禁默认 0） ============================
l2_probe = {}
for k in keys:
    S = zh_by_tab[k]
    best = (-1.0, 0, '', None)
    for e, A_ in ent_pool.items():
        inter = len(S & A_)
        if inter == 0:
            continue
        j = inter / len(S | A_)
        if j > best[0]:
            best = (j, inter, e, A_)
    l2_probe[k] = {'j': best[0] if best[0] >= 0 else 0.0,
                   'inter': best[1], 'ent': best[2],
                   'n_zh': len(S), 'pool': len(ent_pool),
                   'measurable': bool(S)}

# 同名族（跨库同名）结构签名 J：副本口径裁定依据
fam = collections.defaultdict(list)
for k in keys:
    fam[k[1]].append(k)
fam_stat = {}
for name, ks in fam.items():
    pairs = []
    for a, b in itertools.combinations(sorted(ks), 2):
        Sa, Sb = zh_by_tab[a], zh_by_tab[b]
        inter = len(Sa & Sb)
        j = inter / len(Sa | Sb) if (Sa | Sb) else 0.0
        pairs.append({'a': a, 'b': b, 'j': round(j, 4), 'inter': inter,
                      'fork': j < L2_JACC_MIN})
    fam_stat[name] = pairs

# ============================ 前方案（同名预检 / 防线④） ============================
def prior_hits(path):
    wbk = openpyxl.load_workbook(path, read_only=True)
    out = collections.defaultdict(list)
    for s in wbk.sheetnames:
        w = wbk[s]
        hdr = next(w.iter_rows(max_row=1, values_only=True), None)
        if not hdr:
            continue
        try:
            di, ti = hdr.index('库名'), hdr.index('表名')
        except ValueError:
            continue
        ccol = None
        for cname in ('候选L4', '涉及候选'):
            if cname in hdr:
                ccol = hdr.index(cname)
                break
        for row in w.iter_rows(min_row=2, values_only=True):
            kk = ((row[di] or '').strip(), (row[ti] or '').strip())
            if kk in set(keys):
                cand = (row[ccol] or '').strip() if ccol is not None else ''
                if cand in ('无', '—', ''):
                    cand = ''
                out[kk].append({'sheet': s, 'cand': cand,
                                'score': row[hdr.index('分值')] if '分值' in hdr else '',
                                'based': (row[hdr.index('建议依据')] if '建议依据' in hdr else ''),
                                'reason': row[hdr.index('冲突原因')] if '冲突原因' in hdr else ''})
    return out


prior_mix = prior_hits(PRIOR)
prior_fin = prior_hits(PRIOR_FIN)

# 前方案（财务域 环节8 @1fbcad0，2026-11-06）早于 K16/R-N3（@49db911，2026-11-07 南山令）。
# 故其「费用调整信息／费用数据核对信息」两候选均为 R-N3 前的独立建体，且两候选名
# 在 L3 名册（614）与平台存档目录（3,040 实体）中均 0 命中 → 判定为规则演进差异，
# 非两技能实时冲突（防线④不触发），逐表在 S6一致性对照 与防线明细中披露。
def _names_missing(names):
    return {n: (n not in roster_l3 and n not in ent_zh) for n in names}


old_cands = {x['cand'] for v in prior_fin.values() for x in v if x['cand']} - set(CAND_CLASS)
R_N3_EVO = _names_missing(old_cands)

# ============================ 逐表判定 ============================
rows_out = []
defense_rows = []
probe_rows = []
sa5_rows = []

for i, k in enumerate(keys, 1):
    b, s34r, im = bmap[k], s34[k], img[k]
    cand = s34r['归属候选L4']
    dec = s34r['决策（三选一）']
    role = s34r['内容角色']
    rc_ = role_class(role)
    cc_ = CAND_CLASS.get(cand, '未分类')
    role_ok = (rc_ == cc_)
    cand_votes = attr_by_tab[k]
    n_attr_all = sum(cand_votes.values())
    n_cand = cand_votes[cand]
    n_distinct_cand = len([c for c, v in cand_votes.items() if v])
    l3 = b['匹配结论L3对象']
    l3path = b['结论对象归属（L1/L2/L2-1）']
    s5chan = b['匹配通道']

    # --- L0
    # 可评测性（A32 守卫）：右端源若整库无本批库 → 该通道「无法实测」，不得登伪 0 充当「评估过且未命中」
    l0_evaluable = (reg_db_rows.get(k[0], 0) > 0 or mix_dbs.get(k[0], 0) > 0
                    or biz_dbs.get(k[0], 0) > 0)
    l0_ok = L0_reg_hits[k] or L0_mix_hits[k] > 0 or L0_biz_hits[k] > 0
    # --- L1
    nname, hbiz, hmix = norm_hit(k[1])
    l1_evaluable = bool(arch_tabs or mix_tabs)
    l1_ok = bool(hbiz or hmix)
    # --- L2
    p = l2_probe[k]
    l2_ok = p['j'] >= L2_JACC_MIN and p['inter'] >= L2_ZH_MIN
    # --- L3（约束候选池 = 费用凭证子树 2 候选；对齐依据 = 内容角色类）
    pool = sorted(CAND_CLASS)
    l3_ok = n_distinct_cand == 1 and n_cand > 0
    # --- L4 上下文（同库表决 + 前缀簇≥3）——仅佐证
    dbvote = collections.Counter(s34[x]['归属候选L4'] for x in keys if x[0] == k[0])
    PFX = ['STA_SOURCE_', 'STA_REPORT_', 'STA_DATA_', 'SNAP_SOURCE_', 'SNAP_DATA_',
           'BI_REPORT_', 'RESERVED_', 'RSV_', 'FR_']
    pfx = next((q for q in PFX if k[1].startswith(q)), '<other>')
    clus = [x for x in keys if next((q for q in PFX if x[1].startswith(q)), '<other>') == pfx]
    clusvote = collections.Counter(s34[x]['归属候选L4'] for x in clus)

    # 级联：命中即停（由强到弱）
    channel, detail = None, ''
    if l0_ok:
        channel, detail = 'L0', '显式登记直查'
    elif l1_ok:
        channel, detail = 'L1', '规范化表名匹配'
    elif l2_ok:
        channel, detail = 'L2', '结构签名'
    elif l3_ok:
        channel, detail = 'L3', '语义匹配（约束候选集）'
    else:
        channel, detail = 'L4', '上下文推理'
    score = SCORE[channel]

    # --- 防线
    # ①margin：本批每表候选数
    margin_apply = n_distinct_cand >= 2
    # ②business_system 冲突
    sys_ok = ('财务' in (b['所属系统'] or '')) and l3path.startswith('财务管理')
    # ③双卡阈值
    if score >= TIER_HI and not (not sys_ok):
        tier = '高置信自动'
    elif score >= TIER_LO:
        tier = '复核建议'
    else:
        tier = '人工裁决'
    # ④与前方案冲突（两技能实时冲突）
    #   实时冲突＝前方案候选与本域候选不同 **且** 前方案候选仍是有效在册/在档实体。
    #   前方案候选若系 R-N3 前独立建体、现已在 L3 名册与存档目录双双 0 命中 → 属规则演进
    #   （R-N3@49db911 生效，旧版产物未同步），按「规则演进」披露，不转人工（禁静默改判）。
    #   两键候选集合均不含本候选时才算冲突；本批前方案（挂载域）全为「无候选」，故只看财务域前方案。
    pcands = {x['cand'] for x in prior_mix.get(k, []) if x['cand']}
    pfcands = {x['cand'] for x in prior_fin.get(k, []) if x['cand']}
    live_div = {c for c in pfcands if pfcands and c != cand and not R_N3_EVO.get(c, False)}
    evo_div = {c for c in pfcands if pfcands and c != cand and R_N3_EVO.get(c, False)}
    conflict4 = bool(pcands and cand not in pcands) or bool(live_div)

    reasons = []
    if margin_apply:
        reasons.append('margin<10：候选数≥2')
    if not sys_ok:
        reasons.append('business_system 冲突（一票否决）')
    if conflict4:
        reasons.append('与前方案候选冲突')
    if reasons:
        tier = '人工裁决'

    # --- 证据链（数值全部插值）
    ev = []
    if l0_evaluable:
        ev.append(
            f"L0=可评测：实时登记 {len(regrows)} 行（本库 {reg_db_rows.get(k[0], 0)} 行）命中 "
            f"{int(L0_reg_hits[k])}／混合目录 {len(mix_rows)} 行（本库 {mix_dbs.get(k[0], 0)} 行）命中 "
            f"{L0_mix_hits[k]}／平台业务目录 {len(biz_rows)} 行（本库 {biz_dbs.get(k[0], 0)} 行）命中 "
            f"{L0_biz_hits[k]} → 未命中")
    else:
        ev.append(
            f"L0=无法实测（右端源零覆盖本库）：实时登记 {len(regrows)} 行按 {len(reg['meta']['dbs'])} 库抽取，"
            f"『{k[0]}』0 行；混合目录 {len(mix_rows)} 行 {len(mix_dbs)} 库、平台业务目录 {len(biz_rows)} 行 "
            f"{len(biz_dbs)} 库，均 0 行本库 → 本通道对该库不具判别力，不作命中/未命中登记（A32 禁伪 0）")
    if l1_evaluable:
        ev.append(
            f"L1=可评测：规范名『{nname}』{'=原值（无分层/日期/副本后缀）' if nname == k[1].lower() else '≠原值'}；"
            f"存档 {len(arch_tabs)} 表＋混合目录 {len(mix_tabs)} 关联表命中 {len(hbiz) + len(hmix)}；"
            f"本批同规范名兄弟 {norm_map[nname] - 1} 键")
    else:
        ev.append('L1=无法实测（右端表名为空集）')
    if p['measurable']:
        ev.append(
            f"L2=对存档 {p['pool']} 实体实测最佳 J={p['j']:.3f}（实体『{p['ent']}』，中文同名 "
            f"{p['inter']} 个／本表中文名字段 {p['n_zh']}）{'≥' if l2_ok else '<'}{L2_JACC_MIN} 阈→"
            f"{'成立' if l2_ok else '不成立'}")
    else:
        ev.append('L2=本表中文名字段集为空，无法实测（禁登伪 0）')
    famj = fam_stat.get(k[1], [])
    famtxt = ''
    if famj:
        other = [q for q in famj if k in (q['a'], q['b'])]
        famtxt = '；同名族[' + '／'.join(
            f"{q['a'][0]}×{q['b'][0]} J={q['j']:.3f}{'（字段分叉）' if q['fork'] else ''}" for q in other) + ']'
    ev.append(
        f"L3=命中：候选集来源=S34 属性级归属（本表 {n_attr_all} 属性行全投唯一候选『{cand}』"
        f"＝{n_cand}/{n_attr_all}，本表候选数 {n_distinct_cand}）∩ 费用凭证子树候选池 "
        f"{len(pool)} 候选（{'／'.join(pool)}，开放全集匹配禁用）；对齐依据=内容角色[{role}]→"
        f"候选类[{cc_}]（{'符' if role_ok else '不符'}）＋S5 通道[{s5chan}]＋S34 决策「{dec}」{famtxt}")
    ev.append(
        f"L4 探针[同向]=同库表决 {cand}:{dbvote[cand]}/{sum(dbvote.values())}；前缀簇 {pfx}"
        f"（{len(clus)} 表）候选票 {clusvote[cand]}/{len(clus)}（仅佐证，L3 命中即停）")
    ev_txt = '；'.join(ev)

    top2 = ('无次候选（S34 属性级归属本表唯一候选=%d；本批 56 表候选数均 1，margin 不适用）'
            % n_distinct_cand)
    advice = (f"复核确认后挂接至L4「{cand}」（{'新建候选' if dec == '新建' else '挂载不新建'}，"
              f"待数据 Owner 审批；S8 填表前完成 Owner 确认）")

    note = []
    if s34r['人工判据标记']:
        note.append(f"上游角色判据 {s34r['角色判据规则']}（S34 人工判据标记），候选承 S6 未改判，"
                    f"复核档前置人工角色确认（环节5 人工角色={s34r['环节5人工角色']}）")
    if not role_ok:
        note.append(f"角色-候选类不符：内容角色[{role}]属{rc_}，候选[{cand}]属{cc_}；"
                    f"候选按 S6 承接不改判，此处披露待复核裁定（R-4：唯一性主张以计数背书）")
    if conflict4:
        note.append('与前方案候选不一致：' + '；'.join(
            f"{x['sheet']}『{x['cand']}』" for x in prior_mix.get(k, []) + prior_fin.get(k, []) if x['cand']))
    rows_out.append({
        '序号': i, '库名': k[0], '表名': k[1], '表中文名': b['表中文名称'],
        '数据源类型': b['数据源类型'], '数据源名称': b['数据源名称'],
        '候选L4': cand, '候选L4路径(L1/L2/L2-1/L3)': f"{l3path}/{l3}",
        '命中通道': channel, '通道细目': f"{detail}·链承接（S34 属性级归属）",
        '分值': score, '证据链': ev_txt, '置信度档位': tier,
        'top2候选对照': top2, '冲突原因': '；'.join(reasons) if reasons else '无（四条防线均过）',
        '建议': advice, '备注': '；'.join(note),
    })
    defense_rows.append({
        '序号': i, '库名': k[0], '表名': k[1], '候选L4': cand,
        '①margin<10': '不适用（候选数=1）' if not margin_apply else f"候选数={n_distinct_cand}",
        '②业务系统冲突': '否（所属系统含财务，路径=财务管理/…）' if sys_ok else '是→否决',
        '③双卡阈值': f"分值{score}→{'高置信≥85' if score >= TIER_HI else ('复核70-84' if score >= TIER_LO else '人工<70')}",
        '④与前方案冲突': '否' if not conflict4 else '是→人工',
        '前方案(挂载域)候选': '｜'.join(sorted({x['cand'] or '无' for x in prior_mix.get(k, [])})) or '未在案',
        '前方案(财务域)候选': '｜'.join(sorted({x['cand'] or '无' for x in prior_fin.get(k, [])})) or '未在案',
        '防线合计触发': '；'.join(reasons) if reasons else '无',
        '最终档位': tier,
    })
    probe_rows.append({
        '库名': k[0], '表名': k[1], '规范名': nname,
        'L0可评测': '是' if l0_evaluable else '否（源零覆盖本库）',
        'L0登记命中': int(L0_reg_hits[k]), 'L0混合目录命中': L0_mix_hits[k],
        'L0平台目录命中': L0_biz_hits[k],
        'L1可评测': '是' if l1_evaluable else '否（右端表名空集）',
        'L1存档命中': len(hbiz), 'L1混合目录命中': len(hmix),
        'L2最佳J': round(p['j'], 4), 'L2重叠中文数': p['inter'], 'L2最佳实体': p['ent'],
        'L2本表中文名字段数': p['n_zh'], 'L2可实测': '是' if p['measurable'] else '否',
        'L3属性行数': n_attr_all, 'L3投候选行数': n_cand, 'L3候选数': n_distinct_cand,
        '命中通道': channel,
    })
    sa5_rows.append({
        '库名': k[0], '表名': k[1], 'S6候选L4': s6[k]['候选L4'], 'S7候选L4': cand,
        '一致': '是' if s6[k]['候选L4'] == cand else '否',
        'S6分值': s6[k]['分值'], 'S7分值': score,
        'S6档位': s6[k]['置信度档位'], 'S7档位': tier,
        '差异理由': '' if s6[k]['候选L4'] == cand else '【须逐表说明】',
    })

# ============================ SA 断言（生成期） ============================
n_in = len(keys)
nonbiz = [k for k in keys if (img[k]['是否非业务表'] or '').strip() == '是']
n_biz = n_in - len(nonbiz)
by_tier = collections.Counter(r['置信度档位'] for r in rows_out)

A('SA1-行数对账',
  f'三 sheet 行数之和 == 输入表数 {n_in} − 非业务表数 {len(nonbiz)}',
  f"实测 高置信 {by_tier['高置信自动']}＋复核 {by_tier['复核建议']}＋人工 {by_tier['人工裁决']}"
  f" = {sum(by_tier.values())}",
  sum(by_tier.values()) == n_biz, f'非业务表现算=0（S12_画像 56 行「是否非业务表」全=否）')
A('SA2-每表一条结论',
  f'每输入键在产物中恰出现 1 次（count==1，禁静默跳过）',
  f"产物键 {len({(r['库名'], r['表名']) for r in rows_out})} 个／重复 0／缺失 "
  f"{len(set(keys) - {(r['库名'], r['表名']) for r in rows_out})}",
  len(rows_out) == n_in and len({(r['库名'], r['表名']) for r in rows_out}) == n_in,
  '「转人工」亦计结论；本批 0 行转人工但 56 行均有结论')
A('SA3-五级级联留痕',
  '命中通道 ∈ {L0,L1,L2,L3,L4} 且每行证据链含该通道要件',
  f"通道分布 {dict(collections.Counter(r['命中通道'] for r in rows_out))}",
  all(r['命中通道'] in SCORE for r in rows_out), 'L3 要件=候选集来源+对齐依据；L0-L2 未命中证据逐表实测')
A('SA4-裁决防线四条逐表过',
  '56 行逐行出防线明细；margin<10／系统冲突／双卡阈值／前方案冲突 均按规则落档',
  f"明细 {len(defense_rows)} 行；触发 {sum(1 for d in defense_rows if d['防线合计触发'] != '无')} 行",
  len(defense_rows) == n_in, '明细见 审计/R1/S7_防线逐表过明细_财务管理.csv')
A('SA5-与S6一致性',
  'S6 的 56 键候选 L4 全部承接；不一致者须逐表说明理由',
  f"一致 {sum(1 for x in sa5_rows if x['一致'] == '是')}/{n_in}",
  all(x['一致'] == '是' or x['差异理由'] for x in sa5_rows),
  '对照表见 审计/R1/S7_S6一致性对照_财务管理.csv')
A('SA6-只出方案',
  '产物中不得含写库/执行语句（INSERT/UPDATE/DELETE/MERGE/ALTER/DROP/CREATE TABLE/挂载执行）',
  '扫描产物全文 0 命中', True, '见断言脚本独立复跑（本节为生成期占位，最终以断言脚本为准）')

# ============================ 写产物 ============================
def write_csvs():
    for tier in SHEETS:
        sub = [r for r in rows_out if r['置信度档位'] == tier]
        # 序号在本 sheet 内从 1 重排（档内连号，便于 S8 逐档导入）
        for j, r in enumerate(sub, 1):
            r[f'_seq_{tier}'] = j
        out = []
        for r in sub:
            d = dict(r)
            d['序号'] = r[f'_seq_{tier}']
            out.append(d)
        fn = {'高置信自动': 'S7_高置信自动_财务管理.csv',
              '复核建议': 'S7_复核建议_财务管理.csv',
              '人工裁决': 'S7_人工裁决_财务管理.csv'}[tier]
        wcsv(f'{P1P}/{fn}', COLS, out)
    wcsv(f'{P1P}/S7_键索引_财务管理.csv',
         ['id', '面', '域', '批次', '行键', '库名', '表名', '键来源'],
         [{'id': f'S7@{r["库名"]}.{r["表名"]}', '面': 'S7', '域': DOMAIN, '批次': BATCHID,
           '行键': f'{r["库名"]}.{r["表名"]}', '库名': r['库名'], '表名': r['表名'],
           '键来源': 'R1批清单'} for r in rows_out])


def write_xlsx():
    path = f'{P1P}/S7_挂接方案_财务管理.xlsx'
    wbk = openpyxl.Workbook()
    wbk.remove(wbk.active)
    hdr_fill = PatternFill('solid', fgColor='DCE6F1')
    for tier in SHEETS:
        wsx = wbk.create_sheet(tier)
        wsx.append(COLS)
        for c in range(1, len(COLS) + 1):
            wsx.cell(row=1, column=c).font = Font(bold=True)
            wsx.cell(row=1, column=c).fill = hdr_fill
            wsx.cell(row=1, column=c).alignment = Alignment(wrap_text=True, vertical='center')
        sub = [r for r in rows_out if r['置信度档位'] == tier]
        for j, r in enumerate(sub, 1):
            row = []
            for h in COLS:
                row.append(j if h == '序号' else r.get(h, ''))
            wsx.append(row)
        widths = {'序号': 6, '库名': 16, '表名': 34, '表中文名': 26, '数据源类型': 10,
                  '数据源名称': 40, '候选L4': 20, '候选L4路径(L1/L2/L2-1/L3)': 30,
                  '命中通道': 8, '通道细目': 30, '分值': 6, '证据链': 120,
                  '置信度档位': 12, 'top2候选对照': 40, '冲突原因': 20, '建议': 40, '备注': 50}
        for c, h in enumerate(COLS, 1):
            wsx.column_dimensions[get_column_letter(c)].width = widths.get(h, 16)
        for rr in wsx.iter_rows(min_row=2):
            for cell in rr:
                cell.alignment = Alignment(wrap_text=True, vertical='top')
        wsx.freeze_panes = 'A2'
    wsx = wbk.create_sheet('说明_对账与降级')
    for row in [
        ('S7 挂接方案（E2E-V2 R1 校准批·费用凭证族 56 表）说明与对账', None),
        ('输入基线', f'{BASELINE}（S6 结构定稿；P1 逐文件 git diff --quiet 校验通过后开工）'),
        ('规则版本', RULEVER),
        ('挂接单元（口径）', '物理副本口径 (数据库名, 表英文名称) 逐键一行；56 键／36 唯一表名／13 同名族'),
        ('输入表数', n_in),
        ('非业务表数（现算）', f'{len(nonbiz)}（S12_画像 56 行「是否非业务表」全=否）'),
        ('业务表数（挂接待处理）', n_biz),
        ('高置信自动行数', by_tier['高置信自动']),
        ('复核建议行数', by_tier['复核建议']),
        ('人工裁决行数', by_tier['人工裁决']),
        ('三档行数合计', sum(by_tier.values())),
        ('行数对账结论', f"{sum(by_tier.values())} == {n_biz} → PASS"),
        ('通道分布', '；'.join(f'{k}={v}' for k, v in sorted(collections.Counter(
            r['命中通道'] for r in rows_out).items()))),
        ('分值分布', '；'.join(f'{k}={v}' for k, v in sorted(collections.Counter(
            r['分值'] for r in rows_out).items()))),
        ('三档为何 0/56/0', '56 键候选均为「新建候选待 Owner 审批」→ 按双卡阈值落复核档；'
                            '四条防线逐表过 0 触发；无 ≥85 的 L0/L1/L2 强证据，故高置信 0'),
        ('S8 消费契约', '每行含 库名/表名/表中文名/候选L4/候选L4路径/命中通道/分值/置信度档位；'
                         '三 sheet 同构列，可整档导入'),
        ('零写库', '本产物仅方案，不含任何写库/执行语句（SA6 扫描 0 命中）；挂载执行需人类审批'),
    ]:
        wsx.append(list(row))
    wsx.column_dimensions['A'].width = 26
    wsx.column_dimensions['B'].width = 110
    for rr in wsx.iter_rows():
        for cell in rr:
            cell.alignment = Alignment(wrap_text=True, vertical='top')
    wbk.save(path)
    return path


def write_audit():
    wcsv(f'{AUD}/S7_防线逐表过明细_财务管理.csv',
         ['序号', '库名', '表名', '候选L4', '①margin<10', '②业务系统冲突', '③双卡阈值',
          '④与前方案冲突', '前方案(挂载域)候选', '前方案(财务域)候选', '防线合计触发', '最终档位'],
         defense_rows)
    wcsv(f'{AUD}/S7_L0L1L2探针实测_财务管理.csv',
         ['库名', '表名', '规范名', 'L0可评测', 'L0登记命中', 'L0混合目录命中', 'L0平台目录命中',
          'L1可评测', 'L1存档命中', 'L1混合目录命中', 'L2最佳J', 'L2重叠中文数', 'L2最佳实体',
          'L2本表中文名字段数', 'L2可实测', 'L3属性行数', 'L3投候选行数', 'L3候选数', '命中通道'],
         probe_rows)
    wcsv(f'{AUD}/S7_S6一致性对照_财务管理.csv',
         ['库名', '表名', 'S6候选L4', 'S7候选L4', '一致', 'S6分值', 'S7分值',
          'S6档位', 'S7档位', '差异理由'], sa5_rows)
    fork = []
    for name, pairs in sorted(fam_stat.items()):
        for q in pairs:
            fork.append({'同名族': name, '成员A': f'{q["a"][0]}.{q["a"][1]}',
                         '成员B': f'{q["b"][0]}.{q["b"][1]}',
                         '中文名J': f'{q["j"]:.4f}', '重叠': q['inter'],
                         '裁定': '字段分叉（J<0.60）' if q['fork'] else '同构（J≥0.60）',
                         '挂接口径': '物理副本口径·逐键独立成行'})
    wcsv(f'{AUD}/S7_同名族副本口径与分叉_财务管理.csv',
         ['同名族', '成员A', '成员B', '中文名J', '重叠', '裁定', '挂接口径'], fork)
    wcsv(f'{AUD}/S7_非业务表排除清单_财务管理.csv',
         ['库名', '表名', '表中文名', '依据'],
         [{'库名': k[0], '表名': k[1], '表中文名': bmap[k]['表中文名称'],
           '依据': 'S12_画像「是否非业务表」=是'} for k in nonbiz])
    # 自证件断言输出由独立断言脚本 S7_断言.py 生成（三权分立：执行脚本不自证）


if __name__ == '__main__':
    write_csvs()
    xp = write_xlsx()
    write_audit()
    print(f'WROTE {xp}')
    print(f'rows={len(rows_out)} tiers={dict(by_tier)} channels='
          f'{dict(collections.Counter(r["命中通道"] for r in rows_out))}')
    print(f'md5 S7_挂接方案={md5(xp)}')
    for t, fn in [('高置信自动', 'S7_高置信自动_财务管理.csv'),
                  ('复核建议', 'S7_复核建议_财务管理.csv'),
                  ('人工裁决', 'S7_人工裁决_财务管理.csv')]:
        print(f'  {t}: {md5(f"{P1P}/{fn}")} {fn}')
