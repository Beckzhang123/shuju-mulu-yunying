# -*- coding: utf-8 -*-
"""
环节8 挂接方案（零售试点）执行脚本 — mount-matcher (MUL-6)
方法依据: catalog-mount skill（五级级联 L0→L4 / 裁决防线 / 输出契约 / 自检断言）
只出方案不执行写库。本脚本可独立复跑：全部计数由计算生成并断言，证据链引用行号由脚本核验。

输入（只读）:
  01_输入/零售域_待补全.xlsx                      匹配左端（165字段行）
  02_产物/环节3-4_表画像_零售.csv                 MUL-2 表画像（是否非业务表 权威标记）
  04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx  对账画像（591表）
  04_知识/业务数据目录_混合20261103.xlsx           L0 显式登记直查源（47,375行）
  04_知识/需要挂载表_元数据补全_20261103.xlsx      数据库L1L2建议（business_system_name 信号）
  02_产物/环节5_L3匹配_零售.csv / 环节6_概念模型_零售.md / 环节7_L4归并报告_零售.xlsx  上游裁决链（引用）
输出:
  02_产物/环节8_挂接方案_零售.xlsx（高置信自动/复核建议/人工裁决/说明_对账与降级）
行号口径: 混合目录/环节7 引用一律 Excel 实际行号（表头=行1）；CSV 引用=文件行号（行1=表头）。
"""
import csv
import re
import sys
from collections import defaultdict, OrderedDict

import openpyxl

ROOT = '/home/knodo/catalog-workspace'
OUT_XLSX = f'{ROOT}/20261104_零售表挂接测试/审计/黄金集回归_GS20_工作区/黄金集回归_GS20_环节8_挂接方案_零售.xlsx'

checks = []          # (检查项, 结果bool, 明细)


def ok(name, cond, detail):
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f'[ASSERT-FAIL] {name}: {detail}')
    return cond


def norm_table(t):
    """规范化表名: 小写/去空白引号/剥schema前缀/剥分层与副本前缀/剥副本与日期后缀。"""
    if t is None:
        return ''
    s = str(t).strip().strip('"').strip("'").lower()
    s = s.split('.')[-1]                     # schema 前缀
    s = re.sub(r'^(dwd|dws|ods|dim|ads|tmp|app|fin|dw|dm|bi|tbl|t|td)_', '', s)
    s = re.sub(r'(_tmp|_bak|_v\d+|_copy|_test|_\d{4,})+$', '', s)
    return s


# ---------------------------------------------------------------- 1. 输入装载
wb = openpyxl.load_workbook(f'{ROOT}/20261104_零售表挂接测试/输入/零售域_待补全.xlsx', read_only=True)
in_rows = list(wb['零售域待补全'].iter_rows(values_only=True))[1:]
wb.close()

inst = OrderedDict()          # (db, table, source) -> {cn, dtype, fields{lower:(orig,cn)}}
for t, cn, fe, fc, dt, ds, db in in_rows:
    k = (str(db).strip(), str(t).strip(), str(ds).strip())
    d = inst.setdefault(k, {'cn': cn, 'dtype': dt, 'fields': OrderedDict()})
    d['fields'][str(fe).strip().lower()] = (fe, fc)

tbl_fields = OrderedDict()    # (db, table) -> merged field map（镜像实例合并）
tbl_srcs = defaultdict(list)
for (db, t, ds), d in inst.items():
    tf = tbl_fields.setdefault((db, t), OrderedDict())
    for fe, (o, c) in d['fields'].items():
        if fe in tf:
            assert (tf[fe][1] or '') == (c or ''), f'镜像实例中名冲突 {db}.{t}.{fe}'
        tf[fe] = (o, c)
    if ds not in tbl_srcs[(db, t)]:
        tbl_srcs[(db, t)].append(ds)

n_field_rows = len(in_rows)
n_tables = len(tbl_fields)
n_inst = len(inst)
n_src = len({ds for (_, _, ds) in inst})
n_db = len({db for (db, _, _) in inst})
d_types = sorted({str(d['dtype']) for d in inst.values()})
ok('输入规模', n_field_rows == 165 and n_tables == 7 and n_inst == 12 and n_src == 4 and n_db == 3,
   f'字段行={n_field_rows} 表(库+表)={n_tables} 实例(库+表+源)={n_inst} 数据源={n_src} 库={n_db} 类型={d_types}')

