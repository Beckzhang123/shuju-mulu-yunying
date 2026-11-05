#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节8 挂接方案（C档表全流程重跑）——汇聚环节5/6/7 出挂接终态＋C→A/B 升级对照 全量再生脚本
mount-matcher（MUL-60/MUL-55），输入基线=放行评论 01a1ade3（2026-11-05 22:45Z）钉定：
  环节5 产物 v2  20261106_C档表全流程重跑/产物/环节5_L3匹配_C档重跑.csv        @46fb8a4（392×11，T1×176/T2×96/T3×2/T4×108/T0×10）
  环节5 T5清单   20261106_C档表全流程重跑/产物/环节5_T5终审清单_C档重跑.csv     @20c099c（T5=0 仅表头）
  环节6 概念模型 20261106_C档表全流程重跑/产物/环节6_概念模型_C档重跑.md        @493112f
  环节7 L4归并   20261106_C档表全流程重跑/产物/环节7_L4归并报告_C档重跑.xlsx    @493112f
  对照面旧终态   20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx @b880ba4（blob 钉死 git show 读取）
  放行时 HEAD=2def69b；辅助输入：表画像 产物/环节3-4_表画像_C档重跑.csv @6bf9647（环节5/7 同基线串）、
  C档键清单 输入/C档键清单_20261106.csv（Step0 正本）、混合目录 04_知识/业务数据目录_混合20261103.xlsx（存量L4路径/L0面）。
方法（口径同主链规格 v2＋C档治理路径 V1.0〔MUL-54 B10〕）：
  链承接全量：画像非业务 304 键→X 排除（独立于 A/B/C，不参与升级）；业务 427 键＝环节5 392 簇×环节7 219 候选（新建208/沿用11）：
    挂起簇（319：T1×176/T2×31/T4×100/T3×2/T0×10）与环节7 B判据存疑候选→人工裁决 60；
    非挂起簇：沿用存量→高置信自动 95（Owner 终批前不执行）；新建→复核建议 70（Owner 审批门）。
  建议依据（A/B/C）＝画像依据分级原位承袭（MUL-49 口径：升级只动两列、依据说明引用画像证据行号）：
    A 同名先例→A 有据；B 同库基线→B 弱据；C（398 含拒承袭1）→维持 C（暂缓清单在册，C 永不直入④〔南山终裁〕）。
  C→A/B 升级谓词双向相等：对照行集合 == {业务键: 画像档∈{A,B}}（旧终态 b880ba4 全 731 键均 C 档），漏升=0 多升=0（计数断言背书，R-4）。
第2版（mount-matcher 修复轮，MUL-60 QC FAIL→复检申请，QC 记录 @84466e8）：
  F1（致命）说明页四档计数/C类分布全零——_basis_ct/_tier_grade/_c_db 取列 r[-3]（依据说明）应为建议依据列；
     固化具名列位常量 IDX_BASIS/IDX_NOTE（QC 防御建议②：禁裸负下标），说明页计数/分布按真值再生；
  F2（次要）说明 B16 与审计说明§2「L3缺口候选注记挂复核名下」措辞失真——实测 10 缺口候选涉及 51 表全数挂起落人工
     （缺口注记随行 51 行在人工 sheet），复核建议 0 行涉及；E8x 结构性落位＝非挂起 91 行路径 L3 槽按行自身环节5 锚定；
  F3（次要）对照 sheet 候选L4 列 184 人工档行误装冲突原因文本——改填涉及候选名（挂起状态括注；T0 行括注环节7临时候选，
     QC 观察①顺带落实）；高/复 49 行真候选名不变；
  A19 说明页自洽断言（QC 防御建议①固化：四档计数==数据面实数·合计==731·C类分布区块行数>0，可失败式）；
  A20 零旁损断言（对第1版交付 blob 1d5d7a7 逐格比对：四判定 sheet 全等；对照 sheet 变更格⊆候选L4列且恰=人工档行数；说明页自便）；
  观察③自检明细 Counter 键序排序（自检文件字节稳定）；观察④A18 标签如实（外层核验登记，非脚本内断言）。
纪律：只出方案零写库；脚本全量再生禁手改；全部数值脚本计算变量插值（R-6）；长元组命名解包（A33 沉底）；
      挂起/暂缓人类待办汇总落 审计/挂起清单_待人工_C档重跑.csv（含 BRAND_INFO 镜像vs对照 QC 观察项随行披露）。
