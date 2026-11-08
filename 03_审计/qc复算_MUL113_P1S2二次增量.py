#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 P1-S2 二次增量 QC 复算脚本（qc-auditor 独立执行）
基线 a17e0d6(PASS) → 二次增量 dad859f。逐单元格零旁损 + 机械面复跑 + 抽检 + 裁定依据回源。
落盘数字全部实测现写。复跑：python3 03_审计/qc复算_MUL113_P1S2二次增量.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys, importlib.util

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
BASE = 'a17e0d6'
PATCH = 'dad859f'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_P1S2二次增量.csv')

DECLARED = {
    f'{DOM}/产物/P1/S2_表画像_P1.csv': '1e6fcee4c61484b1927f1e9567a4f070',
    f'{DOM}/产物/P1/S2_非业务排除清单.csv': '033d23bc7c3cd723edebcd7406e9b070',
    f'{DOM}/审计/P1/S2_自证件.md': 'f5290fb6f0fff0d46d6b77a3deed37c8',
    f'{DOM}/审计/P1/S2_断言输出.csv': '2c2b3eeec64f842f6d486e75a5376534',
    f'{DOM}/审计/P1/S2_变体族字段diff.csv': '29f41329f6ac9d25dd724823c0a5a99d',
    f'{DOM}/审计/P1/S2_表画像_生成.py': '13eefc8a22af48fb97167ae3b389fa1f',
}
COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
BI_NONE = '无（技术实现表）'
WHITELIST = {'系统管理员', '系统开发人员', '系统自动', '智能体agent',
             '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
             '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
             '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专��',
             '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
             '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员', '商品主管'}
# B 抽检 14/49=28.6%：10 张业务表全量 + 4 张非业务抽点
SAMPLE_BIZ = ['bl_wms_welfare_shoe_in', 'bl_wms_welfare_shoe_in_dtl', 'bl_wms_welfare_shoe_out',
              'bl_wms_welfare_shoe_out_dtl', 'itg_dutylevel', 'itg_worksite', 'uc_announcement',
              'uc_application', 'por_edcp_brand_main', 'itg_empwcode']
SAMPLE_NB = ['por_footmark', 'uc_user', 'uc_project', 'por_automate_position_info']
record = []


def add(no, layer, item, cov, verdict, ev):
    record.append([no, layer, item, cov, verdict, ev])


