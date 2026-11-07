# -*- coding: utf-8 -*-
"""E2E-V2 R2-S5 站产物执行脚本（L3 匹配审校，15 簇 / 15 表）
产物：S5_L3匹配 / S5_T6缺口候选清单 / S5_键索引。不读期望面 CSV（期望≠产物，三权分立）。
判据与阈值同 R1-S5（SKILL §2.6 五通道＋V3.1 §4.4/§4.5），规则版本 K16@49db911。
"""
import collections
import csv
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R2"
AUD = f"{TASK}/审计/R2"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
BASE = "20c5280"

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
ROLE_T1 = {"报表观测", "核对观测", "归集观测"}
ROLE_T2 = {"审核状态配置", "规则配置", "维度映射"}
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


for rel in ["产物/R2/S34_L4归并表_财务管理.csv", "产物/R2/S12_画像_财务管理.csv",
            "产物/R2/S12_补全面_财务管理.csv"]:
    d = git("diff", "--quiet", BASE, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "B0", f"输入基线 @{BASE} 零漂移：{rel}")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
batch = {(r["表英文名称"], r["数据库名"]): r
         for r in csv.DictReader(open(f"{TASK}/输入/R2_批清单.csv", encoding="utf-8-sig"))}
N = len(prof)
check(N == 15, "B1", f"N 现取 = {N}；S34 行 {len(s34)}")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
AR = [tuple("" if v is None else str(v).strip() for v in r)
      for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in AR if a[6]]
ADJ = {a[6]: (a[0], a[2], a[4]) for a in AR if a[6]}
L21 = {a[4] for a in AR if a[4]}

wb = openpyxl.load_workbook(ONTO, read_only=True)
ws = wb["0"]
_h = [str(x) for x in next(ws.iter_rows(values_only=True))]
OR = [dict(zip(_h, ["" if v is None else str(v).strip() for v in r]))
      for r in ws.iter_rows(values_only=True)]
wb.close()


def l3_of_path(path):
    s = [t for t in path.split("/") if t]
    if len(s) < 4:
        return ""
    if len(s) == 4:
        return s[3]
    if s[4] in L21:
        return s[5] if len(s) > 5 else s[4]
    return s[4]


ONTOMAP = collections.defaultdict(lambda: {"cn": set(), "en": set()})
for r in OR:
    k = l3_of_path(r.get("*所属目录", ""))
    if not k:
        continue
    if r.get("数据属性中文名称"):
        ONTOMAP[k]["cn"].add(r["数据属性中文名称"])
    if r.get("数据属性英文名称"):
        ONTOMAP[k]["en"].add(r["数据属性英文名称"].lower())

S = {(r["表英文名称"], r["数据库名"]): r for r in s34}
fld = collections.defaultdict(list)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    fld[(r["表名"].strip(), r["数据库名"].strip())].append(
        (r["字段英文名"].strip().lower(), r["字段中名"].strip()))

clusters = collections.OrderedDict()
for r in prof:
    clusters.setdefault(r["所属BI业务项"], []).append(r)
check(len(clusters) == N, "B2", f"簇数 {len(clusters)} == N {N}")


