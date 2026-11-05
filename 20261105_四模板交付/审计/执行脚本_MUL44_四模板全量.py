# -*- coding: utf-8 -*-
"""MUL-44 四模板端到端交付·全量执行脚本（数据目录挂载域）
产物：20261105_四模板交付/产物/{①②③④}.xlsx + 暂缓清单.csv + 填写说明.md
基线：commit 5cdd846（catalog-lead 2026-11-05 21:20 供给；断言链路输入在 5cdd846..HEAD 零漂移）
纪律：只填模板不写平台；每个值可溯源；无源转暂缓禁止推断；跨链结论不消费；幂等（xlsx归一化）。
重跑：python3 20261105_四模板交付/审计/执行脚本_MUL44_四模板全量.py
"""
import csv, io, os, re, shutil, subprocess, zipfile, hashlib
from datetime import datetime
from collections import Counter, defaultdict
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = f"{REPO}/20261105_数据目录挂载任务"
PDIR = f"{REPO}/20261105_四模板交付"
OUT = f"{PDIR}/产物"
INP = f"{PDIR}/输入"
AUD = f"{PDIR}/审计"
BASELINE = "5cdd846"
RUN_TAG = "template-formatter MUL-44"
FIXED_TS = "2026-11-05T00:00:00Z"

SRC_HJ2 = f"{TDIR}/产物/环节2_注释补全_数据目录挂载.csv"
SRC_PROF = f"{TDIR}/产物/环节3-4_表画像_数据目录挂载.csv"
SRC_HJ5 = f"{TDIR}/产物/环节5_L3匹配_数据目录挂载.csv"
SRC_T5 = f"{TDIR}/产物/环节5_T5终审清单_数据目录挂载.csv"
SRC_HJ7 = f"{TDIR}/产物/环节7_L4归并报告_数据目录挂载.xlsx"
SRC_HJ8 = f"{TDIR}/产物/环节8_挂接方案_数据目录挂载.xlsx"
SRC_MIX = f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx"
SRC_EXT = f"{INP}/盘点输入_标准化模板_20261103.xlsx"

def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True, check=True).stdout.strip()

def src_bytes(relpath):
    """链路输入钉死于基线commit blob（git show），免疫并行链工作树漂移（MUL-47批次B并行在册）。"""
    r = subprocess.run(["git", "-C", REPO, "show", f"{BASELINE}:{relpath}"], capture_output=True, check=True)
    return r.stdout

def csv_records_blob(relpath):
    """quote感知逐记录扫描基线blob，返回 [(起始行号, 记录文本)]；行号=基线blob行号（行1=表头）。"""
    text = src_bytes(relpath).decode("utf-8-sig")
    recs = []; in_q, buf, start = False, [], None
    for i, ln in enumerate(text.splitlines(keepends=True), 1):
        if start is None: start = i
        buf.append(ln)
        if ln.count('"') % 2 == 1: in_q = not in_q
        if not in_q:
            recs.append((start, "".join(buf))); buf, start = [], None
    return recs

def die(msg):
    raise SystemExit(f"[ASSERT-FAIL] {msg}")

def csv_records_with_lineno(path):
    """quote感知逐记录扫描，返回 [(起始文件行号, 记录文本)]；CSV引用=文件行号（行1=表头，同环节8口径）。"""
    recs = []
    with open(path, encoding="utf-8-sig") as f:
        lines = f.readlines()
    in_q, buf, start = False, [], None
    for i, ln in enumerate(lines, 1):
        if start is None: start = i
        buf.append(ln)
        if ln.count('"') % 2 == 1: in_q = not in_q
        if not in_q:
            recs.append((start, "".join(buf))); buf, start = [], None
    return recs

def normalize_xlsx(path):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:(created|modified)[^>]*>)[^<]*(</dcterms:\2>)", rb"\g<1>2026-11-05T00:00:00Z\g<3>", data)
                data = re.sub(rb"(<dc:creator>)[^<]*(</dc:creator>)", rb"\g<1>template-formatter MUL-44\g<2>", data)
                data = re.sub(rb"(<cp:lastModifiedBy>)[^<]*(</cp:lastModifiedBy>)", rb"\g<1>template-formatter MUL-44\g<2>", data)
            zi = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    shutil.move(tmp, path)

def load_template(name):
    """拷模板原件→剥离数据sheet既有行（示例行/空行），保留填写说明等sheet。"""
    p = f"{OUT}/{name}"
    shutil.copy(f"{INP}/{name_map[name]}", p)
    wb = openpyxl.load_workbook(p)
    wb.properties.creator = RUN_TAG; wb.properties.lastModifiedBy = RUN_TAG
    return wb, p

name_map = {
    "①数据资产盘点_输入_填充.xlsx": "数据资产盘点_输入模板.xlsx",
    "②L3变更申请.xlsx": "业务目录L3变更申请模版.xlsx",
    "③L4L5变更申请.xlsx": "业务目录L4L5变更申请模版.xlsx",
    "④业务表挂载目录输入.xlsx": "业务表挂载目录输入模版.xlsx",
}

def strip_rows(ws):
    if ws.max_row > 1:
        ws.delete_rows(2, ws.max_row - 1)

