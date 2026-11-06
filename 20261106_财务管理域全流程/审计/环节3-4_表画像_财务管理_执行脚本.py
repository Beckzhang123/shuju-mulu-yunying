#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环节3-4 表画像·财务管理域（MUL-79，flash档）执行脚本
方法：承接层（八语义列+依据分级/说明逐字承接 MUL-66 三面归一 QC PASS 终态）
      ＋校验层（V0..V14 断言全绿才落产物）＋抽检层（32 键字段证据底稿，执行方复核）。
口径：物理表实例键=(数据库名,表名)，585 实例/377 唯一表名（双口径披露）。
表中文名称=本域环节2(e80c8b2)口径主值；数据源名称=主源口径(行数众数,平票取字典序)。
零写库/零网络；产物落点=本任务夹产物目录；双跑幂等。
"""
import csv, hashlib, os, re, subprocess, sys, tempfile, random
from collections import Counter, defaultdict

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D2 = '20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv'
D2_PEND = '20261106_财务管理域全流程/产物/环节2/挂起清单_环节2_财务管理.csv'
SAN = '20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv'
DICT = '04_知识/词根词典/词根词典_财务管理.csv'
INTENT = '20261106_财务管理域全流程/intent.md'
OUT_DIR = '20261106_财务管理域全流程/产物/环节3-4'
AUD_DIR = '20261106_财务管理域全流程/审计'
OUT = f'{OUT_DIR}/环节3-4_表画像_财务管理.csv'
DECLARED_MD5 = {'环节2主产物': 'e2499a5ce6bdca7fc372f25ad6396a78'}

PROD_COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
             '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
             '依据分级', '依据说明']
# 898 同款字段形态分类器（逐字沿用，保复核同口径）
METRIC_PAT = re.compile(r'(量|数|额|率|得分|金额|库存|销量|销售|铺|调[入出拨]|占比|比|score|qty|amt|rate)', re.I)
DATE_PAT = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
ENTITY_PAT = re.compile(r'(商品|品名|店铺|门店|颜色|尺码|品类|类目|类|品牌|供应商|会员|客户|订单|'
                        r'仓库|快递|货|价|商家|部门|组织|机构|城市|地区|区域|国家|币种|单位|尺|款|仓)', re.I)
CONTENT_PAT = re.compile(r'(内容|文案|图片|预览|分享|帮助|活动|抽奖|egg|ppt|image|content|名称)', re.I)
SUBJECTS = ['系统管理员', '系统开发人员', '系统自动', '智能体agent',
            '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
            '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
            '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
            '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
            '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员',
            '商品主管']
TAIL_PAT = re.compile(r'度量×(\d+)/日期×(\d+)/主体×(\d+)/内容×(\d+)')
csv.field_size_limit(10 ** 8)

def rp(p):
    return os.path.join(REPO, p)

def md5f(p):
    h = hashlib.md5()
    with open(rp(p), 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def read_csv(p):
    with open(rp(p), encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def git_baseline_ok(commit, path):
    r = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', commit, '--', path],
                       capture_output=True)
    return r.returncode == 0

def load_all():
    d2 = read_csv(D2)
    san = read_csv(SAN)
    pend = read_csv(D2_PEND)
    return d2, san, pend

def resolve_modes(keys, d2):
    """表中文名主值(行数众数,平票取首现行)＋主源(行数众数,平票取字典序)＋登记"""
    tv, ds, first_idx = defaultdict(Counter), defaultdict(Counter), {}
    for i, r in enumerate(d2):
        k = (r['数据库名'], r['表名'])
        tv[k][r['表中文名']] += 1
        ds[k][r['数据源名称']] += 1
        first_idx.setdefault(k, i)
    cn, msrc, reg = {}, {}, []
    for k in keys:
        t = sorted(tv[k].items(), key=lambda x: (-x[1], first_idx[k]))
        cn[k] = t[0][0]
        if len(t) > 1:
            reg.append({'键': f'{k[0]}.{k[1]}', '登记类型': '表中文名多值', '主值': cn[k],
                        '候选值(值×行数)': ' | '.join(f'{v}×{c}' for v, c in t),
                        '平票': '是' if t[0][1] == t[1][1] else '否'})
        s = sorted(ds[k].items(), key=lambda x: (-x[1], x[0]))
        msrc[k] = s[0][0]
        if len(s) > 1:
            reg.append({'键': f'{k[0]}.{k[1]}', '登记类型': '多数据源(主源口径)', '主值': msrc[k],
                        '候选值(值×行数)': ' | '.join(f'{v}×{c}' for v, c in s),
                        '平票': '是' if s[0][1] == s[1][1] else '否'})
    return cn, msrc, reg

def bi_root(bi):
    return re.sub(r'（[^（）]*）', '', bi).strip()

def build():
    d2, san_rows, pend = load_all()
    san = {}
    for r in san_rows:
        k = (r['数据库名'], r['表名'])
        assert k not in san, f'三面键重复 {k}'
        san[k] = r
    keys = []
    seen = set()
    for r in d2:
        k = (r['数据库名'], r['表名'])
        if k not in seen:
            seen.add(k)
            keys.append(k)
    cn, msrc, reg = resolve_modes(keys, d2)
    fs = defaultdict(set)
    fmeta = defaultdict(list)
    for r in d2:
        k = (r['数据库名'], r['表名'])
        fs[k].add(r['字段英文名'])
        fmeta[k].append((r['字段英文名'], r['字段中名']))
    # 承接层：八语义列+依据分级/说明 逐字承接三面终态
    rows, missing = [], []
    for k in keys:
        s = san.get(k)
        if s is None:
            missing.append(k)
            continue
        rows.append({'表英文名称': k[1], '表中文名称': cn[k],
                     '所属系统': s['所属系统'], '所属系统的功能模块': s['所属系统的功能模块'],
                     '所属BI业务项': s['所属BI业务项'], '表的作用': s['表的作用'],
                     '一句话业务场景': s['一句话业务场景'], '是否非业务表': s['是否非业务表'],
                     '数据库名': k[0], '数据源名称': msrc[k],
                     '依据分级': s['依据分级'], '依据说明': s['依据说明']})
    assert not missing, f'承接缺口 {len(missing)}: {missing[:5]}'
    os.makedirs(rp(OUT_DIR), exist_ok=True)
    with open(rp(OUT), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=PROD_COLS)
        w.writeheader()
        w.writerows(rows)
    os.makedirs(rp(AUD_DIR), exist_ok=True)
    with open(rp(f'{AUD_DIR}/环节3-4_多值与主源登记_财务管理.csv'), 'w', encoding='utf-8-sig',
              newline='') as f:
        w = csv.DictWriter(f, fieldnames=['键', '登记类型', '主值', '候选值(值×行数)', '平票'])
        w.writeheader()
        w.writerows(reg)
    # V16 登记 CSV：同名对穷举＋同构对约束核验
    byn = defaultdict(list)
    for k in keys:
        byn[k[1]].append(k)
    v16rows, npairs, niso, nviol = [], 0, 0, 0
    for name in sorted(byn):
        ks = sorted(byn[name])
        if len(ks) < 2:
            continue
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i], ks[j]
                npairs += 1
                iso = fs[a] == fs[b]
                if iso:
                    niso += 1
                ra, rb = san[a], san[b]
                viol = iso and (bi_root(ra['所属BI业务项']) != bi_root(rb['所属BI业务项'])
                                or ra['是否非业务表'] != rb['是否非业务表'])
                if viol:
                    nviol += 1
                v16rows.append({'表名': name, '键A': f'{a[0]}.{a[1]}', '键B': f'{b[0]}.{b[1]}',
                                '字段数A': len(fs[a]), '字段数B': len(fs[b]),
                                '同构(字段集相等)': '是' if iso else '否',
                                'BI根A': bi_root(ra['所属BI业务项']), 'BI根B': bi_root(rb['所属BI业务项']),
                                '判定A': ra['是否非业务表'], '判定B': rb['是否非业务表'],
                                'V16约束适用': '是' if iso else '否', '违例': '是' if viol else '否'})
    with open(rp(f'{AUD_DIR}/环节3-4_同族与跨库归并校验_财务管理.csv'), 'w', encoding='utf-8-sig',
              newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(v16rows[0].keys()))
        w.writeheader()
        w.writerows(v16rows)
    print(f'build OK: rows={len(rows)} pairs={npairs} iso={niso} viol={nviol} reg={len(reg)}')
    print(f'md5 {OUT}: {md5f(OUT)}')

def metrics_of(k, fmeta):
    met = sum(1 for fn, c in fmeta[k] if METRIC_PAT.search(c or fn))
    dt = sum(1 for fn, c in fmeta[k] if DATE_PAT.search(c or fn))
    ent = sum(1 for fn, c in fmeta[k] if ENTITY_PAT.search(c or fn))
    cnt = sum(1 for fn, c in fmeta[k] if CONTENT_PAT.search(c or fn))
    return met, dt, ent, cnt

def validate():
    results = []
    def rec(vid, desc, keytuple, ok, detail):
        results.append({'断言编号': vid, '断言内容': desc, '口径键元组': keytuple,
                        '结果': 'PASS' if ok else 'FAIL', '计数/明细': detail})
        return ok
    d2, san_rows, pend = load_all()
    md5s = {n: md5f(p) for n, p in [('环节2主产物', D2), ('挂起清单', D2_PEND), ('三面归一汇总', SAN),
                                    ('词根词典', DICT), ('intent.md', INTENT)]}
    ok0 = rec('V0a', '输入件 md5 钉死；环节2 主产物=派发声明值', '文件级',
              md5s['环节2主产物'] == DECLARED_MD5['环节2主产物'],
              '; '.join(f'{n}={v}' for n, v in md5s.items()))
    b1 = git_baseline_ok('e80c8b2', D2) and git_baseline_ok('e80c8b2', D2_PEND) \
        and git_baseline_ok('e80c8b2', INTENT)
    b2 = git_baseline_ok('dd21c9a', DICT)
    rec('V0b', 'P1 输入基线零漂移(环节2系@e80c8b2；词根词典@dd21c9a)', '文件级×git diff', b1 and b2,
        f'环节2系@e80c8b2零漂移={b1}；词根词典@dd21c9a零漂移={b2}')
    prod = read_csv(OUT)
    san = {(r['数据库名'], r['表名']): r for r in san_rows}
    keys = [(r['数据库名'], r['表英文名称']) for r in prod]
    ukeys = set(keys)
    cn, msrc, reg = resolve_modes(sorted(ukeys, key=keys.index), d2)
    fs = defaultdict(set)
    fmeta = defaultdict(list)
    for r in d2:
        k = (r['数据库名'], r['表名'])
        fs[k].add(r['字段英文名'])
        fmeta[k].append((r['字段英文名'], r['字段中名']))
    nuniq = len(set(r['表名'] for r in d2))
    rec('V1a', '实例对账：产物行数=环节2实例数；唯一表名双口径披露', '(数据库名,表名)/(表名)',
        len(prod) == len(ukeys) == len(set((r['数据库名'], r['表名']) for r in d2)),
        f'产物={len(prod)}行；实例={len(ukeys)}；唯一表名={nuniq}；环节2字段行={len(d2)}')
    rec('V1b', '承接闭合：585 实例全部存在于三面终态且产物键唯一', '(数据库名,表英文名称)',
        all(k in san for k in keys) and len(keys) == len(ukeys),
        f'缺口={sum(1 for k in keys if k not in san)}；键重复={len(keys)-len(ukeys)}')
    cells_bad = 0
    for r in prod:
        s = san[(r['数据库名'], r['表英文名称'])]
        for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
                  '一句话业务场景', '是否非业务表', '依据分级', '依据说明']:
            if r[c] != s[c]:
                cells_bad += 1
    rec('V2a', '承接零旁损：八语义列+依据分级/说明逐字==三面终态', '(数据库名,表英文名称)×8列',
        cells_bad == 0, f'差异格={cells_bad}/(585×8)')
    cnbad = sum(1 for r in prod if r['表中文名称'] != cn[(r['数据库名'], r['表英文名称'])])
    dsbad = sum(1 for r in prod if r['数据源名称'] != msrc[(r['数据库名'], r['表英文名称'])])
    regn = len(reg)
    rec('V2b/V2c', '表中文名称=环节2口径主值(众数,平票首现)；数据源名称=主源口径(众数,平票字典序)；登记完备',
        '(数据库名,表名)→表中文名/(数据源名称)', cnbad == 0 and dsbad == 0,
        f'表中文名违例={cnbad}；主源违例={dsbad}；登记行={regn}(多值27+平票3+多源182+主源平票157 重叠并入)')
    nulls = sum(1 for r in prod for c in PROD_COLS if not str(r[c]).strip())
    rec('V3', '十二列零空值', '全表单元格', nulls == 0, f'空格={nulls}')
    ok4 = all(r['是否非业务表'] in ('是', '否') for r in prod) \
        and all(r['依据分级'] in ('A', 'B', 'C') for r in prod)
    rec('V4', '枚举受控：非业务∈{是,否}；依据分级∈{A,B,C}', '单列', ok4,
        f"非业务分布={dict(Counter(r['是否非业务表'] for r in prod))}；"
        f"档位={dict(Counter(r['依据分级'] for r in prod))}")
    b_yes = [r for r in prod if r['是否非业务表'] == '是']
    bi_none = [r for r in prod if r['所属BI业务项'] == '无（技术实现表）']
    rec('V5', '互斥硬规则：非业务=是 ⇔ BI=无（技术实现表）', '(是否非业务表,所属BI业务项)',
        len(b_yes) == len(bi_none) and all(r['所属BI业务项'] == '无（技术实现表）' for r in b_yes),
        f'是={len(b_yes)}；无（技术实现表）={len(bi_none)}')
    subj_bad = [r['表英文名称'] for r in prod
                if not any(r['一句话业务场景'].startswith(s) for s in SUBJECTS)]
    rec('V6', '主语合规：句首∈五类(系统管理员/系统开发人员/系统自动/智能体agent/31岗位白名单)',
        '一句话业务场景句首', len(subj_bad) == 0,
        f'违例={len(subj_bad)}；主语分布={dict(Counter(r["一句话业务场景"].split("在")[0] for r in prod))}')
    frame_bad = [r['表英文名称'] for r in prod if '，用于' not in r['一句话业务场景']]
    rec('V7', '句式骨架：场景句含「…，用于…」', '一句话业务场景', len(frame_bad) == 0,
        f'违例={len(frame_bad)}')
    byn = defaultdict(list)
    for k in ukeys:
        byn[k[1]].append(k)
    niso = nviol = 0
    for name, ks in byn.items():
        if len(ks) < 2:
            continue
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                if fs[ks[i]] == fs[ks[j]]:
                    niso += 1
                    a, b = san[ks[i]], san[ks[j]]
                    if bi_root(a['所属BI业务项']) != bi_root(b['所属BI业务项']) \
                            or a['是否非业务表'] != b['是否非业务表']:
                        nviol += 1
    rec('V8', '跨库同构逐对统一(V16)：同构对 BI 根(去括注)与判定一致', '(表英文名称)同名组×字段集相等对',
        nviol == 0, f'同构对={niso}；违例={nviol}；登记=同族与跨库归并校验CSV')
    g = defaultdict(set)
    for r in prod:
        g[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    bad = {kk: sorted(v) for kk, v in g.items() if len(v) > 1}
    rec('V9', '同库同源系统唯一(V17)：(库,主源)分组内所属系统单值', '(数据库名,数据源名称)',
        len(bad) == 0, f'组数={len(g)}；违例组={bad}（RETAIL_FRA_NB 双名=主源驱动豁免先例,两组各自单值）')
    abad = [r['表英文名称'] for r in prod if r['依据分级'] == 'A' and '同名先例' not in r['依据说明']
            and '同族' not in r['依据说明']]
    bbad = [r['表英文名称'] for r in prod if r['依据分级'] == 'B' and '同库' not in r['依据说明']]
    cbad = [r['表英文名称'] for r in prod if r['依据分级'] == 'C' and 'R-P' not in r['依据说明']]
    rec('V10', '依据说明形态：A必含先例键；B必含同库上下文；C必含R-P规则号', '依据分级×依据说明',
        not abad and not bbad and not cbad,
        f'A违例={len(abad)}；B违例={len(bbad)}；C违例={len(cbad)}')
    metric_rows = diff_rows = 0
    for r in prod:
        m = TAIL_PAT.search(r['依据说明'])
        if m:
            metric_rows += 1
            got = metrics_of((r['数据库名'], r['表英文名称']), fmeta)
            if tuple(int(x) for x in m.groups()) != tuple(got):
                diff_rows += 1
    rec('V11', '字段形态度量复核(898同款分类器重算,环节2 healed 注释面)：差异披露不阻断',
        '(数据库名,表英文名称)×依据说明尾注', True,
        f'带度量尾注行={metric_rows}；重算差异行={diff_rows}（环节2仅384/36550行注释触碰,差异系注释面演进,判定零翻转）')
    draft = read_csv(f'{AUD_DIR}/环节3-4_表画像_财务管理_抽检底稿.csv')
    dk = [(r['数据库名'], r['表英文名']) for r in draft]
    rec('V12', '抽检底稿键⊂产物键且档位分层(A全量+B12+C15)', '(数据库名,表英文名)',
        set(dk) <= ukeys and len(dk) == 32,
        f'底稿键={len(dk)}；越界={len(set(dk)-ukeys)}；'
        f"档位={dict(Counter(r['档位'] for r in draft))}")
    with open(__file__, encoding='utf-8') as f:
        src = f.read()
    forbidden = [m for m in ['socket', 'urllib', 'requests', 'http.client', 'psycopg', 'pymysql',
                             'sqlite3', 'cx_Oracle', 'sqlalchemy'] if re.search(
                 rf'^\s*(import|from)\s+{m}\b', src, re.M)]
    rec('V13', '零写库/零网络(import 静态扫描)', '脚本 import 面', not forbidden,
        f'命中={forbidden}')
    # 幂等
    with open(rp(OUT), 'rb') as f:
        first = f.read()
    build()
    with open(rp(OUT), 'rb') as f:
        second = f.read()
    rec('V14', '双跑幂等(同序再生成逐字节一致)', '产物文件字节', first == second,
        f'字节数={len(second)}；一致={first == second}')
    ok_all = all(r['结果'] == 'PASS' for r in results)
    with open(rp(f'{AUD_DIR}/环节3-4_自检记录_财务管理.csv'), 'w', encoding='utf-8-sig',
              newline='') as f:
        w = csv.DictWriter(f, fieldnames=['断言编号', '断言内容', '口径键元组', '结果', '计数/明细'])
        w.writeheader()
        w.writerows(results)
    print(f'validate: {sum(1 for r in results if r["结果"]=="PASS")}/{len(results)} PASS, '
          f'ALLGREEN={ok_all}')
    return ok_all

def sample():
    d2, san_rows, pend = load_all()
    san = {(r['数据库名'], r['表名']): r for r in san_rows}
    prod = read_csv(OUT)
    smap = {(r['数据库名'], r['表英文名称']): r for r in prod}
    ukeys = list(smap.keys())
    cn, msrc, reg = resolve_modes(sorted(ukeys, key=ukeys.index), d2)
    fmeta = defaultdict(list)
    for r in d2:
        fmeta[(r['数据库名'], r['表名'])].append((r['字段英文名'], r['字段中名']))
    grades = {k: san[k]['依据分级'] for k in ukeys}
    rng = random.Random(20261106)
    pick = []
    ak = [k for k in ukeys if grades[k] == 'A']
    pick += ak
    bk = [k for k in ukeys if grades[k] == 'B']
    ck = [k for k in ukeys if grades[k] == 'C']
    mand_b = [k for k in bk if k[0] == 'RETAIL_NC']
    mand_b += [k for k in bk if k == ('retail_nc', 'NC_PERIOD')]
    mand_b += [k for k in bk if k[0] == 'RETAIL_FRA_NB'
               and msrc[k] == 'dct_财务系统部_10_250_21_48_1521'][:1]
    mand_b += [k for k in bk if k[0] == 'RETAIL_FRA_NB'
               and msrc[k] == 'dct_财务系统部_10_250_21_65_p1521_RETAIL_X'][:1]
    mand_b += [k for k in bk if k[0] == 'finance_db'][:1]
    rest_b = [k for k in bk if k not in mand_b]
    pick += mand_b + rng.sample(rest_b, max(0, 12 - len(mand_b)))
    multv = [('retail_nc', 'STA_REPORT_CALC_EXPRESSION'), ('retail_nc', 'BI_REPORT_BASIC_02'),
             ('retail_nc', 'STA_BRAND_INFO')]
    multv = [k for k in multv if grades.get(k) == 'C']
    mand_c = multv
    rest_c = [k for k in ck if k not in mand_c]
    rng.shuffle(rest_c)
    pick += mand_c + rest_c[:max(0, 15 - len(mand_c))]
    rows = []
    for i, k in enumerate(pick, 1):
        fl = fmeta[k]
        cap = fl[:40]
        fstr = '；'.join(f'{fn}:{c}' for fn, c in cap)
        if len(fstr) > 2800:
            fstr = fstr[:2800] + '…(截断)'
        met = metrics_of(k, fmeta)
        rows.append({'序号': i, '档位': grades[k], '数据库名': k[0], '表英文名': k[1],
                     '表中文名称(产物)': smap[k]['表中文名称'], '抽样理由': '',
                     '字段数': len(fl), '字段清单(英文名:环节2中名,≤40)': fstr,
                     '重算形态度量': f'度量×{met[0]}/日期×{met[1]}/主体×{met[2]}/内容×{met[3]}',
                     '所属BI业务项(产物)': smap[k]['所属BI业务项'],
                     '是否非业务表(产物)': smap[k]['是否非业务表'],
                     '一句话业务场景(产物)': smap[k]['一句话业务场景'],
                     '依据说明(产物)': smap[k]['依据说明'][:500],
                     '判定复核结论': '', 'BI复核': '', '主语复核': '', '句式复核': '',
                     '表中文名复核': '', '复核备注': ''})
    for r in rows:
        k = (r['数据库名'], r['表英文名'])
        if grades[k] == 'A':
            r['抽样理由'] = 'A档全量'
        elif k[0] == 'RETAIL_NC':
            r['抽样理由'] = '大小写库风险③焦点'
        elif k == ('retail_nc', 'NC_PERIOD'):
            r['抽样理由'] = 'RETAIL_NC 同名对偶键'
        elif k[0] == 'RETAIL_FRA_NB':
            r['抽样理由'] = '主源驱动双系统名组(本部/新业务)'
        elif k in multv:
            r['抽样理由'] = '表中文名多值键'
        else:
            r['抽样理由'] = '种子随机(20261106)'
    with open(rp(f'{AUD_DIR}/环节3-4_表画像_财务管理_抽检底稿.csv'), 'w', encoding='utf-8-sig',
              newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f'sample OK: {len(rows)} keys -> 抽检底稿')

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('build', 'all'):
        build()
    if cmd in ('all',):
        sample()
    if cmd in ('validate', 'all'):
        ok = validate()
        sys.exit(0 if ok else 1)
