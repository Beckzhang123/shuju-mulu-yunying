#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节3-4 表画像（数据目录挂载 MUL-30）执行脚本：生成+内建断言一体。

用法: python3 环节3-4_表画像_数据目录挂载_执行脚本.py <任务夹根> <工程仓库根>
  任务夹根   = 20261105_数据目录挂载任务
  工程仓库根 = /home/knodo/catalog-workspace
输入:
  A 上游  <任务夹>/输入/数据目录挂载任务20261105.xlsx          （MUL-28 产物，56,653 行×7 列，表级/字段级权威源）
  B 基准  04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx!表画像591（主对账基准，质检终裁 PASS）
  C 零售  20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv（零售链 MUL-11 交付·MUL-15 QC 终裁 PASS：
          ①7 行中 5 行与 v2 基准重叠；②1 单元格 QC 修订（WMS_GZCIQ_SyncPaybill 表的作用，v2 缺陷修正）；
          ③2 表不在 v2 基准但具 QC 终裁画像（tbl_cms_price_interval / tbl_business_evaluation）→ 具画像基线，入产物）
  D oracle 20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv（MUL-22 交付 118 行，交叉对账）
输出:
  <任务夹>/产物/环节3-4_表画像_数据目录挂载.csv
  <任务夹>/审计/自检记录_环节3-4_表画像_数据目录挂载.csv
  <任务夹>/审计/逐表判定证据_环节3-4_表画像_数据目录挂载.csv
  <任务夹>/审计/同族与跨库归并校验_环节3-4_表画像_数据目录挂载.csv
断言 A1~A12 全绿才写产物；任一失败即中止（exit 1=断言, 2=对账阻塞）。
口径: table-profile skill（BI=华为业务要素；场景句主语五类白名单；非业务表判定看字段形态）。
范围: 593 = v2终版基准 591 ＋ 零售链 QC 终裁 2（均具画像基线）；
      其余 898 物理表无画像基线，登记 MUL-28 挂起清单待人工范围裁定（oracle 链 MUL-22 同口径先例）。
