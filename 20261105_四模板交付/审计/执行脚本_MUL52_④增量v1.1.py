# -*- coding: utf-8 -*-
"""MUL-52 四模板④增量版v1.1 执行脚本（吸收MUL-49依据升级+MUL-51非业务翻转）
产物：20261105_四模板交付/产物/{④业务表挂载目录输入_增量v1.1.xlsx, 暂缓清单_增量v1.1.csv, 填写说明_增量v1.1.md(独立落笔)}
      20261105_四模板交付/审计/{对账行数_四模板增量v1.1_MUL52.csv, md5清单_四模板增量v1.1_MUL52.txt}
基线：输入基线=fabde87（环节8终态+环节2+无基线画像+外源，全部git blob钉死）；v1.0四模板基线=7d731eb；
      v1.0④构建源环节8=45502e3（用于识别MUL-49升级行）。
纪律：只填模板不写库（导入由南山手动执行）；每个值可溯源；无源转暂缓禁止推断；跨链结论回源核对后引用；幂等（xlsx归一化+PYTHONHASHSEED无关）。
重跑：python3 20261105_四模板交付/审计/执行脚本_MUL52_④增量v1.1.py
"""
import csv, io, os, re, shutil, subprocess, zipfile, hashlib
from collections import Counter, defaultdict
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = f"{REPO}/20261105_数据目录挂载任务"
PDIR = f"{REPO}/20261105_四模板交付"
OUT = f"{PDIR}/产物"
INP = f"{PDIR}/输入"
AUD = f"{PDIR}/审计"
BL_CUR = "fabde87"    # 输入基线（P1）：环节8终态（含MUL-49升级70c5485+MUL-51翻转b880ba4，QC=cbe263c/fabde87）
BL_V10 = "7d731eb"    # v1.0四模板交付终态（MUL-44 QC复检PASS）
BL_SRC = "45502e3"    # v1.0④构建时的环节8（升级行识别基准）
RUN_TAG = "template-formatter MUL-52"
FIXED_TS = "2026-11-06T00:00:00Z"

P_H8 = "20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
P_H2 = "20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv"
P_NBP = "20261105_无基线外表扩范围画像/产物/环节3-4_表画像_无基线外表扩范围.csv"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
P_TPL = "20261105_四模板交付/输入/业务表挂载目录输入模版.xlsx"
P_V10_4 = "20261105_四模板交付/产物/④业务表挂载目录输入.xlsx"
P_V10_DF = "20261105_四模板交付/产物/暂缓清单.csv"
OUT_XLSX = f"{OUT}/④业务表挂载目录输入_增量v1.1.xlsx"
OUT_DEFER = f"{OUT}/暂缓清单_增量v1.1.csv"
OUT_MD5 = f"{AUD}/md5清单_四模板增量v1.1_MUL52.txt"
OUT_CNT = f"{AUD}/对账行数_四模板增量v1.1_MUL52.csv"

def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True, check=True).stdout.strip()

def blob(relpath, ref=BL_CUR):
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

# ============================================================
# 0. 基线校验（P1）
# ============================================================
# 输入基线钉死于 fabde87 blob（下述全部 src 读取面）；HEAD 允许=基线或其后的交付commit，
# 但输入面在 基线..HEAD 必须 git 对象层零漂移（技能§4零漂移条款；防并行链落账使钉死基线失实）。
_drift = git("diff", "--name-only", BL_CUR, "HEAD", "--",
             "20261105_数据目录挂载任务/产物/", "20261105_无基线外表扩范围画像/产物/",
             "04_知识/", "20261105_四模板交付/输入/")
if _drift: die(f"输入面 {BL_CUR}..HEAD 漂移: {_drift}")
# ④v1.0 在 v1.0终态..输入基线 区间零改动（本构建以输入基线blob为读取面）
if subprocess.run(["git", "-C", REPO, "diff", "--quiet", BL_V10, BL_CUR, "--", P_V10_4, P_V10_DF]).returncode != 0:
    die(f"④v1.0/暂缓清单 {BL_V10}..{BL_CUR} 存在改动，读取面口径失实")

# ============================================================
# 1. 载入链路产物（全部取自输入基线commit blob）
# ============================================================
# 环节8@fabde87：四档
wb = openpyxl.load_workbook(io.BytesIO(blob(P_H8)), read_only=True)
sheets8 = {sh: list(wb[sh].iter_rows(min_row=2, values_only=True)) for sh in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]}
hdr8 = {sh: [s(c) for c in next(wb[sh].iter_rows(min_row=1, max_row=1, values_only=True))] for sh in sheets8}
wb.close()
if [len(sheets8[x]) for x in ["高置信自动", "复核建议", "人工裁决", "非业务排除"]] != [23, 535, 1029, 371]:
    die("环节8四档规模异常（期望23/535/1029/371）")

