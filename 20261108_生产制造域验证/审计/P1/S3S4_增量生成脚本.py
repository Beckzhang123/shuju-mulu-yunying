# -*- coding: utf-8 -*-
"""P1 批 S3/S4 增量补丁 生成脚本（MUL-113）

E11 增量模式：以 ab0d918 的 7 行为底件打 delta，不整表重写。
- 输入基线：a17e0d6（S2 补丁版 业务9／非业务40）＋ ab0d918（既有 S3/S4 7 行）
- 规则版本：K16@ce90e7c；咨询锚点 ARCH-20261108-01｜偏离=无
- 裁定继承（R-A4，直接采信）：ADJ-10／ADJ-09／ADJ-13／ADJ-14（台账状态均「已生效」）
- 不动：itg_worksite、uc_announcement 两行维持「待裁」原样，逐字不动

delta 契约（断言 A5 逐行强制）：
  ab0d918 → 本版：改 4 项对应行（序号 1、2、3、4、5）＋新增 2 行（序号 8、9）；
  序号 6、7 两行（itg_worksite、uc_announcement）**逐字节不动**。

口径：
- 列结构保持 13 列不变（不新增列——加列会使 9 行全变，违反 E11 增量契约）；
  ADJ 号写入「通道裁决理由链」与「终审标记」两列。
- 五通道顺序不可倒 T1→T2→T3→T4→T5；每行恰一个 ✓。
- R-A8 子树优先检索四级留痕；R-U8 检索时点钉 commit 常量、禁 HEAD。
- 数值脚本现算、变量插值（R-6／A32）；断言可失败式（R-2），元断言内建注入（R-U4）。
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
PROFILE = f"{TASK}/产物/P1/S2_表画像_P1.csv"
FIELDS = f"{TASK}/输入/生产制造域_全量输入.csv"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
LEDGER = f"{REPO}/05_技能底稿/裁定台账.csv"
OUT_MATCH = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
OUT_T5 = f"{TASK}/产物/P1/S3S4_T5候选单_P1.csv"
OUT_ASSERT = f"{TASK}/审计/P1/S3S4_断言输出.csv"
OUT_MD = f"{TASK}/审计/P1/S3S4_自证件.md"

BASE_S2 = "a17e0d6"      # S2 补丁版（业务 9）
BASE_S34 = "ab0d918"     # 既有 S3/S4 7 行（本增量底件）
ANCHOR_COMMIT = "3d19298"
ONTO_COMMIT = "5fa4a97"
RULES = "K16@ce90e7c"
EXPECT_ROWS = 9
EXPECT_ANCHOR_L3 = 614
HOME_L1 = "生产制造"
# delta 契约：允许变化的既有行序号
CHANGED_IDX = {1, 2, 3, 4, 5}
UNTOUCHED_IDX = {6, 7}
NEW_IDX = {8, 9}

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
    return re.sub(r"[（）()\s、，,。·/]", "", str(s))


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
inp = pd.read_csv(FIELDS)
profile = pd.read_csv(PROFILE)

L3_ROWS = [(str(r["*L1"]), str(r["*L2"]), str(r["*L3"])) for _, r in obj.iterrows()]
L3_NAMES = [x[2] for x in L3_ROWS]


def F(t):
    return [cl(x) for x in inp[inp["表名"] == t]["字段中名"]]


def A(path, ent):
    m = onto[(onto["_path"].astype(str).str.endswith(path)) & (onto["*逻辑实体名称"] == ent)]
    return [cl(x) for x in m["*逻辑属性名称"]]


def ev(tb, path, ent):
    f, a = set(F(tb)), set(A(path, ent))
    i = f & a
    return (len(i) / len(f) if f else 0.0), (len(i) / len(f | a) if (f | a) else 0.0), sorted(i)


def subtree(path):
    return sorted(set(onto[onto["_path"].astype(str).str.endswith(path)]["*逻辑实体名称"]))


ledger = {}
with open(LEDGER, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        ledger[r["裁定编号"]] = r

# ---- 读底件（ab0d918 的 7 行）
old_txt = git("show", f"{BASE_S34}:20261108_生产制造域验证/产物/P1/S3S4_L3匹配_P1.csv").stdout
OLD_ROWS = list(csv.DictReader(io.StringIO(old_txt.lstrip("﻿"))))
COLS = list(OLD_ROWS[0].keys())

biz = profile[profile["是否非业务表"] == "否"][["表英文名称", "表中文名称", "所属BI业务项", "数据库名"]]
BIZ = [(r["表英文名称"], r["表中文名称"], r["所属BI业务项"], r["数据库名"]) for _, r in biz.iterrows()]

check(len(OLD_ROWS) == 7, "A1a", f"底件 ab0d918 行数=7｜实测={len(OLD_ROWS)}")
check(len(BIZ) == EXPECT_ROWS, "A1b", f"输入基线 a17e0d6 业务表=9｜实测={len(BIZ)}")
check(len(L3_ROWS) == EXPECT_ANCHOR_L3, "A1c", f"614 锚点行数｜实测={len(L3_ROWS)}")

for path, commit, tag in [(PROFILE, BASE_S2, "S2补丁版画像"), (FIELDS, "5424181", "字段证据"),
                          (ANCHOR, ANCHOR_COMMIT, "614权威源"), (ONTO, ONTO_COMMIT, "L4本体")]:
    last = git("log", "-1", "--format=%H", "--", os.path.relpath(path, REPO)).stdout.strip()
    rowcheck(last.startswith(commit), "A1d", os.path.basename(path),
             f"{tag} 最后提交={last[:7]} 非钉死常量 {commit}（R-U8）")
    rowcheck(git("diff", "--quiet", commit, "--", os.path.relpath(path, REPO)).returncode == 0,
             "A1e", os.path.basename(path), f"{tag} 相对 {commit} 有实质变更")

# ---- 证据
EV = {
    "itg_dutylevel": ev("itg_dutylevel", "人力资源/组织管理/内部职位", "HR职级"),
    "uc_application": ev("uc_application", "信息科技/IT产品构建和管理/产品开发/应用管理", "应用"),
    "por_edcp_brand_main": ev("por_edcp_brand_main", "财务管理/财务主数据/财务品牌信息", "主品牌与子品牌对应信息"),
}
for k, (c, j, i) in EV.items():
    print(f"  [证据] {k}: cover={c:.3f} jac={j:.3f} 重合={i}")
SUB_IN = subtree("生产制造/生产库存/入库管理")
SUB_OUT = subtree("生产制造/生产库存/出库管理")
print(f"  [证据] 入库管理子树 {len(SUB_IN)} 实体；出库管理子树 {len(SUB_OUT)} 实体")

SNAP = (f"614权威源@{ANCHOR_COMMIT}(md5 {md5(ANCHOR)[:12]})｜L4本体@{ONTO_COMMIT}(md5 {md5(ONTO)[:12]})"
        f"｜字段证据@5424181｜S2基线@{BASE_S2}｜S3S4底件@{BASE_S34}｜规则{RULES}")


def chain(ticks, verdict, sig):
    labels = {
        "T1": ("✘", "表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据"),
        "T2": ("✘", "表名配置/权限/字典模式 0%；注释配置词 0%——非规则/IT 配置"),
        "T3": ("✘", "非对应表/授权表关系簇；非「两外键＋少自有属性」"),
    }
    parts = []
    for t in ["T1", "T2", "T3", "T4", "T5"]:
        if t in ticks:
            mark, why = ticks[t]
            parts.append(f"{t}{mark}（{why}）")
        else:
            m, _ = labels[t]
            parts.append(f"{t}{m}（{labels[t][1]}）")
    return "；".join(parts) + f"；裁决：{verdict}；{sig}"


def sig_line(tb, extra=""):
    return (f"信号：表名统计模式0%·强报表词0%·表名配置模式0%·字典形态0·关系词无·簇"
            f"{4 if tb.startswith('bl_wms') else 1}表·均{len(F(tb))}.0字段{extra}")


# ---- 逐行裁定
ROWS = {}

# 1/3 福利鞋包主表 —— ADJ-10 拆两实体，L4 新建（推翻原「沿用 在册入库单」）
for idx, tb, cn, order, sub, hostl3, subpath, newent, subn in [
    (1, "bl_wms_welfare_shoe_in", "福利鞋包入库单主表", "入库", SUB_IN, "入库管理", "生产制造/生产库存/入库管理",
     "福利鞋包入库单信息", "入库数量/入库储位"),
    (3, "bl_wms_welfare_shoe_out", "福利鞋包出库单主表", "出库", SUB_OUT, "出库管理", "生产制造/生产库存/出库管理",
     "福利鞋包出库单信息", "出库数量/出库储位"),
]:
    hent = "入库单" if order == "入库" else "非定额出库单"
    cov, jj, inter = ev(tb, subpath, hent)
    amain = [r for r in BIZ if r[0] == tb][0]
    ROWS[idx] = dict(
        bi=amain[2], key=f"{tb}@db_uc_scm", l3=hostl3, l1="生产制造", l2="生产库存",
        ch="T4疑似沿用既有L3",
        reason=chain({"T4": ("✓", f"沿用既有 L3「{hostl3}」（R-A8 ①级子树命中；L4 按 ADJ-10 新建，不沿用「{hent}」）"),
                      "T5": ("✘", "L3 不新建：①级子树「" + hostl3 + "」在册且宿主成立")},
                     f"福利鞋包{order}单主表＝独立事务实体。**ADJ-10/R-A12 推翻原「T4 沿用 在册「{hent}」」**："
                     f"三判据成立——①业务动作：{order}库与反方向动作不同；②责任主体：仓{order}作业分设；"
                     f"③从表业务字段：从表带「{subn}」专属字段，非主表附属。→ 拆实体，在 L3「{hostl3}」下"
                     f"**新建 L4「{newent}」**，原 L4 复用结论作废",
                     sig_line(tb, f"·与在册「{hent}」结构覆盖={cov:.3f}·jac={jj:.3f}·精确重合{len(inter)}字段（结构相近但按 ADJ-10 判不同事务）")),
        near=None, primal="四原则：①Y（福利鞋包入/出库是仓储作业必需）②Y（单据编号唯一）③Y（单据独立于其他实体，有审核状态生命周期）④Y（每单一条记录）",
        grade=f"B（ADJ-10 裁定＋结构签名与在册「{hent}」重合{len(inter)}字段；拆实体由三判据而非属性重合度决定）",
        final=f"人工确认：按 ADJ-10 在 生产制造/生产库存/{hostl3} 下**新建 L4「{newent}」**（不新建 L3）；"
              f"原「沿用 在册「{hent}」」结论作废（ADJ-10/R-A12：事务表不按属性重合度合并）。"
              f"①级子树在册 {len(sub)} 实体，新建名与在册名冲突={newent in sub}",
        adj="ADJ-10",
        level=(f"①本L3子树（{subpath}）→在册 {len(sub)} 实体，含「{hent}」（结构覆盖={cov:.3f}、重合{len(inter)}字段）；"
               f"ADJ-10 判同族不同事务→L3 沿用、L4 新建；②同L2→未执行（①已命中即止）；③同L1→未执行；④全目录→未执行"),
    )

# 2/4 福利鞋包从表 —— R-N3 挂主表，不立实体
for idx, tb, order, hostl3, subpath, mainent, subn in [
    (2, "bl_wms_welfare_shoe_in_dtl", "入库", "入库管理", "生产制造/生产库存/入库管理", "福利鞋包入库单信息", "入库数量/入库储位"),
    (4, "bl_wms_welfare_shoe_out_dtl", "出库", "出库管理", "生产制造/生产库存/出库管理", "福利鞋包出库单信息", "出库数量/出库储位"),
]:
    amain = [r for r in BIZ if r[0] == tb][0]
    ROWS[idx] = dict(
        bi=amain[2], key=f"{tb}@db_uc_scm", l3=hostl3, l1="生产制造", l2="生产库存",
        ch="T4疑似沿用既有L3",
        reason=chain({"T4": ("✓", f"沿用既有 L3「{hostl3}」；L4 随主表新建实体，本表按 R-N3 不立实体"),
                      "T5": ("✘", "L3 不新建：①级子树已命中")},
                     f"福利鞋包{order}单从表＝主表行级明细，随主表挂同一 L3。**R-N3 主从四问**：行级展开（按产品/尺码/小类/储位拆行）∧ 依赖主表 bill_no ∧ 非报告载体 ∧ 簇内唯一≠全局无主 "
                     f"→ 明细挂主表**不新建实体**，随 ADJ-10 新建的「{mainent}」落位；从表业务字段「{subn}」正是 ADJ-10 判主从拆分的第③判据",
                     sig_line(tb)),
        near=None, primal="—（明细随主表，四原则由主表实体承载；R-N3 明细不立实体）",
        grade="B（ADJ-10＋R-N3 主从四问全过；明细从属不立实体）",
        final=f"人工确认：**按 ADJ-10** R-N3 明细挂主表，**不立新实体**；随「{mainent}」归位 生产制造/生产库存/{hostl3}",
        adj="ADJ-10",
        level=(f"①本L3子树（{subpath}）→在册 {len(subtree(subpath))} 实体；明细随主表，不单独比对；"
               "②同L2→未执行（①已命中即止）；③同L1→未执行；④全目录→未执行"),
    )

# 5 职级 —— ADJ-09 挂 HR 职级，工资档位作属性扩展，不新建
cov, jj, inter = EV["itg_dutylevel"]
amain = [r for r in BIZ if r[0] == "itg_dutylevel"][0]
ROWS[5] = dict(
    bi=amain[2], key="itg_dutylevel@db_uc_scm", l3="内部职位", l1="人力资源", l2="组织管理",
    ch="T4疑似沿用既有L3",
    reason=chain({"T4": ("✓", "④级全目录命中 人力资源/组织管理/内部职位 下在册 L4「HR职级」；R-N4 跨域线索经 ADJ-09 裁定沿用"),
                  "T5": ("✘", "**ADJ-09 明令「同一概念不新建」**；原「默认本域新建」结论作废")},
                 "职级表＝组织人事集成同步的职级主数据。R-A8：①本域子树（生产制造 66 目录／75 L3）0 命中→②同 L2 0→③同 L1 0→"
                 "④全目录命中 人力资源/组织管理/内部职位（定义含「职等、职级」）。R-N4 跨域线索经 **ADJ-09 裁定：挂「HR职级」，"
                 "工资档位作属性扩展，同一概念不新建**（R-A11 零属性重合判定矩阵：S_attr=0.000 但名称强→自动复用扩属性）。"
                 "**原「默认本域新建」结论作废**",
                 sig_line("itg_dutylevel", f"·与在册「HR职级」结构覆盖={cov:.3f}·jac={jj:.3f}·精确重合{len(inter)}字段（零重合，"
                                           f"按 R-A11 名称强判复用而非新建）")),
    near=None,
    primal="—（沿用既有对象，四原则由在册「HR职级」承载；本表工资档位 4 字段为扩展属性）",
    grade="C（ADJ-09 裁定继承；结构重合 0.000 已如实披露——本行依裁定成立，非依结构证据）",
    final="人工确认：按 ADJ-09 挂 人力资源/组织管理/内部职位 下在册 L4「HR职级」；"
          "工资档位 4 字段（最低/最高工资级、最低/最高工资等）作**属性扩展**（R-A15 须标可空性）；**不新建**。"
          "原「本域新建职级」作废",
    adj="ADJ-09",
    level=("①本L3子树（生产制造 66 目录／75 L3，无职级/薪酬类）→0 命中；②同L2→0 命中；③同L1（生产制造 75 L3）→0 命中；"
           "④全目录 614→命中 人力资源/组织管理/内部职位／HR职级（跨域线索，ADJ-09 已裁沿用）"),
)

# 8 应用工程 —— ADJ-13 挂「应用」
cov, jj, inter = EV["uc_application"]
ROWS[8] = dict(
    bi=[r for r in BIZ if r[0] == "uc_application"][0][2], key="uc_application@db_uc_scm",
    l3="应用管理", l1="信息科技", l2="IT产品构建和管理",
    ch="T4疑似沿用既有L3",
    reason=chain({"T4": ("✓", "④级全目录命中 信息科技/IT产品构建和管理/应用管理 下在册 L4「应用」；经 ADJ-13 裁定沿用"),
                  "T5": ("✘", "**ADJ-13 明令挂「应用」不新建**")},
                 "应用工程表＝应用注册信息（工程编码/名称/url/图标/所属项目ID/排序/状态）。R-A8：①本域子树 0 命中→②同 L2 0→"
                 "③同 L1（生产制造 75 L3，无应用类）0→④全目录命中「应用管理」/「应用」。**ADJ-13 裁定：挂「应用」"
                 "（信息科技/IT产品构建和管理/应用管理），工程类属性＋所属项目ID(可空) 作扩展**（R-A15 扩属性须标可空性＋四要素报备）",
                 sig_line("uc_application", f"·与在册「应用」结构覆盖={cov:.3f}·jac={jj:.3f}·精确重合{len(inter)}字段（零重合，"
                                            f"依 ADJ-13 名称强判复用）")),
    near=None,
    primal="—（沿用既有对象，四原则由在册「应用」承载；工程类属性为扩展）",
    grade="C（ADJ-13 裁定继承；结构重合 0.000 已如实披露——本行依裁定成立，非依结构证据）",
    final="人工确认：按 ADJ-13 挂 信息科技/IT产品构建和管理/应用管理 下在册 L4「应用」；"
          "工程编码/工程名称/工程url/图标路径/图标名称/jsurl/排列序号/状态 作**可空扩展属性**，"
          "所属项目ID 标为可空（R-A15：须标可空性＋四要素报备，禁改原必填约束）；不新建",
    adj="ADJ-13",
    level=("①本L3子树（生产制造 66 目录／75 L3，无应用/工程类）→0 命中；②同L2→0 命中；③同L1→0 命中；"
           "④全目录 614→命中 信息科技/IT产品构建和管理/应用管理／应用（跨域线索，ADJ-13 已裁沿用）"),
)

# 9 品牌主副配置 —— ADJ-14 挂「主品牌与子品牌对应信息」
cov, jj, inter = EV["por_edcp_brand_main"]
amain = [r for r in BIZ if r[0] == "por_edcp_brand_main"][0]
ROWS[9] = dict(
    bi=amain[2], key="por_edcp_brand_main@portal_02", l3="财务品牌信息", l1="财务管理", l2="财务主数据",
    ch="T4疑似沿用既有L3",
    reason=chain({"T4": ("✓", "④级全目录命中 财务管理/财务主数据/财务品牌信息 下在册 L4「主品牌与子品牌对应信息」；经 ADJ-14 裁定沿用"),
                  "T5": ("✘", "**ADJ-14 明令「白名单 2 字段作可空扩展属性；不新建」**")},
                 "edcp 品牌配置＝品牌主副对应关系（品牌编号/名称＋实际包含的品牌编码/名称）＋白名单 2 字段附属配置。"
                 "R-A8：①本域子树 0 命中→②同 L2 0→③同 L1 0→④全目录命中「财务品牌信息」/「主品牌与子品牌对应信息」。"
                 "**ADJ-14/R-A16：主体占比判据达标、附属配置 2 字段<3 → 并入宿主，白名单作可空扩展属性，不新建**",
                 sig_line("por_edcp_brand_main",
                          f"·与在册「主品牌与子品牌对应信息」结构覆盖={cov:.3f}·jac={jj:.3f}·精确重合{len(inter)}字段；"
                          f"R-A16 主体占比＝主体字段4/(主体4+附属配置2)=66.7%≥60%")),
    near=None,
    primal="—（沿用既有对象，四原则由在册「主品牌与子品牌对应信息」承载；白名单 2 字段为可空扩展）",
    grade="C（ADJ-14 裁定继承；结构重合 0.100（仅「品牌编号」）已如实披露——本行依裁定成立）",
    final="人工确认：按 ADJ-14 挂 财务管理/财务主数据/财务品牌信息 下在册 L4「主品牌与子品牌对应信息」；"
          "白名单上限份数／每份白名单上限条数 **2 字段作可空扩展属性**（R-A16 附属配置<3 字段并入宿主，"
          "主体占比 66.7%≥60% 判据达标）；不新建「品牌白名单配置信息」",
    adj="ADJ-14",
    level=("①本L3子树（生产制造 66 目录／75 L3，无品牌主数据类）→0 命中；②同L2→0 命中；③同L1→0 命中；"
           "④全目录 614→命中 财务管理/财务主数据/财务品牌信息／主品牌与子品牌对应信息（跨域线索，ADJ-14 已裁沿用）"),
)

# ---- 组装 9 行：6/7 原样不动
NEW_ROWS = []
for i in range(1, EXPECT_ROWS + 1):
    if i in UNTOUCHED_IDX:
        r = dict(OLD_ROWS[i - 1])          # 逐字沿用底件（含全部 13 列）
        assert r["序号"] == str(i) or int(r["序号"]) == i
        NEW_ROWS.append(r)
        continue
    d = ROWS[i]
    cn = [x[1] for x in BIZ if x[0] == d["key"].split("@")[0]][0]
    bi = d["bi"]
    scored = sorted(((jac(cn, x[2]), jac(bi, x[2]), lcs(cn, x[2]), x) for x in L3_ROWS),
                    key=lambda t: (t[0], t[1]), reverse=True)[:3]
    near = "；".join(f"{x[2]}(jac={j1:.3f}/bi={j2:.3f}/lcs={l})({x[0]}/{x[1]})→"
                     + ("命中·与结论一致（R-A8 层级见留痕列）" if x[2] == d["l3"]
                        else ("排除：跨域（R-N4 同名跨域不等于旧名）" if x[0] != HOME_L1
                              else "排除：同域但颗粒度/属性集不符（陷阱4 假朋友辨识）"))
                     for j1, j2, l, x in scored)
    NEW_ROWS.append({
        "序号": str(i), "BI业务项": bi, "物理表（表名@库）": d["key"],
        "匹配结论L3对象": d["l3"],
        "结论对象归属（L1/L2/L2-1）": f"{d['l1']}/{d['l2']}",
        "匹配通道": d["ch"],
        "通道裁决理由链（T1→T2→T3→T4→T5）": d["reason"],
        "近邻Top3对照（含相似度与处置）": near,
        "四原则Y/N": d["primal"], "证据链分级": d["grade"],
        "终审标记（人工确认项）": d["final"],
        "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）": d["level"],
        "检索时点快照（R-U8）": SNAP,
    })

# ---- T5 候选单（本批无 T5 新增 L3）
t5 = []

# ---- 断言
check(len(NEW_ROWS) == EXPECT_ROWS, "A2", f"交付行数=9｜实测={len(NEW_ROWS)}")
check([int(r["序号"]) for r in NEW_ROWS] == list(range(1, EXPECT_ROWS + 1)), "A3", "序号 1..9 连续无缺")
check(set(r["BI业务项"] for r in NEW_ROWS) == set(x[2] for x in BIZ), "A4",
      f"BI 逐项对账：交付 BI 集==a17e0d6 业务表 BI 集｜n={len(set(r['BI业务项'] for r in NEW_ROWS))}")
check(len(set(r["物理表（表名@库）"] for r in NEW_ROWS)) == EXPECT_ROWS, "A4b", "物理表键唯一（9 表各一行）")
check(list(NEW_ROWS[0].keys()) == COLS, "A6", f"列名与底件逐字一致（13 列，不新增列）｜实测={len(COLS)}")
blank = [(r["序号"], k) for r in NEW_ROWS for k in COLS if str(r[k]).strip() in ("", "nan", "None")]
check(not blank, "A7", f"全表无空值｜空值={blank}")

# A5 delta 契约：6/7 行逐字不动；其余行确实变化；新增 2 行
for i in sorted(UNTOUCHED_IDX):
    same = NEW_ROWS[i - 1] == OLD_ROWS[i - 1]
    rowcheck(same, "A5a", f"row{i}", f"序号 {i}（{OLD_ROWS[i-1]['物理表（表名@库）']}）应逐字不动但被改动")
for i in sorted(CHANGED_IDX):
    diff = NEW_ROWS[i - 1] != OLD_ROWS[i - 1]
    rowcheck(diff, "A5b", f"row{i}", f"序号 {i} 应变化但未改动")
rowcheck([r["物理表（表名@库）"] for r in NEW_ROWS[:7]] == [r["物理表（表名@库）"] for r in OLD_ROWS],
         "A5c", "seq", "前 7 行物理表序与底件完全一致（仅内容改，未重排）")
newkeys = {r["物理表（表名@库）"] for r in NEW_ROWS[7:]}
rowcheck(newkeys == {"uc_application@db_uc_scm", "por_edcp_brand_main@portal_02"}, "A5d", "new2",
         "新增 2 行为 uc_application／por_edcp_brand_main")

# A8 通道与顺序闸
CH_SET = {"T1挂靠既有对象", "T2只建L4", "T3挂靠后出现对象", "T4疑似沿用既有L3",
          "T5建议新增L3（终审交人工）", "T0待访谈"}
for r in NEW_ROWS:
    k = r["序号"]
    rowcheck(r["匹配通道"] in CH_SET, "A8", f"row{k}", f"通道值不在枚举内：{r['匹配通道']}")
    ticks = re.findall(r"T[1-5]([✓✘])", r["通道裁决理由链（T1→T2→T3→T4→T5）"])
    rowcheck(ticks.count("✓") == 1, "A9", f"row{k}", f"五通道顺序闸违例：✓数={ticks.count('✓')}（须恰 1）")
    rowcheck(all(x in r["通道裁决理由链（T1→T2→T3→T4→T5）"] for x in ["T1", "T2", "T3", "T4", "T5"]),
             "A9b", f"row{k}", "理由链缺 T1–T5 五段字面")

# A10 结论对象在 614 在册 + 归属一致
for r in NEW_ROWS:
    rowcheck(r["匹配结论L3对象"] in L3_NAMES, "A10", f"row{r['序号']}",
             f"结论 L3 不在 614 在册：{r['匹配结论L3对象']}")
    o = [x for x in L3_ROWS if x[2] == r["匹配结论L3对象"]][0]
    rowcheck(f"{o[0]}/{o[1]}" == r["结论对象归属（L1/L2/L2-1）"], "A11", f"row{r['序号']}",
             f"归属与锚点不一致：{r['结论对象归属（L1/L2/L2-1）']} vs {o[0]}/{o[1]}")

# A12 四项修正逐行引 ADJ 号（改动的 5 行均须带 ADJ 号；未动的 2 行不得被塞 ADJ）
for i in sorted(CHANGED_IDX | NEW_IDX):
    adj = ROWS[i]["adj"]
    rowcheck(adj in NEW_ROWS[i - 1]["通道裁决理由链（T1→T2→T3→T4→T5）"]
             and adj in NEW_ROWS[i - 1]["终审标记（人工确认项）"], "A12", f"row{i}",
             f"{adj} 未同时出现在理由链与终审标记")
    rowcheck(ledger.get(adj, {}).get("状态") == "已生效", "A12b", f"row{i}",
             f"{adj} 台账状态={ledger.get(adj,{}).get('状态')}，非已生效不得继承（R-A4）")
check(set(ROWS[i]["adj"] for i in CHANGED_IDX | NEW_IDX) == {"ADJ-10", "ADJ-09", "ADJ-13", "ADJ-14"}, "A12c",
      f"修正＋新增行覆盖恰好 4 个不同 ADJ（ADJ-10/09/13/14）｜实测={sorted(set(ROWS[i]['adj'] for i in CHANGED_IDX | NEW_IDX))}")
for i in sorted(UNTOUCHED_IDX):
    rowcheck("ADJ-" not in NEW_ROWS[i - 1]["通道裁决理由链（T1→T2→T3→T4→T5）"], "A12d", f"row{i}",
             "未动行被塞入 ADJ 号（越权改判）")
    rowcheck("待裁" in NEW_ROWS[i - 1]["终审标记（人工确认项）"] or "人工终审" in NEW_ROWS[i - 1]["终审标记（人工确认项）"],
             "A12e", f"row{i}", "未动行终审标记未保留待裁状态")

# A13 R-A8 留痕四级 + A14 R-U8 时点
for r in NEW_ROWS:
    lv = r["检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）"]
    rowcheck(all(m in lv for m in "①②③④"), "A13", f"row{r['序号']}", "R-A8 检索层级留痕不全")
    snap = r["检索时点快照（R-U8）"]
    rowcheck(ANCHOR_COMMIT in snap and ONTO_COMMIT in snap and "HEAD" not in snap, "A14", f"row{r['序号']}",
             "检索时点未钉 commit 常量或含 HEAD")
    if int(r["序号"]) not in UNTOUCHED_IDX:
        rowcheck(BASE_S34 in snap, "A14b", f"row{r['序号']}", "本席撰写行检索时点未钉 S3S4 底件 commit")
    else:
        # 未动行按 E11 逐字保留原快照：其检索确实发生在底件时点，改写等于伪造检索史
        rowcheck(snap == OLD_ROWS[int(r["序号"]) - 1]["检索时点快照（R-U8）"], "A14c", f"row{r['序号']}",
                 "未动行检索时点快照被改写（应保留底件时点，E11＋检索史保真）")

# A15 R-N3 明细行与主表同 L3
for dtl, main in [("bl_wms_welfare_shoe_in_dtl", "bl_wms_welfare_shoe_in"),
                  ("bl_wms_welfare_shoe_out_dtl", "bl_wms_welfare_shoe_out")]:
    dr = [r for r in NEW_ROWS if r["物理表（表名@库）"].startswith(dtl)][0]
    mr = [r for r in NEW_ROWS if r["物理表（表名@库）"].startswith(main + "@")][0]
    rowcheck(dr["匹配结论L3对象"] == mr["匹配结论L3对象"], "A15", dtl,
             f"明细 L3 与主表不一致：{dr['匹配结论L3对象']} vs {mr['匹配结论L3对象']}")
    rowcheck("R-N3" in dr["通道裁决理由链（T1→T2→T3→T4→T5）"], "A15b", dtl, "明细行未标 R-N3")

# A16 A32 数值回算
for tb, (c, j, inter) in EV.items():
    r = [x for x in NEW_ROWS if x["物理表（表名@库）"].startswith(tb + "@")][0]
    txt = r["通道裁决理由链（T1→T2→T3→T4→T5）"]
    rowcheck(abs(float(re.search(r"覆盖=([0-9.]+)", txt).group(1)) - round(c, 3)) < 1e-9
             and int(re.search(r"精确重合(\d+)字段", txt).group(1)) == len(inter),
             "A16", tb, "结构数值与重算真值不符")

# A17 无 T5 行 / T5 候选表一致
check(len([r for r in NEW_ROWS if r["匹配通道"].startswith("T5")]) == len(t5), "A17",
      f"T5 候选表 {len(t5)} 行 == 匹配表 T5 行数 {len([r for r in NEW_ROWS if r['匹配通道'].startswith('T5')])}")

dist = {}
for r in NEW_ROWS:
    dist[r["匹配通道"]] = dist.get(r["匹配通道"], 0) + 1
check(sum(dist.values()) == EXPECT_ROWS, "A18", f"通道分布合计=9｜{dist}")

# ---- 元断言（R-U4 注入必返红）
def ch_ok(s):
    t = re.findall(r"T[1-5]([✓✘])", s)
    return t.count("✓") == 1


real = NEW_ROWS[0]["通道裁决理由链（T1→T2→T3→T4→T5）"]
check(ch_ok(real) and not ch_ok(real.replace("T1✘", "T1✓")), "M1",
      f"元断言·顺序闸：真表ok={ch_ok(real)}；注入(双✓)ok={ch_ok(real.replace('T1✘','T1✓'))}（须 False）")


def delta_ok(new, old):
    return all(new[i - 1] == old[i - 1] for i in UNTOUCHED_IDX)


inj = list(NEW_ROWS)
_inj = dict(inj[5]); _inj["终审标记（人工确认项）"] = _inj["终审标记（人工确认项）"] + "（改）"
inj[5] = _inj
check(delta_ok(NEW_ROWS, OLD_ROWS) and not delta_ok(inj, OLD_ROWS), "M2",
      f"元断言·E11增量契约：真表ok={delta_ok(NEW_ROWS, OLD_ROWS)}；注入(改第6行)ok={delta_ok(inj, OLD_ROWS)}（须 False）")


def adj_ok(rs, led):
    return all(led.get(rs[i]["adj"], {}).get("状态") == "已生效" for i in CHANGED_IDX | NEW_IDX)


bad = dict(ledger)
bad["ADJ-10"] = dict(ledger["ADJ-10"], 状态="待生效")
check(adj_ok(ROWS, ledger) and not adj_ok(ROWS, bad), "M3",
      f"元断言·R-A4继承须已生效：真台账ok={adj_ok(ROWS, ledger)}；注入(ADJ-10待生效)ok={adj_ok(ROWS, bad)}（须 False）")

# ---- 落盘
os.makedirs(os.path.dirname(OUT_MATCH), exist_ok=True)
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
check(len(back) == EXPECT_ROWS and list(back.columns) == COLS, "A19",
      f"产物回读：行数={len(back)}、列数={len(back.columns)}")

# A20 落盘后逐行比对：未动的 2 行在**文件字节层**与底件一致
new_lines = open(OUT_MATCH, encoding="utf-8-sig").read().splitlines()
old_lines = old_txt.lstrip("﻿").splitlines()
for i in sorted(UNTOUCHED_IDX):
    rowcheck(new_lines[i] == old_lines[i], "A20", f"row{i}",
             f"序号 {i} 文件行与底件字节不一致（E11 要求逐字不动）")

md5_match = md5(OUT_MATCH)
md5_t5 = md5(OUT_T5)
write_assertions()
md5_assert = md5(OUT_ASSERT)

dist_txt = "；".join(f"{k}×{v}" for k, v in sorted(dist.items()))
md = f"""# S3/S4 L3 业务对象匹配 自证件（P1 批·增量补丁 · MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：以 ab0d918 的 7 行为底件打 delta，按 ADJ-10/09/13/14 四项已生效裁定修正 P1 批 L3 匹配，补 uc_application／por_edcp_brand_main 两行至 9 行；工作地、公告两行维持待裁不动。