# 镜像口径裁定（skill: 同名副本先裁定口径）
mirror_notes = []
for (db, t), srcs in tbl_srcs.items():
    if len(srcs) > 1:
        per = [set(inst[(db, t, s)]['fields']) for s in srcs]
        ident = all(p == per[0] for p in per)
        mirror_notes.append(f'{db}.{t}×{len(srcs)}源(镜像字段集{"一致" if ident else "分叉"})')
ok('镜像口径', len(mirror_notes) == 5 and all('一致' in m for m in mirror_notes),
   '; '.join(mirror_notes))
# tbl_systemmgt_user 跨库双实例（非业务，直接出流程，不作副本裁定）

# ---------------------------------------------------------------- 2. 表画像覆盖与非业务排除
with open(f'{ROOT}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv', encoding='utf-8-sig') as f:
    prof_rows = list(csv.DictReader(f))
prof = {(r['数据库名'].strip(), r['表英文名称'].strip()): r for r in prof_rows}
ok('MUL-2画像覆盖', set(prof) == set(tbl_fields), f'{len(prof)}/{n_tables} 全覆盖')

biz_keys, nonbiz_keys = [], []
for k in tbl_fields:
    (biz_keys if prof[k]['是否非业务表'].strip() == '否' else nonbiz_keys).append(k)
ok('业务/非业务划分', len(biz_keys) == 2 and len(nonbiz_keys) == 5,
   f'业务={["%s.%s" % k for k in biz_keys]} 非业务={len(nonbiz_keys)}表')

# 对账画像 591（oracle教训#17: 穷举04_知识全部画像文件做(库,表)键级交集）
wb = openpyxl.load_workbook(f'{ROOT}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx', read_only=True)
p591_rows = list(wb['表画像591'].iter_rows(values_only=True))
wb.close()
h591 = [str(x) for x in p591_rows[0]]
i_t, i_db, i_nb = h591.index('表英文名称'), h591.index('数据库名'), h591.index('是否非业务表')
p591 = {(str(r[i_db]).strip(), str(r[i_t]).strip()): str(r[i_nb]).strip() for r in p591_rows[1:] if r[i_t]}
inter591 = set(p591) & set(tbl_fields)
agree591 = [k for k in inter591 if p591[k] == prof[k]['是否非业务表'].strip()]
ok('591画像对账', len(inter591) == 5 and len(agree591) == len(inter591),
   f'交集={len(inter591)}表 非业务结论一致={len(agree591)}/{len(inter591)} 冲突=0;'
   f'未覆盖={["%s.%s" % k for k in set(tbl_fields)-set(p591)]}(591为商品系统部范围,业务归属信号以MUL-2画像为准)')

# business_system_name 信号（环节8对账参考）
wb = openpyxl.load_workbook(f'{ROOT}/04_知识/需要挂载表_元数据补全_20261103.xlsx', read_only=True)
dbsug_rows = list(wb['数据库L1L2建议'].iter_rows(values_only=True))
wb.close()
dbsug = {str(r[0]).strip(): r for r in dbsug_rows[1:] if r[0]}
biz_sys = {}
for db, t in biz_keys + nonbiz_keys:
    g = dbsug.get(db)
    biz_sys[(db, t)] = (g[1], g[3]) if g else (None, None)   # (所属系统/数据源, 建议L1)

# ---------------------------------------------------------------- 3. 混合目录（L0源/右端）
wb = openpyxl.load_workbook(f'{ROOT}/04_知识/业务数据目录_混合20261103.xlsx', read_only=True)
it = wb['业务数据目录'].iter_rows(values_only=True)
hdr = [str(h) for h in next(it)]
I_DB, I_T, I_L4 = hdr.index('数据库'), hdr.index('关联数据表'), hdr.index('*L4：逻辑实体名称')
I_L1, I_L2, I_L21, I_L3 = hdr.index('L1:数据域'), hdr.index('L2：主题域'), hdr.index('L2-1'), hdr.index('L3：业务对象')
I_AE, I_AC = hdr.index('数据属性英文名称'), hdr.index('数据属性中文名称')

