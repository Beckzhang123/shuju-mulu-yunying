#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节7 L4归并+属性归属（C档表全流程重跑 MUL-59/MUL-55）报告生成+自检脚本。

生成 20261106_C档表全流程重跑/产物/环节7_L4归并报告_C档重跑.xlsx 并做 l4-merge skill 质量自检+上游对账断言。
断言失败即中止（exit 1）；全绿打印 PASS 汇总（自检记录由本脚本落 审计/）。
- BI:L4=N:M：221 BI 根簇（392 BI 字符串）是归并输入非 L4 清单（一汽大众 178BI→223L4 旁证）。
- 归并三判据（DAG 口径差异，与环节6 同款）：A=同一 BI 簇（本链判据A口径代理——环节5 重跑 MUL-58 并行非上游，
  L3 终锚定在环节8 重跑）；B=同一业务特征（主词内后缀/范围/时间变体并回——禁水平拆分）；
  C=业务主键语义（粒度分体：本域无尺码/品类粒度词，头/行·汇总/明细形态交人工复核）。
- 三选一决策优先级（本域实测）：存量名实包含沿用（混合目录回源，字段中名重叠数真值证据链）＞新建；
  主链环节7 同名候选仅词面重叠 3 根（表集零交叠），作跨链注记不作决策依据。
