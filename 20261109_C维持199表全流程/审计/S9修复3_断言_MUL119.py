#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-119 · C维持199表 S9修复3 断言（R-D1 第②步·全量重跑，禁抽样）

被检交付：工作树 ④/⑤/暂缓清单（基线 2d89806；④ 回退目标 3fde86b）
断言面：A ④ 回退完整、B ⑤ 10 行恢复、零旁损、范围双向、官方模板口径
复跑：python3 "20261109_C维持199表全流程/审计/S9修复3_断言_MUL119.py"
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
TPL = f"{TDIR}/产物/四模板"
F1 = "①数据资产盘点_输入_C维持199.xlsx"
F2 = "②L3变更申请_C维持199.xlsx"
F3 = "③L4L5变更申请_C维持199.xlsx"
F4 = "④业务表挂载目录输入_C维持199.xlsx"
F5 = "⑤逻辑实体导入_L4新增_C维持199.xlsx"
ZAN = f"{TDIR}/产物/暂缓清单_C维持199.csv"
D3 = f"{TDIR}/审计/修复明细_D3_名称冒充45行.csv"

B_FIX4 = "3fde86b"      # ④ 回退目标
B_FIX2 = "2d89806"      # ③/⑤/暂缓 基线
B_FIX1 = "711ddd1"      # ④ 被回退版
OFFICIAL_F4 = "04_知识/官方模板原件/业务表挂载目录输入模版.xlsx"
OFFICIAL_F5 = "04_知识/官方模板原件/逻辑实体导入模板_20261102141357.xlsx"
META = f"{TDIR}/输入/C维持199表_元数据.csv"
ADJ = f"{TDIR}/输入/C维持199表_人工拍板清单_南山版.xlsx"
SRC_TPL = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"

BASE2_MD5 = {
    F1: "a10b44144d9a564c1535eab5fddd8ddb",
    F2: "013eddb48b4901e9b0e313508292b2dc",
    F3: "7d5761ac533240c9267fbbdef7d0f6d7",
    F5: "c90b25015f880c5a27f3d1001120f50d",
}
F4_TARGET_MD5 = "122768896f693f633993a6442c581552"
ZAN_BASE_MD5 = "8ffad196cc109b6b6cc8740adf680621"

RESULTS = []


def chk(item, assertion, actual, ok):
    RESULTS.append([item, assertion, str(actual), "PASS" if ok else "FAIL"])
    print(f"[{'PASS' if ok else 'FAIL'}] {item} | {assertion} | {actual}")
    return ok


def md5b(b):
    return hashlib.md5(b).hexdigest()


def blob(commit, rel):
    return subprocess.run(["git", "-C", REPO, "show", f"{commit}:{rel}"],
                          capture_output=True, check=True).stdout


def rel(p):
    return os.path.join(REPO, p)


def src_pair(note):
    s = str(note or "").split("｜")[0].strip()
    if s.startswith("来源 "):
        s = s[3:].strip()
    if "." not in s:
        return (None, None)
    a, b = s.split(".", 1)
    return (a.strip(), b.strip())


def cjk(s):
    return bool(re.search(r"[一-鿿]", str(s or "")))


all_ok = True

# ================= A0 开检 =================
for c in (B_FIX4, B_FIX2, B_FIX1):
    ok = subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{c}^{{commit}}"]).returncode == 0
    all_ok &= chk("A0", f"{c} commit 可取证", c, ok)
all_ok &= chk("A0", "④ 工作树 md5 == 3fde86b（12276889…）",
              md5b(open(rel(f"{TPL}/{F4}"), "rb").read()),
              md5b(open(rel(f"{TPL}/{F4}"), "rb").read()) == F4_TARGET_MD5
              and md5b(blob(B_FIX4, f"{TPL}/{F4}")) == F4_TARGET_MD5)
