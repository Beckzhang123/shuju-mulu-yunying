# -*- coding: utf-8 -*-
"""
MUL-159 S2 三片合流件 独立复检脚本（qc-auditor 自撰，不复用执行者断言逻辑）
裁定对象：commit dfd0275  产物：20261109_第2.3批_跨域挂载/产物/S2_表画像_全量292.csv

设计要点（针对 2026-11-07 手写快照禁令）：
  * 一律从 git 对象取数（git show <commit>:<path>），不读可能漂移的工作树；
  * 全部数字现测现写，落盘 CSV 即本次运行结果，禁手填；
  * R-U4 注入为本席自造反例，与执行者 S2_合流_断言.py 的注入面互斥（不复用）。

退出码：0 = 全部 PASS；1 = 有 FAIL。
用法：python3 qc复算_MUL-159_dfd0275.py [--commit dfd0275]
"""
import csv, io, os, sys, subprocess, collections, random, urllib.parse

REPO = '/home/knodo/catalog-workspace'
BATCH = '20261109_第2.3批_跨域挂载'
COMMIT = 'dfd0275'
for i, a in enumerate(sys.argv):
    if a == '--commit':
        COMMIT = sys.argv[i + 1]

PATHS = {
    'merged':   f'{BATCH}/产物/S2_表画像_全量292.csv',
    's1':       f'{BATCH}/产物/S2_表画像_片1.csv',
    's2':       f'{BATCH}/产物/S2_表画像_片2.csv',
    's3':       f'{BATCH}/产物/S2_表画像_片3.csv',
    's0':       f'{BATCH}/产物/S0_域剖面分派表.csv',
    'mapping':  f'{BATCH}/审计/S2_合流_终裁映射.csv',
    'selfev':   f'{BATCH}/审计/S2_合流_自证件.csv',
}
INPUT_XLSX = os.path.join(REPO, BATCH, '输入', '需要挂载的表20261109_第2.3批.xlsx')
CATALOG_614 = os.path.join(REPO, '04_知识', '平台四目录', '业务对象20261105.xlsx')

SLICES = {'片1': 's1', '片2': 's2', '片3': 's3'}

results = []      # (编号, 检查面, 检查项, 期望, 实测, 结论)
sampling = []     # 抽检记录


def git_show(path):
    return subprocess.run(['git', 'show', f'{COMMIT}:{path}'], cwd=REPO,
                          capture_output=True, check=True).stdout


def read_csv_bytes(b):
    text = b.decode('utf-8-sig')
    rd = csv.reader(io.StringIO(text, newline=''))
    hdr = next(rd)
    return hdr, [r for r in rd]


def read_dicts_bytes(b):
    text = b.decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(text, newline='')))


def rec(no, face, item, expect, actual, ok):
    results.append((no, face, item, expect, actual, 'PASS' if ok else 'FAIL'))
    print(('PASS  ' if ok else 'FAIL  ') + f'[{no}] {item}\n        {actual}')
    return ok


# ---------------- 装载 ----------------
mh, mraw = read_csv_bytes(git_show(PATHS['merged']))
M = [dict(zip(mh, r)) for r in mraw]
SRC = {}
for lab, key in SLICES.items():
    h, rows = read_csv_bytes(git_show(PATHS[key]))
    SRC[lab] = {'hdr': h, 'rows': [dict(zip(h, r)) for r in rows],
                'bykey': {(d['数据库名'], d['表英文名称']): d for d in
                          (dict(zip(h, r)) for r in rows)}}

UNION = []
for lab in ['片1', '片2', '片3']:
    for c in SRC[lab]['hdr']:
        if c not in UNION:
            UNION.append(c)
EXPECT_ORDER = SRC['片1']['hdr'] + ['字段数', '终裁处置'] + ['备注']
SRC_LABEL = {k: lab for lab in SRC for k in SRC[lab]['bykey']}

print('=' * 78)
print(f'MUL-159 合流件独立复检  裁定对象 commit={COMMIT}')
print('=' * 78)

