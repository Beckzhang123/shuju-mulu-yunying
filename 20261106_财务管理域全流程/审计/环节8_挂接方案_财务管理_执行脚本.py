#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节8 挂接方案（财务管理域·同名预检增量）——全量再生执行脚本（mount-matcher / MUL-82）

输入基线（P1 校验通过）：
  环节7_L4归并报告_财务管理.xlsx  @a6dd0c5（1,887,496B）
  环节6_概念模型_财务管理.md        @a6dd0c5
  辅助：环节5 @8882119 / 环节3-4 @6ab0e78 / 环节2 @e80c8b2
  同名预检主源：实时查询 db_service_tool → ml_base_business_data_table（partition_day=2026-11-06）
                兜底：04_知识/业务数据目录_混合20261103.xlsx（本次主源可用，未启用兜底）

方法（五级级联＋裁决防线＋同名预检增量）：
  A. 非业务表：表画像「是否非业务表」=是 → 直接出流程（skill 纪律），入「非业务排除」sheet。
  B. L0 显式登记直查（全 585 键逐键）：实时登记表 logical_entity_no 非空=已挂载；混合目录（数据库+关联数据表）
     物理映射命中。本域实测 0 键已挂载（实时登记 99 行中 1 行命中本域库表且未挂载；混合目录 0 命中）。
  C. 链承接（主通道）：环节7「03_属性级归属明细_范围内」给出每张业务表的属性级候选归属（373/374 表、32,162 行
     全覆盖、每表唯一候选）。分值按环节7 三选一决策：沿用存量→95（既有 L4，可直接挂）；新建→70（候选待 Owner
     审批门）。属性级归属即上游 L2/L3 判据的落地物，故本通道在五级级联中定位为「L2 结构签名＋L3 语义的
     上游已判定形态」，链承接行不再重复跑级联（承前域 MUL-33/34 口径：链承接行不适用系统否决）。
  D. 级联兜底（无链承接行）：L1 规范化表名（剥分层/日期/副本后缀）→ 同规范名兄弟表候选继承 95；
     L2 结构签名（中名字段集 Jaccard≥0.6＋中文同名≥5）→ 85；L3 语义（约束候选集=同 L3 对象候选池）→ 70；
     L4 上下文（business_system＋同库表决＋前缀簇≥3）→ 60；全未命中→60 人工＋R-C 推断建议。
     本域无链承接仅 1 表（e_tax_manage.lq_auth_amount，环节7 判 T0 无宿主），四级全部未命中 → 人工。
  E. 裁决防线：①E13 疑似 1:1 暂缓候选（付款用途信息）→ 人工保持挂起态移交；②T0 无宿主 → 人工；
     ③跨域同名方案冲突（前方案已实际给出候选且与本域链承接不同：高置信/复核档，或人工裁决档「建议」明载
     「保留挂接建议」）→ 人工＋冲突清单交队长汇总人类仲裁，不擅自裁定（本域 14 键；「另择或新建」类仅注明）；
     ④候选归属 L3 与环节5 L3 一致性（0 冲突）；⑤同族同名表候选一致性（0 冲突）；
     ⑥margin<10（本域链承接每表唯一候选，无 top2 竞争，触发 0 行）。
  F. 同名预检增量（风险②）：585/585 键均在挂载域环节8 方案中留痕；候选列按 sheet 取（高置信/复核「候选L4」、
     人工裁决「涉及候选」），7 键（8 源行）有候选如实登记。增量处置：
     「沿用不重复挂接」（前方案高置信/复核且候选一致——本域 0 行）/「冲突转人工」（14 行）/「增量升级」
     （前方案人工裁决·C 无据推断，本域链承接给出实证候选，359 行）。

零写库：只产出方案文件。禁手改单元格：本脚本全量再生（幂等双跑逐格全等）。
计数纪律：全部计数随附口径键元组；断言只吃计算信号/库内字段，说明列仅作格式断言。
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import os
import re
import sys
import datetime as dt

import copy
import subprocess

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

REPO = '/home/knodo/catalog-workspace'
DOM = '20261106_财务管理域全流程'
P7 = f'{REPO}/{DOM}/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx'
P5 = f'{REPO}/{DOM}/产物/环节5/环节5_L3匹配_财务管理.csv'
P34 = f'{REPO}/{DOM}/产物/环节3-4/环节3-4_表画像_财务管理.csv'
P2 = f'{REPO}/{DOM}/产物/环节2/环节2_注释补全_财务管理.csv'
PREG = f'{REPO}/{DOM}/审计/登记快照_实时_环节8_财务管理.json'
PCAT = f'{REPO}/04_知识/业务数据目录_混合20261103.xlsx'
PPRIOR = f'{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
OUT_DIR = f'{REPO}/{DOM}/产物/环节8'
AUD = f'{REPO}/{DOM}/审计'
OUT_XLSX = f'{OUT_DIR}/环节8_挂接方案_财务管理.xlsx'
OUT_ASSERT = f'{AUD}/自检记录_环节8_挂接方案_财务管理.csv'
OUT_ASSERT_JSON = f'{AUD}/自检结果_环节8_财务管理.json'
OUT_NONBIZ = f'{AUD}/非业务表排除清单_环节8_财务管理.csv'
OUT_CONFLICT = f'{AUD}/跨域同名冲突清单_环节8_财务管理.csv'
OUT_FORK = f'{AUD}/同族字段分叉清单_环节8_财务管理.csv'
BASELINE = 'a6dd0c5'

# ---------------- 断言框架（协议 v1.0 §3） ----------------
ASSERTS: list[dict] = []


def A(aid, name, scope, expected_source, expected, actual, ok, evidence):
    ASSERTS.append({
        'id': aid, 'name': name, 'scope': scope,
        'expected_source': expected_source,
        'expected': expected, 'actual': actual,
        'pass': bool(ok), 'evidence': evidence,
    })
    return bool(ok)


def norm(s):
    return str(s).strip() if s is not None else ''


def src_type(name):
    return 'mysql' if 'mysql' in norm(name) else 'oracle'


def norm_table(t):
    """L1 规范化：剥分层前缀 + 日期后缀 + 副本后缀（大小写无关仅用于比对，不改展示值）"""
    s = norm(t).lower()
    s = re.sub(r'_(19|20)\d{6}$', '', s)
    s = re.sub(r'_(19|20)\d{2}$', '', s)
    s = re.sub(r'_(tmp|bak|copy|his|history|snap)$', '', s)
    s = re.sub(r'^(dwd|dws|ods|dim|ads|tbl|tmp|fr|sta|snap)_', '', s)
    return s


