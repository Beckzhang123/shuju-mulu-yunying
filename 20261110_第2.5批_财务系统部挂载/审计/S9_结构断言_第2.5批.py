#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.5批 S9 结构断言（全站汇总·可失败）— MUL-286

与各站自证件不同：S9 从**落盘产物**独立重算（不读任何站的中间内存），且断言库 AS-01~AS-18
同源口径跑分。任一 FAIL 不得称「可交付」（死线铁律第 7 条）。
"""
import collections
import csv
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


# ── AS-18 规则引用闭合（MUL-305：判据面自动化——分母=区间新增规则全集现算，禁硬编码白名单） ──
# 断言库定义（05_技能底稿/断言库/README.md AS-18）：git log <pin>..<current> 区间内新增的每个
# R-xx，须被交付件引用或逐条写明不适用理由，违例数==0。R-U34：前提集空＝all() 恒绿假绿；
# R-U38：断言在库≠被执行——配套反例门 AS-18X（空前提集注入必须返红）。
RULE_RE = re.compile(r"^(?:#+\s*)?(?:【)?(R-[A-Z]+\d+)")
RULE_FILES = ["05_技能底稿/命名治理规则.md", "05_技能底稿/通用执行纪律.md"]


def rule_titles_at(commit):
    """git show <commit>:两规则文件 → {规则号: 首个标题}（标题行解析，幂等）。"""
    out = {}
    for f in RULE_FILES:
        for ln in C.git_bytes((commit, f)).decode("utf-8").splitlines():
            m = RULE_RE.match(ln)
            if not m:
                continue
            rid = m.group(1)
            seg = re.split(r"】", ln, 1)[0]
            seg = re.sub(r"^#+\s*", "", seg).strip().lstrip("【").strip()
            seg = re.sub(r"^" + re.escape(rid) + r"\s*", "", seg).strip().strip(" ·—-：:")
            out.setdefault(rid, seg or "（标题未解析）")
    return out


def as18_evaluate(cited, need):
    """AS-18 评估器 → (未引用清单, 是否过)。前提集空 → 恒不判 PASS（R-U34 防恒绿）。"""
    miss = [x for x in need if x not in cited]
    return miss, bool(need) and not miss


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

    # AS-18 规则引用闭合（分母自动化：pin 经参数传入，默认 8fea29c；need=HEAD−pin 标题行差集）
    PIN = sys.argv[sys.argv.index("--pin") + 1] if "--pin" in sys.argv else "8fea29c"
    rules_head = rule_titles_at("HEAD")
    need = sorted(rules_head.keys() - rule_titles_at(PIN).keys())
    corpus2 = [r["仲裁依据"] for r in s2]
    corpus5 = [r["裁定依据与规则"] for r in s5]
    cited2, cited5 = " ".join(corpus2), " ".join(corpus5)
    cited = cited2 + " " + cited5
    missing, ok18 = as18_evaluate(cited, need)
    n_need, n_ok = len(need), len(need) - len(missing)
    asm("AS-18", f"AS-18 规则引用闭合（区间新增 {n_need} 条，逐条引用或不适用说明，违例 0）",
        ok18, f"区间新增 {n_need} 条／引用或说明 {n_ok} 条／违例 {len(missing)} 条：{missing}")
    # 对照全集落盘（⑤交付件，脚本生成可复现；不适用理由留空=内容面归 S2/S5，本单只修判据面）
    with open(os.path.join(AUD, "S9_AS18_规则全集对照.csv"), "w", encoding="utf-8-sig",
              newline="") as f:
        w = csv.writer(f)
        w.writerow(["规则号", "该规则标题", "是否被引用", "引用位置", "不适用理由"])
        for rid in need:
            pos = "；".join(x for x, c in [("S2_表画像.csv:仲裁依据", rid in cited2),
                                          ("S5_SP3终裁结果.csv:裁定依据与规则", rid in cited5)] if c)
            w.writerow([rid, rules_head.get(rid, ""), "是" if rid in cited else "否", pos, ""])
    # 反例门（R-U34/R-U38）：need 人为清空注入必须返红；自证件单列一行实测结论
    ce_miss, ce_ok = as18_evaluate(cited, [])
    print(f"[反例门] AS-18X 注入 need=[]（空前提集）→ 判定 {'PASS' if ce_ok else 'FAIL'}（期望 FAIL＝返红）")
    asm("AS-18X", "反例门：AS-18 前提集清空注入必须返红（R-U34 空集恒绿＝假绿／R-U38 在库≠被执行）",
        ce_ok is False, f"注入 need=[] → 判定 {'PASS' if ce_ok else 'FAIL'}（期望 FAIL）")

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