for name in (F1, F2, F3, F5):
    got = md5b(blob(B_FIX2, f"{TPL}/{name}"))
    all_ok &= chk("A0", f"{name} 基线 2d89806 md5 可取证", got, got == BASE2_MD5[name])

# ================= A：④ 回退 =================
off4 = openpyxl.load_workbook(rel(OFFICIAL_F4), data_only=True)["字段信息"]
OFF4_HDR = [off4.cell(1, c).value for c in range(1, off4.max_column + 1)]
all_ok &= chk("A-官方", "官方④[字段信息] 列数=6", off4.max_column, off4.max_column == 6)
all_ok &= chk("A-官方", "官方④[字段信息] 表头逐字", OFF4_HDR,
              OFF4_HDR == ["所属表名", "字段名", "字段类型", "字段注释", "是否主键/外键", "样例数据"])

w4 = openpyxl.load_workbook(rel(f"{TPL}/{F4}"), data_only=True)
t4, f4 = w4["表基本信息"], w4["字段信息"]
H4 = [f4.cell(1, c).value for c in range(1, f4.max_column + 1)]
all_ok &= chk("A-1", "④[字段信息] 列数=6（第7列备注已删除）", f4.max_column, f4.max_column == 6)
all_ok &= chk("A-1", "④[字段信息] 表头逐字==官方 6 列", H4, H4 == OFF4_HDR)
all_ok &= chk("A-2", "④ 表 142／字段 5,627", f"{t4.max_row-1}/{f4.max_row-1}",
              t4.max_row - 1 == 142 and f4.max_row - 1 == 5627)
types = [f4.cell(r, 3).value for r in range(2, f4.max_row + 1)]
all_ok &= chk("A-3", "④ 字段类型 5,627/5,627 == 「未知」",
              f"{sum(1 for v in types if v=='未知')}/{len(types)}",
              all(v == "未知" for v in types))
n_empty = sum(1 for v in types if v in (None, ""))
n_resid = sum(1 for v in types if str(v).lower() in ("oracle", "mysql"))
all_ok &= chk("A-3", "④ 字段类型 空值=0／oracle/mysql 残留=0",
              f"空{n_empty}／残留{n_resid}",
              n_empty == 0 and n_resid == 0)
k4 = [(f4.cell(r, 1).value, f4.cell(r, 2).value) for r in range(2, f4.max_row + 1)]
all_ok &= chk("A-4", "④ (所属表名,字段名) 唯一 5,627/5,627",
              f"{len(k4)}/{len(set(k4))}", len(k4) == len(set(k4)) == 5627)

# 表基本信息 12 列 142 行，且与 3fde86b 逐格相等
b4 = openpyxl.load_workbook(io.BytesIO(blob(B_FIX4, f"{TPL}/{F4}")), data_only=True)
bt4, bf4 = b4["表基本信息"], b4["字段信息"]
all_ok &= chk("A-5", "④[表基本信息] 12 列 142 行", f"{bt4.max_row-1}行/{bt4.max_column}列",
              bt4.max_row - 1 == 142 and bt4.max_column == 12)
diff_t = [(r, c) for r in range(1, bt4.max_row + 1) for c in range(1, bt4.max_column + 1)
          if t4.cell(r, c).value != bt4.cell(r, c).value]
all_ok &= chk("A-5", "④[表基本信息] 与 3fde86b 逐格相等", f"差异 {len(diff_t)} 格", not diff_t)
diff_f = [(r, c) for r in range(1, bf4.max_row + 1) for c in range(1, bf4.max_column + 1)
          if f4.cell(r, c).value != bf4.cell(r, c).value]
all_ok &= chk("A-6", "④[字段信息] 与 3fde86b 逐格相等（627×6 全量）", f"差异 {len(diff_f)} 格", not diff_f)