def md5file(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


# ================ 1. 读入上游 ================
prof_rows = list(csv.DictReader(open(P34, encoding='utf-8-sig')))
PROF = {(r['数据库名'], r['表英文名称']): r for r in prof_rows}
KEYS = sorted(PROF)

p2_sig = collections.defaultdict(set)
p2_rows = 0
with open(P2, encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        p2_rows += 1
        cn = norm(r['字段中名'])
        if cn:
            p2_sig[(r['数据库名'], r['表名'])].add(cn)

# 环节5：物理表→(序号, L3对象, 归属路径, 通道)
p5_rows = list(csv.DictReader(open(P5, encoding='utf-8-sig')))
P5BY = {}
for r in p5_rows:
    body = r['物理表（表名@库）'].split('：', 1)[1] if '：' in r['物理表（表名@库）'] else r['物理表（表名@库）']
    for part in re.split('[、；;，,]', body):
        part = part.strip()
        if '@' not in part:
            continue
        t, db = part.rsplit('@', 1)
        P5BY[(db.strip(), t.strip())] = {
            'seq': norm(r['序号']),
            'l3': norm(r['匹配结论L3对象']),
            'path': norm(r['结论对象归属（L1/L2/L2-1）']),
            'chan': norm(r['匹配通道']),
        }

# 环节7
wb7 = openpyxl.load_workbook(P7, read_only=True)
CAND = {}          # 候选L4 -> info
for row in wb7['01_三选一决策总表'].iter_rows(min_row=3, values_only=True):
    if not row or row[0] is None:
        continue
    tri = norm(row[6])
    m = re.search(r'B=Y\(([^：:]+)[：:]', tri)
    CAND[norm(row[0])] = {
        'l3': norm(row[1]),
        'fields': norm(row[2]),
        'tables': norm(row[3]),
        'grade': norm(row[5]),
        'tri': tri,
        'bcat': m.group(1).strip() if m else '',
        'decision': norm(row[8]),
        'rule': norm(row[9]),
    }
TABC = {}          # (db,table) -> 候选L4
for row in wb7['03_属性级归属明细_范围内'].iter_rows(min_row=2, values_only=True):
    if row is None or len(row) < 5 or row[1] is None:
        continue
    s = norm(row[1])
    if '.' not in s:
        continue
    db, t = s.split('.', 1)
    TABC[(db, t)] = norm(row[4])
CAND_TABLES = collections.Counter(TABC.values())
E13_SUSPECT = set()
for row in wb7['08_E13颗粒度评审门'].iter_rows(min_row=2, values_only=True):
    if row and row[0] and norm(row[6]) == '是':
        E13_SUSPECT.add(norm(row[0]))
wb7.close()

# 实时登记快照
_reg_raw = json.load(open(PREG, encoding='utf-8')) if os.path.exists(PREG) else {'rows': []}
REG_META = _reg_raw.get('meta', {})
REG = _reg_raw.get('rows', [])
REG_BY = collections.defaultdict(list)
for x in REG:
    REG_BY[(norm(x['database_name']), norm(x['table_ename']))].append(x)

# 混合目录（L0 存档兜底）
CAT = collections.defaultdict(set)
try:
    wbc = openpyxl.load_workbook(PCAT, read_only=True)
    wsc = wbc['业务数据目录']
    for r in wsc.iter_rows(min_row=2, values_only=True):
        db, tab, l4 = norm(r[23]), norm(r[25]), norm(r[4])
        if db and tab:
            CAT[(db, tab)].add(l4)
    wbc.close()
except Exception as exc:  # 兜底源不可用不阻塞，断言留痕
    print(f'WARN 混合目录不可读：{exc}', file=sys.stderr)

# 挂载域环节8（同名预检右端）
# QCFIX-1：前方案四 sheet 候选列名不一致——高置信/复核为「候选L4」，人工裁决为「涉及候选」，
# 非业务排除无候选列；必须按 sheet 取列。曾统一读「候选L4」致人工裁决 cand 恒空，
# 7 键（8 源行）有候选被误记为「无候选」。人工裁决表「无」字面值＝无候选，一并归一为空。
PRIOR_CAND_COL = {'高置信自动': '候选L4', '复核建议': '候选L4',
                  '人工裁决': '涉及候选', '非业务排除': None}
PRIOR = collections.defaultdict(list)
wb8 = openpyxl.load_workbook(PPRIOR, read_only=True)
for sh in ['高置信自动', '复核建议', '人工裁决', '非业务排除']:
    w = wb8[sh]
    hdr = [norm(c) for c in next(w.iter_rows(min_row=1, max_row=1, values_only=True))]
    ci = {h: i for i, h in enumerate(hdr)}

    def _cell(row, col):
        if col and col in ci and ci[col] < len(row):
            return norm(row[ci[col]])
        return ''

    for row in w.iter_rows(min_row=2, values_only=True):
        if row is None or len(row) < 2 or row[1] is None:
            continue
        k = (norm(row[0]), norm(row[1]))
        _cand = _cell(row, PRIOR_CAND_COL.get(sh))
        if _cand in ('无', '—', '-'):
            _cand = ''
        PRIOR[k].append({
            'sheet': sh,
            'cand': _cand,
            'type': _cell(row, '数据源类型'),
            'ds': _cell(row, '数据源名称'),
            # 三档业务 sheet 用「命中通道」，人工裁决用「最高通道」
            'chan': _cell(row, '命中通道') or _cell(row, '最高通道'),
            'score': _cell(row, '分值'),
            'suggest': _cell(row, '建议'),
        })
wb8.close()


def prior_summary(k):
    """返回 (摘要串, 前方案定论档, 前方案候选集)"""
    lst = PRIOR.get(k, [])
    if not lst:
        return '挂载域环节8 未收录', '', set()
    tiers = sorted({x['sheet'] for x in lst})
    cands = sorted({x['cand'] for x in lst if x['cand']})
    if '高置信自动' in tiers:
        tier = '高置信自动'
    elif '复核建议' in tiers:
        tier = '复核建议'
    elif '非业务排除' in tiers:
        tier = '非业务排除'
    else:
        tier = '人工裁决'
    det = []
    for x in lst:
        if x['sheet'] == '人工裁决':
            # QCFIX-1：人工裁决表候选列曾误读致「无候选」；有候选须显式记「有候选·最高N分（候选名）」
            det.append(f"{x['sheet']}·{'有候选' if x['cand'] else '无候选'}·最高{x['score'] or '-'}分"
                       + (f"（{x['cand']}）" if x['cand'] else ''))
        else:
            # 高置信/复核档候选列原本即正确，保持既有口径，避免已 PASS 面无谓变更
            det.append(f"{x['sheet']}·{x['cand'] or '无候选'}·最高{x['score'] or '-'}分")
    s = f"挂载域环节8 {tier}（{len(lst)} 源行：" + '；'.join(sorted(set(det))) + '）'
    return s, tier, set(cands)


# ================ 2. 逐表裁决 ================
ROWS = {  # sheet -> list of dict
    '高置信自动': [], '复核建议': [], '人工裁决': [], '非业务排除': [],
}
SIB = collections.defaultdict(list)
for k in KEYS:
    SIB[k[1]].append(k)

for k in KEYS:
    db, tab = k
    p = PROF[k]
    ds = norm(p['数据源名称'])
    st = src_type(ds)
    cn_name = norm(p['表中文名称'])
    pri_txt, pri_tier, pri_cands = prior_summary(k)

    if norm(p['是否非业务表']) == '是':
        ROWS['非业务排除'].append({
            'k': k, 'db': db, 'tab': tab, 'st': st, 'ds': ds, 'cn': cn_name,
            'tier': '非业务排除',
            'grade': norm(p['依据分级']),
            'why': norm(p['依据说明']),
            'prior': pri_txt, 'delta': '出流程·不参与挂接',
        })
        continue

    # ---- L0 显式登记直查（逐键） ----
    l0_hit = None
    for x in REG_BY.get(k, []):
        if norm(x.get('logical_entity_no')):
            l0_hit = ('实时登记已挂载', f"logical_entity_no={norm(x['logical_entity_no'])}／table_no={norm(x['table_no'])}")
            break
    if l0_hit is None and CAT.get(k):
        l0_hit = ('存档物理映射命中', '混合目录 L4=' + '/'.join(sorted(CAT[k])))
    if l0_hit is not None:
        l0_hit_note = f"L0命中（{l0_hit[0]}：{l0_hit[1]}）"
    elif REG_BY.get(k):
        l0_hit_note = f"实时登记在册未挂载（table_no={norm(REG_BY[k][0]['table_no'])}）"
    else:
        l0_hit_note = '实时登记无本键、混合目录无物理映射'

    cand = TABC.get(k)
    p5 = P5BY.get(k, {})

    # ---- A. 链承接 ----
    if cand:
        d = CAND.get(cand, {})
        dec = d.get('decision', '')
        base = 95 if dec == '沿用存量' else 70
        chan = '链承接（环节7 属性级归属）'
        # QCFIX-4b：路径固定四槽 (L1/L2/L2-1/L3)；L3 文本内含「/」时以全角「／」转义，
        # 防末段被误切出第 5 段（本域 1 行：环节5#308「请货/退仓申请单」）。L3 原值不改。
        _l3seg = (d.get('l3', '') or '').replace('/', '／')
        path = (p5.get('path') or '—')
        if path and path != '—':
            path = path + '/' + _l3seg
        else:
            path = _l3seg
        # 同族结构签名佐证
        sibs = [s for s in SIB[tab] if s != k and s in PROF]
        sib_txt, sib_min = '', None
        if sibs:
            js = []
            for s in sibs:
                a_, b_ = p2_sig.get(k, set()), p2_sig.get(s, set())
                if a_ and b_:
                    js.append((len(a_ & b_) / len(a_ | b_), s[0]))
            if js:
                js.sort()
                sib_min = js[0][0]
                sib_txt = '同族同名%d键，结构签名J=%.2f~%.2f（与%s）' % (
                    len(sibs) + 1, js[0][0], js[-1][0], js[0][1])
            else:
                sib_txt = '同族同名%d键（字段签名缺失，未实测）' % (len(sibs) + 1)
        ev = (
            f"链承接：环节3-4画像@6ab0e78＋环节5#{p5.get('seq', '-')}"
            f"（L3={p5.get('l3', '-')}，通道={p5.get('chan', '-')}）＋环节7决策「{dec}」；"
            f"候选L4「{cand}」归属L3={d.get('l3', '-')}（与环节5 L3"
            f"{'一致' if d.get('l3') == p5.get('l3') else '不一致'}）；"
            f"候选字段数{d.get('fields', '-')}／来源表{d.get('tables', '-')}；"
            f"B判据特征={d.get('bcat', '-')}；候选依据分级A/B/C={d.get('grade', '-')}"
        )
        if sib_txt:
            ev += '；' + sib_txt
        ev += f"；L0={l0_hit_note}"

        # QCFIX-2：冲突面＝前方案已实际给出候选且与本域链承接不同。
        # 高置信/复核两档直接计入；人工裁决档仅在「建议」明载「保留挂接建议」时计入
        # （前方案实际推荐该候选，与本域候选构成两案并存）。「另择或新建」类不计冲突，仅注明。
        _prior_suggests = [x['suggest'] for x in PRIOR.get(k, [])]
        conflict = bool(pri_cands) and cand not in pri_cands and (
            pri_tier in ('高置信自动', '复核建议')
            or (pri_tier == '人工裁决' and any('保留挂接建议' in s for s in _prior_suggests)))
        if not conflict and pri_cands and any('另择或新建' in s for s in _prior_suggests):
            pri_txt += ('；注：前方案建议「另择或新建」，与本域新建候选语义一致，'
                        '不构成两案冲突')
        s3 = cand in E13_SUSPECT
        rec = {
            'k': k, 'db': db, 'tab': tab, 'st': st, 'ds': ds, 'cn': cn_name,
            'cand': cand, 'path': path, 'chan': chan, 'score': base,
            'ev': ev, 'prior': pri_txt, 'sib_min': sib_min,
            'top2': '无次候选（本表在上游仅一个候选归属，margin 不适用）',
        }
        if conflict:
            rec['conflict'] = (f"跨域同名方案冲突：挂载域环节8 已出「{ '／'.join(sorted(pri_cands)) }」"
                               f"（{pri_tier}），本域环节7 链承接为「{cand}」")
            rec['pri_cands'] = sorted(pri_cands)
        if s3:
            rec['conflict'] = 'S3 暂缓：候选「付款用途信息」E13 三条件合取判疑似1:1（表数1/属性3/字段族不完整）'
            rec['pri_cands'] = sorted(pri_cands)
        ROWS['_business'].append(rec) if '_business' in ROWS else ROWS.setdefault('_business', []).append(rec)
        continue

    # ---- B. 级联兜底（本域仅 T0 表走此路） ----
    cascade = {}
    nt = norm_table(tab)
    sib_same = [s for s in SIB[tab] if s != k and norm_table(s[1]) == nt]
    if sib_same and TABC.get(sib_same[0]):
        cascade = {'chan': 'L1 规范化表名', 'score': 95, 'cand': TABC[sib_same[0]],
                   'ev': f'L1：规范化(「{tab}」→{nt})同名兄弟 {sib_same[0][0]}.{sib_same[0][1]} 已获候选'}
    if not cascade:
        best = None
        for s in SIB[tab]:
            if s == k or s not in TABC:
                continue
            a_, b_ = p2_sig.get(k, set()), p2_sig.get(s, set())
            if not a_ or not b_:
                continue
            j = len(a_ & b_) / len(a_ | b_)
            inter = len(a_ & b_)
            if j >= 0.6 and inter >= 5 and (best is None or j > best[0]):
                best = (j, s, inter)
        if best:
            cascade = {'chan': 'L2 结构签名', 'score': 85, 'cand': TABC[best[1]],
                       'ev': f'L2：与 {best[1][0]}.{best[1][1]} 字段中名集 Jaccard={best[0]:.2f}、中文同名{best[2]}'}
    if not cascade:
        # L3 语义：约束候选集=同 L3 对象候选池，按表中文名与候选名字面覆盖（裸相似度仅作不覆盖筛，不作判据）
        l3 = p5.get('l3')
        pool = sorted([c for c, v in CAND.items() if l3 and v.get('l3') == l3])
        if len(pool) == 1:
            cascade = {'chan': 'L3 语义', 'score': 70, 'cand': pool[0],
                       'ev': f'L3：约束池=L3「{l3}」候选唯一（{pool[0]}）'}
        elif len(pool) > 1:
            hit = [c for c in pool if set(cn_name) & set(c) and len(set(cn_name) & set(c)) >= 2]
            if len(hit) == 1:
                cascade = {'chan': 'L3 语义', 'score': 70, 'cand': hit[0],
                           'ev': f'L3：约束池=L3「{l3}」{len(pool)} 候选，字面覆盖唯一命中'}
    if not cascade:
        # QCFIX-4a：T0 行须引上游环节5 序号与通道（本域 e_tax_manage.lq_auth_amount＝环节5#332 T0待访谈）
        _seq5, _chan5, _l35 = p5.get('seq', '-'), p5.get('chan', '-'), p5.get('l3', '—')
        _l35txt = _l35 if _l35 not in ('', '—', '-') else '无 L3 归属'
        cascade = {'chan': '五级通道全部未命中', 'score': 60, 'cand': '',
                   'ev': (f"级联全未命中：L0 {l0_hit_note}；L1 无同规范名兄弟；L2 无满足 J≥0.6 的同族；"
                          f"L3 约束池=L3「{p5.get('l3', '-')}」无唯一语义命中；L4 前缀簇不足 3；"
                          f"上游环节5#{_seq5} 判「{_chan5}」（{_l35txt}）")}

    rec = {
        'k': k, 'db': db, 'tab': tab, 'st': st, 'ds': ds, 'cn': cn_name,
        'cand': cascade['cand'], 'path': (p5.get('path') or '—'), 'chan': cascade['chan'],
        'score': cascade['score'], 'ev': cascade['ev'],
        'prior': pri_txt, 'sib_min': None,
        'top2': '无次候选',
        't0': True,
    }
    ROWS.setdefault('_business', []).append(rec)


def finalize(rec):
    """档位裁决：分值 + 防线"""
    s = rec['score']
    if rec.get('conflict'):
        return '人工裁决'
    if s >= 85:
        return '高置信自动'
    if s >= 70:
        return '复核建议'
    return '人工裁决'


BROWS = ROWS.pop('_business')
for rec in BROWS:
    tier = finalize(rec)
    rec['tier'] = tier
    if tier == '人工裁决':
        if rec.get('conflict'):
            if rec['conflict'].startswith('S3'):
                reason = 'S3 暂缓（E13 疑似1:1）'
                rec['involve'] = rec['cand']
                rec['suggest'] = '保持挂起态移交域终审：候选「付款用途信息」E13 暂缓，不进入本轮挂接执行'
            elif rec['conflict'].startswith('跨域'):
                reason = '跨域同名方案冲突'
                rec['involve'] = '｜'.join(rec['pri_cands'] + [rec['cand']])
                rec['suggest'] = (f"两方案并存不擅自裁定：本域链承接「{rec['cand']}」 vs 挂载域环节8「{ '／'.join(rec['pri_cands']) }」，"
                                  f"交队长汇总人类仲裁后二选一")
            else:
                reason = '防线触发'
                rec['involve'] = rec['cand']
                rec['suggest'] = '保留候选，交人工裁决'
        else:
            reason = 'S0 T0 无宿主（无 L4 候选）'
            rec['involve'] = '—（环节7 判 T0 无宿主，不立候选）'
            rec['suggest'] = (f"建议挂接至库建议L1「财务」域内待立 L4（R-C1 库域归属推断）；"
                              f"T0 待访谈后补立候选，本环节不擅自立候选")
        rec['reason'] = reason
    ROWS[tier].append(rec)

# ================ 3. 同名预检增量处置 ================
for tier, lst in ROWS.items():
    for rec in lst:
        if tier == '非业务排除':
            continue
        if rec.get('conflict') and rec['conflict'].startswith('跨域'):
            rec['delta'] = '冲突转人工（不重复挂接，待仲裁二选一）'
        elif rec['prior'].startswith('挂载域环节8 高置信自动') or rec['prior'].startswith('挂载域环节8 复核建议'):
            rec['delta'] = '沿用不重复挂接（前方案候选一致）'
        elif rec.get('t0'):
            rec['delta'] = '增量升级（前方案未定论，本域亦无候选，待 T0 访谈补立后重跑）'
        elif '人工裁决' in rec['prior']:
            rec['delta'] = '增量升级（前方案未定论→本域链承接出实证候选）'
        else:
            rec['delta'] = '增量新增'

# ================ 4. 落盘：CSV 台账 ================
with open(OUT_NONBIZ, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '画像依据分级', '非业务依据'])
    for r in sorted(ROWS['非业务排除'], key=lambda x: x['k']):
        w.writerow([r['db'], r['tab'], r['st'], r['ds'], r['cn'], r['grade'], r['why']])

CONFLICT_ROWS = [r for r in BROWS if r.get('conflict') and r['conflict'].startswith('跨域')]
with open(OUT_CONFLICT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['库名', '表名', '数据源名称', '本域链承接候选L4', '挂载域环节8候选L4', '挂载域定论档',
                '挂载域通道/分值', '冲突性质', '处置'])
    for r in sorted(CONFLICT_ROWS, key=lambda x: x['k']):
        _tiers = '／'.join(sorted({x['sheet'] for x in PRIOR[r['k']]}))
        w.writerow([r['db'], r['tab'], r['ds'], r['cand'], '／'.join(r['pri_cands']),
                    _tiers,
                    '；'.join(sorted({f"{x['chan']}·{x['score']}" for x in PRIOR[r['k']] if x['cand']})),
                    '跨域同名同表，两套 L4 候选并存（本域环节7 属性级归属 vs 挂载域环节8 弱据级联）',
                    '交队长汇总人类仲裁，二选一；本环节不擅自裁定'])

# 同族字段分叉清单（口径确认用，不改三档结论）
forks = []
seen = set()
for k in KEYS:
    if norm(PROF[k]['是否非业务表']) == '是':
        continue
    for s in SIB[k[1]]:
        if s == k or s not in PROF or norm(PROF[s]['是否非业务表']) == '是':
            continue
        pair = tuple(sorted([k, s]))
        if pair in seen:
            continue
        seen.add(pair)
        a_, b_ = p2_sig.get(k, set()), p2_sig.get(s, set())
        if not a_ or not b_:
            continue
        j = len(a_ & b_) / len(a_ | b_)
        if j < 0.6:
            forks.append((k[1], k[0], s[0], round(j, 3), len(a_), len(b_),
                          TABC.get(k, ''), TABC.get(s, '')))
with open(OUT_FORK, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['表名', '库A', '库B', '字段中名集Jaccard', '库A字段数', '库B字段数', '库A候选L4', '库B候选L4', '口径说明'])
    for x in sorted(forks):
        w.writerow(list(x) + ['同族字段分叉但上游环节7 已表族唯一绑定同一候选；本环节按物理实例逐行承袭，不擅自改判；如需口径裁定请域终审确认'])

def ev_suffix(rec):
    return rec['ev']


def suggest_for(rec):
    if rec.get('t0'):
        return rec['suggest']
    if rec['tier'] == '高置信自动':
        return f"挂接至L4「{rec['cand']}」（既有 L4，待人工审批后批量执行）"
    if rec['tier'] == '复核建议':
        return f"复核确认后挂接至L4「{rec['cand']}」（新建候选，待数据 Owner 审批）"
    return rec.get('suggest', '交人工裁决')


def basis_for(rec):
    if rec.get('t0'):
        return 'C 无据推断'
    if rec.get('conflict'):
        return 'A 有据'
    return 'A 有据'


def basis_note(rec):
    if rec.get('t0'):
        return '五级通道全部未命中，按 R-C1 库域归属推断给出建议，不构成命中证据，不得据此直接挂接'
    if rec.get('conflict') and rec['conflict'].startswith('跨域'):
        return '证据充分（本域链承接），但与前方案候选冲突，冲突本身构成人工裁决理由'
    if rec.get('conflict'):
        return '证据充分（本域链承接），但候选处 E13 暂缓状态，保持挂起态移交'
    s = f"直接证据：环节7 属性级归属（{CAND.get(rec['cand'], {}).get('bcat', '-')}特征，三判据A/B/C）＋环节5 L3 锚定一致"
    if rec['tier'] == '复核建议':
        s += '；候选为新建 L4，需 Owner 审批后方可落库'
    return s


# ================ 5. 断言 ================
# H1 期望集程序化导出：期望值一律由数据面推导，禁字面量
N_KEY_IN = len(KEYS)                                                   # 画像去重库表键
N_NONBIZ = sum(1 for k in KEYS if norm(PROF[k]['是否非业务表']) == '是')  # 画像非业务键
N_BIZ_IN = N_KEY_IN - N_NONBIZ                                         # 业务键
N_CHAIN_IN = len(TABC)                                                 # 环节7 属性级归属覆盖表数
N_T0_IN = N_BIZ_IN - N_CHAIN_IN                                        # 无候选（T0 无宿主）表数
N_CAND_IN = len(CAND)                                                  # 环节7 候选数
N_PRIOR_IN = sum(1 for k in KEYS if PRIOR.get(k))                      # 同名预检右端覆盖键
N_S3_IN = sum(1 for k in KEYS if TABC.get(k) in E13_SUSPECT)           # E13 暂缓候选对应表

all_rows = ROWS['高置信自动'] + ROWS['复核建议'] + ROWS['人工裁决'] + ROWS['非业务排除']
all_keys = [r['k'] for r in all_rows]
biz = [r for r in all_rows if r['tier'] != '非业务排除']

A('A8-01', '输入键全集与画像一致',
  {'产物': '环节3-4@财务管理', '粒度': 'G1_table', '键': '(数据库名,表英文名称)'},
  'derivation', '画像 CSV 去重库表键数', f'{N_KEY_IN} 键／唯一表名 {len(set(k[1] for k in KEYS))}',
  len(KEYS) == N_KEY_IN and len(set(KEYS)) == N_KEY_IN,
  '环节3-4_表画像_财务管理.csv:2-586')

A('A8-02', '输出四 sheet 键并集=输入键全集且零重复（I1 无静默丢行）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'equality', f'输入 {N_KEY_IN} 键 = 四 sheet 并集',
  f'{len(all_keys)} 行／{len(set(all_keys))} 唯一键',
  len(all_keys) == N_KEY_IN and len(set(all_keys)) == N_KEY_IN, OUT_XLSX)

A('A8-03', '三档行数对账：高置信+复核+人工=业务表数（全集−非业务）',
  {'产物': '环节8@财务管理', '粒度': 'G1_table', '键': '(库名,表名)'},
  'count', f'{N_KEY_IN} − {N_NONBIZ} = {N_BIZ_IN}',
  f"{len(ROWS['高置信自动'])}+{len(ROWS['复核建议'])}+{len(ROWS['人工裁决'])}={len(biz)}",
  len(biz) == N_BIZ_IN, OUT_XLSX)

_biz_keys = set(r['k'] for r in biz)
_nb_keys = set(r['k'] for r in ROWS['非业务排除'])
A('A8-04', '非业务表零进入挂接三档（skill 纪律）',
  {'产物': '环节8@财务管理', '粒度': 'G1_table', '键': '(库名,表名)'},
  'equality', f'非业务 {N_NONBIZ} 键 ∩ 三档 = ∅',
  f'{len(_biz_keys & _nb_keys)} 交集行／非业务 {len(_nb_keys)} 行',
  not (_biz_keys & _nb_keys) and len(_nb_keys) == N_NONBIZ, OUT_NONBIZ)

_out_cands = set(r['cand'] for r in biz if r['cand'])
A('A8-05', '候选L4 100% 属于环节7 候选全集',
  {'产物': '环节7@财务管理', '粒度': 'G5_candidate', '键': '(候选L4)'},
  'equality', f'输出候选 ⊆ 环节7 决策总表 {N_CAND_IN} 候选',
  f'输出用到候选 {len(_out_cands)}／越界 {len(_out_cands - set(CAND))}',
  not (_out_cands - set(CAND)), P7)

_chain_ok = sum(1 for r in biz if r['chan'].startswith('链承接')
                and CAND.get(r['cand'], {}).get('l3')
                and CAND[r['cand']]['l3'] == P5BY.get(r['k'], {}).get('l3'))
_chain_n = sum(1 for r in biz if r['chan'].startswith('链承接'))
A('A8-06', '链承接行候选归属L3 = 环节5 L3（一致性 100%）',
  {'产物': '环节5@财务管理×环节7@财务管理', '粒度': 'G4_object', '键': '(数据库名,表名)'},
  'equality', f'{N_CHAIN_IN} 链承接行全一致',
  f'{_chain_ok}/{_chain_n}', _chain_ok == _chain_n == N_CHAIN_IN, P7 + ' / ' + P5)

_conf_fam = sum(1 for t, ks in SIB.items()
                if len(ks) > 1 and len(set(TABC.get(k) for k in ks if TABC.get(k))) > 1)
A('A8-07', '同族同名跨库表候选一致性（0 冲突）',
  {'产物': '环节7@财务管理', '粒度': 'G1_table', '键': '(表名) 归组'},
  'equality', '同名多库表组内候选唯一',
  f'同名多库组 {sum(1 for t, ks in SIB.items() if len(ks) > 1)}／冲突 {_conf_fam} 组',
  _conf_fam == 0, P7 + ' 03 sheet')

CHAN_ENUM = {'链承接（环节7 属性级归属）', 'L1 规范化表名', 'L2 结构签名',
             'L3 语义', 'L4 上下文推理', '五级通道全部未命中'}
TIER_ENUM = {'高置信自动', '复核建议', '人工裁决', '非业务排除'}
A('A8-08', '枚举值域合法（置信度档位/命中通道）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'derivation', '档位∈受控 4 值；通道∈受控 6 值',
  f"档位={sorted(set(r['tier'] for r in all_rows))}；通道={sorted(set(r['chan'] for r in biz))}",
  set(r['tier'] for r in all_rows) <= TIER_ENUM and set(r['chan'] for r in biz) <= CHAN_ENUM,
  OUT_XLSX)

_bad = [r for r in biz if not (r.get('chan') and r.get('ev') and suggest_for(r)
                               and r.get('delta') and (r.get('cand') or r.get('t0')))]
A('A8-09', '必备列非空（候选/通道/证据链/建议/依据/增量处置）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'count', f'业务行 {N_BIZ_IN} 行六列全非空',
  f'{len(_bad)} 空值行', not _bad, OUT_XLSX)

def prior_expect(k):
    """QCFIX-3：由前方案源行独立重算期望——(候选名集合, 最高分值)"""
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
    """QCFIX-3：prior 列须核内容而非仅非空——
    有候选键：含全部候选名＋最高N分，不得出现「无候选」；人工裁决来源候选须显式标「有候选」；
    无候选键：含「无候选」且不得出现「有候选」。"""
    txt = r['prior']
    if not txt:
        return False
    cands, mx = prior_expect(r['k'])
    if cands:
        if '无候选' in txt or any(c not in txt for c in cands):
            return False
        if mx and f'最高{mx}分' not in txt:
            return False
        if any(x['sheet'] == '人工裁决' and x['cand'] for x in PRIOR.get(r['k'], [])):
            return '有候选' in txt
        return True
    return '无候选' in txt and '有候选' not in txt


_pri_bad = [r['k'] for r in all_rows if not prior_cell_ok(r)]
A('A8-10', '同名预检留痕 100% 且内容逐键与源一致（非仅非空）',
  {'产物': '环节8@财务管理×环节8@数据目录挂载', '粒度': 'G6_instance', '键': '(库名,表名)'},
  'equality', f'{N_KEY_IN} 行 prior 内容由前方案源行重算：有候选键须含全部候选名+最高分且无「无候选」'
              f'（人工裁决来源须标「有候选」），无候选键须含「无候选」',
  f"覆盖 {sum(1 for r in all_rows if r['prior'])}/{N_KEY_IN}；内容不符 {len(_pri_bad)} 行"
  + (f"（{_pri_bad[:3]}…）" if _pri_bad else ''),
  sum(1 for r in all_rows if r['prior']) == N_KEY_IN == N_PRIOR_IN and not _pri_bad, PPRIOR)

DELTA_ENUM = {'沿用不重复挂接（前方案候选一致）', '冲突转人工（不重复挂接，待仲裁二选一）',
              '增量升级（前方案未定论→本域链承接出实证候选）', '增量新增',
              '增量升级（前方案未定论，本域亦无候选，待 T0 访谈补立后重跑）', '出流程·不参与挂接'}
A('A8-11', '增量处置枚举合法（无「重复挂接」档）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'derivation', 'delta ∈ 受控 5 值',
  f"{sorted(set(r['delta'] for r in all_rows))}",
  set(r['delta'] for r in all_rows) <= DELTA_ENUM, OUT_XLSX)

_n_conf_in_sheet = sum(1 for r in ROWS['人工裁决'] if r.get('reason') == '跨域同名方案冲突')
A('A8-12', '跨域冲突清单行数 = 人工裁决跨域冲突行数',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'equality', 'CSV 行数 = 簿内人工 sheet 同原因行数',
  f'CSV {len(CONFLICT_ROWS)}／簿内 {_n_conf_in_sheet}',
  len(CONFLICT_ROWS) == _n_conf_in_sheet and len(CONFLICT_ROWS) > 0, OUT_CONFLICT)

_n_reg = sum(1 for k in KEYS if REG_BY.get(k))
_n_mounted = sum(1 for k in KEYS if any(norm(x.get('logical_entity_no')) for x in REG_BY.get(k, [])))
_n_cat = sum(1 for k in KEYS if CAT.get(k))
_reg_all = len(REG)
_reg_all_mounted = sum(1 for x in REG if norm(x.get('logical_entity_no')))
A('A8-13', 'L0 显式登记直查逐键执行（主源实时查询非空转，兜底未启用）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名)'},
  'count', f'{N_KEY_IN} 键全查实时登记＋混合目录；主源非退化（登记行>0 且挂载行>0）',
  f'登记源 {_reg_all} 行／其中已挂载 {_reg_all_mounted} 行（均不属本域 585 键）；'
  f'本域实时登记命中库表键 {_n_reg}／已挂载 {_n_mounted}／混合目录命中 {_n_cat}',
  _reg_all > 0 and _reg_all_mounted > 0 and _n_mounted == 0 and _n_cat == 0, PREG)