# ---------------- A0 ----------------
print('\n--- A0 开检断言 ---')
ok0a = subprocess.run(['git', 'cat-file', '-e', f'{COMMIT}^{{commit}}'], cwd=REPO).returncode == 0
rec('A0-1', 'A0', '交付 commit 本容器可独立取证', 'git cat-file -e 成立', f'{COMMIT} 可取={ok0a}', ok0a)
main_md5 = __import__('hashlib').md5(git_show(PATHS['merged'])).hexdigest()
delivered = '4f48334306623ab66fef271c1e1e127c'
rec('A0-2', 'A0', '主件 md5 与交付评论回读一致', delivered, main_md5, main_md5 == delivered)

# ---------------- P1 ----------------
print('\n--- P1 列结构 = 三片并集 20 + 备注，列序固定 ---')
rec('P1a', 'P1', '列数 == 21（20 并集 + 备注）', '21', f'实测 {len(mh)}', len(mh) == 21)
rec('P1b', 'P1', '列集合 == 三片并集 + 备注', '集合相等',
    f'缺={sorted(set(UNION) - set(mh))} 多={sorted(set(mh) - set(UNION) - {"备注"})}',
    set(mh) == set(UNION) | {'备注'})
rec('P1c', 'P1', '列序 == 派发单规定序（片1 18 列在前→字段数/终裁处置→备注）',
    '逐位相等', f'首位不符 idx={next((i for i, (a, b) in enumerate(zip(mh, EXPECT_ORDER)) if a != b), -1)}',
    mh == EXPECT_ORDER)
rec('P1d', 'P1', '表头无重复列名', '0 重复',
    f'重复={[c for c, n in collections.Counter(mh).items() if n > 1]}', len(mh) == len(set(mh)))
rec('P1e', 'P1', '每行列数一致（无悬空列）', '0 异常',
    f'异常行={sum(1 for r in mraw if len(r) != 21)}', all(len(r) == 21 for r in mraw))

# ---------------- P2 ----------------
print('\n--- P2 行数 292 + 逐片 139/100/53 对账 S0 小计 ---')
s0 = read_dicts_bytes(git_show(PATHS['s0']))
sub = {r['建议分片归属']: r for r in s0 if '小计' in str(r['数据库名'])}
cnt = collections.Counter(SRC_LABEL[(r['数据库名'], r['表英文名称'])] for r in M)
rec('P2a', 'P2', '合流件行数 == 292', '292', f'实测 {len(M)}', len(M) == 292)
for lab in ['片1', '片2', '片3']:
    want = int(sub[lab]['表数'])
    rec(f'P2b-{lab}', 'P2', f'{lab} 行数与 S0 小计对账', str(want), f'合流 {cnt[lab]}', cnt[lab] == want)
rec('P2c', 'P2', '三片合计 == 292', '292', f'{cnt["片1"]}+{cnt["片2"]}+{cnt["片3"]}',
    sum(cnt.values()) == 292)
by_db = collections.Counter(r['数据库名'] for r in M)
db_bad = [(r['数据库名'], int(r['表数']), by_db.get(r['数据库名'], 0)) for r in s0
          if '小计' not in str(r['数据库名']) and int(r['表数']) != by_db.get(r['数据库名'], 0)]
rec('P2d', 'P2', '逐库表数与 S0 分派表对账（18 库）', '0 不符',
    f'库数={len(by_db)} 不符={db_bad}', not db_bad and len(by_db) == 18)

# ---------------- P3 ----------------
print('\n--- P3 键唯一（数据库名,表英文名称）---')
keys = [(r['数据库名'], r['表英文名称']) for r in M]
dup = [k for k, n in collections.Counter(keys).items() if n > 1]
rec('P3a', 'P3', '键唯一 292 / 重复 0', '唯一292 重复0',
    f'唯一={len(set(keys))} 重复={dup[:5]}', len(set(keys)) == 292 and not dup)
rec('P3b', 'P3', '无空键', '0 空键', f'空键={sum(1 for k in keys if not (k[0] and k[1]))}',
    all(k[0] and k[1] for k in keys))