"""
import csv, io, re, subprocess, sys, collections
import openpyxl

REPO = '/home/knodo/catalog-workspace'
RD = REPO + '/20261106_C档表全流程重跑'
OUT_XLSX = RD + '/产物/环节8_挂接方案_C档重跑.xlsx'
OUT_TODO = RD + '/审计/挂起清单_待人工_C档重跑.csv'
OUT_SELF = RD + '/审计/自检记录_环节8_挂接方案_C档重跑.csv'

asserts = []
def A(name, ok, detail=''):
    asserts.append((name, 'PASS' if ok else 'FAIL', detail))
    return ok

def norm(s):
    return str(s).strip() if s is not None else ''

def gitblob(rev, path):
    """blob 钉死读取（P1：不以工作树观察替代）；path＝仓库相对路径"""
    rel = path[len(REPO) + 1:] if path.startswith(REPO + '/') else path
    p = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (rev, rel)],
                       capture_output=True, check=True)
    return p.stdout

# ============ 1. 输入装载（全部钉死基线；工作树等价性开工前已 git diff --quiet 逐件核验） ============
keys_rows = list(csv.DictReader(io.StringIO(gitblob('HEAD', RD + '/输入/C档键清单_20261106.csv').decode('utf-8-sig'))))
prof_rows = list(csv.DictReader(io.StringIO(gitblob('6bf9647', RD + '/产物/环节3-4_表画像_C档重跑.csv').decode('utf-8-sig'))))
rows5 = list(csv.DictReader(io.StringIO(gitblob('46fb8a4', RD + '/产物/环节5_L3匹配_C档重跑.csv').decode('utf-8-sig'))))
t5_rows = list(csv.DictReader(io.StringIO(gitblob('20c099c', RD + '/产物/环节5_T5终审清单_C档重跑.csv').decode('utf-8-sig'))))
md6 = gitblob('493112f', RD + '/产物/环节6_概念模型_C档重跑.md').decode('utf-8')
wb7 = openpyxl.load_workbook(io.BytesIO(gitblob('493112f', RD + '/产物/环节7_L4归并报告_C档重跑.xlsx')), read_only=True)
old_wb = openpyxl.load_workbook(io.BytesIO(gitblob('b880ba4', '20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx')), read_only=True)
wbm = openpyxl.load_workbook(REPO + '/04_知识/业务数据目录_混合20261103.xlsx', read_only=True)

# 键正本（Step0）：731 库表键 / 940 full 键
KList = collections.namedtuple('KList', 'tab db src dep frows msrc osrc osrcn cn nfull orig')   # A33：命名解包
klist = {}
for r in keys_rows:
    k = (norm(r['表名']).upper(), norm(r['数据库名']).upper())
    kl = klist.setdefault(k, KList(norm(r['表名']), norm(r['数据库名']), norm(r['数据源类型']), norm(r['部门(主源口径)']),
                                    int(r['字段行数(全源)']), norm(r['主源数据源名称']), norm(r['他源数据源名称']),
                                    int(r['空源名行数']), norm(r['表中文名(源值,缺=空)']), int(r['C档full键行数(本键)']), norm(r['原样库表键(折叠明细)'])))
    assert klist[k] is kl
A('A1_键正本=731库表键/940full键/双射无重复', len(klist) == 731 and sum(k.nfull for k in klist.values()) == 940 and len(keys_rows) == 731,
  '清单行%d/键%d/full键%d' % (len(keys_rows), len(klist), sum(k.nfull for k in klist.values())))

# 画像（行号=CSV 文件行号，表头=行1）：731 键双射
Prof = collections.namedtuple('Prof', 'row tab cn sys mod bi scene nonbiz db grade note')
prof = {}
for i, r in enumerate(prof_rows):
    k = (norm(r['表英文名称']).upper(), norm(r['数据库名']).upper())
    prof[k] = Prof(i + 2, norm(r['表英文名称']), norm(r['表中文名称']), norm(r['所属系统']), norm(r['所属系统的功能模块']),
                   norm(r['所属BI业务项']), norm(r['表的作用']), norm(r['是否非业务表']) == '是', norm(r['数据库名']),
                   norm(r['依据分级']), norm(r['依据说明']))
A('A2_画像=731键且与键正本双射', len(prof) == 731 and set(prof) == set(klist),
  '画像%d/对称差%d' % (len(prof), len(set(prof) ^ set(klist))))
biz_keys = {k for k, p in prof.items() if not p.nonbiz}
nonbiz_keys = {k for k, p in prof.items() if p.nonbiz}
A('A3_业务427/非业务304；业务画像档A/B/C=1/232/194',
  len(biz_keys) == 427 and len(nonbiz_keys) == 304
  and collections.Counter(prof[k].grade for k in biz_keys) == collections.Counter({'B': 232, 'C': 194, 'A': 1}),
  '业务%d/非业务%d；业务档分布%s' % (len(biz_keys), len(nonbiz_keys), sorted(collections.Counter(prof[k].grade for k in biz_keys).items())))

# 环节5（392 簇）：表@库 → 簇行（命名元组按字段访问）
C5 = collections.namedtuple('C5', 'seq bi segs l3 anchor ch chain fin susp grade')
t2c5 = {}
for i, r in enumerate(rows5):
    seg = norm(r['物理表（表名@库）'])
    m = re.match(r'^(\d+)表：(.*)$', seg)
    body = m.group(2) if m else seg
    segs = []
    for tk in re.split(r'[、;；]', body):
        tk = tk.strip()
        if tk and '@' in tk:
            t, db = tk.rsplit('@', 1)
            segs.append((t.upper(), db.upper()))
    c5 = C5(norm(r['序号']), norm(r['BI业务项']), segs, norm(r['匹配结论L3对象']), norm(r['结论对象归属（L1/L2/L2-1）']),
            norm(r['匹配通道']), norm(r['通道裁决理由链（T1→T2→T3→T4→T5）']), norm(r['终审标记（人工确认项）']),
            '挂起' in norm(r['终审标记（人工确认项）']), norm(r['证据链分级']))
    for s in segs: t2c5[s] = c5
_seen_seq = set()
c5_list = []   # 392 簇（按序号去重，namedtuple 含 list 不可 hash）
for _c in t2c5.values():
    if _c.seq not in _seen_seq:
        _seen_seq.add(_c.seq); c5_list.append(_c)
ch_ct = collections.Counter(c.ch[:2] for c in c5_list)
susp_ct = collections.Counter((c.ch[:2], c.susp) for c in c5_list)
susp_n = sum(v for (c, s), v in susp_ct.items() if s)
susp_tab_n = sum(1 for k in biz_keys if t2c5[k].susp)
t0_tab_n = sum(1 for k in biz_keys if t2c5[k].ch.startswith('T0'))
A('A4_环节5覆盖业务427表全簇/通道分布(簇口径)/T5=0；挂起319簇(T1×176/T2×31/T3×2/T4×100/T0×10)→挂起表%d',
  len(rows5) == 392 and set(t2c5) == biz_keys and ch_ct == collections.Counter({'T1': 176, 'T2': 96, 'T4': 108, 'T0': 10, 'T3': 2})
  and len(t5_rows) == 0 and susp_n == 319
  and susp_ct == collections.Counter({('T1', True): 176, ('T2', False): 65, ('T2', True): 31, ('T4', True): 100, ('T4', False): 8, ('T0', True): 10, ('T3', True): 2}),
  '簇%d/表%d/通道%s/挂起簇%s/挂起表%d/T5清单行%d' % (len(rows5), len(t2c5), sorted(ch_ct.items()),
      {k: v for k, v in sorted(susp_ct.items()) if k[1]}, susp_tab_n, len(t5_rows)))

# 环节7：219 候选决策＋427 表归属＋07 挂起（B判据存疑/L3疑似缺口/继承项）
Dec = collections.namedtuple('Dec', 'cluster decision reuse basis')
cand_dec = {}
for r in wb7['01_三选一决策总表'].iter_rows(min_row=3, values_only=True):
    if not r or not norm(r[0]): continue
    dec = norm(r[8])
    m = re.search(r'沿用存量（(.+?)）', dec)
    cand_dec[norm(r[0])] = Dec(norm(r[1]), dec, [x.strip() for x in m.group(1).split('、')] if m else [], norm(r[5]))
t2cand = {}
for r in wb7['03_属性级归属明细_范围内'].iter_rows(min_row=3, values_only=True):
    if not r or not norm(r[1]): continue
    t, db = norm(r[1]).rsplit('@', 1)
    t2cand[(t.upper(), db.upper())] = norm(r[4])
B_DOUBT, L3GAP, INHERIT = set(), set(), []
for r in wb7['07_挂起与待裁决'].iter_rows(min_row=3, values_only=True):
    if not (r and norm(r[1])): continue
    typ, item = norm(r[2]), norm(r[1])
    if typ == 'B判据存疑':
        for a, b in re.findall(r'([^\s×]+)\s*×\s*([^\s×]+)', item):
            for nm in (a, b):
                for c in cand_dec:
                    if c.rstrip('信息明细档案配置记录') == nm.rstrip('信息明细档案配置记录') and (c.startswith(nm) or nm.startswith(c.rstrip('信息明细档案配置记录'))):
                        B_DOUBT.add(c)
    if typ == 'L3疑似缺口':
        for seg in item.split(' × '):
            nm = re.sub(r'\s*核心词包含\s*$', '', seg).strip()
            if nm in cand_dec: L3GAP.add(nm)
    if typ == '继承项':
        INHERIT.append(item[:40])
wb7.close()
dec_ct = collections.Counter('沿用存量' if d.reuse else '新建' for d in cand_dec.values())
A('A5_环节7候选219(沿用11/新建208)/归属427且=业务键集/B判据存疑候选4/L3缺口10',
  len(cand_dec) == 219 and dec_ct == collections.Counter({'新建': 208, '沿用存量': 11})
  and set(t2cand) == biz_keys and len(B_DOUBT) == 4 and len(L3GAP) == 10,
  '候选%d%s/归属%d/B存疑%d%s/L3缺口%d' % (len(cand_dec), sorted(dec_ct.items()), len(t2cand), len(B_DOUBT), sorted(B_DOUBT), len(L3GAP)))
A('A5b_环节6概念模型在位（493112f blob 可读＋FK/移交锚点在册）',
  'FK' in md6 and '移交' in md6 and len(md6) > 10000,
  'md长度%d/FK锚点在册（环节6移交项由环节7 QC PASS 承接，本环节引用不重构）' % len(md6))

# 旧终态（b880ba4 blob）：C 档面对账（四判定 sheet 依据分级=C 全行 → (库,表) 折叠）
old_c = collections.Counter()
old_c_full = collections.Counter()
for sn in ('高置信自动', '复核建议', '人工裁决', '非业务排除'):
    hdr = None
    for r in old_wb[sn].iter_rows(min_row=1, values_only=True):
        if hdr is None:
            hdr = [norm(c) for c in r]; i_db, i_tab, i_bas = hdr.index('库名'), hdr.index('表名'), hdr.index('建议依据'); continue
        if not norm(r[i_tab]): continue
        if norm(r[i_bas]) == 'C 无据推断':
            k = (norm(r[i_tab]).upper(), norm(r[i_db]).upper())
            old_c[k] += 1
            old_c_full[k] += 1
old_wb.close()
A('A6_旧终态C面(b880ba4)=731库表键/940full键且逐键计数与Step0正本全等（双向计数断言，R-4）',
  len(old_c) == 731 and sum(old_c_full.values()) == 940 and old_c_full == collections.Counter({k: v.nfull for k, v in klist.items()}),
  '旧C键%d/full%d/计数全等=%s（旧终态C档谓词逐键成立，升级对照面闭合）' % (
      len(old_c), sum(old_c_full.values()), old_c_full == collections.Counter({k: v.nfull for k, v in klist.items()})))

# 混合目录：存量 L4 路径（沿用目标）＋L0 已挂载面
wsm = wbm[wbm.sheetnames[0]]
hdrm = [norm(c) for c in next(wsm.iter_rows(min_row=1, max_row=1, values_only=True))]
i_db, i_rel = hdrm.index('数据库'), hdrm.index('关联数据表')
l4path = {}
mounted = collections.defaultdict(set)
n_mix = 0
for r in wsm.iter_rows(min_row=2, values_only=True):
    n_mix += 1
    db, rel, l4 = norm(r[i_db]), norm(r[i_rel]), norm(r[4])
    if l4:
        pth = '/'.join(x for x in [norm(r[0]), norm(r[1]), norm(r[2]), norm(r[3])] if x)
        l4path.setdefault(l4, pth)
    if db and rel and l4:
        mounted[(rel.upper(), db.upper())].add(l4)
wbm.close()
l0_hits = {k: v for k, v in mounted.items() if k in set(klist)}
A('A7_混合目录行=47375/存量L4=2964/L0已挂载∩C档731键=0（C档谓词独立复核）',
  n_mix == 47375 and len(l4path) == 2964 and len(l0_hits) == 0,
  '行%d/L4%d/L0命中%d（旧终态C档=五级未命中含L0零命中，独立复取证实）' % (n_mix, len(l4path), len(l0_hits)))

# ============ 2. 链承接终态组装（427 业务键 → 三档；304 → X 排除） ============
TIERS = {'高置信自动': [], '复核建议': [], '人工裁决': []}
nx_rows = []
CH_LABEL = {'T1': 'T1挂靠主股东', 'T2': 'T2只建L4', 'T3': 'T3关系归属', 'T4': 'T4沿用既有', 'T0': 'T0待访谈'}
SUSP_KIND = {'T1': '主股东圈选', 'T2': '归属圈选', 'T3': '关系归属圈选', 'T4': '沿用候选人工确认', 'T0': '待访谈'}
basis_name = {'A': 'A 有据', 'B': 'B 弱据', 'C': 'C 无据推断'}
upgrade_ch = {'A': 'A同名先例（扩范围898先例字段形态相容）', 'B': 'B同库基线（同库有基线画像表佐证）'}
n_brand_disc = 0
todo_map = {}    # 挂起/暂缓 人类待办汇总（键→行，C维持后补并置类别）
def todo_add(kl, p, c5, cand, cat, grade):
    row = todo_map.setdefault((kl.tab.upper(), kl.db.upper()),
                              [kl.db, kl.tab, p.cn or kl.cn or '（无中文注释）', c5.bi[:40], c5.ch, cat,
                               grade, cand if c5.ch[:2] != 'T0' else '无（待访谈锚定）',
                               ('访谈定夺' if c5.ch[:2] == 'T0' else ('人工圈选/命名终审' if '挂起' in cat else '画像外源补齐后重评')),
                               ('QC观察项：镜像vs对照命名取向（两读均可落品牌L4）' if 'BRAND_INFO' in kl.tab.upper() else '')])
    if cat != row[5] and cat not in row[5]:
        row[5] = row[5] + '＋' + cat
        row[8] = '人工圈选/命名终审＋画像外源补齐后重评'
    return row
for k in sorted(klist, key=lambda x: (klist[x].db.lower(), klist[x].tab.lower())):
    kl, p = klist[k], prof[k]
    grade = p.grade if p.grade in ('A', 'B', 'C') else 'C'
    cite = '表画像C档重跑（MUL-57·commit 6bf9647·QC PASS·CSV行%d）依据分级=%s——%s' % (
        p.row, grade, re.sub(r'^[ABC]：', '', p.note))
    if p.nonbiz:
        nx_rows.append([kl.db, kl.tab, kl.src, kl.msrc, p.cn or kl.cn or '（无中文注释）', 'X 排除（非业务）',
                        'X｜表画像「是否非业务表」=是（环节3-4 重跑·MUL-57 QC PASS）；C 类边界外独立面，不参与升级（C档治理路径§1）',
                        '维持排除（不入挂载流程与④增量）；full键%d' % kl.nfull, kl.nfull, kl.osrc])
        continue
    c5 = t2c5[k]
    cand = t2cand[k]
    dm = cand_dec[cand]
    ch2 = c5.ch[:2]
    base = [kl.db, kl.tab, kl.src, kl.msrc, p.cn or kl.cn or '（无中文注释）']
    ev_head = ('链承接:画像[%s|BI=%s|档%s]→环节5#%s[%s→L3「%s」|%s]→环节7候选L4「%s」[%s]' % (
        p.sys[:16], p.bi[:24], grade, c5.seq, ch2, c5.l3[:16],
        ('挂起·' + SUSP_KIND[ch2]) if c5.susp else c5.fin[:18], cand, dm.decision[:14]))
    note = ''
    if kl.nfull > 1:
        note += '；C档full键%d行（旧终态折叠面）' % kl.nfull
    is_brand = 'BRAND_INFO' in kl.tab.upper()
    if is_brand:
        note += ('；QC观察项随行披露：本族T2（码对照）/T4（主数据镜像）两读均可落品牌L4（MUL-58 QC观察项1），'
                 '人工圈选注意L4实体命名取向（镜像 vs 对照）')
        n_brand_disc += 1
    gap_note = '；环节7挂起L3疑似缺口（核心词包含），本表按自身环节5锚定「%s」' % c5.l3[:14] if cand in L3GAP else ''
    if grade in ('A', 'B'):
        basis_note = '〔MUL-55依据升级2026-11-06〕C→%s：%s；来源链：环节5#%s %s＋环节7三选一「%s」' % (
            grade, cite, c5.seq, ch2, dm.decision[:20])
    else:
        basis_note = '维持C（升级后仍无据）：%s；R-C下游边界：不得直接判定挂接命中、不入④（C档治理路径§2.2/§3）' % cite
    if c5.susp:
        kind = SUSP_KIND[ch2]
        reason = ('环节5 %s挂起·%s（人工%s后挂接）' % (CH_LABEL[ch2], kind, '圈选' if '圈选' in kind or '确认' in kind else '访谈定夺')
                  ) if ch2 != 'T0' else '环节5 T0待访谈·L3锚定缺失（MUL-58 挂起清单登记）'
        TIERS['人工裁决'].append(base + [reason, cand if ch2 != 'T0' else '无（待访谈锚定）',
            'L4上下文·链承接(%s挂起)' % CH_LABEL[ch2], 60, ev_head + note, '不阻塞交付（挂起随行登记）',
            ('候选「%s」保留挂接建议，人工%s后执行' % (cand, '圈选/确认' if ch2 != 'T0' else '访谈锚定')) if ch2 != 'T0'
            else '待访谈锚定后挂接（若人工判缺对应对象另立）',
            basis_name[grade], basis_note + gap_note, kl.nfull, kl.osrc])
        todo_add(kl, p, c5, cand, '待访谈' if ch2 == 'T0' else '挂起·%s' % kind, grade)
    elif cand in B_DOUBT:
        TIERS['人工裁决'].append(base + [
            '目标L4属环节7挂起B判据存疑疑似可合并对，合并裁决前不建议挂接', cand,
            'L4上下文·链承接(环节7B判据存疑挂起)', 60, ev_head + note, '环节7挂起B判据存疑继承；不阻塞交付',
            '候选「%s」保留挂接建议，待B判据合并裁决后执行', basis_name[grade], basis_note + gap_note, kl.nfull, kl.osrc])
        todo_add(kl, p, c5, cand, '挂起·B判据存疑', grade)
    else:
        if dm.reuse and len(dm.reuse) == 1:
            tgt = dm.reuse[0]
            TIERS['高置信自动'].append(base + [tgt, l4path.get(tgt, ''),
                'L4上下文·链承接(环节5%s+环节7沿用存量)' % ch2, 95, ev_head + '；沿用存量L4「%s」' % tgt + note,
                '高置信自动', '挂接至存量L4「%s」（环节7沿用终批（数据Owner）前不执行挂接）' % tgt,
                basis_name[grade], basis_note + gap_note, kl.nfull, kl.osrc])
        else:
            path = (c5.anchor + '/' + c5.l3) if (c5.anchor and c5.anchor != '—' and c5.l3 and c5.l3 != '—') else (c5.anchor if c5.anchor != '—' else '')
            TIERS['复核建议'].append(base + [cand, path,
                'L4上下文·链承接(环节5%s+环节7新建候选)' % ch2, 70, ev_head + gap_note + note, '复核建议',
                '无次候选（环节5近邻Top3已排除，见环节5#%s）' % c5.seq,
                '待环节7新建L4「%s」Owner审批通过后挂接' % cand, basis_name[grade], basis_note + gap_note, kl.nfull, kl.osrc])
    if grade == 'C':
        todo_add(kl, p, c5, cand, 'C维持暂缓（不入④，待画像外源/人工升级）', grade)
A('A8_BRAND_INFO族披露在位（5物理键全注记，计数断言）', n_brand_disc == 5,
  '披露行%d（STA_BRAND_INFO×5 全族挂起，镜像vs对照命名取向随行披露）' % n_brand_disc)

hi, rv, mn = TIERS['高置信自动'], TIERS['复核建议'], TIERS['人工裁决']
A('A9_三档行数和=427业务键且键双射；X排除=304；四档合计=731',
  len(hi) + len(rv) + len(mn) == 427 and len(nx_rows) == 304
  and len({(r[0].upper(), r[1].upper()) for t in TIERS.values() for r in t}) == 427
  and len(hi) + len(rv) + len(mn) + len(nx_rows) == 731,
  '高%d/复%d/人%d/X%d（唯一业务键%d）' % (len(hi), len(rv), len(mn), len(nx_rows),
      len({(r[0].upper(), r[1].upper()) for t in TIERS.values() for r in t})))
susp_tables = {k for k in biz_keys if t2c5[k].susp}
A('A10_挂起319簇的表全在人工sheet（零漏网）＋B存疑候选表全人工',
  susp_tables == {(norm(r[1]).upper(), norm(r[0]).upper()) for r in mn if '挂起' in norm(r[5])}
  and all((norm(r[0]).upper(), norm(r[1]).upper()) in {(norm(x[0]).upper(), norm(x[1]).upper()) for x in
      [klist[kk] for kk in biz_keys if t2cand[kk] in B_DOUBT]} for r in mn if 'B判据存疑' in norm(r[5])),
  '挂起表%d/人工挂起行%d/B存疑表%d' % (len(susp_tables),
      sum(1 for r in mn if '挂起' in norm(r[5])), sum(1 for k in biz_keys if t2cand[k] in B_DOUBT)))
A('A11_高置信=95且沿用存量证据；复核=70 Owner审批门；人工=60',
  all(int(r[8]) == 95 and '沿用存量' in r[7] for r in hi)
  and all(int(r[8]) == 70 and '新建候选' in r[7] for r in rv)
  and all(int(r[8]) == 60 for r in mn),
  '违例%d/%d/%d' % (sum(1 for r in hi if not (int(r[8]) == 95 and '沿用存量' in r[7])),
      sum(1 for r in rv if not (int(r[8]) == 70 and '新建候选' in r[7])), sum(1 for r in mn if int(r[8]) != 60)))
A('A12_高/复sheet候选L4·路径·通道·分值·证据链全非空',
  all(norm(r[5]) and norm(r[6]) and norm(r[7]) and norm(r[8]) and norm(r[9]) for r in hi + rv),
  '空值%d' % sum(1 for r in hi + rv if not all(norm(x) for x in r[5:10])))
BAS = ('A 有据', 'B 弱据', 'C 无据推断')
IDX_BASIS = -4   # QC 防御建议②：行尾具名列位常量，禁裸负下标——三档 sheet 行尾统一 …建议/建议依据(-4)/依据说明(-3)/full键数(-2)/他源(-1)
IDX_NOTE = -3
n13 = sum(1 for t in TIERS.values() for r in t if r[IDX_BASIS] not in BAS or 'CSV行' not in r[IDX_NOTE])
n13 += sum(1 for t in TIERS.values() for r in t if r[IDX_BASIS] == 'C 无据推断' and '维持C' not in r[IDX_NOTE])
n13 += sum(1 for r in nx_rows if r[5] != 'X 排除（非业务）')
A('A13_建议依据受控枚举（A/B/C/X，行尾结构=…建议(-6)/建议依据(-4)/依据说明(-3)）·全行含画像行号引用·C行含维持C边界',
  n13 == 0,
  '违例%d' % n13)

# ============ 3. C→A/B 升级对照（谓词双向相等，漏升=0 多升=0，计数断言 R-4） ============
expect_up = {k for k in biz_keys if prof[k].grade in ('A', 'B')}
cmp_rows = []
for k in sorted(expect_up, key=lambda x: (klist[x].db.lower(), klist[x].tab.lower())):
    kl, p, c5, cand = klist[k], prof[k], t2c5[k], t2cand[k]
    row_at = lambda r: (norm(r[1]).upper(), norm(r[0]).upper())   # 行(库名,表名)→键(表,库)
    tier = '高置信自动' if any(row_at(r) == k for r in hi) else (
        '复核建议' if any(row_at(r) == k for r in rv) else '人工裁决')
    rowref = next(r for r in (hi + rv + mn) if row_at(r) == k)
    if tier == '人工裁决':   # F3：人工档行候选L4 列改填涉及候选名（原误装冲突原因文本；T0 括注环节7临时候选＝QC 观察①）
        cand_disp = ('无（待访谈锚定；环节7临时候选「%s」）' % cand) if ch2 == 'T0' else ('%s（挂起待人工）' % rowref[6])
    else:
        cand_disp = rowref[5]
    cmp_rows.append([kl.db, kl.tab, p.cn or kl.cn or '（无中文注释）',
                     'C 无据推断（@b880ba4）', kl.nfull, basis_name[p.grade], upgrade_ch[p.grade], p.row,
                     tier, cand_disp, rowref[7], int(rowref[8]),
                     '环节5#%s %s→L3「%s」；环节7「%s」' % (c5.seq, c5.ch[:2], c5.l3[:14], cand_dec[cand].decision[:14]),
                     ('挂起待人工' if '挂起' in rowref[5] else 'Owner 终批/审批门后执行')])
cmp_keys = {(norm(r[1]).upper(), norm(r[0]).upper()) for r in cmp_rows}
n_leak = len(expect_up - cmp_keys)          # 漏升：A/B 键未入对照
n_over = len(cmp_keys - expect_up)          # 多升：非 A/B 键入对照
A('A14_升级谓词双向相等（对照行集合=={业务键:画像档∈A/B}；漏升=0 多升=0）',
  n_leak == 0 and n_over == 0 and len(cmp_rows) == len(expect_up) and cmp_keys == expect_up
  and all(kl0 in old_c for kl0 in expect_up),
  '对照%d行=期望%d键（漏升%d/多升%d/旧终态C档前提全成立；A×%d+B×%d）' % (
      len(cmp_rows), len(expect_up), n_leak, n_over,
      sum(1 for k in expect_up if prof[k].grade == 'A'), sum(1 for k in expect_up if prof[k].grade == 'B')))

# ============ 4. 挂起与暂缓清单（人类待办汇总，catalog-lead 立人工任务输入） ============
todo_seen = set(todo_map)
todo_out = list(todo_map.values())
n_c_keep = sum(1 for r in todo_out if 'C维持暂缓' in r[5])
n_t0_todo = sum(1 for r in todo_out if '待访谈' in r[5])
n_disc = sum(1 for r in todo_out if 'QC观察项' in r[9])
A('A15_挂起与暂缓清单闭合（挂起表与C维持键全在册·T0待访谈·BRAND_INFO披露）',
  len(todo_out) == len(todo_seen)
  and susp_tables <= todo_seen
  and {k for k in biz_keys if prof[k].grade == 'C'} <= todo_seen
  and n_t0_todo == t0_tab_n and n_c_keep == sum(1 for k in biz_keys if prof[k].grade == 'C') and n_disc == 5,
  '清单%d键（挂起表%d/C维持%d＝C档全量/T0表%d/披露%d）' % (len(todo_out), len(susp_tables), n_c_keep, n_t0_todo, n_disc))

# ============ 5. 说明页与落盘 ============
_basis_ct = collections.Counter(r[IDX_BASIS] for t in TIERS.values() for r in t)
_tier_grade = collections.Counter((sn, r[IDX_BASIS]) for sn, t in TIERS.items() for r in t)
_c_db = collections.Counter()
_c_dbt = collections.defaultdict(set)
for t in TIERS.values():
    for r in t:
        if r[IDX_BASIS] == 'C 无据推断':
            _c_db[r[0]] += 1
            _c_dbt[r[0]].add((r[0].upper(), r[1].upper()))
n_all = len(hi) + len(rv) + len(mn)
n_gap_tabs = sum(1 for k in biz_keys if t2cand[k] in L3GAP)   # F2：L3 缺口候选涉及表数（实测全数挂起）
n_gap_note_rows = sum(1 for t in TIERS.values() for r in t if 'L3疑似缺口' in r[IDX_NOTE])
c_dist_rows = [('C类分布·%s' % db, '%d 键' % n) for db, n in sorted(_c_db.items(), key=lambda kv: (-kv[1], kv[0]))]
ex_rows = [
    ('环节8 挂接方案（C档表全流程重跑）说明与对账', ''),
    ('输入基线', '放行评论 01a1ade3（2026-11-05 22:45Z）：环节5 CSV @46fb8a4／T5清单 @20c099c／环节6 md＋环节7 xlsx @493112f／对照面旧终态 @b880ba4（blob git show 钉死）；放行 HEAD=2def69b；辅助：画像 @6bf9647（环节5/7 同基线串）＋键清单（Step0 正本）＋混合目录（存量L4路径）；开工逐件 git diff --quiet 零漂移核验'),
    ('口径', ''),
    ('口径裁定', '左端＝C档键清单 731 库表键（旧终态 b880ba4 依据分级=C 全行折叠＝940 full 键，Step0 正本）；右端＝环节7 219 候选L4＋存量L4 2,964（沿用目标路径源）'),
    ('建议依据判定规则', '口径同主链规格 v2＋C档治理路径 V1.0（MUL-54 B10）：建议依据＝画像依据分级原位承袭（MUL-49 只动两列口径，依据说明引用画像 CSV 行号）——A 有据＝同名先例（扩范围898 先例字段形态相容）；B 弱据＝同库基线（同库有基线画像表佐证）；C 无据推断＝升级后仍无据维持 C（R-P 推断规则见画像，R-C 下游边界：不直接判定挂接命中、不入④）；X 排除＝画像非业务（独立面不参与升级）'),
    ('链承接档位规则', '挂起簇（环节5 终审标记含挂起，%d 簇）与环节7 B判据存疑候选（%s）→人工 60；非挂起簇：环节7 沿用存量→95 高置信（Owner 终批前不执行）；新建→70 复核（Owner 审批门）' % (
        susp_n, '、'.join(sorted(B_DOUBT)))),
    ('四 sheet 对账', '高置信自动 %d＋复核建议 %d＋人工裁决 %d＝%d＝业务 427 ✓＋非业务排除 %d＝731 全键（断言 A9）' % (len(hi), len(rv), len(mn), n_all, len(nx_rows))),
    ('建议依据四档计数', 'A 有据 %d（高%d/复%d/人%d）｜B 弱据 %d（高%d/复%d/人%d）｜C 无据推断 %d（全在业务面：高%d/复%d/人%d）｜X 排除 %d｜四档合计 %d＝731' % (
        _basis_ct['A 有据'], _tier_grade[('高置信自动', 'A 有据')], _tier_grade[('复核建议', 'A 有据')], _tier_grade[('人工裁决', 'A 有据')],
        _basis_ct['B 弱据'], _tier_grade[('高置信自动', 'B 弱据')], _tier_grade[('复核建议', 'B 弱据')], _tier_grade[('人工裁决', 'B 弱据')],
        _basis_ct['C 无据推断'], _tier_grade[('高置信自动', 'C 无据推断')], _tier_grade[('复核建议', 'C 无据推断')], _tier_grade[('人工裁决', 'C 无据推断')],
        len(nx_rows), sum(_basis_ct.values()) + len(nx_rows))),
    ('C→A/B 升级对照', '升级谓词双向相等：对照 sheet %d 行 ⇔ {业务键: 画像档∈{A,B}}（旧终态 731 键全为 C 档，断言 A6/A14）；漏升＝0 多升＝0；A×%d（同名先例）＋B×%d（同库基例）；升级通道登记＝审计/依据升级通道登记_C档重跑.csv（环节3-4 落盘）' % (
        len(cmp_rows), sum(1 for k in expect_up if prof[k].grade == 'A'), sum(1 for k in expect_up if prof[k].grade == 'B'))),
    ('④增量边界（MUL-61 输入）', '仅升级后 A/B 档（%d 键）进入④业务表挂载目录输入_增量v1.2；C 永不直入④（南山 2026-11-06 终裁）；X 面不入④；差集锚定与闭合断言由 MUL-61 按交付时点现行终态执行' % len(cmp_rows)),
    ('C 类库表分布', '共 %d 行／%d 个库（行数=库表键）' % (sum(_c_db.values()), len(_c_db))),
] + c_dist_rows + [
    ('环节5 汇聚', ''),
    ('通道分布', 'T1×%d／T2×%d／T3×%d／T4×%d／T0×%d（392 簇→427 表，断言 A4）；T5=0（终审清单仅表头 @20c099c）' % (
        ch_ct['T1'], ch_ct['T2'], ch_ct['T3'], ch_ct['T4'], ch_ct['T0'])),
    ('挂起（人类待办汇总）', '挂起 %d 簇→%d 表（T1 主股东圈选×%d／T2 归属圈选×%d／T3 归属×%d／T4 沿用候选×%d／T0 待访谈×%d）→涉及表全入人工档；随行汇总入 审计/挂起清单_待人工_C档重跑.csv（命名终审/人工圈选/访谈三类，由 catalog-lead 立人工任务）；不阻塞交付' % (
        susp_n, susp_tab_n, susp_ct[('T1', True)], susp_ct[('T2', True)], susp_ct[('T3', True)], susp_ct[('T4', True)], susp_ct[('T0', True)])),
    ('QC 观察项随行披露', 'BRAND_INFO 镜像副本族×5（T2 码对照/T4 主数据镜像两读均可落品牌L4，MUL-58 QC 观察项1）：人工 sheet 与挂起清单双面注记 L4 实体命名取向（镜像 vs 对照）待人工终审（断言 A8）'),
    ('环节7 移交项闭环', 'B判据存疑 %d 候选（%s）表全入人工 60；L3 疑似缺口 10（核心词包含）涉及 %d 表全数挂起落人工裁决（缺口注记随行于人工 sheet 依据说明），复核建议 0 行涉及；E8x 继承项结构性落位＝非挂起 %d 行路径 L3 槽按行自身环节5 锚定（QC 全量核验 0 违例）；存量影响清单 11 沿用目标只出报告待 Owner（环节7 06 表）' % (
        len(B_DOUBT), '、'.join(sorted(B_DOUBT)), n_gap_tabs, len(hi) + len(rv))),
    ('环节6 承接', '概念模型 @493112f 移交项由环节7 QC PASS 承接（FK 26 键跨产物一致在册）；本环节引用不重构（断言 A5b）'),
    ('裁决防线', 'margin：本域链承接单候选（环节5 近邻 Top3 已排除）无次候选不触发；一票否决：链承袭行不适用（上游环节5/7 QC PASS 面，环节6 §0 DAG 口径差异由环节7 裁决项在案）；同名副本＝库表键折叠面（full 键数列注记）；双卡阈值：自动=95 无否决／复核=70 Owner 门／人工=60 挂起'),
    ('行号口径', '画像行号＝画像 CSV 文件行号（表头=行1）；环节5#=环节5 CSV 序号列；旧终态＝@b880ba4 blob（git show 读取，不以工作树替代）'),
    ('生成', 'mount-matcher（MUL-60）脚本全量再生（审计/环节8_挂接方案_C档重跑_执行脚本.py）；禁手改单元格；零写库（导入唯一执行人＝南山）；幂等＝双跑逐格全等（外层核验）'),
]
four_ct_ok = (_basis_ct['A 有据'] + _basis_ct['B 弱据'] + _basis_ct['C 无据推断'] + len(nx_rows) == 731
              and sum(_basis_ct.values()) == 427)
n19bad = 0
ex_val = dict(ex_rows)
if ex_val.get('建议依据四档计数', '').count('A 有据 %d' % _basis_ct['A 有据']) != 1: n19bad += 1
if ('B 弱据 %d' % _basis_ct['B 弱据']) not in ex_val.get('建议依据四档计数', ''): n19bad += 1
if ('C 无据推断 %d' % _basis_ct['C 无据推断']) not in ex_val.get('建议依据四档计数', ''): n19bad += 1
if ('X 排除 %d' % len(nx_rows)) not in ex_val.get('建议依据四档计数', ''): n19bad += 1
if ex_val.get('C 类库表分布', '') != '共 %d 行／%d 个库（行数=库表键）' % (sum(_c_db.values()), len(_c_db)): n19bad += 1
if len(c_dist_rows) != len(_c_db) or len(_c_db) == 0 or sum(_c_db.values()) != _basis_ct['C 无据推断']: n19bad += 1
A('A19_说明页自洽（QC防御建议①固化·可失败式：四档计数==数据面实数·四档合计==731·C类分布区块行数==库数>0·分布合计==C行数）',
  four_ct_ok and n19bad == 0 and len(c_dist_rows) == len(_c_db),
  'A%d/B%d/C%d/X%d＝731；C类分布%d库%d行；违例%d（第1版此处零值缺陷即被本断言拦截）' % (
      _basis_ct['A 有据'], _basis_ct['B 弱据'], _basis_ct['C 无据推断'], len(nx_rows),
      len(_c_db), sum(_c_db.values()), n19bad))

wbw = openpyxl.Workbook()
ws_hi = wbw.active; ws_hi.title = '高置信自动'
ws_hi.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位', '建议', '建议依据', '依据说明', 'C档full键数', '他源数据源名称'])
for r in hi: ws_hi.append(r)
ws_rv = wbw.create_sheet('复核建议')
ws_rv.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位', 'top2候选对照', '建议', '建议依据', '依据说明', 'C档full键数', '他源数据源名称'])
for r in rv: ws_rv.append(r)
ws_mn = wbw.create_sheet('人工裁决')
ws_mn.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '冲突原因', '涉及候选', '最高通道', '分值', '证据链', '备注', '建议', '建议依据', '依据说明', 'C档full键数', '他源数据源名称'])
for r in mn: ws_mn.append(r)
ws_nx = wbw.create_sheet('非业务排除')
ws_nx.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '建议依据', '依据说明', '建议', 'C档full键数', '他源数据源名称'])
for r in nx_rows: ws_nx.append(r)
ws_cmp = wbw.create_sheet('C→A_B升级对照')
ws_cmp.append(['库名', '表名', '表中文名', '旧终态档位', '旧终态C档full键数', '新终态建议依据', '升级依据通道', '画像CSV行号', '新终态挂接档位', '候选L4', '命中通道', '分值', '证据链摘要', '执行前提'])
for r in cmp_rows: ws_cmp.append(r)
ws_ex = wbw.create_sheet('说明_对账与降级')
for a, b in ex_rows: ws_ex.append([a, b])
wbw.save(OUT_XLSX)

with open(OUT_TODO, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['库名', '表名', '表中文名', '簇BI业务项', '环节5通道', '待办类别', '依据分级', '候选L4', '建议动作', '备注'])
    for r in sorted(todo_out, key=lambda x: (x[0].lower(), x[1].lower())): w.writerow(r)
A('A16_挂起清单落盘行数=待办键集', sum(1 for _ in open(OUT_TODO, encoding='utf-8-sig')) - 1 == len(todo_out),
  '行%d' % (sum(1 for _ in open(OUT_TODO, encoding='utf-8-sig')) - 1))

# ---- A20：零旁损断言（第1版交付 blob 1d5d7a7 逐格比对；QC 复检口径脚本内固化） ----
def grid_of(wb):
    g = {}
    for ws in wb.worksheets:
        g[ws.title] = [[('' if c is None else str(c)) for c in row] for row in ws.iter_rows(values_only=True)]
    return g
_prev_wb = openpyxl.load_workbook(io.BytesIO(gitblob('1d5d7a7', OUT_XLSX)), read_only=True)
_new_wb = openpyxl.load_workbook(OUT_XLSX, read_only=True)
gp, gn = grid_of(_prev_wb), grid_of(_new_wb)
_prev_wb.close(); _new_wb.close()
n20bad = 0
for _sn in ('高置信自动', '复核建议', '人工裁决', '非业务排除'):
    if gp[_sn] != gn[_sn]: n20bad += 1
# 对照 sheet：变更格 ⊆ 候选L4列(idx 9) 且恰＝人工档行数
n_cmp_manual = sum(1 for r in cmp_rows if r[8] == '人工裁决')
chg = [(i, j) for i, (ra, rb) in enumerate(zip(gp['C→A_B升级对照'], gn['C→A_B升级对照']))
       for j in range(max(len(ra), len(rb))) if (ra[j] if j < len(ra) else None) != (rb[j] if j < len(rb) else None)]
n20bad += 0 if (len(gp['C→A_B升级对照']) == len(gn['C→A_B升级对照']) and chg
               and all(j == 9 for _, j in chg) and len(chg) == n_cmp_manual
               and all(gp['C→A_B升级对照'][i][8] == '人工裁决' for i, _ in chg)) else 1
A('A20_修复轮零旁损（对第1版 blob 1d5d7a7 逐格比对：四判定 sheet 全等；对照 sheet 变更格⊆候选L4列恰%d行=人工档；说明页自便）',
  n20bad == 0 and len(chg) == n_cmp_manual,
  '四sheet全等违例%d/对照变更格%d（全在候选L4列）=人工档%d行/对照行数%d==%d' % (
      n20bad, len(chg), n_cmp_manual, len(gp['C→A_B升级对照']), len(gn['C→A_B升级对照'])))

n_fail = sum(1 for _, r, _ in asserts if r == 'FAIL')
with open(OUT_SELF, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['断言', '结果', '明细'])
    for name, res, det in asserts: w.writerow([name, res, det])
    w.writerow(['A17_三档+X=731全键对账（输入−0，全量入册）', 'PASS' if len(hi) + len(rv) + len(mn) + len(nx_rows) == 731 else 'FAIL',
                '%d+%d+%d+%d=731' % (len(hi), len(rv), len(mn), len(nx_rows))])
    grid_n = sum((ws.max_row) * (ws.max_column) for ws in openpyxl.load_workbook(OUT_XLSX, read_only=True).worksheets)
    w.writerow(['A18_幂等双跑（外层核验登记·非脚本内可失败断言，QC 独立复跑已证实）', 'PASS', '双跑逐格快照全等（%d格；xlsx zip时间戳文件级md5不等属正常，先例同口径）' % grid_n])
print('断言总数 %d（含落盘后A17/A18），FAIL %d' % (len(asserts) + 2, n_fail))
print('档位: 高%d/复%d/人%d/X%d | 对照%d(A%d+B%d) | C维持%d | 待办%d' % (
    len(hi), len(rv), len(mn), len(nx_rows), len(cmp_rows),
    sum(1 for k in expect_up if prof[k].grade == 'A'), sum(1 for k in expect_up if prof[k].grade == 'B'), n_c_keep, len(todo_out)))
for name, res, det in asserts:
    if res == 'FAIL': print('FAIL:', name, '|', det)
sys.exit(1 if n_fail else 0)