# ④ 字段类型字段源：外源标准化模板
src = openpyxl.load_workbook(rel(SRC_TPL), read_only=True, data_only=True)["物理表-字段明细"]
src_types, src_pairs, n_src = {}, set(), 0
for row in src.iter_rows(min_row=2, values_only=True):
    if row[0] is None and row[1] is None:
        continue
    n_src += 1
    src_types[str(row[4])] = src_types.get(str(row[4]), 0) + 1
    src_pairs.add((str(row[1]), str(row[3])))
all_ok &= chk("A-7", "外源《盘点输入_标准化模板_20261103》行数=40,868", n_src, n_src == 40868)
all_ok &= chk("A-7", "外源 字段类型 值域仅{未知}（40,868/40,868）",
              src_types, set(src_types) == {"未知"} and src_types.get("未知") == 40868)
hit = sum(1 for k in k4 if k in src_pairs)
all_ok &= chk("A-7", "④ 字段键级命中外源 5,627/5,627", f"{hit}/{len(k4)}", hit == 5627)

# ================= B：⑤ 恢复 10 行 =================
off5 = openpyxl.load_workbook(rel(OFFICIAL_F5), data_only=True)["逻辑实体"]
H5 = [off5.cell(1, c).value for c in range(1, off5.max_column + 1)]
D5 = [off5.cell(2, c).value for c in range(1, off5.max_column + 1)]
w5 = openpyxl.load_workbook(rel(f"{TPL}/{F5}"), data_only=True)["逻辑实体"]
all_ok &= chk("B-1", "⑤ 列数=26", w5.max_column, w5.max_column == 26)
all_ok &= chk("B-1", "⑤ 表头逐字==官方 26 列", "逐字相等" if [w5.cell(1, c).value for c in range(1, 27)] == H5 else "不等",
              [w5.cell(1, c).value for c in range(1, 27)] == H5)
all_ok &= chk("B-1", "⑤ 第2行列说明==官方", "逐字相等" if [("" if v is None else v) for v in (w5.cell(2, c).value for c in range(1, 27))] == [("" if v is None else v) for v in D5] else "不等",
              [("" if v is None else v) for v in (w5.cell(2, c).value for c in range(1, 27))] == [("" if v is None else v) for v in D5])
rows5 = [[w5.cell(r, c).value for c in range(1, 27)] for r in range(3, w5.max_row + 1)]
all_ok &= chk("B-2", "⑤ 数据行=5,538（未删行）", len(rows5), len(rows5) == 5538)

# 基线 2d89806 逐格比对
b5 = openpyxl.load_workbook(io.BytesIO(blob(B_FIX2, f"{TPL}/{F5}")), data_only=True)["逻辑实体"]
rows5b = [[b5.cell(r, c).value for c in range(1, 27)] for r in range(3, b5.max_row + 1)]
all_ok &= chk("B-2", "⑤ 数据行数与 2d89806 相等", f"{len(rows5)}/{len(rows5b)}", len(rows5) == len(rows5b) == 5538)
diff5 = [(i + 3, c + 1) for i in range(len(rows5)) for c in range(26) if rows5[i][c] != rows5b[i][c]]
c9chg = [i + 3 for i in range(len(rows5)) if rows5[i][8] != rows5b[i][8]]
all_ok &= chk("B-3", "⑤ 相对 2d89806 仅第9列 10 格变化、其余 0 格变化",
              f"总差异 {len(diff5)} 格；第9列变化 {len(c9chg)} 行",
              len(diff5) == 10 and all(c == 9 for _, c in diff5) and len(c9chg) == 10)

# 10 行逐行：目标=源英文原值
meta_cn = {}
for m in csv.DictReader(open(rel(META), encoding="utf-8-sig")):
    meta_cn[(str(m["数据库名"]), str(m["表名"]), str(m["字段英文名"]))] = str(m["字段中名"] or "").strip()
d3 = list(csv.DictReader(open(rel(D3), encoding="utf-8-sig")))
targets = [r for r in d3 if str(r["修前数据属性中文名称"]).strip()
           and str(r["修前数据属性中文名称"]) == str(r["元数据字段中名（源值）"])]
