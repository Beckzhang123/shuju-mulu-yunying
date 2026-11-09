# -*- coding: utf-8 -*-
"""
2.3批 S2 三片合流·断言件（MUL-159）

R-U4 元断言自证：每条结构类断言内建注入反例，判据形如
    true_ok and (not injected_ok)
注入不返红 ⇒ 该断言自身判 FAIL。

断言面：
  A1 列结构 = 三片并集 20 列 + 备注，列序固定
  A2 行数 292，且逐片 139/100/53 与 S0 分派表小计对账
  A3 键唯一 (数据库名,表英文名称) == 292，重复 0
  A4 跨片一致性：同键跨片逐列值相同
  A5 判定值零改写：合流行每个「源片拥有的列」逐字等于源片值（不重判硬证）
  A6 缺列留空 + 备注标 源片N无此列（禁编造硬证）
  A7 表集合 == 输入 xlsx 292（零缺零多）
  A8 终裁列语义映射（报备项，非硬门）：终裁值列 = 片1 处置类 / 片2、片3 终裁处置
"""
import csv, io, os, sys, collections

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')

sys.path.insert(0, AUD)
import importlib.util
spec = importlib.util.spec_from_file_location('s2h', os.path.join(AUD, 'S2_合流_构建.py'))
s2h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s2h)

MERGED = os.path.join(PROD, s2h.OUT_NAME)
UNION = s2h.UNION_ORDER
REMARK = s2h.REMARK
FULL = s2h.FULL_ORDER


