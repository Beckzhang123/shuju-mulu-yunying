#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节6 概念模型（C档表全流程重跑 MUL-59/MUL-55）生成+核验脚本。

生成 20261106_C档表全流程重跑/产物/环节6_概念模型_C档重跑.md 并做证据存在性+建模铁律自检。
断言失败即中止（exit 1）；全绿打印 PASS 汇总（自检记录由本脚本落 审计/）。
所有证据字符串由脚本从上游产物回源插值，禁手填（R-6）。

与主链（MUL-32 数据目录挂载）的口径差异（必读，同步写入审计说明）：
1. 范围＝环节8 现行终态 C档 731 归一物理键（MUL-56 Step0 正本；主链 593 画像键与本域
   731 键实测零交叠——本域＝主链范围外 898 键中的 C 档主体，财务共享/核算/税务域为主）；
2. oracle 链 E1-E8 先例边端点表与本域实测零交叠（118 键∩731 键=0），不继承边实例，
   四源证据框架（FK/DB/LIN/BR）与判据A口径代理（BI 簇）沿用主链 QC PASS 方法论；
3. 本链环节5（MUL-58 L3匹配重跑）与环节6/7 并行、非本环节上游——L3 终锚定在环节8 重跑完成；
4. 画像带依据分级列（A/B/C，MUL-57 升级证据规则产物）：簇表与移交项逐级携带构成；
5. QC 观察项移交消费（catalog-lead 放行评论）：retail_nc 大小写并写口径＋边界判定项复核登记。
"""
import csv
import hashlib
import os
import re
import sys
import collections

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = f"{ROOT}/20261106_C档表全流程重跑"
PROFILE = f"{TASK}/产物/环节3-4_表画像_C档重跑.csv"
STEP0 = f"{TASK}/输入/C档键清单_20261106.csv"
E2 = f"{ROOT}/20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
MAIN6 = f"{ROOT}/20261105_数据目录挂载任务/产物/环节6_概念模型_数据目录挂载.md"
MAIN7 = f"{ROOT}/20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx"
OPROFILE = f"{ROOT}/20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = f"{TASK}/产物/环节6_概念模型_C档重跑.md"
SELFCHK = f"{TASK}/审计/自检记录_环节6_概念模型_C档重跑.csv"

PROFILE_MD5 = "cea4b2331ac9ac9790c4df26a7980895"  # catalog-lead 放行评论钉定（commit 6bf9647 blob）

_results = []


def check(name, ok, detail=""):
    _results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL"), name, ("| " + detail if detail else ""))
    if not ok:
        sys.exit(1)


def load_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5_of(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def root_of(bi):
    return re.sub(r"（[^（）]*）\s*$", "", bi).strip()


def pkey(r):
    return (r["表英文名称"].strip(), r["数据库名"].strip().lower())


profile = load_csv(PROFILE)
step0 = load_csv(STEP0)

# ---------- A0 输入基线（P1：放行评论钉定口径） ----------
check("A0 输入基线：表画像 md5==放行评论钉定值（commit 6bf9647 blob）；Step0 键清单 731 行与画像物理键双向闭合",
      md5_of(PROFILE) == PROFILE_MD5
      and len(step0) == 731
      and {(r["表名"].strip(), r["数据库名"].strip().lower()) for r in step0} == {pkey(r) for r in profile},
      f"画像md5={md5_of(PROFILE)[:8]} step0行={len(step0)}")

# ---------- 范围口径（对 MUL-57 交付登记值逐项对账） ----------
biz = [r for r in profile if r["是否非业务表"] != "是"]
tech = [r for r in profile if r["是否非业务表"] == "是"]
biz_strs = {r["所属BI业务项"] for r in biz}
biz_roots = {root_of(r["所属BI业务项"]) for r in biz}
grade_all = collections.Counter(r["依据分级"] for r in profile)
grade_biz = collections.Counter(r["依据分级"] for r in biz)
grade_tech = collections.Counter(r["依据分级"] for r in tech)
check("A1 范围对账：画像731=业务427+非业务304；BI字符串392/括注归并根221；依据分级 A10/B323/C398 闭合"
      "（业务 A1/B232/C194；非业务 A9/B91/C204）＝MUL-57 交付登记值（731×12）",
      len(profile) == 731 and len(biz) == 427 and len(tech) == 304
      and len(biz_strs) == 392 and len(biz_roots) == 221
      and grade_all == {"A": 10, "B": 323, "C": 398}
      and grade_biz == {"A": 1, "B": 232, "C": 194}
      and grade_tech == {"A": 9, "B": 91, "C": 204},
      f"业务={len(biz)} 非业务={len(tech)} 串={len(biz_strs)} 根={len(biz_roots)} 分级={dict(grade_all)}")

pk_biz = {pkey(r): r for r in biz}
pk_all = {pkey(r): r for r in profile}
a_biz_keys = sorted(k[0] + "@" + k[1] for k, r in pk_biz.items() if r["依据分级"] == "A")
a_tech_keys = sorted(k[0] + "@" + k[1] for k in pk_all if k not in pk_biz and pk_all[k]["依据分级"] == "A")
check("A14 依据分级锚点：业务桶 A 级恰 1 键=tbl_wms_logisticslocale@finance_db（MUL-52 表类型证据裁决同款在册）；"
      "非业务桶 A 级 9 键（coding_rule/sys_standard/lookup/lookup_entry×2库+bc_stop_capture，字典/配置形态判非业务，承 898 QC PASS 终态）",
      a_biz_keys == ["tbl_wms_logisticslocale@finance_db"] and len(a_tech_keys) == 9,
      f"业务A={a_biz_keys} 非业务A={a_tech_keys}")

# ---------- 字段级证据（环节2 产物在库口径——本轮对主链裸输入件回退口径的升级） ----------
e2 = load_csv(E2)
bucket = collections.Counter()
for r in e2:
    k = (r["表名"].strip(), r["数据库名"].strip().lower())
    if k in pk_biz:
        bucket["biz"] += 1
    elif k in pk_all:
        bucket["tech"] += 1
    else:
        bucket["out"] += 1
biz_keys_in_e2 = {(r["表名"].strip(), r["数据库名"].strip().lower()) for r in e2} & set(pk_biz)
check("A1b 字段证据就位（环节2在库口径）：环节2 56,653 行全量三桶对账＝业务画像表 33,445 行"
      "（427 键全覆盖）＋画像内技术表 5,398 行（不参与建模，N5）＋非C档重跑范围 17,810 行"
      "（760 键，主链终态在册，N4 不参与）",
      len(e2) == 56653 and bucket["biz"] == 33445 and bucket["tech"] == 5398 and bucket["out"] == 17810
      and bucket["biz"] + bucket["tech"] + bucket["out"] == len(e2)
      and len(biz_keys_in_e2) == 427,
      f"三桶={dict(bucket)} 覆盖业务键={len(biz_keys_in_e2)}")

# ---------- BI 簇（参与对象，判据A/对象的口径代理；携带依据分级构成） ----------
clusters = collections.OrderedDict()
for r in biz:
    rt = root_of(r["所属BI业务项"])
    c = clusters.setdefault(rt, dict(keys=set(), strings=set(), dbs=set(),
                                     systems=set(), srcs=set(), gr=collections.Counter()))
    c["keys"].add(pkey(r))
    c["strings"].add(r["所属BI业务项"])
    c["dbs"].add(r["数据库名"].strip().lower())
    c["systems"].add(r["所属系统"])
    c["srcs"].add(r["数据源名称"])
    c["gr"][r["依据分级"]] += 1
CLUSTERS = sorted(clusters)
cid = {rt: f"C{i:03d}" for i, rt in enumerate(CLUSTERS, 1)}
covered = [k for c in clusters.values() for k in c["keys"]]
check("A2 簇结构：221 根簇构成 427 业务表的全划分（每表恰属一簇，无孤儿/重复）；簇依据分级构成合计=业务桶分级",
      len(CLUSTERS) == 221 and len(covered) == 427 and len(set(covered)) == 427
      and sum(sum(c["gr"].values()) for c in clusters.values()) == 427
      and sum(c["gr"]["A"] for c in clusters.values()) == 1
      and sum(c["gr"]["B"] for c in clusters.values()) == 232
      and sum(c["gr"]["C"] for c in clusters.values()) == 194,
      f"簇={len(CLUSTERS)} 覆盖键={len(set(covered))} 单表簇={sum(1 for c in clusters.values() if len(c['keys']) == 1)}")

# ---------- 引用键登记（FK 源=字段实测，环节2 产物回源） ----------
# 白名单=主链 28 键（先例封闭清单）∪ 本域实测身份/维度键（规则：词段后缀 _NO/_CODE/_ID 且≥15 表，
# 排除技术/审计字段：恰 ID/STATUS/REMARK 及 CREATE_/UPDATE_ 前缀与 _TIME/_USER 后缀）
KEY_WHITELIST_BASE = ["PRODUCT_NO", "PRODUCT_CODE", "BRAND_NO", "BRAND_DETAIL_NO", "REGION_NO",
                      "OPT_UNIT_NO", "OPT_REGION_NO", "ORDER_UNIT_NO", "MANAGING_CITY_NO",
                      "OPT_MGMT_CITY_NO", "STORE_NEW_NO", "TENANT_ID", "ORDER_ID", "ORDER_NO",
                      "USER_ID", "MEMBER_ID", "SKU", "SKU_NO", "SUPPLIER_NO", "CATEGORY_NO",
                      "PRODUCT_SEASON_NO", "PRODUCT_YEAR_NO", "SIZE_TYPE_CODE", "GENDER_NO",
                      "LINING_NO", "ORDER_STYLE_NO", "BILL_NO", "BILL_TYPE"]
TECH_EXACT = {"ID", "STATUS", "REMARK", "OTHER", "PID", "PARENT_ID"}
f_tables = collections.defaultdict(set)
f_cn = collections.defaultdict(collections.Counter)
f_clust = collections.defaultdict(set)
for r in e2:
    k = (r["表名"].strip(), r["数据库名"].strip().lower())
    if k not in pk_biz:
        continue
    fu = r["字段英文名"].strip().upper()
    if not fu:
        continue
    f_tables[fu].add(k)
    if r["字段中名"].strip():
        f_cn[fu][r["字段中名"].strip()] += 1
    f_clust[fu].add(root_of(pk_biz[k]["所属BI业务项"]))


def is_domain_key(fu):
    if fu in TECH_EXACT or fu.startswith(("CREATE_", "UPDATE_", "DEL")) or fu.endswith(("_TIME", "_USER")):
        return False
    return bool(re.search(r"(_NO|_CODE|_ID)$", fu))


domain_ext = sorted(f for f in f_tables if f not in KEY_WHITELIST_BASE
                    and len(f_tables[f]) >= 15 and is_domain_key(f))
KEY_WHITELIST = KEY_WHITELIST_BASE + domain_ext
base_hits = [kw for kw in KEY_WHITELIST_BASE if len(f_tables.get(kw, ())) >= 15]
refkeys = []
for kw in KEY_WHITELIST:
    if len(f_tables.get(kw, ())) >= 15:
        cn_mode = f_cn[kw].most_common(1)[0][0] if f_cn[kw] else ""
        refkeys.append(dict(name=kw, n_tab=len(f_tables[kw]), n_clust=len(f_clust[kw]),
                            cn=cn_mode, tables=f_tables[kw], clusts=f_clust[kw]))
refkeys.sort(key=lambda r: (-r["n_tab"], r["name"]))
STRONG_CAP = 12
# 白名单外高频时间/类型维度词：≥15 表但无身份/维度键词段后缀（_NO/_CODE/_ID），按规则不入登记
OUT_EX = ["YEARS", "MONTHS", "YEAR_MONTH", "REPORT_TYPE"]
check("A3 引用键登记（FK源）：主链先例白名单 28 键在本域≥15表命中=%d 键（域差异留痕——本域为财务共享/核算域，"
      "主链零售/补货域键位不适用）；本域实测身份/维度键按规则扩展 %d 键；合计登记 %d 键全部≥15表且回源计数；"
      "白名单外高频时间/类型维度词（%s，均≥100表）按词段规则不入登记——规则边界留痕"
      % (len(base_hits), len(domain_ext), len(refkeys), "/".join(OUT_EX)),
      len(refkeys) >= 10 and all(r["n_tab"] >= 15 for r in refkeys)
      and all(r["n_tab"] == len(f_tables[r["name"]]) for r in refkeys)
      and all(len(f_tables.get(k, ())) >= 100 and k not in {r["name"] for r in refkeys} for k in OUT_EX)
      and set(domain_ext) <= set(f_tables) and len(KEY_WHITELIST) == 28 + len(domain_ext),
      f"登记={len(refkeys)}：{[(r['name'], r['n_tab'], r['n_clust']) for r in refkeys[:8]]} "
      f"白名单外时间/类型维度词例={[(k, len(f_tables.get(k, ()))) for k in OUT_EX]}")

# ---------- 同库共置（DB 源=画像分库，归一口径——QC 观察项1 消费） ----------
db_clust = collections.defaultdict(set)
db_tabs = collections.defaultdict(set)
db_raw = collections.defaultdict(collections.Counter)
for r in biz:
    d = r["数据库名"].strip().lower()
    db_clust[d].add(root_of(r["所属BI业务项"]))
    db_tabs[d].add(pkey(r))
    db_raw[d][r["数据库名"].strip()] += 1
co_pairs = sum(len(c) * (len(c) - 1) // 2 for c in db_clust.values())
nc_case_raw_all = collections.Counter(r["数据库名"].strip() for r in profile if r["数据库名"].strip().lower() == "retail_nc")
nc_biz = len(db_tabs["retail_nc"])
nc_all = sum(nc_case_raw_all.values())
check("A4 同库共置（DB源，库归一口径）：业务427表分置24库（归一小写；retail_nc 原样并写 retail_nc(%d键)+RETAIL_NC(%d键) "
      "按主链口径归一聚合共 %d 键（业务 %d）——QC 观察项1 消费：画像身份列承 Step0 正本原样，聚合按归一执行）"
      % (nc_case_raw_all.get("retail_nc", 0), nc_case_raw_all.get("RETAIL_NC", 0), nc_all, nc_biz),
      len(db_clust) == 24 and nc_all == 216 and nc_case_raw_all.get("retail_nc", 0) == 211 \
      and nc_case_raw_all.get("RETAIL_NC", 0) == 5 and nc_biz == 150
      and co_pairs == sum(len(v) * (len(v) - 1) // 2 for v in db_clust.values()),
      f"库={len(db_clust)} 共置簇对={co_pairs} retail_nc原样={dict(nc_case_raw_all)}(业务{nc_biz}) 最大库="
      f"{max(db_clust, key=lambda d: len(db_tabs[d]))}({len(db_tabs[max(db_clust, key=lambda d: len(db_tabs[d]))])}表)")

# ---------- 血缘关键词族（LIN 源=画像场景+BI根，本域业务链路） ----------
FAMILIES = {
    "凭证核算链": "凭证|核算|科目|记账|账簿",
    "结算对账链": "结算|对账|清算|核销|往来",
    "费用分摊链": "费用|分摊|报销|摊销|付款",
    "税务申报链": "税|发票|申报|关税",
    "报表统计链": "报表|统计|汇总|快报|精报|指标",
    "订单结算链": "订单|交易|支付|退款|运费|服务费",
    "库存仓储链": "入库|出库|调拨|盘点|仓储|物流",
    "组织机构链": "组织|机构|部门|公司|岗位|员工",
    "主数据与字典链": "档案|主数据|字典|映射|配置|规则",
}
fam_clusters = {}
for fam, pat in FAMILIES.items():
    hit = set()
    for r in biz:
        text = f"{root_of(r['所属BI业务项'])}|{r['所属BI业务项']}|{r['一句话业务场景']}"
        if re.search(pat, text):
            hit.add(root_of(r["所属BI业务项"]))
    fam_clusters[fam] = hit
check("A5 血缘关键词族（LIN源）：9 个本域业务链路关键词族全部≥2 簇命中（场景+BI根回源），按族登记",
      len(fam_clusters) == 9 and all(len(v) >= 2 for v in fam_clusters.values()),
      f"{ {k: len(v) for k, v in fam_clusters.items()} }")

# ---------- 业务规则先例（BR 源=主链环节6/7 QC PASS 方法论 + 混合目录存量 + 交叠实测） ----------
mprof = load_csv(f"{ROOT}/20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv")
mpk = {(r["表英文名称"].strip(), r["数据库名"].strip().lower()) for r in mprof}
main6 = open(MAIN6, encoding="utf-8").read()
wb7 = openpyxl.load_workbook(MAIN7, read_only=True)
ws7 = wb7["01_三选一决策总表"]
main_cands = []
for row in ws7.iter_rows(min_row=3, values_only=True):
    if row[0]:
        main_cands.append((str(row[0]), str(row[1]).split("、"), str(row[7])))
wb7.close()
main_roots = {rt for _, rts, _ in main_cands for rt in rts}
ov_roots = sorted(biz_roots & main_roots)
oprofile = load_csv(OPROFILE)
opk = {(r["表英文名称"].strip(), r["数据库名"].strip().lower()) for r in oprofile}
myk = set(pk_all)
# 跨库同名表（本域同族镜像形态，MUL-30 A12 同款口径在本域重算）
name_dbs = collections.defaultdict(set)
for r in profile:
    name_dbs[r["表英文名称"].strip()].add(r["数据库名"].strip().lower())
crossname = {t: ds for t, ds in name_dbs.items() if len(ds) > 1}
n_cross_pairs = sum(len(ds) * (len(ds) - 1) // 2 for ds in crossname.values())
n_cross_pairs_biz = 0
n_cross_pairs_biz_root_same = 0
cross_root_diff = []
for t, ds in crossname.items():
    ds = sorted(ds)
    for i in range(len(ds)):
        for j in range(i + 1, len(ds)):
            ka, kb = (t, ds[i]), (t, ds[j])
            if ka in pk_biz and kb in pk_biz:
                n_cross_pairs_biz += 1
                ra, rb = root_of(pk_biz[ka]["所属BI业务项"]), root_of(pk_biz[kb]["所属BI业务项"])
                if ra == rb:
                    n_cross_pairs_biz_root_same += 1
                else:
                    cross_root_diff.append((t, ds[i], ra, ds[j], rb))
check("A6 先例映射（BR源）：oracle 118 键∩本域 731 键=0（零表交叠，E1-E8 边实例不继承）；"
      "主链 593 画像键∩本域 731 键=0（本域=主链范围外 898 键的 C 档主体）；主链环节6/7 方法论先例在册"
      "（环节6 E1-E8/四源框架、环节7 214 候选）；主链候选根词面重叠 %d 根（表集零交叠=同名异域形态，H2）"
      % len(ov_roots),
      len(opk & myk) == 0 and len(mpk) == 593 and len(mpk & myk) == 0
      and "#### E1" in main6 and "#### E8" in main6 and len(main_cands) == 214
      and len(ov_roots) == 3 and ov_roots == sorted(["商品属性定义", "品牌档案", "品牌信息"]),
      f"oracle交叠={len(opk & myk)} 主链画像键交叠={len(mpk & myk)} 主链根重叠={ov_roots}")

# 混合目录回源（存量 L3/L4 先例）
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["业务数据目录"]
_hdr = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
_cix = {str(h).strip(): i for i, h in enumerate(_hdr)}
hier, l4_of, l5_cn_of = {}, collections.defaultdict(set), collections.defaultdict(set)
for r in ws.iter_rows(min_row=2, values_only=True):
    l3v = r[_cix["L3：业务对象"]]
    l4v = r[_cix["*L4：逻辑实体名称"]]
    l5cn = r[_cix["数据属性中文名称"]] if _cix["数据属性中文名称"] < len(r) else None
    if l3v and l3v not in hier:
        hier[l3v] = (r[_cix["L1:数据域"]], r[_cix["L2：主题域"]], r[_cix["L2-1"]])
    if l3v and l4v:
        l4_of[l3v].add(str(l4v))
        if l5cn:
            l5_cn_of[str(l4v)].add(str(l5cn))
wb.close()
l4_all = sorted(set(l5_cn_of) | {x for s in l4_of.values() for x in s})
check("A6b 存量本体在册：混合目录 存量 L3×%d / L4×%d（表头名取列守卫，数据属性中文名称列位=%d）"
      % (len(hier), len(l4_all), _cix["数据属性中文名称"]),
      len(hier) > 400 and len(l4_all) > 2900 and _cix["数据属性中文名称"] == 11,
      f"L3={len(hier)} L4={len(l4_all)}")

# ---------- 新识别焦点边：跨簇强共键对（≥2 登记键交叠，按簇登记） ----------
key_clust = {r["name"]: r["clusts"] for r in refkeys}
pair_keys = collections.Counter()
for kn, cs in key_clust.items():
    cs = sorted(cs)
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            pair_keys[(cs[i], cs[j])] += 1
strong_pairs = [(p, n) for p, n in pair_keys.items() if n >= 2]
strong_pairs.sort(key=lambda x: (-x[1], x[0]))
strong_pairs = strong_pairs[:STRONG_CAP]
check("A6d 跨簇强共键对：共享≥2登记引用键的簇对按簇登记（防爆炸封顶12对详述，其余入N2分解）",
      len(strong_pairs) >= 3 and all(n >= 2 for _, n in strong_pairs),
      f"强对全集={sum(1 for n in pair_keys.values() if n >= 2)} 详述={len(strong_pairs)}"
      f" top3={[(p[0][:10], p[1][:10], n) for p, n in strong_pairs[:3]]}")

# ---------- 未建边防御（按类登记） ----------
cokey_in_db = sum(1 for (a, b) in pair_keys if any(a in cs and b in cs for cs in db_clust.values()))
same_db_no_key = co_pairs - cokey_in_db
out_keys = 1491 - 731
NOT_BUILT = [
    ("N1", "仅同库共置、无共享引用键的簇对（%d 对）不自动建边" % same_db_no_key,
     "同库=物理共置证据（B−级），无字段交叠时语义不可证；按库登记于 §2.4，方向/基数无据不提"),
    ("N2", "键交叠簇对不逐对展开建边（除 §2.2 详述 top%d 强对外）" % len(strong_pairs),
     "共键簇对合计 %d 对＝单键对 %d＋强对(≥2键) %d（详述 %d，其余 %d）；全部由 §2.3 星型登记按键覆盖，"
     "逐对展开语义与星型重复"
     % (len(pair_keys), sum(1 for n in pair_keys.values() if n == 1),
        sum(1 for n in pair_keys.values() if n >= 2), len(strong_pairs),
        sum(1 for n in pair_keys.values() if n >= 2) - len(strong_pairs))),
    ("N3", "跨库同名表不建对象与边（%d 表 %d 对；业务键对 %d 中 BI 根一致 %d、不一致 %d 对登记 H3）"
     % (len(crossname), n_cross_pairs, n_cross_pairs_biz, n_cross_pairs_biz_root_same, len(cross_root_diff)),
     "跨库同名=载体镜像/跨系统复制形态（MUL-30 A12 同族校验在本域重算口径）；BI 根不一致对=同名异源·表级，"
     "L3 归属留环节8 终锚定裁决（H3），本环节不裁决"),
    ("N4", "非C档重跑范围 %d 键（17,810 字段行）不参与本环节对象与边" % out_keys,
     "非 C 档主体（主链环节8 终态 A/B 档在册）；重跑范围由 MUL-55 委托圈定（C 档全部物理键），"
     "主链终态不受本重跑影响"),
    ("N5", "非业务表 304 张（技术实现表）不产生对象或边（含 A 级证据 9 键）",
     "画像判定 是（技术实现表）；A 级 9 键为字典/配置形态（coding_rule/lookup 系），判非业务承 898 QC PASS 终态；"
     "承载关系留物理模型（BI=无）"),
    ("N6", "簇内不建自环边",
     "同一 BI 簇内部的头/行/变体结构是环节7 归并与拆解的输入（判据B/C），不是对象间关系"),
]
check("A10 未建边防御：6 类防御全部按类登记且计数回源（N1 对数=共置对−共键对；N3 跨库同名对/BI根一致对；"
      "N4=760键/17,810行；N5=304表）",
      same_db_no_key == co_pairs - cokey_in_db
      and n_cross_pairs == sum(len(ds) * (len(ds) - 1) // 2 for ds in crossname.values())
      and n_cross_pairs_biz == n_cross_pairs_biz_root_same + len(cross_root_diff)
      and len(tech) == 304 and out_keys == 760,
      f"N1对数={same_db_no_key} 跨库同名={len(crossname)}表/{n_cross_pairs}对 "
      f"业务对={n_cross_pairs_biz}(根一致{n_cross_pairs_biz_root_same}/不一致{len(cross_root_diff)})")

# ---------- 人工裁决清单（按类/按簇登记） ----------
HANDOFF = [
    ("H1", "强共键簇对的语义定性（方向/基数）", "关系语义裁决",
     "§2.2 详述的 %d 对强共键簇（≥2 引用键；强对全集 %d 对见 N2 分解）中共维关系是观测口径共用还是业务关联，"
     "方向/基数逐对人工定性；oracle E1-E8 先例边端点表与本域零交叠（测得 0），无先例方向/基数可沿用——"
     "本环节仅登记证据不裁决" % (len(strong_pairs), sum(1 for n in pair_keys.values() if n >= 2))),
    ("H2", "主链候选根词面重叠 %d 根（%s）的跨链一致性" % (len(ov_roots), "、".join(ov_roots)), "跨链同名裁决",
     "主链环节7 同名候选（品牌信息/品牌档案/商品属性定义信息）与本域同名根表集零交叠（同名异域形态）；"
     "环节7 按本域证据独立重裁并注记主链先例，L3 终锚定（环节8 重跑）后跨链对齐"),
    ("H3", "跨库同名表 BI 根不一致 %d 对（同名异源·表级）" % len(cross_root_diff), "L3 归属裁决",
     "同名表跨库复制（如 ding_user_info 三库、coding_rule 两库）BI 根不一致——表级同名异源先辨义；"
     "L3 归属与镜像归并留环节8 终锚定裁决，本环节登记不裁决"),
    ("H4", "边界判定项复核（catalog-lead 放行移交 QC 观察项2）", "边界复核",
     "STA_CUSTOM_TABLE_ENTRY_SPECIAL@retail_nc 判业务（B 级）／time_dim@ccp_channel 判非业务（C 级）承 898 QC PASS "
     "终态维持，环节7 L4 裁量时逐项复核留痕（环节7 07 表复核记录）"),
    ("H5", "跨簇同特征疑似（环节7 B 判据存疑项）", "L3 疑似缺口",
     "BI 簇口径下不同簇可能承载同一业务特征（如 B类管理费用×B类管理费用核对）；归并裁决在环节7 登记，"
     "L3 疑似缺口退回环节8 终锚定时处置"),
    ("H6", "retail_nc 大小写并写口径（QC 观察项1）", "口径留痕",
     "画像身份列承 Step0 正本原样（retail_nc %d 键＋RETAIL_NC %d 键，合计 %d）；本环节库聚合/共置/部门统计一律按归一"
     "小写执行（与主链口径一致），产物正文库名用归一形式"
     % (nc_case_raw_all.get("retail_nc", 0), nc_case_raw_all.get("RETAIL_NC", 0), nc_all)),
]
check("A11 人工裁决登记：6 类裁决项按类登记（强共键定性/跨链同名/表级同名异源/边界复核/L3缺口/口径留痕）；"
      "不裁决只登记；QC 观察项移交项全部落位（H4/H6 标题在位）",
      len(HANDOFF) == 6 and "零交叠" in HANDOFF[0][3] and "观察项2" in HANDOFF[3][1]
      and "观察项1" in HANDOFF[5][1])

# ---------- 部门/系统回源 ----------
DEPT_KNOWN = ("零售系统部", "商品系统部", "财务系统部", "电商系统部", "供应链系统部",
              "办公系统部", "技术中台部", "创新规划部")


def dept_of(src):
    s = src.strip()
    for d in DEPT_KNOWN:
        if d in s:
            return d
    if not s:
        return "（空源）"
    return s.split("_")[0]


dept_tabs = collections.Counter()
for r in biz:
    dept_tabs[dept_of(r["数据源名称"])] += 1
DEPTS = sorted(dept_tabs, key=lambda d: (-dept_tabs[d], d))
sys_tabs = collections.Counter()
sys_clust = collections.defaultdict(set)
for r in biz:
    sys_tabs[r["所属系统"]] += 1
    sys_clust[r["所属系统"]].add(root_of(r["所属BI业务项"]))
SYSTEMS = sorted(sys_tabs, key=lambda s: (-sys_tabs[s], s))
check("A12 部门/系统回源：427 业务表按数据源名称主源口径归部门（实测 %d 部门，财务系统部主导——"
      "本域=财务共享/核算/税务域为主）；按画像所属系统归 %d 系统（业务表口径，mermaid 域块，计数对账）"
      % (len(DEPTS), len(SYSTEMS)),
      sum(dept_tabs.values()) == 427 and len(DEPTS) == 5 and sum(sys_tabs.values()) == 427
      and len(SYSTEMS) == 26 and all(sys_tabs[s] == sum(1 for r in biz if r["所属系统"] == s) for s in SYSTEMS),
      f"部门={ {d: dept_tabs[d] for d in DEPTS} }；系统top5={SYSTEMS[:5]}")

# ---------- 生成 md ----------
m = []
m.append("# 环节6 概念模型（C档表全流程重跑）\n")
m.append("- 任务：MUL-59 环节6（MUL-55 C档 731 键重跑）——基于 MUL-57 表画像重跑产物产出对象间关系候选清单"
         "（外键/同库/血缘/业务规则四源证据＋方向基数建议），对象间=关联非归属；循环/跨域关系标人工裁决")
m.append("- 执行日：2026-11-06（脚本再生＋断言全绿自检，环节QC在 qc-auditor）")
m.append("- 输入：`产物/环节3-4_表画像_C档重跑.csv`（MUL-57 交付，**输入基线=commit `6bf9647`**，"
         "md5 `" + PROFILE_MD5 + "`，catalog-lead 放行评论钉定 blob 口径）＋"
         "`20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv`（环节2 承接现行终态 `e707b42`，"
         "本轮字段级证据源——对主链裸输入件回退口径的升级，环节2 产物已入库且中名补全）")
m.append("- 先例：主链 MUL-32 环节6/7（QC PASS 方法论先例——四源框架/判据A口径代理/N1-N6 防御/H 移交结构）；"
         "oracle 链 E1-E8 边实例**零表交叠不继承**（118 键∩本域 731 键=0，A6 实测）")
m.append("- 本体：`04_知识/业务数据目录_混合20261103.xlsx`（存量 L1-L5 层级与挂载，L3×%d / L4×%d）" % (len(hier), len(l4_all)))
m.append("- 执行脚本：`审计/环节6_概念模型_C档重跑_执行脚本.py`（本文件由脚本再生；证据存在性+铁律自检，断言失败即中止）\n")
m.append("## 0. 建模铁律与口径差异（本环节红线）\n")
m.append("1. **对象间=关联关系，非归属关系**：对象（BI 簇）之间只产关联边（含方向/基数建议），任何归属语义禁止出现在对象之间。")
m.append("2. **归属关系只存在于 L4↔L3**，且对象:实体=1:1 或 1:N（禁 N:1）。L4 归属是环节7 工序，本环节只登记不展开。")
m.append("3. **方向与基数终审交人工**：本清单全部为建议值；本域无 oracle 先例边可沿用（A6 实测零交叠），"
         "方向/基数仅按语义给出或标待定性。")
m.append("4. **循环/跨域关系标人工裁决**（§4）。")
m.append("5. **DAG 口径差异（必读）**：本链环节5（MUL-58 L3匹配重跑）与环节6/7 并行、非上游——参与对象不取环节5 L3 宿主，"
         "**按表画像 BI 簇（所属BI业务项括注归并根）界定**，L3 终锚定在环节8 重跑完成；本环节参与对象均为 BI 簇代理，"
         "非存量 L3 实名（主链的「同一 L3 宿主」判据在本链按「同一 BI 簇」代理执行，差异随环节7 归并报告同步登记）。")
m.append("6. **范围口径**：范围内=画像 731 物理键（业务 427＋非业务 304，=MUL-56 Step0 正本，A0 双向闭合）；"
         "非C档重跑范围 760 键（17,810 字段行，主链终态在册）与非业务 304 表不参与对象与边（N4/N5）。"
         "**依据分级随画像携带（A10/B323/C398），簇表逐簇登记构成；C 档键永不直入④（南山终裁，出口在环节8）**。\n")
m.append(f"## 1. 参与对象清单（{len(CLUSTERS)} 个 BI 簇＝427 业务表全划分）\n")
m.append("> BI 簇=所属BI业务项去尾括注归并根；%d 个 BI 字符串归并为 %d 簇（括注=范围/时间/载体变体，"
         "Step0 正本/环节8 终态承袭口径）。单表簇 %d 个（长尾正常，环节7 逐簇归并不因单表而弃管）。"
         "依据分级构成列＝簇内业务表在 MUL-57 重跑画像的依据分级计数（A=同名先例承袭/B=同库基线/C=维持）。\n"
         % (392, 221, sum(1 for c in clusters.values() if len(c["keys"]) == 1)))
m.append("| 簇ID | BI 簇（根） | 表数 | BI串数 | 库数 | 依据分级A/B/C | 主要系统 | 部门 |")
m.append("|---|---|---|---|---|---|---|---|")
n_sec1_rows = 0
sec1_tabs_sum = 0
for rt in CLUSTERS:
    n_sec1_rows += 1
    c = clusters[rt]
    sec1_tabs_sum += len(c["keys"])
    main_sys = "、".join(sorted(c["systems"])[:2]) + ("…" if len(c["systems"]) > 2 else "")
    dd = collections.Counter(dept_of(s) for s in c["srcs"]).most_common(1)[0][0]
    gr = f"{c['gr'].get('A', 0)}/{c['gr'].get('B', 0)}/{c['gr'].get('C', 0)}"
    m.append(f"| {cid[rt]} | {rt} | {len(c['keys'])} | {len(c['strings'])} | {len(c['dbs'])} | {gr} | {main_sys} | {dd} |")
m.append("\n> 业务桶 A 级恰 1 键：`tbl_wms_logisticslocale@finance_db`（MUL-52 表类型证据裁决同款在册）；"
         "非业务桶 A 级 9 键（字典/配置形态判非业务，承 898 QC PASS 终态，N5）。\n")
m.append("## 2. 关系候选清单（四源证据）\n")
m.append("> 证据源四类：**FK**=引用键字段实测（环节2 产物回源，≥15 表入星型登记），**DB**=同库共置（画像分库，归一口径），"
         "**LIN**=血缘关键词族（画像场景+BI 根），**BR**=业务规则先例（主链 MUL-32 环节6/7 QC PASS 方法论＋混合目录存量"
         "＋跨库同名校验）。置信级：A=三源以上含物理证据；B=物理单源或双源；B−=弱双源。"
         "全部方向/基数为**建议值，终审交人工**（本域无 oracle 先例边可沿用，A6）。\n")
m.append("### 2.1 先例焦点边继承（oracle E1-E8 零表交叠，不继承边实例）\n")
m.append("> oracle 链 118 画像键 ∩ 本域 731 键 = **0**（实测，A6）——E1-E8 边端点表全部不在本域，无先例方向/基数可沿用；"
         "主链 593 画像键 ∩ 本域 731 键 = **0**（本域=主链范围外 898 键的 C 档主体）。继承的是**方法论**：四源证据框架、"
         "判据A口径代理（BI 簇）、N/H 登记结构（MUL-32 环节6 QC PASS）；主链候选根词面重叠 %d 根"
         "（%s，表集零交叠=同名异域）登记 H2 跨链裁决。\n" % (len(ov_roots), "、".join(ov_roots)))
m.append("### 2.2 新识别焦点边（跨簇强共键对，≥2 引用键，详述前 %d 对）\n" % len(strong_pairs))
m.append("> 共键=两端簇的来源表共享 §2.3 登记引用键（FK 源物理证据）；共维是观测口径共用还是业务关联，逐对人工定性（H1）；"
         "方向/基数无先例可循，全部标待定性。\n")
m.append("| # | 簇A | 簇B | 共享引用键数 | 方向建议 | 基数建议 | 置信 |")
m.append("|---|---|---|---|---|---|---|")
for i, ((a, b), n) in enumerate(strong_pairs, 1):
    m.append(f"| S{i} | {cid[a]} {a} | {cid[b]} {b} | {n} | 待定性（H1） | 待定性 | B（FK 实测） |")
m.append(f"\n### 2.3 引用键星型登记（FK 源：主链白名单 28 键 ∩ 实测≥15 表＝{len(base_hits)} 键（域差异留痕）"
         f"＋本域实测身份/维度键 {len(domain_ext)} 键＝{len(refkeys)} 键全量登记，防爆炸按键登记）\n")
m.append("| 引用键 | 字段中名（众数） | 表数 | 覆盖簇数 | 处置 |")
m.append("|---|---|---|---|---|")
for r in refkeys:
    m.append(f"| {r['name']} | {r['cn']} | {r['n_tab']} | {r['n_clust']} | "
             f"星型引用登记（五规则5；{'高焦点' if r['n_tab'] >= 100 else '一般'}） |")
_ex_txt = "/".join(f"{k}({len(f_tables.get(k, ()))}表)" for k in OUT_EX)
m.append(f"\n> 合计 {len(refkeys)} 键（主链先例白名单命中 {len(base_hits)} 键：{('、'.join(base_hits) if base_hits else '无——本域为财务共享/核算域，零售/补货域先例键位不适用')}；"
         f"本域扩展键 {len(domain_ext)} 个由规则实测产生：词段后缀 _NO/_CODE/_ID 且≥15 表，排除技术/审计字段——规则源码在册）。"
         f"白名单外时间/类型维度词例（{_ex_txt}）不入登记；逐对展开将产生 {len(pair_keys)} 个簇对（N2 防御），故按键登记；"
         f"**H1 人工定性时以 {len(refkeys)} 登记键边界为准**（ID/SORT_NO 等技术主键亦不入登记）。\n")
m.append(f"### 2.4 同库共置登记（DB 源：业务表分置 {len(db_clust)} 库全量，归一口径）\n")
m.append("| 库 | 业务表数 | 簇数 | 共置簇对 | 处置 |")
m.append("|---|---|---|---|---|")
for d in sorted(db_clust, key=lambda d: (-len(db_tabs[d]), d)):
    n = len(db_clust[d])
    m.append(f"| {d} | {len(db_tabs[d])} | {n} | {n * (n - 1) // 2} | 共置证据（B−，与 FK/LIN 并用） |")
m.append(f"\n> 合计 {len(db_clust)} 库 / 共置簇对 {co_pairs}（N1：其中 {same_db_no_key} 对无共享引用键，不自动建边）。"
         f"库聚合按归一小写执行（QC 观察项1 消费）：retail_nc 原样并写 retail_nc({nc_case_raw_all.get('retail_nc', 0)}键)"
         f"＋RETAIL_NC({nc_case_raw_all.get('RETAIL_NC', 0)}键) 归一为 {nc_biz} 业务表（H6 留痕）。\n")
m.append("### 2.5 血缘关键词族登记（LIN 源，本域业务链路）\n")
m.append("| 链路族 | 关键词 | 命中簇数 | 处置 |")
m.append("|---|---|---|---|")
for fam, pat in FAMILIES.items():
    m.append(f"| {fam} | {pat.replace('|', '、')} | {len(fam_clusters[fam])} | 链路证据（与 FK/DB 并用；逐簇见 §1 表） |")
m.append("\n## 3. 评估未建边清单（防御记录，按类登记防爆炸）\n")
m.append("| # | 类别 | 不建理由（证据） |")
m.append("|---|---|---|")
for i, a, r_ in NOT_BUILT:
    m.append(f"| {i} | {a} | {r_} |")
m.append("\n## 4. 循环/跨域人工裁决清单（不裁决，只登记）\n")
m.append("| # | 事项 | 类型 | 说明 |")
m.append("|---|---|---|---|")
for i, t, ty, s in HANDOFF:
    m.append(f"| {i} | {t} | {ty} | {s} |")
m.append("\n## 5. 概念模型图（系统域块级 top10＋其他；全量 %d 簇见 §1，逐对边见 §2）\n" % len(CLUSTERS))
m.append("```mermaid")
m.append("graph LR")
top_by_sys = collections.defaultdict(list)
for rt in CLUSTERS:
    ss = collections.Counter()
    for k in clusters[rt]["keys"]:
        ss[pk_biz[k]["所属系统"]] += 1
    s0 = sorted(ss.items(), key=lambda x: (-x[1], x[0]))[0][0]
    top_by_sys[s0].append((-len(clusters[rt]["keys"]), rt))
NODE_IDS = {}
SYS_TOP = SYSTEMS[:10]
SYS_OTHER = SYSTEMS[10:]
for s in SYS_TOP + [None]:
    for _, rt in sorted(top_by_sys.get(s, []))[:3]:
        NODE_IDS[rt] = "n" + cid[rt]
SYS_OTHER_TOP3 = sorted(SYS_OTHER, key=lambda s: (-sys_tabs[s], s))[:3]
m.append('  subgraph SYSOTHER["其他 %d 系统 · %d表（示意前3系统各1簇）"]'
         % (len(SYS_OTHER), sum(sys_tabs[s] for s in SYS_OTHER)))
for s in SYS_OTHER_TOP3:
    rt = sorted(top_by_sys.get(s, []))[0][1]
    NODE_IDS[rt] = "n" + cid[rt]
    m.append(f'    {NODE_IDS[rt]}["{rt[:12]}·{s[:6]}（{len(clusters[rt]["keys"])}表）"]')
m.append("  end")
for s in SYS_TOP:
    m.append('  subgraph %s["%s · %d表/%d簇"]' % ("S" + re.sub(r"\W", "", s)[:8], s[:20], sys_tabs[s], len(sys_clust[s])))
    for _, rt in sorted(top_by_sys.get(s, []))[:3]:
        m.append(f'    {NODE_IDS[rt]}["{rt[:14]}（{len(clusters[rt]["keys"])}表）"]')
    m.append("  end")
for (a, b), n in strong_pairs[:6]:
    a_, b_ = NODE_IDS.get(a), NODE_IDS.get(b)
    if a_ and b_:
        m.append(f'  {a_} -- "S共键{n}" --> {b_}')
TOPKEY = refkeys[0]
m.append(f'  hubKEY{{"{TOPKEY["name"]} 引用星型（{TOPKEY["n_tab"]}表/{TOPKEY["n_clust"]}簇，H1锚定）"}}')
anchor = next((rt for rt in NODE_IDS if "核算" in rt or "凭证" in rt), None)
if anchor:
    m.append(f'  hubKEY -. "引用（规则5）" .-> {NODE_IDS[anchor]}')
m.append("```")
m.append("\n> 每系统块取前 3 簇示意、其余 %d 系统并入「其他」块；全量 %d 簇逐簇归属见 §1；"
         "强共键对 S1-S%d 的端点若不在示意节点内，其簇级证据已在 §2.2 落位。\n"
         % (len(SYS_OTHER), len(CLUSTERS), len(strong_pairs)))
m.append("## 6. 铁律自检（脚本断言对应）\n")
m.append("1. **关联非归属**：§2 全部边为关联/引用语义，无一条对象间归属表述——断言 A7b。")
m.append("2. **对象:实体=1:1/1:N**：本环节不新增 L4 归属；存量 L4 族规模回源登记（断言 A6b）。")
m.append("3. **关系实体**：本域多对多关系若终审实例化按规范11 拆两个一对多并补关系实体（环节7 反证）。")
m.append("4. **参与对象=BI 簇代理（DAG 口径差异）**：非存量 L3 实名，L3 终锚定环节8 重跑（断言 A9）。")
m.append("5. **水平拆分禁令**：本环节不产生按年份/地区/范围拆分的对象或边（跨库同名归并在环节7 执行）。\n")
m.append("## 7. 移交清单\n")
m.append("- **→ 环节7 L4 归并**（输入性提示，不预设结论）：")
m.append(f"  - {len(CLUSTERS)} 簇逐簇归并：主词内范围/时间/后缀变体须并回同一候选 L4（禁水平拆分，如同根不同串已并）；")
m.append("  - 粒度分体（判据C）：头/行、汇总/明细、凭证/分录等粒度差异分体（本域无尺码/品类/单品粒度词，环节7 实测登记）；")
m.append(f"  - {len(refkeys)} 个引用键按五规则5 处理（只定出处与引用规则）；")
m.append(f"  - 跨库同名表（{len(crossname)} 表 {n_cross_pairs} 对，BI 根不一致 {len(cross_root_diff)} 对）归并同族候选并注记，"
         "不一致对留环节8 L3 终锚定（H3）；")
m.append("  - 强共键簇对（§2.2）与跨簇同特征疑似（H5）在环节7 B 判据存疑登记，保守分开；")
m.append("  - 边界判定项复核（H4：STA_CUSTOM_TABLE_ENTRY_SPECIAL/time_dim）在环节7 复核记录落位。")
m.append("- **→ 环节8 重跑**：L3 终锚定后（经环节5 重跑 MUL-58），本模型参与对象由 BI 簇代理换轨为 L3 实名；"
         "强共键对方向/基数随锚定补裁（H1）；C 档键出口遵「C 永不直入④」（升级 A/B 者走④增量，仍 C 者更新暂缓清单）。")
m.append("- **→ QC 观察项移交闭环**：H4（边界复核）/H6（retail_nc 大小写口径）随环节7 报告与交付评论回执。\n")
m.append("## 8. 证据溯源附录\n")
m.append("| 证据 | 来源 |")
m.append("|---|---|")
m.append("| 731 画像行（业务427/非业务304；BI 字符串 392/根 221；依据分级 A10/B323/C398） | "
         "`产物/环节3-4_表画像_C档重跑.csv`（MUL-57，输入基线=commit 6bf9647，md5 " + PROFILE_MD5[0:8] + "…） |")
m.append(f"| 字段级证据（{len(refkeys)} 引用键×表数/簇数；画像内 38,843 行＝业务 33,445＋技术 5,398；56,653 全量三桶对账） | "
         f"`20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv`（环节2 承接现行终态 e707b42） |")
m.append("| Step0 键清单（731 归一键双向闭合） | `输入/C档键清单_20261106.csv`（MUL-56，commit 7323679） |")
m.append(f"| 方法论先例（四源框架/判据A代理/N-H 结构/214 候选） | 主链 `{MAIN6.replace(ROOT + '/', '')}`＋"
         f"`环节7_L4归并报告_数据目录挂载.xlsx`（MUL-32 QC PASS）；oracle 链 118 键零交叠实测在册（A6） |")
m.append(f"| 跨库同名 {len(crossname)} 表/{n_cross_pairs} 对（BI 根一致 {n_cross_pairs_biz_root_same}） | "
         "本域按 MUL-30 A12 同款口径自画像重算（A10 回源） |")
m.append(f"| 存量 L3×{len(hier)} / L4×{len(l4_all)} | `04_知识/业务数据目录_混合20261103.xlsx`（A6b 逐项回源） |")
md = "\n".join(m) + "\n"

# ---------- 结构/铁律断言 ----------
check("A7 结构：§0-§8+mermaid+2.1-2.5 小节+N1-N6+H1-H6 齐全",
      all(f"## {i}" in md for i in range(0, 9)) and "```mermaid" in md
      and all(f"### 2.{i}" in md for i in range(1, 6))
      and all(f"| {i} |" in md for i in ("N1", "N2", "N3", "N4", "N5", "N6"))
      and all(f"| {i} |" in md for i in ("H1", "H2", "H3", "H4", "H5", "H6")))
check("A7b 铁律：强共键表方向/基数待定性恰 %d 行；对象间归属语义禁词零出现" % len(strong_pairs),
      md.count("| 待定性（H1） |") == len(strong_pairs)
      and not re.search(r"(对象|实体|簇)(必须|应)?属于(对象|另一|另一对象)", md))
check("A8 证据计数对账：md 中引用键表数/簇数/共置对/防御计数与实测一致（插值变量复检）",
      all(f"| {r['name']} | {r['cn']} | {r['n_tab']} | {r['n_clust']} |" in md for r in refkeys)
      and f"合计 {len(db_clust)} 库 / 共置簇对 {co_pairs}" in md
      and f"其中 {same_db_no_key} 对无共享引用键" in md
      and f"{len(pair_keys)} 个簇对（N2 防御）" in md)
check("A9 口径差异在位：§0.5 DAG 口径差异声明（BI 簇代理/L3 终锚定/判据A 代理）＋依据分级携带＋C永不直入④ 写入产物正文",
      "按表画像 BI 簇" in md and "L3 终锚定" in md and "同一 BI 簇」代理" in md
      and "依据分级" in md and "永不直入④" in md)
check("A13 簇表一致性：§1 簇表恰 %d 行（生成侧计数）且表数合计=427；依据分级构成列行行闭合（A/B/C 计数与 A14/A1 同源）"
      % n_sec1_rows,
      n_sec1_rows == 221 and sec1_tabs_sum == 427
      and sum(len(c["keys"]) for c in clusters.values()) == 427
      and md.count("| C") >= 200)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(md)
os.makedirs(os.path.dirname(SELFCHK), exist_ok=True)
with open(SELFCHK, "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["断言", "结果", "明细"])
    for name, ok, detail in _results:
        w.writerow([name, "PASS" if ok else "FAIL", detail])
    w.writerow(["## 统计", "", ""])
    w.writerow(["断言数", len(_results), "全绿"])
print("WROTE", OUT)
print()
print(f"=== 环节6 概念模型核验：{len(_results)} 项断言全绿 PASS ===")
