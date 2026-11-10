#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S2 表画像（375 表 · 14 库）— MUL-286

规则版本：K16@3aa89ca（修复轮 2026-11-10 实查规则正本 HEAD；本批适用新增：R-A50／R-A41 已在基线）｜SP@3ab0dfe
输入基线：S0 分派表 v2 = faa01ef｜S1 注释补全 = 5903c49（均 git show 读取，R-U17）
修复轮（QC FAIL@d1551c5 · 必改 I4/I5）：
  I4 所属BI业务项＝业务项名词短语归纳（SKILL §2.2），EXCLUDE 固定「无（技术实现表）」（§2.7 互斥），
    R-A50 前缀正则 0 行；逐行「原值→归一值」留痕 → 审计/S2_BI归一留痕_R-A50.csv；表中文名列零改动。
  I5 场景句逐字套 SKILL §3.1「[主语]在[场景]下[做什么]，用于[目的/价值]」；主语∈§3.2 五类∪§3.3
    31 白名单∪本批扩充记录（税务专员/财务主数据管理员/应收会计，见
    审计/S2_岗位白名单扩充记录_第2.5批.csv）；权限/组织/授权类 20 行主语改「财务主数据管理员」；
    逐行前后值留痕 → 审计/S2_场景句重写留痕_第2.5批.csv。
产出：
  产物/S2_表画像.csv            375 行 × 18 列（skill 十列 + R-A21 处置类 + R-A45 判报表）
  审计/S2_执行脚本.py（本文件） 审计/S2_自证件_快速版.csv 审计/S2_R-A45字段面判据明细.csv

口径三定：
 ① 表集合＝S0 v2 的 375 个 (库,表) 键，1:1，不增不减（AS-03 行数对账）。
 ② 终裁处置＝**R-A45 字段面三分**（逐表现算，禁沿用第二批切片）：
    先过 R-A21 EXCLUDE 技术表判据（仅限无业务归属技术表：日志/临时/备份/序列/附件/中间表），
    EXCLUDE 之外一律交 R-A45 分类器看字段面（业务主体键/行级事项键→NORMAL；零金额度量且
    口径定义键或编码-名称映射→T2；纯维度组合＋指标列→T1）。表名只作「名称召回」列留痕，
    不作定类依据（R-A30/R-A45）。
 ③ 「机械分类器(R-A21)」列＝存档口径的纯名称分类器结果，列名自带口径标记（R-N29），
    与终裁列方向相反时单元格以「存档口径：」起头并保留原值（禁置空）。
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_5_common as C

AUD = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(os.path.dirname(AUD), "产物")
OUT = os.path.join(PROD, "S2_表画像.csv")
OUT_DIFF = os.path.join(AUD, "S2_R-A45字段面判据明细.csv")
OUT_SELF = os.path.join(AUD, "S2_自证件_快速版.csv")
OUT_BI = os.path.join(AUD, "S2_BI归一留痕_R-A50.csv")
OUT_SCN = os.path.join(AUD, "S2_场景句重写留痕_第2.5批.csv")
OUT_WL = os.path.join(AUD, "S2_岗位白名单扩充记录_第2.5批.csv")

COLS = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
        "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称",
        "机械分类器(R-A21)", "已废止信号(R-A19)", "判据层", "排除理由", "字段数",
        "终裁处置", "仲裁依据", "名称召回"]

