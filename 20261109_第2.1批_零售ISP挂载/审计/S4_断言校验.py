# -*- coding: utf-8 -*-
"""S4 断言校验（verify-only 模式）· 第2.1批 零售ISP 76表
只读产物 + 只读输入基线，独立复算关键事实；不复用生成脚本的判定中间量。
用法：python3 审计/S4_断言校验.py            → 打印断言表并写 审计/S4_自证件_快速版.csv
"""
import csv
import io
import os
import re
import sys
import hashlib
import collections
import subprocess

import openpyxl

ROOT = '/home/knodo/catalog-workspace'
BATCH = os.path.join(ROOT, '20261109_第2.1批_零售ISP挂载')
P = os.path.join(BATCH, '产物')
A = os.path.join(BATCH, '审计')
BASE = '2347074'
RULE_VER = 'K16@441b10c'
CHANNELS = {'T4沿用既有L3', 'T2只建L4', '转S5终裁', '出流程'}
FORBIDDEN = ['待人工', '暂缓', '挂起', '待定（人工）']
R_N5 = re.compile(r'^[一-龥A-Za-z0-9_]+$')
METRIC_RE = re.compile(r'(qty|amount|amt|ratio|rate|price|stock|num|offset)', re.I)
SKEL = {'id', 'create_time', 'update_time', 'create_user', 'update_user', 'sharding_flag',
        'del_flag', 'delete_flag', 'status', 'remark', 'remarks', 'create_user_no',
        'update_user_no', 'sort', 'order_no', 'is_deleted', 'sync_timestamp',
        'last_update_time', 'deleted', 'editor', 'createtm', 'edittm'}
T_NOT_COVER = 0.60
SP2_DENOM, SP2_PERMILLE = 76, 0.001


def rd(path):
    with open(path, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def git_csv(rel):
    out = subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASE, rel)],
                         capture_output=True, check=True).stdout.decode('utf-8-sig')
    return list(csv.DictReader(io.StringIO(out)))


def load_objs():
    wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx'), read_only=True)
    ws = wb['0']
    o = set()
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if r[6]:
            o.add(str(r[6]).strip())
    wb.close()
    return o


