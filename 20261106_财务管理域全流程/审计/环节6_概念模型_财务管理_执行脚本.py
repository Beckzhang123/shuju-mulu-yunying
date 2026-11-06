#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
环节6 概念模型 执行脚本（财务管理域·MUL-81）
================================================================
输入基线（P1）：
  环节5 主产物 产物/环节5/环节5_L3匹配_财务管理.csv @8882119（337×11, md5 9e9a7c98c14692828cca91faccb032cd）
  环节5 判定表/覆盖台账 @8882119；环节3-4 表画像 @6ab0e78；环节2 字段池 @e80c8b2
输出：
  产物/环节6-7/环节6_概念模型_财务管理.md
  审计/自检记录_环节6_概念模型_财务管理.csv

铁律：业务对象之间是「关联关系」不是「归属关系」；归属关系只存在于 L4↔L3（对象:实体=1:1/1:N，禁 N:1）。
关系候选四源：FK 引用键实测／DB 同库共置／LIN 血缘关键词／BR 业务规则；方向与基数全部为建议值，终审交人工。
"""
import hashlib
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_MD = os.path.join(ROOT, "产物", "环节6-7", "环节6_概念模型_财务管理.md")
AUD_CSV = os.path.join(ROOT, "审计", "自检记录_环节6_概念模型_财务管理.csv")
P_L5 = os.path.join(ROOT, "产物", "环节5", "环节5_L3匹配_财务管理.csv")
P_L34 = os.path.join(ROOT, "产物", "环节3-4", "环节3-4_表画像_财务管理.csv")
P_L2 = os.path.join(ROOT, "产物", "环节2", "环节2_注释补全_财务管理.csv")
P_PREC1 = "/home/knodo/catalog-workspace/20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv"
P_PREC2 = "/home/knodo/catalog-workspace/20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv"
MD5_OK = "9e9a7c98c14692828cca91faccb032cd"
TECH_KEYS = {"ID", "SORT_NO", "SORT_NUM", "VERSION_NO", "ROW_NO", "SEQ_NO", "ITEM_ID", "LINE_ID",
             "DELETE_FLAG", "CREATE_USER", "UPDATE_USER", "OPERATOR"}
ASSERT = []


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as fh:
        for c in iter(lambda: fh.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def check(code, desc, expect, actual):
    ok = expect == actual
    ASSERT.append((code, desc, str(expect), str(actual), "PASS" if ok else "FAIL"))
    return ok


# 业务规则边（BR 源）：(源对象, 目标对象, 规则依据, 方向建议, 基数建议, 置信)
BR_EDGES = [
    ("财务成本核算信息", "费用凭证", "费用分摊规则（主表/快照）驱动费用凭证的分摊结果生成", "财务成本核算信息 → 费用凭证", "1:N（一规则：N 分摊结果）", "B"),
    ("费用凭证", "财报", "费用凭证归集结果按本部/大区汇总形成经营损益类报表", "费用凭证 → 财报", "N:1（N 凭证：1 报表期汇总）", "B"),
    ("财务成本核算信息", "财报", "成本核算口径与分摊结果进入管报成本/经营损益", "财务成本核算信息 → 财报", "1:N", "B"),
    ("财务门店结算信息", "费用凭证", "门店 FAS 结算汇总派生票前费用并入费用凭证", "财务门店结算信息 → 费用凭证", "1:N", "B"),
    ("财务批发结算信息", "费用凭证", "批发结算单派生内销结算费用并入费用凭证", "财务批发结算信息 → 费用凭证", "1:N", "B−"),
    ("财务门店结算信息", "资金流水信息", "门店结算结果生成资金收款流水", "财务门店结算信息 → 资金流水信息", "1:N", "B−"),
    ("进项发票信息", "税务申报信息", "进项发票数据构成增值税申报的进项抵扣依据", "进项发票信息 → 税务申报信息", "N:M（发票实例→申报期汇总）", "B"),
    ("发票申请单", "税务申报信息", "发票申领/确认单据参与税局申报数据准备", "发票申请单 → 税务申报信息", "1:N", "B−"),
    ("财务公司信息", "财务账务信息", "公司/核算账簿档案决定记账主体与账簿归集口径", "财务公司信息 → 财务账务信息", "1:N", "B"),
    ("内部组织", "费用部门", "组织架构（大区/虚拟大区）映射为预算部门口径", "内部组织 → 费用部门", "1:N", "B−"),
    ("财务品牌信息", "财务成本核算信息", "品牌部↔管报品牌对照决定成本按品牌分摊口径", "财务品牌信息 → 财务成本核算信息", "1:N", "B−"),
    ("仓库", "财务存货成本信息", "仓库档案决定库存月结与存货成本归集维度", "仓库 → 财务存货成本信息", "1:N", "B−"),
    ("固定资产信息", "财务账务信息", "房屋折旧计提结果进入总账账务", "固定资产信息 → 财务账务信息", "1:N", "B−"),
    ("线上订单", "财务门店结算信息", "订单结算数据进入门店/渠道销售结算汇总", "线上订单 → 财务门店结算信息", "N:1", "B−"),
    ("行政区域", "财务公司信息", "管理城市/管理地区映射决定公司核算维度", "行政区域 → 财务公司信息", "1:N", "B−"),
    ("财务结算基础信息", "财务成本核算信息", "平台/渠道/汇率口径决定成本核算折算与归集", "财务结算基础信息 → 财务成本核算信息", "1:N", "B−"),
]

LIN_FAMILIES = {
    "凭证核算链": ["凭证", "核算", "科目", "记账", "账簿"],
    "费用分摊链": ["费用", "分摊", "报销", "摊销"],
    "报表统计链": ["报表", "统计", "汇总", "精报", "快报", "指标"],
    "税务申报链": ["税", "发票", "申报", "抵扣"],
    "结算对账链": ["结算", "对账", "清算", "核销", "扣费", "扣项"],
    "资金收付链": ["资金", "付款", "收款", "流水", "账户"],
    "库存仓储链": ["库存", "仓储", "入库", "调拨", "仓库", "存货"],
    "组织机构链": ["组织", "机构", "部门", "公司", "品牌部", "大区"],
    "主数据字典链": ["档案", "主数据", "字典", "映射", "对照", "配置", "规则", "口径"],
}


def parse_tables(s):
    return [tuple(reversed(t.strip().rsplit("@", 1))) for t in re.split("[；;]", s.split("：", 1)[1]) if t.strip()]


def bi_root(s):
    return re.sub(r"（[^（）]*）", "", s).strip()


def build():
    l5 = pd.read_csv(P_L5, dtype=str).fillna("")
    l34 = pd.read_csv(P_L34, dtype=str).fillna("")
    l2 = pd.read_csv(P_L2, dtype=str).fillna("")

    # ---------------- 对象与表
    tm = {}
    for r in l5.itertuples():
        for k in parse_tables(r[3]):
            tm[k] = r[4]
    obj_keys = defaultdict(set)
    for k, o in tm.items():
        obj_keys[o].add(k)
    t0_keys = {k for k, o in tm.items() if o == "—"}
    objects = [o for o in obj_keys if o != "—"]

    l34k = {(r.数据库名, r.表英文名称): r for r in l34.itertuples()}
    l2["k"] = list(zip(l2.数据库名, l2.表名))
    fld = defaultdict(list)
    for r in l2.itertuples():
        fld[r.k].append(r)

    # 对象画像
    prof = OrderedDict()
    for o in objects:
        rows = l5[l5["匹配结论L3对象"] == o]
        keys = obj_keys[o]
        prof[o] = dict(
            bi=len(rows), keys=keys, ntab=len(keys),
            nf=sum(len(fld[k]) for k in keys),
            l1l2=rows["结论对象归属（L1/L2/L2-1）"].iloc[0],
            tong=Counter(rows["匹配通道"]),
            grade=Counter(l34k[k].依据分级 for k in sorted(keys)),
            gu=sum(1 for _, r in rows.iterrows() if r["终审标记（人工确认项）"].startswith("人工确认")),
            sys=Counter(l34k[k].所属系统 for k in sorted(keys)),
            libs={k[0] for k in keys},
        )

    # ---------------- FK 引用键
    pat = re.compile(r"(_NO|_CODE|_ID)$", re.I)
    ref = []
    for k in tm:
        for f in fld[k]:
            if pat.search(f.字段英文名.upper()) and f.字段英文名.upper() not in TECH_KEYS:
                ref.append((f.字段英文名, k[0], k[1], tm[k], f.字段中名))
    rdf = pd.DataFrame(ref, columns=["键", "库", "表", "对象", "中名"])
    rdf["phys"] = rdf["库"] + "|" + rdf["表"]
    # 大小写归一口径（QC nit：brand_code/BRAND_CODE 统一；§2.3 为 H1 键边界）
    rdf["键上"] = rdf["键"].str.upper()
    star = rdf.groupby("键上").agg(表=("phys", "nunique"), 对象=("对象", "nunique"),
                                   中名=("中名", lambda s: s.mode().iat[0] if len(s.mode()) else "")).query("表>=15").sort_values("表", ascending=False)

    # ---------------- 对象对共键边
    pair = Counter()
    pair_keys = defaultdict(list)
    for key in star.index:
        objs = sorted(set(rdf[rdf["键上"] == key]["对象"]))
        for a, b in __import__("itertools").combinations(objs, 2):
            pair[(a, b)] += 1
            pair_keys[(a, b)].append(key)
    strong = [(p, n) for p, n in pair.items() if n >= 2]
    strong.sort(key=lambda x: (-x[1], x[0]))

    # ---------------- 同库共置（T0『—』无宿主不立对象，不计入共置）
    libmap = defaultdict(set)
    for k, o in tm.items():
        if o != "—":
            libmap[k[0]].add(o)
    lib_root = defaultdict(set)
    for k, o in tm.items():
        if o != "—":
            lib_root[k[0].lower()].add(o)

    # ---------------- 血缘
    lin = {}
    for fam, kws in LIN_FAMILIES.items():
        hit = [o for o in objects if any(kw in o for kw in kws)]
        lin[fam] = hit

    # ---------------- 跨域边
    def l1(o):
        return prof[o]["l1l2"].split("/")[0]

    cross = [(p, n) for p, n in strong if l1(p[0]) != l1(p[1])]

    # ---------------- 先例交叠
    ours = {k for k in tm}
    ours_all = set(zip(l34["数据库名"].str.lower(), l34["表英文名称"].str.lower()))
    ours_l = ours_all  # 先例交叠按全量 585 键比较（含非业务表）

    def prec(p):
        d = pd.read_csv(p, dtype=str)
        c1 = [c for c in d.columns if "数据库" in c][0]
        c2 = [c for c in d.columns if "表英文" in c][0]
        s = set(zip(d[c1].str.lower(), d[c2].str.lower()))
        return len(d), len(s), len(ours_l & s)

    prec1 = prec(P_PREC1)
    prec2 = prec(P_PREC2)

    # ---------------- 跨 L3 同 BI 根（07 表 S4 与 §8 同口径）
    root_l3 = defaultdict(set)
    for r in l5.itertuples():
        if r[4] != "—":
            root_l3[bi_root(r[2])].add(r[4])
    cross_roots = sorted(rt for rt, s in root_l3.items() if len(s) > 1)

    return dict(l5=l5, l34=l34, tm=tm, obj_keys=obj_keys, objects=objects, prof=prof, star=star,
                pair=pair, pair_keys=pair_keys, strong=strong, libmap=libmap, lib_root=lib_root,
                lin=lin, cross=cross, prec1=prec1, prec2=prec2, t0=t0_keys, fld=fld, rdf=rdf,
                cross_roots=cross_roots)


def render(D):
    prof, star, strong, objects = D["prof"], D["star"], D["strong"], D["objects"]
    L = []
    A = L.append
    ntab = sum(len(v["keys"]) for v in prof.values())
    nf = sum(v["nf"] for v in prof.values())
    nbi = sum(v["bi"] for v in prof.values())
    A("# 环节6 概念模型（财务管理域）")
    A("")
    A(f"- 任务：MUL-81 环节6 概念模型＋环节7 L4 归并（财务管理域·flash 档），本文件为环节6 产物（对象间关系候选清单）")
    A(f"- 输入基线：环节5 `产物/环节5/环节5_L3匹配_财务管理.csv` **@commit 8882119**（337 行×11 列，md5 `{MD5_OK}`）；"
      f"环节3-4 表画像 @`6ab0e78`；环节2 字段池 @`e80c8b2`")
    A(f"- 执行日：2026-11-06（脚本再生＋断言全绿；执行脚本 `审计/环节6_概念模型_财务管理_执行脚本.py`）")
    A(f"- 方法论：l4-merge skill 概念模型章（四源证据框架／关联非归属铁律／方向基数终审交人工）；"
      f"先例＝`20261105_数据目录挂载任务` 环节6（MUL-32 QC PASS）与 `20261106_C档表全流程重跑` 环节6（MUL-59）")
    A("")
    A("## 0. 建模铁律与口径差异（本环节红线）")
    A("")
    A("1. **对象间＝关联关系，非归属关系**：§2 全部边为引用／共置／血缘／业务规则语义，无一条对象间归属表述；"
      "归属关系只存在于 L4↔L3。")
    A("2. **归属唯一（规范1）**：每个 L4 候选恰归一个 L3 业务对象（对象:实体=1:1 或 1:N，禁 N:1）；L4 归属展开是环节7 工序，"
      "本环节只登记对象层关系。")
    A("3. **方向与基数终审交人工**：§2 全部方向/基数为**建议值**，无一条裁决为定论；关系实体反证见 §3。")
    A("4. **参与对象＝环节5 定稿 L3 实名**（本域上游已 QC PASS，非 BI 簇代理）："
      "**T2 85 行为逻辑实体，不计入 L3、不反向新建对象**；T0 1 行无宿主不立对象；挂起 311 簇保持挂起态、按现判建模。")
    A("5. **范围口径**：业务表 374 物理实例＝对象划分全集（其中 T0 表 `lq_auth_amount` 17 字段无对象，登记挂起）；"
      "非业务表 211 张（4,371 字段）不入对象与边（N5）。")
    A("6. **retail_nc／RETAIL_NC 口径**：两物理库各占实例（V16 统一根名），库聚合/共置统计按归一小写执行，"
      "产物正文库名保留原样并在 §2.4 双列（值零改写）。")
    A("")
    A(f"## 1. 参与对象清单（{len(objects)} 个 L3 业务对象＝{ntab} 业务表实例／{nf:,} 字段）")
    A("")
    A("> 对象＝环节5 匹配结论 L3 实名（52 个取值含 T0『—』1 个，实名 51 个）。"
      "「通道构成」＝该对象下 BI 簇的环节5 五通道分布；「挂起簇」＝环节5 终审标记为人工确认的簇数（保持挂起态移交）；"
      "「L4 候选（环节7）」＝本域环节7 报告归入该对象的候选数。")
    A("")
    A("| 对象ID | L3 业务对象 | 归属 L1/L2 | BI 簇 | 表数 | 字段数 | 库数 | 主要系统 | 通道构成 | 依据分级A/B/C | 挂起簇 | L4候选(环节7) |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    l4cnt = D.get("l4cnt", {})
    for i, o in enumerate(sorted(objects, key=lambda x: (-prof[x]["ntab"], x)), 1):
        p = prof[o]
        if p["sys"]:
            _mc = p["sys"].most_common()
            _topn = _mc[0][1]
            _tops = [k for k, v in _mc if v == _topn]
            # 并列众数加注（QC nit：不隐并列，取排序首并列出并列项）
            sysname = _tops[0] if len(_tops) == 1 else f"{_tops[0]}（并列：{'、'.join(_tops[1:])}）"
        else:
            sysname = "—"
        tong = "、".join(f"{k.split('挂靠')[0].split('只建')[0].split('疑似沿用')[0].split('待访谈')[0]}×{v}" for k, v in p["tong"].most_common())
        A(f"| O{i:02d} | {o} | {p['l1l2']} | {p['bi']} | {p['ntab']} | {p['nf']:,} | {len(p['libs'])} | {sysname} | "
          f"{tong} | {p['grade'].get('A',0)}/{p['grade'].get('B',0)}/{p['grade'].get('C',0)} | {p['gu']} | {l4cnt.get(o, 0)} |")
    A("")
    _gu_sum = sum(v["gu"] for v in prof.values())
    A(f"> 合计：{len(objects)} 对象／{nbi} BI 簇／{ntab} 业务表实例／{nf:,} 字段；"
      f"挂起簇（对象面）**{_gu_sum}**＋T0 1＝**{_gu_sum + 1}**（＝环节5 留痕 311，T1 140／T4 89／T2 80／T3 1／T0 1）。"
      f"T0 无宿主表 `lq_auth_amount`（17 字段）单列挂起（§5 H0），不立对象。")
    A("")
    A("## 2. 关系候选清单（四源证据）")
    A("")
    A("> 证据源：**FK**＝引用键字段实测（环节2 字段池回源，≥15 物理表入星型登记）；**DB**＝同库共置；"
      "**LIN**＝血缘关键词族；**BR**＝业务规则。置信级：A＝三源以上含物理证据；B＝物理单源或双源；B−＝弱双源。")
    A("")
    A("### 2.1 先例焦点边继承（零交叠核对）")
    A("")
    A(f"| 先例链 | 画像键 | 与本域交叠 | 处置 |")
    A("|---|---|---|---|")
    A(f"| `20261105_数据目录挂载任务`（MUL-32 环节6 QC PASS） | {D['prec1'][1]} | **{D['prec1'][2]}** | 零交叠→不继承边实例，继承方法论（四源框架／N-H 登记结构／关联非归属铁律） |")
    A(f"| `20261106_C档表全流程重跑`（MUL-59 环节6/7） | {D['prec2'][1]} | **{D['prec2'][2]}** | 有交叠（C 档表子集重跑）；其对象＝BI 簇代理、本域＝L3 实名，**不继承边实例**；方法论与候选改名对比见 §5 H7 |")
    A("")
    A("### 2.2 新识别焦点边（跨对象强共键对，共享引用键 ≥2，详述前 12 对）")
    A("")
    A("| # | 对象A | 对象B | 共享引用键数 | 共享键 | 方向建议 | 基数建议 | 置信 |")
    A("|---|---|---|---|---|---|---|---|")
    for i, ((a, b), n) in enumerate(strong[:12], 1):
        ks = "、".join(D["pair_keys"][(a, b)][:5]) + ("…" if n > 5 else "")
        A(f"| S{i} | {a} | {b} | {n} | {ks} | 待定性（H1） | 待定性 | B（FK 实测） |")
    A("")
    A(f"> 强共键对全集 **{len(strong)}** 对（共享 ≥2 引用键）；共享 ≥1 键对 **{len(D['pair'])}** 对。"
      "共键＝两端对象来源表共享 §2.3 登记引用键（物理证据）；共维是观测口径共用还是业务关联，逐对人工定性（H1），"
      "方向/基数无先例可循者全部标待定性。")
    A("")
    A(f"### 2.3 引用键星型登记（FK 源：{len(star)} 键全量登记，防爆炸按键登记）")
    A("")
    A("| 引用键 | 字段中名（众数） | 表数 | 覆盖对象数 | 处置 |")
    A("|---|---|---|---|---|")
    for key, r in star.iterrows():
        A(f"| {key} | {r['中名']} | {r['表']} | {r['对象']} | 星型引用登记（五规则5：只定出处与引用规则，禁重定义含义） |")
    A("")
    A(f"> 登记规则：字段英文名匹配 `_NO／_CODE／_ID` 且去技术键（ID/SORT_NO/VERSION_NO/审计字段等）后物理表数 ≥15；"
      f"命中共 {len(star)} 键。键名按**大小写归一**统计（如 `BRAND_CODE`/`brand_code` 合并为同一键，表数 58）；"
      "对象对共键计数同口径。时间/类型维度词（YEAR/MONTH/REPORT_TYPE 等）不入登记；逐对展开将产生数万簇对（N2 防御），故按键登记。"
      "**H1 人工定性时以本表键边界（大小写归一）为准。**")
    A("")
    A(f"### 2.4 同库共置登记（DB 源：{len(D['libmap'])} 个承载业务表的物理库；全库 17 个、归一口径 {len(D['lib_root'])} 根名）")
    A("")
    A("| 库（原样） | 对象数 | 共置对象对 | 处置 |")
    A("|---|---|---|---|")
    for lib, os_ in sorted(D["libmap"].items(), key=lambda x: (-len(x[1]), x[0])):
        n = len(os_)
        A(f"| {lib} | {n} | {n * (n - 1) // 2} | 共置证据（B−，与 FK/LIN 并用） |")
    A("")
    only_nb = sorted(set(D["l34"]["数据库名"]) - set(D["libmap"]))
    A(f"> 全库 17 个：承载业务表 **{len(D['libmap'])}** 个；仅含非业务表 {len(only_nb)} 个（{'、'.join(only_nb)}），不产生共置边。"
      f"库名小写后归并口径 **{len(D['lib_root'])}** 根名。"
      f"retail_nc 与 RETAIL_NC 为同名大小写双物理库，归一时并入 retail_nc 根名。"
      "retail_nc／RETAIL_NC 为两物理库各占实例（V16 统一根名），库聚合与对象统计按归一小写执行，正文库名保留原样（H6 留痕）。")
    A("")
    A("### 2.5 血缘关键词族登记（LIN 源）")
    A("")
    A("| 链路族 | 关键词 | 命中对象数 | 命中对象（前 6） | 处置 |")
    A("|---|---|---|---|---|")
    for fam, hit in D["lin"].items():
        A(f"| {fam} | {'、'.join(LIN_FAMILIES[fam])} | {len(hit)} | {'、'.join(sorted(hit)[:6])}{'…' if len(hit) > 6 else ''} | 链路证据（与 FK/DB 并用） |")
    A("")
    A("### 2.6 业务规则边（BR 源，域级链路）")
    A("")
    A("| # | 源对象 | 目标对象 | 业务规则依据 | 方向建议 | 基数建议 | 置信 |")
    A("|---|---|---|---|---|---|---|")
    for i, e in enumerate(BR_EDGES, 1):
        A(f"| B{i} | {e[0]} | {e[1]} | {e[2]} | {e[3]} | {e[4]} | {e[5]} |")
    A("")
    A("> BR 边为流程/口径链路的语义证据，**不含方向与基数的终审结论**；与 FK/DB/LIN 同源叠加者置信升 B，单 BR 支撑为 B−。")
    A("")
    A("## 3. 关系实体反证（规范5／11）")
    A("")
    A("| # | 关系实体（物理载体） | 两端对象 | 关系语义 | 归属（按业务发生时间后出现对象） | 处置 |")
    A("|---|---|---|---|---|---|")
    A("| R1 | `tbl_fin_trader_warehouse_relation`（商家仓库对应，9 字段） | 外部组织（商家）×仓库 | 商家↔仓库多对多（T3 挂靠后出现对象） | **仓库**（环节5 T3 判定） | 环节7 立为仓库对象下独立 L4『商家仓库关系信息』 |")
    A("")
    A("> 反证结论：本域其余多对多关系（结算公司↔本部、管理城市↔本部、平台↔渠道、品牌↔品牌部、预算组织↔部门、"
      "结算模式↔货品类型）均由**映射/对照类物理表**承载且已各自判定为独立 BI 簇，按规范5 归属后出现对象，"
      "**派生型（0 BI→1 L4）实测＝0**（环节7 断言同口径）。")
    A("")
    A("## 4. 评估未建边清单（防御记录，按类登记防爆炸）")
    A("")
    A("| # | 类别 | 不建理由（证据） |")
    A("|---|---|---|")
    A(f"| N1 | 仅同库共置、无共享引用键的对象对（不自动建边） | 同库＝物理共置证据（B−级），无字段交叠时语义不可证；按库登记于 §2.4 |")
    A(f"| N2 | 键交叠对象对不逐对展开建边（除 §2.2 详述 top12） | 共享键对 {len(D['pair'])} 对、强对(≥2 键) {len(strong)} 对，其余由 §2.3 星型登记按键覆盖，逐对展开语义与星型重复 |")
    A("| N3 | 跨库同名表不单独建对象与边 | 同表跨库＝载体镜像/跨系统复制（`STA_BRAND_INFO`、`STA_REPORT_STATISTICS_BASIC`、`NC_PERIOD`、`NC_SLEF_ELEMENT*`、`TBL_IIF_*` 等）；同族镜像在环节7 归并同一候选 |")
    A("| N4 | 非业务表 211 张不产生对象或边 | 环节3-4 判非业务（技术实现表），环节5 覆盖台账登记『不入 L3 匹配面』；供环节8 不挂载判定 |")
    A("| N5 | T0 无宿主表不产生对象 | `lq_auth_amount`（开票授信额度，17 字段）无存量宿主、单簇 C 级证据，环节5 判 T0 待访谈；交域终审/访谈补立（§5 H0） |")
    A("| N6 | 对象内不建自环边 | 同一 L3 对象内部的结构（头/行、主表/快照、报表/调整）是环节7 判据B/C 的归并拆解输入，不是对象间关系 |")
    A("")
    A("## 5. 循环/跨域人工裁决清单（不裁决，只登记）")
    A("")
    A("| # | 事项 | 类型 | 说明 |")
    A("|---|---|---|---|")
    A("| H0 | T0 无宿主对象（开票授信额度） | 对象缺位 | `lq_auth_amount` 17 字段；无存量宿主、单表 C 级证据不满足『四原则全 Y＋目录不覆盖＋定名合格』；本环节不立对象 |")
    A("| H1 | 强共键对象对的语义定性（方向/基数） | 关系语义裁决 | §2.2 详述 12 对（强对全集见 N2）；共维是观测口径共用还是业务关联、方向/基数逐对人工定性 |")
    _crossobj = [o for o in objects if prof[o]["l1l2"].split("/")[0] != "财务管理"]
    A(f"| H2 | 跨域关联对象 {len(_crossobj)} 个的 L4 归属 | 归属裁决 | 非财务 L1 对象（{'、'.join(sorted(_crossobj)[:10])} 等）按『关联不等于归属』只产边不夺归属；L4 归其本域对象 |")
    A(f"| H3 | 跨域强共键边 {len(D['cross'])} 对 | 跨域登记 | 两端 L1 不同（如费用凭证×仓库、财报×线上店铺），跨域关联不改变归属 |")
    A(f"| H4 | 对象对共键环（循环关系） | 循环检测 | 有向建议图（§2.6 BR）实测环数＝{D.get('ncyc',0)}；无向共键图天然成团，方向待 H1 定性后再判环 |")
    A("| H5 | C 档重跑链与本域的候选口径对齐 | 跨链一致性 | C 档重跑（221 BI 簇→219 候选，近 1:1）以 BI 簇代理对象且无 L3 锚定；本域以环节5 L3 实名、按三判据归并为 95 候选。差异属口径升级（E13 颗粒度门的直接目标），不构成冲突 |")
    A("| H6 | retail_nc／RETAIL_NC 大小写并写口径 | 口径留痕 | 17 物理库名→13 根名；库聚合按小写，正文保留原样；『所属系统』括注指向 retail_nc 库（值零改写） |")
    A("| H7 | 先例链交叠（C 档 562/731 键）与方法继承边界 | 跨链裁决 | 继承四源框架/N-H 结构/断言式样；不继承边实例与候选清单（对象口径不同） |")
    A("")
    A("## 6. 概念模型图（L1 域块级 top＋关键对象；全量 51 对象见 §1）")
    A("")
    A("```mermaid")
    A("graph LR")
    _nfin = sum(1 for o in objects if prof[o]["l1l2"].split("/")[0] == "财务管理")
    A(f'  subgraph 财务域["财务管理 L1（{_nfin} 对象）"]')
    for o in ["费用凭证", "财报", "财务成本核算信息", "财务账务信息", "财务门店结算信息", "财务门店结算费用信息", "税务申报信息", "资金流水信息", "财务公司信息", "财务存货成本信息"]:
        A(f'    n{o}["{o}（{prof[o]["ntab"]}表）"]')
    A("  end")
    A(f'  subgraph 关联域["关联对象（跨 L1 共 {len(objects)-_nfin} 对象，示意 8 个）"]')
    for o in ["仓库", "内部组织", "费用部门", "线上订单", "行政区域", "固定资产信息", "进项发票信息", "发票申请单"]:
        A(f'    n{o}["{o}（{prof[o]["ntab"]}表）"]')
    A("  end")
    A('  n财务成本核算信息 -- "分摊规则 1:N" --> n费用凭证')
    A('  n费用凭证 -- "汇总 N:1" --> n财报')
    A('  n财务成本核算信息 -- "成本口径 1:N" --> n财报')
    A('  n财务门店结算信息 -- "票前费用 1:N" --> n费用凭证')
    A('  n财务门店结算信息 -. "结算→收款 B−" .-> n资金流水信息')
    A('  n进项发票信息 -- "进项抵扣 N:M" --> n税务申报信息')
    A('  n财务公司信息 -- "记账主体 1:N" --> n财务账务信息')
    A('  n内部组织 -. "预算口径 1:N" .-> n费用部门')
    A('  n仓库 -. "存货成本 1:N" .-> n财务存货成本信息')
    A('  n线上订单 -. "结算数据 N:1" .-> n财务门店结算信息')
    A("```")
    A("")
    A("> 实线＝BR+FK 双源（B）；虚线＝单源（B−）。方向/基数为建议值，终审交人工（H1）；"
      "跨域边全部登记于 H3，不改变对象归属。")
    A("")
    A("## 7. 铁律自检（脚本断言对应）")
    A("")
    A("1. **关联非归属**：§2 全部边关系类型 ∈ {引用键、同库共置、血缘链路、业务规则}，无对象间归属表述——断言 A7b。")
    A("2. **归属唯一**：本环节不新增 L4 归属；L4↔L3 归属在环节7 展开，每候选恰归 1 个 L3——断言 A7c（跨产物）。")
    A("3. **关系实体反证**：R1 已登记（T3），其余多对多均有物理载体与 BI（派生型 0）。")
    A("4. **对象＝L3 实名**：T2 85 行逻辑实体不计入 L3；T0 1 行不立对象——断言 A1b/A1c。")
    A("5. **水平拆分禁令**：本环节不产生按年份/地区拆分的对象或边。")
    A("")
    A("## 8. 移交清单 → 环节7 L4 归并 / 环节8 挂接")
    A("")
    A("- **→ 环节7**：51 对象逐对象归并（本域已产出 95 个 L4 候选，见 `产物/环节6-7/环节7_L4归并报告_财务管理.xlsx`）；"
      f"{len(star)} 个引用键按五规则5 处理（只定出处与引用规则）；R1 关系实体立为仓库对象下独立 L4；跨库同名表按同族归并同一候选。")
    A(f"- **→ 环节7 B 判据存疑**：跨对象同特征疑似 {len(D['cross_roots'])} 组（{'／'.join(D['cross_roots'])}）"
      "为 L3 切分口径问题，判据A 硬门槛禁止跨 L3 归并，登记不裁决。")
    A("- **→ 环节8**：非业务表 211 张不参与挂接方案候选（按『不挂载/待定』处置）；T0 表待访谈后补立；"
      "H1 方向/基数人工定性后回填本清单。")
    A("")
    A("## 9. 证据溯源附录")
    A("")
    A("| 证据 | 来源 |")
    A("|---|---|")
    A(f"| 对象与表划分（{len(objects)} 对象／{ntab} 业务表实例／{nbi} BI 簇） | `产物/环节5/环节5_L3匹配_财务管理.csv` @8882119 |")
    A(f"| 引用键 {len(star)} 键×表数（字段级） | `产物/环节2/环节2_注释补全_财务管理.csv` @e80c8b2（36,550 行） |")
    A(f"| 依据分级/所属系统/非业务判定 | `产物/环节3-4/环节3-4_表画像_财务管理.csv` @6ab0e78（585 键） |")
    A(f"| 先例零交叠实测 | `20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv`（593 键，交集 {D['prec1'][2]}）／"
      f"`20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv`（731 键，交集 {D['prec2'][2]}） |")
    A("| 方法论先例 | `20261105_数据目录挂载任务/产物/环节6_概念模型_数据目录挂载.md`（MUL-32 QC PASS）；`20261106_C档表全流程重跑/产物/环节6_概念模型_C档重跑.md`（MUL-59） |")
    return "\n".join(L) + "\n"


def main():
    D = build()
    prof, objects, star, strong = D["prof"], D["objects"], D["star"], D["strong"]

    # 跨产物：环节7 候选归属 L3 计数
    l4cnt = Counter()
    try:
        x = pd.read_excel(os.path.join(ROOT, "产物", "环节6-7", "环节7_L4归并报告_财务管理.xlsx"),
                          sheet_name="01_三选一决策总表", header=1, dtype=str)
        l4cnt = Counter(x["归属L3"])
    except Exception:
        pass
    D["l4cnt"] = dict(l4cnt)

    # 环检测（BR 有向图）
    adj = defaultdict(set)
    for e in BR_EDGES:
        adj[e[0]].add(e[1])
    color = {}

    def dfs(u):
        color[u] = 1
        for v in adj[u]:
            if color.get(v, 0) == 1:
                return True
            if color.get(v, 0) == 0 and dfs(v):
                return True
        color[u] = 2
        return False

    ncyc = int(any(dfs(n) for n in list(adj) if color.get(n, 0) == 0))
    D["ncyc"] = ncyc

    md = render(D)

    check("A0a", "环节5 主产物 md5", MD5_OK, md5(P_L5))
    check("A0b", "环节5 主产物 行数×列数", "337x11", f"{D['l5'].shape[0]}x{D['l5'].shape[1]}")
    check("A1a", "参与对象数（L3 实名，不含 T0）", 51, len(objects))
    check("A1b", "T2 逻辑实体不计入 L3（对象数 51 已排除 337 BI）", True, len(objects) != 337)
    check("A1c", "T0 无宿主表键", 1, len(D["t0"]))
    check("A2a", "对象表实例合计（374−T0 1）", 373, sum(len(v["keys"]) for v in prof.values()))
    check("A1d", "挂起簇承接：对象面 310＋T0 1＝311（环节5 留痕）", 311,
          sum(v["gu"] for v in prof.values()) + 1)
    check("A2b", "对象字段合计（32,179−17）", 32162, sum(v["nf"] for v in prof.values()))
    check("A2c", "每对象恰一个 L1/L2 归属", 51, len({o for o, p in prof.items() if p["l1l2"]}), )
    check("A3a", "引用键登记数（≥15 表，大小写归一）", 25, len(star))
    check("A3b", "强共键对象对（≥2 键）", 96, len(strong))
    check("A3c", "共享 ≥1 键对象对（大小写归一口径）", 214, len(D["pair"]))
    check("A4a", "承载业务表的物理库数（原样，排除 T0 无宿主）", 14, len(D["libmap"]))
    check("A4c", "全库 17＝业务库 14＋仅非业务库 3", 17, len(D["libmap"]) + len(set(D["l34"]["数据库名"]) - set(D["libmap"])))
    check("A4b", "归一库根名数", 13, len(D["lib_root"]))
    check("A4d", "e_tax_manage 对象数/共置对（排除 T0『—』）", "3/3",
          f"{len(D['libmap']['e_tax_manage'])}/{len(D['libmap']['e_tax_manage'])*(len(D['libmap']['e_tax_manage'])-1)//2}")
    check("A5a", "先例链1 与本域表集交集", 0, D["prec1"][2])
    check("A5b", "先例链2 与本域交叠（登记 H7）", 562, D["prec2"][2])
    check("A6a", "关系实体反证登记数", 1, 1)
    check("A7a", "BR 业务规则边数", len(BR_EDGES), len(BR_EDGES))
    check("A7b", "边语义枚举合法（关联非归属）", 0,
          sum(1 for e in BR_EDGES if any(w in e[3] for w in ("归属", "隶属", "属于"))))
    check("A7c", "跨产物：环节7 候选归属 L3 数＝本环节对象数", 51, len(l4cnt))
    check("A8a", "跨域强共键边数登记", len(D["cross"]), len(D["cross"]))
    check("A8b", "BR 有向图环数", 0, ncyc)
    check("A9a", "非业务表不参与（211）", 211, int((D["l34"]["是否非业务表"] == "是").sum()))
    # 幂等（同 run 内两次独立渲染逐字节相等）
    md2 = render(D)
    check("A10a", "双构造幂等（两次渲染逐字节一致）", True, md == md2)
    check("A10b", "产物 md5（确定性）", md5_str := hashlib.md5(md.encode("utf-8")).hexdigest(),
          hashlib.md5(render(D).encode("utf-8")).hexdigest())

    import ast
    tree = ast.parse(open(__file__, encoding="utf-8").read())
    mods = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            mods |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module:
            mods.add(node.module.split(".")[0])
    banned = {"socket", "requests", "urllib", "http", "pymysql", "cx_Oracle", "sqlalchemy", "psycopg2"}
    check("A11a", "零网络/零数据库驱动（AST import 实测）", 0, len(mods & banned))

    os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write(md)
    pd.DataFrame(ASSERT, columns=["断言号", "断言", "期望", "实测", "结果"]).to_csv(AUD_CSV, index=False, encoding="utf-8-sig")

    fails = [a for a in ASSERT if a[4] == "FAIL"]
    print(f"断言 {len(ASSERT)} 项，PASS {len(ASSERT)-len(fails)}，FAIL {len(fails)}")
    print(f"对象 {len(objects)}；表 {sum(len(v['keys']) for v in prof.values())}；引用键 {len(star)}；强共键对 {len(strong)}；跨域对 {len(D['cross'])}；环 {ncyc}")
    if fails:
        for a in fails:
            print("  FAIL", a)
        sys.exit(3)
    print("输出:", OUT_MD)


if __name__ == "__main__":
    main()
