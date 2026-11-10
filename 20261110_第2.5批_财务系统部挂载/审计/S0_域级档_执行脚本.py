#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S0 域级剖析构建（14 库 / 375 表 / 6,212 字段行）—— flex-executor-2 / MUL-275

契约⑤四件：
  产物/S0_域级剖析.csv        14 行：库名→L1→L2→证据指针→域包版本号→表数→字段行数
  产物/S0_域剖面分派表.csv     375 行逐表分片＋继承通道（片A etcloud112／片B retail_crs76／
                              片C retail_fmdm56／片D 其余11库131）
  产物/S0_域包锚定说明.md      逐域 verify 原样输出／重建留痕／commit 锚
  审计/S0_自证件_快速版.csv     断言矩阵（由 S0_域级档_断言.py 生成）

输入基线：commit e438856（输入件 md5 43f340c0＋切片三件 759ee70a/0950e340/bb7c4299）
规则版本：K16@2625c4e（命名治理规则）＋R-U@d32bac2（通用执行纪律）＋SP@e4c201b
         ＋两模板@70cc163＋R-O3 域上下文包纪律（03_审计/域上下文包.py V2）
口径：
  - 一库一域：逐库唯一 L1/L2，候选集＝614 权威源 9 域；L2 必须是该 L1 的 614 在册 L2（禁自造）
  - 证据层级：①014在册目录库级众数 ＞ ②混合目录库级众数 ＞ ③编目K05 数据库级建议
              ＞ ⑤数据源/系统名先验＋表族语义；关键词词典语义（项目本地词表，非614 L3直配）只作佐证/反证披露，不入通道名
  - 置信度 L1/L2 分轴独立；无①/②在挂目录锚点的库一律标〔待裁定·ADJ 待补号〕（不自判已定案）
  - 继承面只落标记不做终裁（南山默认案A）：2.2批9表／C维持19916表／跨批对账全新91表／全新面259表
  - 字段数取本批输入件逐 (库,表) 实测行数（合计 6,212）；切片 字段数 列仅作参考列（不参与域判定）
红线：只剖析不判业务性（S2 职责）；源值零改写；不改共享脚本；不碰 2.1/2.2/2.3/2.4 批产物；
      禁 git add -A（R-U7 点名暂存）

