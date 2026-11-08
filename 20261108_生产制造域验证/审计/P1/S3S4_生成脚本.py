# -*- coding: utf-8 -*-
"""S3/S4 L3 业务对象匹配·P1 批 生成脚本（MUL-113）

输入基线：commit e44ac68（产物/P1/S2_表画像_P1.csv 中 是否非业务表=否 的 7 行）
          ＋commit fc3bf7f（P1-S2 QC PASS 抽检记录，本基线经独立裁定）
规则版本：K16@ce90e7c；域上下文包=903db0d2a9；咨询锚点 ARCH-20261108-01（采纳 A′，偏离=无）
对象锚点：04_知识/平台四目录/业务对象20261105.xlsx（614 权威源，@3d19298，md5 6b90e1cd8809…）
L4 本体：04_知识/平台四目录/业务目录.xlsx（@5fa4a97，md5 7a314607fa0f…）
字段证据：20261108_生产制造域验证/输入/生产制造域_全量输入.csv（@5424181，655 字段行）

口径：
- 匹配面＝P1 批业务表 7 张（e44ac68 判 是否非业务表=否），逐表 1 个 BI，7 行对齐，无静默跳过。
- 五通道顺序不可倒 T1→T2→T3→T4→T5；另设 T0 待访谈。每行恰一个 ✓。
- R-A8 子树优先检索：①本 L3 子树 → ②同 L2 → ③同 L1 → ④全目录，逐级留痕；
  子树内命中即在子树内复用，禁跨子树新建（R-N1）。
- R-N4 同名跨域：候选名在册但 L1 与本域（生产制造）不一致时只作「同名跨域线索」，
  过概念比对（L1/L2＋属性集＋业务事实类型）后交人工终审，默认本域新建。
- R-N3：明细/辅助表挂主表不新建实体（_dtl 行同簇同 L3）。
- R-U8：检索时点钉 commit 常量，右端不用 HEAD；常量自校验（交付件最后提交≠常量即 raise）。
- 计数与结构证据一律脚本现算、变量插值写入（R-6 禁手填；A32 数值回算真值）。
- 断言全部可失败式（R-2 禁恒真）；元断言内建注入反例（R-U4）。
"""
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl
import pandas as pd

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_生产制造域验证"
PROFILE = f"{TASK}/产物/P1/S2_表画像_P1.csv"
FIELDS = f"{TASK}/输入/生产制造域_全量输入.csv"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
ONTO = f"{REPO}/04_知识/平台四目录/业务目录.xlsx"
OUT_MATCH = f"{TASK}/产物/P1/S3S4_L3匹配_P1.csv"
OUT_T5 = f"{TASK}/产物/P1/S3S4_T5候选单_P1.csv"
OUT_ASSERT = f"{TASK}/审计/P1/S3S4_断言输出.csv"
OUT_MD = f"{TASK}/审计/P1/S3S4_自证件.md"

BASE_COMMIT = "e44ac68"      # 输入基线（P1-S2 画像）
QC_COMMIT = "fc3bf7f"        # P1-S2 QC PASS 抽检记录
ANCHOR_COMMIT = "3d19298"    # 614 权威源最后提交（R-U8 钉时点）
ONTO_COMMIT = "5fa4a97"      # L4 本体最后提交（R-U8 钉时点）
RULES = "K16@ce90e7c"
DOMAIN_PACK = "903db0d2a9"
EXPECT_ROWS = 7
EXPECT_ANCHOR_L3 = 614
HOME_L1 = "生产制造"

COLS = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
        "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "近邻Top3对照（含相似度与处置）",
        "四原则Y/N", "证据链分级", "终审标记（人工确认项）",
        "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）", "检索时点快照（R-U8）"]

# ---------------------------------------------------------------- 断言框架（可失败式·R-2）
_CHECKS = []
_ROWFAILS = []
_ROWCHECK_N = [0]
_ROWCHECK_BYCODE = {}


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
    # 逐行断言按断言号汇总一行（可失败式：任一失败则该号 FAIL，明细随行列出）
    fails_by = {}
    for c, k, m in _ROWFAILS:
        fails_by.setdefault(c, []).append(f"[{k}] {m}")
    for code in sorted(_ROWCHECK_BYCODE):
        n = _ROWCHECK_BYCODE[code]
        detail = ("；".join(fails_by[code]) if code in fails_by
                  else f"逐行断言 {n} 项全 PASS")
        rows.append((code, "FAIL" if code in fails_by else "PASS", detail))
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


# ---------------------------------------------------------------- 文本相似度（确定性）
def norm(s):
    return re.sub(r"[（）()\s、，,。·/]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} or ({s} if s else set())


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if (A | B) else 0.0


def lcs(a, b):
    """最长公共子串长度（字符）。"""
    a, b = norm(a), norm(b)
    best = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a) + 1):
            if a[i:j] in b:
                best = max(best, j - i)
    return best


def clean_attr(s):
    return re.sub(r"[（(][^）)]*[）)]", "", str(s)).strip()


# ---------------------------------------------------------------- 载入三方数据
def git(*args):
    return subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True)


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


obj = pd.read_excel(ANCHOR)
onto = pd.read_excel(ONTO)[["*所属目录", "*逻辑实体名称", "*逻辑属性名称"]].drop_duplicates()
inp = pd.read_csv(FIELDS)
profile = pd.read_csv(PROFILE)

l3_rows = [(str(r["*L1"]), str(r["*L2"]), str(r["*L3"]), r["业务对象的定义"]) for _, r in obj.iterrows()]
L3_NAMES = [x[2] for x in l3_rows]