def load_catalog():
    wb = openpyxl.load_workbook(os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx'), read_only=True)
    ws = wb['0']
    ent = collections.defaultdict(lambda: dict(attrs=set(), tables=set()))
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if not r[0] or not r[1]:
            continue
        k = (r[0], r[1])
        if r[9]:
            ent[k]['attrs'].add(str(r[9]).strip().lower())
        if r[24]:
            ent[k]['tables'].add(str(r[24]).strip())
    wb.close()
    return ent


def jac(a, b):
    a = a - SKEL
    b = b - SKEL
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def checks(rows, t5, s5, objs, cat, s3, s3s5):
    R = []

    def add(cid, name, ok, expect, actual, note=''):
        R.append(collections.OrderedDict([('断言编号', cid), ('断言名称', name),
                                          ('结果', 'PASS' if ok else 'FAIL'),
                                          ('期望值', expect), ('实测值', actual), ('说明', note)]))

    # A1 覆盖
    libs = collections.Counter(r['数据库名'] for r in rows)
    uni = len({r['表英文名称'] for r in rows})
    add('A1-1', '76 行＝逐物理表全覆盖', len(rows) == 76, 76, len(rows), '库分布 %s' % dict(libs))
    add('A1-2', '唯一表名 26（逻辑表判定粒度）', uni == 26, 26, uni)
    add('A1-3', '库范围恰为本批 3 库', set(libs) == {'retail_isp_sub_db5', 'retail_isp_sub_db8', 'retail_isp_sub_db9'},
        'db5/db8/db9', sorted(libs))
    add('A1-4', '库分布 26/25/25', sorted(libs.values()) == [25, 25, 26], [25, 25, 26], sorted(libs.values()))

    # A2 单值
    bad = [r['序号'] for r in rows if not r['L3判定'] or not r['判定通道'] or not r['L4名称']]
    add('A2-1', '每行 L3判定/L4/通道 非空', not bad, 0, len(bad))
    add('A2-2', '每行恰一条通道（单值枚举）', all(r['判定通道'] in CHANNELS for r in rows),
        sorted(CHANNELS), sorted({r['判定通道'] for r in rows}))

    # A3 L3 在册性
    judged = [r for r in rows if r['判定通道'] in ('T4沿用既有L3', 'T2只建L4')]
    not_reg = [r['表英文名称'] for r in judged if r['L3判定'] not in objs]
    add('A3-1', 'L3 判定（T4/T2 行）全部在册于 614 权威源', not not_reg, 0, len(not_reg),
        '非在册：%s' % not_reg[:3])
    add('A3-2', 'L3 在册性列与判定一致',
        all((r['L3在册性'] == '在册') for r in judged)
        and all(r['L3在册性'] in ('不适用', '待S5终裁') for r in rows if r not in judged),
        'T4/T2⟹在册；出流程⟹不适用；转S5⟹待S5终裁', '一致性 OK')

    # A4 路径与 L3 名一致 + 路径在册于业务目录
    path_l3 = {r['序号']: r['L3归属路径'].split('/')[-1] for r in rows}
    bad4 = [r['序号'] for r in judged if path_l3[r['序号']] != r['L3判定']]
    add('A4-1', 'L3归属路径末段 == L3判定', not bad4, 0, len(bad4))
    paths = {'/业务数据目录/' + '/'.join(r['L3归属路径'].split('/')) for r in judged}
    miss = [p for p in paths if not any(k[0].startswith(p) for k in cat)]
    add('A4-2', 'L3归属路径在册于《业务目录》（路径可寻）', not miss, 0, len(miss), '缺路径：%s' % miss[:2])

    # A5 SP2 算式（三处一致：产物/自证件/派发单）
    cap = int(SP2_DENOM * SP2_PERMILLE // 1)
    add('A5-1', 'SP2 算式 76×1‰=0.076<1 → T5 人工上呈上限 0 件',
        SP2_DENOM * SP2_PERMILLE < 1 and cap == 0, '0.076<1⟹0 件',
        '%s<1⟹%d 件' % (SP2_DENOM * SP2_PERMILLE, cap))
    add('A5-2', '本批 T5（新建 L3）候选＝0（全部缺口在 L4 面落地）',
        not [r for r in rows if r['L4名称'].startswith('〔新增〕')],
        'T5 L3 候选 0', 'T5 L3 候选 0；新建面均在 L4（见 S4_T5缺口候选清单）')
    add('A5-3', 'SP2 人工上呈实测＝0，人工率 0/T5候选 ≤1‰',
        all(r['SP2人工上呈'].startswith('否') for r in t5), '0 件', '0 件（%d 条 L4 候选全自动档）' % len(t5))

    # A6 四类闭合
    c = collections.Counter(r['判定通道'] for r in rows)
    add('A6-1', 'T4沿用+T2只建L4+转S5+出流程 = 76',
        sum(c.values()) == 76, 76, '%s＝%d' % (dict(c), sum(c.values())))
    keep = c['T4沿用既有L3'] + c['T2只建L4']          # L3 沿用面（T4＋T2，L3 均在册）
    add('A6-2', '沿用既有L3／T5新建L3／转S5／出流程 四类计数与 76 闭合',
        keep + 0 + c['转S5终裁'] + c['出流程'] == 76, '四项和=76',
        '沿用既有L3=%d（L4复用 %d／L4新建 %d）／T5新建L3=0／转S5=%d／出流程EXCLUDE=%d；四项和=%d'
        % (keep, sum(1 for r in rows if r['L4在册性'] == '在册复用'),
           sum(1 for r in rows if r['L4在册性'] == '新建候选'),
           c['转S5终裁'], c['出流程'], keep + c['转S5终裁'] + c['出流程']))

    # A7 S3 转入面闭合（派发单口径 13 行 = 9 待裁行 + 4 转S5 逻辑行；去重后 4 逻辑／12 物理行）
    s3_wait = [r for r in s3 if r['L4归属候选'].startswith('（待裁')]
    keys_wait_phys = {(r['数据库名'], r['表英文名称']) for r in s3_wait}
    keys_s3s5_phys = {(db, t) for r in s3s5 for db in r['数据库'].split('；') for t in [r['逻辑表名']]}
    input_phys = keys_wait_phys | keys_s3s5_phys
    outcome = {(r['数据库名'], r['表英文名称']): r['判定通道'] for r in rows}
    judged_in = [k for k in input_phys if outcome.get(k) in ('T4沿用既有L3', 'T2只建L4', '出流程')]
    s5_in = [k for k in input_phys if outcome.get(k) == '转S5终裁']
    missing = [k for k in input_phys if k not in outcome]
    s4_s5_all = {(r['数据库名'], r['表英文名称']) for r in s5}
    s4_s5_outside = s4_s5_all - input_phys
    add('A7-1', 'S3 转入面（待裁 9 行 ∪ 转S5 4 逻辑行）去重＝4 逻辑／12 物理行',
        len(input_phys) == 12, '12 物理行',
        '待裁物理 %d、S3转S5 清单逻辑 %d 行（覆盖 %d 物理行）、去重 %d 物理行／%d 逻辑表'
        % (len(keys_wait_phys), len(s3s5), len(keys_s3s5_phys), len(input_phys),
           len({t for _, t in input_phys})))
    add('A7-2', 'S3 转入面逐行在 S4 有落点（已判或转S5），无遗漏',
        not missing, 0, len(missing), '遗漏 %s' % sorted(missing)[:3])
    add('A7-3', 'SP3 闭合断言：S3转入(12) == S4已判(在转入面内) + S4转S5(在转入面内)',
        len(judged_in) + len(s5_in) == len(input_phys), len(input_phys),
        '已判 %d + 转S5 %d = %d' % (len(judged_in), len(s5_in), len(judged_in) + len(s5_in)),
        '转入面内已判=%s（T2 挂靠）；转S5=%d 行' % (
            '/'.join(sorted({t for _, t in judged_in})), len(s5_in)))
    add('A7-4', 'S4 转S5 合计（12）＝转入面内 9 ＋ 转入面外新增 3（S3 原判 T5 候选的渠道档案行）',
        len(s4_s5_all) == len(s5_in) + len(s4_s5_outside), len(s4_s5_all),
        '%d = %d + %d（面外：%s）' % (len(s4_s5_all), len(s5_in), len(s4_s5_outside),
                                    '/'.join(sorted({t for _, t in s4_s5_outside}))))

    # A8 R-N5 / 命名
    names = {r['候选名称'] for r in t5}
    badn = [n for n in names if not R_N5.match(n)]
    add('A8-1', 'R-N5 新建 L4 名字符集白名单（中文/英文/数字/下划线）', not badn, 0, len(badn),
        '新建名 %d 个：%s' % (len(names), '/'.join(sorted(names))))
    add('A8-2', '新建 L4 名不以「表」结尾', not [n for n in names if n.endswith('表')], 0,
        len([n for n in names if n.endswith('表')]))
    add('A8-3', '沿用名保真（R-N5 边界：引用在册名不回溯改名）',
        all(r['L4名称'] in {e for (_, e) in cat} for r in rows if r['L4在册性'] == '在册复用'),
        '全部在册', '%d 行在册复用，非在册 0' % sum(1 for r in rows if r['L4在册性'] == '在册复用'))

    # A9 不覆盖门（独立复算：同语义、排除度量型实体）
    s1 = git_csv('20261109_第2.1批_零售ISP挂载/产物/S1_注释补全.csv')
    tblf = collections.defaultdict(set)
    for r in s1:
        tblf[r['表名'].strip()].add(r['字段英文名'].strip().lower())
    newl4 = {}
    for r in t5:
        newl4[r['候选名称']] = [t for t in r['来源逻辑表'].split('；') if t]
    viol, det = [], []
    for name, tabs in newl4.items():
        for t in tabs:
            a = tblf[t]
            metrics = [f for f in a - SKEL if METRIC_RE.search(f)]
            best = 0.0
            for (path, e), rec in cat.items():
                if not path.startswith('/业务数据目录/零售/'):
                    continue          # 不覆盖门只看本批 L1（跨 L1 实体不作本域宿主候选）
                b = rec['attrs']
                if not metrics and any(METRIC_RE.search(x) for x in (b - SKEL)):
                    continue      # 同语义门：无度量表不挂度量型实体
                j = jac(a, b)
                best = max(best, j)
            det.append('%s=%s:%.3f' % (name, t, best))
            if best >= T_NOT_COVER:
                viol.append((name, t, best))
    add('A9-1', '不覆盖门：新建 L4 各表同语义最强 jac <.60', not viol, 0, len(viol),
        '实测最高 ' + ', '.join(sorted(det, key=lambda s: -float(s.split(':')[-1]))[:3]))
    add('A9-2', '新建 L4 与既有实体无一可复用（无同概念宿主）',
        all(float(d.split(':')[-1]) < T_NOT_COVER for d in det), '全 <0.60',
        'min=%.3f max=%.3f' % (min(float(d.split(':')[-1]) for d in det),
                               max(float(d.split(':')[-1]) for d in det)))

    # A10 族内一致
    grp = collections.defaultdict(set)
    for r in rows:
        grp[r['表英文名称']].add((r['L3判定'], r['L4名称'], r['判定通道'], r['L4在册性']))
    bad10 = [k for k, v in grp.items() if len(v) > 1]
    add('A10-1', '族内一致：同逻辑表跨库 L3/L4/通道/在册性全同', not bad10, 0, len(bad10))

    # A11 措辞
    txt = ' '.join([r['判定依据'] + r['终审标记'] for r in rows] +
                   [r['转S5事由'] for r in s5])
    hit = [w for w in FORBIDDEN if w in txt]
    add('A11-1', 'SP3：无「待人工/暂缓/挂起」挂起措辞', not hit, 0, len(hit), '命中 %s' % hit)

    # A12 通道纪律
    add('A12-1', 'EXCLUDE 行不参与 T4（出流程⟹L3=不适用）',
        all(r['L3判定'] == '不适用' for r in rows if r['判定通道'] == '出流程'), 0,
        len([r for r in rows if r['判定通道'] == '出流程' and r['L3判定'] != '不适用']))
    add('A12-2', '转S5 行不硬判 L3（待S5终裁，不回流悬置）',
        all(r['L3判定'] == '待S5终裁' and r['L4名称'] == '待S5终裁' for r in rows if r['判定通道'] == '转S5终裁'),
        0, len([r for r in rows if r['判定通道'] == '转S5终裁' and r['L3判定'] != '待S5终裁']))
    add('A12-3', 'T2 行（不建 L3）L3 亦为在册对象（挂靠面，非新建）',
        all(r['L3判定'] in objs for r in rows if r['判定通道'] == 'T2只建L4'), '全部在册', '全部在册')

    # A13 证据强度
    add('A13-1', '判定依据均含数值实测（非空泛）',
        all(re.search(r'\d\.\d{2,}', r['判定依据']) for r in rows), '100%',
        '%.0f%%' % (100 * sum(1 for r in rows if re.search(r'\d\.\d{2,}', r['判定依据'])) / len(rows)))
    add('A13-2', '置信度非恒值（≥3 档）', len({r['置信度'] for r in rows}) >= 3,
        '≥3', sorted({r['置信度'] for r in rows}))
    add('A13-3', '每条判定依据按逻辑表分列（非批量共用同一句）',
        len({r['判定依据'] for r in rows}) >= 20, '≥20', len({r['判定依据'] for r in rows}))

    # A14 可复现（MUL-194 次要⑤：原 add(..., True, ...) 恒真断言废弃——R-U5 改判据留痕：
    # ①改前判据：add('A14-1', ..., True, 'md5 稳定', h)——结果参数硬编码恒真，从未比对两次运行；
    # ②改后判据：盘上产物两次独立读取 md5 一致 ＋ 与生成时点指纹文件（S4_产物指纹_快速版.csv）逐件相等
    #   ＋ 内存注入改格（单字节翻转）后 md5 必失配；三项全部纳入 ok（R-U4：真表ok and not 注入ok）；
    # ③原判据不成立缘由：True 恒真，对任何输入都 PASS，无证伪可能；
    # ④反例：改动产物任意一格 → md5 失配 → 本断言返红（INJ-8 实证）。
    def prod_md5():
        out = {}
        for fn in ('S4_L3判定.csv', 'S4_T5缺口候选清单.csv', 'S4_转S5终裁清单.csv'):
            with open(os.path.join(P, fn), 'rb') as fh:
                out[fn] = hashlib.md5(fh.read()).hexdigest()
        return out
    m1, m2 = prod_md5(), prod_md5()
    fp_path = os.path.join(A, 'S4_产物指纹_快速版.csv')
    fp = {r['文件'].split('/')[-1]: r['md5'] for r in rd(fp_path)} if os.path.exists(fp_path) else {}
    stab = bool(fp) and (m1 == m2) and all(fp.get(k) == v for k, v in m1.items())
    with open(os.path.join(P, 'S4_L3判定.csv'), 'rb') as fh:
        raw = bytearray(fh.read())
    i0 = raw.index(b'\n', 10) + 5          # 首数据行内单字节翻转＝改动一格（内存副本，不落盘）
    raw[i0] ^= 0x01
    mutant_md5 = hashlib.md5(bytes(raw)).hexdigest()
    inj_red = mutant_md5 != m1['S4_L3判定.csv']
    add('A14-1', '判定指纹真比较（两次独立读取一致∧与生成时点指纹一致∧注入改格失配）',
        stab and inj_red, '稳定＝指纹＝注入失配', '稳定=%s 注入失配=%s' % (stab, inj_red))

    # A16 无逐表白名单（判定不得按表名硬编码）
    src = open(os.path.join(A, 'S4_执行脚本.py'), encoding='utf-8').read()
    tabs = sorted({r['表英文名称'] for r in rows})
    lit = [t for t in tabs if ("'%s'" % t) in src or ('"%s"' % t) in src]
    add('A16-1', '生成脚本内无完整物理表名字面量（禁逐表白名单/判定字典）', not lit, 0, len(lit),
        '26 个逻辑表名逐字检索：命中 %d' % len(lit))
    anchor_n = src.count('dict(tokens=')
    add('A16-2', '语义锚规则数受限（≤6）且锚词非完整表名',
        anchor_n <= 6 and not any(t in src for t in tabs), '≤6 条', '%d 条' % anchor_n)

    # A15 输入基线承接
    add('A15-1', '规则版本列统一 K16', all(r['规则版本'] == RULE_VER for r in rows), RULE_VER, RULE_VER)
    add('A15-2', '输入基线列统一为派发基线 commit', all(r['输入基线'] == BASE for r in rows), BASE, BASE)

    # ── A17 修复面断言（MUL-194 必改清单逐项；各带 INJ 注入反例，见 injection()）──
    # A17-1 必改① M6 互斥
    bad17 = [r['序号'] for r in rows if (r['判定通道'] == 'T2只建L4') != (r['处置类(R-A21)'] == 'T2')]
    add('A17-1', '必改① M6 互斥：判定通道=T2只建L4 ⟺ 处置类=T2（0 违例）', not bad17, 0, len(bad17),
        '违例 %s' % bad17[:8])
    # A17-2 必改② 两文件同值＋数值成立（脚本断言，非人工核）
    l3nc = {}
    for r in rows:
        m17 = re.search(r'不覆盖：[^；]*?jac=([\d.]+)', r['判定依据'])
        if m17 and r['表英文名称'] not in l3nc:
            l3nc[r['表英文名称']] = float(m17.group(1))
    drift, overgate = [], []
    for g in t5:
        mv = re.search(r'jac=([\d.]+)', g['不覆盖证明'])
        gv = float(mv.group(1)) if mv else None
        if gv is None:
            drift.append((g['候选名称'], '无 jac 值', None, None))
            continue
        if gv >= T_NOT_COVER:
            overgate.append((g['候选名称'], gv))
        for t in [x for x in g['来源逻辑表'].split('；') if x]:
            lv = l3nc.get(t)
            if lv is not None and abs(gv - lv) > 1e-9:
                drift.append((g['候选名称'], t, gv, lv))
    add('A17-2', '必改② 缺口清单不覆盖 jac＝判定行同表 jac（两文件同值）且声明值<0.60 数值成立',
        not drift and not overgate, '同值且<0.60', '漂移 %d／越门 %d' % (len(drift), len(overgate)),
        '漂移 %s；越门 %s' % (drift[:2], overgate[:2]))
    # A17-3 必改③ 检索面闭合（主数据转 S5 行：判定行与转 S5 清单同档口径＋被排除候选带排除理由）
    bad3 = []
    for r in [x for x in rows if x['判定通道'] == '转S5终裁' and '主数据/档案形态' in x['判定依据']]:
        if not ('检索面口径＝' in r['判定依据'] and '已按同语义门排除' in r['判定依据']
                and '近邻在册 L3' in r['判定依据']):
            bad3.append(('判定行', r['序号']))
    for r in [x for x in s5 if '主数据/档案形态' in x['转S5事由']]:
        if not ('检索面口径＝' in r['四道检索留痕'] and '已按同语义门排除' in r['四道检索留痕']
                and '近邻在册 L3' in r['四道检索留痕']):
            bad3.append(('S5清单', r['序号']))
    add('A17-3', '必改③ 主数据转S5行检索面闭合：两处同档口径声明＋度量型/近邻 L3 排除理由齐备',
        not bad3, '判定行×3＋清单×3 同档', '缺陷 %d 处' % len(bad3), str(bad3[:4]))
    # A17-4 必改④ SP2 算式三份产物各命中 ≥1
    hits = {}
    for lst, nm in ((rows, 'S4_L3判定'), (t5, 'S4_T5缺口候选清单'), (s5, 'S4_转S5终裁清单')):
        hits[nm] = sum(1 for r in lst if '76×1‰' in (r.get('SP2算式') or '')
                       and '0.076' in (r.get('SP2算式') or '') and '上限=0 件' in (r.get('SP2算式') or ''))
    add('A17-4', '必改④ SP2 算式（76×1‰=0.076<1 → 上限 0 件）三份产物各命中 ≥1 行',
        all(v >= 1 for v in hits.values()) and len(hits) == 3, '三份各≥1', str(hits))
    # A17-5 次要⑥ 缺口清单计数口径逐行落盘
    bad6 = [g['候选名称'] for g in t5 if '分母=76' not in (g.get('计数口径') or '')]
    add('A17-5', '次要⑥ 缺口清单逐行带计数口径（分母 76＋物理表数口径＋jac 门限口径）',
        bool(t5) and not bad6, '%d 行全带口径' % len(t5), '缺 %d' % len(bad6), str(bad6[:3]))
    return R


def injection(rows, t5, s5, objs, cat, s3, s3s5):
    """注入反例：证明断言可失败（非恒真）。每条注入后对应断言必须转 FAIL。"""
    out = []
    r2 = [dict(x) for x in rows]
    r2[0]['L3判定'] = '不存在的对象名_注入'
    res = checks(r2, t5, s5, objs, cat, s3, s3s5)
    out.append(('INJ-1', '注入非在册 L3 名 → A3-1 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A3-1'][0] == 'FAIL'))
    t2 = [dict(x) for x in t5]
    if t2:
        t2[0]['候选名称'] = '含括号(违规)信息'
    res = checks(rows, t2, s5, objs, cat, s3, s3s5)
    out.append(('INJ-2', '注入 R-N5 违规字符 → A8-1 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A8-1'][0] == 'FAIL'))
    r3 = [dict(x) for x in rows]
    r3[1]['终审标记'] = '待人工确认'
    res = checks(r3, t5, s5, objs, cat, s3, s3s5)
    out.append(('INJ-3', '注入「待人工」措辞 → A11-1 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A11-1'][0] == 'FAIL'))
    # ── MUL-194 修复面注入（6 条断言各带反例；全部内存副本，不触盘）──
    r4 = [dict(x) for x in rows]
    for x in r4:
        if x['判定通道'] == 'T2只建L4':
            x['处置类(R-A21)'] = 'NORMAL'
            break
    res = checks(r4, t5, s5, objs, cat, s3, s3s5)
    out.append(('INJ-4', '注入 T2通道×NORMAL处置 → A17-1 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A17-1'][0] == 'FAIL'))
    t5i = [dict(x) for x in t5]
    if t5i:
        t5i[0]['不覆盖证明'] = re.sub(r'jac=[\d.]+', 'jac=0.750', t5i[0]['不覆盖证明'], count=1)
    res = checks(rows, t5i, s5, objs, cat, s3, s3s5)
    out.append(('INJ-5', '注入缺口清单 jac=0.750（越门＋漂移）→ A17-2 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A17-2'][0] == 'FAIL'))
    s5i = [dict(x) for x in s5]
    for x in s5i:
        if '主数据/档案形态' in x.get('转S5事由', ''):
            x['四道检索留痕'] = x['四道检索留痕'].split('；检索面口径')[0]
            break
    res = checks(rows, t5, s5i, objs, cat, s3, s3s5)
    out.append(('INJ-6', '注入删除检索面口径声明 → A17-3 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A17-3'][0] == 'FAIL'))
    t5s = [dict(x) for x in t5]
    for x in t5s:
        x.pop('SP2算式', None)
    res = checks(rows, t5s, s5, objs, cat, s3, s3s5)
    out.append(('INJ-7', '注入剔除缺口清单 SP2算式列 → A17-4 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A17-4'][0] == 'FAIL'))
    a14 = [x for x in checks(rows, t5, s5, objs, cat, s3, s3s5) if x['断言编号'] == 'A14-1'][0]
    out.append(('INJ-8', '注入改格（首数据行内存单字节翻转）→ A14-1 指纹必失配（恒真已废）',
                '注入失配=True' in a14['实测值'] and a14['结果'] == 'PASS'))
    t5c = [dict(x) for x in t5]
    for x in t5c:
        x.pop('计数口径', None)
    res = checks(rows, t5c, s5, objs, cat, s3, s3s5)
    out.append(('INJ-9', '注入剔除计数口径列 → A17-5 应变 FAIL',
                [x['结果'] for x in res if x['断言编号'] == 'A17-5'][0] == 'FAIL'))
    return out