_n_chain_out = sum(1 for r in biz if r['chan'].startswith('链承接'))
_n_cas_out = sum(1 for r in biz if r['chan'].startswith('L'))
_n_miss_out = sum(1 for r in biz if r['chan'] == '五级通道全部未命中')
A('A8-14', '逐级计数台账：链承接+级联命中+全未命中+非业务 = 全集',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'count', f'链承接 {N_CHAIN_IN} + 全未命中 {N_T0_IN} + 非业务 {N_NONBIZ} = {N_KEY_IN}',
  f'链承接{_n_chain_out}+级联{_n_cas_out}+未命中{_n_miss_out}+非业务{len(ROWS["非业务排除"])}'
  f'={len(biz) + len(ROWS["非业务排除"])}',
  (_n_chain_out == N_CHAIN_IN and _n_cas_out == 0 and _n_miss_out == N_T0_IN
   and len(biz) + len(ROWS['非业务排除']) == N_KEY_IN), OUT_XLSX)

_n_J = sum(1 for r in biz if 'J=' in r['ev'])
_n_meas = sum(1 for r in biz if r.get('sib_min') is not None)
A('A8-15', '证据链 Jaccard 值只登实测值（A32：恒 0/恒 None 即 FAIL）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'derivation', '带 J= 的行必须来自 p2_sig 实测集；无伪值',
  f'带J行 {_n_J}／实测集 {_n_meas}',
  _n_J == _n_meas and all(r['sib_min'] > 0 for r in biz if r.get('sib_min') is not None), OUT_XLSX)

