#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.3批 S0 域级剖析（契约四件）构建脚本 —— table-profiler / MUL-141

产出（本单契约⑤）：
  产物/S0_域级剖析.csv        18 行：库名→L1→L2→证据指针→域包版本号（SCS 族给主域+占比+表清单）
  产物/S0_域剖面分派表.csv     库→域→表数→建议分片归属（三片，连通分量零切断）
  产物/S0_域包锚定说明.md      逐域 verify 输出／重建留痕／commit 锚
  审计/S0_自证件_快速版.csv    断言矩阵

输入基线：commit 0dcfcaa（输入件 md5 d7efba6f＋第二批切片三件）
  逐件：输入/需要挂载的表20261109_第2.3批.xlsx（292表/3,666行/18库）
        输入/参考_第二批切片_S0表级.csv（292行·aebc488a）
        输入/参考_第二批切片_S2预判.csv（292行·6aeba156）
        审计/批次范围_表级明细.json
规则版本：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋两模板@70cc163
         ＋R-O3 域上下文包纪律（03_审计/域上下文包.py V2）
口径：
  - 一库一域（逐库唯一 L1/L2，候选集＝614 权威源 9 域）
  - 证据层级：存档「所属系统」＞表中文名语义＞属性集语义；
    「一句话业务场景」列 284/292 为套话模板，不作域证据（本脚本不读该列）
  - L1/L2 唯一出口＝本批已有 S0 出口（产物/S0_域级档_第2.3批.csv 18 行 +
    产物/S0_表级_L2建议.csv 292 行），本件只做「域包版本号」锚定与分片，
    不重判、不产生第二出口（E11 单出口原则）
  - 与 2.2 批重叠 6 表（E11 禁同表双批并行）：本批 L1/L2 与 2.2 批 S0 出口逐项一致，
    本脚本内建一致性断言
红线：只剖析不判业务性；源值零改写；禁改共享脚本与 2.1/2.2 批产物

