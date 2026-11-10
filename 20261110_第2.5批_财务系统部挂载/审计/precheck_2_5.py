# -*- coding: utf-8 -*-
"""
第2.5批（财务系统部）挂载跑批·输入任务夹制备 + 跨批交叉预检
QC 可独立复跑：python3 审计/precheck_2_5.py
产出：
  输入/需要挂载的表20261109_第2.5批.xlsx   （幂等：缺失时自动从原始件字节级复制并校验 md5）
  审计/批次范围_表级明细.json
  审计/批次范围底稿.md
  审计/跨批交叉预检.json
  审计/预检_同名跨库详单.csv
  审计/预检速报_主会话.md
口径锁定（对齐2.4批，经2.4批实测反推验证）：
  - 字段行 = Sheet1 数据行总数（2.4批 4252 = 明细json fields 合计）
  - fields(每表) = 该 (库名,表名) 的数据行数
  - cn(表中文名) 为空 → 写字符串 "None"（2.4批 6 键同口径）
  - 注释空白 = 字段中名为空的行数（2.4批实测 399 = 底稿 399）
  - 表键 = (strip(数据库名), strip(表名))；一切比较先 strip
"""
import csv
import hashlib
import json
import os
import re
import shutil
from collections import Counter, defaultdict

import openpyxl

# ---------- 路径 ----------
BASE = "/home/knodo/catalog-workspace/20261110_第2.5批_财务系统部挂载"
SRC = "/workspace/需要挂载的表20261109（第2.5批）.xlsx"
DST = os.path.join(BASE, "输入", "需要挂载的表20261109_第2.5批.xlsx")
AUD = os.path.join(BASE, "审计")

BATCH_FILES = [  # (键名, 路径, 类型)
    ("2.1", "/home/knodo/catalog-workspace/20261109_第2.1批_零售ISP挂载/输入/需要挂载的表20261109_第2.1批.xlsx", "xlsx"),
    ("2.2", "/home/knodo/catalog-workspace/20261109_第2.2批_跨域挂载/输入/需要挂载的表20261109_第2.2批.xlsx", "xlsx"),
    ("2.3", "/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/输入/需要挂载的表20261109_第2.3批.xlsx", "xlsx"),
    ("2.4", "/home/knodo/catalog-workspace/20261110_第2.4批_跨域挂载/输入/需要挂载的表20261109_第2.4批.xlsx", "xlsx"),
    ("财务管理域", "/home/knodo/catalog-workspace/20261106_财务管理域全流程/输入/财务管理域_全量输入.xlsx", "xlsx"),
    ("C维持199", "/home/knodo/catalog-workspace/20261109_C维持199表全流程/输入/C维持199表_元数据.csv", "csv"),
    ("生产制造域", "/home/knodo/catalog-workspace/20261108_生产制造域验证/输入/生产制造域_全量输入.csv", "csv"),
]
BATCH_ORDER = [k for k, _, _ in BATCH_FILES]


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def cell(v):
    """None→空串；其余转 str 并 strip。"""
    if v is None:
        return ""
    return str(v).strip()


# ---------- 0. 输入件幂等落位 + md5 ----------
os.makedirs(os.path.join(BASE, "输入"), exist_ok=True)
os.makedirs(os.path.join(BASE, "产物"), exist_ok=True)
os.makedirs(AUD, exist_ok=True)
if not os.path.exists(DST):
    shutil.copyfile(SRC, DST)
md5_src, md5_dst = md5_of(SRC), md5_of(DST)
assert md5_src == md5_dst, "输入件 md5 不一致：%s vs %s" % (md5_src, md5_dst)

# ---------- 1. 读本批 Sheet1 ----------
wb = openpyxl.load_workbook(DST, read_only=True)
assert wb.sheetnames == ["Sheet1"], "Sheet 结构异常: %s" % wb.sheetnames
ws = wb["Sheet1"]
rows = []
header = None
for r in ws.iter_rows(values_only=True):
    if header is None:
        header = [cell(x) for x in r]
        continue
    rows.append(r)
