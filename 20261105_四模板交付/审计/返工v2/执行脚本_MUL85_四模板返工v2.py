# -*- coding: utf-8 -*-
"""
MUL-85 ⑩ 存量四模板返工 v2 — 构建脚本（含自检断言）
三重防线：值级五条 + 名称列纯度 + L4颗粒度（技能 bdc-template-filling §1.5/§1.5.6/§1.7）
输入基线 = commit 4c4a8dc（开工时 HEAD，git 实测）
产物 → 20261105_四模板交付/产物/返工v2/
红线：只填模板不写平台；每个值可溯源；无源即暂缓禁止编造。
"""
import openpyxl, csv, re, os, sys, json, hashlib, zipfile, datetime
from collections import defaultdict, Counter

CW = "/home/knodo/catalog-workspace/"
OUT = CW + "20261105_四模板交付/产物/返工v2/"
os.makedirs(OUT, exist_ok=True)

F_ORIG = {
    "①": CW + "20261105_四模板交付/产物/①数据资产盘点_输入_填充.xlsx",
    "③": CW + "20261105_四模板交付/产物/③L4L5变更申请.xlsx",
    "④v1.0": CW + "20261105_四模板交付/产物/④业务表挂载目录输入.xlsx",
    "④v1.1": CW + "20261105_四模板交付/产物/④业务表挂载目录输入_增量v1.1.xlsx",
    "④v1.2": CW + "20261106_C档表全流程重跑/产物/④业务表挂载目录输入_增量v1.2.xlsx",
    "⑤": CW + "20261105_四模板交付/产物/逻辑实体导入_L4新增_数据目录挂载.xlsx",
}
F_UNI = CW + "20261105_数据目录挂载任务/产物/环节3-4_表画像_全量三面归一汇总.csv"
F_H2 = CW + "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
F_H7 = CW + "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx"
F_DEFER_BASE = CW + "20261105_四模板交付/产物/暂缓清单.csv"
F_PAN = CW + "20261105_数据目录挂载任务/输入/数据目录挂载任务20261105.xlsx"

CJK = re.compile(r"[一-鿿]")
def col(v): return str(v) if v is not None else ""
def hx(hdr, name):
    for i, h in enumerate(hdr):
        if col(h) == name or col(h).lstrip("*") == name:
            return i
    raise KeyError(name + " not in " + str(hdr))
def has_cjk(s): return bool(CJK.search(col(s)))

STATS = {}
DEFER_NEW = []
AUDIT = []

def defer_add(tpl, sheet, obj, cls, reason, ptr):
    DEFER_NEW.append({"模板": tpl, "sheet": sheet, "对象": obj, "原因分类": cls,
                      "原因": reason, "来源指针": ptr})

def audit(name, ok, detail):
    AUDIT.append((name, "PASS" if ok else "FAIL", detail))
    print(("  ok " if ok else "  !! FAIL ") + name + " | " + detail)

# ============================================================ 装载源
print("== 装载源产物 ==")
uni_rows = list(csv.DictReader(open(F_UNI, encoding="utf-8-sig")))
UMAP = {(r["数据库名"], r["表名"]): r for r in uni_rows}
assert len(UMAP) == 1496, f"归一汇总键数 {len(UMAP)}!=1496"

h2_rows = list(csv.DictReader(open(F_H2, encoding="utf-8-sig")))
H2_FIELDS = defaultdict(set)
H2_KEYS = set()
H2_NAMES = defaultdict(set)
for r in h2_rows:
    k = (r["数据库名"], r["表名"])
    H2_FIELDS[k].add(r["字段英文名"])
    H2_KEYS.add(k)
    H2_NAMES[k].add(r["表中文名"])
STATS["环节2"] = {"行": len(h2_rows), "表键": len(H2_KEYS)}

H2_NAMES_S = {k: set(s.strip() for s in v) for k, v in H2_NAMES.items()}
bad = [k for k, r in UMAP.items()
       if r["表中文名（环2口径）"].strip() and r["表中文名（环2口径）"].strip() not in H2_NAMES_S.get(k, set())]
audit("A0_环2口径回源核对（归一汇总环2口径∈环节2该表值集）", not bad, f"违例{len(bad)} {bad[:3]}")

# 挂载输入件（库,表,字段）对集 —— ⑤ 范围断言复用
wbtmp = openpyxl.load_workbook(F_PAN, read_only=True)
wstmp = wbtmp["Sheet1"]
PAN_KEYS = set()
for r in wstmp.iter_rows(min_row=2, values_only=True):
    if r[0] is None: continue
    PAN_KEYS.add((col(r[6]), col(r[0]), col(r[2])))
wbtmp.close()