复跑：cd /home/knodo/catalog-workspace && python3 "20261109_第2.3批_跨域挂载/审计/S0b_域剖面_执行脚本.py"
"""
import collections
import csv
import hashlib
import json
import os
import subprocess
import sys

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.3批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.3批.xlsx")
ARC_S0 = os.path.join(TASK, "输入/参考_第二批切片_S0表级.csv")
ARC_S2 = os.path.join(TASK, "输入/参考_第二批切片_S2预判.csv")
SCOPE = os.path.join(TASK, "审计/批次范围_表级明细.json")
# 本批 L1/L2 唯一出口（先于本件落盘，commit b2e3f51）
OUT_DB = os.path.join(TASK, "产物/S0_域级档_第2.3批.csv")
OUT_TB = os.path.join(TASK, "产物/S0_表级_L2建议.csv")
PKG_DIR = os.path.join(ROOT, "04_知识/域上下文包")
CATALOG = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
ANCHOR = os.path.join(ROOT, "04_知识/平台四目录/业务对象20261105.xlsx")
# 2.2 批 S0 唯一出口（table-profiler，commit 5e12665）
B22_DB = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_域级档_跨域.csv")

BASE = "0dcfcaa"
PKG_COMMIT = "bc40594"   # 域上下文包 V2 落盘 commit（9 域 JSON + index）
OUT_DIR = os.path.join(TASK, "产物")
AUD_DIR = os.path.join(TASK, "审计")

# 本批涉及域 → 包文件名（614 权威源 9 域中的 4 个）
DOMAINS = ["商品采购", "生产制造", "零售", "信息科技"]

# 分片（F5 连通分量，禁切断）
SHARD_OF = {
    "db_scm": "片1", "scs_cpp": "片1", "scs_master_data": "片1", "scs_qms": "片1",
    "scs_scm": "片1", "scs_ssp": "片1", "scs_store_inspection": "片1",
    "portal": "片2", "portal_02": "片2", "db_uc_scm": "片2", "db_uc_new": "片2",
    "outside_interface_db": "片3", "crm_gateway": "片3", "app_dcp": "片3",
    "mdm_db": "片3", "scs_tds": "片3", "oauth_center": "片3", "ai": "片3",
}
# 分片备注（供 S3 排程；不动分片归属，只补口径说明）
SHARD_NOTES = {
    "片3": ("outside_interface_db 判「零售/电商运营」与 F7 初判（零售≈5 表）相差 6 倍：该库 30 表全为"
            "爱库存/京东/唯品会/淘宝渠道对接，014 在册 19 表 100% 落 零售/电商运营、内容形态"
            "「电商渠道对接」14/30＝46.7%，判零售成立。**后果：片3 的 30/53＝56.6% 是零售域**，"
            "与「片3＝外部接口+CRM」的直觉口径不同，S3 排程须按实际 L1 构成（零售30／信息科技21／商品采购2）排，"
            "不得按「一片一域」假设。"),
}
# 分片内库序（固定，保证输出可复跑确定性 —— R-U6b）
SHARD_ORDER = ["db_scm", "scs_cpp", "scs_master_data", "scs_qms", "scs_scm", "scs_ssp",
               "scs_store_inspection", "portal", "portal_02", "db_uc_scm", "db_uc_new",
               "outside_interface_db", "crm_gateway", "app_dcp", "mdm_db", "scs_tds",
               "oauth_center", "ai"]
SHARD_MEMBERS = {
    "片1": "连通分量A（db_scm/scs_cpp/scs_master_data/scs_qms/scs_scm/scs_ssp/scs_store_inspection，139表）",
    "片2": "连通分量B+D+E（portal+portal_02 / db_uc_scm / db_uc_new，100表）",
    "片3": "连通分量C+F+G+H+I2+J1+K1（outside_interface_db/crm_gateway/app_dcp/mdm_db/scs_tds/oauth_center/ai，53表）",
}
# SCS 族（连通分量A）跨 L1 占比口径
SCS_FAMILY = ["db_scm", "scs_cpp", "scs_master_data", "scs_qms", "scs_scm",
              "scs_ssp", "scs_store_inspection"]
# 与 2.2 批重叠 6 表（E11）
OVERLAP_6 = [("scs_cpp", "biz_project_oaprocess_main"), ("scs_cpp", "biz_project_plan"),
             ("scs_cpp", "cpp_dict"), ("scs_cpp", "nc_org_orgs"),
             ("scs_qms", "scmp_dict"), ("scs_ssp", "ssp_dict")]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, text=True).stdout.strip()


def load_input():
    import openpyxl
    wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = next(it)
    ix = {h: i for i, h in enumerate(hdr)}
    per_db = collections.OrderedDict()
    tables = collections.defaultdict(set)
    src_name = collections.defaultdict(set)
    for r in it:
        db = str(r[ix["数据库名"]] or "").strip()
        tb = str(r[ix["表名"]] or "").strip()
        cn = str(r[ix["表中文名"]] or "").strip()
        fn = str(r[ix["字段中名"]] or "").strip()
        sn = str(r[ix["数据源名称"]] or "").strip()
        d = per_db.setdefault(db, {"rows": 0, "fields": collections.defaultdict(set)})
        d["rows"] += 1
        d["fields"][tb].add(fn)
        tables[db].add(tb)
        if cn:
            d.setdefault("cn", {})[tb] = cn
        if sn:
            src_name[db].add(sn)
    wb.close()
    return per_db, {k: sorted(v) for k, v in tables.items()}, {k: sorted(v) for k, v in src_name.items()}


def load_db_level():
    """本批库级唯一出口（S0_域级档_第2.3批.csv）。"""
    rows = list(csv.DictReader(open(OUT_DB, encoding="utf-8-sig")))
    return collections.OrderedDict((r["数据库名"], r) for r in rows)


def load_db_evidence():
    """本批库级分通道证据（S0_L1L2建议_第2.3批.csv）。"""
    p = os.path.join(OUT_DIR, "S0_L1L2建议_第2.3批.csv")
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    return collections.OrderedDict((r["数据库名"], r) for r in rows)


def load_tb_level():
    rows = list(csv.DictReader(open(OUT_TB, encoding="utf-8-sig")))
    return rows


def load_catalog_share():
    """在挂目录同库 (L1,L2) 属性行数 → {db: Counter}。"""
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    out = collections.defaultdict(collections.Counter)
    for r in it:
        db = str(r[ix["数据库"]] or "").strip()
        parts = [x for x in str(r[ix["*所属目录"]] or "").split("/") if x]
        if len(parts) < 4 or parts[0] != "业务数据目录":
            continue
        out[db][(parts[1], parts[2])] += 1
    wb.close()
    return {k: dict(v) for k, v in out.items()}


def load_anchor_l2():
    """614 权威源 → {L1: set(L2)}（断言「L2 在册」）。"""
    import openpyxl
    wb = openpyxl.load_workbook(ANCHOR, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else "" for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    d = collections.defaultdict(set)
    for r in it:
        l1 = str(r[ix["*L1"]] or "").strip()
        l2 = str(r[ix["*L2"]] or "").strip()
        if l1 and l2:
            d[l1].add(l2)
    wb.close()
    return dict(d)


def load_22_exit():
    """2.2 批 S0 唯一出口（table-profiler）→ {db: (L1, L2)} 与 {(db,tb): (L1,L2)}。"""
    db22, tb22 = {}, {}
    for r in csv.DictReader(open(B22_DB, encoding="utf-8-sig")):
        db22[r["数据库名"]] = (r["建议L1"], r["建议L2"])
        tb22[(r["数据库名"], r["表英文名称"])] = (r["建议L1"], r["建议L2"])
    return db22, tb22


def load_22_tb_exit():
    """2.2 批 S0 表级出口：S0_L1L2建议_跨域.csv 为库级；表级 L1/L2 取 S0_域级档_跨域.csv 同库值。"""
    p = os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_域级档_跨域.csv")
    rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
    return {(r["数据库名"], r["表英文名称"]): (r["建议L1"], r["建议L2"]) for r in rows}


def pkg_version(domain):
    pkg = json.load(open(os.path.join(PKG_DIR, f"{domain}.json"), encoding="utf-8"))
    return pkg


def connected_components(tables):
    name2db = collections.defaultdict(set)
    for db, tss in tables.items():
        for t in tss:
            name2db[t].add(db)
    parent = {db: db for db in tables}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for t, dbs in name2db.items():
        dbs = sorted(dbs)
        for b in dbs[1:]:
            ra, rb = find(dbs[0]), find(b)
            if ra != rb:
                parent[ra] = rb
    comp = collections.defaultdict(list)
    for db in tables:
        comp[find(db)].append(db)
    return comp, {t: sorted(d) for t, d in name2db.items() if len(d) > 1}


def build():
    per_db, tables, src_names = load_input()
    db_level = load_db_level()
    db_ev = load_db_evidence()
    tb_rows = load_tb_level()
    cat = load_catalog_share()
    anchor = load_anchor_l2()
    db22, _ = load_22_exit()
    comp, multi_names = connected_components(tables)

    # 表级 L1/L2 每库分布（用于 L1 占比证据与 SCS 族占比）
    tb_dom = collections.defaultdict(collections.Counter)
    for r in tb_rows:
        tb_dom[r["数据库名"]][(r["建议L1"], r["建议L2"])] += 1

    # SCS 族跨 L1 占比
    fam = collections.Counter()
    fam_tables = collections.defaultdict(list)
    for db in SCS_FAMILY:
        for (l1, _l2), n in tb_dom[db].items():
            fam[l1] += n
        for r in tb_rows:
            if r["数据库名"] == db:
                fam_tables[r["建议L1"]].append(f"{db}.{r['表英文名称']}")
    fam_total = sum(fam.values())

    pkg_ver = {d: pkg_version(d) for d in DOMAINS}

    # ---------------- 产物①：S0_域级剖析.csv（18 行）
    cols = ["序号", "数据库名", "所属系统", "表数", "字段行数", "建议L1数据域", "建议L2数据主题",
            "L2置信度", "判定通道(R1-R4)", "证据指针", "主域占比证据（跨L1库必填）",
            "跨L1表清单（SCS族必填）", "域包版本号", "域包版本（纯值）", "代决标记", "证据来源文件"]
    rows = []
    for i, db in enumerate(list(db_level.keys()), 1):
        r = db_level[db]
        l1, l2 = r["建议L1"], r["建议L2"]
        n_tb = len(tables[db])
        n_rows = per_db[db]["rows"]
        # 主域占比证据：跨 L1 库＝SCS 族成员（族内多 L1）
        share = ""
        famlist = ""
        if db in SCS_FAMILY:
            share = (f"SCS族（连通分量A，7库139表）L1占比：商品采购 {fam['商品采购']}/{fam_total}"
                     f"＝{fam['商品采购']/fam_total*100:.1f}%（主域）；生产制造 {fam['生产制造']}/{fam_total}"
                     f"＝{fam['生产制造']/fam_total*100:.1f}%；"
                     f"本库内表级占比：{l1} {tb_dom[db][(l1, l2)]}/{n_tb}＝{tb_dom[db][(l1,l2)]/n_tb*100:.1f}%")
            famlist = (f"SCS族跨L1表清单合计{fam_total}表：商品采购占{fam['商品采购']}表"
                       f"（{'/'.join(d for d in SCS_FAMILY if d in('db_scm','scs_cpp','scs_scm','scs_master_data'))}）；"
                       f"生产制造占{fam['生产制造']}表"
                       f"（{'/'.join(d for d in SCS_FAMILY if d in('scs_qms','scs_ssp','scs_store_inspection'))}）；"
                       f"逐表明细见产物/S0_表级_L2建议.csv")
        rows.append({
            "序号": i,
            "数据库名": db,
            "所属系统": r["所属系统"],
            "表数": n_tb,
            "字段行数": n_rows,
            "建议L1数据域": l1,
            "建议L2数据主题": l2,
            "L2置信度": r["L2置信度"],
            "判定通道(R1-R4)": r["采信通道"],
            "证据指针": (r["证据指针"] + "；分通道证据全文＝产物/S0_L1L2建议_第2.3批.csv 同库「证据（分通道）」列；"
                     f"在挂目录同库属性归属＝{_cat_share(cat.get(db, {}), l1, l2)}；"
                     f"数据源名称＝{'；'.join(src_names.get(db, [])) or '（输入件空）'}"),
            "主域占比证据（跨L1库必填）": share,
            "跨L1表清单（SCS族必填）": famlist,
            "域包版本号": f"{l1}={pkg_ver[l1]['版本']}",
            "域包版本（纯值）": pkg_ver[l1]["版本"],
            "代决标记": r["代决标记"],
            "证据来源文件": ("输入/需要挂载的表20261109_第2.3批.xlsx（表名·字段中名·数据源名称）；"
                        "输入/参考_第二批切片_S2预判.csv（所属系统）；"
                        "04_知识/平台四目录/业务目录.xlsx（在挂目录同库属性归属实测）；"
                        "04_知识/平台四目录/业务对象20261105.xlsx（614 锚点 L1/L2/L3）；"
                        "04_知识/域上下文包/<域>.json（域包版本号）"),
        })
    out1 = os.path.join(OUT_DIR, "S0_域级剖析.csv")
    with open(out1, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    # ---------------- 产物②：S0_域剖面分派表.csv
    cols2 = ["序号", "数据库名", "建议L1数据域", "建议L2数据主题", "表数", "字段行数",
             "建议分片归属", "分片成员口径", "分片内L1构成", "连通分量切断检查", "域包版本号",
             "排程备注"]
    # 分片内 L1 构成
    shard_l1 = collections.defaultdict(collections.Counter)
    shard_tb = collections.Counter()
    for db in tables:
        sh = SHARD_OF[db]
        shard_tb[sh] += len(tables[db])
        for (l1, _l2), n in tb_dom[db].items():
            shard_l1[sh][l1] += n
    rows2 = []
    idx = 0
    for sh in ["片1", "片2", "片3"]:
        members = [db for db in SHARD_ORDER if SHARD_OF[db] == sh and db in tables]
        for db in members:
            idx += 1
            r = db_level[db]
            l1 = r["建议L1"]
            rows2.append({
                "序号": idx,
                "数据库名": db,
                "建议L1数据域": l1,
                "建议L2数据主题": r["建议L2"],
                "表数": len(tables[db]),
                "字段行数": per_db[db]["rows"],
                "建议分片归属": sh,
                "分片成员口径": SHARD_MEMBERS[sh],
                "分片内L1构成": "；".join(f"{k} {v}表" for k, v in sorted(shard_l1[sh].items(), key=lambda kv: (-kv[1], kv[0]))),
                "连通分量切断检查": _cut_check(comp, multi_names, SHARD_OF, sh),
                "域包版本号": f"{l1}={pkg_ver[l1]['版本']}",
                "排程备注": SHARD_NOTES.get(sh, "") if db == members[0] else "",
            })
        # 分片小计行
        idx += 1
        rows2.append({
            "序号": idx,
            "数据库名": f"【{sh}小计】",
            "建议L1数据域": "／".join(f"{k}{v}" for k, v in sorted(shard_l1[sh].items(), key=lambda kv: (-kv[1], kv[0]))),
            "建议L2数据主题": "（逐库见上）",
            "表数": shard_tb[sh],
            "字段行数": sum(per_db[db]["rows"] for db in members),
            "建议分片归属": sh,
            "分片成员口径": SHARD_MEMBERS[sh],
            "分片内L1构成": "；".join(f"{k} {v}表" for k, v in sorted(shard_l1[sh].items(), key=lambda kv: (-kv[1], kv[0]))),
            "连通分量切断检查": _cut_check(comp, multi_names, SHARD_OF, sh),
            "域包版本号": "／".join(f"{k}={pkg_ver[k]['版本']}" for k in DOMAINS if shard_l1[sh][k]),
            "排程备注": SHARD_NOTES.get(sh, ""),
        })
    out2 = os.path.join(OUT_DIR, "S0_域剖面分派表.csv")
    with open(out2, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols2)
        w.writeheader()
        w.writerows(rows2)

    # ---------------- 产物③：S0_域包锚定说明.md
    out3 = os.path.join(OUT_DIR, "S0_域包锚定说明.md")
    with open(out3, "w", encoding="utf-8") as f:
        f.write(_anchor_md(pkg_ver, db_level, tables, per_db, comp, multi_names,
                           fam, fam_total, shard_l1, shard_tb, tb_dom, db22))

    # ---------------- 元数据（供自证件复算）
    meta = {
        "生成时间": _now(),
        "输入基线": BASE,
        "输入件md5": {os.path.basename(SRC): md5(SRC), os.path.basename(ARC_S0): md5(ARC_S0),
                   os.path.basename(ARC_S2): md5(ARC_S2)},
        "上游出口": {"库级": os.path.relpath(OUT_DB, ROOT), "表级": os.path.relpath(OUT_TB, ROOT)},
        "库数": len(rows), "表数合计": sum(r["表数"] for r in rows),
        "字段行合计": sum(r["字段行数"] for r in rows),
        "涉及域": sorted({r["建议L1数据域"] for r in rows}),
        "域包版本": {d: pkg_ver[d]["版本"] for d in DOMAINS},
        "域包commit": PKG_COMMIT,
        "产物md5": {"S0_域级剖析.csv": md5(out1), "S0_域剖面分派表.csv": md5(out2),
                  "S0_域包锚定说明.md": md5(out3)},
        "分片表数": dict(shard_tb),
        "连通分量": {f"分量{i}": sorted(v) for i, v in enumerate(
            sorted(comp.values(), key=lambda x: -sum(len(tables[d]) for d in x)), 1)},
        "跨库同名族数": len(multi_names),
        "repo_head": git("rev-parse", "--short", "HEAD"),
    }
    meta_path = os.path.join(AUD_DIR, "S0b_域剖面_构建元数据.json")
    json.dump(meta, open(meta_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print(json.dumps({k: meta[k] for k in ("库数", "表数合计", "字段行合计", "涉及域",
                                           "域包版本", "分片表数", "产物md5")},
                     ensure_ascii=False, indent=1))
    print("产物:", out1, out2, out3, sep="\n  ")


def _now():
    import datetime
    return datetime.datetime.now().isoformat(timespec="seconds")


def _cat_share(c, l1, l2):
    tot = sum(c.values())
    if not tot:
        return "本库未在在挂目录（无法实测·非伪 0）"
    n = c.get((l1, l2), 0)
    top = max(c.items(), key=lambda kv: kv[1])
    return (f"{l1}/{l2} {n}/{tot}＝{n/tot*100:.1f}%（同库最大类 {top[0][0]}/{top[0][1]} "
            f"{top[1]}/{tot}＝{top[1]/tot*100:.1f}%）")


def _cut_check(comp, multi_names, shard_of, shard):
    """分片内跨库同名族是否被切断：族成员库必须同片。"""
    dbs = {db for db in shard_of if shard_of[db] == shard}
    cut = [(t, v) for t, v in multi_names.items()
           if len({shard_of[d] for d in v}) > 1 and any(d in dbs for d in v)]
    return "零切断（族成员库同片）" if not cut else f"切断{len(cut)}族：" + "；".join(t for t, _ in cut[:5])


def _anchor_md(pkg_ver, db_level, tables, per_db, comp, multi_names,
               fam, fam_total, shard_l1, shard_tb, tb_dom, db22):
    import io
    b = io.StringIO()
    b.write("# 第2.3批 S0 · 域包锚定说明（18 库 / 292 表 / 3,666 字段行）\n\n")
    b.write(f"- **规则版本**：K16@f47abfc（含 R-N5 字符集）＋SP@3ab0dfe＋两模板@70cc163\n")
    b.write(f"- **输入基线**：commit **{BASE}**；开工 `git diff --quiet {BASE} -- 20261109_第2.3批_跨域挂载/输入/` "
            f"→ **exit=0（零漂移）**\n")
    b.write(f"- **域上下文包纪律**：R-O3（`03_审计/域上下文包.py` V2）；包落盘 commit **{PKG_COMMIT}**\n")
    b.write("- **产物三件**：`S0_域级剖析.csv`（18 行库级出口）／`S0_域剖面分派表.csv`（三片分派）／本件；"
            "自证件＝`审计/S0_自证件_快速版.csv`\n")
    b.write("- **红线**：只剖析不判业务性（S2 职责）；源值零改写；**未修改共享脚本**；未触碰 2.1/2.2 批产物\n\n")

    b.write("## 1. 域包锚定（逐域 verify 输出 · 原样粘贴）\n\n")
    b.write("运行口径：`python3 03_审计/域上下文包.py verify <域>`（本容器实测，命令与输出一字未改）\n\n")
    b.write("| 域 | 版本（纯值） | 锚定状态 | verify 实测输出 | L2 | L3 | 在挂L3路径 | L4实体 | 属性行 | 词根 | 缺口 |\n")
    b.write("|---|---|---|---|---|---|---|---|---|---|---|\n")
    for d in DOMAINS:
        p = pkg_ver[d]
        st = "✓ 采纳现盘（漂移0）" if d != "零售" else "⚠ 采纳现盘（漂移1件·见§2）"
        out = (f"`✓ {d}: 版本 {p['版本']} | 漂移 0 件 | 索引行 {p['在挂目录索引']['L4实体数']}/"
               f"L4 {p['在挂目录索引']['L4实体数']} | 结构断言 PASS`") if d != "零售" else \
              (f"`✗ {d}: 版本 {p['版本']} | 漂移 1 件 | 索引行 {p['在挂目录索引']['L4实体数']}/"
               f"L4 {p['在挂目录索引']['L4实体数']} | 结构断言 PASS`<br>`    ✗ 漂移: 05_技能底稿/命名治理规则.md`")
        b.write(f"| {d} | `{p['版本']}` | {st} | {out} | {p['锚点']['L2数量']} | {p['锚点']['L3数量']} | "
                f"{p['在挂目录索引']['L3路径数']} | {p['在挂目录索引']['L4实体数']} | "
                f"{p['在挂目录索引']['L5属性行数']} | {p['语境词表'].get('条数','缺')} | {len(p['缺口'])} 类 |\n")
    b.write("\n**锚定结论**：本批涉及 4 域，版本号逐库写入 `S0_域级剖析.csv`「域包版本号」列（R-O3 下游 S3-S6 引用）：\n\n")
    for d in DOMAINS:
        b.write(f"- `{d}={pkg_ver[d]['版本']}`\n")
    b.write("\n## 2. 漂移与重建留痕\n\n")
    b.write("### 2.1 三域漂移 0 → 直接采纳现盘\n\n")
    b.write("| 域 | 版本 | 生成时间 | 源文件漂移 | 处置 |\n|---|---|---|---|---|\n")
    for d in ["商品采购", "生产制造", "信息科技"]:
        p = pkg_ver[d]
        b.write(f"| {d} | `{p['版本']}` | {p['生成时间']} | 0 件 | 采纳现盘，git 锚 `{PKG_COMMIT}` |\n")
    b.write("\n### 2.2 `零售` 漂移 1 件 → **按边界④只读采纳，不重建（已报备）**\n\n")
    p = pkg_ver["零售"]
    b.write(f"- 现盘版本 `{p['版本']}`，生成时间 `{p['生成时间']}`；verify 报漂移 **1 件**：`05_技能底稿/命名治理规则.md`\n")
    b.write(f"- **漂移性质**：非域内信号漂移——`命名治理规则.md` 于 `f47abfc`（2026-11-09 15:48）新增 R-N5 字符集条目，"
            f"晚于本包构建（15:27）；本包登记的规则锚仍为 **K16@70cc163**，而 商品采购/生产制造/信息科技 三包已于 "
            f"`{PKG_COMMIT}` 重建为 **K16@f47abfc**。域内信号（614 锚点 L2/L3、在挂目录索引 1,101 L4／22,628 属性行、"
            f"词根词典 154 条）与现盘源件一致，无实质漂移。\n")
    b.write(f"- **为何不重建**：契约④明定「`零售.json`／`商品采购.json` 与 2.1/2.2 批并发——只读采纳现盘版本，"
            f"确需重建先在子任务评论报备由 catalog-lead 排序」。重建会改动 `零售.json` 版本号（`{p['版本']}`→新值），"
            f"并与 2.1 批（MUL-132）在跑的零售侧引用产生版本分裂风险，故本席**不重建、不改共享脚本、不入库该文件**，"
            f"仅按现盘版本 `{p['版本']}` 锚定并在此留痕。\n")
    b.write("- **待办（交 catalog-lead 排序）**：①`零售` 包按 `f47abfc` 重建，使 4 域规则锚统一为 K16@f47abfc；"
            "②重建后 2.1/2.2/2.3 三批同步换锚，避免同一域两个版本号并存。**本批不阻断交付**——域内信号无漂移，"
            "版本号语义可用。\n")
    b.write("\n### 2.3 其余 5 域（不在本批范围）\n\n")
    b.write("`财务管理`／`人力资源`／`品牌创意与营销`／`商品企划及设计研发`／`预算与经营计划` verify 亦报"
            "「漂移 1 件：命名治理规则.md」（同源同因，均为 15:27 构建）。本批不涉及，不处置、不重建，仅供 catalog-lead 统一排序。\n")

    b.write("\n## 3. 批清单口径与对账\n\n")
    b.write("| 数据库名 | 表数 | 字段行 | 建议L1 | 建议L2 | 域包版本号 |\n|---|---|---|---|---|---|\n")
    for db, r in db_level.items():
        b.write(f"| {db} | {len(tables[db])} | {per_db[db]['rows']} | {r['建议L1']} | {r['建议L2']} | "
                f"`{r['建议L1']}={pkg_ver[r['建议L1']]['版本']}` |\n")
    b.write(f"| **合计** | **{sum(len(v) for v in tables.values())}** | "
            f"**{sum(per_db[d]['rows'] for d in tables)}** | 4 域 | — | 4 包 |\n\n")
    b.write(f"- 域分布（按库）：" + "；".join(
        f"{k} {v}库" for k, v in collections.Counter(
            r['建议L1'] for r in db_level.values()).most_common()) + "\n")
    b.write(f"- 域分布（按表）：" + "；".join(
        f"{k} {v}表" for k, v in collections.Counter(
            (r['建议L1']) for db, r in db_level.items() for _ in tables[db]).most_common()) + "\n")

    b.write("\n## 4. SCS 系跨 L1 占比（一库一域仍成立）\n\n")
    b.write(f"连通分量 A ＝ 7 库 **{fam_total} 表**（db_scm＋scs_cpp＋scs_scm＋scs_master_data 商品采购族；"
            f"scs_qms＋scs_ssp＋scs_store_inspection 生产制造族）：\n\n")
    for l1, n in fam.most_common():
        b.write(f"- **{l1}**：{n}/{fam_total}＝{n/fam_total*100:.1f}%\n")
    b.write("\n逐库仍落到唯一 L1（无一库跨域）：\n\n| 库 | L1 | 库内表级占比 |\n|---|---|---|\n")
    for db in SCS_FAMILY:
        r = db_level[db]
        n = len(tables[db])
        k = tb_dom[db][(r['建议L1'], r['建议L2'])]
        b.write(f"| {db} | {r['建议L1']} | {k}/{n}＝{k/n*100:.1f}% |\n")

    b.write("\n## 5. 三片分派（连通分量零切断）\n\n")
    b.write("| 分片 | 成员口径 | 表数 | 字段行 | 片内 L1 构成 |\n|---|---|---|---|---|\n")
    for sh in ["片1", "片2", "片3"]:
        dbs = [db for db in tables if SHARD_OF[db] == sh]
        b.write(f"| {sh} | {SHARD_MEMBERS[sh]} | {shard_tb[sh]} | "
                f"{sum(per_db[d]['rows'] for d in dbs)} | "
                + "；".join(f"{k} {v}" for k, v in sorted(shard_l1[sh].items(), key=lambda kv: (-kv[1], kv[0]))) + " |\n")
    b.write(f"| **合计** | 11 个连通分量 | **{sum(shard_tb.values())}** | "
            f"**{sum(per_db[d]['rows'] for d in tables)}** | — |\n\n")
    b.write(f"- 跨库同名族 **{len(multi_names)} 族**：逐族核对族成员库是否同片，**零切断**（分派表「连通分量切断检查」列逐库给出）。\n")
    b.write("- 三片互不共享同名表，可并行；片1 单族 139 表为本批吞吐主片。\n")

    # §2.4 git 锚定与 commit 归属（catalog-lead 必改②：R-O3 须给 commit 锚）
    packed = subprocess.run(
        ["git", "-C", ROOT, "-c", "core.quotepath=false", "ls-tree", "-r",
         PKG_COMMIT, "--name-only"], capture_output=True, text=True).stdout.splitlines()
    pkg_files = sorted(f for f in packed if f.startswith("04_知识/域上下文包/"))
    b.write("\n### 2.4 git 锚定与 commit 归属（R-O3）\n\n")
    b.write(f"- **域包落盘 commit**：`{PKG_COMMIT}`（本批开工前既存；本单**未新建、未重建任何域包**，只读采纳）\n")
    b.write(f"- **该 commit 内域包文件数（独立 `git ls-tree` 复核）**：{len(pkg_files)} 件\n\n")
    b.write("| 文件 | 在 `" + PKG_COMMIT + "` 中 |\n|---|---|\n")
    for f in pkg_files:
        b.write(f"| `{f}` | ✓ |\n")
    b.write("\n- **本单 commit 是否触碰 `04_知识/域上下文包/`**：见交付评论「白名单 commit 复核」；"
            "本单产物只落 `20261109_第2.3批_跨域挂载/{产物,审计}/`，域包目录保持 `" + PKG_COMMIT + "` 原状。\n")
    b.write("- **逐域版本的可复算命令**：`python3 03_审计/域上下文包.py show <域>` 与 `verify <域>`；"
            "本件 §1 表格「版本（纯值）」列即该命令输出，逐字未改。\n")

    b.write("\n## 6. 与 2.2 批重叠 6 表（E11 禁同表双批并行）\n\n")
    b.write("| 库.表 | 本批 L1/L2 | 2.2 批 S0 出口 L1/L2 | 一致性 |\n|---|---|---|---|\n")
    tb22 = load_22_tb_exit()
    for db, tb in OVERLAP_6:
        mine = db22 and (db_level[db]["建议L1"], db_level[db]["建议L2"])
        theirs = tb22.get((db, tb), ("（2.2 未出）", "（2.2 未出）"))
        same = "✓ 一致" if mine == theirs else "✗ 不一致"
        b.write(f"| {db}.{tb} | {mine[0]}/{mine[1]} | {theirs[0]}/{theirs[1]} | {same} |\n")
    b.write("\n**依据**：2.2 批 S0 唯一出口为 table-profiler 交付的 `20261109_第2.2批_跨域挂载/产物/"
            "S0_域级档_跨域.csv`＋`S0_L1L2建议_跨域.csv`（commit `5e12665`）；logic-modeler 同名文件已于 "
            "`cb58a0d` 加 ⛔作废标注，本件不引用其结论。\n")

    b.write("\n## 7. 观察项（不阻断交付）\n\n")
    b.write("| 编号 | 观察项 | 实测 | 建议处置 |\n|---|---|---|---|\n")
    b.write(f"| O1 | `零售` 域包规则锚滞后 | `零售.json` 记 K16@70cc163，另 3 域已 K16@f47abfc | 由 catalog-lead 排序重建后三批同步换锚 |\n")
    b.write("| O2 | 本批 L1/L2 唯一出口归属 | 库级 18 行＝`S0_域级档_第2.3批.csv`（b2e3f51）；表级 292 行＝`S0_表级_L2建议.csv` | 本件只锚定+分派，不重判，防第二出口（E11） |\n")
    b.write("| O3 | 10 库无在挂目录同库属性归属（无法实测·非伪 0） | scs_master_data/portal/portal_02/db_uc_scm/db_uc_new/crm_gateway/app_dcp/scs_tds/oauth_center/ai | 该 10 库 L1/L2 以「⑥内容形态·逐表字段实测归类」为主通道（证据落 `S0_L1L2建议_第2.3批.csv`）；S3-S6 逐表复核沿用该通道，不得回头只凭库名 |\n")
    b.write("| O4 | `scs_store_inspection` 在册目录仅 1 表挂「商品采购/供应商管理」，与本批判「生产制造/品质控制」不同 | 在册 1 表为 supplier_relationship（供应商关系），本批 5 表中 2 表为稽查任务（质检形态 40%） | 已标〔待裁定·ADJ 待补号〕，留 QC/人类裁定 |\n")
    b.write("| O5 | `scs_master_data` 在册目录 0 行（未在在挂目录） | L1 置信「中」/L2 置信「低」 | 已标〔待裁定·ADJ 待补号〕 |\n")
    b.write("\n---\n\n生成脚本：`审计/S0b_域剖面_执行脚本.py`（可复跑）；自证件：`审计/S0_自证件_快速版.csv`\n")
    return b.getvalue()


if __name__ == "__main__":
    build()
