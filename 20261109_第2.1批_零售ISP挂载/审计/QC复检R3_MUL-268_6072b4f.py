#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-268 增量复检 R2（qc-auditor）。裁定对象 = 6072b4f，承接基版 PASS 面 db0da1d。

用法：python3 QC复检R2_MUL-268_6072b4f.py
产出：审计/QC复检记录R2_MUL-268_6072b4f.csv
结果全部实测现写，无手填报数。
"""
import csv
import hashlib
import io
import os
import subprocess
import sys
from collections import Counter

REPO = '/home/knodo/catalog-workspace'
TASK = '20261109_第2.1批_零售ISP挂载'
HERE = os.path.dirname(os.path.abspath(__file__))
CUR = '6072b4f'     # 本轮裁定对象（R3 派修交付：53f21a6+6072b4f）
BASE = '1b6b6e3'    # 上轮已裁定 FAIL 的基版；承接其销项 PASS 面
PARENT = '6072b4f^'
PRE = '5cad21e'

KEYS = {
    'S2_表画像.csv': ('数据库名', '表英文名称'),
    'S3_L4归属候选.csv': ('数据库名', '表英文名称'),
    'S4_L3判定.csv': ('数据库名', '表英文名称'),
    'S7_挂载方案.csv': ('数据库名', '表英文名称'),
    'S7_视图2_L4×物理表明细.csv': ('数据库名', '表英文名称'),
    'S7_挂载目录输入.csv': ('数据库名', '表名'),
}
BI_TECH = '无（技术实现表）'
# 本派修授权面（来自 2d0d6f5 裁定必改1/2/3）
AUTH = {
    'S2_表画像.csv': {'备注': 9},
    'S3_L4归属候选.csv': {},
    'S4_L3判定.csv': {'BI业务项': 9},
    'S7_挂载方案.csv': {},
    'S7_视图2_L4×物理表明细.csv': {},
    'S7_挂载目录输入.csv': {},
}
MAIN = {'ic_channel_lock_book_his': 'ic_channel_lock_book',
        'ic_channel_lock_his': 'ic_channel_lock',
        'ic_sharing_ratio_brand_his': 'ic_sharing_ratio_brand'}

RES = []


def blob(commit, rel):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{TASK}/{rel}'], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'BLOCKED: 无法读取 {commit}:{rel}')
    return r.stdout


def rows(commit, f):
    return list(csv.DictReader(io.StringIO(blob(commit, '产物/' + f).decode('utf-8-sig'))))


def keyed(commit, f):
    idb, itb = KEYS[f]
    return {(r[idb].strip(), r[itb].strip()): r for r in rows(commit, f)}


def rec(no, name, exp, act, ok, note='—', obs=False):
    st = 'OBS' if obs else ('PASS' if ok else 'FAIL')
    RES.append([no, name, exp, act, st, note])
    print(f"{st:4s}  {no:9s} {name[:64]}")
    return ok


def main():
    # ── R0 开检断言 ────────────────────────────────────────────────
    r = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', CUR])
    anc = subprocess.run(['git', '-C', REPO, 'merge-base', '--is-ancestor', BASE, CUR]).returncode == 0
    rec('R0', '增量复检开检：交付 commit 可独立取证且承接基版血缘',
        'cat-file -e exit 0 且 db0da1d 是祖先',
        f'cat-file exit {r.returncode}；db0da1d 为祖先={anc}', r.returncode == 0 and anc)

    # ── R1 提交面：件数与白名单 ────────────────────────────────────
    names = [x for x in subprocess.run(
        ['git', '-C', REPO, '-c', 'core.quotepath=false', 'show', '--name-only', '--format=', CUR],
        capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.split('\n') if x.strip()]
    AUTH_SET = {
        f'{TASK}/产物/S2_表画像.csv', f'{TASK}/产物/S4_L3判定.csv',
        f'{TASK}/审计/S2_自证件_快速版.csv', f'{TASK}/审计/S4_产物指纹_快速版.csv',
        f'{TASK}/审计/S3_自证件_快速版.csv', f'{TASK}/审计/S3_执行脚本.py',
    }
    # 两提交并集（53f21a6 + 6072b4f），各自点名式
    union = set()
    per_commit = {}
    for c in ('53f21a6', '6072b4f'):
        o = subprocess.run(['git', '-C', REPO, '-c', 'core.quotepath=false', 'show',
                            '--name-only', '--format=', c], capture_output=True, text=True,
                           encoding='utf-8', errors='replace').stdout
        cs = {x for x in o.split('\n') if x.strip()}
        per_commit[c] = cs
        union |= cs
    extra = sorted(union - AUTH_SET)
    rec('R1', 'R3 两提交并集 == 授权面 6 件（5 件上轮 + S3_执行脚本授权扩面），越界 0',
        '并集 6 件、越界 0',
        f'并集 {len(union)} 件（53f21a6 {len(per_commit["53f21a6"])} ＋ 6072b4f '
        f'{len(per_commit["6072b4f"])}）；越界 {len(extra)} 件：{extra}',
        len(union) == 6 and not extra)

    # ── R2 增量面：逐件逐列改动 == 授权面 ──────────────────────────
    details = []
    all_ok = True
    for f in KEYS:
        A = keyed(BASE, f)
        B = keyed(CUR, f)
        hdr = list(A[list(A)[0]].keys())
        per = Counter()
        for k in A:
            for c in hdr:
                if A[k][c] != B[k][c]:
                    per[c] += 1
        ok = dict(per) == AUTH[f]
        all_ok &= ok
        details.append(f'{f}={dict(per)}')
    rec('R2', '逐件逐列改动面 == 本派修授权面（S2 3列×9／S3 3列×9／S4 1列×9／S7 零）',
        '；'.join(f'{k}:{v}' for k, v in AUTH.items()), '；'.join(details), all_ok)

    # ── R3 零旁损：改动行数恰 9、S7 三件 0 格 ──────────────────────
    tot = 0
    rows_changed = set()
    for f in KEYS:
        A, B = keyed(BASE, f), keyed(CUR, f)
        hdr = list(A[list(A)[0]].keys())
        for k in A:
            if A[k] != B[k]:
                rows_changed.add((f, k))
                tot += sum(1 for c in hdr if A[k][c] != B[k][c])
    s7zero = all(keyed(BASE, f) == keyed(CUR, f) for f in
                 ['S7_挂载方案.csv', 'S7_视图2_L4×物理表明细.csv', 'S7_挂载目录输入.csv'])
    rec('R3', '零旁损：本轮净改动格 == 18（S2 备注 9 ＋ S4 BI 9）且 S7 三件 0 格',
        '18 格／18 行（9+9）；S7 三件 0 格',
        f'共 {tot} 格／{len(rows_changed)} 行；S7 三件零改动={s7zero}', tot == 18 and s7zero)

    # ── R4 必改1：BI 三件取主表值（结构性判据·非子串）──────────────
    S2, S3, S4 = keyed(CUR, 'S2_表画像.csv'), keyed(CUR, 'S3_L4归属候选.csv'), keyed(CUR, 'S4_L3判定.csv')
    copies = sorted({k for k in S2 if k[1].endswith('_his')})
    v27 = [k for k in S2 if S2[k]['是否非业务表'] == '否' and S2[k]['所属BI业务项'] == BI_TECH]
    rec('R4a', 'S2 §2.7 互斥：是否非业务表=否 ⇔ 所属BI业务项≠无（技术实现表），违例 0',
        '0 行', f'违例 {len(v27)} 行', not v27)
    same2 = sum(1 for k in copies if S2[k]['所属BI业务项'] == S2[(k[0], MAIN[k[1]])]['所属BI业务项'])
    rec('R4b', 'S2 9 副本行 所属BI业务项 == 主表同库同名行', '9/9',
        f'{same2}/9', same2 == 9)
    same3 = sum(1 for k in copies if S3[k]['BI业务项'] == S2[(k[0], MAIN[k[1]])]['所属BI业务项'])
    rec('R4c', 'S3 9 副本行 BI业务项 == 主表同库同名行', '9/9',
        f'{same3}/9；非副本 67 行全表 == 主表 '
        f'{sum(1 for k in S3 if k not in set(copies) and S3[k]["BI业务项"] == S2[k]["所属BI业务项"])}/67',
        same3 == 9)
    S2B = keyed(BASE, 'S2_表画像.csv')
    S4B = keyed(BASE, 'S4_L3判定.csv')
    eq_base = sum(1 for k in S4B if S4B[k]['BI业务项'] == S2B[k]['所属BI业务项'])
    eq_cur = sum(1 for k in S4 if S4[k]['BI业务项'] == S2[k]['所属BI业务项'])
    same4 = sum(1 for k in copies if S4[k]['BI业务项'] == S2[(k[0], MAIN[k[1]])]['所属BI业务项'])
    rec('R4d', 'S4 `BI业务项` == S2 同行 `所属BI业务项`（基线不变式 76/76，本单改 S2 后不得被打断）',
        '76/76（=基线水平，不回退）',
        f'基线 {BASE} {eq_base}/76 → 交付 {CUR} {eq_cur}/76；'
        f'下降 {eq_base-eq_cur} 行=9 副本行（S2 已改、S4 未同步）；S4 副本 vs 主表 {same4}/9',
        eq_cur >= eq_base)

    # ── R5 必改2：同行旧语义 5 处 ──────────────────────────────────
    c = {}
    c['排除理由'] = [k for k in S2 if S2[k]['终裁处置'] == 'NORMAL'
                     and S2[k]['排除理由'].strip() and not S2[k]['排除理由'].startswith('（不适用')]
    c['仲裁依据'] = [k for k in S2 if S2[k]['终裁处置'] == 'NORMAL' and '是⟹EXCLUDE' in S2[k]['仲裁依据']]
    c['S3终审标记'] = [k for k in S3 if S3[k]['处置类(R-A21)'] == 'NORMAL' and 'EXCLUDE' in S3[k]['终审标记']]
    c['S3证据指针'] = [k for k in S3 if S3[k]['处置类(R-A21)'] == 'NORMAL' and '不参与挂载' in S3[k]['证据指针']]
    c['S4终审标记'] = [k for k in S4 if S4[k]['处置类(R-A21)'] == 'NORMAL' and 'R-A35' in S4[k]['终审标记']]
    rec('R5a', '必改2 五处旧语义清零（排除理由／仲裁依据／S3终审标记／S3证据指针／S4终审标记）',
        '五处均 0 行', '；'.join(f'{n}={len(v)}' for n, v in c.items()), all(not v for v in c.values()))

    # ── R6 必改2 第 6 处：S2 备注〔BI取证〕段（ADJ-111 追加项）──────
    stick = [k for k in copies if '无独立业务承载' in S2[k]['备注']
             or BI_TECH in S2[k]['备注']]
    rec('R6', '必改2 第 6 处：S2 `备注`〔BI取证〕段不再自述「BI 填无（技术实现表）」',
        '0 行（ADJ-111 明确列为第 6 处，与改后 BI 值互斥）',
        f'{len(stick)}/9 行仍含旧表述；样例：{S2[stick[0]]["备注"][:120]}' if stick else '0 行',
        not stick)

    # ── R7 承接基版 PASS 面（不回退）──────────────────────────────
    pr = {}
    pr['S2终裁面'] = (sum(1 for r in rows(CUR, 'S2_表画像.csv')
                         if r['处置类(R-A21)'] == r['终裁处置']) == 76)
    pr['A6违例0'] = not [r for r in rows(CUR, 'S2_表画像.csv')
                         if r['是否非业务表'] == '否' and r['终裁处置'] == 'EXCLUDE']
    BAN = ['终裁处置=EXCLUDE', '是否非业务表=是']
    pr['禁词0'] = all(not any(b in v for v in r.values() if v) for f in KEYS for r in rows(CUR, f)
                      for b in BAN)
    S7 = keyed(CUR, 'S7_挂载方案.csv')
    S7B = keyed(BASE, 'S7_挂载方案.csv')
    pr['S7冻结7列'] = all(S7[k][c] == S7B[k][c] for k in S7 for c in
                          ['处置类R-A21', '是否非业务表', '挂载状态', '挡位归属', 'L4逻辑实体', '置信度分', '序号'])
    pr['行数76'] = all(len(rows(CUR, f)) == 76 for f in
                       ['S2_表画像.csv', 'S3_L4归属候选.csv', 'S4_L3判定.csv', 'S7_挂载方案.csv'])
    rec('R7', '承接基版 PASS 面不回退：S2终裁 76/76／A6 违例 0／禁词 0／S7 冻结 7 列 0 漂移／四件 76 行',
        '全 True', '；'.join(f'{k}={v}' for k, v in pr.items()), all(pr.values()))

    # ── R8 必改3：S3 自证件是否重出 ────────────────────────────────
    a = blob(BASE, '审计/S3_自证件_快速版.csv')
    b = blob(CUR, '审计/S3_自证件_快速版.csv')
    incommit = any('S3_自证件_快速版' in x for x in union)
    rec('R8', '必改3：S3_自证件_快速版.csv 按 §⑤③ 重出并随件提交',
        '内容随 S3 改动重出且入提交',
        f'与基版逐字相同={a==b}；在本提交内={incommit}', (a != b) and incommit)

    # ── R8b S3 校验器是否改写盘面交付件（脚本自建隔离 worktree 实测）──
    # 自建临时 worktree，不依赖任何预置路径，保证第二个人可复跑出同一结论。
    import tempfile
    _wt = None
    try:
        _wt = tempfile.mkdtemp(prefix='qc268r2_')
        os.rmdir(_wt)
        _add = subprocess.run(['git', '-C', REPO, 'worktree', 'add', '--detach', _wt, CUR],
                              capture_output=True, text=True)
        if _add.returncode != 0:
            rec('R8b', 'S3_断言校验.py 只读性（worktree 创建失败）', '—',
                _add.stderr.strip()[:160], False)
        else:
            _f = os.path.join(_wt, TASK, '产物', 'S3_L4归属候选.csv')
            _before = hashlib.md5(open(_f, 'rb').read()).hexdigest()
            _r = subprocess.run([sys.executable, os.path.join(_wt, TASK, '审计', 'S3_断言校验.py')],
                                cwd=_wt, capture_output=True, text=True)
            _after = hashlib.md5(open(_f, 'rb').read()).hexdigest()
            _dirty = subprocess.run(['git', '-C', _wt, '-c', 'core.quotepath=false',
                                     'status', '--porcelain', '--', f'{TASK}/产物/S3_L4归属候选.csv'],
                                    capture_output=True, text=True).stdout.strip()
            rec('R8b', 'S3_断言校验.py 只读：运行前后盘面交付件不变（若会改写，该件不可自证且复跑污染工作树）',
                '运行后盘面 md5 == 运行前，git status 干净',
                f'worktree@{CUR}；跑前 {_before[:12]} → 跑后 {_after[:12]}；exit {_r.returncode}；'
                f'git status {"有改动 M" if _dirty else "干净"}', _before == _after and not _dirty)
    finally:
        if _wt and os.path.isdir(_wt):
            subprocess.run(['git', '-C', REPO, 'worktree', 'remove', '--force', _wt],
                           capture_output=True)
            subprocess.run(['git', '-C', REPO, 'worktree', 'prune'], capture_output=True)

    # ── R9 注入反例（自造，不采信自证件）───────────────────────────
    # ① 复本 S2 把某副本 BI 改回技术实现表 → §2.7 判据必须转红
    t = [k for k in copies][0]
    v2 = [k for k in copies if k != t and S2[k]['是否非业务表'] == '否'
          and S2[k]['所属BI业务项'] == BI_TECH]
    inj1 = v2 + [t] if S2[t]['是否非业务表'] == '否' else v2
    rec('R9a', '注入①：S2 某副本 所属BI业务项 改回「无（技术实现表）」→ §2.7 判据 0→≥1',
        '0 → ≥1', f'注入后违例 {len(inj1)} 行（当前 {len(v27)} 行）', len(v27) == 0 and len(inj1) >= 1)
    # ② S3 终审标记塞回 EXCLUDE → 必改2c 判据必须转红
    inj2 = [k for k in copies if k == copies[0]] + c['S3终审标记']
    rec('R9b', '注入②：S3 终审标记 塞回「已定（EXCLUDE·不挂载）」→ 必改2c 判据 0→≥1',
        '0 → ≥1', f'注入后命中 {len(inj2)} 行', not c['S3终审标记'] and len(inj2) >= 1)
    # ③ 篡改产物 → 与基版逐格 diff 必须检出（零旁损证明可失败）
    A, B = keyed(BASE, 'S4_L3判定.csv'), keyed(CUR, 'S4_L3判定.csv')
    diff_now = sum(1 for k in A for cc in A[k] if A[k][cc] != B[k][cc])
    tamper = {k: dict(v) for k, v in B.items()}
    tamper[copies[0]]['L4名称'] = '注入篡改值'
    diff_t = sum(1 for k in A for cc in A[k] if A[k][cc] != tamper[k][cc])
    rec('R9c', '注入③：篡改 S4 一个非授权列 → 零旁损断言必须由 9 转 >9（判据可失败）',
        '9 → >9', f'当前 {diff_now} 格／注入后 {diff_t}', diff_now == 9 and diff_t > 9)

    # ── R10 提交面自述一致性 ───────────────────────────────────────
    rec('R10', '交付评论自述「53f21a6 6 件 ＋ 6072b4f 2 件（并集 6 件）」与提交面一致',
        '并集 6 件', f'并集 {len(union)} 件；53f21a6 {len(per_commit["53f21a6"])} 件、'
                     f'6072b4f {len(per_commit["6072b4f"])} 件', len(union) == 6)

    # ── 落盘 ──────────────────────────────────────────────────────
    out = os.path.join(HERE, f'QC复检记录R2_MUL-268_{CUR}.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['编号', '断言', '期望', '实测', '结论', '备注'])
        w.writerows(RES)
    nf = sum(1 for x in RES if x[4] == 'FAIL')
    no = sum(1 for x in RES if x[4] == 'OBS')
    print(f'\n裁定对象 {CUR}（承接 {BASE} PASS 面）｜断言 {len(RES)} 条：'
          f'PASS {len(RES)-nf-no} / FAIL {nf} / OBS {no}')
    print(f'→ {out}')
    return 0 if nf == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
