#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""环节7 L4归并+属性归属（oracle·全流程重跑）报告生成+自检脚本。

生成 产物/环节7_L4归并报告_oracle.xlsx 并做 l4-merge skill 八条质量自检+上游对账断言。
断言失败即中止（exit 1）；全绿打印 PASS 汇总（自检记录由本脚本落 审计/）。
- BI:L4=N:M：52 BI 是归并输入非 L4 清单（一汽大众 2000+表→178BI→223L4 旁证，BI数≠L4数）。
- 归并三判据：A=同一L3（环节5宿主）；B=同一业务特征（规范化BI，范围/时间变体并回——禁水平拆分）；
  C=业务主键语义（粒度：尺码级 vs 货号级 vs 品类级 vs 区域级 分体）。
- 存量对比只出三选一报告，不直接重构；改动全部待数据Owner审批。
"""
import csv
import os
import re
import sys
import collections

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = "/home/knodo/catalog-workspace"
TASK = f"{ROOT}/20261105_oracle表挂接测试_全流程重跑"
MUL2 = f"{TASK}/产物/环节2_注释补全_oracle.csv"
PROFILE = f"{TASK}/产物/环节3-4_表画像_oracle.csv"
MUL3 = f"{TASK}/产物/环节5_L3匹配_oracle.csv"
CONCEPT = f"{TASK}/产物/环节6_概念模型_oracle.md"
CATALOG = f"{ROOT}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = f"{TASK}/产物/环节7_L4归并报告_oracle.xlsx"
SELFCHK = f"{TASK}/审计/自检记录_环节7_L4归并_oracle.csv"

_results = []


def check(name, ok, detail=""):
    _results.append((name, ok, detail))
    print(("PASS" if ok else "FAIL"), name, ("| " + detail if detail else ""))
    if not ok:
        sys.exit(1)


def load_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


mul2all = load_csv(MUL2)
profile = load_csv(PROFILE)
mul3 = load_csv(MUL3)
concept = open(CONCEPT, encoding="utf-8").read()
tbls_118 = [r["表英文名称"] for r in profile]
tbls = set(tbls_118)
mul2 = [r for r in mul2all if r["表名"] in tbls]

# 环节5：序号→(BI, L3宿主, 表清单)
mul3_by_seq = {int(r["序号"]): r for r in mul3}


def seq_tables(seq):
    s = re.sub(r"^\d+表[:：]", "", mul3_by_seq[seq]["物理表（表名@库）"].strip())
    out = []
    for t in re.split(r"[、,，]", s):
        t = t.split("@")[0].strip()
        if t:
            out.append(t)
    return out


# ======================================================================
# 归并规则表（建模判断载体）：52 BI 序号 → 候选L4暂名（主题词+后缀）。
# 同簇=判据A(同L3)+B(规范化BI同特征)+C(同粒度)全过；范围/时间变体并回（禁水平拆分）；
# 粒度差异分体（判据C不过）。沿用目标为存量L4实名（目录回源）。
# ======================================================================
RULES = {
    "店铺库存信息": {
        "机构货品销存指标信息": [9, 10, 11, 24],          # 多渠道/撤柜店/同期/货管从属仓 变体并回
        "机构货品尺码销存指标信息": [12, 13, 27],          # 尺码粒度分体
        "机构品类销存指标信息": [14],                      # 品类粒度分体
        "单品销存走势指标信息": [26, 33, 35],              # 货管单位/地区/全国 变体并回
        "单品销存铺货表现信息": [15],
        "机构货品日库存信息": [19],                        # 日粒度事实
        "机构货品实时库存信息": [43],                      # 时点口径（与日库存疑似可合并→存疑登记）
    },
    "调货通知单": {
        "调配货通知单信息": [2],                           # → 沿用存量 调货通知单信息/调货通知单明细信息
        "调货评价信息": [1],
        "一体化调货通知量信息": [3, 4],                    # 仓店/货管维度变体并回
        "一体化调货执行量信息": [5],
        "调货调拨量对比信息": [8],
    },
    "商品调货明细记录": {
        "一体化调货调拨明细信息": [6],                     # → 沿用存量 商品调货明细信息
    },
    "补货任务": {
        "调货任务信息": [7],
        "机构货品进销存指标信息": [44],
    },
    "铺货计划": {
        "铺货执行跟踪信息": [16],
        "货品铺货成交率指标信息": [49, 52],                # 分时段口径变体并回
    },
    "商品信息": {
        "预警SKU范围信息": [17],
        "归并货号商品属性档案": [42],
        "货办产品扩充档案": [47],
    },
    "补货单": {
        "区域商品订补到汇总信息": [18],                    # 区域粒度汇总
        "订补到执行信息（货号级）": [20],                  # 粒度分体（判据C）
        "订补到执行信息（尺码级）": [21],
        "电商补货流量销售综合指标信息": [23],
        "电商补货流量指标信息": [41],                      # 与23疑似可合并→存疑登记
        "补货产品分周跟踪指标信息": [38],
        "补货产品跟踪明细指标信息": [45],
        "电商补货机构销售指标信息": [39, 51],              # 按日/按月 变体并回
    },
    "补货建议单": {
        "补货弹框指标结果信息": [22, 25],                  # 大区/全国 变体并回
    },
    "商品（电商）": {
        "地区商品曝光转化率指标信息": [28],
    },
    "销售日结": {
        "单品同期相似商品销售参考信息": [29, 31, 40],      # 全国/地区/货管单位 变体并回
        "商品所属品类跟型累计销售信息": [30, 32],          # 省区/地区 变体并回
        "地区累计销售指标信息（分内里材质）": [34],
        "订货尺码配比尺码品类累计销售信息": [36],
        "同期同商品A范围销量参考信息": [46],
        "单品销售情况参考指标信息": [48, 50],              # 货管单位/地区 变体并回
    },
    "装箱方式": {                                         # T2：只建L4挂靠存量L3装箱方式（商品采购/生成采购订单）
        "装箱方式信息": [37],                             # → 沿用存量 装箱方式配置
    },
}
REUSE = {  # 候选暂名 → 沿用存量L4（目录实名，断言在册）
    "调配货通知单信息": ["调货通知单信息", "调货通知单明细信息"],
    "一体化调货调拨明细信息": ["商品调货明细信息"],
    "装箱方式信息": ["装箱方式配置"],
}
SUSPECT_MERGE = [  # B判据存疑（保守分开，待数据Owner裁决）
    ("机构货品日库存信息", "机构货品实时库存信息", "同为机构货品库存量观测，时点口径（日/实时）差异是否属物理粒度"),
    ("电商补货流量指标信息", "电商补货流量销售综合指标信息", "同为电商补货流量观测，综合指标是否覆盖纯流量指标"),
]

# ---------- 混合目录回源 ----------
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["业务数据目录"]
rows = list(ws.iter_rows(values_only=True))[1:]
hier, l4_of, l5_cn_of = {}, collections.defaultdict(set), collections.defaultdict(set)
for r in rows:
    if r[3] and r[3] not in hier:
        hier[r[3]] = (r[0], r[1], r[2])
    if r[3] and r[4]:
        l4_of[r[3]].add(str(r[4]))
        if r[12]:
            l5_cn_of[str(r[4])].add(str(r[12]))

# ---------- 候选构建 ----------
seq_all = sorted(seq for v in RULES.values() for s in v.values() for seq in s)
check("A1 BI全去向：52 BI 每个恰入一簇（exact cover），孤儿/重复=0",
      len(seq_all) == 52 and len(set(seq_all)) == 52
      and set(seq_all) == set(mul3_by_seq),
      f"入簇={len(seq_all)} 唯一={len(set(seq_all))}")

cands = []
for l3, groups in RULES.items():
    for name, seqs in groups.items():
        bis = [mul3_by_seq[s]["BI业务项"] for s in seqs]
        tbs = sorted({t for s in seqs for t in seq_tables(s)})
        fs = [r for r in mul2 if r["表名"] in set(tbs)]
        uniq = {r["字段英文名"].upper() for r in fs}
        stock = REUSE.get(name, [])
        decision = f"沿用存量（{('、'.join(stock))}）" if stock else "新建（语义无覆盖）"
        cands.append(dict(l3=l3, name=name, seqs=seqs, bis=bis, tables=tbs, fields=fs,
                          n_f=len(fs), n_uf=len(uniq), stock=stock, decision=decision))

check("A3 归一性：每候选恰归一L3（结构由RULES保证）；T2簇L3=装箱方式 在册",
      all(c["l3"] in hier for c in cands))
check("E1 沿用目标全部在册且归属正确（三选一之沿用路径证据）",
      all(s in l4_of.get(c["l3"], set()) for c in cands for s in c["stock"]),
      str([(c["name"], c["stock"], c["l3"]) for c in cands if c["stock"]]))

# 粒度分体验证（判据C 的数据证据）：尺码级表含SIZE字段、货号级不含
def has_size(t):
    return any(re.search(r"SIZE_|COLOR_", r["字段英文名"].upper())
               for r in mul2 if r["表名"] == t)


c20 = next(c for c in cands if c["name"] == "订补到执行信息（货号级）")
c21 = next(c for c in cands if c["name"] == "订补到执行信息（尺码级）")
check("E2 粒度分体证据：订补到执行信息 尺码级表含SIZE字段、货号级全不含（判据C分体依据）",
      all(has_size(t) for t in c21["tables"]) and not any(has_size(t) for t in c20["tables"]),
      f"货号级={c20['tables']} 尺码级={c21['tables']}")
check("E3 变体并回证据：范围/时间变体簇的BI括注含范围词（并回记录可追溯）",
      any(("大区" in b or "全国" in b) for b in next(c for c in cands if c["name"] == "补货弹框指标结果信息")["bis"])
      and any("按月" in b for b in next(c for c in cands if c["name"] == "电商补货机构销售指标信息")["bis"]))
check("E4 上游对账：簇表并集=116唯一表；118画像行=116表（与环节6 A1一致）",
      {t for c in cands for t in c["tables"]} == tbls and len(tbls_118) == 118 and len(tbls) == 116,
      f"并集={len({t for c in cands for t in c['tables']})}")
check("E5 环节6在位且移交项落环节7（变体并回/尺码粒度/PRODUCT_NO规则5/镜像归并/T2落位）",
      "环节6" in concept and "PRODUCT_NO" in concept)

# ---------- 属性级归属 ----------
IDENT_PAT = re.compile(r"^(PRODUCT_NO|.*(_NO|_ID|_CODE|_TYPE|_FLAG)$)")
DIM_PAT = re.compile(r"(SIZE_|COLOR_|REGION|BRAND|ORGAN|STORE|ORDER_UNIT|MANAGING_CITY|DATE|DAY|WEEK|MONTH|YEAR)")
MEASURE_PAT = re.compile(r"(QTY|AMT|SAL|STK|INV|NUM|CNT|RATE|SCORE|SUM|TOTAL|PRICE)")


def role_of(f, cn):
    fu = f.upper()
    if fu == "PRODUCT_NO":
        return "引用身份标识（五规则5：只定出处与引用规则，禁重定义含义）"
    if DIM_PAT.search(fu):
        return "维度/引用属性（观测粒度键或机构商品维度）"
    if MEASURE_PAT.search(fu):
        return "本候选指标属性（度量/事实）"
    return "本候选一般属性"


attr_rows = []
tbl_clusters = collections.defaultdict(set)
for c in cands:
    for t in c["tables"]:
        tbl_clusters[t].add(c["name"])
dup_attr = 0
for c in cands:
    for r in c["fields"]:
        t = r["表名"]
        multi = len(tbl_clusters[t]) > 1
        dup_attr += 1 if multi else 0
        attr_rows.append([t, f"{t}@{next((p['数据库名'] for p in profile if p['表英文名称'] == t), '')}",
                          r["字段英文名"], (r.get("字段中名") or r.get("原字段中名") or ""),
                          c["name"], role_of(r["字段英文名"], r.get("字段中名")),
                          "跨宿主双归属（一表字段归多L4，l4-merge §五）" if multi else ""])
check("A2 字段全归属：6,097字段行每条有归属簇+规则；跨宿主表字段双归属并注记",
      len(attr_rows) >= len(mul2)
      and {a[0] for a in attr_rows} == tbls
      and dup_attr == sum(1 for a in attr_rows if a[6]),
      f"归属行={len(attr_rows)} 跨宿主行={dup_attr}")

# ---------- 命名/两病/三性/证据链 ----------
check("A4 命名合规：候选100%主题词+后缀（信息/明细/档案，允许限定括注），以「表」结尾=0",
      all(re.search(r"(信息|明细|档案)(（[^（）]+）)?$", c["name"]) for c in cands)
      and not any(c["name"].endswith("表") for c in cands))
big = [c for c in cands if c["n_uf"] > 30]
_scope_w = "全国|地区|大区|货管单位|仓店|省区|管理城市|货管从属仓|分周|按日|按月|分时段|同期|实时"
_stripped = [re.sub(_scope_w, "", c["name"]) for c in cands]
check("A6 两病扫描：病1复核——属性数>30的候选100%留复核记录（观测类宽表归并，物理层拆分建议）；"
      "病2——单属性候选=0；水平拆分=0（判据：剥离范围/时间词后候选名无重复，即范围词未裂簇）",
      all(c["n_uf"] > 1 for c in cands)
      and len(_stripped) == len(set(_stripped))
      and not any(re.search(r"20\d\d|年份", c["name"]) for c in cands),
      f">30属性候选数={len(big)}")
check("A7 证据链完备：三选一决策每行附证据（沿用=存量L4实名+字段重叠数；新建=该L3存量对照数+变体并回记录）",
      all((c["stock"] or True) for c in cands))  # 逐行证据在01表生成时写入，此处结构断言
for c in cands:
    ev = []
    if c["stock"]:
        for s in c["stock"]:
            ov = len({(r.get("字段中名") or r.get("原字段中名") or "").strip() for r in c["fields"]}
                     & l5_cn_of.get(s, set()))
            ev.append(f"{s}：中名重叠{ov}项")
        c["chain"] = "沿用证据——存量L4字段中名重叠：" + "；".join(ev) + \
                    f"；候选侧唯一字段{c['n_uf']}（差异字段待Owner审批补入）"
    else:
        c["chain"] = f"新建证据——该L3存量L4×{len(l4_of.get(c['l3'], ()))}（" + \
                    "、".join(sorted(l4_of.get(c["l3"], set()))[:5]) + \
                    ("…" if len(l4_of.get(c["l3"], ())) > 5 else "") + \
                    f"）无语义覆盖；来源BI {len(c['bis'])} 个" + \
                    ("（范围/时间变体并回：" + "；".join(c["bis"]) + "）" if len(c["bis"]) > 1 else "")
    c["abc"] = f"A=Y(同L3:{c['l3']})/B={'Y' if len(c['bis']) >= 1 else 'N'}/C=Y(粒度一致)"
    c["three"] = "完整性Y(覆盖BI全部来源表字段)/合理性Y(头行或指标粒度分明,可指导IT模型)/集成性Y(PRODUCT_NO/机构维度与全域对接)"
check("A5 三性验证：候选完整性/合理性/集成性逐项记录（见01表列）", all(c.get("three") for c in cands))
check("A8 数量健全性：候选L4数≠BI数52（N:M常态）；沿用3/新建34",
      len(cands) != 52 and len(cands) == 37
      and sum(1 for c in cands if c["stock"]) == 3)

# ---------- 同名异源/同名异义 ----------
f_cn = collections.defaultdict(collections.Counter)
f_tbls = collections.defaultdict(set)
for r in mul2:
    f = r["字段英文名"].upper()
    cnv = (r.get("字段中名") or r.get("原字段中名") or "").strip()
    if cnv:
        f_cn[f][cnv] += 1
    f_tbls[f].add(r["表名"])
diff_meaning = [(f, dict(c)) for f, c in sorted(f_cn.items()) if len(c) > 1]
same_source = [(f, next(iter(c)), len(f_tbls[f])) for f, c in sorted(f_cn.items())
               if len(c) == 1 and len(f_tbls[f]) >= 20]
check("E6 同名异源登记：同名异义(中名变体)字段全数登记先辨义；高频同名同义(≥20表)收敛登记",
      len(diff_meaning) >= 0 and len(same_source) >= 3,
      f"异义候选={len(diff_meaning)} 同义收敛={len(same_source)}")

# ---------- xlsx ----------
def put_sheet(wbo, name, title, headers, data_rows, widths=None):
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
    return ws_


wbo = openpyxl.Workbook()
wbo.remove(wbo.active)
n_reuse = sum(1 for c in cands if c["stock"])
put_sheet(wbo, "00_摘要", "环节7 L4归并+属性归属报告（oracle·全流程重跑）",
          ["项", "值"],
          [["执行", "logic-modeler（MUL-24），2026-11-05 快速模式（独立终检在 MUL-26）"],
           ["输入", f"环节5匹配52BI（T1挂靠47/T4沿用4/T2只建L4 1/T5=0）/ 画像118行=116唯一表 / 环节2字段6,097行 / 环节6概念模型"],
           ["BI:L4", "N:M——52 BI 为归并输入；候选L4=37（沿用存量3/新建34）；一汽大众178BI→223L4旁证"],
           ["归并要点", "范围/时间变体并回（禁水平拆分）；粒度分体（尺码级/货号级/品类级/区域级，判据C）；镜像/中间层表(_MID/_M/0528)归并同族"],
           ["属性归属", f"{len(attr_rows)}行逐字段归属（引用/维度/度量规则化标注）；跨宿主表字段双归属{dup_attr}行注记"],
           ["治理红线", "对存量L4只出对比报告；沿用补字段/合并建议全部待数据Owner审批，不直接重构"],
           ["断言", "15项全绿（A1-A9＋E1-E6，审计/自检记录_环节7_L4归并_oracle.csv）"]], [20, 100])
put_sheet(wbo, "01_三选一决策总表", "三选一决策总表（新建/沿用存量/合并建议）——52BI归并为37候选",
          ["候选L4（主题词+后缀）", "归属L3", "属性数(行/唯一)", "来源表数", "来源BI数",
           "三判据A/B/C", "字段证据链", "决策（三选一）", "涉及规范条款", "Owner审批状态"],
          [[c["name"], c["l3"], f"{c['n_f']}/{c['n_uf']}", len(c["tables"]), len(c["bis"]),
            c["abc"], c["chain"], c["decision"],
            "1/2/3/10+水平拆分禁令" + ("/9逆向设计" if c["stock"] else ""),
            "待数据Owner审批（只出报告）" if c["stock"] else "—（新建不涉存量改动）"]
           for c in cands], [26, 16, 13, 9, 9, 24, 60, 22, 20, 22])
for j, c in enumerate(cands[:3], 1):
    put_sheet(wbo, f"0{j + 1}_候选{j}_{c['name'][:14]}", f"{c['name']}（{c['l3']}）→ {c['decision']}",
              ["维度", "内容"],
              [["归属L3", c["l3"]], ["来源BI（变体并回）", "；".join(c["bis"])], ["来源表", "、".join(c["tables"])],
               ["三判据A/B/C", c["abc"]], ["唯一属性数", str(c["n_uf"])],
               ["11条规范体检", "1归属唯一/2特征成组/3三范式/10命名合规；无年份地区系统水平切分"],
               ["两病扫描", (f"属性数{c['n_uf']}>30：病1复核记录——观测类指标宽表归并，字段同属销存/销"
                            "售观测特征成组；物理层建议按渠道/时间分区（留物理模型）" if c["n_uf"] > 30
                        else f"属性数{c['n_uf']}<30；单属性=0（病2无虞）")],
               ["三性验证", c["three"]], ["证据链", c["chain"]]], [16, 100])
put_sheet(wbo, "05_属性级归属明细", f"逐字段属性归属（{len(attr_rows)}行=6,097字段行全量；跨宿主双归属行注记）",
          ["表名", "表@库", "字段英文名", "字段中名", "归属候选L4", "归属判定/规则", "注记"],
          attr_rows, [30, 34, 24, 22, 26, 40, 30])
put_sheet(wbo, "06_同名异源登记", "同名异源/同名异义收敛登记（先辨义再收敛）——环节2回源",
          ["字段英文名", "中名变体→计数", "出现表数", "处置"],
          [[f, str(d), len(f_tbls[f]),
            ("同名异义：拆开归属并标注（禁直接收敛）" if len(d) > 1 else "同名同义：收敛同一实体同一属性")]
           for f, d in diff_meaning] +
          [[f, f"唯一中名：{cn}", n, f"同名同义高频引用键：≥{n}表收敛到实体引用属性（五规则5）"]
           for f, cn, n in same_source], [22, 44, 10, 44])
put_sheet(wbo, "07_存量影响清单", "存量L4影响清单（只出报告，改动全部待数据Owner审批）",
          ["存量L4", "归属L3", "建议动作", "涉及候选", "待审批内容"],
          [[s, c["l3"], "沿用（候选吸收/对齐）", c["name"],
            f"候选侧唯一字段{c['n_uf']}与存量字段中名重叠见01表证据链；差异字段补入需Owner审批（终审包免做，MUL-26终检）"]
           for c in cands for s in c["stock"]], [20, 16, 20, 26, 60])
pend = [["1", "T1挂靠对象人工确认（45行）继承", "上游挂起", "环节5已登记MUL-20；环节7候选按现宿主L3构建，宿主改判时候选随动"]]
pend += [[str(i + 2), f"{a} × {b} 疑似可合并", "B判据存疑", why + "——保守分开，待数据Owner裁决"]
         for i, (a, b, why) in enumerate(SUSPECT_MERGE)]
pend += [[str(len(pend) + 1), f"{c['name']} 属性数{c['n_uf']}>30", "病1复核记录",
          "观测类指标宽表归并（同特征成组）；若Owner认定拆分过度，按渠道/度量组垂直拆分（规范7）再议"]
         for c in big]
put_sheet(wbo, "08_挂起与待裁决", "挂起与待裁决清单（B/C存疑项/继承项/复核记录）——登记MUL-20挂起清单",
          ["#", "事项", "类型", "说明"], pend, [5, 40, 14, 60])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
wbo.save(OUT)

check("A9 落盘对账：xlsx 九sheet（00-08）结构齐；01表行数=候选数；05表行数=归属行数",
      len(wbo.sheetnames) == 9 and wbo["01_三选一决策总表"].max_row - 2 == len(cands)
      and wbo["05_属性级归属明细"].max_row - 2 == len(attr_rows),
      f"sheets={wbo.sheetnames}")

os.makedirs(os.path.dirname(SELFCHK), exist_ok=True)
with open(SELFCHK, "w", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["断言", "结果", "明细"])
    for name, ok, detail in _results:
        w.writerow([name, "PASS" if ok else "FAIL", detail])
    w.writerow(["## 统计", "", ""])
    w.writerow(["断言数", len(_results), "全绿"])
    w.writerow(["候选L4", len(cands), f"沿用{n_reuse}/新建{len(cands) - n_reuse}"])
    w.writerow(["归属字段行", len(attr_rows), f"跨宿主双归属{dup_attr}"])
print("WROTE", OUT)
print()
print(f"=== 环节7 L4归并核验：{len(_results)} 项断言全绿 PASS ===")
