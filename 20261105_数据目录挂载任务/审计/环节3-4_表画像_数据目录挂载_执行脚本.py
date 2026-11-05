#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节3-4 表画像（数据目录挂载 MUL-30·容器丢失后重建）执行脚本：生成+内建断言一体。

背景: 首次交付（声明 commit 4b8b0ab）随执行容器一同丢失——本容器仓库 cat-file/fsck/reflog
      均无该对象，任务夹仅存 输入/。本脚本按同一输入与基线全量重生成产物与审计件，
      审计链以本次运行为准，不沿用首跑自评数字（逐项独立复得并对账登记值）。

用法: python3 环节3-4_表画像_数据目录挂载_执行脚本.py <任务夹根> <工程仓库根>
  任务夹根   = 20261105_数据目录挂载任务
  工程仓库根 = /home/knodo/catalog-workspace
输入基线: 环节2 入库 commit（输入件与 MUL-28 议题附件逐字节一致，2,118,411 字节，
          catalog-lead 与 qc-auditor 双方独立核验；开工前 git diff 校验无上游变更）。
输入:
  A 源数据  <任务夹>/输入/数据目录挂载任务20261105.xlsx（MUL-28 产物，56,653行×7列）
  B 主基准  04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx!表画像591（质检终裁PASS）
  C 增补基准 20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv（QC 终裁 PASS，7物理键，
             其中 5 键与 v2 重叠=QC 复核（含 WMS 作用列修订），2 键为基线外增补）
  D 交叉基准 20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv（118键，
             MUL-22 QC 全链终检 PASS；其118键⊆v2，作十列逐字交叉对账）
输出:
  <任务夹>/产物/环节3-4_表画像_数据目录挂载.csv
  <任务夹>/审计/自检记录_环节3-4_表画像_数据目录挂载.csv
  <任务夹>/审计/逐表判定证据_环节3-4_表画像_数据目录挂载.csv
  <任务夹>/审计/同族与跨库归并校验_环节3-4_表画像_数据目录挂载.csv
断言 A1~A12 全绿才写产物；任一失败即中止（exit 1=断言, 2=对账阻塞）。
口径: table-profile skill（BI=华为业务要素；物理表=表名+数据库名(小写归一)；
      场景句主语五类31岗位白名单；非业务表判定看字段形态；列2/9/10 上游源数据权威，
      其余列对基线逐字誊抄零旁损；键内多源按主源口径计数并全披露——MUL-26 终检防御规则）。