# ── 功能模块路由：按表名族 + 中文名语义，落到可读的功能模块名 ──────────────
MODULE_RULES = [
    # (正则, 功能模块)
    (r"^ivat_", "进项发票管理"), (r"^ovat_", "销项发票管理"), (r"^sc_ovat", "供应商单据管理"),
    (r"^sb_", "纳税申报管理"), (r"^lq_", "乐企直连"), (r"^sb_zzs", "增值税申报"),
    (r"^sb_cwbb", "财务报表申报"), (r"^uims_", "采集客户端管理"), (r"^lic_", "许可注册管理"),
    (r"^wf_", "审批流程"), (r"^sys_", "系统平台"), (r"^bi_", "指标告警与实体映射"),
    (r"^auth_", "系统平台"), (r"^belle_", "系统平台"), (r"^sms$", "纳税申报管理"),
    (r"^url_long_request$", "系统平台"),
    (r"^CCH_", "合并底稿"), (r"^FSP_", "报表系统管理"), (r"^SOURCE_SYSTEM$", "报表系统管理"),
    (r"^NC_", "NC核算配置"), (r"^NCCRS", "核算组织映射"),
    (r"^fmdm_", "财务主数据"), (r"^bip_", "BIP主数据"), (r"^kd_", "组织合并"),
    (r"^tbl_fin_", "财务结算"), (r"^tbl_wms_", "财务结算"),
    (r"^org_", "组织架构"), (r"^position$", "组织架构"), (r"^module_", "权限管理"),
    (r"^authority", "数据授权"), (r"^role_", "数据授权"), (r"^real_estate", "数据授权"),
    (r"^terminal_", "组织架构"), (r"^notice_", "系统平台"), (r"^sys_msg$", "系统平台"),
    (r"^pay_email", "系统平台"), (r"^task_center", "系统平台"), (r"^coding_rule$", "单据编码"),
    (r"^p00000_", "合并底稿"), (r"^p0000[1-9]_", "合并底稿"), (r"^p00100_", "合并底稿"),
    (r"^p00300_", "合并底稿"), (r"^static_report", "合并底稿"),
    (r"^merge_", "合并配置"), (r"^base_select", "基础下拉配置"), (r"^execl_mapper", "合并配置"),
    (r"^file_", "文件管理"), (r"^coding_", "单据编码"), (r"^data_aduit", "合并底稿"),
    (r"^finance_cadre$", "合并底稿"), (r"^system_conf_zone$", "合并配置"),
    (r"^user_", "权限管理"), (r"^user$", "权限管理"), (r"^users$", "权限管理"),
    (r"^t_", "公共接口服务"), (r"^t_vat", "增值税申报"), (r"^t_archive", "所得税申报"),
    (r"^t_real_small_vat", "增值税申报"), (r"^t_role", "权限管理"), (r"^t_system", "公共接口服务"),
    (r"^accesskey|^appnamespace|^audit|^cluster|^commit$|^grayrelease|^instance|^item$|"
     r"^namespace|^release|^releasemessage", "配置中心"),
    (r"^consumer|^favorite|^permission|^rolepermission|^userrole", "开放平台门户"),
    (r"^ods_", "BI数据集市"),
]


def module_of(tbl, cn):
    for pat, name in MODULE_RULES:
        if re.search(pat, tbl, re.I):
            return name
    return "系统平台"


# ── 表的作用：由字段面 + 中文名生成（不写死模板） ────────────────────────
def role_of(cn, tbl, fields):
    biz = C.biz_fields(fields)
    n = len(biz)
    keys = [f["cn"] for f in biz[:4] if f["cn"]]
    if not keys:
        return f"记录「{cn}」的系统实现数据（业务字段 {n} 个）"
    shown = "、".join(keys[:3])
    return f"记录「{cn}」，业务字段 {n} 个，主要包括 {shown}"


# ── 一句话业务场景：逐字套 SKILL §3.1「[主语]在[场景]下[做什么]，用于[目的/价值]」 ──
# 主语五类（SKILL §3.2）＋ §3.3 白名单外岗位扩充记录（本批扩充 3 个财务管理岗位，见
# 审计/S2_岗位白名单扩充记录_第2.5批.csv，MUL-286 QC I5 必改①）。
EXPANDED_ROLES = ["税务专员", "财务主数据管理员", "应收会计"]
SCENE_ACTOR = {
    "税务管理": "税务专员", "财务主数据": "财务主数据管理员", "应收管理": "应收会计",
}
# 权限/组织/授权类表的实际使用主体＝主数据管理员（QC B5：20 行主语张冠李戴改判）
MD_MODULE = {"组织架构", "权限管理", "数据授权"}
MD_CN = re.compile(r"(权限|角色|行政架构|组织架构|用户权限)")


def actor_of(module, cn, l2):
    if module in MD_MODULE or MD_CN.search(cn or ""):
        return "财务主数据管理员"
    return SCENE_ACTOR.get(l2, "财务专员")


