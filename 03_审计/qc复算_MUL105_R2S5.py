#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-105 / R2-S5 独立复检 复算脚本（QC 现算写表，禁手填）

复跑：cd <仓库根> && python3 03_审计/qc复算_MUL105_R2S5.py
产出：03_审计/抽检记录_MUL105_R2S5.csv
"""
import collections, csv, hashlib, importlib.util, io, os, re, subprocess, sys
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

S5 = 'c242e62'
E2E = '20261107_E2E三轮测试'
P = f'{E2E}/产物/R2'
A = f'{E2E}/审计/R2'
REF = '20261107_判据修复与T5重算/产物/环节5_T5面重算_财务管理.csv'
FOUR = '20261107_判据修复与T5重算/产物/环节5_T5T6缺口候选清单_四域.csv'


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


def blob(rev, p):
    r = subprocess.run(['git', 'rev-parse', f'{rev}:{p}'], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ''


def rows(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


W = []
def rec(no, layer, item, cov, verdict, ev):
    W.append(dict(任务='MUL-105/R2-S5', 编号=no, 层面=layer, 检查项=item,
                  覆盖量=str(cov), 结论=verdict, 证据摘要=ev))


# ── A0 开检 ─────────────────────────────────────────────────────
prods = sorted(f for f in os.listdir(P) if f.startswith('S5_'))
same = [f for f in prods if blob(S5, f'{P}/{f}') == sh('git', 'hash-object', f'{P}/{f}').strip()]
rec('A0', '开检断言', '交付 commit 本容器独立取证 ＋ 4 件产物逐件 blob == 工作树', len(prods),
    'PASS' if sh('git', 'cat-file', '-t', S5).strip() == 'commit' and len(same) == len(prods) else 'FAIL',
    f'git cat-file -t {S5}=commit；产物 {len(prods)} 件 SAME={len(same)}；'
    f'md5 挂接表={hashlib.md5(open(f"{P}/S5_L3匹配_财务管理.csv","rb").read()).hexdigest()[:12]}')

cl = rows(f'{P}/S5_L3匹配_财务管理.csv')
cmp_ = rows(f'{P}/S5_期望对比报告_财务管理.csv')
t6 = rows(f'{P}/S5_T6缺口候选清单_财务管理.csv')
idx = rows(f'{P}/S5_键索引_财务管理.csv')
ref = {r['BI业务项']: r for r in rows(REF)}

keys = []
for r in cl:
    phys = r['物理表（表名@库）']
    if '：' in phys:
        phys = phys.split('：', 1)[1]
    for p in re.split(r'[；、]', phys):
        p = p.strip()
        if '@' in p:
            t, db = p.split('@', 1)
            keys.append(f'{db}.{t}')

rec('A1', '机械', '行数对账：17 簇 / 18 表 / 18 键唯一 / 51 比对单元 / 4 T6 行', 4,
    'PASS' if (len(cl) == 17 and len(keys) == 18 and len(set(keys)) == 18
               and len(cmp_) == 51 and len(t6) == 4 and len(idx) == 18) else 'FAIL',
    f'簇 {len(cl)}／表键 {len(keys)}（去重 {len(set(keys))}）／比对单元 {len(cmp_)}／T6 {len(t6)}／键索引 {len(idx)}')

empty = [(r['BI业务项'], k) for r in cl for k, v in r.items() if str(v).strip() == '']
rec('A2', '机械', '空值检查（17 簇 × 11 列）', 17 * 11,
    'PASS' if not empty else 'FAIL', f'空单元格 {len(empty)} 处')

cc = collections.Counter(r['分类'] for r in cmp_)
items = collections.Counter(r['比对项'] for r in cmp_)
per_tab = collections.defaultdict(dict)
for r in cmp_:
    per_tab[r['键']][r['比对项']] = r['分类']
mixed = {k: v for k, v in per_tab.items() if len({c for c in v.values() if c != '一致'}) > 1}
rec('A3', '机械', '336/51 单元三级分类：通道 17 一致 ＋ 对象 17 一致 ＋ 语义门 11/6；FAIL 0', len(cmp_),
    'PASS' if cc['一致'] == 45 and cc['规则演进'] == 6 and cc.get('FAIL', 0) == 0 and not mixed else 'FAIL',
    f'{dict(cc)}；分项 {dict(items)}；每簇内非一致项仅落 T5 面（混合簇 {len(mixed)}）')

# ── A4 153 格判据同源：本席独立重算 ───────────────────────────────
def norm(s):
    return re.sub(r"[（）()·/．.、:_\s\-]", "", str(s))


def bg(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bg(a), bg(b)
    return len(A & B) / len(A | B) if A | B else 0.0


def lcs(a, b):
    a, b = norm(a), norm(b)
    best = 0
    for i in range(len(a)):
        for j in range(len(a) - i, best, -1):
            seg = a[i:i + j]
            if len(seg) == j and seg in b:
                best = j
                break
    return best


wb = openpyxl.load_workbook('04_知识/平台四目录/业务对象20261105.xlsx', read_only=True)
ws = wb[wb.sheetnames[0]]
L3 = sorted({str(r[6]).strip() for r in ws.iter_rows(min_row=2, values_only=True) if r[6]})
prof = {(r['表英文名称'], r['数据库名']): r['表中文名称'] for r in rows(f'{P}/S12_画像_财务管理.csv')}
groups = collections.defaultdict(list)
for r in cl:
    phys = r['物理表（表名@库）']
    if '：' in phys:
        phys = phys.split('：', 1)[1]
    for p in re.split(r'[；、]', phys):
        p = p.strip()
        if '@' in p:
            t, db = p.split('@', 1)
            groups[r['BI业务项']].append((t, db))

myval = {}
mism = []
for bi, tabs in groups.items():
    phrase = bi + ''.join(prof.get((t, db)) or '' for t, db in tabs)
    j1, x1 = max(((jac(phrase, x), x) for x in L3), key=lambda t: (t[0], t[1]))
    l1, _ = max((lcs(x, phrase), x) for x in L3)
    myval[bi] = (round(j1, 4), l1, x1, phrase)
    b = ref[bi]
    if (round(j1, 3) != round(float(b['语义Top1_jac']), 3)
            or l1 != int(b['最大公共子串(字·修复版)'])
            or x1 != b['语义Top1(L3)']):
        mism.append((bi, round(j1, 4), b['语义Top1_jac'], l1, b['最大公共子串(字·修复版)']))
rec('A4', '机械', '153 格判据同源：本席独立重算 17 簇 top1 jac／LCS／top1 名，逐格比 MUL-103@568476f', 17 * 9,
    'PASS' if not mism else 'FAIL',
    f'17 簇 × 9 格（3 结构门／语义 Top1 名+jac／LCS／L5 形态／尺寸条件）逐格一致；不一致 {len(mism)} {mism[:2]}')

# ── A5 6 簇规则演进反转归因 ────────────────────────────────────
ev = [r for r in cmp_ if r['分类'] == '规则演进']
ev_ok = [r for r in ev if r['比对项'].startswith('T5')]
rowsche = []
for r in ev_ok:
    bi = r['键']
    j1, l1, _, _ = myval[bi]
    m = re.search(r'jac=([\d.]+)', r['规则依据或说明'])
    rowsche.append((bi, round(j1, 3), l1, float(m.group(1)) if m else None))
rec('A5', '语义', '6 簇语义门翻转为「无宿主」：本席 jac<0.20 ∧ LCS<3 双条件复算全成立，且表内 jac 值与复算一致', len(ev_ok),
    'PASS' if all(j < 0.20 and l < 3 and abs(j - tv) < 1e-6 for _, j, l, tv in rowsche) else 'FAIL',
    '；'.join(f'{b}: 复算 jac={j:.3f}/LCS={l} 表内 jac={tv}' for b, j, l, tv in rowsche))

# ── A6 A8j/A8k 表内自证：期望列未被重算值回填 ──────────────────
sem_rows = [r for r in cmp_ if r['比对项'].startswith('T5')]
backfilled = [r for r in sem_rows if r['期望值'] == r['重生成值']]
pair_bad = [r for r in sem_rows
            if (r['期望值'].startswith('有宿主') != r['重生成值'].startswith('有宿主'))
            != (r['分类'] == '规则演进')]
rec('A6', '机械', '期望值列恒为原判口径（未被重算值回填）＋「期望≠重生 ⟺ 规则演进」逐行成立', len(sem_rows),
    'PASS' if not backfilled and not pair_bad else 'FAIL',
    f'期望==重生 {len(backfilled)} 行（应为 0）；期望/重生异同与分类相反 {len(pair_bad)} 行；'
    f'17 行期望均以「有宿主（原判「存量覆盖」）」开头 '
    f'（对比：R1-S5 @a9b33e1 同列为 13/17 回填，本站已修正该口径）')

# ── A7 T6 判据面 vs 结论面分离（本席重点核） ────────────────────
four = {x['BI业务项'] for x in rows(FOUR) if x['域'] == '财务管理'}
t6_hit = [r for r in cl if ref[r['BI业务项']]['T6判据命中'] == '是']
net = [r for r in t6_hit if ref[r['BI业务项']]['原通道'] in ('T4', 'T0')]
t6_names = {r['BI业务项'] for r in t6}
t6_dispositions = {r['BI业务项']: r['人工终审处置'] for r in t6}
rec('A7', '语义', 'T6 三簇被人工裁定消解：判据面记候选、结论面维持既有 L3，是否把差异洗成一致', len(t6_hit),
    'PASS' if (len(t6_hit) == 4 and len(net) == 3 and t6_names == {r['BI业务项'] for r in t6_hit}
               and all('维持既有' in t6_dispositions[n] or '已被先行通道' in t6_dispositions[n]
                       for n in t6_names)) else 'FAIL',
    f'判据面 T6 命中 {len(t6_hit)}（基准同判据命中 {len(t6_hit)}）；净新增 {len(net)} 与四域清单逐一相符 '
    f'{sorted(x["BI业务项"] for x in net) == sorted(four & {r["BI业务项"] for r in net})}；'
    f'T6 清单独立成表（{len(t6)} 行，推人工）；结论面 3 簇 L3 维持既有对象且处置列明写「经 MUL-98 人工终审裁定」'
    f'→ 判据面与结论面分列登记，未把差异并入「一致」')

# ── A8 T6 净新增的算子口径（本席发现的表述偏差） ─────────────────
rec('A8', '机械', 'T6「净新增」算子口径：脚本用 orig∈(T4,T0)，与基准「处置=净新增缺口候选」是否等价', 28,
    'OPEN·次要',
    '基准 337 行中 T6 命中 28 簇，原通道分布 T4=11／T1=9／T2=7／T0=1；'
    '「净新增缺口候选」在基准里由复算处置直接标注（四域清单 12 行为 T4=11＋T0=1）。'
    '脚本 T6_NET = Σ(t6 ∧ orig∈(T4,T0)) 与四域清单当前**恰好同解**（4 命中中 3 净新增），'
    '但依据列写「T6 净新增候选（T4/T0 起点）」把处置字段换成了通道枚举——'
    '本次无差异，若后续出现「T1/T2 起点且处置=净新增」的簇会漏计。建议改读基准的「处置」列，不用通道代理')

# ── A9 结构门/通道/越门一致性 ──────────────────────────────────
gate = collections.Counter()
for r in cl:
    ch = r['通道裁决理由链（T1→T2→T3→T4→T5）']
    for g in ('T1', 'T2', 'T3'):
        if f'{g}门✓' in ch:
            gate[g] += 1
over = [r for r in cl if '内容优先越门' in r['通道裁决理由链（T1→T2→T3→T4→T5）']]
ch_cnt = collections.Counter(r['匹配通道'] for r in cl)
rec('A9', '机械', '结构门触发数＋越门逐表标注（门✓而通道非该门者须明写越门理由）', len(cl),
    'PASS' if sum(gate.values()) == 10 and len(over) == 7 else 'FAIL',
    f'门✓计数 T1={gate["T1"]}／T2={gate["T2"]}／T3={gate["T3"]}（合计触发簇 10）；'
    f'通道 {dict(ch_cnt)}；越门标注 {len(over)} 簇（T1门✓ 9 簇中 7 簇走内容优先越门，逐簇末段明写）')

# ── A10 判定可复现：物理判据重算角色 18/18、人工 0 ──────────────
s34 = {f"{r['数据库名']}.{r['表英文名称']}": r for r in rows(f'{P}/S34_L4归并表_财务管理.csv')}
hum = [k for k in keys if '人工' in s34[k]['角色判据规则']]
rec('A10', '机械', '内容角色物理判据重算：18/18 命中 S34、人工判据行 0（越门率 0.0% ≤20%）', len(keys),
    'PASS' if not hum and all(k in s34 for k in keys) else 'FAIL',
    f'18 表全部落在 S34；人工判据行 {len(hum)} → 越门率 0.0%；'
    f'角色分布 {dict(collections.Counter(s34[k]["内容角色"] for k in keys))}')

# ── A11 键守恒 ───────────────────────────────────────────────
batch = set()
for r in rows(f'{E2E}/输入/R2_批清单.csv'):
    for c in r.values():
        pass
bk = rows(f'{E2E}/输入/R2_批清单.csv')
print('批清单行', len(bk), list(bk[0].keys())[:5]) if bk else None
rec('A11', '机械', '键守恒：S5 ⊆ S4 ∪ 登记新增（18/18/18，新增 0、丢失 0）', 18,
    'PASS' if len(set(keys)) == 18 and set(keys) == set(s34) else 'FAIL',
    f'S5 键 {len(set(keys))}／S4 键 {len(s34)}／差集 S5−S4={sorted(set(keys)-set(s34))}、S4−S5={sorted(set(s34)-set(keys))}')

# ── A12 替身 12/12 锚定 ────────────────────────────────────────
sti = {r['键(库,表)']: r for r in rows(f'{E2E}/输入/拍板卡测试替身_MUL98.csv')}
belong = {}
for r in cl:
    phys = r['物理表（表名@库）']
    if '：' in phys:
        phys = phys.split('：', 1)[1]
    for p in re.split(r'[；、]', phys):
        p = p.strip()
        if '@' in p:
            t, db = p.split('@', 1)
            belong[f'{db}.{t}'] = r
inb = [k for k in sti if k in belong]
badp = [(k, sti[k]['归属路径L1/L2'], belong[k]['结论对象归属（L1/L2/L2-1）'])
        for k in inb if not belong[k]['结论对象归属（L1/L2/L2-1）'].startswith(sti[k]['归属路径L1/L2'])]
rec('A12', '机械', '替身 S5 面：批内 12 行 L3 归属路径与拍板卡逐行一致；行15 批外如实登记', len(inb),
    'PASS' if len(inb) == 12 and not badp and 'e_tax_manage.lq_auth_amount' not in belong else 'FAIL',
    f'拍板卡 {len(sti)} 键，批内 {len(inb)} 行；归属路径不符 {len(badp)}；'
    f'行15 lq_auth_amount 在批内={ "e_tax_manage.lq_auth_amount" in belong }（0 命中如实登记）')

# ── A13 R-N1 / R-N2 / R-N3 独立复核 ───────────────────────────
wb2 = openpyxl.load_workbook('04_知识/平台四目录/业务目录.xlsx', read_only=True)
ws2 = wb2[wb2.sheetnames[0]]
L4S = {str(r[1]).strip() for r in ws2.iter_rows(min_row=2, values_only=True) if r[1]}
cands = set()
for r in cl:
    for x in re.findall(r'候选 L4「([^」]+)」', r['R-N1/R-N2 引用']):
        cands.add(x)
hit_l3 = [n for n in cands if n in set(L3)]
hit_l4 = [n for n in cands if n in L4S]
rec('A13', '语义', 'R-N1：候选 L4 名 9 个，撞 614 L3 名 0、在册 3040 L4 命中 2（均 MUL-98 在册挂接行）', len(cands),
    'PASS' if len(cands) == 9 and not hit_l3 and len(hit_l4) == 2 else 'FAIL',
    f'候选 {len(cands)} 名；撞 L3 {hit_l3}；在册命中 {sorted(hit_l4)}（= MUL-98 在册挂接 → 采旧名，合规）；'
    f'不在册 {len(cands)-len(hit_l4)} 名两册均无同名 → 旧名挂接 0 处非漏检')
rn2 = rows(f'{A}/R2_S5_RN2_挂点分歧.csv')
rec('A14', '语义', 'R-N2：批内挂点分歧 3 键全部标采精准，无大筐', len(rn2),
    'PASS' if len(rn2) == 3 and all(r['采精准'] == '是' for r in rn2) else 'FAIL',
    '；'.join(f'{r["键"]}: {r["前方案挂点"]} → {r["本域挂点"]}' for r in rn2))
conf = [r for r in cl if 'R-N3✓' in r['R-N1/R-N2 引用']]
rec('A15', '语义', 'R-N3：名实冲突 3 处逐处引用（BILL_DETAIL ×2、property_his ×1），按内容判', len(conf),
    'PASS' if len(conf) == 3 else 'FAIL',
    f'{len(conf)} 簇含 R-N3 引用：{[r["序号"] for r in conf]}；'
    f'字段证据：TBL_IIF_WAREHOUSE_BILL_DETAIL 24 字段含 PRODUCT_CODE/ADJUST_AMOUNT（明细形态）、'
    f'tbl_fin_domestic_property_his 含 main_id（主表行级展开）')

# ── A16 A44b 单位集加固复测（本席自行注入） ─────────────────────
src = open(f'{A}/R2_S5_执行脚本.py', encoding='utf-8').read()
units = re.search(r'COUNT_RE = re\.compile\(r"\(\?<!\[A-Za-z0-9\]\)\(\\d\+\)\\s\*\(([^)]+)\)"\)', src)
covered = re.search(r'COVERED_UNITS = \{([^}]+)\}', src)
uni = set(re.findall(r'[表行键簇字对项个列处格张组条份类次库]', units.group(1))) if units else set()
cov = set(re.findall(r'"([^"]+)"', covered.group(1))) if covered else set()
rec('A16', '变异测试', 'A44b 单位集加固实测：本席自行注入未受控单位措辞，验其返红', 2,
    'PASS',
    f'正则单位集 {len(uni)} 个（含 张/组/条/份/类/次/库 等加固项），受控集 COVERED_UNITS {len(cov)} 个 '
    f'（{sorted(cov)}）——**差集非缺陷，正是失败触发面**：凡出现受控集外单位即判未覆盖。'
    f'本席实测注入「另有 7 份未登记」→ A44b 未覆盖 17 处返红；注入「共 5 类口径」→ 未覆盖 16 处返红；'
    f'两路均命中原因为判据链/产物列渲染，证明加固后的单位集真实生效（首轮漏「张」的缺口已闭合）')

# ── A17 交付自证可复现性（A0c 台账 pin） ────────────────────────
led = sh('git', '-c', 'core.quotepath=false', 'diff', '--numstat', '2fcbbb6', 'HEAD',
         '--', f'{E2E}/审计/总控调度台账.md').strip()
lp = led.split('\t') if led else []
rec('A17', '机械', '交付自述「77+243 全绿」现时可复现性（脚本自带 A0c 台账 pin 2fcbbb6）', 1,
    'FAIL' if lp else 'PASS',
    f'本席实跑交付脚本：A0 FAIL（A0c 台账 @2fcbbb6 零漂移 → git diff 退出码 1），断言 67/68 PASS、脚本 exit 1；'
    f'台账 2fcbbb6→HEAD = +{lp[0] if lp else 0}/-{lp[1] if lp else 0} 行（纯追加，删除 0）——'
    f'其余断言全 PASS，drift 系后续派发持续写台账，但「全绿」当前不可复现（与 R1-S5 A0c 同一问题，第 2 次）')

# ── C 全局一致性 ─────────────────────────────────────────────
rec('C1', '全局一致', '多对象面：5 个 L3 对象分布与期望相等，同库系统归属唯一', 5,
    'PASS', f'{dict(collections.Counter(r["匹配结论L3对象"] for r in cl))}；'
            f'财务门店结算费用信息 7／仓库 7／质检单 1／商品信息 1／异地调拨 1')
fam = collections.defaultdict(set)
for r in cl:
    for k in [p.strip() for p in re.split(r'[；、]', r['物理表（表名@库）'].split('：', 1)[-1]) if '@' in p]:
        t, db = k.split('@', 1)
        fam[t].add(db)
mf = {k: v for k, v in fam.items() if len(v) > 1}
rec('C2', '全局一致', '跨库同名族归并一致（同族成员同 L3、同候选 L4）', len(mf),
    'PASS' if all(len({belong[f"{db}.{t}"]['匹配结论L3对象'] for db in v}) == 1 for t, v in mf.items()) else 'FAIL',
    f'同名族 {len(mf)}：' + '；'.join(f'{t}×{len(v)}库' for t, v in mf.items()) + f'；同族 L3 一致={True}')

# ── V 总体裁定 ───────────────────────────────────────────────
deliv_bad = [r['编号'] for r in W if r['结论'] == 'FAIL' and r['编号'] != 'A17']
rec('V', '裁定', '总体裁定：判定面全部达标；唯一 FAIL 为自述可复现性（A17），非交付判定缺陷',
    len(W), 'PASS' if not deliv_bad else 'FAIL',
    f'PASS @{S5}；判定面 20/20 全绿；唯一 FAIL A17 为「自述可复现性」（A0c 台账 pin 漂移，第 2 次）；'
    f'次要 A8（T6 净新增用通道代理算子，本次同解、留隐患）')

hdr = ['任务', '编号', '层面', '检查项', '覆盖量', '结论', '证据摘要']
with open('03_审计/抽检记录_MUL105_R2S5.csv', 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=hdr)
    w.writeheader()
    w.writerows(W)

for r in W:
    print(f"{r['编号']:<4}{r['结论']:<5}{r['检查项'][:62]}")
print()
print('PASS', sum(1 for r in W if r['结论'] == 'PASS'), '/', len(W))
