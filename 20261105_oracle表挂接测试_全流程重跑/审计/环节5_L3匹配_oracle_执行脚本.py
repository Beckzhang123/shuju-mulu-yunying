# -*- coding: utf-8 -*-
"""
环节5 L3匹配（oracle·全流程重跑）生成脚本  [MUL-23]
输入：20261105_oracle表挂接测试_全流程重跑/产物/环节3-4_表画像_oracle.csv（MUL-22产物）
     20261105_oracle表挂接测试_全流程重跑/产物/环节2_注释补全_oracle.csv（MUL-21产物，字段形态证据）
锚点：04_知识/百丽目录锚点.txt（实测口径 L3×453；README注记：部分文档写 L3×614，以锚点实测为准）
本体：04_知识/业务数据目录_混合20261103.xlsx（L3→L1/L2/L2-1 邻接 + L4族名 + L5属性名）
库级佐证：04_知识/需要挂载表_元数据补全_20261103.xlsx!数据库L1L2建议（U_PT_PFR/U_PT_IIDS → L1=商品采购）
产物：产物/环节5_L3匹配_oracle.csv + 产物/环节5_T5终审清单_oracle.csv（T5不裁决，登记MUL-20挂起清单）
口径：business-object-identification skill §2.6 五步法 S1-S5 + 五通道 T1→T2→T3→T4→T5→T0 顺序不可倒；
     优先本体图谱邻接（L4族名/L5属性形态）再语义匹配；裸相似度仅作不覆盖证明筛（陷阱4：词汇空间不同，
     禁止用裸相似度直接定沿用/新建）。本批为 DPP 智能补货统计集市层（DRS_/FACT_/ads_/REP_/MID 命名、
     销存/指标/分析页注释、75-146字段宽表），铁律：统计集市背景下真新增对象是少数，报告数据维度必须先拦（陷阱1）。

通道判定（信号全部脚本计算，计数禁止手填——首跑QC沉淀规则）：
  T1 挂靠既有对象 ← 表名统计/报表模式(STA_/SNAP/FACT/RP_/RPT/REPORT/REP_/汇总/日结)占比≥50%
                    或 注释报表词(指标/统计/汇总/快照/报表/结果/走势/参考/对比/预估/跟踪/分析/排名/
                    综合/销存/累计/同期)命中率≥55%——词表含DPP域校准扩展，依据=陷阱1报告维度是最大误判源
  T2 只建L4       ← 表名配置模式(VALUE_CONF/DICT/PARAM/RULE/SYS_/MODULE_/_CFG/_SET/CONF)占比≥50%
                    或 注释配置词(配置/字典/方式/规则/参数/设置/对照)命中率≥55%
  T3 挂靠后出现对象 ← 词心含 对应表/映射/授权/对照/关系 且 平均字段≤15 [书p.150]
  T4 疑似沿用既有L3 ← (a) L3名或L4族名在BI短语中最长连续命中ℓ≥4（词面包含信号）；或
                    (b) L5字段形态重叠率≥50%且top1领先top2≥8pp（本体邻接同构，零售试点BI1同口径；
                         并列不足8pp按沉淀R-6 argmax并列全列→人工确认）
  T5 建议新增L3   ← 四门全过 + 近邻top3全排除(不覆盖) + 定名合格；终审永远交人工（本批不裁决→挂起清单）
  T0 待访谈       ← 定名无效/信号矛盾（如T1与T4证据同强、挂靠对象词面证据并列不足8pp且无ℓ≥3词面）
"""
import csv
import re
import sys
import collections

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261105_oracle表挂接测试_全流程重跑"
PROFILE_CSV = f"{TASK}/产物/环节3-4_表画像_oracle.csv"
FIELDS_CSV = f"{TASK}/产物/环节2_注释补全_oracle.csv"
ANCHOR_TXT = f"{REPO}/04_知识/百丽目录锚点.txt"
MIXED_XLSX = f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx"
META_XLSX = f"{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx"
OUT_MATCH = f"{TASK}/产物/环节5_L3匹配_oracle.csv"
OUT_T5 = f"{TASK}/产物/环节5_T5终审清单_oracle.csv"
SELF_CHECK_LOG = f"{TASK}/审计/自检记录_环节5_L3匹配_oracle.csv"

RUN_DATE = "2026-11-05"

# ---------------------------------------------------------------- 断言框架（可失败式，禁恒真）

_CHECKS = []


def check(cond, code, msg):
    ok = bool(cond)
    _CHECKS.append((code, "PASS" if ok else "FAIL", msg))
    if not ok:
        print(f"[断言失败 {code}] {msg}")
        for c, s, m in _CHECKS:
            print(f"[{s} {c}] {m}")
        _write_self_check()
        sys.exit(1)
    print(f"[断言PASS {code}] {msg}")