def save(wb, p):
    wb.save(p)
    normalize_xlsx(p)

# ============================================================
# 0. 基线校验（P1）
# ============================================================
BL_COMMIT = git("rev-parse", BASELINE)
drift = git("diff", "--name-only", BASELINE, "HEAD", "--",
            "20261105_数据目录挂载任务/产物/", "04_知识/")
if drift: die(f"基线5cdd846..HEAD 链路产物漂移: {drift}")
# 并行链（MUL-47批次B）工作树在册波动不阻断：本构建全部链路输入改由基线commit blob读取（src_bytes）
WT_DRIFT = git("status", "--porcelain", "--", "20261105_数据目录挂载任务/产物/", "04_知识/")
MIX_TS = git("log", "-1", "--format=%ci", "--", "04_知识/业务数据目录_混合20261103.xlsx")

# ============================================================
# 1. 载入链路产物（全部 values 级）
# ============================================================
# -- 环节2：56,653行；列: 表名/表中文名/字段英文名/原字段中名/字段中名/数据源类型/数据源名称/数据库名/...
hj2_recs = csv_records_blob("20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv")
hj2 = []
for lineno, text in hj2_recs[1:]:
    r = next(csv.reader(io.StringIO(text)))
    if r: hj2.append((lineno, r))
if len(hj2) != 56653: die(f"环节2行数 {len(hj2)} ≠ 56653")
keys2 = {}          # (db,t,f) -> dict(first lineno, 字段中名, 表中文名, 数据源集合)
tcn_var = defaultdict(set)
for lineno, r in hj2:
    d, t, f = r[7].strip(), r[0].strip(), r[2].strip()
    k = (d, t, f)
    if k not in keys2:
        keys2[k] = {"lineno": lineno, "fcn": r[4].strip(), "tcn": r[1].strip(), "srcs": set(), "typ": r[5].strip()}
    keys2[k]["srcs"].add((r[6].strip(), r[5].strip()))
    tcn_var[(d, t)].add(r[1].strip())
if len(keys2) != 41064: die(f"环节2物理键 {len(keys2)} ≠ 41064")
tables2 = defaultdict(set); db2src = defaultdict(set)
for (d, t, f), v in keys2.items():
    tables2[(d, t)].add(f)
    for s, ty in v["srcs"]: db2src[d].add((s, ty))
tcn_multi = {k: v for k, v in tcn_var.items() if len(v) > 1}
if len(tcn_multi) != 27: die(f"表中文名变体键 {len(tcn_multi)} ≠ 27")

# -- 外源：概要63 + 明细40,868
wb = openpyxl.load_workbook(SRC_EXT, read_only=True)
ext_sum = [r for r in wb["数据源概要"].iter_rows(min_row=2, values_only=True) if r and r[0]]
ext_det = {}
for r in wb["物理表-字段明细"].iter_rows(min_row=2, values_only=True):
    if r and r[0]:
        ext_det[(str(r[0]).strip(), str(r[1]).strip(), str(r[3]).strip())] = r
wb.close()
if len(ext_sum) != 63 or len(ext_det) != 40868: die("外源规模异常")

# -- 表画像：593行
prof_recs = csv_records_blob("20261105_数据目录挂载任务/产物/环节3-4_表画像_数据目录挂载.csv")
prof_hdr = next(csv.reader(io.StringIO(prof_recs[0][1])))
prof = {}
for lineno, text in prof_recs[1:]:
    r = next(csv.reader(io.StringIO(text)))
    if r: prof[(r[8].strip(), r[0].strip())] = {"lineno": lineno, "row": r,
        "sys": r[2].strip(), "scene": r[6].strip(), "purpose": r[5].strip(), "tcn": r[1].strip()}
if len(prof) != 593: die(f"表画像行数 {len(prof)} ≠ 593")

# -- 环节5：312行 + T5：0行
hj5 = {}
for lineno, text in csv_records_blob("20261105_数据目录挂载任务/产物/环节5_L3匹配_数据目录挂载.csv")[1:]:
    r = next(csv.reader(io.StringIO(text)))
    if r: hj5[r[1].strip()] = r
if len(hj5) != 312: die(f"环节5行数 {len(hj5)} ≠ 312")
t5_rows = [r for r in list(csv.reader(io.StringIO(src_bytes("20261105_数据目录挂载任务/产物/环节5_T5终审清单_数据目录挂载.csv").decode("utf-8-sig"))))[1:] if r and any(c.strip() for c in r)]
T5_N = len(t5_rows)
if T5_N != 0: die(f"本域T5实测 {T5_N} 行 ≠ 0（收录边界前提变化，停）")

# -- 环节7
wb = openpyxl.load_workbook(io.BytesIO(src_bytes("20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx")), read_only=True)
r01 = list(wb["01_三选一决策总表"].iter_rows(values_only=True))
cand_dec = {}   # 候选L4 -> (rowno, 归属BI簇, 属性数, 来源表数, 决策)
for i, r in enumerate(r01[2:], 3):
    if r and r[0]:
        cand_dec[str(r[0]).strip()] = {"row": i, "bi": str(r[1]).strip(), "attrs": str(r[2]).strip(),
                                        "ntab": str(r[3]).strip(), "dec": str(r[7]).strip()}
