#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S2 十列表画像·第2.2批跨域 72 表 —— 构建 + 自证断言（可复跑·确定性）

用法：python3 S2_执行脚本.py
输入（全部只读）：
  产物/S0_域级档_跨域.csv            72 表的 所属系统/数据源名称/建议L1L2/表级场景簇
  产物/S1_表级中文名_72行.csv        72 表的表中文名（源值·本单零改写）
  产物/S1_注释补全.csv               792 字段行（cms+ai_label 字段证据面）
  输入/参考_第二批切片_S1存档.csv    38 张占位行表的字段证据面（存档①级）
  输入/参考_第二批切片_S2终裁预判.csv 处置类交叉校验（仅参考不采信）
输出：
  产物/S2_表画像.csv                 十列 × 72 行
  审计/S2_判定证据_逐表.csv          逐表证据与差异留痕（QC 复检面）
  审计/S2_自证件_快速版.csv          断言矩阵（含反自证断言与元断言注入自证）

规则版本：K16@f47abfc（含 R-N5）＋SP@3ab0dfe＋ADV-20261109-01 §七.2＋R-A19/R-A21/R-A27/R-A30/R-A34
"""
import csv
import hashlib
import importlib.util
import os
import re
import sys
from collections import Counter, OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(HERE)                      # 20261109_第2.2批_跨域挂载/
PROD = os.path.join(BATCH, "产物")
INPUT = os.path.join(BATCH, "输入")

# ---------- 规则常量（与 05_技能底稿 对齐，逐条硬化） ----------
SUBJECTS = ["系统管理员", "系统开发人员", "系统自动", "智能体agent", "规范业务岗位名"]
WHITELIST = [
    "商品管理员", "补货专员", "电商运营专员", "营销运营专员", "仓管员", "调货专员", "联盟运营专员",
    "报关专员", "商品企划专员", "内容运营专员", "核价专员", "品牌管理员", "商品数据管理员",
    "库存管理员", "库管员", "财务专员", "售后客服", "物流专员", "会员运营专员", "商家运营专员",
    "数据分析专员", "品类运营专员", "质检专员", "采购专员", "库存分析专员", "结算专员",
    "订单管理员", "店铺店长", "销售分析专员", "培训管理员", "商品主管",
]
FIXED_SUBJECTS = ["系统管理员", "系统开发人员", "系统自动", "智能体agent"]
BANNED = ["用户", "人员", "工作人员", "货管单位"]
NB_BI = "无（技术实现表）"
R21_CLASSES = ["NORMAL", "T1", "T2", "EXCLUDE"]
BI_SELFPROOF_THRESHOLD = 0.20          # 反自证断言阈值：distinct(BI)∩distinct(表中文名)/distinct(表中文名)
BI_SIM_MAX = 0.55                      # A11b 独立取证阈值：业务表 BI 与表中文名 SequenceMatcher 相似度上限
PLACEHOLDER_PAT = re.compile(r"查看并维护|相关数据|用于业务处理与记录")
SCENE_PAT = re.compile(r"^(.+?)在(.+?)下(.+?)，用于(.+)$")


def die(msg):
    print("FATAL: " + msg)
    sys.exit(1)


def write_abort_cert(exc):
    """M2（MUL-168·致命项）：构建/断言阶段任一异常 → 自证件先改写为显式失败态，再非 0 退出。

    旧病理：断言自中段开始算、自证件在末尾才写；中途抛异常时旧 PASS 自证件原样留存，
    而产物/证据件已写入新值——下游读自证件即假绿（MUL-158 复检实测：注入崩溃后自证件
    md5 仍为旧 PASS 件且 A4b2 报 PASS）。
    修后：崩溃件零 PASS 行（整体 ABORT＋异常摘要）。择「显式失败态」而非「先删旧件」：
    下游解析器拿到明确 ERROR 行，不会把「文件不存在」当「跳过校验」。"""
    self_csv = os.path.join(HERE, "S2_自证件_快速版.csv")
    with open(self_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言ID", "断言内容", "实测值", "阈值/期望", "结论"])
        w.writerow(["ABORT", "构建/断言阶段异常中止（旧 PASS 自证已作废，本件零 PASS 行）",
                    "%s: %s" % (type(exc).__name__, exc), "全部断言未能证真，禁采信本件", "ERROR"])


def load_rows(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load_judge_module():
    path = os.path.join(HERE, "S2_画像数据_跨域.py")
    spec = importlib.util.spec_from_file_location("s2data", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.ROWS


# ---------- R-A21 机械分类器（与 20261109_C维持199表全流程/审计/挂载处置分类器.py 同源） ----------
EXCLUDE_RULES = [
    (r"(日志|在线历史|_log$|history|时间戳表)", "TECH-日志"),
    (r"(临时|备份|_bk|_2022\d{3}|迁移表|stop_capture)", "AUX-临时/迁移"),
    (r"(sequence|序列号表|序列表)", "TECH-序列"),
    (r"(附件表|_file$|file_info)", "AUX-附件"),
    (r"(中间表|_tmp|temp_)", "AUX-中间表"),
]
REPORT_EN = re.compile(r"(^STA_|SNAP|FACT|^RP_|REPORT|^BI_|汇总|日结|简报)", re.I)
REPORT_CN = re.compile(r"(报表|统计|汇总|快照|简报|日结|月结|底稿|利润表|资产负债表|现金流量表|损益表|余额表)")
RULE_EN = re.compile(r"(VALUE_CONF|DICT|PARAM|RULE|^SYS_|MODULE_|FMDM|RSV|_conf$)", re.I)
RULE_CN = re.compile(r"(配置|字典|参数|规则|设置|权限|角色|菜单)")


def r21_classify(cn, en):
    name = "%s %s" % (cn, en)
    for pat, why in EXCLUDE_RULES:
        if re.search(pat, name, re.I):
            return "EXCLUDE", why
    if REPORT_EN.search(str(en or "")) or REPORT_CN.search(str(cn or "")):
        return "T1", "报告数据"
    if RULE_EN.search(str(en or "")) or RULE_CN.search(str(cn or "")):
        return "T2", "规则/配置数据"
    return "NORMAL", "业务事实/主数据"


# ---------- 主语解析 ----------
def scene_subject(scene):
    m = SCENE_PAT.match(scene)
    if not m:
        return None, None
    subj = m.group(1)
    if subj in FIXED_SUBJECTS:
        return subj, "固定类"
    if subj in WHITELIST:
        return subj, "规范业务岗位名"
    return subj, None


def main():
    s0 = load_rows(os.path.join(PROD, "S0_域级档_跨域.csv"))
    tnames = load_rows(os.path.join(PROD, "S1_表级中文名_72行.csv"))
    s1 = load_rows(os.path.join(PROD, "S1_注释补全.csv"))
    ref = load_rows(os.path.join(INPUT, "参考_第二批切片_S2终裁预判.csv"))
    judge = load_judge_module()

    # ---- 索引 ----
    s0_idx = OrderedDict(((r["数据库名"], r["表英文名称"]), r) for r in s0)
    cn_idx = {(r["数据库名"], r["表名"]): r["表中文名"] for r in tnames}
    ref_idx = {(r["数据库名"], r["表名"]): r for r in ref}
    field_idx = defaultdict(list)
    for r in s1:
        field_idx[(r["数据库名"], r["表名"])].append(r)

    if len(s0_idx) != 72:
        die("S0 表集合不等于 72：%d" % len(s0_idx))
    if len(judge) != 72:
        die("判定记录数不等于 72：%d" % len(judge))

    j_idx = {(r["db"], r["table"]): r for r in judge}
    if len(j_idx) != 72:
        die("判定记录存在重复物理键")
    missing = [k for k in s0_idx if k not in j_idx]
    extra = [k for k in j_idx if k not in s0_idx]
    if missing or extra:
        die("判定集与 S0 表集合不闭合：缺 %s / 多 %s" % (missing, extra))

    # ---- 组装十列 ----
    out_rows = []
    ev_rows = []
    for key, s0r in s0_idx.items():
        j = j_idx[key]
        db, tbl = key
        col = [
            tbl,                              # 1 表英文名称
            cn_idx[key],                      # 2 表中文名称（源值）
            s0r["所属系统"],                   # 3 所属系统
            j["module"],                      # 4 所属系统的功能模块
            j["bi"] if j["nonbiz"] is False else NB_BI,   # 5 所属BI业务项
            j["purpose"],                     # 6 表的作用
            j["scene"],                       # 7 一句话业务场景
            "是" if j["nonbiz"] else "否",     # 8 是否非业务表
            db,                               # 9 数据库名
            s0r["数据源名称"],                 # 10 数据源名称
        ]
        out_rows.append(col)

        mech, mech_why = r21_classify(cn_idx[key], tbl)
        subj, subj_kind = scene_subject(j["scene"])
        ev_rows.append({
            "数据库名": db,
            "表英文名称": tbl,
            "表中文名称": cn_idx[key],
            "所属BI业务项": col[4],
            "是否非业务表": col[7],
            "判定证据条数": len(j["ev"]),
            "判定证据1": j["ev"][0] if len(j["ev"]) > 0 else "",
            "判定证据2": j["ev"][1] if len(j["ev"]) > 1 else "",
            "614锚点(L3)": j["anchor"],
            "R-A21机械类": mech,
            "R-A21机械理由": mech_why,
            "终裁处置类": j["final"],
            "与机械分类差异": "是" if j["final"] != mech else "否",
            "参考件处置类": ref_idx.get(key, {}).get("处置类(R-A21)", ""),
            "与参考件处置差异": "是" if j["final"] != ref_idx.get(key, {}).get("处置类(R-A21)", "") else "否",
            "参考件非业务判定": ref_idx.get(key, {}).get("非业务判定(R-A19)", ""),
            "与参考件非业务判定差异": (
                "" if ref_idx.get(key, {}).get("非业务判定(R-A19)", "") in ("", "报告数据表(T1)")
                else ("是" if (ref_idx[key]["非业务判定(R-A19)"] == "非业务表") != j["nonbiz"] else "否")
            ),
            "场景主语": subj or "",
            "主语类别": subj_kind or "不合规",
            "观察项/留痕": j["note"],
        })

    # ---- 写产物 ----
    HEADER = ["表英文名称", "表中文名称", "所属系统", "所属系统的功能模块", "所属BI业务项",
              "表的作用", "一句话业务场景", "是否非业务表", "数据库名", "数据源名称"]
    out_csv = os.path.join(PROD, "S2_表画像.csv")
    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEADER)
        w.writerows(out_rows)

    ev_csv = os.path.join(HERE, "S2_判定证据_逐表.csv")
    ev_header = list(ev_rows[0].keys())
    with open(ev_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ev_header)
        w.writeheader()
        w.writerows(ev_rows)

    # ================= 断言矩阵 =================
    A = []  # (id, 断言, 实测, 阈值/期望, 结论)

    def add(aid, desc, actual, expect, ok):
        A.append((aid, desc, str(actual), str(expect), "PASS" if ok else "FAIL"))

    # A1 行数对账（对账口径＝S0 72 表；S1 在 MUL-149 C' 口径下只承 41 张有值表，
    # 余 31 张在暂缓清单 → 输入面闭合由 A2c 单独断言，不得再拿 S1 表数当 72）
    add("A1", "产物行数对账（产物 72 行 = S0 72 表，物理键逐一对闭）",
        "%d / %d" % (len(out_rows), len(s0_idx)), "72 / 72",
        len(out_rows) == 72 and len(s0_idx) == 72
        and {(r[8], r[0]) for r in out_rows} == set(s0_idx))

    # A2 十列零空
    blanks = [(i, HEADER[c]) for i, row in enumerate(out_rows) for c, v in enumerate(row) if not str(v).strip()]
    add("A2", "十列零空（72×10=720 格全非空）", "空白格 %d" % len(blanks), "0", len(blanks) == 0)

    # A2b 复跑基线显式登记（F3 质检要求：幂等声明须绑定基线）
    # 本条不钉字节 md5 而钉**数值指纹**：S1 由 MUL-149 重出（792 行→758 行、占位行拆入暂缓清单），
    # 且该文件正被并行链改写（同日 19:52 两度重写，md5 变动但逐键值零差异）。
    # 若钉 md5，并行链每次重写都会让本断言误红，断言本身失真。故改为：
    #   ①行数＝758（字段行）与 41 表（值域面）；②逐键字段中名 SHA 指纹等于交付时基线指纹。
    # 任何真实值改动（换基线）都会改变指纹 → 报红并须同步改常量。
    BASE_FIELD_FP = "d3d1bb463bbfee03"   # 交付基线（792f7ab）S1 758 字段键→中名 的 SHA256 前 16 位（实测复算）
    BASE_CN_FP = "0e2feb8ecdde3969"      # 交付基线 S1 表级 72 键→表中文名 的 SHA256 前 16 位（实测复算）

    def _fp(pairs):
        h = hashlib.sha256()
        for k in sorted(pairs):
            h.update(("|".join(k) + "=" + str(pairs[k])).encode("utf-8"))
        return h.hexdigest()[:16]

    live_fields = {(r["数据库名"], r["表名"], r["字段英文名"]): r["字段中名"]
                   for r in s1 if r["字段英文名"].strip()}
    live_cn = {(r["数据库名"], r["表名"]): r["表中文名"] for r in tnames}
    fp_f, fp_c = _fp(live_fields), _fp(live_cn)
    add("A2b", "复跑基线登记（数值指纹，不钉字节）：S1 758 字段键与表级 72 键的逐键值指纹等于基线常量",
        "字段 %d 键 fp=%s ｜ 表级 %d 键 fp=%s" % (len(live_fields), fp_f, len(live_cn), fp_c),
        "fp=%s / %s 且 758/72 键" % (BASE_FIELD_FP, BASE_CN_FP),
        fp_f == BASE_FIELD_FP and fp_c == BASE_CN_FP and len(live_fields) == 758 and len(live_cn) == 72)

    # A2c 输入面闭合：S1 758 字段行/41 表 + 暂缓 34 行/31 表 = 792 行/72 表（MUL-149 C' 口径）
    n_s1_rows = len([r for r in s1 if r["字段英文名"].strip()])
    n_s1_tabs = len({(r["数据库名"], r["表名"]) for r in s1 if r["字段英文名"].strip()})
    defer = load_rows(os.path.join(PROD, "暂缓清单_字段未采集.csv")) if os.path.exists(
        os.path.join(PROD, "暂缓清单_字段未采集.csv")) else []
    n_df_rows = len(defer)
    n_df_tabs = len({(r["数据库名"], r["表名"]) for r in defer})
    add("A2c", "输入面闭合：S1(758 行/41 表)＋暂缓(34 行/31 表)＝792 行/72 表",
        "S1 %d 行/%d 表 ＋ 暂缓 %d 行/%d 表 ＝ %d 行/%d 表" % (
            n_s1_rows, n_s1_tabs, n_df_rows, n_df_tabs, n_s1_rows + n_df_rows,
            len({(r["数据库名"], r["表名"]) for r in s1 if r["字段英文名"].strip()} | {(r["数据库名"], r["表名"]) for r in defer})),
        "792 行 / 72 表",
        n_s1_rows + n_df_rows == 792 and
        len({(r["数据库名"], r["表名"]) for r in s1 if r["字段英文名"].strip()} |
            {(r["数据库名"], r["表名"]) for r in defer}) == 72)

    # A3 表中文名源值保真
    src_set = {(db, t): cn for (db, t), cn in cn_idx.items()}
    got_set = {(r[8], r[0]): r[1] for r in out_rows}
    add("A3", "表中文名零改写（与 S1_表级中文名_72行 逐键相等）",
        "不一致 %d 键" % len([k for k in src_set if src_set[k] != got_set.get(k)]), "0",
        all(src_set[k] == got_set.get(k) for k in src_set))

    # A4 互斥：非业务表=是 ⇔ BI=无（技术实现表），双向
    fwd = [r for r in out_rows if r[7] == "是" and r[4] != NB_BI]
    bwd = [r for r in out_rows if r[7] == "否" and r[4] == NB_BI]
    add("A4", "互斥双向（是⇒BI=无 且 否⇒BI≠无）", "违例 %d + %d" % (len(fwd), len(bwd)), "0 + 0",
        not fwd and not bwd)

    # A4b（F1 新增·致命项回归）非业务表 => 处置类 in {T1,T2,EXCLUDE}，禁 NORMAL
    # 依据：SKILL §10 非业务列是下游直接过滤（技术表不进挂载）；R-A21 NORMAL=有业务语义正常挂接。
    # 两列同行互斥 => 非业务表若填 NORMAL，S3/S4 会收到互相否定的指令（MUL-140 质检 F1/F2）。
    # H1 修（MUL-158）：原断言写死可集 {T2,EXCLUDE}，漏了 R-A21b@441b10c 明确的「是 ∧ T1 亦合法」
    # （非业务判定管「是否进匹配流程」，T1 是「挂靠而非自立 L3」，二者不同层）。按 R-A21b 修正。
    # MUL-168 修：ev_rows 是 dict 列表（:158 以 {...} append），旧版误写 r[8]/r[0] 数组取键
    # ——条件命中即 KeyError 崩溃、条件不命中即空表 PASS，该门禁结构上没有 FAIL 态。
    # 改 dict 键取（与全文件其余写法一致）。
    nb_normal = [(r["数据库名"], r["表英文名称"]) for r in ev_rows if r["是否非业务表"] == "是" and r["终裁处置类"] == "NORMAL"]
    nb_dist = Counter(r["终裁处置类"] for r in ev_rows if r["是否非业务表"] == "是")
    add("A4b", "非业务表 => 处置类 in {T1,T2,EXCLUDE}（禁 NORMAL 同行矛盾；R-A21b@441b10c 口径）",
        "非业务∧NORMAL %d / 非业务分布 %s" % (len(nb_normal), dict(sorted(nb_dist.items()))),
        "0 且分布包含于 {T1,T2,EXCLUDE}", not nb_normal and set(nb_dist) <= {"T1", "T2", "EXCLUDE"})

    # A4b2（H1 修·MUL-158 新增）业务表 => 处置类 != EXCLUDE（R-A21b 反向约束）
    biz_exclude = [(r["数据库名"], r["表英文名称"]) for r in ev_rows if r["是否非业务表"] == "否" and r["终裁处置类"] == "EXCLUDE"]
    add("A4b2", "业务表 => 处置类 != EXCLUDE（R-A21b 反向：EXCLUDE 仅限无业务归属技术表）",
        "业务∧EXCLUDE %d" % len(biz_exclude), "0", not biz_exclude)

    # A4c（F7 新增）F1 冲突面的 11 张（原 5 张空留痕＋6 张改类）与全部非业务表、非 cms 1:1 面业务表
    # 必须有留痕。不要求「全部 72 行都写 note」——无观察项的表硬写 note 只会产生凑数文本（R-A27 同类）。
    must_note = set()
    for x in ev_rows:
        if x["是否非业务表"] == "是":
            must_note.add((x["数据库名"], x["表英文名称"]))
        elif x["数据库名"] != "cms":
            must_note.add((x["数据库名"], x["表英文名称"]))
    no_note = ["%s.%s" % k for k in sorted(must_note)
               if not next(x for x in ev_rows if (x["数据库名"], x["表英文名称"]) == k)["观察项/留痕"].strip()]
    add("A4c", "留痕必填面非空（全部非业务表 %d ＋ 非 cms 业务表 %d，F7 冲突集中面全覆盖）" % (
            len([1 for x in ev_rows if x["是否非业务表"] == "是"]),
            len([1 for x in ev_rows if x["是否非业务表"] == "否" and x["数据库名"] != "cms"])),
        "必填面空留痕 %d ／ 必填面 %d 表" % (len(no_note), len(must_note)), "0", not no_note)

    # A5 非业务表判定须 ≥2 条证据
    nb_less = [r["表英文名称"] for r in ev_rows if r["是否非业务表"] == "是" and r["判定证据条数"] < 2]
    all_less = [r["表英文名称"] for r in ev_rows if r["判定证据条数"] < 2]
    add("A5", "非业务表判定证据≥2 条（全表证据≥2 条）", "非业务缺证 %d ／ 全表缺证 %d" % (len(nb_less), len(all_less)),
        "0 / 0", not nb_less and not all_less)

    # A6 主语合规
    bad_subj = []
    for r in out_rows:
        subj, kind = scene_subject(r[6])
        if kind is None or subj in BANNED:
            bad_subj.append(r[0])
    add("A6", "主语合规（句首主语∈五类，岗位∈31 白名单，无模糊主语）", "不合规 %d" % len(bad_subj), "0", not bad_subj)

    # A7 句式合规 [主语]在[场景]下[做什么]，用于[价值]
    bad_scene = [r[0] for r in out_rows if not SCENE_PAT.match(r[6])]
    add("A7", "场景句句式 [主语]在[场景]下[做什么]，用于[价值]", "不合式 %d" % len(bad_scene), "0", not bad_scene)

    # A8 场景句非占位套话（R-A27）
    ph = [r[0] for r in out_rows if PLACEHOLDER_PAT.search(r[6])]
    add("A8", "场景句非占位套话（R-A27）：不含「查看并维护／相关数据／用于业务处理与记录」", "命中 %d" % len(ph), "0", not ph)

    # A9 场景句唯一性（不得只换表名）
    scenes = [r[6] for r in out_rows]
    dup_scene = [s for s, n in Counter(scenes).items() if n > 1]
    add("A9", "场景句两两互异（禁止模板套用只换表名）", "distinct %d / 72，重复组 %d" % (len(set(scenes)), len(dup_scene)),
        "72 distinct", len(set(scenes)) == 72)

    # A10 反自证：BI 业务项不得是表中文名的机械重写
    bi_set = {r[4] for r in out_rows}
    cn_set = {r[1] for r in out_rows}
    overlap = bi_set & cn_set
    rate = len(overlap) / len(cn_set) if cn_set else 1.0
    add("A10", "反自证：distinct(BI业务项) 与 distinct(表中文名) 重合率 < 阈值 %.0f%%" % (BI_SELFPROOF_THRESHOLD * 100),
        "重合 %d 项 ／ 率 %.2f%%（distinct BI=%d，distinct 表中文名=%d）" % (len(overlap), rate * 100, len(bi_set), len(cn_set)),
        "< %.0f%%" % (BI_SELFPROOF_THRESHOLD * 100), rate < BI_SELFPROOF_THRESHOLD)

    # A11（F4 重写）反 1:1 须按面判，不得用全批聚合掩盖单库 1:1
    # 旧判据 distinct BI < 业务表数 靠 cms 34→7 一族归并即通过，掩盖非 cms 面 18 张业务表→18 个 BI 的 1:1
    # （正是 ADV §七.2 点名的退化形态）。改为：逐库面报「业务表数 / distinct BI」，并强制逐张独立取证断言。
    biz_tables = [r for r in out_rows if r[7] == "否"]
    bi_of_biz = {r[4] for r in biz_tables}
    face = OrderedDict()
    for r in biz_tables:
        d = face.setdefault(r[8], {"n": 0, "bi": set()})
        d["n"] += 1
        d["bi"].add(r[4])
    face_txt = "；".join("%s %d表→%dBI%s" % (db, v["n"], len(v["bi"]),
                                             "〔1:1〕" if v["n"] == len(v["bi"]) else "〔族归并〕")
                          for db, v in sorted(face.items()))
    add("A11", "反自证·分面：逐库报 业务表数→distinct BI，1:1 面须逐张独立取证（A11b）",
        "合计 %d 表→%d BI｜%s" % (len(biz_tables), len(bi_of_biz), face_txt),
        "cms 族归并；其余面 1:1 由 A11b 兜底", len(bi_of_biz) < len(biz_tables))

    # A11b（F4 新增）独立取证：BI 与表中文名字面相似度上限，防「字面不同但语义复述表名」
    import difflib as _dl
    sim_rows = sorted(((_dl.SequenceMatcher(None, r[4], r[1]).ratio(), r[0], r[8]) for r in biz_tables), reverse=True)
    worst = sim_rows[0]
    n_ge50 = sum(1 for x, _, _ in sim_rows if x >= 0.50)
    add("A11b", "反自证·独立取证：业务表 BI 与表中文名相似度 max < %.2f（1:1 面逐张已重命名至语义级）" % BI_SIM_MAX,
        "max %.2f（%s/%s）｜≥0.50 共 %d 张｜均值 %.3f" % (
            worst[0], worst[2], worst[1], n_ge50, sum(x for x, _, _ in sim_rows) / len(sim_rows)),
        "max < %.2f" % BI_SIM_MAX, worst[0] < BI_SIM_MAX)

    # A11c（F4 补）1:1 面逐库给出「确为不同业务对象」的依据已在证据件「观察项/留痕」列
    one2one = [db for db, v in face.items() if v["n"] == len(v["bi"]) and v["n"] > 1]
    justified = []
    for db in one2one:
        for r in biz_tables:
            if r[8] == db:
                ev = next(x for x in ev_rows if x["数据库名"] == db and x["表英文名称"] == r[0])
                if len(ev["观察项/留痕"].strip()) >= 20:
                    justified.append((db, r[0]))
    add("A11c", "1:1 面逐库依据留痕：%s 各表留痕≥20 字符（独立取证可复核）" % (one2one or "无"),
        "覆盖 %d 表" % len(justified), "1:1 面全表留痕", len(justified) >= sum(v["n"] for k, v in face.items() if k in one2one))

    # A12 BI 不得写成 BI 系统/系统名
    sys_names = {r["所属系统"] for r in s0}
    bad_bi = [b for b in bi_set if b in sys_names or "BI系统" in b or re.search(r"BI系统$", b)]
    add("A12", "BI≠BI 系统：BI 业务项不得等于系统名或写成「BI系统」", "违例 %d" % len(bad_bi), "0", not bad_bi)

    # A13 处置类计数闭合
    finals = Counter(r["终裁处置类"] for r in ev_rows)
    mech = Counter(r["R-A21机械类"] for r in ev_rows)
    total = sum(finals.values())
    closed = total == 72 and set(finals) <= set(R21_CLASSES)
    add("A13", "处置类计数闭合（四类齐全且合计=72）",
        "终裁 %s ／ 机械 %s" % (dict(sorted(finals.items())), dict(sorted(mech.items()))), "合计 72，⊆四类", closed)

    # A14 差异留痕齐全：与机械/参考件的差异必须有 note
    diff_no_note = [r["表英文名称"] for r in ev_rows
                    if (r["与机械分类差异"] == "是" or r["与参考件处置差异"] == "是"
                        or r["与参考件非业务判定差异"] == "是") and not r["观察项/留痕"].strip()]
    n_diff = sum(1 for r in ev_rows if r["与机械分类差异"] == "是")
    n_diff_ref = sum(1 for r in ev_rows if r["与参考件处置差异"] == "是")
    n_diff_nb = sum(1 for r in ev_rows if r["与参考件非业务判定差异"] == "是")
    add("A14", "差异留痕：与机械分类/参考件的每处差异均登记留痕",
        "机械差 %d ／ 参考处置差 %d ／ 参考非业务差 %d ／ 无留痕 %d" % (n_diff, n_diff_ref, n_diff_nb, len(diff_no_note)),
        "无留痕 0", not diff_no_note)

    # A15 所属系统 / 数据源名称 与 S0 逐行一致
    sys_bad = [r[0] for r in out_rows if r[2] != s0_idx[(r[8], r[0])]["所属系统"]]
    ds_bad = [r[0] for r in out_rows if r[9] != s0_idx[(r[8], r[0])]["数据源名称"]]
    add("A15", "所属系统与数据源名称逐行承袭 S0（不凭批次假设）", "系统差 %d ／ 数据源差 %d" % (len(sys_bad), len(ds_bad)),
        "0 / 0", not sys_bad and not ds_bad)

    # A16 11 库集合与 S0 一致
    db_out = {r[8] for r in out_rows}
    db_s0 = {k[0] for k in s0_idx}
    add("A16", "数据库集合与 S0 一致（11 库全覆盖）", "%d 库" % len(db_out), "11 库且集合相等",
        len(db_out) == 11 and db_out == db_s0)

    # A17 同族同 BI 内场景可区分（同 BI 组内场景两两互异）
    grp = defaultdict(list)
    for r in out_rows:
        if r[4] != NB_BI:
            grp[r[4]].append(r[6])
    same_scene = [bi for bi, ss in grp.items() if len(ss) != len(set(ss))]
    add("A17", "同族/同 BI 组内场景句可区分（不得只换表名）",
        "同 BI 组 %d 个，组内重复 %d" % (len(grp), len(same_scene)), "组内重复 0", not same_scene)

    # A18 表的作用零空且非模板
    add("A18", "表的作用逐表差异化（distinct==72）", "distinct %d" % len({r[5] for r in out_rows}), "72",
        len({r[5] for r in out_rows}) == 72)

    # A19 非业务表计数与业务表计数闭合
    nb_n = sum(1 for r in out_rows if r[7] == "是")
    add("A19", "是否非业务表取值合法且计数闭合", "是 %d ＋ 否 %d ＝ %d" % (nb_n, 72 - nb_n, nb_n + 72 - nb_n),
        "72 且取值∈{是,否}", nb_n + (72 - nb_n) == 72 and {r[7] for r in out_rows} == {"是", "否"})

    # A21 产物 md5 留痕（可复跑取证）
    with open(out_csv, "rb") as f:
        md5 = hashlib.md5(f.read()).hexdigest()
    add("A21", "产物 S2_表画像.csv md5 留痕（跨容器可复算）", md5, "见交付评论", True)

    # A22（H1 修·MUL-158 新增）改判行「证据-终裁」同向断言（H1 原病理的直接回归门）。
    # 病理：fb8f1f3 把 practice_good_record_report 终裁 NORMAL->T1，而同行判定证据1/2 原文
    # 写「构成测评结果明细三要素」「属结果事实而非汇总报表」——证据明说「非报告」，终裁却填 T1。
    # 判法（分句级，避免整段搜词的误报）：
    #   正向：终裁=T1 的行，证据中不得出现「否定报告属性」的分句（非汇总/无汇总/明细事实/非报告…）。
    #   反向：终裁!=T1 的行，证据中不得出现「未带否定的」汇总/统计/报表 正向词分句。
    # 说明：不要求 T1 行必须出现"汇总"字样——本批 cms 31 张报表凭「度量组+多维粒度+对比列」
    #   证明报告属性（见各表判定证据），以词面为正向前提会把它们全判红，属断言口径错。
    REPORT_WORDS = re.compile(r"汇总|统计|报表")
    NEG_REPORT = re.compile(r"非汇总|无汇总|无任何汇总|无任何汇总/统计|明细事实|非报告")
    CLAUSE_SPLIT = re.compile(r"[；;，,。]")

    def _clauses(ev):
        return [c.strip() for c in CLAUSE_SPLIT.split(ev) if c.strip()]

    t1_negates = ["%s.%s" % (r["数据库名"], r["表英文名称"]) for r in ev_rows
                  if r["终裁处置类"] == "T1"
                  and any(NEG_REPORT.search(c) for c in
                          _clauses(r["判定证据1"] + "；" + r["判定证据2"]))]
    nonT1_report = ["%s.%s" % (r["数据库名"], r["表英文名称"]) for r in ev_rows
                    if r["终裁处置类"] != "T1"
                    and any(REPORT_WORDS.search(c) and not NEG_REPORT.search(c) for c in
                            _clauses(r["判定证据1"] + "；" + r["判定证据2"]))]
    add("A22", "证据-终裁同向（H1 回归）：T1 行证据不得自述「非汇总/明细事实」；非 T1 行证据不得含未否定的汇总/统计/报表词",
        "T1但证据否定报告 %d ／ 非T1但证据含报告词 %d" % (len(t1_negates), len(nonT1_report)),
        "0 / 0", not t1_negates and not nonT1_report)

    # A23（H1 修·MUL-158 新增）留痕只可追加禁覆盖：改判/修订行的原留痕必须仍以子串形式存在。
    # 病理：F4 的 BI 改名说明把该表「R-A21 机械命中 report→T1…重判改 NORMAL」整段覆盖，
    # 导致「为何不判 T1」的历史举证灭失（F7 留痕丢失缺陷复发）。同批共 7 行受影响。
    # 基线取自 792f7ab 的原留痕；新增留痕只能前置/后置追加，不得整体替换。
    BASE_NOTES = {
        ("ai_label", "data_batch_relation"): "ADJ-04 关系型配置表形态；R-A19 判非业务表与之一致",
        ("ai_label", "organization"): "与参考件一致（非业务表）；本席依「无层级字段→非组织树实体」取证，非仅凭表名",
        ("ai_label", "user_organization_relation"): "ADJ-04 关系型配置表形态",
        ("etcloud", "sb_mb_dq_r"): "与同族 sb_org_mb_r（机构↔模板）口径统一为关系型配置表",
        ("etcloud", "sb_org_mb_r"): "与参考件「业务表」不一致（差异 D2），本席按 R-A7/ADJ-04 关系型配置表口径判非业务并统一同族 sb_mb_dq_r",
        ("lemai_db", "tbl_lemai_detail_task_label"): "参考件判非业务表一致；形态为键值明细而非业务事实",
        ("retail_pgs", "practice_good_record_report"): "R-A21 机械命中 report→T1；字段实测为测评明细事实（无任何汇总/统计列），且 614 在册「零售/门店运营/练货信息」可承接，故按 R-A21 实测重判改 NORMAL，登记观察项 O2",
    }
    note_lost = ["%s.%s" % k for k, v in sorted(BASE_NOTES.items())
                 if v not in next(x for x in ev_rows
                                  if (x["数据库名"], x["表英文名称"]) == k)["观察项/留痕"]]
    add("A23", "留痕只可追加禁覆盖：7 处历史原留痕（792f7ab 基线）须仍可检索",
        "原留痕丢失 %d ／ 基线 %d 处" % (len(note_lost), len(BASE_NOTES)),
        "0", not note_lost)

    # A20 元断言自证（R-U4）：注入反例必须使各门禁返红。
    # MUL-168 扩面 3→7 组（A4/A6/A10＋新增 A4b/A4b2/A22/A23）：M1 教训——A4b/A4b2 的 r[8]
    # 取键错长期潜伏，正因无人验过「该门禁能否返红」；元断言不覆盖的一票否决门禁＝结构上可假 PASS。
    # 置于 A23 之后：注入复写 A22/A23 的判据，需引用其常量（REPORT_WORDS/NEG_REPORT/_clauses/BASE_NOTES）。
    def a4_fail(rows):
        return bool([r for r in rows if r[7] == "是" and r[4] != NB_BI]) or \
               bool([r for r in rows if r[7] == "否" and r[4] == NB_BI])

    def a6_fail(rows):
        return any(scene_subject(r[6])[1] is None or scene_subject(r[6])[0] in BANNED for r in rows)

    def a10_fail(rows):
        bis = {r[4] for r in rows}
        cns = {r[1] for r in rows}
        return (len(bis & cns) / len(cns)) >= BI_SELFPROOF_THRESHOLD

    def a4b_fail(rows):
        nb_dist = Counter(r["终裁处置类"] for r in rows if r["是否非业务表"] == "是")
        return bool([r for r in rows if r["是否非业务表"] == "是" and r["终裁处置类"] == "NORMAL"]) \
            or not set(nb_dist) <= {"T1", "T2", "EXCLUDE"}

    def a4b2_fail(rows):
        return bool([r for r in rows if r["是否非业务表"] == "否" and r["终裁处置类"] == "EXCLUDE"])

    def a22_fail(rows):
        t1_neg = [r for r in rows if r["终裁处置类"] == "T1"
                  and any(NEG_REPORT.search(c) for c in _clauses(r["判定证据1"] + "；" + r["判定证据2"]))]
        non_t1_rep = [r for r in rows if r["终裁处置类"] != "T1"
                      and any(REPORT_WORDS.search(c) and not NEG_REPORT.search(c) for c in
                              _clauses(r["判定证据1"] + "；" + r["判定证据2"]))]
        return bool(t1_neg) or bool(non_t1_rep)

    def a23_fail(rows):
        return any(v not in next(x for x in rows
                                 if (x["数据库名"], x["表英文名称"]) == k)["观察项/留痕"]
                   for k, v in BASE_NOTES.items())

    inj4 = [list(r) for r in out_rows]
    for r in inj4:
        if r[7] == "否":
            r[4] = NB_BI
            break
    inj6 = [list(r) for r in out_rows]
    inj6[0][6] = "用户在系统功能中查看并维护「" + inj6[0][1] + "」相关数据，用于业务处理与记录"
    inj10 = [list(r) for r in out_rows]
    for r in inj10:
        r[4] = r[1]          # BI 直接照抄表中文名 → 重合率 100%

    def ev_inj(key, patch):
        inj = [dict(r) for r in ev_rows]
        hit = [r for r in inj if (r["数据库名"], r["表英文名称"]) == key]
        if len(hit) != 1:
            raise KeyError("元断言注入点不存在或不唯一：%s（命中 %d）" % (str(key), len(hit)))
        hit[0].update(patch)
        return inj

    inj4b = ev_inj(("ai_label", "organization"), {"终裁处置类": "NORMAL"})           # 造 非业务∧NORMAL
    inj4b2 = ev_inj(("rpa_db", "tbl_jd_penalty_report"), {"终裁处置类": "EXCLUDE"})   # 造 业务∧EXCLUDE
    inj22 = ev_inj(("retail_pgs", "practice_good_record_report"), {"终裁处置类": "T1"})  # 证据自述非汇总→T1 同向违例
    inj23 = ev_inj(("retail_pgs", "practice_good_record_report"),
                   {"观察项/留痕": "（元断言注入）历史原留痕整段覆盖"})                 # 原留痕灭失

    a20_groups = [
        ("A4", a4_fail, out_rows, inj4),
        ("A6", a6_fail, out_rows, inj6),
        ("A10", a10_fail, out_rows, inj10),
        ("A4b", a4b_fail, ev_rows, inj4b),
        ("A4b2", a4b2_fail, ev_rows, inj4b2),
        ("A22", a22_fail, ev_rows, inj22),
        ("A23", a23_fail, ev_rows, inj23),
    ]
    add("A20", "元断言自证（R-U4）：七组门禁真表 ok 且注入反例均返红（MUL-168 扩面 3→7）",
        "；".join("%s 真表ok=%s 注入返红=%s" % (g, not f(base), f(inj)) for g, f, base, inj in a20_groups),
        "七组皆 真表ok=True 且 注入返红=True",
        all((not f(base)) and f(inj) for _, f, base, inj in a20_groups))

    # ---- 写自证件 ----
    self_csv = os.path.join(HERE, "S2_自证件_快速版.csv")
    with open(self_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言ID", "断言内容", "实测值", "阈值/期望", "结论"])
        w.writerows(A)

    # ---- 控制台摘要 ----
    n_pass = sum(1 for a in A if a[4] == "PASS")
    print("=" * 78)
    print("S2 表画像构建完成：%d 行 × 10 列" % len(out_rows))
    print("产物：%s  (md5 %s)" % (out_csv, md5))
    print("证据：%s" % ev_csv)
    print("自证：%s" % self_csv)
    print("-" * 78)
    for aid, desc, actual, expect, res in A:
        print("[%s] %-4s %s" % (res, aid, desc))
        if res == "FAIL":
            print("        实测=%s 期望=%s" % (actual, expect))
    print("-" * 78)
    print("断言 %d 条：PASS %d ／ FAIL %d" % (len(A), n_pass, len(A) - n_pass))
    print("是否非业务表：是 %d ／ 否 %d" % (nb_n, 72 - nb_n))
    print("终裁处置类：%s" % dict(sorted(finals.items())))
    print("distinct BI业务项：%d（业务表 %d 张）" % (len(bi_of_biz), len(biz_tables)))
    print("反自证重合率：%.2f%%（阈值 <%.0f%%）" % (rate * 100, BI_SELFPROOF_THRESHOLD * 100))
    print("=" * 78)
    return 0 if n_pass == len(A) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as _exc:   # M2（MUL-168）：崩溃不得保留旧 PASS 自证件（die() 走 SystemExit 不入此支，
        write_abort_cert(_exc)  # 且 die 均发生在任何产物落盘前，旧件旧值自洽，无假绿面）
        print("FATAL: 构建/断言阶段异常中止，自证件已改写为显式失败态（零 PASS 行）：%s: %s"
              % (type(_exc).__name__, _exc), file=sys.stderr)
        sys.exit(2)
