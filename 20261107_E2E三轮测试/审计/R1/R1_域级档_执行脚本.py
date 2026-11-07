#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SS-01 域级档 S0 · E2E 第1轮校准批（费用凭证族）执行脚本

输入基线：20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx @4884c9b
批清单源：20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv @8882119
规则版本：K16@49db911
口径：V3.1 D8 —— 域级档四清单 + L1/L2 建议（库级归属唯一出口）
红线：只剖析不判业务性；源值零改写；已 PASS 产物只读（E11）。
"""
import collections
import csv
import os
import re

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
SRC = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
L3 = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv")
PROF = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_财务管理.csv")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
IN_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/输入")
OUT_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/产物/R1")

BASE_INPUT_COMMIT = "4884c9b"
BASE_L3_COMMIT = "8882119"
RULE_VERSION = "K16@49db911"
SAMPLE_N = 50
# 分层补样（军师 MUL-106 回执·catalog-lead 2026-11-07 18:43 派发）：
# append-only，不重切；补唯一 A 级行（T1×A 变异格）与跨库强证据面，50→56。
APPEND_SAMPLE = [
    ("STA_REPORT_GROUP_HQ_FEE", "RETAIL_FRA", "30"),
    ("STA_REPORT_GROUP_HQ_FEE", "RETAIL_FRA_NB", "30"),
    ("STA_REPORT_GROUP_HQ_FEE", "retail_nc", "30"),
    ("STA_SOURCE_BUSINESS_FEE", "RETAIL_FRA", "20"),
    ("STA_SOURCE_BUSINESS_FEE", "RETAIL_FRA_NB", "105"),
    ("STA_SOURCE_BUSINESS_FEE", "retail_nc", "165"),
]
EXPECTED_N = SAMPLE_N + len(APPEND_SAMPLE)
VOCAB_VERSION = "R1-v1（2026-11-07）"

SCENES = [
    ("费用凭证与费用类报表", {"FEE", "AFEE", "BFEE", "EXPENSES", "EXPENSE"}),
    ("统计基础表与报表汇总", {"STA", "STATS", "RSV", "RESERVED", "REPORT", "BI"}),
    ("调整项、快照与数据层", {"SNAP", "ADJUST", "DATA", "SOURCE"}),
    ("核对与审核", {"CHECK", "REVIEW"}),
    ("总部支持费用", {"HQ", "SUPPORT"}),
    ("营业收支与销售现金", {"BIZ", "BUSINESS", "REVENUES", "SALES", "CASH", "FOREIGN", "OTHER"}),
    ("组织职能与分区", {"AREA", "BRAND", "FUN", "PART"}),
    ("直接人工与投资观测", {"ARTIFICIAL", "DIRECT", "INVEST", "REALTIME"}),
    ("费用分摊", {"SHARE"}),
    ("费用管理口径", {"MANAGE", "BEFORE"}),
]


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def pct(a, b):
    return f"{a / b * 100:.2f}%" if b else "0.00%"


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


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
        fcn_src = r[8]
        key = (name, db)
        if key not in inv:
            inv[key] = {"cn": cn, "src": src, "stype": stype, "db": db,
                        "cn_set": set(), "src_set": set(), "fields": []}
        inv[key]["fields"].append((fname, fcn, fcn_src))
        inv[key]["cn_set"].add(cn)
        inv[key]["src_set"].add(src)
    wb.close()
    return inv, field_rows


def load_l3():
    rows = list(csv.DictReader(open(L3, encoding="utf-8-sig")))
    inst2row = {}
    for x in rows:
        body = x["物理表（表名@库）"].split("：", 1)[-1]
        for t in body.split("；"):
            t = t.strip()
            if "@" in t:
                n, d = t.rsplit("@", 1)
                inst2row[(n, d)] = x
    return rows, inst2row


def load_profile():
    prof = {}
    for x in csv.DictReader(open(PROF, encoding="utf-8-sig")):
        prof[(x["表英文名称"], x["数据库名"])] = x
    return prof


def load_k05():
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    ws = wb["数据库L1L2建议"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]:
            out[r[0]] = r
    wb.close()
    return out


def build_batch(inv, l3rows, inst2row):
    hit = [x for x in l3rows if "费用凭证" in (x["匹配结论L3对象"] or "")]
    cand = set()
    for x in hit:
        body = x["物理表（表名@库）"].split("：", 1)[-1]
        for t in body.split("；"):
            t = t.strip()
            if "@" in t:
                n, d = t.rsplit("@", 1)
                cand.add((n, d))
    cand_sorted = sorted(cand)
    seed = cand_sorted[:SAMPLE_N]
    seed_names = {n for n, _ in seed}
    base_batch = sorted([k for k in inv if k[0] in seed_names])
    # append-only 补样：原批序不动，6 张按派发顺序追加；不重切、不重排
    append_keys = [(n, d) for n, d, _ in APPEND_SAMPLE]
    for k in append_keys:
        assert k in inv, f"补样表不在源目录: {k}"
        assert k not in set(base_batch), f"补样表与原批重复，违反 append-only: {k}"
    batch = base_batch + append_keys
    meta = {
        "hit_rows": len(hit),
        "cand_instances": len(cand),
        "cand_names": len({n for n, _ in cand}),
        "seed": seed,
        "expanded": len(base_batch),
        "added": [k for k in base_batch if k not in set(seed)],
        "seed_names": seed_names,
        "append": {k: row_no for (k, row_no) in
                   zip(append_keys, [r for _, _, r in APPEND_SAMPLE])},
        "base_batch": base_batch,
    }
    return batch, meta


def build_batch_csv(batch, inv, prof, inst2row, meta):
    seed = set(meta["seed"])
    rows = []
    for i, key in enumerate(batch, 1):
        n, d = key
        x = inst2row.get(key, {})
        if key in meta["append"]:
            mode = "分层补样（校准）"
            row_no = meta["append"][key]
            assert x.get("序号") == row_no, f"补样来源序号不符: {key} 期望{row_no} 实得{x.get('序号')}"
        else:
            mode = "前50直取" if key in seed else "同族扩展"
            row_no = x.get("序号", "")
        rows.append([
            i, n, d, inv[key]["cn"], inv[key]["src"], inv[key]["stype"],
            len(inv[key]["fields"]),
            prof[key]["所属系统"],
            mode,
            row_no,
            x.get("匹配结论L3对象", ""),
            x.get("结论对象归属（L1/L2/L2-1）", ""),
            x.get("匹配通道", ""),
        ])
    write_csv(
        os.path.join(IN_DIR, "R1_批清单.csv"),
        ["序号", "表英文名称", "数据库名", "表中文名称", "数据源名称", "数据源类型",
         "字段数", "所属系统", "抽样纳入方式", "来源环节5序号", "匹配结论L3对象",
         "结论对象归属（L1/L2/L2-1）", "匹配通道"],
        rows,
    )
    return rows


def build_system_list(batch, inv, prof):
    g = collections.OrderedDict()
    for key in batch:
        sysname = prof[key]["所属系统"]
        db = key[1]
        src = inv[key]["src"]
        k = (sysname, db, src)
        g.setdefault(k, {"tables": 0, "fields": 0})
        g[k]["tables"] += 1
        g[k]["fields"] += len(inv[key]["fields"])
    rows = []
    for i, (k, v) in enumerate(sorted(g.items(), key=lambda kv: (-kv[1]["tables"], kv[0])), 1):
        rows.append([i, k[0], k[1], k[2], v["tables"], v["fields"],
                     pct(v["tables"], len(batch)),
                     "环节3-4_表画像_财务管理.csv@6ab0e78（QC PASS，只读）逐表所属系统；双名并存零归一"])
    write_csv(
        os.path.join(OUT_DIR, "R1_系统清单_财务管理.csv"),
        ["序号", "所属系统", "数据库名", "数据源名称", "表数", "字段数", "表数占比", "口径出处"],
        rows,
    )
    return rows


def build_db_list(batch, inv, prof):
    g = collections.OrderedDict()
    for key in batch:
        db = key[1]
        g.setdefault(db, {"tables": 0, "fields": 0, "cn": 0, "raw": 0, "filled": 0,
                          "unfilled": 0, "sys": set(), "src": set()})
        d = g[db]
        d["tables"] += 1
        d["sys"].add(prof[key]["所属系统"])
        d["src"].add(inv[key]["src"])
        for _, fcn, fsrc in inv[key]["fields"]:
            d["fields"] += 1
            if fcn not in (None, ""):
                d["cn"] += 1
            if fsrc == "原值":
                d["raw"] += 1
            elif fsrc == "未补全":
                d["unfilled"] += 1
            else:
                d["filled"] += 1
    rows = []
    for i, (db, v) in enumerate(sorted(g.items(), key=lambda kv: (-kv[1]["tables"], kv[0])), 1):
        rows.append([
            i, db, "；".join(sorted(v["sys"])), "；".join(sorted(v["src"])),
            v["tables"], v["fields"], v["cn"], pct(v["cn"], v["fields"]),
            v["fields"] - v["cn"], pct(v["fields"] - v["cn"], v["fields"]),
            v["raw"], pct(v["raw"], v["fields"]),
            v["filled"], pct(v["filled"], v["fields"]),
            v["unfilled"], pct(v["unfilled"], v["fields"]),
        ])
    write_csv(
        os.path.join(OUT_DIR, "R1_库清单_财务管理.csv"),
        ["序号", "数据库名", "所属系统（双名并存零归一）", "数据源名称", "表数", "字段数",
         "有中文名字段数", "注释覆盖率", "空注释字段数", "空注释率",
         "原值字段数", "原值覆盖率", "补全字段数", "补全率", "未补全字段数", "未补全率"],
        rows,
    )
    return rows


def build_scene_list(batch, inv):
    rows = []
    union = set()
    for rank, (scene, roots) in enumerate(SCENES, 1):
        hit = []
        evidences = collections.Counter()
        for key in batch:
            toks = tokens(key[0])
            matched = sorted(toks & roots)
            if matched:
                hit.append(f"{key[0]}@{key[1]}")
                for m in matched:
                    evidences[m] += 1
                union.add(key)
        rows.append({
            "rank": rank, "scene": scene, "roots": roots,
            "ev": evidences, "hit": hit,
            "n": len(hit),
        })
    rows.sort(key=lambda x: (-x["n"], x["rank"]))
    out = []
    for i, x in enumerate(rows, 1):
        ev = "；".join(f"{k}×{v}" for k, v in x["ev"].most_common())
        out.append([i, x["scene"], ev, x["n"], pct(x["n"], len(batch)),
                    "；".join(x["hit"]),
                    "本批表英文名词根；词根义见 R1_语境词表_财务管理.csv；非互斥计数"])
    write_csv(
        os.path.join(OUT_DIR, "R1_主业务场景清单_财务管理.csv"),
        ["排名", "场景（词根簇）", "证据词根（本批表名命中次数）", "命中表数",
         "占本批表数比（非互斥）", "命中表清单", "出处与口径"],
        out,
    )
    return out, union


def primary_scene(batch):
    assign = collections.OrderedDict()
    for key in batch:
        toks = tokens(key[0])
        best = None
        for idx, (scene, roots) in enumerate(SCENES):
            m = sorted(toks & roots)
            score = len(m)
            if score == 0:
                continue
            cand = (score, -idx, scene)
            if best is None or cand > best:
                best = cand
        assign[key] = best[2] if best else "未命中"
    return assign


# 域核心词根表：仅登记中文义无歧义、且下方逐条以本批实例＋覆盖率机械核实的词根。
# 不在本表且未收于《词根词典_财务管理.csv》的词根不登记（防未验证同义词污染）。
CORE_GLOSS = {
    "FEE": "费用", "BFEE": "B类费用", "AFEE": "A类费用", "EXPENSES": "费用",
    "HQ": "总部", "SHARE": "分摊", "SNAP": "快照", "CHECK": "核对", "REVIEW": "审核",
    "ADJUST": "调整", "ARTIFICIAL": "人工", "INVEST": "投资", "FOREIGN": "对外",
    "CASH": "现金", "RESERVED": "预留", "BRAND": "品牌", "ZONE": "大区",
    "SUPPORT": "支持", "REPORT": "报表", "STA": "统计", "STATS": "统计", "RSV": "报表",
    "DATA": "数据", "SOURCE": "来源", "NAME": "名称", "ID": "主键", "TYPE": "类型",
    "COST": "成本", "SALES": "销售", "REVENUES": "营业外", "BUSINESS": "营业",
    "MANAGE": "管理费用", "BEFORE": "分摊前", "OTHER": "其他", "CODE": "编码",
    "AMOUNT": "金额", "TIME": "时间", "SHOP": "店铺", "PART": "职能", "FUN": "职能",
    "AREA": "地区", "DIRECT": "直接", "REALTIME": "实时", "BIZ": "业务",
}


def _verified_entry(root, term, field_cn, table_cn_by_root):
    """机械核实：返回（出处文本, 字段实例数, 覆盖率）或 None。"""
    inst = field_cn.get(root, [])
    if inst:
        hit = [x for x in inst if term in x[2]]
        if hit:
            t, f, cn = hit[0]
            return (f"本批字段注释核实：含词根{root}的{len(inst)}个字段中{len(hit)}个中文名含「{term}」"
                    f"（{len(hit) / len(inst) * 100:.1f}%）；实例 {t}.{f}“{cn}”",
                    len(inst), len(hit) / len(inst))
    tinst = table_cn_by_root.get(root, [])
    if tinst:
        hit = [x for x in tinst if term in x[2]]
        if hit:
            t, d, cn = hit[0]
            return (f"本批表中文名核实：含词根{root}的{len(tinst)}张表中{len(hit)}张中文名含「{term}」"
                    f"（{len(hit) / len(tinst) * 100:.1f}%）；实例 {t}@{d}“{cn}”",
                    0, len(hit) / len(tinst))
    return None


def _term_present(term, names):
    """词典义在本批实例中的显式核实：清理括注后，义项须原样出现于≥1 个实例中文名。"""
    base = re.split(r"[（(:：\s]", term)[0].strip()
    if len(base) < 2:
        return False
    return any(base in cn for cn in names)


def build_context_vocab(batch, inv):
    """语境词表：词根→中文义，逐条带出处。

    来源二选一，均逐条可独立复核：
      P1《词根词典_财务管理.csv》权威条目（定位到行号）；
      P2 域核心词根表 CORE_GLOSS，且以本批字段/表中文名实例＋覆盖率机械核实（核实不通过则不登记）。
    不做同义词合并：一词根只登记一个已核实中文义。
    """
    dict_map = {}
    with open(DICT, encoding="utf-8-sig") as f:
        for lineno, row in enumerate(csv.DictReader(f), start=2):
            dict_map[row["词根"].upper()] = (lineno, row)

    tname_freq = collections.Counter()
    fname_freq = collections.Counter()
    field_cn = collections.defaultdict(list)
    table_cn_by_root = collections.defaultdict(list)
    for key in batch:
        n, d = key
        tname_freq.update(tokens(n))
        if inv[key]["cn"]:
            for t in tokens(n):
                table_cn_by_root[t].append((n, d, inv[key]["cn"]))
        for fname, fcn, _ in inv[key]["fields"]:
            ft = tokens(fname)
            fname_freq.update(ft)
            if fcn not in (None, ""):
                for t in ft:
                    field_cn[t].append((n, fname, fcn))

    roots = set(tname_freq) | set(fname_freq)
    entries = []
    for root, (lineno, row) in dict_map.items():
        if root not in roots:
            continue
        fnames = [(x[0], x[1], x[2]) for x in field_cn.get(root, [])]
        tnames = list(table_cn_by_root.get(root, []))
        names = [x[2] for x in fnames] + [x[2] for x in tnames]
        base = re.split(r"[（(:：\s]", row["中文名"])[0].strip()
        hit_f = [x for x in fnames if base and base in x[2]]
        hit_t = [x for x in tnames if base and base in x[2]]
        if not hit_f and not hit_t:
            continue  # 词典义在本批无实例支撑 → 不登记，交由 CORE_GLOSS 或丢弃
        if hit_f:
            cite = f"；本批实例核实：{hit_f[0][0]}.{hit_f[0][1]}“{hit_f[0][2]}”"
        else:
            cite = f"；本批实例核实：{hit_t[0][0]}@{hit_t[0][1]}“{hit_t[0][2]}”"
        entries.append({
            "root": row["词根"], "cn": row["中文名"], "type": "词根词典（财务管理）",
            "t": tname_freq[root], "f": fname_freq[root],
            "src": (f"词根词典_财务管理.csv:第{lineno}行（词根={row['词根']}，中文名={row['中文名']}，"
                    f"频率={row['频率']}，样本字段={row['样本字段']}）{cite}"),
            "ver": "词典v1（2026-11-06）",
        })
    verified_dict_roots = {e["root"].upper() for e in entries}
    for root, term in CORE_GLOSS.items():
        if root in verified_dict_roots or root not in roots:
            continue
        v = _verified_entry(root, term, field_cn, table_cn_by_root)
        if not v:
            continue
        src, nfields, ratio = v
        entries.append({
            "root": root, "cn": term, "type": "域核心词根（本批实例核实）",
            "t": tname_freq[root], "f": fname_freq[root],
            "src": src, "ver": "R1-v1 机械复算",
        })

    entries.sort(key=lambda e: (-(e["t"] + e["f"]), e["type"] != "词根词典（财务管理）", e["root"]))
    out = []
    for i, e in enumerate(entries, 1):
        out.append([i, e["root"], e["cn"], e["type"], e["t"], e["f"], e["src"], e["ver"]])
    write_csv(
        os.path.join(OUT_DIR, "R1_语境词表_财务管理.csv"),
        ["序号", "词根", "中文义", "词根类型", "本批表名频次", "本批字段名频次",
         "出处（逐条）", "版本"],
        out,
    )
    return out


def build_l1l2(batch, inv, l3rows, k05):
    per = collections.defaultdict(collections.Counter)
    for x in l3rows:
        body = x["物理表（表名@库）"].split("：", 1)[-1]
        for t in body.split("；"):
            t = t.strip()
            if "@" not in t:
                continue
            _, d = t.rsplit("@", 1)
            per[d][x["结论对象归属（L1/L2/L2-1）"]] += 1

    batch_db = collections.defaultdict(list)
    for key in batch:
        batch_db[key[1]].append(key)

    rows = []
    for i, db in enumerate(sorted(batch_db, key=lambda d: (-len(batch_db[d]), d)), 1):
        k = k05.get(db)
        l1 = k[3] if k and k[3] else ""
        desc = k[5] if k and k[5] else ""
        src_k05 = k[1] if k else ""
        dist = per[db]
        dist_clean = collections.Counter({k2: v for k2, v in dist.items() if k2 != "—"})
        l2 = ""
        ev = ""
        if dist_clean:
            top, topn = dist_clean.most_common(1)[0]
            l1l2 = top.split("/")
            if len(l1l2) >= 2:
                l2 = l1l2[1]
            ev = "；".join(f"{a} {b}（{pct(b, sum(dist_clean.values()))}）"
                           for a, b in dist_clean.most_common())
        slice_dist = collections.Counter()
        # 本批切片：逐表取环节5归位
        inst2row = {}
        for x in l3rows:
            body = x["物理表（表名@库）"].split("：", 1)[-1]
            for t in body.split("；"):
                t = t.strip()
                if "@" in t:
                    n, d = t.rsplit("@", 1)
                    inst2row[(n, d)] = x
        for key in batch_db[db]:
            slice_dist[inst2row[key]["结论对象归属（L1/L2/L2-1）"]] += 1
        slice_txt = "；".join(f"{a} {b}" for a, b in slice_dist.most_common())
        total_clean = sum(dist_clean.values())
        if dist_clean:
            top_ratio = dist_clean.most_common(1)[0][1] / total_clean
            conf = (f"高（众数{top_ratio * 100:.1f}%）" if top_ratio >= 0.5
                    else f"中（众数{top_ratio * 100:.1f}%，多义）")
        else:
            conf = "无证据"
        rows.append([
            i, db, src_k05 or "；".join(sorted({inv[key]['src'] for key in batch_db[db]})),
            "财务系统部", l1, l2, conf, desc,
            "编目K05《数据库L1L2建议》沿用（L1）+ 本域环节5 L3归位复算（L2）",
            f"全域该库业务实例 {total_clean}：{ev}",
            f"本批切片 {len(batch_db[db])} 表：{slice_txt}",
            "库级归属唯一出口（V3.1 D8）；不另出第二份 L1/L2 建议",
        ])
    write_csv(
        os.path.join(OUT_DIR, "R1_L1L2建议_财务管理.csv"),
        ["序号", "数据库名", "所属系统/数据源", "部门线索", "建议L1", "建议L2", "L2置信度",
         "数据库描述", "来源", "全域L3归位证据", "本批切片分布", "口径"],
        rows,
    )
    return rows


def build_report(batch, inv, meta, sysrows, dbrows, scenerows, vocabrows, l1l2rows, field_rows):
    total_fields = sum(len(inv[k]["fields"]) for k in batch)
    db_dist = collections.Counter(k[1] for k in batch)
    prim = collections.Counter(primary_scene(batch).values())
    vocab_type = collections.Counter(r[3] for r in vocabrows)

    def md_table(header, rows):
        s = "| " + " | ".join(header) + " |\n"
        s += "|" + "|".join(["---"] * len(header)) + "|\n"
        for r in rows:
            s += "| " + " | ".join(str(x).replace("|", "／") for x in r) + " |\n"
        return s

    L = []
    L.append("# 财务管理域 · S0 域级档（E2E 第1轮校准批：费用凭证族）")
    L.append("")
    L.append(f"- **规则版本**：{RULE_VERSION}")
    L.append(f"- **输入基线**：`20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx` @{BASE_INPUT_COMMIT}")
    L.append(f"- **批清单源**：`20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv` @{BASE_L3_COMMIT}")
    L.append("- **生成日期**：2026-11-07")
    L.append("- **口径**：V3.1 D8 —— 域级档四清单（系统/库/主业务场景/语境词表）＋ L1/L2 建议（库级归属唯一出口）")
    L.append("- **红线**：只剖析不判业务性（S2 职责）；源值零改写；已 PASS 产物只读（E11）")
    L.append("")
    L.append("## 1. 批清单口径（先落：`输入/R1_批清单.csv`）")
    L.append("")
    L.append(f"- 候选域：环节5 L3 匹配「结论对象=费用凭证」**{meta['hit_rows']} 行**，展开 **{meta['cand_instances']} 个物理表实例 / {meta['cand_names']} 个唯一表名**。")
    L.append(f"- 抽样规则：按（表英文名称, 数据库名）字典序升序（表名优先）取前 **{SAMPLE_N}** 个物理表实例。")
    L.append(f"- 同族纳入：以全域名录（{len(inv)} 表）同表名成员整族并入；本批**同族扩展新增 {len(meta['added'])} 张**（前 50 位恰落在族边界）。")
    L.append(f"- **分层补样（append-only，军师 MUL-106 回执）**：原 {SAMPLE_N} 行零改动，追加 **{len(APPEND_SAMPLE)} 行**——`STA_REPORT_GROUP_HQ_FEE` ×3 库（序号30，T1，费用凭证族唯一 A 级行）＋ `STA_SOURCE_BUSINESS_FEE` ×3 库（序号20/105/165，T4 机器复核强证据）；纳入方式列记「分层补样（校准）」。")
    L.append(f"- 结果：**{len(batch)} 张物理表 / {len({k[0] for k in batch})} 个唯一表名 / {len(db_dist)} 个数据库**，字段行 **{total_fields}**。")
    L.append("")
    L.append(md_table(["数据库名", "表数", "字段数"],
                      [[d, db_dist[d], sum(len(inv[k]["fields"]) for k in batch if k[1] == d)]
                       for d in sorted(db_dist, key=lambda d: (-db_dist[d], d))]))
    L.append("")
    L.append("## 2. 四清单")
    L.append("")
    L.append(f"### 2.1 系统清单（{len(sysrows)} 行；库级双名并存如实登记零归一）")
    L.append("")
    L.append(md_table(["序号", "所属系统", "数据库名", "表数", "字段数", "表数占比"],
                      [[r[0], r[1], r[2], r[4], r[5], r[6]] for r in sysrows]))
    L.append("")
    dnb = [r for r in sysrows if r[2] == "RETAIL_FRA_NB"]
    dnb_txt = " / ".join(f"{r[1]} {r[4]} 表" for r in dnb)
    L.append(f"> `RETAIL_FRA_NB` 在已 PASS 画像中并存两个所属系统名（{dnb_txt}），按「双名并存零归一」如实登记为 {len(dnb)} 行；库清单仍按库聚合为一行。")
    L.append("")
    L.append(f"### 2.2 库清单（{len(dbrows)} 行）")
    L.append("")
    L.append(md_table(["序号", "数据库名", "表数", "字段数", "注释覆盖率", "空注释率", "原值覆盖率", "补全率"],
                      [[r[0], r[1], r[4], r[5], r[7], r[9], r[11], r[13]] for r in dbrows]))
    L.append("")
    L.append("### 2.3 主业务场景清单（词根簇分布，非互斥，只列分布不下业务判定）")
    L.append("")
    L.append(md_table(["排名", "场景（词根簇）", "证据词根", "命中表数", "占比"],
                      [[r[0], r[1], r[2], r[3], r[4]] for r in scenerows]))
    L.append("")
    L.append("**唯一主场景归属（按证据词根命中数最大值，合计 = 本批表数）**")
    L.append("")
    L.append(md_table(["主场景", "表数"], [[k, v] for k, v in prim.most_common()]))
    L.append("")
    L.append(f"### 2.4 语境词表（{len(vocabrows)} 条；逐条带出处）")
    L.append("")
    L.append(md_table(["词根类型", "条数"], [[k, v] for k, v in vocab_type.most_common()]))
    L.append("")
    L.append("口径：词根→中文义；来源二选一——①《词根词典_财务管理.csv》权威条目（定位到行号）；②域核心词根表，且以本批字段/表中文名的实例＋覆盖率机械核实（核实不通过不登记）。不做同义词合并，一词根只登记一个已核实义项。低覆盖率条目（如 FEE 14.7%）系中文费用项多用「费」而非「费用」表述，义项本身经实例核实。")
    L.append("")
    L.append(f"## 3. L1/L2 建议（{len(l1l2rows)} 库；库级归属唯一出口）")
    L.append("")
    L.append(md_table(["序号", "数据库名", "建议L1", "建议L2", "L2置信度", "本批切片分布"],
                      [[r[0], r[1], r[4], r[5], r[6], r[10]] for r in l1l2rows]))
    L.append("")
    import re as _re
    _tot = sum(int(_re.search(r"全域该库业务实例 (\d+)", r[9]).group(1)) for r in l1l2rows)
    L.append(f"> 口径：L1 沿用编目 K05《数据库L1L2建议》（既有权威）；L2 由本域环节5 L3 归位（本批 4 库全域 {_tot} 业务实例）复算取众数，并登记置信度。`RETAIL_FRA_FYT` 全域众数为「财务管理/成本管理」（3/8=37.5%，多义），本批切片为「费用管理」（1/1），两者差异如实并列，不做归一。")
    L.append("")
    L.append("## 4. 断言与自证")
    L.append("")
    L.append("自证件：`审计/R1/R1_自证件_断言输出.md`（独立复算，不复用本脚本中间量）。")
    L.append("")
    L.append("| 断言 | 口径 | 结果 |")
    L.append("|---|---|---|")
    L.append(f"| A1 表数零丢失零重复 | 批清单 {len(batch)} 行 = 唯一（表名,库）{len(batch)} 个，且全部命中源目录 | 见自证件 |")
    L.append(f"| A2 四清单交叉一致 | Σ系统清单表数 = Σ库清单表数 = 批清单行数 = {len(batch)}；Σ字段数 = {total_fields}；场景命中并集 = {len(batch)} | 见自证件 |")
    L.append(f"| A3 语境词条带出处 | {len(vocabrows)} 条，出处全部非空且逐条回源可核（词典行号或注释实例） | 见自证件 |")
    L.append("| A4 BOM 复算 | 源 36550 字段行 / 585 物理表 / 377 唯一表名，命令见下 | 见自证件 |")
    L.append("")
    L.append("**BOM 复算命令（可独立复跑）**")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("python3 -c \"import openpyxl;wb=openpyxl.load_workbook('20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx',read_only=True);ws=wb['财务管理域待处理'];rs=[r for r in ws.iter_rows(min_row=2,values_only=True) if r[0] is not None];print('字段行',len(rs),'物理表',len({(r[0],r[6]) for r in rs}),'唯一表名',len({r[0] for r in rs}))\"")
    L.append("python3 -c \"import csv;b=list(csv.DictReader(open('20261107_E2E三轮测试/输入/R1_批清单.csv',encoding='utf-8-sig')));print('批表数',len(b),'唯一键',len({(x['表英文名称'],x['数据库名']) for x in b}),'字段数',sum(int(x['字段数']) for x in b))\"")
    L.append("python3 -c \"import csv,glob;[print(p,len(list(csv.DictReader(open(p,encoding='utf-8-sig'))))) for p in sorted(glob.glob('20261107_E2E三轮测试/产物/R1/*.csv'))]\"")
    L.append("```")
    L.append("")
    L.append("## 5. 产出清单")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("|---|---|")
    L.append("| `输入/R1_批清单.csv` | 50 张物理表批清单（含抽样方式/来源行/L3 结论） |")
    L.append("| `产物/R1/R1_系统清单_财务管理.csv` | 四清单① |")
    L.append("| `产物/R1/R1_库清单_财务管理.csv` | 四清单② |")
    L.append("| `产物/R1/R1_主业务场景清单_财务管理.csv` | 四清单③ |")
    L.append("| `产物/R1/R1_语境词表_财务管理.csv` | 四清单④ |")
    L.append("| `产物/R1/R1_L1L2建议_财务管理.csv` | 库级归属唯一出口 |")
    L.append("| `产物/R1/R1_域级档_财务管理.md` | 本报告 |")
    L.append("| `审计/R1/R1_域级档_执行脚本.py` | 构建脚本（全量可复跑） |")
    L.append("| `审计/R1/R1_域级档_断言.py` | 独立断言脚本 |")
    L.append("| `审计/R1/R1_自证件_断言输出.md` | 自证件（断言输出＋复算命令） |")
    L.append("")
    with open(os.path.join(OUT_DIR, "R1_域级档_财务管理.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main():
    os.makedirs(IN_DIR, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)
    inv, field_rows = load_source()
    l3rows, inst2row = load_l3()
    prof = load_profile()
    k05 = load_k05()

    batch, meta = build_batch(inv, l3rows, inst2row)
    build_batch_csv(batch, inv, prof, inst2row, meta)
    sysrows = build_system_list(batch, inv, prof)
    dbrows = build_db_list(batch, inv, prof)
    scenerows, union = build_scene_list(batch, inv)
    vocabrows = build_context_vocab(batch, inv)
    l1l2rows = build_l1l2(batch, inv, l3rows, k05)
    build_report(batch, inv, meta, sysrows, dbrows, scenerows, vocabrows, l1l2rows, field_rows)

    print("=== R1 S0 域级档 构建完成 ===")
    print(f"源字段行={field_rows} 源物理表={len(inv)} 源唯一表名={len({k[0] for k in inv})}")
    print(f"费用凭证候选行={meta['hit_rows']} 候选物理表={meta['cand_instances']} 候选表名={meta['cand_names']}")
    print(f"抽样{ SAMPLE_N } + 同族扩展 + 分层补样{len(APPEND_SAMPLE)} => 批表数={len(batch)} 唯一表名={len({k[0] for k in batch})} "
          f"库数={len({k[1] for k in batch})} 同族扩展新增={len(meta['added'])}")
    assert len(batch) == EXPECTED_N, f"批表数应={EXPECTED_N} 实得={len(batch)}"
    print(f"系统清单行={len(sysrows)} 库清单行={len(dbrows)} 场景清单行={len(scenerows)} "
          f"语境词表行={len(vocabrows)} L1L2行={len(l1l2rows)}")
    print(f"场景命中并集表数={len(union)}")
    print(f"批字段数={sum(len(inv[k]['fields']) for k in batch)}")
    print("主场景唯一归属：")
    for s, c in collections.Counter(primary_scene(batch).values()).most_common():
        print(f"  {s}: {c}")


if __name__ == "__main__":
    main()
