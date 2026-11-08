#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-117 · C维持199表 S9 复检第②轮修复断言（全量重跑，禁抽样）

被检交付：工作树 ③/⑤/暂缓清单（基线 711ddd1 上仅 D1/D2/D3 三面变更）
复核对象：①/②/④ 须与 711ddd1 逐字节相等（零旁损）
复跑：python3 "20261109_C维持199表全流程/审计/S9修复2_断言_MUL117.py"
"""
import io, os, re, csv, sys, subprocess, hashlib
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
TPL_DIR = f"{TDIR}/产物/四模板"
BASE_COMMIT = "711ddd1"

F1 = "①数据资产盘点_输入_C维持199.xlsx"
F2 = "②L3变更申请_C维持199.xlsx"
F3 = "③L4L5变更申请_C维持199.xlsx"
F4 = "④业务表挂载目录输入_C维持199.xlsx"
F5 = "⑤逻辑实体导入_L4新增_C维持199.xlsx"
ZAN = "暂缓清单_C维持199.csv"

BASE_MD5 = {
    F1: "a10b44144d9a564c1535eab5fddd8ddb",
    F2: "013eddb48b4901e9b0e313508292b2dc",
    F3: "953c0765e71bba43f2f027d898db8130",
    F4: "282f63d38ef3bc06a96213f07b8cc80c",
    F5: "c867be1e669e7e9064e5de57b1770334",
    ZAN: "5b4bd06648c787074476b0467c98ee74",
}
OFFICIAL_ENTITY = "04_知识/官方模板原件/逻辑实体导入模板_20261102141357.xlsx"
OFFICIAL_L45 = "04_知识/官方模板原件/业务目录L4L5变更申请模版.xlsx"

RESULTS = []


def chk(item, assertion, actual, ok):
    RESULTS.append([item, assertion, str(actual), "PASS" if ok else "FAIL"])
    print(f"[{'PASS' if ok else 'FAIL'}] {item} | {assertion} | {actual}")
    return ok


def md5(b):
    return hashlib.md5(b).hexdigest()


def blob(rel):
    return subprocess.run(["git", "-C", REPO, "show", f"{BASE_COMMIT}:{rel}"],
                          capture_output=True, check=True).stdout


def cjk(s):
    return bool(re.search(r"[一-鿿]", str(s or "")))


def src_pair(note):
    s = str(note or "").split("｜")[0].strip()
    m = re.match(r"^来源\s+([^.]+)\.(.+)$", s)
    return (m.group(1), m.group(2).strip()) if m else (None, None)


def wb_bytes(rel):
    with open(os.path.join(REPO, rel), "rb") as fh:
        return fh.read()


all_ok = True

# ---------- A0 开检 / 零旁损 ----------
for name, rel in [(F1, f"{TPL_DIR}/{F1}"), (F2, f"{TPL_DIR}/{F2}"), (F4, f"{TPL_DIR}/{F4}")]:
    got = md5(wb_bytes(rel))
    all_ok &= chk("A0-零旁损", f"{name} 工作树与 711ddd1 逐字节相等", got, got == BASE_MD5[name])
for name in (F3, F5):
    base = blob(f"{TPL_DIR}/{name}")
    all_ok &= chk("A0", f"{name} 基线 711ddd1 可取证", md5(base), md5(base) == BASE_MD5[name])
# 暂缓清单：前 187 行逐格保留，仅追加 45 行
zb = list(csv.reader(io.StringIO(blob(f"{TDIR}/产物/{ZAN}").decode("utf-8-sig"))))
zw = list(csv.reader(io.StringIO(open(os.path.join(REPO, TDIR, "产物", ZAN), encoding="utf-8-sig").read())))
appended_ok = zw[0] == zb[0] and zw[1:1 + len(zb) - 1] == zb[1:]
all_ok &= chk("A0-零旁损", "暂缓清单 原 187 行逐格保留、仅追加 45 行",
              f"原 {len(zb)-1} 行 / 新 {len(zw)-1} 行", appended_ok and len(zw) - 1 == 232)
all_ok &= chk("A0", "官方⑤原件 md5=9e20b223",
              md5(open(os.path.join(REPO, OFFICIAL_ENTITY), "rb").read()),
              md5(open(os.path.join(REPO, OFFICIAL_ENTITY), "rb").read()) == "9e20b2236a7767c675ac381d21bf05f9")

# ---------- 官方原件口径 ----------
off_wb = openpyxl.load_workbook(os.path.join(REPO, OFFICIAL_ENTITY), data_only=True)
off_ws = off_wb["逻辑实体"]
HDR = [off_ws.cell(1, c).value for c in range(1, off_ws.max_column + 1)]
DESC = [off_ws.cell(2, c).value for c in range(1, off_ws.max_column + 1)]
l45 = openpyxl.load_workbook(os.path.join(REPO, OFFICIAL_L45)).worksheets[0]
DV = None
for dv in l45.data_validations.dataValidation:
    if str(dv.sqref).startswith("B"):
        DV = [x.strip() for x in str(dv.formula1).strip('"').split(",")]
all_ok &= chk("D1-口径", "③*变更类型 官方下拉",
              DV, DV == ["L4新增", "L4下架", "L4合并", "L5新增", "L5下架"])

# ---------- 元数据 ----------
meta_rows = list(csv.DictReader(io.StringIO(blob(f"{TDIR}/输入/C维持199表_元数据.csv").decode("utf-8-sig"))))
DB2TYPE = {}
for r in meta_rows:
    DB2TYPE.setdefault(str(r["数据库名"]), set()).add(str(r["数据源类型"]))
META_KEYS = {(str(r["数据库名"]), str(r["表名"]), str(r["字段英文名"])) for r in meta_rows}

# ---------- ③ ----------
b3 = openpyxl.load_workbook(io.BytesIO(blob(f"{TPL_DIR}/{F3}")), data_only=True)["变更申请明细"]
w3 = openpyxl.load_workbook(os.path.join(REPO, TPL_DIR, F3), data_only=True)["变更申请明细"]
all_ok &= chk("③行数", "数据行=127", w3.max_row - 1, w3.max_row == 128 and w3.max_column == 12)
b_vals = [w3.cell(r, 2).value for r in range(2, w3.max_row + 1)]
all_ok &= chk("D1-1", "*变更类型 127/127 == L4新增",
              f"{sum(1 for v in b_vals if v=='L4新增')}/{len(b_vals)}",
              all(v == "L4新增" for v in b_vals))
all_ok &= chk("D1-2", "*变更类型 127/127 ∈ 官方下拉（全量逐行）",
              f"{sum(1 for v in b_vals if v in DV)}/{len(b_vals)}",
              all(v in DV for v in b_vals))
ents3 = {(str(w3.cell(r, 3).value), str(w3.cell(r, 4).value),
          str(w3.cell(r, 5).value), str(w3.cell(r, 6).value)) for r in range(2, w3.max_row + 1)}
all_ok &= chk("③实体", "实体=80", len(ents3), len(ents3) == 80)
all_ok &= chk("③序号", "序号 1..127 连续",
              [w3.cell(r, 1).value for r in range(2, 3)],
              [w3.cell(r, 1).value for r in range(2, w3.max_row + 1)] == list(range(1, 128)))
diff3 = []
for r in range(2, 129):
    for c in range(1, 13):
        if c == 2:
            continue
        if b3.cell(r, c).value != w3.cell(r, c).value:
            diff3.append((r, c))
all_ok &= chk("③零旁损", "除 B 列外全单元格与 711ddd1 逐格相等", f"差异 {len(diff3)} 格", not diff3)

# ---------- ⑤ ----------
b5 = openpyxl.load_workbook(io.BytesIO(blob(f"{TPL_DIR}/{F5}")), data_only=True)["逻辑实体"]
w5wb = openpyxl.load_workbook(os.path.join(REPO, TPL_DIR, F5), data_only=True)
w5 = w5wb["逻辑实体"]
all_ok &= chk("D2-1a", "⑤列数=26", w5.max_column, w5.max_column == 26)
all_ok &= chk("D2-1b", "表头逐字==官方原件",
              "逐字相等" if [w5.cell(1, c).value for c in range(1, 27)] == HDR else "不等",
              [w5.cell(1, c).value for c in range(1, 27)] == HDR)
desc_got = [w5.cell(2, c).value for c in range(1, 27)]
desc_norm = ["" if v is None else v for v in DESC]
all_ok &= chk("D2-1c", "第2行列说明行==官方原件",
              "逐字相等" if [("" if v is None else v) for v in desc_got] == desc_norm else "不等",
              [("" if v is None else v) for v in desc_got] == desc_norm)
data_rows = w5.max_row - 2
all_ok &= chk("⑤行数", "数据行=5538（行 3-5540）", data_rows, data_rows == 5538)

rows5 = [[w5.cell(r, c).value for c in range(1, 27)] for r in range(3, w5.max_row + 1)]
rows5_base = [[b5.cell(r, c).value for c in range(1, 13)] for r in range(2, b5.max_row + 1)]
all_ok &= chk("⑤行数", "数据行数与基线相等（D3 未删行）", f"{len(rows5)}/{len(rows5_base)}",
              len(rows5) == len(rows5_base) == 5538)

imp, faith = [], 0
for i, r in enumerate(rows5_base):
    cn = str(r[8] or "").strip()
    en = str(r[9] or "").strip()
    if cn and en and cn == en:
        if cjk(en):
            faith += 1
        else:
            imp.append(i)
all_ok &= chk("D3-口径", "基线名称冒充=45／忠实转写=69", f"{len(imp)}/45, {faith}/69",
              len(imp) == 45 and faith == 69)
now_imp = [i for i, r in enumerate(rows5)
           if r[8] and r[9] and str(r[8]).strip() == str(r[9]).strip() and not cjk(r[9])]
all_ok &= chk("D3-1", "修后 中文名==英文名(英文) 行=0", len(now_imp), not now_imp)
all_ok &= chk("D3-2", "45 行数据属性中文名称=空",
              sum(1 for i in imp if rows5[i][8] in (None, "")), sum(1 for i in imp if rows5[i][8] in (None, "")) == 45)
# 非中文中文名列：仅允许「源 字段中名 原值即英文（忠实转写，§5.2 不阻断）」
meta_cn = {}
for m in meta_rows:
    meta_cn[(str(m["数据库名"]), str(m["表名"]), str(m["字段英文名"]))] = str(m["字段中名"] or "").strip()
noCJK = [i for i, r in enumerate(rows5) if r[8] not in (None, "") and not cjk(r[8])]
faithful = all(meta_cn.get((str(rows5[i][22]), str(rows5[i][24]), str(rows5[i][25])), None) == str(rows5[i][8]).strip()
               for i in noCJK)
all_ok &= chk("D3-3", "剩余非中文中文名列=37 且全部为源「字段中名」逐字忠实转写",
              f"{len(noCJK)} 行；忠实={faithful}", len(noCJK) == 37 and faithful)
faith_ok = all(rows5[i][8] == rows5_base[i][8] for i, r in enumerate(rows5_base)
               if str(r[8] or "").strip() == str(r[9] or "").strip() and cjk(r[9]))
all_ok &= chk("D3-4", "69 行忠实转写（中文名==中文英文名）原值保留", "逐字相等" if faith_ok else "被改", faith_ok)

# 列 1-7/8/10/11/12 逐格不变；列9 仅 45 行变空
diff5 = []
for i in range(len(rows5_base)):
    for c in list(range(0, 8)) + [9, 10, 11]:
        if rows5[i][c] != rows5_base[i][c]:
            diff5.append((i, c))
all_ok &= chk("⑤零旁损", "列1-8/10-12 与 711ddd1 逐格相等", f"差异 {len(diff5)} 格", not diff5)
c9chg = [i for i in range(len(rows5_base)) if rows5[i][8] != rows5_base[i][8]]
all_ok &= chk("⑤零旁损", "数据属性中文名称仅 45 行发生变化", f"变化 {len(c9chg)} 行", c9chg == imp)

# 13-21 空
c1321 = [(i, c) for i, r in enumerate(rows5) for c in range(12, 21) if r[c] not in (None, "")]
all_ok &= chk("D2-2a", "13-21 列（业务规则…数据安全分级）全空", len(c1321), not c1321)
# 24 空
c24 = [i for i, r in enumerate(rows5) if r[23] not in (None, "")]
all_ok &= chk("D2-2b", "24 模式 全空", len(c24), not c24)
# 22/23/25/26
for col, nm in [(21, "22 数据源类型"), (22, "23 数据库"), (24, "25 数据表"), (25, "26 字段")]:
    n = sum(1 for r in rows5 if r[col] not in (None, ""))
    all_ok &= chk("D2-2", f"{nm} 非空率", f"{n}/{len(rows5)} = {100*n/len(rows5):.4f}%", n == len(rows5))
type_ok = all(rows5[i][21] == next(iter(DB2TYPE[src_pair(rows5_base[i][7])[0]])) for i in range(len(rows5)))
all_ok &= chk("D2-2c", "22 数据源类型==元数据库→类型 逐行相等", "逐行相等" if type_ok else "不等", type_ok)
db_ok = all(str(rows5[i][22]) == src_pair(rows5_base[i][7])[0] for i in range(len(rows5)))
tb_ok = all(str(rows5[i][24]) == src_pair(rows5_base[i][7])[1] for i in range(len(rows5)))
all_ok &= chk("D2-2d", "23 数据库/25 数据表==来源备注解析 逐行", f"库{db_ok}/表{tb_ok}", db_ok and tb_ok)
join_ok = all((str(rows5[i][22]), str(rows5[i][24]), str(rows5[i][25])) in META_KEYS for i in range(len(rows5)))
fld_ok = all(str(rows5[i][25]) == str(rows5_base[i][9] or "").strip() for i in range(len(rows5)))
all_ok &= chk("D2-4", "26 字段 键级 join 元数据 命中率",
              f"{sum(1 for i in range(len(rows5)) if (str(rows5[i][22]),str(rows5[i][24]),str(rows5[i][25])) in META_KEYS)}/{len(rows5)}",
              join_ok and fld_ok)

# 实体/路径
def key(p, n):
    s = [x for x in str(p).split("/") if x]
    return (s[0], s[1], s[-1], n)


ents5 = {key(r[0], r[1]) for r in rows5}
all_ok &= chk("⑤实体", "实体=80 且 ==③实体集", f"{len(ents5)} 实体", len(ents5) == 80 and ents5 == ents3)
paths5 = sorted({str(r[0]) for r in rows5})
reg_wb = openpyxl.load_workbook(os.path.join(REPO, "04_知识/平台四目录/业务目录.xlsx"), read_only=True)
reg_ws = reg_wb["0"] if "0" in reg_wb.sheetnames else reg_wb[reg_wb.sheetnames[0]]
REG = set()
for row in reg_ws.iter_rows(values_only=True):
    if row[0]:
        REG.add(str(row[0]).replace("/业务数据目录/", ""))
leaf_ok = all(p in REG and not any(x.startswith(p + "/") for x in REG) for p in paths5)
all_ok &= chk("⑤路径", "路径 100% 在册且为叶级", f"{len(paths5)} 路径", leaf_ok)

# ---------- 暂缓清单 ----------
zr = list(csv.reader(io.StringIO(open(os.path.join(REPO, TDIR, "产物", ZAN), encoding="utf-8-sig").read())))
zbody = zr[1:]
all_ok &= chk("暂缓-1", "行数 187+45=232", len(zbody), len(zbody) == 232)
d3rows = [r for r in zbody if r[6].startswith("属性中文名缺失")]
all_ok &= chk("暂缓-2", "D3 登记 45 行（原因逐行落「属性中文名缺失·…」）", len(d3rows), len(d3rows) == 45)
ptr_ok = True
for r in d3rows:
    m = re.match(r"^C维持199表_元数据\.csv ([^.]+)\.(.+)\.(.+)$", r[7])
    if not m or (m.group(1), m.group(2), m.group(3)) not in META_KEYS:
        ptr_ok = False
all_ok &= chk("暂缓-3", "45 行来源指针全部可回源元数据键", "全部命中" if ptr_ok else "存在未命中", ptr_ok)

# ---------- 验收表其余项（④/范围） ----------
w4 = openpyxl.load_workbook(os.path.join(REPO, TPL_DIR, F4), data_only=True)
t4, f4 = w4["表基本信息"], w4["字段信息"]
all_ok &= chk("④", "表 142／字段 5,627", f"{t4.max_row-1}/{f4.max_row-1}",
              t4.max_row - 1 == 142 and f4.max_row - 1 == 5627)
keys = [(f4.cell(r, 1).value, f4.cell(r, 2).value) for r in range(2, f4.max_row + 1)]
all_ok &= chk("④键唯一", "(表名,字段名) 唯一 100%", f"{len(keys)}/{len(set(keys))}",
              len(keys) == len(set(keys)))
adj = openpyxl.load_workbook(os.path.join(REPO, TDIR, "输入/C维持199表_人工拍板清单_南山版.xlsx"), data_only=True).worksheets[0]
adj_keys = {(str(adj.cell(r, 2).value), str(adj.cell(r, 3).value)) for r in range(2, adj.max_row + 1)}
t4keys = {(str(t4.cell(r, 3).value), str(t4.cell(r, 4).value)) for r in range(2, t4.max_row + 1)}
all_ok &= chk("范围-正", "④ ⊆ 清单 199，超范围 0", len(t4keys - adj_keys) if adj_keys else "n/a",
              not (t4keys - adj_keys))
zan_tables = {(r[1], r[2]) for r in zbody if r[0] == "表"}
all_ok &= chk("范围-反", "④ 缺 57 表全在暂缓清单", f"{len(adj_keys - t4keys)} 缺 / {len(adj_keys-t4keys-zan_tables)} 无据",
              len(adj_keys - t4keys) == 57 and not (adj_keys - t4keys - zan_tables))

# ---------- 输出 ----------
os.makedirs(os.path.join(REPO, TDIR, "审计"), exist_ok=True)
with open(os.path.join(REPO, TDIR, "审计", "S9修复2_断言结果_MUL117.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["检查项", "断言", "实测", "结论"])
    w.writerows(RESULTS)
n_fail = sum(1 for r in RESULTS if r[3] == "FAIL")
print(f"\n断言 {len(RESULTS)} 项：PASS {len(RESULTS)-n_fail}／FAIL {n_fail}")
sys.exit(1 if n_fail else 0)