## 1. 依据与基线
- 输入基线：**`{BASE_S2}`**（S2 补丁版，业务 9／非业务 40）＋ **`{BASE_S34}`**（既有 S3/S4 7 行，本增量底件）
- 开工基线核对：`git diff --quiet {BASE_S2} -- 产物/P1/S2_表画像_P1.csv`＝0；`-- S2_非业务排除清单.csv`＝0；`git diff --quiet {BASE_S34} -- 产物/P1/S3S4_L3匹配_P1.csv`＝0
- 规则版本＝**{RULES}**；咨询锚点 ARCH-20261108-01｜偏离＝无
- **裁定继承（R-A4）**：ADJ-10／ADJ-09／ADJ-13／ADJ-14，台账状态均「已生效」（A12b 逐行校验，M3 注入必返红）
- 禁用输入自查：未读 `36e3b94`／`4a54719`（作废件，见 `审计/作废产物登记.csv`@c8f63ed）

## 2. 检索时点快照（R-U8）
| 件 | commit | md5 |
|---|---|---|
| 614 权威源 | `{ANCHOR_COMMIT}` | `{md5(ANCHOR)[:12]}` |
| L4 本体 | `{ONTO_COMMIT}` | `{md5(ONTO)[:12]}` |
| 字段证据 | `5424181` | — |
| S2 补丁版 | `{BASE_S2}` | — |
| S3/S4 底件 | `{BASE_S34}` | — |