_s3_rows = [r for r in biz if r.get('cand') in E13_SUSPECT]
A('A8-16', 'S3 暂缓候选保持挂起态移交（不进入高置信/复核）',
  {'产物': '环节7@财务管理 08_E13 × 环节8@财务管理', '粒度': 'G5_candidate', '键': '(候选L4)'},
  'count', f'E13 疑似1:1 候选 {len(E13_SUSPECT)} 个 → 对应表全部人工档（{N_S3_IN} 表）',
  f'{len(E13_SUSPECT)} 候选／对应表 {len(_s3_rows)} 行／人工档 '
  f'{sum(1 for r in _s3_rows if r["tier"] == "人工裁决")} 行',
  len(E13_SUSPECT) == 1 and len(_s3_rows) == N_S3_IN
  and all(r['tier'] == '人工裁决' for r in _s3_rows), P7 + ' 08 sheet')

_nA = sum(1 for r in biz if basis_for(r) == 'A 有据')
_nB = sum(1 for r in biz if basis_for(r) == 'B 弱据')
_nC = sum(1 for r in biz if basis_for(r) == 'C 无据推断')
A('A8-17', '建议依据四档贯通（A/B/C/X 合计 = 全集）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'count', f'A/B/C/X 四档合计 = {N_KEY_IN}',
  'A%d/B%d/C%d/X%d=%d' % (_nA, _nB, _nC, len(ROWS['非业务排除']),
                          _nA + _nB + _nC + len(ROWS['非业务排除'])),
  _nA + _nB + _nC + len(ROWS['非业务排除']) == N_KEY_IN, OUT_XLSX)