all_ok &= chk("B-4", "D3 明细中「源英文名」待恢复行=10", len(targets), len(targets) == 10)
ok10 = True
for r in targets:
    xr = int(r["修后行号"])
    db, tb = src_pair(r["来源备注"])
    fld = str(r["逻辑属性名称"])
    got = w5.cell(xr, 9).value
    exp = str(r["修前数据属性中文名称"])
    good = (got == exp and got == w5.cell(xr, 10).value and meta_cn.get((db, tb, fld)) == exp)
    if not good:
        ok10 = False
        print("   MISS", xr, r["逻辑实体名称"], fld, repr(got), repr(exp))
all_ok &= chk("B-4", "10 行第9列==英文名==元数据「字段中名」逐行（字段源核验）", "10/10" if ok10 else "存在不符", ok10)

col9 = [r[8] for r in rows5]
empty = [i + 3 for i, v in enumerate(col9) if v in (None, "")]
all_ok &= chk("B-5", "⑤ 第9列空值=35", len(empty), len(empty) == 35)
eng_blank = []
for xr in empty:
    r = rows5[xr - 3]
    key = (str(r[22]), str(r[24]), str(r[25]))
    sv = meta_cn.get(key, "")
    if sv not in (None, ""):
        eng_blank.append((xr, key, sv))
all_ok &= chk("B-5", "「源中名非空却被置空」=0", len(eng_blank), not eng_blank)

# 35 行逐行有暂缓登记 + 来源指针
zr = list(csv.reader(io.StringIO(open(rel(ZAN), encoding="utf-8-sig").read())))
zbody = zr[1:]
zkeys = {(r[1], r[2], r[3]): r for r in zbody if r[0] == "字段"}
ptr_ok, reg_ok = True, True
for xr in empty:
    r = rows5[xr - 3]
    key = (str(r[22]), str(r[24]), str(r[25]))
    if key not in zkeys:
        reg_ok = False
        print("   未登记暂缓:", xr, key)
        continue
    m = re.match(r"^C维持199表_元数据\.csv ([^.]+)\.(.+)\.(.+)$", zkeys[key][7])
    if not m or (m.group(1), m.group(2), m.group(3)) not in meta_cn:
        ptr_ok = False
all_ok &= chk("B-6", "35 行逐行有暂缓登记", "35/35" if reg_ok else "存在缺登记", reg_ok)
all_ok &= chk("B-6", "35 行暂缓来源指针全部可回源元数据键", "全部命中" if ptr_ok else "存在未命中", ptr_ok)

# D3 剩余 35 行
d3left = [r for r in zbody if r[6].startswith("属性中文名缺失")]
all_ok &= chk("B-7", "暂缓清单 D3 登记由 45 降为 35", len(d3left), len(d3left) == 35)
all_ok &= chk("B-7", "其余 D3 登记原因均为「源无值」",
              f"源无值 {sum(1 for r in d3left if '源无值' in r[6])}/{len(d3left)}",
              all("源无值" in r[6] for r in d3left))

# ================= 零旁损 =================
for name in (F1, F2, F3):
    cur = md5b(open(rel(f"{TPL}/{name}"), "rb").read())
    all_ok &= chk("零旁损", f"{name} 与 2d89806 逐字节相等", cur, cur == BASE2_MD5[name])
all_ok &= chk("零旁损", "④ 与 3fde86b 逐字节相等", md5b(open(rel(f"{TPL}/{F4}"), "rb").read()), md5b(open(rel(f"{TPL}/{F4}"), "rb").read()) == F4_TARGET_MD5)