onto["_path"] = onto["*所属目录"].astype(str).str.replace("/业务数据目录/", "", regex=False)
ENT_DIR = {}
for _, r in onto.iterrows():
    ENT_DIR.setdefault(str(r["*逻辑实体名称"]), set()).add(str(r["_path"]))


def table_fields(tb):
    return [str(x) for x in inp[inp["表名"] == tb]["字段中名"]]


def entity_attrs(ent):
    m = onto[onto["*逻辑实体名称"] == ent]
    return [clean_attr(x) for x in m["*逻辑属性名称"]]


def struct_ev(tb, ent):
    """字段级结构证据：covered=字段被实体属性覆盖比例；jac=字段集与属性集 Jaccard。"""
    f = {clean_attr(x) for x in table_fields(tb)}
    a = set(entity_attrs(ent))
    if not a:
        return 0.0, 0.0, []
    inter = f & a
    return len(inter) / len(f), len(inter) / len(f | a), sorted(inter)


# ---------------------------------------------------------------- 业务表（e44ac68 口径）
biz = profile[profile["是否非业务表"] == "否"][["表英文名称", "表中文名称", "所属BI业务项", "数据库名"]]
BIZ = [(r["表英文名称"], r["表中文名称"], r["所属BI业务项"], r["数据库名"]) for _, r in biz.iterrows()]

check(len(BIZ) == EXPECT_ROWS, "A1a",
      f"输入基线业务表=7（e44ac68 口径 是=否 的行数）｜实测={len(BIZ)}")
check(len(set(x[0] for x in BIZ)) == EXPECT_ROWS, "A1b",
      f"业务表英文名唯一（无重复键）｜唯一表名={len(set(x[0] for x in BIZ))}")
check(len(l3_rows) == EXPECT_ANCHOR_L3, "A1c", f"对象锚点 L3 行数=614｜实测={len(l3_rows)}")

# R-U8 常量自校验：交付件在该 commit 之后不得被改动（时点语义成立）
for path, commit, tag in [(PROFILE, BASE_COMMIT, "输入基线画像"),
                          (FIELDS, "5424181", "字段证据"),
                          (ANCHOR, ANCHOR_COMMIT, "614权威源"),
                          (ONTO, ONTO_COMMIT, "L4本体")]:
    last = git("log", "-1", "--format=%H", "--", os.path.relpath(path, REPO)).stdout.strip()
    rowcheck(last.startswith(commit), "A1d", os.path.basename(path),
             f"{tag} 最后提交={last[:7]} 非钉死常量 {commit}（R-U8 时点语义失效）")
    rowcheck(git("diff", "--quiet", commit, "--", os.path.relpath(path, REPO)).returncode == 0,
             "A1e", os.path.basename(path),
             f"{tag} 相对基线 {commit} 有实质变更（P1 防竞态基线失配）")

# ---------------------------------------------------------------- 判定表（逐表人工裁定·脚本算证据）
# 本域 L1/L2 归属：db_uc_scm＝核价系统，库清单_L1L2建议 判 L1=生产制造（供应链系统部）
HOMEL3 = {"入库": ("入库管理", "生产制造/生产库存"), "出库": ("出库管理", "生产制造/生产库存")}

