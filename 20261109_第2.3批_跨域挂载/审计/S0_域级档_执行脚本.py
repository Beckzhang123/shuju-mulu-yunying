#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.3批 S0 域级剖析构建（18库·292表·3,666字段行）

输入基线：commit 0dcfcaa（输入件 md5 d7efba6f＋切片三件）；开工 git diff --quiet CLEAN
规则版本：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋两模板@70cc163
口径：V3.1 D8 四清单（系统/库/主业务场景/语境词表）＋库级 L1/L2 唯一出口＋表级 L2 建议
红线：只剖析不判业务性（S2 职责）；源值零改写；禁改 2.1/2.2 批产物；
      与 2.2 批重叠 6 表不独立判定（E11 禁同表双批并行），引用 2.2 结论并标「源自2.2批」

复跑：cd /home/knodo/catalog-workspace && python3 "20261109_第2.3批_跨域挂载/审计/S0_域级档_执行脚本.py"
"""
import collections
import csv
import hashlib
import json
import os
import re

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.3批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.3批.xlsx")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
CATALOG = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
L4IDX = os.path.join(ROOT, "04_知识/域上下文包/index")
DICTDIR = os.path.join(ROOT, "04_知识/词根词典")
PEER22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")

RULE_VERSION = "K16@f47abfc"
BASE_COMMIT = "0dcfcaa"
EXPECTED_TABLES, EXPECTED_FIELDS, EXPECTED_DBS = 292, 3666, 18
# 措辞口径（2026-11-09 catalog-lead 裁定）：〔代决〕须有授权评论留痕方成立；
# 本批无任何授权登记 → 未定项一律记「待裁定」，不用「代决」。
ADJ = "〔待裁定·ADJ 待补号〕"
PURE = re.compile(r"^[一-龥A-Za-z0-9_]+$")

# 与 2.2 批重叠的 6 表（E11：不独立判定，引用 2.2 结论）
PEER_OVERLAP = {
    ("scs_cpp", "biz_project_oaprocess_main"), ("scs_cpp", "biz_project_plan"),
    ("scs_cpp", "cpp_dict"), ("scs_cpp", "nc_org_orgs"),
    ("scs_qms", "scmp_dict"), ("scs_ssp", "ssp_dict"),
}

# ── 系统名解析（数据源名称权威 → 在册名／库名推断）────────────────────────
# 证据：环节3-4 已 PASS 表画像「所属系统」列（同库同源）＋数据源名
SYSTEM_MAP = {
    "ai": ("供应链AI智能解读系统（ai库）",
           "在册：环节3-4 表画像（20261105_无基线外表扩范围画像/产物）同库同源 2 行均该名；"
           "数据源 dct_供应链系统部_10_250_21_90_p3306_ai", "高"),
    "app_dcp": ("数据应用集成中心（app_dcp库）",
                "数据源权威：dct_供应链系统部_mysql_数据应用集成中心_p3306_src1；"
                "同源库 portal_02 在册名＝数据应用集成中心（portal_02库），基名延续＋库名后缀", "中"),
    "crm_gateway": ("会员CRM系统（crm_gateway库）",
                    "数据源权威（本批输入件原值）：dct_客户运营部_mysql_会员CRM系统_p3306_src4；"
                    "在册名取数据源名主体「会员CRM系统」＋库名后缀", "中"),
    "db_scm": ("供应链系统部_10_250_23_31_3306",
               "数据源别名原样（在册登记册无 db_scm 友好名，不新造）；"
               "环节3-4 表画像同库同源 24 行均用该别名", "低"),
    "db_uc_new": ("条码系统（db_uc_new库）",
                  "数据源权威：dct_供应链系统部_mysql_条码系统_p3306_src（本批输入件原值）；"
                  "在册名取数据源名主体「条码系统」＋库名后缀", "中"),
    "db_uc_scm": ("核价系统（db_uc_scm库）",
                  "在册：环节3-4 表画像（20261105_无基线外表扩范围画像/产物）同库 27 行均该名；"
                  "数据源 dct_供应链系统部_mysql_核价系统_p3306_src", "高"),
    "mdm_db": ("商品系统部_10_250_81_87_3306",
               "数据源别名原样（实录 49 行表画像均用此别名；在册登记册无 mdm_db 友好名，不新造）", "低"),
    "oauth_center": ("数据应用集成中心（oauth_center库）",
                     "数据源权威：dct_供应链系统部_mysql_数据应用集成中心_p3306_src1；库名后缀推断", "低"),
    "outside_interface_db": ("电商系统部_bj_outside_interface_3306",
                             "数据源别名原样（在册登记册无 outside_interface_db 友好名，不新造）；"
                             "环节3-4 表画像同库同源 30 行均用该别名", "低"),
    "portal": ("数据应用集成中心（portal库）",
               "数据源权威：dct_供应链系统部_mysql_数据应用集成中心_p3306_src1；"
               "同源 portal_02 在册名＝数据应用集成中心（portal_02库），基名延续", "中"),
    "portal_02": ("数据应用集成中心（portal_02库）",
                  "在册：环节3-4 表画像（20261105_无基线外表扩范围画像/产物）同库 24 行均该名", "高"),
    "scs_cpp": ("供应商管理系统（scs_cpp库）",
                "在册：环节3-4 表画像同库 29 行均该名；数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src", "高"),
    "scs_master_data": ("供应商管理系统（scs_master_data库）",
                        "数据源权威：dct_供应链系统部_mysql_供应商管理系统_p3306_src；"
                        "库名后缀 master_data 用于区分同源 scs_cpp/scs_qms/scs_ssp/scs_tds", "中"),
    "scs_qms": ("供应商管理系统（scs_qms库）",
                "在册：环节3-4 表画像同库 37 行均该名；数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src", "高"),
    "scs_scm": ("供应链系统部_scmp_scs_3306",
                "数据源别名原样（在册登记册无 scs_scm 友好名，不新造）；"
                "环节3-4 表画像同库同源 28 行均用该别名", "低"),
    "scs_ssp": ("供应商管理系统（scs_ssp）",
                "在册：环节3-4 表画像同库 7 行均该名；数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src", "高"),
    "scs_store_inspection": ("供应链系统部_scmp_scs_3306",
                             "数据源别名原样（与 scs_scm 同源 供应链系统部_scmp_scs_3306）；"
                             "环节3-4 表画像同库同源 5 行均用该别名", "低"),
    "scs_tds": ("供应商管理系统（scs_tds）",
                "在册：环节3-4 表画像同库 2 行均该名；数据源 dct_供应链系统部_mysql_供应商管理系统_p3306_src", "高"),
}

# ── 主业务场景词根簇（非互斥，只列分布，不作业务性判定）────────────────────
SCENES = [
    ("用户与权限控制", {"USER", "PRIVILEGE", "PERMISSION", "ROLE", "RESOURCE", "AUTH",
                        "AUTHORIZATION", "PRIVILEGES", "MENU", "ACCOUNT", "OPERATOR",
                        "APPLICATION"}),
    ("组织与地区主数据", {"ORG", "ORGAN", "ORGANIZATION", "REGION", "MANAGING", "CITY",
                          "UNIT", "COMPANY", "DIVISION", "FACTORY", "WORKPLACE", "WORKSITE",
                          "BRAND", "CATEGORY", "AREA"}),
    ("字典与编码规则", {"DICT", "DICTIONARY", "CODE", "SEQUENCE", "SEARIAL", "RULE",
                        "CONFIG", "CONF", "CFG", "NUMBER", "RANGE", "ORDERING", "FIELD",
                        "AUTO", "NOA"}),
    ("商品与物料属性", {"PRO", "ATTRIBUTE", "POOL", "ITEM", "PRODUCT", "MATERIAL", "SPARE"}),
    ("人事与岗位基础数据", {"ITG", "DUTYLEVEL", "EMPWCODE", "POSITION", "AUTOMATE",
                            "TEMPLATE"}),
    ("供应商与合规", {"SUPPLIER", "CP", "COMPLIANCE", "SRM", "CUSTOM", "TAG", "COOPERATION",
                      "EVALUATION", "PBAG", "DRAFT", "QUOTED", "PRICE", "BILLING", "REVIEW"}),
    ("质检与检验", {"INSPECTION", "QUALITY", "TEST", "BTC", "SAMPLING", "EXECUTIVE",
                    "STANDARD", "REPAIR", "INDICATOR", "WARNING", "RESULT", "SHEET",
                    "EXTENSION"}),
    ("中转仓与仓储单据", {"WAREHOUSE", "WMS", "STORAGE", "SCHEDULE", "EVENTS", "IN", "OUT",
                          "BOX", "CONSIGN", "DELIVERY", "ASN", "DEAL"}),
    ("电商渠道对接", {"TAOBAO", "JD", "JINGDONG", "JITSELF", "JITX", "JIT", "AIKUCUN",
                      "CHAIN", "PLATFORM", "PUSH", "MESSAGE", "MSG", "SKU", "COMMODITY",
                      "SHELF"}),
    ("API网关与接口", {"API", "GATEWAY", "ROUTE", "RATE", "IP", "STAGE", "APP", "VARIABLE",
                       "URI", "URL", "PREDICATE", "FILTER", "GROUP"}),
    ("报表与公告", {"REPORT", "NOTICE", "ANNOUNCEMENT", "BRIEF", "DESCRIPTION", "BPC"}),
    ("项目与任务流程", {"PROJECT", "BIZ", "OA", "PLAN", "TASK", "TASKTEMPLATE", "PROCESS",
                        "WORKFLOW", "MAIN"}),
    ("附件与文件", {"FILE", "PHOTO", "IMAGE", "MD", "TDS", "SSP", "CPP", "SEAL"}),
    ("用户偏好与查询收藏", {"UDATA", "SEARCH", "FAVORITE", "FOOTMARK", "PROMPT"}),
    ("用户反馈与AI解读", {"AI", "FEEDBACK", "COMMENT", "QUESTION", "CATEGORY"}),
]

def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def pct(a, b):
    return f"{a / b * 100:.2f}%" if b else "0.00%"


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")


def pkg_version(domain):
    """域上下文包实测版本号（R-O3；与 域上下文包.py show <域> 输出逐字一致）。"""
    p = os.path.join(PKG_DIR, f"{domain}.json")
    if not os.path.exists(p):
        return "（域包缺失）"
    with open(p, encoding="utf-8") as f:
        return str(json.load(f).get("版本", ""))


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def bg(s):
    s = re.sub(r"[（）()、/,，:：\s\-_]", "", s or "")
    return {s[i:i + 2] for i in range(len(s) - 1)}


def dice(a, b):
    return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0


# ── 载入 ────────────────────────────────────────────────────────────────
def load_input():
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    inv, n = collections.OrderedDict(), 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        n += 1
        d = inv.setdefault((r[6], r[0]), {"cn": r[1], "src": collections.Counter(), "f": []})
        d["f"].append((r[2], r[3]))
        d["src"][r[5]] += 1
    wb.close()
    return inv, n


def load_014():
    """014 在册目录：库级 (L1/L2) 字段行分布 + 表级 distinct 表分布 + L4 索引。"""
    wb = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    ws = wb["0"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i_dir, i_db = h.index("*所属目录"), h.index("数据库")
    i_tb, i_le = h.index("数据表"), h.index("*逻辑实体名称")
    dbrows, dbtabs = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    l4 = []
    l1s = set()
    for r in it:
        p = [x for x in str(r[i_dir] or "").split("/") if x]
        if len(p) >= 2:
            l1s.add(p[1])
        if len(p) >= 4:
            l4.append((p[1], p[2], p[3], str(r[i_le] or "")))
        db = str(r[i_db] or "").strip().lower()
        if db and len(p) >= 3:
            key = f"{p[1]}/{p[2]}"
            dbrows[db][key] += 1
            dbtabs[db].add((str(r[i_tb] or "").strip().lower(), key))
    wb.close()
    return dbrows, dbtabs, l4, l1s


def load_614():
    """614 权威版：L1/L2 登记对（仅作 L1/L2 名称合法性校验，不含库列）。"""
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    ws = wb["0"]
    pairs = collections.Counter()
    for r in list(ws.iter_rows(values_only=True))[1:]:
        if r[0] and r[2]:
            pairs[(str(r[0]).strip(), str(r[2]).strip())] += 1
    wb.close()
    return pairs


def load_catalog():
    wb = openpyxl.load_workbook(CATALOG, read_only=True, data_only=True)
    dbrows, dbtabs = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    for r in wb["业务数据目录"].iter_rows(min_row=2, values_only=True):
        db = str(r[23] or "").strip().lower()
        if not db:
            continue
        key = f"{r[0]}/{r[1]}"
        dbrows[db][key] += 1
        for t in str(r[25] or "").split(";"):
            t = t.strip().lower()
            if t:
                dbtabs[db].add((t, key))
    wb.close()
    return dbrows, dbtabs


def load_k05():
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    out = {}
    for r in wb["数据库L1L2建议"].iter_rows(min_row=2, values_only=True):
        if r[0]:
            out[str(r[0]).strip().lower()] = {"l1": r[3], "l2": r[4], "src": r[1], "dept": r[2]}
    wb.close()
    return out


def load_l4index():
    rows = []
    for fn in sorted(os.listdir(L4IDX)):
        if not fn.endswith("_L4索引.csv"):
            continue
        for r in read_csv(os.path.join(L4IDX, fn)):
            rows.append((r["L1数据域"], r["L2数据主题"], r["L3业务对象"],
                         r["L4逻辑实体"], int(r["L5属性数"] or 0)))
    return rows


def load_peer22():
    out = {}
    for r in read_csv(PEER22):
        out[(r["数据库名"], r["表英文名称"])] = r
    return out


# ── 内容形态分类（逐表字段实测；只作判域证据，不作 S2 业务性判定）──────────
SHAPE_RULES = [
    ("身份与访问控制", {"USER", "PRIVILEGE", "PERMISSIONS", "PERMISSION", "ROLE", "RESOURCE",
                        "AUTH", "AUTHORIZATION", "MENU", "ACCOUNT"}),
    ("接口与网关配置", {"API", "GATEWAY", "ROUTE", "URI", "URL", "STAGE", "RATE", "VARIABLE",
                        "PREDICATE", "FILTER"}),
    ("组织与地区主数据", {"ORG", "ORGAN", "ORGANIZATION", "REGION", "MANAGING", "CITY",
                          "UNIT", "COMPANY", "DIVISION", "FACTORY", "AREA", "WORKPLACE"}),
    ("字典与编码规则", {"DICT", "DICTIONARY", "CODE", "SEQUENCE", "SEARIAL", "RULE",
                        "CONFIG", "CONF", "CFG", "NUMBER", "RANGE", "FIELD"}),
    ("质检与检验", {"INSPECTION", "QUALITY", "TEST", "BTC", "SAMPLING", "EXECUTIVE",
                    "STANDARD", "REPAIR", "RESULT", "WARNING"}),
    ("仓储与出入库单据", {"WAREHOUSE", "WMS", "STORAGE", "SCHEDULE", "EVENTS", "ASN",
                          "CONSIGN", "BOX", "DELIVERY"}),
    ("供应商与合规", {"SUPPLIER", "CP", "COMPLIANCE", "SRM", "PBAG", "COOPERATION",
                      "EVALUATION", "DRAFT", "QUOTED", "PRICE", "BILLING", "REVIEW", "TAG"}),
    ("电商渠道对接", {"TAOBAO", "JD", "JINGDONG", "JITSELF", "JITX", "JIT", "AIKUCUN",
                      "CHAIN", "PLATFORM", "PUSH", "SKU", "COMMODITY", "SHELF"}),
    ("项目与任务", {"PROJECT", "BIZ", "OA", "PLAN", "TASK", "TASKTEMPLATE", "PROCESS"}),
    ("电子签章与文件服务", {"SEAL", "SIGN", "CONTRACT"}),
    ("AI应用与反馈", {"AI", "FEEDBACK", "AGENT", "PROMPT"}),
]
# 形态 → L1/L2 映射（L2 名称均取自 614 在册 L1/L2 对；空值＝该形态不具域判别力）
SHAPE_L1L2 = {
    "身份与访问控制": ("信息科技", "安全与风险管理"),
    "接口与网关配置": ("信息科技", "IT产品构建和管理"),
    "电子签章与文件服务": ("信息科技", "IT产品构建和管理"),
    "AI应用与反馈": ("信息科技", "IT产品构建和管理"),
    "质检与检验": ("生产制造", "品质控制"),
    "仓储与出入库单据": ("生产制造", "生产库存"),
    "供应商与合规": ("商品采购", "供应商管理"),
    "电商渠道对接": ("零售", "电商运营"),
    "项目与任务": ("商品采购", "工程项目采购"),
    "组织与地区主数据": ("商品采购", "数据分发"),
    "字典与编码规则": ("", ""),     # 技术侧形态，多域共有 → 不作域判别
    "公告与配置": ("", ""),
    "附件与文件": ("", ""),
    "其他": ("", ""),
}
# 库名/系统前缀等无判别力的 token，不参与形态归类
SHAPE_STOP = {"TBL", "SYS", "POR", "UC", "BL", "MD", "BAS", "BASE", "SRM", "CPP", "SSP",
              "TDS", "DCP", "SYSMGT", "SIS", "FMDM", "ITG", "DTL", "MAIN", "INFO", "DATA",
              "APP", "MSG", "MESSAGE", "RELATION", "DETAIL", "LIST"}


def classify_shape(k, v):
    """按表名 token ＋ 字段实测归类；token 无命中时按字段内容判别。"""
    tk = {w for w in re.split(r"[_\d]+", (k[1] or "").upper()) if w} - SHAPE_STOP
    for name, roots in SHAPE_RULES:
        if tk & roots:
            return name
    fcn = " ".join((c or "") for _, c in v["f"])
    if any(w in fcn for w in ("密码", "登录", "权限", "角色", "菜单")):
        return "身份与访问控制"
    if any(w in fcn for w in ("文件路径", "oss", "分片", "附件")):
        return "附件与文件"
    if any(w in fcn for w in ("公告", "标题", "内容")) and len(v["f"]) <= 12:
        return "公告与配置"
    return "其他"


def build():
    inv, field_rows = load_input()
    keys = sorted(inv, key=lambda k: (k[0], k[1]))
    scope = dict(json.load(open(SCOPE, encoding="utf-8")))
    db014, db014t, l4_014, l1s_014 = load_014()
    obj614 = load_614()
    catdb, cattab = load_catalog()
    k05 = load_k05()
    l4idx = load_l4index()
    peer = load_peer22()

    assert len(keys) == EXPECTED_TABLES, f"表数应={EXPECTED_TABLES} 实得={len(keys)}"
    assert field_rows == EXPECTED_FIELDS, f"字段行应={EXPECTED_FIELDS} 实得={field_rows}"
    dbs = sorted({k[0] for k in keys})
    assert len(dbs) == EXPECTED_DBS, f"库数应={EXPECTED_DBS} 实得={len(dbs)}"
    assert set(dbs) == set(SYSTEM_MAP), f"系统映射缺库: {set(dbs) ^ set(SYSTEM_MAP)}"
    assert len(scope) == EXPECTED_TABLES
    for k in keys:
        assert f"{k[0]}.{k[1]}" in scope, f"批表不在范围底稿: {k}"
        assert scope[f"{k[0]}.{k[1]}"]["fields"] == len(inv[k]["f"]), f"字段数不符: {k}"

    # ── L4 语义通道：仅取表中文名与 014 在册 L4 逐字同名或高相似的判别性实体 ──
    name_l1 = collections.defaultdict(set)
    for l1, l2, l3, e, n in l4idx:
        name_l1[e].add(l1)
    sem_idx = [(l1, l2, l3, e, bg(e)) for l1, l2, l3, e, n in l4idx
               if len(e) >= 4 and len(name_l1[e]) == 1]
    exact_l4 = {e: (l1, l2, l3, n) for l1, l2, l3, e, n in l4idx}

    def sem_table(cn):
        b = bg(cn)
        return max(((dice(b, eb), l1, l2, l3, e) for l1, l2, l3, e, eb in sem_idx),
                   default=(0.0, "", "", "", ""))

    sem_vote = collections.defaultdict(collections.Counter)
    sem_sum = collections.defaultdict(collections.Counter)
    sem_detail = collections.defaultdict(dict)
    for (db, t) in keys:
        cn = inv[(db, t)]["cn"] or ""
        if not cn:
            continue
        best = sem_table(cn)
        sem_detail[(db, t)] = best
        if best[0] >= 0.45:
            sem_vote[db][f"{best[1]}/{best[2]}"] += 1
        if best[0] >= 0.30:
            sem_sum[db][f"{best[1]}/{best[2]}"] += best[0]

    # ── 逐库判定 ─────────────────────────────────────────────────────────
    # 判定顺序（通道权重固定，可复算）：
    #   ①014 在册目录·表级众数（最权威，含库级行分布佐证）
    #   ②混合目录·表级众数
    #   ③K05 编目建议（L1 单通道）
    #   ④表名/表中文名→014 L4 语义（判别性实体，≥0.45）
    #   ⑤数据源名称部门线索（仅作佐证，不单独定 L2）
    #   ⑥内容形态（逐表字段实测归类，作占比证据；库无登记锚点时为主要判据）
    judged = {}
    shape_stat = {}
    weak014 = {}
    for db in dbs:
        ks = [k for k in keys if k[0] == db]
        n = len(ks)
        ch = []
        l1 = l2 = ""
        conf = "无证据"
        src = ""

        # ① 014 表级众数（表级 distinct，非字段行加权——同库同表按行重复会放大大表权重）
        t014 = collections.Counter()
        for (tb, k) in db014t.get(db, set()):
            t014[k] += 1
        if t014:
            top, topn = t014.most_common(1)[0]
            tot = sum(t014.values())
            share = topn / tot
            a1, a2 = top.split("/")
            l1, l2, src = a1, a2, "①014在册目录·表级众数"
            # 样本量下限：在册表数 <3 时该通道只作参考（单表不能代表库级归属）
            if tot < 3:
                weak014[db] = True
                conf = f"低（014 在册仅 {tot} 表，样本不足，只作参考）"
            else:
                conf = (f"L1 高／L2 高（014 表级众数 {share * 100:.1f}%）" if share >= 0.5
                        else f"L1 中／L2 中（014 表级众数 {share * 100:.1f}%，多义）" if share >= 0.25
                        else f"L1 中／L2 低（014 表级众数 {share * 100:.1f}%，多义）")
            ch.append(f"①014在册目录：本库在册 {tot} 表 → " +
                      "；".join(f"{k} {v}/{tot}（{pct(v, tot)}）" for k, v in t014.most_common(3)) +
                      ("；⚠样本 <3 表，库级代表性不足，转由内容形态裁定" if tot < 3 else ""))
            row_dist = db014.get(db, collections.Counter())
            if row_dist:
                rt = sum(row_dist.values())
                ch.append(f"  行级佐证：{rt} 行 → " +
                          "；".join(f"{k} {v}（{pct(v, rt)}）" for k, v in row_dist.most_common(2)))
        # ② 混合目录
        tcat = collections.Counter()
        for (tb, k) in cattab.get(db, set()):
            tcat[k] += 1
        if tcat:
            top, topn = tcat.most_common(1)[0]
            tot = sum(tcat.values())
            ch.append(f"②混合目录：本库关联 {tot} 表 → " +
                      "；".join(f"{k} {v}/{tot}（{pct(v, tot)}）" for k, v in tcat.most_common(3)))
            if not l1:
                a1, a2 = top.split("/")
                l1, l2, src = a1, a2, "②混合目录·表级众数"
                share = topn / tot
                conf = (f"高（混合目录表级众数 {share * 100:.1f}%）" if share >= 0.5
                        else f"中（混合目录表级众数 {share * 100:.1f}%，多义）")
        # ③ K05
        kr = k05.get(db)
        if kr:
            ch.append(f"③编目K05《数据库L1L2建议》：L1={kr['l1'] or '空'}，L2={kr['l2'] or '（空）'}，"
                      f"数据源={kr['src'] or '（空）'}，部门线索={kr['dept'] or '（空）'}")
            if not l1 and kr.get("l1"):
                l1, l2, src, conf = kr["l1"], (kr["l2"] or ""), "③K05 单通道", "中（仅编目K05 单通道）"
        # ④ 语义（表名→014 L4 判别性实体）
        sv, ss = sem_vote.get(db, collections.Counter()), sem_sum.get(db, collections.Counter())
        if sv:
            ch.append(f"④表语义（表中文名↔014 L4 判别性实体，相似度≥0.45）：命中 {sum(sv.values())}/{n} 表 → " +
                      "；".join(f"{k} {v} 表" for k, v in sv.most_common(3)) +
                      "；加权和（≥0.30）" + "；".join(f"{k} {v:.2f}" for k, v in ss.most_common(2)))
            if not l1:
                top = sv.most_common(1)[0][0]
                a1, a2 = top.split("/")
                l1, l2, src = a1, a2, "④表语义·014 L4 判别性实体"
                conf = f"低（仅表语义通道，{sum(sv.values())}/{n} 表命中）"
        # ⑤ 数据源名部门线索
        srcnames = collections.Counter()
        for k in ks:
            srcnames.update(inv[k]["src"])
        ds = "；".join(v for v, _ in sorted(srcnames.items(), key=lambda x: (-x[1], x[0])))
        dept = re.match(r"(?:dct_)?([^_]+)", ds.split("；")[0]).group(1) if ds else ""
        ch.append(f"⑤数据源名称（权威列）：{ds}；部门线索={dept}（部门非 014 L1 取值，不作 L1）")

        # ⑥ 内容形态通道（逐表字段实测归类，占比作证据；库无登记锚点时的主要判据）
        shape = collections.Counter()
        shape_ex = collections.defaultdict(list)
        for k in ks:
            cl = classify_shape(k, inv[k])
            shape[cl] += 1
            shape_ex[cl].append(k[1])
        ch.append(f"⑥内容形态（逐表字段实测归类，{n} 表）：" +
                  "；".join(f"{c} {v}/{n}（{pct(v, n)}）" for c, v in shape.most_common()) +
                  ("；示例：" + "；".join(f"{c}={','.join(shape_ex[c][:3])}" for c, _ in shape.most_common(2))
                   if shape else ""))
        shape_stat[db] = shape

        # L1 名称合法性（014 在册 L1 九域）
        if l1 and l1 not in l1s_014:
            ch.append(f"⚠L1「{l1}」不在 014 在册 L1 九域 → 判为无效通道")
            l1 = ""
        # L2 名称合法性（614 在册 L1/L2 对）
        if l1 and l2 and (l1, l2) not in obj614:
            ch.append(f"⚠L2「{l1}/{l2}」不在 614 在册 L1/L2 对 → 降级为参考候选")
            l2, conf = f"（待定）参考候选 {l2}", conf + "；L2 名称待复核"
        if not l1:
            l1, src, conf = "待定", "无登记通道证据", "无证据"
        mark = "无需代决" if conf.startswith("L1 高") else ADJ
        judged[db] = {
            "l1": l1, "l2": l2 or "（待S1实测补）", "conf": conf, "src": src, "mark": mark,
            "ch": ch, "n": n, "fields": sum(len(inv[k]["f"]) for k in ks),
            "ds": ds, "dept": dept, "shape": shape,
        }


    # ── 无登记锚点库：按内容形态占比裁定（规则化，可复算；占比≡证据）───────────
    # 判据：取 SHAPE_L1L2 有域归属的形态中占比最高者；其占比 ≥40% 为「中」，≥60% 且领先
    #       第二域 ≥20 个百分点为「高」；无任何形态 ≥40% → 保留待定并标 ADJ
    for db in dbs:
        j = judged[db]
        if j["src"].startswith("①") and not weak014.get(db):   # 014 有充足库级锚点，不覆盖
            continue
        dom = collections.Counter()
        dom_ex = collections.defaultdict(list)
        for cls, cnt in j["shape"].items():
            l1, l2 = SHAPE_L1L2.get(cls, ("", ""))
            if l1:
                dom[f"{l1}/{l2}"] += cnt
                dom_ex[f"{l1}/{l2}"].append(cls)
        if not dom:
            j["ch"].append("⑥内容形态裁定：本库无任一形态具备域判别力（全为技术侧形态）→ L1 待定")
            continue
        ranked = dom.most_common()
        top, topn = ranked[0]
        tot = sum(dom.values())
        second = ranked[1][1] if len(ranked) > 1 else 0
        share = topn / j["n"]
        lead = (topn - second) / j["n"]
        l1, l2 = top.split("/")
        # L1＝在「有域归属的表」中是否主导（技术侧形态不作反证）；L2＝在全部表中是否主导
        l1_share = topn / tot if tot else 0.0
        l1_lead = (topn - second) / tot if tot else 0.0
        if l1_share >= 0.60 and l1_lead >= 0.20:
            l1c = "高"
        elif l1_share >= 0.40:
            l1c = "中"
        else:
            l1c = "低"
        if share >= 0.60 and lead >= 0.20:
            l2c = "高"
        elif share >= 0.40:
            l2c = "中"
        else:
            l2c = "低"
        # 样本量护栏：表数 <3 的库 L2 最多「中」（单表无法支撑 L2 级判定）
        if j["n"] < 3 and l2c == "高":
            l2c = "中"
        detail = (f"L1：有域归属 {tot} 表中 {topn}={l1_share * 100:.1f}%，领先第二域 {l1_lead * 100:.1f}pp；"
                  f"库级全 {j['n']} 表中 {topn}={share * 100:.1f}%，领先 {lead * 100:.1f}pp"
                  + (f"；库仅 {j['n']} 表，L2 置信上限「中」" if j["n"] < 3 else ""))
        conf = (f"L1 {l1c}／L2 {l2c}（{detail}）" if l2c != "低"
                else f"L1 {l1c}／L2 低（{detail}，不足以定库级 L2）")
        j["ch"].append(
            f"⑥内容形态裁定（规则：取有域归属形态的最大占比）→ L1={l1}／L2={l2}；"
            f"域归属形态分布：" +
            "；".join(f"{k} {v}/{j['n']}（{pct(v, j['n'])}，含 {'/'.join(dom_ex[k])}）"
                     for k, v in ranked[:3]))
        j["l1"], j["l2"], j["conf"] = l1, l2, conf
        j["src"] = "⑥内容形态·逐表字段实测归类（库无登记锚点）"
        j["mark"] = "无需代决" if (l1c == "高" and l2c == "高") else ADJ

    # ── 库级跨域占比（表级 L2 ≠ 库级 L2 的表，用于「跨域须给占比证据」）──────
    def table_l2_hint(db, t, cn):
        """表级 L2 参考（与库级 L2 比对用；不作为独立建议值出口）。"""
        best = sem_detail.get((db, t), (0, "", "", "", ""))
        if best[0] >= 0.45 and best[1] == judged[db]["l1"]:
            return best[2], best[0]
        return "", 0.0

    cross = collections.defaultdict(list)
    for (db, t) in keys:
        if (db, t) in PEER_OVERLAP:
            continue
        cn = inv[(db, t)]["cn"] or ""
        h2, s = table_l2_hint(db, t, cn)
        if h2 and h2 != judged[db]["l2"] and not judged[db]["l2"].startswith("（待定）"):
            cross[db].append((t, cn, h2, round(s, 2)))
    for db in dbs:
        if cross[db]:
            judged[db]["ch"].append(
                f"⑦库内跨 L2 占比：{len(cross[db])}/{judged[db]['n']} 表（"
                f"{len(cross[db]) / judged[db]['n'] * 100:.1f}%）表级语义指向其他 L2 → " +
                "；".join(f"{t}（{h}，{s}）" for t, cn, h, s in cross[db][:6]) +
                ("…" if len(cross[db]) > 6 else "") + "，留 S3/S4 逐表复核")

    return dict(inv=inv, keys=keys, field_rows=field_rows, dbs=dbs, judged=judged,
                sem_detail=sem_detail, exact_l4=exact_l4, peer=peer, cross=cross,
                shape_stat=shape_stat,
                db014=db014, db014t=db014t, catdb=catdb, cattab=cattab, k05=k05,
                obj614=obj614, l1s_014=l1s_014, l4idx=l4idx)


# ── 产物生成 ────────────────────────────────────────────────────────────
def emit(D):
    inv, keys, dbs, judged = D["inv"], D["keys"], D["dbs"], D["judged"]
    peer = D["peer"]

    # 表中文名：源值零改写；空白取二批存档（本批实测 0 空白，保留兜底）
    arc_cn = {}
    for r in read_csv(ARC_S0):
        arc_cn[(r["数据库名"], r["表名"])] = r["表中文名"]
    tcn, tcn_src = {}, {}
    for k in keys:
        raw = inv[k]["cn"]
        if raw not in (None, ""):
            tcn[k], tcn_src[k] = raw, "原值"
        elif arc_cn.get(k):
            tcn[k], tcn_src[k] = arc_cn[k], "第二批存档切片（①级）"
        else:
            tcn[k], tcn_src[k] = "（缺失）", "缺失"

    # ① 系统清单
    sysrows = []
    groups = collections.defaultdict(set)
    for db in dbs:
        groups[SYSTEM_MAP[db][0]].add(db)
    order = sorted(groups.items(), key=lambda kv: (-sum(judged[d]["n"] for d in kv[1]), kv[0]))
    for i, (sysname, dbset) in enumerate(order, 1):
        dbl = sorted(dbset)
        tabs = sum(judged[d]["n"] for d in dbl)
        flds = sum(judged[d]["fields"] for d in dbl)
        confs, evs = [], []
        for d in dbl:
            confs.append(SYSTEM_MAP[d][2])
            evs.append(f"{d}: {SYSTEM_MAP[d][1]}")
        conf = "高" if all(c == "高" for c in confs) else ("低" if any(c == "低" for c in confs) else "中")
        sysrows.append([i, sysname, "；".join(dbl), tabs, flds, pct(tabs, len(keys)), conf,
                        " ｜ ".join(evs), "无需代决" if conf == "高" else ADJ])
    write_csv(os.path.join(OUT, "S0_系统清单_第2.3批.csv"),
              ["序号", "所属系统", "数据库名", "表数", "字段数", "表数占比", "系统名置信度",
               "系统名证据", "代决标记"], sysrows)

    # ② 库清单
    dbrows = []
    for i, db in enumerate(sorted(dbs, key=lambda d: (-judged[d]["n"], d)), 1):
        ks = [k for k in keys if k[0] == db]
        fs = [(fn, fcn) for k in ks for fn, fcn in inv[k]["f"]]
        raw = sum(1 for _, c in fs if c)
        impure = [(fn, c) for fn, c in fs if c and not PURE.match(c)]
        ws_name = sum(1 for _, c in fs if c and c != c.strip())
        blank = sum(1 for _, c in fs if not c)
        dbrows.append([i, db, SYSTEM_MAP[db][0], judged[db]["ds"], len(ks), len(fs),
                       raw, pct(raw, len(fs)), blank, len(impure), pct(len(impure), len(fs)),
                       len({c for _, c in impure}), ws_name,
                       "原值覆盖率＝字段中名非空占比；非纯名＝R-N5 正则 ^[一-龥A-Za-z0-9_]+$ 取反"])
    write_csv(os.path.join(OUT, "S0_库清单_第2.3批.csv"),
              ["序号", "数据库名", "所属系统", "数据源名称", "表数", "字段数",
               "有中文名字段数", "原值覆盖率", "中名空白行数", "非纯名字段行数", "非纯名率",
               "非纯名distinct", "首尾空白行数", "口径"], dbrows)

    # ③ 主业务场景清单（词根簇分布，非互斥）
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
                     "本批表英文名词根命中（非互斥计数）；词根义见 S0_语境词表_第2.3批.csv；"
                     "只列分布，本清单不构成业务域判定（红线：只剖析不判业务性）"])
    write_csv(os.path.join(OUT, "S0_主业务场景清单_第2.3批.csv"),
              ["排名", "场景（词根簇）", "证据词根（本批表名命中次数）", "命中表数",
               "占本批表数比（非互斥）", "命中表清单", "出处与口径"], out3)

    # ④ 语境词表（逐条带出处：词根词典行号 or 本批字段中名实例）
    dict_map = {}
    for fn in sorted(os.listdir(DICTDIR)):
        if not fn.startswith("词根词典_") or not fn.endswith(".csv"):
            continue
        dom = fn[len("词根词典_"):-4]
        for lineno, r in enumerate(read_csv(os.path.join(DICTDIR, fn)), start=2):
            root = (r.get("词根") or "").upper()
            if root:
                dict_map.setdefault(root, (dom, lineno, r))
    tname_freq, fname_freq = collections.Counter(), collections.Counter()
    field_cn, table_cn_by_root = collections.defaultdict(list), collections.defaultdict(list)
    for k in keys:
        tname_freq.update(tokens(k[1]))
        if tcn[k] not in ("（缺失）",):
            for t in tokens(k[1]):
                table_cn_by_root[t].append((k[1], k[0], tcn[k]))
        for fn, fcn in inv[k]["f"]:
            fname_freq.update(tokens(fn))
            if fcn:
                for t in tokens(fn):
                    field_cn[t].append((k[1], fn, fcn))
    roots = set(tname_freq) | set(fname_freq)

    def verified(root, term):
        inst = field_cn.get(root, [])
        if inst and term:
            hit = [x for x in inst if term in x[2]]
            if hit:
                return (f"本批字段中名核实：含词根 {root} 的 {len(inst)} 个字段中 {len(hit)} 个中文名含「{term}」"
                        f"（{len(hit) / len(inst) * 100:.1f}%）；实例 {hit[0][0]}.{hit[0][1]}“{hit[0][2].strip()}”")
        tinst = table_cn_by_root.get(root, [])
        if tinst and term:
            hit = [x for x in tinst if term in x[2]]
            if hit:
                return (f"本批表中文名核实：含词根 {root} 的 {len({x[0] for x in tinst})} 张表中 "
                        f"{len({x[0] for x in hit})} 张中文名含「{term}」；"
                        f"实例 {hit[0][0]}@{hit[0][1]}“{hit[0][2]}”")
        return None

    entries = []
    for root, (dom, lineno, row) in sorted(dict_map.items()):
        if root not in roots:
            continue
        base = re.split(r"[（(:：\s]", row.get("中文名") or "")[0].strip()
        ev = verified(root, base)
        if not ev:
            continue
        entries.append([root, row.get("中文名"), f"词根词典（{dom}）",
                        tname_freq[root], fname_freq[root],
                        f"词根词典_{dom}.csv:第{lineno}行（词根={root}，中文名={row.get('中文名')}，"
                        f"频率={row.get('频率')}，样本字段={row.get('样本字段')}）；{ev}",
                        "词典v1（2026-11-06）"])
    have = {e[0].upper() for e in entries}
    CORE = [("USER", "用户"), ("PRIVILEGE", "权限"), ("PERMISSION", "权限"),
            ("ROLE", "角色"), ("RESOURCE", "资源"), ("DICT", "字典"), ("ORG", "组织"),
            ("REGION", "地区"), ("SUPPLIER", "供应商"), ("QUALITY", "质量"),
            ("INSPECTION", "稽查"), ("WAREHOUSE", "仓库"), ("CHAIN", "渠道"),
            ("PLATFORM", "平台"), ("API", "API"), ("NOTICE", "公告"), ("FACTORY", "工厂"),
            ("SKU", "SKU"), ("MATERIAL", "物料"), ("RULE", "规则"), ("FILE", "文件"),
            ("CODE", "编码"), ("BRAND", "品牌"), ("PROJECT", "项目"), ("GROUP", "分组")]
    for root, term in CORE:
        if root in have or root not in roots:
            continue
        ev = verified(root, term)
        if not ev:
            continue
        entries.append([root, term, "域核心词根（本批实例核实）", tname_freq[root],
                        fname_freq[root], ev, "S0-第2.3批 机械复算（2026-11-09）"])
        have.add(root)
    entries.sort(key=lambda e: (-(e[3] + e[4]), e[2].startswith("词根词典") is False, e[0]))
    vocabrows = [[i] + e for i, e in enumerate(entries, 1)]
    write_csv(os.path.join(OUT, "S0_语境词表_第2.3批.csv"),
              ["序号", "词根", "中文义", "词根类型", "本批表名频次", "本批字段名频次",
               "出处（逐条）", "版本"], vocabrows)

    # ⑤ 库级 L1/L2 建议（唯一出口）
    l1rows = []
    for i, db in enumerate(sorted(dbs, key=lambda d: (-judged[d]["n"], d)), 1):
        j = judged[db]
        l1rows.append([i, db, SYSTEM_MAP[db][0], j["ds"], j["dept"] or "（无）",
                       j["l1"], j["l2"], j["conf"], j["mark"], j["src"],
                       "\n".join(j["ch"]),
                       "库级归属唯一出口（V3.1 D8）；不另出第二份 L1/L2 建议；只剖析不判业务性"])
    write_csv(os.path.join(OUT, "S0_L1L2建议_第2.3批.csv"),
              ["序号", "数据库名", "所属系统", "数据源名称", "部门线索", "建议L1", "建议L2",
               "L2置信度", "代决标记", "采信通道", "证据（分通道）", "口径"], l1rows)

    # ⑥ 表级 L2 建议（292 行；6 张重叠表引用 2.2 结论）
    tabrows = []
    for i, k in enumerate(keys, 1):
        db, t = k
        j = judged[db]
        if k in PEER_OVERLAP:
            p = peer.get(k)
            assert p, f"2.2 批结论缺表: {k}"
            tabrows.append([i, db, t, tcn[k], len(inv[k]["f"]), p["建议L1"], p["建议L2"],
                            p["L2置信度"], "无需代决（引用2.2批结论）", "源自2.2批",
                            f"E11 禁同表双批并行：本表由 2.2 批 S0 独立判定，本批只引用不重判；"
                            f"2.2 批证据=『{p['证据']}』"])
            continue
        best = D["sem_detail"].get(k, (0, "", "", "", ""))
        tk = tokens(t)
        sb, sbn = "", 0
        for scene, roots in SCENES:
            m = len(tk & roots)
            if m > sbn:
                sb, sbn = scene, m
        # 表级 L2：优先本表内容形态映射（须与库级 L1 同域），否则落库级 L2
        shape_cls = classify_shape(k, inv[k])
        sl1, sl2 = SHAPE_L1L2.get(shape_cls, ("", ""))
        ev = [f"表名场景簇={sb or '（无命中）'}", f"内容形态={shape_cls}"]
        if sl1 == j["l1"] and sl2:
            l2v, conf = sl2, f"中（本表形态={shape_cls} → {sl1}/{sl2}，与库级 L1 同域）"
            ev.append(f"形态映射 → {sl1}/{sl2}")
        else:
            l2v = j["l2"]
            conf = "低（本表无同域形态映射，沿用库级 L2；库级置信：" + j["conf"] + "）"
            ev.append(f"形态无同域映射（形态域={sl1 or '（技术侧，无域判别力）'}）→ 落库级 L2={j['l2']}")
        if best[0] >= 0.45 and best[1] == j["l1"]:
            ev.append(f"表中文名↔014 L4 判别性实体：{best[4]}（{best[1]}/{best[2]}/{best[3]}，"
                      f"相似度 {best[0]:.2f}）")
            if best[2] != l2v:
                ev.append(f"⚠语义通道指向 {best[2]}，与本表建议 L2={l2v} 分歧，留 S3/S4 复核")
        else:
            ev.append(f"表中文名↔014 L4：最高相似度 {best[0]:.2f}"
                      + ("（<0.45 不采信）" if best[0] < 0.45 else f"（跨域 {best[1]}，不采信）"))
        mark = "无需代决" if conf.startswith("高") else ADJ
        tabrows.append([i, db, t, tcn[k], len(inv[k]["f"]), j["l1"], l2v, conf, mark,
                        "本批判定", "；".join(ev)])
    write_csv(os.path.join(OUT, "S0_表级_L2建议.csv"),
              ["序号", "数据库名", "表英文名称", "表中文名称", "字段数", "建议L1", "建议L2",
               "L2置信度", "代决标记", "批际来源", "证据"], tabrows)

    # ⑦ 跨库同名族对照（45 族 99 表；族内同构性断言数据）
    names = collections.defaultdict(list)
    for db, t in keys:
        names[t].append(db)
    famrows, fam_stat = [], []
    for t in sorted(names):
        dblist = sorted(names[t])
        if len(dblist) < 2:
            continue
        sets = {db: frozenset(x for x, _ in inv[(db, t)]["f"]) for db in dblist}
        pairs, noniso = 0, []
        for ai in range(len(dblist)):
            for bi in range(ai + 1, len(dblist)):
                a, b = dblist[ai], dblist[bi]
                pairs += 1
                if sets[a] != sets[b]:
                    noniso.append(f"{a}↔{b}（本库多 {len(sets[a] - sets[b])}／对方多 {len(sets[b] - sets[a])}）")
        famrows.append([t, len(dblist), "；".join(dblist),
                        "；".join(str(len(sets[d])) for d in dblist),
                        "是" if noniso else "否",
                        "；".join(noniso) or "族内逐对字段集全等",
                        "；".join(f"{d}→{judged[d]['l1']}/{judged[d]['l2']}" for d in dblist),
                        "是" if len({judged[d]["l1"] for d in dblist}) > 1 else "否",
                        "本批表级 L1 归属"])
        fam_stat.append((t, len(dblist), pairs, len(noniso)))
    write_csv(os.path.join(OUT, "S0_跨库同名对照_第2.3批.csv"),
              ["表英文名称", "库数", "所在库", "各库字段数", "族内是否非全等",
               "非全等明细", "各库L1/L2归属", "是否存在跨库L1分歧", "口径"], famrows)

    # ⑧ 域级档（18 库逐库：库名→L1→L2→证据指针→表数/字段行数）
    domrows = []
    for i, db in enumerate(sorted(dbs, key=lambda d: (-judged[d]["n"], d)), 1):
        j = judged[db]
        ver = pkg_version(j["l1"])
        domrows.append([i, db, SYSTEM_MAP[db][0], j["n"], j["fields"], j["l1"], j["l2"],
                        j["conf"], j["src"], len(j["ch"]),
                        f"S0_L1L2建议_第2.3批.csv 第{i}行「证据（分通道）」列（{len(j['ch'])} 条通道）",
                        f"{j['l1']}={ver}", ver, j["mark"]])
    write_csv(os.path.join(OUT, "S0_域级档_第2.3批.csv"),
              ["序号", "数据库名", "所属系统", "表数", "字段行数", "建议L1", "建议L2",
               "L2置信度", "采信通道", "证据通道数", "证据指针",
               "域包版本号", "域包版本（纯值）", "代决标记"], domrows)

    # ⑨ 四清单合并件
    merged = []
    for r in sysrows:
        merged.append(["①系统清单", r[0], "所属系统", r[1],
                       f"数据库={r[2]}；表数={r[3]}；字段数={r[4]}；表数占比={r[5]}；置信度={r[6]}",
                       r[7]])
    for r in dbrows:
        merged.append(["②库清单", r[0], "数据库名", r[1],
                       f"表数={r[4]}；字段数={r[5]}；原值覆盖率={r[7]}；中名空白={r[8]}；"
                       f"非纯名行={r[9]}（{r[10]}）；distinct={r[11]}；首尾空白={r[12]}；数据源={r[3]}",
                       r[13]])
    for r in out3:
        merged.append(["③主业务场景清单", r[0], "场景（词根簇）", r[1],
                       f"证据词根={r[2]}；命中表数={r[3]}；占比={r[4]}", r[6]])
    for r in vocabrows:
        merged.append(["④语境词表", r[0], "词根", r[1],
                       f"中文义={r[2]}；类型={r[3]}；表名频次={r[4]}；字段名频次={r[5]}", r[6]])
    write_csv(os.path.join(OUT, "S0_四清单合并_第2.3批.csv"),
              ["清单类型", "序号", "主键列", "主键值", "清单内容", "出处与口径"], merged)

    return dict(sysrows=sysrows, dbrows=dbrows, out3=out3, vocabrows=vocabrows,
                l1rows=l1rows, tabrows=tabrows, famrows=famrows, fam_stat=fam_stat,
                domrows=domrows, merged=merged, union=union, tcn=tcn, tcn_src=tcn_src)


if __name__ == "__main__":
    D = build()
    E = emit(D)
    print(f"S0 build OK: 表={len(D['keys'])} 唯一表名={len({k[1] for k in D['keys']})} "
          f"库={len(D['dbs'])} 字段行={D['field_rows']}")
    print(f"  系统={len(E['sysrows'])} 库={len(E['dbrows'])} 场景={len(E['out3'])} "
          f"语境={len(E['vocabrows'])} 库级L1L2={len(E['l1rows'])} 表级L2={len(E['tabrows'])} "
          f"同名族={len(E['famrows'])} 域级档={len(E['domrows'])}")
    print(f"  场景并集={len(E['union'])}/{len(D['keys'])} "
          f"重叠表={sum(1 for k in D['keys'] if k in PEER_OVERLAP)}")
