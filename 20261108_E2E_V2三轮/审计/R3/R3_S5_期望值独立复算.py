# -*- coding: utf-8 -*-
"""E2E-V2 R3-S5 期望值独立复算（毕业轮，8 簇 × 4 维）
只读原始输入（S3-4 @1713ce4 / S12 / 批清单 / 614 锚点 / 在册 L4）；open 钩子硬禁读 产物/R3/S5_*。
4 维：匹配通道 / 结论L3对象 / 结论对象归属 / T5语义门。N 现取。
L2 单出口（R3 特有）：L2 只从 614 锚点取，**不自行复算**（retail_tax 并列字典序唯一复算点是 S0）。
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
PROD = f"{TASK}/产物/R3"
AUD = f"{TASK}/审计/R3"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
BASE = "1713ce4"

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


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


for rel in ["产物/R3/S34_L4归并表_财务管理.csv", "产物/R3/S12_画像_财务管理.csv",
            "产物/R3/S12_补全面_财务管理.csv", "产物/R3/R3_L1L2建议_财务管理.csv"]:
    d = git("diff", "--quiet", BASE, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "A0", f"输入基线 @{BASE} 零漂移：{rel}")
d = git("diff", "--quiet", "c6d34cb", "--", "20261108_E2E_V2三轮/输入/R3_批清单.csv")
check(d.returncode == 0, "A0", "输入基线 @c6d34cb 零漂移：输入/R3_批清单.csv")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
batch = list(csv.DictReader(open(f"{TASK}/输入/R3_批清单.csv", encoding="utf-8-sig")))
BKEY = [k.strip() for k in batch[0].keys()]
seqcol = BKEY[0]
BATCH = {(r["表英文名称"], r["数据库名"]): r for r in batch}
S34 = {(r["表英文名称"], r["数据库名"]): r for r in s34}
N = len(prof)
check(N == 8 and len(batch) == 8, "A1", f"N 现取 {N}；批清单 {len(batch)}")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
AR = [tuple("" if v is None else str(v).strip() for v in r)
      for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
L3_LIST = [a[6] for a in AR if a[6]]
ADJ = {a[6]: (a[0], a[2], a[4]) for a in AR if a[6]}
L21 = {a[4] for a in AR if a[4]}
check(len(L3_LIST) == 614, "A2", f"614 权威 L3 装载 {len(L3_LIST)}；在册 L3 名集")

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

fld = collections.defaultdict(list)
for r in csv.DictReader(open(f"{PROD}/S12_补全面_财务管理.csv", encoding="utf-8-sig")):
    fld[(r["表名"].strip(), r["数据库名"].strip())].append(
        (r["字段英文名"].strip().lower(), r["字段中名"].strip()))

# L2 单出口：S0 出口值（只读取，不复算）
S0L2 = {r["数据库名"]: r["建议L2"] for r in
        csv.DictReader(open(f"{PROD}/R3_L1L2建议_财务管理.csv", encoding="utf-8-sig"))}
check(set(S0L2) == {"etcloud_his", "CMB_CPS", "retail_tax", "retail_nc"}, "A3",
      f"S0 L2 出口装载 4 库 {S0L2}")

# 通道（内容角色优先，S3-4 承接）
ROLE_CH = {"汇率": "T2", "字典": "T2", "旁路配置": "T2",
           "申报主表": "T4", "附表": "T4",
           "底稿": "T1"}

ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    s = S34[k]
    role = s["内容角色"]
    l3 = s["归属L3"]
    adj = ADJ.get(l3, ("", "", ""))
    l1, l2, l21 = adj
    own = "/".join([x for x in adj if x])
    # 通道：内容角色优先，未能映射时按结构门兜底
    names = [t]
    statn = 1.0 if STAT_NAME.match(t) else 0.0
    strong = 1.0 if any(w in (cn + p["表的作用"]) for w in STRONG_REPORT_WORDS) else 0.0
    cfgn = 1.0 if CFG_NAME.search(t) else 0.0
    cfgw = 1.0 if any(w in cn for w in CFG_WORDS) else 0.0
    dictm = 1.0 if DICT_MORPH.search(cn) else 0.0
    relw = any(w in p["所属BI业务项"] for w in REL_WORDS)
    avgf = len(set(fld.get(k, ())))
    g1 = statn >= T1_STAT_MIN or strong >= T1_STRONG_MIN
    g2 = cfgn >= T2_CFG_MIN or cfgw >= T2_CFGWORD_MIN or dictm >= T2_DICT_MIN
    g3 = bool(relw and avgf <= T3_AVGF_MAX)
    gate_any = g1 or g2 or g3
    ch = ROLE_CH.get(role)
    check(ch is not None, "A4", f"内容角色「{role}」可映射通道（{t}）")

    phrase = p["所属BI业务项"] + cn
    top1_jac, top1_l3 = max(((jac(phrase, x), x) for x in L3_LIST), key=lambda z: (z[0], z[1]))
    max_lcs, max_lcs_l3 = max(((lcs_len(x, phrase), x) for x in L3_LIST), key=lambda z: (z[0], z[1]))
    sem_free = (top1_jac < T5_JAC) and (max_lcs < LCS_MIN)

    fen, fcn = set(), set()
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
    size_cond = (1 >= 2) or (l5_top != "" and l5_ratio < L5_FORM_MIN)
    t6 = (not gate_any) and sem_free and size_cond

    # L2 单出口：S5 不自行复算 L2，只做「L3 → 614 锚点 L2」查表（结构断言见 A6b）。
    # 并列特例 retail_tax：S0 出口=税务管理（并列取字典序，唯一复算点），S5 消费值须与之相等。
    # 其余库「库级出口 vs L3 级归属」属两套口径的合法差异，逐表登记（see A6c），不计违例。
    l2_ok = (l2 == S0L2.get(db))
    ROWS.append([i, t, db, cn, role, ch, l3, own, "无宿主" if sem_free else "有宿主",
                 f"{top1_jac:.3f}", max_lcs, top1_l3, l5_top, f"{l5_ratio:.3f}",
                 "是" if t6 else "否", l2, S0L2.get(db, ""), "是" if l2_ok else "否",
                 "✓" if g1 else "✘", "✓" if g2 else "✘", "✓" if g3 else "✘"])

check(len(ROWS) == N, "A5", f"期望面 {len(ROWS)} 行 == N {N}")
l2bad = [r for r in ROWS if r[17] == "否"]
tie_bad = [r for r in l2bad if r[2] == "retail_tax"]
# A6：并列特例库（retail_tax）——唯一复算点 S0，本站消费值必须等于 S0 出口
check(not tie_bad, "A6",
      f"L2 单出口（并列特例）：retail_tax 消费 L2 == S0 出口值「税务管理」（违 {len(tie_bad)}）")
# A6b：S5 不自行复算 L2 —— 每行 L2 恰等于 614 锚点中该 L3 的 L2（纯查表，无分布统计）
anchor_ok = all(r[15] == ADJ.get(r[6], ("", "", ""))[1] for r in ROWS)
check(anchor_ok, "A6b",
      "S5 不自行复算 L2：8 行 L2 全部 == 614 锚点该 L3 的 L2（L3→L2 查表，无众数/占比计算）")
# A6c：库级出口 vs L3 级归属 差异逐表登记（合法口径差，不计违）
_kv = [r for r in l2bad if r[2] != "retail_tax"]
check(len(_kv) == len(l2bad) and all(r[2] != "retail_tax" for r in _kv), "A6c",
      f"库级出口≠L3级归属 {len(_kv)} 行已逐表登记（"
      + "；".join(f"{r[1]}@{r[2]} 库级{S0L2.get(r[2])}／L3级{r[15]}" for r in _kv) + "）——两套口径，不计违例")

with open(f"{AUD}/R3_S5_L2单出口登记.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["表英文名称", "数据库名", "结论L3对象", "L3级L2（614锚点）", "S0库级出口L2",
                "是否并列特例库", "一致", "判定"])
    for r in ROWS:
        w.writerow([r[1], r[2], r[6], r[15], r[16], "是" if r[2] == "retail_tax" else "否", r[17],
                    "一致" if r[17] == "是" else
                    ("违例（并列特例库必须一致）" if r[2] == "retail_tax"
                     else "合法口径差（库级出口 vs L3级归属，各自唯一出口）")])
check(not _BLOCKED, "A7", f"防回填硬闸：读取产物 S5_* 次数 = {len(_BLOCKED)}")
chdist = collections.Counter(r[5] for r in ROWS)
check(set(chdist) <= {"T1", "T2", "T3", "T4", "T5"}, "A8", f"通道枚举合法 {dict(chdist)}")
check(all(r[5] == BATCH[(r[1], r[2])]["匹配通道"][:2] for r in ROWS), "A9",
      "通道与环节5 原判逐表一致（S5 审校未翻案）" if all(
          r[5] == BATCH[(r[1], r[2])]["匹配通道"][:2] for r in ROWS)
      else "通道与环节5 原判存在差异（须逐条给依据）")

os.makedirs(AUD, exist_ok=True)
OUT = f"{AUD}/R3_S5_期望值独立复算.csv"
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "表英文名称", "数据库名", "表中文名", "内容角色", "期望_匹配通道",
                "期望_结论L3对象", "期望_结论对象归属", "期望_T5语义门", "语义Top1_jac",
                "最大公共子串(字)", "语义Top1(L3)", "L5形态Top1", "L5Top1占比", "期望_T6判据命中",
                "消费L2", "S0出口L2", "L2一致", "T1结构门", "T2结构门", "T3结构门"])
    w.writerows(ROWS)

with open(f"{AUD}/R3_S5_期望值复算_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n期望面断言 {len(CHECKS)}，FAIL {len(bad)}；通道 {dict(chdist)}；md5={md5(OUT)[:8]}")
sys.exit(1 if bad else 0)
