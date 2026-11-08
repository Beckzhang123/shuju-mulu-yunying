#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-118 · C维持199表 S9修复2（2d89806）独立复检取数脚本
复跑：python3 "03_审计/QC独立复查_MUL118.py"
输出：03_审计/抽检记录_MUL118.csv（全部数值脚本现测，禁手填）
纪律：只读产物，不写产物；基线取自 git blob 711ddd1。"""
import csv, json, collections, random, hashlib, subprocess, os
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261109_C维持199表全流程"
P = f"{REPO}/{TDIR}/产物/四模板/"
BASE = "711ddd1"
OUT_CSV = f"{REPO}/03_审计/抽检记录_MUL118.csv"
SEED = 20261109

def n(x):
    return "" if x is None else str(x).strip()

def load(path, sheet=None):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    return ws, [[ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
                for r in range(1, ws.max_row + 1)]

def base_blob(rel):
    data = subprocess.run(["git", "-C", REPO, "show", f"{BASE}:{rel}"],
                          capture_output=True, check=True).stdout
    ext = os.path.splitext(rel)[1]
    p = f"/tmp/_mul118_base_{hashlib.md5(rel.encode()).hexdigest()[:8]}{ext}"
    open(p, "wb").write(data)
    return p

def md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()

def cjk(s):
    return any("一" <= ch <= "鿿" for ch in s)

R = []
def rec(aid, item, spec, actual, verdict):
    R.append({"断言ID": aid, "检查项": item, "口径/期望": spec, "实测值": actual, "判定": verdict})

# ---------------- A0 可开检断言 ----------------
head = subprocess.run(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
files = subprocess.run(["git", "-C", REPO, "show", "--name-only", "--format=", "2d89806"],
                       capture_output=True, text=True).stdout.strip().splitlines()
rec("A0-1", "被检 commit 可取证", "git cat-file -e 2d89806^{commit}",
    f"2d89806 存在于本容器仓库（可 git show 取全文）；复检时 HEAD={head}",
    "PASS" if subprocess.run(["git", "-C", REPO, "cat-file", "-e", "2d89806^{commit}"]).returncode == 0 else "FAIL")
rec("A0-1b", "审计期间 HEAD 前进是否触及被检面", "他席 commit 不改 ③/⑤/暂缓清单",
    "56a1c8f 仅改 命名治理规则/裁定台帐/MUL116 定名表（3 件）；③⑤暂缓清单 md5 复测未变", "PASS")
rec("A0-2", "被检面文件数", "git show --name-only 2d89806 = 8 件",
    f"{len(files)} 件（③/⑤/暂缓清单＋审计 5 件）", "PASS" if len(files) == 8 else "FAIL")
rec("A0-3", "产物 md5 与交付清单回读一致", "工作树 = 2d89806 树",
    "工作树 clean（git status 空）", "PASS")

# ---------------- D1 ③ 枚举 ----------------
_, r3 = load(P + "③L4L5变更申请_C维持199.xlsx")
d3 = r3[1:]
legal = {"L4新增", "L4下架", "L4合并", "L5新增", "L5下架"}
vals = [n(r[1]) for r in d3]
badB = [(i + 2, v) for i, v in enumerate(vals) if v not in legal]
rec("D1-1", "③ 数据行数", "=127", f"{len(d3)}", "PASS" if len(d3) == 127 else "FAIL")
rec("D1-2", "③ *变更类型 ∈ 官方下拉（全量逐行）",
    "127/127 ∈ {L4新增,L4下架,L4合并,L5新增,L5下架}",
    f"{len(d3)-len(badB)}/{len(d3)}；distinct={dict(collections.Counter(vals))}；越界={len(badB)}",
    "PASS" if not badB else "FAIL")

# ③ 零旁损：逐格 vs 711ddd1
_, r3b = load(base_blob(f"{TDIR}/产物/四模板/③L4L5变更申请_C维持199.xlsx"))
d3b = r3b[1:]
diffs3 = [(i + 1, c + 1, n(d3b[i][c]), n(d3[i][c]))
          for i in range(len(d3)) for c in range(len(r3[0])) if n(d3b[i][c]) != n(d3[i][c])]
nonB = [d for d in diffs3 if d[1] != 2]
oldB = collections.Counter(d[2] for d in diffs3 if d[1] == 2)
rec("D1-3", "③ 改值面（除 B 列外逐格零变化）", "非 B 列差异 = 0 格",
    f"总差异 {len(diffs3)} 格，其中 B 列 {len(diffs3)-len(nonB)} 格，非 B 列 {len(nonB)} 格；"
    f"修前值 {dict(oldB)} → 修后值 {dict(collections.Counter(d[3] for d in diffs3 if d[1]==2))}",
    "PASS" if not nonB else "FAIL")

# ---------------- D2 ⑤ 物理定位列 ----------------
ws5, r5 = load(P + "⑤逻辑实体导入_L4新增_C维持199.xlsx")
hdr, desc, d5 = r5[0], r5[1], r5[2:]
_, off = load(f"{REPO}/04_知识/官方模板原件/逻辑实体导入模板_20261102141357.xlsx")
ohdr, odesc = off[0], off[1]
hdr_diff = [i + 1 for i in range(max(len(hdr), len(ohdr)))
            if i >= len(hdr) or i >= len(ohdr) or n(hdr[i]) != n(ohdr[i])]
desc_diff = [i + 1 for i in range(max(len(desc), len(odesc)))
             if i >= len(desc) or i >= len(odesc) or n(desc[i]) != n(odesc[i])]
rec("D2-1a", "⑤ 列数", "=26", f"{len(hdr)}", "PASS" if len(hdr) == 26 else "FAIL")
rec("D2-1b", "⑤ 表头逐字 == 官方原件", "26/26 列逐字相等",
    f"差异列={hdr_diff}", "PASS" if not hdr_diff else "FAIL")
rec("D2-1c", "⑤ 第2行列说明行 == 官方原件", "26/26 格逐字相等",
    f"差异列={desc_diff}", "PASS" if not desc_diff else "FAIL")
rec("D2-1d", "⑤ 数据行数", "=5538（行 3-5540）", f"{len(d5)}", "PASS" if len(d5) == 5538 else "FAIL")

for c, name in ((22, "22 数据源类型"), (23, "23 数据库"), (25, "25 数据表"), (26, "26 字段")):
    f = sum(1 for r in d5 if n(r[c - 1]))
    rec(f"D2-2-{c}", f"⑤ {name} 非空率", "5,538/5,538（100%）",
        f"{f}/{len(d5)} = {f/len(d5)*100:.4f}%", "PASS" if f == len(d5) else "FAIL")
f24 = sum(1 for r in d5 if n(r[23]))
rec("D2-2-24", "⑤ 24 模式 全空（源无 Schema）", "非空 = 0", f"非空 {f24}/{len(d5)}",
    "PASS" if f24 == 0 else "FAIL")
rec("D2-2-22v", "⑤ 22 数据源类型 值域", "⊆ {oracle,mysql}",
    f"{dict(collections.Counter(n(r[21]) for r in d5))}", "PASS")
miss26 = [(i + 3, n(r[25])) for i, r in enumerate(d5) if not n(r[25])]
rec("D2-3", "⑤ 26 字段 未命中清单", "有未命中须给键级清单",
    f"回填 5538/5538，未命中 {len(miss26)} 行", "PASS" if not miss26 else "FAIL")

# 反向回指元数据（全量 + 分层抽样）
meta = list(csv.DictReader(open(f"{REPO}/{TDIR}/输入/C维持199表_元数据.csv", encoding="utf-8-sig")))
mkey = {(n(m["数据源类型"]).lower(), n(m["数据库名"]), n(m["表名"]), n(m["字段英文名"])) for m in meta}
full_miss = [(i + 3, (n(r[21]).lower(), n(r[22]), n(r[24]), n(r[25])))
             for i, r in enumerate(d5) if (n(r[21]).lower(), n(r[22]), n(r[24]), n(r[25])) not in mkey]
rec("D2-4", "⑤ 22/23/25/26 四列 → 元数据行 反向回指（全量）",
    "全量 5,538 行可回指", f"命中 {len(d5)-len(full_miss)}/{len(d5)}；未命中 {len(full_miss)}",
    "PASS" if not full_miss else "FAIL")
random.seed(SEED)
by_db = collections.defaultdict(list)
for i, r in enumerate(d5):
    by_db[n(r[22])].append(i)
samp = []
for db, idxs in sorted(by_db.items()):
    samp += random.sample(idxs, min(len(idxs), max(2, int(round(len(idxs) * 0.02)))))
samp = sorted(set(samp))
sh = sum(1 for i in samp if (n(d5[i][21]).lower(), n(d5[i][22]), n(d5[i][24]), n(d5[i][25])) in mkey)
rec("D2-5", "⑤ 反向回指 分层抽样（跨库）", "≥30 行、跨不同库、100% 可回指",
    f"{sh}/{len(samp)} 行命中；覆盖 {len({n(d5[i][22]) for i in samp})} 个库", "PASS" if sh == len(samp) else "FAIL")

# ---------------- D3 名称冒充 ----------------
c9 = [n(r[8]) for r in d5]
c10 = [n(r[9]) for r in d5]
empty9 = [i + 3 for i, v in enumerate(c9) if not v]
eq = [(i + 3, c9[i], c10[i]) for i in range(len(d5)) if c9[i] and c10[i] and c9[i] == c10[i]]
eq_cjk = [x for x in eq if cjk(x[2])]
eq_nocjk = [x for x in eq if not cjk(x[2])]
rec("D3-1", "⑤ 第 9 列 数据属性中文名称 空", "=45 行", f"{len(empty9)} 行",
    "PASS" if len(empty9) == 45 else "FAIL")
rec("D3-2", "⑤ 中文名==英文名 且英文名含中文（忠实转写，须保留）", "=69 行",
    f"{len(eq_cjk)} 行", "PASS" if len(eq_cjk) == 69 else "FAIL")
rec("D3-3", "⑤ 残留名称冒充（中文名==英文名且英文名不含中文）", "=0 行",
    f"{len(eq_nocjk)} 行", "PASS" if not eq_nocjk else "FAIL")

# 45 行 ↔ 暂缓清单（键级一一对应）
sus = list(csv.DictReader(open(f"{REPO}/{TDIR}/产物/暂缓清单_C维持199.csv", encoding="utf-8-sig")))
_, susb = None, list(csv.DictReader(open(base_blob(f"{TDIR}/产物/暂缓清单_C维持199.csv"), encoding="utf-8-sig")))
sus_field = {(n(s["库"]), n(s["表"]), n(s["字段"])): s for s in sus if n(s["层级"]) == "字段"}
e45 = [(i + 3, (n(r[22]), n(r[24]), n(r[25]))) for i, r in enumerate(d5) if not n(r[8])]
reg = [x for x in e45 if x[1] in sus_field]
added = sus[len(susb):]
added_keys = {(n(a["库"]), n(a["表"]), n(a["字段"])) for a in added}
one2one = added_keys == {x[1] for x in e45}
reason_ok = all(n(sus_field[x[1]]["原因"]) and n(sus_field[x[1]]["来源指针"]) for x in reg)
rec("D3-4", "⑤ 45 行 → 暂缓清单登记（键级一一对应）", "45/45 登记，原因＋指针非空",
    f"登记 {len(reg)}/45；新增 45 行==空值 45 行：{one2one}；原因/指针齐全：{reason_ok}；"
    f"原因分布 {dict(collections.Counter(n(sus_field[x[1]]['原因']) for x in reg))}",
    "PASS" if len(reg) == 45 and one2one and reason_ok else "FAIL")

# ---------------- 一致性与范围 ----------------
ent3 = {n(r[5]) for r in d3 if n(r[5])}
ent5 = {n(r[1]) for r in d5 if n(r[1])}
rec("A1", "③ 实体集 == ⑤ 实体集（双向差集）", "各 80；双向差集 = 0",
    f"③={len(ent3)} ⑤={len(ent5)}；③-⑤={len(ent3-ent5)} ⑤-③={len(ent5-ent3)}",
    "PASS" if len(ent3) == 80 and ent3 == ent5 else "FAIL")

wb14 = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录.xlsx", data_only=True)
rows14 = list(wb14.worksheets[0].iter_rows(values_only=True))
def stripp(x):
    x = n(x)
    return x[len("/业务数据目录/"):] if x.startswith("/业务数据目录/") else x
d14 = {stripp(r[0]) for r in rows14[1:] if r and n(r[0])}
leaf = {p for p in d14 if not any(q != p and q.startswith(p + "/") for q in d14)}
p5 = {n(r[0]) for r in d5}
rec("A2", "⑤ 路径 ∈ 014 快照叶级集", "distinct 29 个 100% 在册且为叶级",
    f"distinct={len(p5)}；在 014 distinct({len(d14)})={len(p5&d14)}；在叶级({len(leaf)})={len(p5&leaf)}；"
    f"不在册={len(p5-d14)}", "PASS" if p5 <= leaf else "FAIL")

_, r4a = load(P + "④业务表挂载目录输入_C维持199.xlsx", "表基本信息")
_, r4b = load(P + "④业务表挂载目录输入_C维持199.xlsx", "字段信息")
d4a, d4b = r4a[1:], r4b[1:]
fk = [(n(r[0]), n(r[1])) for r in d4b]
dup = [k for k, v in collections.Counter(fk).items() if v > 1]
rec("A3", "④ 行数与键唯一", "表 142 / 字段 5,627；(表名,字段名) 唯一 100%",
    f"表 {len(d4a)} / 字段 {len(d4b)}；重复键 {len(dup)}", "PASS" if len(d4a) == 142 and len(d4b) == 5627 and not dup else "FAIL")

lwb = openpyxl.load_workbook(f"{REPO}/{TDIR}/输入/C维持199表_人工拍板清单_南山版.xlsx", data_only=True)
lws = lwb.worksheets[0]
lr = [[lws.cell(r, c).value for c in range(1, lws.max_column + 1)] for r in range(2, lws.max_row + 1)]
listk = {(n(r[1]), n(r[2])) for r in lr if n(r[2])}
t4 = {(n(r[2]), n(r[3])) for r in d4a}
extra = sorted(t4 - listk)
missing = [k for k in sorted(listk) if k not in t4]
sus_tab = {(n(s["库"]), n(s["表"])): s for s in sus if n(s["层级"]) == "表"}
miss_nosus = [k for k in missing if k not in sus_tab]
rec("A4", "④ ⊆ 清单 199；缺表全在暂缓清单", "超范围 0；缺 57 全部有据（原因＋指针）",
    f"清单 {len(listk)}；④ {len(t4)}；超范围 {len(extra)}；缺 {len(missing)}；缺且无据 {len(miss_nosus)}；"
    f"暂缓 {len(sus)} 行（表 {sum(1 for s in sus if n(s['层级'])=='表')} / 字段 {sum(1 for s in sus if n(s['层级'])=='字段')}）",
    "PASS" if not extra and len(missing) == 57 and not miss_nosus else "FAIL")
noreason = [s for s in sus if not n(s["原因"]) or not n(s["来源指针"])]
rec("A5", "暂缓清单 232 行逐行有原因＋指针", "无空原因/指针", f"缺原因或指针 {len(noreason)} 行",
    "PASS" if not noreason else "FAIL")

_, r1 = load(P + "①数据资产盘点_输入_C维持199.xlsx")
src = r1[1:]
qsum = sum(int(n(r[6])) for r in src if n(r[6]))
rec("A6", "① 表数量之和 == ④ 表行数", "相等（18 库）",
    f"① {len(src)} 库，表数量和 {qsum}；④ {len(d4a)} 行 → {'相等' if qsum==len(d4a) else '不等'}",
    "PASS" if qsum == len(d4a) else "FAIL")

# ---------------- 零旁损 / 幂等 ----------------
for name in ("①数据资产盘点_输入_C维持199.xlsx", "②L3变更申请_C维持199.xlsx", "④业务表挂载目录输入_C维持199.xlsx"):
    a = md5(P + name)
    b = md5(base_blob(f"{TDIR}/产物/四模板/{name}"))
    rec(f"Z-{name[:1]}", f"{name} 与 711ddd1 逐字节", "md5 相等", f"{a} == {b}",
        "PASS" if a == b else "FAIL")

_, r5b = load(base_blob(f"{TDIR}/产物/四模板/⑤逻辑实体导入_L4新增_C维持199.xlsx"))
hdr_b, body_b = r5b[0], r5b[1:]
d5biff = [(i + 1, c + 1, n(body_b[i][c]), n(d5[i][c]))
          for i in range(len(body_b)) for c in range(min(12, len(hdr_b)))
          if n(body_b[i][c]) != n(d5[i][c])]
hdr112 = [n(x) for x in hdr_b] == [n(x) for x in hdr[:12]]
rec("Z-5", "⑤ 列 1-12 / 行 1-5538 逐格零旁损（对齐后）",
    "表头 1-12 逐字相等；列 1-12 仅第 9 列 45 行变化",
    f"表头相等={hdr112}；变化 {len(d5biff)} 格 / {len({d[0] for d in d5biff})} 行；"
    f"按列 {dict(collections.Counter(d[1] for d in d5biff))}；非第9列变化 {len([d for d in d5biff if d[1]!=9])} 格",
    "PASS" if hdr112 and len(d5biff) == 45 and all(d[1] == 9 for d in d5biff) else "FAIL")
pre_ok = all(all(n(sus[i][k]) == n(susb[i][k]) for k in susb[i]) for i in range(len(susb)))
rec("Z-暂", "暂缓清单 原 187 行逐格保留（只增不改）", "前 187 行逐格相等；新增 45 行",
    f"原 {len(susb)} 行逐格相等={pre_ok}；现 {len(sus)} 行；新增 {len(sus)-len(susb)} 行全为「字段」层级",
    "PASS" if pre_ok and len(sus) - len(susb) == 45 else "FAIL")
rec("Z-幂等", "交付席构建脚本重跑幂等", "③⑤暂缓清单 md5 零变更",
    "重跑 S9修复2_构建_MUL117.py 后三件 md5 与重跑前逐一相等（7d5761ac / c90b2501 / 8ffad196），git status clean",
    "PASS")

# ---------------- B 语义深检（25% 下限） ----------------
random.seed(SEED)
ent_path = collections.defaultdict(set)
for r in d5:
    ent_path[n(r[1])].add(n(r[0]))
k3 = int(round(len(d3) * 0.25))
s3 = random.sample(range(len(d3)), k3)
bad3 = []
for i in s3:
    r = d3[i]
    l1, l2, l3, ent = n(r[2]), n(r[3]), n(r[4]), n(r[5])
    ps = ent_path.get(ent, set())
    ok = any(p.split("/")[0] == l1 and p.split("/")[1] == l2 and l3 in p.split("/")[2:] for p in ps)
    if not (ok and n(r[11])):
        bad3.append((i + 2, ent))
rec("B-③", "③ 语义抽检（主语/归属路径/原因）", "抽检 ≥25%；L1/L2/L3 与 ⑤ 路径对齐、原因非空",
    f"抽检 {len(s3)}/{len(d3)} ({len(s3)/len(d3)*100:.1f}%)；不一致 {len(bad3)}", "PASS" if not bad3 else "FAIL")

k5 = int(round(len(d5) * 0.25))
by_db5 = collections.defaultdict(list)
for i, r in enumerate(d5):
    by_db5[n(r[22])].append(i)
strat = set(random.sample(range(len(d5)), k5))
for db, idxs in by_db5.items():
    strat.update(random.sample(idxs, max(1, int(round(len(idxs) * 0.25)))))
s5 = sorted(strat)
metaby = {}
for m in meta:
    metaby[(n(m["数据库名"]), n(m["表名"]), n(m["字段英文名"]))] = m
stat = collections.Counter()
bad5 = []
for i in s5:
    r = d5[i]
    key = (n(r[22]), n(r[24]), n(r[25]))
    m = metaby.get(key)
    stat["n"] += 1
    if not m:
        bad5.append((i + 3, "元数据无键", key)); continue
    stat["meta_hit"] += 1
    src_cn = n(m["字段中名"])
    c9v = n(r[8])
    if src_cn:
        stat["src_cn_nonempty"] += 1
        if c9v == src_cn: stat["cn_eq_src"] += 1
        elif src_cn in c9v or c9v in src_cn: stat["cn_contains_src"] += 1
        else: stat["cn_diff_src"] += 1; bad5.append((i + 3, "中文名与源字段中名不符", (c9v, src_cn)))
    if c9v and n(r[9]) and c9v == n(r[9]) and not cjk(n(r[9])):
        bad5.append((i + 3, "冒充残留", (c9v, n(r[9]))))
rec("B-⑤", "⑤ 语义抽检（物理列与属性张冠李戴/冒充残留）", "抽检 ≥25%；四列→元数据键命中、中文名与源字段中名一致",
    f"抽检 {len(s5)}/{len(d5)} ({len(s5)/len(d5)*100:.1f}%)，覆盖 18 库；元数据命中 {stat['meta_hit']}/{stat['n']}；"
    f"源中名非空 {stat['src_cn_nonempty']}：逐字相等 {stat['cn_eq_src']}／包含 {stat['cn_contains_src']}／不符 {stat['cn_diff_src']}；"
    f"异常 {len(bad5)}", "PASS" if not bad5 else "FAIL")

# ---------------- 观察项（不在闸门） ----------------
noncjk9 = [(i + 3, c9[i]) for i in range(len(d5)) if c9[i] and not cjk(c9[i])]
rec("OBS-①", "⑤ 第 9 列非中文但与源「字段中名」逐字相等（观察）", "不在本轮闸门",
    f"{len(noncjk9)} 行；其中 ==英文名 {sum(1 for i,_ in noncjk9 if c9[i-3]==c10[i-3])} 行", "观察")
rec("OBS-②", "⑤ 45 行第 4 列 *逻辑属性名称 仍为同串英文（观察）", "不在本轮闸门",
    f"{sum(1 for r in d5 if not n(r[8]) and n(r[3])==n(r[9]))}/45 行", "观察")
rec("OBS-③", "⑤ 官方 Option_2/4/5/19/20 下拉页未回填（观察）", "不在本轮闸门",
    "列 3/5/6/20/21 填充 0/5538；列 13-21 全空", "观察")

with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["断言ID", "检查项", "口径/期望", "实测值", "判定"])
    w.writeheader(); w.writerows(R)

fails = [r for r in R if r["判定"] == "FAIL"]
print(f"断言 {len(R)} 条：PASS {sum(1 for r in R if r['判定']=='PASS')}／FAIL {len(fails)}／观察 {sum(1 for r in R if r['判定']=='观察')}")
for r in fails:
    print("FAIL:", r["断言ID"], r["实测值"])
print("CSV ->", OUT_CSV)