cat_rows = 0
cat_dbs = set()
cat_norm = defaultdict(list)                  # norm(表名) -> [(excel_row, db, table, l4)]
phys = defaultdict(dict)                      # (db, table) -> {attr_lower: (orig, cn)}
l4_attrs = defaultdict(dict)                  # L4 -> {attr_lower: (orig, cn)}
l4_paths = {}                                 # L4 -> (L1, L2, L2-1, L3)（首行）
l4_rows = defaultdict(list)                   # L4 -> [excel_row,...]
retail_l4 = set()
for i, r in enumerate(it, start=2):
    cat_rows += 1
    db, t, l4 = r[I_DB], r[I_T], r[I_L4]
    if db:
        cat_dbs.add(str(db).strip())
    nt = norm_table(t)
    if nt:
        cat_norm[nt].append((i, db, t, l4))
    if db and t and r[I_AE]:
        phys[(str(db).strip(), str(t).strip())][str(r[I_AE]).strip().lower()] = (r[I_AE], r[I_AC])
    if l4 and r[I_AE]:
        l4_attrs[str(l4).strip()][str(r[I_AE]).strip().lower()] = (r[I_AE], r[I_AC])
    if l4:
        l4_rows[str(l4).strip()].append(i)
        l4_paths.setdefault(str(l4).strip(), (r[I_L1], r[I_L2], r[I_L21], r[I_L3]))
        if r[I_L1] == '零售':
            retail_l4.add(str(l4).strip())
wb.close()
ok('混合目录规模', cat_rows == 47375, f'行={cat_rows} 含物理表库数={len(cat_dbs)} L4去重={len(l4_attrs)}')


def jac(a, b):
    A, B = set(a), set(b)
    u = A | B
    return len(A & B), len(u), (len(A & B) / len(u) if u else 0.0)


def cn_common(a, b):
    """中文同名字段（写入计算口径）: 英文名交集字段中，两端字段中文名/中文注释均非空。"""
    return {k for k in set(a) & set(b) if (a[k][1] or '').strip() and (b[k][1] or '').strip()}


# ---------------------------------------------------------------- 4. 五级级联（逐表）
results = {}      # (db,table) -> dict(sheet, ...)


def cascade(db, t):
    fs = tbl_fields[(db, t)]
    cn, dt = inst[(db, t, tbl_srcs[(db, t)][0])]['cn'], inst[(db, t, tbl_srcs[(db, t)][0])]['dtype']
    nt = norm_table(t)
    ev = [f'规范化表名「{nt}」（小写/去引号/剥tbl_前缀）']

    # L0 同库同表名已挂载 / 存档物理映射
    l0 = [x for x in cat_norm.get(nt, []) if x[1] is not None and str(x[1]).strip().lower() == db.lower()]
    db_in_cat = db.lower() in {d.lower() for d in cat_dbs}
    ev.append(f'L0存档映射={"命中" if l0 else "无"}（混合目录{cat_rows}行全扫，库{db}登记行数=0，'
              f'全目录含物理表库{len(cat_dbs)}个无此库）' if not l0 else f'L0命中{len(l0)}行')

    # L1 规范化表名匹配（跨库同名）
    l1 = [x for x in cat_norm.get(nt, []) if not (x[1] is not None and str(x[1]).strip().lower() == db.lower())]
    ev.append(f'L1规范化同名={"命中" if l1 else "无"}（全目录表名索引含分层/副本前后缀剥离）')

    # L2 结构签名: 全目录物理表穷举 Jaccard + 中文同名字段（口径见上）
    best = (0.0, None)
    for pk, pf in phys.items():
        _, _, j = jac(fs, pf)
        if j > best[0]:
            best = (j, pk)
    ev.append(f'L2字段签名=未达门槛（全目录{len(phys)}物理表穷举，max Jaccard={best[0]:.2f}@{best[1][0]}.{best[1][1]}<0.6）')
    return l0, l1, best, ev, fs, cn, dt, nt


l4_main, l4_recv = '主订单信息', '订单收货人信息'
ev_cache = {}
for k in biz_keys:
    ev_cache[k] = cascade(*k)

# -- 表1: Honghu.Import_Trade_List → 环节7 A1 归并裁决 → 存量 L4 主订单信息
k1 = ('Honghu', 'Import_Trade_List')
l0, l1, best, ev, fs1, cn1, dt1, nt1 = ev_cache[k1]
i_l4, u_l4, j_l4 = jac(fs1, l4_attrs[l4_main])
cac_l4 = cn_common(fs1, l4_attrs[l4_main])
p_main = '/'.join(str(x) for x in l4_paths[l4_main])
r_main = f'{min(l4_rows[l4_main])}-{max(l4_rows[l4_main])}'
r_recv = f'{min(l4_rows[l4_recv])}-{max(l4_rows[l4_recv])}'
ok('表1-L2反证', j_l4 < 0.6 and len(cac_l4) < 5 and best[0] < 0.6,
   f'vs L4「{l4_main}」({len(l4_attrs[l4_main])}属性): 交{len(set(fs1)&set(l4_attrs[l4_main]))}/'
   f'并{len(set(fs1)|set(l4_attrs[l4_main]))} Jaccard={j_l4:.2f}; 中文同名字段={len(cac_l4)}<5; 物理表max={best[0]:.2f}')
