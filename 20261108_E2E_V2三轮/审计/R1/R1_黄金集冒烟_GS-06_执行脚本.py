# -*- coding: utf-8 -*-
"""
环节3-4 表画像（零售试点）生成脚本 —— GS-06 黄金集冒烟复跑副本
唯一改动：OUT_CSV 重定向到 审计/R1/（不覆盖已 PASS 的零售产物，守 E11）
输入：02_产物/环节2_注释补全_零售.csv（165字段行 × 12源登记）
基准：04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx（591表×10列，质检PASS）
产物：02_产物/环节3-4_表画像_零售.csv（7物理表 × 10列）
口径：table-profile skill §1-§8；物理表=表名+数据库名，同构双源镜像去重（陷阱7），
     跨库同构副本各库各画像（口径8）；基线已覆盖表逐单元格程序化誊抄（零誊写风险），
     唯一改写点=WMS_GZCIQ_SyncPaybill.表的作用（基线陈述"无订单关联字段"与字段清单矛盾，留痕上报）。
"""
import csv
import sys
from collections import OrderedDict, defaultdict

import openpyxl

REPO = "/home/knodo/catalog-workspace"
IN_CSV = f"{REPO}/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv"
BASE_XLSX = f"{REPO}/04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx"
OUT_CSV = f"{REPO}/20261108_E2E_V2三轮/审计/R1/R1_黄金集冒烟_GS-06_产物.csv"

COLS = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
        "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称"]

SUBJECTS = {"系统管理员", "系统开发人员", "系统自动", "智能体agent"}
WHITELIST31 = {
    "商品管理员", "补货专员", "电商运营专员", "营销运营专员", "仓管员", "调货专员",
    "联盟运营专员", "报关专员", "商品企划专员", "内容运营专员", "核价专员", "品牌管理员",
    "商品数据管理员", "库存管理员", "库管员", "财务专员", "售后客服", "物流专员",
    "会员运营专员", "商家运营专员", "数据分析专员", "品类运营专员", "质检专员",
    "采购专员", "库存分析专员", "结算专员", "订单管理员", "店铺店长", "销售分析专员",
    "培训管理员", "商品主管",
}

# 双源镜像去重后的代表源（对齐基线先例：Honghu 143表取 _49；promotion_db 47表取 _10_10_14_200_3306）
REPRESENTATIVE_SRC = {
    ("Import_Trade_List", "Honghu"): "dct_电商系统部_10_242_1_49_p1433_honghu",
    ("WMS_GZCIQ_SyncPaybill", "Honghu"): "dct_电商系统部_10_242_1_49_p1433_honghu",
    ("tbl_cms_price_interval", "promotion_db"): "dct_电商系统部_10_10_14_200_3306",
    ("tbl_cms_channel", "promotion_db"): "dct_电商系统部_10_10_14_200_3306",
    ("tbl_systemmgt_user", "promotion_db"): "dct_电商系统部_10_10_14_200_3306",
    ("tbl_systemmgt_user", "yitian_b2c_db"): "dct_电商系统部_mysql_优购网_p3306_src",
    ("tbl_business_evaluation", "yitian_b2c_db"): "dct_电商系统部_mysql_优购网_p3306_src",
}

# 唯一基线改写点：WMS_GZCIQ_SyncPaybill 表的作用（基线称"无订单关联字段"，字段清单含
# CkNo仓库编号/SsoId销售出库单主表标识/BillNo出入库单编号/OrderId销售订单编号/Pay_OrderNo支付订单号）
WMS_ROLE_OVERRIDE = ("存储支付单向广州检验检疫申报的回执流水，含关联的仓库、出入库单、销售订单"
                     "与支付订单编号、报文类型、申报状态及收发时间")