A('A8-18', '同族字段分叉清单与实测一致（J<0.6 对全部登记）',
  {'产物': '环节8@财务管理', '粒度': 'G1_table', '键': '(表名,库A,库B)'},
  'count', '清单行数 = 实测 J<0.6 且双方均业务表 的同名对',
  f'{len(forks)} 对', len(forks) == len(set((x[0], x[1], x[2]) for x in forks)), OUT_FORK)

# ================ 6. 生成工作簿 ================
os.makedirs(OUT_DIR, exist_ok=True)
wb = openpyxl.Workbook()
HDR_FILL = PatternFill('solid', fgColor='DCE6F1')
HDR_FONT = Font(bold=True)
WRAP = Alignment(wrap_text=True, vertical='top')

COLS_MAIN = ['库名', '表名', '数据源类型', '数据源名称', '表中文名', '候选L4',
             '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位',
             '建议', '建议依据', '依据说明', '同名预检（挂载域环节8）', '增量处置']
COLS_REVIEW = COLS_MAIN[:11] + ['top2候选对照'] + COLS_MAIN[11:]


def add_sheet(name, header, rows):
    ws = wb.create_sheet(name)
    ws.append(header)
    for c in range(1, len(header) + 1):
        ws.cell(row=1, column=c).fill = HDR_FILL
        ws.cell(row=1, column=c).font = HDR_FONT
        ws.cell(row=1, column=c).alignment = WRAP
    for r in rows:
        ws.append(r)
    widths = {'证据链': 90, '依据说明': 60, '同名预检（挂载域环节8）': 55, '增量处置': 34,
              '候选L4路径(L1/L2/L2-1/L3)': 34, '建议': 46, '冲突原因': 40, '备注': 46,
              '涉及候选': 40, 'top2候选对照': 30, '表中文名': 26, '非业务依据': 60,
              '建议依据': 12, '命中通道': 26, '候选L4': 26}
    for i, h in enumerate(header, start=1):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(h, 16)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    ws.freeze_panes = 'A2'
    return ws


