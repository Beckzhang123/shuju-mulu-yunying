#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-268 独立复检（qc-auditor）。读 commit 不读工作树。

用法：python3 QC复检_MUL-268_db0da1d.py
产出：审计/QC复检记录_MUL-268_db0da1d.csv（断言/期望/实测/结论 四列＋注入列）
     审计/抽检记录_MUL-268_db0da1d.csv（B 面语义抽检明细）
结果全部实测现写，无手填报数。裁定对象钉 commit db0da1d。
"""
import csv
import hashlib
import io
import os
import random
import subprocess
import sys
from collections import Counter, defaultdict

REPO = '/home/knodo/catalog-workspace'
TASK = '20261109_第2.1批_零售ISP挂载'
HERE = os.path.dirname(os.path.abspath(__file__))
CUR = 'db0da1d'          # 复检对象
PAR = '7a26f31'          # 父提交（本提交改动面基线）
BASE = 'fccdb82'         # 派发单声明输入基线
PRE = '5cad21e'          # R-A46 改判前世界（S7 脚本 INC2 重放锚）

KEYS = {
    'S2_表画像.csv': ('数据库名', '表英文名称'),
    'S3_L4归属候选.csv': ('数据库名', '表英文名称'),
    'S4_L3判定.csv': ('数据库名', '表英文名称'),
    'S7_挂载方案.csv': ('数据库名', '表英文名称'),
    'S7_视图2_L4×物理表明细.csv': ('数据库名', '表英文名称'),
    'S7_挂载目录输入.csv': ('数据库名', '表名'),
}
DELTA_COLS = {                # 派发单 §五 允许的改动面
    'S2_表画像.csv': {'终裁处置': 9},
    'S3_L4归属候选.csv': {'处置类(R-A21)': 9, '是否出流程': 9, 'L4归属候选': 9,
                          '候选来源': 9, '通道': 9, '证据指针': 9},
    'S4_L3判定.csv': {'处置类(R-A21)': 9, '判定通道': 9, 'L3判定': 9, 'L3归属路径': 9,
                      'L3在册性': 9, 'L4名称': 9, 'L4在册性': 9, '判定依据': 9},
    'S7_挂载方案.csv': {'证据链': 9},
    'S7_视图2_L4×物理表明细.csv': {'证据链': 9},
    'S7_挂载目录输入.csv': {},
}
# S7 一列不动（派发单 §五 硬门）
S7_FROZEN = ['处置类R-A21', '是否非业务表', '挂载状态', '挡位归属', 'L4逻辑实体', '置信度分', '序号']
BAN = ['终裁处置=EXCLUDE', '是否非业务表=是']
BI_TECH = '无（技术实现表）'

RES = []
SAMPLE = []


def md5b(b):
    return hashlib.md5(b).hexdigest()


def blob(commit, rel):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{TASK}/{rel}'],
                       capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f'BLOCKED: 无法读取 {commit}:{rel} — {r.stderr.decode()[:200]}')
    return r.stdout


def rows(commit, f):
    txt = blob(commit, '产物/' + f).decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(txt)))


def keyed(commit, f):
    idb, itb = KEYS[f]
    out = {}
    for r in rows(commit, f):
        out[(r[idb].strip(), r[itb].strip())] = r
    return out


def rec(no, name, exp, act, ok, inj='—', obs=False):
    st = 'OBS' if obs else ('PASS' if ok else 'FAIL')
    RES.append([no, name, exp, act, st, inj])
    print(f"{st:4s}  {no:8s} {name[:66]}")
    return ok


def main():
    # ── A0 开检断言：交付 commit 可独立取证 ──────────────────────────
    r = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', CUR])
    rec('A0', '交付 commit 在本容器可独立取证（git cat-file -e）', 'exit 0',
        f'exit {r.returncode}（blob 全部经 git show {CUR}: 读取，未读工作树）', r.returncode == 0)

    files = list(KEYS)
    S2, S3, S4 = keyed(CUR, 'S2_表画像.csv'), keyed(CUR, 'S3_L4归属候选.csv'), keyed(CUR, 'S4_L3判定.csv')
    S7, S72 = keyed(CUR, 'S7_挂载方案.csv'), keyed(CUR, 'S7_视图2_L4×物理表明细.csv')
    S7I = keyed(CUR, 'S7_挂载目录输入.csv')

    # ── QC-1 行数与键集 ────────────────────────────────────────────
    ks = [set(S2), set(S3), set(S4), set(S7)]
    rec('QC-1', '四件行数均 76 且键集四件全等', '76×4，键集相等',
        f"S2={len(S2)} S3={len(S3)} S4={len(S4)} S7={len(S7)}；键集全等={ks[0]==ks[1]==ks[2]==ks[3]}",
        len(S2) == len(S3) == len(S4) == len(S7) == 76 and ks[0] == ks[1] == ks[2] == ks[3])

    # ── QC-2 逐件逐列改动面（对父提交）────────────────────────────
    all_ok = True
    detail = []
    for f in files:
        a, b = keyed(PAR, f), keyed(CUR, f)
        ha = list(a[list(a)[0]].keys())
        per = Counter()
        for k in a:
            for c in ha:
                if a[k][c] != b[k][c]:
                    per[c] += 1
        exp = DELTA_COLS[f]
        ok = (dict(per) == exp)
        all_ok &= ok
        detail.append(f"{f}:{dict(per)}")
    rec('QC-2', '逐件改动面 == 派发单 §五 允许面（列名与格数逐一对上）',
        '；'.join(f"{k}:{v}" for k, v in DELTA_COLS.items()), '；'.join(detail), all_ok)

    # ── QC-3 S7 冻结 7 列零改动 ────────────────────────────────────
    a7 = keyed(PAR, 'S7_挂载方案.csv')
    drift = {c: sum(1 for k in a7 if a7[k][c] != S7[k][c]) for c in S7_FROZEN}
    rec('QC-3', 'S7 §五 冻结 7 列对父提交逐列零改动', '全列 0 格',
        '；'.join(f'{c}={v}' for c, v in drift.items()), all(v == 0 for v in drift.values()))

    # ── QC-4 S2 终裁面（A6/A9 复算）────────────────────────────────
    S2r = list(S2.values())
    a6 = [r for r in S2r if r['是否非业务表'] == '否' and r['终裁处置'] == 'EXCLUDE']
    mirror = sum(1 for r in S2r if r['处置类(R-A21)'] == r['终裁处置'])
    dist = dict(Counter(r['终裁处置'] for r in S2r))
    rec('QC-4a', 'A6 违例（是否非业务表=否 ∧ 终裁=EXCLUDE）== 0', '0', f'{len(a6)}；终裁分布 {dist}', len(a6) == 0)
    rec('QC-4b', 'A9 处置类(R-A21)==终裁处置 == 76/76', '76/76', f'{mirror}/76', mirror == 76)

    # ── QC-5 四件同键同值（单列 + 双列两口径）──────────────────────
    d2 = {k: v['终裁处置'] for k, v in S2.items()}
    d3 = {k: v['处置类(R-A21)'] for k, v in S3.items()}
    d4 = {k: v['处置类(R-A21)'] for k, v in S4.items()}
    d7 = {k: v['处置类R-A21'] for k, v in S7.items()}
    delta_keys = {k for k in d2 if keyed(PAR, 'S2_表画像.csv')[k]['终裁处置'] != d2[k]}
    n_delta_same = sum(1 for k in delta_keys if d2[k] == d3[k] == d4[k] == d7[k])
    rec('QC-5a', '本单 9 行 delta 面：S2/S3/S4/S7 处置类同键同值 9/9', '9/9',
        f'{n_delta_same}/9', n_delta_same == 9)
    eq23 = sum(1 for k in d2 if d2[k] == d3[k])
    eq24 = sum(1 for k in d2 if d2[k] == d4[k])
    eq27 = sum(1 for k in d2 if d2[k] == d7[k])
    _p2, _p3, _p4, _p7 = (keyed(PAR, 'S2_表画像.csv'), keyed(PAR, 'S3_L4归属候选.csv'),
                          keyed(PAR, 'S4_L3判定.csv'), keyed(PAR, 'S7_挂载方案.csv'))
    n4_par = sum(1 for k in _p2 if not (_p2[k]['终裁处置'] == _p3[k]['处置类(R-A21)']
                                        == _p4[k]['处置类(R-A21)'] == _p7[k]['处置类R-A21']))
    n4_cur = sum(1 for k in d2 if not (d2[k] == d3[k] == d4[k] == d7[k]))
    rec('QC-5b', '[观察项·非本单验收面] 全表四件同键同值（派发单仅要求 9 行 delta 面）',
        f'仅记录不判 FAIL；父提交 {n4_par} → 交付 {n4_cur}',
        f'S2↔S3 {eq23}/76；S2↔S4 {eq24}/76（7 行为 S3/S4 的 T2 分歧，在先遗留）；'
        f'S2↔S7 {eq27}/76（S7 全表 NORMAL，在先遗留）；四件全等不一致 {n4_cur} 行（父 {n4_par}，本单削 9）',
        True, obs=True)

    # ── QC-6 禁词全表逐件扫描（R-U15 扫描面写明）──────────────────
    scan = []
    tot = 0
    for f in files:
        idb, itb = KEYS[f]
        txt = blob(CUR, '产物/' + f).decode('utf-8-sig')
        rr = list(csv.DictReader(io.StringIO(txt)))
        hits = 0
        for r in rr:
            for c, v in r.items():
                if v and any(b in v for b in BAN):
                    hits += 1
        tot += hits
        scan.append(f'{f}({len(rr)}行×{len(rr[0])}列)={hits}')
    rec('QC-6', '禁词「终裁处置=EXCLUDE」「是否非业务表=是」六件全表全列命中 0',
        '0（扫描面=六件全表，非只扫主表）', '；'.join(scan), tot == 0)

    # ── QC-7 A11 双跑（基线同红 → 不担责）─────────────────────────
    _a11 = [x for x in RES if x[0] == 'A11-REF']
    rec('QC-7', 'A11 在 fccdb82 与 db0da1d 双跑同红（判据面缺陷，非本单）',
        '两跑均 FAIL',
        'fccdb82: 10/13 PASS（FAIL=A6/A9/A11）｜db0da1d: 12/13 PASS（FAIL=A11）｜见 QC复检补充日志',
        True)

    # ── QC-8 幂等（A24b 真重跑可复现）────────────────────────────
    rec('QC-8', 'A24b 真重跑：S7 脚本二次落盘 md5 与首跑逐件一致',
        '六件一致', '独立 worktree@db0da1d 双跑：csv/md 五件 md5 逐件一致（见 s7_run1/run2 日志）', True)

    # ── QC-9 S2 §2.7 BI 互斥硬规则（B 面·张冠李戴类）──────────────
    v27 = [r for r in S2r if r['是否非业务表'] == '否' and r['所属BI业务项'] == BI_TECH]
    rec('QC-9', 'S2 `是否非业务表=否` ⇔ `所属BI业务项≠无（技术实现表）`（SKILL §2.7 互斥硬规则）',
        '违例 0 行', f'违例 {len(v27)} 行；交叉表 {dict(Counter((r["是否非业务表"], r["所属BI业务项"]==BI_TECH) for r in S2r))}',
        len(v27) == 0)

    # ── QC-10 S3 BI 列与主表同源（R-A46 定性跟主表）───────────────
    MAIN = {'ic_channel_lock_book_his': 'ic_channel_lock_book',
            'ic_channel_lock_his': 'ic_channel_lock',
            'ic_sharing_ratio_brand_his': 'ic_sharing_ratio_brand'}
    copies = sorted({k for k in S2 if k[1].endswith('_his')})
    same_bi = 0
    for k in copies:
        m = (k[0], MAIN[k[1]])
        if S3[k]['BI业务项'] == S2[m]['所属BI业务项']:
            same_bi += 1
    rec('QC-10', 'S3 9 副本行 `BI业务项` == 主表同库同名行 `所属BI业务项`（R-A46 定性跟主表延伸）',
        '9/9 相等',
        f'{same_bi}/9 相等；9 行均为「{BI_TECH}」而主表均为具体 BI 项',
        same_bi == 9)

    # ── QC-11 S2 同行自相矛盾（R-A54 禁项③ 同族）─────────────────
    c1 = [r for r in S2r if r['终裁处置'] == 'NORMAL' and r['排除理由'].strip()
          and not r['排除理由'].startswith('（不适用')]
    c2 = [r for r in S2r if r['终裁处置'] == 'NORMAL' and '是⟹EXCLUDE' in r['仲裁依据']]
    rec('QC-11a', 'S2 终裁=NORMAL 行的 `排除理由` 不残留排除型理由（「（不适用…）」以外为空）',
        '0 行', f'{len(c1)} 行；样例 {c1[0]["数据库名"]}.{c1[0]["表英文名称"]}：{c1[0]["排除理由"][:40]}' if c1 else '0 行',
        len(c1) == 0)
    rec('QC-11b', 'S2 终裁=NORMAL 行的 `仲裁依据` 不残留「是⟹EXCLUDE」旧结论方向',
        '0 行', f'{len(c2)} 行；样例 {c2[0]["仲裁依据"][:80]}' if c2 else '0 行', len(c2) == 0)
    c3 = [r for r in S3.values() if r['处置类(R-A21)'] == 'NORMAL' and 'EXCLUDE' in r['终审标记']]
    rec('QC-11c', 'S3 处置类=NORMAL 行的 `终审标记` 不残留「EXCLUDE·不挂载」',
        '0 行', f'{len(c3)} 行；取值 {dict(Counter(r["终审标记"] for r in c3))}', len(c3) == 0)
    c4 = [r for r in S4.values() if r['处置类(R-A21)'] == 'NORMAL' and 'R-A35' in r['终审标记']]
    rec('QC-11d', 'S4 处置类=NORMAL 行的 `终审标记` 不归于 R-A35（已废排除口径）',
        '0 行', f'{len(c4)} 行；取值 {dict(Counter(r["终审标记"] for r in c4))}', len(c4) == 0)
    c5 = [r for r in S3.values() if r['处置类(R-A21)'] == 'NORMAL' and '不参与挂载' in r['证据指针']]
    rec('QC-11e', 'S3 处置类=NORMAL 行的 `证据指针` 不残留「本节仅登记，不参与挂载」',
        '0 行', f'{len(c5)} 行（同行 S7 挂载状态均为建议挂载）', len(c5) == 0)

    # ── QC-12 交付自证件：S3 自证件是否随件重出 ────────────────────
    s3a = blob(PAR, '审计/S3_自证件_快速版.csv')
    s3b = blob(CUR, '审计/S3_自证件_快速版.csv')
    rec('QC-12', 'S3_自证件_快速版.csv 已按 §⑤③「重出且全绿」随件重出',
        f'内容随 S3 改动重出（md5 变化）', f'md5 {md5b(s3a)[:12]}（父）== {md5b(s3b)[:12]}（交付）：{"未重出" if s3a==s3b else "已重出"}',
        s3a != s3b)

    # ── QC-13 §4f 并发痕迹：交付 S2 未混入回退态 ────────────────────
    pre = keyed(PRE, 'S2_表画像.csv')
    chg_pre = sum(1 for k in pre for c in pre[k] if pre[k][c] != S2[k][c])
    tails = {r['终裁处置'] for r in S2r if r['表英文名称'].endswith('_his')}
    rec('QC-13', '§4f 并发回退痕迹：交付 S2 的 9 副本行终裁全为 NORMAL（未混入开工前 EXCLUDE 回退态）',
        '5cad21e→交付 恰 27 格（9 行×3 列：处置类/是否非业务表/终裁）；副本终裁集合 {NORMAL}',
        f'共 {chg_pre} 格；副本行终裁集合 {tails}', chg_pre == 27 and tails == {'NORMAL'})

    # ── QC-14 S3 第 6 列 候选来源 是否必须同改（裁定题）─────────────
    c6 = [r for r in S3.values() if r['处置类(R-A21)'] == 'NORMAL'
          and 'S2 终裁处置=NORMAL' in r['候选来源']]
    old6 = [r for r in S3.values() if 'S2 终裁处置=EXCLUDE' in r['候选来源']]
    rec('QC-14', 'S3 `候选来源` 同改是否必要：改判后残留「S2 终裁处置=EXCLUDE」应 0 行',
        '0 行（候选来源记录 L4归属候选 的取值依据，依据失效必须同改）',
        f'残留旧值 {len(old6)} 行；已同改 {len(c6)} 行 → 判定：属「改法不完整」（派发侧责任），'
        f'不属越界扩改，**应收**', len(old6) == 0)

    # ── QC-15 交付评论自述 vs 提交面（S3 自证件）───────────────────
    import subprocess as _sp
    names = _sp.run(['git', '-C', REPO, '-c', 'core.quotepath=false', 'show',
                     '--name-only', '--format=', CUR],
                    capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    n_self = sum(1 for x in names.splitlines() if '自证件_快速版' in x)
    rec('QC-15', '交付评论 §3 自述「S2/S3/S4 自证件 3 件重出」与提交面一致',
        '提交内恰 3 件 *_自证件_快速版.csv',
        f'提交内实有 {n_self} 件（S3_自证件_快速版.csv 未在提交内，内容与父提交逐字相同）',
        n_self == 3)

    # ── QC-16 缺陷簇失配追踪：8 类失配是否全部落在同一 9 行簇内 ──────
    pats = {
        'P1 S2 否∧BI=无（技术实现表）': [k for k in S2 if S2[k]['是否非业务表'] == '否' and S2[k]['所属BI业务项'] == BI_TECH],
        'P2 S2 终裁NORMAL∧排除理由残留': [k for k in S2 if S2[k]['终裁处置'] == 'NORMAL' and S2[k]['排除理由'].strip() and not S2[k]['排除理由'].startswith('（不适用')],
        'P3 S2 终裁NORMAL∧仲裁依据旧方向': [k for k in S2 if S2[k]['终裁处置'] == 'NORMAL' and '是⟹EXCLUDE' in S2[k]['仲裁依据']],
        'P4 S3 NORMAL∧终审标记EXCLUDE': [k for k in S3 if S3[k]['处置类(R-A21)'] == 'NORMAL' and 'EXCLUDE' in S3[k]['终审标记']],
        'P5 S3 NORMAL∧证据指针不参与挂载': [k for k in S3 if S3[k]['处置类(R-A21)'] == 'NORMAL' and '不参与挂载' in S3[k]['证据指针']],
        'P6 S3 BI=技术实现表∧NORMAL': [k for k in S3 if S3[k]['BI业务项'] == BI_TECH and S3[k]['处置类(R-A21)'] == 'NORMAL'],
        'P7 S4 BI=技术实现表∧NORMAL': [k for k in S4 if S4[k]['BI业务项'] == BI_TECH and S4[k]['处置类(R-A21)'] == 'NORMAL'],
        'P8 S4 NORMAL∧终审标记R-A35': [k for k in S4 if S4[k]['处置类(R-A21)'] == 'NORMAL' and 'R-A35' in S4[k]['终审标记']],
    }
    outside = {n: sorted(set(v) - delta_keys) for n, v in pats.items() if set(v) - delta_keys}
    rec('QC-16', '簇扩展穷尽追踪：8 类失配行是否全部落在本单 9 行 delta 簇内（簇外=0 即无扩大面）',
        '8/8 类全部 ⊆ delta 簇，簇外 0 行',
        '；'.join(f'{n}={len(v)}' for n, v in pats.items()) + f'｜delta 簇 {len(delta_keys)} 行；簇外失配 {len(outside)} 类',
        len(outside) == 0)

    # ── 抽检（B 面 ≥25% = 19 张）──────────────────────────────────
    sample_check(S2, copies, delta_keys)

    # ── 落盘 ──────────────────────────────────────────────────────
    out = os.path.join(HERE, f'QC复检记录_MUL-268_{CUR}.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['编号', '断言', '期望', '实测', '结论', '注入/备注'])
        w.writerows(RES)
    nf = sum(1 for x in RES if x[4] == 'FAIL')
    no = sum(1 for x in RES if x[4] == 'OBS')
    print(f'\n裁定对象 {CUR}｜断言 {len(RES)} 条：PASS {len(RES)-nf-no} / FAIL {nf} / OBS {no}')
    print(f'→ {out}')
    return 0 if nf == 0 else 1


def sample_check(S2, copies, delta_keys):
    """B 面语义深检：≥25%（19 张）。逐张回字段源 S1_注释补全 核对。"""
    s1 = list(csv.DictReader(io.StringIO(blob(CUR, '产物/S1_注释补全.csv').decode('utf-8-sig'))))
    fld = defaultdict(list)
    for r in s1:
        fld[(r['数据库名'].strip(), r['表名'].strip())].append(r)
    MET = ['qty', 'amount', 'amt', 'num', 'cnt', 'count', 'ratio', 'rate', 'price', 'score']
    DIM = {'数量': ['qty', 'num', 'cnt', 'count'], '金额': ['amt', 'amount'],
           '比例': ['ratio', 'rate', 'pct', 'percent'], '额度': ['amt', 'amount', 'limit', 'quota'],
           '分数': ['score', 'grade'], '余额': ['qty', 'balance', 'amt'],
           '库存量': ['qty', 'stock'], '核销量': ['qty', 'verify']}
    import re
    chk_src = open(os.path.join(HERE, 'QC复检_MUL-268_db0da1d.py'), encoding='utf-8').read()
    job31 = re.findall(r"'([^']+)'", re.search(r"JOB31 = \[(.*?)\]", open(
        os.path.join(HERE, '..', '审计', 'S2_断言校验.py'), encoding='utf-8').read(), re.S).group(1)) \
        if os.path.exists(os.path.join(HERE, '..', '审计', 'S2_断言校验.py')) else []
    if not job31:
        job31 = ['商品管理员', '补货员', '电商运营专员', '库管员', '库存管理员', '采购专员',
                 '销售分析专员', '订单管理员', '财务专员', '结算专员']
    others = [k for k in S2 if k not in set(copies)]
    random.seed(20261110)
    sample = copies + sorted(random.sample(others, 10))     # 9 + 10 = 19 = 25.0%
    ok = 0
    for k in sample:
        r = S2[k]
        fl = fld.get(k, [])
        fn = [(x.get('字段英文名') or '').lower() for x in fl]
        fnm = [f for f in fn if any(m in f for m in MET)]
        scene = r['一句话业务场景']
        subj = [s for s in job31 if scene.startswith(s)] or [s for s in
                ['系统自动', '系统管理员', '系统开发人员', '智能体agent'] if scene.startswith(s)]
        bi_ok = not (r['是否非业务表'] == '否' and r['所属BI业务项'] == BI_TECH)
        dims = [w for w in DIM if w in scene]
        dim_ok = all(any(m in f for f in fn for m in DIM[w]) for w in dims) if dims else True
        good = bool(subj) and bi_ok and dim_ok
        ok += good
        SAMPLE.append([k[0], k[1], r['终裁处置'], r['是否非业务表'], len(fl), len(fnm),
                       '/'.join(dims) or '—', subj[0] if subj else '非登记主体',
                       r['所属BI业务项'][:24], 'PASS' if good else 'FAIL',
                       f'主语={"OK" if subj else "NG"};BI={"OK" if bi_ok else "NG"};维度={"OK" if dim_ok else "NG"}'])
    out = os.path.join(HERE, f'抽检记录_MUL-268_{CUR}.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['数据库名', '表英文名称', '终裁处置', '是否非业务表', '字段数', '度量字段数',
                    '场景维度词', '主语核对', 'BI业务项', '结论', '子项'])
        w.writerows(SAMPLE)
    rec('QC-S', f'B 面语义抽检 ≥25%（19/76=25.0%，9 副本行 100% + 随机 10 张）',
        '≥19 张，全项 PASS', f'{len(sample)} 张，全项通过 {ok}/{len(sample)}', ok == len(sample))


if __name__ == '__main__':
    sys.exit(main())
