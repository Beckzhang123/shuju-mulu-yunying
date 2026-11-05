# -*- coding: utf-8 -*-
"""
MUL-51 环节8 挂接方案·非业务排除判定翻转评审（97 行/83 键·MUL-49 边界留痕①）·执行脚本

输入基线（P1，逐件钉死，非基线不开工）：
- 环节8 现行产物：20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx
  ＝commit 70c5485（md5=56301d287a6acd0033761e7c261ca1f8；四档 A547/B197/C940/X274＝1,958）
- 83 键清单权威源：20261105_无基线外表扩范围画像/审计/自检记录_MUL-49_C转AB依据升级_环节8_数据目录挂载.csv
  附页（commit 70c5485）；QC 闭合复算脚本＝审计/QC复算_MUL-49_C转AB依据升级_环节8_数据目录挂载.py（commit cbe263c）
- 画像判定证据源：20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv
  ＝commit 6abd034（md5=e7f08a50a51f2e6d1ee6355522123d25；898×12；QC PASS 定稿）

评审口径（派发单 MUL-51）：83 键逐键评审，翻转/维持二选一穷尽销项（无悬空）。翻转条件（缺一即维持并留痕理由）：
- r1 画像「是否非业务表」=是 且 依据说明含判定理由判语（「非业务」/「技术实现」/「判定」/「判技术」——画像判语形态：
  判非业务·承袭非业务口径·判技术实现·判技术字典·判技术配置·支撑××判定等，83/83 全含明示理由）；
- r2 依据说明含字段形态/同名先例证据（画像侧证据在案）；
- r3 环节8 侧零反证：该键全部簿内行冲突原因=五级通道全部未命中（无 L0-L4/链承接/挂载登记证据）；
- r4 键行全覆盖：该键簿内行数=MUL-49 标记行数（不存在部分翻转的同库表键行）。
翻转＝行自人工裁决 sheet 移出、按「非业务排除」sheet 列面追加（身份五列逐格承袭），建议依据→X 排除（非业务）；
移出簿面的冲突原因/涉及候选/最高通道/分值/证据链/备注六列全量前值落修复记录（X sheet 无该列面，非静默丢失）。
维持＝不动行、依据说明纯追加评审结论注记（本批 0 键；与翻转混合的批次须先行索引重定位，脚本断言拦截）。

纪律：脚本再生（基线 blob 加载→变换→原位落盘）＋内建断言全绿＋双跑幂等（fresh×2 全等＋成品重跑 no-op）；
禁手改单元格；零写库。说明面计数/分布随动重算并与数据面独立对账；非 83 键行零触碰以行序全等证明。
"""
import csv
import hashlib
import io
import re
import subprocess
import sys
from collections import Counter, defaultdict

import openpyxl

REPO = '/home/knodo/catalog-workspace'
XLSX_REL = '20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
PROFILE_REL = '20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv'
KEYCSV_REL = '20261105_无基线外表扩范围画像/审计/自检记录_MUL-49_C转AB依据升级_环节8_数据目录挂载.csv'
QCSCRIPT_REL = '20261105_无基线外表扩范围画像/审计/QC复算_MUL-49_C转AB依据升级_环节8_数据目录挂载.py'
AUDIT = REPO + '/20261105_数据目录挂载任务/审计'
EXCLCSV_REL = '20261105_数据目录挂载任务/审计/非业务表排除清单_环节8_数据目录挂载.csv'
MD49_REL = '20261105_无基线外表扩范围画像/审计/环节8_依据升级回填_无基线外表扩范围_审计说明.md'
FIX_CSV = AUDIT + '/修复记录_MUL-51_非业务排除判定翻转_环节8_数据目录挂载.csv'
SELF_CSV = AUDIT + '/自检记录_MUL-51_非业务排除判定翻转_环节8_数据目录挂载.csv'
THIS_REL = '20261105_数据目录挂载任务/审计/非业务排除判定翻转评审_环节8_数据目录挂载_执行脚本.py'

XLSX_COMMIT, XLSX_MD5 = '70c5485', '56301d287a6acd0033761e7c261ca1f8'
PROFILE_COMMIT, PROFILE_MD5 = '6abd034', 'e7f08a50a51f2e6d1ee6355522123d25'
KEYCSV_COMMIT, QCSCRIPT_COMMIT = '70c5485', 'cbe263c'

GA, GB, GC, GX = 'A 有据', 'B 弱据', 'C 无据推断', 'X 排除（非业务）'
DATA_SHEETS = ['高置信自动', '复核建议', '人工裁决', '非业务排除']
SHEET_MN, SHEET_EX = '人工裁决', '说明_对账与降级'
NOBIZ_MARK = '；画像是否非业务表=是（环节8 排除判定翻转候选·留痕未改，见 MUL-49 修复记录）'
ANNOT49 = '〔MUL-49 依据升级 2026-11-05〕'
ANNOT51 = '〔MUL-51 非业务排除判定翻转 2026-11-06〕'
FIX_REF = '审计/修复记录_MUL-51_非业务排除判定翻转_环节8_数据目录挂载.csv'
EXCL_REF = '审计/非业务表排除清单_环节8_数据目录挂载.csv'
LEDGER_LABEL = '非业务排除判定翻转评审（MUL-51·2026-11-06）'
MD_SENT = '（注记引文 69/121 行句尾句号剥除＝非业务接排标记前的句读规范化，词句与画像零差异）'

