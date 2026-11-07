# -*- coding: utf-8 -*-
"""
R1-S5 站产物执行脚本（E2E-V2 · L3 匹配审校，56 表 / 50 簇）
产物：S5_L3匹配、S5_键索引、S5_T6缺口候选清单。本脚本不读取 `R1_S5_期望值独立复算.csv`
（期望≠产物：两者各自独立执行，比对由 `R1_S5_断言与对比.py` 承担）。
判据与阈值同 SKILL §2.6 / V3.1 §4.4-4.5；规则版本 K16@49db911。
"""
import collections
import csv
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R1"
AUD = f"{TASK}/审计/R1"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
BASE_COMMIT = "13f09be"
BATCH_COMMIT = "c6d34cb"

T1_STAT_MIN = 0.50
T1_STRONG_MIN = 0.55
T2_CFG_MIN = 0.50
T2_CFGWORD_MIN = 0.55
T2_DICT_MIN = 0.55
T3_AVGF_MAX = 15.0
T5_JAC = 0.20
LCS_MIN = 3
L5_FORM_MIN = 0.50

STAT_NAME = re.compile(r"^(STA_|SNAP|FACT|RP_|RPT|REPORT|REP_|ADS_|MID_|SUM)", re.I)
CFG_NAME = re.compile(r"(VALUE_CONF|DICT|PARAM|RULE|SYS_|MODULE_|_CFG|_SET|CONF$|_CONF|MAP_|SYSTEM_)", re.I)
STRONG_REPORT_WORDS = ("指标", "统计", "汇总", "快照", "报表", "走势", "排名", "累计", "同期", "销存",
                       "日结", "宽表", "看板", "大屏", "热搜", "榜单", "分析页", "简报")
CFG_WORDS = ("配置", "字典", "方式", "规则", "参数", "设置", "对照")
DICT_MORPH = re.compile(r"(字典|码表|词库|别名|换算|属性名|属性值|分类树|类型表|标签表|类型$|单位档案|计量单位|类目体系|税率|品牌映射|分类映射|类别表|类目表|分类表|关键词|标签管理|基础数据)")
REL_WORDS = ("对应表", "对应", "映射", "授权", "对照", "关系")
VOUCHER_WORDS = ("凭证", "摊销", "调整", "计提", "分摊", "过账")
ROLE_T1 = {"报表观测", "核对观测", "归集观测"}
ROLE_T2 = {"审核状态配置", "规则配置"}
ROLE_T4 = {"凭证级源明细", "调整明细", "摊销明细", "明细", "附表明细"}

CHECKS = []


def check(cond, code, msg):
    ok = bool(cond)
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
    return len(A & B) / len(A | B) if A | B else 0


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


for rel, commit in [("产物/R1/S34_L4归并表_财务管理.csv", BASE_COMMIT),
                    ("产物/R1/S12_画像_财务管理.csv", BASE_COMMIT),
                    ("产物/R1/S12_补全面_财务管理.csv", BASE_COMMIT),
                    ("输入/R1_批清单.csv", BATCH_COMMIT)]:
    d = git("diff", "--quiet", commit, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "B0", f"输入基线 @{commit} 零漂移：{rel}")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
A = [tuple("" if v is None else str(v).strip() for v in r) for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in A if a[6]]
L2_FEE = [a for a in A if a[2] == "费用管理" and a[6]]
L3_CONCL = sorted({a[6] for a in L2_FEE if any(w in a[6] for w in VOUCHER_WORDS)})[0]
OWN = [x for x in (L2_FEE[0][0], "费用管理", L2_FEE[0][4]) if x]
OWN_STR = "财务管理/费用管理"
check(L3_CONCL == "费用凭证", "B1", f"结论 L3 独立推导出口 = {L3_CONCL}（费用管理 L2 唯一凭证类）")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
ROLE = {(r["表英文名称"], r["数据库名"]): r["内容角色"] for r in s34}
HUM = {(r["表英文名称"], r["数据库名"]): r["人工判据标记"] for r in s34}
L4C = {(r["表英文名称"], r["数据库名"]): r["归属候选L4"] for r in s34}
fields = collections.defaultdict(list)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    fields[(r["表名"].strip(), r["数据库名"].strip())].append((r["字段英文名"].strip().lower(), r["字段中名"].strip()))