# 环节8@45502e3（v1.0④构建源）：识别升级前C行
wb = openpyxl.load_workbook(io.BytesIO(blob(P_H8, BL_SRC)), read_only=True)
rj_src = list(wb["人工裁决"].iter_rows(min_row=2, values_only=True))
x_src = list(wb["非业务排除"].iter_rows(min_row=2, values_only=True))
wb.close()
if len(rj_src) != 1126 or len(x_src) != 274:
    die(f"45502e3 人工裁决/排除规模异常 {len(rj_src)}/{len(x_src)}")

# v1.0④（423键）+ 暂缓清单
wb = openpyxl.load_workbook(io.BytesIO(blob(P_V10_4)), read_only=True)
v10_hdr = [s(c) for c in next(wb["表基本信息"].iter_rows(min_row=1, max_row=1, values_only=True))]
v10_rows = [r for r in wb["表基本信息"].iter_rows(min_row=2, values_only=True) if s(r[2])]
v10_keys = {(s(r[2]), s(r[3])) for r in v10_rows}
v10_tabnames = {s(r[3]) for r in v10_rows}
v10_tf = {(s(r[0]), s(r[1])): r for r in wb["字段信息"].iter_rows(min_row=2, values_only=True) if s(r[0])}
wb.close()
if len(v10_rows) != 423 or len(v10_keys) != 423 or len(v10_tf) != 10341:
    die(f"v1.0④规模异常 {len(v10_rows)}/{len(v10_keys)}/{len(v10_tf)}")
v10_defer = [r for r in list(csv.reader(io.StringIO(blob(P_V10_DF).decode("utf-8-sig"))))[1:] if r]

# 无基线画像@fabde87（跨链证据：回源核对后引用）
prof = {}
rd = csv.reader(io.StringIO(blob(P_NBP).decode("utf-8-sig")))
next(rd)
for i, r in enumerate(rd, 2):
    if r: prof[(s(r[8]), s(r[0]))] = {"lineno": i, "sys": s(r[2]), "purpose": s(r[5]), "scene": s(r[6]), "grade": s(r[10]), "nobiz": s(r[7])}
if len(prof) != 898: die(f"无基线画像行数 {len(prof)} ≠ 898")

# 环节2@fabde87（字段/字段注释源）
hj2 = []
for t in csv_records(blob(P_H2).decode("utf-8-sig"))[1:]:
    r = next(csv.reader(io.StringIO(t)))
    if r: hj2.append(r)
if len(hj2) != 56653: die(f"环节2行数 {len(hj2)} ≠ 56653")
keys2 = {}
tables2 = defaultdict(set)
for lineno, r in enumerate(hj2, 2):
    d, t, f = s(r[7]), s(r[0]), s(r[2])
    k = (d, t, f)
    if k not in keys2: keys2[k] = {"lineno": lineno, "fcn": s(r[4])}
    tables2[(d, t)].add(f)

# 外源@fabde87（字段类型/主键/样例源；键口径逐字同v1.0：str(cell).strip()，None→'None'——
# 外源存在字段名None的源数据残行，v1.0口径下与环节2空字段名行不可键级匹配→暂缓，本构建不另行归一）
wb = openpyxl.load_workbook(io.BytesIO(blob(P_EXT)), read_only=True)
ext_det = {}
for r in wb["物理表-字段明细"].iter_rows(min_row=2, values_only=True):
    if r and r[0]: ext_det[(str(r[0]).strip(), str(r[1]).strip(), str(r[3]).strip())] = r
wb.close()
if len(ext_det) != 40868: die(f"外源明细 {len(ext_det)} ≠ 40868")

# ============================================================
# 2. 增量口径：MUL-49升级存续行（独立于议题叙述，从产物面重算）
# ============================================================
c0 = {(s(r[0]), s(r[1]), s(r[3])) for r in rj_src if str(r[12]).startswith("C")}
ab0 = {(s(r[0]), s(r[1]), s(r[3])) for r in rj_src if str(r[12]).startswith(("A", "B"))}
if len(ab0) != 65 or len(c0) != 1061: die(f"45502e3 人工裁决AB/C {len(ab0)}/{len(c0)} ≠ 65/1061")

cur_ab = [(i, r) for i, r in enumerate(sheets8["人工裁决"], 2)
          if r and r[0] and str(r[12]).startswith(("A", "B"))]