asserts = []


def A(name, ok, detail):
    asserts.append((name, 'PASS' if ok else 'FAIL', detail))


def md5b(b):
    return hashlib.md5(b).hexdigest()


def git_blob(commit, rel):
    r = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (commit, rel)],
                       capture_output=True, check=True)
    return r.stdout


def git_quiet(commit, rel):
    return subprocess.run(['git', '-C', REPO, 'diff', '--quiet', commit, '--', rel]).returncode == 0


def norm_key(lib, tab):
    return (str(lib).strip().lower(), str(tab).strip().lower())


def s(v):
    return '（空）' if v is None else str(v)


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
                    out.append((sh, i + 1, j + 1, repr(ca)[:50], repr(cb)[:50]))
    return out


def load_profile():
    rows = list(csv.DictReader(open(REPO + '/' + PROFILE_REL, encoding='utf-8-sig')))
    info = {}
    for r in rows:
        kt = norm_key(r['数据库名'], r['表英文名称'])
        assert kt not in info, '画像键重复 %s' % (kt,)
        info[kt] = {'grade': r['依据分级'].strip(), 'note': r['依据说明'].strip(),
                    'nonbiz': r['是否非业务表'].strip(), 'system': r['所属系统'].strip()}
    return rows, info


def scan_marked(wb):
    """MUL-49 标记行（依据说明含 NOBIZ_MARK）；列语义以人工裁决 14 列面为准，异 sheet 命中即断言拦截。"""
    out = []
    for sh in DATA_SHEETS[:3]:
        ws = wb[sh]
        hdr = [c.value for c in ws[1]]
        il, it, inote = hdr.index('库名') + 1, hdr.index('表名') + 1, hdr.index('依据说明') + 1
        for ri in range(2, ws.max_row + 1):
            if NOBIZ_MARK in (ws.cell(ri, inote).value or ''):
                assert sh == SHEET_MN, '标记行出现在非人工裁决 sheet %s 行%d（列面语义未定义）' % (sh, ri)
                assert ANNOT49 in (ws.cell(ri, inote).value or ''), '标记行缺 MUL-49 注记 行%d' % ri
                out.append({'sheet': sh, 'row': ri,
                            'vals': [ws.cell(ri, c).value for c in range(1, ws.max_column + 1)]})
    out.sort(key=lambda m: m['row'])
    return out


def scan_upg(wb, pinfo):
    """MUL-49 全部升级行（依据说明含 MUL-49 注记），跨三 sheet 依据说明列按表头定位。"""
    out = []
    for sh in DATA_SHEETS[:3]:
        ws = wb[sh]
        hdr = [c.value for c in ws[1]]
        il, it, inote = hdr.index('库名') + 1, hdr.index('表名') + 1, hdr.index('依据说明') + 1
        for ri in range(2, ws.max_row + 1):
            n = ws.cell(ri, inote).value or ''
            if ANNOT49 in n:
                kt = norm_key(ws.cell(ri, il).value, ws.cell(ri, it).value)
                out.append({'key': kt, 'has_mark': NOBIZ_MARK in n, 'pr': pinfo[kt]})
    return out


def review(marked, pinfo, book_cnt):
    """逐键评审（r1-r4 全满足→翻转，否则维持）。返回 (verdicts, reasons)。"""
    verdicts, reasons = {}, {}
    for m in marked:
        kt = norm_key(m['vals'][0], m['vals'][1])
        if kt in verdicts:
            continue
        pr = pinfo[kt]
        note, nb = pr['note'], pr['nonbiz']
        r1 = nb == '是' and any(t in note for t in ('非业务', '技术实现', '判定', '判技术'))
        r2 = ('形态' in note) or ('同名先例' in note) or ('字段清单' in note)
        sig = {x['vals'][5] for x in marked if norm_key(x['vals'][0], x['vals'][1]) == kt}
        r3 = len(sig) == 1 and next(iter(sig)).startswith('五级通道全部未命中')
        r4 = book_cnt[kt] == sum(1 for x in marked if norm_key(x['vals'][0], x['vals'][1]) == kt)
        verdicts[kt] = '翻转' if (r1 and r2 and r3 and r4) else '维持'
        reasons[kt] = 'r1画像判定理由=%s／r2字段形态证据=%s／r3环节8零反证=%s／r4键行全覆盖=%s' % (
            '是' if r1 else '否', '是' if r2 else '否', '是' if r3 else '否', '是' if r4 else '否')
    return verdicts, reasons