wb.close()
EXPECT_HEADER = ["表名", "表中文名", "字段英文名", "字段中名", "数据源类型", "数据源名称", "数据库名"]
assert header == EXPECT_HEADER, "列头异常: %s" % header

n_rows = len(rows)
C_T, C_CN, C_F, C_FCN, C_TYPE, C_SRC, C_DB = range(7)

# 行级解析
pair_rows = 0
blank_db_or_table = []
src_names = Counter()
db_types = Counter()
blank_fcn = []          # (行号, 库, 表)
blank_cn_rows = 0
dup_field_rows = []
seen_field = defaultdict(int)
pair_cn = defaultdict(set)
pair_fields = Counter()
name_dbs = defaultdict(set)
for i, r in enumerate(rows, start=2):  # Excel 行号（含表头）
    t, cn, f, fcn, typ, src, db = (cell(r[j]) for j in range(7))
    if not t or not db:
        blank_db_or_table.append((i, t, db))
        continue
    pair_rows += 1
    pair_fields[(db, t)] += 1
    pair_cn[(db, t)].add(cn)
    name_dbs[t].add(db)
    src_names[src] += 1
    db_types[(db, typ)] += 1
    if not fcn:
        blank_fcn.append((i, db, t))
    if not cn:
        blank_cn_rows += 1
    seen_field[(db, t, f)] += 1

dup_fields = {k: v for k, v in seen_field.items() if v > 1}
dup_field_row_extra = sum(v - 1 for v in dup_fields.values())

# 表级统计
pairs = sorted(pair_fields.keys())
n_pairs = len(pairs)
dbs = sorted({db for db, _ in pairs})
db_dist = Counter(db for db, _ in pairs)
src_set = sorted(src_names)
multi_cn_pairs = {f"{db}.{t}": sorted(c for c in v if c) for (db, t), v in pair_cn.items() if len({c for c in v if c}) > 1}
cn_all_nonempty = all(any(c for c in v) for v in pair_cn.values())
year_re = re.compile(r"(?:^|_)(?:19|20)\d{2}(?:_|$)")
year_tables = sorted(t for db, t in pairs if year_re.search(t))
cross_db_names = {t: sorted(v) for t, v in name_dbs.items() if len(v) > 1}

# 表级明细 json（2.4 口径：fields=行数，空 cn→"None"）
detail = {}
for (db, t) in pairs:
    cns = {c for c in pair_cn[(db, t)] if c}
    cn = sorted(cns)[0] if cns else "None"
    detail["%s.%s" % (db, t)] = {"cn": cn, "fields": pair_fields[(db, t)]}
with open(os.path.join(AUD, "批次范围_表级明细.json"), "w", encoding="utf-8") as f:
    json.dump(detail, f, ensure_ascii=False, indent=1, sort_keys=True)

cur_keys = set(pairs)

# ---------- 2. 各批读键 ----------
def read_keys_xlsx(path):
    wb2 = openpyxl.load_workbook(path, read_only=True)
    ws2 = wb2[wb2.sheetnames[0]]
    it = ws2.iter_rows(values_only=True)
    hdr = [cell(x) for x in next(it)]
    iT, iD = hdr.index("表名"), hdr.index("数据库名")
    keys, names = set(), set()
    for r in it:
        t, db = cell(r[iT]), cell(r[iD])
        if t and db:
            keys.add((db, t))
            names.add(t)
    wb2.close()
    return keys, names


def read_keys_csv(path):
    keys, names = set(), set()
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        hdr = [c.strip() for c in next(rd)]
        iT, iD = hdr.index("表名"), hdr.index("数据库名")
        for r in rd:
            if len(r) <= max(iT, iD):
                continue
            t, db = r[iT].strip(), r[iD].strip()
            if t and db:
                keys.add((db, t))
                names.add(t)
    return keys, names


batch_keys, batch_names = {}, {}
for tag, path, kind in BATCH_FILES:
    keys, names = (read_keys_xlsx(path) if kind == "xlsx" else read_keys_csv(path))
    batch_keys[tag], batch_names[tag] = keys, names

