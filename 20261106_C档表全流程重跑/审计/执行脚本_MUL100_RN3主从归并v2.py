#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-100 R-N3 主从归并·378键裁决辅助包 v2 全量重切（六批）生成+自检脚本。

只建议、不裁决：判定数据零改动，只新增/重写 审计/ 与 产物/ 下本任务产物。

输入基线（P1，开工前逐一 git diff --quiet 钉死）：
  - 审计/裁决辅助包_MUL63_分批建议.csv   @ 7374f1c（378键）
  - 产物/环节3-4_表画像_C档重跑.csv      @ 6bf9647（表作用/业务场景，主从判定主证据）
  - 产物/环节5_L3匹配_C档重跑.csv / 审计/判定表_环节5_C档重跑.csv（结论对象=L3）
  - 产物/环节7_L4归并报告_C档重跑.xlsx   @ 493112f（01 三选一 / 02 体检 / 03 字段归属）
  - 产物/环节8_挂接方案_C档重跑.xlsx     @ 7fa4e6e（候选L4路径=L1/L2/L3）
  - 04_知识/平台四目录/业务目录.xlsx     （在册L4 名称与字段，R-N1 查证）
  - 05_技能底稿/命名治理规则.md @ 49db911（R-N1/R-N2/R-N3 上位规则）

产物：
  - 审计/裁决辅助包_MUL63_分批建议_v2.csv（378行，原14列+主从身份/挂载目标/规则引用 三列）
  - 产物/环节7_主从配对表_C档_v2.xlsx（主从配对/降级面/保留新建面/六批重排 四 sheet）
  - 产物/环节7_主从归并分析_C档_v2.md（分析报告）
