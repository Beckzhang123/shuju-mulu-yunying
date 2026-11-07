# -*- coding: utf-8 -*-
"""E2E-V2 R1-S9(B) · 折叠取值口径留痕件生成（补 QC 独立复查次要①②）

背景（qc-auditor @84d65ce §四）：
- 次要① 填写说明称「表中文名跨实例变体 2 表→取文件序首个，逐表留痕见审计件」，但当时无该件（指针空指）；
- 次要② 5,896→4,250 折叠中，同一 (库,表,字段) 多行中文名分歧 61 键未留痕（只留了 47 条**跨库**分歧）。

本脚本产出一件合并留痕：61 键内字段中文名分歧 + 2 表中文名实例变体 = 63 行，
逐行给「候选值集（文件序：值@数据源名称@S12行号）＋所取值＋选取依据＋来源指针」，
并从**产物 ① 回读**校验「所取值」确等于交付值（不只声明，实测）。

产物：审计/R1/R1_S8_折叠取值口径留痕_财务管理.csv
重跑：python3 "20261108_E2E_V2三轮/审计/R1/R1_S8_折叠取值口径留痕.py"
"""
import csv, io, os, re, json, hashlib, subprocess
from collections import defaultdict
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_E2E_V2三轮"
OUT = f"{REPO}/{TDIR}/产物/R1"
AUD = f"{REPO}/{TDIR}/审计/R1"
C_S12 = "a17f1a2"
P_S12 = f"{TDIR}/产物/R1/S12_补全面_财务管理.csv"
F1 = "R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx"
CJK = re.compile(r"[一-鿿]")


def col(v):
    return "" if v is None else str(v).strip()


def blob(c, p):
    return subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"], capture_output=True, check=True).stdout


def recs(text):
    out, buf, in_q, start = [], [], False, None
    for i, ln in enumerate(text.splitlines(keepends=True), 1):
        if start is None:
            start = i
        buf.append(ln)
        if ln.count('"') % 2 == 1:
            in_q = not in_q
        if not in_q:
            out.append((start, "".join(buf)))
            buf, start = [], None
    if buf:
        out.append((start, "".join(buf)))
    return out


text = blob(C_S12, P_S12).decode("utf-8-sig")
raw = recs(text)
ROWS = []
for ln, txt in raw[1:]:
    r = next(csv.reader(io.StringIO(txt)))
    if r and any(x.strip() for x in r):
        ROWS.append((ln, r))
print(f"S12 源: {len(ROWS)} 行（文件行号口径＝含表头，行1=表头）")

# 组：键级（库,表,字段）与表级（库,表）
BYKEY = defaultdict(list)
BYTAB = defaultdict(list)
for ln, r in ROWS:
    db, tb, fl = r[7].strip(), r[0].strip(), r[2].strip()
    BYKEY[(db, tb, fl)].append((ln, col(r[1]), col(r[4]), col(r[6])))   # (行号, 表中文名, 字段中名, 数据源名称)
    BYTAB[(db, tb)].append((ln, col(r[1]), col(r[4]), col(r[6])))

# 产物 ① 回读（交付值以此为准）
wb = openpyxl.load_workbook(f"{OUT}/{F1}", read_only=True, data_only=True)
DET = list(wb["物理表-字段明细"].iter_rows(values_only=True))[1:]
wb.close()
DELIV_FIELD = {(col(r[0]), col(r[1]), col(r[3])): col(r[5]) for r in DET}
DELIV_TAB = {}
for r in DET:
    DELIV_TAB.setdefault((col(r[0]), col(r[1])), col(r[2]))
print(f"① 产物回读: 明细 {len(DET)} 行")

# 1) 键内字段中文名分歧
FIELD_VAR = []
for k, lst in BYKEY.items():
    vals = {x[2] for x in lst}
    if len(vals) > 1:
        FIELD_VAR.append((k, lst))
FIELD_VAR.sort(key=lambda x: (x[0][0], x[0][1], x[0][2]))
# 2) 表中文名实例变体
TAB_VAR = []
for k, lst in BYTAB.items():
    vals = {x[1] for x in lst}
    if len(vals) > 1:
        TAB_VAR.append((k, lst))
TAB_VAR.sort(key=lambda x: (x[0][0], x[0][1]))

print(f"键内字段中文名分歧: {len(FIELD_VAR)} 键（期望 61）")
print(f"表中文名实例变体: {len(TAB_VAR)} 表（期望 2）")
assert len(FIELD_VAR) == 61, f"键内分歧数 {len(FIELD_VAR)} ≠ 61"
assert len(TAB_VAR) == 2, f"表变体数 {len(TAB_VAR)} ≠ 2"


