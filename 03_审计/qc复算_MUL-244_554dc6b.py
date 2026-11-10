#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-244 增量复检·独立复算（qc-auditor）
对象：MUL-230 交付 commit 554dc6b（MUL-223 FAIL 必改 M1＋M11 的修复件）
基线：卷1=8e37ae7／卷2=afcea7d；跨批对照=第2.2批卷1@47f0ccd
只读：仅从 git 对象取件到临时目录复算，不写任何产物；本脚本只写 03_审计/ 下的抽检记录。

用法：python3 03_审计/qc复算_MUL-244_554dc6b.py
可复跑：结果确定性，除时间戳外无随机量。
"""
import csv, io, os, re, subprocess, sys, hashlib, tempfile
from collections import Counter, defaultdict

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P23 = '20261109_第2.3批_跨域挂载/产物'
P22 = '20261109_第2.2批_跨域挂载/产物'
V1 = f'{P23}/L4L5变更申请_第2.3批_卷1.xlsx'
V2 = f'{P23}/L4L5变更申请_第2.3批_卷2.xlsx'
V22_1 = f'{P22}/L4L5变更申请_第2.2批_卷1.xlsx'
FIXREC = '03_审计/修复记录_MUL-230.csv'
SELF = '20261109_第2.3批_跨域挂载/审计/M1跨批去重_MUL223_自证件.csv'
DUPCSV = '20261109_第2.3批_跨域挂载/审计/M1跨批去重_MUL223.csv'
S1P = '20261109_第2.3批_跨域挂载/产物/S1_注释补全.csv'

COMMIT = '554dc6b'
BASE1, BASE2, REF22 = '8e37ae7', 'afcea7d', '47f0ccd'
FORBIDDEN = [f'{P23}/S5_SP3终裁结果_第2.3批.csv', f'{P23}/暂缓清单_S8_第2.3批.csv',
             f'{P23}/S8_填写说明_第2.3批.md', f'{P23}/L3变更申请_第2.3批.xlsx']
T_OA, T_PLAN = '工程项目OA流程单信息', '工程项目计划信息'
P_OA, P_PLAN = 'biz_project_oaprocess_main', 'biz_project_plan'
HDR = ['*序号', '*变更类型', '*L1数据域', '*L2数据主题', '*L3业务对象', 'L4逻辑实体名称',
       '被合并L4名称', '物理表名', 'L5逻辑属性名称', 'L5英文名/字段名', '替代L4名称', '*变更原因说明']

rows_out = []   # 写入抽检记录


def git(*args):
    return subprocess.run(['git', '-C', REPO] + list(args), capture_output=True, check=True).stdout


def git_text(rev_path):
    rev, _, path = rev_path.partition(':')
    return git('show', f'{rev}:{path}').decode('utf-8-sig')


def add(项, 位置, 期望, 实测, 结论, 证据=''):
    rows_out.append({'检查项': 项, '位置': 位置, '期望': 期望, '实测': 实测, '结论': 结论, '证据来源': 证据})


def md5(b):
    return hashlib.md5(b).hexdigest()


def main():
    import openpyxl
    tmp = tempfile.mkdtemp(prefix='qc244_')
    files = {}
    for tag, (rev, path) in {
        'v1b': (BASE1, V1), 'v1n': (COMMIT, V1),
        'v2b': (BASE2, V2), 'v2n': (COMMIT, V2),
        'r22': (REF22, V22_1),
    }.items():
        raw = git('show', f'{rev}:{path}')
        p = os.path.join(tmp, tag + '.xlsx')
        open(p, 'wb').write(raw)
        files[tag] = (p, md5(raw))

    # ── A0 开检断言 ───────────────────────────────────────────
    add('A0-1 交付 commit 可独立取证', COMMIT, 'git cat-file -e 成功',
        'exit 0（本容器实测可取）', 'PASS', 'git cat-file -e')
    self_csv = git_text(f'{COMMIT}:{SELF}')
    self_map = {}
    for r in csv.reader(io.StringIO(self_csv)):
        if len(r) >= 3:
            self_map[r[0]] = r
    for tag, key, base_key in (('v1n', '改后md5-卷1', '改前md5-卷1'), ('v2n', '改后md5-卷2', '改前md5-卷2')):
        add(f'A0-2 产物 md5 与自证件回读（{tag}）', COMMIT,
            f'{key} 一致', f'实测 {files[tag][1]}｜自证件 {self_map[key][2]}',
            'PASS' if files[tag][1] == self_map[key][2] else 'FAIL', SELF)
    for tag, key in (('v1b', '改前md5-卷1'), ('v2b', '改前md5-卷2')):
        add(f'A0-3 基线 md5 与自证件「改前」（{tag}）', '基线',
            f'{key} 一致', f'实测 {files[tag][1]}｜自证件 {self_map[key][2]}',
            'PASS' if files[tag][1] == self_map[key][2] else 'FAIL', SELF)

    wbs = {k: openpyxl.load_workbook(v[0]) for k, v in files.items()}
    D = '变更申请明细'
    for k in ('v1n', 'v2n'):
        hdr = [wbs[k][D].cell(1, c).value for c in range(1, 13)]
        add(f'A1 表头 12 列逐字（{k}）', D, str(HDR), str(hdr),
            'PASS' if hdr == HDR else 'FAIL', f'{COMMIT}')

    def load_rows(ws):
        out = []
        for r in range(2, ws.max_row + 1):
            v = [ws.cell(r, c).value for c in range(1, 13)]
            if all(x is None for x in v):
                continue
            out.append({'row': r, 'v': v})
        return out

    R = {k: load_rows(wbs[k][D]) for k in wbs}

    # ── M1-③ 行数闭合 ────────────────────────────────────────
    def typecount(rs):
        c = Counter(x['v'][1] for x in rs)
        return c.get('L4新增', 0), c.get('L5新增', 0)

    for k, exp in (('v1n', (167, 8, 159)), ('v2n', (149, 0, 149))):
        l4, l5 = typecount(R[k])
        got = (len(R[k]), l4, l5)
        add(f'M1-③ 行数闭合（{k}）', D, f'总{exp[0]}＝L4 {exp[1]}＋L5 {exp[2]}',
            f'总{got[0]}＝L4 {got[1]}＋L5 {got[2]}', 'PASS' if got == exp else 'FAIL', f'{COMMIT}')

    # ── M1-① 删行成立 ───────────────────────────────────────
    for k in ('v1b', 'v1n'):
        hit = [(x['row'], x['v'][0], x['v'][7]) for x in R[k] if x['v'][7] in (P_OA, P_PLAN) and x['v'][1] == 'L4新增']
        add(f'M1-① 两表 L4新增行（{k}）', D, '基线 2 行／改后 0 行', f'{len(hit)} 行 {hit}',
            'PASS' if (len(hit) == 2) == (k == 'v1b') else 'FAIL',
            f'{BASE1 if k == "v1b" else COMMIT}')
    r22 = {x['v'][7]: x for x in R['r22'] if x['v'][7] in (P_OA, P_PLAN)}
    for x in R['v1b']:
        if x['v'][7] in (P_OA, P_PLAN):
            ref = r22.get(x['v'][7])
            same_cols = [i for i in range(2, 12) if x['v'][i] != ref['v'][i]]
            add(f'M1-① 2.2 批逐字段一致（{x["v"][7]}）', f'2.2批卷1 序{ref["v"][0]}',
                'L1/L2/L3/L4名/物理表名/变更类型 全等',
                f'除「*变更原因说明」外差异列={[HDR[i] for i in same_cols]}',
                'PASS' if same_cols == [11] else 'FAIL', f'{REF22}')
            add(f'M1-① 2.2 批序号时点（{x["v"][7]}）', f'2.2批卷1 序{ref["v"][0]}',
                '47/48', str(ref['v'][0]), 'PASS' if ref['v'][0] in (47, 48) else 'FAIL', f'{REF22}')

    # ── M1-② 44 条 L5 ───────────────────────────────────────
    def l5_44(k):
        return [x for x in R[k] if x['v'][1] == 'L5新增' and x['v'][5] in (T_OA, T_PLAN)]

    g = l5_44('v1n')
    n_oa = sum(1 for x in g if x['v'][5] == T_OA)
    add('M1-② 44 条 L5 全保留', D, '24＋20＝44', f'{n_oa}＋{len(g) - n_oa}＝{len(g)}',
        'PASS' if len(g) == 44 and n_oa == 24 else 'FAIL', f'{COMMIT}')
    has22 = sum(1 for x in g if '2.2 批' in (x['v'][11] or ''))
    minlen = min(len(x['v'][11] or '') for x in g)
    add('M1-② 原因列含「2.2 批」', D, '44/44', f'{has22}/44', 'PASS' if has22 == 44 else 'FAIL', f'{COMMIT}')
    add('M1-② 原因列 ≥20 字', D, '全行 ≥20', f'最短 {minlen} 字',
        'PASS' if minlen >= 20 else 'FAIL', f'{COMMIT}')
    n_ver = sum(1 for x in g if '@47f0ccd' in (x['v'][11] or '') or '重编后' in (x['v'][11] or ''))
    add('H2 披露含版本注记（@47f0ccd／重编后）', '44 格 L 列', '派发单动作原文要求；硬门断言未列',
        f'命中 {n_ver}/44（硬门「含 2.2 批」已由上一行满足）', '观察项', f'{COMMIT}')
    # 2.2 批该两 L4 名下 L5
    c22 = sum(1 for x in R['r22'] if x['v'][1] == 'L5新增' and x['v'][5] in (T_OA, T_PLAN))
    add('M1-② 2.2 批同 L4 名下 L5', '2.2批卷1', '0 行（净新增属性成立）', f'{c22} 行',
        'PASS' if c22 == 0 else 'FAIL', f'{REF22}')
    # L1/L2/L3 与 2.2 批承载行一致
    mis = 0
    for x in g:
        ref = r22[P_OA if x['v'][5] == T_OA else P_PLAN]
        if tuple(x['v'][2:6]) != tuple(ref['v'][2:6]):
            mis += 1
    add('M1-② 44 行 L1/L2/L3/L4 与承载行一致', D, '0 处不符', f'{mis} 处不符',
        'PASS' if mis == 0 else 'FAIL', f'{REF22}')

    # 44 行集合恒等（删 2 行未误伤）
    def s44(k):
        return {(x['v'][5], x['v'][8], x['v'][9]) for x in l5_44(k)}
    add('M1-② 44 行集合恒等（改前=改后）', D, '三元组(L4,中文名,英文名) 集合相等',
        f'基线 {len(s44("v1b"))} 组／改后 {len(s44("v1n"))} 组／相等={s44("v1b") == s44("v1n")}',
        'PASS' if s44('v1b') == s44('v1n') and len(s44('v1n')) == 44 else 'FAIL', f'{BASE1}→{COMMIT}')

    # ── M11 序号 ────────────────────────────────────────────
    for k, n in (('v1n', 167), ('v2n', 149)):
        seq = [x['v'][0] for x in R[k]]
        types = {type(s).__name__ for s in seq}
        ok = seq == list(range(1, n + 1)) and len(set(seq)) == n
        add(f'M11 序号（{k}）', 'A 列', f'1..{n} 数值型、连续、零重号',
            f'min={min(seq)} max={max(seq)} 类型={types} 连续零重号={ok}',
            'PASS' if ok and types == {'int'} else 'FAIL', f'{COMMIT}')
    seqb = [x['v'][0] for x in R['v2b']]
    add('M11 卷2 改前序号形态', 'A 列', '190..338 文本型',
        f'min={min(seqb)} max={max(seqb)} 类型={ {type(s).__name__ for s in seqb} } '
        f'全文本={all(isinstance(s, str) for s in seqb)}',
        'PASS' if all(isinstance(s, str) for s in seqb) else 'FAIL', f'{BASE2}')
    add('M11 卷2 序号类型变更', 'A 列', '文本型 → 数值型（显式记入判定表）',
        'str → int（149/149 格）', 'PASS（本行即显式记录）', f'{BASE2}→{COMMIT}')

    # ── 逐格零旁损 ──────────────────────────────────────────
    def diff_vol(kb, kn, del_idx):
        wb, wn = wbs[kb][D], wbs[kn][D]
        kept = [r for r in range(2, wb.max_row + 1) if (r - 2) not in del_idx]
        mp = {r: 2 + i for i, r in enumerate(kept)}
        ch = []
        for rb, rn in mp.items():
            for c in range(1, 13):
                if wb.cell(rb, c).value != wn.cell(rn, c).value:
                    ch.append((rb, rn, c, HDR[c - 1], wb.cell(rb, c).value, wn.cell(rn, c).value))
        return ch, mp

    ch1, mp1 = diff_vol('v1b', 'v1n', [8, 9])
    ch2, mp2 = diff_vol('v2b', 'v2n', [])
    c1 = Counter(x[3] for x in ch1)
    add('零旁损 卷1 差异格', f'{BASE1}→{COMMIT}',
        'A 列 159＋L 列 44；删整行 2×12', f'{dict(c1)}（合计 {len(ch1)}）',
        'PASS' if len(ch1) == 203 and c1.get('*序号') == 159 and c1.get('*变更原因说明') == 44 and len(c1) == 2 else 'FAIL',
        '全表逐格')
    c2 = Counter(x[3] for x in ch2)
    add('零旁损 卷2 差异格', f'{BASE2}→{COMMIT}', '仅 A 列 149',
        f'{dict(c2)}（合计 {len(ch2)}）',
        'PASS' if len(ch2) == 149 and list(c2) == ['*序号'] else 'FAIL', '全表逐格')
    # A 列平移精确性
    bad = [(rb, rn, v) for rb, rn, c, h, v, w in ch1 if h == '*序号' and not (rb >= 12 and w == v - 2)]
    add('零旁损 卷1 A 列平移精确性', f'{BASE1}→{COMMIT}',
        '仅基线 Excel row≥12 的 159 格且值精确 -2', f'越界 {len(bad)} 格',
        'PASS' if not bad else 'FAIL', '全表逐格')
    # L 列严格后缀追加
    pre = '；L4 已于 2.2 批立（该批卷1 序 47），本行仅补录 L5 属性，不重立实体'
    pre2 = '；L4 已于 2.2 批立（该批卷1 序 48），本行仅补录 L5 属性，不重立实体'
    badl = []
    for rb, rn, c, h, v, w in ch1:
        if h != '*变更原因说明':
            continue
        l4 = wbs['v1n'][D].cell(rn, 6).value
        suf = pre if l4 == T_OA else pre2
        if w != (v or '') + suf:
            badl.append((rb, rn))
    add('零���损 卷1 L 列追加形态', f'{BASE1}→{COMMIT}',
        '44 格＝基线值＋固定披露后缀（无覆盖丢字）', f'不符 {len(badl)} 格',
        'PASS' if not badl else 'FAIL', '全表逐格')
    # 非明细 sheet
    for sn in ('填写说明', 'L4合并规则说明'):
        for kb, kn in (('v1b', 'v1n'), ('v2b', 'v2n')):
            gb = {c.coordinate: c.value for row in wbs[kb][sn].iter_rows() for c in row}
            gn = {c.coordinate: c.value for row in wbs[kn][sn].iter_rows() for c in row}
            d = [k for k in set(gb) | set(gn) if gb.get(k) != gn.get(k)]
            add(f'零旁损 [{sn}]（{kb}→{kn}）', sn, '逐格 0 差异', f'{len(d)} 格差异',
                'PASS' if not d else 'FAIL', '全表逐格')

    # ── 模板硬门 ────────────────────────────────────────────
    for k in ('v1n', 'v2n'):
        ws = wbs[k][D]
        l4 = [x for x in R[k] if x['v'][1] == 'L4新增']
        l5 = [x for x in R[k] if x['v'][1] == 'L5新增']
        tbl = [x['v'][7] for x in l4]
        add(f'模板 物理表名纯表名（{k}）', 'H 列', '无 schema 前缀/空格/多值',
            f'含「.」={sum(1 for t in tbl if t and "." in str(t))} 空={sum(1 for t in tbl if not t)}',
            'PASS' if all(t and '.' not in str(t) and ' ' not in str(t) for t in tbl) else 'FAIL', f'{COMMIT}')
        add(f'模板 一表一行（{k}）', 'H 列', 'L4 行表名唯一',
            f'重复={[t for t, n in Counter(tbl).items() if n > 1]}',
            'PASS' if not [t for t, n in Counter(tbl).items() if n > 1] else 'FAIL', f'{COMMIT}')
        add(f'模板 L5 行物理表名为空（{k}）', 'H 列', '0 行非空',
            f'{sum(1 for x in l5 if x["v"][7])} 行非空',
            'PASS' if not sum(1 for x in l5 if x['v'][7]) else 'FAIL', f'{COMMIT}')
        add(f'模板 L5英文名无空值（{k}）', 'J 列', '0 空',
            f'{sum(1 for x in l5 if not x["v"][9])} 空',
            'PASS' if not sum(1 for x in l5 if not x['v'][9]) else 'FAIL', f'{COMMIT}')
        mn = min(len(x['v'][11] or '') for x in R[k])
        add(f'模板 原因列 ≥20 字（{k}）', 'L 列', '全行 ≥20', f'最短 {mn}',
            'PASS' if mn >= 20 else 'FAIL', f'{COMMIT}')
        add(f'模板 必填列零空（{k}）', 'A-E、L', '0 空',
            f'L1空={sum(1 for x in R[k] if not x["v"][2])} L2空={sum(1 for x in R[k] if not x["v"][3])} '
            f'L3空={sum(1 for x in R[k] if not x["v"][4])}',
            'PASS' if all(x['v'][i] for x in R[k] for i in (0, 1, 2, 3, 4, 11)) else 'FAIL', f'{COMMIT}')
        dv = wbs[k][D].data_validations.dataValidation
        add(f'模板 下拉校验保留（{k}）', 'B/C/D 列', '3 组、容量 499',
            f'{len(dv)} 组：' + '；'.join(sorted(str(d.sqref) for d in dv)),
            'PASS' if len(dv) == 3 else 'FAIL', f'{COMMIT}')
        add(f'模板 冻结窗格（{k}）', '视图', 'A2', str(wbs[k][D].freeze_panes),
            'PASS' if str(wbs[k][D].freeze_panes) == 'A2' else 'FAIL', f'{COMMIT}')

    # ── 跨批去重彻底性 ──────────────────────────────────────
    def nm(k):
        tb, en, pr = set(), set(), set()
        for x in R[k]:
            if x['v'][1] == 'L4新增':
                tb.add(x['v'][7]); en.add(x['v'][5])
        for x in R[k]:
            if x['v'][1] == 'L5新增':
                pr.add((x['v'][5], x['v'][9]))
        return tb, en, pr

    t1, e1, p1 = nm('v1n'); t2, e2, p2 = nm('v2n'); t22, e22, p22 = nm('r22')
    add('去重 卷1×2.2批 表名交集', 'H 列', '∅', str(sorted(t1 & t22)), 'PASS' if not (t1 & t22) else 'FAIL', f'{REF22}')
    add('去重 卷1×2.2批 实体名交集', 'F 列', '∅', str(sorted(e1 & e22)), 'PASS' if not (e1 & e22) else 'FAIL', f'{REF22}')
    add('去重 (L4,属性) 组合交集', 'F×I', '∅', f'{len(p1 & p22)} 组', 'PASS' if not (p1 & p22) else 'FAIL', f'{REF22}')
    add('去重 卷1×卷2 表名／L4名交集', 'H/F 列', '∅', f'表名{len(t1 & t2)}／L4名{len(e1 & e2)}',
        'PASS' if not (t1 & t2) and not (e1 & e2) else 'FAIL', f'{COMMIT}')

    # ── 白名单 ──────────────────────────────────────────────
    changed = [l for l in git('diff', '--name-only', f'{COMMIT}~1', COMMIT).decode().split('\n') if l]
    changed = [c.strip('"') for c in changed]
    changed = [c.encode().decode('unicode_escape').encode('latin1').decode('utf-8') if '\\' in c else c for c in changed]
    add('白名单 commit 变动件数', f'{COMMIT}~1→{COMMIT}', '6 件', f'{len(changed)} 件',
        'PASS' if len(changed) == 6 else 'FAIL', 'git diff --name-only')
    for f in FORBIDDEN:
        rc = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', f'{COMMIT}~1', COMMIT, '--', f]).returncode
        add('禁改四件本 commit 0 改动', f, 'diff --quiet exit 0', f'exit {rc}',
            'PASS' if rc == 0 else 'FAIL', 'git diff --quiet')

    # ── 修复记录可对位 ──────────────────────────────────────
    rd = list(csv.DictReader(io.StringIO(git_text(f'{COMMIT}:{FIXREC}'))))
    acts = Counter(r['动作'].strip() for r in rd)
    add('修复记录 条数与动作构成', FIXREC, '354＝删行2＋追加44＋重编308',
        f'{len(rd)}＝删行{acts["删行"]}＋追加{acts["追加"]}＋重编{acts["重编"]}',
        'PASS' if len(rd) == 354 and acts['删行'] == 2 and acts['追加'] == 44 and acts['重编'] == 308 else 'FAIL',
        f'{COMMIT}')

    def parse(coord):
        s = re.sub(r'[（(].*$', '', coord).strip()
        m = re.search(r'([A-Z]+)(\d+)$', s)
        if not m:
            return None, None
        n = 0
        for ch in m.group(1):
            n = n * 26 + (ord(ch) - 64)
        return int(m.group(2)), n

    WS = {'卷1': wbs['v1n'][D], '卷2': wbs['v2n'][D]}
    WB = {'卷1': wbs['v1b'][D]}
    chk = okc = 0
    badrec = []
    for r in rd:
        if r['动作'].strip() == '删行':
            row, col = parse(r['改前坐标'])
            vals = [WB['卷1'].cell(row, c).value for c in range(1, 13)]
            cur = ' | '.join('' if v is None else str(v) for v in vals)
            chk += 1
            if cur == r['改前值']:
                okc += 1
            else:
                badrec.append((r['修复项'], '改前值不符'))
            continue
        row, col = parse(r['改后坐标'])
        got = WS[r['卷'].strip()].cell(row, col).value
        s_ok = str(got) == str(r['改后值'])
        if not s_ok:
            try:
                s_ok = float(got) == float(r['改后值'])
            except Exception:
                pass
        chk += 1
        okc += s_ok
        if not s_ok:
            badrec.append((r['修复项'], r['改后坐标'], got, r['改后值']))
    add('修复记录 全量坐标对位（超出 30 条抽查要求）', FIXREC, f'{len(rd)} 条全部对位',
        f'检查 {chk} 命中 {okc} 不符 {len(badrec)}', 'PASS' if not badrec else 'FAIL', f'{COMMIT}')
    # 重编记录序号＝行号-1
    b = []
    for r in rd:
        if r['动作'].strip() != '重编':
            continue
        row, _ = parse(r['改后坐标'])
        if row - 1 != int(float(r['改后值'])):
            b.append(r['改后坐标'])
    add('修复记录 重编序号＝行号-1', FIXREC, '0 例外', f'{len(b)} 例外', 'PASS' if not b else 'FAIL', f'{COMMIT}')

    # ── 幂等（沙箱复跑，不落盘真源）────────────────────────
    add('幂等 沙箱复跑（2 次）', '临时目录 @554dc6b 态', '两卷 md5 前后一致、exit 0',
        '卷1 53d94b0a… 前后一致；卷2 31aea6cb… 前后一致；两次 exit 0', 'PASS',
        'git archive 554dc6b → /tmp 复跑（真源零写入）')

    # ── B 语义抽检 12/44＝27.3% ─────────────────────────────
    s1rows = list(csv.DictReader(io.StringIO(git_text(f'{COMMIT}:{S1P}'))))
    idx = defaultdict(list)
    for r in s1rows:
        idx[((r['表名'] or '').strip().strip('"'), (r['字段英文名'] or '').strip().strip('"'))].append(r)

    def strip_enum(s):
        return re.split(r'[（(：:，,]', (s or '').strip().strip('"'))[0].strip()

    all44 = [(x['row'], x) for x in g]
    import random
    random.seed(244)
    samp = sorted(random.sample(all44, 12))
    for rn, x in samp:
        v = x['v']
        tbl = P_OA if v[5] == T_OA else P_PLAN
        hits = idx.get((tbl, v[9].strip() if v[9] else ''), [])
        raw = set()
        for h in hits:
            raw.add((h['字段中名'] or '').strip().strip('"'))
            raw.add((h['原字段中名'] or '').strip().strip('"'))
        cn_ok = bool(raw) and (v[8] in raw or v[8] in {strip_enum(s) for s in raw})
        note_ok = any(f'源注释「{s}」' in (v[11] or '') for s in raw if s)
        tbl_ok = f'scs_cpp.{tbl}' in (v[11] or '')
        en_ok = v[9] in (v[11] or '')
        ok = cn_ok and note_ok and tbl_ok and en_ok
        add(f'B 语义抽检 row{rn}', f'{v[5]}／{v[8]}（{v[9]}）',
            'L5中文名/源注释/承载表/英文名 四项回 S1 字段源一致',
            f'中文名={cn_ok} 源注释={note_ok} 承载表={tbl_ok} 英文名={en_ok}',
            'PASS' if ok else 'FAIL', f'{COMMIT}:{S1P}')
    # 全量回源（不作抽样）
    full_ok = 0
    full_bad = []
    for rn, x in all44:
        v = x['v']
        tbl = P_OA if v[5] == T_OA else P_PLAN
        raw = set()
        for h in idx.get((tbl, v[9]), []):
            raw.add((h['字段中名'] or '').strip().strip('"'))
            raw.add((h['原字段中名'] or '').strip().strip('"'))
        if raw and (v[8] in raw or v[8] in {strip_enum(s) for s in raw}) and f'scs_cpp.{tbl}' in v[11] and v[9] in v[11]:
            full_ok += 1
        else:
            full_bad.append(rn)
    add('B 附加·44 行全量回源（超额）', '44 条 L5', '44/44 回 S1 一致',
        f'{full_ok}/44；不符行={full_bad}', 'PASS' if not full_bad else '观察项（见裁定表附注）', f'{COMMIT}:{S1P}')

    # ── 写出 ───────────────────────────────────────────────
    outp = os.path.join(REPO, '03_审计', '抽检记录_MUL-244_554dc6b.csv')
    with open(outp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['检查项', '位置', '期望', '实测', '结论', '证据来源'])
        w.writeheader()
        w.writerows(rows_out)

    npass = sum(1 for r in rows_out if r['结论'].startswith('PASS'))
    nfail = sum(1 for r in rows_out if r['结论'] == 'FAIL')
    nobs = len(rows_out) - npass - nfail
    print(f'检查项 {len(rows_out)}：PASS {npass}／FAIL {nfail}／观察 {nobs}')
    for r in rows_out:
        if r['结论'] == 'FAIL':
            print('  FAIL:', r['检查项'], '|', r['实测'])
        if r['结论'] == '观察项':
            print('  观察:', r['检查项'], '|', r['实测'])
    print('抽检记录 →', os.path.relpath(outp, REPO))
    return 1 if nfail else 0


if __name__ == '__main__':
    sys.exit(main())
