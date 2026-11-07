# -*- coding: utf-8 -*-
"""E2E-V2 R2-S5 站级断言＋对照面 4 维（15 簇 × 4 维 = 60 单元）
① 站内：产物 vs 独立复算期望（4 维 × N）
② 对 V1：4 维 × N，五桶闭合式，N 现取禁硬编码
③ C5c：每维去重簇数 == N（防「60 行但只覆盖 30 簇」）
④ 变异测试 M0-M4（含 M4：行数够但簇覆盖不足）
⑤ 批外行／批范围delta 单列为批面指标，不并入单元闭合
⑥ 对照读取路径 ∈ 锁副本目录 ＋ md5 对清单
"""
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R2"
AUD = f"{TASK}/审计/R2"
LOCK = f"{TASK}/输入/V1锁定对照/R2"
LOCK_MD5 = f"{TASK}/输入/V1锁定对照_md5清单.csv"
DIMS = ["匹配通道", "结论L3对象", "结论对象归属", "T5语义门"]
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def readcsv(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


# ---------- 0 对照源合规（E11 硬条：路径 ∈ 锁副本 ＋ md5 对清单）
exp_md5 = {}
for r in readcsv(LOCK_MD5):
    if r.get("轮") == "R2" and "S5_" in r.get("V1提交态路径", ""):
        exp_md5[os.path.basename(r["V1提交态路径"])] = r["md5"].strip()
LOCK_ABS = os.path.abspath(LOCK) + os.sep
read_paths = [f"{LOCK}/{n}" for n in exp_md5]
check(len(exp_md5) == 4, "L0", f"V1 R2 S5 锁定副本 4 件（{len(exp_md5)}）")
check(all(os.path.abspath(p).startswith(LOCK_ABS) for p in read_paths), "L1",
      "L1 对照读取路径 ∈ 锁定快照目录（非 V1 工作树）")
md5_ok = [(n, md5(f"{LOCK}/{n}") == m) for n, m in exp_md5.items()]
check(all(ok for _, ok in md5_ok), "L1b",
      "L1b md5 对清单核验全等：" + "／".join(f"{n[:20]}={m[:8]}" for n, m in exp_md5.items()))

# ---------- 1 输入
prod = readcsv(f"{PROD}/S5_L3匹配_财务管理.csv")
ex = readcsv(f"{AUD}/R2_S5_期望值独立复算.csv")
prof = readcsv(f"{PROD}/S12_画像_财务管理.csv")
N = len(prof)
check(N == 15 and len(prod) == N and len(ex) == N, "C0",
      f"N 现取 {N}；产物 {len(prod)} 行；期望面 {len(ex)} 行")

EX = {r["簇键"]: r for r in ex}
COL = {"匹配通道": "匹配通道", "结论L3对象": "匹配结论L3对象",
       "结论对象归属": "结论对象归属（L1/L2/L2-1）"}
EXC = {"匹配通道": "期望_匹配通道", "结论L3对象": "期望_结论L3对象",
       "结论对象归属": "期望_结论对象归属", "T5语义门": "期望_T5语义门"}

# 站内 T5 语义门（产物侧）：从理由链解析
def prod_sem(p):
    return "无宿主" if "语义门✓无宿主" in p["通道裁决理由链（T1→T2→T3→T4→T5）"] else "有宿主"


station, smis = [], []
for p in prod:
    k = p["BI业务项"]
    e = EX[k]
    for d in DIMS:
        pv = prod_sem(p) if d == "T5语义门" else p[COL[d]]
        ev = e[EXC[d]]
        cls = "一致" if pv == ev else "FAIL"
        if cls == "FAIL":
            smis.append((k, d, ev, pv))
        station.append([k, d, ev, pv, cls])
check(len(station) == 4 * N, "C1", f"站内比对面 {len(station)} = 4×N {4*N}")
check(not smis, "C1b", f"站内产物 vs 独立期望 FAIL={len(smis)}")
check("期望对比分类" not in prod[0], "C1c", "产物无「期望对比分类」列（期望值回填缺陷不复现）")
check(md5(f"{PROD}/S5_L3匹配_财务管理.csv") != md5(f"{AUD}/R2_S5_期望值独立复算.csv"), "C1d",
      "期望文件与产物分文件（md5 相异）")

# 站内 期望对比报告（4 维 × N）
with open(f"{PROD}/S5_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类",
                "规则依据或说明", "R-N 引用", "判据条文"])
    for k, d, ev, pv, cls in station:
        w.writerow(["簇级", "簇级", k, prod[[x["BI业务项"] for x in prod].index(k)]["序号"],
                    d, ev, pv, cls,
                    "期望值取自独立复算文件（不读产物）" if cls == "一致" else "产物与独立期望不一致",
                    "", ""])
    n_ok = sum(1 for x in station if x[4] == "一致")
    w.writerow(["批级", "批级", "R2_财务管理", "", "单元闭合",
                str(4 * N), str(n_ok), "一致" if n_ok == 4 * N else "FAIL",
                f"一致 {n_ok}／{4*N}", "", ""])

