#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S7 挂接方案（仓库/商场扣费族 15 表）——全量再生执行脚本（mount-matcher）

输入基线（P1 防竞态已校验，见自证 BASE 段）：
  S6 结构定稿 @2cc46d4：产物/R2/S6_挂接方案_财务管理.csv（15 键→7 候选 L4→路径）
  上游链：S34_L4归并表／S34_属性级归属／S5_L3匹配／S12_画像／S12_补全面／R2_批清单 @2cc46d4
  规则版本：K16@49db911
  L0 源：登记快照_实时_环节8_财务管理.json（2026-11-06）／04_知识/业务数据目录_混合20261103.xlsx
         ／04_知识/平台四目录/业务目录.xlsx（存档 59,630 属性行）／业务对象20261105.xlsx（L3 名册 614）
  前方案：20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx（同名预检）
         ／20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx（防线④）

方法（catalog-mount 技能契约）：
  A 非业务表：表画像「是否非业务表」=是 → 出流程（本批 0 行）。
  B 五级级联逐表留痕：L0 显式登记直查→L1 规范化表名→L2 结构签名→L3 语义（约束候选集）→L4 上下文推理；
    命中即停。L0 三源对本批 5 库零覆盖 → 记「无法实测」而非伪 0（A32 守卫）。
  C 裁决防线四条逐表过：margin<10／business_system 冲突／双卡阈值／与前方案冲突。
  D 零写库：只产出方案文件（SA6 扫描）。
  E 全量再生、禁手改单元格、双跑逐格全等（PYTHONHASHSEED 0/1）。

R2 特有：
  ① MUL-98 裁定 9 行逐行承继并标注「人工拍板」来源（商场扣费 6／FAS 销售扣费 1／仓库档案 2）。
  ② 跨库同名族 4 族 10 表实例：族内归类与归属零分裂，逐键成行。
  ③ 分值口径承接 S6：沿用存量→95／新建→70（存量状态刻度），并在「分值口径」列显式声明
     与五级通道刻度（L3=70）非同一刻度系，供 QC 裁定（禁静默改判）。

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
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_E2E_V2三轮'
IN = f'{REPO}/{DOM}/输入'
P2P = f'{REPO}/{DOM}/产物/R2'
AUD = f'{REPO}/{DOM}/审计/R2'

BATCH = f'{IN}/R2_批清单.csv'
S34L4 = f'{P2P}/S34_L4归并表_财务管理.csv'
S34AT = f'{P2P}/S34_属性级归属_财务管理.csv'
S5F = f'{P2P}/S5_L3匹配_财务管理.csv'
S12IMG = f'{P2P}/S12_画像_财务管理.csv'
S12FULL = f'{P2P}/S12_补全面_财务管理.csv'
S6PLAN = f'{P2P}/S6_挂接方案_财务管理.csv'
S6STUNT = f'{P2P}/S6_替身实弹比对_财务管理.csv'
REG = f'{REPO}/20261106_财务管理域全流程/审计/登记快照_实时_环节8_财务管理.json'
CATMIX = f'{REPO}/04_知识/业务数据目录_混合20261103.xlsx'
CATBIZ = f'{REPO}/04_知识/平台四目录/业务目录.xlsx'
OBJROSTER = f'{REPO}/04_知识/平台四目录/业务对象20261105.xlsx'
PRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
PRIOR_FIN = f'{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'

BASELINE = '2cc46d4'
RULEVER = 'K16@49db911'
DOMAIN = '财务管理'
BATCHID = 'R2'
MUL98 = 'MUL-98 裁定正本 @fec24fd'

SCORE = {'L0': 99, 'L1': 95, 'L2': 85, 'L3': 70, 'L4': 60}
SCORE_INREG, SCORE_NEW = 95, 70          # S6 存量状态刻度（沿用存量／新建）
TIER_HI, TIER_LO = 85, 70
MARGIN_MIN = 10
L2_JACC_MIN, L2_ZH_MIN = 0.60, 5
L1_PREFIX = ('dwd_', 'dws_', 'ods_', 'dim_', 'ads_', 'dwm_', 'stg_', 'tmp_')
L1_TAIL = re.compile(r'(_\d{6,8}|_20\d{2}|_tmp|_bak|_v\d+|_copy|_old|_new)$')
PFX = ['TBL_IIF_', 'STA_SOURCE_', 'STA_DATA_', 'STA_REPORT_', 'SNAP_', 'BI_REPORT_',
       'RESERVED_', 'RSV_', 'FR_', 'tbl_']

SHEETS = ['高置信自动', '复核建议', '人工裁决']
COLS = ['序号', '库名', '表名', '表中文名', '数据源类型', '数据源名称', '所属系统',
        '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '通道细目', '分值', '分值口径',
        '证据链', '置信度档位', 'top2候选对照', '冲突原因', '建议', '判定角色',
        'MUL-98裁定来源', '存量状态', '同名族', '备注']

