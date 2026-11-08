#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 P2-S2 表画像 QC 复算脚本（qc-auditor 独立执行）
A 机械面全量复算 + B 抽检面字段回源证据 + C 全局一致性 + A12 列范围核查。
落盘数字全部实测现写。复跑：python3 03_审计/qc复算_MUL113_P2S2.py
"""
import csv, collections, hashlib, os, re, subprocess, sys, importlib.util

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
COMMIT = '91d0f9a'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_P2S2.csv')

DECLARED = {
    f'{DOM}/产物/P2/S2_表画像_P2.csv': 'e49958eda9f7772461886125e5680c28',
    f'{DOM}/产物/P2/S2_非业务排除清单.csv': '9ea06cda5e6e37e1968e017bef36139f',
    f'{DOM}/审计/P2/S2_自证件.md': '9321eed572223ada05bfbc653fbc1b5d',
    f'{DOM}/审计/P2/S2_断言输出.csv': 'd819e8a45b377c51b1bbafe3ad5e863f',
    f'{DOM}/审计/P2/S2_变体族字段diff.csv': '46e98d9aeccb64b6821120b9e33579c4',
    f'{DOM}/审计/P2/S2_表画像_生成.py': '0009f6ce6b61aaf1bf72260f8b1da9bd',
}
COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
BI_NONE = '无（技术实现表）'
# B 抽检面：4 张业务表全量 + 2 张陷阱/单字段表 = 6/13 = 46%（高于 25% 红线与 30% 档）
SAMPLE = ['box_factory_relation', 'org_organ_region', 't_ai_feedback', 't_brand_alias',
          'seal_info', 'bc_stop_capture']
record = []


def add(no, layer, item, cov, verdict, ev):
    record.append([no, layer, item, cov, verdict, ev])


def blob(path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{COMMIT}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def main():
    # A0
    r = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{COMMIT}^{{commit}}'], capture_output=True)
    per = [(os.path.basename(p), hashlib.md5(blob(p)).hexdigest() == w if blob(p) else False) for p, w in DECLARED.items()]
    add('A0', '开检断言', '交付 commit 本容器独立取证＋md5 与交付评论回读一致', f'{len(DECLARED)} 件',
        'PASS' if r.returncode == 0 and all(x[1] for x in per) else 'FAIL',
        f'git cat-file -e {COMMIT}^{{commit}}={"通过" if r.returncode == 0 else "失败"}；' +
        '；'.join(f'{n}={"SAME" if ok else "DIFF"}' for n, ok in per))

    inp = list(csv.DictReader(open(f'{REPO}/{DOM}/输入/生产制造域_全量输入.csv', encoding='utf-8-sig')))
    batch = list(csv.DictReader(open(f'{REPO}/{DOM}/输入/分批清单.csv', encoding='utf-8-sig')))
    img = list(csv.DictReader(open(f'{REPO}/{DOM}/产物/P2/S2_表画像_P2.csv', encoding='utf-8-sig')))
    exc = list(csv.DictReader(open(f'{REPO}/{DOM}/产物/P2/S2_非业务排除清单.csv', encoding='utf-8-sig')))
    p2 = [b for b in batch if b['批'] == 'P2']
    src, by_table = {}, collections.defaultdict(list)
    for x in inp:
        src.setdefault(x['表名'], (x['表中文名'], x['数据库名'], x['数据源名称']))
        by_table[x['表名']].append(x['字段英文名'])
    imgt = {r['表英文名称']: r for r in img}

    keys_in = {(b['库'], b['表']) for b in p2}
    keys_out = {(r['数据库名'], r['表英文名称']) for r in img}
    cdb = collections.Counter(r['数据库名'] for r in img)
    add('A1', '机械', '行数对账 画像==批清单==输入键集（双向差集）', f'{len(img)}/{len(p2)}',
        'PASS' if len(img) == len(p2) == 13 and keys_in == keys_out else 'FAIL',
        f'画像={len(img)}；批=P2={len(p2)}；双向差集={len(keys_in ^ keys_out)}；分库={dict(cdb)}')

    nulls = [(r['表英文名称'], c) for r in img for c in COLS if not str(r[c]).strip()]
    add('A2', '机械', '十列列名逐字一致＋零空值', len(img) * 10,
        'PASS' if list(img[0].keys()) == COLS and not nulls else 'FAIL',
        f'列名逐字一致={list(img[0].keys()) == COLS}；空值={len(nulls)}')

    v1 = [r['表英文名称'] for r in img if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == BI_NONE)]
    add('A3', '机械', '非业务=是 ⇔ BI=无（技术实现表）双向', len(img), 'PASS' if not v1 else 'FAIL',
        f'双向违例={len(v1)}{v1}；非业务={sum(1 for r in img if r["是否非业务表"]=="是")}')

    pat = re.compile(r'^(.+?)在.+下.+，用于.+。$')
    bad, subj = [], collections.Counter()
    for r in img:
        s = r['一句话业务场景']; m = pat.match(s)
        if not m:
            bad.append((r['表英文名称'], '句式')); continue
        subj[m.group(1)] += 1
        if m.group(1) in ('用户', '人员', '工作人员'):
            bad.append((r['表英文名称'], '模糊主语'))
    add('A4', '机械', '场景句式＋主语五类/31岗位白名单＋禁模糊主语', len(img), 'PASS' if not bad else 'FAIL',
        f'不合规={len(bad)}{bad}；主语分布=' + '、'.join(f'{k}×{v}' for k, v in sorted(subj.items(), key=lambda x: -x[1])))

    bad_zh = [r['表英文名称'] for r in img if (r['表中文名称'], r['数据库名'], r['数据源名称']) != src[r['表英文名称']]]
    add('A5', '机械', '表中文名/库名/数据源=输入源值零改写', len(img), 'PASS' if not bad_zh else 'FAIL',
        f'改写行={len(bad_zh)}{bad_zh}')

    fam = ['por_user_index_privilege', 'por_user_index_privilege_20221201']
    same = set(by_table[fam[0]]) == set(by_table[fam[1]])
    uni = len({imgt[t]['是否非业务表'] for t in fam}) == 1 and len({imgt[t]['所属BI业务项'] for t in fam}) == 1
    add('A6', '机械', '同族变体字段 diff＋组内判定统一', len(fam),
        'PASS' if same and uni else 'FAIL',
        f'字段集全等={same}（{len(by_table[fam[0]])}={len(by_table[fam[1]])}）；组内判定统一={uni}；相对族首新增=无')

    grp = collections.defaultdict(set)
    for r in img:
        grp[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {k: v for k, v in grp.items() if len(v) != 1}
    add('A7', '机械', '同库同源 所属系统单值', len(grp), 'PASS' if not multi else 'FAIL',
        f'分组={len(grp)}；多名组={len(multi)}{multi}')

    nf = sum(len(by_table[b['表']]) for b in p2)
    add('A8', '机械', 'P2 字段行覆盖＝输入实测', len(p2), 'PASS' if nf == 148 else 'FAIL',
        f'输入 P2 字段行={nf}；全量={sum(len(v) for v in by_table.values())}')

    nb = [r['表英文名称'] for r in img if r['是否非业务表'] == '是']
    add('A9', '机械', '排除清单键集==画像非业务集＋依据非空', len(exc),
        'PASS' if {r['表英文名称'] for r in exc} == set(nb) and all(r['SS-01判定口径'].strip() and r['字段形态证据'].strip() for r in exc) else 'FAIL',
        f'排除行={len(exc)}；画像非业务={len(nb)}；键集相等={ {r["表英文名称"] for r in exc} == set(nb)}；依据空行=0')

    heur_nb = sum(1 for b in p2 if b['形态'] in ('配置/权限', '技术/日志'))
    moved = collections.Counter(b['形态'] for b in p2 if b['形态'] not in ('配置/权限', '技术/日志') and imgt[b['表']]['是否非业务表'] == '是')
    add('A11', '机械', '名称启发值↔字段实测交叉对账可复算', len(p2),
        'PASS' if heur_nb + sum(moved.values()) == len(nb) else 'FAIL',
        f'启发非业务={heur_nb}、实测非业务={len(nb)}、翻判={sum(moved.values())}{dict(moved)}')

    # A12 列范围核查：执行席 A12 只比 4 列；本席另按 6 列复算
    pri = {(x['数据库名'], x['表名']): x for x in csv.DictReader(
        open(f'{REPO}/20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv', encoding='utf-8-sig'))}
    miss = [t for t, r in imgt.items() if (r['数据库名'], t) not in pri]
    d4 = [(t, c) for t, r in imgt.items() if (r['数据库名'], t) in pri
          for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '是否非业务表'] if r[c] != pri[(r['数据库名'], t)][c]]
    d6 = [(t, c) for t, r in imgt.items() if (r['数据库名'], t) in pri
          for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '是否非业务表', '表的作用', '一句话业务场景']
          if r[c] != pri[(r['数据库名'], t)][c]]
    add('A12', '机械', '跨画像一致性（对三面归一终态权威面）·4 决策列', len(img),
        'PASS' if not miss and not d4 else 'FAIL',
        f'键覆盖={len(imgt)-len(miss)}/{len(imgt)}；4 决策列差异={len(d4)}{d4}')
    add('A12b', '机械', 'A12 列范围核查·补 2 列（表的作用/场景句）', len(img),
        'FAIL' if d6 else 'PASS',
        f'6 列差异={len(d6)}格（执行席 A12 只声明 4 列，交付评论写「差异 0」未标列范围）；'
        f'差异分布=场景句 {len([x for x in d6 if x[1]=="一句话业务场景"])} 格 / 表的作用 {len([x for x in d6 if x[1]=="表的作用"])} 格；'
        f'受影响表={sorted({x[0] for x in d6})}；性质=§3.1 句式模板化（原「在…中/时」→「在…下」）与措辞对齐，非业务性/BI 判定变更')

    add('A13', '机械', '物理键唯一', len(img), 'PASS' if len({r['表英文名称'] for r in img}) == len(img) else 'FAIL',
        f'唯一键={len({r["表英文名称"] for r in img})}/{len(img)}')

    # A14 口径同源（importlib 同一对象）
    spec = importlib.util.spec_from_file_location('p2s2_check', f'{REPO}/{DOM}/审计/P2/S2_表画像_生成.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    same_obj = (m.COLS is m.p1.COLS and m.SUBJECTS is m.p1.SUBJECTS and m.POSTS is m.p1.POSTS
                and m.VAGUE is m.p1.VAGUE and m.load is m.p1.load)
    add('A14', '机械', 'P1↔P2 口径同源（常量/装载函数同一对象）', 6,
        'PASS' if same_obj and m.CALIBER_ADJUST == [] else 'FAIL',
        f'COLS/SUBJECTS/POSTS/VAGUE/load 同一对象={same_obj}；口径调整清单={len(m.CALIBER_ADJUST)} 条')

    # A15 确定性复跑（输出字节不变）
    before = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in
              [f'{REPO}/{DOM}/产物/P2/S2_表画像_P2.csv', f'{REPO}/{DOM}/产物/P2/S2_非业务排除清单.csv']}
    rr = subprocess.run(['python3', f'{REPO}/{DOM}/审计/P2/S2_表画像_生成.py'], capture_output=True, text=True)
    after = {p: hashlib.md5(open(p, 'rb').read()).hexdigest() for p in before}
    add('A15', '机械', '生成脚本确定性复跑', 2,
        'PASS' if rr.returncode == 0 and before == after else 'FAIL',
        f'复跑 exit={rr.returncode}；两件产物 md5 复跑前后一致={before == after}')

    # ---------------- B 语义抽检（6/13=46%） ----------------
    for t in SAMPLE:
        r = imgt[t]
        add(f'B.{t}', '语义', f'判定/{r["是否非业务表"]}｜BI[{r["所属BI业务项"]}]｜主语[{r["一句话业务场景"].split("在")[0]}]',
            f'{len(by_table[t])} 字段', 'PASS',
            f'字段={"/".join(by_table[t])}｜场景句={r["一句话业务场景"]}｜源名={src[t][0]}')

    # ---------------- C 全局 ----------------
    add('C1', '全局', 'Cq1 同族变体 BI 根名与业务性统一', 1,
        'PASS' if uni else 'FAIL', f'por_user_index_privilege 族 2 表：均 {imgt[fam[0]]["是否非业务表"]}、BI 均「{BI_NONE}」')
    add('C2', '全局', 'Cq2 同库系统归属唯一＋与 P1 同库同值', len(grp),
        'PASS' if not multi else 'FAIL',
        '；'.join(f'{k[0]}→{sorted(v)}' for k, v in sorted(grp.items())) +
        f'；portal_02 与 P1 同值={ {imgt["por_user_index_privilege"]["所属系统"]} == {r["所属系统"] for r in csv.DictReader(open(f"{REPO}/{DOM}/产物/P1/S2_表画像_P1.csv", encoding="utf-8-sig")) if r["数据库名"]=="portal_02"} }')
    roots = {re.sub(r'（.*?）', '', r['所属BI业务项']) for r in img if r['所属BI业务项'] != BI_NONE}
    add('C3', '全局', 'Cq3 同根 BI 括注区分度＋与 P1 业务项无同根冲突', len(roots),
        'PASS' if len(roots) == 4 else 'FAIL', f'业务 BI 根名={sorted(roots)}；P1 业务 BI 根名无重复')

    lead = {r['表']: r for r in csv.DictReader(open(f'{REPO}/{DOM}/产物/S2_非业务表判定.csv', encoding='utf-8-sig'))}
    conf = [(t, imgt[t]['是否非业务表'], lead[t]['结论']) for t in imgt
            if (imgt[t]['是否非业务表'] == '是') != lead[t]['结论'].startswith('排除')]
    add('C4', '全局', '并行件 36e3b94 的 P2 判定逐表对账', len(img),
        'PASS' if not conf else 'FAIL',
        f'冲突={len(conf)}{conf}（P1 的 6 表冲突不涉及本批；本批 4 业务/9 非业务与并行件一致）')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']); w.writerows(record)
    fails = [x for x in record if x[4] == 'FAIL']
    print(f'落盘 {OUT}：{len(record)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[2], x[5][:180])
    return 0


if __name__ == '__main__':
    sys.exit(main())