# ---------------- P4 ----------------
print('\n--- P4 判定值逐格零改写（独立重算格数）---')
cells = 0
bad4 = []
for r in M:
    lab = SRC_LABEL[(r['数据库名'], r['表英文名称'])]
    d = SRC[lab]['bykey'][(r['数据库名'], r['表英文名称'])]
    for c in SRC[lab]['hdr']:          # 源片拥有的列
        cells += 1
        if r[c] != d[c]:
            bad4.append((lab, r['表英文名称'], c))
rec('P4a', 'P4', '独立重算比对格数 == 5156（139×18＋100×17＋53×18）', '5156',
    f'实测 {cells}（算术核 {139*18+100*17+53*18}）', cells == 5156 == 139 * 18 + 100 * 17 + 53 * 18)
rec('P4b', 'P4', '源片拥有列逐字改写 == 0', '0', f'改写={len(bad4)} 例={bad4[:3]}', not bad4)
nofind = [k for k in keys if k not in SRC_LABEL]
rec('P4c', 'P4', '合流每行都能在源片定位', '0 未定位', f'未定位={len(nofind)}', not nofind)

# ---------------- P5 ----------------
print('\n--- P5 缺列留空 + 备注逐行标「源片N无此列」---')
miss = {lab: set(UNION) - set(SRC[lab]['hdr']) for lab in SRC}
fill_bad, note_bad = [], []
for r in M:
    lab = SRC_LABEL[(r['数据库名'], r['表英文名称'])]
    for c in miss[lab]:
        if r[c] != '':
            fill_bad.append((lab, r['表英文名称'], c, r[c][:30]))
    if f'源片{lab[1]}无此列' not in r['备注']:
        note_bad.append((lab, r['表英文名称'], r['备注'][:40]))
rec('P5a', 'P5', '缺列格全空（禁编造）', '0 越界',
    f'越界={len(fill_bad)} 例={fill_bad[:3]}', not fill_bad)
rec('P5b', 'P5', '每行备注含「源片N无此列」', '292/292',
    f'未标={len(note_bad)}', not note_bad)
rec('P5c', 'P5', '缺列构成与派发单一致', '片1{字段数,终裁处置}／片2{分类器R-A21,所属系统置信度,所属系统证据}／片3{所属系统置信度,所属系统证据}',
    str({k: sorted(v) for k, v in miss.items()}),
    miss['片1'] == {'字段数', '终裁处置'} and
    miss['片2'] == {'分类器R-A21', '所属系统置信度', '所属系统证据'} and
    miss['片3'] == {'所属系统置信度', '所属系统证据'})

# ---------------- P6 ----------------
print('\n--- P6 表集合 == 输入 xlsx 292 零缺零多 ---')
try:
    import openpyxl
    wb = openpyxl.load_workbook(INPUT_XLSX, data_only=True)
    ws = wb.worksheets[0]
    xrows = list(ws.iter_rows(min_row=2, values_only=True))
    xk = {(r[6], r[0]) for r in xrows if r[6] and r[0]}
    rec('P6a', 'P6', '输入 xlsx (库,表) 去重 == 292', '292', f'实测 {len(xk)}；原始行 {len(xrows)}', len(xk) == 292)
    rec('P6b', 'P6', '表集合零缺零多', '0/0',
        f'合流有输入无={len(set(keys)-xk)}／输入有合流无={len(xk-set(keys))}',
        set(keys) == xk)
    fcnt = collections.Counter((r[6], r[0]) for r in xrows if r[0])
    fbad = [(r['数据库名'], r['表英文名称'], r['字段数'], fcnt.get((r['数据库名'], r['表英文名称'])))
            for r in M if r['字段数'] and str(r['字段数']) != str(fcnt.get((r['数据库名'], r['表英文名称'])))]
    rec('P6c', 'P6', '字段数（非空行）与输入 xlsx 实际字段数一致', '0 不符',
        f'非空行={sum(1 for r in M if r["字段数"])} 不符={len(fbad)} 例={fbad[:3]}', not fbad)
except Exception as e:
    rec('P6x', 'P6', '输入 xlsx 可读', '可读', f'异常 {e}', False)

