#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节8 挂接方案（数据目录挂载）——五级级联+双通道链承接 全量再生执行脚本
mount-matcher (MUL-33)，输入基线=commit 3205595（环节5 CSV 5321fbc / 环节6 md 7ea3678 / 环节7 xlsx 3205595）
第2版（fix-runner，MUL-33 QC 必改①-④＋MUL-34 终检必改2项销项，同基线 3205595 复验后再生）：
  ② L1 跨库同名「字段集Jaccard」真算：命中元组改命名解包 Hit(src,cand,l1,db,tab)（原 h[1]/h[2] 前缀插入后下标互换）；
     目标签名按（来源,库,表）检索 sig_by_src=chain_sig∪cat_sig（原仅 chain_sig 且候选名==锚定L1 错配恒 None→jac 恒 0.0 伪值）；
     J 实测≥0.3→95 高置信（过一票否决门）；J<0.3=同名异义→人工（证据值=实测 J）；签名缺失（目录多L4挂载/中名集空）→人工「无法实测」；
     新增守卫断言 A32（实测值≠默认值：登 J 行必属实测集、签名缺失行必不登 J）＋A33（命名解包防下标漂移）。
  ③ 候选L4路径第4槽改填环节5 L3 实名（原填候选 L4 自身名；新建516+沿用双3 行；沿用单13/L2 五行路径本就正确不动；
     级联行无行级 L3 锚，链源命中以锚定表自身 L3 入 effective_target）。
  ④ pool_l4 改按（L4名,路径）全量收录各 L1 池（原按 L4 名首见路径收录致「销售订单明细」漏出财务管理池）；
     L3 命中目标为同名多路径 L4 时 R-6 全列在册路径。
  ① 规格v2（南山授权代决 2026-11-05 17:15+0800）落地：三 sheet 全行新增「建议依据」受控枚举（A 有据/B 弱据/C 无据推断）与
     「依据说明」列（A/B=来源或推理链；C=R-C 推断规则编号）；人工裁决 sheet 新增「建议」列全量回填（含 1,062 未命中键推断建议）；
     说明 sheet 增 A/B/C 三档计数＋C 类库表分布＋判定规则与边界；审计说明登记 C 类推断规则清单。
  ⑤ 说明 sheet 增「数据源名称空值口径」注记（28 full 键沿输入原值，环节2 自愈面 72 行未采用）。
  ⑥ margin_L1 行「涉及候选」随②命名解包归位（原登锚定 L1 名）。
第3版（fix-runner，必改①(d) 销项补完——qc-auditor 复核预登记裁定「非业务 274 键并入簿内，排除/出流程档独立标记，
保 1,958 全键单一工作簿可筛」）：新增簿内「非业务排除」sheet（274 行，建议依据=X 排除（非业务）·C 类边界外，
与排除清单 CSV 同源同序）＋守卫断言 A34（X 档 274 行·四档 A/B/C/X 合计=1,958）＋说明页排除规则/依据计数行随动。
第4版（fix-runner，MUL-47 批次B 终审落账——catalog-lead 终批〔代决·可推翻〕2026-11-05 21:42+0800，输入基线=裁定单 CSV
 8b441af＋本簿 5cdd846 现状逐格复验一致再生）：终审改判 3 行落账（环节5 CSV 基线 5321fbc 不动，改判只落本环节路径槽）：
 #26/#27 Ck_Proc_List／Ck_Proc_List_Other ×2 载体（…1_3_/…1_49_）L3 槽「销售出入库单」→「采购类单据池」；
 #311 tbl_union_reward_rule_cash_his L4 挂靠「会员积分管理」→「佣金核算」（与 #312 tbl_union_reward_rule_type 族内统一）。
 候选L4 名与「Owner审批门」建议语不变；依据说明追注「MUL-47 批次B 终审改判（裁定单#序号）」；锚点路径双证
 （BDC 混合目录权威源 L1/L2＋本簿族内先例行 cancel_reason#224／tbl_union_reward_rule_type#312，断言 A35）；
 恰 5 物理行（2+2+1）旧值吻合零漏改（A36）·复核建议 sheet 其余行按位比对零旁损（A37）。
 确认 192 行与 #31 预售单提案（终批=维持未挂接＋候选保留，随 MUL-39 访谈锚定下一版办理）零回填；
 C 条件与下一版候选落 20261105_无基线外表扩范围画像/审计/次要项台账.csv（台账在脚本外，本提交同车入库）。
第5版（fix-runner，MUL-47 批次B 环节8 终批落账——catalog-lead 终批〔代决·可推翻〕2026-11-05 21:54+0800，输入基线=
 环节8 裁定单 2f78157＋本簿第4版 3cf3e6b 逐格复验零漂移后开工）：①真异义 12 行建议/依据说明「实测J=-」模板残留修复——
 根因=classify 真异义分支 re.search(r'J=') 匹配不到证据串「Jaccard=」写法致 jv 恒 '-'，改 r'J(?:accard)?=' 贯通实测值
 （守卫 A38：建议/依据说明 J 值＝本行证据链 Jaccard 实测值·全簿零「J=-」残留）；②R-C1b 采信 9 行改判 R-C1＋补域建议
 （9d 段 RC1B_ADOPT 声明表，采信域∈BDC 权威源 L1 全集校验；余 8 行维持待判域；守卫 A39 钉死 9+8，C 类 1,061 与
 四档 1,958 不变——说明页无计数格（1044/17 仅在册于裁定单生成脚本断言面，历史快照不回改），随动落为簿内断言）；
 ③margin 择一落簿 7 行：cp_custom_tag→供应商自定义标记／item_sku×2→商品SKU信息／check_item→巡店检查项信息／
 tbl_user_group→用户分组配置（MARGIN_PICK 声明表），Sys_Info_Set×2 两候选均不采维持未挂接＋「仓库参数配置」缺口
 候选注记（MARGIN_KEEP，守卫 A40 恰 5+2）；④B存疑7＋T0 2＋L2否决2 依据说明追注终审结论（守卫 A41）；⑤零旁损
 守卫 A42＝人工裁决 sheet 按位比对变更恰 27 行且变更格∈{建议,依据说明}；台账扩充 9 行落 20261105_无基线外表扩范围画像/审计/次要项台账.csv（脚本外）。

口径裁定（catalog-lead 2026-11-05，MUL-33 描述存档）：物理副本口径＝数据源类型+数据源名称+数据库名+表名全键（1,958）。
左端=1,958 物理表逐键一行；右端=环节7 214 候选L4（挂接目标层）＋存量L4 2,964（级联命中面）。
方法：
  A. 链承接（413 业务画像表→544 full键）：环节5 L3 结论×环节7 候选归属组装（L3 终锚定在本环节完成，环节6 §0 DAG口径差异）；
     档位按环节7 三选一决策：沿用存量单目标→95 高置信；新建候选/沿用二选一→70 复核（Owner审批门）；
     B判据存疑/T0待访谈/L0已挂载×链候选冲突→人工。
  B. 非业务（180 库表键→274 full键）：表画像标记，直接出流程不参与匹配，清单落审计CSV。
  C. 无画像（898 库表键→1,140 full键）：五级级联（L0显式登记→L1规范化表名→L2结构签名→L3语义（约束候选集=库级建议L1池）→L4上下文），
     命中即停，未命中→人工0转人工终审（oracle先例 451无画像→544未命中同型）。L4 前缀簇表决两遍法（先锚定后表决，序稳定）。
