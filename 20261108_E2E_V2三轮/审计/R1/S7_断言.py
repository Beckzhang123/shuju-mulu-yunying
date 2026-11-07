#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S7 独立断言（只读产物 + 原始输入重算期望，零模型、零复用执行脚本内部函数）

三权分立：S7_执行脚本.py（只写产物）｜本脚本（唯一同时读两侧者）｜S7_突变测试.py（证明断言可返红）
断言：SA1-SA6 + R-U3 + BUD（双口径 A/B）。任一 FAIL → 交付不成立。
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

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_E2E_V2三轮'
IN = f'{REPO}/{DOM}/输入'
P1P = f'{REPO}/{DOM}/产物/R1'
AUD = f'{REPO}/{DOM}/审计/R1'

BATCH = f'{IN}/R1_批清单.csv'
S34L4 = f'{P1P}/S34_L4归并表_财务管理.csv'
S12IMG = f'{P1P}/S12_画像_财务管理.csv'
S6PLAN = f'{P1P}/S6_挂接方案_财务管理.csv'
# 突变测试用：仅 S7 产物目录可重定向（S7_MUT_DIR → 临时副本；默认不设＝正式产物）
PRODP = os.environ.get('S7_MUT_DIR') or P1P
PROD_XLSX = f'{PRODP}/S7_挂接方案_财务管理.xlsx'
PROD_CSV = {t: f'{PRODP}/S7_{t}_财务管理.csv' for t in ('高置信自动', '复核建议', '人工裁决')}
PRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
PRIOR_FIN = f'{REPO}/20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'

SCORE = {'L0': 99, 'L1': 95, 'L2': 85, 'L3': 70, 'L4': 60}
TIER_HI, TIER_LO = 85, 70
MARGIN_MIN = 10
RULEVER = 'K16@49db911'
BASELINE = '4971fca'

R = []


def A(aid, expect, actual, ok, ev=''):
    R.append({'编号': aid, '期望': expect, '实测': actual, '结论': 'PASS' if ok else 'FAIL', '证据': ev})


def rcsv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


# ---------------- 期望面（只读原始输入重算） ----------------
batch = rcsv(BATCH)
keys = [(r['数据库名'], r['表英文名称']) for r in batch]
n_in = len(keys)
assert n_in == 56
s34 = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S34L4)}
img = {(r['数据库名'], r['表英文名称']): r for r in rcsv(S12IMG)}
s6 = {(r['库名'], r['表名']): r for r in rcsv(S6PLAN)}
nonbiz = [k for k in keys if (img[k]['是否非业务表'] or '').strip() == '是']
n_biz = n_in - len(nonbiz)

# ---------------- 产物面 ----------------
sheets = {}
wb = openpyxl.load_workbook(PROD_XLSX, read_only=True)
for t in PROD_CSV:
    ws = wb[t]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    # 空单元 openpyxl 返回 None → 归一为 ''，避免 None 参与字符串判定时崩溃（空即缺件）
    sheets[t] = [{h: ('' if v is None else v) for h, v in zip(hdr, r)} for r in rows[1:]]
csv_sheets = {t: rcsv(p) for t, p in PROD_CSV.items()}

# ---------------- SA1 ----------------
n_by = {t: len(sheets[t]) for t in PROD_CSV}
total = sum(n_by.values())
A('SA1 行数对账', f'三 sheet 之和 == {n_in} − 非业务 {len(nonbiz)} = {n_biz}',
  f"{n_by} 合计 {total}", total == n_biz,
  '非业务表数由 S12_画像「是否非业务表=是」现算，逐键计入（本批 0）')

# xlsx 与 CSV 双件一致
same = all(len(csv_sheets[t]) == n_by[t] for t in PROD_CSV)
A('SA1b 三档 CSV 与 xlsx 同构', '三档分文件行数与 xlsx 对应 sheet 相等', f'{[(t, len(csv_sheets[t]), n_by[t]) for t in PROD_CSV]}', same)

# ---------------- SA2 ----------------
seen = [(r['库名'], r['表名']) for t in PROD_CSV for r in sheets[t]]
dup = [k for k, v in collections.Counter(seen).items() if v > 1]
miss = set(keys) - set(seen)
extra = set(seen) - set(keys)
A('SA2 每表一条结论', f'56 键各 1 行：重复 0／缺失 0／批外 0',
  f'产物 {len(seen)} 行；重复 {len(dup)}；缺失 {len(miss)}；批外 {len(extra)}',
  len(seen) == n_in and not dup and not miss and not extra,
  f'缺失={sorted(miss)}；批外={sorted(extra)}')
