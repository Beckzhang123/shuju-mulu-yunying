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
    # 切批：部门→库 聚簇，批上限 75
    order = {'财务系统部': 0, '供应链系统部': 1, '电商系统部': 2, '零售系统部': 3,
             '办公系统部': 4, '商品系统部': 5, '技术中台部': 6}
    clusters = defaultdict(list)
    for c in ctx:
        clusters[(order.get(c['部门'], 9), c['部门'], c['数据库名'].lower())].append(c)
    batches, cur, cur_sig = [], [], None
    LIMIT = 75
    for sig in sorted(clusters):
        for c in clusters[sig]:
            if cur and (len(cur) >= LIMIT or (cur_sig[:2] != sig[:2] and len(cur) >= 40)):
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


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ('step0', 'prep'):
        die(2, __doc__)
    repo = sys.argv[2].rstrip('/')
    {'step0': step0, 'prep': prep}[sys.argv[1]](repo)


if __name__ == '__main__':
    main()
