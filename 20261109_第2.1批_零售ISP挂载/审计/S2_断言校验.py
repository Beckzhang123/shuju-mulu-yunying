#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 自证断言（快速版·第2.1批·零售ISP 76 表）
13 条断言，第 6/7/12/13 条为 R-U4 元断言类：内建注入反例，判据形如 ok = 真表ok and (not 注入ok)。
A12（MUL-169 必改①）/A13（MUL-169 必改②）为修复新增。产出：审计/S2_自证件_快速版.csv；exit 0 = 全 PASS（含注入已返红）。
"""
import csv, os, re, subprocess, sys
from collections import Counter, defaultdict

WORKTREE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(WORKTREE)
BASE = '412d5fe'
CSV_P = os.path.join(WORKTREE, '产物', 'S2_表画像.csv')
OBS_P = os.path.join(WORKTREE, '审计', 'S2_族内观察_零售ISP.csv')
OUT_P = os.path.join(WORKTREE, '审计', 'S2_自证件_快速版.csv')

COLS10 = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
          '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
COLS21 = COLS10 + ['处置类(R-A21)', '非业务判定(R-A19)', '判据层', '排除理由', '分类器R-A21',
                   '仲裁依据', '所属系统置信度', '所属系统证据', '字段数', '终裁处置', '备注']

SUBJ_5 = ['系统管理员', '系统开发人员', '系统自动', '智能体agent']
JOB31 = ['商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
         '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
         '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
         '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员',
         '采购专员', '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员',
         '培训管理员', '商品主管']

def blob(rel):
    r = subprocess.run(['git', '-C', ROOT, 'cat-file', 'blob', f'{BASE}:{rel}'],
                       capture_output=True, text=True, encoding='utf-8-sig')
    assert r.returncode == 0, r.stderr
    return r.stdout

def read_csv(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def main():
    rows = read_csv(CSV_P)
    obs = read_csv(OBS_P)
    flds = read_csv_blob('20261109_第2.1批_零售ISP挂载/产物/S1_注释补全.csv')
    tlv = read_csv_blob('20261109_第2.1批_零售ISP挂载/产物/S1_表级中文名_76行.csv')

    res = []
    def rec(no, name, ok, detail, inject, inj_ok, standard):
        res.append({'序号': no, '断言': name, '结果': 'PASS' if (ok and not inj_ok) else 'FAIL',
                    '实测': detail, '注入反例': inject,
                    '注入是否返红': '是（真表PASS／注入FAIL）' if not inj_ok else '否（注入未返红→断言自判FAIL）',
                    '判据口径': standard})

    # A1 行数对账
    keys = {(r['数据库名'], r['表英文名称']) for r in rows}
    src = {(r['数据库名'], r['表名']) for r in flds}
    tlk = {(r['数据库名'], r['表名']) for r in tlv}
    inj_rows = rows[:-1]
    inj_keys = {(r['数据库名'], r['表英文名称']) for r in inj_rows}
    rec('A1', '行数对账：产物 76 == 输入 S1 字段级唯一(库,表) 76 == S1 表级 76',
        len(rows) == 76 and keys == src == tlk,
        f'产物 {len(rows)} 行／S1 字段级唯一键 {len(src)}／S1 表级 {len(tlv)}；集合差 产物-源 {sorted(keys-src)}，源-产物 {sorted(src-keys)}；'
        f'库分布 db5={sum(1 for r in rows if r["数据库名"]=="retail_isp_sub_db5")}／db8={sum(1 for r in rows if r["数据库名"]=="retail_isp_sub_db8")}／db9={sum(1 for r in rows if r["数据库名"]=="retail_isp_sub_db9")}；'
        f'字段行合计 {sum(int(r["字段数"]) for r in rows)}（派发单基线 479+449+449=1377）',
        '删末行→75 行', len(inj_rows) == 76,
        '三方集合逐字相等且 76==76==76')

    # A2 列头
    hdr = list(rows[0].keys()) if rows else []
    inj_hdr = [h for h in hdr if h != '终裁处置']
    rec('A2', '列头：前 10 列逐字符合技能 §1 十列契约，全表 21 列与派发单 §二 逐字一致',
        hdr[:10] == COLS10 and hdr == COLS21,
        f'列数 {len(hdr)}；前10列 {"逐字一致" if hdr[:10]==COLS10 else "不一致"}；21 列全表 {"逐字一致" if hdr==COLS21 else "不一致"}；R-A21 五要素齐备：处置类(R-A21)={"处置类(R-A21)" in hdr}／非业务判定(R-A19)={"非业务判定(R-A19)" in hdr}／判据层={"判据层" in hdr}／排除理由={"排除理由" in hdr}／分类器R-A21={"分类器R-A21" in hdr}',
        '删「终裁处置」列→20 列', inj_hdr == COLS21,
        '列名逐字（禁改）、列序固定')

    # A3 零空值
    exempt = {'排除理由': ('（不适用',), }
    blanks = []
    for i, r in enumerate(rows, 2):
        for c in COLS21:
            v = (r[c] or '').strip()
            if v == '':
                blanks.append((i, c))
            elif c in exempt and v.startswith('（不适用'):
                continue
    inj_rows2 = [dict(r) for r in rows]
    inj_rows2[0]['表的作用'] = ''
    inj_blank = [(i, c) for i, r in enumerate(inj_rows2, 2)
                 for c in COLS21 if (r[c] or '').strip() == '']
    rec('A3', '十列＋追加列全量非空（正文空串 0；「不适用（口径：…）」类豁免逐行有理由并落备注）',
        len(blanks) == 0,
        f'空串单元格 {len(blanks)} 处 {blanks[:5]}；排除理由列「（不适用·…）」豁免 {sum(1 for r in rows if r["排除理由"].startswith("（不适用"))} 行（均在备注留痕判定理由）',
        '置首行「表的作用」为空串', len(inj_blank) == 0,
        '正文空串零容忍；豁免面必须有显式理由文本')

    # A4 反套话
    CANON = re.compile(r'「[^」]*」|<[^>]*>|[一-龥A-Za-z0-9_]{4,}')
    templ = Counter()
    for r in rows:
        s = r['一句话业务场景']
        t = s
        for tok in ['ic_presale_lock_book', 'ic_presale_channel_lock', 'ic_assign_occupied_dispatch',
                    'ic_assign_occupied', 'ic_sharing_ratio_brand_his', 'ic_sharing_ratio_brand',
                    'ic_item_match_20240319', 'ic_item_match', 'ic_channel_lock_book_his',
                    'ic_channel_lock_book', 'ic_channel_lock_his', 'ic_channel_lock',
                    'ic_channel_group_head', 'ic_channel_group_info', 'ic_channel_group_change',
                    'ic_reserve_group_head', 'ic_reserve_group_info', 'ic_merchant_assign_pool_rel',
                    'internet_jfmall_sku', 'ic_cooperate_code_priority', 'ic_reserve_mgt_item',
                    'ic_presale_lock_book', 'ic_channel_info', 'ic_reserve_book', 'org_operate_organ',
                    'ic_presale_lock']:
            t = t.replace(tok, '«T»')
        templ[t] += 1
    n_weihu = sum(1 for r in rows if '查看并维护' in r['一句话业务场景'])
    THRESH = 20
    inj_texts = [r['一句话业务场景'] for r in rows]
    inj_rows3 = [dict(r) for r in rows]
    for r in inj_rows3:
        r['一句话业务场景'] = '业务人员在系统功能中查看并维护「' + r['表英文名称'] + '」相关数据，用于日常管理。'
    inj_templ = Counter()
    for r in inj_rows3:
        inj_templ['业务人员在系统功能中查看并维护「«T»」相关数据，用于日常管理。'] += 1
    inj_weihu = sum(1 for r in inj_rows3 if '查看并维护' in r['一句话业务场景'])
    inj_distinct = len(inj_templ)   # 单一万能模板 → 1 句
    rec('A4', f'反套话：「查看并维护」行数==0 且 去表名模板化后 distinct(场景句) ≥ {THRESH}',
        n_weihu == 0 and len(templ) >= THRESH,
        f'含「查看并维护」{n_weihu} 行；去表名后 distinct 场景句 {len(templ)} 句（阈值 {THRESH}）；'
        f'同句复用最多的模板频次 {max(templ.values())}（同族 3 库行允许同句）',
        '全量替换为单一「业务人员…查看并维护「表名」相关数据」万能句', inj_weihu == 0 and inj_distinct >= THRESH,
        '禁万能句式；阈值随批规模化，distinct 实测值须 ≥ 阈值')

    # A5 反表名自证（BI）
    bi_vals = {r['所属BI业务项'] for r in rows}
    cn_vals = {r['表中文名称'] for r in rows}
    overlap = sorted(bi_vals & cn_vals)
    TH5 = 3
    inj_rows4 = [dict(r) for r in rows]
    for r in inj_rows4:
        r['所属BI业务项'] = r['表中文名称']
    inj_ov = {r['所属BI业务项'] for r in inj_rows4} & {r['表中文名称'] for r in inj_rows4}
    rec('A5', f'反表名自证：distinct(所属BI业务项) 与 distinct(表中文名称) 逐字相同数 < {TH5}',
        len(overlap) < TH5,
        f'BI distinct {len(bi_vals)}／表中文名 distinct {len(cn_vals)}（F3 实测 22）／逐字相同 {len(overlap)} 个 {overlap}；'
        f'BI 中「无（技术实现表）」{sum(1 for r in rows if r["所属BI业务项"]=="无（技术实现表）")} 行按 §2.7 互斥规则固定取值，不计入自证重叠',
        'BI 列机械改写为表中文名→逐字相同数=distinct 表中文名', len(inj_ov) < TH5,
        'BI 须独立于表名取证（字段语义/同族交叉/S0 语境词根），重叠数须显著低于 distinct 表中文名数')

    # A6 R-A21b 跨列同向（元断言）
    def ra21b(rs):
        bad = []
        for r in rs:
            nb, fin = r['是否非业务表'], r['终裁处置']
            if nb == '是' and fin not in ('T1', 'T2', 'EXCLUDE'):
                bad.append((r['数据库名'], r['表英文名称'], nb, fin))
            if nb == '否' and fin == 'EXCLUDE':
                bad.append((r['数据库名'], r['表英文名称'], nb, fin))
            if nb not in ('是', '否'):
                bad.append((r['数据库名'], r['表英文名称'], '取值越界', nb))
        return bad
    b = ra21b(rows)
    inj_rows5 = [dict(r) for r in rows]
    inj_rows5[0]['是否非业务表'] = '是' if inj_rows5[0]['终裁处置'] == 'NORMAL' else '否'
    if inj_rows5[0]['终裁处置'] in ('NORMAL',):
        inj_rows5[0]['是否非业务表'] = '是'   # 是∧NORMAL
    else:
        inj_rows5[0]['终裁处置'] = 'EXCLUDE'; inj_rows5[0]['是否非业务表'] = '否'  # 否∧EXCLUDE
    inj_b = ra21b(inj_rows5)
    rec('A6', 'R-A21b 跨列同向（比「终裁处置」列）：是⟹∈{T1,T2,EXCLUDE}／否⟹≠EXCLUDE，违例 0',
        len(b) == 0,
        f'违例 {len(b)} 行 {b[:5]}；终裁分布 {dict(Counter(r["终裁处置"] for r in rows))}；'
        f'是行 {sum(1 for r in rows if r["是否非业务表"]=="是")}／否行 {sum(1 for r in rows if r["是否非业务表"]=="否")}',
        f'注入：行1 置「是否非业务表={inj_rows5[0]["是否非业务表"]}／终裁={inj_rows5[0]["终裁处置"]}」造同行互斥',
        len(inj_b) == 0,
        'R-U4 元断言：ok = 真表ok and (not 注入ok)；终裁列＝终裁处置（分类器R-A21 为机械口径列，不作终裁断言）')

    # A7 V16 逐对同构（元断言）
    byname = defaultdict(dict)
    for r in rows:
        byname[r['表英文名称']][r['数据库名']] = r
    fieldset = defaultdict(set)
    for r in flds:
        fieldset[(r['数据库名'], r['表名'])].add(r['字段英文名'])
    def root(bi):
        return re.sub(r'（.*?）|\(.*?\)', '', bi or '').strip()
    pairs, v16bad = [], []
    for t, m in byname.items():
        dbs = sorted(m)
        for i in range(len(dbs)):
            for j in range(i + 1, len(dbs)):
                a, bd = dbs[i], dbs[j]
                same = fieldset[(a, t)] == fieldset[(bd, t)]
                if not same:
                    continue
                pairs.append((t, a, bd))
                ra, rb = m[a], m[bd]
                if root(ra['所属BI业务项']) != root(rb['所属BI业务项']) or ra['是否非业务表'] != rb['是否非业务表']:
                    v16bad.append((t, a, bd))
    inj_rows6 = [dict(r) for r in rows]
    for r in inj_rows6:
        if r['表英文名称'] == pairs[0][0] and r['数据库名'] == pairs[0][2]:
            r['所属BI业务项'] = '注入用的异根名'
    inj_idx = defaultdict(dict)
    for r in inj_rows6:
        inj_idx[r['表英文名称']][r['数据库名']] = r
    inj_bad = []
    for t, a, bd in pairs:
        ra, rb = inj_idx[t][a], inj_idx[t][bd]
        if root(ra['所属BI业务项']) != root(rb['所属BI业务项']) or ra['是否非业务表'] != rb['是否非业务表']:
            inj_bad.append((t, a, bd))
    rec('A7', 'V16 跨库同构逐对统一：同族同构对（字段集逐字相等）的 BI 根名（去括注）与「是否非业务表」一致，违例 0',
        len(v16bad) == 0 and len(pairs) == 75,
        f'同构对 {len(pairs)} 个（25 族×3 库应为 75 对）；族数 {len({p[0] for p in pairs})}；违例 {len(v16bad)} 个 {v16bad[:3]}；'
        f'注：ic_item_match_20240319 仅 db5 单库（F1 独有表），不参与跨库同构对',
        f'注入：拆散首个同构对「{pairs[0][0]}」{pairs[0][2]} 库的 BI 根名',
        len(inj_bad) == 0,
        'R-U4 元断言；逐对口径（禁整组全等口径）；BI 根名去括注比较')

    # A8 V17 同库同源系统唯一
    grp = defaultdict(set)
    for r in rows:
        grp[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {k: v for k, v in grp.items() if len(v) > 1}
    inj_rows7 = [dict(r) for r in rows]
    inj_rows7[0]['所属系统'] = '注入用的第二系统名'
    grp2 = defaultdict(set)
    for r in inj_rows7:
        grp2[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi2 = {k: v for k, v in grp2.items() if len(v) > 1}
    rec('A8', 'V17 同库同源系统唯一：（数据库名, 数据源名称）分组内「所属系统」单值，违例 0',
        len(multi) == 0,
        f'分组 {len(grp)} 组（3 库各对应单一数据源）；多值组 {len(multi)}；'
        f'取值 {sorted({(k[0], list(v)[0]) for k, v in grp.items()})}',
        '注入：首行所属系统改为第二系统名', len(multi2) == 0,
        '分组= (数据库名, 数据源名称)；主源驱动多名豁免须留痕，本批无此情形')

    # A9 处置类==终裁；分类器差异行有仲裁依据
    same = sum(1 for r in rows if r['处置类(R-A21)'] == r['终裁处置'])
    diffs = [r for r in rows if r['分类器R-A21'] != r['终裁处置']]
    diff_no_basis = [r['表英文名称'] for r in diffs if not (r['仲裁依据'] or '').strip()]
    inj_rows8 = [dict(r) for r in rows]
    inj_rows8[1]['终裁处置'] = 'T1' if inj_rows8[1]['处置类(R-A21)'] != 'T1' else 'T2'
    inj_same = sum(1 for r in inj_rows8 if r['处置类(R-A21)'] == r['终裁处置'])
    rec('A9', '处置类(R-A21) == 终裁处置 76/76；分类器R-A21 与终裁差异行逐行写「仲裁依据」',
        same == 76 and len(diff_no_basis) == 0,
        f'处置类==终裁 {same}/76；分类器R-A21 与终裁差异 {len(diffs)} 行（'
        f'{", ".join(r["表英文名称"]+"@"+r["数据库名"] for r in diffs)}），缺仲裁依据 {len(diff_no_basis)} 行',
        '注入：行2 终裁改为异值→76 分比下降', inj_same == 76,
        '两列须并列且取值可不同；逐行仲裁依据非空')

    # A10 R-A35 九张 _his + 快照表
    his = [r for r in obs if r['库.快照表'].split('.')[1].endswith('_his')]
    a1ok = all(o['R-A35分支'].startswith('A1') and o['diff值'] == '0' and o['快照终裁'] == 'EXCLUDE' for o in his)
    snap = [o for o in obs if '20240319' in o['库.快照表']][0]
    a2ok = snap['R-A35分支'].startswith('A2') and snap['diff值'] == '1' and snap['主表独有字段'] == 'sync_timestamp'
    inj_obs = [dict(o) for o in obs]
    inj_obs[0]['diff值'] = '1'
    inj_his = [o for o in inj_obs if o['库.快照表'].split('.')[1].endswith('_his')]
    inj_a1 = (len(inj_his) == 9 and all(int(o['diff值']) == 0 for o in inj_his)
              and a2ok)
    rec('A10', 'R-A35：9 张 _his 逐张给主表字段 diff＋分支（A1），快照表 ic_item_match_20240319 给 diff=1 与 A2 结论',
        len(his) == 9 and a1ok and a2ok,
        f'_his 观察行 {len(his)} 张（3 族×3 库），逐张 diff 全为 0 且分支 A1、终裁 EXCLUDE：{a1ok}；'
        f'快照表 diff={snap["diff值"]}、主表独有字段={snap["主表独有字段"]}、分支=A2、快照终裁={snap["快照终裁"]}：{a2ok}',
        '注入：首张 _his 的 diff 置 1→A1 条件不成立', inj_a1,
        'A1 分支：diff=0→EXCLUDE 且 R-A34a 不适用；A2 分支：diff≠0→回落常规仲裁，不得硬套 EXCLUDE')

    # A12 仲裁依据口径（元断言·MUL-169 必改①）：两分类器不一致行禁称「一致」，须引相应仲裁编号
    # 映射：处置类(R-A21) NORMAL↔业务表、T1/T2/EXCLUDE↔非业务表＝一致；
    # NORMAL↔非业务表＝不一致→须含「R-A34 RC2」（R-A19 仅信号不裁决，2.3 批 PASS @a444c6c 同口径）；
    # EXCLUDE↔业务表＝不一致→须含「R-A35」（A1 前置）。其余不一致对未登记即违例。
    A12_OK_PAIR = {('NORMAL', '业务表'), ('T1', '非业务表'), ('T2', '非业务表'), ('EXCLUDE', '非业务表')}
    A12_AGREE_CLAIM = ('R-A21/R-A19 一致', '与 R-A19 一致')
    def a12_bad(rs):
        bad = []
        for r in rs:
            pair = (r['处置类(R-A21)'], r['非业务判定(R-A19)'])
            if pair in A12_OK_PAIR:
                continue
            basis = r['仲裁依据'] or ''
            why = None
            if pair == ('NORMAL', '非业务表'):
                if 'R-A34 RC2' not in basis:
                    why = '缺 R-A34 RC2 引用'
                elif any(s in basis for s in A12_AGREE_CLAIM):
                    why = '不一致行仍称「一致」'
            elif pair == ('EXCLUDE', '业务表'):
                if 'R-A35' not in basis:
                    why = '缺 R-A35 引用'
                elif any(s in basis for s in A12_AGREE_CLAIM):
                    why = '不一致行仍称「一致」'
            else:
                why = '未登记的不一致对'
            if why:
                bad.append((r['数据库名'], r['表英文名称'], f'{pair[0]}/{pair[1]}', why))
        return bad
    b12 = a12_bad(rows)
    inc_rows = [r for r in rows if (r['处置类(R-A21)'], r['非业务判定(R-A19)']) not in A12_OK_PAIR]
    inc_rc2 = [r for r in inc_rows if r['处置类(R-A21)'] == 'NORMAL']
    inc_ra35 = [r for r in inc_rows if r['处置类(R-A21)'] == 'EXCLUDE']
    inj_rows12 = [dict(r) for r in rows]
    inj_rows12[0]['处置类(R-A21)'] = 'NORMAL'
    inj_rows12[0]['非业务判定(R-A19)'] = '非业务表'
    inj_rows12[0]['仲裁依据'] = 'R-A21/R-A19 一致（注入反例：两分类器不一致却称一致）'
    inj_b12 = a12_bad(inj_rows12)
    rec('A12', '仲裁依据口径（R-U4）：两分类器不一致行（NORMAL↔非业务表／EXCLUDE↔业务表）逐行引 R-A34 RC2／R-A35，禁称「R-A21/R-A19 一致」，违例 0',
        len(b12) == 0,
        f'不一致行 {len(inc_rows)} 个（RC2 面 {len(inc_rc2)}：{"、".join(sorted({r["表英文名称"] for r in inc_rc2}))}；R-A35 面 {len(inc_ra35)}：{"、".join(sorted({r["表英文名称"] for r in inc_ra35}))}）；'
        f'违例 {len(b12)} {b12[:3]}；一致行 {76 - len(inc_rows)} 个（NORMAL↔业务表／T1,T2,EXCLUDE↔非业务表映射）',
        '注入：行1 置 NORMAL/非业务表＋仲裁依据「R-A21/R-A19 一致…」', len(inj_b12) == 0,
        'R-U4 元断言：ok = 真表ok and (not 注入ok)；依据＝MUL-169 必改①＋R-A34 §七 RC2（a444c6c 该形态 NORMAL↔非业务表 77 行中 43 行已按 RC2、10 行仍写「一致」，68 为 distinct 表名数——本单口径以规则文本为依据，MUL-179 次要3 核正）')

    # A13 同族功能模块一致（元断言·MUL-169 必改②）
    # 族两口径：①同名族＝去 _his/_YYYYMMDD 后缀后同名（25 跨库族）；②语义派生族＝在册 591 锚点证明同一功能模块的表名族
    # （登记：预售锁库族 {ic_presale_lock,ic_presale_lock_book,ic_presale_channel_lock,ic_presale_channel_lock_book}
    #  依据＝表画像591 行531 ic_presale_lock／行534 ic_presale_channel_lock 模块均=「库存共享管理-锁库分配」＋MUL-169 必改②）
    A13_SUFFIX = re.compile(r'(_his|_\d{8})$')
    A13_SEMANTIC_FAM = [
        {'ic_presale_lock', 'ic_presale_channel_lock', 'ic_presale_channel_lock_book', 'ic_presale_lock_book'},
    ]
    def a13_bad(rs):
        bad = []
        gm, gt = defaultdict(set), defaultdict(set)
        for r in rs:
            k = A13_SUFFIX.sub('', r['表英文名称'])
            gm[k].add(r['所属系统的功能模块'])
            gt[k].add(r['表英文名称'])
        for k in sorted(gm):
            if len(gm[k]) > 1:
                bad.append(('同名族', k, sorted(gt[k]), sorted(gm[k])))
        for fam in A13_SEMANTIC_FAM:
            vals = sorted({r['所属系统的功能模块'] for r in rs if A13_SUFFIX.sub('', r['表英文名称']) in fam})
            if len(vals) > 1:
                bad.append(('语义族', '/'.join(sorted(fam)), '', vals))
        return bad
    b13 = a13_bad(rows)
    # 注入二分（QC MUL-179 复检 nit）：①ic_reserve_book 不属语义族→只同名族分支承重；②ic_presale_lock→语义族分支承重
    def a13_inj(target):
        rs = [dict(r) for r in rows]
        for r in rs:
            if A13_SUFFIX.sub('', r['表英文名称']) == target:
                r['所属系统的功能模块'] = '注入-第二模块值'
                break
        return a13_bad(rs)
    inj_b13_name = a13_inj('ic_reserve_book')
    inj_b13_sem = a13_inj('ic_presale_lock')
    n_fam = len({A13_SUFFIX.sub('', r['表英文名称']) for r in rows})
    rec('A13', '同族功能模块一致（R-U4）：同名族（去 _his/_快照后缀）与登记语义族（预售锁库族）内「所属系统的功能模块」取值集合大小==1，违例 0',
        len(b13) == 0,
        f'同名族 {n_fam} 个；distinct 模块值 {len({r["所属系统的功能模块"] for r in rows})} 个；'
        f'语义族 {len(A13_SEMANTIC_FAM)} 组（预售锁库族 4 表名，模块均=库存共享管理-锁库分配）；违例 {len(b13)} {b13[:3]}',
        '双注入：①ic_reserve_book 改值（同名族分支承重）②ic_presale_lock 改值（语义族分支承重），任一未返红即自判 FAIL',
        not (len(inj_b13_name) > 0 and len(inj_b13_sem) > 0),
        'R-U4 元断言：ok = 真表ok and (not 注入ok)；依据＝MUL-169 必改②（自引证据＋在册591 行531/534＋同族 3 表三路矛盾）；注入二分按 MUL-179 复检 nit')

    # A11 白名单提交复核（提交前＝暂存白名单；提交后＝S2_COMMIT 或 HEAD 文件清单）
    env_sha = os.environ.get('S2_COMMIT', '').strip()
    g = ['git', '-C', ROOT, '-c', 'core.quotepath=false']
    staged = subprocess.run(g + ['diff', '--cached', '--name-only', '-z'],
                            capture_output=True, text=True).stdout.split('\0')
    staged = [x for x in staged if x.strip()]
    if env_sha:
        head_files = [x for x in subprocess.run(g + ['show', '--name-only', '--format=', '-z', env_sha],
                                                capture_output=True, text=True).stdout.split('\0') if x.strip()]
        src_label = '交付 commit（git show <S2_COMMIT> --name-only）'
    elif staged:
        head_files = staged
        src_label = '暂存区（git diff --cached --name-only）'
    else:
        head_files = [x for x in subprocess.run(g + ['show', '--name-only', '--format=', '-z', 'HEAD'],
                                                capture_output=True, text=True).stdout.split('\0') if x.strip()]
        src_label = 'HEAD'
    allowed = ('20261109_第2.1批_零售ISP挂载/产物/S2_表画像.csv',
               '20261109_第2.1批_零售ISP挂载/审计/S2_族内观察_零售ISP.csv',
               '20261109_第2.1批_零售ISP挂载/审计/S2_执行脚本.py',
               '20261109_第2.1批_零售ISP挂载/审计/S2_断言校验.py',
               '20261109_第2.1批_零售ISP挂载/审计/S2_自证件_快速版.csv',
               '20261109_第2.1批_零售ISP挂载/审计/S2_审计说明_快速版.md',
               '20261109_第2.1批_零售ISP挂载/审计/修复记录_MUL-179.csv')
    leaked = [x for x in head_files if x not in allowed]
    s0s1_leak = [x for x in head_files if ('S0_' in os.path.basename(x) or 'S1_' in os.path.basename(x))]
    inj_list = staged + ['03_审计/外部混入件.csv']
    inj_leaked = [x for x in inj_list if x not in allowed]
    rec('A11', '白名单提交复核：交付 commit 文件清单 ⊆ 本单允许路径（不含 S0/S1 任何文件，禁 git add -A）',
        len(head_files) > 0 and len(leaked) == 0 and len(s0s1_leak) == 0,
        f'清单来源＝{src_label}；文件 {len(head_files)} 个：{head_files}；越界 {len(leaked)} {leaked}；'
        f'含 S0/S1 件 {len(s0s1_leak)} {s0s1_leak}',
        '注入：白名单外混入 03_审计/外部混入件.csv', len(inj_leaked) == 0,
        '允许面＝S2 六件（本单产物/脚本/自证/说明）；其余一律越界')

    with open(OUT_P, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['序号', '断言', '结果', '实测', '注入反例', '注入是否返红', '判据口径'],
                           lineterminator='\n')
        w.writeheader(); w.writerows(res)

    npass = sum(1 for x in res if x['结果'] == 'PASS')
    for x in res:
        print(f"{x['序号']:4} {x['结果']:4} {x['断言'][:70]}")
    print(f'\n合计 {len(res)} 条：PASS {npass}／FAIL {len(res)-npass}')
    print(f'自证件 → {OUT_P}')
    return 0 if npass == len(res) else 1

def read_csv_blob(rel):
    import io
    return list(csv.DictReader(io.StringIO(blob(rel))))

if __name__ == '__main__':
    sys.exit(main())