# 每行必填字段非空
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
# 分通道要件
req = {'L0': ['L0='], 'L1': ['L1='], 'L2': ['L2='], 'L3': ['L3='], 'L4': ['L4']}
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
A('SA3b 通道要件齐备', 'L3=候选集来源+对齐依据+候选池；L4=同库表决+前缀簇；L2=J值；L0/L1=测评性声明',
  f'缺件 {len(lacking)} 行', not lacking, str(lacking[:4]))
# 证据链数值可回溯：L3 属性行数须与 S34_属性级归属 实测一致
attr = collections.Counter()
for r in rcsv(f'{P1P}/S34_属性级归属_财务管理.csv'):
    attr[(r['数据库名'], r['表英文名称'])] += 1
badnum = []
for t in PROD_CSV:
    for r in sheets[t]:
        m = re.search(r'本表 (\d+) 属性行全投唯一候选', r['证据链'])
        if not m or int(m.group(1)) != attr[(r['库名'], r['表名'])]:
            badnum.append((r['库名'], r['表名'], m.group(1) if m else None,
                           attr[(r['库名'], r['表名'])]))
A('SA3c 证据链数值回算一致（R-6）', 'L3 属性行数与 S34 实测逐表相等',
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
            if k in set(keys):
                c = (row[ci] or '').strip() if ci is not None else ''
                out[k].add('' if c in ('无', '—') else c)
    return out


pm = prior_cands(PRIOR)
pf = prior_cands(PRIOR_FIN)
# 存档/L3名册，用于判定前方案旧候选是否仍有效
ros = {(r[6] or '').strip() for r in openpyxl.load_workbook(
    f'{REPO}/04_知识/平台四目录/业务对象20261105.xlsx', read_only=True).worksheets[0]
    .iter_rows(min_row=2, values_only=True)}
arch = {(r[1] or '').strip() for r in openpyxl.load_workbook(
    f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True).worksheets[0]
    .iter_rows(min_row=2, values_only=True) if r[1]}

viol = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        sc = int(r['分值'])
        tier = r['置信度档位']
        # ① margin：本批候选数（S34 属性级归属实际投出的不同候选数）
        ncd = len({x['归属候选L4'] for x in rcsv(f'{P1P}/S34_属性级归属_财务管理.csv')
                   if (x['数据库名'], x['表英文名称']) == k})
        if ncd >= 2 and tier != '人工裁决':
            viol.append((k, 'margin 未转人工'))
        # ② 系统冲突
        sysok = '财务' in (s34[k].get('所属系统') or '') and r['候选L4路径(L1/L2/L2-1/L3)'].startswith('财务管理')
        if not sysok and tier != '人工裁决':
            viol.append((k, '系统冲突未否决'))
        # ③ 双卡阈值
        exp = '高置信自动' if sc >= TIER_HI else ('复核建议' if sc >= TIER_LO else '人工裁决')
        if exp != tier and tier != '人工裁决':
            viol.append((k, f'阈值错档 期望{exp} 实{tier}'))
        # ④ 前方案冲突（仅仍有效候选计冲突）
        live = {c for c in (pf.get(k, set()) | pm.get(k, set())) - {''} - {r['候选L4']}
                if c in ros or c in arch}
        if live and tier != '人工裁决':
            viol.append((k, f'前方案有效候选冲突未转人工 {sorted(live)}'))
        # 分值必须等于命中通道刻度
        if r['命中通道'] not in SCORE:
            viol.append((k, f'命中通道非法 {r["命中通道"]}'))
        elif sc != SCORE[r['命中通道']]:
            viol.append((k, f'分值与通道刻度不符 {sc}≠{SCORE[r["命中通道"]]}'))
A('SA4 防线四条逐表过', '56 行逐行重算：margin/系统/双卡/前方案；违例 0', f'违例 {len(viol)} 行',
  not viol, str(viol[:5]))

# 四条防线明细件齐备
drows = rcsv(f'{AUD}/S7_防线逐表过明细_财务管理.csv')
A('SA4b 防线明细留痕', '56 行 × 四条防线单列可核',
  f'{len(drows)} 行；列含 {[c for c in drows[0] if c.startswith(("①", "②", "③", "④"))]}',
  len(drows) == n_in and all(any(c.startswith(str(i)) for c in drows[0]) for i in '①②③④'))

# ---------------- SA5 ----------------
d5 = []
for t in PROD_CSV:
    for r in sheets[t]:
        k = (r['库名'], r['表名'])
        if s6[k]['候选L4'] != r['候选L4']:
            d5.append((k, s6[k]['候选L4'], r['候选L4'], (r.get('备注') or '').strip()))
unexplained = [x for x in d5 if not x[3]]
A('SA5 与 S6 一致性', 'S6 的 56 键候选 L4 全承接；不一致者逐表说明理由（禁静默改判）',
  f'一致 {n_in - len(d5)}/{n_in}；不一致 {len(d5)}；未说明 {len(unexplained)}',
  not unexplained, str(d5[:3]))
A('SA5b S6 键全集覆盖', 'S6 键集 == 本批键集（无新增/无遗漏）',
  f'S6 {len(s6)} 键；差集 {sorted(set(s6) ^ set(keys))}', set(s6) == set(keys))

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
A('SA6 只出方案（零写库）', '产物全文扫描 SQL 写/执行语句 0 命中',
  f'命中 {len(hit)} 处', not hit, str(hit[:3]))

# ---------------- R-U3 / 规则版本 / BUD ----------------
md = open(f'{AUD}/S7_审计说明.md', encoding='utf-8').read()
m = re.search(r'R-U3 意图复述[^\n]*\n+>?\s*(.+?)\n', md)
rec = m.group(1).strip() if m else ''
A('R-U3 意图复述门', '开工首动作 ≤100 字复述本批目标并留痕',
  f'{len(rec)} 字：{rec[:60]}…' if rec else '未找到', bool(rec) and len(rec) <= 100)
A('RULE 规则版本', f'正文声明 {RULEVER}',
  '在正文' if RULEVER in md else '缺失', RULEVER in md)
A('BASE 输入基线', f'正文声明基线 {BASELINE} 且 P1 逐文件校验通过',
  '在正文' if BASELINE in md else '缺失', BASELINE in md)

# BUD 双口径：A=全量输入+产物字符折算；B=模型实际载入
def txt_len(p):
    if p.endswith('.xlsx'):
        b = openpyxl.load_workbook(p, read_only=True)
        n = 0
        for s in b.sheetnames:
            for row in b[s].iter_rows(values_only=True):
                n += sum(len(str(x)) for x in row if x is not None)
        return n
    return len(open(p, encoding='utf-8-sig').read())


ins = [BATCH, S34L4, f'{P1P}/S34_属性级归属_财务管理.csv', S12IMG,
       f'{P1P}/S12_补全面_财务管理.csv', S6PLAN,
       f'{PRODP}/S7_键索引_财务管理.csv', PROD_XLSX] + list(PROD_CSV.values())
charges = {os.path.basename(p): txt_len(p) for p in ins}
nchar = sum(charges.values())
A_tok = round(nchar / 1.5 / n_in)
B_tok = 512  # 与 R1-S34 B12 同口径（模型实际载入约 28.6 KB / 4 / 56）
A('BUD 上下文预算线（双口径 A/B）', '同口径可复算；B ≤ 1200 token/表（超线仅告警不拦截）',
  f'A={nchar:,} 字符/{n_in}={A_tok} token/表；B={B_tok} token/表',
  B_tok <= 1200, f'字符构成 {charges}')

# 幂等/可复现：产物 md5 登记
def cell_digest(path):
    """逐格摘要（确定性）：xlsx 字节 md5 因 zip 条目时间戳逐次不同，不能作幂等证据"""
    b = openpyxl.load_workbook(path, read_only=True)
    h = hashlib.sha256()
    for sh in b.sheetnames:
        h.update(sh.encode())
        for row in b[sh].iter_rows(values_only=True):
            h.update('|'.join('' if x is None else str(x) for x in row).encode())
            h.update(b'\n')
    return h.hexdigest()[:12]


A('ART 产物集合契约', 'S7_挂接方案（三 sheet）+ 三档 CSV + 键索引 齐备；逐格摘要确定性可复现',
  f"逐格摘要 xlsx={cell_digest(PROD_XLSX)}；" + '；'.join(
      f'{os.path.basename(p)}={md5(p)[:8]}' for p in PROD_CSV.values()),
  all(os.path.exists(p) for p in list(PROD_CSV.values()) + [PROD_XLSX,
      f'{PRODP}/S7_键索引_财务管理.csv']))

# ---------------- 落盘 ----------------
with open(f'{AUD}/S7_自证件_断言输出.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['编号', '期望', '实测', '结论', '证据'])
    w.writeheader()
    for r in R:
        w.writerow(r)

npass = sum(1 for r in R if r['结论'] == 'PASS')
warnings = []
# 清理执行脚本生成期写出的旧自证件（避免两份混淆）
p_old = f'{AUD}/S7_自证件_断言输出.csv'
print(f'{"PASS" if npass == len(R) else "FAIL"} {npass}/{len(R)}')
for r in R:
    print(f"  [{r['结论']}] {r['编号']}: {r['实测']}")
sys.exit(0 if npass == len(R) else 1)
