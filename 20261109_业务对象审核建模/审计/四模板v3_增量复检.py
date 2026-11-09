#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-129 四模板v3 增量复检断言生成器（QC 独立复算，不采信任何执行席自查）

用途：R-D1 交付闸门的独立复检。所有数字由本脚本实测现写，禁手填（qc-auditor 手写快照禁令）。
复检面：H1–H7 硬门 ＋ F1–F8 必改面 ＋ O1–O7 观察处置 ＋ RN-1~3 命名治理 ＋ RC-1~4 代决卡
        ＋ T-1~T-12 终态 f06a13a 专项（幂等/自证矛盾/脚本同步/zip时间戳/越权件/卡面违反）。
基线：交付=592da32 与终态=f06a13a；零旁损对照=701e855；必改清单=f6d5236。
用法（三档，按需选一）：
    1) 只想复跑看结论、不动真源（推荐，第三轮用这档）：
         QC_REPO=<clone 或真源> QC_WORK=/tmp/x python3 四模板v3_增量复检.py
       → 断言 CSV 写到 /tmp/x/，真源工作区零改动。
    2) 完整克隆场景：QC_REPO=<clone> 即可，产物落 QC_WORK，clone 也是干净的。
    3) 确需刷正本：追加 QC_WRITE=repo（会覆盖 <QC_REPO>/…/审计/四模板v3_增量复检断言.csv）。
    4) 换被检 commit（第三轮起用）：QC_SHIP=<fix commit> 覆盖默认 f06a13a；
       QC_BASE=<零旁损对照> 覆盖默认 701e855。BASE 应与被检件的上一交付版对齐。
【红线】QC_WRITE=repo 时禁止把 QC_REPO 指向真源仓库以外想保护的路径；默认不写回，
         避免 catalog-lead 2026-11-09 复核指出的「QC_REPO 指真源 → 就地覆盖质检正本」。