def first_cjk(vals):
    """文件序首个含中文值（与构建脚本 fcn_of / TCN_TAB 同口径）"""
    for v in vals:
        if CJK.search(v):
            return v
    return ""


def ranges(nums):
    """[1,2,3,7,8] -> '1-3,7-8'"""
    nums = sorted(nums)
    out, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        out.append(str(nums[i]) if i == j else f"{nums[i]}-{nums[j]}")
        i = j + 1
    return ",".join(out)


def cand_text(lst, idx):
    """按值聚合（文件序）：值｜首现行N｜共M行｜实例：..."""
    byval = {}
    for ln, tcn, fcn, dsn in lst:
        v = (tcn, fcn, dsn)[idx]
        byval.setdefault(v, []).append((ln, dsn))
    parts = []
    for v, occ in sorted(byval.items(), key=lambda x: min(o[0] for o in x[1])):
        dsns = sorted({o[1] for o in occ})
        parts.append(f"{v}｜首现行{min(o[0] for o in occ)}｜共{len(occ)}行｜实例:{'、'.join(dsns)}")
    return " ｜ ".join(parts), len(byval), {v: [o[0] for o in occ] for v, occ in byval.items()}


OUTROWS = []
bad = []
for (db, tb, fl), lst in FIELD_VAR:
    picked = first_cjk([x[2] for x in lst])
    delivered = DELIV_FIELD.get((db, tb, fl), "")
    ok = delivered == picked
    if not ok:
        bad.append(("字段", db, tb, fl, picked, delivered))
    ctext, nval, occ = cand_text(lst, 1)
    first_ln = min(occ[picked])
    all_ln = [x[0] for x in lst]
    OUTROWS.append([
        "键内字段中文名分歧", db, tb, fl, ctext, nval, len(lst), picked, first_ln,
        f"文件序首个含中文值（该值首现行{first_ln}＝全键最小行号）",
        f"行{ranges(all_ln)}", "①[物理表-字段明细].字段注释",
        "S12_补全面@a17f1a2（同键多行登记：审计/R1/R1_S12_同键多行实例登记.csv）",
        "是" if ok else "否"])

for (db, tb), lst in TAB_VAR:
    picked = first_cjk([x[1] for x in lst])
    delivered = DELIV_TAB.get((db, tb), "")
    ok = delivered == picked
    if not ok:
        bad.append(("表", db, tb, "", picked, delivered))
    ctext, nval, occ = cand_text(lst, 0)
    first_ln = min(occ[picked])
    all_ln = [x[0] for x in lst]
    OUTROWS.append([
        "表中文名实例变体", db, tb, "（整表）", ctext, nval, len(lst), picked, first_ln,
        f"文件序首个含中文值（该值首现行{first_ln}＝全表最小行号）",
        f"行{ranges(all_ln)}", "①[物理表-字段明细].表注释/描述",
        "S12_补全面@a17f1a2（同键多行登记：审计/R1/R1_S12_同键多行实例登记.csv）",
        "是" if ok else "否"])

assert not bad, f"交付值 ≠ 文件序首个含中文值：{bad}"

OUTROWS.sort(key=lambda x: (0 if x[0] == "表中文名实例变体" else 1, x[1], x[2], x[3]))
p_out = f"{AUD}/R1_S8_折叠取值口径留痕_财务管理.csv"
with open(p_out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "留痕类型", "数据库名", "表名", "字段名",
                "候选值集（文件序：值｜首现行｜共M行｜实例）", "不同中文值数", "候选行数",
                "所取值", "所取值首现行", "选取依据", "来源指针（S12行号，区间压缩）",
                "交付位置", "上游登记件", "回读校验"])
    for i, row in enumerate(OUTROWS, 1):
        w.writerow([i] + row)

print(f"已写出 {p_out}：{len(OUTROWS)} 行")
print(f"  表变体 {len(TAB_VAR)} ＋ 键内分歧 {len(FIELD_VAR)} = {len(OUTROWS)}")
print("  回读校验：所取值 == ① 交付值，63/63 通过")

# 复算指纹（供第二人核对，不改动产物）
print(json.dumps({
    "源": f"{P_S12}@{C_S12}", "源行数": len(ROWS),
    "物理键": len(BYKEY), "键内字段分歧": len(FIELD_VAR), "表变体": len(TAB_VAR),
    "留痕件行数": len(OUTROWS),
    "留痕件md5": hashlib.md5(open(p_out, "rb").read()).hexdigest(),
}, ensure_ascii=False, indent=1))