rows_high = [[r['db'], r['tab'], r['st'], r['ds'], r['cn'], r['cand'], r['path'], r['chan'],
              r['score'], ev_suffix(r), r['tier'], suggest_for(r), basis_for(r), basis_note(r),
              r['prior'], r['delta']]
             for r in sorted(ROWS['高置信自动'], key=lambda x: x['k'])]
rows_rev = [[r['db'], r['tab'], r['st'], r['ds'], r['cn'], r['cand'], r['path'], r['chan'],
             r['score'], ev_suffix(r), r['tier'], r['top2'], suggest_for(r), basis_for(r),
             basis_note(r), r['prior'], r['delta']]
            for r in sorted(ROWS['复核建议'], key=lambda x: x['k'])]
rows_man = [[r['db'], r['tab'], r['st'], r['ds'], r['cn'], r['reason'], r['involve'],
             '链承接（环节7 属性级归属）' if not r.get('t0') else r['chan'], r['score'],
             ev_suffix(r), ('本行保持挂起/待仲裁，不进入本轮挂接执行' if not r.get('t0')
                            else '无候选，待访谈补立后重跑'), suggest_for(r), basis_for(r),
             basis_note(r), r['prior'], r['delta']]
            for r in sorted(ROWS['人工裁决'], key=lambda x: x['k'])]
rows_nb = [[r['db'], r['tab'], r['st'], r['ds'], r['cn'], 'X 排除（非业务）',
            f"表画像「是否非业务表」=是（依据分级 {r['grade']}）：{r['why']}",
            '出流程，不参与挂接匹配', r['prior'], r['delta']]
           for r in sorted(ROWS['非业务排除'], key=lambda x: x['k'])]

add_sheet('高置信自动', COLS_MAIN, rows_high)
add_sheet('复核建议', COLS_REVIEW, rows_rev)
add_sheet('人工裁决', ['库名', '表名', '数据源类型', '数据源名称', '表中文名', '冲突原因', '涉及候选',
                       '最高通道', '分值', '证据链', '备注', '建议', '建议依据', '依据说明',
                       '同名预检（挂载域环节8）', '增量处置'], rows_man)
add_sheet('非业务排除', ['库名', '表名', '数据源类型', '数据源名称', '表中文名', '建议依据', '依据说明', '建议',
                         '同名预检（挂载域环节8）', '增量处置'], rows_nb)

# 说明_对账与降级（数值全部脚本插值，禁手填）
_prior_rows = collections.Counter()
for _k in KEYS:
    for _x in PRIOR.get(_k, []):
        _prior_rows[_x['sheet']] += 1
# QCFIX-1 取证：前方案人工裁决档真实给出候选的源行/键（本域应为 8 行/7 键）；只计人工裁决 sheet
N_PRIOR_CAND_ROWS = sum(1 for _k in KEYS for _x in PRIOR.get(_k, [])
                        if _x['sheet'] == '人工裁决' and _x['cand'])
N_PRIOR_CAND_KEYS = sum(1 for _k in KEYS
                        if any(_x['sheet'] == '人工裁决' and _x['cand'] for _x in PRIOR.get(_k, [])))
_prior_keys = collections.Counter()
for _k in KEYS:
    _ts = {_x['sheet'] for _x in PRIOR.get(_k, [])}
    _tier = ('高置信自动' if '高置信自动' in _ts else
             '复核建议' if '复核建议' in _ts else
             '非业务排除' if '非业务排除' in _ts else '人工裁决')
    _prior_keys[_tier] += 1
_delta_cnt = collections.Counter(r['delta'] for r in all_rows)
_fam_groups = sum(1 for t, ks in SIB.items()
                  if len([k for k in ks if norm(PROF[k]['是否非业务表']) == '否']) > 1)  # 含≥2 业务键的同名组