# 暂缓：原 232 行去 10 行 == 现 222 行，逐格相等
zb = list(csv.reader(io.StringIO(blob(B_FIX2, f"{TDIR}/产物/暂缓清单_C维持199.csv").decode("utf-8-sig"))))
zbb = zb[1:]
all_ok &= chk("零旁损", "暂缓 基线 2d89806 为 232 行", len(zbb), len(zbb) == 232)
removed_keys = {(src_pair(r["来源备注"])[0], src_pair(r["来源备注"])[1], str(r["逻辑属性名称"])) for r in targets}
z_keep = [r for r in zbb if (r[1], r[2], r[3]) not in removed_keys or not r[6].startswith("属性中文名缺失")]
all_ok &= chk("零旁损", "暂缓 仅撤销 10 行、其余逐格保留",
              f"保留 {len(z_keep)}／现在 {len(zbody)}",
              z_keep == zbody and len(zbody) == 222)
all_ok &= chk("零旁损", "暂缓 行数 232 → 222", f"{len(zbb)} → {len(zbody)}", len(zbody) == 222)

# ================= 范围双向 =================
adj = openpyxl.load_workbook(rel(ADJ), data_only=True).worksheets[0]
adj_keys = {(str(adj.cell(r, 2).value), str(adj.cell(r, 3).value)) for r in range(2, adj.max_row + 1)}
t4keys = {(str(t4.cell(r, 3).value), str(t4.cell(r, 4).value)) for r in range(2, t4.max_row + 1)}
all_ok &= chk("范围-正", "④ ⊆ 清单，超范围 0", len(t4keys - adj_keys), not (t4keys - adj_keys))
zan_tables = {(r[1], r[2]) for r in zbody if r[0] == "表"}
all_ok &= chk("范围-反", "④ 缺 57 表全部在暂缓清单",
              f"缺{len(adj_keys-t4keys)}／无据{len(adj_keys-t4keys-zan_tables)}",
              len(adj_keys - t4keys) == 57 and not (adj_keys - t4keys - zan_tables))

# ⑤ 实体 80 == ③ 实体 80
def key(p, n):
    s = [x for x in str(p).split("/") if x]
    return (s[0], s[1], s[-1], n)


w3 = openpyxl.load_workbook(rel(f"{TPL}/{F3}"), data_only=True)["变更申请明细"]
ents3 = {(str(w3.cell(r, 3).value), str(w3.cell(r, 4).value), str(w3.cell(r, 5).value), str(w3.cell(r, 6).value))
         for r in range(2, w3.max_row + 1)}
ents5 = {key(r[0], r[1]) for r in rows5}
all_ok &= chk("范围-③⑤", "⑤ 实体=80 且 ==③实体集", f"{len(ents5)}", len(ents5) == 80 and ents5 == ents3)

# ⑤ 22/23/25/26 非空、24 空
for col, nm in [(21, "22 数据源类型"), (22, "23 数据库"), (24, "25 数据表"), (25, "26 字段")]:
    n = sum(1 for r in rows5 if r[col] not in (None, ""))
    all_ok &= chk("范围-⑤", f"{nm} 非空 5,538/5,538", f"{n}/{len(rows5)}", n == len(rows5))
c24 = [r for r in rows5 if r[23] not in (None, "")]
all_ok &= chk("范围-⑤", "24 模式 全空", len(c24), not c24)

# ================= 全量闭合（交叉项·非抽样） =================
# ② 数据区 0 行
w2 = openpyxl.load_workbook(rel(f"{TPL}/{F2}"), data_only=True)["L3变更申请明细"]
all_ok &= chk("闭合-②", "② 数据区 0 行（无占位行）", w2.max_row - 1, w2.max_row == 1)

# ③ 行数/序号/枚举
all_ok &= chk("闭合-③", "③ 数据行=127、列=12", f"{w3.max_row-1}/{w3.max_column}",
              w3.max_row - 1 == 127 and w3.max_column == 12)
seq3 = [w3.cell(r, 1).value for r in range(2, w3.max_row + 1)]
all_ok &= chk("闭合-③", "③ 序号 1..127 连续", f"{seq3[:1]}..{seq3[-1:]}", seq3 == list(range(1, 128)))
reg_wb = openpyxl.load_workbook(rel("04_知识/平台四目录/业务目录.xlsx"), data_only=True)
reg_ws = reg_wb["0"] if "0" in reg_wb.sheetnames else reg_wb[reg_wb.sheetnames[0]]
REG = set()
for row in reg_ws.iter_rows(values_only=True):
    if row and row[0]:
        REG.add(str(row[0]).replace("/业务数据目录/", ""))
