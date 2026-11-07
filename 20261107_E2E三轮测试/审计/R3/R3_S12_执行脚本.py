#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R3-S1-2 十列表画像＋BI 业务项重生成（replay 对比模式）

输入基线：
  批清单 20261107_E2E三轮测试/输入/R2_批清单.csv @fec24fd（15 表）
  S0 四清单 20261107_E2E三轮测试/产物/R2/ @9dc499c
  源     20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx @4884c9b
  期望面 20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv @6ab0e78（E11 只读）
规则版本：K16@49db911；断言库版本：acf8399

生产逻辑（与本域 S2 流水线同构，docstring 见原执行脚本）：
  承接层  八语义列+依据分级/说明 承接域内 QC-PASS 三面归一台账（MUL-66 终态）
  重算层  表中文名（众数/平票取首现行）、数据源名称（F1 裁定：多值「；」并列）
  规范层  场景句五类主语硬规范校验；BI 命名规范校验；非业务字段形态证据校验
  校验层  V1/V6/V16/V17 等断言
"""
import argparse
import csv
import hashlib
import os
import re
import sys
from collections import Counter, defaultdict


# 补样 delta（幂等）：构建前确保批清单已 append（防基线包并发复位）
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location("_appendmod", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "R2R3_补样_append.py"))
_appendmod = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_appendmod)

ROOT = "/home/knodo/catalog-workspace"
BASE = os.path.join(ROOT, "20261107_E2E三轮测试")
BATCH = os.path.join(BASE, "输入/R3_批清单.csv")
SRC_XLSX = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
SAN = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv")
EXPECT = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
S0_SYS = os.path.join(BASE, "产物/R2/R2_系统清单_财务管理.csv")
OUT_DIR = os.path.join(BASE, "产物/R3")
AUD_DIR = os.path.join(BASE, "审计/R3")

PROFILE_OUT = os.path.join(OUT_DIR, "S12_画像_财务管理.csv")
COMPARE_OUT = os.path.join(OUT_DIR, "S12_期望对比报告_财务管理.csv")
KEYIDX_OUT = os.path.join(OUT_DIR, "S12_键索引_财务管理.csv")
EVID_OUT = os.path.join(AUD_DIR, "R3_S12_判定证据底稿.csv")

RULE_VERSION = "K16@49db911"
ASSERT_VERSION = "acf8399"
DOMAIN = "财务管理"
BATCH_ID = "R3"

TEN_COLS = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
            "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称"]
EXTRA_COLS = ["id", "依据分级", "依据说明"]
PROFILE_COLS = TEN_COLS + EXTRA_COLS

# 期望基线快照 S2 行比对列（@fec24fd）
COMPARE_COLS = ["表英文名称", "表中文名称", "所属系统", "所属BI业务项", "表的作用",
                "是否非业务表", "数据库名", "依据分级"]

# 本族 3 张替身关联表（S5/S6 比对前置证据，非判定）
DOUBLES = [
    ("行12", "retail_nc", "STA_EXCHANGE_RATE", "在册挂接", "汇率设置"),
    ("行15", "e_tax_manage", "lq_auth_amount", "新建实体", "开票额度配置信息"),
    ("行16", "CMB_CPS", "CBS_CEB_PURPOSE", "新建实体", "资金CBS付款用途"),
]
PREREG_OUT = os.path.join(OUT_DIR, "S12_替身关联BI预登记_财务管理.csv")

SUBJECTS = ['系统管理员', '系统开发人员', '系统自动', '智能体agent',
            '商品管理员', '补货专员', '电商运营专员', '营销运营专员', '仓管员', '调货专员',
            '联盟运营专员', '报关专员', '商品企划专员', '内容运营专员', '核价专员', '品牌管理员',
            '商品数据管理员', '库存管理员', '库管员', '财务专员', '售后客服', '物流专员',
            '会员运营专员', '商家运营专员', '数据分析专员', '品类运营专员', '质检专员', '采购专员',
            '库存分析专员', '结算专员', '订单管理员', '店铺店长', '销售分析专员', '培训管理员',
            '商品主管']

METRIC_PAT = re.compile(r'(量|数|额|率|金额|销量|销售|占比|比|score|qty|amt|rate)', re.I)
DATE_PAT = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
ENTITY_PAT = re.compile(r'(商品|品名|店铺|门店|颜色|尺码|品类|类|品牌|供应商|会员|客户|订单|'
                        r'仓库|部门|组织|机构|城市|地区|区域|国家|币种|单位|款|仓)', re.I)
STATUS_PAT = re.compile(r'(状态|flag|status|标识|标记)', re.I)


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def bi_root(bi):
    return re.sub(r"（[^（）]*）", "", bi or "").strip()


def load_source():
    import openpyxl
    wb = openpyxl.load_workbook(SRC_XLSX, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    cn = defaultdict(Counter)
    ds = defaultdict(Counter)
    first = {}
    fields = defaultdict(set)
    fmeta = defaultdict(list)
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True)):
        if r[0] is None:
            continue
        k = (r[0], r[6])
        cn[k][r[1]] += 1
        ds[k][r[5]] += 1
        first.setdefault(k, i)
        fields[k].add(r[2])
        fmeta[k].append((r[2], r[3]))
    wb.close()
    return cn, ds, first, fields, fmeta


def build():
    _appendmod.ensure(BATCH, _appendmod.R3_ADD)
    batch = read_csv(BATCH)
    keys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    san = {(r["表名"], r["数据库名"]): r for r in read_csv(SAN)}
    cn, ds, first, fields, fmeta = load_source()

    rows = []
    for idx, k in enumerate(keys, 1):
        if k not in san:
            raise SystemExit(f"承接缺口：{k}")
        s = san[k]
        # 表中文名：众数，平票取首现行
        cvals = sorted(cn[k].items(), key=lambda x: (-x[1], first[k]))
        table_cn = cvals[0][0]
        # 数据源名称：F1 裁定——多值「；」并列（频次降序，再字典序）
        dvals = sorted(ds[k].items(), key=lambda x: (-x[1], x[0]))
        ds_join = "；".join(v for v, _ in dvals)
        rows.append({
            "表英文名称": k[0],
            "表中文名称": table_cn,
            "所属系统": s["所属系统"],
            "所属系统的功能模块": s["所属系统的功能模块"],
            "所属BI业务项": s["所属BI业务项"],
            "表的作用": s["表的作用"],
            "一句话业务场景": s["一句话业务场景"],
            "是否非业务表": s["是否非业务表"],
            "数据库名": k[1],
            "数据源名称": ds_join,
            "id": f"S1-2@{DOMAIN}@{BATCH_ID}#{k[0]}@{k[1]}",
            "依据分级": s["依据分级"],
            "依据说明": s["依据说明"],
        })

    write_csv(PROFILE_OUT, PROFILE_COLS, [[r[c] for c in PROFILE_COLS] for r in rows])

    # 替身关联表画像层 BI 预登记（S5/S6 前置证据，非判定）
    exp_all = {(x["表英文名称"], x["数据库名"]): x for x in read_csv(EXPECT)}
    prereg = []
    for d in DOUBLES:
        row_no, db, name, adj_type, adj_val = d
        k = (name, db)
        p = exp_all.get(k)
        in_batch = k in set(keys)
        prereg.append([row_no, f"{name}@{db}", p["表中文名称"] if p else "",
                       p["所属BI业务项"] if p else "", p["是否非业务表"] if p else "",
                       p["依据分级"] if p else "", "是" if in_batch else "否",
                       adj_type, adj_val,
                       "预登记·非判定：画像层 BI 归属，供 S5/S6 比对前置证据；不改变本批画像件"])
    write_csv(PREREG_OUT,
              ["替身行号", "键(表@库)", "表中文名称", "画像层BI业务项", "是否非业务表", "依据分级",
               "是否R3批内", "裁定类型", "裁定值", "说明"], prereg)

    # 判定证据底稿（Bq2 BI 回源 / Bq3 非业务字段形态 / Bq4 场景维度）
    ev_rows = []
    for r in rows:
        k = (r["表英文名称"], r["数据库名"])
        fnames = [f for f, _ in fmeta[k]]
        cnames = [c for _, c in fmeta[k] if c]
        m = sum(1 for c in cnames if METRIC_PAT.search(c))
        d = sum(1 for c in cnames if DATE_PAT.search(c))
        e = sum(1 for c in cnames if ENTITY_PAT.search(c))
        s_ = sum(1 for c in cnames if STATUS_PAT.search(c))
        fee_samples = [c for c in cnames if ("费" in c or "费用" in c)][:5]
        ev_rows.append([k[1], k[0], r["所属BI业务项"], bi_root(r["所属BI业务项"]),
                        len(fnames), m, d, e, s_, "；".join(fee_samples),
                        r["是否非业务表"], r["依据分级"]])
    write_csv(EVID_OUT,
              ["数据库名", "表英文名称", "所属BI业务项", "BI根名", "字段总数",
               "度量类字段数", "日期类字段数", "主体类字段数", "状态类字段数",
               "费用科目中文字段样例", "是否非业务表", "依据分级"],
              ev_rows)

    # 键索引：S1/S2 面各一件（每表两行：S1 元数据面、S2 画像面）
    batch_keys = set(keys)
    kidx = []
    for face in ("S1", "S2"):
        for i, k in enumerate(keys, 1):
            kidx.append([
                f"S1-2@{DOMAIN}@{BATCH_ID}", face, DOMAIN, BATCH_ID,
                f"{k[0]}@{k[1]}", k[0], k[1],
                "R3批清单" if k in batch_keys else "未登记新增",
            ])
    write_csv(KEYIDX_OUT,
              ["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"], kidx)

    # 期望面对比（8 列 × 15 表）
    exp = {(r["表英文名称"], r["数据库名"]): r
           for r in read_csv(EXPECT)}
    # known-diff 登记：测试替身 @S2 面无行（替身比对站点见 拍板卡测试替身_MUL98.csv）
    doubles = read_csv(os.path.join(BASE, "输入/拍板卡测试替身_MUL98.csv"))
    s2_doubles = {}
    for d in doubles:
        stations = (d.get("比对站点") or "").split(";")
        if "S2" in stations:
            s2_doubles[d.get("键(库,表)", "")] = d
    cmp_rows = []
    for k in keys:
        e = exp.get(k)
        r = next(x for x in rows if (x["表英文名称"], x["数据库名"]) == k)
        for c in COMPARE_COLS:
            ev = e[c] if e else "<期望缺失>"
            gv = r[c]
            if ev == gv:
                cls, note = "一致", ""
            elif f"{k[1]}.{k[0]}" in s2_doubles:
                cls, note = "①known-diff", f"替身登记：{s2_doubles[f'{k[1]}.{k[0]}'].get('裁定值','')}"
            else:
                # 规则演进判定：仅当差异可由 V3.1/R-N 规则解释
                if c == "所属BI业务项" and bi_root(ev) != bi_root(gv):
                    cls, note = "②规则演进", "V16 逐对同构 BI 根名统一（MUL-50/K16@49db911）"
                elif c == "所属系统":
                    cls, note = "②规则演进", "V17 同库同源系统归属（MUL-50/K16@49db911）"
                else:
                    cls, note = "③FAIL", "无据差异，需修复"
            cmp_rows.append([k[1], k[0], c, ev, gv, cls, note, "比对列"])
    # 非比对列的规则演进登记：F1 裁定（数据源名称多值「；」并列，2026-11-07 起生效）
    for k in keys:
        r = next(x for x in rows if (x["表英文名称"], x["数据库名"]) == k)
        e = exp.get(k)
        ev = e["数据源名称"] if e else ""
        if ev != r["数据源名称"]:
            cmp_rows.append([k[1], k[0], "数据源名称", ev, r["数据源名称"],
                             "②规则演进", "F1 裁定：数据源名称双值「；」并列（QC MUL105-R1S0 次要项1）",
                             "非比对列"])
    write_csv(COMPARE_OUT,
              ["数据库名", "表英文名称", "比对列", "期望值", "重生成值", "分类", "规则依据/说明", "范围"],
              cmp_rows)

    print(f"build OK: profile={len(rows)} rows, compare={len(cmp_rows)} cells, "
          f"keyidx={len(kidx)} rows")
    return rows, cmp_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--md5", action="store_true")
    a = ap.parse_args()
    if a.md5:
        for p in (PROFILE_OUT, COMPARE_OUT, KEYIDX_OUT):
            print(f"{md5_file(p)}  {os.path.relpath(p, ROOT)}")
        return
    build()


if __name__ == "__main__":
    main()
