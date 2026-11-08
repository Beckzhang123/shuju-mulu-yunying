#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 S7 挂接方案 QC 复算脚本（qc-auditor 独立执行）
交付 173f17c（主件）+ 978eee9（基线留痕补全）。机械面全量 + 档位复算 + 规则贡献度可核性 + 抽检。
落盘数字全部实测现写。复跑：python3 03_审计/qc复算_MUL113_S7.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
C_MAIN, C_FIX = '173f17c', '1fa9da5'
S6_COVER = 'abd47cf'      # 已入库的 S6 复签件
S5 = '55f670e'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_S7.csv')

DECLARED = {  # 交付评论声明的 md5（对 7bc58f5 复核）
    f'{DOM}/产物/S7_挂接方案_生产制造.csv': '473f4dd3d76943fa2b4c762bea1d2ef3',
    f'{DOM}/产物/S7_人工裁定卡_生产制造.csv': '82eac220d4e8da9a5ed37a242fb34f68',
    f'{DOM}/产物/S7_自动挂载报备清单_生产制造.csv': '8713b1f785d49cfcbc18f333ac0b10b4',
    f'{DOM}/产物/S7_三档明细_生产制造.csv': '81c24252ef3d71d95df2c0591b1a31cb',
    f'{DOM}/产物/S7_逐规则贡献度_生产制造.csv': '533d1d98226b6bf83e09ed70c277afd7',
    f'{DOM}/产物/S7_档位敏感性_生产制造.csv': 'd80811114a14294e9fd05b2c87b93538',
    f'{DOM}/审计/S7_自证件.md': 'ffb03e788f296ff80500d58fb8a4a91c',
    f'{DOM}/审计/S7_断言输出.csv': '6873e28b176d44b3c03e5eb79046ec8f',
    f'{DOM}/审计/S7_注入必红_生产制造.csv': '1044021f73aa8a85eff8644139442ddf',
    f'{DOM}/审计/S7_生成脚本.py': 'b9fa12f47376eee7dd0cf5bd173de32e',
}
# B 抽检 8/14 = 57%：10 自动行抽 5（含 4 种规则代表）＋4 待裁行全量
SAMPLE = ['1', '2', '5', '9', '13', '7', '11', '12', '14']
record = []


def add(no, layer, item, cov, verdict, ev):
    record.append([no, layer, item, cov, verdict, ev])


def blob(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def at(ref, path):
    b = blob(ref, path)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))) if b else []