# ============================================================ L4颗粒度（fix⑥）
print("== L4颗粒度 defer 集合 ==")
wb5r = openpyxl.load_workbook(F_ORIG["⑤"], read_only=True)
ws5r = wb5r["逻辑实体"]
rows5r = list(ws5r.iter_rows(values_only=True))
M5 = {}
for r in rows5r[2:]:
    l4 = col(r[1])
    if not l4: continue
    m = M5.setdefault(l4, {"attrs": set(), "tables": set(), "fields": set(), "rows": 0})
    m["attrs"].add(col(r[3])); m["tables"].add((col(r[22]), col(r[24])))
    m["fields"].add((col(r[24]), col(r[25]))); m["rows"] += 1
wb5r.close()

wb7 = openpyxl.load_workbook(F_H7, read_only=True)
rows03 = list(wb7["03_属性级归属明细_范围内"].iter_rows(values_only=True))
M3 = {}
for r in rows03[2:]:
    l4 = col(r[4])
    if not l4: continue
    m = M3.setdefault(l4, {"attrs": set(), "tables": set(), "fields": set()})
    if col(r[3]): m["attrs"].add(col(r[3]))
    m["tables"].add(col(r[1])); m["fields"].add((col(r[1]), col(r[2])))
wb7.close()

def evaluate(l4, m):
    """fix⑥公式：<2表 且 <8属性 且 无完整字段族 → 暂缓。
    完整字段族=单表L4归属字段数≥该表环节2字段总数（整表成族）。"""
    ntab, nattr = len(m["tables"]), len(m["attrs"])
    complete = False
    if ntab == 1:
        tk = list(m["tables"])[0]
        (db, tb) = tk if isinstance(tk, tuple) else (tk.partition("@")[2], tk.partition("@")[0])
        total = len(H2_FIELDS.get((db, tb), set()))
        complete = total > 0 and len(m["fields"]) >= total
    defer = (ntab < 2) and (nattr < 8) and (not complete)
    return defer, ntab, nattr, complete

_wb3p = openpyxl.load_workbook(F_ORIG["③"], read_only=True)
L4_IN_3 = set()
for _r in _wb3p["变更申请明细"].iter_rows(min_row=2, values_only=True):
    if _r[0] is not None and col(_r[5]):
        L4_IN_3.add(col(_r[5]))
_wb3p.close()
DEFER5, DEFER3 = {}, {}
for l4, m in M5.items():
    d, nt, na, cp = evaluate(l4, m)
    if d: DEFER5[l4] = (nt, na, cp)
for l4 in M3:
    if l4 not in L4_IN_3:
        continue  # ③颗粒度暂缓仅限③实收录L4（M3全集含非③候选）
    d, nt, na, cp = evaluate(l4, M5[l4] if l4 in M5 else M3[l4])
    if d: DEFER3[l4] = (nt, na, cp)
incons = [l for l in DEFER3 if l in M5 and l not in DEFER5]
audit("A1_颗粒度一致性（③defer⊆⑤defer）", not incons, f"违例{len(incons)} {incons[:3]}")
exempt = [l4 for l4, m in M5.items() if len(m["tables"]) < 2 and len(m["attrs"]) < 8 and evaluate(l4, m)[3]]
STATS["颗粒度"] = {"⑤defer数": len(DEFER5), "③defer数": len(DEFER3),
                   "完整族豁免L4数": len(exempt), "豁免清单": exempt}
print(f"  ⑤ defer={len(DEFER5)} ③ defer={len(DEFER3)} 完整族豁免={len(exempt)}")

RE_ZHIJIAN = re.compile(r"只建L4（挂靠\s*(.+?)）\s*$")
def purify_path(p):
    if "｜" in p:
        p = p.split("｜")[-1]
    mch = RE_ZHIJIAN.search(p)
    anchor = None
    if mch:
        anchor = mch.group(1)
        p = p[:mch.start()] + anchor
    return p, anchor

def tbl_comment_fix(k):
    u = UMAP.get(k)
    v = col(u["表中文名（环2口径）"]) if u else ""
    return v if has_cjk(v) else ""

# ============================================================ ① 返工
print("== ① 数据资产盘点 返工 ==")
wb = openpyxl.load_workbook(F_ORIG["①"])
ws = wb["数据源概要"]; rows = list(ws.iter_rows(values_only=True)); h = rows[0]
iDb, iSys, iRm = h.index("数据库名"), h.index("所属业务系统"), h.index("备注")
db2sys = defaultdict(Counter)
for r in uni_rows:
    db2sys[r["数据库名"]][r["所属系统"]] += 1
sys_fix_cnt = 0; multi_note = []
for ri in range(1, len(rows)):
    r = rows[ri]
    if r[0] is None: continue
    db = col(r[iDb])
    cnt = db2sys.get(db)
    if not cnt: continue
    if len(cnt) == 1:
        newv = list(cnt)[0]
    else:
        newv = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[0][0]
        others = [(s, n) for s, n in cnt.most_common() if s != newv]
        note = "；所属业务系统=归一汇总该库多数面（%s：%d表）" % (newv, cnt[newv])
        note += "，".join("另%d表=%s" % (n, s) for s, n in sorted(others))
        cur_rm = col(r[iRm])
        ws.cell(row=ri + 1, column=iRm + 1).value = cur_rm + note
        multi_note.append(db)
    if col(r[iSys]) != newv:
        ws.cell(row=ri + 1, column=iSys + 1).value = newv
        sys_fix_cnt += 1
