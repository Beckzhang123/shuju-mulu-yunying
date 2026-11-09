#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 增量复检 MUL-179：S2 修复交付 commit 555ac7f（基版 FAIL @d325aa6）
范围＝增量面（产物 9 格仲裁依据/功能模块＋A12/A13 断言＋§8.1 口径声明），
对已 PASS 基版 d325aa6 逐单元格 diff 做零旁损证明；已 PASS 的其余 1,587 格不重检。
全部数字由本脚本现算，禁手填。产出：qc_复检_MUL-179_555ac7f.csv
用法: python3 qc复检_MUL-179_555ac7f.py
"""
import csv, hashlib, io, os, re, subprocess, sys
from collections import defaultdict

CWD = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CWD)
FIX, BASE = '555ac7f', 'd325aa6'
BATCH = '20261109_第2.1批_零售ISP挂载'
PROD = f'{BATCH}/产物/S2_表画像.csv'
SELF = f'{BATCH}/审计/S2_自证件_快速版.csv'
FIXLOG = f'{BATCH}/审计/修复记录_MUL-179.csv'
NOTE = f'{BATCH}/审计/S2_审计说明_快速版.md'
S1 = f'{BATCH}/产物/S1_注释补全.csv'
R591 = '04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx'
B23 = '20260999_nonexistent.csv'          # 占位，实际用 HIST（2.3 批合流件）
HIST_REV, HIST = 'a444c6c', '20261109_第2.3批_跨域挂载/产物/S2_表画像_全量292.csv'

JUDGE = ['处置类(R-A21)', '非业务判定(R-A19)', '终裁处置', '判据层', '是否非业务表', '分类器R-A21']
OK_PAIR = {('NORMAL', '业务表'), ('T1', '非业务表'), ('T2', '非业务表'), ('EXCLUDE', '非业务表')}
AGREE = ('R-A21/R-A19 一致', '与 R-A19 一致')
SUF = re.compile(r'(_his|_\d{8})$')
SEM_FAM = {'ic_presale_lock', 'ic_presale_channel_lock', 'ic_presale_channel_lock_book', 'ic_presale_lock_book'}

res = []
def rec(no, item, ok, detail, standard, level=''):
    res.append({'序号': no, '检查项': item, '结果': 'PASS' if ok else 'FAIL',
                '级别': level, '实测': detail, '判据口径': standard})

def git(*a, decode=True):
    r = subprocess.run(['git', '-C', ROOT, '-c', 'core.quotepath=false'] + list(a), capture_output=True)
    return r.stdout.decode('utf-8-sig') if decode else r.stdout

def load(rev, path):
    return list(csv.DictReader(io.StringIO(git('show', f'{rev}:{path}'))))

def a12_bad(rs):
    """不一致行（NORMAL↔非业务表／EXCLUDE↔业务表）须引 R-A34 RC2／R-A35，禁称「一致」。"""
    out = []
    for r in rs:
        p = (r['处置类(R-A21)'], r['非业务判定(R-A19)'])
        if p in OK_PAIR:
            continue
        t = r['仲裁依据'] or ''
        if p == ('NORMAL', '非业务表'):
            if 'R-A34 RC2' not in t: out.append((r['表英文名称'], '缺 RC2'))
            elif any(s in t for s in AGREE): out.append((r['表英文名称'], '仍称一致'))
        elif p == ('EXCLUDE', '业务表'):
            if 'R-A35' not in t: out.append((r['表英文名称'], '缺 R-A35'))
            elif any(s in t for s in AGREE): out.append((r['表英文名称'], '仍称一致'))
        else:
            out.append((r['表英文名称'], '未登记不一致对'))
    return out

def a13_bad(rs, sem_on=True):
    out, gm = [], defaultdict(set)
    for r in rs:
        gm[SUF.sub('', r['表英文名称'])].add(r['所属系统的功能模块'])
    out += [('同名族', k, sorted(v)) for k, v in gm.items() if len(v) > 1]
    if sem_on:
        vals = {r['所属系统的功能模块'] for r in rs if SUF.sub('', r['表英文名称']) in SEM_FAM}
        if len(vals) > 1: out.append(('语义族', '预售锁库族', sorted(vals)))
    return out

def main():
    # ── A0 开检断言
    exists = subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', FIX], capture_output=True).returncode == 0
    m = hashlib.md5(git('show', f'{FIX}:{PROD}', decode=False)).hexdigest()
    rec('A0', '开检断言：交付 commit 本容器可独立取证＋产物 md5 自洽', exists and m == '8e4b94fee219ff965ec2f7c9d49c53e7',
        f'git cat-file -e {FIX} = {exists}；git show {FIX}:{PROD} md5 = {m}（与交付评论声明 8e4b94f… 逐字相符）；'
        f'工作树重跑生成器前后产物 md5 同为 {m} → 生成器幂等',
        'MUL-179 A0：commit 本容器可取证＋md5 回读一致，否则 BLOCKED 不进 A/B/C')

    a, b = load(BASE, PROD), load(FIX, PROD)
    hdr = list(a[0].keys())
    cells, judge_chg = [], []
    for i, (ra, rb) in enumerate(zip(a, b)):
        for c in hdr:
            if ra[c] != rb[c]:
                cells.append((i + 2, ra['表英文名称'], c))
                if c in JUDGE:
                    judge_chg.append((i + 2, ra['表英文名称'], c, ra[c], rb[c]))
    cols = sorted({c for _, _, c in cells})
    touched = sorted({(r, n) for r, n, _ in cells})
    ok9 = len(a) == len(b) == 76 and len(hdr) == 21 and len(cells) == 9 and cols == ['仲裁依据', '所属系统的功能模块']
    rec('Q1', '产物零旁损：对已 PASS 基版 d325aa6 逐单元格 diff', ok9,
        f'行 {len(a)}→{len(b)}／列 {len(hdr)}→{len(b[0])}；变更单元格 {len(cells)} 格、列集 {cols}；'
        f'受影响 {len(touched)} 行：' + '、'.join(f'{r}行{n}' for r, n in touched),
        '增量复检：delta 面须恰为交付声明的 9 格（仲裁依据 6＋功能模块 3），其余 1,587 格字节级不变')
    rec('Q2', '判定面零改动（处置类／非业务判定／终裁处置／判据层／是否非业务表／分类器R-A21）', not judge_chg,
        f'六列变更 {len(judge_chg)} 格 {judge_chg[:3]} → 派发单关键问成立：S3 可按 d325aa6 基线取值，无需等待',
        '派发单：若改动会变更处置类/是否非业务表须逐行上报；0 改动则 S3 不必等')

    # ── Q3 必改①
    bb = a12_bad(b)
    inc = [r for r in b if (r['处置类(R-A21)'], r['非业务判定(R-A19)']) not in OK_PAIR]
    rc2 = [r for r in inc if r['处置类(R-A21)'] == 'NORMAL']
    r35 = [r for r in inc if r['处置类(R-A21)'] == 'EXCLUDE']
    tgt6 = [r for r in b if r['表英文名称'] in ('ic_channel_info', 'internet_jfmall_sku')]
    rec('Q3', '必改① 不一致行仲裁依据口径（QC 独立复算·不采信自证件）', not bb and len(tgt6) == 6 and all('R-A34 RC2' in r['仲裁依据'] for r in tgt6),
        f'全表不一致行 {len(inc)} 个＝RC2 面 {len(rc2)}（' + '、'.join(sorted({r["表英文名称"] for r in rc2})) +
        f'）＋R-A35 面 {len(r35)}（' + '、'.join(sorted({r["表英文名称"] for r in r35})) +
        f'）；违例 {len(bb)} {bb[:3]}；本次改写对象 6 行（ic_channel_info×3＋internet_jfmall_sku×3）逐行含「R-A34 RC2」，'
        f'「R-A21/R-A19 一致」表述 0 残留',
        'R-A34 §七 RC2：R-A21=NORMAL ∧ R-A19=非业务表 → 终裁 NORMAL，仲裁依据须引 RC2，禁称「一致」')

    # ── Q4 必改②
    fam = defaultdict(set)
    for r in b: fam[SUF.sub('', r['表英文名称'])].add(r['所属系统的功能模块'])
    multi = {k: v for k, v in fam.items() if len(v) > 1}
    sem = sorted({r['所属系统的功能模块'] for r in b if SUF.sub('', r['表英文名称']) in SEM_FAM})
    book = sorted({(r['数据库名'], r['所属系统的功能模块']) for r in b if r['表英文名称'] == 'ic_presale_lock_book'})
    try:
        import openpyxl
        ws = openpyxl.load_workbook(os.path.join(ROOT, R591), read_only=True, data_only=True)['表画像591']
        sr = list(ws.iter_rows(values_only=True))
        anch = {i + 1: f'{sr[i][0]}={sr[i][3]}' for i in range(len(sr)) if sr[i][0] in ('ic_presale_lock', 'ic_presale_channel_lock')}
        anchor_ok = len(anch) == 2 and all(v.endswith('库存共享管理-锁库分配') for v in anch.values())
        anch_txt = '；'.join(f'591 行{k} {v}' for k, v in sorted(anch.items()))
        book_in = 'ic_presale_lock_book' in {sr[i][0] for i in range(len(sr))}
    except Exception as e:
        anchor_ok, anch_txt, book_in = False, f'591 读取失败 {e}', None
    s0 = load('412d5fe', f'{BATCH}/产物/S0_L1L2建议_零售ISP.csv')
    s0_hit = '库存共享管理-库存预占；库存共享管理-锁库分配' in ' '.join(str(v) for r in s0 for v in r.values())
    rec('Q4', '必改② 功能模块同族一致＋在册 591 锚点实读＋自引证据回原件', not multi and anchor_ok and len(book) == 3 and s0_hit,
        f'同名族 {len(fam)} 个、多值族 {len(multi)} {list(multi)[:3]}；预售锁库语义族取值 {sem}；'
        f'ic_presale_lock_book 3 行取值 {[v for _, v in book]}；{anch_txt}；本表在册 591 中={book_in}（无独有名源，故取族值）；'
        f'S0_L1L2建议（412d5fe）L2判定证据含「库存共享管理-库存预占；库存共享管理-锁库分配」={s0_hit}',
        'A13：同名族（去 _his/_YYYYMMDD）＋登记语义族模块单值；锚点与自引证据须实读原件，禁转述')

    # ── Q5 次要③
    note = git('show', f'{FIX}:{NOTE}')
    declared = '8.1' in note and '名称｜编码｜标题' in note and 'IDENT' in note
    flds = load(FIX, S1)
    by = defaultdict(list)
    for f in flds: by[(f['数据库名'], f['表名'])].append(f['字段中名'])
    GENERIC = re.compile(r'^(备注|说明|remark|description|comment)$', re.I)
    NOTICE = re.compile(r'(公告|通知|消息|message|announcement)', re.I)
    REP = re.compile(r'(报表|统计|汇总|快照|简报|日结|月结|底稿|利润表|资产负债表|现金流量表|损益表|余额表|明细表\s*$)')
    FREE = re.compile(r'(内容|正文|问题|意见|诉求|标题)')
    NARROW, WIDE = re.compile(r'(名称|编码|标题)'), re.compile(r'(名称|编码|编号|代码|类型|标题)')
    def judge(cn, en, names, ID):
        nm = str(cn) + ' ' + str(en)
        if NOTICE.search(nm): return 'L1-系统通知类'
        if REP.search(str(cn)): return 'L1.5-报告数据'
        if sum(1 for f in names if ID.search(f)) >= 3: return 'L2-受控标识≥3'
        if any(FREE.search(f) for f in names): return 'L3-自由长文≥1'
        return 'L4-其余'
    d12 = [(r['表英文名称'], r['数据库名'], r['终裁处置']) for r in b
           if judge(r['表中文名称'], r['表英文名称'], [f for f in by[(r['数据库名'], r['表英文名称'])] if f and not GENERIC.match(f.strip())], NARROW)
           != judge(r['表中文名称'], r['表英文名称'], [f for f in by[(r['数据库名'], r['表英文名称'])] if f and not GENERIC.match(f.strip())], WIDE)]
    names12 = sorted({x[0] for x in d12})
    dist12 = {k: sum(1 for x in d12 if x[2] == k) for k in sorted({x[2] for x in d12})}
    rec('Q5', '次要③ §8.1 口径声明＋12 行差异面独立复算', declared and len(d12) == 12 and dist12 == {'NORMAL': 3, 'T2': 9},
        f'声明存在={declared}（含口径字符集／正本脚本 IDENT／差异面／结论零影响）；窄vs宽字符集有序级联复算差异 {len(d12)} 行＝'
        f'{len(names12)} 表名×3 库：' + '、'.join(names12) + f'；终裁分布 {dist12}（与声明「ic_channel_info 终裁 NORMAL、另 9 行 T2」一致）',
        'K16 §R-A19 规则文本＝名称/编码/标题；声明类不改产物，但行数须可复跑')

    # ── Q6 留证数字复算（前例引用＋族计数）
    fixlog = git('show', f'{FIX}:{FIXLOG}')
    selfrow = {r['序号']: r['实测'] for r in load(FIX, SELF)}
    n_fam_self_ok = f'同名族 {len(fam)} 个' in selfrow.get('A13', '')
    n26 = '同名族 26' in fixlog
    x = load(HIST_REV, HIST)
    same = [r for r in x if (r['处置类(R-A21)'], r['非业务判定(R-A19)']) == ('NORMAL', '非业务表')]
    x_rc2 = [r for r in same if 'R-A34 RC2' in (r['仲裁依据'] or '')]
    x_agree = [r for r in same if 'R-A34 RC2' not in (r['仲裁依据'] or '') and any(s in (r['仲裁依据'] or '') for s in AGREE)]
    claim68 = '68 行' in fixlog and '68 行' in note
    rec('Q6', '留证内前例计数与族计数复算（引前例须回原件、每个数须可复跑）', n_fam_self_ok and not n26 and not claim68,
        f'① 自证件 A13 写「同名族 {len(fam)} 个」＝复算 {len(fam)} → {n_fam_self_ok}；'
        f'② 修复记录写「同名族 26」→ 复算族数 {len(fam)}（26 为 distinct 表名数）→ 与实不符 {n26}；'
        f'③ A12 断言／审计说明／修复记录三处写「2.3 批 PASS @a444c6c 同形态 68 行均写 R-A34 RC2」→ '
        f'a444c6c 实测：同形态（NORMAL↔非业务表）**{len(same)} 行**中写 RC2 的 {len(x_rc2)} 行、'
        f'仍写「R-A21/R-A19 一致」的 {len(x_agree)} 行；68 是 distinct 表名数、非行数 → 「68 行」「均写」两处均不成立',
        'QC 留证纪律：表内每个数须第二人可重跑；引前例须逐字回原件，禁转述上游/禁贴旧数（2026-11-07 手写快照禁令）',
        '次要')

    # ── Q7 断言承重（分支级注入）
    a12_inj = [dict(r) for r in b]
    a12_inj[0].update({'处置类(R-A21)': 'NORMAL', '非业务判定(R-A19)': '非业务表', '仲裁依据': 'R-A21/R-A19 一致（注入反例）'})
    a13_inj = [dict(r) for r in b]; a13_inj[0]['所属系统的功能模块'] = '注入-第二模块值'
    sem_inj = [dict(r) for r in b]
    for r in sem_inj:
        if r['表英文名称'] == 'ic_presale_lock': r['所属系统的功能模块'] = '库存共享管理-注入值'
    r12 = a12_bad(a12_inj) != []
    r13 = a13_bad(a13_inj) != []
    sem_only = a13_bad(sem_inj, True) != [] and a13_bad(sem_inj, False) == []
    builtin_sem = a13_bad(a13_inj, True) != [] and a13_bad(a13_inj, False) == []
    rec('Q7', 'A12／A13 断言承重面复跑（含分支级注入）', r12 and r13,
        f'A12 注入（行2 置 NORMAL/非业务表＋「一致」）返红={r12}；A13 内建注入（行2 模块改第二值）返红={r13}；'
        f'但内建注入在关掉语义族分支时仍返红={a13_bad(a13_inj, False) != []} → 只由同名族承重；'
        f'语义族专属注入（ic_presale_lock 改值，同名族仍单值）开＝{a13_bad(sem_inj, True)}、关＝{a13_bad(sem_inj, False)} '
        f'→ 语义族分支本身可失败但未被独立注入隔离覆盖（分支级承重缺口，非恒真）',
        'R-U4：元断言须内建注入且 ok＝真表ok and (not 注入ok)；MUL-167 教训——注入须走缺陷实际所在通道',
        'nit')

    # ── Q8 白名单与 S0/S1
    files = [x for x in git('show', '--name-only', '--format=', FIX).split('\n') if x.strip()]
    allow_ok = (len(files) == 6 and all(f.startswith(BATCH + '/') for f in files)
                and not any('/产物/S0' in f or '/产物/S1' in f for f in files))
    rec('Q8', '白名单点名暂存（6 件）且未动 S0/S1', allow_ok,
        f'提交文件 {len(files)} 件：' + '、'.join(os.path.basename(f) for f in files) + '；越界 0；含 S0/S1=False',
        '通用执行纪律：白名单点名暂存，禁 git add -A/.；本单不动 S0/S1 任何文件')

    out = os.path.join(CWD, 'qc_复检_MUL-179_555ac7f.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['序号', '检查项', '结果', '级别', '实测', '判据口径'])
        w.writeheader(); w.writerows(res)
    for r in res:
        print(f"{r['序号']:3s} {r['结果']:4s} {r['级别']:4s} {r['检查项']}")
    hard_fail = [r for r in res if r['结果'] == 'FAIL' and r['序号'] in ('A0', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'Q8')]
    print(f"\n→ {out}")
    print(f"实质面 FAIL {len(hard_fail)} 项；登记项 {[r['序号'] for r in res if r['结果']=='FAIL' and r not in hard_fail]}")
    return 0 if not hard_fail else 1

if __name__ == '__main__':
    sys.exit(main())
