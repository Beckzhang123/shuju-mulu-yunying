# -*- coding: utf-8 -*-
"""
QC 复算·MUL-49 环节8 挂接方案 C→A/B 依据升级回填（qc-auditor，2026-11-05）

独立复算，不采信执行方自评；全部输入取 git 对象层 blob（画像@6abd034 / xlsx基线@45502e3 / 产物@70c5485），
不依赖工作树。产出：断言报告（stdout）＋抽检记录 CSV（本目录）。

协议：A 机械项（基线钉死/逐格diff/谓词穷尽/计数对账）；B 语义深检（分层抽检回字段源：画像档位×依据说明原文逐字）；
C 全局一致性（同键同档/说明面=数据面重算/维持边界零触碰/123键覆盖对账）。
"""
import csv
import hashlib
import io
import re
import random
import subprocess
import sys
from collections import Counter, defaultdict

import openpyxl

REPO = '/home/knodo/catalog-workspace'
PROFILE_REL = '20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv'
XLSX_REL = '20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
AUDIT = REPO + '/20261105_无基线外表扩范围画像/审计'
SAMPLE_CSV = AUDIT + '/抽检记录_MUL-49_C转AB依据升级_环节8_数据目录挂载.csv'
EXEC_PY = AUDIT + '/环节8_依据升级回填_无基线外表扩范围_执行脚本.py'

PROFILE_COMMIT, PROFILE_MD5 = '6abd034', 'e7f08a50a51f2e6d1ee6355522123d25'
XLSX_COMMIT, XLSX_MD5 = '45502e3', '5a9ebde2dc19096d407fecbecf803094'
PROD_COMMIT, PROD_MD5 = '70c5485', '56301d287a6acd0033761e7c261ca1f8'

GA, GB, GC, GX = 'A 有据', 'B 弱据', 'C 无据推断', 'X 排除（非业务）'
DATA_SHEETS = ['高置信自动', '复核建议', '人工裁决', '非业务排除']
SIG = '五级通道全部未命中：表画像未覆盖且级联无命中证据'
NOBIZ = '；画像是否非业务表=是（环节8 排除判定翻转候选·留痕未改，见 MUL-49 修复记录）'

results = []   # (编号, 名称, PASS/FAIL, 明细)


def chk(name, ok, detail):
    results.append((name, 'PASS' if ok else 'FAIL', detail))
    return ok


def blob(rev, path):
    return subprocess.run(['git', '-C', REPO, 'show', f'{rev}:{path}'], capture_output=True, check=True).stdout


def md5(b):
    return hashlib.md5(b).hexdigest()


def load_book(b):
    return openpyxl.load_workbook(io.BytesIO(b))


def norm(v):
    return ('' if v is None else str(v).strip())


def key_of(db, tbl):
    return (norm(db).lower(), norm(tbl).lower())


def rows_of(wb):
    """[(sheet, excel行号, dict)]，四数据 sheet 展开（表头=行1，数据行2起）。"""
    out = []
    for sh in DATA_SHEETS:
        ws = wb[sh]
        hdr = [norm(c.value) for c in ws[1]]
        for r in ws.iter_rows(min_row=2):
            vals = [norm(c.value) for c in r]
            out.append((sh, r[0].row, dict(zip(hdr, vals)), vals))
    return out