def read(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        rd = csv.DictReader(f)
        return list(rd), list(rd.fieldnames)


def load_src():
    out = {}
    for label, fn, term in s2h.SLICES:
        rows, hdr = read(os.path.join(PROD, fn))
        out[label] = dict(rows=rows, hdr=hdr, terminal=term,
                          bykey={(r['数据库名'], r['表英文名称']): r for r in rows})
    return out


def load_merged(path=None):
    rows, hdr = read(path or MERGED)
    return rows, hdr


def slice_of(row_list):
    """按 (库,表) 反查来源片。"""
    src = load_src()
    idx = {k: lab for lab, s in src.items() for k in s['bykey']}
    return src, idx


# ---------------- 断言实现（每个返回 (ok, detail)） ----------------

def a1_column_structure(rows, hdr, srcs):
    """列结构 == 并集 20 列 + 备注，且列序固定。"""
    expect = FULL
    true_ok = (hdr == expect) and len(hdr) == 21
    # 并集自证：三片列并集必须恰为 UNION 这 20 列
    union_actual = set()
    for s in srcs.values():
        union_actual |= set(s['hdr'])
    true_ok = true_ok and sorted(union_actual) == sorted(UNION)
    # 注入：打乱列序（模拟"列错位"）
    inj_hdr = list(hdr)
    inj_hdr[10], inj_hdr[11] = inj_hdr[11], inj_hdr[10]
    inj_ok = (inj_hdr == expect) and len(inj_hdr) == 21
    return (true_ok and (not inj_ok),
            f'真表 hdr=={len(FULL)}列且列序固定={hdr == expect}；并集={len(union_actual)}列；注入(交换10/11列)被拦={not inj_ok}')


def a2_row_count(rows, hdr, srcs):
    """行数 292，逐片 139/100/53，与 S0 分派表小计对账。"""
    n = len(rows)
    per = collections.Counter()
    for lab, s in srcs.items():
        per[lab] = len(s['rows'])
    # S0 分派表小计
    s0, _ = read(os.path.join(PROD, 'S0_域剖面分派表.csv'))
    subtotal = {r['数据库名']: int(r['表数']) for r in s0 if r['数据库名'].startswith('【')}
    s0_sum = sum(subtotal.values())
    true_ok = (n == 292 and per['片1'] == 139 and per['片2'] == 100 and per['片3'] == 53
               and s0_sum == 292 and subtotal.get('【片1小计】') == 139
               and subtotal.get('【片2小计】') == 100 and subtotal.get('【片3小计】') == 53)
    # 注入：丢一行 / 改一行
    inj = rows[:-1]
    inj_ok = (len(inj) == 292)
    return (true_ok and (not inj_ok),
            f'292={n == 292}；逐片 {per["片1"]}/{per["片2"]}/{per["片3"]}；S0小计 139/100/53 合计 {s0_sum}；注入(删1行)被拦={not inj_ok}')


def a3_key_unique(rows, hdr, srcs):
    """(数据库名,表英文名称) 唯一 == 292，重复 0。"""
    keys = [(r['数据库名'], r['表英文名称']) for r in rows]
    c = collections.Counter(keys)
    dups = [k for k, v in c.items() if v > 1]
    true_ok = (len(keys) == 292 and len(set(keys)) == 292 and len(dups) == 0)
    # 注入：造一个重复键
    inj = keys + [keys[0]]
    inj_ok = (len(set(inj)) == 292 and len(inj) == 292)
    return (true_ok and (not inj_ok),
            f'行 {len(keys)} 唯一 {len(set(keys))} 重复 {len(dups)}；注入(复制首键)被拦={not inj_ok}')


def a4_cross_slice_consistency(rows, hdr, srcs):
    """同 (库,表) 若跨片出现，共有列逐列值相同。"""
    keys = [(r['数据库名'], r['表英文名称']) for r in rows]
    c = collections.Counter(keys)
    multi = [k for k, v in c.items() if v > 1]
    viol = []
    for k in multi:
        same = [r for r in rows if (r['数据库名'], r['表英文名称']) == k]
        for col in UNION:
            vals = {r[col] for r in same}
            if len(vals) > 1:
                viol.append((k, col, vals))
    true_ok = (len(viol) == 0)
    # 注入：造跨片差异（同键两行，某列不同）——用两行真实行伪造同键
    r0, r1 = dict(rows[0]), dict(rows[1])
    r1['数据库名'], r1['表英文名称'] = r0['数据库名'], r0['表英文名称']
    r1['所属BI业务项'] = r0['所属BI业务项'] + '（注入差异）'
    inj = [r0, r1]
    inj_keys = [(r['数据库名'], r['表英文名称']) for r in inj]
    inj_viol = 0
    for col in UNION:
        if len({r[col] for r in inj}) > 1:
            inj_viol += 1
    inj_ok = (inj_viol == 0 and len(inj_keys) == len(set(inj_keys)))
    return (true_ok and (not inj_ok),
            f'跨片重复键 {len(multi)} 组（本批应 0）→ 违例 {len(viol)}；注入(同键造列差)被拦={not inj_ok}')


def a5_verbatim(rows, hdr, srcs, src_index):
    """判定值零改写：合流行每个源片拥有的列，逐字等于源片值（ADR 不重判硬证）。"""
    bad = []
    for r in rows:
        k = (r['数据库名'], r['表英文名称'])
        lab = src_index.get(k)
        if not lab:
            bad.append((k, 'KEY-NOT-IN-SRC'))
            continue
        sr = srcs[lab]['bykey'][k]
        for col in srcs[lab]['hdr']:
            if r[col] != sr[col]:
                bad.append((k, col, r[col], sr[col]))
    true_ok = (len(bad) == 0)
    # 注入：篡改一个判定值
    if rows:
        r0 = dict(rows[0])
        r0['是否非业务表'] = '是' if r0['是否非业务表'] == '否' else '否'
        k = (r0['数据库名'], r0['表英文名称'])
        sr = srcs[src_index[k]]['bykey'][k]
        inj_bad = sum(1 for col in srcs[src_index[k]]['hdr'] if r0[col] != sr[col])
    else:
        inj_bad = 0
    inj_ok = (inj_bad == 0)
    return (true_ok and (not inj_ok),
            f'逐字比对数 {sum(len(srcs[src_index[(r["数据库名"], r["表英文名称"])]]["hdr"]) for r in rows)} 格，改写 {len(bad)}；注入(翻「是否非业务表」)被拦={not inj_ok}；样例 {bad[:2]}')


def a6_missing_blank_and_note(rows, hdr, srcs, src_index):
    """缺列留空 + 备注标 源片N无此列（禁编造）。"""
    bad = []
    for r in rows:
        k = (r['数据库名'], r['表英文名称'])
        lab = src_index.get(k)
        if not lab:
            bad.append((k, 'KEY-NOT-IN-SRC'))
            continue
        missing = [c for c in UNION if c not in srcs[lab]['hdr']]
        expect_note = f"源片{lab[-1]}无此列"
        for c in missing:
            if (r[c] or '').strip() != '':
                bad.append((k, c, '应为空实得', r[c]))
        if r[REMARK] != expect_note:
            bad.append((k, REMARK, r[REMARK], expect_note))
    true_ok = (len(bad) == 0)
    # 注入：给一个缺列填上编造值
    r0 = dict(rows[0])
    k0 = (r0['数据库名'], r0['表英文名称'])
    lab0 = src_index[k0]
    miss0 = [c for c in UNION if c not in srcs[lab0]['hdr']]
    if miss0:
        r0[miss0[0]] = '编造值'
        inj_bad = 1 if (r0[miss0[0]] or '').strip() != '' else 0
    else:
        inj_bad = 0
    inj_ok = (inj_bad == 0)
    return (true_ok and (not inj_ok),
            f'缺列非空 {len(bad)} 处（备注不符亦计入）；注入(给缺列填值)被拦={not inj_ok}')


def a7_input_set(rows, hdr, srcs):
    """表集合 == 输入 xlsx 292。"""
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(BASE, '输入', '需要挂载的表20261109_第2.3批.xlsx'), data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    ix = {n: i for i, n in enumerate(h)}
    inset = {(str(r[ix['数据库名']]), str(r[ix['表名']])) for r in it if r and r[ix['表名']]}
    merged = {(r['数据库名'], r['表英文名称']) for r in rows}
    true_ok = (inset == merged and len(inset) == 292)
    # 注入：删掉一个输入键
    inj = set(merged)
    inj.discard(next(iter(inj)))
    inj_ok = (inset == inj)
    return (true_ok and (not inj_ok),
            f'输入 {len(inset)} / 合流 {len(merged)} / 差 {len(inset ^ merged)}；注入(删1键)被拦={not inj_ok}')


def a8_terminal_mapping(rows, hdr, srcs, src_index):
    """终裁列语义映射（报备项）：终裁值 = 片1 处置类 / 片2、片3 终裁处置。
    本断言不作硬门，仅证明映射可机械解析、且 292 行终裁值非空率 100%。"""
    term = {}
    blank = []
    for r in rows:
        k = (r['数据库名'], r['表英文名称'])
        lab = src_index[k]
        tcol = srcs[lab]['terminal']
        v = (r[tcol] or '').strip()
        if not v:
            blank.append(k)
        term[k] = v
    dist = dict(collections.Counter(term.values()))
    true_ok = (len(blank) == 0 and len(term) == 292)
    # 注入：按列名统一读「处置类(R-A21)」→ 模拟 E1 误读，应得到不同分布
    mis = collections.Counter((r['处置类(R-A21)'] or '').strip() for r in rows)
    inj_ok = (mis == collections.Counter(term.values()))
    return (true_ok and (not inj_ok),
            f'终裁非空 292/292={len(blank) == 0}；终裁分布 {dist}；误读(统一取处置类)分布 {dict(mis)}；误读被拦={not inj_ok}')


def main():
    rows, hdr = load_merged()
    srcs = load_src()
    src_index = {k: lab for lab, s in srcs.items() for k in s['bykey']}

    checks = [
        ('A1', '列结构=并集20列+备注·列序固定', a1_column_structure(rows, hdr, srcs)),
        ('A2', '行数292＋逐片139/100/53对账S0小计', a2_row_count(rows, hdr, srcs)),
        ('A3', '键唯一(库,表)==292·重复0', a3_key_unique(rows, hdr, srcs)),
        ('A4', '跨片一致性：同键跨片逐列相同', a4_cross_slice_consistency(rows, hdr, srcs)),
        ('A5', '判定值零改写（源片拥有列逐字相等）', a5_verbatim(rows, hdr, srcs, src_index)),
        ('A6', '缺列留空+备注源片N无此列（禁编造）', a6_missing_blank_and_note(rows, hdr, srcs, src_index)),
        ('A7', '表集合==输入xlsx 292（零缺零多）', a7_input_set(rows, hdr, srcs)),
        ('A8', '终裁列语义映射（报备·非硬门）', a8_terminal_mapping(rows, hdr, srcs, src_index)),
    ]
    out = []
    all_ok = True
    for aid, name, (ok, detail) in checks:
        res = 'PASS' if ok else 'FAIL'
        all_ok = all_ok and ok
        out.append((aid, name, res, detail))
        print(f'[{res}] {aid} {name}\n       {detail}')
    with open(os.path.join(AUD, 'S2_合流_自证件.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['断言号', '名称', '结果', '说明'])
        for row in out:
            w.writerow(row)
    print('\nALL', 'PASS' if all_ok else 'FAIL')
    return 0 if all_ok else 1


if __name__ == '__main__':
    sys.exit(main())