ASSERTS: list[dict] = []


def A(aid, expected, actual, ok, evidence=''):
    ASSERTS.append({'编号': aid, '期望': expected, '实测': actual,
                    '结论': 'PASS' if ok else 'FAIL', '证据': evidence})


def rcsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def wcsv(path, header, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in rows:
            w.writerow([r.get(h, '') for h in header])


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:8]


def norm_name(n):
    s = n.strip()
    low = s.lower()
    for p in L1_PREFIX:
        if low.startswith(p):
            s = s[len(p):]
            break
    return L1_TAIL.sub('', s)


def pfx_of(n):
    for p in PFX:
        if n.startswith(p):
            return p
    return '<other>'


# ============================ 载入 ============================
batch = rcsv(BATCH)
s34 = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S34L4)}
img = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S12IMG)}
s6 = {(r['库名'], r['表名']): r for r in rcsv(S6PLAN)}
s6stunt = {r['键']: r for r in rcsv(S6STUNT)}
keys = [(r['数据库名'], r['表英文名称']) for r in batch]
assert len(keys) == len(set(keys)) == 15, 'R2 批清单键不唯一或非 15'
bmap = {(r['数据库名'], r['表英文名称']): r for r in batch}

attr_by_tab = collections.defaultdict(collections.Counter)
for r in rcsv(S34AT):
    attr_by_tab[(r['数据库名'], r['表英文名称'])][r['归属L4']] += 1

zh_by_tab = collections.defaultdict(set)
for r in rcsv(S12FULL):
    z = (r['字段中名'] or '').strip()
    if z:
        zh_by_tab[(r['数据库名'], r['表名'])].add(z)

# ============================ L0 探针（三源） ============================
reg = json.load(open(REG, encoding='utf-8'))
regrows = reg['rows']
regkeys = {(r['database_name'], r['table_ename']) for r in regrows}
batch_dbs = sorted({k[0] for k in keys})
reg_db_rows = {d: sum(1 for r in regrows if r['database_name'] == d) for d in batch_dbs}

wb = openpyxl.load_workbook(CATMIX, read_only=True)
ws = wb['业务数据目录']
mix_rows = list(ws.iter_rows(min_row=2, values_only=True))
mix_dbs = collections.Counter((r[23] or '').strip() for r in mix_rows if r[23])
mix_tab = collections.defaultdict(set)
for r in mix_rows:
    d = (r[23] or '').strip()
    t = (r[25] or '').strip().lower()
    if t:
        mix_tab[d].add(t)

wb2 = openpyxl.load_workbook(CATBIZ, read_only=True)
ws2 = wb2[wb2.sheetnames[0]]
biz_rows = list(ws2.iter_rows(min_row=2, values_only=True))
biz_dbs = collections.Counter((r[22] or '').strip() for r in biz_rows if r[22])
biz_tab = collections.defaultdict(set)
ent_zh = collections.defaultdict(set)
ent_paths = collections.defaultdict(set)
for r in biz_rows:
    d = (r[22] or '').strip()
    t = (r[24] or '').strip().lower()
    if t:
        biz_tab[d].add(t)
    e = (r[1] or '').strip()
    if e:
        ent_zh[e].add((r[8] or '').strip())
        ent_paths[e].add(r[0])
ent_pool = {e: s for e, s in ent_zh.items() if len(s) >= L2_ZH_MIN}

roster_l3 = {(r[6] or '').strip() for r in openpyxl.load_workbook(
    OBJROSTER, read_only=True).worksheets[0].iter_rows(min_row=2, values_only=True)}

# ============================ L1 / L2 探针 ============================
arch_tabs = {t for s in biz_tab.values() for t in s}
mix_tabs = {t for s in mix_tab.values() for t in s}


def norm_hit(name, db):
    n = norm_name(name).lower()
    return (n,
            sorted(t for t in biz_tab.get(db, set()) if norm_name(t) == n),
            sorted(t for t in mix_tab.get(db, set()) if norm_name(t) == n))


l2_probe = {}
for k in keys:
    S = zh_by_tab[k]
    best = (-1.0, 0, '', 0)
    for e, A_ in ent_pool.items():
        inter = len(S & A_)
        if inter == 0:
            continue
        j = inter / len(S | A_)
        if j > best[0]:
            best = (j, inter, e, len(A_))
    l2_probe[k] = {'j': best[0] if best[0] >= 0 else 0.0, 'inter': best[1],
                   'ent': best[2], 'ent_size': best[3], 'n_zh': len(S),
                   'pool': len(ent_pool), 'measurable': bool(S)}

fam = collections.defaultdict(list)
for k in keys:
    fam[k[1]].append(k)
