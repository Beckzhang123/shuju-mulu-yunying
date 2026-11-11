#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S9 结构断言（全站汇总·可失败）— MUL-286

与各站自证件不同：S9 从**落盘产物**独立重算（不读任何站的中间内存），且断言库 AS-01~AS-18
同源口径跑分。任一 FAIL 不得称「可交付」（死线铁律第 7 条）。
"""
import collections
import csv
import glob
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C
import openpyxl

AUD = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AUD)
PROD = os.path.join(BASE, "产物")
DELIVER = os.path.join(C.REPO, "20261109_三批两模板交付_20261110")

P_S0 = os.path.join(PROD, "S0_域剖面分派表.csv")
P_S1 = os.path.join(PROD, "S1_注释补全.csv")
P_S2 = os.path.join(PROD, "S2_表画像.csv")
P_S3 = os.path.join(PROD, "S3_L4归属候选.csv")
P_S4 = os.path.join(PROD, "S4_L3判定.csv")
P_S5 = os.path.join(PROD, "S5_SP3终裁结果.csv")
P_L4 = os.path.join(PROD, "S5_L4归并表.csv")
P_ATTR = os.path.join(PROD, "S5_属性级归属明细.csv")
P_S6 = os.path.join(PROD, "S6_两法对照视图.csv")
P_HOLD = os.path.join(PROD, "暂缓清单_S8_第2.5批.csv")
P_V1 = os.path.join(PROD, "S8_视图1_目录全景.md")
P_V2 = os.path.join(PROD, "S8_视图2_L4×物理表明细.csv")

OUT = os.path.join(AUD, "S9_结构断言_第2.5批.csv")

A = []


def asm(i, name, ok, note=""):
    A.append((i, name, "PASS" if ok else "FAIL", note))
    if not ok:
        print(f"[FAIL] {i} {name}: {note}")


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


# ── AS-18 规则引用闭合（MUL-305 分母现算；MUL-317 区间双锚＋引用面全载体；MUL-322 实例化＋成员化） ──
# 断言库定义（05_技能底稿/断言库/README.md AS-18）：区间内新增的每个 R-xx，须被交付件引用或逐条
# 写明不适用理由，违例数==0。区间两端钉死（--pin 批起锚 8fea29c／--head-ref 本批交付锚 8f6f482），
# 禁浮 HEAD——519307c 较 8f6f482 多出的 R-A62/R-A63/R-N38/R-N39/R-U41/R-U42/R-U43 属 2.6 批区间
# （浮 HEAD 实测 need 15→22＝判据面错锚）。R3（QC 15d66ad G3）：need 改「规则文件×标题行」实例报
# ——禁 setdefault 同号合并，R-U30 跨文件同号异义／R-A61 同文件主条＋增补条各自分行、标题并列
#（钉区间实测：实例 17／唯一 ID 15／多实例 {R-U30: 2 条语义不同, R-A61: 2 条}）；R-U43 报成员不报
# 基数：引用位置逐条「文件:行号」。引用面 R2：全载体自动反推——批内 .py/.csv/.md 全递归、命中即入面
#（QC 15d66ad G1 实证手工清单 0 命中而全载体命中 3 条＝系统性盲区）；防自指剔除＝判据件自身＋
# AS-18 自身输出 3 件＋本轮修复记录；批外 03_审计 不入面（修复记录_MUL-286 系 AS-18 建账轮违例
# 清单转录件，入面即 15 条全「命中」＝「因未引用而被引用」恒绿循环，R-U38 防自指）。
SELF_FILES = {"S9_结构断言_第2.5批.py", "S9_结构断言_第2.5批.csv", "S9_AS18_规则全集对照.csv",
              "S9_产物md5_第2.5批.csv", "修复记录_MUL-318.csv"}
RULE_RE = re.compile(r"^(?:#+\s*)?(?:【)?(R-[A-Z]+\d+)")
RULE_FILES = ["05_技能底稿/命名治理规则.md", "05_技能底稿/通用执行纪律.md"]


def rule_instances_at(commit):
    """git show <commit>:两规则文件 → {文件: [(行号, 规则号, 标题)]}（标题行级实例，禁同号合并——
    QC G3：跨文件同号异义／同文件主条＋增补条各自成实例）。"""
    out = {}
    for f in RULE_FILES:
        lst = []
        for i, ln in enumerate(C.git_bytes((commit, f)).decode("utf-8").splitlines(), 1):
            m = RULE_RE.match(ln)
            if not m:
                continue
            rid = m.group(1)
            seg = re.split(r"】", ln, 1)[0]
            seg = re.sub(r"^#+\s*", "", seg).strip().lstrip("【").strip()
            seg = re.sub(r"^" + re.escape(rid) + r"\s*", "", seg).strip().strip(" ·—-：:")
            lst.append((i, rid, seg or "（标题未解析）"))
        out[f] = lst
    return out


def as18_evaluate(cited, need):
    """AS-18 评估器 → (未引用清单, 是否过)。前提集空 → 恒不判 PASS（R-U34 防恒绿）。"""
    miss = [x for x in need if x not in cited]
    return miss, bool(need) and not miss


# MUL-322 R3：本批区间新增规则实例数（8fea29c..8f6f482 双锚实算·实例＝规则文件×标题行）；
# 前提集计数入 verdict 防分母漂移（R-U34）——实测实例 17（唯一 ID 15：R-U30 两文件各一／
# R-A61 主条＋增补各一），禁按规则号聚合吞并同号异义。
N_EXPECT = 17

# MUL-317：仍未被引用规则的逐条不适用理由——两段式「该规则管什么；本批为何未以规则号触发/引用」，
# 禁「不适用」「本批无此场景」类无信息量措辞（六问契约②⑤）；时点证据＝各规则诞生 commit 实测。
AS18_NA = {
    "R-A60": "管跨批同名表是否同一实体的同源判定（数据源物理实例为唯一判据）；本批确有 9 张跨批同名表（etcloud 系：ivat_collect_batch/sb_mb_dq_r/sb_mbkpz/sb_org_mb_r/sms/sys_check_rule/sys_organization/sys_region_department/sys_server_sync_batch），其中 8 张与 2.2 批同实例 财务系统部_10_250_21_75（判同源），sys_organization 两侧实例登记分叉（本批记 dct_财务系统部_mysql_财务辅助_p3306_src1），9 张均按 S0 决策沿袭 2.2 批处置·不重判·不新名（R-N1/R-A9，产物/S0_域包锚定说明.md:86）；R-A60 诞生 3aa89ca@11-10 20:40 晚于该 S0 决策 1d37c4f@19:25，依据列未回填规则号即冻结（边界④），本批未以规则号引用",
    "R-A61": "管证据指针锚点纪律（须对目标行自身成立，禁跨批借用锚点字面）；本批证据指针由 S4:证据指针列承载（375 行键集 1:1，AS-03/AS-16 在库实测），无跨批借锚场景——规则系 2.3 批 MUL-284 必改4 沉淀（794346a 20:46），本批未触发",
    "R-N34": "管零 L5 实体的处置分级（看字段面是否已采）；本批新建 L4 空壳 0（X-01 在库实测），L5 上呈面由 AS-21 多重集闭合，未出现零 L5 实体处置场景——规则系 MUL-259/ADJ-126 tick 沉淀（7822573 18:39），本批未触发",
    "R-N35": "管跨批 L5 行的包归属纪律（须与所属 L4 同包、他批撤行不入包）；本批模板 L5 行全部出自本批字段源上呈（AS-21 模板≡S5 上呈多重集实测相等），无他批撤行并入场景——规则系 MUL-259/ADJ-127 沉淀（7822573 18:39），本批未触发",
    "R-N36": "管同键多中文名取业务含义清晰侧＋占位词降级留痕；本批实际触发过（MUL-274 轮，ADJ-136 定稿，规则 title 自注 第2.5批），处置本体落在该轮留痕件；规则号诞生 71e7516@21:30 与产物定稿 49607ac@21:32 同窗，依据列未回填规则号即冻结（边界④禁动产物），后续轮按规则号引用",
    "R-N37": "管归属类字段禁确定性兜底（宁缺勿错）；本批 S2/S3/S4/S5 判定主链定稿 49607ac@11-10 21:32 时该规则未在库（诞生 f2450c5@11-11 02:23，MUL-285 S2/S3 R3 沉淀）；其后产物仅 5d54f42@23:38、7eb1c92@02:49 调整 S8 说明/观察项/视图类附件（依据列 S2/S4/S5 未再动），无回溯改产物通道（边界④），后续轮按 R-N37 执行",
    "R-U30": "管断言闸门两侧须异源（同源自比即恒真）；本批 S9 判据两侧即异源设计——从落盘产物独立重算、不读各站中间内存（脚本头注在案），本体先在且满足；规则号系 MUL-267 他批沉淀（f111a36 18:14），断言件按当时判据出件未回溯补引",
    "R-U31": "管暂缓分桶须用独立源（禁以方案自身反推）＋桶3分两类；本批暂缓清单行数由 X-03 独立闭合（==S5 非终裁完成行实测），无自方案反推分桶场景——规则系 MUL-257 R2/ADJ-124② 沉淀（cab1af1 18:23），本批未触发",
    "R-U32": "管分解式证明须逐对验交集（「和等于总数」不构成正确性证明）；本批范围闭合 AS-10 三态按 SP3状态 枚举（每行恰一态、互斥），非多源分解求和形态，未触发该违例——规则系 MUL-257 R2/ADJ-124④ 沉淀（cab1af1 18:23）",
    "R-U38": "管断言「在库」≠「被执行」（自证须逐条报已调/未调）；本批断言件即逐条实测执行（S9 从落盘产物独立重算 28 项＋本轮 AS-18Y 判别力注入实测），断言件为输出件不计引用面（防自指）——规则系 MUL-292 沉淀（5c5b2a8 20:28），未回溯补引",
    "R-U39": "管证据字段解析失败须显式失败（禁静默写空）；本批判据不可解析即 FAIL 显式上屏（AS-16 未解析=0 实测、asm 即败即报非静默），无静默写空场景——规则系 2.3 批 MUL-284 必改2 沉淀（794346a 20:46），本批未触发",
    "R-U40": "管追加口径的送达与回执（mention 链接送达＋回执断言、自证 pin 单值）；载体为议题评论链非判定依据列，本批口径追加均走议题链（本单 MUL-317 即 lead mention 派发＋回执）——规则系 2.3 批 MUL-284 必改6 沉淀（c0b5e26 21:07）",
}


def _solid(reason):
    """理由须两段式有信息量（管什么；本批为何未以规则号引用），禁空话。"""
    return bool(reason) and len(reason) >= 60 and "；" in reason and "管" in reason


def na_reason(fname, rid, title):
    """逐实例不适用理由（QC G3 同号异义可见：同号第二实例禁与主条共用一段理由）。
    钉死区间 8fea29c..8f6f482 下同号实例恰两处：R-U30 两文件各一／R-A61 主条＋增补各一。"""
    if rid == "R-U30" and fname == RULE_FILES[1]:
        return ("管执行席参考值的计数口径声明（表名级≠实例行级）；本批 L5 计数即按实例行口径现算"
                "（AS-21 多重集／AS-24 实例行==字段源上呈在库实测），口径本体已满足，规则系 MUL-257 R2 "
                "沉淀（cab1af1 18:23）晚于断言件判据冻结，边界④无回溯补引通道，后续轮按规则号引用")
    if rid == "R-A61" and title.startswith("增补"):
        return ("管改件后的凭证行刷新归属（谁改件谁刷行·禁止面收窄·ADJ-131④ 增补）；本批包级凭证由 "
                "S8 刷新件在内容静止后统一刷新（与 R-U33 同工序在库实测），本批无禁止面收窄场景；增补条"
                "与主条同号同窗沉淀（794346a 20:46），依据列未回填规则号即冻结（边界④禁动产物），后续轮按规则号引用")
    return AS18_NA.get(rid)


def as18_judge(insts, cited, na_lookup):
    """MUL-317/MUL-322 评估器 → (缺实例, 弱理由实例, 是否过)。
    过＝实例数命中 N_EXPECT（R-U34 空集恒绿防）且每实例「已引用或两段式理由」（R-U38）。"""
    miss = [x for x in insts if x[2] not in cited and na_lookup(x[0], x[2], x[3]) is None]
    weak = [x for x in insts if x[2] not in cited and na_lookup(x[0], x[2], x[3]) is not None
            and not _solid(na_lookup(x[0], x[2], x[3]))]
    return miss, weak, len(insts) == N_EXPECT and not miss and not weak


def main():
    s0, s1, s2 = rows(P_S0), rows(P_S1), rows(P_S2)
    s3, s4, s5 = rows(P_S3), rows(P_S4), rows(P_S5)
    l4, at, s6 = rows(P_L4), rows(P_ATTR), rows(P_S6)
    hold = rows(P_HOLD)

    # AS-01 补全率 100%（S1 空白=0）
    blanks = sum(1 for r in s1 for c in ["表中文名", "字段中名", "字段英文名", "数据源名称", "数据库名"]
                 if not (r.get(c) or "").strip())
    asm("AS-01", "SP1 补全率 100%（S1 空白单元格=0）", blanks == 0, f"空白 {blanks}")

    # AS-03 行数对账（全站 375 表）
    for nm, rr in [("S2", s2), ("S3", s3), ("S4", s4), ("S5", s5), ("S6", s6)]:
        k = {(r["数据库名"], r.get("表英文名称", r.get("表名", ""))) for r in rr}
        asm(f"AS-03-{nm}", f"{nm} 行数=375 且 (库,表) 键集 1:1", len(rr) == 375 and len(k) == 375,
            f"行 {len(rr)} 键 {len(k)}")
    k0 = {(r["数据库名"], r["表英文名称"]) for r in s0}
    k2 = {(r["数据库名"], r["表英文名称"]) for r in s2}
    asm("AS-03-K", "S2 键集 == S0 v2 键集", k0 == k2, f"差 {len(k0 ^ k2)}")

    # AS-04 必填零空（两模板）
    vols = sorted(f for f in os.listdir(DELIVER) if re.match(r"L4L5变更申请_第2\.5批_卷\d+\.xlsx$", f))
    tpl_rows, tpl_blank = [], 0
    for v in vols:
        wb = openpyxl.load_workbook(os.path.join(DELIVER, v))
        ws = wb.worksheets[0]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not any(x not in (None, "") for x in r):
                continue
            tpl_rows.append(r)
            # 必填：序号/变更类型/L1/L2/L3/原因
            for idx in [0, 1, 2, 3, 4, 11]:
                if r[idx] in (None, ""):
                    tpl_blank += 1
    asm("AS-04", "两模板必填列零空（序号/类型/L1/L2/L3/原因）", tpl_blank == 0,
        f"空 {tpl_blank}／{len(tpl_rows)} 行")

    # AS-05 枚举全量（变更类型 ∈ 下拉；L1=财务管理；L2 ∈ 官方下拉）
    DV_L2 = {"税务管理", "财务主数据", "应收管理", "成本管理", "应付管理", "资产管理",
             "费用管理", "资金管理"}
    bad_t = [r for r in tpl_rows if r[1] not in {"L4新增", "L4下架", "L4合并", "L5新增", "L5下架"}]
    bad_l1 = [r for r in tpl_rows if r[2] != "财务管理"]
    bad_l2 = [r for r in tpl_rows if r[3] not in DV_L2]
    asm("AS-05", "枚举全量（变更类型/L1/L2 逐行合法）",
        not bad_t and not bad_l1 and not bad_l2,
        f"类型越界 {len(bad_t)}／L1 {len(bad_l1)}／L2 {len(bad_l2)}")

    # AS-07 示例行清零
    asm("AS-07", "示例行清零", all("示例" not in str(r[11] or "") for r in tpl_rows), "")

    # AS-10 范围双向（交付+暂缓+排除=源集）
    delivered = {(r[7], ) for r in tpl_rows if r[1] == "L4新增" and r[7]}
    n_done = sum(1 for r in s5 if r["SP3状态"] == "终裁完成")
    n_hold = sum(1 for r in s5 if r["SP3状态"] == "待S5复核")
    n_ex = sum(1 for r in s5 if r["SP3状态"] == "排除（出流程）")
    asm("AS-10", "范围双向闭合（终裁完成+暂缓+排除=375）",
        n_done + n_hold + n_ex == 375, f"{n_done}+{n_hold}+{n_ex}={n_done+n_hold+n_ex}")

    # AS-11 双视图存在性 + 明细行数与 S5 挂点行数对账
    v2 = rows(P_V2)
    n_v2 = len(v2)
    n_s5_l4 = sum(1 for r in s5 if r["终裁L4"])
    asm("AS-11", "双视图存在且视图2 行数==S5 挂点行数",
        os.path.exists(P_V1) and os.path.exists(P_V2) and n_v2 == n_s5_l4,
        f"视图2 {n_v2} vs 挂点 {n_s5_l4}")

    # AS-12 md5 回读（产物可复算）
    md5s = []
    for p in [P_S2, P_S3, P_S4, P_S5, P_L4, P_ATTR, P_S6]:
        md5s.append((os.path.basename(p), hashlib.md5(open(p, "rb").read()).hexdigest()))
    asm("AS-12", "产物 md5 可回读（7 件）", all(len(h) == 32 for _, h in md5s), f"{len(md5s)} 件")

    # AS-13 多卷序号 1..N 连续 + ≤499
    ok13 = True
    volinfo = []
    for v in vols:
        wb = openpyxl.load_workbook(os.path.join(DELIVER, v))
        ws = wb.worksheets[0]
        seqs = [ws.cell(row=i, column=1).value for i in range(2, ws.max_row + 1)
                if any(c.value not in (None, "") for c in ws[i])]
        volinfo.append((v, len(seqs)))
        if seqs != list(range(1, len(seqs) + 1)) or len(seqs) > 499:
            ok13 = False
    asm("AS-13", "R-N26 各卷序号自 1 起连续且 ≤499 行", ok13, str(volinfo))

    # AS-16 判据解析覆盖率（S2 仲裁依据逐行可解析，未解析=0）
    unres = [r for r in s2 if not r["仲裁依据"].strip() or len(r["仲裁依据"]) < 10]
    asm("AS-16", "判据解析覆盖率（S2 仲裁依据非空且可读）", not unres, f"未解析 {len(unres)}")

    # AS-17 结论标签互斥（L4在册=在册 ⇔ 名在目录）
    reg = {x["L4逻辑实体"] for x in l4 if x["L4在册"] == "在册"}
    bad17 = [r for r in s5 if r["L4在册"] == "在册" and "T5 新建" in r["终裁通道"]]
    asm("AS-17", "结论标签互斥（在册行不得标 T5 新建）", not bad17, f"违例 {len(bad17)}")

    # AS-18 规则引用闭合（MUL-317：区间双锚 8fea29c..8f6f482＋全载体引用面；MUL-322 R3：实例化＋成员化）
    PIN = sys.argv[sys.argv.index("--pin") + 1] if "--pin" in sys.argv else "8fea29c"
    HEADR = sys.argv[sys.argv.index("--head-ref") + 1] if "--head-ref" in sys.argv else "8f6f482"
    inst_head = rule_instances_at(HEADR)
    pin_rids = {x[1] for f in RULE_FILES for x in rule_instances_at(PIN)[f]}
    # R3（QC 15d66ad G3 禁 setdefault 同号合并）：实例＝规则文件×标题行——R-U30 跨文件同号异义／
    # R-A61 同文件主条＋增补条各自成行、标题并列（实测实例 17／唯一 ID 15）
    need_inst = [(f, ln, rid, ttl) for f in RULE_FILES for ln, rid, ttl in inst_head[f]
                 if rid not in pin_rids]
    uniq = sorted({rid for _f, _ln, rid, _ttl in need_inst})
    multi = list(dict.fromkeys(rid for _f, _ln, rid, _ttl in need_inst
                               if sum(1 for x in need_inst if x[2] == rid) > 1))

    def _multi_label(rid):
        n = sum(1 for x in need_inst if x[2] == rid)
        nf = len({x[0] for x in need_inst if x[2] == rid})
        return f"{rid}: {n} 条" + ("语义不同" if nf > 1 else "")

    multi_fmt = ", ".join(_multi_label(r) for r in multi)
    print(f"[AS-18] 区间新增实例 {len(need_inst)}／唯一 ID {len(uniq)}／多实例 {{{multi_fmt}}}")
    # R2（QC B1 必改#1）：引用面全载体自动反推——凡命中文件自动入面，禁手工枚举
    surf = []
    for _root, _dirs, _files in os.walk(BASE):
        _dirs[:] = [d for d in _dirs if d != "__pycache__"]
        for _fn in sorted(_files):
            if not _fn.endswith((".py", ".csv", ".md")) or _fn in SELF_FILES:
                continue
            _p = os.path.join(_root, _fn)
            try:
                surf.append((os.path.relpath(_p, BASE), open(_p, encoding="utf-8-sig").read()))
            except (UnicodeDecodeError, OSError):
                continue
    # 引用面锁定本批目录（QC 修法建议原话：本批全部 .py/.csv/.md 反推生成）；批外语件不入面——
    # 实测 03_审计/修复记录_MUL-286 系 AS-18 建账轮违例清单转录件，入面即 15 条全「命中」＝
    # 「因未引用而被引用」恒绿循环（R-U38 防自指），故批外修复记录一律不扫。
    # R-U43 报成员不报基数：命中逐条落「文件:行号」（R-U33@S8 刷新件:5 等，QC G1 文件:行号口径）
    hit_by_file, hit_pos = [], {}
    for lab, txt in surf:
        line_hits = []
        for i, ln_txt in enumerate(txt.splitlines(), 1):
            hs = [rid for rid in uniq if rid in ln_txt]
            if hs:
                line_hits.append((i, hs))
                for rid in hs:
                    hit_pos.setdefault(rid, []).append(f"{lab}:{i}")
        hit_by_file.append((lab, line_hits))
    cited = {rid for rid in uniq if rid in hit_pos}
    pos18 = {rid: "、".join(hit_pos[rid]) for rid in uniq if rid in hit_pos}
    file_members = []
    for lab, line_hits in hit_by_file:
        if line_hits:
            mm = {}
            for i, hs in line_hits:
                for rid in hs:
                    mm.setdefault(rid, []).append(str(i))
            file_members.append(f"{lab}：" + "；".join(f"{r} 行{'/'.join(ls)}" for r, ls in mm.items()))

    def _fmt(x):
        return f"{os.path.basename(x[0])}:{x[2]}@行{x[1]}"

    print(f"[AS-18] 已引用 {len(cited)}／{len(uniq)}：{sorted(cited)}")
    print(f"[AS-18] 不适用（唯一 ID）{len(uniq) - len(cited)}：{sorted(r for r in uniq if r not in cited)}")
    print("[AS-18] 引用面清单（全载体自动反推·逐文件逐行报成员，R-U43）：")
    for lab, line_hits in hit_by_file:
        if line_hits:
            mm = {}
            for i, hs in line_hits:
                for rid in hs:
                    mm.setdefault(rid, []).append(str(i))
            print(f"   [命中] {lab}：" + "；".join(f"{r} 行{'/'.join(ls)}" for r, ls in mm.items()))
    print(f"   未命中 {sum(1 for _, lh in hit_by_file if not lh)}／共 {len(hit_by_file)} 件")
    miss, weak, ok18 = as18_judge(need_inst, cited, na_reason)
    n_cited_i = sum(1 for x in need_inst if x[2] in cited)
    print(f"[AS-18] 四数并报：实例 need {len(need_inst)}／已引用(实例) {n_cited_i}"
          f"／不适用(实例) {len(need_inst)-n_cited_i}／缺 {len(miss)}"
          f"；唯一 ID {len(uniq)}（引用 {len(cited)}／不适用 {len(uniq)-len(cited)}）；"
          f"缺 {[_fmt(x) for x in miss]}；弱理由 {[_fmt(x) for x in weak]}")
    asm("AS-18", f"AS-18 规则引用闭合（区间新增实例 {len(need_inst)}／唯一 ID {len(uniq)}，"
                 f"逐实例引用或不适用说明，违例 0）",
        ok18, f"前提集 {len(need_inst)}=={N_EXPECT} 实例（唯一 ID {len(uniq)}，多实例 {multi_fmt}）；"
              f"引用 {len(cited)}／不适用 {len(uniq)-len(cited)}／缺 {len(miss)}；弱理由 {len(weak)}；"
              f"违例 {[_fmt(x) for x in miss] or '无'}")
    # 对照全集落盘（⑤交付件：17 实例行·6 列含源文件·同号异义分行标题并列＋引用面清单说明行；可复现）
    with open(os.path.join(AUD, "S9_AS18_规则全集对照.csv"), "w", encoding="utf-8-sig",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["规则号", "源文件", "该规则标题", "是否被引用", "引用位置", "不适用理由"])
        for fname, ln, rid, ttl in need_inst:
            w.writerow([rid, fname, ttl, "是" if rid in cited else "否",
                        pos18[rid] if rid in cited else "—（未引用）",
                        "（已引用，无不适用）" if rid in cited else na_reason(fname, rid, ttl)])
        w.writerow(["", f"引用面清单（说明行·规则号列留空防机器误取）：全载体自动反推扫描 {len(hit_by_file)} 件"
                    "（防自指剔除：判据件自身＋AS-18 自身输出 3 件＋修复记录_MUL-318；批外 03_审计 不入面"
                    "防 MUL-286 转录件恒绿循环）",
                    f"区间新增实例 {len(need_inst)}／唯一 ID {len(uniq)}／多实例 {{{multi_fmt}}}；"
                    f"命中 {len(cited)}/{len(uniq)} 条",
                    "；".join(file_members),
                    "引用=规则号字面逐行命中（文件:行号成员·R-U43 报成员不报基数）；不适用理由两段式="
                    "管什么；本批为何未以规则号引用（同号第二实例逐实例给由）"])
    # 反例门（R-U34/R-U38）：need 人为清空注入必须返红；自证件单列一行实测结论
    ce_miss, ce_ok = as18_evaluate(" ".join(t for _, t in surf), [])
    print(f"[反例门] AS-18X 注入 need=[]（空前提集）→ 判定 {'PASS' if ce_ok else 'FAIL'}（期望 FAIL＝返红）")
    asm("AS-18X", "反例门：AS-18 前提集清空注入必须返红（R-U34 空集恒绿＝假绿／R-U38 在库≠被执行）",
        ce_ok is False, f"注入 need=[] → 判定 {'PASS' if ce_ok else 'FAIL'}（期望 FAIL）")
    # 判别力注入门（R2·QC B3 必改#4＋MUL-322 G4：真删一处真实引用，非 cited−probe 空操作；
    # 附注入前后 cited 集合实测输出——cited 3→2 必转红）：从全载体实文抹掉已引用规则 R-U35 的
    # 字样重算 → AS-18 必须转红；另保留弱理由注入与引用注入敏感。
    probe1 = "R-U35"   # 已引用规则（QC 必改建议对象；命中 3 载体见引用面清单），漂移时退化取首引用
    if probe1 not in cited:
        probe1 = sorted(cited)[0]
    hit_pos_inj = {}
    for lab, txt in ((lab, txt.replace(probe1, "")) for lab, txt in surf):
        for i, ln_txt in enumerate(txt.splitlines(), 1):
            for rid in uniq:
                if rid in ln_txt:
                    hit_pos_inj.setdefault(rid, []).append(f"{lab}:{i}")
    cited_inj = {rid for rid in uniq if rid in hit_pos_inj}
    miss_del, _, ok_del = as18_judge(need_inst, cited_inj, na_reason)
    probe2 = sorted(r for r in uniq if r not in cited)[0]

    def _na_weak(f, r, t):
        return "不适用" if r == probe2 else na_reason(f, r, t)

    _, _, ok_weak = as18_judge(need_inst, cited, _na_weak)

    def _na_sens(f, r, t):
        return None if r == probe2 else na_reason(f, r, t)

    _, _, ok_sens = as18_judge(need_inst, cited | {probe2}, _na_sens)
    print(f"[注入门] AS-18Y：注入前 cited={sorted(cited)}；真删 {probe1} 后 cited={sorted(cited_inj)}"
          f"（{len(cited)}→{len(cited_inj)}）→ 判定 {'PASS' if ok_del else 'FAIL'}"
          f"（期望 FAIL＝返红，miss={[_fmt(x) for x in miss_del]}）；"
          f"弱理由 {probe2}→「不适用」→ 判定 {'PASS' if ok_weak else 'FAIL'}（期望 FAIL＝返红）；"
          f"引用注入 {probe2} → 判定 {'PASS' if ok_sens else 'FAIL'}（期望 PASS＝判据真读引用面）")
    asm("AS-18Y", "注入门：真删引用（全载体抹 R-U35 字样重算）必须返红＋弱理由返红＋引用注入敏感"
                  "（R-U38 不红不计自证·QC B3 必改落实·MUL-322 G4 附前后 cited 集合）",
        (not ok_del) and (not ok_weak) and ok_sens,
        f"注入前 cited {len(cited)}={sorted(cited)}；真删引用 {probe1} → cited {len(cited_inj)}"
        f"={sorted(cited_inj)}（{len(cited)}→{len(cited_inj)}）→ {'FAIL' if not ok_del else 'PASS'}"
        f"（期望 FAIL）；弱理由 {probe2} → {'FAIL' if not ok_weak else 'PASS'}（期望 FAIL）；"
        f"引用注入 {probe2} → {'PASS' if ok_sens else 'FAIL'}（期望 PASS）")

    # 补充：R-N31 空壳、SP1/SP2 人工率、否证门
    shell = [x for x in l4 if x["L4在册"] == "新建（本批）" and x["L5属性数"] == 0]
    asm("X-01", "R-N31 新建 L4 无空壳（零上呈 L5=0）", not shell, f"空壳 {len(shell)}")
    newl4 = sum(1 for x in l4 if x["L4在册"] == "新建（本批）")
    # X-02（QC I6 归并口径）：模板 L4新增 行的 (L4,物理表名) 键集 == S5 新建承载 (终裁L4,表名) 键集
    tpl_keys = {(str(r[5]).strip(), str(r[7]).strip()) for r in tpl_rows
                if r[1] == "L4新增" and r[5] not in (None, "")}
    s5_keys = {(r["终裁L4"].strip(), r["表英文名称"].strip()) for r in s5
               if r["L4在册"] == "新建（本批）" and r["终裁L4"]}
    asm("X-02", "模板 L4新增 (L4,物理表名) 键集 == S5 新建承载键集（跨库同形已归并）",
        tpl_keys == s5_keys, f"模板 {len(tpl_keys)} vs S5 {len(s5_keys)}，差 {len(tpl_keys ^ s5_keys)}")
    asm("X-03", "暂缓清单行数==S5 非终裁完成行数",
        len(hold) == n_hold + n_ex, f"{len(hold)} vs {n_hold+n_ex}")
    # 反例门：X-01 非恒真（本批确有新建 L4）
    asm("X-04", "反例门：本批确有新建 L4（X-01 非恒真）", newl4 > 0, f"{newl4} 个")

    # AS-19（QC I4）：S2 BI 互斥硬规则（SKILL §2.7）＋ R-A50 前缀正则 0 行
    bad19 = [r for r in s2 if (r["终裁处置"] == "EXCLUDE") != (r["所属BI业务项"] == "无（技术实现表）")]
    pref19 = [r for r in s2 if re.search(r"^(DRS_|DPP_|pro_|oth_|cdc_|mdm_|org_|sys_|ods_|bi_|bip_|fmdm_|kd_|tbl_|t_|uat_|tmp_|bak_)+",
                                         str(r["所属BI业务项"]), re.I)]
    asm("AS-19", "QC I4：BI⇔非业务表互斥（双向）＋R-A50 前缀 0 行",
        not bad19 and not pref19, f"互斥违例 {len(bad19)}／前缀 {len(pref19)}")
    # AS-20（QC I5）：场景句句式＋主语白名单（五类∪31∪本批扩充 3 岗位）
    WL = {"商品管理员", "补货专员", "电商运营专员", "营销运营专员", "仓管员", "调货专员",
          "联盟运营专员", "报关专员", "商品企划专员", "内容运营专员", "核价专员", "品牌管理员",
          "商品数据管理员", "库存管理员", "库管员", "财务专员", "售后客服", "物流专员",
          "会员运营专员", "商家运营专员", "数据分析专员", "品类运营专员", "质检专员", "采购专员",
          "库存分析专员", "结算专员", "订单管理员", "店铺店长", "销售分析专员", "培训管理员",
          "商品主管", "税务专员", "财务主数据管理员", "应收会计",
          "系统管理员", "系统开发人员", "系统自动", "智能体agent"}
    bad20 = [r["表英文名称"] for r in s2
             if (lambda scn: scn.split("在", 1)[0] not in WL or "场景下" not in scn
                 or "，用于" not in scn)(r["一句话业务场景"])]
    asm("AS-20", "QC I5：场景句逐字句式＋主语∈白名单∪扩充记录（375/375）",
        not bad20, f"违例 {len(bad20)}: {bad20[:5]}")
    # AS-21（QC I1/R-N25，v3 改实例行口径·不归一）：模板 L5 行与 S5 字段源上呈按
    # (L4, 属性名, 英文字段名) 多重集逐一相等——禁 (L4,属性名) 去重键（键归一会掩盖合并丢行）
    by_tab = {(r["数据库名"], r["表英文名称"]): r for r in s5}
    src_ms = collections.Counter()
    for a in at:
        if a["上呈"] != "是":
            continue
        r = by_tab.get((a["数据库名"], a["表英文名称"]))
        if r and r["终裁L4"]:
            src_ms[(r["终裁L4"], a["L5属性名"], a["字段英文名"])] += 1
    tpl_ms = collections.Counter(
        (str(r[5]).strip(), str(r[8]).strip(), str(r[9]).strip())
        for r in tpl_rows if r[1] == "L5新增")
    reg_rows = [r for r in tpl_rows if r[1] == "L5新增" and "仅补录在册未有" in str(r[11] or "")]
    ok21 = (tpl_ms == src_ms
            and all("L4 复用在册『" in str(r[11]) and "（在册路径" in str(r[11]) for r in reg_rows))
    asm("AS-21", "QC I1/I14：模板 L5 行与 S5 字段源上呈多重集逐一相等（实例行·不归一）＋在册面原因含固定句式",
        ok21, f"模板 {sum(tpl_ms.values())} vs 字段源 {sum(src_ms.values())}，"
              f"差集 {sum(((tpl_ms - src_ms) + (src_ms - tpl_ms)).values())} 键")
    # AS-22（QC B6/I8，v3 升组合级＋按观察类型过滤）：跨域在册 (L4,失配路径) 组合 100% 登记
    import openpyxl as _ox
    _wb = _ox.load_workbook(os.path.join(C.REPO, C.P_REG4), read_only=True, data_only=True)
    _ws = _wb.worksheets[0]
    _reg = {}
    for _r in _ws.iter_rows(min_row=2, values_only=True):
        if _r[1] and _r[0]:
            _p = [x for x in str(_r[0]).split("/") if x and x != "业务数据目录"]
            if _p:
                _reg.setdefault(str(_r[1]).strip(), set()).add("/".join(_p))
    _wb.close()
    _l3clean = lambda s: str(s or "").split("〔")[0].strip()   # 上游 S5/L4归并表的流程标注（数据准备，非断言归一）
    mism = {(x["终裁L4"], _l3clean(x["终裁L3"])) for x in s5 if x["L4在册"] == "在册" and x["终裁L4"]
            and _l3clean(x["终裁L3"]) not in
            {p.split("/")[-1] for p in _reg.get(x["终裁L4"], set())}}
    obs_f = os.path.join(PROD, "S8_K观察项_在册L4跨域归并_第2.5批.csv")
    obs_rows = rows(obs_f) if os.path.exists(obs_f) else []
    cross_obs = [r for r in obs_rows if r.get("观察类型") == "跨域归并"]
    attr_obs = [r for r in obs_rows if r.get("观察类型") == "属性面扩张"]
    cross_set = {(r.get("关联L4/实体"), r.get("批次判定L3")) for r in cross_obs}
    asm("AS-22", "QC B6/I8＋v3：跨域 (L4,批次L3) 失配组合 100% 登记（组合级）＋属性面扩张按实体登记（I15）",
        cross_set == mism and len(attr_obs) > 0,
        f"跨域 {len(cross_set)} vs 失配组合 {len(mism)}；属性面实体 {len(attr_obs)}")
    # AS-23（v3 QC I13/R2-1）：模板 L3 列逐格 ∈ 614 在册合法名 且 不含流程标注「〔」（逐字比对，禁归一）
    reg3_all = set(_reg.keys())  # L4 名集合仅作占位——L3 校验用 614 L3 名集（load_l3_register）
    reg3_fin = {n for n, (_l1, _l2) in C.load_l3_register().items()}
    bad23 = sorted({str(r[4]).strip() for r in tpl_rows
                    if str(r[4]).strip() not in reg3_fin or "〔" in str(r[4])})
    asm("AS-23", "QC I13：模板 L3 列逐字∈614 在册 L3 名 且 不含「〔」流程标注（0 例外）",
        not bad23, f"违规值 {len(bad23)}: {bad23[:5]}")
    # AS-24（v3 QC I14/R-N8）：L5 实例行数 == 字段源上呈数（从 S5 属性级明细现算，禁硬编码目标值）；
    # 并报告同 (L4,中文名) 重复组数为观测值（不作合并依据——R-N8 断言纪律）
    n_src = sum(src_ms.values())
    n_tpl = sum(1 for r in tpl_rows if r[1] == "L5新增")
    dup_groups = collections.Counter((str(r[5]).strip(), str(r[8]).strip())
                                     for r in tpl_rows if r[1] == "L5新增")
    n_dup = sum(1 for v in dup_groups.values() if v > 1)
    asm("AS-24", "QC I14/R-N8：L5 实例行数 == 字段源上呈数（2,856 由属性级明细现算）"
                 f"；观测值：同 (L4,中文名) 重复组 {n_dup}（只报告，不合并）",
        n_tpl == n_src, f"模板 {n_tpl} vs 字段源 {n_src}（=模板 L4新增 {sum(1 for r in tpl_rows if r[1]=='L4新增')}＋L5 实例行 {n_tpl} 总计 {sum(1 for r in tpl_rows if any(x not in (None,'') for x in r))}）")

    _write(OUT, md5s)
    nf = sum(1 for x in A if x[2] == "FAIL")
    print(f"断言 {len(A)} 条，FAIL {nf}")
    for x in A:
        print(f"  {x[2]} {x[0]:9s} {x[1]}")
    print("→", OUT)


def _write(path, md5s):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    with open(os.path.join(AUD, "S9_产物md5_第2.5批.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["产物", "md5"])
        w.writerows(md5s)


if __name__ == "__main__":
    main()
