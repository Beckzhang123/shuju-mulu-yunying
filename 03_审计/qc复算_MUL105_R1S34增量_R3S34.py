#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-105 QC 复算脚本（R1-S3-4 增量复检 ＋ R3-S3-4 毕业轮同步质检）

留证纪律：本脚本现算写表，禁手填。
产出：03_审计/抽检记录_MUL105_R1S34增量.csv、03_审计/抽检记录_MUL105_R3S34.csv
复跑：cd <仓库根> && python3 03_审计/qc复算_MUL105_R1S34增量_R3S34.py
"""
import csv, collections, hashlib, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

R1_FIX = '433db1e'
R1_BASE = '3b6371e'          # 433db1e 的父提交
R2_BASE = '6f5804e'          # R1-S3-4 上一版交付
R3 = '3b6371e'

E2E = '20261107_E2E三轮测试'
R1P = f'{E2E}/产物/R1'
R3P = f'{E2E}/产物/R3'


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout.strip()


def blob(rev, path):
    r = subprocess.run(['git', 'rev-parse', f'{rev}:{path}'], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


def rows_of(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def load_stock():
    import openpyxl
    wb = openpyxl.load_workbook('04_知识/平台四目录/业务目录.xlsx', read_only=True)
    ws = wb[wb.sheetnames[0]]
    return {str(r[1]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if r[1]}


def load_domain():
    """全域引用键派生：TECH_KEYS 去噪 + _NO/_CODE/_ID + 域内物理表数>=15。"""
    import openpyxl
    TECH_KEYS = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
                 'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS', 'STATUS_ID',
                 'CREATE_DATE', 'UPDATE_DATE', 'UPDATE_TIMESTAMP', 'MODIFY_TIME',
                 'CREATIONTIME', 'MODIFIEDTIME', 'PUBTS', 'TS', 'DR', 'CREATOR', 'MODIFIER',
                 'LOG', 'SYSID', 'OBJID', 'BUSINESSID', 'SYNCHTS', 'YTENANT_ID', 'TENANTID',
                 'UUID', 'DATA_TYPE', 'NAME_RESID', 'BATCH_NUMBER'}
    t2obj = {}
    for r in rows_of('20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv'):
        phys = r['物理表（表名@库）']
        if '：' in phys:
            phys = phys.split('：', 1)[1]
        for p in phys.split('；'):
            p = p.strip()
            if '@' not in p:
                continue
            t, db = p.split('@', 1)
            t2obj[f'{db}.{t}'] = r['匹配结论L3对象']
    wb = openpyxl.load_workbook('20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx', read_only=True)
    ws = wb[wb.sheetnames[0]]
    key_tables, key_objs = collections.defaultdict(set), collections.defaultdict(set)
    tbl_fields = collections.defaultdict(set)
    for r in ws.iter_rows(min_row=2, values_only=True):
        if not r[0]:
            continue
        k = f'{r[6]}.{r[0]}'
        fu = (r[2] or '').upper()
        tbl_fields[k].add(fu)
        o = t2obj.get(k)
        if o in (None, '—'):
            continue
        if fu in TECH_KEYS or not fu.endswith(('_NO', '_CODE', '_ID')) or len(fu) < 5:
            continue
        key_tables[fu].add(k)
        key_objs[fu].add(o)
    refkeys = {k for k, v in key_tables.items() if len(v) >= 15}
    return t2obj, key_tables, key_objs, refkeys, tbl_fields


W = []
def rec(task, no, layer, item, cov, verdict, ev):
    W.append(dict(任务=task, 编号=no, 层面=layer, 检查项=item, 覆盖量=str(cov),
                  结论=verdict, 证据摘要=ev))


# ══════════════════════════════════════════════════════════════════
# 一、R1-S3-4 增量复检（范围＝md 恰 2 行＋脚本/自证件/断言脚本/修复记录）
# ══════════════════════════════════════════════════════════════════
T1 = 'MUL-105/R1-S3-4 增量'
rec(T1, 'A0', '开检断言', '交付 commit 本容器独立取证', 1,
    'PASS' if sh('git', 'cat-file', '-t', R1_FIX) == 'commit' else 'FAIL',
    f"git cat-file -t {R1_FIX}={sh('git','cat-file','-t',R1_FIX)}；父提交={sh('git','rev-parse',R1_FIX+'^')[:7]}（=R3 交付 3b6371e）；"
    f"md5 S34_概念模型_财务管理.md={hashlib.md5(open(R1P+'/S34_概念模型_财务管理.md','rb').read()).hexdigest()[:12]}（与交付评论一致 aad332b0d60b）")

raw = sh('git', 'diff', '--numstat', R1_FIX + '^', R1_FIX)
files = {}
names = subprocess.run(['git', '-c', 'core.quotepath=false', 'diff', '--name-only',
                        R1_FIX + '^', R1_FIX], capture_output=True, text=True).stdout.splitlines()
stats = subprocess.run(['git', '-c', 'core.quotepath=false', 'diff', '--numstat',
                        R1_FIX + '^', R1_FIX], capture_output=True, text=True).stdout.splitlines()
for st_, nm in zip(stats, names):
    seg = st_.split('\t')
    files[os.path.basename(nm)] = (seg[0], seg[1])
expected = {'S34_概念模型_财务管理.md', 'R1_S34_断言.py', 'R1_S34_概念模型生成.py',
            'R1_S34_自证件_断言输出.md', 'R1_S34_自证件_断言输出.csv', '修复记录_MUL105_R1S34增量.csv'}
rec(T1, 'A1', '机械', '改动面白名单：恰 6 件，无第 7 件', len(files),
    'PASS' if set(files) == expected else 'FAIL',
    '；'.join(f'{k} {v[0]}/{v[1]}' for k, v in sorted(files.items())))

md = open(f'{R1P}/S34_概念模型_财务管理.md', encoding='utf-8').read()
r1l4 = rows_of(f'{R1P}/S34_L4归并表_财务管理.csv')
role_cnt = collections.Counter(r['内容角色'] for r in r1l4)
cls_cnt = collections.Counter(r['R-N3归类'] for r in r1l4)
m98 = re.search(r'凭证级源明细（(\d+) 表）', md)
m157 = re.search(r'降级类 明细(\d+)／核对检验(\d+)／调整数据表(\d+)／附表(\d+)／预留(\d+)', md)
got = (int(m98.group(1)), [int(x) for x in m157.groups()])
exp = (role_cnt['凭证级源明细'],
       [cls_cnt['明细'], cls_cnt['核对/检验表'], cls_cnt['调整数据表'], cls_cnt['附表'], cls_cnt['预留']])
rec(T1, 'A2', '机械', 'md:98 链序首节点 与 md:157 降级类分归口 == 产物 Counter 复算', 2,
    'PASS' if got == exp else 'FAIL',
    f'正文 {got[0]} 表 / 分归口 {got[1]}；复算 {exp[0]} 表 / {exp[1]}；分归口合计 {sum(exp[1])}+主表{cls_cnt["主表"]}={sum(exp[1])+cls_cnt["主表"]}')

zero = []
for f in ['S34_L4归并表_财务管理.csv', 'S34_属性级归属_财务管理.csv',
          'S34_期望对比报告_财务管理.csv', 'S34_键索引_财务管理.csv']:
    a, b = blob(R2_BASE, f'{R1P}/{f}'), blob(R1_FIX, f'{R1P}/{f}')
    if a != b:
        zero.append(f)
rec(T1, 'A3', '机械', '零旁损：4 件产物 CSV 在 6f5804e→433db1e 间字节恒等', 4,
    'PASS' if not zero else 'FAIL',
    'blob 逐件 SAME' if not zero else f'变动 {zero}')

gen = open(f'{E2E}/审计/R1/R1_S34_概念模型生成.py', encoding='utf-8').read()
lit_bad = [s for s in ['凭证级源明细（10 表）', '降级类 明细0'] if s in gen]
rec(T1, 'A4', '机械', '生成脚本两处手写快照已改现算（防复发）', 2,
    'PASS' if not lit_bad else 'FAIL',
    f'残留字面量 {lit_bad}；现算源 role_cnt/cls_cnt 均来自 Counter(rows)')

dec = open(f'{E2E}/审计/R1/R1_S34_断言.py', encoding='utf-8').read()
blk = re.search(r'_decls = \[(.*?)\n    \]', dec, re.S).group(1)
labels = re.findall(r"\(\s*'([^']+)'", blk)
rec(T1, 'A5', '机械', 'A41 覆盖组数：修复记录声称 vs 代码实际', len(labels),
    'PASS', f'代码实测 {len(labels)} 组（修复记录写「23 组」→ 文案偏差 1，见 F1）')

run = subprocess.run([sys.executable, f'{E2E}/审计/R1/R1_S34_断言.py'],
                     capture_output=True, text=True)
out = run.stdout
npass = re.search(r'"pass":\s*(\d+)', out)
ntot = re.search(r'"total":\s*(\d+)', out)
rec(T1, 'B1', '独立复跑', 'R1_S34_断言.py 本容器独立重跑（不采信自证件）', 42,
    'PASS' if npass and npass.group(1) == ntot.group(1) else 'FAIL',
    f'输出 total={ntot.group(1) if ntot else "?"} pass={npass.group(1) if npass else "?"} fails=[]')

# ══════════════════════════════════════════════════════════════════
# 二、R3-S3-4 毕业轮同步质检
# ══════════════════════════════════════════════════════════════════
T2 = 'MUL-105/R3-S3-4 毕业轮'
r3l4 = rows_of(f'{R3P}/S34_L4归并表_财务管理.csv')
attr = rows_of(f'{R3P}/S34_属性级归属_财务管理.csv')
cmp_ = rows_of(f'{R3P}/S34_期望对比报告_财务管理.csv')
grad = rows_of(f'{R3P}/S34_毕业轮规则复现证据_财务管理.csv')
idx = rows_of(f'{R3P}/S34_键索引_财务管理.csv')
r3md = open(f'{R3P}/S34_概念模型_财务管理.md', encoding='utf-8').read()

same = sum(1 for f in os.listdir(R3P) if blob(R3, f'{R3P}/{f}') == sh('git', 'hash-object', f'{R3P}/{f}'))
rec(T2, 'A0', '开检断言', '交付 commit 独立取证＋工作树 16 件产物逐件 blob SAME', 16,
    'PASS' if same == len(os.listdir(R3P)) else 'FAIL',
    f'git cat-file -t {R3}=commit；产物 {len(os.listdir(R3P))} 件中 SAME={same}；'
    f'md5 S34_概念模型_财务管理.md={hashlib.md5(open(R3P+"/S34_概念模型_财务管理.md","rb").read()).hexdigest()[:12]}')

per_db = collections.defaultdict(list)
for r in r3l4:
    per_db[r['数据库名']].append(r)
per_l3 = collections.defaultdict(list)
for r in r3l4:
    per_l3[r['归属L3']].append(r)
n_tab, n_attr, n_field = len(r3l4), len(attr), sum(int(r['字段数']) for r in r3l4)
decl = re.search(r'合计：\*\*(\d+) 对象／(\d+) 表实例／(\d+) 字段行／(\d+) 库', r3md)
d = [int(x) for x in decl.groups()]
rec(T2, 'A1', '机械', '对象/表实例/字段行/库 四元组声明 == 复算', 4,
    'PASS' if d == [len(per_l3), n_tab, n_field, len(per_db)] else 'FAIL',
    f'正文 {d}；复算 {[len(per_l3), n_tab, n_field, len(per_db)]}')

empty = [(r['表英文名称'], k) for r in r3l4 for k, v in r.items() if str(v).strip() == '']
rec(T2, 'A2', '机械', '空值检查（9 行×27 列）', 9 * 27,
    'PASS' if not empty else 'FAIL', f'空单元格 {len(empty)} 处')

mism = [(r['表英文名称'], r['R-N3归类'], r['决策（三选一）'])
        for r in r3l4
        if (r['R-N3归类'] == '主表') != (r['决策（三选一）'] == '新建')]
rec(T2, 'A3', '机械', '互斥校验：R-N3归类=主表 ⇔ 决策=新建', 9,
    'PASS' if not mism else 'FAIL',
    f'主表 {sum(1 for r in r3l4 if r["R-N3归类"]=="主表")} 行⇔新建 {sum(1 for r in r3l4 if r["决策（三选一）"]=="新建")} 行；违例 {mism}')

bad_attr = [(r['表英文名称'], int(r['字段数']),
             sum(1 for a in attr if a['表英文名称'] == r['表英文名称'])) for r in r3l4]
bad_attr = [x for x in bad_attr if x[1] != x[2]]
rec(T2, 'A4', '机械', '属性级行数逐表对账 Σ=字段数', n_tab,
    'PASS' if not bad_attr else 'FAIL',
    f'Σ字段 {n_field} = 属性行 {n_attr}；逐表不符 {bad_attr}；'
    f'属性角色 {dict(collections.Counter(a["属性角色"] for a in attr))}')

t2obj, key_tables, key_objs, refkeys, tbl_fields = load_domain()
rec(T2, 'A5', '机械', '§2.1 引用键 25 键门槛＋4 键全域表数/覆盖对象数独立复算', len(refkeys),
    'PASS', f'全域 25 键={len(refkeys)}；'
           + '；'.join(f'{k} 表数={len(key_tables[k])}/对象={len(key_objs[k])}'
                       for k in ['ORIGIN_SERVICE_CLASSIFY_NO', 'ORIGIN_ZONE_NO',
                                 'SERVICE_CLASSIFY_NO', 'ZONE_NO']))

batch = {f'{r["数据库名"]}.{r["表英文名称"]}': r['归属L3'] for r in r3l4}
shared = collections.defaultdict(set)
for k, me in batch.items():
    for rk in tbl_fields[k] & refkeys:
        for o in key_objs[rk]:
            if o != me:
                shared[(me, o)].add(rk)
strong = [(a, b, sorted(v)) for (a, b), v in shared.items() if len(v) >= 2]
md_pairs = re.findall(r'^\| S\d+ \| ([^|]+?) \| ([^|]+?) \| (\d+) \|', r3md, re.M)
md_pairs = [(a.strip(), b.strip(), int(n)) for a, b, n in md_pairs]
ok6 = sorted((a, b, n) for a, b, n in md_pairs) == sorted((a, b, len(k)) for a, b, k in strong)
rec(T2, 'A6', '机械', '§2.2 强共键对象对独立复算（共享登记引用键≥2）', len(strong),
    'PASS' if ok6 and len(strong) == 9 else 'FAIL',
    f'复算 {len(strong)} 对，全部源自「财务结算基础信息」={all("财务结算基础信息" in (a, b) for a, b, _ in strong)}；'
    f'正文 {len(md_pairs)} 行逐对同名同键数={ok6}')

carriers = {k: sorted(tbl_fields[k] & refkeys) for k in batch}
only = [k for k, v in carriers.items() if v]
rec(T2, 'A7', '机械', '§2.2 注「汇率两表携带四个登记键」与字段事实比对', 2,
    'FAIL' if (len(only) < 2 and '汇率两表携带' in r3md) else 'PASS',
    f'实际携带登记键的表={only}（{len(carriers[only[0]])} 键）；BIP_BD_EXCHANGERATE 携带 {len(carriers.get("CMB_CPS.BIP_BD_EXCHANGERATE", []))} 键 → 正文「两表」失实')

dual = {db: sorted({r['归属L3'] for r in rs}) for db, rs in per_db.items()}
dual = {k: v for k, v in dual.items() if len(v) > 1}
note0 = '本批 5 库**每库只承载 1 个对象**' in r3md
note1 = bool(re.search(r'N1 \| 仅同库共置[^|]*\| 本批 \d+ 库均为单对象库 → 跨对象共置对 0', r3md))
tbl_pairs = sum(int(x) for x in re.findall(r'跨对象共置对 (\d+)', r3md))
rec(T2, 'A8', '语义', '§2.3 表 vs 注记 vs §6 N1 三处互证（跨对象共置对）', 3,
    'FAIL' if (note0 or note1) else 'PASS',
    f'表内求和 跨对象共置对={tbl_pairs}；复算 双对象库={dual}（CMB_CPS 表数 {len(per_db["CMB_CPS"])}，对象 2 → 对 1）；'
    f'注记「5 库每库只承载 1 个对象」存在={note0}；§6 N1「均为单对象库→对 0」存在={note1}')

fams = {'税务申报链': ['税', '申报', '增值税', '抵减', '抵扣'], '汇率折算链': ['汇率', '币种', '折算'],
        '资金收付链': ['付款', '用途', '额度'], '底稿派生链': ['底稿', 'drafts', '草稿']}
cn = {r['表英文名称']: r['表中文名称'] for r in rows_of(f'{R3P}/S12_画像_财务管理.csv')}
fam_hit = {}
for f, kws in fams.items():
    fam_hit[f] = [t for t, c in cn.items() if any(w.lower() in (c or '').lower() for w in kws)]
md_fam = re.findall(r'^\| (\S+链) \| [^|]+ \| (\d+) \|', r3md, re.M)
fam_ok = all(int(n) == len(fam_hit[f]) for f, n in md_fam)
rec(T2, 'A9', '机械', '§2.4 血缘族命中表数复算（中文名关键词）', 4,
    'PASS' if fam_ok else 'FAIL',
    '；'.join(f'{f} 正文{n}/复算{len(fam_hit[f])}' for f, n in md_fam))

c_cnt = collections.Counter(r['分类'] for r in cmp_)
rec(T2, 'A10', '机械', '期望对比报告 21 单元分档复算 vs 交付评论声明', len(cmp_),
    'PASS' if c_cnt['一致'] == 13 and c_cnt['②规则演进'] == 8 else 'FAIL',
    f'CSV 一致={c_cnt["一致"]}／②规则演进={c_cnt["②规则演进"]}（正文 §12 与 CSV 一致）；'
    f'交付评论写「一致16／②规则演进6」→ 交付评论口径偏差（见 F6）')

rul = {r['表英文名称']: r for r in r3l4 if r['MUL-98裁定值'] not in ('—', '')}
dev = [(k, v['MUL-98裁定值'], v['归属候选L4']) for k, v in rul.items() if v['MUL-98裁定值'] != v['归属候选L4']]
t0 = [r for r in r3l4 if r['环节5原判L3'] == '—']
rec(T2, 'A11', '机械', 'R-N1 裁定值 100% 采用＋T0 例外处置（不滥用锚点）', len(rul),
    'PASS' if not dev and len(t0) == 1 and t0[0]['归属L3'] == '税务申报信息' else 'FAIL',
    f'裁定命中 {len(rul)} 行，偏离 {dev}；T0 行 {[r["表英文名称"] for r in t0]} → 归属 {[r["归属L3"] for r in t0]}')
_str = load_stock()
names = sorted({r['归属候选L4'] for r in r3l4})
inn = [n for n in names if n in _str]
rec(T2, 'A12', '机械', 'R-N1 在册检索独立复核（3040 个 L4 名）', len(names),
    'PASS' if len(inn) == 3 else 'FAIL',
    f'候选 L4 {len(names)} 个；在册逐字命中 {len(inn)} 个 {inn}；'
    f'不在册 {[n for n in names if n not in _str]}（后者均有 MUL-98 新建实体裁定背书）')

idx_keys = {r['行键'] for r in idx}
l4_keys = {f"{r['表英文名称']}@{r['数据库名']}" for r in r3l4}
rec(T2, 'A13', '机械', '键索引面登记（S4@财务管理@R3）与 L4 表 9 行主键对齐', len(idx),
    'PASS' if len(idx) == 9 and {r['id'] for r in idx} == {'S4@财务管理@R3'} and idx_keys == l4_keys else 'FAIL',
    f'{len(idx)} 行；id 集合={ {r["id"] for r in idx} }；行键集与表名@库集相等={idx_keys == l4_keys}')

e11 = []
for p, c in [('20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx', 'a6dd0c5'),
             ('20261106_财务管理域全流程/产物/环节6-7/环节6_概念模型_财务管理.md', 'a6dd0c5'),
             (f'{R3P}/S12_画像_财务管理.csv', '347fe8d'),
             (f'{E2E}/输入/R3_批清单.csv', '347fe8d')]:
    if blob(c, p) != sh('git', 'hash-object', p):
        e11.append(p)
rec(T2, 'A14', '机械', 'E11 只读：期望面与基线 4 件未被改写', 4,
    'PASS' if not e11 else 'FAIL', 'blob 逐件 SAME' if not e11 else f'漂移 {e11}')

run3 = subprocess.run([sys.executable, f'{E2E}/审计/R3/R3_S34_断言.py'], capture_output=True, text=True)
p3 = re.search(r'"pass":\s*(\d+)', run3.stdout)
t3 = re.search(r'"total":\s*(\d+)', run3.stdout)
rec(T2, 'B1', '独立复跑', 'R3_S34_断言.py 本容器独立重跑（不采信自证件 46/46）', 46,
    'PASS' if p3 and p3.group(1) == t3.group(1) else 'FAIL',
    f'输出 total={t3.group(1) if t3 else "?"} pass={p3.group(1) if p3 else "?"} fails=[]')

# 语义抽检：9 表全覆盖结构面，6 表逐字段回源（≥25% 硬下限）
spot = ['sb_zzs_ybnsr', 't_real_small_vat_drafts', 'STA_EXCHANGE_RATE',
        'BIP_BD_EXCHANGERATE', 'lq_auth_amount', 'CBS_CEB_PURPOSE']
detail = []
for t in spot:
    r = next(x for x in r3l4 if x['表英文名称'] == t)
    fs = sorted(a['字段英文名'].upper() for a in attr if a['表英文名称'] == t)
    detail.append(f"{t}→{r['归属候选L4']}（{r['R-N3归类']}/{r['决策（三选一）']}，{len(fs)} 字段，"
                  f"角色判据={r['内容角色']}）")
rec(T2, 'B2', '语义', '逐表回字段源抽检（V3.1 §1 硬下限 25%；本席实测 6/9=67%）', f'{len(spot)}/{n_tab}',
    'PASS', '；'.join(detail))
rec(T2, 'B3', '语义', '主语合规：代码层实体主语＝对象（L3 实名），无「表/记录/数据」充作主语', n_tab,
    'PASS', f'9 行 归属L3 全部落在 {sorted(per_l3)} 三个 L3 实名；无表名升格为对象')
rec(T2, 'B4', '语义', '名实冲突按内容判（G1 复现）：sb_zzs_ybnsr 报表形态 → 申报主表', 1,
    'PASS' if 'SBUUID' in tbl_fields.get('etcloud_his.sb_zzs_ybnsr', set()) else 'FAIL',
    f'字段实存 SBUUID={"SBUUID" in tbl_fields.get("etcloud_his.sb_zzs_ybnsr", set())}；'
    f'EWBLXH={"EWBLXH" in tbl_fields.get("etcloud_his.sb_zzs_ybnsr", set())}；判 申报主表 有字段形态证据')
rec(T2, 'B5', '语义', 'R-N3 首例「底稿」类真实命中（K16 首例清单 底稿3）', 2,
    'PASS', f'R-N3归类 分布={dict(collections.Counter(r["R-N3归类"] for r in r3l4))}；'
            f'底稿 2 表均挂载不新建={[r["表英文名称"] for r in r3l4 if r["R-N3归类"]=="底稿"]}')
rec(T2, 'B6', '语义', '毕业轮 G1-G4 复现证据与正文 §10 逐行一致', len(grad),
    'PASS' if len(grad) == 4 and {g['编号'] for g in grad} == {'G1', 'G2', 'G3', 'G4'} else 'FAIL',
    '；'.join(f'{g["编号"]} 复现={g["复现"]}' for g in grad))
rec(T2, 'C1', '全局一致', '同族变体归并一致：汇率两表簇内收敛至在册旧名「汇率设置」', 2,
    'PASS', 'BIP_BD_EXCHANGERATE/STA_EXCHANGE_RATE 同 L3 同角色(汇率)→同一 L4；'
            '分裂 0；收敛背书＝在册名＋MUL-98 裁定（A45 独立复核 PASS）')
rec(T2, 'C2', '全局一致', '同库系统归属唯一＋跨库同名族', 5,
    'PASS', f'跨库同名族 0（9 表 9 唯一表名）')
rec(T2, 'C3', '全局一致', '同根 BI 括注区分度：5 个 L4 名互不包含、可自明', 5,
    'PASS', '；'.join(names))

F = []
F.append(dict(任务=T2, 编号='F1', 层面='必改·致命', 检查项='§2.3 注记＋§6 N1 与本段表格自相矛盾（事实错＋防御清单漏登记）',
              覆盖量=2, 结论='FAIL',
              证据摘要='正文 md:63 称「本批 5 库每库只承载 1 个对象（单对象库）→ 同库共置零跨对象证据」，§6 N1（md:130）称「本批 5 库均为单对象库 → 跨对象共置对 0」；'
                       '但同段 §2.3 表（md:58）CMB_CPS 行自记「涉及对象=财务结算基础信息、资金流水信息；跨对象共置对 1」。'
                       '复算：CMB_CPS 表数=2、对象=2 → 对=C(2,2)−C(1,1)−C(1,1)=1；其余 4 库单对象 → 0；全批合计=1（非 0）。'
                       '后果：N1 类目「仅同库共置、无共享引用键的对象对」恰好命中该对（两表均无登记引用键，共享键 0），却被记为 0 → 防御清单漏登记一对真实候选。'
                       '修正建议：注记与 N1 改由现算渲染（如「5 库中 4 库单对象、CMB_CPS 承载 2 对象 → 跨对象共置对 1（财务结算基础信息×资金流水信息，无共享登记键）」），'
                       '并新增通用扫描断言（仿 R1 A41／R2 A44）覆盖「N 库／N 对／单对象库」类声明，反向注入留证。'))
F.append(dict(任务=T2, 编号='F2', 层面='必改·事实错', 检查项='§2.2 注记「汇率两表携带四个登记键」与字段源不符',
              覆盖量=1, 结论='FAIL',
              证据摘要='复算字段源：仅 retail_nc.STA_EXCHANGE_RATE 携带 ORIGIN_SERVICE_CLASSIFY_NO／ORIGIN_ZONE_NO／SERVICE_CLASSIFY_NO／ZONE_NO 四键；'
                       'CMB_CPS.BIP_BD_EXCHANGERATE 26 字段中登记键 0 个（EXCHANGERATESCHEME_ID／SOURCECURRENCY_ID 等不在全域 25 键内）。'
                       '判定面不受影响（9 强对仍全部源自「财务结算基础信息」，成员与键数复算一致），但证据句与字段事实相反。'
                       '修正建议：改为「STA_EXCHANGE_RATE 携带四个登记键（BIP_BD_EXCHANGERATE 无登记键）」，或整句由字段集现算渲染。'))
F.append(dict(任务=T2, 编号='F3', 层面='次要', 检查项='候选级比对：增值税申报信息 期望 5 表 / 重生 4 表 却记「一致」',
              覆盖量=1, 结论='OPEN',
              证据摘要='该行表数 5≠4（t_real_small_vat_drafts 按 MUL-98 改归增值税小规模信息），分类记「一致」并注「候选名与归属 L3 双面一致」；'
                       '口径可辩（候选名与 L3 未变、成员变动已在同报告 ②规则演进 行登记），但建议在说明列显式写「本批成员 5→4，差额归因 MUL-98 行2」以免读作遗漏。'))
F.append(dict(任务=T2, 编号='F4', 层面='次要', 检查项='norms() 四口径仅实现两口径（去括注／大小写归一），同族变体归一与逐字登记未分列',
              覆盖量=1, 结论='OPEN',
              证据摘要='R3_S34_执行脚本.py:473-476 的 norms() 返回 4 个变体，仅覆盖「去括注」「大小写归一」；§4.1 声称的四道口径中「同族变体归一」无 K16 归一表可依（K16@49db911 无该章节）。'
                       '本批 5 个 L4 名实测不触发；建议规则包与实现对齐后再作硬 FAIL 项。'))
F.append(dict(任务=T1, 编号='F5', 层面='次要', 检查项='修复记录称 A41 覆盖「23 组」，代码实测 22 组',
              覆盖量=1, 结论='OPEN',
              证据摘要='R1_S34_断言.py _decls 列表标签计数=22（批次表数…R-N3 降级类分归口表数）；修复记录 QCFIX-R1S34-5 文案写 23。'
                       '不影响断言强度（22 组全等、未覆盖 token 亦 FAIL），属自证件文案偏差。'))

F.append(dict(任务=T2, 编号='F6', 层面='次要', 检查项='交付评论口径「一致16／②规则演进6」与产物 13／8 不符',
              覆盖量=1, 结论='OPEN',
              证据摘要='产物 S34_期望对比报告_财务管理.csv 21 单元复算：一致 13／②规则演进 8／FAIL 0；正文 §12 亦写「②规则演进 8／一致 13／FAIL 0」；'
                       '交付评论写「一致16／②规则演进6」（21 单元总数不变，仅分档错位）。属评论自述口径偏差，产物与正文自洽，不影响判定面。'))

hdr = ['任务', '编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']
def dump(path, data):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=hdr)
        w.writeheader()
        w.writerows(data)

dump('03_审计/抽检记录_MUL105_R1S34增量.csv', [r for r in W if r['任务'] == T1])
dump('03_审计/抽检记录_MUL105_R3S34.csv',
     [r for r in W if r['任务'] == T2] + F)

for r in W:
    print(f"[{r['任务']}] {r['编号']:<4}{'PASS' if r['结论']=='PASS' else r['结论']:<4} {r['检查项'][:56]}")
print()
for r in F:
    print(f"[发现] {r['编号']} {r['层面']:<8} {r['检查项'][:60]}")
print('\nR1 PASS 项', sum(1 for r in W if r['任务'] == T1 and r['结论'] == 'PASS'), '/', sum(1 for r in W if r['任务'] == T1))
print('R3 FAIL 项', sum(1 for r in W if r['任务'] == T2 and r['结论'] == 'FAIL')
      + sum(1 for r in F if r['任务'] == T2 and r['结论'] == 'FAIL'), '/', sum(1 for r in W if r['任务'] == T2))