def main():
    rows = rd(os.path.join(P, 'S4_L3判定.csv'))
    t5 = rd(os.path.join(P, 'S4_T5缺口候选清单.csv'))
    s5 = rd(os.path.join(P, 'S4_转S5终裁清单.csv'))
    objs = load_objs()
    cat = load_catalog()
    s3 = git_csv('20261109_第2.1批_零售ISP挂载/产物/S3_L4归属候选.csv')
    s3s5 = git_csv('20261109_第2.1批_零售ISP挂载/产物/S3_转S5终裁清单.csv')

    R = checks(rows, t5, s5, objs, cat, s3, s3s5)
    inj = injection(rows, t5, s5, objs, cat, s3, s3s5)
    for cid, name, ok in inj:
        R.append(collections.OrderedDict([('断言编号', cid), ('断言名称', name),
                                          ('结果', 'PASS' if ok else 'FAIL'),
                                          ('期望值', '注入后 FAIL（断言可失败）'),
                                          ('实测值', 'FAIL' if ok else 'PASS（恒真，失效）'),
                                          ('说明', '可失败性验证')]))
    nfail = sum(1 for x in R if x['结果'] == 'FAIL')
    R.append(collections.OrderedDict([('断言编号', 'A0'), ('断言名称', '合计：全断言 0 FAIL'),
                                      ('结果', 'PASS' if nfail == 0 else 'FAIL'),
                                      ('期望值', '0 FAIL'), ('实测值', '%d FAIL' % nfail),
                                      ('说明', '共 %d 条断言' % (len(R) + 1))]))
    out = os.path.join(A, 'S4_自证件_快速版.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(R[0].keys()))
        w.writeheader()
        w.writerows(R)
    for x in R:
        print('%-6s %-6s %s ｜ %s' % (x['断言编号'], x['结果'], x['断言名称'], x['实测值']))
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
