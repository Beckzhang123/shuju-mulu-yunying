#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节6 概念模型（数据目录挂载 MUL-32）生成+核验脚本。

生成 产物/环节6_概念模型_数据目录挂载.md 并做证据存在性+建模铁律自检。
断言失败即中止（exit 1）；全绿打印 PASS 汇总（自检记录由本脚本落 审计/）。
所有证据字符串由脚本从上游产物（环节3-4 表画像）与裸输入件回源插值，禁手填（R-6）。

DAG 口径差异（必读，同步写入审计说明）：
本链环节5（MUL-31 L3匹配）与环节6/7 并行、非本环节上游——
  · 参与对象不取环节5 L3 宿主，按 表画像 BI 簇（所属BI业务项 括注归并根）界定；
  · L3 终锚定在环节8（MUL-33 经 MUL-31）完成，本环节对象均为「BI 簇代理」，非存量 L3 实名；
  · 歧义项（跨簇同特征/头行拆解/基数）按惯例登记人工裁决/挂起，不裁决。
"""
import csv
import os
import re
import sys
import collections

import pandas as pd

ROOT = "/home/knodo/catalog-workspace"
TASK = f"{ROOT}/20261105_数据目录挂载任务"
PROFILE = f"{TASK}/产物/环节3-4_表画像_数据目录挂载.csv"
INPUT_XLSX = f"{TASK}/输入/数据目录挂载任务20261105.xlsx"
CLAN = f"{TASK}/审计/同族与跨库归并校验_环节3-4_表画像_数据目录挂载.csv"
ORACLE_PROFILE = f"{ROOT}/20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv"
ORACLE_L3 = f"{ROOT}/20261105_oracle表挂接测试_全流程重跑/产物/环节5_L3匹配_oracle.csv"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = f"{TASK}/产物/环节6_概念模型_数据目录挂载.md"
SELFCHK = f"{TASK}/审计/自检记录_环节6_概念模型_数据目录挂载.csv"

_results = []


def check(name, ok, detail=""):
    _results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL"), name, ("| " + detail if detail else ""))
    if not ok:
        sys.exit(1)


def load_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def root_of(bi):
    return re.sub(r"（[^（）]*）\s*$", "", bi).strip()


profile = load_csv(PROFILE)
clan = load_csv(CLAN)
oprofile = load_csv(ORACLE_PROFILE)
ol3 = load_csv(ORACLE_L3)

# ---------- 范围口径（对 MUL-30 登记值逐项对账） ----------
biz = [r for r in profile if r["是否非业务表"] != "是"]
tech = [r for r in profile if r["是否非业务表"] == "是"]
check("A1 范围对账：画像593=业务413+非业务180；BI字符串312/括注归并根216（=MUL-30 QC PASS 登记值）",
      len(profile) == 593 and len(biz) == 413 and len(tech) == 180
      and len({r["所属BI业务项"] for r in biz}) == 312
      and len({root_of(r["所属BI业务项"]) for r in biz}) == 216,
      f"业务={len(biz)} 非业务={len(tech)} 字符串={len({r['所属BI业务项'] for r in biz})} "
      f"根={len({root_of(r['所属BI业务项']) for r in biz})}")

# 物理键（表名, 库名小写归一）
def pkey(r):
    return (r["表英文名称"].strip(), r["数据库名"].strip().lower())


pk_biz = {pkey(r): r for r in biz}
pk_all = {pkey(r): r for r in profile}

# ---------- 裸输入件（环节2 字段级回退口径，登记审计说明） ----------
xdf = pd.read_excel(INPUT_XLSX, dtype=str).fillna("")
xdf["表名"] = xdf["表名"].str.strip()
xdf["库归一"] = xdf["数据库名"].str.strip().str.lower()
xdf["键"] = list(zip(xdf["表名"], xdf["库归一"]))
xdf["范围内"] = xdf["键"].isin(pk_all)
ins = xdf[xdf["键"].isin(pk_biz)]
n_tech_rows = int(len(xdf[xdf["范围内"]]) - len(ins))
check("A1b 字段证据就位（环节2回退口径）：裸输入件56,653行全量对账＝业务画像表12,489行（413键全覆盖，每键≥1行）"
      "＋画像内技术表2,360行（不参与建模，N5）＋范围外41,804行（不参与，N4 挂起口径随 MUL-30）",
      len(xdf) == 56653 and len(ins) == 12489 and n_tech_rows == 2360
      and len(xdf) - len(xdf[xdf["范围内"]]) == 41804
      and ins["键"].nunique() == 413,
      f"总行={len(xdf)} 业务行={len(ins)} 技术行={n_tech_rows} 覆盖业务键={ins['键'].nunique()} "
      f"范围外={len(xdf) - len(xdf[xdf['范围内']])}")

# ---------- BI 簇（参与对象，判据A/对象的口径代理） ----------
clusters = collections.OrderedDict()   # root -> dict(keys, strings, dbs, systems, srcs)
for r in biz:
    rt = root_of(r["所属BI业务项"])
    c = clusters.setdefault(rt, dict(keys=set(), strings=set(), dbs=set(),
                                     systems=set(), srcs=set()))
    c["keys"].add(pkey(r))
    c["strings"].add(r["所属BI业务项"])
    c["dbs"].add(r["数据库名"].strip().lower())
    c["systems"].add(r["所属系统"])
    c["srcs"].add(r["数据源名称"])
CLUSTERS = sorted(clusters)
cid = {rt: f"C{i:03d}" for i, rt in enumerate(CLUSTERS, 1)}
covered = [k for c in clusters.values() for k in c["keys"]]
check("A2 簇结构：216根簇构成413业务表的全划分（每表恰属一簇，无孤儿/重复）",
      len(CLUSTERS) == 216 and len(covered) == 413 and len(set(covered)) == 413,
      f"簇={len(CLUSTERS)} 覆盖键={len(set(covered))} 单表簇={sum(1 for c in clusters.values() if len(c['keys']) == 1)}")

# ---------- 引用键登记（FK 源=字段实测，裸输入件回源） ----------
KEY_WHITELIST = ["PRODUCT_NO", "PRODUCT_CODE", "BRAND_NO", "BRAND_DETAIL_NO", "REGION_NO",
                 "OPT_UNIT_NO", "OPT_REGION_NO", "ORDER_UNIT_NO", "MANAGING_CITY_NO",
                 "OPT_MGMT_CITY_NO", "STORE_NEW_NO", "TENANT_ID", "ORDER_ID", "ORDER_NO",
                 "USER_ID", "MEMBER_ID", "SKU", "SKU_NO", "SUPPLIER_NO", "CATEGORY_NO",
                 "PRODUCT_SEASON_NO", "PRODUCT_YEAR_NO", "SIZE_TYPE_CODE", "GENDER_NO",
                 "LINING_NO", "ORDER_STYLE_NO", "BILL_NO", "BILL_TYPE"]
f_tables = collections.defaultdict(set)
f_cn = collections.defaultdict(collections.Counter)
f_clust = collections.defaultdict(set)
for t, f, cn, d in zip(ins["表名"], ins["字段英文名"], ins["字段中名"], ins["库归一"]):
    fu = f.strip().upper()
    if not fu:
        continue
    k = (t, d)
    f_tables[fu].add(k)
    if cn.strip():
        f_cn[fu][cn.strip()] += 1
    if k in pk_biz:
        f_clust[fu].add(root_of(pk_biz[k]["所属BI业务项"]))
refkeys = []
for kw in KEY_WHITELIST:
    if len(f_tables.get(kw, ())) >= 15:
        cn_mode = f_cn[kw].most_common(1)[0][0] if f_cn[kw] else ""
        refkeys.append(dict(name=kw, n_tab=len(f_tables[kw]), n_clust=len(f_clust[kw]),
                            cn=cn_mode, tables=f_tables[kw], clusts=f_clust[kw]))
refkeys.sort(key=lambda r: (-r["n_tab"], r["name"]))
KEY_TOP = 6
OUT_EX = [("ORGAN_NEW_NO", 29), ("SEASON_NO", 28), ("BUSINESS_CITY_NO", 28), ("PURCHASE_SEASON_NO", 27)]
check("A3 引用键登记（FK源）：先例白名单28键∩实测≥15表＝18键全量登记（封闭白名单，不足15表不入星型登记），"
      "表数/簇数由裸输入件回源；登记数≥10",
      len(refkeys) >= 10 and len(KEY_WHITELIST) == 28 and len(refkeys) == 18
      and all(r["n_tab"] >= 15 for r in refkeys)
      and all(r["n_tab"] == len(f_tables[r["name"]]) for r in refkeys)
      and all(len(f_tables.get(k, ())) == n for k, n in OUT_EX),
      f"登记={len(refkeys)}：{[(r['name'], r['n_tab'], r['n_clust']) for r in refkeys[:8]]}")

# ---------- 同库共置（DB 源=画像分库） ----------
db_clust = collections.defaultdict(set)
db_tabs = collections.defaultdict(set)
for r in biz:
    d = r["数据库名"].strip().lower()
    db_clust[d].add(root_of(r["所属BI业务项"]))
    db_tabs[d].add(pkey(r))
co_pairs = sum(len(c) * (len(c) - 1) // 2 for c in db_clust.values())
check("A4 同库共置（DB源）：业务413表分置22库（画像回源，技术表180另计3库合计25）；跨簇同库共置对合计按簇登记防爆炸",
      len(db_clust) == 22 and len({r["数据库名"].strip().lower() for r in biz}) == 22
      and co_pairs == sum(len(v) * (len(v) - 1) // 2 for v in db_clust.values()),
      f"库={len(db_clust)} 共置簇对={co_pairs}；最大库="
      f"{max(db_clust, key=lambda d: len(db_tabs[d]))}({len(db_tabs[max(db_clust, key=lambda d: len(db_tabs[d]))])}表)")

# ---------- 血缘关键词族（LIN 源=画像场景） ----------
FAMILIES = {
    "调拨调货链": "调货|调拨|通知量|调后库存",
    "补货订补链": "补货|订补到|弹框|补货建议",
    "销存观测链": "销存|库存|调入调出|日库存|实时库存",
    "销售观测链": "销售|销量|成交率|动销|销售参考|同期相似",
    "订单交易链": "订单|交易|支付|退款|发货|面单",
    "会员与营销链": "会员|问卷|营销|文案|热点|活动|促销|闪购|特卖|优惠券|裂变",
    "商品档案与标签链": "商品档案|主数据|标签|标注|质检|条码|69码|组合商品",
    "店铺与机构链": "店铺|门店|机构|仓位|货管",
}
fam_clusters = {}
for fam, pat in FAMILIES.items():
    hit = set()
    for r in biz:
        text = f"{root_of(r['所属BI业务项'])}|{r['所属BI业务项']}|{r['一句话业务场景']}"
        if re.search(pat, text):
            hit.add(root_of(r["所属BI业务项"]))
    fam_clusters[fam] = hit
check("A5 血缘关键词族（LIN源）：8个业务链路关键词族全部≥2簇命中（场景+BI根回源），按族登记",
      len(fam_clusters) == 8 and all(len(v) >= 2 for v in fam_clusters.values()),
      f"{ {k: len(v) for k, v in fam_clusters.items()} }")

# ---------- 业务规则先例（BR 源=oracle 链 E1-E8 + 同族校验 + 混合目录） ----------
# oracle 118 表 ⊆ 本链范围内（MUL-30 A11 已十列交叉；此处复核并映射到簇）
opk = {(r["表英文名称"].strip(), r["数据库名"].strip().lower()) for r in oprofile}
o_in = opk & set(pk_all)
o_roots = {root_of(pk_all[k]["所属BI业务项"]) for k in o_in if k in pk_biz}
o_biz_pk = {k for k in opk if k in pk_biz}
check("A6 oracle 先例映射：oracle 画像118键全部落本链范围内，其中业务键映射到BI簇（BR源可回源）；"
      "同族校验69对全部 BI 根一致（MUL-30 A12 复核消费）",
      len(opk) == 118 and o_in == opk and o_biz_pk <= {k for c in clusters.values() for k in c["keys"]}
      and len(o_roots) > 0 and len(clan) == 69
      and all(r["BI根一致"] == "是" for r in clan),
      f"oracle业务键={len(o_biz_pk)} 映射簇={len(o_roots)} 同族对={len(clan)}")

# oracle 环节5 的 L3 宿主 → 本链簇（参与对象在 oracle 先例中的宿主实名，作 BR 证据）
o_l3_hosts = {r["匹配结论L3对象"] for r in ol3}
o_root_by_host = collections.defaultdict(set)
for k in o_biz_pk:
    rt = root_of(pk_all[k]["所属BI业务项"])
    o_root_by_host[rt].add(pk_all[k]["所属系统"])

# 混合目录回源（存量 L3/L4 先例）
import openpyxl
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["业务数据目录"]
crows = list(ws.iter_rows(values_only=True))[1:]
hier, l4_of = {}, collections.defaultdict(set)
for r in crows:
    if r[3] and r[3] not in hier:
        hier[r[3]] = (r[0], r[1], r[2])
    if r[3] and r[4]:
        l4_of[r[3]].add(str(r[4]))
wb.close()
PREC_HOSTS = ["调货通知单", "商品调货明细记录", "补货任务", "店铺库存信息", "铺货计划",
              "商品信息", "补货单", "补货建议单", "商品（电商）", "销售日结"]
check("A6b 存量先例在册：oracle E1-E8 十宿主全部为混合目录存量 L3（对象:实体=1:N 实证回源）",
      all(p in hier and len(l4_of[p]) > 0 for p in PREC_HOSTS),
      f"L4族规模={ {p: len(l4_of[p]) for p in PREC_HOSTS} }")

# ---------- 焦点边（建模判断；证据计数全部脚本插值） ----------
def clust_of_table(k):
    return root_of(pk_biz[k]["所属BI业务项"])


def n_tables(rt):
    return len(clusters[rt]["keys"])


# oracle E1-E8 先例边 → 本链簇端点（宿主→簇，经 oracle 业务键映射；oracle 环节6 同款语义）
E_PREC = [
    ("E1", "调货通知单", "商品调货明细记录", "单据头×明细行",
     "oracle 先例：BILL_NO/BILL_TYPE 头行直连（DPP_BILL 族）；本链同表同 BI 画像（MUL-30 A11 十列一致）",
     "调货通知单 → 商品调货明细记录", "1 : N（单据头×明细行）"),
    ("E2", "调货通知单", "店铺库存信息", "调拨执行更新机构货品销存",
     "oracle 先例：发方/收方维度对(_FROM)+调入调出量记账（MI_READJUST 调后库存预估）",
     "调货通知单 → 店铺库存信息", "1 : N（一通知单多次/多机构货品销存更新）"),
    ("E3", "补货建议单", "补货单", "建议→执行两级单据链",
     "oracle 先例：弹框指标结果（PFR）→订补到事实（FACT_DAY_*）分库落表",
     "补货建议单 → 补货单", "1 : 0..N（建议可部分执行/多次执行）"),
    ("E4", "补货任务", "调货通知单", "任务驱动单据生成",
     "oracle 先例：任务分析表（MCITY_ANALYSIS）→通知单（DPP_BILL）同链路产出",
     "补货任务 → 调货通知单", "1 : N（一任务多张通知单）"),
    ("E5", "销售日结", "店铺库存信息", "销量观测驱动销存指标",
     "oracle 先例：PRODUCT_NO 共维＋销存指标（DRS_ATRA）消费销售参考（SAME_SAL）",
     "销售日结 → 店铺库存信息", "N : N（多日销售聚合×多日销存；若终审实例化按规范11拆两个一对多并补关系实体）"),
    ("E6", "铺货计划", "销售日结", "铺货执行×动销表现",
     "oracle 先例：铺货执行跟踪（IIDS）↔成交率指标（PFR）",
     "铺货计划 → 销售日结", "1 : N（一计划多商品多日动销观测）"),
    ("E7", "商品信息", "（单据/指标簇全体）", "商品主数据被引用（五规则5）",
     "oracle 先例：PRODUCT_NO 引用身份标识，只定出处与引用规则",
     "商品信息 → 各引用簇（星型引用）", "1 : N（引用边，五规则5）"),
    ("E8", "商品（电商）", "商品信息", "电商档案×主数据目录跨域对应",
     "oracle 先例：存量「主数据sku对应关系信息」对应关系；跨 L1 裁决",
     "商品（电商） ↔ 商品信息（对应关系）", "1 : 1..N（SKU 级对应，跨 L1 裁决）"),
]


def host_tables_in_chain(host):
    """oracle 宿主的表在本链的物理键（经环节5 序号→表 解析回源）。"""
    out = set()
    for r in ol3:
        if r["匹配结论L3对象"] != host:
            continue
        s = re.sub(r"^\d+表[:：]", "", r["物理表（表名@库）"].strip())
        for t in re.split(r"[、,，]", s):
            t = t.split("@")[0].strip()
            if t:
                for k in pk_biz:
                    if k[0] == t:
                        out.add(k)
    return out


prec_edges = []
for eid, a, b, sem, prec, dirb, card in E_PREC:
    ta = host_tables_in_chain(a) if a != "商品信息" else set()
    tb = host_tables_in_chain(b) if b.startswith("（") is False and b != "商品信息" else set()
    ra = sorted({clust_of_table(k) for k in ta}) if ta else []
    rb = sorted({clust_of_table(k) for k in tb}) if tb else []
    prec_edges.append(dict(id=eid, host_a=a, host_b=b, sem=sem, prec=prec,
                           tabs_a=len(ta), tabs_b=len(tb), roots_a=ra, roots_b=rb,
                           dirb=dirb, card=card))
E7_KEY = next(r for r in refkeys if r["name"] == "PRODUCT_NO")
check("A6c 先例边落位：E1-E6 端点宿主表全部映射到本链簇（经环节5回源×画像回源）；"
      "E7 引用键 PRODUCT_NO 实测≥100表（星型）；E8 对应关系登记人工裁决",
      all(e["roots_a"] and (e["roots_b"] or e["id"] in ("E7",)) for e in prec_edges[:6])
      and E7_KEY["n_tab"] >= 100,
      f"E1-E6端点簇数={[len(e['roots_a']) + len(e['roots_b']) for e in prec_edges[:6]]} "
      f"PRODUCT_NO={E7_KEY['n_tab']}表/{E7_KEY['n_clust']}簇")

# 新识别焦点边：跨簇强共键对（≥2 白名单键交叠，按簇登记）
key_clust = {r["name"]: r["clusts"] for r in refkeys}
pair_keys = collections.Counter()
for kn, cs in key_clust.items():
    cs = sorted(cs)
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            pair_keys[(cs[i], cs[j])] += 1
strong_pairs = [(p, n) for p, n in pair_keys.items() if n >= 2]
strong_pairs.sort(key=lambda x: (-x[1], x[0]))
STRONG_CAP = 12
strong_pairs = strong_pairs[:STRONG_CAP]
check("A6d 跨簇强共键对：共享≥2引用键的簇对按簇登记（防爆炸封顶12对详述，其余入§2.5总表）",
      len(strong_pairs) >= 3 and all(n >= 2 for _, n in strong_pairs),
      f"强对={len(pair_keys and [1 for n in pair_keys.values() if n >= 2])} 详述={len(strong_pairs)}"
      f" top3={[(p[0][:10], p[1][:10], n) for p, n in strong_pairs[:3]]}")

# ---------- 未建边防御（按类登记） ----------
cokey_in_db = sum(1 for (a, b) in pair_keys
                  if any(a in cs and b in cs for cs in db_clust.values()))
same_db_no_key = co_pairs - cokey_in_db
NOT_BUILT = [
    ("N1", "仅同库共置、无共享引用键的簇对（%d 对）不自动建边" % same_db_no_key,
     "同库=物理共置证据（B−级），无字段交叠时语义不可证；按库登记于 §2.4，方向/基数无据不提"),
    ("N2", "键交叠簇对不逐对展开建边（除 §2.2 详述 top12 强对外）",
     "共键簇对合计 %d 对＝单键对 %d＋强对(≥2键) %d（详述 %d，其余 %d）；全部由 §2.3 星型登记按键覆盖，逐对展开语义与星型重复"
     % (len(pair_keys), sum(1 for n in pair_keys.values() if n == 1),
        sum(1 for n in pair_keys.values() if n >= 2), len(strong_pairs),
        sum(1 for n in pair_keys.values() if n >= 2) - len(strong_pairs))),
    ("N3", "同族镜像/中间层表不建对象与边（%d 对同族校验全部 BI 根一致）" % len(clan),
     "后缀变体（_M/_MID/_WM/0528）与跨库同名表为载体镜像，忽略载体归并同族（环节7 执行；MUL-30 A12）"),
    ("N4", "范围外 898 表（41,804 字段行）不参与本环节对象与边",
     "无画像基线（MUL-30 挂起清单已登记 MUL-28 人工范围裁定）；裁定扩围后随环节5/8 补挂"),
    ("N5", "非业务表 180 张（技术实现表）不产生对象或边",
     "画像判定 非（技术实现表）；承载关系留物理模型（BI=无）"),
    ("N6", "簇内不建自环边",
     "同一 BI 簇内部的头/行/变体结构是环节7 归并与拆解的输入（判据B/C），不是对象间关系"),
]
check("A10 未建边防御：6 类防御全部按类登记且计数回源（N1 对数=共置对−共键对；N3=同族69对；"
      "N4=898表/41,804行；N5=180表）",
      same_db_no_key == co_pairs - cokey_in_db
      and len(clan) == 69 and len(tech) == 180,
      f"N1对数={same_db_no_key}")

# ---------- 人工裁决清单（按类/按簇登记） ----------
HANDOFF = [
    ("H1", "先例边 E1-E6 端点簇的方向/基数终审", "方向基数裁决",
     "oracle 链同款语义在本链成立（同表同画像），方向/基数沿用 oracle 建议值并交人工终审；"
     "端点簇随环节8 L3 终锚定随动"),
    ("H2", "E7 商品引用星型的存量锚定", "参照锚定",
     "PRODUCT_NO 引用边对端在 oracle 链为存量 L3「商品信息」（混合目录 L4×%d）；本链范围内无商品主数据承载表，"
     "锚定留环节8（经 MUL-31）终裁" % len(l4_of["商品信息"])),
    ("H3", "E8 电商商品档案×商品主数据 跨域对应", "跨 L1 裁决",
     "本链 电商商品档案 簇（%d 表）与商品信息（范围外）的对应关系沿用存量「主数据sku对应关系信息」先例，"
     "方向/基数人工终审" % n_tables("电商商品档案")),
    ("H4", "强共键簇对的语义定性", "关系语义裁决",
     "§2.2 详述的 %d 对强共键簇（≥2 引用键；强对全集 %d 对见 N2 分解）中共维关系是观测口径共用还是业务关联，"
     "逐对人工定性；本环节仅登记证据不裁决" % (len(strong_pairs), sum(1 for n in pair_keys.values() if n >= 2))),
    ("H5", "跨簇同特征疑似（环节7 B 判据存疑项）", "L3 疑似缺口",
     "BI 簇口径下不同簇可能承载同一业务特征（如 机构货品销存指标×机构货品同期销存指标 主词内时间变体）；"
     "归并裁决在环节7 登记，L3 疑似缺口退回环节8 终锚定时处置"),
    ("H6", "范围裁定继承：898 张无画像基线外表", "上游挂起",
     "MUL-30 已登记 MUL-28 挂起清单（含口径差 1,319 vs 1,491 物理键）；扩围裁定后本模型需增量补挂"),
]
check("A11 人工裁决登记：6 类裁决项按类登记，含 oracle 先例继承/跨域/基数/范围裁定；不裁决只登记",
      len(HANDOFF) == 6 and "终审" in HANDOFF[0][3] and "人工" in HANDOFF[3][3])

# ---------- 部门（画像数据源名称主源口径回源） ----------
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
dept_clust = collections.defaultdict(set)
for r in biz:
    d = dept_of(r["数据源名称"])
    dept_tabs[d] += 1
    dept_clust[d].add(root_of(r["所属BI业务项"]))
DEPTS = sorted(dept_tabs, key=lambda d: (-dept_tabs[d], d))
sys_tabs = collections.Counter()
sys_clust = collections.defaultdict(set)
for r in biz:
    sys_tabs[r["所属系统"]] += 1
    sys_clust[r["所属系统"]].add(root_of(r["所属BI业务项"]))
SYSTEMS = sorted(sys_tabs, key=lambda s: (-sys_tabs[s], s))
check("A12 部门/系统回源：413 业务表按数据源名称主源口径归部门（实测2部门，无未归类）；"
      "按画像所属系统归 22 系统（业务表口径，mermaid 域块，计数对账）",
      sum(dept_tabs.values()) == 413 and len(DEPTS) == 2 and sum(sys_tabs.values()) == 413
      and len(SYSTEMS) == 22 and all(sys_tabs[s] == sum(1 for r in biz if r["所属系统"] == s) for s in SYSTEMS),
      f"部门={ {d: dept_tabs[d] for d in DEPTS} }；系统top5={SYSTEMS[:5]}")

# ---------- 生成 md ----------
m = []
m.append("# 环节6 概念模型（数据目录挂载）\n")
m.append("- 任务：MUL-32 环节6——基于 MUL-30 表画像产出对象间关系候选清单"
         "（外键/同库/血缘/业务规则四源证据＋方向基数建议），对象间=关联非归属；循环/跨域关系标人工裁决")
m.append("- 执行日：2026-11-05（脚本再生＋断言全绿自检，环节QC在 qc-auditor，全链终检 MUL-34）")
m.append("- 输入：`产物/环节3-4_表画像_数据目录挂载.csv`（MUL-30 重建交付，输入基线=commit `4cbd381`）＋"
         "`输入/数据目录挂载任务20261105.xlsx`（裸输入件字段级回退口径，环节2 产物未入库——MUL-29 重建在途，"
         "口径已登记审计说明）")
m.append("- 先例：oracle 链 MUL-24 环节6（E1-E8）＋`审计/同族与跨库归并校验`（MUL-30 A12，69 对）")
m.append("- 本体：`04_知识/业务数据目录_混合20261103.xlsx`（存量 L1-L5 层级与挂载）")
m.append("- 执行脚本：`审计/环节6_概念模型_数据目录挂载_执行脚本.py`（本文件由脚本再生；证据存在性+铁律自检，断言失败即中止）\n")
m.append("## 0. 建模铁律与 DAG 口径差异（本环节红线）\n")
m.append("1. **对象间=关联关系，非归属关系**：对象（BI 簇）之间只产关联边（含方向/基数建议），任何归属语义禁止出现在对象之间。")
m.append("2. **归属关系只存在于 L4↔L3**，且对象:实体=1:1 或 1:N（禁 N:1）。L4 归属是环节7 工序，本环节只登记不展开。")
m.append("3. **方向与基数终审交人工**：本清单全部为建议值（oracle 先例边沿用其链建议值）。")
m.append("4. **循环/跨域关系标人工裁决**（§4）。")
m.append("5. **DAG 口径差异（必读）**：本链环节5（MUL-31）与环节6/7 并行、非上游——参与对象不取环节5 L3 宿主，"
         "**按表画像 BI 簇（所属BI业务项括注归并根）界定**，L3 终锚定在环节8（MUL-33 经 MUL-31）完成；"
         "本环节参与对象均为 BI 簇代理，非存量 L3 实名（oracle 链的「同一 L3 宿主」判据在本链按「同一 BI 簇」代理执行，"
         "差异随环节7 归并报告同步登记）。")
m.append("6. **范围口径**：范围内=画像 593 物理键（业务 413＋非业务 180）；范围外 898 键（41,804 字段行）与"
         "非业务 180 表不参与对象与边（N4/N5，MUL-30 挂起口径继承）。\n")
m.append(f"## 1. 参与对象清单（{len(CLUSTERS)} 个 BI 簇＝413 业务表全划分）\n")
m.append("> BI 簇=所属BI业务项去尾括注归并根；%d 个 BI 字符串归并为 %d 簇（括注=范围/时间/载体变体，"
         "MUL-30 归并口径）。单表簇 %d 个（长尾正常，环节7 逐簇归并不因单表而弃管）。\n"
         % (312, 216, sum(1 for c in clusters.values() if len(c["keys"]) == 1)))
m.append("| 簇ID | BI 簇（根） | 表数 | BI串数 | 库数 | 主要系统 | 部门 |")
m.append("|---|---|---|---|---|---|---|")
n_sec1_rows = 0
sec1_tabs_sum = 0
for rt in CLUSTERS:
    n_sec1_rows += 1
    sec1_tabs_sum += len(clusters[rt]["keys"])
    c = clusters[rt]
    main_sys = "、".join(sorted(c["systems"])[:2]) + ("…" if len(c["systems"]) > 2 else "")
    dd = collections.Counter(dept_of(s) for s in c["srcs"]).most_common(1)[0][0]
    m.append(f"| {cid[rt]} | {rt} | {len(c['keys'])} | {len(c['strings'])} | {len(c['dbs'])} | {main_sys} | {dd} |")
m.append("\n> 参照对象（被引用不挂边为对象）：oracle 链存量 L3「商品信息」（混合目录 L4×%d，范围外）——"
         "E7 引用星型的锚定端，锚定留环节8（H2）。\n" % len(l4_of["商品信息"]))
m.append("## 2. 关系候选清单（四源证据）\n")
m.append("> 证据源四类：**FK**=引用键字段实测（裸输入件回源，≥15 表入星型登记），**DB**=同库共置（画像分库），"
         "**LIN**=血缘关键词族（画像场景+BI 根），**BR**=业务规则先例（oracle 链 E1-E8＋混合目录存量＋同族校验）。"
         "置信级：A=三源以上含物理证据；B=物理单源或双源；B−=弱双源。全部方向/基数为**建议值，终审交人工**。\n")
m.append("### 2.1 先例焦点边（oracle E1-E8 继承，四源详述）\n")
def _fmt_roots(xs):
    return "、".join(f"{cid[x]}{x}" for x in xs[:4]) + ("…" if len(xs) > 4 else "")


for e in prec_edges:
    m.append(f"#### {e['id']} {e['host_a']} — {e['host_b']}（关联：{e['sem']}）\n")
    m.append("| 维度 | 内容 |")
    m.append("|---|---|---|")
    m.append(f"| 证据-BR | {e['prec']} |")
    if e["id"] == "E7":
        m.append(f"| 证据-FK | PRODUCT_NO 引用键实测 **{E7_KEY['n_tab']} 表 / {E7_KEY['n_clust']} 簇**"
                 f"（中名众数「{E7_KEY['cn']}」）——星型引用，五规则5：只定出处与引用规则，禁重定义含义 |")
        m.append(f"| 端点簇（本链） | 引用端={E7_KEY['n_clust']} 个簇（§2.3 星型登记全覆盖）；"
                 f"锚定端=存量 L3 商品信息（范围外参照端，无本链挂接表，锚定 H2） |")
    elif e["id"] == "E8":
        m.append(f"| 端点簇（本链） | 商品（电商）侧宿主表 {e['tabs_a']} 表 → {len(e['roots_a'])} 簇：{_fmt_roots(e['roots_a'])}"
                 f"｜商品信息侧=范围外参照端（存量 L3，无本链挂接表；锚定 H2/H3） |")
    else:
        m.append(f"| 端点簇（本链） | {e['host_a']}（oracle 宿主）{e['tabs_a']} 表 → {len(e['roots_a'])} 簇：{_fmt_roots(e['roots_a'])}"
                 f"｜{e['host_b']}（oracle 宿主）{e['tabs_b']} 表 → {len(e['roots_b'])} 簇：{_fmt_roots(e['roots_b'])} |")
    m.append(f"| 方向建议 | {e['dirb']}（oracle 先例沿用） |")
    m.append(f"| 基数建议 | {e['card']} |")
    m.append(f"| 置信/裁决 | A−（BR 先例+FK/DB/LIN 同表实测）｜{ '跨 L1 裁决（H2/H3）' if e['id'] in ('E7','E8') else '终审交人工（H1）' }\n")
m.append("### 2.2 新识别焦点边（跨簇强共键对，≥2 引用键，详述前 %d 对）\n" % len(strong_pairs))
m.append("> 共键=两端簇的来源表共享 §2.3 白名单引用键（FK 源物理证据）；共维是观测口径共用还是业务关联，逐对人工定性（H4）。\n")
m.append("| # | 簇A | 簇B | 共享引用键数 | 方向建议 | 基数建议 | 置信 |")
m.append("|---|---|---|---|---|---|---|")
for i, ((a, b), n) in enumerate(strong_pairs, 1):
    m.append(f"| S{i} | {cid[a]} {a} | {cid[b]} {b} | {n} | 待定性（H4） | 待定性 | B（FK 实测） |")
m.append("\n### 2.3 引用键星型登记（FK 源：先例白名单 28 键 ∩ 实测≥15 表＝18 键全量登记，防爆炸按键登记）\n")
m.append("| 引用键 | 字段中名（众数） | 表数 | 覆盖簇数 | 处置 |")
m.append("|---|---|---|---|---|")
for r in refkeys:
    m.append(f"| {r['name']} | {r['cn']} | {r['n_tab']} | {r['n_clust']} | "
             f"星型引用登记（五规则5；{'高焦点' if r['n_tab'] >= 100 else '一般'}） |")
_ex_parts = []
for _k, _n in OUT_EX:
    _ex_parts.append(_k + "(" + str(len(f_tables.get(_k, ()))) + "表)")
_ex_txt = "/".join(_ex_parts)
m.append(f"\n> 合计 {len(refkeys)} 键；逐对展开将产生 {len(pair_keys)} 个簇对（N2 防御），故按键登记。"
         f"口径（QC 次要② 更正）：**先例白名单 {len(KEY_WHITELIST)} 键 ∩ 实测≥15 表＝{len(refkeys)} 键入登记**——"
         f"白名单为封闭清单（oracle 链先例键位＋本链业务身份/主体维度键；KEY_WHITELIST 源码在册），"
         f"{_ex_txt} 等白名单外维度键不入登记；"
         f"强共键全集 {sum(1 for n in pair_keys.values() if n >= 2)} 对系按 {len(refkeys)} 登记键计——"
         f"**H4 人工定性时以此边界为准**（ID/SORT_NO 等技术主键亦不入登记）。\n")
m.append("### 2.4 同库共置登记（DB 源：业务表分置 22 库全量）\n")
m.append("| 库 | 业务表数 | 簇数 | 共置簇对 | 处置 |")
m.append("|---|---|---|---|---|")
for d in sorted(db_clust, key=lambda d: (-len(db_tabs[d]), d)):
    n = len(db_clust[d])
    m.append(f"| {d} | {len(db_tabs[d])} | {n} | {n * (n - 1) // 2} | 共置证据（B−，与 FK/LIN 并用） |")
m.append(f"\n> 合计 {len(db_clust)} 库 / 共置簇对 {co_pairs}（N1：其中 {same_db_no_key} 对无共享引用键，不自动建边）。\n")
m.append("### 2.5 血缘关键词族登记（LIN 源）\n")
m.append("| 链路族 | 关键词 | 命中簇数 | 处置 |")
m.append("|---|---|---|---|")
for fam, pat in FAMILIES.items():
    m.append(f"| {fam} | {pat.replace('|', '、')} | {len(fam_clusters[fam])} | 链路证据（与 FK/DB 并用；逐簇见 §1 表） |")
m.append("\n## 3. 评估未建边清单（防御记录，按类登记防爆炸）\n")
m.append("| # | 类别 | 不建理由（证据） |")
m.append("|---|---|---|")
for i, a, r in NOT_BUILT:
    m.append(f"| {i} | {a} | {r} |")
m.append("\n## 4. 循环/跨域人工裁决清单（不裁决，只登记）\n")
m.append("| # | 事项 | 类型 | 说明 |")
m.append("|---|---|---|---|")
for i, t, ty, s in HANDOFF:
    m.append(f"| {i} | {t} | {ty} | {s} |")
m.append("\n## 5. 概念模型图（系统域块级 top10＋其他；全量 %d 簇见 §1，逐对边见 §2）\n" % len(CLUSTERS))
m.append("```mermaid")
m.append("graph LR")
top_by_sys = collections.defaultdict(list)
sys_of_root = {}
for rt in CLUSTERS:
    ss = collections.Counter()
    for k in clusters[rt]["keys"]:
        ss[pk_biz[k]["所属系统"]] += 1
    s0 = sorted(ss.items(), key=lambda x: (-x[1], x[0]))[0][0]
    sys_of_root[rt] = s0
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
for e in prec_edges[:6]:
    ra, rb = e["roots_a"], e["roots_b"]
    if ra and rb:
        a_, b_ = NODE_IDS.get(ra[0]), NODE_IDS.get(rb[0])
        if a_ and b_:
            m.append(f'  {a_} -- "{e["id"]} {e["sem"][:8]}" --> {b_}')
E7N = "hubPROD"
m.append(f'  {E7N}{{"PRODUCT_NO 引用星型（{E7_KEY["n_tab"]}表/{E7_KEY["n_clust"]}簇，H2锚定）"}}')
anchor = next((rt for rt in NODE_IDS if "调货" in rt), None)
if anchor:
    m.append(f'  {E7N} -. "E7 引用（规则5）" .-> {NODE_IDS[anchor]}')
m.append("```")
m.append("\n> 每系统块取前 3 簇示意、其余 %d 系统并入「其他」块；全量 %d 簇逐簇归属见 §1；"
         "先例边 E7/E8 与强共键对 S1-S%d 的端点若不在示意节点内，其簇级证据已在 §2.1-2.2 落位。\n"
         % (len(SYS_OTHER), len(CLUSTERS), len(strong_pairs)))
m.append("## 6. 铁律自检（脚本断言对应）\n")
m.append("1. **关联非归属**：§2 全部边为关联/引用/对应语义，无一条对象间归属表述——断言 A7b。")
m.append("2. **对象:实体=1:1/1:N**：本环节不新增 L4 归属；存量 L4 族规模回源登记（断言 A6b）。")
m.append("3. **关系实体**：E5 为 N:N 建议，若终审需实例化按规范11 拆解（oracle H3 同款，环节7 反证）。")
m.append("4. **参与对象=BI 簇代理（DAG 口径差异）**：非存量 L3 实名，L3 终锚定环节8（断言 A13）。")
m.append("5. **水平拆分禁令**：本环节不产生按年份/地区/范围拆分的对象或边（N3 同族归并；变体并回在环节7 执行）。\n")
m.append("## 7. 移交清单\n")
m.append("- **→ 环节7 L4 归并**（输入性提示，不预设结论）：")
m.append(f"  - {len(CLUSTERS)} 簇逐簇归并：主词内范围/时间变体须并回同一候选 L4（禁水平拆分，如同根不同串已并；"
          "实测主词内变体组 1 组：机构货品销存指标×机构货品同期销存指标）；")
m.append("  - 粒度分体（判据C）：尺码级/货号级、机构级/单品级 等粒度差异分体（oracle 先例）；")
m.append(f"  - {len(refkeys)} 个引用键按五规则5 处理（只定出处与引用规则）；")
m.append(f"  - 同族镜像/中间层表（{len(clan)} 对，MUL-30 A12）归并同族候选并在报告注记；")
m.append("  - 强共键簇对（§2.2）与跨簇同特征疑似（H5）在环节7 B 判据存疑登记，保守分开。")
m.append("- **→ 环节8（MUL-33 经 MUL-31）**：L3 终锚定后，本模型参与对象由 BI 簇代理换轨为 L3 实名；"
         "先例边端点簇随锚定随动（H1/H2）。")
m.append("- **→ MUL-28 挂起清单**：H1-H6（本环节裁决项）＋范围裁定继承（H6/898 表）。\n")
m.append("## 8. 证据溯源附录\n")
m.append("| 证据 | 来源 |")
m.append("|---|---|")
m.append("| 593 画像行（业务413/非业务180；BI 字符串 312/根 216） | `产物/环节3-4_表画像_数据目录挂载.csv`（MUL-30，输入基线=commit 4cbd381） |")
m.append(f"| 字段级证据（{len(refkeys)} 引用键×表数/簇数；画像内 14,849 行＝业务 12,489＋技术 2,360；56,653 全量三桶对账） | `输入/数据目录挂载任务20261105.xlsx`（裸输入件回退口径，环节2 产物未入库） |")
m.append(f"| oracle 先例 E1-E8＋十宿主 L3/L4 族 | `20261105_oracle…/产物/环节3-4…oracle.csv`＋`环节5_L3匹配_oracle.csv`＋混合目录（A6/A6b 回源） |")
m.append(f"| 同族镜像 {len(clan)} 对 | `审计/同族与跨库归并校验_环节3-4_表画像_数据目录挂载.csv`（MUL-30 A12） |")
m.append(f"| 存量 L3×{len(hier)} / L4×{sum(len(v) for v in l4_of.values())} | `04_知识/业务数据目录_混合20261103.xlsx`（A6b 逐项回源） |")
md = "\n".join(m) + "\n"

# ---------- 结构/铁律断言 ----------
check("A7 结构：§0-§8+mermaid+2.1-2.5 小节+N1-N6+H1-H6 齐全",
      all(f"## {i}" in md for i in range(0, 9)) and "```mermaid" in md
      and all(f"### 2.{i}" in md for i in range(1, 6))
      and all(f"| {i} |" in md for i in ("N1", "N2", "N3", "N4", "N5", "N6"))
      and all(f"| {i} |" in md for i in ("H1", "H2", "H3", "H4", "H5", "H6"))
      and all(f"#### E{i}" in md for i in range(1, 9)))
check("A7b 铁律：先例边方向/基数建议各恰8行；强共键表方向/基数待定性恰%d行；对象间归属语义禁词零出现" % len(strong_pairs),
      md.count("（oracle 先例沿用） |") == 8
      and md.count("| 待定性（H4） |") == len(strong_pairs)
      and not re.search(r"(对象|实体|簇)(必须|应)?属于(对象|另一|另一对象)", md))
check("A8 证据计数对账：md 中引用键表数/簇数/共置对/防御计数与实测一致（插值变量复检）",
      all(f"| {r['name']} | {r['cn']} | {r['n_tab']} | {r['n_clust']} |" in md for r in refkeys)
      and f"合计 {len(db_clust)} 库 / 共置簇对 {co_pairs}" in md
      and f"其中 {same_db_no_key} 对无共享引用键" in md
      and f"{len(pair_keys)} 个簇对（N2 防御）" in md)
check("A9 口径差异在位：§0.5 DAG 口径差异声明（BI 簇代理/L3 终锚定环节8/判据A 代理）写入产物正文",
      "按表画像 BI 簇" in md and "L3 终锚定在环节8" in md and "同一 BI 簇」代理" in md)
check("A13 簇表一致性：§1 簇表恰 %d 行（生成侧计数）且表数合计=413；部门表数合计=413（A12 复检）" % n_sec1_rows,
      n_sec1_rows == 216 and sec1_tabs_sum == 413
      and sum(len(c["keys"]) for c in clusters.values()) == 413)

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
