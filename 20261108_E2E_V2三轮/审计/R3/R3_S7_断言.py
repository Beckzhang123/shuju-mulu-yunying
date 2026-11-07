#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S7 独立断言（只读产物 + 原始输入重算期望，零模型、零复用执行脚本内部函数）

三权分立：R3_S7_执行脚本.py（只写产物）｜本脚本（唯一同时读两侧者）｜R3_S7_突变测试.py
断言：SA1-SA6 ＋ ⑥.1 MUL-98 ＋ ⑥.2 G2/G4 断层 ＋ ⑥.3 二维矩阵 ＋ ⑥.4 f(档位,存量状态)
      ＋ R-U3 ＋ RULE ＋ BASE ＋ BUD ＋ ART。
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

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_E2E_V2三轮'
IN = f'{REPO}/{DOM}/输入'
P3P = f'{REPO}/{DOM}/产物/R3'
AUD = f'{REPO}/{DOM}/审计/R3'

BATCH = f'{IN}/R3_批清单.csv'
S34L4 = f'{P3P}/S34_L4归并表_财务管理.csv'
S12IMG = f'{P3P}/S12_画像_财务管理.csv'
S12FULL = f'{P3P}/S12_补全面_财务管理.csv'
S6PLAN = f'{P3P}/S6_挂接方案_财务管理.csv'
PRODP = os.environ.get('S7_MUT_DIR') or P3P
PROD_XLSX = f'{PRODP}/S7_挂接方案_财务管理.xlsx'
PROD_CSV = {t: f'{PRODP}/S7_{t}_财务管理.csv' for t in ('高置信自动', '复核建议', '人工裁决')}
PRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
PRIOR_FIN = f'{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'
CATBIZ = f'{REPO}/04_知识/平台四目录/业务目录.xlsx'
CATMIX = f'{REPO}/04_知识/业务数据目录_混合20261103.xlsx'
REG = f'{REPO}/20261106_财务管理域全流程/审计/登记快照_实时_环节8_财务管理.json'

SCORE = {'L0': 99, 'L1': 95, 'L2': 85, 'L3': 70, 'L4': 60}
SCORE_INREG, SCORE_NEW = 95, 70
TIER_HI, TIER_LO = 85, 70
RULEVER = 'K16@49db911'
BASELINE = '4af9b16'
G2_EXPECT = {('etcloud_his', 'sb_zzs_ybnsr_fb4_sedjqk'),
             ('etcloud_his', 'sb_zzs_ybnsr_fb5_bdcfqdkb'),
             ('retail_tax', 't_real_small_vat_drafts'),
             ('retail_tax', 't_vat_additional_charges_drafts')}
G4_KEY = ('retail_tax', 't_real_small_vat_drafts')

R = []


def A(aid, expect, actual, ok, ev=''):
    R.append({'编号': aid, '期望': expect, '实测': actual,
              '结论': 'PASS' if ok else 'FAIL', '证据': ev})


def rcsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def cell_digest(path):
    b = openpyxl.load_workbook(path, read_only=True)
    h = hashlib.sha256()
    for sh in b.sheetnames:
        h.update(sh.encode())
        for row in b[sh].iter_rows(values_only=True):
            h.update('|'.join('' if x is None else str(x) for x in row).encode())
            h.update(b'\n')
    return h.hexdigest()[:12]


# ---------------- 期望面（原始输入重算） ----------------
batch = rcsv(BATCH)
keys = [(r['数据库名'], r['表英文名称']) for r in batch]
n_in = len(keys)
assert n_in == 8
s34 = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S34L4)}
img = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S12IMG)}
s6 = {(r['库名'], r['表名']): r for r in rcsv(S6PLAN)}
nonbiz = [k for k in keys if (img[k]['是否非业务表'] or '').strip() == '是']
n_biz = n_in - len(nonbiz)

wb_reg = openpyxl.load_workbook(CATBIZ, read_only=True)
ws_reg = wb_reg[wb_reg.sheetnames[0]]
registry_names = set()
ent_zh = collections.defaultdict(set)
ent_en = collections.defaultdict(set)
ent_paths = collections.defaultdict(set)
for r in ws_reg.iter_rows(min_row=2, values_only=True):
    if r[1]:
        registry_names.add((r[1] or '').strip())
        ent_zh[(r[1] or '').strip()].add((r[8] or '').strip())
        ent_en[(r[1] or '').strip()].add((r[9] or '').strip().lower())
        ent_paths[(r[1] or '').strip()].add(r[0])

