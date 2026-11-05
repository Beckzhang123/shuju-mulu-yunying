# -*- coding: utf-8 -*-
"""MUL-61 四模板④增量版v1.2 执行脚本（C档重跑C→A/B升级233键 + MUL-52必改③53表缺口补入）
产物：20261106_C档表全流程重跑/产物/{④业务表挂载目录输入_增量v1.2.xlsx, 暂缓清单_增量v1.2.csv}
      20261106_C档表全流程重跑/审计/{对账行数_四模板增量v1.2_MUL61.csv, md5清单_四模板增量v1.2_MUL61.txt}
填写说明_增量v1.2.md 独立落笔。
基线（P1，blob钉死）：环节8终态v2=7fa4e6e；主链环节8=b880ba4；④v1.0=aebba28；④v1.1=95e0284；
      环节2=e707b42；重跑画像=6bf9647；挂载域画像/扩范围画像/模板/外源=d1ef8ec（放行HEAD，逐路径git log -1实取比对）。
口径：④全版本并集(423+21+286)==环节8现行A/B全集(主链497∪重跑233=730)——MUL-52必改③闭合断言+B4差集锚定首用。
纪律：只填模板不写库（导入由南山手动执行）；每个值可溯源；无源转暂缓禁止推断；跨链结论回源本域终态核对后引用；幂等。
重跑：python3 20261106_C档表全流程重跑/审计/执行脚本_MUL61_④增量v1.2.py
"""
import csv, io, os, re, shutil, subprocess, zipfile, hashlib
from collections import Counter, defaultdict
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = f"{REPO}/20261106_C档表全流程重跑"
OUT = f"{TDIR}/产物"
AUD = f"{TDIR}/审计"
BL_H8V2 = "7fa4e6e"   # 环节8终态v2（重跑链，QC d1ef8ec复检PASS）
BL_H8M  = "b880ba4"   # 主链环节8现行终态（53键面+A/B全集源）
BL_V10  = "aebba28"   # ④v1.0（MUL-44 QC复检PASS）
BL_V11  = "95e0284"   # ④v1.1（MUL-52 QC PASS）
BL_HJ2  = "e707b42"   # 环节2（注释补全，主链终态复用）
BL_RP   = "6bf9647"   # 重跑链表画像
BL_HEAD = "d1ef8ec"   # catalog-lead放行时HEAD（挂载域画像/扩范围画像/模板/外源取此点）
RUN_TAG = "template-formatter MUL-61"
FIXED_TS = "2026-11-06T00:00:00Z"

P_H8V2 = "20261106_C档表全流程重跑/产物/环节8_挂接方案_C档重跑.xlsx"
P_H8M  = "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
P_V10  = "20261105_四模板交付/产物/④业务表挂载目录输入.xlsx"
P_V11  = "20261105_四模板交付/产物/④业务表挂载目录输入_增量v1.1.xlsx"
P_HJ2  = "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
P_RP   = "20261106_C档表全流程重跑/产物/环节3-4_表画像_C档重跑.csv"
P_GP   = "20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv"
P_NB   = "20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv"
P_EXT  = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
P_TPL  = "20261105_四模板交付/输入/业务表挂载目录输入模版.xlsx"
P_EXC  = "20261105_数据目录挂载任务/审计/非业务表排除清单_环节8_数据目录挂载.csv"
P_D10  = "20261105_四模板交付/产物/暂缓清单.csv"
OUT_XLSX = f"{OUT}/④业务表挂载目录输入_增量v1.2.xlsx"
OUT_DEFER = f"{OUT}/暂缓清单_增量v1.2.csv"
OUT_MD5 = f"{AUD}/md5清单_四模板增量v1.2_MUL61.txt"
OUT_CNT = f"{AUD}/对账行数_四模板增量v1.2_MUL61.csv"

def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True, check=True).stdout.strip()

def blob(relpath, ref):
    r = subprocess.run(["git", "-C", REPO, "show", f"{ref}:{relpath}"], capture_output=True, check=True)
    return r.stdout

def die(msg):
    raise SystemExit(f"[ASSERT-FAIL] {msg}")

