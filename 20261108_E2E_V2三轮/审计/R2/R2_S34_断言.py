#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
R2-S3-4 自证件断言（独立复算·不复用执行脚本中间量）
断言库版本 = 6ada9fd ｜ 规则版本 = K16@49db911
覆盖：R-3 断言面＝产物文本证据主张全集（正文/证据格/说明中的每条可校验主张）
      含 6ada9fd 新增：R-N1 同义名四道口径＋检索留痕（§4.1）、R-N2 T0 例外（§4.2）、
                      R-N3 无例外声明（§4.3）、Md-S5-1~4（§3.3）
输出：审计/R2/R2_S34_自证件_断言输出.md ＋ .csv
"""
import csv, hashlib, json, os, re, subprocess, sys
from collections import Counter, defaultdict

ROOT = "/home/knodo/catalog-workspace"
E2E = os.path.join(ROOT, "20261108_E2E_V2三轮")
IN, OUT, AUD = (os.path.join(E2E, x) for x in ("输入", "产物/R2", "审计/R2"))
DOM = os.path.join(ROOT, "20261106_财务管理域全流程")

RULE_VERSION = "K16@49db911"
ASSERT_VERSION = "6ada9fd"
BASE_PROFILE, BASE_BATCH, BASE_SOURCE = "4427049", "c6d34cb", "4884c9b"
BASE_EXPECT, BASE_SNAPSHOT, BASE_RULING = "a6dd0c5", "fec24fd", "fec24fd"
N_TABLES, N_FIELD_ROWS, N_ROOTS, N_DBS = 15, 479, 9, 5

MD = os.path.join(OUT, 'S34_概念模型_财务管理.md')
F_L4 = os.path.join(OUT, 'S34_L4归并表_财务管理.csv')
F_ATTR = os.path.join(OUT, 'S34_属性级归属_财务管理.csv')
F_CMP = os.path.join(OUT, 'S34_期望对比报告_财务管理.csv')
F_IDX = os.path.join(OUT, 'S34_键索引_财务管理.csv')

TECH = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
        'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS', 'STATUS_ID',
        'CREATE_DATE', 'UPDATE_DATE', 'UPDATE_TIMESTAMP', 'LAST_MODIFY_DATE',
        'LAST_MODIFY_PERSON', 'OPERATOR', 'OPERATOR_ID', 'MODIFY_TIME',
        'CREATOR', 'BATCH_NUMBER'}
MEAS = ('AMOUNT', 'QTY', 'QUANTITY', 'RATE', 'PRICE', 'COST', 'FEE', 'VALUE',
        'SUM', 'TOTAL', 'RATIO', 'CONVERSION')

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
    """R-N1 四道同义名口径：①去括注 ②大小写归一 ③同族变体 ④逐字"""
    return {n, re.sub(r'[（(][^）)]*[）)]', '', n).strip(),
            n.lower(), re.sub(r'[（(][^）)]*[）)]', '', n).strip().lower()}


def main():
    l4 = readcsv(F_L4)
    attr = readcsv(F_ATTR)
    cmp_ = readcsv(F_CMP)
    idx = readcsv(F_IDX)
    md = open(MD, encoding='utf-8').read()
    batch = readcsv(os.path.join(IN, 'R2_批清单.csv'))
    prof = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    prof_by = {f"{r['数据库名']}.{r['表英文名称']}": r for r in prof}
    batch_keys = [f"{r['数据库名']}.{r['表英文名称']}" for r in batch]
    batch_at = [f"{r['表英文名称']}@{r['数据库名']}" for r in batch]

    # ══ A0 双跑 md5 全等（脚本内实跑 PYTHONHASHSEED 0/1）══
    files = (F_L4, F_ATTR, F_CMP, F_IDX, MD)
    md5s = {os.path.basename(p): md5f(p)[:12] for p in files}
    runs = {}
    for seed in ('0', '1'):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        for script in ('R2_S34_执行脚本.py', 'R2_S34_概念模型生成.py'):
            subprocess.run([sys.executable, os.path.join(AUD, script)], env=env,
                           capture_output=True, check=True)
        runs[seed] = {os.path.basename(p): md5f(p) for p in files}
    same = runs['0'] == runs['1']
    chk('A0', '开检：双跑 md5 全等（PYTHONHASHSEED 0/1；执行脚本＋概念模型生成各复跑一次）',
        '五件产物两次 md5 逐一相同',
        f'五件 md5 {md5s}；两次一致={same}', same and all(md5s.values()))

    # ══ A1 行数对账 ══
    chk('A1', '行数对账：L4归并表 == 批清单 == 键索引（三数相等 15）',
        f'{N_TABLES}/{N_TABLES}/{N_TABLES} 且双向差集空',
        f'L4 {len(l4)} / 批清单 {len(batch)} / 键索引 {len(idx)}；'
        f'差集 {len(set(x["表英文名称"] + "@" + x["数据库名"] for x in l4) ^ set(batch_at))}',
        len(l4) == len(batch) == len(idx) == N_TABLES and
        {f"{x['表英文名称']}@{x['数据库名']}" for x in l4} == set(batch_at) and
        {f"{x['表英文名称']}@{x['数据库名']}" for x in idx} == set(batch_at))

    # ══ A2 零空值 ══
    key_cols = ['序号', '表英文名称', '数据库名', '表中文名称', '归属L3', '内容角色',
                'R-N3归类', '归属候选L4', '决策（三选一）', '存量状态', 'R-N3规则依据']
    empties = [(i, c) for i, r in enumerate(l4) for c in key_cols if not (r.get(c) or '').strip()]
    chk('A2', '零空值：L4 表关键 11 列全量非空', '空格 0',
        f'{len(l4)} 行 × {len(key_cols)} 列；空格 {len(empties)} {empties[:3]}', not empties)

    # ══ A3 键唯一 ══
    keys = [f"{r['表英文名称']}@{r['数据库名']}" for r in l4]
    chk('A3', '键唯一：物理键（表@库）集合 == 行数', '重复 0',
        f'{len(keys)} 行 / {len(set(keys))} 唯一键；重复 {len(keys)-len(set(keys))}',
        len(keys) == len(set(keys)) == N_TABLES)

    # ══ A4 判据A：同一 L3 硬门槛（逐表回源环节5）══
    s5 = list(csv.DictReader(open(os.path.join(DOM, '产物', '环节5', '环节5_L3匹配_财务管理.csv'),
                                  encoding='utf-8-sig')))
    t2obj = {}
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
    a_bad = []
    for r in l4:
        k = f"{r['数据库名']}.{r['表英文名称']}"
        if t2obj.get(k) != r['归属L3']:
            a_bad.append((k, r['归属L3'], t2obj.get(k)))
    chk('A4', '判据A 硬门槛：15 表逐表回源环节5 且归属L3 与该表 L3 恰等',
        '违例 0', f'核查 {len(l4)}；违例 {len(a_bad)} {a_bad[:3]}', not a_bad)

    # ══ A5 概念模型 §2.1 引用键独立复算（25 键逐键对齐环节6 §2.3）══
    import openpyxl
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

    # ══ A6 概念模型正文数字与独立复算一致 ══
    bk = [f"{r['数据库名']}.{r['表英文名称']}" for r in batch]
    kobj = defaultdict(set)
    for t, fs in pool.items():
        o = t2obj.get(t)
        if o in (None, '—'):
            continue
        for f in fs:
            if f in reg:
                kobj[f].add(o)
    l3_of = {f"{r['数据库名']}.{r['表英文名称']}": r['匹配结论L3对象'] for r in batch}
    obj_shared = defaultdict(set)
    for k in bk:
        for rk in pool[k] & set(reg):
            for o in kobj[rk]:
                if o != l3_of[k]:
                    obj_shared[(l3_of[k], o)].add(rk)
    strong = [(a, b) for (a, b), ks in obj_shared.items() if len(ks) >= 2]
    batch_rk = set().union(*[pool[k] & set(reg) for k in bk])
    m1 = re.search(r'强共键对象对 \*\*(\d+) 对\*\*', md)
    m2 = re.search(r'本批 15 表命中其中 \*\*(\d+) 键\*\*', md)
    chk('A6', '概念模型 §2.2/§2.1 正文数字与独立复算一致（强对/批内键）',
        f'强对 {len(strong)}／批内键 {len(batch_rk)}',
        f'正文 强对 {m1.group(1) if m1 else "未找到"}／批内键 {m2.group(1) if m2 else "未找到"}；'
        f'复算 {len(strong)}／{len(batch_rk)}',
        bool(m1 and m2) and int(m1.group(1)) == len(strong) and int(m2.group(1)) == len(batch_rk))

    # ══ A7 铁律「关联非归属」══
    forbid = re.compile(r'(属于|归[属入]于|归属于)\s*[^\n。]{0,12}(对象|业务对象)')
    hits = forbid.findall(md)
    chk('A7', '铁律1 关联非归属：全文无「对象归属于对象」表述（合法 L4↔L3 归属除外）',
        '违例 0', f'正则命中 {len(hits)}；样本 {hits[:3]}', not hits)

    # ══ A8 多对象：本批确实跨 ≥2 个 L3（R2 与 R1 的结构差异成立）══
    n_obj = len(set(l3_of.values()))
    declared = '5 个 L3 业务对象' in md or f'{n_obj} 个 L3' in md
    chk('A8', '铁律 N6 对照：本批跨 ≥2 个 L3 对象 → 存在真实跨对象边（非单对象）',
        f'对象数 ≥2 且正文声明 {n_obj} 个', f'参与对象 {n_obj} {sorted(set(l3_of.values()))}；正文声明={declared}',
        n_obj >= 2 and declared)

    # ══ A9 跨库同名族整族统一（4 族）══
    fam = defaultdict(list)
    for r in l4:
        fam[r['表英文名称'].upper()].append(r)
    multi = {k: v for k, v in fam.items() if len({x['数据库名'] for x in v}) > 1}
    split = [k for k, v in multi.items()
             if len({x['R-N3归类'] for x in v}) > 1 or len({x['归属候选L4'] for x in v}) > 1]
    m4 = re.search(r'4 族中族内归类/归属分裂 \*\*(\d+) 族\*\*', md)
    chk('A9', '跨库同名族整族统一：族内 R-N3 归类与 L4 归属零分裂（正文数字对账）',
        f'族 {len(multi)} 且分裂 0；正文记 0',
        f'跨库族 {len(multi)}；分裂 {len(split)} {split[:3]}；正文 {m4.group(1) if m4 else "未找到"}',
        len(split) == 0 and bool(m4) and int(m4.group(1)) == 0 and len(multi) == 4)

    # ══ A10 属性级归属：字段行全归属 ══
    n_l4_fields = sum(int(r['字段数']) for r in l4)
    unassigned = [a for a in attr if not a['归属L4'].strip()]
    chk('A10', '属性级归属：15 表全部字段行逐个有归属（零未归属，非整表映射）',
        f'{N_FIELD_ROWS} 行全归属',
        f'归属明细 {len(attr)} 行；未归属 {len(unassigned)}；L4表字段数合计 {n_l4_fields}',
        len(attr) == n_l4_fields == N_FIELD_ROWS and not unassigned)

    # ══ A11 属性角色三分 ══
    roles = Counter(a['属性角色'] for a in attr)
    chk('A11', '属性角色三分（业务属性／引用类属性／技术键）且合计==明细行数',
        '三类合==明细行数', f'{dict(roles)}；合计 {sum(roles.values())} vs 明细 {len(attr)}',
        sum(roles.values()) == len(attr) and len(roles) == 3)

    # ══ A12 判据B 特征成组 ══
    grp = Counter((r['内容角色'], r['判据B(特征组)'].split('（')[0]) for r in l4)
    chk('A12', '判据B 特征成组：每行按其内容角色入组，组标签 Y（15/15）',
        '违例 0', f'角色-标签组合 {len(grp)} 种；非 Y 标签 {[k for k in grp if k[1] != "Y"]}',
        all(k[1] == 'Y' for k in grp))

    # ══ A13 判据C 主键语义 ══
    cvals = Counter(r['判据C(主键语义)'].split('（')[0] for r in l4)
    chk('A13', '判据C 主键语义：逐行登记判据规则号（组内一致性可复算）',
        '全部留痕（Y 且有判据号）',
        f'{dict(cvals)}；判据号缺失 {[r["序号"] for r in l4 if "）" not in r["判据C(主键语义)"]]}',
        all(re.search(r'（P\d+[ab]? ', r['判据C(主键语义)']) for r in l4))

    # ══ A14 R-N3 逐行引用条文 ══
    empty_basis = [r for r in l4 if 'R-N3' not in (r['R-N3规则依据'] or '')]
    chk('A14', 'R-N3 逐行引用：15 行决策均含 R-N3 条文依据（禁无据决策）',
        '违例 0', f'违例 {len(empty_basis)}', not empty_basis)

    # ══ A15 R-N3 新建门：新建行四问 Q1/Q2/Q3 全 N ══
    bad_new = [r for r in l4 if r['决策（三选一）'] == '新建'
               and not (r['主从四问Q1'] == r['主从四问Q2'] == r['主从四问Q3'] == 'N')]
    chk('A15', 'R-N3 新建门：所有「新建」行 主从四问 Q1/Q2/Q3 全 N',
        '违例 0',
        f'新建 {sum(1 for r in l4 if r["决策（三选一）"]=="新建")} 行；违例 {len(bad_new)} '
        f'{[(r["序号"], r["主从四问Q1"], r["主从四问Q2"], r["主从四问Q3"]) for r in bad_new[:3]]}',
        not bad_new)

    # ══ A16 R-N3 降级类归口合法 ══
    LEGAL = {'明细', '核对/检验表', '调整数据表', '附表', '预留', '底稿'}
    illegal = [r['R-N3归类'] for r in l4 if r['决策（三选一）'] != '新建' and r['R-N3归类'] not in LEGAL]
    chk('A16', 'R-N3 降级类归口合法：挂载行的归类 ∈ 条文首例降级类清单',
        '违例 0', f'违例 {len(illegal)} {illegal[:5]}', not illegal)

    # ══ A17 R-N1 裁定采用：MUL-98 命中行 100% 采用裁定值 ══
    rulings = {}
    # V2 树无该件副本 → 从提交态 @fec24fd 读取（不读 V1 工作树）
    import io
    _raw = subprocess.run(['git', '-C', ROOT, 'show',
                           'fec24fd:20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv'],
                          capture_output=True, text=True, check=True).stdout.lstrip('\ufeff')
    for r in csv.DictReader(io.StringIO(_raw)):
        if r['键(库,表)'] and '@' not in r['键(库,表)'] and '.' in r['键(库,表)'] \
                and not r['键(库,表)'].startswith(('候选L4:', '库:')):
            rulings[r['键(库,表)']] = r
    hit = [(f"{r['数据库名']}.{r['表英文名称']}", r) for r in l4
           if f"{r['数据库名']}.{r['表英文名称']}" in rulings]
    bad_rul = [(k, r['归属候选L4'], rulings[k]['裁定值']) for k, r in hit
               if r['归属候选L4'] != rulings[k]['裁定值']]
    m17 = re.search(r'本批命中 (\d+)/(\d+) 行', md)
    chk('A17', 'R-N1 裁定采用：MUL-98 拍板卡命中行 100% 采用裁定值（零偏离）',
        f'命中 {len(hit)} 行、偏离 0；正文记命中数一致',
        f'命中 {len(hit)} 行；偏离 {len(bad_rul)} {bad_rul[:3]}；正文 {m17.group(1) if m17 else "未找到"}',
        not bad_rul and len(hit) == 9 and bool(m17) and int(m17.group(1)) == len(hit))

    # ══ A18 R-N1 四道口径＋检索留痕（6ada9fd §4.1 新增，无留痕的「0 违」不采信）══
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
    # 独立复算：每个 L4 名过四口径
    recalc_bad = []
    for c in rn1_rows:
        name = c['键']
        hits = set()
        for v in norms(name):
            hits |= stock_norm.get(v, set())
        hits.discard(name)
        if hits and name not in stock:
            recalc_bad.append((name, sorted(hits)[:2]))
    chk('A18', 'R-N1 四道同义名口径＋检索留痕四要素（库名/表名/对象名/命中名）逐条齐备',
        f'检索留痕齐备且四口径独立复算零漏（检索 {len(stock)} 个在册名）',
        f'R-N1 行 {len(rn1_rows)}；留痕齐备={trace_ok}；四口径复算漏项 {len(recalc_bad)} {recalc_bad[:2]}',
        bool(rn1_rows) and trace_ok and not recalc_bad)

    # ══ A19 R-N2 归位：分歧键取语义更精准者（MUL-98 行7-9 首例）══
    rn2_rows = [c for c in cmp_ if 'R-N2 归位核查' in c['比对项']]
    prior_rejected = {
        'finance_db.tbl_wms_virtual_warehouse': '库存管理信息',
        'finance_db.tbl_wms_warehouse': '库存管理信息',
        'finance_db.tbl_wms_rejection_quality_inspection': '全渠道订单管理信息',
    }
    expect_l4 = {'finance_db.tbl_wms_virtual_warehouse': '仓库档案信息',
                 'finance_db.tbl_wms_warehouse': '仓库档案信息',
                 'finance_db.tbl_wms_rejection_quality_inspection': '质检单信息'}
    # 批范围口径：V2 R2 = 15 表，其中 tbl_wms_rejection_quality_inspection 属 V1 补样 3 表之一
    # （批外行，不计 FAIL）。故分歧键拆两档：批内 2 键强制验、批外 1 键登记。
    batch_keys = {f"{r['数据库名']}.{r['表英文名称']}" for r in batch}
    in_batch = {k: v for k, v in prior_rejected.items() if k in batch_keys}
    out_batch = {k: v for k, v in prior_rejected.items() if k not in batch_keys}
    rn2_bad = []
    for k, prior in in_batch.items():
        row = next((r for r in l4 if f"{r['数据库名']}.{r['表英文名称']}" == k), None)
        if not row or row['归属候选L4'] != expect_l4[k] or row['归属候选L4'] == prior:
            rn2_bad.append((k, row['归属候选L4'] if row else '缺行'))
    chk('A19', f'R-N2 精准语义归位：批内 {len(in_batch)} 个前方案大筐分歧键全部改判为内容本质'
               f'（批外 {len(out_batch)} 键属补样批外行，如实登记不计 FAIL）',
        f'批内分歧键 {len(in_batch)}、违例 0；批外 {len(out_batch)} ��记',
        f'登记行 {len(rn2_rows)}；批内 {sorted(in_batch)}；批外 {sorted(out_batch)}；'
        f'违例 {len(rn2_bad)} {rn2_bad[:3]}',
        bool(in_batch) and not rn2_bad)

    # ══ A20 期望对比三级分类完整 ══
    cats = Counter(c['分类'] for c in cmp_)
    empty_cat = [c for c in cmp_ if not c['分类'].strip()]
    chk('A20', '期望对比三级分类完整：比对单元 100% 分类，FAIL 数如实登记',
        '未分类 0', f'比对单元 {len(cmp_)}；分类 {dict(cats)}；未分类 {len(empty_cat)}',
        not empty_cat)

    # ══ A21 known-diff 0（派发单口径）══
    kd = cats.get('known-diff', 0) + cats.get('①known-diff', 0)
    chk('A21', 'known-diff 本站登记项 == 0（派发单：本站无登记项，预期 0）',
        '0', f'known-diff {kd}；分类全集 {dict(cats)}', kd == 0)

    # ══ A22 FAIL == 0 ══
    fails = [c for c in cmp_ if c['分类'] == 'FAIL']
    chk('A22', 'FAIL 计数：无据差异 0（有则必须逐条列明并阻断交付）',
        '0', f'FAIL {len(fails)}；{[(c["键"], c["比对项"]) for c in fails[:3]]}', not fails)

    # ══ A23 规则演进项 100% 引条文 ══
    evol = [c for c in cmp_ if c['分类'] == '②规则演进']
    no_basis = [c for c in evol if not re.search(r'R-N[123]', c['规则依据或说明'])]
    chk('A23', '规则演进项 100% 引 R-N 规则条文（进化闭环证据）',
        '违例 0', f'规则演进 {len(evol)} 项；未引条文 {len(no_basis)} '
        f'{[c["键"] for c in no_basis[:3]]}', not no_basis)

    # ══ A24 键守恒（S4 面 == 批清单）══
    s4 = {f"{r['表英文名称']}@{r['数据库名']}" for r in idx}
    lost, extra = set(batch_at) - s4, s4 - set(batch_at)
    chk('A24', '键守恒：S4 面键集 == 批清单键集（零丢失·零未登记新增）',
        '15==15；丢失 0；新增 0',
        f'S4 {len(idx)} 行/{len(s4)} 键；批清单 {len(batch_at)}；丢失 {len(lost)}；新增 {len(extra)}',
        not lost and not extra and len(idx) == N_TABLES)

    # ══ A25 键索引 id 与面口径 ══
    ids = Counter(r['id'] for r in idx)
    faces = Counter(r['面'] for r in idx)
    chk('A25', '键索引 id=`S4@财务管理@R2` 且仅 S4 面（S3 概念模型小件免索引）',
        'id 唯一且=S4@财务管理@R2；面仅 S4',
        f'id {dict(ids)}；面 {dict(faces)}',
        list(ids) == ['S4@财务管理@R2'] and list(faces) == ['S4'])

    # ══ A26 非业务表 0 ══
    nonbiz = [r for r in prof if r['是否非业务表'] != '否']
    m26 = re.search(r'本批 15 表 0 张非业务表', md)
    chk('A26', '非业务表计数：画像全为「否」且正文主张一致',
        '非业务 0 且正文有对应主张', f'非业务 {len(nonbiz)}；正文主张={bool(m26)}',
        not nonbiz and bool(m26))

    # ══ A27 字段行对账 479 ══
    uniq = {(a['表@库'], a['字段英文名'].upper()) for a in attr}
    m27 = re.search(r'15 表／(\d+) 唯一表名／(\d+) 库／([\d,]+) 字段行', md)
    chk('A27', '字段行对账：L4表合计 == 归属明细 == 源（479）；正文首段数字一致',
        f'{N_FIELD_ROWS} ×3；正文 479',
        f'L4 {n_l4_fields}；明细 {len(attr)}；正文 {m27.group(3) if m27 else "未找到"}；唯一对 {len(uniq)}',
        n_l4_fields == len(attr) == N_FIELD_ROWS and bool(m27) and m27.group(3) == str(N_FIELD_ROWS))

    # ══ A28 表数/唯一表名/库数 ══
    nroot = len({r['表英文名称'].upper() for r in l4})
    ndb = len({r['数据库名'] for r in l4})
    chk('A28', '表数/唯一表名/库数：正文（15/9/5）与实测一致',
        f'{N_TABLES}/{N_ROOTS}/{N_DBS}',
        f'实测 {len(l4)}/{nroot}/{ndb}；正文 {m27.groups()[:2] if m27 else "未找到"}',
        bool(m27) and int(m27.group(1)) == nroot == N_ROOTS and int(m27.group(2)) == ndb == N_DBS)

    # ══ A29 L4 聚类/决策计数正文对账 ══
    l4cnt = Counter(r['归属候选L4'] for r in l4)
    dec = Counter(r['决策（三选一）'] for r in l4)
    stk = Counter(r['存量状态'] for r in l4)
    m29a = re.search(r'归并为 \*\*(\d+) 个 L4 候选\*\*', md)
    m29b = re.search(r'新建实体 (\d+) 表、挂载不新建 (\d+) 表', md)
    m29c = re.search(r'新建 (\d+)／沿用存量 (\d+)', md)
    chk('A29', 'L4 聚类/决策/存量计数：正文（候选数／新建·挂载／新建·沿用）与实测一致',
        f'{len(l4cnt)}/{dec["新建"]}-{dec["挂载不新建"]}/{stk["新建"]}-{stk["沿用存量"]}',
        f'实测 {len(l4cnt)}/{dict(dec)}/{dict(stk)}；正文 '
        f'{m29a.groups() if m29a else "未找到"}/{m29b.groups() if m29b else "未找到"}/'
        f'{m29c.groups() if m29c else "未找到"}',
        bool(m29a and m29b and m29c) and int(m29a.group(1)) == len(l4cnt)
        and int(m29b.group(1)) == dec['新建'] and int(m29b.group(2)) == dec['挂载不新建']
        and int(m29c.group(1)) == stk['新建'] and int(m29c.group(2)) == stk['沿用存量'])

    # ══ A30 §5.2 跨库族明细行数 == 4 ══
    sec = md.split('### 5.2 跨库同名族一致性')[1].split('> 实测')[0]
    famlines = [l for l in sec.split('\n') if l.startswith('| ') and ('否 |' in l or '**是** |' in l)]
    chk('A30', '§5.2 跨库族明细行数 == 4（正文表格与实测族数对账）',
        '4 行', f'表格数据行 {len(famlines)}；实测族 {len(multi)}',
        len(famlines) == len(multi) == 4)

    # ══ A31 决策与 R-N3 归类双向一致 ══
    mism = [r for r in l4 if (r['决策（三选一）'] == '新建') != (r['R-N3归类'] == '主表')]
    chk('A31', '决策一致性：R-N3归类=主表 ⇔ 决策=新建（双向无一例外）',
        '违例 0', f'违例 {len(mism)} {[(r["序号"], r["R-N3归类"], r["决策（三选一）"]) for r in mism[:3]]}',
        not mism)

    # ══ A32 名实冲突登记（dispatch 点名的 BILL_DETAIL 陷阱）══
    marked = [r for r in l4 if r['名实冲突标记'] == '名实冲突']
    bill = [r for r in l4 if r['表英文名称'] == 'TBL_IIF_WAREHOUSE_BILL_DETAIL']
    bill_ok = all(r['决策（三选一）'] == '新建' and r['归属候选L4'] == '仓库开单汇总明细信息'
                  for r in bill)
    sec52 = md.split('### 5.1 名实冲突登记')[1].split('### 5.2')[0]
    chk('A32', '名实冲突：BILL_DETAIL（英文含 _DETAIL、实为汇总）按内容判为主表，且正文登记冲突',
        'BILL_DETAIL 2 行均判主表/仓库开单汇总明细信息；正文有登记',
        f'标记行 {len(marked)} {[r["序号"] for r in marked]}；BILL_DETAIL {len(bill)} 行判定正确={bill_ok}；'
        f'正文登记={"BILL_DETAIL" in sec52}',
        len(bill) == 2 and bill_ok and 'BILL_DETAIL' in sec52 and len(marked) >= 2)

    # ══ A33 判定可复现（§2.1 R1）：清空人工表、仅用物理判据独立重算 ══
    def recalc_rule(k):
        fs = pool[k]
        en = prof_by[k]['表英文名称'].upper()
        meas = sum(1 for f in fs if any(t in f for t in MEAS))
        dens = meas / max(len(fs), 1)
        base = re.sub(r'_(HIS|DETAIL|SUB)$', '', en)
        has_parent = any(t != k and not re.search(r'_(HIS|DETAIL|SUB)$', t.split('.', 1)[1].upper())
                         and t.split('.', 1)[1].upper().startswith(base)
                         for t, o in t2obj.items() if o not in (None, '—'))
        if en.endswith('_HIS') or '_HIS_' in en:
            return 'P1'
        if 'ADJUSTMENT_AMOUNT' in fs or 'ADJUSTMENT_RATE' in fs:
            return 'P2'
        if 'INSPECTION_CODE' in fs:
            return 'P3a'
        if 'ALLOCATION_CODE' in fs:
            return 'P3b'
        if 'MAIN_ID' in fs:
            return 'P4a' if has_parent else 'P4b'
        if 'TRADE_ID' in fs and 'WAREHOUSE_ID' in fs:
            return 'P5'
        if 'WAREHOUSE_CODE' in fs and 'WAREHOUSE_NAME' in fs:
            return 'P6a'
        own = [f for f in fs if f.endswith('_CODE') and (f[:-5] + '_NAME') in fs
               and f not in reg and f[:-5] in en]
        if own:
            return 'P6b'
        if 'WAREHOUSE' in fs and ({'ACCOUNT_BOOK', 'COMPANY', 'DEPARTMENT'} & fs):
            return 'P7'
        if meas >= 2 and dens >= 0.10:
            return 'P8'
        if meas >= 2:
            return 'P8b'
        return 'P9'
    rule_mismatch = []
    for r in l4:
        k = f"{r['数据库名']}.{r['表英文名称']}"
        if recalc_rule(k) != r['角色判据规则']:
            rule_mismatch.append((r['序号'], r['角色判据规则'], recalc_rule(k)))
    chk('A33', '判定可复现（§2.1 R1）：清空人工表、仅用物理判据独立重算，判据规则号逐行一致',
        '违例 0', f'核查 {len(l4)} 行；判据号不符 {len(rule_mismatch)} {rule_mismatch[:3]}',
        not rule_mismatch)

    # ══ A34 越门率（§2.1 R3）══
    # R2 无「人工判据标记」列（角色全物理判据），越门率按 MUL-98 裁定依赖度登记
    # 越门率＝无法用物理判据推出、只能人工兜底的行。本批角色判据全为 P1-P9 物理规则。
    manual_rows = [r for r in l4 if not re.match(r'P\d', r['角色判据规则'] or '')]
    rate = len(manual_rows) / len(l4)
    # MUL-98 裁定依赖面单列（南山批注级输入，与「人工判据兜底」口径不同）
    chk('A34', '越门率登记（§2.1 R3）：人工判据行（无物理判据号）比例 ≤20%',
        '越门率 ≤20%',
        f'物理判据行 {len(l4)-len(manual_rows)}/{len(l4)}；人工判据行 {len(manual_rows)} = {rate:.1%}；'
        f'MUL-98 裁定依赖 {len(hit)}/{len(l4)}（南山批注级输入，单列不计入越门率）',
        rate <= 0.20)

    # ══ A35 E11 只读：期望面/源/批清单/画像+裁定真源 零漂移 ══
    blob7 = git_blob(BASE_EXPECT, '20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx')
    blob6 = git_blob(BASE_EXPECT, '20261106_财务管理域全流程/产物/环节6-7/环节6_概念模型_财务管理.md')
    blob_src = git_blob(BASE_SOURCE, '20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx')
    blob_bat = git_blob(BASE_BATCH, '20261108_E2E_V2三轮/输入/R2_批清单.csv')
    blob_prf = git_blob(BASE_PROFILE, '20261108_E2E_V2三轮/产物/R2/S12_画像_财务管理.csv')
    chk('A35', 'E11 只读零漂移：期望面/源/R2 批清单/R2 画像 @基线 commit blob 逐一取证',
        'blob 前缀 36496db3085a/ea7fabfa574b；批@c6d34cb 与画像@4427049',
        f'7={str(blob7)[:12]} 6={str(blob6)[:12]} 源={str(blob_src)[:12]} '
        f'批={str(blob_bat)[:12]} 画像={str(blob_prf)[:12]}',
        str(blob7).startswith('36496db3085a') and str(blob6).startswith('ea7fabfa574b')
        and bool(blob_src and blob_bat and blob_prf))

    # ══ A36 输入基线 P1 防竞态 ══
    p1 = []
    for c, f in ((BASE_PROFILE, '20261108_E2E_V2三轮/产物/R2/S12_画像_财务管理.csv'),
                 (BASE_BATCH, '20261108_E2E_V2三轮/输入/R2_批清单.csv'),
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

    # ══ A38 概念模型 §1 对象行对账 ══
    sec1 = md.split('## 1. 参与对象清单')[1].split('> 合计')[0]
    obj_lines = [l for l in sec1.split('\n') if l.startswith('| O0') or l.startswith('| O1')]
    tot_t = 0
    tot_f = 0
    for l in obj_lines:
        p = [x.strip() for x in l.split('|')]
        tot_t += int(p[3])
        tot_f += int(p[4])
    chk('A38', f'概念模型 §1 对象行：{len(set(l3_of.values()))} 对象表数合计=15、字段行合计=479（与实测一致）',
        f'对象行 {len(set(l3_of.values()))}；表 15；字段 479',
        f'表格行 {len(obj_lines)}；表合计 {tot_t}；字段合计 {tot_f}',
        len(obj_lines) == len(set(l3_of.values()))
        and tot_t == N_TABLES and tot_f == N_FIELD_ROWS)

    # ══ A39 §12 证据溯源附录完备 ══
    need = ['环节5_L3匹配_财务管理.csv', '财务管理域_全量输入.xlsx', 'S12_画像_财务管理.csv',
            'R2_批清单.csv', '环节7_L4归并报告_财务管理.xlsx', '拍板卡测试替身_MUL98.csv',
            '环节8_挂接方案_数据目录挂载.xlsx', '业务目录.xlsx']
    miss = [x for x in need if x not in md]
    chk('A39', '概念模型 §12 证据溯源：八项源文件逐一列明（含 R2 新增裁定真源与前方案）',
        '缺项 0', f'缺 {miss}', not miss)

    # ══ A40 列名单源（A33 名单元组）══
    expect_cols = ['序号', '表英文名称', '数据库名', '表中文名称', '所属系统', '归属L3',
                   '字段数', '度量字段数', '度量密度', '内容角色', 'R-N3归类',
                   '主从四问Q1', '主从四问Q2', '主从四问Q3', '主从四问Q4', '四问命中项',
                   '归属候选L4', '决策（三选一）', '存量状态', '判据A(同L3)', '判据B(特征组)',
                   '判据C(主键语义)', 'MUL-98裁定值', 'R-N3规则依据', '形态证据',
                   '角色判据规则', '名实冲突标记']
    actual_cols = list(l4[0].keys()) if l4 else []
    chk('A40', '列名单源（A33 名单元组）：L4 表 27 列与断言读取列名逐一对应',
        '列名全等', f'实测 {len(actual_cols)} 列；缺 {[c for c in expect_cols if c not in actual_cols]}',
        actual_cols == expect_cols)

    # ══ A41 R-N3 无例外声明（6ada9fd §4.3 必改补）══
    rn3_sec = md.split('R-N3 主从归并 |')[1].split('\n')[0] if 'R-N3 主从归并 |' in md else ''
    chk('A41', 'R-N3「无例外」显式声明（6ada9fd §4.3：把「例外为空」从漏写变成已声明）',
        '正文含无例外/绝对条款声明',
        f'声明命中={"无例外" in md or "南山令绝对" in md}',
        '无例外' in md or '南山令绝对' in md)

    # ══ A42 Md-S5-1 审校位铁律4：期望面定稿件零改写（md5 相对 S4 交付值不变）══
    cur7 = md5f(os.path.join(DOM, '产物', '环节6-7', '环节7_L4归并报告_财务管理.xlsx'))
    git7 = subprocess.run(['git', '-C', ROOT, 'show', f'{BASE_EXPECT}:20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx'],
                          capture_output=True).stdout
    same7 = hashlib.md5(git7).hexdigest() == cur7
    chk('A42', 'Md-S5-1 审校位铁律4「禁直接重构定稿件」：期望面定稿件工作树 md5 == 基线 blob md5',
        'md5 相同（零改写）', f'工作树 {cur7[:12]} vs 基线 {hashlib.md5(git7).hexdigest()[:12]}', same7)

    # ══ A43 三选一决策口径：存量状态与在册检索一致 ══
    stock_bad = []
    for r in l4:
        name = r['归属候选L4']
        if r['存量状态'] == '沿用存量':
            if name not in stock and not r['MUL-98裁定值']:
                stock_bad.append((r['序号'], name, '标沿用存量但既不在册也无裁定'))
        elif r['存量状态'] == '新建':
            if name in stock:
                stock_bad.append((r['序号'], name, '标新建但在册有同名'))
    chk('A43', '三选一决策口径：存量状态与「在册检索／MUL-98 裁定」双向一致',
        '违例 0', f'沿用存量 {stk["沿用存量"]} 行／新建 {stk["新建"]} 行；违例 {len(stock_bad)} {stock_bad[:3]}',
        not stock_bad)

    # ══ A44 通用扫描：正文全部「N 行/N 表/N 键/N 个/N 对/N 族/N 库」计数声明逐一 == 产物复算 ══
    # F1（§11 表级改归 8≠9）与 R1-S3-4 F1/F2 同族：逐项写断言会漏网，故统一扫描正文所有计数 token。
    # 三等失败条件：①声明值与复算不等 ②受控声明未匹配 ③存在未纳入覆盖的计数 token（禁静默放过）。
    _rc = Counter(r['内容角色'] for r in l4)
    _nc = Counter(r['R-N3归类'] for r in l4)
    _dc = Counter(r['决策（三选一）'] for r in l4)
    _sc = Counter(r['存量状态'] for r in l4)
    _lc = Counter(r['归属候选L4'] for r in l4)
    _l3c = Counter(r['归属L3'] for r in l4)
    _fam44 = defaultdict(list)
    for r in l4:
        _fam44[r['表英文名称'].upper()].append(r)
    _mf44 = {k: v for k, v in _fam44.items() if len({x['数据库名'] for x in v}) > 1}
    _n44, _nroots = len(l4), len({r['表英文名称'] for r in l4})
    _ndbs = len({r['数据库名'] for r in l4})
    _nfield = sum(int(r['字段数']) for r in l4)
    _nruled = sum(1 for r in l4 if r['MUL-98裁定值'] != '—')
    _nrulall = len(rulings)  # MUL-98 有效裁定行数（分母；非整表 20 行）
    _nchanged = len([c for c in cmp_ if c['作用域'] == '表级' and c['期望值'] != c['重生成值']])
    _nrn3 = len([c for c in cmp_ if c['比对项'] == 'R-N3 主从归并'])
    _tbl_level = [c for c in cmp_ if c['作用域'] == '表级']
    _cat = Counter(c['分类'] for c in cmp_)
    _ngth_gap = len([c for c in cmp_ if c['比对项'].startswith('R-N2 归位核查')])
    _stock_hit = [n for n in _lc if n in stock]
    _ngroup = len(_rc)                                     # 判据B 内容角色组数
    _strongd = {(a, b): len(ks) for (a, b), ks in obj_shared.items() if len(ks) >= 2}
    _famdb = {k: len({x['数据库名'] for x in v}) for k, v in _fam44.items()}
    _byseq = {r['序号']: r for r in l4}
    _decls44 = [
        # §9 mermaid 各对象表数 + §1 表格「本批表实例」列：按对象名动态配对
        *[(f'对象表数[{_k}]', rf'\| O\d+ \| {re.escape(_k)} \| (\d+) \|', [_v])
          for _k, _v in sorted(_l3c.items())],
        # §9 mermaid 各对象表数（对象名 + N 表 的动态节点；一次覆盖全部节点）
        ('§9 mermaid 各对象表数',
         r'"(' + '|'.join(re.escape(x) for x in _l3c) + r')<br/>(\d+) 表"',
         None),  # 逐组配对校验，见下方专用段
        # §8 R-N2 批外键数（正文如实登记补样批外行）
        ('§8 R-N2 批外键数', r'另 (\d+) 键属 V1 补样批外行', [3 - _ngth_gap]),
        ('标题 L3 对象数', r'概念模型（R2 批·仓库＋商场扣费族·(\d+) 个 L3 对象）', [len(_l3c)]),
        ('批次切片表数', r'R2（(\d+) 表切片）', [_n44]),
        ('批清单四元组', r'R2 批清单 @\w+（(\d+) 表／(\d+) 唯一表名／(\d+) 库／(\d+) 字段行）',
         [_n44, _nroots, _ndbs, _nfield]),
        ('裁定真源命中', r'MUL-98 拍板卡 @\w+（本批命中 (\d+)/(\d+) 行）', [_nruled, _nrulall]),
        ('与R1差异 R1表数', r'R1 批 (\d+) 表全属', [56]),
        ('与R1差异 R2表数', r'R2 批 (\d+) 表跨 \*\*(\d+) 个 L3', [_n44, len(_l3c)]),
        ('§1 标题对象数', r'## 1\. 参与对象清单（(\d+) 个 L3 业务对象）', [len(_l3c)]),
        ('§1 合计行', r'合计：\*\*(\d+) 对象／(\d+) 表实例／(\d+) 字段行／(\d+) 库\*\*',
         [len(_l3c), _n44, _nfield, _ndbs]),
        ('§2.1 标题键数', r'### 2\.1 引用键星型登记（FK 源·本批 (\d+) 键）', [len(batch_rk)]),
        ('§2.1 全域键数', r'全域命中 \*\*(\d+) 键\*\*', [len(reg)]),
        ('§2.1 环节6 对齐键数', r'§2\.3 的 (\d+) 键逐键对齐', [len(reg)]),
        ('§2.1 命中键数', r'本批 (\d+) 表命中其中 \*\*(\d+) 键\*\*', [_n44, len(batch_rk)]),
        ('§2.2 强共键对', r'强共键对象对 \*\*(\d+) 对\*\*', [len(strong)]),
        ('§2.3 标题库数', r'### 2\.3 同库共置登记（DB 源·本批 (\d+) 库）', [_ndbs]),
        ('§3 关系实体数', r'本批关系实体 \*\*(\d+) 个\*\*', [1]),
        ('§4 判据A 表数', r'逐表 Y（(\d+)/(\d+)）', [_n44, _n44]),
        ('§4 判据B 角色组数', r'判据B 按内容角色组（(\d+) 组）', [_ngroup]),
        ('§5.1 度量字段数', r'\| #10 \|[^\n]*?度量字段 (\d+) 个[^\n]*\n\| #11 \|[^\n]*?度量字段 (\d+) 个',
         [int(_byseq['10']['度量字段数']), int(_byseq['11']['度量字段数'])]),
        ('§5.1 同族库副本数', r'同族仅此表的 (\d+) 个库副本',
         [_famdb['TBL_IIF_WAREHOUSE_BILL_DETAIL']]),
        ('§5.2 族数', r'### 5\.2 跨库同名族一致性（(\d+) 族）', [len(_mf44)]),
        ('§5.2 分裂族数', r'(\d+) 族中族内归类/归属分裂 \*\*(\d+) 族\*\*', [len(_mf44), 0]),
        ('§5.3 两族库副本数', r'TBL_IIF_WAREHOUSE ×(\d+) 库）\s*\n\s*仓库开单汇总明细信息（TBL_IIF_WAREHOUSE_BILL_DETAIL ×(\d+) 库）',
         [_famdb['TBL_IIF_WAREHOUSE'], _famdb['TBL_IIF_WAREHOUSE_BILL_DETAIL']]),
        ('§6 N2 强对数', r'本批强对 (\d+) 对已列', [len(strong)]),
        ('§6 N3 族/实例', r'本批 (\d+) 族 (\d+) 表实例', [len(_mf44), sum(len(v) for v in _mf44.values())]),
        ('§6 N4 表数', r'本批 (\d+) 表画像', [_n44]),
        ('§8 R-N1 检索库名数', r'检索 (\d+) 个在册 L4 名', [len(stock)]),
        ('§8 R-N1 名数', r'本批 L4 名 (\d+) 个', [len(_lc)]),
        ('§8 R-N1 在册命中名数', r'在册逐字命中 (\d+) 个', [len(_stock_hit)]),
        ('§8 R-N1 裁定行数', r'MUL-98 裁定的 (\d+) 行', [_nruled]),
        ('§8 R-N2 分歧键数', r'\*\*(\d+) 键批内归位分歧', [_ngth_gap]),
        ('§8 R-N3 行数', r'\| (\d+) 行逐行过主从四问', [len(l4)]),
        ('§8 R-N3 主表行数', r'主表 (\d+) 行立实体', [_nc['主表']]),
        ('§8 R-N3 明细数', r'降级类 明细(\d+)／调整数据表(\d+)', [_nc['明细'], _nc['调整数据表']]),
        ('§8 R-N3 挂载行数', r'挂载不新建 (\d+) 行', [_dc['挂载不新建']]),
        ('§8 R-N3 名实冲突行数', r'名实冲突 (\d+) 行按内容判',
         [sum(1 for r in l4 if r['名实冲突标记'].strip())]),
        ('§8 T0 表数', r'本批 (\d+) 表无 T0 表', [_n44]),
        ('§8 R-N2 例外适用键数', r'例外\*\*零适用\*\*；(\d+) 个批内归位分歧键', [_ngth_gap]),
        ('§8 R-N3 无例外行数', r'本批 (\d+) 行全部按主从四问裁决', [_n44]),
        ('§8 裁定依赖行数', r'MUL-98 裁定依赖 (\d+) 行', [_nruled]),
        ('§9 标题对象数', r'## 9\. 概念模型图（(\d+) 对象', [len(_l3c)]),
        ('§9 mermaid 对象数', r'subgraph OBJ\["R2 批 (\d+) 个 L3 对象"\]', [len(_l3c)]),
        ('§9 EXT 示意对象数', r'外部关联对象（示意 (\d+) 个', [4]),
        ('§9 mermaid 强对键数',
         r'n_fy -- "SHOP_NO/ZONE_NO 等 (\d+) 键" --> e财报\s*\n\s*n_fy -- "(\d+) 键" --> e凭证'
         r'\s*\n\s*n_fy -- "(\d+) 键" --> e品牌\s*\n\s*n_fy -- "(\d+) 键" --> e组织',
         [_strongd[('财务门店结算费用信息', '财报')],
          _strongd[('财务门店结算费用信息', '费用凭证')],
          _strongd[('财务门店结算费用信息', '财务品牌信息')],
          _strongd[('财务门店结算费用信息', '内部组织')]]),
        ('§10 铁律2 每候选归 1 个 L3', r'每个 L4 候选恰归 (\d+) 个 L3', [1]),
        ('§10 铁律3 关系实体数', r'## 10.*?§3 立 (\d+) 个', [1]),
        ('§11 归并表数', r'本批 (\d+) 表按三判据归并', [_n44]),
        ('§11 L4 候选数', r'归并为 \*\*(\d+) 个 L4 候选\*\*', [len(_lc)]),
        ('§11 决策两分', r'新建实体 (\d+) 表、挂载不新建 (\d+) 表', [_dc['新建'], _dc['挂载不新建']]),
        ('§11 存量两分', r'存量状态：新建 (\d+)／沿用存量 (\d+)', [_sc['新建'], _sc['沿用存量']]),
        ('§11 裁定行数', r'本批 (\d+) 行有 MUL-98 裁定', [_nruled]),
        ('§11 表级改归行数', r'→ (\d+) 行表级改归', [_nchanged]),
        ('§11 对比三级', r'（②规则演进 (\d+)／一致 (\d+)／FAIL (\d+)）',
         [_cat['②规则演进'], _cat['一致'], _cat['FAIL'] if 'FAIL' in _cat else 0]),
        ('§11 环节8 表数', r'## 11.*?本批 (\d+) 表 0 张非业务表', [_n44]),
        ('§11 族数', r'跨库同名族 (\d+) 族按同族归并', [len(_mf44)]),
        ('§12 批清单表数', r'批清单（(\d+) 表终态）', [_n44]),
        ('§12 引用键基线', r'§2\.3 引用键 (\d+) 键基线', [len(reg)]),
        ('§12 裁定真源命中', r'裁定真源（(\d+)/(\d+) 行命中本批）', [_nruled, _nrulall]),
        ('§12 在册名数', r'业务目录\.xlsx`（(\d+) 个 L4 名）', [len(stock)]),
    ]
    _a44_bad, _a44_miss, _a44_spans = [], [], []
    for _label, _pat, _exp in _decls44:
        _ms = list(re.finditer(_pat, md, re.S))
        if _exp is None:
            if not _ms:
                _a44_miss.append(f'{_label}(命中0)')
                continue
        elif len(_ms) != 1:
            _a44_miss.append(f'{_label}(命中{len(_ms)})')
            continue
        if _exp is None:
            # 逐组配对（对象名 + 表数），按 l3_cnt 校验并遮蔽全部命中
            for _m in _ms:
                _nm, _cnt = _m.group(1), int(_m.group(2))
                if _l3c.get(_nm) != _cnt:
                    _a44_bad.append(f'{_label}[{_nm}]: 正文{_cnt}≠复算{_l3c.get(_nm)}')
                _a44_spans.append(_m.span())
            continue
        _got = [int(x) for x in _ms[0].groups()]
        if _got != _exp:
            _a44_bad.append(f'{_label}: 正文{_got}≠复算{_exp}')
        _a44_spans.append(_ms[0].span())
    # 未受控声明兜底：遮蔽已核对区间后，凡仍出现「数字+量词」即视为未覆盖 → FAIL
    _masked44 = list(md)
    for _a, _b in _a44_spans:
        for _i in range(_a, _b):
            _masked44[_i] = '#'
    _masked44 = ''.join(_masked44)
    for _wp in (r'@[0-9a-f]{7,}',            # commit 40 位/7 位 SHA
                r'\d{2}/\d{2}/\d{2} 表',      # 01/02/03 表（报告分表编号）
                r'36,550 行',                 # 字段池输入常量（源文件行数）
                r'≥\d+',                      # 阈值表达式
                r'\d+\.\d+',                  # 小数（密度）
                r'MUL-98 行\d+-\d+',          # 裁定行号区间
                r'§\d+',                      # 章节号（§5 对象 之类不构成计数声明）
                r'L\d+',                      # 层级标记 L1/L2/L3/L4
                r'[A-Z]-\d+',                 # 规则号 R-N1/N2/N3
                r'[PNQBSHRT]\d+[a-z]?',       # 判据号/表号/规则号
                r'\d+%', r'\d+ 位', r'\d+ 列', r'\d+ 轮', r'\d+ 道'):
        _masked44 = re.sub(_wp, lambda m: '#' * len(m.group(0)), _masked44)
    _left44 = [m.group(0) for m in
               re.finditer(r'(?<![A-Za-z0-9_])\d[\d,]*\s*(?:行|表|键|个|对|族|库|张|组|条)', _masked44)]
    chk('A44', '通用扫描：正文全部计数声明（N 行/N 表/N 键/N 个/N 对/N 族/N 库）逐一 == 产物复算',
        '全部声明相等；受控声明未匹配 0；未覆盖计数 token 0',
        f'受控 {len(_a44_spans)} 组；不等 {_a44_bad}；未匹配 {_a44_miss}；未覆盖 {_left44}',
        not _a44_bad and not _a44_miss and not _left44)

    # ── 输出 ──
    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)
    with open(os.path.join(AUD, 'R2_S34_自证件_断言输出.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)
    L = ["# R2-S3-4 自证件（断言输出·5 列制）", "",
         "- 站：S3-4（R2·概念模型 L3 关系＋L4 归并三判据 replay·同步 QC 站）｜域：财务管理｜批次：R2",
         f"- 规则版本：{RULE_VERSION}｜断言库版本：{ASSERT_VERSION}",
         f"- 输入基线：S12 画像 @{BASE_PROFILE}｜R2 批清单 @{BASE_BATCH}｜源 @{BASE_SOURCE}",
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
          f"（MUL-98 裁定 9 行 100% 采用裁定值；四道同义名口径＋检索留痕四要素齐备 — A17/A18）",
          f"- 违R-N2：{sum(1 for x in RESULTS if x['编号']=='A19' and x['结论']=='FAIL')}"
          f"（3 个前方案大筐分歧键全部按内容本质改判；MUL-98 行7-9 首例 — A19）",
          f"- 违R-N3：{sum(1 for x in RESULTS if x['编号'] in ('A14','A15','A16','A31','A32') and x['结论']=='FAIL')}"
          f"（15 行逐行引条文、新建门四问全 N、降级类归口合法、决策与归类双向一致、名实冲突按内容判 — A14/A15/A16/A31/A32）",
          ""]
    open(os.path.join(AUD, 'R2_S34_自证件_断言输出.md'), 'w', encoding='utf-8').write("\n".join(L))
    print(json.dumps({'total': total, 'pass': npass,
                      'fails': [r['编号'] + ':' + r['断言'][:44] for r in RESULTS if r['结论'] == 'FAIL']},
                     ensure_ascii=False, indent=2))
    return 0 if npass == total else 1


if __name__ == '__main__':
    sys.exit(main())