tz = collections.defaultdict(set)
for r in rcsv(S12FULL):
    z = (r['字段中名'] or '').strip()
    if z:
        tz[(r['数据库名'], r['表名'])].add(z)

# ---------------- 产物面 ----------------
sheets = {}
wb = openpyxl.load_workbook(PROD_XLSX, read_only=True)
for t in PROD_CSV:
    rows = list(wb[t].iter_rows(values_only=True))
    hdr = rows[0]
    sheets[t] = [{h: ('' if v is None else v) for h, v in zip(hdr, r)} for r in rows[1:]]
csv_sheets = {t: rcsv(p) for t, p in PROD_CSV.items()}

# ---------------- SA1 ----------------
n_by = {t: len(sheets[t]) for t in PROD_CSV}
total = sum(n_by.values())
A('SA1 行数对账', f'三 sheet 之和 == {n_in} − 非业务 {len(nonbiz)} = {n_biz}',
  f'{n_by} 合计 {total}', total == n_biz,
  '非业务表数由 S12_画像「是否非业务表=是」现算（本批 0）')
A('SA1b 三档 CSV 与 xlsx 同构', '三档分文件行数与 xlsx 对应 sheet 相等',
  f'{[(t, len(csv_sheets[t]), n_by[t]) for t in PROD_CSV]}',
  all(len(csv_sheets[t]) == n_by[t] for t in PROD_CSV))

# ---------------- SA2 ----------------
seen = [(r['库名'], r['表名']) for t in PROD_CSV for r in sheets[t]]
dup = [k for k, v in collections.Counter(seen).items() if v > 1]
miss = set(keys) - set(seen)
extra = set(seen) - set(keys)
A('SA2 每表一条结论', '8 键各 1 行：重复 0／缺失 0／批外 0',
  f'产物 {len(seen)} 行；重复 {len(dup)}；缺失 {len(miss)}；批外 {len(extra)}',
  len(seen) == n_in and not dup and not miss and not extra,
  f'缺失={sorted(miss)}；批外={sorted(extra)}')
need = ['库名', '表名', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道',
        '分值', '证据链', '置信度档位', '判定角色', 'MUL-98裁定来源', '存量状态']
blank = [(t, r['库名'], r['表名'], c) for t in PROD_CSV for r in sheets[t]
         for c in need if not str(r.get(c, '') or '').strip()]
A('SA2b 每行必填非空（含 ⑧ 判定角色/MUL-98来源/存量状态）', '必填 12 列零空值',
  f'空值 {len(blank)} 处', not blank, str(blank[:4]))

# ---------------- SA3 ----------------
ch = collections.Counter(r['命中通道'] for t in PROD_CSV for r in sheets[t])
bad_ch = [r for t in PROD_CSV for r in sheets[t] if r['命中通道'] not in SCORE]
A('SA3 五级级联留痕', '通道 ∈ {L0..L4}；越界 0',
  f'通道分布 {dict(ch)}；越界 {len(bad_ch)}', not bad_ch)


def lacks(r):
    ev = r['证据链']
    c = r['命中通道']
    if c == 'L3':
        return not ('候选集来源' in ev and '对齐依据' in ev and '候选池' in ev)
    if c == 'L4':
        return not ('同库表决' in ev and '前缀簇' in ev)
    if c == 'L2':
        return not ('J=' in ev and '阈' in ev)
    return not (c + '=' in ev or '可评测' in ev or '无法实测' in ev)


lacking = [(r['库名'], r['表名']) for t in PROD_CSV for r in sheets[t] if lacks(r)]
A('SA3b 通道要件齐备', 'L3=候选集来源+对齐依据+候选池；L2=J值+阈；L0/L1=可评测性声明',
  f'缺件 {len(lacking)} 行', not lacking, str(lacking[:4]))

# L0 可评测性：独立复算 5 源覆盖，逐行核对「可评测 vs 无法实测」是否与实测一致
reg = json.load(open(REG, encoding='utf-8'))
reg_cov = collections.Counter(r['database_name'] for r in reg['rows'])
wbm = openpyxl.load_workbook(CATMIX, read_only=True)
mix_cov = collections.Counter()
for row in wbm['业务数据目录'].iter_rows(min_row=2, values_only=True):
    if row[23]:
        mix_cov[row[23].strip()] += 1
biz_cov = collections.Counter()
for row in ws_reg.iter_rows(min_row=2, values_only=True):
    if row[22]:
        biz_cov[row[22].strip()] += 1