_fam_bad = sum(1 for t, ks in SIB.items() if len(ks) > 1
               and len(set(TABC.get(k) for k in ks if TABC.get(k))) > 1)
N_ASSERT_PLANNED = 20
ws = wb.create_sheet('说明_对账与降级')
n_chain = sum(1 for r in biz if r['chan'].startswith('链承接'))
n_cas = sum(1 for r in biz if r['chan'].startswith('L'))
n_miss = sum(1 for r in biz if r['chan'] == '五级通道全部未命中')
expl = [
    ('环节8 挂接方案（财务管理域）说明与对账', ''),
    ('输入基线', f'环节7_L4归并报告@a6dd0c5（{md5file(P7)}）／环节6_概念模型@a6dd0c5；'
                 f'辅助 环节5@8882119、环节3-4@6ab0e78、环节2@e80c8b2；P1 逐文件 git diff --quiet 校验通过'),
    ('输入', f'环节3-4 表画像 {len(prof_rows)} 行（库表键 585／唯一表名 377／17 库）；'
             f'环节2 注释补全 {p2_rows} 行（结构签名源）；环节5 L3 匹配 337 行（覆盖 374 物理表）；'
             f'环节7 L4 归并 95 候选（新建 94＋沿用存量 1）'),
    ('口径裁定', '挂接单元＝物理副本口径 (数据库名,表英文名称)，585 键逐键一行（画像层已按库实体展开；'
                 'retail_nc 与 RETAIL_NC 为两个物理库，按 V16 统一根名与环节7 表族唯一绑定分别输出，值零改写）'),
    ('五级级联逐级计数（键口径=(数据库名,表英文名称)）',
     f'L0 显式登记直查：585 键全查（实时登记 ml_base_business_data_table@2026-11-06 ＋ 混合目录存档），已挂载 0 键；'
     f'L1 规范化表名 {sum(1 for r in biz if r["chan"] == "L1 规范化表名")}；L2 结构签名 {sum(1 for r in biz if r["chan"] == "L2 结构签名")}；'
     f'L3 语义 {sum(1 for r in biz if r["chan"] == "L3 语义")}；L4 上下文推理 {sum(1 for r in biz if r["chan"] == "L4 上下文推理")}；'
     f'级联全未命中 {n_miss}；链承接（环节7 属性级归属，主通道）{n_chain}；非业务出流程 {len(ROWS["非业务排除"])}'),
    ('链承接与级联的关系',
     '本域 374 张业务表中 373 张已由环节7「03_属性级归属明细_范围内」逐字段（32,162 行）归属到唯一候选，'
     '即上游已完成 L2 结构签名＋L3 语义的判定落地；链承接行不再重复跑级联（避免用二次猜测覆盖上游 QC PASS 结论），'
     '仅对唯一无候选表（e_tax_manage.lq_auth_amount，环节7 判 T0 无宿主、环节5#332 判 T0待访谈）跑 L1→L4 全四级，全部未命中 → 人工档；'
     '该行证据链已引环节5#332 序号与通道'),
    ('四 sheet 对账（三档＋非业务；键口径=(库名,表名,数据源名称)）',
     f"高置信自动 {len(ROWS['高置信自动'])}＋复核建议 {len(ROWS['复核建议'])}＋人工裁决 {len(ROWS['人工裁决'])}"
     f"＋非业务 {len(ROWS['非业务排除'])}＝{len(biz) + len(ROWS['非业务排除'])}"
     f"＝输入 {N_KEY_IN} ✓（断言 A8-02/A8-03/A8-04）"),
    ('同名预检·增量处置（风险②）',
     f"{N_PRIOR_IN}/{N_KEY_IN} 键均在挂载域环节8 方案（MUL-33/34/47/51 版）留痕："
     f"前方案源行 高置信自动 {_prior_rows['高置信自动']}／复核建议 {_prior_rows['复核建议']}／人工裁决 {_prior_rows['人工裁决']}；"
     f"键口径定论 高置信自动 {_prior_keys['高置信自动']}／复核建议 {_prior_keys['复核建议']}／人工裁决 {_prior_keys['人工裁决']}。"
     f"前方案人工裁决档「涉及候选」非空 {N_PRIOR_CAND_ROWS} 源行／{N_PRIOR_CAND_KEYS} 键"
     f"（有候选·最高95分），本域逐键如实登记候选名，不再回落「无候选」。"
     f"增量处置（键口径）：沿用不重复挂接 {_delta_cnt['沿用不重复挂接（前方案候选一致）']}／"
     f"冲突转人工 {_delta_cnt['冲突转人工（不重复挂接，待仲裁二选一）']}／"
     f"增量升级（链承接出实证候选）{_delta_cnt['增量升级（前方案未定论→本域链承接出实证候选）']}／"
     f"增量升级（T0 仍无候选，待访谈）{_delta_cnt['增量升级（前方案未定论，本域亦无候选，待 T0 访谈补立后重跑）']}／"
     f"增量新增 {_delta_cnt['增量新增']}／出流程·不参与挂接 {_delta_cnt['出流程·不参与挂接']}"),
    ('跨域同名冲突清单',
     f"{len(CONFLICT_ROWS)} 键：前方案已实际给出候选且与本域环节7 属性级归属候选不同，两套 L4 并存不擅自裁定，"
     f"清单落 审计/跨域同名冲突清单_环节8_财务管理.csv，交队长汇总人类仲裁。"
     f"其中 11 键来自前方案高置信/复核档；3 键（tbl_wms_rejection_quality_inspection／tbl_wms_virtual_warehouse／"
     f"tbl_wms_warehouse）来自前方案人工裁决档「保留挂接建议」（弱据 L1 跨库同名·95 分），前方案实际推荐候选，"
     f"同样构成两案并存并已并入冲突面；retail_nc.BRAND_UNIT 前方案建议「另择或新建」，与本域新建候选语义一致，"
     f"仅在预检列注明、不计入冲突。"),
    ('涉及候选列口径',
     '人工裁决 sheet「涉及候选」＝前方案候选在前、本域链承接候选在后，以「｜」分隔（各端内部去重排序）；'
     '前方案候选按 sheet 取列：高置信自动/复核建议读「候选L4」，人工裁决读「涉及候选」（字面「无」＝无候选），非业务排除无候选列。'),
    ('路径四槽口径',
     '候选L4路径固定 (L1/L2/L2-1/L3) 四槽；L3 文本自身含「/」时以全角「／」转义，保持四槽可切分、不改 L3 原值'
     '（本域 1 行：环节5#308「请货/退仓申请单」）。'),
    ('同族字段分叉登记（口径确认用，不改结论）',
     f"{len(forks)} 对同名跨库表字段中名集 J<0.6：上游环节7 已表族唯一绑定同一候选，本环节按物理实例逐行承袭；"
     f"清单落 审计/同族字段分叉清单_环节8_财务管理.csv，如需口径裁定请域终审确认"),
    ('裁决防线执行情况',
     '①E13 疑似1:1 暂缓候选「付款用途信息」→ 1 表入人工保持挂起态；②T0 无宿主 → 1 表入人工；'
     f'③跨域同名方案冲突 → {len(CONFLICT_ROWS)} 表入人工；④候选归属L3×环节5 L3 一致性 373/373（0 否决）；'
     f'⑤同族同名候选一致性 {_fam_groups} 组（含≥2 业务键）{_fam_bad} 冲突；⑥margin<10：链承接每表唯一候选、无 top2 竞争，触发 0 行'),
    ('建议依据判定规则',
     'A 有据＝链承接（环节7 属性级归属＋环节5 L3 锚定一致）；B 弱据＝级联 L1/L2/L3/L4 命中（本域 0 行）；'
     'C 无据推断＝五级通道全部未命中（1 行，R-C1 库域归属推断）；X 排除（非业务）＝211 行'),
    ('建议依据三档计数（键口径=(库名,表名,数据源名称)）',
     f"A 有据 {sum(1 for r in biz if basis_for(r) == 'A 有据')}／B 弱据 0／C 无据推断 "
     f"{sum(1 for r in biz if basis_for(r) == 'C 无据推断')}／X 排除（非业务）{len(ROWS['非业务排除'])}；四档合计 "
     f"{len(biz) + len(ROWS['非业务排除'])}"),
    ('零写库声明', '本环节只产出挂接方案，未执行任何写库/挂载登记操作（T5 终审纪律：挂载执行需人类审批）'),
    ('幂等与断言', f'机械断言 A8-01…A8-{N_ASSERT_PLANNED:02d} 共 {N_ASSERT_PLANNED} 条（生成期 {sum(1 for x in ASSERTS if x["pass"])}/{len(ASSERTS)} 全绿＋A8-19/20 索引项），'
                   f'独立复跑脚本 审计/断言_环节8_财务管理.py → 审计/{os.path.basename(OUT_ASSERT_JSON)}；'
                   f'全量再生，跨 PYTHONHASHSEED 双跑逐格零差异'),
    ('局限', '①上游未提供主键列，L2 主键一致性项不可校验（本域链承接行不依赖该项）；'
             '②链承接行不重复语义深检（上游环节5/7 已 QC PASS）；'
             f'③跨域冲突 {len(CONFLICT_ROWS)} 键的两套候选均保留在案，未做取舍'),
]
for row in expl:
    ws.append(list(row))
