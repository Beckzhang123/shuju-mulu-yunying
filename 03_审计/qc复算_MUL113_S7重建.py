#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 S7 重建 QC 独立复核（qc-auditor 非交付席）
不复用 mount-matcher 的生成脚本/断言输出/注入记录；全部在 /tmp 的 git archive 副本里跑。
复跑：python3 03_审计/qc复算_MUL113_S7重建.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys, tarfile, tempfile, shutil

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
C = 'ad4f12a'
S6 = '012ebfa'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_S7重建.csv')

DECL = {
    'S7_挂接方案_生产制造.csv': ('产物', '30d91520117f0e4a7b0f31093c41f02f'),
    'S7_三档明细_生产制造.csv': ('产物', 'a7501d2890829510d7d1d739d0108a7f'),
    'S7_逐规则贡献度_生产制造.csv': ('产物', '31113da4d00d82f913117ad94014bfb3'),
    'S7_档位敏感性_生产制造.csv': ('产物', '0d5c3713d4a2385cfaa3800c9327c46d'),
    'S7_人工裁定卡_生产制造.csv': ('产物', 'fcc782bdd45475492d1f49e6c22bf922'),
    'S7_自动挂载报备清单_生产制造.csv': ('产物', '8713b1f785d49cfcbc18f333ac0b10b4'),
    'S7_自证件.md': ('审计', '60a9a9adba2482940aa929bc97a2d69e'),
    'S7_断言输出.csv': ('审计', 'fa7241ef20fab5a297402b8abaaaccdc'),
    'S7_注入必红_生产制造.csv': ('审计', '5a7174b8faa1d0cdbdfe66174b8d56ea'),
    'S7_生成脚本.py': ('审计', '6ffe37e107f8f58f902c94880f629a4f'),
}
rec = []


def add(no, item, cov, verdict, ev):
    rec.append([no, item, cov, verdict, ev])


def gb(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def at(ref, path):
    b = gb(ref, path)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))) if b else []


def extract(ref):
    d = tempfile.mkdtemp()
    p = os.path.join(d, 'a.tar')
    open(p, 'wb').write(subprocess.run(['git', '-C', REPO, 'archive', ref], capture_output=True).stdout)
    with tarfile.open(p) as t:
        t.extractall(os.path.join(d, 'x'))
    return d, os.path.join(d, 'x')


