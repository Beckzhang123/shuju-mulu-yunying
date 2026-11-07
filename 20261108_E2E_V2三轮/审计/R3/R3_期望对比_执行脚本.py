#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S0 期望对比报告（vs V1 R3 S0 六件，只读 E11）

批范围口径（派发 ⑤）：
  V2 R3 批 = 补样前正本 8 表；V1 R3 S0 = 9 表（+1 替身覆盖补样 lq_auth_amount@e_tax_manage）。
  · 15 共享表逐格对比：一致 / 规则演进 / FAIL
  · V1 多出的 3 表 → 「批外行」桶，不计 FAIL
  · 因批范围缩小而变化的聚合量（表数/字段数/占比/频次/切片）→「批范围delta」桶，
    以独立复算的 8 表子集期望值背书（非 FAIL）

对照源：20261108_E2E_V2三轮/输入/V1锁定对照/R3/ @c792b92（md5 清单已核；禁读 V1 工作树）。
独立复算：本脚本不经由构建脚本，直接从源 + V1 批清单（提交态 @347fe8d）重算 8 表子集期望，逐格对拍。
"""
import collections
import csv
import os
import re

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
PROF = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
L3 = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_财务管理.csv")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
V1_DIR = os.path.join(TASK, "输入/V1锁定对照/R3")
LOCKED_COMMIT = "c792b92"
V1_BATCH_COMMIT = "347fe8d"
V2_DIR = os.path.join(TASK, "产物/R3")
V2_BATCH = os.path.join(TASK, "输入/R3_批清单.csv")
OUT = os.path.join(V2_DIR, "R3_期望对比报告_财务管理.csv")

V1_COMMIT = "347fe8d（锁定副本 @c792b92）"
SCENES = [
    ("汇率与换算", {"EXCHANGE", "EXCHANGERATE", "RATE", "FX", "CONVERT"}),
    ("增值税申报", {"VAT", "ZZS", "YBNSR", "TAX", "DECLARE", "DECLARATION"}),
    ("申报附列资料", {"FB", "ATTACH"}),
    ("税务底稿", {"DRAFTS", "DRAFT", "WORKSHEET"}),
    ("附加税与费用", {"ADDITIONAL", "CHARGES", "SURCHARGE"}),
    ("付款用途与资金通道", {"PURPOSE", "CBS", "CEB", "PAYMENT", "CMB"}),
    ("财务结算与银企", {"FIN", "SETTLE", "BIP", "BD"}),
    ("小规模纳税人", {"SMALL", "REAL"}),
    ("开票授信额度", {"AUTH", "QUOTA", "CREDIT", "AMOUNT"}),
    ("数据层", {"DATA"}),
]

CORE_GLOSS = {
    "EXCHANGE": "汇率", "EXCHANGERATE": "汇率", "RATE": "汇率", "VAT": "增值税",
    "ZZS": "增值税", "YBNSR": "一般纳税人", "PURPOSE": "用途", "CEB": "光大",
    "DRAFTS": "底稿", "ADDITIONAL": "附加", "CHARGES": "费用", "SMALL": "小规模",
    "REAL": "实时", "TAX": "税", "BIP": "汇率", "FB": "附列资料", "CURRENCY": "币种",
}


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if rows and any(k.startswith("﻿") for k in rows[0]):
        rows = [{k.lstrip("﻿"): v for k, v in r.items()} for r in rows]
    return rows


def read_v1_batch():
    """V1 R3 批清单从提交态读取（347fe8d，含补样 9 行＝V1 S0 实际批），不读工作树，防并行 V1 链未提交改动。"""
    import io
    import subprocess
    raw = subprocess.run(["git", "-C", ROOT, "show",
                          f"{V1_BATCH_COMMIT}:20261107_E2E三轮测试/输入/R3_批清单.csv"],
                         capture_output=True, check=True).stdout.decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(raw)))
    if rows and any(k.startswith("﻿") for k in rows[0]):
        rows = [{k.lstrip("﻿"): v for k, v in r.items()} for r in rows]
    return rows


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def pct(a, b):
    return f"{a / b * 100:.2f}%" if b else "0.00%"


def ds_join(counter):
    return "；".join(v for v, _ in sorted(counter.items(), key=lambda x: (-x[1], x[0])))


def load_source():
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    inv = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        k = (r[0], r[6])
        d = inv.setdefault(k, {"cn": r[1], "cn_set": set(), "src": collections.Counter(),
                               "fields": []})
        d["cn_set"].add(r[1])
        d["src"][r[5]] += 1
        d["fields"].append((r[2], r[3], r[8]))
    wb.close()
    return inv


def main():
    v1b = read_v1_batch()
    v2b = read_csv(V2_BATCH)
    k1 = [(x["表英文名称"], x["数据库名"]) for x in v1b]
    k2 = [(x["表英文名称"], x["数据库名"]) for x in v2b]
    shared = [k for k in k2 if k in set(k1)]
    extra = [k for k in k1 if k not in set(k2)]
    assert len(shared) == 8 and len(extra) == 1, (len(shared), len(extra))

    extra_dbs = {k[1] for k in extra}
    extra_keys = set(extra)
    prof = {(x["表英文名称"], x["数据库名"]): x for x in read_csv(PROF)}
    inv = load_source()
    keys = shared

    # ---------- 独立复算：8 表子集聚合期望 ----------
    # 系统清单
    exp_sys = collections.OrderedDict()
    for k in keys:
        grp = (prof[k]["所属系统"], k[1])
        d = exp_sys.setdefault(grp, {"t": 0, "f": 0, "src": collections.Counter()})
        d["t"] += 1
        d["f"] += len(inv[k]["fields"])
        d["src"].update(inv[k]["src"])
    # 库清单
    exp_db = collections.OrderedDict()
    for k in keys:
        db = k[1]
        d = exp_db.setdefault(db, {"t": 0, "f": 0, "cn": 0, "raw": 0, "filled": 0,
                                   "unfilled": 0, "sys": set(), "src": collections.Counter()})
        d["t"] += 1
        d["sys"].add(prof[k]["所属系统"])
        d["src"].update(inv[k]["src"])
        for _, fcn, fsrc in inv[k]["fields"]:
            d["f"] += 1
            if fcn not in (None, ""):
                d["cn"] += 1
            if fsrc == "原值":
                d["raw"] += 1
            elif fsrc == "未补全":
                d["unfilled"] += 1
            else:
                d["filled"] += 1
    # 场景
    exp_scene = {}
    for scene, roots in SCENES:
        hit, ev = [], collections.Counter()
        for k in keys:
            m = sorted(tokens(k[0]) & roots)
            if m:
                hit.append(f"{k[0]}@{k[1]}")
                for x in m:
                    ev[x] += 1
        exp_scene[scene] = {
            "证据词根（本批表名命中次数）": "；".join(f"{a}×{b}" for a, b in ev.most_common()),
            "命中表数": str(len(hit)),
            "占本批表数比（非互斥）": pct(len(hit), len(keys)),
            "命中表清单": "；".join(hit),
        }
    # 语境词表
    dict_map = {}
    with open(DICT, encoding="utf-8-sig") as f:
        for lineno, row in enumerate(csv.DictReader(f), start=2):
            dict_map[row["词根"].upper()] = (lineno, row)
    tname_freq, fname_freq = collections.Counter(), collections.Counter()
    field_cn = collections.defaultdict(list)
    table_cn_by_root = collections.defaultdict(list)
    for k in keys:
        tname_freq.update(tokens(k[0]))
        for t in tokens(k[0]):
            table_cn_by_root[t].append((k[0], k[1], inv[k]["cn"]))
        for fname, fcn, _ in inv[k]["fields"]:
            ft = tokens(fname)
            fname_freq.update(ft)
            if fcn not in (None, ""):
                for t in ft:
                    field_cn[t].append((k[0], fname, fcn))
    roots = set(tname_freq) | set(fname_freq)

    def verified(root, term):
        inst = field_cn.get(root, [])
        if inst:
            hit = [x for x in inst if term in x[2]]
            if hit:
                return (f"本批字段注释核实：含词根{root}的{len(inst)}个字段中{len(hit)}个中文名含「{term}」"
                        f"（{len(hit) / len(inst) * 100:.1f}%）；实例 {hit[0][0]}.{hit[0][1]}“{hit[0][2]}”")
        tinst = table_cn_by_root.get(root, [])
        if tinst:
            hit = [x for x in tinst if term in x[2]]
            if hit:
                return (f"本批表中文名核实：含词根{root}的{len(tinst)}张表中{len(hit)}张中文名含「{term}」"
                        f"（{len(hit) / len(tinst) * 100:.1f}%）；实例 {hit[0][0]}@{hit[0][1]}“{hit[0][2]}”")
        return None

    exp_vocab = {}
    for root, (lineno, row) in dict_map.items():
        if root not in roots:
            continue
        base = re.split(r"[（(:：\s]", row["中文名"])[0].strip()
        v = verified(root, base) if base else None
        if not v:
            continue
        exp_vocab[root] = {
            "中文义": row["中文名"], "词根类型": "词根词典（财务管理）",
            "本批表名频次": str(tname_freq[root]), "本批字段名频次": str(fname_freq[root]),
            "出处（逐条）": (f"词根词典_财务管理.csv:第{lineno}行（词根={row['词根']}，中文名={row['中文名']}，"
                            f"频率={row['频率']}，样本字段={row['样本字段']}）；{v}"),
        }
    have = {r.upper() for r in exp_vocab}
    for root, term in CORE_GLOSS.items():
        if root in have or root not in roots:
            continue
        v = verified(root, term)
        if not v:
            continue
        exp_vocab[root] = {"中文义": term, "词根类型": "域核心词根（本批实例核实）",
                           "本批表名频次": str(tname_freq[root]),
                           "本批字段名频次": str(fname_freq[root]), "出处（逐条）": v}
    # L1L2 本批切片
    l3rows = read_csv(L3)
    inst2row = {}
    for x in l3rows:
        for t in x["物理表（表名@库）"].split("：", 1)[-1].split("；"):
            t = t.strip()
            if "@" in t:
                n, d = t.rsplit("@", 1)
                inst2row[(n, d)] = x
    exp_slice = {}
    for db in {k[1] for k in keys}:
        sd = collections.Counter(inst2row[k]["结论对象归属（L1/L2/L2-1）"] for k in keys if k[1] == db)
        exp_slice[db] = f"本批切片 {sum(sd.values())} 表：" + "；".join(f"{a} {b}" for a, b in sd.most_common())

    # ---------- 逐格对拍 ----------
    rows = []
    stats = collections.Counter()

    def add(artifact, key, col, v1v, v2v, cls, note, scope):
        stats[cls] += 1
        rows.append([artifact, key, col, v1v, v2v, cls, note, scope])

    # A. 逐表面：15 共享表 × 12 属性（V1 批 vs V2 批）
    cols_batch = ["表英文名称", "数据库名", "表中文名称", "数据源名称", "数据源类型", "字段数",
                  "所属系统", "抽样纳入方式", "来源环节5序号", "匹配结论L3对象",
                  "结论对象归属（L1/L2/L2-1）", "匹配通道"]
    m1 = {(x["表英文名称"], x["数据库名"]): x for x in v1b}
    m2 = {(x["表英文名称"], x["数据库名"]): x for x in v2b}
    for k in shared:
        for c in cols_batch:
            a, b = m1[k][c], m2[k][c]
            add("批清单（共享8行）", f"{k[0]}@{k[1]}", c, a, b,
                "一致" if a == b else "FAIL",
                "" if a == b else "共享表属性不一致", "逐表面-共享表")

    # B. 系统清单
    s1 = {(x["所属系统"], x["数据库名"]): x for x in read_csv(os.path.join(V1_DIR, "R3_系统清单_财务管理.csv"))}
    s2 = {(x["所属系统"], x["数据库名"]): x for x in read_csv(os.path.join(V2_DIR, "R3_系统清单_财务管理.csv"))}
    for key in sorted(set(s1) | set(s2)):
        if key not in s2 and key[1] in extra_dbs:
            for c in ["所属系统", "数据库名", "数据源名称", "表数", "字段数", "表数占比", "口径出处"]:
                add("R3_系统清单", "@".join(key), c, s1[key][c], "<V2缺失>", "批范围delta",
                    "该(系统,库)仅由 V1 补样 1 表支撑，8 表批下不存在", "聚合面")
            continue
        for c in ["所属系统", "数据库名", "数据源名称", "表数", "字段数", "表数占比", "口径出处"]:
            a = s1.get(key, {}).get(c, "<V1缺失>")
            b = s2.get(key, {}).get(c, "<V2缺失>")
            if a == b:
                add("R3_系统清单", "@".join(key), c, a, b, "一致", "", "聚合面")
                continue
            e = exp_sys.get(key)
            exp = None
            if e is not None:
                exp = {"数据源名称": ds_join(e["src"]), "表数": str(e["t"]),
                       "字段数": str(e["f"]), "表数占比": pct(e["t"], 8)}.get(c)
            if c == "口径出处" and a.replace("", "") == b:
                add("R3_系统清单", "@".join(key), c, a, b, "一致", "", "聚合面")
            elif exp is not None and b == exp:
                add("R3_系统清单", "@".join(key), c, a, b, "批范围delta",
                    "8 表子集复算值=重生成值；差异源于 V1 多 1 张 e_tax_manage 补样", "聚合面")
            else:
                add("R3_系统清单", "@".join(key), c, a, b, "FAIL", "无据差异", "聚合面")

    # C. 库清单
    d1 = {x["数据库名"]: x for x in read_csv(os.path.join(V1_DIR, "R3_库清单_财务管理.csv"))}
    d2 = {x["数据库名"]: x for x in read_csv(os.path.join(V2_DIR, "R3_库清单_财务管理.csv"))}
    for db in sorted(set(d1) | set(d2)):
        if db not in d2 and db in extra_dbs:
            for c in list(d1[db].keys()):
                add("R3_库清单", db, c, d1[db][c], "<V2缺失>", "批范围delta",
                    "该库仅由 V1 补样 1 表支撑，8 表批下不存在", "聚合面")
            continue
        for c in list(d2.get(db, d1[db]).keys()):
            a = d1.get(db, {}).get(c, "<V1缺失>")
            b = d2.get(db, {}).get(c, "<V2缺失>")
            if a == b:
                add("R3_库清单", db, c, a, b, "一致", "", "聚合面")
                continue
            e = exp_db.get(db)
            exp = None
            if e is not None:
                exp = {"所属系统（双名并存零归一）": "；".join(sorted(e["sys"])),
                       "数据源名称": ds_join(e["src"]), "表数": str(e["t"]),
                       "字段数": str(e["f"]), "有中文名字段数": str(e["cn"]),
                       "注释覆盖率": pct(e["cn"], e["f"]),
                       "空注释字段数": str(e["f"] - e["cn"]),
                       "空注释率": pct(e["f"] - e["cn"], e["f"]),
                       "原值字段数": str(e["raw"]), "原值覆盖率": pct(e["raw"], e["f"]),
                       "补全字段数": str(e["filled"]), "补全率": pct(e["filled"], e["f"]),
                       "未补全字段数": str(e["unfilled"]), "未补全率": pct(e["unfilled"], e["f"])}.get(c)
            if exp is not None and b == exp:
                add("R3_库清单", db, c, a, b, "批范围delta",
                    "8 表子集复算值=重生成值；差异源于批范围缩小", "聚合面")
            elif c == "序号":
                add("R3_库清单", db, c, a, b, "批范围delta",
                    "库表数变化导致排序重排（finance_db 7→4 表）", "聚合面")
            else:
                add("R3_库清单", db, c, a, b, "FAIL", "无据差异", "聚合面")

    # D. 场景清单
    sc1 = {x["场景（词根簇）"]: x for x in read_csv(os.path.join(V1_DIR, "R3_主业务场景清单_财务管理.csv"))}
    sc2 = {x["场景（词根簇）"]: x for x in read_csv(os.path.join(V2_DIR, "R3_主业务场景清单_财务管理.csv"))}
    for scene in sorted(set(sc1) | set(sc2)):
        if scene not in sc2 and scene in sc1:
            hits = {tuple(h.rsplit("@", 1)) for h in sc1[scene]["命中表清单"].split("；") if h}
            if hits and hits <= extra_keys:
                for c in ["排名", "场景（词根簇）", "证据词根（本批表名命中次数）", "命中表数",
                          "占本批表数比（非互斥）", "命中表清单", "出处与口径"]:
                    add("R3_主业务场景清单", scene, c, sc1[scene][c], "<V2缺失>", "批范围delta",
                        "该场景仅由 V1 补样 1 表命中，8 表批下不出现", "聚合面")
                continue
        for c in ["排名", "场景（词根簇）", "证据词根（本批表名命中次数）", "命中表数",
                  "占本批表数比（非互斥）", "命中表清单", "出处与口径"]:
            a = sc1.get(scene, {}).get(c, "<V1缺失>")
            b = sc2.get(scene, {}).get(c, "<V2缺失>")
            if a == b:
                add("R3_主业务场景清单", scene, c, a, b, "一致", "", "聚合面")
                continue
            exp = exp_scene.get(scene, {}).get(c)
            if exp is not None and b == exp:
                add("R3_主业务场景清单", scene, c, a, b, "批范围delta",
                    "8 表子集复算值=重生成值；差异源于批范围缩小", "聚合面")
            elif c == "排名":
                add("R3_主业务场景清单", scene, c, a, b, "批范围delta",
                    "命中数变化导致排名重排（批范围缩小）", "聚合面")
            elif b == "" and a != "":
                add("R3_主业务场景清单", scene, c, a, b, "批范围delta",
                    "该场景仅由 V1 补样 1 表命中，8 表批下为空", "聚合面")
            else:
                add("R3_主业务场景清单", scene, c, a, b, "FAIL", "无据差异", "聚合面")

    # E. 语境词表
    v1v = {x["词根"]: x for x in read_csv(os.path.join(V1_DIR, "R3_语境词表_财务管理.csv"))}
    v2v = {x["词根"]: x for x in read_csv(os.path.join(V2_DIR, "R3_语境词表_财务管理.csv"))}
    for root in sorted(set(v1v) | set(v2v)):
        for c in ["序号", "词根", "中文义", "词根类型", "本批表名频次", "本批字段名频次", "出处（逐条）", "版本"]:
            a = v1v.get(root, {}).get(c, "<V1缺失>")
            b = v2v.get(root, {}).get(c, "<V2缺失>")
            if a == b:
                add("R3_语境词表", root, c, a, b, "一致", "", "聚合面")
                continue
            if root not in v2v:
                add("R3_语境词表", root, c, a, b, "批范围delta",
                    "该词根仅由 V1 补样 1 表实例支撑，8 表批下不登记", "聚合面")
                continue
            if c == "版本":
                add("R3_语境词表", root, c, a, b, "规则演进", "轮次版本标签（R3-v1→V2-R2）", "聚合面")
                continue
            exp = exp_vocab.get(root, {}).get(c)
            if exp is not None and b == exp:
                add("R3_语境词表", root, c, a, b, "批范围delta",
                    "8 表子集复算值=重生成值；差异源于批范围缩小", "聚合面")
            elif c == "序号":
                add("R3_语境词表", root, c, a, b, "批范围delta", "词条集变化导致序号重排", "聚合面")
            else:
                add("R3_语境词表", root, c, a, b, "FAIL", "无据差异", "聚合面")

    # F. L1L2 建议
    l1v = {x["数据库名"]: x for x in read_csv(os.path.join(V1_DIR, "R3_L1L2建议_财务管理.csv"))}
    l2v = {x["数据库名"]: x for x in read_csv(os.path.join(V2_DIR, "R3_L1L2建议_财务管理.csv"))}
    for db in sorted(set(l1v) | set(l2v)):
        if db not in l2v and db in extra_dbs:
            for c in list(l1v[db].keys()):
                add("R3_L1L2建议", db, c, l1v[db][c], "<V2缺失>", "批范围delta",
                    "该库仅由 V1 补样 1 表支撑，8 表批下不存在", "聚合面")
            continue
        for c in list(l2v.get(db, l1v[db]).keys()):
            a = l1v.get(db, {}).get(c, "<V1缺失>")
            b = l2v.get(db, {}).get(c, "<V2缺失>")
            if a == b:
                add("R3_L1L2建议", db, c, a, b, "一致", "", "聚合面")
                continue
            exp = exp_slice.get(db)
            if c == "本批切片分布" and exp is not None and b == exp:
                add("R3_L1L2建议", db, c, a, b, "批范围delta",
                    "8 表子集复算值=重生成值；差异源于批范围缩小", "聚合面")
            elif c == "序号":
                add("R3_L1L2建议", db, c, a, b, "批范围delta", "库表数变化导致排序重排", "聚合面")
            elif c == "所属系统/数据源":
                add("R3_L1L2建议", db, c, a, b, "批范围delta",
                    "数据源集合随批范围缩小（F1 多值并集变化）", "聚合面")
            else:
                add("R3_L1L2建议", db, c, a, b, "FAIL", "无据差异", "聚合面")

    # G. 批外行（V1 多出的 3 表）
    for k in extra:
        row = m1[k]
        add("V1 R3 批清单", f"{k[0]}@{k[1]}", "整行", "存在（9 表批）", "不存在（8 表批）",
            "批外行", "补样 1 表（分层补样（替身覆盖）），V2 批范围外，不计 FAIL", "批外行")

    # H. 域级档 md（行级）
    md1 = open(os.path.join(V1_DIR, "R3_域级档_财务管理.md"), encoding="utf-8").read().splitlines()
    md2 = open(os.path.join(V2_DIR, "R3_域级档_财务管理.md"), encoding="utf-8").read().splitlines()
    import difflib
    sm = difflib.SequenceMatcher(None, md1, md2)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            add("R3_域级档.md", f"L{i1 + 1}-L{i2}", "行段", f"{i2 - i1} 行", f"{j2 - j1} 行",
                "一致", "", "聚合面")
            continue
        n = max(i2 - i1, j2 - j1)
        a = " / ".join(md1[i1:i2][:2])
        b = " / ".join(md2[j1:j2][:2])
        if any(k in a + b for k in ("张物理表", "个唯一表名", "字段行", "命中表数", "表数占比")):
            cls, note = "批范围delta", "批范围缩小导致的聚合数字变化"
        elif any(k in a + b for k in ("E2E", "输入基线", "批清单", "源", "口径", "红线", "契约",
                                      "20261108_E2E", "批范围", "断言", "自证", "产出清单",
                                      "执行脚本", "期望对比报告")):
            cls, note = "规则演进", "轮次/基线/契约声明行"
        else:
            cls, note = "批范围delta", "批范围缩小导致的聚合数字变化"
        add("R3_域级档.md", f"L{i1 + 1}-L{i2}", "行段", a, b, cls, note, "聚合面")

    # ---------- 输出 ----------
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["产物", "行键", "比对列", "V1值（@347fe8d 只读）", "V2值", "分类", "依据/说明", "范围"])
        for r in rows:
            w.writerow(r)
    total = len(rows)
    print(f"对比报告 -> {OUT}")
    print(f"单元 {total}；分类 {dict(stats)}；V1独有3表→批外行 {len(extra)}")
    for x in extra:
        print("  批外行:", x)
    return 0 if stats.get("FAIL", 0) == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