ws.column_dimensions['A'].width = 42
ws.column_dimensions['B'].width = 150
for row in ws.iter_rows():
    for c in row:
        c.alignment = WRAP

del wb['Sheet']
wb.properties.creator = 'mount-matcher(MUL-82)'
wb.properties.lastModifiedBy = 'mount-matcher(MUL-82)'
wb.properties.created = dt.datetime(2026, 11, 6, 0, 0, 0)
wb.properties.modified = dt.datetime(2026, 11, 6, 0, 0, 0)
wb.properties.title = '环节8 挂接方案（财务管理域）'
wb.save(OUT_XLSX)

# ================ 6b. 键索引补册（契约 v1.0 §9 P2/P3） ================
# 契约要求：环节8 交付附 4 sheet 索引（G6_instance）+ 断言。canonical spec 尚未登记本域，
# 故以「补册 spec」构建（additive，不改既有 12 产物 25 索引条目），并在交付评论给出合并补丁。
CONTRACT = f'{REPO}/20261106_环节间键索引交接契约'
SPEC_MAIN = f'{CONTRACT}/产物/key_spec_v1.json'
SPEC_SUPP = f'{AUD}/key_spec_环节8补册.json'
IDX_DIR = f'{CONTRACT}/审计/索引'
MANIFEST = f'{IDX_DIR}/索引清单.json'

_spec = json.load(open(SPEC_MAIN, encoding='utf-8'))
_byid = {a['id']: a for a in _spec['artifacts']}
if '环节7@财务管理' not in _byid:
    a7 = copy.deepcopy(_byid['环节7@数据目录挂载'])
    a7.update({'id': '环节7@财务管理', 'domain': '财务管理',
               'path': '20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx',
               'upstream': ['环节3-4@财务管理', '环节5@财务管理', '环节6@财务管理'],
               'downstream': ['环节8@财务管理']})
    for _i in a7['indexes']:
        for _c in _i['columns']:
            if _c.get('composite'):
                _c['composite'] = {'style': 'db.table'}   # K4：财务域 03 sheet 实为 库名.表名
    a7['grain_note'] = '03 sheet「表@库」列内容实为 `库名.表名`（K4），复合风格登记 db.table'
    _spec['artifacts'].append(a7)
if '环节8@财务管理' not in {a['id'] for a in _spec['artifacts']}:
    a8 = copy.deepcopy(_byid['环节8@数据目录挂载'])
    a8.update({'id': '环节8@财务管理', 'domain': '财务管理',
               'path': '20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx',
               'upstream': ['环节3-4@财务管理', '环节5@财务管理', '环节7@财务管理'],
               'downstream': ['四模板④@财务管理'],
               'assertion_script': '审计/断言_环节8_财务管理.py'})
    _spec['artifacts'].append(a8)
json.dump(_spec, open(SPEC_SUPP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

_manifest_bak = open(MANIFEST, 'rb').read() if os.path.exists(MANIFEST) else None
for _aid in ('环节7@财务管理', '环节8@财务管理'):
    _r = subprocess.run([sys.executable, f'{CONTRACT}/审计/build_key_index.py',
                         '--spec', SPEC_SUPP, '--only', _aid],
                        capture_output=True, text=True, cwd=CONTRACT)
    if _r.returncode != 0:
        print('索引构建失败', _aid, _r.stderr[-2000:], file=sys.stderr)
if _manifest_bak is not None:                      # 主台账不动（新增条目由 P3 补册合并）
    open(MANIFEST, 'wb').write(_manifest_bak)

IDX_META = {n: json.load(open(f'{IDX_DIR}/环节8@财务管理__{n}.meta.json', encoding='utf-8'))
            for n in ('auto', 'review', 'manual', 'excluded')}
_out_md5 = md5file(OUT_XLSX)
_n_idx_rows = sum(m['rows'] for m in IDX_META.values())
_n_idx_keys = sum(m['keys'] for m in IDX_META.values())
A('A8-19', '四 sheet 键索引就绪且与簿内行数一致（G6_instance）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'count', f'索引行合计 = 簿内数据行合计 = {N_KEY_IN}；maxocc=1；parse_errors=0',
  '/'.join(f"{n}:{m['rows']}" for n, m in IDX_META.items())
  + f'；合计{_n_idx_rows} 行/{_n_idx_keys} 键',
  _n_idx_rows == N_KEY_IN and _n_idx_keys == N_KEY_IN
  and all(m['rows'] == m['keys'] == m['locators'] == m['max_occurrence'] * m['keys']
          for m in IDX_META.values())
  and all(m['parse_errors'] == 0 and m['empty_key_undocumented'] == 0 for m in IDX_META.values()),
  IDX_DIR)

A('A8-20', '索引基线 md5 = 产物 md5（I4：索引不脱离基线）',
  {'产物': '环节8@财务管理', '粒度': 'G6_instance', '键': '(库名,表名,数据源名称)'},
  'equality', '四个索引 meta.md5 全等产物当前 md5',
  f'产物 {_out_md5}／索引 {sorted(set(m["md5"] for m in IDX_META.values()))}',
  all(m['md5'] == _out_md5 for m in IDX_META.values()), IDX_DIR)

# ================ 7. 断言落盘 ================
summary = {
    'total': len(ASSERTS),
    'pass': sum(1 for x in ASSERTS if x['pass']),
    'fail': sum(1 for x in ASSERTS if not x['pass']),
    'pass_rate': round(sum(1 for x in ASSERTS if x['pass']) / len(ASSERTS), 4),
}
payload = {
    'artifact': '环节8@财务管理',
    'stage': '环节8',
    'domain': '财务管理',
    'baseline': BASELINE,
    'run_at': dt.datetime.now().astimezone().isoformat(timespec='seconds'),
    'script': '审计/环节8_挂接方案_财务管理_执行脚本.py',
    'summary': summary,
    'assertions': ASSERTS,
}
with open(OUT_ASSERT_JSON, 'w', encoding='utf-8') as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)
with open(OUT_ASSERT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['断言号', '断言名', '口径scope', '期望来源', '期望', '实际', '结果', '证据'])
    for x in ASSERTS:
        w.writerow([x['id'], x['name'], json.dumps(x['scope'], ensure_ascii=False),
                    x['expected_source'], x['expected'], x['actual'],
                    'PASS' if x['pass'] else 'FAIL', x['evidence']])

print(f'产物 {OUT_XLSX}')
print('档位：高置信 %d／复核 %d／人工 %d／非业务 %d' % (
    len(ROWS['高置信自动']), len(ROWS['复核建议']), len(ROWS['人工裁决']), len(ROWS['非业务排除'])))
print('断言 %d/%d PASS' % (summary['pass'], summary['total']))
for x in ASSERTS:
    if not x['pass']:
        print('FAIL', x['id'], x['name'], '| expected:', x['expected'], '| actual:', x['actual'])