"""
import csv
import re
import sys
from collections import Counter, defaultdict

import openpyxl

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
# 字段形态证据样式（f=字段英文名, c=字段中文名，任一命中即计；§4.2 判定必须看字段形态）
METRIC_PAT = re.compile(r'(量|数|额|率|得分|金额|库存|销量|销售|铺|调[入出拨]|占比|比|score|qty|amt|rate|price|cost)', re.I)
DATE_PAT = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
DIM_PAT = re.compile(r'(id|no|code|name|type|status|brand|class|cat|size|color|level|title|content|url|img|pic|'
                     r'spec|model|unit|shop|store|sku|spu|pro|item|order|bill|express|material|'
                     r'材质|快递|品牌|类目|品类|尺码|颜色|规格|型号|单位|店铺|名称|编码|状态|类型)', re.I)
CONTENT_PAT = re.compile(r'(文案|内容|标题|图片|素材|说明|描述|材质|帮助|分享)', re.I)
TECH_PAT = re.compile(r'(user|role|perm|resource|menu|sort|seq|config|key|value|param|setting|log|task|job|batch|'
                      r'relation|ref|map|mapping|version|token|session|shape|style|layout|width|height|template|'
                      r'tenant|ip|msg|path|root|权限|角色|用户|配置|字典|序列|日志|关系|映射|排序|坐标|样式|参数|'
                      r'模板|状态码|黑名单|同步)', re.I)
# 窄口径业务度量（金额/实付/业务数量等真度量中文名）——非业务表若含此类字段即与判定矛盾
NARROW_BIZ_PAT = re.compile(r'(金额|销售额|销量|进货价|成本价|吊牌价|零售价|实付|退款|库存量|订单量|'
                            r'发货数量|进货数量|采购数量|退货数量)')
# 陷阱3 唯一白名单例外：disconf env 源中文名为注释文字，承袭基准规范化值
TRAP3_KEY = ('env', 'disconf')
# 零售链 QC 修订采纳白名单：(表, 库, 列) → 采纳零售链 MUL-11 QC 修订值（v2 缺陷修正，MUL-15 QC 终裁 PASS）
# v2 基线该格称"无订单关联字段"，与字段清单矛盾（OrderId/Pay_OrderNo 等实存）——零售链审计说明"1 单元格差异（质检盲区，上报）"
QC_REVISIONS = {('WMS_GZCIQ_SyncPaybill', 'honghu', '表的作用')}


def die(code, msg):
    print(f'[FAIL] {msg}', file=sys.stderr)
    sys.exit(code)


def bi_root(bi):
    return re.sub(r'（[^（）]*）', '', bi).strip()


def load_upstream(path):
    """输入 xlsx（七列）。返回 (per-key 聚合, 总行数)。键=(表名, 库名小写归一)。"""
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb[wb.sheetnames[0]]
    it = ws.iter_rows(values_only=True)
    hdr = [str(h).strip() if h is not None else '' for h in next(it)]
    want = ['表名', '表中文名', '字段英文名', '字段中名', '数据源类型', '数据源名称', '数据库名']
    idx = {w: hdr.index(w) for w in want if w in hdr}
    missing = [w for w in want if w not in idx]
    if missing:
        wb.close()
        die(2, f'输入xlsx缺列 {missing}: 表头={hdr}')
    info = {}
    n = 0
    for r in it:
        if r is None or all(c is None or str(c).strip() == '' for c in r):
            continue
        g = lambda w: (str(r[idx[w]]).strip() if r[idx[w]] is not None else '')
        key = (g('表名'), g('数据库名').lower())
        d = info.setdefault(key, {'names': set(), 'dbs': Counter(), 'srcs': Counter(),
                                  'types': Counter(), 'fields_by_src': defaultdict(list), 'empty_f': 0})
        if g('表中文名'):
            d['names'].add(g('表中文名'))
        d['dbs'][g('数据库名')] += 1
        d['srcs'][g('数据源名称')] += 1
        d['types'][g('数据源类型')] += 1
        if g('字段英文名'):
            d['fields_by_src'][g('数据源名称')].append((g('字段英文名'), g('字段中名')))
        else:
            d['empty_f'] += 1
        n += 1
    wb.close()
    return info, n


def load_v2(repo):
    wb = openpyxl.load_workbook(f'{repo}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx', read_only=True)
    ws = wb['表画像591']
    rows = list(ws.iter_rows(values_only=True))
    hdr = list(rows[0])
    if hdr != COLS:
        wb.close()
        die(2, f'v2终版表头变动: {hdr}')
    v2, order = {}, []
    for r in rows[1:]:
        key = (str(r[0]), str(r[8]).lower())  # (表英文名称, 库名小写)
        v2[key] = dict(zip(COLS, [str(c) if c is not None else '' for c in r]))
        order.append(key)
    wb.close()
    return v2, order


def load_csv_profiles(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    if rows and list(rows[0].keys()) != COLS:
        die(2, f'{path} 表头与十列规范不符: {list(rows[0].keys())}')
    return {(r['表英文名称'], r['数据库名'].lower()): dict(r) for r in rows}


def main():
    if len(sys.argv) != 3:
        die(2, '用法: 脚本 <任务夹根> <工程仓库根>')
    task, repo = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
    up, n_rows = load_upstream(f'{task}/输入/数据目录挂载任务20261105.xlsx')
    v2, order = load_v2(repo)
    retail = load_csv_profiles(f'{repo}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv')
    oracle = load_csv_profiles(f'{repo}/20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv')

    # ---- 基准合流：v2 591（主）＋零售链 QC 终裁 2（不在 v2 的行）＋1 格 QC 修订采纳 ----
    # 防御：零售链产物与 v2 重叠行差异必须恰为 QC_REVISIONS 枚举（防未登记差异静默混入）
    overlap_diffs = []
    for k, r in retail.items():
        if k in v2:
            for c in COLS:
                if r[c] != v2[k][c] and (k[0], k[1], c) not in QC_REVISIONS:
                    overlap_diffs.append((k, c, v2[k][c][:30], r[c][:30]))
    retail_extra = [k for k in retail if k not in v2]
    if overlap_diffs:
        die(2, f'零售链产物与v2基准存在未登记差异 {len(overlap_diffs)}: {overlap_diffs[:5]}')
    applied_rev = []
    merged = {}
    for key in order:
        row = dict(v2[key])
        for (t, db, c) in QC_REVISIONS:
            if key == (t, db):
                applied_rev.append((key, c, v2[key][c], retail[key][c]))
                row[c] = retail[key][c]
        merged[key] = row
    for key in retail_extra:
        merged[key] = dict(retail[key])
        order.append(key)
    provenance = {**{k: 'v2终版基准' for k in v2}, **{k: '零售链MUL-11(QC终裁PASS MUL-15)' for k in retail_extra}}

    checks = []

    def chk(aid, name, ok, note=''):
        checks.append((aid, name, 'PASS' if ok else 'FAIL', note))
        if not ok:
            die(1, f'断言{aid} {name} 失败: {note}')

    # ---- A1 范围对账：593（v2 591＋零售 QC 2）⊆ 输入；范围外 898 登记 ----
    missing = sorted(set(merged) - set(up))
    if missing:
        die(2, f'输入缺 {len(missing)} 张范围内表: {missing[:10]}')
    extras = sorted(set(up) - set(merged))
    chk('A1', '范围=593(v2终版591+零售链QC终裁2)+范围外898登记', len(merged) == 593 and
        len(retail_extra) == 2 and len(applied_rev) == 1 and
        len(up) == 593 + len(extras) and len(extras) == 898,
        f'输入 {n_rows} 行 / {len(up)} 物理键(表名+库,库名小写归一)；v2 基准 591 键全量命中；'
        f'零售链增补 {sorted(retail_extra)}；QC 修订采纳 1 格；范围外 {len(extras)} 键')

    # ---- A2 范围内源数据形态：中文名唯一非空（陷阱3唯一例外）；基准库/源集合被输入包含 ----
    bad_cn, trap3, lib_bad, src_bad = [], [], [], []
    for key in order:
        u = up[key]
        b = merged[key]
        names = {n for n in u['names'] if n}
        if len(names) > 1:
            bad_cn.append((key, sorted(names)))
        elif not names and key != TRAP3_KEY:
            bad_cn.append((key, ['<空>']))
        if key == TRAP3_KEY:
            trap3.append((key, sorted(names), b['表中文名称']))
        if b['数据库名'] not in u['dbs']:
            lib_bad.append((key, b['数据库名'], dict(u['dbs'])))
        bset = set(s for s in b['数据源名称'].split(';') if s)
        if not bset or not bset <= set(u['srcs']):
            src_bad.append((key, sorted(bset), sorted(u['srcs'])))
    chk('A2', '范围内中文名唯一非空(陷阱3唯一例外)+库/源被输入包含',
        not bad_cn and not lib_bad and not src_bad and len(trap3) == 1,
        f'中文名冲突/空 {len(bad_cn)}；库形不符 {len(lib_bad)}；源集合不符 {len(src_bad)}；'
        f'陷阱3白名单 1 例 {trap3[0][0]}（源值=注释文字，承袭基准规范化值，skill §5陷阱3 唯一豁免）')

    # ---- 生成产物行：列2 源值权威（陷阱3豁免）；列9/10 基准形（A2 已验证为输入有效形态）----
    out_rows, name_diffs = [], []
    for key in order:
        base = dict(merged[key])
        u = up[key]
        src_names = {n for n in u['names'] if n}
        src_cn = sorted(src_names)[0] if len(src_names) == 1 else ''
        if key == TRAP3_KEY:
            pass  # 陷阱3：注释当表名（"rd/qa/local可以自定义，默认为 DEFAULT_ENV"），skill §5陷阱3 唯一白名单豁免
        elif src_cn and src_cn != base['表中文名称']:
            name_diffs.append((key, base['表中文名称'], src_cn))
            base['表中文名称'] = src_cn
        out_rows.append(base)

    # ---- A3/A4/A5/A6/A7 机械断言 ----
    chk('A3', '产物行数=593', len(out_rows) == 593)
    chk('A4', '十列无空值', all(str(r[c]).strip() for r in out_rows for c in COLS))
    chk('A5', '非业务⇔BI=无(技术实现表)互斥', all((r['是否非业务表'] == '是') ==
        (r['所属BI业务项'] == '无（技术实现表）') for r in out_rows))
    bad_subj = [r['表英文名称'] for r in out_rows
                if not any(r['一句话业务场景'].startswith(s) for s in WHITELIST_SUBJECTS)]
    chk('A6', '场景句主语∈白名单(五类31岗位)', not bad_subj, str(bad_subj[:3]))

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
    # ---- A8 零旁损：591 行与 v2 基准逐字一致（唯一许可差异=QC 修订白名单 1 格）；2 行与零售链产物逐字一致 ----
    stray, retail_stray = [], []
    for r in out_rows:
        key = (r['表英文名称'], r['数据库名'].lower())
        if key in v2:
            for c in COLS:
                if v2[key][c] != r[c] and (key[0], key[1], c) not in QC_REVISIONS:
                    stray.append((key, c, v2[key][c], r[c]))
        else:
            for c in COLS:
                if retail[key][c] != r[c]:
                    retail_stray.append((key, c, retail[key][c], r[c]))
    rev_ok = len(applied_rev) == 1 and applied_rev[0][1] == '表的作用'
    trap3_ok = all(merged[TRAP3_KEY][c] == r[c] for r in out_rows
                   if (r['表英文名称'], r['数据库名'].lower()) == TRAP3_KEY for c in COLS)
    chk('A8', '十列与对账基准逐字一致(零旁损;许可=QC修订1格+陷阱3列2)',
        not stray and not retail_stray and rev_ok and trap3_ok,
        f'v2 旁损 {len(stray)}；零售增实行差异 {len(retail_stray)}；QC 修订采纳恰 1 格 '
        f'{applied_rev[0][0]}·表的作用（v2 缺陷：作用称"无订单关联字段"与字段清单矛盾，采纳零售链 MUL-11 修订）')

    # ---- A9 判定复核（§4.2 看字段形态）：证据按主源口径（列10源集合分桶，防他源幽灵字段） ----
    # 业务表：度量/日期/维度(≥3)/内容承载 四路证据至少一路；
    # 非业务表：窄口径业务度量零矛盾 + 技术形态信号记录。
    evidence, biz_weak, nb_contra = [], [], []
    for r in out_rows:
        key = (r['表英文名称'], r['数据库名'].lower())
        main_set = set(x for x in r['数据源名称'].split(';') if x)
        buckets = up[key]['fields_by_src']
        fs_all = [fc for s in main_set if s in buckets for fc in buckets[s]]
        fs = [fc for fc in fs_all if fc[0].strip()]

        def hit(pat):
            return [f for f, c in fs if pat.search(f) or (c and pat.search(c))]

        met, dt, dim = hit(METRIC_PAT), hit(DATE_PAT), hit(DIM_PAT)
        cont = [c for f, c in fs if c and CONTENT_PAT.search(c)]
        tech = hit(TECH_PAT)
        others = {s: len(v) for s, v in buckets.items() if s and s not in main_set}
        empty_src_n = len(buckets.get('', []))
        if r['是否非业务表'] == '否':
            paths = []
            if met:
                paths.append('度量')
            if dt:
                paths.append('日期')
            if len(dim) >= 3:
                paths.append('维度×%d' % len(dim))
            if cont:
                paths.append('内容承载')
            if not paths:
                biz_weak.append((key, len(fs), len(met), len(dt), len(dim), len(cont)))
                support = '待人工复核'
            else:
                support = '业务字段形态证据：' + '＋'.join(paths)
        else:
            contra = hit(NARROW_BIZ_PAT)
            if contra:
                nb_contra.append((key, contra))
                support = '矛盾待人工复核'
            else:
                support = '技术形态：窄口径业务度量0矛盾'
        if len(up[key]['srcs']) > 1 or empty_src_n:
            parts = []
            if others:
                parts.append('他源' + '／'.join(f'{s}×{n}' for s, n in sorted(others.items())))
            elif len(up[key]['srcs']) > 1:
                parts.append('全源已列于列10')
            if empty_src_n:
                parts.append(f'空源名行×{empty_src_n}（源值缺失不可归属，不计入证据）')
            support += '；键内多源分桶披露：主源口径字段×%d＋%s' % (len(fs_all), '＋'.join(parts))
        evidence.append({'数据库名': key[1], '表英文名称': key[0], '表中文名称': r['表中文名称'],
                         '画像基线来源': provenance[key],
                         '主源口径字段数': len(fs_all), '度量类字段数': len(met), '日期类字段数': len(dt),
                         '维度类字段数': len(dim), '技术类字段数': len(tech), '空字段名行数': up[key]['empty_f'],
                         '所属BI业务项': r['所属BI业务项'], '是否非业务表': r['是否非业务表'],
                         '字段形态证据': '度量×%d/日期×%d/维度×%d/技术×%d/内容×%d' % (len(met), len(dt), len(dim), len(tech), len(cont)),
                         '判定支撑': support})
    n_biz = sum(1 for r in out_rows if r['是否非业务表'] == '否')
    chk('A9', f'业务表{n_biz}四路证据全过+非业务表{593-n_biz}业务度量零矛盾',
        not biz_weak and not nb_contra,
        f'业务证据缺口 {len(biz_weak)}：{str(biz_weak[:3])}；非业务矛盾 {len(nb_contra)}：{str(nb_contra[:3])}')
    # ---- A11 键内数据源多源/空源名全披露（MUL-26 终检防御规则：防幽灵字段入证据链） ----
    multisrc = [(r['表英文名称'], r['数据库名']) for r in out_rows
                if len(up[(r['表英文名称'], r['数据库名'].lower())]['srcs']) > 1
                or '' in up[(r['表英文名称'], r['数据库名'].lower())]['fields_by_src']]
    disclosed = {e['表英文名称'] for e in evidence if '键内多源分桶披露' in e['判定支撑']}
    chk('A11', '键内数据源多源/空源名全披露(逐表判定证据判定支撑列)',
        all(t in disclosed for t, _ in multisrc),
        f'多源/空源名键 {len(multisrc)} 个（Honghu 镜像双源/IIDS 第二源/promotion_db 双源/disconf 多源/'
        f'retail_ic_hebe·lemai·ias 空源名行等）')
    # ---- A10 同族/跨库归并校验：变体族与跨库同名对 BI 根必须一致（skill §2.3/§6.1/陷阱9） ----
    fam_notes, root_bad = [], []
    byname = defaultdict(list)
    for key in order:
        byname[key[0]].append(key)
    pairs = set()

    def mainsrc_fields(key):
        b = merged[key]
        fbs = up[key]['fields_by_src']
        mains = [s for s in b['数据源名称'].split(';') if s in fbs]
        return [fc for s in mains for fc in fbs[s]] if mains else [fc for v in fbs.values() for fc in v]

    for t, keys in byname.items():
        if len(keys) > 1:
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    pairs.add(('跨库同名', keys[i], keys[j]))
        for suf in SUFFIXES:
            if t.endswith(suf):
                for k in keys:
                    bk = (t[:-len(suf)], k[1])  # 键序=(表名, 库名小写)
                    if bk in merged:
                        pairs.add(('后缀变体', k, bk))
    for kind, k1, k2 in sorted(pairs):
        r1, r2 = bi_root(merged[k1]['所属BI业务项']), bi_root(merged[k2]['所属BI业务项'])
        f1 = {f for f, _ in mainsrc_fields(k1)}
        f2 = {f for f, _ in mainsrc_fields(k2)}
        if r1 != r2:
            root_bad.append((kind, k1, k2, r1, r2))
        fam_notes.append({'关系': kind, '表1': k1[0] + '@' + k1[1], '表2': k2[0] + '@' + k2[1],
                          '字段集': '同构' if f1 == f2 else
                          f'差异 {sorted(f1 - f2) or "-"}|{sorted(f2 - f1) or "-"}',
                          'BI根一致': '是' if r1 == r2 else '否'})
    chk('A10', '同族变体/跨库同名 BI 根一致', not root_bad,
        f'族/跨库对 {len(pairs)}（字段集同构/分叉逐对落盘同族校验文件）')
    # ---- A12 双链交叉对账：oracle 链 MUL-22 产物 118 行＋零售链 MUL-11 产物 7 行，十列逐字一致 ----
    outmap = {(r['表英文名称'], r['数据库名'].lower()): r for r in out_rows}
    xdiff = []
    for name, src in (('oracle', oracle), ('retail', retail)):
        for k, o in src.items():
            mine = outmap.get(k)
            if mine is None:
                xdiff.append((name, k, '产物缺行'))
                continue
            for c in COLS:
                if o[c] != mine[c]:
                    xdiff.append((name, k, c, mine[c][:30], o[c][:30]))
    chk('A12', '与oracle(MUL-22,118行)/零售(MUL-11,7行)链产物十列逐字一致',
        len(oracle) == 118 and len(retail) == 7 and not xdiff,
        f'交叉差异 {len(xdiff)}：{str(xdiff[:3])}')

    # ---- 写产物（全绿后） ----
    with open(f'{task}/产物/环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out_rows)
    with open(f'{task}/审计/自检记录_环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['断言号', '名称', '结果', '说明'])
        w.writerows(checks)
        w.writerow([])
        w.writerow(['# 列2(表中文名称)与基准差异(源值权威, 前值→后值)', len(name_diffs)])
        w.writerows(name_diffs)
        w.writerow(['# QC修订采纳留痕(前值→后值, 出处=零售链MUL-11 修复记录, MUL-15 QC终裁PASS)', len(applied_rev)])
        w.writerows(applied_rev)
        w.writerow(['# 陷阱3白名单留痕(源值=注释文字→承袭基准规范化值)', len(trap3)])
        w.writerows(trap3)
        w.writerow(['# 范围外表(无画像基线, 不入产物, 登记MUL-28挂起清单)', len(extras)])
        w.writerow(['数据库名', '表英文名称'])
        w.writerows([(k[1], k[0]) for k in extras])
    with open(f'{task}/审计/逐表判定证据_环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(evidence[0].keys()))
        w.writeheader()
        w.writerows(evidence)
    with open(f'{task}/审计/同族与跨库归并校验_环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['关系', '表1', '表2', '字段集', 'BI根一致'])
        w.writeheader()
        w.writerows(fam_notes)
    n_bi_str = len({r['所属BI业务项'] for r in out_rows if r['是否非业务表'] == '否'})
    n_bi = len({bi_root(r['所属BI业务项']) for r in out_rows if r['是否非业务表'] == '否'})
    print(f'[PASS] 断言 {len(checks)}/{len(checks)} 全绿：593 行×10列，BI字符串 {n_bi_str}/括注归并根 {n_bi}，'
          f'业务表 {n_biz}/非业务 {593 - n_biz}，'
          f'主语 {len({next((s for s in WHITELIST_SUBJECTS if r["一句话业务场景"].startswith(s)), "") for r in out_rows})} 种，'
          f'列2差异 {len(name_diffs)}，QC修订采纳 {len(applied_rev)}，范围外 {len(extras)}，'
          f'多源/空源名键 {len(multisrc)}，族/跨库对 {len(pairs)}，交叉对账 oracle118+零售7 差异 {len(xdiff)}')


if __name__ == '__main__':
    main()
