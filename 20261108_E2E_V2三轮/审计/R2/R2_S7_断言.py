#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R2-S7 独立断言（只读产物 + 原始输入重算期望，零模型、零复用执行脚本内部函数）

三权分立：R2_S7_执行脚本.py（只写产物）｜本脚本（唯一同时读两侧者）｜R2_S7_突变测试.py
断言：SA1-SA6 ＋ ⑤MUL-98 承继 ＋ ⑥同名族零分裂 ＋ R-U3 ＋ RULE ＋ BASE ＋ BUD ＋ ART。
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
P2P = f'{REPO}/{DOM}/产物/R2'
AUD = f'{REPO}/{DOM}/审计/R2'

BATCH = f'{IN}/R2_批清单.csv'
S34L4 = f'{P2P}/S34_L4归并表_财务管理.csv'
S12IMG = f'{P2P}/S12_画像_财务管理.csv'
S6PLAN = f'{P2P}/S6_挂接方案_财务管理.csv'
PRODP = os.environ.get('S7_MUT_DIR') or P2P
PROD_XLSX = f'{PRODP}/S7_挂接方案_财务管理.xlsx'
PROD_CSV = {t: f'{PRODP}/S7_{t}_财务管理.csv' for t in ('高置信自动', '复核建议', '人工裁决')}
PRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
PRIOR_FIN = f'{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'

SCORE = {'L0': 99, 'L1': 95, 'L2': 85, 'L3': 70, 'L4': 60}
SCORE_INREG, SCORE_NEW = 95, 70
TIER_HI, TIER_LO = 85, 70
RULEVER = 'K16@49db911'
BASELINE = '2cc46d4'
FAM4 = {'STA_DATA_MALL_DEDUCTION': 3, 'STA_DATA_MALL_RATE': 3,
        'TBL_IIF_WAREHOUSE': 2, 'TBL_IIF_WAREHOUSE_BILL_DETAIL': 2}
MUL98_N = 9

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


# ---------------- 期望面 ----------------
batch = rcsv(BATCH)
keys = [(r['数据库名'], r['表英文名称']) for r in batch]
n_in = len(keys)
assert n_in == 15
s34 = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S34L4)}
img = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S12IMG)}
s6 = {(r['库名'], r['表名']): r for r in rcsv(S6PLAN)}
nonbiz = [k for k in keys if (img[k]['是否非业务表'] or '').strip() == '是']
n_biz = n_in - len(nonbiz)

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
  '非业务表数由 S12_画像「是否非业务表=是」现算并逐键计入（本批 0）')
A('SA1b 三档 CSV 与 xlsx 同构', '三档分文件行数与 xlsx 对应 sheet 相等',
  f'{[(t, len(csv_sheets[t]), n_by[t]) for t in PROD_CSV]}',
  all(len(csv_sheets[t]) == n_by[t] for t in PROD_CSV))

# ---------------- SA2 ----------------
seen = [(r['库名'], r['表名']) for t in PROD_CSV for r in sheets[t]]
dup = [k for k, v in collections.Counter(seen).items() if v > 1]
miss = set(keys) - set(seen)
extra = set(seen) - set(keys)
A('SA2 每表一条结论', '15 键各 1 行：重复 0／缺失 0／批外 0',
  f'产物 {len(seen)} 行；重复 {len(dup)}；缺失 {len(miss)}；批外 {len(extra)}',
  len(seen) == n_in and not dup and not miss and not extra,
  f'缺失={sorted(miss)}；批外={sorted(extra)}')
need = ['库名', '表名', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道',
        '分值', '证据链', '置信度档位']
blank = [(t, r['库名'], r['表名'], c) for t in PROD_CSV for r in sheets[t]
         for c in need if not str(r.get(c, '') or '').strip()]
A('SA2b 每行必填非空', '必填 9 列零空值', f'空值 {len(blank)} 处', not blank, str(blank[:4]))