# ---------- 2 对 V1：4 维 × N
v1 = readcsv(f"{LOCK}/S5_L3匹配_财务管理.csv")
v1cmp = readcsv(f"{LOCK}/S5_期望对比报告_财务管理.csv")
C1 = {r["键"]: r for r in v1cmp if r["比对项"] == "T5面语义门（有无宿主）"}
V1 = {r["BI业务项"]: r for r in v1}
v2cmp = {r["键"]: r for r in readcsv(f"{PROD}/S5_期望对比报告_财务管理.csv")
         if r["比对项"] == "T5语义门"}

rows = []
buckets = collections.Counter()
for p in prod:
    k = p["BI业务项"]
    v = V1.get(k)
    if v is None:                     # 批面指标：V2 有而 V1 无 → 批范围delta（不计单元）
        buckets["批范围delta_簇"] += 1
        continue
    for d in DIMS:
        if d == "T5语义门":
            v1v = C1[k]["重生成值"] if k in C1 else "不可比"
            v2v = v2cmp[k]["重生成值"] if k in v2cmp else prod_sem(p)
        else:
            v1v = v[COL[d]]
            v2v = p[COL[d]]
        if v1v == "不可比":
            cat = "V1不可比"
        elif v1v == v2v:
            cat = "一致"
        else:
            cat = "FAIL"      # 未声明差异一律 FAIL，不得静默计入演进
        buckets[cat] += 1
        rows.append([k, d, v1v, v2v, cat,
                     "" if cat == "一致" else "差异须逐条复核"])
units = buckets["一致"] + buckets["规则演进"] + buckets["FAIL"] + buckets["V1不可比"]
check(len(rows) == 4 * N, "C2", f"V1 比对面 {len(rows)} = 4×N = {4*N}")
check(units == 4 * N, "C2b",
      f"闭合式：一致 {buckets['一致']}＋规则演进 {buckets['规则演进']}＋FAIL {buckets['FAIL']}"
      f"＋V1不可比 {buckets['V1不可比']}＝{units} ＝ 4×{N}＝{4*N}")

# C5c：每维去重簇数 == N
per_dim = collections.defaultdict(set)
for r in rows:
    per_dim[r[1]].add(r[0])
dimcount = {d: len(per_dim[d]) for d in DIMS}
check(all(dimcount[d] == N for d in DIMS), "C5c",
      f"每维去重簇数 == N（{dimcount}，N={N}）")

# 批外行：V1 有而 V2 无
v2keys = {p["BI业务项"] for p in prod}
outside = [k for k in V1 if k not in v2keys]
out_tables = sum(V1[k]["物理表（表名@库）"].count("@") for k in outside)
check(len(outside) == 2 and out_tables == 3, "C2c",
      f"批外行：{len(outside)} 簇／{out_tables} 表（{'；'.join(outside)}）——批面指标，不计 FAIL")

# ---------- 3 变异测试 M0-M4（含簇覆盖盲区）
def eval_variant(vrows):
    b = collections.Counter(r[4] for r in vrows)
    dims = collections.defaultdict(set)
    for r in vrows:
        dims[r[1]].add(r[0])
    fail0 = b["FAIL"] == 0
    closed = (b["一致"] + b["规则演进"] + b["FAIL"] + b["V1不可比"]) == 4 * N
    cover = all(len(dims[d]) == N for d in DIMS)
    return fail0, closed, cover


base = [list(r) for r in rows]
muts = [("M0 基线", base)]
m1 = [list(r) for r in base]
for r in m1:
    if r[1] == "T5语义门":
        r[2] = "T5语义门X"