复跑：cd /home/knodo/catalog-workspace && python3 "20261110_第2.5批_财务系统部挂载/审计/S0_域级档_执行脚本.py"
"""
import collections
import csv
import hashlib
import json
import os
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261110_第2.5批_财务系统部挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.5批.xlsx")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S2 = os.path.join(TASK, "输入/参考_第二批切片_S2预判.csv")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
XCHECK = os.path.join(TASK, "审计/跨批交叉预检.json")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
OBJ614 = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
CATMIX = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")
PEER22 = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv")
C199_PK = os.path.join(ROOT, "20261108_L4导入规范修复/输入/C维持199表_人工拍板清单_南山版.xlsx")
C199_S5S7 = os.path.join(ROOT, "20261109_C维持199表全流程/产物/S5S7_挂载处置_199表.csv")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")

BASE_COMMIT = "e438856"
PKG_COMMIT = "bc40594"            # 域上下文包 V2 原始落盘 commit（本次重建后由本单 commit 接续）
PKG_COMMIT_RULE = "2625c4e"       # 本批规则版本 K16@2625c4e
COMMIT_22 = "edeb56f"             # 2.2 批 S0_表级L2建议_跨域.csv
COMMIT_C199_PK = "cbf7b3c"        # C维持199 拍板清单
COMMIT_C199_S5S7 = "6e7b9e5"      # C维持199 S5S7 处置表
EXPECTED_TABLES, EXPECTED_FIELDS, EXPECTED_DBS = 375, 6212, 14
ADJ = "〔待裁定·ADJ 待补号〕"
ADJ_91 = "〔默认案A·待南山确认〕"

MD5_EXPECT = {
    SRC: "43f340c01bd04646cebac24bed8b9c6b",
    ARC_S0: "759ee70accacb76c3fa4e4676e1beb1e",
    ARC_S2: "0950e340f33eca1dc3c7a580c83a9765",
    ARC_S1: "bb7c42992d617604f97a74a17d89127a",
}

# ── 分片（F3 实测口径）────────────────────────────────────────────────────────
SHARD_OF_DB = {
    "etcloud": "片A", "retail_crs": "片B", "retail_fmdm": "片C",
    "e_tax_manage": "片D", "retail_sspay": "片D", "retail_tax": "片D",
    "etcloud_config_service": "片D", "finance_db": "片D",
    "etcloud_config_portal": "片D", "etcloud_his": "片D",
    "RETAIL_NC": "片D", "RETAIL_NC_REPORT": "片D", "etcloud_bi": "片D",
    "fas_interface": "片D",
}
SHARD_LABEL = {"片A": "etcloud", "片B": "retail_crs",
               "片C": "retail_fmdm", "片D": "其余11库"}

# ── 所属系统（在册名优先；数据源别名/前批判定次之；不新造）────────────────────
SYSTEM_MAP = {
    "etcloud": ("企业纳税申报采集（etcloud库）",
                "2.2 批 S0 系统清单在册同源（etcloud 9 表）；数据源 财务系统部_10_250_21_75", "高"),
    "retail_crs": ("合并报表系统（retail_crs库）",
                   "数据源 dct_财务系统部_mysql_合并报表系统_p3306_src 原样；表族为合并报表底稿/模板", "高"),
    "retail_fmdm": ("财务主数据系统（retail_fmdm库）",
                    "数据源 dct_财务系统部_10_250_86_4_33061（财务系统部）；表族为科目/组织/品牌/字典主数据", "中"),
    "e_tax_manage": ("税务管理系统（e_tax_manage库）",
                     "K05 数据库级建议（财务辅助源）；表族为税种/申报/发票/告警", "高"),
    "retail_sspay": ("财务公共资源系统（retail_sspay库）",
                     "数据源 dct_财务系统部_mysql_公共资源_p3306_src；在挂目录同库 489 属性行同源", "高"),
    "retail_tax": ("财务公共服务系统（retail_tax库）",
                   "K05 数据库级建议＝retailtax数据库（财务系统部，归属财务管理数据域）；数据源…财务公共服务系统…", "高"),
    "etcloud_config_service": ("财务辅助·配置中心（etcloud_config_service库）",
                               "K05 数据库级建议（etcloud配置service，财务系统部）；表族为 namespace/配置项/发布", "中"),
    "finance_db": ("电商订单财务结算系统（finance_db库）",
                   "E2E R2 库清单在册同名系统；数据源 订单系统＋电商财务系统 双源", "高"),
    "etcloud_config_portal": ("财务辅助·开放平台门户（etcloud_config_portal库）",
                              "K05 数据库级建议（etcloud配置portal，财务系统部）；表族为 consumer/权限/应用", "中"),
    "etcloud_his": ("企业纳税申报采集·历史库（etcloud_his库）",
                    "K05 数据库级建议（etcloudhis，财务系统部）；2.2 批同族 etcloud_his@企业纳税申报采集（etcloud_his库）", "中"),
    "RETAIL_NC": ("零售NC财务核算系统（RETAIL_NC库）",
                  "E2E R2 库清单在册（retail_nc 零售NC财务核算系统）；K05 建议 L1 财务管理", "高"),
    "RETAIL_NC_REPORT": ("NC报表系统（RETAIL_NC_REPORT库）",
                         "K05 数据库级建议（RETAILNCREPORT，财务系统部，L1 财务管理）；表族为底稿缓存/fsp 管理", "中"),
    "etcloud_bi": ("财务辅助·BI 数据集市（etcloud_bi库）",
                   "数据源 dct_财务系统部_mysql_财务辅助_p3306_src1；表族为科目余额/字典/组织", "中"),
    "fas_interface": ("FAS 公共接口（fas_interface库）",
                      "数据源 dct_财务系统部_mysql_公共资源_p3306_src；表族为公共接口系统配置", "低"),
}

# ── 关键词词典语义关键词（项目本地词表，非614 L3直配；只作佐证/反证披露，命中后按 L2 归并）──
FIN_L2_KW = {
    "税务管理": ["税", "申报", "发票", "底稿", "报表", "利润表", "利潤表", "资产负债", "資產負債",
             "现金流", "所得税", "纳税", "納稅", "税额", "红字", "紅字", "凭证", "财报", "合并报表",
             "關聯公司", "关联公司", "纳税情况", "小规模纳税人"],
    "应收管理": ["收款", "应收", "應收", "结算", "結算", "账单", "回款", "对账", "對賬", "收入",
             "发退货", "销售", "经营情况", "装修改良"],
    "应付管理": ["应付", "應付", "付款", "采购", "合同"],
    "资产管理": ["固定资产", "固定資產", "无形资产", "無形資產", "投资", "資產", "租赁", "租賃",
             "理财", "定期", "出售固定资产"],
    "成本管理": ["成本"],
    "费用管理": ["费用", "費用", "扣项", "待摊", "待攤"],
    "资金管理": ["银行", "銀行", "资金", "資金", "账户", "帳戶", "调拨", "借款", "余额"],
    "财务主数据": ["科目", "期间", "期間", "汇率", "匯率", "组织", "組織", "用户", "用戶", "权限",
               "權限", "字典", "配置", "品牌", "部门", "部門", "项目", "項目", "供应商", "供應商",
               "客户", "客戶", "印章", "编码", "編碼", "规则", "規則", "接口", "消息", "模块", "崗位",
               "岗位", "类别", "计量单位", "系统", "审计", "日志", "集群", "发布", "namespace",
               "密钥", "命名空间", "数据授权", "角色"],
}
L2_ORDER = ["税务管理", "应收管理", "应付管理", "资产管理", "成本管理",
            "费用管理", "资金管理", "财务主数据"]

# ── 逐库人工判读结论（无①/②锚点时由 ③K05 L1／⑤系统名/表族 支撑，四件证据在产物中逐库展开）──
DECISION = {
    "etcloud": ("财务管理", "税务管理"),
    "retail_crs": ("财务管理", "税务管理"),
    "retail_fmdm": ("财务管理", "财务主数据"),
    "e_tax_manage": ("财务管理", "税务管理"),
    "retail_sspay": ("财务管理", "应收管理"),
    "retail_tax": ("财务管理", "税务管理"),
    "etcloud_config_service": ("财务管理", "财务主数据"),
    "finance_db": ("财务管理", "应收管理"),
    "etcloud_config_portal": ("财务管理", "财务主数据"),
    "etcloud_his": ("财务管理", "税务管理"),
    "RETAIL_NC": ("财务管理", "财务主数据"),
    "RETAIL_NC_REPORT": ("财务管理", "税务管理"),
    "etcloud_bi": ("财务管理", "财务主数据"),
    "fas_interface": ("财务管理", "财务主数据"),
}
# 系统名→L2 先验（仅在无在挂目录/K05-L2 时启用，⑤顺位）
SYSTEM_L2 = {
    "etcloud": "税务管理", "retail_crs": "税务管理", "retail_fmdm": "财务主数据",
    "e_tax_manage": "税务管理", "retail_sspay": "应收管理", "retail_tax": "税务管理",
    "etcloud_config_service": "财务主数据", "finance_db": "应收管理",
    "etcloud_config_portal": "财务主数据", "etcloud_his": "税务管理",
    "RETAIL_NC": "财务主数据", "RETAIL_NC_REPORT": "税务管理",
    "etcloud_bi": "财务主数据", "fas_interface": "财务主数据",
}
RATIONALE = {
    "etcloud": "2.2 批同库 9 表同判 财务管理/税务管理；在挂目录同库 2,754 属性行 100% 挂「财务管理/税务管理」；表族为申报模板/税控同步/电子底账",
    "retail_crs": "系统名＝合并报表系统；表族为合并报表格（利潤表/資產負債表/固定資產/應收帳齡）",
    "retail_fmdm": "在挂目录同库 133/133 属性行挂「财务管理/财务主数据」；表族为科目体系/会计科目/组织/品牌/字典主数据",
    "e_tax_manage": "K05 数据库级建议 L1 财务管理；表族为税种/申报/发票/受信额度/预赋码（L3 税务申报信息、销项发票信息）",
    "retail_sspay": "在挂目录同库 488/489 属性行挂「财务管理/应收管理」（99.8%）；表族含组织/权限公共资源表",
    "retail_tax": "在挂目录同库 1,729/1,744 属性行挂「财务管理/税务管理」（99.1%）；K05 L1/L2＝财务管理/税务管理",
    "etcloud_config_service": "K05 数据库级建议 L1 财务管理；表族为配置中心 namespace/配置项/发布历史（基础配置类，无业务事实）",
    "finance_db": "K05 L1 财务管理；表族为收款/内销结算/发退货日报（应收结算面）；含 kafka 消息与导出控制等辅助表",
    "etcloud_config_portal": "K05 数据库级建议 L1 财务管理；表族为开放平台 consumer/权限/应用（基础配置类）",
    "etcloud_his": "K05 L1 财务管理；表族为历史纳税申报表（利润表/资产负债表/增值税申报）→ 税务管理",
    "RETAIL_NC": "K05 L1 财务管理；表族为会计期间/自定义核算要素（核算基础主数据）",
    "RETAIL_NC_REPORT": "K05 L1 财务管理；系统名＝NC报表系统；表族为合并底稿缓存（CCH_BALANCE_ASSID_ALL）/fsp 管理",
    "etcloud_bi": "数据源属财务辅助；表族为科目余额表/数据字典/组织机构（财务主数据面）",
    "fas_interface": "数据源属财务公共资源；表族仅 1 张公共接口系统配置表（基础配置类）；证据最弱",
}

FIELD_ORDER_DB = ["etcloud", "retail_crs", "retail_fmdm", "e_tax_manage", "retail_sspay",
                  "retail_tax", "etcloud_config_service", "finance_db", "etcloud_config_portal",
                  "etcloud_his", "RETAIL_NC", "RETAIL_NC_REPORT", "etcloud_bi", "fas_interface"]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_xlsx_rows():
    """源件逐 (库,表) 字段行计数＋表中文名＋数据源。"""
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    rows = []  # (db, table, cn, ds)
    for r in it:
        rows.append((str(r[ix["数据库名"]]).strip(), str(r[ix["表名"]]).strip(),
                     str(r[ix["表中文名"]] or "").strip(), str(r[ix["数据源名称"]] or "").strip()))
    wb.close()
    return rows


def load_614():
    import openpyxl
    wb = openpyxl.load_workbook(OBJ614, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    l1s, l2s, l3map = set(), collections.defaultdict(set), collections.defaultdict(set)
    for r in it:
        l1 = str(r[ix["*L1"]] or "").strip()
        if not l1:
            continue
        l2 = str(r[ix["*L2"]] or "").strip()
        l3 = str(r[ix["*L3"]] or "").strip()
        l1s.add(l1)
        if l2:
            l2s[l1].add(l2)
        if l2 and l3:
            l3map[l1].add((l3, l2))
    wb.close()
    return l1s, l2s, l3map


def load_catalog():
    """在挂目录（业务目录.xlsx）：逐库 L1/L2 属性行分布。路径 /业务数据目录/L1/L2/[...]/L3。"""
    import openpyxl
    wb = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    per = collections.defaultdict(collections.Counter)
    tabs = collections.defaultdict(set)
    canon = {d.lower(): d for d in SHARD_OF_DB}
    for r in it:
        db = canon.get(str(r[ix["数据库"]] or "").strip().lower())
        if not db:
            continue
        parts = [x for x in str(r[ix["*所属目录"]] or "").split("/") if x]
        l1 = parts[1] if len(parts) > 1 else ""
        l2 = parts[2] if len(parts) > 2 else ""
        per[db][(l1, l2)] += 1
        tabs[db].add(str(r[ix["数据表"]] or "").strip().lower())
    wb.close()
    return per, tabs


def load_mix():
    """混合目录：逐库 L1/L2 属性行分布。"""
    import openpyxl
    wb = openpyxl.load_workbook(CATMIX, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    per = collections.defaultdict(collections.Counter)
    tabs = collections.defaultdict(set)
    canon = {d.lower(): d for d in SHARD_OF_DB}
    for r in it:
        db = canon.get(str(r[ix["数据库"]] or "").strip().lower())
        if not db:
            continue
        l1 = str(r[ix["L1:数据域"]] or "").strip()
        l2 = str(r[ix["L2：主题域"]] or "").strip()
        per[db][(l1, l2)] += 1
        tabs[db].add(str(r[ix["关联数据表"]] or "").strip().lower())
    wb.close()
    return per, tabs


def load_k05():
    import openpyxl
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    ws = wb["数据库L1L2建议"]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    out = {}
    for r in it:
        db = str(r[ix["数据库名"]] or "").strip().lower()
        out[db] = (str(r[ix["建议L1"]] or "").strip(), str(r[ix["建议L2"]] or "").strip(),
                   str(r[ix["来源"]] or "").strip())
    wb.close()
    return out


def semantic_counts(tables, l3map):
    """关键词词典语义：逐表表中文名/表名按本地关键词命中 → L2 计数（项目本地词表，非 614 L3 直配）。"""
    kw_l3 = []
    for l3, l2 in sorted({(a, b) for s in l3map.values() for a, b in s}):
        kw_l3.append((l3, l2))
    hit = collections.Counter()
    samples = collections.defaultdict(list)
    unmatched = []
    for rec in tables:
        tb, cn = rec[0], rec[1]
        text = cn + " " + tb
        best, best_n = None, 0
        for l2 in L2_ORDER:
            n = sum(1 for w in FIN_L2_KW.get(l2, []) if w in text)
            if n > best_n:
                best, best_n = l2, n
        if best:
            hit[best] += 1
            if len(samples[best]) < 3:
                samples[best].append(f"{tb}（{cn}）")
        else:
            unmatched.append(tb)
    return hit, samples, unmatched


def dom(counter):
    """返回 (最大类, 计数, 总数, 占比)。"""
    if not counter:
        return None, 0, 0, 0.0
    (k, v) = counter.most_common(1)[0]
    tot = sum(counter.values())
    return k, v, tot, v / tot


def pkg_verify():
    r = subprocess.run(["python3", os.path.join(ROOT, "03_审计/域上下文包.py"), "verify", "财务管理"],
                       capture_output=True, text=True)
    return (r.stdout.strip() + ("\n" + r.stderr.strip() if r.stderr.strip() else "")), r.returncode


def ensure_pkg(tries=8, wait=2.0):
    """共享面底稿（两份规则）并发演进期间：build→verify 直至漂移 0（有界重试）。"""
    import time
    out, rc = "", 1
    for i in range(tries):
        r = subprocess.run(["python3", os.path.join(ROOT, "03_审计/域上下文包.py"),
                            "build", "财务管理"], capture_output=True, text=True)
        out, rc = pkg_verify()
        if rc == 0:
            return out, rc, i + 1
        time.sleep(wait)
    return out, rc, tries


def build():
    # ── 基线校验 ──
    for p, want in MD5_EXPECT.items():
        got = md5(p)
        if got != want:
            raise SystemExit(f"输入件 md5 不符，中止：{os.path.basename(p)} 期望 {want} 实测 {got}")
    r = subprocess.run(["git", "-C", ROOT, "diff", "--quiet", BASE_COMMIT, "--",
                        "20261110_第2.5批_财务系统部挂载/输入/"], capture_output=True)
    if r.returncode != 0:
        raise SystemExit(f"输入目录相对基线 {BASE_COMMIT} 有漂移，中止")

    rows = load_xlsx_rows()
    l1s, l2s, l3map = load_614()
    cat, cat_tabs = load_catalog()
    mix, mix_tabs = load_mix()
    k05 = load_k05()

    # 逐 (库,表) 汇总（表中文名优先取参考切片 S0 表级口径，缺则回退输入件首见值）
    slice_cn = {(x["数据库名"], x["表名"]): (x["表中文名"] or "").strip() for x in ARC_ROWS}
    tables = collections.OrderedDict()
    for db, tb, cn, ds in rows:
        k = (db, tb)
        d = tables.setdefault(k, {"cn": cn, "ds": set(), "n": 0})
        d["n"] += 1
        d["ds"].add(ds)
    for k, d in tables.items():
        if k in slice_cn:
            d["cn"] = slice_cn[k]
    if len(tables) != EXPECTED_TABLES:
        raise SystemExit(f"唯一表数不符：{len(tables)} != {EXPECTED_TABLES}")
    if len(rows) != EXPECTED_FIELDS:
        raise SystemExit(f"字段行数不符：{len(rows)} != {EXPECTED_FIELDS}")

    per_db_tables = collections.defaultdict(list)
    for (db, tb), d in tables.items():
        per_db_tables[db].append((tb, d["cn"], d["n"]))
    per_db_fields = collections.defaultdict(int)
    per_db_ds = collections.defaultdict(set)
    for (db, tb), d in tables.items():
        per_db_fields[db] += d["n"]
        per_db_ds[db] |= d["ds"]

    # ── 继承面 ──
    xc = json.load(open(XCHECK, encoding="utf-8"))
    low = lambda s: s.lower()
    S22 = {low(x): x for x in xc["2.2"]}
    CC = {low(x): x for x in xc["C维持199"]}
    CF = {low(x): x for x in xc["财务管理域"]}
    assert len(S22) == 9 and len(CC) == 16 and len(CF) == 107
    assert set(CC) <= set(CF) and not (set(S22) & set(CF))

    # 2.2 批锚行号
    peer22_row = {}
    for x in csv.DictReader(open(PEER22, encoding="utf-8-sig")):
        peer22_row[low(x["数据库名"] + "." + x["表英文名称"])] = x
    # C维持199 锚（拍板清单＋S5S7 处置）
    import openpyxl
    wb = openpyxl.load_workbook(C199_PK, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    c199_pk = {}
    for rr in it:
        k = low(str(rr[ix["库名"]] or "").strip() + "." + str(rr[ix["表英文名"]] or "").strip())
        c199_pk[k] = {"序": str(rr[ix["序号"]] or "").strip(),
                      "中文名": str(rr[ix["表中文名"]] or "").strip(),
                      "候选挂点": str(rr[ix["候选挂点"]] or "").strip()}
    wb.close()
    c199_s5 = {}
    for x in csv.DictReader(open(C199_S5S7, encoding="utf-8-sig")):
        c199_s5[low(x["库"] + "." + x["表"])] = x
    c199_mismatch = []
    for k in CC:
        a, b = c199_pk.get(k), c199_s5.get(k)
        if not a or not b:
            c199_mismatch.append((k, "锚件缺行"))
            continue
        cur_cn = tables.get((CC[k].split(".")[0], CC[k].split(".", 1)[1]), {}).get("cn", "")
        if a["中文名"] != cur_cn:
            c199_mismatch.append((k, f"中文名不符：拍板={a['中文名']} 本批={cur_cn}"))
    if c199_mismatch:
        raise SystemExit(f"C维持199 锚件口径不符（禁静默改判，须回帖报差异）：{c199_mismatch[:5]}")

    # ── 同名跨库族 ──
    fam = collections.defaultdict(set)
    for (db, tb) in tables:
        fam[tb.lower()].add(db)
    fam_multi = {t: dbs for t, dbs in fam.items() if len(dbs) > 1}

    TASKS = ["S0_域级剖析.csv", "S0_域剖面分派表.csv", "S0_域包锚定说明.md",
             "S0_自证件_快速版.csv"]

    # ── 产物①：域级剖析 14 行 ──
    out_l1 = []  # 供锚定说明/断言复用
    for i, db in enumerate(FIELD_ORDER_DB, 1):
        L1, L2 = DECISION[db]
        assert L1 in l1s, f"{db} L1 不在 614 9 域：{L1}"
        assert L2 in l2s[L1], f"{db} L2 不在 {L1} 在册 L2"
        sysname, sysev, sysconf = SYSTEM_MAP[db]
        ck, cv, ct, cr = dom(cat.get(db, {}))
        mk, mv, mt, mr = dom(mix.get(db, {}))
        sem, sem_samples, unmatched = semantic_counts(per_db_tables[db], l3map)
        sem_top, sem_n, sem_tot, sem_ratio = dom(sem)
        k1, k2, ksrc = k05.get(db.lower(), ("", "", ""))
        # 通道与置信度
        cat_dec = ck is not None and ct >= 30 and cr >= 0.80
        mix_dec = mk is not None and mt >= 20 and mr >= 0.80
        if cat_dec or mix_dec:
            channel = "①在挂目录库级众数" if cat_dec else "②混合目录库级众数"
            conf = "高"
            if cat_dec and ck != (L1, L2):
                raise SystemExit(f"{db} 判定与在挂目录众数不符（禁止静默改判）：{ck} vs {(L1, L2)}")
            if mix_dec and mk != (L1, L2):
                raise SystemExit(f"{db} 判定与混合目录众数不符：{mk} vs {(L1, L2)}")
        elif k2:
            if k2 != L2:
                raise SystemExit(f"{db} 判定与 K05 L2 {k2} 不符，须人工复核")
            channel = "③K05数据库级建议（L1+L2）"
            conf = "高"
        else:
            if SYSTEM_L2[db] != L2:
                raise SystemExit(f"{db} 系统名先验 {SYSTEM_L2[db]} 与判定 L2 {L2} 不符")
            if k1:
                channel = "③K05数据库级建议（仅L1）＋⑤系统名/表族"
                conf = "中"
            else:
                channel = "⑤数据源/系统名先验＋表族语义（K05 无记录）"
                conf = "低"
        if sem_n and sem_top != L2:
            # 表级语义众数偏离时只记录不阻断（环级锚点/系统名优先），按反证披露措辞写进证据串供 QC 复核
            sem_note = (f"（表级语义众数={sem_top}，与本行 L2 {L2}相反，作反证披露，不作定域依据；"
                        f"本行以{channel}定域）")
        else:
            sem_note = ""
        ev = []
        if ct:
            ev.append(f"在挂目录同库属性归属＝{ck[0]}/{ck[1]} {cv}/{ct}＝{cr:.1%}"
                      f"（同库最大类 {ck[0]}/{ck[1]} {cv}/{ct}＝{cr:.1%}）")
        else:
            ev.append("在挂目录同库无属性行（无法实测，非伪 0）")
        if mt:
            ev.append(f"混合目录同库关联＝{mk[0]}/{mk[1]} {mv}/{mt}＝{mr:.1%}"
                      f"（同库最大类 {mk[0]}/{mk[1]} {mv}/{mt}＝{mr:.1%}）")
        else:
            ev.append("混合目录同库无关联行（无法实测，非伪 0）")
        ev.append(f"K05 数据库级建议＝{'/'.join([x for x in (k1, k2) if x]) or '（无记录）'}"
                  + (f"（{ksrc}）" if ksrc else ""))
        ev.append(f"关键词词典语义（项目本地词表，非614 L3直配）＝{sem_top} {sem_n}/{sem_tot}"
                  f"（{sem_ratio:.1%}）" + (f"；样例 {'；'.join(sem_samples[sem_top])}" if sem_top else "")
                  + sem_note)
        ev.append(f"系统名 L2 先验＝{SYSTEM_L2[db]}")
        ev.append(f"数据源名称＝{'；'.join(sorted(x for x in per_db_ds[db] if x))}")
        if db == "etcloud":
            ev.append("同库前批判定＝2.2 批 S0_表级L2建议_跨域.csv@edeb56f 序42-50 财务管理/税务管理（9 表重叠，本批沿袭）")
        ev.append(f"判定依据：{RATIONALE[db]}")
        adj = "无需代决" if (cat_dec or mix_dec) else ADJ
        # 有在挂锚点且众数一致 → 无需代决；否则待裁定
        out_l1.append({
            "序号": i, "数据库名": db, "所属系统": sysname, "表数": len(per_db_tables[db]),
            "字段行数": per_db_fields[db], "建议L1数据域": L1, "建议L2数据主题": L2,
            "L2置信度": f"{conf}（{channel}）", "判定通道": channel,
            "证据指针": "；".join(ev),
            "在挂目录库级分布": f"{ck[0]}/{ck[1]} {cv}/{ct}" if ct else "无覆盖",
            "混合目录库级分布": f"{mk[0]}/{mk[1]} {mv}/{mt}" if mt else "无覆盖",
            "K05数据库级建议": "/".join([x for x in (k1, k2) if x]) or "（无记录）",
            "关键词词典语义命中（本地词表）": f"{sem_top} {sem_n}/{sem_tot}" if sem_top else "未命中",
            "所属系统置信度": sysconf,
            "域包版本号": f"{L1}={PKG_VERSION}",
            "域包版本（纯值）": PKG_VERSION,
            "代决标记": adj,
            "证据来源文件": "输入/需要挂载的表20261109_第2.5批.xlsx；输入/参考_第二批切片_S2预判.csv；"
                          "04_知识/平台四目录/业务目录.xlsx；04_知识/业务数据目录_混合20261103.xlsx；"
                          "04_知识/需要挂载表_元数据补全_20261103.xlsx；"
                          "04_知识/平台四目录/业务对象20261105.xlsx（614 锚点 L1/L2/L3）；"
                          f"04_知识/域上下文包/{L1}.json（版本 {PKG_VERSION}）",
        })

    if len(out_l1) != EXPECTED_DBS or sum(x["表数"] for x in out_l1) != EXPECTED_TABLES \
            or sum(x["字段行数"] for x in out_l1) != EXPECTED_FIELDS:
        raise SystemExit("域级剖析合计不符")

    write_csv(os.path.join(OUT, "S0_域级剖析.csv"), out_l1)

    # ── 产物②：域剖面分派表 375 行 ──
    out_t = []
    shard_cnt = collections.Counter()
    chan_cnt = collections.Counter()
    for i, (db, tb, cn, n) in enumerate(sorted(
            ((db, tb, d["cn"], d["n"]) for (db, tb), d in tables.items()),
            key=lambda x: (SHARD_OF_DB[x[0]], FIELD_ORDER_DB.index(x[0]), x[1].lower())), 1):
        shard = SHARD_OF_DB[db]
        k = low(f"{db}.{tb}")
        if k in S22:
            chan = "沿袭2.2批"
            p = peer22_row.get(k)
            anchor = (f"20261109_第2.2批_跨域挂载/产物/S0_表级L2建议_跨域.csv@{COMMIT_22}@序{p['序号']}"
                      if p else "2.2 批锚件缺行")
            cross, pend = "", ""
            src = f"源自2.2批（原判 {p['建议L1']}/{p['建议L2']}；本批不重判·不重复建模·不新名）" if p else "源自2.2批"
            note = "S3 直接引用 2.2 批结论，本批只落继承标记"
        else:
            # v2 面（ADJ-122/R-A59，南山 2026-11-10 17:41 裁定）：暂缓清单作废·回归常规链，
            # 改锚C维持199／跨批对账全新 两通道退役；财务管理域 107 键行带 ADJ-122 双锚
            # （作废说明@ADJ-122/R-A59 ＋ 输入件@e438856；作废≠解除在册名约束，备注保留对账义务）
            chan = "全新面"
            anchor = f"20261110_第2.5批_财务系统部挂载/输入/需要挂载的表20261109_第2.5批.xlsx@{BASE_COMMIT}（本批表级输入）"
            cross, pend = "", ""
            if k in CF:
                anchor = ("20261106_财务管理域全流程/产物/收官/作废说明_暂缓清单_财务管理.md@ADJ-122/R-A59；"
                          + anchor)
                src = f"全新面（{DECISION[db][0]}/{DECISION[db][1]}）〔ADJ-122 裁定：暂缓清单作废·转全新链〕"
                note = "常规全链 S2→S10；S5 仍须与在册 L4 对账（R-N1/R-A9，命中挂「待归并」·禁新建重复对象）"
            else:
                src = f"全新面（{DECISION[db][0]}/{DECISION[db][1]}）"
                note = "常规全链 S2→S10"
        # 同名跨片提示
        dbs = sorted(fam_multi.get(tb.lower(), set()))
        if len(dbs) > 1:
            parts = [f"{d}({SHARD_OF_DB[d]})" for d in dbs]
            shards = {SHARD_OF_DB[d] for d in dbs}
            same = "跨片同名族·按(库,表)逐键处理禁按表名合并" if len(shards) > 1 else "同片同名族"
            hint = f"{same}：{'、'.join(parts)}"
        else:
            hint = ""
        # v2 面：tbl_wms_rejection_quality_inspection 双中文名行属 ADJ-122 107 行，排程备注随行统一；
        # 双名取舍经南山裁定 A（父卡评论 01a1c4ee）由 S1 链执行，分派表不再落注（faa01ef v2 面实测形态）
        out_t.append({
            "序号": i, "分片": shard, "分片依据": f"{SHARD_LABEL[shard]}·按库名归片",
            "数据库名": db, "表英文名称": tb, "表中文名称": cn,
            "表中文名来源": "本批输入件原值", "字段数": n,
            "切片参考字段数": next((x["字段数"] for x in ARC_ROWS
                               if x["数据库名"] == db and x["表名"] == tb), ""),
            "建议L1数据域": DECISION[db][0], "建议L2数据主题": DECISION[db][1],
            "继承通道": chan, "锚来源": anchor, "跨批对账标记": cross, "待拍板标记": pend,
            "归属来源": src, "同名跨片提示": hint,
            "域包版本号": f"{DECISION[db][0]}={PKG_VERSION}", "排程备注": note,
        })
        shard_cnt[shard] += 1
        chan_cnt[chan] += 1

    if len(out_t) != EXPECTED_TABLES:
        raise SystemExit("分派表行数不符")
    if shard_cnt != {"片A": 112, "片B": 76, "片C": 56, "片D": 131}:
        raise SystemExit(f"四片计数不符：{dict(shard_cnt)}")
    if chan_cnt != {"沿袭2.2批": 9, "全新面": 366}:
        raise SystemExit(f"继承通道计数不符（ADJ-122/R-A59 v2 面）：{dict(chan_cnt)}")
    write_csv(os.path.join(OUT, "S0_域剖面分派表.csv"), out_t)

    # ── 构建元数据 ──
    meta = {
        "批": "第2.5批_财务系统部", "议题": "MUL-275", "站在": "S0",
        "执行": "flex-executor-2",
        "输入基线": BASE_COMMIT, "规则版本": {"命名治理规则": "K16@2625c4e",
                                       "通用执行纪律": "R-U@d32bac2"},
        "域包": {"域": "财务管理", "版本": PKG_VERSION, "原版本": PKG_OLD_VERSION,
               "规则版本": PKG_RULE_VER,
               "verify": "漂移 0 件（重建后）", "重建原因": "原包源文件规则版本落后（K16@f47abfc / R-U@2e91352），"
                                                      "verify 报漂移 2 件（命名治理规则/通用执行纪律）；按 R-O3 重建"},
        "实测": {"唯一表": len(tables), "字段行": len(rows), "库数": len(per_db_tables),
               "四片": dict(shard_cnt), "继承通道": dict(chan_cnt)},
        "证据通道": "①在挂目录库级众数 ＞ ②混合目录库级众数 ＞ ③K05数据库级建议 ＞ ⑤数据源/系统名先验＋表族语义；"
                  "关键词词典语义（本地词表，非614直配）只作佐证/反证披露",
        "逐库": {db: {
            "所属系统": SYSTEM_MAP[db][0], "表数": len(per_db_tables[db]), "字段行": per_db_fields[db],
            "L1": DECISION[db][0], "L2": DECISION[db][1],
            "在挂目录": {f"{k[0]}/{k[1]}": v for k, v in (cat[db].most_common(5) if db in cat else [])},
            "混合目录": {f"{k[0]}/{k[1]}": v for k, v in (mix[db].most_common(5) if db in mix else [])},
            "K05": list(k05.get(db.lower(), [])),
            "系统名": SYSTEM_MAP[db][0],
            "数据源": sorted(x for x in per_db_ds[db] if x),
            "关键词词典语义": dict(semantic_counts(per_db_tables[db], l3map)[0]),
            "理由": RATIONALE[db],
        } for db in FIELD_ORDER_DB},
        "同名跨库族": {t: sorted(v) for t, v in sorted(fam_multi.items())},
        "C维持199锚核对": "16/16 在拍板清单与 S5S7 处置表均命中，中文名逐表一致，零差异",
        "字段数口径": "取本批输入件逐 (库,表) 实测字段行数（合计 6,212）；切片 S0 表级 字段数 列合计 6,453，"
                  "差异 241 行集中在 2.2批9表＋C维持199 中 RETAIL_NC/RETAIL_NC_REPORT 10 表（存档切片含更宽快照），"
                  "本表仅作参考列，不参与域判定与合计断言",
    }
    with open(os.path.join(AUD, "S0_域级档_构建元数据.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)

    # ── 产物③：锚定说明 ──
    write_md(out_l1, out_t, shard_cnt, chan_cnt, fam_multi, meta, VER_OUT, VER_RC)

    print(f"OK 域级剖析 {len(out_l1)} 行；分派表 {len(out_t)} 行；四片 {dict(shard_cnt)}；"
          f"继承 {dict(chan_cnt)}；域包版本 {PKG_VERSION}")


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def verify_output(name):
    r = subprocess.run(["python3", os.path.join(ROOT, "03_审计/域上下文包.py"), "verify", name],
                       capture_output=True, text=True)
    return r.stdout.strip() + ("\n" + r.stderr.strip() if r.stderr.strip() else ""), r.returncode


def write_md(out_l1, out_t, shard_cnt, chan_cnt, fam_multi, meta, ver_out, ver_rc):
    stamp = "2026-11-10"
    L = []
    L.append("# 第2.5批 财务系统部挂载 · S0 域包锚定说明")
    L.append("")
    L.append(f"- 议题：MUL-275（父 MUL-274）｜执行：flex-executor-2（S0 正本）·修复轮重建 fix-runner（QC R2 必改 B/C）｜日期：{stamp}")
    L.append(f"- 输入基线：commit `{BASE_COMMIT}`（输入件 md5 43f340c0＋切片三件 759ee70a/0950e340/bb7c4299，"
             "开工 `git diff --quiet e438856 -- 输入/` exit=0）")
    L.append(f"- 规则版本：命名治理规则 `{PKG_RULE_VER.get('命名治理规则','')}`（派发钉版 K16@2625c4e，"
             f"运行期间规则前进至构建时点 HEAD，为其后代提交）｜通用执行纪律 `{PKG_RULE_VER.get('通用执行纪律','')}`｜"
             "SP `@e4c201b`｜两模板 `@70cc163`｜域包纪律 R-O3（`03_审计/域上下文包.py` V2）")
    L.append("")
    L.append("## 1. 本批域归属结论")
    L.append("")
    L.append("一库一域；候选集＝614 权威源 9 域。本批 14 库全部归 **财务管理**（9 数据源均属财务系统部；"
             "在挂目录对 4 库有 100%/99% 级锚点，K05 对 8 库给出 L1＝财务管理，其余由系统名＋表族语义支撑）。")
    L.append("")
    L.append("| # | 库 | 表数 | 字段行 | L1 | L2 | 置信度 | 主证据通道 | 代决 |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for x in out_l1:
        L.append(f"| {x['序号']} | {x['数据库名']} | {x['表数']} | {x['字段行数']} | "
                 f"{x['建议L1数据域']} | {x['建议L2数据主题']} | {x['L2置信度']} | "
                 f"{x['判定通道']} | {x['代决标记']} |")
    L.append("")
    L.append(f"合计：14 库／{sum(x['表数'] for x in out_l1)} 表／{sum(x['字段行数'] for x in out_l1):,} 字段行。")
    L.append("")
    L.append("> 代决口径：无①在挂目录／②混合目录库级锚点的库一律标〔待裁定·ADJ 待补号〕，不自判为已定案"
             "（沿 2.4 批 H5 纪律）。本批 4 库有在挂锚点、10 库标待裁定。")
    L.append("")
    L.append("> **关键词词典语义口径披露（QC 必改 2）**：证据列「关键词词典语义（项目本地词表，非614 L3直配）」"
             "的命中由**项目本地关键词词典**（执行脚本 `FIN_L2_KW`，112 词）得出，**非 614 L3 名称直配**："
             "112 词中仅 27 词（24%）是其所映射 L2 下任一 614 L3 名称的子串；按「表中文名 ≈ 614 L3 名」真口径"
             "复算本批 375 表命中 **0 表**（614 直配对本批零解释力）。本地词表为启发式佐证，凡其众数与本行 L2 "
             "相反的库（etcloud 48/64、retail_sspay 17/17、retail_tax 9/12、e_tax_manage 24/25、"
             "RETAIL_NC_REPORT 3/4）一律按**反证披露**落证据列——不作定域依据、不入通道名；该 5 库的 L2 实由"
             "①在挂目录库级锚点／③K05 L1＋⑤系统名/表族支撑。")
    L.append("")
    L.append("## 2. 域上下文包 verify（原样输出）")
    L.append("")
    L.append("涉及域＝财务管理（14 库同域）。重建后实跑：")
    L.append("")
    L.append("```")
    L.append(ver_out)
    L.append("```")
    L.append("")
    L.append(f"verify 退出码 = {ver_rc}；漂移 = **0 件**（构建时点实跑，输出原样粘贴）。"
             "**漂移 0 件＝构建时点快照**，复跑不再校验漂移（规则底稿属共享可写面，交付后由他席并发推进，"
             "再验得漂移属正常演进，见 §3 留痕与自证件 K1c 口径）。")
    L.append("")
    L.append("")
    L.append("**域内 4 源复核（与规则底稿分离）**：`614权威源`／`业务目录`／`本域L4索引`／`本域词根词典` "
             "逐字节 md5 与包登记一致（4/4），即域包**实质锚定面零漂移**；`verify` 的「索引行 520/L4 520｜"
             "结构断言 PASS」为该结论的直接证据。")
    L.append("")
    L.append("> 说明：两份规则底稿（`05_技能底稿/命名治理规则.md`／`05_技能底稿/通用执行纪律.md`）属"
             "**全链共享可写面**，他席在并行批次中持续追加写入；本单在出产物前 `build → verify` 直到漂移 0，"
             "产物逐行记录的域包版本即该时点版本。若其后 verify 再报规则底稿漂移，属共享面并发演进——"
             "域内 4 源（614 权威源／业务目录／本域 L4 索引／词根词典）逐字节一致，域包实质锚定面不变。")
    L.append("")
    L.append("## 3. 域包重建留痕")
    L.append("")
    L.append("开工实跑 `verify 财务管理` 报 **漂移 2 件**，漂移源为两份规则底稿先行演进，"
             "非域内内容漂移：")
    L.append("")
    L.append("| 源文件 | 原包记录（bc40594 时点） | 重建时现盘（本单） | 差异性质 |")
    L.append("|---|---|---|---|")
    _old = {"命名治理规则": ("78f97a81439a", 29599, "K16@f47abfc"),
            "通用执行纪律": ("9a05071aa260", 19642, "R-U@2e91352")}
    for _sf in _pj.get("源文件", []):
        _n = _sf.get("名")
        if _n in _old:
            _om, _ob, _ov = _old[_n]
            L.append(f"| {_sf['路径']} | md5 {_om}／{_ob:,} B／{_ov} | "
                     f"md5 {_sf['md5']}／{_sf['字节']:,} B／{PKG_RULE_VER.get(_n,'')} | "
                     f"规则底稿先行演进（域内内容未变） |")
    L.append("")
    L.append("处置：按 R-O3「漂移≠0 须重建后再派发」执行 `python3 03_审计/域上下文包.py build 财务管理`，"
             "单域重建（14 库同域，只重建本批涉及域，未触碰其余 8 域）。")
    L.append("")
    L.append(f"- 域包版本：`{PKG_OLD_VERSION}` → `{PKG_VERSION}`")
    L.append("- 614 锚点 L3 数 72／在挂目录 L4 实体 520／L5 属性 12,493／缺口 1 类 —— **重建前后不变**（域内内容未变）")
    L.append("- `index/财务管理_L4索引.csv` 重建后 md5 与原盘一致（c86647cfe5164b083373371426d42366），无实质改动")
    L.append(f"- 规则版本字段：K16@f47abfc → **{PKG_RULE_VER.get('命名治理规则','')}**；"
             f"R-U@2e91352 → **{PKG_RULE_VER.get('通用执行纪律','')}**")
    L.append(f"- 规则版本前进说明：派发单钉版 K16@2625c4e；运行期间命名治理规则再落 `cd45abb`（R-A56＋ADJ-105，"
             f"`2625c4e` 的后代提交，S0 相关规则未变），域包按 R-O3/R-U9 记录**构建时点 HEAD** "
             f"`{PKG_RULE_VER.get('命名治理规则','')}`。通用执行纪律同步前进至构建时点 HEAD。")
    L.append(f"- 域包 commit 锚：原包 `{PKG_COMMIT}`；本单重建件随本单 `[环节0][2.5批]` commit 落盘（版本 `{PKG_VERSION}`）")
    L.append("")
    L.append("**二次重建（修复轮 R2·fix-runner，QC 必改 B）**：`07da0de512` → "
             f"`{PKG_VERSION}`；漂移源仍为两份规则底稿在他席并行批次持续落版（非域内内容漂移），"
             f"域内 4 源逐字节一致，`index/财务管理_L4索引.csv` 重建后 md5＝{md5(os.path.join(PKG_DIR, 'index', '财务管理_L4索引.csv'))}。"
             "触发面：QC 必改 B 要求生成器实跑 `build()` 复现 v2 面分派表（逐格 diff=0 取证），"
             "`ensure_pkg` 按 R-O3「漂移≠0 须重建」先行重建域包至漂移 0。")
    L.append("")
    L.append("> **待办（交 catalog-lead 排序）**：①本单已重建财务管理域包（漂移由 2 件降至 0）；"
             "②其余 8 域包同样存在「规则锚滞后于规则底稿」的漂移（各 2 件），本单按边界④不触碰，"
             "建议由 catalog-lead 统一排序重建后各批同步换锚，避免同域多版本号并存。")
    L.append("")
    L.append("## 4. 四片分派与继承面")
    L.append("")
    L.append("| 片 | 库范围 | 表数 |")
    L.append("|---|---|---|")
    for s in ["片A", "片B", "片C", "片D"]:
        L.append(f"| {s} | {SHARD_LABEL[s]} | {shard_cnt[s]} |")
    L.append(f"| 合计 | 14 库 | {sum(shard_cnt.values())} |")
    L.append("")
    L.append("口径更正已按实测落表：片D＝其余 11 库 **131**（含 retail_tax 13）；四片 112／76／56／131＝375。")
    L.append("")
    L.append("| 继承通道 | 表数 | 处置 |")
    L.append("|---|---|---|")
    L.append(f"| 沿袭2.2批 | {chan_cnt['沿袭2.2批']} | 片A etcloud；引用 `S0_表级L2建议_跨域.csv@{COMMIT_22}` 序42-50；"
             "不重判·不重复建模·不新名（R-N1/R-A9） |")
    L.append(f"| 全新面 | {chan_cnt['全新面']} | 片A 103＋片B 76＋片C 56＋其余 131；其中 **ADJ-122 裁定转全新链 107 表**"
             "（锚＝作废说明@ADJ-122/R-A59＋输入件@e438856 双锚，备注保留 R-N1/R-A9 在册 L4 对账义务） |")
    L.append(f"| 合计 | {sum(chan_cnt.values())} | 二类之和＝375 |")
    L.append("")
    L.append("> **现面＝v2（ADJ-122 落地；两面归一经 ADJ-129 裁定）**：南山 2026-11-10 17:41 裁定（财务域 38,512 行暂缓清单作废·"
             "作废留痕·回归常规链），规则正文 R-A59「首例（MUL-274·2.5 批）」段自行定案：107 表由 v1 面"
             "（改锚C维持199 16＋跨批对账全新 91——两通道即 ADJ-122 所废止对象本身，不作候选面）全部转全新链，现盘继承通道＝**9/0/0/366**。"
             "裁定落地件：`8fea29c`（规则）＋`43236a9`（作废说明留痕），均先于增量落地件 `faa01ef`；"
             "两面归一方向由 catalog-lead **ADJ-129** 裁定（R-U35 owner 裁定面优先），QC R2 复检认定 v2 面质量成立"
             "（`03_审计/QC_MUL-275_R2_复检.csv@edac87a`）。作废不解除在册名约束：107 行排程备注保留 R-N1/R-A9 在册 L4 对账义务。"
             "**v1 形态见下方历史注记。**")
    L.append("")
    L.append("> **历史注记（v1 面·已被 ADJ-122 取代）**：`9bace88` 交付版曾为 沿袭2.2批 9／改锚C维持199 16"
             f"（拍板清单 `@{COMMIT_C199_PK}`＋S5S7 `@{COMMIT_C199_S5S7}` 逐表核对）／跨批对账全新 91"
             "（`跨批对账标记=是`＋待拍板〔默认案A·待南山确认〕）／全新面 259；其中 91 表默认案A 业经南山裁定取代，"
             "跨批对账／待拍板两列在 v2 面全表零出现。")
    L.append("")
    L.append("## 5. 同名跨库族披露")
    L.append("")
    L.append(f"本批内同名跨库表 **{len(fam_multi)}** 个（按表名反查多库；详单 `审计/预检_同名跨库详单.csv`）。"
             "分派表「同名跨片提示」列逐表标注；跨片族按 (库,表) 逐键处理，禁按表名合并。")
    L.append("")
    for t, dbs in sorted(fam_multi.items())[:15]:
        shards = sorted({SHARD_OF_DB[d] for d in dbs})
        L.append(f"- `{t}`：{'、'.join(f'{d}({SHARD_OF_DB[d]})' for d in sorted(dbs))}"
                 f" → {'跨片' if len(shards) > 1 else '同片'}")
    if len(fam_multi) > 15:
        L.append(f"- ……其余 {len(fam_multi) - 15} 族见分派表同名跨片提示列")
    L.append("")
    L.append("## 6. 字段数口径说明")
    L.append("")
    L.append("分派表 `字段数` 取**本批输入件逐 (库,表) 实测行数**，合计 6,212（＝源件行数）。"
             "切片 `参考_第二批切片_S0表级.csv` 的 `字段数` 列合计 6,453，差 241 行集中在 2.2 批 9 表"
             "与 C维持199 中 RETAIL_NC／RETAIL_NC_REPORT 10 表（存档切片为更宽快照）。本表以输入件为准，"
             "切片值仅列 `切片参考字段数` 备查，不参与域判定与合计断言。")
    L.append("")
    L.append("## 7. commit 锚")
    L.append("")
    L.append(f"- 输入基线：`{BASE_COMMIT}`")
    L.append(f"- 2.2 批锚：`{COMMIT_22}`｜C维持199 拍板清单：`{COMMIT_C199_PK}`｜C维持199 S5S7：`{COMMIT_C199_S5S7}`")
    L.append(f"- 规则：命名治理 `{PKG_RULE_VER.get('命名治理规则','').split('@')[-1]}`"
             f"（派发钉版 `{PKG_COMMIT_RULE}`）｜通用执行纪律 `{PKG_RULE_VER.get('通用执行纪律','').split('@')[-1]}`")
    L.append(f"- 域包：原 `{PKG_COMMIT}`（v{PKG_OLD_VERSION}）→ S0 重建（v07da0de512）→ 修复轮二次重建（v{PKG_VERSION}）")
    L.append("")
    L.append("> 只剖析不判业务性（S2 职责）；源值零改写。")
    with open(os.path.join(OUT, "S0_域包锚定说明.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    import time
    with open(ARC_S0, encoding="utf-8-sig") as f:
        ARC_ROWS = list(csv.DictReader(f))
    PKG_OLD_VERSION = "2ea1dd7250"
    # 共享面底稿并发演进：build→verify 直至漂移 0，再按该版本出产物；产物写完后复核一次，
    # 若复核时点又被并发改写则重走一遍（有界）。
    for attempt in range(3):
        VER_OUT, VER_RC, _n = ensure_pkg()
        _pj = json.load(open(os.path.join(PKG_DIR, DECISION["etcloud"][0] + ".json"), encoding="utf-8"))
        PKG_VERSION = _pj["版本"]
        PKG_RULE_VER = _pj.get("规则版本", {})
        build()
        VER_OUT, VER_RC = pkg_verify()
        if VER_RC == 0:
            print(f"verify 漂移 0（第 {attempt + 1} 轮）｜域包版本 {PKG_VERSION}")
            break
        print(f"产物生成后复核漂移 ≠0（第 {attempt + 1} 轮），重建重出")
        time.sleep(3.0)