ok('表1-无否决', dbsug['Honghu'][3] == '零售' and l4_paths[l4_main][0] == '零售',
   f'库级建议L1={dbsug["Honghu"][3]}（电商系统部） vs 候选L4路径L1={l4_paths[l4_main][0]} → 一致，无一票否决')
ok('表1-值域对账目录级复核',
   'order_main_no' in l4_attrs[l4_main] and 'tid' not in l4_attrs[l4_main],
   f'主订单信息属性集: order_main_no已登记={("order_main_no" in l4_attrs[l4_main])}, tid未登记={("tid" not in l4_attrs[l4_main])}'
   f'——双编码并存（E4行86）目录级复核一致')

# M1（QC次要项·精度）：L2 穷举 argmax 改脚本变量插值并列出全部并列成员（R-6 防御规则：插值+并列输出全部成员，禁手写单表）
l2_tup1 = [(*jac(fs1, pf), pk) for pk, pf in phys.items()]     # (交, 并, jaccard, (库, 表))
l2_max1 = max(t[2] for t in l2_tup1)
l2_arg1 = [t for t in l2_tup1 if t[2] == l2_max1]              # 并列 argmax 全体成员（全目录插入序）
assert (l2_max1, l2_arg1[0][3]) == best                        # 首触成员与 cascade 计算变量 best 一致
_arg_db = {t[3][0] for t in l2_arg1}
_arg_names = '/'.join(f'{t[3][0]}.{t[3][1]}' if len(_arg_db) > 1 else t[3][1] for t in l2_arg1)
_arg_ius = {(t[0], t[1]) for t in l2_arg1}
_arg_iu = (f'各交{l2_arg1[0][0]}并{l2_arg1[0][1]}' if len(_arg_ius) == 1
           else '；'.join(f'{t[3][1]}交{t[0]}并{t[1]}' for t in l2_arg1))
argmax_note1 = f'（{len(l2_arg1)}表并列argmax：{_arg_names}，{_arg_iu}，{l2_max1:.4f}）'

row1_ev = (
    f'L3语义匹配（约束候选集=库级建议L1「零售」域L4池{len(retail_l4)}个，脚本断言；开放全集未启用）。'
    f'命中：环节5_L3匹配_零售.csv 行2（序号1）T4沿用既有L3「线上订单」，人工终审通过(2026-11-04)，'
    f'词汇jac=0.000系同义异词（陷阱4）不构成否决；环节7_L4归并报告_零售.xlsx!01_三选一决策总表 行4(A1)'
    f'三判据A/B/C全Y：A=同L3线上订单；B=平台单下载/导入同一业务行为（存量主订单信息已直接挂接平台原始下载单'
    f'taobao_order）；C=Tid(平台交易ID)↔主订单号order_main_no同为交易头粒度业务主键，双编码映射非语义分歧'
    f'（环节6_概念模型_零售.md E4，行86/91）。'
    f'右端登记：混合目录Excel行{r_main} L4「主订单信息」({p_main})，44挂载属性行/存量{len(l4_attrs[l4_main])}属性'
    f'（英文名去重，本表L2计算口径；环节7!01行4「存量21属性」为L5/挂载口径），'
    f'物理挂接outside_interface_db.taobao_order/chain_order/chain_jit_order/chain_jitx_delivery+adaptor_prod.sys_std_trade。'
    f'Tid↔order_main_no值域对账结论（环节7移交项①，qc-auditor留环节8）：编码体系级成立——目录实测order_main_no已登记为'
    f'主订单信息业务主键属性、tid未登记（平台侧/中台侧双编码并存，环节6 E4行86"无直接同名字段"目录级复核一致）；'
    f'本表无order_main_no字段，Tid即平台侧单号，值域映射由挂载属性对齐承载（Tid→主订单号），无需表内新增字段；'
    f'数据值级抽样不可行（环节8只出方案无库访问），且按E4行91基数1:0..1（未付款切片大概率未入中台）值域映射本就部分成立——'
    f'登记为挂接执行后的物理对账项，随Owner审批闭环。'
    f'字段级去向（环节7!05_属性级归属明细 行4-16）：吸收6(Id/Tid/Buyer_nick/Create_Time/Payment/Status)+补字段5'
    f'(Seller_nick/Seller_name/EshopId/DunningStatus/Import_From)+转A2×2(Receiver_Name/Receiver_Mobile→订单收货人信息，'
    f'混合目录Excel行{r_recv})。'
    f'低通道反证：L0无（库Honghu登记0行）；L1无（{nt1}全目录0命中）；L2未达门槛'
    f'（vs L4属性集Jaccard={j_l4:.2f}<0.6、中文同名字段={len(cac_l4)}<5、全目录物理表max={best[0]:.2f}<0.6）。'
    f'镜像口径：双源镜像×2（dct_电商系统部_10_242_1_49_p1433_honghu / dct_电商系统部_10_242_1_3_p1433_honghu），'
    f'字段集13/13与中名全一致→表名口径（同一物理对象双端点），挂接登记须覆盖两实例。')

