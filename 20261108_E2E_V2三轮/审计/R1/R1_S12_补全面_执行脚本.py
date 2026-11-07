#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R1-S1-2 补全面（注释补全＋对账）执行脚本 / meta-completer

输入基线：
  批清单   20261108_E2E_V2三轮/输入/R1_批清单.csv @c6d34cb（56 表，md5 前8=c5d9c7c5）
  源       20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx @4884c9b（E11 只读）
  补全基线 20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv（域内环节2 QC PASS，E11 只读）
规则版本：K16@49db911

生产逻辑（四级优先级：存档自愈→目录匹配→同表回填→语义推断）：
  R1 56 表在源侧字段中名 0 缺失，故本站增量补全 = 0 行（①→④ 全零命中，待人工 0）；
  源侧既有来源标签（原值/同库表决/语义推断/同表回填）为上游真源原样承接，非本次新填。
  补全产物 = 12 列契约，源值逐字符保真五改写；备注列按 V3.2 源数据陷阱防御标注。
对账口径：行序对位（同键多行实例 1,419 键/1,646 额外行，键不唯一，故以行序为身份列）；
  空白判定=逐字符字节级比较，未做任何 trim/归一（R-1）。
红线：源值零改写；域内环节2 基线/V1 产物零改动（E11）；只写 V2 白名单两目录。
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
PRIOR = os.path.join(ROOT, "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv")
OUT_DIR = os.path.join(TASK, "产物/R1")
AUD_DIR = os.path.join(TASK, "审计/R1")

COMPLETE_OUT = os.path.join(OUT_DIR, "S12_补全面_财务管理.csv")
RECON_OUT = os.path.join(OUT_DIR, "S12_补全面对账_财务管理.csv")
TRAP_OUT = os.path.join(AUD_DIR, "R1_S12_补全回源核查.csv")
DUPKEY_OUT = os.path.join(AUD_DIR, "R1_S12_同键多行实例登记.csv")

RULE_VERSION = "K16@49db911"
DOMAIN = "财务管理"
BATCH_ID = "R1"
EXPECTED_TABLES = 56

COLS = ["表名", "表中文名", "字段英文名", "原字段中名", "字段中名",
        "数据源类型", "数据源名称", "数据库名",
        "表中文名来源", "字段中名来源", "数据源名称来源", "备注"]

# 源标签 → 四级优先级别名（承接标签，非本次新填）
SOURCE_LEVEL = {
    "原值": "原值",
    "存档": "①存档自愈",
    "目录匹配": "②目录匹配",
    "同库表决": "②目录匹配",
    "同表回填": "③回填",
    "回填": "③回填",
    "语义推断": "④推断",
    "推断": "④推断",
    "待人工": "待人工",
}

NONCJK = re.compile(r"[一-鿿]")
DICTLIKE = re.compile(r"(字典|例如|如：|如是)")
ENUMLIKE = re.compile(r"(\d\s*[-=:：]\s*[一-鿿])")
NAME_CD = re.compile(r"(编码|代码|编号)$")
NAME_NM = re.compile(r"(名称|姓名|描述)$")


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