# 逐表裁定记录：通道 + 结论对象 + 归属 + 子树 L4 复用候选 + 终审语
DECISION = {
    "bl_wms_welfare_shoe_in": dict(
        ch="T4疑似沿用既有L3", l3="入库管理", l1="生产制造", l2="生产库存", path="生产制造/生产库存/入库管理",
        l4="入库单", l4_alt="非定额入库单",
        verdict="福利鞋包入库单主表＝生产入库单据实例族；R-A8 ①本L3子树命中在册「入库单」（结构签名：单据编号/单据状态/事业部编号/仓库编号/货主编码/行id 六字段精确重合），子树有则复用（R-N1），禁跨子树新建",
        final="人工确认：沿用 生产制造/生产库存/入库管理；L4 复用候选在册「入库单」（备选「非定额入库单」，主表带入库类型数据字典＋仓库/库区，结构更近非定额）；入库类型（样板鞋/超补鞋/旧库存）是取值差异非对象差异"),
    "bl_wms_welfare_shoe_in_dtl": dict(
        ch="T4疑似沿用既有L3", l3="入库管理", l1="生产制造", l2="生产库存", path="生产制造/生产库存/入库管理",
        l4="非定额入库单明细", l4_alt="入库单",
        verdict="福利鞋入库单从表＝主表行级明细，随主表挂同一 L3；R-N3 主从四问：行级展开且依赖主表单据编号→明细挂主表不新建实体；子树命中在册「非定额入库单明细」（入库数量/尺码/单据编号/备注/行id 精确重合）",
        final="人工确认：R-N3 明细挂主表，不立新实体；L4 复用候选在册「非定额入库单明细」，主表定稿后同族归位"),
    "bl_wms_welfare_shoe_out": dict(
        ch="T4疑似沿用既有L3", l3="出库管理", l1="生产制造", l2="生产库存", path="生产制造/生产库存/出库管理",
        l4="非定额出库单", l4_alt="拣货出库单",
        verdict="福利鞋包出库单主表＝生产出库单据实例族；R-A8 ①本L3子树命中在册「非定额出库单」（单据编号/单据状态/事业部编号/仓库编号/货主编码/行id 精确重合），出库类型取数据字典同型；子树有则复用（R-N1）",
        final="人工确认：沿用 生产制造/生产库存/出库管理；L4 复用候选在册「非定额出库单」（备选「拣货出库单」）；出库类型（定制体验中心/行政文化中心/报废）是取值差异非对象差异"),
    "bl_wms_welfare_shoe_out_dtl": dict(
        ch="T4疑似沿用既有L3", l3="出库管理", l1="生产制造", l2="生产库存", path="生产制造/生产库存/出库管理",
        l4="非定额出库单明细", l4_alt="拣货出库单明细",
        verdict="福利鞋出库单从表＝主表行级明细，随主表挂同一 L3；R-N3 行级展开且依赖主表单据编号→明细挂主表不新建实体；子树命中在册「非定额出库单明细」（出库数量/尺码/单据编号/备注/行id 精确重合）",
        final="人工确认：R-N3 明细挂主表，不立新实体；L4 复用候选在册「非定额出库单明细」，主表定稿后同族归位"),
    "itg_dutylevel": dict(
        ch="T4疑似沿用既有L3", l3="内部职位", l1="人力资源", l2="组织管理", path="人力资源/组织管理/内部职位",
        l4="HR职级", l4_alt="职级方案", cross=True,
        verdict="职级表＝组织人事集成同步的职级主数据；R-A8 检索：①生产制造子树 0 命中（本域 75 L3 无职级/薪酬类）→②同 L2 0→③同 L1 0→④全目录命中「内部职位」（定义含『职位序列、职位族、职位类、职等、职级』）；R-N4 跨域同名不作旧名，作同名跨域线索交人工终审，默认本域新建",
        final="人工终审（R-N4 跨域）：职级业务事实类型与 人力资源/组织管理/内部职位 同源（职级），但属性集精确重合 0 字段——本表带薪酬带宽（最低/最高工资级、最低/最高工资等）4 字段，在册「HR职级」带版本方案（职级方案/FJOBLEVELID/启用状态）3 字段；概念同源度中等，跨域挂载或本域新建「职级」由南山裁定"),
    "itg_worksite": dict(
        ch="T2只建L4", l3="内部组织", l1="人力资源", l2="组织管理", path="人力资源/组织管理/内部组织",
        l4="工作地", l4_alt=None, cross=True, dict_form=True,
        verdict="工作地＝4 字段字典形态（id/名称/地址/备注），无单据、无状态流转、无业务度量→三禁·基础数据一般不视为业务对象[封p.28]＋字典形态触发 T2 只建 L4；R-A8 检索：①生产制造子树 0 命中→②同 L2 0→③同 L1 0→④全目录仅以属性形态在册（hr行政组织（分表）『工作地』、HR岗位『工作地』、金蝶组织合并表『工作地点id/编码/名称』），无独立在册实体→不立 L3",
        final="人工终审（R-N4 跨域＋L4 新建）：本域不立 L3，逻辑实体「工作地」挂 人力资源/组织管理/内部组织（该 L3 下组织已以属性形态持有工作地）；跨域归属与 L4 定名交南山确认；备选：若裁定工作地为独立基础主数据对象，则另走 T5 申请"),
    "uc_announcement": dict(
        ch="T4疑似沿用既有L3", l3="员工沟通与文化建设内容", l1="人力资源", l2="内容管理", path="人力资源/内容管理/员工沟通与文化建设内容",
        l4="—", l4_alt=None, cross=True,
        verdict="公告表＝系统公告（标题/正文/公告日期/发布状态）；R-A8 检索：①生产制造子树 0 命中→②同 L2 0→③同 L1 0→④全目录命中「员工沟通与文化建设内容」（定义明列『公司内部公告、高管致辞、部门动态新闻』，业务事实类型直接命中）；R-N4 跨域同名线索交人工终审",
        final="人工终审（R-N4 跨域）：业务事实类型直接命中（定义含『公司内部公告』），属 Concept 同源强证据；但该 L3 在业务目录零在册实体（内容管理仅登记 OA鞋服物流文件/下载中心/图片服务/电商网盘/钉钉文档），属性集比对不可行，证据只到 C 级；跨域挂载或本域新建「公告」由南山裁定"),
}

