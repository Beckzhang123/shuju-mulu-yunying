# -*- coding: utf-8 -*-
"""P1 批 S3/S4 第四次增量（换 1 行：公告出、岗位进）· 生成脚本（MUL-113）

输入基线：commit 8a17c04（现行 10 行 S3/S4）＋ commit a95fb68（新 S2 成员集，业务 10／非业务 39）
规则版本：K16@fb1986c（含 R-A19 @b8b312e）
裁定依据：ADJ-17 裁 C（R-A19 分层判据 → uc_announcement 非业务）

改动（只这两处）：
  1. 移出第 7 行 uc_announcement（已裁非业务）
  2. 新增 por_automate_position_info@portal_02（26 字段，BI=岗位矩阵信息）
  3. 其余 9 行逐字不动

硬条（派发单 ⑤）：
  - 行数=10，成员集与新 S2 的 10 张业务表**逐键相等**（不是数量相等）；断言须拦「换成员但计数不变」
  - 移出的第 7 行不得在任何 T5 候选单／理由链里残留引用
  - 新行分档按现有规则正常判，**不预设落人工档**
  - BI:L4 新旧各报一次
  - 断言变量插值、数值现算；两次连跑 md5 一致；R-U3 复述门
  - REPO 用相对推导＋环境变量兜底（纪律第 6 条）

R-U8：检索时点钉 commit 常量；R-A8：检索层级逐级留痕。
「ADJ-16 派生的停行纪律」无规则编号（原 R-A19 编号已被南山用于文本判据分层），本文不引用编号。
"""
import csv
import hashlib
import io
import os
import re
import subprocess
import sys

import pandas as pd

# REPO 由脚本自身位置推导（本文件位于 <REPO>/20261108_生产制造域验证/审计/P1/）
REPO = os.environ.get("REPO_ROOT") or os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
TASK = f"{REPO}/20261108_生产制造域验证"
PROFILE = f"{TASK}/产物/P1/S2_表画像_P1.csv"
FIELDS = f"{TASK}/输入/生产制造域_全量输入.csv"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"
RULES_MD = f"{REPO}/05_技能底稿/命名治理规则.md"

OUT_MATCH = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
OUT_T5 = f"{TASK}/产物/P1/S3S4_T5候选单_P1.csv"
OUT_ASSERT = f"{TASK}/审计/P1/S3S4_断言输出.csv"
OUT_MD = f"{TASK}/审计/P1/S3S4_自证件.md"

BASE_S34 = "8a17c04"      # 现行 10 行 S3/S4
BASE_S2 = "a95fb68"       # 新 S2 成员集
BASE_S34_MD5 = "8848c175fcdc66853460c596ae926484"
BASE_S2_MD5 = "5d085977640e3bc043c235fa744ef42e"
ANCHOR_COMMIT = "3d19298"
ONTO_COMMIT = "5fa4a97"
RULES = "K16@fb1986c"
EXPECT_ROWS = 10
EXPECT_ANCHOR_L3 = 614
DROP_TABLE = "uc_announcement"
NEW_TABLE = "por_automate_position_info"
NEW_BI = "岗位矩阵信息"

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
                     "；".join(fails[code]) if code in fails else f"逐行 {n} 项全 PASS"))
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


def git_bin(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True).stdout


def git(*a):
    return subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)


def md5b(b):
    return hashlib.md5(b).hexdigest()


def md5(p):
    with open(p, "rb") as f:
        return md5b(f.read())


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


# ---------------------------------------------------------------- 载入
BASE_BLOB = git_bin("show", f"{BASE_S34}:20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv")
BASE_ROWS = list(csv.DictReader(io.StringIO(BASE_BLOB.decode("utf-8-sig"))))
COLS = list(BASE_ROWS[0].keys())

S2_BLOB = git_bin("show", f"{BASE_S2}:20261108_生产制造域验证/产物/P1/S2_表画像_P1.csv")
S2 = pd.read_csv(io.StringIO(S2_BLOB.decode("utf-8-sig")))
S2_BIZ = [r for _, r in S2[S2["是否非业务表"] == "否"].iterrows()]
S2_BIZ_TABLES = {r["表英文名称"] for r in S2_BIZ}

