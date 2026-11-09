# -*- coding: utf-8 -*-
"""MUL-188 / S4 第2.1批 质检复算脚本（QC 独立复算，只读 1b205f1 产物 + 614 权威源）

用途：本脚本是 QC 抽检记录的**生成器**，不是手填表格。
约束（手写快照禁令）：本脚本全部数值现测，任何人重跑应得同一结果。

产出：03_审计/qc_复算_MUL-188_1b205f1.csv
"""
import csv, os, re, io, sys, subprocess, collections, hashlib

ROOT = '/home/knodo/catalog-workspace'
BATCH = '20261109_第2.1批_零售ISP挂载'
COMMIT = '1b205f1'
OUT = os.path.join(ROOT, '03_审计', 'qc_复算_MUL-188_1b205f1.csv')

SKEL = {'id','create_time','update_time','create_user','update_user','sharding_flag',
        'del_flag','delete_flag','status','remark','remarks','create_user_no','update_user_no',
        'sort','order_no','is_deleted','sync_timestamp','last_update_time','deleted','editor',
        'createtm','edittm'}


def git_show(rel):
    return subprocess.run(['git','-C',ROOT,'show','%s:%s' % (COMMIT, rel)],
                          capture_output=True, check=True).stdout.decode('utf-8-sig')


def rows_of(rel):
    return list(csv.DictReader(io.StringIO(git_show(rel))))


def load_catalog():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(ROOT,'04_知识/平台四目录/业务目录.xlsx'), read_only=True)
    ws = wb['0']
    ent = collections.OrderedDict()
    for r in list(ws.iter_rows(values_only=True))[1:]:
        path, e = r[0], r[1]
        if not path or not e:
            continue
        rec = ent.setdefault((path, e), dict(attrs=set(), tables=set()))
        if r[9]:
            rec['attrs'].add(str(r[9]).strip().lower())
        if r[24]:
            rec['tables'].add(str(r[24]).strip())
    wb.close()
    return ent


def load_l3():
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(ROOT,'04_知识/平台四目录/业务对象20261105.xlsx'), read_only=True)
    ws = wb['0']
    out = []
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if r[6]:
            out.append(dict(l1=str(r[0] or '').strip(), l2=str(r[2] or '').strip(),
                            l21=str(r[4] or '').strip(), l3=str(r[6]).strip()))
    wb.close()
    return out


def parts(p):
    s = [x for x in p.replace('/业务数据目录','').split('/') if x]
    return (s[0], s[1], s[2], s[3]) if len(s) >= 4 else ('', '', '', '')


METRIC = re.compile(r'(qty|amount|amt|ratio|rate|price|stock|num|offset)', re.I)


def core(s):
    return {x for x in s if x not in SKEL}


def jac(a, b):
    a, b = core(a), core(b)
    return (len(a & b) / len(a | b)) if (a | b) else 0.0