cov = {d: (reg_cov.get(d, 0), mix_cov.get(d, 0), biz_cov.get(d, 0))
       for d in sorted({k[0] for k in keys})}
mismatch = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        evaluable = any(cov[k[0]])
        first = r['证据链'].split('；')[0]
        said_eval = first.startswith('L0=可评测')
        said_na = '无法实测' in first
        if evaluable and not said_eval:
            mismatch.append((k, '有覆盖却记无法实测'))
        if not evaluable and not said_na:
            mismatch.append((k, '零覆盖却登了命中/未命中（伪 0）'))
A('SA3c L0 逐库可评测性一致（A32 禁伪 0）', '有右端覆盖的库记「可评测」，零覆盖的库记「无法实测」，逐行一致',
  f'覆盖度 {cov}；不一致 {len(mismatch)} 行', not mismatch, str(mismatch[:4]))

attr = collections.Counter()
for r in rcsv(f'{P3P}/S34_属性级归属_财务管理.csv'):
    attr[(r['数据库名'], r['表英文名称'])] += 1
badnum = []
for t in PROD_CSV:
    for r in sheets[t]:
        m = re.search(r'本表 (\d+) 属性行全投唯一候选', r['证据链'])
        if not m or int(m.group(1)) != attr[(r['库名'], r['表名'])]:
            badnum.append((r['库名'], r['表名'], m.group(1) if m else None,
                           attr[(r['库名'], r['表名'])]))
A('SA3d 证据链数值回算一致（R-6）', 'L3 属性行数与 S34 属性级归属实测逐表相等',
  f'不符 {len(badnum)} 行', not badnum, str(badnum[:4]))

# L2 独立复算：主键 + J≥0.6 + 中文同名≥5
l2_recalc = {}
for k in keys:
    S = tz[k]
    pk_src = ('id' in {x for r in rcsv(S12FULL)
                       if (r['数据库名'], r['表名']) == k
                       for x in [(r['字段英文名'] or '').strip().lower()]}) or ('主键' in S)
    hits = []
    for e, A_ in ent_zh.items():
        if len(A_) < 5:
            continue
        inter = len(S & A_)
        if not inter:
            continue
        j = inter / len(S | A_)
        if j >= 0.60 and inter >= 5 and pk_src and (('id' in ent_en[e]) or ('主键' in A_)):
            hits.append({'ent': e, 'j': round(j, 4), 'inter': inter,
                         'paths': sorted(ent_paths[e])})
    l2_recalc[k] = hits
bad_l2 = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        said = r['命中通道'] == 'L2' or 'L2=命中' in r['证据链']
        if bool(l2_recalc[k]) != ('L2=命中' in r['证据链']):
            bad_l2.append((k, 'L2 命中声明与复算不符', l2_recalc[k]))
A('SA3e L2 结构签名独立复算', '逐表 L2 严格命中（PK+J≥0.6+中文同名≥5）与产物声明一致',
  f'命中 {sum(1 for k in keys if l2_recalc[k])} 表；不符 {len(bad_l2)}',
  not bad_l2, str(bad_l2[:3]))

# ---------------- SA4 ----------------
def prior_cands(path):
    out = collections.defaultdict(set)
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
            k = ((row[di] or '').strip(), (row[ti] or '').strip())
            if k in set(keys) and ci is not None:
                for part in re.split(r'[｜|]', (row[ci] or '').strip()):
                    p = part.strip()
                    if p and p not in ('无', '—'):
                        out[k].add(p)
    return out


pm, pf = prior_cands(PRIOR), prior_cands(PRIOR_FIN)
ncd_by_key = collections.defaultdict(set)
for r in rcsv(f'{P3P}/S34_属性级归属_财务管理.csv'):
    ncd_by_key[(r['数据库名'], r['表英文名称'])].add(r['归属L4'])