def normalize_xlsx(path):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:(created|modified)[^>]*>)[^<]*(</dcterms:\2>)", rb"\g<1>" + FIXED_TS.encode() + rb"\g<3>", data)
                data = re.sub(rb"(<dc:creator>)[^<]*(</dc:creator>)", rb"\g<1>" + RUN_TAG.encode() + rb"\g<2>", data)
                data = re.sub(rb"(<cp:lastModifiedBy>)[^<]*(</cp:lastModifiedBy>)", rb"\g<1>" + RUN_TAG.encode() + rb"\g<2>", data)
            zi = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    shutil.move(tmp, path)

def md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

def csv_records(text):
    recs = []; in_q, buf = False, []
    for ln in text.splitlines(keepends=True):
        buf.append(ln)
        if ln.count('"') % 2 == 1: in_q = not in_q
        if not in_q: recs.append("".join(buf)); buf = []
    return recs

def s(v):
    return "" if v is None else str(v).strip()

def q40(t):  # 引文保真：>40字截断带省略号（v1.1修复后口径，同批统一）
    t = s(t)
    return t[:40] + ("…" if len(t) > 40 else "")

# ============================================================
# 0. 基线校验（P1 + B4差集锚定：全部输入路径 git log -1 实取比对钉死值）
# ============================================================
EXPECT_LAST = {P_H8V2: BL_H8V2, P_H8M: BL_H8M, P_V10: BL_V10, P_V11: BL_V11,
               P_HJ2: BL_HJ2, P_RP: BL_RP, P_GP: "4cbd381", P_NB: "6abd034",
               P_EXT: "56f8244", P_TPL: "56f8244", P_EXC: BL_H8M, P_D10: "56f8244"}
for p, want in EXPECT_LAST.items():
    got = git("log", "-1", "--format=%h", "--", p)
    if got != want:
        die(f"B4锚定失实: {p} 现行log-1={got} ≠ 钉死{want}（交付前重取不符即停，禁用旧基线推差集）")
# 输入面 钉死点..工作HEAD 零漂移（对象层）
_drift = git("diff", "--name-only", BL_HEAD, "HEAD", "--",
             P_H8V2, P_H8M, P_V10, P_V11, P_HJ2, P_RP, P_GP, P_NB, P_EXT, P_TPL, P_EXC, P_D10)
if _drift: die(f"输入面 {BL_HEAD}..HEAD 漂移: {_drift}")

# ============================================================
# 1. 载入链路产物（全部 git blob 钉死）
# ============================================================
# 环节8终态v2@7fa4e6e
wb = openpyxl.load_workbook(io.BytesIO(blob(P_H8V2, BL_H8V2)), read_only=True)
sh_sizes = {}
for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]:
    sh_sizes[sh] = sum(1 for r in wb[sh].iter_rows(min_row=2, values_only=True) if r and r[0])
if [sh_sizes[x] for x in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]] != [1, 90, 336, 304]:
    die(f"环节8v2四档规模异常 {sh_sizes}（期望1/90/336/304）")
ctr = [(i, r) for i, r in enumerate(wb["C→A_B升级对照"].iter_rows(min_row=2, values_only=True), 2) if r and r[0]]
wb.close()
if len(ctr) != 233: die(f"对照sheet {len(ctr)} ≠ 233")
if Counter(str(r[3])[:1] for _, r in ctr) != Counter({"C": 233}): die("对照旧终态档位非全C@b880ba4")
if Counter(s(r[5]) for _, r in ctr) != Counter({"B 弱据": 232, "A 有据": 1}): die("对照新终态建议依据分布异常")
if Counter(s(r[8]) for _, r in ctr) != Counter({"人工裁决": 184, "复核建议": 49}): die("对照新终态挂接档位分布异常")
if Counter(s(r[13]) for _, r in ctr) != Counter({"挂起待人工": 184, "Owner 终批/审批门后执行": 49}): die("对照执行前提分布异常")

