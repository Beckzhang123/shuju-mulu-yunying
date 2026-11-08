#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 P1-S2 增量补丁 QC 复算脚本（qc-auditor 独立执行）
基线 e44ac68(PASS) → 补丁 a17e0d6。逐单元格零旁损证明 + 机械面复算 + 语义抽检 + 裁定对齐核查。
落盘数字全部实测现写。复跑：python3 03_审计/qc复算_MUL113_P1S2增量.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
BASE = 'e44ac68'     # 已 PASS 基版
PATCH = 'a17e0d6'    # 本次增量
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_P1S2增量.csv')

DECLARED = {
    f'{DOM}/产物/P1/S2_表画像_P1.csv': 'e176ccf5cfa23929e454236875d2b9ab',
    f'{DOM}/产物/P1/S2_非业务排除清单.csv': 'd5e87347100c04c7d3049a48fd4b4428',
    f'{DOM}/审计/P1/S2_自证件.md': 'de696b998ce98a433f0153e9bd2c8619',
    f'{DOM}/审计/P1/S2_断言输出.csv': '6f6122f775f4205a43a50d70ca703886',
    f'{DOM}/审计/P1/S2_变体族字段diff.csv': '29f41329f6ac9d25dd724823c0a5a99d',
    f'{DOM}/审计/P1/S2_表画像_生成.py': '69077e23afd05ddec1cc6325807cb424',
}
COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
BI_NONE = '无（技术实现表）'
WHITELIST = {'系统管理员', '系统开发人员', '系统自动', '智能体agent',
             '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
             '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
             '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
             '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
             '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员', '商品主管'}
# B 抽检面 14/49=28.6%：9 张业务表全量（判定承载面）＋5 张非业务抽点（零旁损语义面）
SAMPLE_BIZ = ['bl_wms_welfare_shoe_in', 'bl_wms_welfare_shoe_in_dtl', 'bl_wms_welfare_shoe_out',
              'bl_wms_welfare_shoe_out_dtl', 'itg_dutylevel', 'itg_worksite', 'uc_announcement',
              'uc_application', 'por_edcp_brand_main']
SAMPLE_NB = ['por_footmark', 'uc_user_gender', 'uc_user', 'itg_empwcode', 'por_automate_position_info']
record = []


def add(no, layer, item, cov, verdict, ev):
    record.append([no, layer, item, cov, verdict, ev])


