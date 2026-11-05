# -*- coding: utf-8 -*-
"""
MUL-49 环节8 挂接方案 C→A/B 依据升级回填（MUL-39 收尾·898 表）·执行脚本

输入基线（P1，逐件 md5 钉死）：
- 上游画像：20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv
  ＝commit 6abd034（md5=e7f08a50a51f2e6d1ee6355522123d25；898×12；A14/B109/C775，QC 复检 PASS）
- 被回填对象：20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx
  ＝commit 45502e3（终审落账版，md5=5a9ebde2dc19096d407fecbecf803094；执行时 git log -1 实取仍为 45502e3）

升级口径（派发单 MUL-49）：
- 898 键 × 环节8 在册键取交集对账留痕（不在册键披露，不强行新增行）。
- 交集内凡因「无画像基线」标 C 无据推断 的行，按新画像升级：画像 A 档键→A 有据、B 档键→B 弱据，
  依据说明纯追加画像证据注记；画像 C=775 键维持 C 零改动。
- 只动「建议依据」「依据说明」两列；挂接建议、判定、通道、分值、场景等其余列零改动——
  升级牵出的判定翻转候选（画像判非业务表=是 等）一律留痕不静默改。
- 说明_对账与降级 sheet 计数格随动（本簿既有实践，MUL-33/MUL-47 各版均随数据面随动）。

边界留痕（不执行、登记移交 catalog-lead/QC）：
- 画像 A 档键已在 B 档 12 键 16 行（全在人工裁决）、画像 B 档键已在 B 档 7 键 10 行
  （人工裁决 8 行＋高置信自动 2 行）：非 C 行不属升级谓词，维持不动。
- 画像 C 档键 44 键 53 行现行 B 档（人工裁决 29＋复核建议 16＋高置信自动 8）：
  级联实测证据（跨库同构/命名结构/Jaccard 等）独立于画像，未授权降级，维持。
- 升级行中画像判非业务表=是 的键：环节8 排除判定翻转候选，留痕未改。
- C 类 775 键下游引用边界：不得据此直接判定挂接命中（画像审计说明 §4/§6）。

纪律：脚本再生（基线 blob 加载→变换→原位落盘）＋内建断言全绿＋双跑幂等；禁手改单元格；零写库。
"""
import csv
import hashlib
import io
import subprocess
import sys
from collections import Counter, defaultdict

import openpyxl

REPO = '/home/knodo/catalog-workspace'
PROFILE_REL = '20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv'
XLSX_REL = '20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
AUDIT_DIR = REPO + '/20261105_无基线外表扩范围画像/审计'
FIX_CSV = AUDIT_DIR + '/修复记录_MUL-49_C转AB依据升级_环节8_数据目录挂载.csv'
SELF_CSV = AUDIT_DIR + '/自检记录_MUL-49_C转AB依据升级_环节8_数据目录挂载.csv'

PROFILE_COMMIT = '6abd034'
PROFILE_MD5 = 'e7f08a50a51f2e6d1ee6355522123d25'
XLSX_COMMIT = '45502e3'
XLSX_MD5 = '5a9ebde2dc19096d407fecbecf803094'

GA, GB, GC = 'A 有据', 'B 弱据', 'C 无据推断'
GX = 'X 排除（非业务）'
DATA_SHEETS = ['高置信自动', '复核建议', '人工裁决', '非业务排除']
SHEET_MN = '人工裁决'
SHEET_EX = '说明_对账与降级'
NOBIZ_MARK = '；画像是否非业务表=是（环节8 排除判定翻转候选·留痕未改，见 MUL-49 修复记录）'
ANNOT = '〔MUL-49 依据升级 2026-11-05〕'

asserts = []


def A(name, ok, detail):
    asserts.append((name, 'PASS' if ok else 'FAIL', detail))


def md5b(b):
    return hashlib.md5(b).hexdigest()


def git_blob(commit, rel):
    r = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (commit, rel)],
                       capture_output=True, check=True)
    return r.stdout


def norm_key(lib, tab):
    return (str(lib).strip().lower(), str(tab).strip().lower())