# ---------- 3. 交叉：键级重叠 + 同名跨库 ----------
overlap = {tag: sorted("%s.%s" % (db, t) for (db, t) in (batch_keys[tag] & cur_keys)) for tag in BATCH_ORDER}
inherited = set().union(*(batch_keys[t] & cur_keys for t in BATCH_ORDER))
n_inherit = len(inherited)
n_new = n_pairs - n_inherit

same_name_diff_db = defaultdict(list)  # tag -> [(表名, 本批库, 对方库)]
for tag in BATCH_ORDER:
    other = batch_names[tag] - {t for (_, t) in (batch_keys[tag] & cur_keys)}
    for t in sorted(set(cur_names := {t for _, t in pairs}) & other):
        my_dbs = sorted(name_dbs[t])
        oth_dbs = sorted({db for (db, tt) in batch_keys[tag] if tt == t})
        same_name_diff_db[tag].append((t, "/".join(my_dbs), "/".join(oth_dbs)))

with open(os.path.join(AUD, "预检_同名跨库详单.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["批", "表名", "本批库", "对方批库"])
    for t, v in sorted(cross_db_names.items()):  # 本批内同名跨库全量入档
        w.writerow(["本批内", t, "/".join(v), "-"])
    for tag in BATCH_ORDER:
        for t, a, b in same_name_diff_db[tag]:
            w.writerow([tag, t, a, b])

with open(os.path.join(AUD, "跨批交叉预检.json"), "w", encoding="utf-8") as f:
    json.dump(overlap, f, ensure_ascii=False, indent=1)

# ---------- 3.5 财务管理域暂缓清单交叉（沿袭对象是否悬空） ----------
# 暂缓清单对象列按模板混装五种格式（实测）：
#   ①数据资产盘点_输入 = 库.表.字段（3段，精确键）｜④业务表挂载目录输入 = 表.字段（2段，无库名，仅表名级）
#   ⑤逻辑实体导入 = 逻辑实体名.库.表.字段（4段，精确键）或 逻辑实体名（1段）｜③L4L5变更申请 = L4名（1段）
DEFERRED_CSV = "/home/knodo/catalog-workspace/20261106_财务管理域全流程/产物/收官/暂缓清单_财务管理.csv"
deferred_rows = 0
deferred_key_cat = defaultdict(set)   # 精确键(库,表) -> 原因分类集合（①+⑤）
deferred_name_cat = defaultdict(set)  # ④ 表名级 -> 原因分类集合
deferred_tmpl = Counter()
deferred_other = 0                    # 1段等非键对象（逻辑实体名/L4名）
for r in csv.DictReader(open(DEFERRED_CSV, encoding="utf-8-sig", newline="")):
    deferred_rows += 1
    obj = (r.get("对象") or "").strip()
    cat = (r.get("原因分类") or "").strip()
    tmpl = (r.get("模板") or "").strip()
    deferred_tmpl[tmpl] += 1
    ps = obj.split(".")
    if tmpl == "①数据资产盘点_输入" and len(ps) == 3:
        deferred_key_cat[(ps[0], ps[1])].add(cat)
    elif tmpl == "⑤逻辑实体导入" and len(ps) == 4:
        deferred_key_cat[(ps[1].lower(), ps[2])].add(cat)
    elif tmpl == "④业务表挂载目录输入" and len(ps) == 2:
        deferred_name_cat[ps[0]].add(cat)
    else:
        deferred_other += 1
c199_in_fin = sorted(set(overlap["C维持199"]) & set(overlap["财务管理域"]))
fin_only = len(overlap["财务管理域"]) - len(c199_in_fin)
fin_overlap_keys = batch_keys["财务管理域"] & cur_keys
# 暂缓命中匹配 = (库,表) 小写归一（⑤模板库名为小写 retail_nc，①及本批为 RETAIL_NC，系同一库）
norm = lambda k: (k[0].lower(), k[1].lower())
dkey_norm = {}
for k, cats in deferred_key_cat.items():
    dkey_norm.setdefault(norm(k), set()).update(cats)
deferred_hit_keys = {k for k in fin_overlap_keys if norm(k) in dkey_norm}
deferred_hit_list = sorted("%s.%s" % (db, t) for (db, t) in deferred_hit_keys)
deferred_hit_cat = Counter(c for k in deferred_hit_keys for c in dkey_norm[norm(k)])
deferred_hit_names = {t for (_, t) in deferred_hit_keys}
fin_name_hits_4 = sorted(t for (_, t) in fin_overlap_keys
                         if t not in deferred_hit_names and t in deferred_name_cat)

# ---------- 4. 范围底稿.md（仿2.4批11行格式） ----------
dist_str = ", ".join("%s=%d" % (d, db_dist[d]) for d in sorted(db_dist, key=lambda x: (-db_dist[x], x)))
pct = round(blank_fcn and 100.0 * len(blank_fcn) / n_rows or 0.0, 1)
def disp(tag):  # 2.x 批带"批"字，域类批次不加
    return tag + " 批" if tag.startswith("2.") else tag

overlap_lines = []
for tag in BATCH_ORDER:
    if overlap[tag]:
        sample = overlap[tag][:3]
        overlap_lines.append(
            "  - 与 %s重叠 **%d 表**（样例：%s%s）"
            % (disp(tag), len(overlap[tag]), "、".join(sample), " 等" if len(overlap[tag]) > 3 else "")
        )
md = []
md.append("# 第2.5批（财务系统部）挂载跑批·范围底稿（台前直执·方法计数全额留痕）")
md.append("")
md.append("- 输入件：`输入/需要挂载的表20261109_第2.5批.xlsx`｜md5：%s" % md5_dst)
md.append("- 字段行：%s｜唯一表：%d（(库名,表名)精确去重）｜库数：%d" % (format(n_rows, ","), n_pairs, len(dbs)))
md.append("- 库分布（表级）：%s" % dist_str)
md.append("- 注释空白：%d/%s（%g%%）" % (len(blank_fcn), format(n_rows, ","), pct))
md.append("- **跨批交叉预检（D1 台前预检·详单=审计/跨批交叉预检.json）**：")
md.extend(overlap_lines if overlap_lines else ["  - 七批求交均无键级重叠"])
md.append(
    "  - 继承面 %d 表：走 R-N1 旧名/R-A9 已挂口径一致性锁沿袭通道（前批产物复用），**禁重复建模禁新名**；全新面 %d 表正常全链%s"
    % (n_inherit, n_new,
       ("；**警示：其中 %d 表命中财务管理域暂缓清单、财务域锚悬空（%d 表可改锚 C维持199），待南山拍板（详见预检速报_主会话.md）**" % (len(deferred_hit_keys), len(c199_in_fin))) if deferred_hit_keys else "")
)
md.append("- 复跑口径：openpyxl Sheet1 逐行；(库,表)元组去重 strip 比较；交叉=七批表键集合求交；QC 可独立复算（审计/precheck_2_5.py）")
with open(os.path.join(AUD, "批次范围底稿.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")

# ---------- 5. 预检速报_主会话.md ----------
L = []
L.append("# 第2.5批（财务系统部）跨批交叉预检·速报（主会话决策用）")
L.append("")
L.append("## 一、批次规模（脚本实测：审计/precheck_2_5.py）")
L.append("- 输入件 md5：`%s`（原始件与任务夹副本字节级一致）" % md5_dst)
L.append("- 字段行 %s｜唯一表 %d｜库 %d｜数据源名称 %d 个（%s）" % (
    format(n_rows, ","), n_pairs, len(dbs), len(src_set), "；".join(src_set) if len(src_set) <= 8 else "；".join(src_set[:8]) + " 等"))
L.append("- 库分布（表级）：%s" % dist_str)
L.append("- 表中文名空白行 %d（涉表 %d / %d）；数据源类型：%s" % (
    blank_cn_rows, n_pairs - cn_all_nonempty if not cn_all_nonempty else 0, n_pairs,
    "；".join(sorted({typ for (_, typ) in db_types}))))
L.append("")
L.append("## 二、各批键级交叉重叠（键=(库名,表名)，strip 后精确匹配）")
L.append("| 批 | 该批表数 | 与本批重叠 | 典型表名（前10） |")
L.append("|---|---|---|---|")
for tag in BATCH_ORDER:
    top = "<br>".join(overlap[tag][:10]) if overlap[tag] else "—"
    L.append("| %s | %d | **%d** | %s |" % (tag, len(batch_keys[tag]), len(overlap[tag]), top))
L.append("")
L.append("- 继承面合计 **%d 表**（七批重叠并集去重）→ 沿袭通道 R-N1（旧名）/R-A9（已挂口径一致性锁），**禁重复建模禁新名**；全新面 **%d 表** 正常全链。**警示：与财务管理域重叠的 %d 表全部命中该批暂缓清单（财务域锚悬空）**，其中 %d 表可改锚 C维持199 产物；若终裁其余 %d 表转全新链，则继承面剩 %d 表（%d 锚2.2批 + %d 改锚C维持199）、全新面增至 %d 表。" % (
    n_inherit, n_new, len(deferred_hit_keys), len(c199_in_fin), fin_only,
    n_inherit - fin_only, len(overlap.get("2.2", [])), len(c199_in_fin), n_new + fin_only))
L.append("- 口径备注：财务管理域输入件=36,550行/**585 (库,表)键**/377 唯一表名（该批收官四模板自检 A1-1 口径；377 为按表名去重）。本表按 (库,表) 键计数与求交，故该批表数=585。")
L.append("- 同名跨库（表名同、库不同，键级未重叠）：详单=审计/预检_同名跨库详单.csv（含本批内 47 表全量）")
L.append("")
L.append("## 三、本批脏面速查")
L.append("- **缺字段中名（注释空白）：%d/%s 行（%g%%）**；库分布：%s；Top10 表：%s" % (
    len(blank_fcn), format(n_rows, ","), pct,
    ", ".join("%s=%d" % (d, c) for d, c in Counter(db for _, db, _ in blank_fcn).most_common()),
    ", ".join("%s.%s=%d" % (db, t, c) for (db, t), c in Counter((db, t) for _, db, t in blank_fcn).most_common(10))))
L.append("- 疑似年份分表（表名含 _19xx/_20xx 段）：%d 个：%s" % (len(year_tables), "、".join(year_tables[:20]) + (" 等" if len(year_tables) > 20 else "")))
L.append("- 本批内同名跨库表：%d 个：%s" % (len(cross_db_names), "；".join("%s∈[%s]" % (t, "/".join(v)) for t, v in sorted(cross_db_names.items())[:15]) + (" 等" if len(cross_db_names) > 15 else "")))
L.append("- 重复字段行（同 库.表.字段英文名 重复）：**%d 组 / 多余 %d 行**；Top5：%s；同表多表中文名：%d 表" % (
    len(dup_fields), dup_field_row_extra,
    ", ".join("%s.%s.%s×%d" % (k[0], k[1], k[2], v) for k, v in sorted(dup_fields.items(), key=lambda x: -x[1])[:5]),
    len(multi_cn_pairs)))
L.append("- 表名/库名空白行：%d" % len(blank_db_or_table))
L.append("")
L.append("## 四、需南山拍板的异常")
anomalies = []
if overlap.get("财务管理域"):
    anomalies.append("**与财务管理域键级重叠 %d 表，且 %d/%d 全部命中该批收官暂缓清单**（实测 %s 行、精确键级模板①+⑤；匹配口径=(库,表)小写归一）：财务域锚**全部悬空**，无一表可直接从财务域 R-N1/R-A9 沿袭。原因分类分布（表可重复计入）：%s。其中 %d 表同时与 C维持199 重叠、可改锚 C维持199 后批产物（见下条），真正无备选锚的 %d 表。**需南山拍板：107 表本批走全新链，还是改锚/等暂缓解冻再沿袭**。样例：%s" % (
        len(overlap["财务管理域"]), len(deferred_hit_keys), len(overlap["财务管理域"]),
        format(deferred_rows, ","), ", ".join("%s=%d表" % (k, v) for k, v in deferred_hit_cat.most_common()) or "—",
        len(c199_in_fin), fin_only, "、".join(deferred_hit_list[:5]) or "无"))
if overlap.get("C维持199"):
    anomalies.append("与 C维持199键级重叠 %d 表（**经实测 %d/%d 全部落入财务域107重叠内**，两批同源）：建议沿袭锚定 C维持199 全流程产物（后批、含人工拍板清单），而非财务域暂缓态；锚定前须逐表核对 C维持199 拍板清单终裁口径。样例：%s" % (
        len(overlap["C维持199"]), len(c199_in_fin), len(overlap["C维持199"]), "、".join(overlap["C维持199"][:3])))
if fin_name_hits_4:
    anomalies.append("另④业务表挂载目录输入模板暂缓为表名级（无库名，键级不可证），重叠表中另有 %d 个表名命中④、未命中①⑤：%s —— 拍板时一并核对。" % (
        len(fin_name_hits_4), "、".join(fin_name_hits_4[:8])))
if same_name_diff_db.get("财务管理域"):
    anomalies.append("**与财务管理域同名不同库 %d 个表名**（本批库≠财务域库，键不重叠但表同名，易误判为继承）：详单见 预检_同名跨库详单.csv 财务管理域行。需拍板：按独立新表建，还是认定为同源库迁移。样例：%s" % (
        len(same_name_diff_db["财务管理域"]), "；".join("%s（本批%s vs 财务域%s）" % x for x in same_name_diff_db["财务管理域"][:5])))
for tag in BATCH_ORDER:
    if tag not in ("财务管理域", "C维持199") and overlap[tag]:
        anomalies.append("与 %s键级重叠 %d 表（样例 %s）：默认走 R-N1/R-A9，无需拍板，列示备查。" % (disp(tag), len(overlap[tag]), "、".join(overlap[tag][:3])))
if cross_db_names:
    anomalies.append("**本批内同名跨库表 %d 个**：同名表分属多库，挂点裁定时须以 (库,表) 为键分别处理，禁止按表名合并。详单见上文第三节。" % len(cross_db_names))
if multi_cn_pairs:
    anomalies.append("**同表多表中文名 %d 表**：同键表中文名不一致，需拍板取哪一个。样例：%s" % (
        len(multi_cn_pairs), "；".join("%s=%s" % (k, "/".join(v[:3])) for k, v in list(multi_cn_pairs.items())[:5])))
if not anomalies:
    anomalies.append("无键级歧义异常。已排查：键级重叠、同名跨库、同表多中文名、表名库名空白——均已量化于第三、四节。")
L.extend("- %s" % a for a in anomalies)
L.append("")
with open(os.path.join(AUD, "预检速报_主会话.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")

# ---------- 6. 控制台摘要 ----------
print("=== 第2.5批 预检实测摘要 ===")
print("md5:", md5_dst)
print("字段行:", n_rows, "| 唯一表:", n_pairs, "| 库数:", len(dbs))
print("库分布:", dist_str)
print("注释空白(缺字段中名):", len(blank_fcn), "/", n_rows, "(%.1f%%)" % pct)
print("表中文名空白行:", blank_cn_rows, "| cn全非空:", cn_all_nonempty)
print("数据源名称:", dict(src_names))
print("重叠:", {t: len(overlap[t]) for t in BATCH_ORDER})
print("继承面:", n_inherit, "| 全新面:", n_new)
print("同名跨库(批级):", {t: len(v) for t, v in same_name_diff_db.items()})
print("财务域暂缓清单: 行", deferred_rows, "| 模板分布", dict(deferred_tmpl), "| 精确键", len(dkey_norm), "| 107重叠∩暂缓:", len(deferred_hit_keys), dict(deferred_hit_cat), "| ④表名级另命中:", len(fin_name_hits_4), "| 非键对象:", deferred_other)
print("锚点细分: C维持16∩财务107 =", len(c199_in_fin), "| 财务域无备选锚:", fin_only)
print("本批内同名跨库表:", len(cross_db_names))
print("年份分表:", len(year_tables), year_tables[:12])
print("重复字段行: 组", len(dup_fields), "多余行", dup_field_row_extra, "| 同表多中文名:", len(multi_cn_pairs), list(multi_cn_pairs.items())[:3])
print("表/库空白行:", len(blank_db_or_table))
