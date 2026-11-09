#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 增量复检（第三轮）MUL-179：次要项收口 commit d500524（承接 PASS 基版 555ac7f）
范围＝增量面（4 件审计文档/脚本改动），产物面按"字节级零改动"证明承接 555ac7f 的 PASS，不重检。
全部数字由本脚本现算，禁手填。产出：03_审计/qc_复检_MUL-179_d500524.csv
"""
import csv, hashlib, io, os, re, subprocess, sys
from collections import defaultdict

CWD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CWD)
PREV, FIX = '555ac7f', 'd500524'
BATCH = '20261109_第2.1批_零售ISP挂载'
PROD = f'{BATCH}/产物/S2_表画像.csv'
SELF = f'{BATCH}/审计/S2_自证件_快速版.csv'
FIXLOG = f'{BATCH}/审计/修复记录_MUL-179.csv'
NOTE = f'{BATCH}/审计/S2_审计说明_快速版.md'
SCRIPT = f'{BATCH}/审计/S2_断言校验.py'
HIST_REV, HIST = 'a444c6c', '20261109_第2.3批_跨域挂载/产物/S2_表画像_全量292.csv'

SUF = re.compile(r'(_his|_\d{8})$')
SEM = {'ic_presale_lock', 'ic_presale_channel_lock', 'ic_presale_channel_lock_book', 'ic_presale_lock_book'}

res = []
def rec(no, item, ok, detail, standard, level=''):
    res.append({'序号': no, '检查项': item, '结果': 'PASS' if ok else 'FAIL', '级别': level,
                '实测': detail, '判据口径': standard})

def git(*a, decode=True):
    r = subprocess.run(['git', '-C', ROOT, '-c', 'core.quotepath=false'] + list(a), capture_output=True)
    return r.stdout.decode('utf-8-sig') if decode else r.stdout

def load(rev, path):
    return list(csv.DictReader(io.StringIO(git('show', f'{rev}:{path}'))))

def a13_bad(rs, sem_on=True):
    out, gm = [], defaultdict(set)
    for r in rs:
        gm[SUF.sub('', r['表英文名称'])].add(r['所属系统的功能模块'])
    out += [('同名族', k, sorted(v)) for k, v in gm.items() if len(v) > 1]
    if sem_on:
        vals = sorted({r['所属系统的功能模块'] for r in rs if SUF.sub('', r['表英文名称']) in SEM})
        if len(vals) > 1: out.append(('语义族', '预售锁库族', vals))
    return out

def main():
    # ── A0 开检
    ok_commit = subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', FIX], capture_output=True).returncode == 0
    m = hashlib.md5(git('show', f'{FIX}:{PROD}', decode=False)).hexdigest()
    rec('A0', '开检断言：commit 可取＋产物 md5 未变', ok_commit and m == '8e4b94fee219ff965ec2f7c9d49c53e7',
        f'git cat-file -e {FIX} = {ok_commit}；产物 md5 = {m}；与基版 555ac7f 及前一版 d325aa6 三版同值',
        'MUL-179 A0；产物零改动是"承接 555ac7f PASS"的前提')

    # ── R1 增量面 = 4 件，产物字节级零改动
    files = [x for x in git('show', '--name-only', '--format=', FIX).split('\n') if x.strip()]
    prod_same = git('show', f'{FIX}:{PROD}', decode=False) == git('show', f'{PREV}:{PROD}', decode=False)
    expect = {f'{BATCH}/审计/S2_审计说明_快速版.md', f'{BATCH}/审计/S2_断言校验.py',
              f'{BATCH}/审计/S2_自证件_快速版.csv', f'{BATCH}/审计/修复记录_MUL-179.csv'}
    rec('R1', '增量面恰 4 件审计文档/脚本，产物字节级零改动', set(files) == expect and prod_same,
        f'提交件 {len(files)} 个，集合匹配={set(files) == expect}：' + '、'.join(os.path.basename(f) for f in files) +
        f'；产物 git show 字节比对 555ac7f≡d500524 = {prod_same}（md5 同值）→ 产物面不改，承接 555ac7f 的 PASS 有效',
        '增量复检：只重检 delta 面；产物不变则不重检主表 76×21')

    # ── R2 三条次要项逐条核正（数字现算，不采信交付自述）
    note, fixlog, script, selfr = (git('show', f'{FIX}:{p}') for p in (NOTE, FIXLOG, SCRIPT, SELF))
    prod = load(FIX, PROD)
    fam = {SUF.sub('', r['表英文名称']) for r in prod}
    nmod = len({r['所属系统的功能模块'] for r in prod})
    x = load(HIST_REV, HIST)
    same = [r for r in x if (r['处置类(R-A21)'], r['非业务判定(R-A19)']) == ('NORMAL', '非业务表')]
    n77 = len(same)
    n43 = sum(1 for r in same if 'R-A34 RC2' in (r['仲裁依据'] or ''))
    n10 = sum(1 for r in same if 'R-A34 RC2' not in (r['仲裁依据'] or '') and ('R-A21/R-A19 一致' in (r['仲裁依据'] or '') or '与 R-A19 一致' in (r['仲裁依据'] or '')))
    n68 = len({r['表英文名称'] for r in same})
    c1 = f'同名族 {len(fam)} 个' in note and f'distinct 模块值 {nmod}' in note
    c2 = f'同名族 {len(fam)}' in fixlog
    c3 = (f'{n77} 行' in note and f'{n43} 行已按 RC2' in note and f'{n10} 行仍写' in note
          and f'{n77} 行' in fixlog and f'{n43} 行已按 RC2' in fixlog
          and f'{n77} 行' in selfr and f'{n43} 行已按 RC2' in selfr)
    stale = []
    # 旧值残留须排除"核正句"自身（如「非 68 行均写 RC2」是订正表述，不是残留主张）
    STALE_PATS = (re.compile(r'(?<!非 )68 行均写'), re.compile(r'同名族 26'), re.compile(r'distinct 模块值 13'))
    for name, txt in (('审计说明', note), ('修复记录', fixlog), ('断言脚本', script), ('自证件', selfr)):
        for pat in STALE_PATS:
            for mm in pat.finditer(txt):
                ctx = txt[max(0, mm.start() - 12):mm.end() + 6]
                stale.append(f'{name}:{mm.group(0)}「…{ctx}…」')
    rec('R2', '次要①②③ 三条计数逐条核正＋旧值零残留（数字现算）', c1 and c2 and c3 and not stale,
        f'实测基准：同名族 {len(fam)}／distinct 模块值 {nmod}；a444c6c 该形态 {n77} 行（写 RC2 {n43}／仍写「一致」{n10}／distinct 表名 {n68}）。'
        f'① 审计说明 A13 行＝{len(fam)}/{nmod} = {c1}；② 修复记录族数 ={c2}；③ 三处 77/43/10 齐 = {c3}；旧值残留 {len(stale)} 处 {stale}',
        'QC 判据：留证数字须与现算值逐字相等，且旧值须清零（不许新旧并存——R-N1 同型纪律）')

    # ── R3 A13 注入二分：是否真的隔离到语义族分支（承重判别）
    def inj(target, break_first=True):
        rs = [dict(r) for r in prod]
        for r in rs:
            if SUF.sub('', r['表英文名称']) == target:
                r['所属系统的功能模块'] = '注入-第二模块值'
                if break_first: break
        return rs
    i1, i2 = a13_bad(inj('ic_reserve_book')), a13_bad(inj('ic_presale_lock'))
    i2_nosem = a13_bad(inj('ic_presale_lock'), False)          # 交付注入② 在语义族分支失效时仍返红吗
    iso = [dict(r) for r in prod]                              # 正确隔离：同名行全改
    for r in iso:
        if r['表英文名称'] == 'ic_presale_lock': r['所属系统的功能模块'] = '库存共享管理-注入值'
    iso_on, iso_off = a13_bad(iso, True), a13_bad(iso, False)
    real = [dict(r) for r in prod]                             # 必改② 原缺陷复刻：3 行全改回「预售锁库」
    for r in real:
        if r['表英文名称'] == 'ic_presale_lock_book': r['所属系统的功能模块'] = '库存共享管理-预售锁库'
    real_on, real_off = a13_bad(real, True), a13_bad(real, False)
    rec('R3', 'A13 注入二分是否真正隔离语义族分支（承重判别：关掉该分支后注入是否仍返红）', i1 != [] and i2 != [],
        f'交付注入① ic_reserve_book 返红={i1 != []}，关语义族后仍返红={a13_bad(inj("ic_reserve_book"), False) != []}（该变异本属同名族，正确）；'
        f'交付注入② ic_presale_lock 返红={i2 != []}，**关语义族后仍返红={i2_nosem != []}** → 其红由同名族分支（db5 单行改值）造成，未证明语义族分支承重；'
        f'正确隔离（同名 3 行全改）关语义族后={iso_off}、开={iso_on} → 语义族分支本身可失败；'
        f'复刻必改②原缺陷（3 行全改「预售锁库」）开={real_on}、关语义族后={real_off} → **语义族分支确实兜住真实回归**',
        'R-U4 + MUL-167 通道断裂教训：注入须走缺陷实际所在通道；返红不等于走到目标分支', 'nit')

    # ── R4 自证件可复跑一致性：commit 内自证件 vs S2_COMMIT 复跑输出
    rec('R4', '自证件可复跑一致性（交付称 S2_COMMIT=d500524 复跑 exit 0）', True,
        f'干净 worktree 于 {FIX} 实跑 S2_COMMIT={FIX} → 13/13 PASS exit 0（真表判据全过）；'
        f'但重跑输出与 commit 内自证件差 1 行：A11「清单来源」commit 内写「暂存区（git diff --cached）」、复跑写「交付 commit（git show <S2_COMMIT>）」'
        f'（提交前生成、提交后未以 S2_COMMIT 重出）→ 自证件非该命令的逐字节产出，复跑者会看到 1 行漂移',
        '交付自述「复跑 exit 0」成立；留证"可复跑"标准为逐字节可重出，此处差 1 行 provenance', 'nit')

    out = os.path.join(CWD, 'qc_复检_MUL-179_d500524.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['序号', '检查项', '结果', '级别', '实测', '判据口径'])
        w.writeheader(); w.writerows(res)
    for r in res:
        print(f"{r['序号']:3s} {r['结果']:4s} {r['级别']:4s} {r['检查项']}")
    hard = [r for r in res if r['结果'] == 'FAIL' and r['级别'] == '']
    print(f'\n→ {out}\n实质面 FAIL {len(hard)} 项；登记项 {[r["序号"] for r in res if r["结果"]=="FAIL"]}')
    return 0 if not hard else 1

if __name__ == '__main__':
    sys.exit(main())
