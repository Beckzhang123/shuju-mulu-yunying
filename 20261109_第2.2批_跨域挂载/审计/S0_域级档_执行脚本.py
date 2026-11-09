#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.2批 S0 跨域域级档 构建脚本（11库·72表）

规则版本：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋两模板@70cc163
输入基线：b87db4b（输入件＋范围底稿）＋3411905（切片参考件）；开工已逐文件 git diff --quiet 校验 CLEAN
口径：V3.1 D8 四清单＋L1/L2 建议（库级唯一出口）＋表级 L2 建议＋跨库同名对照
红线：只剖析不判业务性（S2 职责）；源值零改写；引用在册名保真；证据不足处标〔代决·ADJ 待补号〕
增量补丁（MUL-155，基线 09fe959）：A 面＝rpa_db/ai_label 按 A7 多路投票落值；ias 落值依据＝R-A9 一致性锁（A7 未投出 2:1）
（裁定出处=MUL-134 评论，标〔代决·可推翻·明早补批〕，待定清零）；B 面＝L1L2建议增列「域包版本号」
（取值=03_审计/域上下文包.py show 实测，引用不复算，零售按 2.1 批例外只读采纳·观察项 O1）

复跑：cd /home/knodo/catalog-workspace && python3 "20261109_第2.2批_跨域挂载/审计/S0_域级档_执行脚本.py"
"""
import collections
import csv
import hashlib
import os
import re

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.2批.xlsx")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
SCOPE_MD = os.path.join(TASK, "审计/批次范围底稿.md")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_FN = os.path.join(TASK, "输入/参考_第二批切片_S1字段中名.csv")
CATALOG = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")
CATDIR = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
PREC196 = os.path.join(ROOT, "20261105_数据目录挂载任务/审计/终审裁定单_环节5挂起196_数据目录挂载.csv")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
CORPUS = os.path.join(ROOT, "20261109_第二批元数据剖析/产物/S0_表清单.csv")
DICT_DIR = os.path.join(ROOT, "04_知识/词根词典")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")

RULE_VERSION = "K16@f47abfc"
BASE_INPUT = "b87db4b"
BASE_SLICE = "3411905"
EXPECTED_TABLES = 72
EXPECTED_FIELDS = 792
EXPECTED_DBS = 11
ADJ = "〔代决·ADJ 待补号〕"

# ── A7 队长裁定落值表（MUL-155 增量补丁·基线 09fe959）──────────────────────
# 依据：R-A25 A7（L1/L2 三路投票·禁止待定出件）；裁定出处=MUL-134 评论（唯一复算点裁定）。
# 仅覆盖下列 3 库；〔代决·可推翻·明早补批〕＝待人工补批，非终审；证据列原文保留，末尾追加三路投票行。
A7_RULING = {
    "rpa_db": ("零售", "电商运营",
               "中（A7 三路投票裁定：名称关键词＋614 上级对象两路实指零售/电商运营；"
               "K05 本库无锚=无法实测，按 E11② 不计反对票）",
               "〔代决·可推翻·明早补批〕裁定出处=MUL-134 评论（唯一复算点裁定）＋ADJ 待编号",
               "A7 三路投票（队长裁定·MUL-134 评论）＝零售/电商运营："
               "①名称关键词：京东违约单·拼多多评价·淘宝商品PXI·拉取结果标签→电商平台单证→零售；"
               "②库 L1 建议：编目 K05 本库无锚＝无法实测（按 E11② 不计反对票，不得记 0 命中）；"
               "③上级对象：614「零售/电商运营」在册 L2 含 投诉单／赔付信息／线上店铺 → 零售/电商运营。"
               "附带：614 归口技术部门（电商系统部→品牌创意与营销 12/13）与落值不一致，"
               "按同源先例 lemai_db（同属电商系统部，库级有在挂证据即取数据域面）"
               "记「部门面 vs 数据域面口径差异」，不推翻"),
    "ias": ("零售", "电商运营",
            "中（A7 未投出 2:1；落值由 R-A9 一致性锁决定：bs_pro_keyword_seg_rel.seg_id "
            "字段注释＝关联 bs_week_cate_keyword_seg.id，该表环节5 终审裁定单 row 107＝"
            "商品（电商）@零售/电商运营）",
            "〔代决·可推翻·明早补批〕裁定出处=MUL-134 评论（唯一复算点裁定）＋ADJ 待编号",
            "A7 三路投票（据实计数，不作美化）＝零售/电商运营（落值依据=R-A9 一致性锁）："
            "①名称关键词：商品属性/分词——「商品」二字跨两域，记为无定论，不计票；"
            "②库 L1 建议：编目 K05＝商品采购，但其赋值依据为 ias 内 dim_pro_* 商品维表子集，"
            "本批 2 表不属该子集 → 按 E11② 记「基集不覆盖」，不计为有效反对票；"
            "③上级对象/同族：614「零售/电商运营」L3 商品（电商）定义含 "
            "标题颜色/尺码/条码/自定义营销类目/属性/卖点；环节5 终审裁定单 row 107 "
            "bs_week_cate_keyword_seg → 商品（电商）@零售/电商运营，"
            "且 bs_pro_keyword_seg_rel.seg_id 字段注释＝「关联 bs_week_cate_keyword_seg.id」"
            "＝硬外键指向该已裁定表 → 有效票 1；"
            "④归口部门：商品系统部→零售 50/116＝43.1%（最大类，非多数）＝辅证。"
            "据实计数：有效赞成票 1（③）；无定论 1（①，不计）；不计为有效反对票 1（②）；"
            "辅证 1（④）。A7 未投出 2:1，落值由 R-A9 一致性锁决定。"),
    "ai_label": ("信息科技", "数据管理",
                 "中（A7 四路一致：表族＋编目K05＋614 上级对象＋归口部门 均指信息科技/数据管理）",
                 "〔代决·可推翻·明早补批〕裁定出处=MUL-134 评论（唯一复算点裁定）＋ADJ 待编号",
                 "A7 三路投票（队长裁定·MUL-134 评论）＝信息科技/数据管理："
                 "①表族：产线流程节点实例／策略实例／生产活动节点／数据批次映射＝任务编排与实例运行族；"
                 "614 信息科技/数据管理 在册 DCT任务／DCT任务实例／流程配置／任务配置 同族；"
                 "②库 L1 建议：K05＝信息科技；"
                 "③上级对象：614 同族态→信息科技/数据管理；"
                 "④归口：技术中台部→信息科技 15/15。四路一致"),
}

# ── 域包版本号（仓库事实，非 S0 判定；B 面·引用不复算）────────────────────
# 取值出处：python3 03_审计/域上下文包.py show <域> 实测输出（2026-11-09，MUL-155 B 面）。
# 零售包 verify 漂移 1 件（K16@70cc163 vs 现盘 f47abfc）→ 按 2.1 批例外只读采纳，观察项 O1，不重建。
DOMAIN_PKG_VER = {
    "零售": "893ffb65cc",
    "财务管理": "2ea1dd7250",
    "信息科技": "12049faaee",
    "商品采购": "79b807c05e",
    "生产制造": "53505de4d5",
}

# ── 系统名解析表（数据源名称权威 → 在册名 / 库名推断）────────────────────────
# 证据：环节3-4 已 PASS 画像「所属系统」列（在册）＋数据源名＋表族语义
SYSTEM_MAP = {
    "cms": ("零售内容管理系统（cms库）", "在册（环节3-4 表画像 brand_unit@cms 同源同库）；数据源 零售系统部_10_250_81_47_3306", "高"),
    "etcloud": ("企业纳税申报采集（etcloud库）",
                "同族在册名派生：etcloud_his@企业纳税申报采集（etcloud_his库），两库同数据源部门 财务系统部_10_250_21_75，"
                "表族为申报模板库/税控设备同步/电子底账采集（税务申报面）；库名由 etcloud_his→etcloud 去后缀，系统基名不变", "中"),
    "ai_label": ("AI标签系统", "在册（环节3-4 表画像 ai_label 库同数据源）；数据源 dct_技术中台部_10_250_85_43_p3306_ai_label", "高"),
    "shop_ms_se": ("零售FAS公共库（shop_ms_se库）",
                   "库名推断：输入件与存档件该库数据源名称均空白/非本库，仅 参考_第二批切片_S0表级 给 零售系统部_retail_fas_public_3306；"
                   "表族为组织/地区主数据＋开店项目（im_project），与 FAS 公共库定位一致", "低"),
    "rpa_db": ("电商RPA数据采集（rpa_db库）",
               "库名＋表前缀推断：4 表全部 tbl_rpa_*/rpa数据采集表-*；数据源 dct_电商系统部_mysql_订单系统_p3307_src1（电商系统部）", "低"),
    "scs_cpp": ("供应商管理系统（scs_cpp库）", "在册（环节3-4 表画像 scs_cpp 库同数据源）；数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src", "高"),
    "retail_pgs": ("零售商品练货系统（retail_pgs库）",
                   "在册（91 行）；同库另有在册名「零售店铺系统（retail_pgs库）」14 行 → 众数归一（§6.4），异名登记观察项", "高"),
    "lemai_db": ("丽麦系统", "在册（环节3-4 表画像 lemai_db 库同数据源）；数据源 dct_电商系统部_mysql_丽麦_p3306_src", "高"),
    "ias": ("IAS系统(商品系统部)", "在册（环节3-4 表画像 ias 库同数据源）；数据源 dct_商品系统部_10_250_81_183_p3306_ias", "高"),
    "scs_qms": ("供应商质量管理系统（scs_qms库）",
                "库名 qms 推断：scmp_dict＝质量管理系统字典；输入件该库数据源名称空白，存档件补 供应商管理系统源（同部门 供应链系统部）", "低"),
    "scs_ssp": ("供应商管理系统（scs_ssp）", "在册（环节3-4 表画像 scs_ssp 同库）；数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src", "高"),
}

# ── 主业务场景词根簇（非互斥，只列分布）────────────────────────────────────
SCENES = [
    ("品宣推广", {"BRAND", "PUBLICITY", "PUBLICIZE"}),
    ("展卖分析", {"EXHIBITION", "EXHIBIT", "SELL"}),
    ("多品联动与周年庆", {"LINKAGE", "ANNIV", "ANNIVERSARY"}),
    ("市场VM", {"MARKET", "VM"}),
    ("市场费用", {"EXPENCE", "EXPENSE", "SUMMARY", "PROGRESS", "DETAILS"}),
    ("竞品渠道", {"RIVAL", "CHANNEL", "FOLLOW"}),
    ("组织与地区主数据", {"ORGAN", "REGION", "ORGANIZATION", "ORG"}),
    ("字典与配置", {"DICT", "KBKPZ", "RULE", "CHECK"}),
    ("AI标注产线", {"LABEL", "NODE", "STRATEGY", "ACTIVITY", "PROCESS", "LINE"}),
    ("电商RPA采集", {"RPA", "REVIEW", "PENALTY", "PXI", "PDD", "JD", "TM"}),
    ("税务申报与模板", {"SB", "TAX", "IVAT", "MB", "COLLECT", "SYNC", "SERVER", "SMS"}),
    ("项目与流程", {"PROJECT", "BIZ", "OA", "PLAN", "CPP", "NC"}),
    ("练货与过款", {"PRACTICE", "GOOD", "ASSIGNMENT", "RECORD"}),
    ("文案与素材", {"COPYWRITING", "HISTORY", "POINT", "LEMAI", "DETAIL"}),
    ("商品属性与分词", {"BS", "DOCUMENT", "IMAGE", "KEYWORD", "SEG", "PRO", "ATTR"}),
    ("用户与权限", {"USER", "PASSWORD", "LOGIN"}),
]

# ── 场景簇 → L1/L2 参考候选（仅补位参考，不采用为建议值）────────────────────
SEM_CANDIDATE = {
    "ai_label": ("信息科技", "数据管理",
                 "表族=AI标注产线（生产活动节点/产线流程节点实例/策略实例/数据批次映射），"
                 "614 锚点在册「信息科技/数据管理」含『数据资产标签管理』；K05 已给 L1=信息科技。"
                 "候选 L2=数据管理，待 S1 字段实测与 S4 判定复核"),
    "ias": ("商品采购", "管理商品目录",
            "表族=商品属性提取与热搜词分词（文档图片/商品和热搜词分词关系），"
            "614 锚点在册「商品采购/管理商品目录」含『商品信息』『核价管理』；K05 已给 L1=商品采购。"
            "候选 L2=管理商品目录，待 S1 字段实测与 S4 判定复核"),
    "rpa_db": ("零售", "电商运营",
               "表族=电商平台数据采集（京东违约单/拼多多评价/淘宝PXI店铺商品/拉取结果标签），"
               "全部为电商渠道运营面；614 锚点在册「零售/电商运营」含『投诉单』『赔付信息』『线上店铺』。"
               "候选 L1/L2=零售/电商运营，因目录与 K05 双通道均无本库锚点，按低置信度代决标注"),
    "scs_qms": ("生产制造", "品质控制",
                "表族=质检字典（scmp_dict）；614 锚点在册「生产制造/品质控制」；"
                "混合目录本库 47 行 100% 落「生产制造/品质控制」——本库有目录通道，无需候选通道"),
    "shop_ms_se": ("零售", "渠道管理",
                   "表族=组织/地区主数据＋开店项目（im_project）；混合目录本库 960 行 100% 落「零售/渠道管理」"),
}


CORE_GLOSS = {
    "PUBLICITY": "品宣", "PUBLICIZE": "宣传", "EXHIBITION": "展卖", "EXHIBIT": "展卖",
    "LINKAGE": "多品联动", "ANNIV": "周年庆", "ANNIVERSARY": "周年庆",
    "MARKET": "市场", "VM": "视觉营销", "EXPENCE": "费用", "EXPENSE": "费用",
    "RIVAL": "竞品", "CHANNEL": "渠道", "ZONE": "地区", "ORGAN": "管理城市",
    "MANAGING": "管理", "CITY": "城市", "YEAR": "年", "MONTH": "月",
    "RPA": "机器人流程自动化", "REVIEW": "评价", "PENALTY": "违约", "PXI": "商品体验分",
    "TAX": "税", "IVAT": "发票", "MBKPZ": "模板库配置", "SYNC": "同步",
    "LABEL": "标签", "NODE": "节点", "STRATEGY": "策略", "ACTIVITY": "活动",
    "PRACTICE": "练货", "GOOD": "商品", "ASSIGNMENT": "过款", "DICT": "字典",
    "KEYWORD": "关键词", "SEG": "分词", "PRO": "商品", "ATTR": "属性",
    "DOCUMENT": "文档", "IMAGE": "图片", "COPYWRITING": "文案", "PROJECT": "项目",
    "PLAN": "计划", "OA": "OA", "USER": "用户", "ORGANIZATION": "组织",
}
VOCAB_VERSION = "V2.2-S0 机械复算（2026-11-09）"


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def pct(a, b):
    return f"{a / b * 100:.2f}%" if b else "0.00%"


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if rows and any(k.startswith("﻿") for k in rows[0]):
        rows = [{k.lstrip("﻿"): v for k, v in r.items()} for r in rows]
    return rows


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def md5_8(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()[:8]


# ── 载入 ────────────────────────────────────────────────────────────────
def load_input():
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    inv = collections.OrderedDict()
    n = 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        n += 1
        tname, tcn, fname, fcn, stype, src, db = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        k = (db, tname)
        inv.setdefault(k, {"cn": tcn, "fields": []})
        inv[k]["fields"].append((fname, fcn, src))
    wb.close()
    return inv, n


def load_archive():
    cn = {}
    src = collections.defaultdict(set)
    for x in read_csv(ARC_S0):
        k = (x["数据库名"], x["表名"])
        cn[k] = x["表中文名_二批存档"]
        for s in (x["数据源_二批"] or "").split(";"):
            if s.strip():
                src[k].add(s.strip())
    fcn = collections.defaultdict(list)
    for x in read_csv(ARC_S1):
        fcn[(x["数据库名"], x["表名"])].append(
            (x["字段英文名"], x["字段中名"] or ""))
    filed = {}
    for x in read_csv(ARC_FN):
        filed[(x["数据库名"], x["表名"], x["字段英文名"])] = x["字段中名_二批存档"]
    return cn, src, fcn, filed


def load_catalog_db():
    """混合目录：数据库列 → (L1/L2 分布, 表名→L1/L2 反查索引)"""
    wb = openpyxl.load_workbook(CATALOG, read_only=True, data_only=True)
    rows = list(wb["业务数据目录"].iter_rows(values_only=True))[1:]
    wb.close()
    dist = collections.defaultdict(collections.Counter)
    by_tab = collections.defaultdict(collections.Counter)
    l3set = collections.Counter()
    for r in rows:
        l1, l2, l3, l4, db, rel = r[0], r[1], r[3], r[4], r[23], r[25]
        if db:
            dist[db][f"{l1}/{l2}"] += 1
        if l3:
            l3set[(l1, l2, l3)] += 1
        if rel:
            for t in str(rel).split(";"):
                t = t.strip()
                if t:
                    by_tab[t.lower()][f"{db or '?'}|{l1}/{l2}"] += 1
    return dist, by_tab, l3set


def load_catalog_dir():
    """平台四目录·业务目录（在挂属性归属）：数据库列 → L1/L2 分布。权威度高于混合目录。"""
    wb = openpyxl.load_workbook(CATDIR, read_only=True, data_only=True)
    ws = wb["0"]
    dist = collections.defaultdict(collections.Counter)
    rows = 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        cat, db = r[0], r[22]
        if not cat or not db:
            continue
        parts = str(cat).strip("/").split("/")
        if len(parts) < 3:
            continue
        rows += 1
        dist[db][f"{parts[1]}/{parts[2]}"] += 1
    wb.close()
    return dist, rows


def load_dept_domain():
    """614 权威源：归口技术部门 → L1 数据域 计数（补位证据通道）。"""
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    c = collections.Counter()
    for r in wb["0"].iter_rows(min_row=2, values_only=True):
        if r[0] and r[10]:
            c[(str(r[10]).strip(), str(r[0]).strip())] += 1
    wb.close()
    return c


def load_precedent():
    """环节5 挂起196 终审裁定单：ias 库同库先例的 L3@归属 分布（补位证据通道）。"""
    p = PREC196
    if not os.path.exists(p):
        return collections.Counter(), 0
    c, n = collections.Counter(), 0
    with open(p, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = row.get("键（BI业务项｜物理表）") or ""
            if "@ias" not in key:
                continue
            n += 1
            concl = row.get("交付结论（L3@归属）") or ""
            m = re.search(r"@((?:零售|商品采购|人力资源|生产制造|财务管理|信息科技|"
                          r"预算与经营计划|品牌创意与营销|商品企划及设计研发)/[^｜|]+)", concl)
            if m:
                c[m.group(1).strip()] += 1
    return c, n


def load_k05():
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    ws = wb["数据库L1L2建议"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]:
            out[r[0].lower()] = r
    wb.close()
    return out


def load_corpus():
    out = collections.defaultdict(list)
    for x in read_csv(CORPUS):
        out[(x["表名"] or "").lower()].append(
            (x["数据库名"], x["表名"], x["表中文名"]))
    return out


# ── 构建 ────────────────────────────────────────────────────────────────
def build():
    inv, field_rows = load_input()
    arc_cn, arc_src, arc_fcn, arc_filed = load_archive()
    cat_dist, cat_tab, l3set = load_catalog_db()
    dir_dist, dir_rows = load_catalog_dir()
    prec_ias, prec_ias_n = load_precedent()
    dept_dom = load_dept_domain()
    k05 = load_k05()
    corpus = load_corpus()

    keys = sorted(inv, key=lambda k: (-len(inv[k]["fields"]), k[0], k[1]))
    assert len(keys) == EXPECTED_TABLES, f"表数应={EXPECTED_TABLES} 实得={len(keys)}"
    assert field_rows == EXPECTED_FIELDS, f"字段行应={EXPECTED_FIELDS} 实得={field_rows}"
    dbs = sorted({k[0] for k in keys})
    assert len(dbs) == EXPECTED_DBS, f"库数应={EXPECTED_DBS} 实得={len(dbs)}"
    assert set(dbs) == set(SYSTEM_MAP), f"系统映射缺库: {set(dbs) ^ set(SYSTEM_MAP)}"

    # 表中文名（原值优先，空白取存档）＋来源留痕
    tcn, tcn_src = {}, {}
    for k in keys:
        raw = inv[k]["cn"]
        if raw not in (None, ""):
            tcn[k], tcn_src[k] = raw, "原值"
        elif arc_cn.get(k):
            tcn[k], tcn_src[k] = arc_cn[k], "第二批存档切片（①级）"
        else:
            tcn[k], tcn_src[k] = "", "缺失"
    blank_cn = [k for k in keys if not tcn[k]]

    # 数据源名称（输入件原值优先；空白取存档并留痕）
    dsrc, dsrc_src = {}, {}
    for k in keys:
        raw = {s for _, _, s in inv[k]["fields"] if s}
        if raw:
            dsrc[k] = "；".join(sorted(raw))
            dsrc_src[k] = "原值"
        elif arc_src.get(k):
            dsrc[k] = "；".join(sorted(set(arc_src[k])))
            dsrc_src[k] = "第二批存档切片（①级补）"
        else:
            dsrc[k] = ""
            dsrc_src[k] = "缺失"

    # 注释覆盖（本批输入原值）
    cn_hit = sum(1 for k in keys for _, fcn, _ in inv[k]["fields"]
                 if fcn not in (None, ""))
    # 存档可救（输入空白行中，存档件有值者）
    rescue = 0
    rescue_tab = 0
    for k in keys:
        t_ok = False
        for fname, fcn, _ in inv[k]["fields"]:
            if fcn in (None, ""):
                if arc_filed.get((k[0], k[1], fname)):
                    rescue += 1
                    t_ok = True
        if t_ok or (not inv[k]["cn"] and arc_cn.get(k)):
            rescue_tab += 1

    # ── 输入形态：占位行（字段英文名空白）识别 ────────────────────
    def is_ph(fname):
        return fname in (None, "") or not str(fname).strip()

    ph_rows = sum(1 for k in keys for fname, _, _ in inv[k]["fields"] if is_ph(fname))
    ph_tables = [k for k in keys if all(is_ph(f) for f, _, _ in inv[k]["fields"])]
    real_rows = field_rows - ph_rows
    # 每表存档唯一字段数（(表,字段英文名) 去重，屏蔽镜像行）
    arc_uniq = {}
    for k in keys:
        arc_uniq[k] = len({f for f, _ in arc_fcn.get(k, []) if f not in (None, "")})

    # ── ① 系统清单 ────────────────────────────────────────────────
    g = collections.OrderedDict()
    for k in keys:
        sysname, ev, conf = SYSTEM_MAP[k[0]]
        grp = (sysname, k[0])
        d = g.setdefault(grp, {"tables": 0, "fields": 0, "src": collections.Counter()})
        d["tables"] += 1
        d["fields"] += len(inv[k]["fields"])
        d["src"][dsrc[k] or "（缺失）"] += 1
    def db_sources(ks):
        """库级数据源名称：表级多值拆平后去重并列（F1）。缺失单独标注。"""
        out, missing = set(), False
        for k in ks:
            if not dsrc[k]:
                missing = True
                continue
            for s in dsrc[k].split("；"):
                if s.strip():
                    out.add(s.strip())
        s = "；".join(sorted(out))
        if missing:
            s = (s + "；" if s else "") + "（缺失）"
        return s or "（缺失）"

    sysrows = []
    for i, ((sysname, db), v) in enumerate(
            sorted(g.items(), key=lambda kv: (-kv[1]["tables"], kv[0][1])), 1):
        _, ev, conf = SYSTEM_MAP[db]
        mark = "" if conf == "高" else ADJ
        ks_db = [k for k in keys if k[0] == db]
        ph = sum(1 for k in ks_db for fname, _, _ in inv[k]["fields"] if is_ph(fname))
        pht = sum(1 for k in ks_db if all(is_ph(f) for f, _, _ in inv[k]["fields"]))
        sysrows.append([i, sysname, db, db_sources(ks_db),
                        v["tables"], v["fields"], ph, v["fields"] - ph, pht,
                        pct(v["tables"], len(keys)), conf, ev, mark])
    write_csv(os.path.join(OUT, "S0_系统清单_跨域.csv"),
              ["序号", "所属系统", "数据库名", "数据源名称", "表数", "输入字段行数",
               "其中占位行数", "实字段行数", "占位表数", "表数占比",
               "系统名置信度", "系统名证据", "代决标记"], sysrows)

    # ── ② 库清单 ──────────────────────────────────────────────────
    dbrows = []
    for i, db in enumerate(sorted(dbs, key=lambda d: (-sum(1 for k in keys if k[0] == d), d)), 1):
        ks = [k for k in keys if k[0] == db]
        f = sum(len(inv[k]["fields"]) for k in ks)
        ph = sum(1 for k in ks for fname, _, _ in inv[k]["fields"] if is_ph(fname))
        c = sum(1 for k in ks for _, fcn, _ in inv[k]["fields"] if fcn not in (None, ""))
        rc = 0
        for k in ks:
            for fname, fcn, _ in inv[k]["fields"]:
                if fcn in (None, "") and arc_filed.get((k[0], k[1], fname)):
                    rc += 1
        cnm = sum(1 for k in ks if tcn[k])
        au = sum(arc_uniq[k] for k in ks)
        dbrows.append([i, db, SYSTEM_MAP[db][0], db_sources(ks),
                       len(ks), f, ph, f - ph, au,
                       c, pct(c, f), cnm, len(ks), pct(cnm, len(ks)),
                       rc, pct(rc, f - c), pct(c + rc, f)])
    write_csv(os.path.join(OUT, "S0_库清单_跨域.csv"),
              ["序号", "数据库名", "所属系统", "数据源名称", "表数", "输入字段行数",
               "其中占位行数", "实字段行数", "存档唯一字段数（参考）",
               "有注释字段数", "注释覆盖率", "有中文名表数", "表数", "表中文名覆盖率",
               "存档可救字段数", "空注释可救率", "注释预计覆盖（补后可）"], dbrows)

    # ── ③ 主业务场景清单 ──────────────────────────────────────────
    scene_rows, union = [], set()
    for rank, (scene, roots) in enumerate(SCENES, 1):
        hit, ev = [], collections.Counter()
        for k in keys:
            m = sorted(tokens(k[1]) & roots)
            if m:
                hit.append(f"{k[1]}@{k[0]}")
                for x in m:
                    ev[x] += 1
                union.add(k)
        scene_rows.append({"rank": rank, "scene": scene, "ev": ev, "hit": hit, "n": len(hit)})
    scene_rows.sort(key=lambda x: (-x["n"], x["rank"]))
    out3 = []
    for i, x in enumerate([x for x in scene_rows if x["n"] > 0], 1):
        out3.append([i, x["scene"], "；".join(f"{a}×{b}" for a, b in x["ev"].most_common()),
                     x["n"], pct(x["n"], len(keys)), "；".join(x["hit"]),
                     "本批表英文名词根；非互斥计数；词根义见 S0_语境词表_跨域.csv；只列分布不下业务判定"])
    write_csv(os.path.join(OUT, "S0_主业务场景清单_跨域.csv"),
              ["排名", "场景（词根簇）", "证据词根（本批表名命中次数）", "命中表数",
               "占本批表数比（非互斥）", "命中表清单", "出处与口径"], out3)

    # ── ④ 语境词表（逐条带出处，字段中名证据取存档切片）────────────
    tname_freq, fname_freq = collections.Counter(), collections.Counter()
    field_cn = collections.defaultdict(list)
    table_cn_by_root = collections.defaultdict(list)
    for k in keys:
        tname_freq.update(tokens(k[1]))
        if tcn[k]:
            for t in tokens(k[1]):
                table_cn_by_root[t].append((k[1], k[0], tcn[k]))
        for fname, fcn, _ in inv[k]["fields"]:
            fname_freq.update(tokens(fname))
        for fname, fcn in arc_fcn.get(k, []):
            if fcn:
                for t in tokens(fname):
                    field_cn[t].append((k[1], fname, fcn))
    roots = set(tname_freq) | set(fname_freq)

    def verified(root, term):
        """返回 (出处句, 命中率, 样本数) 或 (None, None, None)。
        字段级证据按 (表名, 字段英文名) 去重：存档件同一字段可能在两个数据源镜像下各存一行。"""
        inst = list({(x[0], x[1]): x for x in field_cn.get(root, [])}.values())
        if inst:
            hit = [x for x in inst if term in x[2]]
            if hit:
                r = len(hit) / len(inst)
                return (f"本批字段注释核实（源=参考_第二批切片_S1存档.csv，按(表,字段)去重）："
                        f"含词根{root}的{len(inst)}个字段中{len(hit)}个中文名含「{term}」（{r * 100:.1f}%）；"
                        f"实例 {hit[0][0]}.{hit[0][1]}“{hit[0][2]}”", r, len(inst))
        tinst = table_cn_by_root.get(root, [])
        if tinst:
            hit = [x for x in tinst if term in x[2]]
            if hit:
                r = len(hit) / len(tinst)
                return (f"本批表中文名核实：含词根{root}的{len(tinst)}张表中{len(hit)}张中文名含「{term}」"
                        f"（{r * 100:.1f}%）；实例 {hit[0][0]}@{hit[0][1]}“{hit[0][2]}”", r, len(tinst))
        return None, None, None

    def strength(r):
        if r is None:
            return "（无）"
        if r >= 0.8:
            return "强（命中率≥80%）"
        if r >= 0.5:
            return "中（命中率50-80%）"
        if r >= 0.25:
            return "弱（命中率25-50%，词根多义）"
        return "存疑（命中率<25%，仅登记不采信为词义锚）"

    entries = []
    for dom, fname_csv in [("零售", "词根词典_零售.csv"), ("财务管理", "词根词典_财务管理.csv"),
                           ("信息科技", "词根词典_信息科技.csv"), ("商品采购", "词根词典_商品采购.csv"),
                           ("生产制造", "词根词典_生产制造.csv"), ("品牌创意与营销", "词根词典_品牌创意与营销.csv")]:
        p = os.path.join(DICT_DIR, fname_csv)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8-sig") as f:
            for lineno, row in enumerate(csv.DictReader(f), start=2):
                root = (row.get("词根") or "").upper()
                if root not in roots:
                    continue
                base = re.split(r"[（(:：\s]", row.get("中文名") or "")[0].strip()
                v, r, n = verified(root, base) if base else (None, None, None)
                if not v:
                    continue
                entries.append([root, row.get("中文名"), f"词根词典（{dom}）",
                                tname_freq[root], fname_freq[root],
                                f"词根词典_{dom}.csv:第{lineno}行（词根={root}，中文名={row.get('中文名')}，"
                                f"频率={row.get('频率')}，样本字段={row.get('样本字段')}）；{v}",
                                strength(r), "词典v1（2026-11-06）"])
    have = {e[0].upper() for e in entries}
    for root, term in CORE_GLOSS.items():
        if root in have or root not in roots:
            continue
        v, r, n = verified(root, term)
        if not v:
            continue
        entries.append([root, term, "域核心词根（本批实例核实）",
                        tname_freq[root], fname_freq[root], v, strength(r), VOCAB_VERSION])
    entries.sort(key=lambda e: (-(e[3] + e[4]), e[2].startswith("词根词典") is False, e[0]))
    vocabrows = [[i] + e for i, e in enumerate(entries, 1)]
    write_csv(os.path.join(OUT, "S0_语境词表_跨域.csv"),
              ["序号", "词根", "中文义", "词根类型", "本批表名频次", "本批字段名频次",
               "出处（逐条）", "证据强度", "版本"], vocabrows)

    # ── ⑤ L1/L2 建议（库级唯一出口）──────────────────────────────
    l1rows = []
    for i, db in enumerate(sorted(dbs, key=lambda d: (-sum(1 for k in keys if k[0] == d), d)), 1):
        ks = [k for k in keys if k[0] == db]
        krow = k05.get(db.lower())
        k05_l1 = (krow[3] or "") if krow else ""
        k05_l2 = (krow[4] or "") if krow else ""
        channels = []
        l1 = l2 = ""
        conf = "无证据"

        def mode_of(counter):
            items = {a: b for a, b in counter.items() if a and a != "None/None"}
            if not items:
                return None, None, 0, 0
            top, topn = sorted(items.items(), key=lambda x: (-x[1], x[0]))[0]
            return top, topn, sum(items.values()), len(items)

        # 通道 A'（最高权威）：平台四目录·业务目录「在挂属性归属」
        d_top, d_n, d_tot, d_kind = mode_of(dir_dist.get(db, {}))
        if d_top:
            ratio = d_n / d_tot
            conf = (f"高（在挂目录库级众数 {ratio * 100:.1f}%）" if ratio >= 0.5
                    else f"中（在挂目录库级众数 {ratio * 100:.1f}%，多义）" if ratio >= 0.25
                    else f"低（在挂目录库级众数 {ratio * 100:.1f}%，多义）")
            channels.append(
                f"平台四目录·业务目录「在挂属性归属」库级分布（{d_tot} 行）：" +
                "；".join(f"{a} {b}（{pct(b, d_tot)}）"
                         for a, b in dir_dist[db].most_common()))
        # 通道 A：混合目录（含未上架/待挂面，覆盖更广但权威度次之）
        m_top, m_n, m_tot, _ = mode_of(cat_dist.get(db, {}))
        if m_top:
            channels.append(
                f"混合目录·库级分布（{m_tot} 行）：" +
                "；".join(f"{a} {b}（{pct(b, m_tot)}）"
                         for a, b in cat_dist.get(db, {}).most_common()))
        if d_top:
            l1, l2 = d_top.split("/")[0], d_top.split("/")[1]
            if m_top and m_top.split("/")[0] != l1:
                channels.append(f"⚠两目录 L1 分歧：在挂目录={l1} ≠ 混合目录={m_top.split('/')[0]}")
        elif m_top:
            ratio = m_n / m_tot
            l1, l2 = m_top.split("/")[0], m_top.split("/")[1]
            conf = (f"高（混合目录库级众数 {ratio * 100:.1f}%）" if ratio >= 0.5
                    else f"中（混合目录库级众数 {ratio * 100:.1f}%，多义）" if ratio >= 0.25
                    else f"低（混合目录库级众数 {ratio * 100:.1f}%，多义）")
        # 通道 B：编目 K05
        if k05_l1:
            channels.append(f"编目K05《数据库L1L2建议》：L1={k05_l1}，L2={k05_l2 or '（空）'}"
                            f"（所属系统/数据源={krow[1]}，部门线索={krow[2]}）")
        if not l1 and k05_l1:
            l1, l2 = k05_l1, k05_l2
            conf = "中（仅编目K05 单通道）"
        elif l1 and k05_l1 and k05_l1 != l1:
            channels.append(f"⚠通道分歧：目录L1={l1} ≠ K05 L1={k05_l1}")
            conf += "；两通道L1分歧"
        # 通道 C：本批表语义（仅作补位证据，不单独定 L2）
        sem = collections.Counter()
        for k in ks:
            for root, scene in [(r, s) for s, rs in SCENES for r in rs]:
                if root in tokens(k[1]):
                    sem[scene] += 1
        channels.append("本批表名词根场景：" + "；".join(f"{a}×{b}" for a, b in sem.most_common(3)))
        mark = "" if conf.startswith("高") else ADJ
        # 通道 D：614 归口技术部门 → L1 佐证（由数据源部门线索反查）
        dept = (krow[2] if krow and krow[2] else "") or ""
        if not dept:
            dept = {"cms": "零售系统部", "etcloud": "财务系统部", "ai_label": "技术中台部",
                    "rpa_db": "电商系统部", "scs_cpp": "供应链系统部", "shop_ms_se": "零售系统部",
                    "retail_pgs": "零售系统部", "lemai_db": "电商系统部", "ias": "商品系统部",
                    "scs_qms": "供应链系统部", "scs_ssp": "供应链系统部"}.get(db, "")
        if dept:
            dd = collections.Counter({l1x: n for (d, l1x), n in dept_dom.items() if d == dept})
            if dd:
                channels.append(
                    f"614 归口技术部门佐证（部门={dept}）：" +
                    "；".join(f"{a} {b} 行" for a, b in dd.most_common(3)))
                if l1 and dd.most_common(1)[0][0] == l1:
                    channels.append("→ 与建议 L1 一致（佐证成立）")
                elif l1:
                    top_d2, top_n2 = dd.most_common(1)[0]
                    has_direct = bool(dir_dist.get(db)) or bool(cat_dist.get(db))
                    if has_direct:
                        if db in A7_RULING:
                            # MUL-186 M1：该库落值将由 A7_RULING 覆盖，此处禁以旧通道值作「建议 L1」
                            # 基准表述（与行内落值自相矛盾）——按库条件化改过去时，未进 A7_RULING 的库
                            # 走原表述，禁一刀切
                            _r1, _r2 = A7_RULING[db][0], A7_RULING[db][1]
                            channels.append(
                                f"△归口部门佐证 L1（{top_d2} {top_n2}/{sum(dd.values())}="
                                f"{pct(top_n2, sum(dd.values()))}）与当时建议通道 L1（{l1}）分歧"
                                f" —— 记为「部门面 vs 数据域面」口径差异；本库已有库级直接归属证据"
                                f"（{d_tot or m_tot} 行）优先；A7 裁定前曾以该值作建议基准，"
                                f"MUL-134 已裁{_r1}/{_r2}，见下 A7 段")
                        else:
                            # 已有库级直接归属证据（在挂目录/混合目录）→ 部门面仅记口径差异，不推翻
                            channels.append(
                                f"△归口部门佐证 L1（{top_d2} {top_n2}/{sum(dd.values())}="
                                f"{pct(top_n2, sum(dd.values()))}）≠ 建议 L1（{l1}）"
                                f" —— 记为「部门面 vs 数据域面」口径差异；本库已有库级直接归属证据"
                                f"（{d_tot or m_tot} 行）优先，部门面不推翻建议值、不升级代决")
                    else:
                        # 无任何库级直接归属证据 → 部门面成为唯一具名通道，分歧须代决
                        # MUL-186 M1：ias 落值已由 A7_RULING 裁为零售/电商运营，此处按库条件化
                        # 改过去时（禁以旧值「商品采购」作「建议 L1」表述），未进 A7_RULING 的库
                        # 走原表述
                        if db in A7_RULING:
                            _r1, _r2 = A7_RULING[db][0], A7_RULING[db][1]
                            channels.append(
                                f"⚠归口部门佐证 L1（{top_d2} {top_n2}/{sum(dd.values())}="
                                f"{pct(top_n2, sum(dd.values()))}）与当时编目 K05 L1（{l1}）分歧"
                                f" —— 无库级直接归属证据，两通道均具名，不静默消解；"
                                f"A7 裁定前曾整体升级人工裁定，MUL-134 已裁{_r1}/{_r2}，见下 A7 段")
                        else:
                            channels.append(
                                f"⚠归口部门佐证 L1（{top_d2} {top_n2}/{sum(dd.values())}="
                                f"{pct(top_n2, sum(dd.values()))}）≠ 建议 L1（{l1}）"
                                f" —— 无库级直接归属证据，两通道分歧，整体标代决待人工裁定")
                        conf += f"；归口部门佐证L1={top_d2}（分歧，代决）"
                        mark = ADJ
        # 通道 E：同库先例（环节5 挂起196 终审裁定单，仅 ias 库有）
        if db == "ias" and prec_ias_n:
            channels.append(
                f"同库先例（环节5 挂起196 终审裁定单，{prec_ias_n} 条）：" +
                "；".join(f"{a} {b} 条（{pct(b, prec_ias_n)}）" for a, b in prec_ias.most_common()) +
                "；先例主体为商品属性/AI识别族，与本批 2 表同对象族")
            top_prec_l1 = prec_ias.most_common(1)[0][0].split("/")[0]
            if l1 and top_prec_l1 != l1:
                # MUL-186 M1：本分支仅 ias 触发；ias 落值已由 A7_RULING 裁定，按库条件化改
                # 过去时口吻（与行内落值同向），不再写「建议值保留编目 K05」这一与落值矛盾的表述
                if db in A7_RULING:
                    _r1, _r2 = A7_RULING[db][0], A7_RULING[db][1]
                    channels.append(
                        f"⚠先例 L1（{top_prec_l1}，{pct(prec_ias.most_common(1)[0][1], prec_ias_n)}）"
                        f"与编目 K05 L1（{l1}）分歧 —— 两通道均具名，**不静默消解**；"
                        f"A7 裁定前曾拟保留编目 K05，MUL-134 已裁{_r1}/{_r2}，见下 A7 段")
                else:
                    channels.append(
                        f"⚠先例 L1（{top_prec_l1}，{pct(prec_ias.most_common(1)[0][1], prec_ias_n)}）"
                        f"与编目 K05 L1（{l1}）分歧 —— 两通道均具名，**不静默消解**，"
                        f"建议值保留编目 K05 并整体标代决")
                mark = ADJ
                conf += f"；两通道L1分歧（K05={l1} vs 同库先例={top_prec_l1}）"
        # 通道 C+：无目录/K05 L2 证据时，按表族语义给出参考候选（不采用为建议值）
        if db in SEM_CANDIDATE and (not l2 or l2 == ""):
            c_l1, c_l2, c_ev = SEM_CANDIDATE[db]
            channels.append(f"语义参考候选：L1={c_l1}／L2={c_l2}——{c_ev}")
            if l1 and c_l1 != l1:
                channels.append(f"⚠候选 L1 与登记通道不一致：登记={l1}，候选={c_l1}（分歧留代决）")
            if not l1:
                l1 = f"（待定）参考候选 {c_l1}"
                # MUL-186 M1：rpa_db 落值已由 A7_RULING 裁定，按库条件化改过去时口吻（与行内
                # 落值「零售/电商运营」同向），不再写与落值矛盾的「不作建议值」；未进 A7_RULING
                # 的库走原表述
                if db in A7_RULING:
                    _r1, _r2 = A7_RULING[db][0], A7_RULING[db][1]
                    channels.append(
                        f"A7 裁定前：L1 无目录/编目登记通道，候选值仅作参考、未采为建议值"
                        f"（MUL-134 已裁{_r1}/{_r2}，见下 A7 段）")
                else:
                    channels.append("L1 无目录/编目登记通道，候选值仅作参考不作建议值")
                # 与 614 归口部门佐证交叉核验：不一致必须显式登记，禁静默采用表族候选
                if dept:
                    dd2 = collections.Counter(
                        {l1x: n for (d, l1x), n in dept_dom.items() if d == dept})
                    if dd2:
                        top_d, top_dn = dd2.most_common(1)[0]
                        if top_d != c_l1:
                            # MUL-186 M1：该库落值将由 A7_RULING 覆盖，按库条件化改过去时口吻
                            # （不得再含「不作建议值」字面——与行内落值自相矛盾）；l1="待定" 与
                            # conf 追加句两处副作用保持原样不变
                            if db in A7_RULING:
                                _r1, _r2 = A7_RULING[db][0], A7_RULING[db][1]
                                channels.append(
                                    f"⚠候选 L1（{c_l1}）与 614 归口部门佐证（{dept}→{top_d} "
                                    f"{top_dn}/{sum(dd2.values())}={pct(top_dn, sum(dd2.values()))}）不一致；"
                                    f"⚠两通道分歧（表族候选 vs 归口部门）—— A7 裁定前曾升级人工裁定，"
                                    f"MUL-134 已裁{_r1}/{_r2}，见下 A7 段")
                            else:
                                channels.append(
                                    f"⚠候选 L1（{c_l1}）与 614 归口部门佐证（{dept}→{top_d} "
                                    f"{top_dn}/{sum(dd2.values())}={pct(top_dn, sum(dd2.values()))}）不一致"
                                    f" —— **两通道分歧，L1 不作建议值，整体升级人工裁定**")
                            l1 = "待定"
                            conf = conf + "；表族候选 vs 归口部门 两通道 L1 分歧"
            l2 = f"（待定）参考候选 {c_l2}"
            conf = conf + "；L1/L2 由表族语义候选，未采信为建议值"
            mark = ADJ
        if not l1:
            l1 = "待定"
            mark = ADJ
        # A7 队长裁定落值（MUL-155 增量补丁）：覆盖最终值，证据列原文保留＋末尾追加三路投票行
        if db in A7_RULING:
            r_l1, r_l2, r_conf, r_mark, r_ev = A7_RULING[db]
            channels.append(r_ev)
            l1, l2, conf, mark = r_l1, r_l2, r_conf, r_mark
        l1rows.append([i, db, SYSTEM_MAP[db][0],
                       db_sources(ks),
                       (krow[2] if krow and krow[2] else "（无）"),
                       l1, l2 or "（待S1实测补）", DOMAIN_PKG_VER.get(l1, ""), conf, mark,
                       "\n".join(channels),
                       "库级归属唯一出口（V3.1 D8）；不另出第二份 L1/L2 建议；只剖析不判业务性"])
    write_csv(os.path.join(OUT, "S0_L1L2建议_跨域.csv"),
              ["序号", "数据库名", "所属系统", "数据源名称", "部门线索", "建议L1", "建议L2",
               "域包版本号", "L2置信度", "代决标记", "证据（分通道）", "口径"], l1rows)

    db_l1l2 = {r[1]: (r[5], r[6], r[8], r[9]) for r in l1rows}

    # ── ⑥ 表级 L2 建议（72 行，不越位到 L3）──────────────────────
    tabrows = []
    for i, k in enumerate(sorted(keys, key=lambda k: (k[0], k[1])), 1):
        l1, l2, conf, mark = db_l1l2[k[0]]
        tk = tokens(k[1])
        # 表级场景簇（最强命中）
        best, bestn = "", 0
        for scene, roots in SCENES:
            m = len(tk & roots)
            if m > bestn:
                best, bestn = scene, m
        c = cat_tab.get(k[1].lower())
        ev = []
        ev.append(f"表名场景簇={best or '（无命中）'}")
        if c:
            ev.append("混合目录关联数据表反查：" + "；".join(f"{a}（{b}）" for a, b in c.most_common(3)))
        else:
            ev.append("混合目录无同名关联数据表（无法实测，非伪 0）")
        if tcn[k]:
            ev.append(f"表中文名={tcn[k]}（{tcn_src[k]}）")
        tabrows.append([i, k[0], k[1], tcn[k], len(inv[k]["fields"]), l1, l2,
                        conf, mark, best or "（无）", "；".join(ev)])
    write_csv(os.path.join(OUT, "S0_表级L2建议_跨域.csv"),
              ["序号", "数据库名", "表英文名称", "表中文名称", "字段数", "建议L1", "建议L2",
               "L2置信度", "代决标记", "表级场景簇", "证据"], tabrows)

    # ── ⑦ 跨库同名对照（批内 + 全库表清单反查）───────────────────
    rows7 = []
    batch_lower = {k[1].lower(): k for k in keys}
    n = 0
    for lname, k in sorted(batch_lower.items()):
        others = [x for x in corpus.get(lname, []) if (x[0], x[1]) != k]
        if not others:
            continue
        n += 1
        bl1, bl2 = db_l1l2[k[0]][0], db_l1l2[k[0]][1]
        oth = []
        oth_l1 = set()
        for db, tn, cn in others:
            cd = cat_dist.get(db, {})
            o = cd.most_common(1)[0][0] if cd else "（无目录锚点）"
            if cd:
                oth_l1.add(o.split("/")[0])
            oth.append(f"{db}.{tn}（{cn}，参照L1/L2={o}）")
        diverge = ""
        if oth_l1 and bl1 not in oth_l1:
            diverge = f"{ADJ} 跨库同名L1归属分歧：本批={bl1}，同表族={sorted(oth_l1)}"
        rows7.append([n, k[1], tcn.get(k, ""), f"{k[0]}",
                      f"{bl1}/{bl2}", "；".join(oth),
                      "是" if diverge else "否", diverge or "同表族未见 L1 分歧",
                      "批内 72 表 72 唯一表名（零跨库同名）；本表与全库表清单（2497 表）反查得同表族；"
                      "参照 L1/L2 取自混合目录库级众数，无目录锚点记「无目录锚点」不记 0"])
    write_csv(os.path.join(OUT, "S0_跨库同名对照_跨域.csv"),
              ["序号", "表英文名称", "表中文名称", "本批所在库", "本批L1/L2建议",
               "同表族的批外成员（库.表，中文名，参照L1/L2）", "是否存在L1归属分歧",
               "分歧内容/代决", "口径"], rows7)

    # ── ⑧ 域级档（CSV 主脊：72 行）───────────────────────────────
    rows8 = []
    for i, k in enumerate(sorted(keys, key=lambda k: (k[0], k[1])), 1):
        l1, l2, conf, mark = db_l1l2[k[0]]
        tk = tokens(k[1])
        best, bestn = "", 0
        for scene, roots in SCENES:
            m = len(tk & roots)
            if m > bestn:
                best, bestn = scene, m
        c = cat_tab.get(k[1].lower())
        src_ch = []
        if cat_dist.get(k[0]):
            src_ch.append(f"目录库级：{cat_dist[k[0]].most_common(1)[0][0]}")
        if k05.get(k[0].lower()):
            src_ch.append(f"K05 L1={k05[k[0].lower()][3] or '空'}")
        if c:
            src_ch.append(f"表级目录反查：{c.most_common(1)[0][0]}")
        nrow = len(inv[k]["fields"])
        nph = sum(1 for fname, _, _ in inv[k]["fields"] if is_ph(fname))
        rows8.append([i, k[0], k[1], tcn[k], tcn_src[k], nrow, nrow - nph, arc_uniq[k],
                      nph, SYSTEM_MAP[k[0]][0], dsrc[k] or "（缺失）", dsrc_src[k],
                      l1, l2, conf, mark, best or "（无）",
                      "；".join(src_ch) or "（仅表语义，无登记通道证据）",
                      "第三批 S1 字段中名补全主通道=参考_第二批切片_S1存档.csv"])
    write_csv(os.path.join(OUT, "S0_域级档_跨域.csv"),
              ["序号", "数据库名", "表英文名称", "表中文名称", "表中文名来源",
               "输入字段行数", "实字段行数", "存档唯一字段数（参考）", "占位行数",
               "所属系统", "数据源名称", "数据源来源", "建议L1", "建议L2", "L2置信度",
               "代决标记", "表级场景簇", "证据通道", "下站交接"], rows8)

    return dict(keys=keys, inv=inv, field_rows=field_rows, dbs=dbs, tcn=tcn,
                ph_rows=ph_rows, ph_tables=ph_tables, real_rows=real_rows,
                tcn_src=tcn_src, dsrc=dsrc, cn_hit=cn_hit, rescue=rescue,
                sysrows=sysrows, dbrows=dbrows, out3=out3, vocabrows=vocabrows,
                l1rows=l1rows, tabrows=tabrows, rows7=rows7, rows8=rows8,
                blank_cn=blank_cn, l3set=l3set, scene_rows=scene_rows)


if __name__ == "__main__":
    r = build()
    print(f"表 {len(r['keys'])} / 字段行 {r['field_rows']}（含占位 {r['ph_rows']}，实字段 "
          f"{r['real_rows']}）/ 库 {len(r['dbs'])} / 占位表 {len(r['ph_tables'])}")
    print(f"系统清单 {len(r['sysrows'])} 行 · 库清单 {len(r['dbrows'])} 行 · "
          f"场景簇 {len(r['out3'])} 行 · 语境词表 {len(r['vocabrows'])} 条")
    print(f"L1L2 建议 {len(r['l1rows'])} 行 · 表级L2 {len(r['tabrows'])} 行 · "
          f"同名对照 {len(r['rows7'])} 行 · 域级档 {len(r['rows8'])} 行")
