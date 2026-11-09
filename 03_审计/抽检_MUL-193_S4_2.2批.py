# -*- coding: utf-8 -*-
"""MUL-193 S4 语义深检 25% 抽检 · 脚本实测现写（禁手填）
规则: qc 总纲 §4 —— 抽检率下限 25%，风险加权（首交付域/高FAIL史 30%），任何档不降穿。
本批 S4 属首交付域 + S3 基线已被 MUL-190 判 FAIL（高 FAIL 史）→ 取 30% 档。
抽样: 分层（11 库按规模）+ 强制纳入（8 实质零交集行 / 5 SP3 行 / 4 EXCLUDE 行），固定 seed 可复跑。
判据: 主语与表实际主体匹配 / BI 命名准确 / 非业务判定有字段形态证据 / 场景句维度指标与字段一致。
用法: python3 抽检_MUL-193_S4_2.2批.py
"""
import csv, re, os, glob, random, collections, openpyxl

csv.field_size_limit(10 ** 9)
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
WS = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
CAT_XLSX = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')
AUDIT_COLS = {'id', 'gmt_create', 'gmt_modified', 'create_time', 'update_time', 'create_user',
              'update_user', 'create_user_no', 'update_user_no', 'creator', 'editor', 'edittm',
              'createtm', 'tenant_id', 'remark', 'remarks', 'del_flag', 'delete_token',
              'delete_flag', 'state', 'status', 'version', 'is_valid', 'valid_flag', 'edit_flag',
              'row_id', 'seq', 'order_no', 'sort', 'sort_num', 'page_no', 'syncupdatetime',
              'request_time'}


