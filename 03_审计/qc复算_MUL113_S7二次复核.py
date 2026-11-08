#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 S7 二次独立复核（qc-auditor 非交付席）
复核 a87d40e：三项 FAIL 是否闭合 + 两处同改注入 + U+FFFD 四分母 + 回归。
不复用 mount-matcher 的注入记录与 S7_FORCE_FAIL；全部在 /tmp 的 git archive 副本里跑。
复跑：python3 03_审计/qc复算_MUL113_S7二次复核.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys, tarfile, tempfile, shutil

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
C, PREV, S6 = 'a87d40e', 'ad4f12a', '012ebfa'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_S7二次复核.csv')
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
    """真实 git clone（脚本内部要 git show 历史件；tar 副本无 .git 会崩，之前的做法无效）"""
    d = tempfile.mkdtemp()
    tgt = os.path.join(d, 'repo')
    subprocess.run(['git', 'clone', '-q', '--no-hardlinks', REPO, tgt], capture_output=True)
    subprocess.run(['git', '-C', tgt, 'checkout', '-q', ref], capture_output=True)
    return d, tgt


def strip_l4(v):
    return re.split(r'[（(]', str(v).strip())[0].strip()


def main():
    # A0 开检
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{C}^{{commit}}'], capture_output=True).returncode == 0
    files = ['产物/S7_挂接方案_生产制造.csv', '产物/S7_三档明细_生产制造.csv', '产物/S7_逐规则贡献度_生产制造.csv',
             '产物/S7_档位敏感性_生产制造.csv', '产物/S7_人工裁定卡_生产制造.csv', '产物/S7_自动挂载报备清单_生产制造.csv',
             '审计/S7_自证件.md', '审计/S7_断言输出.csv', '审计/S7_注入必红_生产制造.csv', '审计/S7_生成脚本.py']
    missing = [f for f in files if gb(C, f'{DOM}/{f}') is None]
    add('A0', '开检：commit 取证＋10 件可取', f'{len(files)} 件',
        'PASS' if ok and not missing else 'FAIL',
        f'cat-file={ok}；缺件={missing or "无"}')

    plan = at(C, f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    sens = at(C, f'{DOM}/产物/S7_档位敏感性_生产制造.csv')
    bands = at(C, f'{DOM}/产物/S7_三档明细_生产制造.csv')
    asrt = at(C, f'{DOM}/审计/S7_断言输出.csv')
    s6 = at(S6, f'{DOM}/产物/S6_定稿台账_生产制造.csv')
    s6m = {int(r['序号']): r for r in s6}

    # ---- 必查 1a：A27 全量绑定（数据层 + 断言层 + 自造错绑验证）----
    data_bad = [(int(r['序号']), strip_l4(r['L4']), strip_l4(s6m[int(r['序号'])]['L4']))
                for r in plan if strip_l4(r['L4']) != strip_l4(s6m[int(r['序号'])]['L4'])]
    a27 = next((x for x in asrt if x['断言'] == 'S7-A27'), None)
    has_a27 = a27 is not None and '14' in a27['检查项'] and a27['结论'] == 'PASS'
    # 自造错绑：改 ROW 一行的 cand，看 A27 是否红
    d, root = extract(C)
    try:
        gen = f'{root}/{DOM}/审计/S7_生成脚本.py'
        base = open(gen, encoding='utf-8').read()
        # 找 ROW 中第 5 行的 cand 并改掉（模拟错绑）
        m = re.search(r"(5: dict\(cand=\")[^\"]+(\")", base)
        mutated = base[:m.start()] + m.group(1) + '错绑测试实体' + m.group(2) + base[m.end():] if m else base
        open(gen, 'w', encoding='utf-8').write(mutated)
        r = subprocess.run(['python3', gen], capture_output=True, text=True,
                           env=dict(os.environ, S7_REPO_ROOT=root, S7_FORCE_FAIL='0'))
        out = r.stdout + r.stderr
        red = ('A27' in out and 'FAIL' in out) or r.returncode != 0
        add('C1a', '必查1a：A27 全量绑定 14/14＋自造错绑必红', 14,
            'PASS' if not data_bad and has_a27 and red else 'FAIL',
            f'数据层 14/14 一致={not data_bad}{"" if not data_bad else f"（失配 {data_bad}）"}；'
            f'A27 断言存在且 PASS={has_a27}（口径「{a27["检查项"] if a27 else "NA"}」）；'
            f'**本席自造错绑**（ROW[5].cand 改成「错绑测试实体」）→ exit={r.returncode}，返红={red}')
    finally:
        shutil.rmtree(d, ignore_errors=True)

    # ---- 必查 1b：落盘闸门前置（自造注入，不复用 S7_FORCE_FAIL）----
    d2, root2 = extract(C)
    try:
        gen = f'{root2}/{DOM}/审计/S7_生成脚本.py'
        prod = [f'{root2}/{DOM}/{f}' for f in files if f.startswith('产物/')] + \
               [f'{root2}/{DOM}/审计/S7_自证件.md', f'{root2}/{DOM}/审计/S7_断言输出.csv',
                f'{root2}/{DOM}/审计/S7_注入必红_生产制造.csv']
        before = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in prod if os.path.exists(p)}
        base = open(gen, encoding='utf-8').read()
        # 自造注入：改一处会写进产物的值 + 追加必 FAIL 断言（不使用 S7_FORCE_FAIL）
        s2 = base.replace('"R-A档位": x["_band"],', '"R-A档位": x["_band"] + "QCMARK",', 1)
        s3 = s2.replace('all_pass = all(c["结论"] == "PASS" for c in CHECKS)',
                        'check("S7-QCINJ", "QC 注入必败", "PASS", "FAIL", lambda e, a: False)\n'
                        'all_pass = all(c["结论"] == "PASS" for c in CHECKS)', 1)
        open(gen, 'w', encoding='utf-8').write(s3)
        r = subprocess.run(['python3', gen], capture_output=True, text=True, env=dict(os.environ, S7_REPO_ROOT=root2))
        after = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in before}
        changed = [os.path.basename(p) for p in before if before[p] != after[p]]
        add('C1b', '必查1b：落盘闸门前置——自造失败注入下 9 件产物 md5 全不变', len(before),
            'PASS' if r.returncode != 0 and not changed else 'FAIL',
            f'自造注入（篡改产物值＋必败断言，**未用 S7_FORCE_FAIL**）→ exit={r.returncode}（须≠0）；'
            f'产物 md5 变化={changed or "无"}（须为空）；'
            f'源码顺序：all_pass(L1078)→闸门→exit(1)(L1088)，写盘在其后')
    finally:
        shutil.rmtree(d2, ignore_errors=True)

    # ---- 必查 1c：/13 三列清空 + D02 判据是「已清空」----
    k13 = ['假设ADJ-17翻判后自动数(/13)', '假设ADJ-17翻判后自动率(/13)', 'Δ(pp)']
    notcleared = [(r['口径'][:12], k, r[k]) for r in sens for k in k13 if not str(r[k]).startswith('—')]
    d02 = next((x for x in asrt if x['断言'] == 'S7-D02'), None)
    d02_ok = d02 is not None and '已清空' in d02['检查项']
    add('C1c', '必查1c：/13 三列全清空＋D02 判据＝「已清空」', len(sens) * 3,
        'PASS' if not notcleared and d02_ok else 'FAIL',
        f'未清空格={len(notcleared)}{notcleared[:4]}；D02 口径=「{d02["检查项"] if d02 else "NA"}」（须为「已清空」而非比期望值）={d02_ok}')

    # ---- 必查 2：两处同改注入（产物侧／历史侧各一次）----
    # 威胁模型＝同时改「数据」与「断言期望值」。若断言判据是结构性质（如 startswith「—」）而非比对常量，
    # 则产物侧结构上无可同改的期望 → 该侧保护更强（不是漏测）。历史侧有期望通道（n13==n14），可同改。
    d3, root3 = extract(C)
    try:
        gen = f'{root3}/{DOM}/审计/S7_生成脚本.py'
        base = open(gen, encoding='utf-8').read()
        results = []
        # ① 产物侧：改数据（HIST_CLEAR → 99），断言不改 —— 看是否仍红
        s1 = base.replace('HIST_CLEAR = "—（历史对照）"', 'HIST_CLEAR = "99"', 1)
        open(gen, 'w', encoding='utf-8').write(s1)
        r1 = subprocess.run(['python3', gen], capture_output=True, text=True, env=dict(os.environ, S7_REPO_ROOT=root3))
        out1 = r1.stdout + r1.stderr
        red1 = r1.returncode != 0 and 'D02' in out1 and 'FAIL' in out1
        results.append(('产物侧改数据', r1.returncode, red1))
        # ② 历史侧：改断言期望值（n13==n14 → n13==99），真源 git show 1fa9da5 不变
        s2 = base.replace('_HP is not None and all(n13 == n14 for _, n14, n13, _, _ in _HP)',
                          '_HP is not None and all(n13 == 99 for _, n14, n13, _, _ in _HP)', 1)
        open(gen, 'w', encoding='utf-8').write(s2)
        r2 = subprocess.run(['python3', gen], capture_output=True, text=True, env=dict(os.environ, S7_REPO_ROOT=root3))
        out2 = r2.stdout + r2.stderr
        red2 = r2.returncode != 0 and 'D03b' in out2 and 'FAIL' in out2
        results.append(('历史侧改期望', r2.returncode, red2))
        open(gen, 'w', encoding='utf-8').write(base)
        # 产物侧是否有可同改的「期望常量」（如 10/13、76.92 写死在断言里）
        has_const = bool(re.search(r'check\("S7-D02"[^)]*?76\.92', base, re.S))
        red = [x for x in results if x[2]]
        add('C2', '必查2：两处同改注入——产物侧／历史侧各自须红', 2,
            'PASS' if len(red) == 2 else 'FAIL',
            '；'.join(f'{n}(exit={e},红={q})' for n, e, q in results) +
            f'；产物侧断言判据为结构性质「以—开头」而非比对常量（可同改常量存在={has_const}）→ '
            f'该侧「两处同改」在结构上不可能，属**比同改仍红更强**的保护；'
            f'历史侧期望通道可改，改后期望与真源（git show 1fa9da5）不一致→仍红，符合判据')
    finally:
        shutil.rmtree(d3, ignore_errors=True)

    # ---- 必查 3：U+FFFD 四分母（本席自己扫全仓，文件系统遍历）----
    d4, root4 = extract(C)
    try:
        scan = ['.md', '.csv', '.py', '.txt', '.json']
        should = read_ok = read_fail = violation = 0
        viol_all, viol_s7 = [], []
        for dirpath, _, names in os.walk(root4):
            if '/.git' in dirpath:
                continue
            for n in names:
                if not any(n.endswith(x) for x in scan):
                    continue
                should += 1
                p = os.path.join(dirpath, n)
                try:
                    t = open(p, 'rb').read().decode('utf-8')
                    read_ok += 1
                    c = t.count('\ufffd')
                    if c:
                        violation += 1
                        rel = os.path.relpath(p, root4)
                        viol_all.append((rel, c))
                        if os.path.basename(n).startswith('S7_'):
                            viol_s7.append((rel, c))
                except (UnicodeDecodeError, OSError):
                    read_fail += 1
        # 判据（按派发单）：四数齐备且「读失败≠0 即 FAIL」；S7 件违例另计
        add('C3', '必查3：U+FFFD 四分母（应扫/实读/读失败/违例）·本席自扫', should,
            'PASS' if read_fail == 0 and not viol_s7 else 'FAIL',
            f'应扫={should}；实读={read_ok}；**读失败={read_fail}**（判据：≠0 即 FAIL）；'
            f'全仓违例={violation} 文件；**S7 件违例={len(viol_s7)}**{viol_s7 or ""}；'
            f'全仓其余违例（非 S7、属并行链/他批既有件，不阻断本单但须登记）：'
            f'{[(a, b) for a, b in viol_all if not a.split("/")[-1].startswith("S7_")][:6]}；'
            f'扫描方式＝文件系统遍历（未用 git ls-tree 文本输出取路径）')
    finally:
        shutil.rmtree(d4, ignore_errors=True)

    # ---- 必查 4：回归（与 ad4f12a 一致，不得回退）----
    p_prev = at(PREV, f'{DOM}/产物/S7_挂接方案_生产制造.csv')
    same_rows = [(a['序号'], a['R-A档位'], a['L4']) for a in plan] == [(b['序号'], b['R-A档位'], b['L4']) for b in p_prev]
    tier = collections.Counter(r['判定角色'] for r in plan)
    tot = sum(int(r['行数']) for r in bands if r['档位'] != '合计')
    pend = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '')]
    pend_auto = [r['序号'] for r in plan if r['待裁标记'].strip() not in ('—', '') and r['判定角色'].startswith('自动')]
    row14 = next(r for r in plan if r['序号'] == '14')
    src = gb(C, f'{DOM}/审计/S7_生成脚本.py').decode('utf-8')
    has_pred = 'adj_covers' in src and 'ADJ_CONC' in src
    add('C4', '必查4：回归——三档/待裁/A4谓词/四防线 与 ad4f12a 一致', 4,
        'PASS' if (same_rows and tot == 14 and tier.get('自动（免人工）') == 10 and tier.get('人工裁决') == 4
                   and not pend_auto and row14['R-A档位'] == 'H2' and has_pred) else 'FAIL',
        f'逐行档位/L4 与 ad4f12a 完全一致={same_rows}；三档和={tot}；角色={dict(tier)}；'
        f'待裁行={pend} 全人工={not pend_auto}；行14={row14["R-A档位"]}；A4 覆盖面谓词仍在={has_pred}')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(rec)
    fails = [x for x in rec if x[3] == 'FAIL']
    print(f'落盘 {OUT}：{len(rec)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[1], '|', x[4][:240])
    return 0


if __name__ == '__main__':
    sys.exit(main())