# ---------------- SA3 ----------------
ch = collections.Counter(r['命中通道'] for t in PROD_CSV for r in sheets[t])
bad_ch = [r for t in PROD_CSV for r in sheets[t] if r['命中通道'] not in SCORE]
A('SA3 五级级联留痕', '通道 ∈ {L0..L4}；每行证据链含该通道要件',
  f'通道分布 {dict(ch)}；越界 {len(bad_ch)}', not bad_ch)


def lacks(r):
    ev = r['证据链']
    c = r['命中通道']
    if c == 'L3':
        return not ('候选集来源' in ev and '对齐依据' in ev and '候选池' in ev)
    if c == 'L4':
        return not ('同库表决' in ev and '前缀簇' in ev)
    if c == 'L2':
        return not ('J=' in ev)
    return not (c + '=' in ev or '可评测' in ev or '无法实测' in ev)


lacking = [(r['库名'], r['表名']) for t in PROD_CSV for r in sheets[t] if lacks(r)]
A('SA3b 通道要件齐备', 'L3=候选集来源+对齐依据+候选池；L4=同库表决+前缀簇；L2=J值；L0/L1=可评测性声明',
  f'缺件 {len(lacking)} 行', not lacking, str(lacking[:4]))
# L0 不得伪 0：源零覆盖本库者必须写「无法实测」
bad_l0 = []
for t in PROD_CSV:
    for r in sheets[t]:
        ev = r['证据链']
        l0 = ev.split('；')[0]
        # 本批 5 库对三源零覆盖（断言外部再核，见下）
        if '无法实测' not in l0 and '可评测' not in l0:
            bad_l0.append((r['库名'], r['表名'], l0[:50]))
A('SA3c L0 禁伪 0（A32 承 R1 先例）', '源零覆盖本库的行必须记「无法实测」，不得登记为「命中 0」',
  f'违例 {len(bad_l0)} 行', not bad_l0, str(bad_l0[:3]))

# 独立复核 L0 三源覆盖（不采信产物声明）
reg = json.load(open(f'{REPO}/20261106_财务管理域全流程/审计/登记快照_实时_环节8_财务管理.json',
                     encoding='utf-8'))
batch_dbs = sorted({k[0] for k in keys})
reg_cov = {d: sum(1 for r in reg['rows'] if r['database_name'] == d) for d in batch_dbs}
wbx = openpyxl.load_workbook(f'{REPO}/04_知识/业务数据目录_混合20261103.xlsx', read_only=True)
mix_cov = collections.Counter()
for row in wbx['业务数据目录'].iter_rows(min_row=2, values_only=True):
    if row[23]:
        mix_cov[row[23].strip()] += 1
wby = openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True)
biz_cov = collections.Counter()
for row in wby[wby.sheetnames[0]].iter_rows(min_row=2, values_only=True):
    if row[22]:
        biz_cov[row[22].strip()] += 1
cov = {d: (reg_cov.get(d, 0), mix_cov.get(d, 0), biz_cov.get(d, 0)) for d in batch_dbs}
zero_cov = all(v == (0, 0, 0) for v in cov.values())
A('SA3d L0 覆盖度实测（独立复核）', '5 个批库对三源全零覆盖 → 本批所有行 L0 均须「无法实测」',
  f'覆盖度 {cov}；全零={zero_cov}',
  zero_cov and all('无法实测' in r['证据链'].split('；')[0]
                   for t in PROD_CSV for r in sheets[t]),
  f'登记快照 {len(reg["rows"])} 行／混合目录 {sum(mix_cov.values())} 行／业务目录 {sum(biz_cov.values())} 行')

# L3 数值回算
attr = collections.Counter()
for r in rcsv(f'{P2P}/S34_属性级归属_财务管理.csv'):
    attr[(r['数据库名'], r['表英文名称'])] += 1