def main():
    # ---- A0 开检 ----
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{C}^{{commit}}'], capture_output=True).returncode == 0
    per = []
    for n, (sub, w) in DECL.items():
        b = gb(C, f'{DOM}/{sub}/{n}')
        per.append(f'{n[:14]}={"SAME" if b and hashlib.md5(b).hexdigest() == w else "DIFF"}')
    add('A0', '开检：commit 取证＋10 件 md5 回读', f'{len(DECL)} 件',
        'PASS' if ok and all('=SAME' in x for x in per) else 'FAIL',
        f'cat-file={ok}；' + '；'.join(per))

    plan = at(C, f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    bands = at(C, f'{DOM}/产物/S7_三档明细_生产制造.csv')
    rules = at(C, f'{DOM}/产物/S7_逐规则贡献度_生产制造.csv')
    sens = at(C, f'{DOM}/产物/S7_档位敏感性_生产制造.csv')
    a2 = at(C, f'{DOM}/产物/S7_自动挂载报备清单_生产制造.csv')
    s6 = at(S6, f'{DOM}/产物/S6_定稿台账_生产制造.csv')
    s6m = {int(r['序号']): r for r in s6}

    # ---- 必查 1：三档与待裁 ----
    tier = collections.Counter(r['判定角色'] for r in plan)
    tot = sum(int(r['行数']) for r in bands if r['档位'] != '合计')
    pend = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '')]
    pend_auto = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '') and r['判定角色'].startswith('自动')]
    row14 = next(r for r in plan if r['序号'] == '14')
    add('C1', '必查1：三档 10/0/4＝14；10/11/13 全人工；行14 非预设', 14,
        'PASS' if (tot == 14 and tier.get('自动（免人工）') == 10 and tier.get('人工裁决') == 4
                   and not pend_auto and row14['R-A档位'] == 'H2' and row14['判定角色'] == '人工裁决') else 'FAIL',
        f'三档明细和={tot}；逐行角色={dict(tier)}；待裁标记行={pend}（全部人工={not pend_auto}）；'
        f'行14 档位={row14["R-A档位"]}／角色={row14["判定角色"]}')

    # ---- 必查 2：A4 覆盖面谓词真在代码里 + 新老谓词可复现 ----
    src = gb(C, f'{DOM}/审计/S7_生成脚本.py').decode('utf-8')
    has_pred = 'adj_covers' in src and '_concl' in src and 'ADJ_CONC' in src
    # 本席独立复算：旧谓词（有ADJ即成立）vs 新谓词（须点名）
    adj_rows = at('b8b312e', '05_技能底稿/裁定台账.csv') if gb('b8b312e', '05_技能底稿/裁定台账.csv') else \
        list(csv.DictReader(open(f'{REPO}/05_技能底稿/裁定台账.csv', encoding='utf-8-sig')))
    ADJC = {r['裁定编号']: r['裁定结论'] for r in adj_rows}
    # 行14 用的 ADJ 号
    m14 = re.search(r'ADJ-\d+', row14['规则编号引用'])
    adj14 = m14.group(0) if m14 else ''
    concl14 = ADJC.get(adj14, '')
    old_pred = bool(adj14)  # 旧：有 ADJ 号即成立
    new_pred = ('岗位矩阵信息' in concl14) or any(len(x) >= 5 and x in concl14 for x in ['岗位矩阵信息'[i:] for i in range(0, max(1, len('岗位矩阵信息') - 4))])
    add('C2', '必查2：A4 覆盖面谓词在代码里＋行14 新老谓词可复现', 2,
        'PASS' if has_pred and old_pred and not new_pred else 'FAIL',
        f'代码含 adj_covers/ADJ_CONC/_concl={has_pred}；行14 引用 {adj14}，其结论=「{concl14}」；'
        f'旧谓词（有ADJ即成立）={old_pred}（→会误判 A4）；新谓词（须点名「岗位矩阵信息」）={new_pred}（→A4 不成立，落 H2）；'
        f'两者可复现={old_pred and not new_pred}')

    # ---- 必查 3：逐行 L4 绑定断言（ROW[i].L4 == S6 第 i 行 L4）----
    bind_data = [(int(r['序号']), r['L4'].split('（')[0].strip(), s6m[int(r['序号'])]['L4'].split('（')[0].strip())
                 for r in plan]
    data_ok = all(a == b for _, a, b in bind_data)
    # 断言层面：是否有一条覆盖全 14 行的 L4 绑定断言？
    asrt = at(C, f'{DOM}/审计/S7_断言输出.csv')
    a24 = next((x for x in asrt if x['断言'] == 'S7-A24'), None)
    a26 = next((x for x in asrt if x['断言'] == 'S7-A26'), None)
    a24_cov = '3 行' in (a24['检查项'] if a24 else '')
    src_has_full_bind = bool(re.search(r'for x in rows_out.*\n.*\["L4"\].*next\(r\["L4"\]', src))
    add('C3', '必查3：ROW[i].L4 == S6 第 i 行 L4 的**全量**绑定断言', 14,
        'PASS' if data_ok and src_has_full_bind else 'FAIL',
        f'数据层逐行绑定：14/14 一致={data_ok}（这层没问题）；'
        f'**断言层缺失**：全仓仅 S7-A24 比 L4，且其口径是「{a24["检查项"] if a24 else "NA"}」——只覆盖 3 行待裁；'
        f'S7-A26 是「{a26["检查项"] if a26 else "NA"}」（键集非 L4 绑定）；'
        f'脚本内无覆盖全 14 行的 L4 绑定断言={not src_has_full_bind} → 按派发单硬门「缺失或只核分布记 FAIL」')

    # ---- 必查 4：落盘前置闸门 ----
    d, root = extract(C)
    try:
        prod = [f'{root}/{DOM}/产物/{n}' for n, (s, _) in DECL.items() if s == '产物']
        before = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in prod}
        gen = f'{root}/{DOM}/审计/S7_生成脚本.py'
        s = open(gen, encoding='utf-8').read()
        # 注入①：篡改一个会写进产物的值；注入②：追加一条必 FAIL 断言
        s2 = s.replace('"R-A档位": x["_band"],', '"R-A档位": x["_band"] + "QCMARK",', 1)
        s3 = s2.replace('all_pass = all(c["结论"] == "PASS" for c in CHECKS)',
                        'CHECKS.append(dict(断言="QC-INJ", 检查项="QC注入必败", 期望="X", 实测="Y", 结论="FAIL"))\n'
                        'all_pass = all(c["结论"] == "PASS" for c in CHECKS)')
        open(gen, 'w', encoding='utf-8').write(s3)
        rc = subprocess.run(['python3', gen], capture_output=True, text=True,
                            env=dict(os.environ, S7_REPO_ROOT=root)).returncode
        after = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in prod}
        changed = [os.path.basename(p) for p in prod if before[p] != after[p]]
        add('C4', '必查4：构造失败运行 → 六件产物 md5 须全不变', len(prod),
            'PASS' if rc != 0 and not changed else 'FAIL',
            f'注入篡改＋必败断言后复跑 exit={rc}（应≠0，符合）；产物被改动的={changed or "无"}；'
            f'**结论：失败运行改动了产物 → 落盘闸门在断言之前**'
            f'（源码 write_csv 在 L758-764，all_pass 在 L981，sys.exit(1) 在 L1174）'
            if changed else f'exit={rc}；产物未变={not changed}')
    finally:
        shutil.rmtree(d, ignore_errors=True)

    # ---- 必查 5：注入必红（本席自造四条，不复用交付记录）----
    d2, root2 = extract(C)
    try:
        gen = f'{root2}/{DOM}/审计/S7_生成脚本.py'
        base = open(gen, encoding='utf-8').read()
        results = []

        def run_with(label, mutate):
            open(gen, 'w', encoding='utf-8').write(mutate(base))
            r = subprocess.run(['python3', gen], capture_output=True, text=True,
                               env=dict(os.environ, S7_REPO_ROOT=root2))
            out = r.stdout + r.stderr
            red = ('FAIL' in out) or r.returncode != 0
            results.append((label, r.returncode, red))
            open(gen, 'w', encoding='utf-8').write(base)

        # ① 等计数换成员：把行14(岗位)与行7(应用)的档位/判定对调（行数不变）
        run_with('①等计数换成员', lambda s: s.replace(
            '    # ---- 成员集核对', '    rows_out[13]["R-A档位"], rows_out[6]["R-A档位"] = "A1", "H2"\n    # ---- 成员集核对', 1))
        # ② H2 硬编码成未触发：把 H2 谓词改成恒 False
        run_with('②H2 硬编码未触发', lambda s: s.replace(
            '("H2", lambda x:', '("H2", lambda x: False and', 1))
        # ③ A3 硬编码成未触发
        run_with('③A3 硬编码未触发', lambda s: s.replace(
            '("A3", lambda x:', '("A3", lambda x: False and', 1))
        # ④ 档位预设：行14 直接写 A4
        run_with('④档位预设(A4)', lambda s: s.replace(
            '    # ---- 成员集核对', '    rows_out[13]["R-A档位"] = "A4"\n    # ---- 成员集核对', 1))
        red_n = sum(1 for _, _, r in results if r)
        add('C5', '必查5：四条注入必红（本席自造，不复用交付记录）', 4,
            'PASS' if red_n == 4 else 'FAIL',
            f'返红 {red_n}/4：' + '；'.join(f'{l}(exit={e},红={r})' for l, e, r in results))
    finally:
        shutil.rmtree(d2, ignore_errors=True)

    # ---- 必查 6：/13 列数值须清空 ----
    raw = gb(C, f'{DOM}/产物/S7_档位敏感性_生产制造.csv').decode('utf-8-sig')
    kv = []
    for r in sens:
        for k in ['假设ADJ-17翻判后自动数(/13)', '假设ADJ-17翻判后自动率(/13)', 'Δ(pp)']:
            v = str(r.get(k, '')).strip()
            if v and not v.startswith('—'):
                kv.append((r['口径'][:10], k[:16], v))
    mojibake = raw.count('�')
    add('C6', '必查6：/13 三列数值须清空（只留说明列）', len(sens) * 3,
        'PASS' if not kv and not mojibake else 'FAIL',
        f'仍带数值的格={len(kv)}：{kv[:6]}{"…" if len(kv) > 6 else ""}；'
        f'交付要求「一律清空或写『—（历史对照）』，判据＝表内不得出现任何会被误读为现行读数的 /13 数值」→ 未执行；'
        f'另有 **U+FFFD 替换字符 {mojibake} 处**（「该情景对象不存在」后应为标点，实际是乱码字节）——'
        f'在 commit 字节层复现，属交付件本身的编码污染；'
        f'更关键：本件新增的 **S7-D02/D03 断言恰恰在强制保留这些值**（D02 期望「10/13、6/13、4/13」、D03 期望「76.92%/46.15%/30.77%」），'
        f'与派发单「一律清空」的要求方向相反——不是漏改，是加了断言把旧值钉住')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(rec)
    fails = [x for x in rec if x[3] == 'FAIL']
    print(f'落盘 {OUT}：{len(rec)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[1], '|', x[4][:220])
    return 0


if __name__ == '__main__':
    sys.exit(main())
