#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""域上下文包 V2（成本优化 4.5 落地版）：同域多批共享「域级档信号 + 锚点 + 目录索引 + 语境词表」，批间不重建。

V2 相对 V1 的改动（2026-11-09）：
  V1 只登记 4 个共享源文件的 md5（9 个域内容几乎相同，无域内信号，无法支撑派发）；
  V2 按域落盘真实域内信号：614 锚点（L2/L3 清单）、在挂目录索引（L3 路径 → L4 实体 → 属性数）、
  词根词典引用、缺口清单（614 有目录无 / 目录有 614 无 / 缺词典）。版本号由内容确定性计算（重建幂等）。

用法:
  python3 域上下文包.py build <域>|all     # 建包（all=按 614 权威源的 9 个 L1 全量重建）
  python3 域上下文包.py verify <域>|all    # 校验包与源文件/索引一致（漂移≠0 须重建）
  python3 域上下文包.py show <域>|all      # 显示包摘要（供派发单引用）
"""
import sys, json, os, hashlib, glob, datetime, csv, collections

REPO = '/home/knodo/catalog-workspace'
PKG_DIR = os.path.join(REPO, '04_知识', '域上下文包')
IDX_DIR = os.path.join(PKG_DIR, 'index')
ANCHOR_XLSX = '04_知识/平台四目录/业务对象20261105.xlsx'
CATALOG_XLSX = '04_知识/平台四目录/业务目录.xlsx'
DICT_DIR = '04_知识/词根词典'
RULES = [
    ('命名治理规则', '05_技能底稿/命名治理规则.md', 'K16'),
    ('通用执行纪律', '05_技能底稿/通用执行纪律.md', 'R-U'),
]


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()[:12]


def load_anchor():
    """614 权威源 → {L1: {'L2': Counter, 'L3': [ {L2, L3, 定义摘要, 归口部门} ], 'L2-1': [...]}}"""
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, ANCHOR_XLSX), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    data = collections.OrderedDict()
    for r in it:
        l1 = (r[ix['*L1']] or '').strip()
        if not l1:
            continue
        d = data.setdefault(l1, {'L2': collections.Counter(), 'L3': [], 'L21': collections.Counter()})
        l2 = (r[ix['*L2']] or '').strip()
        l3 = (r[ix['*L3']] or '').strip()
        l21 = (r[ix['L2-1']] or '').strip()
        if l2:
            d['L2'][l2] += 1
        if l21:
            d['L21'][l21] += 1
        if l3:
            d['L3'].append({
                'L2': l2,
                'L3': l3,
                '定义': ((r[ix['业务对象的定义']] or '') if '业务对象的定义' in ix else '')[:120],
                '归口业务部门': (r[ix['归口业务部门']] or '') if '归口业务部门' in ix else '',
            })
    wb.close()
    return data


def load_catalog():
    """在挂目录 → {L1: {...}}
    路径层级口径（2026-11-09 实测）：`/业务数据目录/L1/L2/[L2-1/…]/L3`，深度 4-6 段；
    L2=parts[2]，L3=目录末段，L3路径=parts[2:]（含 L2-1 中间层时保留全路径）。
    """
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(REPO, CATALOG_XLSX), read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ic, ient = hdr.index('*所属目录'), hdr.index('*逻辑实体名称')
    out = {}
    for r in it:
        parts = [x for x in (r[ic] or '').split('/') if x]
        if len(parts) < 4 or parts[0] != '业务数据目录':
            continue
        l1, l2 = parts[1], parts[2]
        l3 = parts[-1]
        l3path = '/'.join(parts[2:])
        d = out.setdefault(l1, {'L3path': set(), 'L3': set(), 'L4': collections.Counter(),
                                'rows': 0, 'L2': set()})
        d['L3path'].add(l3path)
        d['L3'].add(l3)
        d['L2'].add(l2)
        d['L4'][(l2, l3path, (r[ient] or '').strip())] += 1
        d['rows'] += 1
    wb.close()
    return out


def git_commit(rel):
    """取某文件最近一次提交短哈希（规则版本口径）。"""
    import subprocess
    try:
        o = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h', '--', rel],
                           capture_output=True, text=True, timeout=20).stdout.strip()
        return o
    except Exception:
        return ''


def build_one(domain, anchor, catalog):
    a = anchor.get(domain, {'L2': collections.Counter(), 'L3': [], 'L21': collections.Counter()})
    c = catalog.get(domain, {'L3path': set(), 'L4': collections.Counter(), 'rows': 0, 'L2': set()})

    a_l3 = [x['L3'] for x in a['L3']]
    a_l3_set = set(a_l3)
    cat_l3_names = {p.split('/')[1] for p in c['L3path']}

    # ---- 索引 CSV：域内 L4 实体（供 L4 同名预检/归并复用）
    os.makedirs(IDX_DIR, exist_ok=True)
    idx_rel = f'04_知识/域上下文包/index/{domain}_L4索引.csv'
    idx_path = os.path.join(REPO, idx_rel)
    with open(idx_path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['L1数据域', 'L2数据主题', 'L3业务对象', 'L4逻辑实体', 'L5属性数'])
        for (l2, l3, ent), n in sorted(c['L4'].items(), key=lambda kv: (-kv[1], kv[0])):
            w.writerow([domain, l2, l3, ent, n])

    # ---- 缺口
    gaps = []
    unmounted = sorted(a_l3_set - cat_l3_names)
    if unmounted:
        gaps.append({'类型': '614有锚点但目录未挂L3', '数量': len(unmounted), '样例': unmounted[:10]})
    extra = sorted(cat_l3_names - a_l3_set)
    if extra:
        gaps.append({'类型': '目录有L3但614无锚点（夹带新增候选）', '数量': len(extra), '样例': extra[:10]})
    dict_rel = f'{DICT_DIR}/词根词典_{domain}.csv'
    dict_path = os.path.join(REPO, dict_rel)
    dict_info = None
    if os.path.exists(dict_path):
        with open(dict_path, encoding='utf-8-sig') as f:
            n = sum(1 for _ in f) - 1
        dict_info = {'文件': dict_rel, 'md5': md5(dict_path), '条数': n}
    else:
        gaps.append({'类型': '缺语境词表（词根词典未建）', '数量': 1,
                     '样例': [f'04_知识/词根词典/词根词典_{domain}.csv 不存在']})

    # ---- 源文件（共享规则 + 本域索引 + 本域词典）
    sources = []
    for name, rel, _ in RULES:
        p = os.path.join(REPO, rel)
        if os.path.exists(p):
            sources.append({'名': name, '路径': rel, 'md5': md5(p), '字节': os.path.getsize(p)})
    for name, rel in (('614权威源', ANCHOR_XLSX), ('业务目录', CATALOG_XLSX)):
        p = os.path.join(REPO, rel)
        sources.append({'名': name, '路径': rel, 'md5': md5(p), '字节': os.path.getsize(p)})
    sources.append({'名': '本域L4索引', '路径': idx_rel, 'md5': md5(idx_path), '字节': os.path.getsize(idx_path)})
    if dict_info:
        sources.append({'名': '本域词根词典', '路径': dict_rel, 'md5': dict_info['md5'],
                        '字节': os.path.getsize(dict_path)})

    rules_ver = {name: f'{tag}@{git_commit(rel)}' for name, rel, tag in RULES}

    payload = {
        '域': domain,
        '包规格': 'V2（域级档信号+锚点+目录索引+语境词表）',
        '适用站': ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10'],
        '规则版本': rules_ver,
        '锚点': {
            'L1': domain,
            'L2清单': [{'L2': k, 'L3数': v} for k, v in a['L2'].most_common()],
            'L2数量': len(a['L2']),
            'L2_1数量': len(a['L21']),
            'L3清单': a_l3,
            'L3数量': len(a_l3),
        },
        '在挂目录索引': {
            '索引文件': idx_rel,
            'L3路径数': len(c['L3path']),
            'L4实体数': len(c['L4']),
            'L5属性行数': c['rows'],
            'L2覆盖数': len(c['L2']),
        },
        '语境词表': dict_info or {'状态': '缺失'},
        '域级档': {'状态': '未按域落盘（S0 站产物尚无域级档）；本包以 614 锚点+在挂目录索引替代域内信号，S0 落盘后按同域重建'},
        '缺口': gaps,
    }

    ver_src = json.dumps({
        '源': [(s['名'], s['md5']) for s in sources],
        '锚点': [payload['锚点']['L3清单'], payload['锚点']['L2数量']],
        '计数': [payload['在挂目录索引']['L3路径数'], payload['在挂目录索引']['L4实体数'], payload['在挂目录索引']['L5属性行数']],
        '规则版本': rules_ver,
    }, ensure_ascii=False, sort_keys=True)
    ver = hashlib.md5(ver_src.encode()).hexdigest()[:10]

    pkg = {'域': domain, '版本': ver, '生成时间': datetime.datetime.now().isoformat(timespec='seconds'),
           '源文件': sources, **{k: v for k, v in payload.items() if k != '域'}}
    out = os.path.join(PKG_DIR, f'{domain}.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(pkg, f, ensure_ascii=False, indent=1)
    return pkg, out


def domains():
    return list(load_anchor().keys())


def build(target):
    anchor, catalog = load_anchor(), load_catalog()
    tgts = list(anchor.keys()) if target == 'all' else [target]
    for d in tgts:
        pkg, out = build_one(d, anchor, catalog)
        print(f'包已建: {out} | 版本 {pkg["版本"]} | L3 {pkg["锚点"]["L3数量"]} | '
              f'在挂L4 {pkg["在挂目录索引"]["L4实体数"]} | 属性 {pkg["在挂目录索引"]["L5属性行数"]} | '
              f'源 {len(pkg["源文件"])} 件 | 缺口 {len(pkg["缺口"])} 类')


def verify(target):
    tgts = domains() if target == 'all' else [target]
    bad = 0
    for d in tgts:
        p = os.path.join(PKG_DIR, f'{d}.json')
        if not os.path.exists(p):
            print(f'✗ {d}: 包不存在，先 build'); bad += 1; continue
        pkg = json.load(open(p, encoding='utf-8'))
        drift = []
        for f in pkg['源文件']:
            fp = os.path.join(REPO, f['路径'])
            if not os.path.exists(fp) or md5(fp) != f['md5']:
                drift.append(f['路径'])
        # 结构断言：索引行数 == L4 实体数；锚点 L3 数与清单一致
        idx = os.path.join(REPO, pkg['在挂目录索引']['索引文件'])
        n_idx = sum(1 for _ in open(idx, encoding='utf-8-sig')) - 1 if os.path.exists(idx) else -1
        struct = (n_idx == pkg['在挂目录索引']['L4实体数']
                  and len(pkg['锚点']['L3清单']) == pkg['锚点']['L3数量'])
        print(f'{"✓" if not drift and struct else "✗"} {d}: 版本 {pkg["版本"]} | 漂移 {len(drift)} 件 | 索引行 {n_idx}/L4 {pkg["在挂目录索引"]["L4实体数"]} | 结构断言 {"PASS" if struct else "FAIL"}')
        for x in drift:
            print('    ✗ 漂移:', x)
        if drift or not struct:
            bad += 1
    print(f'合计 {len(tgts)} 域 | 通过 {len(tgts)-bad} | 不通过 {bad}')
    sys.exit(1 if bad else 0)


def show(target):
    tgts = domains() if target == 'all' else [target]
    for d in tgts:
        p = os.path.join(PKG_DIR, f'{d}.json')
        if not os.path.exists(p):
            print(f'{d}: 包不存在'); continue
        pkg = json.load(open(p, encoding='utf-8'))
        g = pkg['缺口']
        print(f'{d} | 版本 {pkg["版本"]} | L2 {pkg["锚点"]["L2数量"]} | L3 {pkg["锚点"]["L3数量"]} | '
              f'在挂L3路径 {pkg["在挂目录索引"]["L3路径数"]} | L4 {pkg["在挂目录索引"]["L4实体数"]} | '
              f'属性 {pkg["在挂目录索引"]["L5属性行数"]} | 词根 {pkg["语境词表"].get("条数","缺")} | 缺口 {len(g)} 类')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    {'build': build, 'verify': verify, 'show': show}[sys.argv[1]](sys.argv[2])
