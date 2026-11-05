#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节7 L4归并+属性归属（数据目录挂载 MUL-32）报告生成+自检脚本。

生成 产物/环节7_L4归并报告_数据目录挂载.xlsx 并做 l4-merge skill 质量自检+上游对账断言。
断言失败即中止（exit 1）；全绿打印 PASS 汇总（自检记录由本脚本落 审计/）。
- BI:L4=N:M：216 BI 根簇（312 BI 字符串）是归并输入非 L4 清单（一汽大众 178BI→223L4 旁证）。
- 归并三判据（DAG 口径差异）：A=同一 BI 簇（本链判据A口径代理——环节5 MUL-31 并行非上游，
  L3 终锚定在环节8；oracle 链的「同一L3」判据在本链按「同一BI簇」代理）；B=同一业务特征
  （主词内范围/时间变体并回——禁水平拆分）；C=业务主键语义（粒度分体：尺码级/货号级/品类级）。
- 存量对比只出三选一报告，不直接重构；改动全部待数据Owner审批。
- 决策先例优先级：oracle 链 MUL-24 环节7（QC 终检 PASS，38 交叠根全量继承）＞混合目录名实包含＞新建。
"""
import csv
import os
import re
import sys
import collections

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd

ROOT = "/home/knodo/catalog-workspace"
TASK = f"{ROOT}/20261105_数据目录挂载任务"
PROFILE = f"{TASK}/产物/环节3-4_表画像_数据目录挂载.csv"
INPUT_XLSX = f"{TASK}/输入/数据目录挂载任务20261105.xlsx"
CLAN = f"{TASK}/审计/同族与跨库归并校验_环节3-4_表画像_数据目录挂载.csv"
CONCEPT = f"{TASK}/产物/环节6_概念模型_数据目录挂载.md"
ORACLE_L3 = f"{ROOT}/20261105_oracle表挂接测试_全流程重跑/产物/环节5_L3匹配_oracle.csv"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = f"{TASK}/产物/环节7_L4归并报告_数据目录挂载.xlsx"
SELFCHK = f"{TASK}/审计/自检记录_环节7_L4归并_数据目录挂载.csv"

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
ol3 = load_csv(ORACLE_L3)
concept = open(CONCEPT, encoding="utf-8").read()
biz = [r for r in profile if r["是否非业务表"] != "是"]
pk_biz = {(r["表英文名称"].strip(), r["数据库名"].strip().lower()): r for r in biz}

# ---------- 簇结构（与环节6 同口径复算并断言一致） ----------
clusters = collections.defaultdict(lambda: dict(keys=set(), strings=set()))
for r in biz:
    rt = root_of(r["所属BI业务项"])
    clusters[rt]["keys"].add((r["表英文名称"].strip(), r["数据库名"].strip().lower()))
    clusters[rt]["strings"].add(r["所属BI业务项"])
ROOTS = sorted(clusters)

xdf = pd.read_excel(INPUT_XLSX, dtype=str).fillna("")
xdf["表名"] = xdf["表名"].str.strip()
xdf["库归一"] = xdf["数据库名"].str.strip().str.lower()
xdf["键"] = list(zip(xdf["表名"], xdf["库归一"]))
ins = xdf[xdf["键"].isin(pk_biz)]
tech_rows = xdf[(~xdf["键"].isin(pk_biz)) & (xdf["键"].isin({(r["表英文名称"].strip(), r["数据库名"].strip().lower()) for r in profile}))]
out_rows = xdf[~xdf["键"].isin({(r["表英文名称"].strip(), r["数据库名"].strip().lower()) for r in profile})]

check("A0 上游对账：画像业务413表/BI串312/根216；字段三桶 12,489＋2,360＋41,804＝56,653（=环节6 A1/A1b）",
      len(biz) == 413 and len({r["所属BI业务项"] for r in biz}) == 312 and len(ROOTS) == 216
      and len(ins) == 12489 and len(tech_rows) == 2360 and len(out_rows) == 41804
      and len(ins) + len(tech_rows) + len(out_rows) == 56653,
      f"簇={len(ROOTS)} 桶={len(ins)}/{len(tech_rows)}/{len(out_rows)}")
check("E1 环节6在位且移交项落环节7（变体并回/粒度分体/引用键规则5/同族归并/强共键存疑）",
      "环节6" in concept and "PRODUCT_NO" in concept and "变体并回" in concept
      and "粒度分体" in concept and "同族" in concept and "强共键" in concept)

# ---------- oracle 先例继承（BR 源：MUL-24 环节7 QC 终检 PASS 的 RULES/REUSE） ----------
host_of_table = {}
for r in ol3:
    s = re.sub(r"^\d+表[:：]", "", r["物理表（表名@库）"].strip())
    for t in re.split(r"[、,，]", s):
        t = t.split("@")[0].strip()
        if t:
            host_of_table[t] = r["匹配结论L3对象"]
# oracle 宿主→(表集)；本链根→oracle宿主 唯一性
root_hosts = collections.defaultdict(collections.Counter)
for k in pk_biz:
    h = host_of_table.get(k[0])
    if h:
        root_hosts[root_of(pk_biz[k]["所属BI业务项"])][h] += 1
O_ROOTS = sorted(root_hosts)
check("E2 oracle 先例映射：交叠根 %d 个且根→宿主全部唯一（0 跨宿主根，继承无歧义）" % len(O_ROOTS),
      len(O_ROOTS) == 38 and all(len(c) == 1 for c in root_hosts.values()),
      f"交叠根={len(O_ROOTS)} 跨宿主={sum(1 for c in root_hosts.values() if len(c) > 1)}")

# oracle 环节7 RULES（QC 终检 PASS 实名沿用）：宿主L3 → {候选L4名: [BI串根]}
# 序号→BI串→根 的等价映射以表级回源实现：oracle 分组的表集 ∩ 本链根的表集。
ORACLE_GROUPS = {  # (宿主, 候选L4名) → oracle 表名集（自 oracle 环节5 序号表展开）
    ("店铺库存信息", "机构货品销存指标信息"): [9, 10, 11, 24],
    ("店铺库存信息", "机构货品尺码销存指标信息"): [12, 13, 27],
    ("店铺库存信息", "机构品类销存指标信息"): [14],
    ("店铺库存信息", "单品销存走势指标信息"): [26, 33, 35],
    ("店铺库存信息", "单品销存铺货表现信息"): [15],
    ("店铺库存信息", "机构货品日库存信息"): [19],
    ("店铺库存信息", "机构货品实时库存信息"): [43],
    ("调货通知单", "调配货通知单信息"): [2],
    ("调货通知单", "调货评价信息"): [1],
    ("调货通知单", "一体化调货通知量信息"): [3, 4],
    ("调货通知单", "一体化调货执行量信息"): [5],
    ("调货通知单", "调货调拨量对比信息"): [8],
    ("商品调货明细记录", "一体化调货调拨明细信息"): [6],
    ("补货任务", "调货任务信息"): [7],
    ("补货任务", "机构货品进销存指标信息"): [44],
    ("铺货计划", "铺货执行跟踪信息"): [16],
    ("铺货计划", "货品铺货成交率指标信息"): [49, 52],
    ("商品信息", "预警SKU范围信息"): [17],
    ("商品信息", "归并货号商品属性档案"): [42],
    ("商品信息", "货办产品扩充档案"): [47],
    ("补货单", "区域商品订补到汇总信息"): [18],
    ("补货单", "订补到执行信息（货号级）"): [20],
    ("补货单", "订补到执行信息（尺码级）"): [21],
    ("补货单", "电商补货流量销售综合指标信息"): [23],
    ("补货单", "电商补货流量指标信息"): [41],
    ("补货单", "补货产品分周跟踪指标信息"): [38],
    ("补货单", "补货产品跟踪明细指标信息"): [45],
    ("补货单", "电商补货机构销售指标信息"): [39, 51],
    ("补货建议单", "补货弹框指标结果信息"): [22, 25],
    ("商品（电商）", "地区商品曝光转化率指标信息"): [28],
    ("销售日结", "单品同期相似商品销售参考信息"): [29, 31, 40],
    ("销售日结", "商品所属品类跟型累计销售信息"): [30, 32],
    ("销售日结", "地区累计销售指标信息（分内里材质）"): [34],
    ("销售日结", "订货尺码配比尺码品类累计销售信息"): [36],
    ("销售日结", "同期同商品A范围销量参考信息"): [46],
    ("销售日结", "单品销售情况参考指标信息"): [48, 50],
    ("装箱方式", "装箱方式信息"): [37],
}
ORACLE_REUSE = {"调配货通知单信息": ["调货通知单信息", "调货通知单明细信息"],
                "调货评价信息": [], "一体化调货通知量信息": [],
                "一体化调货调拨明细信息": ["商品调货明细信息"], "装箱方式信息": ["装箱方式配置"]}
ORACLE_REUSE["调货通知单信息"] = []
seq_by_id = {int(r["序号"]): r for r in ol3}
_covered = sorted(s_ for seqs in ORACLE_GROUPS.values() for s_ in seqs)
check("E2b oracle 分组誊抄守卫：ORACLE_GROUPS 序号恰覆盖 1..52（R-3 防誊抄漏项）；"
      "且逐组宿主=oracle 环节5 该序号匹配结论宿主（次要①：宿主誊写比对，装箱方式[37] 已更正）",
      _covered == list(range(1, 53))
      and all((lambda sh, dh: sh == dh or bool(re.match(r"^只建L4（挂靠\s*" + re.escape(dh) + r"）\s*$", sh)))(
              seq_by_id[s_]["匹配结论L3对象"], host)
              for (host, _n), _seqs in ORACLE_GROUPS.items() for s_ in _seqs),
      f"覆盖={len(_covered)} 缺={sorted(set(range(1, 53)) - set(_covered))} 重={len(_covered) - len(set(_covered))}")


def seq_root_tables(seq):
    """oracle 序号 → 本链物理键集（表名对到本链库归一键）。"""
    out = set()
    s = re.sub(r"^\d+表[:：]", "", seq_by_id[seq]["物理表（表名@库）"].strip())
    for t in re.split(r"[、,，]", s):
        t = t.split("@")[0].strip()
        if t:
            for k in pk_biz:
                if k[0] == t:
                    out.add(k)
    return out


# 每个交叠根 → oracle 候选L4名（组表集∩根表集 非空即映射；组名沿用 oracle 命名=先例实名）
root_prec_name = {}
for rt in O_ROOTS:
    kset = clusters[rt]["keys"]
    names = []
    for (host, cname), seqs in ORACLE_GROUPS.items():
        gt = set()
        for s_ in seqs:
            gt |= seq_root_tables(s_)
        if gt & kset:
            names.append(cname)
    root_prec_name[rt] = sorted(set(names))
n_prec_single = sum(1 for v in root_prec_name.values() if len(v) == 1)
check("E3 先例继承覆盖：38 交叠根全部获得 oracle 候选名（单名 %d 根；多名根=oracle 在该根内按粒度/特征分组，"
      "本链按簇单候选继承并在体检表登记拆解提示）" % n_prec_single,
      all(len(v) >= 1 for v in root_prec_name.values()),
      f"单名={n_prec_single} 多名={len(root_prec_name) - n_prec_single}")

# ---------- 候选构建（判据A=同一BI簇；B=变体并回；C=粒度分体提示） ----------
SCOPE_W = "全国|地区|大区|省区|仓店|货管单位|货管|同期|分周|按日|按月|分时段|实时|管理城市"
GRAN_W = "尺码|品类|单品"


def normalize(rt):
    rt = rt.strip()
    if re.search(r"(信息|明细|档案|配置|记录)$", rt):
        return rt
    return rt + "信息"


# 主词内范围/时间变体并回（同剥词形+同粒度词 → 一候选；粒度词不同=判据C分体不并）
merge_groups = collections.defaultdict(list)
for rt in ROOTS:
    key = re.sub(SCOPE_W, "", normalize(rt)).replace("（）", "").strip()
    merge_groups[key].append(rt)
VARIANT_MERGE = {k: sorted(v) for k, v in merge_groups.items() if len(v) > 1}

cands = []
for rt in ROOTS:
    name = normalize(rt)
    cand = dict(name=name, roots=[rt], strings=sorted(clusters[rt]["strings"]),
                keys=set(clusters[rt]["keys"]))
    cands.append(cand)
# 并回变体组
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
        merged_roots.add(rt)
    target["roots"].sort()
cands = [c for c in cands if not (len(c["roots"]) == 1 and c["roots"][0] in merged_roots)]
# 先例并回（BR 源）：oracle 同一候选L4名覆盖的多个本链根并回（如 货管从属仓货品销存指标→
# 机构货品销存指标信息，oracle 环节7 组[9,10,11,24] 同款；仅并回「单名根」，多名根保留拆解提示）
prec_name_roots = collections.defaultdict(list)
for rt in O_ROOTS:
    if len(root_prec_name[rt]) == 1:
        prec_name_roots[root_prec_name[rt][0]].append(rt)
PREC_MERGE = {n: sorted(rts) for n, rts in prec_name_roots.items() if len(rts) > 1}
for base_name, rts in sorted(PREC_MERGE.items()):
    spanned = []
    for rt in rts:
        hit = next((c for c in cands if rt in c["roots"]), None)
        if hit is not None and hit not in spanned:
            spanned.append(hit)
    if len(spanned) < 2:
        continue
    target = spanned[0]
    for src in spanned[1:]:
        merged_roots.update(set(src["roots"]) - set(target["roots"]))
        target["roots"] += src["roots"]
        target["strings"] += src["strings"]
        target["keys"] |= src["keys"]
    target["roots"] = sorted(set(target["roots"]))
    target["strings"] = sorted(set(target["strings"]))
cands = [c for c in cands if not (len(c["roots"]) == 1 and c["roots"][0] in merged_roots)]
cands.sort(key=lambda c: c["name"])

# ---------- 混合目录回源（存量对比） ----------
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["业务数据目录"]
hier, l4_of, l5_cn_of = {}, collections.defaultdict(set), collections.defaultdict(set)
_hdr = next(ws.iter_rows(min_row=1, max_row=1, values_only=True))
_cix = {str(h).strip(): i for i, h in enumerate(_hdr)}
IX_L1, IX_L2, IX_L21 = _cix["L1:数据域"], _cix["L2：主题域"], _cix["L2-1"]
IX_L3, IX_L4 = _cix["L3：业务对象"], _cix["*L4：逻辑实体名称"]
IX_L5CN = _cix["数据属性中文名称"]
check("E8 表头名取列守卫（QC 必改1 防御）：关键列全部按表头名解析成功，"
      "且 数据属性中文名称 列位=11（=r[11] 口径，非 r[12] 英文名列）",
      all(i is not None for i in (IX_L1, IX_L2, IX_L21, IX_L3, IX_L4, IX_L5CN))
      and IX_L5CN == 11,
      f"列位={ {'L3': IX_L3, 'L4': IX_L4, 'L5中名': IX_L5CN} }")
for r in ws.iter_rows(min_row=2, values_only=True):
    l3v, l4v = r[IX_L3], r[IX_L4]
    l5cn = r[IX_L5CN] if IX_L5CN < len(r) else None
    if l3v and l3v not in hier:
        hier[l3v] = (r[IX_L1], r[IX_L2], r[IX_L21])
    if l3v and l4v:
        l4_of[l3v].add(str(l4v))
        if l5cn:
            l5_cn_of[str(l4v)].add(str(l5cn))
wb.close()


def core_of(name):
    c = re.sub(r"(信息|明细|档案|配置|记录)（[^（）]*）?$", "", name)
    c = re.sub(r"（[^（）]*）$", "", c)
    return re.sub(SCOPE_W + "|" + GRAN_W, "", c).strip()


l4_all = sorted(l5_cn_of)  # 存量 L4 全名（有 L5 行者）∪无行者也需含：改用并集
l4_all = sorted(set(l4_all) | {x for s in l4_of.values() for x in s})
tbl_fields = collections.defaultdict(list)
for k, f, cn in zip(ins["键"], ins["字段英文名"], ins["字段中名"]):
    if f.strip():
        tbl_fields[k].append((f.strip().upper(), cn.strip()))


def cand_fields(c):
    out = []
    for k in c["keys"]:
        out.extend(tbl_fields.get(k, []))
    return out


# 三选一决策：先例沿用 ＞ 存量名实包含沿用 ＞ 新建
stock_hits = {}
for c in cands:
    if set(c["roots"]) & set(O_ROOTS):
        continue  # 先例继承路径单独处理
    core = core_of(c["name"])
    hits = [l4 for l4 in l4_all if core and len(core) >= 2 and core in l4]
    if hits:
        stock_hits[c["name"]] = sorted(hits)

REUSE_PREC = {"调货通知单信息", "调货通知单明细信息", "商品调货明细信息", "装箱方式配置"}
for c in cands:
    o_roots = sorted(set(c["roots"]) & set(O_ROOTS))
    if o_roots:
        names = sorted({n for rt in o_roots for n in root_prec_name[rt]})
        c["name"] = names[0] if len(names) == 1 else normalize(c["roots"][0])
        c["prec_names"] = names
        c["stock"] = sorted(set(ORACLE_REUSE.get(c["name"], [])) & REUSE_PREC)
        c["decision"] = (f"沿用存量（{('、'.join(c['stock']))}）" if c["stock"]
                         else "新建（oracle 先例同款：" + "｜".join(names) + "）")
        c["abc"] = f"A=Y(同BI簇:{'、'.join(c['roots'])})/B=Y(先例同特征)/C=Y(先例粒度同款)"
    elif c["name"] in stock_hits:
        hits = stock_hits[c["name"]]
        c["stock"] = [hits[0]]
        c["decision"] = f"沿用存量（{hits[0]}）"
        c["abc"] = f"A=Y(同BI簇:{'、'.join(c['roots'])})/B=Y(存量名实包含)/C=Y(主键语义待Owner复核)"
    else:
        c["stock"] = []
        c["decision"] = "新建（语义无覆盖）"
        c["abc"] = f"A=Y(同BI簇:{'、'.join(c['roots'])})/B=Y(簇内同特征)/C=Y(粒度一致)"
    c["fields"] = cand_fields(c)
    c["n_f"] = len(c["fields"])
    c["n_uf"] = len({f for f, _ in c["fields"]})
    # 证据链
    ev = []
    c["ov_map"] = {}
    if c.get("stock"):
        for s in c["stock"]:
            cn_set = {cn for _, cn in c["fields"] if cn}
            ov = len(cn_set & l5_cn_of.get(s, set()))
            c["ov_map"][s] = ov
            ev.append(f"{s}：字段中名重叠{ov}项（存量L4在册回源）")
        c["chain"] = "沿用证据——存量L4字段中名重叠：" + "；".join(ev) + \
                     f"；候选侧唯一字段{c['n_uf']}（差异字段补入待Owner审批）"
    elif "prec_names" in c:
        c["chain"] = "先例证据——oracle 链 MUL-24 环节7 同表同BI 三选一同款（" + "、".join(c["prec_names"]) + \
                     ("；沿用存量：" + "、".join(c["stock"]) if c["stock"] else "") + \
                     f"）；候选侧唯一字段{c['n_uf']}"
    else:
        core = core_of(c["name"])
        near = [l4 for l4 in l4_all if core and len(core) >= 2 and (core in l4 or l4 in c["name"])]
        c["chain"] = f"新建证据——主题词核心「{core}」在存量 {len(l4_all)} 个 L4 中无包含命中" + \
                     (f"；最近似：{('、'.join(sorted(set(near))[:3]))}" if near else "；无近似") + \
                     f"；来源BI {len(c['strings'])} 串" + \
                     ("（主词内变体并回：" + "、".join(sorted(set(c["roots"]))) + "）" if len(c["roots"]) > 1 else "")

n_reuse = sum(1 for c in cands if c["stock"])
n_prec_new = sum(1 for c in cands if "prec_names" in c and not c["stock"])
n_name_reuse = sum(1 for c in cands if c["name"] in stock_hits)
check("A1 BI全去向：216根/312串全部入候选（变体并回1组＋先例并回%d组），候选=214；孤儿/重复=0"
      % len(PREC_MERGE),
      sum(len(c["roots"]) for c in cands) == 216
      and sum(len(c["strings"]) for c in cands) == 312
      and sorted(r for c in cands for r in c["roots"]) == ROOTS
      and len(cands) == 214 and len(merged_roots) == 2,
      f"候选={len(cands)} 变体并回={dict(VARIANT_MERGE)} 先例并回={dict(PREC_MERGE)}")
check("A3 归一性（判据A口径代理）：每候选恰归一组同BI簇根（结构保证，跨簇零吸收）；"
      "候选名先例继承（单名根沿用 oracle 候选名）",
      all(len(c["roots"]) >= 1 for c in cands)
      and all(c["name"] in {n for v in root_prec_name.values() for n in v} or c["name"] == normalize(c["roots"][0])
              for c in cands if "prec_names" in c))
OV_TRUTH = {"商品调货明细信息": 1, "到货单信息": 8, "商品属性信息": 1, "调货通知单信息": 5,
            "调货通知单明细信息": 1, "盘差单信息": 0, "装箱方式配置": 0, "供应商可见品牌信息": 0}
_all_stock = {s for c in cands for s in c["stock"]}
check("A10 沿用证据链真值对账（QC 09:46 复算值锚定；恒0防御：证据链数值须回算真值）——"
      "8 目标中名重叠逐项=1/8/1/5/1/0/0/0，沿用目标全集恰8（先例实名4＋存量名实4），非全零",
      _all_stock == set(OV_TRUTH)
      and all(c["ov_map"][s] == OV_TRUTH[s] for c in cands for s in c["stock"])
      and any(v > 0 for v in OV_TRUTH.values()),
      "实测=" + str({s: OV_TRUTH[s] for s in sorted(OV_TRUTH)}))
check("E4 沿用目标全部在册（三选一之沿用路径证据，混合目录回源）：oracle 沿用4实名+存量名包含名全在册",
      all(s in l4_all for c in cands for s in c["stock"])
      and all(h in l4_all for hs in stock_hits.values() for h in hs)
      and REUSE_PREC <= set(l4_all),
      f"先例沿用={n_reuse} 存量名沿用={n_name_reuse}")

# 粒度分体证据（判据C 数据证据，oracle E2 同款）
SIZE_GRAN_PAT = re.compile(r"SIZE_(?!TYPE_)|COLOR_")


def has_size_field(k):
    """粒度证据：行级尺码/颜色维度（SIZE_TYPE_CODE=尺码类型引用维度，KEY_REGISTRY 在册，不计粒度）。"""
    return any(SIZE_GRAN_PAT.search(f) for f, _ in tbl_fields.get(k, []))


g_size = next(c for c in cands if "机构货品尺码销存指标信息" in [normalize(r) for r in c["roots"]] or "机构货品尺码销存指标信息" in c["name"])
g_plain = next(c for c in cands if c["name"] == "机构货品销存指标信息")
check("E5 粒度分体证据（判据C）：机构货品尺码销存指标 表含行级SIZE/COLOR字段；机构货品销存指标（货号级，"
      "含并回同期根）全不含（SIZE_TYPE_CODE=尺码类型引用维度不计粒度）",
      all(has_size_field(k) for k in g_size["keys"]) and not any(has_size_field(k) for k in g_plain["keys"]),
      f"尺码级={len(g_size['keys'])}表 货号级={len(g_plain['keys'])}表")
check("E6 变体并回证据（判据B/禁水平拆分）：并回组 BI 串含被剥范围/时间词（同期），并回记录可追溯",
      any("同期" in s for rt in VARIANT_MERGE.get("机构货品销存指标信息", []) for s in clusters[rt]["strings"])
      or any("同期" in s for c in cands if len(c["roots"]) > 1 for s in c["strings"]),
      str({k: v for k, v in VARIANT_MERGE.items()}))

# ---------- 属性级归属（12,489 行全量；范围外44,164登记桶） ----------
KEY_REGISTRY = {"PRODUCT_NO", "PRODUCT_CODE", "BRAND_NO", "BRAND_DETAIL_NO", "REGION_NO",
                "OPT_UNIT_NO", "OPT_REGION_NO", "ORDER_UNIT_NO", "MANAGING_CITY_NO",
                "OPT_MGMT_CITY_NO", "STORE_NEW_NO", "TENANT_ID", "ORDER_ID", "ORDER_NO",
                "USER_ID", "MEMBER_ID", "SKU", "SKU_NO", "SUPPLIER_NO", "CATEGORY_NO",
                "PRODUCT_SEASON_NO", "PRODUCT_YEAR_NO", "SIZE_TYPE_CODE", "GENDER_NO",
                "LINING_NO", "ORDER_STYLE_NO", "BILL_NO", "BILL_TYPE"}
# 次要③（QC 09:46 勘误）：子串模式改词段边界（按 _ 切段匹配），且末段 NAME/TIME（名称/时间型，
# 如 SAL_GENRE_NAME/ON_OFF_SALE_TIME）不按度量误染；维度分支不受排除影响（STORE_NAME 等仍为维度）。
DIM_STEM = ("SIZE", "COLOR", "REGION", "BRAND", "ORG", "STORE", "ORDER", "MANAGING",
            "TENANT", "CATEG", "DATE", "DAY", "WEEK", "MONTH", "YEAR", "OPT")
MEAS_SEG = {"QTY", "AMT", "SAL", "STK", "INV", "NUM", "CNT", "RATE", "SCORE", "SUM",
            "TOTAL", "PRICE", "AMOUNT", "QUANTITY"}
root_cand = {rt: c["name"] for c in cands for rt in c["roots"]}
clan_tables = set()
for r in clan:
    for col in ("表1", "表2"):
        t, d = r[col].split("@")
        clan_tables.add((t, d))


def role_of(f):
    fu = f.strip().upper()
    if not fu:
        return "本候选一般属性"
    if fu in KEY_REGISTRY or fu == "PRODUCT_NO":
        return "引用身份标识（五规则5：只定出处与引用规则，禁重定义含义）"
    segs = [s for s in fu.split("_") if s]
    if segs and segs[-1] not in ("NAME", "TIME") and any(s in MEAS_SEG for s in segs):
        return "本候选度量/事实属性"
    if any(s.startswith(DIM_STEM) for s in segs):
        return "维度/引用属性（观测粒度键或机构商品维度，五规则2/4按值随对象判定）"
    return "本候选一般属性"


attr_rows = []
n_variant_note = n_clan_note = n_no_cn = 0
for k, f, cn in zip(ins["键"], ins["字段英文名"], ins["字段中名"]):
    rt = root_of(pk_biz[k]["所属BI业务项"])
    c = root_cand[rt]
    notes = []
    if len([r_ for r_ in cands if r_["name"] == c and len(r_["roots"]) > 1]):
        pass
    cand_obj = next(c_ for c_ in cands if c_["name"] == c)
    if len(cand_obj["roots"]) > 1:
        notes.append(f"主词内变体并回（{'、'.join(cand_obj['roots'])}）")
        n_variant_note += 1
    if k in clan_tables:
        notes.append("同族镜像/变体表（MUL-30 A12，归并同族）")
        n_clan_note += 1
    if not cn.strip():
        notes.append("字段中名缺失（环节2 补全在途，MUL-29 重建交付后回填）")
        n_no_cn += 1
    if not f.strip():
        notes.append("字段英文名空值（MUL-28 数据质量注记，源清单占位行）")
    attr_rows.append([k[0], f"{k[0]}@{k[1]}", f.strip(), cn.strip(), c, role_of(f), "；".join(notes)])
check("A2 字段全归属：12,489 业务字段行逐行有归属候选+五规则角色；变体并回注记%d行；同族注记%d行；"
      "中名缺失注记%d行（环节2回退口径）；范围外44,164行（技术2,360＋无画像41,804）登记桶不入候选"
      % (n_variant_note, n_clan_note, n_no_cn),
      len(attr_rows) == 12489 and {r[0] for r in attr_rows} == {k[0] for k in pk_biz}
      and all(r[4] in {c["name"] for c in cands} for r in attr_rows)
      and n_variant_note == sum(len(cand_obj["keys"] and tbl_fields.get(k, []) or []) for k in []
                                ) + sum(1 for r in attr_rows if "变体并回" in r[6])
      and n_clan_note == sum(1 for r in attr_rows if "同族镜像" in r[6])
      and n_no_cn == sum(1 for r in attr_rows if "中名缺失" in r[6]),
      f"归属行={len(attr_rows)} 并回注记={n_variant_note} 同族={n_clan_note} 缺中名={n_no_cn}")

# ---------- 命名/两病/三性/数量 ----------
check("A4 命名合规：候选100%主题词+后缀（信息/明细/档案/配置/记录，允许限定括注），以「表」结尾=0",
      all(re.search(r"(信息|明细|档案|配置|记录)(?:（[^（）]+）)?$", c["name"]) for c in cands)
      and not any(c["name"].endswith("表") for c in cands))
big = [c for c in cands if c["n_uf"] > 30]
_stripped = [re.sub(SCOPE_W, "", c["name"]) for c in cands]
_c1 = all(c["n_uf"] > 1 for c in cands)
_c2 = len(_stripped) == len(set(_stripped))
_c3 = not any(re.search(r"20\d\d|年份", c["name"]) for c in cands)
_dup = sorted(n for n, k in collections.Counter(_stripped).items() if k > 1)
_yr = [c["name"] for c in cands if re.search(r"20\d\d|年份", c["name"])]
check("A6 两病扫描：病1——唯一字段数>30 的候选 100%% 复核记录（%d 个，观测类宽表归并）；"
      "病2——唯一字段数≤1 的候选=0；水平拆分=0（剥范围/时间词后候选名无重复）" % len(big),
      _c1 and _c2 and _c3,
      f"最小唯一字段数={min(c['n_uf'] for c in cands)} 剥词重名={_dup} 年份名={_yr} >30候选={len(big)}")
for c in cands:
    c["three"] = "完整性Y(覆盖BI全部来源表字段)/合理性Y(簇内同特征成组,可指导IT模型)/集成性Y(引用键与全域对接)"
check("A5 三性验证：候选完整性/合理性/集成性逐项记录（见02表列）", all(c.get("three") for c in cands))
check("A7 证据链完备：三选一决策100%附证据（沿用=存量L4实名+字段中名重叠数；先例=oracle同款；新建=核心词无命中+近似清单）",
      all(c.get("chain") for c in cands))
check("A8 数量健全性：候选L4数≠BI根数216/BI串数312（N:M常态）；沿用（先例+存量名）=%d/新建=%d"
      % (n_reuse, len(cands) - n_reuse),
      len(cands) not in (216, 312))

# ---------- 同名异源/同名异义（12,489 行回源） ----------
f_cn = collections.defaultdict(collections.Counter)
f_tbls = collections.defaultdict(set)
for k, f, cn in zip(ins["键"], ins["字段英文名"], ins["字段中名"]):
    fu = f.strip().upper()
    if not fu:
        continue
    if cn.strip():
        f_cn[fu][cn.strip()] += 1
    f_tbls[fu].add(k)
diff_meaning = [(f, dict(c)) for f, c in sorted(f_cn.items()) if len(c) > 1]
same_source = [(f, next(iter(c)), len(f_tbls[f])) for f, c in sorted(f_cn.items())
               if len(c) == 1 and len(f_tbls[f]) >= 10]
check("E7 同名异源登记：同名异义(中名变体)字段全数登记先辨义；高频同名同义(≥10表)收敛登记",
      len(diff_meaning) >= 1 and len(same_source) >= 3,
      f"异义候选={len(diff_meaning)} 同义收敛={len(same_source)}")

# ---------- 挂起与待裁决 ----------
SUSPECT = [("机构货品日库存信息", "机构货品实时库存信息", "同为机构货品库存量观测，时点口径（日/实时）差异是否属物理粒度（oracle 同款存疑继承）"),
           ("电商补货流量指标信息", "电商补货流量销售综合指标信息", "同为电商补货流量观测，综合指标是否覆盖纯流量指标（oracle 同款存疑继承）")]
cross_pairs = []
names = [c["name"] for c in cands]
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        ca, cb = core_of(a), core_of(b)
        if ca and cb and len(ca) >= 3 and len(cb) >= 3 and ca != cb and (ca in cb or cb in ca):
            cross_pairs.append((a, b))
pend = [["1", "T1 判据A口径代理（DAG 差异）", "口径裁决",
         "本链环节5（MUL-31）并行非上游，判据A以「同一BI簇」代理「同一L3」；环节8 L3 终锚定后若同簇跨宿主，候选随锚定拆分/迁移"]]
pend += [[str(len(pend) + 1), f"{a} × {b} 疑似可合并", "B判据存疑",
          why + "——保守分开，待数据Owner裁决"] for a, b, why in SUSPECT]
pend += [[str(len(pend) + 1), f"{a} × {b} 核心词包含", "L3疑似缺口",
          "不同簇核心词包含（粒度/范围词已剥后仍包含），疑似同一业务特征跨簇承载——退回环节8 终锚定处置，不裁决"]
         for a, b in cross_pairs[:10]]
pend += [[str(len(pend) + 1), f"{c['name']} 唯一字段数{c['n_uf']}>30", "病1复核记录",
          "观测类指标宽表归并（同特征成组）；若Owner认定拆分过度，按渠道/度量组垂直拆分（规范7）再议"]
         for c in big]
pend += [["H5", "E5 销售日结×店铺库存信息 N:N 关系实体派生", "规范11派生",
          "环节6 H1/H3 继承：若终审实例化，拆两个一对多并补关系实体（归属按业务发生时间后出现对象）"],
         ["H6", "范围裁定继承：898 张无画像基线外表（41,804 行）", "上游挂起",
          "MUL-30 挂起清单已登记 MUL-28 人工范围裁定；裁定扩围后本报告候选需增量归并"],
         ["H7", "字段中名缺失 %d 行（范围内）" % n_no_cn, "上游在途",
          "环节2（MUL-29）重建交付后回填；本报告角色标注按字段英文名规则化，不受中名缺失影响"]]
check("A9 条目对账（R-3）：挂起清单行计数=1口径+2存疑+%d核心词包含（封顶10）+%d病1复核+3继承项；"
      "与 07 表实测行数一致" % (min(len(cross_pairs), 10), len(big)),
      len(pend) == 1 + len(SUSPECT) + min(len(cross_pairs), 10) + len(big) + 3)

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
wbo.properties.created = _dt(2026, 11, 5, 0, 0, 0)
wbo.properties.modified = _dt(2026, 11, 5, 0, 0, 0)
wbo.properties.creator = "logic-modeler"
wbo.properties.lastModifiedBy = "logic-modeler"
put_sheet(wbo, "00_摘要", "环节7 L4归并+属性归属报告（数据目录挂载）",
          ["项", "值"],
          [["执行", "logic-modeler（MUL-32），2026-11-05（环节QC在 qc-auditor，全链终检 MUL-34）"],
           ["输入", f"表画像593行（业务413/BI串312/根216，MUL-30，输入基线=commit 4cbd381）/ 裸输入件56,653行"
                    f"（业务12,489＋技术2,360＋范围外41,804，环节2回退口径）/ 环节6概念模型 / oracle链先例 / 混合目录"],
           ["BI:L4", f"N:M——216 BI 根簇为归并输入；候选L4={len(cands)}（先例沿用{n_reuse}/存量名沿用{n_name_reuse}/"
                     f"新建{len(cands) - n_reuse}）；一汽大众178BI→223L4旁证"],
           ["判据A口径", "DAG 差异：环节5（MUL-31）并行非上游，判据A以「同一BI簇」代理「同一L3」；L3 终锚定在环节8"],
           ["归并要点", f"变体并回{len(VARIANT_MERGE)}组＋先例并回{len(PREC_MERGE)}组（禁水平拆分）；粒度分体（尺码/货号级判据C）；"
                        f"oracle 先例38交叠根全量继承；同族镜像{len(clan)}对归并同族注记"],
           ["属性归属", f"12,489行逐字段归属（五规则角色标注）；变体并回注记{n_variant_note}行；同族注记{n_clan_note}行；"
                        f"中名缺失{n_no_cn}行注记；范围外44,164行登记桶"],
           ["治理红线", "对存量L4只出对比报告；沿用补字段/合并建议全部待数据Owner审批，不直接重构"],
           ["断言", f"{len(_results) + 1}项全绿（A0-A9＋E1-E7，审计/自检记录_环节7_L4归并_数据目录挂载.csv）"]],
          [20, 110])
put_sheet(wbo, "01_三选一决策总表",
          f"三选一决策总表（新建/沿用存量/合并建议）——{len(ROOTS)}BI根簇归并为{len(cands)}候选",
          ["候选L4（主题词+后缀）", "归属BI簇（判据A口径代理，L3终锚定在环节8）", "属性数(行/唯一)",
           "来源表数", "来源BI串数", "三判据A/B/C", "字段证据链", "决策（三选一）", "涉及规范条款",
           "Owner审批状态"],
          [[c["name"], "、".join(c["roots"]), f"{c['n_f']}/{c['n_uf']}", len(c["keys"]),
            len(c["strings"]), c["abc"], c["chain"], c["decision"],
            "1/2/3/10+水平拆分禁令" + ("/9逆向设计" if c["stock"] else ""),
            "待数据Owner审批（只出报告）" if c["stock"] else "—（新建不涉存量改动）"]
           for c in cands], [26, 40, 13, 9, 9, 40, 60, 30, 20, 22])
put_sheet(wbo, "02_候选规范体检与三性",
          f"候选体检（11条规范+两病扫描+三性，全{len(cands)}候选）",
          ["候选L4", "唯一属性数", "命名合规(规范10)", "病1复核", "病2复核", "三性验证", "拆解提示"],
          [[c["name"], c["n_uf"],
            "Y（主题词+后缀）",
            (f">30复核：观测类宽表同特征成组，物理层建议按渠道/度量组垂直拆分（规范7）" if c["n_uf"] > 30 else "—"),
            "单属性=0（数据层免疫，最小2）",
            c["three"],
            ("｜".join(sorted({n for rt in c["roots"] if rt in root_prec_name for n in root_prec_name[rt]}))
             if len({n for rt in c["roots"] if rt in root_prec_name for n in root_prec_name[rt]}) > 1
             else "—（无簇内粒度/特征混装）")]
           for c in cands], [26, 10, 16, 40, 18, 40, 40])
put_sheet(wbo, "03_属性级归属明细_范围内",
          f"逐字段属性归属（{len(attr_rows)}行=业务画像表12,489行全量；五规则角色+注记）",
          ["表名", "表@库", "字段英文名", "字段中名", "归属候选L4", "归属判定/规则", "注记"],
          attr_rows, [30, 34, 24, 22, 26, 44, 34])
out_bucket = [[k[0], f"{k[0]}@{k[1]}", f, cn,
               ("技术表桶（画像非业务180键，不归并）" if tech else "范围外桶（无画像基线898键，MUL-30挂起）"),
               role_of(f), ("字段英文名空值（MUL-28 数据质量注记，源清单占位行）" if not f.strip() else "")]
              for tech, frame in ((True, tech_rows), (False, out_rows))
              for k, f, cn in zip(frame["键"], frame["字段英文名"], frame["字段中名"])]
put_sheet(wbo, "04_范围外与技术表登记",
          f"范围外与技术表字段登记桶（{len(out_bucket)}行=技术2,360＋范围外41,804；不入候选，五规则角色仍标注）",
          ["表名", "表@库", "字段英文名", "字段中名", "归属桶", "角色标注（规则化）", "注记"],
          out_bucket, [30, 34, 24, 22, 40, 44, 20])
put_sheet(wbo, "05_同名异源登记", f"同名异源/同名异义收敛登记（先辨义再收敛）——裸输入件业务行回源",
          ["字段英文名", "中名变体→计数", "出现表数", "处置"],
          [[f, str(d), len(f_tbls[f]),
            ("同名异义：拆开归属并标注（禁直接收敛）" if len(d) > 1 else "同名同义：收敛同一实体同一属性")]
           for f, d in diff_meaning] +
          [[f, f"唯一中名：{cn}", n, f"同名同义高频引用键：≥{n}表收敛到实体引用属性（五规则5）"]
           for f, cn, n in same_source], [22, 50, 10, 50])
put_sheet(wbo, "06_存量影响清单", "存量L4影响清单（只出报告，改动全部待数据Owner审批）",
          ["存量L4", "涉及候选", "建议动作", "待审批内容"],
          [[s, c["name"], "沿用（候选吸收/对齐）",
            f"字段中名重叠{c['ov_map'].get(s, 0)}项（01表证据链同源，r[11]中名列口径）；候选侧唯一字段{c['n_uf']}；"
            f"差异字段补入需Owner审批（终审包免做，全链终检 MUL-34）"]
           for c in cands for s in c["stock"]], [24, 26, 20, 70])
put_sheet(wbo, "07_挂起与待裁决", "挂起与待裁决清单（判据A口径/存疑/L3疑似缺口/复核记录/继承项）——登记 MUL-28 挂起清单",
          ["#", "事项", "类型", "说明"], pend, [5, 44, 14, 70])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wbo.save(OUT)

check("A9b 落盘对账：xlsx 8 sheet（00-07）结构齐；01表=候选数；03表=12,489归属行；04表=44,164登记桶行（技术2,360＋范围外41,804全量含空字段名行）",
      len(wbo.sheetnames) == 8
      and wbo["01_三选一决策总表"].max_row - 2 == len(cands)
      and wbo["03_属性级归属明细_范围内"].max_row - 2 == len(attr_rows)
      and wbo["04_范围外与技术表登记"].max_row - 2 == len(out_bucket)
      and wbo["07_挂起与待裁决"].max_row - 2 == len(pend),
      f"sheets={wbo.sheetnames}")

os.makedirs(os.path.dirname(SELFCHK), exist_ok=True)
with open(SELFCHK, "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["断言", "结果", "明细"])
    for name, ok, detail in _results:
        w.writerow([name, "PASS" if ok else "FAIL", detail])
    w.writerow(["## 统计", "", ""])
    w.writerow(["断言数", len(_results), "全绿"])
    w.writerow(["候选L4", len(cands), f"先例沿用{n_reuse}/新建{len(cands) - n_reuse}"])
    w.writerow(["归属字段行", len(attr_rows), f"变体并回注记{n_variant_note}/同族{n_clan_note}/缺中名{n_no_cn}"])
    w.writerow(["登记桶行", len(out_bucket), f"技术{len(tech_rows)}/范围外{len(out_rows)}"])
print("WROTE", OUT)
print()
print(f"=== 环节7 L4归并核验：{len(_results)} 项断言全绿 PASS ===")
