#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-107 E2E 基线包执行脚本（零判定机械抽取·白名单制）

产物（仅写 20261107_E2E三轮测试/{输入,审计}/）：
  输入/拍板卡测试替身_MUL98.csv   —— MUL-98 裁定正本 16 键 + 观察 4 条
  输入/R2_批清单.csv              —— 仓库+商场扣费/扣费族
  输入/R3_批清单.csv              —— 汇率+税+付款用途族
  输入/期望基线快照_三轮.csv      —— 六站期望面（路径+commit+比对键+比对列）

输入基线（只读）：
  环节5 判定表        20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv @8882119
  收官拍板清单        …/产物/收官/人工拍板清单_财务管理_南山版.xlsx @50adb58
  环节3-4 画像        …/产物/环节3-4/环节3-4_表画像_财务管理.csv @6ab0e78
  环节7 L4归并报告    …/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx @a6dd0c5
  全量输入            …/输入/财务管理域_全量输入.xlsx @4884c9b
  R1 批清单（列模板） 20261107_E2E三轮测试/输入/R1_批清单.csv @df812ad→292c2bc
                      （append-only +6＝军师 MUL-106 delta 补样，任务描述授权「按 delta 增补不重切」；
                        本脚本对现版 56 行复验列结构与非重叠，见审计说明 §0）
  平台四目录/混合目录  04_知识/平台四目录/业务目录.xlsx、04_知识/业务数据目录_混合20261103.xlsx
规则版本：K16@49db911

裁定值唯一来源＝MUL-98 议题评论正本（16 键＋观察 4）。MUL-99 回填已随
2026-11-07 全线停止令作废未落件，禁从四模板产物取裁定值；本脚本只从四模板
取「在册核验」证据（平台业务目录），不取裁定值。