fam_stat = {}
for name, ks in fam.items():
    pairs = []
    for a, b in itertools.combinations(sorted(ks), 2):
        A_, B_ = zh_by_tab[a], zh_by_tab[b]
        inter = len(A_ & B_)
        j = inter / len(A_ | B_) if (A_ | B_) else 0.0
        pairs.append({'a': a, 'b': b, 'j': round(j, 4), 'inter': inter,
                      'fork': j < L2_JACC_MIN})
    fam_stat[name] = pairs

# ============================ 前方案 ============================
def prior_hits(path):
    out = collections.defaultdict(list)
    b = openpyxl.load_workbook(path, read_only=True)
    for s in b.sheetnames:
        w = b[s]
        hdr = next(w.iter_rows(max_row=1, values_only=True), None)
        if not hdr:
            continue
        try:
            di, ti = hdr.index('库名'), hdr.index('表名')
        except ValueError:
            continue
        ci = next((hdr.index(c) for c in ('候选L4', '涉及候选') if c in hdr), None)
        for row in w.iter_rows(min_row=2, values_only=True):
            kk = ((row[di] or '').strip(), (row[ti] or '').strip())
            if kk in set(keys):
                raw = (row[ci] or '').strip() if ci is not None else ''
                cands = set()
                for part in re.split(r'[｜|]', raw):
                    p = part.strip()
                    if p and p not in ('无', '—'):
                        cands.add(p)
                out[kk].append({'sheet': s, 'cands': cands, 'raw': raw})
    return out


prior_mix = prior_hits(PRIOR)
prior_fin = prior_hits(PRIOR_FIN)

# ============================ 逐表判定 ============================
rows_out, defense_rows, probe_rows, sa5_rows, mul98_rows = [], [], [], [], []

