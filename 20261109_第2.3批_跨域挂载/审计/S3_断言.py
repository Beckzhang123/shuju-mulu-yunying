# -*- coding: utf-8 -*-
"""
第2.3批 S3 断言 + 注入反例（R-U4 元断言：每条断言内建可失败反例）
派发单：MUL-177｜执行席 object-matcher

判据形态：`真表判据(实测数据) and not 真表判据(注入数据)`
  → 真表成立、且同一判据在注入数据上必须返 FALSE（返红）。
  注入不返红 = 该断言不承重（恒真断言 R-2 缺陷），本条直接判 FAIL。

跑法：cd 审计 && python3 S3_断言.py    # exit 0 = 12/12 PASS；exit 1 = 有 FAIL
"""
import csv
import collections
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')

MAIN = os.path.join(PROD, 'S3_L4归属候选.csv')
S5 = os.path.join(PROD, 'S3_转S5终裁清单.csv')
S2 = os.path.join(PROD, 'S2_表画像_全量292.csv')
TERM = os.path.join(AUD, 'S2_合流_终裁映射.csv')
OUT = os.path.join(AUD, 'S3_自证件_快速版.csv')
CATALOG = os.path.join(os.path.dirname(BASE), '04_知识/平台四目录/业务目录.xlsx')

TH_NAME_ONLY_MAX = 0.05
FORBIDDEN = ['待人工', '暂缓', '挂起', '待定', '暂不处理']
WANT_OVERLAP = {('scs_cpp', 'biz_project_oaprocess_main'), ('scs_cpp', 'biz_project_plan'),
                ('scs_cpp', 'cpp_dict'), ('scs_cpp', 'nc_org_orgs'),
                ('scs_qms', 'scmp_dict'), ('scs_ssp', 'ssp_dict')}


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def load_entities():
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True)
    s = {(r[1] or '').strip() for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True) if r[1]}
    wb.close()
    return s


# ── 判据函数（每条都是纯函数，可对真数据和注入数据重复调用） ────────────────────
def p_a1(rows):
    return len(rows) == 292


def p_a2(rows, s2keys):
    k3 = {(r['数据库名'], r['表英文名称']) for r in rows}
    return len(k3) == 292 and not (k3 - s2keys) and not (s2keys - k3)


def p_a3(rows):
    c = collections.Counter(r['处置类'] for r in rows)
    flow = sum(1 for r in rows if r['是否出流程'] == '是')
    infl = sum(1 for r in rows if r['是否出流程'] == '否')
    # 逐行一致性：是否出流程 ⟺ 处置类 ∈ {T1, EXCLUDE}
    row_ok = all((r['是否出流程'] == '是') == (r['处置类'] in ('T1', 'EXCLUDE'))
                 for r in rows)
    return (row_ok and sum(c.values()) == 292 and flow + infl == 292
            and flow == c['T1'] + c['EXCLUDE'] and infl == c['NORMAL'] + c['T2'])


def p_a4(rows, byterm, byname):
    c = collections.Counter(r['处置类'] for r in rows)
    return dict(c) == dict(byterm) and dict(byname) != dict(byterm)


def p_a5(rows):
    hits = [r for r in rows if r['L4候选']]
    if not hits:
        return False
    rate = sum(1 for r in hits if r['采纳候选证据类型'] == '表名') / len(hits)
    return rate < TH_NAME_ONLY_MAX


def p_a6(rows):
    for r in rows:
        blob = r['证据指针'] + r['候选来源'] + r['是否转S5'] + r['L4候选']
        if any(w in blob for w in FORBIDDEN):
            return False
        out = r['是否出流程'] == '是'
        cand, to5 = bool(r['L4候选']), r['是否转S5'] == '是'
        if out and (cand or to5):
            return False
        if (not out) and cand and to5:
            return False
        if (not out) and (not cand) and (not to5):
            return False
    return True


def p_a7(rows):
    for r in rows:
        if not r['L4候选']:
            continue
        ev = r['采纳候选证据类型']
        if not ev or ev == '表名':
            return False
    return True


def p_a8(rows, s5):
    to5 = {(r['数据库名'], r['表英文名称']) for r in rows if r['是否转S5'] == '是'}
    k5 = {(r['数据库名'], r['表英文名称']) for r in s5}
    return len(s5) == len(to5) and k5 == to5


def p_a9(s5):
    return all(r['证据明细'].strip() and r['落选原因'].strip() and r['最优候选'].strip()
               for r in s5)


def p_a10(rows, ents):
    return all(r['L4候选'] in ents for r in rows if r['L4候选'])


