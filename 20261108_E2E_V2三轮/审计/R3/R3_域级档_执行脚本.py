#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S0 域级档（汇率＋税＋付款用途族 8 表·补样前正本）

输入基线：R3_批清单.csv @c6d34cb（8 表，md5=4a48c8f4，族切）
          域原始输入件 财务管理域_全量输入.xlsx @4884c9b
          只读：环节3-4 画像 @6ab0e78；环节5 L3 @8882119
规则版本：K16@49db911
口径：V3.1 D8 四清单＋L1/L2 建议（库级唯一出口）；数据源名称 F1 多值「；」并列
红线：只剖析不判业务性；源值零改写；E11 只读；V1 R2 产物零改动。
批范围：V2 批＝V1 R3 补样前正本 8 表；V1 R3 S0 为 9 表（+1 替身补样），差异按「批外行」登记。
对照源：20261108_E2E_V2三轮/输入/V1锁定对照/R3/ @c792b92（禁读 V1 工作树）。
"""
import collections
import csv
import os
import re

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
BATCH = os.path.join(TASK, "输入/R3_批清单.csv")
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
PROF = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
L3 = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_财务管理.csv")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
OUT_DIR = os.path.join(TASK, "产物/R3")
AUD_DIR = os.path.join(TASK, "审计/R3")

RULE_VERSION = "K16@49db911"
BASE_COMMIT = "c6d34cb"
SRC_COMMIT = "4884c9b"
EXPECTED_N = 8
EXPECTED_FIELDS = 194   # 8 表字段合计（V1 9 表 211 减补样 1 表 17）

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
VOCAB_VERSION = "V2-R3 机械复算（2026-11-08）"


def read_csv(p):
    with open(p, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    # 源批清单含双 BOM：统一表头键（只影响首列「序号」）
    if rows and any(k.startswith("﻿") for k in rows[0]):
        fixed = []
        for r in rows:
            fixed.append({k.lstrip("﻿"): v for k, v in r.items()})
        return fixed
    return rows


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def pct(a, b):
    return f"{a / b * 100:.2f}%" if b else "0.00%"


def load_source():
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    inv = collections.OrderedDict()
    field_rows = 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        field_rows += 1
        name, cn, fname, fcn, stype, src, db = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        key = (name, db)
        if key not in inv:
            inv[key] = {"cn": cn, "stype": stype, "cn_set": set(), "src_set": set(),
                        "fields": [], "src": collections.Counter()}
        inv[key]["fields"].append((fname, fcn, r[8]))
        inv[key]["cn_set"].add(cn)
        inv[key]["src"][src] += 1
        inv[key]["src_set"].add(src)
    wb.close()
    return inv, field_rows


def load_profile():
    return {(x["表英文名称"], x["数据库名"]): x for x in read_csv(PROF)}


def load_k05():
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    ws = wb["数据库L1L2建议"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]:
            out[r[0]] = r
    wb.close()
    return out


def ds_join(counter):
    """F1 裁定：数据源名称多值「；」并列（频次降序，再字典序）。"""
    return "；".join(v for v, _ in sorted(counter.items(), key=lambda x: (-x[1], x[0])))


def build():
    batch = read_csv(BATCH)
    keys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    inv, field_rows = load_source()
    prof = load_profile()
    l3rows = read_csv(L3)
    k05 = load_k05()

    assert len(keys) == EXPECTED_N and len(set(keys)) == EXPECTED_N, f"批表数应={EXPECTED_N}"
    missing = [k for k in keys if k not in inv]
    if missing:
        raise SystemExit(f"批清单键不在源中: {missing}")
    for k, row in zip(keys, batch):
        assert k in prof, f"批表不在已 PASS 画像: {k}"
        assert int(row["字段数"]) == len(inv[k]["fields"]), f"字段数不符: {k}"
        assert row["所属系统"] == prof[k]["所属系统"], f"所属系统与画像不符: {k}"
    total_fields = sum(len(inv[k]["fields"]) for k in keys)
    assert total_fields == EXPECTED_FIELDS, f"批字段数应={EXPECTED_FIELDS} 实得={total_fields}"

    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(AUD_DIR, exist_ok=True)

    # ① 系统清单：所属系统 × 库 × 数据源（F1 多值并列）
    g = collections.OrderedDict()
    for k in keys:
        grp = (prof[k]["所属系统"], k[1])
        g.setdefault(grp, {"tables": 0, "fields": 0, "src": collections.Counter()})
        g[grp]["tables"] += 1
        g[grp]["fields"] += len(inv[k]["fields"])
        g[grp]["src"].update(inv[k]["src"])
    sysrows = []
    for i, (grp, v) in enumerate(sorted(g.items(), key=lambda kv: (-kv[1]["tables"], kv[0])), 1):
        sysrows.append([i, grp[0], grp[1], ds_join(v["src"]), v["tables"], v["fields"],
                        pct(v["tables"], len(keys)),
                        "环节3-4_表画像_财务管理.csv@6ab0e78（QC PASS，只读）；双名并存零归一；数据源名称多值「；」并列（F1）"])
    write_csv(os.path.join(OUT_DIR, "R3_系统清单_财务管理.csv"),
              ["序号", "所属系统", "数据库名", "数据源名称", "表数", "字段数", "表数占比", "口径出处"],
              sysrows)

    # ② 库清单
    g2 = collections.OrderedDict()
    for k in keys:
        db = k[1]
        d = g2.setdefault(db, {"tables": 0, "fields": 0, "cn": 0, "raw": 0, "filled": 0,
                               "unfilled": 0, "sys": set(), "src": collections.Counter()})
        d["tables"] += 1
        d["sys"].add(prof[k]["所属系统"])
        d["src"].update(inv[k]["src"])
        for _, fcn, fsrc in inv[k]["fields"]:
            d["fields"] += 1
            if fcn not in (None, ""):
                d["cn"] += 1
            if fsrc == "原值":
                d["raw"] += 1
            elif fsrc == "未补全":
                d["unfilled"] += 1
            else:
                d["filled"] += 1
    dbrows = []
    for i, (db, v) in enumerate(sorted(g2.items(), key=lambda kv: (-kv[1]["tables"], kv[0])), 1):
        dbrows.append([i, db, "；".join(sorted(v["sys"])), ds_join(v["src"]),
                       v["tables"], v["fields"], v["cn"], pct(v["cn"], v["fields"]),
                       v["fields"] - v["cn"], pct(v["fields"] - v["cn"], v["fields"]),
                       v["raw"], pct(v["raw"], v["fields"]),
                       v["filled"], pct(v["filled"], v["fields"]),
                       v["unfilled"], pct(v["unfilled"], v["fields"])])
    write_csv(os.path.join(OUT_DIR, "R3_库清单_财务管理.csv"),
              ["序号", "数据库名", "所属系统（双名并存零归一）", "数据源名称", "表数", "字段数",
               "有中文名字段数", "注释覆盖率", "空注释字段数", "空注释率",
               "原值字段数", "原值覆盖率", "补全字段数", "补全率", "未补全字段数", "未补全率"],
              dbrows)

    # ③ 主业务场景清单（词根簇，非互斥）
    scene_rows = []
    union = set()
    for rank, (scene, roots) in enumerate(SCENES, 1):
        hit, ev = [], collections.Counter()
        for k in keys:
            m = sorted(tokens(k[0]) & roots)
            if m:
                hit.append(f"{k[0]}@{k[1]}")
                for x in m:
                    ev[x] += 1
                union.add(k)
        scene_rows.append({"rank": rank, "scene": scene, "ev": ev, "hit": hit, "n": len(hit)})
    scene_rows.sort(key=lambda x: (-x["n"], x["rank"]))
    out = []
    for i, x in enumerate([x for x in scene_rows if x["n"] > 0], 1):
        out.append([i, x["scene"], "；".join(f"{a}×{b}" for a, b in x["ev"].most_common()),
                    x["n"], pct(x["n"], len(keys)), "；".join(x["hit"]),
                    "本批表英文名词根；词根义见 R3_语境词表_财务管理.csv；非互斥计数"])
    write_csv(os.path.join(OUT_DIR, "R3_主业务场景清单_财务管理.csv"),
              ["排名", "场景（词根簇）", "证据词根（本批表名命中次数）", "命中表数",
               "占本批表数比（非互斥）", "命中表清单", "出处与口径"], out)

    # ④ 语境词表
    dict_map = {}
    with open(DICT, encoding="utf-8-sig") as f:
        for lineno, row in enumerate(csv.DictReader(f), start=2):
            dict_map[row["词根"].upper()] = (lineno, row)
    tname_freq, fname_freq = collections.Counter(), collections.Counter()
    field_cn = collections.defaultdict(list)
    table_cn_by_root = collections.defaultdict(list)
    for k in keys:
        tname_freq.update(tokens(k[0]))
        if inv[k]["cn"]:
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

    entries = []
    for root, (lineno, row) in dict_map.items():
        if root not in roots:
            continue
        base = re.split(r"[（(:：\s]", row["中文名"])[0].strip()
        v = verified(root, base) if base else None
        if not v:
            continue
        entries.append([root, row["中文名"], "词根词典（财务管理）",
                        tname_freq[root], fname_freq[root],
                        f"词根词典_财务管理.csv:第{lineno}行（词根={row['词根']}，中文名={row['中文名']}，"
                        f"频率={row['频率']}，样本字段={row['样本字段']}）；{v}",
                        "词典v1（2026-11-06）"])
    have = {e[0].upper() for e in entries}
    for root, term in CORE_GLOSS.items():
        if root in have or root not in roots:
            continue
        v = verified(root, term)
        if not v:
            continue
        entries.append([root, term, "域核心词根（本批实例核实）",
                        tname_freq[root], fname_freq[root], v, VOCAB_VERSION])
    entries.sort(key=lambda e: (-(e[3] + e[4]), e[2] != "词根词典（财务管理）", e[0]))
    vocabrows = [[i] + e for i, e in enumerate(entries, 1)]
    write_csv(os.path.join(OUT_DIR, "R3_语境词表_财务管理.csv"),
              ["序号", "词根", "中文义", "词根类型", "本批表名频次", "本批字段名频次",
               "出处（逐条）", "版本"], vocabrows)

    # ⑤ L1/L2 建议（库级唯一出口）
    per = collections.defaultdict(collections.Counter)
    inst2row = {}
    for x in l3rows:
        for t in x["物理表（表名@库）"].split("：", 1)[-1].split("；"):
            t = t.strip()
            if "@" in t:
                n, d = t.rsplit("@", 1)
                per[d][x["结论对象归属（L1/L2/L2-1）"]] += 1
                inst2row[(n, d)] = x
    batch_db = collections.defaultdict(list)
    for k in keys:
        batch_db[k[1]].append(k)
    l1rows = []
    for i, db in enumerate(sorted(batch_db, key=lambda d: (-len(batch_db[d]), d)), 1):
        krow = k05.get(db)
        l1 = krow[3] if krow and krow[3] else ""
        desc = krow[5] if krow and krow[5] else ""
        dist = collections.Counter({a: b for a, b in per[db].items() if a != "—"})
        if l1:
            dist = collections.Counter({a: b for a, b in dist.items() if a.split("/")[0] == l1})
        l2, conf, ev = "", "无证据", ""
        if dist:
            top, topn = sorted(dist.items(), key=lambda x: (-x[1], x[0]))[0]
            tie = sum(1 for v in dist.values() if v == topn) > 1
            parts = top.split("/")
            l2 = parts[1] if len(parts) >= 2 else ""
            ratio = topn / sum(dist.values())
            conf = (f"高（众数{ratio * 100:.1f}%）" if ratio >= 0.5
                    else f"中（众数{ratio * 100:.1f}%，多义）" if ratio >= 0.25
                    else f"低（众数{ratio * 100:.1f}%，多义）")
            if tie:
                conf += "；并列取字典序"
            ev = "；".join(f"{a} {b}（{pct(b, sum(dist.values()))}）" for a, b in dist.most_common())
        slice_dist = collections.Counter()
        for k in batch_db[db]:
            slice_dist[inst2row[k]["结论对象归属（L1/L2/L2-1）"]] += 1
        _src = collections.Counter()
        for _k in batch_db[db]:
            _src.update(inv[_k]["src"])
        l1rows.append([i, db, ds_join(_src),
                       "财务系统部", l1, l2, conf, desc,
                       "编目K05《数据库L1L2建议》沿用（L1）+ 本域环节5 L3归位复算（L2）",
                       f"全域该库业务实例 {sum(dist.values())}：{ev}",
                       f"本批切片 {len(batch_db[db])} 表：" +
                       "；".join(f"{a} {b}" for a, b in slice_dist.most_common()),
                       "库级归属唯一出口（V3.1 D8）；不另出第二份 L1/L2 建议"])
    write_csv(os.path.join(OUT_DIR, "R3_L1L2建议_财务管理.csv"),
              ["序号", "数据库名", "所属系统/数据源", "部门线索", "建议L1", "建议L2", "L2置信度",
               "数据库描述", "来源", "全域L3归位证据", "本批切片分布", "口径"], l1rows)

    # 报告
    db_dist = collections.Counter(k[1] for k in keys)
    vocab_type = collections.Counter(r[3] for r in vocabrows)
    L = []
    L.append("# 财务管理域 · S0 域级档（E2E-V2 第3轮：汇率＋税＋付款用途族 8 表·补样前正本）")
    L.append("")
    L.append(f"- **规则版本**：{RULE_VERSION}")
    L.append(f"- **输入基线（批清单）**：`20261108_E2E_V2三轮/输入/R3_批清单.csv` @{BASE_COMMIT}（族切 8 表，md5=4a48c8f4）")
    L.append(f"- **输入基线（域原始输入件）**：`20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx` @{SRC_COMMIT}")
    L.append("- **只读对照基线（E11）**：环节3-4 画像 @6ab0e78；环节5 L3 @8882119；V1 R3 S0 六件 @347fe8d")
    L.append("- **口径**：V3.1 D8 四清单＋L1/L2 建议（库级唯一出口）；数据源名称按 F1 多值「；」并列")
    L.append("- **V3.2 契约**：S0 标准产物＋自证件（机械面全绿）＋期望对比报告（vs V1 R3 S0，三桶＋批外行）")
    L.append("- **红线**：只剖析不判业务性；源值零改写；E11 只读")
    L.append("")
    L.append("## 1. 批清单口径")
    L.append("")
    L.append(f"- 批清单由基线包给定（族切，非本席抽样）：**{len(keys)} 张物理表 / "
             f"{len({k[0] for k in keys})} 个唯一表名 / {len(db_dist)} 个数据库**，字段行 **{total_fields}**。")
    L.append("- 本批无跨库同名族（8 表 8 唯一表名），聚焦汇率/税/付款用途三族。")
    L.append("- **批范围说明**：V2 R3 批＝补样前正本 8 表；V1 R3 S0 按 9 表产出（347fe8d 补样 +1 张 e_tax_manage 表）。"
             "与 V1 对照时 1 表登记为「批外行」，不计 FAIL。")
    L.append("")
    L.append("| 数据库名 | 表数 | 字段数 |")
    L.append("|---|---|---|")
    for d in sorted(db_dist, key=lambda d: (-db_dist[d], d)):
        L.append(f"| {d} | {db_dist[d]} | {sum(len(inv[k]['fields']) for k in keys if k[1] == d)} |")
    L.append("")
    L.append("## 2. 四清单")
    L.append("")
    L.append(f"### 2.1 系统清单（{len(sysrows)} 行；双名并存零归一；数据源 F1 并列）")
    L.append("")
    L.append("| 序号 | 所属系统 | 数据库名 | 数据源名称 | 表数 | 字段数 | 表数占比 |")
    L.append("|---|---|---|---|---|---|---|")
    for r in sysrows:
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} |")
    L.append("")
    L.append(f"### 2.2 库清单（{len(dbrows)} 行）")
    L.append("")
    L.append("| 序号 | 数据库名 | 表数 | 字段数 | 注释覆盖率 | 原值覆盖率 | 补全率 |")
    L.append("|---|---|---|---|---|---|---|")
    for r in dbrows:
        L.append(f"| {r[0]} | {r[1]} | {r[4]} | {r[5]} | {r[7]} | {r[11]} | {r[13]} |")
    L.append("")
    L.append("### 2.3 主业务场景清单（词根簇分布，非互斥，只列分布不下业务判定）")
    L.append("")
    L.append("| 排名 | 场景（词根簇） | 证据词根 | 命中表数 | 占比 |")
    L.append("|---|---|---|---|---|")
    for r in out:
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")
    L.append("")
    L.append(f"### 2.4 语境词表（{len(vocabrows)} 条；逐条带出处）")
    L.append("")
    L.append("| 词根类型 | 条数 |")
    L.append("|---|---|")
    for k, v in vocab_type.most_common():
        L.append(f"| {k} | {v} |")
    L.append("")
    L.append("## 3. L1/L2 建议（库级归属唯一出口）")
    L.append("")
    L.append("| 序号 | 数据库名 | 建议L1 | 建议L2 | L2置信度 | 本批切片分布 |")
    L.append("|---|---|---|---|---|---|")
    for r in l1rows:
        L.append(f"| {r[0]} | {r[1]} | {r[4]} | {r[5]} | {r[6]} | {r[10]} |")
    L.append("")
    L.append("## 4. 断言与自证")
    L.append("")
    L.append("自证件：`审计/R3/R3_自证件_断言输出.md`（独立复算）；对比报告：`产物/R3/R3_期望对比报告_财务管理.csv`（vs V1 R3 S0，三桶＋批外行）。")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("python3 20261108_E2E_V2三轮/审计/R3/R3_域级档_断言.py")
    L.append("```")
    L.append("")
    L.append("## 5. 产出清单")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("|---|---|")
    L.append("| `产物/R3/R3_系统清单_财务管理.csv` | 四清单① |")
    L.append("| `产物/R3/R3_库清单_财务管理.csv` | 四清单② |")
    L.append("| `产物/R3/R3_主业务场景清单_财务管理.csv` | 四清单③ |")
    L.append("| `产物/R3/R3_语境词表_财务管理.csv` | 四清单④ |")
    L.append("| `产物/R3/R3_L1L2建议_财务管理.csv` | 库级归属唯一出口 |")
    L.append("| `产物/R3/R3_域级档_财务管理.md` | 本报告 |")
    L.append("| `产物/R3/R3_期望对比报告_财务管理.csv` | vs V1 R3 S0（三桶＋批外行） |")
    L.append("| `审计/R3/R3_域级档_执行脚本.py` | 构建脚本（全量可复跑） |")
    L.append("| `审计/R3/R3_域级档_断言.py` | 独立断言脚本 |")
    L.append("| `审计/R3/R3_自证件_断言输出.md` | 自证件（断言输出＋预算线） |")
    L.append("")
    with open(os.path.join(OUT_DIR, "R3_域级档_财务管理.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))

    print(f"R3 S0 build OK: tables={len(keys)} names={len({k[0] for k in keys})} "
          f"dbs={len(db_dist)} fields={total_fields}")
    print(f"  系统 {len(sysrows)} / 库 {len(dbrows)} / 场景 {len(out)} / 语境 {len(vocabrows)} / L1L2 {len(l1rows)}")
    print(f"  场景命中并集={len(union)}")
    return len(keys), total_fields, len(union)


if __name__ == "__main__":
    build()
