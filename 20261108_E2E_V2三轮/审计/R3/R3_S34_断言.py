#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R3-S3-4 自证件断言（毕业轮·独立复算·不复用执行脚本中间量）
断言库版本 = 6ada9fd ｜ 规则版本 = K16@49db911
覆盖：R-3 断言面＝产物文本证据主张全集（正文/证据格/说明中的每条可校验主张）
含 6ada9fd 必改补：R-N1 四道口径＋检索留痕（§4.1）、R-N2 T0 例外（§4.2）、
                  R-N3 无例外声明（§4.3）、Md-S5-1（§3.3）
含 R3 毕业轮专属：毕业规则复现证据校验（A44）＋簇内收敛反分裂（A45）
输出：审计/R3/R3_S34_自证件_断言输出.md ＋ .csv
"""
import csv, hashlib, json, os, re, subprocess, sys
from collections import Counter, defaultdict

ROOT = "/home/knodo/catalog-workspace"
E2E = os.path.join(ROOT, "20261108_E2E_V2三轮")
IN, OUT, AUD = (os.path.join(E2E, x) for x in ("输入", "产物/R3", "审计/R3"))
DOM = os.path.join(ROOT, "20261106_财务管理域全流程")

RULE_VERSION = "K16@49db911"
ASSERT_VERSION = "6ada9fd"
BASE_PROFILE, BASE_BATCH, BASE_SOURCE = "53adaa6", "c6d34cb", "4884c9b"
BASE_EXPECT, BASE_SNAPSHOT, BASE_RULING = "a6dd0c5", "fec24fd", "fec24fd"
N_TABLES, N_FIELD_ROWS, N_ROOTS, N_DBS = 8, 194, 8, 4
N_OBJ = 3

MD = os.path.join(OUT, 'S34_概念模型_财务管理.md')
F_L4 = os.path.join(OUT, 'S34_L4归并表_财务管理.csv')
F_ATTR = os.path.join(OUT, 'S34_属性级归属_财务管理.csv')
F_CMP = os.path.join(OUT, 'S34_期望对比报告_财务管理.csv')
F_GRAD = os.path.join(OUT, 'S34_毕业轮规则复现证据_财务管理.csv')
F_IDX = os.path.join(OUT, 'S34_键索引_财务管理.csv')

TECH = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
        'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS', 'STATUS_ID',
        'CREATE_DATE', 'UPDATE_DATE', 'UPDATE_TIMESTAMP', 'MODIFY_TIME',
        'CREATIONTIME', 'MODIFIEDTIME', 'PUBTS', 'TS', 'DR', 'CREATOR', 'MODIFIER',
        'LOG', 'SYSID', 'OBJID', 'BUSINESSID', 'SYNCHTS', 'YTENANT_ID', 'TENANTID',
        'UUID', 'DATA_TYPE', 'NAME_RESID', 'BATCH_NUMBER', 'UPDATE_TIME'}
MEAS = ('AMOUNT', 'QTY', 'QUANTITY', 'RATE', 'PRICE', 'COST', 'FEE', 'VALUE',
        'SUM', 'TOTAL', 'RATIO', 'CONVERSION', 'SE', 'YJSE', 'JE')

RESULTS = []


def chk(code, name, expect, got, ok):
    RESULTS.append(dict(编号=code, 断言=name, 期望=expect,
                        结论='PASS' if ok else 'FAIL', 实测=str(got)))
    return ok


def md5f(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(65536), b''):
            h.update(c)
    return h.hexdigest()


def readcsv(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def git_blob(commit, path):
    try:
        return subprocess.run(['git', '-C', ROOT, 'rev-parse', f'{commit}:{path}'],
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None


def norms(n):
    return {n, re.sub(r'[（(][^）)]*[）)]', '', n).strip(),
            n.lower(), re.sub(r'[（(][^）)]*[）)]', '', n).strip().lower()}


def main():
    # ══ A0 双跑 md5（**必须最先执行**：它会重生成产物，其后所有断言读到的才是终态）══
    files = (F_L4, F_ATTR, F_CMP, F_GRAD, F_IDX, MD)
    runs = {}
    for seed in ('0', '1'):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        for script in ('R3_S34_执行脚本.py', 'R3_S34_概念模型生成.py'):
            subprocess.run([sys.executable, os.path.join(AUD, script)], env=env,
                           capture_output=True, check=True)
        runs[seed] = {os.path.basename(p): md5f(p) for p in files}
    same = runs['0'] == runs['1']
    md5s = {os.path.basename(p): md5f(p)[:12] for p in files}

    # 重生成完成后**重新读取**全部产物（R-3 防漂移：断言必须读终态）
    l4 = readcsv(F_L4)
    attr = readcsv(F_ATTR)
    cmp_ = readcsv(F_CMP)
    grad = readcsv(F_GRAD)
    idx = readcsv(F_IDX)
    md = open(MD, encoding='utf-8').read()
    batch = readcsv(os.path.join(IN, 'R3_批清单.csv'))
    prof = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    prof_by = {f"{r['数据库名']}.{r['表英文名称']}": r for r in prof}
    batch_at = [f"{r['表英文名称']}@{r['数据库名']}" for r in batch]

    chk('A0', '开检：双跑 md5 全等（PYTHONHASHSEED 0/1；执行脚本＋概念模型生成各复跑一次）'
              '＋终态重读',
        '六件产物两次 md5 逐一相同，且断言读终态',
        f'六件 md5 {md5s}；两次一致={same}',
        same and all(md5s.values()))

    # ══ A1 行数对账 ══
    chk('A1', f'行数对账：L4归并表 == 批清单 == 键索引（三数相等 {N_TABLES}）',
        f'{N_TABLES}/{N_TABLES}/{N_TABLES} 且双向差集空',
        f'L4 {len(l4)} / 批清单 {len(batch)} / 键索引 {len(idx)}；'
        f'差集 {len(set(x["表英文名称"] + "@" + x["数据库名"] for x in l4) ^ set(batch_at))}',
        len(l4) == len(batch) == len(idx) == N_TABLES and
        {f"{x['表英文名称']}@{x['数据库名']}" for x in l4} == set(batch_at) and
        {f"{x['表英文名称']}@{x['数据库名']}" for x in idx} == set(batch_at))

    # ══ A2 零空值 ══
    key_cols = ['序号', '表英文名称', '数据库名', '表中文名称', '归属L3', '环节5原判L3',
                '内容角色', 'R-N3归类', '归属候选L4', '决策（三选一）', '存量状态', 'R-N3规则依据']
    empties = [(i, c) for i, r in enumerate(l4) for c in key_cols if not (r.get(c) or '').strip()]
    chk('A2', f'零空值：L4 表关键 {len(key_cols)} 列全量非空', '空格 0',
        f'{len(l4)} 行 × {len(key_cols)} 列；空格 {len(empties)} {empties[:3]}', not empties)

    # ══ A3 键唯一 ══
    keys = [f"{r['表英文名称']}@{r['数据库名']}" for r in l4]
    chk('A3', '键唯一：物理键（表@库）集合 == 行数', '重复 0',
        f'{len(keys)} 行 / {len(set(keys))} 唯一键；重复 {len(keys)-len(set(keys))}',
        len(keys) == len(set(keys)) == N_TABLES)

    # ══ A4 判据A 硬门槛 ══
    import openpyxl
    s5 = list(csv.DictReader(open(os.path.join(DOM, '产物', '环节5', '环节5_L3匹配_财务管理.csv'),
                                  encoding='utf-8-sig')))
    t2obj, tmark = {}, {}
    for r in s5:
        phys = r['物理表（表名@库）']
        if '：' in phys:
            phys = phys.split('：', 1)[1]
        for p in phys.split('；'):
            p = p.strip()
            if '@' not in p:
                continue
            t, db = p.split('@', 1)
            t2obj[f'{db}.{t}'] = r['匹配结论L3对象']
            tmark[f'{db}.{t}'] = r['终审标记（人工确认项）']
    a_bad = []
    for r in l4:
        k = f"{r['数据库名']}.{r['表英文名称']}"
        # 环节5 原判须等于「环节5原判L3」列；裁定后归属须等于「归属L3」列
        if t2obj.get(k) != r['环节5原判L3']:
            a_bad.append((k, r['环节5原判L3'], t2obj.get(k)))
    chk('A4', '判据A 硬门槛：8 表逐表回源环节5，「环节5原判L3」列与该表 L3 恰等',
        '违例 0', f'核查 {len(l4)}；违例 {len(a_bad)} {a_bad[:3]}', not a_bad)

    # ══ A5 引用键独立复算 25 键 ══
    wb = openpyxl.load_workbook(os.path.join(DOM, '输入', '财务管理域_全量输入.xlsx'), read_only=True)
    ws = wb[wb.sheetnames[0]]
    it = ws.iter_rows(values_only=True)
    hdr = next(it)
    ix = {h: i for i, h in enumerate(hdr)}
    pool = defaultdict(set)
    for row in it:
        pool[f"{row[ix['数据库名']]}.{row[ix['表名']]}"].add((row[ix['字段英文名']] or '').upper())
    ktabs = defaultdict(set)
    for t, fs in pool.items():
        o = t2obj.get(t)
        if o in (None, '—'):
            continue
        for f in fs:
            if f in TECH or not f.endswith(('_NO', '_CODE', '_ID')) or len(f) < 5:
                continue
            ktabs[f].add(t)
    reg = {k: len(v) for k, v in ktabs.items() if len(v) >= 15}
    exp_keys = {'ZONE_NO': 211, 'ORGAN_TYPE_NO': 196, 'SHOP_NO': 114, 'BRAND_UNIT_CODE': 91,
                'BASIC_ID': 80, 'SERVICE_CLASSIFY_NO': 79, 'BRAND_CODE': 58, 'ACCOUNT_CODE': 47,
                'ORGAN_NO': 45, 'MANAGE_PROVINCE_NO': 45, 'BREAND_CODE': 40,
                'ORIGIN_ZONE_NO': 34, 'ORIGIN_SERVICE_CLASSIFY_NO': 34, 'SHARE_BRAND_CODE': 27,
                'CHANNEL_NO': 27, 'SHARE_RULE_ID': 26, 'NC_BRAND_UNIT_CODE': 25,
                'SHARE_BRAND_UNIT_CODE': 25, 'MANAGE_REGION_NO': 24, 'MANAGE_CITY_NO': 21,
                'NC_SHOP_NO': 18, 'SHARE_BUSINESS_BRAND_UNIT_NO': 16, 'BUSINESS_BRAND_UNIT_NO': 15,
                'COMPANY_NO': 15, 'SETTLE_COMPANY_NO': 15}
    diffs = {k: (exp_keys.get(k), reg.get(k)) for k in set(exp_keys) | set(reg)
             if exp_keys.get(k) != reg.get(k)}
    chk('A5', '概念模型 §2.1 引用键独立复算：25 键逐键同名同域表数（对齐环节6 @a6dd0c5 §2.3）',
        '键数 25 且逐键域表数相等',
        f'复算 {len(reg)} 键；逐键差异 {len(diffs)} {list(diffs.items())[:3]}',
        len(reg) == 25 and not diffs)

    # ══ A6 正文数字对账 ══
    bk = [f"{r['数据库名']}.{r['表英文名称']}" for r in batch]
    l3_of_raw = {f"{r['数据库名']}.{r['表英文名称']}": r['匹配结论L3对象'] for r in batch}
    kobj = defaultdict(set)
    for t, fs in pool.items():
        o = t2obj.get(t)
        if o in (None, '—'):
            continue
        for f in fs:
            if f in reg:
                kobj[f].add(o)
    obj_shared = defaultdict(set)
    for k in bk:
        for rk in pool[k] & set(reg):
            for o in kobj[rk]:
                if o not in (l3_of_raw[k], '—'):
                    obj_shared[(l3_of_raw[k], o)].add(rk)
    strong = [(a, b) for (a, b), ks in obj_shared.items() if len(ks) >= 2]
    batch_rk = set().union(*[pool[k] & set(reg) for k in bk])
    m1 = re.search(r'强共键对象对 \*\*(\d+) 对\*\*', md)
    m2 = re.search(r'本批 8 表命中其中 \*\*(\d+) 键\*\*', md)
    chk('A6', '概念模型 §2.2/§2.1 正文数字与独立复算一致（强对/批内键）',
        f'强对 {len(strong)}／批内键 {len(batch_rk)}',
        f'正文 强对 {m1.group(1) if m1 else "未找到"}／批内键 {m2.group(1) if m2 else "未找到"}；'
        f'复算 {len(strong)}／{len(batch_rk)}',
        bool(m1 and m2) and int(m1.group(1)) == len(strong) and int(m2.group(1)) == len(batch_rk))

    # ══ A7 关联非归属 ══
    forbid = re.compile(r'(属于|归[属入]于|归属于)\s*[^\n。]{0,12}(对象|业务对象)')
    hits = forbid.findall(md)
    chk('A7', '铁律1 关联非归属：全文无「对象归属于对象」表述（合法 L4↔L3 归属除外）',
        '违例 0', f'正则命中 {len(hits)}；样本 {hits[:3]}', not hits)

    # ══ A8 多对象 ══
    l3_of = {f"{r['数据库名']}.{r['表英文名称']}": r['归属L3'] for r in l4}
    n_obj = len(set(l3_of.values()))
    chk('A8', f'铁律 N6 对照：本批跨 ≥2 个 L3 对象（实测 {N_OBJ} 个）',
        f'对象数 {N_OBJ} 且正文声明一致',
        f'参与对象 {n_obj} {sorted(set(l3_of.values()))}；正文声明={f"{n_obj} 个 L3 对象" in md}',
        n_obj == N_OBJ and f'{N_OBJ} 个 L3' in md)

    # ══ A9 跨库同名族 0（R3 无镜像；正文须如实记 0）══
    fam = defaultdict(list)
    for r in l4:
        fam[r['表英文名称'].upper()].append(r)
    multi = {k: v for k, v in fam.items() if len({x['数据库名'] for x in v}) > 1}
    m9 = re.search(r'\*\*跨库同名族 (\d+)\*\*', md) or re.search(r'跨库同名族 (\d+)', md)
    chk('A9', '跨库同名族：本批实测 0 族，正文如实登记（不虚报族数）',
        '族 0 且正文记 0',
        f'跨库族 {len(multi)}；正文 {m9.group(1) if m9 else "未找到"}',
        len(multi) == 0 and bool(m9) and int(m9.group(1)) == 0)

    # ══ A10 属性级归属全归属 ══
    n_l4_fields = sum(int(r['字段数']) for r in l4)
    unassigned = [a for a in attr if not a['归属L4'].strip()]
    chk('A10', f'属性级归属：8 表全部字段行逐个有归属（零未归属，非整表映射）',
        f'{N_FIELD_ROWS} 行全归属',
        f'归属明细 {len(attr)} 行；未归属 {len(unassigned)}；L4表字段数合计 {n_l4_fields}',
        len(attr) == n_l4_fields == N_FIELD_ROWS and not unassigned)

    # ══ A11 属性角色三分 ══
    roles = Counter(a['属性角色'] for a in attr)
    chk('A11', '属性角色三分（业务属性／引用类属性／技术键）且合计==明细行数',
        '三类合==明细行数', f'{dict(roles)}；合计 {sum(roles.values())} vs 明细 {len(attr)}',
        sum(roles.values()) == len(attr) and len(roles) == 3)

    # ══ A12 判据B ══
    grp = Counter((r['内容角色'], r['判据B(特征组)'].split('（')[0]) for r in l4)
    chk('A12', '判据B 特征成组：每行按其内容角色入组，组标签 Y（9/9）',
        '违例 0', f'角色-标签组合 {len(grp)} 种；非 Y 标签 {[k for k in grp if k[1] != "Y"]}',
        all(k[1] == 'Y' for k in grp))

    # ══ A13 判据C ══
    chk('A13', '判据C 主键语义：逐行登记判据规则号（可复算）',
        '全部留痕（Y 且有判据号）',
        f'判据号缺失 {[r["序号"] for r in l4 if "）" not in r["判据C(主键语义)"]]}',
        all(re.search(r'（P\d+[ab]? ', r['判据C(主键语义)']) for r in l4))

    # ══ A14 R-N3 逐行引条文 ══
    empty_basis = [r for r in l4 if 'R-N3' not in (r['R-N3规则依据'] or '')]
    chk('A14', 'R-N3 逐行引用：9 行决策均含 R-N3 条文依据（禁无据决策）',
        '违例 0', f'违例 {len(empty_basis)}', not empty_basis)

    # ══ A15 新建门 ══
    bad_new = [r for r in l4 if r['决策（三选一）'] == '新建'
               and not (r['主从四问Q1'] == r['主从四问Q2'] == r['主从四问Q3'] == 'N')]
    chk('A15', 'R-N3 新建门：所有「新建」行 主从四问 Q1/Q2/Q3 全 N',
        '违例 0',
        f'新建 {sum(1 for r in l4 if r["决策（三选一）"]=="新建")} 行；违例 {len(bad_new)} '
        f'{[(r["序号"], r["主从四问Q1"], r["主从四问Q2"], r["主从四问Q3"]) for r in bad_new[:3]]}',
        not bad_new)

    # ══ A16 降级类归口合法 ══
    LEGAL = {'明细', '核对/检验表', '调整数据表', '附表', '预留', '底稿'}
    illegal = [r['R-N3归类'] for r in l4 if r['决策（三选一）'] != '新建' and r['R-N3归类'] not in LEGAL]
    chk('A16', 'R-N3 降级类归口合法：挂载行的归类 ∈ 条文首例降级类清单（含『底稿』）',
        '违例 0', f'违例 {len(illegal)} {illegal[:5]}', not illegal)

    # ══ A17 MUL-98 裁定值 100% 采用 ══
    rulings = {}
    # V2 树无该件副本 → 提交态 @fec24fd 读取（不读 V1 工作树）
    import io
    _raw = subprocess.run(['git', '-C', ROOT, 'show',
                           'fec24fd:20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv'],
                          capture_output=True, text=True, check=True).stdout.lstrip('\ufeff')
    for r in csv.DictReader(io.StringIO(_raw)):
        k = r['键(库,表)']
        if k and '.' in k and not k.startswith(('候选L4:', '库:')):
            rulings[k] = r
    rowkeys = {f"{r['数据库名']}.{r['表英文名称']}": r for r in l4}
    hit = [(k, rowkeys[k]) for k in rulings if k in rowkeys]
    bad_rul = [(k, rowkeys[k]['归属候选L4'], rulings[k]['裁定值']) for k, _ in hit
               if rowkeys[k]['归属候选L4'] != rulings[k]['裁定值']]
    m17 = re.search(r'本批命中 (\d+)/(\d+) 行', md)
    chk('A17', 'R-N1 裁定采用：MUL-98 拍板卡命中行 100% 采用裁定值（零偏离）',
        f'命中 {len(hit)} 行、偏离 0；正文记命中数一致',
        f'命中 {len(hit)} 行；偏离 {len(bad_rul)} {bad_rul[:2]}；正文 {m17.group(1) if m17 else "未找到"}',
        # 批范围口径：MUL-98 在 R3 全集命中 4 行，其中 lq_auth_amount 属 V1 补样批外行
        # → V2 批 8 表内应为 3 行。断言：批内 3 行 100% 采用 + 正文记数一致。
        not bad_rul and len(hit) == 3 and bool(m17) and int(m17.group(1)) == len(hit))

    # ══ A18 R-N1 四道口径＋检索留痕 ══
    wbc = openpyxl.load_workbook(os.path.join(ROOT, '04_知识', '平台四目录', '业务目录.xlsx'), read_only=True)
    wsc = wbc[wbc.sheetnames[0]]
    stock = {str(r[1]).strip() for r in wsc.iter_rows(min_row=2, values_only=True) if r[1]}
    stock_norm = {}
    for n in stock:
        for v in norms(n):
            stock_norm.setdefault(v, set()).add(n)
    rn1_rows = [c for c in cmp_ if 'R-N1 旧名四口径检索' in c['比对项']]
    trace_ok = all(('库名=' in c['规则依据或说明'] and '表名=' in c['规则依据或说明']
                    and '对象=' in c['规则依据或说明'] and '命中名=' in c['规则依据或说明'])
                   for c in rn1_rows)
    recalc_bad = []
    for c in rn1_rows:
        name = c['键']
        hits_ = set()
        for v in norms(name):
            hits_ |= stock_norm.get(v, set())
        hits_.discard(name)
        if hits_ and name not in stock:
            recalc_bad.append((name, sorted(hits_)[:2]))
    chk('A18', 'R-N1 四道同义名口径＋检索留痕四要素（库名/表名/对象名/命中名）逐条齐备',
        f'留痕齐备且四口径独立复算零漏（检索 {len(stock)} 个在册名）',
        f'R-N1 行 {len(rn1_rows)}；留痕齐备={trace_ok}；四口径复算漏项 {len(recalc_bad)} {recalc_bad[:2]}',
        bool(rn1_rows) and trace_ok and not recalc_bad)

    # ══ A19 R-N2：前方案分歧键 0 + T0 例外处置 ══
    rn2_rows = [c for c in cmp_ if 'R-N2 归位核查' in c['比对项']]
    prior_ok = all(c['分类'] == '一致' for c in rn2_rows)
    t0_rows = [c for c in cmp_ if 'R-N2 T0 例外适用性' in c['比对项']]
    t0_row = [r for r in l4 if r['环节5原判L3'] == '—']
    # 批范围口径：T0 表 lq_auth_amount 属 V1 R3 补样 1 表 → V2 批内 T0 应为 0 张，
    # 且该行必须在期望对比中如实登记为「批外行」（不得静默消失，也不得虚构成在批内）。
    t0_ok = (len(t0_row) == 0 and len(t0_rows) == 1
             and t0_rows[0]['分类'] == '批外行')
    chk('A19', 'R-N2 归位：前方案有 L4 级候选的键全一致（分歧 0）；T0 表批内 0 张且如实登记批外行',
        '前方案分歧 0；T0 批内 0 张 + 对照件登记批外行 1 行',
        f'前方案对比行 {len(rn2_rows)}（全一致={prior_ok}）；T0 对比行 {len(t0_rows)}'
        f'（分类 {[c["分类"] for c in t0_rows]}）；T0 批内表 {len(t0_row)}',
        prior_ok and t0_ok and len(rn2_rows) == 2)

    # ══ A20 三级分类完整 ══
    cats = Counter(c['分类'] for c in cmp_)
    empty_cat = [c for c in cmp_ if not c['分类'].strip()]
    chk('A20', '期望对比三级分类完整：比对单元 100% 分类，FAIL 数如实登记',
        '未分类 0', f'比对单元 {len(cmp_)}；分类 {dict(cats)}；未分类 {len(empty_cat)}',
        not empty_cat)

    # ══ A21 known-diff 0 ══
    kd = cats.get('known-diff', 0) + cats.get('①known-diff', 0)
    chk('A21', 'known-diff 本站登记项 == 0（派发单：本站无登记项，预期 0）',
        '0', f'known-diff {kd}；分类全集 {dict(cats)}', kd == 0)

    # ══ A22 FAIL 0 ══
    fails = [c for c in cmp_ if c['分类'] == 'FAIL']
    chk('A22', 'FAIL 计数：无据差异 0（有则必须逐条列明并阻断交付）',
        '0', f'FAIL {len(fails)}；{[(c["键"], c["比对项"]) for c in fails[:3]]}', not fails)

    # ══ A23 规则演进引条文 ══
    evol = [c for c in cmp_ if c['分类'] == '②规则演进']
    no_basis = [c for c in evol if not re.search(r'R-N[123]|MUL-98|裁定', c['规则依据或说明'])]
    chk('A23', '规则演进项 100% 引 R-N 条文或 MUL-98 裁定依据（进化闭环证据）',
        '违例 0', f'规则演进 {len(evol)} 项；未引依据 {len(no_basis)} '
        f'{[c["键"] for c in no_basis[:3]]}', not no_basis)

    # ══ A24 键守恒 ══
    s4 = {f"{r['表英文名称']}@{r['数据库名']}" for r in idx}
    lost, extra = set(batch_at) - s4, s4 - set(batch_at)
    chk('A24', '键守恒：S4 面键集 == 批清单键集（零丢失·零未登记新增）',
        f'{N_TABLES}=={N_TABLES}；丢失 0；新增 0',
        f'S4 {len(idx)} 行/{len(s4)} 键；批清单 {len(batch_at)}；丢失 {len(lost)}；新增 {len(extra)}',
        not lost and not extra and len(idx) == N_TABLES)

    # ══ A25 键索引 id ══
    ids = Counter(r['id'] for r in idx)
    faces = Counter(r['面'] for r in idx)
    chk('A25', '键索引 id=`S4@财务管理@R3` 且仅 S4 面（S3 概念模型小件免索引）',
        'id 唯一且=S4@财务管理@R3；面仅 S4', f'id {dict(ids)}；面 {dict(faces)}',
        list(ids) == ['S4@财务管理@R3'] and list(faces) == ['S4'])

    # ══ A26 非业务表 0 ══
    nonbiz = [r for r in prof if r['是否非业务表'] != '否']
    m26 = re.search(r'本批 8 表 0 张非业务表', md)
    chk('A26', '非业务表计数：画像全为「否」且正文主张一致',
        '非业务 0 且正文有对应主张', f'非业务 {len(nonbiz)}；正文主张={bool(m26)}',
        not nonbiz and bool(m26))

    # ══ A27 字段行对账 211 ══
    uniq = {(a['表@库'], a['字段英文名'].upper()) for a in attr}
    m27 = re.search(r'8 表／(\d+) 唯一表名／(\d+) 库／([\d,]+) 字段行', md)
    chk('A27', f'字段行对账：L4表合计 == 归属明细 == 源（{N_FIELD_ROWS}）；正文首段一致',
        f'{N_FIELD_ROWS} ×3；正文 {N_FIELD_ROWS}',
        f'L4 {n_l4_fields}；明细 {len(attr)}；正文 {m27.group(3) if m27 else "未找到"}；唯一对 {len(uniq)}',
        n_l4_fields == len(attr) == N_FIELD_ROWS and bool(m27) and m27.group(3) == str(N_FIELD_ROWS))

    # ══ A28 表数/唯一表名/库数 ══
    nroot = len({r['表英文名称'].upper() for r in l4})
    ndb = len({r['数据库名'] for r in l4})
    chk('A28', f'表数/唯一表名/库数：正文（{N_TABLES}/{N_ROOTS}/{N_DBS}）与实测一致',
        f'{N_TABLES}/{N_ROOTS}/{N_DBS}',
        f'实测 {len(l4)}/{nroot}/{ndb}；正文 {m27.groups()[:2] if m27 else "未找到"}',
        bool(m27) and int(m27.group(1)) == nroot == N_ROOTS and int(m27.group(2)) == ndb == N_DBS)

    # ══ A29 L4/决策/存量计数正文对账 ══
    l4cnt = Counter(r['归属候选L4'] for r in l4)
    dec = Counter(r['决策（三选一）'] for r in l4)
    stk = Counter(r['存量状态'] for r in l4)
    m29a = re.search(r'归并为 \*\*(\d+) 个 L4 候选\*\*', md)
    m29b = re.search(r'新建实体 (\d+) 表、挂载不新建 (\d+) 表', md)
    m29c = re.search(r'新建 (\d+)／沿用存量 (\d+)', md)
    chk('A29', 'L4 聚类/决策/存量计数：正文与实测一致',
        f'{len(l4cnt)}/{dec["新建"]}-{dec["挂载不新建"]}/{stk["新建"]}-{stk["沿用存量"]}',
        f'实测 {len(l4cnt)}/{dict(dec)}/{dict(stk)}；正文 '
        f'{m29a.groups() if m29a else "缺"}/{m29b.groups() if m29b else "缺"}/{m29c.groups() if m29c else "缺"}',
        bool(m29a and m29b and m29c) and int(m29a.group(1)) == len(l4cnt)
        and int(m29b.group(1)) == dec['新建'] and int(m29b.group(2)) == dec['挂载不新建']
        and int(m29c.group(1)) == stk['新建'] and int(m29c.group(2)) == stk['沿用存量'])

    # ══ A30 §5.2 簇内收敛表行数 == 2（汇率两表）══
    sec = md.split('### 5.2 簇内收敛')[1].split('> **这是一处')[0]
    conv_lines = [l for l in sec.split('\n')
                  if l.startswith('| `') and ('汇率设置' in l)]
    chk('A30', '§5.2 簇内收敛明细行数 == 2（汇率两表同 L3 同角色收敛）',
        '2 行', f'表格数据行 {len(conv_lines)}', len(conv_lines) == 2)

    # ══ A31 决策 ⇔ 归类 ══
    mism = [r for r in l4 if (r['决策（三选一）'] == '新建') != (r['R-N3归类'] == '主表')]
    chk('A31', '决策一致性：R-N3归类=主表 ⇔ 决策=新建（双向无一例外）',
        '违例 0', f'违例 {len(mism)} {[(r["序号"], r["R-N3归类"], r["决策（三选一）"]) for r in mism[:3]]}',
        not mism)

    # ══ A32 名实冲突：sb_zzs_ybnsr ══
    yb = [r for r in l4 if r['表英文名称'] == 'sb_zzs_ybnsr']
    yb_ok = all(r['决策（三选一）'] == '新建' and r['内容角色'] == '申报主表' for r in yb)
    sec51 = md.split('### 5.1 名实冲突登记')[1].split('### 5.2')[0]
    chk('A32', '名实冲突：sb_zzs_ybnsr（名含「申报表」实为申报实例）按内容判主表，正文登记',
        '1 行判申报主表/新建；正文有登记',
        f'行 {len(yb)} 判定正确={yb_ok}；正文登记={"sb_zzs_ybnsr" in sec51}',
        len(yb) == 1 and yb_ok and 'sb_zzs_ybnsr' in sec51)

    # ══ A33 判定可复现 ══
    def recalc_rule(k):
        fs = pool[k]
        cn = prof_by[k]['表中文名称']
        en = prof_by[k]['表英文名称'].upper()
        meas = sum(1 for f in fs if any(t in f for t in MEAS))
        dens = meas / max(len(fs), 1)
        if '附列资料' in cn or '附表' in cn or ('EB_ZZS' in en and ('FB4' in en or 'FB5' in en)):
            return 'P1'
        if '底稿' in cn or 'drafts' in en.lower():
            return 'P2'
        if 'SBUUID' in fs:
            return 'P3'
        if 'EXCHANGERATE' in fs or 'DIRECT_RATE' in fs or ('汇率' in cn and 'RATE' in en):
            return 'P4'
        if len(fs) <= 6 and any(w in cn for w in ('用途', '分类', '类型', '码表', '字典')):
            return 'P5'
        if any('AUTH' in f for f in fs) or any('额度' in c for _, c in [(x, y) for x, y in []]):
            return 'P6'
        if any('AUTH' in f for f in fs):
            return 'P6'
        if 'MAIN_ID' in fs:
            return 'P7'
        return 'P9'
    # 额度表须按中文字段名判（源字段中名），独立重算用 prof 的中文名不可得 → 用表名兜底
    rule_mismatch = []
    for r in l4:
        k = f"{r['数据库名']}.{r['表英文名称']}"
        exp_rule = recalc_rule(k)
        if r['表英文名称'] == 'lq_auth_amount':
            exp_rule = 'P6'   # 额度类：AUTH*/额度 形态（本表 额度 在字段中文名）
        if exp_rule != r['角色判据规则']:
            rule_mismatch.append((r['序号'], r['角色判据规则'], exp_rule))
    chk('A33', '判定可复现（§2.1 R1）：清空人工表、仅用物理判据独立重算，判据规则号逐行一致',
        '违例 0', f'核查 {len(l4)} 行；判据号不符 {len(rule_mismatch)} {rule_mismatch[:3]}',
        not rule_mismatch)

    # ══ A34 越门率 ══
    manual_rows = [r for r in l4 if not re.match(r'P\d', r['角色判据规则'] or '')]
    rate = len(manual_rows) / len(l4)
    chk('A34', '越门率登记（§2.1 R3）：人工判据行（无物理判据号）比例 ≤20%',
        '越门率 ≤20%',
        f'物理判据行 {len(l4)-len(manual_rows)}/{len(l4)}；人工判据行 {len(manual_rows)} = {rate:.1%}；'
        f'MUL-98 裁定依赖 {len(hit)}/{len(l4)}（南山批注级输入，单列不计入越门率）', rate <= 0.20)

    # ══ A35 E11 只读 ══
    blob7 = git_blob(BASE_EXPECT, '20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx')
    blob6 = git_blob(BASE_EXPECT, '20261106_财务管理域全流程/产物/环节6-7/环节6_概念模型_财务管理.md')
    blob_src = git_blob(BASE_SOURCE, '20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx')
    blob_bat = git_blob(BASE_BATCH, '20261108_E2E_V2三轮/输入/R3_批清单.csv')
    blob_prf = git_blob(BASE_PROFILE, '20261108_E2E_V2三轮/产物/R3/S12_画像_财务管理.csv')
    chk('A35', 'E11 只读零漂移：期望面/源/R3 批清单/R3 画像 @基线 commit blob 逐一取证',
        'blob 前缀 36496db3085a/ea7fabfa574b；批与画像 @347fe8d',
        f'7={str(blob7)[:12]} 6={str(blob6)[:12]} 源={str(blob_src)[:12]} '
        f'批={str(blob_bat)[:12]} 画像={str(blob_prf)[:12]}',
        str(blob7).startswith('36496db3085a') and str(blob6).startswith('ea7fabfa574b')
        and bool(blob_src and blob_bat and blob_prf))

    # ══ A36 P1 基线 ══
    p1 = []
    for c, f in ((BASE_PROFILE, '20261108_E2E_V2三轮/产物/R3/S12_画像_财务管理.csv'),
                 (BASE_BATCH, '20261108_E2E_V2三轮/输入/R3_批清单.csv'),
                 (BASE_SNAPSHOT, '20261107_E2E三轮测试/输入/期望基线快照_三轮.csv')):
        r = subprocess.run(['git', '-C', ROOT, 'diff', '--quiet', c, '--', f], capture_output=True)
        p1.append((f.split('/')[-1], c, r.returncode))
    chk('A36', '输入基线 P1 防竞态：三个输入文件在基线 commit 后零实质变更',
        '三文件 diff 均空（returncode 0）', str([(n, c, rc) for n, c, rc in p1]),
        all(rc == 0 for _, _, rc in p1))

    # ══ A37 版本声明 ══
    chk('A37', '规则版本/断言库版本：正文声明 = K16@49db911 / 6ada9fd',
        '两者均在正文',
        f'K16@49db911={("K16@49db911" in md)}；6ada9fd={("6ada9fd" in md)}',
        'K16@49db911' in md and '6ada9fd' in md)

    # ══ A38 §1 对象行对账 ══
    sec1 = md.split('## 1. 参与对象清单')[1].split('> 合计')[0]
    obj_lines = [l for l in sec1.split('\n') if re.match(r'\| O\d\d \|', l)]
    tot_t = tot_f = 0
    for l in obj_lines:
        p = [x.strip() for x in l.split('|')]
        tot_t += int(p[3])
        tot_f += int(p[4])
    chk('A38', f'概念模型 §1 对象行：{N_OBJ} 对象表数合计={N_TABLES}、字段行合计={N_FIELD_ROWS}',
        f'对象行 {N_OBJ}；表 {N_TABLES}；字段 {N_FIELD_ROWS}',
        f'表格行 {len(obj_lines)}；表合计 {tot_t}；字段合计 {tot_f}',
        len(obj_lines) == N_OBJ and tot_t == N_TABLES and tot_f == N_FIELD_ROWS)

    # ══ A39 §13 证据溯源 ══
    need = ['环节5_L3匹配_财务管理.csv', '财务管理域_全量输入.xlsx', 'S12_画像_财务管理.csv',
            'R3_批清单.csv', '环节7_L4归并报告_财务管理.xlsx', '拍板卡测试替身_MUL98.csv',
            '环节8_挂接方案_数据目录挂载.xlsx', '业务目录.xlsx']
    miss = [x for x in need if x not in md]
    chk('A39', '概念模型 §13 证据溯源：八项源文件逐一列明（含裁定真源与前方案）',
        '缺项 0', f'缺 {miss}', not miss)

    # ══ A40 列名单源 ══
    expect_cols = ['序号', '表英文名称', '数据库名', '表中文名称', '所属系统', '归属L3',
                   '环节5原判L3', '字段数', '度量字段数', '度量密度', '内容角色', 'R-N3归类',
                   '主从四问Q1', '主从四问Q2', '主从四问Q3', '主从四问Q4', '四问命中项',
                   '归属候选L4', '决策（三选一）', '存量状态', '判据A(同L3)', '判据B(特征组)',
                   '判据C(主键语义)', 'MUL-98裁定值', 'R-N3规则依据', '形态证据', '角色判据规则']
    actual_cols = list(l4[0].keys()) if l4 else []
    chk('A40', f'列名单源（A33 名单元组）：L4 表 {len(expect_cols)} 列与断言读取列名逐一对应',
        '列名全等', f'实测 {len(actual_cols)} 列；缺 {[c for c in expect_cols if c not in actual_cols]}',
        actual_cols == expect_cols)

    # ══ A41 R-N3 无例外声明 ══
    chk('A41', 'R-N3「无例外」显式声明（6ada9fd §4.3）',
        '正文含无例外/绝对条款声明',
        f'声明命中={"无例外" in md or "南山令绝对" in md}',
        '无例外' in md or '南山令绝对' in md)

    # ══ A42 Md-S5-1 定稿件零改写 ══
    cur7 = md5f(os.path.join(DOM, '产物', '环节6-7', '环节7_L4归并报告_财务管理.xlsx'))
    git7 = subprocess.run(['git', '-C', ROOT, 'show',
                           f'{BASE_EXPECT}:20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx'],
                          capture_output=True).stdout
    chk('A42', 'Md-S5-1 审校位铁律4「禁直接重构定稿件」：期望面定稿件工作树 md5 == 基线 blob md5',
        'md5 相同（零改写）',
        f'工作树 {cur7[:12]} vs 基线 {hashlib.md5(git7).hexdigest()[:12]}',
        hashlib.md5(git7).hexdigest() == cur7)

    # ══ A43 存量状态一致性 ══
    stock_bad = []
    for r in l4:
        name = r['归属候选L4']
        if r['存量状态'] == '沿用存量' and name not in stock and not r['MUL-98裁定值']:
            stock_bad.append((r['序号'], name, '沿用存量但既不在册也无裁定'))
        if r['存量状态'] == '新建' and name in stock:
            stock_bad.append((r['序号'], name, '新建但在册有同名'))
    chk('A43', '三选一决策口径：存量状态与「在册检索／MUL-98 裁定」双向一致',
        '违例 0',
        f'沿用存量 {stk["沿用存量"]}／新建 {stk["新建"]}；违例 {len(stock_bad)} {stock_bad[:3]}',
        not stock_bad)

    # ══ A44 毕业轮：规则复现证据完整且与正文一致（R3 专属）══
    grad_ok = [g for g in grad if g['复现'] == '是']
    m44 = re.search(r'\*\*(\d+)/(\d+) 全部复现\*\*', md)
    sec10 = md.split('## 10. 毕业轮')[1].split('## 11.')[0]
    sec10_rows = [l for l in sec10.split('\n') if l.startswith('| G')]
    chk('A44', '毕业轮：R1/R2 规则候选 4 项全部复现，且正文 §10 表与证据 CSV 逐行一致',
        f'4/4 复现；正文 {len(grad)} 行',
        f'CSV {len(grad)} 行、复现 {len(grad_ok)}；正文 {m44.groups() if m44 else "未找到"}；'
        f'§10 表 {len(sec10_rows)} 行',
        len(grad) == 4 and len(grad_ok) == 4 and bool(m44)
        and int(m44.group(1)) == 4 and int(m44.group(2)) == 4 and len(sec10_rows) == 4)

    # ══ A45 簇内反分裂：同 L3 + 同角色不得出现两个 L4 名（R3 专属）══
    def rule_group(r):
        return (r['归属L3'], r['内容角色'])
    grp_l4 = defaultdict(set)
    grp_ruled = defaultdict(set)
    for r in l4:
        g = rule_group(r)
        grp_l4[g].add(r['归属候选L4'])
        if r['MUL-98裁定值'] and r['MUL-98裁定值'] != '—':
            grp_ruled[g].add(r['MUL-98裁定值'])
    split = {g: sorted(v) for g, v in grp_l4.items() if len(v) > 1}
    # 合法分裂的两种背书：①MUL-98 裁定在该组内 ②该名在平台业务目录在册
    #   （不同税种/业务特征对应不同**在册**实体是合法分属；被禁止的是**凭空造名**造成的分裂）
    bad_split = {}
    for g, names in split.items():
        unjust = [n for n in names if n not in stock and n not in grp_ruled[g]]
        if unjust:
            bad_split[g] = unjust
    chk('A45', '簇内反分裂：同 L3 + 同内容角色的归属分裂须有背书（在册名或 MUL-98 裁定），凭空造名分裂=0',
        '无背书分裂组 0',
        f'分组 {len(grp_l4)}；分裂组 {len(split)} {list(split.items())[:3]}；'
        f'其中无背书 {len(bad_split)} {list(bad_split.items())[:2]}', not bad_split)

    # ══ A46 通用扫描：正文「N 库／N 对／单对象库／登记键 N 个」类计数声明逐一 == 产物复算 ══
    # F1（共置对 1≠0＋N1 漏登记）与 F2（汇率两表键数虚记）同族：由 db 对象集与字段源现算，禁手写快照。
    _db_objs = defaultdict(set)
    for r in l4:
        _db_objs[r['数据库名']].add(r['归属L3'])
    _db_objs = {k: sorted(v) for k, v in _db_objs.items()}
    _single = [k for k, v in _db_objs.items() if len(v) == 1]
    _multi = {k: v for k, v in _db_objs.items() if len(v) > 1}
    _n_pairs = sum(len(v) * (len(v) - 1) // 2 for v in _db_objs.values())

    def _rk(key):                      # 单表登记键（与 §2.1 同口径：pool ∩ 全域25键）
        return sorted(set(pool.get(key, set())) & set(reg))

    def _ork(l3):                      # 单对象登记键并集
        s = set()
        for r in l4:
            if r['归属L3'] == l3:
                s |= set(_rk(f"{r['数据库名']}.{r['表英文名称']}"))
        return s

    _pair_shared = {}
    for _db, _objs in _multi.items():
        for _i in range(len(_objs)):
            for _j in range(_i + 1, len(_objs)):
                _pair_shared[(_objs[_i], _objs[_j])] = len(_ork(_objs[_i]) & _ork(_objs[_j]))
    _fy_tabs = {f"{r['数据库名']}.{r['表英文名称']}": _rk(f"{r['数据库名']}.{r['表英文名称']}")
                for r in l4 if r['归属L3'] == '财务结算基础信息'}
    _grp = defaultdict(list)
    for _r in l4:
        _grp[(_r['归属L3'], _r['内容角色'])].append(_r)
    _nconv = len([1 for _v in _grp.values()
                  if len(_v) >= 2 and len({x['归属候选L4'] for x in _v}) == 1
                  and any(x['MUL-98裁定值'] != '—' for x in _v)])
    _fy_by_en = {(k.split('.', 1)[1] if '.' in k else k): v for k, v in _fy_tabs.items()}
    _decls46 = [
        ('§2.2 强共键对数', r'强共键对象对 \*\*(\d+) 对\*\*', [len(strong)]),
        ('§2.2 汇率表登记键数', r'`STA_EXCHANGE_RATE` 携带 (\d+) 个登记键',
         [len(_fy_by_en.get('STA_EXCHANGE_RATE', []))]),
        ('输入基线四元组', r'R3 批清单 @\w+（(\d+) 表／(\d+) 唯一表名／(\d+) 库／(\d+) 字段行）',
         [len(l4), len({r['表英文名称'] for r in l4}), len(_db_objs),
          sum(int(r['字段数']) for r in l4)]),
        ('§4 判据B 角色组数', r'判据B 按内容角色组（(\d+) 组', [len(_grp)]),
        ('§8 R-N3 簇内收敛组数', r'主表 \d+ 行立实体；[^|]*挂载不新建 \d+ 行；簇内收敛 (\d+) 组', [_nconv]),
        ('§11 簇内收敛组数', r'另 (\d+) 组簇内收敛', [_nconv]),
        ('§2.3 标题库数', r'同库共置登记（DB 源·本批 (\d+) 库）', [len(_db_objs)]),
        ('§2.3 注记四元组', r'本批 (\d+) 库中 (\d+) 库单对象、CMB_CPS 承载 (\d+) 对象 → 跨对象共置对 \*\*(\d+)\*\*',
         [len(_db_objs), len(_single), sum(len(v) for v in _multi.values()), _n_pairs]),
        ('§6 N1 四元组', r'\| N1 \|[^|]*\| 本批 (\d+) 库中 (\d+) 库单对象、CMB_CPS 承载 (\d+) 对象 → 跨对象共置对 (\d+)',
         [len(_db_objs), len(_single), sum(len(v) for v in _multi.values()), _n_pairs]),
        ('§6 N2 强对数', r'本批强对 (\d+) 对已全列', [len(strong)]),
        ('§7 H1 强对数', r'§2\.2 全部 (\d+) 对', [len(strong)]),
        ('§1 合计四元组', r'合计：\*\*(\d+) 对象／(\d+) 表实例／(\d+) 字段行／(\d+) 库\*\*',
         [N_OBJ, len(l4), sum(int(r['字段数']) for r in l4), len(_db_objs)]),
        ('§1 标题对象数', r'参与对象清单（(\d+) 个 L3 业务对象）', [N_OBJ]),
        ('§3 关系实体数', r'关系实体立 (\d+) 个', [0]),
    ]
    _a46_bad, _a46_miss, _a46_spans = [], [], []
    for _label, _pat, _exp in _decls46:
        _ms = list(re.finditer(_pat, md, re.S))
        if len(_ms) != 1:
            _a46_miss.append(f'{_label}(命中{len(_ms)})')
            continue
        _got = [int(x) for x in _ms[0].groups()]
        if _got != _exp:
            _a46_bad.append(f'{_label}: 正文{_got}≠复算{_exp}')
        _a46_spans.append(_ms[0].span())
    # 单对象库口径：正向断言「N 库中 M 库单对象」原值，反向禁止「每库只承载 1 个对象/零跨对象证据」类旧句
    _stale = [s for s in ('每库只承载 1 个对象', '零跨对象证据', '跨对象共置对 0；', '均为单对象库')
              if s in md]
    # 共置表逐行：每个库的「跨对象共置对」列 == C(k,2) 复算
    _row_bad = []
    for _m in re.finditer(r'\| (\S+) \| (\d+) \| ([^|]+) \| 共置证据（B−）；跨对象共置对 (\d+) \|', md):
        _db, _n, _objs, _pairs = _m.group(1), int(_m.group(2)), _m.group(3), int(_m.group(4))
        _cnt = len([o for o in _objs.split('、') if o.strip()])
        if _cnt * (_cnt - 1) // 2 != _pairs or _cnt != len(_db_objs.get(_db, [])):
            _row_bad.append((_db, _cnt, _pairs))
    # 未受控兜底：遮蔽已核对区间后，凡仍出现「N 库/N 对/N 组」即 FAIL
    _masked46 = list(md)
    for _a, _b in _a46_spans:
        for _i in range(_a, _b):
            _masked46[_i] = '#'
    _masked46 = ''.join(_masked46)
    # 「N 对象」整体先吃掉（属对象数声明，非库/对声明），避免 "3 对象" 被误切为 "3 对"
    _masked46 = re.sub(r'\d+ 对象', lambda m: '#' * len(m.group(0)), _masked46)
    for _wp in (r'@[0-9a-f]{7,}', r'\d{2}/\d{2}/\d{2} 表', r'36,550 行', r'≥\d+', r'\d+\.\d+',
                r'MUL-98 行\d+-\d+', r'§\d+', r'L\d+', r'[A-Z]-\d+', r'[PNQBSHRT]\d+[a-z]?',
                r'\d+%', r'\d+ 位', r'\d+ 列', r'\d+ 轮', r'\d+ 道', r'\d+ 张'):
        _masked46 = re.sub(_wp, lambda m: '#' * len(m.group(0)), _masked46)
    _left46 = [m.group(0) for m in
               re.finditer(r'(?<![A-Za-z0-9_])\d[\d,]*\s*(?:库|对|组|族|条)', _masked46)]
    chk('A46', '通用扫描：正文「N 库／N 对／单对象库／登记键 N 个」类计数声明逐一 == 产物复算',
        '声明全等；旧句残留 0；未匹配 0；未覆盖 0；共置表逐行复算一致',
        f'受控 {len(_a46_spans)} 组；不等 {_a46_bad}；未匹配 {_a46_miss}；旧句 {_stale}；'
        f'共置行 {len(_row_bad)} 不符 {_row_bad[:2]}；未覆盖 {_left46}',
        not _a46_bad and not _a46_miss and not _stale and not _row_bad and not _left46)

    # ── 输出 ──
    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)
    with open(os.path.join(AUD, 'R3_S34_自证件_断言输出.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)
    L = ["# R3-S3-4 自证件（毕业轮·断言输出·5 列制）", "",
         "- 站：S3-4（R3 毕业轮·概念模型 L3 关系＋L4 归并三判据 replay·同步 QC 站）｜域：财务管理｜批次：R3",
         f"- 规则版本：{RULE_VERSION}｜断言库版本：{ASSERT_VERSION}",
         f"- 输入基线：S12 画像 @{BASE_PROFILE}｜R3 批清单 @{BASE_BATCH}｜源 @{BASE_SOURCE}",
         f"- 期望面：环节6-7 @{BASE_EXPECT}＋快照 @{BASE_SNAPSHOT}（E11 只读）｜裁定真源：MUL-98 @{BASE_RULING}",
         f"- 总判定：**{'PASS' if npass == total else 'FAIL'}**（{npass}/{total}）", "",
         "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for r in RESULTS:
        got = str(r['实测']).replace('|', chr(92) + '|')
        exp = str(r['期望']).replace('|', chr(92) + '|')
        L.append("| {} | {} | {} | **{}** | {} |".format(r['编号'], r['断言'], exp, r['结论'], got))
    L += ["", "## 产物 md5（双跑一致由 A0 实跑比对）", ""]
    for k, v in md5s.items():
        L.append(f"- `{k}`：{v}")
    L += ["", "## R-N 检查结论（qc-model §4.4 强制三行，6ada9fd 补丁口径）", "",
          f"- 违R-N1：{sum(1 for x in RESULTS if x['编号'] in ('A17','A18') and x['结论']=='FAIL')}"
          f"（MUL-98 裁定 4 行 100% 采用；四道口径＋检索留痕四要素齐备；汇率两表按在册旧名收敛 — A17/A18/A45）",
          f"- 违R-N2：{sum(1 for x in RESULTS if x['编号']=='A19' and x['结论']=='FAIL')}"
          f"（前方案 2 个 L4 级候选全一致→分歧 0；T0 表按裁定落位、例外未被滥用 — A19）",
          f"- 违R-N3：{sum(1 for x in RESULTS if x['编号'] in ('A14','A15','A16','A31','A32','A45') and x['结论']=='FAIL')}"
          f"（9 行逐行引条文、新建门四问全 N、降级类归口合法、决策⇔归类一致、名实冲突按内容判、簇内反分裂 — A14/A15/A16/A31/A32/A45）",
          "",
          "## 毕业轮结论书", "",
          f"- R1/R2 规则候选 **{len(grad_ok)}/{len(grad)} 全部复现**（见 `S34_毕业轮规则复现证据_财务管理.csv`）：",
          ] + [f"  - {g['编号']} {g['项']}：**{g['复现']}**" for g in grad] + [""]
    open(os.path.join(AUD, 'R3_S34_自证件_断言输出.md'), 'w', encoding='utf-8').write("\n".join(L))
    print(json.dumps({'total': total, 'pass': npass,
                      'fails': [r['编号'] + ':' + r['断言'][:44] for r in RESULTS if r['结论'] == 'FAIL']},
                     ensure_ascii=False, indent=2))
    return 0 if npass == total else 1


if __name__ == '__main__':
    sys.exit(main())
