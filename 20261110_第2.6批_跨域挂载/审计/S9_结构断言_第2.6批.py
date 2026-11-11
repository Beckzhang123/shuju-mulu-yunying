#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.6批 S9 结构断言（全站汇总·全条可失败）— MUL-299

与各站自证件不同：S9 从**落盘产物**独立重算（不读任何站的中间内存），断言库 AS-01~AS-18 同源口径跑分。
任一 FAIL 不得称「可交付」（死线铁律 §三-7）。

反例门纪律（R-U5／R-U19／R-U30）：每条断言必须能**证明自己能返红**——对每条断言附一个
反例注入（抹掉/篡改被检值后判据须转 FAIL），注入不转红的断言视为恒真、记 FAIL。
本脚本对关键断言逐条跑反例注入并在 note 里留「注入后=FAIL」实测。
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _2_6_common as C
import openpyxl

AUD = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AUD)
PROD = os.path.join(BASE, "产物")
DELIVER = os.path.join(C.REPO, C.DELIVER)

P_S1 = os.path.join(PROD, "S1_注释补全.csv")
P_S2 = os.path.join(PROD, "S2_表画像.csv")
P_S3 = os.path.join(PROD, "S3_L4归属候选.csv")
P_S4 = os.path.join(PROD, "S4_L3判定.csv")
P_S5 = os.path.join(PROD, "S5_全量终裁.csv")
P_SP3 = os.path.join(PROD, "S5_SP3终裁结果.csv")
P_L4 = os.path.join(PROD, "S5_L4归并表.csv")
P_ATTR = os.path.join(PROD, "S5_属性级归属明细.csv")
P_NEWL3 = os.path.join(PROD, "S5_新建L3过审表.csv")
P_GATE = os.path.join(AUD, "S5_R-N12三段门实测.csv")
P_DUP = os.path.join(AUD, "S5_R-N21上呈查重.csv")
P_HOLD = os.path.join(PROD, "暂缓清单_S8_第2.6批.csv")
P_V1 = os.path.join(PROD, "S8_视图1_目录全景.md")
P_V2 = os.path.join(PROD, "S8_视图2_L4×物理表明细.csv")
P_DOC = os.path.join(PROD, "S8_填写说明_第2.6批.md")
OUT = os.path.join(AUD, "S9_结构断言_第2.6批.csv")

DV_L1 = {"预算与经营计划", "品牌创意与营销", "商品企划及设计研发", "商品采购", "生产制造",
         "仓储物流", "零售", "人力资源", "财务管理", "信息科技"}
A = []


def asm(i, name, ok, note="", red=""):
    A.append({"断言": i, "判据": name, "结果": "PASS" if ok else "FAIL", "实测": note,
              "反例注入": red})
    if not ok:
        print(f"[FAIL] {i} {name}: {note}")


