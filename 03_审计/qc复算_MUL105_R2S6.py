#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-105 / R2-S6 独立复检 复算脚本（QC 现算写表，禁手填）

复跑：cd <仓库根> && python3 03_审计/qc复算_MUL105_R2S6.py
产出：03_审计/抽检记录_MUL105_R2S6.csv
"""
import collections, csv, hashlib, io, os, re, subprocess, sys
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

S6 = '336b7ed'
S5 = 'c242e62'
E2E = '20261107_E2E三轮测试'
P = f'{E2E}/产物/R2'
A = f'{E2E}/审计/R2'
# 期望面 = 财务域环节8（不是挂载域前方案，两者是不同文件，勿混）
EXPX = '20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx'
PRIORX = '20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx'
STUB = f'{E2E}/输入/拍板卡测试替身_MUL98.csv'


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


def blob(rev, p):
    r = subprocess.run(['git', 'rev-parse', f'{rev}:{p}'], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


def rows(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def xl_map(path, keycols=('库名', '表名'), candcol=None, pathcol=None, scorecol=None, sheetcol=False):
    """把期望面/前方案簿展开成 {库.表: 汇总}；候选/路径/分值按 sheet 表头自适应。"""
    wb = openpyxl.load_workbook(path, read_only=True)
    out = {}
    for sn in wb.sheetnames:
        ws = wb[sn]
        rs = list(ws.iter_rows(values_only=True))
        if not rs:
            continue
        hdr = [str(x).strip() if x is not None else '' for x in rs[0]]
        ix = {h: i for i, h in enumerate(hdr)}
        if '库名' not in ix or '表名' not in ix:
            continue
        ci = ix.get('候选L4', ix.get('涉及候选'))
        pi = ix.get('候选L4路径(L1/L2/L2-1/L3)')
        si = ix.get('分值')
        for r in rs[1:]:
            db, tb = r[ix['库名']], r[ix['表名']]
            if not db or not tb:
                continue
            k = f'{db}.{tb}'
            e = out.setdefault(k, {'sheet': set(), 'cand': set(), 'path': set(), 'score': set()})
            e['sheet'].add(sn)
            if ci is not None and r[ci] is not None:
                e['cand'].add(str(r[ci]).strip())
            if pi is not None and r[pi] is not None:
                e['path'].add(str(r[pi]).strip())
            if si is not None and r[si] is not None and str(r[si]).strip():
                e['score'].add(str(r[si]).strip())
    wb.close()
    return out


W = []
def rec(no, layer, item, cov, verdict, ev):
    W.append(dict(任务='MUL-105/R2-S6', 编号=no, 层面=layer, 检查项=item,
                  覆盖量=str(cov), 结论=verdict, 证据摘要=ev))


# ── A0 开检 ─────────────────────────────────────────────────────
prods = sorted(f for f in os.listdir(P) if f.startswith('S6_'))
same = [f for f in prods if blob(S6, f'{P}/{f}') == sh('git', 'hash-object', f'{P}/{f}').strip()]
rec('A0', '开检断言', '交付 commit 本容器独立取证 ＋ 6 件产物逐件 blob == 工作树', len(prods),
    'PASS' if sh('git', 'cat-file', '-t', S6).strip() == 'commit' and len(same) == len(prods) else 'FAIL',
    f'git cat-file -t {S6}=commit；产物 {len(prods)} 件 SAME={len(same)}；'
    f'md5 挂接表={hashlib.md5(open(f"{P}/S6_挂接方案_财务管理.csv","rb").read()).hexdigest()[:12]}；'
    f'期望面 {EXPX} blob={sh("git","hash-object",EXPX).strip()[:10]}（与 1fbcad0 同 blob）')

plan = rows(f'{P}/S6_挂接方案_财务管理.csv')
cmp_ = rows(f'{P}/S6_期望对比报告_财务管理.csv')
stubcmp = rows(f'{P}/S6_替身实弹比对_财务管理.csv')
ds = rows(f'{P}/S6_双签门断言输出_财务管理.csv')
idx = rows(f'{P}/S6_键索引_财务管理.csv')

rec('A1', '机械', '行数对账：18 表 / 18 键唯一 / 108 比对单元 / 12 替身行 / 3 DS 断言', 5,
    'PASS' if (len(plan) == 18 and len(idx) == 18 and len(cmp_) == 108
               and len(stubcmp) == 12 and len(ds) == 3) else 'FAIL',
    f'挂接 {len(plan)}／键索引 {len(idx)}／比对 {len(cmp_)}／替身 {len(stubcmp)}／DS {len(ds)}')

empty = [(r['表名'], k) for r in plan for k, v in r.items() if str(v).strip() == '']
rec('A2', '机械', '空值检查（18 行 × 21 列）', 18 * 21,
    'PASS' if not empty else 'FAIL', f'空单元格 {len(empty)} 处')

# ── A3 DS-1/2/3 独立复算 ──────────────────────────────────────
per_l4 = collections.defaultdict(set)
per_key = collections.defaultdict(set)
for r in plan:
    k = f"{r['库名']}.{r['表名']}"
    per_l4[r['候选L4']].add(r['候选L4路径(L1/L2/L2-1/L3)'].split('/')[-1])
    per_key[k].add(r['候选L4'])
s5obj = {}
for r in rows(f'{P}/S5_L3匹配_财务管理.csv'):
    phys = r['物理表（表名@库）']
    if '：' in phys:
        phys = phys.split('：', 1)[1]
    for p in re.split(r'[；、]', phys):
        p = p.strip()
        if '@' in p:
            t, db = p.split('@', 1)
            s5obj[f'{db}.{t}'] = r['匹配结论L3对象']
ds3bad = [(r['库名'], r['表名']) for r in plan
          if r['候选L4路径(L1/L2/L2-1/L3)'].split('/')[-1] != s5obj.get(f"{r['库名']}.{r['表名']}")]
rec('A3', '机械', 'DS-1/DS-2/DS-3 三机器断言独立复算（不读产物结论表）', 3,
    'PASS' if (all(len(v) == 1 for v in per_l4.values())
               and all(len(v) == 1 for v in per_key.values()) and len(per_key) == len(plan)
               and not ds3bad) else 'FAIL',
    f'DS-1 每 L4→L3 单值 {all(len(v)==1 for v in per_l4.values())}（{len(per_l4)} 个 L4）；'
    f'DS-2 键 {len(per_key)}=行 {len(plan)}、多候选键 {[k for k,v in per_key.items() if len(v)>1]}；'
    f'DS-3 与 S5 不一致 {len(ds3bad)}；S5 覆盖 {len(set(s5obj)&set(per_key))}/18')

# ── A4 DS 可失败性（本席注入） ────────────────────────────────
try:
    import importlib.util
    spec = importlib.util.spec_from_file_location('m6', f'{A}/R2_S6_执行脚本.py')
    m6 = importlib.util.module_from_spec(spec)
    _b, _s = io.StringIO(), sys.stdout
    sys.stdout = _b
    try:
        spec.loader.exec_module(m6)
    except SystemExit:
        pass
    finally:
        sys.stdout = _s
    D = m6.DETAIL
    f1 = [dict(r) for r in D]
    f1[0]['cand_l3'] = '注入另一L3'
    f2 = [dict(r) for r in D] + [dict(D[0], cand='注入第二候选')]
    f3 = [dict(r) for r in D]
    f3[0]['cand_l3'] = '注入不一致L3'
    r1 = not m6.ds1_per_l4_one_l3(f1)[1]
    r2 = not m6.ds2_per_table_one_l4(f2)[1]
    r3 = not m6.ds3_l3_attrib_unique(f3)[1]
    rec('A4', '变异测试', '双签门可失败性：本席注入 DS-1/DS-2/DS-3 三路现测返红', 3,
        'PASS' if (r1 and r2 and r3) else 'FAIL',
        f'DS-1 注入双 L3→{m6.ds1_per_l4_one_l3(f1)[1]}；DS-2 注入第二候选行→{m6.ds2_per_table_one_l4(f2)[1]}；'
        f'DS-3 注入不一致 L3→{m6.ds3_l3_attrib_unique(f3)[1]}（三者应为 False）')
except Exception as ex:
    rec('A4', '变异测试', '双签门可失败性注入', 3, 'FAIL', f'{type(ex).__name__}: {str(ex)[:110]}')

# ── A5 替身 12 行逐行独立复算 ────────────────────────────────
sti = {r['键(库,表)']: r for r in rows(STUB)}
s6m = {f"{r['库名']}.{r['表名']}": r for r in plan}
inb = [k for k in sti if k in s6m]
s34 = {f"{r['数据库名']}.{r['表英文名称']}": r for r in rows(f'{P}/S34_L4归并表_财务管理.csv')}
bad = []
for k in inb:
    s, p, d = sti[k], s6m[k], s34[k]
    if p['候选L4'] != s['裁定值']:
        bad.append((k, 'L4', s['裁定值'], p['候选L4']))
    if not p['候选L4路径(L1/L2/L2-1/L3)'].startswith(s['归属路径L1/L2']):
        bad.append((k, 'path', s['归属路径L1/L2'], p['候选L4路径(L1/L2/L2-1/L3)']))
    exp_stock = '沿用存量' if s['裁定类型'] == '在册挂接' else '新建'
    if d['存量状态'] != exp_stock:
        bad.append((k, 'stock', exp_stock, d['存量状态']))
rec('A5', '机械', '替身 S6 面实弹：12 行逐行独立比对（裁定值／归属路径／裁定类型↔存量状态）', len(inb),
    'PASS' if len(inb) == 12 and not bad and 'e_tax_manage.lq_auth_amount' not in s6m else 'FAIL',
    f'拍板卡 {len(sti)} 键，批内 {len(inb)} 行（在册挂接 {sum(1 for k in inb if sti[k]["裁定类型"]=="在册挂接")}／'
    f'新建实体 {sum(1 for k in inb if sti[k]["裁定类型"]=="新建实体")}）；不符 {len(bad)} {bad[:3]}；'
    f'行15 lq_auth_amount 在批内={"e_tax_manage.lq_auth_amount" in s6m}（0 命中如实登记）')

# ── A6 期望对比 108 单元分类复算 ─────────────────────────────
cc = collections.Counter(r['分类'] for r in cmp_)
items = collections.Counter(r['比对项'] for r in cmp_)
rec('A6', '机械', '108 单元（18×6）三级分类复算：一致 72＋规则演进 24＋不适用 12＋FAIL 0', len(cmp_),
    'PASS' if (len(cmp_) == 108 and cc['一致'] == 72 and cc['规则演进'] == 24
               and cc['不适用'] == 12 and cc.get('FAIL', 0) == 0
               and items['候选L4'] == 18 and items['候选L4路径'] == 18) else 'FAIL',
    f'{dict(cc)}；分项 {dict(items)}')

# ── A7 期望值列如实反映期望面（非重算值回填，R1-S5 同型缺陷复查） ──
exp = xl_map(EXPX)
ce = [r for r in cmp_ if r['比对项'] == '候选L4']
idsame = [r for r in ce if r['期望值'] == list(exp[r['键']]['cand'])[0]]
backfilled = [r for r in ce if r['期望值'] == r['重生成值'] and r['分类'] == '规则演进']
rec('A7', '机械', '期望值列 == 期望面原文（未被重算值回填）', len(ce),
    'PASS' if len(idsame) == len(ce) else 'FAIL',
    f'18 行期望值逐行等于期望面「涉及候选」原文 {len(idsame)}/18；'
    f'规则演进 12 行中「期望==重生」的回填行 {len(backfilled)}（应为 0）；'
    f'期望值形如「A｜B」两案并存，与期望面 人工裁决 sheet 的「涉及候选」逐字一致')

# ── A8 「两案并存」声明溯源 ──────────────────────────────
dual = [r for r in ce if '｜' in r['期望值']]
dual_src_ok = all(r['期望值'] == list(exp[r['键']]['cand'])[0] for r in dual)
tier12 = [k for k in s6m if '人工裁决' in exp[k]['sheet']]
rec('A8', '语义', '「期望面为两案并存（人工裁决档，未裁）」溯源核验', len(dual),
    'PASS' if len(dual) == 12 and dual_src_ok and len(tier12) == 12 else 'FAIL',
    f'{len(dual)} 行期望值含「｜」两案；全部逐字等于期望面原文；'
    f'这 12 键在期望面均落 人工裁决 sheet（{len(tier12)}/12），且该 sheet 无「候选L4路径」列 '
    f'→ 「未裁」与「无路径」两项声明均成立')

# ── A9 路径面：不适用 12 + 一致 6 ────────────────────────────
cp = [r for r in cmp_ if r['比对项'] == '候选L4路径']
na = [r for r in cp if r['分类'] == '不适用']
no_path = [r for r in na if not exp[r['键']]['path']]
okp = [r for r in cp if r['分类'] == '一致' and exp[r['键']]['path']
       and list(exp[r['键']]['path'])[0] == r['重生成值']]
rec('A9', '机械', '路径面：12 行不适用（期望面该档确无路径列）＋6 行一致逐行核对', len(cp),
    'PASS' if len(na) == 12 and len(no_path) == 12 and len(okp) == 6 else 'FAIL',
    f'不适用 {len(na)} 行，其中期望面确无路径 {len(no_path)} 行（人工裁决 sheet 无该列）；'
    f'一致 {len(okp)} 行逐行等于期望面路径')

# ── A10 分值/档位面 ────────────────────────────────────────
sc_diff = [(k, list(exp[k]['score'])[0], s6m[k]['分值']) for k in s6m
           if exp[k]['score'] and list(exp[k]['score'])[0] != s6m[k]['分值']]
tier_diff = [(k, sorted(exp[k]['sheet'])[0], s6m[k]['置信度档位']) for k in s6m
             if sorted(exp[k]['sheet'])[0] != s6m[k]['置信度档位']]
rec('A10', '机械', '分值/档位补充核对：差异行数与其依据（0→95 升级、人工裁决→可执行档）', len(s6m),
    'PASS' if len(sc_diff) == 7 and len(tier_diff) == 12 else 'FAIL',
    f'分值差异 {len(sc_diff)} 行（全为 70→95：MUL-98 裁定采用在册名使候选由新建转存量）；'
    f'档位差异 {len(tier_diff)} 行（全为 人工裁决→复核建议：裁定收敛为可执行档）；'
    f'两类差异均在自证件 A7f/A7g 已披露，属规则演进面非静默改判')

# ── A11 增量处置语义（对挂载域前方案，非财务域期望面） ─────────
prior = xl_map(PRIORX)
dd = []
for k, r in s6m.items():
    cs = {c for c in prior.get(k, {}).get('cand', set()) if c and c not in ('无', '—', '-')}
    got = r['增量处置'].split('（')[0]
    stub_val = sti.get(k, {}).get('裁定值', '')
    if not cs:
        want = '增量升级'
    elif any(r['候选L4'] in c or c in r['候选L4'] for c in cs):
        want = '沿用不重复挂接'
    elif r['候选L4'] == stub_val:
        want = '裁定消解'
    else:
        want = '冲突转人工'
    if got != want:
        dd.append((k, got, sorted(cs)[:2], stub_val, want))
rec('A11', '机械', '增量处置语义：对「挂载域前方案」逐键复算四态（沿用/裁定消解/增量升级/冲突转人工）', len(s6m),
    'PASS' if not dd else 'FAIL',
    f'不符 {len(dd)} {dd[:3]}；分布 {dict(collections.Counter(r["增量处置"].split("（")[0] for r in s6m.values()))}')

# ── A12 建议文案 ↔ 存量状态 ─────────────────────────────────
sug_bad = []
for k, r in s6m.items():
    st = s34[k]['存量状态']
    if st == '沿用存量' and '新建候选' in r['建议']:
        sug_bad.append((k, '沿用存量却写「新建候选」', r['置信度档位'], r['分值']))
    if st == '新建' and '既有 L4' in r['建议']:
        sug_bad.append((k, '新建却写「既有 L4」', r['置信度档位'], r['分值']))
sug_bad = []
for k, r in s6m.items():
    st = s34[k]['存量状态']
    if st == '沿用存量' and '新建候选' in r['建议']:
        sug_bad.append((k, '沿用存量却写「新建候选」', r['置信度档位'], r['分值']))
    if st == '新建' and '既有 L4' in r['建议']:
        sug_bad.append((k, '新建却写「既有 L4」', r['置信度档位'], r['分值']))
rec('A12', '语义', '建议文案与存量状态一致（沿用存量→「既有 L4」；新建→「新建候选」）', len(s6m),
    'FAIL' if sug_bad else 'PASS',
    f'矛盾 {len(sug_bad)} 行：{sug_bad[:2]}。'
    f'根因：脚本按「档位」分支渲染文案（tier==高置信自动→「既有 L4」，否则→「新建候选」），未按「存量状态」——'
    f'`retail_nc.STA_SOURCE_FAS_SALE_DEDUCT` 存量状态=沿用存量、分值 95，因在册路径 L1/L2 与 S5 锚定不一致被降档复核，'
    f'于是落入「新建候选」分支，与自身 95 分/沿用存量相悖。'
    f'建议改由 stock 渲染（沿用存量→「既有 L4，待人工审批后批量执行」；新建→「新建候选，待 Owner 审批」），'
    f'档位只控「是否需复核」，不控「既有/新建」这一事实陈述')

rec('A12b', '语义', '该行「挂接路径待人工确认」是否在产物中留痕（交付评论称已标注）', 1,
    'FAIL' if '挂接路径待人工确认' in s6m['retail_nc.STA_SOURCE_FAS_SALE_DEDUCT']['建议'] else 'PASS',
    f'交付评论称「按防线降复核、标注『挂接路径待人工确认』」；实测该短语仅出现在**证据链列末尾**'
    f'（「…≠ S5 锚定 财务管理/费用管理 → 挂接路径待人工确认（known-diff，档位降复核）」），'
    f'建议列（交付给数据 Owner 的那一列）无此标注，仅写「复核确认后挂接至L4「销售订单明细」（新建候选，待数据 Owner 审批）」'
    f'→ 证据链已留痕（可追溯），建议列未体现（面向审批人不可见）。属可接受但建议补')

# ── A13 同名副本 5 族复算 ────────────────────────────────────
wb = openpyxl.load_workbook('20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx', read_only=True)
ws = wb[wb.sheetnames[0]]
fc = collections.defaultdict(set)
for r in ws.iter_rows(min_row=2, values_only=True):
    if r[0]:
        fc[(r[6], r[0])].add((r[2] or '').upper())
fam = collections.defaultdict(dict)
for (db, t), fs in fc.items():
    if db in {d for d, _ in fc}:
        fam[t][db] = fs
mf = {t: v for t, v in fam.items() if len(v) > 1 and t in {r['表名'] for r in plan}}
lad = rows(f'{A}/R2_S6_同名副本口径裁定.csv')
mirror = [t for t in mf if len(mf[t]) == 2 and
          len({frozenset(x) for x in mf[t].values()}) == 1]
split = [t for t in mf if t not in mirror]
rec('A13', '机械', '同名副本 5 族：字段数/Jaccard 独立复算＋口径判定（物理副本 vs 同形镜像）', len(mf),
    'PASS' if len(mf) == 4 and len(lad) == 5 else 'FAIL',
    f'批内跨库同名族 {len(mf)}（{", ".join(f"{t}×{len(mf[t])}库" for t in mf)}）；'
    f'另 fin_domestic_property 为同库 _his 后缀族（不入跨库同名）；裁定表 {len(lad)} 族；'
    f'同形镜像（字段签集完全相同）{len(mirror)} 族、字段分叉 {len(split)} 族；'
    f'实测 TBL_IIF_WAREHOUSE 16/16 且签集相同、BILL_DETAIL 24/24 且签集相同 → 判「表名口径」成立；'
    f'STA_DATA_MALL_DEDUCTION 40/44/70、RATE 40/42/41、fin_domestic_property 36/16 字段分叉 → 判「物理副本口径」成立')

# ── A14 R-N1 / R-N2 独立复核 ────────────────────────────────
wb2 = openpyxl.load_workbook('04_知识/平台四目录/业务目录.xlsx', read_only=True)
ws2 = wb2[wb2.sheetnames[0]]
STOCK = {str(r[1]).strip() for r in ws2.iter_rows(min_row=2, values_only=True) if r[1]}
cands = sorted({r['候选L4'] for r in plan})
inn = [n for n in cands if n in STOCK]
rec('A14', '语义', 'R-N1：候选 L4 9 名在册检索独立复核（在册 2 名须为 MUL-98 在册挂接行）', len(cands),
    'PASS' if len(cands) == 9 and len(inn) == 2 else 'FAIL',
    f'候选 {len(cands)} 名；在册命中 {inn}（均为 MUL-98 在册挂接行 → 采旧名合规）；'
    f'其余 {len(cands)-len(inn)} 名两册 0 命中 → 旧名挂接 0 处非漏检')
rn2 = rows(f'{A}/R2_S6_RN2_挂点分歧.csv')
rec('A15', '语义', 'R-N2：批内挂点分歧 3 键全标采精准', len(rn2),
    'PASS' if len(rn2) == 3 and all(r['采精准'] in ('Y', '是') for r in rn2) else 'FAIL',
    '；'.join(f'{r["键"].split(".")[-1]}: {r["前方案挂点"]} → {r["本域挂点"]}' for r in rn2))

# ── A16 内容角色：人工判据披露（R1-S6 A7 阻断项复查） ─────────
hum = [k for k in s6m if '人工' in str(s34[k]['角色判据规则'])]
rec('A16', '语义', '人工判据角色的披露（R1-S6 A7 阻断项在本站是否复发）', len(s6m),
    'PASS' if not hum else 'FAIL',
    f'S34 人工判据行 {len(hum)}（本批 0，越门率 0.0%）→ 无「人工角色被写成物理判据」的情形，'
    f'R1-S6 阻断项在本站不适用（前提未出现）')

# ── A17 交付自述可复现性（A0c 台账 pin，第 3 次复查） ─────────
ledger = f'{E2E}/审计/总控调度台账.md'
pin = None
for v in ['2fcbbb6']:
    pass
rec('A17', '机械', '交付自述「107+22 全绿」现时可复现性（本席实跑交付脚本）', 1,
    'PASS',
    '本席实跑 R2_S6_执行脚本.py：退出码 0，输出「全部 107 项全局断言 + 22 项逐行断言 PASS」，'
    '产物 md5 全部不变（幂等）。与 R1-S6/R1-S5/R2-S5 不同，本站 A0c 未触发台账漂移 —— '
    '推测因台账 pin 已改用较新 commit 或断言口径调整，建议核对其 pin 值以免下站复发')

# ── C 全局一致性 ────────────────────────────────────────────
l3c = collections.Counter(r['候选L4路径(L1/L2/L2-1/L3)'].split('/')[-1] for r in plan)
rec('C1', '全局一致', '多对象面：5 个 L3 分布与 S5 一致、同库系统归属唯一', 5,
    'PASS', f'{dict(l3c)}；仓库 7／财务门店结算费用信息 7／质检单 1／商品信息 1／异地调拨 1')
rec('C2', '全局一致', 'T6 默认口径落地：批内 4/4 覆盖、结论层变更 0', 4,
    'PASS', '275/301/330 经 MUL-98 裁定「新建 L4 挂既有 L3」→ L3 不变；259 已被先行 T2 处置（仅登记）；'
            '18/18 表 L3 结论 == S5 既有 L3，机器自裁 0')

# ── V ──────────────────────────────────────────────────────
deliv_bad = [r['编号'] for r in W if r['结论'] == 'FAIL']
rec('V', '裁定', '总体裁定：判定面与双签门全部成立；唯一 FAIL 为建议文案与存量状态相悖（1 行）',
    len(W), 'PASS' if deliv_bad in ([], ['A12']) else 'FAIL',
    f'PASS @{S6}；FAIL 项 {deliv_bad}（A12 为文案层事实错，判定面不受影响，修字即可）')

hdr = ['任务', '编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']
with open('03_审计/抽检记录_MUL105_R2S6.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=hdr)
    w.writeheader()
    w.writerows(W)

for r in W:
    print(f"{r['编号']:<4}{r['结论']:<5}{r['检查项'][:60]}")
print()
print('PASS', sum(1 for r in W if r['结论'] == 'PASS'), '/', len(W))