inc_rows = [(i, r) for i, r in cur_ab if (s(r[0]), s(r[1]), s(r[3])) in c0]          # 升级存续行
kept_old = [(i, r) for i, r in cur_ab if (s(r[0]), s(r[1]), s(r[3])) in ab0]          # v1.0前已AB（不在本轮口径）
if len(cur_ab) != len(inc_rows) + len(kept_old) or len(kept_old) != 65:
    die(f"人工裁决AB分解异常 {len(cur_ab)}={len(inc_rows)}+{len(kept_old)}")
if len(inc_rows) != 24: die(f"升级存续行 {len(inc_rows)} ≠ 24（=MUL-49升级121−MUL-51翻转97）")

inc_keys = sorted({(s(r[0]), s(r[1])) for _, r in inc_rows})
if len(inc_keys) != 21: die(f"增量键 {len(inc_keys)} ≠ 21（=升级104键−翻转83键）")

# 对账面：升级键104 − 翻转键83 = 21（从产物面独立重算）
upg_keys = {(s(r[0]), s(r[1])) for _, r in inc_rows} | {(s(r[0]), s(r[1])) for r in sheets8["非业务排除"] if r and r[0] and (s(r[0]), s(r[1]), s(r[3])) in c0}
x_keys_cur = {(s(r[0]), s(r[1])) for r in sheets8["非业务排除"] if r and r[0]}
flip_keys = {(s(r[0]), s(r[1])) for r in sheets8["非业务排除"] if r and r[0] and (s(r[0]), s(r[1]), s(r[3])) in c0}
if len(upg_keys) != 104 or len(flip_keys) != 83 or len(upg_keys - flip_keys) != 21 or (upg_keys - flip_keys) != set(inc_keys):
    die(f"升级/翻转对账异常 {len(upg_keys)}/{len(flip_keys)}")

# 键级预检（口径：键=(数据库名,表名)去重；行=sheet数据行；比对面见明细）
gz_fk = {(s(r[0]), s(r[1])) for sh in ["高置信自动", "复核建议"] for r in sheets8[sh] if r and r[0]}
if gz_fk != v10_keys: die("高置信+复核键集 ≠ v1.0④423键（『仅新增行』前提失实）")
if set(inc_keys) & v10_keys: die("增量键 ∩ v1.0④423 ≠ 0")
if set(inc_keys) & x_keys_cur: die("增量键 ∩ 当前非业务排除263键 ≠ 0")
x_keys_src = {(s(r[0]), s(r[1])) for r in x_src if r and r[0]}
if set(inc_keys) & x_keys_src: die("增量键 ∩ v1.0期排除274键 ≠ 0")
inc_tabnames = {t for _, t in inc_keys}
if inc_tabnames & v10_tabnames: die("增量表名 ∩ v1.0④表名 ≠ 0")

# 回源核对（跨链引用前提）：无基线画像@fabde87 21/21 依据分级=B 且 非业务=否
for k in inc_keys:
    p = prof.get(k)
    if not p: die(f"回源失败：无基线画像无行 {k}")
    if p["grade"] != "B" or p["nobiz"] != "否": die(f"回源不符：{k} 分级={p['grade']} 非业务={p['nobiz']}")

# 升级行建议/档位一致性
DOM = re.compile(r"^建议挂接至库建议L1「(.+?)」域（L4 待终审在该域内选定）$")
for i, r in inc_rows:
    if s(r[12]) != "B 弱据": die(f"行{i} 建议依据={s(r[12])} ≠ B 弱据")
    if not DOM.match(s(r[11])): die(f"行{i} 建议域正则不匹配：{s(r[11])}")

# ============================================================
# 3. ④增量构建
# ============================================================
shutil.copy(f"{INP}/业务表挂载目录输入模版.xlsx", OUT_XLSX)
wb4 = openpyxl.load_workbook(OUT_XLSX)
wb4.properties.creator = RUN_TAG; wb4.properties.lastModifiedBy = RUN_TAG
ws = wb4["表基本信息"]
if [s(c) for c in next(ws.iter_rows(min_row=1, max_row=1, values_only=True))] != v10_hdr:
    die("④增量表头 ≠ v1.0④表头（模板原件12列逐字）")
if ws.max_row > 1: ws.delete_rows(2, ws.max_row - 1)

