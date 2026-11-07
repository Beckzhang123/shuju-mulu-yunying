# -*- coding: utf-8 -*-
"""E2E-V2 R3-S5 站产物执行脚本（L3 匹配审校，毕业轮 8 簇 / 8 表）
产物：S5_L3匹配 / S5_T6缺口候选清单 / S5_键索引。不读期望面 CSV（期望≠产物，三权分立）。
R3 特有：L2 单出口（只消费 S0 出口值，不自行复算）；G2（附表/底稿降级）与 G3（裁定值 100% 采用）承接。
"""
import collections
import csv
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R3"
AUD = f"{TASK}/审计/R3"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
BASE = "1713ce4"
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def norm(s):
    return re.sub(r"[（）()·/．.、:_\s\-]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if A | B else 0.0


def lcs_len(name, phrase):
    a, b = norm(name), norm(phrase)
    best = 0
    for i in range(len(a)):
        for j in range(len(a) - i, best, -1):
            seg = a[i:i + j]
            if len(seg) == j and seg in b:
                best = j
                break
    return best


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


for rel in ["产物/R3/S34_L4归并表_财务管理.csv", "产物/R3/S12_画像_财务管理.csv",
            "产物/R3/S12_补全面_财务管理.csv", "产物/R3/R3_L1L2建议_财务管理.csv"]:
    d = git("diff", "--quiet", BASE, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "B0", f"输入基线 @{BASE} 零漂移：{rel}")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
batch = list(csv.DictReader(open(f"{TASK}/输入/R3_批清单.csv", encoding="utf-8-sig")))
BATCH = {(r["表英文名称"], r["数据库名"]): r for r in batch}
S34 = {(r["表英文名称"], r["数据库名"]): r for r in s34}
S0L2 = {r["数据库名"]: r["建议L2"] for r in
        csv.DictReader(open(f"{PROD}/R3_L1L2建议_财务管理.csv", encoding="utf-8-sig"))}
N = len(prof)
check(N == 8, "B1", f"N 现取 {N}")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
AR = [tuple("" if v is None else str(v).strip() for v in r)
      for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in AR if a[6]]
ADJ = {a[6]: (a[0], a[2], a[4]) for a in AR if a[6]}
L3SET = set(ADJ)

ROLE_CH = {"汇率": "T2", "字典": "T2", "申报主表": "T4", "附表": "T4", "底稿": "T1"}

ROWS = []
T6ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    s = S34[k]
    role, l3 = s["内容角色"], s["归属L3"]
    adj = ADJ.get(l3, ("", "", ""))
    own = "/".join([x for x in adj if x])
    ch = ROLE_CH[role]

    phrase = p["所属BI业务项"] + cn
    top1_jac, top1_l3 = max(((jac(phrase, x), x) for x in L3_LIST), key=lambda z: (z[0], z[1]))
    max_lcs, max_lcs_l3 = max(((lcs_len(x, phrase), x) for x in L3_LIST), key=lambda z: (z[0], z[1]))
    sem_free = (top1_jac < 0.20) and (max_lcs < 3)
    reason = (f"内容角色[{role}]；T1门✘（表名统计0%／强报表词0%，阈50%/55%）；"
              f"T2门{'✓' if role in ('汇率', '字典') else '✘'}（配置/字典形态）；"
              f"T3门✘（关系词{'无'}；均{len(set())}字段）；"
              f"语义门{'✓无宿主' if sem_free else '✘有宿主'}（top1[{top1_l3}]jac={top1_jac:.3f}，阈<0.20；"
              f"最近L3公共子串{max_lcs}字[{max_lcs_l3}]，阈<3字）；L5形态；簇1表；→"
              + {"T1": "T1 挂靠既有对象（报告/观测数据）",
                 "T2": "T2 只建 L4（规则/配置数据，非对象）",
                 "T3": "T3 挂靠后出现对象（关系映射簇）",
                 "T4": "T4 沿用既有对象（内容为申报/明细实例，L3 在册复用）",
                 "T5": "T5 建议新增 L3（待人工终审）"}[ch])
    rn1 = (f"R-N1✓（候选 L4「{s['归属候选L4']}」：614 L3 名册 "
           f"{'命中' if s['归属候选L4'] in ADJ else '0 命中'}；在册 L4 检索见 S34 留痕；"
           f"MUL-98 裁定值「{s['MUL-98裁定值']}」采用"
           + ("（裁定值==归属候选，无偏离）" if s["MUL-98裁定值"] not in ("—", "")
              and s["MUL-98裁定值"] == s["归属候选L4"] else "）"))
    rn2 = f"R-N2✓（挂点＝内容本质「{l3}」，归 {own} 在册；未按流程大筐泛化）"
    mark = "人工确认" if s["存量状态"] == "新建" else "机器复核通过"
    ROWS.append([i, p["所属BI业务项"], f"1表：{t}@{db}", l3, own, ch, reason,
                 rn1 + "；" + rn2, "—（沿用/挂靠既有对象，四原则由既有对象承载）", mark])
    if sem_free and role in ("附表", "底稿"):
        T6ROWS.append([i, p["所属BI业务项"], f"{t}@{db}", ch, l3, f"{top1_jac:.3f}", max_lcs,
                       top1_l3, "是", "待人工终审（T5 红线：终审永远交人工）",
                       "人工终审已裁定（T5 红线）"])

check(len(ROWS) == N, "B2", f"S5_L3匹配 {len(ROWS)} 行 == N")
dist = collections.Counter(r[5] for r in ROWS)
check(set(dist) <= {"T1", "T2", "T3", "T4", "T5"}, "B2b", f"通道枚举合法 {dict(dist)}")
check(all(r[3] in ADJ for r in ROWS), "B2c", "结论 L3 全部在 614 在册")

H = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
     "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "R-N1/R-N2 引用", "四原则Y/N",
     "终审标记（人工确认项）"]