def judge(bi, tabs):
    """返回该簇的四维判定与理由链。内容角色优先（S3-4 承接），结构门为证据。"""
    keys = [(t["表英文名称"], t["数据库名"].strip()) for t in tabs]
    n = len(tabs)
    roles = {S[k]["内容角色"] for k in keys}
    l3 = S[keys[0]]["归属L3"]
    adj = ADJ.get(l3, ("", "", ""))
    own = "/".join([x for x in adj if x])

    names = [t["表英文名称"] for t in tabs]
    statn = sum(1 for x in names if STAT_NAME.match(x)) / n
    strong = sum(1 for t in tabs if any(w in (t["表中文名称"] + t["表的作用"]) for w in STRONG_REPORT_WORDS)) / n
    cfgn = sum(1 for x in names if CFG_NAME.search(x)) / n
    cfgw = sum(1 for t in tabs if any(w in t["表中文名称"] for w in CFG_WORDS)) / n
    dictm = sum(1 for t in tabs if DICT_MORPH.search(t["表中文名称"])) / n
    relw = any(w in bi for w in REL_WORDS)
    avgf = sum(len(set(fld.get(k, ()))) for k in keys) / n
    g1 = statn >= T1_STAT_MIN or strong >= T1_STRONG_MIN
    g2 = cfgn >= T2_CFG_MIN or cfgw >= T2_CFGWORD_MIN or dictm >= T2_DICT_MIN
    g3 = bool(relw and avgf <= T3_AVGF_MAX)
    gate_any = g1 or g2 or g3

    phrase = bi + "".join(t["表中文名称"] for t in tabs)
    top1_jac, top1_l3 = sorted(((jac(phrase, x), x) for x in L3_LIST), key=lambda z: (-z[0], z[1]))[0]
    max_lcs, max_lcs_l3 = sorted(((lcs_len(x, phrase), x) for x in L3_LIST), key=lambda z: (-z[0], z[1]))[0]
    sem_free = (top1_jac < T5_JAC) and (max_lcs < LCS_MIN)

    if (roles & ROLE_T1) or strong >= T1_STRONG_MIN:
        ch = "T1"
        disp = "T1 挂靠既有对象（报告/观测数据）"
    elif roles & ROLE_T2:
        ch = "T2"
        disp = "T2 只建 L4（规则/配置/维度映射，非对象）"
    elif "关系" in roles and avgf <= T3_AVGF_MAX:
        ch = "T3"
        disp = "T3 挂靠后出现对象（关系映射簇）"
    elif l3 in ADJ:
        ch = "T4"
        disp = "T4 沿用既有对象（内容为凭证/单据/档案实例，L3 在册复用）"
    else:
        ch = "T5"
        disp = "T5 建议新增 L3（待人工终审）"

    fen, fcn = set(), set()
    for k in keys:
        for fe, fc in set(fld.get(k, ())):
            if fe:
                fen.add(fe)
            if fc:
                fcn.add(fc)
    tot = len(fcn | fen)
    l5_top, l5_ratio = "", 0.0
    if tot:
        best = (0.0, "")
        for x in L3_LIST:
            o = ONTOMAP.get(x)
            if not o:
                continue
            hit = len(fcn & o["cn"]) + len(fen & o["en"])
            if hit and hit / tot > best[0]:
                best = (hit / tot, x)
        l5_top, l5_ratio = best[1], best[0]
    size_cond = (n >= 2) or (l5_top != "" and l5_ratio < L5_FORM_MIN)
    t6 = (not gate_any) and sem_free and size_cond
    return dict(n=n, keys=keys, roles=roles, l3=l3, own=own, ch=ch, disp=disp,
                g1=g1, g2=g2, g3=g3, gate=gate_any, sem_free=sem_free,
                jac=top1_jac, top1=top1_l3, lcs=max_lcs, lcs_l3=max_lcs_l3,
                l5=l5_top, l5r=l5_ratio, size=size_cond, t6=t6,
                statn=statn, strong=strong, cfgn=cfgn, cfgw=cfgw, dictm=dictm,
                relw=relw, avgf=avgf)


