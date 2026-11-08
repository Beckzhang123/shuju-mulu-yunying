#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-117 · C维持199表 S9 复检第②轮修复构建（D1/D2/D3）

基线（只读 git blob ⇒ 重跑字节级幂等）：交付 711ddd1
输入：输入/C维持199表_元数据.csv（基线 95fa003；711ddd1 树内同）
官方原件：04_知识/官方模板原件/逻辑实体导入模板_20261102141357.xlsx（md5 9e20b223）
规则：qc-template@1e3b9fd §4.4.1 F6；bdc-template-filling@800a347 §⑤/§1.5-1

只重出 ③/⑤/暂缓清单；①/②/④ 零改动（断言脚本核 md5）。
复跑：python3 "20261109_C维持199表全流程/审计/S9修复2_构建_MUL117.py"
"""
import io, os, re, csv, zipfile, subprocess, hashlib
from datetime import datetime

import openpyxl
from openpyxl.styles import Font, PatternFill

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
TPL_DIR = f"{TDIR}/产物/四模板"
AUD_DIR = f"{TDIR}/审计"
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

OFFICIAL = "04_知识/官方模板原件/逻辑实体导入模板_20261102141357.xlsx"
OFFICIAL_MD5 = "9e20b2236a7767c675ac381d21bf05f9"

HEADER_FILL = PatternFill("solid", fgColor="00DDEBF7")
HEADER_FONT = Font(bold=True)
FIXED_TS = datetime(2026, 11, 8, 0, 0, 0)


def git_blob(rel):
    return subprocess.run(["git", "-C", REPO, "show", f"{BASE_COMMIT}:{rel}"],
                          capture_output=True, check=True).stdout


def md5(b):
    return hashlib.md5(b).hexdigest()


def cjk(s):
    return bool(re.search(r"[一-鿿]", str(s or "")))


def src_pair(note):
    """来源备注 → (库, 表)。兼容尾部「｜…」注记（F8 留痕）。"""
    s = str(note or "").split("｜")[0].strip()
    m = re.match(r"^来源\s+([^.]+)\.(.+)$", s)
    assert m, f"来源备注不可解析：{note!r}"
    return m.group(1), m.group(2).strip()


def normalize_zip(raw):
    """固定 zip 条目时间戳与 docProps/core.xml 的 dcterms:modified，保证重跑字节幂等。"""
    src = zipfile.ZipFile(io.BytesIO(raw))
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as dst:
        for it in src.infolist():
            data = src.read(it.filename)
            if it.filename == "docProps/core.xml":
                data = re.sub(
                    rb"<dcterms:modified[^>]*>[^<]*</dcterms:modified>",
                    b'<dcterms:modified xmlns:dcterms="http://purl.org/dc/terms/" '
                    b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                    b'xsi:type="dcterms:W3CDTF">2026-11-08T00:00:00Z</dcterms:modified>',
                    data)
            zi = zipfile.ZipInfo(it.filename, date_time=(2026, 11, 8, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = it.external_attr
            dst.writestr(zi, data)
    return bio.getvalue()


def save_det(wb):
    wb.properties.created = FIXED_TS
    wb.properties.modified = FIXED_TS
    wb.properties.creator = "fix-runner"
    wb.properties.lastModifiedBy = "fix-runner"
    bio = io.BytesIO()
    wb.save(bio)
    return normalize_zip(bio.getvalue())


# ============================ 基线 ============================
blobs = {n: git_blob(f"{TPL_DIR}/{n}" if n != ZAN else f"{TDIR}/产物/{n}") for n in BASE_MD5}
print(f"基线 = {BASE_COMMIT}")
for n, b in blobs.items():
    got = md5(b)
    print(f"  {n}  {got}  {'OK' if got == BASE_MD5[n] else 'MISMATCH'}")
    assert got == BASE_MD5[n], f"基线漂移：{n}"

with open(os.path.join(REPO, OFFICIAL), "rb") as fh:
    off_raw = fh.read()
assert md5(off_raw) == OFFICIAL_MD5, "官方原件漂移"
off_wb = openpyxl.load_workbook(io.BytesIO(off_raw))
off_ws = off_wb["逻辑实体"]
HDR = [off_ws.cell(1, c).value for c in range(1, off_ws.max_column + 1)]
DESC = [off_ws.cell(2, c).value for c in range(1, off_ws.max_column + 1)]
assert len(HDR) == 26 and off_ws.max_column == 26, (len(HDR), off_ws.max_column)
print(f"官方原件 26 列表头/说明行已读入（md5 {OFFICIAL_MD5}）")

# 元数据：库→数据源类型（须逐库唯一）+ (库,表,字段) 键集
meta_text = git_blob(f"{TDIR}/输入/C维持199表_元数据.csv").decode("utf-8-sig")
meta_rows = list(csv.DictReader(io.StringIO(meta_text)))
db_types = {}
cn_by_key = {}
for r in meta_rows:
    db_types.setdefault(str(r["数据库名"]), set()).add(str(r["数据源类型"]))
    cn_by_key.setdefault((str(r["数据库名"]), str(r["表名"]), str(r["字段英文名"])),
                         str(r["字段中名"] or "").strip())
for db, ts in sorted(db_types.items()):
    assert len(ts) == 1, f"库 {db} 数据源类型不唯一：{ts}"
DB2TYPE = {db: next(iter(ts)) for db, ts in db_types.items()}
META_KEYS = {(str(r["数据库名"]), str(r["表名"]), str(r["字段英文名"])) for r in meta_rows}
print(f"元数据 {len(meta_rows)} 行；库→类型 {len(DB2TYPE)} 库全唯一；唯一键 {len(META_KEYS)}")

# ============================ ③ D1 ============================
wb3 = openpyxl.load_workbook(io.BytesIO(blobs[F3]))
ws3 = wb3["变更申请明细"]
assert (ws3.max_row, ws3.max_column) == (128, 12), (ws3.max_row, ws3.max_column)
n_d1 = 0
for r in range(2, ws3.max_row + 1):
    assert ws3.cell(r, 2).value == "新增L4", (r, ws3.cell(r, 2).value)
    ws3.cell(r, 2).value = "L4新增"
    n_d1 += 1
assert n_d1 == 127, n_d1
out3 = save_det(wb3)
print(f"③ D1：*变更类型 新增L4→L4新增 {n_d1} 行（Excel 行 2-{ws3.max_row}）")

# ============================ ⑤ D2/D3 ============================
wb5 = openpyxl.load_workbook(io.BytesIO(blobs[F5]))
ws5 = wb5["逻辑实体"]
assert ws5.max_column == 12, ws5.max_column
data5 = [[ws5.cell(r, c).value for c in range(1, 13)] for r in range(2, ws5.max_row + 1)]
assert len(data5) == 5538, len(data5)

imp_idx = []
faith = 0
for i, row in enumerate(data5):
    cn = str(row[8] or "").strip()
    en = str(row[9] or "").strip()
    if cn and en and cn == en:
        if cjk(en):
            faith += 1                    # 英文名列本身是中文：忠实转写，保留
        else:
            imp_idx.append(i)             # 名称冒充：中文名列填英文
assert len(imp_idx) == 45, len(imp_idx)
assert faith == 69, faith
imp_set = set(imp_idx)
print(f"⑤ D3：名称冒充 {len(imp_idx)} 行；忠实转写（英文名本身为中文）{faith} 行保留")

out5 = openpyxl.Workbook()
ws = out5.active
ws.title = "逻辑实体"
ws.append(HDR)
ws.append(DESC)                            # 第 2 行列说明行（按官方原件照抄）
fill_stats = {"type": 0, "db": 0, "table": 0, "field": 0}
db_used = set()
for i, row in enumerate(data5):
    db, tb = src_pair(row[7])
    en = str(row[9] or "").strip()
    assert db in DB2TYPE, f"库不在元数据：{db}"
    assert (db, tb, en) in META_KEYS, f"元数据键未命中：{(db, tb, en)}"
    db_used.add(db)
    vals = list(row[:12])
    if i in imp_set:
        vals[8] = None                     # 数据属性中文名称置空（禁名称冒充）
    vals += [None] * 9                     # 13-21：业务规则…数据安全分级，源无值留空
    vals += [DB2TYPE[db], db, None, tb, en]  # 22-26：物理定位（24 模式留空）
    ws.append(vals)
    fill_stats["type"] += 1
    fill_stats["db"] += 1
    fill_stats["table"] += 1
    fill_stats["field"] += 1
for c in ws[1]:
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
ws.freeze_panes = "A3"
assert ws.max_column == 26 and ws.max_row == 5540, (ws.max_row, ws.max_column)
out5_bytes = save_det(out5)
print(f"⑤ D2：列 12→26；数据行 {len(data5)}（行 3-{ws.max_row}）；"
      f"22/23/25/26 回填 {fill_stats}；22 列类型取值 {sorted(set(DB2TYPE[d] for d in db_used))}")

# ============================ 暂缓清单 ============================
zan_rows = list(csv.reader(io.StringIO(blobs[ZAN].decode("utf-8-sig"))))
assert zan_rows[0] == ["层级", "库", "表", "字段", "中文名", "批次", "原因", "来源指针"], zan_rows[0]
zan_body = zan_rows[1:]
assert len(zan_body) == 187, len(zan_body)

d3_detail = []
d3_reason = {}
for i in sorted(imp_idx):
    row = data5[i]
    db, tb = src_pair(row[7])
    en = str(row[9] or "").strip()
    mcn = cn_by_key.get((db, tb, en), "")
    reason = ("属性中文名缺失·源值为英文名（名称冒充）" if mcn and not cjk(mcn)
              else "属性中文名缺失·源无值")
    d3_reason[i] = reason
    zan_body.append(["字段", db, tb, en, "", "", reason,
                     f"C维持199表_元数据.csv {db}.{tb}.{en}"])
    ent_rows = sum(1 for j, r in enumerate(data5) if str(r[1]) == str(row[1]))
    ent_imp = sum(1 for j in imp_idx if str(data5[j][1]) == str(row[1]))
    d3_detail.append([i + 2, i + 3, row[0], row[1], row[3], en,
                      row[8], "", row[7], len(zan_body) + 1, reason, mcn,
                      "是" if ent_imp == ent_rows else "否（实体尚余中文名属性行）"])
assert len(d3_detail) == 45
print(f"暂缓清单 187 → {len(zan_body)} 行（D3 +45）；实体整转暂缓 {sum(1 for x in d3_detail if x[12]=='是')} 个")
print(f"D3 原因分解：源无值 {sum(1 for x in d3_detail if x[10].endswith('源无值'))}／"
      f"源值为英文名 {sum(1 for x in d3_detail if '英文名' in x[10])}")

zan_text = io.StringIO()
w = csv.writer(zan_text)
w.writerow(["层级", "库", "表", "字段", "中文名", "批次", "原因", "来源指针"])
w.writerows(zan_body)
zan_bytes = ("﻿" + zan_text.getvalue()).encode("utf-8")

# ============================ 写出 ============================
for name, b in [(F3, out3), (F5, out5_bytes)]:
    with open(os.path.join(REPO, TPL_DIR, name), "wb") as fh:
        fh.write(b)
with open(os.path.join(REPO, TDIR, "产物", ZAN), "wb") as fh:
    fh.write(zan_bytes)

# 修复记录（每条带前后值＋字段证据）
rec = [
    ["D1", "③变更申请明细",
     "*变更类型 127/127 = 新增L4（不在官方下拉）",
     "*变更类型 127/127 = L4新增（∈官方下拉）",
     "全量逐行改值（Excel 行 2-128，127 行；动作列语义未变，属改值面非改位）",
     "业务目录L4L5变更申请模版.xlsx B2:B500 数据验证 formula1=\"L4新增,L4下架,L4合并,L5新增,L5下架\"；逐行前后值见断言结果"],
    ["D2-1", "⑤逻辑实体",
     "12 列；无第 2 行列说明行",
     "26 列；第 2 行列说明行按官方原件照抄；数据行 3-5540",
     "补列头 13-26＋插入官方列说明行",
     "逻辑实体导入模板_20261102141357.xlsx 26 列表头与第 2 行说明（md5 9e20b223）；qc-template §4.4.1 F6"],
    ["D2-2", "⑤逻辑实体",
     "22 数据源类型／23 数据库／25 数据表 整列不存在",
     "22=5538/5538；23=5538/5538；25=5538/5538（非空率 100%）",
     "来源备注解析 <库>.<表>；22 取元数据 数据库名→数据源类型 唯一映射",
     "⑤来源备注逐行「来源 <库>.<表>」；元数据 数据库名→数据源类型 18/18 库唯一"],
    ["D2-3", "⑤逻辑实体",
     "24 模式 列不存在",
     "24 模式 全空（5538 行）",
     "源无 Schema 信息，按口径留空",
     "SKILL §⑤；财务域 ⑤ 同口径（20,375 行第 24 列全空）"],
    ["D2-4", "⑤逻辑实体",
     "26 字段 列不存在",
     "26=5538/5538（回填率 100.0000%）",
     "来源备注表名＋数据属性英文名称 键级 join 元数据",
     "元数据 (数据库名,表名,字段英文名) 命中 5538/5538，未命中 0"],
    ["D3", "⑤逻辑实体",
     "数据属性中文名称==数据属性英文名称 且英文名不含中文：45 行",
     "45 行中文名称置空；暂缓清单登记 45 行（源无值 35／源值本身为英文名 10）；实体 80→80（无实体整转暂缓）",
     "45 行逐行置空＋暂缓登记（原因：属性中文名缺失·源无值／源值为英文名）",
     "bdc-template-filling §1.5-1；元数据 (库,表,字段) 键级 字段中名：空 35／逐字=英文名 10；逐行明细见 修复明细_D3_名称冒充45行.csv"],
]
with open(os.path.join(REPO, AUD_DIR, "修复记录_MUL117_C维持199.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["FAIL", "件/sheet", "修前值", "修后值", "动作", "字段证据"])
    w.writerows(rec)

with open(os.path.join(REPO, AUD_DIR, "修复明细_D3_名称冒充45行.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["修前行号", "修后行号", "所属目录", "逻辑实体名称", "逻辑属性名称",
                "数据属性英文名称", "修前数据属性中文名称", "修后数据属性中文名称",
                "来源备注", "暂缓清单行号", "暂缓原因", "元数据字段中名（源值）",
                "实体是否整转暂缓"])
    w.writerows(d3_detail)

print("\n输出 md5：")
for name, b in [(F3, out3), (F5, out5_bytes), (ZAN, zan_bytes)]:
    print(f"  {name}  {md5(b)}")
print("\n完成。")