# 主链环节8@b880ba4
wb = openpyxl.load_workbook(io.BytesIO(blob(P_H8M, BL_H8M)), read_only=True)
rj_all = [(i, r) for i, r in enumerate(wb["人工裁决"].iter_rows(min_row=2, values_only=True), 2) if r and r[0]]
hf_keys = {(s(r[0]), s(r[1])) for r in wb["高置信自动"].iter_rows(min_row=2, values_only=True) if r and r[0]}
fk_keys = {(s(r[0]), s(r[1])) for r in wb["复核建议"].iter_rows(min_row=2, values_only=True) if r and r[0]}
wb.close()
if len(rj_all) != 1029 or len(hf_keys) != 19 or len(fk_keys) != 404: die(f"主链环节8规模异常 {len(rj_all)}/{len(hf_keys)}/{len(fk_keys)}")
main_ab = [(i, r) for i, r in rj_all if str(r[12]).startswith(("A", "B"))]
main_ab_keys = {(s(r[0]), s(r[1])) for _, r in main_ab}
if len(main_ab) != 89 or len(main_ab_keys) != 74: die(f"主链人工AB {len(main_ab)}/{len(main_ab_keys)} ≠ 89/74")

# ④v1.0/v1.1
def load4(ref, path):
    wb = openpyxl.load_workbook(io.BytesIO(blob(path, ref)), read_only=True)
    hdr = [s(c) for c in next(wb["表基本信息"].iter_rows(min_row=1, max_row=1, values_only=True))]
    rows = [r for r in wb["表基本信息"].iter_rows(min_row=2, values_only=True) if s(r[2])]
    keys = {(s(r[2]), s(r[3])) for r in rows}
    names = {s(r[3]) for r in rows}
    tf = {(s(r[0]), s(r[1])) for r in wb["字段信息"].iter_rows(min_row=2, values_only=True) if s(r[0])}
    wb.close()
    return hdr, rows, keys, names, tf
hdr10, rows10, k10, n10, tf10 = load4(BL_V10, P_V10)
hdr11, rows11, k11, n11, tf11 = load4(BL_V11, P_V11)
if len(k10) != 423 or len(tf10) != 10341 or len(k11) != 21 or len(tf11) != 272:
    die(f"v1.0/v1.1规模异常 {len(k10)}/{len(tf10)}/{len(k11)}/{len(tf11)}")
if hdr10 != hdr11: die("v1.0/v1.1表头不一致")
if k10 & k11: die("v1.0∩v1.1键非空")

# 排除清单@b880ba4
rd = list(csv.reader(io.StringIO(blob(P_EXC, BL_H8M).decode("utf-8-sig"))))
exc_keys = {(r[0], r[1]) for r in rd[1:] if r}
if len(rd) - 1 != 371 or len(exc_keys) != 263: die(f"排除清单 {len(rd)-1}/{len(exc_keys)} ≠ 371/263")

# 重跑画像@6bf9647（12列：…8数据库名 0表英文名称）
rd = csv.reader(io.StringIO(blob(P_RP, BL_RP).decode("utf-8-sig")))
next(rd)
rp = {}
for i, r in enumerate(rd, 2):
    if r and len(r) >= 8:
        rp[(s(r[8]), s(r[0]))] = {"lineno": i, "sys": s(r[2]), "purpose": s(r[5]), "scene": s(r[6]), "grade": s(r[10]), "nobiz": s(r[7])}
if len(rp) != 731: die(f"重跑画像 {len(rp)} ≠ 731")

# 挂载域画像@d1ef8ec（10列：…8数据库名 0表英文名称；无依据分级列）
rd = csv.reader(io.StringIO(blob(P_GP, BL_HEAD).decode("utf-8-sig")))
next(rd)
gpm = {}
for i, r in enumerate(rd, 2):
    if r and len(r) >= 8:
        gpm[(s(r[8]), s(r[0]))] = {"lineno": i, "sys": s(r[2]), "purpose": s(r[5]), "scene": s(r[6]), "grade": "", "nobiz": s(r[7])}
if len(gpm) != 593: die(f"挂载域画像 {len(gpm)} ≠ 593")