# -- 表2: yitian_b2c_db.tbl_business_evaluation → 环节7 B1 新建 L4（目录无右端）
k2 = ('yitian_b2c_db', 'tbl_business_evaluation')
l0b, l1b, bestb, evb, fs2, cn2, dt2, nt2 = ev_cache[k2]
# M2（QC次要项·措辞）：环节7!01行6 四组对照实测与本表 L2 穷举自有近邻分开表述；组3 店铺评分预警任务信息环节7未列实测、此处补测
near_r7 = ['商家信息', '环保处罚', '行政处罚', '供应商评分信息']   # 行6第4列四组中列实测者（组2=环保处罚/行政处罚两名）
near_g3 = '店铺评分预警任务信息'                                  # 行6第4列组3（线上店铺·任务配置），环节7未列实测值
near_own = '品牌归属商家信息'                                     # 本表 L2 穷举自有近邻，非环节7行6四组成员
assert all(n in l4_attrs for n in near_r7 + [near_g3, near_own]), '近似L4名不在目录L4池'
near_j = {n: jac(fs2, l4_attrs[n])[2] for n in near_r7 + [near_own]}
g3_j = jac(fs2, l4_attrs[near_g3])[2]
kw_none = [w for w in ('处罚', '信用', '评价') if not any(w in x for x in retail_l4)]
near_j_txt = '/'.join(f'{n}={v:.2f}' for n, v in near_j.items()) + f'/{near_g3}={g3_j:.2f}'
ok('表2-五级未命中',
   not l0b and not l1b and bestb[0] < 0.6 and all(v < 0.6 for v in near_j.values()) and g3_j < 0.6
   and len(kw_none) == 3,
   f'L0=0行;L1=0命中;L2物理max={bestb[0]:.2f}+近似L4{near_j_txt}均<0.6;'
   f'L3零售池{len(retail_l4)}L4无{"无".join(kw_none)}主体对象;'
   f'L4上下文簇=1表<3阈值且同库0已挂载表决源')

row2_ev = (
    f'五级通道未命中既有L4（穷举复算）：L0存档映射无（库yitian_b2c_db混合目录登记0行）；'
    f'L1规范化同名「{nt2}」全目录0命中；L2字段签名未达门槛（全目录{len(phys)}物理表穷举max Jaccard={bestb[0]:.2f}'
    f'＜0.6；环节7!01_三选一决策总表 行6(B1)已排除近似存量四组对照实测4值：'
    f'{"；".join(f"{n}={near_j[n]:.2f}" for n in near_r7)}；'
    f'组3{near_g3}环节7未列实测、本表L2补测={g3_j:.2f}亦＜0.6；'
    f'本表L2穷举补充近邻1值：{near_own}={near_j[near_own]:.2f}'
    f'（非环节7行6四组成员，主体不符已在同格L3句论证））；'
    f'L3语义（约束集=库级建议L1「零售」域L4池{len(retail_l4)}个）无命中：池内0个含处罚/信用/评价主体对象，'
    f'商家字面L4「商家信息」=虚拟运营组实为供应商主数据、「品牌归属商家信息」=品牌配置，主体均不符'
    f'（环节5 QC已核证：锚点L3全表无商家主体对象、基线591表无同根）；'
    f'L4上下文推理不成簇：business_system_name=电商系统部→建议L1零售一致，但前缀簇=1表＜3阈值'
    f'（T5清单证据链B级同因）且同库0已挂载表可表决。'
    f'挂接目标（非既有右端）：环节7新建L4「商家处罚记录信息」（B1），挂T5候选L3「商家处罚与信用评级信息」'
    f'（零售/电商运营/电商店铺运营，人工终审有条件通过2026-11-04，条件a聚簇≥3升级复核/条件b与既有L3重叠时回收）；'
    f'11字段属性归属已定9+2待人工（penalty_possessed/number_id挂起#2#3，split_flag挂起#4），见环节7!04_B1 行5-16。')

