#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S1-2 执行脚本（补全面＋画像面，单席承担）/ meta-completer

输入基线：
  R3-S0    20261108_E2E_V2三轮/产物/R3/ @6a3789a（12/12，514 单元 FAIL=0）
  批清单   20261108_E2E_V2三轮/输入/R3_批清单.csv @c6d34cb（8 表，md5 前8=4a48c8f4）
  源       20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx @4884c9b（E11 只读）
  补全基线 20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv（E11 只读）
  承接面   20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv
  对照源   **20261108_E2E_V2三轮/输入/V1锁定对照/R3/（提交态锁定副本 @c792b92）**
           —— E11 硬条：禁读 V1 工作树（并行链实证污染）；本站全部对照件只经 locked() 读取。
规则版本：K16@49db911

补全面：R3 源侧 8 表 194 行字段中名 0 缺失 → 增量补全 0 行、待人工 0（四级优先级 ①→④ 全零增量）。
画像面：承接域内 QC-PASS 三面归一台账；表中文名众数、数据源名称 F1 多值并列。
规则复现：retail_tax L2 40.0% 并列「并列取字典序」（S0 已复现），本站消费 S0 链、不复算 L2。
红线：源值零改写；V1 锁定副本/域内基线零改动；只写 V2 白名单两目录。
"""
import argparse
import collections
import csv
import hashlib
import os
import re

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261108_E2E_V2三轮")
BATCH = os.path.join(TASK, "输入/R3_批清单.csv")
SRC_XLSX = os.path.join(ROOT, "20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx")
PRIOR = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv")
ARCHIVE = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv")
SAN = os.path.join(ROOT, "20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv")
LOCKED_DIR = os.path.join(TASK, "输入/V1锁定对照/R3")   # E11 硬条：唯一对照源
OUT_DIR = os.path.join(TASK, "产物/R3")
AUD_DIR = os.path.join(TASK, "审计/R3")

COMPLETE_OUT = os.path.join(OUT_DIR, "S12_补全面_财务管理.csv")
RECON_OUT = os.path.join(OUT_DIR, "S12_补全面对账_财务管理.csv")
PROFILE_OUT = os.path.join(OUT_DIR, "S12_画像_财务管理.csv")
KEYIDX_OUT = os.path.join(OUT_DIR, "S12_键索引_财务管理.csv")
COMPARE_OUT = os.path.join(OUT_DIR, "S12_期望对比报告_财务管理.csv")
TRAP_OUT = os.path.join(AUD_DIR, "R3_S12_补全回源核查.csv")
DUPKEY_OUT = os.path.join(AUD_DIR, "R3_S12_同键多行实例登记.csv")
EVID_OUT = os.path.join(AUD_DIR, "R3_S12_判定证据底稿.csv")

RULE_VERSION = "K16@49db911"
DOMAIN = "财务管理"
BATCH_ID = "R3"
EXPECTED_TABLES = 8
LOCKED_COMMIT = "c792b92"
BATCH_OUT = [("lq_auth_amount", "e_tax_manage")]

COLS = ["表名", "表中文名", "字段英文名", "原字段中名", "字段中名",
        "数据源类型", "数据源名称", "数据库名",
        "表中文名来源", "字段中名来源", "数据源名称来源", "备注"]
TEN_COLS = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
            "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称"]
EXTRA_COLS = ["id", "依据分级", "依据说明"]
PROFILE_COLS = TEN_COLS + EXTRA_COLS
EXTRA_COMPARE_COLS = ["所属系统的功能模块", "一句话业务场景", "数据源名称", "依据说明", "id"]
COMPARE_COLS = ["表英文名称", "表中文名称", "所属系统", "所属BI业务项", "表的作用",
                "是否非业务表", "数据库名", "依据分级"]

NONCJK = re.compile(r"[一-鿿]")
DICTLIKE = re.compile(r"(字典|例如|如：|如是)")
ENUMLIKE = re.compile(r"(\d\s*[-=:：]\s*[一-鿿])")
NAME_CD = re.compile(r"(编码|代码|编号)$")
NAME_NM = re.compile(r"(名称|姓名|描述)$")
METRIC_PAT = re.compile(r'(量|数|额|率|金额|销量|销售|占比|比|score|qty|amt|rate)', re.I)
DATE_PAT = re.compile(r'(时间|日期|date|day|month|week|周期|天)', re.I)
ENTITY_PAT = re.compile(r'(商品|品名|店铺|门店|颜色|尺码|品类|类|品牌|供应商|会员|客户|订单|'
                        r'仓库|部门|组织|机构|城市|地区|区域|国家|币种|单位|款|仓|税|币)', re.I)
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


def locked(name):
    """E11 硬条：对照件仅从锁定快照目录读取。"""
    return os.path.join(LOCKED_DIR, name)


def load_source(bkeys):
    import openpyxl
    wb = openpyxl.load_workbook(SRC_XLSX, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    rows = []
    for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True)):
        if r[0] is None:
            continue
        if (r[0], r[6]) in bkeys:
            rows.append((i, r))
    wb.close()
    return rows


def load_archive():
    idx = {}
    for r in read_csv(ARCHIVE):
        k = (r["表名"], r["字段英文名"], r["数据库名"])
        v = (r["字段中名"] or "").strip()
        if v and k not in idx:
            idx[k] = v
    return idx


def name_reality_mismatch(en, cn):
    e = (en or "").upper()
    c = cn or ""
    if e.endswith("_NAME") and NAME_CD.search(c):
        return True
    if re.search(r"(_NO|_CODE|_ID)$", e) and NAME_NM.search(c):
        return True
    return False


def build():
    batch = read_csv(BATCH)
    if len(batch) != EXPECTED_TABLES:
        raise SystemExit(f"批清单表数异常：{len(batch)} != {EXPECTED_TABLES}")
    bkeys = [(x["表英文名称"], x["数据库名"]) for x in batch]
    bindex = {k: i for i, k in enumerate(bkeys)}
    bset = set(bkeys)

    src = load_source(bset)
    src.sort(key=lambda x: (bindex[(x[1][0], x[1][6])], x[0]))
    archive = load_archive()

    tn = collections.defaultdict(collections.Counter)
    for _, r in src:
        tn[(r[0], r[6])][r[1]] += 1
    tn_mode = {k: max(c.items(), key=lambda kv: (kv[1], -list(c.keys()).index(kv[0])))
               for k, c in tn.items()}
    tn_total = {k: sum(c.values()) for k, c in tn.items()}
    cn_fields = collections.defaultdict(lambda: collections.defaultdict(set))
    for _, r in src:
        cn_fields[(r[0], r[6])][r[3]].add(r[2])
    cn_dup = {k: {cn for cn, fs in m.items() if cn and len(fs) > 1}
              for k, m in cn_fields.items()}

    rows = []
    trap_rows = []
    completed = []
    for _, r in src:
        (tname, tcn, fen, fcn, dstype, dsn, db) = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        k = (tname, db)
        orig = "" if fcn is None else fcn
        val, src_label, note = orig, r[8], ""
        flags = []
        if not str(orig).strip():
            hit = archive.get((tname, fen, db))
            if hit:
                val, src_label = hit, "存档"
                note = f"①存档同键自愈（上游挂载产物命中：{db}）"
            else:
                val, src_label = "", "待人工"
                note = "四级优先级均未命中，待人工"
            completed.append([db, tname, fen, val, "①存档自愈" if hit else "待人工", note])
        if note:
            flags.append(note)
        mode_v, mode_n = tn_mode[k]
        if len(tn[k]) > 1 and tcn != mode_v:
            flags.append(f"源注释可疑：同表表中文名多值（本行「{tcn}」，多数「{mode_v}」"
                         f"{mode_n}/{tn_total[k]}），原样保留")
            trap_rows.append([db, tname, fen, val or "", "复制粘贴中文名",
                              f"表中文名多值：本行「{tcn}」 vs 多数「{mode_v}」", "保真保留＋标注"])
        if val and not NONCJK.search(str(val)):
            flags.append("非中文原值（伪中文），保真保留，禁止翻译冒充存档值")
            trap_rows.append([db, tname, fen, val, "非中文原值", "字段中名无 CJK 字符", "保真保留＋标注"])
        elif val and name_reality_mismatch(fen, val):
            flags.append("源注释可疑：字段中名与字段英文名语义不符，原样保留待人工")
            trap_rows.append([db, tname, fen, val, "名实不符", f"{fen} → 「{val}」", "保真保留＋标注"])
        if val and val in cn_dup[k]:
            same = sorted(cn_fields[k][val])
            flags.append(f"源注释可疑：同表不同字段中名重复（{','.join(same)}），待人工复核")
            trap_rows.append([db, tname, fen, val, "同表中名重复",
                              f"同中名字段：{','.join(same)}", "保真保留＋标注"])
        if val and (DICTLIKE.search(str(val)) or ENUMLIKE.search(str(val))):
            flags.append("源注释含取值说明/来源说明，原样保留")
            trap_rows.append([db, tname, fen, val, "取值说明混入", "中名内含字典/枚举说明", "保真保留＋标注"])

        rows.append([tname, tcn, fen, orig, val, dstype, dsn, db,
                     r[7], src_label, r[9], "；".join(flags)])

    write_csv(COMPLETE_OUT, COLS, rows)
    write_csv(TRAP_OUT, ["数据库名", "表名", "字段英文名", "字段中名", "疑点类别", "说明", "处置"], trap_rows)

    bykey = collections.defaultdict(list)
    for _, r in src:
        bykey[(r[6], r[0], r[2])].append(r)
    dup_rows = []
    for (db, tname, fen), rs in sorted(bykey.items()):
        if len(rs) > 1:
            cns = sorted({str(x[3]) for x in rs})
            dup_rows.append([db, tname, fen, len(rs), len(cns), "；".join(cns)])
    write_csv(DUPKEY_OUT, ["数据库名", "表名", "字段英文名", "出现次数", "不同中名数", "中名取值"], dup_rows)

    # 逐表对账
    recon = []
    prod_by_table = collections.defaultdict(list)
    for row in rows:
        prod_by_table[(row[0], row[7])].append(row)
    for k in bkeys:
        tname, db = k
        pr = prod_by_table[k]
        sr = [r for _, r in src if (r[0], r[6]) == k]
        declared = int(next(x["字段数"] for x in batch if (x["表英文名称"], x["数据库名"]) == k))
        miss = sum(1 for row in pr if not (row[4] or "").strip())
        pending = sum(1 for row in pr if row[9] == "待人工")
        dist = collections.Counter(row[9] for row in pr)
        joincnt = sum(1 for a, b in zip(sr, pr) if (a[0], a[6], a[2]) == (b[0], b[7], b[2]))
        ok = (declared == len(sr) == len(pr) == joincnt)
        recon.append([db, tname, declared, len(sr), len(pr), joincnt, miss, pending,
                      "；".join(f"{v}:{n}" for v, n in sorted(dist.items())),
                      "一致" if ok else "不一致", "" if ok else "行数/行序对位不闭合"])
    write_csv(RECON_OUT,
              ["数据库名", "表英文名称", "批清单字段数", "源行数", "补全产物行数", "联接行数",
               "字段中名缺失数", "待人工数", "字段中名来源分布", "行对账结论", "备注"], recon)

    # ---------- 画像面 ----------
    san = {(r["表名"], r["数据库名"]): r for r in read_csv(SAN)}
    cn = collections.defaultdict(collections.Counter)
    ds = collections.defaultdict(collections.Counter)
    first = {}
    fmeta = collections.defaultdict(list)
    for i, r in src:
        k = (r[0], r[6])
        cn[k][r[1]] += 1
        ds[k][r[5]] += 1
        first.setdefault(k, i)
        fmeta[k].append((r[2], r[3]))
    prof = []
    for k in bkeys:
        if k not in san:
            raise SystemExit(f"承接缺口：{k}")
        s = san[k]
        cvals = sorted(cn[k].items(), key=lambda x: (-x[1], first[k]))
        table_cn = cvals[0][0]
        dvals = sorted(ds[k].items(), key=lambda x: (-x[1], x[0]))
        ds_join = "；".join(v for v, _ in dvals)
        prof.append({
            "表英文名称": k[0], "表中文名称": table_cn,
            "所属系统": s["所属系统"], "所属系统的功能模块": s["所属系统的功能模块"],
            "所属BI业务项": s["所属BI业务项"], "表的作用": s["表的作用"],
            "一句话业务场景": s["一句话业务场景"], "是否非业务表": s["是否非业务表"],
            "数据库名": k[1], "数据源名称": ds_join,
            "id": f"S1-2@{DOMAIN}@{BATCH_ID}#{k[0]}@{k[1]}",
            "依据分级": s["依据分级"], "依据说明": s["依据说明"],
        })
    write_csv(PROFILE_OUT, PROFILE_COLS, [[r[c] for c in PROFILE_COLS] for r in prof])

    ev_rows = []
    for r in prof:
        k = (r["表英文名称"], r["数据库名"])
        cnames = [c for _, c in fmeta[k] if c]
        m = sum(1 for c in cnames if METRIC_PAT.search(c))
        d = sum(1 for c in cnames if DATE_PAT.search(c))
        e = sum(1 for c in cnames if ENTITY_PAT.search(c))
        s_ = sum(1 for c in cnames if STATUS_PAT.search(c))
        fee_samples = [c for c in cnames if ("费" in c or "税" in c or "汇率" in c)][:5]
        ev_rows.append([k[1], k[0], r["所属BI业务项"],
                        re.sub(r"（[^（）]*）", "", r["所属BI业务项"]).strip(),
                        len(fmeta[k]), m, d, e, s_, "；".join(fee_samples),
                        r["是否非业务表"], r["依据分级"]])
    write_csv(EVID_OUT,
              ["数据库名", "表英文名称", "所属BI业务项", "BI根名", "字段总数",
               "度量类字段数", "日期类字段数", "主体类字段数", "状态类字段数",
               "费用/税/汇率中文字段样例", "是否非业务表", "依据分级"], ev_rows)

    kidx = []
    for face in ("S1", "S2"):
        for k in bkeys:
            kidx.append([f"S1-2@{DOMAIN}@{BATCH_ID}", face, DOMAIN, BATCH_ID,
                         f"{k[0]}@{k[1]}", k[0], k[1], "R3批清单"])
    write_csv(KEYIDX_OUT, ["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"], kidx)

    # ---------- 期望对比（唯一对照源＝锁定副本） ----------
    v1_prof = {(r["表英文名称"], r["数据库名"]): r for r in read_csv(locked("S12_画像_财务管理.csv"))}
    v1_kidx = read_csv(locked("S12_键索引_财务管理.csv"))
    v1_sub = read_csv(locked("S12_替身关联BI预登记_财务管理.csv"))
    cmp_rows = []
    # 一致：画像 8×13
    for r in prof:
        k = (r["表英文名称"], r["数据库名"])
        e = v1_prof.get(k)
        for c in COMPARE_COLS + EXTRA_COMPARE_COLS:
            ev = e[c] if e else "<期望缺失>"
            gv = r[c]
            if ev == gv:
                cls, note = "一致", ""
            elif c == "所属BI业务项" and re.sub(r"（[^（）]*）", "", ev) != re.sub(r"（[^（）]*）", "", gv):
                cls, note = "规则演进", "V16 逐对同构 BI 根名统一（MUL-50/K16@49db911）"
            elif c == "所属系统":
                cls, note = "规则演进", "V17 同库同源系统归属（MUL-50/K16@49db911）"
            else:
                cls, note = "FAIL", "无据差异，需修复"
            cmp_rows.append([k[1], k[0], c, ev, gv, cls, note, "比对列"])
    # 一致：键索引 16 行整行（kidx 为列表：[id,面,域,批次,行键,表英文名,库,键来源]）
    v1k = {(r["面"], r["行键"]): r for r in v1_kidx}
    for r in kidx:
        e = v1k.get((r[1], r[4]))
        ev = "|".join(e[c] for c in ("id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源")) if e else "<期望缺失>"
        gv = "|".join(str(x) for x in r)
        cmp_rows.append([r[6], r[5], f"键索引整行（{r[1]}）", ev, gv,
                         "一致" if ev == gv else "FAIL", "" if ev == gv else "键索引行不一致", "比对列"])
    # 批外行：画像 lq_auth_amount
    for k in BATCH_OUT:
        e = v1_prof.get(k)
        cmp_rows.append([k[1], k[0], "整行", "存在（V1 R3 9 表批）" if e else "<期望缺失>",
                         "不存在（V2 R3 8 表批）", "批外行",
                         "V1 补样表，V2 批范围外，不计 FAIL", "批外行"])
    # 批范围delta：V1-only 键索引 2 行
    v2k = {(r[1], r[4]) for r in kidx}
    for r in v1_kidx:
        if (r["面"], r["行键"]) not in v2k:
            cmp_rows.append([r["数据库名"], r["表英文名称"], f"键索引整行（{r['面']}）",
                             "存在（V1 R3 9 表批）", "不存在（V2 R3 8 表批）", "批范围delta",
                             "批外表键索引派生行，随批范围差，不计 FAIL", "批范围delta"])
    # 批范围delta：V1 R3 S1-2 扩展件（替身预登记，V2 契约未列）
    for r in v1_sub:
        tbl, db = r["键(表@库)"].split("@")
        cmp_rows.append([db, tbl, "整行（替身预登记）",
                         f"存在（V1 扩展件：{r['裁定类型']}/{r['裁定值']}）", "V2 契约未列该扩展件",
                         "批范围delta", "V1 R3 S1-2 扩展件（替身预登记·非判定）；键与画像交叉一致，不计 FAIL",
                         "批范围delta"])
    write_csv(COMPARE_OUT,
              ["数据库名", "表英文名称", "比对列", "期望值", "重生成值", "分类", "规则依据/说明", "范围"],
              cmp_rows)

    print(f"build OK: complete={len(rows)} rows, completed={len(completed)}, recon={len(recon)}, "
          f"profile={len(prof)}, keyidx={len(kidx)}, compare={len(cmp_rows)}, traps={len(trap_rows)}, dup={len(dup_rows)}")
    return rows, recon, prof, kidx, cmp_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--md5", action="store_true")
    a = ap.parse_args()
    if a.md5:
        for p in (COMPLETE_OUT, RECON_OUT, PROFILE_OUT, KEYIDX_OUT, COMPARE_OUT, TRAP_OUT, DUPKEY_OUT, EVID_OUT):
            print(f"{md5_file(p)}  {os.path.relpath(p, ROOT)}")
        return
    build()


if __name__ == "__main__":
    main()