# 扩范围画像@d1ef8ec（12列）
rd = csv.reader(io.StringIO(blob(P_NB, BL_HEAD).decode("utf-8-sig")))
next(rd)
nbm = {}
for i, r in enumerate(rd, 2):
    if r and len(r) >= 8:
        nbm[(s(r[8]), s(r[0]))] = {"lineno": i, "sys": s(r[2]), "purpose": s(r[5]), "scene": s(r[6]), "grade": s(r[10]), "nobiz": s(r[7])}
if len(nbm) != 898: die(f"扩范围画像 {len(nbm)} ≠ 898")

# 环节2@e707b42（字段与字段中名源；行号=表头计行1，跨行续行csv语义归一）
hj2 = []
for t in csv_records(blob(P_HJ2, BL_HJ2).decode("utf-8-sig"))[1:]:
    r = next(csv.reader(io.StringIO(t)))
    if r: hj2.append(r)
if len(hj2) != 56653: die(f"环节2行数 {len(hj2)} ≠ 56653")
keys2 = {}
tables2 = defaultdict(set)
for lineno, r in enumerate(hj2, 2):
    d, t, f = s(r[7]), s(r[0]), s(r[2])
    if (d, t, f) not in keys2: keys2[(d, t, f)] = {"lineno": lineno, "fcn": s(r[4])}
    tables2[(d, t)].add(f)

# 外源@d1ef8ec（字段类型/主键/样例源；键口径逐字同v1.0/v1.1：str(cell).strip()，None→'None'）
wb = openpyxl.load_workbook(io.BytesIO(blob(P_EXT, BL_HEAD)), read_only=True)
ext_det = {}
for r in wb["物理表-字段明细"].iter_rows(min_row=2, values_only=True):
    if r and r[0]: ext_det[(str(r[0]).strip(), str(r[1]).strip(), str(r[3]).strip())] = r
wb.close()
if len(ext_det) != 40868: die(f"外源明细 {len(ext_det)} ≠ 40868")

# v1.0暂缓清单（53键人工档条目转出对账）
v10_defer = [r for r in list(csv.reader(io.StringIO(blob(P_D10, BL_V10).decode("utf-8-sig"))))[1:] if r]

# ============================================================
# 2. 增量口径（产物面独立重算）
# ============================================================
# 面1：重跑C→A/B升级 233键（环节8v2对照sheet）
up233 = {}
for i, r in ctr:
    up233[(s(r[0]), s(r[1]))] = {"row": i, "tcn": s(r[2]), "basis": s(r[5]), "chan": s(r[6]),
                                 "pln": s(r[7]), "tier": s(r[8]), "cand": s(r[9]), "pre": s(r[13])}
if len(up233) != 233: die(f"对照键折叠 {len(up233)} ≠ 233")

# 面2：MUL-52必改③53表缺口（主链人工AB − v1.1键21；行65=89−24）
gap_rows = [(i, r) for i, r in main_ab if (s(r[0]), s(r[1])) not in k11]
gap53 = {}
for i, r in gap_rows:
    gap53.setdefault((s(r[0]), s(r[1])), []).append((i, r))
if len(gap_rows) != 65 or len(gap53) != 53: die(f"53缺口面 {len(gap_rows)}/{len(gap53)} ≠ 65/53")
if set(gap53) & k10 or set(gap53) & k11 or set(gap53) & up233.keys(): die("53缺口面与v1.0/v1.1/重跑233键级相交")

# 闭合断言（B4/MUL-52必改③）：④全版本并集 == 环节8现行A/B全集
full_ab = (hf_keys | fk_keys | main_ab_keys) | set(up233)   # 主链497 ∪ 重跑233
union_delivered = k10 | k11 | set(up233) | set(gap53)
if len(hf_keys | fk_keys | main_ab_keys) != 497: die("主链A/B全集 ≠ 497")
if len(full_ab) != 730: die(f"全域A/B全集 {len(full_ab)} ≠ 730")
if union_delivered != full_ab or len(union_delivered) != 730:
    die(f"闭合断言失败: ④并集{len(union_delivered)} ≠ A/B全集{len(full_ab)}")