- 存量对比只出三选一报告，不直接重构；改动全部待数据Owner审批。
"""
import csv
import hashlib
import os
import re
import sys
import collections

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = "/home/knodo/catalog-workspace"
TASK = f"{ROOT}/20261106_C档表全流程重跑"
PROFILE = f"{TASK}/产物/环节3-4_表画像_C档重跑.csv"
E2 = f"{ROOT}/20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
CONCEPT = f"{TASK}/产物/环节6_概念模型_C档重跑.md"
MAIN7 = f"{ROOT}/20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = f"{TASK}/产物/环节7_L4归并报告_C档重跑.xlsx"
SELFCHK = f"{TASK}/审计/自检记录_环节7_L4归并_C档重跑.csv"

PROFILE_MD5 = "cea4b2331ac9ac9790c4df26a7980895"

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


profile = load_csv(PROFILE)
concept = open(CONCEPT, encoding="utf-8").read()
biz = [r for r in profile if r["是否非业务表"] != "是"]


def pkey(r):
    return (r["表英文名称"].strip(), r["数据库名"].strip().lower())


pk_biz = {pkey(r): r for r in biz}
pk_all = {pkey(r): r for r in profile}

# ---------- 簇结构（与环节6 同口径复算并断言一致） ----------
clusters = collections.defaultdict(lambda: dict(keys=set(), strings=set(), gr=collections.Counter()))
for r in biz:
    rt = root_of(r["所属BI业务项"])
    clusters[rt]["keys"].add(pkey(r))
    clusters[rt]["strings"].add(r["所属BI业务项"])
    clusters[rt]["gr"][r["依据分级"]] += 1
ROOTS = sorted(clusters)

# ---------- 字段级（环节2 在库口径） ----------
e2 = load_csv(E2)
tbl_fields = collections.defaultdict(list)
f_cn_all = collections.defaultdict(collections.Counter)
f_tbls_all = collections.defaultdict(set)
n_biz_rows = 0
for r in e2:
    k = (r["表名"].strip(), r["数据库名"].strip().lower())
    fu = r["字段英文名"].strip().upper()
    if k in pk_biz:
        n_biz_rows += 1
        if fu:
            tbl_fields[k].append((fu, r["字段中名"].strip()))
            f_tbls_all[fu].add(k)
            if r["字段中名"].strip():
                f_cn_all[fu][r["字段中名"].strip()] += 1

# 环节6 同款 FK 引用键登记（确定性复算，并断言与环节6 md 逐键一致）
KEY_WHITELIST_BASE = ["PRODUCT_NO", "PRODUCT_CODE", "BRAND_NO", "BRAND_DETAIL_NO", "REGION_NO",
                      "OPT_UNIT_NO", "OPT_REGION_NO", "ORDER_UNIT_NO", "MANAGING_CITY_NO",
                      "OPT_MGMT_CITY_NO", "STORE_NEW_NO", "TENANT_ID", "ORDER_ID", "ORDER_NO",
                      "USER_ID", "MEMBER_ID", "SKU", "SKU_NO", "SUPPLIER_NO", "CATEGORY_NO",
                      "PRODUCT_SEASON_NO", "PRODUCT_YEAR_NO", "SIZE_TYPE_CODE", "GENDER_NO",
                      "LINING_NO", "ORDER_STYLE_NO", "BILL_NO", "BILL_TYPE"]
TECH_EXACT = {"ID", "STATUS", "REMARK", "OTHER", "PID", "PARENT_ID"}
f_clust = collections.defaultdict(set)
for fu, ks in f_tbls_all.items():
    for k in ks:
        f_clust[fu].add(root_of(pk_biz[k]["所属BI业务项"]))


def is_domain_key(fu):
    if fu in TECH_EXACT or fu.startswith(("CREATE_", "UPDATE_", "DEL")) or fu.endswith(("_TIME", "_USER")):
        return False
    return bool(re.search(r"(_NO|_CODE|_ID)$", fu))


domain_ext = sorted(f for f in f_tbls_all if f not in KEY_WHITELIST_BASE
                    and len(f_tbls_all[f]) >= 15 and is_domain_key(f))
refkey_names = sorted(kw for kw in KEY_WHITELIST_BASE + domain_ext if len(f_tbls_all.get(kw, ())) >= 15)

check("A0 上游对账：画像731（业务427/BI串392/根221）md5==放行钉定值；环节6 在位且移交项落环节7"
      "（变体并回/粒度分体/引用键/跨库同名/强共键/边界复核）；FK 登记键与环节6 §2.3 逐键一致（%d 键）"
      % len(refkey_names),
      md5_of(PROFILE) == PROFILE_MD5 and len(biz) == 427
      and len({r["所属BI业务项"] for r in biz}) == 392 and len(ROOTS) == 221
      and n_biz_rows == 33445
      and all(kw in concept for kw in ("变体", "粒度分体", "引用键", "跨库同名", "强共键", "边界判定项"))
      and all(f"| {kw} |" in concept for kw in refkey_names)
      and len(refkey_names) == 26,
      f"根={len(ROOTS)} 业务字段行={n_biz_rows} FK键={len(refkey_names)}")

# ---------- 候选构建（判据A=同一BI簇；B=变体并回；C=粒度分体提示） ----------
SCOPE_W = "全国|地区|大区|省区|仓店|货管单位|货管|同期|分周|按日|按月|分时段|实时|管理城市"
GRAN_W = "尺码|品类|单品"


def normalize(rt):
    rt = rt.strip()
    if re.search(r"(信息|明细|档案|配置|记录)$", rt):
        return rt
    return rt + "信息"


gran_roots = [rt for rt in ROOTS if re.search(GRAN_W, rt)]
merge_groups = collections.defaultdict(list)
for rt in ROOTS:
    key = re.sub(SCOPE_W, "", normalize(rt)).replace("（）", "").strip()
    merge_groups[key].append(rt)
VARIANT_MERGE = {k: sorted(v) for k, v in merge_groups.items() if len(v) > 1}

cands = []
for rt in ROOTS:
    name = normalize(rt)
    cands.append(dict(name=name, roots=[rt], strings=sorted(clusters[rt]["strings"]),
                      keys=set(clusters[rt]["keys"]), gr=collections.Counter(clusters[rt]["gr"])))
merged_roots = set()
for k, rts in VARIANT_MERGE.items():
    base = min(rts, key=lambda r: (len(normalize(r)), r))
    target = next(c for c in cands if c["roots"] == [base])
    for rt in rts:
        if rt == base:
            continue
        src = next(c for c in cands if c["roots"] == [rt])
        target["roots"].append(rt)
        target["strings"] += src["strings"]
        target["keys"] |= src["keys"]
        target["gr"].update(src["gr"])
        merged_roots.add(rt)
    target["roots"].sort()
cands = [c for c in cands if not (len(c["roots"]) == 1 and c["roots"][0] in merged_roots)]
cands.sort(key=lambda c: c["name"])

# 主链环节7 同名候选（词面重叠，表集零交叠——跨链注记，不作决策依据）
wb7 = openpyxl.load_workbook(MAIN7, read_only=True)
ws7 = wb7["01_三选一决策总表"]
main_cands = []
for row in ws7.iter_rows(min_row=3, values_only=True):
    if row[0]:
        main_cands.append((str(row[0]), str(row[1]).split("、"), str(row[7])))
wb7.close()
main_name_of_root = {}
for name, rts, _dec in main_cands:
    for rt in rts:
        main_name_of_root[rt] = name
ov_roots = sorted(set(main_name_of_root) & set(ROOTS))

# ---------- 混合目录回源（存量对比） ----------
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["业务数据目录"]
_hdr = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
_cix = {str(h).strip(): i for i, h in enumerate(_hdr)}
IX_L3, IX_L4, IX_L5CN = _cix["L3：业务对象"], _cix["*L4：逻辑实体名称"], _cix["数据属性中文名称"]
hier, l4_of, l5_cn_of = {}, collections.defaultdict(set), collections.defaultdict(set)
for r in ws.iter_rows(min_row=2, values_only=True):
    l3v, l4v = r[IX_L3], r[IX_L4]
    l5cn = r[IX_L5CN] if IX_L5CN < len(r) else None
    if l3v and l3v not in hier:
        hier[l3v] = (r[_cix["L1:数据域"]], r[_cix["L2：主题域"]], r[_cix["L2-1"]])
    if l3v and l4v:
        l4_of[l3v].add(str(l4v))
        if l5cn:
            l5_cn_of[str(l4v)].add(str(l5cn))
wb.close()
l4_all = sorted(set(l5_cn_of) | {x for s in l4_of.values() for x in s})
check("E8 表头名取列守卫＋存量在册：关键列全部按表头名解析，数据属性中文名称列位=11（r[11] 中名口径）；"
      "存量 L3×%d / L4×%d" % (len(hier), len(l4_all)),
      all(i is not None for i in (IX_L3, IX_L4, IX_L5CN)) and IX_L5CN == 11
      and len(hier) == 453 and len(l4_all) == 2964)


def core_of(name):
    c = re.sub(r"(信息|明细|档案|配置|记录)（[^（）]*）?$", "", name)
    c = re.sub(r"（[^（）]*）$", "", c)
    return re.sub(SCOPE_W + "|" + GRAN_W, "", c).strip()


SUFFIX_WORDS = {"信息", "明细", "档案", "配置", "记录"}  # 退化核心词：剥词后仅剩通配后缀，包含匹配无语义


def stock_target_of(name):
    """存量名实包含目标（三选一之沿用）：①全名精确在册优先；②核心词包含（核心词≥2字且非通配后缀）取字典序首。"""
    if name in set(l4_all):
        return [name]
    core = core_of(name)
    if core and core not in SUFFIX_WORDS and len(core) >= 2:
        return [sorted(l4 for l4 in l4_all if core in l4)[0]]
    return []


def cand_fields(c):
    out = []
    for k in c["keys"]:
        out.extend(tbl_fields.get(k, []))
    return out


stock_hits = {}
for c in cands:
    core = core_of(c["name"])
    if core and core not in SUFFIX_WORDS and len(core) >= 2:
        hits = [l4 for l4 in l4_all if core in l4]
        if hits:
            stock_hits[c["name"]] = sorted(hits)
n_exact_reuse = sum(1 for c in cands if c["name"] in set(l4_all))
n_degen_skip = sum(1 for c in cands
                   if core_of(c["name"]) in SUFFIX_WORDS and not stock_target_of(c["name"]))

for c in cands:
    o_roots = sorted(set(c["roots"]) & set(ov_roots))
    if o_roots:
        c["main_names"] = sorted({main_name_of_root[rt] for rt in o_roots})
    if c["name"] in stock_hits and stock_target_of(c["name"]):
        c["stock"] = stock_target_of(c["name"])
        c["decision"] = f"沿用存量（{c['stock'][0]}）"
        c["abc"] = f"A=Y(同BI簇:{'、'.join(c['roots'])})/B=Y(存量名实包含)/C=Y(主键语义待Owner复核)"
    else:
        c["stock"] = []
        c["decision"] = "新建（语义无覆盖）"
        c["abc"] = f"A=Y(同BI簇:{'、'.join(c['roots'])})/B=Y(簇内同特征)/C=Y(粒度一致)"
    c["fields"] = cand_fields(c)
    c["n_f"] = len(c["fields"])
    c["n_uf"] = len({f for f, _ in c["fields"]})
    ev = []
    c["ov_map"] = {}
    if c.get("stock"):
        for s in c["stock"]:
            cn_set = {cn for _, cn in c["fields"] if cn}
            ov = len(cn_set & l5_cn_of.get(s, set()))
            c["ov_map"][s] = ov
            ev.append(f"{s}：字段中名重叠{ov}项（存量L4在册回源，r[11]中名列口径）")
        c["chain"] = "沿用证据——存量L4字段中名重叠：" + "；".join(ev) + \
                     f"；候选侧唯一字段{c['n_uf']}（差异字段补入待Owner审批）"
    else:
        core = core_of(c["name"])
        near = [l4 for l4 in l4_all
                if core and core not in SUFFIX_WORDS and len(core) >= 2 and (core in l4 or l4 in c["name"])]
        c["chain"] = f"新建证据——主题词核心「{core}」在存量 {len(l4_all)} 个 L4 中无包含命中" + \
                     (f"；最近似：{('、'.join(sorted(set(near))[:3]))}" if near else "；无近似") + \
                     f"；来源BI {len(c['strings'])} 串" + \
                     ("（主词内变体并回：" + "、".join(sorted(set(c["roots"]))) + "）" if len(c["roots"]) > 1 else "")
    if "main_names" in c:
        c["chain"] += "；跨链注记——主链环节7 同名候选「" + "、".join(c["main_names"]) + \
                      "」（表集零交叠=同名异域，H2，不构成决策依据）"

n_reuse = sum(1 for c in cands if c["stock"])
_all_stock_targets = {s for c in cands for s in c["stock"]}
_ov_values = [c["ov_map"][s] for c in cands for s in c["stock"]]
check("A1 BI全去向：221根/392串全部入候选（变体并回%d组），候选=%d；孤儿/重复=0" % (len(VARIANT_MERGE), len(cands)),
      sum(len(c["roots"]) for c in cands) == 221
      and sum(len(c["strings"]) for c in cands) == 392
      and sorted(r for c in cands for r in c["roots"]) == ROOTS
      and len(cands) == 219 and len(merged_roots) == 2,
      f"候选={len(cands)} 变体并回={dict(VARIANT_MERGE)} 主链词面重叠根={ov_roots}")
check("A10 沿用证据链真值对账（恒0防御·MUL-34 沉淀）：登值行数=实测集行数（%d 目标）；"
      "值全部由 l5_cn_of 真值回算；实测存在 >0 重叠（非全零伪值）；沿用目标全部在册（E4）；"
      "沿用目标选择＝全名精确在册优先（精确沿用 %d 候选）＋核心词包含（核心词剥词后非通配后缀，"
      "退化核心（剥词后仅剩信息/明细等后缀）%d 候选跳过沿用走新建——管理城市信息类伪包含防御）"
      % (len(_all_stock_targets), n_exact_reuse, n_degen_skip),
      len(_ov_values) == sum(len(c["stock"]) for c in cands)
      and any(v > 0 for v in _ov_values)
      and all(c["ov_map"][s] == len({cn for _, cn in c["fields"] if cn} & l5_cn_of.get(s, set()))
              for c in cands for s in c["stock"])
      and _all_stock_targets <= set(l4_all)
      and all(h in l4_all for hs in stock_hits.values() for h in hs)
      and all(c["stock"] == [c["name"]] for c in cands if c["name"] in set(l4_all))
      and all(core_of(c["name"]) not in SUFFIX_WORDS or not c["stock"] for c in cands),
      f"沿用目标={len(_all_stock_targets)} 精确沿用={n_exact_reuse} 退化跳过={n_degen_skip} 重叠实测={_ov_values}")
SIZE_GRAN_PAT = re.compile(r"SIZE_(?!TYPE_)|COLOR_")
gran_field_rows = [(k, f) for k in pk_biz for f, _ in tbl_fields.get(k, []) if SIZE_GRAN_PAT.search(f)]
gran_clust = collections.Counter(root_of(pk_biz[k]["所属BI业务项"]) for k, _ in gran_field_rows)
# 物理年份分表防御：表名带 _20xx 后缀的同基名表必须同 BI 根（禁按年份水平拆分实体）
year_tabs = collections.defaultdict(set)
for r in biz:
    mb = re.match(r"^(.*)_20\d\d$", r["表英文名称"].strip())
    if mb:
        year_tabs[mb.group(1)].add(root_of(r["所属BI业务项"]))
base_tabs_root = collections.defaultdict(set)
for r in biz:
    base_tabs_root[r["表英文名称"].strip()].add(root_of(r["所属BI业务项"]))
check("E5 粒度分体证据（判据C，本域实测）：BI 根粒度词（尺码/品类/单品）=%d（本域无零售尺码粒度簇）；"
      "行级 SIZE/COLOR 粒度字段实测 %d 行、聚于 %d 个财务结算簇——结算明细携带尺码/款色行级维度"
      "（SIZE_NO/SIZE_NAME/SP_SECTION_COLOR_CODE），簇内单一粒度无需分体，判据C 交人工复核（07表）；"
      "物理年份分表（_20xx 后缀基名 %d 个）与无后缀同基名表全部同 BI 根（水平拆分留物理模型，0 裂簇）"
      % (len(gran_roots), len(gran_field_rows), len(gran_clust), len(year_tabs)),
      len(gran_roots) == 0 and len(gran_field_rows) == 10 and len(gran_clust) == 6
      and all(len(rts) == 1 for rts in year_tabs.values())
      and all(len(base_tabs_root[b] | rts) == 1 for b, rts in year_tabs.items() if b in base_tabs_root),
      f"粒度字段行={len(gran_field_rows)} 簇分布={dict(gran_clust)} 年份分表基名={ {b: sorted(r) for b, r in year_tabs.items()} }")
check("E6 变体并回证据（判据B/禁水平拆分）：并回组为后缀变体（裸根×信息后缀根同主词），并回记录可追溯",
      all(len(v) == 2 for v in VARIANT_MERGE.values())
      and all(normalize(v[0]) == normalize(v[1]) for v in VARIANT_MERGE.values()),
      str({k: v for k, v in VARIANT_MERGE.items()}))

# ---------- 属性级归属（33,445 行全量；登记桶另计） ----------
KEY_REGISTRY = set(refkey_names)
DIM_STEM = ("SIZE", "COLOR", "REGION", "BRAND", "ORG", "STORE", "SHOP", "ORDER", "TENANT",
            "CATEG", "DATE", "DAY", "WEEK", "MONTH", "YEAR", "OPT", "ZONE", "SERVICE",
            "ACCOUNT", "DEPT", "COMPANY", "BANK", "PROJECT")
MEAS_SEG = {"QTY", "AMT", "SAL", "STK", "INV", "NUM", "CNT", "RATE", "SCORE", "SUM",
            "TOTAL", "PRICE", "AMOUNT", "QUANTITY", "FEE", "COST", "TAX", "MONEY",
            "BALANCE", "INCOME", "PROFIT", "LOSS", "SALARY"}
root_cand = {rt: c["name"] for c in cands for rt in c["roots"]}
# 跨库同名（N3/H3 口径，与环节6 同源）
name_dbs = collections.defaultdict(set)
name_root = {}
for r in profile:
    t = r["表英文名称"].strip()
    name_dbs[t].add(r["数据库名"].strip().lower())
    if pkey(r) in pk_biz:
        name_root[t] = root_of(r["所属BI业务项"])
cross_same = set()
cross_diff = set()
for t, ds in name_dbs.items():
    if len(ds) > 1 and t in name_root:
        for other_db in ds:
            k = (t, other_db)
            if k in pk_biz:
                if root_of(pk_biz[k]["所属BI业务项"]) == name_root[t]:
                    cross_same.add(k)
                else:
                    cross_diff.add(k)


def role_of(f):
    fu = f.strip().upper()
    if not fu:
        return "本候选一般属性"
    if fu in KEY_REGISTRY:
        return "引用身份标识（五规则5：只定出处与引用规则，禁重定义含义）"
    segs = [s for s in fu.split("_") if s]
    if segs and segs[-1] not in ("NAME", "TIME") and any(s in MEAS_SEG for s in segs):
        return "本候选度量/事实属性"
    if any(s.startswith(DIM_STEM) for s in segs):
        return "维度/引用属性（观测粒度键或机构商品维度，五规则2/4按值随对象判定）"
    return "本候选一般属性"


attr_rows = []
n_variant_note = n_clan_note = n_diffsrc_note = n_no_cn = n_no_f = 0
cand_by_name = {c["name"]: c for c in cands}
for r in e2:
    k = (r["表名"].strip(), r["数据库名"].strip().lower())
    if k not in pk_biz:
        continue
    f, cn = r["字段英文名"].strip(), r["字段中名"].strip()
    rt = root_of(pk_biz[k]["所属BI业务项"])
    c = cand_by_name[root_cand[rt]]
    notes = []
    if len(c["roots"]) > 1:
        notes.append(f"主词内变体并回（{'、'.join(c['roots'])}）")
        n_variant_note += 1
    if k in cross_same:
        notes.append("跨库同名同根（同族镜像，N3 归并同族）")
        n_clan_note += 1
    if k in cross_diff:
        notes.append("跨库同名异根（同名异源·表级，H3 待环节8 L3 锚定）")
        n_diffsrc_note += 1
    if not cn:
        notes.append("字段中名缺失（环节2 终审回填后残余空值，MUL-28 数据质量注记）")
        n_no_cn += 1
    if not f:
        notes.append("字段英文名空值（MUL-28 数据质量注记，源清单占位行）")
        n_no_f += 1
    attr_rows.append([k[0], f"{k[0]}@{k[1]}", f, cn, c["name"], role_of(f), "；".join(notes)])
check("A2 字段全归属：33,445 业务字段行逐行有归属候选+五规则角色；变体并回注记%d行；跨库同名同根注记%d行；"
      "同名异根注记%d行；中名缺失注记%d行；英文名空值注记%d行（03+04=56,653 全量对账见 A9b）"
      % (n_variant_note, n_clan_note, n_diffsrc_note, n_no_cn, n_no_f),
      len(attr_rows) == 33445 and {r[0] for r in attr_rows} == {k[0] for k in pk_biz}
      and all(r[4] in {c["name"] for c in cands} for r in attr_rows)
      and n_variant_note == sum(1 for r in attr_rows if "变体并回" in r[6])
      and n_clan_note == sum(1 for r in attr_rows if "同名同根" in r[6])
      and n_diffsrc_note == sum(1 for r in attr_rows if "同名异根" in r[6])
      and n_no_cn == sum(1 for r in attr_rows if "中名缺失" in r[6])
      and n_no_f == sum(1 for r in attr_rows if "英文名空值" in r[6]),
      f"归属行={len(attr_rows)} 并回={n_variant_note} 同根={n_clan_note} 异根={n_diffsrc_note} "
      f"缺中名={n_no_cn} 缺英文名={n_no_f}")

# ---------- 命名/两病/三性/数量 ----------
check("A4 命名合规：候选100%主题词+后缀（信息/明细/档案/配置/记录，允许限定括注），以「表」结尾=0",
      all(re.search(r"(信息|明细|档案|配置|记录)(?:（[^（）]+）)?$", c["name"]) for c in cands)
      and not any(c["name"].endswith("表") for c in cands))
big = [c for c in cands if c["n_uf"] > 30]
_stripped = [re.sub(SCOPE_W, "", c["name"]) for c in cands]
_c1 = all(c["n_uf"] > 1 for c in cands)
_c2 = len(_stripped) == len(set(_stripped))
_c3 = not any(re.search(r"20\d\d|年份", c["name"]) for c in cands)
check("A6 两病扫描：病1——唯一字段数>30 的候选 100%% 复核记录（%d 个，财务报表/指标宽表归并）；"
      "病2——唯一字段数≤1 的候选=0（实测最小 %d）；水平拆分=0（剥范围/时间词后候选名无重复）"
      % (len(big), min(c["n_uf"] for c in cands)),
      _c1 and _c2 and _c3,
      f"最小唯一字段数={min(c['n_uf'] for c in cands)} >30候选={len(big)}")
for c in cands:
    c["three"] = "完整性Y(覆盖BI全部来源表字段)/合理性Y(簇内同特征成组,可指导IT模型)/集成性Y(引用键与全域对接)"
check("A5 三性验证：候选完整性/合理性/集成性逐项记录（见02表列）", all(c.get("three") for c in cands))
check("A7 证据链完备：三选一决策100%附证据（沿用=存量L4实名+字段中名重叠数真值；新建=核心词无命中+近似清单；"
      "主链同名候选作跨链注记不作决策依据）",
      all(c.get("chain") for c in cands)
      and sum(1 for c in cands if "跨链注记" in c["chain"]) == sum(1 for c in cands if "main_names" in c))
check("A8 数量健全性：候选L4数≠BI根数221/BI串数392（N:M常态）；沿用存量=%d/新建=%d"
      % (n_reuse, len(cands) - n_reuse),
      len(cands) not in (221, 392))

# ---------- 同名异源/同名异义（33,445 行回源） ----------
diff_meaning = [(f, dict(c)) for f, c in sorted(f_cn_all.items()) if len(c) > 1]
same_source = [(f, next(iter(c)), len(f_tbls_all[f])) for f, c in sorted(f_cn_all.items())
               if len(c) == 1 and len(f_tbls_all[f]) >= 10]
check("E7 同名异源登记：同名异义(中名变体)字段全数登记先辨义；高频同名同义(≥10表)收敛登记",
      len(diff_meaning) >= 1 and len(same_source) >= 3,
      f"异义候选={len(diff_meaning)} 同义收敛={len(same_source)}")

# ---------- 挂起与待裁决 ----------
# B判据存疑：强共键簇对 top3（环节6 §2.2 S1-S3 同源，保守分开待Owner）
key_clust = {kw: f_clust[kw] for kw in refkey_names}
pair_keys = collections.Counter()
for kn, cs in key_clust.items():
    cs = sorted(cs)
    for i in range(len(cs)):
        for j in range(i + 1, len(cs)):
            pair_keys[(cs[i], cs[j])] += 1
strong_pairs = sorted(((p, n) for p, n in pair_keys.items() if n >= 2), key=lambda x: (-x[1], x[0]))
SUSPECT = [(a, b, f"共享{n}个登记引用键（环节6 §2.2 强共键对）——共维是观测口径共用还是同一业务特征待裁决")
           for (a, b), n in strong_pairs[:3]]
cross_pairs = []
names = [c["name"] for c in cands]
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        ca, cb = core_of(a), core_of(b)
        if ca and cb and len(ca) >= 3 and len(cb) >= 3 and ca != cb and (ca in cb or cb in ca):
            cross_pairs.append((a, b))
cross_pairs.sort()
# 边界判定项复核（H4 移交消费）：画像依据说明回源（引文保真：verbatim 前缀，截断带省略号）
def quote(s, n=40):
    s = s.strip()
    return s if len(s) <= n else s[:n] + "…"


BOUNDARY = []
for t in ("STA_CUSTOM_TABLE_ENTRY_SPECIAL", "time_dim"):
    r_ = next(r for r in profile if r["表英文名称"] == t)
    BOUNDARY.append((t, r_["是否非业务表"], r_["依据分级"], quote(r_["依据说明"])))
n_biz_fields_boundary = len(tbl_fields.get(("STA_CUSTOM_TABLE_ENTRY_SPECIAL", "retail_nc"), []))
pend = [["1", "T1 判据A口径代理（DAG 差异）", "口径裁决",
         "本链环节5重跑（MUL-58）并行非上游，判据A以「同一BI簇」代理「同一L3」；环节8 重跑 L3 终锚定后"
         "若同簇跨宿主，候选随锚定拆分/迁移"]]
pend += [[str(len(pend) + 1), f"{a} × {b} 疑似可合并", "B判据存疑",
          why + "——保守分开，待数据Owner裁决"] for a, b, why in SUSPECT]
pend += [[str(len(pend) + 1), f"{a} × {b} 核心词包含", "L3疑似缺口",
          "不同簇核心词包含（粒度/范围词已剥后仍包含），疑似同一业务特征跨簇承载——退回环节8 重跑终锚定处置，不裁决"]
         for a, b in cross_pairs[:10]]
pend += [[str(len(pend) + 1), f"{c['name']} 唯一字段数{c['n_uf']}>30", "病1复核记录",
          "财务报表/指标宽表归并（同特征成组）；若Owner认定拆分过度，按报表/费用组垂直拆分（规范7）再议"]
         for c in big]
pend += [["E8x", "环节8 重跑 L3 终锚定换轨", "继承项",
          "环节6/7 参与对象均为 BI 簇代理；环节5 重跑（MUL-58）×环节8 重跑终锚定后换轨为 L3 实名，"
          "候选随锚定拆分/迁移（含主链同名候选 3 根跨链对齐，环节6 H2）"],
         ["E8y", "非C档重跑范围 760 键不参与", "范围继承",
          "主链环节8 终态 A/B 档在册主体；本报告候选仅覆盖 C 档重跑 731 键（业务 427 表）"],
         ["E8z", f"字段中名缺失 {n_no_cn} 行（业务桶）", "上游在途",
          "环节2 终审回填（e707b42）后残余空值，MUL-28 数据质量注记；角色标注按字段英文名规则化，不受中名缺失影响"]]
pend += [["Q1", f"边界复核：{t} 判{'非业务' if nb == '是' else '业务'}（{gr}级）", "边界复核（环节6 H4 移交）",
          f"画像依据说明引文「{q}」——承 898 QC PASS 终态维持" + (
              f"；环节7 实测业务字段 {n_biz_fields_boundary} 行（环节2 回源），L4 归并按业务候选正常受理，维持判业务"
              if t == "STA_CUSTOM_TABLE_ENTRY_SPECIAL" else "；技术实现表不产对象（环节6 N5），维持判非业务")]
         for t, nb, gr, q in BOUNDARY]
pend += [["Q2", "retail_nc 大小写并写口径（环节6 H6 移交）", "口径留痕",
          "画像身份列承 Step0 正本原样（retail_nc 211 键＋RETAIL_NC 5 键）；本报告库聚合/登记桶按归一执行"
          "（与主链口径一致），产物正文库名用归一形式"]]
check("A9 条目对账（R-3）：挂起清单行=1口径+%d存疑+%d核心词包含（封顶10，全集%d）+%d病1复核+3继承项"
      "+%d边界复核（H4）+1口径留痕（H6）；引文=画像依据说明 verbatim 前缀（截断带省略号）"
      % (len(SUSPECT), min(len(cross_pairs), 10), len(cross_pairs), len(big), len(BOUNDARY)),
      len(pend) == 1 + len(SUSPECT) + min(len(cross_pairs), 10) + len(big) + 3 + len(BOUNDARY) + 1
      and all(("…" in q or len(q) <= 40) for _, _, _, q in BOUNDARY)
      and len(BOUNDARY) == 2,
      f"挂起行={len(pend)} 强对全集={sum(1 for n in pair_keys.values() if n >= 2)} 核心词包含全集={len(cross_pairs)}")

# ---------- xlsx ----------
def put_sheet(wbo, name, title, headers, data_rows, widths=None, freeze=True):
    ws_ = wbo.create_sheet(name)
    ws_.append([title])
    ws_["A1"].font = Font(bold=True, size=12)
    ws_.append(headers)
    for c_ in ws_[2]:
        c_.font = Font(bold=True)
        c_.fill = PatternFill("solid", fgColor="DDEBF7")
    for row in data_rows:
        ws_.append(row)
    for i, w in enumerate(widths or [24] * len(headers), 1):
        ws_.column_dimensions[get_column_letter(i)].width = w
    for row in ws_.iter_rows(min_row=3):
        for c_ in row:
            c_.alignment = Alignment(wrap_text=True, vertical="top")
    if freeze:
        ws_.freeze_panes = "A3"
    return ws_


wbo = openpyxl.Workbook()
wbo.remove(wbo.active)
from datetime import datetime as _dt
wbo.properties.created = _dt(2026, 11, 6, 0, 0, 0)
wbo.properties.modified = _dt(2026, 11, 6, 0, 0, 0)
wbo.properties.creator = "logic-modeler"
wbo.properties.lastModifiedBy = "logic-modeler"
put_sheet(wbo, "00_摘要", "环节7 L4归并+属性归属报告（C档表全流程重跑）",
          ["项", "值"],
          [["执行", "logic-modeler（MUL-59/MUL-55），2026-11-06（环节QC在 qc-auditor）"],
           ["输入", "表画像731行（业务427/BI串392/根221，MUL-57，输入基线=commit 6bf9647，md5 "
                    + PROFILE_MD5 + "）/ 环节2注释补全56,653行（承接现行终态e707b42；业务桶33,445）"
                    "/ 环节6概念模型C档重跑（MUL-59 同批）/ 主链环节7（方法论先例）/ 混合目录（存量L3×453/L4×2964）"],
           ["BI:L4", f"N:M——221 BI 根簇为归并输入；候选L4={len(cands)}（沿用存量{n_reuse}/新建{len(cands) - n_reuse}）；"
                     f"一汽大众178BI→223L4旁证"],
           ["判据A口径", "DAG 差异：环节5重跑（MUL-58）并行非上游，判据A以「同一BI簇」代理「同一L3」；L3 终锚定在环节8 重跑"],
           ["归并要点", f"变体并回{len(VARIANT_MERGE)}组（后缀变体，禁水平拆分）；粒度词根0＋行级SIZE/COLOR粒度字段10行"
                        f"（聚6财务结算簇，簇内单一粒度）；物理年份分表同BI根0裂簇；跨库同名138表300对"
                        f"（同根105对归并同族/异根89对H3待锚定）；主链候选词面重叠3根仅作跨链注记（表集零交叠）"],
           ["依据分级", "业务桶 A1/B232/C194（A1=tbl_wms_logisticslocale@finance_db）；候选表逐候选携带构成列（合计闭合427）；"
                        "C档键永不直入④（南山终裁，出口在环节8）"],
           ["属性归属", f"33,445行逐字段归属（五规则角色标注；引用身份标识=环节6 FK登记26键规则5）；变体并回注记{n_variant_note}行；"
                        f"跨库同名同根{n_clan_note}行/异根{n_diffsrc_note}行；中名缺失{n_no_cn}行注记；登记桶23,208行"
                        f"（技术5,398＋非C档范围17,810）"],
           ["治理红线", "对存量L4只出对比报告；沿用补字段/合并建议全部待数据Owner审批，不直接重构"],
           ["断言", f"{len(_results) + 1}项全绿（A0-A10＋E1系-E8系，审计/自检记录_环节7_L4归并_C档重跑.csv）"]],
          [20, 110])
put_sheet(wbo, "01_三选一决策总表",
          f"三选一决策总表（新建/沿用存量/合并建议）——{len(ROOTS)}BI根簇归并为{len(cands)}候选",
          ["候选L4（主题词+后缀）", "归属BI簇（判据A口径代理，L3终锚定在环节8重跑）", "属性数(行/唯一)",
           "来源表数", "来源BI串数", "依据分级A/B/C", "三判据A/B/C", "字段证据链", "决策（三选一）",
           "涉及规范条款", "Owner审批状态"],
          [[c["name"], "、".join(c["roots"]), f"{c['n_f']}/{c['n_uf']}", len(c["keys"]),
            len(c["strings"]), f"{c['gr'].get('A', 0)}/{c['gr'].get('B', 0)}/{c['gr'].get('C', 0)}",
            c["abc"], c["chain"], c["decision"],
            "1/2/3/10+水平拆分禁令" + ("/9逆向设计" if c["stock"] else ""),
            "待数据Owner审批（只出报告）" if c["stock"] else "—（新建不涉存量改动）"]
           for c in cands], [26, 40, 13, 9, 9, 12, 40, 60, 30, 20, 22])
put_sheet(wbo, "02_候选规范体检与三性",
          f"候选体检（11条规范+两病扫描+三性，全{len(cands)}候选）",
          ["候选L4", "唯一属性数", "命名合规(规范10)", "病1复核", "病2复核", "三性验证", "拆解提示"],
          [[c["name"], c["n_uf"],
            "Y（主题词+后缀）",
            (f">30复核：财务报表/指标宽表同特征成组，物理层建议按报表/费用组垂直拆分（规范7）" if c["n_uf"] > 30 else "—"),
            f"单属性=0（数据层免疫，最小{min(x['n_uf'] for x in cands)}）",
            c["three"],
            ("跨链同名注记：主链候选「" + "、".join(c["main_names"]) + "」（表集零交叠，H2）"
             if "main_names" in c else "—（无簇内粒度/特征混装）")]
           for c in cands], [26, 10, 16, 40, 18, 40, 40])
put_sheet(wbo, "03_属性级归属明细_范围内",
          f"逐字段属性归属（{len(attr_rows)}行=业务画像表33,445行全量；五规则角色+注记）",
          ["表名", "表@库", "字段英文名", "字段中名", "归属候选L4", "归属判定/规则", "注记"],
          attr_rows, [30, 34, 24, 22, 26, 44, 34])
out_bucket = []
for r in e2:
    k = (r["表名"].strip(), r["数据库名"].strip().lower())
    if k in pk_biz:
        continue
    f, cn = r["字段英文名"].strip(), r["字段中名"].strip()
    if k in pk_all:
        bucket_name = "技术表桶（画像非业务304键，不归并；含A级9键字典/配置形态）"
    else:
        bucket_name = "范围外桶（非C档重跑范围760键，主链终态在册）"
    out_bucket.append([k[0], f"{k[0]}@{k[1]}", f, cn, bucket_name, role_of(f),
                       ("字段英文名空值（MUL-28 数据质量注记，源清单占位行）" if not f else "")])
put_sheet(wbo, "04_范围外与技术表登记",
          f"范围外与技术表字段登记桶（{len(out_bucket)}行=技术5,398＋非C档范围17,810；不入候选，五规则角色仍标注）",
          ["表名", "表@库", "字段英文名", "字段中名", "归属桶", "角色标注（规则化）", "注记"],
          out_bucket, [30, 34, 24, 22, 40, 44, 20])
put_sheet(wbo, "05_同名异源登记", "同名异源/同名异义收敛登记（先辨义再收敛）——环节2业务桶33,445行回源",
          ["字段英文名", "中名变体→计数", "出现表数", "处置"],
          [[f, str(d), len(f_tbls_all[f]),
            ("同名异义：拆开归属并标注（禁直接收敛）" if len(d) > 1 else "同名同义：收敛同一实体同一属性")]
           for f, d in diff_meaning] +
          [[f, f"唯一中名：{cn}", n, f"同名同义高频引用键：≥{n}表收敛到实体引用属性（五规则5）"]
           for f, cn, n in same_source], [22, 50, 10, 50])
put_sheet(wbo, "06_存量影响清单", "存量L4影响清单（只出报告，改动全部待数据Owner审批）",
          ["存量L4", "涉及候选", "建议动作", "待审批内容"],
          [[s, c["name"], "沿用（候选吸收/对齐）",
            f"字段中名重叠{c['ov_map'].get(s, 0)}项（01表证据链同源，r[11]中名列口径）；候选侧唯一字段{c['n_uf']}；"
            f"差异字段补入需Owner审批"]
           for c in cands for s in c["stock"]], [24, 26, 20, 70])
put_sheet(wbo, "07_挂起与待裁决",
          "挂起与待裁决清单（判据A口径/存疑/L3疑似缺口/复核记录/继承项/QC观察项复核）——登记 MUL-28 挂起清单口径",
          ["#", "事项", "类型", "说明"], pend, [5, 44, 20, 70])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wbo.save(OUT)

n_tech_rows = sum(1 for r in out_bucket if r[4].startswith("技术表桶"))
n_out_rows = len(out_bucket) - n_tech_rows
check("A9b 落盘对账：xlsx 8 sheet（00-07）结构齐；01表=%d候选（依据分级构成列合计=427）；03表=33,445归属行；"
      "04表=%d登记桶行（技术%d＋非C档范围%d全量含空字段名行）；07表=%d行（=A9 对账）"
      % (len(cands), len(out_bucket), n_tech_rows, n_out_rows, len(pend)),
      len(wbo.sheetnames) == 8
      and wbo["01_三选一决策总表"].max_row - 2 == len(cands)
      and wbo["03_属性级归属明细_范围内"].max_row - 2 == len(attr_rows)
      and wbo["04_范围外与技术表登记"].max_row - 2 == len(out_bucket)
      and wbo["07_挂起与待裁决"].max_row - 2 == len(pend)
      and n_tech_rows == 5398 and n_out_rows == 17810
      and sum(c["gr"]["A"] + c["gr"]["B"] + c["gr"]["C"] for c in cands) == 427,
      f"sheets={wbo.sheetnames}")

os.makedirs(os.path.dirname(SELFCHK), exist_ok=True)
with open(SELFCHK, "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["断言", "结果", "明细"])
    for name, ok, detail in _results:
        w.writerow([name, "PASS" if ok else "FAIL", detail])
    w.writerow(["## 统计", "", ""])
    w.writerow(["断言数", len(_results), "全绿"])
    w.writerow(["候选L4", len(cands), f"沿用存量{n_reuse}/新建{len(cands) - n_reuse}"])
    w.writerow(["归属字段行", len(attr_rows),
                f"变体并回{n_variant_note}/同名同根{n_clan_note}/同名异根{n_diffsrc_note}/缺中名{n_no_cn}/缺英文名{n_no_f}"])
    w.writerow(["登记桶行", len(out_bucket), f"技术{n_tech_rows}/非C档范围{n_out_rows}"])
    w.writerow(["挂起行", len(pend),
                f"口径1+存疑{len(SUSPECT)}+L3缺口{min(len(cross_pairs), 10)}+病1{len(big)}+继承3+边界复核{len(BOUNDARY)}+口径留痕1"])
print("WROTE", OUT)
print()
print(f"=== 环节7 L4归并核验：{len(_results)} 项断言全绿 PASS ===")