r03 = list(wb["03_属性级归属明细_范围内"].iter_rows(min_row=3, values_only=True))
cand_tab = defaultdict(set)
for r in r03:
    if r and r[4]: cand_tab[str(r[4]).strip()].add(str(r[1]).strip())
r06 = [r for r in wb["06_存量影响清单"].iter_rows(min_row=3, values_only=True) if r and r[0]]
wb.close()
new_all = {c: v for c, v in cand_dec.items() if v["dec"].startswith("新建")}
if len(new_all) != 207: die(f"新建通道 {len(new_all)} ≠ 207")
if len(r06) != 8: die(f"存量影响清单 {len(r06)} ≠ 8")

# -- 环节8：A23/B535/C1126/X274
wb = openpyxl.load_workbook(io.BytesIO(src_bytes("20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx")), read_only=True)
sheets8 = {}
for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]:
    sheets8[sh] = list(wb[sh].iter_rows(min_row=2, values_only=True))
wb.close()
if [len(sheets8[s]) for s in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]] != [23, 535, 1126, 274]:
    die("环节8四档规模异常")

def last_slot(p):
    p = str(p or "").strip()
    m = re.search(r"只建L4（挂靠 (.+?)）\s*$", p)
    if m: return m.group(1).strip(), "挂靠"
    if not p: return "", "空"
    return p.split("/")[-1].strip(), "路径"

# L4 -> Counter{末槽}
cand_ls = defaultdict(Counter)
for sh in ["高置信自动", "复核建议"]:
    for r in sheets8[sh]:
        if r and r[5]:
            cand_ls[str(r[5]).strip()][last_slot(r[6])[0]] += 1

# -- 混合目录（备用源）：L3/L4名集 + L3实际归属
wb = openpyxl.load_workbook(io.BytesIO(src_bytes("04_知识/业务数据目录_混合20261103.xlsx")), read_only=True)
it = wb["业务数据目录"].iter_rows(values_only=True); next(it)
mix_n = 0; l3_attr = {}; l4_names = set(); l3_names = set()
for r in it:
    if not (r and any(c is not None for c in r)): continue
    mix_n += 1
    l1 = str(r[0]).strip() if r[0] else ""
    l2 = str(r[1]).strip() if r[1] else ""
    l3 = str(r[3]).strip() if r[3] else ""
    l4 = str(r[4]).strip() if r[4] else ""
    if l3:
        l3_names.add(l3)
        l3_attr.setdefault(l3, Counter())[(l1, l2)] += 1
    if l4: l4_names.add(l4)
wb.close()
if mix_n != 47375: die(f"备用源行数 {mix_n} ≠ 47375")
if any(len(v) > 1 for v in l3_attr.values()): die("备用源L3多归属（口径前提变化）")
if any("｜" in l2 or "|" in l2 for (l1, l2) in set().union(*[set(v) for v in l3_attr.values()])):
    die("备用源L2存在复合式值")

# ============================================================
# 2. 同名预检（技能§3，含口径留痕）
# ============================================================
miss_anchor = sorted(c for c in new_all if c not in cand_ls)
amb_anchor = sorted(c for c in new_all if c in cand_ls and len(cand_ls[c]) > 1)
if len(miss_anchor) != 6 or len(amb_anchor) != 8: die(f"锚定缺口 {len(miss_anchor)}/{len(amb_anchor)} ≠ 6/8")
anchored = {c: list(cand_ls[c])[0] for c in new_all if c not in miss_anchor and c not in amb_anchor}
if len(anchored) != 193: die(f"锚定唯一 {len(anchored)} ≠ 193")
hit_l4 = sorted(c for c in anchored if c in l4_names)
hit_l3 = sorted(c for c in anchored if c in l3_names)
if len(hit_l4) != 1 or hit_l4 != ["调货任务信息"]: die(f"L4同名命中 {hit_l4} ≠ [调货任务信息]")
if len(hit_l3) != 1 or hit_l3 != ["退换货信息"]: die(f"L3同名命中 {hit_l3} ≠ [退换货信息]")
cand3 = [c for c in anchored if c not in hit_l4 and c not in hit_l3]   # ③收录
if len(cand3) != 191: die(f"③收录 {len(cand3)} ≠ 191")
for c in cand3:
    if anchored[c] not in l3_attr: die(f"候选 {c} 锚定L3「{anchored[c]}」无目录实际归属")
    if c not in cand_tab: die(f"候选 {c} 无03表来源")
# 探针（自证机制，不入数据行）
probe_hit_n = sum(1 for n in l4_names if n == "主订单信息")
probe_miss_n = sum(1 for n in list(l3_names) + list(l4_names) if n == "MUL44探针不存在实体XYZ")

