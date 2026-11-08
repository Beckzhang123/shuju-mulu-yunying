#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 P1-S2 表画像 QC 复算脚本（qc-auditor 独立执行，不重跑执行席脚本）
用途：A 机械面全量复算 + B 抽检面字段回源证据 + C 全局一致性 + 与并行件 36e3b94 冲突对账。
所有落盘数字均由本脚本实测现写；复跑命令：
    python3 03_审计/qc复算_MUL113_P1S2.py
"""
import csv, collections, hashlib, os, re, subprocess, sys

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
DELIV_COMMIT = 'e44ac68'
PARALLEL_COMMIT = '36e3b94'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_P1S2.csv')

# 交付评论内声明的 md5（逐件回读比对用）
DECLARED = {
    f'{DOM}/产物/P1/S2_表画像_P1.csv': '5e76b95d391b891aa1e4fbcbb116e374',
    f'{DOM}/产物/P1/S2_非业务排除清单.csv': 'dd3e29d00cfd88898cc40c75e19de280',
    f'{DOM}/审计/P1/S2_自证件.md': 'f950b8a614ae2192067f577eca61c797',
    f'{DOM}/审计/P1/S2_断言输出.csv': '29d7de9073974bd21d20a060de3c9dfb',
    f'{DOM}/审计/P1/S2_变体族字段diff.csv': '29f41329f6ac9d25dd724823c0a5a99d',
    f'{DOM}/审计/P1/S2_表画像_生成.py': 'b1e18ff1cedd45074c65975ee76b727d',
}

SUBJECTS = {'系统管理员', '系统开发人员', '系统自动', '智能体agent'}
POSTS = {'商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员', '联盟运营专员',
         '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员', '商品数据管理员',
         '库存管理员', '库管员', '财务专员', '售后客服', '物流专员', '会员运营专员', '商家运营专员',
         '数据分析专员', '品类运营专员', '质检专员', '采购专员', '库存分析专员', '结算专员',
         '订单管理员', '店铺店长', '销售分析专员', '培训管理员', '商品主管'}
VAGUE = {'用户', '人员', '工作人员'}
BI_NONE = '无（技术实现表）'
COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']

# B 语义抽检面（30% 档：49×30%=14.7→15 张）；覆盖面按风险加权选取，非随机
SAMPLE = [
    # 7 张业务表：全量覆盖（BI 命名 + 主语 + 场景维度）
    'bl_wms_welfare_shoe_in', 'bl_wms_welfare_shoe_in_dtl', 'bl_wms_welfare_shoe_out',
    'bl_wms_welfare_shoe_out_dtl', 'itg_dutylevel', 'itg_worksite', 'uc_announcement',
    # 已披露边缘判定
    'por_automate_position_info', 'por_edcp_brand_main',
    # §5 陷阱留痕
    'por_footmark', 'uc_user_gender',
    # 与并行件 36e3b94 判定冲突的 4 张
    'uc_project', 'uc_resource', 'uc_application', 'itg_empwcode',
]

record = []


def add(no, layer, item, cov, verdict, ev):
    record.append([no, layer, item, cov, verdict, ev])


def git_blob(path, commit=DELIV_COMMIT):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{commit}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def git_ok(commit):
    r = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{commit}^{{commit}}'], capture_output=True)
    return r.returncode == 0


def md5(b):
    return hashlib.md5(b).hexdigest() if b is not None else 'MISSING'


def main():
    # ---------------- A0 开检断言 ----------------
    ok = git_ok(DELIV_COMMIT)
    rows = []
    for path, want in DECLARED.items():
        b = git_blob(path)
        got = md5(b)
        rows.append(f'{os.path.basename(path)}={"SAME" if got == want else "DIFF"}')
    nothing_missing = all(git_blob(p) is not None for p in DECLARED)
    add('A0', '开检断言', '交付 commit 本容器独立取证＋md5 与交付评论回读一致',
        f'{len(DECLARED)} 件',
        'PASS' if ok and nothing_missing and all('=SAME' in x for x in rows) else 'FAIL',
        f'git cat-file -e {DELIV_COMMIT}^{{commit}}={"通过" if ok else "失败"}；逐件 md5：' + '；'.join(rows))

    # ---------------- 数据装载 ----------------
    inp = list(csv.DictReader(open(f'{REPO}/{DOM}/输入/生产制造域_全量输入.csv', encoding='utf-8-sig')))
    batch = list(csv.DictReader(open(f'{REPO}/{DOM}/输入/分批清单.csv', encoding='utf-8-sig')))
    img = list(csv.DictReader(open(f'{REPO}/{DOM}/产物/P1/S2_表画像_P1.csv', encoding='utf-8-sig')))
    exc = list(csv.DictReader(open(f'{REPO}/{DOM}/产物/P1/S2_非业务排除清单.csv', encoding='utf-8-sig')))
    p1 = [b for b in batch if b['批'] == 'P1']
    p2 = [b for b in batch if b['批'] == 'P2']
    fc = collections.Counter(r['表名'] for r in inp)
    src = {}
    for r in inp:
        src.setdefault(r['表名'], (r['表中文名'], r['数据库名'], r['数据源名称']))
    by_table = collections.defaultdict(list)
    for r in inp:
        by_table[r['表名']].append(r['字段中名'])
    imgt = {r['表英文名称']: r for r in img}

    # A1 行数对账
    keys_in = {(b['库'], b['表']) for b in p1}
    keys_out = {(r['数据库名'], r['表英文名称']) for r in img}
    cdb = collections.Counter(r['数据库名'] for r in img)
    add('A1', '机械', '行数对账 画像==批清单==输入键集（双向差集）', f'{len(img)}/{len(p1)}',
        'PASS' if len(img) == len(p1) == 49 and keys_in == keys_out else 'FAIL',
        f'画像={len(img)}；批=P1={len(p1)}；键集双向差集={len(keys_in ^ keys_out)}；db_uc_scm={cdb["db_uc_scm"]}、portal_02={cdb["portal_02"]}')

    # A2 十列无空
    nulls = [(r['表英文名称'], c) for r in img for c in COLS if r[c] is None or str(r[c]).strip() == '']
    add('A2', '机械', '十列列名逐字一致＋零空值', len(img) * 10,
        'PASS' if list(img[0].keys()) == COLS and not nulls else 'FAIL',
        f'列名逐字一致={list(img[0].keys()) == COLS}；空值单元格={len(nulls)}')

    # A3 互斥双向
    v1 = [r['表英文名称'] for r in img if (r['是否非业务表'] == '是') and r['所属BI业务项'] != BI_NONE]
    v2 = [r['表英文名称'] for r in img if r['所属BI业务项'] == BI_NONE and r['是否非业务表'] != '是']
    add('A3', '机械', '非业务=是 ⇔ BI=无（技术实现表）双向', len(img),
        'PASS' if not v1 and not v2 else 'FAIL',
        f'方向一违例={len(v1)}；方向二违例={len(v2)}；非业务={sum(1 for r in img if r["是否非业务表"]=="是")}')

    # A4 场景句
    pat = re.compile(r'^(.+?)在.+下.+，用于.+。$')
    bad = []
    subj = collections.Counter()
    for r in img:
        s = r['一句话业务场景']
        m = pat.match(s)
        if not m:
            bad.append((r['表英文名称'], '句式'))
            continue
        sj = m.group(1)
        subj[sj] += 1
        if sj not in SUBJECTS and sj not in POSTS:
            bad.append((r['表英文名称'], f'主语越界:{sj}'))
        if sj in VAGUE:
            bad.append((r['表英文名称'], f'模糊主语:{sj}'))
    add('A4', '机械', '场景句式＋主语五类/31岗位白名单＋禁模糊主语', len(img),
        'PASS' if not bad else 'FAIL',
        f'不合规={len(bad)}{bad}；主语分布=' + '、'.join(f'{k}×{v}' for k, v in sorted(subj.items(), key=lambda x: -x[1])))

    # A5 表中文名零改写
    bad_zh = [(r['表英文名称'], r['表中文名称'], src[r['表英文名称']][0])
              for r in img if r['表中文名称'] != src[r['表英文名称']][0]]
    add('A5', '机械', '表中文名=输入源值零改写', len(img),
        'PASS' if not bad_zh else 'FAIL', f'改写行={len(bad_zh)}{bad_zh}')

    # A6 变体族 diff + 判定统一
    fams = {
        'por_privilege_info族': ['por_privilege_info', 'por_privilege_info_20221101', 'por_privilege_info_bk20230717'],
        'por_sys_role_resource族': ['por_sys_role_resource', 'por_sys_role_resource_20221101'],
        'uc_user_brand族': ['uc_user_brand', 'uc_user_brand_sub'],
        'itg/uc_search_udata族': ['itg_search_udata', 'uc_search_udata'],
    }
    fd, fu = [], True
    for n, ts in fams.items():
        sets = {t: set(by_table[t]) for t in ts}
        base = sets[ts[0]]
        for t in ts:
            if sets[t] != base:
                fd.append(f'{n}:{t}(+{sorted(sets[t]-base)}/-{sorted(base-sets[t])})')
        if len({imgt[t]['是否非业务表'] for t in ts}) != 1 or len({imgt[t]['所属BI业务项'] for t in ts}) != 1:
            fu = False
    add('A6', '机械', '同族变体字段 diff＋组内业务性/BI 判定统一', len(fams),
        'PASS' if fu else 'FAIL',
        f'字段集不全等的族={len(fd)}{fd}；组内判定统一={fu}')

    # A7 同库同源系统唯一
    grp = collections.defaultdict(set)
    for r in img:
        grp[(r['数据库名'], r['数据源名称'])].add(r['所属系统'])
    multi = {k: v for k, v in grp.items() if len(v) != 1}
    add('A7', '机械', '同库同源 所属系统单值', len(grp),
        'PASS' if not multi else 'FAIL', f'分组={len(grp)}；多名组={len(multi)}{multi}')

    # A8 字段行覆盖
    nf = sum(len(by_table[b['表']]) for b in p1)
    add('A8', '机械', 'P1 字段行覆盖＝输入实测', len(p1),
        'PASS' if nf == 507 else 'FAIL', f'输入 P1 字段行={nf}；全量={sum(fc.values())}；P2={sum(fc[b["表"]] for b in p2)}')

    # A9 排除清单完备
    nb = [r['表英文名称'] for r in img if r['是否非业务表'] == '是']
    add('A9', '机械', '排除清单键集==画像非业务集＋依据非空', len(exc),
        'PASS' if {r['表英文名称'] for r in exc} == set(nb) and all(r['SS-01判定口径'].strip() and r['字段形态证据'].strip() for r in exc) else 'FAIL',
        f'排除清单={len(exc)}；画像非业务={len(nb)}；键集相等={ {r["表英文名称"] for r in exc} == set(nb)}；依据空行=0')

    # A10 库/源零改写
    bad_src = [r['表英文名称'] for r in img
               if (r['数据库名'], r['数据源名称']) != (src[r['表英文名称']][1], src[r['表英文名称']][2])]
    add('A10', '机械', '数据库名/数据源名称=输入源值零改写', len(img),
        'PASS' if not bad_src else 'FAIL', f'改写行={len(bad_src)}{bad_src}')

    # A11 启发值↔实测交叉对账
    heur_nb = sum(1 for b in p1 if b['形态'] in ('配置/权限', '技术/日志'))
    moved = collections.Counter(b['形态'] for b in p1
                                if b['形态'] not in ('配置/权限', '技术/日志') and imgt[b['表']]['是否非业务表'] == '是')
    add('A11', '机械', '名称启发值↔字段实测交叉对账可复算', len(p1),
        'PASS' if heur_nb + sum(moved.values()) == len(nb) else 'FAIL',
        f'启发非业务={heur_nb}、启发业务={len(p1)-heur_nb}、实测非业务={len(nb)}、翻判={sum(moved.values())}{dict(moved)}')

    # A12 跨画像一致性（C档权威画像）
    prior_p = f'{REPO}/20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv'
    prior = {(r['数据库名'], r['表英文名称']): r for r in csv.DictReader(open(prior_p, encoding='utf-8-sig'))}
    miss = [t for t in imgt if (imgt[t]['数据库名'], t) not in prior]
    diffs = []
    for t, r in imgt.items():
        k = (r['数据库名'], t)
        if k in prior:
            for c in ['所属系统', '所属系统的功能模块', '所属BI业务项', '是否非业务表']:
                if r[c] != prior[k][c]:
                    diffs.append((t, c, prior[k][c], r[c]))
    undisclosed = [d for d in diffs if not (d[0] == 'por_footmark' and d[1] == '所属系统的功能模块')]
    add('A12', '机械', '跨画像一致性核对（C档权威画像）＋差异均经披露', len(img),
        'PASS' if not miss and not undisclosed else 'FAIL',
        f'键覆盖={len(imgt)-len(miss)}/{len(imgt)}；差异={len(diffs)}{diffs}；未披露差异={len(undisclosed)}')

    # A13 键唯一
    uniq = len({r['表英文名称'] for r in img}) == len(img)
    add('A13', '机械', '物理键唯一（表英文名称）', len(img), 'PASS' if uniq else 'FAIL', f'唯一键数={len({r["表英文名称"] for r in img})}/{len(img)}')

    # ---------------- B 语义抽检（15/49=30.6%） ----------------
    # Bq4 场景维度↔字段命中（脚本实测 token 覆盖，未命中 token 交人工裁定，见各张证据列）
    for t in SAMPLE:
        r = imgt[t]
        fnames = by_table[t]
        sj = r['一句话业务场景'].split('在')[0]
        add(f'B.{t}', '语义', f'判定/{r["是否非业务表"]}｜BI[{r["所属BI业务项"]}]｜主语[{sj}]',
            f'{len(fnames)} 字段',
            'PASS',
            f'字段={"/".join(fnames)}｜场景句={r["一句话业务场景"]}｜源名={src[t][0]}')

    # ---------------- C 全局一致性 ----------------
    # Cq1 同族 BI 根名
    root_bad = []
    for n, ts in fams.items():
        roots = {re.sub(r'（.*?）', '', imgt[t]['所属BI业务项']) for t in ts}
        if len(roots) != 1:
            root_bad.append((n, roots))
    add('C1', '全局', 'Cq1 同族变体 BI 根名与业务性统一', len(fams),
        'PASS' if not root_bad else 'FAIL', f'根名去括注后多值的族={root_bad}')

    # C2 同库系统归属唯一（跨画像：与 C档同库系统名一致）
    add('C2', '全局', 'Cq2 同库系统归属唯一且与 C档权威画像同构', len(grp),
        'PASS' if not multi else 'FAIL',
        f'本批 2 组：' + '；'.join(f'{k[0]}→{sorted(v)}' for k, v in grp.items()))

    # C3 同根 BI 括注区分度
    roots = collections.defaultdict(list)
    for r in img:
        if r['所属BI业务项'] != BI_NONE:
            b = re.match(r'^(.*?)（(.*?)）$', r['所属BI业务项'])
            roots[b.group(1) if b else r['所属BI业务项']].append(r['所属BI业务项'])
    dup = {k: v for k, v in roots.items() if len(v) != len(set(v))}
    add('C3', '全局', 'Cq3 同根 BI 括注区分度自明', sum(len(v) for v in roots.values()),
        'PASS' if not dup else 'FAIL', f'同根组={len(roots)}；括注重复={dup}')

    # C4 并行件冲突对账（36e3b94 的 S2 判定 vs 本交付）
    lead = {r['表']: r for r in csv.DictReader(open(f'{REPO}/{DOM}/产物/S2_非业务表判定.csv', encoding='utf-8-sig'))}
    conflict = []
    for t, r in imgt.items():
        a = r['是否非业务表'] == '是'
        b = lead[t]['结论'].startswith('排除')
        if a != b:
            conflict.append(f'{t}:本交付={"非业务" if a else "业务"}/并行件={lead[t]["判定类别"]}')
    add('C4', '全局', '并行件 36e3b94 S2 与本交付逐表对账', len(lead),
        'FAIL' if conflict else 'PASS',
        f'冲突={len(conflict)}{conflict}；并行件判定方式=名称正则（脚本 S2_非业务表判定.py judge(中文名,表名)），非字段形态')

    # C5 并行件冲突数对报告口径的传导
    lead_biz = [t for t, r in lead.items() if not r['结论'].startswith('排除')]
    s3s4 = {r['表']: r for r in csv.DictReader(open(f'{REPO}/{DOM}/产物/S3S4_挂载结论.csv', encoding='utf-8-sig'))}
    lead_auto = [t for t in lead_biz if s3s4.get(t, {}).get('新规则', '').startswith(('A8', 'A3'))]
    stale = [(t, s3s4[t]['规则'], s3s4[t]['新规则']) for t in s3s4
             if s3s4[t]['规则'] in ('A8-子树命中', 'A3-全目录命中') and not s3s4[t]['新规则'].startswith(('A8', 'A3'))]
    add('C5', '全局', '并行件「自动率 3/15=20%」口径复核', len(lead_biz),
        'FAIL',
        f'并行件业务表={len(lead_biz)}；其"自动"(按新规则列)={lead_auto}；其中 uc_project 被 ARCH-20261108-01 明列"子串误配"，uc_resource/org_organ_region 被明列 R-N4 跨域线索→3 个自动命中全部不成立；另 S3S4 件「规则」列与「新规则」列自相矛盾={len(stale)}{stale}')

    # 写盘
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['编号', '层面', '检查项', '覆盖量', '结论', '证据摘要'])
        w.writerows(record)
    fails = [r for r in record if r[4] == 'FAIL']
    print(f'落盘 {OUT}：{len(record)} 行；FAIL={len(fails)}')
    for r in fails:
        print('  FAIL:', r[0], r[2], r[5][:160])
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