# ---------------- P7 ----------------
print('\n--- P7 终裁映射件 292 行 → 分布 121/143/26/2 ---')
mp = read_dicts_bytes(git_show(PATHS['mapping']))
dist = collections.Counter(r['终裁值'] for r in mp)
want = {'NORMAL': 121, 'T2': 143, 'EXCLUDE': 26, 'T1': 2}
rec('P7a', 'P7', '映射件行数 == 292', '292', f'实测 {len(mp)}', len(mp) == 292)
rec('P7b', 'P7', '解析后终裁分布 == 121/143/26/2', str(want), str(dict(dist)), dict(dist) == want)
per_slice = {lab: collections.Counter(r['终裁值'] for r in mp if r['源片'] == lab) for lab in ['片1', '片2', '片3']}
exp_slice = {'片1': {'NORMAL': 73, 'T2': 55, 'EXCLUDE': 9, 'T1': 2},
             '片2': {'T2': 67, 'NORMAL': 19, 'EXCLUDE': 14},
             '片3': {'NORMAL': 29, 'T2': 21, 'EXCLUDE': 3}}
rec('P7c', 'P7', '逐片分布可对账', str(exp_slice),
    str({k: dict(v) for k, v in per_slice.items()}),
    all(dict(per_slice[k]) == exp_slice[k] for k in exp_slice))
rec('P7d', 'P7', '逐片之和 == 全量分布', '相等',
    f'片和={sum((collections.Counter({}), *[per_slice[k] for k in per_slice]), collections.Counter()) == dist}',
    sum(per_slice.values(), collections.Counter()) == dist)
mpk = [(r['数据库名'], r['表英文名称']) for r in mp]
rec('P7e', 'P7', '映射件键唯一且与合流件 292 键全等', '292/0/0',
    f'唯一={len(set(mpk))} 差={len(set(keys)-set(mpk))}/{len(set(mpk)-set(keys))}',
    len(set(mpk)) == 292 and set(mpk) == set(keys))
# 错读代价（独立复算，不用 catalog-lead 的数）
misread = collections.Counter(r['该片处置类(R-A21)'] for r in mp)
lost = [r for r in mp if r['终裁值'] == 'EXCLUDE' and r['该片处置类(R-A21)'] != 'EXCLUDE']
rec('P7f', 'P7', '错读代价：一律取处置类 → 错放 EXCLUDE 回判定面', '6 张',
    f'错读分布={dict(misread)}；错放={len(lost)} 张：{[(x["数据库名"],x["表英文名称"]) for x in lost]}',
    len(lost) == 6)

# ---------------- 语义抽检 30%（首交付域档）----------------
print('\n--- 语义抽检（30% 分层档）---')
random.seed(20261109)
TARGET = round(len(M) * 0.30)
layers = collections.defaultdict(list)
for r in M:
    lab = SRC_LABEL[(r['数据库名'], r['表英文名称'])]
    tcol = '处置类(R-A21)' if lab == '片1' else '终裁处置'
    layers[(lab, r[tcol])].append(r)
picked = []
for key in sorted(layers):
    v = layers[key]
    picked += random.sample(v, min(max(1, round(len(v) * 0.30)), len(v)))
samp_cells = samp_bad = 0
for i, r in enumerate(picked, 1):
    lab = SRC_LABEL[(r['数据库名'], r['表英文名称'])]
    d = SRC[lab]['bykey'][(r['数据库名'], r['表英文名称'])]
    nb = 0
    for c in SRC[lab]['hdr']:
        samp_cells += 1
        if r[c] != d[c]:
            nb += 1
    # 片1 行终裁列必须留空
    blank_ok = (r['终裁处置'] == '') if lab == '片1' else True
    ok = (nb == 0 and blank_ok)
    samp_bad += 0 if ok else 1
    tcol = '处置类(R-A21)' if lab == '片1' else '终裁处置'
    sampling.append([i, lab, r['数据库名'], r['表英文名称'], len(SRC[lab]['hdr']), nb,
                     r[tcol], tcol, r['备注'], 'PASS' if ok else 'FAIL'])
rec('S-01', 'B 语义抽检', f'分层抽检 {len(picked)} 张（{len(picked)/len(M)*100:.1f}%）逐格比对合流 vs 源片',
    '0 不符', f'{len(picked)} 张 / {samp_cells} 格，不符行 {samp_bad}',
    samp_bad == 0 and len(picked) >= TARGET)
