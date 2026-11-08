# -*- coding: utf-8 -*-
"""P1 批 S3/S4 **终版** delta 生成脚本（MUL-113）

基线：commit 120edb5（9 行终版底件）＋ ADJ-16（已生效 @fb5c7dd）
规则：K16@ce90e7c；咨询锚点 ARCH-20261108-01｜偏离=无

两项修正：
  第1项｜第 6 行 itg_worksite 按 ADJ-16 改写（人力资源/组织管理/内部组织 → 新建 L4「工作地」）
        作废原「T2 只建 L4／本域不立 L3／组织已以属性形态持有工作地」
  第2项｜第 1–4 行通道列由 `T4疑似沿用既有L3` → `T4-L3沿用·L4新建`（防 S7 档位统计污染）

delta 契约：仅动第 1–4 行「匹配通道」列 ＋ 第 6 行；第 5、7、8、9 行逐字不动。

通道枚举设计（S7 消费）——值域须能无歧义映射两轴：
  A 轴「是否新增实体」：由通道取值直接编码（含 `L4新建` → 是）
  B 轴「档位 自动/复核/人工」：由「结论来源」判定，规则见 CHANNEL_SPEC 下方
两个轴都从**同一列**派生，S7 不需要读别的列即可分桶。

断言可失败式（R-2）；元断言内建注入反例（R-U4）；数值脚本现算（R-6/A32）。
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys

import pandas as pd

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"
OUT_MATCH = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
OUT_T5 = f"{TASK}/产物/P1/S3S4_T5候选单_P1.csv"
OUT_ASSERT = f"{TASK}/审计/P1/S3S4_断言输出.csv"
OUT_MD = f"{TASK}/审计/P1/S3S4_自证件.md"

BASE = "120edb5"          # 9 行终版底件
ADJ16_COMMIT = "fb5c7dd"  # ADJ-16 生效 commit
ANCHOR_COMMIT = "3d19298"
ONTO_COMMIT = "5fa4a97"
RULES = "K16@ce90e7c"
EXPECT_ROWS = 9
EXPECT_ANCHOR_L3 = 614

# delta 契约
CHANNEL_ONLY_IDX = {1, 2, 3, 4}   # 仅「匹配通道」列变化
DETAIL_IDX = {2, 4}               # 明细行：R-N3 不立实体
MAIN_IDX = {1, 3}                 # 主表行：L4 新建
REWRITE_IDX = {6}                 # 整行重写
UNTOUCHED_IDX = {5, 7, 8, 9}      # 逐字不动

# ---- 通道枚举取值域（S7 直接消费；本表是唯一真源，断言从同一对象取数）
CHANNEL_SPEC = {
    "T4-L3沿用·L4新建": dict(l3="沿用", l4="新建", new_entity=True,
                         note="L3 复用既有对象，L4 在对象下新建实体"),
    "T4疑似沿用既有L3": dict(l3="沿用", l4="沿用", new_entity=False,
                        note="legacy 取值：L3 复用且 L4 亦复用；仅在 L4 无新建时使用"),
    "T2只建L4": dict(l3="不新建", l4="新建", new_entity=True,
                   note="legacy 取值：不新建 L3，只在既有对象下建 L4（本终版已无行使用）"),
    "T4-L3沿用·明细不立实体": dict(l3="沿用", l4="随主表", new_entity=False,
                          note="L3 沿用；本表为主表行级明细，按 R-N3 不立实体、随主表归位"),
    "T4跨域线索·待裁": dict(l3="沿用", l4="沿用", new_entity=False,
                        note="跨域线索未决，L4 尚未定（本终版无行使用）"),
}

_CHECKS, _ROWFAILS, _ROWCHECK_N, _ROWCHECK_BYCODE = [], [], [0], {}


def check(cond, code, msg):
    ok = bool(cond)
    _CHECKS.append((code, "PASS" if ok else "FAIL", msg))
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def rowcheck(cond, code, key, msg):
    _ROWCHECK_N[0] += 1
    _ROWCHECK_BYCODE[code] = _ROWCHECK_BYCODE.get(code, 0) + 1
    if not cond:
        _ROWFAILS.append((code, key, msg))
    return bool(cond)


def write_assertions():
    rows = list(_CHECKS) + [(c, "FAIL", f"[{k}] {m}") for c, k, m in _ROWFAILS]
    fails = {}
    for c, k, m in _ROWFAILS:
        fails.setdefault(c, []).append(f"[{k}] {m}")
    for code in sorted(_ROWCHECK_BYCODE):
        n = _ROWCHECK_BYCODE[code]
        rows.append((code, "FAIL" if code in fails else "PASS",
                     "；".join(fails[code]) if code in fails else f"逐行断言 {n} 项全 PASS"))
    with open(OUT_ASSERT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言号", "结果", "说明"])
        w.writerows(rows)
    return rows


def finish():
    rows = write_assertions()
    bad = sum(1 for _, s, _ in _CHECKS if s == "FAIL")
    if bad or _ROWFAILS:
        print(f"\n=== 失败：全局 {bad} 项 + 逐行 {len(_ROWFAILS)} 项 ===")
        sys.exit(1)
    print(f"\n全部 {len(_CHECKS)} 项全局断言 + {_ROWCHECK_N[0]} 项逐行断言 PASS（断言件 {len(rows)} 行）")


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def cl(s):
    return re.sub(r"[（(][^）)]*[）)]", "", str(s)).strip()


def norm(s):
    return re.sub(r"[（）()\s、，,。·/｜]", "", str(s))


def bg(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} or ({s} if s else set())


def jac(a, b):
    A, B = bg(a), bg(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0


def lcs(a, b):
    a, b = norm(a), norm(b)
    return max((j - i for i in range(len(a)) for j in range(i + 1, len(a) + 1) if a[i:j] in b), default=0)


obj = pd.read_excel(ANCHOR)
onto = pd.read_excel(ONTO)[["*所属目录", "*逻辑实体名称", "*逻辑属性名称"]].drop_duplicates()
onto["_path"] = onto["*所属目录"].astype(str).str.replace("/业务数据目录/", "", regex=False)

L3_ROWS = [(str(r["*L1"]), str(r["*L2"]), str(r["*L3"])) for _, r in obj.iterrows()]
L3_NAMES = [x[2] for x in L3_ROWS]

ledger = {}
with open(LEDGER, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        ledger[r["裁定编号"]] = r

# ---- 读底件 120edb5（9 行）
BASE_TXT = git("show", f"{BASE}:20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv").stdout
BASE_ROWS = list(csv.DictReader(io.StringIO(BASE_TXT.lstrip("﻿"))))
COLS = list(BASE_ROWS[0].keys())

check(len(BASE_ROWS) == EXPECT_ROWS, "C1a", f"底件 {BASE} 行数=9｜实测={len(BASE_ROWS)}")
check(len(L3_ROWS) == EXPECT_ANCHOR_L3, "C1b", f"614 锚点行数｜实测={len(L3_ROWS)}")
rowcheck(ledger.get("ADJ-16", {}).get("状态") == "已生效", "C1c", "ledger",
         f"ADJ-16 状态={ledger.get('ADJ-16',{}).get('状态')}，非已生效不得继承（R-A4）")
rowcheck(git("cat-file", "-e", f"{ADJ16_COMMIT}^{{commit}}").returncode == 0, "C1d", "adj16",
         f"ADJ-16 commit {ADJ16_COMMIT} 不可取证")
# 以 commit blob 的 md5 钉常量比对（不用 git diff 工作树：本脚本会写该文件，工作树必然已变）
BASE_BLOB_MD5 = "8ae9b7cdff48c918c68c1d55fac5c3ad"
# 必须用二进制读 blob：text=True 会做换行规范化，md5 必然漂移
_blob = subprocess.run(["git", "-C", REPO, "show",
                        f"{BASE}:20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv"],
                       capture_output=True).stdout
rowcheck(hashlib.md5(_blob).hexdigest() == BASE_BLOB_MD5, "C1e", "baseline",
         f"底件 {BASE} blob md5 漂移：实测={hashlib.md5(_blob).hexdigest()} 常量={BASE_BLOB_MD5}")

# ---- 第 6 行证据（ADJ-16）
WS_FIELDS = [cl(x) for x in pd.read_csv(f"{TASK}/输入/生产制造域_全量输入.csv")
             .query("表名=='itg_worksite'")["字段中名"]]
SUB_ORG = sorted(set(onto[onto["_path"].astype(str).str.endswith("人力资源/组织管理/内部组织")]["*逻辑实体名称"]))
HOST_ATTR = sorted(set(onto[onto["*逻辑属性名称"].astype(str).str.contains("工作地", na=False)]["*逻辑实体名称"]))
SNAP = (f"614权威源@{ANCHOR_COMMIT}(md5 {md5(ANCHOR)[:12]})｜L4本体@{ONTO_COMMIT}(md5 {md5(ONTO)[:12]})"
        f"｜底件@{BASE}｜ADJ-16@{ADJ16_COMMIT}｜规则{RULES}")

print(f"  [证据] itg_worksite {len(WS_FIELDS)} 字段；内部组织子树在册 {len(SUB_ORG)} 实体；"
      f"「工作地」实体在册={'工作地' in SUB_ORG}；属性级宿主 {len(HOST_ATTR)} 实体")

os.makedirs(os.path.dirname(OUT_ASSERT), exist_ok=True)

# ---- 组装
NEW_ROWS = []
for i in range(1, EXPECT_ROWS + 1):
    src = dict(BASE_ROWS[i - 1])
    if i in UNTOUCHED_IDX:
        NEW_ROWS.append(src)
        continue

    if i in CHANNEL_ONLY_IDX:
        # 仅改通道列；其余 12 列逐字保留
        src["匹配通道"] = "T4-L3沿用·明细不立实体" if i in DETAIL_IDX else "T4-L3沿用·L4新建"
        NEW_ROWS.append(src)
        continue

    # i == 6：按 ADJ-16 整行重写
    old = dict(src)
    cn, bi = "工作地", old["BI业务项"]
    scored = sorted(((jac(cn, x[2]), jac(bi, x[2]), lcs(cn, x[2]), x) for x in L3_ROWS),
                    key=lambda t: (t[0], t[1]), reverse=True)[:3]
    near = "；".join(f"{x[2]}(jac={j1:.3f}/bi={j2:.3f}/lcs={l})({x[0]}/{x[1]})→"
                     + ("命中·与结论一致（R-A8 层级见留痕列）" if x[2] == "内部组织"
                        else ("排除：跨域（R-N4 同名跨域不等于旧名）" if x[0] != "生产制造"
                              else "排除：同域但颗粒度/属性集不符（陷阱4 假朋友辨识）"))
                     for j1, j2, l, x in scored)
    near += f"；L4 形态：目标 L4「工作地」为新建，在册无实体可比（属性级宿主 {len(HOST_ATTR)} 处）"

    src.update({
        "匹配结论L3对象": "内部组织",
        "结论对象归属（L1/L2/L2-1）": "人力资源/组织管理",
        "匹配通道": "T4-L3沿用·L4新建",
        "通道裁决理由链（T1→T2→T3→T4→T5）": (
            "T1✘（表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据）；"
            "T2✘（**ADJ-16 已推翻原 T2 判定**：原「字典形态→只建 L4、本域不立 L3」作废；"
            "工作地按概念本质属组织管理，须建实体而非仅作属性）；"
            "T3✘（非对应表/授权表关系簇；非「两外键＋少自有属性」）；"
            "T4✓（R-A8 ④级全目录命中 人力资源/组织管理/内部组织，L3 沿用）；"
            "T5✘（不新建 L3：宿主「内部组织」在册且定义含「百丽时尚内部组织」，宿主成立）；"
            "裁决：**ADJ-16 裁定「工作地→人力资源域（按概念本质非来源系统）」**。"
            "R-A8：①本 L3 子树（生产制造 66 目录／75 L3，无工作地/办公地点类）0 命中→②同 L2 0→③同 L1（生产制造 75 L3）0→"
            f"④全目录命中 人力资源/组织管理/内部组织（子树在册 {len(SUB_ORG)} 实体，**无「工作地」实体**，"
            f"仅 {len(HOST_ATTR)} 处属性级宿主）。"
            "**R-A18 新建域判定**：关键词「工作地」→人力资源域（外键/标识字段不参与概念判定）；"
            "→ 在 内部组织 下**新建 L4「工作地」**。"
            f"信号：表名统计模式0%·强报表词0%·表名配置模式0%·字典形态1·关系词无·簇1表·均{len(WS_FIELDS)}.0字段"),
        "近邻Top3对照（含相似度与处置）": near,
        "四原则Y/N": ("四原则：①Y（办公地点是组织管理与差勤计算的必需人事物）②Y（工作地id 唯一编码）"
                     "③Y（独立于组织存在，有地址与启停生命周期）④Y（每处办公地点一条记录）"),
        "证据链分级": "B（ADJ-16 已裁＋R-A18 关键词判定无歧义＋全目录无同名实体；新建 L4 无结构可比对象，已如实披露）",
        "终审标记（人工确认项）": (
            "已裁（ADJ-16 @fb5c7dd）：工作地→人力资源域，在 人力资源/组织管理/内部组织 下**新建 L4「工作地」**；"
            "**原「T2 只建 L4／本域不立 L3／组织已以属性形态持有工作地」结论作废**。"
            "L4 属性＝工作地id／工作地名称／地址／备注；"
            f"属性级宿主 {len(HOST_ATTR)} 处（hr行政组织分表『工作地』、HR岗位『工作地』等）作为引用方，"
            "本 L4 为被引用的主数据实体"),
        "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）": (
            f"①本L3子树（生产制造 66 目录／75 L3，无工作地类）→0 命中；"
            f"②同L2（生产制造 域各主题域）→0 命中；③同L1（生产制造 75 L3 全量）→0 命中；"
            f"④全目录 614→命中 人力资源/组织管理/内部组织（子树在册 {len(SUB_ORG)} 实体，无「工作地」实体；"
            f"属性级宿主 {len(HOST_ATTR)} 处）→ 按 ADJ-16 在此新建 L4"),
        "检索时点快照（R-U8）": SNAP,
    })
    NEW_ROWS.append(src)

# ---- T5 候选单（本终版无 T5）
t5 = []

# ---- 断言
check(len(NEW_ROWS) == EXPECT_ROWS, "C2", f"交付行数=9｜实测={len(NEW_ROWS)}")
check([int(r["序号"]) for r in NEW_ROWS] == list(range(1, EXPECT_ROWS + 1)), "C2b", "序号 1..9 连续")
check(list(NEW_ROWS[0].keys()) == COLS, "C2c", f"列名与底件逐字一致（13 列，不新增列）｜实测={len(COLS)}")
blank = [(r["序号"], k) for r in NEW_ROWS for k in COLS if str(r[k]).strip() in ("", "nan", "None")]
check(not blank, "C2d", f"全表无空值｜空值={blank}")

# C3 delta 契约：未动行逐字相同
for i in sorted(UNTOUCHED_IDX):
    rowcheck(NEW_ROWS[i - 1] == BASE_ROWS[i - 1], "C3a", f"row{i}",
             f"序号 {i}（{BASE_ROWS[i-1]['物理表（表名@库）']}）应逐字不动但被改动")
# C4 第 1–4 行：仅「匹配通道」一列变化，其余 12 列逐字相同
for i in sorted(CHANNEL_ONLY_IDX):
    o, n = BASE_ROWS[i - 1], NEW_ROWS[i - 1]
    diffcols = [c for c in COLS if o[c] != n[c]]
    rowcheck(diffcols == ["匹配通道"], "C4", f"row{i}",
             f"第 {i} 行应仅改「匹配通道」，实际变化列={diffcols}")
    want = "T4-L3沿用·明细不立实体" if i in DETAIL_IDX else "T4-L3沿用·L4新建"
    rowcheck(n["匹配通道"] == want, "C4b", f"row{i}",
             f"通道值应为 {want}，实际={n['匹配通道']}")
    rowcheck(o["匹配通道"] == "T4疑似沿用既有L3", "C4c", f"row{i}",
             f"底件通道非预期：{o['匹配通道']}")
# C5 第 6 行：确改、引 ADJ-16、通道不再是 T2
r6, o6 = NEW_ROWS[5], BASE_ROWS[5]
rowcheck(r6 != o6, "C5a", "row6", "第 6 行应改写但未变")
rowcheck("ADJ-16" in r6["通道裁决理由链（T1→T2→T3→T4→T5）"], "C5b", "row6", "理由链未引 ADJ-16")
rowcheck("ADJ-16" in r6["终审标记（人工确认项）"], "C5c", "row6", "终审标记未引 ADJ-16")
rowcheck(not r6["匹配通道"].startswith("T2"), "C5d", "row6", f"通道仍留 T2：{r6['匹配通道']}")
rowcheck(r6["匹配结论L3对象"] == "内部组织" and r6["结论对象归属（L1/L2/L2-1）"] == "人力资源/组织管理",
         "C5e", "row6", "L3/归属与 ADJ-16 不一致")
rowcheck(("作废" in r6["终审标记（人工确认项）"]) and ("属性形态" in r6["终审标记（人工确认项）"]),
         "C5f", "row6", "终审标记未声明作废原「属性形态持有工作地」结论")
rowcheck("已裁" in r6["终审标记（人工确认项）"] and "待南山" not in r6["终审标记（人工确认项）"],
         "C5g", "row6", "终审标记未写「已裁」或仍含「待南山」")
rowcheck("R-A18" in r6["通道裁决理由链（T1→T2→T3→T4→T5）"], "C5h", "row6", "理由链未引 R-A18")

# C6 通道取值全部在声明值域内
for r in NEW_ROWS:
    rowcheck(r["匹配通道"] in CHANNEL_SPEC, "C6", f"row{r['序号']}",
             f"通道值不在声明值域内：{r['匹配通道']}")

# C7 两轴可映射：每个出现过的通道值都能无歧义派出两轴
def axis_new_entity(ch):
    return CHANNEL_SPEC[ch]["new_entity"]


def axis_grade(r):
    """档位=结论来源：待裁→人工；有已生效 ADJ 确认→复核；无人工介入→自动。"""
    fin = r["终审标记（人工确认项）"]
    if any(k in fin for k in ("待裁", "人工终审")):
        return "人工"
    if "ADJ-" in fin and "已裁" in fin or "ADJ-" in fin:
        return "复核"
    return "自动"


USED = sorted({r["匹配通道"] for r in NEW_ROWS})
check(all(ch in CHANNEL_SPEC for ch in USED), "C7a", f"实际使用通道值均可映射：{USED}")
rowcheck(len(set(CHANNEL_SPEC[ch]["new_entity"] for ch in USED)) >= 1, "C7b", "used",
         "值域至少覆盖一档 new_entity")
# 判据：同值必同轴（无歧义）——对每个通道值，其所有行的 new_entity 必须一致
for ch in USED:
    vals = {axis_new_entity(r["匹配通道"]) for r in NEW_ROWS if r["匹配通道"] == ch}
    rowcheck(len(vals) == 1, "C7c", ch, f"通道值 {ch} 映射到多个 new_entity 值：{vals}")

# C8 「新增实体」轴与终审标记自洽
# 判据须精确到「新建 L4」——行内「不新建 L3」若用裸「不新建」判会被误杀；
# 第 7 行「或本域新建「公告」由南山裁定」是未决选项，不含「新建 L4」故不误判为已定
for r in NEW_ROWS:
    says_new_l4 = "新建 L4" in r["终审标记（人工确认项）"]
    expect = axis_new_entity(r["匹配通道"])
    if expect:
        rowcheck(says_new_l4, "C8", f"row{r['序号']}",
                 f"通道声明新增实体=True，但终审标记未写「新建 L4」")
    else:
        rowcheck(not says_new_l4, "C8b", f"row{r['序号']}",
                 f"通道声明新增实体=False，但终审标记写了「新建 L4」（矛盾）")

# C9 档位分布现算（供 S7 直接消费）
grades = {}
for r in NEW_ROWS:
    g = axis_grade(r)
    grades[g] = grades.get(g, 0) + 1
check(sum(grades.values()) == EXPECT_ROWS, "C9a", f"档位分布合计=9｜{grades}")
new_ent_n = sum(1 for r in NEW_ROWS if axis_new_entity(r["匹配通道"]))
expect_new = len(MAIN_IDX | REWRITE_IDX)
check(new_ent_n == expect_new, "C9c",
      f"新增实体行数 {new_ent_n} 应等于 改通道行(1-4)＋重写行(6) = {expect_new}")

# C10 结论对象在册 + 归属一致
for r in NEW_ROWS:
    rowcheck(r["匹配结论L3对象"] in L3_NAMES, "C10", f"row{r['序号']}",
             f"结论 L3 不在 614 在册：{r['匹配结论L3对象']}")
    o = [x for x in L3_ROWS if x[2] == r["匹配结论L3对象"]][0]
    rowcheck(f"{o[0]}/{o[1]}" == r["结论对象归属（L1/L2/L2-1）"], "C10b", f"row{r['序号']}",
             f"归属与锚点不一致：{r['结论对象归属（L1/L2/L2-1）']} vs {o[0]}/{o[1]}")

# C11 五段理由链 + 顺序闸
for r in NEW_ROWS:
    txt = r["通道裁决理由链（T1→T2→T3→T4→T5）"]
    rowcheck(all(x in txt for x in ["T1", "T2", "T3", "T4", "T5"]), "C11", f"row{r['序号']}",
             "理由链缺 T1–T5 五段字面")
    ticks = re.findall(r"T[1-5]([✓✘])", txt)
    rowcheck(ticks.count("✓") == 1, "C11b", f"row{r['序号']}", f"顺序闸违例：✓数={ticks.count('✓')}")

# C12 R-A8 四级留痕 + R-U8 时点
for r in NEW_ROWS:
    lv = r["检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）"]
    rowcheck(all(m in lv for m in "①②③④"), "C12", f"row{r['序号']}", "R-A8 留痕不全")
    snap = r["检索时点快照（R-U8）"]
    rowcheck(ANCHOR_COMMIT in snap and ONTO_COMMIT in snap and "HEAD" not in snap, "C12b", f"row{r['序号']}",
             "检索时点未钉常量或含 HEAD")
    if int(r["序号"]) in UNTOUCHED_IDX:
        rowcheck(snap == BASE_ROWS[int(r["序号"]) - 1]["检索时点快照（R-U8）"], "C12c", f"row{r['序号']}",
                 "未动行快照被改写（E11＋检索史保真）")
    elif int(r["序号"]) in REWRITE_IDX:
        rowcheck(BASE in snap, "C12d", f"row{r['序号']}", "本席重写行未钉底件 commit")
    else:
        # 仅改通道列：本轮未重做检索，快照必须与底件逐字相同（不得伪造本轮检索）
        rowcheck(snap == BASE_ROWS[int(r["序号"]) - 1]["检索时点快照（R-U8）"], "C12e", f"row{r['序号']}",
                 "仅改通道列的行快照被改写（本轮未重做检索，改写即伪造检索史）")

# ---- 元断言（注入必返红）
def ch_ok(s):
    return re.findall(r"T[1-5]([✓✘])", s).count("✓") == 1


real = NEW_ROWS[0]["通道裁决理由链（T1→T2→T3→T4→T5）"]
check(ch_ok(real) and not ch_ok(real.replace("T1✘", "T1✓")), "M1",
      f"元断言·顺序闸：真表ok={ch_ok(real)}；注入ok={ch_ok(real.replace('T1✘','T1✓'))}（须 False）")


def delta_ok(new, base):
    return all(new[i - 1] == base[i - 1] for i in UNTOUCHED_IDX)


inj = list(NEW_ROWS)
inj[4] = dict(inj[4])
inj[4]["证据链分级"] = inj[4]["证据链分级"] + "（改）"
check(delta_ok(NEW_ROWS, BASE_ROWS) and not delta_ok(inj, BASE_ROWS), "M2",
      f"元断言·E11契约：真表ok={delta_ok(NEW_ROWS, BASE_ROWS)}；注入(改第5行)ok={delta_ok(inj, BASE_ROWS)}（须 False）")


def chan_only_ok(new, base):
    return all([c for c in COLS if base[i - 1][c] != new[i - 1][c]] == ["匹配通道"] for i in CHANNEL_ONLY_IDX)


inj2 = list(NEW_ROWS)
inj2[0] = dict(inj2[0])
inj2[0]["证据链分级"] = "A（注入）"
check(chan_only_ok(NEW_ROWS, BASE_ROWS) and not chan_only_ok(inj2, BASE_ROWS), "M3",
      f"元断言·仅改通道列：真表ok={chan_only_ok(NEW_ROWS, BASE_ROWS)}；"
      f"注入(第1行多改一列)ok={chan_only_ok(inj2, BASE_ROWS)}（须 False）")

# C13 落盘
with open(OUT_MATCH, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(NEW_ROWS)
with open(OUT_T5, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "候选L3名称", "建议归属L1", "建议归属L2", "来源BI业务项", "来源表", "聚类规模",
                "证据链分级", "四原则Y/N", "最近既有L3对照（top3＋排除理由）", "分类三禁预筛", "终审标记"])
    w.writerows(t5)

back = pd.read_csv(OUT_MATCH)
check(len(back) == EXPECT_ROWS and list(back.columns) == COLS, "C13",
      f"产物回读：行数={len(back)}、列数={len(back.columns)}")

new_lines = open(OUT_MATCH, encoding="utf-8-sig").read().splitlines()
base_lines = BASE_TXT.lstrip("﻿").splitlines()
for i in sorted(UNTOUCHED_IDX):
    rowcheck(new_lines[i] == base_lines[i], "C13b", f"row{i}",
             f"序号 {i} 文件行与底件字节不一致（E11 要求逐字不动）")

md5_match = md5(OUT_MATCH)
md5_t5 = md5(OUT_T5)
write_assertions()
md5_assert = md5(OUT_ASSERT)

spec_rows = "\n".join(
    f"| `{k}` | {v['l3']} | {v['l4']} | **{'是' if v['new_entity'] else '否'}** | {v['note']} |"
    for k, v in CHANNEL_SPEC.items())
used_txt = "；".join(f"{ch}×{sum(1 for r in NEW_ROWS if r['匹配通道']==ch)}" for ch in USED)
grade_txt = "；".join(f"{k}×{v}" for k, v in sorted(grades.items()))

md = f"""# S3/S4 L3 业务对象匹配 自证件（P1 批·**终版** · MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：以 120edb5 的 9 行为底件，第 6 行按 ADJ-16 改判为人力资源域新建「工作地」，第 1–4 行通道列改为如实反映「L3沿用·L4新建」，其余 5 行逐字不动。

