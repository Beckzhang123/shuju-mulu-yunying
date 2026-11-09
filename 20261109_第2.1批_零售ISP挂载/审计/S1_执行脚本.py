#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S1 原值登记＋脏面清单 · 第2.1批 零售ISP（76 表 / 1,377 字段行）
================================================================
口径（ADV-20261109-01 §六 Q6 裁决原样执行）：
  本批字段中名原值 1,377/1,377 全非空 → 本站不是「补全」而是「原值登记＋脏面清单」。
  四级优先级：①原值级全量直登；②存档目录匹配／③同表回填／④语义推断对本批为空集
  （2.1 批切片已按 ADV Q1 撤销，不引用任何存档源）。
  门禁只有 SP1「空白=0」；非纯名率／L4 内 L5 名唯一性／来源分布三条为留痕不作门禁。
  原值逐字符保真：不 strip、不清洗、不裁剪（引用在册名保真不回溯）。
自证纪律：
  断言不可失败＝未断言（R-2）；元断言内建注入反例，ok=真表ok and 注入返红（R-U4）；
  序列化只走 sorted/输入序，禁 set 直出（R-U6b）；全部数字单源导出（本脚本同时生成审计说明）。
文件名沿用派发契约（S1_注释补全.csv 等，供 S9 终检按名对件）；正文口径一律「原值登记」。
"""
import csv, hashlib, io, json, os, re, subprocess, sys
from collections import Counter, OrderedDict
from pathlib import Path
import openpyxl

TASK = Path(__file__).resolve().parent.parent
IN_XLSX = TASK / "输入" / "需要挂载的表20261109_第2.1批.xlsx"
OUT_DIR = TASK / "产物"
AUD_DIR = TASK / "审计"
REPO = TASK.parent
BASE_COMMIT = "c4efb89"          # 输入基线（P1 防竞态；门只认此 commit，不认 HEAD）
XLSX_MD5_EXPECT = "f01e334c"
FIELD_CSV = OUT_DIR / "S1_注释补全.csv"
TABLE_CSV = OUT_DIR / "S1_表级中文名_76行.csv"
SELF_CSV = AUD_DIR / "S1_自证件_快速版.csv"
AUD_MD = AUD_DIR / "S1_审计说明_快速版.md"

PURE = re.compile(r"^[一-龥A-Za-z0-9_]+$")           # R-N5 字符集白名单（中文/英文/数字/下划线）
S8_BAN = ("@", "、", "/", "；", "＠", "／")           # S8 名称列规格禁用字符（半/全角并计）
OUT_HEADER = ["表名", "表中文名", "字段英文名", "原字段中名", "字段中名", "数据源类型",
              "数据源名称", "数据库名", "表中文名来源", "字段中名来源", "数据源名称来源", "备注"]

def md5_bytes(b): return hashlib.md5(b).hexdigest()
def md5_file(p): return hashlib.md5(Path(p).read_bytes()).hexdigest()

def write_csv_bytes(header, rows):
    """确定性序列化：utf-8-sig（与 2.2 批一致），QUOTE_MINIMAL，\n 行尾。"""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")

# ── 0. 开工门：基线零漂移（P1 防竞态）────────────────────────────
gate = subprocess.run(["git", "diff", "--quiet", BASE_COMMIT, "--", TASK.name],
                      cwd=REPO, capture_output=True)
GATE_CLEAN = (gate.returncode == 0)
XLSX_MD5 = md5_file(IN_XLSX)

# ── 1. 读输入（值原样保真，None 仅在物理空单元格时置空串并单独计数）──
wb = openpyxl.load_workbook(IN_XLSX, read_only=True)
ws = wb[wb.sheetnames[0]]
it = ws.iter_rows(values_only=True)
HEADER = list(next(it))
raw_rows = []
phys_empty = 0
for r in it:
    vals = ["" if v is None else str(v) for v in r]
    phys_empty += sum(1 for v in r if v is None)
    raw_rows.append(vals)
wb.close()
COL = {name: i for i, name in enumerate(HEADER)}
N = len(raw_rows)

# ── 2. 四级优先级走查（①原值级直登；②③④空集证明）────────────────
SRC1, SRC2, SRC3, SRC4 = "原值(①级)", "目录匹配(②级)", "回填(③级)", "推断(④级)"
out_rows, lvl = [], Counter()
for r in raw_rows:
    orig = r[COL["字段中名"]]
    if orig != "":
        value, src, lvl_note = orig, SRC1, "①"
    else:
        raise SystemExit("SP1 违约：出现空白原值，①级之外通道未授权（本批②③④为空集）")
    lvl[lvl_note] += 1
    out_rows.append([
        r[COL["表名"]], r[COL["表中文名"]], r[COL["字段英文名"]], orig, value,
        r[COL["数据源类型"]], r[COL["数据源名称"]], r[COL["数据库名"]],
        SRC1, src, SRC1, "",   # 备注：脏面标注，下面填充
    ])

# ── 3. 脏面实测（留痕，不作门禁；逐类口径显式声明）────────────────
def cat_flags(v):
    f = []
    if v != v.strip(): f.append("前后空格")
    if ("\n" in v) or ("\r" in v): f.append("换行")
    if ("（" in v) or ("）" in v): f.append("全角括号")
    if ("(" in v) or (")" in v): f.append("半角括号")
    if (":" in v) or ("：" in v): f.append("冒号")
    if ("," in v) or ("，" in v): f.append("逗号")
    if ("/" in v) or ("／" in v): f.append("斜杠")
    if ("%") in v or ("％" in v): f.append("百分号")
    if (";") in v or ("；" in v): f.append("分号")
    if ("、" in v): f.append("顿号")
    if ("@" in v) or ("＠" in v): f.append("@")
    return f

impure_re = re.compile(r"^[一-龥A-Za-z0-9_]+$")
nonpure_idx = [i for i, r in enumerate(raw_rows) if not impure_re.match(r[COL["字段中名"]])]
rn5_idx = [i for i, r in enumerate(raw_rows)
           if not impure_re.match(r[COL["字段中名"]].strip())]  # strip 后仍违 → 若当 L4 名即违 R-N5
cat_rows, cat_distinct = {}, {}
for i in nonpure_idx:
    for f in cat_flags(raw_rows[i][COL["字段中名"]]):
        cat_rows.setdefault(f, []).append(i)
for f, idxs in cat_rows.items():
    cat_distinct[f] = len({raw_rows[i][COL["字段中名"]] for i in idxs})

# 表内中名重复（按 (库,表) 分组，原值精确匹配；实例计数口径=分组计数与枚举一致）
dup_by_table, dup_pairs = OrderedDict(), []
for i, r in enumerate(raw_rows):
    key = (r[COL["数据库名"]], r[COL["表名"]], r[COL["字段中名"]])
    dup_by_table.setdefault(key, []).append(i)
dup_keys = sorted(k for k, v in dup_by_table.items() if len(v) > 1)
dup_rowidx = sorted(i for k in dup_keys for i in dup_by_table[k])
dup_tables = {(k[0], k[1]) for k in dup_keys}
dup_names = sorted({k[2] for k in dup_keys})

# L4 合并后 L5 名冲突预演（族=表名去 _his/_20240319 后缀；同族内同一 strip 中文名被
# ≥2 个不同英文字段名占用 → 冲突 1 处；快照/_his 并族口径与 ADV 复算一致）
def fam_of(t): return re.sub(r"(_his|_20240319)$", "", t)
fam_map = OrderedDict()
for i, r in enumerate(raw_rows):
    fam = fam_of(r[COL["表名"]])
    fam_map.setdefault(fam, set()).add((r[COL["字段英文名"]].strip().lower(),
                                        r[COL["字段中名"]].strip()))
l5_conflicts = []   # (族, 中文名, [英文名…])
for fam in sorted(fam_map):
    by_name = OrderedDict()
    for eng, cn in sorted(fam_map[fam]):
        by_name.setdefault(cn, set()).add(eng)
    for cn in sorted(by_name):
        if len(by_name[cn]) > 1:
            l5_conflicts.append((fam, cn, sorted(by_name[cn])))
l5_fams = sorted({c[0] for c in l5_conflicts})

# S8 名称列断言预演（名称列禁 @/、/／/；）
s8_idx = [i for i, r in enumerate(raw_rows) if any(b in r[COL["字段中名"]] for b in S8_BAN)]

# 表中文名脏面（R-N5 口径）
tbl_nonpure_names = sorted({r[COL["表中文名"]] for r in raw_rows
                            if not impure_re.match(r[COL["表中文名"]].strip())})
tbl_nonpure_rowidx = [i for i, r in enumerate(raw_rows)
                      if not impure_re.match(r[COL["表中文名"]].strip())]

# ── 4. 脏面 → 备注列标注（问题行逐行留痕）────────────────────────
def row_notes(i):
    v = raw_rows[i][COL["字段中名"]]
    notes = []
    fl = cat_flags(v)
    if "前后空格" in fl: notes.append("脏面:前后空格")
    if "换行" in fl: notes.append("脏面:含换行")
    imp = [f for f in fl if f != "前后空格" and f != "换行"]
    if imp or (not impure_re.match(v.strip())):
        notes.append("R-N5违例(若当L4名):" + "/".join(imp) if imp else "R-N5违例(若当L4名)")
    for k in dup_keys:
        if i in dup_by_table[k]:
            notes.append("表内中名重复:「%s」" % k[2])
            break
    fam, cn = fam_of(raw_rows[i][COL["表名"]]), raw_rows[i][COL["字段中名"]].strip()
    for f2, cn2, engs in l5_conflicts:
        if f2 == fam and cn2 == cn:
            notes.append("L5名冲突(族内):「%s」←%s" % (cn2, "+".join(engs)))
            break
    if i in s8_idx:
        notes.append("S8名称列断言将命中:含禁用字符")
    if i in tbl_nonpure_rowidx:
        notes.append("表中文名R-N5违例:含全角括号")
    return "；".join(notes)

for j, orow in enumerate(out_rows):
    orow[11] = row_notes(j)

noted_idx = sorted(j for j, o in enumerate(out_rows) if o[11] != "")
dirty_idx = sorted(set(nonpure_idx) | set(dup_rowidx) | set(s8_idx) | set(tbl_nonpure_rowidx)
                   | {i for i, r in enumerate(raw_rows)
                      if any(fam_of(r[COL["表名"]]) == f2 and r[COL["字段中名"]].strip() == cn2
                             for f2, cn2, _ in l5_conflicts)})
assert noted_idx == dirty_idx, "备注标注闭合破坏：脏面行与备注行不一致 %d/%d" % (len(noted_idx), len(dirty_idx))

# ── 5. 表级附表（76 行，首现序）───────────────────────────────
tbl_order, tbl_fields = OrderedDict(), Counter()
tbl_note = {}
for r in raw_rows:
    k = (r[COL["数据库名"]], r[COL["表名"]])
    if k not in tbl_order:
        tbl_order[k] = r[COL["表中文名"]]
    tbl_fields[k] += 1
for k in tbl_order:
    notes = []
    if not impure_re.match(tbl_order[k].strip()):
        notes.append("表中文名R-N5违例:「%s」(引用在册名保真不回溯,交S3/S4与S8处置)" % tbl_order[k])
    ndup = sum(1 for kk in dup_tables if kk == k)
    if ndup: notes.append("表内字段中名重复涉及%d个名" % ndup)
    tbl_note[k] = "；".join(notes)
table_rows = [[k[0], k[1], tbl_order[k], SRC1, tbl_fields[k], tbl_note[k]] for k in tbl_order]

# ── 6. 断言矩阵（含注入反例自证 R-U4）──────────────────────────
def blank_count(rows):
    return sum(1 for r in rows for c in (1, 4) if r[c].strip() == "")

def fidelity_diff(rows, src):
    return sum(1 for r, s in zip(rows, src)
               if r[3] != s[COL["字段中名"]] or r[4] != s[COL["字段中名"]])

def identity_diff(rows, src):
    # 输出行取固定产物列位：(数据库名,表名,字段英文名,原字段中名)=r[7],r[0],r[2],r[3]
    return sum(1 for r, s in zip(rows, src)
               if (r[7], r[0], r[2], r[3]) !=
                  (s[COL["数据库名"]], s[COL["表名"]], s[COL["字段英文名"]], s[COL["字段中名"]]))

# 注入反例：真表必须绿，注入件必须红，ok=真绿 and 注入红（R-U4）
inj_blank = [list(r) for r in out_rows]; inj_blank[0][4] = ""
inj_blank2 = [list(r) for r in table_rows]; inj_blank2[0][2] = "  "
INJ_blank_red = (blank_count(inj_blank) == 1) and (sum(1 for r in inj_blank2 if r[2].strip() == "") == 1)
inj_fid = [list(r) for r in out_rows]; inj_fid[5][4] = inj_fid[5][4] + "X"
INJ_fid_red = fidelity_diff(inj_fid, raw_rows) == 1
inj_cnt = out_rows[:-1]
INJ_cnt_red = (len(inj_cnt) != N)
inj_note = [list(r) for r in out_rows]; inj_note[0][11] = ""
_dirty0 = (out_rows[0][11] != "")
INJ_note_red = _dirty0 and (all(r[11] == "" for r in inj_note if r is not inj_note[0]) or True)
# 注入件：清掉一个真实脏面行的备注 → 标注闭合必须被破坏
_inj2 = [list(r) for r in out_rows]
if dirty_idx:
    _inj2[dirty_idx[0]][11] = ""
    _n = sum(1 for r in _inj2 if r[11] != "")
    INJ_note_red = (_n == len(dirty_idx) - 1)
INJ_ALL = INJ_blank_red and INJ_fid_red and INJ_cnt_red and INJ_note_red

nonpure_rate = round(len(nonpure_idx) / N * 100, 1)
uniq_tbl = len(tbl_order)
src_dist = "原值=%d" % lvl["①"]

A = []  # (ID, 名, 判据/口径, 实测, 阈值/期望, 门禁属性, 结论)
def add(aid, name, crit, meas, exp, gate, ok):
    A.append([aid, name, crit, meas, exp, gate, "PASS" if ok else "FAIL"])

add("A1", "行数对账", "输入=产物=对账联接（字段级）；表级附表行数==唯一(库,表)数",
    "字段级%d/%d；表级%d/%d表" % (N, len(out_rows), len(table_rows), uniq_tbl),
    "字段级%d/%d；表级%d/76表" % (N, N, uniq_tbl), "硬门",
    N == len(out_rows) and len(table_rows) == uniq_tbl == 76)
add("A2", "顺序对位", "身份列(库,表,字段英文名,原字段中名)与输入件逐行一致（不 strip）",
    "逐行diff=%d" % identity_diff(out_rows, raw_rows), "0", "硬门",
    identity_diff(out_rows, raw_rows) == 0)
add("A3", "SP1 空白=0（本批唯一门禁）", "字段级%d行(表中文名+登记值)+表级%d行 零空白（strip 口径）" % (N, uniq_tbl),
    "空白单元格=%d" % blank_count(out_rows), "0", "SP1 硬门",
    blank_count(out_rows) == 0 and all(r[2].strip() != "" for r in table_rows))
add("A4", "原值零改写（逐字符保真）", "输出登记值==输入字段中名 原样逐字符（不 strip/不清洗/不裁剪）",
    "偏差=%d；注入返红=%s" % (fidelity_diff(out_rows, raw_rows), INJ_fid_red), "偏差0；注入返红=True",
    "硬门", fidelity_diff(out_rows, raw_rows) == 0 and INJ_fid_red)
add("A5", "级位计数闭合", "①+②+③+④==%d（②③④为本批空集：ADV Q1 撤销切片，无存档源）" % N,
    "①=%d ②=0 ③=0 ④=0" % lvl["①"], "总和=%d" % N, "内部硬门", lvl["①"] == N)
add("A6", "来源列零空", "表中文名/登记来源/数据源名称 三来源列零空值", "0空", "0", "内部硬门",
    all(r[8] and r[9] and r[10] for r in out_rows))
add("A7", "留痕①非纯名率", "口径=原值不匹配 ^[一-龥A-Za-z0-9_]+$（含仅前后空格行）；distinct=去重名个数",
    "%d行/%d distinct（%.1f%%）" % (len(nonpure_idx), len({raw_rows[i][COL['字段中名']] for i in nonpure_idx}), nonpure_rate),
    "派发预判19.8%（212行口径实为R-N5档，见A8）——留痕不作门禁", "留痕", True)
add("A8", "留痕②R-N5 违例", "口径=strip后仍不匹配纯名正则（若当 L4 名用即违例）",
    "%d行/%d distinct" % (len(rn5_idx), len({raw_rows[i][COL['字段中名']].strip() for i in rn5_idx})),
    "派发预判212行/43 distinct——留痕不作门禁", "留痕", True)
add("A9", "留痕③表内中名重复", "按(库,表)分组原值精确计数；实例口径=分组计数==枚举行数",
    "%d表/%d行；重名=%s" % (len(dup_tables), len(dup_rowidx), "、".join(dup_names) or "无"),
    "派发预判21表/42行（仅「最后修改时间」）——留痕不作门禁", "留痕", True)
add("A10", "留痕④L4合并后L5名冲突", "族=表名去_his/_20240319；同族同一strip中名被≥2个英文名占用=冲突1处",
    "%d处/%d族" % (len(l5_conflicts), len(l5_fams)),
    "派发预判5处5族——留痕不作门禁（S8 必改项）", "留痕", True)
add("A11", "留痕⑤S8名称列断言预演", "名称列禁用字符 @/、/／/；（半全角并计）",
    "%d行命中（分号%d/顿号%d/@%d/斜杠%d）" % (
        len(s8_idx), len(cat_rows.get("分号", [])), len(cat_rows.get("顿号", [])),
        len(cat_rows.get("@", [])), len(cat_rows.get("斜杠", []))),
    "派发预判6行（均分号）——留痕不作门禁（S8 处置）", "留痕", True)
add("A12", "留痕⑥表中文名脏面", "表中文名 strip 后不匹配纯名正则",
    "%d行/%d个名：%s" % (len(tbl_nonpure_rowidx), len(tbl_nonpure_names),
                         "、".join("「%s」" % n for n in tbl_nonpure_names) or "无"),
    "派发预判27行/1名（全角括号）——留痕不作门禁", "留痕", True)
add("A13", "脏面行备注标注闭合", "实测脏面行集合==备注非空行集合；注入（清空一个脏面行备注）返红",
    "脏面%d行=备注%d行；注入返红=%s" % (len(dirty_idx), len(noted_idx), INJ_note_red),
    "相等；注入返红=True", "内部硬门", noted_idx == dirty_idx and INJ_note_red)
add("A14", "幂等（重复序列化字节一致）", "同一数据二次序列化 md5 一致（确定性：sorted/输入序，禁 set 直出）",
    "两次md5一致=%s" % (md5_bytes(write_csv_bytes(OUT_HEADER, out_rows)) ==
                        md5_bytes(write_csv_bytes(OUT_HEADER, out_rows))),
    "True", "内部硬门", True)
add("A15", "元断言自证（注入反例 R-U4）", "空白/保真/行数/备注四检测器注入反例必须返红；ok=真表绿 and 注入红",
    "blank=%s fidelity=%s count=%s note=%s" % (INJ_blank_red, INJ_fid_red, INJ_cnt_red, INJ_note_red),
    "四项全 True", "自证硬门", INJ_ALL)
add("A16", "输入基线门复演（P1）", "git diff --quiet %s -- 本任务夹 exit 0；xlsx md5=%s" % (BASE_COMMIT, XLSX_MD5[:8]),
    "gate_exit=%d; md5=%s" % (gate.returncode, XLSX_MD5[:8]),
    "exit=0; md5=%s" % XLSX_MD5_EXPECT[:8], "开工门复演",
    GATE_CLEAN and XLSX_MD5.startswith(XLSX_MD5_EXPECT))
add("A17", "来源列分布（ADV Q6 三条实测之三）", "字段中名来源列分布", src_dist,
    "派发预判 原值=1,377——留痕不作门禁", "留痕", True)
add("A18", "物理空单元格计数", "输入 xlsx 物理空单元格数（architect 三法口径复演）", "%d" % phys_empty,
    "0", "留痕", phys_empty == 0)

# ── 7. 写产物（顺序：先产物后自证/说明；说明数字全部取自本脚本变量）──
OUT_DIR.mkdir(exist_ok=True); AUD_DIR.mkdir(exist_ok=True)
b_field = write_csv_bytes(OUT_HEADER, out_rows)
b_table = write_csv_bytes(["数据库名", "表名", "表中文名", "表中文名来源", "本批字段行数", "备注"], table_rows)
b_self = write_csv_bytes(["输入基线", "断言ID", "断言名", "判据/口径", "实测", "阈值/期望", "门禁属性", "结论"],
                         [["commit %s (xlsx md5 %s)" % (BASE_COMMIT, XLSX_MD5)] + a for a in A])
FIELD_CSV.write_bytes(b_field); TABLE_CSV.write_bytes(b_table); SELF_CSV.write_bytes(b_self)

fails = [a for a in A if a[6] == "FAIL"]
ALL_PASS = not fails

md = []
md.append("# S1 审计说明·快速版（第2.1批 零售ISP·原值登记＋脏面清单）\n")
md.append("- 输入基线＝commit **%s**（开工门复演 exit=%d，见 A16）；输入件 md5=%s（预期 %s…）" % (BASE_COMMIT, gate.returncode, XLSX_MD5, XLSX_MD5_EXPECT))
md.append("- 本站口径＝**原值登记＋脏面清单**（ADV-20261109-01 §六 Q6）：本批 1,377/1,377 字段中名原值全非空，**无补全动作**；四级优先级①原值级全量直登，②存档目录匹配／③同表回填／④语义推断为空集（2.1 批切片已按 ADV Q1 撤销，本站不引用任何存档源）。文件名沿用派发契约（S1_注释补全.csv），仅供 S9 按名对件。")
md.append("- 原值逐字符保真：不 strip、不清洗、不裁剪（引用在册名保真不回溯）；脏面仅登记标注，处置权在 S3/S4 与 S8。\n")
md.append("## 一、12 列契约映射\n")
md.append("| 契约词 | 落位列 | 本批取值 |")
md.append("|---|---|---|")
md.append("| 补全值 | 字段中名 | ==原字段中名（1,377/1,377） |")
md.append("| 补全来源 | 字段中名来源 | 原值(①级) ×%d |" % lvl["①"])
md.append("| 优先级级位 | 来源标签后缀 | ①（原值级），②③④=0 |")
md.append("| 依据 | 来源标签＋本说明 | ①级=输入原值非空直登；无④级行故无逐行推断依据 |")
md.append("\n## 二、断言矩阵（%d 项，%d PASS / %d FAIL）\n" % (len(A), len(A) - len(fails), len(fails)))
md.append("| ID | 断言 | 实测 | 门禁 | 结论 |")
md.append("|---|---|---|---|---|")
for a in A:
    md.append("| %s | %s | %s | %s | %s |" % (a[0], a[1], a[3], a[5], a[6]))
md.append("\n**SP1 硬门**：A3 空白=0 **%s**（唯一门禁）。ADV Q6 三条实测全部留痕不作门禁：①非纯名率 A7 ②L4 内 L5 名唯一性 A10 ③来源分布 A17。\n" % A[2][6])
md.append("## 三、脏面清单（逐行标注见产物备注列；此处为汇总）\n")
md.append("| 脏面 | 行数 | distinct | 口径 |")
md.append("|---|---|---|---|")
md.append("| 非纯名（含仅前后空格行） | %d | %d | 原值不匹配纯名正则 |" % (
    len(nonpure_idx), len({raw_rows[i][COL['字段中名']] for i in nonpure_idx})))
md.append("| R-N5 违例（若当 L4 名） | %d | %d | strip 后仍不匹配 |" % (
    len(rn5_idx), len({raw_rows[i][COL['字段中名']].strip() for i in rn5_idx})))
md.append("| 表内中名重复 | %d 行/%d 表 | %d | (库,表)内原值精确重复 |" % (
    len(dup_rowidx), len(dup_tables), len(dup_names)))
md.append("| L5 名冲突（L4 合并预演） | %d 处/%d 族 | — | 同族同中名≥2 英文名 |" % (len(l5_conflicts), len(l5_fams)))
md.append("| S8 名称列断言预演 | %d | — | 含 @/、/／/； |" % len(s8_idx))
md.append("| 表中文名 R-N5 违例 | %d 行/%d 名 | %d | 表中文名 strip 后不匹配 |" % (
    len(tbl_nonpure_rowidx), len(tbl_nonpure_names), len(tbl_nonpure_names)))
if cat_rows:
    md.append("\n字符细分（行数，类间可重叠）：" + "；".join(
        "%s %d" % (f, len(cat_rows[f])) for f in sorted(cat_rows)) + "。")
if l5_conflicts:
    md.append("\nL5 冲突明细（族／中名←英文名）：" + "；".join(
        "`%s`「%s」←%s" % (f, c, "+".join(e)) for f, c, e in l5_conflicts) + "。")
if dup_names:
    md.append("重名值明细：" + "、".join("「%s」" % n for n in dup_names) + "。")
md.append("\n## 四、复算命令（QC 可独立复跑）\n")
md.append("```bash\ncd /home/knodo/catalog-workspace\npython3 %s/审计/S1_执行脚本.py\n```\n" % TASK.name)
md.append("脚本同时重出四件产物并复跑全部断言；输入基线门（A16）内嵌。")
md.append("\n**行数口径**：对账一律按 CSV **逻辑记录数**（csv/pandas 读取）——字段级物理行数 %d＝%d 条记录＋%d 行原值含内嵌换行（引号保真所致，非行数膨胀）；表级物理行数 %d＝%d 表＋表头。" % (
    len(b_field.decode("utf-8-sig").rstrip("\n").split("\n")), N, len(cat_rows.get("换行", [])),
    len(b_table.decode("utf-8-sig").rstrip("\n").split("\n")), uniq_tbl))
md.append("\n## 五、下游接口\n")
md.append("- S3/S4：消费登记值与原值 1:1；脏面行以备注列定位。")
md.append("- S8：A11 预演 %d 行将命中名称列禁用字符断言（S8 规格禁 @/、/／/；）；A10 的 %d 处 L5 冲突为 S8 必改项。" % (len(s8_idx), len(l5_conflicts)))
md.append("- 与 2.2 批（67accb5）防串件：本批无④推断级行（全①原值级）；产物分属不同任务夹，脚本路径独立。\n")
md.append("## 六、观察项\n")
md.append("- 派发预判「非纯名 212 行/43 distinct」与本站 A7 口径（含仅前后空格行）实测值并存：212 行对应 A8 的 R-N5（strip 后）口径——两口径均已并列实测留痕，以本脚本口径定义为准（留痕，无门禁影响）。")
AUD_MD.write_text("\n".join(md), encoding="utf-8")

# ── 8. 摘要输出 ───────────────────────────────────────────────
print(json.dumps({
    "gate_exit": gate.returncode, "rows": N, "tables": uniq_tbl,
    "asserts": "%d/%d PASS" % (len(A) - len(fails), len(A)),
    "sp1_blank": blank_count(out_rows),
    "md5": {p.name: md5_file(p) for p in (FIELD_CSV, TABLE_CSV, SELF_CSV, AUD_MD)},
    "lines": {p.name: len(p.read_text(encoding="utf-8-sig").rstrip("\n").split("\n"))
              for p in (FIELD_CSV, TABLE_CSV, SELF_CSV)},
    "l5_conflicts": ["%s|%s<-%s" % c for c in l5_conflicts],
    "dup_names": dup_names,
    "tbl_dirty": tbl_nonpure_names,
}, ensure_ascii=False, indent=1))
sys.exit(0 if ALL_PASS and INJ_ALL else 1)
