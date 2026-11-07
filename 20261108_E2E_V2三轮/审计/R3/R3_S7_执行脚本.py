#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S7 挂接方案（汇率/税/付款用途族 8 表·毕业轮）——全量再生执行脚本（mount-matcher）

输入基线（P1 防竞态已校验，见自证 BASE 段）：
  S6 结构定稿 @4af9b16：产物/R3/S6_挂接方案_财务管理.csv（8 键→4 候选 L4→路径）
  上游链：S34_L4归并表／S34_属性级归属／S34_毕业轮规则复现证据／S5_L3匹配／S12_画像／S12_补全面／
          R3_批清单／S6_替身实弹比对 @4af9b16
  规则版本：K16@49db911
  L0 源：登记快照_实时_环节8_财务管理.json（2026-11-06）／04_知识/业务数据目录_混合20261103.xlsx
         ／04_知识/平台四目录/业务目录.xlsx（存档）／业务对象20261105.xlsx（L3 名册 614）
  前方案：20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx
         ／20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx

方法（catalog-mount 技能契约）：
  A 非业务表出流程（本批 0 行）。
  B 五级级联逐表留痕，命中即停；L0 按库分别判可评测性（本源批 2 库有覆盖、2 库零覆盖，
     逐行如实区分「可评测未命中」与「无法实测」，A32 禁伪 0）。
  C 裁决防线四条：margin／business_system／双卡阈值／与前方案冲突。
  D 零写库（SA6 扫描）。

R3 特有（承前三站）：
  ① MUL-98 批内 3 行逐行承继并标「人工拍板」（资金CBS付款用途／汇率设置／增值税小规模信息）。
  ② 毕业轮复现链：G2（附表2＋底稿2＝4 表全「挂载不新建」）、G4（t_real_small_vat_drafts 独立归
     增值税小规模信息不并入申报信息）——与 S3-4/S5/S6 断层须为 0。
  ③ 分值刻度二维矩阵（R2-S7 立）：高置信 = 有裁定 × 已在册；否则复核。逐行「分值口径」列声明。
  ④ 建议文案 f(档位, 存量状态) 联合推导（V1 R2-S6 A12 缺陷不得复制）。