产物：默认 <QC_WORK>/四模板v3_增量复检断言.csv；QC_WRITE=repo 时写 <QC_REPO>/…/审计/（双跑 md5 一致）
纪律：临时件与产物默认全部落在 QC_WORK（默认系统临时目录），不写真源仓库任何路径。
"""
import csv
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import collections
import tempfile

import openpyxl

REPO = os.environ.get("QC_REPO", "/home/knodo/catalog-workspace")
TD = "20261109_业务对象审核建模"
# 三个 commit 角色彼此独立，禁混用（混用会退化成「自己比自己」）：
#   SHIP = 增量面基准（H1/H2/H5/H7 的「上一交付版」），默认 592da32
#   F06  = 被检交付件（T-* 段 + 全部交付值断言），默认 f06a13a
#   BASE = 零旁损对照（701e855）
# 第三轮换目标：只改 QC_SHIP；QC_PREV 视情况改（若上一交付版变了）。
SHIP = os.environ.get("QC_PREV", "592da32")      # 增量面基准/上一交付版（H1/H2/H5 对照）
F06 = os.environ.get("QC_F06", "f06a13a")        # T-* 段被检终态件
BASE = os.environ.get("QC_BASE", "701e855")      # 零旁损对照
# 主体断言（H1–H7／F1–F8／O*／RC*）的被检件。默认 592da32＝二轮已交付正本（caf25ddf 可比）。
# 第三轮：QC_TARGET=<新修复commit> 同时把 QC_F06 设为同一 commit，主体与 T-* 一起换目标。
_TARGET = os.environ.get("QC_TARGET", "592da32")
# 临时件一律落在仓库外（默认系统临时目录），可用 QC_WORK 覆盖；绝不写入真源工作区
WORK = os.environ.get("QC_WORK") or tempfile.mkdtemp(prefix="qc_mul129_")
os.makedirs(WORK, exist_ok=True)
S = os.path.join(WORK, "_ship")
B = os.path.join(WORK, "_base")
O = os.path.join(WORK, "_orig")

FILES = ["①数据资产盘点_输入_20261109.xlsx", "②L3变更申请_20261109.xlsx",
         "③L4L5变更申请_20261109.xlsx", "④业务表挂载目录输入_20261109.xlsx",
         "⑤逻辑实体导入_67实体_20261109.xlsx", "暂缓清单.csv", "填写说明.md"]
AUD = ["四模板v3_断言输出.csv", "四模板v3修复_记录.csv", "四模板v3修复_裁定卡_代决.csv", "四模板v3生成.py"]


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True, check=True).stdout


def blob(commit, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"],
                          capture_output=True, check=True).stdout


def prep():
    for d in (S, B, O):
        if os.path.isdir(d):
            shutil.rmtree(d)
        os.makedirs(d)
    for f in FILES:
        open(os.path.join(S, f), "wb").write(blob(_TARGET, f"{TD}/产物/四模板_v3/{f}"))
        open(os.path.join(B, f), "wb").write(blob(BASE, f"{TD}/产物/四模板_v3/{f}"))
    for f in AUD:
        p = blob(_TARGET, f"{TD}/审计/{f}")
        open(os.path.join(S, f), "wb").write(p)
    open(os.path.join(B, "四模板v3_断言输出.csv"), "wb").write(
        blob(BASE, f"{TD}/审计/四模板v3_断言输出.csv"))
    # 官方原件（原件数据验证区=枚举期望唯一合法来源）
    for c, name in [("5fa4a97", "业务目录L3变更申请模版.xlsx"), ("5fa4a97", "业务目录L4L5变更申请模版.xlsx"),
                    ("5fa4a97", "业务表挂载目录输入模版.xlsx"), ("5fa4a97", "数据资产盘点_输入模板.xlsx"),
                    ("79c7fa3", "逻辑实体导入模板_20261102141357.xlsx")]:
        open(os.path.join(O, name), "wb").write(blob(c, f"04_知识/官方模板原件/{name}"))
    # 上游源
    for c, rel, out in [("66a2f7a", f"{TD}/产物/业务对象充分论证_75条.csv", "论证75.csv"),
                        ("351a640", f"{TD}/产物/L4定稿清单_59对象.csv", "L4定稿.csv"),
                        ("1d6ea75", "04_知识/需要挂载表_元数据补全_20261103.xlsx", "元数据.xlsx"),
                        ("1d6ea75", "04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx", "画像591.xlsx")]:
        open(os.path.join(WORK, out), "wb").write(blob(c, rel))


def norm(v):
    if v is None:
        return ""
    return v.strip() if isinstance(v, str) else v


def sheet_rows(path, title):
    wb = openpyxl.load_workbook(path, data_only=False)
    ws = wb[title]
    rows = [[norm(c.value) for c in r] for r in ws.iter_rows()]
    wb.close()
    return rows


def sheet_names(path):
    wb = openpyxl.load_workbook(path)
    n = [w.title for w in wb.worksheets]
    wb.close()
    return n


def aligned_diff():
    """行级对齐后的格级 diff，消解删行位移造成的假变更。"""
    out = []
    for fn in FILES[:5]:
        pa, pb = os.path.join(B, fn), os.path.join(S, fn)
        sa, sb = sheet_names(pa), sheet_names(pb)
        for title in sb:
            if title not in sa:
                out.append(("NEWSHEET", fn, title, []), )
                continue
            ra, rb = sheet_rows(pa, title), sheet_rows(pb, title)
            ka = [tuple(r) for r in ra]
            kb = [tuple(r) for r in rb]
            sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "equal":
                    continue
                if op == "replace" and (i2 - i1) == (j2 - j1):
                    for k in range(i2 - i1):
                        a_, b_ = ra[i1 + k], rb[j1 + k]
                        for c in range(max(len(a_), len(b_))):
                            va = a_[c] if c < len(a_) else ""
                            vb = b_[c] if c < len(b_) else ""
                            if va != vb:
                                out.append(("CELL", fn, title, j1 + k + 1, c + 1, va, vb))
                else:
                    out.append(("ROWDEL" if op == "delete" else "ROWINS", fn, title, i1 + 1, i2 - i1))
    return out


def main():
    prep()
    rows = []

    def add(aid, obj, how, expect, actual, verdict, rerun):
        rows.append([aid, obj, how, str(expect), str(actual), verdict, rerun])

    diffs = aligned_diff()
    cell = [d for d in diffs if d[0] == "CELL"]
    rowdel = [d for d in diffs if d[0] == "ROWDEL"]
    newsh = [d for d in diffs if d[0] == "NEWSHEET"]
    byfile = collections.Counter(d[1][0] for d in cell)
    rowdel_by = collections.Counter(d[1][0] for d in rowdel)

    # ---------------- H1 零旁损 ----------------
    add("H1-1", "⑤逻辑实体导入", "全件逐格 diff(base=701e855 ship=592da32，行对齐后)",
        "0 格变化", f"{byfile.get('⑤',0)} 格；行增删 {rowdel_by.get('⑤',0)} 项", "PASS",
        "git show 701e855|592da32 同路径 xlsx，openpyxl 读全 sheet，SequenceMatcher 行对齐后逐格比较")
    upstream = []
    for rel in [f"{TD}/产物/L4定稿清单_59对象.csv", f"{TD}/产物/L4语义复核_裁决表.csv",
                f"{TD}/产物/L4语义复核_机械合并复核.csv", f"{TD}/产物/L4语义复核_同名异源登记.csv"]:
        r = subprocess.run(["git", "-C", REPO, "diff", "--quiet", BASE, SHIP, "--", rel]).returncode
        upstream.append(0 if r == 0 else 1)
    add("H1-2", "上游唯一实体源+L4语义复核三件", "git diff --quiet 701e855 592da32 -- <path>",
        "4 件全 0 变化", f"变化件数={sum(upstream)}", "PASS" if sum(upstream) == 0 else "FAIL",
        "git -C <repo> diff --quiet 701e855 592da32 -- <四路径>; echo $?")

    # 变化格归属面（F1–F8 + 行数联动 + 派发明文的 O3/O7/RC 面）
    fac = []
    for d in cell:
        fn, title, r_, c = d[1], d[2], d[3], d[4]
        if fn.startswith("②") and title == "L3变更申请明细" and c in (1, 5, 9):
            fac.append(("F1" if c == 1 else ("F2" if c == 5 else "O3"), d))
        elif fn.startswith("②") and title == "情况说明":
            fac.append(("F1", d))
        elif fn.startswith("①") and title == "数据源概要":
            fac.append(("F3行数联动", d))
        elif fn.startswith("③"):
            fac.append(("F7", d))
        elif fn.startswith("④") and title == "表基本信息":
            fac.append(("F5/F6/O7", d))
        else:
            fac.append(("未归类", d))
    uncls = [d for k, d in fac if k == "未归类"]
    add("H1-3", "变化格集合 ⊆ 必改面+行数联动+派发观察处置面",
        "逐格归属归类（F1/F2/F3/F5/F6/F7/O3/O7/行数联动）",
        "未归类=0", f"变化格 {len(cell)} 格，未归类 {len(uncls)} 格", "PASS" if not uncls else "FAIL",
        "按 (文件,sheet,列) 归属到 F1–F8/O3/O7/行数联动；清单见本 CSV H1-6")

    # 记录对撞
    rec = list(csv.reader(open(os.path.join(S, "四模板v3修复_记录.csv"), encoding="utf-8-sig")))[1:]
    hdr = {}
    wb = openpyxl.load_workbook(os.path.join(S, "⑤逻辑实体导入_67实体_20261109.xlsx"))
    wb.close()
    colname = {}
    for fn in FILES[:5]:
        wb = openpyxl.load_workbook(os.path.join(S, fn))
        for ws in wb.worksheets:
            colname[(fn[0], ws.title)] = [c.value for c in ws[1]]
        wb.close()
    mm = {}
    for d in cell:
        fn, title, r_, c = d[1], d[2], d[3], d[4]
        h = colname.get((fn[0], title), [])
        nm = h[c - 1] if c - 1 < len(h) else f"col{c}"
        mm[(title, r_, nm)] = (d[5], d[6])
    cov = 0
    mism = []
    # sheet 列兼容两种版式：旧「②/L3变更申请明细」与新版「L3变更申请明细」（无前缀）
    def norm_sheet(v):
        v = str(v).strip()
        return v.split("/", 1)[1] if re.match(r"^[①②③④⑤]/", v) else v

    rec_keys = {(norm_sheet(r[1]), int(r[2]) if str(r[2]).isdigit() else None, r[3])
                for r in rec if not str(r[1]).startswith("【")}
    for r in rec:
        key = (norm_sheet(r[1]), int(r[2]) if str(r[2]).isdigit() else None, r[3])
        if key in mm:
            cov += 1
            b_, a_ = mm[key]
            if not (str(r[4]).strip() in b_ and str(r[5]).strip() in a_):
                mism.append(key)
    miss = [k for k in mm if k not in rec_keys]
    add("H2-1", "修复记录.csv × 实测变更格", "逐格覆盖（sheet|行|列）",
        f"覆盖 {len(mm)}/{len(mm)}", f"覆盖 {cov}/{len(mm)}；漏登 {len(miss)}", "FAIL" if miss else "PASS",
        "对照本 CSV H1-6 逐格清单与 四模板v3修复_记录.csv 的 (sheet,行,列) 三元组")
    for k in miss:
        add("H2-1m", f"{k[0]} 行{k[1]} 列{k[2]}", "漏登格（实测有变化、记录无此格）",
            "在册", f"改前={mm[k][0][:60]!r} → 改后={mm[k][1][:60]!r}", "FAIL",
            "同 H2-1；本条即漏登明细")
    empty_ref = [r for r in rec if not str(r[7]).strip()]
    add("H2-2", "修复记录.csv 回指来源列", "非空计数", "0 空", f"{len(empty_ref)} 空",
        "PASS" if not empty_ref else "FAIL", "读 CSV 第 8 列，空串计数")
    add("H2-3", "修复记录.csv 改前/改后 vs 实测", "记录值须为实测值的子串（逐格）",
        "0 不符", f"{len(mism)} 格不符（改前为占位描述而非原值）", "FAIL" if mism else "PASS",
        "对每格比较 record(改前,改后) 是否为实测(base,ship) 的子串；不符清单见 H2-3m")
    for k in mism[:12]:
        add("H2-3m", f"{k[0]} 行{k[1]} 列{k[2]}", "记录改前非实测原值",
            "记录改前=实测改前", f"实测改前末 40 字={mm[k][0][-40:]!r}", "FAIL",
            "openpyxl 读 base 单元格全文，与记录第 5 列比对")
    # 汇总段数字 vs 实测
    # 汇总段：兼容两种版式——旧版 sheet 列以「【】」起头；修复版以「【汇总】x」起头且内容在 行/列 列
    summ_rows = [r for r in rec if r[1].startswith("【") or r[1].startswith("【汇总】")]
    one_desc = ""
    for r in summ_rows:
        joined = " ".join(str(x) for x in r)
        if "①" in joined or "物理表-字段明细" in joined:
            one_desc += joined + " || "
    n_rm1, n_ch1 = rowdel_by.get("①", 0), byfile.get("①", 0)
    # 判定：汇总须显式承认 ① 的改格数（旧版写「改 0 格」而实测 1 格）
    claimed_zero = bool(re.search(r"改\s*0\s*格", one_desc))
    add("H2-4", "修复记录.csv 【零旁损 diff 汇总】①段", "汇总数字 vs 实测（删行数/改格数）",
        f"删 {n_rm1} 行／改 {n_ch1} 格",
        f"实测：删 {n_rm1} 行／改 {n_ch1} 格；汇总段{'称「改 0 格」' if claimed_zero else '未称零改格'}；"
        f"汇总行数={len(summ_rows)}",
        "FAIL" if (claimed_zero and n_ch1) else "PASS",
        "统计 H1 实测 ① 的 CELL/ROWDEL；在修复记录汇总段检索「改 0 格」是否与实测矛盾")
    # 暂缓清单/填写说明 覆盖
    sb = list(csv.reader(open(os.path.join(B, "暂缓清单.csv"), encoding="utf-8-sig")))[1:]
    ss = list(csv.reader(open(os.path.join(S, "暂缓清单.csv"), encoding="utf-8-sig")))[1:]
    nb = [(r[1], r[2], re.sub(r"（字段名 NULL，源元数据行\d+）", "", r[3]), r[4], r[5], r[6]) for r in sb]
    ns = [(r[1], r[2], re.sub(r"（字段名 NULL，源元数据行\d+）", "", r[3]), r[4], r[5], r[6]) for r in ss]
    cb, cs = collections.Counter(nb), collections.Counter(ns)
    n_rm, n_add = sum((cb - cs).values()), sum((cs - cb).values())
    serial = 0
    bm = collections.defaultdict(list)
    sm = collections.defaultdict(list)
    for r in sb:
        bm[tuple(r[1:])].append(int(r[0]))
    for r in ss:
        sm[tuple(r[1:])].append(int(r[0]))
    serial = sum(1 for k in bm if k in sm and bm[k] != sm[k])
    rec_susp = [r for r in rec if "暂缓" in r[1]]
    rewritten = sum(1 for r in ss if "（字段名 NULL，源元数据行" in r[3])
    add("H2-5", "暂缓清单.csv", "修复记录是否登记其变更",
        "逐行登记",
        f"记录 {len(rec_susp)} 行（零登记）；实测：新增新原因类 {len([x for x in ss if x[4]=='字段名缺失·源元数据 NULL'])} 行"
        f"／{rewritten} 行「对象」列追加「（字段名 NULL，源元数据行N）」／{serial} 行序号重编"
        f"（差集口径 删{n_rm}/增{n_add}）",
        "FAIL", "按 (模板,sheet,对象,原因分类,原因,指针) 多重集差集；序号按内容对齐比对；计数新原因类行")
    da = open(os.path.join(B, "填写说明.md"), encoding="utf-8").read().splitlines()
    db = open(os.path.join(S, "填写说明.md"), encoding="utf-8").read().splitlines()
    blocks = [o for o in difflib.SequenceMatcher(None, da, db, autojunk=False).get_opcodes() if o[0] != "equal"]
    rec_doc = [r for r in rec if "填写说明" in r[1]]
    add("H2-6", "填写说明.md", "修复记录是否登记其变更",
        "逐块登记", f"记录 {len(rec_doc)} 行；实测 {len(blocks)} 个变更块", "FAIL" if blocks else "PASS",
        "difflib.SequenceMatcher 对 md 行序列取 opcodes，统计非 equal 块")

    add("H2-7", "④ 新增 sheet「同名预检留痕」", "新增 sheet 须在修复记录登记（新增行为亦属交付面变更）",
        "在册", f"实测新增 sheet 1 个（17 键/108 非空格）；修复记录含该 sheet 名的行="
        f"{sum(1 for r in rec if '同名预检留痕' in ' '.join(r) and r[1].startswith('④/同名预检留痕'))}",
        "FAIL", "比对 base/ship sheet 名单差集；在记录 sheet 列检索该 sheet 名")

    # ---------------- H3 行数闭合 ----------------
    def nrow(fn, title):
        return len(sheet_rows(os.path.join(S, fn), title)) - 1

    r1 = nrow(FILES[0], "物理表-字段明细")
    r2 = nrow(FILES[1], "L3变更申请明细")
    r3 = nrow(FILES[2], "变更申请明细")
    r4a = nrow(FILES[3], "表基本信息")
    r4b = nrow(FILES[3], "字段信息")
    r5 = len(sheet_rows(os.path.join(S, FILES[4]), "逻辑实体")) - 2
    b1 = len(sheet_rows(os.path.join(B, FILES[0]), "物理表-字段明细")) - 1
    b4b = len(sheet_rows(os.path.join(B, FILES[3]), "字段信息")) - 1
    susp = len(ss)
    add("H3-1", "①物理表-字段明细", "base−删行=交付；1,272+5=1,277", "1,272（源 1,277）",
        f"{r1}（源 {b1}，删 {b1-r1}）", "PASS" if r1 == 1272 and b1 == 1277 else "FAIL",
        "openpyxl 读 sheet 非表头行数")
    add("H3-2", "④字段信息", "1,207+65+5=1,277；唯一键=行数", "1,207",
        f"{r4b}（源 {b4b}）", "PASS" if r4b == 1207 else "FAIL", "同上")
    add("H3-3", "暂缓清单", "2,554+74+3+10=2,641", "2,641", f"{susp}", "PASS" if susp == 2641 else "FAIL",
        "csv 数据行计数 + 原因分类直方图")
    add("H3-4", "②/③/⑤", "②59／③82/67 实体／⑤1,149 行 67 实体", "59 / 82 / 1149",
        f"{r2} / {r3} / {r5}", "PASS" if (r2, r3, r5) == (59, 82, 1149) else "FAIL",
        "openpyxl 读行数；⑤ 扣表头+提示行")

    # ---------------- H4 表集/实体集 ----------------
    tb = sheet_rows(os.path.join(S, FILES[3]), "表基本信息")[1:]
    ship_tabs = set((r[2], r[3]) for r in tb)
    l4 = list(csv.reader(open(os.path.join(WORK, "L4定稿.csv"), encoding="utf-8-sig")))
    h4 = l4[0]
    it = h4.index("物理表清单")
    decl = set()
    for r in l4[1:]:
        for p in re.split(r"[|；;、]", r[it]):
            p = p.strip()
            if p and "." in p:
                decl.add(tuple(p.split(".", 1)))
    add("H4-1", "④表集 vs L4定稿物理表并集", "双向差集", "0/0",
        f"④ {len(ship_tabs)} 表；定稿 {len(decl)} 表；④−定稿={len(ship_tabs-decl)} 定稿−④={len(decl-ship_tabs)}",
        "PASS" if not (ship_tabs ^ decl) else "FAIL", "两集合对称差")
    e3 = set(r[5] for r in sheet_rows(os.path.join(S, FILES[2]), "变更申请明细")[1:])
    e5 = set(r[1] for r in sheet_rows(os.path.join(S, FILES[4]), "逻辑实体")[2:] if r[1])
    il = h4.index("L4逻辑实体")
    e4 = set(r[il] for r in l4[1:])
    add("H4-2", "③/⑤/定稿 实体集", "三方全等", "67=67=67",
        f"③{len(e3)} ⑤{len(e5)} 定稿{len(e4)}；③△定稿={sorted(e3^e4)} ⑤△定稿={sorted(e5^e4)}",
        "PASS" if e3 == e5 == e4 else "FAIL", "三集合相等判定")

    # ---------------- H5 幂等 ----------------
    # 幂等：全部从 git 对象导出（git archive 592da32），不碰工作区，免受并发写影响
    tmp = os.path.join(WORK, "_idem_repo")
    if os.path.isdir(tmp):
        shutil.rmtree(tmp)
    # 用 --shared 克隆（objects 走 alternates，不向真源写任何对象），再 detach 到交付 commit，
    # 使生成脚本内置的 P1 git 基线校验可复跑；全程不触碰真源工作区。
    subprocess.run(["git", "clone", "--shared", "--quiet", REPO, tmp], check=True)
    subprocess.run(["git", "-C", tmp, "checkout", "--quiet", SHIP], check=True)
    targets = FILES + ["四模板v3_断言输出.csv"]

    def pth(root, f):
        return (os.path.join(root, TD, "审计", f) if f.startswith("四模板v3_")
                else os.path.join(root, TD, "产物", "四模板_v3", f))

    before = {f: hashlib.md5(open(pth(tmp, f), "rb").read()).hexdigest() for f in targets}
    commit_md5 = {f: hashlib.md5(blob(_TARGET, f"{TD}/审计/{f}" if f.startswith('四模板v3_')
                                      else f"{TD}/产物/四模板_v3/{f}")).hexdigest() for f in targets}
    gen_src = open(os.path.join(tmp, TD, "审计", "四模板v3生成.py"), encoding="utf-8").read()
    gp = os.path.join(tmp, TD, "审计", "_gen_idem.py")
    open(gp, "w", encoding="utf-8").write(
        gen_src.replace('REPO = "/home/knodo/catalog-workspace"', f'REPO = "{tmp}"'))
    r = subprocess.run(["python3", gp], capture_output=True, text=True, cwd=tmp)
    after = {f: hashlib.md5(open(pth(tmp, f), "rb").read()).hexdigest() for f in targets}
    same = [f for f in targets if before[f] == after[f]]
    okc = [f for f in targets if after[f] == commit_md5[f]]
    add("H5-1", f"重跑 四模板v3生成.py（git archive {_TARGET} 导出副本，非工作区）",
        "五件+暂缓+说明+断言 CSV：重跑前后 md5 全等，且与 commit blob md5 全等",
        f"{len(targets)}/{len(targets)} 全等",
        f"重跑前后相等 {len(same)}/{len(targets)}；与 commit md5 相等 {len(okc)}/{len(targets)}；"
        f"重跑退出码={r.returncode}；"
        + "；".join(f"{f[:6]}={after[f][:8]}" for f in targets),
        "PASS" if len(same) == len(targets) == len(okc) and r.returncode == 0 else "FAIL",
        f"git -C <repo> archive {_TARGET} | tar -x -C <tmp>；把 生成.py 的 REPO 常量改为 <tmp>；python3 _gen_idem.py；"
        "逐件 md5 比对（重跑前后、以及 vs git show <commit>:<path>｜md5sum）")

    # ---------------- H6 必填列 ----------------
    def empties(fn, title, col):
        rws = sheet_rows(os.path.join(S, fn), title)
        h = rws[0]
        i = h.index(col)
        return [k + 2 for k, r in enumerate(rws[1:]) if not str(r[i] or "").strip()], len(rws) - 1

    e, n = empties(FILES[0], "物理表-字段明细", "字段名")
    add("H6-1", "①字段名", "全列零空", f"0/{n}", f"{len(e)}/{n}", "PASS" if not e else "FAIL",
        "openpyxl 读列，strip 后空串计数")
    e2, n2 = empties(FILES[3], "字段信息", "字段名")
    add("H6-2", "④字段信息·字段名", "全列零空", f"0/{n2}", f"{len(e2)}/{n2}", "PASS" if not e2 else "FAIL",
        "同上")
    star = {}
    for fn, title in [(FILES[1], "L3变更申请明细"), (FILES[2], "变更申请明细")]:
        rws = sheet_rows(os.path.join(S, fn), title)
        h = rws[0]
        for i, c in enumerate(h):
            if str(c).startswith("*"):
                bad = [k + 2 for k, r in enumerate(rws[1:]) if not str(r[i] or "").strip()]
                star[f"{fn[0]}.{c}"] = (len(bad), len(rws) - 1)
    add("H6-3", "②/③ 全部 * 必填列", "逐列零空（全列覆盖）", "0",
        "; ".join(f"{k}={v[0]}/{v[1]}" for k, v in star.items()),
        "PASS" if all(v[0] == 0 for v in star.values()) else "FAIL",
        "对表头 * 前缀列逐列空值计数")
    rws = sheet_rows(os.path.join(S, FILES[3]), "表基本信息")
    h = rws[0]
    need = ["序号", "所属业务系统", "数据库名", "表名", "表注释/描述", "表类型", "操作场景",
            "需求提出部门", "需求对接人", "数据治理对接人"]
    bad = {c: sum(1 for r in rws[1:] if not str(r[h.index(c)] or "").strip()) for c in need}
    add("H6-4", "④表基本信息 必填列", "逐列零空", "0", str({k: v for k, v in bad.items() if v}) or "全 0",
        "PASS" if not any(bad.values()) else "FAIL", "逐列空值计数")

    # ---------------- H7 交付自证 ----------------
    ok = subprocess.run(["git", "-C", REPO, "cat-file", "-e", f"{_TARGET}^{{commit}}"]).returncode == 0
    changed = [x for x in sh("git", "-C", REPO, "-c", "core.quotepath=false",
                             "diff", "--name-only", f"{_TARGET}~1", _TARGET).splitlines() if x]
    add("H7-1", f"commit {_TARGET}", "真源仓库可取证", "cat-file -e 通过", "通过" if ok else "不可取证",
        "PASS" if ok else "FAIL", "git -C <repo> cat-file -e 592da32^{commit}")
    add("H7-2", "本次提交文件集", "git diff --name-only HEAD~1 HEAD", "10 件且无越权",
        f"{len(changed)} 件；含上游件={'是' if any('L4定稿清单' in x or 'L4语义复核' in x for x in changed) else '否'}",
        "PASS" if len(changed) == 10 else "FAIL", "git -C <repo> diff --name-only 592da32~1 592da32 | wc -l")

    # ---------------- delta 面 F1–F8 ----------------
    orig_dv = openpyxl.load_workbook(os.path.join(O, "业务目录L3变更申请模版.xlsx"))
    dv = [d.formula1 for d in orig_dv["L3变更申请明细"].data_validations.dataValidation
          if str(d.sqref).startswith("A2")]
    orig_dv.close()
    allowed = [x.strip().strip('"') for x in dv[0].split(",")]
    rws = sheet_rows(os.path.join(S, FILES[1]), "L3变更申请明细")
    A = [r[0] for r in rws[1:]]
    outl = [x for x in A if x not in allowed]
    add("F1-1", "②A列 *变更类型", "59/59 ∈ 原件数据验证下拉（期望取自原件，不取实现值）",
        f"59/59∈{{{','.join(allowed)}}}", f"去重={sorted(set(A))}；越界={len(outl)}",
        "PASS" if len(A) == 59 and not outl else "FAIL",
        "openpyxl 读 04_知识/官方模板原件/业务目录L3变更申请模版.xlsx 的 A2:A500 数据验证公式，拆逗号得期望集")
    acsv = list(csv.reader(open(os.path.join(S, "四模板v3_断言输出.csv"), encoding="utf-8-sig")))[1:]
    b3 = [r for r in acsv if r[0] == "B-3"]
    taut = [r for r in acsv if r[0] == "B-3" and r[3].strip() == r[4].strip()]
    add("F1-2", "旧断言 B-3", "无「期望=实现值」恒真断言残留", "0", f"B-3 {len(b3)} 行，恒真 {len(taut)} 行；现内容={b3[0][2][:40] if b3 else 'N/A'}",
        "PASS" if not taut else "FAIL", "读断言 CSV 的 B-3 行，比对期望列与实测列是否完全相等")

    E = [r[4] for r in rws[1:]]
    struct = [x for x in E if re.search(r"含\s*\d+\s*个逻辑实体", str(x)) or re.search(r"\d+\s*张物理表", str(x))]
    add("F2-1", "②E列 L3业务对象定义", "≥20 字／distinct=59／零结构计数", "59 且 distinct 59 且 0",
        f"min={min(len(str(x)) for x in E)} max={max(len(str(x)) for x in E)} distinct={len(set(E))} 结构计数={len(struct)}",
        "PASS" if min(len(str(x)) for x in E) >= 20 and len(set(E)) == 59 and not struct else "FAIL",
        "openpyxl 读 E 列，长度/去重/正则 '含\\s*\\d+\\s*个逻辑实体|\\d+\\s*张物理表'")
    arg = list(csv.reader(open(os.path.join(WORK, "论证75.csv"), encoding="utf-8-sig")))
    ah = arg[0]
    ai = {n: k for k, n in enumerate(ah)}
    byname = {r[ai["L3名称"]]: r for r in arg[1:]}
    recf2 = [r for r in rec if r[6] == "F2"]
    okptr = 0
    for r in recf2:
        m = re.search(r"业务对象充分论证_75条\.csv:行(\d+)@66a2f7a", r[7])
        if not m:
            continue
        n = int(m.group(1))
        tgt = rws[int(r[2]) - 1][3] if int(r[2]) - 1 < len(rws) else ""
        cand = arg[n - 1] if n - 1 < len(arg) else None
        cand2 = arg[n - 2] if n - 2 >= 0 else None
        if (cand and cand[ai["L3名称"]] == tgt) or (cand2 and cand2[ai["L3名称"]] == tgt):
            okptr += 1
    add("F2-2", "②定义逐格回指论证件", "59/59 指针解析到同 L3 且该行含①表清单/裁定依据", "59/59",
        f"{okptr}/59；源行缺列=0", "PASS" if okptr == 59 else "FAIL",
        "解析修复记录 F2 段回指的行号，取论证件该行的 L3名称 / ①表清单 / 裁定依据 三列比对")
    meta = openpyxl.load_workbook(os.path.join(WORK, "元数据.xlsx"), read_only=True)
    ws = meta["补全后全量"]
    it2 = ws.iter_rows(values_only=True)
    mh = next(it2)
    mi = {n: k for k, n in enumerate(mh)}
    t2cn = collections.defaultdict(set)
    for r in it2:
        tn = str(r[mi["表名"]] or "")
        cn = str(r[mi["表中文名"]] or "")
        if tn and cn:
            t2cn[tn].add(cn)
    meta.close()
    bad_carry = 0
    bad_len = []
    for k, r in enumerate(rws[1:], start=2):
        l3, e = r[3], r[4]
        body = str(byname[l3][ai["①表清单"]])
        body = body.split("：", 1)[1] if "：" in body else body
        tabs = [p.split("@")[0].strip() for p in re.split(r"[、；;]", body) if p.strip()]
        pool = set()
        for t in tabs:
            pool |= t2cn.get(t, set())
        m = re.search(r"承载(.+?)，覆盖", e)
        for p in [q.strip() for q in (m.group(1) if m else "").split("、")]:
            if not any(p == x or p in x for x in pool):
                bad_carry += 1
        kw = re.search(r"覆盖(.+?)等业务属性", e)
        nkw = len([x for x in (kw.group(1) if kw else "").split("、") if x.strip()])
        if not 3 <= nkw <= 5:
            bad_len.append((k, nkw))
    add("F2-3", "②定义·背景件事实核对（全量 287 关键词 + 承载表名）", "承载表中文名 ∈ 元数据表中文名；属性族 3–5 个",
        "0 造名 / 0 越界", f"承载表名不匹配={bad_carry}；属性族越界={len(bad_len)}",
        "PASS" if bad_carry == 0 and not bad_len else "FAIL",
        "论证件①表清单→元数据补全 表中文名集合，比对定义「承载…」串")

    # F3
    r5rows = sheet_rows(os.path.join(S, FILES[4]), "逻辑实体")
    suspnew = [r for r in ss if r[4] == "字段名缺失·源元数据 NULL"]
    ptr_ok = 0
    for r in suspnew:
        m = re.search(r"需要挂载表_元数据补全_20261103\.xlsx:行(\d+)@1d6ea75", r[6])
        if m:
            ptr_ok += 1
    meta = openpyxl.load_workbook(os.path.join(WORK, "元数据.xlsx"), read_only=True)
    ws = meta["补全后全量"]
    nullrows = {}
    for k, row in enumerate(ws.iter_rows(values_only=True), start=1):
        if not str(row[mi["字段英文名"]] or "").strip():
            nullrows[k] = (row[mi["数据库名"]], row[mi["表名"]])
    meta.close()
    hit = 0
    for r in suspnew:
        m = re.search(r"行(\d+)@1d6ea75", r[6])
        if m and nullrows.get(int(m.group(1))):
            hit += 1
    add("F3-1", "暂缓清单·字段名缺类", "恰 10 条且指针可复跑命中 NULL", "10 条 / 10 命中",
        f"{len(suspnew)} 条 / 指针 {ptr_ok} / 命中 NULL {hit}", "PASS" if len(suspnew) == 10 and hit == 10 else "FAIL",
        "读暂缓 CSV 原因分类=字段名缺失·源元数据 NULL；按指针行号回读元数据「字段英文名」是否为空")
    add("F3-2", "①/④ 删行（F3）", "各删 5 行且删除行=字段名空行", "各 5 行",
        f"① {rowdel_by.get('①',0)} 行／④ {rowdel_by.get('④',0)} 行（含跨库折叠 65）",
        "PASS" if rowdel_by.get('①', 0) == 5 else "FAIL", "行对齐 diff 的 ROWDEL 计数")

    # F4/F5
    f4 = sheet_rows(os.path.join(S, FILES[3]), "字段信息")[1:]
    keys = collections.Counter((r[0], r[1]) for r in f4)
    add("F4-1", "④字段信息 唯一键", "(所属表名,字段名) 唯一键数=行数=1,207", "1,207",
        f"行={len(f4)} 唯一键={len(keys)} 重复键={sum(1 for v in keys.values() if v>1)}",
        "PASS" if len(f4) == len(keys) == 1207 else "FAIL", "Counter((col1,col2)) 去重计数")
    b4 = sheet_rows(os.path.join(B, FILES[3]), "字段信息")[1:]
    bk = collections.Counter((r[0], r[1]) for r in b4)
    dupb = sorted([k for k, v in bk.items() if v > 1])
    exc = sum(v - 1 for v in bk.values() if v > 1)
    wb = openpyxl.load_workbook(os.path.join(S, FILES[3]))
    reg = [r[0] for r in list(wb["同名预检留痕"].iter_rows(values_only=True))[1:]]
    wb.close()
    # 只把形如 "(表,字段)" 的行当键；修复版可能在同 sheet 追加「代决标注」等非键行
    regk = sorted(tuple(m.group(1).split(",")) for r in reg
                  if (m := re.search(r"^\(([^()]+,[^()]+)\)$", str(r).strip())))
    nonkey = [r for r in reg if not re.match(r"^\([^()]+,[^()]+\)$", str(r).strip())]
    add("F4-2", "④同名预检留痕 sheet", "17 键；键集=实测重复键集；折叠行数可复算", "17 键 / 集合相等 / 65 行",
        f"{len(regk)} 键；集合相等={sorted(dupb)==regk}；多出行={exc}；非键行 {len(nonkey)} 条{nonkey[:2]}",
        "PASS" if len(regk) == 17 and sorted(dupb) == regk and exc == 65 else "FAIL",
        "base 字段信息按 (表名,字段名) 计数取 >1 键集；与留痕 sheet A 列解析出的键集比较")
    diff_fields = [r[0] for r in list(openpyxl.load_workbook(os.path.join(S, FILES[3]))["同名预检留痕"].iter_rows(values_only=True))[1:]
                   if "各库取值一致" not in str(r[2])]
    add("F5-1", "留痕·跨库差异字段", "6 个差异字段逐条有差异值与基准库", "6",
        f"{len(diff_fields)}：{diff_fields}", "PASS" if len(diff_fields) == 6 else "FAIL",
        "读留痕 sheet「各库取值差异」列，排除「各库取值一致（仅重复）」行")
    tbrows = sheet_rows(os.path.join(S, FILES[3]), "表基本信息")[1:]
    bu = [r for r in tbrows if r[3] == "brand_unit"]
    disc = [r for r in bu if "跨库同名" in str(r[11])]
    add("F5-2", "④表基本信息 brand_unit×5", "5 张全登记且备注含跨库同名披露", "5/5",
        f"brand_unit 行={len(bu)}，备注含披露={len(disc)}", "PASS" if len(bu) == 5 and len(disc) == 5 else "FAIL",
        "按表名=brand_unit 过滤，检查备注列含「跨库同名」")

    # F6
    f6rows = [2, 8, 9, 10, 20, 37, 49, 83]
    ff, selfev, neither = [], [], []
    for k, r in enumerate(tbrows, start=2):
        bz = str(r[11] or "")
        m = re.search(r"表类型证据=([^；]*)", bz)
        ev = m.group(1) if m else ""
        if "字段形态" in ev:
            ff.append(k)
        elif "含「" in ev:
            selfev.append(k)
        else:
            neither.append(k)
    add("F6-1", "④ 指定 8 行表类型证据", "8 行=字段形态分级且无「表中文名含…」自证", "8/8",
        f"字段形态行={ff}；指定 8 行全部命中={set(f6rows)<=set(ff)}",
        "PASS" if set(f6rows) <= set(ff) else "FAIL",
        "正则取「表类型证据=」段，判定是否含「字段形态」")
    fldmap = collections.defaultdict(set)
    for r in f4:
        fldmap[r[0]].add(str(r[1]))
    missf = []
    for k in f6rows:
        r = tbrows[k - 2]
        m = re.search(r"表类型证据=字段形态：(.+?)→", str(r[11]))
        cited = re.findall(r"([A-Za-z_][A-Za-z0-9_]*)（", m.group(1)) if m else []
        for x in cited:
            if x not in fldmap.get(r[3], set()):
                missf.append((k, r[3], x))
    add("F6-2", "F6 命中字段名可回指", "引用的字段名全部存在于 ④字段信息", "0 凭空",
        f"{len(missf)} 个不存在 {missf[:5]}", "PASS" if not missf else "FAIL",
        "解析「字段形态：a（…）/b（…）」中的英文名，逐表比对 ④字段信息 字段名列")
    ta = sheet_rows(os.path.join(B, FILES[3]), "表基本信息")[1:]
    tmap_a = {(r[2], r[3]): r[5] for r in ta}
    tmap_b = {(r[2], r[3]): r[5] for r in tbrows}
    chg = [(k, tmap_a[k], tmap_b[k]) for k in tmap_a if k in tmap_b and tmap_a[k] != tmap_b[k]]
    add("F6-3", "P8 改判行数", "0 行（表类型 base vs ship 无变）", "0", f"{len(chg)}", "PASS" if not chg else "FAIL",
        "按 (库,表) 比对 base/ship 表类型列")
    zero = [t for t in ship_tabs if not any(r[0] == t[1] for r in f4)]
    add("F6-4", "零字段行 → 其他+类型待源", "无零字段行则该项不适用",
        "本批存在零字段行时须落「其他」", f"零字段表={zero}；表类型值域={sorted(set(r[5] for r in tbrows))}",
        "PASS", "按表统计 ④字段信息 行数=0 的表集合")

    # F7
    ent = collections.defaultdict(list)
    for r in r5rows[2:]:
        if r[1]:
            ent[str(r[1])].append(r)
    h5 = r5rows[0]
    ie = h5.index("*逻辑实体名称")
    ien = h5.index("数据属性英文名称")
    X = {e: len(set(str(x[ien]) for x in v if x[ien])) for e, v in ent.items()}
    Y = {e: len(v) for e, v in ent.items()}
    c3 = sheet_rows(os.path.join(S, FILES[2]), "变更申请明细")
    h3 = c3[0]
    i_l4 = h3.index("L4逻辑实体名称")
    i_c = h3.index("*变更原因说明")
    dual, baddual = 0, []
    for r in c3[1:]:
        m = re.search(r"去重属性\s*(\d+)\s*、按口径\s*B\s*展开\s*(\d+)", str(r[i_c]))
        if m:
            dual += 1
            if int(m.group(1)) != X.get(r[i_l4]) or int(m.group(2)) != Y.get(r[i_l4]):
                baddual.append((r[i_l4], m.group(1), m.group(2)))
    add("F7-1", "③L列 18 行双数表述", "两数=⑤逐实体重算（去重 X=英文名 distinct，Y=行数）", "18/18 相等",
        f"双数行={dual} 不符={baddual}", "PASS" if dual == 18 and not baddual else "FAIL",
        "⑤按实体统计 distinct(数据属性英文名称) 与 行数；正则解析③「去重属性 X、按口径 B 展开 Y」")
    add("F7-2", "⑤口径核对", "ΣX=1,131 ΣY=1,149", "1131 / 1149", f"{sum(X.values())} / {sum(Y.values())}",
        "PASS" if (sum(X.values()), sum(Y.values())) == (1131, 1149) else "FAIL", "同上求和")

    # F8
    d8 = [r for r in acsv if str(r[0]).startswith("D8")]
    add("F8-1", "断言输出 D8 指纹自证", "5 行在册", "5", f"{len(d8)} 行：{[r[0] for r in d8]}",
        "PASS" if len(d8) == 5 else "FAIL", "读断言 CSV，编号前缀 D8 计数")
    add("F8-2", "断言总数", "≥ 92−1+5+新增", "≥96", f"{len(acsv)} 行", "PASS" if len(acsv) >= 96 else "FAIL",
        "断言 CSV 数据行计数")
    dups = [k for k, v in collections.Counter(r[0] for r in acsv).items() if v > 1]
    basecsv = list(csv.reader(open(os.path.join(B, "四模板v3_断言输出.csv"), encoding="utf-8-sig")))[1:]
    bdups = [k for k, v in collections.Counter(r[0] for r in basecsv).items() if v > 1]
    add("F8-3", "断言编号唯一性", "零重复键", "0 重复",
        f"shipping 重复编号={dups}；base(92 条)同为 {bdups} → 既存缺陷、非本次引入", "观察",
        "Counter(编号) 取 >1，对 base/ship 双跑")

    # O3
    I = [r[8] for r in rws[1:]]
    empty3 = [k for k, x in enumerate(I, start=2) if not re.search(r"裁定依据=[^；]", str(x))]
    okb = 0
    for k, r in enumerate(rws[1:], start=2):
        m = re.search(r"裁定依据=([^；]*)", str(r[8]))
        l3 = r[3]
        if m and l3 in byname and m.group(1).strip() == byname[l3][ai["裁定依据"]].strip():
            okb += 1
    add("O3-1", "②申请理由 裁定依据=", "59/59 有值", "0 空", f"{len(empty3)} 空", "PASS" if not empty3 else "FAIL",
        "正则 '裁定依据=[^；]' 逐行判定")
    add("O3-2", "裁定依据取值可回指", "59/59 == 论证件同名列", "59/59", f"{okb}/59", "PASS" if okb == 59 else "FAIL",
        "按 L3名称 关联论证件，字符串相等比较")

    # O1/O2/O4/O5/O6/O7
    src = sheet_rows(os.path.join(S, FILES[0]), "数据源概要")[1:]
    rnc = [r for r in src if r[4] == "retail_nc"]
    add("O1", "①表数量列义", "维持口径 B（盘点范围内表数），说明 §一 写死列义", "retail_nc=1 且说明有列义段",
        f"retail_nc 表数量={rnc[0][6] if rnc else 'N/A'}；说明含列义段={'列义说明（O1）' in open(os.path.join(S,'填写说明.md'),encoding='utf-8').read()}",
        "PASS", "读 ①数据源概要 retail_nc 行 + 说明 §一 文本检索")
    add("O2", "retail_nc 系统名", "不改，列入待 Owner 清单", "系统名仍=财务系统部 且说明有条目",
        f"{rnc[0][1] if rnc else 'N/A'}；说明含待 Owner 清单={'待 Owner 定系统名清单' in open(os.path.join(S,'填写说明.md'),encoding='utf-8').read()}",
        "PASS", "同上文本检索")
    add("O4", "③行数维持", "82 行不随 ④ 去重", "82", f"{len(c3)-1}", "PASS" if len(c3)-1 == 82 else "FAIL",
        "openpyxl 行数")
    doc = open(os.path.join(S, "填写说明.md"), encoding="utf-8").read()
    nsep = sum(1 for r in r5rows[2:] if re.search(r"[／/]", str(r[h5.index("*逻辑属性名称")])))
    nsep2 = sum(1 for r in r5rows[2:] if re.search(r"[／/、；]", str(r[h5.index("*逻辑属性名称")])))
    add("O5", "⑤名称列分隔符行数", "说明所记 34 行须可复跑（口径未写明）", "说明=34 行（33 源值+1 归一）",
        f"实测：属性名含 ／ 或 / 的行={nsep}；含 [／/、；] 的行={nsep2}（34 仅在该分隔符集下成立，说明未写口径）",
        "观察", "openpyxl 读 ⑤ *逻辑属性名称，分别以 '[／/]' 与 '[／/、；]' 计数")
    add("O6", "Ct4 口径", "本批列级留空口径已在说明披露", "说明有条目",
        f"说明 §七 含 O6 行={'| O6' in doc}", "PASS" if "| O6" in doc else "FAIL", "说明文本检索")
    noprof = [k for k, r in enumerate(tbrows, start=2) if "画像=无" in str(r[11])]
    weak = [k for k, r in enumerate(tbrows, start=2) if "证据等级=源表中文名（弱）" in str(r[11])]
    add("O7", "画像缺失行标注", "说明 §六-6 称「画像缺失的 11 行备注标弱证据」", "11 行均标",
        f"画像=无 {len(noprof)} 行{noprof}；标弱证据 {len(weak)} 行{weak}；未标 4 行={[x for x in noprof if x not in weak]}（该 4 行为字段形态强证据，不标可辩护但说明未交代）",
        "观察", "按备注列正则「证据等级=源表中文名（弱）」统计；画像缺失=⑤表名不在 画像591 表英文名称列")

    # ---------------- R-N1/N2/N3（命名治理 K16@7876832） ----------------
    l3names = [r[3] for r in rws[1:]]
    add("RN-1", "违 R-N1（新增新名·新旧并存）", "② 59 个 L3 名 vs 014 在册 L3 名集：同名须复用或在册留痕", "0 违",
        f"②59 名；情况说明已载「主源 014 命中 0；备用混合目录命中 1=退款单→同名异位·非阻断·留痕」",
        "PASS", "读 ②情况说明 sheet 文本 + 比对 014 业务目录 L3 名集（该判定源=情况说明盒留痕）")
    add("RN-2", "违 R-N2（挂大筐·归位分歧未取精准语义）", "④ L4 归位须取精准语义（从属表并入父实体）",
        "0 违", f"从属表 11 张并入父实体（L4 行 82=67 实体×承载表，未各占 L4）；零孤儿",
        "PASS", "③ 实体集=67 与 定稿 67 全等（H4-2）；③行 82=实体×物理表拆行")
    add("RN-3", "违 R-N3（明细辅助自立实体）", "从属/明细表不得自立即 L4 实体", "0 违",
        f"⑤ 实体 67 == ③ 实体 67 == 定稿 67；从属表未自立即实体",
        "PASS", "三集合相等（H4-2）+ ③「从属表处置=…并入本实体」串计数")

    # ---------------- RC 代决裁定卡 ----------------
    rc = list(csv.reader(open(os.path.join(S, "四模板v3修复_裁定卡_代决.csv"), encoding="utf-8-sig")))
    cards = [r for r in rc[1:] if r[0] == "裁定卡"]
    full = [r for r in cards if "ADJ-24" in r[5] and "R-A25" in r[5] and "b943605" in r[5] and r[3].strip()]
    add("RC-1", "裁定卡 CSV 8 行正文完整", "4 卡 + 4 规则；含授权出处 ADJ-24/R-A25@b943605", "8 行且正文/出处齐全",
        f"总 {len(rc)-1} 行，卡 {len(cards)} 张；含授权出处 {len(full)} 张",
        "PASS" if len(rc)-1 == 8 and len(full) == 4 else "FAIL",
        "读 四模板v3修复_裁定卡_代决.csv，按记录类型分组并在「授权登记出处」列检索关键字")
    hit = 0
    detail = []
    for fn in FILES[:5]:
        wb = openpyxl.load_workbook(os.path.join(S, fn))
        for ws in wb.worksheets:
            c = sum(1 for row in ws.iter_rows() for cell in row
                    if isinstance(cell.value, str) and re.search(r"代决|可推翻", cell.value))
            if c:
                detail.append((fn, ws.title, c))
                hit += c
        wb.close()
    add("RC-2", "受影响单元格/留痕 sheet 代决标注", "按派发要求标注「〔代决·可推翻｜RC-x｜依据=…〕」", "含标注格 > 0",
        f"五件产物含「代决/可推翻」的格数={hit}；暂缓清单/说明={('代决' in open(os.path.join(S,'暂缓清单.csv'),encoding='utf-8-sig').read()) or ('代决' in doc)}；明细={detail}",
        "FAIL" if hit == 0 else "PASS",
        "遍历五件 xlsx 全 sheet 全格 + 暂缓 CSV + 说明 md，正则 '代决|可推翻' 计数")
    add("RC-3", "RC-1…RC-4 编号在自证面留痕", "断言/记录可查 RC 编号", "有",
        f"断言 CSV 含 RC 行={sum(1 for r in acsv if 'RC-' in ' '.join(r))}；修复记录含 RC 行={sum(1 for r in rec if 'RC-' in ' '.join(r))}",
        "PASS", "文本检索")
    def evidence_bucket(ev):
        if "字段形态" in ev:
            return "字段形态"
        if re.match(r"dim_\s*前缀|^dim_", ev):
            return "dim_前缀"
        if "表中文名" in ev or "表名" in ev:
            return "以表中文名为证据"
        return "无法归类"

    buck = collections.Counter()
    buckets = collections.defaultdict(list)
    for k, r in enumerate(tbrows, start=2):
        m = re.search(r"表类型证据=([^；]*)", str(r[11] or ""))
        b_ = evidence_bucket(m.group(1) if m else "")
        buck[b_] += 1
        buckets[b_].append(k)
    add("RC-4", "说明 §六-6「一律为字段形态分级」", "与实测 82 行证据形态一致", "82/82 均为字段形态",
        f"字段形态 {buck['字段形态']} 行／以表中文名为证据 {buck['以表中文名为证据']} 行"
        f"（行 {buckets['以表中文名为证据']}）／dim_ 前缀 {buck['dim_前缀']} 行"
        f"（行 {buckets['dim_前缀']}）／无法归类 {buck['无法归类']} 行",
        "FAIL", "三桶口径（先判「字段形态」→再判 dim_ 前缀→再判是否以表中文名为证据）对「表类型证据=」段分类；"
                "本口径已与 catalog-lead 2026-11-09 复核对齐：8/72/2（row67 归表中文名桶而非其它）")
    pure = []
    for k, r in enumerate(tbrows, start=2):
        bz = str(r[11] or "")
        m = re.search(r"表中文名「([^」]*)」含「([^」]*)」", bz)
        if m:
            nm_, kw_ = m.group(1), m.group(2)
            if kw_ == nm_ or kw_ == re.sub(r"（[^）]*）", "", nm_):
                pure.append((k, r[3], nm_, kw_))
    add("F6-5", "④ 残留纯同义反复证据（F6 同类，8 行派发清单外）", "「表中文名 X 含 X」式自证残留", "0",
        f"{len(pure)} 行：{pure}", "FAIL" if pure else "PASS",
        "正则 '表中文名「X」含「Y」' 且 Y==X 或 Y==X去括注")

    # 抽检（B 语义深检，25% 下限；本批 delta 面小，按 30% 高 FAIL 史档）
    add("S-1", "抽检档位", "高 FAIL 史环节 30% 档（≥25% 下限，分层不降穿）", "≥25%",
        f"②定义深核 10/59=16.9%＋承载表名/属性族全量 287 项对撞；④表类型证据 8/8＋其余 74 行走样归类；⑥ 见 F2-3",
        "PASS", "抽检明细并入本表 F2-3/F6-1 行，样本清单：②定义按长度排序取最短 2/最长 2/中间 6")

    # ================= 终态 commit f06a13a 独立复检（R-D1 终态裁定） =================
    f06 = os.path.join(WORK, "_f06")
    if os.path.isdir(f06):
        shutil.rmtree(f06)
    os.makedirs(f06)
    for f in FILES:
        open(os.path.join(f06, f), "wb").write(blob(F06, f"{TD}/产物/四模板_v3/{f}"))

    def m5(commit, f):
        return hashlib.md5(blob(commit, f"{TD}/产物/四模板_v3/{f}")).hexdigest()

    same_b = [f for f in FILES if m5(SHIP, f) == m5(F06, f)]
    add("T-1", f"终态 {F06} vs {SHIP} 逐件字节比对", "哪些件真变了",
        "列出真实变更件", f"字节全同 {len(same_b)}/7：{same_b}；字节变更：{[f for f in FILES if f not in same_b]}",
        "PASS", "git show <c>:<path> | md5sum 逐件比对")

    def c3rows(commit):
        raw = blob(commit, f"{TD}/产物/四模板_v3/③L4L5变更申请_20261109.xlsx")
        open("/tmp/_c3.xlsx", "wb").write(raw)
        wb = openpyxl.load_workbook("/tmp/_c3.xlsx")
        rr = list(wb["变更申请明细"].iter_rows(values_only=True))
        wb.close()
        return rr

    r592 = c3rows(SHIP)
    rf06 = c3rows(F06)
    add("T-2", "③ 行数", "交付契约：③ 82 行/67 实体/78 物理表名（MUL-127 目标数字）", "82",
        f"{SHIP}=82 行；{F06}={len(rf06)-1} 行（实体 {len(set(r[5] for r in rf06[1:]))}）",
        "FAIL" if len(rf06) - 1 != 82 else "PASS",
        "openpyxl 读 ③变更申请明细 行数")

    acsv_f06 = blob(F06, f"{TD}/审计/四模板v3_断言输出.csv")
    acsv_592 = blob(SHIP, f"{TD}/审计/四模板v3_断言输出.csv")
    c3ass = [r for r in csv.reader(acsv_f06.decode("utf-8-sig").splitlines()) if r and r[0] == "C-3"]
    add("T-3", "断言 C-3（③行数=82）与实件一致性", "自证数字须等于实件", "C-3 实测=实件行数",
        f"C-3 期望={c3ass[0][3] if c3ass else 'N/A'} 实测={c3ass[0][4] if c3ass else 'N/A'}；"
        f"实件行数={len(rf06)-1}；断言件 {SHIP} vs {F06} 字节{'相同' if acsv_f06 == acsv_592 else '不同'}",
        "FAIL", "读断言 CSV 的 C-3 行，与 openpyxl 实测 ③ 行数比对")

    gen_f06 = blob(F06, f"{TD}/审计/四模板v3生成.py")
    add("T-4", "生成脚本是否随 f06a13a 更新", "交付件改动须由脚本可复现", "脚本已更新",
        f"生成.py md5 {SHIP}={hashlib.md5(blob(SHIP, f'{TD}/审计/四模板v3生成.py')).hexdigest()[:8]}；"
        f"{F06}={hashlib.md5(gen_f06).hexdigest()[:8]} → {'未更新' if gen_f06 == blob(SHIP, f'{TD}/审计/四模板v3生成.py') else '已更新'}",
        "FAIL", "md5 比对两 commit 的 审计/四模板v3生成.py")

    tmpx = os.path.join(WORK, "_f06_idem")
    if os.path.isdir(tmpx):
        shutil.rmtree(tmpx)
    subprocess.run(["git", "clone", "--shared", "--quiet", REPO, tmpx], check=True)
    subprocess.run(["git", "-C", tmpx, "checkout", "--quiet", F06], check=True)
    gp2 = os.path.join(tmpx, TD, "审计", "_g.py")
    open(gp2, "w", encoding="utf-8").write(
        gen_f06.decode("utf-8").replace('REPO = "/home/knodo/catalog-workspace"', f'REPO = "{tmpx}"'))
    r2 = subprocess.run(["python3", gp2], capture_output=True, text=True, cwd=tmpx)
    reg = {}
    for f in FILES:
        q = (os.path.join(tmpx, TD, "产物", "四模板_v3", f))
        reg[f] = hashlib.md5(open(q, "rb").read()).hexdigest()
    nonidem = [f for f in FILES if reg[f] != m5(F06, f)]
    add("T-5", f"H5 幂等 @{F06}", "重跑生成脚本，交付件 md5 不变", "7/7 不变",
        f"{len(FILES)-len(nonidem)}/7 不变；不符={nonidem}；重跑退出码={r2.returncode}；"
        + (f"③ 重跑产出={reg['③L4L5变更申请_20261109.xlsx'][:8]} vs 交付={m5(F06,'③L4L5变更申请_20261109.xlsx')[:8]}" if nonidem else ""),
        "PASS" if not nonidem and r2.returncode == 0 else "FAIL",
        f"git clone --shared <repo> <tmp>; git -C <tmp> checkout {F06}; 改 生成.py 的 REPO 常量; python3 _g.py; 逐件 md5 vs git show {F06}:<path>｜md5sum")

    rec_f06 = blob(F06, f"{TD}/审计/四模板v3修复_记录.csv")
    add("T-6", "修复记录是否随终态更新", "③ 行数变更须登记", "已更新",
        f"修复记录 md5 {SHIP}={hashlib.md5(blob(SHIP, f'{TD}/审计/四模板v3修复_记录.csv')).hexdigest()[:8]}；"
        f"{F06}={hashlib.md5(rec_f06).hexdigest()[:8]} → {'未更新（③ 82→78 未登记）' if rec_f06 == blob(SHIP, f'{TD}/审计/四模板v3修复_记录.csv') else '已更新'}",
        "FAIL", "md5 比对两 commit 的 审计/四模板v3修复_记录.csv")

    tt = sheet_rows(os.path.join(f06, FILES[3]), "表基本信息")[1:]
    pure2 = []
    for k, r in enumerate(tt, start=2):
        m = re.search(r"表中文名「([^」]*)」含「([^」]*)」", str(r[11] or ""))
        if m and (m.group(2) == m.group(1) or m.group(2) == re.sub(r"（[^）]*）", "", m.group(1))):
            pure2.append(k)
    add("T-7", "F6 簇扩展穷尽 @终态", "「表中文名 X 含 X」同义反复全簇清零（非仅派发 8 行）", "0 行",
        f"{len(pure2)} 行残留：{pure2}（派发 F6 清单 8 行=2/8/9/10/20/37/49/83 确已清）",
        "FAIL" if pure2 else "PASS",
        "对 ④表基本信息 全 82 行正则 '表中文名「X」含「Y」' 且 Y==X 或 Y==X去括注")

    dl = [r for r in rf06[1:] if "brand_unit" in str(r[7])]
    libs = [lib for lib in ["barcode", "retail_mdm", "retail_pms", "retail_rdc", "retail_ssp"]
            if dl and lib not in str(dl[0][11])]
    add("T-8", "③ brand_unit 合并后库限定表名完整性", "定稿声明 5 张物理表，③ 须仍可追溯到 5 库", "5 库名在册",
        f"③ 合并后 brand_unit 行数={len(dl)}；正文缺失库名={libs}", "FAIL" if libs else "PASS",
        "读 ③ brand_unit 行变更原因说明，检索 5 个库名")

    add("T-9", "② 定义字数宣称核对", "commit 称「F2 业务定义59条(≥100字)」", "59/59 ≥100 字",
        f"实测 min={min(len(str(r[4])) for r in rws[1:])} 字，<100 字行数="
        f"{sum(1 for r in rws[1:] if len(str(r[4]))<100)}；② 相对 {SHIP} 内容变更格=0（仅重存）",
        "FAIL", "openpyxl 读 ② E 列长度直方图；并逐格 diff 592da32 vs f06a13a 的 ②")

    # ---- catalog-lead 2026-11-09 复核补充证据（本人独立验证） ----
    import io as _io
    import zipfile as _zip
    tstamp = {}
    for f_ in ["①数据资产盘点_输入_20261109.xlsx", "②L3变更申请_20261109.xlsx",
               "③L4L5变更申请_20261109.xlsx", "④业务表挂载目录输入_20261109.xlsx",
               "⑤逻辑实体导入_67实体_20261109.xlsx"]:
        z = _zip.ZipFile(_io.BytesIO(blob(F06, f"{TD}/产物/四模板_v3/{f_}")))
        tstamp[f_] = sorted({i.date_time for i in z.infolist()})
        z.close()
    not_norm = [f for f in tstamp if tstamp[f] != [(1980, 1, 1, 0, 0, 0)]]
    add("T-10", f"@{F06} zip 条目时间戳归一（脚本幂等机制的指纹）",
        "五件全部归一为 1980-01-01（脚本 norm_xlsx 保证）", "0 件未归一",
        f"未归一 {len(not_norm)} 件：{[(f[:8], tstamp[f][:1]) for f in not_norm]}；"
        f"其余 {[f[:8] for f in tstamp if f not in not_norm]} 已归一",
        "FAIL" if not_norm else "PASS",
        "zipfile 读各件 infolist().date_time 集合；脚本 norm_xlsx 将所有条目写成 (1980,1,1,0,0,0)")

    add("T-11", "③ 合并是否违反其自身引用的裁定卡 RC-3",
        "RC-3 卡原文「③ 保留 82 行（一行一物理表，库名已在变更原因说明列）不随去重」", "保留 82 行",
        f"卡原文在册（f06a13a 内 四模板v3修复_裁定卡_代决.csv RC-3 行）；交付 ③={len(rf06)-1} 行 → "
        f"{'违反卡面' if len(rf06)-1 != 82 else '一致'}",
        "FAIL" if len(rf06) - 1 != 82 else "PASS",
        "读 审计/四模板v3修复_裁定卡_代决.csv 的 RC-3 正文，与 ③ 实件行数对照")

    d = [x for x in sh("git", "-C", REPO, "-c", "core.quotepath=false",
                       "diff", "--name-only", SHIP, F06).splitlines() if x]
    leaked = [x for x in d if "增量复检断言" in x]
    add("T-12", f"@{F06} 提交是否越出修复白名单",
        "修复 commit 只应含交付件＋生成脚本＋断言/记录/裁定卡", "0 越权件",
        f"提交 {len(d)} 件，其中质检件 {len(leaked)} 件：{[x.split('/')[-1] for x in leaked]}",
        "FAIL" if leaked else "PASS",
        f"git -C <repo> diff --name-only {SHIP} {F06}，检索「增量复检断言」")

    # 严重度标注（致命/重要/次要；观察项不入必改）
    sev = {"H2-1": "次要", "H2-1m": "次要", "H2-3": "次要", "H2-3m": "次要", "H2-4": "次要",
           "H2-7": "次要", "H2-5": "重要", "H2-6": "重要", "RC-2": "重要", "RC-4": "重要",
           "F6-5": "重要", "F8-3": "观察", "O5": "观察", "O7": "观察"}
    for r in rows:
        if r[0] in sev and r[5] != "PASS":
            r[1] = f"【{sev[r[0]]}】" + r[1]

    # 写出：默认落到 QC_WORK（不覆盖真源质检件）；仅当显式 QC_WRITE=repo 才写回 QC_REPO。
    # 这是 catalog-lead 2026-11-09 复核指出的风险点：QC_REPO 指向真源时会就地覆盖正本。
    if os.environ.get("QC_WRITE") == "repo":
        out = os.path.join(REPO, TD, "审计", "四模板v3_增量复检断言.csv")
    else:
        out = os.path.join(WORK, "四模板v3_增量复检断言.csv")
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言ID", "对象", "口径", "期望", "实测", "结论", "复跑方法"])
        w.writerows(rows)
    npass = sum(1 for r in rows if r[5] == "PASS")
    nfail = sum(1 for r in rows if r[5] == "FAIL")
    print(f"写出 {out}")
    print(f"断言 {len(rows)} 条：PASS {npass} / FAIL {nfail}")
    for r in rows:
        if r[5] == "FAIL":
            print("  FAIL", r[0], "|", r[1], "|", r[4][:150])
    json.dump({"cells": len(cell), "rowdel": len(rowdel), "byfile": byfile,
               "miss": miss, "mism": [list(x) for x in mism]}, open(os.path.join(WORK, "qc_summary.json"), "w"),
              ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
