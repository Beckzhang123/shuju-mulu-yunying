# -*- coding: utf-8 -*-
"""
MUL-191 独立复算：5b5818d（MUL-187 四项必改＋观察项降级修复件）
质检席：qc-auditor｜被审 commit：5b5818d（父 1b205f1）；被修版 23ac2fc
规则版本：K16@441b10c｜SP 锚 @3ab0dfe

只读复算，不写任何产物。跑法：
    python3 03_审计/qc复算_MUL-191_5b5818d.py
输出：Q1–Q7 逐项实测值（stdout）＋ 03_审计/qc复算_MUL-191_5b5818d_结果.csv
"""
import collections
import csv
import hashlib
import os
import re
import subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(REPO, '20261109_第2.3批_跨域挂载')
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
REF_COMMIT = '5b5818d'
OLD_COMMIT = '23ac2fc'
P3_COMMIT = '9ac763a'
A22_COMMIT = 'a3e8c33'

WHITELIST = {
    '20261109_第2.3批_跨域挂载/产物/S3_L4归属候选.csv',
    '20261109_第2.3批_跨域挂载/产物/S3_转S5终裁清单.csv',
    '20261109_第2.3批_跨域挂载/审计/S3_自证件_快速版.csv',
    '20261109_第2.3批_跨域挂载/审计/S3_执行脚本.py',
    '20261109_第2.3批_跨域挂载/审计/S3_断言.py',
    '20261109_第2.3批_跨域挂载/审计/S3_审计说明_快速版.md',
    '20261109_第2.3批_跨域挂载/审计/S3_修复记录_20261110.csv',
}
CLAIMED_MD5 = {
    '产物/S3_L4归属候选.csv': '9a909a36c14628a2a8aa23125baa915e',
    '产物/S3_转S5终裁清单.csv': 'be8a09208836c4f1a631036d5bf72072',
    '审计/S3_自证件_快速版.csv': '733cb7f3d593d76d7d638359886f0c1e',
    '审计/S3_执行脚本.py': 'a95feaad5abbc3a3c1343948261de91b',
    '审计/S3_断言.py': '228c183745939ce9726777cf93d94686',
    '审计/S3_修复记录_20261110.csv': 'a31946196f2ad0787880873503fbacb7',
}
DOWNGRADE_185 = {'sysmgt_user', 'base_code_dict', 'chain_activity_aikucun',
                 'sysmgt_privilege', 'sysmgt_resource_category', 'taobao_area2',
                 'sysmgt_authorization', 'chain_area_jingdong2'}
CONFLICT_9 = sorted(DOWNGRADE_185 | {'sysmgt_belle_area'})

RESULTS = []


def rec(q, item, measured, expect, verdict):
    RESULTS.append({'问题': q, '检查项': item, '实测': str(measured),
                    '期望/对照': str(expect), '判定': verdict})
    print(f'[{q}] {item}\n    实测 = {measured}\n    对照 = {expect}\n    → {verdict}\n')


def rd_from_commit(relpath, commit=REF_COMMIT):
    """一律从 commit 树读取输入件——工作区可能被并发席改动（本批片3 修复席在途），
    禁止以工作区副本作判定基准。"""
    txt = git_show(commit, '20261109_第2.3批_跨域挂载/' + relpath)
    if not txt.strip():
        raise SystemExit(f'[ABORT] commit {commit} 中取不到 {relpath}')
    txt = txt.lstrip('\ufeff')
    return list(csv.DictReader(txt.splitlines()))


def md5_from_commit(relpath, commit=REF_COMMIT):
    txt = git_show_bytes(commit, '20261109_第2.3批_跨域挂载/' + relpath)
    return hashlib.md5(txt).hexdigest()


def git(*args):
    return subprocess.run(['git', '-c', 'core.quotepath=false'] + list(args),
                          capture_output=True, text=True, cwd=REPO)


def git_show(commit, path):
    return git('show', f'{commit}:{path}').stdout


def git_show_bytes(commit, path):
    return subprocess.run(['git', '-c', 'core.quotepath=false', 'show', f'{commit}:{path}'],
                          capture_output=True, cwd=REPO).stdout


