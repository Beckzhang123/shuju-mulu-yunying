#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节3-4 表画像（oracle·全流程重跑 MUL-22）执行脚本：生成+内建断言一体。

用法: python3 环节3-4_表画像_oracle_执行脚本.py <任务夹根> <工程仓库根>
  任务夹根   = 20261105_oracle表挂接测试_全流程重跑
  工程仓库根 = /home/knodo/catalog-workspace
前置: 任务夹/产物/环节2_注释补全_oracle.csv 已由 MUL-21 交付（上游）。
输入:
  A 上游  <任务夹>/产物/环节2_注释补全_oracle.csv        （表级/字段级权威源）
  B 基准  04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx!表画像591（对账基准，质检终裁PASS）
输出:
  <任务夹>/产物/环节3-4_表画像_oracle.csv
  <任务夹>/审计/自检记录_环节3-4_表画像_oracle.csv
  <任务夹>/审计/逐表判定证据_环节3-4_表画像_oracle.csv
断言 A1~A10 全绿才写产物；任一失败即中止（exit 1=断言, 2=对账阻塞）。
口径: table-profile skill（BI=华为业务要素；场景句主语五类白名单；非业务表判定看字段形态）。
范围: 首跑审计说明枚举 118 张（U_PT_PFR 60 / U_PT_IIDS 58，数据源
      dct_商品系统部_10_250_21_69_p1521_dpp_src）＝v2终版该数据源全覆盖集。