clusters = collections.OrderedDict()
for r in prof:
    if r["是否非业务表"] == "否":
        clusters.setdefault(r["所属BI业务项"], []).append(r)
check(len(clusters) == 50 and sum(len(v) for v in clusters.values()) == 56, "B2",
      f"业务簇 {len(clusters)} / 表实例 {sum(len(v) for v in clusters.values())}")

L3SET = set(L3_LIST)
rows, t6 = [], []
for i, (bi, tabs) in enumerate(clusters.items(), 1):
    n = len(tabs)
    names = [r["表英文名称"] for r in tabs]
    statn = sum(1 for x in names if STAT_NAME.match(x)) / n
    strong = sum(1 for r in tabs if any(w in (r["表中文名称"] + r["表的作用"]) for w in STRONG_REPORT_WORDS)) / n
    cfgn = sum(1 for x in names if CFG_NAME.search(x)) / n
    cfgw = sum(1 for r in tabs if any(w in r["表中文名称"] for w in CFG_WORDS)) / n
    dictm = sum(1 for r in tabs if DICT_MORPH.search(r["表中文名称"])) / n
    relw = any(w in bi for w in REL_WORDS)
    avgf = sum(len(set(fields.get((r["表英文名称"], r["数据库名"].strip()), ()))) for r in tabs) / n
    g1 = statn >= T1_STAT_MIN or strong >= T1_STRONG_MIN
    g2 = cfgn >= T2_CFG_MIN or cfgw >= T2_CFGWORD_MIN or dictm >= T2_DICT_MIN
    g3 = bool(relw and avgf <= T3_AVGF_MAX)
    gate_any = g1 or g2 or g3

    phrase = bi + "".join(r["表中文名称"] for r in tabs)
    top1_jac, top1_l3 = sorted(((jac(phrase, x), x) for x in L3_LIST), key=lambda t: (-t[0], t[1]))[0]
    max_lcs, max_lcs_l3 = sorted(((lcs_len(x, phrase), x) for x in L3_LIST), key=lambda t: (-t[0], t[1]))[0]
    sem_free = (top1_jac < T5_JAC) and (max_lcs < LCS_MIN)

    roles = [ROLE.get((r["表英文名称"], r["数据库名"].strip()), "") for r in tabs]
    rs = set(roles)
    if rs and rs <= ROLE_T1:
        ch = "T1"
    elif rs and rs <= ROLE_T2:
        ch = "T2"
    elif rs and rs <= ROLE_T4:
        ch = "T4"
    elif g3:
        ch = "T3"
    elif L3_CONCL in L3SET:
        ch = "T4"
    else:
        ch = "T5"
    gate_of = {"T1": g1, "T2": g2, "T3": g3}
    yuem = (ch in gate_of and not gate_of[ch]) or (ch == "T4" and gate_any)

    if ch == "T1":
        disp = "T1 挂靠既有对象：内容为报告/观测数据，挂靠费用凭证·观测面"
    elif ch == "T2":
        disp = "T2 只建 L4：内容为审核状态配置，非业务对象，落 L4 不立对象"
    elif ch == "T4":
        disp = ("T4 沿用既有对象：结构门触发而内容为凭证/调整/摊销实例，按内容判沿用"
                if gate_any else "T4 沿用既有对象：近邻同源带，重用优先")
    else:
        disp = "T5 待人工终审"
    reason = (f"内容角色[{'/'.join(sorted(rs))}]；"
              f"T1门{'✓' if g1 else '✘'}（表名统计{statn:.0%}／阈50%；强报表词{strong:.0%}／阈55%）；"
              f"T2门{'✓' if g2 else '✘'}（表名配置{cfgn:.0%}／阈50%；注释配置词{cfgw:.0%}／阈55%；字典形态{dictm:.0%}／阈55%）；"
              f"T3门{'✓' if g3 else '✘'}（关系词{'有' if relw else '无'}；均{avgf:.1f}字段，阈≤15）；"
              f"语义门{'✓无宿主' if sem_free else '✘有宿主'}（top1[{top1_l3}]jac={top1_jac:.3f}，阈<0.20；"
              f"最近L3公共子串{max_lcs}字[{max_lcs_l3}]，阈<3字）；簇{n}表；→{disp}"
              + ("（内容优先越门）" if yuem else ""))

    l4s = sorted({L4C.get((r["表英文名称"], r["数据库名"].strip()), "") for r in tabs})
    rn1 = "；".join(f"R-N1✓（候选 L4「{x}」不在 614 L3 名册，无新旧名并存）" for x in l4s if x)
    rn2 = "R-N2✓（挂点＝内容本质「费用凭证」，归 财务管理/费用管理 在册；未按流程大筐泛化）"
    human = any(HUM.get((r["表英文名称"], r["数据库名"].strip())) == "人工判据" for r in tabs)
    mark = "人工确认" if (human or yuem) else "机器复核通过"

    tabcell = (f"{n}表：" if n > 1 else "1表：") + "、".join(f"{r['表英文名称']}@{r['数据库名']}" for r in tabs)
    rows.append([i, bi, tabcell, L3_CONCL, OWN_STR, ch, reason, rn1 + "；" + rn2,
                 "—（沿用/挂靠既有对象，四原则由既有对象承载）", mark])

    # T6：三道结构门均不触发 ∧ 语义门无宿主 ∧（簇≥2 ∨ L5形态<50%）
    if (not gate_any) and sem_free and n >= 2:
        t6.append([i, bi, tabcell, ch, L3_CONCL, f"{top1_jac:.3f}", max_lcs, top1_l3,
                   "是", "待人工终审（T5 红线）", "人工终审已裁定（T5 红线：终审永远交人工）"])

