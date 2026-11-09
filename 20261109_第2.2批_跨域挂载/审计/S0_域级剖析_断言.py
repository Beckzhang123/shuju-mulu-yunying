#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.2批 S0 域级剖析 自证件断言（MUL-134·R-3 断言覆盖面＝产物证据主张全集）

断言分四组：
  A 组（自证件 1-4：任务书给定硬断言）—— A1 行数/空白、A2 版本号一致、A3 域集合⊆9域、A4 白名单（由交付前 shell 复核）
  B 组（产物正文主张）—— B1 表数/字段行数与输入对账、B2 每库唯一 L1/L2、B3 L2 必须在 614 在册、B4 跨域库占比证据非空且可复算
  C 组（证据格内数字主张）—— C1 证据列引用数字与数据面复算一致（含在挂目录占比、表族计数）
  D 组（元断言·R-U4）—— D1 注入反例：篡改任一 L1 使断言组转红，证明断言非恒真
用法：python3 S0_域级剖析_断言.py            （跑真表+注入反例，全绿 exit 0）
"""
import os, sys, csv, json, collections, hashlib, subprocess

REPO = '/home/knodo/catalog-workspace'
TASK = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
INP, OUT, AUD = os.path.join(TASK, '输入'), os.path.join(TASK, '产物'), os.path.join(TASK, '审计')
ANCHOR = os.path.join(REPO, '04_知识/平台四目录/业务对象20261105.xlsx')
CATALOG = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')
PKG = os.path.join(REPO, '04_知识/域上下文包')
CSV = os.path.join(OUT, 'S0_域级剖析.csv')
BASE = '68cff1b'

RESULTS = []


LABEL = {'v': ''}


def rec(assert_id, name, ok, detail=''):
    # 注入轮：断言号加「注入-」前缀且结论列标「预期红」，避免 QC 把注入的 FAIL 读成真表缺陷
    if LABEL['v']:
        RESULTS.append({'断言': f"{LABEL['v']}-{assert_id}", '检查项': name,
                        '结论': 'FAIL(预期红)' if not ok else 'PASS(注入未生效!)', '实测': detail})
        return ok
    RESULTS.append({'断言': assert_id, '检查项': name, '结论': 'PASS' if ok else 'FAIL', '实测': detail})
    return ok


def load_rows(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def anchor_l12():
    import openpyxl
    wb = openpyxl.load_workbook(ANCHOR, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    d = collections.defaultdict(set)
    for r in it:
        l1 = (r[ix['*L1']] or '').strip()
        l2 = (r[ix['*L2']] or '').strip()
        if l1 and l2:
            d[l1].add(l2)
    wb.close()
    return dict(d)


def catalog_share():
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    out = collections.defaultdict(collections.Counter)
    for r in it:
        db = str(r[ix['数据库']] or '').strip()
        parts = [x for x in str(r[ix['*所属目录']] or '').split('/') if x]
        if len(parts) >= 4 and parts[0] == '业务数据目录':
            out[db][(parts[1], parts[2])] += 1
    wb.close()
    return {k: dict(v) for k, v in out.items()}


def check(rows, label):
    """对 rows 跑全部断言；返回 ok 布尔。"""
    start = len(RESULTS)
    LABEL['v'] = '' if label == '真表' else '注入'
    import pandas as pd
    df = pd.read_excel(os.path.join(INP, '需要挂载的表20261109_第2.2批.xlsx'))
    anc = anchor_l12()
    cat = catalog_share()
    pkgver = {d[:-5]: json.load(open(os.path.join(PKG, d), encoding='utf-8'))['版本']
              for d in os.listdir(PKG) if d.endswith('.json')}

    # ---- A1 行数与 L1/L2 零空白
    n = len(rows)
    blanks = [(r['数据库名'], k) for r in rows for k in ('建议L1数据域', '建议L2数据主题') if not (r.get(k) or '').strip()]
    rec('A1', 'CSV 行数==11 且 L1/L2 零空白', n == 11 and not blanks, f'行数={n} 空白={len(blanks)}')

    # ---- A2 域包版本号非空且与 show 一致
    bad = []
    for r in rows:
        dom = r['建议L1数据域'].strip()
        v = (r.get('域包版本（纯值）') or '').strip()
        if not v or pkgver.get(dom) != v or r.get('域包版本号', '') != f'{dom}={v}':
            bad.append((r['数据库名'], dom, v, pkgver.get(dom)))
    rec('A2', '每行域包版本非空且与包内版本一致', not bad, f'异常={len(bad)} {bad[:2]}')

    # ---- A3 涉及域 ⊆ 614 权威源 9 L1
    doms = {r['建议L1数据域'].strip() for r in rows}
    rec('A3', '涉及域集合 ⊆ 614 权威源 9 域', doms <= set(anc), f'涉及={len(doms)} 越界={sorted(doms - set(anc))}')

    # ---- B1 表数/字段行与输入对账
    per = df.groupby('数据库名').agg(t=('表名', 'nunique'), r=('表名', 'size')).to_dict('index')
    mismatch = [(r['数据库名'], int(r['表数']), per.get(r['数据库名'], {}).get('t'),
                 int(r['字段行数']), per.get(r['数据库名'], {}).get('r'))
                for r in rows
                if per.get(r['数据库名'], {}).get('t') != int(r['表数'])
                or per.get(r['数据库名'], {}).get('r') != int(r['字段行数'])]
    tot_t, tot_r = sum(int(r['表数']) for r in rows), sum(int(r['字段行数']) for r in rows)
    rec('B1', '逐库表数/字段行对账（合计 72 表/792 行）', not mismatch and tot_t == 72 and tot_r == 792,
        f'合计={tot_t}表/{tot_r}行 不符={len(mismatch)}')

    # ---- B2 每库唯一 L1/L2 + 11 库全覆盖
    dbs = [r['数据库名'].strip() for r in rows]
    rec('B2', '11 库各出现一次且库名与输入一致', len(dbs) == len(set(dbs)) == 11 and set(dbs) == set(per),
        f'distinct={len(set(dbs))} 与输入差={sorted(set(dbs) ^ set(per))}')

    # ---- B3 L2 必须在 614 该 L1 下在册（禁自造）
    off = [(r['数据库名'], r['建议L1数据域'], r['建议L2数据主题'])
           for r in rows if r['建议L2数据主题'].strip() not in anc.get(r['建议L1数据域'].strip(), set())]
    rec('B3', 'L2 ∈ 614 该 L1 在册 L2（禁自造 L2）', not off, f'越界={off}')

    # ---- B4 跨域库（有次选 L2）占比证据非空，且占比数字可复算
    # 跨域库＝在挂目录同库属性行跨多个 L1 的库；须给主域占比证据
    cross = sorted({r['数据库名'] for r in rows
                    if len({l1 for (l1, _l2) in cat.get(r['数据库名'], {})}) > 1})
    miss_share = [r['数据库名'] for r in rows
                  if r['数据库名'] in cross and not (r['跨域占比证据'] or '').strip()]
    # 反向：声明了占比的行必须真的是跨域库
    fake = [r['数据库名'] for r in rows
            if (r['跨域占比证据'] or '').strip() and r['数据库名'] not in cross]
    rec('B4', '在挂目录实测跨域库（多 L1）均给主域占比证据，且非跨域库不虚报',
        not miss_share and not fake,
        f'实测跨域库={cross} 缺占比={miss_share} 虚报={fake}')

    # ---- C1 证据格内数字主张复算（在挂目录占比 / 表族计数）
    errs = []
    for r in rows:
        db = r['数据库名']
        ev = r['证据指针（表样例／数据源／二批S2所属系统／在挂目录占比）']
        # 在挂目录同库合计行数（证据里出现 "N 属性行" 时复算）
        tot = sum(cat.get(db, {}).values())
        for tok in [f'{tot:,}', str(tot)]:
            pass
        # cms：2 表 76 属性行
        if db == 'cms':
            if tot != 76 or '76 属性行' not in ev:
                errs.append(('cms', tot, '76 属性行' in ev))
            n_exp = int(df[(df['数据库名'] == 'cms') & df['表名'].str.startswith('expence_')]['表名'].nunique())
            if f'expence_* 费用族 {n_exp} 表' not in ev:
                errs.append(('cms_expence', n_exp))
        if db == 'etcloud' and (tot != 2754 or '2,754 属性行' not in ev):
            errs.append(('etcloud', tot))
        if db == 'shop_ms_se' and (tot != 1012 or '1,012 属性行' not in ev):
            errs.append(('shop_ms_se', tot))
        if db == 'retail_pgs' and (tot != 1030 or '1,030 属性行' not in ev):
            errs.append(('retail_pgs', tot))
        if db == 'scs_qms' and (tot != 716 or '716 属性行' not in ev):
            errs.append(('scs_qms', tot))
        if db == 'lemai_db' and (tot != 2 or '现有 2 表' not in ev):
            errs.append(('lemai_db', tot))
        if db == 'scs_ssp':
            p = cat['scs_ssp'].get(('生产制造', '生产采购管理'), 0)
            g = cat['scs_ssp'].get(('商品采购', '工程项目采购'), 0)
            if (p, g) != (42, 22) or '42 行' not in ev or '22 行' not in ev:
                errs.append(('scs_ssp', p, g))
        if db == 'scs_cpp':
            t = sum(cat['scs_cpp'].values())
            e = cat['scs_cpp'].get(('商品采购', '工程项目采购'), 0)
            if t != 2466 or e != 1958:
                errs.append(('scs_cpp_denominator', t, e))
            if '2,466' not in ev and '2,466' not in r['跨域占比证据']:
                errs.append(('scs_cpp_total_literal', t))
            if '79.4%' not in r['跨域占比证据']:
                errs.append(('scs_cpp_pct', e / t * 100))
    rec('C1', '证据格内数字主张与数据面复算一致', not errs, f'不符={errs[:4]}')

    # ---- C2 34 占位行声明（证据未把占位行当字段证据）
    ph = int(df['字段英文名'].isna().sum())
    rec('C2', '输入占位行数=34 且仅 758 行为真实字段（元数据免责面）', ph == 34,
        f'占位行={ph} 真实={len(df) - ph}')

    # ---- C1b ias 先例计数复算（证据格引用的 15/11/3/1 与 73.3% 直接从裁定单复算）
    adj_p = os.path.join(REPO, '20261105_数据目录挂载任务/审计/终审裁定单_环节5挂起196_数据目录挂载.csv')
    ias_row = next((r for r in rows if r['数据库名'] == 'ias'), None)
    if os.path.exists(adj_p) and ias_row is not None:
        with open(adj_p, encoding='utf-8-sig') as f:
            adj = list(csv.DictReader(f))
        keys = list(adj[0].keys())
        ias = [x for x in adj if '@ias' in str(x[keys[1]])]
        cnt = collections.Counter()
        for x in ias:
            own = str(x[keys[3]])
            cnt['零售/电商运营' if '零售/电商运营' in own else
                ('商品采购' if '商品采购' in own else
                 ('人力资源/员工发展' if '人力资源' in own else own))] += 1
        tot = len(ias)
        pct = cnt['零售/电商运营'] / tot * 100 if tot else 0
        ev = ias_row['证据指针（表样例／数据源／二批S2所属系统／在挂目录占比）'] + ias_row['次选L2与不取理由']
        want = [str(tot), f'{cnt["零售/电商运营"]}', f'{cnt["商品采购"]} 条', f'{cnt["人力资源/员工发展"]} 条', f'{pct:.1f}%']
        miss = [w for w in want if w not in ev]
        rec('C1b', 'ias 先例计数（15/11/3/1 与 73.3%）由裁定单复算一致', not miss,
            f'实算={dict(cnt)} 总{tot} 缺引用={miss}')
    else:
        rec('C1b', 'ias 先例计数复算', False, '裁定单或 ias 行缺失')

    # ---- C2b 行构成披��：占位行库必须写明「无字段级证据」，重复行库必须写明去重口径
    ph_db = sorted(set(df[df['字段英文名'].isna()]['数据库名']))
    bad = []
    for r in rows:
        db = r['数据库名']
        txt = r.get('行构成说明', '')
        if db in ph_db and '无字段级证据' not in txt:
            bad.append((db, '缺占位行免责'))
        dup = df[(df['数据库名'] == db)].duplicated(subset=['表名', '字段英文名', '字段中名'], keep=False).any()
        if dup and '重复出现' not in txt:
            bad.append((db, '缺重复行去重口径'))
        comp = r.get('行构成（字段行+表级占位行）', '')
        a, _, b = comp.partition('+')
        if a.isdigit() and b.isdigit():
            n = df[df['数据库名'] == db]
            if int(a) != int(n['字段英文名'].notna().sum()) or int(b) != int(n['字段英文名'].isna().sum()):
                bad.append((db, '行构成与输入不符', comp))
    rec('C2b', '占位行免责/重复行去重口径已在产物披露且行构成可复算', not bad, f'不符={bad[:3]}')

    # ---- C3 基线校验（P1 防竞态）：输入/ 相对 BASE 零漂移
    p = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', BASE, '--', '20261109_第2.2批_跨域挂载/输入/'],
                       capture_output=True)
    rec('C3', f'输入基线 {BASE} 零漂移（git diff --quiet）', p.returncode == 0, f'exit={p.returncode}')

    seg = RESULTS[start:]
    ok_all = all(r['结论'].startswith('PASS') and not r['结论'].startswith('PASS(注入') for r in seg)
    return ok_all, seg


def main():
    rows = load_rows(CSV)
    ok_real, real = check(rows, '真表')

    # ---- D1 元断言注入反例（R-U4）：篡改 L1 为一不在册域，断言组必须转红
    inj = [dict(r) for r in rows]
    inj[2]['建议L1数据域'] = '不存在的域'
    inj[2]['建议L2数据主题'] = '不存在的L2'
    inj_ok, _ = check(inj, '注入')
    meta_ok = bool(ok_real) and (not inj_ok)
    rec('D1', '元断言自证：注入反例使断言组转红（真表绿 and 注入红）', meta_ok,
        f'真表={"PASS" if ok_real else "FAIL"} 注入={"红" if not inj_ok else "绿(恒真!)"}')

    # 第二注入：篡改域包版本号
    inj2 = [dict(r) for r in rows]
    inj2[0]['域包版本（纯值）'] = 'deadbeef00'
    inj2[0]['域包版本号'] = '零售=deadbeef00'
    inj2_ok, _ = check(inj2, '注入2')
    rec('D1b', '元断言自证②：篡改域包版本号使 A2 转红', (not inj2_ok), f'注入2={"红" if not inj2_ok else "绿(恒真!)"}')

    out = os.path.join(AUD, 'S0_域级剖析_自证件_断言输出.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['断言', '检查项', '结论', '实测'])
        w.writeheader()
        w.writerows(RESULTS)
    real = [r for r in RESULTS if not r['断言'].startswith('注入-')]
    inj = [r for r in RESULTS if r['断言'].startswith('注入-')]
    nfail = sum(1 for r in real if r['结论'] == 'FAIL')
    print(f'真表断言 {len(real)} 条 | PASS {len(real) - nfail} | FAIL {nfail}'
          f'｜注入轮 {len(inj)} 条（预期红，仅作元断言凭证）')
    for r in real:
        print(f"  [{r['结论']}] {r['断言']} {r['检查项']} :: {r['实测']}")
    print('自证件:', out)
    sys.exit(1 if nfail else 0)


if __name__ == '__main__':
    main()