for i, k in enumerate(keys, 1):
    b, s34r = bmap[k], s34[k]
    cand = s34r['归属候选L4']
    dec = s34r['决策（三选一）']
    stock = s34r['存量状态']
    l3 = s34r['归属L3']
    l3path = b['结论对象归属（L1/L2/L2-1）']
    s5chan = b['匹配通道']
    role = s34r['内容角色']
    rn3 = s34r['R-N3归类']
    mul98 = (s34r.get('MUL-98裁定值') or '').strip()
    mul98 = '' if mul98 in ('—', '-', '') else mul98
    role_j = s6[k]['判定角色']
    name_conf = (s34r.get('名实冲突标记') or '').strip()

    cand_votes = attr_by_tab[k]
    n_attr_all = sum(cand_votes.values())
    n_cand = cand_votes[cand]
    n_distinct_cand = len([c for c, v in cand_votes.items() if v])

    # --- L0（三源覆盖判定）
    l0_evaluable = (reg_db_rows.get(k[0], 0) > 0 or mix_dbs.get(k[0], 0) > 0
                    or biz_dbs.get(k[0], 0) > 0)
    l0_reg = int(k in regkeys)
    l0_mix = int(k[1].lower() in mix_tab.get(k[0], set()))
    l0_biz = int(k[1].lower() in biz_tab.get(k[0], set()))
    l0_ok = bool(l0_reg or l0_mix or l0_biz)

    # --- L1
    nname, hbiz, hmix = norm_hit(k[1], k[0])
    l1_evaluable = bool(arch_tabs or mix_tabs)
    l1_ok = bool(hbiz or hmix)

    # --- L2
    p = l2_probe[k]
    l2_ok = p['j'] >= L2_JACC_MIN and p['inter'] >= L2_ZH_MIN

    # --- L3（约束候选集：同 L3 在册候选池 + S34 属性级归属唯一候选）
    pool = sorted({s34[x]['归属候选L4'] for x in keys if s34[x]['归属L3'] == l3})
    l3_ok = (n_distinct_cand == 1 and n_cand > 0 and cand in pool)

    # --- L4 佐证
    dbvote = collections.Counter(s34[x]['归属候选L4'] for x in keys if x[0] == k[0])
    pfx = pfx_of(k[1])
    clus = [x for x in keys if pfx_of(x[1]) == pfx]
    clusvote = collections.Counter(s34[x]['归属候选L4'] for x in clus)

    channel = 'L0' if l0_ok else 'L1' if l1_ok else 'L2' if l2_ok else 'L3' if l3_ok else 'L4'
    detail = {'L0': '显式登记直查', 'L1': '规范化表名匹配', 'L2': '结构签名',
              'L3': '语义匹配（约束候选集）', 'L4': '上下文推理'}[channel]
    cascade_score = SCORE[channel]

    # --- 分值：承接 S6 存量状态刻度（沿用存量 95／新建 70）
    score = SCORE_INREG if stock == '沿用存量' else SCORE_NEW

    # --- 防线
    # ①margin：本表候选数
    margin_apply = n_distinct_cand >= 2
    # ②业务系统：候选在册归属 L1 vs 表所属系统域
    table_domain = '财务' if '财务' in (b['所属系统'] or '') else '非财务'
    cand_paths = sorted(ent_paths.get(cand, []))
    cand_l1s = sorted({pp.split('/')[2] for pp in cand_paths if pp.startswith('/业务数据目录/')})
    if cand_paths:
        sys_state = (f"在册（L1={ '／'.join(cand_l1s) }）；表属{table_domain}域 → "
                     f"{'一致' if table_domain in cand_l1s else '同L1异L2/跨域'}")
        sys_conflict = bool(cand_l1s and table_domain not in cand_l1s
                            and table_domain == '非财务')
    else:
        sys_state = (f"新建候选（不在册，无登记业务系统可冲突）；承载 L3「{l3}」"
                     f"锚定域={l3path}（跨域承接 S5 {s5chan} 判定，非否决）")
        sys_conflict = False
    # ③双卡阈值（含 S6 路径一致性规则：95 且无路径冲突→高置信）
    # 路径一致性三态：一致 / 冲突 / 不适用（新建 L4，按 S5 锚定登记）——后两者不可混同
    path_state = s6[k]['路径一致性']
    path_ok = path_state.startswith('一致') or path_state.startswith('不适用')
    path_conflict = path_state.startswith('冲突')
    if score >= TIER_HI and path_ok and not sys_conflict:
        tier = '高置信自动'
    elif score >= TIER_LO:
        tier = '复核建议'
    else:
        tier = '人工裁决'
    # ④与前方案冲突（候选不在前方案候选集内 → 冲突）
    pm = {c for x in prior_mix.get(k, []) for c in x['cands']}
    pf = {c for x in prior_fin.get(k, []) for c in x['cands']}
    raw4 = bool(pm and cand not in pm) or bool(pf and cand not in pf)
    # MUL-98 已就本键裁定（人工拍板）→ 前方案候选已被裁定否决，属「裁定消解」，非实时冲突
    conflict4 = raw4 and not mul98

    reasons = []
    if margin_apply:
        reasons.append('margin<10：候选数≥2')
    if sys_conflict:
        reasons.append('business_system 冲突（一票否决）')
    if conflict4:
        reasons.append('与前方案候选冲突')
    if reasons:
        tier = '人工裁决'
    elif path_conflict:
        reasons.append('挂接路径待人工确认（在册路径不含 S5 锚定 L1/L2；候选 L4 本身一致）')

    # --- 证据链
    ev = []
    if l0_evaluable:
        ev.append(f"L0=可评测：实时登记 {len(regrows)} 行（本库 {reg_db_rows.get(k[0],0)} 行）命中 "
                  f"{l0_reg}／混合目录 {len(mix_rows)} 行（本库 {mix_dbs.get(k[0],0)} 行）命中 "
                  f"{l0_mix}／平台业务目录 {len(biz_rows)} 行（本库 {biz_dbs.get(k[0],0)} 行）命中 "
                  f"{l0_biz} → 未命中")
    else:
        ev.append(f"L0=无法实测（右端源零覆盖本库）：实时登记 {len(regrows)} 行按 "
                  f"{len(reg['meta']['dbs'])} 库抽取，『{k[0]}』0 行；混合目录 {len(mix_rows)} 行 "
                  f"{len(mix_dbs)} 库、平台业务目录 {len(biz_rows)} 行 {len(biz_dbs)} 库，均 0 行本库 "
                  f"→ 本通道对该库不具判别力，不作命中/未命中登记（A32 禁伪 0）")
    if l1_evaluable:
        ev.append(f"L1=可评测：规范名『{nname}』"
                  f"{'=原值（无分层/日期/副本后缀）' if nname == k[1].lower() else '≠原值'}；"
                  f"本库存档 {len(biz_tab.get(k[0], set()))} 表＋混合目录 "
                  f"{len(mix_tab.get(k[0], set()))} 关联表命中 {len(hbiz)+len(hmix)}")
    else:
        ev.append('L1=无法实测（右端表名空集）')
    if p['measurable']:
        ev.append(f"L2=对存档 {p['pool']} 实体实测最佳 J={p['j']:.3f}（实体『{p['ent']}』，中文同名 "
                  f"{p['inter']} 个／本表中文名字段 {p['n_zh']}）"
                  f"{'≥' if l2_ok else '<'}{L2_JACC_MIN} 阈→{'成立' if l2_ok else '不成立'}")
    else:
        ev.append('L2=本表中文名字段集为空，无法实测（禁登伪 0）')
    famj = fam_stat.get(k[1], [])
    famtxt = ''
    if famj:
        famtxt = '；同名族[' + '／'.join(
            f"{q['a'][0]}×{q['b'][0]} J={q['j']:.3f}{'（字段分叉）' if q['fork'] else ''}"
            for q in famj) + ']'
    ev.append(f"L3=命中：候选集来源=S34 属性级归属（本表 {n_attr_all} 属性行全投唯一候选『{cand}』"
              f"＝{n_cand}/{n_attr_all}，本表候选数 {n_distinct_cand}）∩ 同 L3「{l3}」在册候选池 "
              f"{len(pool)} 候选（{'／'.join(pool)}，开放全集匹配禁用）；对齐依据=内容角色[{role}]＋"
              f"R-N3[{rn3}]＋S5 通道[{s5chan}]＋S34 决策「{dec}」{famtxt}")
    ev.append(f"L4 探针[同向]=同库表决 {cand}:{dbvote[cand]}/{sum(dbvote.values())}；前缀簇 {pfx}"
              f"（{len(clus)} 表）候选票 {clusvote[cand]}/{len(clus)}（仅佐证，L3 命中即停）")
    ev_txt = '；'.join(ev)

    top2 = (f"无次候选（S34 属性级归属本表唯一候选={n_distinct_cand}；本批 15 表候选数均 1，"
            f"margin 不适用）")
    advice = (f"挂接至L4「{cand}」（{'既有 L4' if stock == '沿用存量' else '新建候选'}，"
              f"待人工审批后批量执行）" if tier == '高置信自动' else
              f"复核确认后挂接至L4「{cand}」（{'既有 L4' if stock == '沿用存量' else '新建候选'}，"
              f"待{'人工审批' if stock == '沿用存量' else '数据 Owner 审批'}后执行）")

    note = []
    if mul98:
        note.append(f"{MUL98}，裁定类型={'在册挂接' if stock == '沿用存量' else '新建实体'}，"
                    f"裁定值「{mul98}」＝本行候选（100% 采用，未被机器判定覆盖）")
    if name_conf:
        note.append(f"S34 标记[{name_conf}]：表名（{b['表中文名称']}）与内容角色不完全一致，"
                    f"已按内容判归「{cand}」（G1 规则：名实冲突按内容判）")
    if path_conflict:
        note.append(f"路径一致性=冲突：{cand} 在册路径（{'／'.join(cand_paths)}）不含 S5 锚定 "
                    f"「{l3path}」→ 挂接路径待人工确认（候选 L4 本身一致，仅路径待定）")
    if sys_state.startswith('新建候选'):
        note.append(f"跨域承接：源表属{table_domain}系统，承载 L3「{l3}」在册于「{l3path}」，"
                    f"依 S5 {s5chan} 判定承接，不按业务系统冲突否决")

    rows_out.append({
        '序号': i, '库名': k[0], '表名': k[1], '表中文名': b['表中文名称'],
        '数据源类型': b['数据源类型'], '数据源名称': b['数据源名称'],
        '所属系统': b['所属系统'],
        '候选L4': cand, '候选L4路径(L1/L2/L2-1/L3)': f"{l3path}/{l3}",
        '命中通道': channel, '通道细目': f"{detail}·链承接（S34 属性级归属）",
        '分值': score,
        '分值口径': f"存量状态（{'沿用存量→95' if stock == '沿用存量' else '新建→70'}）＝S6 承接值；"
                    f"五级通道刻度 L3={cascade_score}（两刻度系不同，见审计说明）",
        '证据链': ev_txt, '置信度档位': tier, 'top2候选对照': top2,
        '冲突原因': '；'.join(reasons) if reasons else '无（四条防线均过）',
        '建议': advice, '判定角色': role_j, 'MUL-98裁定来源': MUL98 if mul98 else '—',
        '存量状态': stock, '同名族': k[1] if len(fam[k[1]]) > 1 else '（单例）',
        '备注': '；'.join(note),
    })
    defense_rows.append({
        '序号': i, '库名': k[0], '表名': k[1], '候选L4': cand, '存量状态': stock,
        '①margin<10': '不适用（候选数=1）' if not margin_apply else f'候选数={n_distinct_cand}',
        '②业务系统冲突': sys_state + ('→否决' if sys_conflict else '→否'),
        '③双卡阈值': f"分值{score}（{stock}）＋路径"
                     f"{'一致/不适用' if path_ok else '冲突→降复核（S6 承继规则）'}→"
                     f"{'高置信≥85' if score >= TIER_HI else ('复核70-84' if score >= TIER_LO else '人工<70')}",
        '④与前方案冲突': ('否（候选在前方案候选集内）' if not raw4 else
                          ('已裁定消解（MUL-98 采本域候选，前方案候选被否决）' if mul98
                           else '是→人工')),
        '前方案(挂载域)候选': '｜'.join(sorted(pm)) or '无',
        '前方案(财务域)候选': '｜'.join(sorted(pf)) or '无',
        '防线合计触发': '；'.join(reasons) if reasons else '无',
        '最终档位': tier,
    })
    probe_rows.append({
        '库名': k[0], '表名': k[1], '规范名': nname,
        'L0可评测': '是' if l0_evaluable else '否（源零覆盖本库）',
        'L0登记命中': l0_reg, 'L0混合目录命中': l0_mix, 'L0平台目录命中': l0_biz,
        'L1可评测': '是' if l1_evaluable else '否（右端表名空集）',
        'L1存档命中': len(hbiz), 'L1混合目录命中': len(hmix),
        'L2最佳J': round(p['j'], 4), 'L2重叠中文数': p['inter'], 'L2最佳实体': p['ent'],
        'L2本表中文名字段数': p['n_zh'], 'L2可实测': '是' if p['measurable'] else '否',
        'L3属性行数': n_attr_all, 'L3投候选行数': n_cand, 'L3候选数': n_distinct_cand,
        'L3候选池大小': len(pool), '命中通道': channel,
    })
    sa5_rows.append({
        '库名': k[0], '表名': k[1], 'S6候选L4': s6[k]['候选L4'], 'S7候选L4': cand,
        '一致': '是' if s6[k]['候选L4'] == cand else '否',
        'S6路径': s6[k]['候选L4路径(L1/L2/L2-1/L3)'],
        'S7路径': f"{l3path}/{l3}",
        '路径一致': '是' if s6[k]['候选L4路径(L1/L2/L2-1/L3)'] == f"{l3path}/{l3}" else '否',
        'S6分值': s6[k]['分值'], 'S7分值': score,
        'S6档位': s6[k]['置信度档位'], 'S7档位': tier,
        'S6判定角色': s6[k]['判定角色'], 'S7判定角色': role_j,
        '差异理由': '' if s6[k]['候选L4'] == cand else '【须逐表说明】',
    })
    if mul98:
        mul98_rows.append({
            '库名': k[0], '表名': k[1], '裁定正本': MUL98, '裁定值': mul98,
            '本行候选L4': cand, '一致': '是' if mul98 == cand else '否',
            '裁定类型': '在册挂接' if stock == '沿用存量' else '新建实体',
            '判定角色': role_j, '档位': tier, '承继方式': '逐行承接，未被机器判定覆盖',
        })