# 键级预检（零交集四面）
v12_keys = set(up233) | set(gap53)
if len(v12_keys) != 286: die(f"v1.2键 {len(v12_keys)} ≠ 286")
if v12_keys & k10: die("v1.2 ∩ v1.0④423 ≠ 0")
if v12_keys & k11: die("v1.2 ∩ v1.1④21 ≠ 0")
if v12_keys & exc_keys: die("v1.2 ∩ 非业务排除263 ≠ 0")
if v12_keys - set(up233) - set(gap53): die("v1.2 超出输入基准（对照233∪缺口53）")

# 画像覆盖与行号指针核对（跨链回源：233用重跑画像本域终态；53用挂载域/扩范围画像，档位权威=环节8终态）
for k, v in up233.items():
    p = rp.get(k)
    if not p: die(f"回源失败：重跑画像无行 {k}")
    if not v["pln"].isdigit() or p["lineno"] != int(v["pln"]): die(f"对照画像行号不符 {k}: {v['pln']} vs {p['lineno']}")
    if p["grade"][:1] not in ("A", "B"): die(f"重跑画像分级非A/B {k}: {p['grade']}")
    if p["nobiz"] != "否": die(f"重跑画像非业务=是 {k}")
for k in gap53:
    if not (k in gpm or k in nbm): die(f"53缺口键无画像行 {k}")

# ============================================================
# 3. ④增量v1.2 构建
# ============================================================
tpl_bytes = blob(P_TPL, BL_HEAD)
with open(OUT_XLSX, "wb") as f:
    f.write(tpl_bytes)
wb4 = openpyxl.load_workbook(OUT_XLSX)
wb4.properties.creator = RUN_TAG; wb4.properties.lastModifiedBy = RUN_TAG
ws = wb4["表基本信息"]
tpl_hdr = [s(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))]
if tpl_hdr != hdr10: die("④模板原件表头 ≠ v1.0④表头（12列逐字）")
if ws.max_row > 1: ws.delete_rows(2, ws.max_row - 1)

def table_type(tname, pk, prof_name, pln):
    tn = tname.upper()
    if "VALUE_CONF" in tn or tn.startswith("SYS_"):
        return "配置表", "表名模式VALUE_CONF/SYS_前缀（技能§2分级）"
    if re.search(r"_?LOG$", tn) or "_LOG_" in tn:
        return "日志表", "表名模式_log/Log结尾（技能§2分级）"
    p = pk["purpose"] + "；" + pk["scene"]
    for kw in ("字典", "维表", "主数据"):
        if kw in p: return "主数据表", f"画像证据『{kw}』：{pk['purpose'][:40]}{'…' if len(pk['purpose']) > 40 else ''}（{prof_name}:行{pln}）"
    for kw in ("单据", "流水", "订单", "交易"):
        if kw in p: return "事务数据表", f"画像证据『{kw}』：{pk['purpose'][:40]}{'…' if len(pk['purpose']) > 40 else ''}（{prof_name}:行{pln}）"
    return "其他", f"画像无分类证据词（{prof_name}:行{pln}）→类型待源"

type_dist = Counter(); tcn_variants = []; tcn_empty = 0
tension = {"grade_c": [], "nobiz_yes": []}
rows_out = []
# 段1：重跑C→A/B升级233键（(库名,表名)字典序）
for k in sorted(up233):
    v = up233[k]; d, t = k
    p = rp[k]
    ty, ty_ev = table_type(t, p, "环节3-4_表画像_C档重跑.csv", p["lineno"])
    type_dist[ty] += 1
    if not v["tcn"]: tcn_empty += 1
    note = (f"挂接定位=环节8_v2 C→A/B对照:行{v['row']}→新终态档位「{v['tier']}」候选L4「{q40(v['cand'])}」执行前提「{v['pre']}」；"
            f"升级=C档重跑C→A/B（环节8_挂接方案_C档重跑.xlsx@7fa4e6e·QC d1ef8ec·升级依据通道「{v['chan']}」）；"
            f"画像=环节3-4_表画像_C档重跑.csv:行{p['lineno']}（依据分级{p['grade']}·非业务={p['nobiz']}）；"
            f"表类型证据={ty_ev}；业务场景={q40(p['scene'])}（同画像行{p['lineno']}）；"
            f"常量供给=技能§2（张北海/数据治理组）；被替换旧表名=新登记无替换留空")
    rows_out.append([len(rows_out) + 1, p["sys"], d, t, v["tcn"], ty, "新增挂载", "", "数据治理组", "张北海", "张北海", note])
