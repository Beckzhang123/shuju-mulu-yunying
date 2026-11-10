#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 片A 自证件（快速版）：30 条断言，含 5 条注入反例（证明断言非空转）。
断言编号沿用 table-profile §8 与 R-A21b／R-A45／R-A42／R-A43／R-A40 口径。
输出：审计/S2_片A_自证件_快速版.csv（断言ID/断言类别/断言/期望/实测/结果）
用法：python3 S2_片A_断言.py   （退出码 0=全绿，1=有 FAIL）
"""
import csv, json, re, sys, collections, importlib.util
import openpyxl

ROOT = '/home/knodo/catalog-workspace'
TASK = f'{ROOT}/20261110_第2.4批_跨域挂载'
BATCH22 = f'{ROOT}/20261109_第2.2批_跨域挂载'
AUD = f'{TASK}/审计'
CSV = f'{TASK}/产物/S2_表画像_片A_cms.csv'
OUT = f'{AUD}/S2_片A_自证件_快速版.csv'

COLS = ['表英文名称', '表中文名称', '所属系统', '所属系统的功能模块', '所属BI业务项', '表的作用',
        '一句话业务场景', '是否非业务表', '数据库名', '数据源名称',
        '机械分类器(R-A21)', '已废止信号(R-A19)', '判据层', '排除理由',
        '字段数', '终裁处置', '仲裁依据']

SUBJ = ['系统管理员', '系统开发人员', '系统自动', '智能体agent', '规范业务岗位名']
ROLES = ['商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员', '联盟运营专员',
         '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员', '商品数据管理员', '库存管理员',
         '库管员', '财务专员', '售后客服', '物流专员', '会员运营专员', '商家运营专员', '数据分析专员',
         '品类运营专员', '质检专员', '采购专员', '库存分析专员', '结算专员', '订单管理员', '店铺店长',
         '销售分析专员', '培训管理员', '商品主管']
SCENE_RE = re.compile(r'^(系统管理员|系统开发人员|系统自动|智能体agent|'
                      + '|'.join(sorted(ROLES, key=len, reverse=True)) + r')在.+下.+，用于.+$')
VAGUE = re.compile(r'^(用户|人员|工作人员)')


def load_rows():
    with open(CSV, encoding='utf-8-sig') as fh:
        return list(csv.DictReader(fh))


def read_source():
    wb = openpyxl.load_workbook(f'{TASK}/输入/需要挂载的表20261109_第2.4批.xlsx', read_only=True)
    rows = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
    tabs = collections.OrderedDict()
    for r in rows:
        if r[6] != 'cms':
            continue
        tabs.setdefault(r[0], {'cn': r[1], 'ds': r[5], 'f': []})['f'].append((r[2], r[3]))
    return tabs


def read_archive22():
    return {r['表英文名称']: r for r in csv.DictReader(
        open(f'{BATCH22}/产物/S2_表画像.csv', encoding='utf-8-sig')) if r['数据库名'] == 'cms'}


def read_22_fields():
    wb = openpyxl.load_workbook(f'{BATCH22}/输入/需要挂载的表20261109_第2.2批.xlsx', read_only=True)
    rows = list(wb['Sheet1'].iter_rows(values_only=True))[1:]
    t = collections.OrderedDict()
    for r in rows:
        if r[6] == 'cms':
            t.setdefault(r[0], set()).add(r[2])
    return t


def read_inherit_keys():
    j = json.load(open(f'{AUD}/跨批交叉预检.json', encoding='utf-8'))
    return {x.split('.', 1)[1] for x in j['2.2'] if x.startswith('cms.')}


def run(rows, tabs, arch, f22, ale):
    """返回 [(断言ID, 类别, 断言, 期望, 实测, 结果)]；对任意传入 rows 可复用（注入反例用）。"""
    rec = []

    def A(aid, cat, claim, exp, act, ok):
        rec.append({'断言ID': aid, '断言类别': cat, '断言': claim, '期望': str(exp),
                    '实测': str(act), '结果': 'PASS' if ok else 'FAIL'})

    keys = [(r['数据库名'], r['表英文名称']) for r in rows]

    A('A1', '行数对账', '画像行数＝输入件 cms 唯一表数', 98, len(rows), len(rows) == 98)
    A('A2', '字段数对账', '画像字段数合计＝输入件 cms 字段行数',
      sum(len(v['f']) for v in tabs.values()), sum(int(r['字段数']) for r in rows),
      sum(int(r['字段数']) for r in rows) == sum(len(v['f']) for v in tabs.values()))
    A('A3', '表集合对账', '输出 (库,表) 集合与输入件 cms 集合精确相等（无缺失无多余）',
      98, f'{len(set(keys))} 唯一键 / 差集 {sorted(set(keys) ^ set((("cms", t) for t in tabs)))}',
      set(keys) == {('cms', t) for t in tabs} and len(keys) == len(set(keys)))

    blank = [(r['表英文名称'], c) for r in rows for c in COLS
             if c != '排除理由' and str(r.get(c, '')).strip() == '']
    A('A4', '无空值', '17 列非空（排除理由按设计可为空，EXCLUDE 行必须有值）', 0, len(blank),
      not blank and all(r['排除理由'].strip() for r in rows if r['终裁处置'] == 'EXCLUDE'))

    bad = [(r['表英文名称'], r['是否非业务表'], r['所属BI业务项']) for r in rows
           if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
    A('A5', '互斥校验（§8-3）', '是否非业务表=是 ⇔ 所属BI业务项=无（技术实现表）', 0, len(bad), not bad)

    b1 = [(r['表英文名称'], r['终裁处置']) for r in rows
          if r['是否非业务表'] == '是' and r['终裁处置'] not in ('T1', 'T2', 'EXCLUDE')]
    b2 = [(r['表英文名称'], r['终裁处置']) for r in rows
          if r['是否非业务表'] == '否' and r['终裁处置'] == 'EXCLUDE']
    A('A6', 'R-A21b 跨列同向', '是⟹终裁∈{T1,T2,EXCLUDE}（禁 NORMAL）；否⟹终裁≠EXCLUDE（终裁列＝终裁处置）',
      0, f'{len(b1)}+{len(b2)}', not b1 and not b2)

    bad_scene = [r['表英文名称'] for r in rows if not SCENE_RE.match(r['一句话业务场景'])]
    A('A7', '主语/句式合规（§8-4）', '每句匹配「[主语]在[场景]下[做什么]，用于[价值]」且主语∈五类', 0, len(bad_scene),
      not bad_scene)
    vague = [r['表英文名称'] for r in rows if VAGUE.match(r['一句话业务场景'])]
    A('A8', '模糊主语禁项', '无「用户/人员/工作人员」模糊主语、无无主语句', 0, len(vague), not vague)
    # A9 对「全量 98 行」断言主语∈(五类派生主体 ∪ 31 岗位白名单)，不再用 ROLES 自我过滤（MUL-238 M3 修）
    LEGAL = set(ROLES) | {'系统管理员', '系统开发人员', '系统自动', '智能体agent'}
    a9_bad = []
    for r in rows:
        head = r['一句话业务场景'].split('在', 1)[0]
        if head not in LEGAL:
            a9_bad.append((r['表英文名称'], head))
    A('A9', '主语白名单（全量·非自引用）', '98 行逐行主语∈{31 岗位白名单 ∪ 系统管理员/系统开发人员/系统自动/智能体agent}',
      0, f'{len(a9_bad)} 越界 {a9_bad[:3]}', not a9_bad)

    n_cn = [r['表英文名称'] for r in rows if r['表中文名称'] != tabs[r['表英文名称']]['cn']]
    A('A10', '表中文名源值', '表中文名称逐行等于输入件源值（零改写）', 0, len(n_cn), not n_cn)
    n_ds = [r['表英文名称'] for r in rows if r['数据源名称'] != tabs[r['表英文名称']]['ds']]
    A('A11', '数据源源值', '数据源名称逐行等于输入件源值', 0, len(n_ds), not n_ds)
    sys_vals = {r['所属系统'] for r in rows}
    A('A12', '同库同源系统唯一（§8-7 V17）', '98 行「所属系统」单值且取值＝零售内容管理系统（cms库）',
      "1 值 = '零售内容管理系统（cms库）'", f'{len(sys_vals)} 值 {sorted(sys_vals)}',
      sys_vals == {'零售内容管理系统（cms库）'})

    got_ale = {r['表英文名称'] for r in rows if r['判据层'].startswith('沿袭')}
    A('A13', '沿袭面集合', '沿袭面 34 表＝跨批交叉预检.json「2.2」cms 段，精确相等',
      len(ale), f'{len(got_ale)} / 差集 {sorted(got_ale ^ ale)}', got_ale == ale)
    newset = {r['表英文名称'] for r in rows} - got_ale
    A('A14', '新面/沿袭划分', '新面 64 ＋ 沿袭 34 ＝ 98，两集合无交集无遗漏', '64+34',
      f'{len(newset)}+{len(got_ale)} / 交集 {sorted(newset & got_ale)}',
      len(newset) == 64 and len(got_ale) == 34 and not (newset & got_ale))

    allow = {'id', 'create_user', 'create_time', 'update_user', 'update_time', 'same_period_profit'}
    over = []
    for t in got_ale:
        old, now = f22.get(t, set()), {x[0] for x in tabs[t]['f']}
        if not old.issubset(now) or (now - old) - allow:
            over.append((t, len(old), len(now), sorted(now - old - allow)))
    A('A15', '沿袭面字段 diff 留痕', '34 表 2.2 字段集⊆2.4 字段集，增量仅 id/四项审计/same_period_profit', 0,
      f'{len(over)} 例外 {over[:3]}', not over)

    diff22 = []
    for t in got_ale:
        r = next(x for x in rows if x['表英文名称'] == t)
        a = arch[t]
        for c_out, c_22 in [('所属BI业务项', '所属BI业务项'), ('表的作用', '表的作用'),
                            ('一句话业务场景', '一句话业务场景'), ('表中文名称', '表中文名称'),
                            ('数据源名称', '数据源名称')]:
            if r[c_out] != a[c_22]:
                diff22.append((t, c_out))
    A('A16', '沿袭面零改写（R-N1/R-A9）', '34 表 BI/作用/场景/中文名/数据源 与 2.2 批产物逐字相等', 0,
      f'{len(diff22)} 差异 {diff22[:3]}', not diff22)

    kw = re.compile(r'(^STA_|SNAP|FACT|^RP_|REPORT|^BI_|汇总|日结|简报)', re.I)
    kwcn = re.compile(r'(报表|统计|汇总|快照|简报|日结|月结|底稿|利润表|资产负债表|现金流量表|损益表|余额表)')
    t1 = [r for r in rows if r['终裁处置'] == 'T1']
    t1_ok = all(int(r['字段数']) <= 2 and 'report_content' in {x[0] for x in tabs[r['表英文名称']]['f']}
                for r in t1)
    A('A17', 'R-A45 报表看内容', 'T1 仅授予字段面为报告内容本体者（2 字段 record_id+report_content），'
                                '禁按表名/中文名报表关键词直判', 3, f'{len(t1)} 行, 字段面合规={t1_ok}',
      len(t1) == 3 and t1_ok)

    snap = [r for r in rows if re.search(r'_\d{8}$|_bk\d{6,8}$|_history$|_his$|_snap$|_backup$',
                                         r['表英文名称'], re.I)]
    by_name = {r['表英文名称']: r for r in rows}
    snap_bad = []
    for r in snap:
        base = re.sub(r'_\d{8}$|_bk\d{6,8}$|_history$|_his$|_snap$|_backup$', '', r['表英文名称'], flags=re.I)
        # 主表名候选：去后缀名 → 再去 _lwh/_bak 等短标记（本例 sid_center_power_lwh_20230925 → sid_center_power）
        cands = [base, re.sub(r'_(lwh|bak|old|copy)$', '', base, flags=re.I)]
        main = next((c for c in cands if c in by_name and c != r['表英文名称']), base)
        m = by_name.get(main)
        if m is None:
            snap_bad.append((r['表英文名称'], '主表不在本片', '-'))
        elif m['终裁处置'] != r['终裁处置']:
            snap_bad.append((r['表英文名称'], m['终裁处置'], r['终裁处置']))
        if r['终裁处置'] == 'EXCLUDE':
            snap_bad.append((r['表英文名称'], 'EXCLUDE', 'R-A42 禁 EXCLUDE'))
    A('A18', 'R-A42 快照族各自成行', '时点副本不判 EXCLUDE，且终裁与主表逐对相等',
      '0 例外', '%d 行, 例外 %s' % (len(snap), snap_bad),
      len(snap) >= 1 and not snap_bad)

    msg = [r['表英文名称'] for r in rows if re.search(r'(msg|message|push|推送|消息|通知)', r['表英文名称'] + r['表中文名称'], re.I)]
    A('A19', 'R-A43 消息族', '本片无消息/推送触发表（触发面＝表名命中且含投递态字段）', 0, len(msg), not msg)

    dicts = ['lookup', 'lookup_entry', 'sys_standard', 'bsgroups']
    dbad = [t for t in dicts if next(r for r in rows if r['表英文名称'] == t)['终裁处置'] not in ('T2', 'EXCLUDE')]
    A('A20', 'R-A40 字典三层', '技术字典（code+name 三件套零度量）判 T2/EXCLUDE，不判 NORMAL、不立 L3/L4', 0,
      f'{len(dbad)} 违例 {dbad}', not dbad)

    fam = [r for r in rows if r['表英文名称'].startswith('market_mp_') and r['表英文名称'].endswith('_content')]
    A('A21', '同形表族统一（§5 陷阱 8）', 'market_mp_*_record_content 3 表 终裁族内统一为 T1'
      '（BI 各自独立成 L4，不要求根名相同——本域按报告类型分立）',
      '3/T1', f'{len(fam)}/{sorted({r["终裁处置"] for r in fam})}',
      len(fam) == 3 and {r['终裁处置'] for r in fam} == {'T1'})

    perm = ['sid_center_power', 'sid_center_power_lwh_20230925', 'permission_center_power_after']
    pbad = [t for t in perm if next(r for r in rows if r['表英文名称'] == t)['终裁处置'] != 'T2']
    A('A22', '权限族一致性', '权限族 3 表同判 T2（配置类，不判 EXCLUDE）', 0, f'{len(pbad)} 违例 {pbad}', not pbad)

    sp = [next(r for r in rows if r['表英文名称'] == t)['终裁处置'] for t in ('project_spare_part', 'quotation_spare_part')]
    A('A23', '同形表族统一（跨模块）', 'project_spare_part 与 quotation_spare_part 同形同判 T2', 'T2/T2', '/'.join(sp),
      sp == ['T2', 'T2'])

    bi_bad = [r['表英文名称'] for r in rows if re.search(r'(BI系统|商业智能|BI 系统)', r['所属BI业务项'])]
    A('A24', 'BI 口径（§2.2）', 'BI 业务项不为「BI 系统/商业智能」等主题域或系统名', 0, len(bi_bad), not bi_bad)

    ex = [r for r in rows if r['终裁处置'] == 'EXCLUDE']
    A('A25', 'R-A21 EXCLUDE 限域', 'EXCLUDE 仅限无业务归属技术表（本片＝附件元数据表）',
      'project_attachment', '；'.join(r['表英文名称'] for r in ex),
      [r['表英文名称'] for r in ex] == ['project_attachment'])

    garb = [(r['表英文名称'], c) for r in rows for c in COLS if '�' in str(r.get(c, ''))]
    A('A26', 'R-N5 字符集', '全表无 U+FFFD 替换字符（乱码）', 0, len(garb), not garb)
    return rec


def inject(rows, mut, tag_cat):
    """注入反例：深拷贝后篡改，返回被断言检出的条数（>0 证明断言有效）。"""
    import copy
    rs = copy.deepcopy(rows)
    mut(rs)
    rec = run(rs, read_source(), read_archive22(), read_22_fields(), read_inherit_keys())
    failed = [r for r in rec if r['结果'] == 'FAIL']
    return failed


def main():
    rows = load_rows()
    tabs, arch, f22, ale = read_source(), read_archive22(), read_22_fields(), read_inherit_keys()
    rec = run(rows, tabs, arch, f22, ale)

    # ── 注入反例（5 条）：篡改后必须被对应断言检出 ──
    def m1(rs):
        rs[0]['是否非业务表'], rs[0]['所属BI业务项'] = '是', '商品基础信息'

    def m2(rs):
        rs[5]['是否非业务表'], rs[5]['终裁处置'] = '是', 'NORMAL'

    def m3(rs):
        rs[3]['一句话业务场景'] = '用户在系统功能下查看数据，用于业务处理'

    def m4(rs):
        rs.pop()

    def m5(rs):
        rs[2]['表中文名称'] = rs[2]['表中文名称'] + '（改）'

    inj = [
        ('A27', '注入反例1', '篡改一行 是否非业务表=是 且 BI 有值 → 互斥断言 A5 必检出', m1, 'A5'),
        ('A28', '注入反例2', '篡改一行 是否非业务表=是 且 终裁=NORMAL → R-A21b 断言 A6 必检出', m2, 'A6'),
        ('A29', '注入反例3', '篡改一行场景主语为「用户」→ 主语/句式断言 A7、A8 必检出', m3, 'A7'),
        ('A30', '注入反例4', '删除一行 → 行数/表集合断言 A1、A3 必检出', m4, 'A1'),
        ('A31', '注入反例5', '改写一行表中文名 → 源值断言 A10 必检出', m5, 'A10'),
        # ── M5 补：压测弱断言 A12（所属系统）、A21（族内终裁）、A18（快照=主表终裁） ──
        ('A32', '注入反例6', '篡改 98 行「所属系统」为错误系统名 → 系统唯一断言 A12 必检出',
         lambda rs: [r.__setitem__('所属系统', '完全错误的系统（xxx库）') for r in rs], 'A12'),
        ('A33', '注入反例7', '族内一张 market_mp_* 终裁由 T1 改 NORMAL → 同形族断言 A21 必检出',
         lambda rs: [r.__setitem__('终裁处置', 'NORMAL') for r in rs
                     if r['表英文名称'] == 'market_mp_hot_word_record_content'], 'A21'),
        ('A34', '注入反例8', '快照表 sid_center_power_lwh_20230925 终裁改 T1（≠主表 T2）→ 快照断言 A18 必检出',
         lambda rs: [r.__setitem__('终裁处置', 'T1') for r in rs
                     if r['表英文名称'] == 'sid_center_power_lwh_20230925'], 'A18'),
        ('A35', '注入反例9', '篡改一行主语为白名单外岗位「产品经理」→ 主语断言 A7/A9 必检出',
         lambda rs: rs[7].__setitem__('一句话业务场景',
                                      '产品经理在商品档案建档场景下登记商品信息，用于统一引用'), 'A9'),
    ]
    for aid, cat, claim, mut, target in inj:
        failed = inject(rows, mut, cat)
        ids = sorted({r['断言ID'] for r in failed})
        rec.append({'断言ID': aid, '断言类别': cat, '断言': claim,
                    '期望': f'{target} ∈ 被触发集合', '实测': f'触发 {ids}',
                    '结果': 'PASS' if target in ids else 'FAIL'})

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=['断言ID', '断言类别', '断言', '期望', '实测', '结果'])
        w.writeheader()
        w.writerows(rec)

    npass = sum(1 for r in rec if r['结果'] == 'PASS')
    print(f'wrote {OUT}')
    print(f'断言 {len(rec)} 条：PASS {npass} / FAIL {len(rec)-npass}')
    for r in rec:
        if r['结果'] != 'PASS':
            print('FAIL', r['断言ID'], r['断言'], '| 期望', r['期望'], '| 实测', r['实测'])
    return 0 if npass == len(rec) else 1


if __name__ == '__main__':
    sys.exit(main())
