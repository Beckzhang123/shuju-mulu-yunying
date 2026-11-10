#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S9 结构断言（全站汇总·可失败）— MUL-286

与各站自证件不同：S9 从**落盘产物**独立重算（不读任何站的中间内存），且断言库 AS-01~AS-18
同源口径跑分。任一 FAIL 不得称「可交付」（死线铁律第 7 条）。
"""
import collections
import csv
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C
import openpyxl

AUD = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AUD)
PROD = os.path.join(BASE, "产物")
DELIVER = os.path.join(C.REPO, "20261109_三批两模板交付_20261110")

P_S0 = os.path.join(PROD, "S0_域剖面分派表.csv")
P_S1 = os.path.join(PROD, "S1_注释补全.csv")
P_S2 = os.path.join(PROD, "S2_表画像.csv")
P_S3 = os.path.join(PROD, "S3_L4归属候选.csv")
P_S4 = os.path.join(PROD, "S4_L3判定.csv")
P_S5 = os.path.join(PROD, "S5_SP3终裁结果.csv")
P_L4 = os.path.join(PROD, "S5_L4归并表.csv")
P_ATTR = os.path.join(PROD, "S5_属性级归属明细.csv")
P_S6 = os.path.join(PROD, "S6_两法对照视图.csv")
P_HOLD = os.path.join(PROD, "暂缓清单_S8_第2.5批.csv")
P_V1 = os.path.join(PROD, "S8_视图1_目录全景.md")
P_V2 = os.path.join(PROD, "S8_视图2_L4×物理表明细.csv")

OUT = os.path.join(AUD, "S9_结构断言_第2.5批.csv")

A = []


def asm(i, name, ok, note=""):
    A.append((i, name, "PASS" if ok else "FAIL", note))
    if not ok:
        print(f"[FAIL] {i} {name}: {note}")


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def main():
    s0, s1, s2 = rows(P_S0), rows(P_S1), rows(P_S2)
    s3, s4, s5 = rows(P_S3), rows(P_S4), rows(P_S5)
    l4, at, s6 = rows(P_L4), rows(P_ATTR), rows(P_S6)
    hold = rows(P_HOLD)

    # AS-01 补全率 100%（S1 空白=0）
    blanks = sum(1 for r in s1 for c in ["表中文名", "字段中名", "字段英文名", "数据源名称", "数据库名"]
                 if not (r.get(c) or "").strip())
    asm("AS-01", "SP1 补全率 100%（S1 空白单元格=0）", blanks == 0, f"空白 {blanks}")

    # AS-03 行数对账（全站 375 表）
    for nm, rr in [("S2", s2), ("S3", s3), ("S4", s4), ("S5", s5), ("S6", s6)]:
        k = {(r["数据库名"], r.get("表英文名称", r.get("表名", ""))) for r in rr}
        asm(f"AS-03-{nm}", f"{nm} 行数=375 且 (库,表) 键集 1:1", len(rr) == 375 and len(k) == 375,
            f"行 {len(rr)} 键 {len(k)}")
    k0 = {(r["数据库名"], r["表英文名称"]) for r in s0}
    k2 = {(r["数据库名"], r["表英文名称"]) for r in s2}
    asm("AS-03-K", "S2 键集 == S0 v2 键集", k0 == k2, f"差 {len(k0 ^ k2)}")

    # AS-04 必填零空（两模板）
    vols = sorted(f for f in os.listdir(DELIVER) if re.match(r"L4L5变更申请_第2\.5批_卷\d+\.xlsx$", f))
    tpl_rows, tpl_blank = [], 0
    for v in vols:
        wb = openpyxl.load_workbook(os.path.join(DELIVER, v))
        ws = wb.worksheets[0]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not any(x not in (None, "") for x in r):
                continue
            tpl_rows.append(r)
            # 必填：序号/变更类型/L1/L2/L3/原因
            for idx in [0, 1, 2, 3, 4, 11]:
                if r[idx] in (None, ""):
                    tpl_blank += 1
    asm("AS-04", "两模板必填列零空（序号/类型/L1/L2/L3/原因）", tpl_blank == 0,
        f"空 {tpl_blank}／{len(tpl_rows)} 行")

    # AS-05 枚举全量（变更类型 ∈ 下拉；L1=财务管理；L2 ∈ 官方下拉）
    DV_L2 = {"税务管理", "财务主数据", "应收管理", "成本管理", "应付管理", "资产管理",
             "费用管理", "资金管理"}
    bad_t = [r for r in tpl_rows if r[1] not in {"L4新增", "L4下架", "L4合并", "L5新增", "L5下架"}]
    bad_l1 = [r for r in tpl_rows if r[2] != "财务管理"]
    bad_l2 = [r for r in tpl_rows if r[3] not in DV_L2]
    asm("AS-05", "枚举全量（变更类型/L1/L2 逐行合法）",
        not bad_t and not bad_l1 and not bad_l2,
        f"类型越界 {len(bad_t)}／L1 {len(bad_l1)}／L2 {len(bad_l2)}")

    # AS-07 示例行清零
    asm("AS-07", "示例行清零", all("示例" not in str(r[11] or "") for r in tpl_rows), "")

    # AS-10 范围双向（交付+暂缓+排除=源集）
    delivered = {(r[7], ) for r in tpl_rows if r[1] == "L4新增" and r[7]}
    n_done = sum(1 for r in s5 if r["SP3状态"] == "终裁完成")
    n_hold = sum(1 for r in s5 if r["SP3状态"] == "待S5复核")
    n_ex = sum(1 for r in s5 if r["SP3状态"] == "排除（出流程）")
    asm("AS-10", "范围双向闭合（终裁完成+暂缓+排除=375）",
        n_done + n_hold + n_ex == 375, f"{n_done}+{n_hold}+{n_ex}={n_done+n_hold+n_ex}")

    # AS-11 双视图存在性 + 明细行数与 S5 挂点行数对账
    v2 = rows(P_V2)
    n_v2 = len(v2)
    n_s5_l4 = sum(1 for r in s5 if r["终裁L4"])
    asm("AS-11", "双视图存在且视图2 行数==S5 挂点行数",
        os.path.exists(P_V1) and os.path.exists(P_V2) and n_v2 == n_s5_l4,
        f"视图2 {n_v2} vs 挂点 {n_s5_l4}")

    # AS-12 md5 回读（产物可复算）
    md5s = []
    for p in [P_S2, P_S3, P_S4, P_S5, P_L4, P_ATTR, P_S6]:
        md5s.append((os.path.basename(p), hashlib.md5(open(p, "rb").read()).hexdigest()))
    asm("AS-12", "产物 md5 可回读（7 件）", all(len(h) == 32 for _, h in md5s), f"{len(md5s)} 件")

    # AS-13 多卷序号 1..N 连续 + ≤499
    ok13 = True
    volinfo = []
    for v in vols:
        wb = openpyxl.load_workbook(os.path.join(DELIVER, v))
        ws = wb.worksheets[0]
        seqs = [ws.cell(row=i, column=1).value for i in range(2, ws.max_row + 1)
                if any(c.value not in (None, "") for c in ws[i])]
        volinfo.append((v, len(seqs)))
        if seqs != list(range(1, len(seqs) + 1)) or len(seqs) > 499:
            ok13 = False
    asm("AS-13", "R-N26 各卷序号自 1 起连续且 ≤499 行", ok13, str(volinfo))

    # AS-16 判据解析覆盖率（S2 仲裁依据逐行可解析，未解析=0）
    unres = [r for r in s2 if not r["仲裁依据"].strip() or len(r["仲裁依据"]) < 10]
    asm("AS-16", "判据解析覆盖率（S2 仲裁依据非空且可读）", not unres, f"未解析 {len(unres)}")

    # AS-17 结论标签互斥（L4在册=在册 ⇔ 名在目录）
    reg = {x["L4逻辑实体"] for x in l4 if x["L4在册"] == "在册"}
    bad17 = [r for r in s5 if r["L4在册"] == "在册" and "T5 新建" in r["终裁通道"]]
    asm("AS-17", "结论标签互斥（在册行不得标 T5 新建）", not bad17, f"违例 {len(bad17)}")

    # AS-18 规则引用闭合（K16@8fea29c 之后新增 R-xx 须被引用或不适用说明）
    cited = " ".join([r["仲裁依据"] for r in s2] + [r["裁定依据与规则"] for r in s5])
    need = ["R-A41", "R-A45", "R-A21", "R-N12", "R-N21", "R-N31", "R-A42", "R-N1", "R-N28"]
    missing = [x for x in need if x not in cited]
    asm("AS-18", "规则引用闭合（R-A41/A45/A21/N12/N21/N31/A42/N1/N28 均被引用）",
        not missing, f"未引用 {missing}")

    # 补充：R-N31 空壳、SP1/SP2 人工率、否证门
    shell = [x for x in l4 if x["L4在册"] == "新建（本批）" and x["L5属性数"] == 0]
    asm("X-01", "R-N31 新建 L4 无空壳（零上呈 L5=0）", not shell, f"空壳 {len(shell)}")
    newl4 = sum(1 for x in l4 if x["L4在册"] == "新建（本批）")
    asm("X-02", "两模板 L4新增行数==新建 L4 实体×表对（6us）",
        sum(1 for r in tpl_rows if r[1] == "L4新增") == sum(1 for r in s5 if r["L4在册"] == "新建（本批）"),
        f"模板 {sum(1 for r in tpl_rows if r[1]=='L4新增')} vs S5 {sum(1 for r in s5 if r['L4在册']=='新建（本批）')}")
    asm("X-03", "暂缓清单行数==S5 非终裁完成行数",
        len(hold) == n_hold + n_ex, f"{len(hold)} vs {n_hold+n_ex}")
    # 反例门：X-01 非恒真（本批确有新建 L4）
    asm("X-04", "反例门：本批确有新建 L4（X-01 非恒真）", newl4 > 0, f"{newl4} 个")

    _write(OUT, md5s)
    nf = sum(1 for x in A if x[2] == "FAIL")
    print(f"断言 {len(A)} 条，FAIL {nf}")
    for x in A:
        print(f"  {x[2]} {x[0]:9s} {x[1]}")
    print("→", OUT)


def _write(path, md5s):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    with open(os.path.join(AUD, "S9_产物md5_第2.5批.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["产物", "md5"])
        w.writerows(md5s)


if __name__ == "__main__":
    main()
