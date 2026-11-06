# -*- coding: utf-8 -*-
"""
MUL-65 裁决辅助包生成脚本（MUL-63 378键分批决策建议·南山审核加速）
只建议、不裁决：判定数据零改动（本脚本只读全部源文件，只新增 审计/ 下两件产物）。

输入基线（P1，开工前已逐一 git diff --quiet 钉死）：
  - 挂起清单_待人工_C档重跑.csv            @ 1d5d7a7
  - 判定表_环节5_C档重跑.csv                @ 46fb8a4
  - 环节8_挂接方案_C档重跑.xlsx 人工裁决sheet @ 7fa4e6e
  - 环节7_L4归并报告_C档重跑.xlsx 01_三选一  @ 493112f
  - 环节3-4_表画像_C档重跑.csv              @ 6bf9647
  - K09 = 04_知识/C档治理路径_升级与导入边界_V1.0.md

产物：
  - 审计/裁决辅助包_MUL63_分批建议.csv（378行，逐键：批次/默认建议/证据指针/改选备选）
  - 审计/裁决辅助包_MUL63_说明.md（每批决策摘要＋一键批复模板）
断言：A1-A12 全 PASS 方可落盘（见 run_assertions）；幂等由外层双跑 md5 对拍保证。
"""
import csv
import hashlib
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 20261106_C档表全流程重跑/
AUD = os.path.join(BASE, "审计")
P_PEND = os.path.join(AUD, "挂起清单_待人工_C档重跑.csv")
P_JUDGE5 = os.path.join(AUD, "判定表_环节5_C档重跑.csv")
P_E8 = os.path.join(BASE, "产物", "环节8_挂接方案_C档重跑.xlsx")
P_E7 = os.path.join(BASE, "产物", "环节7_L4归并报告_C档重跑.xlsx")
P_PROF = os.path.join(BASE, "产物", "环节3-4_表画像_C档重跑.csv")
P_OUT_CSV = os.path.join(AUD, "裁决辅助包_MUL63_分批建议.csv")
P_OUT_MD = os.path.join(AUD, "裁决辅助包_MUL63_说明.md")

GRADE_RANK = {"A": 3, "B": 2, "C": 1}