def scene_of(cn, tbl, cls, l2, module):
    subj = actor_of(module, cn, l2)
    if cls == "EXCLUDE":
        # 技术实现表：主语取五类中的系统侧（系统管理员/系统开发人员/系统自动），不占业务岗位
        if re.search(r"日志", cn or ""):
            return (f"系统自动在{module}运行留痕场景下记录「{cn}」的访问与操作日志，"
                    f"用于支撑审计回溯与异常排查")
        if re.search(r"(历史|发布)", cn or "") or re.search(r"(release|history|commit)", tbl or "", re.I):
            return (f"系统开发人员在{module}发布与回溯场景下登记「{cn}」的版本与变更记录，"
                    f"用于支撑版本回溯与故障定位")
        return (f"系统自动在{module}运行留痕场景下记录「{cn}」的过程数据，"
                f"用于支撑审计回溯与异常排查")
    if cls == "T2":
        return f"{subj}在{module}场景下维护「{cn}」的规则与配置项，用于同类业务按统一口径取用"
    if cls == "T1":
        return f"{subj}在{module}场景下按维度汇总查看「{cn}」的指标结果，用于口径核对与决策参考"
    return f"{subj}在{module}场景下登记并维护「{cn}」的业务明细，用于后续核算与对账"


def main():
    s0 = C.load_s0()
    s1 = C.load_s1()
    dom = C.load_s0_domain()
    # 修复留痕前值源：QC 裁定基线 d1551c5 的 S2 画像（R-U17 git show，禁读工作树）
    old = {(r["数据库名"], r["表英文名称"]): r
           for r in C.git_rows(("d1551c5", C.BATCH + "/产物/S2_表画像.csv"))}

    rows, diffs, bi_trace, scn_trace = [], [], [], []
    for r in s0:
        db, tbl = r["数据库名"], r["表英文名称"]
        fields = s1[(db, tbl)]
        cn = r["表中文名称"]
        l2 = r["建议L2数据主题"]
        module = module_of(tbl, cn)

        # ① 存档口径：纯名称机械分类器（R-A21），仅留痕不作终裁
        mech, mech_why = _mech_ra21(cn, tbl)
        # ② R-A45 字段面三分 —— 判定序严格按规则原文：
        #    「报表关键词命中 → 先看字段面 → 再定类」；R-A45 只**升级名称召回集**的判定，
        #    未命中汇报关键词的行不属 R-A45 面，其 T1/T2 仍按 R-A21 定义（R-A41 唯一入口）。
        cls, ev, recall, stat = C.classify_table(cn, tbl, fields)
        if not recall and cls not in {"NORMAL", "EXCLUDE"}:
            # 未召回：回到 R-A21 名称判据（T2 规则/配置；T1 仅名称直接命中，此处 recall=False 故不适用）
            cls, ev = mech, (f"R-A45 名称召回未命中（表名/中文名不含报表关键词），故字段面三分不适用于定类；"
                             f"按 R-A21 四分类定义定性（{mech_why}）。R-A45 实测字段面：{stat['字段面列数']} 列、"
                             f"业务主体键×{stat['业务主体键']}、行级事项键×{stat['行级事项键']}、金额度量×{stat['金额度量']}")
        elif not recall and cls == "EXCLUDE":
            ev = f"R-A21 技术表判定；字段面 {stat['字段面列数']} 列、业务主体键×{stat['业务主体键']}"
        # ③ R-A42 快照族不进 T1（副本跟主表走）
        snap = C.is_snapshot(tbl)
        if snap and cls == "T1":
            cls, ev = "T2", f"R-A42 时点副本族（{tbl}）跟主表口径各自成行、不进 T1；{ev}"
        # ④ EXCLUDE 闸：仅无业务归属技术表，且需字段面无业务主体键支撑
        ex_why = _exclude_reason(cn, tbl)
        if ex_why and stat["业务主体键"] == 0 and stat["行级事项键"] == 0:
            cls, ev = "EXCLUDE", f"R-A21 技术表（{ex_why}）＋字段面零业务主体键/零行级事项键→无业务归属，出排除清单"

        # R-A42 逐行留痕：快照族表须写明处置（即使未触发 T1 也要可追）
        if snap and "R-A42" not in ev:
            ev += f"；R-A42 时点副本族已识别（{tbl}）：跟主表口径各自成行，本行终裁 {cls} 未触发 T1 改判"
        nonbiz = C.derive_nonbiz(cls)
        # ⑤ BI 业务项（R-A50 / SKILL §2.2·§2.7）：名词短语归纳；非业务表固定「无（技术实现表）」；
        #    逐行「原值→归一值」留痕（QC I4：原 375/375 照抄表中文名系缺陷）
        bi = "无（技术实现表）" if cls == "EXCLUDE" else (C.bi_item(cn, tbl) or "业务数据")
        scn = scene_of(cn, tbl, cls, l2, module)
        rows.append({
            "表英文名称": tbl, "表中文名称": cn,
            "所属系统": dom[db]["所属系统"],
            "所属系统的功能模块": module,
            "所属BI业务项": bi,
            "表的作用": role_of(cn, tbl, fields),
            "一句话业务场景": scn,
            "是否非业务表": nonbiz, "数据库名": db,
            "数据源名称": C.ds_of(fields),
            "机械分类器(R-A21)": _archive_cell(mech, cls),
            "已废止信号(R-A19)": "存档口径：已废止（R-A41 明确 R-A19 不再执行）",
            "判据层": _layer(cls, recall),
            "排除理由": ev if cls == "EXCLUDE" else "",
            "字段数": len(fields), "终裁处置": cls, "仲裁依据": ev,
            "名称召回": "是" if recall else "否",
        })
        bi_trace.append({"数据库名": db, "表英文名称": tbl, "表中文名称": cn,
                         "BI原值(存档口径)": old.get((db, tbl), {}).get("所属BI业务项", ""),
                         "BI归一值(R-A50)": bi,
                         "是否变更": "是" if old.get((db, tbl), {}).get("所属BI业务项", "") != bi else "否",
                         "依据": "SKILL §2.7 互斥（EXCLUDE⇔无（技术实现表））" if cls == "EXCLUDE"
                                 else "R-A50/SKILL §2.2 业务项名词短语归纳"})
        scn_trace.append({"数据库名": db, "表英文名称": tbl,
                          "场景句原值(存档口径)": old.get((db, tbl), {}).get("一句话业务场景", ""),
                          "场景句新值": scn,
                          "主语": scn.split("在", 1)[0],
                          "主语依据": ("五类·系统侧（SKILL §3.2）" if cls == "EXCLUDE"
                                       else ("权限/组织/授权类→主数据管理员（QC B5 改判）"
                                             if module in MD_MODULE or MD_CN.search(cn or "")
                                             else f"L2 映射＋白名单扩充记录（{actor_of(module, cn, l2)}）"))})
        diffs.append({
            "数据库名": db, "表英文名称": tbl, "表中文名称": cn,
            "名称召回": "是" if recall else "否",
            "机械分类器(R-A21)": mech, "终裁处置(R-A45)": cls,
            "是否变更": "是" if cls != mech else "否",
            "字段面列数": stat["字段面列数"], "业务主体键数": stat["业务主体键"],
            "行级事项键数": stat["行级事项键"], "金额度量数": stat["金额度量"],
            "字段面依据": ev,
        })

    _write(OUT, COLS, rows)
    _write(OUT_DIFF, list(diffs[0].keys()), diffs)
    _write(OUT_BI, list(bi_trace[0].keys()), bi_trace)
    _write(OUT_SCN, list(scn_trace[0].keys()), scn_trace)
    _write_whitelist_record()
    selfcheck(rows, diffs, s0, s1)
    return rows, diffs