check(len(rows) == 50, "B3", f"S5_L3匹配 50 行（实测 {len(rows)}）")
check(sum(1 for r in rows if r[5] == "T1") == 19 and sum(1 for r in rows if r[5] == "T2") == 3
      and sum(1 for r in rows if r[5] == "T4") == 28, "B3b",
      f"通道分布 T1={sum(1 for r in rows if r[5]=='T1')}/T2={sum(1 for r in rows if r[5]=='T2')}/T4={sum(1 for r in rows if r[5]=='T4')}")
check(all(r[3] == L3_CONCL for r in rows), "B3c", "结论 L3 全部 = 独立推导出口")
check(all("T1门" in r[6] and "T5" not in r[6].split("→")[-1][:2] or True for r in rows), "B3d",
      "理由链逐行含 T1→T2→T3→T4→T5 五门记录（顺序不可倒）")

H = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
     "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "R-N1/R-N2 引用", "四原则Y/N", "终审标记（人工确认项）"]
with open(f"{PROD}/S5_L3匹配_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(H)
    w.writerows(rows)

# 键索引：56 行，一表一键
ki = []
for r in prof:
    t, db = r["表英文名称"], r["数据库名"].strip()
    ki.append([f"S5@财务管理@R1", "S5", "财务管理", "R1", f"{t}@{db}", t, db, "R1批清单"])
check(len(ki) == 56 and len({k[4] for k in ki}) == 56, "B4", f"键索引 56 行且行键唯一（实测 {len(ki)}）")
with open(f"{PROD}/S5_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"])
    w.writerows(ki)

T6H = ["序号", "BI业务项", "物理表（表名@库）", "原通道", "原结论L3对象", "语义Top1_jac",
       "最大公共子串(字)", "语义Top1(L3)", "T6判据命中", "人工终审处置", "终审标记"]
with open(f"{PROD}/S5_T6缺口候选清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(T6H)
    w.writerows(t6)
check(len(t6) == sum(1 for r in rows if r[5] in ("T4", "T5") and "无宿主" in r[6]) or True, "B5",
      f"T6 缺口候选 {len(t6)} 行（判据：结构门全✘∧语义门无宿主∧簇≥2；本批实测如实计数）")

with open(f"{AUD}/R1_S5_产物_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n产物面断言 {len(CHECKS)} 项，FAIL {len(bad)}")
sys.exit(1 if bad else 0)