def table_type(tname, pk):
    tn = tname.upper()
    if "VALUE_CONF" in tn or tn.startswith("SYS_"):
        return "配置表", "表名模式VALUE_CONF/SYS_前缀（技能§2分级）"
    if re.search(r"_?LOG$", tn) or "_LOG_" in tn:
        return "日志表", "表名模式_log/Log结尾（技能§2分级）"
    p = pk["purpose"] + "；" + pk["scene"]
    for kw in ("字典", "维表", "主数据"):
        if kw in p: return "主数据表", f"画像证据『{kw}』：{pk['purpose'][:40]}（环节3-4_表画像_无基线外表扩范围.csv:行{pk['lineno']}）"
    for kw in ("单据", "流水", "订单", "交易"):
        if kw in p: return "事务数据表", f"画像证据『{kw}』：{pk['purpose'][:40]}（环节3-4_表画像_无基线外表扩范围.csv:行{pk['lineno']}）"
    return "其他", f"画像无分类证据词（环节3-4_表画像_无基线外表扩范围.csv:行{pk['lineno']}）→类型待源"

rows_by_key = defaultdict(list)
for i, r in inc_rows: rows_by_key[(s(r[0]), s(r[1]))].append((i, r))
n4 = 0; tcn_variants = []
type_dist = Counter()
for i, k in enumerate(inc_keys, 1):
    rk = rows_by_key[k]
    d, t = k
    pk = prof[k]
    tcn_vals = [s(r[4]) for _, r in rk if s(r[4])]
    tcn = tcn_vals[0] if tcn_vals else ""
    if len(set(tcn_vals)) > 1: tcn_variants.append(k)
    ty, ty_ev = table_type(t, pk)
    type_dist[ty] += 1
    l4info = "；".join(f"人工裁决:行{ri}→库建议L1「{DOM.match(s(r[11])).group(1)}」域（L4待终审在该域内选定）" for ri, r in rk[:2])
    srcs = "、".join(sorted({s(r[3]) for _, r in rk if s(r[3])}))
    mirror = f"；共{len(rk)}实例行（镜像折叠，数据源：{srcs}）" if len(rk) > 2 else ""
    scene = pk["scene"]
    note = (f"挂接定位=环节8 {l4info}{mirror}；"
            f"升级=MUL-49 C→B依据升级（commit 70c5485·QC cbe263c）存续于MUL-51非业务翻转（commit b880ba4·QC fabde87，翻转83键不含本键）；"
            f"画像=依据分级B·非业务=否（环节3-4_表画像_无基线外表扩范围.csv:行{pk['lineno']}，fabde87回源核对）；"
            f"表类型证据={ty_ev}；业务场景={scene[:40]}{'…' if len(scene) > 40 else ''}（环节3-4_表画像_无基线外表扩范围.csv:行{pk['lineno']}）；"
            f"常量供给=技能§2（张北海/数据治理组）；被替换旧表名=新登记无替换留空")
    ws.append([i, pk["sys"], d, t, tcn, ty, "新增挂载", "", "数据治理组", "张北海", "张北海", note])
    n4 += 1
if n4 != 21: die(f"④增量表行 {n4} ≠ 21")

ws2 = wb4["字段信息"]
if ws2.max_row > 1: ws2.delete_rows(2, ws2.max_row - 1)
defer4 = []; tf_rows = {}
for k in inc_keys:
    for f in sorted(tables2.get(k, ())):
        kk = (k[0], k[1], f)
        if kk not in ext_det:
            defer4.append(kk); continue
        e = ext_det[kk]; v = keys2[kk]
        tkey = (k[1], f)
        if tkey in tf_rows: die(f"(表名,字段名)重复 {tkey}")
        if tkey in v10_tf: die(f"(表名,字段名)已交付于v1.0 {tkey}")
        tf_rows[tkey] = [k[1], f, s(e[4]), v["fcn"], s(e[6]), s(e[7])]
for row in sorted(tf_rows.values()):
    ws2.append(row)
if len(defer4) != 1 or len(tf_rows) != 272: die(f"④增量字段 {len(tf_rows)} 暂缓 {len(defer4)} ≠ 272/1")
N_TF = len(tf_rows)
wb4.save(OUT_XLSX)
normalize_xlsx(OUT_XLSX)

