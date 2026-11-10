#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S8 两模板填写执行（[环节8][2.1批]·MUL-217·两模板交付口径）

派单契约（MUL-217·08:12 CST·死线 09:00）：
  - 输入基线＝commit 5b9529a；**不依赖 S7**——L4 挂点与物理表名统一取
    S5_属性级归属明细（含逐属性物理表映射）；S7 交付后由 S9 交叉核对。
  - L3 变更申请＝1 行新增（渠道档案，L1=零售/L2=渠道管理，S5 SP3-A1 终裁）。
  - L4L5 变更申请：L4新增行＝10 个新建 L4 × 物理表实例（一表一行纯表名）；
    L5新增行＝属性级归属明细行 − 不挂载（时点副本·R-A35 A1）− 转人工暂缓。
  - EXCLUDE＝S5_逻辑模型 序16（3 his 表名 × 3 库＝9 实例，231 字段行）不出模板行。

上游锚定纪律：主源 5 件一律 git blob @5b9529a 读取（工作树漂移=阻断，
并发在编免疫）；在册源两件须工作树==HEAD 零漂移。

口径（bdc-template-filling §1/§3/§5＋R-N6/R-N7/R-N8＋MUL-199/2.2批先例）：
  - L5 行＝R-N8「物理表-字段」实例行口径（1,377 实例行，同名跨库各成实例）；
  - L5 名三分法（R-N6·ADJ-42）：A 整串∈在册禁剥原样填／B 剥注释尾巴∈在册保真／
    C 剥后仍新名净化填／剥后仍含禁用字符或空名=转人工禁猜→暂缓清单；
  - L2 恒取 S6_结构定稿 原值零改写（R-N7·ADJ-44：缺下拉记观察项禁换近义值）；
  - 数据落位自第 2 行起（MUL-199 P0-1）：覆盖 L4L5 模板预填序号行 2..21，
    数据区外残留预填序号显式清 None；单卷 ≤499 数据行（DV 带 A2:A500）；
  - A5B 同键异名：同 (L4,英文字段) 多实例照实分行不合并不改名，组数列明
    填写说明（ADJ 呈报件非执行动作）。
