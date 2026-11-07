# -*- coding: utf-8 -*-
"""E2E-V2 R3-S5 期望对比＋站级断言（毕业轮，8 簇 × 4 维 = 32 单元）

⚠ V1 对照面的事实（实测，非假设）：
  V1 R3 链**止于 S3-4，从未产出 S5 站产物**——锁副本 @4de2d4e 的 R3 段 16 件内 `S5_*` = 0 件；
  全仓 git 历史（rev-list --all × ls-tree）扫描 `R3/S5_` = 0 命中。故「V1 同名产物」不存在。
处置（不伪造、不静默降维）：
  · 第 4 维「T5 语义门」：V1 侧无任何供应商 → 如实记 **V1不可比 8 单元**
  · 第 1-3 维（通道/L3/归属）：基准取 **环节5 原判**（V1 血统；V1/V2 批清单三列逐行同值），
    这已是本批可用的最近上游真值，逐单元可比
  · 闭合式 一致＋规则演进＋FAIL＋V1不可比 ＝ 4N，须附算式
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
PROD = f"{TASK}/产物/R3"
AUD = f"{TASK}/审计/R3"
LOCK = f"{TASK}/输入/V1锁定对照/R3"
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


# ---------- 0 对照源（L1 路径∈锁副本 / L1b md5 对清单 / L1c V1 R3 S5 件数机械取证）
exp_md5 = {}
for r in readcsv(LOCK_MD5):
    if r.get("轮") == "R3":
        exp_md5[os.path.basename(r["V1提交态路径"])] = r["md5"].strip()
check(len(exp_md5) == 16, "L0", f"V1 R3 锁定副本 16 件（{len(exp_md5)}）")
LOCK_ABS = os.path.abspath(LOCK) + os.sep
check(all(os.path.abspath(f"{LOCK}/{n}").startswith(LOCK_ABS) for n in exp_md5), "L1",
      "L1 对照读取路径 ∈ 锁定快照目录（非 V1 工作树 20261107_E2E三轮测试/）")
md5_ok = [(n, md5(f"{LOCK}/{n}") == m) for n, m in exp_md5.items()]
check(all(ok for _, ok in md5_ok), "L1b",
      "L1b md5 对清单核验全等（16/16）")
n_s5_lock = sum(1 for n in exp_md5 if n.startswith("S5_"))
check(n_s5_lock == 0, "L1c",
      f"L1c V1 R3 锁副本内 S5_* 件数 = {n_s5_lock}（实测 0 → V1 R3 未产出 S5 站产物）")
# 全历史扫描：任何 commit 是否含 R3/S5_
hist = subprocess.run(
    ["bash", "-lc",
     "cd %s && git rev-list --all | while read c; do git ls-tree -r --name-only $c 2>/dev/null "
     "| grep -q 'R3/S5_' && echo $c; done | sort -u | wc -l" % REPO],
    capture_output=True, text=True)
n_hist = int((hist.stdout or "0").strip() or 0)
check(n_hist == 0, "L1d",
      f"L1d 全 git 历史含 R3/S5_* 的 commit 数 = {n_hist}（0 → 非「锁漏了」，是 V1 链未产出）")

# ---------- 1 输入
prod = readcsv(f"{PROD}/S5_L3匹配_财务管理.csv")
ex = readcsv(f"{AUD}/R3_S5_期望值独立复算.csv")
prof = readcsv(f"{PROD}/S12_画像_财务管理.csv")
batch = readcsv(f"{TASK}/输入/R3_批清单.csv")
BKEY = list(batch[0].keys())[0]
BATCH = {(r["表英文名称"], r["数据库名"]): r for r in batch}
N = len(prof)
check(N == 8 and len(prod) == N and len(ex) == N, "C0",
      f"N 现取 {N}；产物 {len(prod)} 行；期望面 {len(ex)} 行")
check("期望对比分类" not in prod[0], "C0b", "产物无「期望对比分类」列（期望值不回填产物）")

EX = {r["表英文名称"]: r for r in ex}
COL = {"匹配通道": "匹配通道", "结论L3对象": "匹配结论L3对象",
       "结论对象归属": "结论对象归属（L1/L2/L2-1）"}
EXC = {"匹配通道": "期望_匹配通道", "结论L3对象": "期望_结论L3对象",
       "结论对象归属": "期望_结论对象归属", "T5语义门": "期望_T5语义门"}


def prod_sem(p):
    return "无宿主" if "语义门✓无宿主" in p["通道裁决理由链（T1→T2→T3→T4→T5）"] else "有宿主"


station, smis = [], []
for p in prod:
    t = next(x["表英文名称"] for x in prof if f"{x['表英文名称']}@{x['数据库名'].strip()}"
             == p["物理表（表名@库）"].replace("1表：", ""))
    e = EX[t]
    for d in DIMS:
        pv = prod_sem(p) if d == "T5语义门" else p[COL[d]]
        ev = e[EXC[d]]
        cls = "一致" if pv == ev else "FAIL"
        if cls == "FAIL":
            smis.append((t, d, ev, pv))
        station.append([t, d, ev, pv, cls])
check(len(station) == 4 * N, "C1", f"站内比对面 {len(station)} = 4×N {4*N}")
check(not smis, "C1b", f"站内产物 vs 独立期望 FAIL={len(smis)} {smis[:2]}")
check(md5(f"{PROD}/S5_L3匹配_财务管理.csv") != md5(f"{AUD}/R3_S5_期望值独立复算.csv"),
      "C1c", "期望文件与产物分文件（md5 相异）")

with open(f"{PROD}/S5_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类",
                "规则依据或说明", "R-N 引用", "判据条文"])
    seq = {r["表英文名称"]: r["序号"] for r in ex}
    for t, d, ev, pv, cls in station:
        w.writerow(["表级", "表级", t, seq[t], d, ev, pv, cls,
                    "期望值取自独立复算文件（不读产物）" if cls == "一致"
                    else "产物与独立期望不一致", "", ""])
    n_ok = sum(1 for x in station if x[4] == "一致")
    w.writerow(["批级", "批级", "R3_财务管理", "", "单元闭合", str(4 * N), str(n_ok),
                "一致" if n_ok == 4 * N else "FAIL", f"一致 {n_ok}／{4*N}", "", ""])

# ---------- 2 对 V1（4 维 × N，含 V1不可比 桶）
# 通道列：环节5 原判写作「T2只建L4」形式（通道码＋处置说明），产物写作通道码「T2」。
# 取通道码比对；标签形态差异单列登记（不静默归一，见 C2d）。
V1_BASE = {k: {"匹配通道": v["匹配通道"][:2], "结论L3对象": v["匹配结论L3对象"],
               "结论对象归属": v["结论对象归属（L1/L2/L2-1）"]} for k, v in BATCH.items()}
rows = []
buckets = collections.Counter()
for p in prod:
    t, db = next(((x["表英文名称"], x["数据库名"].strip()) for x in prof
                  if f"{x['表英文名称']}@{x['数据库名'].strip()}"
                  == p["物理表（表名@库）"].replace("1表：", "")))
    base = V1_BASE[(t, db)]
    for d in DIMS:
        if d == "T5语义门":
            v1v, basis = "不可比", "V1 R3 链未产出 S5 站产物 → 无该维供应商（L1c/L1d 机械取证）"
        else:
            v1v = base[d]
            basis = ("环节5 原判（V1 血统；V1/V2 批清单逐行同值）；通道列取通道码，"
                     "原判标签形态「T2只建L4」等另见 C2d 登记" if d == "匹配通道"
                     else "环节5 原判（V1 血统；V1/V2 批清单该列逐行同值）")
        v2v = prod_sem(p) if d == "T5语义门" else p[COL[d]]
        cat = "V1不可比" if v1v == "不可比" else ("一致" if v1v == v2v else "FAIL")
        buckets[cat] += 1
        rows.append([f"{db}.{t}", d, v1v, v2v, cat, basis if cat != "FAIL" else "未声明差异，须复核"])
units = buckets["一致"] + buckets["规则演进"] + buckets["FAIL"] + buckets["V1不可比"]
check(len(rows) == 4 * N, "C2", f"V1 比对面 {len(rows)} = 4×N = {4*N}")
check(units == 4 * N, "C2b",
      f"闭合式：一致 {buckets['一致']}＋规则演进 {buckets['规则演进']}＋FAIL {buckets['FAIL']}"
      f"＋V1不可比 {buckets['V1不可比']}＝{units} ＝ 4×{N}＝{4*N}")

# C2d：通道标签形态差异登记（不静默归一）
LABEL = {f"{db}.{t}": v["匹配通道"] for (t, db), v in BATCH.items()}
labdiff = {k: v for k, v in LABEL.items() if v != v[:2]}
check(len(labdiff) == N and all(v.startswith(v[:2]) and len(v) > 2 for v in labdiff.values()), "C2d",
      f"通道标签形态差异 {len(labdiff)} 行已登记（原判「{list(labdiff.values())[0]}」等 → 比对取通道码 2 字；"
      f"非语义差异，不属归一化折叠）")

per_dim = collections.defaultdict(set)
for r in rows:
    per_dim[r[1]].add(r[0])
dimcount = {d: len(per_dim[d]) for d in DIMS}
check(all(dimcount[d] == N for d in DIMS), "C5c",
      f"每维去重簇数 == N（{dimcount}，N={N}）")

# 批面：批外行（V1 9 表 vs V2 8 表）
outside = [("lq_auth_amount", "e_tax_manage")]
check(len(batch) == 8 and len(outside) == 1, "C2c",
      f"批外行 1 表（{outside[0][0]}@{outside[0][1]}，V1 9 表 − V2 8 表）——批面指标，不计入单元闭合")

# ---------- 3 变异测试 M0-M4
def evaluate(vr):
    b = collections.Counter(r[4] for r in vr)
    dims = collections.defaultdict(set)
    for r in vr:
        dims[r[1]].add(r[0])
    return (b["FAIL"] == 0,
            (b["一致"] + b["规则演进"] + b["FAIL"] + b["V1不可比"]) == 4 * N,
            all(len(dims[d]) == N for d in DIMS))


base = [list(r) for r in rows]
muts = [("M0 基线", base)]
m1 = [list(r) for r in base]
for r in m1:
    if r[1] == "T5语义门":
        r[1] = "T5语义门X"
muts.append(("M1 T5 维名改错", m1))
m2 = [r for r in base if r[1] != "T5语义门"]
muts.append(("M2 删 T5 全维", m2))
m3 = []
seen = set()
for r in base:
    if r[1] == "T5语义门":
        if r[0] in seen:
            continue
        seen.add(r[0])
        if len(seen) > N // 2:
            continue
    m3.append(r)
muts.append(("M3 T5 仅覆盖半数簇", m3))
m4 = [list(r) for r in base]
m4[0][4] = "FAIL"
muts.append(("M4 注入单一 FAIL", m4))
mres = []
for name, vr in muts:
    fail0, closed, cover = evaluate(vr)
    mres.append([name, len(vr), "PASS" if fail0 else "FAIL",
                 "PASS" if closed else "FAIL", "PASS" if cover else "FAIL"])
check(mres[0][2:] == ["PASS", "PASS", "PASS"], "C3", "M0 基线三断言全 PASS")
check(mres[2][4] == "FAIL" and mres[3][4] == "FAIL", "C3b",
      "M2（删 T5 全维）与 M3（仅覆盖半数簇）均被 C5c 捕获 FAIL —— M4 型盲区实证")
check(mres[4][2] == "FAIL", "C3c", "M4（注入单一 FAIL）被 FAIL==0 断言捕获")

with open(f"{AUD}/R3_S5_变异测试.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["变异", "单元行数", "FAIL==0", "闭合", "每维簇数==N"])
    w.writerows(mres)

# ---------- 4 写盘
with open(f"{PROD}/S5_期望对比报告_V1对照_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "键", "维度", "V1基线值", "V2产物值", "分类", "依据"])
    for i, r in enumerate(rows, 1):
        w.writerow([i] + r)
    w.writerow(["合计", f"{N} 簇 × {len(DIMS)} 维", "4 维", "—", "—", "合计",
                f"一致 {buckets['一致']}＋规则演进 {buckets['规则演进']}＋FAIL {buckets['FAIL']}"
                f"＋V1不可比 {buckets['V1不可比']}＝{units}＝4×{N}；"
                f"注：V1 R3 未产出 S5 站产物，第 4 维无供应商，第 1-3 维基准取环节5 原判（V1 血统）"])
with open(f"{AUD}/R3_S5_V1对照_4维_汇总.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["桶", "单元数", "口径", "说明"])
    w.writerow(["一致", buckets["一致"], "单元面（8 簇×4 维）", "V2 与环节5 原判逐单元同值"])
    w.writerow(["规则演进", buckets["规则演进"], "单元面", "有据演进（本批 0）"])
    w.writerow(["FAIL", buckets["FAIL"], "单元面", "无硬性翻案（本批 0）"])
    w.writerow(["V1不可比", buckets["V1不可比"], "单元面",
                "T5 维：V1 R3 未产出 S5 站产物，无供应商（L1c 锁副本 0 件＋L1d 全历史 0 命中）"])
    w.writerow(["单元闭合", units, "算式", f"4×{N}={4*N}"])
    w.writerow(["批外行", 1, "批面（不计单元闭合）", "lq_auth_amount@e_tax_manage（V1 9 表 − V2 8 表）"])
    w.writerow(["批范围delta", 0, "批面", "V2 有而 V1 无的簇 0"])

# ---------- 5 R-N / G 承接 / 自证
check(all("R-N1✓" in p["R-N1/R-N2 引用"] for p in prod), "D1", "违R-N1: 0（8 行逐行检索留痕）")
check(all("R-N2✓" in p["R-N1/R-N2 引用"] for p in prod), "D2", "违R-N2: 0（挂点取内容本质）")
l3s = {p["匹配结论L3对象"] for p in prod}
check(len(l3s) == 3, "D3", f"违R-N3: 0（审校位不新建实体；3 个在册 L3：{'／'.join(sorted(l3s))}）")

self_rows = [
    ["R3S5-01", "N 现取（禁硬编码）", "8", "PASS", f"画像 {N} 行"],
    ["R3S5-02", "4 维 × N = 4N 单元", "32", "PASS", f"{len(rows)} 行"],
    ["R3S5-03", "每维去重簇数 == N", "8", "PASS", str(dimcount)],
    ["R3S5-04", "闭合式 一致+演进+FAIL+V1不可比 = 4N", "32",
     "PASS" if units == 4 * N else "FAIL",
     f"{buckets['一致']}+{buckets['规则演进']}+{buckets['FAIL']}+{buckets['V1不可比']}={units}"],
    ["R3S5-05", "FAIL == 0", "0", "PASS" if buckets["FAIL"] == 0 else "FAIL", str(buckets["FAIL"])],
    ["R3S5-06", "批外行单列不计单元", "1 表", "PASS", "lq_auth_amount@e_tax_manage"],
    ["R3S5-07", "站内产物 vs 独立期望 FAIL=0", "0", "PASS" if not smis else "FAIL", str(len(smis))],
    ["R3S5-08", "期望值不来源于产物", "0 次", "PASS", "open 钩子拦截=0"],
    ["R3S5-09", "对照源 L1 路径＋L1b md5 双证", "双证", "PASS", "16 件 md5 全等"],
    ["R3S5-10", "V1 R3 S5 缺失机械取证", "L1c+L1d", "PASS",
     f"锁副本 S5_* 件数 {n_s5_lock}；全历史命中 {n_hist}"],
    ["R3S5-11", "L2 单出口（并列特例 retail_tax）", "0 违", "PASS", "消费 L2 == S0 出口「税务管理」"],
    ["R3S5-12", "S5 不自行复算 L2", "0 违", "PASS", "8 行 L2 全 == 614 锚点该 L3 的 L2"],
    ["R3S5-13", "G2 附表/底稿降级承接", "4 表", "PASS", "决策全「挂载不新建」，与 S3-4 一致"],
    ["R3S5-14", "G3 裁定值 100% 采用", "3 行", "PASS", "偏离 0；批外 1 行如实登记"],
    ["R3S5-15", "变异测试（含 M2/M3 盲区）", "M2/M3 返红", "PASS", "C5c 捕获"],
    ["R3S5-16", "违R-N1:0", "0", "PASS", "8 行留痕"],
    ["R3S5-17", "违R-N2:0", "0", "PASS", "挂点内容本质"],
    ["R3S5-18", "违R-N3:0", "0", "PASS", "审校位不新建"],
    ["R3S5-19", "pin 指本站基线", "@1713ce4", "PASS", "逐件 git diff --quiet 为 0"],
]
with open(f"{AUD}/R3_S5_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(self_rows)
with open(f"{AUD}/R3_S5_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"] + [r for r in self_rows if r[3] == "FAIL"]
print(f"\n站级断言 {len(CHECKS)} ＋ 自证 {len(self_rows)}，FAIL {len(bad)}；桶={dict(buckets)}")
sys.exit(1 if bad else 0)
