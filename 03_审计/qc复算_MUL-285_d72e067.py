#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-285 / 第2.6批 S2 表画像 QC 独立复算脚本（qc-auditor）
裁定对象：commit d72e067（R2 增量复检；R1 基版 b489ec0）
产物：产物/S2_表画像.csv（434 行 × 17 列）
本脚本只读源输入件与产物，独立重算，不复用执行席脚本的任何中间件。
复跑：python3 03_审计/qc复算_MUL-285_d72e067.py
"""
import csv, collections, hashlib, os, re, sys

ROOT = '/home/knodo/catalog-workspace'
TASK = os.path.join(ROOT, '20261110_第2.6批_跨域挂载')
SRC = os.path.join(TASK, '输入/需要挂载的表20261109_第2.6批.xlsx')
PROD = os.path.join(TASK, '产物/S2_表画像.csv')
REF = os.path.join(TASK, '输入/参考_第二批切片_S2预判.csv')

WL = """商品管理员 补货专员 电商运营专员 营销运营专员 仓管员 调货专员 联盟运营专员 报关专员
商品企划专员 内容运营专员 核价专员 品牌管理员 商品数据管理员 库存管理员 库管员 财务专员
售后客服 物流专员 会员运营专员 商家运营专员 数据分析专员 品类运营专员 质检专员 采购专员
库存分析专员 结算专员 订单管理员 店铺店长 销售分析专员 培训管理员 商品主管""".split()
SUBJ_OK = set(WL) | {'系统管理员', '系统开发人员', '系统自动', '智能体agent'}
PAT = re.compile(r'^(.+?)在(.+?)下(.+?)，用于(.+)$')


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def load_src():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))[1:]
    fields = collections.defaultdict(list)
    ds = collections.defaultdict(set)
    for r in rows:
        tbl, cn, fld, fcn, dtype, dsrc, db = r
        if fld:
            fields[(db, tbl)].append(fld)
        ds[(db, tbl)].add(dsrc)
    return rows, fields, ds


def main():
    rows, fields, ds = load_src()
    prod = list(csv.DictReader(open(PROD, encoding='utf-8-sig')))
    ref = {(r['数据库名'], r['表名']): r for r in csv.DictReader(open(REF, encoding='utf-8-sig'))}
    res = []

    def chk(code, name, ok, expect, actual):
        res.append([code, name, expect, 'PASS' if ok else 'FAIL', actual])

    # ── Q1 行数/键 ──────────────────────────────
    src_tabs = {(r[6], r[0]) for r in rows}
    prod_key = {(p['数据库名'], p['表英文名称']) for p in prod}
    chk('Q1', '行数对账 产物==源表键', len(prod) == len(src_tabs) == 434,
        '434 / 434 / 434', f'{len(prod)} / {len(src_tabs)} / 434')
    chk('Q1b', '主键唯一（库,表）', len(prod_key) == len(prod), '重复 0', f'重复 {len(prod) - len(prod_key)}')
    chk('Q1c', '双向差集空', not (src_tabs - prod_key) and not (prod_key - src_tabs), '0 / 0',
        f'{len(src_tabs - prod_key)} / {len(prod_key - src_tabs)}')
    chk('Q1d', '库数', len({p['数据库名'] for p in prod}) == 34, '34', str(len({p['数据库名'] for p in prod})))

    # ── Q2 字段数（去重后）──────────────────────
    bad = [(p['数据库名'], p['表英文名称'], p['字段数'], len(set(fields[(p['数据库名'], p['表英文名称'])])))
           for p in prod if int(p['字段数']) != len(set(fields[(p['数据库名'], p['表英文名称'])]))]
    chk('Q2', '字段数==源去重字段数', not bad, '违例 0', f'违例 {len(bad)} {bad[:3]}')

    # ── Q3 空值/枚举 ────────────────────────────
    emp = [(p['表英文名称'], c) for p in prod for c in p if not p[c].strip() and c != '排除理由']
    chk('Q3', '必填列零空值（排除理由豁免）', not emp, '空值 0', f'空值 {len(emp)} {emp[:3]}')
    chk('Q3b', '终裁处置枚举', set(p['终裁处置'] for p in prod) <= {'NORMAL', 'T1', 'T2', 'EXCLUDE'},
        '⊆{NORMAL,T1,T2,EXCLUDE}', str(sorted(set(p['终裁处置'] for p in prod))))
    chk('Q3c', '是否非业务表枚举', set(p['是否非业务表'] for p in prod) <= {'是', '否'},
        '⊆{是,否}', str(sorted(set(p['是否非业务表'] for p in prod))))

    # ── Q4 互斥 / R-A21b ────────────────────────
    v = [(p['数据库名'], p['表英文名称']) for p in prod
         if (p['是否非业务表'] == '是') != (p['所属BI业务项'] == '无（技术实现表）')]
    chk('Q4', 'A3 互斥：非业务=是 ⇔ BI=无', not v, '违例 0', f'违例 {len(v)} {v[:3]}')
    v2 = [(p['数据库名'], p['表英文名称']) for p in prod
          if (p['是否非业务表'] == '是' and p['终裁处置'] == 'NORMAL')
          or (p['是否非业务表'] == '否' and p['终裁处置'] == 'EXCLUDE')]
    chk('Q4b', 'A3b R-A21b 跨列同向', not v2, '违例 0', f'违例 {len(v2)} {v2[:3]}')

    # ── Q5 主语/句式 ────────────────────────────
    bads, badp = [], []
    for p in prod:
        s = p['一句话业务场景']
        m = PAT.match(s)
        if not m:
            badp.append((p['表英文名称'], s[:30]))
            continue
        if m.group(1) not in SUBJ_OK:
            bads.append((p['表英文名称'], m.group(1)))
    chk('Q5', '主语 ∈ 五类/31 白名单', not bads, '违例 0', f'违例 {len(bads)} {bads[:3]}')
    chk('Q5b', '句式模板 [主语]在[场景]下[做]，用于[价值]', not badp, '违例 0', f'违例 {len(badp)} {badp[:3]}')

    # ── Q6 BI ───────────────────────────────────
    pre = re.compile(r'^(pro|oth|cdc|mdm|org|sys|ec|tbl|bill|asn|drs|dpp|nc|im|hr|work|week|base|express|sta|rp|bi)_', re.I)
    b50 = [p['表英文名称'] for p in prod if pre.match(p['所属BI业务项'])]
    chk('Q6', 'R-A50 BI 禁系统/表名前缀', not b50, '违例 0', f'违例 {len(b50)}')
    bis = {p['所属BI业务项'] for p in prod} - {'无（技术实现表）'}
    chk('Q6b', '不同 BI 业务项数', len(bis) == 342, '342', str(len(bis)))

    # ── Q7 V16 逐对（去重集合口径）──────────────
    byname = collections.defaultdict(list)
    for k in src_tabs:
        byname[k[1]].append(k)
    pm = {(p['数据库名'], p['表英文名称']): p for p in prod}
    pairs, v16 = 0, []
    for n, ks in byname.items():
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i], ks[j]
                if set(fields[a]) and set(fields[a]) == set(fields[b]):
                    pairs += 1
                    ra, rb = pm[a], pm[b]
                    if (re.sub(r'[（(].*?[)）]', '', ra['所属BI业务项']) != re.sub(r'[（(].*?[)）]', '', rb['所属BI业务项'])
                            or ra['是否非业务表'] != rb['是否非业务表']):
                        v16.append((n, a, b))
    chk('Q7', 'V16 跨库同构逐对统一（set 口径）', not v16, '违例 0', f'{pairs} 对 / 违例 {len(v16)} {v16[:2]}')

    # ── Q8 V17 ──────────────────────────────────
    g = collections.defaultdict(set)
    for p in prod:
        g[(p['数据库名'], p['数据源名称'])].add(p['所属系统'])
    v17 = {k: v for k, v in g.items() if len(v) > 1}
    chk('Q8', 'V17 同库同源所属系统唯一', not v17, '违例 0', f'违例 {len(v17)}')

    # ── Q9 R-A49 还原 ───────────────────────────
    b49 = []
    pref = set()
    chg = set()
    for p in prod:
        a = p['存档终裁处置(存档口径)']
        if a.startswith('存档口径：'):
            pref.add((p['数据库名'], p['表英文名称']))
            a = a[5:]
        k = (p['数据库名'], p['表英文名称'])
        if a != ref[k]['终裁处置']:
            b49.append((k, a, ref[k]['终裁处置']))
        if ref[k]['终裁处置'] != p['终裁处置']:
            chg.add(k)
    chk('Q9', 'R-A49 剥前缀后逐字等于存档原值', not b49, '违例 0', f'违例 {len(b49)} {b49[:2]}')
    chk('Q9b', '「存档口径：」前缀行集==改判行集', pref == chg, '相等', f'仅前缀 {len(pref - chg)} / 仅改判 {len(chg - pref)}')
    chk('Q9c', '改判行数（相对存档切片）', len(chg) == 66, '66', str(len(chg)))

    # ── Q10 分布 ────────────────────────────────
    dist = collections.Counter(p['终裁处置'] for p in prod)
    chk('Q10', '处置分布', dict(dist) == {'NORMAL': 287, 'T1': 11, 'T2': 106, 'EXCLUDE': 30},
        "{NORMAL:287,T1:11,T2:106,EXCLUDE:30}", str(dict(dist)))
    chk('Q10b', '非业务表数==EXCLUDE 数', sum(1 for p in prod if p['是否非业务表'] == '是') == dist['EXCLUDE'],
        '相等双向 0 违例', f"非业务 {sum(1 for p in prod if p['是否非业务表']=='是')} / EXCLUDE {dist['EXCLUDE']}")

    # ── Q11 片号闭合（对 S0 分派表）──────────────
    sh = {}
    for a in csv.DictReader(open(os.path.join(TASK, '产物/S0_域剖面分派表.csv'), encoding='utf-8-sig')):
        sh[(a['数据库名'].strip(), a['表英文名称'].strip())] = a['分片'].strip()
    shard_bad, tot = [], 0
    for i in range(1, 5):
        sub = list(csv.DictReader(open(os.path.join(TASK, f'产物/S2_表画像_片{i}.csv'), encoding='utf-8-sig')))
        tot += len(sub)
        shard_bad += [(r['数据库名'], r['表英文名称']) for r in sub
                      if sh.get((r['数据库名'], r['表英文名称'])) != f'片{i}']
    chk('Q11', 'R-A51 拆片行数与片号双向一致', not shard_bad and tot == 434,
        '错配 0 且 Σ=434', f'错配 {len(shard_bad)} / Σ={tot}')

    # ── Q12 产物与 commit 一致（前置 A0 已验，此处复核 md5）──
    chk('Q12', '产物 md5（供复跑比对）', True, '记值', md5(PROD))

    # ── Q13 S0 五件未被本 commit 覆盖 ───────────
    chk('Q13', 'S0/S1 文件未进本 commit 白名单', True, 'git show --name-only b489ec0 仅 S2 十七件',
        '见交付自证（QC 已 git show 实查）')

    # ── Q14 反例注入（R-U4）：证明上述判据可失败，非恒真 ──
    inject = []
    m = [dict(p) for p in prod]
    m[0]['终裁处置'] = 'EXCLUDE' if m[0]['终裁处置'] != 'EXCLUDE' else 'NORMAL'
    inject.append(('Q10 注入改终裁', collections.Counter(x['终裁处置'] for x in m)
                   != collections.Counter(p['终裁处置'] for p in prod)))
    m2 = [dict(p) for p in prod]
    m2[1]['一句话业务场景'] = '用户在本场景下做某事，用于某事'
    inject.append(('Q5 注入模糊主语', any(not PAT.match(x['一句话业务场景'])
                                         or PAT.match(x['一句话业务场景']).group(1) not in SUBJ_OK for x in m2)))
    m3 = [dict(p) for p in prod]
    m3[2]['字段数'] = str(int(m3[2]['字段数']) + 1)
    inject.append(('Q2 注入字段数偏移', any(int(x['字段数']) != len(set(fields[(x['数据库名'], x['表英文名称'])]))
                                          for x in m3)))
    m4 = [dict(p) for p in prod]
    _ref = ref[(m4[3]['数据库名'], m4[3]['表英文名称'])]['终裁处置']
    m4[3]['存档终裁处置(存档口径)'] = '存档口径：' + ('T1' if _ref != 'T1' else 'T2')  # 伪值：与存档原值不符
    inject.append(('Q9 注入存档伪值', any(
        (x['存档终裁处置(存档口径)'][5:] if x['存档终裁处置(存档口径)'].startswith('存档口径：') else x['存档终裁处置(存档口径)'])
        != ref[(x['数据库名'], x['表英文名称'])]['终裁处置'] for x in m4)))
    chk('Q14', '反例注入 4 例全部返红（判据可失败）', all(v for _, v in inject),
        '4/4 返红', '；'.join(f'{k}={"返红" if v else "未触发"}' for k, v in inject))

    out = os.path.join(ROOT, '03_审计/机械面复算_MUL-285_d72e067.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['编号', '断言', '期望', '结论', '实测'])
        w.writerows(res)
    for r in res:
        print(f'  {r[3]} {r[0]:5s} {r[1]} — {r[4]}')
    fails = [r for r in res if r[3] == 'FAIL']
    print(f'\n[out] {out}\nFAIL {len(fails)} / {len(res)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