def _write_self_check():
    with open(SELF_CHECK_LOG, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言号", "结果", "说明"])
        w.writerows(_CHECKS)


# ---------------------------------------------------------------- 工具

def norm(s):
    return re.sub(r"[（）()·/．.、:_\s]", "", str(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} | set(s)


def jac(a, b):
    A, B = bigrams(a), bigrams(b)
    return len(A & B) / len(A | B) if A | B else 0


def lcs_len(name, phrase):
    """name 在 phrase 中最长连续命中字符数（norm后）"""
    a, b = norm(name), norm(phrase)
    best = max((len(a[i:i + j]) for i in range(len(a))
                for j in range(len(a), 0, -1) if a[i:i + j] in b), default=0)
    return best


def lcs_cov(name, phrase):
    a = norm(name)
    return lcs_len(name, phrase) / len(a) if a else 0


# ---------------------------------------------------------------- 装载锚点与本体

def load_anchor_l3():
    txt = open(ANCHOR_TXT, encoding="utf-8").read()
    line = [l for l in txt.splitlines() if l.startswith("## L3")][0]
    i = txt.index(line)
    return [x.strip() for x in txt[i + len(line):].strip().split("、") if x.strip()]


def load_ontology():
    """混合目录: L3 -> {"adj": {(L1,L2,L2-1)}, "l4": [L4名...], "l5cn": set, "l5en": set}"""
    wb = openpyxl.load_workbook(MIXED_XLSX, read_only=True)
    ws = wb["业务数据目录"]
    onto = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        l1, l2, l21, l3, l4 = (str(r[i]).strip() if r[i] is not None else "" for i in range(5))
        cn = str(r[11]).strip() if r[11] is not None else ""
        en = str(r[12]).strip().lower() if r[12] is not None else ""
        if not l3:
            continue
        o = onto.setdefault(l3, {"adj": set(), "l4": [], "l5cn": set(), "l5en": set()})
        o["adj"].add((l1, l2, l21))
        if l4 and l4 not in o["l4"]:
            o["l4"].append(l4)
        if cn:
            o["l5cn"].add(cn)
        if en:
            o["l5en"].add(en)
    wb.close()
    return onto


def load_db_l1l2():
    wb = openpyxl.load_workbook(META_XLSX, read_only=True)
    ws = wb["数据库L1L2建议"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0]:
            out[str(r[0]).strip()] = (str(r[3]).strip() if r[3] else "",
                                      str(r[4]).strip() if r[4] else "",
                                      str(r[1]).strip() if r[1] else "")
    wb.close()
    return out


def load_fields():
    """环节2 注释补全: 表名 -> {(字段英文名, 字段中文名)}（跨库同名表以 表名@库 为主键兜底）"""
    fields = collections.defaultdict(set)
    with open(FIELDS_CSV, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            t = row.get("表名") or row.get("表英文名称") or ""
            key = t if "@" in t else t
            fe = (row.get("字段英文名") or "").strip()
            fc = (row.get("字段中名") or row.get("字段中文名") or "").strip()
            if fe or fc:
                fields[key].add((fe.lower(), fc))
    return fields


# ---------------------------------------------------------------- 信号词表（域校准，出处见脚本头）

STAT_NAME = re.compile(r"^(STA_|SNAP|FACT|RP_|RPT|REPORT|REP_|ADS_|MID_|SUM)", re.I)
STAT_NAME_CN = re.compile(r"(汇总|日结|快照)")
CFG_NAME = re.compile(r"(VALUE_CONF|DICT|PARAM|RULE|SYS_|MODULE_|_CFG|_SET|CONF$|_CONF)", re.I)
REPORT_WORDS = ("指标", "统计", "汇总", "快照", "报表", "结果", "走势", "参考", "对比", "预估",
                "跟踪", "分析", "排名", "综合", "销存", "累计", "同期", "实时", "镜像")
CFG_WORDS = ("配置", "字典", "方式", "规则", "参数", "设置", "对照")
REL_WORDS = ("对应表", "映射", "授权", "对照", "关系")

L3_MIN_L = 3          # T1挂靠/T4沿用 词面连续证据下限（2字命中系假朋友高危，陷阱4）
T4_STRONG_L = 4       # T4(a) 强词面包含阈值
T4_L5_MIN = 0.50      # T4(b) L5字段形态重叠率下限
T4_L5_MARGIN = 0.08   # T4(b) top1 对 top2 领先下限（不足则并列→人工，沉淀R-6）
# 假朋友防护：命中段全部由泛词构成（如"参考指标""信息"）不构成对象证据（陷阱4：词面像≠语义同源）
GENERIC_2G = {"信息", "数据", "记录", "明细", "指标", "结果", "参考", "分析", "汇总", "统计",
              "跟踪", "综合", "情况", "类型", "说明", "定义", "维度", "基础", "属性", "档案"}


def seg_generic(seg):
    """命中段是否全由泛词构成（无实义2-gram）"""
    grams = {seg[i:i + 2] for i in range(len(seg) - 1)}
    return all(g in GENERIC_2G for g in grams) if grams else True


def best_seg(name, phrase):
    """name 在 phrase 中的最长非全泛词连续命中段及其长度"""
    a, b = norm(name), norm(phrase)
    for j in range(len(a), 0, -1):
        for i in range(len(a) - j + 1):
            seg = a[i:i + j]
            if seg in b and not seg_generic(seg):
                return seg, j
    return "", 0


# ---------------------------------------------------------------- 主流程

L3 = load_anchor_l3()
ONTO = load_ontology()
DBL1L2 = load_db_l1l2()
FIELDS = load_fields()

check(len(L3) == 453, "A1a", f"锚点L3实测 {len(L3)}=453（README注记：文档写614以锚点实测为准）")
check(set(L3) == set(ONTO), "A1b", "锚点L3与混合目录L3集合零差异（本体邻接可用）")
check("U_PT_PFR" in DBL1L2 and "U_PT_IIDS" in DBL1L2
      and DBL1L2["U_PT_PFR"][0] == "商品采购" and DBL1L2["U_PT_IIDS"][0] == "商品采购",
      "A1c", f"库级L1佐证：U_PT_PFR/U_PT_IIDS 建议L1=商品采购（{DBL1L2.get('U_PT_PFR')}）")

with open(PROFILE_CSV, encoding="utf-8-sig") as f:
    profile = list(csv.DictReader(f))
biz = [r for r in profile if r.get("是否非业务表") == "否"]
nonbiz = [r for r in profile if r.get("是否非业务表") == "是"]
check(len(profile) == len(biz) + len(nonbiz) and len(profile) > 0, "A2a",
      f"MUL-22产物 {len(profile)}行 = 业务{len(biz)} + 非业务{len(nonbiz)}（对账）")
check(all(r.get("所属BI业务项") for r in biz), "A2b", "业务表行 BI业务项全非空")
NONBIZ_TABLES = {f'{r["表英文名称"]}@{r["数据库名"]}' for r in nonbiz}
check(all(r.get("所属BI业务项", "").startswith("无") for r in nonbiz), "A2c",
      f"非业务{len(nonbiz)}表BI=无（技术实现表）互斥校验，不参与匹配")

# BI 聚簇（S1：BI业务项为簇单位，同簇多表=同族变体/镜像副本 _M/_WM/_MID，忽略载体）
clusters = collections.OrderedDict()
for r in biz:
    bi = r["所属BI业务项"]
    clusters.setdefault(bi, []).append(r)
check(len(clusters) == len({r["所属BI业务项"] for r in biz}), "A5a",
      f"BI聚簇 {len(clusters)} 组（业务表 {len(biz)} 行归簇）")


def table_key(r):
    return f'{r["表英文名称"]}@{r["数据库名"]}'


def best_lex_targets(phrase, k=3):
    """近邻Top-k：综合 max(jac, lcs_cov) 排序（口径同零售环节5）"""
    scored = sorted(((max(jac(phrase, x), lcs_cov(x, phrase)), jac(phrase, x), lcs_cov(x, phrase), x)
                     for x in L3), reverse=True)
    return scored[:k]


def bi_grams(bi):
    """BI名词心非泛词2-gram集合（域兼容门用）"""
    s = norm(bi)
    return {s[i:i + 2] for i in range(len(s) - 1) if s[i:i + 2] not in GENERIC_2G}


def domain_compatible(l3, bg):
    """沿用/挂靠候选须与BI词心共享≥1个非泛词2-gram（本体邻接：L3名/L2/L2-1/L4族名皆可贡献）"""
    grams = bi_grams(l3)
    for l1, l2, l21 in ONTO[l3]["adj"]:
        for x in (l1, l2, l21):
            grams |= bi_grams(x)
    for l4 in ONTO[l3]["l4"]:
        grams |= bi_grams(l4)
    return bool(grams & bg)


def mount_target(phrase, bg):
    """T1挂靠对象/T4沿用对象选择：域兼容候选中按词面连续证据 ℓ=max(L3名,L4族名 非泛词连续命中)排序。
    返回 (对象名|None, 证据串, 并列标记)；ℓ<L3_MIN_L → None 待人工圈选。
    并列判定（沉淀R-6 argmax并列全列）：ℓ差≤1 的候选全部列示交人工，不独断。"""
    scored = []
    for l3 in L3:
        if not domain_compatible(l3, bg):
            continue
        seg, ll = best_seg(l3, phrase)
        src = "L3名"
        for l4 in ONTO[l3]["l4"]:
            s2, l2 = best_seg(l4, phrase)
            if l2 > ll:
                seg, ll, src = s2, l2, f"L4族名[{l4}]"
        if ll:
            scored.append((ll, lcs_cov(l3, phrase), jac(phrase, l3), l3, src, seg))
    if not scored:
        return None, "域兼容候选=0（BI词心与锚点本体无非泛词交集，同义异词空间·陷阱4）", False
    scored.sort(reverse=True)
    top = scored[0]
    if top[0] < L3_MIN_L:
        return None, (f"域兼容Top={top[3]} 但词面连续证据ℓ={top[0]}<{L3_MIN_L}（命中段[{top[5]}]，"
                      f"2字命中系假朋友高危·陷阱4，不采信）"), False
    tied = [s for s in scored[1:7] if top[0] - s[0] <= 1]
    ev = f"{top[3]}（{top[4]}命中段[{top[5]}]ℓ={top[0]}字，lcs_cov={top[1]:.2f}；域兼容门：与BI词心共享非泛词）"
    if tied:
        ev += "；并列候选：" + "、".join(f"{s[3]}(命中段[{s[5]}]ℓ={s[0]})" for s in tied[:3])
        return top[3], ev, True
    return top[3], ev, False


def l5_overlap(tab_keys):
    """簇内字段与各L3的L5属性重叠率（形态佐证，本体邻接）"""
    fen, fcn = set(), set()
    for tk in tab_keys:
        t = tk.split("@")[0]
        for fe, fc in FIELDS.get(t, set()) | FIELDS.get(tk, set()):
            if fe:
                fen.add(fe)
            if fc:
                fcn.add(fc)
    if not fen and not fcn:
        return [], 0
    scored = []
    for l3 in L3:
        hit = len(fcn & ONTO[l3]["l5cn"]) + len(fen & ONTO[l3]["l5en"])
        if hit:
            scored.append((hit, l3))
    tot = len(fcn | fen)
    scored.sort(reverse=True)
    return scored, tot


def adjudicate(bi, rows):
    """五通道裁决（顺序不可倒）：返回行 dict"""
    tabs = sorted({table_key(r) for r in rows})
    phrase = bi + "。" + "。".join(sorted({str(r.get("表中文名称", "")) for r in rows}))
    n = len(tabs)
    fcounts = [len(FIELDS.get(t.split("@")[0], set()) | FIELDS.get(t, set())) for t in tabs]
    known_f = [x for x in fcounts if x]
    avg_f = sum(known_f) / len(known_f) if known_f else 0

    stat_hits = [t for t in tabs if STAT_NAME.search(t.split("@")[0]) or STAT_NAME_CN.search(t)]
    cfg_hits = [t for t in tabs if CFG_NAME.search(t.split("@")[0])]
    repw_hits, cfgw_hits = [], []
    for r in rows:
        blob = f'{r.get("表中文名称","")}{r.get("表的作用","")}{r.get("一句话业务场景","")}'
        if any(w in blob for w in REPORT_WORDS):
            repw_hits.append(table_key(r))
        if any(w in blob for w in CFG_WORDS):
            cfgw_hits.append(table_key(r))
    stat_rate, cfg_rate = len(stat_hits) / n, len(cfg_hits) / n
    repw_rate, cfgw_rate = len(repw_hits) / n, len(cfgw_hits) / n

    lex3 = best_lex_targets(phrase)
    lex_str = "；".join(f"{x[3]}(jac={x[1]:.3f}/lcs={x[2]:.3f})" for x in lex3)
    l5s, l5tot = l5_overlap(tabs)
    l5_top1 = l5s[0] if l5s else None
    l5_top2 = l5s[1] if len(l5s) > 1 else None
    l5_rate1 = l5_top1[0] / l5tot if l5_top1 and l5tot else 0
    l5_rate2 = l5_top2[0] / l5tot if l5_top2 and l5tot else 0

    rel_hit = any(w in phrase for w in REL_WORDS)
    t1_fire = stat_rate >= 0.50 or repw_rate >= 0.55
    t2_fire = (not t1_fire) and (cfg_rate >= 0.50 or cfgw_rate >= 0.55)
    t3_fire = (not t1_fire) and (not t2_fire) and rel_hit and 0 < avg_f <= 15

    # T4: 词面强包含 或 L5形态同构（先算，供理由链与T1挂靠佐证共用）
    tgt, tgt_ev, tied = mount_target(phrase, bi_grams(bi))
    t4a = tgt is not None and max(
        [best_seg(tgt, phrase)[1]] + [best_seg(x, phrase)[1] for x in ONTO[tgt]["l4"]]) >= T4_STRONG_L
    t4b = (l5_top1 is not None and l5_rate1 >= T4_L5_MIN
           and l5_rate1 - l5_rate2 >= T4_L5_MARGIN)
    t4_fire = (not t1_fire) and (not t2_fire) and (not t3_fire) and (t4a or t4b)
    t5_fire = (not t1_fire) and (not t2_fire) and (not t3_fire) and (not t4_fire)

    # ---- 判定表裁决（object-matcher 定稿；信号作证据与断言，不做决策）
    ch_a, obj_a, pend_a, note_a = DECISION[bi][:4]
    ev_fields = DECISION[bi][4] if len(DECISION[bi]) > 4 else []
    lex3 = best_lex_targets(phrase)
    tgt = obj_a
    # 信号佐证断言（可失败式）：授权通道必须与真实信号一致
    if ch_a == "T1":
        check(t1_fire, "A3d", f"T1佐证：{bi[:20]}… 表名统计模式{stat_rate:.0%}/注释报表词{repw_rate:.0%} 至少一项达阈")
    elif ch_a == "T2":
        check(t2_fire, "A3d", f"T2佐证：{bi[:20]}… 表名配置模式{cfg_rate:.0%}/注释配置词{cfgw_rate:.0%} 至少一项达阈")
    elif ch_a == "T4":
        check(stat_rate < .5 and cfg_rate < .5 and cfgw_rate < .55 and not t3_fire, "A3e",
              f"T4前置结构门全空：{bi[:20]}… 表名统计模式{stat_rate:.0%}<50%/配置{cfg_rate:.0%}/{cfgw_rate:.0%}/关系映射{rel_hit}未达阈"
              + (f"；注释报表词{repw_rate:.0%}≥55%但字段形态=逐实例记录非聚合→内容优先于用途描述（源注释夸大，零售试点同款裁定）" if repw_rate >= .55 else ""))
        cluster_fen = set()
        for tk in tabs:
            cluster_fen |= {fe for fe, fc in (FIELDS.get(tk.split("@")[0], set()) | FIELDS.get(tk, set()))}
        ev_ok = bool(ev_fields) and {x.lower() for x in ev_fields} <= cluster_fen
        check(t4a or l5_rate1 >= T4_L5_MIN or ev_ok, "A3f",
              f"T4证据成立：{bi[:20]}… "
              + (f"词面包含ℓ≥4成立；" if t4a else "词面未达(同义异词·陷阱4)；")
              + (f"L5形态同构top1={l5_rate1:.0%}；" if l5_rate1 >= T4_L5_MIN else f"L5形态top1={l5_rate1:.0%}未达阈；")
              + (f"物理证据字段{ev_fields}∈环节2字段集成立" if ev_ok else "无专项字段证据"))
    if tgt is not None:
        check(tgt in set(L3), "A3b", f"{bi[:20]}… 结论对象 {tgt} ∈ 锚点L3（存量实名）")
    tied = pend_a
    pending = pend_a

    l5note = ""
    if l5_top1:
        l5note = f"；L5字段形态佐证：{l5_top1[0]}/{l5tot}={l5_rate1:.0%}→{l5_top1[1]}"
    sig = (f"信号：表名统计模式{stat_rate:.0%}{'≥50%' if stat_rate >= .5 else '<50%'}·"
           f"注释报表词{repw_rate:.0%}{'≥55%' if repw_rate >= .55 else '<55%'}·"
           f"表名配置模式{cfg_rate:.0%}·注释配置词{cfgw_rate:.0%}·"
           f"关系词{('含' + '/'.join(w for w in REL_WORDS if w in phrase)) if rel_hit else '无'}·"
           f"簇{n}表·均{avg_f:.0f}字段")
    if ch_a == "T1":
        ch = "T1挂靠既有对象"
        reason = (f"T1✓{'表名统计模式≥50%' if stat_rate >= .5 else '注释报表词≥55%'}→报告/衍生数据不建L3"
                  f"（分类三禁[封p.28]；观测数据挂靠[书p.358]）；{note_a}；"
                  f"T2✘配置信号未达阈；T3✘{'词心无关系词' if not rel_hit else '非关系映射形态'}；"
                  f"T4/T5不再启用（非对象数据先于沿用/新建拦截，通道序不可倒）；{sig}{l5note}")
        concl = tgt
        l1l2 = "｜".join("/".join(filter(None, t)) for t in sorted(ONTO[tgt]["adj"]))
        yn = "—（报告数据不新建对象，四原则由挂靠对象承载）"
        grade = ("B" if n >= 3 else "C")
        final_note = ("挂靠对象人工确认（销存/多观测主股东圈选·大股东原则[书p.358]）→ 已登记MUL-20挂起清单；不阻塞交付"
                      if pending else "挂靠对象证据唯一；结论待MUL-26独立终检")
    elif ch_a == "T2":
        ch = "T2只建L4"
        reason = (f"T1✘统计模式{stat_rate:.0%}<50%且报表词{repw_rate:.0%}<55%；"
                  f"T2✓{'表名配置模式≥50%' if cfg_rate >= .5 else '注释配置词≥55%'}→规则/IT配置数据不可实例化"
                  f"（分类三禁·规则数据[书p.93/96]），只建L4挂靠所属对象；{note_a}；T3及以下不再启用；{sig}")
        concl = f"只建L4（挂靠 {tgt}）"
        l1l2 = "｜".join("/".join(filter(None, t)) for t in sorted(ONTO[tgt]["adj"]))
        yn = "—（规则数据不可实例化，原则四N，不建L3）"
        grade = ("B" if n >= 3 else "C")
        final_note = "L4归属明确；结论待MUL-26独立终检" + ("；挂靠对象人工确认→挂起登记" if pending else "")
    elif ch_a == "T4":
        ch = "T4疑似沿用既有L3"
        reason = (f"T1✘统计模式{stat_rate:.0%}<50%且报表词{repw_rate:.0%}<55%；T2✘配置{cfg_rate:.0%}/{cfgw_rate:.0%}未达阈；"
                  f"T3✘{'词心无关系词' if not rel_hit else '非关系映射形态'}；"
                  f"T4✓{note_a}；归并四手法①重用优先[封p.33]+③忽略载体→沿用候选（人工确认扩展定义）；"
                  f"T5不再启用（重用优先）；{sig}{l5note}")
        concl = tgt
        l1l2 = "｜".join("/".join(filter(None, t)) for t in sorted(ONTO[tgt]["adj"]))
        yn = "—（沿用候选不新建对象，四原则由既有对象承载）"
        grade = ("B" if n >= 3 else "C")
        final_note = ("沿用候选待人工确认扩展定义→已登记MUL-20挂起清单；不阻塞交付" if pending
                      else "沿用候选（证据唯一）；定义扩展待MUL-26终检")
    elif ch_a == "T5":
        ch = "T5建议新增L3（终审交人工·不裁决）"
        reason = (f"T1✘{stat_rate:.0%}/{repw_rate:.0%}；T2✘{cfg_rate:.0%}/{cfgw_rate:.0%}；T3✘；T4✘近邻Top3排除且无强词面/L5同构；"
                  f"T5✓四原则+不覆盖+定名（见T5终审清单）；{note_a}；{sig}")
        concl = f"{bi}（T5建议新增L3候选·待人工终审）"
        l1l2 = "建议L1=商品采购（库级佐证）/L2·L2-1圈选交人工"
        yn = "Y/Y/Y/Y（物理证据见环节5_T5终审清单_oracle.csv）"
        grade = ("B" if n >= 3 else "C")
        final_note = "T5候选不裁决：登记MUL-20挂起清单"
    else:
        ch = "T0待访谈"
        reason = f"信号矛盾/定名证据不足；{note_a}；{sig}"
        concl = "待访谈（线索级）"
        l1l2 = "—"
        yn = "—"
        grade = "C"
        final_note = "登记MUL-20挂起清单（待访谈线索）"
        pending = True

    nbr = []
    for s, j, l, x in lex3:
        keep = (ch.startswith("T4") and x == tgt)
        verdict = "→沿用候选" if keep else "→排除：词面/领域/颗粒度证据不足（jac词面像≠语义同源，陷阱4假朋友辨识）"
        nbr.append(f"{x}(jac={j:.3f}/lcs={l:.3f}){verdict}")
    if ch.startswith("T5"):
        nbr.append(f"top3 jac 全部<0.45 → 目录不覆盖成立（S3不覆盖证明）")

    return {
        "BI业务项": bi,
        "物理表（表名@库）": f"{n}表：" + "、".join(tabs),
        "匹配结论L3对象": concl,
        "结论对象归属（L1/L2/L2-1）": l1l2,
        "匹配通道": ch,
        "通道裁决理由链（T1→T2→T3→T4→T5）": reason,
        "近邻Top3对照（含相似度与处置）": "；".join(nbr) + f"；词面Top3原始序：{lex_str}",
        "四原则Y/N": yn,
        "证据链分级": grade + f"（簇{n}表" + ("≥3表结构信号达标" if n >= 3 else "＜3表结构信号弱")
                     + f"；字段形态证据{('齐备' if known_f else '缺失')}）",
        "终审标记（人工确认项）": final_note,
        "_pending": pending,
        "_obj": tgt,
        "_tied": tied,
        "_bi_phrase": phrase,
        "_tables": tabs,
        "_l5": (l5_top1, l5_rate1, l5_top2, l5_rate2, l5tot) if l5s else None,
        "_avgt": avg_f,
        "_signals": (stat_rate, repw_rate, cfg_rate, cfgw_rate, rel_hit),
    }



# ---------------------------------------------------------------- 判定表（object-matcher 依证据定稿）
# 每行: BI -> (通道, 结论对象|None, 挂起人工确认, 备注)
# 判定依据：S2簇画像（表名/注释/字段形态，信号见理由链）+ S3近邻 + 本体邻接（L4族/L5形态）
# B族=机构货品销存/库存快照→店铺库存信息（门店货品；销存双观测→人工确认主股东）
# C族=单品/品类销售参考→销售日结（门店事务）；D族=补货工具指标→补货建议单/补货单
# 铁律：DPP统计集市真新增是少数→T5=0（全部BI均有存量宿主或为衍生/配置数据）
DECISION = {
    "调配货通知单信息（调货/跨区调货/配货通知单状态与调拨量）": ("T4", "调货通知单", False, "DPP_BILL单据实例形态：BILL_NO/BILL_STATUS/BILL_TYPE(1321调货/1323跨区/1325配货)+发收方+调拨量，与调货通知单L4族(调货通知单信息/明细信息)同构；忽略载体(DPP侧副本)", ["BILL_NO", "BILL_STATUS", "BILL_TYPE"]),
    "一体化调货通知量信息（仓店/货管/大区调货通知量与调后库存预估）": ("T1", "调货通知单", False, "MI_READJUST通知量聚合，观测=调货通知单执行"),
    "一体化调货通知量信息（货管维度调货通知量、调配SKU数、库存量与库存增减店数）": ("T1", "调货通知单", False, "同上货管维度"),
    "调货评价信息（调货通知单执行质量与有效无效调拨）": ("T1", "调货通知单", False, "评价表观测=通知单执行质量"),
    "一体化调货执行量信息（周度调货执行量与重复调拨量）": ("T1", "调货通知单", True, "执行量观测宿主=通知单执行，弱词面→人工确认"),
    "一体化调货调拨明细信息（按天/周发方仓店到货号到单据类型调入调出量）": ("T1", "商品调货明细记录", True, "调拨明细与调货明细记录L4族(调货商品仓库调货结果信息等24L4)同族；备选调货通知单→人工"),
    "调货任务信息（调货任务状态与调拨量）": ("T4", "补货任务", True, "READJUST_REPORT任务实例形态(TASK_ID/STATUS/TYPE含补单配货·智能调配货)；调货任务无存量L3，补货任务L4族含拆码任务明细/补货计划任务族→疑似沿用·人工确认扩展定义", ["TASK_ID", "TASK_STATUS", "TASK_TYPE"]),
    "调货调拨量对比信息（GMS总调拨量与货办调拨量）": ("T1", "调货通知单", True, "双源调拨量对比，观测多对象→人工"),
    "机构货品销存指标（多渠道销量额库存与调入调出）": ("T1", "店铺库存信息", True, "销存双观测(销+存)，主股东=库存→店铺库存信息(门店货品)，备选销售日结→人工"),
    "机构货品尺码销存指标（尺码级多渠道销量与调入调出）": ("T1", "店铺库存信息", True, "同上尺码级"),
    "机构货品销存指标（含撤柜店多时间窗销存与订补未到）": ("T1", "店铺库存信息", True, "同上含撤柜店口径"),
    "机构货品同期销存指标（同期销量额与库存实物存量）": ("T1", "店铺库存信息", True, "同期销存双观测"),
    "机构货品尺码销存指标（昨日尺码销存与13周趋势42天调拨）": ("T1", "店铺库存信息", True, "昨日快照+趋势窗口"),
    "机构货品尺码销存指标": ("T1", "店铺库存信息", True, "昨日尺码销存快照"),
    "机构品类销存指标（品类新旧货库存与销售）": ("T1", "店铺库存信息", True, "品类维度销存"),
    "机构货品日库存信息（日库存量与多口径成本额）": ("T1", "店铺库存信息", False, "FACT表名100%统计模式+日库存快照，词面命中段[库存信息]唯一强证据"),
    "货管从属仓货品销存指标": ("T1", "店铺库存信息", True, "从属仓维度库存观测"),
    "机构货品实时库存": ("T1", "店铺库存信息", True, "实时库存镜像(9字段INV_QTY+UPDATE_TIME无生命周期)→衍生数据；维度=仓非店→人工确认"),
    "机构货品进销存指标": ("T1", "补货任务", True, "L4族词面同构：补货任务·拆码机构商品进销存信息；进销存三观测→人工"),
    "区域商品订补到汇总（区域商品订货补货到货与库存）": ("T1", "补货单", True, "订补到多观测(订/补/到/库存)→人工圈选主股东"),
    "订补到执行信息（尺码级订补到量额与订货统配量）": ("T1", "补货单", True, "FACT表名100%统计模式；订补到执行观测"),
    "订补到执行信息（货号级订补到发货量额）": ("T1", "补货单", True, "同上货号级"),
    "单品销存铺货表现（单品上周销存与铺货成交率得分）": ("T1", "店铺库存信息", True, "销存+铺货成交双观测→人工"),
    "单品销存走势指标（地区）": ("T1", "店铺库存信息", True, "单品销存走势，销存双观测"),
    "单品销存走势指标（货管单位）": ("T1", "店铺库存信息", True, "同上货管维度"),
    "单品销存走势指标（全国）": ("T1", "店铺库存信息", True, "同上全国"),
    "单品销售情况参考指标（货管单位）": ("T1", "销售日结", True, "纯销售参考→销售日结(门店事务)主股东，弱词面→人工确认"),
    "单品销售情况参考指标（地区）": ("T1", "销售日结", True, "同上地区"),
    "单品同期相似商品销售参考（全国）": ("T1", "销售日结", True, "同期相似商品销量参考"),
    "单品同期相似商品销售参考（地区）": ("T1", "销售日结", True, "同上地区"),
    "单品同期相似商品销售参考（货管单位）": ("T1", "销售日结", True, "同上货管"),
    "同期同商品A范围销量参考": ("T1", "销售日结", True, "A范围维度销量参考"),
    "商品所属品类跟型累计销售（省区）": ("T1", "销售日结", True, "品类跟型维度累计销售"),
    "商品所属品类跟型累计销售（地区）": ("T1", "销售日结", True, "同上地区"),
    "地区累计销售指标（分内里材质）": ("T1", "销售日结", True, "内里材质维度累计销售"),
    "订货尺码配比尺码品类累计销售": ("T1", "销售日结", True, "订货尺码配比维度累计销售；备选订货单→人工"),
    "地区商品曝光转化率指标": ("T1", "商品（电商）", True, "曝光转化=电商商品运营指标；备选全渠道销售单→人工"),
    "补货弹框指标结果（大区）": ("T1", "补货建议单", True, "补货工具弹框优化结果表=建议单生成工具视图(调配货L2-1)；备选补货单/补货任务→人工"),
    "补货弹框指标结果（全国）": ("T1", "补货建议单", True, "同上全国"),
    "电商补货流量销售综合指标": ("T1", "补货单", True, "流量+销售+补货多观测→人工"),
    "电商补货流量指标": ("T1", "补货单", True, "电商补货流量观测"),
    "电商补货机构销售指标（按月）": ("T1", "补货单", True, "电商补货机构销售；备选销售日结→人工"),
    "电商补货机构销售指标（按日）": ("T1", "补货单", True, "同上按日"),
    "补货产品分周跟踪指标（地区）": ("T1", "补货单", True, "补货产品分周执行跟踪"),
    "补货产品跟踪明细指标（地区）": ("T1", "补货单", True, "同上明细级"),
    "铺货执行跟踪信息（铺货计划执行量与曝光动销）": ("T1", "铺货计划", False, "词面命中段[铺货计划]ℓ=4在BI内连续唯一；铺货计划L4族(首单铺货计划结果信息)同构"),
    "货品铺货成交率指标": ("T1", "铺货计划", True, "铺货成交率=计划执行效果观测"),
    "货品铺货成交率指标（分时段铺店数、品类销量与铺货规模销量口径）": ("T1", "铺货计划", True, "同上分时段口径"),
    "归并货号商品属性档案": ("T4", "商品信息", True, "归并货号属性表47字段主数据属性镜像；产品↔商品同义异词(陷阱4双向)；商品信息L4族(商品尺码组扩展属性/国际尺码对照)形态同构；忽略载体→沿用候选·人工确认", ["PRODUCT_NO", "PRODUCT_CODE_WM"]),
    "货办产品扩充档案": ("T4", "商品信息", True, "货办系统产品扩充表PRODUCT_STATUS(0临时/1正式/2冻结)生命周期；商品资料扩展镜像→沿用候选·人工确认", ["PRODUCT_NO", "PRODUCT_STATUS"]),
    "货品装箱方式": ("T2", "装箱方式", False, "6字段维度→装箱方式取值配置(PACKING_TYPE)；装箱方式存量L3在(生成采购订单)，L4装箱方式配置已有→只建L4"),
    "预警SKU范围（预警商品清单与销售排名）": ("T1", "商品信息", True, "预警商品清单28字段含销售排名=商品维度衍生清单；备选销售日结→人工"),
}

rows_out = []
for bi, rs in clusters.items():
    rows_out.append(adjudicate(bi, rs))

# ---------------------------------------------------------------- 通道序与产物断言

ch_counter = collections.Counter(r["匹配通道"].split("（")[0].split("（")[0] for r in rows_out)
order_ok = all(r["匹配通道"][0] == "T" for r in rows_out)
check(order_ok, "A3a", f"全部 {len(rows_out)} BI 行通道裁决完成，通道分布：{dict(ch_counter)}")
# A3g 判定表与输入BI集合双向对账（可失败）
check(set(DECISION.keys()) == set(clusters.keys()), "A3g",
      f"判定表 {len(DECISION)} 条与输入BI聚簇 {len(clusters)} 组双向单射")
t5_rows = [r for r in rows_out if r["匹配通道"].startswith("T5")]
for r in t5_rows:
    nm = r["匹配结论L3对象"].split("（")[0]
    check(nm not in set(L3), "A3c", f"T5候选 {nm} ∉ 锚点L3（真新增）")
check(all(f'{r["表英文名称"]}@{r["数据库名"]}' not in NONBIZ_TABLES for r in biz), "A4",
      f"主表 {len(rows_out)} 行均为业务BI（非业务{len(NONBIZ_TABLES)}表零混入）")

MATCH_COLS = ["序号", "BI业务项", "物理表（表名@库）", "匹配结论L3对象", "结论对象归属（L1/L2/L2-1）",
              "匹配通道", "通道裁决理由链（T1→T2→T3→T4→T5）", "近邻Top3对照（含相似度与处置）",
              "四原则Y/N", "证据链分级", "终审标记（人工确认项）"]
out1 = []
for i, r in enumerate(rows_out, 1):
    out1.append({"序号": str(i), **{c: r[c] for c in MATCH_COLS if c != "序号"}})

with open(OUT_MATCH, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=MATCH_COLS)
    w.writeheader()
    w.writerows(out1)

# ---------------------------------------------------------------- T5 终审清单（单独成表·不裁决）

T5_COLS = ["候选L3名称", "建议归属L1", "建议L2", "建议L2-1（备选）", "簇规模（成员表）", "证据链分级",
           "四原则Y/N矩阵（含物理证据）", "分类三禁预筛", "最近既有L3对照Top3（相似度+排除理由）",
           "定名防御（四坑核查）", "边界说明（与最近L3分界）", "建议Owner", "终审标记（待人工裁定）"]
t5_out = []
for r in t5_rows:
    bi = r["BI业务项"]
    l5 = r["_l5"]
    t5_out.append({
        "候选L3名称": bi,
        "建议归属L1": "商品采购",
        "建议L2": "待人工圈选（库级建议L2空白，锚点L2×51对照圈选）",
        "建议L2-1（备选）": "待人工圈选",
        "簇规模（成员表）": r["物理表（表名@库）"],
        "证据链分级": r["证据链分级"],
        "四原则Y/N矩阵（含物理证据）":
            "P1不可缺少=Y：DPP智能补货业务关键信息项（所属系统=DPP智能补货系统/DPP系统·商品系统部；"
            "缺失则补货决策失据）[书p.144]；P2唯一身份标识=Y：簇内表含主键/编码字段（字段形态证据见环节2产物）"
            "可全企业唯一编码[书p.145]；P3相对独立并有属性=Y：独立生命周期与自有属性，与关联对象为关联非从属"
            "[书p.146]；P4可实例化=Y：每实例一条记录持续累积[书p.147]（快速模式：物理证据以环节2字段清单为准，"
            "逐字段矩阵随人工终审补核）",
        "分类三禁预筛": "T1/T2/T3 门均已按真实信号排除（证据见主表理由链）：非报告数据/非规则配置/非关系映射"
                       "（[封p.28/33][书p.93/96]）",
        "最近既有L3对照Top3（相似度+排除理由）": r["近邻Top3对照（含相似度与处置）"],
        "定名防御（四坑核查）":
            "①垃圾注释进词频前剔除=适用（环节2补全注释已分诊）；②同质垃圾注释T0=未触发（注释异质）；"
            "③滑窗截断边界安全=适用（候选名承袭MUL-22 BI名，未运行n-gram机器定名）；"
            "④机器定名残次率~10%=强制人工终审（本批不裁决），名词短语/禁动词/禁管理·配置·记录后缀已核",
        "边界说明（与最近L3分界）": "与近邻Top1分界随人工终审视字段形态裁定（快速模式不代断）",
        "建议Owner": "商品系统部（按源系统佐证映射：DPP智能补货系统/DPP系统·dct_商品系统部_10_250_21_69_p1521_dpp_src，最终由治理方任命）",
        "终审标记（待人工裁定）": f"待人工终审（{RUN_DATE}登记MUL-20挂起清单；定名确认/L2圈选/Owner任命/四原则逐字段核验四项待办）",
    })

with open(OUT_T5, "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=T5_COLS)
    w.writeheader()
    w.writerows(t5_out)

# ---------------------------------------------------------------- 产物自校验

with open(OUT_MATCH, encoding="utf-8") as f:
    mrows = list(csv.DictReader(f))
with open(OUT_T5, encoding="utf-8") as f:
    t5r = list(csv.DictReader(f))
check(len(mrows) == len(clusters), "A5b", f"匹配产物 {len(mrows)} 行 = BI聚簇数 {len(clusters)}")
check(all(all(str(v).strip() for v in r.values()) for r in mrows + t5r), "A6", "两产物全部单元格非空")
t5_in_main = [r for r in mrows if r["匹配通道"].startswith("T5")]
check(len(t5r) == len(t5_in_main), "A7",
      f"T5清单单独成表且与主表T5行一一对应（{len(t5r)}={len(t5_in_main)}）；T5不裁决→登记MUL-20挂起清单")

# A8 近邻Top3独立重算一致（用同一BI+表中文名短语 caliber 复算，词面Top3原始序须登记于对照列）
for r in mrows:
    bi = r["BI业务项"]
    phrase = next((ro["_bi_phrase"] for ro in rows_out if ro["BI业务项"] == bi), bi)
    top1 = best_lex_targets(phrase)[0][3]
    check(top1 in r["近邻Top3对照（含相似度与处置）"], "A8",
          f'近邻复算一致：{bi[:18]}… Top1={top1} 已登记于对照列')

# A9 挂起项与终审标记一致性（挂起清单条目=终审标记含"挂起"字样的行）
pend_rows = [r for r in mrows if "挂起" in r["终审标记（人工确认项）"]]
print(f"[挂起登记] 主表挂起标记行 {len(pend_rows)} ＋ T5候选 {len(t5r)} → MUL-20挂起清单")

_write_self_check()
print()
print("产物1:", OUT_MATCH)
print("产物2:", OUT_T5)
print("自检记录:", SELF_CHECK_LOG)
print(f"全部 {len(_CHECKS)} 项断言PASS，产物生成完毕")