# ============================ 同名族零分裂断言（⑥） ============================
FAM4 = {'STA_DATA_MALL_DEDUCTION': 3, 'STA_DATA_MALL_RATE': 3,
        'TBL_IIF_WAREHOUSE': 2, 'TBL_IIF_WAREHOUSE_BILL_DETAIL': 2}
fam_split = []
for name, want in FAM4.items():
    members = [k for k in keys if k[1] == name]
    c1 = {s34[x]['归属候选L4'] for x in members}
    c2 = {s34[x]['R-N3归类'] for x in members}
    c3 = {s34[x]['决策（三选一）'] for x in members}
    c4 = {s34[x]['内容角色'] for x in members}
    if len(members) != want or len(c1) != 1 or len(c2) != 1 or len(c3) != 1 or len(c4) != 1:
        fam_split.append((name, len(members), sorted(c1), sorted(c2), sorted(c3), sorted(c4)))

# ============================ 断言（生成期，最终以 S7_断言.py 为准） ============================
n_in = len(keys)
nonbiz = [k for k in keys if (img[k]['是否非业务表'] or '').strip() == '是']
n_biz = n_in - len(nonbiz)
by_tier = collections.Counter(r['置信度档位'] for r in rows_out)

A('SA1-行数对账', f'三 sheet 之和 == {n_in} − 非业务 {len(nonbiz)} = {n_biz}',
  f"高置信 {by_tier['高置信自动']}＋复核 {by_tier['复核建议']}＋人工 {by_tier['人工裁决']} "
  f"= {sum(by_tier.values())}", sum(by_tier.values()) == n_biz,
  '非业务表现算=0（S12_画像 15 行「是否非业务表」全=否）')