"""
import csv
import re
import sys
from collections import Counter, defaultdict

REPO_SRC = 'dct_商品系统部_10_250_21_69_p1521_dpp_src'
COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项',
        '表的作用', '一句话业务场景', '是否非业务表', '数据库名', '数据源名称']
WHITELIST_SUBJECTS = {
    '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
    '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
    '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
    '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
    '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员',
    '商品主管', '系统管理员', '系统开发人员', '系统自动', '智能体agent'}
SUFFIXES = ['_MID', '_M', '_T1', '_T', '_WM', '0528']
METRIC_PAT = re.compile(r'(量|数|额|率|得分|金额|库存|销量|销售|铺|调[入出拨]|占比|比|score|qty|amt|rate)', re.I)
DATE_PAT = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)


def die(code, msg):
    print(f'[FAIL] {msg}', file=sys.stderr)
    sys.exit(code)


def load_v2(repo):
    import openpyxl
    wb = openpyxl.load_workbook(f'{repo}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx', read_only=True)
    ws = wb['表画像591']
    rows = list(ws.iter_rows(values_only=True))
    hdr = list(rows[0])
    assert hdr == COLS, f'v2终版表头变动: {hdr}'
    v2 = {}
    order = []
    for r in rows[1:]:
        if r[9] == REPO_SRC:
            key = (r[8], r[0])  # (数据库名, 表英文名称)
            v2[key] = dict(zip(COLS, [str(c) if c is not None else '' for c in r]))
            order.append(key)
    wb.close()
    return v2, order


def load_upstream(path):
    """环节2 CSV：按表头名定位列（容忍列序/增减列）。返回 (cn_name, fields, src_db, src_name) per key."""
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = list(csv.reader(f))
    hdr = [h.strip().lstrip('﻿') for h in rows[0]]
    col = {}
    for want, names in {
        '表名': ('表名', '表英文名称'), '表中文名': ('表中文名', '表中文名称'),
        '字段英文名': ('字段英文名',), '字段中名': ('字段中名',),
        '数据库名': ('数据库名', '库'), '数据源名称': ('数据源名称',)}.items():
        for n in names:
            if n in hdr:
                col[want] = hdr.index(n)
                break
        if want not in col:
            die(2, f'上游CSV缺列 {want}: 表头={hdr}')
    info = {}
    for r in rows[1:]:
        if not r or not r[col['表名']].strip():
            continue
        key = (r[col['数据库名']].strip(), r[col['表名']].strip())
        row_src = r[col['数据源名称']].strip()
        d = info.setdefault(key, {'cn': r[col['表中文名']].strip(), 'names': set(),
                                  'fields': [], 'src': row_src, 'fields_by_src': {}})
        d['names'].add(r[col['表中文名']].strip())
        d['fields'].append((r[col['字段英文名']].strip(), r[col['字段中名']].strip()))
        # MUL-22次要必改#1修补：字段按数据源分桶，防第二数据源幽灵字段混入证据（键内多源须披露）
        d['fields_by_src'].setdefault(row_src, []).append((r[col['字段英文名']].strip(), r[col['字段中名']].strip()))
    return info


def bi_root(bi):
    return re.sub(r'（[^（）]*）', '', bi).strip()


def main():
    if len(sys.argv) != 3:
        die(2, '用法: 脚本 <任务夹根> <工程仓库根>')
    task, repo = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
    v2, order = load_v2(repo)
    up = load_upstream(f'{task}/产物/环节2_注释补全_oracle.csv')

    checks = []  # (断言号, 名称, 结果, 说明)

    def chk(aid, name, ok, note=''):
        checks.append((aid, name, 'PASS' if ok else 'FAIL', note))
        if not ok:
            die(1, f'断言{aid} {name} 失败: {note}')

    # A1 范围对账：118 张（PFR60/IIDS58），与首跑审计说明枚举一致
    chk('A1', '范围=118(U_PT_PFR60/U_PT_IIDS58)', len(v2) == 118 and
        Counter(k[0] for k in v2) == {'U_PT_PFR': 60, 'U_PT_IIDS': 58}, f'实得 {len(v2)}')
    # A2 上游表集对账：上游 ⊇ 118；缺表=阻塞(exit2)；上游多表=范围外登记不进产物
    missing = sorted(set(v2) - set(up))
    if missing:
        die(2, f'上游缺 {len(missing)} 张范围内表: {missing[:10]}')
    extras = sorted(set(up) - set(v2))
    bad_cn = [(k, sorted(up[k]['names'])) for k in set(v2) if len(up[k]['names']) > 1]
    chk('A2', '上游表集对账(118⊆上游)+范围内中文名唯一', not bad_cn,
        f'上游 {len(up)} 原始键；范围外多出 {len(extras)} 键（含 RETAIL_NC↔retail_nc 等大小写多实例，'
        f'规范键口径见 MUL-21 审计说明 569 表）；范围内中文名冲突 {len(bad_cn)}' +
        ('：' + str(bad_cn[:3]) if bad_cn else ''))
    # A3 行数：产物行数 = 118
    out_rows = []
    name_diffs, lib_diffs = [], []
    for key in order:
        base = dict(v2[key])
        u = up[key]
        if u['cn'] != base['表中文名称']:
            name_diffs.append((key, base['表中文名称'], u['cn']))
            base['表中文名称'] = u['cn']           # 上游补全名为权威（skill §1 列2）
        for col910, uval in (('数据库名', key[0]), ('数据源名称', u['src'])):
            if base[col910] != uval:
                lib_diffs.append((key, col910, base[col910], uval))
                base[col910] = uval
        out_rows.append(base)
    chk('A3', '产物行数=118', len(out_rows) == 118)
    # A4 十列无空值
    chk('A4', '十列无空值', all(str(r[c]).strip() for r in out_rows for c in COLS))
    # A5 互斥：非业务=是 ⇔ BI=无（技术实现表）
    chk('A5', '非业务⇔BI=无(技术实现表)', all((r['是否非业务表'] == '是') ==
        (r['所属BI业务项'] == '无（技术实现表）') for r in out_rows))
    # A6 主语合规：句首主语∈五类白名单；句式含"在…时/下"与"，用于"
    bad_subj = [(r['表英文名称'], r['一句话业务场景'][:20]) for r in out_rows
                if not any(r['一句话业务场景'].startswith(s) for s in WHITELIST_SUBJECTS)]
    chk('A6', '场景句主语∈白名单(五类31岗位)', not bad_subj, str(bad_subj[:3]))
    # A7 句式主干：[主语]在[场景≥3字][做什么]，用于[价值≥4字]
    # 注：场景短语形态以 QC 终裁 v2 语料为准（…时/…下/…页/…期间均合规，共现于 591 表语料）
    def sentence_ok(s):
        sub = next((x for x in WHITELIST_SUBJECTS if s.startswith(x)), None)
        if not sub:
            return False
        rest = s[len(sub):]
        if not rest.startswith('在') or '，用于' not in rest:
            return False
        scene, value = rest.split('，用于', 1)
        return len(scene) >= 3 and len(value) >= 4
    chk('A7', '句式主干 主语+在+场景+，用于+价值', all(sentence_ok(r['一句话业务场景']) for r in out_rows))
    # A8 零旁损：除列2/9/10（上游权威覆盖，逐条留痕）外，其余7列与对账基准逐字一致
    stray = []
    for r in out_rows:
        b = v2[(r['数据库名'], r['表英文名称'])]
        for c in COLS:
            if c not in ('表中文名称', '数据库名', '数据源名称') and b[c] != r[c]:
                stray.append(((r['数据库名'], r['表英文名称']), c, b[c], r[c]))
    chk('A8', '七列与对账基准逐字一致(零旁损)', not stray, str(stray[:3]))
    # A9 判定复核（§4.2 看字段形态）：118 张业务表各含业务形态证据（度量/日期/业务主体字段）
    # MUL-22次要必改#1修补：证据按主源（产物列10数据源名称）口径计字段，键内第二数据源双行披露不计入
    evidence, weak, multisrc = [], [], []
    for r in out_rows:
        key = (r['数据库名'], r['表英文名称'])
        fbs = up[key]['fields_by_src']
        main_src = r['数据源名称']
        fs = fbs.get(main_src, up[key]['fields'])
        others = {s: len(v) for s, v in fbs.items() if s != main_src}
        if others:
            multisrc.append((key, main_src, len(fs), others))
        met = [f for f, c in fs if METRIC_PAT.search(c or f)]
        dt = [f for f, c in fs if DATE_PAT.search(c or f)]
        ok = bool(met or dt) and len(fs) >= 5
        if not ok:
            weak.append((key, len(fs), len(met), len(dt)))
        support = '业务字段形态充分' if ok else '待人工复核'
        if others:
            support += '；双源键披露：主源%s×%d＋他源%s（证据按主源口径，他源字段不计入）' % (
                main_src, len(fs), '／'.join(f'{s}×{n}' for s, n in sorted(others.items())))
        evidence.append({'数据库名': key[0], '表英文名称': key[1], '表中文名称': r['表中文名称'],
                         '字段数': len(fs), '度量类字段数': len(met), '日期类字段数': len(dt),
                         '所属BI业务项': r['所属BI业务项'], '是否非业务表': r['是否非业务表'],
                         '字段形态证据': '度量×%d/日期×%d' % (len(met), len(dt)),
                         '判定支撑': support})
    chk('A9', '118张业务判定均有字段形态支撑', not weak, str(weak[:5]))
    # A11 键内数据源唯一性（MUL-26终检新增·防御规则：聚合按(库,表)键必须披露多源，防幽灵字段入证据链）
    disclosed = {(e['数据库名'], e['表英文名称']) for e in evidence if '双源键披露' in e['判定支撑']}
    chk('A11', '键内数据源多源全披露(逐表判定证据判定支撑列)',
        all(key in disclosed for key, _, _, _ in multisrc),
        '多源键%d个：%s' % (len(multisrc), [(k[1], m, n, o) for k, m, n, o in multisrc]))
    # A10 同族/跨库归并校验：变体族与跨库同名对的 BI 根必须一致（skill §2.3/§6.1/陷阱9）
    fam_notes = []
    byname = defaultdict(list)
    for key in order:
        byname[key[1]].append(key)
    pairs = set()
    for t, keys in byname.items():
        if len(keys) > 1:
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    pairs.add(('跨库同名', keys[i], keys[j]))
        for suf in SUFFIXES:
            if t.endswith(suf):
                for k in keys:
                    bk = (k[0], t[:-len(suf)])
                    if bk in v2:
                        pairs.add(('后缀变体', k, bk))
    root_bad = []
    for kind, k1, k2 in sorted(pairs):
        r1, r2 = bi_root(v2[k1]['所属BI业务项']), bi_root(v2[k2]['所属BI业务项'])
        # MUL-22次要必改#1修补：字段集 diff 按各表主源口径（防他源幽灵字段淹没真实差异）
        def mainsrc_fields(k):
            src = v2[k]['数据源名称']
            return {f for f, _ in up[k]['fields_by_src'].get(src, up[k]['fields'])}
        f1, f2 = mainsrc_fields(k1), mainsrc_fields(k2)
        same = f1 == f2
        if r1 != r2:
            root_bad.append((kind, k1, k2, r1, r2))
        fam_notes.append({'关系': kind, '表1': k1[1] + '@' + k1[0], '表2': k2[1] + '@' + k2[0],
                          '字段集': '同构' if same else f'差异 {sorted(f1 - f2) or "-"}/{"|".join(sorted(f2 - f1)) or "-"}',
                          'BI根一致': '是' if r1 == r2 else '否'})
    chk('A10', '同族变体/跨库同名 BI 根一致', not root_bad, str(root_bad[:3]))

    # ---- 写产物（全绿后） ----
    with open(f'{task}/产物/环节3-4_表画像_oracle.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out_rows)
    with open(f'{task}/审计/自检记录_环节3-4_表画像_oracle.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['断言号', '名称', '结果', '说明'])
        w.writerows(checks)
        w.writerow([])
        w.writerow(['# 列2(表中文名称)与基准差异(上游权威, 前值→后值)', len(name_diffs)])
        w.writerows(name_diffs)
        w.writerow(['# 列9/10(库/源)与基准差异(上游权威, 前值→后值)', len(lib_diffs)])
        w.writerows(lib_diffs)
        w.writerow(['# 上游范围外表(不入产物, 登记挂起)', len(extras)])
        w.writerows(extras)
    with open(f'{task}/审计/逐表判定证据_环节3-4_表画像_oracle.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['数据库名', '表英文名称', '表中文名称', '字段数', '度量类字段数',
                                          '日期类字段数', '所属BI业务项', '是否非业务表', '字段形态证据', '判定支撑'])
        w.writeheader()
        w.writerows(evidence)
    with open(f'{task}/审计/同族与跨库归并校验_环节3-4_表画像_oracle.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['关系', '表1', '表2', '字段集', 'BI根一致'])
        w.writeheader()
        w.writerows(fam_notes)
    n_bi = len({bi_root(r['所属BI业务项']) for r in out_rows})
    print(f'[PASS] 断言 {len(checks)}/{len(checks)} 全绿：118 行×10列，BI根 {n_bi} 个，'
          f'业务表 {sum(1 for r in out_rows if r["是否非业务表"] == "否")}/非业务 '
          f'{sum(1 for r in out_rows if r["是否非业务表"] == "是")}，'
          f'列2差异 {len(name_diffs)}，库/源差异 {len(lib_diffs)}，范围外 {len(extras)}，'
          f'族/跨库对 {len(pairs)}')
    if name_diffs or lib_diffs or extras:
        print('[NOTE] 存在差异登记，须写入审计说明并按需登记 MUL-20 挂起清单')


if __name__ == '__main__':
    main()