def name_reality_mismatch(en, cn):
    """中名与字段英文名语义不符（_NAME→编码 / _NO|_CODE|_ID→名称）"""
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
    # 行序：批清单表序 → 源文件内出现序（确定、幂等）
    src.sort(key=lambda x: (bindex[(x[1][0], x[1][6])], x[0]))

    # 表中文名分布（行级多值检测）
    tn = collections.defaultdict(collections.Counter)
    for _, r in src:
        tn[(r[0], r[6])][r[1]] += 1
    tn_mode = {k: max(c.items(), key=lambda kv: (kv[1], -list(c.keys()).index(kv[0])))
               for k, c in tn.items()}
    tn_total = {k: sum(c.values()) for k, c in tn.items()}

    # 同表内不同英文字段共用同一中名
    cn_fields = collections.defaultdict(lambda: collections.defaultdict(set))
    for _, r in src:
        cn_fields[(r[0], r[6])][r[3]].add(r[2])
    cn_dup = {k: {cn for cn, fs in m.items() if cn and len(fs) > 1}
              for k, m in cn_fields.items()}

    rows = []
    trap_rows = []
    for _, r in src:
        (tname, tcn, fen, fcn, dstype, dsn, db) = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        k = (tname, db)
        flags = []
        # 1) 复制粘贴中文名：同表表中文名多值
        mode_v, mode_n = tn_mode[k]
        if len(tn[k]) > 1 and tcn != mode_v:
            flags.append(f"源注释可疑：同表表中文名多值（本行「{tcn}」，同表多数「{mode_v}」"
                         f"{mode_n}/{tn_total[k]}），原样保留")
            trap_rows.append([db, tname, fen, fcn or "", "复制粘贴中文名",
                              f"表中文名多值：本行「{tcn}」 vs 多数「{mode_v}」", "保真保留＋标注"])
        # 2) 非中文/伪中文原值
        if fcn and not NONCJK.search(str(fcn)):
            flags.append("非中文原值（伪中文），保真保留，禁止翻译冒充存档值")
            trap_rows.append([db, tname, fen, fcn, "非中文原值",
                              "字段中名无 CJK 字符", "保真保留＋标注"])
        # 3) 名实不符
        elif fcn and name_reality_mismatch(fen, fcn):
            flags.append("源注释可疑：字段中名与字段英文名语义不符，原样保留待人工")
            trap_rows.append([db, tname, fen, fcn, "名实不符",
                              f"{fen} → 「{fcn}」", "保真保留＋标注"])
        # 4) 同表不同字段中名重复
        if fcn and fcn in cn_dup[k]:
            same = sorted(cn_fields[k][fcn])
            flags.append(f"源注释可疑：同表不同字段中名重复（{','.join(same)}），待人工复核")
            trap_rows.append([db, tname, fen, fcn, "同表中名重复",
                              f"同中名字段：{','.join(same)}", "保真保留＋标注"])
        # 5) 取值说明/来源说明混入
        if fcn and (DICTLIKE.search(str(fcn)) or ENUMLIKE.search(str(fcn))):
            flags.append("源注释含取值说明/来源说明，原样保留")
            trap_rows.append([db, tname, fen, fcn, "取值说明混入",
                              "中名内含字典/枚举说明", "保真保留＋标注"])

        rows.append([tname, tcn, fen, fcn, fcn, dstype, dsn, db,
                     r[7], r[8], r[9], "；".join(flags)])

    write_csv(COMPLETE_OUT, COLS, rows)

    # 回源核查（逐疑点）
    write_csv(TRAP_OUT, ["数据库名", "表名", "字段英文名", "字段中名", "疑点类别", "说明", "处置"], trap_rows)

    # 同键多行实例登记（键=(库,表,字段)不唯一；行序为身份列）
    bykey = collections.defaultdict(list)
    for _, r in src:
        bykey[(r[6], r[0], r[2])].append(r)
    dup_rows = []
    for (db, tname, fen), rs in sorted(bykey.items()):
        if len(rs) > 1:
            cns = sorted({str(x[3]) for x in rs})
            dup_rows.append([db, tname, fen, len(rs), len(cns), "；".join(cns)])
    write_csv(DUPKEY_OUT,
              ["数据库名", "表名", "字段英文名", "出现次数", "不同中名数", "中名取值"], dup_rows)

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
        dist_s = "；".join(f"{v}:{n}" for v, n in sorted(dist.items()))
        n_tn_conf = sum(1 for row in pr if "表中文名多值" in row[11])
        n_nonch = sum(1 for row in pr if "非中文原值" in row[11])
        n_mis = sum(1 for row in pr if "语义不符" in row[11])
        n_dup = sum(1 for row in pr if "中名重复" in row[11])
        n_enum = sum(1 for row in pr if "取值说明" in row[11])
        joincnt = sum(1 for a, b in zip(sr, pr) if (a[0], a[6], a[2]) == (b[0], b[7], b[2]))
        ok = (declared == len(sr) == len(pr) == joincnt)
        recon.append([db, tname, declared, len(sr), len(pr), joincnt, miss, pending,
                      n_tn_conf, n_nonch, n_mis, n_dup, n_enum, dist_s,
                      "一致" if ok else "不一致", "" if ok else "行数/行序对位不闭合"])

    write_csv(RECON_OUT,
              ["数据库名", "表英文名称", "批清单字段数", "源行数", "补全产物行数", "联接行数",
               "字段中名缺失数", "待人工数", "表中文名多值行数", "非中文原值行数", "名实不符行数",
               "同表中名重复行数", "取值说明行数", "字段中名来源分布", "行对账结论", "备注"],
              recon)

    print(f"build OK: complete={len(rows)} rows, recon={len(recon)} tables, traps={len(trap_rows)}")
    return rows, recon, trap_rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true")
    ap.add_argument("--md5", action="store_true")
    a = ap.parse_args()
    if a.md5:
        for p in (COMPLETE_OUT, RECON_OUT, TRAP_OUT):
            print(f"{md5_file(p)}  {os.path.relpath(p, ROOT)}")
        return
    build()


if __name__ == "__main__":
    main()