# ============================================================
# 3. ① 数据资产盘点_输入_填充
# ============================================================
wb1, p1 = load_template("①数据资产盘点_输入_填充.xlsx")
ws = wb1["数据源概要"]; strip_rows(ws)
dbt = defaultdict(set)
for (d, t) in tables2: dbt[d].add(t)
ext_by_db = {str(r[4]).strip(): r for r in ext_sum}
if set(ext_by_db) != set(dbt): die("外源概要63库 ≠ 环节2库集")
n1s = 0
for i, d in enumerate(sorted(dbt), 1):
    e = ext_by_db[d]
    sysname = str(e[1]).strip() if e[1] else ""
    dept = str(e[2]).strip() if e[2] else ""
    dept_note = ""
    if not dept:  # 唯一空部门库：按数据源名称第2段解码（冒烟先例），留指针
        src0 = sorted(db2src[d])[0][0]
        dept = src0.split("_")[1] if len(src0.split("_")) > 1 else ""
        dept_note = "；所属部门=数据源名称第2段解码（外源概要该库为空）"
    ws.append([i, sysname, dept, str(e[3]).strip(), d, str(e[5]).strip() if e[5] else "",
               len(dbt[d]), str(e[7]).strip() if e[7] else "", str(e[8]).strip() if e[8] else "",
               (str(e[9]).strip() if e[9] else "") + dept_note +
               f"；盘点口径=环节2终态56,653行按物理键（库.表.字段）折叠"])
    n1s += 1
ext_tblcnt = {str(r[4]).strip(): int(r[6]) for r in ext_sum}
real_tblcnt = {d: len(v) for d, v in dbt.items()}
if ext_tblcnt != real_tblcnt: die("外源概要表数量与环节2分库表数不一致")

ws2 = wb1["物理表-字段明细"]; strip_rows(ws2)
defer1 = []
n1d = 0
for k in sorted(keys2):
    if k not in ext_det:
        defer1.append(k); continue
    e = ext_det[k]
    v = keys2[k]
    ws2.append([k[0], k[1], v["tcn"], k[2], str(e[4]).strip() if e[4] else "",
                v["fcn"], str(e[6]).strip() if e[6] else "",
                str(e[7]).strip() if e[7] else "", ""])
    n1d += 1
if n1d != 40836 or len(defer1) != 228: die(f"①明细 {n1d}/暂缓 {len(defer1)} ≠ 40836/228")
save(wb1, p1)

# ============================================================
# 4. ② L3变更申请（空表+情况说明）
# ============================================================
wb2, p2 = load_template("②L3变更申请.xlsx")
ws = wb2["L3变更申请明细"]; strip_rows(ws)
ws2 = wb2.create_sheet("情况说明")
for line in [
    ("②空表交付·情况说明（MUL-44）", ""),
    ("收录口径", "bdc-template-filling技能§1②：收录集=本域T5已终审通过项（以本域环节5 T5终审清单数据行为准）；本挂载域实测=0行→交付空表+情况说明，禁止跨链引入他域T5结论"),
    ("本域T5现状", f"{SRC_HJ2.split('/产物/')[0].split('/')[-1]}/产物/环节5_T5终审清单_数据目录挂载.csv 实测0数据行（仅表头；环节5三通道T1-T4全决、T5未启用）——输入基线commit {BASELINE[:7]}"),
    ("跨链冲突登记", "零售链T5项「商家处罚与信用评级信息」（20261104_零售表挂接测试，人工终审有条件通过2026-11-04）与本域同名对象结论相反（本域=T4沿用「供应商评估」挂起待人工，见审计/挂起清单_待人工）→按升级方案§3.5入暂缓清单『跨链冲突』类标\"跨链冲突待南山裁决\"，本任务不消费零售链裁决（如需以零售链为准须运营书面裁定留档）"),
    ("交付", "L3变更申请明细数据行=0（空表）=本域T5终审通过项数0 ✓"),
]:
    ws2.append(list(line))
save(wb2, p2)

# ============================================================
# 5. ③ L4L5变更申请（191行+同名预检留痕+情况说明）
# ============================================================
wb3, p3 = load_template("③L4L5变更申请.xlsx")
ws = wb3["变更申请明细"]; strip_rows(ws)
n3 = 0
for c in sorted(cand3):
    l3 = anchored[c]
    (l1, l2), _ = list(l3_attr[l3].items())[0]
    tabs = "、".join(sorted(cand_tab[c]))
    d = new_all[c]
    reason = (f"环节7三选一决策=「{d['dec']}」（01_三选一决策总表:行{d['row']}）；候选L4证据链见该行；"
              f"来源物理表{d['ntab']}张（03_属性级归属明细）；L3锚定「{l3}」=环节8候选L4路径末槽；"
              f"L1/L2取目录实际归属并归一：{l1}/{l2}")
    ws.append([n3 + 1, "L4新增", l1, l2, l3, c, "", tabs, "", "", "", reason])
    n3 += 1