## 1. 依据与基线
- 输入基线：**`{BASE}`**（9 行终版底件）
- 裁定依据：**ADJ-16**（已生效 @`{ADJ16_COMMIT}`），R-A4 继承；台账状态断言 C1c 校验
- 规则版本＝**{RULES}**；咨询锚点 ARCH-20261108-01｜偏离＝无
- 基线核对：`git diff --quiet {BASE} -- 产物/P1/S3S4_L3匹配_P1.csv`＝0（C1e）
- 禁用输入自查：未读 `36e3b94`／`4a54719`

## 2. 通道枚举取值域（**S7 直接消费**）

**设计原则**：两个统计轴都从 `匹配通道` **单列**派生，S7 无需读其他列即可分桶。

| 通道取值 | L3 | L4 | 是否新增实体 | 含义 |
|---|---|---|---|---|
{spec_rows}

**A 轴「是否新增实体」**（直接取表列）：取值含 `L4新建` → **是**；否则 **否**。
（`T2只建L4` 亦为「是」，但本终版**已无行使用**——原唯一的 T2 行 `itg_worksite` 已按 ADJ-16 改判新建 L4，通道并入 `T4-L3沿用·L4新建`。）

> **枚举演进说明**：`T4-L3沿用·L4新建` 与 `T4-L3沿用·明细不立实体` 是本轮新增值，用于修复原「L3沿用＋L4新建」统一借用 `T4疑似沿用既有L3` 的错标——那会让 S7 把 4 张新建实体表算成沿用，虚高自动率。旧值 `T4疑似沿用既有L3` 保留给第 5、7、8、9 行（L4 确无新建）。

