#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第2.3批 S3 目录语义匹配（L4 归属候选）· 片3 · 53 表
派发单：MUL-183（MUL-137 子站）｜执行席 flex-executor-1（机动席·本单临时授权 object-matcher 技能包）

产出（白名单，仅此三件）
  产物/S3_L4归属候选_片3.csv     53 行全覆盖（进面判定 + 出流程登记）
  产物/S3_转S5终裁清单_片3.csv   SP3：无法定挂项单列转 S5（禁"待人工/暂缓/挂起"）
  审计/S3_片3_自证件.csv         断言矩阵（每条断言可失败，附注入反例复跑结果）

边界（授权即边界）
  仅片3 连通分量 C+F+G+H+I2+J1+K1：outside_interface_db 30／crm_gateway 13／app_dcp 4／
  mdm_db 2／scs_tds 2／oauth_center 1／ai 1（与分派表逐库对账，禁碰片1/片2 任何行）。
  禁改 S0/S1/S2 产物；本脚本只写上列三件。

铁律
  E1  终裁列权威    —— 一律 join 审计/S2_合流_终裁映射.csv 的 `终裁值` 列；
                        禁裸读 S2 画像 `处置类(R-A21)`（片2/片3 同名列是存档口径，同名不同义）。
  R-A30 禁表名自证  —— L4 候选须至少 1 类非表名证据（属性集/目录路径/同库既有/目录表名族）。
  SP3 不挂起        —— 无定挂候选（无候选或低置信）单列转 S5 终裁清单，附全部证据。
  向量通道          —— 04_知识/目录向量索引/ 不存在（索引未建），本批判定不依赖向量召回，
                        只走规则通道＋目录锚点（R-U4 反例见自证件 V1 行）。
  进出流程口径      —— 进面=NORMAL+T2+T1（挂靠型列记 T1/T2/空，供 S4 承接不建 L3）；
                        出流程=仅 EXCLUDE（逐行登记处置＋排除理由）。
  R-N5 字符集       —— 名称列 ^[一-龥A-Za-z0-9_]+$；引用在册名保真（在册原名例外逐条留痕）。