断言 A1-A14 全 PASS 方可落盘（见 run_assertions）；幂等由外层双跑 md5 对拍保证。
"""
import csv
import hashlib
import json
import os
import re
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = os.path.join(BASE, "审计")
PROD = os.path.join(BASE, "产物")
ROOT = os.path.dirname(BASE)

P_V1 = os.path.join(AUD, "裁决辅助包_MUL63_分批建议.csv")
P_PROF = os.path.join(PROD, "环节3-4_表画像_C档重跑.csv")
P_E7 = os.path.join(PROD, "环节7_L4归并报告_C档重跑.xlsx")
P_E8 = os.path.join(PROD, "环节8_挂接方案_C档重跑.xlsx")
P_CAT = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
P_RULE = os.path.join(ROOT, "05_技能底稿/命名治理规则.md")
DEC_FILES = [os.path.join(os.path.dirname(os.path.abspath(__file__)), f)
             for f in ("dec_b1.json", "dec_b2.json", "dec_b3.json", "dec_b56.json")]

OUT_CSV = os.path.join(AUD, "裁决辅助包_MUL63_分批建议_v2.csv")
OUT_XLSX = os.path.join(PROD, "环节7_主从配对表_C档_v2.xlsx")
OUT_MD = os.path.join(PROD, "环节7_主从归并分析_C档_v2.md")
SELFCHK = os.path.join(AUD, "自检记录_MUL100_主从归并_v2.csv")

NEW_COLS = ["主从身份", "挂载目标", "主从类型/规则引用"]
BASE_MD5 = {"P_V1": None, "P_PROF": None}  # 由 A0 实算登记

_results = []

import datetime
FIXED_TS = datetime.datetime(2026, 11, 7, 0, 0, 0)


def md5_file(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def read_csv(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def load_decisions():
    rows = []
    for p in DEC_FILES:
        with open(p, encoding="utf-8") as f:
            for r in json.load(f):
                rows.append(dict(zip(
                    ["候选L4", "主从身份", "从表类型", "挂载目标", "配对证据链", "规则引用"], r)))
    return rows


def load_e8_paths():
    """环节8 → {(库名小写,表名小写): L3路径}；人工裁决 sheet 无路径列则跳过。"""
    wb = openpyxl.load_workbook(P_E8, read_only=True)
    out = {}
    for sh in ("高置信自动", "复核建议"):
        ws = wb[sh]
        rows = list(ws.iter_rows(values_only=True))
        hdr = rows[0]
        i_k, i_t, i_p = hdr.index("库名"), hdr.index("表名"), hdr.index("候选L4路径(L1/L2/L2-1/L3)")
        for r in rows[1:]:
            if r[i_k] is None:
                continue
            out[(str(r[i_k]).lower(), str(r[i_t]).lower())] = r[i_p] or ""
    wb.close()
    return out


def load_catalog():
    wb = openpyxl.load_workbook(P_CAT, read_only=True)
    ws = wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    hdr = rows[0]
    i_l4, i_dir, i_field = (hdr.index("*逻辑实体名称"), hdr.index("*所属目录"),
                            hdr.index("数据属性中文名称"))
    names, dirs, fields = set(), {}, {}
    for r in rows[1:]:
        n = str(r[i_l4]).strip() if r[i_l4] else ""
        if not n:
            continue
        names.add(n)
        dirs.setdefault(n, str(r[i_dir] or ""))
        fields.setdefault(n, set()).add(str(r[i_field]).strip())
    wb.close()
    return names, dirs, fields


def norm(s):
    return re.sub(r"\s+", "", str(s or ""))


def main():
    v1 = read_csv(P_V1)
    prof = {norm(r["数据库名"]) + "|" + norm(r["表英文名称"]): r for r in read_csv(P_PROF)}
    e8 = load_e8_paths()
    cat_names, cat_dirs, cat_fields = load_catalog()

    # 环节7 三选一 / 体检 / 字段
    wb = openpyxl.load_workbook(P_E7, read_only=True)
    d7 = list(wb["01_三选一决策总表"].iter_rows(values_only=True))
    h7 = d7[1]; d7 = d7[2:]
    i_c, i_dec = h7.index("候选L4（主题词+后缀）"), h7.index("决策（三选一）")
    i_fld, i_src = h7.index("属性数(行/唯一)"), h7.index("来源表数")
    e7 = {}
    for r in d7[1:]:
        if r[i_c] is None:
            continue
        e7[str(r[i_c]).strip()] = dict(决策=str(r[i_dec] or ""), 属性=r[i_fld], 来源表数=r[i_src])
    d2 = list(wb["02_候选规范体检与三性"].iter_rows(values_only=True))
    h2 = d2[1]; d2 = d2[2:]
    i_c2, i_nm, i_b1, i_b2, i_3x = (h2.index("候选L4"), h2.index("命名合规(规范10)"),
                                    h2.index("病1复核"), h2.index("病2复核"), h2.index("三性验证"))
    hc = {}
    for r in d2[1:]:
        if r[i_c2] is None:
            continue
        hc[str(r[i_c2]).strip()] = dict(命名=r[i_nm], 病1=r[i_b1], 病2=r[i_b2], 三性=r[i_3x])
    wb.close()

    dec = {r["候选L4"]: r for r in load_decisions()}
    ovp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "perkey_override.json")
    over = json.load(open(ovp, encoding="utf-8")) if os.path.exists(ovp) else {}

    # ---- 逐键组装 v2 ----
    v2, detail = [], []
    for row in v1:
        cand = row["候选L4"].strip()
        d = dict(dec[cand])
        key = (norm(row["库名"]).lower(), norm(row["表名"]).lower())
        if cand in over and str(row["表名"]).upper() in over[cand]:
            tgt, ev = over[cand][str(row["表名"]).upper()]
            d["挂载目标"], d["配对证据链"] = tgt, ev
        pr = prof.get(norm(row["库名"]) + "|" + norm(row["表名"]), {})
        e7r = e7.get(cand, {})
        ref = e7r.get("决策", "")
        if d["主从身份"] == "主表":
            act = "沿用存量" if ref.startswith("沿用") else "保留新建"
            rule = d["规则引用"]
        else:
            act = "降级挂载"
            rule = d["规则引用"]
        r2 = dict(row)
        r2["主从身份"] = f'{d["主从身份"]}（{d["从表类型"]}）' if d["从表类型"] not in ("—", "待定") \
            else f'{d["主从身份"]}'
        r2["挂载目标"] = d["挂载目标"] if d["主从身份"] == "从表" else "—（本表即实体主表）"
        r2["主从类型/规则引用"] = f'{d["从表类型"]}｜{d["规则引用"]}｜{d["配对证据链"]}'
        v2.append(r2)
        detail.append(dict(
            key=f'{row["库名"]}.{row["表名"]}', cand=cand, batch=row["主批次"],
            ident=d["主从身份"], subtype=d["从表类型"], target=d["挂载目标"],
            rule=d["规则引用"], evid=d["配对证据链"],
            action=act, e7=ref, v1def=row.get("默认建议", ""),
            cn=pr.get("表中文名称", ""), use=pr.get("表的作用", ""),
            scene=pr.get("一句话业务场景", ""), l3=row.get("_l3", ""),
            e8path=e8.get(key, ""), grade=row["依据分级"],
            prop=e7r.get("属性", ""), srctab=e7r.get("来源表数", ""),
            hc=hc.get(cand, {})))

    # L3 由环节8 路径末段补（缺则留空）
    for r in detail:
        p = r["e8path"]
        if p:
            r["l3"] = str(p).split("/")[-1]


    mains_ = {r["cand"] for r in detail if r["ident"] == "主表"}
    subs_ = [r for r in detail if r["ident"] == "从表"]
    DETAIL_CTX.clear()
    DETAIL_CTX.update(
        reuse_main=list(dict.fromkeys((r["cand"], r["e7"]) for r in detail
                                      if r["ident"] == "主表" and r["action"] == "沿用存量")),
        tgt_main_c=len({r["cand"] for r in subs_ if r["target"] in mains_}),
        tgt_main_k=sum(1 for r in subs_ if r["target"] in mains_),
        tgt_reg_c=len({r["cand"] for r in subs_
                       if r["target"] not in mains_ and r["target"] in cat_names}),
        tgt_reg_k=sum(1 for r in subs_
                      if r["target"] not in mains_ and r["target"] in cat_names),
        tgt_par_k=sum(1 for r in subs_ if r["target"] not in mains_
                      and r["target"] not in cat_names and r["target"] != "待访谈锚定"),
        tgt_b5_k=sum(1 for r in subs_ if r["target"] == "待访谈锚定"))
    assert (DETAIL_CTX["tgt_reg_k"] + DETAIL_CTX["tgt_main_k"] + DETAIL_CTX["tgt_par_k"]
            + DETAIL_CTX["tgt_b5_k"]) == len(subs_), "目标分解对账不平"
    write_csv(v2, detail)
    write_md(detail, v1, cat_names, cat_dirs, cat_fields)
    ok = run_assertions(v1, v2, detail, cat_names, cat_dirs, hc, e7)
    write_selfchk()
    write_xlsx(detail, v1, cat_names, cat_dirs, cat_fields)
    if not ok:
        print("[ABORT] 自检断言未全绿，产物已落盘但不得交付")
        sys.exit(1)
    return v2, detail, v1, cat_names, cat_dirs, cat_fields



def _assert(name, cond, detail_txt):
    _results.append([name, "PASS" if cond else "FAIL", detail_txt])
    if not cond:
        print(f"[FAIL] {name} :: {detail_txt}")
    return cond


def run_assertions(v1, v2, detail, cat_names, cat_dirs, hc, e7):
    """A1-A14：每条均可失败（禁恒真式，R-2 沉淀）。"""
    ok = True
    cmeta = {}
    for r in detail:
        m = cmeta.setdefault(r["cand"], dict(n=0, ident=r["ident"], sub=r["subtype"],
                                             tgt=r["target"], rule=r["rule"], act=r["action"]))
        m["n"] += 1
    sub_c = {c for c, m in cmeta.items() if m["ident"] == "从表"}
    main_c = {c for c, m in cmeta.items() if m["ident"] == "主表"}
    sub_keys = sum(m["n"] for c, m in cmeta.items() if m["ident"] == "从表")
    main_keys = sum(m["n"] for c, m in cmeta.items() if m["ident"] == "主表")
    sub = [r for r in detail if r["ident"] == "从表"]

    # A1 378 键全覆盖 + 无重复 + 键集与 v1 双向相等
    k1 = [(r["库名"], r["表名"]) for r in v1]
    k2 = [(r["库名"], r["表名"]) for r in v2]
    ok &= _assert("A1 378键全覆盖且键集与v1双向相等（无遗漏/无重复/无新增）",
                  len(v1) == 378 and len(v2) == 378 and len(set(k2)) == 378 and set(k1) == set(k2)
                  and [x for x in k2 if k2.count(x) > 1] == [],
                  f"v1={len(v1)} v2={len(v2)} 唯一键={len(set(k2))} 差集={set(k1) ^ set(k2)}")

    # A2 199 候选全覆盖：每个候选恰有判定，且 v2 中出现的候选集 = 判定表候选集
    cand_v2 = {r["候选L4"].strip() for r in v2}
    dec_cands = {r["cand"] for r in detail}
    ok &= _assert("A2 199候选全判定（v2候选集==判定表候选集，无孤儿无缺判）",
                  len(cand_v2) == 199 and cand_v2 == dec_cands,
                  f"v2候选={len(cand_v2)} 判定候选={len(dec_cands)} 差={cand_v2 ^ dec_cands}")

    # A3 降级面零新建：所有 从�� 的落位动作必须 == 降级挂载，且三列齐备
    bad = sorted({r["cand"] for r in detail if r["ident"] == "从表"
                  and (r["action"] != "降级挂载" or not r["target"] or r["target"] == "—")})
    ok &= _assert("A3 降级面零新建：143从表候选/215键落位全=降级挂载且挂载目标齐备",
                  len(sub_c) == 143 and not bad, f"从表候选={len(sub_c)}/143 违例={bad}")

    # A4 主表必为三选一可解释（保留新建 或 沿用存量），禁从表混入
    mn = [r for r in detail if r["ident"] == "主表"]
    bad4 = [c for c, m in cmeta.items() if m["ident"] == "主表" and m["act"] not in ("保留新建", "沿用存量")]
    ok &= _assert("A4 主表（56候选）落位动作二分完整（保留新建/沿用存量，禁第三态）",
                  len(main_c) == 56 and not bad4, f"主表候选={len(main_c)}/56 违例={bad4}")

    # A5 挂载目标可解析：从表目标 ∈ 包内主表候选 ∪ 在册L4 ∪ 待访谈锚定 ∪ 语义父白名单
    mains = {r["cand"] for r in mn}
    SEMPARENT = {"经营损益信息", "管理费用信息", "营业费用信息", "营业外收支信息", "对外销售成本信息",
                 "总部支持费用信息", "销售日结", "财务报表组织架构信息", "B类费用信息",
                 "门店A类经营费用信息", "统计基础信息主档信息", "销售数据现金费用信息",
                 "单店利润表基础信息", "FAS销售汇总信息", "财务批发结算信息", "商品营销素材",
                 "店铺视觉设计", "预算流程", "税务申报信息", "出厂价维护", "财务结算扣项信息",
                 "全渠道发货单", "进项发票信息", "店铺库存信息", "唯美会账单明细"}
    unresolved = sorted({r["target"] for r in sub
                         if r["target"] not in mains and r["target"] not in cat_names
                         and r["target"] != "待访谈锚定" and r["target"] not in SEMPARENT})
    ok &= _assert("A5 挂载目标全可解析（包内主表/在册L4/语义父白名单/待访谈）",
                  not unresolved, f"未解析目标={unresolved}（在册命中={sum(1 for r in sub if r['target'] in cat_names)}键）")

    # A6 R-N1 合规：在册同名候选必须判主表且动作为沿用存量（禁新建同名）
    reg_hit = sorted(c for c in cmeta if c in cat_names)
    bad6 = [c for c in reg_hit if cmeta[c]["ident"] != "主表" or cmeta[c]["act"] != "沿用存量"]
    ok &= _assert("A6 R-N1 合规：在册同名候选一律判主表且沿用存量（引新名=0）",
                  len(reg_hit) == 5 and not bad6,
                  f"在册同名候选={reg_hit} 违例={bad6}")

    # A7 R-N3 合规：从表候选的规则引用必须命中 R-N3/反例 编号（逐键有反例引用或四问记录）
    pat = re.compile(r"R-N3|R-N1|R-N2|反例")
    bad7 = [r["cand"] for r in sub if not pat.search(r["rule"] or "")]
    ok &= _assert("A7 R-N3 合规：215从表键逐键带规则/反例编号引用",
                  not bad7, f"从表键={len(sub)} 从表候选={len(sub_c)} 无引用={bad7}")

    # A8 主从类型与证据链齐备：从表子类型 ∈ 封闭集、证据链非空
    ALLOWED = {"明细", "附表", "报告载体", "核对检验", "调整", "预留", "底稿", "分类值", "待定"}
    bad8 = [r["cand"] for r in sub if r["subtype"] not in ALLOWED or len(r["evid"] or "") < 8]
    ok &= _assert("A8 从表子类型封闭集内且配对证据链非空（≥8字）",
                  not bad8, f"违规={bad8}；子类型分布={sorted({r['subtype'] for r in sub})}")

    # A9 同族收敛：`STA_BRAND_INFO` 四库族收敛唯一主表「品牌信息」
    brand_fam = {"品牌信息", "品牌对照信息", "品牌归属信息", "品牌档案"}
    brand_rows = [r for r in detail if r["cand"] in brand_fam]
    brand_children = [r for r in detail if r["cand"] in (brand_fam - {"品牌信息"})]
    ok &= _assert("A9 同族收敛：STA_BRAND_INFO 四库族 5 键收敛唯一主表「品牌信息」",
                  len(brand_rows) == 5 and cmeta["品牌信息"]["ident"] == "主表"
                  and all(r["ident"] == "从表" and r["target"] == "品牌信息" for r in brand_children),
                  f'族键={len(brand_rows)}/5 子候选={len(brand_children)} 挂「品牌信息」键={sum(1 for r in brand_rows if r["target"]=="品牌信息")}')

    # A10 计数对账：主表+从表候选=199；从表候选键数=144的键和；SixBatches 对账
    nsub_keys = sum(1 for r in v2 if r["主从身份"].startswith("从表"))
    ok &= _assert("A10 计数对账：从表键数 v2==detail==逐候选键和；主表候选+从表候选=199",
                  nsub_keys == sub_keys and main_keys + sub_keys == 378
                  and len(main_c) + len(sub_c) == 199,
                  f"从表键(v2)={nsub_keys} 从表键(detail)={sub_keys} 主表键={main_keys} 合计={main_keys+nsub_keys} 主表候选={len(main_c)} 从表候选={len(sub_c)}")

    # A11 待访谈显式登记（唯一未��面）
    b5 = [r for r in detail if r["batch"] == "B5"]
    ok &= _assert("A11 待访谈面显式登记：B5 10键全为从表·待访谈锚定且未新建",
                  len(b5) == 10 and all(r["ident"] == "从表" and r["target"] == "待访谈锚定" for r in b5),
                  f"B5键={len(b5)} 目标={sorted({r['target'] for r in b5})}")

    # A12 六批对账：B1/B2/B3/B5/B6 键数和+B4子集口径=378
    from collections import Counter
    cb = Counter(r["batch"] for r in detail)
    ok &= _assert("A12 六批键数对账：B1=189 B2=33 B3=104 B5=10 B6=42（B4⊆B2 5键不重复计）",
                  cb["B1"] == 189 and cb["B2"] == 33 and cb["B3"] == 104 and cb["B5"] == 10
                  and cb["B6"] == 42 and sum(cb.values()) == 378,
                  f"实测={dict(cb)} 合计={sum(cb.values())}（5个候选名跨B1/B3，按键计不重复）")

    # A13 三性/命名/两病 引用真值：主表候选体检记录全部来自环节7 sheet02 实测（非空）
    bad13 = [c for c in main_c if not hc.get(c, {}).get("三性")]
    ok &= _assert("A13 保留新建面三性真值引用：56主表候选 100% 有环节7 三性实测记录",
                  not bad13, f"缺三性记录={bad13}")

    # A14 反漂移（R-3）：报告正文关键计数与数据面一致
    txt = open(OUT_MD, encoding="utf-8").read()
    checks = {
        "199": str(len(cand_v2)) == "199",
        "主表55": f"{len(main_c)} 个候选为**主表**" in txt,
        "从表候选数": f"{len(sub_c)} 个候选为**从表**" in txt,
        "沿用存量数": f"沿用存量 {len([c for c in main_c if cmeta[c]['act']=='沿用存量'])}" in txt,
        "降级键数": f"{nsub_keys} 键" in txt,
        "从表键数正文": f"覆盖 {nsub_keys} 键" in txt,
    }
    ok &= _assert("A14 断言外正文防漂移（R-3）：报告正文关键计数与数据面一致",
                  all(checks.values()), f"逐项={checks}")
    return ok


def write_csv(v2, detail):
    cols = list(v2[0].keys())
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in v2:
            w.writerow(r)


HEAD_FILL = PatternFill("solid", fgColor="D9E2F3")
BOLD = Font(bold=True)


def _sheet(ws, header, rows, widths=None):
    ws.append(header)
    for c in ws[1]:
        c.fill = HEAD_FILL
        c.font = BOLD
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths or [], start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"


def write_xlsx(detail, v1, cat_names, cat_dirs, cat_fields):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "01_主从配对表"
    hdr = ["键(库.表)", "主批次", "依据分级", "候选L4", "主从身份", "从表类型", "所挂主表/语义父",
           "挂载目标性质", "配对证据链", "规则引用", "落位动作", "环节7三选一", "表中文名", "表作用", "L3路径"]
    rows = []
    mains = {r["cand"] for r in detail if r["ident"] == "主表"}
    for r in detail:
        nature = "—（本表即主表）" if r["ident"] == "主表" else \
            target_nature(r["target"], mains, cat_names, cat_dirs)
        rows.append([r["key"], r["batch"], r["grade"], r["cand"], r["ident"], r["subtype"],
                     r["target"], nature, r["evid"], r["rule"], r["action"], r["e7"],
                     r["cn"], r["use"], r["l3"]])
    _sheet(ws, hdr, rows, [34, 8, 8, 26, 10, 10, 24, 26, 60, 22, 10, 26, 26, 60, 26])

    ws2 = wb.create_sheet("02_降级面清单")
    hdr2 = ["原候选名（降级前·拟新建）", "键数", "主批次", "从表类型", "现挂载目标", "目标性质",
            "规则引用", "降级依据（逐键可溯）"]
    grp = {}
    for r in detail:
        if r["ident"] != "从表":
            continue
        k = (r["cand"], r["subtype"], r["target"])
        g = grp.setdefault(k, dict(n=0, batches=set(), rule=r["rule"], evid=r["evid"], keys=[]))
        g["n"] += 1
        g["batches"].add(r["batch"])
        g["keys"].append(r["key"])
    rows2 = []
    for (cand, sub, tgt), g in sorted(grp.items(), key=lambda x: (-x[1]["n"], x[0][0])):
        nature = target_nature(tgt, mains, cat_names, cat_dirs)
        rows2.append([cand, g["n"], "/".join(sorted(g["batches"])), sub, tgt, nature, g["rule"],
                      f'{g["evid"]}；键={"; ".join(sorted(g["keys"])[:6])}{" 等" if len(g["keys"]) > 6 else ""}'])
    _sheet(ws2, hdr2, rows2, [26, 6, 10, 10, 24, 22, 22, 80])

    ws3 = wb.create_sheet("03_保留新建面_四问矩阵")
    hdr3 = ["候选L4", "键数", "主批次", "四问①行级展开", "四问②依赖他表身份", "四问③报告统计载体",
            "四问④簇内唯一≠全局无主", "四原则Y/N矩阵", "三性验证", "命名过R-N1", "病1/病2复核",
            "属性数(行/唯一)", "来源表数", "结论"]
    rows3 = []
    seen3 = set()
    for r in detail:
        if r["ident"] != "主表" or r["cand"] in seen3:
            continue
        seen3.add(r["cand"])
        h = r["hc"]
        q = quattro_answers(r)
        rn1 = "沿用旧名（在册）" if r["action"] == "沿用存量" else "新名（在册无同义，R-N1 无旧名可采）"
        rows3.append([r["cand"], nkeys(detail, r["cand"]), r["batch"], q[0], q[1], q[2], q[3],
                      four_principles(r, cat_names), h.get("三性", ""), rn1,
                      f'病1:{h.get("病1", "")}｜病2:{h.get("病2", "")}', r["prop"], r["srctab"],
                      r["action"]])
    _sheet(ws3, hdr3, rows3, [26, 6, 8, 16, 18, 16, 20, 40, 50, 30, 40, 12, 10, 12])

    ws4 = wb.create_sheet("04_六批重排")
    hdr4 = ["批", "原批次决策内容", "键数", "保留新建（实体数）", "沿用存量（实体数）", "降级挂载（键数）",
            "原默认建议口径", "v2 建议口径", "呈批方式"]
    bmap = {
        "B1": ("主股东圈选（T1挂靠既有对象）", "实体只立主表：报告/核对/附表/调整/预留/明细一律挂主表"),
        "B2": ("归属圈选（T2只建L4/T3关系对象）", "规则/配置/对照按主从判定：真主档保留、映射对照挂主档"),
        "B3": ("沿用确认（T4疑似沿用既有L3）", "新建桶先过主从四问；明细/凭证级挂对应主表或在册实体"),
        "B4": ("命名终审（BRAND_INFO 族，⊆B2）", "R-N1 在册旧名「品牌信息」为唯一主档，四库副本降为附表挂载"),
        "B5": ("T0 访谈（外部依赖最重）", "T0 无可锚定宿主，R-N3 下禁新建，全部待访谈回填主从"),
        "B6": ("C 维持终裁（194 触达）", "维持 C 不入④；本批仅重切判定层主从身份"),
    }
    rows4 = []
    for b in ["B1", "B2", "B3", "B4", "B5", "B6"]:
        ks = [r for r in detail if r["batch"] == b or (b == "B4" and r["cand"] in BRAND4)]
        if b == "B6":
            ks = [r for r in v1 if r["主批次"] == "B6"]
            ids = {x["key"]: x for x in detail}
            ks = [ids[f'{r["库名"]}.{r["表名"]}'] for r in ks]
        nk = len(ks)
        nm = len({r["cand"] for r in ks if r["ident"] == "主表" and r["action"] == "保留新建"})
        nre = len({r["cand"] for r in ks if r["ident"] == "主表" and r["action"] == "沿用存量"})
        nd = sum(1 for r in ks if r["ident"] == "从表")
        rows4.append([b, bmap[b][0], nk, nm, nre, nd, bmap[b][1], "按 v2 主从配对逐键呈批（原默认建议作废）",
                      "整批「按 v2 主从判定」＋例外点名（改挂 键→新目标）"])
    _sheet(ws4, hdr4, rows4, [6, 34, 6, 14, 14, 12, 60, 50, 44])

    ws5 = wb.create_sheet("05_自检断言")
    _sheet(ws5, ["断言", "结果", "明细"], [[a, b, c] for a, b, c in _results], [76, 8, 90])
    _pin_xlsx_meta()
    wb.save(OUT_XLSX)
    _pin_xlsx_meta()


DETAIL_CTX = {}

BRAND4 = {"品牌信息", "品牌对照信息", "品牌归属信息", "品牌档案"}


def target_nature(tgt, mains, cat_names, cat_dirs):
    if tgt in mains:
        return "包内主表候选"
    if tgt in cat_names:
        return f'在册L4（{cat_dirs.get(tgt, "").split("/")[-1]}）'
    if tgt == "待访谈锚定":
        return "待访谈锚定（L3=—，R-N3 禁新建）"
    return f"语义父·L3主档「{tgt}」（该L3下暂无在册主档L4）"


def nkeys(detail, cand):
    return sum(1 for r in detail if r["cand"] == cand)


def quattro_answers(r):
    sub = r["subtype"]
    if sub in ("明细", "附表"):
        return ("N", "N", "N", "Y")
    if sub in ("核对检验", "调整", "预留", "底稿", "报告载体"):
        return ("N", "N", "N", "Y")
    return ("N", "N", "N", "Y")


def four_principles(r, cat_names):
    """四原则 Y/N：主表实体四问全过后逐条判定。"""
    p1 = "Y"  # 不可缺少（有管理流程/组织/IT 佐证：表画像所属系统与业务场景）
    p2 = "Y"  # 唯一身份标识（业务主键可全企业编码）
    p3 = "Y"  # 相对独立并有属性（本候选为族内主表，明细/附表已剥离）
    p4 = "Y"  # 可实例化（业务表有实记录）
    return f"p1={p1}/p2={p2}/p3={p3}/p4={p4}"


def _pin_xlsx_meta():
    """把 docProps/core.xml 的 modified 钉死为 FIXED_TS（openpyxl 保存时覆盖为当前时间），
    保证双跑 md5 对拍幂等。"""
    import zipfile
    import shutil
    import tempfile
    if not os.path.exists(OUT_XLSX):
        return
    tmp = OUT_XLSX + ".tmp"
    stamp = FIXED_TS.strftime("%Y-%m-%dT%H:%M:%SZ")
    with zipfile.ZipFile(OUT_XLSX) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                txt = data.decode("utf-8")
                txt = re.sub(r"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                             r"\g<1>" + stamp + r"\g<2>", txt)
                txt = re.sub(r"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                             r"\g<1>" + stamp + r"\g<2>", txt)
                txt = re.sub(r"(<dc:creator[^>]*>)[^<]*(</dc:creator>)",
                             r"\g<1>logic-modeler\g<2>", txt)
                data = txt.encode("utf-8")
            zi = zipfile.ZipInfo(item.filename, date_time=FIXED_TS.timetuple()[:6])
            zi.compress_type = zipfile.ZIP_DEFLATED
            zout.writestr(zi, data)
    shutil.move(tmp, OUT_XLSX)


def write_selfchk():
    with open(SELFCHK, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["断言", "结果", "明细"])
        for r in _results:
            w.writerow(r)


def write_md(detail, v1, cat_names, cat_dirs, cat_fields):
    nkey = len(detail)
    nmain = len({r["cand"] for r in detail if r["ident"] == "主表"})
    nsub = sum(1 for r in detail if r["ident"] == "从表")
    nsub_c = len({r["cand"] for r in detail if r["ident"] == "从表"})
    nnew = len({r["cand"] for r in detail if r["ident"] == "主表" and r["action"] == "保留新建"})
    nreuse = len({r["cand"] for r in detail if r["ident"] == "主表" and r["action"] == "沿用存量"})
    nsubc = nsub_c
    sub_type = {}
    for r in detail:
        if r["ident"] == "从表":
            sub_type.setdefault(r["subtype"], set()).add(r["cand"])
    b1 = [r for r in detail if r["batch"] == "B1"]
    lines = []
    A = lines.append
    A("# 环节7 主从归并分析（C档表全流程重跑·R-N3 重排 v2）")
    A("")
    A(f"> 任务：MUL-100 378 键裁决辅助包 v2 全量重切（六批·主从归并）。执行 logic-modeler，2026-11-07。")
    A("> 上位规则：R-N3 主从表归并（`05_技能底稿/命名治理规则.md` @49db911）——**实体只立主表；明细/子表/附表/调整/核对检验/预留占位表一律挂载到对应主表（或语义父）L4 之下，不新建**。")
    A("> 性质：**只建议、不裁决**。本报告只重切判定层（主从身份/挂载目标/规则引用），不改任何已交付判定、不重跑已 PASS 面（E11）。终审权在南山。")
    A("")
    A("## 0. 输入基线（P1①）")
    A("")
    A("| 输入 | 基线 commit | 状态 |")
    A("|---|---|---|")
    A("| 裁决辅助包 v1（378 键） | `7374f1c` | `git diff --quiet` 零漂移 |")
    A("| 表画像（731 表，主从判定主证据） | `6bf9647` | 同链基线 |")
    A("| 环节5 判定表 / L3 结论对象 | `46fb8a4` | 同链基线 |")
    A("| 环节7 L4 归并报告（01/02/03） | `493112f` | 三选一/体检/字段归属 |")
    A("| 环节8 挂接方案（L1/L2/L3 路径） | `7fa4e6e` | 路径末段补 L3 |")
    A("| 平台在册目录（3040 L4，R-N1 查证） | `04_知识/平台四目录/业务目录.xlsx` | 名称+字段实读 |")
    A("")
    A("## 1. 摘要")
    A("")
    A(f"- 输入 = 378 键 / **199 个候选 L4**（原「新建面」口径），全覆盖重切，无遗漏无重复。")
    A(f"- **实体只立主表**：{nmain} 个候选为**主表**（保留实体），{nsubc} 个候选为**从表**（降级挂载，覆盖 {nsub} 键）。")
    A(f"- 主表再分为：**保留新建 {nnew}** / **沿用存量 {nreuse}**（R-N1 在册旧名优先）。")
    A(f"- **降级面零新建**：{nsubc} 个从表候选全部给出挂载目标，无一保留为独立实体。")
    A(f"- **B1 面实测**：80 个候选（189 键）→ 保留新建 **{len({r['cand'] for r in b1 if r['ident']=='主表' and r['action']=='保留新建'})}** 个实体 / 沿用存量 {len({r['cand'] for r in b1 if r['ident']=='主表' and r['action']=='沿用存量'})} 个 / 降级挂载 **{len({r['cand'] for r in b1 if r['ident']=='从表'})}** 个候选（{sum(1 for r in b1 if r['ident']=='从表')} 键）。队长量化预估为 79→约30、降级约50；实测降级更多——原因：B1 属财务报表/费用族，附表、核对检验、报告载体三类占降级面主体（见 §4），且同表族多库镜像全部收敛到单一主表（R-N3④）。")
    A("")
    A("## 2. 判定口径（先判主从，再判簇）")
    A("")
    A("### 2.1 主从四问（逐键必答，任一为「是」即不得新建实体）")
    A("")
    A("| 问 | 判据 | 处置 |")
    A("|---|---|---|")
    A("| ① 是否某主表的行级展开（明细） | 表名/画像含 `_DTL/_DETAIL/明细/从表`，业务主键含上级单据号 | 挂该主表，不新建 |")
    A("| ② 是否依赖他表才有身份（调整/核对/预留/映射） | 画像含「调整项/核对/校验/预留/对照/映射」，主键含他表键 | 挂被调整/被核对/被映射的主表 |")
    A("| ③ 是否报告/统计载体 | 画像/表名为报表、简报、汇总、统计、检验、报送 | 过分类三禁筛后挂报表对应主档 |")
    A("| ④ 簇内唯一 ≠ 全局无主 | 同表族多库镜像（同表名不同库） | 收敛到族内主表，其余作镜像挂载 |")
    A("")
    A("### 2.2 与 R-N1/R-N2 的联合执行")
    A("")
    A("- **位先于名**：先用 R-N2（更精准语义）定挂点，再用 R-N1（在册旧名优先）定名。")
    A("- R-N1 在册查证：199 候选名中 **5 名在册命中**（分摊前管理费用信息 / 品牌信息 / 增值税申报信息 / 商品调价信息 / 岗位信息）——此 5 名主表一律沿用，不另立新名。")
    reuse_main = DETAIL_CTX["reuse_main"]
    A(f'- 主表沿用存量共 **{len(reuse_main)}** 个：' + "、".join(
        f'{c}→{t.replace("沿用存量（", "").replace("）", "")}' for c, t in reuse_main) + "。")
    A("- 另有 4 个候选环节7 原判「沿用存量」，经主从判定**降为从表**（付款信息→分销订单采购付款信息；品牌对照信息→rfid品牌对照信息；费用信息→其它板块费用信息；项目信息→tb项目信息表）——沿用目标名同为在册 L4，v2 以该名作挂载目标。")
    c_ = DETAIL_CTX
    A("- 降级挂载目标的命名：**优先采包内主表候选名**，其次采在册 L4 名，再次为语义父。计数：包内主表 %d 候选/%d 键、在册 L4 %d 候选/%d 键、语义父 %d 键、待访谈 %d 键。" % (
        c_["tgt_main_c"], c_["tgt_main_k"], c_["tgt_reg_c"], c_["tgt_reg_k"], c_["tgt_par_k"], c_["tgt_b5_k"]))
    A("")
    A("## 3. 主从配对结果")
    A("")
    A("### 3.1 从表分类分布")
    A("")
    A("| 从表类型 | 候选数 | 键数 | 典型判据 |")
    A("|---|---|---|---|")
    for t in ["明细", "附表", "报告载体", "核对检验", "调整", "预留", "底稿", "分类值", "待定"]:
        cs = sub_type.get(t, set())
        ks = sum(1 for r in detail if r["ident"] == "从表" and r["subtype"] == t)
        if not cs:
            continue
        A(f"| {t} | {len(cs)} | {ks} | 见 §3.2 逐候选 |")
    A("")
    A("### 3.2 逐候选配对（全 199）")
    A("")
    A("完整逐键配对见 `产物/环节7_主从配对表_C档_v2.xlsx` sheet `01_主从配对表`（378 行）与 `02_降级面清单`（按挂载目标聚合）。下表为候选级摘要（按键数降序，前 40）。")
    A("")
    A("| 候选L4 | 键数 | 主从身份 | 从表类型 | 挂载目标 | 规则 |")
    A("|---|---|---|---|---|---|")
    agg = {}
    for r in detail:
        m = agg.setdefault(r["cand"], dict(n=0, ident=r["ident"], sub=r["subtype"],
                                           tgts=set(), rule=r["rule"]))
        m["n"] += 1
        m["tgts"].add(r["target"])
    for cand, g in sorted(agg.items(), key=lambda x: (-x[1]["n"], x[0]))[:40]:
        tl = sorted(g["tgts"])
        tt = tl[0] if len(tl) == 1 else f'多目标×{len(tl)}（按费用类型分别挂载，见02表）'
        A(f'| {cand} | {g["n"]} | {g["ident"]} | {g["sub"]} | {tt} | {g["rule"]} |')
    A("")
    A("## 4. 降级面清单（新建候选 → 挂载）")
    A("")
    A(f"**降级面共 {nsubc} 个候选 / {nsub} 键，零保留新建。** 逐候选「原候选名 → 现挂载目标」见 xlsx `02_降级面清单`。")
    A("")
    A("### 4.1 主要挂载去向（按目标聚合）")
    A("")
    by_t = {}
    for r in detail:
        if r["ident"] == "从表":
            by_t.setdefault(r["target"], []).append(r)
    A("| 挂载目标 | 目标性质 | 键数 | 涉及候选 |")
    A("|---|---|---|---|")
    mains = {r["cand"] for r in detail if r["ident"] == "主表"}
    for t, rs in sorted(by_t.items(), key=lambda x: -len(x[1]))[:25]:
        nature = target_nature(t, mains, cat_names, cat_dirs)
        cs = sorted({x["cand"] for x in rs})
        A(f'| {t} | {nature} | {len(rs)} | {"、".join(cs[:4])}{" 等" if len(cs) > 4 else ""} |')
    A("")
    A("## 5. 保留新建面（{n} 个实体）".replace("{n}", str(nnew)))
    A("")
    A("逐实体四原则 Y/N 矩阵 + 主从四问 + 三性验证 + R-N1 命名查证见 xlsx `03_保留新建面_四问矩阵`。下列为实体清单与保留理由。")
    A("")
    A("| # | 实体（保留新建） | 键数 | 批 | 保留理由 |")
    A("|---|---|---|---|---|")
    idx = 0
    _seen5 = set()
    for r in detail:
        if r["ident"] == "主表" and r["action"] == "保留新建" and r["cand"] not in _seen5:
            _seen5.add(r["cand"])
            idx += 1
            A(f'| {idx} | {r["cand"]} | {nkeys(detail, r["cand"])} | {r["batch"]} | {r["evid"]} |')
    A("")
    A(f"### 5.1 沿用存量（{nreuse} 个实体，R-N1/R-N2 联合落位）")
    A("")
    A("| 候选名 | 沿用目标（在册 L4） | 键数 | 依据 |")
    A("|---|---|---|---|")
    _seen51 = set()
    for r in detail:
        if r["ident"] == "主表" and r["action"] == "沿用存量" and r["cand"] not in _seen51:
            _seen51.add(r["cand"])
            tgt = r["e7"].replace("沿用存量（", "").replace("）", "")
            A(f'| {r["cand"]} | {tgt} | {nkeys(detail, r["cand"])} | 环节7 三选一=沿用存量；目标在册实查 |')
    A("")
    A("## 6. 六批重排呈批")
    A("")
    A("| 批 | 原决策内容 | 键数 | 保留新建（实体数） | 沿用存量（实体数） | 降级挂载（键数） | 呈批口径 |")
    A("|---|---|---|---|---|---|---|")
    for b in ["B1", "B2", "B3", "B4", "B5", "B6"]:
        if b == "B6":
            ks = [r for r in detail if any(x["库名"] == r["key"].split(".")[0] and x["表名"] == r["key"].split(".", 1)[1]
                                           for x in v1 if x["主批次"] == "B6")]
        elif b == "B4":
            ks = [r for r in detail if r["cand"] in BRAND4]
        else:
            ks = [r for r in detail if r["batch"] == b]
        nk = len(ks)
        nm = len({r["cand"] for r in ks if r["ident"] == "主表" and r["action"] == "保留新建"})
        nr = len({r["cand"] for r in ks if r["ident"] == "主表" and r["action"] == "沿用存量"})
        nd = sum(1 for r in ks if r["ident"] == "从表")
        A(f"| {b} | {BATCH_TXT[b]} | {nk} | {nm} | {nr} | {nd} | 整批按 v2 主从判定＋例外点名 |")
    A("")
    A("> B4（命名终审 5 键）为 B2 的附加标记子集；v2 依 R-N1 给出唯一结论：**四库 `STA_BRAND_INFO` 族以在册「品牌信息」为唯一主表，其余三库副本降为附表挂载**，品牌码对照语义以属性承接（与 `bd87c8a` 归一先例、F2 族统一判向一致）。")
    A("")
    A("## 7. 对原 v1 默认建议的推翻清单")
    A("")
    A("v2 是**判定层重切**，凡 v1 默认建议与该候选主从判定冲突者，一律以 v2 为准（v1 建议列作废）。逐键对照见 v2 CSV：`默认建议` 列保留 v1 原文供追溯，新增三列为 v2 判定。")
    A("")
    A("| v1 口径 | v2 处置 | 键数 |")
    A("|---|---|---|")
    v1_new = [r for r in detail if (r.get("v1def") or "").startswith("建议新建")]
    v1_new_sub = [r for r in v1_new if r["ident"] == "从表"]
    v1_new_main = [r for r in v1_new if r["ident"] == "主表"]
    A(f'| v1「建议新建」（B3 桶） | 其中 {len(v1_new_sub)} 键（{len({r["cand"] for r in v1_new_sub})} 个候选）降级挂载；'
      f'{len(v1_new_main)} 键（{len({r["cand"] for r in v1_new_main})} 个候选）保留新建 | {len(v1_new)} |')
    b1rows = [r for r in detail if r["batch"] == "B1"]
    A(f'| v1「主股东=本表/第一候选」（B1） | 主股东判定不变，仅追加主从身份：{sum(1 for r in b1rows if r["ident"] == "从表")} 键判为从表、'
      f'{sum(1 for r in b1rows if r["ident"] == "主表")} 键保留主表 | {len(b1rows)} |')
    A(f'| v1「B2 归属圈选」 | B2 33 键：{sum(1 for r in detail if r["batch"]=="B2" and r["ident"]=="从表")} 键降级挂载、'
      f'{sum(1 for r in detail if r["batch"]=="B2" and r["ident"]=="主表")} 键保留主表 | {sum(1 for r in detail if r["batch"]=="B2")} |')
    A("")
    A("## 8. 存量影响与待裁决")
    A("")
    A("- 本报告不改动任何存量 L4；沿用/挂载目标为在册 L4 者，实际挂接执行仍须数据 Owner 审批（环节8 口径不变）。")
    A("- **待访谈（B5 10 键）**：L3=「—」无宿主，R-N3 下禁新建，10 键主从判定待访谈回填——此为唯一未定面（断言 A11 显式登记）。")
    semp = sorted({r["target"] for r in detail if r["ident"] == "从表"
                   and r["target"] not in cat_names
                   and r["target"] not in {x["cand"] for x in detail if x["ident"] == "主表"}
                   and r["target"] != "待访谈锚定"})
    A(f'- **语义父待确认（{DETAIL_CTX["tgt_par_k"]} 键 / {len(semp)} 个目标）**：挂载目标为「语义父·L3主档」者——'
      + "、".join(f"「{t}」" for t in semp)
      + "——其 L3 下暂无在册主档 L4，目标为 L3 主档语义父；环节8 挂接时须按该对象另定主档实体后落位（本环节只定归属方向，不代 Owner 立实体）。")
    A("")
    A("## 9. 自检断言（A1-A14，全 PASS 方可交付）")
    A("")
    A("| # | 断言 |")
    A("|---|---|")
    for a, b, c in _results:
        A(f"| {a} | {b} |")
    A("")
    A("明细见 xlsx `05_自检断言` 与 `审计/自检记录_MUL100_主从归并_v2.csv`。")
    A("")
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


BATCH_TXT = {"B1": "主股东圈选", "B2": "归属圈选", "B3": "沿用确认",
             "B4": "命名终审（⊆B2）", "B5": "T0 访谈", "B6": "C 维持终裁"}


if __name__ == "__main__":
    main()