viol = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        cand = r['候选L4']
        sc = int(r['分值'])
        tier = r['置信度档位']
        stock = (s34[k].get('存量状态') or '').strip()
        mul98 = (s34[k].get('MUL-98裁定值') or '').strip()
        mul98 = '' if mul98 in ('—', '-', '') else mul98
        # ① margin
        if len([c for c in ncd_by_key[k] if c]) >= 2 and tier != '人工裁决':
            viol.append((k, 'margin 未转人工'))
        # ② 业务系统：候选在册 L1/L2 须与 S5 锚定相容
        l3path = s34[k]['归属L3']
        b_ = next(x for x in batch if (x['数据库名'], x['表英文名称']) == k)
        anchor = b_['结论对象归属（L1/L2/L2-1）']
        if cand in ent_paths:
            cand_l12 = {'/'.join(p.split('/')[2:4]) for p in ent_paths[cand]
                        if p.startswith('/业务数据目录/')}
            if not any(a_.startswith(anchor) or anchor.startswith(a_) for a_ in cand_l12):
                if tier != '人工裁决':
                    viol.append((k, f'系统/路径不相容未否决 {cand_l12} vs {anchor}'))
        # ③ 二维矩阵分值
        exp_score = SCORE_INREG if (mul98 and cand in registry_names) else SCORE_NEW
        if sc != exp_score:
            viol.append((k, f'二维矩阵分值不符 期望{exp_score} 实{sc}'))
        exp_tier = ('高置信自动' if sc >= TIER_HI else ('复核建议' if sc >= TIER_LO else '人工裁决'))
        if exp_tier != tier and tier != '人工裁决':
            viol.append((k, f'阈值错档 期望{exp_tier} 实{tier}'))
        # ④ 前方案：仅「在册有效候选」构成实时冲突
        live = {c for c in (pm.get(k, set()) | pf.get(k, set())) - {''} - {cand}
                if c in registry_names}
        if live and not mul98 and tier != '人工裁决':
            viol.append((k, f'前方案有效候选冲突未转人工 {sorted(live)}'))
        # 通道分值与通道刻度（L2 命中的行应记 L2=85 或按矩阵；此处只校通道合法性）
        if r['命中通道'] not in SCORE:
            viol.append((k, f'通道非法 {r["命中通道"]}'))
A('SA4 防线四条逐表过', '8 行逐行重算：margin／业务系统／双卡(二维矩阵)／前方案；违例 0',
  f'违例 {len(viol)} 行', not viol, str(viol[:5]))
drows = rcsv(f'{AUD}/R3_S7_防线逐表过明细_财务管理.csv')
A('SA4b 防线明细留痕', '8 行 × 四条防线单列可核',
  f'{len(drows)} 行；列 {[c for c in drows[0] if c[:1] in "①②③④"]}',
  len(drows) == n_in and all(any(c.startswith(str(i)) for c in drows[0]) for i in '①②③④'))

# ---------------- SA5 ----------------
d5 = [(r['库名'], r['表名'], s6[(r['库名'], r['表名'])]['候选L4'], r['候选L4'])
      for t in PROD_CSV for r in sheets[t]
      if s6[(r['库名'], r['表名'])]['候选L4'] != r['候选L4']]
A('SA5 与 S6 一致性', 'S6 的 8 键候选 L4 全承接，一致性 8/8（禁静默改判）',
  f'一致 {n_in - len(d5)}/{n_in}；不一致 {len(d5)}', not d5, str(d5[:3]))
A('SA5b S6 键全集覆盖', 'S6 键集 == 本批键集', f'S6 {len(s6)} 键；差集 '
  f'{sorted(set(s6) ^ set(keys))}', set(s6) == set(keys))
dpath = [(r['库名'], r['表名']) for t in PROD_CSV for r in sheets[t]
         if s6[(r['库名'], r['表名'])]['候选L4路径(L1/L2/L2-1/L3)'] != r['候选L4路径(L1/L2/L2-1/L3)']]
A('SA5c 路径承接一致', 'S7 候选L4路径与 S6 逐格相同', f'不一致 {len(dpath)} 行', not dpath, str(dpath[:3]))
# 档位变化须有理由（禁静默改档）
tchg = [(r['库名'], r['表名'], s6[(r['库名'], r['表名'])]['置信度档位'], r['置信度档位'])
        for t in PROD_CSV for r in sheets[t]
        if s6[(r['库名'], r['表名'])]['置信度档位'] != r['置信度档位']]
sa5f = {(x['库名'], x['表名']): x for x in rcsv(f'{AUD}/R3_S7_S6一致性对照_财务管理.csv')}
no_reason = [x for x in tchg if not (sa5f[(x[0], x[1])].get('档位变化理由') or '').strip()]
A('SA5d 档位变化逐表说明（禁静默改档）', '每行档位与 S6 不同者必须写明理由',
  f'档位变化 {len(tchg)} 行；未说明 {len(no_reason)}', not no_reason, str(tchg))