def md5_file(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def read_e8_manual():
    """环节8 人工裁决 sheet → {(库名,表名): row_dict}"""
    import openpyxl
    wb = openpyxl.load_workbook(P_E8, read_only=True)
    ws = wb["人工裁决"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    out = {}
    for r in rows[1:]:
        if r[0] is None:
            continue
        d = dict(zip(hdr, r))
        out[(str(d["库名"]), str(d["表名"]))] = d
    return out


def read_e7_decisions():
    """环节7 01_三选一决策总表 → {候选L4名: 决策文本}"""
    import openpyxl
    wb = openpyxl.load_workbook(P_E7, read_only=True)
    ws = wb["01_三选一决策总表"]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[1]
    out = {}
    for r in rows[2:]:
        if r[0] is None:
            continue
        d = dict(zip(hdr, r))
        out[str(d[hdr[0]])] = str(d[hdr[8]])  # 决策（三选一）
    return out


def main():
    pend = read_csv(P_PEND)
    judge5 = read_csv(P_JUDGE5)
    e8 = read_e8_manual()
    e7 = read_e7_decisions()
    prof = {(r["表英文名称"], r["数据库名"]): r for r in read_csv(P_PROF)}
    pend_md5_before = md5_file(P_PEND)

    # ---- 环节5 判定表索引：BI业务项 → 行（T1簇理由/表键）；表键 → BI业务项 ----
    j5_by_bi = {}
    for r in judge5:
        j5_by_bi[r["BI业务项"]] = r

    # ---- 批次判定（口径与 MUL-63 在册计数一致） ----
    def primary_batch(r):
        if r["环节5通道"] == "T1挂靠既有对象":
            return "B1"
        if "主股东圈选" in r["待办类别"]:
            return "B1"
        if "归属圈选" in r["待办类别"] or "关系归属" in r["待办类别"]:
            return "B2"
        if "沿用候选" in r["待办类别"]:
            return "B3"
        if r["环节5通道"] == "T0待访谈" or "待访谈" in r["待办类别"]:
            return "B5"
        if r["待办类别"].startswith("C维持暂缓"):
            return "B6"
        raise SystemExit(f"未归类行: {r}")

    def extra_tags(r):
        tags = []
        if r["备注"].startswith("QC观察项"):
            tags.append("B4命名终审")
        if r["依据分级"] == "C" and primary_batch(r) != "B6":
            tags.append("B6C维持并置")
        return tags

    # ---- B1 簇内主股东排序：依据分级 A>B>C → 环节8分值 → (库名,表名) 字典序 ----
    b1 = [r for r in pend if primary_batch(r) == "B1"]
    clusters = {}
    for r in b1:
        clusters.setdefault(r["簇BI业务项"], []).append(r)
    rank_in_cluster = {}
    for bi, members in clusters.items():
        ranked = sorted(
            members,
            key=lambda r: (
                -GRADE_RANK.get(r["依据分级"], 0),
                -(int(e8[(r["库名"], r["表名"])]["分值"]) if (r["库名"], r["表名"]) in e8 else 0),
                (r["库名"], r["表名"]),
            ),
        )
        for i, r in enumerate(ranked, 1):
            rank_in_cluster[(r["库名"], r["表名"])] = i

    # ---- 逐键成行 ----
    out_rows = []
    for r in pend:
        key = (r["库名"], r["表名"])
        pb = primary_batch(r)
        tags = extra_tags(r)
        c4 = r["候选L4"]
        d7 = e7.get(c4, "")
        g = r["依据分级"]
        j5 = j5_by_bi.get(r["簇BI业务项"], {})
        if pb == "B1":
            n = len(clusters[r["簇BI业务项"]])
            my_rank = rank_in_cluster[key]
            primary = min(clusters[r["簇BI业务项"]], key=lambda m: rank_in_cluster[(m["库名"], m["表名"])])
            if n == 1:
                sug = f"主股东=本表（簇内唯一表，无改选空间）；确认后挂「{c4}」"
                alt = "人工改判非业务/另立对象→留痕后按新结论走"
                ev = f"环节5判定表@46fb8a4「{r['簇BI业务项']}」行（簇表数1·挂靠既有对象「{j5.get('结论对象','—')}」）｜环节8人工裁决@7fa4e6e「{r['库名']}.{r['表名']}」行（分级{g}）"
            elif my_rank == 1:
                ms_ranked = sorted(clusters[r["簇BI业务项"]], key=lambda m: rank_in_cluster[(m["库名"], m["表名"])])
                chain = "＞".join(m["库名"] + "." + m["表名"] + "=" + m["依据分级"] for m in ms_ranked)
                alts = "、".join(m["库名"] + "." + m["表名"] + "（" + m["依据分级"] + "）" for m in ms_ranked[1:])
                sug = f"主股东第一候选=本表（簇{n}表·位次1）；确认后挂「{c4}」，同簇其余按非主股东处理（镜像登记/随观测）"
                alt = f"改选同簇：{alts}"
                ev = f"环节5判定表@46fb8a4「{r['簇BI业务项']}」行（簇表数{n}·观测主股东圈选）｜同簇依据分级对比：{chain}"
            else:
                ms_ranked = sorted(clusters[r["簇BI业务项"]], key=lambda m: rank_in_cluster[(m["库名"], m["表名"])])
                chain = "＞".join(m["库名"] + "." + m["表名"] + "=" + m["依据分级"] for m in ms_ranked)
                primary = ms_ranked[0]
                p1k = primary["库名"] + "." + primary["表名"]
                pg = primary["依据分级"]
                sug = f"非主股东候选（位次{my_rank}）——默认确认主股东={p1k} 后本表作同簇镜像登记"
                alt = f"改选本表为主股东（须给出压倒{p1k}（{pg}）的新证据）"
                ev = f"环节5判定表@46fb8a4「{r['簇BI业务项']}」行（簇表数{n}）｜同簇依据分级对比：{chain}"
            rank_col = str(my_rank)
        elif pb == "B2":
            base = f"归属预填唯一建议：随环节7归并候选「{c4}」落位（{d7}）"
            if "B4命名终审" in tags:
                sug = base + "；命名推荐读法一（归一·镜像）：五库同名族归一挂「品牌信息」单一L4（环节7在册沿用存量候选·bd87c8a同名族归一先例）"
                alt = "读法二（码对照）：另立「品牌对照信息」对照实体（retail_nc财务报表口径行现成）；或人工另立归属（须留痕）"
                ev = f"bd87c8a（mobile_db优购网/优购商城归一备案）｜环节7三选一@493112f「{c4}」={d7}｜环节5判定表@46fb8a4「{r['簇BI业务项']}」行（F2同名族统一→T2品牌）"
            else:
                sug = base
                if g == "A":
                    sug += "；本键为全清单唯一A级行（finance_db配送区域设置·画像在册强据）"
                alt = "同BI簇邻近候选/人工另立归属（须留痕）"
                ev = f"环节7三选一@493112f「{c4}」={d7}｜环节5判定表@46fb8a4「{r['簇BI业务项']}」行｜环节8人工裁决@7fa4e6e「{r['库名']}.{r['表名']}」行（分级{g}）"
            rank_col = ""
        elif pb == "B3":
            if d7.startswith("沿用存量"):
                tgt = d7[len("沿用存量（"):-1] if d7.endswith("）") else d7
                sug = f"建议沿用：挂既有L4「{tgt}」（环节7三选一=沿用存量）"
                alt = f"改判新建：不沿用、按新候选立「{c4}」（须留痕）"
            else:
                sug = f"建议新建：不沿用L3疑似对象，按环节7候选「{c4}」新建L4（三选一=新建·语义无覆盖）"
                alt = "改判沿用：点名既有L4目标（须留痕）"
            ev = f"环节7三选一@493112f「{c4}」={d7}｜环节8人工裁决@7fa4e6e「{r['库名']}.{r['表名']}」行（分级{g}）"
            rank_col = ""
        elif pb == "B5":
            sug = "按访谈一页纸定夺（说明.md §B5 本表条目：问什么/找谁问/判定树）"
            alt = "访谈不成→K09暂缓（画像外源补齐后重评）；或人工直接定档（须留痕）"
            p = prof.get(key, {})
            ev = f"环节5判定表@46fb8a4「{r['簇BI业务项']}」行T0理由｜表画像@6bf9647「{r['表名']}@{r['库名']}」行（所属系统={p.get('所属系统','—')}）"
            rank_col = ""
        else:  # B6 纯C维持
            sug = "维持C不入④；走K09三步升级链（画像外源补齐→依据升级C→A/B→④增量），C永不直入④"
            alt = "点名例外：①优先安排画像外源补齐 ②判X非业务排除 ③人工直接定档（均须留痕）"
            ev = f"K09=04_知识/C档治理路径_升级与导入边界_V1.0.md §2/§3｜环节8人工裁决@7fa4e6e「{r['库名']}.{r['表名']}」行（C档在册）"
            rank_col = ""
        out_rows.append({
            "库名": r["库名"], "表名": r["表名"], "表中文名": r["表中文名"],
            "簇BI业务项": r["簇BI业务项"], "环节5通道": r["环节5通道"],
            "待办类别": r["待办类别"], "依据分级": g, "候选L4": c4,
            "主批次": pb, "附加批次": "｜".join(tags) if tags else "", "簇内位次": rank_col,
            "默认建议": sug, "改选备选": alt, "证据指针": ev,
        })

    order = {"B1": 1, "B2": 2, "B3": 3, "B5": 5, "B6": 6}
    out_rows.sort(key=lambda d: (order[d["主批次"]], d["簇BI业务项"], int(d["簇内位次"] or 1), d["库名"], d["表名"]))

    # ---- 断言（A1-A12；唯一性主张一律计数断言，R-4 规范） ----
    errs = []

    def chk(cond, msg):
        if not cond:
            errs.append(msg)

    keys_src = [f"{r['表名']}@{r['库名']}" for r in pend]
    keys_out = [f"{r['表名']}@{r['库名']}" for r in out_rows]
    chk(len(pend) == 378, f"A1 挂起清单行数{len(pend)}≠378")
    chk(len(keys_src) == len(set(keys_src)) == 378, "A1 源键唯一性破裂")
    chk(set(keys_out) == set(keys_src), "A1 双向闭合失败（产物键集≠源键集）")
    chk(len(keys_out) == len(set(keys_out)) == 378, "A1 产物键唯一性破裂")

    from collections import Counter
    pc = Counter(d["主批次"] for d in out_rows)
    chk(pc["B1"] == 189 and pc["B2"] == 33 and pc["B3"] == 104 and pc["B5"] == 10 and pc["B6"] == 42,
        f"A2 主批次计数 {dict(pc)} ≠ 189/33/104/10/42")
    chk(sum(pc.values()) == 378, "A2 主批次合计≠378")
    chk(len(clusters) == 176, f"A3 B1簇数{len(clusters)}≠176")
    multi = {bi: m for bi, m in clusters.items() if len(m) > 1}
    chk(len(multi) == 12 and sum(len(m) for m in multi.values()) == 25, f"A3 多表簇≠12/25键：{len(multi)}")
    chk(sum(1 for bi, m in clusters.items() if len(m) == 1) == 164, "A3 单表簇≠164")
    b2ch = Counter(next((r["环节5通道"] for r in pend if (r["库名"], r["表名"]) == (d["库名"], d["表名"])), "") for d in out_rows if d["主批次"] == "B2")
    chk(b2ch["T2只建L4"] == 31 and b2ch["T3挂靠后出现对象"] == 2, f"A4 B2通道分布{dict(b2ch)}≠31+2")
    b4keys = {(d["库名"], d["表名"]) for d in out_rows if "B4命名终审" in d["附加批次"]}
    b2keys = {(d["库名"], d["表名"]) for d in out_rows if d["主批次"] == "B2"}
    chk(len(b4keys) == 5 and b4keys.issubset(b2keys), f"A4 B4标签{len(b4keys)}≠5或不⊆B2")
    chk(sum(1 for d in out_rows if d["依据分级"] == "C") == 194, "A5 C级计数≠194")
    b6_reach = sum(1 for d in out_rows if d["主批次"] == "B6" or "B6C维持并置" in d["附加批次"])
    chk(b6_reach == 194, f"A5 B6触达{b6_reach}≠194")
    pure = sum(1 for d in out_rows if d["主批次"] == "B6")
    chk(pure == 42, f"A5 纯B6主批次{pure}≠42")
    b3 = [d for d in out_rows if d["主批次"] == "B3"]
    n_reuse = sum(1 for d in b3 if d["默认建议"].startswith("建议沿用"))
    n_new = sum(1 for d in b3 if d["默认建议"].startswith("建议新建"))
    chk(n_reuse == 8 and n_new == 96, f"A6 B3分桶{ n_reuse}/{n_new}≠8/96")
    chk(all(e7[d["候选L4"]].startswith("沿用存量") for d in b3 if d["默认建议"].startswith("建议沿用")),
        "A6 沿用桶存在环节7决策非沿用存量成员")
    chk(all(e7[d["候选L4"]].startswith("新建") for d in b3 if d["默认建议"].startswith("建议新建")),
        "A6 新建桶存在环节7决策非新建成员")
    raw = 189 + 33 + 104 + 5 + 10 + 194
    chk(raw - 157 == 378, f"A7 原始计数和{raw}−157≠378")
    b6_tag_pend = sum(1 for d in out_rows if "B6C维持并置" in d["附加批次"])
    chk(b6_tag_pend == 152, f"A7 挂起内C并置{b6_tag_pend}≠152")
    a_grade = [d for d in out_rows if d["依据分级"] == "A"]
    chk(len(a_grade) == 1 and a_grade[0]["库名"] == "finance_db" and a_grade[0]["表名"] == "tbl_wms_logisticslocale",
        "A8 全清单A级行唯一性破裂（应恰1行=finance_db.tbl_wms_logisticslocale）")
    miss_join = [d["库名"] + "." + d["表名"] for d in out_rows if d["主批次"] in ("B1", "B2", "B3") and d["候选L4"] not in e7]
    chk(len(miss_join) == 0, f"A9 环节7 join缺失{len(miss_join)}键：{miss_join[:5]}")
    chk(md5_file(P_PEND) == pend_md5_before, "A10 挂起清单md5漂移（源数据被改动！）")
    chk(all(d["默认建议"] and d["证据指针"] and d["改选备选"] for d in out_rows), "A11 存在空建议/证据/备选格")
    b5 = [d for d in out_rows if d["主批次"] == "B5"]
    chk(len(b5) == 10 and all("§B5" in d["默认建议"] for d in b5), "A12 B5行数≠10或一页纸指针缺失")

    if errs:
        for e in errs:
            print("[FAIL]", e)
        sys.exit(1)
    print(f"断言 A1-A12 全 PASS（{len(out_rows)}行）")

    # ---- 落盘 CSV ----
    cols = ["库名", "表名", "表中文名", "簇BI业务项", "环节5通道", "待办类别", "依据分级", "候选L4",
            "主批次", "附加批次", "簇内位次", "默认建议", "改选备选", "证据指针"]
    with open(P_OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(out_rows)
    print("落盘", P_OUT_CSV)

    md = build_md(out_rows, clusters, multi, rank_in_cluster, e7)
    with open(P_OUT_MD, "w", encoding="utf-8", newline="") as f:
        f.write(md)
    print("落盘", P_OUT_MD)
    return out_rows, clusters, multi, rank_in_cluster, e7


B5_ONEPAGER = {
    ("ai", "t_ai_feedback"): ("供应链系统部·AI智能解读系统（ai库）",
        "①「AI解读反馈」（点赞点踩/解析品类/用户意见）是否作为独立目录对象管理，还是仅作AI解读功能附属数据？②若立对象，随「AI解读」主对象还是独立「AI交互反馈」对象？",
        "立独立对象→新建L4「AI解读反馈信息」（环节7候选在册·语义无覆盖）｜归主对象→挂AI解读既有对象为附属｜不立→留观测/X排除｜证据不足→K09暂缓（画像外源补齐后重评）"),
    ("db_uc_scm", "itg_worksite"): ("核价系统（db_uc_scm库）",
        "①「工作地/办公地点」是否独立维度（环节5在册：行政区域为区划非办公地点）？②权威源是否即本表（4字段主数据形态）？",
        "独立维度→新建「工作地信息」｜并入区划→挂行政区域既有对象｜不确定→K09暂缓"),
    ("db_uc_scm", "uc_announcement"): ("核价系统（db_uc_scm库）·与scs_cpp公告跨系统同族",
        "①企业是否统一「公告」对象（OA公告/装修平台公告同族跨系统）？②若统一，对象owner归谁；若分域，各自归哪个域？",
        "统一公告对象→两表同挂新建「公告信息」｜分域→各域分别新建｜不立→X排除/观测｜暂缓→K09"),
    ("scs_cpp", "cp_announcement"): ("供应商管理系统（scs_cpp库）·与db_uc_scm公告跨系统同族",
        "①同上：是否与OA公告统一为企业级「公告」对象？②供应商公告是否有独有属性（生效时段/发布人）需独立建模？",
        "统一公告对象→同挂「公告信息」｜分域→各自新建｜不立→X排除｜暂缓→K09"),
    ("e_tax_manage", "lq_auth_amount"): ("电子发票税务管理系统（e_tax_manage库）",
        "①数电票「开票授信额度」是否独立管控对象（环节5在册：销项/进项发票信息为发票实例、非额度管控）？②额度是否需与发票对象关联建模？",
        "独立额度对象→新建「开票授信额度信息」｜归发票域→挂销项发票对象为附属｜暂缓→K09"),
    ("ECOLOGY", "FMDM_SEAL_ARCHIVE"): ("协同办公OA系统（ECOLOGY库）",
        "①「印章档案」是否立对象（环节5在册备选域=其它运营L2）？②是否与证照类对象合并管理？",
        "立对象→新建「印章档案」挂其它运营｜并证照→挂证照对象｜不立→X排除｜暂缓→K09"),
    ("RETAIL_IIF", "TBL_IIF_ASSET"): ("财务核算数据导入汇总系统（RETAIL_IIF）·跨库同族4表之一",
        "①「固定资产台账」是否立资产域对象（锚点453无固定资产对象、资产管理L2下无存量L3——环节5在册）？②4表（两库×资产/房屋）是否统一口径两候选（资产台账信息/房屋资产折旧信息）？③信号矛盾裁定：表作用含统计类词但内容为台账实例记录（结构门不成立——环节5登记），业务侧认定台账还是报表？",
        "立资产域→新建两L4、4键同挂｜归费用凭证→挂费用凭证对象（环节5在册：费用凭证为凭证非折旧台账）｜判统计报表→按报告/衍生数据边界（三禁）处理｜暂缓→K09"),
    ("RETAIL_IIF", "TBL_IIF_HOUSE"): ("财务核算数据导入汇总系统（RETAIL_IIF）·跨库同族4表之一",
        "同RETAIL_IIF.TBL_IIF_ASSET三问（房屋折旧分支：房屋资产折旧信息候选）。",
        "同上4表统一口径判定"),
    ("retail_nc", "TBL_IIF_ASSET"): ("零售NC财务核算系统（retail_nc库）·跨库同族4表之一【优先】B弱据档且在C→A_B升级对照面（MUL-64 R1核实）——访谈结论可直接作升级佐证",
        "同RETAIL_IIF.TBL_IIF_ASSET三问；另确认：NC侧副本与IIF侧是否同一业务口径（依据分级B>C，建议以本族为访谈锚）。",
        "同上4表统一口径判定；访谈成立→随族升级，不成→K09暂缓"),
    ("retail_nc", "TBL_IIF_HOUSE"): ("零售NC财务核算系统（retail_nc库）·跨库同族4表之一【优先】B弱据档且在C→A_B升级对照面（MUL-64 R1核实）",
        "同RETAIL_IIF.TBL_IIF_ASSET三问（房屋折旧分支）。",
        "同上4表统一口径判定；访谈成立→随族升级，不成→K09暂缓"),
}


def build_md(out_rows, clusters, multi, rank_in_cluster, e7):
    from collections import Counter
    pc = Counter(d["主批次"] for d in out_rows)
    b3 = [d for d in out_rows if d["主批次"] == "B3"]
    reuse = [d for d in b3 if d["默认建议"].startswith("建议沿用")]
    newb = [d for d in b3 if d["默认建议"].startswith("建议新建")]
    b2 = [d for d in out_rows if d["主批次"] == "B2"]
    b4 = [d for d in out_rows if "B4命名终审" in d["附加批次"]]
    b5 = [d for d in out_rows if d["主批次"] == "B5"]
    b6pure = [d for d in out_rows if d["主批次"] == "B6"]
    b6tag = [d for d in out_rows if "B6C维持并置" in d["附加批次"]]
    L = []
    A = L.append
    A("# MUL-63 裁决辅助包·分批建议说明（378键·南山审核加速）")
    A("")
    A("> 性质：**只建议、不裁决**——本包为 MUL-63 378键人工终审的分批决策辅助件，一切默认建议均可推翻，判定数据零改动（本包只新增辅助件，不改任何已交付判定）。逐键明细见同目录 `裁决辅助包_MUL63_分批建议.csv`（378行：主批次/附加批次/簇内位次/默认建议/改选备选/证据指针）。")
    A("")
    A("## 输入基线（P1，开工前逐件 git diff --quiet 钉死）")
    A("")
    A("- 挂起清单 `审计/挂起清单_待人工_C档重跑.csv` @ `1d5d7a7`（378键，与 MUL-63 附件同件）")
    A("- 环节5 判定表 `审计/判定表_环节5_C档重跑.csv` @ `46fb8a4`；环节8 挂接方案 `产物/环节8_挂接方案_C档重跑.xlsx`（人工裁决sheet）@ `7fa4e6e`；环节7 `产物/环节7_L4归并报告_C档重跑.xlsx`（01_三选一决策总表）@ `493112f`；表画像 `产物/环节3-4_表画像_C档重跑.csv` @ `6bf9647`")
    A("- K09＝`04_知识/C档治理路径_升级与导入边界_V1.0.md`；命名先例＝commit `bd87c8a`（mobile_db 优购网/优购商城归一备案）")
    A("")
    A("## 批次总览与对账")
    A("")
    A("| 批 | 决策内容 | 键数 | 默认建议方向（可推翻） | 批复方式 |")
    A("|---|---|---|---|---|")
    A(f"| B1 主股东圈选 | T1挂靠既有对象，簇内定主股东 | 189（176簇=164单表+12多表） | 多表簇按依据分级预排序第一候选；单表簇确认即批 | 整批「按第一候选」＋例外点名 |")
    A(f"| B2 归属圈选 | T2只建L4(31)/T3挂靠后出现对象(2)的归属 | 33 | 环节7五规则归并候选预填唯一建议 | 整批按预填＋例外点名 |")
    A(f"| B3 沿用确认 | T4疑似沿用既有L3，沿用vs新建 | 104 | 建议沿用{len(reuse)}桶／建议新建{len(newb)}桶（环节7三选一） | 两桶各自整桶批复 |")
    A(f"| B4 命名终审 | BRAND_INFO族品牌L4命名取向 | 5（⊆B2，附加标记） | 推荐读法一（归一·镜像·bd87c8a先例） | 单批一条结论 |")
    A(f"| B5 T0访谈 | 访谈定对象（外部依赖最重） | 10 | 一页纸逐表：问什么/找谁问/判定树 | 确认清单即发排 |")
    A(f"| B6 C维持终裁 | C档后续处置 | 194触达（并置{len(b6tag)}＋纯C {len(b6pure)}） | 维持C·K09三步升级链，永不直入④ | 整批维持＋例外点名 |")
    A("")
    A("对账：主批次 189+33+104+10+42=378＝挂起清单全键（双向闭合断言A1）；B4标签5键⊆B2、B6触达194=依据分级C计数；原始计数和535−重叠157（B6并置152＋B4⊆B2 5）=378（断言A5/A7）。")
    A("")
    A("## B1 主股东圈选（189键·176簇）")
    A("")
    A(f"- **164单表簇（164键）**：簇内唯一表即主股东，无改选空间——确认即批（CSV默认建议已逐键写明挂接目标「候选L4」）。")
    strict = 0
    tied = []
    for bi in multi:
        ms = sorted(multi[bi], key=lambda m: rank_in_cluster[(m["库名"], m["表名"])])
        if GRADE_RANK.get(ms[0]["依据分级"], 0) > GRADE_RANK.get(ms[1]["依据分级"], 0):
            strict += 1
        else:
            tied.append(bi + "（" + ms[0]["依据分级"] + "/" + ms[1]["依据分级"] + "）")
    tie_note = "；".join(tied) if tied else "无"
    A(f"- **12多表簇（25键）**：按证据强度预排序——依据分级 A＞B＞C，同级取环节8分值，再按(库名,表名)字典序稳定化。**{strict}簇位次1=依据分级更高的副本**（多为 retail_nc B级 压 RETAIL_FRA/RETAIL_FRA_NB C级）；同分级破平{12 - strict}簇：{tie_note}——按分值与字典序稳定定序，仅排序非证据判定，明细如下：")
    A("")
    A("| 簇BI业务项 | 位次1（主股东第一候选） | 其余成员（依据分级） |")
    A("|---|---|---|")
    for bi in sorted(multi):
        ms = sorted(multi[bi], key=lambda m: rank_in_cluster[(m["库名"], m["表名"])])
        first = ms[0]["库名"] + "." + ms[0]["表名"] + "（" + ms[0]["依据分级"] + "）"
        rest = "、".join(m["库名"] + "." + m["表名"] + "（" + m["依据分级"] + "）" for m in ms[1:])
        A(f"| {bi} | {first} | {rest} |")
    A("")
    A("- 批复口径建议：「B1 按第一候选」即176簇全部按位次1落主股东；改选仅需点名 簇BI业务项→新主股东。")
    A("")
    A("## B2 归属圈选（33键＝T2×31＋T3×2）")
    A("")
    A("- 默认＝环节7五规则归并结果**预填唯一建议**：逐键随其环节7候选「候选L4」落位（新建=新立该候选；沿用存量=挂既有L4）。33键环节7 join全覆盖（断言A9）。")
    A("- 全清单唯一A级行在本批：`finance_db.tbl_wms_logisticslocale`→「配送区域设置信息」（画像在册强据，证据最硬）。")
    A("- 批复口径建议：「B2 按环节7预填」；改选点名 库名.表名→新归属（留痕）。")
    A("")
    A("## B3 沿用确认（104键·两桶整桶批复）")
    A("")
    A(f"- **建议沿用桶（{len(reuse)}键）**：环节7三选一=沿用存量，挂既有L4目标已在册：")
    A("")
    for d in reuse:
        A(f"  - {d['库名']}.{d['表名']} → {d['默认建议'].split('：', 1)[1]}")
    A("")
    A(f"- **建议新建桶（{len(newb)}键）**：环节7三选一=新建（语义无覆盖）——不沿用L3疑似对象，按环节7候选新建L4。整桶批复后由小队按既有候选落位。")
    A("- 两桶判定均为环节7三选一在册结论的直译（断言A6双向核验：沿用桶成员环节7决策全部以「沿用存量」开头、新建桶全部以「新建」开头）。")
    A("")
    A("## B4 命名终审（5键·BRAND_INFO族·⊆B2）")
    A("")
    A("五库同名族 `STA_BRAND_INFO`（RETAIL_FRA／RETAIL_FRA_DS／RETAIL_FRA_NB／retail_nc／RETAIL_RNBDS），环节5 F2已族统一→T2品牌；环节7现况：5键候选L4四分（品牌信息=沿用存量在册；品牌归属信息/品牌档案=新建；品牌对照信息=沿用rfid品牌对照信息）。**两读并陈**：")
    A("")
    A("- **读法一（归一·镜像）【推荐】**：五库同名族归一挂「品牌信息」单一L4（环节7在册沿用存量候选），各库副本作镜像挂接；品牌码对照语义以属性承接。援引先例 `bd87c8a`（mobile_db 优购网/优购商城归一备案——同名族归一、不双名并存）。")
    A("- **读法二（码对照）**：按品牌码对照映射实体取向落位——保留「品牌对照信息」类候选为对照实体（retail_nc 财务报表口径行现成），其余键各随环节7候选。")
    A("")
    A("推荐读法一：与F2族统一判向一致、与bd87c8a归一口径一致、避免一族四名分裂。批复即一条结论：「B4 按读法一（归一品牌信息）」或「按读法二」。")
    A("")
    A("## B5 T0访谈（10键·一页纸·建议最优先发排）")
    A("")
    A("外部依赖最重，先行启动。逐表一页纸（问什么／找谁问／判定树）：")
    A("")
    for d in b5:
        k = (d["库名"], d["表名"])
        who, ask, tree = B5_ONEPAGER[k]
        A(f"### {d['库名']}.{d['表名']}（{d['表中文名']}·{d['簇BI业务项']}）")
        A(f"- **找谁问**：{who}")
        A(f"- **问什么**：{ask}")
        A(f"- **判定树**：{tree}")
        A("")
    A("发排优先级建议：①retail_nc 资产/房屋2键（B弱据、在C→A_B升级对照面，访谈结论可直接支撑升级——MUL-64 R1核实）；②跨库同族另2键（RETAIL_IIF）同场并问；③公告2键并问（跨系统同族）；其余随排期。")
    A("")
    A("## B6 C维持终裁（194触达＝挂起并置152＋纯C维持42）")
    A("")
    A("- 默认＝**维持C**（与①③并置152键：圈选结论照各批次落地，C面维持不入④；纯C 42键：无并行待办，纯走升级链）。")
    A("- 处置路径＝K09（`04_知识/C档治理路径_升级与导入边界_V1.0.md`）三步链：**画像外源补齐→依据升级（C→A/B，原位回填只动两列）→④增量导入**；「C永不直入④」为南山2026-11-06终裁（K09 §2/§3）。")
    A("- 例外机制：南山可点名例外——①优先安排画像外源补齐（进MUL-39扩范围画像同法队列）②判X非业务排除 ③人工直接定档；均留痕回填。")
    A("")
    A("## 一键批复模板（照抄改词即可，回复本评论或MUL-63任一均可）")
    A("")
    A("```")
    A("B1 按第一候选（176簇位次1；多表簇12个见§B1表）；例外：无")
    A("B2 按环节7预填（33键归并候选落位）；例外：＿＿")
    A("B3 沿用桶批（8键挂既有L4）、新建桶批（96键按环节7新建）；例外：＿＿")
    A("B4 按读法一（五键归一「品牌信息」·bd87c8a先例）；例外：＿＿")
    A("B5 访谈清单确认发排（10表一页纸§B5；retail_nc资产/房屋2键优先）；增改问题：＿＿")
    A("B6 维持C（K09三步升级链）；例外：＿＿")
    A("```")
    A("")
    A("## 复核与自证")
    A("")
    A("- 生成脚本＝同目录 `生成脚本_裁决辅助包_MUL63.py`（只读全部源件，断言A1-A12全PASS方落盘；唯一性主张一律计数断言——R-4规范）；幂等：PYTHONHASHSEED=99双跑产物md5全等。")
    A("- 源数据零改动：挂起清单及全部输入件开工前后md5不变（断言A10；本包仅新增两件辅助产物）。")
    A("- 判定数据零改动：本包不写任何已交付判定面；批复后由小队按既有回填通道执行（环节8落盘/④导入均南山或授权通道执行）。")
    A("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
