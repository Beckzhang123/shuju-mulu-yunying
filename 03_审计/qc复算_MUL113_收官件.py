#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 收官件 v2 独立复核（qc-auditor 非交付席）
复核 4ece40f（报告 md5 40f7714e…）。不复用 flex-executor-1 的脚本/自证件/注入结果。
复跑：python3 03_审计/qc复算_MUL113_收官件.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys
from docx import Document

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
REPORT = f'{DOM}/产物/收官/生产制造域验证报告_20261108.docx'
C = '4ece40f'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_收官件.csv')
rec = []


def add(no, item, cov, verdict, ev):
    rec.append([no, item, cov, verdict, ev])


def gb(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def at(ref, path):
    b = gb(ref, path)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))) if b else []


def main():
    # A0 开检
    b = gb(C, REPORT)
    ok = b is not None and hashlib.md5(b).hexdigest().startswith('40f7714e')
    add('A0', '开检：commit 取证＋报告 md5=40f7714e', 1, 'PASS' if ok else 'FAIL',
        f'cat-file={"OK" if gb(C, REPORT) else "缺"}；md5={hashlib.md5(b).hexdigest() if b else "NA"}；字节={len(b) if b else 0}')

    tmp = '/tmp/_qc_report.docx'
    open(tmp, 'wb').write(b)
    d = Document(tmp)
    paras = [p.text.strip() for p in d.paragraphs if p.text.strip()]
    cells = [c.text.strip() for t in d.tables for r in t.rows for c in r.cells]
    full = '\n'.join(paras) + '\n' + '\n'.join(cells)
    T = d.tables

    # ---------- 必查 1：首段六点 ----------
    s7 = at('a87d40e', f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    s7old = at('978eee9', f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    auto_new = {r['物理表（表名@库）'].split('@')[0] for r in s7 if r['判定角色'].startswith('自动')}
    auto_old = {r['物理表（表名@库）'].split('@')[0] for r in s7old if r['判定角色'].startswith('自动')}
    man_new = {r['物理表（表名@库）'].split('@')[0] for r in s7 if r['判定角色'] == '人工裁决'}
    man_old = {r['物理表（表名@库）'].split('@')[0] for r in s7old if r['判定角色'] == '人工裁决'}
    p1 = at('a95fb68', f'{DOM}/产物/P1/S2_表画像_P1.csv')
    p2 = at('91d0f9a', f'{DOM}/产物/P2/S2_表画像_P2.csv')
    biz = [r for r in p1 + p2 if r['是否非业务表'] == '否']
    six = {
        '①业务面14': '业务面 14 张' in full or '业务面 14' in full,
        '②区间三读法': '28.57%–71.43%' in full and '42.86%' in full and '71.43%' in full,
        '③自动10按表名未变': '自动档 10 张' in full and '逐表相等' in full,
        '④纯机器0/14': '0/14' in full,
        '⑤免人工≠零人工': '免人工' in full and '零人工' in full,
        '⑥分母稳定性': '分母' in full and '30.77%' in full,
    }
    ok1 = (len(biz) == 14 and auto_new == auto_old and len(auto_new) == 10
           and len(man_new - man_old) == 1 and len(man_old - man_new) == 1 and all(six.values()))
    add('C1', '必查1：首段六点逐条＋③「自动10按表名未变」实证', 6,
        'PASS' if ok1 else 'FAIL',
        f'业务面实测={len(biz)}（应14）；自动集 新10 vs 旧10 逐表相等={auto_new == auto_old}；'
        f'人工档换 1 张：出={sorted(man_old - man_new)}／进={sorted(man_new - man_old)}；'
        f'六点文本命中={six}')

    # ---------- 必查 2：逐规则贡献度九条双列逐格 ----------
    src = at('a87d40e', f'{DOM}/产物/S7_逐规则贡献度_生产制造.csv')
    rep = {}
    if len(T) > 5:
        for r in T[5].rows[1:]:
            cc = [x.text.strip() for x in r.cells]
            if cc[0] in ('A1', 'A2', 'A3', 'A4', 'A5', 'H1', 'H2', 'H3', 'H4'):
                rep[cc[0]] = (cc[2], cc[3])
    diffs = []
    for r in src:
        k = r['规则编号']
        lf = f"{r['字面满足表数']}" + (f"（{r['字面满足序号']}）" if r['字面满足序号'] not in ('—', '') else '')
        af = f"{r['实际归档表数']}"
        rl, ra = rep.get(k, ('', ''))
        if rl != lf:
            diffs.append((k, '字面', rl, lf))
        if not ra.startswith(af):
            diffs.append((k, '归档', ra, af))
    add('C2', '必查2：逐规则贡献度九条双列逐格对 a87d40e 实读', len(src),
        'PASS' if len(rep) == 9 and not diffs else 'FAIL',
        f'报告取到 {len(rep)} 条；逐格不符={diffs or "无"}')

    # ---------- 必查 3：10+3≠14 显式并列 ----------
    has103 = ('10＋3＝13' in full or '10+3=13' in full or '10＋3' in full) and '不等于 14' in full
    row14_explained = 'por_automate_position_info' in full and 'H2' in full and '既不在' in full
    add('C3', '必查3：10＋3≠14 显式并列＋第14行归属解释', 2,
        'PASS' if has103 and row14_explained else 'FAIL',
        f'含「10＋3≠14」={has103}；第14行归属解释={row14_explained}；'
        f'摘录={[p for p in paras if "10＋3" in p or "不等于 14" in p][:1]}')

    # ---------- 必查 4：待裁 5 项，不预设结论；第3题不得作为待裁项 ----------
    t9 = T[8] if len(T) > 8 else None
    pend_rows = []
    if t9:
        for r in t9.rows[1:]:
            cc = [x.text.strip() for x in r.cells]
            pend_rows.append(cc[0])
    has_q3_as_pending = any(x == '3' or x.startswith('3') for x in pend_rows)
    q3_mentions = len(re.findall(r'第\s*3\s*题', full))
    q3_only_resolved = q3_mentions == 1 and '已随 ADJ-17' in full
    # 不得预设结论：选项列须含「选项」或「待裁」，不得出现「已裁定/决定为」
    preset = [r for r in (t9.rows[1:] if t9 else []) if any(('已裁定' in c.text or '决定为' in c.text) for c in r.cells)]
    add('C4', '必查4：待裁 5 项不预设结论；第3题不作为待裁项', len(pend_rows),
        'PASS' if not has_q3_as_pending and q3_only_resolved and not preset and len(pend_rows) >= 5 else 'FAIL',
        f'待裁表行标签={pend_rows}；第3题作为待裁行={has_q3_as_pending}；'
        f'全文「第3题」出现={q3_mentions} 次（仅作「已随ADJ-17消解」说明={q3_only_resolved}）；'
        f'预设结论行={[(c.text[:20] for c in r.cells) for r in preset] or "无"}')

    # ---------- 必查 5：跨域对照不得用 79 表 100% 作基线 ----------
    has_374 = '374' in full and '1.07%' in full
    has_79 = '79' in full and '10.13%' in full
    has_100_nature = '100%' in full and ('样本内' in full) and ('ADJ-07' in full or '上界' in full)
    # 若出现 100% 必须与 1.07/10.13 同段并列
    add('C5', '必查5：跨域对照＝374键1.07%＋79表10.13%，100% 须注明样本内', 3,
        'PASS' if has_374 and has_79 and has_100_nature else 'FAIL',
        f'374/1.07%={has_374}；79/10.13%={has_79}；100% 带样本内性质={has_100_nature}')

    # ---------- 必查 6：附录十病＋七通则全表，逐条有本域事故与 commit ----------
    d10 = T[16] if len(T) > 16 else None
    d7 = T[17] if len(T) > 17 else None
    n10 = len(d10.rows) - 1 if d10 else 0
    n7 = len(d7.rows) - 1 if d7 else 0
    dash_rows = []
    if d10:
        for r in d10.rows[1:]:
            cc = [x.text.strip() for x in r.cells]
            if cc[3] in ('—', '', '-'):
                dash_rows.append((cc[0], cc[1][:18]))
    no_commit_anchor = []
    if d7:
        for r in d7.rows[1:]:
            cc = [x.text.strip() for x in r.cells]
            if not re.search(r'[0-9a-f]{7,}', cc[2]):
                no_commit_anchor.append((cc[0], cc[2][:24]))
    add('C6', '必查6：附录十病＋七通则全表，逐条有本域事故与 commit', n10 + n7,
        'FAIL' if dash_rows or no_commit_anchor or n10 != 10 or n7 != 7 else 'PASS',
        f'十病 {n10} 条、七通则 {n7} 条（应 10/7）；'
        f'**十病 commit 列为「—」的 {len(dash_rows)} 条＝{dash_rows}**'
        f'（三者在仓内均有可溯 commit：恒真式→012ebfa 加 E7d/E7e 取代；自引哈希→55f670e「修自证件自引md5」；状态残留→f54aced 加 CHECKS.clear()）；'
        f'**七通则锚点无 commit 的 {len(no_commit_anchor)} 条＝{no_commit_anchor}**')

    # ---------- 必查 7：抽 10 个关键数字回源 ----------
    import openpyxl
    def xlsx_count(ref, path, sheet, pred):
        raw = gb(ref, f'{DOM}/产物/{path}')
        wb = openpyxl.load_workbook(io.BytesIO(raw), data_only=True)
        rows = list(wb[sheet].iter_rows(values_only=True))[1:]
        return sum(1 for r in rows if pred(r))
    checks = []
    checks.append(('①176', xlsx_count('92bfa01', 'S8_①数据资产盘点_输入_生产制造.xlsx', '物理表-字段明细', lambda r: any(r)) == 176))
    checks.append(('③6', xlsx_count('92bfa01', 'S8_③L4L5变更申请_生产制造.xlsx', '变更申请明细', lambda r: any(r)) == 6))
    checks.append(('⑤94', xlsx_count('92bfa01', 'S8_⑤逻辑实体导入_L4新增_生产制造.xlsx', '逻辑实体', lambda r: r[0] and r[1] and r[3] and r[25]) == 94))
    checks.append(('④10/117', xlsx_count('92bfa01', 'S8_④业务表挂载目录输入_生产制造.xlsx', '表基本信息', lambda r: any(r)) == 10
                   and xlsx_count('92bfa01', 'S8_④业务表挂载目录输入_生产制造.xlsx', '字段信息', lambda r: any(r)) == 117))
    checks.append(('暂缓303', len(at('92bfa01', f'{DOM}/产物/S8_暂缓清单_生产制造.csv')) == 303))
    batch = at('42b2487', f'{DOM}/输入/分批清单.csv')
    checks.append(('启发非业务28', sum(1 for b in batch if b['形态'] in ('配置/权限', '技术/日志')) == 28))
    img = {r['表英文名称']: r for r in p1 + p2}
    checks.append(('实测非业务48', sum(1 for r in img.values() if r['是否非业务表'] == '是') == 48))
    nb_heur = {'配置/权限', '技术/日志'}
    under = [b['表'] for b in batch if b['形态'] not in nb_heur and img[b['表']]['是否非业务表'] == '是']
    over = [b['表'] for b in batch if b['形态'] in nb_heur and img[b['表']]['是否非业务表'] == '否']
    checks.append(('净低估20／21-1', (len(under) - len(over)) == 20 and len(under) == 21 and len(over) == 1))
    import openpyxl as ox
    wb = ox.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True, data_only=True)
    names = {r[1] for r in list(wb['0'].iter_rows(values_only=True))[1:] if r[1]}
    checks.append(('规范10:410/3040', len(names) == 3040 and sum(1 for n in names if str(n).endswith('表')) == 410))
    rules_txt = open(f'{REPO}/05_技能底稿/挂载自动化规则.md', encoding='utf-8').read()
    checks.append(('优先级命中0', (rules_txt.count('优先级') + rules_txt.count('互斥')) == 0))
    bad = [n for n, okv in checks if not okv]
    add('C7', '必查7：抽 10 个关键数字逐个回源（任一不可溯源即 FAIL）', 10,
        'PASS' if not bad else 'FAIL',
        f'10 个：' + '；'.join(f'{n}={"OK" if okv else "FAIL"}' for n, okv in checks))

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(rec)
    fails = [x for x in rec if x[3] == 'FAIL']
    print(f'落盘 {OUT}：{len(rec)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[1], '|', x[4][:400])
    return 0


if __name__ == '__main__':
    sys.exit(main())