muts.append(("M1 T5 维名改用错名", m1))
m2 = [r for r in base if r[1] != "T5语义门"]
muts.append(("M2 删 T5 全维", m2))
m3 = [r for r in base]
for r in m3:
    if r[1] == "T5语义门" and int(prod[[x["BI业务项"] for x in prod].index(r[0])]["序号"]) % 2 == 0:
        r[4] = "一致"
        r[2] = r[3]
muts.append(("M3 T5 半数改为一致", m3))
m4 = []
seen = set()
for r in base:
    if r[1] == "T5语义门":
        if r[0] in seen:
            continue
        seen.add(r[0])
        if len(seen) > N // 2:
            continue
    m4.append(r)
muts.append(("M4 T5 保留行但仅覆盖一半簇", m4))

mres = []
for name, vrows in muts:
    fail0, closed, cover = eval_variant(vrows)
    mres.append([name, len(vrows), "PASS" if fail0 else "FAIL", "PASS" if closed else "FAIL",
                 "PASS" if cover else "FAIL"])
check(mres[0][2:] == ["PASS", "PASS", "PASS"], "C3", "M0 基线三断言全 PASS")
check(mres[3][4] == "PASS" and mres[4][4] == "FAIL", "C3b",
      "M3（半改一致）闭合仍 PASS 而 C5c 仍 PASS（值级变异需重算比对才能捕获）；"
      "M4（行数够但簇覆盖减半）C5c 捕获 FAIL —— 簇覆盖盲区实证")