L2SET = {(p.split("/")[0], p.split("/")[1]) for p in REG if len(p.split("/")) > 1}
l2bad = [(str(w3.cell(r, 3).value), str(w3.cell(r, 4).value)) for r in range(2, w3.max_row + 1)
         if (str(w3.cell(r, 3).value), str(w3.cell(r, 4).value)) not in L2SET]
all_ok &= chk("闭合-③", "③ L1/L2 127/127 ∈ 014 目录枚举全集", f"越界 {len(l2bad)}", not l2bad)

# ⑤ 路径 100% 在册且叶级
paths5 = sorted({str(r[0]) for r in rows5})
leaf_bad = [p for p in paths5 if p not in REG or any(x.startswith(p + "/") for x in REG)]
all_ok &= chk("闭合-⑤", "⑤ 路径 100% 在册且为叶级", f"{len(paths5)} 路径／异常 {len(leaf_bad)}", not leaf_bad)

# ⑤ 13-21 全空
c1321 = [(i + 3, c + 1) for i, r in enumerate(rows5) for c in range(12, 21) if r[c] not in (None, "")]
all_ok &= chk("闭合-⑤", "⑤ 13-21 列（业务规则…数据安全分级）全空", len(c1321), not c1321)

# ⑤ 22/23/25/26 与来源备注、元数据逐行一致
db2type = {}
for m in csv.DictReader(open(rel(META), encoding="utf-8-sig")):
    db2type.setdefault(str(m["数据库名"]), set()).add(str(m["数据源类型"]))
meta_keys = set(meta_cn)
bad22 = [i + 3 for i, r in enumerate(rows5)
         if str(r[21]) not in db2type.get(src_pair(rows5b[i][7])[0], set())]
bad2325 = [i + 3 for i, r in enumerate(rows5)
           if str(r[22]) != src_pair(rows5b[i][7])[0] or str(r[24]) != src_pair(rows5b[i][7])[1]]
bad26 = [i + 3 for i, r in enumerate(rows5)
         if (str(r[22]), str(r[24]), str(r[25])) not in meta_keys or str(r[25]) != str(rows5b[i][9] or "").strip()]
all_ok &= chk("闭合-⑤", "⑤ 22 数据源类型==元数据 类型（逐行 5,538）", f"异常 {len(bad22)}", not bad22)
all_ok &= chk("闭合-⑤", "⑤ 23 数据库/25 数据表==来源备注解析（逐行）", f"异常 {len(bad2325)}", not bad2325)
all_ok &= chk("闭合-⑤", "⑤ 26 字段 键级 join 元数据 5,538/5,538", f"异常 {len(bad26)}", not bad26)

# 暂缓桶闭合：187 基线 + 35 D3 = 222
n_base_z = sum(1 for r in zbody if not r[6].startswith("属性中文名缺失"))
all_ok &= chk("闭合-暂缓", "暂缓 222 = 187 基线 + 35 D3", f"{n_base_z}+{len(d3left)}={len(zbody)}",
              n_base_z == 187 and len(d3left) == 35 and len(zbody) == 222)

# ================= 输出 =================
out = f"{TDIR}/审计/S9修复3_断言结果_MUL119.csv"
with open(rel(out), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["检查项", "断言", "实测", "结论"])
    w.writerows(RESULTS)
n_fail = sum(1 for r in RESULTS if r[3] == "FAIL")
print(f"\n断言 {len(RESULTS)} 项：PASS {len(RESULTS)-n_fail}／FAIL {n_fail}")
print(f"结果落盘：{out}")
sys.exit(1 if n_fail else 0)