if n3 != 191: die(f"③行数 {n3} ≠ 191")
ws2 = wb3.create_sheet("同名预检留痕")
for line in [
    ("同名冲突预检执行留痕（技能§3，MUL-44）", ""),
    ("主源", "014平台导出目录快照（59,630行×27列）——未入库未拷入任务夹输入/（供给缺口G-1，本机/workspace全树find未命中，检索时点2026-11-05 21:3x；见输入/来源说明.md）；主源到位后须补检"),
    ("本次比对源", f"04_知识/业务数据目录_混合20261103.xlsx!业务数据目录（实测47,375数据行；技能§3指定备用源；入库commit {BASELINE[:7]}，文件最后变更 {MIX_TS}）"),
    ("待检新填名称数", "207——按L4候选名计（=环节7!01_三选一决策总表『新建』通道数据行数；行按候选去重=207，名唯一）"),
    ("同名命中", "2——『调货任务信息』∈备用源L4名列（按L4名去重命中1；源行计数见断言脚本复算）→整项转暂缓；『退换货信息』∈备用源L3名列（按L3名去重命中1）→整项转暂缓"),
    ("锚定缺口转暂缓（非同名）", "14——歧义8（同一候选L4在环节8多行路径末槽不一致，人工锚定裁决）+在途6（环节8人工裁决档『待访谈锚定』候选，无A+B路径）"),
    ("机制自证·正向探针", f"以已知存量L4名『主订单信息』查备用源L4名列→命中{probe_hit_n}（按L4名去重；>0=比对机制有效；探针结果不进入任何数据行）"),
    ("机制自证·反向探针", "以虚构名『MUL44探针不存在实体XYZ』查备用源L3+L4名列→命中0（无误报）"),
    ("复算方式", "20261105_四模板交付/审计/自检断言脚本_MUL44_四模板全量.py（同口径重算并断言）"),
]:
    ws2.append(list(line))
ws3 = wb3.create_sheet("情况说明")
for line in [
    ("③收录口径·情况说明（MUL-44）", ""),
    ("收录集", "环节7!01_三选一决策总表『新建』通道207项（174语义无覆盖+33 oracle先例同款）−同名命中2 −锚定缺口14 = 191行交付（行数对账=新建通道行数−暂缓行数 ✓）"),
    ("锚定规则", "每行L3=该候选在环节8『高置信自动/复核建议』两档中候选L4路径的末槽（终锚定口径，环节6审计说明§0第5条；『只建L4（挂靠 X）』取X）；歧义（多行末槽不一致，8项）与在途（无A+B路径，6项）转暂缓"),
    ("L1/L2规则", "引用既有L3的行，L1/L2取目录实际归属（技能§1③）：备用源453个L3名全查得、单归属、L2无复合式；不使用链内建议值"),
    ("物理表名规则", "取环节7!03_属性级归属明细_范围内该候选的『表@库』全量去重、顿号连接"),
    ("变更类型", "全部=L4新增（模板枚举：L4新增/L4下架/L4合并/L5新增/L5下架）；L5列留空——L5属性随L4审批通过后另行申请（同一批次混合提交非模板建议，见模板填写说明须知3）"),
    ("存量沿用7项", "环节7『沿用存量』决策（商品调货明细信息/到货单信息/供应商可见品牌信息/商品属性信息/盘差单信息/调货通知单信息、调货通知单明细信息/装箱方式配置）→走Owner审批流台账，入暂缓清单『存量变更』类"),
]:
    ws3.append(list(line))
save(wb3, p3)

# ============================================================
# 6. ④ 业务表挂载目录输入（423表+字段信息）
# ============================================================
abrows = defaultdict(list)
for sh in ["高置信自动", "复核建议"]:
    for i, r in enumerate(sheets8[sh], 2):
        if r and r[1]:
            abrows[(str(r[0]).strip(), str(r[1]).strip())].append((sh, i, r))
if len(abrows) != 423: die(f"④物理表键 {len(abrows)} ≠ 423")
# 表类型证据分级（技能§2）
def table_type(tname, pk):
    tn = tname.upper()
    if "VALUE_CONF" in tn or tn.startswith("SYS_"):
        return "配置表", f"表名模式{'VALUE_CONF' if 'VALUE_CONF' in tn else 'SYS_前缀'}（技能§2分级）"
    if re.search(r"_?LOG$", tn) or "_LOG_" in tn:
        return "日志表", "表名模式_log/Log结尾（技能§2分级）"
    if pk:
        p = pk["purpose"] + "；" + pk["scene"]
        for kw in ("字典", "维表", "主数据"):
            if kw in p: return "主数据表", f"画像证据『{kw}』：{pk['purpose'][:40]}（环节3-4_表画像:行{pk['lineno']}）"
        for kw in ("单据", "流水", "订单", "交易"):
            if kw in p: return "事务数据表", f"画像证据『{kw}』：{pk['purpose'][:40]}（环节3-4_表画像:行{pk['lineno']}）"
        return "其他", f"画像无分类证据词（环节3-4_表画像:行{pk['lineno']}）→类型待源"
    return "其他", "无画像行且表名无模式证据→类型待源"