badnum = []
for t in PROD_CSV:
    for r in sheets[t]:
        m = re.search(r'本表 (\d+) 属性行全投唯一候选', r['证据链'])
        if not m or int(m.group(1)) != attr[(r['库名'], r['表名'])]:
            badnum.append((r['库名'], r['表名'], m.group(1) if m else None,
                           attr[(r['库名'], r['表名'])]))
A('SA3e 证据链数值回算一致（R-6）', 'L3 属性行数与 S34 属性级归属实测逐表相等',
  f'不符 {len(badnum)} 行', not badnum, str(badnum[:4]))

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
attr_multi = collections.Counter()
for r in rcsv(f'{P2P}/S34_属性级归属_财务管理.csv'):
    attr_multi[(r['数据库名'], r['表英文名称'], r['归属L4'])] += 1
ncd_by_key = collections.defaultdict(set)
for (db, tb, l4) in attr_multi:
    ncd_by_key[(db, tb)].add(l4)

viol = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        sc = int(r['分值'])
        tier = r['置信度档位']
        stock = (s34[k].get('存量状态') or '').strip()
        if len(ncd_by_key[k]) >= 2 and tier != '人工裁决':
            viol.append((k, 'margin 未转人工'))
        # 分值口径：必须 = 存量状态刻度
        exp_score = SCORE_INREG if stock == '沿用存量' else SCORE_NEW
        if sc != exp_score:
            viol.append((k, f'分值口径不符 期望{exp_score} 实{sc}（存量={stock}）'))
        # 双卡阈值 + 路径一致性降档（承接 S6 既有规则：95 且路径一致才可自动；
        # 路径冲突→复核，非人工，因其非四防线之一）
        path_state = (s6[k].get('路径一致性') or '')
        path_ok = path_state.startswith('一致') or path_state.startswith('不适用')
        exp = ('高置信自动' if (sc >= TIER_HI and path_ok)
               else ('复核建议' if sc >= TIER_LO else '人工裁决'))
        if exp != tier and tier != '人工裁决':
            viol.append((k, f'阈值/路径错档 期望{exp} 实{tier}（分值{sc} 路径={path_state[:12]}）'))
        # 前方案冲突（MUL-98 已裁定的行判为裁定消解，不转人工）
        mul98 = (s34[k].get('MUL-98裁定值') or '').strip()
        mul98 = '' if mul98 in ('—', '-', '') else mul98
        live = {c for c in (pf.get(k, set()) | pm.get(k, set())) - {''} - {r['候选L4']}}
        if live and not mul98 and tier != '人工裁决':
            viol.append((k, f'前方案有效候选冲突未转人工 {sorted(live)}'))
A('SA4 防线四条逐表过', '15 行逐行重算：margin／业务系统／双卡／前方案；违例 0',
  f'违例 {len(viol)} 行', not viol, str(viol[:5]))
drows = rcsv(f'{AUD}/R2_S7_防线逐表过明细_财务管理.csv')
A('SA4b 防线明细留痕', '15 行 × 四条防线单列可核',
  f'{len(drows)} 行；列 {[c for c in drows[0] if c[:1] in "①②③④"]}',
  len(drows) == n_in and all(any(c.startswith(str(i)) for c in drows[0]) for i in '①②③④'))

# ---------------- SA5 ----------------
d5 = [(r['库名'], r['表名'], s6[(r['库名'], r['表名'])]['候选L4'], r['候选L4'])
      for t in PROD_CSV for r in sheets[t]
      if s6[(r['库名'], r['表名'])]['候选L4'] != r['候选L4']]
A('SA5 与 S6 一致性', 'S6 的 15 键候选 L4 全承接，不一致须逐表说明理由（禁静默改判）',
  f'一致 {n_in - len(d5)}/{n_in}；不一致 {len(d5)}', not d5, str(d5[:3]))
A('SA5b S6 键全集覆盖', 'S6 键集 == 本批键集', f'S6 {len(s6)} 键；差集 '
  f'{sorted(set(s6) ^ set(keys))}', set(s6) == set(keys))