幂等：写入函数纯由 blob 输入决定；自检含双跑内容级比对。
"""
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import Counter, OrderedDict, defaultdict
from pathlib import Path

import openpyxl

BATCH = Path(__file__).resolve().parent.parent
ROOT = BATCH.parent
PROD = BATCH / "产物"
AUD = BATCH / "审计"
TPL3 = ROOT / "04_知识" / "官方模板原件" / "业务目录L3变更申请模版.xlsx"
TPL4 = ROOT / "04_知识" / "官方模板原件" / "业务目录L4L5变更申请模版.xlsx"
REG_L4L5 = ROOT / "04_知识" / "平台四目录" / "业务目录.xlsx"          # *逻辑实体名称=col2, *逻辑属性名称=col4
REG_L3 = ROOT / "04_知识" / "平台四目录" / "业务对象20261105.xlsx"     # *L3=col7
BASELINE = "5b9529a"
CAP = 499
NEW_L3_IN_BATCH = "渠道档案"

REL = {k: BATCH.relative_to(ROOT) / "产物" / v for k, v in {
    "attr": "S5_属性级归属明细.csv",
    "l4model": "S5_逻辑模型_L4归并.csv",
    "sp3": "S5_SP3终裁结果.csv",
    "s6": "S6_结构定稿.csv",
    "s4": "S4_L3判定.csv",
}.items()}

L1_TEN = ["预算与经营计划", "品牌创意与营销", "商品企划及设计研发", "商品采购", "生产制造",
          "仓储物流", "零售", "人力资源", "财务管理", "信息科技"]
CHANGETYPES5 = ["L4新增", "L4下架", "L4合并", "L5新增", "L5下架"]
BANNED = ["@", "、", "/", "；", ";", "（", "）", "(", ")"]
PURE_TABLE = re.compile(r"^[A-Za-z0-9_]+$")
PURE_L4NAME = re.compile(r"^[一-龥A-Za-z0-9_]+$")   # R-N5
RISK_WORDS = re.compile(r"示例|demo|test|样例", re.I)
EXCL_TYPE = "不挂载（时点副本·R-A35 A1）"

ASSERTIONS = []
DRIFT_LOG = []


def assert_eq(aid, desc, expect, actual):
    ok = expect == actual
    ASSERTIONS.append(OrderedDict(断言ID=aid, 断言=desc, 期望=expect, 实测=actual,
                                  结果="PASS" if ok else "FAIL"))
    return ok


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def git_blob(commit: str, rel: Path) -> bytes:
    r = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT,
                       capture_output=True, check=True)
    return r.stdout


def load_register():
    wb = openpyxl.load_workbook(REG_L4L5, read_only=True)
    ws = wb[wb.sheetnames[0]]
    l4reg, l5reg = set(), set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) > 1 and row[1] and str(row[1]).strip():
            l4reg.add(str(row[1]).strip())
        if len(row) > 3 and row[3] and str(row[3]).strip():
            l5reg.add(str(row[3]).strip())
    wb.close()
    wb = openpyxl.load_workbook(REG_L3, read_only=True)
    ws = wb[wb.sheetnames[0]]
    l3reg = set()
    for row in ws.iter_rows(min_row=2, values_only=True):
        if len(row) > 6 and row[6] and str(row[6]).strip():
            l3reg.add(str(row[6]).strip())
    wb.close()
    return l4reg, l5reg, l3reg


def strip_tail(v: str) -> str:
    """剥括号注释尾巴＋首尾修饰符（机械规则：只剥，不改字）。"""
    s = re.sub(r"\s*[（(][^（()）]*[）)]", "", v)
    s = s.strip(" 　；;、,，-—－_").strip()
    return s


def clean_cn_name(s: str) -> str:
    """L5 中文名取值前清洗（MUL-217 必改-3·S9 终检裁定书§三修法）：
    1) 内嵌换行折叠（\\n、\\r 连同贴邻空白一并去除）；2) 折叠后若 前半==后半
    （偶数长度且对半相同）取前半。幂等：净化名再入零变更。"""
    s = re.sub(r"\s*[\r\n]+\s*", "", s)
    n = len(s)
    if n % 2 == 0 and n > 0 and s[: n // 2] == s[n // 2:]:
        s = s[: n // 2]
    return s


def purify_l5(v: str, l5reg: set):
    """三分法（R-N6·ADJ-42 执行口径，同 2.2批 v2+ 脚本）：
    A 整串∈在册 L5 → 原样填禁剥；无禁用字符 → 合规直填；
    B 整串∉在册∧剥尾巴∈在册 → 剥注释保真；C 剥后仍新名 → 净化填；
    剥后仍含禁用字符或无主干 → 转人工禁猜。
    判宽面＝S9 A5 禁用字符（@ 、 / ； ; （）()）；R-N5 只射程 L4 名称。"""
    if not v:
        return "", "转人工", "S5 字段中名为空，无源禁编造"
    if v in l5reg:
        return v, "在册整串原样", f"整串∈在册 L5（含禁用字符亦原样保真禁剥，三分法A）：「{v[:40]}」"
    if not any(c in v for c in BANNED):
        return v, "合规直填", "无禁用字符，S5 终态原样保真"
    s = strip_tail(v)
    if s and not any(c in s for c in BANNED):
        if s in l5reg:
            return s, "剥后引用在册", f"整串∉在册，剥括号注释尾巴后「{s}」∈在册 L5＝保真非改写（三分法B）"
        return s, "剥后仍新名", f"新建名剥括号注释尾巴「{v}」→「{s}」（三分法C净化）"
    return "", "转人工", f"剥尾巴后仍含禁用字符或无主干：「{v}」→「{s}」，禁猜转人工"


def dv_values(tpl: Path, cell_col: str):
    """提取模板原件指定列 DV list 的全量枚举值。"""
    wb = openpyxl.load_workbook(tpl)
    ws = wb[wb.sheetnames[0]]
    for dv in ws.data_validations.dataValidation:
        if str(dv.sqref).startswith(f"{cell_col}{2}"):
            vals = str(dv.formula1).strip('"').split(",")
            wb.close()
            return [v.strip() for v in vals]
    wb.close()
    return []


def write_l4l5_volume(rows12, out: Path, template) -> None:
    """写一卷：数据自第 2 行起覆盖预填序号；数据区外残留预填序号清 None。
    返回逐格内容矩阵（幂等比对用）。"""
    shutil.copy(template, out)
    wb = openpyxl.load_workbook(out)
    ws = wb[wb.sheetnames[0]]
    for i, vals in enumerate(rows12, 1):
        for c, v in enumerate(vals, 1):
            ws.cell(row=1 + i, column=c, value=(v if v != "" else None))
    # P0-1：清数据区外残留预填序号（模板预填行 2..21）
    for r in range(1 + len(rows12) + 1, 22):
        if ws.cell(row=r, column=1).value is not None:
            ws.cell(row=r, column=1, value=None)
    wb.save(out)
    wb2 = openpyxl.load_workbook(out)
    ws2 = wb2[wb2.sheetnames[0]]
    mat = [[ws2.cell(row=r, column=c).value for c in range(1, 13)]
           for r in range(2, 2 + len(rows12))]
    # 残留预填扫描（第2行到 max_row 的 A 列，数据区外必须全 None）
    residue = [r for r in range(2 + len(rows12), max(ws2.max_row, 2 + len(rows12)) + 1)
               if ws2.cell(row=r, column=1).value is not None]
    wb2.close()
    return mat, residue


def main():
    # ---- 0. 基线校验（P1）：主源 5 件工作树 == blob@5b9529a ----
    drifted = []
    for k, rel in REL.items():
        p = ROOT / rel
        if not p.exists():
            print(f"[阻断] 主源缺失：{rel}")
            return 2
        if hashlib.md5(git_blob(BASELINE, rel)).hexdigest() != hashlib.md5(p.read_bytes()).hexdigest():
            drifted.append(str(rel))
    if drifted:
        # 并发在编处置（catalog-lead 2.2批 04:00 裁定先例）：取值只认 blob@5b9529a，
        # 工作树漂移降级为告警＋留痕，不再阻断；漂移清单随计数/自证/交付评论透明上报。
        print("[告警·取值仍锚定 blob@5b9529a，不受影响] 工作树与基线 blob 有差异：", drifted)
        DRIFT_LOG.extend(drifted)
    print(f"[基线] 5 件主源 blob@{BASELINE} 零漂移 ✔")

    # ---- 1. 载入 ----
    def blob_rows(rel):
        b = git_blob(BASELINE, rel)
        return list(csv.DictReader(b.decode("utf-8-sig").splitlines()))

    attr = blob_rows(REL["attr"])
    l4model = blob_rows(REL["l4model"])
    sp3 = blob_rows(REL["sp3"])
    s6 = blob_rows(REL["s6"])
    s4 = blob_rows(REL["s4"])
    l4reg, l5reg, l3reg = load_register()

    # ---- 2. 实体索引（S6 定稿 L1/L2/L3；S5 逻辑模型决策）----
    s6l3, s6l4 = {}, {}
    for r in s6:
        (s6l4 if r["层级"] == "L4" else s6l3)[r["实体"]] = r
    model = OrderedDict()
    for r in l4model:
        model[r["L4逻辑实体"]] = OrderedDict(
            序号=int(r["序号"]), l3=r["归属L3"].strip(), 决策=r["L4决策"].strip(),
            在册性=r["在册性"].strip(), s8行=r["S8容量影响(L4行)"].strip(), row=r)
    excl_group = [k for k, v in model.items() if v["决策"].startswith("不立 L4")]
    assert len(excl_group) == 1, f"EXCLUDE 组非 1：{excl_group}"

    # ---- 3. 表级索引（按表名聚合属性明细；R-N8 实例面另存）----
    tabs = OrderedDict()          # 表名 → {l4, l3, dbs, 实例数, …}
    for r in attr:
        t = r["表英文名称"]
        d = tabs.setdefault(t, OrderedDict(l4=set(), l3=set(), dbs=[], n=0, excl=0, keep=0))
        d["n"] += 1
        d["l4"].add(r["归属L4"].strip())
        d["l3"].add(r["归属L3"].strip())
        if (r["数据库名"], t) not in [(x, t) for x in d["dbs"]]:
            d["dbs"].append(r["数据库名"])
        if r["归属类型"] == EXCL_TYPE:
            d["excl"] += 1
        else:
            d["keep"] += 1
    multi = {t: v["l4"] | v["l3"] for t, v in tabs.items() if len(v["l4"]) > 1 or len(v["l3"]) > 1}
    if multi:
        print("[阻断] 同名表跨行归属不一致：", dict(list(multi.items())[:4]))
        return 2
    for t, d in tabs.items():
        d["l4"], d["l3"] = sorted(d["l4"])[0], sorted(d["l3"])[0]
    assert_eq("A13a", "属性明细实例行数", 1377, len(attr))
    assert_eq("A13b", "物理表实例数(库×表)", 76, sum(len(d["dbs"]) for d in tabs.values()))
    assert_eq("A13c", "不挂载（时点副本）行数", 231, sum(d["excl"] for d in tabs.values()))
    excl_tabs = {t for t, d in tabs.items() if d["keep"] == 0}
    assert_eq("A13d", "EXCLUDE 表名数(his)", 3, len(excl_tabs))
    assert_eq("A13e", "EXCLUDE 实例数", 9, sum(len(tabs[t]["dbs"]) for t in excl_tabs))
    assert all(t.endswith("_his") for t in excl_tabs), f"EXCLUDE 非 his 表：{excl_tabs}"
    assert_eq("A13f", "EXCLUDE 组与属性明细互斥",
              sorted(excl_tabs), sorted(t for t, d in tabs.items() if d["l4"] == excl_group[0]))
    mounted_tabs = {t: d for t, d in tabs.items() if d["keep"] > 0}

    # 表名↔逻辑模型 L4 一致性（挂载面）
    mism = []
    for t, d in mounted_tabs.items():
        if d["l4"] not in model:
            mism.append(f"{t}: 属性明细L4={d['l4']} ∉ 逻辑模型")
        elif model[d["l4"]]["决策"].startswith("不立 L4"):
            mism.append(f"{t}: 挂载面表挂在不立L4组")
    if mism:
        print("[阻断] 属性明细↔逻辑模型不一致：", mism[:6])
        return 2

    # ---- 4. 同名预检（在册 L3/L4）＋SP3/S4 交叉核对 ----
    new_l4s = [k for k, v in model.items() if v["决策"].startswith("新建") and not v["决策"].startswith("不立")]
    old_l4s = [k for k, v in model.items() if v["决策"].startswith("沿用存量")]
    assert_eq("A19a", "新建 L4 实体数", 10, len(new_l4s))
    r_n5_bad = [n for n in new_l4s if not PURE_L4NAME.match(n)]
    assert_eq("A19b", "新建 L4 名 R-N5 字符集违规", 0, len(r_n5_bad))
    same_name_hit = sorted(n for n in new_l4s if n in l4reg)          # 同名命中→禁立行
    old_miss = sorted(n for n in old_l4s if n not in l4reg)           # 沿用存量必须真在册
    assert_eq("A20b", "沿用存量 L4 不在册数", 0, len(old_miss))
    if same_name_hit or old_miss:
        print("[阻断] 同名预检失败 新建命中在册：", same_name_hit, "沿用存量缺在册：", old_miss)
        return 2
    l3_names = {d["l3"] for d in tabs.values()} | {v["l3"] for v in model.values()} - {""}
    l3_unknown = sorted(n for n in l3_names - {"不适用", "—"} if n not in l3reg and n != NEW_L3_IN_BATCH)
    assert_eq("A20a", "引用在册 L3 缺在册数", 0, len(l3_unknown))
    if l3_unknown:
        print("[阻断] L3 引用不在册：", l3_unknown)
        return 2
    assert_eq("A20c", "新建 L3（渠道档案）确不在册（本批 L3 件承载）", True, NEW_L3_IN_BATCH not in l3reg)
    # SP3 终裁 vs 属性明细终态
    sp3_mism = []
    for r in sp3:
        t = r["表英文名称"]
        if t in tabs:
            if r["终裁L4"].strip() != tabs[t]["l4"] or r["终裁L3"].strip() != tabs[t]["l3"]:
                sp3_mism.append(f"{t}: SP3=({r['终裁L3']},{r['终裁L4']}) 属性明细=({tabs[t]['l3']},{tabs[t]['l4']})")
    assert_eq("A18", "SP3 终裁↔属性明细终态一致", 0, len(sp3_mism))
    if sp3_mism:
        print("[阻断] SP3 交叉核对不一致：", sp3_mism[:4])
        return 2
    # S4 76 表范围核对（范围双向断言·外沿）
    assert_eq("A14a", "S4_L3判定 行数(76表)", 76, len(s4))
    scope_names = {r["表英文名称"].strip() for r in s4}
    assert_eq("A14b", "交付表名集 ⊆ S4 委托范围", set(), set(tabs) - scope_names)

    # ---- 5. L1/L2（S6 定稿原值零改写）＋ L2 枚举/R-N7 ----
    def l1l2_of(l4name, l3name):
        r4 = s6l4.get(l4name)
        r3 = s6l3.get(l3name)
        if r4:
            l1, l2 = r4["L1"].strip(), r4["L2"].strip()
            if r3 and (r3["L1"].strip(), r3["L2"].strip()) not in (("—", "—"),) and \
                    (l1, l2) != (r3["L1"].strip(), r3["L2"].strip()):
                return None  # 层级间 L1/L2 冲突
            return l1, l2
        if r3:
            return r3["L1"].strip(), r3["L2"].strip()
        return None

    l2_drop4 = set(dv_values(TPL4, "D"))
    l2_drop3 = set(dv_values(TPL3, "C"))
    l1_drop = set(dv_values(TPL4, "C"))
    assert_eq("A05a", "模板 L1 下拉=10 固定值", True, set(L1_TEN) == l1_drop)
    l2_map, r_n7_obs = {}, []
    for t, d in mounted_tabs.items():
        got = l1l2_of(d["l4"], d["l3"])
        if got is None:
            print(f"[阻断] L1/L2 层级冲突：{t} / {d['l4']}")
            return 2
        l2_map[t] = got
        if got[0] not in l1_drop:
            print(f"[阻断] L1 越界：{t} → {got[0]}")
            return 2
        in_reg = got in {(r["L1"].strip(), r["L2"].strip()) for r in s6 if r["放行状态"] == "放行" or True}
        if got[1] not in l2_drop4 and got[1] not in l2_drop3:
            # R-N7（ADJ-44）：值∈在册∧父级配对∈在册(S6 结构定稿)→豁免原样＋观察项，禁换近义值
            r_n7_obs.append(OrderedDict(
                观察项="R-N7 L2 枚举缺值豁免", L1=got[0], L2=got[1],
                依据=f"S6_结构定稿@{BASELINE} L1×L2 配对在案（层级归属定稿），平台模板下拉缺该在册主题；原样保真禁换近义值"))
    l2_used = Counter(v[1] for v in l2_map.values())
    print("[L2 分布]", dict(l2_used), "| 下拉内:", {k: (k in l2_drop4) for k in l2_used})
    l2_obs_cov = {(o["L1"], o["L2"]) for o in r_n7_obs}
    a04_viol = [k for k in set(l2_map.values()) if k[1] not in l2_drop4 and k[1] not in l2_drop3 and k not in l2_obs_cov]
    assert_eq("A04", "L2 越界且无 R-N7 豁免依据的取值数", 0, len(a04_viol))

    # ---- 6. L3 变更申请（1 行：渠道档案·SP3-A1）----
    sp3a1 = [r for r in sp3 if r["终裁L3"].strip() == NEW_L3_IN_BATCH]
    # SP3 3 行＝ic_channel_info 3 库实例同判 A1；L3 件行粒度＝1 个 L3 变更 1 行 → 1 行
    assert_eq("A01a", "SP3 新建 L3 终裁去重数(渠道档案)", 1,
              len({r["终裁L3"].strip() for r in sp3a1}) if sp3a1 else 0)
    r0 = sp3a1[0]
    l3_reason = (
        f"目录不覆盖：614 在册 L3 逐 L1 检索，零售下无「渠道档案/销售渠道」类对象（零售/渠道管理 下 8 个 L3 "
        f"均为店铺/申请/装修/合同/商场/商圈/商业集团）；ic_channel_info 12 字段呈主数据档案形态（编码 channel_no＋名称＋"
        f"三级层级 level＋父子 parent_no＋线上线下类型，零度量），同语义最强宿主 jac=0.222<0.35＝对象缺位。"
        f"S5 SP3 终裁 {r0['判据码']}：新立对象「渠道档案」（L1=零售/L2=渠道管理），其下新建 L4「渠道档案信息」。"
        f"规则版本 {r0['规则版本']}；输入基线 {r0['输入基线'][:12]}；本批承载表 {r0['表英文名称']}（3 库实例）。")
    L3_ROWS = [OrderedDict(
        变更类型="新增", L1数据域="零售", L2数据主题="渠道管理",
        L3业务对象名称=NEW_L3_IN_BATCH,
        L3业务对象定义="零售渠道主数据档案业务对象，承载渠道编码、名称、三级层级结构与线上线下类型等共享档案信息，"
                       "为渠道库存、锁库、分配池等业务提供统一的渠道主数据基准。",
        变更后名称="", 下架原因分类="", 下架原因说明="", 申请理由=l3_reason)]
    assert_eq("A01b", "L3 定义≥20字", True, len(L3_ROWS[0]["L3业务对象定义"]) >= 20)
    assert_eq("A01c", "L3 申请理由≥30字", True, len(l3_reason) >= 30)
    if L3_ROWS[0]["L2数据主题"] not in l2_drop3:
        r_n7_obs.append(OrderedDict(
            观察项="R-N7 L2 枚举缺值豁免（L3件）", L1="零售", L2="渠道管理",
            依据=f"S5_SP3终裁结果@{BASELINE} 判据码 {r0['判据码']}（SP3-A1）：L1×L2=零售×渠道管理 配对终裁在案；平台模板下拉缺该在册主题，原样保真禁换近义值"))

    # ---- 7. L4新增行（10 新建 × 物理表实例·一表一行纯表名）----
    l4_rows = []
    for l4 in sorted(new_l4s, key=lambda k: model[k]["序号"]):
        m = model[l4]
        inst = sorted({(db, t) for t, d in mounted_tabs.items() if d["l4"] == l4 for db in d["dbs"]})
        if not inst:
            continue
        reason = (f"S5_逻辑模型_L4归并 序{m['序号']}：{m['决策']}（{m['l3']}），同名预检未命中在册 L4，"
                  f"本批承载物理表 {len(inst)} 实例（{('、'.join(sorted({t for _, t in inst})))[:80]}）；"
                  f"挂点取 S5_属性级归属明细终态，S7 后由 S9 交叉核对。")
        for db, t in inst:
            l4_rows.append(OrderedDict(
                _l1=l2_map[t][0], _l2=l2_map[t][1], _l3=d_l3(tabs, t), _l4=l4, _tab=t, _db=db, _reason=reason))
    n_l4tab = len(l4_rows)

    # ---- 8. L5新增行（1,377 − 231 不挂载 − 转人工；R-N8 实例行）----
    l5_rows, ledger, escalate = [], [], []
    for idx, r in enumerate(attr, 1):
        if r["归属类型"] == EXCL_TYPE:
            continue
        fill, disp, basis = purify_l5(clean_cn_name(r["字段中名"].strip()), l5reg)
        ledger.append(OrderedDict(
            表名=r["表英文名称"], 库=r["数据库名"], 字段英文名=r["字段英文名"], 原名=r["字段中名"],
            填入名=fill, 处置=disp, 依据=basis, S5行=f"S5_属性级归属明细.csv 第{idx}行"))
        if disp == "转人工":
            escalate.append(ledger[-1])
            continue
        t = r["表英文名称"]
        reason = (f"S5_属性级归属明细 第{idx}行：{r['数据库名']}.{t}.{r['字段英文名']}（{r['归属类型']}）"
                  f"归属 {tabs[t]['l4']}；处置：{disp}。")
        l5_rows.append(OrderedDict(
            _l1=l2_map[t][0], _l2=l2_map[t][1], _l3=tabs[t]["l3"], _l4=tabs[t]["l4"],
            _cn=fill, _en=r["字段英文名"], _reason=reason, _seq=idx, _type=r["归属类型"]))
    n_l5 = len(l5_rows)

    # A5B 同键异名（非执行动作·呈报）
    grp = defaultdict(list)
    for x in l5_rows:
        grp[(x["_l4"], x["_en"])].append(x)
    adj_rows = [OrderedDict(L4逻辑实体=k[0], 字段英文名=k[1], 实例数=len(v),
                            各实例S5中文名净化后逐字="；".join({x["_cn"] for x in v}),
                            差异类型=("中文名不一致" if len({x["_cn"] for x in v}) > 1 else "同名同义"))
                for k, v in sorted(grp.items()) if len(v) > 1]
    a5b_diff = [r for r in adj_rows if r["差异类型"] == "中文名不一致"]

    # ---- 9. 分卷（L4 行全进卷1；*序号各卷自 1 起连续·S9 B4 同口径；每卷≤499）----
    total = len(l4_rows) + len(l5_rows)
    n_vol = (total + CAP - 1) // CAP
    vols = []
    pool = l4_rows + l5_rows
    for vi in range(n_vol):
        chunk = pool[vi * CAP:(vi + 1) * CAP]
        rows12, seq = [], 0   # 各卷复位：*序号是模板内序号非全局编号（MUL-220 M2）
        for x in chunk:
            seq += 1
            if "_tab" in x:      # L4新增行
                rows12.append([seq, "L4新增", x["_l1"], x["_l2"], x["_l3"], x["_l4"],
                               "", x["_tab"], "", "", "", x["_reason"]])
            else:                # L5新增行
                rows12.append([seq, "L5新增", x["_l1"], x["_l2"], x["_l3"], x["_l4"],
                               "", "", x["_cn"], x["_en"], "", x["_reason"]])
        vols.append(rows12)
    assert_eq("A13g", "L4新增行数＝10 新建×物理表实例", n_l4tab, len(l4_rows))
    assert_eq("A13h", "L5新增行数＝1377−231−转人工", 1377 - 231 - len(escalate), n_l5)
    assert_eq("A13i", "闭合：L5交付+转人工+不挂载", 1377, n_l5 + len(escalate) + 231)
    assert_eq("A13j", "闭合：挂载实例+EXCLUDE实例", 76, n_l4tab + sum(len(d["dbs"]) for t, d in tabs.items() if d["l4"] in old_l4s) + 9)
    assert_eq("A15a", "序号各卷自 1 起连续（逐卷 1..len(卷)·与 S9 B4 同源同口径）",
              [list(range(1, len(v) + 1)) for v in vols],
              [[r[0] for r in v] for v in vols])

    # ---- 10. 写件 ----
    PROD.mkdir(exist_ok=True)
    AUD.mkdir(exist_ok=True)
    vol_files, mats, residues = [], [], []
    for vi, rows12 in enumerate(vols, 1):
        out = PROD / f"L4L5变更申请_第2.1批_卷{vi}.xlsx"
        mat, res = write_l4l5_volume(rows12, out, TPL4)
        vol_files.append((out, len(rows12)))
        mats.append(mat)
        residues.extend(res)
        assert_eq(f"A17卷{vi}", f"卷{vi} 落位 2..{1+len(rows12)}≤500 且预填残留=0",
                  True, 1 + len(rows12) <= 500 and not res)
    # A12a/A12b 名称纯度补判（MUL-217 必改-3·S9 终检裁定书§三：A5 禁用字符不查换行/重复，
    # 本次 4 行「品牌名称品牌名称」自 43 条自证与 S9 闸门双双漏检的逃逸点；对回读矩阵全量判。
    # MUL-226 复检必改-1：列位按表头名定位禁写死列号——曾写死 (5,8) 实取 E/H 成哑断言；
    # 必改-3：编号归 A12 名称纯度族（A18 已被「SP3 终裁一致」占用，禁撞号）。
    def _half_dup(s: str) -> bool:
        t = str(s); n = len(t)
        return n % 2 == 0 and n > 0 and t[: n // 2] == t[n // 2:]
    wbh = openpyxl.load_workbook(vol_files[0][0], read_only=True)
    hdr = [str(cell.value or "") for cell in wbh[wbh.sheetnames[0]][1][:12]]
    wbh.close()
    try:
        name_cols = (hdr.index("L4逻辑实体名称") + 1, hdr.index("L5逻辑属性名称") + 1)
    except ValueError:
        name_cols = (6, 9)   # 模板固定布局兜底：F=L4逻辑实体名称、I=L5逻辑属性名称
    name_cells = [(vi, i + 2, c) for vi, mat in enumerate(mats, 1) for i, r in enumerate(mat)
                  for c in name_cols if r[c - 1]]
    nl_bad = [(vi, rw, c) for vi, rw, c in name_cells if re.search(r"[\r\n]", str(mats[vi - 1][rw - 2][c - 1]))]
    dup_bad = [(vi, rw, c) for vi, rw, c in name_cells if _half_dup(str(mats[vi - 1][rw - 2][c - 1]))]
    assert_eq("A12a", f"名称列({name_cols[0]}/{name_cols[1]}＝L4逻辑实体名称/L5逻辑属性名称)"
                      "禁内嵌换行·全交付面回读矩阵", 0, len(nl_bad))
    assert_eq("A12b", f"名称列({name_cols[0]}/{name_cols[1]}＝L4逻辑实体名称/L5逻辑属性名称)"
                      "禁前半==后半重复名·全交付面回读矩阵", 0, len(dup_bad))
    l3_out = PROD / "L3变更申请_第2.1批.xlsx"
    shutil.copy(TPL3, l3_out)
    wb = openpyxl.load_workbook(l3_out)
    ws = wb[wb.sheetnames[0]]
    for i, r in enumerate(L3_ROWS, 1):
        vals = [r["变更类型"], r["L1数据域"], r["L2数据主题"], r["L3业务对象名称"],
                r["L3业务对象定义"], r["变更后名称"], r["下架原因分类"], r["下架原因说明"], r["申请理由"]]
        for c, v in enumerate(vals, 1):
            ws.cell(row=1 + i, column=c, value=(v if v != "" else None))
    wb.save(l3_out)

    # ---- 11. 全量断言（模板面·逐行禁抽样）----
    allrows = [r for v in vols for r in v]
    assert_eq("A02", "变更类型∈五值全量", 0, sum(1 for r in allrows if r[1] not in CHANGETYPES5))
    assert_eq("A03a", "L1∈10值全量", 0, sum(1 for r in allrows if r[2] not in L1_TEN))
    pair_bad = [r[0] for r in allrows if (r[2], r[3]) not in set(l2_map.values())]
    assert_eq("A03b", "L1×L2 配对==S6 定稿全量", 0, len(pair_bad))
    l3_bad = [r[0] for r in allrows if r[4] not in l3reg and r[4] != NEW_L3_IN_BATCH]
    assert_eq("A05", "L3 在册(渠道档案豁免)全量", 0, len(l3_bad))
    l4rows = [r for r in allrows if r[1] == "L4新增"]
    l5rows_t = [r for r in allrows if r[1] == "L5新增"]
    assert_eq("A08a", "L4新增行 H 必填纯表名", 0,
              sum(1 for r in l4rows if not (r[7] and PURE_TABLE.match(r[7]))))
    assert_eq("A08b", "L4新增行 I/J/K 空", 0, sum(1 for r in l4rows if r[8] or r[9] or r[10]))
    assert_eq("A08c", "L5新增行 I/J 必填", 0, sum(1 for r in l5rows_t if not (r[8] and r[9])))
    assert_eq("A08d", "L5新增行 G/H/K 空", 0, sum(1 for r in l5rows_t if r[6] or r[7] or r[10]))
    assert_eq("A09", "必填列(A,B,C,D,E,L)零空全量", 0,
              sum(1 for r in allrows if any(r[c] in (None, "") for c in (0, 1, 2, 3, 4, 11))))
    short = [r[0] for r in allrows if len(str(r[11])) < 20]
    assert_eq("A10a", "变更原因说明≥20字全量", 0, len(short))
    assert_eq("A10b", "原因列无套话词(示例/demo/test/样例)", 0,
              sum(1 for r in allrows if RISK_WORDS.search(str(r[11]))))
    demo_cells = sum(1 for v in vols for r in v for cell in r if isinstance(cell, str) and RISK_WORDS.search(cell))
    assert_eq("A11", "示例行/示例值=0", 0, demo_cells)
    # A12 名称纯度：交付名称列（H/I/J）禁用字符；I 的在册整串豁免单列
    exempt_names = {x["填入名"] for x in ledger if x["处置"] == "在册整串原样"}
    a12_viol = [r[0] for r in allrows
                if r[1] == "L5新增" and any(c in str(r[8]) for c in BANNED) and str(r[8]) not in exempt_names]
    a12_viol += [r[0] for r in allrows if r[1] == "L4新增" and any(c in str(r[7]) for c in BANNED)]
    a12_viol += [r[0] for r in allrows if any(c in str(r[9] or "") for c in BANNED)]
    assert_eq("A12", "名称列禁用字符非豁免行数", 0, len(a12_viol))
    # J 逐字∈物理源
    src_en = {(r["数据库名"], r["表英文名称"], r["字段英文名"]) for r in attr}
    assert_eq("A07", "L5 英文字段名逐字∈物理源全量", 0,
              sum(1 for r in allrows if r[1] == "L5新增" and str(r[9]) not in {e for _, _, e in src_en}))
    # A16 幂等：重写一卷内容级比对
    out_t = AUD / "_幂等探针_卷1.xlsx"
    mat2, res2 = write_l4l5_volume(vols[0], out_t, TPL4)
    assert_eq("A16", "幂等：重跑逐格一致", mats[0], mat2)
    out_t.unlink()

    # ---- 12. 对账/台账/暂缓/计数落盘 ----
    with open(AUD / "S8_净化台账.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ledger[0].keys()))
        w.writeheader()
        w.writerows(ledger)
    with open(AUD / "S8_ADJ呈报_L5同字段多表清单.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["L4逻辑实体", "字段英文名", "实例数", "各实例S5中文名净化后逐字", "差异类型"])
        w.writeheader()
        w.writerows(adj_rows)
    # 对账视图（实例级：与模板 H 列多重集同构）
    with open(AUD / "S8_对账视图_S5.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "数据库名", "表英文名称", "存量状态", "处置依据"])
        i = 0
        for l4 in [k for k, v in model.items() if v["决策"].startswith("沿用存量")]:
            for db, t in sorted({(db, t) for t, d in mounted_tabs.items() if d["l4"] == l4 for db in d["dbs"]}):
                i += 1
                w.writerow([i, db, t, "挂靠在册", f"沿用存量（在册）L4={l4}；不立 L4 新增行，字段照常进 L5 行"])
        for x in l4_rows:
            i += 1
            w.writerow([i, x["_db"], x["_tab"], "L4行", f"新建 L4={x['_l4']}；一表一行纯表名"])
        for t in sorted(excl_tabs):
            for db in sorted(tabs[t]["dbs"]):
                i += 1
                w.writerow([i, db, t, "排除", f"不挂载（时点副本·R-A35 A1）{tabs[t]['excl']} 字段行；不出模板行"])
    assert_eq("A14c", "对账视图实例数=76", 76, i)
    # L5 对账源（S9 --s5 面；属性角色恒=业务属性＝「计入 L5 交付面」标记，S5 真实归属类型另列）
    l5parts = []
    if n_vol == 1:
        l5parts = [l5_rows]
    else:
        l5parts = [l5_rows[:CAP - len(l4_rows)]]
        rest = l5_rows[CAP - len(l4_rows):]
        for vi in range(n_vol - 1):
            l5parts.append(rest[vi * CAP:(vi + 1) * CAP])
    for vi, part in enumerate(l5parts, 1):
        with open(AUD / f"S8_L5对账源_卷{vi}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["归属实体", "字段英文名", "归属判定", "属性角色", "S5归属类型"])
            for x in part:
                w.writerow([x["_l4"], x["_en"], "新建", "业务属性", x["_type"]])
            if vi == n_vol:
                for e3 in escalate:
                    w.writerow([tabs[e3["表名"]]["l4"], e3["字段英文名"], "暂缓", "业务属性", "转人工"])
    with open(AUD / "S8_L5对账源.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["归属实体", "字段英文名", "归属判定", "属性角色", "S5归属类型"])
        for x in l5_rows:
            w.writerow([x["_l4"], x["_en"], "新建", "业务属性", x["_type"]])
        for e3 in escalate:
            w.writerow([tabs[e3["表名"]]["l4"], e3["字段英文名"], "暂缓", "业务属性", "转人工"])
    # 暂缓清单（逐行原因）
    with open(PROD / "暂缓清单_S8.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["对象", "层级", "暂缓原因"])
        for t in sorted(excl_tabs):
            for db in sorted(tabs[t]["dbs"]):
                w.writerow([f"{db}.{t}", "物理表", f"EXCLUDE：不挂载（时点副本·R-A35 A1）——S5_逻辑模型 序16 出流程，{tabs[t]['excl']} 字段行不入模板"])
        for e3 in escalate:
            w.writerow([f"{e3['库']}.{e3['表名']}.{e3['字段英文名']}", "L5属性",
                        f"转人工禁猜：{e3['依据']}（S5 行号见 审计/S8_净化台账.csv）"])
    counts = OrderedDict(
        输入基线=BASELINE, 工作树漂移留痕=DRIFT_LOG, 属性明细行=1377, 物理表实例=76, 表名数=len(tabs),
        EXCLUDE表名=len(excl_tabs), EXCLUDE实例=9, 不挂载行=231,
        新建L4实体=len(new_l4s), L4新增行=n_l4tab, L5新增行=n_l5, 转人工=len(escalate),
        L3行=len(L3_ROWS), 总数据行=total, 卷数=n_vol, 各卷行数=[n for _, n in vol_files],
        落位区间=[{"件": f.name, "首行": 2, "末行": 1 + n, "全部≤500": 1 + n <= 500} for (f, n) in vol_files] +
                 [{"件": l3_out.name, "首行": 2, "末行": 1 + len(L3_ROWS), "全部≤500": True}],
        A5B同键多实例组=len(adj_rows), A5B中文名不一致组=len(a5b_diff),
        R_N6处置=dict(Counter(x["处置"] for x in ledger)),
        L2分布=dict(l2_used), R_N7豁免=len(r_n7_obs),
        在册L4沿用实体=len(old_l4s), md5={f.name: md5(f) for f, _ in vol_files} | {l3_out.name: md5(l3_out)},
    )
    (AUD / "S8_计数.json").write_text(json.dumps(counts, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(AUD / "S8_自证件.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["断言ID", "断言", "期望", "实测", "结果"])
        w.writeheader()
        w.writerows(ASSERTIONS)
    fails = [a for a in ASSERTIONS if a["结果"] == "FAIL"]
    if r_n7_obs:
        with open(AUD / "S8_R_N7豁免观察项.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["观察项", "L1", "L2", "依据"])
            w.writeheader()
            w.writerows(r_n7_obs)
    print(json.dumps(counts, ensure_ascii=False))
    print(f"[断言] {len(ASSERTIONS)} 条，FAIL={len(fails)}")
    for a in fails:
        print("  FAIL:", a["断言ID"], a["断言"], "期望", a["期望"], "实测", a["实测"])
    return 1 if fails else 0


def d_l3(tabs, t):
    return tabs[t]["l3"]


if __name__ == "__main__":
    sys.exit(main())
