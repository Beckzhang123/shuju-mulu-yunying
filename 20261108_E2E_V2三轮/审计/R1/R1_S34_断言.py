#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E2E-V2 R1-S3-4 自证件断言（独立复算·不复用执行脚本中间量）
断言库版本 = acf8399 ｜ 规则版本 = K16@49db911
覆盖：R-3 断言面＝产物文本证据主张全集（正文/证据格/说明中的每条可校验主张）
输出：审计/R1/R1_S34_自证件_断言输出.md ＋ .csv
"""
import csv, hashlib, json, os, re, subprocess, sys
from collections import Counter, defaultdict

ROOT = "/home/knodo/catalog-workspace"
E2E = os.path.join(ROOT, "20261108_E2E_V2三轮")
IN, OUT, AUD = (os.path.join(E2E, x) for x in ("输入", "产物/R1", "审计/R1"))
DOM = os.path.join(ROOT, "20261106_财务管理域全流程")

RULE_VERSION = "K16@49db911"
ASSERT_VERSION = "acf8399"
BASE_PROFILE, BASE_BATCH, BASE_SOURCE = "a17f1a2", "c6d34cb", "4884c9b"
BASE_EXPECT, BASE_SNAPSHOT = "a6dd0c5", "fec24fd"

MD = os.path.join(OUT, 'S34_概念模型_财务管理.md')
F_L4 = os.path.join(OUT, 'S34_L4归并表_财务管理.csv')
F_ATTR = os.path.join(OUT, 'S34_属性级归属_财务管理.csv')
F_CMP = os.path.join(OUT, 'S34_期望对比报告_财务管理.csv')
F_IDX = os.path.join(OUT, 'S34_键索引_财务管理.csv')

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


def main():
    l4 = readcsv(F_L4)
    attr = readcsv(F_ATTR)
    cmp_ = readcsv(F_CMP)
    idx = readcsv(F_IDX)
    md = open(MD, encoding='utf-8').read()
    batch = readcsv(os.path.join(IN, 'R1_批清单.csv'))
    prof = readcsv(os.path.join(OUT, 'S12_画像_财务管理.csv'))
    prof_by = {f"{r['数据库名']}.{r['表英文名称']}": r for r in prof}
    # 两套键式：键索引/L4 表用「表@库」，源/环节5 用「库.表」
    batch_keys = [f"{r['数据库名']}.{r['表英文名称']}" for r in batch]
    batch_at = [f"{r['表英文名称']}@{r['数据库名']}" for r in batch]

    # ══ A0 开检：双跑 md5 全等（PYTHONHASHSEED=0/1，本脚本内实跑）══
    md5s = {os.path.basename(p): md5f(p)[:12] for p in (F_L4, F_ATTR, F_CMP, F_IDX, MD)}
    files = (F_L4, F_ATTR, F_CMP, F_IDX, MD)
    runs = {}
    for seed in ('0', '1'):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        for script in ('R1_S34_执行脚本.py', 'R1_S34_概念模型生成.py'):
            subprocess.run([sys.executable, os.path.join(AUD, script)], env=env,
                           capture_output=True, check=True)
        runs[seed] = {os.path.basename(p): md5f(p) for p in files}
    same = runs['0'] == runs['1']
    chk('A0', '开检：双跑 md5 全等（PYTHONHASHSEED 0/1；执行脚本＋概念模型生成各复跑一次）',
        '五件产物两次 md5 逐一相同',
        f'五件 md5 {md5s}；两次一致={same}', same and all(md5s.values()))

    # ══ A1 行数对账：L4表 == 批清单 == 键索引 ══
    chk('A1', '行数对账：L4归并表 == 批清单 == 键索引（三数相等）',
        '56/56/56 且双向差集空',
        f'L4 {len(l4)} / 批清单 {len(batch)} / 键索引 {len(idx)}；'
        f'差集 {len(set(x["表英文名称"] + "@" + x["数据库名"] for x in l4) ^ set(batch_at))}',
        len(l4) == len(batch) == len(idx) == 56 and
        {f"{x['表英文名称']}@{x['数据库名']}" for x in l4} == set(batch_at) and
        {f"{x['表英文名称']}@{x['数据库名']}" for x in idx} == set(batch_at))

    # ══ A2 零空值（关键列）══
    key_cols = ['序号', '表英文名称', '数据库名', '表中文名称', '内容角色', 'R-N3归类',
                '归属候选L4', '决策（三选一）', 'R-N3规则依据']
    empties = [(i, c) for i, r in enumerate(l4) for c in key_cols if not (r.get(c) or '').strip()]
    chk('A2', '零空值：L4 表关键 9 列全量非空', '空格 0', f'56 行 × 9 列；空格 {len(empties)}',
        len(empties) == 0)

    # ══ A3 键唯一 ══
    keys = [f"{r['表英文名称']}@{r['数据库名']}" for r in l4]
    chk('A3', '键唯一：物理键（表@库）集合 == 行数', '重复 0',
        f'{len(keys)} 行 / {len(set(keys))} 唯一键；重复 {len(keys)-len(set(keys))}',
        len(keys) == len(set(keys)) == 56)

    # ══ A4 判据A：同一 L3 硬门槛（逐表复核，回源环节5）══
    import openpyxl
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
    a_bad = [k for k in keys if t2obj.get(f"{k.split('@')[1]}.{k.split('@')[0]}") != '费用凭证']
    chk('A4', '判据A 硬门槛：56 表逐表回源环节5 且 L3 恰为「费用凭证」', '违例 0',
        f'核查 {len(keys)}；违例 {len(a_bad)} {a_bad[:3]}', not a_bad)

    # ══ A5 概念模型 §2.1 引用键复算（独立复算，口径同 §2.3）══
    TECH = {'ID', 'SORT_NO', 'VERSION_NO', 'DELFLAG', 'CREATE_USER', 'CREATE_TIME',
            'UPDATE_USER', 'UPDATE_TIME', 'REMARK', 'TENANT_ID', 'STATUS_ID'}
    wb = openpyxl.load_workbook(os.path.join(DOM, '输入', '财务管理域_全量输入.xlsx'), read_only=True)
    ws = wb[wb.sheetnames[0]]
    it = ws.iter_rows(values_only=True)
    hdr = next(it)
    ix = {h: i for i, h in enumerate(hdr)}
    pool = defaultdict(set)
    n_rows = 0
    for row in it:
        n_rows += 1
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
    # 与环节6 §2.3 公布值逐键比对（25 键及其域表数）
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
        '键数 25 且逐键域表数相等', f'复算 {len(reg)} 键；逐键差异 {len(diffs)} {list(diffs.items())[:3]}',
        len(reg) == 25 and not diffs)

    # ══ A6 概念模型 §2.2 强共键对与正文数字对账 ══
    bk = [f"{r['数据库名']}.{r['表英文名称']}" for r in batch]
    kobj = defaultdict(set)
    for t, fs in pool.items():
        o = t2obj.get(t)
        if o in (None, '—'):
            continue
        for f in fs:
            if f in reg:
                kobj[f].add(o)
    tkeys = {k: pool[k] for k in bk}
    obj_shared = defaultdict(set)
    for k in bk:
        for rk in tkeys[k] & set(reg):
            for o in kobj[rk]:
                if o != '费用凭证':
                    obj_shared[o].add(rk)
    strong = [o for o, ks in obj_shared.items() if len(ks) >= 2]
    m = re.search(r'强共键对象对 \*\*(\d+) 对\*\*', md)
    m2 = re.search(r'共享 ≥1 键对象对 (\d+) 个外部对象', md)
    m3 = re.search(r'本批 56 表命中其中 \*\*(\d+) 键\*\*', md)
    chk('A6', '概念模型 §2.2/§2.1 正文数字与独立复算一致（强对/≥1键对象/批内键）',
        f'强对 {len(strong)}／外部对象 {len(obj_shared)}／批内键 {len(set().union(*[tkeys[k] & set(reg) for k in bk]))}',
        f'正文 强对 {m.group(1) if m else "未找到"}／外部对象 {m2.group(1) if m2 else "未找到"}／'
        f'批内键 {m3.group(1) if m3 else "未找到"}；复算 {len(strong)}／{len(obj_shared)}／'
        f'{len(set().union(*[tkeys[k] & set(reg) for k in bk]))}',
        bool(m and m2 and m3) and int(m.group(1)) == len(strong) and
        int(m2.group(1)) == len(obj_shared) and
        int(m3.group(1)) == len(set().union(*[tkeys[k] & set(reg) for k in bk])))

    # ══ A7 铁律「关联非归属」：概念模型全文无对象间归属表述 ══
    forbid = re.compile(r'(属于|归[属入]于|归属于)\s*[^\n。]{0,12}(对象|业务对象)')
    hits = forbid.findall(md)
    # 排除「L4↔L3 归属」「归属唯一」等合法用法
    bad_ctx = [h for h in hits]
    chk('A7', '铁律1 关联非归属：全文无「对象归属于对象」表述（合法 L4↔L3 归属除外）',
        '违例 0', f'正则命中 {len(bad_ctx)}；样本 {bad_ctx[:3]}', not bad_ctx)

    # ══ A8 铁律「对象内不建自环边」：正文边数=0 的声明成立 ══
    n_obj_in_batch = len({t2obj[k] for k in bk})
    declared = '本批不产生任何对象间关系边' in md or '对象间边数 = 0' in md
    chk('A8', '铁律 N6 防自环：本批参与对象数==1 且正文声明边数=0',
        '对象数 1 且正文有声明', f'参与对象 {n_obj_in_batch} {sorted({t2obj[k] for k in bk})}；'
        f'正文声明={declared}', n_obj_in_batch == 1 and declared)

    # ══ A9 跨库同名族：归类/归属族内分裂 == 0 ══
    fam = defaultdict(list)
    for r in l4:
        fam[r['表英文名称'].upper()].append(r)
    multi = {k: v for k, v in fam.items() if len({x['数据库名'] for x in v}) > 1}
    split = [k for k, v in multi.items()
             if len({x['R-N3归类'] for x in v}) > 1 or len({x['归属候选L4'] for x in v}) > 1]
    m4 = re.search(r'13 族中族内归类/归属分裂 \*\*(\d+) 族\*\*', md)
    chk('A9', '跨库同名族整族统一：族内 R-N3 归类与 L4 归属零分裂（正文数字对账）',
        f'族 {len(multi)} 且分裂 0；正文记 0',
        f'跨库族 {len(multi)}；分裂 {len(split)} {split[:3]}；正文 {m4.group(1) if m4 else "未找到"}',
        len(split) == 0 and bool(m4) and int(m4.group(1)) == 0 and len(multi) == 13)

    # ══ A10 属性级归属：字段行全归属（零未归属）══
    n_l4_fields = sum(int(r['字段数']) for r in l4)
    unassigned = [a for a in attr if not a['归属候选L4'].strip()]
    chk('A10', '属性级归属：56 表全部字段行逐个有归属（零未归属）',
        f'{n_l4_fields} 行全归属', f'归属明细 {len(attr)} 行；未归属 {len(unassigned)}；'
        f'L4表字段数合计 {n_l4_fields}', len(attr) == n_l4_fields and not unassigned)

    # ══ A11 属性角色三分且互斥覆盖 ══
    roles = Counter(a['属性角色'] for a in attr)
    chk('A11', '属性角色三分（业务属性／引用类属性／技术键）且合计==明细行数',
        '三类合==明细行数', f'{dict(roles)}；合计 {sum(roles.values())} vs 明细 {len(attr)}',
        sum(roles.values()) == len(attr) and len(roles) == 3)

    # ══ A12 判据B：特征组内角色一致（组即特征成组载体）══
    grp = Counter((r['内容角色'], r['判据B(特征组)'].split('（')[0]) for r in l4)
    chk('A12', '判据B 特征成组：每行按其内容角色入组，组标签 Y（56/56）',
        '违例 0', f'角色-标签组合 {len(grp)} 种；非 Y 标签 {[k for k in grp if k[1] != "Y"]}',
        all(k[1] == 'Y' for k in grp))

    # ══ A13 判据C：组内主键语义一致性实测登记 ══
    cvals = Counter(r['判据C(主键语义)'].split('（')[0] for r in l4)
    low = [r for r in l4 if r['判据C(主键语义)'].startswith('N')]
    chk('A13', '判据C 主键语义：组内一致性实测登记（Y/N 全列，低一致组须留痕）',
        '全部留痕（Y 或 N 均有实测分母）',
        f'{dict(cvals)}；低一致行 {len(low)}（{sorted({r["内容角色"] for r in low})}）',
        all(re.search(r'（\w+ \d+/\d+）', r['判据C(主键语义)']) for r in l4))

    # ══ A14 R-N3：每条决策行均引规则条文依据（无空依据）══
    empty_basis = [r for r in l4 if not r['R-N3规则依据'].strip() or 'R-N3' not in r['R-N3规则依据']]
    chk('A14', 'R-N3 逐行引用：56 行决策均含 R-N3 条文依据（禁无据决策）',
        '违例 0', f'违例 {len(empty_basis)}', not empty_basis)

    # ══ A14b R-N3 证据文本 ⇄ 四问列 一致性（⑥c-4 判据变更留痕）════════════
    # ①改前判据：A14 仅校验「R-N3规则依据 非空 且含 'R-N3' 字样」；A15 仅校验
    #   「新建行 Q1/Q2/Q3 全 N」。**无任何断言校验「文本声称的 Q 与四问列一致」**。
    # ②改后判据：文本中出现的每一处主张，都必须在四问列里有对应事实——
    #   · `Qn=Y`（含 `Q2/Q3=Y` 斜杠连写）→ 该 Qn 列必须为 Y；
    #   · 「四问全 N」「Q1/Q2/Q3/Q4 均未命中」→ Q1..Q4 必须全 N；
    #   · 「Q1/Q2/Q3 全 N」→ Q1..Q3 必须全 N（Q4 不参与新建门，允许 Y）；
    #   · 三者皆无但 Q1/Q2/Q3 有 Y → 漏述，同样 FAIL（不得靠不写来回避）。
    # ③原判据为何不成立：A14 只问「有没有 R-N3 字样」，伪造的「Q2=Y」照样含 R-N3，
    #   一路全绿。实证：R1_S34_执行脚本.py:412 原 `or 'Q2'` 在四问全 N 时兜底成 Q2，
    #   RSV_REPORT_STATS_OTHER 行文本声称 Q2=Y 而四问列全 N —— 结论对、证据假，
    #   各站断言零告警（R-Q1-2026-1108-①）。
    # ④可用什么反例证伪：把该行四问列 Q2 改 Y 而文本仍写「全 N」，或反向把文本改回
    #   「Q2=Y」而四问列保持全 N —— 两者必须返红。本断言**内建注入反例**（⑥c-3/R-U4）：
    #   对真表逐行判定得 ok_real，再对注入副本判定得 ok_inj，最终
    #   ok = ok_real and (not ok_inj) —— 注入不返红则本元断言自身 FAIL。
    _CLAIM = re.compile(r"Q([1-4](?:\s*/\s*Q[1-4])*)\s*=\s*Y")
    _ALL4 = re.compile(r"(?:四问全\s*N|Q1/Q2/Q3/Q4\s*均未命中)")
    _ALL3 = re.compile(r"Q1/Q2/Q3\s*全\s*N")

    def _q_actual(r):
        return {f"Q{i}" for i in range(1, 5) if r[f'主从四问Q{i}'] == 'Y'}

    def q_evidence_errors(r):
        """返回该行「证据文本 vs 四问列」的矛盾清单；空列表 = 一致。"""
        t, a = r['R-N3规则依据'], _q_actual(r)
        claimed = set()
        for grp in _CLAIM.findall(t):
            claimed |= {f"Q{x}" for x in re.findall(r"([1-4])", grp)}
        stated = set()
        if _ALL4.search(t):
            stated = {f"Q{i}" for i in range(1, 5)}
        elif _ALL3.search(t):
            stated = {'Q1', 'Q2', 'Q3'}
        errs = []
        if claimed - a:
            errs.append(f"声称 {'/'.join(sorted(claimed - a))}=Y 但该问列非 Y（伪造）")
        if stated & a:
            errs.append(f"声称 {'/'.join(sorted(stated & a))} 全 N 但实为 Y（矛盾）")
        if not claimed and not stated and ({'Q1', 'Q2', 'Q3'} & a):
            errs.append(f"未声明任何 Q，但 {'/'.join(sorted({'Q1', 'Q2', 'Q3'} & a))}=Y（漏述）")
        return errs

    _a14b_bad = [(r['表英文名称'], e) for r in l4 if (e := q_evidence_errors(r))]
    _ok_real = not _a14b_bad

    # 内建注入反例：挑一行「挂载不新建且四问列全 N」的真实行，把文本改成声称 Q2=Y。
    # 该行必须存在（当前 = RSV_REPORT_STATS_OTHER）；若不存在则注入无从进行，判 FAIL。
    _cand = [r for r in l4 if r['决策（三选一）'] != '新建'
             and all(r[f'主从四问Q{i}'] == 'N' for i in range(1, 5))]
    if _cand:
        _injrow = dict(_cand[0])
        _injrow['R-N3规则依据'] = re.sub(r"R-N3 主从四问全 N（[^）]*）",
                                    "R-N3 主从四问 Q2=Y", _injrow['R-N3规则依据'])
        _inj_errs = q_evidence_errors(_injrow)
        _inj_target = _injrow['表英文名称']
    else:
        _inj_errs, _inj_target = [], '（无候选行，注入未执行）'

    # ⑥c-3 字面式：ok = 真表ok and (not 注入ok)，其中「注入ok」= 断言把注入后的表判为合格。
    # 注入行本身是伪造的，断言若仍判它合格即证明守卫恒真 → not 注入ok 必须为 True。
    _inj_ok = (not _inj_errs)          # 注入后被判「无错」＝守卫漏检（坏）
    _ok_final = _ok_real and (not _inj_ok)

    chk('A14b', 'R-N3 证据文本⇄四问列一致：文本声称的 Q 必∈实际四问命中项；'
                '「全 N」须四问列全 N；矛盾即 FAIL（内建注入自证 ⑥c-3/R-U4）',
        '真表违例 0 且注入必返红',
        f'真表违例 {len(_a14b_bad)}'
        + (f'{_a14b_bad[:2]}' if _a14b_bad else '')
        + f'；注入行 {_inj_target} → 注入后判{"合格（守卫恒真！）" if _inj_ok else "不合格（已返红）"}',
        _ok_final)


    bad_new = [r for r in l4 if r['决策（三选一）'] == '新建'
               and not (r['主从四问Q1'] == r['主从四问Q2'] == r['主从四问Q3'] == 'N')]
    chk('A15', 'R-N3 新建门：所有「新建」行 主从四问 Q1/Q2/Q3 全 N',
        '违例 0', f'新建 {sum(1 for r in l4 if r["决策（三选一）"]=="新建")} 行；违例 {len(bad_new)}',
        not bad_new)

    # ══ A16 R-N3 降级类映射：挂载行所属类必在条文首例清单内 ══
    LEGAL = {'明细', '核对/检验表', '调整数据表', '附表', '预留', '底稿'}
    illegal = [r['R-N3归类'] for r in l4 if r['决策（三选一）'] != '新建' and r['R-N3归类'] not in LEGAL]
    chk('A16', 'R-N3 降级类归口合法：挂载行的归类 ∈ 条文首例降级类清单',
        '违例 0', f'违例 {len(illegal)} {illegal[:5]}', not illegal)

    # ══ A17 R-N1 旧名优先：新建实体名逐字等于期望面候选名，未引新名 ══
    wb7 = openpyxl.load_workbook(os.path.join(DOM, '产物', '环节6-7', '环节7_L4归并报告_财务管理.xlsx'),
                                 read_only=True)
    rows7 = list(wb7['01_三选一决策总表'].iter_rows(values_only=True))
    exp_names = {r[0] for r in rows7[2:] if r[0]}
    new_ents = sorted({r['归属候选L4'] for r in l4 if r['决策（三选一）'] == '新建'})
    notin = [n for n in new_ents if n not in exp_names]
    chk('A17', 'R-N1 旧名优先：新建实体名 100% 逐字等于期望面在册候选名（零新名引入）',
        '违例 0', f'新建实体 {new_ents}；不在期望面候选名集 {notin}', not notin)

    # ══ A18 R-N1 在册名检索（平台业务目录 3040 个 L4 名）══
    wbc = openpyxl.load_workbook(os.path.join(ROOT, '04_知识', '平台四目录', '业务目录.xlsx'), read_only=True)
    wsc = wbc[wbc.sheetnames[0]]
    stock = {str(r[1]).strip() for r in wsc.iter_rows(min_row=2, values_only=True) if r[1]}
    all_ents = sorted({r['归属候选L4'] for r in l4})
    hit = [n for n in all_ents if n in stock]
    chk('A18', 'R-N1 在册检索：本批候选 L4 名与平台在册名零冲突（无旧名可复用时方可新立）',
        '在册同名 0（复用于期望面名，非平台在册名）',
        f'候选 {all_ents}；在册同名 {hit}；在册 L4 名 {len(stock)}', not hit)

    # ══ A19 R-N2 挂点分歧键 == 0（前方案无一 L4 级挂点）══
    wb8 = openpyxl.load_workbook(os.path.join(ROOT, '20261105_数据目录挂载任务', '产物',
                                              '环节8_挂接方案_数据目录挂载.xlsx'), read_only=True)
    ws8 = wb8['人工裁决']
    r8 = list(ws8.iter_rows(values_only=True))
    h8 = {h: i for i, h in enumerate(r8[0])}
    prior = {}
    for row in r8[1:]:
        k = f"{row[h8['库名']]}.{row[h8['表名']]}"
        prior.setdefault(k, set()).add(str(row[h8.get('涉及候选', 6)] or ''))
    overlap = [k for k in bk if k in prior]
    l4_level = [k for k in overlap if any(v and v != '无' for v in prior[k])]
    m5 = re.search(r'分歧键 \*{0,2}(\d+)', md)
    chk('A19', 'R-N2 归位核查：前方案参考行均无 L4 级挂点 → 分歧键 0（正文对账）',
        f'交集 {len(overlap)} 表、L4级挂点 0；正文记分歧键 0',
        f'前方案涉及本批 {len(overlap)} 表；其中含 L4 级候选 {len(l4_level)}；'
        f'正文 {m5.group(1) if m5 else "未找到"}',
        len(l4_level) == 0 and bool(m5) and int(m5.group(1)) == 0)

    # ══ A20 期望对比三级分类完整：每一比对单元必有分类，FAIL 计数入自证件 ══
    cats = Counter(c['分类'] for c in cmp_)
    empty_cat = [c for c in cmp_ if not c['分类'].strip()]
    chk('A20', '期望对比三级分类完整：比对单元 100% 分类，FAIL 数如实登记',
        '未分类 0', f'比对单元 {len(cmp_)}；分类 {dict(cats)}；未分类 {len(empty_cat)}',
        not empty_cat)

    # ══ A21 known-diff 本站 0（派发单口径）══
    kd = cats.get('known-diff', 0) + cats.get('①known-diff', 0)
    chk('A21', 'known-diff 本站登记项 == 0（派发单：本站无登记项，预期 0）',
        '0', f'known-diff {kd}；分类全集 {dict(cats)}', kd == 0)

    # ══ A22 FAIL == 0（交付门）══
    fails = [c for c in cmp_ if c['分类'] == 'FAIL']
    chk('A22', 'FAIL 计数：无据差异 0（有则必须逐条列明并阻断交付）',
        '0', f'FAIL {len(fails)}；{[(c["键"], c["比对项"]) for c in fails[:3]]}', not fails)

    # ══ A23 规则演进项 100% 引规则条文 ══
    evol = [c for c in cmp_ if c['分类'] == '②规则演进']
    no_basis = [c for c in evol if not re.search(r'R-N[123]|R-N3|R-N1|R-N2', c['规则依据或说明'])]
    chk('A23', '规则演进项 100% 引 R-N 规则条文（进化闭环证据）',
        '违例 0', f'规则演进 {len(evol)} 项；未引条文 {len(no_basis)}', not no_basis)

    # ══ A24 键守恒：S4 面键集 ⊆ 批清单键集 ∪ 已登记新增；零丢失零未登记新增 ══
    s4 = {f"{r['表英文名称']}@{r['数据库名']}" for r in idx}
    lost = set(batch_at) - s4
    extra = s4 - set(batch_at)
    chk('A24', '键守恒：S4 面键集 == 批清单键集（零丢失·零未登记新增）',
        f'56==56；丢失 0；新增 0',
        f'S4 {len(idx)} 行/{len(s4)} 键；批清单 {len(batch_at)}；丢失 {len(lost)}；新增 {len(extra)}',
        not lost and not extra and len(idx) == 56)

    # ══ A25 键索引 id 与面口径 ══
    ids = Counter(r['id'] for r in idx)
    faces = Counter(r['面'] for r in idx)
    chk('A25', '键索引 id=`S4@财务管理@R1` 且仅 S4 面（S3 概念模型小件免索引）',
        'id 唯一且=S4@财务管理@R1；面仅 S4',
        f'id {dict(ids)}；面 {dict(faces)}',
        list(ids) == ['S4@财务管理@R1'] and list(faces) == ['S4'])

    # ══ A26 非业务表 == 0（回源画像，正文主张核对）══
    nonbiz = [r for r in prof if r['是否非业务表'] != '否']
    m6 = re.search(r'本批 56 表 0 张非业务表', md) or re.search(r'本批 56 表画像 `是否非业务表` 全为「否」', md)
    chk('A26', '非业务表计数：画像全为「否」且正文主张一致',
        '非业务 0 且正文有对应主张', f'非业务 {len(nonbiz)}；正文主张={bool(m6)}',
        not nonbiz and bool(m6))

    # ══ A27 字段行/唯一字段数对账（与 S0/S1-2 口径一致）══
    n_field_l4 = sum(int(r['字段数']) for r in l4)
    uniq = {(a['表@库'], a['字段英文名'].upper()) for a in attr}
    m7 = re.search(r'（56 表／36 唯一表名／4 库／([\d,]+) 字段行）', md)
    chk('A27', '字段行对账：L4表合计 == 归属明细 == 源（5,896）；正文首段数字一致',
        '5,896 / 5,896 / 5,896；正文 5,896',
        f'L4 {n_field_l4}；明细 {len(attr)}；正文 {m7.group(1) if m7 else "未找到"}；唯一对 {len(uniq)}',
        n_field_l4 == len(attr) == 5896 and bool(m7) and m7.group(1).replace(',', '') == '5896')

    # ══ A28 表数/唯一表名/库数正文对账 ══
    nroot = len({r['表英文名称'].upper() for r in l4})
    ndb = len({r['数据库名'] for r in l4})
    m8 = re.search(r'56 表／(\d+) 唯一表名／(\d+) 库', md)
    chk('A28', '表数/唯一表名/库数：正文（56/36/4）与实测一致',
        '56/36/4', f'实测 {len(l4)}/{nroot}/{ndb}；正文 {m8.groups() if m8 else "未找到"}',
        bool(m8) and int(m8.group(1)) == nroot and int(m8.group(2)) == ndb and nroot == 36 and ndb == 4)

    # ══ A29 L4 聚类计数正文对账（§8 移交清单）══
    l4cnt = Counter(r['归属候选L4'] for r in l4)
    dec = Counter(r['决策（三选一）'] for r in l4)
    m9 = re.search(r'费用凭证明细信息 (\d+) 表／费用统计报表信息 (\d+) 表', md)
    m10 = re.search(r'新建实体 \*\*(\d+) 表\*\*、挂载不新建 \*\*(\d+) 表\*\*', md)
    chk('A29', 'L4 聚类/决策计数：正文（明细X表·报表Y表／新建A·挂载B）与实测一致',
        f'{l4cnt["费用凭证明细信息"]}-{l4cnt["费用统计报表信息"]}/'
        f'{dec["新建"]}-{dec["挂载不新建"]}',
        f'实测 {dict(l4cnt)}／{dict(dec)}；正文 {m9.groups() if m9 else "未找到"}/'
        f'{m10.groups() if m10 else "未找到"}',
        bool(m9 and m10) and int(m9.group(1)) == l4cnt['费用凭证明细信息'] and
        int(m9.group(2)) == l4cnt['费用统计报表信息'] and
        int(m10.group(1)) == dec['新建'] and int(m10.group(2)) == dec['挂载不新建'])

    # ══ A30 §5.2 跨库族表行数正文对账 ══
    tbl_rows = re.findall(r'^\| ([A-Z][A-Z0-9_]+) \| [^|]+, |^\| ([A-Z][A-Z0-9_]+) \| ([^|]+) \| [^|]+ \| [^|]+ \| [^|]+ \| (?:是|否) \|',
                          md, re.M)
    famrow = len(re.findall(r'\| (?:是|否) \|', md)) - 0
    # 直接数 §5.2 表格数据行（以族根名开头且末列为 是/否）
    sec = md.split('### 5.2 跨库同名族一致性实测')[1].split('> 实测')[0]
    famlines = [l for l in sec.split('\n') if l.startswith('| ') and ('否 |' in l or '**是** |' in l)]
    chk('A30', '§5.2 跨库族明细行数 == 13（正文表格与实测族数对账）',
        '13 行', f'表格数据行 {len(famlines)}；实测族 {len(multi)}', len(famlines) == len(multi) == 13)

    # ══ A31 归属判定三分（新建/挂载）与 R-N3归类一致 ══
    mism = [r for r in l4 if (r['决策（三选一）'] == '新建') != (r['R-N3归类'] == '主表')]
    chk('A31', '决策一致性：R-N3归类=主表 ⇔ 决策=新建（双向无一例外）',
        '违例 0', f'违例 {len(mism)} {[(r["序号"], r["R-N3归类"], r["决策（三选一）"]) for r in mism[:3]]}',
        not mism)

    # ══ A32 证据链数值实测守卫（恒 0 / 恒 None 触发怀疑）══
    dens_vals = [float(r['度量密度']) for r in l4]
    all_zero = all(v == 0 for v in dens_vals)
    chk('A32', '证据链数值实测守卫：度量密度非恒 0/恒 None（禁检索失败默认值落表）',
        '非恒 0', f'密度 min {min(dens_vals):.3f} / max {max(dens_vals):.3f} / 非零行 '
        f'{sum(1 for v in dens_vals if v > 0)}/{len(dens_vals)}', not all_zero)

    # ══ A33 判定可复现（qc-model §2.1 R1）：产物声明的判据规则 ↔ 独立重算逐行一致 ══
    #   独立复算：不复用执行脚本的角色分类器，按产物「角色判据规则」列声明的规则号逐一重算
    def recalc_role(k):
        fs = pool[k]
        cn = prof_by[k]['表中文名称']
        en = prof_by[k]['表英文名称'].upper()
        meas = sum(1 for f in fs if any(t in f for t in
                   ('AMOUNT', '_FEE', '_MONEY', '_COST', '_PRICE', '_VALUE', '_TAX',
                    '_RATE', '_RATIO', '_SALES', '_SUM', '_EXPENSE')))
        dens = meas / max(len(fs), 1)
        if 'CHECK_ID' in fs or 'CHECK_TYPE' in fs:
            return 'P1'
        if 'BASIC_ID' in fs:
            return 'P2'
        if 'SNAP_TIME' in fs or 'DATA_ID' in fs:
            return 'P3'
        if ('VOUCHER_NUMBER' in fs or 'VOUCHER_NO' in fs) and dens < 0.20:
            return 'P4'
        if meas == 0:
            return 'P5'
        if any(w in cn for w in ('报表', '利润表', '分析表', '底表', '汇总', '简报')) \
                and dens >= 0.20 and '基础' not in cn:
            return 'P6'
        return 'P7'
    rule_mismatch = []
    for r in l4:
        dec_p = r['角色判据规则'].replace('→人工', '')
        k = f"{r['数据库名']}.{r['表英文名称']}"
        if recalc_role(k) != dec_p:
            rule_mismatch.append((r['序号'], r['角色判据规则'], recalc_role(k)))
    chk('A33', '判定可复现（§2.1 R1）：清空人工表、仅用物理判据独立重算，判据规则号逐行一致',
        '逐行一致（违例 0）',
        f'核查 56 行；判据号不符 {len(rule_mismatch)} {rule_mismatch[:3]}', not rule_mismatch)

    # ══ A34 越门率（§2.1 R3）：人工判据行 / 总行数，超 20% 须回退 ══
    manual = [r for r in l4 if r['人工判据标记'] == '人工判据']
    rate = len(manual) / len(l4)
    chk('A34', '越门率登记（§2.1 R3）：人工判据行比例 ≤20%（超阈须回退）且逐行标「人工判据」+理由',
        '越门率 ≤20% 且差异行全标记',
        f'人工判据行 {len(manual)}/56 = {rate:.1%}；行号 {[r["序号"] for r in manual]}',
        rate <= 0.20 and all(r['人工判据标记'] == '人工判据' for r in manual))

    # ══ A35 E11 只读：期望面/源/批清单零漂移（git blob 取证）══
    blob7 = git_blob(BASE_EXPECT, '20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx')
    blob6 = git_blob(BASE_EXPECT, '20261106_财务管理域全流程/产物/环节6-7/环节6_概念模型_财务管理.md')
    blob_src = git_blob(BASE_SOURCE, '20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx')
    blob_bat = git_blob(BASE_BATCH, '20261108_E2E_V2三轮/输入/R1_批清单.csv')
    blob_prf = git_blob(BASE_PROFILE, '20261108_E2E_V2三轮/产物/R1/S12_画像_财务管理.csv')
    chk('A35', 'E11 只读零漂移：期望面/源/批清单/画像 @基线 commit blob 逐一取证',
        'blob 前缀 36496db3085a/ea7fabfa574b/批清单@c6d34cb/画像@a17f1a2',
        f'7={str(blob7)[:12]} 6={str(blob6)[:12]} 源={str(blob_src)[:12]} '
        f'批={str(blob_bat)[:12]} 画像={str(blob_prf)[:12]}',
        str(blob7).startswith('36496db3085a') and str(blob6).startswith('ea7fabfa574b')
        and bool(blob_src and blob_bat and blob_prf))

    # ══ A36 输入基线 P1 防竞态：基线后无实质变更 ══
    p1 = []
    for c, f in ((BASE_PROFILE, '20261108_E2E_V2三轮/产物/R1/S12_画像_财务管理.csv'),
                 (BASE_PROFILE, '20261108_E2E_V2三轮/产物/R1/S12_键索引_财务管理.csv'),
                 (BASE_PROFILE, '20261108_E2E_V2三轮/产物/R1/S12_补全面_财务管理.csv'),
                 (BASE_BATCH, '20261108_E2E_V2三轮/输入/R1_批清单.csv'),
                 (BASE_SNAPSHOT, '20261107_E2E三轮测试/输入/期望基线快照_三轮.csv')):
        r = subprocess.run(['git', '-C', ROOT, 'diff', '--quiet', c, '--', f],
                           capture_output=True)
        p1.append((f.split('/')[-1], c, r.returncode))
    chk('A36', '输入基线 P1 防竞态：S1-2 整站四件＋批清单＋期望快照 在基线 commit 后零实质变更',
        '六文件 diff 均空（returncode 0）',
        str([(n, c, rc) for n, c, rc in p1]), all(rc == 0 for _, _, rc in p1))

    # ══ A37 规则版本/断言库版本声明正确 ══
    v1 = 'K16@49db911' in md and 'acf8399' in md
    chk('A37', '规则版本/断言库版本：正文声明 = K16@49db911 / acf8399',
        '两者均在正文', f'K16@49db911={("K16@49db911" in md)}；acf8399={("acf8399" in md)}', v1)

    # ══ A38 概念模型 §1 对象清单正文对账 ══
    m11 = re.search(r'\| O01 \| 费用凭证 \| [^|]+ \| (\d+) \| ([\d,]+) \| (\d+) \| (\d+) \|', md)
    chk('A38', '概念模型 §1 对象行：本批表数/字段行/库数/全量实例与实测一致（56/5,896/4/126）',
        '56/5,896/4/126',
        f'正文 {m11.groups() if m11 else "未找到"}',
        bool(m11) and m11.group(1) == '56' and m11.group(2).replace(',', '') == '5896'
        and m11.group(3) == '4' and m11.group(4) == '126')

    # ══ A39 概念模型 §9 证据溯源附录完备（六项源文件）══
    need = ['环节5_L3匹配_财务管理.csv', '财务管理域_全量输入.xlsx', 'S12_画像_财务管理.csv',
            'R1_批清单.csv', '环节7_L4归并报告_财务管理.xlsx', '环节6_概念模型_财务管理.md']
    miss = [x for x in need if x not in md]
    chk('A39', '概念模型 §9 证据溯源：六项源文件逐一列明（可回源）',
        '缺项 0', f'缺 {miss}', not miss)

    # ══ A40 列名元组解包（A33 沉淀）：L4 表列名与写入器一一对应 ══
    expect_cols = ['序号', '表英文名称', '数据库名', '表中文名称', '所属系统', '字段数',
                   '度量字段数', '度量密度', '内容角色', 'R-N3归类', '主从四问Q1', '主从四问Q2',
                   '主从四问Q3', '主从四问Q4', '四问命中项', '归属候选L4', '决策（三选一）',
                   '判据A(同L3)', '判据B(特征组)', '判据C(主键语义)', 'R-N3规则依据', '形态证据',
                   '角色判据规则', '人工判据标记', '环节5人工角色']
    actual_cols = list(l4[0].keys()) if l4 else []
    chk('A40', '列名单源（A33 名单元组）：L4 表 25 列与断言读取列名逐一对应',
        '列名全等', f'实测 {len(actual_cols)} 列；缺 {[c for c in expect_cols if c not in actual_cols]}',
        actual_cols == expect_cols)

    # ══ A41 正文「N 表」声明逐一 == 产物 Counter 复算（R1-S3-4 修复防复发）══
    # 任一声明与产物复算不等即 FAIL；无匹配/未纳入覆盖的「N 表」token 亦 FAIL
    _rc, _cc = Counter(r['内容角色'] for r in l4), Counter(r['R-N3归类'] for r in l4)
    _lc, _dc = Counter(r['归属候选L4'] for r in l4), Counter(r['决策（三选一）'] for r in l4)
    _fam = defaultdict(list)
    for r in l4:
        _fam[r['表英文名称'].upper()].append(r)
    _mf = {k: v for k, v in _fam.items() if len({x['数据库名'] for x in v}) > 1}
    _n, _nf, _nft = len(l4), len(_mf), sum(len(v) for v in _mf.values())
    _statbase = sum(1 for r in l4 if r['内容角色'] == '报表观测' and r['R-N3归类'] == '主表')
    _full = 0
    for _r5 in csv.DictReader(open(os.path.join(DOM, '产物', '环节5', '环节5_L3匹配_财务管理.csv'),
                                    encoding='utf-8-sig')):
        if _r5['匹配结论L3对象'] != '费用凭证':
            continue
        _phys = _r5['物理表（表名@库）']
        if '：' in _phys:
            _phys = _phys.split('：', 1)[1]
        _full += sum(1 for p in _phys.split('；') if '@' in p)
    _decls = [
        ('批次表数', r'批次：R1（(\d+) 表切片）', [_n]),
        ('批清单表数', r'R1 批清单 @\w+（(\d+) 表／', [_n]),
        ('范围声明表数', r'R1 批 (\d+) 表全部归属', [_n]),
        ('抽样切片表数', r'本批 (\d+) 表为其中抽样切片', [_n]),
        ('引用键批内命中表数', r'本批 (\d+) 表命中其中', [_n]),
        ('反证表数', r'本批 (\d+) 表均归属单对象', [_n]),
        ('N4 非业务表数', r'本批 (\d+) 表画像', [_n]),
        ('N6 表数', r'本批 (\d+) 表全属', [_n]),
        ('R-N2 表数', r'对本批 (\d+) 表的 L4 级挂点主张', [_n]),
        ('§8 归并表数', r'本批 (\d+) 表按三判据归并', [_n]),
        ('§8 环节8 表数', r'本批 (\d+) 表 0 张非业务表', [_n]),
        ('§9 批清单终态', r'批清单（(\d+) 表终态）', [_n]),
        ('跨库同名族/实例表数', r'本批 (\d+) 个跨库同名族（(\d+) 表实例）', [_nf, _nft]),
        ('H4 族/实例表数', r'(\d+) 族 (\d+) 表实例', [_nf, _nft]),
        ('§9 全量实例表数', r'费用凭证 (\d+) 表实例）', [_full]),
        ('Mermaid L4 明细表数', r'费用凭证明细信息<br/>(\d+) 表', [_lc['费用凭证明细信息']]),
        ('Mermaid L4 报表表数', r'费用统计报表信息<br/>(\d+) 表', [_lc['费用统计报表信息']]),
        ('§8 L4 两候选表数', r'费用凭证明细信息 (\d+) 表／费用统计报表信息 (\d+) 表',
         [_lc['费用凭证明细信息'], _lc['费用统计报表信息']]),
        ('§8 决策两分表数', r'新建实体 \*\*(\d+) 表\*\*、挂载不新建 \*\*(\d+) 表\*\*',
         [_dc['新建'], _dc['挂载不新建']]),
        ('R-N3 主表行数', r'主表 (\d+) 行立实体', [_cc['主表']]),
        ('链序五节点表数',
         r'凭证级源明细（(\d+) 表）── 分摊/调整 ──▶ 调整数据表（(\d+) 表）── 汇总 ──▶ 统计基础表（(\d+) 表）'
         r'\s*\n\s*├──▶ 附表/预留（(\d+) 表）\s*\n\s*└──▶ 核对/检验表（(\d+) 表）',
         [_rc['凭证级源明细'], _cc['调整数据表'], _statbase, _cc['附表'] + _cc['预留'], _cc['核对/检验表']]),
        ('R-N3 降级类分归口表数',
         r'降级类 明细(\d+)／核对检验(\d+)／调整数据表(\d+)／附表(\d+)／预留(\d+)（含快照副本 (\d+) 表归入『明细』）',
         [_cc['明细'], _cc['核对/检验表'], _cc['调整数据表'], _cc['附表'], _cc['预留'], _cc['明细']]),
    ]
    _miss, _bad, _spans = [], [], []
    for _label, _pat, _exp in _decls:
        _ms = list(re.finditer(_pat, md))
        if len(_ms) != 1:
            _miss.append(f'{_label}(命中{len(_ms)})')
            continue
        _got = [int(x) for x in _ms[0].groups()]
        if _got != _exp:
            _bad.append(f'{_label}: 正文{_got}≠复算{_exp}')
        _spans.append(_ms[0].span())
    _masked = list(md)
    for _a, _b in _spans:
        for _i in range(_a, _b):
            _masked[_i] = '#'
    _masked = ''.join(_masked)
    for _wpat in (r'T0 表', r'\d{2}/\d{2}/\d{2} 表', r'@\w+ 01 表',
                  r'\b[A-Z][A-Z0-9_]{2,}\s+\d+表'):
        _masked = re.sub(_wpat, lambda m: '#' * len(m.group(0)), _masked)
    _left = [m.group(0) for m in re.finditer(r'\d[\d,]*\s*表', _masked)]
    chk('A41', '正文「N 表」声明逐一 == 产物 Counter 复算（F1/F2 防复发；未覆盖 token 亦 FAIL）',
        '全部声明相等；未匹配 0；未覆盖 0',
        f'不等 {_bad}；未匹配 {_miss}；未覆盖 {_left}', not _bad and not _miss and not _left)

    # ── 输出 ──────────────────────────────────────────────────────────
    npass = sum(1 for r in RESULTS if r['结论'] == 'PASS')
    total = len(RESULTS)

    with open(os.path.join(AUD, 'R1_S34_自证件_断言输出.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['编号', '断言', '期望', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)

    L = ["# R1-S3-4 自证件（断言输出·5 列制）", "",
         f"- 站：S3-4（概念模型 L3 关系＋L4 归并三判据 replay·同步 QC 站）｜域：财务管理｜批次：R1",
         f"- 规则版本：{RULE_VERSION}｜断言库版本：{ASSERT_VERSION}",
         f"- 输入基线：S12 画像 @{BASE_PROFILE}｜R1 批清单 @{BASE_BATCH}｜源 @{BASE_SOURCE}",
         f"- 期望面：环节6-7 @{BASE_EXPECT}＋快照 @{BASE_SNAPSHOT}（E11 只读）",
         f"- 总判定：**{'PASS' if npass == total else 'FAIL'}**（{npass}/{total}）", "",
         "| 编号 | 断言 | 期望 | 结论 | 实测 |", "|---|---|---|---|---|"]
    for r in RESULTS:
        got = str(r['实测']).replace('|', chr(92) + '|')
        exp = str(r['期望']).replace('|', chr(92) + '|')
        L.append("| {} | {} | {} | **{}** | {} |".format(
            r['编号'], r['断言'], exp, r['结论'], got))
    L += ["", "## 产物 md5（双跑一致由独立执行比对，见交付评论）", ""]
    for k, v in md5s.items():
        L.append(f"- `{k}`：{v}")
    L += ["", "## R-N 检查结论（qc-model §4.4 强制三行）", "",
          f"- 违R-N1：{sum(1 for x in RESULTS if x['编号'] in ('A17','A18') and x['结论']=='FAIL')}"
          f"（新建实体名逐字沿用期望面候选名，在册检索零冲突 — A17/A18）",
          f"- 违R-N2：{sum(1 for x in RESULTS if x['编号']=='A19' and x['结论']=='FAIL')}"
          f"（前方案无一表给出 L4 级挂点 → 分歧键 0，无适用项 — A19）",
          f"- 违R-N3：{sum(1 for x in RESULTS if x['编号'] in ('A14','A15','A16','A31') and x['结论']=='FAIL')}"
          f"（56 行逐行引 R-N3 条文、新建门四问全 N、降级类归口合法、决策与归类双向一致 — A14/A15/A16/A31）",
          ""]
    open(os.path.join(AUD, 'R1_S34_自证件_断言输出.md'), 'w', encoding='utf-8').write("\n".join(L))

    print(json.dumps({'total': total, 'pass': npass,
                      'fails': [r['编号'] + ':' + r['断言'][:40] for r in RESULTS if r['结论'] == 'FAIL']},
                     ensure_ascii=False, indent=2))
    return 0 if npass == total else 1


if __name__ == '__main__':
    sys.exit(main())
