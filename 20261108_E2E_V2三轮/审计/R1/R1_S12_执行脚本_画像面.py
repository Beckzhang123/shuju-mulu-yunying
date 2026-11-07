#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S1-2 十列表画像＋BI 业务项重生成（画像面 / table-profiler）

输入基线：
  批清单 20261108_E2E_V2三轮/输入/R1_批清单.csv @c6d34cb（56 表，md5=c5d9c7c5）
  S0 域级档 20261108_E2E_V2三轮/产物/R1/ @5f22875（链上站输入）
  源     20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx @4884c9b
  承接面 20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv（域内 S2 流水线声明输入）
  对照面 20261107_E2E三轮测试/产物/R1/S12_*.csv @1d80460（V1 已 PASS，只读 E11）
规则版本：K16@49db911

生产逻辑（与本域 S2 流水线同构）：
  承接层  八语义列＋依据分级/说明 承接域内 QC-PASS 三面归一台账
  重算层  表中文名（众数/平票取首现行）、数据源名称（F1 裁定：多值「；」并列）
  链绑定  S0 域级档 所属系统 与逐表归属双向一致（V3.2 端到端链）
  对比层  V2 产物 vs V1 S12 同名产物，三桶（一致/规则演进/FAIL）
红线：只剖析不判业务性改写；源值零改写；V1 产物零改动（E11）。
"""
import argparse
import collections
import csv
import hashlib
import os
import re

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
BATCH = os.path.join(TASK, "输入/R1_批清单.csv")
SRC_XLSX = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
SAN = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv")
S0_DIR = os.path.join(TASK, "产物/R1")
V1_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")
OUT_DIR = os.path.join(TASK, "产物/R1")
AUD_DIR = os.path.join(TASK, "审计/R1")

PROFILE_OUT = os.path.join(OUT_DIR, "S12_画像_财务管理.csv")
COMPARE_OUT = os.path.join(OUT_DIR, "S12_期望对比报告_财务管理.csv")
KEYIDX_OUT = os.path.join(OUT_DIR, "S12_键索引_财务管理.csv")
EVID_OUT = os.path.join(AUD_DIR, "R1_S12_判定证据底稿.csv")

RULE_VERSION = "K16@49db911"
DOMAIN = "财务管理"
BATCH_ID = "R1"
EXPECTED_N = 56

TEN_COLS = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
            "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称"]
EXTRA_COLS = ["id", "依据分级", "依据说明"]
PROFILE_COLS = TEN_COLS + EXTRA_COLS

# V1 快照比对列（与 V1 S12 报告同构）：8 主比对列 + 5 非比对列（本次全覆盖）
COMPARE_COLS = ["表英文名称", "表中文名称", "所属系统", "所属BI业务项", "表的作用",
                "是否非业务表", "数据库名", "依据分级"]
EXTRA_COMPARE_COLS = ["所属系统的功能模块", "一句话业务场景", "数据源名称", "依据说明", "id"]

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
    cn = collections.defaultdict(collections.Counter)
    ds = collections.defaultdict(collections.Counter)
    first = {}
    fields = collections.defaultdict(set)
    fmeta = collections.defaultdict(list)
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


def load_s0():
    """S0 链输入：系统清单 + 库清单（逐表归属以系统清单聚合口径校验）。"""
    sysrows = read_csv(os.path.join(S0_DIR, "R1_系统清单_财务管理.csv"))
    dbrows = read_csv(os.path.join(S0_DIR, "R1_库清单_财务管理.csv"))
    s0_batch = read_csv(BATCH)
    # 系统清单：(所属系统, 库) -> 表数
    sys_tables = {(x["所属系统"], x["数据库名"]): int(x["表数"]) for x in sysrows}
    db_tables = {x["数据库名"]: int(x["表数"]) for x in dbrows}
    return {
        "system_count": len(sysrows), "db_count": len(dbrows),
        "sys_tables": sys_tables, "db_tables": db_tables,
        "batch_rows": len(s0_batch),
    }


def build():
    batch = read_csv(BATCH)
    keys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    assert len(keys) == EXPECTED_N and len(set(keys)) == EXPECTED_N, "批清单异常"
    san = {(r["表名"], r["数据库名"]): r for r in read_csv(SAN)}
    cn, ds, first, fields, fmeta = load_source()
    s0 = load_s0()

    rows = []
    for idx, k in enumerate(keys, 1):
        if k not in san:
            raise SystemExit(f"承接缺口：{k}")
        s = san[k]
        cvals = sorted(cn[k].items(), key=lambda x: (-x[1], first[k]))
        table_cn = cvals[0][0]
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

    # ---------- S0 链绑定断言（V3.2 端到端：S1-2 必须与 S0 域级档一致）----------
    prof_sys = collections.Counter((r["所属系统"], r["数据库名"]) for r in rows)
    if dict(prof_sys) != s0["sys_tables"]:
        diff = {k: (prof_sys.get(k), s0["sys_tables"].get(k))
                for k in set(prof_sys) | set(s0["sys_tables"])
                if prof_sys.get(k) != s0["sys_tables"].get(k)}
        raise SystemExit(f"S0 链绑定失败（所属系统/库 表数不符）：{diff}")

    write_csv(PROFILE_OUT, PROFILE_COLS, [[r[c] for c in PROFILE_COLS] for r in rows])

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

    # 键索引：S1/S2 面各一件（每表两行）
    kidx = []
    for face in ("S1", "S2"):
        for k in keys:
            kidx.append([
                f"S1-2@{DOMAIN}@{BATCH_ID}", face, DOMAIN, BATCH_ID,
                f"{k[0]}@{k[1]}", k[0], k[1], "R1批清单",
            ])
    write_csv(KEYIDX_OUT,
              ["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"], kidx)

    # ---------- 期望对比：V2 产物 vs V1 S12 同名产物（三桶）----------
    v1 = {(r["表英文名称"], r["数据库名"]): r for r in
          read_csv(os.path.join(V1_DIR, "S12_画像_财务管理.csv"))}
    cmp_rows = []
    stats = collections.Counter()
    for k in keys:
        cur = next(x for x in rows if (x["表英文名称"], x["数据库名"]) == k)
        old = v1.get(k)
        for c in COMPARE_COLS + EXTRA_COMPARE_COLS:
            ev = old[c] if old else "<V1缺失>"
            gv = cur[c]
            scope = "比对列" if c in COMPARE_COLS else "非比对列"
            if ev == gv:
                cls, note = "一致", ""
            elif c == "所属BI业务项" and bi_root(ev) != bi_root(gv):
                cls, note = "规则演进", "V16 逐对同构 BI 根名统一（MUL-50/K16@49db911）"
            elif c == "所属系统":
                cls, note = "规则演进", "V17 同库同源系统归属（MUL-50/K16@49db911）"
            elif c == "数据源名称":
                cls, note = "规则演进", "F1 裁定：数据源名称多值「；」并列"
            else:
                cls, note = "FAIL", "无据差异，需修复"
            stats[cls] += 1
            cmp_rows.append([k[1], k[0], c, ev, gv, cls, note, scope])
    write_csv(COMPARE_OUT,
              ["数据库名", "表英文名称", "比对列", "期望值", "重生成值", "分类", "规则依据/说明", "范围"],
              cmp_rows)

    print(f"build OK: profile={len(rows)} rows, compare={len(cmp_rows)} cells "
          f"{dict(stats)}, keyidx={len(kidx)} rows, s0_bind={dict(prof_sys) == s0['sys_tables']}")
    print(f"md5: 画像={md5_file(PROFILE_OUT)[:12]} 对比={md5_file(COMPARE_OUT)[:12]} "
          f"键索引={md5_file(KEYIDX_OUT)[:12]} 证据={md5_file(EVID_OUT)[:12]}")
    return rows, cmp_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--md5", action="store_true")
    a = ap.parse_args()
    if a.md5:
        for p in (PROFILE_OUT, COMPARE_OUT, KEYIDX_OUT, EVID_OUT):
            print(f"{md5_file(p)}  {os.path.relpath(p, ROOT)}")
        return
    build()


if __name__ == "__main__":
    main()