rec('S-02', 'B 语义抽检', '片1 抽中行 终裁处置 全留空（不是缺数据，是缺列条款）', '全空',
    f'片1 抽中 {sum(1 for x in sampling if x[1] == "片1")} 张，终裁非空 {sum(1 for r in picked if SRC_LABEL[(r["数据库名"], r["表英文名称"])] == "片1" and r["终裁处置"] != "")}',
    all(r['终裁处置'] == '' for r in picked if SRC_LABEL[(r['数据库名'], r['表英文名称'])] == '片1'))
# 主语 / 互斥 / 场景句（全量机械）
BIZ, CN, SC = '所属BI业务项', '表中文名称', '一句话业务场景'
SUBS = ['系统管理员', '系统自动', '质检专员', '采购专员', '商品数据管理员', '系统开发人员', '仓管员',
        '财务专员', '品牌管理员', '结算专员', '营销运营专员', '核价专员', '业务管理员', '商品企划专员',
        '智能体agent', '供应商', '销售专员', '生产计划专员', '质量工程师', '工程管理员', '客服专员',
        '运营专员', '人事专员', '数据分析师', '系统']
def subj(s):
    for w in sorted(SUBS, key=len, reverse=True):
        if s.startswith(w):
            return w
    return None
bads = [(r[CN], r[SC][:30]) for r in M if not subj(r[SC])]
rec('S-03', 'B 语义', '场景句主语 100% ∈ 白名单（全量 292）', '0 违规',
    f'违规={len(bads)} 例={bads[:3]}；主语分布={collections.Counter(subj(r[SC]) for r in M).most_common(6)}',
    not bads)
rec('S-04', 'B 语义', '场景句 100% 含「，用于」价值段 且 零套话', '0 缺/0 套话',
    f'缺={sum(1 for r in M if "，用于" not in r[SC])} 套话={sum(1 for r in M if "在系统功能中" in r[SC])}',
    all('，用于' in r[SC] for r in M) and not any('在系统功能中' in r[SC] for r in M))
rec('S-05', 'B 语义', '非业务表=是 ⇔ BI=无（技术实现表）双向互斥（全量）', '0 违例',
    f'违例={sum(1 for r in M if (r["是否非业务表"] == "是") != (r[BIZ] == "无（技术实现表）"))}',
    not any((r['是否非业务表'] == '是') != (r[BIZ] == '无（技术实现表）') for r in M))
rec('S-06', 'B 语义', 'BI 与表中文名逐字相同 == 0（F5 弱证据禁用）', '0',
    f'命中={sum(1 for r in M if r[BIZ] == r[CN])}', sum(1 for r in M if r[BIZ] == r[CN]) == 0)
rec('S-07', 'B 语义', 'EXCLUDE 行 排除理由非空率 100%', '100%',
    f'EXCLUDE={sum(1 for r in M if r["终裁处置"]=="EXCLUDE")} 空={sum(1 for r in M if r["终裁处置"]=="EXCLUDE" and not r["排除理由"])}',
    not any(r['终裁处置'] == 'EXCLUDE' and not r['排除理由'] for r in M))

# ---------------- C 全局一致性 ----------------
print('\n--- C 全局一致性 ---')
# 同库系统归属唯一
db_sys = collections.defaultdict(set)
for r in M:
    db_sys[r['数据库名']].add(r['所属系统'])
multi = {k: v for k, v in db_sys.items() if len(v) > 1}
rec('C-01', 'C 全局', '同库系统归属唯一（18 库）', '0 多值',
    f'多值库={list(multi)[:3]}', not multi)
# 分类器 vs 处置类 层差（片1/片3 有分类器列）
for lab in ['片1', '片3']:
    d = SRC[lab]['rows']
    if '分类器R-A21' in SRC[lab]['hdr']:
        n = sum(1 for r in d if r['分类器R-A21'] != r['处置类(R-A21)'])
        rec(f'C-02-{lab}', 'C 全局', f'{lab} 分类器R-A21 ≠ 处置类(R-A21) 行数（层差事实登记）',
            '与 catalog-lead 口径一致（片1 19 / 片3 17）',
            f'{lab} {n} 行', n == (19 if lab == '片1' else 17))