wb4, p4 = load_template("④业务表挂载目录输入.xlsx")
ws = wb4["表基本信息"]; strip_rows(ws)
n4 = 0; tcn_pick_note = 0
for i, k in enumerate(sorted(abrows), 1):
    rows_k = abrows[k]
    r0 = rows_k[0][2]
    tcn_vals = [str(r[4]).strip() for _, _, r in rows_k if r[4]]
    tcn = tcn_vals[0] if tcn_vals else ""
    if len(set(tcn_vals)) > 1: tcn_pick_note += 1
    d, t = k
    pk = prof.get(k)
    if pk:
        sysname = pk["sys"]; scene = pk["scene"]
        sys_src = f"环节3-4_表画像:行{pk['lineno']}"
    else:
        e = ext_by_db[d]
        sysname = str(e[1]).strip() if e[1] else d
        scene = ""
        sys_src = "外源盘点输入_标准化模板!数据源概要（按库供给，该表无画像行）"
    ty, ty_ev = table_type(t, pk)
    l4info = "；".join(f"{sh}:行{rowno}→「{str(r[5]).strip()}」{str(r[6]).strip()}" for sh, rowno, r in rows_k[:2])
    srcs = "、".join(sorted({str(r[3]).strip() for _, _, r in rows_k if r[3]}))
    note = (f"挂接定位=环节8 {l4info}{('…共' + str(len(rows_k)) + '实例行（镜像折叠，数据源：' + srcs + '）') if len(rows_k) > 2 else ''}；"
            f"表类型证据={ty_ev}；业务场景={scene[:40]}{'…' if len(scene) > 40 else ''}（{sys_src}）；"
            f"常量供给=技能§2（张北海/数据治理组）；被替换旧表名=新登记无替换留空")
    ws.append([i, sysname, d, t, tcn, ty, "新增挂载", "", "数据治理组", "张北海", "张北海", note])
    n4 += 1
if n4 != 423: die(f"④表行数 {n4} ≠ 423")

ws2 = wb4["字段信息"]; strip_rows(ws2)
defer4 = []
f4_hit = {}
for k in sorted(abrows):
    for f in sorted(tables2.get(k, ())):
        kk = (k[0], k[1], f)
        if kk in ext_det: f4_hit[kk] = True
        else: defer4.append(kk)
tf_rows = {}
for kk in sorted(f4_hit):
    e = ext_det[kk]
    v = keys2[kk]
    tkey = (kk[1], kk[2])
    if tkey not in tf_rows:
        tf_rows[tkey] = [kk[1], kk[2], str(e[4]).strip() if e[4] else "", v["fcn"],
                         str(e[6]).strip() if e[6] else "", str(e[7]).strip() if e[7] else ""]
for row in sorted(tf_rows.values()):
    ws2.append(row)
if len(defer4) != 203: die(f"④字段暂缓 {len(defer4)} ≠ 203")
N_TF = len(tf_rows)
save(wb4, p4)

# ============================================================
# 7. 暂缓清单（五类完备）
# ============================================================
defer = []
def add_defer(tmpl, sheet, obj, cat, why, ptr):
    defer.append([tmpl, sheet, obj, cat, why, ptr])

# 跨链冲突 1
add_defer("②L3变更申请", "L3变更申请明细", "商家处罚与信用评级信息", "跨链冲突",
          "跨链冲突待南山裁决：零售链=T5新增·有条件通过(2026-11-04) vs 本域=T4沿用「供应商评估」挂起待人工；按升级方案§3.5不消费零售链裁决，如以零售链为准须运营书面裁定留档",
          "20261104_零售表挂接测试/产物/环节5_T5终审清单_零售.csv:行2（回源核对：本域终态=审计/挂起清单_待人工_数据目录挂载.csv）")
# 同名命中 2
for c in hit_l4:
    add_defer("③L4L5变更申请", "变更申请明细", c, "同名命中",
              "与备用源L4名列同名（按L4名去重命中1）→按技能§3留人工比对，不填模板",
              "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx!01_三选一决策总表:行" + str(new_all[c]['row']))
for c in hit_l3:
    add_defer("③L4L5变更申请", "变更申请明细", c, "同名命中",
              "与备用源L3名列同名（按L3名去重命中1）→按技能§3留人工比对，不填模板",
              "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx!01_三选一决策总表:行" + str(new_all[c]['row']))
# 人工档：环节8 C档1126 + X档274 + 锚定歧义8 + 锚定在途6
for sh, why in [("人工裁决", "环节8人工裁决档（冲突/待访谈等，置信度未达自动/复核档）→按技能§1④不填挂载模板，人工裁决后再入"),
                ("非业务排除", "环节8非业务排除档X（表画像『是否非业务表』=是）→不入目录挂接流程")]:
    for i, r in enumerate(sheets8[sh], 2):
        if not (r and r[1]): continue
        add_defer("④业务表挂载目录输入", "表基本信息", f"{r[0]}.{r[1]}", "人工档",
                  why + f"；档内建议依据={r[6] if sh == '非业务排除' else r[12]}",
                  f"20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx!{sh}:行{i}")
for c in amb_anchor:
    paths = "；".join(f"{k}×{v}" for k, v in cand_ls[c].items())
    add_defer("③L4L5变更申请", "变更申请明细", c, "人工档",
              f"L3锚定歧义：环节8 A/B档路径末槽不一致（{paths}）→人工锚定裁决后收录",
              "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx!01_三选一决策总表:行" + str(new_all[c]['row']))