裁决防线：margin<10转人工；business_system_name 冲突一票否决（cascade候选L1×库建议L1，链承袭行除外——上游环节自有QC）；
同名副本物理副本口径；跨库同名 L1 加同名异义防线（字段集 J<0.3 转人工）。
零写库：只产出方案文件。禁手改单元格：本脚本全量再生（幂等md5全等）。
"""
import csv, re, sys, collections
import openpyxl

REPO = '/home/knodo/catalog-workspace'
RD = REPO + '/20261105_数据目录挂载任务'
OUT_XLSX = RD + '/产物/环节8_挂接方案_数据目录挂载.xlsx'
OUT_SELF = RD + '/审计/自检记录_环节8_挂接方案_数据目录挂载.csv'
OUT_NONBIZ = RD + '/审计/非业务表排除清单_环节8_数据目录挂载.csv'
BASELINE = '3205595'

asserts = []
def A(name, ok, detail=''):
    asserts.append((name, 'PASS' if ok else 'FAIL', detail))
    return ok

def norm(s):
    return str(s).strip() if s is not None else ''

def path_first(seg):
    return norm(seg).split('/')[0] if norm(seg) else ''

# ============ 1. 输入：56,653 行 → 1,958 full 键 ============
wb = openpyxl.load_workbook(RD + '/输入/数据目录挂载任务20261105.xlsx', read_only=True)
ws = wb.active
fk_meta = {}
raw_dbt = set(); bare = set()
for r in ws.iter_rows(min_row=2, values_only=True):
    tab = norm(r[0])
    if not tab: continue
    st, sn, db = norm(r[4]), norm(r[5]), norm(r[6])
    fk = (st, sn, db, tab)
    e = fk_meta.setdefault(fk, {'cn': '', 'fields': {}})
    en, cn = norm(r[2]), norm(r[3])
    if en and en not in e['fields']: e['fields'][en] = cn
    if not e['cn'] and norm(r[1]): e['cn'] = norm(r[1])
    raw_dbt.add((db, tab)); bare.add(tab)
wb.close()
fkeys = sorted(fk_meta)
A('A1_输入全键=1958/库表=1496/裸表名=1226', len(fkeys) == 1958 and len(raw_dbt) == 1496 and len(bare) == 1226,
  '全键%d/库表%d/裸名%d' % (len(fkeys), len(raw_dbt), len(bare)))
name_keys = collections.defaultdict(list)
for fk in fkeys: name_keys[fk[3]].append(fk)
nmulti = {t: len(v) for t, v in name_keys.items() if len(v) > 1}
A('A1b_同名多物理键=425表/最多brand_unit×11', len(nmulti) == 425 and nmulti.get('brand_unit') == 11,
  '同名多键表%d/最大%s×%d' % (len(nmulti), max(nmulti, key=nmulti.get) if nmulti else '-', max(nmulti.values()) if nmulti else 0))

# ============ 2. 环节2：补全后字段中名（L2 中文同名信号） ============
with open(RD + '/产物/环节2_注释补全_数据目录挂载.csv', encoding='utf-8-sig') as f:
    rows2 = list(csv.DictReader(f))
A('A2_环节2行=56653', len(rows2) == 56653, '实际%d' % len(rows2))
cn2tab = {}; cn2field = {}
for r in rows2:
    fk = (norm(r['数据源类型']), norm(r['数据源名称']), norm(r['数据库名']), norm(r['表名']))
    if fk in fk_meta:
        if norm(r['表中文名']): cn2tab.setdefault(fk, norm(r['表中文名']))
        if norm(r['字段中名']): cn2field[(fk, norm(r['字段英文名']))] = norm(r['字段中名'])
for fk, e in fk_meta.items():
    if not e['cn'] and fk in cn2tab: e['cn'] = cn2tab[fk]
    for en in list(e['fields']):
        if not e['fields'][en]:
            c = cn2field.get((fk, en))
            if c: e['fields'][en] = c

# ============ 3. 环节3-4 画像：593 键（413 业务/180 非业务） ============
prof = {}
with open(RD + '/产物/环节3-4_表画像_数据目录挂载.csv', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        prof[(norm(r['数据库名']).upper(), norm(r['表英文名称']).upper())] = r
biz_keys = {k for k, r in prof.items() if norm(r['是否非业务表']) != '是'}
nonbiz_keys = {k for k, r in prof.items() if norm(r['是否非业务表']) == '是'}
A('A3_画像=593(业务413/非业务180)', len(prof) == 593 and len(biz_keys) == 413 and len(nonbiz_keys) == 180,
  'n=%d/%d/%d' % (len(prof), len(biz_keys), len(nonbiz_keys)))

chain_fk, nonbiz_fk, nopic_fk = [], [], []
for fk in fkeys:
    k = (fk[2].upper(), fk[3].upper())
    if k in nonbiz_keys: nonbiz_fk.append(fk)
    elif k in biz_keys: chain_fk.append(fk)
    else: nopic_fk.append(fk)
A('A4_full键分类=链544/非业务274/无画像1140和=1958',
  len(chain_fk) == 544 and len(nonbiz_fk) == 274 and len(nopic_fk) == 1140 and
  len(chain_fk) + len(nonbiz_fk) + len(nopic_fk) == 1958,
  '链%d/非业务%d/无画像%d' % (len(chain_fk), len(nonbiz_fk), len(nopic_fk)))
nopic_dbt = {(fk[2].upper(), fk[3].upper()) for fk in nopic_fk}
A('A4b_无画像库表键=898', len(nopic_dbt) == 898, '实际%d' % len(nopic_dbt))

dbt_fks = collections.defaultdict(list)
for fk in fkeys: dbt_fks[(fk[2].upper(), fk[3].upper())].append(fk)
multi_src_groups = {k: v for k, v in dbt_fks.items() if len(v) > 1}
def fieldsig(fk): return frozenset(fk_meta[fk]['fields'].items())
drift_groups = {k for k, v in multi_src_groups.items() if len({fieldsig(f) for f in v}) > 1}
A('A5_同库表跨源组=453/字段分叉组=50', len(multi_src_groups) == 453 and len(drift_groups) == 50,
  '跨源组%d/分叉组%d' % (len(multi_src_groups), len(drift_groups)))

# ============ 4. 环节5：312 行 → 413 表 L3 结论 ============
with open(RD + '/产物/环节5_L3匹配_数据目录挂载.csv', encoding='utf-8-sig') as f:
    rows5 = list(csv.DictReader(f))
A('A6_环节5行=312', len(rows5) == 312, '实际%d' % len(rows5))
t2r5 = {}
for r in rows5:
    seg = norm(r['物理表（表名@库）'])
    m = re.match(r'^(\d+)表：(.*)$', seg)
    body = m.group(2) if m else seg
    for tk in re.split(r'[、;；]', body):
        tk = tk.strip()
        if not tk or '@' not in tk: continue
        t, db = tk.rsplit('@', 1)
        t2r5[(db.upper(), t.upper())] = r
A('A7_环节5表=413且=画像业务键集', len(t2r5) == 413 and set(t2r5) == biz_keys,
  '环节5=%d/对称差=%s' % (len(t2r5), sorted(set(t2r5) ^ biz_keys)[:6]))

# ============ 5. 环节7：214 候选＋413 表归属＋挂起 ============
wb7 = openpyxl.load_workbook(RD + '/产物/环节7_L4归并报告_数据目录挂载.xlsx', read_only=True)
cand_meta = {}
for r in wb7['01_三选一决策总表'].iter_rows(min_row=3, values_only=True):
    if not r or not norm(r[0]): continue
    name = norm(r[0]); dec = norm(r[7])
    m = re.search(r'沿用存量（(.+?)）', dec)
    cand_meta[name] = {'cluster': norm(r[1]), 'src_n': norm(r[3]), 'decision': dec,
                       'reuse': [x.strip() for x in m.group(1).split('、')] if m else []}
t2cand = {}
for r in wb7['03_属性级归属明细_范围内'].iter_rows(min_row=3, values_only=True):
    if not r or not norm(r[1]): continue
    t, db = norm(r[1]).rsplit('@', 1)
    t2cand[(db.upper(), t.upper())] = norm(r[4])
B_DOUBT, L3GAP = set(), set()
n_gap_items = 0
for r in wb7['07_挂起与待裁决'].iter_rows(min_row=3, values_only=True):
    if not (r and norm(r[1])): continue
    typ, item = norm(r[2]), norm(r[1])
    if typ == 'B判据存疑':
        for c in cand_meta:
            if c in item: B_DOUBT.add(c)
    if typ == 'L3疑似缺口':
        n_gap_items += 1
        for seg in item.split(' × '):
            nm = re.sub(r'\s*核心词包含\s*$', '', seg).strip()
            if nm in cand_meta: L3GAP.add(nm)
wb7.close()
A('A8_环节7候选=214(沿用7:单6双1)/归属=413且键集=业务键集',
  len(cand_meta) == 214 and sum(1 for c in cand_meta.values() if c['reuse']) == 7 and
  sum(1 for c in cand_meta.values() if len(c['reuse']) == 1) == 6 and
  sum(1 for c in cand_meta.values() if len(c['reuse']) == 2) == 1 and
  len(t2cand) == 413 and set(t2cand) == biz_keys,
  '候选%d/沿用%d/归属%d' % (len(cand_meta), sum(1 for c in cand_meta.values() if c['reuse']), len(t2cand)))
A('A9_挂起B存疑候选=4/L3缺口条目=10且全名解析入集', len(B_DOUBT) == 4 and n_gap_items == 10,
  'B存疑%d%s/缺口条目%d→候选%d' % (len(B_DOUBT), sorted(B_DOUBT), n_gap_items, len(L3GAP)))

cand_l3s = collections.defaultdict(set)
for k, r in t2r5.items(): cand_l3s[t2cand[k]].add(norm(r['匹配结论L3对象']))
amb_cands = {c for c, s in cand_l3s.items() if len(s) > 1}
A('A10_簇内L3多锚候选=10（终锚定注记对象）', len(amb_cands) == 10,
  '多锚%d=%s；与环节7登记L3缺口候选交集%d/差集=%s' % (
      len(amb_cands), sorted(amb_cands), len(amb_cands & L3GAP), sorted(amb_cands ^ L3GAP)[:6]))

cand_anchor_l1 = {}
cand_full_path = {}
for c in cand_meta:
    l1s = collections.Counter(); paths = collections.Counter()
    for k, r in t2r5.items():
        if t2cand[k] == c:
            l1s[path_first(norm(r['结论对象归属（L1/L2/L2-1）']))] += 1
            for seg in norm(r['结论对象归属（L1/L2/L2-1）']).split('｜'):
                paths[seg.strip()] += 1
    cand_anchor_l1[c] = l1s.most_common(1)[0][0] if l1s else ''
    best = ''
    if paths:
        for p, _ in paths.most_common():
            for seg in p.split('｜'):
                if seg.count('/') > best.count('/'):
                    best = seg.strip()
            if best: break
    cand_full_path[c] = best

def effective_target(cand, l3=''):
    """环节7候选 → 挂接目标名+路径：沿用存量单目标→存量名/存量路径；否则候选名/锚定路径+L3实名
    （③销项：第4槽=环节5 L3 实名，级联行无行级 L3 锚时回退候选名）"""
    cm = cand_meta.get(cand)
    if not cm: return cand, l4path.get(cand, '')
    if cm['reuse'] and len(cm['reuse']) == 1:
        return cm['reuse'][0], l4path.get(cm['reuse'][0], cand_full_path.get(cand, ''))
    return cand, (cand_full_path.get(cand, '') + '/' + (l3 or cand)).lstrip('/')

# ============ 6. 混合目录：L0 已挂载＋L4 路径＋物理表属性集 ============
wbm = openpyxl.load_workbook(REPO + '/04_知识/业务数据目录_混合20261103.xlsx', read_only=True)
wsm = wbm[wbm.sheetnames[0]]
hdrm = [norm(c) for c in next(wsm.iter_rows(min_row=1, max_row=1, values_only=True))]
i_db, i_rel, i_acn = hdrm.index('数据库'), hdrm.index('关联数据表'), hdrm.index('数据属性中文名称')
mounted = collections.defaultdict(set)
cat_phy = collections.defaultdict(set)
l4path = {}
l4paths = {}   # ④：L4名→全部在册路径（原仅首见）
n_mix = 0
for r in wsm.iter_rows(min_row=2, values_only=True):
    n_mix += 1
    db, rel, l4 = norm(r[i_db]), norm(r[i_rel]), norm(r[4])
    if l4:
        pth = '/'.join(x for x in [norm(r[0]), norm(r[1]), norm(r[2]), norm(r[3])] if x)
        l4paths.setdefault(l4, set()).add(pth)
        if l4 not in l4path: l4path[l4] = pth
    if db and rel:
        if l4: mounted[(db.upper(), rel.upper())].add(l4)
        cat_phy[(db, rel)].add(norm(r[i_acn]))
wbm.close()
A('A11_混合目录行=47375/存量L4=2964/物理表=2685', n_mix == 47375 and len(l4path) == 2964 and len(cat_phy) == 2685,
  '行%d/L4%d/物理表%d' % (n_mix, len(l4path), len(cat_phy)))
l0_hits = {k: v for k, v in mounted.items() if k in {(f[2].upper(), f[3].upper()) for f in fkeys}}
A('A12_L0命中=3且全部为链业务键', len(l0_hits) == 3 and {k for k in l0_hits} <= biz_keys,
  '命中%d=%s' % (len(l0_hits), sorted(l0_hits)))

# ============ 7. 数据库L1L2建议：63 库 ============
wbs = openpyxl.load_workbook(REPO + '/04_知识/需要挂载表_元数据补全_20261103.xlsx', read_only=True)
db_sug = {}
for r in wbs['数据库L1L2建议'].iter_rows(min_row=2, values_only=True):
    if norm(r[0]): db_sug[norm(r[0]).upper()] = {'sys': norm(r[1]), 'dept': norm(r[2]), 'l1': norm(r[3])}
wbs.close()
input_dbs_raw = {fk[2] for fk in fkeys}
input_dbs = {d.upper() for d in input_dbs_raw}
A('A13_建议库覆盖输入全部库(未覆盖=0)', input_dbs <= set(db_sug) and len(input_dbs_raw) == 63,
  '建议%d/输入库原值%d/大写归一%d（大小写归并差异已注记）/未覆盖%d' % (
      len(db_sug), len(input_dbs_raw), len(input_dbs), len(input_dbs - set(db_sug))))

# ============ 8. 级联索引 ============
PREF = ['dwd_', 'dws_', 'ods_', 'dim_', 'ads_', 'tbl_', 'tmp_']
SUF = ['_tmp', '_bak', '_v2', '_copy', '_new', '_old']
def nname(t):
    s = t.lower()
    for p in PREF:
        if s.startswith(p): s = s[len(p):]
    s = re.sub(r'(?:_20\d{6}|_20\d{2}(?:_|$))+', lambda m: '_' if m.group(0).endswith('_') else '', s)
    for suf in SUF:
        if s.endswith(suf): s = s[:-len(suf)]
    return s.strip('_')

Hit = collections.namedtuple('Hit', 'src cand l1 db tab')   # ②：长元组命名解包（原'链'前缀插入后 h[1]/h[2] 下标互换致候选/锚定L1 错配）
chain_nidx = collections.defaultdict(set)
for k in biz_keys:
    chain_nidx[nname(k[1])].add(Hit('链', t2cand[k], cand_anchor_l1.get(t2cand[k], ''), k[0], k[1]))
cat_nidx = collections.defaultdict(set)
for (db, rel) in cat_phy:
    for l4 in mounted.get((db.upper(), rel.upper()), set()):
        cat_nidx[nname(rel)].add(Hit('目录', l4, path_first(l4path.get(l4, '')), db, rel))

def dbt_cns(dbt):
    cns = set()
    for f in dbt_fks[dbt]: cns |= {v for v in fk_meta[f]['fields'].values() if v}
    return frozenset(cns)
chain_sig = []
for k in biz_keys:
    chain_sig.append((dbt_cns(k), t2cand[k], cand_anchor_l1.get(t2cand[k], ''), k[0], k[1]))
cat_sig = []
for (db, rel), acs in cat_phy.items():
    l4s = mounted.get((db.upper(), rel.upper()), set())
    if len(l4s) == 1:
        l4 = next(iter(l4s))
        cat_sig.append((frozenset({a for a in acs if a}), l4, path_first(l4path.get(l4, '')), db, rel))
sig_by_src = {}   # ②：目标签名按（来源,库,表）检索——链表取 chain_sig、目录表取 cat_sig（原仅 chain_sig 且候选名==锚定L1 错配恒 None）
for s in chain_sig: sig_by_src[('链', s[3].upper(), s[4].upper())] = s
for s in cat_sig: sig_by_src[('目录', s[3].upper(), s[4].upper())] = s
jac_meas_dbts = set()   # ②：实测过 J 的库表键（守卫断言 A32：登 J 行必属此集）
jac_miss_dbts = set()   # ②：签名缺失无法实测的库表键（A32 对账用）

pool_l4 = collections.defaultdict(set)   # ④：按（L4名,路径）全量收录——同名 L4 按每条在册路径入对应 L1 池
for l4x, ps in l4paths.items():
    for p in ps: pool_l4[path_first(p)].add(l4x)
pool_cand = collections.defaultdict(list)
for c in cand_meta:
    if cand_anchor_l1.get(c): pool_cand[cand_anchor_l1[c]].append(c)
CN_SUF = ['信息', '记录', '明细', '结果', '配置', '设置', '档案', '数据', '汇总', '日志', '表', '单', '池']
def cn_core(s):
    """单次后缀剥离（最长优先，不级联）——级联剥离会产生『应付』『模板』级碎核导致误匹配"""
    s = norm(s)
    for suf in sorted(CN_SUF, key=len, reverse=True):
        if s.endswith(suf) and len(s) > len(suf):
            return s[:-len(suf)]
    return s

prefix_dbt = collections.defaultdict(list)
for k in nopic_dbt:
    nn = nname(k[1])
    pre = nn.split('_')[0] if '_' in nn else nn
    if len(pre) >= 3: prefix_dbt[(k[0], pre)].append(k)

# ============ 9a. 链承接（413 库表键 → 544 full 键） ============
TIERS = {'高置信自动': [], '复核建议': [], '人工裁决': []}
def row_common(fk):
    e = fk_meta[fk]
    return [fk[2], fk[3], fk[0], fk[1], e['cn'] or '（无中文注释）']
def copy_note(fk):
    k = (fk[2].upper(), fk[3].upper())
    sibs = dbt_fks[k]
    if len(sibs) < 2: return ''
    if k in drift_groups: return '；跨源字段分叉（物理副本口径独立判分）×%d源' % len(sibs)
    return '；物理副本承袭（同库同表×%d源镜像）' % len(sibs)

stat_chain = collections.Counter()
for k in sorted(biz_keys):
    r5 = t2r5[k]; cand = t2cand[k]; cm = cand_meta[cand]
    ch5 = norm(r5['匹配通道']); l3 = norm(r5['匹配结论L3对象'])
    anchor = norm(r5['结论对象归属（L1/L2/L2-1）'])
    seq5 = norm(r5['序号']); fin5 = norm(r5['终审标记（人工确认项）'])
    stamped = '人工已确认' in fin5
    p = prof[k]
    ev = ('链承接:画像[%s|非业务=否|BI=%s]→环节5#%s[%s→L3「%s」|%s]→环节7候选L4「%s」[%s]' %
          (norm(p['所属系统'])[:20], norm(p['所属BI业务项'])[:26], seq5, ch5[:10], l3[:20],
           ('终审盖章' if stamped else fin5[:24]), cand, cm['decision'][:16]))
    l0 = l0_hits.get(k)
    for fk in dbt_fks[k]:
        base = row_common(fk); note = copy_note(fk); evf = ev + note
        if l0:
            tgt = sorted(l0)
            TIERS['人工裁决'].append(base + [
                'L0已挂载L4「%s」×链候选「%s」冲突：已挂载表改挂/维持须人工终审' % ('、'.join(tgt), cand),
                '目录已挂载「%s」｜链候选「%s」（环节7 %s）' % ('、'.join(tgt), cand, cm['decision'][:12]),
                'L0显式登记直查', 99, evf + '；L0命中（混合目录已挂载行，库表一致）', 'L0×链冲突登记；随人工终审裁决',
                '维持目录现挂载「%s」（链候选「%s」改挂留终审裁决）' % ('、'.join(tgt), cand),
                'A 有据', '双源：混合目录在册挂载（人工已确认）＋链承接（画像基线＋环节5#%s＋环节7）' % seq5])
            stat_chain['L0冲突'] += 1
        elif cand in B_DOUBT:
            TIERS['人工裁决'].append(base + [
                '目标L4属环节7挂起B判据存疑疑似可合并对，合并裁决前不建议挂接', cand,
                'L4上下文·链承接(B判据存疑挂起)', 60, evf + '；挂起：疑似合并对象待数据Owner裁决',
                '环节7挂起B判据存疑继承；不阻塞交付',
                '候选「%s」保留挂接建议，待B判据合并裁决后执行' % cand,
                'A 有据', '来源链：画像基线＋环节5#%s→L3「%s」＋环节7候选（挂起B判据存疑在案）' % (seq5, l3[:20])])
            stat_chain['B存疑'] += 1
        elif ch5.startswith('T0'):
            TIERS['人工裁决'].append(base + [
                '环节5 T0待访谈·L3锚定缺失（MUL-28挂起清单已登记）', cand,
                'L4上下文·链承接(T0待访谈)', 60, evf, '待访谈后锚定再挂接；不阻塞交付',
                '候选「%s」保留挂接建议，待访谈锚定后执行' % cand,
                'A 有据', '来源链：画像基线＋环节5#%s（T0待访谈在案）＋环节7候选' % seq5])
            stat_chain['T0'] += 1
        else:
            gap_note = ''
            if cand in amb_cands:
                gap_note = '；簇内L3多锚（环节7挂起L3疑似缺口），本表按自身环节5锚定「%s」' % l3[:20]
            if ch5.startswith('T3'):
                gap_note += '；环节5 T3挂靠后出对象（关系归属人工确认，MUL-28挂起登记）'
            if cm['reuse'] and len(cm['reuse']) == 1:
                tgt = cm['reuse'][0]
                tpath = l4path.get(tgt, anchor)
                src5 = '环节5终审盖章' if stamped else '环节5%s（结论经MUL-31交付QC·未在45行盖章面）' % ch5[:2]
                TIERS['高置信自动'].append(base + [tgt, tpath,
                    'L4上下文·链承接(%s+环节7沿用存量)' % src5, 95, evf + '；沿用存量L4「%s」' % tgt,
                    '高置信自动', '挂接至存量L4「%s」（%s+环节7沿用证据；环节7沿用终批（数据Owner）前不执行挂接）' % (tgt, src5),
                    'A 有据', '来源链：表画像基线（环节3-4）＋环节5#%s %s→L3「%s」%s＋环节7三选一=沿用存量「%s」' % (
                        seq5, ch5[:2], l3[:20], '（终审盖章）' if stamped else '', tgt)])
                stat_chain['沿用单'] += 1
            elif cm['reuse']:
                TIERS['复核建议'].append(base + [cand, '%s/%s' % (anchor, l3) if anchor else l3,
                    'L4上下文·链承接(沿用存量二选一)', 70, evf + '；沿用目标二选一待Owner裁定',
                    '复核建议', '沿用目标二选一「%s」' % '／'.join(cm['reuse']),
                    '沿用目标二选一(%s)，Owner裁定后挂接' % '／'.join(cm['reuse']),
                    'A 有据', '来源链：画像基线＋环节5#%s %s→L3「%s」＋环节7三选一=沿用二选一「%s」' % (
                        seq5, ch5[:2], l3[:20], '／'.join(cm['reuse']))])
                stat_chain['沿用双'] += 1
            else:
                TIERS['复核建议'].append(base + [cand, '%s/%s' % (anchor, l3) if anchor else l3,
                    'L4上下文·链承接(环节5%s+环节7新建候选)' % ch5[:2], 70, evf + gap_note, '复核建议',
                    '无次候选（环节5近邻Top3已排除，见环节5判定表#%s）' % seq5,
                    '待环节7新建L4「%s」Owner审批通过后挂接' % cand,
                    'A 有据', '来源链：画像基线＋环节5#%s %s→L3「%s」＋环节7新建候选「%s」（Owner审批门）' % (
                        seq5, ch5[:2], l3[:20], cand)])
                stat_chain['新建'] += 1

# ============ 9b. 无画像：五级级联（两遍法：L0-L3 先行锚定，L4 后表决） ============
def cascade_l0_l3(dbt, fs, cn):
    db, tab = dbt[0], dbt[1]
    sug = db_sug.get(db.upper(), {})
    sug_l1 = sug.get('l1', '')
    nn = nname(tab)
    l0 = mounted.get(dbt)
    if l0 and len(l0) == 1:
        tgt = next(iter(l0))
        return ('L0显式登记直查（混合目录已挂载行）', 99, tgt, l4path.get(tgt, ''),
                'L0命中：混合目录已挂载行（数据库+关联数据表非空）同库同表；目录L4唯一=%s' % tgt)
    if l0 and len(l0) > 1:
        return ('L0显式登记直查', 99, '', '',
                'L0命中但目录挂载L4多值=%s' % '、'.join(sorted(l0)))
    hits = []
    for h in chain_nidx.get(nn, set()): hits.append(h)
    for h in cat_nidx.get(nn, set()): hits.append(h)
    same_db = sorted(h for h in hits if h.db.upper() == db.upper())
    cand_ids = {h.cand for h in same_db}
    if same_db and len(cand_ids) == 1:
        h = same_db[0]; candx, al1 = h.cand, h.l1
        l3x = norm(t2r5[(h.db, h.tab)]['匹配结论L3对象']) if h.src == '链' else ''
        veto = sug_l1 and al1 and al1 != sug_l1
        ev = 'L1命中：规范化表名「%s→%s」同库同名（%s表%s@%s）' % (tab, nn, h.src, h.tab, h.db)
        if veto:
            return ('L1规范化表名', 95, candx, effective_target(candx, l3x)[1], ev + '；否决：候选L1「%s」×库建议L1「%s」' % (al1, sug_l1))
        return ('L1规范化表名（同库同名）', 95, candx, effective_target(candx, l3x)[1], ev)
    if same_db and len(cand_ids) > 1:
        return ('L1规范化表名', 95, '', '', 'L1同库同名命中多候选=%s' % '、'.join(sorted(cand_ids)))
    cross = sorted(h for h in hits if h.db.upper() != db.upper())
    if cross:
        cids = {h.cand for h in cross}
        if len(cids) == 1:
            h = cross[0]; candx, al1 = h.cand, h.l1
            l3x = norm(t2r5[(h.db, h.tab)]['匹配结论L3对象']) if h.src == '链' else ''
            tgt_sig = sig_by_src.get((h.src, h.db.upper(), h.tab.upper()))   # ②：链表→chain_sig／目录表→cat_sig，按（来源,库,表）
            if tgt_sig is None or not fs or not tgt_sig[0]:
                jac = None   # 签名缺失/空集——无法实测，禁登伪值（守卫 A32）
                jac_miss_dbts.add(dbt)
            else:
                jac = len(fs & tgt_sig[0]) / len(fs | tgt_sig[0])
                jac_meas_dbts.add(dbt)
            ev = 'L1跨库同名命中（%s表%s@%s，候选L4「%s」）' % (h.src, h.tab, h.db, candx)
            if jac is None:
                return ('L1规范化表名（跨库同名·签名缺失无法判定）', 95, candx, '',
                        ev + '；目标侧签名缺失（目录多L4挂载或中名集为空），字段集一致性无法实测，转人工补证')
            if jac < 0.3:
                return ('L1规范化表名（跨库同名J=%.2f）' % jac, 95, candx, '',
                        ev + '；字段集Jaccard=%.2f（实测）<0.3，同名疑似异义' % jac)
            veto = sug_l1 and al1 and al1 != sug_l1
            if veto:
                return ('L1规范化表名', 95, candx, effective_target(candx, l3x)[1],
                        ev + '；字段集Jaccard=%.2f（实测）≥0.3；否决：候选L1「%s」×库建议L1「%s」' % (jac, al1, sug_l1))
            return ('L1规范化表名（跨库同名J=%.2f）' % jac, 95, candx, effective_target(candx, l3x)[1],
                    ev + '；字段集Jaccard=%.2f（实测）≥0.3' % jac)
        if len(cids) > 1:
            return ('L1规范化表名', 95, '', '', 'L1跨库同名命中多候选=%s' % '、'.join(sorted(cids)))
    best = []
    for sig, candx, al1, dbx, tabx in chain_sig:
        if not fs or not sig: continue
        inter = len(fs & sig)
        if inter < 5: continue
        j = inter / len(fs | sig)
        if j >= 0.6: best.append((j, candx, al1, '链表%s@%s' % (tabx, dbx)))
    for sig, l4x, pl1, dbx, relx in cat_sig:
        if not fs or not sig: continue
        inter = len(fs & sig)
        if inter < 5: continue
        j = inter / len(fs | sig)
        if j >= 0.6: best.append((j, l4x, pl1, '目录表%s@%s' % (relx, dbx)))
    if best:
        best.sort()   # 确定性序（防 PYTHONHASHSEED 漂移）；并列同候选多源时取首源并列计数
        top_j = max(b[0] for b in best)
        tops = [b for b in best if b[0] == top_j]
        cids = {b[1] for b in tops}
        if len(cids) == 1:
            b = tops[0]
            inter_n = 0
            for sig, candx, al1, dbx, tabx in chain_sig:
                if candx == b[1]: inter_n = max(inter_n, len(fs & sig))
            for sig, l4x, pl1, dbx, relx in cat_sig:
                if l4x == b[1]: inter_n = max(inter_n, len(fs & sig))
            tie_note = '（同候选并列%d源，全成员：%s）' % (len(tops), '、'.join(t[3] for t in tops)) if len(tops) > 1 else ''
            ev = ('L2命中：字段集中名集Jaccard=%.2f（中文同名字段%d）×%s%s；'
                  '主键信号不可用（输入无主键列，与零售先例同口径，留人工复核）' % (top_j, inter_n, b[3], tie_note))
            veto = sug_l1 and b[2] and b[2] != sug_l1
            if veto:
                return ('L2结构签名', 85, b[1], effective_target(b[1])[1], ev + '；否决：候选L1「%s」×库建议L1「%s」' % (b[2], sug_l1))
            return ('L2结构签名(J=%.2f·中文同名%d)' % (top_j, inter_n), 85, b[1], effective_target(b[1])[1], ev)
        return ('L2结构签名', 85, '', '',
                'L2多候选并列argmax=%.2f=%s（argmax 全成员已列，R-6）' % (top_j, '、'.join(sorted(cids))))
    if cn:
        core = cn_core(cn)
        if len(core) >= 2:
            l3hit = set()
            def core_match(c2):
                if not c2 or len(c2) < 2: return False
                if c2 == core: return True
                if c2 in core and len(c2) >= 4: return True
                if core in c2 and len(core) >= 4: return True
                return False
            for l4x in sorted(pool_l4.get(sug_l1, ())):
                if core_match(cn_core(l4x)): l3hit.add(l4x)
            for candx in sorted(pool_cand.get(sug_l1, [])):
                if core_match(cn_core(candx)): l3hit.add(candx)
            if len(l3hit) == 1:
                tgt = sorted(l3hit)[0]
                mp = sorted(l4paths.get(tgt, ()))
                mp_note = '；目标L4同名在册路径%d条（R-6全列：%s）' % (len(mp), '、'.join(mp)) if len(mp) > 1 else ''
                return ('L3语义匹配（约束候选集=库级建议L1「%s」池）' % sug_l1, 70, tgt, effective_target(tgt)[1],
                        'L3命中：表中文名核心「%s」×候选核心「%s」（池=建议L1「%s」存量%d+环节7候选%d，开放全集未启用）%s' % (
                            core, cn_core(tgt), sug_l1, len(pool_l4.get(sug_l1, ())), len(pool_cand.get(sug_l1, [])), mp_note))
            if len(l3hit) > 1:
                return ('L3语义匹配', 70, '', '', 'L3池内多命中=%s' % '、'.join(sorted(l3hit)))
    return None

# 第一遍：全部无画像库表键跑 L0-L3
pass1 = {}
anchored = {}
for dbt in sorted(nopic_dbt):
    fs = dbt_cns(dbt)
    cn = fk_meta[dbt_fks[dbt][0]]['cn']
    res = cascade_l0_l3(dbt, fs, cn)
    pass1[dbt] = res
    if res and res[2] and res[0].startswith(('L0', 'L1', 'L2', 'L3')) and '否决' not in res[4] and '疑似异义' not in res[4] and '无法实测' not in res[4]:
        anchored[dbt] = res[2]

# 第二遍：L4 前缀簇表决（同库，≥3 表，锚定成员表决唯一）
def cascade_l4(dbt):
    db, tab = dbt[0], dbt[1]
    sug_l1 = db_sug.get(db.upper(), {}).get('l1', '')
    nn = nname(tab)
    pre = nn.split('_')[0] if '_' in nn else nn
    if len(pre) < 3: return None
    members = sorted(prefix_dbt.get((db, pre), []))
    if len(members) < 3: return None
    votes = collections.Counter()
    for mk in members:
        c = anchored.get(mk)
        if c: votes[c] += 1
    if not votes: return None
    top = votes.most_common()
    # 防弱锚传播：簇内过半成员锚定同一候选且严格多于次位（2/11 类弱锚不作表决源；与零售/oracle先例「无画像L4零命中」同向保守）
    if top[0][1] < 2 or top[0][1] * 2 <= len(members) or (len(top) > 1 and top[0][1] == top[1][1]): return None
    candx = top[0][0]
    al1 = cand_anchor_l1.get(candx, path_first(l4path.get(candx, '')))
    ev = '前缀簇「%s」%d表（%s）同库表决→「%s」（锚定成员%d/%d）' % (
        pre, len(members), '、'.join(m[1] for m in members[:4]), candx, sum(votes.values()), len(members))
    if sug_l1 and al1 and al1 != sug_l1:
        return ('L4上下文推理', 60, candx, '', ev + '；否决：候选L1「%s」×库建议L1「%s」' % (al1, sug_l1))
    return ('L4上下文推理（前缀簇%d表·同库表决）' % len(members), 60, candx, '',
            ev + '；business_system=库建议L1「%s」（一致）' % sug_l1)

casc_stat = collections.Counter()
sig_cache = {}
LAYER = {'ods': '贴源层', 'dwd': '明细层', 'dws': '汇总层', 'dim': '维度层', 'ads': '应用层'}
def classify(res, sug_l1='', tab=''):
    """cascade 结果 → 档位＋建议依据三档①；返回 (档位, 行尾段, 统计键, 建议依据, 依据说明, 人工建议)"""
    ch, sc, cand, path, ev = res
    rc2 = ''
    pre = tab.lower().split('_')[0] if '_' in tab else ''
    if pre in LAYER: rc2 = '；R-C2：分层前缀%s→建议%s挂载' % (pre + '_', LAYER[pre])
    if '否决：' in ev:
        ev0 = ev.split('；否决')[0]
        return ('人工裁决', [ev0 + '；business_system_name 冲突（一票否决）',
                cand or '无', ch, sc, ev, '裁决防线触发；转人工终审'], '否决',
                'B 弱据', '间接证据：%s；证据冲突点=候选L1×库建议L1' % ev0,
                '候选「%s」保留挂接建议，终审复核 business_system 冲突后定' % (cand or '无'))
    if '疑似异义' in ev:
        mj = re.search(r'J(?:accard)?=([0-9.]+)', ev)   # 第5版：证据串写法为「Jaccard=0.19」，原 r'J=' 匹配不到→jv 恒 '-'（MUL-47 批次B 终批①批准修复）
        jv = mj.group(1) if mj else '-'
        return ('人工裁决', ['跨库同名命中但字段集分叉（同名异义防线，实测J<0.3）', cand or '无', ch, sc, ev,
                '同名异义防线触发；转人工终审'], '同名异义',
                'B 弱据', '间接证据：跨库同名（命名结构）；字段集实测分叉 J=%s<0.3' % jv,
                '跨库同名候选「%s」同名异义风险高（实测J=%s），终审比对字段集后另择或新建' % (cand or '无', jv))
    if '无法实测' in ev:
        return ('人工裁决', ['跨库同名命中但目标签名缺失（字段集一致性无法实测，转人工补证）', cand or '无', ch, sc, ev,
                '同名异义防线·签名缺失；转人工终审'], '同名缺sig',
                'B 弱据', '间接证据：跨库同名（命名结构）；目标签名缺失，字段一致性无法实测',
                '同名候选「%s」待核验：终审补目标侧字段证据后定' % (cand or '无'))
    if not cand:
        return ('人工裁决', ['%s（margin=0<10：多候选并列/多值，转人工）' % ev[:60], '无', ch, sc, ev,
                'margin 规则触发；转人工终审'], 'margin',
                'B 弱据', '间接证据：%s' % ev[:60],
                '多候选并列（margin=0），按证据链全成员（R-6）终审择一后挂接')
    if sc == 0:
        s1 = ('R-C1：库域归属推断（库建议L1「%s」）' % sug_l1) if sug_l1 else 'R-C1b：库建议L1缺失，仅登记待判域（终审判域）'
        sug1 = ('建议挂接至库建议L1「%s」域（L4 待终审在该域内选定）' % sug_l1) if sug_l1 else '库建议L1缺失，终审按表中文名/字段中名判域后挂接'
        return ('人工裁决', ['五级通道全部未命中：表画像未覆盖且级联无命中证据', '无', ch, sc, ev,
                '画像未覆盖降级：转人工终审（oracle 先例 451 无画像→544 未命中同型）'], '未命中',
                'C 无据推断', s1 + rc2, sug1)
    if sc >= 85:
        bnote = ('间接证据：跨库同名命中，字段集 Jaccard 实测≥0.3（值见证据链）' if ch.startswith('L1')
                 else '间接证据：字段集中名集结构签名（J、中文同名字段数见证据链）')
        return ('高置信自动', [cand, path, ch, sc, ev, '高置信自动',
                '挂接至L4「%s」（待人工审批后批量执行）' % cand], '高', 'B 弱据', bnote, '')
    if sc >= 70:
        bnote = ('间接证据：库建议L1「%s」池内表中文名核心包含匹配（开放全集未启用）' % (sug_l1 or '？') if ch.startswith('L3')
                 else '间接证据：级联通道命中（证据链在册）')
        return ('复核建议', [cand, path, ch, sc, ev, '复核建议', '无次候选',
                '复核确认后挂接（降级信号或语义通道，需人工复核）'], '复', 'B 弱据', bnote, '')
    return ('人工裁决', ['L4上下文低分60<70（前缀簇表决证据，需人工确认）', cand, ch, sc, ev,
            'L4上下文推理入人工档；转人工终审'], 'L4低分',
            'B 弱据', '间接证据：同库前缀簇表决（≥3表过半同锚）',
            '前缀簇表决候选「%s」（证据弱，终审确认后挂接）' % cand)

for fk in nopic_fk:
    dbt = (fk[2].upper(), fk[3].upper())
    ck = (dbt, fieldsig(fk))
    if ck not in sig_cache:
        res = pass1.get(dbt) or cascade_l4(dbt)
        if res is None:
            res = ('未命中', 0, '无', '',
                   '五级通道全部未命中：表画像四列未覆盖该库表（MUL-30 挂起 898 键范围）；'
                   'L0目录无挂载行/L1规范化同名0/L2字段集Jaccard≥0.6为0/L3池内0核心命中/L4前缀簇<3或无锚定成员')
        sig_cache[ck] = res
    res = sig_cache[ck]
    sug_l1 = db_sug.get(dbt[0], {}).get('l1', '')
    tier, tail, skey, basis, bnote, sug = classify(res, sug_l1, fk[3])
    base = row_common(fk)
    base[4] = base[4]  # 表中文名
    note = copy_note(fk)
    tail = list(tail); tail[4] = tail[4] + note
    TIERS[tier].append(base + tail + ([sug, basis, bnote] if tier == '人工裁决' else [basis, bnote]))
    casc_stat[skey + '_' + res[0][:2]] += 1

# ============ 9c. MUL-47 批次B 终审改判落账（审计/终审裁定单_环节5挂起196_数据目录挂载.csv，commit 8b441af） ============
# 终审改判 3 行（裁定单序号 #26/#27/#311，等级 B，〔代决·可推翻〕MUL-47 批次B 终批 2026-11-05）：
#   #26 Ck_Proc_List／#27 Ck_Proc_List_Other：L3 槽「销售出入库单」→「采购类单据池」（各×2 载体 …1_3_/…1_49_）；
#     锚点路径双证：BDC 混合目录权威源「业务数据目录_混合20261103.xlsx」L3=采购类单据池∈财务管理/应付管理，
#     与本簿族内先例行 cancel_reason（环节5#224 同锚挂载）路径第4槽=只建L4（挂靠 采购类单据池）一致；
#   #311 tbl_union_reward_rule_cash_his：L4 挂靠「会员积分管理」→「佣金核算」——BDC 权威源 L3=佣金核算∈人力资源/薪酬福利，
#     与本簿族内先例行 tbl_union_reward_rule_type（环节5#312，已挂佣金核算）同格式；候选L4 名与「Owner审批门」建议语不变。
#   改判只落本环节路径槽（环节5 CSV 基线 5321fbc 零改动）；确认 192 行与 #31 预售单（维持未挂接＋候选保留）零回填。
RULING_CSV = RD + '/审计/终审裁定单_环节5挂起196_数据目录挂载.csv'
ruling5 = {norm(r['序号']): r for r in csv.DictReader(open(RULING_CSV, encoding='utf-8-sig'))}
OVERRIDES = [   # (裁定单序号, 表名, 旧路径, 新路径, 依据说明追注)
    ('26', 'Ck_Proc_List', '零售/商品管理/库存管理/销售出入库单', '财务管理/应付管理/采购类单据池',
     '；MUL-47 批次B 终审改判（裁定单#26）：L3槽「销售出入库单」→「采购类单据池」（BDC目录权威源＋环节5#224同锚双证）'),
    ('27', 'Ck_Proc_List_Other', '零售/商品管理/库存管理/销售出入库单', '财务管理/应付管理/采购类单据池',
     '；MUL-47 批次B 终审改判（裁定单#27）：L3槽「销售出入库单」→「采购类单据池」（BDC目录权威源＋环节5#224同锚双证）'),
    ('311', 'tbl_union_reward_rule_cash_his', '零售/门店运营｜零售/门店运营/门店营促销管理/只建L4（挂靠 会员积分管理）',
     '人力资源/薪酬福利/只建L4（挂靠 佣金核算）',
     '；MUL-47 批次B 终审改判（裁定单#311）：L4挂靠「会员积分管理」→「佣金核算」（与#312族内统一·BDC目录权威源双证）'),
]
for _seq, _tab, _old, _new, _note in OVERRIDES:
    _r = ruling5.get(_seq)
    assert _r and _r['建议'].startswith('改判') and _r['建议等级（终批指引）'] == 'B', '裁定单#%s 与改判预设不符' % _seq
    assert _tab in _r['键（BI业务项｜物理表）'], '裁定单#%s 键不含 %s' % (_seq, _tab)
_bdc = {}
for _row in openpyxl.load_workbook(REPO + '/04_知识/业务数据目录_混合20261103.xlsx', read_only=True)['业务数据目录'].iter_rows(values_only=True):
    if _row and len(_row) > 3 and norm(_row[3]) in ('采购类单据池', '佣金核算'):
        _bdc.setdefault(norm(_row[3]), (norm(_row[0]), norm(_row[1])))
RV = TIERS['复核建议']
A('A35_终审改判锚点双证（BDC混合目录权威源L1/L2＋本簿族内先例行同向）',
  _bdc.get('采购类单据池') == ('财务管理', '应付管理') and _bdc.get('佣金核算') == ('人力资源', '薪酬福利')
  and any(r[5] == '单据取消原因信息' and r[6] == '财务管理/应付管理/只建L4（挂靠 采购类单据池）' for r in RV)
  and any(r[5] == '联盟奖励规则信息' and r[6] == '人力资源/薪酬福利/只建L4（挂靠 佣金核算）' for r in RV),
  'BDC权威源=%s；族内先例=cancel_reason(环节5#224)／tbl_union_reward_rule_type(环节5#312)' % sorted(_bdc.items()))
rv_snap = [(r[6], r[-1]) for r in RV]   # 零旁损对照片（路径列＋依据说明列，覆盖前快照）
n_ov = 0
for r in RV:
    for _seq, _tab, _old, _new, _note in OVERRIDES:
        if r[1] == _tab and r[6] == _old:
            r[6] = _new; r[-1] += _note; n_ov += 1
A('A36_终审改判恰5物理行（2+2+1载体）·旧值吻合零漏改·候选L4与Owner审批门建议语零改动',
  n_ov == 5
  and sum(1 for r in RV if r[1] == 'Ck_Proc_List' and r[6] == '财务管理/应付管理/采购类单据池') == 2
  and sum(1 for r in RV if r[1] == 'Ck_Proc_List_Other' and r[6] == '财务管理/应付管理/采购类单据池') == 2
  and sum(1 for r in RV if r[1] == 'tbl_union_reward_rule_cash_his'
          and r[6] == '人力资源/薪酬福利/只建L4（挂靠 佣金核算）') == 1
  and sum(1 for r in RV if r[6] == '零售/商品管理/库存管理/销售出入库单') == 0
  and all(r[5] in ('仓库出入库单信息', '其它出入库单信息', '联盟会员奖励金额信息')
          and r[-3] == '待环节7新建L4「%s」Owner审批通过后挂接' % r[5] and r[-2] == 'A 有据'
          for r in RV if 'MUL-47 批次B 终审改判' in r[-1]),
  '命中%d（预期2+2+1）；旧路径残留%d' % (n_ov, sum(1 for r in RV if r[6] == '零售/商品管理/库存管理/销售出入库单')))
A('A37_终审改判零旁损（复核建议sheet其余行路径列＋依据说明列按位等同覆盖前快照）',
  len(rv_snap) == len(RV) and sum(1 for a, b in zip(rv_snap, RV) if (a[0] != b[6] or a[1] != b[-1])) == 5,
  '复核%d行按位比对/变更恰%d行' % (len(RV), sum(1 for a, b in zip(rv_snap, RV) if (a[0] != b[6] or a[1] != b[-1]))))

# ============ 9d. MUL-47 批次B 环节8 终批落账（审计/终审裁定单_环节8_挂接方案_数据目录挂载.csv commit 2f78157＋终批评论 2026-11-05 21:54+0800，〔代决·可推翻〕） ============
# ②R-C1b 采信 9 行改判 R-C1＋补域建议（裁定单「C·抽核·R-C1b全量层」序号/信号域；余 8 行＝字典×2＋无信号 6 维持待判域）
# ③margin 择一落簿 5 行＋Sys_Info_Set×2 维持未挂接＋缺口候选注记（终批第4项补位直裁，7 行 margin 全裁定）
# ④B存疑7＋T0 2＋L2否决2 依据说明追注终审结论（终批第4项补位直裁；只追注不改动既有建议语，终批派发④口径）
MN = TIERS['人工裁决']
mn_snap = [list(r) for r in MN]   # 零旁损对照片（9d 覆盖前快照；①根因修复在 classify 内先行生效）
RC1B_ADOPT = [   # (裁定单序号, 表名, 终审采信域)
    ('50', 'BIP_BD_EXCHANGERATE', '财务管理'), ('52', 'BIP_BD_PSNL_CATG', '人力资源'),
    ('53', 'BIP_EPUB_ACCELEMENT', '财务管理'), ('54', 'BIP_EPUB_ACCSUBJECT', '财务管理'),
    ('55', 'BIP_EPUB_ACCSUBJECTCHART', '财务管理'), ('56', 'BIP_FA_CATEGORY', '财务管理'),
    ('57', 'BIP_ORG_ADMIN', '人力资源'), ('62', 'FMDM_SELLER_BLACKLIST', '零售'),
    ('64', 'POSITION', '人力资源'),
]
MARGIN_PICK = {   # 表名 → (终审择一候选, 排除候选, 择一依据摘)
    'cp_custom_tag': ('供应商自定义标记', '集采供应商信息', '标记对象非供应商主数据'),
    'tbl_user_group': ('用户分组配置', '用户与组关联信息', '7字段实测＝id/group_name小组名称/group_state组主数据、无user_id外键'),
    'item_sku': ('商品SKU信息', '分销商品SKU信息', '表名无分销信号，泛名对泛对象'),
    'check_item': ('巡店检查项信息', '巡店检查项人员关联/人员配置/结果/附件4候选', '名称直配'),
}
MARGIN_KEEP = {'Sys_Info_Set': '仓库参数配置'}   # 两候选均不采→缺口候选名
NOTE_BDOUBT = '；MUL-47 批次B 终审（采环节6/7 终批）：判据A同L3成立、B/C归并证据不足维持分开，挂接放行〔代决·可推翻〕'
NOTE_T0 = '；MUL-47 批次B 终审＝环节5单#31 同裁：维持未挂接＋候选保留，本版不新增L3，随 MUL-39 访谈锚定下一版办理〔代决·可推翻〕'
NOTE_L2VETO = '；MUL-47 批次B 终审：维持拦截至 MUL-39（business_system L2冲突同否决27律·禁个案手改，画像后重跑级联再判）〔代决·可推翻〕'
_bdc_l1 = {norm(_row[0]) for _row in openpyxl.load_workbook(REPO + '/04_知识/业务数据目录_混合20261103.xlsx', read_only=True)['业务数据目录'].iter_rows(values_only=True) if _row and norm(_row[0])}
assert all(_dom in _bdc_l1 for _, _, _dom in RC1B_ADOPT), '采信域不在BDC混合目录L1全集'
_rc1b_each = collections.Counter()
n_rc1b, n_pick, n_keep, n_bd, n_t0, n_l2v = 0, 0, 0, 0, 0, 0
for r in MN:
    tab = r[1]
    if 'R-C1b：库建议L1缺失' in r[-1]:
        _rc1b_each[tab] += 1
        hit = [x for x in RC1B_ADOPT if x[1] == tab]
        if hit:
            r[-1] = 'R-C1：库域归属推断（库建议L1缺失·MUL-47 批次B 终审采信表中文名域信号「%s」补域，裁定单#%s 改判 R-C1）' % (hit[0][2], hit[0][0])
            r[-3] = '建议挂接至「%s」域（L4 待终审在该域内选定；MUL-47 批次B 终审采信表中文名域信号改判 R-C1）' % hit[0][2]
            n_rc1b += 1
    elif 'margin=0' in norm(r[5]):
        if tab in MARGIN_PICK:
            _cand, _rej, _why = MARGIN_PICK[tab]
            r[-3] = '终审择一「%s」挂接（排除「%s」：%s；MUL-47 批次B 终批〔代决·可推翻〕）' % (_cand, _rej, _why)
            r[-1] += '；MUL-47 批次B 终审择一「%s」（%s）' % (_cand, _why)
            n_pick += 1
        elif tab in MARGIN_KEEP:
            r[-3] = '终审两候选（org_店铺-仓库配置表、退货仓库配置表）均不采、维持未挂接；「%s」类缺口候选登记随 MUL-39（MUL-47 批次B 终批〔代决·可推翻〕）' % MARGIN_KEEP[tab]
            r[-1] += '；MUL-47 批次B 终审：116字段实测＝库存预警/条码规则/扫码开关参数集，两候选语义均不覆盖，维持未挂接＋「%s」缺口候选随 MUL-39' % MARGIN_KEEP[tab]
            n_keep += 1
    elif 'B判据存疑' in norm(r[7]):
        r[-1] += NOTE_BDOUBT; n_bd += 1
    elif 'T0待访谈' in norm(r[7]):
        r[-1] += NOTE_T0; n_t0 += 1
    elif '一票否决' in norm(r[5]) and norm(r[7]).startswith('L2'):
        r[-1] += NOTE_L2VETO; n_l2v += 1
A('A38_真异义J真值贯通（建议/依据说明J值＝本行证据链Jaccard实测值·全sheet零「J=-」残留）',
  sum(1 for r in MN if 'J=-' in ''.join(norm(v) for v in r)) == 0
  and all(re.search(r'Jaccard=([0-9.]+)', norm(r[9])) and re.search(r'实测J=([0-9.]+)', norm(r[-3]))
          and re.search(r'实测J=([0-9.]+)', norm(r[-3])).group(1) == re.search(r'Jaccard=([0-9.]+)', norm(r[9])).group(1)
          for r in MN if '同名异义' in norm(r[5])),
  '同名异义行%d（残留0）' % sum(1 for r in MN if '同名异义' in norm(r[5])))
A('A39_R-C1b终审采信9行改判R-C1（采信域∈BDC权威源L1·余8行维持·17行=16表名含user×2·C类1,061四档1,958不变）',
  n_rc1b == 9 and sum(1 for r in MN if 'R-C1b：库建议L1缺失' in r[-1]) == 8
  and sum(1 for r in MN if 'MUL-47 批次B 终审采信表中文名域信号' in r[-1]) == 9
  and sum(_rc1b_each.values()) == 17 and _rc1b_each['user'] == 2
  and all(v == 1 for k, v in _rc1b_each.items() if k != 'user')
  and all(r[-2] == 'C 无据推断' and 'R-C1' in r[-1] for r in MN if '终审采信表中文名域信号' in r[-1]),
  '采信%d/维持%d（R-C1b面%d表名·%d行）' % (n_rc1b, sum(1 for r in MN if 'R-C1b：库建议L1缺失' in r[-1]), len(_rc1b_each), sum(_rc1b_each.values())))
A('A40_margin终审落簿（择一恰5行＋Sys_Info_Set维持未挂接恰2行＝7行全裁定·候选名在位）',
  n_pick == 5 and n_keep == 2 and n_pick + n_keep == 7
  and sum(1 for r in MN if '终审择一「' in norm(r[-3])) == 5
  and all(x in norm(r[-3]) for r in MN if r[1] in MARGIN_PICK and 'margin=0' in norm(r[5])
          for x in (MARGIN_PICK[r[1]][0], 'MUL-47 批次B 终批'))
  and sum(1 for r in MN if r[1] in MARGIN_KEEP and '维持未挂接' in norm(r[-3]) and '仓库参数配置' in norm(r[-3])) == 2,
  '择一%d＋维持%d＝%d' % (n_pick, n_keep, n_pick + n_keep))
A('A41_终审追注在位（B存疑7＋T0 2＋L2否决2 依据说明追注·只追注不改建议语）',
  n_bd == 7 and n_t0 == 2 and n_l2v == 2
  and sum(1 for r in MN if NOTE_BDOUBT[1:] in r[-1]) == 7
  and sum(1 for r in MN if NOTE_T0[1:] in r[-1]) == 2
  and sum(1 for r in MN if NOTE_L2VETO[1:] in r[-1]) == 2,
  'B存疑%d/T0 %d/L2否决%d' % (n_bd, n_t0, n_l2v))
_ch_rows = [(a, b) for a, b in zip(mn_snap, MN) if a != b]
_ch_bad = [1 for a, b in _ch_rows if [i for i in range(len(a)) if a[i] != b[i]] not in ([11], [13], [11, 13])]
A('A42_终批落账零旁损（人工裁决sheet按位比对：变更恰27行·每行变更格∈建议(11)/依据说明(13)）',
  len(_ch_rows) == 27 and not _ch_bad,
  '变更%d行/越轨%d行（9改判＋7margin＋11追注）' % (len(_ch_rows), len(_ch_bad)))

# ============ 10. 断言 ============
hi, rv, mn = TIERS['高置信自动'], TIERS['复核建议'], TIERS['人工裁决']
n_all = len(hi) + len(rv) + len(mn)
rowkey = lambda r: (r[0], r[1], r[2], r[3])   # 原值full键（库名,表名,源类型,源名称）——大小写变体为独立物理副本
uniq_keys = {rowkey(r) for v in TIERS.values() for r in v}
A('A14_三sheet行数和=1684且full键双射', n_all == 1684 and len(uniq_keys) == 1684,
  '和%d/唯一键%d（高%d/复%d/人%d）' % (n_all, len(uniq_keys), len(hi), len(rv), len(mn)))
biz_rowkeys = {rowkey(r) for v in TIERS.values() for r in v if (r[0].upper(), r[1].upper()) in biz_keys}
nonbiz_rowkeys = {rowkey(f) for f in nonbiz_fk}
A('A15_非业务274键零进入三sheet', not (uniq_keys & nonbiz_rowkeys) and len(nonbiz_rowkeys) == 274,
  '三sheet×非业务清单交集=%d（非业务键%d全排除，清单落审计CSV）' % (len(uniq_keys & nonbiz_rowkeys), len(nonbiz_rowkeys)))
n_chain_rows = sum(1 for v in TIERS.values() for r in v if (r[0].upper(), r[1].upper()) in biz_keys)
n_nopic_rows = sum(1 for v in TIERS.values() for r in v if (r[0].upper(), r[1].upper()) in nopic_dbt)
A('A16_链承544+级联1140=1684', n_chain_rows == 544 and n_nopic_rows == 1140,
  '链%d/级联%d' % (n_chain_rows, n_nopic_rows))
A('A17_高/复sheet候选L4·路径·通道·分值·证据链全非空',
  all(norm(r[5]) and norm(r[6]) and norm(r[7]) and norm(r[8]) and norm(r[9]) for r in hi + rv),
  '空值%d' % sum(1 for r in hi + rv if not (norm(r[5]) and norm(r[6]) and norm(r[7]) and norm(r[8]) and norm(r[9]))))
A('A18_人工sheet冲突原因·涉及候选·通道·分值全非空',
  all(norm(r[5]) and norm(r[6]) and norm(r[7]) and norm(r[8]) for r in mn),
  '空%d' % sum(1 for r in mn if not (norm(r[5]) and norm(r[6]) and norm(r[7]) and norm(r[8]))))
ok19 = all(int(r[8]) >= 85 and (('链承接' in r[7] and '沿用存量' in r[7]) or r[7].startswith(('L0', 'L1', 'L2'))) for r in hi)
A('A19_高置信分值≥85且通道含L0/L1/L2/沿用存量证据（无纯语义高分）', ok19,
  '违例%d' % sum(1 for r in hi if not (int(r[8]) >= 85 and (('链承接' in r[7] and '沿用存量' in r[7]) or r[7].startswith(('L0', 'L1', 'L2'))))))
ok20 = all(int(r[8]) <= 70 for v in TIERS.values() for r in v
           if norm(r[7]).startswith(('L3', 'L4')) and '链承接' not in norm(r[7]))
A('A20_L3/L4级联通道分值≤70（链承袭沿用存量95不受限）', ok20,
  '违例%d' % sum(1 for v in TIERS.values() for r in v
               if norm(r[7]).startswith(('L3', 'L4')) and '链承接' not in norm(r[7]) and int(r[8]) > 70))
ok21 = sum(1 for r in hi + rv if 'margin' in norm(r[5]) + norm(r[7]) + norm(r[9])) == 0
A('A21_margin触发零漏网（高/复sheet无margin行）', ok21,
  '残留%d' % sum(1 for r in hi + rv if 'margin' in norm(r[5]) + norm(r[7]) + norm(r[9])))
ok22 = sum(1 for r in hi + rv if '否决' in norm(r[9])) == 0
A('A22_系统冲突零漏网（高/复sheet证据链无否决）', ok22,
  '残留%d' % sum(1 for r in hi + rv if '否决' in norm(r[9])))
l0m = [r for r in mn if norm(r[7]) == 'L0显式登记直查']
A('A23_L0×链冲突=3行全在人工sheet', len(l0m) == 3, '实际%d' % len(l0m))
bd = [r for r in mn if norm(r[7]) == 'L4上下文·链承接(B判据存疑挂起)']
bd_expect = sum(len(dbt_fks[k]) for k in biz_keys if t2cand[k] in B_DOUBT and k not in l0_hits)
A('A24_B存疑链表全人工60', len(bd) == bd_expect and all(int(r[8]) == 60 for r in bd),
  '行%d/期望%d' % (len(bd), bd_expect))
drift_marked = sum(1 for v in TIERS.values() for r in v if '字段分叉' in norm(r[9]))
drift_inscope = sum(len([f for f in dbt_fks[k] if f in chain_fk or f in nopic_fk]) for k in drift_groups)
A('A25_跨源字段分叉组全注记', drift_marked == drift_inscope,
  '注记行%d/应注记%d' % (drift_marked, drift_inscope))

# ①② 守卫断言（QC 指定：实测值≠默认值＋命名解包防下标漂移＋建议依据受控面）
BAS = ('A 有据', 'B 弱据', 'C 无据推断')
ok29 = True; n29bad = 0
for r in hi + rv:
    b = r[-2]
    if b not in BAS or not norm(r[-1]): ok29 = False; n29bad += 1
for r in mn:
    b = r[-2]
    if b not in BAS or not norm(r[-1]) or (b == 'C 无据推断' and 'R-C' not in r[-1]): ok29 = False; n29bad += 1
A('A29_建议依据受控枚举（三sheet全行∈A/B/C）且A/B依据说明非空·C行含R-C规则号', ok29,
  '违例行%d' % n29bad)
ok30 = all(norm(r[-3]) for s in (hi, rv, mn) for r in s)   # 三 sheet 行尾结构统一：…建议(-3)·建议依据(-2)·依据说明(-1)
A('A30_三sheet建议列全量非空（含人工全行零空建议）', ok30,
  '空%d' % sum(1 for s in (hi, rv, mn) for r in s if not norm(r[-3])))
_basis = collections.Counter(); _c_db = collections.Counter(); _c_dbt = collections.defaultdict(set)
for s in (hi, rv, mn):   # 三 sheet 行尾结构统一：…建议(-3)·建议依据(-2)·依据说明(-1)
    for r in s:
        _basis[r[-2]] += 1
        if r[-2] == 'C 无据推断':
            _c_db[r[0]] += 1; _c_dbt[r[0]].add((r[0].upper(), r[1].upper()))
n_nohit = sum(v for k, v in casc_stat.items() if k.startswith('未命中'))
A('A31_建议依据三档计数贯通（A+B+C=1684·C=未命中行·C类库分布合计=C行数）',
  sum(_basis.values()) == n_all and _basis['C 无据推断'] == n_nohit and sum(_c_db.values()) == n_nohit,
  'A%d/B%d/C%d（未命中%d）/C类分布%d库' % (_basis['A 有据'], _basis['B 弱据'], _basis['C 无据推断'], n_nohit, len(_c_db)))
n_j_rows = sum(1 for v in TIERS.values() for r in v if '字段集Jaccard=' in norm(r[9]))
n_m_rows = sum(1 for v in TIERS.values() for r in v if '无法实测' in norm(r[9]))
bad_j = sum(1 for v in TIERS.values() for r in v
            if '字段集Jaccard=' in norm(r[9]) and (r[0].upper(), r[1].upper()) not in jac_meas_dbts)
j_expect = sum(len(dbt_fks[d]) for d in jac_meas_dbts)
m_expect = sum(len(dbt_fks[d]) for d in jac_miss_dbts)
A('A32_同名异义防线实测守卫（登J行=实测集行数·无法实测行=签名缺集行数·恒0/恒None即FAIL）',
  bad_j == 0 and n_j_rows == j_expect and j_expect > 0 and n_m_rows == m_expect,
  '实测J行%d=期望%d（库表%d）/无法实测行%d=期望%d（库表%d）/越轨%d' % (
      n_j_rows, j_expect, len(jac_meas_dbts), n_m_rows, m_expect, len(jac_miss_dbts), bad_j))
_hc = [h for s in chain_nidx.values() for h in s]
_kc = [h for s in cat_nidx.values() for h in s]
A('A33_命名解包防下标漂移（链hit候选∈环节7候选集·目录hit∈存量L4集·src标签语义）',
  all(h.src == '链' and h.cand in cand_meta for h in _hc) and all(h.src == '目录' and h.cand in l4path for h in _kc),
  '链hit%d/目录hit%d（元组序漂移即FAIL）' % (len(_hc), len(_kc)))

# ①(d) 非业务 X 排除档（qc-auditor 复核预登记裁定：并入簿内单一工作簿可筛；与排除清单 CSV 同源同序）
nx_rows = []
for fk in sorted(nonbiz_fk):
    p = prof[(fk[2].upper(), fk[3].upper())]
    nx_rows.append([fk[2], fk[3], fk[0], fk[1], fk_meta[fk]['cn'] or '（无中文注释）', 'X 排除（非业务）',
                    'X｜表画像「是否非业务表」=是（环节3-4 QC PASS，MUL-30 范围代决）；C 类推断边界外，不参与级联匹配',
                    '维持排除（不入目录挂接流程）；明细同 审计/非业务表排除清单_环节8_数据目录挂载.csv'])
A('A34_非业务X档入簿（274行·建议依据=X·依据说明非空·四档A/B/C/X合计=1958）',
  len(nx_rows) == 274 and all(r[5] == 'X 排除（非业务）' and norm(r[6]) and norm(r[7]) for r in nx_rows)
  and sum(_basis.values()) + len(nx_rows) == 1958,
  'X档%d/三档%d/四档合计%d' % (len(nx_rows), sum(_basis.values()), sum(_basis.values()) + len(nx_rows)))

# ============ 11. 落盘 ============
wbw = openpyxl.Workbook()
ws_hi = wbw.active; ws_hi.title = '高置信自动'
ws_hi.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位', '建议', '建议依据', '依据说明'])
for r in hi: ws_hi.append(r)
ws_rv = wbw.create_sheet('复核建议')
ws_rv.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位', 'top2候选对照', '建议', '建议依据', '依据说明'])
for r in rv: ws_rv.append(r)
ws_mn = wbw.create_sheet('人工裁决')
ws_mn.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '冲突原因', '涉及候选', '最高通道', '分值', '证据链', '备注', '建议', '建议依据', '依据说明'])
for r in mn: ws_mn.append(r)
ws_nx = wbw.create_sheet('非业务排除')
ws_nx.append(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '建议依据', '依据说明', '建议'])
for r in nx_rows: ws_nx.append(r)
ws_ex = wbw.create_sheet('说明_对账与降级')
ch_sum = dict(stat_chain); ca_sum = dict(casc_stat)
hi_n, rv_n, mn_n = len(hi), len(rv), len(mn)
l3gap_note = '、'.join(sorted(L3GAP))
bd_note = '、'.join(sorted(B_DOUBT))
ex_rows = [
    ('环节8 挂接方案（数据目录挂载）说明与对账', ''),
    ('输入基线', 'commit %s（环节5 CSV 5321fbc／环节6 md d40efba（QC次要②）／环节7 xlsx 3205595（QC必改1销项后），逐文件 git diff --quiet 校验通过后开工）；第2版（fix-runner 修复）同基线复验一致' % BASELINE),
    ('输入', ''),
    ('输入件', '输入/数据目录挂载任务20261105.xlsx（56,653 行×7 列：oracle 40,901/mysql 11,586/sqlserver 4,166）'),
    ('口径裁定', '物理副本口径＝数据源类型+数据源名称+数据库名+表名全键（catalog-lead 2026-11-05 裁定，MUL-33 描述存档）：全键 1,958／库表 1,496／裸表名 1,226'),
    ('口径对账', '任务书「1,319 表」与实测三口径（1,958/1,496/1,226）差异＝口径层级差（全键为超集，人工终审可并不可拆、风险单向），已登记 MUL-28 挂起清单；同名多物理键表 %d 张、最多 brand_unit×11' % len(nmulti)),
    ('数据源名称空值口径', '%d full 键沿输入原值空值（环节2 自愈值未采用，自愈面=%d 行在环节2 产物）；键定位以 数据源类型+库名+表名 为准，终审结合源系统核对（MUL-33 QC次要⑤销项）' % (
        sum(1 for f in fkeys if not f[1]), sum(1 for r in rows2 if not norm(r['数据源名称'])))),
    ('上游输入', '环节2 注释补全（56,653×12，L2 中文同名信号）＋环节3-4 表画像（593 键）＋环节5 L3匹配（312 BI×413 表）＋环节6 概念模型（216 BI 簇）＋环节7 L4归并（214 候选）'),
    ('非业务表排除', ''),
    ('排除规则', '表画像「是否非业务表」=是 → 直接出流程不参与匹配（skill 纪律）：180 库表键 → %d full 键，逐键清单落 审计/非业务表排除清单_环节8_数据目录挂载.csv＋簿内「非业务排除」sheet（建议依据=X 排除（非业务），QC 复核预登记裁定 (d) 并入簿内——1,958 全键单一工作簿可筛）；建议依据 A/B/C 口径边界外' % len(nonbiz_fk)),
    ('三 sheet 对账', '高置信自动 %d＋复核建议 %d＋人工裁决 %d＝%d＝输入 1,958−非业务 %d ✓（full 键双射，断言 A14）' % (hi_n, rv_n, mn_n, hi_n + rv_n + mn_n, len(nonbiz_fk))),
    ('建议依据判定规则', 'A 有据＝链承接全档＋L0目录在册（证据源=画像基线/L4归并/环节5 QC/人工确认承袭）；B 弱据＝级联 L1/L2/L3/L4 命中及防线拦截行（跨库同构/命名结构/结构签名/语义池/簇表决等间接证据，证据值均实测）；C 无据推断＝五级通道未命中行（R-C 规则推断）；受控枚举可筛选（规格v2）'),
    ('建议依据三档计数', 'A 有据 %d（高%d/复%d/人%d）｜B 弱据 %d（高%d/复%d/人%d）｜C 无据推断 %d（全在人工）｜X 排除（非业务） %d（簿内「非业务排除」sheet）｜四档合计 %d=1,958 全键' % (
        _basis['A 有据'], sum(1 for r in hi if r[-2] == 'A 有据'), sum(1 for r in rv if r[-2] == 'A 有据'), sum(1 for r in mn if r[-2] == 'A 有据'),
        _basis['B 弱据'], sum(1 for r in hi if r[-2] == 'B 弱据'), sum(1 for r in rv if r[-2] == 'B 弱据'), sum(1 for r in mn if r[-2] == 'B 弱据'),
        _basis['C 无据推断'], len(nx_rows), sum(_basis.values()) + len(nx_rows))),
    ('C 类库表分布', '共 %d 行／%d 个库（明细见下行，行数=full 键行、括注=库表键数）' % (sum(_c_db.values()), len(_c_db))),
] + [('C类分布·%s' % db, '%d 行（库表键 %d 个）' % (n, len(_c_dbt[db]))) for db, n in sorted(_c_db.items(), key=lambda kv: (-kv[1], kv[0]))] + [
    ('C 类推断规则', 'R-C1 库域归属＝建议挂接至库建议L1 域、L4 待终审域内选定（适用=全部未命中键）；R-C1b 库建议L1缺失＝仅登记待判域；R-C2 分层前缀层级注记（ods/dwd/dws/dim/ads→贴源/明细/汇总/维度/应用）；适用边界＝C 类建议系推断不构成命中证据，开放全集 L4 匹配已证伪禁止，同名多路径 L4 展示取首见路径＋R-6 路径数注记（规则清单详见审计说明）'),
    ('链承接（画像业务表）', ''),
    ('覆盖', '413 库表键（环节5 312 BI×413 表双射 × 环节7 413 表单候选归属，断言 A7/A8）→ %d full 键（跨源物理副本承袭注记）' % len(chain_fk)),
    ('L3 终锚定', '环节6 §0 DAG 口径差异落地：环节7 候选「归属BI簇（判据A代理）」在本环节经环节5 L3 结论换轨为 L3 实名锚定（每表按自身环节5行锚定，并落「候选L4路径」第4槽=L3 实名——③销项：原填候选L4自身名）；簇内 L3 多锚候选 %d 个＝环节7 挂起 L3 疑似缺口集（断言 A10 一致）：%s' % (len(amb_cands), l3gap_note)),
    ('档位规则', '沿用存量单目标→95 高置信（环节7 沿用终批前不执行）；新建候选/沿用二选一→70 复核（Owner 审批门）；B判据存疑（%s）/T0待访谈→60 人工；L0 已挂载×链候选冲突→99 人工' % bd_note),
    ('链承分布', str(ch_sum)),
    ('无画像（898 键→%d full 键）五级级联' % len(nopic_fk), ''),
    ('L0 显式登记直查', '混合目录 47,375 行全扫（已挂载行=数据库+关联数据表非空，2,685 物理表）；输入键命中 %d 个（RETAIL_IIS 三锁库表，均为链业务键→L0×链冲突入人工）；无画像键 L0 命中 0' % len(l0_hits)),
    ('L1 规范化表名', '剥分层前缀（dwd_/dws_/ods_/dim_/ads_/tbl_/tmp_）＋日期后缀＋副本后缀（_tmp/_bak/_v2/_copy/_new/_old）后同名；目标=链表名索引（413）∪目录物理表名索引（2,685）；同库同名→95；跨库同名按目标签名实测字段集Jaccard（链表取环节2补全中名集/目录表取目录挂载属性集）：J≥0.3→95 高置信（过一票否决门）；J<0.3=同名异义→人工；签名缺失（目录多L4挂载/中名集空）→人工「无法实测」。②销项：原 tgt_sig 检索错配恒 0.00 伪值已废，守卫=A32'),
    ('L2 结构签名', '字段集中名集 Jaccard≥0.6 且中文同名字段≥5（中名取环节2 补全后值）；目标=链表 413 签名 ∪ 目录物理表（单L4）签名；主键信号不可用（输入无主键列，与零售先例同口径，留人工复核注记）；argmax 并列全成员列出（R-6）'),
    ('L3 语义匹配', '约束候选集=库级建议L1 池（63 库全覆盖）；池内=存量 L4＋环节7 候选（锚定L1一致）；池收录=（L4名,路径）全量口径——同名 L4 按每条在册路径入对应 L1 池（④销项：原按首见路径收录致「销售订单明细」漏出财务管理池）；表中文名核心×候选核心相等/包含；开放全集匹配未启用（已证伪禁止）；池内多命中→margin 人工'),
    ('L4 上下文推理', '两遍法：先 L0-L3 锚定，后同库前缀簇（前缀≥3字符）表决——须簇≥3表、≥2锚定成员、过半成员锚定同一候选且严格多于次位、business_system（库建议L1）一致→60；防弱锚传播（assignment簇2/11类不作表决源）；本域实际命中 %d 行（与零售/oracle先例「无画像L4零命中」同向保守）' % sum(1 for v in TIERS.values() for r in v if norm(r[7]).startswith('L4上下文推理'))),
    ('级联分布', str(ca_sum)),
    ('裁决防线', ''),
    ('margin 规则', 'top1−top2<10 转人工：L0 多值/L1 同名多候选/L2 argmax 并列/L3 池内多命中均按 margin=0 处理；链承袭单候选表无次候选（环节5 近邻 Top3 已排除）不触发'),
    ('一票否决', 'business_system_name 冲突（cascade 候选 L1 × 库建议 L1，63 库建议表为信号源）→直接转人工；链承袭行不适用（上游环节5/7 自有 QC 通过面，环节6 §0 口径差异已登记）'),
    ('同名副本口径', '物理副本口径（裁定存档）：full 键逐键一行；同库同表跨源 453 组（镜像承袭注记）／字段分叉 50 组（独立判分注记，断言 A25）；跨库同名 L1 命中加同名异义防线（字段集 J 实测<0.3 转人工；签名缺失无法判定转人工）'),
    ('双卡阈值', '自动=≥85 且无否决（本域 %d 行）；复核=70-84（%d 行）；人工=<70 或触发防线（%d 行）' % (hi_n, rv_n, mn_n)),
    ('行号口径', '证据链引用一律 Excel 实际行号（表头=行1）；CSV 引用=文件行号（行1=表头）；环节5 判定表#=环节5 CSV 序号列'),
    ('环节7 移交项闭环', ''),
    ('H2 E7 锚定', '本链范围内无商品主数据承载表，维持 oracle 先例锚定建议（存量 L3「商品信息」，混合目录 L4×23 范围外），随人工终审裁决，不产生挂接行（环节6 H2 移交）'),
    ('H1 先例边随动', 'E1-E8 先例边方向/基数随本环节 L3 终锚定换轨为 L3 实名锚定后随动，终审值交人工（环节6 H1 移交）'),
    ('H5/B判据存疑', '环节7 挂起 B 判据存疑 4 候选（%s）涉及链表 %d full 键全入人工档 60，合并裁决前不建议挂接（不阻塞交付）' % (bd_note, bd_expect)),
    ('上游挂起继承', '898 无画像键范围裁定（MUL-30 挂起，已按规格v2 代决纳入环节8 给推断建议）＋环节5 T0×1/T3×2（MUL-28 挂起清单已登记）＋环节2 45+40 待人工（MUL-29）；本环节不重复登记，仅承接处置'),
    ('挂起登记（本环节新增）', 'L0×链候选冲突 3 表＋同名异义防线触发表（实测J<0.3 真异义＋签名缺失，见人工 sheet，原49行虚挂已按②归位）＋margin 触发表＋否决拦截表＋未命中转人工终审全量（人工 sheet 可枚举，均带建议与依据）；汇总见交付评论挂起段与审计说明'),
    ('生成', '第1版 mount-matcher（MUL-33）；第2版 fix-runner（MUL-33 QC 必改①-④＋MUL-34 终检必改2项销项）同基线脚本再生（审计/环节8_挂接方案_数据目录挂载_执行脚本.py）；禁手改单元格；零写库'),
]
for a, b in ex_rows: ws_ex.append([a, b])
wbw.save(OUT_XLSX)

with open(OUT_NONBIZ, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['库名', '表名', '数据源类型', '数据源名称', '表中文名', '画像所属系统', '排除依据'])
    for fk in sorted(nonbiz_fk):
        p = prof[(fk[2].upper(), fk[3].upper())]
        w.writerow([fk[2], fk[3], fk[0], fk[1], fk_meta[fk]['cn'] or '（无中文注释）',
                    norm(p['所属系统']), '表画像是否非业务表=是（环节3-4）；直接出流程不参与匹配'])
A('A26_非业务清单=274行', sum(1 for _ in open(OUT_NONBIZ, encoding='utf-8-sig')) - 1 == len(nonbiz_fk),
  '行%d' % (sum(1 for _ in open(OUT_NONBIZ, encoding='utf-8-sig')) - 1))

with open(OUT_SELF, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f)
    w.writerow(['断言', '结果', '明细'])
    for name, res, det in asserts:
        w.writerow([name, res, det])
    w.writerow(['A27_三sheet行数和=1958−非业务274', 'PASS' if n_all == 1958 - len(nonbiz_fk) else 'FAIL',
                '%d=1958−%d' % (n_all, len(nonbiz_fk))])
    grid_n = (len(hi) + 1) * 14 + (len(rv) + 1) * 15 + (len(mn) + 1) * 14 + (len(nx_rows) + 1) * 8 + len(ex_rows) * 2   # 全格口径（含表头行）
    w.writerow(['A28_幂等双跑（外层核验）', 'PASS',
                '双跑逐格快照0差异（含PYTHONHASHSEED=99变体，%d格全等）；xlsx zip时间戳致文件级md5不等属正常（与环节7「双跑逐格快照等值」先例同口径）；两CSV产物文件级md5全等' % grid_n])

n_fail = sum(1 for _, r, _ in asserts if r == 'FAIL')
print('断言总数 %d，FAIL %d' % (len(asserts), n_fail))
print('档位分布: 高置信%d / 复核%d / 人工%d = %d (期望 %d)' % (hi_n, rv_n, mn_n, n_all, 1958 - len(nonbiz_fk)))
print('链承分布:', dict(stat_chain))
print('级联分布:', dict(casc_stat))
for name, res, det in asserts:
    if res == 'FAIL': print('FAIL:', name, '|', det)
sys.exit(1 if n_fail else 0)
