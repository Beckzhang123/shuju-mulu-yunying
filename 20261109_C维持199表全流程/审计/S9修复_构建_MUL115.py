#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-115 · C维持199表 S9 修复重出（14 FAIL 全量修复）

基线（只读 git blob ⇒ 重跑零变更）：交付 6e7b9e5；清单/元数据 95fa003；
L3 上游 46fb8a4；规则 K21@1922321 §R-A21；qc-template@1e3b9fd §5.1/§5.2；bdc-template-filling@800a347。

复跑：python3 "20261109_C维持199表全流程/审计/S9修复_构建_MUL115.py"
"""
import io, os, re, csv, sys, zipfile, subprocess, hashlib, collections
from datetime import datetime

import openpyxl
from openpyxl.styles import Font, PatternFill
import pandas as pd

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
BASE_COMMIT = "6e7b9e5"
TPL_DIR = f"{TDIR}/产物/四模板"
AUD_DIR = f"{TDIR}/审计"

F1 = "①数据资产盘点_输入_C维持199.xlsx"
F2 = "②L3变更申请_C维持199.xlsx"
F3 = "③L4L5变更申请_C维持199.xlsx"
F4 = "④业务表挂载目录输入_C维持199.xlsx"
F5 = "⑤逻辑实体导入_L4新增_C维持199.xlsx"
FILES = [F1, F2, F3, F4, F5]

BASE_MD5 = {
    F1: "e34ce75dc1a8cac553b4b17a781674f8",
    F2: "36750094999d8332487e553018361019",
    F3: "de17eaa6580cf6fcae7811f10db7ea7c",
    F4: "962eb79fc7a34b8331366f17213c82ae",
    F5: "57cd1deb89ceb500fcf1fb422ef84d5f",
}

EXCLUDED_BATCHES = ("维持C暂缓", "约访谈")
F10_TABLES = ["nc_managing_city", "nc_org_orgs"]
F10_ENTITIES = ["管理城市信息", "项目组织信息"]
PATH_FIX = {"首页商品投放信息": "零售/门店运营/门店营运管理/货架陈列"}
FOREIGN_SPLIT = {                                   # 来源表 → (实体名, ⑤目录)
    "STA_DATA_FOREIGN_FEE": ("对外销售成本信息", "零售/门店运营/门店事务/销售日结"),
    "STA_SOURCE_FOREIGN_FEE": ("对外销售成本核算信息", "财务管理/费用管理/费用凭证"),
}
L2_FIX = {"箱号工厂归属信息": ("生产制造", "生产标签")}
NOTE_FIX = {"箱号工厂归属信息": ("生产制造/条码管理", "生产制造/生产标签")}
UNKNOWN_TYPE = "未知"

HEADER_FILL = PatternFill("solid", fgColor="00DDEBF7")
HEADER_FONT = Font(bold=True)
FIXED_TS = datetime(2026, 11, 8, 0, 0, 0)


def git_blob(rel):
    return subprocess.run(["git", "-C", REPO, "show", f"{BASE_COMMIT}:{rel}"],
                          capture_output=True, check=True).stdout


def xls(bio, sheet=0):
    return pd.read_excel(io.BytesIO(bio), sheet_name=sheet, dtype=object)


def md5(b):
    return hashlib.md5(b).hexdigest()


def is_blank(s):
    return s is None or str(s).strip().lower() in ("", "nan", "none")


def q_comment(s):
    if is_blank(s):
        return 0
    return 2 if re.search(r"[一-鿿]", str(s)) else 1


def src_pair(note):
    m = re.match(r"^来源\s+([^.]+)\.(.+?)(?:｜|$)", str(note).strip())
    return (m.group(1), m.group(2)) if m else ("", "")


# ============================ 基线 ============================
base = {n: git_blob(f"{TPL_DIR}/{n}") for n in FILES}
print("基线 md5：")
for n in FILES:
    got = md5(base[n])
    print(f"  {n}  {got}  {'OK' if got == BASE_MD5[n] else 'MISMATCH'}")
    assert got == BASE_MD5[n], f"基线漂移：{n}"

adj = pd.read_excel(io.BytesIO(git_blob(f"{TDIR}/输入/C维持199表_人工拍板清单_南山版.xlsx")), dtype=object)
meta = pd.read_csv(io.BytesIO(git_blob(f"{TDIR}/输入/C维持199表_元数据.csv")),
                   dtype=object, keep_default_na=False)
b1 = xls(base[F1])
b2_det = xls(base[F2], "L3变更申请明细")
b3 = xls(base[F3], "变更申请明细")
b4t = xls(base[F4], "表基本信息")
b4f = xls(base[F4], "字段信息")
b5 = xls(base[F5], "逻辑实体")
assert (len(adj), len(meta), len(b1), len(b2_det), len(b3), len(b4t), len(b4f), len(b5)) \
    == (199, 15602, 20, 1, 165, 199, 15602, 6012)

reg = pd.read_excel(os.path.join(REPO, "04_知识/平台四目录/业务目录.xlsx"), dtype=object)
reg["_p"] = reg["*所属目录"].astype(str).str.replace("^/业务数据目录/", "", regex=True)
REG_PATHS = set(reg["_p"].unique())
REG_ENT = set(reg["*逻辑实体名称"].astype(str).str.strip())


def is_leaf(p):
    return p in REG_PATHS and not any(x.startswith(p + "/") for x in REG_PATHS)


ENT3, TAB3 = "L4逻辑实体名称", "物理表名"

# ============================ 修复面 ============================
adj["_k"] = list(zip(adj["库名"].astype(str), adj["表英文名"].astype(str)))
batch_of = dict(zip(adj["_k"], adj["所属批次"].astype(str)))
cn_of = dict(zip(adj["_k"], adj["表中文名"].astype(str)))
EXC_KEYS = sorted({k for k, b in batch_of.items() if b in EXCLUDED_BATCHES})
EXC_TABLES = {t for _, t in EXC_KEYS}
F10_KEYS = [(str(r["库名"]), str(r["表英文名"])) for _, r in adj.iterrows()
            if str(r["表英文名"]) in F10_TABLES]
DROP_TABLES = EXC_TABLES | set(F10_TABLES)
KEEP_KEYS = [k for k in adj["_k"] if k not in set(EXC_KEYS) and k not in set(F10_KEYS)]
print(f"\nF1 {len(EXC_KEYS)} 键/{len(EXC_TABLES)} 表名；F10 {len(F10_KEYS)} 键")

f1_ents = set(b3.loc[b3[TAB3].isin(EXC_TABLES), ENT3])
assert len(f1_ents) == 23
for e in f1_ents:
    assert set(b3.loc[b3[ENT3] == e, TAB3]) <= EXC_TABLES, e        # 零旁损
print(f"F1 带走实体 {len(f1_ents)}（与保留表零交叉）")

# ============================ ① ============================
cnt = collections.Counter(db for db, _ in KEEP_KEYS)
d1 = b1.copy()
d1["表数量"] = d1["数据库名"].astype(str).map(cnt).fillna(0).astype(int)
d1 = d1[d1["表数量"] > 0].copy()
d1["序号"] = range(1, len(d1) + 1)
print(f"① {len(b1)} 库/{int(b1['表数量'].sum())} 表 → {len(d1)} 库/{int(d1['表数量'].sum())} 表")

# ============================ ② ============================
d2 = b2_det.iloc[0:0].copy()
d2_note = pd.DataFrame([
    ["输入", "C维持199表清单（南山版）"],
    ["表数（源集）", 199],
    ["处置类分布", "T1 报告数据 137 / NORMAL 52 / T2 规则配置 10 / EXCLUDE 0"],
    ["交付面表数", int(sum(cnt.values()))],
    ["L3新增", "0（按 R-A21 四分类：T1/T2 不建 L3、走挂靠；0 新增仅在本表以文字表述，数据区留空不填占位行）"],
    ["新建L4", f"{len(set(b3[ENT3]) - f1_ents - set(F10_ENTITIES)) + 1} 个实体（F1 出 23、F10 出 2、F3 拆分 +1）"],
    ["暂缓（表级）", f"{len(EXC_KEYS)} 键（维持C暂缓 47 + 约访谈 8）+ F10 {len(F10_KEYS)}"],
    ["暂缓（字段级）", "F6 空注释 + F11 中文名缺失，见 产物/暂缓清单_C维持199.csv"],
], columns=["项目", "说明"])
print(f"② 数据区 {len(b2_det)} → {len(d2)} 行")

# ============================ ③ ============================
d3 = b3[~b3[TAB3].astype(str).isin(EXC_TABLES)].copy()
d3 = d3[~d3[ENT3].isin(F10_ENTITIES)].copy()

split_rows = []
for i in d3.index:
    if str(d3.at[i, ENT3]) != "对外销售成本信息":
        continue
    src = str(d3.at[i, TAB3])
    if src == "STA_SOURCE_FOREIGN_FEE":
        split_rows.append(i)
for i in split_rows:
    newent, _ = FOREIGN_SPLIT["STA_SOURCE_FOREIGN_FEE"]
    old = str(d3.at[i, ENT3])
    d3.at[i, ENT3] = newent
    d3.at[i, "*变更原因说明"] = (
        f"{d3.at[i, '*变更原因说明']}；F3 按来源表拆分：STA_SOURCE_FOREIGN_FEE 上游 L3 结论"
        f"@46fb8a4 ＝ 费用凭证（财务管理/费用管理），与 STA_DATA_FOREIGN_FEE（零售/门店运营/销售日结）"
        f"属不同来源口径，故另立实体「{newent}」；「{old}」保留给 STA_DATA_FOREIGN_FEE")

n_l2 = 0
for i in d3.index[d3[ENT3].isin(L2_FIX)]:
    l1, l2 = L2_FIX[d3.at[i, ENT3]]
    assert str(d3.at[i, "*L1数据域"]) == l1
    if str(d3.at[i, "*L2数据主题"]) != l2:
        d3.at[i, "*L2数据主题"] = l2
        n_l2 += 1

# F8 R-N4 留痕（③ 变更原因说明）
N4 = ("R-N4 判不同概念：在册同名位于 零售/电商运营/电商商品档案/品牌配置（电商），"
      "L1/L3/属性集三项不符；上游通道 T2 只建L4@46fb8a4")
n8_3 = 0
for i in d3.index[d3[ENT3] == "品牌信息"]:
    d3.at[i, "*变更原因说明"] = f"{d3.at[i, '*变更原因说明']}；{N4}"
    n8_3 += 1
d3["*序号"] = range(1, len(d3) + 1)
print(f"③ {len(b3)} → {len(d3)} 行/{d3[ENT3].nunique()} 实体（拆分 {len(split_rows)} 行、L2 修正 {n_l2} 行、F8 注记 {n8_3} 行）")
assert len(d3) == 127 and d3[ENT3].nunique() == 80, (len(d3), d3[ENT3].nunique())

# ============================ ④ ============================
d4t = b4t[~b4t["表名"].astype(str).isin(DROP_TABLES)].copy()
# F3-3 / F7 备注归属修正（F7 的「目标L3=待定」行随 F1 出，此处仅修 L2）
for i in d4t.index:
    note = "" if is_blank(d4t.at[i, "备注"]) else str(d4t.at[i, "备注"])
    for old, new in NOTE_FIX.values():
        note = note.replace(f"归属={old}", f"归属={new}")
    d4t.at[i, "备注"] = note
d4t["序号"] = range(1, len(d4t) + 1)

d4f = b4f[~b4f["所属表名"].astype(str).isin(EXC_TABLES)].copy()
n_f1 = len(d4f)
d4f["_ord"] = range(len(d4f))
d4f["_q"] = d4f["字段注释"].map(q_comment)

diff_keys = collections.Counter()
for (t, f), g in d4f.groupby(["所属表名", "字段名"], dropna=False):
    if len(g) > 1 and g.drop(columns=["_ord", "_q"]).drop_duplicates().shape[0] > 1:
        diff_keys[str(t)] += 1

d4f = (d4f.sort_values(["所属表名", "字段名", "_q", "_ord"],
                       ascending=[True, True, False, True])
          .drop_duplicates(["所属表名", "字段名"], keep="first"))
n_dedup = len(d4f)
d4f = d4f[~d4f["所属表名"].astype(str).isin(F10_TABLES)].copy()
n_f10 = len(d4f)
n_type = int((d4f["字段类型"].astype(str) != UNKNOWN_TYPE).sum())
d4f["字段类型"] = UNKNOWN_TYPE
blank_mask = d4f["字段注释"].map(is_blank)
f6_rows = d4f[blank_mask].copy()
d4f = d4f[~blank_mask].copy()
d4f = d4f.drop(columns=["_ord", "_q"]).reset_index(drop=True)

for t, n in sorted(diff_keys.items()):
    m = d4t["表名"].astype(str) == t
    for i in d4t.index[m]:
        old = "" if is_blank(d4t.at[i, "备注"]) else str(d4t.at[i, "备注"])
        d4t.at[i, "备注"] = (f"{old}｜F2 跨库同名差异留痕：{n} 键" if old else f"F2 跨库同名差异留痕：{n} 键")
print(f"④ 表 {len(b4t)} → {len(d4t)}；字段 {len(b4f)} → F1 {n_f1} → 去重 {n_dedup} → F10 {n_f10} "
      f"→ F6 −{len(f6_rows)} = {len(d4f)}（F9 改类型 {n_type} 行）")
assert len(d4t) == 142 and len(d4f) == 5627, (len(d4t), len(d4f))

# ============================ ⑤ ============================
d5 = b5[~b5["*逻辑实体名称"].isin(f1_ents)].copy()
d5 = d5[~d5["*逻辑实体名称"].isin(F10_ENTITIES)].copy()
d5["_src"] = d5["来源备注"].map(lambda s: src_pair(s)[1])

split_n = collections.Counter()
for i in d5.index:
    e = str(d5.at[i, "*逻辑实体名称"])
    src = d5.at[i, "_src"]
    if e == "对外销售成本信息" and src in FOREIGN_SPLIT:
        newent, newpath = FOREIGN_SPLIT[src]
        if newent != e:
            d5.at[i, "*逻辑实体名称"] = newent
            split_n[newent] += 1
        d5.at[i, "*所属目录"] = newpath

n_path = 0
for e, p in PATH_FIX.items():
    m = d5["*逻辑实体名称"] == e
    assert m.any(), e
    if (d5.loc[m, "*所属目录"].astype(str) != p).any():
        d5.loc[m, "*所属目录"] = p
        n_path += 1

m8 = d5["*逻辑实体名称"] == "品牌信息"
n8 = int(m8.sum())
for i in d5.index[m8]:
    d5.at[i, "来源备注"] = f"{d5.at[i, '来源备注']}｜{N4}"
d5 = d5.drop(columns=["_src"]).reset_index(drop=True)
print(f"⑤ {len(b5)} → {len(d5)} 行/{d5['*逻辑实体名称'].nunique()} 实体"
      f"（拆分 {dict(split_n)}；路径回填 {n_path}；F8 {n8} 行）")
assert len(d5) == 5538 and d5["*逻辑实体名称"].nunique() == 80

# ============================ 暂缓清单 ============================
zan = []
for db, t in EXC_KEYS:
    b = batch_of[(db, t)]
    why = ("输入建议：可先不挂／证据弱（C档）；human-adjudication-list §7「维持C不入④」"
           if b == "维持C暂缓" else "L3 未定（环节5 结论为空／T0 待访谈），目标L3 未落")
    zan.append(["表", db, t, "", cn_of[(db, t)], b, why,
                f"C维持199表_人工拍板清单_南山版.xlsx 批次={b}"])
for db, t in F10_KEYS:
    zan.append(["表", db, t, "", cn_of[(db, t)], batch_of[(db, t)],
                "疑似 1:1 映射，建议评估合并（bdc-template-filling §1.7-2：单表且 L5 属性≤7）",
                "③ 物理表数=1 且 ⑤ 属性行≤7（bdc §1.7-2）"])
for _, r in f6_rows.iterrows():
    zan.append(["字段", "", str(r["所属表名"]), str(r["字段名"]), "", "",
                "字段注释无源·S8-T5（源「字段中名」为空，禁名称冒充）",
                f"C维持199表_元数据.csv {r['所属表名']}.{r['字段名']}"])

d5_key = set(zip(d5["来源备注"].map(lambda s: src_pair(s)[0]),
                 d5["来源备注"].map(lambda s: src_pair(s)[1]),
                 d5["数据属性英文名称"].astype(str)))
ent_cn = {e: set(g["数据属性中文名称"].astype(str)) for e, g in d5.groupby("*逻辑实体名称")}
d3_ent = collections.defaultdict(set)
for _, r in d3.iterrows():
    d3_ent[str(r[TAB3])].add(str(r[ENT3]))
meta_r = meta[~meta["表名"].astype(str).isin(DROP_TABLES)]
meta_u = meta_r.drop_duplicates(["数据库名", "表名", "字段英文名"])
ent_eng = {e: set(g["数据属性英文名称"].astype(str)) for e, g in d5.groupby("*逻辑实体名称")}
f11 = []
bucket = collections.Counter()
for _, r in meta_u.iterrows():
    db, tb, fld = str(r["数据库名"]), str(r["表名"]), str(r["字段英文名"])
    fs = fld.strip()
    if (db, tb, fs) in d5_key:
        bucket["entered"] += 1
        continue
    if fs.lower() in ("", "nan"):
        bucket["字段英文名缺失"] += 1
        f11.append([db, tb, "", "字段英文名缺失·源无值"])
        continue
    ents = d3_ent.get(tb)
    if not ents:
        bucket["沿用存量L3自动挂载·不建新实体"] += 1
        continue
    if any(fs in ent_eng.get(e, ()) for e in ents):
        bucket["同实体已有同英文字段·中文名实例差异"] += 1
        continue
    cn = "" if is_blank(r["字段中名"]) else str(r["字段中名"]).strip()
    if not cn:
        bucket["字段中文名缺失"] += 1
        f11.append([db, tb, fs, "字段中文名缺失·源无值"])
    elif any(cn in ent_cn.get(e, ()) for e in ents):
        bucket["中文名重复·合理去重"] += 1
    else:
        bucket["实例独有字段未入⑤"] += 1
        f11.append([db, tb, fs, "实例独有字段未入⑤（源中文名在实体中无对应）"])
for db, tb, fld, why in f11:
    zan.append(["字段", db, tb, fld, "", "", why,
                f"C维持199表_元数据.csv {db}.{tb}.{fld}"])
print(f"暂缓清单 {len(zan)} 行 = F1 {len(EXC_KEYS)} + F10 {len(F10_KEYS)} + F6 {len(f6_rows)} + F11 {len(f11)}")
print(f"F11 分解（源唯一键 {len(meta_u)}）：")
for k, v in bucket.most_common():
    print(f"    {k}: {v}")
assert sum(bucket.values()) == len(meta_u)
assert bucket["entered"] == len(d5) == 5538, (bucket["entered"], len(d5))
assert len(f11) == bucket["实例独有字段未入⑤"] + bucket["字段中文名缺失"] + bucket["字段英文名缺失"]

# ============================ 写出 ============================
def write_sheet(ws, df):
    ws.append(list(df.columns))
    for c in ws[1]:
        c.font = HEADER_FONT
        c.fill = HEADER_FILL
    for row in df.itertuples(index=False):
        ws.append([None if is_blank(v) else v for v in row])
    ws.freeze_panes = "A2"


def normalize_zip(raw):
    """固定 zip 条目时间戳 + docProps/core.xml 的 dcterms:modified，保证重跑字节幂等
    （openpyxl 在 save 时会把当前时刻写进 dcterms:modified，且 zip 条目带当前时间）。"""
    src = zipfile.ZipFile(io.BytesIO(raw))
    bio = io.BytesIO()
    with zipfile.ZipFile(bio, "w", zipfile.ZIP_DEFLATED) as dst:
        for it in src.infolist():
            data = src.read(it.filename)
            if it.filename == "docProps/core.xml":
                data = re.sub(rb"<dcterms:modified[^>]*>[^<]*</dcterms:modified>",
                              b'<dcterms:modified xmlns:dcterms="http://purl.org/dc/terms/" '
                              b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                              b'xsi:type="dcterms:W3CDTF">2026-11-08T00:00:00Z</dcterms:modified>',
                              data)
            zi = zipfile.ZipInfo(it.filename, date_time=(2026, 11, 8, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = it.external_attr
            dst.writestr(zi, data)
    return bio.getvalue()


out_bytes = {}
for name, sheets in [
    (F1, [("数据源概要", d1)]),
    (F2, [("L3变更申请明细", d2), ("情况说明", d2_note)]),
    (F3, [("变更申请明细", d3)]),
    (F4, [("表基本信息", d4t), ("字段信息", d4f)]),
    (F5, [("逻辑实体", d5)]),
]:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sn, df in sheets:
        write_sheet(wb.create_sheet(sn), df)
    # 固定文档属性 ⇒ 重跑字节级幂等（openpyxl 默认写当前时间戳）
    wb.properties.created = FIXED_TS
    wb.properties.modified = FIXED_TS
    wb.properties.creator = "fix-runner"
    wb.properties.lastModifiedBy = "fix-runner"
    bio = io.BytesIO()
    wb.save(bio)
    out_bytes[name] = normalize_zip(bio.getvalue())

with open(os.path.join(REPO, TDIR, "产物/暂缓清单_C维持199.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh)
    w.writerow(["层级", "库", "表", "字段", "中文名", "批次", "原因", "来源指针"])
    w.writerows(zan)

for name, b in out_bytes.items():
    with open(os.path.join(REPO, TPL_DIR, name), "wb") as fh:
        fh.write(b)

print("\n输出 md5：")
for n in FILES:
    print(f"  {n}  {md5(out_bytes[n])}")

os.makedirs(os.path.join(REPO, AUD_DIR), exist_ok=True)
with open(os.path.join(REPO, AUD_DIR, "修复明细_F2_跨库同名差异键.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["所属表名", "差异键数"])
    for t, n in sorted(diff_keys.items()):
        w.writerow([t, n])
with open(os.path.join(REPO, AUD_DIR, "修复明细_F6_空注释行.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["所属表名", "字段名", "处置"])
    for _, r in f6_rows.iterrows():
        w.writerow([r["所属表名"], r["字段名"], "转暂缓·S8-T5 无中文注释"])
with open(os.path.join(REPO, AUD_DIR, "修复明细_F11_未入字段.csv"), "w",
          newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh); w.writerow(["数据库", "表", "字段英文名", "原因"])
    for row in f11:
        w.writerow(row)
print("\n完成。")