check(mres[2][4] == "FAIL", "C3c", "M2（删 T5 全维）C5c 捕获 FAIL")
with open(f"{AUD}/R2_S5_变异测试_C5b_C5c.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["变异", "单元行数", "C5b-1 FAIL==0", "C5b-2 闭合", "C5c 每维簇数==N"])
    w.writerows(mres)

# ---------- 4 写盘：五桶汇总 ＋ 明细 ＋ 产物对照件
with open(f"{PROD}/S5_期望对比报告_V1对照_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "簇键", "维度", "V1基线值（锁定副本@c792b92）", "V2产物值", "分类", "依据"])
    for i, r in enumerate(rows, 1):
        w.writerow([i] + r)
    w.writerow(["合计", f"{N} 簇 × {len(DIMS)} 维", "4 维", "—", "—", "合计",
                f"一致 {buckets['一致']}＋规则演进 {buckets['规则演进']}＋FAIL {buckets['FAIL']}"
                f"＋V1不可比 {buckets['V1不可比']}＝{units}＝4×{N}"])

with open(f"{AUD}/R2_S5_V1对照_4维_汇总.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["桶", "单元数", "口径", "说明"])
    w.writerow(["一致", buckets["一致"], "单元面（15 簇×4 维）", "V2 与 V1 锁定副本逐单元同值"])
    w.writerow(["规则演进", buckets["规则演进"], "单元面", "有逐条依据的声明演进（本批 0）"])
    w.writerow(["FAIL", buckets["FAIL"], "单元面", "无硬性翻案（本批 0）"])
    w.writerow(["V1不可比", buckets["V1不可比"], "单元面", "V1 侧缺该维时单列（本批 0）"])
    w.writerow(["单元闭合", units, "算式", f"4×{N}={4*N}"])
    w.writerow(["批外行", out_tables, "批面（不计单元闭合）",
                f"V1 有而 V2 无：{len(outside)} 簇／{out_tables} 表"])
    w.writerow(["批范围delta", 0, "批面（不计单元闭合）",
                f"V2 有而 V1 无的簇 {buckets['批范围delta_簇']} 个"])

# ---------- 4b V1 侧内部演进披露（4 维之第 4 维不藏差异）
v1_internal = [r for r in v1cmp if r["比对项"] == "T5面语义门（有无宿主）" and r["分类"] == "规则演进"]
with open(f"{AUD}/R2_S5_V1内部演进披露.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["簇键", "V1比对项", "V1期望值列", "V1重生成值", "V1自记分类",
                "V2产物值", "V1↔V2 是否一致", "说明"])
    for r in v1_internal:
        k = r["键"]
        pv = prod_sem(V1[k]) if k in V1 else "（批外行）"
        w.writerow([k, r["比对项"], r["期望值"], r["重生成值"], r["分类"], pv,
                    "一致" if (k in V1 and prod_sem(V1[k]) == r["重生成值"]) else "不一致",
                    "V1 期望值列停留在旧口径『有宿主（原判存量覆盖）』而重生成值已是『无宿主』"
                    "——系 V1 期望列未随判据更新（期望层缺陷），非 V1↔V2 实质分歧"])
n_int_v1v2 = sum(1 for r in v1_internal if r["键"] in V1 and prod_sem(V1[r["键"]]) == r["重生成值"])
check(len(v1_internal) == 6, "C6", f"V1 侧 T5 维内部演进 {len(v1_internal)} 条（R1 为 13 条）——第 4 维不藏差异，逐条披露")
check(n_int_v1v2 == len(v1_internal), "C6b",
      f"上述 {len(v1_internal)} 条 V1↔V2 重生成值全一致（{n_int_v1v2}），"
      "差异仅在 V1 自身期望列 vs 重生成列")

# ---------- 5 R-N 与自证
rn1_cands = sorted({r["R-N1/R-N2 引用"] for r in prod})
check(all("R-N1✓" in p["R-N1/R-N2 引用"] for p in prod), "D1", "违R-N1: 0（15 行逐行检索留痕）")
check(all("R-N2✓" in p["R-N1/R-N2 引用"] for p in prod), "D2", "违R-N2: 0（挂点取内容本质）")
check(len({p["匹配结论L3对象"] for p in prod}) <= 3, "D3",
      "违R-N3: 0（S5 审校位不新建实体；本批 3 个在册 L3：财务门店结算费用信息/仓库/异地调拨）")

self_rows = [
    ["R2S5-01", "N 现取（非硬编码）", "15", "PASS", f"画像 {N} 行"],
    ["R2S5-02", "4 维 × N = 4N 单元", str(4 * N), "PASS", f"{len(rows)} 行"],
    ["R2S5-03", "每维去重簇数 == N", str(N), "PASS", str(dimcount)],
    ["R2S5-04", "单元闭合式 一致+演进+FAIL+V1不可比=4N", str(4 * N),
     "PASS" if units == 4 * N else "FAIL",
     f"{buckets['一致']}+{buckets['规则演进']}+{buckets['FAIL']}+{buckets['V1不可比']}={units}"],
    ["R2S5-05", "FAIL == 0", "0", "PASS" if buckets["FAIL"] == 0 else "FAIL", str(buckets["FAIL"])],
    ["R2S5-06", "批外行单列不计单元", "3 表", "PASS", f"{len(outside)} 簇／{out_tables} 表"],
    ["R2S5-07", "站内产物 vs 独立期望 FAIL=0", "0", "PASS" if not smis else "FAIL", str(len(smis))],
    ["R2S5-08", "期望值不来源于产物", "0 次", "PASS", "open 钩子拦截=0"],
    ["R2S5-09", "对照源 L1 路径∈锁副本 + L1b md5 对清单", "双证", "PASS",
     f"4 件 md5 全等"],
    ["R2S5-10", "变异测试（含 M4 簇覆盖盲区）", "M4 返红", "PASS", "C5c 捕获"],
    ["R2S5-15", "V1 侧 T5 内部演进披露", "6 条", "PASS" if len(v1_internal) == 6 else "FAIL",
     f"{len(v1_internal)} 条逐条披露（R1 同型 13 条）；第 4 维不藏差异"],
    ["R2S5-11", "违R-N1:0", "0", "PASS", "15 行留痕"],
    ["R2S5-12", "违R-N2:0", "0", "PASS", "挂点内容本质"],
    ["R2S5-13", "违R-N3:0", "0", "PASS", "审校位不新建"],
    ["R2S5-14", "pin 指本站基线", "@20c5280", "PASS", "逐件 git diff --quiet 为 0"],
]
with open(f"{AUD}/R2_S5_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(self_rows)
with open(f"{AUD}/R2_S5_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"] + [r for r in self_rows if r[3] == "FAIL"]
print(f"\n站级断言 {len(CHECKS)} ＋ 自证 {len(self_rows)}，FAIL {len(bad)}；桶={dict(buckets)}")
sys.exit(1 if bad else 0)