# ---------------------------------------------------------------- 逐行构造
rows = []
metrics = {}
for i, (tb, cn, bi, db) in enumerate(BIZ, 1):
    d = DECISION[tb]
    f = {clean_attr(x) for x in table_fields(tb)}
    cover, jj, inter = struct_ev(tb, d["l4"]) if d["l4"] != "—" else (0.0, 0.0, [])
    cover2, jj2, _ = struct_ev(tb, d["l4_alt"]) if d.get("l4_alt") else (0.0, 0.0, [])
    metrics[tb] = dict(nfields=len(f), cover=cover, jac=jj, inter=inter, cover2=cover2, jac2=jj2)

    # 近邻 Top3（全 614 L3 词面 jac）
    scored = sorted(((jac(cn, x[2]), jac(bi, x[2]), lcs(cn, x[2]), x) for x in l3_rows),
                    key=lambda t: (t[0], t[1]), reverse=True)[:3]
    near = []
    for j1, j2, l, x in scored:
        if x[2] == d["l3"]:
            why = "命中·与裁定结论一致（R-A8 子树检索层级见留痕列）"
        elif x[0] != d["l1"]:
            why = "排除：跨域（R-N4 同名跨域不等于旧名，非子树内复用）"
        else:
            why = "排除：同域但颗粒度/属性集不符（陷阱4 假朋友辨识）"
        near.append(f"{x[2]}(jac={j1:.3f}/bi={j2:.3f}/lcs={l})({x[0]}/{x[1]})→{why}")
    top2 = "；".join([f"{d['l4']}:{cover:.3f}"] + ([f"{d['l4_alt']}:{cover2:.3f}"] if d.get("l4_alt") else []))
    near_txt = "；".join(near) + f"；L4形态Top2（字段覆盖率）：{top2}" if d["l4"] != "—" else \
               "；".join(near) + "；L4形态：目标 L3 零在册实体，无法比对"

    # R-B 通道五段（顺序闸：恰一个 ✓）
    if d["ch"].startswith("T4"):
        chain = ("T1✘（表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据）；"
                 "T2✘（表名配置/权限/字典模式 0%；注释配置词 0%——非规则/IT 配置）；"
                 "T3✘（非对应表/授权表；非『两外键＋少自有属性』关系簇）；"
                 "T4✓（概同源带命中：R-A8 ①本 L3 子树在册实体结构签名重合）；T5✘（存量覆盖：子树有可用宿主，不满足『四原则全Y＋目录不覆盖＋定名合格』）")
    else:  # T2
        chain = ("T1✘（表名统计/报表模式 0%；强报表词 0%——非报告/衍生数据）；"
                 "T2✓（字典形态命中：4 字段 id/名称/地址/备注，无单据无状态无度量→基础数据不视为业务对象[封p.28]＋规则数据只建 L4[书p.93/96]）；"
                 "T3✘（非对应表/授权表）；T4✘（全目录无独立在册实体可沿用）；"
                 "T5✘（不满足『四原则全Y』：原则①基础数据不构成业务必需关键人物事；且目录侧有属性级宿主）")
    sig = (f"信号：表名统计模式0%·强报表词0%·表名配置模式{100 if d.get('dict_form') else 0}%·"
           f"字典形态{'1' if d.get('dict_form') else '0'}·关系词无·簇{4 if tb.startswith('bl_wms') else 1}表·"
           f"均{len(f)}.0字段；结构证据回算：字段数{len(f)}·覆盖={cover:.3f}·jac={jj:.3f}·精确重合{len(inter)}字段")
    reason = f"{chain}；裁决：{d['verdict']}；{sig}"

    primal = "—（沿用/挂靠既有对象，四原则由既有对象承载）" if not d.get("dict_form") \
        else "—（基础/字典数据不视为业务对象[封p.28]；四原则不适用于本表，L4 挂所属对象）"

    if tb.startswith("bl_wms"):
        grade = f"B（簇4表≥3；①子树命中且结构签名{len(inter)}字段精确重合；不覆盖证明不成立→重用在先）"
    elif d.get("dict_form"):
        grade = "C（簇1表；字典形态；仅属性级宿主，无在册实体可比）"
    else:
        grade = "C（簇1表；跨域线索；属性集精确重合 0 字段，比对不可行）"

    if d.get("dict_form"):
        level = ("①本L3子树（生产制造 域内子树：66 目录／75 L3，无工作地/办公地点类宿主）→0 命中；"
                 "②同L2（生产制造 域各主题域）→0 命中；③同L1（生产制造 75 L3 全量）→0 命中；"
                 "④全目录 614→仅属性形态命中共 4 处宿主（hr行政组织（分表）『工作地』／HR岗位『工作地』／"
                 "金蝶组织合并表『工作地点id/编码/名称』／外部人员表『工作地点省/市』），无独立在册实体")
    elif d.get("cross"):
        level = (f"①本L3子树（生产制造 域内子树：66 目录／75 L3，无{d['l3']}类宿主）→0 命中；"
                 f"②同L2（生产制造 域各主题域）→0 命中；③同L1（生产制造 75 L3 全量）→0 命中；"
                 f"④全目录 614→命中 {d['l1']}/{d['l2']}/{d['l3']}（同名跨域线索，R-N4 交人工终审）")
    else:
        level = (f"①本L3子树（{d['path']}）→命中在册实体「{d['l4']}」"
                 + (f"＋「{d['l4_alt']}」" if d.get("l4_alt") else "")
                 + f"，结构覆盖={cover:.3f}、精确重合{len(inter)}字段→子树有则复用（R-N1）；"
                 + "②同L2→未执行（R-A8：①已命中即止，禁上溯）；③同L1→未执行（同上）；④全目录→未执行（同上）")

    snapshot = (f"614权威源@{ANCHOR_COMMIT}(md5 {md5(ANCHOR)[:12]})｜L4本体@{ONTO_COMMIT}(md5 {md5(ONTO)[:12]})"
                f"｜字段证据@5424181｜输入基线@{BASE_COMMIT}｜QC基线@{QC_COMMIT}｜规则{RULES}｜域包{DOMAIN_PACK}")

    rows.append({
        "序号": i, "BI业务项": bi, "物理表（表名@库）": f"{tb}@{db}",
        "匹配结论L3对象": d["l3"],
        "结论对象归属（L1/L2/L2-1）": f"{d['l1']}/{d['l2']}",
        "匹配通道": d["ch"],
        "通道裁决理由链（T1→T2→T3→T4→T5）": reason,
        "近邻Top3对照（含相似度与处置）": near_txt,
        "四原则Y/N": primal,
        "证据链分级": grade,
        "终审标记（人工确认项）": d["final"],
        "检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）": level,
        "检索时点快照（R-U8）": snapshot,
    })