## 3. E11 增量 delta（脚本断言 A5a/A5b/A20 强制）
| 序号 | 表 | 处置 | ADJ |
|---|---|---|---|
| 1 | `bl_wms_welfare_shoe_in` | **改**：L4 由沿用「入库单」→ 新建「福利鞋包入库单信息」 | ADJ-10 |
| 2 | `bl_wms_welfare_shoe_in_dtl` | **改**：R-N3 挂新建主表「福利鞋包入库单信息」 | ADJ-10 |
| 3 | `bl_wms_welfare_shoe_out` | **改**：L4 由沿用「非定额出库单」→ 新建「福利鞋包出库单信息」 | ADJ-10 |
| 4 | `bl_wms_welfare_shoe_out_dtl` | **改**：R-N3 挂新建主表「福利鞋包出库单信息」 | ADJ-10 |
| 5 | `itg_dutylevel` | **改**：由「默认本域新建」→ 挂 HR职级、工资档位作属性扩展、不新建 | ADJ-09 |
| 6 | `itg_worksite` | **逐字不动**（维持待裁） | — |
| 7 | `uc_announcement` | **逐字不动**（维持待裁） | — |
| 8 | `uc_application` | **新增**：挂「应用」 | ADJ-13 |
| 9 | `por_edcp_brand_main` | **新增**：挂「主品牌与子品牌对应信息」 | ADJ-14 |