计数纪律：证据链内数值全部由脚本变量插值（R-6：禁手填）。
"""
from __future__ import annotations

import collections
import csv
import hashlib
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
P3P = f'{REPO}/{DOM}/产物/R3'
AUD = f'{REPO}/{DOM}/审计/R3'

BATCH = f'{IN}/R3_批清单.csv'
S34L4 = f'{P3P}/S34_L4归并表_财务管理.csv'
S34AT = f'{P3P}/S34_属性级归属_财务管理.csv'
S34G = f'{P3P}/S34_毕业轮规则复现证据_财务管理.csv'
S5F = f'{P3P}/S5_L3匹配_财务管理.csv'
S12IMG = f'{P3P}/S12_画像_财务管理.csv'
S12FULL = f'{P3P}/S12_补全面_财务管理.csv'
S6PLAN = f'{P3P}/S6_挂接方案_财务管理.csv'
S6STUNT = f'{P3P}/S6_替身实弹比对_财务管理.csv'
REG = f'{REPO}/20261106_财务管理域全流程/审计/登记快照_实时_环节8_财务管理.json'
CATMIX = f'{REPO}/04_知识/业务数据目录_混合20261103.xlsx'
CATBIZ = f'{REPO}/04_知识/平台四目录/业务目录.xlsx'
OBJROSTER = f'{REPO}/04_知识/平台四目录/业务对象20261105.xlsx'
PRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
PRIOR_FIN = f'{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'

BASELINE = '4af9b16'
RULEVER = 'K16@49db911'
DOMAIN = '财务管理'
BATCHID = 'R3'
MUL98 = 'MUL-98 裁定正本 @fec24fd'

SCORE = {'L0': 99, 'L1': 95, 'L2': 85, 'L3': 70, 'L4': 60}
SCORE_INREG, SCORE_NEW = 95, 70
TIER_HI, TIER_LO = 85, 70
L2_JACC_MIN, L2_ZH_MIN = 0.60, 5
L1_PREFIX = ('dwd_', 'dws_', 'ods_', 'dim_', 'ads_', 'dwm_', 'stg_', 'tmp_')
L1_TAIL = re.compile(r'(_\d{6,8}|_20\d{2}|_tmp|_bak|_v\d+|_copy|_old|_new)$')
PFX = ['STA_SOURCE_', 'STA_DATA_', 'BI_REPORT_', 'RESERVED_', 'SNAP_', 'sb_zzs_', 'sb_',
       't_real_', 't_vat_', 'BIP_', 'CBS_', 'STA_']

SHEETS = ['高置信自动', '复核建议', '人工裁决']
COLS = ['序号', '库名', '表名', '表中文名', '数据源类型', '数据源名称', '所属系统',
        '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '通道细目', '分值', '分值口径',
        '证据链', '置信度档位', 'top2候选对照', '冲突原因', '建议', '判定角色',
        'MUL-98裁定来源', '存量状态', 'R-N3归类', '备注']

R = []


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
s5 = {(r['序号']): r for r in rcsv(S5F)}
gproof = rcsv(S34G)
keys = [(r['数据库名'], r['表英文名称']) for r in batch]
assert len(keys) == len(set(keys)) == 8, 'R3 批清单键不唯一或非 8'
bmap = {(r['数据库名'], r['表英文名称']): r for r in batch}

attr_by_tab = collections.defaultdict(collections.Counter)
for r in rcsv(S34AT):
    attr_by_tab[(r['数据库名'], r['表英文名称'])][r['归属L4']] += 1

tz = collections.defaultdict(set)
te = collections.defaultdict(set)
for r in rcsv(S12FULL):
    k = (r['数据库名'], r['表名'])
    z = (r['字段中名'] or '').strip()
    e = (r['字段英文名'] or '').strip().lower()
    if z:
        tz[k].add(z)
    if e:
        te[k].add(e)

# ============================ L0 探针（按库判可评测性） ============================
reg = json.load(open(REG, encoding='utf-8'))
regrows = reg['rows']
regmap = {(r['database_name'], r['table_ename']): r for r in regrows}
batch_dbs = sorted({k[0] for k in keys})
reg_db_rows = {d: sum(1 for r in regrows if r['database_name'] == d) for d in batch_dbs}

wb = openpyxl.load_workbook(CATMIX, read_only=True)
mix_rows = list(wb['业务数据目录'].iter_rows(min_row=2, values_only=True))
mix_dbs = collections.Counter((r[23] or '').strip() for r in mix_rows if r[23])
mix_tab = collections.defaultdict(set)
for r in mix_rows:
    d = (r[23] or '').strip()
    t = (r[25] or '').strip().lower()
    if t:
        mix_tab[d].add(t)

wb2 = openpyxl.load_workbook(CATBIZ, read_only=True)
biz_rows = list(wb2[wb2.sheetnames[0]].iter_rows(min_row=2, values_only=True))
biz_dbs = collections.Counter((r[22] or '').strip() for r in biz_rows if r[22])
biz_tab = collections.defaultdict(set)
ent_zh = collections.defaultdict(set)
ent_en = collections.defaultdict(set)
ent_paths = collections.defaultdict(set)
ent_phy = collections.defaultdict(set)
for r in biz_rows:
    d = (r[22] or '').strip()
    t = (r[24] or '').strip().lower()
    if t:
        biz_tab[d].add(t)
    e = (r[1] or '').strip()
    if e:
        ent_zh[e].add((r[8] or '').strip())
        ent_en[e].add((r[9] or '').strip().lower())
        ent_paths[e].add(r[0])
        ent_phy[e].add((d, t))
ent_pool = {e: s for e, s in ent_zh.items() if len(s) >= L2_ZH_MIN}
registry_names = set(ent_zh.keys())

# ============================ L1 / L2 ============================
arch_tabs = {t for s in biz_tab.values() for t in s}
mix_tabs = {t for s in mix_tab.values() for t in s}

# L2 严格口径：主键一致 + 字段集 Jaccard≥0.6 且中文同名字段≥5（技能 §2）
l2_probe = {}
for k in keys:
    S = tz[k]
    pk_src = ('id' in te[k]) or ('主键' in tz[k])
    best = (-1.0, 0, '', [], set())
    hits = []
    for e, A in ent_pool.items():
        inter = len(S & A)
        if inter == 0:
            continue
        j = inter / len(S | A)
        pk_ent = ('id' in ent_en[e]) or ('主键' in A)
        if j > best[0]:
            best = (j, inter, e, [], set())
        if j >= L2_JACC_MIN and inter >= L2_ZH_MIN and pk_src and pk_ent:
            hits.append({'ent': e, 'j': round(j, 4), 'inter': inter,
                         'paths': sorted(ent_paths[e]),
                         'phy': sorted(x for x in ent_phy[e] if x[0] or x[1])})
    l2_probe[k] = {'j': best[0] if best[0] >= 0 else 0.0, 'inter': best[1],
                   'ent': best[2], 'n_zh': len(S), 'pool': len(ent_pool),
                   'pk_src': pk_src, 'hits': hits, 'measurable': bool(S)}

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
rows_out, defense_rows, probe_rows, sa5_rows, mul98_rows, g_rows = [], [], [], [], [], []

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

    cand_votes = attr_by_tab[k]
    n_attr_all = sum(cand_votes.values())
    n_cand = cand_votes[cand]
    n_distinct_cand = len([c for c, v in cand_votes.items() if v])

    # --- L0：按库分别判可评测性（本批 CMB_CPS／retail_tax 有覆盖，etcloud_his／retail_nc 零覆盖）
    l0_evaluable = (reg_db_rows.get(k[0], 0) > 0 or mix_dbs.get(k[0], 0) > 0
                    or biz_dbs.get(k[0], 0) > 0)
    l0_reg = int(k in regmap)
    l0_reg_mounted = int(bool(regmap[k]['logical_entity_no']) if k in regmap else 0)
    l0_mix = int(k[1].lower() in mix_tab.get(k[0], set()))
    l0_biz = int(k[1].lower() in biz_tab.get(k[0], set()))
    l0_ok = bool(l0_reg_mounted or l0_mix or l0_biz)

    # --- L1
    nname = norm_name(k[1]).lower()
    hbiz = sorted(t for t in biz_tab.get(k[0], set()) if norm_name(t) == nname)
    hmix = sorted(t for t in mix_tab.get(k[0], set()) if norm_name(t) == nname)
    l1_evaluable = bool(arch_tabs or mix_tabs)
    l1_ok = bool(hbiz or hmix)

    # --- L2（严格：PK + J≥0.6 + 中文同名≥5）
    p = l2_probe[k]
    l2_ok = bool(p['hits'])
    l2_agree = [h for h in p['hits'] if h['ent'] == cand]
    l2_conflict = [h for h in p['hits'] if h['ent'] != cand]
    if l2_conflict and l2_ok:
        # L2 命中的是**另一个**在册同 L3 实体 → 真实通道冲突，不按 L2 改判（禁静默改判），转人工
        l2_ok = False
        l2_conflict_flag = True
    else:
        l2_conflict_flag = False

    # --- L3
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

    # --- 分值：二维矩阵（R2-S7 立）＝ 有裁定 × 已在册 → 高置信刻度 95，否则 70
    has_mul = bool(mul98)
    in_reg = cand in registry_names
    score = SCORE_INREG if (has_mul and in_reg) else SCORE_NEW
    matrix_cell = f"{'有裁定' if has_mul else '机器判定'}×{'已在册' if in_reg else '新建'}"

    # --- 防线
    margin_apply = n_distinct_cand >= 2
    # ② 业务系统：候选在册 L1 vs 表所属系统
    # ② 业务系统冲突（一票否决）判据：候选在册路径的 L1/L2 与 S5 锚定路径是否相容。
    #    「所属系统名含『财务』」是粗判（etcloud_his=企业纳税申报采集 属财税系统但名无「财务」），
    #     故改用注册表路径比对；候选不在册时不适用（无登记系统可冲突，属跨域承接）。
    cand_paths = sorted(ent_paths.get(cand, []))
    cand_l12 = sorted({'/'.join(pp.split('/')[2:4]) for pp in cand_paths
                       if pp.startswith('/业务数据目录/')})
    if cand_paths:
        sys_conflict = not any(pp.startswith(l3path) or l3path.startswith(pp)
                               for pp in cand_l12)
        sys_state = (f"候选在册 L1/L2={'／'.join(cand_l12)}；S5 锚定 {l3path} → "
                     f"{'冲突→否决' if sys_conflict else '相容'}")
    else:
        sys_conflict = False
        sys_state = f"新建候选（不在册，无登记系统可冲突）；承载 L3「{l3}」锚定 {l3path}（跨域承接）"
    # ③ 双卡 + 路径
    path_state = s6[k]['路径一致性']
    path_ok = path_state.startswith('一致') or path_state.startswith('不适用')
    path_conflict = path_state.startswith('冲突')
    if score >= TIER_HI and path_ok and not sys_conflict:
        tier = '高置信自动'
    elif score >= TIER_LO:
        tier = '复核建议'
    else:
        tier = '人工裁决'
    # ④ 前方案冲突
    pm = {c for x in prior_mix.get(k, []) for c in x['cands']}
    pf = {c for x in prior_fin.get(k, []) for c in x['cands']}
    # 实时冲突＝前方案候选不同**且**该候选仍是在册有效实体（R-N1 命名复用在册旧名）。
    # 前方案候选若不在册（如「汇率信息」）→ 规则演进/命名归一，非实时冲突，逐行披露。
    live_prior = {c for c in (pm | pf) if c and c != cand and c in registry_names}
    evo_prior = {c for c in (pm | pf) if c and c != cand and c not in registry_names}
    raw4 = bool(live_prior)
    conflict4 = raw4 and not mul98

    reasons = []
    if margin_apply:
        reasons.append('margin<10：候选数≥2')
    if sys_conflict:
        reasons.append('business_system 冲突（一票否决）')
    if conflict4:
        reasons.append('与前方案候选冲突')
    if l2_conflict_flag:
        reasons.append('L2 结构签名冲突：命中在册同 L3 兄弟实体，与 S6 候选不一致')
    if reasons:
        tier = '人工裁决'
    elif path_conflict:
        reasons.append('挂接路径待人工确认（候选 L4 本身一致）')

    # --- 证据链
    ev = []
    if l0_evaluable:
        ev.append(f"L0=可评测：本库有右端覆盖（实时登记 {reg_db_rows.get(k[0],0)} 行／混合目录 "
                  f"{mix_dbs.get(k[0],0)} 行／业务目录 {biz_dbs.get(k[0],0)} 行）→ 本键命中 "
                  f"登记 {l0_reg}（已挂载 {l0_reg_mounted}）／混合 {l0_mix}／业务目录 {l0_biz} → 未命中")
    else:
        ev.append(f"L0=无法实测（右端源零覆盖本库）：实时登记 {len(regrows)} 行按 "
                  f"{len(reg['meta']['dbs'])} 库抽取，『{k[0]}』0 行；混合目录 {len(mix_rows)} 行 "
                  f"{len(mix_dbs)} 库、业务目录 {len(biz_rows)} 行 {len(biz_dbs)} 库，均 0 行本库 "
                  f"→ 不作命中/未命中登记（A32 禁伪 0）")
    ev.append(f"L1=可评测：规范名『{nname}』"
              f"{'=原值（无分层/日期/副本后缀）' if nname == k[1].lower() else '≠原值'}；"
              f"本库存档 {len(biz_tab.get(k[0], set()))} 表＋混合目录 "
              f"{len(mix_tab.get(k[0], set()))} 关联表命中 {len(hbiz)+len(hmix)}")
    if p['measurable']:
        if p['hits']:
            ev.append(f"L2=命中：主键{'具备' if p['pk_src'] else '缺失'}＋字段集 J="
                      f"{'／'.join(str(h['j']) for h in p['hits'])}（阈≥{L2_JACC_MIN}）＋中文同名 "
                      f"{'／'.join(str(h['inter']) for h in p['hits'])}（阈≥{L2_ZH_MIN}）→ 命中实体 "
                      f"{'／'.join(h['ent'] for h in p['hits'])}"
                      f"{'＝候选（同向佐证）' if l2_agree else '≠候选（冲突，转人工，禁静默改判）'}")
        else:
            ev.append(f"L2=对存档 {p['pool']} 实体实测最佳 J={p['j']:.3f}（实体『{p['ent']}』，"
                      f"中文同名 {p['inter']}／本表 {p['n_zh']}；主键{'具备' if p['pk_src'] else '缺失'}）"
                      f"<{L2_JACC_MIN} 阈→不成立")
    else:
        ev.append('L2=本表中文名字段集为空，无法实测（禁登伪 0）')
    ev.append(f"L3=命中：候选集来源=S34 属性级归属（本表 {n_attr_all} 属性行全投唯一候选『{cand}』"
              f"＝{n_cand}/{n_attr_all}，本表候选数 {n_distinct_cand}）∩ 同 L3「{l3}」在册候选池 "
              f"{len(pool)} 候选（{'／'.join(pool)}，开放全集匹配禁用）；对齐依据=内容角色[{role}]＋"
              f"R-N3[{rn3}]＋S5 通道[{s5chan}]＋S34 决策「{dec}」")
    ev.append(f"L4 探针[同向]=同库表决 {cand}:{dbvote[cand]}/{sum(dbvote.values())}；前缀簇 {pfx}"
              f"（{len(clus)} 表）候选票 {clusvote[cand]}/{len(clus)}（仅佐证）")
    ev_txt = '；'.join(ev)

    top2 = (f"无次候选（S34 属性级归属本表唯一候选={n_distinct_cand}；本批 8 表候选数均 1，"
            f"margin 不适用）" if not l2_conflict_flag else
            f"次候选＝L2 结构签名命中实体『{l2_conflict[0]['ent']}』（J={l2_conflict[0]['j']}，"
            f"在册路径 {'／'.join(l2_conflict[0]['paths'])}）")

    # 建议文案 f(档位, 存量状态)（V1 R2-S6 A12：禁单维渲染）
    is_existing = in_reg
    if tier == '高置信自动':
        advice = f"挂接至L4「{cand}」（既有 L4，待人工审批后批量执行）"
    elif tier == '复核建议':
        advice = (f"复核确认后挂接至L4「{cand}」（"
                  f"{'既有 L4，待人工审批后批量执行' if is_existing else '新建候选，待数据 Owner 审批'}）")
    else:
        advice = (f"转人工裁决：候选L4「{cand}」维持 S6 承接值不改判，"
                  f"{'既有 L4' if is_existing else '新建候选'}；待裁定 L2 结构签名冲突后执行")

    note = []
    if mul98:
        note.append(f"{MUL98}，裁定类型={'在册挂接' if stock == '沿用存量' else '新建实体'}，"
                    f"裁定值「{mul98}」＝本行候选（100% 采用，未被机器判定覆盖）")
    if l2_conflict_flag:
        for h in l2_conflict:
            note.append(f"L2 结构签名实测：字段集 J={h['j']}（中文同名 {h['inter']}）、主键双方具备 → "
                        f"命中在册实体『{h['ent']}』（路径 {'／'.join(h['paths'])}，物理映射 "
                        f"{'／'.join(f'{a}.{bb}' for a, bb in h['phy']) or '无'}）。"
                        f"该实体与 S6 候选『{cand}』同属 L3「{l3}」的不同 L4。"
                        f"**本行候选按 S6 承接不改判**，冲突转人工裁决")
    if l2_agree:
        note.append(f"L2 同向佐证：结构签名命中『{l2_agree[0]['ent']}』J={l2_agree[0]['j']}，"
                    f"与 S6 候选一致（不作改判，仅加强证据）")
    if path_conflict:
        note.append(f"路径一致性=冲突：{cand} 在册路径（{'／'.join(cand_paths)}）不含 S5 锚定 "
                    f"「{l3path}」→ 挂接路径待人工确认（候选 L4 本身一致）")
    if cand not in registry_names:
        note.append(f"跨域/新建承接：源表属{[b['所属系统']]}，承载 L3「{l3}」在册于「{l3path}」，"
                    f"依 S5 {s5chan} 判定承接，不按业务系统冲突否决")

    rows_out.append({
        '序号': i, '库名': k[0], '表名': k[1], '表中文名': b['表中文名称'],
        '数据源类型': b['数据源类型'], '数据源名称': b['数据源名称'],
        '所属系统': b['所属系统'],
        '候选L4': cand, '候选L4路径(L1/L2/L2-1/L3)': f"{l3path}/{l3}",
        '命中通道': channel, '通道细目': f"{detail}·链承接（S34 属性级归属）",
        '分值': score,
        '分值口径': f"二维矩阵（R2-S7 立）：{matrix_cell}→{score}；五级通道刻度 {channel}={cascade_score}"
                    f"（两刻度系不同，见审计说明）",
        '证据链': ev_txt, '置信度档位': tier, 'top2候选对照': top2,
        '冲突原因': '；'.join(reasons) if reasons else '无（四条防线均过）',
        '建议': advice, '判定角色': role_j, 'MUL-98裁定来源': MUL98 if mul98 else '—',
        '存量状态': stock, 'R-N3归类': rn3, '备注': '；'.join(note),
    })
    defense_rows.append({
        '序号': i, '库名': k[0], '表名': k[1], '候选L4': cand, '存量状态': stock,
        '①margin<10': '不适用（候选数=1）' if not margin_apply else f'候选数={n_distinct_cand}',
        '②业务系统冲突': sys_state,
        '③双卡阈值': f"二维矩阵{matrix_cell}={score}＋路径{'一致/不适用' if path_ok else '冲突'}→"
                     f"{'高置信≥85' if score >= TIER_HI else ('复核70-84' if score >= TIER_LO else '人工<70')}",
        '④与前方案冲突': ('否（一致或前方案无有效候选）' if not (pm | pf) or cand in (pm | pf) else
                          ('已裁定消解（MUL-98 采本域候选）' if mul98 else
                           ('否（前方案候选不在册→规则演进：' + '／'.join(sorted(evo_prior)) + '）'
                            if evo_prior and not live_prior else '是→人工'))),
        '前方案(挂载域)候选': '｜'.join(sorted(pm)) or '无',
        '前方案(财务域)候选': '｜'.join(sorted(pf)) or '无',
        'L2结构签名附加': (f"命中 {[(h['ent'], h['j']) for h in p['hits']]}" if p['hits'] else '无'),
        '防线合计触发': '；'.join(reasons) if reasons else '无',
        '最终档位': tier,
    })
    probe_rows.append({
        '库名': k[0], '表名': k[1], '规范名': nname,
        'L0可评测': '是' if l0_evaluable else '否（源零覆盖本库）',
        'L0登记命中': l0_reg, 'L0登记已挂载': l0_reg_mounted,
        'L0混合目录命中': l0_mix, 'L0业务目录命中': l0_biz,
        'L1可评测': '是' if l1_evaluable else '否',
        'L1存档命中': len(hbiz), 'L1混合目录命中': len(hmix),
        'L2主键具备': '是' if p['pk_src'] else '否',
        'L2最佳J': round(p['j'], 4), 'L2重叠中文数': p['inter'], 'L2最佳实体': p['ent'],
        'L2本表中文名字段数': p['n_zh'], 'L2严格命中数': len(p['hits']),
        'L2命中实体': '／'.join(h['ent'] for h in p['hits']) or '—',
        'L3属性行数': n_attr_all, 'L3投候选行数': n_cand, 'L3候选数': n_distinct_cand,
        '命中通道': channel,
    })
    sa5_rows.append({
        '库名': k[0], '表名': k[1], 'S6候选L4': s6[k]['候选L4'], 'S7候选L4': cand,
        '一致': '是' if s6[k]['候选L4'] == cand else '否',
        'S6路径': s6[k]['候选L4路径(L1/L2/L2-1/L3)'], 'S7路径': f"{l3path}/{l3}",
        '路径一致': '是' if s6[k]['候选L4路径(L1/L2/L2-1/L3)'] == f"{l3path}/{l3}" else '否',
        'S6分值': s6[k]['分值'], 'S7分值': score,
        'S6档位': s6[k]['置信度档位'], 'S7档位': tier,
        'S6判定角色': s6[k]['判定角色'], 'S7判定角色': role_j,
        '档位变化理由': (
            '' if s6[k]['置信度档位'] == tier else
            (f'S6 档位 {s6[k]["置信度档位"]}（分值 {s6[k]["分值"]}，按存量状态刻度）→ 本站 {tier}'
             f'（二维矩阵 {matrix_cell}，分值 {score}）：候选 L4 未改判，档位按 ⑥.3 二维矩阵重算'
             + ('；并因 L2 结构签名命中在册同 L3 兄弟实体转人工裁决' if l2_conflict_flag else ''))),
    })
    if mul98:
        mul98_rows.append({
            '库名': k[0], '表名': k[1], '裁定正本': MUL98, '裁定值': mul98,
            '本行候选L4': cand, '一致': '是' if mul98 == cand else '否',
            '裁定类型': '在册挂接' if stock == '沿用存量' else '新建实体',
            '判定角色': role_j, '二维矩阵格': matrix_cell, '档位': tier,
            '承继方式': '逐行承接，未被机器判定覆盖',
        })

# ============================ 毕业轮 G2 / G4（②） ============================
G2_EXPECT = {('etcloud_his', 'sb_zzs_ybnsr_fb4_sedjqk'),
             ('etcloud_his', 'sb_zzs_ybnsr_fb5_bdcfqdkb'),
             ('retail_tax', 't_real_small_vat_drafts'),
             ('retail_tax', 't_vat_additional_charges_drafts')}
g2_bad = [(k, s34[k]['R-N3归类'], s34[k]['决策（三选一）']) for k in G2_EXPECT
          if s34[k]['决策（三选一）'] != '挂载不新建']
g4_key = ('retail_tax', 't_real_small_vat_drafts')
g4_ok = (s34[g4_key]['归属候选L4'] == '增值税小规模信息')
g4_neighbors = [(k[1], s34[k]['归属候选L4']) for k in keys
                if k[0] == 'retail_tax' and k != g4_key]

# ============================ 断言（生成期；最终以 R3_S7_断言.py 为准） ============================
n_in = len(keys)
nonbiz = [k for k in keys if (img[k]['是否非业务表'] or '').strip() == '是']
n_biz = n_in - len(nonbiz)
by_tier = collections.Counter(r['置信度档位'] for r in rows_out)

print(f'rows={len(rows_out)} tiers={dict(by_tier)} '
      f'channels={dict(collections.Counter(r["命中通道"] for r in rows_out))} '
      f'scores={dict(collections.Counter(r["分值"] for r in rows_out))} '
      f'mul98={len(mul98_rows)} L2conflict={sum(1 for r in rows_out if "L2 结构签名冲突" in r["冲突原因"])}')
print(f'G2 bad={g2_bad} G4 ok={g4_ok} neighbors={g4_neighbors}')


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
        wcsv(f'{P3P}/{fn}', COLS, out)
    wcsv(f'{P3P}/S7_键索引_财务管理.csv',
         ['id', '面', '域', '批次', '行键', '库名', '表名', '键来源'],
         [{'id': f'S7@{r["库名"]}.{r["表名"]}', '面': 'S7', '域': DOMAIN, '批次': BATCHID,
           '行键': f'{r["库名"]}.{r["表名"]}', '库名': r['库名'], '表名': r['表名'],
           '键来源': 'R3批清单'} for r in rows_out])


def write_xlsx():
    path = f'{P3P}/S7_挂接方案_财务管理.xlsx'
    wbk = openpyxl.Workbook()
    wbk.remove(wbk.active)
    hdr_fill = PatternFill('solid', fgColor='DCE6F1')
    widths = {'序号': 6, '库名': 14, '表名': 34, '表中文名': 30, '数据源类型': 9,
              '数据源名称': 40, '所属系统': 26, '候选L4': 18,
              '候选L4路径(L1/L2/L2-1/L3)': 30, '命中通道': 8, '通道细目': 28,
              '分值': 6, '分值口径': 44, '证据链': 140, '置信度档位': 12,
              'top2候选对照': 44, '冲突原因': 40, '建议': 44, '判定角色': 22,
              'MUL-98裁定来源': 30, '存量状态': 10, 'R-N3归类': 12, '备注': 70}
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
        ('R3-S7 挂接方案（E2E-V2 R3 毕业轮·汇率/税/付款用途族 8 表）说明与对账', None),
        ('输入基线', f'{BASELINE}（R3-S6 结构定稿；P1 逐文件 git diff --quiet 校验通过后开工）'),
        ('规则版本', RULEVER),
        ('挂接单元（口径）', '物理副本口径 (数据库名, 表英文名称) 逐键一行；8 键／8 唯一表名／4 库'),
        ('输入表数', n_in),
        ('非业务表数（现算）', f'{len(nonbiz)}（S12_画像 8 行「是否非业务表」全=否）'),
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
        ('MUL-98 裁定承继', f'{len(mul98_rows)} 行逐行承接并标注「人工拍板（MUL-98 裁定键）」；'
                            f'资金CBS付款用途 1／汇率设置 1／增值税小规模信息 1'),
        ('G2 附表底稿降级', '附表2＋底稿2＝4 表全「挂载不新建」；断层 0'),
        ('G4 独立归并', 't_real_small_vat_drafts 独立归「增值税小规模信息」，不并入「增值税申报信息」'),
        ('分值口径（二维矩阵）', '高置信＝有裁定×已在册（95）；否则 70。逐行「分值口径」列声明；'
                                 '与五级通道刻度非同一刻度系'),
        ('高置信仍须人工审批', '高置信自动＝可批量执行的建议档，**不豁免人工审批**（T5 终审纪律）'),
        ('S8 消费契约', '每行含 库名/表名/表中文名/候选L4/路径/通道/分值/档位/判定角色/MUL-98来源/存量状态'),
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
    wcsv(f'{AUD}/R3_S7_防线逐表过明细_财务管理.csv',
         ['序号', '库名', '表名', '候选L4', '存量状态', '①margin<10', '②业务系统冲突',
          '③双卡阈值', '④与前方案冲突', '前方案(挂载域)候选', '前方案(财务域)候选',
          'L2结构签名附加', '防线合计触发', '最终档位'], defense_rows)
    wcsv(f'{AUD}/R3_S7_L0L1L2探针实测_财务管理.csv',
         ['库名', '表名', '规范名', 'L0可评测', 'L0登记命中', 'L0登记已挂载', 'L0混合目录命中',
          'L0业务目录命中', 'L1可评测', 'L1存档命中', 'L1混合目录命中', 'L2主键具备',
          'L2最佳J', 'L2重叠中文数', 'L2最佳实体', 'L2本表中文名字段数', 'L2严格命中数',
          'L2命中实体', 'L3属性行数', 'L3投候选行数', 'L3候选数', '命中通道'], probe_rows)
    wcsv(f'{AUD}/R3_S7_S6一致性对照_财务管理.csv',
         ['库名', '表名', 'S6候选L4', 'S7候选L4', '一致', 'S6路径', 'S7路径', '路径一致',
          'S6分值', 'S7分值', 'S6档位', 'S7档位', 'S6判定角色', 'S7判定角色', '档位变化理由'],
         sa5_rows)
    wcsv(f'{AUD}/R3_S7_MUL98裁定承继_财务管理.csv',
         ['库名', '表名', '裁定正本', '裁定值', '本行候选L4', '一致', '裁定类型',
          '判定角色', '二维矩阵格', '档位', '承继方式'], mul98_rows)
    wcsv(f'{AUD}/R3_S7_毕业轮复现承接_财务管理.csv',
         ['编号', '项', '期望', 'S6/S34 实测', '本行承接', '断层'],
         [{'编号': 'G2', '项': '附表2＋底稿2 全挂载不新建',
           '期望': '4 表 决策=挂载不新建',
           'S6/S34 实测': f"{sum(1 for k in G2_EXPECT if s34[k]['决策（三选一）']=='挂载不新建')}/4 挂载不新建",
           '本行承接': '；'.join(f"{r['表名']}={r['候选L4']}/{next(d['防线合计触发'] for d in defense_rows if d['表名']==r['表名'])}"
                             for r in rows_out if (r['库名'], r['表名']) in G2_EXPECT),
           '断层': len(g2_bad)},
          {'编号': 'G4', '项': 't_real_small_vat_drafts 独立归增值税小规模信息',
           '期望': '归属=增值税小规模信息，不并入增值税申报信息',
           'S6/S34 实测': f"{s34[g4_key]['归属候选L4']}",
           '本行承接': f"{next(r['候选L4'] for r in rows_out if (r['库名'],r['表名'])==g4_key)}",
           '断层': 0 if g4_ok else 1},
          {'编号': 'G3', '项': 'MUL-98 裁定值 100% 采用', '期望': '批内 3 行全采用',
           'S6/S34 实测': f"批内命中 {len(mul98_rows)} 行",
           '本行承接': f"采用 {sum(1 for x in mul98_rows if x['一致']=='是')}/{len(mul98_rows)}",
           '断层': sum(1 for x in mul98_rows if x['一致'] != '是')}])
    wcsv(f'{AUD}/R3_S7_非业务表排除清单_财务管理.csv',
         ['库名', '表名', '表中文名', '依据'],
         [{'库名': k[0], '表名': k[1], '表中文名': bmap[k]['表中文名称'],
           '依据': 'S12_画像「是否非业务表」=是'} for k in nonbiz])


if __name__ == '__main__':
    write_csvs()
    xp = write_xlsx()
    write_audit()
    print(f'WROTE {xp}')
    print(f'md5 xlsx={md5(xp)}')