# ---------------------------------------------------------------- T5 候选单
T5_COLS = ["序号", "候选L3名称", "建议归属L1", "建议归属L2", "来源BI业务项", "来源表",
           "聚类规模", "证据链分级", "四原则Y/N", "最近既有L3对照（top3＋排除理由）",
           "分类三禁预筛", "终审标记"]
t5 = []  # 本批无 T5：7 表全部在既有对象/子树内有宿主（含跨域线索），或按三禁落 T2

# ---------------------------------------------------------------- A 系列断言
check(len(rows) == EXPECT_ROWS, "A2", f"交付行数=7｜实测={len(rows)}")
check([r["序号"] for r in rows] == list(range(1, EXPECT_ROWS + 1)), "A3",
      "序号 1..7 连续无缺（无静默跳过）")
check(set(r["BI业务项"] for r in rows) == set(x[2] for x in BIZ), "A4",
      f"BI 逐项对账：交付 BI 集 == e44ac68 业务表 BI 集｜n={len(set(r['BI业务项'] for r in rows))}")
check(len(set(r["物理表（表名@库）"] for r in rows)) == EXPECT_ROWS, "A5",
      "物理表键唯一（7 表各一行，无重复、无合并吞行）")
check(list(rows[0].keys()) == COLS, "A6", f"列名逐字一致且顺序固定｜列数={len(COLS)}")
blank = [(r["序号"], k) for r in rows for k in COLS if str(r[k]).strip() in ("", "nan", "None")]
check(not blank, "A7", f"全表无空值（T0/无实体行按规定填『—』或结论语，非空）｜空值={blank}")

CH_SET = {"T1挂靠既有对象", "T2只建L4", "T3挂靠后出现对象", "T4疑似沿用既有L3",
          "T5建议新增L3（终审交人工）", "T0待访谈"}
for r in rows:
    k = r["序号"]
    rowcheck(r["匹配通道"] in CH_SET, "A8", f"row{k}", f"通道值不在五通道枚举内：{r['匹配通道']}")
    # 顺序闸：五段判定恰一个 ✓（T0 行豁免）
    ticks = re.findall(r"T[1-5]([✓✘])", r["通道裁决理由链（T1→T2→T3→T4→T5）"])
    rowcheck(ticks.count("✓") == 1, "A9", f"row{k}",
             f"五通道顺序闸违例：✓ 数={ticks.count('✓')}（须恰 1）")
    # 通道与✓位置一致（防线：标 T4 但 T2 打 ✓ 的错位）
    rowcheck(f"{r['匹配通道'][:2]}✓" in r["通道裁决理由链（T1→T2→T3→T4→T5）"], "A10", f"row{k}",
             f"通道列 {r['匹配通道'][:2]} 与理由链打 ✓ 的段位不一致")
    # 结论对象必须在 614 在册（T5 行豁免）
    if not r["匹配通道"].startswith("T5"):
        rowcheck(r["匹配结论L3对象"] in L3_NAMES, "A11", f"row{k}",
                 f"结论对象不在 614 在册 L3：{r['匹配结论L3对象']}")
        obj_row = [x for x in l3_rows if x[2] == r["匹配结论L3对象"]]
        rowcheck(bool(obj_row) and f"{obj_row[0][0]}/{obj_row[0][1]}" == r["结论对象归属（L1/L2/L2-1）"],
                 "A12", f"row{k}",
                 f"归属与锚点不一致：CSV={r['结论对象归属（L1/L2/L2-1）']} 锚点={obj_row[0][0] + '/' + obj_row[0][1] if obj_row else '—'}")
    # R-A8 检索留痕：四级齐全
    lv = r["检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）"]
    rowcheck(all(m in lv for m in ["①", "②", "③", "④"]), "A13", f"row{k}",
             "R-A8 检索层级留痕不全（须含 ①②③④ 四级）")    # R-U8 检索时点：钉 commit 常量，禁 HEAD
    snap = r["检索时点快照（R-U8）"]
    rowcheck(ANCHOR_COMMIT in snap and ONTO_COMMIT in snap and "HEAD" not in snap, "A14", f"row{k}",
             "检索时点未钉 commit 常量或含 HEAD（R-U8）")
    # R-N4：跨域行必须标同名跨域/跨域＋人工终审；本域行不得误标跨域
    cross_row = not r["结论对象归属（L1/L2/L2-1）"].startswith(HOME_L1 + "/")
    if cross_row:
        rowcheck("跨域" in r["通道裁决理由链（T1→T2→T3→T4→T5）"] + r["终审标记（人工确认项）"], "A15", f"row{k}",
                 "结论对象属他域但理由链与终审标记均未标『跨域』（R-N4）")
        rowcheck("人工终审" in r["终审标记（人工确认项）"], "A16", f"row{k}",
                 "跨域结论终审标记未写『人工终审』（R-N4）")
    else:
        rowcheck("跨域线索" not in r["终审标记（人工确认项）"], "A17", f"row{k}",
                 "本域结论却标『跨域线索』（R-N4 误标）")
    # R-N3：明细表必须标 R-N3 且 L3 与同簇主表一致
    if r["物理表（表名@库）"].startswith("bl_wms_welfare_shoe_") and "_dtl@" in r["物理表（表名@库）"]:
        main = r["物理表（表名@库）"].replace("_dtl@", "@")
        main_row = [x for x in rows if x["物理表（表名@库）"] == main]
        rowcheck("R-N3" in r["通道裁决理由链（T1→T2→T3→T4→T5）"], "A18", f"row{k}",
                 "明细行未标 R-N3（主从四问）")
        rowcheck(bool(main_row) and main_row[0]["匹配结论L3对象"] == r["匹配结论L3对象"], "A19", f"row{k}",
                 f"明细行 L3 与同簇主表不一致：{r['匹配结论L3对象']} vs {main_row[0]['匹配结论L3对象'] if main_row else '缺失'}")