# 基线未覆盖的 2 张新表（逐字段形态判定，证据见审计说明 §3）
NEW_TABLES = {
    ("tbl_cms_price_interval", "promotion_db"): {
        # 字段：id/channel_id外部渠道ID/price_interval_desc价格区间描述/start_price起始价格/end_price结束价格
        # 口径1右栏：频道页价格筛选段位=纯版式/筛选结构，非投放内容；全族对齐 tbl_cms_search_filter*/navigation/site=非业务
        "所属系统的功能模块": "CMS栏目导航",
        "所属BI业务项": "无（技术实现表）",
        "表的作用": "存储栏目频道价格筛选区间的描述与起止价格，按外部渠道挂接",
        "一句话业务场景": "系统管理员在配置栏目频道价格筛选时维护价格区间的描述与起止价格，用于频道页按价格段筛选展示商品",
        "是否非业务表": "是",
    },
    ("tbl_business_evaluation", "yitian_b2c_db"): {
        # 字段：penalty_reason处罚原因/penalty_rules处罚规则/penalty_date处罚日期/penalty_measure处罚措施/
        # penalty_possessed(待人工)/number_id(待人工)/shop_id店铺id/credit_rating信用评级/del_flag/split_flag是否可拆单
        # 含业务度量（处罚记录+信用评级+店铺主体）→ 业务表
        "所属系统的功能模块": "商家管理-考核与信用",
        "所属BI业务项": "商家处罚与信用评级信息",
        "表的作用": "存储商城商家的处罚记录与信用评级，含处罚原因、规则、日期、措施，按店铺关联并带可拆单等经营属性",
        "一句话业务场景": "商家运营专员在开展商家考核时记录商家的处罚原因、处罚规则、处罚措施与信用评级，用于商家信用与经营行为的考核管控",
        "是否非业务表": "否",
    },
}

OVERRIDES = {("WMS_GZCIQ_SyncPaybill", "Honghu"): {"表的作用": WMS_ROLE_OVERRIDE}}