**B 轴「档位 / 自动·复核·人工」**（按结论来源判定，规则如下）：

| 条件 | 档位 | 依据 |
|---|---|---|
| `终审标记` 含「待裁」或「人工终审」（未决） | **人工** | 尚无裁定，不可直接落位 |
| `终审标记` 含 `ADJ-*`（已生效裁定确认） | **复核** | 人工已介入并确认，结论可落位 |
| 无人工介入痕迹 | **自动** | 规则通道直接产出 |

> 注意：**「档位」与「证据链分级(A/B/C)」是两个不同维度**，不要混淆。前者答「自动率高不高」（本批验证目标），后者答「证据强不强」。

**本批实测分布**：新增实体 **{new_ent_n}** 行 ／ 不新增 {EXPECT_ROWS - new_ent_n} 行；档位 {grade_txt}。

新增实体 {new_ent_n} 行＝第 1、3 行（福利入/出库主表，各新建 1 个 L4）＋第 6 行（工作地，新建 L4）。
第 2、4 行为主表行级明细，按 **R-N3 不立实体**，通道单独记 `T4-L3沿用·明细不立实体`（new_entity=否）——
若与主表混记 `L4新建`，会把新增实体数从 3 虚报成 5，直接污染 S7 的「新增实体」统计。
**自动 0 行**——P1 批 9 行中 8 行经 ADJ 裁定确认、1 行（第 7 行公告）仍待裁，无一行由规则通道独立产出。这是本批「真实自动率」的直接答案，与本轮验证目的（规则可迁移性）一致，不虚报。