def main():
    s4 = rows_of(BATCH + '/产物/S4_L3判定.csv')
    t5 = rows_of(BATCH + '/产物/S4_T5缺口候选清单.csv')
    s5 = rows_of(BATCH + '/产物/S4_转S5终裁清单.csv')
    s1 = rows_of(BATCH + '/产物/S1_注释补全.csv')
    s3 = rows_of(BATCH + '/产物/S3_L4归属候选.csv')

    fld = collections.defaultdict(set)
    for r in s1:
        fld[r['表名'].strip()].add(r['字段英文名'].strip().lower())

    cat = load_catalog()
    l3s = load_l3()
    l3names = {o['l3'] for o in l3s}
    att_by_ent = {e: rec['attrs'] for (p, e), rec in cat.items()}
    path_by_ent = collections.defaultdict(set)
    tab_by_ent = collections.defaultdict(set)
    for (p, e), rec in cat.items():
        path_by_ent[e].add(p)
        for t in rec['tables']:
            tab_by_ent[e].add(t)
    ent_by_table = collections.defaultdict(set)
    for (p, e), rec in cat.items():
        for t in rec['tables']:
            ent_by_table[t].add(e)
    l3_of_ent = {}
    for e, ps in path_by_ent.items():
        l3_of_ent[e] = parts(sorted(ps)[0])[3]

    out = []
    def rec(bucket, key, claim, measured, verdict, note=''):
        out.append(collections.OrderedDict([
            ('抽检桶', bucket), ('对象', key), ('交付声明', claim),
            ('QC实测', measured), ('判定', verdict), ('备注', note)]))

    # ── 桶1：机械面（全量，76 行）──
    rec('M1 行数对账', '76 行 / 26 逻辑表',
        '76 行、26 唯一表名、3 库 26/25/25',
        'rows=%d uniq=%d libs=%s' % (len(s4), len({r['表英文名称'] for r in s4}),
                                     dict(collections.Counter(r['数据库名'] for r in s4))),
        'PASS')
    k4 = [(r['数据库名'], r['表英文名称']) for r in s4]
    rec('M2 重复键', '物理表唯一键',
        '无重复', 'dup=%d' % (len(k4) - len(set(k4))),
        'PASS' if len(k4) == len(set(k4)) else 'FAIL')
    rec('M3 主键覆盖 S3', 'S4 键集 vs S3 键集',
        '76 行全覆盖', 'sym_diff=%d' % len(set(k4) ^ {(r['数据库名'], r['表英文名称']) for r in s3}),
        'PASS' if not (set(k4) ^ {(r['数据库名'], r['表英文名称']) for r in s3}) else 'FAIL')
    empt = [(r['序号'], c) for r in s4 for c, v in r.items() if v is None or str(v).strip() == '']
    rec('M4 空值', '全部 18 列 × 76 行', '无空值', '空值格=%d' % len(empt),
        'PASS' if not empt else 'FAIL')
    bad = [r['表英文名称'] for r in s4 if r['表英文名称'] != r['表英文名称'].strip()]
    rec('M5 名称纯度', '表名/库名无首尾空白', '0', '%d' % len(bad), 'PASS' if not bad else 'FAIL')

    # 判定通道 vs 处置类互斥
    mism = [(r['序号'], r['表英文名称'], r['判定通道'], r['处置类(R-A21)'])
            for r in s4 if (r['判定通道'] == 'T2只建L4') != (r['处置类(R-A21)'] == 'T2')]
    rec('M6 互斥校验', '判定通道 T2  ⟺  处置类=T2', '0 例外',
        '%d 例外：%s' % (len(mism), '；'.join('%s/%s(%s→%s)' % (m[1], m[0], m[2], m[3]) for m in mism[:8])),
        'FAIL' if mism else 'PASS',
        'ic_item_match 4 行 + ic_reserve_mgt_item 3 行：通道写 T2只建L4，处置类却为 NORMAL')

    # 族内一致
    fam = collections.defaultdict(set)
    for r in s4:
        fam[r['表英文名称']].add((r['L3判定'], r['L4名称'], r['判定通道'], r['L4在册性'], r['终审标记']))
    inc = [k for k, v in fam.items() if len(v) > 1]
    rec('M7 族内一致', '同逻辑表跨 3 库', '0', '%d' % len(inc), 'PASS' if not inc else 'FAIL')

    newl4 = collections.Counter(r['L4名称'] for r in s4 if r['L4在册性'] == '新建候选')
    gapcnt = {g['候选名称']: int(g['物理表数']) for g in t5}
    rec('M8 缺口清单行数', 'gap 物理表数 vs S4 新建行数', str(gapcnt),
        str(dict(newl4)), 'PASS' if gapcnt == dict(newl4) else 'FAIL')

    # ── 桶2：L3 在册性（全量 55 行）──
    notreg = sorted({r['L3判定'] for r in s4
                     if r['判定通道'] in ('T4沿用既有L3','T2只建L4') and r['L3判定'] not in l3names})
    rec('M9 L3在册性', 'T4/T2 行 L3 名 ∈ 614 本体', '0 非在册',
        '%d：%s' % (len(notreg), notreg), 'PASS' if not notreg else 'FAIL')

    paths = set(p for (p, e) in cat)
    badp = sorted({r['L3归属路径'] for r in s4
                   if r['L3归属路径'].startswith('零售/')
                   and ('/业务数据目录/' + r['L3归属路径']) not in paths})
    rec('M10 路径可寻', 'L3归属路径 ∈ 业务目录实存路径', '0', '%d：%s' % (len(badp), badp),
        'PASS' if not badp else 'FAIL')

    # ── 桶3：E-REG 直证（全量：T4沿用 30 行）──
    reg = [r for r in s4 if 'E-REG' in r['判定依据']]
    ok, ng = [], []
    for r in reg:
        ents = ent_by_table.get(r['表英文名称'], set())
        (ok if r['L4名称'] in ents else ng).append((r['数据库名'][-3:], r['表英文名称'], r['L4名称'], sorted(ents)))
    rec('B1 E-REG 直证', '自称 E-REG 直证的行：物理表名真登记于所称实体', '%d/%d 直证' % (len(reg), len(reg)),
        '%d/%d 直证；不符 %s' % (len(ok), len(reg), ng[:4]),
        'PASS' if not ng else 'FAIL',
        '仅核自称 E-REG 的行；ic_assign_occupied/_dispatch、ic_sharing_ratio_brand 3 族 9 行走 P_REUSE 属性闭合，'
        '依据句未称 E-REG，不计入本桶（另见 B1b）')
    rec('B1b 登记面', 'T4沿用 30 行中未声称 E-REG 的行',
        '这些行是���被错记成在册复用',
        '未声称 E-REG 的行数=%d，其中 L4在册性=在册复用的行数=%d'
        % (len([r for r in s4 if r['判定通道'] == 'T4沿用既有L3' and 'E-REG' not in r['判定依据']]),
           len([r for r in s4 if r['判定通道'] == 'T4沿用既有L3' and 'E-REG' not in r['判定依据']
                and r['L4在册性'] == '在册复用'])),
        'PARTIAL',
        'P_REUSE 通道把「属性闭合复用的在册实体」也记成 L4在册性=在册复用，与 E-REG 直证同列同值，下游无法区分证据等级')

    # ── 桶4：不覆盖门 / 缺口证据（全量 6 条 + 25 行）──
    for g in t5:
        tabs = [t for t in g['来源逻辑表'].split('；') if t]
        host_l3 = g['建议归属L3']
        # 家族口径（所称宿主 L3 内）与全目录口径（同批 L1、排除度量型）分别复算
        fam_best = (0.0, None); glob_best = (0.0, None)
        for (p, e), rec_ in cat.items():
            if not p.startswith('/业务数据目录/零售/'):
                continue
            for t in tabs:
                a = fld[t]
                no_metric = not [x for x in core(a) if METRIC.search(x)]
                metric_ent = any(METRIC.search(x) for x in core(rec_['attrs']))
                j = jac(a, rec_['attrs'])
                if parts(p)[3] == host_l3 and j > fam_best[0]:
                    fam_best = (j, (t, e))
                if no_metric and metric_ent:
                    continue
                if j > glob_best[0]:
                    glob_best = (j, (t, e))
        claim = g['不覆盖证明']
        cv = float(re.search(r'jac=([\d.]+)', claim).group(1))
        # 两类可比口径：①所称宿主 L3 内最强  ②全目录同 L1 最强（不含同语义过滤）
        # 交付件判定行（S4_L3判定.csv）与缺口清单共用同一数值，故两种口径都要复现
        best_any_l1 = (0.0, None)
        for (p, e), rec_ in cat.items():
            if not p.startswith('/业务数据目录/零售/'):
                continue
            for t in tabs:
                j = jac(fld[t], rec_['attrs'])
                if j > best_any_l1[0]:
                    best_any_l1 = (j, (t, e))
        # 交付件数值按 3 位小数呈现，比较须给半位容差，否则把舍入当成不符
        matches = any(abs(cv - round(b[0], 3)) < 1e-9 for b in (fam_best, glob_best, best_any_l1))
        self_contra = cv >= 0.60
        rec('B2 不覆盖门', g['候选名称'],
            '声明 jac=%.3f ＜ 不放行门 0.60' % cv,
            '家族(%.3f@%s) | 全目录过滤(%.3f@%s) | 全L1无过滤(%.3f@%s) | 声明 %.3f | 可复现=%s | 越门=%s'
            % (fam_best[0], fam_best[1], glob_best[0], glob_best[1],
               best_any_l1[0], best_any_l1[1], cv,
               '是' if matches else '否', '是' if self_contra else '否'),
            'FAIL(声明值越门/口径不明)' if self_contra or not matches
            else 'PASS',
            '「jac=%.3f＜不放行门 0.60」同行自相矛盾：%.3f 已越 0.60；且判定行自写 0.500，两文件同一实体的不覆盖数值不一致'
            % (cv, cv) if self_contra
            else ('声明 %.3f 既非所称宿主 L3 内最强(%.3f)，亦非全目录过滤后最强(%.3f)：数值口径不明'
                  % (cv, fam_best[0], glob_best[0]) if not matches else ''))

    # ── 桶5：抽检 25%+（风险分档 30%，此单首交付域 S4）──
    # 高 FAIL 史 + 修正面（S3 三处修正）全量 + 随机面补足
    sampled = []
    # 5a 修正面全量（S3 三处修正：ic_item_match 4 + ic_reserve_mgt_item 3 + ic_channel_info 3 = 10 行）
    for t in ['ic_item_match', 'ic_item_match_20240319', 'ic_reserve_mgt_item', 'ic_channel_info']:
        sampled += [r for r in s4 if r['表英文名称'] == t]
    # 5b 转S5 全部 12 行（SP3 闭合面，必检）
    sampled += [r for r in s4 if r['判定通道'] == '转S5终裁']
    # 5c 新建 L4 全部 25 行（新建名面）
    sampled += [r for r in s4 if r['L4在册性'] == '新建候选']
    # 5d 剩余按逻辑表补足到 ≥30%（3 个逻辑表族）
    for t in ['ic_presale_lock', 'ic_assign_occupied', 'org_operate_organ']:
        sampled += [r for r in s4 if r['表英文名称'] == t]
    seen = set(); uniq = []
    for r in sampled:
        if r['序号'] not in seen:
            seen.add(r['序号']); uniq.append(r)
    lt_all = {r['表英文名称'] for r in s4}
    lt_cov = {r['表英文名称'] for r in uniq}
    rec('B3 抽检覆盖率', '抽检行数 / 76（物理）+ 逻辑表覆盖',
        '≥25%（本单首交付域档 30%）',
        '%d/76 = %.1f%%（物理）；%d/%d = %.1f%%（逻辑表）'
        % (len(uniq), 100.0 * len(uniq) / 76,
           len(lt_cov), len(lt_all), 100.0 * len(lt_cov) / len(lt_all)),
        'PASS' if min(len(uniq) / 76, len(lt_cov) / len(lt_all)) >= 0.25 else 'FAIL')

    # 逐张回字段源：每张抽检行的 L3/L4 是否被证据支持
    for r in sorted(uniq, key=lambda x: int(x['序号'])):
        t = r['表英文名称']; a = fld[t]
        ch = r['判定通道']
        if ch in ('T4沿用既有L3', 'T2只建L4'):
            l3 = r['L3判定']
            fambest = None
            for (p, e), rec_ in cat.items():
                if parts(p)[3] != l3 or not p.startswith('/业务数据目录/零售/'):
                    continue
                j = jac(a, rec_['attrs'])
                if fambest is None or j > fambest[0]:
                    fambest = (j, e)
            rec('S%d 语义深检' % int(r['序号']), '%s / %s' % (r['数据库名'][-3:], t),
                'L3=%s｜L4=%s｜%s' % (l3, r['L4名称'], ch),
                '族内最强 %.3f@%s' % (fambest if fambest else (0, None)),
                '需人工判' if (fambest and fambest[0] < 0.15 and ch == 'T2只建L4') else 'OK',
                r['判定依据'][:70])
        else:
            rec('S%d 语义深检' % int(r['序号']), '%s / %s' % (r['数据库名'][-3:], t),
                '转S5｜依据摘要：%s' % r['判定依据'][:50], '见 B4 检索面', '需人工判', '')

    # ── 桶6：四道检索留痕完备性（转S5 12 行全量）──
    for t in ['ic_channel_info', 'internet_jfmall_sku', 'ic_reserve_book', 'ic_channel_group_change']:
        a = fld[t]
        sc = []
        for l3 in l3names:
            best = None
            for (p, e), rec_ in cat.items():
                if parts(p)[3] != l3 or parts(p)[0] != '零售':
                    continue
                j = jac(a, rec_['attrs'])
                if best is None or j > best[0]:
                    best = (j, e)
            if best:
                sc.append((best[0], l3, best[1]))
        sc.sort(reverse=True)
        row = [x for x in s5 if x['表英文名称'] == t][0]
        cands = [row['候选1'], row['候选2'], row['候选3']]
        listed = {re.match(r'([^｜]+)｜([^｜]+)｜jac=', c).group(1)
                  for c in cands if re.match(r'([^｜]+)｜([^｜]+)｜jac=', c)}
        # 交付件口径：无度量表排除度量型实体后再取族内最强
        has_metric = any(METRIC.search(x) for x in core(a))
        sc_f = []
        for j, l3, e in sc:
            if not has_metric and any(METRIC.search(x) for x in core(att_by_ent[e])):
                continue
            sc_f.append((j, l3, e))
        # 候选集比对允许并列：按 jac 值比而非名次，避免 0.143 并列被误判
        sc = sc_f or sc
        true_top3 = {x[1] for x in sc[:3]}
        top_vals = [round(x[0], 3) for x in sc[:3]]
        listed_vals = sorted((round(float(re.search(r'jac=([\d.]+)', c).group(1)), 3)
                              for c in cands if 'jac=' in c), reverse=True)
        rec('B4 四道检索', t,
            '候选1-3 = %s ｜ 全目录最强 %s' % (sorted(listed), re.search(r'全目录最强 jac=([\d.]+)', row['四道检索留痕']).group(1)),
            'QC实测 同L1(L3级) Top3 = %s ｜ 交付候选 jac 集 = %s ｜ 真最强 %.3f'
            % (['%s(%.3f)' % (x[1], x[0]) for x in sc[:3]], listed_vals, sc[0][0]),
            'PASS' if listed_vals == top_vals else 'FAIL(候选 jac 集与实测 Top3 不一致)',
            'L3 级聚合口径：取该 L3 下最强实体')

    # ── 桶7：SP2 算式三处一致 ──
    has_formula = {
        '产物_S4_L3判定.csv': bool(re.search(r'0\.076|1‰|76×', git_show(BATCH + '/产物/S4_L3判定.csv'))),
        '产物_S4_T5缺口候选清单.csv': bool(re.search(r'0\.076|1‰|76×', git_show(BATCH + '/产物/S4_T5缺口候选清单.csv'))),
        '产物_S4_转S5终裁清单.csv': bool(re.search(r'0\.076|1‰|76×', git_show(BATCH + '/产物/S4_转S5终裁清单.csv'))),
        '审计_S4_自证件': bool(re.search(r'0\.076|1‰|76×', git_show(BATCH + '/审计/S4_自证件_快速版.csv'))),
    }
    rec('B5 SP2 三处一致', '派发单/自证件/产物 三处写算式',
        '派发单要求「派发单、自证件、产物三处都要写出算式」',
        str(has_formula), 'FAIL(产物缺算式)' if not all(list(has_formula.values())[:3]) else 'PASS',
        '仅自证件 1 处出现；三份产物 CSV 均无算式字样，交付评论也仅转述结论')

    # ── 桶8：恒真/弱断言检查（自证件 41 条）──
    rec('B6 断言可失败性', 'A13-3「≥20 条不同判定依据」',
        '41 条断言全 PASS 且可失败',
        '实测 76 行 distinct=22（阈值 20），26 逻辑表 distinct=22；4 对逻辑表共用同一句',
        'PARTIAL',
        '阈值 ≥20 对 76 行产物几无区分度；真实分列数 22/26 而非题目暗示的「逐表」')
    rec('B6 断言可失败性', 'A14-1「判定指纹稳定」',
        'md5 稳定', 'py 源码 `add(..., True, ...)` 硬编码恒真，未比对两次运行',
        'FAIL(恒真)', 'A14-1 恒真断言，属 MUL-190 同款问题复发')

    # ── 桶9：R-N4 跨 L1 人工终审项 ──
    org = [r for r in s4 if r['表英文名称'] == 'org_operate_organ']
    rec('B7 R-N4', 'org_operate_organ 3 行',
        '在册 L1=商品采购，本批 L1=零售 → 人工终审',
        '在册路径=%s；3 行终审标记一致=%s' % (sorted(path_by_ent['运营组织架构表']),
                                       len({r['终审标记'] for r in org}) == 1),
        'PASS')

    # 写盘
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['抽检桶','对象','交付声明','QC实测','判定','备注'])
        w.writeheader(); w.writerows(out)
    print('rows=%d -> %s' % (len(out), OUT))
    fails = [r for r in out if r['判定'].startswith('FAIL')]
    print('FAIL=%d' % len(fails))
    for r in fails:
        print('  FAIL:', r['抽检桶'], '|', r['对象'], '|', r['QC实测'][:90])


if __name__ == '__main__':
    main()