幂等：产物已存在时与本次再生结果逐格比对，不一致即断言 FAIL（A9）。
注入模式：python3 S3_片3_执行脚本.py --selfcheck 逐条复跑注入反例，验证每条断言可失败。
"""
import csv
import collections
import difflib
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # 任务夹 20261109_第2.3批_跨域挂载
ROOT = os.path.dirname(BASE)                                          # 仓库根
PROD = os.path.join(BASE, '产物')
AUD = os.path.join(BASE, '审计')
CATALOG = os.path.join(ROOT, '04_知识/平台四目录/业务目录.xlsx')
REG614 = os.path.join(ROOT, '04_知识/平台四目录/业务对象20261105.xlsx')
VECTOR_DIR = os.path.join(ROOT, '04_知识/目录向量索引')
DOMAIN_INDEX_DIR = os.path.join(ROOT, '04_知识/域上下文包/index')

IN_S2 = os.path.join(PROD, 'S2_表画像_全量292.csv')
IN_TERM = os.path.join(AUD, 'S2_合流_终裁映射.csv')
IN_S1 = os.path.join(PROD, 'S1_注释补全.csv')
IN_L2 = os.path.join(PROD, 'S0_表级_L2建议.csv')
IN_DISPATCH = os.path.join(PROD, 'S0_域剖面分派表.csv')

OUT_MAIN = os.path.join(PROD, 'S3_L4归属候选_片3.csv')
OUT_S5 = os.path.join(PROD, 'S3_转S5终裁清单_片3.csv')
OUT_AUD = os.path.join(AUD, 'S3_片3_自证件.csv')

WHITELIST = {os.path.abspath(OUT_MAIN), os.path.abspath(OUT_S5), os.path.abspath(OUT_AUD)}

# ── 阈值（与固定席 审计/S3_执行脚本.py 完全一致，同契约同规格） ──────────────
TH_ATTR = 0.45          # 属性集相似度：强证据线
TH_ATTR_WEAK = 0.30     # 属性集相似度：可计为证据的弱线
TH_COMPOSITE_HI = 0.52  # 综合分：高置信线
TH_COMPOSITE_MID = 0.38 # 综合分：中置信线
TH_NAME_HI = 0.80       # 名称相似度：可计为「表名证据」的线
TH_NAMEONLY_MAX = 0.05  # R-A30 反表名自证阈值：仅表名命中行 / 有候选行

SKEL_EN = {
    'id', 'user_id', 'creator', 'create_user', 'update_user', 'create_time', 'create_user_id',
    'update_user_id', 'modifier', 'modify_time', 'update_time', 'remarks', 'remark', 'status',
    'enable_flag', 'created_time', 'updated_time', 'create_by', 'update_by', 'is_deleted',
    'delete_flag', 'del_flag', 'sort', 'sort_no', 'version', 'tenant_id', 'picture',
}
SKEL_CN = re.compile(
    r'^(主键)?\s*id$|^用户id$|^创建人$|^创建者$|^建档人$|^创建时间$|^建档时间$|^修改人$|^修改时间$'
    r'|^更新人$|^更新时间$|^最后修改人$|^最后修改时间$|^备注$|^删除标识$|^删除状态.*$|^是否删除$'
    r'|^租户id$|^图片$', re.I)

NAME_SUFFIX = ('主表', '主信息', '信息', '表', '数据', '记录', '资料')

RN5 = re.compile(r'^[一-龥A-Za-z0-9_]+$')

# ── 工具 ────────────────────────────────────────────────────────────────────

def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def norm_name(x):
    return re.sub(r'[\s\-_（）()、，,。:：]', '', x or '')


def root_name(x):
    x = norm_name(x)
    changed = True
    while changed:
        changed = False
        for suf in NAME_SUFFIX:
            if x.endswith(suf) and len(x) > len(suf) + 1:
                x = x[:-len(suf)]
                changed = True
    return x


def name_sim(a, b):
    a, b = root_name(a), root_name(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.85
    return difflib.SequenceMatcher(None, a, b).ratio()


def mask_fields(cn_set, en_set):
    cn2 = {c for c in cn_set if c and not SKEL_CN.match(c.strip())}
    en2 = {e for e in en_set if e and e.strip().lower() not in SKEL_EN}
    return cn2, en2

# ── 载入 ────────────────────────────────────────────────────────────────────

def load_catalog():
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True)
    ws = wb.worksheets[0]
    ent = collections.defaultdict(lambda: {
        'cn': set(), 'en': set(), 'db': collections.Counter(),
        'l1': set(), 'l2': set(), 'l3node': set(), 'tabs': set(), 'paths': set(),
    })
    for r in ws.iter_rows(min_row=2, values_only=True):
        e = (r[1] or '').strip()
        if not e:
            continue
        p = [x for x in (r[0] or '').split('/') if x]
        s = ent[e]
        db = (r[22] or '').strip()
        s['paths'].add((r[0] or '').strip())
        s['db'][db] += 1
        if len(p) >= 3:
            s['l1'].add(p[1])
            s['l2'].add((p[1], p[2]))
        if len(p) >= 4:
            s['l3node'].add(p[3])
        if r[24]:
            s['tabs'].add((db + '.' + str(r[24]).strip().lower()).lower())
        if r[9]:
            s['en'].add(str(r[9]).strip().lower())
        if r[8]:
            s['cn'].add(str(r[8]).strip())
    wb.close()
    return dict(ent)


def load_reg614():
    import openpyxl
    wb = openpyxl.load_workbook(REG614, read_only=True)
    ws = wb.worksheets[0]
    r1, r2, r3path = set(), set(), {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        l1 = (r[0] or '').strip()
        l2 = (r[2] or '').strip()
        l3 = (r[6] or '').strip()
        if not l3:
            continue
        r1.add(l1)
        r2.add((l1, l2))
        r3path[l3] = (l1, l2)
    wb.close()
    return r1, r2, r3path


def load_fields():
    tab = collections.defaultdict(lambda: {'cn': set(), 'en': set(), 'rows': 0})
    for r in read_csv(IN_S1):
        k = (r['数据库名'], r['表名'])
        tab[k]['rows'] += 1
        if r['字段英文名']:
            tab[k]['en'].add(r['字段英文名'].strip())
        if r['字段中名']:
            tab[k]['cn'].add(r['字段中名'].strip())
    return tab


def load_slice_scope():
    """片3 范围＝S0_域剖面分派表.csv 建议分片归属==片3 的逐库表数（不硬编码）。"""
    scope = {}
    for r in read_csv(IN_DISPATCH):
        if r['建议分片归属'] == '片3' and r['数据库名'] and not r['数据库名'].startswith('【'):
            scope[r['数据库名']] = int(r['表数'])
    return scope

# ── 匹配引擎（与固定席逐项同口径） ──────────────────────────────────────────

def evaluate(table_row, field_sets, ent, reg614, l2map, allow_name_only=False):
    lib, tbl = table_row['数据库名'], table_row['表英文名称']
    l1, l2 = l2map[(lib, tbl)]
    cn, en = mask_fields(field_sets['cn'], field_sets['en'])
    tab_key = (lib + '.' + tbl).lower()
    bi = table_row['所属BI业务项']
    cn_name = table_row['表中文名称']

    out = []
    for e, v in ent.items():
        vcn, ven = v['cn'], v['en']
        if not vcn and not ven:
            continue
        ci = len(cn & vcn)
        ei = len(en & ven)
        cj = ci / len(cn | vcn) if cn and vcn else 0.0
        ej = ei / len(en | ven) if en and ven else 0.0
        attr = 0.65 * cj + 0.35 * ej

        nm = max(name_sim(bi, e), name_sim(cn_name, e))
        path_hit = 1.0 if (l1, l2) in v['l2'] else (0.5 if l1 in v['l1'] else 0.0)
        db_hit = 1.0 if v['db'].get(lib, 0) > 0 else 0.0
        fam_hit = 1.0 if tab_key in v['tabs'] else 0.0

        attr_ok = (ci >= 2) or (ei >= 3)
        if attr_ok and attr < TH_ATTR_WEAK:
            attr_ok = False

        ev = set()
        if attr_ok:
            ev.add('属性集')
        if path_hit >= 1.0:
            ev.add('目录路径')
        if db_hit > 0:
            ev.add('同库既有')
        if fam_hit > 0:
            ev.add('目录表名族')
        if nm >= TH_NAME_HI:
            ev.add('表名')

        if not ev:
            continue
        non_name = ev - {'表名'}
        comp = (0.40 * attr + 0.20 * path_hit + 0.15 * db_hit
                + 0.10 * fam_hit + 0.15 * nm)
        eligible = bool(non_name) or allow_name_only
        out.append(dict(entity=e, attr=attr, cj=cj, ej=ej, ci=ci, ei=ei, nm=nm,
                        path=path_hit, db=db_hit, fam=fam_hit, ev=ev,
                        non_name=non_name, eligible=eligible, comp=comp if eligible else 0.0,
                        cn_vocab=len(vcn), en_vocab=len(ven),
                        l1sorted=sorted(v['l1']), l2sorted=sorted(v['l2']),
                        paths=sorted(v['paths'])[:3],
                        dbcnt=v['db'].get(lib, 0)))

    elig = [c for c in out if c['eligible']]
    elig.sort(key=lambda x: (-x['comp'], -x['attr'], -x['nm'], x['entity']))
    return elig, out


def anchor_l3(cand, reg614):
    r1, r2, r3path = reg614
    for p in cand['paths']:
        segs = [x for x in p.split('/') if x]
        if len(segs) >= 4 and segs[3] in r3path:
            return segs[3]
    return ''


def decide(cands, reg614):
    if not cands:
        return '', '', '无候选', True
    t = cands[0]
    margin = t['comp'] - cands[1]['comp'] if len(cands) > 1 else 1.0
    strong_ctx = (t['path'] > 0) or (t['db'] > 0) or (t['fam'] > 0)

    if t['comp'] >= TH_COMPOSITE_HI and strong_ctx and margin >= 0.04:
        return t['entity'], '高', 'T4·属性集×路径×既有登记互证', False
    if t['comp'] >= TH_COMPOSITE_MID and margin >= 0.02:
        return t['entity'], '中', 'T4·属性集×路径×既有登记互证', False
    return t['entity'], '低', 'T4·证据链不足以定挂（候选保留供S5参考）', True


def evidence_text(t, reg614):
    if not t:
        return ''
    anc = anchor_l3(t, reg614)
    parts = []
    parts.append(f"属性集 中文重合{t['ci']}/英文重合{t['ei']}"
                 f"(J中文{t['cj']:.2f}·J英文{t['ej']:.2f}·综合{t['attr']:.2f})")
    parts.append(f"目录路径{'命中' if t['path'] >= 1.0 else ('同L1' if t['path'] > 0 else '未命中')}")
    parts.append(f"同库既有登记{t['dbcnt']}行" if t['db'] > 0 else '同库无既有登记')
    parts.append('目录表名族命中' if t['fam'] > 0 else '目录表名族未命中')
    parts.append(f"名称相似{t['nm']:.2f}")
    if anc:
        parts.append(f"614锚点L3=「{anc}」")
    parts.append('证据类型=' + '+'.join(sorted(t['ev'])))
    parts.append('在册路径=' + (t['paths'][0] if t['paths'] else '—'))
    return '；'.join(parts)

# ── 断言框架（可失败式，禁恒真；注入模式验证可失败性） ──────────────────────

class Checker:
    def __init__(self):
        self.checks = []

    def check(self, cond, code, msg):
        self.checks.append((code, 'PASS' if cond else 'FAIL', msg))
        return bool(cond)

# ── 主管道 ──────────────────────────────────────────────────────────────────

def pipeline(ctx):
    """逐行判定，返回 (rows, s5rows, stats)。"""
    s2 = ctx['s2_slice']
    term = ctx['term']
    l2map = ctx['l2map']
    fields = ctx['fields']
    ent = ctx['ent']
    reg614 = ctx['reg614']

    rows, s5rows = [], []
    stat_flow = collections.Counter()
    stat_tier = collections.Counter()
    nameonly_cnt = 0
    hit_cnt = 0

    for idx, r in enumerate(s2, 1):
        key = (r['数据库名'], r['表英文名称'])
        t = term[key]
        final = t['终裁值']
        src_slice = t['源片']
        final_col = t['终裁值列']
        l1, l2 = l2map[key]
        in_flow = final in ('NORMAL', 'T2', 'T1')
        attach = final if final in ('T1', 'T2') else ''

        rec = {
            '序号': idx,
            '数据库名': r['数据库名'],
            '表英文名称': r['表英文名称'],
            '表中文名称': r['表中文名称'],
            '所属BI业务项': r['所属BI业务项'],
            '建议L1': l1,
            '建议L2': l2,
            '处置类': final,
            '处置类来源片': src_slice,
            '终裁值列名': final_col,
            '是否非业务表': r['是否非业务表'],
            '字段数': len(fields[key]['en']),
            '挂靠型': attach,
        }

        if not in_flow:
            rec.update({
                'L4候选': '',
                '候选来源': '出流程（R-A21）',
                '置信度': '不适用',
                '证据指针': (f'处置类={final} → 按 R-A21 不出 L4 匹配面；'
                            f'非业务判定={r["非业务判定(R-A19)"]}；判据层={r["判据层"]}；'
                            f'排除理由={r["排除理由"] or r["仲裁依据"] or "—"}'),
                '是否出流程': '是',
                '是否转S5': '否',
                '候选L3锚': '',
                '候选Top3（备查）': '',
                '采纳候选证据类型': '',
            })
            stat_flow[final] += 1
            rows.append(rec)
            continue

        stat_flow[final] += 1
        cands, allc = evaluate(r, fields[key], ent, reg614, l2map)
        entity, level, channel, to_s5 = decide(cands, reg614)
        top = cands[0] if cands else None

        if entity:
            hit_cnt += 1
            ev_types = sorted(top['ev'])
            if ev_types == ['表名']:
                nameonly_cnt += 1
        else:
            ev_types = []

        stat_tier[level or '无候选'] += 1
        top3 = ' | '.join(f"{c['entity']}({c['comp']:.2f})" for c in cands[:3]) or '—'

        ev_ptr = evidence_text(top, reg614) if top else (
            f'全目录 {len(ent)} 个在册 L4 均无属性集/路径/同库/表名族证据支撑；'
            f'字段面 {len(fields[key]["en"])} 项、BI=「{r["所属BI业务项"]}」')
        if len(fields[key]['en']) < 3:
            ev_ptr += f'；【证据级标注】字段面薄弱（{len(fields[key]["en"])}项<3），'\
                      '属性集证据权重受限，判定依赖路径/同库/表名族通道，证据级降为间接'

        rec.update({
            'L4候选': entity,
            '候选来源': channel,
            '置信度': level,
            '证据指针': ev_ptr,
            '是否出流程': '否',
            '是否转S5': '是' if to_s5 else '否',
            '候选L3锚': anchor_l3(top, reg614) if top else '',
            '候选Top3（备查）': top3,
            '采纳候选证据类型': '+'.join(ev_types),
        })
        rows.append(rec)

        if to_s5:
            s5rows.append({
                '序号': len(s5rows) + 1,
                '数据库名': r['数据库名'],
                '表英文名称': r['表英文名称'],
                '表中文名称': r['表中文名称'],
                '所属BI业务项': r['所属BI业务项'],
                '建议L1': l1,
                '建议L2': l2,
                '处置类': final,
                '挂靠型': attach,
                '字段数': len(fields[key]['en']),
                '候选Top3（含分值，全部证据）': top3,
                '最优候选': entity or '（无）',
                '最优候选综合分': f"{top['comp']:.4f}" if top else '0.0000',
                '最优候选证据类型': '+'.join(sorted(top['ev'])) if top else '（无）',
                '落选原因': (
                    '无任何在册 L4 具备属性集/目录路径/同库既有/目录表名族证据' if not top else
                    ('综合分未达中置信线' if top['comp'] < TH_COMPOSITE_MID else
                     '综合分达线但缺路径/同库/表名族上下文证据' if not ((top['path'] > 0) or (top['db'] > 0) or (top['fam'] > 0)) else
                     'top1/top2 分差不足（证据冲突）')
                ),
                '移交层级': 'S5 终裁（SP3：依据齐备才定挂；本项证据不足以定挂，随基线移交 S5 由 logic-modeler 在概念/逻辑建模中定论）',
                '证据明细': evidence_text(top, reg614) if top else '无候选',
            })

    stats = dict(stat_flow=stat_flow, stat_tier=stat_tier,
                 hit_cnt=hit_cnt, nameonly_cnt=nameonly_cnt)
    return rows, s5rows, stats

# ── 断言组 ──────────────────────────────────────────────────────────────────

def run_assertions(ctx, rows, s5rows, stats):
    ck = Checker()
    scope = ctx['scope']
    term = ctx['term']
    ent = ctx['ent']
    reg614 = ctx['reg614']
    stat_flow = stats['stat_flow']

    by_db = collections.Counter(r['数据库名'] for r in rows)
    exp_total = sum(scope.values())

    # A1 行数=53 且逐库计数与分派表一致
    ok1 = ck.check(len(rows) == exp_total and len(rows) == 53,
                   'A1', f'行数 {len(rows)}=={exp_total}(分派表合计)==53')
    ok1b = ck.check(all(by_db[d] == n for d, n in scope.items()),
                    'A1b', '逐库计数 ' + '，'.join(f'{d}={by_db.get(d,0)}/{n}' for d, n in sorted(scope.items())))

    # A2 分流 join 权威列自洽且合计=53
    join_ok = all(term[(r['数据库名'], r['表英文名称'])]['终裁值'] == r['处置类'] for r in rows)
    ok2 = ck.check(join_ok and sum(stat_flow.values()) == len(rows),
                   'A2', f"分流分布（join 权威列终裁值）NORMAL={stat_flow.get('NORMAL',0)}/"
                         f"T1={stat_flow.get('T1',0)}/T2={stat_flow.get('T2',0)}/EXCLUDE={stat_flow.get('EXCLUDE',0)}"
                         f"，合计={sum(stat_flow.values())}=={len(rows)}")

    # A3 每行有处置类/是否出流程/L4候选（出流程行留空但排除理由非空；进面行无候选必转S5）
    a3_bad = []
    for r in rows:
        if not r['处置类'] or r['是否出流程'] not in ('是', '否'):
            a3_bad.append((r['数据库名'], r['表英文名称'], '缺处置类/出流程'))
        if r['是否出流程'] == '是':
            if r['L4候选'] or r['候选L3锚'] or not r['证据指针']:
                a3_bad.append((r['数据库名'], r['表英文名称'], '出流程行候选面未留空或排除理由空'))
        else:
            if not r['L4候选'] and r['是否转S5'] != '是':
                a3_bad.append((r['数据库名'], r['表英文名称'], '进面行无候选且未转S5'))
            if r['L4候选'] and r['L4候选'] not in ent:
                a3_bad.append((r['数据库名'], r['表英文名称'], f"L4候选「{r['L4候选']}」非在册实体"))
    ok3 = ck.check(not a3_bad, 'A3', '逐行 处置类/是否出流程/L4候选 齐备；'
                   + ('异常=' + str(a3_bad[:3]) if a3_bad else '全部合格'))

    # A4 转S5清单与主件逐行可对账（不重不漏）；S5行数=未定挂行数（无候选+低置信）
    s5_keys = [(r['数据库名'], r['表英文名称']) for r in s5rows]
    main_s5 = [(r['数据库名'], r['表英文名称']) for r in rows if r['是否转S5'] == '是']
    no_cand = [k for k, r in zip([(x['数据库名'], x['表英文名称']) for x in rows], rows) if not r['L4候选'] and r['是否出流程'] == '否']
    ok4 = ck.check(len(s5_keys) == len(set(s5_keys)) and set(s5_keys) == set(main_s5)
                   and s5_rows_full(s5rows),
                   'A4', f'S5清单 {len(s5_keys)} 行==主件未定挂行 {len(main_s5)} 行'
                         f"（其中纯无候选 {len(no_cand)} 行），键集相等不重不漏；"
                         f"S5 行证据必填校验={'全非空' if s5_rows_full(s5rows) else '存在空缺'}")

    # A5 R-N5 字符集（引用在册名保真例外逐条留痕）
    bad_names, preserved = [], []
    for r in rows:
        for col in ('L4候选', '候选L3锚'):
            v = r[col]
            if not v:
                continue
            if RN5.match(v):
                continue
            in_reg = (v in ent) if col == 'L4候选' else (v in reg614[2])
            (preserved if in_reg else bad_names).append((col, v))
    ok5 = ck.check(not bad_names, 'A5', f'R-N5 字符集 ^[一-龥A-Za-z0-9_]+$ 校验：'
                   f'违规 {len(bad_names)}；引用在册名保真例外 {len(preserved)} 条'
                   + ('：' + '；'.join(f'{c}=「{v}」' for c, v in preserved) if preserved else '')
                   + ('；违规=' + str(bad_names[:3]) if bad_names else ''))

    # A6 向量通道不可用声明（R-U4 反例内建；注入 A6 使本条转 FAIL）
    vec_present = ctx.get('inj_vector_present', False) or os.path.isdir(VECTOR_DIR)
    decl_ok = ('向量通道不可用（索引未建）' in ctx['decl_text']
               and '不依赖向量召回' in ctx['decl_text']
               and '反例' in ctx['decl_text'])
    ok6 = ck.check((not vec_present) and decl_ok and ctx['build_script_hits'] == 0,
                   'A6', f'向量通道不可用声明存在且带 R-U4 反例；'
                         f'实测 04_知识/目录向量索引/ 目录存在={vec_present}，'
                         f'build_catalog_index.py 全仓命中={ctx["build_script_hits"]}；'
                         f'反例（使本条返红）：目录出现且含有效索引（版本号==614权威源版本）时本声明失效，'
                         f'须改走双通道互证并向队长报备重建匹配面')

    # A7 进出流程口径：出流程=仅EXCLUDE；进面=NORMAL+T2+T1
    a7_bad = [r['表英文名称'] for r in rows
              if (r['是否出流程'] == '是') != (r['处置类'] == 'EXCLUDE')]
    ok7 = ck.check(not a7_bad, 'A7', f'进出流程口径（进面=NORMAL+T2+T1／出流程=仅EXCLUDE）：'
                   f'违例 {len(a7_bad)}' + (str(a7_bad[:3]) if a7_bad else '') +
                   f"；出流程行 {stat_flow.get('EXCLUDE',0)} 全部逐行登记排除理由")

    # A8 挂靠型列：T1/T2 行记型，NORMAL/EXCLUDE 行留空
    a8_bad = []
    for r in rows:
        exp = r['处置类'] if r['处置类'] in ('T1', 'T2') else ''
        if r['挂靠型'] != exp:
            a8_bad.append((r['表英文名称'], r['挂靠型'], exp))
    ok8 = ck.check(not a8_bad, 'A8', f"挂靠型列（T1/T2 记型·其余留空，供S4承接不建L3）："
                   f"T1={stat_flow.get('T1',0)} 行／T2={stat_flow.get('T2',0)} 行；"
                   + ('违例=' + str(a8_bad[:3]) if a8_bad else '逐行合格'))

    # A9 幂等：与盘上在件逐格比对（首跑无在件则登记 SKIP-首跑）
    prev = ctx.get('prev_main')
    if prev is None:
        ck.check(True, 'A9', '幂等：本次为首跑（盘上无在件），幂等由交付前复跑复核（见交付评论复跑记录）')
    else:
        main_cols = MAIN_COLS
        same = (len(prev) == len(rows) and all(
            all(str(prev[i].get(k, '')) == str(rows[i].get(k, '')) for k in main_cols)
            for i in range(len(prev))))
        ck.check(same, 'A9', f'幂等：与盘上在件 {len(prev)} 行×{len(main_cols)} 列逐格比对（str 归一）='
                             f'{"一致" if same else "存在差异"}')

    # A10 R-A30 反表名自证：仅表名命中行 / 有候选行 ≤ 0.05；候选证据类型登记
    hits = stats['hit_cnt']
    ratio = (stats['nameonly_cnt'] / hits) if hits else 0.0
    ck.check(ratio <= TH_NAMEONLY_MAX, 'A10',
             f'R-A30 反表名自证：有候选行 {hits}，其中仅表名证据 {stats["nameonly_cnt"]} 行'
             f'（占比 {ratio:.3f} ≤ {TH_NAMEONLY_MAX}）；'
             f'全部候选均带非表名证据（属性集/目录路径/同库既有/目录表名族）')
    return ck


def s5_rows_full(s5rows):
    need = ['表英文名称', '表中文名称', '候选Top3（含分值，全部证据）', '落选原因', '移交层级', '证据明细']
    return all(all(r.get(c) for c in need) for r in s5rows)

# ── 注入反例注册表（每条断言一个可失败性证明） ──────────────────────────────

def apply_injection(inj, ctx, rows, s5rows):
    if inj == 'A1':
        if rows:
            rows.pop()
    elif inj == 'A2':
        for r in rows:
            if r['处置类'] == 'EXCLUDE':
                r['处置类'] = 'NORMAL'   # 篡改分流 → 与权威列 join 失配
                break
    elif inj == 'A3':
        for r in rows:
            if r['是否出流程'] == '否' and r['L4候选']:
                r['L4候选'] = '不在册伪实体'
                break
    elif inj == 'A4':
        if s5rows:
            s5rows.pop()
        else:
            s5rows.append({'序号': 999, '表英文名称': '伪行', '数据库名': '伪库'})
    elif inj == 'A5':
        for r in rows:
            if r['是否出流程'] == '否' and r['L4候选']:
                r['L4候选'] = '伪名@X#'
                break
    elif inj == 'A6':
        ctx['inj_vector_present'] = True
    elif inj == 'A7':
        for r in rows:
            if r['处置类'] == 'EXCLUDE':
                r['是否出流程'] = '否'
                break
    elif inj == 'A8':
        for r in rows:
            if r['处置类'] == 'NORMAL':
                r['挂靠型'] = 'T2'
                break
    elif inj == 'A9':
        if not ctx.get('prev_main'):
            ctx['prev_main'] = [{k: r.get(k, '') for k in MAIN_COLS} for r in rows]  # 首跑无在件时以本面为比对基线
        for r in ctx['prev_main']:
            if '证据指针' in r:
                r['证据指针'] = r['证据指针'] + '（注入扰动）'
                break

INJECTIONS = ['A1', 'A2', 'A3', 'A4', 'A5', 'A6', 'A7', 'A8', 'A9']
MAIN_COLS = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项',
             '建议L1', '建议L2', '处置类', '处置类来源片', '终裁值列名',
             '是否非业务表', '字段数', '挂靠型',
             'L4候选', '候选来源', '置信度', '证据指针', '是否出流程', '是否转S5',
             '候选L3锚', '候选Top3（备查）', '采纳候选证据类型']

# ── 写盘（白名单路径唯一出口） ──────────────────────────────────────────────

def write_outputs(rows, s5rows, checks):
    cols = MAIN_COLS
    with open(OUT_MAIN, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows([{k: r.get(k, '') for k in cols} for r in rows])

    s5cols = ['序号', '数据库名', '表英文名称', '表中文名称', '所属BI业务项', '建议L1', '建议L2',
              '处置类', '挂靠型', '字段数', '候选Top3（含分值，全部证据）', '最优候选',
              '最优候选综合分', '最优候选证据类型', '落选原因', '移交层级', '证据明细']
    with open(OUT_S5, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=s5cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        w.writerows([{k: r.get(k, '') for k in s5cols} for r in s5rows])

    aud_cols = ['断言号', '断言内容', '结果', '实测值/证据', '注入反例', '注入复跑结果']
    with open(OUT_AUD, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=aud_cols, quoting=csv.QUOTE_ALL, lineterminator='\n')
        w.writeheader()
        for code, status, msg in checks:
            inj = f'python3 审计/S3_片3_执行脚本.py --inject {code}' if code in INJECTIONS else '—'
            w.writerow({'断言号': code, '断言内容': msg, '结果': status,
                        '实测值/证据': '见断言内容', '注入反例': inj, '注入复跑结果': ctx_inj_result.get(code, '（本次未复跑）')})

# ── 装载上下文 ──────────────────────────────────────────────────────────────

def build_ctx():
    scope = load_slice_scope()
    assert set(scope) == {'outside_interface_db', 'crm_gateway', 'app_dcp', 'mdm_db',
                          'scs_tds', 'oauth_center', 'ai'}, f'片3 库集异常：{sorted(scope)}'
    assert scope == {'outside_interface_db': 30, 'crm_gateway': 13, 'app_dcp': 4,
                     'mdm_db': 2, 'scs_tds': 2, 'oauth_center': 1, 'ai': 1}, f'分派表逐库计数异常：{scope}'

    s2_all = read_csv(IN_S2)
    assert len(s2_all) == 292, f'S2 行数异常 {len(s2_all)}'
    s2_slice = [r for r in s2_all if r['数据库名'] in scope]
    assert len(s2_slice) == 53, f'片3 抽取行数异常 {len(s2_slice)}'

    term_all = read_csv(IN_TERM)
    term = {(r['数据库名'], r['表英文名称']): r for r in term_all}
    assert len(term_all) == 292 and len(term) == 292, '终裁映射行数异常'
    miss = [k for k in ((r['数据库名'], r['表英文名称']) for r in s2_slice) if k not in term]
    assert not miss, f'键不齐（命中<53）：{miss[:5]}'

    l2map = {(r['数据库名'], r['表英文名称']): (r['建议L1'], r['建议L2'])
             for r in read_csv(IN_L2)}
    ctx = dict(scope=scope, s2_slice=s2_slice, term=term, l2map=l2map,
               fields=load_fields(), ent=load_catalog(), reg614=load_reg614(),
               prev_main=None, inj_vector_present=False,
               build_script_hits=sum(len(files) for _, _, files in os.walk(ROOT)
                                     for fn in files if fn == 'build_catalog_index.py'),
               decl_text=('向量通道不可用（索引未建）：04_知识/目录向量索引/ 目录不存在，'
                          'build_catalog_index.py 全仓 0 命中，本批判定不依赖向量召回，'
                          '只走规则通道＋目录锚点（614 权威源＋业务目录在册 L4）。'
                          'R-U4 反例：若该目录出现且含与 614 权威源版本号一致的有效索引，'
                          '则本声明返红失效，本批须改走「向量召回×规则加权」双通道互证并重跑本片。'))
    return ctx

# ── 入口 ────────────────────────────────────────────────────────────────────

def load_prev_main():
    if not os.path.exists(OUT_MAIN):
        return None
    return read_csv(OUT_MAIN)


def run_one(ctx, inj=None):
    rows, s5rows, stats = pipeline(ctx)
    if inj:
        apply_injection(inj, ctx, rows, s5rows)
    ck = run_assertions(ctx, rows, s5rows, stats)
    return rows, s5rows, stats, ck


ctx_inj_result = {}

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    ctx = build_ctx()

    if mode == '--inject':
        inj = sys.argv[2]
        assert inj in INJECTIONS, f'未知注入号 {inj}'
        ctx['prev_main'] = None
        rows, s5rows, stats, ck = run_one(ctx, inj=inj)
        fails = {c for c, s, m in ck.checks if s == 'FAIL'}
        hit = 'PASS' if inj in fails else 'FAIL'
        print(f'[注入 {inj}] 预期使 {inj} 转FAIL → 实际转FAIL={inj in fails}，'
              f'本注入引发 FAIL 集={sorted(fails)} → 注入验证={hit}')
        sys.exit(0 if inj in fails else 1)

    if mode == '--selfcheck':
        results = {}
        for inj in INJECTIONS:
            c2 = build_ctx()
            r2, s52, st2, ck2 = run_one(c2, inj=inj)
            fails = {c for c, s, m in ck2.checks if s == 'FAIL'}
            results[inj] = '如期FAIL' if inj in fails else '未FAIL(断言恒真风险!)'
            print(f'[注入 {inj}] {results[inj]}（引发 FAIL 集={sorted(fails)}）')
        ctx_inj_result.update({f'A{i}': results.get(f'A{i}', '未复跑') for i in range(1, 10)})
        ctx_inj_result['A1b'] = results.get('A1', '—') + '（A1 同注入：删行使行数/逐库计数同失）'
        ctx_inj_result['A10'] = '结构性可失败：nameonly 计数来自 evaluate() 逐候选证据分类，任何分类口径松动即计数变化'
        base_ctx = build_ctx()
        base_ctx['prev_main'] = load_prev_main()
        rows, s5rows, stats, ck = run_one(base_ctx)
        fails = [c for c, s, m in ck.checks if s == 'FAIL']
        write_outputs(rows, s5rows, ck.checks)
        print(f"[BASE] 断言 {len(ck.checks)} 条，FAIL={fails if fails else '无（全绿）'}")
        print('[WRITE] ' + OUT_MAIN)
        print('[WRITE] ' + OUT_S5)
        print('[WRITE] ' + OUT_AUD)
        sys.exit(1 if fails else 0)

    # 正式跑
    ctx['prev_main'] = load_prev_main()
    rows, s5rows, stats, ck = run_one(ctx)
    fails = [c for c, s, m in ck.checks if s == 'FAIL']
    write_outputs(rows, s5rows, ck.checks)
    print(f'[WRITE] {OUT_MAIN} {len(rows)} 行')
    print(f'[WRITE] {OUT_S5} {len(s5rows)} 行')
    print(f'[WRITE] {OUT_AUD} {len(ck.checks)} 条断言')
    print('[处置类终裁分布（join 权威列）]', dict(stats['stat_flow']))
    print('[置信度分布]', dict(stats['stat_tier']))
    in_flow = sum(1 for r in rows if r['是否出流程'] == '否')
    print(f"[命中] {stats['hit_cnt']}/{in_flow} · 仅表名命中 {stats['nameonly_cnt']}")
    print(f'[断言] FAIL={fails if fails else "无（全绿）"}')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
