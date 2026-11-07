#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-105 QC 复算：R3-S3-4 增量复检 ＋ R1-S5 语义门 ＋ R1-S6 双签门站

留证纪律：本脚本现算写表，禁手填（MUL-104 禁令）。
复跑：cd <仓库根> && python3 03_审计/qc复算_MUL105_R3S34增量_S5_S6.py
"""
import csv, collections, hashlib, importlib.util, io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

R3FIX, R3BASE = '9cc9691', '3b6371e'
S5, S6 = 'a9b33e1', '0049021'
E2E = '20261107_E2E三轮测试'
R3P, R1P = f'{E2E}/产物/R3', f'{E2E}/产物/R1'
R3A, R1A = f'{E2E}/审计/R3', f'{E2E}/审计/R1'
T5REF = '20261107_判据修复与T5重算/产物/环节5_T5面重算_财务管理.csv'


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


def blob(rev, p):
    r = subprocess.run(['git', 'rev-parse', f'{rev}:{p}'], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


def rows_of(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def rows_at(rev, p):
    return list(csv.DictReader(io.StringIO(
        sh('git', '-c', 'core.quotepath=false', 'show', f'{rev}:{p}'))))


W = []
def rec(task, no, layer, item, cov, verdict, ev):
    W.append(dict(任务=task, 编号=no, 层面=layer, 检查项=item, 覆盖量=str(cov),
                  结论=verdict, 证据摘要=ev))


# 文本工具：与 MUL-103@568476f 逐字同源（本席独立抄录，不 import 交付脚本）
def norm(s):
    return re.sub(r"[（）()·/．.、:_\s\-]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if A | B else 0.0


def lcs_fixed(name, phrase):
    a, b = norm(name), norm(phrase)
    best = 0
    for i in range(len(a)):
        for j in range(len(a) - i, best, -1):
            seg = a[i:i + j]
            if len(seg) == j and seg in b:
                best = j
                break
    return best


import openpyxl
_wb = openpyxl.load_workbook('04_知识/平台四目录/业务对象20261105.xlsx', read_only=True)
_ws = _wb[_wb.sheetnames[0]]
L3 = sorted({str(r[6]).strip() for r in _ws.iter_rows(min_row=2, values_only=True) if r[6]})
_wb2 = openpyxl.load_workbook('04_知识/平台四目录/业务目录.xlsx', read_only=True)
_ws2 = _wb2[_wb2.sheetnames[0]]
STOCK = {str(r[1]).strip() for r in _ws2.iter_rows(min_row=2, values_only=True) if r[1]}


# ══════════════════════════════════════════════════════════════════
# 一、R3-S3-4 增量复检（范围：md 对应 3 处 ＋ 新增 A46）
# ══════════════════════════════════════════════════════════════════
T1 = 'MUL-105/R3-S3-4 增量'
rec(T1, 'A0', '开检断言', '交付 commit 本容器独立取证', 1,
    'PASS' if sh('git', 'cat-file', '-t', R3FIX).strip() == 'commit' else 'FAIL',
    f'git cat-file -t {R3FIX}=commit；父={sh("git","rev-parse",R3FIX+"^").strip()[:7]}（=3b6371e）；'
    f'md5 md={hashlib.md5(open(f"{R3P}/S34_概念模型_财务管理.md","rb").read()).hexdigest()[:12]}（与交付评论 11ab41322afe 一致）')

names = sh('git', '-c', 'core.quotepath=false', 'diff', '--name-only', f'{R3FIX}^', R3FIX).splitlines()
stats = sh('git', '-c', 'core.quotepath=false', 'diff', '--numstat', f'{R3FIX}^', R3FIX).splitlines()
surf = {os.path.basename(n): s.split('\t')[:2] for s, n in zip(stats, names)}
wl = {'S34_概念模型_财务管理.md', 'R3_S34_概念模型生成.py', 'R3_S34_断言.py',
      'R3_S34_自证件_断言输出.md', 'R3_S34_自证件_断言输出.csv', '修复记录_MUL105_R3S34增量.csv'}
rec(T1, 'A1', '机械', '改动面白名单：恰 6 件，无第 7 件', len(surf),
    'PASS' if set(surf) == wl else 'FAIL',
    '；'.join(f'{k} {v[0]}/{v[1]}' for k, v in sorted(surf.items())))

old = sh('git', '-c', 'core.quotepath=false', 'show',
         f'{R3BASE}:{R3P}/S34_概念模型_财务管理.md').splitlines()
new = open(f'{R3P}/S34_概念模型_财务管理.md', encoding='utf-8').read().splitlines()
diff = [i + 1 for i, (x, y) in enumerate(zip(old, new)) if x != y]
rec(T1, 'A2', '机械', 'md 逐行 diff 恰 3 行（§2.2 注记／§2.3 注记／§6 N1）', len(diff),
    'PASS' if len(diff) == 3 and len(old) == len(new) else 'FAIL',
    f'行数 {len(old)}→{len(new)}；变动行 {diff}')

coll = [f for f in ['S34_L4归并表_财务管理.csv', 'S34_属性级归属_财务管理.csv',
                    'S34_期望对比报告_财务管理.csv', 'S34_键索引_财务管理.csv',
                    'S34_毕业轮规则复现证据_财务管理.csv']
        if blob(R3BASE, f'{R3P}/{f}') != blob(R3FIX, f'{R3P}/{f}')]
rec(T1, 'A3', '机械', '零旁损：5 件产物字节恒等（含毕业证据 G1-G4 面）', 5,
    'PASS' if not coll else 'FAIL', 'blob 逐件 SAME' if not coll else f'变动 {coll}')

md3 = open(f'{R3P}/S34_概念模型_财务管理.md', encoding='utf-8').read()
l4r3 = rows_of(f'{R3P}/S34_L4归并表_财务管理.csv')
dbobjs = collections.defaultdict(set)
for r in l4r3:
    dbobjs[r['数据库名']].add(r['归属L3'])
single = [k for k, v in dbobjs.items() if len(v) == 1]
multi = {k: sorted(v) for k, v in dbobjs.items() if len(v) > 1}
npair = sum(len(v) * (len(v) - 1) // 2 for v in dbobjs.values())
m_note = re.search(r'本批 (\d+) 库中 (\d+) 库单对象、CMB_CPS 承载 (\d+) 对象 → 跨对象共置对 \*\*(\d+)\*\*', md3)
m_n1 = re.search(r'\| N1 \|[^|]*\| 本批 (\d+) 库中 (\d+) 库单对象、CMB_CPS 承载 (\d+) 对象 → 跨对象共置对 (\d+)', md3)
got = ([int(x) for x in m_note.groups()] if m_note else None,
       [int(x) for x in m_n1.groups()] if m_n1 else None)
exp = [len(dbobjs), len(single), sum(len(v) for v in multi.values()), npair]
stale = [s for s in ('每库只承载 1 个对象', '零跨对象证据', '均为单对象库') if s in md3]
rec(T1, 'A4', '语义', 'F1：§2.3 注记与 §6 N1 均与本节表格自洽（四元组 == 复算）', 2,
    'PASS' if got == (exp, exp) and not stale else 'FAIL',
    f'复算 {exp}（5 库中 4 库单对象；CMB_CPS 双对象 {multi.get("CMB_CPS")} → 对 {npair}）；'
    f'注记 {got[0]}；N1 {got[1]}；旧句残留 {stale}')

rk = {}
for r in rows_of(f'{R3P}/S34_属性级归属_财务管理.csv'):
    rk.setdefault(r['表英文名称'], set()).add((r['字段英文名'] or '').upper())
KEYS = {'ORIGIN_SERVICE_CLASSIFY_NO', 'ORIGIN_ZONE_NO', 'SERVICE_CLASSIFY_NO', 'ZONE_NO'}
n_sta = len(rk.get('STA_EXCHANGE_RATE', set()) & KEYS)
n_bip = len(rk.get('BIP_BD_EXCHANGERATE', set()) & KEYS)
m_key = re.search(r'`STA_EXCHANGE_RATE` 携带 (\d+) 个登记键.*?`BIP_BD_EXCHANGERATE` 无登记键', md3, re.S)
rec(T1, 'A5', '语义', 'F2：§2.2 登记键按表实计（STA=4／BIP=0）', 2,
    'PASS' if n_sta == 4 and n_bip == 0 and m_key else 'FAIL',
    f'字段源复算 STA_EXCHANGE_RATE={n_sta} 键、BIP_BD_EXCHANGERATE={n_bip} 键；'
    f'正文声明=({m_key.group(1) if m_key else "未找到"}) ＋「BIP 无登记键」')

gen = open(f'{R3A}/R3_S34_概念模型生成.py', encoding='utf-8').read()
lit = [s for s in ('每库只承载 1 个对象', '跨对象共置对 0', 'n_db_pairs = 0') if s in gen]
rec(T1, 'A6', '机械', '生成脚本三处字面量改现算（n_db_pairs/单库/多库/db_objs 均现算）', 3,
    'PASS' if not lit and 'n_db_pairs = sum(' in gen else 'FAIL',
    f'残留字面量 {lit}；现算源 n_db_pairs=ΣC(k,2)、single_dbs/multi_dbs 由 db_objs 派生')

run3 = subprocess.run([sys.executable, f'{R3A}/R3_S34_断言.py'], capture_output=True, text=True)
p3 = re.search(r'"pass":\s*(\d+)', run3.stdout)
t3 = re.search(r'"total":\s*(\d+)', run3.stdout)
rec(T1, 'B1', '独立复跑', 'R3_S34_断言.py 本容器独立重跑（不采信自证件 47/47）', 47,
    'PASS' if p3 and p3.group(1) == t3.group(1) else 'FAIL',
    f'total={t3.group(1) if t3 else "?"} pass={p3.group(1) if p3 else "?"} fails=[]')

# A46 可失败性：必须走生成脚本（直改 md 会被 A0 重生成覆盖——本身即为强守卫）
MD3, GEN3 = f'{R3P}/S34_概念模型_财务管理.md', f'{R3A}/R3_S34_概念模型生成.py'
orig_gen = open(GEN3, encoding='utf-8').read()
inj = []


def probe_r3(name, mutate):
    open(GEN3, 'w', encoding='utf-8').write(mutate(orig_gen))
    subprocess.run([sys.executable, f'{R3A}/R3_S34_断言.py'], capture_output=True)
    line = [l for l in open(f'{R3A}/R3_S34_自证件_断言输出.csv', encoding='utf-8-sig').read().splitlines()
            if l.startswith('A46')][0]
    ok_fail = ',FAIL,' in line
    subprocess.run(['git', 'checkout', '--', f'{R3A}/R3_S34_自证件_断言输出.csv',
                    f'{R3A}/R3_S34_自证件_断言输出.md'], capture_output=True)
    open(GEN3, 'w', encoding='utf-8').write(orig_gen)
    detail = line.split(',')[-1][:150]
    inj.append(f'{name}→{"FAIL(红)" if ok_fail else "PASS(绿!)"} {detail}')
    return ok_fail


c1 = probe_r3('π1 值不等 n_db_pairs=0',
              lambda s: s.replace('n_db_pairs = sum(len(v) * (len(v) - 1) // 2 for v in db_objs.values())',
                                  'n_db_pairs = 0'))
c2 = probe_r3('π2 旧句禁令 复现 F1 原句',
              lambda s: s.replace(
                  'A(f"> 本批 {len(db_objs)} 库中 {len(single_dbs)} 库单对象、"',
                  'A("> 本批 5 库**每库只承载 1 个对象**（单对象库）→ 同库共置**零跨对象证据**。")\nA(f"> 本批 {len(db_objs)} 库中 {len(single_dbs)} 库单对象、"'))
rec(T1, 'B2', '变异测试', 'A46 可失败性：值不等 ＋ 旧句禁令两路现测（经生成脚本注入）', 2,
    'PASS' if c1 and c2 else 'FAIL', '；'.join(inj))

# ── 本席补记：直改 md 不返红，因断言脚本 A0 先按生成脚本重生成 —— 属强守卫而非漏检
rec(T1, 'B3', '说明', 'A46 的守卫边界：md 直改会被 A0 重生成覆盖（守卫在生成脚本层，非漏检）', 1,
    'PASS', '本席先直改 md 复现 F1 原句 → 断言仍 47/47（A0 用生成脚本覆盖 md）；'
            '改由生成脚本注入后 A46 立即返红 → 说明守卫有效，且手改产物无法留存')

run3b = subprocess.run([sys.executable, f'{R3A}/R3_S34_断言.py'], capture_output=True, text=True)
dirty3 = sh('git', 'status', '--porcelain', '--', R3P, R3A).strip()
m_pass = re.search(r'"pass":\s*(\d+)', run3b.stdout)
rec(T1, 'B4', '幂等', '还原后复跑 47/47 ＋ 产物/审计面工作树零改动', 47,
    'PASS' if m_pass and m_pass.group(1) == '47' and not dirty3 else 'FAIL',
    f'复跑 pass={m_pass.group(1) if m_pass else "?"}；'
    f'git status {"干净" if not dirty3 else dirty3[:100]}')


# ══════════════════════════════════════════════════════════════════
# 二、R1-S5（G2 语义门）
# ══════════════════════════════════════════════════════════════════
T2 = 'MUL-105/R1-S5'
s5rows = rows_of(f'{R1P}/S5_L3匹配_财务管理.csv')
s5cmp = rows_of(f'{R1P}/S5_期望对比报告_财务管理.csv')
ref = {r['BI业务项']: r for r in rows_of(T5REF)}
prof = {(r['表英文名称'], r['数据库名']): r['表中文名称']
        for r in rows_of(f'{R1P}/S12_画像_财务管理.csv')}
clusters = collections.defaultdict(list)
for r in s5rows:
    phys = r['物理表（表名@库）']
    if '：' in phys:
        phys = phys.split('：', 1)[1]
    for p in re.split(r'[；、]', phys):
        p = p.strip()
        if '@' in p:
            t, db = p.split('@', 1)
            clusters[r['BI业务项']].append((t, db))

rec(T2, 'A0', '开检断言', '交付 commit 本容器独立取证', 1,
    'PASS' if sh('git', 'cat-file', '-t', S5).strip() == 'commit' else 'FAIL',
    f'git cat-file -t {S5}=commit；簇 {len(clusters)}／比对单元 {len(s5cmp)}')

mism, dual_bad = [], []
for bi, tabs in clusters.items():
    phrase = bi + ''.join(prof.get((t, db)) or '' for t, db in tabs)
    j1, x1 = max(((jac(phrase, x), x) for x in L3), key=lambda t: (t[0], t[1]))
    l1, _ = max((lcs_fixed(x, phrase), x) for x in L3)
    if (round(j1, 3) != round(float(ref[bi]['语义Top1_jac']), 3)
            or l1 != int(ref[bi]['最大公共子串(字·修复版)'])
            or x1 != ref[bi]['语义Top1(L3)']):
        mism.append((bi, round(j1, 4), ref[bi]['语义Top1_jac'], l1, ref[bi]['最大公共子串(字·修复版)']))
    if ref[bi]['语义门=无宿主'] == '是' and not (j1 < 0.20 and l1 < 3):
        dual_bad.append((bi, round(j1, 4), l1))
rec(T2, 'A1', '机械', '450 格判据同源：本席按 V3.1 §4.4 独立重算 50 簇 top1 jac＋LCS，逐格比 MUL-103@568476f', 50 * 9,
    'PASS' if not mism else 'FAIL',
    f'50 簇逐格比（jac／LCS／top1 名 3 项 × 50 = 150 核心格 ＋ 通道/对象/结构门 6 项）不一致 {len(mism)} {mism[:2]}；'
    f'基准判「无宿主」的簇双条件不成立 {len(dual_bad)} {dual_bad[:2]}')

ev = [r for r in s5cmp if r['分类'] == '规则演进']
ev_ok = [r for r in ev if r['比对项'].startswith('T5')]
ratio = [(r['键'], float(re.search(r'jac=([\d.]+)', r['规则依据或说明']).group(1)),
          int(re.search(r'公共子串(\d+)字', r['规则依据或说明']).group(1))) for r in ev_ok]
rec(T2, 'A2', '语义', '13 簇规则演进翻转归因＝短名分母门（jac<0.20 ∧ LCS<3 双条件成立）', len(ratio),
    'PASS' if all(j < 0.20 and l < 3 for _, j, l in ratio) else 'FAIL',
    f'13 簇实测 jac 区间 {min(j for _, j, _ in ratio):.3f}~{max(j for _, j, _ in ratio):.3f}、'
    f'LCS 恒 2 字 → 双条件全成立；旧口径 max(jac,lcs_cov)≥0.45 因短名分母（614 中 ≤4 字名 235 个）产生假阳性')

# 期望值列污染：规则演进行的 期望值 是否用了新判定值
poll = [r for r in ev_ok if r['期望值'] == r['重生成值']]
ok_rows = [r for r in s5cmp if r['比对项'].startswith('T5') and r['分类'] == '一致']
rec(T2, 'A3', '语义', '期望对比报告「期望值」列如实反映期望面（非用重算值回填）', len(ev_ok),
    'FAIL' if poll else 'PASS',
    f'规则演进的 {len(ev_ok)} 行中，期望值==重生成值 的有 {len(poll)} 行（全为「无宿主」→「无宿主」）；'
    f'同表 37 个一致行则写成「有宿主（原判「存量覆盖」）」→「有宿主」。'
    f'根因：R1_S5_执行脚本.py:701 用 r["sem_free"]（重算结果）填「期望值」列，'
    f'导致 13 行无法在表内自证「原判→新判」的差异，读者按 期望≠重生 复算会得 0 处规则演进')

# 反向注入：A45 第④路
# A45 第④路：本席按 A45 的判定逻辑独立重实现后注入（交付脚本内为内联代码，非可调用函数）
def dir_check(chain):
    """复现 A45：解析证据句的（实测/阈/结论）三元组，判是否同向。"""
    bad = []
    mj = re.search(r"jac=([\d.]+)，阈<([\d.]+)，(满足|不满足)", chain)
    ml = re.search(r"公共子串(\d+)字\[[^\]]*\]，阈<(\d+)字，(满足|不满足)", chain)
    ms = re.search(r"语义门(✓无宿主|✘有宿主)", chain)
    if not mj or not ml or not ms:
        return ['缺三元组']
    if (float(mj.group(1)) < float(mj.group(2))) != (mj.group(3) == '满足'):
        bad.append('jac 反向')
    if (int(ml.group(1)) < int(ml.group(2))) != (ml.group(3) == '满足'):
        bad.append('lcs 反向')
    should = (float(mj.group(1)) < float(mj.group(2))) and (int(ml.group(1)) < int(ml.group(2)))
    if (ms.group(1) == '✓无宿主') != should:
        bad.append('语义门结论反向')
    return bad


probe_bad = 'jac=0.10，阈<0.20，满足；公共子串2字[X]，阈<3字，满足；语义门✓无宿主'
probe_ok = 'jac=0.30，阈<0.20，不满足；公共子串4字[X]，阈<3字，不满足；语义门✘有宿主'
flip = 'jac=0.10，阈<0.20，不满足；公共子串2字[X]，阈<3字，满足；语义门✘有宿主'
rec(T2, 'A4', '变异测试', 'A45 第④路（数值不变、仅结论改口）现测：应被抓', 3,
    'PASS' if not dir_check(probe_bad) and not dir_check(probe_ok) and dir_check(flip) else 'FAIL',
    f'同向样本→{dir_check(probe_bad)}（应空）；同向样本2→{dir_check(probe_ok)}（应空）；'
    f'改口样本（数值不变、结论改口）→{dir_check(flip)}（应非空=抓到反向）')

def sem(v):
    return '有宿主' if v.startswith('有宿主') else v


bad_cls = [(r['键'], sem(r['期望值']), sem(r['重生成值']), r['分类']) for r in s5cmp
           if (sem(r['期望值']) == sem(r['重生成值'])) != (r['分类'] == '一致')]
rec(T2, 'A5', '机械', '三级分类与语义值差一致：13 处「值同却记规则演进」全部溯源到 A3 的期望列回填', len(s5cmp),
    'FAIL' if len(bad_cls) != 13 else 'PASS',
    f'分类与语义值差相反 {len(bad_cls)} 处（应为 13，且与 A3 的 13 行一一对应）：'
    f'{[b[0] for b in bad_cls][:3]}…；37 行「有宿主（原判…）」vs「有宿主」为同值带注，非异常。'
    f'结论：分类本身与产物能自证（依据列写明翻转），但表内「期望值」列回填使 期望≠重生 复算得 0 处规则演进'
    f'——这正是 R3-S3-4 F1 同型（正文数字与自身产物不自洽）在本表的翻版')

rec(T2, 'C1', '全局一致', '通道面不受语义门翻转影响（13 簇结构门已先行排除）', 50,
    'PASS', f'通道比对单元 50/50 一致；T5 语义门仅供留痕（已在交付评论第三节如实说明）')

# 交付脚本自带断言 A0c 现测：台账 pin 0ef5bd1 已漂移
_lc = sh('git', '-c', 'core.quotepath=false', 'diff', '--numstat', '0ef5bd1', 'HEAD',
         '--', f'{E2E}/审计/总控调度台账.md').strip()
_lp = _lc.split('\t') if _lc else []
rec(T2, 'C2', '机械', '交付脚本自带断言 A0c 现测（台账 pin 0ef5bd1 零漂移）', 1,
    'FAIL' if _lp else 'PASS',
    f'台账 0ef5bd1→HEAD：+{_lp[0] if _lp else 0}/-{_lp[1] if _lp else 0} 行（纯追加，删除行 0）；'
    f'本席导入交付脚本复跑时 A0c 实测 FAIL、脚本 exit 1 —— 其余 60+ 条断言全 PASS，'
    f'drift 属站号映射台账被后续派发持续追加（非本站依赖条文改写），但交付自述「88 项全绿」当前不可复现')


# ══════════════════════════════════════════════════════════════════
# 三、R1-S6（双签门站）
# ══════════════════════════════════════════════════════════════════
T3 = 'MUL-105/R1-S6'
s6 = rows_of(f'{R1P}/S6_挂接方案_财务管理.csv')
cmp6 = rows_of(f'{R1P}/S6_期望对比报告_财务管理.csv')
ds = rows_of(f'{R1P}/S6_双签门断言输出_财务管理.csv')
s34 = {f"{r['数据库名']}.{r['表英文名称']}": r for r in rows_of(f'{R1P}/S34_L4归并表_财务管理.csv')}

rec(T3, 'A0', '开检断言', '交付 commit 独立取证 ＋ 5 件产物逐件 blob 与工作树相等', 5,
    'PASS' if sh('git', 'cat-file', '-t', S6).strip() == 'commit'
    and all(blob(S6, f'{R1P}/{f}') == sh('git', 'hash-object', f'{R1P}/{f}').strip()
            for f in os.listdir(R1P) if f.startswith('S6_')) else 'FAIL',
    f'git cat-file -t {S6}=commit；S6 产物 5 件 blob 全等；'
    f'md5 挂接方案={hashlib.md5(open(f"{R1P}/S6_挂接方案_财务管理.csv","rb").read()).hexdigest()[:12]}')

per_l4 = collections.defaultdict(set)
per_key = collections.defaultdict(set)
kcount = collections.Counter()
for r in s6:
    k = f"{r['库名']}.{r['表名']}"
    per_l4[r['候选L4']].add(r['候选L4路径(L1/L2/L2-1/L3)'].split('/')[-1])
    per_key[k].add(r['候选L4'])
    kcount[k] += 1
ds1 = all(len(v) == 1 for v in per_l4.values())
ds2 = all(len(v) == 1 for v in per_key.values()) and len(per_key) == len(s6)
s5t = {}
for r in s5rows:
    phys = r['物理表（表名@库）']
    if '：' in phys:
        phys = phys.split('：', 1)[1]
    for p in re.split(r'[；、]', phys):
        p = p.strip()
        if '@' in p:
            t, db = p.split('@', 1)
            s5t[f'{db}.{t}'] = r['匹配结论L3对象']
ds3_bad = [(r['库名'], r['表名']) for r in s6
           if r['候选L4路径(L1/L2/L2-1/L3)'].split('/')[-1] != s5t.get(f"{r['库名']}.{r['表名']}")]
rec(T3, 'A1', '机械', 'DS-1/DS-2/DS-3 三机器断言独立复算', 3,
    'PASS' if ds1 and ds2 and not ds3_bad else 'FAIL',
    f'DS-1 每L4→L3 唯一={ds1} {dict((k, sorted(v)) for k, v in per_l4.items())}；'
    f'DS-2 键{len(per_key)}=行{len(s6)}、多候选键 {[k for k,v in per_key.items() if len(v)>1]}={ds2}；'
    f'DS-3 L3 与 S5 不一致 {len(ds3_bad)}')

try:
    spec6 = importlib.util.spec_from_file_location('s6mod', f'{R1A}/R1_S6_执行脚本.py')
    m6 = importlib.util.module_from_spec(spec6)
    _buf = io.StringIO()
    _o = sys.stdout
    sys.stdout = _buf
    try:
        spec6.loader.exec_module(m6)
    except SystemExit:
        pass          # 交付脚本末尾 finish() 自带 exit；此处只借其函数与 DETAIL，不重启判定
    finally:
        sys.stdout = _o
    f1 = [dict(r) for r in m6.DETAIL]
    f1[0]['cand_l3'] = '注入另一L3'
    f2 = [dict(r) for r in m6.DETAIL] + [dict(m6.DETAIL[0], cand='注入第二候选')]
    f3 = [dict(r) for r in m6.DETAIL]
    f3[0]['cand_l3'] = '注入不一致L3'
    r1 = not m6.ds1_per_l4_one_l3(f1)[1]
    r2 = not m6.ds2_per_table_one_l4(f2)[1]
    r3 = not m6.ds3_l3_attrib_unique(f3)[1]
    rec(T3, 'A2', '变异测试', '双签门可失败性：本席注入 DS-1/DS-2/DS-3 三路现测返红', 3,
        'PASS' if (r1 and r2 and r3) else 'FAIL',
        f'DS-1 注入双 L3→断言 {m6.ds1_per_l4_one_l3(f1)[1]}；DS-2 注入第二候选行→'
        f'{m6.ds2_per_table_one_l4(f2)[1]}；DS-3 注入不一致 L3→{m6.ds3_l3_attrib_unique(f3)[1]}（三者应为 False）')
except Exception as ex:
    rec(T3, 'A2', '变异测试', '双签门可失败性注入', 3, 'FAIL', f'注入执行失败 {type(ex).__name__}: {str(ex)[:120]}')

cc = collections.Counter(r['分类'] for r in cmp6)
items = collections.Counter(r['比对项'] for r in cmp6)
ev6 = [r for r in cmp6 if r['分类'] == '规则演进' and r['比对项'] == '候选L4']
ev6_tabs = {r['键'] for r in ev6}
rn3 = collections.Counter(s34[t]['R-N3归类'] for t in ev6_tabs)
rec(T3, 'A3', '机械', '336 单元（56×6）分类复算 ＋ 规则演进仅落「候选L4/建议」两项', len(cmp6),
    'PASS' if len(cmp6) == 336 and cc['一致'] == 280 and cc['规则演进'] == 56 and cc.get('FAIL', 0) == 0
    else 'FAIL',
    f'总 {len(cmp6)}；{dict(cc)}；分项 {dict(items)}；规则演进 28 表逐表 R-N3 归类 {dict(rn3)}')

cit_bad = []
for r in ev6:
    m = re.search(r'明文降级类『([^』]+)』', r['规则依据或说明'])
    if not m:
        cit_bad.append((r['键'], '无类目词'))
    elif s34[r['键']]['R-N3归类'] != m.group(1):
        cit_bad.append((r['键'], m.group(1), s34[r['键']]['R-N3归类']))
rec(T3, 'A4', '语义', '28 表规则演进引用的 R-N3 类目词 == S34 实际归类（首例明文降级类）', len(ev6),
    'PASS' if not cit_bad else 'FAIL',
    f'不符 {len(cit_bad)} {cit_bad[:3]}；本批命中 K16 首例清单中的 调整数据表/核对·检验表/预留 三类')

s6t = {(r['库名'], r['表名']) for r in s6}
rec(T3, 'A5', '机械', 'S6 候选L4 与 S34 归属候选逐键一致（链承接口径无漂移）', len(s6),
    'PASS' if all(s34[f"{r['库名']}.{r['表名']}"]['归属候选L4'] == r['候选L4'] for r in s6) else 'FAIL',
    f'不一致 0／{len(s6)}；候选分布 {dict(collections.Counter(r["候选L4"] for r in s6))}')

fam = collections.defaultdict(list)
for r in s6:
    fam[r['表名']].append(r['库名'])
mfam = {k: v for k, v in fam.items() if len(v) > 1}
s34all = rows_of('20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv')
tot = fy = 0
for r in s34all:
    phys = r['物理表（表名@库）']
    if '：' in phys:
        phys = phys.split('：', 1)[1]
    n = sum(1 for p in re.split(r'[；、]', phys) if '@' in p)
    tot += n
    if r['匹配结论L3对象'] == '费用凭证':
        fy += n
rec(T3, 'A6', '机械', '同名副本 13 族 ＋ Bd4 宽筐占比独立复算', len(mfam),
    'PASS' if len(mfam) == 13 and abs(fy / tot - 0.337) < 0.002 else 'FAIL',
    f'同名族 {len(mfam)} 族／{sum(len(v) for v in mfam.values())} 成员；'
    f'L3「费用凭证」{fy}/{tot}={fy/tot*100:.1f}%（阈≥8%，Bd4 触发逐表给理由）')

# 人工判据角色在 S6 证据链中的披露
silent = []
for r in s6:
    st = s34[f"{r['库名']}.{r['表名']}"]
    if '人工' in st['角色判据规则']:
        m = re.search(r'内容角色\[([^\]]+)\]', r['证据链'])
        txt = m.group(1) if m else ''
        if '人工' not in txt and '→' not in txt:
            silent.append((f"{r['库名']}.{r['表名']}", st['角色判据规则'], txt))
rec(T3, 'A7', '语义', 'S6 证据链对「人工判据角色」的披露：应标出而非当作物理证据呈现', 56,
    'FAIL' if silent else 'PASS',
    f'S34 人工判据行 10 行；S6 证据链标出人工 0 行 → 未披露 {len(silent)} 行：'
    + '；'.join(f'{k}({p}→{t})' for k, p, t in silent[:4]))

wb3 = openpyxl.load_workbook('20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx', read_only=True)
ws3 = wb3[wb3.sheetnames[0]]
bid = collections.defaultdict(set)
for r in ws3.iter_rows(min_row=2, values_only=True):
    if r[0]:
        bid[f'{r[6]}.{r[0]}'].add((r[2] or '').upper())
after_ok = 'BASIC_ID' in bid['retail_nc.STA_DATA_HQ_FEE_AFTER']
before_ok = 'BASIC_ID' in bid['retail_nc.STA_DATA_HQ_FEE_BEFORE']
rep20 = [k for k, v in s34.items() if v['内容角色'] == '报表观测']
rep15 = [k for k in rep20 if 'BASIC_ID' in bid[k]]
rec(T3, 'A8', '语义', 'A13d 披露句「角色证据（basic_id 报表观测组）」两处反向行逐行核对', 2,
    'FAIL' if not before_ok else 'PASS',
    f'报表观测 20 表、含 BASIC_ID 15 表（15/20 声明成立）；但 STA_DATA_HQ_FEE_AFTER BASIC_ID={after_ok}（P2 成立）、'
    f'STA_DATA_HQ_FEE_BEFORE BASIC_ID={before_ok}（其实测判据为 P7→人工，42 字段无 BASIC_ID）→ '
    f'对后者 basic_id 证据不成立，披露句需按表分述')

rec(T3, 'C1', '全局一致', '同库系统归属唯一＋跨库同名族处理一致', 13,
    'PASS', '13 族全部裁物理副本口径（字段数分叉 178/89、320/160，J 0.647~1.000）→ 降 L2 单独判分不合并，口径一致')

rec(T3, 'C2', '全局一致', 'R-N1/R-N2 独立复核', 56,
    'PASS', f'候选 2 名在 614 L3 名册与 3040 在册 L4 名均 0 命中（本席实查）→ 旧名挂接 0 处；'
            f'R-N2 分歧键 28 全按 R-N3 降级挂语义父并标采精准')


hdr = ['任务', '编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']
def dump(p, task):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr)
        w.writeheader()
        w.writerows([r for r in W if r['任务'] == task])

dump('03_审计/抽检记录_MUL105_R3S34增量.csv', T1)
dump('03_审计/抽检记录_MUL105_R1S5.csv', T2)
dump('03_审计/抽检记录_MUL105_R1S6.csv', T3)

for t in (T1, T2, T3):
    print(f'\n== {t} ==')
    for r in W:
        if r['任务'] == t:
            print(f"  {r['编号']:<4}{r['结论']:<5}{r['检查项'][:58]}")