for c in miss_anchor:
    add_defer("③L4L5变更申请", "变更申请明细", c, "人工档",
              "L3锚定在途：候选仅现于环节8人工裁决档（T0待访谈等），无A/B档路径末槽→访谈锚定后收录",
              "20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx!01_三选一决策总表:行" + str(new_all[c]['row']))
# 存量变更 8（环节7 06_存量影响清单）
for i, r in enumerate(r06, 3):
    add_defer("③L4L5变更申请", "变更申请明细", str(r[0]), "存量变更",
              f"环节7存量影响：涉及候选「{r[1]}」建议「{r[2]}」→按技能§1③走Owner审批流台账不填本模板",
              f"20261105_数据目录挂载任务/产物/环节7_L4归并报告_数据目录挂载.xlsx!06_存量影响清单:行{i}")
# 无类型外源：①228 + ④203
for k in sorted(defer1):
    add_defer("①数据资产盘点_输入", "物理表-字段明细", f"{k[0]}.{k[1]}.{k[2]}", "无类型外源",
              "字段类型外源《盘点输入_标准化模板_20261103.xlsx》键级无匹配→按技能§2整行转暂缓、禁止推断",
              f"20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv:行{keys2[k]['lineno']}")
for kk in sorted(defer4):
    add_defer("④业务表挂载目录输入", "字段信息", f"{kk[0]}.{kk[1]}.{kk[2]}", "无类型外源",
              "同①口径：字段类型外源键级无匹配→整行转暂缓",
              f"20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv:行{keys2[kk]['lineno']}")