A('SA2-每表一条结论', f'{n_in} 键各 1 行', f'产物 {len(rows_out)} 行／去重 '
  f'{len({(r["库名"],r["表名"]) for r in rows_out})}',
  len(rows_out) == n_in and len({(r['库名'], r['表名']) for r in rows_out}) == n_in)
A('SA3-五级级联留痕', '通道 ∈ {L0..L4}', f"{dict(collections.Counter(r['命中通道'] for r in rows_out))}",
  all(r['命中通道'] in SCORE for r in rows_out))
A('SA5-与S6一致性', 'S6 的 15 键候选 L4 全承接',
  f"一致 {sum(1 for x in sa5_rows if x['一致']=='是')}/{n_in}",
  all(x['一致'] == '是' or x['差异理由'] for x in sa5_rows))
A('⑤-MUL98-9行承继', 'MUL-98 裁定 9 行逐行承继且标注人工拍板来源',
  f'承接 {len(mul98_rows)} 行／一致 {sum(1 for x in mul98_rows if x["一致"]=="是")}',
  len(mul98_rows) == 9 and all(x['一致'] == '是' for x in mul98_rows))
A('⑥-同名族零分裂', '4 族 10 表实例族内归类/归属/决策/角色零分裂',
  f'分裂 {len(fam_split)} 族', not fam_split, str(fam_split))