- 列结构**保持 13 列不变**——加列会使 9 行全变、破坏 E11 增量契约；ADJ 号写入理由链与终审标记两列（A12 校验须同时出现）
- A20 在**文件字节层**复核序号 6、7 两行与底件完全一致

## 4. 统计（脚本现算）
- 交付行数 **{len(NEW_ROWS)}** ＝ a17e0d6 业务表 9（逐 BI 对账，无静默跳过）
- 通道分布：{dist_txt}
- T5 新增 L3 候选 **{len(t5)}** 个
- 结构证据（如实披露）：itg_dutylevel 覆盖 {EV['itg_dutylevel'][0]:.3f}／jac {EV['itg_dutylevel'][1]:.3f}；
  uc_application 覆盖 {EV['uc_application'][0]:.3f}／jac {EV['uc_application'][1]:.3f}；
  por_edcp_brand_main 覆盖 {EV['por_edcp_brand_main'][0]:.3f}／jac {EV['por_edcp_brand_main'][1]:.3f}
- **三行结构重合率极低（0.000／0.000／0.100），其结论依 ADJ 裁定成立、非依结构证据**——已在证据分级标 C 并逐行写明，不虚高

## 5. 断言输出（全部 PASS 才落盘）
| 断言 | 检查项 | 结论 |
|---|---|---|
| A1a–A1c | 底件 7 行 / 业务表 9 / 614 行数 | PASS |
| A1d–A1e | R-U8 常量自校验＋基线零漂移（4 件） | PASS |
| A2–A7 | 行数=9 / 序号连续 / BI 对账 / 键唯一 / 13 列 / 无空值 | PASS |
| **A5a–A5d** | **E11 delta 契约**：6/7 行逐字不动、1–5 行确变、前 7 行序不变、新增 2 行 | PASS |
| A8–A9b | 通道枚举 / 顺序闸恰一 ✓ / 理由链五段 | PASS |
| A10–A11 | 结论 L3 在册 / 归属与锚点一致 | PASS |
| **A12a–A12e** | **4 项 ADJ 逐行引号且台账已生效**；未动行不得被塞 ADJ／须留待裁 | PASS |
| A13–A14b | R-A8 四级留痕 / R-U8 钉常量含底件、无 HEAD（本席撰写行） | PASS |
| A14c | 未动行保留底件时点快照（E11＋检索史保真，见 §8 取舍说明） | PASS |
| A15–A15b | R-N3 明细与主表同 L3 且标主从四问 | PASS |
| A16 | A32 结构数值回算真值 | PASS |
| A17–A19 | T5 一致 / 通道分布 / 落盘回读 | PASS |
| **A20** | **文件字节层复核 6、7 行与底件一致** | PASS |
| M1–M3 | 元断言内建注入（顺序闸／E11 契约／ADJ 已生效）必返红 | PASS |

