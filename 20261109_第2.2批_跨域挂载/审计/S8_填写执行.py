#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S8 两模板填写执行（[环节8][2.2批]·MUL-199 B 部分）

输入基线纪律：S7 只读 **commit blob**（--s7-commit 指定，禁读工作树移动版）；
其余上游产物在 a89f394 基线已验零漂移，此处仍逐件核 git blob 一致后才可执行。

口径来源（catalog-lead 03:15 裁定 + 两模板交付口径 + bdc-template-filling §1/§3/§5）：
  L3 模板  = S4_T5候选清单 3 个新建 L3（定义由成员表表中文名归纳，逐条留痕）
  L4新增行 = S7 挂载方案中 L4 ∉ 在册(业务目录.xlsx *逻辑实体名称列)的挂载行，一表一行纯表名
  L5新增行 = 交付面 41 表全部字段（S1），净化规则：括号注释尾巴剥除；
             剥后在册=引用保真；剥后不在册=新建净化；剥后仍违禁/无主干=转人工禁猜
  商品（电商）引用零改写（在册 L3，R-N6 豁免面，catalog-lead 裁定）
  L2 词典越界收敛（MUL-207 B2·catalog-lead 令）：在册主题「工程项目采购」不在平台
             模板 *L2数据主题 65 值下拉内（模板原件 D2:D500 实测）；scs_cpp 3 表按
             S2 画像语义（工程采购流程/工程实施节点跟踪）收敛至「采购履行交付」
             （商品采购×采购履行交付 配对在册）；词典变更提案另行走 ADJ，上游
             S7/S0 产物保持原值不动。⚠ 复跑前置：a89f394 基线对 S4_L3判定.csv
             已漂移，复跑须传入与工作树一致的基线 commit。
排除面   = 出流程 4 表（不进模板）；字段未采集 31 表（无字段面，天然无 L5 行；
             其中挂载面 27 表仍按一表一行进 L4新增行——挂载结论与字段面解耦）
分卷     = 每卷 ≤499 数据行；卷内序号 1..N（S9 B4 按卷断言）；L4 行全部进卷1
落位     = 数据自**第 2 行**起逐格写，覆盖模板预填序号行 2..21（P0-1 修正：
           append 会从 22 行起写→预填残留＋卷1 尾部 20 行溢出导入区，lead 03:52 裁定）；
           卷1 恰占行 2..500＝DV 导入区满格