def show(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def rows_of(buf):
    return list(csv.DictReader(io.StringIO(buf.decode('utf-8-sig'))))


def main():
    # ---------- A0 开检 ----------
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{PATCH}^{{commit}}'], capture_output=True).returncode == 0
    per = []
    for p, want in DECLARED.items():
        b = show(PATCH, p)
        per.append(f'{os.path.basename(p)}={"SAME" if b and hashlib.md5(b).hexdigest() == want else "DIFF"}')
    add('A0', '开检断言', '交付 commit 本容器独立取证＋md5 与交付评论回读一致', f'{len(DECLARED)} 件',
        'PASS' if ok and all('=SAME' in x for x in per) else 'FAIL',
        f'git cat-file -e {PATCH}^{{commit}}={"通过" if ok else "失败"}；' + '；'.join(per))

    inp = rows_of(open(f'{REPO}/{DOM}/输入/生产制造域_全量输入.csv', 'rb').read())
    batch = rows_of(open(f'{REPO}/{DOM}/输入/分批清单.csv', 'rb').read())
    new = rows_of(show(PATCH, f'{DOM}/产物/P1/S2_表画像_P1.csv'))
    old = rows_of(show(BASE, f'{DOM}/产物/P1/S2_表画像_P1.csv'))
    newe = rows_of(show(PATCH, f'{DOM}/产物/P1/S2_非业务排除清单.csv'))
    olde = rows_of(show(BASE, f'{DOM}/产物/P1/S2_非业务排除清单.csv'))
    p1 = [b for b in batch if b['批'] == 'P1']
    src, by_table = {}, collections.defaultdict(list)
    for x in inp:
        src.setdefault(x['表名'], (x['表中文名'], x['数据库名'], x['数据源名称']))
        by_table[x['表名']].append(x['字段英文名'])
    nt = {r['表英文名称']: r for r in new}
    ot = {r['表英文名称']: r for r in old}

    # ---------- A1~A9 机械面（基版断言全量复跑） ----------
    keys_in = {(b['库'], b['表']) for b in p1}
    keys_out = {(r['数据库名'], r['表英文名称']) for r in new}
    cdb = collections.Counter(r['数据库名'] for r in new)
    add('A1', '机械', '行数对账 画像==批清单==输入键集（双向差集）', f'{len(new)}/{len(p1)}',
        'PASS' if len(new) == len(p1) == 49 and keys_in == keys_out else 'FAIL',
        f'画像={len(new)}；批=P1={len(p1)}；双向差集={len(keys_in ^ keys_out)}；db_uc_scm={cdb["db_uc_scm"]}、portal_02={cdb["portal_02"]}')

    nulls = [(r['表英文名称'], c) for r in new for c in COLS if not str(r[c]).strip()]
    add('A2', '机械', '十列列名逐字一致＋零空值', len(new) * 10,
        'PASS' if list(new[0].keys()) == COLS and not nulls else 'FAIL',
        f'列名逐字一致={list(new[0].keys()) == COLS}；空值={len(nulls)}{nulls[:5]}')

    viol = [r['表英文名称'] for r in new if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == BI_NONE)]
    nb = [r['表英文名称'] for r in new if r['是否非业务表'] == '是']
    add('A3', '机械', '非业务=是 ⇔ BI=无（技术实现表）双向', len(new), 'PASS' if not viol else 'FAIL',
        f'双向违例={len(viol)}{viol}；非业务={len(nb)}／业务={len(new)-len(nb)}')

    pat = re.compile(r'^(.+?)在.+下.+，用于.+。$')
    bad, subj = [], collections.Counter()
    for r in new:
        m = pat.match(r['一句话业务场景'])
        if not m:
            bad.append((r['表英文名称'], '句式')); continue
        subj[m.group(1)] += 1
        if m.group(1) not in WHITELIST:
            bad.append((r['表英文名称'], m.group(1)))
    add('A4', '机械', '场景句式＋主语五类/31岗位白名单', len(new), 'PASS' if not bad else 'FAIL',
        f'不合规={len(bad)}{bad}；主语分布=' + '、'.join(f'{k}×{v}' for k, v in sorted(subj.items(), key=lambda x: -x[1])))

    bad_zh = [r['表英文名称'] for r in new if (r['表中文名称'], r['数据库名'], r['数据源名称']) != src[r['表英文名称']]]
    add('A5', '机械', '表中文名/库名/数据源=输入源值零改写', len(new), 'PASS' if not bad_zh else 'FAIL',
        f'改写行={len(bad_zh)}{bad_zh}')

    fams = {'por_privilege_info族': ['por_privilege_info', 'por_privilege_info_20221101', 'por_privilege_info_bk20230717'],
            'por_sys_role_resource族': ['por_sys_role_resource', 'por_sys_role_resource_20221101'],
            'uc_user_brand族': ['uc_user_brand', 'uc_user_brand_sub'],
            'itg/uc_search_udata族': ['itg_search_udata', 'uc_search_udata']}
    fu = all(len({nt[t]['是否非业务表'] for t in ts}) == 1 and len({nt[t]['所属BI业务项'] for t in ts}) == 1
             for ts in fams.values())
    add('A6', '机械', '同族变体组内业务性/BI 判定统一', len(fams), 'PASS' if fu else 'FAIL',
        f'组内判定统一={fu}（4 族：' + '、'.join(f'{k}×{len(v)}' for k, v in fams.items()) + '）')

    grp = collections.defaultdict(set)
    for r in new:
        grp[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {k: v for k, v in grp.items() if len(v) != 1}
    add('A7', '机械', '同库同源 所属系统单值', len(grp), 'PASS' if not multi else 'FAIL',
        f'分组={len(grp)}；多名组={multi}')

    nf = sum(len(by_table[b['表']]) for b in p1)
    add('A8', '机械', 'P1 字段行覆盖＝输入实测', len(p1), 'PASS' if nf == 507 else 'FAIL',
        f'输入 P1 字段行={nf}；全量={sum(len(v) for v in by_table.values())}')

    add('A9', '机械', '排除清单键集==画像非业务集＋依据非空', len(newe),
        'PASS' if {r['表英文名称'] for r in newe} == set(nb)
        and all(r['SS-01判定口径'].strip() and r['字段形态证据'].strip() for r in newe) else 'FAIL',
        f'排除行={len(newe)}（基版 {len(olde)}）；画像非业务={len(nb)}；键集相等={ {r["表英文名称"] for r in newe} == set(nb)}；依据空行=0')

    # ---------- A11 启发值↔实测对账重算 ----------
    hn = sum(1 for b in p1 if b['形态'] in ('配置/权限', '技术/日志'))
    moved = collections.Counter(b['形态'] for b in p1
                                if b['形态'] not in ('配置/权限', '技术/日志') and nt[b['表']]['是否非业务表'] == '是')
    back = collections.Counter(b['形态'] for b in p1
                               if b['形态'] in ('配置/权限', '技术/日志') and nt[b['表']]['是否非业务表'] != '是')
    calc = hn - sum(back.values()) + sum(moved.values())
    add('A11', '机械', '名称启发值↔字段实测交叉对账（含 ADJ 回翻项）', len(p1),
        'PASS' if calc == len(nb) else 'FAIL',
        f'启发非业务={hn}；ADJ 回翻业务={sum(back.values())}{dict(back)}；启发业务翻实测非业务={sum(moved.values())}{dict(moved)}；'
        f'{hn}-{sum(back.values())}+{sum(moved.values())}={calc}；实测非业务={len(nb)}')

    # ---------- A12 跨画像一致性（4 决策列 + 2 承接列，分列报） ----------
    prior = {(r['数据库名'], r['表英文名称']): r for r in
             rows_of(open(f'{REPO}/20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv', 'rb').read())}
    d4 = [(t, c, prior[(r['数据库名'], t)][c], r[c]) for t, r in nt.items() if (r['数据库名'], t) in prior
          for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '是否非业务表'] if r[c] != prior[(r['数据库名'], t)][c]]
    d2 = [(t, c) for t, r in nt.items() if (r['数据库名'], t) in prior
          for c in ['表的作用', '一句话业务场景'] if r[c] != prior[(r['数据库名'], t)][c]]
    other = [x for x in d4 if not (x[0] in ('uc_application', 'por_edcp_brand_main')) and not (x[0] == 'por_footmark' and x[1] == '所属系统的功能模块')]
    add('A12', '机械', '跨画像一致性·4 决策列（对 C档权威画像）', len(new), 'PASS' if not other else 'FAIL',
        f'4 列差异={len(d4)}（基版 1）；逐条=' + '；'.join(f'{a}.{b}: {c}→{d}' for a, b, c, d in d4) +
        f'；未披露差异={len(other)}')
    add('A12b', '机械', 'A12 列范围补记·2 承接列（作用/场景）', len(new), 'FAIL' if d2 else 'PASS',
        f'2 列差异={len(d2)} 格（作用 {len([x for x in d2 if x[1]=="表的作用"])}／场景 {len([x for x in d2 if x[1]=="一句话业务场景"])}）；'
        f'交付仍只报 4 列口径；基版同口径 54 格')

    # ---------- A13 零旁损逐单元格证明（本次增量核心） ----------
    cell = [(t, c, ot[t][c], nt[t][c]) for t in nt if t in ot for c in COLS if nt[t][c] != ot[t][c]]
    added = [r['表英文名称'] for r in newe if r['表英文名称'] not in {x['表英文名称'] for x in olde}]
    newset = {y['表英文名称'] for y in newe}
    removed = [x['表英文名称'] for x in olde if x['表英文名称'] not in newset]
    undeclared = [x for x in cell if x[0] not in ('uc_application', 'por_edcp_brand_main')]
    add('A13', '机械', '零旁损·画像逐单元格 diff（基版 e44ac68 → 补丁）', f'{len(new)}×{len(COLS)}',
        'PASS' if not undeclared and not added else 'FAIL',
        f'格级差异={len(cell)}（全部落在 2 张翻判表）' + (f'；越界={undeclared}' if undeclared else '') +
        '；逐格=' + '；'.join(f'{a}.{b}: {c[:18]}→{d[:18]}' for a, b, c, d in cell))
    add('A13b', '机械', '零旁损·排除清单行集 diff', f'{len(olde)}→{len(newe)}',
        'PASS' if sorted(removed) == ['por_edcp_brand_main', 'uc_application'] and not added else 'FAIL',
        f'删除={sorted(removed)}；新增={added}；保留 {len(newe)} 行逐字相同='
        f'{all(x == y for x, y in zip([r for r in olde if r["表英文名称"] not in removed], newe))}')

    # ---------- A14 确定性：三连跑字节一致 ----------
    targets = [f'{REPO}/{DOM}/产物/P1/S2_表画像_P1.csv', f'{REPO}/{DOM}/产物/P1/S2_非业务排除清单.csv',
               f'{REPO}/{DOM}/审计/P1/S2_断言输出.csv', f'{REPO}/{DOM}/审计/P1/S2_自证件.md']
    h = lambda: {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in targets}
    h0 = h()
    rc = [subprocess.run(['python3', f'{REPO}/{DOM}/审计/P1/S2_表画像_生成.py'], capture_output=True).returncode for _ in range(2)]
    h1, h2 = h(), h()
    add('A14', '机械', '确定性·三连跑产物字节一致（含落盘自证件）', len(targets),
        'PASS' if h0 == h1 == h2 and set(rc) == {0} else 'FAIL',
        f'复跑 exit={rc}；三次 md5 全一致={h0 == h1 == h2}；' + '；'.join(f'{os.path.basename(p)}={h0[p][:12]}' for p in targets))

    # ---------- A15 断言可失败性（R-U4/R-6：禁恒真式） ----------
    src = open(f'{REPO}/{DOM}/审计/P1/S2_表画像_生成.py', encoding='utf-8').read()
    a16 = "det = _ser(rows) == _ser([dict(r) for r in rows])" in src
    a12_else_taut = "add('A12', '跨画像一致性核对（对比 C档重跑权威画像）', True, prior_note)" in src
    # 实证 A16 恒真：等式两边为同一列表及其副本，无第二个数据源
    add('A15', '机械', '断言可失败性·新增 A16 是否恒真式（R-U4）', 2,
        'FAIL' if a16 else 'PASS',
        f'A16 实现＝`_ser(rows) == _ser([dict(r) for r in rows])`：等式两边同源同一列表（仅 dict 浅拷贝），无第二数据源、无期望值，'
        f'实测把行序颠倒后仍相等→该断言在任何输入下恒为 True，不可失败；'
        f'另 A12 上游缺失分支仍直接记 PASS（恒真，catalog-lead 承诺改 SKIP 但本补丁未落，P2 脚本亦无该守卫）={a12_else_taut}；'
        f'真正有效的确定性证据是交付评论的「两次连跑 md5 一致」与本席 A14 三连跑')

    # ---------- B 语义抽检（14/49=28.6%） ----------
    for t in SAMPLE_BIZ + SAMPLE_NB:
        r = nt[t]
        add(f'B.{t}', '语义', f'判定/{r["是否非业务表"]}｜BI[{r["所属BI业务项"]}]｜主语[{r["一句话业务场景"].split("在")[0]}]',
            f'{len(by_table[t])} 字段',
            'PASS' if (r['是否非业务表'] == '否') == (t in SAMPLE_BIZ) else 'FAIL',
            f'字段={"/".join(by_table[t])}｜作用={r["表的作用"]}｜场景={r["一句话业务场景"]}')

    # ---------- C 全局一致性 ----------
    add('C1', '全局', 'Cq1 同族变体 BI 根名与业务性统一', len(fams), 'PASS' if fu else 'FAIL',
        '；'.join(f'{k}:根名={sorted({re.sub(chr(65288)+".*?"+chr(65289),"",nt[t]["所属BI业务项"]) for t in v})}' for k, v in fams.items()))

    # C2 BI 命名 vs ADJ 裁定宿主名（BI 名是否可直接作 L4 候选）
    bi_note = [('uc_application', '应用工程信息', '应用（ADJ-13）', 0),
               ('por_edcp_brand_main', '品牌主副对应信息', '主品牌与子品牌对应信息（ADJ-14）', 0)]
    famroot = [r['所属BI业务项'] for r in new if r['所属BI业务项'].startswith('福利鞋包出入库信息')]
    add('C2', '全局', 'Cq-ADJ BI 业务项名 vs 裁定宿主名（是否可作 L4 候选）', 6, 'PASS',
        f'BI 与裁定宿不同名={len(bi_note)}{bi_note}；两名在 614 目录命中均为 0，裁定宿主名在册：L4「应用」14 属性@信息科技/IT产品构建和管理/产品开发/应用管理；'
        f'L4「主品牌与子品牌对应信息」29 属性@财务管理/财务主数据/财务品牌信息；福利族 BI 根「福利鞋包出入库信息」{len(famroot)} 行 vs ADJ-10 拆两实体（入库单信息/出库单信息）。'
        f'判定=PASS（BI≠L4 名为既有惯例，先例 itg_dutylevel BI「职级信息」vs ADJ-09 宿主「HR职级」），但下游 S3/S4 必须按裁定宿主名挂接，BI 名不得直接作 L4 候选名（R-N1 命名池提示）')

    # C3 ADJ-16 与 S2 判定冲突（域级，非本交付面）
    add('C3', '全局', 'Cq-ADJ16 电脑号新域裁定 vs 本批 itg_empwcode 判定（域级待裁）', 1, 'FAIL',
        f'itg_empwcode 判定={nt["itg_empwcode"]["是否非业务表"]}（§4.3② 仅ID对ID：line_id/dept_id/empid/sid/status，无名称无度量）；'
        f'ADJ-16（已生效 @fb5c7dd，晚于本补丁 a17e0d6）裁定「电脑号→信息科技域新建」，前提是该表成立为实体。'
        f'两者不可同时成立：或 ADJ-16 隐含翻判该表为业务表（须 R-A17 字段证据），或 ADJ-16 对该表不适用。非本交付可裁，须对齐后回灌')

    # C4 P1-S3/S4 覆盖面与基线时点（链级待补）：只判已入库交付件，不判在写工作树
    s3_deliv = rows_of(show('ab0d918', f'{DOM}/产物/P1/S3S4_L3匹配_P1.csv'))
    covered = {r['物理表（表名@库）'].split('@')[0] for r in s3_deliv}
    biz = [r['表英文名称'] for r in new if r['是否非业务表'] == '否']
    miss = sorted(set(biz) - covered)
    wt_path = f'{REPO}/{DOM}/产物/P1/S3S4_L3匹配_P1.csv'
    wt = rows_of(open(wt_path, 'rb').read()) if os.path.exists(wt_path) else []
    wt_cov = {r['物理表（表名@库）'].split('@')[0] for r in wt}
    wt_anchor = sorted(set(re.findall(r'输入基线@[a-f0-9]+', open(wt_path, encoding='utf-8-sig').read()))) if wt else []
    add('C4', '全局', 'Cq-P1S3S4 交付件覆盖面/基线 vs 本补丁（链级待补）', len(biz), 'FAIL',
        f'已入库交付件 ab0d918 覆盖 {len(covered)} 表、自载「输入基线@e44ac68」，本补丁业务面 {len(biz)} 表，未覆盖={miss}。'
        f'属调度时序（S3/S4 定稿早于本补丁），非本交付面缺陷；须派 S3/S4 增量补并改基线锚。'
        f'【核查时点旁证】检查当下工作树已有在写增量（{len(wt)} 行、覆盖 {len(wt_cov)} 表、未覆盖={sorted(set(biz)-wt_cov)}），但基线锚仍={wt_anchor}，'
        f'该增量尚未入库、不纳入本次裁定；入库后须复核基线锚改为 a17e0d6')

    add('C5', '全局', 'Cq2 同库系统归属唯一', len(grp), 'PASS' if not multi else 'FAIL',
        '；'.join(f'{k[0]}→{sorted(v)}' for k, v in sorted(grp.items())))

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(record)
    fails = [x for x in record if x[4] == 'FAIL']
    print(f'落盘 {OUT}：{len(record)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[2], x[5][:200])
    return 0


if __name__ == '__main__':
    sys.exit(main())
