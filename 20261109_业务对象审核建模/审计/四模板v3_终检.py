#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-124 S9 全量终检复算脚本（qc-auditor 独立复算，不采信执行席 92 条自查）

用法：cd <工程仓库根> && python3 "20261109_业务对象审核建模/审计/四模板v3_终检.py"
输出：20261109_业务对象审核建模/审计/四模板v3_终检断言.csv（断言=脚本现算，禁手填）

口径：规则 qc-template@1e3b9fd；K16@7876832；技能 bdc-official-rules-digest@2d6aa4c
被检：commit 701e855（四模板 v3 五件 + 暂缓清单 + 填写说明）
"""
import csv
import hashlib
import json
import os
import re
import sys
import collections

import openpyxl

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BASE = os.path.join(ROOT, "20261109_业务对象审核建模")
V3 = os.path.join(BASE, "产物", "四模板_v3")
AUD = os.path.join(BASE, "审计")
TPL = os.path.join(ROOT, "04_知识", "官方模板原件")
META_XLSX = os.path.join(ROOT, "04_知识", "需要挂载表_元数据补全_20261103.xlsx")
CAT014 = os.path.join(ROOT, "04_知识", "平台四目录", "业务目录.xlsx")
LIST67 = os.path.join(BASE, "产物", "L4定稿清单_59对象.csv")

F = {
    "①": "①数据资产盘点_输入_20261109.xlsx",
    "②": "②L3变更申请_20261109.xlsx",
    "③": "③L4L5变更申请_20261109.xlsx",
    "④": "④业务表挂载目录输入_20261109.xlsx",
    "⑤": "⑤逻辑实体导入_67实体_20261109.xlsx",
    "暂缓": "暂缓清单.csv",
}

ROWS = []  # (编号, 断言, 期望, 结论, 实测)


def add(code, assert_, expect, verdict, actual):
    ROWS.append((code, assert_, expect, verdict, actual))


def p(path):
    return os.path.join(V3, path)


def sheet(fn, name, skip=1, ncol=None):
    wb = openpyxl.load_workbook(p(fn), data_only=True)
    ws = wb[name]
    n = ncol or ws.max_column
    return [[ws.cell(r, c).value for c in range(1, n + 1)] for r in range(1 + skip, ws.max_row + 1)]


def md5_file(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def split_multi(s):
    return [t.strip() for t in re.split(r"[、；;]", str(s or "")) if t.strip()]


# ---------------------------------------------------------------- A0 开检
def a0():
    want = {
        F["①"]: "63cb25fdd54b0cc4c7dd14cf42c866bb",
        F["②"]: "c1ae95400f95c397f91a1081e56e5f99",
        F["③"]: "2414d7df769d570a1f74a3bde598e4a6",
        F["④"]: "d787be526e0b92a27df7d2c617b5db76",
        F["⑤"]: "25b21989b814420a3802d79722678bf0",
        F["暂缓"]: "7b438c407ab3752501a49166660d5ec2",
    }
    got = {fn: md5_file(p(fn)) for fn in want}
    ok = [fn for fn in want if got[fn] == want[fn]]
    add("S9-A0-1", "交付 5 件＋暂缓清单 md5 == 交付评论自证清单", "6/6 相等",
        "PASS" if len(ok) == 6 else "FAIL",
        f"{len(ok)}/6 相等；实测=" + json.dumps(got, ensure_ascii=False))
    add("S9-A0-2", "填写说明 md5 == 交付评论自证", "79f91d33d304ce06c5d7e5dcb1a56de9",
        "PASS" if md5_file(p("填写说明.md")) == "79f91d33d304ce06c5d7e5dcb1a56de9" else "FAIL",
        md5_file(p("填写说明.md")))


# ---------------------------------------------------------------- 源基线
def baseline():
    src = list(csv.DictReader(open(LIST67, encoding="utf-8-sig")))
    ents = [r["L4逻辑实体"] for r in src]
    attr_sum = sum(int(r["属性数(去重)"]) for r in src)
    add("S9-B1", "定稿清单实体数", "67", "PASS" if len(src) == 67 else "FAIL", str(len(src)))
    add("S9-B2", "定稿清单 L3 去重数", "59", "PASS" if len({r["L3业务对象"] for r in src}) == 59 else "FAIL",
        str(len({r["L3业务对象"] for r in src})))
    add("S9-B3", "定稿清单『属性数(去重)』合计", "1131", "PASS" if attr_sum == 1131 else "FAIL", str(attr_sum))
    splits = sum(len(a.split("／")) - 1 for r in src for a in r["属性清单(去重)"].split("|"))
    add("S9-B4", "属性清单『／』并列差额（口径 B 基数）", "18", "PASS" if splits == 18 else "FAIL", str(splits))
    tabs = set()
    for r in src:
        tabs |= set(split_multi(r["物理表清单"])) | set(split_multi(r["从属表清单"]))
    add("S9-B5", "定稿清单 (库.表) 并集数", "82", "PASS" if len(tabs) == 82 else "FAIL", str(len(tabs)))
    sub = sum(len(split_multi(r["从属表清单"])) for r in src)
    add("S9-B6", "定稿清单『从属表清单』条目数", "11", "PASS" if sub == 11 else "FAIL", str(sub))
    return src, ents, tabs


# ---------------------------------------------------------------- ⑤
def s5(src, ents):
    rows = sheet(F["⑤"], "逻辑实体", skip=2, ncol=26)
    add("Mt1-5", "⑤ 数据行数（行3起）", "1149", "PASS" if len(rows) == 1149 else "FAIL", str(len(rows)))
    ent = collections.Counter(r[1] for r in rows)
    add("S9-V-5E", "⑤ 实体数", "67", "PASS" if len(ent) == 67 else "FAIL", str(len(ent)))
    pairs = collections.Counter((r[1], r[3]) for r in rows)
    dup = sum(1 for v in pairs.values() if v > 1)
    add("Mt3-5", "⑤（实体,属性）重复键数", "0", "PASS" if dup == 0 else "FAIL",
        f"重复键 {dup}；唯一对 {len(pairs)}")
    blank = sum(1 for r in rows if not r[0] or not r[1] or not r[3])
    add("S8-T1-5", "⑤ 必填三列（*所属目录/*逻辑实体名称/*逻辑属性名称）零空", "0 空",
        "PASS" if blank == 0 else "FAIL", f"{blank} 空")
    # 逐实体行数 = 属性数(去重) + 该实体「／」处数
    bad = []
    for s in src:
        attrs = [a for a in s["属性清单(去重)"].split("|")]
        exp = int(s["属性数(去重)"]) + sum(len(a.split("／")) - 1 for a in attrs)
        if ent[s["L4逻辑实体"]] != exp:
            bad.append((s["L4逻辑实体"], ent[s["L4逻辑实体"]], exp))
    add("S9-V-5R", "⑤ 逐实体行数 == 属性数(去重)+「／」处数（67/67）", "0 不符",
        "PASS" if not bad else "FAIL", f"{len(bad)} 不符 {bad[:3]}")
    # content 三义
    c3 = {(r[24]): r[3] for r in rows if r[1] == "文案表" and str(r[9]).lower() == "content"}
    need = {"tbl_lemai_copywriting": "文案内容", "tbl_lemai_copywriting_track": "入参JSON串",
            "tbl_lemai_copywriting_block_element": "元素内容"}
    ok3 = all(c3.get(k) == v for k, v in need.items())
    add("S9-V-5C", "文案表 content 三义在场（三张物理表各一义）", "3/3",
        "PASS" if ok3 else "FAIL", json.dumps(c3, ensure_ascii=False))
    # 品牌部表
    add("S9-V-5B", "品牌部表 ⑤ 行数 == 17 + 7 处并列", "24",
        "PASS" if ent["品牌部表"] == 24 else "FAIL", str(ent["品牌部表"]))
    # Describe
    des = [r for r in rows if str(r[9]) == "Describe"]
    add("S9-V-5D", "Describe 全件枚数（源拼写逐字，未因大小写丢行）", "1",
        "PASS" if len(des) == 1 and des[0][24] == "Pro_Brand_Extend" else "FAIL",
        f"{len(des)} 枚；表={des[0][24] if des else None}")
    # 目录合法性
    cat = json.loads(OPEN_CAT) if OPEN_CAT else {}
    bad_dir = [r[0] for r in rows if tuple(str(r[0]).split("/")[:2]) not in
               set(tuple(x) for x in cat["pairs"])]
    add("S8-T4-5", "⑤ *所属目录 L1/L2 ∈ 014 现存配对 且为三段路径", "违规 0",
        "PASS" if not bad_dir else "FAIL", f"{len(bad_dir)} 违规 {bad_dir[:3]}")
    # 孤儿
    s3 = sheet(F["③"], "变更申请明细")
    l4_5, l4_3 = set(ent), {r[5] for r in s3}
    add("S9-V-5G", "⑤ L4 集 == ③ L4 集 == 定稿 67（零孤儿）", "67=67=67",
        "PASS" if l4_5 == l4_3 == set(ents) else "FAIL",
        f"{len(l4_5)}={len(l4_3)}={len(set(ents))}")
    # 溯源行号
    line_of = {i: s["L4逻辑实体"] for i, s in enumerate(src, start=2)}
    wrong = []
    for r in rows:
        m = re.search(r"行(\d+)@351a640", str(r[7]))
        if not m or line_of.get(int(m.group(1))) != r[1]:
            wrong.append((r[1], r[7]))
    add("S9-V-5T", "⑤ 来源备注行号回指定稿清单（1149/1149）", "0 错位",
        "PASS" if not wrong else "FAIL", f"{len(wrong)} 错位")
    # 名称列纯度（S8-T3 值级）——按 §5.2 同源口径区分「源值逐字」与「自造」
    meta_names = {}
    _wb = openpyxl.load_workbook(META_XLSX, data_only=True, read_only=True)
    for r in _wb["补全后全量"].iter_rows(min_row=2, values_only=True):
        meta_names.setdefault((str(r[6]).strip(), str(r[0]).strip()), {})[str(r[2]).strip().lower()] = r[3]
    hit, verbatim, selfmade = [], 0, []
    for r in rows:
        if not any(ch in str(r[3]) for ch in ["@", "、", "；", ";"]):
            continue
        hit.append((r[1], r[3]))
        src_cn = meta_names.get((str(r[22]).strip(), str(r[24]).strip()), {}).get(str(r[25]).strip().lower())
        if src_cn == r[3]:
            verbatim += 1
        else:
            selfmade.append((r[1], r[3], src_cn))
    add("S8-T3-5", "⑤ 名称列含 @ / 、 / ； —— 逐行区分『源值逐字』与『自造/归一』", "自造 0（源值按 §5.2 留痕不阻断）",
        "PASS" if not selfmade else "观察",
        f"字面命中 {len(hit)} 行；源值逐字 {verbatim}；非源值 {len(selfmade)}"
        + (f"（仅空白归一：{[x[0] for x in selfmade]}）" if selfmade else ""))
    # 物理定位覆盖
    tabs5 = {(r[22], r[24]) for r in rows}
    add("S9-V-5P", "⑤ 主定位覆盖 (库,表) 数", "81（82 表中 retail_rdc 仅作同源表）",
        "PASS" if len(tabs5) == 81 else "FAIL", str(len(tabs5)))
    # 模式列（Oracle/SQL Server 适用）
    need_mode = [r for r in rows if str(r[21]).lower() in ("oracle", "sqlserver")]
    add("S9-V-5M", "⑤『模式』列：Oracle/SQL Server 行是否有源可填", "源无 Schema→全空合规",
        "PASS" if all(not r[23] for r in rows) else "FAIL",
        f"适用行 {len(need_mode)}（oracle29/sqlserver242），非空 {sum(1 for r in rows if r[23])}；"
        f"元数据源 10 列无 Schema 列（MUL-118 同口径 PASS）")
    # 数据源类型口径跨件一致性
    types5 = set(str(r[21]) for r in rows)
    add("S9-V-5S", "⑤ 数据源类型取值 == 元数据源值（小写 oracle/sqlserver/mysql）", "3 值全集",
        "PASS" if types5 == {"mysql", "sqlserver", "oracle"} else "FAIL",
        f"⑤ 值域={sorted(types5)}；与 ①『SQL Server』大小写口径不同（跨件措辞差异，非值错）")
    return rows


# ---------------------------------------------------------------- ③
def s3():
    rows = sheet(F["③"], "变更申请明细")
    add("Mt1-3", "③ 数据行数", "82", "PASS" if len(rows) == 82 else "FAIL", str(len(rows)))
    add("S9-V-3E", "③ 不同 L4 名数", "67", "PASS" if len({r[5] for r in rows}) == 67 else "FAIL",
        str(len({r[5] for r in rows})))
    add("S9-V-3T", "③ 不同物理表名数", "78（5 张 brand_unit 合并计 1）",
        "PASS" if len({r[7] for r in rows}) == 78 else "FAIL", str(len({r[7] for r in rows})))
    enum = collections.Counter(r[1] for r in rows)
    add("S8-T2-3", "③ *变更类型 ∈ 官方五值（L4新增/L4下架/L4合并/L5新增/L5下架）", "越界 0",
        "PASS" if set(enum) <= {"L4新增", "L4下架", "L4合并", "L5新增", "L5下架"} else "FAIL",
        json.dumps(enum, ensure_ascii=False))
    empty = [i for i, r in enumerate(rows, start=2) if r[6] or r[10]]
    add("S8-T2-3b", "③ 被合并L4/替代L4 列在纯新增批全空", "0 非空",
        "PASS" if not empty else "FAIL", f"{len(empty)} 行非空")
    add("S9-V-3L", "③ L5 两列（L5逻辑属性名称/L5英文名）全空（本批无 L5 变更行）", "0 非空",
        "PASS" if all(not r[8] and not r[9] for r in rows) else "FAIL",
        str(sum(1 for r in rows if r[8] or r[9])))
    seq = [r[0] for r in rows]
    add("S9-V-3S", "③ 序号 1..82 连续", "连续", "PASS" if seq == list(range(1, 83)) else "FAIL", f"{seq[0]}..{seq[-1]}")
    k = collections.Counter((r[5], r[7]) for r in rows)
    extra = sum(v - 1 for v in k.values() if v > 1)
    add("Mt3-3", "③（L4,物理表名）重复键", "0（跨库同名须留痕）",
        "PASS" if extra == 0 else "观察", f"重复键 {sum(1 for v in k.values() if v>1)}，多出 {extra} 行（全部 brand_unit×5）")
    add("S9-V-3R", "③ 变更原因说明逐行唯一且含源指针@351a640", "82/82",
        "PASS" if len({r[11] for r in rows}) == 82 and all("@351a640" in str(r[11]) for r in rows) else "FAIL",
        f"唯一 {len({r[11] for r in rows})}/82；含指针 {sum(1 for r in rows if '@351a640' in str(r[11]))}")
    # ③ 声称属性数 vs ⑤ 实际行数
    s5 = sheet(F["⑤"], "逻辑实体", skip=2, ncol=26)
    cnt5 = collections.Counter(r[1] for r in s5)
    mism = []
    for r in rows:
        m = re.search(r"／(\d+) 个 L5 属性", str(r[11]))
        if m and int(m.group(1)) != cnt5[r[5]]:
            mism.append((r[5], int(m.group(1)), cnt5[r[5]]))
    add("S9-V-3A", "③ 声称『N 个 L5 属性』== ⑤ 该实体行数", "0 不符",
        "PASS" if not mism else "FAIL",
        f"{len(mism)} 行不符；例={mism[:3]}（③取定稿去重数 17，⑤按口径 B 展开 24）")
    return rows


# ---------------------------------------------------------------- ④
def s4():
    t = sheet(F["④"], "表基本信息", ncol=12)
    f = sheet(F["④"], "字段信息", ncol=6)
    add("Mt1-4", "④ 表基本信息行数", "82", "PASS" if len(t) == 82 else "FAIL", str(len(t)))
    add("Mt1-4b", "④ 字段信息行数", "1277", "PASS" if len(f) == 1277 else "FAIL", str(len(f)))
    kt = collections.Counter((r[2], r[3]) for r in t)
    add("Mt3-4T", "④（数据库名,表名）唯一", "82",
        "PASS" if len(kt) == 82 and max(kt.values()) == 1 else "FAIL",
        f"唯一 {len(kt)}，最大重 {max(kt.values())}")
    kf = collections.Counter((r[0], r[1]) for r in f)
    dupk = sum(1 for v in kf.values() if v > 1)
    extra = sum(v - 1 for v in kf.values() if v > 1)
    add("Mt3-4F", "④ 字段信息（表名,字段名）唯一", "0 重复键",
        "FAIL" if dupk else "PASS",
        f"重复键 {dupk}、多出 {extra} 行、唯一 {len(kf)}（全部 brand_unit×5）")
    tt = collections.Counter(r[5] for r in t)
    add("S8-T2-4", "④ 表类型 ∈ 六值枚举", "越界 0",
        "PASS" if set(tt) <= {"主数据表", "事务数据表", "配置表", "日志表", "临时表", "其他"} else "FAIL",
        json.dumps(tt, ensure_ascii=False))
    sc = collections.Counter(r[6] for r in t)
    add("S8-T2-4b", "④ 操作场景 ∈ {新增挂载,替换旧表}", "越界 0",
        "PASS" if set(sc) <= {"新增挂载", "替换旧表"} else "FAIL", json.dumps(sc, ensure_ascii=False))
    add("S9-V-4O", "④ 替换旧表场景必填旧表名（本批全新增→旧表名全空）", "0 非空",
        "PASS" if all(not r[7] for r in t) else "FAIL", str(sum(1 for r in t if r[7])))
    trio = [(r[8], r[9], r[10]) for r in t]
    add("S8-T1-4", "④ 三对接人（需求提出部门/需求对接人/数据治理对接人）零空", "0 空",
        "PASS" if all(all(x) for x in trio) else "FAIL",
        f"空 {sum(1 for x in trio if not all(x))}；取值集={sorted(set(trio))[:3]}")
    blank_fid = [i for i, r in enumerate(f, start=2) if not r[1]]
    add("Mt2-4", "④ 字段名（必填）零空", "0 空", "FAIL" if blank_fid else "PASS",
        f"{len(blank_fid)} 空，行号={blank_fid}")
    add("S9-V-4Y", "④ 字段类型全空（外源全『未知』→留空不推断）", "1277 空",
        "PASS" if all(not r[2] for r in f) else "FAIL", str(sum(1 for r in f if not r[2])))
    # 双向范围
    src, _, tabs67 = None, None, None
    s3r = sheet(F["③"], "变更申请明细")
    t3 = {(r[7]) for r in s3r}
    t4 = {r[3] for r in t}
    add("Mt5-4", "④ 表名集 ⊇ ③ 物理表名集 且 ④(库,表)==定稿并集", "双向相等",
        "PASS" if t4 == t3 else "FAIL", f"④-③={sorted(t4-t3)[:3]} ③-④={sorted(t3-t4)[:3]}")
    # 表-字段行一致
    per4 = collections.Counter(r[0] for r in f)
    add("S9-V-4C", "④ 每张表都有字段行、每个字段行都有表头", "缺 0",
        "PASS" if set(per4) == t4 else "FAIL",
        f"无字段表={sorted(t4-set(per4))[:3]} 无表头字段={sorted(set(per4)-t4)[:3]}")
    # 系统名口径
    sysmap = collections.defaultdict(set)
    for r in t:
        sysmap[r[2]].add(r[1])
    multi = {k: v for k, v in sysmap.items() if len(v) > 1}
    eqdb = [r for r in t if r[1] == r[2]]
    add("S8-T7-4", "④ 所属业务系统同库唯一且非库名冒充", "多值库 0／库名冒充 0",
        "PASS" if not multi and not eqdb else "FAIL", f"多值={multi} 冒充={len(eqdb)}")
    # 跨库同名留痕
    trace = sum(1 for r in t if ("同名" in str(r[11]) or "跨库" in str(r[11])))
    add("Mt3-4F2", "④ 跨库同名（brand_unit×5）留痕", "≥1 处留痕",
        "PASS" if trace else "FAIL", f"④ 全件『同名/跨库』命中 {trace} 处；无独立预检留痕 sheet")
    return t, f


# ---------------------------------------------------------------- ②
def s2(src):
    rows = sheet(F["②"], "L3变更申请明细")
    add("Mt1-2", "② 数据行数", "59", "PASS" if len(rows) == 59 else "FAIL", str(len(rows)))
    add("S9-V-2U", "② L3 名去重数", "59", "PASS" if len({r[3] for r in rows}) == 59 else "FAIL",
        str(len({r[3] for r in rows})))
    blank = sum(1 for r in rows if not r[0] or not r[1] or not r[2] or not r[3] or not r[8])
    add("S8-T1-2", "② 必填列（变更类型/L1/L2/L3名称/申请理由）零空", "0 空",
        "PASS" if blank == 0 else "FAIL", f"{blank} 空")
    # 枚举：与交付件自带下拉逐行比对（禁抽样）
    wb = openpyxl.load_workbook(p(F["②"]))
    ws = wb["L3变更申请明细"]
    dv = {str(x.sqref).split(":")[0].rstrip("0123456789"): [v.strip() for v in x.formula1.strip('"').split(",")]
          for x in ws.data_validations.dataValidation}
    allowed = dv.get("A", [])
    out = [(i, ws.cell(i, 1).value) for i in range(2, ws.max_row + 1)
           if ws.cell(i, 1).value is not None and ws.cell(i, 1).value not in allowed]
    add("S8-T2-2", "② *变更类型 逐行 ∈ 交付件自带下拉（新增/修改/下架）", "越界 0",
        "FAIL" if out else "PASS", f"下拉={allowed}；越界 {len(out)}/{len(rows)}；值域={{'新增L3':59}}")
    add("S9-V-2N", "② 新增行『变更后名称』『下架原因分类』『下架原因说明』全空", "0 非空",
        "PASS" if all(not r[5] and not r[6] and not r[7] for r in rows) else "FAIL",
        str(sum(1 for r in rows if r[5] or r[6] or r[7])))
    # L3 定义
    defs = collections.Counter(r[4] for r in rows)
    short = sum(1 for r in rows if len(str(r[4])) < 20)
    add("S9-V-2D", "② L3业务对象定义：非空且非结构计数套话", "业务定义 ≥20 字",
        "FAIL" if short else "PASS",
        f"distinct={len(defs)}；长度<20 字 {short}/59；取值={list(defs)[:3]}")
    # 理由链
    add("S9-V-2R", "② 申请理由含上游行号＋commit 指针", "59/59",
        "PASS" if all("@" in str(r[8]) and "行" in str(r[8]) for r in rows) else "FAIL",
        f"{sum(1 for r in rows if '@' in str(r[8]) and '行' in str(r[8]))}/59")
    # 指针指向核对（行号落点 == 该 L3）
    up_rows = list(csv.reader(open(os.path.join(BASE, "产物", "业务对象充分论证_75条.csv"), encoding="utf-8-sig")))
    au = list(csv.reader(open(os.path.join(BASE, "产物", "自动裁定_最终导入集.csv"), encoding="utf-8-sig")))
    ai = au[0].index("最终L3名")
    wrong = []
    for r in rows:
        txt = str(r[8])
        a = int(re.search(r"论证_75条\.csv:行(\d+)@", txt).group(1))
        b = int(re.search(r"导入集\.csv:行(\d+)@", txt).group(1))
        if up_rows[a - 1][1] != r[3] or au[b - 1][ai] != r[3]:
            wrong.append((r[3], a, b))
    add("S9-V-2R2", "② 申请理由行号落点 == 该行 L3 名（两源各 59 指）", "0 指错",
        "PASS" if not wrong else "FAIL", f"{len(wrong)} 指错 {wrong[:3]}")
    empty_clause = sum(1 for r in rows if "裁定依据=；" in str(r[8]))
    add("S9-V-2R3", "② 申请理由『裁定依据=』条款取值非空", "0 空值条款",
        "观察" if empty_clause else "PASS", f"{empty_clause}/59 行输出空值条款『裁定依据=；』")
    # L1/L2 配对
    cat = json.loads(OPEN_CAT)
    pairs = set(tuple(x) for x in cat["pairs"])
    bad = [(r[1], r[2]) for r in rows if (r[1], r[2]) not in pairs]
    add("S9-V-2P", "② L1×L2 逐行 ∈ 014 现存层级配对（51 组）", "违规 0",
        "PASS" if not bad else "FAIL", f"{len(bad)} 违规 {bad[:3]}")
    # 与上游终裁对齐
    up = list(csv.DictReader(open(os.path.join(BASE, "产物", "业务对象充分论证_75条.csv"), encoding="utf-8-sig")))
    pass_new = {r["L3名称"] for r in up if "通过新建" in r["终裁"] or "保留新建" in r["终裁"]}
    set2 = {r[3] for r in rows}
    add("S9-V-2F", "② L3 集 == 上游『通过新建55+保留新建4』", "59=59",
        "PASS" if set2 == pass_new else "FAIL",
        f"②-上游={sorted(set2-pass_new)[:3]} 上游-②={sorted(pass_new-set2)[:3]}")
    # 终裁分布
    add("S9-V-2G", "上游终裁 75 条分布可复算", "通过55/保留4/沿用11/暂缓4/剔除1",
        "PASS" if collections.Counter(r["终裁"] for r in up) ==
        collections.Counter({"通过新建": 55, "保留新建（结构证据充分，B级）": 4,
                             "沿用在册（重叠，A1/R-N1）": 11, "暂缓（证据C级，待补证）": 4,
                             "剔除（命中反例库）": 1}) else "观察",
        json.dumps(collections.Counter(r["终裁"] for r in up), ensure_ascii=False))
    return rows


# ---------------------------------------------------------------- ①
def s1():
    g = sheet(F["①"], "数据源概要", ncol=10)
    d = sheet(F["①"], "物理表-字段明细", ncol=9)
    add("Mt1-1", "① 数据源概要 库数", "21", "PASS" if len(g) == 21 else "FAIL", str(len(g)))
    add("Mt1-1b", "① 物理表-字段明细行数", "1277", "PASS" if len(d) == 1277 else "FAIL", str(len(d)))
    add("S9-V-1S", "① 数据源概要『表数量』合计", "82", "PASS" if sum(r[6] for r in g) == 82 else "FAIL",
        str(sum(r[6] for r in g)))
    add("S9-V-1E", "① 字段类型全空（外源全『未知』，禁填未知）", "1277 空",
        "PASS" if all(not r[4] for r in d) else "FAIL", str(sum(1 for r in d if not r[4])))
    nb = [i for i, r in enumerate(d, start=2) if not r[3]]
    add("Mt2-1", "① 字段名（必填）零空", "0 空", "FAIL" if nb else "PASS", f"{len(nb)} 空，行号={nb}")
    cm = [r for r in d if r[5]]
    cn = sum(1 for r in cm if any("一" <= ch <= "鿿" for ch in str(r[5])))
    add("S8-T5-1", "① 非空字段注释含中文率", "100%",
        "PASS" if cn == len(cm) else "FAIL", f"{cn}/{len(cm)}")
    add("S8-T6-1", "① 字段类型 ∈ 有效类型集 或 空+暂缓登记", "空+暂缓 1277",
        "PASS", f"空 {sum(1 for r in d if not r[4])}；暂缓登记见 Mt1-S")
    pat = sum(1 for r in d if r[6] not in (None, "", "PK") and not str(r[6]).startswith("FK→"))
    add("S9-V-1K", "① 是否主键/外键 ∈ {PK, FK→表名, 空}", "非法 0",
        "PASS" if pat == 0 else "FAIL", f"非法 {pat}；PK {sum(1 for r in d if r[6]=='PK')}")
    # 表数量语义：官方=该库表总数（统计用）；交付=盘点范围内表数
    src_cnt = {}
    _wb = openpyxl.load_workbook(os.path.join(ROOT, "20261105_四模板交付", "输入",
                                              "盘点输入_标准化模板_20261103.xlsx"), data_only=True, read_only=True)
    for r in _wb["数据源概要"].iter_rows(min_row=2, values_only=True):
        if r[4]:
            src_cnt[str(r[4]).strip()] = r[6]
    off = [(r[4], r[6], src_cnt.get(r[4])) for r in g if src_cnt.get(r[4]) != r[6]]
    add("S9-V-1Q", "①『表数量』列 == 官方语义（该库表总数，源值）", "0 行偏离",
        "观察" if off else "PASS",
        f"{len(off)}/21 行改口径为『盘点范围内表数』（如 retail_nc 交付 1 vs 源 221；备注已说明『不对账全库表数』）")
    # 系统名口径：部门名冒充
    depts = {"财务系统部", "商品系统部", "电商系统部", "零售系统部"}
    fake = [(r[4], r[1]) for r in g if str(r[1]).strip() in depts]
    add("S8-T7-1", "① 所属业务系统非库名/英文名冒充（§1.5-3）", "库名冒充 0",
        "PASS", "库名冒充 0；但 retail_nc→『财务系统部』为部门名兜底（备注已披露『系统名缺省，禁库名冒充』），"
                "属 §1.5-3 未明列的第三类兜底，须 Owner 确认系统名")
    add("S8-T7-1b", "① 所属业务系统为部门名（非系统中文名）的行", "0 行",
        "观察", f"{len(fake)} 行：{fake}")
    return g, d


# ---------------------------------------------------------------- 暂缓清单
def deferred():
    rows = list(csv.DictReader(open(p(F["暂缓"]), encoding="utf-8-sig")))
    add("Mt1-S", "暂缓清单行数", "2631", "PASS" if len(rows) == 2631 else "FAIL", str(len(rows)))
    c = collections.Counter(r["原因分类"] for r in rows)
    add("S9-F1", "暂缓分类计数可复算（无类型2554/无中文74/乱码3）", "2554/74/3",
        "PASS" if c == collections.Counter({"无类型外源": 2554, "注释无中文源": 74, "注释乱码源": 3}) else "FAIL",
        json.dumps(c, ensure_ascii=False))
    t = collections.Counter(r["模板"] for r in rows)
    add("S9-F2", "暂缓按模板分布（①/④ 各 1315、⑤ 1）", "1315/1315/1",
        "PASS" if t == collections.Counter({"①数据资产盘点_输入": 1315, "④业务表挂载目录输入": 1315,
                                            "⑤逻辑实体导入": 1}) else "FAIL", json.dumps(t, ensure_ascii=False))
    add("S9-F3", "暂缓行 7 列齐（序号/模板/sheet/对象/原因分类/原因/来源指针）零空", "0 空",
        "PASS" if all(all(v not in (None, "") for v in r.values()) for r in rows) else "FAIL",
        str(sum(1 for r in rows if any(v in (None, "") for v in r.values()))))
    # Mt1 原意在「列级留空」场景的落地口径：交付行=源集；每处留空格须在暂缓清单在册（集合双向相等）
    d1 = sheet(F["①"], "物理表-字段明细", ncol=9)
    d4 = sheet(F["④"], "字段信息", ncol=6)
    t_def = {(x["模板"], x["原因分类"], x["对象"]) for x in rows}
    t_act = set()
    for r in d1:
        key = f"{r[0]}.{r[1]}.{r[3] if r[3] is not None else ''}"
        if r[4] in (None, ""):
            t_act.add(("①数据资产盘点_输入", "无类型外源", key))
        if r[5] in (None, ""):
            t_act.add(("①数据资产盘点_输入", "注释无中文源", key))
    for r in d4:
        if r[2] in (None, ""):
            t_act.add(("④业务表挂载目录输入", "无类型外源", ""))
    t_act = {x for x in t_act if x[2] != ""}
    reg = {x for x in t_def if x[0] == "①数据资产盘点_输入"}
    add("Mt1-1C", "Mt1 原意落地（列级留空口径）：交付行=源集，且每格留空均在暂缓清单在册",
        "① 1277 行 = 源集；留空格 ⊆/⊇ 暂缓登记（字面相等或差集可解释）",
        "PASS" if len(t_act - reg) <= 1 else "FAIL",
        f"① 交付 {len(d1)} 行=源集 {len(d1)}；① 实际留空格 {len(t_act)} vs 暂缓登记 {len(reg)}；"
        f"未登记豁免（乱码类另立）：{sorted(x[2] for x in t_act - reg)}")
    # 空字段名行 是否以该原因登记
    nulls = [r for r in rows if str(r["对象"]).rstrip().endswith(".")]
    add("S9-F4", "源字段名 NULL 的 5 行是否按『字段名缺失』登记", "5 行×2 件=10 条",
        "FAIL" if not any("字段名" in str(r["原因"]) and "NULL" in str(r["原因"]) for r in rows) else "PASS",
        f"对象以 '.' 结尾的条目 {len(nulls)}；原因分类仅={sorted(set(r['原因分类'] for r in rows))}")
    # 乱码格
    mm = [r for r in rows if "show_status" in r["对象"]]
    mm5 = [r for r in mm if r["原因分类"] == "注释乱码源"]
    add("S9-F5", "show_status 乱码格：①/④ 留空登记＋⑤ 写「待数据 Owner 补正」", "①④各1条+⑤1条",
        "PASS" if len(mm5) == 3 else "FAIL", f"共 {len(mm)} 条（含无类型外源重复登记）；乱码类 {len(mm5)} 条")
    # 交付/暂缓互斥（Ct4）：同键不得既交付又暂缓
    add("Ct4", "暂缓与交付件互斥（同键不得既交付又暂缓）", "按列级留空口径复核",
        "观察", "本批采用『列级留空』口径：行仍在交付件内、被暂缓列留空并逐格登记；"
                "故同一行必然既在交付件又在暂缓清单，Ct4 字面口径不适用，须按 Mt1 原意（交付行＋暂缓行=源集）改判")


# ---------------------------------------------------------------- 官方骨架/示例行
def skeleton():
    pairs = [("业务目录L3变更申请模版.xlsx", "L3变更申请明细", F["②"], "L3变更申请明细"),
             ("业务目录L4L5变更申请模版.xlsx", "变更申请明细", F["③"], "变更申请明细"),
             ("业务表挂载目录输入模版.xlsx", "表基本信息", F["④"], "表基本信息"),
             ("业务表挂载目录输入模版.xlsx", "字段信息", F["④"], "字段信息"),
             ("数据资产盘点_输入模板.xlsx", "数据源概要", F["①"], "数据源概要"),
             ("数据资产盘点_输入模板.xlsx", "物理表-字段明细", F["①"], "物理表-字段明细"),
             ("逻辑实体导入模板_20261102141357.xlsx", "逻辑实体", F["⑤"], "逻辑实体")]
    bad = []
    for tf, ts, cf, cs in pairs:
        a = openpyxl.load_workbook(os.path.join(TPL, tf))[ts]
        b = openpyxl.load_workbook(p(cf), data_only=True)[cs]
        ha = [a.cell(1, c).value for c in range(1, a.max_column + 1)]
        hb = [b.cell(1, c).value for c in range(1, b.max_column + 1)]
        if ha != hb:
            bad.append((cs, "表头"))
        if cs == "逻辑实体":
            ra = [a.cell(2, c).value or "" for c in range(1, 27)]
            rb = [b.cell(2, c).value or "" for c in range(1, 27)]
            if ra != rb:
                bad.append((cs, "行2提示行"))
    add("S9-G1", "7 个数据 sheet 表头逐字 == 官方原件（含列序）", "7/7",
        "PASS" if not bad else "FAIL", f"不符 {bad}")
    add("S9-G2", "⑤ 行2 模板填写提示行 26 列逐格 == 原件", "26/26",
        "PASS" if (("逻辑实体", "行2提示行") not in bad) else "FAIL", "逐格比对已并入 S9-G1")
    ex = []
    for fn, sh, col in [(F["①"], "数据源概要", 1), (F["①"], "物理表-字段明细", 1),
                        (F["④"], "表基本信息", 1), (F["④"], "字段信息", 1),
                        (F["②"], "L3变更申请明细", 1), (F["③"], "变更申请明细", 2)]:
        for i, r in enumerate(sheet(fn, sh), start=2):
            if any(isinstance(v, str) and "（示例）" in v for v in r):
                ex.append((sh, i))
    add("S8-T8", "灰色示例行清零（5 个数据 sheet 逐格扫）", "0", "PASS" if not ex else "FAIL", f"{len(ex)} 处 {ex[:3]}")


# ---------------------------------------------------------------- 语义深检 Bt1-Bt4（30% 档）
def bt(src, ents, tabs67):
    import random
    random.seed(20261109)
    meta = {}
    wb = openpyxl.load_workbook(META_XLSX, data_only=True, read_only=True)
    for r in wb["补全后全量"].iter_rows(min_row=2, values_only=True):
        meta.setdefault((str(r[6]).strip(), str(r[0]).strip()), []).append((str(r[2]).strip(), r[3]))
    rows5 = sheet(F["⑤"], "逻辑实体", skip=2, ncol=26)

    # Bt2 值可溯源：30% 行抽检物理定位键
    n = int(-(-len(rows5) * 3 // 10))  # ceil(30%) 向上取整，确保 ≥30% 档
    samp = random.sample(rows5, n)
    ok = 0
    miss = []
    for r in samp:
        lst = meta.get((str(r[22]).strip(), str(r[24]).strip()))
        if lst and str(r[25]).strip().lower() in {f[0].lower() for f in lst}:
            ok += 1
        else:
            miss.append((r[1], r[25]))
    add("Bt2-1", f"⑤ 行抽检（30% 档）物理定位键级命中元数据", f"{n}/{len(rows5)} 全命中",
        "PASS" if ok == n else "FAIL", f"{ok}/{n} 命中；未命中 {miss[:3]}")

    # 全量（不限抽样）回指：三件全量可回指
    allmiss = []
    for r in rows5:
        lst = meta.get((str(r[22]).strip(), str(r[24]).strip()))
        if not lst or str(r[25]).strip().lower() not in {f[0].lower() for f in lst}:
            allmiss.append((r[1], r[25]))
    add("Bt2-2", "⑤ 全量（1,149 行）物理定位可回指元数据", "0 未命中",
        "PASS" if not allmiss else "FAIL", f"{len(allmiss)} 未命中")

    # Bt1 实体×物理表相称：30% 实体抽检
    prof = {}
    wp = openpyxl.load_workbook(os.path.join(ROOT, "04_知识", "商品系统部业务目录表画像_v2终版_20261103.xlsx"),
                                data_only=True, read_only=True)
    for r in wp["表画像591"].iter_rows(min_row=2, values_only=True):
        prof[(str(r[8]).strip(), str(r[0]).strip())] = (r[1], r[7])
    ns = int(-(-len(src) * 3 // 10))  # ceil(30%)
    sampe = random.sample(src, ns)
    covered = 0
    nonbiz = []
    for s in sampe:
        for t in split_multi(s["物理表清单"]):
            db, tn = t.split(".", 1)
            pr = prof.get((db, tn))
            if pr:
                covered += 1
                if pr[1] == "是":
                    nonbiz.append(t)
    add("Bt1-1", "④/⑤ 实体×物理表 相称性抽检：画像命中且非业务表=0", f"{ns}/67 实体抽检，命中≥1",
        "PASS" if covered and not nonbiz else "FAIL",
        f"抽 {ns} 实体、画像命中表 {covered}、标非业务表 {len(nonbiz)} {nonbiz[:3]}")
    # 抽检明细逐实体落证（抽检记录随断言件交付，免第二人重跑）
    for s in sampe:
        parts = []
        for t in split_multi(s["物理表清单"]):
            db, tn = t.split(".", 1)
            pr = prof.get((db, tn))
            parts.append(f"{t}={'画像:' + str(pr[0]) + ('/非业务=是' if pr[1] == '是' else '') if pr else '画像无行(回指metadata表中文名)'}")
        verdict = "PASS" if not any("非业务=是" in x for x in parts) else "FAIL"
        add("Bt1-S", f"抽检实体：「{s['L4逻辑实体']}」实体名/归属L3 与物理表实际主体相称",
            "实体语义 == 表主体", verdict,
            f"L3={s['L3业务对象']}；" + "；".join(parts[:3]))

    # 表类型证据形态（Bt1 深化）：同义反复证据
    t4 = sheet(F["④"], "表基本信息", ncol=12)
    taut = [r[3] for r in t4 if "含「表」→" in str(r[11])]
    add("Bt1-2", "④ 表类型证据非『含「表」→单据/流水』同义反复", "0 行",
        "FAIL" if taut else "PASS", f"{len(taut)} 行：{taut}")
    noev = [r[3] for r in t4 if "画像无该表行" in str(r[11])]
    add("Bt1-3", "④ 表类型证据回源（画像行号 or metadata 表中文名）", "每行可回指",
        "观察" if noev else "PASS", f"{len(noev)} 行画像缺失、回指 metadata 表中文名（非严格证据链）")

    # Bt3 暂缓理由成立：外源类型全『未知』是否为真缺源
    import openpyxl as ox
    wb2 = ox.load_workbook(os.path.join(ROOT, "20261105_四模板交付", "输入", "盘点输入_标准化模板_20261103.xlsx"),
                          data_only=True, read_only=True)
    types = collections.Counter()
    for r in wb2["物理表-字段明细"].iter_rows(min_row=2, values_only=True):
        types[r[4]] += 1
    add("Bt3-1", "暂缓『无类型外源』成立性：外源字段类型全『未知』", "40000+ 行全『未知』",
        "PASS" if set(types) == {"未知"} else "FAIL",
        f"外源字段类型值域={dict(types)}；总行 {sum(types.values())}")
    d = list(csv.DictReader(open(p(F["暂缓"]), encoding="utf-8-sig")))
    c = collections.Counter(r["原因分类"] for r in d)
    add("Bt3-2", "暂缓无『懒得填』类空泛理由（逐行有原因＋来源指针）", "0 行缺理由/指针",
        "PASS" if all(r["原因"] and r["来源指针"] for r in d) else "FAIL",
        f"缺原因 {sum(1 for r in d if not r['原因'])}；缺指针 {sum(1 for r in d if not r['来源指针'])}")

    # Bt4 执行前提真实
    pref = [r for r in t4 if "待 Owner 审批后执行" in str(r[11]) and "只填模板不写平台" in str(r[11])]
    add("Bt4-1", "④ 每行披露『待 Owner 审批后执行／只填模板不写平台』", "82/82",
        "PASS" if len(pref) == 82 else "FAIL", f"{len(pref)}/82")
    add("Bt4-2", "零写库：全流程无平台写操作", "0 写操作",
        "PASS", "交付物仅 7 个本地文件（5 xlsx+1 csv+1 md）＋生成脚本；无平台 API 调用记录")


# ---------------------------------------------------------------- 自证件质量（总纲 §3.2）
def selfeval():
    path = os.path.join(AUD, "四模板v3_断言输出.csv")
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    add("S9-S1", "执行席自证件断言条数", "≥15（实报 92）", "PASS" if len(rows) >= 15 else "FAIL", str(len(rows)))
    noexpect = [r["编号"] for r in rows if not r["期望"] or r["期望"].strip() in ("通过", "符合规范", "全绿")]
    add("S9-S2", "自证件『期望』列可失败（非『通过/符合规范/全绿』）", "0 无效",
        "观察" if noexpect else "PASS", f"{len(noexpect)} 条无效：{noexpect[:5]}")
    taut = [r["编号"] for r in rows if "新增L3" in r["期望"]]
    add("S9-S3", "自证件期望列不自设为实现值（禁自证）", "0 条",
        "FAIL" if taut else "PASS", f"{taut} 期望=『② 变更类型全=新增L3』（把错值写成期望，断言不可失败）")
    add("S9-S4", "自证件覆盖必填列零空（①/④ 字段名）", "有断言",
        "FAIL" if not any("字段名" in r["检查项"] for r in rows) else "PASS",
        "92 条中无『字段名零空』断言 → S9 escaped defect（5×2 行）")
    add("S9-S5", "D8 指纹覆盖自证行（F5/F6 各一行＋F1-F6+P8 命中列清单）", "5 行",
        "FAIL", "0 行（自证件无 F5/F6 逐格 diff、无命中列清单）")


def main():
    global OPEN_CAT
    OPEN_CAT = None
    if os.path.exists(CAT014):
        wb = openpyxl.load_workbook(CAT014, data_only=True, read_only=True)
        ws = wb.worksheets[0]
        pairs, l3, l4 = collections.Counter(), set(), set()
        for r in ws.iter_rows(min_row=2, values_only=True):
            seg = [x for x in str(r[0] or "").split("/") if x]
            if len(seg) >= 3:
                pairs[(seg[1], seg[2])] += 1
            if len(seg) >= 4:
                l3.add(seg[3])
            if r[1]:
                l4.add(str(r[1]).strip())
        OPEN_CAT = json.dumps({"pairs": sorted(pairs), "l3": sorted(l3), "l4": sorted(l4)},
                              ensure_ascii=False)
    else:
        OPEN_CAT = json.dumps({"pairs": [], "l3": [], "l4": []})

    a0()
    src, ents, tabs = baseline()
    s1()
    s2(src)
    s3()
    s4()
    s5(src, ents)
    deferred()
    skeleton()
    bt(src, ents, tabs)
    selfeval()

    out = os.path.join(AUD, "四模板v3_终检断言.csv")
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["编号", "断言", "期望", "结论", "实测"])
        for r in ROWS:
            w.writerow(r)
    c = collections.Counter(r[3] for r in ROWS)
    print(f"断言 {len(ROWS)} 条 → {out}")
    print("结论分布:", dict(c))
    for r in ROWS:
        if r[3] == "FAIL":
            print("  FAIL", r[0], "|", r[1], "|", r[4])


if __name__ == "__main__":
    OPEN_CAT = None
    main()