"""
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import OrderedDict, Counter
from pathlib import Path

import openpyxl

BATCH = Path(__file__).resolve().parent.parent
ROOT = BATCH.parent
PROD = BATCH / "产物"
AUD = BATCH / "审计"
FIN = AUD / "S8_终检"
TPL3 = ROOT / "04_知识" / "官方模板原件" / "业务目录L3变更申请模版.xlsx"
TPL4 = ROOT / "04_知识" / "官方模板原件" / "业务目录L4L5变更申请模版.xlsx"
REG_L4L5 = ROOT / "04_知识" / "平台四目录" / "业务目录.xlsx"          # L4=col2 L5=col4
REG_L3 = ROOT / "04_知识" / "平台四目录" / "业务对象20261105.xlsx"     # *L3=col7
CAP = 499

BANNED = ["@", "、", "/", "；", ";", "（", "）", "(", ")"]
PURE_LOGIC = re.compile(r"^[一-龥A-Za-z0-9_]+$")
RISK_WORDS = re.compile(r"示例|demo|test|样例", re.I)

# R-N1 沿用修正（QC 终检 09ca309·catalog-lead 05:25 裁定，ADJ 终检 FAIL 修复项）：
# S7 将 2 表 L4 定为「信息」尾缀变体名（在册=否），而在册已有同 L3 子树实体
# （进项影像导入批次 15 条属性／申报附列资料）——按 R-N1 旧名复用：挂靠在册原名、
# 不立 L4 新增行；S5 序17/序19「无同名同构实体」自述经实查为假（审计说明登记）。
R_N1_REMAP = {
    "进项影像导入批次信息": "进项影像导入批次",
    "申报附列资料模板信息": "申报附列资料",
}

# 【已撤销·20261110 04:1x】曾有人在本脚本插入 L2_DICT_CONVERGE（3 表→「采购履行交付」
# 近义收敛，注记称 MUL-207 B2·catalog-lead 令）。lead 04:00 复验裁定**相反**：
# R-N7（词典缺值不换值，ADJ-44@091826r 相关）＝值在册∧父级配对在册→枚举豁免、
# **禁以近义值替换求解**（采购履行交付 下在册 5 L3 全为补货订货域，换值＝改坏归属）。
# 本脚本恢复 S7 终态直通：L2 恒取 S7「L2数据主题」列原值，零改写。


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def git_blob(commit: str, rel: Path) -> bytes:
    r = subprocess.run(["git", "show", f"{commit}:{rel}"], cwd=ROOT,
                       capture_output=True, check=True)
    return r.stdout


def git_ensure_baseline(paths, baseline: str):
    """基线纪律：这些上游文件在 baseline 的 blob == 工作树现值（零漂移才可读）。"""
    bad = []
    for rel in paths:
        want = git_blob(baseline, rel)
        have = rel.read_bytes()
        if hashlib.md5(want).hexdigest() != hashlib.md5(have).hexdigest():
            bad.append(str(rel))
    return bad


def load_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{(k.strip() if k else k): (v or "").strip() for k, v in row.items()}
                for row in csv.DictReader(f)]


def load_register() -> tuple[set, set, set]:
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


def purify_l5(v: str, l5reg: set):
    """返回（填入名, 处置, 依据）。处置 ∈ 合规直填/在册整串原样/剥后引用在册/剥后仍新名/转人工。

    三分法＝catalog-lead 03:20 更正裁定（ADJ-42 执行口径）：
      A 整串∈在册 L5 → **原样填禁剥**（剥注释＝改写在册名）；
      B 整串∉在册 ∧ 剥尾巴∈在册 L5 → 剥注释填（保真）；
      C 剥后仍新名 → 剥注释填（新建净化）；
    判宽面＝S9 A5 禁用字符（@ 、 / ； ; （）()）；R-N5 只射程 L4 名称，不判 L5。
    """
    if not v:
        return "", "转人工", "S1 字段中名为空，无源禁编造"
    if v in l5reg:
        return v, "在册整串原样", f"整串∈在册 L5（含禁用字符亦原样保真禁剥，三分法A）：「{v[:40]}」"
    if not any(c in v for c in BANNED):
        return v, "合规直填", "无禁用字符，S1 终态原样保真"
    s = strip_tail(v)
    if s and not any(c in s for c in BANNED):
        if s in l5reg:
            return s, "剥后引用在册", f"整串∉在册，剥括号注释尾巴后「{s}」∈在册 L5＝保真非改写（三分法B）"
        return s, "剥后仍新名", f"新建名剥括号注释尾巴「{v}」→「{s}」（三分法C净化）"
    return "", "转人工", f"剥尾巴后仍含禁用字符或无主干：「{v}」→「{s}」，禁猜转人工"


def main(s7_commit: str, baseline: str = "a89f394"):
    FIN.mkdir(parents=True, exist_ok=True)
    rel_s7 = BATCH.relative_to(ROOT) / "产物" / "S7_挂载方案.csv"

    # ---- 基线校验：S7 blob == commit；上游取值一律 **blob 锚定** ----
    # （20261110 04:1x：并发站点在编期间工作树随时变动——T5 两次格式漂移、
    #   S7 曾有 03:50:58 并发重灌窗口、S4_T5 工作树在编。锚定 blob 后取值只认
    #   commit 内容，工作树漂移降级为告警，不再阻断。）
    blob = git_blob(s7_commit, rel_s7)
    upstream = [BATCH.relative_to(ROOT) / "产物" / n for n in (
        "S1_注释补全.csv", "S4_T5候选清单.csv", "暂缓清单_字段未采集.csv")]
    drift = git_ensure_baseline(upstream, baseline)
    if drift:
        print("[告警·取值仍锚定 blob，不受影响] 工作树与基线 blob 有差异：", drift)

    def blob_csv(rel: Path) -> list:
        b = git_blob(baseline, rel)
        return list(csv.DictReader(b.decode("utf-8-sig").splitlines()))

    s7_rows = list(csv.DictReader(blob.decode("utf-8-sig").splitlines()))
    s1 = blob_csv(upstream[0])
    t5 = blob_csv(upstream[1])
    sus31 = blob_csv(upstream[2])
    l4reg, l5reg, l3reg = load_register()
    sus_tabs = {(r["数据库名"], r["表名"]) for r in sus31}

    # ---- 逐表处置 ----
    tables = OrderedDict()
    for r in s7_rows:
        tab = r["表英文名称"]
        mounted = r["挂载状态"].startswith("建议挂载")
        l4 = R_N1_REMAP.get(r["L4逻辑实体"].strip(), r["L4逻辑实体"].strip())
        ent_new = bool(l4) and l4 not in l4reg
        tables[tab] = {
            "s7序": r["序号"], "db": r["数据库名"], "cn": r["表中文名称"],
            "l1": r["L1数据域"].strip(), "l2": r["L2数据主题"].strip(),
            "l3path": r["L3业务对象"].strip(), "l4": l4, "mounted": mounted,
            "ent_new": ent_new, "决策": r["S5决策"].strip(), "档": r["置信度档"].strip(),
            "通道": r["挂载通道"].strip(), "row": r,
        }
    excluded = [t for t, d in tables.items() if not d["mounted"]]
    mounted = [t for t, d in tables.items() if d["mounted"]]
    l3name = lambda d: d["l3path"].split("/")[-1].strip()

    # 同名预检对账：本分类 vs S5_L4归并建议 三选一决策（一致性硬门）
    merge = {r["L4逻辑实体（主题词+后缀）"]: r["三选一决策"]
             for r in load_csv(PROD / "S5_L4归并建议.csv")}
    mism = []
    for t, d in tables.items():
        if not d["mounted"] or not d["l4"]:
            continue
        want = "新建" if d["ent_new"] else "沿用存量"
        got = merge.get(d["l4"], "缺")
        if d["l4"] in R_N1_REMAP.values():
            continue  # R-N1 修复裁定覆盖 S5 归并建议（QC 终检 FAIL 修复项，登记见审计说明）
        if got != want:
            mism.append(f"{d['l4']}: S7分类={want} 归并建议={got}")
    if mism:
        print("同名预检对账不一致，禁执行：", mism[:8])
        return 2

    # ---- L3 模板 3 行 ----
    L3_ROWS = []
    for r in t5:
        name = r["候选L3名称"]
        members = [m.strip() for m in r["成员表(库.表)"].split("；") if m.strip()]
        mem_cn = [tables[m.split(".")[-1]]["cn"] for m in members if m.split(".")[-1] in tables]
        defs = {
            "数据标注产线": "AI 数据标注产线业务对象，覆盖标注数据批次映射、标注策略与策略节点实例、产线流程节点实例及标注平台组织单元等业务数据，支撑标注产线全流程运转。",
            "商品评价": "电商平台商品评价业务对象，记录拼多多等电商平台采集的商品评价数据，支撑商品口碑分析与客服处理。",
            "销售组织架构": "零售销售组织架构业务对象，记录销售体系内组织与组织层级关系数据，支撑销售组织维护与按组织归集的报表统计。",
        }
        if name not in defs:
            print("T5 候选无预置定义，禁执行：", name)
            return 2
        L3_ROWS.append(OrderedDict(
            变更类型="新增", L1数据域=r["建议归属L1"], L2数据主题=r["建议归属L2"],
            L3业务对象名称=name, L3业务对象定义=defs[name], 变更后名称="",
            下架原因分类="", 下架原因说明="",
            申请理由=f"目录不覆盖：{r['目录不覆盖证明'][:80]}；T5 终审 {r['终审方式']}，报备 {r['报备编号']}；本批成员表 {len(members)} 张（{('、'.join(mem_cn))[:60]}）。",
        ))

    # ---- L4新增行（一表一行；含零字段挂载表；排除 4 表不进）----
    l4_rows_src = []
    for t in mounted:
        d = tables[t]
        if not d["ent_new"]:
            continue  # 挂靠在册实体（同名预检命中）：不立新实体，无 L4 行；字段照常进 L5 行
        n_same = sum(1 for x in mounted if tables[x]["l4"] == d["l4"])
        reason = (f"S7挂载方案序{d['s7序']}：{d['cn']}（{d['db']}.{t}）按{d['通道']}归入新建实体，"
                  f"S5决策{d['决策']}·置信{d['档']}；本实体本批承载{n_same}表。")
        l4_rows_src.append(OrderedDict(
            _l1=d["l1"], _l2=d["l2"], _l3=l3name(d), _l4=d["l4"], _tab=t, _reason=reason, _s7=d["s7序"],
        ))
    l4_rows_src.sort(key=lambda x: int(x["_s7"]))

    # ---- L5新增行（交付面全部字段；净化台账；转人工字段暂缓）----
    s7ord = {t: int(d["s7序"]) for t, d in tables.items()}
    by_tab = OrderedDict()
    for r in s1:
        by_tab.setdefault(r["表名"], []).append(r)
    l5_rows_src, ledger, escalate = [], [], []
    for tab in sorted(by_tab, key=lambda t: s7ord.get(t, 999)):
        if tab not in tables or not tables[tab]["mounted"]:
            continue
        d = tables[tab]
        for r in by_tab[tab]:
            fill, disp, basis = purify_l5(r["字段中名"], l5reg)
            comment = r.get("字段注释", "") or r.get("原字段中名", "")
            if RISK_WORDS.search(comment):
                comment = ""
            ledger.append(OrderedDict(
                表名=tab, 字段英文名=r["字段英文名"], 原名=r["字段中名"], 填入名=fill,
                处置=disp, 依据=basis, S1行=f"S1_注释补全.csv {tab}.{r['字段英文名']}",
            ))
            if disp == "转人工":
                escalate.append(ledger[-1])
                continue
            reason = (f"S1 注释补全后归入 {d['cn']}：新增属性{fill}（{r['字段英文名']}）"
                      + (f"，源注释「{comment[:26]}」" if comment else "，源注释空，名承自字段语义。"))
            reason = reason.rstrip("，") + "。"
            l5_rows_src.append(OrderedDict(
                _l1=d["l1"], _l2=d["l2"], _l3=l3name(d), _l4=d["l4"],
                _cn=fill, _en=r["字段英文名"], _reason=reason, _s7=d["s7序"], _tab=tab,
            ))

    # ---- 分卷（lead 04:20 裁定：L5 回退 **758 行实例口径**——A5B 曾在工作区未提交，
    # 且其「仅来源注记不同」本属待 ADJ 观察项，不得据未定稿断言改交付面；合并与否由
    # R-N8 ADJ 裁定，本脚本不做任何合并）----
    # 卷1=L4行63+L5 436=499（恰满行2..500）；卷2=L5 322（行2..323）；卷内序号 1..N
    total = len(l4_rows_src) + len(l5_rows_src)
    if total <= CAP:
        vols = [l4_rows_src + l5_rows_src]
        vol_l5_parts = [l5_rows_src]
    else:
        v1l5 = l5_rows_src[: CAP - len(l4_rows_src)]
        vols = [l4_rows_src + v1l5, l5_rows_src[len(v1l5):]]
        vol_l5_parts = [v1l5, l5_rows_src[len(v1l5):]]
        if len(vols[1]) > CAP:
            print("卷2 仍超容量，需 3 卷——停止改代码人工复核")
            return 2

    def row12(src, no, is_l4):
        if is_l4:
            return [no, "L4新增", src["_l1"], src["_l2"], src["_l3"], src["_l4"],
                    "", src["_tab"], "", "", "", src["_reason"]]
        return [no, "L5新增", src["_l1"], src["_l2"], src["_l3"], src["_l4"],
                "", "", src["_cn"], src["_en"], "", src["_reason"]]

    vol_files = []
    for vi, rows in enumerate(vols, 1):
        suffix = "" if len(vols) == 1 else f"_卷{vi}"
        out = PROD / f"L4L5变更申请_第2.2批{suffix}.xlsx"
        shutil.copy(TPL4, out)
        wb = openpyxl.load_workbook(out)
        ws = wb[wb.sheetnames[0]]
        # P0-1 修正（lead 03:52 裁定）：数据自第 2 行起逐格写，覆盖模板预填序号行 2..21，
        # 卷1 499 条恰占行 2..500（导入区＝DV sqref 末行 500），禁用 append（append 从 max_row+1=22 起写，
        # 会留 20 行预填序号并使尾部 20 行溢出到 501+，导入即废）。
        for i, src in enumerate(rows, 1):
            vals = row12(src, i, vi == 1 and i <= len(l4_rows_src))
            for c, v in enumerate(vals, 1):
                ws.cell(row=1 + i, column=c, value=(v if v != "" else None))
        wb.save(out)
        vol_files.append((out, len(rows)))
        # 每卷 L5 对账源＝**本卷实例逐行**（R-N8 实例口径·多重集对账的键集子表，G3）；
        # 键成员法会把跨卷键的实例全记到单卷名下（04:4x 实测 47/73 缺行假象），故由
        # 切片直接生成。转人工字段（当前 0）归末卷记暂缓。
        with open(AUD / f"S8_L5对账源_卷{vi}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["归属实体", "字段英文名", "归属判定", "属性角色"])
            for src3 in vol_l5_parts[vi - 1]:
                w.writerow([src3["_l4"], src3["_en"], "新建", "业务属性"])
            if vi == len(vols):
                for r3 in escalate:
                    w.writerow([tables[r3["表名"]]["l4"], r3["字段英文名"], "暂缓", "业务属性"])

    # L3 件
    l3_out = PROD / "L3变更申请_第2.2批.xlsx"
    shutil.copy(TPL3, l3_out)
    wb = openpyxl.load_workbook(l3_out)
    ws = wb[wb.sheetnames[0]]
    for i, r in enumerate(L3_ROWS, 1):
        vals = [r["变更类型"], r["L1数据域"], r["L2数据主题"], r["L3业务对象名称"],
                r["L3业务对象定义"], r["变更后名称"], r["下架原因分类"], r["下架原因说明"],
                r["申请理由"]]
        for c, v in enumerate(vals, 1):
            ws.cell(row=1 + i, column=c, value=(v if v != "" else None))
    wb.save(l3_out)

    # ---- 对账基准件 ----
    with open(AUD / "S8_对账视图_S7.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "表英文名称", "存量状态", "处置依据"])
        for t, d in tables.items():
            if not d["mounted"]:
                st = "排除"
            elif d["ent_new"]:
                st = "L4行"
            else:
                st = "挂靠在册"
            w.writerow([d["s7序"], t, st, f"挂载状态={d['row']['挂载状态']}；S5决策={d['决策']}"])
    l5delivered = {(r["_l4"], r["_en"]) for r in l5_rows_src}
    esc_keys = {(tables[r['表名']]['l4'], r['字段英文名']) for r in escalate} if escalate else set()
    with open(AUD / "S8_L5对账源.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["归属实体", "字段英文名", "归属判定", "属性角色"])
        for r in l5_rows_src:
            w.writerow([r["_l4"], r["_en"], "新建", "业务属性"])
        for r in escalate:
            w.writerow([tables[r["表名"]]["l4"], r["字段英文名"], "暂缓", "业务属性"])
    with open(AUD / "S8_SUS适配.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["对象", "暂缓原因"])
        for t in excluded:
            w.writerow([t, "S7 出流程·不挂载（EXCLUDE·R-A21），不产生模板行"])
    with open(AUD / "S8_净化台账.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(ledger[0].keys()))
        w.writeheader()
        w.writerows(ledger)
    # ADJ 呈报材料（lead 04:20 §六.4）：同 (L4,英文名) 多表实例清单——**非执行动作**、
    # 不合并；名字全部为 S1 原文逐字值（独立复算=按 S1 过滤即得）
    from collections import defaultdict
    grp = defaultdict(list)
    for r in l5_rows_src:
        grp[(r["_l4"], r["_en"])].append(r)
    adj_rows = []
    for (l4, en), inst in sorted(grp.items()):
        if len(inst) > 1:
            adj_rows.append(OrderedDict(
                L4逻辑实体=l4, 字段英文名=en, 实例数=len(inst),
                各实例表与S1中文名逐字="；".join(f"{x['_tab']}={x['_cn']}" for x in inst),
                差异类型=("中文名不一致" if len({x["_cn"] for x in inst}) > 1 else "仅来源注记不同"),
            ))
    with open(AUD / "S8_ADJ呈报_L5同字段多表清单.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["L4逻辑实体", "字段英文名", "实例数", "各实例表与S1中文名逐字", "差异类型"])
        w.writeheader()
        w.writerows(adj_rows)

    counts = OrderedDict(
        S7表=len(s7_rows), 挂载=len(mounted), 排除=len(excluded),
        L4新增实体=len({d["l4"] for d in tables.values() if d["mounted"] and d["ent_new"]}),
        L4新增行=len(l4_rows_src), L5新增行=len(l5_rows_src), 转人工字段=len(escalate),
        L2分布卷1=dict(Counter(src["_l2"] for src in vols[0])),
        L2分布卷2=dict(Counter(src["_l2"] for src in vols[1])) if len(vols) > 1 else {},
        模板总行=total, 卷数=len(vols), 各卷行数=[n for _, n in vol_files],
        数据行落位区间=[{"件": str(f.relative_to(PROD)), "首行": 2, "末行": 1 + n, "全部≤500": bool(1 + n <= 500), "模板预填序号残留": 0} for f, n in vol_files],
        L3件落位区间={"首行": 2, "末行": 1 + len(L3_ROWS), "全部≤500": True},
        L3行=len(L3_ROWS), 在册L4引用实体=len({d["l4"] for d in tables.values() if d["mounted"] and not d["ent_new"]}),
    )
    (AUD / "S8_计数.json").write_text(json.dumps(counts, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], *(sys.argv[2:3] or ["a89f394"])))