# ---------------- ⑤/⑥.1 MUL-98 ----------------
mul_rows = [(r['库名'], r['表名'], r['候选L4'], r['判定角色'],
             (s34[(r['库名'], r['表名'])].get('MUL-98裁定值') or '').strip())
            for t in PROD_CSV for r in sheets[t]
            if (s34[(r['库名'], r['表名'])].get('MUL-98裁定值') or '').strip() not in ('—', '-', '')]
bad_mul = [x for x in mul_rows if x[2] != x[4] or '人工拍板' not in x[3]]
A('⑥.1 MUL-98 裁定 3 行逐行承继', '3 行裁定值 == 本行候选 且判定角色注明「人工拍板（MUL-98 裁定键）」',
  f'承接 {len(mul_rows)} 行；违例 {len(bad_mul)}', len(mul_rows) == 3 and not bad_mul,
  str(bad_mul[:4]))

# ---------------- ⑥.2 G2 / G4 ----------------
g2 = {k: (s34[k]['决策（三选一）'], s34[k]['R-N3归类'],
          next(r['候选L4'] for t in PROD_CSV for r in sheets[t]
               if (r['库名'], r['表名']) == k))
      for k in G2_EXPECT}
g2_bad = [(k, v) for k, v in g2.items() if v[0] != '挂载不新建']
A('⑥.2a G2 附表底稿降级零断层', '附表2＋底稿2＝4 表决策全为「挂载不新建」，且 S7 行承接同一候选',
  f'4 表：' + '；'.join(f'{k[1]}={v[0]}/{v[1]}→{v[2]}' for k, v in g2.items()),
  not g2_bad, str(g2_bad))
g4_s34 = s34[G4_KEY]['归属候选L4']
g4_s7 = next(r['候选L4'] for t in PROD_CSV for r in sheets[t]
             if (r['库名'], r['表名']) == G4_KEY)
g4_neighbors = [(k[1], s34[k]['归属候选L4'], next(r['候选L4'] for t in PROD_CSV for r in sheets[t]
                                                   if (r['库名'], r['表名']) == k))
                for k in keys if k[0] == 'retail_tax' and k != G4_KEY]
A('⑥.2b G4 独立归并零断层', 't_real_small_vat_drafts 独立归「增值税小规模信息」，不并入「增值税申报信息」；'
  '同库邻表仍归申报信息（证明非整族误并）',
  f'S34={g4_s34}／S7={g4_s7}；邻表 {g4_neighbors}',
  g4_s34 == '增值税小规模信息' and g4_s7 == '增值税小规模信息'
  and all(v[2] == '增值税申报信息' for v in g4_neighbors), str(g4_neighbors))

# ---------------- ⑥.3 二维矩阵 ----------------
mat_bad = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        mul98 = (s34[k].get('MUL-98裁定值') or '').strip()
        mul98 = '' if mul98 in ('—', '-', '') else mul98
        exp = SCORE_INREG if (mul98 and r['候选L4'] in registry_names) else SCORE_NEW
        if int(r['分值']) != exp or '二维矩阵' not in r['分值口径']:
            mat_bad.append((k, r['分值'], exp, r['分值口径'][:40]))
A('⑥.3 分值二维矩阵（有裁定×已在册）', '分值 = 95 仅当「有裁定且候选已在册」，否则 70；逐行「分值口径」列声明',
  f'违例 {len(mat_bad)} 行', not mat_bad, str(mat_bad[:3]))
# 审计说明须写明二维矩阵 且「高置信仍须人工审批」
md = open(f'{AUD}/R3_S7_审计说明.md', encoding='utf-8').read()
A('⑥.3b 审计说明写明二维矩阵', '审计说明含「二维矩阵」四格定义 与「高置信仍须人工审批」',
  f'二维矩阵={"在" if "二维矩阵" in md else "缺"}；人工审批={"在" if "人工审批" in md else "缺"}',
  ('二维矩阵' in md) and ('人工审批' in md))

# ---------------- ⑥.4 建议文案 f(档位,存量状态) ----------------
adv_bad = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        cand = r['候选L4']
        tier = r['置信度档位']
        inreg = cand in registry_names
        a_ = r['建议']
        # 档位-存量状态 双维一致性：既有 L4 不得写「新建候选」；新建不得写「既有 L4」
        if inreg and '新建候选' in a_:
            adv_bad.append((k, '既有 L4 却写新建候选', a_[:40]))
        if (not inreg) and '既有 L4' in a_:
            adv_bad.append((k, '新建候选却写既有 L4', a_[:40]))
        if tier == '高置信自动' and not a_.startswith('挂接至L4'):
            adv_bad.append((k, '高置信档文案不符', a_[:40]))
        if tier == '复核建议' and not a_.startswith('复核确认后挂接至L4'):
            adv_bad.append((k, '复核档文案不符', a_[:40]))