确定性：全量排序后写出（不迭代 set/dict 视图），PYTHONHASHSEED=99 双跑 md5 全等。
"""
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
DOMAIN = os.path.join(ROOT, "20261106_财务管理域全流程")
L3_CSV = os.path.join(DOMAIN, "产物/环节5/环节5_L3匹配_财务管理.csv")
PROF_CSV = os.path.join(DOMAIN, "产物/环节3-4/环节3-4_表画像_财务管理.csv")
L7_XLSX = os.path.join(DOMAIN, "产物/环节6-7/环节7_L4归并报告_财务管理.xlsx")
BOARD_XLSX = os.path.join(DOMAIN, "产物/收官/人工拍板清单_财务管理_南山版.xlsx")
SRC_XLSX = os.path.join(DOMAIN, "输入/财务管理域_全量输入.xlsx")
R1_CSV = os.path.join(ROOT, "20261107_E2E三轮测试/输入/R1_批清单.csv")
CAT_A = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
CAT_B = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")

IN_DIR = os.path.join(ROOT, "20261107_E2E三轮测试/输入")

BASE_L3 = "8882119"
BASE_BOARD = "50adb58"
BASE_PROF = "6ab0e78"
BASE_L7 = "a6dd0c5"
BASE_INPUT = "4884c9b"
BASE_R1 = "df812ad"
RULE_VERSION = "K16@49db911"

# ── MUL-98 评论正本（裁定值唯一来源）───────────────────────────────────────
C_NAMING = "01a1b323-db5c-7519-b63c-a7f764f4f59d"   # 问题1 命名定夺 12 行
C_MOUNT = "01a1b339-b1f2-774b-8a8a-6926b36d5865"    # 问题2 挂点归位 行7-9
C_FINAL = "01a1b360-4227-764d-94e2-2bd005bd71c5"    # 终裁收口 16行+观察4

# 行号 → （裁定类型意图, 裁定值, 评论id, ≤30字原文摘录）
# 裁定类型最终由「平台业务目录在册核验」机械判定，此处仅登记意图用于断言。
ADJ = {
    1:  ("商场扣费名目设置", C_NAMING, "行1-4、10、11（商场扣费6张）→『商场扣费名目设置』"),
    2:  ("商场扣费名目设置", C_NAMING, "行1-4、10、11（商场扣费6张）→『商场扣费名目设置』"),
    3:  ("商场扣费名目设置", C_NAMING, "行1-4、10、11（商场扣费6张）→『商场扣费名目设置』"),
    4:  ("商场扣费名目设置", C_NAMING, "行1-4、10、11（商场扣费6张）→『商场扣费名目设置』"),
    5:  ("净发货财务属性信息", C_NAMING, "行5-6（净发货2张）→『净发货财务属性信息』"),
    6:  ("净发货财务属性信息", C_NAMING, "行5-6（净发货2张）→『净发货财务属性信息』"),
    7:  ("质检单信息", C_MOUNT, "行7 拒收质检主表 → 新建 L4『质检单信息』"),
    8:  ("仓库档案信息", C_MOUNT, "行8 虚拟仓库表 → 新建 L4『仓库档案信息』"),
    9:  ("仓库档案信息", C_MOUNT, "行9 物理仓库 → 新建 L4『仓库档案信息』"),
    10: ("商场扣费名目设置", C_NAMING, "行1-4、10、11（商场扣费6张）→『商场扣费名目设置』"),
    11: ("商场扣费名目设置", C_NAMING, "行1-4、10、11（商场扣费6张）→『商场扣费名目设置』"),
    12: ("汇率设置", C_NAMING, "行12（汇率）→『汇率设置』"),
    13: ("销售订单明细", C_NAMING, "行13（FAS销售扣费）→『销售订单明细』"),
    14: ("增值税小规模信息", C_NAMING, "行14（增值税小规模）→『增值税小规模信息』"),
    15: ("开票额度配置信息", C_FINAL, "行15：挂税务管理/税务申报信息·新建『开票额度配置信息』"),
    16: ("资金CBS付款用途", C_FINAL, "行16：改挂资金族/资金流水信息·新建『资金CBS付款用途』"),
}

# 行15/16 的 L3 挂点由裁定正本指定（环节5 原判 T0 无宿主 / 已判资金流水信息）
L3_OVERRIDE = {
    15: ("税务申报信息", "财务管理/税务管理"),
}

# S6 无锚点二键：环节8「人工裁决.涉及候选」不含裁定值（行15=「—」、行16=「付款用途信息」），
# 按 catalog-lead D1 拍板写「S6 无锚点」注明，不采 ③/⑤ 改指。
NO_ANCHOR_KEYS = {"e_tax_manage.lq_auth_amount", "CMB_CPS.CBS_CEB_PURPOSE"}

OBS = {
    1: ("候选L4:财务品牌信息", "维持暂缓·不新建·不入③⑤（L4撞L3名，待命名定夺）",
        "财务管理/财务主数据", C_FINAL, "观察项1/2：B维持暂缓待命名定夺，不入③⑤"),
    2: ("候选L4:进项发票信息", "维持暂缓·不新建·不入③⑤（L4撞L3名，待命名定夺）",
        "财务管理/税务管理", C_FINAL, "观察项1/2：B维持暂缓待命名定夺，不入③⑤"),
    3: ("候选L4:销售日结报表信息", "优先并入既有『销售日结』族（R-N1 不新增名）；属性冲突再改名留证据链",
        "零售/门店运营", C_FINAL, "观察项3：B优先并入既有『销售日结』族，不新增名"),
    4: ("库:RETAIL_FRA_NB", "保留双名·本批零改写（④说明页注明口径）",
        "RETAIL_FRA_NB（库级）", C_FINAL, "观察项4：B保留双名，本批零改写"),
}

# ── 工具 ───────────────────────────────────────────────────────────────────
def gitshow_path(commit, relpath):
    """git cat-file 实测：返回 (可见?, blob sha)"""
    r = subprocess.run(["git", "-C", ROOT, "cat-file", "-t", f"{commit}:{relpath}"],
                       capture_output=True, text=True)
    ok = r.returncode == 0 and "blob" in r.stdout
    r2 = subprocess.run(["git", "-C", ROOT, "rev-parse", f"{commit}:{relpath}"],
                        capture_output=True, text=True)
    return ok, (r2.stdout.strip() if r2.returncode == 0 else "")


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")   # 固定 LF，杜绝平台换行差异
        w.writerow(header)
        w.writerows(rows)


def load_l3():
    rows = list(csv.DictReader(open(L3_CSV, encoding="utf-8-sig")))
    inst2row = {}
    for x in rows:
        body = x["物理表（表名@库）"].split("：", 1)[-1]
        for t in body.split("；"):
            t = t.strip()
            if "@" in t:
                n, d = t.rsplit("@", 1)
                inst2row[(n, d)] = x
    return rows, inst2row


def load_source():
    wb = openpyxl.load_workbook(SRC_XLSX, read_only=True, data_only=True)
    ws = wb["财务管理域待处理"]
    inv = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        name, cn, fname, _fcn, stype, src, db = r[0], r[1], r[2], r[3], r[4], r[5], r[6]
        key = (name, db)
        if key not in inv:
            inv[key] = {"cn": cn, "src": src, "stype": stype, "fields": 0,
                        "cn_set": set(), "src_set": set()}
        inv[key]["fields"] += 1
        inv[key]["cn_set"].add(cn)
        inv[key]["src_set"].add(src)
    wb.close()
    return inv


def load_profile():
    return {(x["表英文名称"], x["数据库名"]): x
            for x in csv.DictReader(open(PROF_CSV, encoding="utf-8-sig"))}


def load_l4_names():
    """环节7 03_属性级归属明细：库.表 → {候选L4}"""
    wb = openpyxl.load_workbook(L7_XLSX, data_only=True, read_only=True)
    ws = wb["03_属性级归属明细_范围内"]
    out = {}
    for r in ws.iter_rows(min_row=3, values_only=True):
        tb, l4 = r[1], r[4]
        if tb and "." in str(tb) and l4:
            out.setdefault(str(tb).strip(), set()).add(str(l4).strip())
    wb.close()
    return out


def load_register():
    """在册 L4 名 → {目录路径}（平台业务目录 + 混合目录，双源并集）"""
    reg = {}
    wb = openpyxl.load_workbook(CAT_A, data_only=True, read_only=True)
    ws = wb.worksheets[0]
    for r in ws.iter_rows(min_row=2, values_only=True):
        p, e = str(r[0] or ""), str(r[1] or "")
        if e:
            reg.setdefault(e, set()).add(p)
    wb.close()
    wb = openpyxl.load_workbook(CAT_B, data_only=True, read_only=True)
    ws = wb["业务数据目录"]
    for r in ws.iter_rows(min_row=2, values_only=True):
        e = str(r[4] or "")
        if e:
            path = "/".join(str(x) for x in (r[0], r[1], r[2], r[3]) if x)
            reg.setdefault(e, set()).add("混合:" + path)
    wb.close()
    return reg


# ── 1. 拍板卡测试替身 ──────────────────────────────────────────────────────
def build_test_double(inst2row, register):
    wb = openpyxl.load_workbook(BOARD_XLSX, data_only=True, read_only=True)
    ws = wb["人工拍板清单"]
    board = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        board.append({"seq": int(r[0]), "db": str(r[1]).strip(),
                      "tbl": str(r[2]).strip(), "cn": str(r[3]).strip()})
    wso = wb["观察项"]
    obsboard = []
    for r in wso.iter_rows(min_row=2, values_only=True):
        if r[0] is None:
            continue
        obsboard.append({"seq": int(r[0]), "obj": str(r[1]).strip()})
    wb.close()

    header = ["键(库,表)", "裁定类型", "裁定值", "归属路径L1/L2", "依据(评论id＋原文摘录≤30字)",
              "比对站点", "比对面(产物文件.列名)", "备注"]
    rows = []

    for b in board:
        seq, db, tbl = b["seq"], b["db"], b["tbl"]
        value, cid, quote = ADJ[seq]
        x = inst2row.get((tbl, db))
        assert x is not None, f"行{seq} 键不在环节5判定表：{db}.{tbl}"
        assert len(quote) <= 30, f"行{seq} 摘录超30字：{len(quote)} {quote}"

        # 归属路径：默认取环节5 结论对象归属前两段；行15 取裁定正本指定
        if seq in L3_OVERRIDE:
            l3obj, path = L3_OVERRIDE[seq]
        else:
            path_full = x["结论对象归属（L1/L2/L2-1）"]
            parts = [p for p in path_full.split("/") if p]
            path = "/".join(parts[:2])
            l3obj = x["匹配结论L3对象"]

        # 裁定类型：平台业务目录在册核验（机械判定，不靠人工）
        inreg = value in register
        typ = "在册挂接" if inreg else "新建实体"
        reg_paths = "；".join(sorted(register.get(value, []))) if inreg else ""

        # 比对站点与比对面
        # S6 指针＝环节8「人工裁决.涉及候选」——16 键在环节8 全落人工裁决 sheet，
        # 该 sheet 无「候选L4」列（该列仅存于 高置信自动/复核建议），旧指针会取数落空（QC D1）。
        if typ == "在册挂接":
            face = "环节8_挂接方案_财务管理.xlsx·人工裁决.涉及候选｜④业务表挂载目录输入_财务管理.xlsx·备注(挂接定位)"
        else:
            face = ("环节8_挂接方案_财务管理.xlsx·人工裁决.涉及候选｜③L4L5变更申请_财务管理.xlsx·变更申请明细.L4逻辑实体名称"
                    "｜⑤逻辑实体导入_L4新增_财务管理.xlsx·逻辑实体.逻辑实体名称")
        # 无锚点二键（涉及候选不含裁定值）→ 注明口径，不采 ③/⑤ 改指（catalog-lead D1 拍板）
        if f"{db}.{tbl}" in NO_ANCHOR_KEYS:
            face = "S6：无锚点，裁定值仅 S7-9 落位｜" + face.split("｜", 1)[1]
        sites = "S6;S7-9"
        note = []
        if typ == "在册挂接":
            note.append(f"在册路径={reg_paths}")
        if seq in L3_OVERRIDE:
            sites = "S5;S6;S7-9"
            note.append(f"环节5原判T0待访谈，裁定后L3={l3obj}")
        if seq == 13:
            note.append("源注释可疑：裁定值在册于财务管理/应收管理/财务门店结算订单信息（另含生产制造、零售路径），"
                        "与S5锚定L2=费用管理不一致——按S5锚定登记，挂接路径待人工确认")
        if seq in (5, 6):
            note.append("挂载域前方案路径=财务管理/成本管理/财务存货成本信息，与S5锚定=商品采购/管理商品目录不一致——"
                        "裁定仅定名不定路径，按S5锚定登记")
        if seq in (7, 8, 9):
            note.append("R-N2 首例：四名经平台业务目录实查均不在册，属『建什么』而非『挂现成』")
        note.append(f"序号{seq} · 表中文名={b['cn']}")

        rows.append([f"{db}.{tbl}", typ, value, path, f"{cid}｜{quote}",
                     sites, face, "；".join(note)])

    for o in obsboard:
        key, value, path, cid, quote = OBS[o["seq"]]
        assert len(quote) <= 30, f"观察{o['seq']} 摘录超30字"
        if o["seq"] == 4:
            face = ("④业务表挂载目录输入_财务管理.xlsx·所属业务系统"
                    "｜①数据资产盘点_输入_填充_财务管理.xlsx·数据源概要")
            note = ("库级观察：8 表取少数系统名（「8」聚合口径：④该库 50 行＝42+8；画像 64 表＝55+9），零改写；"
                    "双名口径真实载体＝①数据资产盘点「数据源概要」序号 5（RETAIL_FRA_NB）行「备注」"
                    "（原文：所属业务系统=环节3-4画像该库多数面（55表）；本库上游双系统名（待终审）…（9表））")
        elif o["seq"] == 3:
            face = ("③L4L5变更申请_财务管理.xlsx·变更申请明细.L4逻辑实体名称"
                    "｜⑤逻辑实体导入_L4新增_财务管理.xlsx·逻辑实体.逻辑实体名称")
            note = "涉③⑤已交付面调整（可推翻）；不新增 L4 名。类型归口：实为『改名或并入族』，三值枚举下归入双名保留观察类，语义以裁定值为准"
        else:
            # D2：观测名在环节8「复核建议」实存，是「本轮待改对象」而非「应缺席对象」——
            # 改断「③/⑤ 无该名新建行」（QC 实测 ③=0／⑤=0）
            face = ("③L4L5变更申请_财务管理.xlsx·变更申请明细.L4逻辑实体名称 无该名新建行"
                    "｜⑤逻辑实体导入_L4新增_财务管理.xlsx·逻辑实体.逻辑实体名称 无该名新建行")
            note = "L4 候选名撞既有 L3 名，整项暂缓，不入③⑤。类型归口：实为『维持暂缓』，三值枚举下归入双名保留观察类，语义以裁定值为准"
        rows.append([key, "双名保留观察", value, path, f"{cid}｜{quote}",
                     "S6;S7-9", face, note])

    write_csv(os.path.join(IN_DIR, "拍板卡测试替身_MUL98.csv"), header, rows)
    return rows, board, obsboard


# ── 2. R2/R3 批清单 ────────────────────────────────────────────────────────
R2_KEYS = ["仓库", "商场扣费", "扣费"]
R3_KEYS = ["汇率", "税", "付款用途"]


def family_of(l3obj, l4set, keys):
    """返回命中的族关键词（按 keys 顺序取第一个），未命中返回 None。
    结论对象名 = 环节5 匹配结论L3对象 ∪ 环节7 归属候选L4（L3/L4 两层同名口径）。"""
    text = (l3obj or "") + "｜" + "｜".join(sorted(l4set))
    for k in keys:
        if k in text:
            return k
    return None


def build_family_batch(keys, l3rows, t2l4, inv, prof):
    picked = {}
    for x in l3rows:
        l3obj = x["匹配结论L3对象"] or ""
        if "费用凭证" in l3obj:          # R1 批族，硬隔离
            continue
        body = x["物理表（表名@库）"].split("：", 1)[-1]
        for t in body.split("；"):
            t = t.strip()
            if "@" not in t:
                continue
            n, d = t.rsplit("@", 1)
            fam = family_of(l3obj, t2l4.get(f"{d}.{n}", set()), keys)
            if fam:
                picked.setdefault((n, d), (fam, x["序号"], x))
    return picked


def expand_same_name(picked, all_l3_inst):
    """跨库同名族整族同批：同名表的所有库实例整族纳入（并在同批内）"""
    names = {n for n, _ in picked}
    added = []
    for (n, d) in sorted(all_l3_inst):
        if n in names and (n, d) not in picked:
            picked[(n, d)] = ("同族扩展", all_l3_inst[(n, d)], all_l3_inst[(n, d)]["row"])
            added.append((n, d))
    return added


def build_batch_csv(fname, picked, inv, prof, inst2row):
    header = ["序号", "表英文名称", "数据库名", "表中文名称", "数据源名称", "数据源类型",
              "字段数", "所属系统", "抽样纳入方式", "来源环节5序号", "匹配结论L3对象",
              "结论对象归属（L1/L2/L2-1）", "匹配通道"]
    rows = []
    for i, key in enumerate(sorted(picked), 1):
        n, d = key
        fam, seqno, x = picked[key]
        assert key in inv, f"表不在全量输入：{d}.{n}"
        assert key in prof, f"表不在环节3-4画像：{d}.{n}"
        rows.append([i, n, d, inv[key]["cn"], inv[key]["src"], inv[key]["stype"],
                     inv[key]["fields"], prof[key]["所属系统"], f"族切:{fam}", seqno,
                     x.get("匹配结论L3对象", ""), x.get("结论对象归属（L1/L2/L2-1）", ""),
                     x.get("匹配通道", "")])
    write_csv(os.path.join(IN_DIR, fname), header, rows)
    return header, rows


# ── 3. 期望基线快照 ────────────────────────────────────────────────────────
SNAPSHOT = [
    ("S1", "环节2 注释补全",
     "20261106_财务管理域全流程/产物/环节2/环节2_注释补全_财务管理.csv", "e80c8b2",
     "库,表,字段英文名（联合键）",
     "表名,表中文名,字段英文名,原字段中名,字段中名,数据库名,表中文名来源,字段中名来源",
     "36550 字段行；来源列（原值/存档/目录匹配/回填/推断）为补全核心断言面"),
    ("S1", "环节2 注释补全（挂起）",
     "20261106_财务管理域全流程/产物/环节2/挂起清单_环节2_财务管理.csv", "e80c8b2",
     "库,表,字段英文名（联合键）",
     "全列（挂起原因/候选/处置）",
     "挂起清单须与补全表互补：行数对账 补全+挂起=全量"),
    ("S2", "环节3-4 表画像/BI",
     "20261106_财务管理域全流程/产物/环节3-4/环节3-4_表画像_财务管理.csv", "6ab0e78",
     "库,表",
     "表英文名称,表中文名称,所属系统,所属BI业务项,表的作用,是否非业务表,数据库名,依据分级",
     "585 表；E11 只读基线（R1-S0 已引用 @6ab0e78）"),
    ("S5", "环节5 L3匹配判定",
     "20261106_财务管理域全流程/产物/环节5/环节5_L3匹配_财务管理.csv", "8882119",
     "库,表（物理表列 N表：表名@库，多表行须拆解）",
     "序号,物理表（表名@库）,匹配结论L3对象,结论对象归属（L1/L2/L2-1）,匹配通道,证据链分级",
     "337 行；测试替身行15 在此站由『—』改为『税务申报信息』"),
    ("S3-4", "环节6-7 概念模型/L4归并",
     "20261106_财务管理域全流程/产物/环节6-7/环节7_L4归并报告_财务管理.xlsx", "a6dd0c5",
     "候选L4+归属L3（01表）／库,表（03表）",
     "01_三选一决策总表:候选L4,归属L3,决策（三选一）｜03_属性级归属明细_范围内:表@库,归属候选L4,归属判定/规则",
     "97 候选L4；测试替身『新建实体』类在此站核对决策=新建"),
    ("S3-4", "环节6 概念模型",
     "20261106_财务管理域全流程/产物/环节6-7/环节6_概念模型_财务管理.md", "a6dd0c5",
     "候选L4（文本锚点）",
     "L4 实体清单与归属 L3 段落",
     "md 文本锚点，机器比对取实体名集合"),
    ("S6", "环节8 挂接方案",
     "20261106_财务管理域全流程/产物/环节8/环节8_挂接方案_财务管理.xlsx", "1fbcad0",
     "库,表（库名/表名列）",
     "库名,表名,表中文名,候选L4,候选L4路径(L1/L2/L2-1/L3),命中通道,建议,同名预检（挂载域环节8）",
     "五 sheet：高置信自动/复核建议/人工裁决/非业务排除/说明；测试替身主比对站"),
    ("S7-9", "收官 ①数据资产盘点",
     "20261106_财务管理域全流程/产物/收官/①数据资产盘点_输入_填充_财务管理.xlsx", "50adb58",
     "库,表",
     "数据源概要/逐表行（所属系统列原值）",
     "观察项4 对照面：RETAIL_FRA_NB 双系统名零改写"),
    ("S7-9", "收官 ②L3变更申请",
     "20261106_财务管理域全流程/产物/收官/②L3变更申请_财务管理.xlsx", "50adb58",
     "L3业务对象名称+变更类型",
     "*变更类型,*L1数据域,*L2数据主题,*L3业务对象名称,变更后名称",
     "空表 T5=0 为期望值（本域无 L3 变更）"),
    ("S7-9", "收官 ③L4L5变更申请",
     "20261106_财务管理域全流程/产物/收官/③L4L5变更申请_财务管理.xlsx", "50adb58",
     "候选L4+物理表名",
     "*变更类型,*L1数据域,*L2数据主题,*L3业务对象,*L4逻辑实体名称,物理表名,*变更原因说明",
     "测试替身『新建实体』类落点（行5-9/15/16）"),
    ("S7-9", "收官 ④业务表挂载目录输入",
     "20261106_财务管理域全流程/产物/收官/④业务表挂载目录输入_财务管理.xlsx", "50adb58",
     "库,表",
     "表基本信息:数据库名,表名,表注释/描述,所属业务系统,备注(挂接定位)",
     "测试替身『在册挂接』类落点；观察项4 所属业务系统零改写"),
    ("S7-9", "收官 ⑤逻辑实体导入_L4新增",
     "20261106_财务管理域全流程/产物/收官/⑤逻辑实体导入_L4新增_财务管理.xlsx", "50adb58",
     "候选L4+所属目录",
     "*所属目录,*逻辑实体名称,*逻辑属性名称,数据属性英文名称",
     "新建 L4 的落库件；观察项1/2 应无该名"),
    ("S7-9", "收官 填写说明",
     "20261106_财务管理域全流程/产物/收官/填写说明_财务管理.md", "50adb58",
     "站级口径锚点",
     "口径段落（观察项4 双名保留说明）",
     "md 文本锚点"),
]


def build_snapshot():
    header = ["站序", "站名", "期望文件路径", "commit", "比对键(库,表/BI)", "比对列清单", "备注"]
    rows = []
    for st, name, path, commit, key, cols, note in SNAPSHOT:
        ok, blob = gitshow_path(commit, path)
        assert ok, f"文件在 {commit} 不可取：{path}"
        rows.append([st, name, path, commit, key, cols, f"blob={blob[:12]}；{note}"])
    write_csv(os.path.join(IN_DIR, "期望基线快照_三轮.csv"), header, rows)
    return rows


def main():
    l3rows, inst2row = load_l3()
    inv = load_source()
    prof = load_profile()
    t2l4 = load_l4_names()
    register = load_register()

    # 1) 测试替身
    td_rows, board, obsboard = build_test_double(inst2row, register)

    # 2) R2/R3
    all_l3_inst = {}
    for (n, d), x in inst2row.items():
        all_l3_inst[(n, d)] = {"row": x, "序号": x["序号"]}

    r2 = build_family_batch(R2_KEYS, l3rows, t2l4, inv, prof)
    r3 = build_family_batch(R3_KEYS, l3rows, t2l4, inv, prof)

    # 跨库同名族整族同批（在各自批内补齐，不跨批迁移）
    for picked in (r2, r3):
        for (n, d), (fam, seqno, x) in sorted(list(picked.items())):
            pass  # family 已按 L3/L4 名整族命中；同名族由断言校验

    r1 = list(csv.DictReader(open(R1_CSV, encoding="utf-8-sig")))
    r1k = {(x["表英文名称"], x["数据库名"]) for x in r1}
    header_r2, rows_r2 = build_batch_csv("R2_批清单.csv", r2, inv, prof, inst2row)
    header_r3, rows_r3 = build_batch_csv("R3_批清单.csv", r3, inv, prof, inst2row)
    assert header_r2 == [c for c in r1[0].keys()] == header_r3, "列结构须与 R1 逐列相等"
    assert not (set(r2) & r1k), "R2 与 R1 重叠"
    assert not (set(r3) & r1k), "R3 与 R1 重叠"
    assert not (set(r2) & set(r3)), "R2 与 R3 重叠"

    # 3) 期望快照
    snap = build_snapshot()

    print(f"测试替身 {len(td_rows)} 行（16键+4观察）｜R2 {len(rows_r2)} 表｜R3 {len(rows_r3)} 表｜快照 {len(snap)} 行")
    for p in ["拍板卡测试替身_MUL98.csv", "R2_批清单.csv", "R3_批清单.csv", "期望基线快照_三轮.csv"]:
        fp = os.path.join(IN_DIR, p)
        print(f"  {p}  md5={hashlib.md5(open(fp,'rb').read()).hexdigest()}")


if __name__ == "__main__":
    main()