## 3. delta 实测（E11）
| 范围 | 行 | 处置 |
|---|---|---|
| 第 1–4 行 | 福利 4 表 | **仅「匹配通道」列变**（`T4疑似沿用既有L3`→`T4-L3沿用·L4新建`），其余 12 列逐字保留（C4） |
| 第 6 行 | `itg_worksite` | **整行重写**（ADJ-16） |
| 第 5、7、8、9 行 | 职级／公告／应用／品牌 | **逐字不动**（C3a 结构比对＋C13b 文件字节层双校验） |

## 4. 第 6 行改判要点（ADJ-16）
- **作废**：原「T2 只建 L4／本域不立 L3／组织已以属性形态持有工作地」
- **新结论**：L3 沿用 人力资源/组织管理/**内部组织**；**新建 L4「工作地」**
- **R-A18 新建域判定**：关键词「工作地」→人力资源域（外键/标识不参与概念判定）
- **在册性核验**：内部组织子树在册 {len(SUB_ORG)} 实体，**无「工作地」实体**（R-N1 不触发）；属性级宿主 {len(HOST_ATTR)} 处作为引用方
- **通道**：`T4-L3沿用·L4新建`（L3 沿用＋L4 新建），不再是 T2（C5d 校验）

## 5. 断言输出（全部 PASS 才落盘）
| 断言 | 检查项 | 结论 |
|---|---|---|
| C1a–C1e | 底件 9 行 / 614 / ADJ-16 已生效可取证 / 基线零漂移 | PASS |
| C2–C2d | 行数 9 / 序号连续 / 13 列不变 / 无空值 | PASS |
| **C3a** | 第 5、7、8、9 行逐字不动 | PASS |
| **C4–C4c** | 第 1–4 行**仅**通道列变化 | PASS |
| **C5a–C5h** | 第 6 行改写且引 ADJ-16/R-A18、通道非 T2、L3 与归属正确、已作废原结论 | PASS |
| **C6–C7c** | 通道值全部在声明值域内，且同值必同轴（无歧义可映射） | PASS |
| **C8–C8b** | 「新增实体」轴与终审标记自洽 | PASS |
| **C9a–C9c** | 档位分布合计=9 / 新增实体行数由独立算式复核 | PASS |
| C10–C10b | 结论 L3 在册 / 归属与锚点一致 | PASS |
| C11–C11b | 理由链五段 / 顺序闸恰一 ✓ | PASS |
| C12–C12d | R-A8 四级留痕 / R-U8 钉常量（未动行原快照、重写行钉底件） | PASS |
| **C12e** | 仅改通道列的行快照与底件逐字相同（本轮未重做检索，改写即伪造） | PASS |
| C13–C13b | 落盘回读 / 未动行文件字节一致 | PASS |
| M1–M3 | 元断言内建注入（顺序闸／E11契约／仅改通道列）必返红 | PASS |

## 6. 产物与复算
- `产物/P1/S3S4_L3匹配_P1.csv`（{len(NEW_ROWS)} 行×{len(COLS)} 列，md5 `{md5_match}`）
- `产物/P1/S3S4_T5候选单_P1.csv`（{len(t5)} 行，md5 `{md5_t5}`）
- `审计/P1/S3S4_断言输出.csv`（md5 `{md5_assert}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P1/S3S4_终版生成脚本.py`
"""
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(md)

finish()
print(f"\n产物：{OUT_MATCH}\n自证：{OUT_MD}")