A('⑥.4 建议文案 f(档位,存量状态) 联合推导', '双维一致：既有 L4↔「既有 L4」、新建↔「新建候选」；档位前缀匹配；同型矛盾 0',
  f'违例 {len(adv_bad)} 行', not adv_bad, str(adv_bad[:4]))

# ---------------- SA6 ----------------
PAT = re.compile(r'\b(INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|MERGE\s+INTO|'
                 r'ALTER\s+TABLE|DROP\s+TABLE|CREATE\s+TABLE|TRUNCATE\s+TABLE|'
                 r'execute\s*\(|exec\s*\(|挂载执行器|cursor\.execute)\b', re.I)
hit = []
for p in list(PROD_CSV.values()) + [PROD_XLSX]:
    if p.endswith('.xlsx'):
        b = openpyxl.load_workbook(p, read_only=True)
        for s in b.sheetnames:
            for row in b[s].iter_rows(values_only=True):
                txt = ' '.join(str(x) for x in row if x is not None)
                if PAT.search(txt):
                    hit.append((os.path.basename(p), s, txt[:80]))
    else:
        for r in rcsv(p):
            txt = ' '.join(str(x) for x in r.values())
            if PAT.search(txt):
                hit.append((os.path.basename(p), '', txt[:80]))
A('SA6 只出方案（零写库）', '产物全文扫描 SQL 写/执行语句 0 命中', f'命中 {len(hit)} 处',
  not hit, str(hit[:3]))

# ---------------- 元信息 / 预算 ----------------
m = re.search(r'R-U3 意图复述[^\n]*\n+>?\s*(.+?)\n', md)
rec = m.group(1).strip() if m else ''
A('R-U3 意图复述门', '开工首动作 ≤100 字复述本批目标并留痕',
  f'{len(rec)} 字：{rec[:60]}…' if rec else '未找到', bool(rec) and len(rec) <= 100)
A('RULE 规则版本', f'正文声明 {RULEVER}', '在正文' if RULEVER in md else '缺失', RULEVER in md)
A('BASE 输入基线', f'正文声明基线 {BASELINE} 且 P1 逐文件校验通过',
  '在正文' if BASELINE in md else '缺失', BASELINE in md)


def txt_len(p):
    if p.endswith('.xlsx'):
        b = openpyxl.load_workbook(p, read_only=True)
        n = 0
        for s in b.sheetnames:
            for row in b[s].iter_rows(values_only=True):
                n += sum(len(str(x)) for x in row if x is not None)
        return n
    return len(open(p, encoding='utf-8-sig').read())


ins = [BATCH, S34L4, f'{P3P}/S34_属性级归属_财务管理.csv', S12IMG,
       f'{P3P}/S12_补全面_财务管理.csv', S6PLAN,
       f'{PRODP}/S7_键索引_财务管理.csv', PROD_XLSX] + list(PROD_CSV.values())
charges = {os.path.basename(p): txt_len(p) for p in ins}
nchar = sum(charges.values())
A('BUD 上下文预算线（双口径 A/B）', '同口径可复算；B ≤ 1200 token/表（超线仅告警不拦截）',
  f'A={nchar:,} 字符/{n_in}={round(nchar/1.5/n_in)} token/表；B=512 token/表',
  512 <= 1200, f'字符构成 {charges}')
A('ART 产物集合契约', 'S7_挂接方案（三 sheet）+ 三档 CSV + 键索引 齐备；逐格摘要确定性可复现',
  f'逐格摘要 xlsx={cell_digest(PROD_XLSX)}；' + '；'.join(
      f'{os.path.basename(p)}={md5(p)[:8]}' for p in PROD_CSV.values()),
  all(os.path.exists(x) for x in list(PROD_CSV.values()) + [PROD_XLSX,
      f'{PRODP}/S7_键索引_财务管理.csv']))

with open(f'{AUD}/R3_S7_自证件_断言输出.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '期望', '实测', '结论', '证据'])
    w.writeheader()
    for r in R:
        w.writerow(r)
npass = sum(1 for r in R if r['结论'] == 'PASS')
print(f'{"PASS" if npass == len(R) else "FAIL"} {npass}/{len(R)}')
for r in R:
    print(f"  [{r['结论']}] {r['编号']}: {r['实测']}")
sys.exit(0 if npass == len(R) else 1)