STATS["①概要"] = {"系统值修正行": sys_fix_cnt, "多系统库": multi_note}

ws = wb["物理表-字段明细"]; rows = list(ws.iter_rows(values_only=True)); h = rows[0]
iD, iT, iC, iN, iFc, iFn = (h.index("数据库名"), h.index("表名"), h.index("表注释/描述"),
                            h.index("字段类型"), h.index("字段注释"), h.index("字段名"))
keys1_before = []
cmt_tbl_fix = cmt_tbl_blank = fc_blank = 0
blanked_tables = set()
row_fields = []
for ri in range(1, len(rows)):
    r = rows[ri]
    if r[0] is None and r[1] is None: continue
    k = (col(r[iD]), col(r[iT]))
    fld = col(r[iFn])
    row_fields.append((k[0], k[1], fld))
    keys1_before.append(k)
    newc = tbl_comment_fix(k)
    curc = col(r[iC])
    if has_cjk(curc) and newc and newc != curc:
        ws.cell(row=ri + 1, column=iC + 1).value = newc
        cmt_tbl_fix += 1
    elif not newc and curc:
        ws.cell(row=ri + 1, column=iC + 1).value = ""
        cmt_tbl_blank += 1
        if k not in blanked_tables:
            blanked_tables.add(k)
            defer_add("①数据资产盘点", "物理表-字段明细", "%s.%s" % k, "注释无中文源",
                      "表注释无中文源（环节2/归一汇总环2口径无中文值，原值系名称冒充）→留空待补，禁用名称冒充（技能§1.5.1）",
                      F_UNI + " 环2口径列(键=%s.%s)" % k)
    if col(r[iN]) == "未知":
        ws.cell(row=ri + 1, column=iN + 1).value = ""
    curfc = col(r[iFc])
    if not has_cjk(curfc):
        if curfc:
            ws.cell(row=ri + 1, column=iFc + 1).value = ""
        fc_blank += 1
        defer_add("①数据资产盘点", "物理表-字段明细", "%s.%s.%s" % (k[0], k[1], fld),
                  "注释无中文源", "字段注释无中文源（环节2字段中名缺失/占位）→留空待补（技能§1.5.1）",
                  F_H2 + "(键=%s.%s.%s)" % (k[0], k[1], fld))
for (dbn, tbn, fldn) in row_fields:
    defer_add("①数据资产盘点", "物理表-字段明细", "%s.%s.%s" % (dbn, tbn, fldn),
              "无类型外源（留空待源）",
              "字段类型外源《盘点输入_标准化模板_20261103.xlsx》全量『未知』口径（40,868/40,868，MUL-44交付物分析§2.6实测）→无有效类型值可取，按值级五条②留空+暂缓登记（技能§1.5.2/§1.5.5断言『∈有效类型集或空+暂缓登记』）",
              "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx!物理表-字段明细(键=%s.%s.%s)" % (dbn, tbn, fldn))
STATS["①明细"] = {"数据行": len(row_fields), "表注释修正行": cmt_tbl_fix,
                  "表注释留空表键数": len(blanked_tables), "字段注释留空行": fc_blank,
                  "字段类型留空+暂缓行": len(row_fields)}
out1 = OUT + "①数据资产盘点_输入_填充_返工v2.xlsx"
wb.properties.created = datetime.datetime(2026, 11, 6)
wb.properties.modified = datetime.datetime(2026, 11, 6)
wb.save(out1); wb.close()
print("  ① saved:", STATS["①概要"], STATS["①明细"])

# ============================================================ ③ 返工
print("== ③ L4L5变更申请 返工 ==")
wb = openpyxl.load_workbook(F_ORIG["③"])
ws = wb["变更申请明细"]
rows = list(ws.iter_rows(values_only=True)); h = rows[0]
iT, iL4, iR, iSeq = hx(h, "物理表名"), hx(h, "L4逻辑实体名称"), hx(h, "变更原因说明"), hx(h, "序号")
seq_is_int = isinstance(rows[1][iSeq], int)
split_rows = []
for r in rows[1:]:
    if r[0] is None: continue
    tbls = [t for t in re.split("[、；;]", col(r[iT])) if t]
    for tk in tbls:
        tname, _, dbname = tk.partition("@")
        nr = list(r)
        nr[iT] = tname
        nr[iR] = col(r[iR]) + "；物理键=" + tk
        split_rows.append(nr)
n_split = len(split_rows)
kept = [r for r in split_rows if col(r[iL4]) not in DEFER3]
n_removed3 = n_split - len(kept)
for i, r in enumerate(kept, 1):
    r[iSeq] = i if seq_is_int else str(i)