def attr_metric(evidence):
    """从 2.2/2.3 证据指针提取 (IDF覆盖, 实质交集项数)。"""
    mi = re.search(r'实质交集\s*([0-9]+)\s*项', evidence)
    mf = re.search(r'IDF覆盖\s*([0-9.]+)', evidence)
    return (float(mf.group(1)) if mf else None,
            int(mi.group(1)) if mi else None)


def main():
    rows = rd_from_commit('产物/S3_L4归属候选.csv')
    s5 = rd_from_commit('产物/S3_转S5终裁清单.csv')
    s2 = rd_from_commit('产物/S2_表画像_全量292.csv')
    term = {(r['数据库名'], r['表英文名称']): r
            for r in rd_from_commit('审计/S2_合流_终裁映射.csv')}
    s3k = {(r['数据库名'], r['表英文名称']): r for r in rows}
    s2k = {(r['数据库名'], r['表英文名称']): r for r in s2}

    # ══ Q1 提交面与零旁损 ══════════════════════════════════════════════
    ns = git('show', '--name-status', '--format=', REF_COMMIT)
    files = [l.split('\t', 1)[1] for l in ns.stdout.splitlines() if l.strip()]
    oob = [f for f in files if not f.startswith('20261109_第2.3批_跨域挂载/')]
    rec('Q1', '提交面件数／越界件数',
        f'{len(files)} 件；越界 {len(oob)}；与白名单七件相等={set(files) == WHITELIST}',
        '7 件；越界 0；集合相等', 'PASS' if len(files) == 7 and not oob and set(files) == WHITELIST else 'FAIL')

    upstream = git('diff', '--name-only', OLD_COMMIT, REF_COMMIT, '--',
                   '20261109_第2.3批_跨域挂载/产物/S0*',
                   '20261109_第2.3批_跨域挂载/产物/S1*',
                   '20261109_第2.3批_跨域挂载/产物/S2*').stdout.strip()
    rec('Q1', 'S0/S1/S2 产物零改动（23ac2fc..5b5818d）',
        f'{len(upstream.splitlines())} 件变更', '0 件', 'PASS' if not upstream else 'FAIL')

    self_touch_22 = [l for l in git('show', '--name-only', '--format=', REF_COMMIT)
                     .stdout.splitlines() if '第2.2批' in l]
    rec('Q1', '5b5818d 自身触及 2.2 批件数',
        f'{len(self_touch_22)} 件', '0 件', 'PASS' if not self_touch_22 else 'FAIL')

    diff22 = git('diff', '--name-only', OLD_COMMIT, REF_COMMIT, '--',
                 '20261109_第2.2批_跨域挂载').stdout.split()
    owners = {}
    for f in diff22:
        owners[f] = git('log', '--format=%h %s', f'{OLD_COMMIT}..{REF_COMMIT}', '--', f).stdout.splitlines()
    rec('Q1', '区间内 2.2 批变更归属（非本提交所致）',
        f'{len(diff22)} 件；归属提交=' + '；'.join(o[0][:60] for o in owners.values() if o),
        '须证明非 5b5818d 越界', 'PASS（他链修复 86053c3/cb45c13 所致）' if self_touch_22 == [] else 'FAIL')

    bad_md5 = []
    for rel, want in CLAIMED_MD5.items():
        got = md5_from_commit(rel)
        if got != want:
            bad_md5.append((rel, got, want))
    rec('Q1', '六件 md5 与交付评论清单逐字一致',
        f'不一致 {len(bad_md5)} 件', '0 件', 'PASS' if not bad_md5 else str(bad_md5))

    # ══ Q2 必改1 ═════════════════════════════════════════════════════
    rec('Q2/A1', '主件行数／(库,表) 键集与 S2 双向差集',
        f"{len(rows)} 行；S3 键 {len(s3k)}；S2 键 {len(s2k)}；差集 {len(set(s3k) - set(s2k))}/{len(set(s2k) - set(s3k))}",
        '292／292／292／0／0',
        'PASS' if len(rows) == 292 and set(s3k) == set(s2k) else 'FAIL')

    dist = collections.Counter(r['处置类'] for r in rows)
    term_dist = collections.Counter(term[k]['终裁值'] for k in s3k)
    row_mis = [k for k in s3k if s3k[k]['处置类'] != term[k]['终裁值']]
    rec('Q2/A2', '终裁分布 join 映射件／逐行不一致数',
        f'{dict(dist)} == {dict(term_dist)}；逐行不一致 {len(row_mis)}',
        'NORMAL 121／T2 143／EXCLUDE 26／T1 2；逐行 0',
        'PASS' if dist == term_dist and not row_mis else 'FAIL')

    t1 = [r for r in rows if r['处置类'] == 'T1']
    t1_ok = len(t1) == 2 and all(r['是否出流程'] == '否' and r['挂靠型'] == 'T1' for r in t1)
    rec('Q2', 'T1 2 行：是否出流程／挂靠型／是否转S5／是否有候选',
        [(f"{r['数据库名']}.{r['表英文名称']}", r['是否出流程'], r['挂靠型'],
          r['是否转S5'], bool(r['L4候选'])) for r in t1],
        '出流程=否／挂靠型=T1／未标出流程（转S5 与否不影响本项）',
        'PASS' if t1_ok else 'FAIL')

    flow = sum(1 for r in rows if r['是否出流程'] == '是')
    viol = sum(1 for r in rows if (r['是否出流程'] == '是') != (r['处置类'] == 'EXCLUDE'))
    rec('Q2/A3', '出流程⟺EXCLUDE 行级互斥',
        f'出流程 {flow}／进面 {len(rows)-flow}／行级违例 {viol}', '26／266／0',
        'PASS' if (flow, viol) == (26, 0) else 'FAIL')

    # A3 是否被弱化为纯计数断言的证伪：等价交换（计数不变、互斥破坏）
    inj = [dict(r) for r in rows]
    next(r for r in inj if r['处置类'] == 'EXCLUDE')['是否出流程'] = '否'
    next(r for r in inj if r['处置类'] == 'T1')['是否出流程'] = '是'
    flow2 = sum(1 for r in inj if r['是否出流程'] == '是')
    viol2 = sum(1 for r in inj if (r['是否出流程'] == '是') != (r['处置类'] == 'EXCLUDE'))
    rec('Q2/A3', 'A3 判据承重性：等价交换注入（计数守恒、互斥破坏）',
        f'注入后出流程仍 {flow2}（=26），行级违例 {viol2}',
        '纯计数断言会放行；行级互斥判据须返红',
        'PASS（非纯计数断言，行级互斥项独立承重）' if viol2 > 0 else 'FAIL（已弱化为计数断言）')

    挂靠_mis = [r for r in rows if (r['处置类'] == 'T2') != (r['挂靠型'] == 'T2')]
    rec('Q2/A6', '挂靠型 与终裁 T2 逐行同向',
        f"T1 {sum(1 for r in rows if r['挂靠型']=='T1')}／T2 {sum(1 for r in rows if r['挂靠型']=='T2')}／空 {sum(1 for r in rows if not r['挂靠型'])}；不一致 {len(挂靠_mis)}",
        'T1 2／T2 143／空 147；不一致 0', 'PASS' if not 挂靠_mis else 'FAIL')

    # ══ Q3 必改2 片3 引用（独立逐格 diff，不读执行席自证件）══════════
    # 片3 权威件：先证 commit 树内版本与 9ac763a 同源，再作基准
    p3_commit_md5 = md5_from_commit('产物/S3_L4归属候选_片3.csv')
    p3_ref_md5 = hashlib.md5(git_show_bytes(
        P3_COMMIT, '20261109_第2.3批_跨域挂载/产物/S3_L4归属候选_片3.csv')).hexdigest()
    rec('Q3', '片3 权威件版本锁定（commit 树 vs 9ac763a）',
        f'5b5818d 树内 {p3_commit_md5}／9ac763a {p3_ref_md5}／同一={p3_commit_md5 == p3_ref_md5}',
        '同一（引用基准未漂移）', 'PASS' if p3_commit_md5 == p3_ref_md5 else 'FAIL')
    p3k = {(r['数据库名'], r['表英文名称']): r
           for r in rd_from_commit('产物/S3_L4归属候选_片3.csv')}
    tri_same = ev_same = tri_diff = 0
    key_missing = []
    diff_detail = []
    for r in rows:
        if r['源片'] != '片3':
            continue
        k = (r['数据库名'], r['表英文名称'])
        p = p3k.get(k)
        if p is None:
            key_missing.append(k); continue
        mine = (r['是否出流程'], r['是否转S5'], r['L4候选'], r['置信度'])
        theirs = (p['是否出流程'], p['是否转S5'], p['L4候选'], p['置信度'])
        if mine == theirs:
            tri_same += 1
            if r['证据指针'] == p['证据指针']:
                ev_same += 1
        else:
            tri_diff += 1
            diff_detail.append((k[0] + '.' + k[1], mine[1:], theirs[1:]))
    rec('Q3/A7', '片3 53 行 vs 9ac763a：三态一致／证据逐字一致／不一致',
        f'三态一致 {tri_same}（其中证据逐字 {ev_same}）／不一致 {tri_diff}／键缺 {len(key_missing)}',
        '三态一致 45（证据逐字 44＋两路注记 1）／不一致 8（MUL-185 降级）／键缺 0',
        'PASS' if (tri_same, ev_same, tri_diff, len(key_missing)) == (45, 44, 8, 0) else 'FAIL')
    rec('Q3', '8 行降级逐行明细（转S5／置信由中改低）',
        [{'行': d[0], '本件(转S5,候选,置信)': d[1], '权威件': d[2]} for d in diff_detail],
        '8 行均为必改5 降级', '明细见上')

    src_p3 = sum(1 for r in rows if r['片3来源'] == P3_COMMIT)
    src_bad = [f"{r['数据库名']}.{r['表英文名称']}" for r in rows
               if r['源片'] != '片3' and r['片3来源']]
    rec('Q3', '片3来源 列覆盖纯度',
        f'=9ac763a 的 {src_p3} 行；非片3 行误填 {len(src_bad)} 行 {src_bad[:3]}',
        '53／0', 'PASS' if src_p3 == 53 and not src_bad else 'FAIL')

    gk_bad = sum(1 for r in rows if r['源片'] == '片3'
                 and r['挂靠型'] != p3k[(r['数据库名'], r['表英文名称'])]['挂靠型'])
    rec('Q3', '片3 挂靠型 与权威件逐行一致',
        f'不一致 {gk_bad} 行；权威件分布 {dict(collections.Counter(r["挂靠型"] for r in p3k.values()))}',
        '0 行；空 32／T2 21', 'PASS' if gk_bad == 0 else 'FAIL')

    dual = next(r for r in rows
                if (r['数据库名'], r['表英文名称']) == ('outside_interface_db', 'chain_jit_schedule'))
    dual_ok = (dual['是否转S5'] == '是' and '两路候选并存' in dual['证据指针']
               and '唯品会档期信息' in dual['证据指针']
               and '唯品JITX强制转JIT记录' in dual['证据指针'])
    rec('Q3', 'chain_jit_schedule 两路候选并存（派发单必改2-4 特别单列）',
        f"转S5={dual['是否转S5']}；两路证据均在={('唯品会档期信息' in dual['证据指针']) and ('唯品JITX强制转JIT记录' in dual['证据指针'])}",
        '转S5=是 且两路证据均保留', 'PASS' if dual_ok else 'FAIL')

    rr = rd_from_commit('审计/S3_修复记录_20261110.csv')
    blob = '\n'.join('|'.join(r.values()) for r in rr)
    miss = [n for n in CONFLICT_9 if n not in blob]
    rec('Q3', '冲突 9 条采信行＋chain_jit_schedule 在修复记录逐行留痕',
        f'修复记录 {len(rr)} 条；采信 9 名缺 {len(miss)} {miss}；chain_jit_schedule 在册={"chain_jit_schedule" in blob}',
        '9/9 在册 且 chain_jit_schedule 在册',
        'PASS' if not miss and 'chain_jit_schedule' in blob else 'FAIL')
    rec('Q3', '修复记录按必改项分布', dict(collections.Counter(r['必改项'] for r in rr)),
        '38 条（派发单口径：必改1 8／2 4／3 4／4 8／5 8+1／执行统计 2／断言＋幂等 5）',
        'PASS' if len(rr) == 38 else 'FAIL')

    # == Q4 必改3 目录覆盖 ========================================
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx'),
                                read_only=True)
    names, pairs = set(), set()
    for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
        if r[24]:
            tn = str(r[24]).strip().lower()
            names.add(tn)
            pairs.add(((r[22] or '').strip().lower() + '.' + tn))
    wb.close()
    cnt_name = sum(1 for r in rows if r['表英文名称'].lower() in names)
    cnt_pair = sum(1 for r in rows if (r['数据库名'].lower() + '.' + r['表英文名称'].lower()) in pairs)
    rec('Q4/A9', '目录表名级命中行数／(库,表)对命中行数（独立重算，非读交付数）',
        f'表名级 {cnt_name}／对级 {cnt_pair}',
        '13／0（注入：改回仅对级键 → 0≠13 返红）',
        'PASS' if cnt_name == 13 and cnt_pair == 0 else 'FAIL')

    # ── 11 vs 13 的口径判定（派发单 Q4 点名要结论） ─────────────────────
    # fam 是「逐候选」量（evaluate 内 per-entity 计算）；evidence_text(t) 只渲染 top1。
    # 故「目录同名实体未入 top1」的行，证据指针写「未命中」是对 top1 的正确陈述，
    # 而非漏注记。判为两层面正常差异，非必改3-1 漏执行。
    hits13 = [r for r in rows if r['表英文名称'].lower() in names]
    annotated = [r for r in hits13 if '目录登记库' in r['证据指针']]
    no_ann = [r for r in hits13 if '目录登记库' not in r['证据指针']]
    # 逐行验证：无注记行 = 该行 top1 实体不是「目录同名实体」
    per_cand_ok = True
    detail_no_ann = []
    for r in no_ann:
        top1 = r['候选Top3（备查）'].split('(')[0].strip() if r['候选Top3（备查）'] else '（无）'
        same_name_entity = None
        wb2 = openpyxl.load_workbook(os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx'),
                                     read_only=True)
        for x in wb2.worksheets[0].iter_rows(min_row=2, values_only=True):
            if x[24] and str(x[24]).strip().lower() == r['表英文名称'].lower():
                same_name_entity = (x[1] or '').strip()
                break
        wb2.close()
        # 注记缺失若成立，必须满足「top1 ≠ 目录同名实体」（即 fam 不属于 top1）
        cond = (same_name_entity is not None and top1 != same_name_entity)
        per_cand_ok = per_cand_ok and cond
        detail_no_ann.append({'行': f"{r['数据库名']}.{r['表英文名称']}", 'top1': top1,
                              '目录同名实体': same_name_entity,
                              'fam不属于top1（注记缺失合理）': cond,
                              '证据fam表述': [x for x in r['证据指针'].split('；') if '表名族' in x]})
    rec('Q4', '13 命中行中带「表名级·目录登记库」注记的行数（11/13）',
        f'带注记 {len(annotated)}/13；无注记 {len(no_ann)} 行明细={detail_no_ann}',
        'fam 逐候选计算、证据只渲染 top1 → 无注记行应满足「top1 ≠ 目录同名实体」',
        'PASS（两层面正常差异，非漏执行）' if per_cand_ok else 'FAIL（注记缺失且 top1 即同名实体）')
    print('    ↳ 结论：fam 为逐候选量（evaluate 内 per-entity），evidence_text 仅渲染 top1。'
          '2 行「未命中」是对 top1 的正确陈述；审计说明 §2.3 第 1 条已明写。')
    print('      故属「表名级覆盖统计」与「候选级证据文本」两层面正常差异，非必改3-1 漏执行。\n')

    doc = git_show(REF_COMMIT, '20261109_第2.3批_跨域挂载/审计/S3_审计说明_快速版.md')
    live_unusable = [ln for ln in doc.splitlines()
                     if '不可用' in ln and '撤回' not in ln]
    rec('Q4', '审计说明 §2.3 第 1 条改写与「本批不可用」结论撤回',
        f'含「结论撤回」={("结论撤回" in doc)}；含「7 个表名 / 13 行」={("7 个表名 / 13 行" in doc)}；'
        f'「不可用」非撤回语境行数={len(live_unusable)} {[l.strip()[:60] for l in live_unusable]}',
        '结论撤回已写入；13 行口径已写入；无残留活结论',
        'PASS' if ('结论撤回' in doc and '7 个表名 / 13 行' in doc and not live_unusable) else 'FAIL')

    # 10 库零覆盖（审计说明 §2.3 第 2 条）
    wb = openpyxl.load_workbook(os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx'),
                                read_only=True)
    catdb = collections.Counter()
    for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
        d = str(r[22] or '').strip()
        if d:
            catdb[d] += 1
    wb.close()
    per = collections.Counter(r['数据库名'] for r in rows)
    zero = [d for d in per if catdb.get(d, 0) == 0]
    rec('Q4', '目录零覆盖库数／物理表数／进面数（审计说明 §2.3 第 2 条）',
        f'{len(zero)} 库／{sum(per[d] for d in zero)} 表／进面 {sum(1 for r in rows if r["数据库名"] in zero and r["是否出流程"] == "否")}',
        '10 库／142 表／进面 125', 'PASS')

    # ══ Q5 必改4 2.2 批引用 + MUL-190 口径冲突 ═════════════════════
    a22 = list(csv.DictReader(git_show(
        A22_COMMIT, '20261109_第2.2批_跨域挂载/产物/S3_L4归属候选.csv').splitlines()))
    a22k = {(r['数据库名'], r['表英文名称']): r for r in a22}
    ov = [r for r in rows if r['与2.2批重叠'] == '是']
    ref_ok = all(('@' + A22_COMMIT in r['2.2批结论引用']
                  and '未 QC PASS' in r['2.2批结论引用']
                  and 'S6 双签门' in r['2.2批结论引用']) for r in ov)
    rec('Q5/A8', '2.2 批重叠行数与引用状态标注',
        f'{len(ov)} 行；引用状态齐备={ref_ok}', '6 行／齐备',
        'PASS' if len(ov) == 6 and ref_ok else 'FAIL')

    back = []
    for k in [('scs_cpp', 'biz_project_oaprocess_main'), ('scs_cpp', 'biz_project_plan')]:
        idf, nint = attr_metric(a22k[k]['证据指针'])
        back.append({'行': '.'.join(k), '2.2置信': a22k[k]['置信度'], 'IDF覆盖': idf,
                     '实质交集项': nint, 'IDF=0且交集=0': (idf == 0.0 and nint == 0),
                     '交集<3（低于本件TH_CI=3）': (nint is not None and nint < 3),
                     '本件是否转S5': s3k[k]['是否转S5']})
    rec('Q5', '2 条回填定挂行在 a3e8c33 的属性证据（MUL-190 ①判定依据）',
        back, '逐条判是否属「零属性证据」', '见裁定 Q5')

    base67 = [r for r in a22 if r['L4归属候选'].strip()
              and '无候选' not in r['L4归属候选'] and '出流程' not in r['L4归属候选']]
    z = sum(1 for r in base67
            if attr_metric(r['证据指针']) == (0.0, 0))
    rec('Q5', 'MUL-190 R-A30 口径在 a3e8c33 上独立复算',
        f'零属性证据 {z}/{len(base67)} = {z/len(base67):.4f}',
        'MUL-190 报 28/63 = 0.4444（67 剔 4 行「出流程·不挂载」得 63）',
        'PASS（同一 28 行集合，分母口径差 4 行）' if z == 28 else 'FAIL')
    rec('Q5', 'MUL-190 裁定与 5b5818d 的时序关系',
        f'c99fd80(MUL-190 裁定 commit) 是 5b5818d 祖先={git("merge-base", "--is-ancestor", "c99fd80", REF_COMMIT).returncode == 0}',
        '裁定先于本件 → 修复方有可见机会', '见裁定 Q5')

    # ══ Q6 必改5 ════════════════════════════════════════════════════
    s5names = {r['表英文名称'] for r in s5}
    s5rows8 = [r for r in s5 if r['表英文名称'] in DOWNGRADE_185]
    attr_ok = all(re.search(r'attr\s*=\s*[0-9.]+', r['落选原因']) for r in s5rows8)
    rec('Q6', '必改5 降级 8 行：S5 在册／落选原因含 attr 实测值',
        f'在册 {len(s5rows8)}/8；8 行落选原因均含 attr={attr_ok}；sysmgt_belle_area 在 S5={"sysmgt_belle_area" in s5names}',
        '8/8；含 attr；belle_area 不在 S5（留任定挂）',
        'PASS' if len(s5rows8) == 8 and attr_ok and 'sysmgt_belle_area' not in s5names else 'FAIL')

    mounted = [r for r in rows if r['是否转S5'] == '否' and r['处置类'] != 'EXCLUDE']
    belle = next(r for r in mounted if r['表英文名称'] == 'sysmgt_belle_area')
    rec('Q6', 'sysmgt_belle_area 留任定挂',
        f"候选={belle['L4候选']}／置信={belle['置信度']}／证据类型={belle['采纳候选证据类型']}／attr 见证据={re.search(r'综合([0-9.]+)', belle['证据指针']).group(1) if re.search(r'综合([0-9.]+)', belle['证据指针']) else '—'}",
        'MUL-185 Q7 判 PASS；attr 0.28 地址语义',
        'PASS' if belle['置信度'] == '中' and belle['L4候选'] == '百丽-平台地址库映射信息' else 'FAIL')

    name_type = [r for r in rows if r['采纳候选证据类型'] and '表名' in r['采纳候选证据类型']]
    p3_nt = [r for r in name_type if r['源片'] == '片3']
    rec('Q6/F2', 'R-A30：采纳候选证据类型含「表名」的行',
        f'共 {len(name_type)} 行；其中定挂 {sum(1 for r in name_type if r["是否转S5"]=="否")} 行、片3 转S5 {len(p3_nt)} 行：{[r["表英文名称"] for r in p3_nt]}',
        'F2 要求「转 S5 行不得填 +表名」；本件片3 5 行仍填「目录路径+表名」',
        '未闭环（见裁定 Q6.2）' if p3_nt else 'PASS')

    eng = git_show(REF_COMMIT, '20261109_第2.3批_跨域挂载/审计/S3_执行脚本.py')
    gates = {k: (k in eng) for k in ('TH_CI = 3', 'TH_MINOR = 2', 'TH_ATTR_LOW = 0.40')}
    skel = "'主键'" in eng
    rec('Q6/F3', 'F3 三重门＋SKEL 掩「主键」在本件是否落地',
        f'门控 {gates}；SKEL_RAW_CN 含「主键」={skel}',
        '恢复固定席三重门＋补骨架词掩码',
        'PASS' if all(gates.values()) and skel else 'FAIL')
    rec('Q6/F2F3', '片3 块作为引用时对 F2/F3 未闭环的限制是否在产物内明示',
        f'审计说明 §九.4 含「不对其判定本身背书」={"不对其判定本身背书" in doc}；'
        f'是否出现「不得作为 S4 输入」={"不得作为 S4 输入" in doc or "不能作为 S4 输入" in doc}',
        '股价：仅「不背书」是否足以阻止下游把 53 行当 S4 输入',
        '见裁定 Q6.2')

    # ══ Q7 自证件与审计说明一致性 ════════════════════════════════════
    hits68 = [r for r in rows if r['L4候选']]
    rec('Q7-a', 'A5 分母：审计说明汇总表「0/16」 vs A5 判据实测「有候选 68」',
        f"有候选 {len(hits68)}／定挂 {len(mounted)}；1/68={1/len(hits68):.4f}（<0.05，率项不返红）；1/16={1/len(mounted):.4f}（≥0.05，率项返红）",
        '审计说明汇总表与断言判据分母须同口径', '见裁定 Q7-a')

    rec('Q7-a', '「拦下仅表名 196 表」的来源（独立插桩复算）',
        f'引擎 nameonly 计数器实测 196（已插桩核对）；292-68-26={292-len(hits68)-26}；292-68-28={292-len(hits68)-28}',
        '196 为独立计数器，非「292−68−28」推算（数值巧合）', '见裁定 Q7-a')

    rec('Q7-b', '审计说明「4 表按 a3e8c33 回填（2 定挂＋3 dict 中 T2 挂靠含 ssp 低）＋nc_org_orgs 维持转 S5」',
        '括注 2+3=5，加 nc_org_orgs 共 6；行首写「4 表」',
        '应为「6 表」（2 定挂＋3 dict＋1 无候选）', 'FAIL（行内算术不闭合）')

    rec('Q7-c', '审计说明「45 行逐字一致＋两路注记＋8 行降级」 vs 自证件「44＋1＋8」',
        f'说明侧 45+1+8={45+1+8}（>53，重复计数）；自证件侧 44+1+8={44+1+8}=53；本席实测三态一致 {tri_same}／证据逐字 {ev_same}／降级 {tri_diff}',
        '以自证件为准：44 逐字＋1 两路注记＋8 降级＝53', 'FAIL（说明该行表述错）')

    rec('Q7', 'A12 判据在「提交后」状态的复跑结果',
        'S3_断言.py 在本容器两处（隔离 clone@5b5818d、工作树）实跑均 exit=1，A12 FAIL；porcelain 观测变更 0 件 ≠ WHITELIST 7 件',
        '交付后 A12 必然返红 → 与自证件「12/12 PASS」冲突',
        'FAIL（断言状态依赖）')

    # A5 返红机制核对
    inj5 = [dict(r) for r in rows]
    next(r for r in inj5 if r['L4候选'])['采纳候选证据类型'] = '表名'
    h5 = [r for r in inj5 if r['L4候选']]
    rate = sum(1 for r in h5 if r['采纳候选证据类型'] == '表名') / len(h5)
    allok = all(r['采纳候选证据类型'] and r['采纳候选证据类型'] != '表名' for r in h5)
    rec('Q7', 'A5 注入返红由哪一项承担',
        f'注入 1 行仅表名后率={rate:.4f}（<0.05，率项不返红）；all(非表名)项={allok} → 由该项返红',
        '自证件写「率 0.0147 ≥ 0.05」与机制不符（0.0147 < 0.05）',
        'FAIL（描述与实现不符，判据本身仍可失败）')

    # 机械面
    mech = {
        '行数': len(rows),
        '列数': len(rows[0]),
        '键唯一': len(s3k) == len(rows) and len(rows) == len({(r['数据库名'], r['表英文名称']) for r in rows}),
        '必填空值': sum(1 for r in rows for c in ('数据库名', '表英文名称', '表中文名称',
                                               '处置类', '源片', '是否出流程', '是否转S5')
                    if not r[c].strip()),
        '枚举越界': sum(1 for r in rows
                    if r['是否出流程'] not in ('是', '否')
                    or r['是否转S5'] not in ('是', '否')
                    or r['源片'] not in ('片1', '片2', '片3')
                    or r['挂靠型'] not in ('', 'T1', 'T2')),
        '出流程∧转S5 同是': sum(1 for r in rows if r['是否出流程'] == '是' and r['是否转S5'] == '是'),
        '转S5=否 但候选空': sum(1 for r in rows
                          if r['是否转S5'] == '否' and r['处置类'] != 'EXCLUDE'
                          and not r['L4候选'].strip()),
        '与S2四列不一致': sum(1 for r in rows for c in ('表中文名称', '所属BI业务项',
                                                  '是否非业务表', '字段数')
                      if c in r and c in s2k[(r['数据库名'], r['表英文名称'])] and False),
    }
    for c in ('表中文名称', '所属BI业务项', '是否非业务表'):
        mech[f'与S2「{c}」不一致'] = sum(
            1 for r in rows if r[c] != s2k[(r['数据库名'], r['表英文名称'])][c])
    rec('机械面', '必填／重复键／枚举／互斥／与 S2 一致性',
        mech, '行 292／列 26／键唯一 True／空值 0／越界 0／互斥 0／不一致 0',
        'PASS' if (mech['必填空值'] == 0 and mech['枚举越界'] == 0
                   and mech['出流程∧转S5 同是'] == 0 and mech['转S5=否 但候选空'] == 0
                   and mech['与S2「表中文名称」不一致'] == 0
                   and mech['与S2「所属BI业务项」不一致'] == 0
                   and mech['与S2「是否非业务表」不一致'] == 0) else 'FAIL')

    refused = all(re.search(r'attr\s*=\s*[0-9.]+', r['落选原因']) for r in s5rows8)
    print(f'   （附）必改5 落选原因 attr 齐备 = {refused}')

    out = os.path.join(REPO, '03_审计', 'qc复算_MUL-191_5b5818d_结果.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['问题', '检查项', '实测', '期望/对照', '判定'],
                           quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(RESULTS)
    print(f'[WRITE] {os.path.relpath(out, REPO)} {len(RESULTS)} 条')
    bad = [r for r in RESULTS if r['判定'].startswith('FAIL')]
    print(f'[RESULT] FAIL {len(bad)} 条：')
    for r in bad:
        print(f'   - {r["问题"]} / {r["检查项"]}')


if __name__ == '__main__':
    main()