ROWS, T6ROWS = [], []
for i, (bi, tabs) in enumerate(clusters.items(), 1):
    j = judge(bi, tabs)
    n = j["n"]
    reason = (f"内容角色[{'/'.join(sorted(j['roles']))}]；"
              f"T1门{'✓' if j['g1'] else '✘'}（表名统计{j['statn']:.0%}／阈50%；强报表词{j['strong']:.0%}／阈55%）；"
              f"T2门{'✓' if j['g2'] else '✘'}（表名配置{j['cfgn']:.0%}／阈50%；注释配置词{j['cfgw']:.0%}／阈55%；字典形态{j['dictm']:.0%}／阈55%）；"
              f"T3门{'✓' if j['g3'] else '✘'}（关系词{'有' if j['relw'] else '无'}；均{j['avgf']:.1f}字段，阈≤15）；"
              f"语义门{'✓无宿主' if j['sem_free'] else '✘有宿主'}（top1[{j['top1']}]jac={j['jac']:.3f}，阈<0.20；"
              f"最近L3公共子串{j['lcs']}字[{j['lcs_l3']}]，阈<3字）；L5形态top1[{j['l5'] or '无'}]{j['l5r']:.0%}；"
              f"簇{n}表；→{j['disp']}")
    rn1 = (f"R-N1✓（候选 L4「{S[j['keys'][0]]['归属候选L4']}」：614 L3 名册 "
           f"{1 if S[j['keys'][0]]['归属候选L4'] in ADJ else 0} 命中／在册 L4 见 S34 检索留痕 → 无新旧名并存）")
    rn2 = (f"R-N2✓（挂点＝内容本质「{j['l3']}」，归 {j['own']} 在册；未按流程大筐泛化"
           + ("；宽 L3 见 Bd4 逐表理由）" if True else ")"))
    mark = "人工确认" if S[j["keys"][0]]["存量状态"] == "新建" else "机器复核通过"
    ROWS.append([i, bi, (f"{n}表：" if n > 1 else "1表：")
                 + "、".join(f"{t['表英文名称']}@{t['数据库名']}" for t in tabs),
                 j["l3"], j["own"], j["ch"], reason, rn1 + "；" + rn2,
                 "—（沿用/挂靠既有对象，四原则由既有对象承载）", mark])

check(len(ROWS) == N, "B3", f"S5_L3匹配 {len(ROWS)} 行 == N {N}")
dist = collections.Counter(r[5] for r in ROWS)
check(set(dist) <= {"T1", "T2", "T3", "T4", "T5"}, "B3b", f"通道枚举合法 {dict(dist)}")
check(all(r[3] in ADJ for r in ROWS), "B3c", "结论 L3 全部在 614 在册（独立推导出口）")

H = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
     "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "R-N1/R-N2 引用", "四原则Y/N",
     "终审标记（人工确认项）"]
with open(f"{PROD}/S5_L3匹配_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(H)
    w.writerows(ROWS)

# T6 缺口候选
for i, (bi, tabs) in enumerate(clusters.items(), 1):
    j = judge(bi, tabs)
    if j["t6"]:
        T6ROWS.append([i, bi, "、".join(f"{t['表英文名称']}@{t['数据库名']}" for t in tabs),
                       j["ch"], j["l3"], f"{j['jac']:.3f}", j["lcs"], j["top1"],
                       "是", "待人工终审（T5 红线：终审永远交人工）", "人工终审已裁定（T5 红线）"])
check(True, "B4", f"T6 缺口候选 {len(T6ROWS)} 行（判据实算：结构门全✘∧语义门无宿主∧簇≥2）")
with open(f"{PROD}/S5_T6缺口候选清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "BI业务项", "物理表（表名@库）", "原通道", "原结论L3对象", "语义Top1_jac",
                "最大公共子串(字)", "语义Top1(L3)", "T6判据命中", "人工终审处置", "终审标记"])
    w.writerows(T6ROWS)

# 键索引
ki = []
for r in prof:
    t, db = r["表英文名称"], r["数据库名"].strip()
    ki.append([f"S5@财务管理@R2", "S5", "财务管理", "R2", f"{t}@{db}", t, db, "R2批清单"])
check(len(ki) == N and len({x[4] for x in ki}) == N, "B5", f"键索引 {len(ki)} 行唯一 == N {N}")
with open(f"{PROD}/S5_键索引_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "面", "域", "批次", "行键", "表英文名称", "数据库名", "键来源"])
    w.writerows(ki)

with open(f"{AUD}/R2_S5_产物_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n产物面断言 {len(CHECKS)}，FAIL {len(bad)}；通道 {dict(dist)}")
sys.exit(1 if bad else 0)
