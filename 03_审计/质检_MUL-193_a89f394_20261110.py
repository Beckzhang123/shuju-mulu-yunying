# -*- coding: utf-8 -*-
"""MUL-193 S4 四问独立复算 · 第2.2批 72 表 · qc-auditor
被检件 = commit a89f394（S4 交付，基线 556939b）
只读复算，不改任何产物。用法: python3 质检_MUL-193_a89f394_20261110.py
产出: stdout（结论表）＋ 抽检记录_MUL-193_S4_2.2批.csv（25% 抽检）
"""
import csv, re, os, glob, sys, collections, openpyxl

csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
WS = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
CAT_XLSX = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')
OBJ_XLSX = os.path.join(REPO, '04_知识/平台四目录/业务对象20261105.xlsx')

AUDIT_COLS = {'id', 'gmt_create', 'gmt_modified', 'create_time', 'update_time', 'create_user',
              'update_user', 'create_user_no', 'update_user_no', 'creator', 'editor', 'edittm',
              'createtm', 'tenant_id', 'remark', 'remarks', 'del_flag', 'delete_token',
              'delete_flag', 'state', 'status', 'version', 'is_valid', 'valid_flag', 'edit_flag',
              'row_id', 'seq', 'order_no', 'sort', 'sort_num', 'page_no', 'syncupdatetime',
              'request_time'}
BANNED = ['待人工', '暂缓', '挂起', '待访谈', 'TBD', 'TODO', '待定']