def transform(wb, pinfo, verdicts):
    """在 wb 上执行翻转/维持＋说明面随动。幂等：标记行由 wb 现场重扫，成品重跑为 no-op。"""
    marked = scan_marked(wb)
    flips = [m for m in marked if verdicts.get(norm_key(m['vals'][0], m['vals'][1]), '翻转') == '翻转']
    keeps = [m for m in marked if verdicts.get(norm_key(m['vals'][0], m['vals'][1])) == '维持']
    if flips and keeps:
        raise AssertionError('翻转/维持混合批须先行索引重定位（本批评审结论维持=0）')
    chg = {'flips': flips, 'keeps': keeps, 'excl_append_rows': []}
    if not flips and not keeps:
        return chg  # no-op：成品重跑零改动
    wx = wb['非业务排除']
    for m in flips:
        kt = norm_key(m['vals'][0], m['vals'][1])
        pr = pinfo[kt]
        quote = pr['note'][len(pr['grade']) + 1:] if pr['note'].startswith(pr['grade'] + '：') else pr['note']
        note = ('X｜表画像「是否非业务表」=是（无基线外表扩范围画像 MUL-39·commit %s·QC PASS）MUL-51 评审判定成立——%s；'
                '环节8 侧零反证（冲突原因=五级通道全部未命中，MUL-49 升级前为 C 无据推断）；%s自人工裁决「%s」翻转为排除'
                '（MUL-49 升级档位作废，R-C1 库域挂接建议不再适用），行级前后值见 %s；C 类推断边界外，不参与级联匹配'
                % (PROFILE_COMMIT, quote, ANNOT51, m['vals'][12], FIX_REF))
        sugg = '翻转为排除（不入目录挂接流程）；MUL-51 评审翻转入册，明细同 %s（MUL-51 追加段）' % EXCL_REF
        chg['excl_append_rows'].append([m['vals'][0], m['vals'][1], m['vals'][2], m['vals'][3],
                                        m['vals'][4], GX, note, sugg])
    for m in keeps:  # 本批 0 行；分支保留以保穷尽口径
        ws = wb[m['sheet']]
        inote = [c.value for c in ws[1]].index('依据说明') + 1
        old = ws.cell(m['row'], inote).value or ''
        assert ANNOT51 not in old, '维持注记重复 行%d' % m['row']
        ws.cell(m['row'], inote).value = old + '；' + ANNOT51 + '维持挂接（评审不成立），销项见 ' + FIX_REF
    if flips:
        wm = wb[SHEET_MN]
        for m in sorted(flips, key=lambda x: -x['row']):
            wm.delete_rows(m['row'])
        for row8 in chg['excl_append_rows']:
            wx.append(row8)

    # ---- 说明面随动（计数行按数据面重算；注记行纯追加带幂等闸；仅在有数据面变更时执行）----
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
    assert gA + gB + gC + gX == 1958, '四档合计漂移'
    n_flip, n_keep = len(flips), len(keeps)
    flip_keys = {norm_key(f['vals'][0], f['vals'][1]) for f in flips}
    sheet_cnt = {sh: sum(grades[sh].values()) for sh in DATA_SHEETS}
    xkeys = set()
    il, it = [c.value for c in wx[1]].index('库名') + 1, [c.value for c in wx[1]].index('表名') + 1
    for ri in range(2, wx.max_row + 1):
        xkeys.add(norm_key(wx.cell(ri, il).value, wx.cell(ri, it).value))
    a_leave = sum(1 for f in flips if f['vals'][12] == GA)
    b_leave = sum(1 for f in flips if f['vals'][12] == GB)

    new11 = ('高置信自动 %d＋复核建议 %d＋人工裁决 %d＝%d＝输入 1,958−非业务 %d ✓'
             '（full 键双射，断言 A14；MUL-51 翻转 %d 行移入非业务排除）') % (
        sheet_cnt['高置信自动'], sheet_cnt['复核建议'], sheet_cnt[SHEET_MN],
        sheet_cnt['高置信自动'] + sheet_cnt['复核建议'] + sheet_cnt[SHEET_MN], gX, n_flip)
    new13 = ('A 有据 %d（高%d/复%d/人%d）｜B 弱据 %d（高%d/复%d/人%d）｜C 无据推断 %d（全在人工）'
             '｜X 排除（非业务） %d（簿内「非业务排除」sheet，含 MUL-51 翻转 %d）｜四档合计 %d=1,958 全键') % (
        gA, grades['高置信自动'][GA], grades['复核建议'][GA], grades[SHEET_MN][GA],
        gB, grades['高置信自动'][GB], grades['复核建议'][GB], grades[SHEET_MN][GB],
        gC, gX, n_flip, gA + gB + gC + gX)
    new83 = ('自动=≥85 且无否决（本域 %d 行）；复核=70-84（%d 行）；人工=<70 或触发防线'
             '（%d 行；MUL-51 非业务判定翻转 %d 行移出至「非业务排除」）') % (
        sheet_cnt['高置信自动'], sheet_cnt['复核建议'], sheet_cnt[SHEET_MN], n_flip)
    for rex in range(1, we.max_row + 1):
        lab = we.cell(rex, 1).value
        if lab == '排除规则':
            cur = we.cell(rex, 2).value or ''
            if 'MUL-51 非业务排除判定翻转评审' not in cur:
                we.cell(rex, 2).value = cur + (
                    '；MUL-51 非业务排除判定翻转评审（2026-11-06）：扩范围画像非业务判定成立 %d 键/%d 行自人工裁决翻转追加，'
                    '现 %d 库表键 → %d full 键（追加段同 排除清单 CSV）' % (len(flip_keys), n_flip, len(xkeys), gX))
        elif lab == '三 sheet 对账':
            we.cell(rex, 2).value = new11
        elif lab == '建议依据三档计数':
            we.cell(rex, 2).value = new13
        elif lab == '双卡阈值':
            we.cell(rex, 2).value = new83
        elif lab == '生成':
            cur = we.cell(rex, 2).value or ''
            if '第4版 mount-matcher（MUL-51' not in cur:
                we.cell(rex, 2).value = cur + (
                    '；第4版 mount-matcher（MUL-51 非业务排除判定翻转评审：%d 键评审翻转 %d 行，本簿基线 %s 原位变更，'
                    '执行脚本与修复/自检记录＝20261105_数据目录挂载任务/审计/）' % (len(flip_keys), n_flip, XLSX_COMMIT))
    if not any(we.cell(r, 1).value == LEDGER_LABEL for r in range(1, we.max_row + 1)):
        doc = ('MUL-49 边界留痕①销项：升级行中画像判非业务表=是 %d 行/%d 键（含 A 档 3 行 2 键全量：bdc_robot.user×2＋image_ai.user）'
               '逐键评审——画像判定成立（无基线外表扩范围画像 commit %s QC PASS：判定理由标记 83/83＋字段形态/同名先例证据 83/83）'
               '且环节8 侧零反证（冲突原因=五级通道全部未命中 %d/%d，MUL-49 升级前均为 C 无据推断）'
               '且键行全覆盖（%d 键簿内行数=标记行数，无部分翻转键）→ %d 键 %d 行全量翻转 X 排除、维持 %d 键：'
               '人工裁决→非业务排除 sheet 追加（身份五列逐格承袭），移出簿面的冲突原因/涉及候选/最高通道/分值/证据链/备注'
               '六列全量前值落 %s；MUL-49 升级档位（A 有据 %d 行/B 弱据 %d 行）作废、R-C1 库域挂接建议对 %d 行不再适用；'
               '非业务表排除清单 CSV 追加 %d 行（库表键 180→%d）；四档 A547→%d／B197→%d／C940 不变／X274→%d＝%d 不变；'
               '三 sheet 对账 %d＋%d＋%d＝%d＝1,958−%d；C 类库表分布零变动（C 行未触碰）；'
               'MUL-49 台账行 92「留痕未改」口径经本评审 supersede（历史留痕不回改）；零写库') % (
            n_flip, len(flip_keys), PROFILE_COMMIT, n_flip, n_flip, len(flip_keys), len(flip_keys), n_flip, n_keep,
            FIX_REF, a_leave, b_leave, n_flip, n_flip, len(xkeys), gA, gB, gX, gA + gB + gC + gX,
            sheet_cnt['高置信自动'], sheet_cnt['复核建议'], sheet_cnt[SHEET_MN],
            sheet_cnt['高置信自动'] + sheet_cnt['复核建议'] + sheet_cnt[SHEET_MN], gX)
        we.append([LEDGER_LABEL, doc])
    return chg