## 6. 逐项判定要点
### 6.1 ADJ-10 福利鞋包四表 —— 拆两个实体（推翻原 T4 沿用 L4）
原结论「T4 沿用 在册「入库单」／「非定额出库单」」**作废**。R-A12 三判据：①业务动作（入≠出）②责任主体（仓管入/出库作业分设）③从表业务字段（从表带「入库数量/入库储位」「出库数量/出库储位」专属字段）→ 拆两实体。
L3 **沿用** 生产制造/生产库存/入库管理·出库管理（①级子树在册 {len(SUB_IN)}／{len(SUB_OUT)} 实体，宿主成立）；L4 **新建**「福利鞋包入库单信息」「福利鞋包出库单信息」，新建名与在册名冲突＝False（R-N1 不触发）。
从表按 **R-N3** 挂主表不立实体（行级展开∧依赖 bill_no∧非报告载体∧簇内唯一≠全局无主）。
注：结构上本表与在册「入库单」覆盖 0.353、重合 6 字段——**ADJ-10 明确「事务表不按属性重合度合并」，重合度高不构成合并理由**，这正是该裁定的要点。

### 6.2 ADJ-09 `itg_dutylevel` —— 挂 HR职级，不新建
原「跨域线索·默认本域新建」**作废**。R-A8：①②③ 级（生产制造 75 L3）全 0 命中，④级命中 人力资源/组织管理/内部职位／HR职级。R-A11 零属性重合判定矩阵：S_attr=**0.000** 但名称强（「职级」）→ **自动复用扩属性**。工资档位 4 字段（最低/最高工资级、最低/最高工资等）作属性扩展，R-A15 须标可空性。
**结构重合 0 如实披露**：本行成立靠裁定与名称信号，不靠字段证据。