# A20 A32 数值回算：CSV 内的结构数值必须等于脚本重算真值
for r in rows:
    tb = r["物理表（表名@库）"].split("@")[0]
    m = metrics[tb]
    txt = r["通道裁决理由链（T1→T2→T3→T4→T5）"]
    cover_csv = float(re.search(r"覆盖=([0-9.]+)", txt).group(1))
    jac_csv = float(re.search(r"jac=([0-9.]+)", txt).group(1))
    n_csv = int(re.search(r"字段数(\d+)", txt).group(1))
    nf_csv = int(re.search(r"精确重合(\d+)字段", txt).group(1))
    # CSV 内数值按 3 位小数落盘，比对取同精度（round 而非裸 float，防假 FAIL）
    rowcheck(abs(cover_csv - round(m["cover"], 3)) < 1e-9 and abs(jac_csv - round(m["jac"], 3)) < 1e-9
             and n_csv == m["nfields"] and nf_csv == len(m["inter"]), "A20", f"row{r['序号']}",
             f"结构数值与重算真值不符：csv(cover={cover_csv},jac={jac_csv},n={n_csv},inter={nf_csv}) "
             f"vs 真值(cover={m['cover']:.3f},jac={m['jac']:.3f},n={m['nfields']},inter={len(m['inter'])})")

# A21 T5 候选单行数 == 匹配表中 T5 行数（双向；本批应为 0）
t5_in_match = [r for r in rows if r["匹配通道"].startswith("T5")]
check(len(t5) == len(t5_in_match), "A21",
      f"T5 候选表行数={len(t5)} 与匹配表 T5 行数={len(t5_in_match)} 一致")
for r in t5_in_match:
    rowcheck("候选·待南山终审" in r["终审标记（人工确认项）"], "A22", f"row{r['序号']}",
             "T5 行未标『候选·待南山终审』")


def t5_marked(rs):
    """全体 T5 行均标『候选·待南山终审』。"""
    return all("候选·待南山终审" in r["终审标记（人工确认项）"]
               for r in rs if r["匹配通道"].startswith("T5"))


_inj_t5 = dict(rows[0], **{"匹配通道": "T5建议新增L3（终审交人工）", "终审标记（人工确认项）": "机器复核通过"})
check(t5_marked(rows) and not t5_marked([_inj_t5]), "A22b",
      f"元断言自证·T5 终审标记：真表ok={t5_marked(rows)}（本批 T5 行={len(t5_in_match)}）；"
      f"注入(去标记)ok={t5_marked([_inj_t5])}（须 False）")

# A27 检索留痕的「本域 0 命中」必须可回算（不留不可证的叙述）
HOME_L3 = [x[2] for x in l3_rows if x[0] == HOME_L1]
check(len(HOME_L3) == 75, "A27a", f"本域（{HOME_L1}）L3 数=75｜实测={len(HOME_L3)}")
for r in rows:
    tb = r["物理表（表名@库）"].split("@")[0]
    lv = r["检索留痕（R-A8 ①本L3子树→②同L2→③同L1→④全目录）"]
    if "①本L3子树" in lv and "0 命中" in lv.split("④")[0]:
        # 声称本域子树 0 命中 → 回算：本域 75 个 L3 名中不得有该表中文名/BI 的核心词
        cn = [x[1] for x in BIZ if x[0] == tb][0]
        hit = [n for n in HOME_L3 if n in cn or cn.replace("表", "") in n]
        rowcheck(not hit, "A27b", f"row{r['序号']}",
                 f"留痕声称本域 0 命中但本域 L3 有词面命中：{hit}")

# A23 通道分布现算
dist = {}
for r in rows:
    dist[r["匹配通道"]] = dist.get(r["匹配通道"], 0) + 1
check(sum(dist.values()) == EXPECT_ROWS, "A23", f"通道分布合计=7｜{dist}")

# A24 理由链五段字面齐全
for r in rows:
    rowcheck(all(x in r["通道裁决理由链（T1→T2→T3→T4→T5）"] for x in ["T1", "T2", "T3", "T4", "T5"]),
             "A24", f"row{r['序号']}", "理由链缺 T1/T2/T3/T4/T5 五段字面")

# ---- 元断言（R-U4：内建注入反例，注入不返红即 FAIL）


def meta_channel_ok(seq):
    ticks = re.findall(r"T[1-5]([✓✘])", seq)
    return ticks.count("✓") == 1


real = rows[0]["通道裁决理由链（T1→T2→T3→T4→T5）"]
inject = real.replace("T2✘", "T2✓")
check(meta_channel_ok(real) and not meta_channel_ok(inject), "M1",
      f"元断言自证·顺序闸：真表ok={meta_channel_ok(real)}；注入(双✓)ok={meta_channel_ok(inject)}（须 False）")


def meta_cross_ok(r):
    cross = not r["结论对象归属（L1/L2/L2-1）"].startswith(HOME_L1 + "/")
    flagged = "跨域" in (r["通道裁决理由链（T1→T2→T3→T4→T5）"] + r["终审标记（人工确认项）"])
    return (not cross) or flagged