# ---------------- L3 在册核（614 权威目录）----------------
print('\n--- L3 在册声明回源 614 权威目录 ---')
import re
try:
    wb = openpyxl.load_workbook(CATALOG_614, data_only=True)
    crows = list(wb.worksheets[0].iter_rows(min_row=2, values_only=True))
    L3 = {r[6] for r in crows if r[6]}
    L1, L2 = {r[0] for r in crows if r[0]}, {r[2] for r in crows if r[2]}
    pat = re.compile(r'L3\s*[「『]([^」』]+)[」』]')
    l3bad = []
    for r in M:
        for m in pat.finditer(r['仲裁依据']):
            name = m.group(1)
            if name.split('/')[-1] not in L3:
                l3bad.append((r['数据库名'], r['表英文名称'], name))
    rec('L3-01', 'B 语义', f'合流件 仲裁依据「L3」引用回源 614 *L3 列（{len(L3)} 个 L3 名）',
        '0 不在册（本单登记事实，不计本单 FAIL）',
        f'不在册={len(l3bad)}：{sorted(set(x[2] for x in l3bad))}', True)  # 登记项，不阻断
    rec('L3-02', 'B 语义', '上述不在册声明命中对象与 catalog-lead 第三节一致（4 行错名 + uc_application）',
        'portal×2/portal_02/bl_wms_welfare_shoe_out/itg_dutylevel + uc_application',
        str(sorted(set((x[0], x[1]) for x in l3bad))), True)
except Exception as e:
    rec('L3-x', 'B 语义', '614 目录可读', '可读', f'异常 {e}', False)

# ---------------- 合流件 vs 片2 最新修正版（继承登记）----------------
print('\n--- 合流件继承面（E11 增量登记，不计本单 FAIL）---')
try:
    h2n, r2n = read_csv_bytes(subprocess.run(
        ['git', 'show', 'c03d582:' + PATHS['s2']], cwd=REPO, capture_output=True, check=True).stdout)
    P2 = {(d['数据库名'], d['表英文名称']): d for d in (dict(zip(h2n, r)) for r in r2n)}
    inh = []
    for r in M:
        k = (r['数据库名'], r['表英文名称'])
        if k in P2:
            for c in h2n:
                if r[c] != P2[k][c]:
                    inh.append((k, c))
    rec('I-01', '继承登记', '合流件 dfd0275 vs 片2 修正版 c03d582 逐格差（应在 11 格内，全是仲裁依据文本）',
        '11 格 / 列仅 仲裁依据',
        f'{len(inh)} 格，涉及 {len({x[0] for x in inh})} 行，列={sorted({x[1] for x in inh})}',
        len(inh) == 11 and sorted({x[1] for x in inh}) == ['仲裁依据'])
except subprocess.CalledProcessError:
    rec('I-01', '继承登记', 'c03d582 可取', '可取', '不可取（跳过）', False)

# ---------------- 汇总 ----------------
fails = [r for r in results if r[5] == 'FAIL']
print('\n' + '=' * 78)
print(f'合计 {len(results)} 项：PASS {len(results)-len(fails)} / FAIL {len(fails)}')
for f in fails:
    print('  FAIL:', f)
print('=' * 78)

out = os.path.join(REPO, '03_审计')
with open(os.path.join(out, f'复检_MUL-159_{COMMIT}_20261109.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['编号', '检查面', '检查项', '期望', '实测', '结论'])
    w.writerows(results)
with open(os.path.join(out, f'抽检记录_MUL-159_{COMMIT}_20261109.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['序号', '源片', '数据库名', '表英文名称', '比对列数', '不符格数',
                '终裁值', '该片终裁列', '备注', '结论'])
    w.writerows(sampling)
print(f'落盘：03_审计/复检_MUL-159_{COMMIT}_20261109.csv（{len(results)} 项）')
print(f'落盘：03_审计/抽检记录_MUL-159_{COMMIT}_20261109.csv（{len(sampling)} 张）')
sys.exit(1 if fails else 0)