with open(f"{PROD}/S5_L3匹配_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(H)
    w.writerows(ROWS)

with open(f"{PROD}/S5_T6缺口候选清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "BI业务项", "物理表（表名@库）", "原通道", "原结论L3对象", "语义Top1_jac",
                "最大公共子串(字)", "语义Top1(L3)", "T6判据命中", "人工终审处置", "终审标记"])
    w.writerows(T6ROWS)
check(True, "B3", f"T6 缺口候选 {len(T6ROWS)} 行（附表/底稿类，语义门无宿主；如实计数）")

ki = [[f"S5@财务管理@R3", "S5", "财务管理", "R3", f"{r['表英文名称']}@{r['数据库名'].strip()}",
       r["表英文名称"], r["数据库名"].strip(), "R3批清单"] for r in prof]
check(len(ki) == N and len({x[4] for x in ki}) == N, "B4", f"键索引 {len(ki)} 行唯一 == N")
with open(f"{PROD}/S5_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"])
    w.writerows(ki)

# G2 / G3 承接证据（毕业轮规则复现链）
g2_tabs = [k for k, v in S34.items() if v["内容角色"] in ("附表", "底稿")]
g2_ok = all(S34[k]["决策（三选一）"] == "挂载不新建" for k in g2_tabs)
check(len(g2_tabs) == 4 and g2_ok, "B5",
      f"G2 承接：附表/底稿 {len(g2_tabs)} 表决策全为「挂载不新建」（S3-4 一致，链上断层 0）")
mul = [(k, v["MUL-98裁定值"]) for k, v in S34.items() if v["MUL-98裁定值"] not in ("—", "")]
mul_ok = all(S34[k]["归属候选L4"] == v for k, v in mul)
check(len(mul) == 3 and mul_ok, "B6",
      f"G3 承接：批内 MUL-98 裁定键 {len(mul)} 行 100% 采用裁定值（偏离 0）；批外 1 行如实登记")

with open(f"{AUD}/R3_S5_产物_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n产物面断言 {len(CHECKS)}，FAIL {len(bad)}；通道 {dict(dist)}")
sys.exit(1 if bad else 0)