def main():
    samples = []   # 抽检记录行

    def S(cat, item, basis, verdict, note=''):
        samples.append([cat, item, basis, verdict, note])

    # ============ 0. 取三份 blob ============
    prof_bytes = blob(PROFILE_COMMIT, PROFILE_REL)
    base_bytes = blob(XLSX_COMMIT, XLSX_REL)
    prod_bytes = blob(PROD_COMMIT, XLSX_REL)

    wbB, wbP = load_book(base_bytes), load_book(prod_bytes)

    # ============ A1 输入基线四钉死 ============
    last = subprocess.run(['git', '-C', REPO, 'log', f'{PROD_COMMIT}~1', '-1', '--format=%h', '--', XLSX_REL],
                          capture_output=True, text=True, check=True).stdout.strip()
    chk('A1 输入基线四钉死',
        md5(prof_bytes) == PROFILE_MD5 and md5(base_bytes) == XLSX_MD5 and md5(prod_bytes) == PROD_MD5 and last == XLSX_COMMIT,
        f'画像@{PROFILE_COMMIT}={md5(prof_bytes)[:8]}…✓ xlsx@{XLSX_COMMIT}={md5(base_bytes)[:8]}…✓ '
        f'产物@{PROD_COMMIT}={md5(prod_bytes)[:8]}…✓ 基线前移检查 git log -1={last}（=45502e3 无前移）✓')

    # ============ 画像装载 ============
    prof = {}
    rd = csv.DictReader(io.StringIO(prof_bytes.decode('utf-8-sig')))
    for row in rd:
        k = key_of(row['数据库名'], row['表英文名称'])
        assert k not in prof, f'画像键重复 {k}'
        prof[k] = row
    tcnt = Counter(r['依据分级'] for r in prof.values())
    chk('A2 画像装载', len(prof) == 898 and tcnt == {'A': 14, 'B': 109, 'C': 775},
        f'898 键小写归一全唯一；档位 A14/B109/C775 ✓')

    rowsB, rowsP = rows_of(wbB), rows_of(wbP)

    # ============ A3 全簿逐格 diff（5 sheet 全格） ============
    diffs = defaultdict(list)   # (sheet,row,col) -> (old,new)
    for sh in wbB.sheetnames:
        b, p = wbB[sh], wbP[sh]
        if b.max_row != p.max_row or b.max_column != p.max_column:
            if not (sh == '说明_对账与降级' and p.max_row == b.max_row + 1):
                chk('A3 全簿逐格diff', False, f'{sh} 维度越界变动 {b.max_row}x{b.max_column}->{p.max_row}x{p.max_column}')
                continue
        for rr in range(1, max(b.max_row, p.max_row) + 1):
            for cc in range(1, max(b.max_column, p.max_column) + 1):
                ov, nv = b.cell(rr, cc).value, p.cell(rr, cc).value
                if ov != nv:
                    diffs[sh].append((rr, cc, ov, nv))
    n_data = sum(len(diffs[s]) for s in DATA_SHEETS)
    n_desc = len(diffs['说明_对账与降级'])
    colok = all(c in (13, 14) for _, c, *_ in diffs['人工裁决'])   # 建议依据=col13, 依据说明=col14
    only_mn = {k for k, v in diffs.items() if v} <= {'人工裁决', '说明_对账与降级'} and n_data == len(diffs['人工裁决'])
    chk('A3 全簿逐格diff恰265格', n_data + n_desc == 265 and only_mn and colok and n_data == 242 and n_desc == 23,
        f'全簿变更格={n_data + n_desc}（数据面 {n_data}＋说明面 {n_desc}）；数据面全部在「人工裁决」且仅「建议依据」「依据说明」两列；'
        f'其余 sheet/列越界格=0；sheet 维度不变（说明_对账与降级 91→92 仅+1台账行）')

    # 数据面变更为 121 行 ×2 列
    drows = sorted({r for r, *_ in diffs['人工裁决']})
    chk('A4 数据面=121行×两列', len(drows) == 121 and len(diffs['人工裁决']) == 242,
        f'数据面 {len(diffs["人工裁决"])} 格＝{len(drows)} 行×「建议依据」「依据说明」两列 ✓')

    # ============ A5 键集交集对账 ============
    keys_reg = defaultdict(list)
    for sh, rn, d, _ in rowsB:
        keys_reg[key_of(d['库名'], d['表名'])].append((sh, rn))
    raw_pairs = {(norm(d['库名']), norm(d['表名'])) for _, _, d, _ in rowsB}
    inter = set(prof) & set(keys_reg)
    notreg = set(prof) - set(keys_reg)
    full_rows = sum(len(v) for k, v in keys_reg.items() if k in prof)
    chk('A5 键集交集对账', len(keys_reg) == 1491 and len(raw_pairs) == 1496 and len(inter) == 898 and not notreg and full_rows == 1140,
        f'环节8 在册库表键（小写归一）= {len(keys_reg)}（未归一原值 {len(raw_pairs)}，与说明页口径对账行 1,496 一致，归一合并 5 对）；'
        f'画像898键×在册键交集={len(inter)} 全命中、不在册={len(notreg)}、full键行={full_rows} ✓')

    # ============ A6 升级谓词独立复算（穷尽） ============
    cB = [(sh, rn, d) for sh, rn, d, _ in rowsB if d['建议依据'] == GC]
    c_sig = sum(1 for _, _, d in cB if d.get('冲突原因') == SIG)
    c_in_prof = sum(1 for _, _, d in cB if key_of(d['库名'], d['表名']) in prof)
    want = {(sh, rn): prof[key_of(d['库名'], d['表名'])] for sh, rn, d in cB
            if prof.get(key_of(d['库名'], d['表名']), {}).get('依据分级') in ('A', 'B')}
    got = {(sh, rn) for sh, rn in drows and zip(drows, drows)}  # placeholder replaced below
    got = {( '人工裁决', r) for r in drows}
    chk('A6 谓词穷尽·1061签名', len(cB) == 1061 and all(sh == '人工裁决' for sh, _, _ in cB) and c_sig == 1061 and c_in_prof == 1061,
        f'基线 C 行=1061 全在人工裁决 sheet；冲突原因 100%＝「{SIG}」（即“因无画像基线标C”签名，121/121 吻合口径）；'
        f'1061 行键 100%∈画像898键（无画像外 C 行）✓')

    miss = set(want) - got
    extra = got - set(want)
    chk('A7 谓词独立复算=121行', not miss and not extra and len(want) == 121,
        f'独立复算应升级行（C∧画像档∈A/B）={len(want)}，与实测 diff 121 行双向相等（漏升={len(miss)}，多升={len(extra)}）✓')

    tier_rows = Counter(prof[key_of(wbB['人工裁决'].cell(r, 1).value, wbB['人工裁决'].cell(r, 2).value)]['依据分级'] for r in drows)
    tier_keys = {t: len({key_of(wbB['人工裁决'].cell(r, 1).value, wbB['人工裁决'].cell(r, 2).value)
                         for r in drows
                         if prof[key_of(wbB['人工裁决'].cell(r, 1).value, wbB['人工裁决'].cell(r, 2).value)]['依据分级'] == t})
                 for t in ('A', 'B')}
    a_keys = {key_of(wbB['人工裁决'].cell(r, 1).value, wbB['人工裁决'].cell(r, 2).value) for r in drows
              if prof[key_of(wbB['人工裁决'].cell(r, 1).value, wbB['人工裁决'].cell(r, 2).value)]['依据分级'] == 'A'}
    chk('A8 档位映射', tier_rows == {'B': 118, 'A': 3} and tier_keys == {'B': 102, 'A': 2}
        and a_keys == {('bdc_robot', 'user'), ('image_ai', 'user')},
        f'画像A档→A有据 3行2键（bdc_robot.user×2源镜像＋image_ai.user）／画像B档→B弱据 118行102键 ✓')

    # ============ A9 值枚举＋纯追加＋注记完整性（全121行） ============
    wsB, wsP = wbB['人工裁决'], wbP['人工裁决']
    note_re = re.compile(r'^〔MUL-49 依据升级 2026-11-05〕C→([AB])：无基线外表扩范围画像（MUL-39·commit 6abd034·QC PASS）依据分级=([AB])——(.*)$')
    ok_val = ok_append = ok_note = ok_src = ok_iff = True
    nonbiz_rows = nonbiz_keys = 0
    iff_err = []
    period_strip = []
    for r in drows:
        p = prof[key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value)]
        old_b, new_b = wsB.cell(r, 13).value, wsP.cell(r, 13).value
        old_s, new_s = norm(wsB.cell(r, 14).value), norm(wsP.cell(r, 14).value)
        want_b = GA if p['依据分级'] == 'A' else GB
        if new_b != want_b:
            ok_val = False
        if not (new_s.startswith(old_s) and new_s[len(old_s):].startswith('；')):
            ok_append = False
            continue
        note = new_s[len(old_s) + 1:]
        m = note_re.match(note)
        nobiz = p['是否非业务表'] == '是'
        has_mark = '排除判定翻转候选·留痕未改' in note
        if nobiz:
            note = note[:-len(NOBIZ)] if note.endswith(NOBIZ) else note
        if nobiz != has_mark:
            ok_iff = False
            iff_err.append(r)
        if nobiz:
            nonbiz_rows += 1
        if not m or m.group(1) != m.group(2) or m.group(2) != p['依据分级']:
            ok_note = False
            continue
        ev = re.sub(r'^[ABC]：', '', p['依据说明'])
        if note.endswith(ev):
            pass
        elif p['是否非业务表'] == '是' and note.endswith(ev.rstrip('。')) and not ev.rstrip('。').endswith(ev):
            period_strip.append(r)   # 非业务行接排标记前句尾句号剥除（词句零改动，次要措辞）
        else:
            ok_src = False
    nonbiz_keys = len({key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value) for r in drows
                       if prof[key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value)]['是否非业务表'] == '是'})
    chk('A9 值枚举', ok_val, '121 行「建议依据」新值 100%∈{A 有据,B 弱据} 且与画像档位一致（A→A 有据/B→B 弱据）✓')
    chk('A10 依据说明纯追加', ok_append, '121 行依据说明新值 100%＝原文全保留＋「；」＋追加注记（无删改原文）✓')
    chk('A11 注记格式完整', ok_note, '注记 100% 含〔MUL-49 依据升级 2026-11-05〕＋commit 6abd034＋QC PASS＋C→A/B 档位且档位=画像档 ✓')
    chk('A12 画像证据逐字回源', ok_src,
        f'121 行追加段 100%＝画像（6abd034）该键「依据说明」（剥档位前缀）——逐字相等 {121 - len(period_strip)} 行、非业务行接排标记前句尾句号剥除 {len(period_strip)} 行（执行脚本 ann.rstrip("。")＋标记，词句零改动，登记次要）；张冠李戴/引文错键=0 ✓')
    S('次要登记', f'注记句尾句号接排剥除 {len(period_strip)}/121 行',
      '执行脚本第124行 ann.rstrip("。")+NOBIZ_MARK（仅非业务行，句读规范化；引文词句与画像零差异）', '次要·不阻断',
      '审计说明 §2 表述「画像依据说明原文」建议括注「非业务行句尾句号接排剥除」')
    chk('A13 非业务标记 iff＋97行83键', ok_iff and nonbiz_rows == 97 and nonbiz_keys == 83,
        f'升级行中画像非业务=是 {nonbiz_rows} 行/{nonbiz_keys} 键（含 A 档 3 行全量）；「排除判定翻转候选·留痕未改」标记 iff 画像是否非业务表=是（违例 {len(iff_err)}）✓')

    # ============ A14 非升级行零触碰 ============
    touched = {('人工裁决', r) for r in drows}
    untouched_ok = True
    for sh, rn, d, vals in rowsB:
        if (sh, rn) in touched:
            continue
        pv = [norm(c.value) for c in wbP[sh][rn]]
        if vals != pv:
            untouched_ok = False
    chk('A14 非升级行全列零触碰', untouched_ok,
        '非升级 1,837 数据行全列逐格与基线全等（含 940 C 行＋53 画像C键B行＋16 画像A键B行＋其余 A/B/X 行）✓')

    # ============ C1 同键同档一致性 ============
    grp = defaultdict(set)
    for r in drows:
        k = key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value)
        grp[k].add(wsP.cell(r, 13).value)
    chk('C1 同键同档', all(len(v) == 1 for v in grp.values()) and len(grp) == 104,
        '104 升级键逐键档位唯一（同键跨源物理副本行 100% 同档）✓')

    # ============ A15 四档计数前后对账 ============
    def tier_counts(wb):
        ct = defaultdict(Counter)
        for sh in DATA_SHEETS:
            hdr = [norm(c.value) for c in wb[sh][1]]
            i = hdr.index('建议依据')
            for r in wb[sh].iter_rows(min_row=2, values_only=True):
                name = {'高置信自动': '高', '复核建议': '复', '人工裁决': '人', '非业务排除': 'X'}[sh]
                v = r[i]
                if v is None:
                    continue
                v = norm(v)
                tag = 'X' if v.startswith('X') else v[0]
                ct[tag][name if tag != 'X' else 'X'] += 1
        return ct

    cb, cp = tier_counts(wbB), tier_counts(wbP)

    def fmt(ct, t):
        d = ct[t]
        return '%d(%s)' % (sum(d.values()), '/'.join(f'{k}{v}' for k, v in sorted(d.items())))

    base_ok = sum(sum(d.values()) for d in cb.values()) == 1958 and sum(cb['A'].values()) == 544 and sum(cb['B'].values()) == 79 and sum(cb['C'].values()) == 1061 and sum(cb['X'].values()) == 274
    prod_ok = (sum(sum(d.values()) for d in cp.values()) == 1958 and sum(cp['A'].values()) == 547 and sum(cp['B'].values()) == 197
               and sum(cp['C'].values()) == 940 and sum(cp['X'].values()) == 274
               and cp['A'] == {'高': 13, '复': 519, '人': 15} and cp['B'] == {'高': 10, '复': 16, '人': 171}
               and cp['C'] == {'人': 940} and cp['X'] == {'X': 274})
    chk('A15 四档计数', base_ok and prod_ok,
        f'基线 A{fmt(cb, "A")}/B{fmt(cb, "B")}/C{fmt(cb, "C")}/X{fmt(cb, "X")}→产物 A{fmt(cp, "A")}/B{fmt(cp, "B")}/C{fmt(cp, "C")}/X{fmt(cp, "X")}＝1,958 不变 ✓')

    # ============ A16 C 类零改动（键/行口径） ============
    prod_C = [(sh, rn, d) for sh, rn, d, _ in rowsP if d['建议依据'] == GC]
    ckeys = {key_of(d['库名'], d['表名']) for _, _, d in prod_C}
    prof_C = {k for k, v in prof.items() if v['依据分级'] == 'C'}
    c_all_rows = 0
    for sh, rn, d, _ in rowsP:
        k = key_of(d['库名'], d['表名'])
        if k in prof_C:
            c_all_rows += 1
    cB_keys = {key_of(d['库名'], d['表名']) for sh, rn, d, _ in rowsP
               if d['建议依据'] == GB and prof.get(key_of(d['库名'], d['表名']), {}).get('依据分级') == 'C'}
    chk('A16 C类零改动', len(prod_C) == 940 and len(ckeys) == 731 and ckeys <= prof_C
        and ckeys | cB_keys == prof_C and c_all_rows == 993,
        '产物 C=940 行（全在人工）＝731 键；画像 C 键 775＝731 C 行键∪44 B 行键（键覆盖闭合）；画像 C 键合计 993 行（940 C＋53 B）零改动 ✓')

    # ============ A17 123 键覆盖对账＋维持边界 ============
    up_keys = {key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value) for r in drows}
    prof_A = {k for k, v in prof.items() if v['依据分级'] == 'A'}
    prof_B = {k for k, v in prof.items() if v['依据分级'] == 'B'}
    keepAB = defaultdict(list)   # (档) -> [(sh,rn)]
    for sh, rn, d, _ in rowsB:
        k = key_of(d['库名'], d['表名'])
        if d['建议依据'] == GB and k in prof and prof[k]['依据分级'] in 'AB':
            keepAB[prof[k]['依据分级']].append((sh, rn))
    disj = (prof_A & up_keys and not ((prof_A & up_keys) & set()) )
    a_up, b_up = prof_A & up_keys, prof_B & up_keys
    a_keep = {key_of(wbB[sh][rn][0].value, wbB[sh][rn][1].value) for sh, rn in keepAB['A']}
    b_keep = {key_of(wbB[sh][rn][0].value, wbB[sh][rn][1].value) for sh, rn in keepAB['B']}
    ok123 = (len(a_up) == 2 and len(a_keep) == 12 and not (a_up & a_keep) and len(a_up | a_keep) == 14
             and len(b_up) == 102 and len(b_keep) == 7 and not (b_up & b_keep) and len(b_up | b_keep) == 109)
    chk('A17 123键覆盖对账', ok123,
        f'画像A∪B=123键 全在册：升级 104（A2+B102）＋已在B档维持 19（A12键{len(keepAB["A"])}行＋B7键{len(keepAB["B"])}行），组间不相交 ✓')
    keepC = [(sh, rn) for sh, rn, d, _ in rowsB
             if d['建议依据'] == GB and prof.get(key_of(d['库名'], d['表名']), {}).get('依据分级') == 'C']
    keepC_keys = {key_of(wbB[sh][rn][0].value, wbB[sh][rn][1].value) for sh, rn in keepC}
    chk('A18 维持边界C键B档44键53行', len(keepC) == 53 and len(keepC_keys) == 44,
        f'画像C档键现行B档 {len(keepC)} 行/{len(keepC_keys)} 键（级联实测证据独立于画像，未授权降级维持）——A14 已证零触碰 ✓')

    # ============ C2 说明面 23 格逐格对上声明 ＋ 数据面重算一致 ============
    dsh = diffs['说明_对账与降级']
    rows_changed = sorted({r for r, *_ in dsh})
    b13 = [d for d in dsh if d[0] == 13]
    b14 = [d for d in dsh if d[0] == 14]
    dist_changed = sorted(r for r, c, *_ in dsh if str(wbB['说明_对账与降级'].cell(r, 1).value or '').startswith('C类分布'))
    b91 = [d for d in dsh if d[0] == 91]
    new92 = [d for d in dsh if d[0] == 92]
    # 重算 C 类库表分布
    cdist_rows, cdist_keys = Counter(), Counter()
    for sh, rn, d, _ in rowsP:
        if d['建议依据'] == GC:
            k = key_of(d['库名'], d['表名'])
            cdist_rows[norm(d['库名'])] += 1
            cdist_keys[(norm(d['库名']), k)] += 0
    cdist_k = defaultdict(set)
    for sh, rn, d, _ in rowsP:
        if d['建议依据'] == GC:
            cdist_k[norm(d['库名'])].add(key_of(d['库名'], d['表名']))
    wsD = wbP['说明_对账与降级']
    dist_ok = True
    dist_bad = []
    nonzero = 0
    for r in range(15, 66):
        a = norm(wsD.cell(r, 1).value)
        if not a.startswith('C类分布'):
            continue
        db = a.split('·', 1)[1]
        m = re.match(r'共?(\d+) 行（库表键 (\d+) 个）', norm(wsD.cell(r, 2).value))
        if not m:
            dist_ok = False
            dist_bad.append((r, '格式', wsD.cell(r, 2).value))
            continue
        if int(m.group(1)) != cdist_rows.get(db, 0) or int(m.group(2)) != len(cdist_k.get(db, ())):
            dist_ok = False
            dist_bad.append((r, db, wsD.cell(r, 2).value, cdist_rows.get(db, 0)))
        if cdist_rows.get(db, 0) > 0:
            nonzero += 1
    n_lib = len(cdist_rows)
    b14_new = norm(wsD.cell(14, 2).value)
    m14 = re.match(r'共 (\d+) 行／(\d+) 个库', b14_new)
    b14_ok = bool(m14) and m14.group(1) == '940' and m14.group(2) == '34' and n_lib == 34 and nonzero == 34
    chk('C2 说明面23格=声明清单', len(dsh) == 23 and len(b13) == 1 and len(b14) == 1 and len(dist_changed) == 18 and len(b91) == 1 and len(new92) == 2 and rows_changed == [13, 14] + dist_changed + [91, 92],
        f'23 格＝B13 三档计数＋B14 库表分布＋C类分布 18 格（17 库清零＋image_ai 2→1）＋B91 生成行追注第3版＋新增行92 两格；行号={rows_changed} ✓')
    chk('C3 说明面=数据面独立重算', dist_ok and b14_ok and not dist_bad,
        f'B14 新值「共 940 行／34 个库」与数据面重算一致（非零库 {nonzero}＝34）；51 行 C类分布逐行（含清零行保留原位）与产物重算 100% 相等（违例 {len(dist_bad)}）✓')
    b13_new = norm(wsD.cell(13, 2).value)
    b13_ok = ('A 有据 547（高13/复519/人15）' in b13_new and 'B 弱据 197（高10/复16/人171）' in b13_new
              and 'C 无据推断 940（全在人工）' in b13_new and 'X 排除（非业务） 274' in b13_new)
    chk('C4 B13 三档计数重算', b13_ok, f'B13 新值与 A15 逐分项计数一致 ✓')
    b78 = norm(wsD.cell(78, 2).value)
    b78_changed = any(r == 78 for r, *_ in dsh)
    chk('C5 B78 级联分布历史口径不改', (not b78_changed) and "'未命中_未命': 1061" in b78,
        'B78＝五级通道结果历史口径（未命中 1,061 不随依据分级升级变化）保持不动 ✓')
    b91_new = norm(wsD.cell(91, 2).value)
    led = norm(wsD.cell(92, 2).value)
    led_ok = all(s in led for s in ['898 全命中', '1,140', '121 行', '104 库表键', '3 行 2 键', '118 行 102 键',
                                    '97 行/83 键', '940 C 行＋53 B 行', '12 键 16 行', '7 键 10 行', 'A547/B197/C940/X274＝1,958'])
    chk('C6 B91/台账行92', '第3版 mount-matcher' in b91_new and 'MUL-49' in b91_new and led_ok,
        'B91 追注第3版（MUL-49）；新增台账行92 交集对账/121行明细/维持边界/四档计数/级联分布历史口径全数披露 ✓')

    # ============ C7 RETAIL_FRA_NB 与身份列零触碰（由 A3 推） ============
    idc_ok = all(c in (13, 14) for _, c, *_ in diffs['人工裁决'])
    chk('C7 其余列零漂移·含RETAIL_FRA_NB豁免不触碰', idc_ok,
        '全簿 diff 仅「建议依据」「依据说明」两列——库名/表名/建议/命中通道/分值/证据链/备注/场景及 RETAIL_FRA_NB 双名豁免面零触碰 ✓')

    # ============ A19 升级行建议语分布（不触发翻转论证核实） ============
    sug = Counter(re.sub(r'「.*?」', '「X」', norm(wsB.cell(r, 12).value)) for r in drows)
    ok_sug = (sug.get('建议挂接至库建议L1「X」域（L4 待终审在该域内选定）', 0) == 119
              and sug.get('库建议L1缺失，终审按表中文名/字段中名判域后挂接', 0) == 2)
    chk('A19 升级行建议语119+2', ok_sug,
        '121 升级行「建议」＝挂至库建议L1域（L4待终审域内选定）119 行＋库建议L1缺失按中文名判域 2 行——均为域级建议、与依据分级正交，升级不触发建议/判定翻转 ✓')

    # ============ A20 自检记录22断言＋修复记录10行 ============
    sc = list(csv.DictReader(open(AUDIT + '/自检记录_MUL-49_C转AB依据升级_环节8_数据目录挂载.csv', encoding='utf-8-sig')))
    n_pass = sum(1 for r in sc if r.get('结果') == 'PASS')
    u_rows = [r for r in sc if r.get('断言', '').startswith('U')]
    fc = list(csv.reader(open(AUDIT + '/修复记录_MUL-49_C转AB依据升级_环节8_数据目录挂载.csv', encoding='utf-8-sig')))
    chk('A20 自检/修复记录', len(u_rows) == 22 and n_pass == 22 and len(fc) - 1 == 10,
        f'自检记录 U1–U12b 共 {len(u_rows)} 断言全 PASS（{n_pass}/22）＋附页（非业务键清单/行号清单）；修复记录 {len(fc) - 1} 行（升级2＋说明页随动3＋边界留痕5）✓')

    # ============ A21 零写库＋交付面 ============
    src = open(EXEC_PY, encoding='utf-8').read()
    bad_tokens = [t for t in ['pymysql', 'cx_Oracle', 'pyodbc', 'psycopg', 'sqlite', 'cursor(', '.execute(', 'requests.', 'socket.', 'http://', 'https://', 'urlopen'] if t in src]
    stat = subprocess.run(['git', '-C', REPO, 'show', '--stat=250', '--format=', PROD_COMMIT], capture_output=True, text=True).stdout
    n_files = len([l for l in stat.splitlines() if l.strip() and '|' in l])
    chk('A21 零写库＋交付commit恰5文件', not bad_tokens and n_files == 5,
        f'执行脚本无数据库/网络通道 token（命中 {bad_tokens}）；commit {PROD_COMMIT} 恰 5 文件＝产物xlsx＋执行脚本＋审计说明＋修复记录＋自检记录，无越界文件 ✓')

    # ============ B 语义深检（分层抽检回字段源） ============
    rng = random.Random(20261105)
    a_rows = [r for r in drows if prof[key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value)]['依据分级'] == 'A']
    b_rows = [r for r in drows if prof[key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value)]['依据分级'] == 'B']
    b_pick = sorted(rng.sample(b_rows, 25))
    sem_ok = True
    sem_bad = []
    for r in a_rows + b_pick:
        k = key_of(wsB.cell(r, 1).value, wsB.cell(r, 2).value)
        p = prof[k]
        note = norm(wsP.cell(r, 14).value)[len(norm(wsB.cell(r, 14).value)) + 1:]
        if p['是否非业务表'] == '是' and note.endswith(NOBIZ):
            note = note[:-len(NOBIZ)]
        ev = re.sub(r'^[ABC]：', '', p['依据说明'])
        quote_ok = note.endswith(ev) or (p['是否非业务表'] == '是' and note.endswith(ev.rstrip('。')))
        okk = (k in prof and wsP.cell(r, 13).value == (GA if p['依据分级'] == 'A' else GB)
               and quote_ok and k[1] == p['表英文名称'].lower())
        if not okk:
            sem_ok = False
            sem_bad.append((r, k))
        S('B升级行回源', f'人工裁决!{r} {k[0]}.{k[1]}',
          f'画像档={p["依据分级"]}→{wsP.cell(r, 13).value}；证据原文尾段逐字=画像依据说明（剥前缀）；画像非业务={p["是否非业务表"]}',
          '符合' if okk else '不符', f'注记档位/commit/QC PASS 齐备={"是" if okk else "否"}')
    chk('B1 升级行分层抽检28/121=23.1%', sem_ok,
        f'A 档 3 行全量＋B 档分层随机 25 行（种子20261105，覆盖多库）；逐行回画像字段源：档位/证据原文/键身份全对上（违例 {len(sem_bad)}）✓')

    # 负样：C 维持行（画像C键）＋ 已在B档维持行
    neg_ok = True
    c_pick = sorted(rng.sample(prod_C, 10))
    for sh, rn, d in c_pick:
        k = key_of(d['库名'], d['表名'])
        okk = prof[k]['依据分级'] == 'C' and norm(wbP[sh].cell(rn, 14).value) == norm(wbB[sh].cell(rn, 14).value)
        if not okk:
            neg_ok = False
        S('B负样·C维持', f'{sh}!{rn} {k[0]}.{k[1]}', f'画像档=C→维持 C 无据推断；依据说明与基线全等', '符合' if okk else '不符')
    keep_pick = sorted(rng.sample(keepAB['A'], 6)) + sorted(rng.sample(keepC, 4))
    for sh, rn in keep_pick:
        k = key_of(wbB[sh][rn][0].value, wbB[sh][rn][1].value)
        ig = [norm(c.value) for c in wbB[sh][1]].index('建议依据') + 1
        okk = norm(wbP[sh].cell(rn, ig).value) == GB and norm(wbP[sh].cell(rn, ig + 1).value) == norm(wbB[sh].cell(rn, ig + 1).value)
        if not okk:
            neg_ok = False
        S('B负样·B档维持', f'{sh}!{rn} {k[0]}.{k[1]}', f'画像档={prof[k]["依据分级"]}、现行B弱据维持不动（级联实测证据独立）', '符合' if okk else '不符')
    chk('B2 维持面负样抽检20', neg_ok, 'C 维持 10 行（画像档均=C）＋已在B档维持 10 行（画像A档6＋C档4）——均正确未动 ✓')

    # ============ 汇总＋落盘 ============
    n_fail = sum(1 for _, r, _ in results if r == 'FAIL')
    for name, res, det in results:
        print('%-4s %s | %s' % (res, name, det))
    print(f'\n断言 {len(results)} 项，FAIL {n_fail}')

    with open(SAMPLE_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['类别', '抽检项', '字段源核验', '结论', '备注'])
        w.writerows(samples)
        for name, res, det in results:
            w.writerow(['全局断言', name, det, res, ''])
    print('抽检记录：', SAMPLE_CSV)
    return 0 if n_fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