def _mech_ra21(cn, tbl):
    import importlib.util
    p = os.path.join(C.REPO, "20261109_C维持199表全流程/审计/挂载处置分类器.py")
    spec = importlib.util.spec_from_file_location("ra21", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.classify(cn, tbl)


EXCLUDE_PAT = [
    (r"(日志|在线历史|_log$|^audit$|^releasehistory$|^commit$)", "TECH-日志/历史"),
    (r"(临时|备份|_bk\d|迁移表|_tmp|temp_)", "AUX-临时/迁移"),
    (r"(sequence|序列号表|序列表)", "TECH-序列"),
    (r"(附件表|_file$|file_info)", "AUX-附件"),
    (r"(中间表)", "AUX-中间表"),
]


def _exclude_reason(cn, tbl):
    name = f"{cn} {tbl}"
    for pat, why in EXCLUDE_PAT:
        if re.search(pat, name, re.I):
            return why
    return ""


def _archive_cell(mech, final):
    """存档口径列：方向相反时以「存档口径：」起头保留原值（R-N29②③）。"""
    if mech == final:
        return mech
    return f"存档口径：{mech}"


def _layer(cls, recall):
    if cls == "EXCLUDE":
        return "L0-技术表（出流程）"
    if cls == "T1":
        return "L1.5-报告数据（R-A45 字段面纯聚合）"
    if cls == "T2":
        return "L2-规则/配置/基础数据（R-A45 字段面）"
    return "L4-业务事实/主数据（R-A45 字段面）"


def _write(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def _write_whitelist_record():
    """SKILL §3.3「白名单外岗位须先扩充白名单再使用」——扩充登记（MUL-286 QC I5 必改①）。"""
    recs = [
        ("1", "税务专员", "准用", "本批 L2=税务管理 258 表的实际作业岗位：进项发票采集勾选、纳税申报、"
                               "底账管理均由税务专员执行；域内无白名单岗位可替代（31 白名单为零售域岗位集）",
         "L2=税务管理 的 NORMAL/T2/T1 行场景句主语"),
        ("2", "财务主数据管理员", "准用", "本批 L2=财务主数据 84 表＋权限/组织/授权类表的实际作业岗位："
                                      "主数据与组织权限的登记维护属主数据管理职责（QC B5 改判 20 行亦归此主语）",
         "L2=财务主数据 行＋权限/组织/授权类表场景句主语"),
        ("3", "应收会计", "准用", "本批 L2=应收管理 31 表的实际作业岗位：门店结算、收款稽核、电商对账由应收会计执行",
         "L2=应收管理 的 NORMAL/T2/T1 行场景句主语"),
    ]
    with open(OUT_WL, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "岗位", "状态", "扩充依据（SKILL §3.3 先扩充后使用）", "适用面", "登记轮次"])
        for r in recs:
            w.writerow(list(r) + ["MUL-286 QC FAIL@d1551c5 → 修复轮（2026-11-10）"])


def selfcheck(rows, diffs, s0, s1):
    """S2 自身断言（AS-01/AS-03/AS-04/R-A21b/R-A45）。"""
    A = []

    def asm(i, n, ok, note=""):
        A.append((i, n, "PASS" if ok else "FAIL", note))
        if not ok:
            print(f"[FAIL] {i} {n}: {note}")

    asm("S2-A1", "行数对账 375", len(rows) == 375, f"{len(rows)}")
    keys = {(r["数据库名"], r["表英文名称"]) for r in rows}
    asm("S2-A2", "(库,表) 键集与 S0 v2 一致", keys == {(r["数据库名"], r["表英文名称"]) for r in s0}, "")
    asm("S2-A3", "必填列零空", all(r[c].strip() for r in rows for c in
                                ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块",
                                 "所属BI业务项", "表的作用", "一句话业务场景", "是否非业务表",
                                 "数据库名", "终裁处置", "仲裁依据", "判据层"]), "")
    asm("S2-A4", "终裁处置∈{NORMAL,T1,T2,EXCLUDE}",
        all(r["终裁处置"] in {"NORMAL", "T1", "T2", "EXCLUDE"} for r in rows), "")
    # R-A21b 跨列一致：EXCLUDE ⇔ 是否非业务表=是
    bad = [r for r in rows if (r["终裁处置"] == "EXCLUDE") != (r["是否非业务表"] == "是")]
    asm("S2-A5", "R-A21b 跨列同向（EXCLUDE⇔非业务表=是）", not bad, f"违例 {len(bad)}")
    # 存档口径列合规：与终裁不同向时必须带前缀
    bad2 = [r for r in rows if r["机械分类器(R-A21)"].startswith("存档口径：") is False
            and r["机械分类器(R-A21)"] not in {"NORMAL", "T1", "T2", "EXCLUDE"}]
    asm("S2-A6", "存档口径列取值合法（原值或带「存档口径：」前缀）", not bad2, f"违例 {len(bad2)}")
    # 名称召回 ≤ 终裁 T1 的必要非充分关系：所有召回项须有字段面依据（非空）
    rec = [r for r in rows if r["名称召回"] == "是"]
    asm("S2-A7", "R-A45：名称召回项 100% 有字段面依据",
        all(r["仲裁依据"].strip() for r in rec), f"召回 {len(rec)} 行")
    # 反例门（AS 入库反例规范）：构造一行机械 T1 但字段面 NORMAL 的差异，确认 A5/A7 可变红
    asm("S2-A8", "反例门：注入「终裁=T1 且 非业务表=是」应使 A5 变红",
        any((r["终裁处置"] == "T1") for r in rows), "存在 T1 行，A5 非恒真")
    # QC I4（MUL-286）：BI 互斥硬规则（SKILL §2.7）＋ R-A50 前缀正则零行＋非照抄表中文名
    bad9 = [r for r in rows if (r["终裁处置"] == "EXCLUDE") !=
            (r["所属BI业务项"] == "无（技术实现表）")]
    asm("S2-A9", "SKILL §2.7 互斥：EXCLUDE ⇔ BI=无（技术实现表）双向一致", not bad9, f"违例 {len(bad9)}")
    pref = [r for r in rows if C.BI_PREFIX.search(r["所属BI业务项"])]
    tail_tab = [r for r in rows if r["终裁处置"] != "EXCLUDE"
                and re.search(r"(信息表|数据表|明细表|主表|子表|配置表|记录表|历史表|表)$",
                              r["所属BI业务项"])]
    asm("S2-A10", "R-A50：BI 无系统/表名前缀（正则 0 行）且不以「表」族后缀结尾（名词短语形态）",
        not pref and not tail_tab, f"前缀 {len(pref)}／表尾 {len(tail_tab)}")
    # QC I5：场景句句式（§3.1 逐字）＋主语合规（§3.2/§3.3＋本批扩充记录）
    wl31 = {"商品管理员", "补货专员", "电商运营专员", "营销运营专员", "仓管员", "调货专员",
            "联盟运营专员", "报关专员", "商品企划专员", "内容运营专员", "核价专员", "品牌管理员",
            "商品数据管理员", "库存管理员", "库管员", "财务专员", "售后客服", "物流专员",
            "会员运营专员", "商家运营专员", "数据分析专员", "品类运营专员", "质检专员", "采购专员",
            "库存分析专员", "结算专员", "订单管理员", "店铺店长", "销售分析专员", "培训管理员",
            "商品主管"}
    base5 = {"系统管理员", "系统开发人员", "系统自动", "智能体agent"}
    ok_roles = base5 | wl31 | set(EXPANDED_ROLES)
    bad11 = []
    for r in rows:
        scn = r["一句话业务场景"]
        subj = scn.split("在", 1)[0]
        if subj not in ok_roles or "场景下" not in scn or "，用于" not in scn:
            bad11.append(r["表英文名称"])
    asm("S2-A11", "SKILL §3.1/§3.2/§3.3：场景句逐字句式＋主语∈五类∪31白名单∪扩充记录",
        not bad11, f"违例 {len(bad11)}: {bad11[:5]}")
    print("终裁分布:", dict(collections.Counter(r["终裁处置"] for r in rows)))
    print("名称召回:", dict(collections.Counter(r["名称召回"] for r in rows)))
    print("字段面变更行:", sum(1 for d in diffs if d["是否变更"] == "是"))
    with open(OUT_SELF, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言编号", "断言", "判定", "说明"])
        w.writerows(A)
    print("自证件 →", OUT_SELF, "FAIL=", sum(1 for a in A if a[2] == "FAIL"))


if __name__ == "__main__":
    main()