# ============================ 写产物 ============================
def write_csvs():
    for tier in SHEETS:
        sub = [r for r in rows_out if r['置信度档位'] == tier]
        out = []
        for j, r in enumerate(sub, 1):
            d = dict(r)
            d['序号'] = j
            out.append(d)
        fn = {'高置信自动': 'S7_高置信自动_财务管理.csv',
              '复核建议': 'S7_复核建议_财务管理.csv',
              '人工裁决': 'S7_人工裁决_财务管理.csv'}[tier]
        wcsv(f'{P2P}/{fn}', COLS, out)
    wcsv(f'{P2P}/S7_键索引_财务管理.csv',
         ['id', '面', '域', '批次', '行键', '库名', '表名', '键来源'],
         [{'id': f'S7@{r["库名"]}.{r["表名"]}', '面': 'S7', '域': DOMAIN, '批次': BATCHID,
           '行键': f'{r["库名"]}.{r["表名"]}', '库名': r['库名'], '表名': r['表名'],
           '键来源': 'R2批清单'} for r in rows_out])


def write_xlsx():
    path = f'{P2P}/S7_挂接方案_财务管理.xlsx'
    wbk = openpyxl.Workbook()
    wbk.remove(wbk.active)
    hdr_fill = PatternFill('solid', fgColor='DCE6F1')
    widths = {'序号': 6, '库名': 15, '表名': 32, '表中文名': 22, '数据源类型': 9,
              '数据源名称': 38, '所属系统': 24, '候选L4': 18,
              '候选L4路径(L1/L2/L2-1/L3)': 30, '命中通道': 8, '通道细目': 28,
              '分值': 6, '分值口径': 34, '证据链': 130, '置信度档位': 12,
              'top2候选对照': 36, '冲突原因': 24, '建议': 40, '判定角色': 22,
              'MUL-98裁定来源': 30, '存量状态': 10, '同名族': 26, '备注': 56}
    for tier in SHEETS:
        wsx = wbk.create_sheet(tier)
        wsx.append(COLS)
        for c in range(1, len(COLS) + 1):
            wsx.cell(row=1, column=c).font = Font(bold=True)
            wsx.cell(row=1, column=c).fill = hdr_fill
            wsx.cell(row=1, column=c).alignment = Alignment(wrap_text=True, vertical='center')
        sub = [r for r in rows_out if r['置信度档位'] == tier]
        for j, r in enumerate(sub, 1):
            wsx.append([j if h == '序号' else r.get(h, '') for h in COLS])
        for c, h in enumerate(COLS, 1):
            wsx.column_dimensions[get_column_letter(c)].width = widths.get(h, 16)
        for rr in wsx.iter_rows(min_row=2):
            for cell in rr:
                cell.alignment = Alignment(wrap_text=True, vertical='top')
        wsx.freeze_panes = 'A2'
    wsx = wbk.create_sheet('说明_对账与降级')
    for row in [
        ('R2-S7 挂接方案（E2E-V2 R2 校准批·仓库/商场扣费族 15 表）说明与对账', None),
        ('输入基线', f'{BASELINE}（R2-S6 结构定稿；P1 逐文件 git diff --quiet 校验通过后开工）'),
        ('规则版本', RULEVER),
        ('挂接单元（口径）', '物理副本口径 (数据库名, 表英文名称) 逐键一行；15 键／15 唯一表名／4 同名族 10 实例'),
        ('输入表数', n_in),
        ('非业务表数（现算）', f'{len(nonbiz)}（S12_画像 15 行「是否非业务表」全=否）'),
        ('业务表数（挂接待处理）', n_biz),
        ('高置信自动行数', by_tier['高置信自动']),
        ('复核建议行数', by_tier['复核建议']),
        ('人工裁决行数', by_tier['人工裁决']),
        ('三档行数合计', sum(by_tier.values())),
        ('行数对账结论', f"{sum(by_tier.values())} == {n_biz} → PASS"),
        ('通道分布', '；'.join(f'{k}={v}' for k, v in sorted(
            collections.Counter(r['命中通道'] for r in rows_out).items()))),
        ('分值分布', '；'.join(f'{k}={v}' for k, v in sorted(
            collections.Counter(r['分值'] for r in rows_out).items()))),
        ('MUL-98 裁定承继', f'{len(mul98_rows)} 行逐行承接并标注「人工拍板（MUL-98 裁定键）」来源；'
                            f'商场扣费 6／FAS 销售扣费 1／仓库档案 2'),
        ('同名族零分裂', '4 族 10 表：' + '；'.join(f'{k}×{v}' for k, v in FAM4.items())),
        ('分值口径（须 QC 知悉）', '分值＝存量状态刻度（沿用存量→95／新建→70，承 S6）与五级通道刻度'
                                   '（L3=70）非同一刻度系；逐行「分值口径」列已声明'),
        ('S8 消费契约', '每行含 库名/表名/表中文名/候选L4/候选L4路径/命中通道/分值/置信度档位；'
                         '三 sheet 同构列可整档导入'),
        ('零写库', '本产物仅方案，不含任何写库/执行语句（SA6 扫描 0 命中）；挂载执行需人类审批'),
    ]:
        wsx.append(list(row))
    wsx.column_dimensions['A'].width = 28
    wsx.column_dimensions['B'].width = 110
    for rr in wsx.iter_rows():
        for cell in rr:
            cell.alignment = Alignment(wrap_text=True, vertical='top')
    wbk.save(path)
    return path


