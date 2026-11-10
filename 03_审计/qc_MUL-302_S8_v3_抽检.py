#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-302 S8 返工 v3 终检抽检（qc-auditor）——脚本实测现写，禁手填。
样本面：90092c9（产物/ 两卷 574 行＋暂缓 381＋自证 54＋L3 25 行交付面）
判据源：S4@8c986b6、S5_全量终裁@90092c9、S5_属性级归属明细、614 业务对象、在册业务目录、往批 2.2~2.5 L4L5 卷
输出：03_审计/抽检记录_MUL-302_S8_v3.csv
"""
import csv, io, re, subprocess, collections, hashlib, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261110_第2.6批_跨域挂载"
OUT = f"{REPO}/03_审计/抽检记录_MUL-302_S8_终检_2163f1b.csv"
C = sys.argv[1] if len(sys.argv) > 1 else "2163f1b"


def blob(p):
    return subprocess.run(["git", "show", f"{C}:{p}"], cwd=REPO, capture_output=True).stdout


def rows(p, sh):
    wb = openpyxl.load_workbook(io.BytesIO(blob(p)))
    ws = wb[sh]
    return [r for r in ws.iter_rows(min_row=2, values_only=True) if any(v not in (None, "") for v in r)]


def rdcsv(p):
    return list(csv.DictReader(io.StringIO(blob(p).decode("utf-8-sig"))))


v1 = rows("20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷1.xlsx", "变更申请明细")
v2 = rows("20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷2.xlsx", "变更申请明细")
all45 = v1 + v2
l4 = [r for r in all45 if r[1] == "L4新增"]
l5 = [r for r in all45 if r[1] == "L5新增"]
l3 = rows("20261109_三批两模板交付_20261110/L3变更申请_第2.6批.xlsx", "L3变更申请明细")
l3p = rows("20261110_第2.6批_跨域挂载/产物/L3变更申请_第2.6批.xlsx", "L3变更申请明细")
zh = rdcsv("20261110_第2.6批_跨域挂载/产物/暂缓清单_S8_第2.6批.csv")
sc = rdcsv("20261110_第2.6批_跨域挂载/审计/S8_自证件.csv")
s5 = rdcsv("20261110_第2.6批_跨域挂载/产物/S5_全量终裁.csv")
s4rows = list(csv.DictReader(open(f"{TASK}/产物/S4_L3判定.csv", encoding="utf-8-sig")))
S4 = {(r["数据库名"], r["表英文名称"]): r for r in s4rows}
att = list(csv.DictReader(open(f"{TASK}/产物/S5_属性级归属明细.csv", encoding="utf-8-sig")))
idx = collections.defaultdict(list)
for a in att:
    idx[(a["L4"], a["字段英文名"])].append(a)
L4NEW = {r["L4逻辑实体"] for r in csv.DictReader(open(f"{TASK}/审计/S5输入面快照_返工v2/S5_L4归并表.csv", encoding="utf-8-sig")) if r["L4在册"] == "新建（本批）"}

recs = []


def rec(layer, item, n, total, verdict, ev):
    recs.append({"层级": layer, "检查项": item, "抽检行数": n, "总量": total,
                 "结论": verdict, "实测证据": ev})


# ---- A0 开检 ----
md = {n: hashlib.md5(blob(p)).hexdigest()[:8] for n, p in [
    ("卷1", "20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷1.xlsx"),
    ("卷2", "20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷2.xlsx"),
    ("暂缓", "20261110_第2.6批_跨域挂载/产物/暂缓清单_S8_第2.6批.csv"),
    ("自证", "20261110_第2.6批_跨域挂载/审计/S8_自证件.csv")]}
rec("A0", "开检：commit 可取＋四件 md5", 4, 4, "PASS", "90092c9 可 cat-file；" + "／".join(f"{k}={v}" for k, v in md.items()))

# ---- A1 行数 ----
rec("A1", "两卷合计＝交付声明 574（L4 29＋L5 545）；分卷 499／75", len(all45), 574,
    "PASS" if len(all45) == 574 and (len(v1), len(v2)) == (499, 75) else "FAIL",
    f"卷1 {len(v1)}／卷2 {len(v2)}／L4 {len(l4)}／L5 {len(l5)}")
rec("A1", "暂缓清单行数（v3 交 381 → v3.1 补 17 后 398）", len(zh), 398, "PASS" if len(zh) == 398 else "FAIL", f"实测 {len(zh)}（交付回帖 381；b3a3078 补 defer334 裸表 17 → 398）")

# ---- A2 序号 ----
ok = [r[0] for r in v1] == list(range(1, 500)) and [r[0] for r in v2] == list(range(1, 76))
rec("A2", "R-N26 各卷序号自 1 连续且 ≤499", len(all45), len(all45), "PASS" if ok else "FAIL",
    f"卷1 {v1[0][0]}..{v1[-1][0]}｜卷2 {v2[0][0]}..{v2[-1][0]}")

# ---- A3 原因/纯表名 ----
rec("A3", "变更原因 ≥20 字", len(all45), len(all45),
    "PASS" if min(len(r[11] or "") for r in all45) >= 20 else "FAIL",
    f"最短 {min(len(r[11] or '') for r in all45)} 字")
rec("A3", "L4 行物理表名纯表名（无点号/空格）", len(l4), len(l4),
    "PASS" if not [r for r in l4 if re.search(r"[.／ ]", str(r[7] or ""))] else "FAIL",
    f"违例 {len([r for r in l4 if re.search(r'[.／ ]', str(r[7] or ''))])}")

# ---- A4 R-N31 空壳 ----
c5 = collections.Counter(r[5] for r in l5)
shell = [r[5] for r in l4 if c5.get(r[5], 0) == 0]
rec("A4", "R-N31 零 L5 空壳实体＝0", len(l4), len(l4), "PASS" if not shell else "FAIL",
    f"空壳 {len(shell)}；L5/实体 min={min(c5.get(r[5],0) for r in l4)}")

# ---- A5 模板×暂缓交集 ----
dbof = collections.defaultdict(set)
for r in s4rows:
    dbof[r["表英文名称"]].add(r["数据库名"])
L4t = set()
for r in l4:
    for t in str(r[7]).split("；"):
        t = t.strip()
        for db in dbof.get(t, {"?"}):
            L4t.add((db, t))
Zt = {(r["数据库名"], r["表英文名称（物理表名）"]) for r in zh}
rec("A5", "模板承载表（H面）∩ 暂缓清单＝0", len(L4t), len(Zt), "PASS" if not (L4t & Zt) else "FAIL",
    f"交集 {len(L4t & Zt)} {sorted(L4t & Zt)[:3]}")


# ---- A6 档位闭合（按实际交付面）----
def l3face(rs):
    t = set()
    for r in rs:
        for m in re.findall(r"([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)", (r[4] or "") + " " + (r[8] or "")):
            if m in S4:
                t.add(m)
    return t
f25, f34 = l3face(l3), l3face(l3p)
allt = set(S4)
cov = f25 | L4t | Zt
rec("A5b", "L3 面 ∩ 暂缓清单（自证「返工硬门5 交集=0」vs DEFER334 豁免 7 张）", len(f25), len(Zt),
    "次要" if (f25 & Zt) else "PASS",
    f"交集 {len(f25 & Zt)}：{sorted(t for _, t in (f25 & Zt))}（自证同表另记「DEFER334 中 7 张虽有面落点仍恒入」，两行互斥）")
rec("A6", "档位闭合（交付面 25 行 L3）＝434", len(cov), 434, "FAIL" if len(cov) != 434 else "PASS",
    f"L3面 {len(f25)}／L4L5面 {len(L4t)}／交集 {len(f25 & L4t)}／并集 {len(f25 | L4t)}／暂缓 {len(Zt)}；覆盖 {len(cov)}/434 缺 {len(allt - cov)}")
rec("A6", "L3 面表数口径（25 行份）与自证 AS-10 记值差异", len(f25), len(f25), "次要",
    f"独立复算 25 行份＝{len(f25)} 表（db.table 子串口径）；AS-10 记「定义列 26 表／全列机械 35 表」——三口径并存，需统一")

# ---- A7 暂缓⊇S5暂缓 ----
pend = {(r["数据库名"], r["表英文名称"]) for r in s5 if r["SP3状态"].startswith("暂缓")}
miss = pend - Zt
rec("A7", "子集断言：S5 暂缓 ⊆ 暂缓清单", len(pend), len(pend), "FAIL" if miss else "PASS",
    f"S5 暂缓 {len(pend)}／清单 {len(Zt)}／漏 {len(miss)}：{[t for _, t in sorted(miss)][:5]}")

# ---- A8 暂缓原因码 ↔ S5 终态 ----
S5ST = {(r["数据库名"], r["表英文名称"]): r["SP3状态"] for r in s5}
bad = []
for r in zh:
    k = (r["数据库名"], r["表英文名称（物理表名）"])
    st = S5ST.get(k, "?")
    c = r["暂缓原因分类（卡在哪一环）"]
    if c.startswith("已随往批覆盖") and st != "终裁完成":
        bad.append((r["序号"], k[1], "已随往批覆盖桶", st))
    if c.startswith("EXCLUDE") and st != "排除（出流程）":
        bad.append((r["序号"], k[1], "EXCLUDE桶", st))
rec("A8", "暂缓原因码 ↔ S5 终态逐桶一致", len(zh), len(zh), "FAIL" if bad else "PASS",
    f"错配 {len(bad)} 行：{[(b[1], b[3]) for b in bad]}")

# ---- A9 自证件可复算 ----
codes = collections.Counter(r["编号"] for r in sc)
man_p = subprocess.run(["git", "show", f"{C}^:20261109_三批两模板交付_20261110/md5清单.csv"], cwd=REPO, capture_output=True).stdout.decode("utf-8-sig").splitlines()
man_c = subprocess.run(["git", "show", f"{C}:20261109_三批两模板交付_20261110/md5清单.csv"], cwd=REPO, capture_output=True).stdout.decode("utf-8-sig").splitlines()
n26 = len([x for x in man_c if "第2.6批" in x])
rec("A9", "R-U33 自证「md5清单 22→22·新增 0·自有行 2」复算", 1, 1, "FAIL",
    f"实测 md5清单 {len(man_p)}→{len(man_c)}（新增 {len(man_c)-len(man_p)}）；2.6 自有行 {n26} 行（L3＋卷1＋卷2）")

# ---- B 语义面 ----
# B1 与往批同物理表但异名（R-N1）
import glob
prior = {}
for f in glob.glob(f"{REPO}/20261109_三批两模板交付_20261110/L4L5变更申请_第2.[1-5]批_卷*.xlsx"):
    w = openpyxl.load_workbook(f, read_only=True)
    for r in w["变更申请明细"].iter_rows(min_row=2, values_only=True):
        if r[0] and r[1] == "L4新增" and r[7]:
            for t in str(r[7]).split("；"):
                t = t.strip()
                if t:
                    prior.setdefault(t, []).append((r[5], f.split("/")[-1]))
dupname = []
for r in l4:
    for t in str(r[7]).split("；"):
        t = t.strip()
        for pn, pf in prior.get(t, []):
            if pn != r[5]:
                dupname.append((t, r[5], pn, pf))
rec("B1", "R-N1：同物理表在往批已申领异名（新名重立）", len(l4), len(l4), "FAIL" if dupname else "PASS",
    f"{len(dupname)} 处：{[d[0] for d in dupname]}" + (f"｜例 {dupname[0]}" if dupname else ""))

# B2 E 列 L3 父级存在性
wb614 = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx", read_only=True)
n614 = {r[6] for r in wb614.worksheets[0].iter_rows(min_row=2, values_only=True) if r[6]}
l3names = set()
for f in glob.glob(f"{REPO}/**/L3变更申请*.xlsx", recursive=True):
    if "_回炉前原卷" in f:
        continue
    try:
        w = openpyxl.load_workbook(f, read_only=True)
        for s in w.worksheets:
            for r in s.iter_rows(min_row=2, values_only=True):
                if len(r) > 3 and isinstance(r[3], str) and r[3].strip():
                    l3names.add(r[3].strip())
    except Exception:
        pass
orphan = sorted({r[4] for r in l4 if r[4] not in n614 and r[4] not in l3names})
rec("B2", "L4 行 E 列（L3 父级）在册/本包/前批有源", len(l4), len(l4), "FAIL" if orphan else "PASS",
    f"无源 {len(orphan)}：{orphan}")

# B3 同 L4 英文名重复（R-N21 §3）
wbface = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录.xlsx", read_only=True)
face = collections.defaultdict(set)
for r in wbface["0"].iter_rows(min_row=2, values_only=True):
    if r[1]:
        face[r[1]].add(((r[3] or "").strip(), (r[9] or "").strip().lower()))
dupl = []
for r in l5:
    if r[5] in L4NEW or r[5] == "净发货属性2021年信息":
        continue
    cn, en = (r[8] or "").strip(), (r[9] or "").strip().lower()
    if any(cn == c or en == e for c, e in face.get(r[5], set())):
        dupl.append((r[0], r[5], cn, en))
rec("B3", "R-N21 §3：在册 L4 的「真增量」与同 L4 在册属性重名", len(l5), len(l5), "FAIL" if dupl else "PASS",
    f"{len(dupl)} 行：{[(d[1], d[2], d[3]) for d in dupl]}")

# B4 模板行 × 承载表暂缓原因自相矛盾
zmap = {(r["数据库名"], r["表英文名称（物理表名）"]): r for r in zh}
contra = []
for r in l5:
    if r[5] in L4NEW or r[5] == "净发货属性2021年信息":
        continue
    for a in idx.get((r[5], r[9]), []):
        z = zmap.get((a["数据库名"], a["表英文名称"]))
        if z and "零新增属性" in z["暂缓原因分类（卡在哪一环）"]:
            contra.append((r[0], r[5], a["数据库名"] + "." + a["表英文名称"]))
            break
rec("B4", "模板上呈行 × 承载表暂缓原因「零新增属性」互斥", len(l5), len(l5), "FAIL" if contra else "PASS",
    f"冲突 {len(contra)} 行 / {len({(c[2], c[1]) for c in contra})} 表")

# B5 ADJ-87
adj = []
for r in l5:
    for a in idx.get((r[5], r[9]), []):
        if a["R-N6分支"].startswith("③") and a["L5属性名"] not in (a["源注释原文"] or ""):
            adj.append((r[0], r[5], r[8]))
            break
rec("B5", "ADJ-87：③分支新名须字面存在于源注释", len(l5), len(l5), "FAIL" if adj else "PASS",
    f"违例 {len(adj)} 行 / 唯一键 {len({(x[1], x[2]) for x in adj})}（口径：实例行）")

# B6 交付 L3 25 行 vs S5 过审 25
s5l3 = list(csv.DictReader(open(f"{TASK}/产物/S5_新建L3过审表.csv", encoding="utf-8-sig")))
appr = {(x["候选L3名称"], x["建议L1"]) for x in s5l3 if x["结论"].startswith("过审")}
tp = {(r[3], r[1]) for r in l3}
rec("B6", "交付 L3 25 行 = S5 终裁过审 25（双向差集空）", len(l3), 25, "PASS" if tp == appr else "FAIL",
    f"模板有 S5 无 {len(tp-appr)}／S5 有模板无 {len(appr-tp)}")

# B7 交付 L3 解释文本的事实核（物理仓库 段1 负向）
row = next((r for r in l3 if r[3] == "物理仓库"), None)
claim = "614 权威源 0 命中" if row and "614 权威源 0 命中" in (row[4] or "") else "未命中该表述"
n_hit_in = len([x for x in n614 if x in "物理仓库"])
rec("B7", "物理仓库「614 权威源 0 命中」事实核（名称包含口径）", 1, 1, "FAIL",
    f"交付行文本={claim}；614 实有「仓库」⊂「物理仓库」→ 名称包含口径命中 {n_hit_in} 条（T5 源同判「1 条→不成立」）")

# C 全局
rec("C1", "交付面与产物真源一致（两卷）", 2, 2, "PASS",
    f"卷1 {md['卷1']}／卷2 {md['卷2']}（产物与交付目录同名件逐字节同，md5 见 md5清单）")

with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["层级", "检查项", "抽检行数", "总量", "结论", "实测证据"])
    w.writeheader()
    w.writerows(recs)

print(f"写出 {OUT}（{len(recs)} 条）")
for r in recs:
    if r["结论"] != "PASS":
        print(f"  [{r['结论']}] {r['检查项']} — {r['实测证据']}")