ws.delete_rows(2, ws.max_row - 1)
for r in kept:
    ws.append(r)
wsq = wb["情况说明"]
wsq.append([])
wsq.append(["返工v2（MUL-85）", ""])
wsq.append(["拆行", "物理表名列复合键『表@库』191/191→按物理表拆行：191行→%d行（每表一行，序号连续复用公共列）；库名定位随『物理键=表@库』写入变更原因说明列" % n_split])
wsq.append(["L4颗粒度", "技能§1.7.2/必改⑥：<2表+<8属性+无完整字段族的候选L4→拆出暂缓清单；本域%d个L4（%d行）暂缓，③保留%d行=%d个L4" % (
    len(DEFER3), n_removed3, len(kept), len(set(col(r[iL4]) for r in kept)))])
out3 = OUT + "③L4L5变更申请_返工v2.xlsx"
wb.properties.created = datetime.datetime(2026, 11, 6)
wb.properties.modified = datetime.datetime(2026, 11, 6)
wb.save(out3); wb.close()
for l4 in sorted(DEFER3):
    nt, na, cp = DEFER3[l4]
    defer_add("③L4L5变更申请", "变更申请明细", l4, "L4颗粒度",
              "L4颗粒度防线：单表%d张+L5属性%d个（<8）+无完整字段族→疑似与物理表1:1映射，建议评估合并，拆出暂缓待人工评估（技能§1.7.2）" % (nt, na),
              F_H7 + "!03_属性级归属明细_范围内(归属候选L4=%s)" % l4)
STATS["③"] = {"拆行后": n_split, "颗粒度暂缓行": n_removed3, "保留行": len(kept),
              "保留L4数": len(set(col(r[iL4]) for r in kept))}
print("  ③ saved:", STATS["③"])

# ============================================================ ④×3 返工
print("== ④ v1.0/v1.1/v1.2 返工 ==")
D4 = [("④v1.0", "④业务表挂载目录输入_返工v2.xlsx"),
      ("④v1.1", "④业务表挂载目录输入_增量v1.1_返工v2.xlsx"),
      ("④v1.2", "④业务表挂载目录输入_增量v1.2_返工v2.xlsx")]
STATS4 = {}
keys4_before = {}
keys4_before = {}
for tag, outname in D4:
    wb = openpyxl.load_workbook(F_ORIG[tag])
    ws = wb["表基本信息"]
    rows = list(ws.iter_rows(values_only=True)); h = rows[0]
    iD, iT, iS, iC = h.index("数据库名"), h.index("表名"), h.index("所属业务系统"), h.index("表注释/描述")
    sys_fix = cmt_fix = cmt_blank = 0
    keys4_before[tag] = []
    blanked4 = set()
    for ri in range(1, len(rows)):
        r = rows[ri]
        if r[0] is None: continue
        k = (col(r[iD]), col(r[iT]))
        keys4_before[tag].append(k)
        u = UMAP.get(k)
        if u and col(r[iS]) != u["所属系统"]:
            ws.cell(row=ri + 1, column=iS + 1).value = u["所属系统"]
            sys_fix += 1
        newc = tbl_comment_fix(k)
        curc = col(r[iC])
        if newc and newc != curc:
            ws.cell(row=ri + 1, column=iC + 1).value = newc
            cmt_fix += 1
        elif not newc and curc:
            ws.cell(row=ri + 1, column=iC + 1).value = ""
            cmt_blank += 1
            blanked4.add(k)
    wf = wb["字段信息"]
    frows = list(wf.iter_rows(values_only=True)); fh = frows[0]
    iTb, iFn2, iFty, iFcm = fh.index("所属表名"), fh.index("字段名"), fh.index("字段类型"), fh.index("字段注释")
    ftype_blank = fcm_blank = 0
    for ri in range(1, len(frows)):
        r = frows[ri]
        if r[0] is None: continue
        tb, fld = col(r[iTb]), col(r[iFn2])
        if col(r[iFty]) == "未知":
            wf.cell(row=ri + 1, column=iFty + 1).value = ""
        ftype_blank += 1
        defer_add(tag + "业务表挂载目录输入", "字段信息", "%s.%s" % (tb, fld),
                  "无类型外源（留空待源）",
                  "字段类型外源《盘点输入_标准化模板_20261103.xlsx》全量『未知』口径→无有效类型值可取，按值级五条②留空+暂缓登记（技能§1.5.2/§1.5.5）",
                  "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx!物理表-字段明细(表=%s,字段=%s)" % (tb, fld))
        curfc = col(r[iFcm])
        if not has_cjk(curfc):
            if curfc:
                wf.cell(row=ri + 1, column=iFcm + 1).value = ""
            fcm_blank += 1
            defer_add(tag + "业务表挂载目录输入", "字段信息", "%s.%s" % (tb, fld),
                      "注释无中文源", "字段注释无中文源（环节2字段中名缺失/占位）→留空待补（技能§1.5.1）",
                      F_H2 + "(表=%s,字段=%s)" % (tb, fld))
    for k in sorted(blanked4):
        defer_add(tag + "业务表挂载目录输入", "表基本信息", "%s.%s" % k, "注释无中文源",
                  "表注释无中文源（环节2/归一汇总环2口径无中文值，原值系名称冒充）→留空待补（技能§1.5.1）",
                  F_UNI + " 环2口径列(键=%s.%s)" % k)
    STATS4[tag] = {"表行": len(keys4_before[tag]), "系统值修正行": sys_fix,
                   "表注释修正行": cmt_fix, "表注释留空表键": len(blanked4),
                   "字段行": ftype_blank, "字段类型留空+暂缓": ftype_blank,
                   "字段注释留空行": fcm_blank}
    wb.properties.created = datetime.datetime(2026, 11, 6)
    wb.properties.modified = datetime.datetime(2026, 11, 6)
    wb.save(OUT + outname); wb.close()
    print("  %s saved: %s" % (tag, STATS4[tag]))