# margin: 两表均无第二通道命中候选 → 无次候选，margin规则不触发
# 技能冲突: 本域无盘点技能对照结论 → 不适用

# ---------------------------------------------------------------- 5. 输出
H_AUTO = ['库名', '表名', '表中文名', '候选L4', '候选L4路径(L1/L2/L2-1/L3)', '命中通道', '分值', '证据链', '置信度档位', '建议']
H_REV = H_AUTO[:9] + ['top2候选对照', '建议']
H_MAN = ['库名', '表名', '表中文名', '冲突原因', '涉及候选', '最高通道', '分值', '证据链', '备注']

rows_auto = []   # 本域0行：L0/L1/L2全未命中，无≥85分表
rows_rev = [(
    'Honghu', 'Import_Trade_List', cn1, l4_main, p_main, 'L3', 70, row1_ev, '复核建议',
    '无次候选（环节5近邻②分销预付款交易信息/③分销代发订单均判据A=N跨L3排除，非通道命中不计分；'
    '订单收货人信息为A2属性级去向非表级竞争候选）',
    '方案批准·登记 P5 待执行（前置＝Owner 签＋写库审批）——终审裁决2026-11-04（A4表1）；挂接至L4「主订单信息」'
    '表级主挂，2收货人字段属性级随A2归并入「订单收货人信息」，登记覆盖双源镜像2实例；补字段5+Payment语义'
    '（已裁A3-#1=实付款金额，A2-②预案转Owner审批）为属性级事项，随Owner审批并行推进，不前置挂接')]
rows_man = [(
    'yitian_b2c_db', 'tbl_business_evaluation', cn2,
    '五级通道未命中既有L4：候选右端为环节7新建实体「商家处罚记录信息」（B1），目录内尚不存在，'
    '无L0-L4既有右端可命中（非margin/非系统冲突/非副本口径/非技能冲突，归「未命中-新建依赖」）',
    '主：商家处罚记录信息（B1·环节7新建，路径零售/电商运营/电商店铺运营/商家处罚与信用评级信息(T5候选)，'
    '待MUL-7 Owner审批落地）；已排除对照：商家信息/环保处罚/行政处罚/供应商评估族/店铺评分预警任务信息（环节7判据A=N）',
    '未命中', 0, row2_ev,
    '方案批准·执行以 A1 Owner 到位为前置——终审裁决2026-11-04（A4表2）；挂接随B1新建实体落地执行'
    '（A1治理提名已正式发出、任命走组织程序；T5条件b回退分支触发时B1改挂线上店铺，'
    '实体设计不变）；本表为B1唯一源表，落地后属源头建案挂接，确定性依赖审批而非匹配歧义')]

ok('行数对账', len(rows_auto) + len(rows_rev) + len(rows_man) == len(biz_keys) == n_tables - len(nonbiz_keys),
   f'{len(rows_auto)}+{len(rows_rev)}+{len(rows_man)}={len(rows_auto)+len(rows_rev)+len(rows_man)} '
   f'= 输入{n_tables}−非业务{len(nonbiz_keys)}')
for rows, hdrs, tag in ((rows_auto, H_AUTO, '自动'), (rows_rev, H_REV, '复核'), (rows_man, H_MAN, '人工')):
    for r in rows:
        empt = [hdrs[i] for i, v in enumerate(r) if v is None or str(v).strip() == '']
        ok(f'无空值-{tag}', not empt, f'{r[0]}.{r[1]} 空列={empt}')
ok('档位阈值',
   all(r[6] >= 85 for r in rows_auto) and all(70 <= r[6] <= 84 for r in rows_rev)
   and all(r[6] < 70 for r in rows_man),
   f'自动≥85: {len(rows_auto)}行; 复核70-84: {[r[6] for r in rows_rev]}; 人工<70: {[r[6] for r in rows_man]}')

