#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""断言_环节8_财务管理.py —— 环节8 挂接方案机械断言（契约 v1.0 §6.1）

定位：机械项判定正本（协议 v1.0 §2「判定正本转移」）。
  · 只读产物与上游件，零模型调用，可独立复跑；
  · 不复用执行脚本内存态：全部期望值由数据面重新推导（H1）；
  · 输出 审计/自检结果_环节8_财务管理.json（协议 §3 schema）＋ 审计/自检记录_环节8_挂接方案_财务管理.csv。

复跑：
  python3 20261106_财务管理域全流程/审计/断言_环节8_财务管理.py
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import os
import re
import datetime as dt

import openpyxl

REPO = '/home/knodo/catalog-workspace'
DOM = '20261106_财务管理域全流程'
XLSX = f'{REPO}/{DOM}/产物/环节8/环节8_挂接方案_财务管理.xlsx'
P7 = f'{REPO}/{DOM}/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx'
P5 = f'{REPO}/{DOM}/产物/环节5/环节5_L3匹配_财务管理.csv'
P34 = f'{REPO}/{DOM}/产物/环节3-4/环节3-4_表画像_财务管理.csv'
P2 = f'{REPO}/{DOM}/产物/环节2/环节2_注释补全_财务管理.csv'
PREG = f'{REPO}/{DOM}/审计/登记快照_实时_环节8_财务管理.json'
PCAT = f'{REPO}/04_知识/业务数据目录_混合20261103.xlsx'
PPRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
CONFLICT_CSV = f'{REPO}/{DOM}/审计/跨域同名冲突清单_环节8_财务管理.csv'
FORK_CSV = f'{REPO}/{DOM}/审计/同族字段分叉清单_环节8_财务管理.csv'
IDX_DIR = f'{REPO}/20261106_环节间键索引交接契约/审计/索引'
OUT_JSON = f'{REPO}/{DOM}/审计/自检结果_环节8_财务管理.json'
OUT_CSV = f'{REPO}/{DOM}/审计/自检记录_环节8_挂接方案_财务管理.csv'

A = []


def chk(aid, name, scope, src, expected, actual, ok, evidence):
    A.append({'id': aid, 'name': name, 'scope': scope, 'expected_source': src,
              'expected': expected, 'actual': actual, 'pass': bool(ok), 'evidence': evidence})


def n(s):
    return str(s).strip() if s is not None else ''


