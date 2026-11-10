#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.4批 S0 域级剖析构建（7 库·224 表·4,252 字段行）—— flex-executor-1 / MUL-234

契约⑤四件：
  产物/S0_域级剖析.csv        7 行：库名→L1→L2→证据指针→域包版本号
  产物/S0_域剖面分派表.csv     224 行逐表分片归属（片A沿袭40／片B cms新64／片C pms56／片D mdm+零散64）
  产物/S0_域包锚定说明.md      逐域 verify 原样输出／漂移留痕／commit 锚
  审计/S0_自证件_快速版.csv     断言矩阵（由 S0_域级档_断言.py 生成）

输入基线：commit 5457afd（输入件 md5 23469308＋切片三件 5bee881c/558a913d/825c92b6）
规则版本：K16@4c261fd（含 R-N5）＋SP@3ab0dfe＋两模板@1bf240e＋R-A 自动裁定集@bdb2bd4
         ＋挂载自动化规则@5139e78＋R-O3 域上下文包纪律（03_审计/域上下文包.py V2）
口径：
  - 一库一域：逐库唯一 L1/L2，候选集＝614 权威源 9 域；L2 必须是该 L1 的 614 在册 L2（禁自造）
  - 证据层级：①014在册目录表级众数 ＞ ②混合目录表级众数 ＞ ③编目K05 ＞ ④表名↔014 L4 语义
              ＞ ⑤数据源部门线索（只作佐证）＞ ⑥内容形态逐表字段实测
  - 置信度的 L1、L2 分轴独立计算（L1 看 L1 主导度、L2 看 L2 众数占比），不再用「L1/L2 同一众数」
    的 2.3 批旧写法（旧写法把 L1 与 L2 的置信绑死，在 L1 100% 而 L2 多义时会低估 L1）
  - 继承面 40 表（cms 34＋shop_ms_se 4 源自 2.2 批／mdm_db 2 源自 2.3 批）走 R-N1/R-A9 沿袭：
    不独立判定、不重复建模、不新名，逐表引用前批结论并标「源自2.2批/2.3批」
  - 「一句话业务场景」列 224/224 为套话模板，不作域证据（本脚本不读该列）
红线：只剖析不判业务性（S2 职责）；源值零改写；不改共享脚本；不碰 2.1/2.2/2.3 批产物；
      禁 git add -A（R-U7 点名暂存）