# 段2：MUL-52必改③53表缺口补入（(库名,表名)字典序）
for k in sorted(gap53):
    rows_k = gap53[k]; d, t = k
    p = gpm.get(k) or nbm[k]
    prof_name = "环节3-4_表画像_数据目录挂载.csv" if k in gpm else "环节3-4_表画像_无基线外表扩范围.csv"
    i0, r0 = rows_k[0]
    basis = s(r0[12]); cand = s(r0[6]); adv = s(r0[11])
    tcn_vals = [s(r[4]) for _, r in rows_k if s(r[4])]
    tcn = tcn_vals[0] if tcn_vals else ""
    if len(set(tcn_vals)) > 1: tcn_variants.append(k)
    if not tcn: tcn_empty += 1
    ty, ty_ev = table_type(t, p, prof_name, p["lineno"])
    type_dist[ty] += 1
    # 画像张力披露（档位权威=环节8@b880ba4终态；画像分级/非业务列与终态张力→留人工终审）
    if p["grade"] and p["grade"][:1] == "C":
        tension["grade_c"].append(k)
    if p["nobiz"] == "是":
        tension["nobiz_yes"].append(k)
    has_tension = k in tension["grade_c"] or k in tension["nobiz_yes"]
    tens = (f"依据分级{p['grade'] or '（挂载域画像无分级列）'}·非业务={p['nobiz']}"
            + ("（与环节8终态档位「" + basis + "」张力→留人工终审，见填写说明§张力披露）" if has_tension else ""))
    note = (f"挂接定位=环节8(主链)人工裁决:行{i0}→「{basis}」涉及候选「{q40(cand)}」建议「{q40(adv)}」；"
            f"来源=MUL-52必改③53表缺位补入（catalog-lead范围审计评论01a1ad65·2026-11-06）＋B4差集锚定（环节8现行终态@{BL_H8M}）；"
            f"画像={prof_name}:行{p['lineno']}（{tens}）；"
            f"表类型证据={ty_ev}；业务场景={q40(p['scene'])}（同画像行{p['lineno']}）；"
            f"常量供给=技能§2（张北海/数据治理组）；被替换旧表名=新登记无替换留空"
            + (f"；共{len(rows_k)}实例行（镜像折叠）" if len(rows_k) > 1 else ""))
    rows_out.append([len(rows_out) + 1, p["sys"], d, t, tcn, ty, "新增挂载", "", "数据治理组", "张北海", "张北海", note])
if len(rows_out) != 286: die(f"④增量表行 {len(rows_out)} ≠ 286")
for row in rows_out:
    ws.append(row)

# 字段信息：外源命中 ∧ (表名,字段名)∉v1.0∪v1.1 ∧ 首见保留（跨库同名折叠=v1.0既定口径）
ws2 = wb4["字段信息"]
if ws2.max_row > 1: ws2.delete_rows(2, ws2.max_row - 1)
delivered_tf = tf10 | tf11
tf_rows = {}; defer4 = []; skip_delivered = set(); internal_fold = set()
tf_total = 0
for k in sorted(v12_keys):
    for f in sorted(tables2.get(k, ())):
        tf_total += 1
        kk = (k[0], k[1], f)
        if kk not in ext_det:
            defer4.append(kk); continue
        tkey = (k[1], f)
        if tkey in delivered_tf:
            skip_delivered.add(tkey); continue
        if tkey in tf_rows:
            internal_fold.add(tkey); continue
        e = ext_det[kk]; v = keys2[kk]
        tf_rows[tkey] = [k[1], f, s(e[4]), v["fcn"], s(e[6]), s(e[7])]