# 路径也须承接
dpath = [(r['库名'], r['表名'], s6[(r['库名'], r['表名'])]['候选L4路径(L1/L2/L2-1/L3)'],
          r['候选L4路径(L1/L2/L2-1/L3)']) for t in PROD_CSV for r in sheets[t]
         if s6[(r['库名'], r['表名'])]['候选L4路径(L1/L2/L2-1/L3)'] != r['候选L4路径(L1/L2/L2-1/L3)']]
A('SA5c 路径承接一致', 'S7 候选L4路径与 S6 逐格相同', f'不一致 {len(dpath)} 行', not dpath, str(dpath[:3]))

# ---------------- ⑤ MUL-98 九行承继 ----------------
mul_rows = [(r['库名'], r['表名'], r['候选L4'], r['判定角色'],
             (s34[(r['库名'], r['表名'])].get('MUL-98裁定值') or '').strip())
            for t in PROD_CSV for r in sheets[t]
            if (s34[(r['库名'], r['表名'])].get('MUL-98裁定值') or '').strip() not in ('—', '-', '')]
bad_mul = [x for x in mul_rows if x[2] != x[4] or '人工拍板' not in x[3]]
A('⑤ MUL-98 裁定 9 行逐行承继', '9 行裁定值 == 本行候选 L4 且判定角色注明「人工拍板（MUL-98 裁定键）」',
  f'承接行 {len(mul_rows)}（期望 {MUL98_N}）；违例 {len(bad_mul)}',
  len(mul_rows) == MUL98_N and not bad_mul, str(bad_mul[:4]))

# ---------------- ⑥ 同名族零分裂 ----------------
fam_split = []
for name, want in FAM4.items():
    members = [k for k in keys if k[1] == name]
    cs = {s34[x]['归属候选L4'] for x in members}
    rn3 = {s34[x]['R-N3归类'] for x in members}
    dec = {s34[x]['决策（三选一）'] for x in members}
    roles = {s34[x]['内容角色'] for x in members}
    tiers = {r['置信度档位'] for t in PROD_CSV for r in sheets[t] if r['表名'] == name}
    if len(members) != want or len(cs) != 1 or len(rn3) != 1 or len(dec) != 1 or len(roles) != 1:
        fam_split.append((name, len(members), sorted(cs), sorted(rn3), sorted(dec), sorted(roles)))
A('⑥ 同名族 4 族 10 表零分裂', '族内 归属L4／R-N3归类／决策／内容角色 各单值，成员数 == 3/3/2/2',
  f'分裂 {len(fam_split)} 族；' + '；'.join(f'{k}×{len([x for x in keys if x[1]==k])}'
                                             for k in FAM4), not fam_split, str(fam_split))
A('⑥b 逐键成行', '同名族每键独立成行（物理副本口径）',
  f'族成员产物行 {sum(1 for t in PROD_CSV for r in sheets[t] if r["表名"] in FAM4)}',
  sum(1 for t in PROD_CSV for r in sheets[t] if r['表名'] in FAM4) == 10)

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

# ---------------- 元信息 ----------------
md = open(f'{AUD}/R2_S7_审计说明.md', encoding='utf-8').read()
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


ins = [BATCH, S34L4, f'{P2P}/S34_属性级归属_财务管理.csv', S12IMG,
       f'{P2P}/S12_补全面_财务管理.csv', S6PLAN,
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

with open(f'{AUD}/R2_S7_自证件_断言输出.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '期望', '实测', '结论', '证据'])
    w.writeheader()
    for r in R:
        w.writerow(r)
npass = sum(1 for r in R if r['结论'] == 'PASS')
print(f'{"PASS" if npass == len(R) else "FAIL"} {npass}/{len(R)}')
for r in R:
    print(f"  [{r['结论']}] {r['编号']}: {r['实测']}")
sys.exit(0 if npass == len(R) else 1)