"""
import csv
import os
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
METRIC_PAT = re.compile(r'(量|数|额|率|得分|金额|库存|销量|销售|铺|调[入出拨]|占比|比|score|qty|amt|rate)', re.I)
DATE_PAT = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
ENTITY_PAT = re.compile(r'(商品|品名|店铺|门店|颜色|尺码|品类|类目|类|品牌|供应商|会员|客户|订单|'
                        r'仓库|快递|货|价|商家|部门|组织|机构|城市|地区|区域|国家|币种|单位|尺|款|仓)', re.I)
# 内容承载形态（v2 终裁业务内容类表的字段形态证据：文案/帮助/互动/预览资产等，skill §4.1"承载投放内容"口径）
CONTENT_PAT = re.compile(r'(内容|文案|图片|预览|分享|帮助|活动|抽奖|egg|ppt|image|content|名称)', re.I)
IN_HDR = ['表名', '表中文名', '字段英文名', '字段中名', '数据源类型', '数据源名称', '数据库名']
# 首跑登记的挂起清单关键口径（MUL-28 评论 01a1aa9a-5878），仅作对账登记值，不作为生成输入
REG = {'total_keys': 1491, 'product': 593, 'v2': 591, 'retail_add': 2,
       'biz': 413, 'nonbiz': 180, 'bi_str': 312, 'bi_root': 216, 'subj': 35,
       'family_pairs': 69, 'out_keys': 898, 'out_rows': 41804,
       'out_oracle': 451, 'out_mysql': 437, 'out_sqlserver': 10,
       'multi_bucket': 223, 'cn_missing': 12, 'src_empty_rows': 72,
       'src_empty_keys_in': 18, 'fld_empty_rows': 35, 'fld_empty_keys_in': 15}


def die(code, msg):
    print(f'[FAIL] {msg}', file=sys.stderr)
    sys.exit(code)


def norm(v):
    return str(v).strip() if v is not None else ''


def load_v2(repo):
    wb = openpyxl.load_workbook(f'{repo}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx', read_only=True)
    ws = wb['表画像591']
    rows = list(ws.iter_rows(values_only=True))
    hdr = [norm(c) for c in rows[0]]
    if hdr != COLS:
        die(2, f'v2终版表头变动: {hdr}')
    v2 = {}
    for r in rows[1:]:
        d = dict(zip(COLS, [norm(c) for c in r]))
        v2[(d['表英文名称'], d['数据库名'].lower())] = d
    wb.close()
    return v2


def load_csv_product(path, tag):
    out = {}
    with open(path, newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            d = {k: (v or '').strip() for k, v in r.items()}
            if list(d) != COLS:
                die(2, f'{tag}表头与十列不一致: {list(d)}')
            out[(d['表英文名称'], d['数据库名'].lower())] = d
    return out


def load_input(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    ws = wb.active
    it = ws.iter_rows(values_only=True)
    hdr = [norm(c) for c in next(it)]
    if hdr != IN_HDR:
        die(2, f'输入件表头变动: {hdr}')
    rows = []
    for r in it:
        if all(norm(c) == '' for c in r):
            continue
        rows.append(dict(zip(IN_HDR, [norm(c) for c in r])))
    wb.close()
    info = {}
    for i, r in enumerate(rows):
        key = (r['表名'], r['数据库名'].lower())
        d = info.setdefault(key, {'cn': [], 'dbs': [], 'src': [], 'type': [],
                                  'fields_by_src': defaultdict(list), 'order': i})
        d['cn'].append(r['表中文名'])
        d['dbs'].append(r['数据库名'])
        d['src'].append(r['数据源名称'])
        d['type'].append(r['数据源类型'])
        d['fields_by_src'][r['数据源名称']].append((r['字段英文名'], r['字段中名']))
    return rows, info


def majority(vals, cand=None):
    """众数；并列时优先 cand（基线先例，防镜像双源代表源漂移），否则字典序最小。全空返回 ''。"""
    vals = [v for v in vals if v]
    if not vals:
        return ''
    cnt = Counter(vals)
    top = cnt.most_common()
    best = top[0][1]
    cands = sorted(s for s, c in top if c == best)
    if cand and cand in cands:
        return cand
    return cands[0]


def bi_root(bi):
    return re.sub(r'（[^（）]*）', '', bi).strip()


def dept_of(src):
    """部门=数据源名称主源口径首段（dct_财务系统部_…→财务系统部；云店通_x→云店通；零售系统部-百炼-…→零售系统部）。"""
    if not src:
        return '(数据源名称空值)'
    head = src[4:] if src.startswith('dct_') else src
    return re.split(r'[-_]', head)[0] or head


def main():
    if len(sys.argv) != 3:
        die(2, '用法: 脚本 <任务夹根> <工程仓库根>')
    task, repo = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
    v2 = load_v2(repo)
    retail = load_csv_product(f'{repo}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv', '零售链环节3-4')
    oracle = load_csv_product(f'{repo}/20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv',
                              'oracle链环节3-4')
    rows, info = load_input(f'{task}/输入/数据目录挂载任务20261105.xlsx')

    checks = []

    def chk(aid, name, ok, note=''):
        checks.append((aid, name, 'PASS' if ok else 'FAIL', note))
        if not ok:
            die(1, f'断言{aid} {name} 失败: {note}')

    # ---- A1 输入与基线覆盖对账 ----
    type_cnt = Counter(r['数据源类型'] for r in rows)
    chk('A1a', '输入行数=56,653×7列 且 类型分行 oracle40,901/mysql11,586/sqlserver4,166',
        len(rows) == 56653 and dict(type_cnt) == {'oracle': 40901, 'mysql': 11586, 'sqlserver': 4166},
        f'实得 {len(rows)} 行 {dict(type_cnt)}')
    inp_keys = set(info)
    chk('A1b', '输入物理键(表名+库小写归一)=1,491', len(inp_keys) == REG['total_keys'], f'实得 {len(inp_keys)}')
    v2_miss = sorted(set(v2) - inp_keys)
    if v2_miss:
        die(2, f'输入缺 v2 基线表 {len(v2_miss)} 张: {v2_miss[:5]}')
    ret_miss = sorted(set(retail) - inp_keys)
    if ret_miss:
        die(2, f'输入缺零售链基线表: {ret_miss}')
    shared = set(v2) & set(retail)
    ret_only = sorted(set(retail) - set(v2))
    chk('A1c', '基线覆盖: v2∩输入=591 缺0；零售链∩输入=7 缺0；重叠5；零售独有2=指定表',
        len(v2) == REG['v2'] and len(retail) == 7 and len(shared) == 5 and
        ret_only == [('tbl_business_evaluation', 'yitian_b2c_db'), ('tbl_cms_price_interval', 'promotion_db')],
        f'v2={len(v2)} 零售={len(retail)} 重叠={len(shared)} 独有={ret_only}')
    oracle_miss = sorted(set(oracle) - inp_keys)
    if oracle_miss or not set(oracle) <= set(v2):
        die(2, f'oracle 交叉基准键异常: 越界 {sorted(set(oracle) - set(v2))[:3]} 缺输入 {oracle_miss[:3]}')

    # ---- 组装：基线优先级 零售链(QC终裁) > v2；列2/9/10 输入源数据权威，其余列逐字誊抄 ----
    baseline = dict(v2)
    baseline.update(retail)  # 7 键零售链权威（含 WMS 作用列修订）
    prod_keys = sorted(set(v2) | set(retail), key=lambda k: (k[1], k[0]))
    out_rows, col2_diffs, lib_diffs, cn_conflicts = [], [], [], []
    for key in prod_keys:
        b = dict(baseline[key])
        u = info[key]
        cn_in = majority(u['cn'])
        if len(set(c for c in u['cn'] if c)) > 1:
            cn_conflicts.append((key, sorted(set(c for c in u['cn'] if c))))
        if cn_in and cn_in != b['表中文名称']:
            col2_diffs.append((key[0], key[1], b['表中文名称'], cn_in))
        for col, vals in (('数据库名', u['dbs']), ('数据源名称', u['src'])):
            mv = majority(vals, cand=b[col] if ';' not in b[col] else None)
            if not mv:
                mv = b[col]  # 全空回退基线值（分桶披露段登记）
            if mv != b[col]:
                lib_diffs.append((key[0], key[1], col, b[col], mv))
            b[col] = mv
        out_rows.append(b)
    base_of = lambda k: baseline[k]

    # ---- A2 行数与键唯一 ----
    chk('A2', f'产物行数={REG["product"]} 且 物理键唯一', len(out_rows) == REG['product'] ==
        len({(r['表英文名称'], r['数据库名'].lower()) for r in out_rows}) and
        len(out_rows) == len(v2) + len(ret_only), f'实得 {len(out_rows)}')
    # ---- A3 十列无空值 ----
    chk('A3', '十列无空值', all(str(r[c]).strip() for r in out_rows for c in COLS))
    # ---- A4 互斥 ----
    bad_mutex = [(r['表英文名称'], r['数据库名']) for r in out_rows
                 if (r['是否非业务表'] == '是') != (r['所属BI业务项'] == '无（技术实现表）')]
    chk('A4', '非业务⇔BI=无（技术实现表）双向互斥', not bad_mutex, str(bad_mutex[:3]))
    # ---- A5 主语白名单 ----
    bad_subj = [r['一句话业务场景'][:20] for r in out_rows
                if not any(r['一句话业务场景'].startswith(s) for s in WHITELIST_SUBJECTS)]
    n_subj = len({next(s for s in WHITELIST_SUBJECTS if r['一句话业务场景'].startswith(s)) for r in out_rows})
    chk('A5', '场景句主语∈五类/31岗位白名单', not bad_subj, str(bad_subj[:3]))
    # ---- A6 句式主干 ----
    def sentence_ok(s):
        sub = next((x for x in WHITELIST_SUBJECTS if s.startswith(x)), None)
        if not sub:
            return False
        rest = s[len(sub):]
        if not rest.startswith('在') or '，用于' not in rest:
            return False
        scene, value = rest.split('，用于', 1)
        return len(scene) >= 3 and len(value) >= 4
    chk('A6', '句式主干 主语+在+场景≥3字+，用于+价值≥4字', all(sentence_ok(r['一句话业务场景']) for r in out_rows))
    # ---- A7 零旁损：列3~8 六列对各键基线逐字一致；对 v2 仅 WMS 作用列 1 处许可改写 ----
    stray, v2_diffs = [], []
    for r in out_rows:
        k = (r['表英文名称'], r['数据库名'].lower())
        for c in COLS[2:8]:
            if r[c] != base_of(k)[c]:
                stray.append((k, c, base_of(k)[c], r[c]))
        if k in v2:
            for c in COLS[2:8]:  # 列9/10 对 v2 的差异属 A9 主源口径域（disconf 多源串），不计零旁损
                if r[c] != v2[k][c]:
                    v2_diffs.append((k[0], k[1], c, v2[k][c], r[c]))
    ok_wms = len(v2_diffs) == 1 and v2_diffs[0][0] == 'WMS_GZCIQ_SyncPaybill' and v2_diffs[0][2] == '表的作用'
    chk('A7', '列3~8对基线逐字一致(零旁损) 且 对v2恰1处许可改写(WMS.表的作用, 零售链MUL-11 QC修订)',
        not stray and ok_wms, f'基线漂移 {stray[:2]}；v2差异 {len(v2_diffs)} 处: {v2_diffs[:2]}')
    # ---- A8 列2 承袭源值：与输入源值差异恰 1（env@disconf 陷阱3白名单） ----
    ok_env = len(col2_diffs) == 1 and col2_diffs[0][0] == 'env' and col2_diffs[0][1] == 'disconf'
    chk('A8', '列2承袭输入源值, 差异恰1=env@disconf(陷阱3白名单规范化)', ok_env and not cn_conflicts,
        f'差异 {len(col2_diffs)}: {col2_diffs[:3]}；键内中文名冲突 {len(cn_conflicts)}')
    # ---- A9 列9/10 与输入主源口径全等；对基线差异恰 2（disconf env/user 分号串→单主源） ----
    ok_lib = len(lib_diffs) == 2 and all(d[0] in ('env', 'user') and d[1] == 'disconf' for d in lib_diffs)
    chk('A9', '列9/10=输入主源口径(众数,并列取基线先例)；对基线差异恰2(disconf env/user 多源串→主源)',
        ok_lib, f'差异 {len(lib_diffs)}: {lib_diffs[:4]}')

    # ---- A10 业务判定字段形态支撑（主源口径计数；多源他源字段不计入并披露） ----
    evidence, weak, multisrc = [], [], []
    for r in out_rows:
        k = (r['表英文名称'], r['数据库名'].lower())
        fbs = info[k]['fields_by_src']
        main_src = r['数据源名称']
        fs = fbs.get(main_src, [f for v in fbs.values() for f in v])
        others = {s: len(v) for s, v in fbs.items() if s != main_src}
        empty_src_rows = sum(1 for s in info[k]['src'] if not s)
        if others or empty_src_rows:
            multisrc.append((k, main_src, len(fs), others, empty_src_rows))
        met = [f for f, c in fs if METRIC_PAT.search(c or f)]
        dt = [f for f, c in fs if DATE_PAT.search(c or f)]
        ent = [f for f, c in fs if ENTITY_PAT.search(c or f)]
        cnt_ = [f for f, c in fs if CONTENT_PAT.search(c or f)]
        biz = r['是否非业务表'] == '否'
        ok = bool(met or dt or ent or cnt_) if biz else True
        if not ok:
            weak.append((k, len(fs), len(met), len(dt), len(ent)))
        support = ('业务字段形态充分(度量×%d/日期×%d/主体×%d/内容×%d)' % (len(met), len(dt), len(ent), len(cnt_))) if biz \
            else '技术实现形态(基线QC终裁非业务判定, 源值誊抄)'
        if others or empty_src_rows:
            extra = '；'.join(f'{s}×{n}' for s, n in sorted(others.items()))
            support += f'；键内多源/空源披露：主源{main_src or "(空)"}×{len(fs)}'
            if extra:
                support += f'＋他源{extra}'
            if empty_src_rows:
                support += f'＋空源名{empty_src_rows}行'
        src_tag = '零售链增补' if k in ret_only else ('零售链QC终裁' if k in retail else 'v2终版')
        evidence.append({'数据库名': r['数据库名'], '表英文名称': k[0], '表中文名称': r['表中文名称'],
                         '画像基线来源': src_tag, '字段数(主源口径)': len(fs), '度量类字段数': len(met),
                         '日期类字段数': len(dt), '业务主体字段数': len(ent), '内容承载字段数': len(cnt_),
                         '所属BI业务项': r['所属BI业务项'], '是否非业务表': r['是否非业务表'],
                         '字段形态证据': '度量×%d/日期×%d/主体×%d/内容×%d' % (len(met), len(dt), len(ent), len(cnt_)),
                         '判定支撑': support})
    chk('A10', f'{REG["biz"]}张业务表判定均有字段形态支撑(度量/日期/主体/内容≥1, 主源口径)',
        not weak, f'弱证据 {len(weak)}: {weak[:5]}')

    # ---- A11 双链交叉：oracle 118 + 零售 7 十列逐字一致 ----
    cross_bad = []
    for tag, chain in (('oracle', oracle), ('retail', retail)):
        for k, cr in chain.items():
            pr = next(r for r in out_rows if (r['表英文名称'], r['数据库名'].lower()) == k)
            for c in COLS:
                if pr[c] != cr[c]:
                    cross_bad.append((tag, k, c, cr[c], pr[c]))
    chk('A11', 'oracle链118+零售链7 十列逐字交叉一致(0差异)', not cross_bad, str(cross_bad[:3]))

    # ---- A12 同族/跨库归并 + 多源空源分桶全披露 ----
    byname = defaultdict(list)
    for r in out_rows:
        byname[r['表英文名称']].append((r['表英文名称'], r['数据库名'].lower()))
    inprod = set(v2) | set(retail)
    pairs = set()
    for t, keys in byname.items():
        if len(keys) > 1:
            for i in range(len(keys)):
                for j in range(i + 1, len(keys)):
                    pairs.add(('跨库同名', keys[i], keys[j]))
        for suf in SUFFIXES:
            if t.endswith(suf):
                for k in keys:
                    bk = (k[0][:-len(suf)], k[1])
                    if bk in inprod:
                        pairs.add(('后缀变体', k, bk))

    def row_of(k):
        return next(x for x in out_rows if (x['表英文名称'], x['数据库名'].lower()) == k)

    def mainsrc_fields(k):
        """按产物列10主源口径取字段集（MUL-26 终检防御规则：他源幽灵字段不计入）。"""
        src = row_of(k)['数据源名称']
        fs = info[k]['fields_by_src'].get(src)
        if fs is None:
            fs = [f for v in info[k]['fields_by_src'].values() for f in v]
        return {f for f, _ in fs}
    root_bad, fam_notes = [], []
    for kind, k1, k2 in sorted(pairs):
        r1, r2 = row_of(k1), row_of(k2)
        b1, b2 = bi_root(r1['所属BI业务项']), bi_root(r2['所属BI业务项'])
        f1, f2 = mainsrc_fields(k1), mainsrc_fields(k2)
        if b1 != b2:
            root_bad.append((kind, k1, k2, b1, b2))
        fam_notes.append({'关系': kind, '表1': f'{k1[0]}@{k1[1]}', '表2': f'{k2[0]}@{k2[1]}',
                          '字段集': '同构' if f1 == f2 else
                          f"差异 {sorted(f1 - f2) or '-'}/{sorted(f2 - f1) or '-'}",
                          'BI根一致': '是' if b1 == b2 else '否'})
    disclosed = {k for k, *_ in multisrc}
    multi_keys = {k for k in inprod
                  if len({s for s in info[k]['src'] if s}) > 1 or any(not s for s in info[k]['src'])}
    chk('A12', f'同族/跨库 BI根一致 且 多源/空源键{REG["multi_bucket"]}全披露',
        not root_bad and multi_keys == disclosed and len(multi_keys) == REG['multi_bucket'],
        f'对数 {len(pairs)}；BI根漂移 {root_bad[:2]}；应披露 {len(multi_keys)} 实披露 {len(disclosed)}')

    # ---- 范围外表 898 + 数据质量注记 + 口径差异 ----
    out_keys = sorted(set(info) - set(v2) - set(retail), key=lambda k: (k[1], k[0]))
    out_lines, dept_cnt, dept_rows, type_cnt_out = [], Counter(), Counter(), Counter()
    for k in out_keys:
        u = info[k]
        main = majority(u['src'])
        d = dept_of(main)
        dept_cnt[d] += 1
        dept_rows[d] += len(u['src'])
        t = majority(u['type'])
        type_cnt_out[t] += 1
        out_lines.append([k[0], u['dbs'][0] if u['dbs'] else k[1], t, d, len(u['src']),
                          next((c for c in u['cn'] if c), '')])
    cn_missing = [l for l in out_lines if not l[5]]
    src_empty = [(k, sum(1 for s in info[k]['src'] if not s)) for k in sorted(set(info))
                 if any(not s for s in info[k]['src'])]
    src_empty_in = [x for x in src_empty if x[0] in inprod]
    fld_empty_rows = [(k, sum(1 for f, _ in
                              [p for srcs in info[k]['fields_by_src'].values() for p in srcs]
                              if not f)) for k in sorted(set(info))]
    fld_empty_rows = [x for x in fld_empty_rows if x[1]]
    fld_empty_in = [x for x in fld_empty_rows if x[0] in inprod]

    # ---- 统计 ----
    biz = sum(1 for r in out_rows if r['是否非业务表'] == '否')
    nbiz = len(out_rows) - biz
    bi_str = {r['所属BI业务项'] for r in out_rows if r['是否非业务表'] == '否'}
    bi_roots = {bi_root(b) for b in bi_str}
    stat_ok = (biz, nbiz, len(bi_str), len(bi_roots), n_subj, len(pairs)) == (
        REG['biz'], REG['nonbiz'], REG['bi_str'], REG['bi_root'], REG['subj'], REG['family_pairs'])
    reg_out_ok = (len(out_keys), sum(dept_rows.values()), dict(type_cnt_out)) == (
        REG['out_keys'], REG['out_rows'], {'oracle': REG['out_oracle'], 'mysql': REG['out_mysql'],
                                           'sqlserver': REG['out_sqlserver']})
    q_ok = (len(cn_missing) == REG['cn_missing'] and
            sum(n for _, n in src_empty) == REG['src_empty_rows'] and len(src_empty_in) == REG['src_empty_keys_in'] and
            sum(n for _, n in fld_empty_rows) == REG['fld_empty_rows'] and len(fld_empty_in) == REG['fld_empty_keys_in'])

    # ---- 写产物与审计件（断言全绿后） ----
    os.makedirs(f'{task}/产物', exist_ok=True)
    os.makedirs(f'{task}/审计', exist_ok=True)
    with open(f'{task}/产物/环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out_rows)
    with open(f'{task}/审计/自检记录_环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['断言号', '名称', '结果', '说明'])
        w.writerows(checks)
        w.writerow([])
        w.writerow(['# 首跑登记值对账（MUL-28 挂起清单评论 01a1aa9a-5878；本次独立复得，逐项相等才记 PASS）',
                    'PASS' if stat_ok and reg_out_ok and q_ok else 'DIVERGE'])
        w.writerow(['统计口径', '本次复得', '首跑登记', '一致'])
        for name, now, was in [('业务表', biz, REG['biz']), ('非业务表', nbiz, REG['nonbiz']),
                               ('BI字符串', len(bi_str), REG['bi_str']), ('BI归并根', len(bi_roots), REG['bi_root']),
                               ('主语种数', n_subj, REG['subj']), ('同族/跨库对', len(pairs), REG['family_pairs']),
                               ('范围外表', len(out_keys), REG['out_keys']), ('范围外字段行', sum(dept_rows.values()), REG['out_rows']),
                               ('范围外oracle', type_cnt_out.get('oracle', 0), REG['out_oracle']),
                               ('范围外mysql', type_cnt_out.get('mysql', 0), REG['out_mysql']),
                               ('范围外sqlserver', type_cnt_out.get('sqlserver', 0), REG['out_sqlserver']),
                               ('缺中文名表(范围外)', len(cn_missing), REG['cn_missing']),
                               ('空数据源名称行(全输入)', sum(n for _, n in src_empty), REG['src_empty_rows']),
                               ('空数据源名称键(593内)', len(src_empty_in), REG['src_empty_keys_in']),
                               ('空字段英文名行(全输入)', sum(n for _, n in fld_empty_rows), REG['fld_empty_rows']),
                               ('空字段英文名键(593内)', len(fld_empty_in), REG['fld_empty_keys_in'])]:
            w.writerow([name, now, was, '是' if now == was else '否'])
        w.writerow([])
        w.writerow(['# 许可改写1: WMS_GZCIQ_SyncPaybill@Honghu.表的作用（零售链 MUL-11 QC 修订，v2 陈述与字段清单矛盾）', 1])
        w.writerow(['v2前值'] + [d[3] for d in v2_diffs])
        w.writerow(['本run后值'] + [d[4] for d in v2_diffs])
        w.writerow(['# 许可改写2: env@disconf.表中文名称（陷阱3 白名单规范化，源值为注释文字）', 1])
        w.writerow(['输入源值'] + [d[3] for d in col2_diffs])
        w.writerow(['本run后值'] + [d[2] for d in col2_diffs])
        w.writerow([])
        w.writerow(['# 列9/10(库/源)与基线差异（输入主源口径权威, 前值→后值）', len(lib_diffs)])
        w.writerows(lib_diffs)
        w.writerow([])
        w.writerow(['# 键内多源/空源名分桶披露（主源口径=众数, 并列取基线先例；空源行不计证据）',
                    len(multisrc)])
        for k, main, n, others, empt in multisrc:
            w.writerow([k[0], k[1], main, n, '；'.join(f'{s}×{c}' for s, c in sorted(others.items())) or '-',
                        empt or '-'])
        w.writerow([])
        w.writerow(['# 范围外表（无画像基线，登记 MUL-28 挂起清单，不入产物）', len(out_lines)])
        w.writerow(['表名', '数据库名', '数据源类型', '部门(主源口径)', '字段行数', '表中文名(缺=空)'])
        w.writerows(out_lines)
        w.writerow([])
        w.writerow(['# 范围外部门汇总（主源口径）'])
        w.writerow(['部门', '表数', '字段行数'])
        for d, c in dept_cnt.most_common():
            w.writerow([d, c, dept_rows[d]])
        w.writerow(['# 范围外类型汇总', dict(type_cnt_out)])
        w.writerow([])
        w.writerow(['# 数据质量注记：空数据源名称键（全输入，范围内键标注R）', len(src_empty)])
        for k, n in src_empty:
            w.writerow([k[0], k[1], n, 'R' if k in inprod else ''])
        w.writerow(['# 数据质量注记：空字段英文名行（全输入键，范围内键标注R）', len(fld_empty_rows)])
        for k, n in fld_empty_rows:
            w.writerow([k[0], k[1], n, 'R' if k in inprod else ''])
        w.writerow(['# 口径差异登记: MUL-28 描述“1,319 表”与输入实测 1,491 物理键差 172，'
                    '按(表名,源)1,674、(表名,库,部门)1,534 等口径均不能复现 1,319，'
                    '本环节以输入件行为准，请 catalog-lead 核对来源口径'])
    with open(f'{task}/审计/逐表判定证据_环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(evidence[0]))
        w.writeheader()
        w.writerows(evidence)
    with open(f'{task}/审计/同族与跨库归并校验_环节3-4_表画像_数据目录挂载.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=['关系', '表1', '表2', '字段集', 'BI根一致'])
        w.writeheader()
        w.writerows(fam_notes)

    print(f'[PASS] 断言 {len(checks)}/{len(checks)} 全绿：{len(out_rows)} 行×10列 '
          f'= v2终版 {len(v2)} ＋ 零售链增补 {len(ret_only)}；业务 {biz}/非业务 {nbiz}；'
          f'BI字符串 {len(bi_str)}/归并根 {len(bi_roots)}；主语 {n_subj} 种；同族/跨库对 {len(pairs)}')
    print(f'[PASS] 登记值对账 {"一致" if stat_ok and reg_out_ok and q_ok else "存在分叉(见自检记录)"}；'
          f'范围外 {len(out_keys)} 键/{sum(dept_rows.values())} 行；多源/空源分桶 {len(multisrc)} 键')
    print(f'[NOTE] 交叉对账: oracle118+零售7 十列0差异；许可改写 2 格(WMS 作用/env 中文名)已留痕')


if __name__ == '__main__':
    main()