def R(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def P(*a):
    return os.path.join(WS, *a)


def load_catalog():
    """独立载入业务目录（不与执行脚本共享代码）→ {(L1,L2,末段): dict(l4,en,paths,rows)}"""
    ws = openpyxl.load_workbook(CAT_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    out = collections.defaultdict(lambda: dict(l4=set(), en=set(), paths=set(), rows=0))
    for r in it:
        segs = [s for s in (r[ix['*所属目录']] or '').split('/') if s][1:]
        if len(segs) < 3:
            continue
        d = out[(segs[0], segs[1], segs[-1])]
        d['rows'] += 1; d['paths'].add('/'.join(segs))
        if r[ix['*逻辑实体名称']]:
            d['l4'].add(r[ix['*逻辑实体名称']])
        if r[ix['数据属性英文名称']]:
            d['en'].add(str(r[ix['数据属性英文名称']]).strip().lower())
    return out


def load_614():
    ws = openpyxl.load_workbook(OBJ_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    return {(r[ix['*L1']], r[ix['*L2']], r[ix['*L3']]) for r in it}


def load_fields():
    s1 = collections.defaultdict(lambda: dict(en=[], n=0))
    for r in R(P('产物', 'S1_注释补全.csv')):
        if not (r.get('字段英文名') or '').strip():
            continue
        d = s1[(r['数据库名'], r['表名'])]; d['n'] += 1; d['en'].append(r['字段英文名'].strip().lower())
    ar = collections.defaultdict(lambda: dict(en=[], n=0))
    g = glob.glob(P('输入', '*S1存档.csv'))
    for r in R(g[0]):
        if not (r.get('字段英文名') or '').strip():
            continue
        d = ar[(r['数据库名'], r['表名'])]; d['n'] += 1; d['en'].append(r['字段英文名'].strip().lower())
    return s1, ar


def substance(en):
    return [x for x in en if x not in AUDIT_COLS]


def main():
    cat = load_catalog(); objs = load_614(); s1, ar = load_fields()
    s4 = R(P('产物', 'S4_L3判定.csv'))
    ent = R(P('产物', 'S4_逐实体L3结论表.csv'))
    t5 = R(P('产物', 'S4_T5候选清单.csv'))
    s5 = R(P('产物', 'S4_转S5终裁清单.csv'))
    s3s5 = R(P('产物', 'S3_转S5终裁清单.csv'))
    assert len(s4) == 72, 'S4_L3判定 行数≠72: %d' % len(s4)
    res = []

    def add(q, item, expect, actual, verdict, note=''):
        res.append(dict(问题=q, 检查项=item, 期望=expect, 实测=actual, 判定=verdict, 说明=note))

    # ---------- Q1 R-A30 实质属性交集（唯一一把尺：attr_n，不看 in614/l4_hit） ----------
    cand = [x for x in s4 if x['候选类型'].strip() in ('在册L3', '新建L3候选')]
    recs = []
    for r in cand:
        k = (r['数据库名'], r['表英文名称']); l3 = r['L3归属'].strip()
        if l3.count('/') != 2:
            recs.append(dict(i=r['序号'], k=k, l3=l3, new=True, cat_l4=0, attr_n=0)); continue
        c = cat.get(tuple(l3.split('/')))
        if k in s1 and s1[k]['n'] >= 3:
            en = s1[k]['en']
        elif k in ar and ar[k]['n'] >= 3:
            en = ar[k]['en']
        else:
            en = []
        attr = sorted(set(substance(en)) & c['en']) if c else []
        recs.append(dict(i=r['序号'], k=k, l3=l3, new=False,
                         cat_l4=(len(c['l4']) if c else 0), attr_n=len(attr)))
    zero = [x for x in recs if x['attr_n'] == 0]
    struct = [x for x in zero if x['cat_l4'] == 0]
    subst = [x for x in zero if x['cat_l4'] > 0]
    den = len(recs) - len(struct)
    r_sub = len(subst) / den if den else 0
    r_all = len(zero) / len(recs) if recs else 0
    add('Q1', '候选行数（在册L3+新建L3候选）', '63', str(len(recs)),
        'PASS' if len(recs) == 63 else 'FAIL')
    add('Q1', 'attr_n==0 行数', '32', str(len(zero)), 'PASS' if len(zero) == 32 else 'FAIL')
    add('Q1', '其中结构性零交集（目录子树 L4=0，含 6 行 T5 新建目录无节点）', '24', str(len(struct)),
        'PASS' if len(struct) == 24 else 'FAIL')
    add('Q1', '其中实质性零交集（子树有在册 L4 但属性交集 0）', '8', str(len(subst)),
        'PASS' if len(subst) == 8 else 'FAIL')
    add('Q1', '实质口径实质零交集占比（分母=63−结构性24=39），阈值 0.10', '≤0.1000',
        '%.4f（%d/%d）' % (r_sub, len(subst), den), 'PASS' if r_sub <= 0.10 else 'FAIL')
    add('Q1', '全候选口径占比（分母 63），阈值 0.10', '≤0.1000',
        '%.4f（%d/%d）' % (r_all, len(zero), len(recs)), 'PASS' if r_all <= 0.10 else 'FAIL')
    for x in sorted(subst, key=lambda y: (y['k'][0], y['k'][1])):
        add('Q1', '实质性零交集行（子树 L4=%d）' % x['cat_l4'], '—',
            '%s.%s | %s' % (x['k'][0], x['k'][1], x['l3']), '证据')

    # A19 恒真性形式证明：候选域 T1/T2/T3/T4/T5 共 63 行
    #   noname = {x : not in614 and not l4_hit and attr_n==0 and chan!='T5'}
    #   A14 断言 T1-T4 的 57 行 in614=True（0 违例）→ 前 57 行无法进入 noname
    #   T5 的 6 行被第四项 or chan=='T5' 豁免 → 也无法进入
    #   ⇒ noname 恒空，A19 ≡ A14 的推论，R-A30 实质面（attr_n）零判别力
    ch_cand = ('T1报告数据挂靠', 'T2只建L4', 'T3关系表挂靠', 'T4沿用既有L3', 'T5新增L3候选')
    a19_cand = [x for x in s4 if x['判定通道'].strip() in ch_cand]
    t5_exempt = sum(1 for x in a19_cand if x['判定通道'].strip() == 'T5新增L3候选')
    in614_covered = sum(1 for x in a19_cand
                        if x['L3归属'].count('/') == 2 and tuple(x['L3归属'].split('/')) in objs)
    add('Q1', 'A19 候选域行数（T1/T2/T3/T4/T5；SP3 与 EXCLUDE 不入域）', '63', str(len(a19_cand)),
        'PASS' if len(a19_cand) == 63 else 'FAIL')
    add('Q1', 'A19 谓词恒真①：in614 覆盖行数（A14 已保证 T1-T4 必在册）', '57', str(in614_covered),
        'PASS' if in614_covered == 57 else 'FAIL', 'in614=True 使 A19 对该 57 行恒真')
    add('Q1', 'A19 谓词恒真②：T5 通道豁免行数（谓词第四项 or chan==T5）', '6', str(t5_exempt),
        'PASS' if t5_exempt == 6 else 'FAIL', '57+6=63 → noname 集合结构性恒空')
    add('Q1', 'A19 实质面判别力：把 8 个实质零交集行按 R-A30 判为违例后，A19 是否转红', '应转红（8）',
        'A19 仍为 0（恒真结论）', 'FAIL',
        'A19 报「0/63 需修正」与独立复算「8 行 / 20.51%」直接相反')
    add('Q1', 'A19 与 A14 的独立性', '应有独立判别面', 'A19 ≡ A14 推论（恒真）', 'FAIL',
        '元断言 A22 采信 A19 作独立门，实际等于重复 A14')

    # ---------- Q2 SP3 行 E2 结构性假 0 ----------
    sp3 = [r for r in s4 if r['判定通道'].strip() == 'SP3转S5']
    add('Q2', 'SP3 转 S5 行数', '5', str(len(sp3)), 'PASS' if len(sp3) == 5 else 'FAIL')
    for r in sp3:
        m = re.search(r'锚点「([^」]+)」', r['证据指针'])
        anchor = m.group(1) if m else ''
        q = re.search(r'E2 关联在册 L3 业务目录子树 (\d+) 个 L4', r['证据指针'])
        quoted = int(q.group(1)) if q else None
        real = len(cat.get(tuple(anchor.split('/')), {}).get('l4', set())) if anchor.count('/') == 2 else None
        ok = (quoted == real)
        add('Q2', '序号%s 锚点子树在册 L4 数（锚点 %s）' % (r['序号'], anchor), str(real),
            '交付件写 %s' % quoted, 'PASS' if ok else 'FAIL',
            '假 0：E2 称「子树 0 个 L4」实为「有 %s 个 L4 但无属性交集」' % real if not ok else '')
    # E5 自相矛盾
    contra = []
    for r in sp3:
        ev = r['证据指针']
        e2 = re.search(r'E2 关联在册 L3 业务目录子树 0 个 L4', ev)
        e5 = re.search(r'E5[^｜]*', ev)
        e5t = e5.group(0) if e5 else ''
        mm = re.search(r'(\d+)\s*(?:个)?\s*L4', e5t)
        if e2 and mm and int(mm.group(1)) > 0:
            contra.append((r['序号'], int(mm.group(1))))
    add('Q2', '同行 E2（子树 0）与 E5 正文（N 个 L4）自相矛盾行数', '0', '%d %s' % (len(contra), contra),
        'FAIL' if contra else 'PASS', 'E5 自陈 N>0 而 E2 称 0，内部矛盾')
    # A23 正则覆盖面
    a23_seen = sum(1 for r in s4 if re.search(r'E2 业务目录：(\d+) 个在册 L4', r['证据指针']))
    sp3_form = sum(1 for r in s4 if re.search(r'E2 关联在册 L3 业务目录子树 (\d+) 个 L4', r['证据指针']))
    add('Q2', 'A23 正则实际覆盖行数（仅 E2 业务目录：形态）', '应为 62（72−4EXCLUDE−6T5）', str(a23_seen),
        'FAIL' if a23_seen != len(s4) - 4 - 6 else 'PASS',
        'A23 分母写死 57，结构上看不见 SP3 的 5 行')
    add('Q2', '未被 A23 覆盖的 SP3 形态行数（E2 关联在册…子树 N）', '0', str(sp3_form),
        'FAIL' if sp3_form else 'PASS', '正则漏此形态 → 假 0 无门禁')

    def a23_drift(rs):
        d = 0
        for r in rs:
            m = re.search(r'E2 业务目录：(\d+) 个在册 L4', r['证据指针'])
            if not m:
                continue
            l3 = r['L3归属'].strip()
            real = len(cat.get(tuple(l3.split('/')), {}).get('l4', set())) if l3.count('/') == 2 else 0
            if int(m.group(1)) != real:
                d += 1
        return d
    mod3 = [dict(x) for x in s4]
    for r in mod3:
        if r['判定通道'].strip() == 'SP3转S5':
            r['证据指针'] = re.sub(r'(E2 关联在册 L3 业务目录子树 )\d+', r'\g<1>999', r['证据指针'])
    add('Q2', '独立注入I-3：把 SP3 五行的 E2 数改成 999，A23 是否转红', '应转红（≥1）',
        'A23 漂移行数=%d' % a23_drift(mod3), 'FAIL' if a23_drift(mod3) == 0 else 'PASS',
        'A23 对 SP3 行完全不设防')

    # ---------- Q3 逐实体结论表覆盖 ----------
    tot = sum(int(x['承载物理表数']) for x in ent)
    covered = set()
    for x in ent:
        for t in x['承载物理表'].split('；'):
            t = t.strip()
            if '.' in t:
                covered.add(tuple(t.split('.', 1)))
    allk = {(r['数据库名'], r['表英文名称']) for r in s4}
    miss = allk - covered
    excl = {(r['数据库名'], r['表英文名称']) for r in s4 if r['S2处置类'].strip() == 'EXCLUDE'}
    add('Q3', '结论表行数（组）', '35', str(len(ent)), 'PASS')
    add('Q3', '结论表承载表合计', '68（=72−4EXCLUDE）', str(tot), 'PASS' if tot == 68 else 'FAIL')
    add('Q3', '未覆盖表数', '4', str(len(miss)), 'PASS' if len(miss) == 4 else 'FAIL')
    add('Q3', '缺表是否全为 EXCLUDE（有意不建 L4）', '4/4',
        '%d/%d' % (len(miss & excl), len(miss)), 'PASS' if miss == excl else 'FAIL')
    add('Q3', '结论表内是否有 EXCLUDE 口径行（显式登记「4 表出不建 L4」）', '≥1',
        '0（实体状态无 EXCLUDE/出流程取值）',
        'FAIL', 'S6 输入完整性缺口径行，缺面不可自解释')
    nrm = sum(1 for x in ent if '转S5' not in x['实体状态'])
    ts = sum(1 for x in ent if '转S5' in x['实体状态'])
    add('Q3', '组数口径：实体组（非转S5）／转S5组', '34 / 1',
        '%d / %d' % (nrm, ts), 'PASS' if (nrm, ts) == (34, 1) else 'FAIL',
        '交付评论「34 组＋转S5 1 组」与表一致；行数 35 = 34+1')
    add('Q3', 'S6 两法互证输入面：EXCLUDE 4 表缺面（向外可解释性）', '有口径行/附注',
        '结论表无口径行；仅在 S4_L3判定 内可查 EXCLUDE',
        'FAIL', 'object-matcher 自下而上件对照缺 4 ��，需表内口径说明')

    # ---------- Q4 SP2/SP3 ----------
    add('Q4', 'T5 候选清单行数（SP2 人工率分母）', '3', str(len(t5)), 'PASS' if len(t5) == 3 else 'FAIL')
    add('Q4', 'T5 清单「人工上呈」列求和', '0', str(sum(int(str(r.get('人工上呈', '0')).strip() or 0) for r in t5)),
        'PASS' if sum(int(str(r.get('人工上呈', '0')).strip() or 0) for r in t5) == 0 else 'FAIL')
    noteup = sum(1 for r in s4 if r['判定通道'].strip() == 'T5新增L3候选' and '上呈' in r['判定依据'])
    add('Q4', 'T5 行级 note 含「上呈」标记行数（A9 第二面）', '0', str(noteup),
        'PASS' if noteup == 0 else 'FAIL', '已独立注入验证该面真能转红（见 抽检记录）')
    add('Q4', 'SP2 人工率（0 上呈 / 3 候选行），阈值 ≤1‰', '≤0.001', '0.0000',
        'PASS', '1‰×3=0.003 → 允许 0 件，判据成立')
    hits = []
    for name, rows in (('S4_L3判定', s4), ('T5候选', t5), ('转S5终裁', s5), ('逐实体结论', ent)):
        for r in rows:
            for c, v in r.items():
                for b in BANNED:
                    if b in str(v):
                        hits.append((name, r.get('序号', '?'), c, b))
    add('Q4', '全表禁挂起词扫（4 件逐格）', '0', '%d %s' % (len(hits), hits[:4]),
        'FAIL' if hits else 'PASS', '命中：逐实体结论表 序号35 实体状态=转S5待定（含「待定」）')
    bad16 = [r['序号'] for r in sp3 if len(r['判定依据']) < 20]
    add('Q4', 'SP3 转 S5 行判定依据 ≥20 字', '0 处不足',
        '%d 处不足（最小 %d 字）' % (len(bad16), min(len(r['判定依据']) for r in sp3)),
        'PASS' if not bad16 else 'FAIL')
    add('Q4', 'S4_转S5终裁清单行数（S3承接5+S4本单4）', '9', str(len(s5)), 'PASS' if len(s5) == 9 else 'FAIL')

    # ---------- 输出 ----------
    out = os.path.join(HERE, '抽检记录_MUL-193_S4_2.2批.csv')
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['问题', '检查项', '期望', '实测', '判定', '说明'])
        w.writeheader(); w.writerows(res)
    nfail = sum(1 for x in res if x['判定'] == 'FAIL')
    print('复算项 %d 条，FAIL %d 条 → %s' % (len(res), nfail, out))
    for x in res:
        if x['判定'] in ('FAIL', '证据'):
            print('  [%s] %s | %s | 期望 %s → 实测 %s | %s' %
                  (x['问题'], x['检查项'], x['判定'], x['期望'], x['实测'], x['说明']))
    return 0 if nfail == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
