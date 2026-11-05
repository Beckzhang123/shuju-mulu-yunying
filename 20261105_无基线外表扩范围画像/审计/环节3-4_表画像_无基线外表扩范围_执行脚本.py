#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节3-4 表画像·无基线外表扩范围（MUL-39，898 键）执行脚本。

三层编队（skill §SOP）：
  机械层（本脚本）: 输入对账 / 主源口径 / 字段形态度量 / 先例挖掘 / 切批 / 断言校验 / 合成
  重判层（子代理）: 逐表过字段清单，产出十列画像草稿（分批 JSON）
  校验层（本脚本 validate）: 断言全绿才允许合成

用法:
  脚本 step0    <仓库根>   # 从基线输入提取 898键清单.csv（输入件正本）
  脚本 prep     <仓库根>   # 切批 + 先例挖掘，落 审计/_批/*.json 供重判层
  脚本 validate <仓库根>   # 校验重判层产物 → 合成产物 CSV + 逐表判定证据 + 自检记录
"""
import csv, io, json, os, re, sys, hashlib
from collections import Counter, defaultdict

TASK = '20261105_无基线外表扩范围画像'
REG = {  # 登记值对账基线。部门桶=自检记录文件机械值（汇总段与逐键重数双向一致）；
         # 挂起登记评论散文表（电商84/商品24/技术中台11/大麦AI1/无创新规划）与文件差 5 键，以文件为准并披露。
    'keys': 898, 'fields': 41804, 'oracle': 451, 'mysql': 437, 'sqlserver': 10,
    'cn_missing': 12, 'dept': {'财务系统部': 580, '供应链系统部': 91, '电商系统部': 82,
                               '零售系统部': 73, '办公系统部': 33, '商品系统部': 27,
                               '技术中台部': 10, '创新规划部': 1, '云店通': 1},
}
SUFFIXES = ['_MID', '_M', '_T1', '_T', '_WM', '0528']
PREFIXES = ['dwd_', 'dws_', 'ods_', 'dim_', 'ads_', 'tbl_', 'tmp_']
METRIC_PAT = re.compile(r'(量|数|额|率|得分|金额|库存|销量|销售|铺|调[入出拨]|占比|比|score|qty|amt|rate)', re.I)
DATE_PAT = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
ENTITY_PAT = re.compile(r'(商品|品名|店铺|门店|颜色|尺码|品类|类目|类|品牌|供应商|会员|客户|订单|'
                        r'仓库|快递|货|价|商家|部门|组织|机构|城市|地区|区域|国家|币种|单位|尺|款|仓)', re.I)
CONTENT_PAT = re.compile(r'(内容|文案|图片|预览|分享|帮助|活动|抽奖|egg|ppt|image|content|名称)', re.I)
PROD_COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
             '一句话业务场景', '是否非业务表', '数据库名', '数据源名称', '依据分级', '依据说明']


def die(code, msg):
    print(f'FATAL: {msg}', file=sys.stderr)
    sys.exit(code)


def read_selfcheck_out_keys(repo):
    """898 键权威清单 = MUL-28 链自检记录尾部「范围外表」段（commit 4cbd381 基线）。"""
    p = f'{repo}/20261105_数据目录挂载任务/审计/自检记录_环节3-4_表画像_数据目录挂载.csv'
    with open(p, encoding='utf-8-sig') as f:
        lines = f.read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith('# 范围外表'))
    if not lines[start].endswith(str(REG['keys'])):
        die(2, f'范围外表段登记数非 {REG["keys"]}: {lines[start]}')
    rd = csv.reader(io.StringIO('\n'.join(lines[start + 2:])))
    out = []
    for r in rd:
        if not r or r[0].startswith('#'):
            break
        out.append(r)
    return out[:REG['keys']]


def load_stage2(repo):
    """环节2 补全产物（补全后字段中名/表中文名权威）。"""
    p = f'{repo}/20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv'
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def load_baselines(repo):
    """画像基线池（MUL-28 产物 593 = v2终版591 ∪ 零售链增补2，含 oracle 118）。"""
    p = f'{repo}/20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv'
    with open(p, encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    return {(r['表英文名称'], r['数据库名'].lower()): r for r in rows}, rows


def majority(vals, cand=None):
    vals = [v for v in vals if v]
    if not vals:
        return ''
    cnt = Counter(vals)
    top = cnt.most_common()
    best = top[0][1]
    cands = sorted(s for s, c in top if c == best)
    if cand and cand in cands:
        return cand
    return cands[0]


def dept_of(src):
    if not src:
        return '(数据源名称空值)'
    head = src[4:] if src.startswith('dct_') else src
    return re.split(r'[-_]', head)[0] or head


def root_of(t):
    """同族根：剥前缀/后缀变体。"""
    n = t.lower()
    for p in PREFIXES:
        if n.startswith(p):
            n = n[len(p):]
    changed = True
    while changed:
        changed = False
        for s in SUFFIXES:
            if n.endswith(s.lower()) and len(n) > len(s):
                n = n[: -len(s)]
                changed = True
    return n


def load_xlsx(repo):
    """原始输入 xlsx（基线 d6aa205）：主源/部门/类型口径权威（环节2 曾回填空源名，会翻转并列众数）。"""
    import openpyxl
    p = f'{repo}/20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx'
    wb = openpyxl.load_workbook(p, read_only=True)
    ws = wb['Sheet1']
    it = ws.iter_rows(values_only=True)
    header = next(it)
    assert list(header) == ['表名', '表中文名', '字段英文名', '字段中名', '数据源类型', '数据源名称', '数据库名']
    return [dict(zip(['表名', '表中文名', '字段英文名', '字段中名', '数据源类型', '数据源名称', '数据库名'],
                     (r[0], r[1], r[2], r[3], r[4], r[5], r[6]))) for r in it]


def step0(repo):
    raw = read_selfcheck_out_keys(repo)
    s2 = load_stage2(repo)
    xlsx = load_xlsx(repo)
    keys = {}
    for r in raw:
        keys[(r[0], r[1].lower())] = r
    if len(keys) != REG['keys']:
        die(2, f'键归一后 {len(keys)} != {REG["keys"]}')
    agg = defaultdict(lambda: {'src': Counter(), 'fields': [], 'cn': []})
    for r in xlsx:
        k = (r['表名'], r['数据库名'].lower())
        if k in keys:
            a = agg[k]
            a['src'][r['数据源名称'] or ''] += 1
            a['fields'].append((r['字段英文名'], r['字段中名']))
            a['cn'].append(r['表中文名'])
    assert len(agg) == REG['keys'], f'xlsx命中 {len(agg)}'
    cn2 = {}
    for r in s2:
        k = (r['表名'], r['数据库名'].lower())
        if k in keys and k not in cn2:
            cn2[k] = r['表中文名']
    total_fields = sum(len(a['fields']) for a in agg.values())
    if total_fields != REG['fields']:
        die(2, f'字段行合计 {total_fields} != {REG["fields"]}')
    out = []
    for (t, db), r in sorted(keys.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        a = agg[(t, db)]
        main = majority(list(a['src'].elements()))
        others = sorted(s for s in a['src'] if s and s != main)
        empty_rows = a['src'].get('', 0)
        src_cn = a['cn'][0] if a['cn'] and a['cn'][0] else ''
        s2cn = cn2.get((t, db), '')
        out.append({'表名': t, '数据库名': keys[(t, db)][1], '数据源类型': keys[(t, db)][2],
                    '部门(主源口径)': keys[(t, db)][3], '字段行数(全源)': int(keys[(t, db)][4]),
                    '字段数(主源口径)': sum(n for s, n in a['src'].items() if s == main),
                    '主源数据源名称': main,
                    '他源数据源名称': '；'.join(f'{s}×{a["src"][s]}' for s in others) if others else '',
                    '空源名行数': empty_rows,
                    '表中文名(源值,缺=空)': keys[(t, db)][5],
                    '表中文名(环节2口径)': s2cn,
                    '表中文名(本列采用)': src_cn or s2cn})
    # 断言：类型三分计数 / 部门汇总 / 中文名缺失
    tc = Counter(o['数据源类型'] for o in out)
    assert dict(tc) == {'mysql': REG['mysql'], 'oracle': REG['oracle'], 'sqlserver': REG['sqlserver']}, dict(tc)
    dc = Counter(o['部门(主源口径)'] for o in out)
    assert dict(dc) == REG['dept'], dict(dc)
    miss = [o for o in out if not o['表中文名(源值,缺=空)']]
    assert len(miss) == REG['cn_missing'], f'中文名缺失 {len(miss)}'
    cn_backfilled = [o['表名'] for o in miss if o['表中文名(环节2口径)']]
    p = f'{repo}/{TASK}/输入/898键清单.csv'
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    h = hashlib.md5(open(p, 'rb').read()).hexdigest()
    print(f'Step0 OK: {p} rows={len(out)} md5={h}')
    print(f'  中文名缺失 {len(miss)} 键，其中环节2已回填 {len(cn_backfilled)}: '
          f'{[(o["表名"], o["数据库名"]) for o in miss]}')


def prep(repo):
    raw = read_selfcheck_out_keys(repo)
    keys = {(r[0], r[1].lower()): r for r in raw}
    s2 = load_stage2(repo)
    base_map, base_rows = load_baselines(repo)
    agg = defaultdict(lambda: {'src': Counter(), 'fields': []})
    for r in s2:
        k = (r['表名'], r['数据库名'].lower())
        if k in keys:
            agg[k]['src'][r['数据源名称'] or ''] += 1
            agg[k]['fields'].append((r['字段英文名'], r['字段中名']))
    # 基线先例索引
    base_by_name = defaultdict(list)
    for k, r in base_map.items():
        base_by_name[k[0].lower()].append((k, r))
    base_libs = defaultdict(set)
    for k in base_map:
        base_libs[k[1]].add(k[0])
    src_sys = {}
    for r in base_rows:
        src_sys.setdefault(r['数据源名称'], set()).add(r['所属系统'])
    base_bi_roots_by_lib = defaultdict(Counter)
    for k, r in base_map.items():
        if r['是否非业务表'] == '否':
            base_bi_roots_by_lib[k[1]][re.sub(r'（[^（）]*）', '', r['所属BI业务项']).strip()] += 1
    # 898 内同族分组（字段集 diff 供重判层统一口径）
    fam = defaultdict(list)
    for (t, db) in keys:
        fam[(db, root_of(t))].append(t)
    fam_variants = {f'{db}|{root}': sorted(ts) for (db, root), ts in fam.items()
                    if len(ts) > 1 and len({t for t in ts}) > 1}
    # 组装每键上下文
    ctx = []
    for (t, db), r in sorted(keys.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        a = agg[(t, db)]
        main = majority(list(a['src'].elements()))
        fs = [(f, c) for f, c in a['fields']]
        met = [f for f, c in fs if METRIC_PAT.search(c or f)]
        dt = [f for f, c in fs if DATE_PAT.search(c or f)]
        ent = [f for f, c in fs if ENTITY_PAT.search(c or f)]
        cnt_ = [f for f, c in fs if CONTENT_PAT.search(c or f)]
        # 先例：同名 / 同库同族根 / 同库任意
        same_name = []
        for k, br in base_by_name.get(t.lower(), []):
            overlap = len({f.lower() for f, _ in fs} & {x.lower() for x in
                          # 基线字段集不在产物列；用字段数近似不可行——以同名+同库/跨库登记
                          []}) if False else None
            same_name.append({'键': f'{k[0]}@{k[1]}', 'BI': br['所属BI业务项'],
                              '非业务': br['是否非业务表'], '模块': br['所属系统的功能模块'],
                              '作用': br['表的作用'], '场景': br['一句话业务场景']})
        fam_root = root_of(t)
        fam_pre = []
        for k, br in base_map.items():
            if k[1] == db and root_of(k[0]) == fam_root:
                fam_pre.append({'键': f'{k[0]}@{k[1]}', 'BI': br['所属BI业务项'],
                                '非业务': br['是否非业务表'], '模块': br['所属系统的功能模块']})
        lib_sib = sorted(base_libs.get(db, set()))[:40]
        bi_refs = [f'{b}×{n}' for b, n in base_bi_roots_by_lib.get(db, Counter()).most_common(25)]
        sys_hint = sorted(src_sys.get(main, set())) if main else []
        ctx.append({'表名': t, '数据库名': keys[(t, db)][1], '数据源类型': keys[(t, db)][2],
                    '部门': keys[(t, db)][3], '主源数据源名称': main, '所属系统提示(主源同源基线)': sys_hint,
                    '表中文名源值': keys[(t, db)][5], '表中文名环节2': a['fields'] and None,
                    '字段数': len(fs), '度量类': len(met), '日期类': len(dt), '主体类': len(ent), '内容类': len(cnt_),
                    '字段清单': [{'e': f, 'c': c} for f, c in fs],
                    '同名基线先例': same_name, '同库同族基线先例': fam_pre,
                    '同库基线表名样例': lib_sib, '同库基线BI根名参考': bi_refs,
                    '同族变体组(898内)': fam_variants.get(f'{db}|{fam_root}', [])})
    # 中文名环节2口径回填（step0 同法）
    cn2 = {}
    for r in s2:
        k = (r['表名'], r['数据库名'].lower())
        if k in keys and k not in cn2:
            cn2[k] = r['表中文名']
    for c in ctx:
        c['表中文名环节2'] = cn2.get((c['表名'], c['数据库名'].lower()), '')
    # 切批：部门→库 聚簇；双上限=表数≤75 且 主源字段行≤5,500（宽表批次防子代理上下文溢出）
    order = {'财务系统部': 0, '供应链系统部': 1, '电商系统部': 2, '零售系统部': 3,
             '办公系统部': 4, '商品系统部': 5, '技术中台部': 6}
    clusters = defaultdict(list)
    for c in ctx:
        clusters[(order.get(c['部门'], 9), c['部门'], c['数据库名'].lower())].append(c)
    batches, cur, cur_sig = [], [], None
    LIMIT_T, LIMIT_F = 75, 5500
    def cur_fields():
        return sum(x['字段数'] for x in cur)
    for sig in sorted(clusters):
        for c in clusters[sig]:
            if cur and ((len(cur) >= LIMIT_T or cur_fields() + c['字段数'] > LIMIT_F)
                        or (cur_sig[:2] != sig[:2] and len(cur) >= 40)):
                batches.append(cur)
                cur = []
            if not cur:
                cur_sig = sig
            cur.append(c)
    if cur:
        batches.append(cur)
    os.makedirs(f'{repo}/{TASK}/审计/_批', exist_ok=True)
    for i, b in enumerate(batches, 1):
        with open(f'{repo}/{TASK}/审计/_批/批{i:02d}.json', 'w', encoding='utf-8') as f:
            json.dump(b, f, ensure_ascii=False)
    tot = sum(len(b) for b in batches)
    print(f'prep OK: {len(batches)} 批 / {tot} 键')
    for i, b in enumerate(batches, 1):
        d = Counter(x['部门'] for x in b)
        libs = Counter(x['数据库名'] for x in b)
        print(f'  批{i:02d}: {len(b)}表', dict(d), dict(libs))


SUBJECTS = ['系统管理员', '系统开发人员', '系统自动', '智能体agent',
            '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
            '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
            '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
            '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
            '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员', '商品主管']
SUBJ_PAT = re.compile('^(' + '|'.join(sorted(SUBJECTS, key=len, reverse=True)) + ')')


def validate(repo):
    import glob
    base = f'{repo}/{TASK}'
    # 机械真源：键清单
    with open(f'{base}/输入/898键清单.csv', encoding='utf-8-sig') as f:
        keylist = list(csv.DictReader(f))
    mech = {(r['表名'], r['数据库名'].lower()): r for r in keylist}
    # 重判层产物
    drafts, files, fix_seen = {}, sorted(glob.glob(f'{base}/审计/_批/批*_出.jsonl')), set()
    if not files:
        die(2, '无批出件')
    bad_json = []
    for p in files:
        for ln, line in enumerate(open(p, encoding='utf-8'), 1):
            line = line.strip().lstrip('﻿')
            if not line:
                continue
            try:
                d = json.loads(line)
            except Exception as e:
                bad_json.append((p, ln, str(e)))
                continue
            k = (d.get('表名', ''), str(d.get('数据库名', '')).lower())
            drafts[k] = d
    # 归并修复覆写层（跨库同构组 BI 根名/判定统一；工作件=归并修复工作件.json 机械生成的同构分裂组）
    fixp = f'{base}/审计/_批/归并修复_出.jsonl'
    fix_n = 0
    fix_log = []
    if os.path.exists(fixp):
        for ln, line in enumerate(open(fixp, encoding='utf-8'), 1):
            line = line.strip().lstrip('﻿')
            if not line:
                continue
            d = json.loads(line)
            k = (d['表名'], str(d['数据库名']).lower())
            if k not in drafts:
                die(2, f'归并修复行 {ln} 键 {k} 不在 898 键集')
            if k in fix_seen:
                die(2, f'归并修复重复键 {k}')
            fix_seen.add(k)
            before = drafts[k]
            for col in ('所属BI业务项', '是否非业务表', '表的作用', '一句话业务场景'):
                if before[col] != d[col]:
                    fix_log.append([f'{k[0]}@{k[1]}', col, before[col], d[col],
                                    d.get('依据说明', '')])
            drafts[k] = d
            fix_n += 1
    # QC 必改修复覆写层（fixqc 产物，全行快照；逐格 diff 由修复记录_QC必改 承载）
    qcfixp = f'{base}/审计/_批/QC必改修复_出.jsonl'
    qcfix_n = 0
    if os.path.exists(qcfixp):
        for ln, line in enumerate(open(qcfixp, encoding='utf-8'), 1):
            line = line.strip().lstrip('﻿')
            if not line:
                continue
            d = json.loads(line)
            k = (d['表名'], str(d['数据库名']).lower())
            if k not in drafts:
                die(2, f'QC必改修复行 {ln} 键 {k} 不在 898 键集')
            drafts[k] = d
            qcfix_n += 1
    checks = []

    def chk(aid, name, ok, note=''):
        checks.append([aid, name, 'PASS' if ok else 'FAIL', note])
        return ok

    chk('V0', 'JSONL 全部可解析', not bad_json, f'坏行 {len(bad_json)}: {bad_json[:3]}')
    chk('V1', '行数对账=898（键集与键清单全等、无重复）',
        len(drafts) == REG['keys'] and set(drafts) == set(mech),
        f'实得 {len(drafts)}；缺 {len(set(mech) - set(drafts))} 多 {len(set(drafts) - set(mech))}')
    JCOLS = ['所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用', '一句话业务场景',
             '是否非业务表', '依据分级', '依据说明']
    empt = [(k, c) for k, d in drafts.items() for c in JCOLS if not str(d.get(c, '')).strip()]
    chk('V2', '八个判定字段全量非空', not empt, f'空值 {len(empt)}: {empt[:5]}')
    bad_flag = [k for k, d in drafts.items() if d.get('是否非业务表') not in ('是', '否')]
    chk('V3', '是否非业务表∈{是,否}', not bad_flag, f'越界 {bad_flag[:5]}')
    excl = [(k, d.get('是否非业务表'), d.get('所属BI业务项')) for k, d in drafts.items()
            if (d.get('是否非业务表') == '是') != (d.get('所属BI业务项') == '无（技术实现表）')]
    chk('V4', '互斥硬规则：非业务=是 ⇔ BI=无（技术实现表）', not excl, f'违例 {len(excl)}: {excl[:5]}')
    bad_subj = [(k, d.get('一句话业务场景', '')[:30]) for k, d in drafts.items()
                if not SUBJ_PAT.match(d.get('一句话业务场景', ''))]
    chk('V5', '场景句主语∈五类（含31岗位白名单）且句首', not bad_subj, f'违例 {len(bad_subj)}: {bad_subj[:5]}')
    bad_pat = [k for k, d in drafts.items()
               if '在' not in d.get('一句话业务场景', '') or '，用于' not in d.get('一句话业务场景', '')]
    chk('V6', '场景句含句式骨架「在…，用于…」', not bad_pat, f'违例 {len(bad_pat)}: {bad_pat[:5]}')
    bad_grade = [k for k, d in drafts.items() if d.get('依据分级') not in ('A', 'B', 'C')]
    chk('V7', '依据分级∈{A,B,C}（C 类可一键筛选）', not bad_grade, f'越界 {bad_grade[:5]}')
    # 先例等级与证据链一致性（A 需同名/同族先例登记；C 需 R-P 规则号；B 需同库上下文）
    a_files = sorted(glob.glob(f'{base}/审计/_批/批*.json'))
    ctxmap = {}
    for p in a_files:
        for c in json.load(open(p, encoding='utf-8')):
            ctxmap[(c['表名'], c['数据库名'].lower())] = c
    bad_a = [k for k, d in drafts.items() if d['依据分级'] == 'A' and
             not ctxmap[k]['同名基线先例'] and not ctxmap[k]['同库同族基线先例']]
    chk('V8', 'A 级必有同名/同族基线先例（防虚标）', not bad_a, f'虚标 {bad_a[:5]}')
    bad_c = [k for k, d in drafts.items() if d['依据分级'] == 'C' and 'R-P' not in d['依据说明']]
    chk('V9', 'C 级依据说明必含 R-P 规则号', not bad_c, f'违例 {len(bad_c)}: {bad_c[:5]}')
    bad_b = [k for k, d in drafts.items() if d['依据分级'] == 'B' and
             ('同库' not in d['依据说明'] or not ctxmap[k]['同库基线表名样例'])]
    chk('V10', 'B 级必有同库基线上下文且说明注明', not bad_b, f'违例 {len(bad_b)}: {bad_b[:5]}')
    bad_c_ctx = [k for k, d in drafts.items() if d['依据分级'] != 'C' and ctxmap[k]['同库基线表名样例'] == []
                 and not ctxmap[k]['同名基线先例']]
    chk('V11', '无任何先例上下文的键必须为 C（防高估）', not bad_c_ctx, f'高估 {bad_c_ctx[:5]}')
    # 所属系统提示合规
    bad_sys = [(k, d.get('所属系统')) for k, d in drafts.items()
               if ctxmap[k]['所属系统提示(主源同源基线)'] and
               d.get('所属系统') not in ctxmap[k]['所属系统提示(主源同源基线)']]
    chk('V12', '主源同源基线有系统提示时逐字取提示值', not bad_sys, f'违例 {len(bad_sys)}: {bad_sys[:5]}')
    # 同族变体组 BI 根名统一
    fam_bad = []
    fam_groups = defaultdict(list)
    for k, c in ctxmap.items():
        for v in c['同族变体组(898内)']:
            fam_groups[(c['数据库名'].lower(), v)].append(k)
    for (db, v), ks in fam_groups.items():
        roots = {re.sub(r'（[^（）]*）', '', drafts[k]['所属BI业务项']).strip() for k in ks}
        if len(roots) > 1:
            fam_bad.append(((db, v), sorted(roots), [k[0] for k in ks]))
    chk('V13', '同族变体组 BI 根名统一', not fam_bad, f'分裂 {len(fam_bad)}: {fam_bad[:3]}')
    # 主体字段支撑（业务表需字段形态证据；与 A10 同口径。模式为启发式：弱证据键披露供 QC 复核，不阻断）
    weak = [k for k, d in drafts.items() if d['是否非业务表'] == '否' and
            not any(ctxmap[k][m] for m in ('度量类', '日期类', '主体类', '内容类'))]
    checks.append(['V14', '业务表字段形态支撑≥1（弱证据披露不阻断）', '披露' if weak else 'PASS',
                   f'弱证据 {len(weak)}: {[k[0] for k in weak[:8]]}'])
    chk('V15', '归并修复覆写行数=工作件成员数（85）且键无重复越界', fix_n == 85, f'实得 {fix_n}')
    chk('V15b', f'QC必改修复覆写=全行快照 898 行（fixqc 产物）', qcfix_n in (0, REG['keys']),
        f'实得 {qcfix_n}')
    # 跨库同构同名组：逐对口径（QC 必改③——组内任两成员字段集相等即同构对；整组全等口径会漏混合组）
    name_grps = defaultdict(list)
    for (t, dbl) in mech:
        name_grps[t.lower()].append((t, dbl))
    iso_pairs, iso_bad = 0, []
    for n, ks in name_grps.items():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                if {x['e'].lower() for x in ctxmap[ks[i]]['字段清单']} == \
                   {x['e'].lower() for x in ctxmap[ks[j]]['字段清单']}:
                    iso_pairs += 1
                    ra = re.sub(r'（[^（）]*）', '', drafts[ks[i]]['所属BI业务项']).strip()
                    rb = re.sub(r'（[^（）]*）', '', drafts[ks[j]]['所属BI业务项']).strip()
                    fa, fb = drafts[ks[i]]['是否非业务表'], drafts[ks[j]]['是否非业务表']
                    if ra != rb or fa != fb:
                        iso_bad.append((n, ks[i][1], ks[j][1], ra, rb, fa, fb))
    chk('V16', f'跨库同构逐对根名/判定统一（同构对 {iso_pairs}，skill §2.4；QC C3a 同口径）',
        not iso_bad, f'违例 {len(iso_bad)}: {iso_bad[:4]}')
    # 同库同源所属系统唯一（QC 必改②；按(库,主源)分组＝retail_pgs 式源驱动差异天然豁免）
    sysgrp = defaultdict(Counter)
    for k, m in mech.items():
        sysgrp[(k[1], m['主源数据源名称'])][drafts[k]['所属系统']] += 1
    sys_bad = [g for g, c in sysgrp.items() if len(c) > 1]
    chk('V17', '同库同源「所属系统」唯一（QC C1b 同口径，基线 593 零违例口径）',
        not sys_bad, f'违例 {len(sys_bad)}: {[(g[0], dict(c)) for g, c in sysgrp.items() if g in sys_bad]}')

    failed = [c for c in checks if c[2] == 'FAIL']
    if failed:
        for c in failed:
            print('FAIL', c[0], c[1], c[3][:200])
        die(1, f'断言 {len(failed)} 项 FAIL，禁止合成')
    # ---- 合成 ----
    prod_rows = []
    for (t, dbl), m in sorted(mech.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        d = drafts[(t, dbl)]
        prod_rows.append({'表英文名称': m['表名'], '表中文名称': m['表中文名(本列采用)'],
                          '所属系统': d['所属系统'], '所属系统的功能模块': d['所属系统的功能模块'],
                          '所属BI业务项': d['所属BI业务项'], '表的作用': d['表的作用'],
                          '一句话业务场景': d['一句话业务场景'], '是否非业务表': d['是否非业务表'],
                          '数据库名': m['数据库名'], '数据源名称': m['主源数据源名称'],
                          '依据分级': d['依据分级'], '依据说明': d['依据说明']})
    p = f'{base}/产物/环节3-4_表画像_无基线外表扩范围.csv'
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=PROD_COLS)
        w.writeheader()
        w.writerows(prod_rows)
    # 逐表判定证据
    ev_rows = []
    for (t, dbl), m in sorted(mech.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        d, c = drafts[(t, dbl)], ctxmap[(t, dbl)]
        ev_rows.append({'数据库名': m['数据库名'], '表英文名称': m['表名'],
                        '表中文名称': m['表中文名(本列采用)'],
                        '画像基线来源': '无基线（本环节重判）', '字段数(主源口径)': m['字段数(主源口径)'],
                        '度量类字段数': c['度量类'], '日期类字段数': c['日期类'],
                        '业务主体字段数': c['主体类'], '内容承载字段数': c['内容类'],
                        '所属BI业务项': d['所属BI业务项'], '是否非业务表': d['是否非业务表'],
                        '字段形态证据': f"度量×{c['度量类']}/日期×{c['日期类']}/主体×{c['主体类']}/内容×{c['内容类']}",
                        '判定支撑': d['依据说明'],
                        '依据分级': d['依据分级'],
                        '同名基线先例': '；'.join(x['键'] for x in c['同名基线先例']) or '-',
                        '同库同族基线先例': '；'.join(x['键'] for x in c['同库同族基线先例']) or '-',
                        '同库基线表数': str(len(c['同库基线表名样例']))})
    p2 = f'{base}/审计/逐表判定证据_环节3-4_表画像_无基线外表扩范围.csv'
    with open(p2, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(ev_rows[0].keys()))
        w.writeheader()
        w.writerows(ev_rows)
    # 自检记录
    gc = Counter(d['依据分级'] for d in drafts.values())
    bc = Counter(d['是否非业务表'] for d in drafts.values())
    biz_bis = {re.sub(r'（[^（）]*）', '', d['所属BI业务项']).strip()
               for d in drafts.values() if d['是否非业务表'] == '否'}
    subj = Counter(SUBJ_PAT.match(d['一句话业务场景']).group(1) for d in drafts.values())
    p3 = f'{base}/审计/自检记录_环节3-4_表画像_无基线外表扩范围.csv'
    with open(p3, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['断言号', '名称', '结果', '说明'])
        w.writerows(checks)
        w.writerow([])
        w.writerow(['# 统计', '值'])
        w.writerow(['产物行数', len(prod_rows)])
        w.writerow(['业务表', bc.get('否', 0)])
        w.writerow(['非业务表', bc.get('是', 0)])
        w.writerow(['依据分级', dict(sorted(gc.items()))])
        w.writerow(['BI 字符串数（业务表）', len({d['所属BI业务项'] for d in drafts.values() if d['是否非业务表'] == '否'})])
        w.writerow(['BI 归并根数', len(biz_bis)])
        w.writerow(['主语分布', dict(subj.most_common())])
        w.writerow(['同族变体组数', len(fam_groups)])
        w.writerow(['# 多源/空源披露（正本=输入/898键清单.csv 他源数据源名称/空源名行数列）',
                    '键数'])
        w.writerow(['键内多源键', sum(1 for m in mech.values() if m['他源数据源名称'])])
        w.writerow(['含空源名行键', sum(1 for m in mech.values() if int(m['空源名行数']) > 0)])
        w.writerow(['产物数据源名称=主源口径（MUL-28 链 A9 同法）', '他源不入列、清单披露'])
    # 同族与跨库归并校验（898 内：变体组字段diff＋跨库同名组；BI 根名一致性＋字段集差异登记）
    def fldset(t, dbl):
        return {x['e'].lower() for x in ctxmap[(t, dbl)]['字段清单']}
    grp_rows = []
    for (db, v), ks in sorted(fam_groups.items()):
        roots = {re.sub(r'（[^（）]*）', '', drafts[k]['所属BI业务项']).strip() for k in ks}
        # 字段集两两 diff（组内首表为基准）
        base_k = ks[0]
        diffs = []
        for k in ks[1:]:
            a, b = fldset(*base_k), fldset(*k)
            diffs.append(f'{base_k[0]}↔{k[0]}: Δ{len(a ^ b)}（{"+".join(sorted(a - b))[:60]}｜{"+".join(sorted(b - a))[:60]}）'
                         if a != b else f'{base_k[0]}↔{k[0]}: 同构')
        grp_rows.append(['同族变体组', f'{db}|{v}', '；'.join(k[0] for k in ks),
                         '统一' if len(roots) == 1 else f'分裂{len(roots)}',
                         '；'.join(diffs)])
    name_groups = defaultdict(list)
    for (t, dbl) in mech:
        name_groups[t.lower()].append((t, dbl))
    for n, ks in sorted(name_groups.items()):
        if len(ks) > 1:
            roots = {re.sub(r'（[^（）]*）', '', drafts[k]['所属BI业务项']).strip() for k in ks}
            grp_rows.append(['跨库同名组', n, '；'.join(f'{t}@{db}' for t, db in ks),
                             '统一' if len(roots) == 1 else f'分裂{len(roots)}',
                             '；'.join(f'{ks[0][0]}↔{k[0]}@{k[1]}: Δ{len(fldset(*ks[0]) ^ fldset(*k))}'
                                       for k in ks[1:])])
    p4 = f'{base}/审计/同族与跨库归并校验_环节3-4_表画像_无基线外表扩范围.csv'
    with open(p4, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['组类型', '组键', '成员', 'BI根名一致性', '字段集diff'])
        w.writerows(grp_rows)
    print(f'  同族/跨库组 {len(grp_rows)} 组 → {p4}')
    # 修复记录（跨库同构归并，前后值留痕）
    if fix_log:
        p5 = f'{base}/审计/修复记录_跨库同构归并_环节3-4_无基线外表扩范围.csv'
        with open(p5, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f)
            w.writerow(['键', '变更列', '修复前值', '修复后值', '依据说明'])
            w.writerows(fix_log)
        print(f'  归并修复记录 {len(fix_log)} 格 → {p5}')

    print(f'validate OK: 产物 {len(prod_rows)} 行 → {p}')
    print(f'  业务/非业务: {bc.get("否", 0)}/{bc.get("是", 0)}  依据分级: {dict(sorted(gc.items()))}')
    print(f'  BI字符串 {len({d["所属BI业务项"] for d in drafts.values() if d["是否非业务表"] == "否"})} / 归并根 {len(biz_bis)}')
    print(f'  断言 {len(checks)} 项全 PASS')


def _load_drafts(base):
    """批出件 + 归并修复层 → 草稿字典与字段集上下文。"""
    import glob as _g
    drafts = {}
    for p in sorted(_g.glob(f'{base}/审计/_批/批*_出.jsonl')):
        for line in open(p, encoding='utf-8'):
            line = line.strip().lstrip('﻿')
            if not line:
                continue
            r = json.loads(line)
            drafts[(r['表名'], str(r['数据库名']).lower())] = r
    fixp = f'{base}/审计/_批/归并修复_出.jsonl'
    if os.path.exists(fixp):
        for line in open(fixp, encoding='utf-8'):
            line = line.strip().lstrip('﻿')
            if not line:
                continue
            r = json.loads(line)
            drafts[(r['表名'], str(r['数据库名']).lower())] = r
    ctx = {}
    for p in sorted(_g.glob(f'{base}/审计/_批/批*.json')):
        for c in json.load(open(p, encoding='utf-8')):
            ctx[(c['表名'], c['数据库名'].lower())] = {x['e'].lower() for x in c['字段清单']}
    return drafts, ctx


def bi_root_name(bi):
    return re.sub(r'（[^（）]*）', '', bi).strip()


def fixqc(repo):
    """QC 必改①②⑤（评论 01a1ac3b）：①跨库同构（逐对字段集相等）同名组 BI 根名统一；
    ②同库同源「所属系统」归一（retail_pgs 式源驱动差异天然豁免=按(库,主源)分组）；
    ⑤BRAND_UNIT@retail_nc 依据说明尖括号笔误。判定/作用/场景句零改动。"""
    base = f'{repo}/{TASK}'
    with open(f'{base}/输入/898键清单.csv', encoding='utf-8-sig') as f:
        keylist = list(csv.DictReader(f))
    mech = {(r['表名'], r['数据库名'].lower()): r for r in keylist}
    drafts, ctx = _load_drafts(base)
    if set(drafts) != set(mech):
        die(2, f'草稿键集 {len(drafts)} != 键清单 {len(mech)}')

    out_log = []  # (键, 列, 前值, 后值, 说明)

    # ---- 必改①：逐对同构 → 连通分量 → 根名统一 ----
    name_grps = defaultdict(list)
    for k in mech:
        name_grps[k[0].lower()].append(k)
    adj = defaultdict(set)
    npairs = 0
    for n, ks in name_grps.items():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                if ctx[ks[i]] == ctx[ks[j]]:
                    npairs += 1
                    adj[ks[i]].add(ks[j])
                    adj[ks[j]].add(ks[i])
    # 连通分量（仅由同构边构成）
    comps, seen = [], set()
    for k in adj:
        if k in seen:
            continue
        stack, comp = [k], []
        seen.add(k)
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        comps.append(comp)
    # 全局根名频次（canonical 平票参照）
    gfreq = Counter(bi_root_name(d['所属BI业务项']) for d in drafts.values()
                    if d['是否非业务表'] == '否')
    root_fixed = 0
    for comp in comps:
        roots = {bi_root_name(drafts[k]['所属BI业务项']) for k in comp}
        if len(roots) <= 1:
            continue
        flags = {drafts[k]['是否非业务表'] for k in comp}
        if len(flags) > 1:
            die(2, f'同构分量判定不一致（必改①前置）: {comp}')
        cnt = Counter(bi_root_name(drafts[k]['所属BI业务项']) for k in comp)
        canon = sorted(cnt, key=lambda r: (-cnt[r], -gfreq.get(r, 0), r))[0]
        for k in comp:
            d = drafts[k]
            old = d['所属BI业务项']
            if bi_root_name(old) == canon:
                continue
            ann = re.search(r'（[^（）]*）\s*$', old)
            new = canon + (ann.group(0) if ann else '')
            out_log.append((f'{k[0]}@{k[1]}', '所属BI业务项', old, new,
                            f'QC必改①：同构对根名统一（分量{len(comp)}键，规范根={canon}）'))
            d['所属BI业务项'] = new
            d['依据说明'] = d['依据说明'] + f'；QC①同构根名统一（原根「{bi_root_name(old)}」）'
            root_fixed += 1

    # ---- 必改②：同库同源「所属系统」归一（(库,主源) 分组众数；平票取全局更短+字典序） ----
    sysgrp = defaultdict(Counter)
    for k, m in mech.items():
        sysgrp[(k[1], m['主源数据源名称'])][drafts[k]['所属系统']] += 1
    sys_fixed = 0
    for g, c in sysgrp.items():
        if len(c) <= 1:
            continue
        canon = sorted(c, key=lambda s: (-c[s], len(s), s))[0]
        for k, m in mech.items():
            if (k[1], m['主源数据源名称']) != g:
                continue
            d = drafts[k]
            old = d['所属系统']
            if old == canon:
                continue
            out_log.append((f'{k[0]}@{k[1]}', '所属系统', old, canon,
                            f'QC必改②：同库同源系统名归一（组计数{dict(c)}）'))
            d['所属系统'] = canon
            d['依据说明'] = d['依据说明'] + f'；QC②系统名归一（原「{old}」）'
            sys_fixed += 1

    # ---- 必改⑤：尖括号笔误（BRAND_UNIT@retail_nc 依据说明「<键>」→「键」引号规范化） ----
    typo_fixed = 0
    for k, d in drafts.items():
        if k != ('BRAND_UNIT', 'retail_nc'):
            continue
        m5 = re.search(r'<([^<>]{1,60})>', d['依据说明'])
        if m5:
            new = d['依据说明'].replace(f'<{m5.group(1)}>', f'「{m5.group(1)}」')
            out_log.append((f'{k[0]}@{k[1]}', '依据说明', d['依据说明'], new,
                            'QC必改⑤：尖括号笔误规范化（<键>→「键」）'))
            d['依据说明'] = new
            typo_fixed += 1

    # ---- 出件：QC必改修复_出.jsonl（全行快照，仅上述三列域变更） ----
    order = sorted(mech, key=lambda k: (k[1], k[0]))
    with open(f'{base}/审计/_批/QC必改修复_出.jsonl', 'w', encoding='utf-8') as f:
        for k in order:
            f.write(json.dumps(drafts[k], ensure_ascii=False) + '\n')
    p = f'{base}/审计/修复记录_QC必改_环节3-4_无基线外表扩范围.csv'
    with open(p, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['键', '变更列', '修复前值', '修复后值', '修复说明'])
        w.writerows(out_log)
    print(f'fixqc OK: 同构对 {npairs}，根名统一 {root_fixed} 行；系统名归一 {sys_fixed} 行；笔误 {typo_fixed} 行')
    print(f'  修复记录 {len(out_log)} 格 → {p}')
    print(f'  全行快照 → {base}/审计/_批/QC必改修复_出.jsonl')


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ('step0', 'prep', 'validate', 'fixqc'):
        die(2, __doc__)
    repo = sys.argv[2].rstrip('/')
    {'step0': step0, 'prep': prep, 'validate': validate, 'fixqc': fixqc}[sys.argv[1]](repo)


if __name__ == '__main__':
    main()