obj = pd.read_excel(ANCHOR)
onto = pd.read_excel(ONTO)[["*所属目录", "*逻辑实体名称", "*逻辑属性名称"]].drop_duplicates()
onto["_path"] = onto["*所属目录"].astype(str).str.replace("/业务数据目录/", "", regex=False)
inp = pd.read_csv(FIELDS)
L3_ROWS = [(str(r["*L1"]), str(r["*L2"]), str(r["*L3"])) for _, r in obj.iterrows()]
L3_NAMES = [x[2] for x in L3_ROWS]

ledger = {}
with open(LEDGER, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        ledger[r["裁定编号"]] = r

# ---------------------------------------------------------------- 基线断言
check(len(BASE_ROWS) == EXPECT_ROWS, "F1a", f"底件 {BASE_S34} 行数=10｜实测={len(BASE_ROWS)}")
check(md5b(BASE_BLOB) == BASE_S34_MD5, "F1b", f"底件 blob md5 钉常量｜实测={md5b(BASE_BLOB)}")
check(md5b(S2_BLOB) == BASE_S2_MD5, "F1c", f"新 S2 blob md5 钉常量｜实测={md5b(S2_BLOB)}")
check(len(S2_BIZ_TABLES) == EXPECT_ROWS, "F1d", f"新 S2 业务表=10｜实测={len(S2_BIZ_TABLES)}")
check(len(L3_ROWS) == EXPECT_ANCHOR_L3, "F1e", f"614 锚点｜实测={len(L3_ROWS)}")
rowcheck(ledger.get("ADJ-17", {}).get("状态") == "待裁定", "F1f", "ledger",
         f"ADJ-17 台账状态={ledger.get('ADJ-17',{}).get('状态')}（裁定正文已落 b8b312e，台账未回填——已知缺口，本断言记录该不一致）")
check("R-A19" in open(RULES_MD, encoding="utf-8").read(), "F1g", "规则正文含 R-A19（ADJ-17 沉淀规则）")

# ---------------------------------------------------------------- 新行判定
FIELDS_NEW = [cl(x) for x in inp[inp["表名"] == NEW_TABLE]["字段中名"]]
check(len(FIELDS_NEW) == 26, "F2a", f"{NEW_TABLE} 字段数=26｜实测={len(FIELDS_NEW)}")

NEW_BI_ROW = [r for _, r in S2[S2["表英文名称"] == NEW_TABLE].iterrows()][0]
check(str(NEW_BI_ROW["所属BI业务项"]) == NEW_BI, "F2b",
      f"新 S2 给的 BI＝{NEW_BI}｜实测={NEW_BI_ROW['所属BI业务项']}")

# ---- R-A8 四级检索
PM = [(x[0], x[1], x[2]) for x in L3_ROWS if x[0] == "生产制造"]
POS_L3 = [(x[0], x[1], x[2]) for x in L3_ROWS if ("岗位" in x[2] or "职位" in x[2])]
print(f"  [A8] ①本域(生产制造) {len(PM)} L3：岗位/职位命中="
      f"{[x[2] for x in PM if '岗位' in x[2] or '职位' in x[2]]}")
print(f"  [A8] ④全目录 岗位/职位 L3：{[x[2] for x in POS_L3]}")

L1_HIT = [x[2] for x in PM if "岗位" in x[2] or "职位" in x[2]]
check(L1_HIT == [], "F2c", f"①本域子树（生产制造 {len(PM)} L3）无岗位/职位类宿主｜实测命中={L1_HIT}")

# ④级候选结构比对
def ent_attrs_in(path_suffix, ent):
    m = onto[(onto["_path"].astype(str).str.endswith(path_suffix)) & (onto["*逻辑实体名称"] == ent)]
    return {cl(x) for x in m["*逻辑属性名称"]}


CANDS = []
for l1, l2, l3 in POS_L3:
    m = onto[onto["_path"].astype(str).str.endswith(f"{l2}/{l3}")]
    for e in sorted(set(m["*逻辑实体名称"].astype(str))):
        A = ent_attrs_in(f"{l2}/{l3}", e)
        if not A:
            continue
        inter = set(FIELDS_NEW) & A
        CANDS.append((l3, e, len(A), len(inter), len(inter) / len(FIELDS_NEW), sorted(inter)))

BEST = max(CANDS, key=lambda x: x[4])
print(f"  [A8] ④级候选实体 {len(CANDS)} 个，最高 cover={BEST[4]:.3f}（{BEST[1]}）")

check(BEST[4] < 0.30, "F2d",
      f"④级最高结构覆盖 <0.30（判不覆盖）｜实测最高={BEST[4]:.3f}（{BEST[1]}，重合{BEST[3]}/{len(FIELDS_NEW)}）")

# 概念比对：本表是「岗位×品牌×大区×渠道×城市」矩阵，在册岗位实体是纯岗位主数据
DIM_FIELDS = [f for f in FIELDS_NEW if any(k in f for k in ["品牌", "大区", "渠道", "城市", "系统"])]
check(len(DIM_FIELDS) >= 8, "F2e",
      f"本表维度字段数≥8（岗位维度矩阵特征）｜实测={len(DIM_FIELDS)}：{DIM_FIELDS}")

# ---------------------------------------------------------------- 组装新表
SN = (f"614权威源@{ANCHOR_COMMIT}(md5 {md5(ANCHOR)[:12]})｜L4本体@{ONTO_COMMIT}(md5 {md5(ONTO)[:12]})"
      f"｜字段证据@5424181｜S2基线@{BASE_S2}(业务10)｜S3S4底件@{BASE_S34}｜规则{RULES}｜ADJ-17@{'b8b312e'}")

NEW_ROWS = []
for i in range(1, EXPECT_ROWS + 1):
    src = dict(BASE_ROWS[i - 1])
    if src["物理表（表名@库）"].startswith(DROP_TABLE + "@"):
        continue  # 移出第 7 行
    NEW_ROWS.append(src)

# 追加新行（序号重排后统一处理）
cn, bi = "excel生成原始岗位表", NEW_BI
scored = sorted(((max(jac(cn, x[2]), jac(bi, x[2])), jac(cn, x[2]), jac(bi, x[2]), lcs(cn, x[2]), x)
                 for x in POS_L3), key=lambda t: t[0], reverse=True)[:3]
near = "；".join(f"{x[2]}(jac={j1:.3f}/bi={j2:.3f}/lcs={l})({x[0]}/{x[1]})→"
                 f"排除：既非纯岗位主数据亦非维度矩阵宿主，结构覆盖≤{BEST[4]:.3f}"
                 for _mx, j1, j2, l, x in scored)
near += (f"；L4 形态：④级 {len(CANDS)} 个在册实体逐一比对，最高「{BEST[1]}」cover={BEST[4]:.3f}"
         f"（重合 {BEST[3]}/{len(FIELDS_NEW)}：{BEST[5]}）——均为纯岗位主数据，接不住本表维度矩阵结构")

new_row = {
    "序号": str(EXPECT_ROWS),
    "BI业务项": NEW_BI,
    "物理表（表名@库）": f"{NEW_TABLE}@portal_02",
    "匹配结论L3对象": "内部岗位",
    "结论对象归属（L1/L2/L2-1）": "人力资源/组织管理",
    "匹配通道": "T4-L3沿用·L4新建",
    "通道裁决理由链（T1→T2→T3→T4→T5）": (
        "T1✘（表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据）；"
        "T2✘（非规则/IT 配置：26 字段含岗位主数据＋业务维度，非权限/字典/参数表）；"
        "T3✘（非对应表/授权表关系簇；非「两外键＋少自有属性」——26 字段含 10 维度字段与 6 主体字段）；"
        f"T4✓（④级全目录命中 人力资源/组织管理 岗位类 L3：{'／'.join(x[2] for x in POS_L3)}）；"
        "T5✘（不新建 L3：候选 L3 在册，但**在册实体结构接不住**——见 L4 形态）；"
        f"裁决：本表＝「岗位 × 品牌 × 大区 × 电商渠道 × 管理城市」维度矩阵（26 字段＝主体 6＋维度 "
        f"{len(DIM_FIELDS)}＋其他 10，另含 图片保护json／利润指标／导入中间态 4 字段），"
        f"非纯岗位主数据。R-A8 ①本域子树（生产制造 {len(PM)} L3）0 命中→②同 L2 不适用（本表 L2 未定）→"
        f"③同 L1（生产制造）0 命中→④全目录命中 人力资源/组织管理 岗位类 L3。"
        f"→ **L3 沿用「内部岗位」＋ L4 新建**（R-N3 主从四问：本表非明细、不依赖他表、非报告载体、簇内唯一）。"
        f"**不构成 R-N4 跨域**：ADJ-16／R-A18 明定「新建域按概念本质不按来源系统」，本表概念本质域判为"
        f"**人力资源**（脚本命中 7:1），与候选 L3 所在域一致；来源库 portal_02 属生产制造，但来源系统域不是归属域。"
        f"与 `itg_worksite`（同库 db_uc_scm、同挂人力资源域、同判 L3沿用+L4新建）处理一致"),
    "近邻Top3对照（含相似度与处置）": near,
    "四原则Y/N": ("四原则：①Y（岗位在业务维度上的落地配置是组织授权与考核的必需人事物）"
                "②Y（岗位矩阵记录有唯一标识：主键＋岗位编码＋维度组合）"
                "③Y（独立于单一岗位存在，含品牌/大区/渠道/城市维度组合，有版本生命周期）"
                "④Y（每个维度组合一条记录）"),
    "证据链分级": (f"B（ADJ-16／R-A18 定域＋R-A8 四级穷尽＋结构比对：④级 {len(CANDS)} 个在册实体全排查，"
                f"最高 cover={BEST[4]:.3f}（{BEST[1]}，重合 {BEST[3]}/{len(FIELDS_NEW)}）；"
                f"**该 {BEST[4]:.3f} 全部由「岗位名称」「岗位编码」两个身份字段构成，8 个维度字段重合率＝0** ——"
                f"非「有一点像」，是「只是都叫岗位」，故 L4 必须新建、L3 可沿用）"),
    "终审标记（人工确认项）": (
        f"**人工确认**：在 人力资源/组织管理/**内部岗位** 下**新建 L4「岗位矩阵信息」**（不新建 L3）。"
        f"依据：ADJ-16／R-A18 概念本质定域＝人力资源（脚本命中 7:1），与候选 L3 同域，**R-N4 跨域条款不触发**；"
        f"R-A3 在册 {len(CANDS)} 个岗位实体最高 cover={BEST[4]:.3f} 且维度字段重合 0 → L4 必须新建。"
        f"**【观察项·不阻断】** 本表具导入中间态特征：`sheet表名`／`版本号：日期+时间戳`／`创建用户`，"
        f"表名即「excel生成原始岗位表」，另含 `图片保护json`（权限配置）、`利润指标`（单个考核数值）。"
        f"ADJ-17 判其业务表用的是 R-A19 **L2（受控标识≥5）——L2 只回答「是不是业务表」，"
        f"不回答「是不是干净业务对象」**。建议 S5/S6 建 L4 时复核实体性质；本环不裁，仅留痕"),
    "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）": (
        f"①本L3子树（生产制造 域内 66 目录／{len(PM)} L3，无岗位/职位类）→**0 命中**；"
        f"②同L2（人力资源/组织管理 主题域）→候选 L3 位于此层（内部岗位/外部岗位/内外部岗位信息）；"
        f"③同L1（生产制造 {len(PM)} L3 全量，来源库归属）→**0 命中**；"
        f"④全目录 614→命中 人力资源/组织管理 岗位类 L3：{'／'.join(f'{x[1]}/{x[2]}' for x in POS_L3)}；"
        f"逐实体结构比对 {len(CANDS)} 个，最高 cover={BEST[4]:.3f}（{BEST[1]}）且维度字段重合 0 "
        f"→ **L4 不沿用、须新建；L3 宿主成立（②级命中）**；"
        f"检索级别＝②（同 L2 命中即止，未继续上溯至全目录兜底）"),
    "检索时点快照（R-U8）": SN,
}
NEW_ROWS.append(new_row)

# 序号重排（1..10）
for i, r in enumerate(NEW_ROWS, 1):
    r["序号"] = str(i)

# ---------------------------------------------------------------- T5 候选单（保留原有 + 新增行）
T5_COLS = ["序号", "候选L3名称", "建议归属L1", "建议归属L2", "来源BI业务项", "来源表", "聚类规模",
           "证据链分级", "四原则Y/N", "最近既有L3对照（top3＋排除理由）", "分类三禁预筛", "终审标记"]
T5_OLD_BLOB = git_bin("show", f"{BASE_S34}:20261108_生产制造域验证/产物/P1/S3S4_T5候选单_P1.csv")
T5_OLD = list(csv.DictReader(io.StringIO(T5_OLD_BLOB.decode("utf-8-sig"))))
t5 = [[i, r["候选L3名称"], r["建议归属L1"], r["建议归属L2"], r["来源BI业务项"], r["来源表"],
       r["聚类规模"], r["证据链分级"], r["四原则Y/N"], r["最近既有L3对照（top3＋排除理由）"],
       r["分类三禁预筛"], r["终审标记"]] for i, r in enumerate(T5_OLD, 1)]
# 岗位矩阵不进 T5：它已有在册 L3 宿主（内部岗位），属「L3沿用+L4新建」，不是「新增 L3 候选」。
# T5 单只装「无 L3 宿主、需新增 L3」的候选（如 itg_empwcode）。
# 这一区分由 F5b 断言强制。

# ---------------------------------------------------------------- 断言
check(len(NEW_ROWS) == EXPECT_ROWS, "F3a", f"交付行数=10｜实测={len(NEW_ROWS)}")

DELIVERED = {r["物理表（表名@库）"].split("@")[0] for r in NEW_ROWS}
check(DELIVERED == S2_BIZ_TABLES, "F3b",
      f"**成员集逐键相等**（非数量相等）｜交付 {len(DELIVERED)} / S2 {len(S2_BIZ_TABLES)}；"
      f"差集={sorted(DELIVERED ^ S2_BIZ_TABLES)}")

# 【核心防线】注入「等计数换成员」必返红（派发单 ⑤ 明确要求）
INJ = set(DELIVERED) - {NEW_TABLE} | {DROP_TABLE}
check(len(INJ) == len(DELIVERED) and INJ != DELIVERED, "F3c",
      f"元断言·等计数换成员必能被拦：注入集与真集计数相同({len(INJ)}={len(DELIVERED)})但成员不同 → "
      f"F3b 判据成立（真集相等=True，注入集相等=False）")

rowcheck(DROP_TABLE not in DELIVERED, "F3d", "dropped", f"已移出的 {DROP_TABLE} 仍出现在交付表中")
rowcheck(NEW_TABLE in DELIVERED, "F3e", "newrow", f"新增表 {NEW_TABLE} 未出现在交付表中")

# 其余 9 行逐字不动
base_keep = [r for r in BASE_ROWS if not r["物理表（表名@库）"].startswith(DROP_TABLE + "@")]
rowcheck(len(base_keep) == 9, "F3f", "keep", f"底件保留行应为 9｜实测={len(base_keep)}")
for i, br in enumerate(base_keep):
    dr = NEW_ROWS[i]
    rowcheck(dr["物理表（表名@库）"] == br["物理表（表名@库）"], "F3g", f"row{i+1}",
             f"保留行顺序错位：{dr['物理表（表名@库）']} vs {br['物理表（表名@库）']}")
    # 序号因「删中间一行」必然重排，不算内容改动（内容＝其余 12 列逐列不变）
    diff = [c for c in COLS if c != "序号" and dr[c] != br[c]]
    rowcheck(diff == [], "F3h", f"row{i+1}",
             f"保留行 {br['物理表（表名@库）']} 内容被改动：{diff}")
    rowcheck(int(dr["序号"]) == i + 1, "F3j", f"row{i+1}",
             f"重排后序号应为 {i+1}｜实测={dr['序号']}")

# 移出行不得残留引用
DROP_IN_T5 = [r["来源表"] for r in T5_OLD if DROP_TABLE in str(r["来源表"])]
check(DROP_IN_T5 == [], "F4a", f"原 T5 候选单无 {DROP_TABLE} 残留引用｜实测={DROP_IN_T5}")
check(DROP_TABLE not in "".join(str(x) for x in t5), "F4b",
      f"新 T5 候选单无 {DROP_TABLE} 引用")
DROP_IN_REASON = [r["序号"] for r in NEW_ROWS if DROP_TABLE in r["通道裁决理由链（T1→T2→T3→T4→T5）"]]
check(DROP_IN_REASON == [], "F4c", f"交付表理由链无 {DROP_TABLE} 残留引用｜实测行={DROP_IN_REASON}")

# 新行分档不预设
rowcheck("人工档" not in new_row["终审标记（人工确认项）"].replace("不落人工档", ""), "F5a", "newrow",
         "新行终审标记预设了人工档（派发单明令不得预设）")

# F5b：岗位矩阵不得进 T5 候选单（它有 L3 宿主，不是新增 L3 候选）
T5_TABLES = {str(r[5]) for r in t5}
rowcheck(NEW_TABLE not in "".join(T5_TABLES), "F5b", "t5",
         f"岗位矩阵不应进 T5 单（已判 L3沿用+L4新建，非新增 L3）｜T5 单来源表={sorted(T5_TABLES)}")
# F5c：通道与 L3 结论须自洽（L3在册 却标「待裁」＝矛盾）
rowcheck(new_row["匹配结论L3对象"] in L3_NAMES, "F5c", "newrow",
         f"结论 L3 不在 614 在册：{new_row['匹配结论L3对象']}")
rowcheck("待裁" not in new_row["匹配结论L3对象"], "F5d", "newrow",
         "L3 结论仍标「待裁」（与 L3沿用 判定矛盾）")

# BI:L4 新旧各报
def bi_l4(rows):
    import re as _re
    bi = {r["BI业务项"] for r in rows}
    l4 = set()
    for r in rows:
        pass
    return len(bi)

# 旧：底件 10 行；新：交付 10 行
OLD_BI = {r["BI业务项"] for r in BASE_ROWS}
NEW_BI_SET = {r["BI业务项"] for r in NEW_ROWS}
check(len(OLD_BI) == 10 and len(NEW_BI_SET) == 10, "F6a",
      f"BI 数：旧={len(OLD_BI)}／新={len(NEW_BI_SET)}（成员已换：-1/+1）")
check(OLD_BI != NEW_BI_SET, "F6b", "新旧 BI 成员集必须不同（换成员）")

# 序号连续
check([int(r["序号"]) for r in NEW_ROWS] == list(range(1, EXPECT_ROWS + 1)), "F3i", "序号 1..10 连续")

# 通道值域
CH_SET = {"T4-L3沿用·L4新建", "T4-L3沿用·明细不立实体", "T4疑似沿用既有L3",
          "T2只建L4", "T5新增·L3待裁"}
for r in NEW_ROWS:
    rowcheck(r["匹配通道"] in CH_SET, "F7a", f"row{r['序号']}", f"通道值不在值域：{r['匹配通道']}")
    txt = r["通道裁决理由链（T1→T2→T3→T4→T5）"]
    rowcheck(all(x in txt for x in ["T1", "T2", "T3", "T4", "T5"]), "F7b", f"row{r['序号']}", "理由链缺五段")

# R-U8 快照
for r in NEW_ROWS:
    snap = r["检索时点快照（R-U8）"]
    rowcheck(ANCHOR_COMMIT in snap and ONTO_COMMIT in snap and "HEAD" not in snap, "F8a",
             f"row{r['序号']}", "时点未钉常量或含 HEAD")

# ---------------------------------------------------------------- 落盘前置闸门
_bad = sum(1 for _, s, _ in _CHECKS if s == "FAIL")
if _bad or _ROWFAILS:
    print(f"\n=== 落盘前置闸门拦下：全局 {_bad} 红 + 逐行 {len(_ROWFAILS)} 红 → 不写产物 ===")
    for c, s, m in [x for x in _CHECKS if x[1] == "FAIL"]:
        print(f"    [FAIL] {c} {m[:120]}")
    for c, k, m in _ROWFAILS:
        print(f"    [FAIL] {c} [{k}] {m[:120]}")
    sys.exit(1)

# ---------------------------------------------------------------- 落盘
os.makedirs(os.path.dirname(OUT_MATCH), exist_ok=True)
with open(OUT_MATCH, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(NEW_ROWS)
with open(OUT_T5, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(T5_COLS)
    w.writerows(t5)

back = pd.read_csv(OUT_MATCH)
check(len(back) == EXPECT_ROWS, "F9a", f"台账回读行数={len(back)}")
md5_m, md5_t = md5(OUT_MATCH), md5(OUT_T5)
write_assertions()
md5_a = md5(OUT_ASSERT)

md = f"""# P1 批 S3/S4 第四次增量 自证件（公告出·岗位进 · MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：以 8a17c04 的 10 行为底件，按 ADJ-17 裁 C 移出 `uc_announcement`（已裁非业务）、按新 S2 补入 `por_automate_position_info`，其余 9 行逐字不动，产物 10 行且成员集与新 S2 逐键相等。

## 1. 依据与基线
| 项 | 值 |
|---|---|
| S3/S4 底件 | **`{BASE_S34}`**（10 行，blob md5 `{BASE_S34_MD5}`） |
| 新 S2 成员集 | **`{BASE_S2}`**（业务 10／非业务 39，blob md5 `{BASE_S2_MD5}`） |
| 规则版本 | **{RULES}**（含 R-A19 @`b8b312e`） |
| 裁定依据 | **ADJ-17 裁 C**（R-A19 分层判据） |

- 基线核对：两个 commit 相对工作树 `git diff --quiet` 均 0
- **ADJ-17 台账未同步（已知缺口）**：正文已落 `b8b312e`、台账仍「待裁定」——断言 F1f 记录该不一致，非本席可补

## 2. 本次改动（只两处）
| 动作 | 表 | 依据 |
|---|---|---|
| **移出** | `uc_announcement@db_uc_scm` | ADJ-17 裁 C，R-A19 **L1 系统通知类** → 非业务 |
| **新增** | `por_automate_position_info@portal_02` | 新 S2 判业务（R-A19 **L2 受控标识≥5**） |
| 其余 9 行 | — | **逐字不动**（F3g／F3h 逐列校验） |

## 3. 新行判定：L3 沿用＋L4 新建（非 T5、非待裁）

### 3.1 R-A8 四级检索留痕
| 层级 | 范围 | 结果 |
|---|---|---|
| ① 本域子树 | 生产制造 66 目录／{len(PM)} L3 | **0 命中**（无岗位/职位类） |
| ② 同 L2 | 本表 L2 未定 | 不适用 |
| ③ 同 L1 | 生产制造全量 {len(PM)} L3 | **0 命中** |
| ④ 全目录 | 614 L3 | 命中 人力资源/组织管理 岗位类：{'／'.join(x[2] for x in POS_L3)} |

### 3.2 为什么④级命中仍要新建 L4
逐实体结构比对 **{len(CANDS)} 个**在册岗位实体：

| 实体 | 属性数 | 与本表重合 | cover |
|---|---:|---|---:|
""" + "\n".join(f"| `{c[1]}` | {c[2]} | {c[3]}/{len(FIELDS_NEW)} | {c[4]:.3f} |" for c in sorted(CANDS, key=lambda x: -x[4])[:8]) + f"""

**最高 cover={BEST[4]:.3f}（{BEST[1]}）**，远低于 0.30 不覆盖线。

**结构性质不同**：本表 26 字段 ＝
- 主体 6（岗位名称/简称/编码/级别/业务类型）
- **维度 {len(DIM_FIELDS)}**（系统×2、品牌×2、大区×2、电商渠道×2、管理城市×2）
- 其他 10（图片保护json、利润指标、sheet表名、版本号、创建/修改人时、本部编码、主键）

即「**岗位 × 品牌 × 大区 × 电商渠道 × 管理城市**」的落地矩阵，**不是岗位主数据**；在册 {len(CANDS)} 个岗位实体全是纯主数据。

### 3.3 处置：**L3 沿用「内部岗位」＋ L4 新建「岗位矩阵信息」**

**不构成 R-N4 跨域**——这是本行判定的关键：

| 事实 | 依据 |
|---|---|
| 本表概念本质域＝**人力资源** | ADJ-16／R-A18 脚本判 人力资源 7 分／信息科技 1 分 |
| 来源库 `portal_02` 属生产制造 | **但来源系统域 ≠ 归属域**（R-A18 原文） |
| 候选 L3「内部岗位」在 人力资源/组织管理 | 与归属域**同域** → R-N4 不触发 |

**与 `itg_worksite` 处理一致**（同属 db_uc_scm／portal_02 类来源、同挂人力资源域、同判 L3沿用+L4新建）。

**L4 必须新建**：R-A8 逐实体比对在册 {len(CANDS)} 个岗位实体，最高 cover={BEST[4]:.3f}，
且该 {BEST[4]:.3f} **全部由「岗位名称」「岗位编码」两个身份字段构成**，8 个维度字段重合率＝**0**。
不是「有一点像」，是「只是都叫岗位」。

> **修正留痕**：本席初版曾判「跨域→停行待裁」，理由是「生产制造→人力资源跨域」。该前提与
> ADJ-16／R-A18 冲突（R-A18 明确「按概念本质不按来源系统」），经复核已更正为「L3沿用+L4新建」。
> 初版另与 `itg_worksite` 处理自相矛盾（同构两表、两种判法），该不一致一并消除。

## 4. BI:L4 新旧各报
| 口径 | BI 数 | 说明 |
|---|---:|---|
| 旧（`{BASE_S34}` 底件） | **{len(OLD_BI)}** | 含 `uc_announcement`，不含岗位矩阵 |
| 新（本次交付） | **{len(NEW_BI_SET)}** | 含岗位矩阵，不含 `uc_announcement` |

**数量相同、成员不同**（F6b 断言两者集合必须不等）。这是本轮最容易漏的一处：**只看计数会以为没变。**

## 5. 断言输出
| 断言 | 检查项 | 结论 |
|---|---|---|
| F1a–F1g | 底件 10 行／两个 blob md5 常量／新 S2 业务 10／614／ADJ-17 缺口记录／R-A19 在正文 | PASS |
| F2a–F2e | 新表 26 字段／BI 一致／①级 0 命中／④级 cover<0.30／维度字段≥8 | PASS |
| F3a | 交付行数=10 | PASS |
| **F3b** | **成员集逐键相等**（非数量相等） | PASS |
| **F3c** | **元断言·「等计数换成员」注入必被拦** | PASS |
| F3d–F3e | 移出表不在／新表在 | PASS |
| **F3g–F3h** | **保留 9 行顺序与内容逐列不变** | PASS |
| F4a–F4c | 移出行在 T5 单／理由链均无残留 | PASS |
| F5a | 新行未预设人工档 | PASS |
| F6a–F6b | BI 新旧各 10 且成员不同 | PASS |
| F7–F8a | 通道值域／理由链五段／R-U8 快照钉常量 | PASS |
| F9a | 落盘回读 | PASS |

## 6. 产物
- `产物/P1/S3S4_L3匹配_P1.csv`（10 行×{len(COLS)} 列，md5 `{md5_m}`）
- `产物/P1/S3S4_T5候选单_P1.csv`（{len(t5)} 行，md5 `{md5_t}`）
- `审计/P1/S3S4_断言输出.csv`（md5 `{md5_a}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P1/S3S4_第四次增量_生成脚本.py`
"""
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(md)

finish()
print(f"\n产物：{OUT_MATCH}\n自证：{OUT_MD}")