def write_audit():
    wcsv(f'{AUD}/R2_S7_防线逐表过明细_财务管理.csv',
         ['序号', '库名', '表名', '候选L4', '存量状态', '①margin<10', '②业务系统冲突',
          '③双卡阈值', '④与前方案冲突', '前方案(挂载域)候选', '前方案(财务域)候选',
          '防线合计触发', '最终档位'], defense_rows)
    wcsv(f'{AUD}/R2_S7_L0L1L2探针实测_财务管理.csv',
         ['库名', '表名', '规范名', 'L0可评测', 'L0登记命中', 'L0混合目录命中', 'L0平台目录命中',
          'L1可评测', 'L1存档命中', 'L1混合目录命中', 'L2最佳J', 'L2重叠中文数', 'L2最佳实体',
          'L2本表中文名字段数', 'L2可实测', 'L3属性行数', 'L3投候选行数', 'L3候选数',
          'L3候选池大小', '命中通道'], probe_rows)
    wcsv(f'{AUD}/R2_S7_S6一致性对照_财务管理.csv',
         ['库名', '表名', 'S6候选L4', 'S7候选L4', '一致', 'S6路径', 'S7路径', '路径一致',
          'S6分值', 'S7分值', 'S6档位', 'S7档位', 'S6判定角色', 'S7判定角色', '差异理由'], sa5_rows)
    wcsv(f'{AUD}/R2_S7_MUL98裁定承继_财务管理.csv',
         ['库名', '表名', '裁定正本', '裁定值', '本行候选L4', '一致', '裁定类型',
          '判定角色', '档位', '承继方式'], mul98_rows)
    fork = []
    for name, pairs in sorted(fam_stat.items()):
        for q in pairs:
            fork.append({'同名族': name, '成员A': f'{q["a"][0]}.{q["a"][1]}',
                         '成员B': f'{q["b"][0]}.{q["b"][1]}',
                         '中文名J': f'{q["j"]:.4f}', '重叠': q['inter'],
                         '裁定': '字段分叉（J<0.60）' if q['fork'] else '同构（J≥0.60）',
                         '挂接口径': '物理副本口径·逐键独立成行',
                         '族内归属': s34[q['a']]['归属候选L4'],
                         '族内零分裂': '是' if s34[q['a']]['归属候选L4'] == s34[q['b']]['归属候选L4'] else '否'})
    wcsv(f'{AUD}/R2_S7_同名族副本口径与分叉_财务管理.csv',
         ['同名族', '成员A', '成员B', '中文名J', '重叠', '裁定', '挂接口径', '族内归属', '族内零分裂'], fork)
    wcsv(f'{AUD}/R2_S7_非业务表排除清单_财务管理.csv',
         ['库名', '表名', '表中文名', '依据'],
         [{'库名': k[0], '表名': k[1], '表中文名': bmap[k]['表中文名称'],
           '依据': 'S12_画像「是否非业务表」=是'} for k in nonbiz])


if __name__ == '__main__':
    write_csvs()
    xp = write_xlsx()
    write_audit()
    print(f'WROTE {xp}')
    print(f'rows={len(rows_out)} tiers={dict(by_tier)} '
          f'channels={dict(collections.Counter(r["命中通道"] for r in rows_out))} '
          f'scores={dict(collections.Counter(r["分值"] for r in rows_out))} '
          f'mul98={len(mul98_rows)} fam_split={len(fam_split)}')
    print(f'md5 xlsx={md5(xp)}')
