# -*- coding: utf-8 -*-
"""E2E-V2 R2-S5 期望值独立复算（15 簇 × 4 维）
只读原始输入（S3-4 @20c5280 / S12 @20c5280 / 批清单），产出与产物分文件的期望面。
运行期 open 钩子硬禁读 产物/R2/S5_*（防 V1「期望值回填」缺陷复现）。
4 维：匹配通道 / 结论L3对象 / 结论对象归属 / T5语义门。N 现取（禁硬编码轮次常数）。
"""
import builtins
import collections
import csv
import hashlib
import os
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

# 阈值常量（QC 规则包 §2.1 R2：可 grep）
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

_BLOCKED = []
_ORIG = builtins.open


def _guard(file, mode="r", *a, **kw):
    p = os.path.abspath(str(file))
    if os.path.abspath(PROD) in p and re.search(r"[/\\]S5_", p):
        _BLOCKED.append(p)
        raise RuntimeError(f"期望复算禁读产物（防回填）：{p}")
    return _ORIG(file, mode, *a, **kw)


builtins.open = _guard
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
    check(d.returncode == 0, "A0", f"输入基线 @{BASE} 零漂移：{rel}")
d = git("diff", "--quiet", "c6d34cb", "--", "20261108_E2E_V2三轮/输入/R2_批清单.csv")
check(d.returncode == 0, "A0", "输入基线 @c6d34cb 零漂移：输入/R2_批清单.csv")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
N = len(prof)
check(N == 15, "A1", f"N（簇/表数）现取 = {N}（禁硬编码）")
check(len(s34) == N, "A1b", f"S34 行数 {len(s34)} == N {N}")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
AR = [tuple("" if v is None else str(v).strip() for v in r)
      for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in AR if a[6]]
ADJ = {a[6]: (a[0], a[2], a[4]) for a in AR if a[6]}
L21 = {a[4] for a in AR if a[4]}
check(len(L3_LIST) == 614, "A1c", f"614 权威 L3 装载 {len(L3_LIST)}")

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

S34 = {(r["表英文名称"], r["数据库名"]): r for r in s34}
fld = collections.defaultdict(list)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    fld[(r["表名"].strip(), r["数据库名"].strip())].append(
        (r["字段英文名"].strip().lower(), r["字段中名"].strip()))

clusters = collections.OrderedDict()
for r in prof:
    clusters.setdefault(r["所属BI业务项"], []).append(r)
check(len(clusters) == N, "A2", f"簇数 {len(clusters)} == N {N}")

ROWS, T6 = [], []
for bi, tabs in clusters.items():
    n = len(tabs)
    keys = [(t["表英文名称"], t["数据库名"].strip()) for t in tabs]
    roles = {S34[k]["内容角色"] for k in keys}
    l3 = S34[keys[0]]["归属L3"]
    check(l3 in ADJ, "A3", f"结论L3对象「{l3}」在 614 在册（{bi}）")
    own = "/".join([x for x in ADJ.get(l3, ("", "", ""))[1:] if x])
    own_full = f"{ADJ.get(l3,('', '', ''))[0]}/{own}" if l3 in ADJ else ""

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

    # 通道：内容角色优先（观测/强报表→T1；配置/维度映射→T2；关系且字段≤15→T3；其余凭证族→T4）
    if roles & ROLE_T1 or strong >= T1_STRONG_MIN:
        ch = "T1"
    elif roles & ROLE_T2:
        ch = "T2"
    elif "关系" in roles and avgf <= T3_AVGF_MAX:
        ch = "T3"
    elif l3 in ADJ:
        ch = "T4"
    else:
        ch = "T5"

    # L5 形态（T6 尺寸/形态条件用）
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

    ROWS.append([bi, ch, l3, own_full, "无宿主" if sem_free else "有宿主",
                 f"{top1_jac:.3f}", max_lcs, top1_l3, l5_top, f"{l5_ratio:.3f}",
                 "是" if size_cond else "否", "是" if t6 else "否", n,
                 "✓" if g1 else "✘", "✓" if g2 else "✘", "✓" if g3 else "✘",
                 "+".join(sorted(roles))])
    if t6:
        T6.append([bi, "、".join(f"{t['表英文名称']}@{t['数据库名']}" for t in tabs), ch, l3,
                   f"{top1_jac:.3f}", max_lcs, l5_top, f"{l5_ratio:.3f}", n])

check(len(ROWS) == N, "A4", f"期望面 {len(ROWS)} 行 == N {N}")
check(not _BLOCKED, "A5", f"防回填硬闸：读取产物 S5_* 次数 = {len(_BLOCKED)}")

os.makedirs(AUD, exist_ok=True)
OUT = f"{AUD}/R2_S5_期望值独立复算.csv"
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["簇键", "期望_匹配通道", "期望_结论L3对象", "期望_结论对象归属", "期望_T5语义门",
                "语义Top1_jac", "最大公共子串(字)", "语义Top1(L3)", "L5形态Top1", "L5Top1占比",
                "尺寸/形态条件", "期望_T6判据命中", "簇规模", "T1结构门", "T2结构门", "T3结构门", "内容角色"])
    w.writerows(ROWS)

with open(f"{AUD}/R2_S5_期望_T6缺口候选.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["簇键", "物理表（表名@库）", "期望_通道", "预期结论L3", "语义Top1_jac",
                "最大公共子串(字)", "L5形态Top1", "L5占比", "簇规模"])
    w.writerows(T6)

with open(f"{AUD}/R2_S5_期望值复算_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
h = hashlib.md5(open(OUT, "rb").read()).hexdigest()
print(f"\n期望面断言 {len(CHECKS)}，FAIL {len(bad)}；T6 候选 {len(T6)}；md5={h[:8]}")
sys.exit(1 if bad else 0)