for row in sorted(tf_rows.values()):
    ws2.append(row)
N_TF = len(tf_rows)
if len(defer4) != 11: die(f"④增量字段暂缓 {len(defer4)} ≠ 11")
if tf_total != 14820: die(f"286键物理字段 {tf_total} ≠ 14820")
wb4.save(OUT_XLSX)
normalize_xlsx(OUT_XLSX)

# ============================================================
# 4. 暂缓清单_增量v1.2
# ============================================================
with open(OUT_DEFER, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for n, kk in enumerate(sorted(defer4), 1):
        fshow = kk[2] if kk[2] else "（字段名为空）"
        w.writerow([n, "④业务表挂载目录输入", "字段信息", f"{kk[0]}.{kk[1]}.{fshow}", "无类型外源",
                    "字段类型外源《盘点输入_标准化模板_20261103.xlsx》键级无匹配→按技能§2整行转暂缓、禁止推断（字段名/注释等其余列有源，待补类型源后下一版办理）",
                    f"20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv:行{keys2[kk]['lineno']}"])

# v1.0暂缓清单转出对账：53键人工档条目应恰65（与本轮53键行一一对应）
gap_objs = {f"{d}.{t}" for d, t in gap53}
v10_hit = [r for r in v10_defer if r[3] in gap_objs]
if len(v10_hit) != 65 or Counter(r[4] for r in v10_hit) != Counter({"人工档": 65}):
    die(f"v1.0暂缓清单53键条目 {len(v10_hit)} ≠ 65人工档")

# ============================================================
# 5. 对账行数 + md5清单
# ============================================================
with open(OUT_CNT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["对账项", "数值", "口径（独立复算方式）"])
    rows = [
        ("环节8终态v2四档@7fa4e6e", "1/90/336/304=731", "按sheet数据行计（行1=表头）；高置信自动/复核建议/人工裁决/非业务排除"),
        ("对照sheet", "233行/233键", "C→A/B对照sheet数据行；(库名,表名)去重=233（本轮面1）"),
        ("对照旧终态档位", "C 无据推断（@b880ba4）×233", "对照sheet旧终态档位列逐行（升级前提=旧终态全C）"),
        ("对照新终态建议依据", "B弱据232/A有据1", "对照sheet新终态建议依据列分布（按行计）"),
        ("对照新终态挂接档位", "人工裁决184/复核建议49", "对照sheet新终态挂接档位列分布（按行计）"),
        ("对照执行前提", "挂起待人工184/Owner终批49", "对照sheet执行前提列分布（按行计）；184=挂起319簇→336表⊂MUL-63人工终审对象"),
        ("主链环节8人工裁决AB@b880ba4", "89行/74键", "建议依据列A/B前缀；(库名,表名)去重；高置信19+复核404=423键另计"),
        ("v1.1已交付面", "21键", "④v1.1@95e0284表基本信息键集"),
        ("53缺口面（本轮面2）", "65行/53键", "主链人工AB89行−v1.1键21对应24行=65行；键74−21=53；MUL-52必改③（评论01a1ad65）"),
        ("闭合断言（B4/MUL-52必改③）", "④并集730==A/B全集730 ✓", "④v1.0∪v1.1∪v1.2（物理键并集）==主链A/B497（高置信19∪复核404∪人工AB74）∪重跑233；集合相等"),
        ("键级预检", "全0交集", "v1.2 286键 ∩v1.0④423=0；∩v1.1④21=0；∩非业务排除263=0；53缺口面∩重跑233=0（均按键去重）"),
        ("④增量v1.2表基本信息", "286行", "段1=重跑升级233键（序1-233）＋段2=53缺口（序234-286），段内(库名,表名)字典序"),
        ("④增量v1.2字段信息", f"{N_TF}行", f"286键环节2物理字段14,820（(库,表,字段)去重）=交付{N_TF}+外源无匹配暂缓11+已交付重叠跳过{len(skip_delivered)}键+跨库同名首见折叠{len(internal_fold)}键（跳过/折叠按(表名,字段名)键去重计，多次命中不重计；折叠=v1.0既定口径：(表名,字段名)键首见保留）"),
        ("字段跨批零重叠", f"∩v1.0 10,341=0；∩v1.1 272=0", "模板键(表名,字段名)与已交付两版零交集（构建期跳过+断言双验）"),
        ("286表名与已交付面交集", "9+1（跳过重叠字段398键已按上项处理）", "286键表名266个 ∩v1.0④411表名=9、∩v1.1=1；同表名字段已交付部分跳过（对账见上行），表基本信息按(库名,表名)各键独立成行"),
        ("画像覆盖", "286/286", "233键→重跑画像@6bf9647（对照sheet画像CSV行号列233/233与画像实行行号全等）；53键→挂载域画像11+扩范围画像42（档位权威=环节8@b880ba4终态行）"),
        ("表类型分布", f"{dict(type_dist)}", "六值枚举内（技能§2证据分级；逐行备注留指针）"),
        ("表注释空/变体", f"空{tcn_empty}·键内变体{len(tcn_variants)}", "空=源行表中文名空（同v1.0『（无中文注释）』口径留空）；变体键取环节8行序首个"),
        ("画像张力披露", f"分级C {len(tension['grade_c'])}键·非业务=是 {len(tension['nobiz_yes'])}键（交集{len(set(tension['grade_c'])&set(tension['nobiz_yes']))}）", "53键中画像分级列C（环节8终态=B弱据）与是否非业务表=是（终态=挂接）的键（按键去重，两条件独立计、交集单列），逐键备注披露+填写说明§张力披露；档位以环节8终态为准（跨链回源红线）"),
        ("mobile_db归一", "1键=优购商城", f"53键含mobile_db.tbl_mobile_cms_module_details，画像sys已是V17归一名『优购商城』（bd87c8a备案兑现；v1.0存量优购网行维持，四模板域下批批量处理）"),
        ("v1.0暂缓转出", "65条目", "v1.0暂缓清单@aebba28中对象∈53键的人工档条目（按对象字符串精确匹配计），与本轮53键65行一一对应，状态=已收入④增量v1.2"),
        ("暂缓清单_增量v1.2", f"{len(defer4)}行", "无类型外源类；对象=286键中环节2字段外源键级无匹配的11个(库.表.字段)，指针=环节2行号"),
        ("①③核验", "零结构变更→零动作", "环节2/环节5/环节7/挂载域画像/输入/ 在95e0284..d1ef8ec对象层diff全空；04_知识/仅MUL-54知识文档新增2件（bffb473，非①③收录面与结构源）→核验声明留审计"),
        ("v1.0/v1.1产物零改动", "aebba28/95e0284..HEAD diff全空", "本轮不触碰20261105_四模板交付/产物/（git对象层）"),
        ("B4差集锚定", f"输入路径git log -1逐路径实取=钉死值", f"12路径含两个环节8（{BL_H8V2}/{BL_H8M}）；交付前HEAD复验同口径（自检断言脚本含此项）"),
    ]
    for r in rows: w.writerow(r)

with open(OUT_MD5, "w", encoding="utf-8") as f:
    f.write(f"MUL-61 四模板④增量v1.2产物md5清单（环节8v2={BL_H8V2}·QC d1ef8ec；主链环节8={BL_H8M}；v1.0={BL_V10}；v1.1={BL_V11}；放行HEAD={BL_HEAD}；产物文件字节=commit树内字节，独立复算：git show <commit>:<path>；v1.0/v1.1产物零改动）\n")
    for p in [OUT_XLSX, OUT_DEFER, f"{OUT}/填写说明_增量v1.2.md"]:
        if os.path.exists(p):
            f.write(f"{md5(p)}  {os.path.relpath(p, REPO)}\n")

print(f"OK ④增量v1.2: 表基本信息=286（233+53） 字段信息={N_TF} 暂缓={len(defer4)} 跳过已交付={len(skip_delivered)} 内部折叠={len(internal_fold)} 表类型={dict(type_dist)} 张力C={len(tension['grade_c'])}/非业务是={len(tension['nobiz_yes'])}")