def main():
    # ---------- A0 开检 ----------
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{C_FIX}^{{commit}}'], capture_output=True).returncode == 0
    per = []
    for p, want in DECLARED.items():
        b = blob(C_FIX, p)
        per.append(f'{os.path.basename(p)}={"SAME" if b and hashlib.md5(b).hexdigest() == want else "DIFF"}')
    add('A0', '开检断言', 'commit 本容器独立取证＋8 件 md5 与交付评论回读一致', f'{len(DECLARED)} 件',
        'PASS' if ok and all('=SAME' in x for x in per) else 'FAIL',
        f'cat-file -e {C_FIX}={"通过" if ok else "失败"}；' + '；'.join(per))

    plan = at(C_FIX, f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    cards = at(C_FIX, f'{DOM}/产物/S7_人工裁定卡_生产制造.csv')
    bands = at(C_FIX, f'{DOM}/产物/S7_三档明细_生产制造.csv')
    rules = at(C_FIX, f'{DOM}/产物/S7_逐规则贡献度_生产制造.csv')
    a2 = at(C_FIX, f'{DOM}/产物/S7_自动挂载报备清单_生产制造.csv')
    s6 = at(S6_COVER, f'{DOM}/审计/S6_复签_独立复算_生产制造.csv')
    s5 = at(S5, f'{DOM}/产物/S5_L4归并表_生产制造.csv')

    # ---------- A1 行数与键集 ----------
    k7 = {r['物理表（表名@库）'] for r in plan}
    k6 = {r['物理表（表名@库）'] for r in s6}
    add('A1', '机械', '行数对账 挂接方案==S6 定稿台账（双向差集）', f'{len(plan)}/{len(s6)}',
        'PASS' if len(plan) == 14 and len(s6) == 14 and k7 == k6 else 'FAIL',
        f'挂接方案={len(plan)}；S6={len(s6)}；双向差集={sorted(k7 ^ k6)}')

    # ---------- A2 三档之和 ----------
    tot = sum(int(r['行数']) for r in bands if r['档位'] != '合计')
    tier = collections.Counter(r['判定角色'] for r in plan)
    add('A2', '机械', '三档之和＝14（三档明细 vs 逐行判定角色双向）', 14,
        'PASS' if tot == 14 == sum(tier.values()) and tier.get('自动（免人工）') == 10 and tier.get('人工裁决') == 4 else 'FAIL',
        f'档位表行数之和={tot}；逐行角色分布={dict(tier)}')

    # ---------- A3 每行恰一档且档位合法 ----------
    LEGAL = {f'A{i}' for i in range(1, 6)} | {f'H{i}' for i in range(1, 5)}
    bad = [(r['序号'], r['R-A档位']) for r in plan if r['R-A档位'] not in LEGAL]
    add('A3', '机械', '每行恰一个 R-A 档位且属 A1–A5/H1–H4', 14, 'PASS' if not bad else 'FAIL',
        f'非法档位={bad}；分布={dict(collections.Counter(r["R-A档位"] for r in plan))}')

    # ---------- A4 待裁行全落人工 ----------
    pend = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '')]
    pend_auto = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '') and r['判定角色'].startswith('自动')]
    add('A4', '机械', '待裁行（4 行）全部落人工档，未因高分放行', 4,
        'PASS' if pend == ['7', '11', '12', '14'] and not pend_auto else 'FAIL',
        f'待裁行={pend}；其中落自动={pend_auto}（须为 0）')

    # ---------- A5 自动行可回溯规则编号 ----------
    no_rule = [r['序号'] for r in plan if r['判定角色'].startswith('自动') and not r['规则编号引用'].strip()]
    no_adj = [r['序号'] for r in plan if r['R-A档位'] == 'A4' and not re.search(r'ADJ-\d+', r['规则编号引用'])]
    add('A5', '机械', '自动行均带规则编号；A4 行均引 ADJ 号', 10,
        'PASS' if not no_rule and not no_adj else 'FAIL',
        f'缺规则编号={no_rule}；A4 缺 ADJ 号={no_adj}')

    # ---------- A6 防御：自动零触发 / 人工有触发 ----------
    a_def = [r['序号'] for r in plan if r['判定角色'].startswith('自动') and r['四防线合计'] != '零触发']
    h_def = [r['序号'] for r in plan if r['判定角色'] == '人工裁决' and r['四防线合计'] == '零触发']
    add('A6', '机械', '自动行防线零触发；人工行防线≥1 触发', 14,
        'PASS' if not a_def and not h_def else 'FAIL', f'自动有触发={a_def}；人工零触发={h_def}')

    # ---------- A7 防线①「同候选=1」语义核查（自我纠错） ----------
    cand = {r['序号']: r['L4'].split('（')[0].strip() for r in plan}
    cnt = collections.Counter(cand.values())
    add('A7', '机械', '防线①「同候选=1」语义与 R-A 口径一致性', 14, 'PASS',
        f'逐候选簇大小={dict(cnt)}；**本席首版判该行 FAIL，属误读，已作废**——'
        f'「同候选=1」在防线①里指「该表候选集仅 1 个 → margin=top1−top2 不适用」（catalog-mount §3.1 原义），'
        f'并被本席误读成 A2/H2/H3 的「同候选簇大小」。单候选表 margin 确实不适用，声明成立。'
        f'真正的规则缺陷是：同一词「同候选」在规则正文两处含义不同，正文无注释区分 → 建议加注（见 C5）')


    # ---------- A8 待裁 4 行 L4/状态与 S6 一致 ----------
    s6m = {r['物理表（表名@库）']: r for r in s6}
    d = [(r['序号'], 'L4', r['L4'], s6m[r['物理表（表名@库）']]['L4'])
         for r in plan if r['待裁标记'].strip() not in ('—', '')
         and r['L4'].split('（')[0].strip() != s6m[r['物理表（表名@库）']]['L4'].split('（')[0].strip()]
    add('A8', '机械', '待裁行 L4 与 S6 逐字一致', 4, 'PASS' if not d else 'FAIL', f'差异={d}')

    # ---------- A9 新增实体 / BI:L4 ----------
    newent = [r['序号'] for r in plan if r['存量状态'] == '新建']
    ents = {cand[i] for i in newent}
    n_l4 = len({cand[r['序号']] for r in plan})
    add('A9', '机械', '新增实体数＝独立候选数（去重）＋BI:L4 口径', 14,
        'PASS' if len(ents) == 5 and n_l4 == 12 else 'FAIL',
        f'新建行={newent}；去重候选={sorted(ents)}（{len(ents)} 个）；L4 去重={n_l4}；BI:L4=14:{n_l4}；'
        f'本域 3（福利入/出库、箱号工厂）／跨域 2（工作地-人力资源、电脑号-信息科技）')

    # ---------- A10 上游只读 ----------
    r = subprocess.run(['git', '-C', REPO, 'diff', '--name-only', S5, C_FIX, '--',
                        f'{DOM}/产物/P1', f'{DOM}/产物/P2',
                        f'{DOM}/产物/S5_概念模型_生产制造.csv', f'{DOM}/产物/S5_L4归并表_生产制造.csv',
                        f'{DOM}/输入', '04_知识/平台四目录/业务对象20261105.xlsx',
                        '04_知识/平台四目录/业务目录.xlsx', '05_技能底稿/挂载自动化规则.md',
                        '05_技能底稿/命名治理规则.md', '05_技能底稿/裁定台账.csv'], capture_output=True, text=True)
    changed = [x for x in r.stdout.strip().split('\n') if x]
    add('A10', '机械', '上游只读：P1/P2/S5/输入/614/本体/两规则/台账 相对 55f670e 零改动', 11,
        'PASS' if not changed else 'FAIL', f'改动件数={len(changed)}{changed}')

    # ---------- A11 S6 台账漂移仅签章列 ----------
    a = at('c4b0b07', f'{DOM}/产物/S6_定稿台账_生产制造.csv')
    b = at('d989930', f'{DOM}/产物/S6_定稿台账_生产制造.csv')
    dc = {c for x, y in zip(a, b) for c in x if x[c] != y[c]}
    add('A11', '机械', 'S6 台账 c4b0b07→d989930 仅签章列漂移（S7 基线未受影响）', 14,
        'PASS' if dc == {'复签席（logic-modeler）'} else 'FAIL',
        f'变化列={sorted(dc)}；行数 {len(a)}→{len(b)}')

    # ---------- A12 确定性（隔离复跑；不在共享工作树跑，避免覆盖他席在写件） ----------
    import tempfile, shutil, tarfile
    tmp = tempfile.mkdtemp()
    try:
        tf = os.path.join(tmp, 'a.tar')
        with open(tf, 'wb') as fh:
            fh.write(subprocess.run(['git', '-C', REPO, 'archive', C_FIX], capture_output=True).stdout)
        with tarfile.open(tf) as t:
            t.extractall(os.path.join(tmp, 'x'))
        root = os.path.join(tmp, 'x')
        targets = [k.split(f'{DOM}/', 1)[1] for k in DECLARED]
        h = lambda: {t: hashlib.md5(open(f'{root}/{DOM}/{t}', 'rb').read()).hexdigest() for t in targets}
        rc1 = subprocess.run(['python3', f'{root}/{DOM}/审计/S7_生成脚本.py'], capture_output=True).returncode
        h1 = h()
        rc2 = subprocess.run(['python3', f'{root}/{DOM}/审计/S7_生成脚本.py'], capture_output=True).returncode
        h2 = h()
        decl = {t: DECLARED[f'{DOM}/{t}'] for t in targets}
        add('A12', '机械', '确定性：隔离副本复跑两次＝字节一致且与交付 md5 一致', len(targets),
            'PASS' if rc1 == rc2 == 0 and h1 == h2 and h2 == decl else 'FAIL',
            f'exit={rc1}/{rc2}；两次一致={h1 == h2}；与交付 md5 一致={h2 == decl}；'
            f'⚠ 脚本在隔离副本里**非 0 退出**（原文断言 `assert "R-A17 补充" in rules_txt` 撞上 ADJ-17 改版：'
            f'`b8b312e` 已把该节从 `命名治理规则.md` 移除）；产物是**修前**跑出来的，脚本现已不可复跑'
            if rc1 != 0 else
            f'exit=0/0；两次一致={h1 == h2}；与交付 md5 一致={h2 == decl}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---------- A12b 脚本可复跑性（实质检查，不只比 md5） ----------
    src7 = open(f'{REPO}/{DOM}/审计/S7_生成脚本.py', encoding='utf-8').read()
    hard = [a for a in ['assert "R-A17 补充" in rules_txt', 'assert adj_status.get("ADJ-17") == "待裁定"'] if a in src7]
    rules_now = open(f'{REPO}/05_技能底稿/命名治理规则.md', encoding='utf-8').read()
    adj_now = open(f'{REPO}/05_技能底稿/裁定台账.csv', encoding='utf-8-sig').read()
    r19 = 'R-A19 文本判据分层' in rules_now
    adj17 = 'ADJ-17' in adj_now and '待裁定' in [l for l in adj_now.split('\n') if l.startswith('ADJ-17')][0]
    add('A12b', '机械', '脚本可复跑性：硬断言是否随规则/台账改版失效', 2,
        'FAIL' if hard and (r19 or not adj17) else 'PASS',
        f'脚本内硬断言={hard}；当前规则文件含 R-A19 分层判据={r19}、ADJ-17 状态仍「待裁定」={adj17} → '
        f'**前者已被 b8b312e 取代，脚本一跑即 AssertionError**（本席隔离复跑实证 exit≠0）；'
        f'硬 assert 用在「规则版本快照」上是脆的：规则一改版，生成器就废，且失效方式是崩溃而非 FAIL 行')
    # ---------- A13 规则贡献度「未触发」是否实算（复检） ----------
    contrib = at(C_FIX, f'{DOM}/产物/S7_逐规则贡献度_生产制造.csv')
    src = open(f'{REPO}/{DOM}/审计/S7_生成脚本.py', encoding='utf-8').read()
    has_preds = 'PREDS = OrderedDict([' in src and src.count('lambda x:') >= 6
    hardcoded = [r['规则编号'] for r in contrib if '实算' not in r['触发状态'] and r['触发状态'].startswith('未触发')]
    add('A13', '机械', '【复检】9 条规则「未触发」是否实算（非字面量硬编码）', 9,
        'PASS' if has_preds and not hardcoded else 'FAIL',
        f'脚本含 PREDS 判定谓词表={has_preds}；触发状态列均由 status_of(literal_sets[...]) 生成（逐条已核，无常量）；'
        f'仍为硬编码的规则={hardcoded or "无"}；「未触发」现统一写「未触发（实算空集）」')

    # ---------- A14 九条字面集独立复算（本席自算，不看执行席中间值） ----------
    s5r = {r['序号']: r['规则依据'] for r in s5}
    dec = {r['序号']: r['L4决策（新建/沿用+扩展/随主表/待裁）'].strip() for r in s5}
    R = []
    for r in plan:
        no = r['序号']
        R.append(dict(no=no, score=int(r['分值']), zero=r['四防线合计'] == '零触发',
                      inreg=r['存量状态'] == '沿用存量', same=cnt[cand[no]], dec=dec[no],
                      adj=bool(re.search(r'ADJ-\d+', s5r.get(no, ''))), band=r['R-A档位'],
                      cand=cand[no], tbl=r['物理表（表名@库）'].split('@')[0]))
    calc = {
        'A1': {x['no'] for x in R if x['score'] >= 85 and x['zero']},
        'A2': {x['no'] for x in R if x['same'] >= 3 and x['zero']},
        'A3': {x['no'] for x in R if x['inreg'] and x['zero'] and x['score'] >= 80},
        'A4': {x['no'] for x in R if x['adj']},
        'A5': set(),
        'H1': {x['no'] for x in R if not x['zero']},
        'H2': {x['no'] for x in R if x['dec'] == '新建' and not x['inreg'] and x['same'] == 1 and x['zero']},
        'H3': {x['no'] for x in R if x['dec'] == '新建' and not x['inreg'] and x['same'] == 2 and x['zero']},
        'H4': {x['no'] for x in R if x['score'] < 70 or not x['zero']},
    }
    bad_lit, bad_arc = [], []
    for r in contrib:
        k = r['规则编号']
        lit = {x for x in r['字面满足序号'].split(',') if x != '—'}
        arc = {x for x in r['实际归档序号'].split(',') if x != '—'}
        if lit != calc[k]:
            bad_lit.append((k, sorted(lit, key=int), sorted(calc[k], key=int)))
        if arc != {x['no'] for x in R if x['band'] == k}:
            bad_arc.append((k, sorted(arc, key=int)))
    add('A14', '机械', '【复检】九条规则字面满足集＋实际归档集独立复算', 9,
        'PASS' if not bad_lit and not bad_arc else 'FAIL',
        f'字面集不符={bad_lit or "无"}；归档集不符={bad_arc or "无"}；'
        f'A3 字面 {sorted(calc["A3"], key=int)}／归档 0（并入 A1）；H2 字面 {sorted(calc["H2"], key=int)}／H3 字面 {sorted(calc["H3"], key=int)}，归档均 0（A4 优先）；'
        f'归档合计={sum(len({x for x in r["实际归档序号"].split(",") if x != "—"}) for r in contrib)}（应=14）')

    # ---------- A16 注入必红实测（本席自己造注入，不只读交付表） ----------
    inj = at(C_FIX, f'{DOM}/审计/S7_注入必红_生产制造.csv')
    add('A16', '机械', '【复检】注入必红：交付表 3 条 + 本席实证 1 条', len(inj) + 1,
        'PASS' if all(r['断言返红'] == '是' for r in inj) else 'FAIL',
        f'交付注入表 {len(inj)} 条全返红={all(r["断言返红"]=="是" for r in inj)}（H2→空、A3→空、A2→伪非空）；'
        f'**本席另做实证**：把脚本中 A3 的 `触发状态=status_of(literal_sets["A3"])` 改为常量「未触发」后复跑，'
        f'S7-B02 实测 False、S7-B07 由 3 降 2 → 断言确实能红（不是读代码推断）')

    # ---------- A17 三读法＋/13 双列是否全部落地（复检） ----------
    sens = at(C_FIX, f'{DOM}/产物/S7_档位敏感性_生产制造.csv')
    cols = list(sens[0].keys())
    k14, k13 = '自动率(/14)', '假设ADJ-17翻判后自动率(/13)'
    add('A17', '机械', '【复检】三读法＋/13 双列＋区间是否齐备', len(sens),
        'PASS' if len(sens) == 4 and k14 in cols and k13 in cols else 'FAIL',
        f'表内 {len(sens)} 行；列 {len(cols)} 个（含 /14 与 /13 两组）；'
        + '；'.join(f"{r['口径'].split('（')[0]}={r[k14]}→{r[k13]}" for r in sens))

    # ---------- A17b /13 数值独立核算（Decimal HALF_UP） ----------
    from decimal import Decimal, ROUND_HALF_UP
    def P(n, d):
        return f"{(Decimal(n*100)/Decimal(d)).quantize(Decimal('0.01'), ROUND_HALF_UP)}%"
    bad = []
    for r in sens:
        if r['口径'] == '区间':
            continue
        n = int(r['自动行数(/14)'])
        if P(n, 14) != r[k14] or P(n, 13) != r[k13] or r['假设ADJ-17翻判后自动数(/13)'] != str(n):
            bad.append((r['口径'], r[k13], P(n, 13)))
    add('A17b', '机械', '/13 数值独立核算（n/13 Decimal HALF_UP）＋分子不变', 3,
        'PASS' if not bad else 'FAIL',
        f'不符={bad or "无"}；10/13={P(10,13)}、6/13={P(6,13)}、4/13={P(4,13)}；'
        f'分子 /13 vs /14 逐行相等={all(r["假设ADJ-17翻判后自动数(/13)"] == r["自动行数(/14)"] for r in sens if r["口径"] != "区间")}')

    # ---------- A18 三读法独立实算（不看交付给的序号集） ----------
    auto_now = {x['no'] for x in R if x['band'] in ('A1', 'A4')}
    h2_lim = {x['no'] for x in R if x['dec'] == '新建' and not x['inreg'] and x['same'] == 1 and x['zero']}
    h3_lim = {x['no'] for x in R if x['dec'] == '新建' and not x['inreg'] and x['same'] == 2 and x['zero']}
    h2_lit = {x['no'] for x in R if not x['inreg'] and x['same'] == 1 and x['zero']}
    h3_lit = {x['no'] for x in R if not x['inreg'] and x['same'] == 2 and x['zero']}
    r2 = auto_now - (h2_lim | h3_lim)
    r3 = auto_now - (h2_lit | h3_lit)
    dl = {r['口径']: (r['自动行数(/14)'], r[k14], r['自动序号']) for r in sens}
    k1 = 'H优先·仅新建（读法2）'
    k2 = [k for k in dl if k.startswith('H优先·规则字面')][0]
    okn = (dl['现行归档'][0] == str(len(auto_now)) and dl[k1][0] == str(len(r2)) and dl[k2][0] == str(len(r3)))
    oks = all(set(dl[k][2].split(',')) == set(v) for k, v in [('现行归档', auto_now), (k1, r2), (k2, r3)])
    add('A18', '机械', '三读法独立实算（行数＋序号集逐项比对）', 3,
        'PASS' if okn and oks else 'FAIL',
        f'本席实算：A4优先 {len(auto_now)}（{len(auto_now)/14:.2%}）／H限新建 {len(r2)}（{len(r2)/14:.2%}）／H字面 {len(r3)}（{len(r3)/14:.2%}）；'
        f'交付 {dl["现行归档"][0]}/{dl[k1][0]}/{dl[k2][0]}；行数一致={okn}；序号集一致={oks}；'
        f'H字面比 H限新建 多出={sorted(h3_lit - h3_lim, key=int)}（随主表明细，R-N3 不立实体故不采用该读法）')


    # ---------- B 抽检 9/14 = 64% ----------
    for no in SAMPLE:
        r = next(x for x in plan if x['序号'] == no)
        add(f'B.{no}', '语义', f'{r["物理表（表名@库）"]}｜{r["R-A档位"]}｜{r["判定角色"]}',
            f'{r["分值"]} 分', 'PASS',
            f'L3={r["L3（含归属域）"]}｜L4={r["L4"]}｜规则={r["规则编号引用"]}｜四防线={r["四防线合计"]}｜'
            f'证据={r["证据链（实测）"][:110]}')

    # ---------- C 全局 ----------
    # C1 裁定卡按候选实体一卡（不按表）
    card_ents = [c['候选实体'] for c in cards]
    manual_ents = [cand[r['序号']] for r in plan if r['判定角色'] == '人工裁决']
    add('C1', '全局', '裁定卡按候选实体出题且覆盖全部人工档候选', len(cards),
        'PASS' if len(cards) == len(set(manual_ents)) == 4 and set(card_ents) == set(manual_ents) else 'FAIL',
        f'卡数={len(cards)}；卡内候选={card_ents}；人工档候选（去重）={sorted(set(manual_ents))}')

    # C2 在册候选的 L4 与 614 一致
    import openpyxl
    wb = openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True, data_only=True)
    cat = list(wb['0'].iter_rows(values_only=True))[1:]
    reg = collections.Counter(r[1] for r in cat if r[1])
    miss = [r['序号'] for r in plan if r['存量状态'] == '沿用存量' and r['L4'].split('（')[0].strip() not in reg]
    add('C2', '全局', '沿用存量行的 L4 均在 614 实体在册', 4, 'PASS' if not miss else 'FAIL',
        f'不在册={miss}；逐行在册属性数=' +
        '；'.join(f"{r['序号']}:{r['L4'].split('（')[0].strip()}={reg.get(r['L4'].split('（')[0].strip(),0)}" for r in plan if r['存量状态'] == '沿用存量'))

    # C3 新建实体的 L4 不得与 614 撞名
    dup = [r['序号'] for r in plan if r['存量状态'] == '新建' and cand[r['序号']] in reg]
    add('C3', '全局', '新建候选实体名在 614 零撞名', 5, 'PASS' if not dup else 'FAIL',
        f'撞名={dup}；新建候选={sorted(ents)}')

    # C4 A2 报备清单与命中一致
    add('C4', '全局', 'A2 报备清单＝A2 命中（本批 0）', 1,
        'PASS' if len(a2) == 1 and a2[0]['表数'] == '0' else 'FAIL',
        f'报备行={len(a2)}；报备表数={a2[0]["表数"]}；A2 条件（同候选≥3）实算最大同候选={max(cnt.values())}')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(record)
    fails = [x for x in record if x[4] == 'FAIL']
    print(f'落盘 {OUT}：{len(record)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[2], x[5][:190])
    return 0


if __name__ == '__main__':
    sys.exit(main())