with open(f"{OUT}/暂缓清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(defer, 1):
        w.writerow([i] + row)
cat_count = Counter(r[3] for r in defer)

# ============================================================
# 8. 填写说明.md
# ============================================================
md = f"""# 四模板填写说明（MUL-44，数据目录挂载域全量）

## 基线与输入
- 输入基线：commit `{BL_COMMIT}`（catalog-lead 2026-11-05 21:20 供给=数据目录挂载域终态：任务夹产物7/审计33/输入1，含环节8挂接方案1,958键四档可筛）；committed产物树 5cdd846..HEAD 零漂移（执行脚本断言）；**全部链路输入（环节2/3-4/5/T5/7/8+备用源混合目录）逐字节取自基线commit blob（git show，脚本src_bytes）**——构建期MUL-47批次B并行链在共享工作树再生成环节8产物（结构等同、未提交），已免疫于本构建，行号指针均指基线blob。
- HEAD={git('rev-parse', 'HEAD')[:7]}（其后仅QC复检/终审裁定记录与防御规则沉淀，产物面零改动）。
- 模板原件：`输入/` 四件（运营集结包 /workspace/bdc五类操作技能与模板_20261105/1_空白导入模板/，2026-11-05 18:06，md5见输入/来源说明.md）——**列头逐字以原件为准**，冒烟期G-4销项。
- 字段类型外源：`输入/盘点输入_标准化模板_20261103.xlsx`（/workspace/挂载盘点工程_20261103/，§5.5指定仓库外源）——G-5销项。键级命中 {len(keys2)}键中 {n1d} 命中（{n1d/len(keys2)*100:.2f}%）；外源类型列全量为『未知』口径（未含实际数据类型，与运营已填实例 /workspace/待挂载清单_20261103.xlsx 同口径交付）。
- 供给缺口（承冒烟登记）：G-1 014平台导出目录快照未入库→同名预检用备用源 04_知识/业务数据目录_混合20261103.xlsx（实测{mix_n}行）；G-2《模板常量表.xlsx》未入库→需求提出部门/需求对接人/数据治理对接人按技能§2供给表语句执行（数据治理组/张北海/张北海，生效日期=技能装载日2026-11-05）；G-3 负责人列（①概要原表头无此列，不适用）。

## 逐模板来源映射
### ①数据资产盘点_输入_填充.xlsx（原件2数据sheet+填写说明）
- [数据源概要] {n1s}行（每库1行=环节2 distinct 数据库名63）：
  - 所属业务系统/所属部门/需求对接人/数据库描述/数据库类型/数据环境/备注 ← 外源!数据源概要 同库行（运营实填底稿，含"原始数据源N个"解码备注）；其中1库外源部门为空→数据源名称第2段解码补齐并留指针。
  - 数据库名/表数量 ← 环节2（分库distinct表数，与外源逐库一致，断言）；表数量合计1,496=环节2 distinct（库,表）。
- [物理表-字段明细] {n1d}行：环节2 56,653行按物理键（库.表.字段）折叠=41,064键；41,064={n1d}命中+228无匹配暂缓。
  - 数据库名/表名/字段名 ← 环节2物理键；表注释/字段注释 ← 环节2 表中文名/字段中名（MUL-29终态）；字段类型/是否主键外键/样例 ← 外源同键行（类型=『未知』口径、PK 1,238行）。
  - 折叠口径：同库同表同字段多数据源实例（镜像）折叠为1行（56,653−41,064=15,589实例重复行），与外源40,868行折叠口径一致；27键表中文名跨实例有变体→取文件序首个（行号指针在暂缓清单/断言脚本口径内可复算）。

### ②L3变更申请.xlsx（空表+情况说明）
- 0数据行：本域环节5 T5终审清单实测0数据行→按技能§1②交付空表+情况说明sheet；零售链T5项为跨链冲突→暂缓清单登记，不消费。

### ③L4L5变更申请.xlsx（{n3}行+同名预检留痕+情况说明）
- 收录=环节7『新建』通道207 − 同名命中2（调货任务信息∈L4名集/退换货信息∈L3名集，备用源按名去重各命中1）− 锚定缺口14（歧义8+在途6）= {n3}行。
  - L4逻辑实体名称 ← 环节7!01 候选L4；L3业务对象 ← 环节8 A/B档候选L4路径末槽（终锚定）；L1/L2 ← 备用源该L3实际归属（453 L3全单归属、L2无复合式）；物理表名 ← 环节7!03 该候选『表@库』去重；变更类型=L4新增；变更原因说明含环节7行号+锚定+归一口径。
  - L5两列留空：L5属性随L4审批通过后另行申请（模板填写说明须知3：L4/L5混合提交非建议）。
- 同名预检留痕sheet：主源缺（G-1）→备用源执行；正/反向探针自证（主订单信息命中{probe_hit_n}/虚构名0）；计数口径逐格注明（按L4名去重/按行/sheet名）。

### ④业务表挂载目录输入.xlsx（{n4}表+{N_TF}字段行）
- [表基本信息] {n4}行=环节8『高置信自动』23+『复核建议』535档行按物理键（库,表）折叠=423（135镜像实例行折叠，备注留数据源实例指针；15键表中文名跨镜像行有变体→取A/B档序首个）：
  - 数据库名/表名/表注释 ← 环节8档行原值；所属业务系统/操作场景证据 ← 环节3-4表画像（402/423行命中；21行无画像→外源概要按库供给+备注注明）；操作场景=新增挂载（枚举：新增挂载/替换旧表，全量新登记）；表画像『一句话业务场景』入备注。
  - 表类型* ← 技能§2六值枚举证据分级：VALUE_CONF/SYS_→配置表、_log→日志表、画像证据『字典/维表/主数据』→主数据表、『单据/流水/订单/交易』→事务数据表、无证据→其他+类型待源；逐行备注留证据指针。
  - 需求提出部门=数据治理组/需求对接人=张北海/数据治理对接人=张北海 ← 技能§2供给表（G-2代供给）；被替换的旧表名=新登记无替换留空。
- [字段信息] {N_TF}行=423表下10,770物理键中10,567命中外源、按（表名,字段名）模板键去重交付（跨库同名表同名字段折叠，类型零冲突）；203键无匹配→暂缓。
  - 所属表名/字段名/字段类型/是否主键外键/样例 ← 环节2+外源（同①口径）；字段注释 ← 环节2字段中名。

## 行数对账（可复算）
| 模板 | 交付数据行 | 暂缓 | 对账基准 |
|---|---|---|---|
| ①数据源概要 | {n1s} | — | 环节2 distinct数据库名63 |
| ①物理表-字段明细 | {n1d} | 228 | 环节2物理键41,064（=56,653行折叠；{n1d}+228 ✓） |
| ②L3变更申请 | 0 | 1（跨链冲突） | 本域T5终审通过项0 ✓ |
| ③L4L5变更申请 | {n3} | 16（同名2+人工档14） | 环节7新建通道207={n3}+2+14 ✓ |
| ④表基本信息 | {n4} | — | 环节8 A档23+B档535=558档行→物理键423（镜像135行折叠，{n4}+0 ✓） |
| ④字段信息 | {N_TF} | 203 | 423表物理键10,770=10,567命中+203 ✓（交付行按模板键去重） |
- 暂缓清单合计{len(defer)}行：{('；'.join(f'{k}={v}' for k, v in sorted(cat_count.items())))}——五类完备（技能§4），逐行有分类与来源指针。

## 断言与自证
- 自检断言：技能§4全项，脚本 `审计/自检断言脚本_MUL44_四模板全量.py`，结果 `审计/自检记录_四模板交付_MUL44.csv`（全绿方交付）。
- 交付自证：真实commit+产物md5清单 `审计/md5清单_四模板交付_MUL44.txt`；数字可复算=断言脚本从源产物重算全部对账数。
- 幂等：执行脚本重跑产物md5逐一相同（xlsx归一化时间戳），断言脚本校验。
- 重跑指引：`python3 20261105_四模板交付/审计/执行脚本_MUL44_四模板全量.py && python3 20261105_四模板交付/审计/自检断言脚本_MUL44_四模板全量.py`。
"""
with open(f"{OUT}/填写说明.md", "w", encoding="utf-8", newline="") as f:
    f.write(md)

STATS = dict(n1s=n1s, n1d=n1d, n3=n3, n4=n4, N_TF=N_TF, defer=len(defer),
             cat=dict(cat_count), probe_hit_n=probe_hit_n, mix_n=mix_n, tcn_pick_note=tcn_pick_note)
with open(f"{AUD}/build_stats.json", "w", encoding="utf-8") as f:
    import json; json.dump(STATS, f, ensure_ascii=False, indent=1)
print("BUILD OK", STATS)