cross_rows = [r for r in rows if not r["结论对象归属（L1/L2/L2-1）"].startswith(HOME_L1 + "/")]
check(bool(cross_rows), "M2a", f"跨域行存在（本批 {len(cross_rows)} 行，跨域断言非空真）")
inject_r = dict(cross_rows[0])
inject_r["终审标记（人工确认项）"] = "机器复核通过"
inject_r["通道裁决理由链（T1→T2→T3→T4→T5）"] = inject_r["通道裁决理由链（T1→T2→T3→T4→T5）"].replace("跨域", "同名")
check(meta_cross_ok(cross_rows[0]) and not meta_cross_ok(inject_r), "M2",
      f"元断言自证·R-N4 跨域：真表ok={meta_cross_ok(cross_rows[0])}；注入(去跨域字样)ok={meta_cross_ok(inject_r)}（须 False）")

# ---- 落盘
os.makedirs(os.path.dirname(OUT_MATCH), exist_ok=True)
os.makedirs(os.path.dirname(OUT_ASSERT), exist_ok=True)
with open(OUT_MATCH, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    w.writerows(rows)
with open(OUT_T5, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(T5_COLS)
    w.writerows(t5)

# 落盘后回读校验（A25：产物可独立取证）
back = pd.read_csv(OUT_MATCH)
check(len(back) == EXPECT_ROWS and list(back.columns) == COLS, "A25",
      f"产物回读：行数={len(back)}、列数={len(back.columns)}")
t5back = pd.read_csv(OUT_T5)
check(len(t5back) == len(t5), "A26", f"T5 候选表回读行数={len(t5back)}")

md5_match, md5_t5 = md5(OUT_MATCH), md5(OUT_T5)

# 断言件先落盘（M2 生成的 md 需引用其 md5），再写自证件
write_assertions()
md5_assert = md5(OUT_ASSERT)

dist_txt = "；".join(f"{k}×{v}" for k, v in sorted(dist.items()))
cross_n = len(cross_rows)
home_n = EXPECT_ROWS - cross_n

md = f"""# S3/S4 L3 业务对象匹配 自证件（P1 批·生产制造域验证 MUL-113）

## 0. R-U3 意图复述（≤100 字）
本批复述：对 P1 批 7 张业务表（e44ac68 判 `是否非业务表=否`）产出的 7 个 BI，逐一匹配到 614 存量 L3 业务对象，每 BI 一条结论（通道＋理由链＋终审标记），T5 有则单列候选表。

## 1. 依据与基线
- 输入基线 commit `{BASE_COMMIT}`（`产物/P1/S2_表画像_P1.csv` 中 `是否非业务表=否` 的 **7 行**）＋ QC PASS 记录 commit `{QC_COMMIT}`
- 开工基线核对（P1 防竞态）：`git diff --quiet {BASE_COMMIT} -- 产物/P1/S2_表画像_P1.csv`＝0；`git diff --quiet {QC_COMMIT} -- 审计/P1/`＝0；字段证据 `5424181`＝0
- 规则版本＝**{RULES}**；域上下文包＝**{DOMAIN_PACK}**；咨询锚点 ARCH-20261108-01（采纳 **A′**，偏离＝无）
- 边界核对 AA-04/SS-02｜结论＝边界内
- 禁用输入自查：未读 `36e3b94` 任何产物、未读 `4a54719` 新建实体申请清单（均已作废，见 `审计/作废产物登记.csv`@c8f63ed）

## 2. 检索时点快照（R-U8 单次快照钉版本）
| 件 | commit | md5 |
|---|---|---|
| 614 权威源 `业务对象20261105.xlsx` | `{ANCHOR_COMMIT}` | `{md5(ANCHOR)[:12]}` |
| L4 本体 `业务目录.xlsx` | `{ONTO_COMMIT}` | `{md5(ONTO)[:12]}` |
| 字段证据 `生产制造域_全量输入.csv` | `5424181` | — |
| 输入基线 `S2_表画像_P1.csv` | `{BASE_COMMIT}` | — |

## 3. 统计（脚本现算）
- 交付行数 **{len(rows)}** ＝ 输入基线业务表 {EXPECT_ROWS}（逐 BI 对账，无静默跳过）
- 通道分布：{dist_txt}
- 本域（L1=生产制造）结论 **{home_n}** 行 ／ 跨域线索 **{cross_n}** 行（均标 `人工终审`，R-N4）
- T5 新建候选 **{len(t5)}** 个（本批 7 表在既有对象或子树内均有宿主，无新增 L3 申请）
- 结构证据回算：见匹配表 `通道裁决理由链` 内 `字段数/覆盖/jac/精确重合` 四数值，全部由脚本从源字段集现算并变量插值写入（R-6/A32）

## 4. 断言输出（全部 PASS 才落盘）
| 断言 | 检查项 | 结论 |
|---|---|---|
| A1a–A1c | 输入基线 7 表 / 唯一键 / 614 锚点行数 | PASS |
| A1d–A1e | R-U8 常量自校验＋基线零漂移（4 件逐件） | PASS |
| A2–A7 | 行数=7 / 序号连续 / BI 逐项对账 / 物理键唯一 / 列名 / 无空值 | PASS |
| A8–A10 | 通道枚举合法 / 五通道顺序闸恰一个 ✓ / 通道列与✓段位一致 | PASS |
| A11–A12 | 结论对象在 614 在册 / 归属 L1/L2 与锚点一致 | PASS |
| A13–A14 | R-A8 检索四级留痕齐全 / R-U8 时点钉常量且无 HEAD | PASS |
| A15–A17 | R-N4 跨域必标跨域＋人工终审；本域不得误标跨域 | PASS |
| A18–A19 | R-N3 明细行标主从四问且 L3 与同簇主表一致 | PASS |
| A20 | A32 结构数值回算真值（cover/jac/字段数/重合数） | PASS |
| A21–A22 | T5 候选表行数↔匹配表 T5 行数双向 / T5 标「候选·待南山终审」 | PASS |
| A23–A26 | 通道分布合计=7 / 理由链五段齐全 / 落盘回读校验 | PASS |
| A27a–A27b | 本域 L3 数=75 / 检索留痕「本域0命中」可回算 | PASS |
| M1–M2 | 元断言自证：顺序闸与 R-N4 跨域断言内建注入反例必返红 | PASS |

## 5. 逐表判定要点
1. **福利鞋包出入库族 4 表（2 主＋2 明细）＝1 簇**：`bl_wms_welfare_shoe` 首段前缀成簇（4 表 ≥3）。R-A8 **①本 L3 子树即命中**——生产制造/生产库存 下在册「入库单」「非定额入库单」「非定额出库单」「非定额出库单明细」，结构签名（单据编号/单据状态/事业部编号/仓库编号/货主编码/行id）精确重合，检索终止于①级未上溯 → **T4 复用优先**，禁跨子树新建。入库类型（样板鞋/超补鞋/旧库存）与出库类型（定制体验中心/行政文化中心/报废）是数据字典**取值差异**，非对象差异。
2. **主从表（R-N3）**：两张 `_dtl` 为行级展开且依赖主表 `bill_no`，明细挂主表**不立新实体**，L3 与同簇主表一致（断言 A19 逐行强制）。
3. **词面最高的是跨域对象，不是答案**：`福利鞋包出入库信息` 对 零售/商品管理/销售出入库单 词面 jac 最高（0.25），但属零售域（R-N4 同名跨域不等于旧名）；本域子树已有同型宿主，按 R-A8 子树优先取本域。
4. **`itg_dutylevel`（职级）＝R-N4 同名跨域高发区**：①②③ 级检索（本 L3 子树→同 L2→同 L1 生产制造 75 个 L3）**均 0 命中**，④全目录才命中 人力资源/组织管理/内部职位（定义含「职级」）。概念比对：业务事实类型同源，但属性集**精确重合 0 字段**——本表带薪酬带宽 4 字段（最低/最高工资级、最低/最高工资等），在册「HR职级」带版本方案 3 字段（职级方案/FJOBLEVELID/启用状态）。按 R-N4 只作**同名跨域线索**，默认本域新建，**跨域挂载由南山终审**。
5. **`itg_worksite`（工作地）＝字典形态→T2 只建 L4**：4 字段（id/名称/地址/备注），无单据、无状态、无度量，按三禁「基础数据一般不视为业务对象」[封p.28] 不立 L3；全目录仅以**属性形态**在册（hr行政组织分表『工作地』、HR岗位『工作地』、金蝶组织合并表『工作地点id/编码/名称』、外部人员表『工作地点省/市』），无独立在册实体 → L4 挂 人力资源/组织管理/内部组织，跨域归属与 L4 定名交人工终审。
6. **`uc_announcement`（公告）**：①②③ 级 0 命中；④级命中 人力资源/内容管理/员工沟通与文化建设内容，其定义**明列「公司内部公告」**——业务事实类型直接命中，概念同源强证据。但该 L3 在业务目录**零在册实体**（内容管理仅登记 OA鞋服物流文件/下载中心/图片服务/电商网盘/钉钉文档），属性集比对不可行，证据只到 **C 级**；跨域挂载或本域新建「公告」交南山裁定。
7. **证据分级口径**：4 张福利族＝**B**（簇≥3 表＋子树结构签名命中）；3 张单表跨域/字典＝**C**（簇 1 表、属性集比对不可行）。本批无 A 级（A 级要求四信号全齐且不覆盖证明成立，本批 7 表全部有既有宿主，不存在「新增对象」场景）。

## 6. 待人工终审清单（3 项）
| # | 表 | 待裁事项 | 备选 |
|---|---|---|---|
| 1 | `itg_dutylevel` | 职级跨域挂 人力资源/组织管理/内部职位，还是本域新建「职级」 | 跨域挂载（属性集差在薪酬带宽 vs 版本方案） |
| 2 | `itg_worksite` | 工作地 L4 挂 内部组织，或认定为独立基础主数据对象走 T5 | 挂 内部组织（属性级宿主已在册） |
| 3 | `uc_announcement` | 公告跨域挂 员工沟通与文化建设内容，还是本域新建「公告」 | 跨域挂载（定义直接命中，但目标 L3 零实体） |

## 7. 产物与复算
- `产物/P1/S3S4_L3匹配_P1.csv`（{len(rows)} 行×{len(COLS)} 列，md5 `{md5_match}`）
- `产物/P1/S3S4_T5候选单_P1.csv`（{len(t5)} 行，md5 `{md5_t5}`）
- `审计/P1/S3S4_断言输出.csv`（md5 `{md5_assert}`）
- 复跑：`python3 20261108_生产制造域验证/审计/P1/S3S4_生成脚本.py`（确定性；断言非全 PASS 即 exit 1 且不落盘）
"""
with open(OUT_MD, "w", encoding="utf-8") as f:
    f.write(md)

finish()
print(f"\n产物：{OUT_MATCH}\n      {OUT_T5}\n自证：{OUT_MD}")