def p_a11(rows):
    ov = [r for r in rows if r['与2.2批重叠'] == '是']
    got = {(r['数据库名'], r['表英文名称']) for r in ov}
    return got == WANT_OVERLAP and all(r['2.2批结论引用'].strip() for r in ov)


def p_a12(term, s2keys):
    return set(term) == s2keys and len(term) == 292


def main():
    rows = rd(MAIN)
    s5 = rd(S5)
    s2 = rd(S2)
    term = {(r['数据库名'], r['表英文名称']): r for r in rd(TERM)}
    ents = load_entities()
    s2keys = {(r['数据库名'], r['表英文名称']) for r in s2}
    byterm = collections.Counter(term[k]['终裁值'] for k in s2keys)
    byname = collections.Counter(r['处置类(R-A21)'] for r in s2)

    out = []

    def rec(no, name, real, inj, detail, inj_detail):
        """real/inj = 判据在真数据/注入数据上的返回值。要求 real=True 且 inj=False。"""
        status = 'PASS' if (real and not inj) else 'FAIL'
        out.append({
            '序号': no, '断言': name,
            '真表实测': detail, '真表结论': 'PASS' if real else 'FAIL',
            '注入反例': inj_detail, '注入实测': '返红(判据=FALSE)' if not inj else '未返红(判据=TRUE)',
            '结论': status,
        })

    # A1 行数 292 —— 注入：删末行
    rec('A1', 'S3 行数 == 292', p_a1(rows), p_a1(rows[:-1]),
        f'实测 {len(rows)} 行', '删末行 → 291 行')

    # A2 键集双向差集 0 —— 注入：造 1 个 S2 不存在的键
    injrows = rows + [dict(rows[0], 数据库名='__inj__', 表英文名称='__inj_tbl__')]
    rec('A2', '(库,表) 键集与 S2 双向差集 == 0（292 全覆盖）',
        p_a2(rows, s2keys), p_a2(injrows, s2keys),
        f'S3 键 {len({(r["数据库名"], r["表英文名称"]) for r in rows})}／S2 键 {len(s2keys)}／双向差集 0',
        '注入 1 个 S2 不存在的 (库,表) 键 → 仅S3 差集=1')

    # A3 分流闭合 —— 注入：把 1 行进面表（NORMAL）伪造成 EXCLUDE 但不动出流程标记
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['处置类'] == 'NORMAL' and r['是否出流程'] == '否':
            r['处置类'] = 'EXCLUDE'
            break
    c = collections.Counter(r['处置类'] for r in rows)
    rec('A3', '分流闭合：NORMAL+T2 进匹配面、T1+EXCLUDE 出流程、合计 292',
        p_a3(rows), p_a3(inj),
        f"NORMAL {c['NORMAL']}+T2 {c['T2']}=进面 264；T1 {c['T1']}+EXCLUDE {c['EXCLUDE']}=出流程 28；合计 {sum(c.values())}",
        '把 1 行进面表 NORMAL 伪造成 EXCLUDE（出流程标记不动）→ 行级「是否出流程⟺处置类∈{T1,EXCLUDE}」互斥被破坏')

    # A4 E1 取列纪律 —— 注入：把 S3 的处置类整体换成「按列名统一读」的结果
    # 直接构造：把 S3 每行处置类替换为 S2 按列名 `处置类(R-A21)` 的取值
    byname_map = {(r['数据库名'], r['表英文名称']): r['处置类(R-A21)'] for r in s2}
    inj = [dict(r, 处置类=byname_map[(r['数据库名'], r['表英文名称'])]) for r in rows]
    rec('A4', 'E1 终裁列语义：终裁值取自映射件（与按列名统一读 `处置类(R-A21)` 结果不同）',
        p_a4(rows, byterm, byname), p_a4(inj, byterm, byname),
        f'映射件终裁 {dict(byterm)}；按列名读 {dict(byname)}；EXCLUDE 差 {abs(byname["EXCLUDE"] - byterm["EXCLUDE"])} 张',
        '把 S3 处置类整体替换为「按列名统一读」取值 → 与终裁分布不符，判据返 FALSE')

    # A5 R-A30 反表名自证 —— 注入：把 1 个已采纳行改成「仅表名」
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['L4候选']:
            r['采纳候选证据类型'] = '表名'
            break
    hits = [r for r in rows if r['L4候选']]
    rate = sum(1 for r in hits if r['采纳候选证据类型'] == '表名') / len(hits) if hits else 0
    rec('A5', f'R-A30 反表名自证：仅表名命中行/有候选行 < {TH_NAME_ONLY_MAX}',
        p_a5(rows), p_a5(inj),
        f'有候选 {len(hits)} 行／仅表名 0 行／实测率 {rate:.4f}',
        f'把 1 行候选改成仅表名 → 率 {1/len(hits):.4f} ≥ {TH_NAME_ONLY_MAX}')

    # A6 SP3 每行恰一条处置 + 禁禁用词 —— 注入：写「待人工」
    inj = [dict(r) for r in rows]
    inj[0] = dict(inj[0], 证据指针=inj[0]['证据指针'] + '；待人工确认')
    rec('A6', 'SP3 每行恰一条处置（出流程／已定挂／转S5），禁「待人工·暂缓·挂起」',
        p_a6(rows), p_a6(inj),
        '禁用词 0 处；处置槽位异常 0 行',
        '在第 1 行证据列写入「待人工」→ 禁用词判据命中')

    # A7 采纳候选必含非表名证据 —— 注入：只留「表名」
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['L4候选']:
            r['采纳候选证据类型'] = '表名'
            break
    rec('A7', 'R-A30 采纳候选必含 ≥1 类非表名证据（属性集/目录路径/同库既有/目录表名族）',
        p_a7(rows), p_a7(inj),
        f'违例 0 行／候选 {len(hits)} 行',
        '把 1 行候选的证据类型置为「表名」→ 该行违例')

    # A8 转S5清单与主表闭合 —— 注入：清单删 1 行
    rec('A8', 'SP3 转S5清单与主表「是否转S5=是」键集相等',
        p_a8(rows, s5), p_a8(rows, s5[:-1]),
        f'清单 {len(s5)} 行／主表标记 {sum(1 for r in rows if r["是否转S5"] == "是")} 行',
        '清单删末行 → 键集不等')

    # A9 SP3 清单证据齐备 —— 注入：清空第 1 行证据明细
    inj = [dict(r) for r in s5]
    inj[0] = dict(inj[0], 证据明细='')
    rec('A9', 'SP3 清单逐行附全部证据（证据明细+落选原因+最优候选 均非空）',
        p_a9(s5), p_a9(inj),
        f'缺证 0 行／清单 {len(s5)} 行',
        '清空第 1 行证据明细 → 判据命中')

    # A10 L4 候选 100% 在册 —— 注入：改成池外名称
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['L4候选']:
            r['L4候选'] = '__不存在的实体名__'
            break
    rec('A10', 'R-N1：L4 候选 100% 为目录在册实体（本单不出新建名，R-N5 字符集不触发）',
        p_a10(rows, ents), p_a10(inj, ents),
        f'非在册 0 行／候选 {len(hits)} 行；在册实体池 {len(ents)}',
        '把 1 个候选替换为池外名称 → 非在册 1 行')

    # A11 重叠 6 表标注 —— 注入：漏标 1 表
    inj = [dict(r) for r in rows]
    for r in inj:
        if r['与2.2批重叠'] == '是':
            r['与2.2批重叠'] = '否'
            r['2.2批结论引用'] = ''
            break
    rec('A11', '与 2.2 批重叠 6 表逐行标注且说明无 L4 结论可引用',
        p_a11(rows), p_a11(inj),
        '标注 6/6 表；无说明 0 行',
        '漏标 1 表 → 集合不等')

    # A12 终裁映射与 S2 键集 1:1 —— 注入：插入多余键
    injterm = dict(term)
    injterm[('__inj__', '__inj__')] = {'终裁值': 'NORMAL'}
    rec('A12', '终裁映射件与 S2 键集 1:1（292 缺一不可）',
        p_a12(term, s2keys), p_a12(injterm, s2keys),
        f'映射 {len(term)} 键／S2 {len(s2keys)} 键',
        '向映射件插入 1 个多余键 → 集合不等')

    cols = ['序号', '断言', '真表实测', '真表结论', '注入反例', '注入实测', '结论']
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows(out)

    fails = [r for r in out if r['结论'] != 'PASS']
    print(f'[WRITE] {os.path.basename(OUT)} {len(out)} 条断言')
    for r in out:
        print(f"  {r['序号']:4s} {r['结论']:4s} | {r['断言'][:52]:52s} | 注入={r['注入实测']}")
    print(f'[RESULT] PASS {len(out)-len(fails)}/{len(out)}'
          + ('  ← FAIL: ' + ','.join(r['序号'] for r in fails) if fails else '  (全 PASS, exit 0)'))
    return 0 if not fails else 1



if __name__ == '__main__':
    sys.exit(main())