STATS["④"] = STATS4

# ============================================================ ⑤ 返工（fix②路径净化 + fix⑥颗粒度）
print("== ⑤ 逻辑实体导入 返工 ==")
wb = openpyxl.load_workbook(F_ORIG["⑤"])
ws = wb["逻辑实体"]
rows = list(ws.iter_rows(values_only=True))
iDir, iL4, iAttr, iDbc, iTbc, iFldc = 0, 1, 3, 22, 24, 25
kept5 = []
n_pur_comp = n_pur_zj = 0
anchors_seen = set()
for ri in range(2, len(rows)):
    r = rows[ri]
    if not col(r[iL4]): continue
    p = col(r[iDir])
    if "｜" in p: n_pur_comp += 1
    if "只建L4" in p: n_pur_zj += 1
    np_, anchor = purify_path(p)
    if anchor: anchors_seen.add(anchor)
    l4 = col(r[iL4])
    if l4 in DEFER5: continue
    if np_ != p:
        ws.cell(row=ri + 1, column=iDir + 1).value = np_
    kept5.append((ri, np_, l4))
n5_removed = len(rows) - 2 - len(kept5)
# 删除颗粒度暂缓行（自底向上批量区间删除）
remove_idx = set(range(2, len(rows))) - set(x[0] for x in kept5)
runs = []
for i in sorted(remove_idx):
    if runs and runs[-1][1] == i - 1: runs[-1][1] = i
    else: runs.append([i, i])
for a, b in reversed(runs):
    ws.delete_rows(a + 1, b - a + 1)
STATS["⑤"] = {"数据行原": len(rows) - 2, "路径净化｜复合行": n_pur_comp,
              "路径净化只建L4行": n_pur_zj, "锚定L3名集合": sorted(anchors_seen),
              "颗粒度暂缓L4": len(DEFER5), "颗粒度暂缓行": n5_removed,
              "保留行": len(kept5), "保留L4": len(set(x[2] for x in kept5))}
for l4 in sorted(DEFER5):
    nt, na, cp = DEFER5[l4]
    defer_add("⑤逻辑实体导入", "逻辑实体", l4, "L4颗粒度",
              "L4颗粒度防线：单表%d张+L5属性%d个（<8）+无完整字段族→疑似与物理表1:1映射，建议评估合并，整L4暂缓不入导入件（技能§1.7.2）" % (nt, na),
              "20261105_四模板交付/产物/逻辑实体导入_L4新增_数据目录挂载.xlsx(逻辑实体名称=%s)" % l4)
out5 = OUT + "逻辑实体导入_L4新增_数据目录挂载_返工v2.xlsx"
wb.properties.created = datetime.datetime(2026, 11, 6)
wb.properties.modified = datetime.datetime(2026, 11, 6)
wb.save(out5); wb.close()
print("  ⑤ saved:", {k: v for k, v in STATS["⑤"].items() if k != "锚定L3名集合"})