def excl_csv_append(flips, pinfo):
    """排除清单 CSV 追加翻转行（幂等：MUL-51 追加段在案即跳过）。返回是否写入。"""
    path = REPO + '/' + EXCLCSV_REL
    raw = open(path, 'rb').read()
    if 'MUL-51 追加段'.encode('utf-8') in raw:
        return False
    assert raw.endswith(b'\r\n') and raw.count(b'\r\n') == 275, '排除清单基线异常'
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\r\n')
    for m in flips:
        kt = norm_key(m['vals'][0], m['vals'][1])
        w.writerow([m['vals'][0], m['vals'][1], m['vals'][2], m['vals'][3], m['vals'][4], pinfo[kt]['system'],
                    '表画像是否非业务表=是（无基线外表扩范围画像 MUL-39·commit %s）；MUL-51 逐键评审判定成立→翻转排除；'
                    '直接出流程不参与匹配（MUL-51 追加段）' % PROFILE_COMMIT])
    open(path, 'ab').write(buf.getvalue().encode('utf-8'))
    return True


def md_secondary():
    """次要项：MUL-49 审计说明 §2 补一句括注（幂等）。返回是否写入。"""
    path = REPO + '/' + MD49_REL
    txt = open(path, encoding='utf-8').read()
    if MD_SENT in txt:
        return False
    anchor = '（U9：121/121 纯追加、注记含画像 commit 与档位）。'
    assert txt.count(anchor) == 1, '§2 锚句不唯一'
    open(path, 'w', encoding='utf-8').write(txt.replace(anchor, anchor + MD_SENT))
    return True