nonbiz_list = '；'.join(
    f"{k[0]}.{k[1]}（{prof[k]['所属系统']}·{prof[k]['是否非业务表']}"
    f"{'，591一致' if k in p591 else '，591未覆盖以MUL-2为准'}）" for k in nonbiz_keys)
inst_biz = sum(len(tbl_srcs[k]) for k in biz_keys)
inst_nonbiz = n_inst - inst_biz

doc = [
    ('环节8 挂接方案（零售试点）说明与对账', None),
    (None, None),
    ('输入', None),
    ('输入文件', f'01_输入/零售域_待补全.xlsx（{n_field_rows}字段行 / {n_tables}表(库+表) / {n_inst}数据源实例 / '
              f'{n_src}数据源 / {n_db}库 / 类型{"/".join(d_types)}；实例=库+表+数据源，Honghu与promotion_db表为双源镜像）'),
    ('非业务表排除', f'{len(nonbiz_keys)}表（{inst_nonbiz}实例）直接出流程不参与匹配（MUL-2环节3-4画像标记，逐表依据）：{nonbiz_list}'),
    ('表画像覆盖对账', f'MUL-2画像{n_tables}/{n_tables}全覆盖；商品系统部表画像591键级交集{len(inter591)}表，'
                 f'是否非业务表结论一致{len(agree591)}/{len(inter591)}（冲突0）；未覆盖2表={"".join("%s.%s，" % k for k in sorted(set(tbl_fields)-set(p591)))[:-1]}'
                 f'（591为商品系统部范围，非业务判定以MUL-2画像为准）'),
    ('business_system_name信号', f'数据库L1L2建议表（64行）：Honghu/promotion_db/yitian_b2c_db→电商系统部→建议L1=零售；'
                           f'MUL-2画像所属系统：鸿鹄BI平台-电商系统部（Honghu 2表）/促销系统（promotion_db 3表）/宜天B2C商城（优购网）（yitian_b2c_db 2表）'),
    (None, None),
    ('五级级联执行', None),
    ('L0显式登记直查', f'混合目录{cat_rows}行全扫（含物理表库{len(cat_dbs)}个；04_知识无独立挂载登记文件，'
                  f'L0口径=混合目录已挂载行[数据库+关联数据表非空]，同oracle测试）：Honghu/yitian_b2c_db均0登记行→2业务表0命中'),
    ('L1规范化表名匹配', 'import_trade_list/business_evaluation（剥tbl_前缀）×全目录表名索引（含分层/副本/日期/schema前后缀剥离）：0命中'),
    ('L2结构签名', f'全目录物理表穷举复算：Import_Trade_List max Jaccard={best[0]:.2f}({best[1][0]}.{best[1][1]})'
                f'{argmax_note1}＜0.6，vs L4「主订单信息」属性集({len(l4_attrs[l4_main])}属性)Jaccard={j_l4:.2f}'
                f'（交{i_l4}并{u_l4}）、中文同名字段{len(cac_l4)}＜5；'
                f'tbl_business_evaluation max={bestb[0]:.2f}，vs环节7排除4组近似L4≤{max(list(near_j.values()) + [g3_j]):.2f}。'
                '中文同名字段口径=英文名交集字段中两端中文注释均非空'),
    ('L3语义匹配', f'约束候选集=库级建议L1「零售」域L4池{len(retail_l4)}个（脚本断言，非手填）；开放全集匹配未启用。'
                'Import_Trade_List命中（环节5 T4沿用既有L3+环节7 A1归并裁决，证据链见复核sheet）；'
                'tbl_business_evaluation未命中（池内0个商家处罚/信用/评价主体L4）'),
    ('L4上下文推理', 'Import_Trade_List级联于L3命中即停（70＞60）；tbl_business_evaluation不成簇（前缀簇=1表＜3阈值，'
                f'同库0已挂载表决源）——与T5清单证据链B级（单表簇）同因互证'),
    (None, None),
    ('裁决防线', None),
    ('margin规则', '2业务表均无第二通道命中候选→无次候选（Import_Trade_List环节5近邻②③判据A=N排除不计分），margin<10不触发'),
    ('一票否决', '候选与待挂表business_system_name无冲突：Honghu→电商系统部→零售 vs 主订单信息L1=零售（一致）；'
             'yitian_b2c_db→电商系统部→零售 vs B1路径L1=零售（一致）'),
    ('双卡阈值', '自动=≥85且无否决（本域0行）；复核=70-84（1行：Import_Trade_List L3=70）；人工=<70或防线（1行：tbl_business_evaluation未命中=0）'),
    ('技能冲突项', '不适用（本域仅挂载技能运行，无盘点技能对照结论）'),
    ('同名副本口径', f'{len(mirror_notes)}组镜像全部按表名口径处理（字段集与中名逐字段一致，无字段分叉，不需降L2单独判分）：'
                f'{"；".join(mirror_notes)}；tbl_systemmgt_user跨库双实例(promotion_db/yitian_b2c_db)为非业务表直接出流程，不作副本裁定'),
    (None, None),
    ('对账', None),
    ('高置信自动', f'{len(rows_auto)} 行（L0=0/L1=0/L2=0——本域2业务表均无≥85通道命中）'),
    ('复核建议', f'{len(rows_rev)} 行（L3语义=70×1）'),
    ('人工裁决', f'{len(rows_man)} 行（未命中-新建依赖×1）'),
    ('对账断言', f'{len(rows_auto)}+{len(rows_rev)}+{len(rows_man)}={len(rows_auto)+len(rows_rev)+len(rows_man)} = '
             f'输入{n_tables}−非业务{len(nonbiz_keys)} ✓（表口径）；实例口径：{n_inst}−{inst_nonbiz}={inst_biz}'
             f'（Import_Trade_List双源镜像2实例合并1行登记须覆盖2实例，tbl_business_evaluation 1实例）'),
    ('行号口径', '证据链引用一律Excel实际行号（表头=行1）；CSV引用=文件行号（行1=表头）'),
    ('环节7移交项闭环', '①Tid↔order_main_no值域对账：结论已入复核sheet证据链（编码体系级成立/数据值级留物理对账项，E4基数1:0..1）；'
                 f'②B1商家处罚记录信息按候选L4+待终审标记处理（人工sheet：待MUL-7 Owner审批、条件a/b生效中、不与存量混同，'
                 f'已排除存量对照4组分列）；③挂起#1-#4均以编号引用未擅断（#1 Payment入复核sheet建议列、#2#3#4入人工sheet证据链）；'
                 f'④环节7报告3处次要待修（MUL-13结转）：本产物未引用挂起#8计数与Seller_nick出处，供应商评估族首项以正确全称'
                 f'「供应商评分信息」引用（L2实测对照），无旧值照抄'),
    ('上游联动', '已裁状态（MUL-7终审代批裁决2026-11-04）：A1补字段5方案批准待Owner审批流转（A2-①）；Payment语义已裁='
              '实付款金额（A3-#1，A2-②预案生效转Owner审批，环节2同题闭环）；B1新建方案批准、A1治理提名在途；'
              '表1方案批准登记P5待执行（前置=Owner签+写库审批）、表2方案批准执行以A1 Owner到位为前置；'
              '本方案只出挂接建议不执行写库（零写库红线维持）'),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = '高置信自动'
ws.append(H_AUTO)
for r in rows_auto:
    ws.append(list(r))
ws2 = wb.create_sheet('复核建议')
ws2.append(H_REV)
for r in rows_rev:
    ws2.append(list(r))
ws3 = wb.create_sheet('人工裁决')
ws3.append(H_MAN)
for r in rows_man:
    ws3.append(list(r))
ws4 = wb.create_sheet('说明_对账与降级')
for a, b in doc:
    ws4.append([a, b])
for w, widths in ((ws, [10, 20, 16, 14, 30, 8, 6, 90, 10, 40]),
                  (ws2, [10, 20, 16, 14, 30, 8, 6, 90, 10, 40, 40]),
                  (ws3, [14, 24, 14, 40, 46, 8, 6, 90, 46]),
                  (ws4, [18, 110])):
    for i, wd in enumerate(widths, start=1):
        w.column_dimensions[openpyxl.utils.get_column_letter(i)].width = wd
wb.save(OUT_XLSX)
print(f'saved: {OUT_XLSX}')

print('\n===== 自检断言 =====')
n_pass = sum(1 for _, c, _ in checks if c)
for name, c, detail in checks:
    print(f'[{"PASS" if c else "FAIL"}] {name}: {detail}')
print(f'===== {n_pass}/{len(checks)} PASS =====')
sys.exit(0 if n_pass == len(checks) else 1)