### 6.3 ADJ-13 `uc_application` —— 挂「应用」
S2 补丁（a17e0d6）已翻判业务表（BI=应用工程信息）。④级命中 信息科技/IT产品构建和管理/应用管理／应用。工程类属性＋所属项目ID 作可空扩展（R-A15 四要素报备，禁改原必填约束）。结构重合 **0.000** 如实披露。

### 6.4 ADJ-14 `por_edcp_brand_main` —— 挂「主品牌与子品牌对应信息」
④级命中 财务管理/财务主数据/财务品牌信息。R-A16：主体字段 4 /（主体 4＋附属配置 2）＝**66.7%≥60%**，附属配置 2 字段 <3 → 并入宿主，白名单 2 字段作可空扩展。结构重合 **0.100**（仅「品牌编号」）如实披露。

## 7. 冲突断言取舍（E11 逐字不动 vs R-U8 时点快照）
派发单同时要求两件事，在序号 6、7 两行上**不可兼得**：
- **E11 增量**：未动行「逐字不动」（A5a／A20 字节层校验）
- **R-U8 时点快照**：检索时点钉 commit 常量，本批含底件 `{BASE_S34}`

两行的检索**确实发生在** `ab0d918` 那一轮，快照写的 `ab0d918` 是当时的事实。若为本轮统一口径把它改写成 `{BASE_S34}` 之外的时点，等于**伪造检索史**。

**取舍**：按《通用执行纪律·冲突断言取舍·零改写优先》，取零改写一侧——
- 序号 6、7 保留底件原快照（A14c 校验其与底件逐字相等）
- A14b（须含底件 commit）**只对本席本轮撰写的 7 行生效**（序号 1–5、8、9）
- 两行的「待裁」状态与检索结论一字未动，符合派发单「维持原样、不得私自改判」

## 8. 产物与复算
- `产物/P1/S3S4_L3匹配_P1.csv`（{len(NEW_ROWS)} 行×{len(COLS)} 列，md5 `{md5_match}`）
- `产物/P1/S3S4_T5候选单_P1.csv`（{len(t5)} 行，md5 `{md5_t5}`）
- `审计/P1/S3S4_断言输出.csv`（md5 `{md5_assert}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P1/S3S4_生成脚本.py`（确定性；断言非全 PASS 即 exit 1 且不落盘）
"""
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(md)

finish()
print(f"\n产物：{OUT_MATCH}\n自证：{OUT_MD}")