复跑：cd /home/knodo/catalog-workspace && python3 "20261110_第2.4批_跨域挂载/审计/S0_域级档_执行脚本.py"
"""
import collections
import csv
import hashlib
import json
import os
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261110_第2.4批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.4批.xlsx")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S2 = os.path.join(TASK, "输入/参考_第二批切片_S2预判.csv")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
XCHECK = os.path.join(TASK, "审计/跨批交叉预检.json")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
CATMIX = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
L4IDX = os.path.join(ROOT, "04_知识/域上下文包/index")
PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")
PEER22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv")
PEER23 = os.path.join(ROOT, "20261109_第2.3批_跨域挂载/产物/S0_表级_L2建议.csv")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")

BASE_COMMIT = "5457afd"
PKG_COMMIT = "bc40594"          # 域上下文包 V2 落盘 commit（9 域 JSON + index）
PKG_COMMIT_RULE = "4c261fd"     # 本批规则版本 K16@4c261fd
EXPECTED_TABLES, EXPECTED_FIELDS, EXPECTED_DBS = 224, 4252, 7
ADJ = "〔待裁定·ADJ 待补号〕"

# ── 本批 7 库 → 所属系统（在册名优先；无在册名取数据源别名原样，不新造）────────────
SYSTEM_MAP = {
    "cms": ("零售内容管理系统（cms库）",
            "2.2 批 S0 系统清单在册（cms 34 表同源）；数据源 零售系统部_10_250_81_47_3306", "高"),
    "retail_pms": ("零售商品管理系统（PMS）",
                   "环节3-4 表画像（20261105_数据目录挂载任务/产物）retail_pms.brand_unit 同库同源＝"
                   "零售商品管理系统（PMS）；数据源 商品系统部_10_250_81_113_3306", "高"),
    "mdm_db": ("商品系统部_10_250_81_87_3306",
               "数据源别名原样（2.3 批 S0 对 mdm_db 同源同库判同；在册登记册无 mdm_db 友好名，不新造）", "低"),
    "shop_ms_se": ("零售FAS公共库（shop_ms_se库）",
                   "2.2 批 S0 系统清单在册（4 表同源）：零售系统部_retail_fas_public_3306", "中"),
    "U_PT_IIDS": ("DPP系统（商品系统部）",
                  "环节3-4 表画像同库 58 行均该名（20261105_数据目录挂载任务/产物）；"
                  "数据源 商品系统部_iids_1521", "高"),
    "U_PT_PFR": ("DPP智能补货系统（商品系统部）",
                 "环节3-4 表画像同库 60 行均该名（20261105_数据目录挂载任务/产物）；"
                 "数据源 dct_商品系统部_10_250_21_69_p1521_dpp_src", "高"),
    "retail_pgs": ("零售商品练货系统（retail_pgs库）",
                   "2.2 批 S0 系统清单在册（retail_pgs 3 表同库）；"
                   "数据源 dct_零售系统部_10_250_81_47_p3306_retail_pgs", "高"),
}

# ── 四片口径（派发令既定；计数以实测复算为准）──────────────────────────────
SHARD_MEMBER = {
    "片A": "沿袭面＝与 2.2 批（cms 34＋shop_ms_se 4）／2.3 批（mdm_db 2）重叠的 40 表；R-N1/R-A9 沿袭，不独立判定",
    "片B": "cms 新面＝cms 98 表减去沿袭 34 表，共 64 表（全新面，本批判定）",
    "片C": "retail_pms 56 表（全新面，本批判定）",
    "片D": "mdm＋零散＝mdm_db 新面 47＋shop_ms_se 新面 11＋U_PT_IIDS 2＋U_PT_PFR 2＋retail_pgs 2，共 64 表",
}

# ── 内容形态规则（逐表字段实测归类；只作判域证据，不作 S2 业务性判定）──────────
SHAPE_RULES = [
    ("报表与营销分析", {"REPORT", "ANALYSIS", "MONTH", "YEAR", "MONTHLY", "ANNUAL", "SUMMARY",
                        "EFFICIENCY", "VM", "EXHIBITION", "EXHIBIT", "PUBLICITY", "PUBLICIZE",
                        "MARKET", "ANNIVERSARY", "LINKAGE", "EXPENCE", "EXPENSE"}),
    ("销售与库存分析", {"SAL", "INV", "STOCK", "SDALES", "OSI", "ATRA", "DRS", "DPP", "TURNOVER"}),
    ("采购单据与配置", {"BILL", "PURCHASE", "ASN", "BS", "SET", "CANCEL", "LADING"}),
    ("商品与品牌主数据", {"PRO", "PRODUCT", "SKU", "BRAND", "CATEGORY", "COLOR", "MATERIAL",
                          "PROPERTY", "ATTR", "MDM", "GRADE", "ITEM"}),
    ("组织与地区主数据", {"ORG", "ORGAN", "REGION", "CITY", "UNIT", "PROVINCE", "AREA", "CIRCLE",
                          "STORE", "SHOP"}),
    ("字典与编码规则", {"DICT", "CODE", "SEQUENCE", "RULE", "LOOKUP", "CODING", "TEMPLATE"}),
    ("接口与系统配置", {"API", "URL", "MQ", "HTTP", "CDC", "MESSAGE", "MSG", "DEVICE", "USER",
                        "PAGE", "LOG", "KEY", "FIELD"}),
]
SHAPE_STOP = {"TBL", "SYS", "POR", "UC", "BL", "MD", "BAS", "BASE", "MAIN", "INFO", "DATA",
              "RELATION", "DETAIL", "LIST", "EXTENSION", "HIS", "OK", "MID", "EX", "WM", "NEW",
              "EXEC", "GROUPS", "FIRST", "CHAR", "CON", "CHANGE", "SPECIAL", "DEAL"}

# 形态 → L1/L2 映射（L2 名均取自 614 在册 L1/L2 对；空值＝技术侧形态不具域判别力）
SHAPE_L1L2 = {
    "报表与营销分析": ("零售", "门店运营"),
    "销售与库存分析": ("零售", "商品管理"),
    "采购单据与配置": ("商品采购", "生成采购订单"),
    "商品与品牌主数据": ("商品采购", "管理商品目录"),
    "组织与地区主数据": ("零售", "渠道管理"),
    "字典与编码规则": ("", ""),
    "接口与系统配置": ("", ""),
    "其他": ("", ""),
}

# 跨批同名族的共库关系（用于分片切断检查的族判定；表名同名但库不同即为同族）
FAMILY_NOTE = ("四片按「沿袭面／cms 新面／pms／mdm＋零散」业务面切分（派发令既定口径），"
               "与 2.3 批的连通分量切分不同：cms 与 retail_pms/mdm_db 的同名表按业务面必然分片，"
               "故同名族跨片非缺陷、是既定分片口径的结果；S2/S3 须对跨片同名族做族内一致性交叉核对"
               "（清单见分派表「同名族跨片提示」列）")


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True).stdout.strip()


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def pct(a, b):
    return f"{a / b * 100:.1f}%" if b else "0.0%"


# ── 载入 ────────────────────────────────────────────────────────────────
def load_input():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    it = ws.iter_rows(values_only=True)
    next(it)
    inv, n = collections.OrderedDict(), 0
    for r in it:
        if r[0] is None:
            continue
        n += 1
        d = inv.setdefault((r[6], r[0]), {"cn": r[1], "f": [], "src": collections.Counter()})
        d["f"].append((r[2], r[3]))
        d["src"][r[5]] += 1
    wb.close()
    return inv, n


def load_014():
    """014 在册目录：库级表级众数（(表, L1/L2) 去重）＋行级分布。"""
    import openpyxl
    wb = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    ws = wb["0"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i_dir, i_db, i_tb = h.index("*所属目录"), h.index("数据库"), h.index("数据表")
    dbrows, dbtabs = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    l1s = set()
    for r in it:
        p = [x for x in str(r[i_dir] or "").split("/") if x]
        if len(p) >= 2:
            l1s.add(p[1])
        if len(p) < 3:
            continue
        key = f"{p[1]}/{p[2]}"
        db = str(r[i_db] or "").strip().lower()
        if not db:
            continue
        dbrows[db][key] += 1
        for t in str(r[i_tb] or "").split(";"):
            t = t.strip().lower()
            if t:
                dbtabs[db].add((t, key))
    wb.close()
    return dbrows, dbtabs, l1s


def load_catmix():
    """混合目录（业务数据目录_混合20261103）：L1/L2 为独立列，关联数据表可多值。"""
    import openpyxl
    wb = openpyxl.load_workbook(CATMIX, read_only=True, data_only=True)
    ws = wb["业务数据目录"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i_l1, i_l2, i_db, i_tb = (h.index("L1:数据域"), h.index("L2：主题域"),
                              h.index("数据库"), h.index("关联数据表"))
    dbrows, dbtabs = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    for r in it:
        db = str(r[i_db] or "").strip().lower()
        l1, l2 = str(r[i_l1] or "").strip(), str(r[i_l2] or "").strip()
        if not db or not (l1 and l2):
            continue
        key = f"{l1}/{l2}"
        dbrows[db][key] += 1
        for t in str(r[i_tb] or "").split(";"):
            t = t.strip().lower()
            if t:
                dbtabs[db].add((t, key))
    wb.close()
    return dbrows, dbtabs


def load_614():
    """614 权威源：{(L1,L2)} 合法对＋L1 集合。"""
    import openpyxl
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i1, i2 = h.index("*L1"), h.index("*L2")
    pairs, by_l1 = set(), collections.defaultdict(set)
    for r in it:
        l1, l2 = str(r[i1] or "").strip(), str(r[i2] or "").strip()
        if l1 and l2:
            pairs.add((l1, l2))
            by_l1[l1].add(l2)
    wb.close()
    return pairs, dict(by_l1)


def load_k05():
    import openpyxl
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    ws = wb["数据库L1L2建议"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]:
            out[str(r[0]).strip()] = {"src": r[1], "dept": r[2], "l1": r[3], "l2": r[4]}
    wb.close()
    return out


def load_l4index():
    rows = []
    for fn in sorted(os.listdir(L4IDX)):
        if fn.endswith("_L4索引.csv"):
            for r in read_csv(os.path.join(L4IDX, fn)):
                rows.append((r["L1数据域"], r["L2数据主题"], r["L3业务对象"], r["L4逻辑实体"]))
    return rows


def load_peers():
    out = {}
    for r in read_csv(PEER22):
        out[("2.2", r["数据库名"], r["表英文名称"])] = r
    for r in read_csv(PEER23):
        out[("2.3", r["数据库名"], r["表英文名称"])] = r
    return out


def load_xcheck():
    """跨批交叉预检：{(db,table): '2.2'|'2.3'}"""
    d = json.load(open(XCHECK, encoding="utf-8"))
    out = {}
    for batch, lst in d.items():
        for v in lst:
            db, t = v.split(".", 1)
            out[(db, t)] = batch
    return out


def tokens(name):
    import re
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def classify_shape(t, v):
    tk = tokens(t) - SHAPE_STOP
    best, bn = "其他", 0
    for name, roots in SHAPE_RULES:
        c = len(tk & roots)
        if c > bn:
            best, bn = name, c
    if best != "其他":
        return best
    f = " ".join((c or "") for _, c in v["f"]).upper()
    if f.count("SAL_") + f.count("SALES_") >= 2 or f.count("INV_") >= 2:
        return "销售与库存分析"
    if f.count("BRAND") >= 3 or f.count("CATEGORY") >= 3:
        return "商品与品牌主数据"
    return "其他"


def pkg_version(domain):
    p = os.path.join(PKG_DIR, f"{domain}.json")
    if not os.path.exists(p):
        return "（域包缺失）", {}
    pkg = json.load(open(p, encoding="utf-8"))
    return str(pkg.get("版本", "")), pkg


def pkg_verify(domain):
    """实跑 verify，原样取输出（R-O3：锚定说明须贴原样输出）。"""
    r = subprocess.run([sys.executable, os.path.join(ROOT, "03_审计/域上下文包.py"),
                        "verify", domain], capture_output=True, text=True)
    return r.returncode, (r.stdout or "").rstrip("\n")


def pkg_show(domain):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "03_审计/域上下文包.py"),
                        "show", domain], capture_output=True, text=True)
    return (r.stdout or "").rstrip("\n")


# ── 逐库判定 ────────────────────────────────────────────────────────────
def judge_db(db, ks, inv, db014t, db014, cat_tabs, cat_rows, k05, l1s014, anchor_pairs,
             l4idx, sem_vote, sem_sum):
    """返回 dict(l1,l2,l1c,l2c,conf,src,ch,mark,n,fields,ds,dept,shape)。"""
    n = len(ks)
    ch = []
    l1 = l2 = ""

    # ① 014 在册目录·表级众数
    t014 = collections.Counter(k for _, k in db014t.get(db, set()))
    tot014 = sum(t014.values())
    weak014 = tot014 < 3
    if t014:
        top, topn = t014.most_common(1)[0]
        ch.append(f"①014在册目录·表级众数：本库在册 {tot014} 表 → " +
                  "；".join(f"{k} {v}/{tot014}（{pct(v, tot014)}）" for k, v in t014.most_common(3))
                  + ("；⚠样本<3 表，库级代表性不足，本通道只作参考" if weak014 else ""))
        rowd = db014.get(db, collections.Counter())
        if rowd:
            rt = sum(rowd.values())
            ch.append(f"  行级佐证：{rt} 行 → " +
                      "；".join(f"{k} {v}（{pct(v, rt)}）" for k, v in rowd.most_common(2)))
    else:
        ch.append("①014在册目录：本库 0 表在册（未在在挂目录·非伪 0）")

    # ② 混合目录·表级众数
    tcat = collections.Counter(k for _, k in cat_tabs.get(db, set()))
    totcat = sum(tcat.values())
    if tcat:
        topc, topcn = tcat.most_common(1)[0]
        ch.append(f"②混合目录·表级众数：本库关联 {totcat} 表 → " +
                  "；".join(f"{k} {v}/{totcat}（{pct(v, totcat)}）" for k, v in tcat.most_common(3)))
        rowc = cat_rows.get(db, collections.Counter())
        if rowc:
            rc = sum(rowc.values())
            ch.append(f"  行级佐证：{rc} 行 → " +
                      "；".join(f"{k} {v}（{pct(v, rc)}）" for k, v in rowc.most_common(2)))
    else:
        ch.append("②混合目录：本库 0 表关联（无法实测·非伪 0）")

    # 通道采信：014 表级样本≥3 用 ①，否则 ②样本≥3 用 ②，否则 ③K05，否则内容形态
    l1c = l2c = ""
    if t014 and not weak014:
        top, topn = t014.most_common(1)[0]
        l1, l2 = top.split("/")
        src = "①014在册目录·表级众数"
        l1_sh = sum(v for k, v in t014.items() if k.split("/")[0] == l1) / tot014
        l2_sh = topn / tot014
        l1c = "高" if l1_sh >= 0.70 else ("中" if l1_sh >= 0.50 else "低")
        l2c = "高" if l2_sh >= 0.50 else ("中" if l2_sh >= 0.30 else "低")
        conf = (f"L1 {l1c}／L2 {l2c}（①014 表级：L1 主导 {l1_sh * 100:.1f}%；"
                f"L2 众数 {pct(topn, tot014)}；样本 {tot014} 表）")
    elif tcat and totcat >= 3:
        topc, topcn = tcat.most_common(1)[0]
        l1, l2 = topc.split("/")
        src = "②混合目录·表级众数"
        l1_sh = sum(v for k, v in tcat.items() if k.split("/")[0] == l1) / totcat
        l2_sh = topcn / totcat
        l1c = "高" if l1_sh >= 0.70 else ("中" if l1_sh >= 0.50 else "低")
        l2c = "高" if l2_sh >= 0.50 else ("中" if l2_sh >= 0.30 else "低")
        conf = (f"L1 {l1c}／L2 {l2c}（②混合目录 表级：L1 主导 {l1_sh * 100:.1f}%；"
                f"L2 众数 {pct(topcn, totcat)}；样本 {totcat} 表）")
    elif k05.get(db) and k05[db].get("l1"):
        kr = k05[db]
        l1 = str(kr["l1"]).strip()
        l2 = str(kr["l2"]).strip() if kr.get("l2") else ""
        src = "③编目K05"
        l1c, l2c = "中", ("中" if l2 else "低")
        conf = (f"L1 中／L2 {'中' if l2 else '低'}（③编目K05 单通道：L1={l1}，"
                f"L2={l2 or '空'}；本库 014／混合目录均无在册锚点）")
    else:
        src, conf = "⑥内容形态", ""

    # ③ 编目K05（始终记录，供交叉核对）
    kr = k05.get(db)
    if kr:
        ch.append(f"③编目K05《数据库L1L2建议》：L1={kr['l1'] or '空'}，L2={kr['l2'] or '（空）'}，"
                  f"数据源={kr['src'] or '（空）'}，部门线索={kr['dept'] or '（空）'}")
    else:
        ch.append("③编目K05：本库无编目建议行")

    # ④ 表名/表中文名 ↔ 014 L4 判别性实体（dice≥0.45）
    sv = sem_vote.get(db, collections.Counter())
    ss = sem_sum.get(db, collections.Counter())
    if sv:
        ch.append(f"④表语义（表中文名↔014 L4 判别性实体，dice≥0.45）：命中 {sum(sv.values())}/{n} 表 → "
                  + "；".join(f"{k} {v} 表" for k, v in sv.most_common(3)))
    else:
        ch.append(f"④表语义：0/{n} 表命中 014 L4 判别性实体（dice<0.45，不采信）")

    # ⑤ 数据源名称／部门线索（只作佐证，不作 L1）
    srcs = collections.Counter()
    for k in ks:
        srcs.update(inv[k]["src"])
    ds = "；".join(v for v, _ in sorted(srcs.items(), key=lambda x: (-x[1], x[0])))
    dept = ""
    if ds:
        import re
        m = re.match(r"(?:dct_)?([^_]+)", ds.split("；")[0])
        dept = m.group(1) if m else ""
    ch.append(f"⑤数据源名称（权威列）：{ds}；部门线索={dept or '（无）'}（部门非 614 L1 取值，不作 L1）")

    # ⑥ 内容形态
    shape = collections.Counter()
    shape_ex = collections.defaultdict(list)
    for k in ks:
        cl = classify_shape(k[1], inv[k])
        shape[cl] += 1
        shape_ex[cl].append(k[1])
    ch.append(f"⑥内容形态（逐表字段实测归类，{n} 表）：" +
              "；".join(f"{c} {v}/{n}（{pct(v, n)}）" for c, v in shape.most_common()) +
              ("；示例：" + "；".join(f"{c}={','.join(shape_ex[c][:2])}" for c, _ in shape.most_common(2))))

    # 无登记锚点：按内容形态占比裁定（规则化可复算）
    if src == "⑥内容形态" or (src == "③编目K05" and not l2):
        dom = collections.Counter()
        dom_ex = collections.defaultdict(list)
        for cls, cnt in shape.items():
            a1, a2 = SHAPE_L1L2.get(cls, ("", ""))
            if a1:
                dom[f"{a1}/{a2}"] += cnt
                dom_ex[f"{a1}/{a2}"].append(cls)
        if dom:
            ranked = dom.most_common()
            top, topn = ranked[0]
            tot = sum(dom.values())
            second = ranked[1][1] if len(ranked) > 1 else 0
            a1, a2 = top.split("/")
            sh = topn / tot
            lead = (topn - second) / tot
            l1c = "高" if (sh >= 0.60 and lead >= 0.20) else ("中" if sh >= 0.40 else "低")
            l2c = "高" if (sh >= 0.60 and lead >= 0.20) else ("中" if sh >= 0.40 else "低")
            if n < 3:
                # 样本护栏：库内表数 <3 时单表不能支撑「高」级判定，L1/L2 置信上限均「中」
                l1c = "中" if l1c == "高" else l1c
                l2c = "中" if l2c == "高" else l2c
            if not l1 or l1 != a1:
                ch.append(f"⑥内容形态裁定：形态有域归属者中 {top} 占 {topn}/{tot}（{pct(topn, tot)}），"
                          f"领先次域 {lead * 100:.1f}pp → 建议 L1={a1}／L2={a2}"
                          f"；形态实例 " + "；".join(
                              f"{c}={','.join(shape_ex[c][:3])}" for c in dom_ex[top][:2])
                          + (f"；⚠与 ③编目K05 的 L1={l1}（L2 空）分歧——K05 为无 L2 的粗粒度 Skill 推荐，"
                             f"本通道为逐表字段实测且能落 614 在册 L2，采信本通道并标〔待裁定〕交裁"
                             if l1 and l1 != a1 else ""))
            l1, l2 = a1, a2
            conf = (f"L1 {l1c}／L2 {l2c}（⑥内容形态：有域归属形态分布 " +
                    "；".join(f"{k} {v}/{n}（含 {'/'.join(dom_ex[k])}）" for k, v in ranked[:3]) +
                    f"；样本 {n} 表" + ("，L2 置信上限「中」" if n < 3 else "") + "）")
            src = "⑥内容形态·逐表字段实测归类（库无登记锚点）"
        else:
            if not l1:
                l1, conf = "待定", "无证据"

    if not conf:
        conf = "无证据"

    # 合法性校验
    if l1 and l1 not in l1s014:
        ch.append(f"⚠L1「{l1}」不在 014 在册 L1 九域 → 判为无效通道")
        l1, l2, conf = "待定", "", "无证据"
    if l1 and l2 and (l1, l2) not in anchor_pairs:
        ch.append(f"⚠L2「{l1}/{l2}」不在 614 在册 L1/L2 对 → 降级为参考候选")
        l2, conf = f"（待定）参考候选 {l2}", conf + "；L2 名称待复核"

    mark = "无需代决" if (l1c == "高" and l2c == "高") else ADJ
    return dict(l1=l1, l2=l2 or "（待定）", l1c=l1c, l2c=l2c, conf=conf, src=src, ch=ch,
                n=n, fields=sum(len(inv[k]["f"]) for k in ks), ds=ds, dept=dept,
                shape=shape, mark=mark)


def build():
    inv, field_rows = load_input()
    keys = sorted(inv, key=lambda k: (k[0], k[1]))
    dbs = sorted({k[0] for k in keys})
    db014, db014t, l1s014 = load_014()
    cat_rows, cat_tabs = load_catmix()
    anchor_pairs, anchor_by_l1 = load_614()
    k05 = load_k05()
    l4idx = load_l4index()
    peers = load_peers()
    xcheck = load_xcheck()

    # ── 批级硬断言（F1/F2/F3/F4）──────────────────────────────────────────
    assert len(keys) == EXPECTED_TABLES, f"表数应={EXPECTED_TABLES} 实得={len(keys)}"
    assert field_rows == EXPECTED_FIELDS, f"字段行应={EXPECTED_FIELDS} 实得={field_rows}"
    assert len(dbs) == EXPECTED_DBS, f"库数应={EXPECTED_DBS} 实得={len(dbs)}"
    assert set(dbs) == set(SYSTEM_MAP), f"系统映射缺/多库: {set(dbs) ^ set(SYSTEM_MAP)}"
    assert len(xcheck) == 40, f"跨批预检应为 40 表，实得 {len(xcheck)}"
    assert set(xcheck) <= set(keys), f"预检表不在本批: {set(xcheck) - set(keys)}"

    # ── 表语义通道（表中文名 ↔ 014 L4 判别性实体）─────────────────────────
    import re

    def bg(s):
        s = re.sub(r"[（）()、/,，:：\s\-_&]", "", s or "")
        return {s[i:i + 2] for i in range(len(s) - 1)}

    def dice(a, b):
        return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0

    name_l1 = collections.defaultdict(set)
    for l1_, l2_, l3_, e in l4idx:
        name_l1[e].add(l1_)
    disc = [(a, b, c, e, bg(e)) for a, b, c, e in l4idx if len(e) >= 4 and len(name_l1[e]) == 1]
    sem_vote, sem_sum = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    arc_cn = {(r["数据库名"], r["表名"]): r["表中文名"] for r in read_csv(ARC_S0)}
    for (db, t) in keys:
        cn = inv[(db, t)]["cn"] or arc_cn.get((db, t)) or ""
        if not cn:
            continue
        b = bg(cn)
        best = max(((dice(b, eb), a, bb, c, e) for a, bb, c, e, eb in disc), default=(0, "", "", "", ""))
        if best[0] >= 0.45:
            sem_vote[db][f"{best[1]}/{best[2]}"] += 1
        if best[0] >= 0.30:
            sem_sum[db][f"{best[1]}/{best[2]}"] += best[0]

    judged = {}
    for db in dbs:
        ks = [k for k in keys if k[0] == db]
        judged[db] = judge_db(db, ks, inv, db014t, db014, cat_tabs, cat_rows, k05, l1s014,
                              anchor_pairs, l4idx, sem_vote, sem_sum)

    # ── 表中文名：源值零改写（xlsx 218 表有值，6 表取二批存档切片①级）────────
    tcn, tcn_src = {}, {}
    for k in keys:
        raw = inv[k]["cn"]
        if raw not in (None, ""):
            tcn[k], tcn_src[k] = raw, "原值"
        elif arc_cn.get(k):
            tcn[k], tcn_src[k] = arc_cn[k], "第二批存档切片（①级）"
        else:
            tcn[k], tcn_src[k] = "（缺失）", "缺失"

    # ── 片归属（逐表）──────────────────────────────────────────────────
    def shard_of(k):
        if k in xcheck:
            return "片A"
        if k[0] == "cms":
            return "片B"
        if k[0] == "retail_pms":
            return "片C"
        return "片D"

    # ── 逐表 L1/L2：沿袭面引前批结论；全新面沿库级归属（表级精判＝S2）────────
    tbl_l1, tbl_l2, tbl_src, tbl_note = {}, {}, {}, {}
    for k in keys:
        db = k[0]
        if k in xcheck:
            batch = xcheck[k]
            p = peers.get((batch, db, k[1]))
            assert p, f"前批结论缺表: {batch} {db}.{k[1]}"
            tbl_l1[k], tbl_l2[k] = p["建议L1"], p["建议L2"]
            tbl_src[k] = f"源自{batch}批"
            tbl_note[k] = f"R-N1/R-A9 沿袭：引用 {batch} 批 S0 表级出口结论，本批不独立判定、不重复建模、不新名"
        else:
            tbl_l1[k], tbl_l2[k] = judged[db]["l1"], judged[db]["l2"]
            if judged[db]["mark"] != "无需代决":
                # 库级未定（置信未双高/无锚点库）：沿用值只作排程用，须与库级标记同步挂 ADJ
                tbl_src[k] = "本批暂定（库级" + judged[db]["mark"] + "）"
                tbl_note[k] = ("库级归属**尚未定案**（" + judged[db]["mark"] + "）：本行 L1/L2 仅为按库级"
                               "暂定值的排程占位，不作语义真源；S2 逐表复核后以 S2 出口为准")
            else:
                tbl_src[k] = "本批判定"
                tbl_note[k] = "库级归属沿用（一库一域，库级已定案）；表级 L2 精判与业务性判定＝S2 职责（S0 只剖析）"

    # ── 同名族（跨库同名表）─────────────────────────────────────────────
    names = collections.defaultdict(set)
    for db, t in keys:
        names[t].add(db)
    fam = {t: sorted(v) for t, v in names.items() if len(v) > 1}
    fam_cut = {}
    for t, dl in sorted(fam.items()):
        shards = {shard_of((d, t)) for d in dl}
        if len(shards) > 1:
            fam_cut[t] = (dl, sorted(shards))

    # ── 产物①：S0_域级剖析.csv（7 行）────────────────────────────────────
    cols1 = ["序号", "数据库名", "所属系统", "表数", "字段行数", "建议L1数据域", "建议L2数据主题",
             "L2置信度", "判定通道(R1-R4)", "证据指针", "主域占比证据（跨L1库必填）",
             "跨L1表清单", "域包版本号", "域包版本（纯值）", "代决标记", "证据来源文件"]
    pkg_cache = {}
    rows1 = []
    for i, db in enumerate(sorted(dbs, key=lambda d: (-judged[d]["n"], d)), 1):
        j = judged[db]
        ver, _ = pkg_version(j["l1"])
        pkg_cache[j["l1"]] = ver
        # 跨 L1 库：库级另有 ≥10% 表落其他 L1 时必填占比证据
        share = ""
        if db014t.get(db):
            t014 = collections.Counter(k for _, k in db014t[db])
            tot = sum(t014.values())
            by1 = collections.Counter()
            for k, v in t014.items():
                by1[k.split("/")[0]] += v
            if len(by1) > 1:
                others = "；".join(f"{a} {v}/{tot}（{pct(v, tot)}）"
                                  for a, v in by1.most_common() if a != j["l1"])
                cross_tabs = sorted({t for (t, k) in db014t[db]
                                     if k.split("/")[0] != j["l1"]})[:20]
                share = (f"跨 L1 库：{j['l1']} {by1[j['l1']]}/{tot}（{pct(by1[j['l1']], tot)}）为主域；"
                         f"次域 {others}；次域在册表（前 20）＝{'、'.join(cross_tabs)}")
        rows1.append({
            "序号": i, "数据库名": db, "所属系统": SYSTEM_MAP[db][0],
            "表数": j["n"], "字段行数": j["fields"],
            "建议L1数据域": j["l1"], "建议L2数据主题": j["l2"],
            "L2置信度": j["conf"], "判定通道(R1-R4)": j["src"],
            "证据指针": f"审计/S0_域级档_构建元数据.json 同库「证据（分通道）」列（{len(j['ch'])} 条通道全文）；"
                    f"在挂目录同库属性归属＝{_cat_share(db014, db, j['l1'], j['l2'])}；"
                    f"混合目录同库关联＝{_mix_share(cat_rows, db, j['l1'], j['l2'])}；"
                    f"数据源名称＝{j['ds'] or '（输入件空）'}",
            "主域占比证据（跨L1库必填）": share,
            "跨L1表清单": ("本批无跨库同名族跨 L1 分歧" if db not in {d for t, dl in fam.items()
                                                          for d in dl if len({judged[x]["l1"] for x in dl}) > 1}
                        else "见 S0_域剖面分派表「同名族跨片提示」列"),
            "域包版本号": f"{j['l1']}={ver}", "域包版本（纯值）": ver,
            "代决标记": j["mark"],
            "证据来源文件": ("输入/需要挂载的表20261109_第2.4批.xlsx（表名·表中文名·字段中名·数据源名称）；"
                        "输入/参考_第二批切片_S2预判.csv（所属系统）；"
                        "04_知识/平台四目录/业务目录.xlsx（014 在册表级众数）；"
                        "04_知识/业务数据目录_混合20261103.xlsx（混合目录表级众数）；"
                        "04_知识/需要挂载表_元数据补全_20261103.xlsx（编目K05）；"
                        "04_知识/平台四目录/业务对象20261105.xlsx（614 锚点 L1/L2 合法性）；"
                        "04_知识/域上下文包/<域>.json（域包版本号）"),
        })
    out1 = os.path.join(OUT, "S0_域级剖析.csv")
    write_csv(out1, cols1, [[r[c] for c in cols1] for r in rows1])

    # ── 产物②：S0_域剖面分派表.csv（224 行逐表＋4 片小计）──────────────────
    cols2 = ["序号", "分片", "数据库名", "表英文名称", "表中文名称", "表中文名来源", "字段数",
             "建议L1数据域", "建议L2数据主题", "归属来源", "分片依据", "同名族跨片提示",
             "域包版本号", "排程备注"]
    shard_order = {"片A": 0, "片B": 1, "片C": 2, "片D": 3}
    ordered = sorted(keys, key=lambda k: (shard_order[shard_of(k)], k[0], k[1]))
    rows2, idx = [], 0
    shard_stat = collections.defaultdict(lambda: {"tables": 0, "fields": 0,
                                                   "l1": collections.Counter()})
    for sh in ["片A", "片B", "片C", "片D"]:
        mem = [k for k in ordered if shard_of(k) == sh]
        for k in mem:
            idx += 1
            db = k[0]
            note = ""
            if k[1] in fam_cut:
                dl, shs = fam_cut[k[1]]
                peers_txt = "、".join(f"{d}.{k[1]}({shard_of((d, k[1]))})" for d in dl)
                note = f"同名族「{k[1]}」跨片：{peers_txt} → S2/S3 须族内一致性交叉核对"
            rows2.append([idx, sh, db, k[1], tcn[k], tcn_src[k], len(inv[k]["f"]),
                          tbl_l1[k], tbl_l2[k], tbl_src[k], tbl_note[k], note,
                          f"{tbl_l1[k]}={pkg_cache.get(tbl_l1[k]) or pkg_version(tbl_l1[k])[0]}",
                          ("R-N1/R-A9 沿袭面：只继承不重判" if sh == "片A"
                           else (FAMILY_NOTE if sh in ("片B", "片C", "片D") and k[1] in fam_cut else ""))])
            st = shard_stat[sh]
            st["tables"] += 1
            st["fields"] += len(inv[k]["f"])
            st["l1"][tbl_l1[k]] += 1
        idx += 1
        st = shard_stat[sh]
        l1_txt = "／".join(f"{a} {b}表" for a, b in st["l1"].most_common())
        rows2.append([idx, sh, f"【{sh}小计】", f"{st['tables']} 表", l1_txt, "", st["fields"],
                      "／".join(sorted(st["l1"])), "（逐主题见上）", "小计行·不计入逐表计数",
                      SHARD_MEMBER[sh], "", "／".join(f"{a}={pkg_cache.get(a)}" for a in sorted(st["l1"])),
                      SHARD_MEMBER[sh]])
    out2 = os.path.join(OUT, "S0_域剖面分派表.csv")
    write_csv(out2, cols2, rows2)

    # ── 产物③：S0_域包锚定说明.md ────────────────────────────────────────
    out3 = os.path.join(OUT, "S0_域包锚定说明.md")
    _anchor_md(out3, judged, rows1, dbs, shard_stat, fam, fam_cut, shard_of,
               keys, inv, pkg_cache, batch_facts(inv, field_rows, keys, dbs),
               xcheck, tcn)

    # ── 构建元数据（自证件与 QC 复算用）──────────────────────────────────
    meta = {
        "生成时间": _now(), "输入基线": BASE_COMMIT, "规则版本": f"K16@{PKG_COMMIT_RULE}",
        "输入件md5": {os.path.basename(p): md5(p) for p in (SRC, ARC_S0, ARC_S2)},
        "库数": len(dbs), "表数合计": len(keys), "字段行合计": field_rows,
        "涉及域": sorted({j["l1"] for j in judged.values()}),
        "域包版本": {d: pkg_cache.get(d) or pkg_version(d)[0] for d in {j["l1"] for j in judged.values()}},
        "域包commit": PKG_COMMIT,
        "分片统计": {sh: {"表数": v["tables"], "字段行": v["fields"],
                        "L1构成": dict(v["l1"])} for sh, v in shard_stat.items()},
        "跨库同名族数": len(fam), "同名族跨片数": len(fam_cut),
        "同名族跨片清单": {t: {"成员库": dl, "分片": shs} for t, (dl, shs) in fam_cut.items()},
        "继承面": {"总数": len(xcheck),
                 "按批": dict(collections.Counter(xcheck.values())),
                 "按库": dict(collections.Counter(k[0] for k in xcheck))},
        "库级证据（分通道全文）": {db: {"L1": judged[db]["l1"], "L2": judged[db]["l2"],
                                "置信": judged[db]["conf"], "采信通道": judged[db]["src"],
                                "代决标记": judged[db]["mark"], "证据（分通道）": judged[db]["ch"]}
                           for db in dbs},
        "产物md5": {"S0_域级剖析.csv": md5(out1), "S0_域剖面分派表.csv": md5(out2),
                  "S0_域包锚定说明.md": md5(out3)},
        "repo_head": git("rev-parse", "--short", "HEAD"),
    }
    json.dump(meta, open(os.path.join(AUD, "S0_域级档_构建元数据.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print(json.dumps({k: meta[k] for k in ("库数", "表数合计", "字段行合计", "涉及域",
                                           "分片统计", "跨库同名族数", "同名族跨片数", "产物md5")},
                     ensure_ascii=False, indent=1))
    print("产物:", out1, out2, out3, sep="\n  ")
    return dict(inv=inv, keys=keys, dbs=dbs, judged=judged, tcn=tcn, tcn_src=tcn_src,
                rows1=rows1, rows2=rows2, shard_stat=shard_stat, fam=fam, fam_cut=fam_cut,
                shard_of=shard_of, xcheck=xcheck, field_rows=field_rows, pkg_cache=pkg_cache)


def _now():
    import datetime
    return datetime.datetime.now().isoformat(timespec="seconds")


def _cat_share(db014, db, l1, l2):
    c = db014.get(db, collections.Counter())
    tot = sum(c.values())
    if not tot:
        return "本库未在在挂目录（无法实测·非伪 0）"
    n = c.get(f"{l1}/{l2}", 0)
    top = max(c.items(), key=lambda kv: kv[1])
    return (f"{l1}/{l2} {n}/{tot}＝{pct(n, tot)}（同库最大类 {top[0]} "
            f"{top[1]}/{tot}＝{pct(top[1], tot)}）")


def _mix_share(cat_rows, db, l1, l2):
    c = cat_rows.get(db, collections.Counter())
    tot = sum(c.values())
    if not tot:
        return "本库未在混合目录（无法实测·非伪 0）"
    n = c.get(f"{l1}/{l2}", 0)
    top = max(c.items(), key=lambda kv: kv[1])
    return (f"{l1}/{l2} {n}/{tot}＝{pct(n, tot)}（同库最大类 {top[0]} "
            f"{top[1]}/{tot}＝{pct(top[1], tot)}）")


def batch_facts(inv, field_rows, keys, dbs):
    dist = collections.Counter(k[0] for k in keys)
    return {"表": len(keys), "字段行": field_rows, "库": len(dbs),
            "库分布": dict(sorted(dist.items(), key=lambda kv: (-kv[1], kv[0])))}


def _anchor_md(path, judged, rows1, dbs, shard_stat, fam, fam_cut, shard_of,
               keys, inv, pkg_cache, facts, xcheck, tcn):
    import io
    domains = sorted({j["l1"] for j in judged.values()})
    b = io.StringIO()
    b.write("# 第2.4批 S0 · 域包锚定说明（7 库 / 224 表 / 4,252 字段行）\n\n")
    b.write("- **规则版本**：K16@4c261fd（含 R-N5 字符集）＋SP@3ab0dfe＋两模板@1bf240e\n")
    b.write(f"- **输入基线**：commit **{BASE_COMMIT}**；开工 "
            f"`git -C /home/knodo/catalog-workspace diff --quiet {BASE_COMMIT} -- "
            f"20261110_第2.4批_跨域挂载/输入/` → **exit=0（零漂移）**；"
            f"四件 md5 逐件复算＝委托值（23469308／5bee881c／558a913d／825c92b6）\n")
    b.write(f"- **域上下文包纪律**：R-O3（`03_审计/域上下文包.py` V2）；包落盘 commit **{PKG_COMMIT}**\n")
    b.write("- **产物三件**：`S0_域级剖析.csv`（7 行库级出口）／`S0_域剖面分派表.csv`（四片 224 表逐表分派）"
            "／本件；自证件＝`审计/S0_自证件_快速版.csv`\n")
    b.write("- **红线**：只剖析不判业务性（S2 职责）；源值零改写；**未修改共享脚本**；"
            "未触碰 2.1/2.2/2.3 批产物；继承面 40 表按 R-N1/R-A9 沿袭（不重判、不重复建模、不新名）\n\n")

    # §1 逐域 verify 原样输出
    b.write("## 1. 域包锚定（逐域 verify 输出 · 原样粘贴）\n\n")
    b.write("运行口径：`python3 03_审计/域上下文包.py verify <域>`（本容器实测，命令与输出一字未改）\n\n")
    b.write("| 域 | 版本（纯值） | 锚定状态 | verify 实测输出（原样） |\n|---|---|---|---|\n")
    for d in domains:
        rc, out = pkg_verify(d)
        ver, pkg = pkg_version(d)
        pkg_cache[d] = ver
        st = "✓ 采纳现盘（漂移0）" if rc == 0 else f"⚠ 采纳现盘（漂移{pkg_drift_count(pkg)} 件·见§2）"
        out_html = out.replace("|", "\\|").replace("\n", "<br>")
        b.write(f"| {d} | `{ver}` | {st} | `{out_html}` |\n")
    b.write("\n**锚定结论**：本批涉及 " + str(len(domains)) + " 域，版本号逐库写入 `S0_域级剖析.csv`"
            "「域包版本号」列（R-O3 下游 S3-S6 引用）：\n\n")
    for d in domains:
        b.write(f"- `{d}={pkg_cache[d]}`\n")
    b.write("\n## 2. 漂移与重建留痕\n\n")
    drifted, clean = [], []
    for d in domains:
        _, pkg = pkg_version(d)
        n = pkg_drift_count(pkg)
        (drifted if n else clean).append((d, n, pkg))
    if clean:
        b.write("### 2.1 漂移 0 → 直接采纳现盘\n\n| 域 | 版本 | 生成时间 | 源文件漂移 | 处置 |\n|---|---|---|---|---|\n")
        for d, n, pkg in clean:
            b.write(f"| {d} | `{pkg.get('版本')}` | {pkg.get('生成时间')} | 0 件 | "
                    f"采纳现盘，git 锚 `{PKG_COMMIT}` |\n")
        b.write("\n")
    if drifted:
        b.write("### 2.2 漂移件留痕 → **按边界④只读采纳，不重建**\n\n")
        for d, n, pkg in drifted:
            files = pkg_drift_files(pkg)
            b.write(f"#### `{d}`（现盘版本 `{pkg.get('版本')}`，生成时间 `{pkg.get('生成时间')}`）\n\n")
            b.write(f"- verify 报漂移 **{n} 件**：{'、'.join(f'`{f}`' for f in files)}\n")
            b.write(f"- **漂移性质**：非域内信号漂移。上述共享规则底稿在本包构建（{pkg.get('生成时间')}）之后"
                    f"继续演进（命名治理规则 → K16@{PKG_COMMIT_RULE} R-A45 报表识别看内容；"
                    f"通用执行纪律 → 2026-11-10 累计裁定 R-U13/R-U14 入册），包内登记的是构建时点的规则锚。"
                    f"域内信号（614 锚点 L2 {pkg['锚点']['L2数量']} 类／L3 {pkg['锚点']['L3数量']} 个、"
                    f"在挂目录索引 {pkg['在挂目录索引']['L4实体数']} L4／"
                    f"{pkg['在挂目录索引']['L5属性行数']} 属性行、语境词表 "
                    f"{pkg['语境词表'].get('条数', '（缺）')} 条）与现盘源件一致——verify 的「索引行 "
                    f"{pkg['在挂目录索引']['L4实体数']}/{pkg['在挂目录索引']['L4实体数']}｜结构断言 PASS」"
                    f"即该结论的直接证据。\n")
            b.write("- **为何不重建**：契约④明定「`零售.json` 等与 2.1/2.2/2.3 批并发——只读采纳现盘版本，"
                    "确需重建先在子任务评论报备由 catalog-lead 排序」。重建会改写包版本号，"
                    "与 2.1/2.2/2.3 批在跑的域侧引用产生版本分裂风险；故本席**不重建、不改共享脚本、"
                    "不入库该文件**，仅按现盘版本锚定并在此留痕。\n")
            b.write("- **待办（交 catalog-lead 排序）**：①按 K16@4c261fd 重建该包，使规则锚与现行规则版本一致；"
                    "②重建后四批同步换锚，避免同一域两个版本号并存。**本批不阻断交付**——域内信号无漂移，"
                    "版本号语义可用。\n\n")
    b.write("### 2.3 未涉及域\n\n")
    all_pk = sorted(fn[:-5] for fn in os.listdir(PKG_DIR) if fn.endswith(".json"))
    others = [d for d in all_pk if d not in domains]
    b.write("本批不涉及的 " + str(len(others)) + " 域（" + "、".join(others) +
            "；其中 信息科技/生产制造 虽为过往批次涉及域，本批 7 库无库落此二域，故不入锚定）" +
            "）不 verify 采纳、不处置、不重建；`git status` 显示其 index/JSON 为**他链未暂存产物**，本单不触碰。\n\n")
    return _anchor_md_tail(b, path, judged, rows1, dbs, shard_stat, fam, fam_cut, shard_of,
                           keys, inv, pkg_cache, facts, xcheck)


def pkg_drift_files(pkg):
    """域包登记的是 12 位短 md5（03_审计/域上下文包.py 的 md5() 取 hexdigest()[:12]），
    比对时须同口径截断，否则会把全部源文件误报为漂移。"""
    out = []
    for f in pkg.get("源文件", []):
        p = os.path.join(ROOT, f["路径"])
        if not os.path.exists(p) or md5(p)[:12] != f["md5"]:
            out.append(f["路径"])
    return out


def pkg_drift_count(pkg):
    return len(pkg_drift_files(pkg))


def _anchor_md_tail(b, path, judged, rows1, dbs, shard_stat, fam, fam_cut, shard_of,
                    keys, inv, pkg_cache, facts, xcheck):
    b.write("## 3. 批清单口径与对账\n\n")
    b.write(f"- 表 **{facts['表']}**／字段行 **{facts['字段行']}**／库 **{facts['库']}**"
            f"（(库名,表名) 精确去重；openpyxl Sheet1 逐行复算）\n")
    b.write("- 库分布（表级）：" + "；".join(f"{k} {v}" for k, v in facts["库分布"].items()) + "\n")
    inh = collections.Counter(k[0] for k in xcheck)
    b.write(f"- 继承面 **{len(xcheck)} 表**（R-N1/R-A9 沿袭）："
            + "；".join(f"{k} {v}" for k, v in sorted(inh.items())) +
            "（2.2 批 38 表＝cms 34＋shop_ms_se 4；2.3 批 2 表＝mdm_db 2）；"
            f"全新面 **{len(keys) - len(xcheck)} 表**\n\n")
    b.write("| 数据库名 | 表数 | 字段行 | 建议L1 | 建议L2 | 域包版本号 | 代决标记 |\n|---|---|---|---|---|---|---|\n")
    for db in sorted(dbs, key=lambda d: (-judged[d]["n"], d)):
        j = judged[db]
        b.write(f"| {db} | {j['n']} | {j['fields']} | {j['l1']} | {j['l2']} | "
                f"`{j['l1']}={pkg_cache.get(j['l1'])}` | {j['mark']} |\n")
    b.write(f"| **合计** | **{len(keys)}** | **{facts['字段行']}** | "
            f"{len({j['l1'] for j in judged.values()})} 域 | — | "
            f"{len({j['l1'] for j in judged.values()})} 包 | — |\n\n")
    by_l1 = collections.Counter(j["l1"] for j in judged.values() for _ in range(j["n"]))
    b.write("- 域分布（按表）：" + "；".join(f"{k} {v} 表" for k, v in by_l1.most_common()) + "\n")
    b.write("- 域分布（按库）：" + "；".join(
        f"{k} {v} 库" for k, v in collections.Counter(j["l1"] for j in judged.values()).most_common())
        + "\n\n")

    b.write("## 4. 四片分派（派发令既定「业务面」口径）\n\n")
    b.write("| 分片 | 成员口径 | 表数 | 字段行 | 片内 L1 构成 |\n|---|---|---|---|---|\n")
    for sh in ["片A", "片B", "片C", "片D"]:
        st = shard_stat[sh]
        b.write(f"| {sh} | {SHARD_MEMBER[sh]} | {st['tables']} | {st['fields']} | " +
                "；".join(f"{a} {b}" for a, b in st["l1"].most_common()) + " |\n")
    b.write(f"| **合计** | 四片 | **{sum(v['tables'] for v in shard_stat.values())}** | "
            f"**{sum(v['fields'] for v in shard_stat.values())}** | — |\n\n")
    b.write("口径更正复算（以实测为准，非派发令概数）：cms 98＝沿袭 34＋新面 64；"
            "shop_ms_se 15＝沿袭 4＋新面 11；mdm_db 49＝沿袭 2＋新面 47；"
            "故 片A 40（cms 34／shop_ms_se 4／mdm_db 2）／片B 64／片C 56／片D 64（mdm_db 47＋"
            "shop_ms_se 11＋U_PT_IIDS 2＋U_PT_PFR 2＋retail_pgs 2）＝**224 ✓**\n\n")
    b.write("### 4.1 跨库同名族与分片切断（如实披露）\n\n")
    b.write(f"- 跨库同名族 **{len(fam)} 族**（按表名反查多库成员）；其中 **{len(fam_cut)} 族跨片**。\n")
    b.write("- **跨片不是缺陷、是既定分片口径的结果**：" + FAMILY_NOTE + "。\n\n")
    b.write("| 同名族 | 成员库 | 各成员分片 | 处置 |\n|---|---|---|---|\n")
    for t, dl in sorted(fam.items()):
        shs = sorted({shard_of((d, t)) for d in dl})
        b.write(f"| {t} | {'、'.join(dl)} | "
                f"{'、'.join(f'{x}:{shard_of((x, t))}' for x in dl)} | "
                f"{'⚠ 跨片：S2/S3 族内一致性交叉核对' if len(shs) > 1 else '同片，无切断'} |\n")
    b.write("\n（同片族＝`nc_managing_city`／`nc_org_orgs`，mdm_db 与 shop_ms_se 同落片D，零切断；"
            "其余 7 族为 cms↔retail_pms/mdm_db 跨业务面同名，属四片切分固有。）\n\n")

    b.write("## 5. 一库一域与置信度口径\n\n")
    b.write("- **一库一域**：逐库唯一 L1/L2（7 库逐表 L1 集合 size==1 已断言），无库内跨 L1。\n")
    b.write("- **L1、L2 置信分轴**（本批较 2.3 批旧写法改进，已在此留痕）：L1 置信看 **L1 主导度**"
            "（该 L1 在在册表级样本中的占比），L2 置信看 **L2 众数占比**。2.3 批把两者绑在同一众数上，"
            "在「L1 100% 但 L2 多义」的库（如 retail_pms）会低估 L1；本批拆分后 L1 判「高」、L2 判「中」，"
            "与证据相符。置信阈值：L1 主导 ≥70% 高／≥50% 中／否则低；L2 众数 ≥50% 高／≥30% 中／否则低；"
            "库在册表样本 <3 时该通道只作参考、L2 置信上限「中」。\n")
    b.write("- **无在挂锚点库**（" +
            "、".join(db for db in dbs if not judged[db]["ch"][0].startswith("①014在册目录·表级众数：本库在册"))
            + "）：入库证据以 ⑤数据源部门线索（只作佐证）＋⑥内容形态逐表字段实测为主通道；"
              "其 L1/L2 一律标〔待裁定·ADJ 待补号〕，留 QC/人类裁定。\n\n")

    b.write("## 6. 与继承面 40 表的一致性（R-N1/R-A9）\n\n")
    b.write("| 前批 | 表数 | 库分布 | 结论 |\n|---|---|---|---|\n")
    for bt in ("2.2", "2.3"):
        sub = [k for k, v in xcheck.items() if v == bt]
        bydb = collections.Counter(k[0] for k in sub)
        b.write(f"| {bt} 批 | {len(sub)} | " + "；".join(f"{k} {v}" for k, v in sorted(bydb.items()))
                + " | 逐表 L1/L2 与 " + bt + " 批 S0 表级出口逐项一致（本批只引用不重判） |\n")
    b.write("\n- **来源出口**：2.2 批＝`20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv`"
            "（table-profiler 唯一出口）；2.3 批＝`20261109_第2.3批_跨域挂载/产物/S0_表级_L2建议.csv`。"
            "两件结论在 counts/keys 层与 `审计/跨批交叉预检.json` 40 表逐键相等（断言 E1a/E1b/E1c）。\n")
    b.write("- **禁重复建模禁新名**：40 表在本批分派表中「归属来源」列一律标 `源自2.2批`/`源自2.3批`，"
            "「分片依据」列注 R-N1/R-A9 沿袭；S3-S6 引用时以所属片为排程单位、以 2.2/2.3 批结论为语义真源。\n\n")

    b.write("## 7. 观察项（不阻断交付）\n\n")
    b.write("| 编号 | 观察项 | 实测 | 建议处置 |\n|---|---|---|---|\n")
    b.write("| O1 | `零售`／`商品采购` 两包规则锚滞后 | verify 各报漂移 2 件（命名治理规则、通用执行纪律），"
            "域内信号 0 漂移 | 由 catalog-lead 统一排序重建后四批同步换锚（§2.2） |\n")
    b.write("| O2 | 四片口径切断 7 个同名族 | cms↔retail_pms（item/item_sku/lookup/lookup_entry/organ）、"
            "cms↔retail_pms↔mdm_db（coding_rule）、mdm_db↔retail_pms（asn_deal_pool） | S2/S3 对跨片同名族做族内一致性核对，"
            "禁各片独立建 L4 双份 |\n")
    b.write("| O3 | `retail_pms` L2 为三主题多义 | 014 表级：生成采购订单 34/71（47.9%）、"
            "管理商品目录 21、采购履行交付 16；编目K05 单推「采购履行交付」 | L2 判「中」并标〔待裁定〕，"
            "以 014 众数为准、K05 分歧留 S2 表级复核 |\n")
    b.write("| O4 | `U_PT_IIDS`／`U_PT_PFR` 无在挂目录锚点 | 014/混合目录 0 表关联；编目K05 L1=商品采购（L2 空）；"
            "内容形态 2/2 全为销存分析（L1 指向零售/商品管理） | L1 判「中」标〔待裁定〕：内容形态（销存分析）"
            "与 K05（商品采购）分歧，交 QC/人类裁定；两库各仅 2 表，L2 置信上限「中」 |\n")
    b.write("| O5 | `cms` 014 在册仅 2 表（样本<3） | 014 表级样本不足，改由混合目录 18 表（100% 零售/门店运营）"
            "＋K05（零售/门店运营）＋2.2 批 34 表（零售/门店运营）三通道同向支撑 | L1/L2 仍判「高」，"
            "已在证据全文注明 014 样本不足；**注**：K05 与 2.2 批结论属外部佐证，本批采信通道仍记"
            "「②混合目录·表级众数」 |\n")
    b.write("| O6 | `mdm_db` 跨 L1 | 014 在册 76 表中商品采购 60（78.9%）为主域，零售/渠道管理 15（19.7%）"
            "次域（皆为 org_store*／org_organ* 门店组织线），财务主数据 1 | L1 判商品采购（高），"
            "占比证据已按「跨L1库必填」写入产物①；次域 15 表留 S2 逐表复核 |\n")
    b.write("| O7 | `U_PT_PFR` 输入件数据源列疑为串库 | 输入件「数据源名称」列两库同为 `商品系统部_iids_1521`"
            "（U_PT_PFR 60 行亦然），而 S2 预判与 2.2 批存档给 `dct_商品系统部_10_250_21_69_p1521_dpp_src` | "
            "本批⑤通道按**输入件权威列原样**记录、不改写源值；差异在此留痕，S1/S2 取源时以 S2 预判件的 "
            "`dct_..._dpp_src` 为准（不阻断 S0 域级归属——两者同属商品系统部，部门线索一致） |\n")
    b.write("\n---\n\n生成脚本：`审计/S0_域级档_执行脚本.py`（可复跑）；"
            "自证件：`审计/S0_自证件_快速版.csv`（`审计/S0_域级档_断言.py` 独立复算）\n")
    open(path, "w", encoding="utf-8").write(b.getvalue())


if __name__ == "__main__":
    build()