def main():
    # ===== W1 输入基线（四件钉死＋工作区零漂移＋HEAD 无前移）=====
    xmd5, pmd5 = md5b(open(REPO + '/' + XLSX_REL, 'rb').read()), md5b(open(REPO + '/' + PROFILE_REL, 'rb').read())
    A('W1_输入基线四钉死（xlsx=70c5485 md5／画像=6abd034 md5／键清单CSV=70c5485／QC脚本=cbe263c·工作区零漂移）',
      git_quiet(XLSX_COMMIT, XLSX_REL) and git_quiet(PROFILE_COMMIT, PROFILE_REL)
      and git_quiet(KEYCSV_COMMIT, KEYCSV_REL) and git_quiet(QCSCRIPT_COMMIT, QCSCRIPT_REL)
      and xmd5 == XLSX_MD5 and pmd5 == PROFILE_MD5,
      'xlsx md5=%s／画像 md5=%s／四件 git diff --quiet 全 0' % (xmd5, pmd5))
    head_last = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h', '--', XLSX_REL],
                               capture_output=True, text=True, check=True).stdout.strip()
    A('W1b_环节8 现行 HEAD 实取＝基线 commit（无前移）', head_last == XLSX_COMMIT, 'git log -1=%s' % head_last)

    prows, pinfo = load_profile()
    keycsv = list(csv.reader(open(REPO + '/' + KEYCSV_REL, encoding='utf-8-sig')))
    keys83 = [k for k in next(r for r in keycsv if r[0].startswith('附:非业务=是升级行键清单'))[2].split('；') if k.strip()]
    k83 = {tuple(k.split('.', 1)) for k in keys83}

    wb0 = openpyxl.load_workbook(io.BytesIO(git_blob(XLSX_COMMIT, XLSX_REL)))
    base = snapshot(wb0)
    marked0 = scan_marked(wb0)
    book_cnt = Counter()
    for sh in DATA_SHEETS:
        ws = wb0[sh]
        hdr = [c.value for c in ws[1]]
        il, it = hdr.index('库名') + 1, hdr.index('表名') + 1
        for ri in range(2, ws.max_row + 1):
            book_cnt[norm_key(ws.cell(ri, il).value, ws.cell(ri, it).value)] += 1

    # ===== W2 83 键闭合对账（附页==标记==画像A/B∧非业务·iff·A 档全量）=====
    mk = {norm_key(m['vals'][0], m['vals'][1]) for m in marked0}
    upg = scan_upg(wb0, pinfo)
    iff = all(u['has_mark'] == (u['pr']['nonbiz'] == '是') for u in upg)
    a_rows = [m for m in marked0 if m['vals'][12] == GA]
    a_keys = {norm_key(m['vals'][0], m['vals'][1]) for m in a_rows}
    A('W2_83键闭合对账（附页83键==标记键==升级行标记集·97行/83键·iff双向121行·A档3行2键全量）',
      len(keys83) == 83 and len(k83) == 83 and len(marked0) == 97 and len(mk) == 83
      and mk == k83 and iff and len(upg) == 121
      and len(a_rows) == 3 and a_keys == {('bdc_robot', 'user'), ('image_ai', 'user')},
      '附页%d（唯一%d）／标记行%d 键%d／升级行%d iff=%s／A 档 %d 行 %d 键（bdc_robot.user×2＋image_ai.user）' % (
          len(keys83), len(k83), len(marked0), len(mk), len(upg), iff, len(a_rows), len(a_keys)))

    # ===== 评审（r1-r4 逐键，翻转/维持穷尽）=====
    verdicts, reasons = review(marked0, pinfo, book_cnt)
    n_flip = sum(1 for v in verdicts.values() if v == '翻转')
    n_keep = sum(1 for v in verdicts.values() if v == '维持')
    flip_rows = sum(1 for m in marked0 if verdicts[norm_key(m['vals'][0], m['vals'][1])] == '翻转')
    A('W3_翻转/维持穷尽（83 键各恰一结论：翻转%d＋维持%d＝83·翻转行=%d·无悬空）' % (n_flip, n_keep, flip_rows),
      len(verdicts) == 83 and n_flip + n_keep == 83 and n_flip == 83 and n_keep == 0 and flip_rows == 97,
      '翻转 %d 键/%d 行／维持 %d 键（每键 r1-r4 理由落自检附页）' % (n_flip, flip_rows, n_keep))
    r_ok = sum(1 for k in verdicts if reasons[k].count('=是') == 4)
    A('W4_评审证据核验（r1判定理由83/83·r2字段形态/先例证据83/83·r3环节8零反证97/97·r4键行全覆盖83/83）',
      r_ok == 83,
      'r1-r4 全满足键=%d/83；r3 零反证=冲突原因唯一值「五级通道全部未命中：表画像未覆盖且级联无命中证据」' % r_ok)

    # ===== 变换（fresh×2＋成品重跑 no-op）=====
    wb1 = openpyxl.load_workbook(io.BytesIO(git_blob(XLSX_COMMIT, XLSX_REL)))
    chg1 = transform(wb1, pinfo, verdicts)
    wb2 = openpyxl.load_workbook(io.BytesIO(git_blob(XLSX_COMMIT, XLSX_REL)))
    transform(wb2, pinfo, verdicts)
    d2 = grid_diff(snapshot(wb1), snapshot(wb2))
    snap1 = snapshot(wb1)
    transform(wb1, pinfo, verdicts)  # 成品重跑 no-op
    d3 = grid_diff(snap1, snapshot(wb1))
    A('W8_双跑幂等（fresh×2 全格零差＋成品重跑 no-op 零格差）', len(d2) == 0 and len(d3) == 0,
      'fresh×2 差=%d／no-op 差=%d' % (len(d2), len(d3)))
    after = snapshot(wb1)

    # ===== W5 数据面零旁损（行序全等证明）=====
    ok_hs = after['高置信自动'] == base['高置信自动']
    ok_fs = after['复核建议'] == base['复核建议']
    marked_pos = {m['row'] - 1 for m in marked0}
    ok_mn = after[SHEET_MN] == [r for i, r in enumerate(base[SHEET_MN]) if i not in marked_pos]
    ok_x = after['非业务排除'] == base['非业务排除'] + chg1['excl_append_rows']
    carry = all(list(row8[0:5]) == [m['vals'][i] for i in range(5)]
                for row8, m in zip(chg1['excl_append_rows'], chg1['flips']))
    ok_fmt = all(r[5] == GX and ANNOT51 in r[6] and PROFILE_COMMIT in r[6] and 'MUL-51' in r[7]
                 for r in chg1['excl_append_rows'])
    A('W5_数据面零旁损（高置信/复核全等·人工裁决=基线删97行·X=基线+97追加·身份五列逐格承袭·X列面口径受控）',
      ok_hs and ok_fs and ok_mn and ok_x and carry and ok_fmt and len(chg1['flips']) == 97 and len(chg1['keeps']) == 0,
      '高置信等=%s／复核等=%s／人工行 %d→%d（恰删 %d）／X 行 %d→%d／承袭=%s／X 格式=%s' % (
          ok_hs, ok_fs, len(base[SHEET_MN]) - 1, len(after[SHEET_MN]) - 1,
          len(base[SHEET_MN]) - len(after[SHEET_MN]), len(base['非业务排除']) - 1,
          len(after['非业务排除']) - 1, carry, ok_fmt))

    # ===== W6 四档计数（独立重算）=====
    tot2, per = Counter(), {}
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
        per[sh] = dict(cc)
    A('W6_四档新计数（A544/B103/C940/X371=1958·人档 A12/B77/C940·高 A13/B10·复 A519/B16·全簿行仍1958）',
      tot2 == {GA: 544, GB: 103, GC: 940, GX: 371} and per[SHEET_MN] == {GA: 12, GB: 77, GC: 940}
      and per['高置信自动'] == {GA: 13, GB: 10} and per['复核建议'] == {GA: 519, GB: 16}
      and sum(len(after[sh]) - 1 for sh in DATA_SHEETS) == 1958,
      '四档=%s／人工=%s／高置信=%s／复核=%s／全簿=%d' % (
          dict(tot2), per[SHEET_MN], per['高置信自动'], per['复核建议'],
          sum(len(after[sh]) - 1 for sh in DATA_SHEETS)))

    # ===== W7 说明面随动（恰 7 格＋计数与数据面独立重算对账）=====
    exd = grid_diff({SHEET_EX: base[SHEET_EX]}, {SHEET_EX: after[SHEET_EX]})
    got = {(r, c) for (_, r, c, _, _) in exd}
    expect_cells = {(10, 2), (11, 2), (13, 2), (83, 2), (91, 2), (93, 1), (93, 2)}
    ok_c = all(after[SHEET_EX][r - 1][1] == base[SHEET_EX][r - 1][1] for r in range(14, 66))
    hs_n, fs_n, mn_n = len(after['高置信自动']) - 1, len(after['复核建议']) - 1, len(after[SHEET_MN]) - 1
    x_n = len(after['非业务排除']) - 1
    exp11 = ('高置信自动 %d＋复核建议 %d＋人工裁决 %d＝%d＝输入 1,958−非业务 %d ✓'
             '（full 键双射，断言 A14；MUL-51 翻转 %d 行移入非业务排除）') % (
        hs_n, fs_n, mn_n, hs_n + fs_n + mn_n, x_n, x_n - 274)
    exp13 = ('A 有据 %d（高%d/复%d/人%d）｜B 弱据 %d（高%d/复%d/人%d）｜C 无据推断 %d（全在人工）'
             '｜X 排除（非业务） %d（簿内「非业务排除」sheet，含 MUL-51 翻转 %d）｜四档合计 %d=1,958 全键') % (
        tot2[GA], per['高置信自动'][GA], per['复核建议'][GA], per[SHEET_MN][GA],
        tot2[GB], per['高置信自动'][GB], per['复核建议'][GB], per[SHEET_MN][GB],
        tot2[GC], tot2[GX], x_n - 274, 1958)
    exp83 = ('自动=≥85 且无否决（本域 %d 行）；复核=70-84（%d 行）；人工=<70 或触发防线'
             '（%d 行；MUL-51 非业务判定翻转 %d 行移出至「非业务排除」）') % (hs_n, fs_n, mn_n, x_n - 274)
    b10 = after[SHEET_EX][9][1]
    m10 = re.search(r'现 (\d+) 库表键 → (\d+) full 键', b10)
    xk2 = {norm_key(r[0], r[1]) for r in after['非业务排除'][1:]}
    ok_ledger = after[SHEET_EX][92][0] == LEDGER_LABEL and 'supersede' in after[SHEET_EX][92][1]
    A('W7_说明面随动（恰7格：行10/11/13/83/91＋新台账行93·C类分布52格零变·B10/B11/B13/B83 与数据面独立重算全等）',
      got == expect_cells and ok_c and after[SHEET_EX][10][1] == exp11 and after[SHEET_EX][12][1] == exp13
      and after[SHEET_EX][82][1] == exp83 and m10 and int(m10.group(1)) == len(xk2) and int(m10.group(2)) == x_n
      and len(xk2) == 263 and ok_ledger,
      '变动格=%s／C类分布零变=%s／B11,B13,B83 独立重算全等=%s／B10 解析 %s库表键/%d full 键（实测 %d/%d）／台账行=%s' % (
          sorted(got), ok_c, after[SHEET_EX][10][1] == exp11 and after[SHEET_EX][12][1] == exp13
          and after[SHEET_EX][82][1] == exp83, m10.group(1) if m10 else '?', int(m10.group(2)) if m10 else -1,
          len(xk2), x_n, ok_ledger))

    # ===== 落盘＋保真 =====
    out = REPO + '/' + XLSX_REL
    wb1.save(out)
    d13 = grid_diff(snap1, snapshot(openpyxl.load_workbook(out)))
    A('W9_落盘保真（重读零差）', len(d13) == 0, '重读格差=%d' % len(d13))
    new_md5 = md5b(open(out, 'rb').read())

    # ===== W10 排除清单追加 =====
    wrote1 = excl_csv_append(chg1['flips'], pinfo)
    wrote2 = excl_csv_append(chg1['flips'], pinfo)
    erows = list(csv.reader(open(REPO + '/' + EXCLCSV_REL, encoding='utf-8-sig')))
    excl_keys_after = {norm_key(r[0], r[1]) for r in erows[1:]}
    add_seg = [r for r in erows[1:] if 'MUL-51 追加段' in r[6]]
    A('W10_排除清单追加（274→371 行·库表键→263·追加段 97 行=83 键全对账·重跑不重复写）',
      wrote1 and not wrote2 and len(erows) == 372 and len(excl_keys_after) == 263 and len(add_seg) == 97
      and {norm_key(r[0], r[1]) for r in add_seg} == {norm_key(m['vals'][0], m['vals'][1]) for m in chg1['flips']},
      '数据行 %d→%d／库表键 %d／MUL-51 追加段 %d 行＝翻转键全对账／二次调用零写入=%s' % (
          274, len(erows) - 1, len(excl_keys_after), len(add_seg), not wrote2))

    # ===== W12 次要项括注 =====
    stripped69 = sum(1 for u in upg if u['pr']['nonbiz'] == '是'
                     and u['pr']['note'].split('：', 1)[1].rstrip().endswith('。'))
    md1 = md_secondary()
    md2 = md_secondary()
    mdtxt = open(REPO + '/' + MD49_REL, encoding='utf-8').read()
    A('W12_次要项括注（§2 恰 1 句插入·词句与派发单逐字一致·69/121 剥除数独立复算吻合·重跑不重复写）',
      md1 and not md2 and mdtxt.count(MD_SENT) == 1 and stripped69 == 69,
      '插入=%s／二次零写=%s／括注出现 %d 次／69/121 复算=%d' % (md1, not md2, mdtxt.count(MD_SENT), stripped69))

    # ===== W11 零写库 =====
    src = open(REPO + '/' + THIS_REL, encoding='utf-8').read()
    tokens = ['pymy' + 'sql', 'sqlal' + 'chemy', 'psy' + 'copg', 'sqlit' + 'e3', 'requ' + 'ests', 'urll' + 'ib',
              'cu' + 'rl ', 'wg' + 'et ', 'sock' + 'et', 'subp' + 'rocess.run([\'curl']
    bad = [t for t in tokens if t in src]
    A('W11_零写库 token 扫描（无数据库/网络写入通道·写入面=产物xlsx＋排除清单CSV＋MUL-49审计说明md＋修复/自检CSV）',
      not bad, '命中=%s' % (bad or '空'))

    # ===== 修复记录（每一翻转前后值全落盘）=====
    with open(FIX_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['序号', '环节', '文件', '对象(库.表@数据源)', '前值', '后值', '证据/字段源', '分级', '执行'])
        for i, (m, row8) in enumerate(zip(chg1['flips'], chg1['excl_append_rows']), 1):
            kt = norm_key(m['vals'][0], m['vals'][1])
            before = ('人工裁决 行%d（14列全量）｜库名=%s｜表名=%s｜数据源类型=%s｜数据源名称=%s｜表中文名=%s｜冲突原因=%s'
                      '｜涉及候选=%s｜最高通道=%s｜分值=%s｜证据链=%s｜备注=%s｜建议=%s｜建议依据=%s｜依据说明=%s') % (
                m['row'], s(m['vals'][0]), s(m['vals'][1]), s(m['vals'][2]), s(m['vals'][3]), s(m['vals'][4]),
                s(m['vals'][5]), s(m['vals'][6]), s(m['vals'][7]), s(m['vals'][8]), s(m['vals'][9]), s(m['vals'][10]),
                s(m['vals'][11]), s(m['vals'][12]), s(m['vals'][13]))
            after_v = ('非业务排除 sheet 行%d｜身份五列（库名/表名/数据源类型/数据源名称/表中文名）原值逐格承袭未变'
                       '｜建议依据=%s｜建议=%s｜依据说明=%s；冲突原因/涉及候选/最高通道/分值/证据链/备注六列随行移出簿面'
                       '（X sheet 无该列面），全量前值见本行前值栏') % (
                len(base['非业务排除']) + i, row8[5], row8[7], row8[6])
            w.writerow([i, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx',
                        '%s.%s@%s' % (m['vals'][0], m['vals'][1], m['vals'][3] or '（空源）'),
                        before, after_v,
                        '画像 6abd034 依据说明（%s档）＋r1-r4 评审：%s' % (pinfo[kt]['grade'], reasons[kt]),
                        '排除判定翻转', 'mount-matcher·MUL-51'])
        we0, we1 = base[SHEET_EX], after[SHEET_EX]
        for j, rex in enumerate((10, 11, 13, 83, 91), 98):
            w.writerow([j, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx 说明sheet 行%d「%s」' % (rex, we0[rex - 1][0]),
                        we0[rex - 1][1], we1[rex - 1][1], '说明面计数/注记随数据面重算（本簿 MUL-33/47/49 既有实践）',
                        '说明页随动', 'mount-matcher·MUL-51'])
        w.writerow([103, '环节8', '产物/环节8_挂接方案_数据目录挂载.xlsx 说明sheet 新增台账行93', '—', we1[92][1],
                    'MUL-51 翻转评审台账（评审口径/四档前后/MUL-49 边界① supersede）', '台账追加', 'mount-matcher·MUL-51'])
        w.writerow([104, '环节8', '审计/非业务表排除清单_环节8_数据目录挂载.csv', '274 行（180 库表键，止于 MUL-47 批次B）',
                    '追加 97 行（MUL-51 追加段，83 键）→371 行/263 库表键', '排除规则行10 引用的逐键清单随动',
                    '排除清单追加', 'mount-matcher·MUL-51'])
        w.writerow([105, '环节8', '20261105_无基线外表扩范围画像/审计/环节8_依据升级回填_无基线外表扩范围_审计说明.md §2', '—',
                    MD_SENT, 'MUL-49 QC 次要项销项（P1②随批不立微任务）；69/121 独立复算吻合（W12）',
                    '次要项括注', 'mount-matcher·MUL-51'])

    # ===== 自检记录 =====
    n_fail = sum(1 for _, r, _ in asserts if r == 'FAIL')
    with open(SELF_CSV, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['断言', '结果', '明细'])
        for name, res, det in asserts:
            w.writerow([name, res, det])
        w.writerow(['附:83键评审结论清单(翻转83/维持0)', '',
                    '；'.join('%s.%s=%s（%s）' % (k[0], k[1], verdicts[k], reasons[k]) for k in sorted(verdicts))])
        w.writerow(['附:97翻转行原行号(人工裁决·升序)', '',
                    '；'.join('行%d:%s.%s' % (m['row'], m['vals'][0], m['vals'][1]) for m in chg1['flips'])])
        w.writerow(['附:四档前后', '', 'A547→544／B197→103／C940 不变／X274→371＝1,958 不变（高置信23＋复核535＋人工1029＋排除371）'])
        w.writerow(['附:产物md5', '', new_md5])
        w.writerow(['附:输入md5', '', 'xlsx基线=%s（70c5485）／画像=%s（6abd034）' % (XLSX_MD5, PROFILE_MD5)])
        w.writerow(['附:零写库声明', '',
                    '本脚本仅读 git blob/CSV/XLSX/MD 并写 产物xlsx＋排除清单CSV＋MUL-49审计说明md＋修复/自检CSV×2；无任何数据库/网络写入通道'])
    print('断言总数 %d，FAIL %d；产物 md5=%s' % (len(asserts), n_fail, new_md5))
    for name, res, det in asserts:
        print('%-4s %s | %s' % (res, name, det))
    return 0 if n_fail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