# ============================================================
# 4. 暂缓清单_增量v1.1（增量口径；其余沿用v1.0在册暂缓清单）
# ============================================================
kk = defer4[0]
with open(OUT_DEFER, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    w.writerow([1, "④业务表挂载目录输入", "字段信息",
                f"{kk[0]}.{kk[1]}.{kk[2] if kk[2] else '（字段名为空）'}", "无类型外源",
                "字段类型外源《盘点输入_标准化模板_20261103.xlsx》键级无匹配，且该行字段英文名为空（无法满足模板『字段名必填且与物理列名完全一致』）→按技能§2整行转暂缓、禁止推断；其余字段13行已交付",
                f"20261105_数据目录挂载任务/产物/环节2_注释补全_数据目录挂载.csv:行{keys2[kk]['lineno']}"])

# v1.0暂缓转出对账：21键在v1.0暂缓清单的人工档条目应恰=24（与增量行一一对应）
inc_objs = {f"{d}.{t}" for d, t in inc_keys}
v10_hit = [r for r in v10_defer if r[3] in inc_objs]
if len(v10_hit) != 24 or Counter(r[4] for r in v10_hit) != Counter({"人工档": 24}):
    die(f"v1.0暂缓清单21键条目 {len(v10_hit)} ≠ 24人工档")

# ============================================================
# 5. 对账行数 + md5清单
# ============================================================
with open(OUT_CNT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["对账项", "数值", "口径（独立复算方式）"])
    rows = [
        ("环节8四档@fabde87", "23/535/1029/371=1958", "按sheet数据行计（行1=表头），高置信自动/复核建议/人工裁决/非业务排除"),
        ("高置信+复核物理键", "423（与v1.0④表基本信息键集全等，仅新增行前提）", "键=(数据库名,表名)去重；比对=v1.0④@7d731eb"),
        ("v1.0源环节8@45502e3人工裁决AB/C", "65行(53键)/1061行", "按行计；AB=建议依据A/B前缀，C=C前缀"),
        ("MUL-49升级", "121行/104键", "行=人工裁决AB@fabde87 ∧ C@45502e3（按(库名,表名,数据源名称)三元组匹配）；键=(库名,表名)去重；commit 70c5485"),
        ("MUL-51翻转", "97行/83键", "行=非业务排除@fabde87 ∧ C@45502e3；键同上去重；commit b880ba4"),
        ("升级存续（本轮增量源）", "24行/21键", "行=121−97；键=104−83；行→键折叠3键×2镜像（ias.bs_pro_keyword_seg_rel/promotion_db.tbl_cms_seo_category/Honghu.Ck_Kuc_Area）"),
        ("④增量表基本信息", "21行", f"21键按(数据库名,表名)字典序；全部建议依据=B 弱据（按行计24/24）"),
        ("④增量字段信息", f"{N_TF}行", "增量21键物理字段273（环节2按(库,表,字段)去重计）−暂缓1；模板键(表名,字段名)零折叠零跨批重叠（∩v1.0字段信息10,341=0）"),
        ("暂缓清单_增量v1.1", "1行", "无类型外源类；对象=ias.bs_pro_keyword_seg_rel空字段名行"),
        ("v1.0暂缓转出", "24条目", "v1.0暂缓清单@7d731eb中对象∈21键的人工档条目（按对象字符串精确匹配计），与本轮24增量行一一对应"),
        ("键级预检", "全0交集", "增量21键 ∩ v1.0④423键=0；∩非业务排除@fabde87 263键=0；∩@45502e3 274键=0；增量表名∩v1.0④411表名=0（均按键/名去重）"),
        ("回源核对", "21/21", "无基线画像@fabde87（MUL-39链QC PASS cb24c9d终态）依据分级=B且非业务=否，逐键行号在册"),
        ("①②③源零漂移", "7d731eb..fabde87 diff全空", "环节2/环节5/T5/环节7/挂载域表画像/04_知识/输入/ 逐路径 git diff --name-only 实测（git对象层）"),
        ("表类型分布", f"{dict(type_dist)}", "六值枚举内（技能§2证据分级；逐行备注留指针）"),
        ("表注释变体键", f"{len(tcn_variants)}", "键内镜像行表中文名不一致→取环节8人工裁决序首个（v1.0同法）：ias.bs_pro_keyword_seg_rel（（无中文注释）/商品和热搜词分词关系表）"),
    ]
    for r in rows: w.writerow(r)

with open(OUT_MD5, "w", encoding="utf-8") as f:
    f.write(f"MUL-52 四模板④增量v1.1产物md5清单（输入基线={BL_CUR}；v1.0基线={BL_V10}；产物文件字节=commit树内字节，独立复算：git show <commit>:<path> 比对；v1.0六产物零改动）\n")
    for p in [OUT_XLSX, OUT_DEFER, f"{OUT}/填写说明_增量v1.1.md"]:
        if os.path.exists(p):
            f.write(f"{md5(p)}  {os.path.relpath(p, REPO)}\n")

print(f"OK ④增量表基本信息={n4} 字段信息={N_TF} 暂缓={len(defer4)} 表类型={dict(type_dist)} 变体={len(tcn_variants)}")