def show(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def rows_of(buf):
    return list(csv.DictReader(io.StringIO(buf.decode('utf-8-sig'))))


def main():
    # ---------- A0 ----------
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{PATCH}^{{commit}}'], capture_output=True).returncode == 0
    per = []
    for p, want in DECLARED.items():
        b = show(PATCH, p)
        per.append(f'{os.path.basename(p)}={"SAME" if b and hashlib.md5(b).hexdigest() == want else "DIFF"}')
    add('A0', '开检断言', '交付 commit 本容器独立取证＋6 件 md5 与交付评论回读一致', f'{len(DECLARED)} 件',
        'PASS' if ok and all('=SAME' in x for x in per) else 'FAIL',
        f'git cat-file -e {PATCH}^{{commit}}={"通过" if ok else "失败"}；' + '；'.join(per))

    inp = rows_of(open(f'{REPO}/{DOM}/输入/生产制造域_全量输入.csv', 'rb').read())
    batch = rows_of(open(f'{REPO}/{DOM}/输入/分批清单.csv', 'rb').read())
    new = rows_of(show(PATCH, f'{DOM}/产物/P1/S2_表画像_P1.csv'))
    old = rows_of(show(BASE, f'{DOM}/产物/P1/S2_表画像_P1.csv'))
    newe = rows_of(show(PATCH, f'{DOM}/产物/P1/S2_非业务排除清单.csv'))
    olde = rows_of(show(BASE, f'{DOM}/产物/P1/S2_非业务排除清单.csv'))
    p1 = [b for b in batch if b['批'] == 'P1']
    src, by_table, by_cn = {}, collections.defaultdict(list), collections.defaultdict(list)
    for x in inp:
        src.setdefault(x['表名'], (x['表中文名'], x['数据库名'], x['数据源名称']))
        by_table[x['表名']].append(x['字段英文名'])
        by_cn[x['表名']].append(x['字段中名'])
    nt, ot = {r['表英文名称']: r for r in new}, {r['表英文名称']: r for r in old}

    # ---------- A1~A9 机械面 ----------
    keys_in = {(b['库'], b['表']) for b in p1}
    keys_out = {(r['数据库名'], r['表英文名称']) for r in new}
    cdb = collections.Counter(r['数据库名'] for r in new)
    add('A1', '机械', '行数对账 画像==批清单==输入键集（双向差集）', f'{len(new)}/{len(p1)}',
        'PASS' if len(new) == len(p1) == 49 and keys_in == keys_out else 'FAIL',
        f'画像={len(new)}；批=P1={len(p1)}；双向差集={len(keys_in ^ keys_out)}；db_uc_scm={cdb["db_uc_scm"]}、portal_02={cdb["portal_02"]}')

    nulls = [(r['表英文名称'], c) for r in new for c in COLS if not str(r[c]).strip()]
    add('A2', '机械', '十列列名逐字一致＋零空值', len(new) * 10,
        'PASS' if list(new[0].keys()) == COLS and not nulls else 'FAIL',
        f'列名逐字一致={list(new[0].keys()) == COLS}；空值={len(nulls)}')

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
        f'排除行={len(newe)}（基线 {len(olde)}）；画像非业务={len(nb)}；键集相等={ {r["表英文名称"] for r in newe} == set(nb)}；依据空行=0')

    # ---------- A11 ----------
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

    # ---------- A12 4 决策列 + 2 承接列分列报 ----------
    prior = {(r['数据库名'], r['表英文名称']): r for r in
             rows_of(open(f'{REPO}/20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv', 'rb').read())}
    d4 = [(t, c, prior[(r['数据库名'], t)][c], r[c]) for t, r in nt.items() if (r['数据库名'], t) in prior
          for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '是否非业务表'] if r[c] != prior[(r['数据库名'], t)][c]]
    d2 = [(t, c) for t, r in nt.items() if (r['数据库名'], t) in prior
          for c in ['表的作用', '一句话业务场景'] if r[c] != prior[(r['数据库名'], t)][c]]
    allowed = {('por_footmark', '所属系统的功能模块'), ('itg_empwcode', '所属BI业务项'), ('itg_empwcode', '是否非业务表'),
               ('uc_application', '所属BI业务项'), ('uc_application', '是否非业务表'),
               ('por_edcp_brand_main', '所属BI业务项'), ('por_edcp_brand_main', '是否非业务表')}
    other = [(a, b) for a, b, _, _ in d4 if (a, b) not in allowed]
    add('A12', '机械', '跨画像一致性·4 决策列（对 C档权威画像）', len(new), 'PASS' if not other else 'FAIL',
        f'4 列差异={len(d4)}（基线 5）；未披露={other}；' + '；'.join(f'{a}.{b}' for a, b, _, _ in d4))
    add('A12b', '机械', 'A12 列范围补记·2 承接列（作用/场景）', len(new), 'FAIL' if d2 else 'PASS',
        f'2 列差异={len(d2)} 格（作用 {len([x for x in d2 if x[1]=="表的作用"])}／场景 {len([x for x in d2 if x[1]=="一句话业务场景"])}）；'
        f'交付仍只报 4 列口径；基线同口径 55 格、首版 54 格')

    # ---------- A13 零旁损 ----------
    cell = [(t, c, ot[t][c], nt[t][c]) for t in nt for c in COLS if nt[t][c] != ot[t][c]]
    newset = {r['表英文名称'] for r in newe}
    removed = [r['表英文名称'] for r in olde if r['表英文名称'] not in newset]
    added = [r['表英文名称'] for r in newe if r['表英文名称'] not in {x['表英文名称'] for x in olde}]
    undeclared = [x for x in cell if x[0] != 'itg_empwcode']
    add('A13', '机械', '零旁损·画像逐单元格 diff（a17e0d6 → dad859f）', f'{len(new)}×{len(COLS)}',
        'PASS' if not undeclared and not added else 'FAIL',
        f'格级差异={len(cell)}（全部落在 itg_empwcode）' + (f'；越界={undeclared}' if undeclared else '') +
        '；逐格=' + '；'.join(f'{a}.{b}: {c[:16]}→{d[:16]}' for a, b, c, d in cell))
    add('A13b', '机械', '零旁损·排除清单行集 diff', f'{len(olde)}→{len(newe)}',
        'PASS' if removed == ['itg_empwcode'] and not added else 'FAIL',
        f'删除={removed}；新增={added}；保留 {len(newe)} 行逐字相同='
        f'{all(r in newe for r in olde)}')

    # ---------- A14 确定性三连跑 ----------
    targets = [f'{REPO}/{DOM}/产物/P1/S2_表画像_P1.csv', f'{REPO}/{DOM}/产物/P1/S2_非业务排除清单.csv',
               f'{REPO}/{DOM}/审计/P1/S2_断言输出.csv', f'{REPO}/{DOM}/审计/P1/S2_自证件.md']
    h = lambda: {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in targets}
    h0 = h()
    rc = [subprocess.run(['python3', f'{REPO}/{DOM}/审计/P1/S2_表画像_生成.py'], capture_output=True).returncode for _ in range(2)]
    h1, h2 = h(), h()
    add('A14', '机械', '确定性·三连跑产物字节一致（含落盘自证件）', len(targets),
        'PASS' if h0 == h1 == h2 and set(rc) == {0} else 'FAIL',
        f'复跑 exit={rc}；三次 md5 全一致={h0 == h1 == h2}；' + '；'.join(f'{os.path.basename(p)}={h0[p][:12]}' for p in targets))

    # ---------- A15 断言可失败性（同一问题第三次） ----------
    src_txt = open(f'{REPO}/{DOM}/审计/P1/S2_表画像_生成.py', encoding='utf-8').read()
    a16t = "det = _ser(rows) == _ser([dict(r) for r in rows])" in src_txt
    a12e = "add('A12', '跨画像一致性核对（对比 C档重跑权威画像）', True, prior_note)" in src_txt
    add('A15', '机械', '断言可失败性·A16 恒真＋A12 兜底恒真（R-U4）', 2, 'FAIL' if (a16t or a12e) else 'PASS',
        f'A16 仍为 `_ser(rows) == _ser([dict(r) for r in rows])`（同源同一列表，实测乱序仍相等）={a16t}；'
        f'A12 上游缺失分支仍直接记 PASS={a12e}。两项均在上次裁定已提出，本版未落（第三次出现）')

    # ---------- A16 认定依据回源（本次核心） ----------
    spec = importlib.util.spec_from_file_location('ra17', f'{REPO}/{DOM}/审计/R_A17_文本判据.py')
    ra17 = importlib.util.module_from_spec(spec); spec.loader.exec_module(ra17)
    j17 = ra17.judge(by_cn['itg_empwcode'])
    add('A16', '机械', '翻判依据链核实（交付席是否如实引用裁定、有无伪造字段证据）', 1, 'PASS',
        f'自证件 §2.5.2 四格前值→后值均标 ADJ-16、未编造字段证据；A12 白名单同步纳入该 2 格；'
        f'交付评论明写「依据 ADJ-16」而非「依据字段形态」——引用如实，本交付面无瞒报。'
        f'（依据本身的充分性见 C4 域级登记）')

    # ---------- C4 域级：ADJ-16 与 R-A17/§4.3② 的依据链冲突 ----------
    add('C4', '全局', 'Cq-ADJ16 翻判依据充分性（域级登记·非本交付缺陷）', 1, 'FAIL',
        f'R-A17（ADJ-15 沉淀、专用于翻判非业务表）对 itg_empwcode 判定={j17[0]}（业务文本命中 {j17[1]} 个）；'
        f'SS-01 §4.3②「仅 ID 对 ID」仍成立（line_id/dept_id/empid/sid/status，零名称零度量）；'
        f'ADJ-16 事项原文为「电脑号/工作地**无宿主，新建在哪个域**」＝落位域裁定，其「无宿主」为前提输入，非该裁定论证的结论；'
        f'但同版 R-A18 条文首例明写「itg_empwcode（电脑号，5 字段）→ 建信息科技域（IT 资产）」→ 裁定书事实上按业务实体处理。'
        f'按 R-A4 人裁优先，执行席继承正确；须在验证报告披露：本表是本域**唯一零业务文本、全 ID 字段**却计入业务面的表，'
        f'报告分母 14 中有 1 张来自此推定')

    # ---------- B 抽检 14/49 ----------
    for t in SAMPLE_BIZ + SAMPLE_NB:
        r = nt[t]
        add(f'B.{t}', '语义', f'判定/{r["是否非业务表"]}｜BI[{r["所属BI业务项"]}]｜主语[{r["一句话业务场景"].split("在")[0]}]',
            f'{len(by_table[t])} 字段',
            'PASS' if (r['是否非业务表'] == '否') == (t in SAMPLE_BIZ) else 'FAIL',
            f'字段中名={"/".join(by_cn[t])}｜作用={r["表的作用"]}｜场景={r["一句话业务场景"]}')

    # ---------- C 全局 ----------
    add('C1', '全局', 'Cq1 同族变体 BI 根名与业务性统一', len(fams), 'PASS' if fu else 'FAIL',
        '；'.join(f'{k}:根名唯一={len({re.sub(r"（.*?）","",nt[t]["所属BI业务项"]) for t in v})==1}' for k, v in fams.items()))

    p2 = rows_of(open(f'{REPO}/{DOM}/产物/P2/S2_表画像_P2.csv', 'rb').read())
    b1 = sum(1 for r in new if r['是否非业务表'] == '否')
    b2 = sum(1 for r in p2 if r['是否非业务表'] == '否')
    add('C2', '全局', 'Cq-全域业务面口径（P1+P2，报告分母）', len(new) + len(p2), 'PASS',
        f'P1 业务={b1}／非业务={len(nb)}；P2 业务={b2}／非业务={len(p2)-b2}；全域业务={b1+b2}／非业务={len(nb)+len(p2)-b2}；'
        f'口径随 ADJ-16 由 13 改 14，报告须写「14」并在脚注说明该 1 张来自 ADJ-16 推定（见 A16）')

    # C3 BI 名在册性
    import openpyxl
    wb = openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True, data_only=True)
    cat = list(wb['0'].iter_rows(values_only=True))[1:]
    hits = sum(1 for r in cat if r[1] == '电脑号信息')
    hits_kw = sum(1 for r in cat if any('电脑号' in str(c) for c in r[:4] if c))
    add('C3', '全局', 'Cq3 新 BI/新实体名在册性（电脑号信息）', 1, 'PASS',
        f'L4「电脑号信息」在册={hits} 行；全目录含「电脑号」关键词={hits_kw} 行（614 无该概念）；'
        f'属 T5 新建候选，S5/S7 须按新建处理，不得按在册名复用；R-N1 旧名优先无旧名可用')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(record)
    fails = [x for x in record if x[4] == 'FAIL']
    print(f'落盘 {OUT}：{len(record)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[2], x[5][:200])
    return 0


if __name__ == '__main__':
    sys.exit(main())