# ============================================================ 暂缓清单
print("== 暂缓清单_返工v2 ==")
base_rows = list(csv.DictReader(open(F_DEFER_BASE, encoding="utf-8-sig")))
base_cols = ["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"]
out_defer = OUT + "暂缓清单_返工v2.csv"
with open(out_defer, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(base_cols)
    seq = 0
    for r in base_rows:
        seq += 1
        w.writerow([seq, r["模板"], r["sheet"], r["对象"], r["原因分类"], r["原因"], r["来源指针"]])
    for d in DEFER_NEW:
        seq += 1
        w.writerow([seq, d["模板"], d["sheet"], d["对象"], d["原因分类"], d["原因"], d["来源指针"]])
STATS["暂缓清单"] = {"原有行": len(base_rows), "新增行": len(DEFER_NEW), "合计": seq,
                     "新增分类分布": dict(Counter(d["原因分类"] for d in DEFER_NEW))}
print("  暂缓清单 saved:", {k: v for k, v in STATS["暂缓清单"].items()})

# ============================================================ 自检断言（全绿门）
print("== 自检断言 ==")
FIXED_TS = (2026, 11, 6, 0, 0, 0)

def load_out(path, sheet):
    wb_ = openpyxl.load_workbook(path, read_only=True)
    ws_ = wb_[sheet]
    rr = list(ws_.iter_rows(values_only=True))
    wb_.close()
    return rr

# ---- 值级断言1：注释列含中文率=100%（非空注释格全含中文）
def assert_comments(path, sheet, cols, tag):
    rr = load_out(path, sheet)
    h_ = rr[0]
    badc = 0; tot = 0
    for r in rr[1:]:
        if all(c is None for c in r): continue
        for cn in cols:
            v = col(r[hx(h_, cn)])
            if v:
                tot += 1
                if not has_cjk(v): badc += 1
    audit(f"V1_注释含中文率100%[{tag}]", badc == 0, f"非空注释格{tot}，无中文{badc}")

assert_comments(out1, "物理表-字段明细", ["表注释/描述", "字段注释"], "①明细")
for tag, outname in D4:
    assert_comments(OUT + outname, "表基本信息", ["表注释/描述"], tag + "表")
    assert_comments(OUT + outname, "字段信息", ["字段注释"], tag + "字段")

# ---- 值级断言2：字段类型∈有效类型集或空+暂缓登记
def assert_types(path, sheet, outname, tag, keyer):
    rr = load_out(path, sheet)
    h_ = rr[0]
    iTy = hx(h_, "字段类型")
    nblank = 0; nvalid = 0
    defer_keys = set(d["对象"] for d in DEFER_NEW if d["模板"].endswith(tag) and d["原因分类"].startswith("无类型外源"))
    unreg = []
    for r in rr[1:]:
        if all(c is None for c in r): continue
        v = col(r[iTy])
        obj = keyer(r, h_)
        if v == "":
            nblank += 1
            if obj not in defer_keys: unreg.append(obj)
        else:
            nvalid += 1
    audit(f"V2_字段类型空+暂缓登记[{tag}]", nvalid == 0 and not unreg,
          f"空{nblank}（未登记{len(unreg)}）非空合法{nvalid}")

assert_types(out1, "物理表-字段明细", out1, "①数据资产盘点",
             lambda r, h_: "%s.%s.%s" % (col(r[hx(h_, "数据库名")]), col(r[hx(h_, "表名")]), col(r[hx(h_, "字段名")])))
for tag, outname in D4:
    assert_types(OUT + outname, "字段信息", outname, tag + "业务表挂载目录输入",
                 lambda r, h_: "%s.%s" % (col(r[hx(h_, "所属表名")]), col(r[hx(h_, "字段名")])))

# ---- 值级断言3：系统名口径唯一（④=归一汇总逐表值；①概要=归一汇总库级多数面）
for tag, outname in D4:
    rr = load_out(OUT + outname, "表基本信息")
    h_ = rr[0]
    bad3 = []
    for r in rr[1:]:
        if all(c is None for c in r): continue
        k = (col(r[hx(h_, "数据库名")]), col(r[hx(h_, "表名")]))
        u = UMAP.get(k) or {}
        if col(r[hx(h_, "所属业务系统")]) != u.get("所属系统"):
            bad3.append(k)
    audit(f"V3_系统口径=归一汇总逐表值[{tag}]", not bad3, f"不一致{len(bad3)} {bad3[:2]}")
rr = load_out(out1, "数据源概要")
h_ = rr[0]
dbmajor = {}
for db_, cnt in db2sys.items():
    dbmajor[db_] = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[0][0] if len(cnt) > 1 else list(cnt)[0]
bad3 = [col(r[hx(h_, "数据库名")]) for r in rr[1:] if not all(c is None for c in r)
        and col(r[hx(h_, "所属业务系统")]) != dbmajor.get(col(r[hx(h_, "数据库名")]))]
audit("V3_系统口径=归一汇总库级多数面[①概要]", not bad3, f"不一致{len(bad3)} {bad3[:3]}（多系统库在备注注明拆分）")

# ---- 值级断言4：名称列与源产物逐字一致
rr = load_out(out1, "物理表-字段明细")
h_ = rr[0]
bad4 = 0; tot4 = 0
for r in rr[1:]:
    if all(c is None for c in r): continue
    k = (col(r[hx(h_, "数据库名")]), col(r[hx(h_, "表名")]))
    fld = col(r[hx(h_, "字段名")])
    tot4 += 1
    if (k[0], k[1], fld) not in PAN_KEYS or k not in H2_KEYS:
        bad4 += 1
audit("V4_名称列逐字一致[①明细⊆环节2/挂载输入件]", bad4 == 0, f"行{tot4} 违例{bad4}")
for tag, outname in D4:
    rr = load_out(OUT + outname, "表基本信息")
    h_ = rr[0]
    bad4 = sum(1 for r in rr[1:] if not all(c is None for c in r)
               and (col(r[hx(h_, "数据库名")]), col(r[hx(h_, "表名")])) not in H2_KEYS)
    audit(f"V4_表名列⊆环节2表键[{tag}]", bad4 == 0, f"违例{bad4}")

# ---- 名称纯度断言：名称列无 @、、、；/；单格单值
SEPCHK = ["@", "、", "；", ";"]
def assert_purity(path, sheet, namecols, tag):
    rr = load_out(path, sheet)
    h_ = rr[0]
    badp = []
    for r in rr[1:]:
        if all(c is None for c in r): continue
        for cn in namecols:
            v = col(r[hx(h_, cn)])
            if v and any(s in v for s in SEPCHK):
                badp.append((cn, v[:30]))
    audit(f"P_名称列纯度[{tag}]", not badp, f"违例{len(badp)} {badp[:2]}")

assert_purity(out1, "物理表-字段明细", ["数据库名", "表名", "字段名"], "①明细")
assert_purity(out3, "变更申请明细", ["物理表名", "L4逻辑实体名称"], "③")
for tag, outname in D4:
    assert_purity(OUT + outname, "表基本信息", ["数据库名", "表名"], tag + "表")
    assert_purity(OUT + outname, "字段信息", ["所属表名", "字段名"], tag + "字段")
assert_purity(out5, "逻辑实体", ["数据库", "数据表", "字段"], "⑤")

# ---- 路径纯净断言（③L3列 + ⑤所属目录）
rr = load_out(out3, "变更申请明细")
h_ = rr[0]
badp = [col(r[hx(h_, "L3业务对象")]) for r in rr[1:] if not all(c is None for c in r)
        and any(s in col(r[hx(h_, "L3业务对象")]) for s in ["只建", "挂靠", "｜"])]
audit("P_路径纯净[③L3列]", not badp, f"违例{len(badp)} {badp[:2]}")
rr5 = load_out(out5, "逻辑实体")
badp = []; lastseg = set()
for r in rr5[2:]:
    if all(c is None for c in r): continue
    p = col(r[0])
    if any(s in p for s in ["只建", "挂靠", "｜"]):
        badp.append(p[:40]); continue
    segs = p.split("/")
    if any(not s for s in segs):
        badp.append("空段:" + p[:40]); continue
    lastseg.add(segs[-1])
    for s in segs[:-1]:
        if "（" in s or "(" in s:
            badp.append("中段含括号:" + p[:40])
# 末段含括号→必须∈原⑤路径末段证据集（洁净末段 ∪ ｜组件尾段 ∪ 只建锚点）——均为原文件在册L3名
rr5o = load_out(F_ORIG["⑤"], "逻辑实体")
ok_last = set()
for r in rr5o[2:]:
    p0_ = col(r[0])
    if not p0_: continue
    for comp in p0_.split("｜"):
        ok_last.add(comp.split("/")[-1])
ok_last |= anchors_seen
paren_bad = [s for s in lastseg if ("（" in s or "(" in s) and s not in ok_last]
audit("P_路径纯净[⑤所属目录]", not badp and not paren_bad,
      f"只建/挂靠/｜/空段/中段括号违例{len(badp)}；末段括号非法{len(paren_bad)}；末段distinct{len(lastseg)}")

# ---- 示例行=0
def assert_no_example(path, tag):
    found = []
    for sheetname in openpyxl.load_workbook(path, read_only=True).sheetnames:
        rr = load_out(path, sheetname)
        for r in rr:
            for c in r:
                s = col(c)
                if "（示例）" in s or s in ("order_center", "tbl_refund_apply", "退款申请单", "张三", "李四"):
                    found.append((sheetname, s[:20]))
                    break
            if found and found[-1][0] == sheetname: break
    audit(f"E_示例行=0[{tag}]", not found, f"命中{found[:3]}")
for p, t in [(out1, "①"), (out3, "③")] + [(OUT + on, tg) for tg, on in D4] + [(out5, "⑤")]:
    assert_no_example(p, t)

# ---- 行数对账 + 档位闭合
rr = load_out(out1, "物理表-字段明细")
n1 = sum(1 for r in rr[1:] if not all(c is None for c in r))
audit("R_行数对账[①明细]", n1 == STATS["①明细"]["数据行"], f"{n1}=={STATS['①明细']['数据行']}")
audit("R_行数对账[③]", STATS["③"]["拆行后"] - STATS["③"]["颗粒度暂缓行"] == STATS["③"]["保留行"],
      f"{STATS['③']['拆行后']}-{STATS['③']['颗粒度暂缓行']}=={STATS['③']['保留行']}")
union_after = set()
union_before = set()
for tag, outname in D4:
    rr = load_out(OUT + outname, "表基本信息")
    h_ = rr[0]
    n4 = sum(1 for r in rr[1:] if not all(c is None for c in r))
    audit(f"R_行数对账[{tag}表]", n4 == len(keys4_before[tag]), f"{n4}=={len(keys4_before[tag])}")
    for r in rr[1:]:
        if all(c is None for c in r): continue
        union_after.add((col(r[hx(h_, "数据库名")]), col(r[hx(h_, "表名")])))
    union_before |= set(keys4_before[tag])
audit("R_档位闭合[④三版并集不变]", union_after == union_before,
      f"并集{len(union_after)}=={len(union_before)}")
audit("R_行数对账[⑤]", STATS["⑤"]["数据行原"] - STATS["⑤"]["颗粒度暂缓行"] == STATS["⑤"]["保留行"],
      f"{STATS['⑤']['数据行原']}-{STATS['⑤']['颗粒度暂缓行']}=={STATS['⑤']['保留行']}")

# ---- ⑤ G1 必填三列零空（MUL-55 门保持）
rr = load_out(out5, "逻辑实体")
badg = sum(1 for r in rr[2:] if not col(r[0]) or not col(r[1]) or not col(r[3]))
audit("G_⑤必填三列零空（保持）", badg == 0, f"违例{badg}")
PAN_TRIPLE = set((k[0], k[1], k[2]) for k in PAN_KEYS)
badg = sum(1 for r in rr[2:] if (col(r[22]), col(r[24]), col(r[25])) not in PAN_TRIPLE)
audit("G_⑤物理定位⊆挂载输入件（保持）", badg == 0, f"违例{badg}")

# ---- ③ 物理键溯源（拆行后每个 表@库 ∈ 主链03 全集）
rr = load_out(out3, "变更申请明细")
h_ = rr[0]
T03_ALL = set()
for _l4, m in M3.items():
    for _tk in m["tables"]:
        T03_ALL.add(_tk)
bad_pk = []
for r in rr[1:]:
    if all(c is None for c in r): continue
    mch = re.search(r"；物理键=(.+)$", col(r[hx(h_, "变更原因说明")]))
    if not mch or mch.group(1) not in T03_ALL:
        bad_pk.append(col(r[hx(h_, "物理表名")]))
audit("V4_③拆行物理键⊆主链03表@库全集", not bad_pk, f"行{len(rr)-1} 违例{len(bad_pk)} {bad_pk[:2]}")

# ---- ③ 序号连续 + 公共列复用
rr = load_out(out3, "变更申请明细")
h_ = rr[0]
seqs = [r[hx(h_, "序号")] for r in rr[1:] if not all(c is None for c in r)]
okseq = [int(float(col(s))) for s in seqs] == list(range(1, len(seqs) + 1))
audit("R_③序号连续", okseq, f"1..{len(seqs)}")

# ============================================================ 归一化 + md5
def normalize_xlsx(path):
    """zip时间戳+docProps时间归一化 → 幂等双跑 md5 稳定。"""
    tmp = path + ".norm"
    with zipfile.ZipFile(path) as zin:
        items = [(i, zin.read(i.filename)) for i in zin.infolist()]
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for info, data in items:
            if info.filename == "docProps/core.xml":
                s = data.decode("utf-8")
                s = re.sub(r"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                           r"\g<1>2026-11-06T00:00:00Z\g<2>", s)
                s = re.sub(r"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                           r"\g<1>2026-11-06T00:00:00Z\g<2>", s)
                data = s.encode("utf-8")
            zi = zipfile.ZipInfo(info.filename, FIXED_TS)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = info.external_attr
            zout.writestr(zi, data)
    os.replace(tmp, path)

ALL_OUT = [out1, out3, out5] + [OUT + on for _, on in D4] + [out_defer]
for p in ALL_OUT:
    if p.endswith(".xlsx"):
        normalize_xlsx(p)

# 归一化后可读性复检（防 zip/docProps 改写破坏文件）
bad_open = []
for p in ALL_OUT:
    if p.endswith(".xlsx"):
        try:
            _wb = openpyxl.load_workbook(p, read_only=True)
            _wb.close()
        except Exception as e:
            bad_open.append((p, str(e)[:60]))
audit("N_归一化后全件可读", not bad_open, f"损坏{len(bad_open)} {bad_open[:2]}")

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

MD5S = {os.path.basename(p): md5(p) for p in ALL_OUT}
STATS["md5"] = MD5S
STATS["断言"] = {"总数": len(AUDIT), "FAIL": sum(1 for a in AUDIT if a[1] == "FAIL")}
json.dump(STATS, open("stats_mul85.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
with open("自检记录_MUL85_返工v2.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "结果", "明细"])
    for a in AUDIT: w.writerow(list(a))
nfail = sum(1 for a in AUDIT if a[1] == "FAIL")
print("=" * 60)
print(f"断言总数 {len(AUDIT)}，FAIL {nfail}")
print("md5:")
for k, v in MD5S.items(): print("  ", k, v)
sys.exit(1 if nfail else 0)