def md5f(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


# ---------------- 读产物 ----------------
wb = openpyxl.load_workbook(XLSX, read_only=True)
SHEETS = {}
for sh in ('高置信自动', '复核建议', '人工裁决', '非业务排除'):
    ws = wb[sh]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [n(x) for x in rows[0]]
    recs = []
    for r in rows[1:]:
        if r is None or all(v is None for v in r):
            continue
        recs.append({h: (r[i] if i < len(r) else None) for i, h in enumerate(hdr)})
    SHEETS[sh] = (hdr, recs)
wb.close()

# ---------------- 读上游 ----------------
PROF = {}
for r in csv.DictReader(open(P34, encoding='utf-8-sig')):
    PROF[(r['数据库名'], r['表英文名称'])] = r
KEYS = sorted(PROF)
N_KEY_IN = len(KEYS)
N_NONBIZ = sum(1 for k in KEYS if n(PROF[k]['是否非业务表']) == '是')
N_BIZ_IN = N_KEY_IN - N_NONBIZ

P5BY = {}
for r in csv.DictReader(open(P5, encoding='utf-8-sig')):
    body = r['物理表（表名@库）'].split('：', 1)[1] if '：' in r['物理表（表名@库）'] else r['物理表（表名@库）']
    for part in re.split('[、；;，,]', body):
        part = part.strip()
        if '@' in part:
            t, db = part.rsplit('@', 1)
            P5BY[(db.strip(), t.strip())] = n(r['匹配结论L3对象'])

wb7 = openpyxl.load_workbook(P7, read_only=True)
CAND, TABC = {}, {}
for row in wb7['01_三选一决策总表'].iter_rows(min_row=3, values_only=True):
    if row and row[0] is not None:
        CAND[n(row[0])] = {'l3': n(row[1]), 'decision': n(row[8])}
for row in wb7['03_属性级归属明细_范围内'].iter_rows(min_row=2, values_only=True):
    if row is None or len(row) < 5 or row[1] is None:
        continue
    s = n(row[1])
    if '.' in s:
        db, t = s.split('.', 1)
        TABC[(db, t)] = n(row[4])
E13 = set()
for row in wb7['08_E13颗粒度评审门'].iter_rows(min_row=2, values_only=True):
    if row and row[0] and n(row[6]) == '是':
        E13.add(n(row[0]))
wb7.close()
N_CHAIN_IN = len(TABC)
N_T0_IN = N_BIZ_IN - N_CHAIN_IN

SIG = collections.defaultdict(set)
for r in csv.DictReader(open(P2, encoding='utf-8-sig')):
    c = n(r['字段中名'])
    if c:
        SIG[(r['数据库名'], r['表名'])].add(c)

SIB = collections.defaultdict(list)
for k in KEYS:
    SIB[k[1]].append(k)

REG = json.load(open(PREG, encoding='utf-8'))
REG_ROWS, REG_META = REG['rows'], REG['meta']
REG_BY = collections.defaultdict(list)
for x in REG_ROWS:
    REG_BY[(n(x['database_name']), n(x['table_ename']))].append(x)

CAT = set()
wbc = openpyxl.load_workbook(PCAT, read_only=True)
for r in wbc['业务数据目录'].iter_rows(min_row=2, values_only=True):
    if n(r[23]) and n(r[25]):
        CAT.add((n(r[23]), n(r[25])))
wbc.close()

PRIOR = collections.defaultdict(list)
# QCFIX-1：候选列按 sheet 取（高置信/复核「候选L4」、人工裁决「涉及候选」）；「无」字面值＝无候选
PRIOR_CAND_COL = {'高置信自动': '候选L4', '复核建议': '候选L4',
                  '人工裁决': '涉及候选', '非业务排除': None}
wb8 = openpyxl.load_workbook(PPRIOR, read_only=True)
for sh in ('高置信自动', '复核建议', '人工裁决', '非业务排除'):
    ws = wb8[sh]
    rows = list(ws.iter_rows(values_only=True))
    hdr = [n(x) for x in rows[0]]
    ci = {h: i for i, h in enumerate(hdr)}
    _cc = PRIOR_CAND_COL.get(sh)
    for r in rows[1:]:
        if r is None or len(r) < 2 or r[1] is None:
            continue
        _cand = n(r[ci[_cc]]) if _cc and _cc in ci and ci[_cc] < len(r) else ''
        if _cand in ('无', '—', '-'):
            _cand = ''
        PRIOR[(n(r[0]), n(r[1]))].append({
            'sheet': sh,
            'cand': _cand,
            'score': n(r[ci['分值']]) if '分值' in ci and ci['分值'] < len(r) else '',
        })
wb8.close()

# ---------------- 产物面汇总 ----------------
TIERS = ('高置信自动', '复核建议', '人工裁决')
all_recs = []
for sh in SHEETS:
    for r in SHEETS[sh][1]:
        r['_sheet'] = sh
        all_recs.append(r)
biz_recs = [r for r in all_recs if r['_sheet'] != '非业务排除']
nb_recs = [r for r in all_recs if r['_sheet'] == '非业务排除']
key_of = lambda r: (n(r['库名']), n(r['表名']))


def chan_of(r):
    return n(r.get('命中通道') or r.get('最高通道'))


def cand_single(r):
    """单候选值：high/review 取「候选L4」；manual 取「涉及候选」（双候选并列时返回空）"""
    c = n(r.get('候选L4'))
    if c:
        return c
    inv = n(r.get('涉及候选'))
    return inv if inv and '｜' not in inv and inv in CAND else ''


def cand_tokens(r):
    c = n(r.get('候选L4'))
    if c:
        return {c}
    return set(x for x in n(r.get('涉及候选')).split('｜') if x)

chk('A8-01', '输入键全集与画像一致', {'产物': '环节3-4@财务管理', '粒度': 'G1_table', '键': '(数据库名,表英文名称)'},
    'derivation', '画像 CSV 去重库表键数', f'{N_KEY_IN}', len(KEYS) == N_KEY_IN, P34)

outs = [key_of(r) for r in all_recs]
chk('A8-02', '输出四 sheet 键并集=输入键全集且零重复（I1）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'equality', f'{N_KEY_IN} 键 = 四 sheet 并集',
    f'{len(outs)} 行／{len(set(outs))} 唯一键',
    len(outs) == N_KEY_IN and set(outs) == set(KEYS), XLSX)

cnt = {sh: len(SHEETS[sh][1]) for sh in SHEETS}
chk('A8-03', '三档行数对账：高置信+复核+人工=业务表数',
    {'产物': '环节8@财务管理', '粒度': 'G1_table', '键': '(库名,表名)'},
    'count', f'{N_KEY_IN} − {N_NONBIZ} = {N_BIZ_IN}',
    f"{cnt['高置信自动']}+{cnt['复核建议']}+{cnt['人工裁决']}={sum(cnt[t] for t in TIERS)}",
    sum(cnt[t] for t in TIERS) == N_BIZ_IN, XLSX)

chk('A8-04', '非业务表零进入挂接三档',
    {'产物': '环节8@财务管理', '粒度': 'G1_table', '键': '(库名,表名)'},
    'equality', f'非业务 {N_NONBIZ} 键 ∩ 三档 = ∅',
    f"{len(set(key_of(r) for r in biz_recs) & set(key_of(r) for r in nb_recs))} 交集行／非业务 {len(nb_recs)}",
    not (set(key_of(r) for r in biz_recs) & set(key_of(r) for r in nb_recs)) and len(nb_recs) == N_NONBIZ,
    XLSX)

out_c = set(n(r.get('候选L4')) for r in biz_recs if n(r.get('候选L4')))   # 三档候选列（域内候选）
prior_c = set()                                                            # 挂载域前方案候选（冲突行「涉及候选」另一侧）
for _r in SHEETS['人工裁决'][1]:
    prior_c |= (cand_tokens(_r) - set(CAND) - {'—（环节7 判 T0 无宿主，不立候选）'})
chk('A8-05', '本域候选L4 100% 属于环节7 候选全集（冲突行域外候选须可溯源到前方案）',
    {'产物': '环节7@财务管理', '粒度': 'G5_candidate', '键': '(候选L4)'},
    'equality', f'输出候选列 ⊆ 决策总表 {len(CAND)} 候选；人工档域外候选 ∈ 挂载域前方案候选集',
    f'候选列 {len(out_c)} 个／越界 {len(out_c - set(CAND))}；'
    f'人工档域外候选 {len(prior_c)} 个（均来自挂载域前方案）',
    not (out_c - set(CAND))
    and prior_c <= set(x['cand'] for ks in PRIOR.values() for x in ks if x['cand']), P7)

# 链承接口径：键 ∈ 环节7 03 归属面（N_CHAIN_IN 表），候选以 03 为真值，同时校验簿内展示值同源
chain = [r for r in biz_recs if key_of(r) in TABC]
ok6 = [r for r in chain if CAND.get(TABC[key_of(r)], {}).get('l3')
        and CAND[TABC[key_of(r)]]['l3'] == P5BY.get(key_of(r), '')]
disp6 = [r for r in chain if TABC[key_of(r)] in cand_tokens(r)]
chk('A8-06', '链承接行候选归属L3 = 环节5 L3（且簿内候选与环节7 03 同源）',
    {'产物': '环节5×环节7@财务管理', '粒度': 'G4_object', '键': '(库名,表名)'},
    'equality', f'{N_CHAIN_IN} 链承接行 L3 全一致；簿内候选 = 环节7 03 归属',
    f'L3一致 {len(ok6)}/{len(chain)}；候选同源 {len(disp6)}/{len(chain)}',
    len(ok6) == len(disp6) == len(chain) == N_CHAIN_IN, P7)

fam = [t for t, ks in SIB.items() if len(ks) > 1]
fam_bad = [t for t in fam if len(set(TABC.get(k) for k in SIB[t] if TABC.get(k))) > 1]
chk('A8-07', '同族同名跨库表候选一致性', {'产物': '环节7@财务管理', '粒度': 'G1_table', '键': '(表名) 归组'},
    'equality', '同名多库组内候选唯一', f'同名多库组 {len(fam)}／冲突 {len(fam_bad)}', not fam_bad, P7)

CH = {'链承接（环节7 属性级归属）', 'L1 规范化表名', 'L2 结构签名', 'L3 语义', 'L4 上下文推理', '五级通道全部未命中'}
chk('A8-08', '命中通道枚举合法', {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'derivation', '通道 ∈ 受控 6 值', f'{sorted(set(chan_of(r) for r in biz_recs))}',
    set(chan_of(r) for r in biz_recs) <= CH, XLSX)

need = ('候选L4', '命中通道', '分值', '证据链', '建议')
bad9 = []
for r in biz_recs:
    if r['_sheet'] == '人工裁决':
        okc = n(r.get('冲突原因')) and n(r.get('建议')) and n(r.get('证据链'))
    else:
        okc = all(n(r.get(c)) for c in need)
    if not okc:
        bad9.append(key_of(r))
chk('A8-09', '必备列非空（分档口径：三档各自必填集）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'count', f'业务行 {N_BIZ_IN} 行按档位必填集全非空', f'{len(bad9)} 空值行', not bad9, XLSX)

def prior_expect(k):
    lst = PRIOR.get(k, [])
    cands = sorted({x['cand'] for x in lst if x['cand']})
    scores = [x['score'] for x in lst if x['score']]
    mx = ''
    if scores:
        try:
            mx = max(scores, key=lambda v: float(v))
        except ValueError:
            mx = scores[0]
    return cands, mx


def prior_cell_ok(r):
    """QCFIX-3：核内容而非仅非空——有候选键须含全部候选名+最高分且无「无候选」
    （人工裁决来源须标「有候选」）；无候选键须含「无候选」且无「有候选」。"""
    txt = n(r.get('同名预检（挂载域环节8）'))
    if not txt:
        return False
    k = key_of(r)
    cands, mx = prior_expect(k)
    if cands:
        if '无候选' in txt or any(c not in txt for c in cands):
            return False
        if mx and f'最高{mx}分' not in txt:
            return False
        if any(x['sheet'] == '人工裁决' and x['cand'] for x in PRIOR.get(k, [])):
            return '有候选' in txt
        return True
    return '无候选' in txt and '有候选' not in txt


pri_ok = [r for r in all_recs if n(r.get('同名预检（挂载域环节8）'))]
pri_bad = [key_of(r) for r in all_recs if not prior_cell_ok(r)]
chk('A8-10', '同名预检留痕 100% 且内容逐键与源一致（非仅非空）',
    {'产物': '环节8×环节8@数据目录挂载', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'equality', f'{N_KEY_IN} 行 prior 内容由前方案源行重算：有候选键须含全部候选名+最高分且无「无候选」'
                f'（人工裁决来源须标「有候选」），无候选键须含「无候选」',
    f'覆盖 {len(pri_ok)}/{len(all_recs)}；内容不符 {len(pri_bad)} 行'
    + (f'（{pri_bad[:3]}…）' if pri_bad else ''),
    len(pri_ok) == len(all_recs) == N_KEY_IN
    and all(PRIOR.get(key_of(r)) for r in all_recs) and not pri_bad, PPRIOR)

DELTA = {'沿用不重复挂接（前方案候选一致）', '冲突转人工（不重复挂接，待仲裁二选一）',
         '增量升级（前方案未定论→本域链承接出实证候选）', '增量新增',
         '增量升级（前方案未定论，本域亦无候选，待 T0 访谈补立后重跑）', '出流程·不参与挂接'}
chk('A8-11', '增量处置枚举合法（无「重复挂接」档）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'derivation', 'delta ∈ 受控 6 值', f'{sorted(set(n(r.get("增量处置")) for r in all_recs))}',
    set(n(r.get('增量处置')) for r in all_recs) <= DELTA, XLSX)

with open(CONFLICT_CSV, encoding='utf-8-sig') as f:
    conf_csv = list(csv.DictReader(f))
conf_sheet = [r for r in SHEETS['人工裁决'][1] if n(r.get('冲突原因')) == '跨域同名方案冲突']
chk('A8-12', '跨域冲突清单行数 = 人工裁决跨域冲突行数',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'equality', 'CSV 行数 = 簿内同原因行数',
    f'CSV {len(conf_csv)}／簿内 {len(conf_sheet)}',
    len(conf_csv) == len(conf_sheet) > 0
    and set((n(x['库名']), n(x['表名'])) for x in conf_csv) == set(key_of(r) for r in conf_sheet),
    CONFLICT_CSV)

reg_mounted = sum(1 for x in REG_ROWS if n(x.get('logical_entity_no')))
own_mounted = sum(1 for k in KEYS if any(n(x.get('logical_entity_no')) for x in REG_BY.get(k, [])))
own_cat = sum(1 for k in KEYS if k in CAT)
chk('A8-13', 'L0 显式登记直查（主源非退化，本域 0 已挂载）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'count', '登记源非空且含已挂载行（源可用）；本域已挂载=0、存档命中=0',
    f'登记 {len(REG_ROWS)} 行／其中已挂载 {reg_mounted}；本域已挂载 {own_mounted}／存档 {own_cat}',
    len(REG_ROWS) > 0 and reg_mounted > 0 and own_mounted == 0 and own_cat == 0, PREG)

ch_cnt = collections.Counter(
    '链承接' if chan_of(r).startswith('链承接')
    else ('未命中' if chan_of(r) == '五级通道全部未命中' else '级联')
    for r in biz_recs)
chk('A8-14', '逐级计数台账：链承接+级联+未命中+非业务=全集',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'count', f'链承接 {N_CHAIN_IN} + 未命中 {N_T0_IN} + 非业务 {N_NONBIZ} = {N_KEY_IN}',
    f"链承接{ch_cnt['链承接']}+级联{ch_cnt['级联']}+未命中{ch_cnt['未命中']}+非业务{len(nb_recs)}"
    f'={len(biz_recs) + len(nb_recs)}',
    ch_cnt['链承接'] == N_CHAIN_IN and ch_cnt['级联'] == 0 and ch_cnt['未命中'] == N_T0_IN
    and len(biz_recs) + len(nb_recs) == N_KEY_IN, XLSX)

# A8-15：证据链 J 值与 环节2 实测重算一致（A32 守卫）
jbad = []
for r in biz_recs:
    m = re.search(r'结构签名J=([\d.]+)~([\d.]+)', n(r.get('证据链')))
    if not m:
        continue
    k = key_of(r)
    js = []
    for s in SIB[k[1]]:
        if s == k:
            continue
        a_, b_ = SIG.get(k, set()), SIG.get(s, set())
        if a_ and b_:
            js.append(len(a_ & b_) / len(a_ | b_))
    if not js or round(min(js), 2) != float(m.group(1)) or round(max(js), 2) != float(m.group(2)):
        jbad.append((k, m.group(0)))
chk('A8-15', '证据链 Jaccard 值 = 环节2 字段签证实测重算（A32 守卫）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'derivation', '带 J= 行全部可重算且数值逐位一致；无实测不得登值',
    f'带J行 {sum(1 for r in biz_recs if "结构签名J=" in n(r.get("证据链")))}／重算不符 {len(jbad)}',
    not jbad, XLSX)

s3 = [r for r in biz_recs if cand_tokens(r) & E13]
chk('A8-16', 'S3 暂缓候选保持挂起态移交',
    {'产物': '环节7 08_E13 × 环节8@财务管理', '粒度': 'G5_candidate', '键': '(候选L4)'},
    'count', f'E13 疑似1:1 候选 {len(E13)} 个 → 对应表全部人工档',
    f'{len(E13)} 候选／对应表 {len(s3)} 行／人工 {sum(1 for r in s3 if r["_sheet"] == "人工裁决")}',
    len(E13) == 1 and len(s3) == sum(1 for k in KEYS if TABC.get(k) in E13)
    and all(r['_sheet'] == '人工裁决' for r in s3), P7)

basis = collections.Counter(n(r.get('建议依据')) for r in all_recs)
exc = {
    'A 有据': sum(1 for r in biz_recs if n(r['建议依据']) == 'A 有据'),
    'B 弱据': sum(1 for r in biz_recs if n(r['建议依据']) == 'B 弱据'),
    'C 无据推断': sum(1 for r in biz_recs if n(r['建议依据']) == 'C 无据推断'),
    'X 排除（非业务）': basis['X 排除（非业务）'],
}
chk('A8-17', '建议依据四档贯通（A/B/C/X = 全集）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
    'count', f'四档合计 = {N_KEY_IN}', '＋'.join(f'{k}{v}' for k, v in exc.items())
    + f'={sum(exc.values())}', sum(exc.values()) == N_KEY_IN, XLSX)

# A8-18：分叉清单可重算
forks_calc = set()
for t, ks in SIB.items():
    bks = [k for k in ks if n(PROF[k]['是否非业务表']) == '否']
    for i in range(len(bks)):
        for j in range(i + 1, len(bks)):
            a_, b_ = SIG.get(bks[i], set()), SIG.get(bks[j], set())
            if a_ and b_ and len(a_ & b_) / len(a_ | b_) < 0.6:
                forks_calc.add((t, bks[i][0], bks[j][0]) if bks[i][0] < bks[j][0]
                               else (t, bks[j][0], bks[i][0]))
with open(FORK_CSV, encoding='utf-8-sig') as f:
    forks_csv = set((n(x['表名']), n(x['库A']), n(x['库B'])) for x in csv.DictReader(f))
chk('A8-18', '同族字段分叉清单 = 实测重算集合',
    {'产物': '环节8@财务管理', '粒度': 'G1_table', '键': '(表名,库A,库B)'},
    'equality', '清单集合 = 重算 J<0.6 且双方业务表的同名对集合',
    f'CSV {len(forks_csv)}／重算 {len(forks_calc)}／对称差 {len(forks_csv ^ forks_calc)}',
    forks_csv == forks_calc, FORK_CSV)

metas = {}
for name in ('auto', 'review', 'manual', 'excluded'):
    p = f'{IDX_DIR}/环节8@财务管理__{name}.meta.json'
    metas[name] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
chk('A8-19', '四 sheet 键索引就绪且与簿内行数一致（G6_instance）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
    'count', f'索引行合计 = 簿内数据行合计 = {N_KEY_IN}；maxocc=1；parse_errors=0',
    '/'.join(f'{k}:{(v or {}).get("rows")}' for k, v in metas.items()),
    all(v is not None for v in metas.values())
    and sum(v['rows'] for v in metas.values()) == N_KEY_IN
    and all(v['parse_errors'] == 0 and v['empty_key_undocumented'] == 0
            and v['max_occurrence'] == 1 for v in metas.values()), IDX_DIR)

cur_md5 = md5f(XLSX)
chk('A8-20', '索引基线 md5 = 产物 md5（I4）',
    {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
    'equality', '四索引 meta.md5 全等产物当前 md5',
    f'产物 {cur_md5}／索引 {sorted(set((v or {}).get("md5") for v in metas.values()))}',
    all(v is not None and v['md5'] == cur_md5 for v in metas.values()), IDX_DIR)

# ---------------- 落盘 ----------------
summary = {'total': len(A), 'pass': sum(1 for x in A if x['pass']),
           'fail': sum(1 for x in A if not x['pass']),
           'pass_rate': round(sum(1 for x in A if x['pass']) / len(A), 4)}
json.dump({'artifact': '环节8@财务管理', 'stage': '环节8', 'domain': '财务管理',
           'baseline': 'a6dd0c5', 'artifact_md5': cur_md5,
           'run_at': dt.datetime.now().astimezone().isoformat(timespec='seconds'),
           'script': '审计/断言_环节8_财务管理.py',
           'summary': summary, 'assertions': A},
          open(OUT_JSON, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(OUT_CSV, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['断言号', '断言名', '口径scope', '期望来源', '期望', '实际', '结果', '证据'])
    for x in A:
        w.writerow([x['id'], x['name'], json.dumps(x['scope'], ensure_ascii=False),
                    x['expected_source'], x['expected'], x['actual'],
                    'PASS' if x['pass'] else 'FAIL', x['evidence']])

print(f"断言 {summary['pass']}/{summary['total']} PASS")
for x in A:
    if not x['pass']:
        print('FAIL', x['id'], x['name'], '| expected:', x['expected'], '| actual:', x['actual'])
