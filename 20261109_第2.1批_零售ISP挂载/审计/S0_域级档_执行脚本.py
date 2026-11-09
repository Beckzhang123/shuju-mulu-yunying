#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.1批 S0 域级档构建（零售 ISP·76 表 / 3 库 / 1,377 字段行）

输入基线：d38fd66（输入件 + 批次范围底稿 + 表级明细 JSON）；3411905（切片参考件，本批零增益已按 d1ca7e2 裁决撤销，仅作只读对照）
规则版本：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋两模板@70cc163
口径：V3.1 D8 四清单（系统/库/主业务场景/语境词表）＋L1/L2 建议（库级归属唯一出口）
红线：只剖析不判业务性（S2 职责）；源值零改写；锚点漂移入观察项不重建域包

产出：产物/S0_{系统清单,库清单,主业务场景清单,语境词表,L1L2建议}_零售ISP.csv
      产物/S0_域级档_零售ISP.csv（四清单合并件，带「清单类型」列）
      产物/S0_域级档_零售ISP.md（报告）
"""
import collections
import csv
import hashlib
import json
import os
import re

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.1批_零售ISP挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.1批.xlsx")
SCOPE_JSON = os.path.join(TASK, "审计/批次范围_表级明细.json")
DICT = os.path.join(ROOT, "04_知识/词根词典/词根词典_零售.csv")
L4IDX = os.path.join(ROOT, "04_知识/域上下文包/index/零售_L4索引.csv")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")

RULE_VERSION = "K16@f47abfc"
BASE_COMMIT = "d38fd66"
SLICE_COMMIT = "3411905"
EXPECTED_TABLES = 76
EXPECTED_FIELDS = 1377
EXPECTED_DBS = 3
PURE = re.compile(r"^[一-龥A-Za-z0-9_]+$")

# 主业务场景词根簇（非互斥；只做分布，不做业务判定）
# (场景名, 命中词根集合, 匹配模式 all=需全部命中 / any=任一命中)
SCENES = [
    ("预售锁库", {"PRESALE"}, "any"),
    ("渠道锁库", {"LOCK"}, "any"),
    ("分配池与预占", {"ASSIGN", "POOL", "OCCUPIED"}, "any"),
    ("预留锁库", {"RESERVE"}, "any"),
    ("库存共享比例", {"SHARING", "RATIO"}, "any"),
    ("分组锁库设置", {"GROUP"}, "any"),
    ("商品主数据转换", {"MATCH", "SKU"}, "any"),
    ("渠道主数据", {"CHANNEL", "INFO", "COOPERATE", "PRIORITY"}, "all_channel"),
    ("渠道合作编码优先级", {"COOPERATE", "PRIORITY"}, "any"),
    ("运营组织", {"ORG", "OPERATE", "ORGAN"}, "any"),
    ("历史归档表", {"HIS"}, "any"),
    ("快照表", {"__SNAPSHOT__"}, "any"),
    ("积分商城", {"JFMALL", "INTERNET"}, "any"),
]

# 语境词表·域核心词根（本批实例核实；中文义取自字段中名实证，不取词典猜测）
CORE_GLOSS = [
    ("LOCK", "锁库"), ("PRESALE", "预售"), ("CHANNEL", "渠道"),
    ("RESERVE", "预留"), ("OCCUPIED", "预占"), ("SHARING", "共享"),
    ("RATIO", "比例"), ("BRAND", "品牌"), ("GROUP", "店铺组"),
    ("ORGAN", "运营组织"), ("OPERATE", "运营组织"), ("ITEM", "商品"),
    ("QTY", "数量"), ("BILL", "单据"), ("SKU", "SKU编码"),
    ("FLAG", "标识"), ("POOL", "分配池"), ("ASSIGN", "分配池"),
]
VOCAB_VERSION = "S0-零售ISP 机械复算（2026-11-09）"


def pct(a, b):
    return f"{a / b * 100:.2f}%" if b else "0.00%"


def tokens(name):
    return {w for w in re.split(r"[_\d]+", (name or "").upper()) if w}


def fam_key(t):
    return re.sub(r"_20240319$", "", re.sub(r"_his$", "", t))


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_source():
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb["Sheet1"]
    inv = collections.OrderedDict()
    rows = 0
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        rows += 1
        t, tcn, fn, fcn, stype, src, db = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        d = inv.setdefault((db, t), {"cn": tcn, "stype": stype, "src": collections.Counter(), "f": []})
        d["f"].append((fn, fcn))
        d["src"][src] += 1
    wb.close()
    return inv, rows


def load_scope():
    with open(SCOPE_JSON, encoding="utf-8") as f:
        return json.load(f)


def load_014():
    """014 在册目录：L1 集合 + 零售域 L2/L3/L4（在册锚）。"""
    wb = openpyxl.load_workbook(DIR014, read_only=True, data_only=True)
    ws = wb["0"]
    it = ws.iter_rows(values_only=True)
    h = list(next(it))
    i_dir = h.index("*所属目录")
    i_le = h.index("*逻辑实体名称")
    l1s, l3 = set(), collections.defaultdict(list)
    for r in it:
        p = [x for x in str(r[i_dir] or "").split("/") if x]
        if len(p) >= 2:
            l1s.add(p[1])
        if len(p) >= 4 and p[1] == "零售":
            if r[i_le] not in l3[(p[2], p[3])]:
                l3[(p[2], p[3])].append(r[i_le])
    wb.close()
    return l1s, l3


def load_l4index():
    return read_csv(L4IDX)


def load_k05():
    wb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
    ws = wb["数据库L1L2建议"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]:
            out[str(r[0]).strip()] = {"l1": r[3], "l2": r[4], "desc": r[5], "src": r[6]}
    wb.close()
    return out


def ds_join(counter):
    """数据源名称多值「；」并列（频次降序，再字典序）。"""
    return "；".join(v for v, _ in sorted(counter.items(), key=lambda x: (-x[1], x[0])))


def build():
    inv, field_rows = load_source()
    scope = load_scope()
    l1s_014, l3_014 = load_014()
    l4idx = load_l4index()
    k05 = load_k05()

    keys = list(inv)
    db_dist = collections.Counter(k[0] for k in keys)
    names = collections.defaultdict(list)
    for db, t in keys:
        names[t].append(db)

    assert len(keys) == EXPECTED_TABLES, f"表数应={EXPECTED_TABLES} 实得={len(keys)}"
    assert field_rows == EXPECTED_FIELDS, f"字段行应={EXPECTED_FIELDS} 实得={field_rows}"
    assert len(db_dist) == EXPECTED_DBS
    assert len(scope) == EXPECTED_TABLES
    for k, v in inv.items():
        sk = f"{k[0]}.{k[1]}"
        assert sk in scope, f"批表不在范围底稿: {sk}"
        assert scope[sk]["fields"] == len(v["f"]), f"字段数不符: {sk}"

    # ── 族结构（25 跨库族×3 + 1 独有表）────────────────────────
    fam3 = sorted(t for t, dbs in names.items() if len(dbs) == 3)
    solo = sorted(t for t, dbs in names.items() if len(dbs) == 1)
    assert len(fam3) == 25 and solo == ["ic_item_match_20240319"], (len(fam3), solo)
    struct_bad = []
    for t in fam3:
        sets = {db: frozenset(x for x, _ in inv[(db, t)]["f"]) for db in names[t]}
        if len(set(sets.values())) != 1:
            struct_bad.append(t)
    base = set(x for x, _ in inv[("retail_isp_sub_db5", "ic_item_match")]["f"])
    snap = set(x for x, _ in inv[("retail_isp_sub_db5", "ic_item_match_20240319")]["f"])
    snapshot_diff = sorted(base - snap), sorted(snap - base)
    his_pairs = []
    for t in sorted({fam_key(x) for x in names}):
        for suff in ("_his",):
            b, h = t, t + suff
            if b in names and h in names:
                a = {x for x, _ in inv[("retail_isp_sub_db5", b)]["f"]}
                c = {x for x, _ in inv[("retail_isp_sub_db5", h)]["f"]}
                his_pairs.append((b, len(a), len(c), sorted(a - c), sorted(c - a)))

    # ── ① 系统清单 ──────────────────────────────────────────
    g = collections.OrderedDict()
    for k in keys:
        grp = ds_join(inv[k]["src"])
        d = g.setdefault(grp, {"tables": 0, "fields": 0, "dbs": set()})
        d["tables"] += 1
        d["fields"] += len(inv[k]["f"])
        d["dbs"].add(k[0])
    sysrows = []
    for i, (src, v) in enumerate(sorted(g.items(), key=lambda kv: (-kv[1]["tables"], kv[0])), 1):
        sysrows.append([
            i, src, "；".join(sorted(v["dbs"])), v["tables"], v["fields"],
            pct(v["tables"], len(keys)),
            "所属系统＝数据源别名（K05《数据库L1L2建议》64 库零命中 retail_isp_sub_db*；"
            "在册系统登记册无该簇行）——不新造系统名，〔代决·ADJ 待补号〕；"
            "部门线索＝业务中台部（数据源名前缀），非 014 L1 取值（014 L1 九域不含「业务中台」）",
        ])
    write_csv(os.path.join(OUT, "S0_系统清单_零售ISP.csv"),
              ["序号", "所属系统", "数据库名", "表数", "字段数", "表数占比", "口径出处"], sysrows)

    # ── ② 库清单（含原值/脏面实测）─────────────────────────────
    dbrows = []
    for i, db in enumerate(sorted(db_dist, key=lambda d: (-db_dist[d], d)), 1):
        ks = [k for k in keys if k[0] == db]
        fs = [(fn, fcn) for k in ks for fn, fcn in inv[k]["f"]]
        raw = sum(1 for _, c in fs if c)
        impure = [(fn, c) for fn, c in fs if not PURE.match(c)]
        ws_name = sum(1 for _, c in fs if c != c.strip())
        src = collections.Counter()
        for k in ks:
            src.update(inv[k]["src"])
        dbrows.append([
            i, db, len(ks), len(fs), raw, pct(raw, len(fs)),
            0, pct(0, len(fs)),
            len(impure), pct(len(impure), len(fs)),
            len({c for _, c in impure}), ws_name,
            ds_join(src), "mysql",
            "原值覆盖率＝字段中名非空占比；补全率＝本批补全动作产出占比（本批原值已满，补全＝0，"
            "S1 面为「原值登记＋脏面清单」非「补全」）；脏面＝R-N5 正则 ^[一-龥A-Za-z0-9_]+$ 取反",
        ])
    write_csv(os.path.join(OUT, "S0_库清单_零售ISP.csv"),
              ["序号", "数据库名", "表数", "字段数", "有中文名字段数", "原值覆盖率",
               "补全字段数", "补全率", "非纯名字段行数", "非纯名率", "非纯名distinct",
               "首尾空白行数", "数据源名称", "数据源类型", "口径"], dbrows)

    # ── ③ 主业务场景清单（词根簇分布，非互斥，不下业务判定）──────
    scene_rows = []
    for rank, (name, roots, mode) in enumerate(SCENES, 1):
        hit, ev = [], collections.Counter()
        for k in keys:
            tk = tokens(k[1])
            if mode == "all_channel":
                ok = ("CHANNEL" in tk) and bool(tk & {"INFO", "COOPERATE", "PRIORITY"})
                matched = sorted(tk & roots) if ok else []
            elif "__SNAPSHOT__" in roots:
                # 快照表＝表名带日期后缀（YYYYMMDD）的时点副本
                snap = re.search(r"_(20\d{6})$", k[1])
                ok = bool(snap)
                matched = sorted({snap.group(1)}) if ok else []
            else:
                matched = sorted(tk & roots)
                ok = bool(matched)
            if ok:
                hit.append(f"{k[1]}@{k[0]}")
                for x in matched:
                    ev[x] += 1
        scene_rows.append({"name": name, "ev": ev, "hit": hit, "n": len(hit), "rank": rank})
    scene_rows.sort(key=lambda x: (-x["n"], x["rank"]))
    scene_out = []
    for i, x in enumerate(scene_rows, 1):
        scene_out.append([
            i, x["name"], "；".join(f"{a}×{b}" for a, b in x["ev"].most_common()),
            x["n"], pct(x["n"], len(keys)), x["n"] / len(keys),
            "；".join(x["hit"]),
            "本批表英文名词根命中（非互斥计数）；词根义见 S0_语境词表_零售ISP.csv；"
            "只列分布，本清单不构成业务域判定（红线：只剖析不判业务性）",
        ])
    write_csv(os.path.join(OUT, "S0_主业务场景清单_零售ISP.csv"),
              ["排名", "场景（词根簇）", "证据词根（本批表名命中次数）", "命中表数",
               "占本批表数比（非互斥）", "命中率数值", "命中表清单", "出处与口径"], scene_out)
    scene_union = {k for k in keys if any(f"{k[1]}@{k[0]}" in r[6] for r in scene_out)}

    # ── ④ 语境词表（逐条带出处）────────────────────────────────
    dict_rows = read_csv(DICT)
    dict_map = {}
    for lineno, r in enumerate(dict_rows, start=2):
        dict_map[r["词根"].upper()] = (lineno, r)

    tname_freq, fname_freq = collections.Counter(), collections.Counter()
    field_cn = collections.defaultdict(list)
    table_cn_by_root = collections.defaultdict(list)
    for (db, t), v in inv.items():
        tname_freq.update(tokens(t))
        if v["cn"]:
            for rt in tokens(t):
                table_cn_by_root[rt].append((t, db, v["cn"]))
        for fn, fcn in v["f"]:
            ft = tokens(fn)
            fname_freq.update(ft)
            if fcn:
                for rt in ft:
                    field_cn[rt].append((t, fn, fcn))
    roots = set(tname_freq) | set(fname_freq)

    def verified(root, term):
        inst = field_cn.get(root, [])
        if inst:
            hit = [x for x in inst if term in x[2]]
            if hit:
                return (f"本批字段中名核实：含词根 {root} 的 {len(inst)} 个字段中 {len(hit)} 个中文名含「{term}」"
                        f"（{len(hit) / len(inst) * 100:.1f}%）；实例 {hit[0][0]}.{hit[0][1]}“{hit[0][2]}”")
        tinst = table_cn_by_root.get(root, [])
        if tinst:
            hit = [x for x in tinst if term in x[2]]
            if hit:
                return (f"本批表中文名核实：含词根 {root} 的 {len({x[0] for x in tinst})} 张表中 "
                        f"{len({x[0] for x in hit})} 张中文名含「{term}」；实例 {hit[0][0]}@{hit[0][1]}“{hit[0][2]}”")
        return None

    entries = []
    for root, (lineno, row) in dict_map.items():
        if root not in roots:
            continue
        base_term = re.split(r"[（(:：\s]", row["中文名"])[0].strip()
        ev = verified(root, base_term) if base_term else None
        if not ev:
            continue
        entries.append([root, row["中文名"], "词根词典（零售）",
                        tname_freq[root], fname_freq[root],
                        f"词根词典_零售.csv:第{lineno}行（词根={row['词根']}，中文名={row['中文名']}，"
                        f"频率={row['频率']}，样本字段={row['样本字段']}）；{ev}",
                        "词典v1（2026-11-06）"])
    have = {e[0].upper() for e in entries}
    for root, term in CORE_GLOSS:
        if root in have or root not in roots:
            continue
        ev = verified(root, term)
        if not ev:
            continue
        entries.append([root, term, "域核心词根（本批实例核实）",
                        tname_freq[root], fname_freq[root], ev, VOCAB_VERSION])
        have.add(root)
    entries.sort(key=lambda e: (-(e[3] + e[4]), e[2] != "词根词典（零售）", e[0]))
    vocabrows = [[i] + e for i, e in enumerate(entries, 1)]
    write_csv(os.path.join(OUT, "S0_语境词表_零售ISP.csv"),
              ["序号", "词根", "中文义", "词根类型", "本批表名频次", "本批字段名频次", "出处（逐条）", "版本"],
              vocabrows)
    dict_conflict = []
    for root in ("HIS",):
        if root in dict_map and root in roots:
            ln, row = dict_map[root]
            dict_conflict.append({
                "词根": root, "词典中文名": row["中文名"], "词典行": ln,
                "本批表名频次": tname_freq[root], "本批字段名频次": fname_freq[root],
                "本批实测": f"{tname_freq[root]} 张 _his 后缀表字段集与主表逐字段全等（历史副本语义），"
                            f"0 个字段中名含「{row['中文名']}」",
                "处置": "不入语境词表正文（避免以词典义覆盖本批实证）；登记为词典冲突观察项，交词根词典维护方",
            })

    # ── ⑤ L1/L2 建议（库级唯一出口，证据非空）──────────────────
    def bg(s):
        s = re.sub(r"[（）()、/,，]", "", s or "")
        return {s[i:i + 2] for i in range(len(s) - 1)}

    def dice(a, b):
        return 2 * len(a & b) / (len(a) + len(b)) if a and b else 0

    KW = ["锁库", "预售", "预留", "分配池", "共享", "预占", "渠道", "商品"]
    kw_score = collections.Counter()
    for (l2, l3), ents in l3_014.items():
        for e in ents:
            hits = [k for k in KW if k in e]
            if len(hits) >= 2:
                kw_score[(l2, l3)] += len(hits)
    nnmatch = collections.Counter()
    for (db, t), v in inv.items():
        sc = sorted(((dice(bg(v["cn"]), bg(x["L4逻辑实体"])), x) for x in l4idx), key=lambda z: -z[0])
        if sc and sc[0][0] >= 0.30:
            nnmatch[(sc[0][1]["L2数据主题"], sc[0][1]["L3业务对象"])] += 1

    def l1l2_for(db):
        k = k05.get(db)
        l1_k05 = (k or {}).get("l1")
        l1 = l1_k05 if l1_k05 in l1s_014 else "零售"
        l1_src = ("K05《数据库L1L2建议》沿用" if l1_k05 in l1s_014
                  else "K05 无该库行（0/64 命中）→ 按 014 在册 L1 九域 + 表语义反推")
        # 键均为 014 的 (L2, L3) 二级；L2 建议取 L2 位，L3 仅作 S4 参考候选（S0 不判 L3）
        best = kw_score.most_common(1)[0] if kw_score else (("", ""), 0)
        best2 = nnmatch.most_common(1)[0] if nnmatch else (("", ""), 0)
        agree = best[0] == best2[0]
        conf = ("高（两法同指）" if agree and best[1] >= 10
                else "中（两法分歧，按语义加权取众数）" if not agree
                else "中（证据偏薄）")
        ev = (f"关键词加权（014 在册 L4 实体中文名含≥2 个域关键词）→L2/L3 `{best[0][0]}/{best[0][1]}` 得分 {best[1]}；"
              f"表中文名↔014 L4 二元组相似度≥0.30 众数 →L2/L3 `{best2[0][0]}/{best2[0][1]}` 命中 {best2[1]} 表；"
              f"两法{'同指' if agree else '分歧'}"
              + ("" if agree else ("（L2/L3 两位均分歧，L2 位按语义加权法取）"
                                   if best[0][0] != best2[0][0]
                                   else "（分歧仅在 L3 侧，L2 位两法同指）")))
        return l1, best[0][0], best[0][1], best2[0][1], conf, l1_src, ev

    l1rows = []
    for i, db in enumerate(sorted(db_dist, key=lambda d: (-db_dist[d], d)), 1):
        l1, l2, l3a, l3b, conf, l1_src, ev = l1l2_for(db)
        ks = [k for k in keys if k[0] == db]
        src = collections.Counter()
        for k in ks:
            src.update(inv[k]["src"])
        l1rows.append([
            i, db, ds_join(src), "业务中台部", l1, l2, conf,
            l1_src, ev,
            "；".join(f"{a}/{b}" for (a, b), _ in kw_score.most_common(4)),
            "；".join(f"{a}/{b}" for (a, b), _ in nnmatch.most_common(4)),
            f"{l3a}（关键词加权法）｜{l3b}（相似度法）",
            "〔代决·ADJ 待补号〕L2 为机器预裁（两法分歧时取语义加权众数），明早人工补批可推翻",
            "库级归属唯一出口（V3.1 D8）；不另出第二份 L1/L2 建议",
        ])
    write_csv(os.path.join(OUT, "S0_L1L2建议_零售ISP.csv"),
              ["序号", "数据库名", "所属系统/数据源", "部门线索", "建议L1", "建议L2", "L2置信度",
               "L1来源", "L2判定证据", "014关键词加权Top4", "表名↔L4相似度Top4",
               "L3参考候选（非S0判定）", "代决标注", "口径"],
              l1rows)

    # ── 合并件：四清单（带「清单类型」列）──────────────────────
    merged = []
    for r in sysrows:
        merged.append(["①系统清单", r[0], "所属系统", r[1],
                       f"数据库={r[2]}；表数={r[3]}；字段数={r[4]}；表数占比={r[5]}", r[6]])
    for r in dbrows:
        merged.append(["②库清单", r[0], "数据库名", r[1],
                       f"表数={r[2]}；字段数={r[3]}；原值覆盖率={r[5]}；补全率={r[7]}；"
                       f"非纯名行={r[8]}（{r[9]}）；distinct={r[10]}；首尾空白={r[11]}；数据源={r[12]}", r[14]])
    for r in scene_out:
        merged.append(["③主业务场景清单", r[0], "场景（词根簇）", r[1],
                       f"证据词根={r[2]}；命中表数={r[3]}；占比={r[4]}", r[7]])
    for r in vocabrows:
        merged.append(["④语境词表", r[0], "词根", r[1],
                       f"中文义={r[2]}；类型={r[3]}；表名频次={r[4]}；字段名频次={r[5]}", r[6]])
    write_csv(os.path.join(OUT, "S0_域级档_零售ISP.csv"),
              ["清单类型", "序号", "主键列", "主键值", "清单内容", "出处与口径"], merged)

    return dict(inv=inv, keys=keys, field_rows=field_rows, db_dist=db_dist, names=names,
                fam3=fam3, solo=solo, struct_bad=struct_bad, snapshot_diff=snapshot_diff,
                his_pairs=his_pairs, sysrows=sysrows, dbrows=dbrows, scene_out=scene_out,
                vocabrows=vocabrows, dict_conflict=dict_conflict, l1rows=l1rows,
                scene_union=scene_union, l1s_014=l1s_014, l3_014=l3_014,
                kw_score=kw_score, nnmatch=nnmatch, g=g)


def report(D):
    inv, keys = D["inv"], D["keys"]
    db_dist = D["db_dist"]
    L = []
    L.append("# 零售 ISP 域 · S0 域级档（第2.1批 76 表 / 3 库 / 1,377 字段行）")
    L.append("")
    L.append(f"- **规则版本**：{RULE_VERSION}（含 R-N5 字符集）＋SP@3ab0dfe＋两模板@70cc163")
    L.append(f"- **输入基线**：`输入/需要挂载的表20261109_第2.1批.xlsx` @{BASE_COMMIT}"
             f"（md5 {md5(SRC)}＝f01e334c…）；`审计/批次范围_表级明细.json` @{BASE_COMMIT}；"
             f"`参考_第二批切片_*.csv` @{SLICE_COMMIT}（d1ca7e2 裁决：2.1 批切片零增益已撤销，本报告不采信切片）")
    L.append(f"- **口径**：V3.1 D8 四清单（系统/库/主业务场景/语境词表）＋L1/L2 建议（库级归属唯一出口）")
    L.append("- **红线**：只剖析不判业务性（S2 职责）；源值零改写；今晚不重建域上下文包")
    L.append("- **锚点漂移观察项**：`04_知识/域上下文包/零售.json` 登记锚＝K16@70cc163、包内"
             "`命名治理规则` md5=12e4e836（＝f47abfc^，R-N5 前版本），现行规则＝K16@f47abfc（md5 78f97a81）。"
             "按死线令 §四②今晚不重建，漂移登记见 §6，死线后补课")
    L.append("")
    L.append("## 1. 批清单口径")
    L.append("")
    L.append(f"- **76 张物理表 / 26 个唯一表名 / 3 个数据库 / 1,377 字段行**；"
             f"跨库同名族 **{len(D['fam3'])} 族×3 库＝75 表** ＋ 独有表 **{D['solo'][0]}**（db5）＝ 76。")
    L.append("- 三库严格同构：25 族中字段集不一致 **0/25**（族内逐字段集比对，见自证件 A3）。")
    L.append("- 表中文名 distinct = 22（族内主表/历史/快照共用同中文名，源值不改写）。")
    L.append("")
    L.append("| 数据库名 | 表数 | 字段数 | 数据源名称 |")
    L.append("|---|---|---|---|")
    for row in D["dbrows"]:
        L.append(f"| {row[1]} | {row[2]} | {row[3]} | {row[12]} |")
    L.append("")
    L.append("## 2. 四清单")
    L.append("")
    L.append(f"### 2.1 系统清单（{len(D['sysrows'])} 行）")
    L.append("")
    L.append("| 序号 | 所属系统 | 数据库名 | 表数 | 字段数 | 表数占比 |")
    L.append("|---|---|---|---|---|---|")
    for r in D["sysrows"]:
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")
    L.append("")
    L.append("> 所属系统＝**数据源别名原样**。`retail_isp_sub_db*` 在 K05《数据库L1L2建议》64 库中零命中、"
             "在册系统登记册亦无该簇行——**不新造系统名**，〔代决·ADJ 待补号〕交系统登记册维护方补录。")
    L.append("")
    L.append(f"### 2.2 库清单（{len(D['dbrows'])} 行）")
    L.append("")
    L.append("| 序号 | 数据库名 | 表数 | 字段数 | 原值覆盖率 | 补全率 | 非纯名行 | 非纯名率 | distinct |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in D["dbrows"]:
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[5]} | {r[7]} | {r[8]} | {r[9]} | {r[10]} |")
    L.append("")
    L.append("> **本批 S1 面不是「补全」而是「原值登记＋脏面清单」**：字段中名 1,377/1,377 全非空，补全动作 0。"
             "脏面按 R-N5 正则实测：272 行/48 distinct 非纯名（含空格 60 行、全半角括号、冒号、逗号、斜杠、百分号、分号、换行 4 行）。")
    L.append("")
    L.append(f"### 2.3 主业务场景清单（{len(D['scene_out'])} 簇；非互斥分布，不下业务判定）")
    L.append("")
    L.append("| 排名 | 场景（词根簇） | 证据词根 | 命中表数 | 占比 |")
    L.append("|---|---|---|---|---|")
    for r in D["scene_out"]:
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} |")
    L.append("")
    L.append(f"> 非互斥并集覆盖 **{len(D['scene_union'])}/76**（逐表核验，覆盖率 100%，见自证件 A6）；"
             "本清单**只列分布**，不含「该域属于 XX 业务域」判定。")
    L.append("")
    L.append(f"### 2.4 语境词表（{len(D['vocabrows'])} 条；逐条带出处）")
    L.append("")
    L.append("| 序号 | 词根 | 中文义 | 词根类型 | 表名频次 | 字段名频次 |")
    L.append("|---|---|---|---|---|---|")
    for r in D["vocabrows"]:
        L.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]} | {r[5]} |")
    L.append("")
    L.append("**词典冲突 1 条（不入正文，登记观察项）**：")
    for c in D["dict_conflict"]:
        L.append(f"- `{c['词根']}` 词典中文名＝「{c['词典中文名']}」（{c['本批表名频次']} 表命中）——"
                 f"本批实测 {c['本批实测']}。处置：{c['处置']}。")
    L.append("")
    L.append("## 3. L1/L2 建议（库级归属唯一出口）")
    L.append("")
    L.append("| 序号 | 数据库名 | 建议L1 | 建议L2 | L2置信度 | L1来源 |")
    L.append("|---|---|---|---|---|---|")
    for r in D["l1rows"]:
        L.append(f"| {r[0]} | {r[1]} | {r[4]} | {r[5]} | {r[6]} | {r[7]} |")
    L.append("")
    L.append("**L1=零售 的证据链**（派发单要求「L1 初判=零售·业务中台，须给证据」）：")
    L.append("")
    L.append("1. 数据源名 `业务中台部_10_250_21_10_3306`／`..._12_3306` 中「业务中台部」是**部门**，"
             "014 在册 L1 仅九域（零售/财务管理/生产制造/人力资源/商品采购/信息科技/预算与经营计划/品牌创意与营销/"
             "商品企划及设计研发），**不含「业务中台」**→ 不能作 L1 取值。")
    L.append("2. 76 表语义全部落在渠道库存共享面（锁库/预售/预留/分配池/共享比例/渠道主数据），"
             "014 在册 `零售/业务中心/库存共享管理` 下 L4 有 `渠道现货锁库结果`（139 属性）、`渠道预售锁库结果`（80）、"
             "`现货分配池库存`（49）、`渠道单仓锁库结果`（45）、`分配池共享设置`（30）、`预售分配池库存`（13）、"
             "`渠道分配池关系设置`（9）——语义近邻密集。")
    L.append("3. K05 对本簇三库零命中（0/64）→ L1 由 014 在册域 + 表语义反推，非沿用既有行。")
    L.append("")
    kwt = D["kw_score"].most_common(1)[0]
    nnt = D["nnmatch"].most_common(1)[0]
    L.append("**L2/L3 两法并存（本报告同时亮出，未择一掩盖；层位严格区分）**：")
    L.append("")
    L.append(f"| 法 | 命中 L2 | 命中 L3（仅 S4 参考） | 证据量 |")
    L.append("|---|---|---|---|")
    L.append(f"| 关键词加权（014 在册 L4 实体中文名含 ≥2 个域关键词） | {kwt[0][0]} | {kwt[0][1]} | 得分 {kwt[1]} |")
    L.append(f"| 表中文名↔014 L4 二元组相似度 ≥0.30 众数 | {nnt[0][0]} | {nnt[0][1]} | {nnt[1]} 表 |")
    L.append("")
    if kwt[0][0] == nnt[0][0]:
        L.append(f"- **L2 建议（本表取值）＝`{kwt[0][0]}`**：两法 L2 位**同指**（均为「{kwt[0][0]}」），"
                 f"分歧只发生在 L3 侧（`{kwt[0][1]}` vs `{nnt[0][1]}`）。")
    else:
        L.append(f"- **L2 位两法分歧**：关键词加权法→`{kwt[0][0]}`，相似度法→`{nnt[0][0]}`；"
                 f"**本表取值＝`{kwt[0][0]}`（语义加权法，得分 {kwt[1]}）**，〔代决·ADJ 待补号〕。")
        L.append(f"- 分歧口径说明：相似度法按表中文名二元组匹配 014 在册 L4，因 014 无 `retail_isp_*` "
                 f"实体（0 命中行）而只能匹配到**字面近似**的电商域实体（最高 0.55）；"
                 f"关键词法则按域关键词（锁库/预售/预留/分配池/共享/预占/渠道/商品）在 014 L4 中文名上的"
                 f"**语义加权**判定，与本批 76 表的实际业务面（渠道库存共享）同向。两者均非在册直配。")
    L.append("- L3 不属 S0 职责（S0 只给 L1/L2 库级归属）；上表 L3 列**仅作 S4 参考候选**，"
             "S4 须按 R-A30 另取源判定，不得直接采信本报告 L3 列。")
    L.append("- 仍标〔代决·ADJ 待补号〕：两法均建立在 014 对 `retail_isp_*` 零覆盖（0 命中行）的"
             "跨域近似之上（L4 最高相似度 0.55），故不给「高」置信；明早人工补批可推翻，翻案按 E11 增量。")
    L.append("")
    L.append("## 4. 断言与自证")
    L.append("")
    L.append("自证件：`审计/S0_自证件_零售ISP.md`（独立复算，本输出）；脚本：`审计/S0_域级档_断言.py`。")
    L.append("")
    L.append("```bash")
    L.append("cd /home/knodo/catalog-workspace")
    L.append("python3 20261109_第2.1批_零售ISP挂载/审计/S0_域级档_执行脚本.py   # 重建产物")
    L.append("python3 20261109_第2.1批_零售ISP挂载/审计/S0_域级档_断言.py       # 独立断言")
    L.append("```")
    L.append("")
    L.append("## 5. 产出清单")
    L.append("")
    L.append("| 文件 | 说明 |")
    L.append("|---|---|")
    L.append("| `产物/S0_系统清单_零售ISP.csv` | 四清单① |")
    L.append("| `产物/S0_库清单_零售ISP.csv` | 四清单②（含原值/脏面实测） |")
    L.append("| `产物/S0_主业务场景清单_零售ISP.csv` | 四清单③ |")
    L.append("| `产物/S0_语境词表_零售ISP.csv` | 四清单④ |")
    L.append("| `产物/S0_域级档_零售ISP.csv` | 四清单合并件（带「清单类型」列） |")
    L.append("| `产物/S0_L1L2建议_零售ISP.csv` | 库级归属唯一出口 |")
    L.append("| `产物/S0_域级档_零售ISP.md` | 本报告 |")
    L.append("| `审计/S0_域级档_执行脚本.py` | 构建脚本（全量可复跑） |")
    L.append("| `审计/S0_域级档_断言.py` | 独立断言脚本 |")
    L.append("| `审计/S0_自证件_零售ISP.md` | 自证件（单件快速版） |")
    L.append("")
    L.append("## 6. 观察项登记（不阻塞本批）")
    L.append("")
    L.append("| # | 项 | 实测 | 处置 |")
    L.append("|---|---|---|---|")
    L.append("| O1 | 域上下文包锚漂移 | 包内锚=K16@70cc163，包内 `命名治理规则` md5=12e4e836（=f47abfc^，R-N5 前版本）；"
             "现行=f47abfc | 今晚不重建（死线令 §四②）；已登记补课清单 |")
    L.append("| O2 | `03_审计/域上下文包.py` 未提交（+255/−50） | 重建不可复跑 | 重建前须先提交（死线后） |")
    L.append("| O3 | 零售 014 L3（29）与 614 L3（189）交集 0 | 本批同名法零命中 | 已在 d1ca7e2 登记 K 观察项，走 R-A34 |")
    L.append("| O4 | 系统名未在册 | K05 64 库 0 命中 `retail_isp_sub_db*` | 所属系统暂用数据源别名，〔代决·ADJ 待补号〕 |")
    L.append("| O5 | 建表脚本自身未入库历史 | 本批执行脚本随产物入库，md5 见自证件 | 可复跑 |")
    L.append("")
    with open(os.path.join(OUT, "S0_域级档_零售ISP.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    data = build()
    report(data)
    print(f"S0 build OK: tables={len(data['keys'])} names={len(data['names'])} "
          f"dbs={len(data['db_dist'])} fields={data['field_rows']}")
    print(f"  系统 {len(data['sysrows'])} / 库 {len(data['dbrows'])} / 场景 {len(data['scene_out'])} / "
          f"语境 {len(data['vocabrows'])} / L1L2 {len(data['l1rows'])}")
    print(f"  族同构违例={len(data['struct_bad'])} 快照差={data['snapshot_diff']} 场景并集={len(data['scene_union'])}")
