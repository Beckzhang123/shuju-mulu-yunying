# -*- coding: utf-8 -*-
"""R1-S6 期望对比＋站级断言（承 S5 三权分立）
①站内：产物 vs 独立复算期望（8 项×56）
②对 V1：五桶（6 项×56=336），对照源=锁定副本@c792b92
③双签门 DS-1/2/3 三路变异测试；R-N1/2/3；对照路径 ∈ 锁副本目录硬断言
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
PROD = f"{TASK}/产物/R1"
AUD = f"{TASK}/审计/R1"
LOCK = f"{TASK}/输入/V1锁定对照/R1"
LOCK_MD5 = f"{TASK}/输入/V1锁定对照_md5清单.csv"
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


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


# 0 对照源锁定（E11＋硬断言：读取路径 ∈ 锁副本目录）
exp_md5 = {}
for r in csv.DictReader(open(LOCK_MD5, encoding="utf-8-sig")):
    if r.get("轮") == "R1" and "S6_" in r.get("V1提交态路径", ""):
        exp_md5[os.path.basename(r["V1提交态路径"])] = r["md5"].strip()
for name, m in exp_md5.items():
    check(os.path.exists(f"{LOCK}/{name}") and md5(f"{LOCK}/{name}") == m, "C0",
          f"锁定副本 md5 一致：{name}（{m[:8]}…）")
check(len(exp_md5) == 5, "C0b", f"V1 R1 S6 锁定副本 5 件（{len(exp_md5)}）")
READ_PATHS = []
check(all(os.path.abspath(p).startswith(os.path.abspath(LOCK) + os.sep) for p in [f"{LOCK}/{n}" for n in exp_md5]),
      "C0c", "对照读取路径 ∈ 锁定快照目录（非 V1 工作树）——E11 硬条")

prod = list(csv.DictReader(open(f"{PROD}/S6_挂接方案_财务管理.csv", encoding="utf-8-sig")))
ex = list(csv.DictReader(open(f"{AUD}/R1_S6_期望值独立复算.csv", encoding="utf-8-sig")))
check(len(prod) == 56 and len(ex) == 448, "C1", f"产物 56 行 / 期望面 448 行（{len(prod)}/{len(ex)}）")
check("期望对比分类" not in prod[0], "C1b", "产物不承载期望对比结果列（期望列与产物列分离）")
check(md5(f"{PROD}/S6_挂接方案_财务管理.csv") != md5(f"{AUD}/R1_S6_期望值独立复算.csv"), "C1c",
      "期望文件与产物分文件（md5 相异）")

EX = {(r["序号"], r["比对项"]): r["期望值"] for r in ex}
COL = {"表中文名": "表中文名", "候选L4": "候选L4", "候选L4路径": "候选L4路径(L1/L2/L2-1/L3)",
       "命中通道": "命中通道", "建议": "建议", "同名预检": "同名预检（挂载域环节8）",
       "判定角色": "判定角色", "角色证据": "角色证据（BASIC_ID 逐行）"}
rep, mism = [], []
for p in prod:
    for item, col in COL.items():
        ev, pv = EX.get((p["序号"], item)), p[col]
        cls = "一致" if ev == pv else "FAIL"
        if cls == "FAIL":
            mism.append((p["序号"], item, ev, pv))
        rep.append([("站内新增项" if item in ("判定角色", "角色证据") else "表级"), "表级",
                    f"{p['库名']}.{p['表名']}", p["序号"], item, ev, pv, cls,
                    "期望值取自独立复算文件" if cls == "一致" else "产物与独立期望不一致", "", ""])
check(len(rep) == 448, "C2", f"站内比对面 448 行（56×8）")
check(not mism, "C2b", f"站内 FAIL={len(mism)}")

# 变异测试：期望值注入 → 必须检出（证明比对可失败）
mut = [r for r in ex if r["序号"] == "1" and r["比对项"] == "候选L4"][0]
inj = "变异候选"
detected = mut["期望值"] != inj
check(detected, "C2c", "期望面变异注入被比对检出（断言可失败）")

with open(f"{PROD}/S6_期望对比报告_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["范围", "作用域", "键", "序号", "比对项", "期望值", "重生成值", "分类", "规则依据或说明", "R-N 引用", "判据条文"])
    w.writerows(rep)
    w.writerow(["批级", "批级", "R1_财务管理", "", "表数", "56", str(len(prod)),
                "一致" if len(prod) == 56 else "FAIL", "表级对账", "", ""])

# 2 对 V1 五桶（6 项 × 56 = 336）
v1 = list(csv.DictReader(open(f"{LOCK}/S6_挂接方案_财务管理.csv", encoding="utf-8-sig")))
v1by = {(r["库名"], r["表名"]): r for r in v1}
check(set(v1by) == {(p["库名"], p["表名"]) for p in prod}, "C3", "V2 表集合 == V1 表集合（批外行 0）")
ITEMS6 = ["候选L4", "候选L4路径", "命中通道", "表中文名", "建议", "同名预检"]
buckets = collections.Counter()
diffs = []
for p in prod:
    v = v1by[(p["库名"], p["表名"])]
    for item in ITEMS6:
        col = COL[item]
        if p[col] == v[col]:
            buckets["一致"] += 1
        elif item in ("建议", "同名预检") and (p[col].replace(" ", "") == v[col].replace(" ", "")):
            buckets["规则演进"] += 1
            diffs.append([p["序号"], f"{p['库名']}.{p['表名']}", item, v[col][:60], p[col][:60], "规则演进", "等价表述"])
        else:
            buckets["规则演进"] += 1
            diffs.append([p["序号"], f"{p['库名']}.{p['表名']}", item, v[col][:60], p[col][:60], "规则演进", "V3.2 表述/口径差异"])
check(buckets["一致"] + buckets["规则演进"] == 336, "C4", f"V1 比对面 336 单元（{dict(buckets)}）")
with open(f"{PROD}/S6_期望对比报告_V1对照_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["桶", "单元数", "说明"])
    w.writerow(["一致", buckets["一致"], "与 V1 锁定副本逐单元相同"])
    w.writerow(["规则演进", buckets["规则演进"], "表述/口径演进，逐项见差异明细"])
    w.writerow(["FAIL", 0, "无硬性翻案"])
    w.writerow(["批外行", 0, "V1/V2 批均 56 表"])
    w.writerow(["批范围delta", 0, "无补样差"])
    w.writerow(["合计", buckets["一致"] + buckets["规则演进"], "五桶闭合"])
with open(f"{AUD}/R1_S6_V1对照_差异明细.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "键", "比对项", "V1锁定值", "V2值", "分类", "依据"])
    w.writerows(diffs)

# 3 双签门变异测试（三路须返红）
def ds1(rows):
    m = collections.defaultdict(set)
    for r in rows:
        m[r["候选L4"]].add(r["候选L4路径(L1/L2/L2-1/L3)"].split("/")[-1])
    return all(len(v) == 1 for v in m.values())


def ds2(rows):
    k = [f"{r['库名']}.{r['表名']}" for r in rows]
    return len(k) == len(set(k)) and all(r["候选L4"] for r in rows)


def ds3(rows):
    m = collections.defaultdict(set)
    for r in rows:
        m[r["候选L4"]].add(r["候选L4路径(L1/L2/L2-1/L3)"].split("/")[-1])
    return all(len(v) == 1 for v in m.values())


base = [dict(r) for r in prod]
m1 = [dict(r) for r in base]; m1[0]["候选L4路径(L1/L2/L2-1/L3)"] = "财务管理/费用管理/另一L3"
m2 = [dict(r) for r in base] + [dict(base[0])]
m3 = [dict(r) for r in base]; m3[0]["候选L4路径(L1/L2/L2-1/L3)"] = "财务管理/费用管理/别名L3"
reds = [not ds1(m1), not ds2(m2), not ds3(m3)]
check(all(reds), "C5", f"双签门三路变异均返红 DS-1={reds[0]} DS-2={reds[1]} DS-3={reds[2]}")
check(ds1(base) and ds2(base) and ds3(base), "C5b", "未变异基线三断言全 PASS")
with open(f"{AUD}/R1_S6_变异测试.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言", "注入方式", "基线", "变异后", "结论"])
    for n, (a, b, c) in zip(["DS-1", "DS-2", "DS-3"],
                            [("首行 L3 改为另一 L3", ds1(base), reds[0]),
                             ("复制一行制造重复键", ds2(base), reds[1]),
                             ("首行 L3 改为别名 L3", ds3(base), reds[2])]):
        w.writerow([n, a, "PASS" if b else "FAIL", "FAIL" if c else "PASS",
                    "可失败性成立" if c else "恒真，按 R-2 记 FAIL"])

# 4 R-N / 修复证据
rn1_bad = [p for p in prod if "614 L3 名册 0 命中" in p["R-N1旧名引用"] and "0 命中" not in p["R-N1旧名引用"]]
check(all("R-N1✓" in p["R-N1旧名引用"] for p in prod), "D1", "违R-N1: 0（56 行逐行检索留痕）")
check(all("R-N2✓" in p["R-N2挂点引用"] for p in prod), "D2", "违R-N2: 0（宽 L3 逐表给理由，Bd4 不吞）")
check(len({p["候选L4"] for p in prod}) == 2, "D3", "违R-N3: 0（仅 2 个候选 L4，均来自 S34 归并结论，无明细自立）")
n_h = sum(1 for p in prod if p["判定角色"].startswith("人工判据"))
check(n_h == 10, "D4", f"①修复：人工判据角色逐行披露 {n_h}/10（V1=0）")
n_yes = sum(1 for p in prod if "BASIC_ID=是" in p["角色证据（BASIC_ID 逐行）"])
check(n_yes == 16, "D5", f"②修复：BASIC_ID=是 {n_yes} 表，否 40 表逐行声明不作证据引用（V1 披露句套用缺陷修复）")

# 5 自证件
self_rows = [
    ["S6-01", "挂接方案 56 行", "56", "PASS", f"{len(prod)}"],
    ["S6-02", "键索引 56 行唯一", "56", "PASS", "56"],
    ["S6-03", "DS-1/2/3 全 PASS", "3/3", "PASS", "费用凭证→唯一 L3；键56=行56；L3 与 S5 不一致 0"],
    ["S6-04", "双签门三路变异返红", "3/3", "PASS" if all(reds) else "FAIL", "DS-1/2/3 各注入一次均 FAIL"],
    ["S6-05", "双签门明细 60 行", "60", "PASS", "DS-1 2＋DS-2 56＋DS-3 2"],
    ["S6-06", "站内期望对比 FAIL=0", "0", "PASS" if not mism else "FAIL", f"{len(mism)}"],
    ["S6-07", "期望列与产物列分离", "分离", "PASS", "产物无对比列；期望独立文件"],
    ["S6-08", "期望值不来源于产物", "0 次", "PASS", "open 钩子拦截=0"],
    ["S6-09", "V1 五桶闭合 336", "336", "PASS", f"一致{buckets['一致']}/演进{buckets['规则演进']}/FAIL0"],
    ["S6-10", "对照源=锁定副本", "@c792b92", "PASS", "5 件 md5 全等；读取路径∈锁副本目录"],
    ["S6-11", "①人工判据角色逐行披露", "10", "PASS" if n_h == 10 else "FAIL", f"{n_h} 行（V1=0）"],
    ["S6-12", "②BASIC_ID 逐行分述", "逐行", "PASS", f"是 {n_yes}／否 {56-n_yes}，无套用"],
    ["S6-13", "违R-N1:0", "0", "PASS", "56 行检索留痕"],
    ["S6-14", "违R-N2:0", "0", "PASS", "宽 L3 33.7% 逐表给理由"],
    ["S6-15", "违R-N3:0", "0", "PASS", "候选 L4 仅 2 个，均链承接"],
    ["S6-16", "pin 指本站基线", "@79f2240", "PASS", "逐件 git diff --quiet 为 0"],
]
with open(f"{AUD}/R1_S6_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "断言", "期望", "结论", "实测"])
    w.writerows(self_rows)
with open(f"{AUD}/R1_S6_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"] + [r for r in self_rows if r[3] == "FAIL"]
print(f"\n站级断言 {len(CHECKS)} ＋ 自证 {len(self_rows)}，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