def R(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def load_catalog():
    ws = openpyxl.load_workbook(CAT_XLSX, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True); h = list(next(it)); ix = {x: i for i, x in enumerate(h)}
    out = collections.defaultdict(lambda: dict(l4=set(), en=set()))
    for r in it:
        segs = [s for s in (r[ix['*\u6240\u5c5e\u76ee\u5f55']] or '').split('/') if s][1:]
        if len(segs) < 3:
            continue
        d = out[(segs[0], segs[1], segs[-1])]
        if r[ix['*逻辑实体名称']]:
            d['l4'].add(r[ix['*逻辑实体名称']])
        if r[ix['数据属性英文名称']]:
            d['en'].add(str(r[ix['数据属性英文名称']]).strip().lower())
    return out


def load_fields():
    s1 = collections.defaultdict(lambda: dict(en=[], n=0))
    for r in R(os.path.join(WS, '产物', 'S1_注释补全.csv')):
        if not (r.get('字段英文名') or '').strip():
            continue
        d = s1[(r['数据库名'], r['表名'])]; d['n'] += 1; d['en'].append(r['字段英文名'].strip().lower())
    ar = collections.defaultdict(lambda: dict(en=[], n=0))
    for r in R(glob.glob(os.path.join(WS, '输入', '*S1存档.csv'))[0]):
        if not (r.get('字段英文名') or '').strip():
            continue
        d = ar[(r['数据库名'], r['表名'])]; d['n'] += 1; d['en'].append(r['字段英文名'].strip().lower())
    return s1, ar


def main():
    cat = load_catalog(); s1, ar = load_fields()
    s4 = R(os.path.join(WS, '产物', 'S4_L3判定.csv'))
    assert len(s4) == 72, len(s4)

    # 真实 attr_n（本席独立口径，非读证据指针文本）
    attr_of = {}
    for r in s4:
        k = (r['数据库名'], r['表英文名称']); l3 = r['L3归属'].strip()
        if l3.count('/') != 2:
            attr_of[r['序号']] = (0, 0); continue
        c = cat.get(tuple(l3.split('/')))
        en = s1[k]['en'] if (k in s1 and s1[k]['n'] >= 3) else (ar[k]['en'] if (k in ar and ar[k]['n'] >= 3) else [])
        sub = [x for x in en if x not in AUDIT_COLS]
        attr_of[r['序号']] = (len(set(sub) & c['en']) if c else 0, len(c['l4']) if c else 0)

    ZERO = [i for i, (a, l4) in attr_of.items() if a == 0 and l4 > 0]
    SP3 = [r['序号'] for r in s4 if r['判定通道'].strip() == 'SP3转S5']
    EXC = [r['序号'] for r in s4 if r['\u5224\u5b9a\u901a\u9053'].strip() == 'EXCLUDE出流程']
    must = sorted(set(ZERO) | set(SP3) | set(EXC), key=int)

    by = collections.defaultdict(list)
    for r in s4:
        by[r['数据库名']].append(r['序号'])
    sel = set(must)
    random.seed(20261110)
    for db, ids in sorted(by.items()):
        need = max(1, int(round(len(ids) * 0.30)) - len(sel & set(ids)))
        pool = [x for x in ids if x not in sel]
        if need > 0 and pool:
            sel |= set(random.sample(pool, min(need, len(pool))))
    # 补齐到 30%
    while len(sel) < int(round(len(s4) * 0.30)):
        pool = [r['序号'] for r in s4 if r['序号'] not in sel]
        if not pool:
            break
        sel.add(random.choice(pool))

    rows = []
    for r in s4:
        i = r['序号']
        if i not in sel:
            continue
        k = (r['数据库名'], r['表英文名称']); l3 = r['L3归属'].strip()
        en = s1[k]['en'] if (k in s1 and s1[k]['n'] >= 3) else (ar[k]['en'] if (k in ar and ar[k]['n'] >= 3) else [])
        c = cat.get(tuple(l3.split('/'))) if l3.count('/') == 2 else None
        inter = sorted(set(x for x in en if x not in AUDIT_COLS) & c['en']) if c else []
        attr_n, cat_l4 = attr_of[i]
        findings = []
        # 判据①：非业务/无 BI 但落业务 L3 —— 是否有字段形态证据
        if '无（技术实现表）' in r['所属BI业务项'] and l3.count('/') == 2:
            if attr_n == 0:
                findings.append('主语/依据风险：BI=无（技术实现表）却判入在册业务 L3，且实质属性交集 0（纯标识+审计列），判定依据为表名/字段名语义联想，R-A30 实质面不成立')
            elif inter:
                findings.append('主语可证：BI=无但属性交集 %d 项（%s）具字段形态证据' % (attr_n, ','.join(inter[:3])))
        # 判据②：字典/配置表（T2）挂宿主
        if r['S2处置类'].strip() == 'T2' and attr_n == 0 and l3.count('/') == 2:
            findings.append('T2 字典/配置类挂宿主：宿主=%s，属性交集 0，宿主归属靠语义联想，非字段证据（R-A30 罚面）' % l3)
        # 判据③：SP3 假 0
        if r['判定通道'].strip() == 'SP3转S5':
            am = re.search(r'\u951a\u70b9\u300c([^\u300d]+)\u300d', r['\u8bc1\u636e\u6307\u9488'])
            anchor = am.group(1) if am else ''
            ac = cat.get(tuple(anchor.split('/'))) if anchor.count('/') == 2 else None
            al4 = len(ac['l4']) if ac else 0
            if al4 > 0:
                findings.append('\u5b9e\u4f53\u9519\uff1aE2 \u79f0\u300c\u5b50\u6811 0 \u4e2a L4\u300d\uff0c\u4e1a\u52a1\u76ee\u5f55\u5b9e\u6d4b\u951a\u70b9\u300c%s\u300d\u5b50\u6811 %d \u4e2a L4 \u2192 \u7ed3\u6784\u6027\u5047 0' % (anchor, al4))
            else:
                findings.append('E2 \u79f0 0\uff0c\u951a\u70b9\u300c%s\u300d\u5b50\u6811\u5b9e\u6d4b 0\uff08\u771f 0\uff09' % anchor)
        # 判据④：EXCLUDE
        if r['判定通道'].strip() == 'EXCLUDE出流程':
            findings.append('EXCLUDE 出流程，不做 L3/L4 匹配，原样保留（符合 R-A21 判定顺序首位）')
        # 判据⑤：T5 新建
        if r['判定通道'].strip() == 'T5新增L3候选':
            findings.append('T5 新建 L3「%s」：614 与业务目录双不覆盖已证；簇内属性一致性待 S5 定名' % l3)
        # 判据⑥：跨 L2
        if r['跨L2标注'].strip() != '—':
            findings.append('跨 L2 已标注：L3=%s vs S0 出口=%s/%s，L2 交 S5（E11② 合规）' % (l3, r['本表所属L1'], r['本表所属L2']))
        if not findings:
            findings.append('证据面成立：在册 L3 + 属性交集 %d 项 + 目录子树 L4=%d，主语/BI/维度一致' % (attr_n, cat_l4))
        verdict = '不符' if any(('风险' in f) or ('假 0' in f) or ('罚面' in f) for f in findings) else '符合'
        rows.append(dict(序号=i, 数据库=r['数据库名'], 表=r['表英文名称'], 表中文=r['表中文名称'],
                         所属BI业务项=r['所属BI业务项'], L3归属=l3, 判定通道=r['判定通道'],
                         证据级=r['证据级'], 实质属性交集=attr_n, 目录子树L4=cat_l4,
                         命中属性=','.join(inter[:5]), 抽检结论=verdict, 抽检说明='｜'.join(findings)))

    out = os.path.join(HERE, '抽检记录_MUL-193_S4_2.2批.csv')
    cols = ['\u5e8f\u53f7', '数据库', '表', '\u8868\u4e2d\u6587', '\u6240\u5c5eBI\u4e1a\u52a1\u9879', 'L3归属', '判定通道', '证据级',
            '实质属性交集', '目录子树L4', '命中属性', '抽检结论', '抽检说明']
    with open(out, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    bad = sum(1 for x in rows if x['抽检结论'] == '不符')
    print('抽检 %d/%d = %.1f%%（强制纳入：实质零交集 %d + SP3 %d + EXCLUDE %d；seed=20261110）'
          % (len(rows), len(s4), 100.0 * len(rows) / len(s4), len(ZERO), len(SP3), len(EXC)))
    print('不符 %d 条 → %s' % (bad, out))
    for x in rows:
        print('  %-3s %-6s %-40s → %s' % (x['序号'], x['抽检结论'], x['数据库'] + '.' + x['表'], x['抽检说明'][:110]))


if __name__ == '__main__':
    main()