def load_input():
    with open(IN_CSV, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_baseline():
    wb = openpyxl.load_workbook(BASE_XLSX, read_only=True)
    ws = wb["表画像591"]
    rows = list(ws.iter_rows(values_only=True))
    header = list(rows[0])
    assert header == COLS, f"基线表头与十列定义不一致: {header}"
    return {tuple(r[:1] + r[8:9]): dict(zip(COLS, r)) for r in rows[1:]}, \
           [dict(zip(COLS, r)) for r in rows[1:]]


def main():
    in_rows = load_input()
    base_map, base_rows = load_baseline()

    # ---- 证据A6/A7：双源镜像同构 + 跨库副本形态（陷阱7/9 防御，先证后并）----
    by_reg = defaultdict(list)   # (表名,库,源) -> 字段行
    for r in in_rows:
        by_reg[(r["表名"], r["数据库名"], r["数据源名称"])].append(r)
    phys_regs = defaultdict(set)  # (表名,库) -> {源}
    for (t, db, s) in by_reg:
        phys_regs[(t, db)].add(s)
    sig = {k: [(r["字段英文名"], r["字段中名"]) for r in v] for k, v in by_reg.items()}
    for (t, db), srcs in phys_regs.items():
        pairs = sorted(srcs)
        for i in range(len(pairs)):
            for j in range(i + 1, len(pairs)):
                a, b = sig[(t, db, pairs[i])], sig[(t, db, pairs[j])]
                assert a == b, f"同库双源字段集分叉，禁止盲并: {t}@{db} {pairs[i]} vs {pairs[j]}"
    cross = sig[("tbl_systemmgt_user", "promotion_db", "dct_电商系统部_10_10_14_200_3306")]
    cross2 = sig[("tbl_systemmgt_user", "yitian_b2c_db", "dct_电商系统部_mysql_优购网_p3306_src")]
    assert [x[0] for x in cross] == [x[0] for x in cross2], "跨库同表字段英文名集分叉，需改按分叉处理"
    # 中文名差异仅允许 category_ascription（乱码形态两库互证，环节2审计§4.1）
    cn_diff = {k for k, _ in cross if dict(cross)[k] != dict(cross2).get(k)}
    assert cn_diff <= {"category_ascription"}, f"跨库中文名差异超出预期: {cn_diff}"

    # ---- 证据A8：源→所属系统 唯一性解析（§6.2 数据源名称权威）----
    # 仅对批次涉及的 3 个源断言唯一（基线 dpp_src 存在跨批命名残留双值，非本批源，见审计说明 §6）
    src2sys = defaultdict(set)
    for r in base_rows:
        src2sys[r["数据源名称"]].add(r["所属系统"])
    batch_srcs = set(REPRESENTATIVE_SRC.values())
    for s in batch_srcs:
        assert len(src2sys[s]) == 1, f"基线中源 {s} 系统归属不唯一: {src2sys[s]}"

    # ---- 逐物理表成行 ----
    out_rows, src_cn = [], {}
    for key in REPRESENTATIVE_SRC:  # 保持声明顺序
        t, db = key
        rep = REPRESENTATIVE_SRC[key]
        cn = by_reg[(t, db, rep)][0]["表中文名"]
        src_cn[key] = cn
        if key in NEW_TABLES:
            vals = dict(NEW_TABLES[key])
            vals["表英文名称"], vals["表中文名称"] = t, cn
            vals["数据库名"], vals["数据源名称"] = db, rep
            vals["所属系统"] = sorted(src2sys[rep])[0]
        else:
            b = base_map.get((t, db))
            assert b is not None, f"基线未覆盖但未声明为新表: {key}"
            assert b["数据源名称"] == rep, f"{key} 代表源与基线不一致: {b['数据源名称']}"
            assert b["表中文名称"] == cn, f"{key} 表中文名与基线不一致: {b['表中文名称']} vs {cn}"
            vals = dict(b)
        for col, v in OVERRIDES.get(key, {}).items():
            vals[col] = v
        assert db == vals["数据库名"] and rep == vals["数据源名称"]
        out_rows.append([vals[c] for c in COLS])

    # ---- 自校验断言（§8，产出前必须全绿）----
    # A1 覆盖对账：输入全部(表名,库) 均已画像且仅一行；165字段行全部归属
    assert set(phys_regs) == {tuple(r[:1] + r[8:9]) for r in out_rows}, "物理表集合与源不一致"
    assert len(out_rows) == len(set((r[0], r[8]) for r in out_rows)) == 7
    assert sum(len(v) for v in by_reg.values()) == 165, "输入字段行数对账失败"
    # A2 无空值
    for r in out_rows:
        assert all(str(c).strip() for c in r), f"存在空值: {r}"
    # A3 互斥：是否非业务表=是 ⇔ 所属BI业务项=无（技术实现表）
    for r in out_rows:
        nb, bi = r[7], r[4]
        assert (nb == "是") == (bi == "无（技术实现表）"), f"互斥校验失败: {r[0]}@{r[8]}"
    # A4 主语合规：句首 ∈ 五类；岗位主语 ∈ 白名单31
    for r in out_rows:
        head = r[6].split("在", 1)[0]
        assert head in SUBJECTS or head in WHITELIST31, f"主语不合规: {r[0]} -> {head}"
        assert not (head in WHITELIST31 and head in SUBJECTS), f"主语二义: {head}"
    # A5 基线逐单元格对账（5行覆盖；预期唯一差异=WMS.表的作用，留痕上报）
    diffs = []
    for r in out_rows:
        key = (r[0], r[8])
        if key in NEW_TABLES:
            continue
        b = base_map[key]
        for i, c in enumerate(COLS):
            if r[i] != b[c]:
                diffs.append((r[0], c, b[c], r[i]))
    for d in diffs:
        print(f"[基线差异-上报] {d[0]} | {d[1]}: 基线={d[2]!r} -> 本run={d[3]!r}", file=sys.stderr)
    assert len(diffs) == 1 and diffs[0][0] == "WMS_GZCIQ_SyncPaybill" and diffs[0][1] == "表的作用", \
        f"基线差异数超出预期(应仅WMS作用1处): {diffs}"

    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        w.writerows(out_rows)

    nb = sum(1 for r in out_rows if r[7] == "是")
    print(f"产物 {len(out_rows)} 行 × {len(COLS)} 列 -> {OUT_CSV}")
    print(f"业务表 {len(out_rows) - nb} / 非业务表 {nb}；BI根 {sorted(set(r[4] for r in out_rows if r[7] == '否'))}")
    print(f"基线对账: 覆盖{len(out_rows) - len(NEW_TABLES)}行, 差异{len(diffs)}单元格(已上报); 新表{len(NEW_TABLES)}行")


if __name__ == "__main__":
    main()