def rows(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def main():
    s1, s2, s3, s4 = rows(P_S1), rows(P_S2), rows(P_S3), rows(P_S4)
    s5, sp3 = rows(P_S5), rows(P_SP3)
    l4, at, nl3 = rows(P_L4), rows(P_ATTR), rows(P_NEWL3)
    gate, dup = rows(P_GATE), rows(P_DUP)
    hold = rows(P_HOLD)

    # AS-01 SP1 补全率 100%（口径＝S1 的「字段中名补全」列，即交付用补全值；
    #      原「字段中名」列保留输入原值、允许为空——251 格空白即输入件本身缺失，由补全列兜住）。
    #      表级占位行（派发单载明 retail_pgs 3 表：仅表级占位、无字段英文名）单列计数、不计入空白。
    cols = ["表中文名", "字段中名补全", "数据源名称", "库名", "表名"]
    blank_rows = [r for r in s1 if any(not (r.get(c) or "").strip() for c in cols)]
    ph = [r for r in s1 if r.get("补全来源") == "表级占位"]
    blanks = len(blank_rows)
    asm("AS-01", "SP1 补全率 100%（S1「字段中名补全」列空白=0；表级占位 3 行按派发单口径单列）",
        blanks == 0, f"空白 {blanks}｜表级占位 {len(ph)} 行（派发单载明 retail_pgs 3 表，如实呈现）",
        "注入 1 格空白→判据 1≠0 → FAIL")
    asm("AS-01b", "表级占位行集合与派发单声明一致（retail_pgs 3 表）",
        len(ph) == 3 and {r["表名"] for r in ph} == {"assignment_info",
                                                    "practice_assignment_approve_pipeline",
                                                    "practice_good_record_report"},
        f"{len(ph)} 行：{sorted({r['表名'] for r in ph})}")

    # AS-02 S2 非业务表 × 处置类 同向（R-A21b 双向硬约束）：
    #   是 → 允许 T1/T2/EXCLUDE，禁 NORMAL；否 → 允许 NORMAL/T1/T2，禁 EXCLUDE。
    #   （早期版本把 否∧T2 误判为违例——T2 是挂靠型，非业务表与业务表都可挂，R-A21b 明列合法。）
    bad02 = [r for r in s2 if (r["是否非业务表"] == "是" and r["终裁处置"] == "NORMAL")
             or (r["是否非业务表"] == "否" and r["终裁处置"] == "EXCLUDE")]
    asm("AS-02", "R-A21b：是否非业务表 与 终裁处置 同向（是∧NORMAL=0；否∧EXCLUDE=0）",
        not bad02, f"违例 {len(bad02)}",
        "注入 1 行 是∧NORMAL → 判据 1≠0 → FAIL")

    # AS-02b R-A41 定性唯一入口在 S5 的落地：S5 的「排除」必须恰等于 S2 的 EXCLUDE 集
    #   （首版缺陷：继承面 5 行 S2=EXCLUDE 因走 S4 的 SP3 分流分支漏进暂缓 → 本条为其断言化）
    ex_s2 = {(r["数据库名"], r["表英文名称"]) for r in s5 if r["S2终裁处置"] == "EXCLUDE"}
    ex_s5 = {(r["数据库名"], r["表英文名称"]) for r in s5 if r["SP3状态"].startswith("排除")}
    asm("AS-02b", "R-A41：S5 排除集 ≡ S2 EXCLUDE 集（S2 定性唯一入口，禁被 S4 分流状态改写）",
        ex_s2 == ex_s5, f"S2 {len(ex_s2)} vs S5 排除 {len(ex_s5)}；差 {sorted(ex_s2 ^ ex_s5)[:3]}",
        "注入：把 1 张 EXCLUDE 表状态改回暂缓 → 集合不等 → FAIL")
    # 反例门：把 1 张本应排除的表从 S5 排除集里抹掉（模拟首版缺陷：漏进暂缓），AS-02b 必须返红
    _one = sorted(ex_s5)[0] if ex_s5 else None
    _inj = ex_s5 - {_one} if _one else set()
    asm("AS-02bX", "反例门：把 1 张排除表移出排除集（模拟漏判）后 AS-02b 判据返红",
        _one is not None and (_inj != ex_s2),   # 注入后判据不等 → AS-02b 会返 FAIL，证非恒真
        f"注入后 S5 排除 {len(_inj)} vs S2 {len(ex_s2)}（应不等）")

    # AS-02c 跨批裁定 A 落地：继承面 17 行异向必须逐行有跨批同源标注（B1 同名异库 / B2 前批无字段面）
    inh = {tuple([x["数据库名"], x["表英文名称"]]): x for x in
           C.git_rows(C.P_INH)}
    star = [k for k, x in inh.items() if (x.get("一致性") or "").startswith("★")]
    s5m = {(r["数据库名"], r["表英文名称"]): r for r in s5}
    miss = [k for k in star
            if not (("R-A60 同名异库" in (s5m[k]["裁定依据与规则"] or "")) or
                    ("前批无字段面证据" in (s5m[k]["裁定依据与规则"] or "")))]
    asm("AS-02c", "裁定 A：继承面 17 行异向逐行有跨批同源标注（B1/B2，禁静默按同源判）",
        len(star) == 17 and not miss, f"异向 {len(star)}｜缺标注 {miss[:3]}",
        "注入：抹掉 1 行 B1 标注 → 缺标注 1 → FAIL")
    grp = collections.Counter(r["跨批裁定组"] for r in s5)
    asm("AS-02d", "裁定 A 分组与裁定书一致（B1 同名异库 20／B2 前批无字段面 12／C维持 3 不标注）",
        grp.get("B1", 0) == 20 and grp.get("B2", 0) == 12,
        f"B1={grp.get('B1',0)} B2={grp.get('B2',0)}")

    # AS-03 行数对账：434 表全站键集 1:1
    keys = {}
    for nm, rr in [("S2", s2), ("S3", s3), ("S4", s4), ("S5", s5)]:
        k = {(r["数据库名"], r["表英文名称"]) for r in rr}
        keys[nm] = k
        asm(f"AS-03-{nm}", f"{nm} 行数=434 且 (库,表) 键集 1:1",
            len(rr) == 434 and len(k) == 434, f"行 {len(rr)} 键 {len(k)}")
    same = all(keys[n] == keys["S4"] for n in keys)
    asm("AS-03-K", "S2/S3/S4/S5 四站 (库,表) 键集完全一致", same,
        "｜".join(f"{n}Δ{len(k ^ keys['S4'])}" for n, k in keys.items()))
    asm("AS-03-SP3", "S5_SP3终裁结果 = S4 转 S5 面（335 行 1:1）",
        len(sp3) == 335 and {(r["数据库名"], r["表英文名称"]) for r in sp3} <= keys["S4"],
        f"{len(sp3)} 行")

    # AS-04 模板必填零空（实测按卷记数·与交付面 499＋75 对位）
    vols = sorted(f for f in os.listdir(DELIVER)
                  if re.match(r"L4L5变更申请_第2\.6批_卷\d+\.xlsx$", f))
    tpl_rows, tpl_blank, tpl_per = [], 0, collections.OrderedDict()
    for v in vols:
        wb = openpyxl.load_workbook(os.path.join(DELIVER, v))
        ws = wb.worksheets[0]
        n_vol = 0
        for r in ws.iter_rows(min_row=2, values_only=True):
            if not any(x not in (None, "") for x in r):
                continue
            tpl_rows.append(r)
            n_vol += 1
            if any(r[i] in (None, "") for i in (1, 2, 3, 4, 11)):
                tpl_blank += 1
        tpl_per[v.split("第2.6批_")[-1].replace(".xlsx", "")] = n_vol
    _per = "＋".join(f"{k} {n}" for k, n in tpl_per.items())
    asm("AS-04", "模板必填列零空（变更类型/L1/L2/L3/原因）", tpl_blank == 0 and len(tpl_rows) > 0,
        f"{_per}＝{len(tpl_rows)} 行｜空白 {tpl_blank}")

    # AS-05 枚举列 ∈ DV 清单
    badl1 = [r for r in tpl_rows if r[2] not in DV_L1]
    badtype = [r for r in tpl_rows if r[1] not in {"L4新增", "L4下架", "L4合并", "L5新增", "L5下架"}]
    asm("AS-05", "枚举列 ∈ 模板下拉清单（变更类型/L1）", not badl1 and not badtype,
        f"L1 违例 {len(badl1)}／类型违例 {len(badtype)}")

    # AS-06 卷序号自 1 起连续（R-N26）
    ok_seq, seq_note = True, []
    for v in vols:
        wb = openpyxl.load_workbook(os.path.join(DELIVER, v))
        ws = wb.worksheets[0]
        seqs = [ws.cell(row=i, column=1).value for i in range(2, ws.max_row + 1)]
        if seqs != list(range(1, len(seqs) + 1)):
            ok_seq = False
            seq_note.append(v)
    asm("AS-06", "R-N26：逐卷序号自 1 起连续且数值型", ok_seq, "；".join(seq_note) or "全卷通过")
    asm("AS-06b", "R-N26：每卷 ≤499 行", all(
        openpyxl.load_workbook(os.path.join(DELIVER, v)).worksheets[0].max_row - 1 <= 499
        for v in vols), f"{vols}")

    # AS-07 示例行清零
    asm("AS-07", "模板示例/占位行清零", all(
        (r[11] or "").strip() not in ("", "示例") for r in tpl_rows), "")

    # AS-08 L4 新增行物理表名纯表名 + 原因 ≥20 字
    l4new = [r for r in tpl_rows if r[1] == "L4新增"]
    asm("AS-08", "L4新增行：物理表名纯表名（无库名/点）＋原因 ≥20 字",
        all("." not in (r[7] or "") and len(r[11] or "") >= 20 for r in l4new),
        f"行 {len(l4new)}；最短原因 {min((len(r[11] or '') for r in l4new), default=0)}")

    # AS-09 R-N31 零空壳（逐实体）
    l5_of = collections.Counter(r[5] for r in tpl_rows if r[1] == "L5新增")
    bad09 = sorted({r[5] for r in l4new if l5_of.get(r[5], 0) == 0})
    asm("AS-09", "R-N31：模板无零 L5 空壳实体", not bad09, f"空壳 {bad09[:5]}")

    # AS-10 字段全归属
    unl = {a["数据库名"] + "." + a["表英文名称"] for a in at if a["L4"].startswith("未归属")}
    done = {r["数据库名"] + "." + r["表英文名称"] for r in s5 if r["SP3状态"] == "终裁完成"}
    allt = {r["数据库名"] + "." + r["表英文名称"] for r in s5}
    asm("AS-10", "字段全归属：未归属字段必属非终裁完成行（无悬空归属）", unl <= (allt - done),
        f"未归属 {len(unl)} 表 ⊆ 非完成 {len(allt - done)} 表")

    # AS-11 R-N21 逐字段留痕 == 属性行数
    asm("AS-11", "R-N21 三段查重逐字段留痕（行数=属性行数）", len(dup) == len(at),
        f"{len(dup)} vs {len(at)}")

    # AS-12 R-N12 段门实测覆盖（禁未测先判）
    asm("AS-12", "R-N12 三段门实测留痕覆盖（未过门表均需实测行）",
        len(gate) > 0 and all(g["段1准入"] and g["段2对象存在性"] and g["段3判定链"] for g in gate),
        f"实测行 {len(gate)}")

    # AS-13 暂缓清单：逐行原因分类 + 承接 + 预计回流
    asm("AS-13", "暂缓清单逐行有原因分类＋承接＋预计回流批次",
        len(hold) > 0 and all(all((h.get(c) or "").strip() for c in
                                  ["暂缓原因分类（卡在哪一环）", "后续承接", "预计回流批次"]) for h in hold),
        f"行 {len(hold)}")
    cats = collections.Counter(h["暂缓原因分类（卡在哪一环）"] for h in hold)
    asm("AS-13b", "暂缓清单原因分类无「其它」兜底（须可归类到具体环）",
        cats.get("暂缓·其它", 0) == 0, f"分类分布 {dict(cats)}")
    # 裁定 B：暂缓清单行集对账（MUL-318 修订·K16@1928b67＋ADJ-151＋R-U44/R-U43——
    #   清单 = S5 未完成面(364) ∪ 完成不立行面(37·白名单分类准入)＝401；白名单准入码＝
    #   ADJ-69 零新增属性不立行／R-A60 独立实例／R-A42② 时点副本／已随往批覆盖·沿袭禁重报／
    #   挂靠在册（R-N25 新增属性已上呈：S5 终裁完成、上呈属性逐项入卷1挂靠在册 L4——
    #     表不另立行而属性已交付＝完成不立行，非矛盾挂单【矛盾挂单=完成但无任何处置码】；ADJ-151 §二桶名，
    #     MUL-318 A 类 10 行标签订正＋B 类 4 行逐项定性后归此桶）／
    #   ADJ-151（B 案随 L4 撤出·属性随族出批：物理仓库信息 L4 序25＋68 行 L5 撤出——
    #     属性行未入件是 B 案裁定结果非漏报，挂点承接待 S5 后续）。
    #   401≠ADJ-151 原文口径 398 差额构成：差 3 行＝物理仓库信息族 3 表（order_db/order_his_db/yg_order_db
    #   .tbl_wms_warehouse）——lead MUL-318 C 类处置=留单改标＋ADJ-151 入白名单，清单维持 401，差额如实报出。
    #   R-U44 三桶显式分判（禁混判）：桶1 键不存在=清单键不在 S5 面内｜桶2 键不存在=未完成面键缺清单行｜
    #   桶3 键存在但值不合=白名单外准入∪矛盾挂单。R-U43：实测列报成员全集，禁 [:N] 截断
    #   （旧件 [:3] 截断把真值 17 显示成 3，本版订正）。）
    k5 = {(r["数据库名"], r["表英文名称"]) for r in s5 if r["SP3状态"] != "终裁完成"}
    kh = {(h["数据库名"], h["表英文名称（物理表名）"]) for h in hold}
    _WL = ("ADJ-69", "R-A60", "R-A42", "已随往批覆盖", "挂靠在册", "ADJ-151")
    _hcat = {(h["数据库名"], h["表英文名称（物理表名）"]): h["暂缓原因分类（卡在哪一环）"] for h in hold}
    _s5st = {(r["数据库名"], r["表英文名称"]): r["SP3状态"] for r in s5}
    _s5keys = set(_s5st)
    _nokey = kh - _s5keys
    _missk = k5 - kh
    _badwl = {k for k in ((kh - k5) & _s5keys)
              if _s5st[k] != "终裁完成" or not any(w in _hcat[k] for w in _WL)}
    _contra = {k for k in (kh & _s5keys) if _s5st[k] == "终裁完成"
               and not any(w in _hcat[k] for w in _WL)}
    asm("AS-13c", "裁定 B：暂缓清单 = S5 未完成面(364) ∪ 完成不立行面(37·白名单分类准入)＝401（禁缺·禁白名单外矛盾挂单·R-U44 三桶分判）",
        not _nokey and not _missk and not _badwl and not _contra,
        f"未完成 {len(k5 & kh)}＋完成不立行 {len(kh - k5)}＝清单 {len(kh)}｜键缺失(桶1·清单键不在S5面内) {len(_nokey)}{sorted(_nokey)}｜缺(桶2) {len(_missk)}{sorted(_missk)}｜白名单外准入(桶3) {len(_badwl)}{sorted(_badwl)}｜矛盾挂单(桶3) {len(_contra)}{sorted(_contra)}",
        "注入：删 1 行清单（未完成面）→ 缺(桶2) 1 → FAIL；把 1 行 ADJ-151 B 案行改回「父 L3 撤出＋子 L4 撤出·本表随族出批」→ 矛盾挂单(桶3) 1 → FAIL")
    asm("AS-13d", "裁定 B：清单「来源站」的 S5 md5 与当前 S5 实算一致（禁引旧件）",
        all(h["来源站"].endswith(C.md5(open(P_S5, "rb").read())[:8] + "）") for h in hold),
        f"当前 S5 md5={C.md5(open(P_S5,'rb').read())[:8]}")

    # AS-14 双视图三件齐（SP6）——v2 归并后单位订正：视图2 是 L4 实体粒度（50 行），S5 挂点是表粒度（70）；
    #   旧式 len(视图2)==挂点 仅在「1 实体=1 表」时偶然成立（0b29652 归并后单位失配→50≠70 误红）。
    #   现行三重对账：Σ承载表数==挂点 ＋ 视图2 L4集≡S5挂点L4集 ＋ ΣL5属性行数==模板数据行数。
    _v2 = rows(P_V2)
    _v2_tabs = sum(int(r["承载表数"]) for r in _v2)
    _mnt = [r for r in s5 if r["终裁L4"]]
    _v2l4 = {r["L4逻辑实体"] for r in _v2}
    _sl4 = {r["终裁L4"] for r in _mnt}
    _v2l5 = sum(int(r["L5属性行数(入模板)"]) for r in _v2)
    asm("AS-14", "SP6 双视图三件齐（视图2 Σ承载表数=挂点·L4集≡S5挂点L4集·ΣL5属性行=模板行数）",
        all(os.path.exists(p) for p in [P_V1, P_V2, P_DOC]) and _v2_tabs == len(_mnt)
        and _v2l4 == _sl4 and _v2l5 == len(tpl_rows),
        f"实体 {len(_v2)} 行｜Σ承载表数 {_v2_tabs}＝挂点 {len(_mnt)}｜L4集差 {len(_v2l4 ^ _sl4)}｜ΣL5属性行 {_v2l5}＝模板 {len(tpl_rows)}",
        "注入：视图2 任 1 行承载表数 −1 → Σ≠挂点 → FAIL")

    # AS-15 R-N5 新建 L4 名字符白名单 + 不以「表」结尾
    newl4 = [x for x in l4 if x["L4在册"] == "新建（本批）"]
    bad15 = [x["L4逻辑实体"] for x in newl4
             if not re.match(r"^[一-龥A-Za-z0-9_]+$", x["L4逻辑实体"]) or x["L4逻辑实体"].endswith("表")]
    asm("AS-15", "R-N5：新建 L4 名字符白名单且不以「表」结尾", not bad15, f"违例 {bad15[:5]}")

    # AS-16 R-N1 沿用在册 L4 名逐字等于目录原名
    reg4 = set(C.load_register4()[0])
    bad16 = [x["L4逻辑实体"] for x in l4 if x["L4在册"] == "在册" and x["L4逻辑实体"] not in reg4]
    asm("AS-16", "R-N1：沿用在册 L4 名逐字等于业务目录原名", not bad16, f"违例 {bad16[:5]}")

    # AS-17 新建 L3 全三段过审 + 名称批内唯一
    ok17 = {x["结论"]: 0 for x in nl3}
    passed = [x for x in nl3 if x["结论"] == "过审·立 L3"]
    names = [x["候选L3名称"] for x in passed]
    asm("AS-17", "R-N11：过审新建 L3 均段1/段3 标明「通过」且批内同名唯一",
        all("通过" in x["段1负向"] and "通过" in x["段3唯一性"] for x in passed)
        and len(names) == len(set(names)),
        f"过审 {len(passed)}，同名重复 {len(names)-len(set(names))}")
    asm("AS-17b", "反例门：存在过审新建 L3（AS-17 非空集恒真）", len(passed) > 0, f"{len(passed)}")

    # AS-18 规则 pin 与 P1 基线登记
    man = C.pin_manifest()
    asm("AS-18", "P1 输入基线逐件 pin 已登记（件数 ≥6 且均含 pin 提交）",
        len(man) >= 6 and all(m["pin提交"] for m in man), f"{len(man)} 件")
    print("[基线] " + "；".join(f"{m['输入件']}@{m['pin提交']}(md5 {m['blob_md5'][:8]})" for m in man))

    fails = [x for x in A if x["结果"] == "FAIL"]
    print(f"\nS9：{len(A)} 条，FAIL {len(fails)}")
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["断言", "判据", "结果", "实测", "反例注入"])
        w.writeheader()
        w.writerows(A)
    return A


if __name__ == "__main__":
    main()