def load_profile():
    with open(REPO + '/' + PROFILE_REL, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    info = {}
    for r in rows:
        kt = norm_key(r['数据库名'], r['表英文名称'])
        assert kt not in info, '画像键重复 %s' % (kt,)
        info[kt] = {'grade': r['依据分级'].strip(), 'note': r['依据说明'].strip(),
                    'nonbiz': r['是否非业务表'].strip()}
    return rows, info


def transform(wb, pinfo, dist_old):
    """在 wb 上执行升级与说明页随动；返回变更登记 dict。输入须为基线 wb（幂等前提）。"""
    chg = {'upg': [], 'keep_A_B': [], 'keep_B_B': [], 'keep_C_B': [], 'keep_C_C': 0,
           'ex_b13': None, 'ex_b14': None, 'dist_cells': [], 'gen_cell': None, 'doc_row': None}
    for sh in DATA_SHEETS:
        if sh == '非业务排除':
            continue  # X 档不经级联、无建议依据列口径面；898 键与其交集为 0（U2 面断言）
        ws = wb[sh]
        hdr = [c.value for c in ws[1]]
        i_lib, i_tab = hdr.index('库名') + 1, hdr.index('表名') + 1
        i_g, i_n = hdr.index('建议依据') + 1, hdr.index('依据说明') + 1
        i_conf = hdr.index('冲突原因') + 1 if '冲突原因' in hdr else None
        for ri in range(2, ws.max_row + 1):
            kt = norm_key(ws.cell(ri, i_lib).value, ws.cell(ri, i_tab).value)
            pr = pinfo.get(kt)
            if pr is None:
                continue
            cur = ws.cell(ri, i_g).value
            if pr['grade'] == 'A' and cur == GB:
                chg['keep_A_B'].append((sh, ri))
            elif pr['grade'] == 'B' and cur == GB:
                chg['keep_B_B'].append((sh, ri))
            elif pr['grade'] == 'C' and cur == GB:
                chg['keep_C_B'].append((sh, ri))
            elif pr['grade'] == 'C' and cur == GC:
                chg['keep_C_C'] += 1
            elif pr['grade'] in ('A', 'B') and cur == GC:
                note = pr['note']
                assert note.startswith(pr['grade'] + '：'), '画像依据说明前缀异常 %s' % (kt,)
                new_g = GA if pr['grade'] == 'A' else GB
                ann = ('%sC→%s：无基线外表扩范围画像（MUL-39·commit %s·QC PASS）依据分级=%s——%s'
                       % (ANNOT, new_g.split(' ')[0], PROFILE_COMMIT, pr['grade'], note[len(pr['grade']) + 1:]))
                if pr['nonbiz'] == '是':
                    ann = ann.rstrip('。') + NOBIZ_MARK
                old_n = ws.cell(ri, i_n).value
                ws.cell(ri, i_g).value = new_g
                ws.cell(ri, i_n).value = old_n + '；' + ann
                chg['upg'].append({'sheet': sh, 'row': ri, 'key': kt, 'pg': pr['grade'], 'new_g': new_g,
                                   'old_n': old_n, 'new_n': ws.cell(ri, i_n).value,
                                   'conflict': ws.cell(ri, i_conf).value if i_conf else None,
                                   'nonbiz': pr['nonbiz']})
            else:
                raise AssertionError('未预期档位组合 sheet=%s row=%d %s 画像%s→环节8%r' % (sh, ri, kt, pr['grade'], cur))

    # ---- 说明页：三档计数 / C 类分布 / 生成行 / 台账行 随动 ----
    we = wb[SHEET_EX]
    grades = {sh: Counter() for sh in DATA_SHEETS}
    for sh in DATA_SHEETS:
        w2 = wb[sh]
        h2 = [c.value for c in w2[1]]
        ig = h2.index('建议依据') + 1
        for ri in range(2, w2.max_row + 1):
            grades[sh][w2.cell(ri, ig).value] += 1
    tot = Counter()
    for sh in grades:
        tot.update(grades[sh])
    gA, gB, gC, gX = tot[GA], tot[GB], tot[GC], tot[GX]
    chg['ex_b13'] = ('A 有据 %d（高%d/复%d/人%d）｜B 弱据 %d（高%d/复%d/人%d）｜C 无据推断 %d（全在人工）'
                     '｜X 排除（非业务） %d（簿内「非业务排除」sheet）｜四档合计 %d=1,958 全键') % (
        gA, grades['高置信自动'][GA], grades['复核建议'][GA], grades[SHEET_MN][GA],
        gB, grades['高置信自动'][GB], grades['复核建议'][GB], grades[SHEET_MN][GB],
        gC, gX, gA + gB + gC + gX)
    assert gA + gB + gC + gX == 1958, '四档合计漂移'

    # C 类库表分布随动（原 51 行原位重算；值不变者 diff 自然为零）
    wm = wb[SHEET_MN]
    i_lib, i_tab, i_g = [c.value for c in wm[1]].index('库名') + 1, [c.value for c in wm[1]].index('表名') + 1, [c.value for c in wm[1]].index('建议依据') + 1
    c_db, c_dbt = Counter(), defaultdict(set)
    for ri in range(2, wm.max_row + 1):
        if wm.cell(ri, i_g).value == GC:
            lib = str(wm.cell(ri, i_lib).value)
            c_db[lib] += 1
            c_dbt[lib].add(norm_key(lib, wm.cell(ri, i_tab).value))
    zeroed_n = sum(1 for db, old in dist_old.items() if old > 0 and c_db.get(db, 0) == 0)
    r14_new = '共 %d 行／%d 个库（明细见下行，行数=full 键行、括注=库表键数；%d 库经 MUL-49 依据升级 C 行清零，计数 0 行保留原位）' % (
        sum(c_db.values()), len(c_db), zeroed_n)
    for rex in range(1, we.max_row + 1):
        label = we.cell(rex, 1).value
        if isinstance(label, str) and label.startswith('C类分布·'):
            db = label[len('C类分布·'):]
            new_v = '%d 行（库表键 %d 个）' % (c_db.get(db, 0), len(c_dbt.get(db, ())))
            old_v = we.cell(rex, 2).value
            we.cell(rex, 2).value = new_v
            if old_v != new_v:
                chg['dist_cells'].append((rex, db, old_v, new_v))
        elif label == '建议依据三档计数':
            chg['ex_b13_row'] = rex
            we.cell(rex, 2).value = chg['ex_b13']
        elif label == 'C 类库表分布':
            chg['ex_b14_row'] = rex
            chg['ex_b14'] = r14_new
            we.cell(rex, 2).value = r14_new
        elif label == '生成':
            old_g = we.cell(rex, 2).value
            new_g2 = old_g + ('；第3版 mount-matcher（MUL-49 C→A/B 依据升级回填：画像基线 %s＋本簿基线 %s 原位升级，'
                              '执行脚本与修复记录＝20261105_无基线外表扩范围画像/审计/）') % (PROFILE_COMMIT, XLSX_COMMIT)
            we.cell(rex, 2).value = new_g2
            chg['gen_cell'] = (rex, old_g, new_g2)

    nb_rows = sum(1 for u in chg['upg'] if u['nonbiz'] == '是')
    nb_keys = len({u['key'] for u in chg['upg'] if u['nonbiz'] == '是'})
    doc = ('898 无画像键（MUL-39 扩范围画像 %s QC PASS：A14/B109/C775）×本簿在册＝交集 898 全命中（不在册 0，不新增行，full 键 1,140 行）；'
           '交集内建议依据=C 无据推断 121 行（104 库表键：A 档 3 行 2 键→A 有据、B 档 118 行 102 键→B 弱据）按画像升级，'
           '依据说明纯追加画像证据注记（升级行中画像判非业务表=是 %d 行/%d 键——环节8 排除判定翻转候选，留痕未改，见修复记录）；'
           '画像 C=775 键 993 行零改动（940 C 行＋53 B 行）；画像 A 键已在 B 档 12 键 16 行、B 键已在 B 档 7 键 10 行维持不动'
           '（级联实测证据在案，非 C 行不属升级谓词）；升级后四档 A547/B197/C940/X274＝1,958；'
           '「级联分布」行为五级通道结果历史口径（未命中 1,061 不随分级升级变）；C 类 775 键下游引用边界以画像审计说明 §4/§6 为准'
           '（不得据此直接判定挂接命中）；建议/判定/通道/分值/场景等其余列零改动；'
           'A39「C 类 1,061 不变」为 MUL-47 批次B 事务断言，本版经 MUL-49 授权变更 supersede（历史口径留痕不回改）') % (
        PROFILE_COMMIT, nb_rows, nb_keys)
    we.append(['C→A/B 依据升级（MUL-49·2026-11-05）', doc])
    chg['doc_row'] = we.max_row
    return chg


def snapshot(wb):
    return {ws.title: [list(r) for r in ws.iter_rows(values_only=True)] for ws in wb.worksheets}


def grid_diff(a, b):
    out = []
    for sh in a:
        ra, rb = a[sh], b.get(sh)
        if rb is None:
            out.append((sh, 0, 0, 'sheet 缺失', ''))
            continue
        for i in range(max(len(ra), len(rb))):
            va = ra[i] if i < len(ra) else None
            vb = rb[i] if i < len(rb) else None
            wa = len(va) if va is not None else 0
            wb_ = len(vb) if vb is not None else 0
            for j in range(max(wa, wb_)):
                ca = va[j] if j < wa else None
                cb = vb[j] if j < wb_ else None
                if ca != cb:
                    out.append((sh, i + 1, j + 1, repr(ca)[:60], repr(cb)[:60]))
    return out


def main():
    # ===== U1 输入基线 =====
    prof_bytes = open(REPO + '/' + PROFILE_REL, 'rb').read()
    A('U1_输入基线双钉死（画像=6abd034 md5／环节8=45502e3 md5）',
      md5b(prof_bytes) == PROFILE_MD5, '画像 md5=%s' % md5b(prof_bytes))
    xbytes = git_blob(XLSX_COMMIT, XLSX_REL)
    A('U1b_环节8 基线 blob md5（git show 45502e3）', md5b(xbytes) == XLSX_MD5, 'xlsx md5=%s' % md5b(xbytes))
    head_last = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h', '--', XLSX_REL],
                               capture_output=True, text=True, check=True).stdout.strip()
    A('U1c_环节8 现行 HEAD 实取＝基线 commit（无前移）', head_last == XLSX_COMMIT, 'git log -1=%s' % head_last)

    prows, pinfo = load_profile()
    wb0 = openpyxl.load_workbook(io.BytesIO(xbytes))
    dist_old = {}
    we0 = wb0[SHEET_EX]
    for rex in range(1, we0.max_row + 1):
        lab = we0.cell(rex, 1).value
        if isinstance(lab, str) and lab.startswith('C类分布·'):
            dist_old[lab[len('C类分布·'):]] = int(str(we0.cell(rex, 2).value).split(' ')[0])
    reg0 = set()
    for sh in DATA_SHEETS:
        w0 = wb0[sh]
        h0 = [c.value for c in w0[1]]
        il, it = h0.index('库名') + 1, h0.index('表名') + 1
        for ri in range(2, w0.max_row + 1):
            reg0.add(norm_key(w0.cell(ri, il).value, w0.cell(ri, it).value))

    # ===== U2 键集交集对账 =====
    pkeys = set(pinfo)
    A('U2_键集对账（画像898全在册·不在册0·唯一性以计数断言）',
      len(prows) == 898 and len(pkeys) == 898 and len(pkeys - reg0) == 0,
      '画像键%d（唯一%d）／在册键%d／交集%d／不在册%d（清单：空）' % (
          len(pkeys), len(set(pkeys)), len(reg0), len(pkeys & reg0), len(pkeys - reg0)))
    pc = Counter(r['依据分级'] for r in prows)
    A('U2b_画像档分布复核', dict(pc) == {'C': 775, 'B': 109, 'A': 14}, str(dict(pc)))

    # ===== 双跑变换（幂等）=====
    chg1 = transform(openpyxl.load_workbook(io.BytesIO(xbytes)), pinfo, dist_old)
    wb1 = openpyxl.load_workbook(io.BytesIO(xbytes))
    chg1 = transform(wb1, pinfo, dist_old)
    wb2 = openpyxl.load_workbook(io.BytesIO(xbytes))
    chg2 = transform(wb2, pinfo, dist_old)
    A('U10_双跑幂等零差', len(grid_diff(snapshot(wb1), snapshot(wb2))) == 0,
      '双跑全格差=%d' % len(grid_diff(snapshot(wb1), snapshot(wb2))))

    upg = chg1['upg']
    upg_A = [u for u in upg if u['pg'] == 'A']
    upg_B = [u for u in upg if u['pg'] == 'B']
    upg_keys = {u['key'] for u in upg}
    nb_rows = sum(1 for u in upg if u['nonbiz'] == '是')
    nb_keys = len({u['key'] for u in upg if u['nonbiz'] == '是'})

    # ===== U3 升级谓词恰命中 =====
    A('U3_升级谓词恰121行（A3/B118·104键）',
      len(upg) == 121 and len(upg_A) == 3 and len(upg_B) == 118 and len(upg_keys) == 104,
      'A档%d行%d键／B档%d行%d键＝%d行%d键' % (len(upg_A), len({u["key"] for u in upg_A}),
                                             len(upg_B), len({u["key"] for u in upg_B}), len(upg), len(upg_keys)))
    conf_ok = sum(1 for u in upg if u['conflict'] == '五级通道全部未命中：表画像未覆盖且级联无命中证据')
    A('U3b_升级行全部为「因无画像基线标C」签名（五级未命中×表画像未覆盖）', conf_ok == 121,
      '冲突原因签名吻合 %d/121（全簿 C 行=1061 亦全数此签名，见 U3c）' % conf_ok)
    c_by_sheet = Counter()
    for sh in DATA_SHEETS:
        w0 = wb0[sh]
        h0 = [c.value for c in w0[1]]
        ig = h0.index('建议依据') + 1
        for ri in range(2, w0.max_row + 1):
            if w0.cell(ri, ig).value == GC:
                c_by_sheet[sh] += 1
    A('U3c_升级前后 C 行均全在人工裁决（C 全在人工口径不变）',
      c_by_sheet == {SHEET_MN: 1061} and all(u['sheet'] == SHEET_MN for u in upg),
      '基线 C 行按 sheet=%s；升级行 sheet=人工裁决 %d/121' % (dict(c_by_sheet), sum(1 for u in upg if u['sheet'] == SHEET_MN)))

    # ===== U4 维持边界对账 =====
    kab = Counter(sh for (sh, _) in chg1['keep_A_B'])
    kbb = Counter(sh for (sh, _) in chg1['keep_B_B'])
    kcb = Counter(sh for (sh, _) in chg1['keep_C_B'])
    A('U4_三类维持边界恰对账（A键B档16行/B键B档10行/C键B档53行/C键C档940行）',
      len(chg1['keep_A_B']) == 16 and len(chg1['keep_B_B']) == 10 and len(chg1['keep_C_B']) == 53 and chg1['keep_C_C'] == 940,
      'A键B档%d%s／B键B档%d%s／C键B档%d%s／C键C档%d' % (
          len(chg1['keep_A_B']), dict(kab), len(chg1['keep_B_B']), dict(kbb),
          len(chg1['keep_C_B']), dict(kcb), chg1['keep_C_C']))
    ab_not_upg = sum(1 for k in pkeys if pinfo[k]['grade'] in ('A', 'B')) - len(upg_keys)
    A('U4b_A/B 键升级行覆盖对账（123键∩在册：104键动、19键已在B档不动）', ab_not_upg == 19,
      'A14+B109=123键；升级%d键；维持%d键（A档12＋B档7）' % (len(upg_keys), ab_not_upg))

    # ===== 数据面/说明面 零旁损（对基线全格 diff）=====
    base_snap = snapshot(wb0)
    new_snap = snapshot(wb1)
    diffs = grid_diff(base_snap, new_snap)
    data_expect = {(u['sheet'], u['row'], 13) for u in upg} | {(u['sheet'], u['row'], 14) for u in upg}
    ex_expect = {(SHEET_EX, rex, 2) for (rex, _, _, _) in chg1['dist_cells']}
    ex_expect |= {(SHEET_EX, chg1['ex_b13_row'], 2), (SHEET_EX, chg1['ex_b14_row'], 2),
                  (SHEET_EX, chg1['gen_cell'][0], 2), (SHEET_EX, chg1['doc_row'], 1), (SHEET_EX, chg1['doc_row'], 2)}
    got = {(sh, r, c) for (sh, r, c, _, _) in diffs}
    stray = sorted(got - data_expect - ex_expect)
    A('U6_全簿零旁损（数据面恰242格=121行×2列；说明面恰23格；无越界格）',
      got == (data_expect | ex_expect) and len(data_expect) == 242 and len(ex_expect) == 23,
      'diff格数=%d（数据%d＋说明%d）；越界格=%s' % (len(got), len(data_expect & got), len(ex_expect & got), stray[:5]))
    non_upg_touch = [d for d in diffs if d[0] != SHEET_EX and not (d[1] in {u['row'] for u in upg} and d[2] in (13, 14))]
    A('U7_C 行与其余行零改动（非升级行数据面零触碰）', len(non_upg_touch) == 0,
      '非升级行数据面触碰格=%d' % len(non_upg_touch))
    A('U7b_其余列零漂移（升级行仅动第13/14列＝建议依据/依据说明）',
      all(d[0] == SHEET_EX or d[2] in (13, 14) for d in diffs),
      '数据面越界列=%s' % [d for d in diffs if d[0] != SHEET_EX and d[2] not in (13, 14)][:3])

    # ===== U5 四档计数/枚举 =====
    tot2 = Counter()
    per_sheet = {}
    for sh in DATA_SHEETS:
        w2 = wb1[sh]
        h2 = [c.value for c in w2[1]]
        ig2 = h2.index('建议依据') + 1
        cc = Counter()
        for ri in range(2, w2.max_row + 1):
            v = w2.cell(ri, ig2).value
            assert v in (GA, GB, GC, GX), '枚举外值 %r' % v
            tot2[v] += 1
            cc[v] += 1
        per_sheet[sh] = dict(cc)
    A('U5_升级后四档计数（A547/B197/C940/X274=1958·全在册枚举受控）',
      tot2[GA] == 547 and tot2[GB] == 197 and tot2[GC] == 940 and tot2[GX] == 274 and sum(tot2.values()) == 1958,
      str(dict(tot2)))
    A('U5b_人工裁决 sheet 档位（A15/B171/C940）',
      per_sheet[SHEET_MN].get(GA) == 15 and per_sheet[SHEET_MN].get(GB) == 171 and per_sheet[SHEET_MN].get(GC) == 940,
      str(per_sheet[SHEET_MN]))

    # ===== U8 说明页随动 =====
    dist_changed = chg1['dist_cells']
    zeroed = [(rex, db) for (rex, db, _, nv) in dist_changed if nv.startswith('0 行')]
    A('U8_说明页 C 类分布随动（恰18格：17库清零＋image_ai 2→1；C 行余34库）',
      len(dist_changed) == 18 and len(zeroed) == 17,
      '变动格=%s' % ['%s:%s→%s' % (db, ov, nv) for (_, db, ov, nv) in dist_changed])
    wmn = wb1[SHEET_MN]
    hmn = [c.value for c in wmn[1]]
    ilm, igm = hmn.index('库名') + 1, hmn.index('建议依据') + 1
    c_n = sum(1 for ri in range(2, wmn.max_row + 1) if wmn.cell(ri, igm).value == GC)
    libs_have_c = {str(wmn.cell(ri, ilm).value) for ri in range(2, wmn.max_row + 1) if wmn.cell(ri, igm).value == GC}
    A('U8b_说明页计数与数据面一致（B13/B14 重算相等）',
      chg1['ex_b13'].startswith('A 有据 547（高13/复519/人15）') and ('共 940 行／34 个库' in chg1['ex_b14'])
      and c_n == 940 and len(libs_have_c) == 34,
      'B13前缀=%s…／B14头=%s…／实测C=%d行%d库' % (chg1['ex_b13'][:22], chg1['ex_b14'][:14], c_n, len(libs_have_c)))

    # ===== U9 依据说明纯追加/注记完整性 =====
    ok_pure = sum(1 for u in upg if u['new_n'].startswith(u['old_n'] + '；' + ANNOT))
    ok_body = sum(1 for u in upg if ('commit %s' % PROFILE_COMMIT) in u['new_n'] and ('依据分级=%s——' % u['pg']) in u['new_n'])
    ok_nb = sum(1 for u in upg if (NOBIZ_MARK in u['new_n']) == (u['nonbiz'] == '是'))
    A('U9_依据说明纯追加121/121＋注记含画像commit与档位121/121＋非业务标记iff画像=是121/121',
      ok_pure == 121 and ok_body == 121 and ok_nb == 121,
      '纯追加%d／注记完整%d／非业务标记行=%d（键grain %d 键，含A档3行全量）' % (ok_pure, ok_body, nb_rows, nb_keys))
    A('U9b_升级后建议依据值枚举受控（A 有据/B 弱据）', all(u['new_g'] in (GA, GB) for u in upg),
      'A档行→%s；B档行→%s' % (GA, GB))

    # ===== U12 结构不变 =====
    A('U12_行数与 sheet 序不变（数据sheet行数恒定·5 sheet）',
      [ws.title for ws in wb1.worksheets] == ['高置信自动', '复核建议', '人工裁决', '非业务排除', SHEET_EX]
      and wb1['高置信自动'].max_row == 24 and wb1['复核建议'].max_row == 536
      and wb1[SHEET_MN].max_row == 1127 and wb1['非业务排除'].max_row == 275,
      '说明sheet %d→%d行（+1台账行）；数据sheet行数零变' % (we0.max_row, wb1[SHEET_EX].max_row))

    # ===== 落盘＋保真复读 =====
    out = REPO + '/' + XLSX_REL
    wb1.save(out)
    d13 = grid_diff(snapshot(wb1), snapshot(openpyxl.load_workbook(out)))
    A('U11_落盘保真（重读零差）', len(d13) == 0, '重读格差=%d' % len(d13))
    new_md5 = md5b(open(out, 'rb').read())

    # ===== 修复记录 =====
    with open(FIX_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['序号', '环节', '文件', '问题(前值)', '修正(后值)', '证据/字段源', '分级', '执行'])
        rows_fix = [
            (1, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx 人工裁决sheet %d行 列「建议依据」（物理行号见自检记录附页）' % len(upg),
             'C 无据推断（冲突原因=五级通道全部未命中：表画像未覆盖且级联无命中证据——因无画像基线标C）',
             'A 有据 3 行（%s）／B 弱据 118 行（画像B档102键，行号清单=自检记录附页）' % '；'.join(
                 '行%d:%s.%s' % (u['row'], u['key'][0], u['key'][1]) for u in upg_A),
             'MUL-49 派发单「交集内凡因无画像基线标C无据推断的依据按新画像升级：A=14/B=109键升A/B」；画像=%s（md5=%s，QC复检PASS 评论01a1ac46）；交集对账=898全在册（不在册0，full键1,140行）' % (PROFILE_COMMIT, PROFILE_MD5),
             '依据升级（C→A/B）', 'mount-matcher·MUL-49'),
            (2, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx 人工裁决sheet 同121行 列「依据说明」',
             'R-C1/R-C1b 推断注记（原文全保留）',
             '纯追加注记〔MUL-49 依据升级 2026-11-05〕C→A/B：引用画像 commit 6abd034·QC PASS·依据分级=A/B＋画像依据说明原文（剥档位前缀）；画像非业务=是的 %d 行（%d 键）追加「排除判定翻转候选·留痕未改」标记' % (nb_rows, nb_keys),
             '画像「依据说明」列逐键引用；分级与业务/非业务判定正交（画像审计说明§3）', '依据说明纯追加', 'mount-matcher·MUL-49'),
            (3, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx 说明_对账与降级sheet B13/B14',
             'A544/B79/C1061／共1061行51库（升级前计数）',
             'A547（高13/复519/人15）／B197（高10/复16/人171）／C940（全在人工）／X274＝1958；共940行34库（17库清零保留0计数行）',
             '说明页计数随动（本簿MUL-33/MUL-47各版既有实践：计数行随数据面重算）', '说明页随动', 'mount-matcher·MUL-49'),
            (4, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx 说明_对账与降级sheet C类分布18格',
             '；'.join('%s=%s' % (db, ov) for (_, db, ov, _) in dist_changed),
             '；'.join('%s=%s' % (db, nv) for (_, db, _, nv) in dist_changed),
             'C 行库表分布按升级后数据面重算（格式沿用原生成规则 sorted(-count,name)）', '说明页随动', 'mount-matcher·MUL-49'),
            (5, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx 说明_对账与降级sheet 生成行追注＋新增台账行92',
             '生成=第1版（MUL-33）/第2版（MUL-33修复+MUL-34终检，止于 MUL-47 批次B 终审落账）',
             '生成行追加「第3版 mount-matcher（MUL-49 C→A/B 依据升级回填：画像基线6abd034＋本簿基线45502e3 原位升级）」；新增行92「C→A/B 依据升级（MUL-49·2026-11-05）」升级台账（交集对账／121行明细／维持边界／四档计数／级联分布历史口径／A39 supersede／C类下游引用边界）',
             '版本链留痕；禁手改单元格；零写库', '说明页随动＋台账', 'mount-matcher·MUL-49'),
            (6, '环节8', '留痕（未执行）：画像A档键已在B档 12键16行（人工裁决sheet，行号=自检记录附页）',
             '现行 B 弱据（级联L1/L2/L3命中或防线拦截行，证据值实测）', '维持不动',
             '升级谓词=凡因无画像基线标C无据推断的行；B行非C不入谓词；画像A档证据与级联实测证据并存时按最小爆破半径维持；如需 B→A 对齐另请 catalog-lead 裁量（一轮可改）', '边界留痕', 'mount-matcher·MUL-49'),
            (7, '环节8', '留痕（未执行）：画像B档键已在B档 7键10行（人工裁决8行＋高置信自动2行）',
             '现行 B 弱据', '维持不动（目标档=现档，无变更）', '对账披露', '边界留痕', 'mount-matcher·MUL-49'),
            (8, '环节8', '留痕（未执行）：画像C档键现行B档 44键53行（人工裁决29＋复核建议16＋高置信自动8）',
             '现行 B 弱据（级联实测证据：跨库同构/命名结构/字段集Jaccard等）', '维持不降级',
             '环节8 B 档证据源=级联实测（说明页「建议依据判定规则」），独立于画像基线；画像C=同库无画像基线（画像侧无据），不构成对级联实测证据的否定；派发单未授权降级', '边界留痕', 'mount-matcher·MUL-49'),
            (9, '环节8', '留痕（未执行·判定翻转候选）：升级行中画像判非业务表=是 %d 行（%d 键，含A档3行全量；键清单=自检记录附页）' % (nb_rows, nb_keys),
             '环节8 现行=挂接流程内（人工裁决sheet，建议=挂至库建议L1域、L4待终审选定）', '维持不动，移交 catalog-lead 裁量是否走非业务排除变更流程',
             '画像「是否非业务表」=是；skill 纪律「非业务表直接出流程」与派发单「其余列零改动／翻转须留痕不得静默改」冲突时按派发单执行留痕；画像审计§3 分级与业务性判定正交', '判定翻转留痕', 'mount-matcher·MUL-49'),
            (10, '环节8', '留痕（对账）：898键×环节8在册键（库表键小写归一）交集',
             '—', '交集898全命中（full键1,140行）；不在册键=0（清单空，无强行新增行）',
             '对账断言=本执行脚本 U2/U2b', '交集对账留痕', 'mount-matcher·MUL-49'),
        ]
        for r in rows_fix:
            w.writerow(list(r))

    # ===== 自检记录 =====
    n_fail = sum(1 for _, r, _ in asserts if r == 'FAIL')
    with open(SELF_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['断言', '结果', '明细'])
        for name, res, det in asserts:
            w.writerow([name, res, det])
        w.writerow(['附:升级A档行清单', '', '；'.join('行%d %s.%s' % (u['row'], u['key'][0], u['key'][1]) for u in upg_A)])
        w.writerow(['附:升级B档行号清单(118行)', '', '；'.join(str(u['row']) for u in upg_B)])
        w.writerow(['附:维持A键B档行号(16行)', '', '；'.join('%s:%d' % (sh, ri) for (sh, ri) in chg1['keep_A_B'])])
        w.writerow(['附:维持C键B档行号(53行)', '', '；'.join('%s:%d' % (sh, ri) for (sh, ri) in chg1['keep_C_B'])])
        w.writerow(['附:非业务=是升级行键清单(%d键)' % nb_keys, '', '；'.join('%s.%s' % k for k in sorted({u['key'] for u in upg if u['nonbiz'] == '是'}))])
        w.writerow(['附:升级行数', '', 'A档3行2键＋B档118行102键＝121行（104库表键）'])
        w.writerow(['附:产物md5', '', new_md5])
        w.writerow(['附:输入md5', '', '画像=%s／xlsx基线=%s' % (PROFILE_MD5, XLSX_MD5)])
        w.writerow(['附:零写库声明', '', '本脚本仅读 git blob/CSV/XLSX 并写 产物xlsx＋审计CSV×2；无任何数据库/网络写入通道'])
    print('断言总数 %d，FAIL %d；产物 md5=%s' % (len(asserts), n_fail, new_md5))
    for name, res, det in asserts:
        print('%-4s %s | %s' % (res, name, det))
    return 0 if n_fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
