#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-217 S9 终检独立复算（qc-auditor，2026-11-10）

定位：对 template-formatter 交付 commit 2ae2f70 的两模板做**独立复算**，
      不采信 审计/S8_自证件.csv 的「43 条全 PASS」自评。

跑法（WORKDIR=仓库根）：
  python3 03_审计/qc_MUL-217_S9复算.py

产出：
  03_审计/qc_MUL-217_S9复算_输出.csv  逐项断言（编号/断言/期望/实测/结论/证据）
  stdout 同步打印

断言集（本席自定，与 S8 自证件不共用分母）：
  Q1  L4(L4,表) 唯一性 / 冗余重复行      ← R-A28 无库列导入件按(表名,字段名)去重
  Q2  L5(表,字段) 唯一性 / 冗余重复行     ← R-A28
  Q3  L5 逐行回指 S5 行号（表/字段/L4/L3 四元一致）
  Q4  L4 物理表名纯值 & 一表一行
  Q5  序号形态（每卷 1..N vs 跨卷连续）   ← S9 闸门 B4
  Q6  新建 L4 名 vs 在册 3,040 实体（精确/近名）
  Q7  名称列异常值扫描（重复串/空白/换行）
  Q8  L5 中文名 vs S5 字段中名（逐字/剥注）
  Q9  跨库字段集与中文名一致性（去重是否零信息损失）
  Q10 L3 件硬门（枚举/定义字数/下架列空/在册性）
  Q11 暂缓清单闭合（EXCLUDE 实例 + 转人工）
  Q12 三卷行数 / 容量
  Q13 重复搜索：赠品管控 vs 在册渠道商品范围 jac（S5 自称 0.647<0.60）

证据来源一律「文件路径 + 行号」，无一处转述上游结论。
"""
from __future__ import annotations

import collections
import csv
import hashlib
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
import os
BATCH = Path(os.environ.get("QC_BASE") or (ROOT / "20261109_第2.1批_零售ISP挂载"))
# QC_BASE 指向「交付 commit 的 blob 落地副本」时，锚定的是交付件而非漂移后的工作树
OUT = Path(os.environ.get("QC_OUT") or (ROOT / "20261109_第2.1批_零售ISP挂载" / "审计" / "qc_MUL-217_S9复算_输出.csv"))
COMMIT = "2ae2f70"

HDR_L4L5 = ["*序号", "*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象",
            "L4逻辑实体名称", "被合并L4名称", "物理表名", "L5逻辑属性名称",
            "L5英文名/字段名", "替代L4名称", "*变更原因说明"]

rows_out: list[dict] = []


def add(code, name, expect, actual, verdict, evidence):
    rows_out.append({"编号": code, "断言": name, "期望": expect,
                     "实测": actual, "结论": verdict, "证据": evidence})


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def load_delivery():
    out = []
    for i in (1, 2, 3):
        p = BATCH / "产物" / f"L4L5变更申请_第2.1批_卷{i}.xlsx"
        ws = openpyxl.load_workbook(p)["变更申请明细"]
        hdr = [c.value for c in ws[1]]
        for r in ws.iter_rows(min_row=2, values_only=True):
            if any(v is not None for v in r):
                d = dict(zip(hdr, r))
                d["_vol"] = i
                d["_file"] = p.name
                out.append(d)
    return out


def main():
    deliv = load_delivery()
    l4 = [r for r in deliv if r["*变更类型"] == "L4新增"]
    l5 = [r for r in deliv if r["*变更类型"] == "L5新增"]

    # ---------- 开检断言 A0：md5 与交付评论逐件比对 ----------
    claimed = {
        "L3变更申请_第2.1批.xlsx": "e1de69302e9bad049e6a44bfbf1b3415",
        "L4L5变更申请_第2.1批_卷1.xlsx": "ed9b916c0f1aa5b3030d385ecbf34287",
        "L4L5变更申请_第2.1批_卷2.xlsx": "fedfb774015e315bbcf1af33df9455f7",
        "L4L5变更申请_第2.1批_卷3.xlsx": "870ff9b346f1d4f546888451d926215a",
        "暂缓清单_S8.csv": "471dae2a9412ec4c3fbd9467950791c8",
        "S8_填写说明.md": "0183d5a9912341048e6a83a840e80374",
    }
    bad = [(n, claimed[n], md5(BATCH / "产物" / n))
           for n in claimed if md5(BATCH / "产物" / n) != claimed[n]]
    add("A0", "交付件磁盘 md5 == 交付评论声明", "6/6 相同",
        f"{6 - len(bad)}/6 相同" + ("" if not bad else f"；不符 {bad}"),
        "PASS" if not bad else "FAIL", "md5sum 产物/*；声明值取自触发评论表格")

    # ---------- Q1 L4 唯一性 ----------
    key_l4 = [(r["L4逻辑实体名称"], r["物理表名"]) for r in l4]
    dup_l4 = collections.Counter(key_l4)
    redundant = sum(v - 1 for v in dup_l4.values() if v > 1)
    body = [c for c in HDR_L4L5 if c != "*序号"]
    full_dup = sum(v - 1 for v in collections.Counter(
        tuple(r[c] for c in body) for r in l4).values() if v > 1)
    add("Q1", "L4新增行应一表一行（无库列导入件）",
        "L4行 == 唯一(L4,物理表名) 数；冗余行=0",
        f"L4行 {len(l4)}；唯一(L4,表) {len(set(key_l4))}；唯一表名 "
        f"{len(set(r['物理表名'] for r in l4))}；冗余 {redundant}；完全同值冗余 {full_dup}",
        "FAIL" if redundant else "PASS",
        f"{BATCH}/产物/L4L5变更申请_第2.1批_卷*.xlsx 序{','.join(str(k) for k, v in dup_l4.items() if v > 1)[:0]}"
        f"dup 表={sorted({k[1] for k, v in dup_l4.items() if v > 1})}")

    # ---------- Q2 L5 唯一性（需回源取表名，模板无表名列）----------
    s5 = list(csv.DictReader(open(BATCH / "产物" / "S5_属性级归属明细.csv", encoding="utf-8-sig")))
    pat = re.compile(r"S5_属性级归属明细 第(\d+)行")
    joined, noref = [], []
    for r in l5:
        m = pat.search(str(r["*变更原因说明"]))
        if not m:
            noref.append(r["*序号"])
            continue
        joined.append((r, s5[int(m.group(1)) - 1]))
    key_l5 = [(r["L4逻辑实体名称"], s["表英文名称"], r["L5英文名/字段名"]) for r, s in joined]
    dup_l5 = collections.Counter(key_l5)
    l5_redundant = sum(v - 1 for v in dup_l5.values() if v > 1)
    added = sorted({v - 1 for v in dup_l5.values()})
    add("Q2", "L5新增实例行应可区分（无库列导入件按(表名,字段名)去重）",
        "L5行 == 唯一(表,字段) 数；冗余行=0",
        f"L5行 {len(l5)}；可回指 S5 行 {len(joined)}；唯一(L4,表,字段) {len(set(key_l5))}；"
        f"唯一(L4,字段) {len({(k[0], k[2]) for k in key_l5})}；冗余 {l5_redundant}；"
        f"每组行数分布 {dict(collections.Counter(dup_l5.values()))}",
        "FAIL" if l5_redundant else "PASS",
        "去重键=(L4逻辑实体名称, S5表英文名称, L5英文名/字段名)；差异来源=同一表名在 "
        "retail_isp_sub_db5/8/9 三库各出一行")

    # ---------- Q3 逐行回指 ----------
    mism = []
    for r, s in joined:
        if (s["字段英文名"] != r["L5英文名/字段名"]
                or s["归属L4"] != r["L4逻辑实体名称"]
                or s["归属L3"] != r["*L3业务对象"]):
            mism.append(r["*序号"])
    add("Q3", "L5 行四元（表/字段/L4/L3）逐行回指 S5 行号",
        f"一致 {len(l5)}/{len(l5)}；不一致 0；无引用 0",
        f"一致 {len(joined) - len(mism)}/{len(l5)}；不一致 {len(mism)}；无引用 {len(noref)}",
        "PASS" if not mism and not noref else "FAIL",
        "解析原因列「S5_属性级归属明细 第N行」并按行号取源比对")

    # ---------- Q4 纯表名 ----------
    pure = re.compile(r"^[A-Za-z0-9_$]+$")
    badt = [(r["*序号"], r["物理表名"]) for r in l4 if not pure.match(str(r["物理表名"] or ""))]
    add("Q4", "L4新增 物理表名纯值（禁 表@库/多值挤格）", "违规 0",
        f"违规 {len(badt)}" + ("" if not badt else f"：{badt[:5]}"),
        "PASS" if not badt else "FAIL", "正则 ^[A-Za-z0-9_$]+$ 全量")

    # ---------- Q5 序号形态 ----------
    per_vol = collections.defaultdict(list)
    for r in deliv:
        per_vol[r["_vol"]].append(int(r["*序号"]))
    shape = {}
    for v, seq in sorted(per_vol.items()):
        shape[v] = ("1..N" if sorted(seq) == list(range(1, len(seq) + 1))
                    else f"{min(seq)}..{max(seq)}")
    allseq = sorted(int(r["*序号"]) for r in deliv)
    add("Q5", "序号形态：闸门 B4 要求每卷 1..N",
        "卷1/卷2/卷3 各自 == 1..N（S9 闸门 B4 判据；2.2 批先例卷2 重启 1..320）",
        f"卷1 {shape[1]}（{len(per_vol[1])} 行）；卷2 {shape[2]}（{len(per_vol[2])} 行）；"
        f"卷3 {shape[3]}（{len(per_vol[3])} 行）；全交付面跨卷连续={allseq == list(range(1, len(allseq) + 1))}",
        "FAIL" if any(s != "1..N" for s in shape.values()) else "PASS",
        "03_审计/S9_两模板结构断言.py:936 assert_serial 逐卷执行 1..N")

    # ---------- Q6 新建 L4 名 vs 在册 ----------
    reg = list(openpyxl.load_workbook(ROOT / "04_知识/平台四目录/业务目录.xlsx",
                                      read_only=True)["0"].iter_rows(values_only=True))
    rh = list(reg[0])
    E, TB, FL, EN, A, P = (rh.index("*逻辑实体名称"), rh.index("数据表"),
                           rh.index("字段"), rh.index("数据属性英文名称"),
                           rh.index("*逻辑属性名称"), rh.index("*所属目录"))
    reg_rows = [r for r in reg[1:] if any(x is not None for x in r)]
    ents = {r[E] for r in reg_rows if r[E]}
    new_l4 = sorted({r["L4逻辑实体名称"] for r in l4})
    exact = [n for n in new_l4 if n in ents]
    add("Q6", "新建 L4 名在册精确命中", "0 命中（同名预检）",
        f"交付新建 L4 {len(new_l4)} 名；在册 3,040 实体精确命中 {len(exact)}"
        + ("" if not exact else f"：{exact}"),
        "PASS" if not exact else "FAIL", "04_知识/平台四目录/业务目录.xlsx 列 *逻辑实体名称")

    # ---------- Q7 名称列异常值 ----------
    odd = []
    for r in deliv:
        n = str(r["L5逻辑属性名称"] or r["L4逻辑实体名称"] or "")
        if "\n" in n or n != n.strip():
            odd.append((r["*序号"], repr(n)))
        elif len(n) >= 4 and len(n) % 2 == 0 and n[: len(n) // 2] == n[len(n) // 2:]:
            odd.append((r["*序号"], repr(n)))
    add("Q7", "名称列无换行/首尾空白/重复串", "异常 0",
        f"异常 {len(odd)}" + ("" if not odd else f"：{odd}"),
        "PASS" if not odd else "FAIL",
        "扫描 L5逻辑属性名称/L4逻辑实体名称：含换行、首尾空白、前半=后半")

    # ---------- Q8 中文名溯源 ----------
    def strip_note(x):
        x = str(x).strip()
        x = re.sub(r"[（(].*?[）)]", "", x).strip()
        return x
    exact_n = [r for r, s in joined if str(r["L5逻辑属性名称"]).strip() == str(s["字段中名"]).strip()]
    strip_n = [r for r, s in joined
               if str(r["L5逻辑属性名称"]).strip() == strip_note(s["字段中名"])
               and r not in exact_n]
    neither = [(r["*序号"], r["L5逻辑属性名称"], s["字段中名"]) for r, s in joined
               if r not in exact_n and r not in strip_n]
    add("Q8", "L5 中文名 == 源字段中名（逐字或剥注）", "落空 0",
        f"逐字 {len(exact_n)}；剥注 {len(strip_n)}；落空 {len(neither)}"
        + ("" if not neither else f"：{neither}"),
        "PASS" if not neither else "FAIL", "源=S5_属性级归属明细.csv 字段中名列（按行号定位）")

    # ---------- Q9 跨库一致性（去重零信息损失）----------
    by_tf = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in s5:
        by_tf[(r["表英文名称"], r["字段英文名"])][r["字段中名"]].add(r["数据库名"])
    name_diff = [(k, v) for k, v in by_tf.items() if len(v) > 1]
    by_t = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in s5:
        by_t[r["表英文名称"]][r["数据库名"]].add(r["字段英文名"])
    field_diff = [t for t, m in by_t.items() if len({frozenset(v) for v in m.values()}) > 1]
    add("Q9", "同一(表,字段)跨 3 库中文名/字段集一致（决定去重是否安全）",
        "不一致 0",
        f"中名不一致键 {len(name_diff)}；表内字段集跨库不一致表名 {len(field_diff)}"
        + ("" if not field_diff else f"：{field_diff}"),
        "PASS" if not name_diff and not field_diff else "FAIL",
        "S5_属性级归属明细.csv 按 (表,字段) 聚 3 库；按表聚 3 库字段集")

    # ---------- Q10 L3 件 ----------
    ws3 = openpyxl.load_workbook(BATCH / "产物/L3变更申请_第2.1批.xlsx")["L3变更申请明细"]
    h3 = [c.value for c in ws3[1]]
    l3rows = [dict(zip(h3, r)) for r in ws3.iter_rows(min_row=2, values_only=True)
              if any(v is not None for v in r)]
    r3 = l3rows[0]
    l3reg = list(openpyxl.load_workbook(ROOT / "04_知识/平台四目录/业务对象20261105.xlsx",
                                        read_only=True)["0"].iter_rows(values_only=True))[1:]
    l3names = {str(x[6]) for x in l3reg}
    l3pairs = {(str(x[0]).replace("涵盖", "").strip(), str(x[2])) for x in l3reg}
    ok_def = len(str(r3["L3业务对象定义"] or "")) >= 20
    ok_enum = r3["*变更类型"] == "新增"
    ok_pair = (r3["*L1数据域"], r3["*L2数据主题"]) in l3pairs
    ok_new = r3["*L3业务对象名称"] not in l3names
    ok_empty = all(r3[c] in (None, "") for c in ("变更后名称", "下架原因分类", "下架原因说明"))
    add("Q10", "L3 件五硬门（枚举/定义≥20/配对在册/名不在册/下架列空）",
        "5/5 成立",
        f"枚举{ok_enum}/定义{len(str(r3['L3业务对象定义']))}字{ok_def}/配对在册{ok_pair}/"
        f"名不在册{ok_new}/下架列空{ok_empty}；行数 {len(l3rows)}",
        "PASS" if all([ok_def, ok_enum, ok_pair, ok_new, ok_empty]) else "FAIL",
        "L3变更申请_第2.1批.xlsx 行2 + 业务对象20261105.xlsx（614 条）")

    # ---------- Q11 暂缓闭合 ----------
    sus = list(csv.DictReader(open(BATCH / "产物/暂缓清单_S8.csv", encoding="utf-8-sig")))
    n_exc = sum(1 for x in sus if x["暂缓原因"].startswith("EXCLUDE"))
    n_man = sum(1 for x in sus if x["暂缓原因"].startswith("转人工"))
    exc_rows = sum(1 for r in s5 if r["归属类型"].startswith("不挂载"))
    ledger = list(csv.DictReader(open(BATCH / "审计" / "S8_净化台账.csv", encoding="utf-8-sig")))
    man_rows = sum(1 for r in ledger if r["处置"] == "转人工")
    add("Q11", "暂缓清单闭合：EXCLUDE 9 实例 + 转人工 9 = 源 1,377 闭合",
        "EXCLUDE 9 / 转人工 9 / 1,137+231+9==1,377",
        f"清单行 {len(sus)}（EXCLUDE {n_exc}／转人工 {n_man}）；S5 不挂载记录 {exc_rows}；"
        f"转人工记录（净化台账 处置=转人工）{man_rows}；"
        f"{len(l5)}+{exc_rows}+{man_rows}={len(l5) + exc_rows + man_rows}",
        "PASS" if n_exc == 9 and n_man == 9 and len(l5) + exc_rows + man_rows == 1377 else "FAIL",
        "暂缓清单_S8.csv 18 行逐行留因；S5 归属类型列计数；审计/S8_净化台账.csv 处置列计数")

    # ---------- Q12 容量 ----------
    caps = {v: len(s) for v, s in sorted(per_vol.items())}
    add("Q12", "各卷数据行 ≤499（模板 DV 带 2..500）", "全部 ≤499",
        f"卷1 {caps[1]}／卷2 {caps[2]}／卷3 {caps[3]}；合计 {len(deliv)}",
        "PASS" if all(v <= 499 for v in caps.values()) else "FAIL",
        "逐卷非空数据行计数")

    # ---------- Q13 赠品管控 jac vs 在册渠道商品范围 ----------
    reg_fields = collections.defaultdict(set)
    for r in reg_rows:
        if r[E]:
            f = str(r[FL] or r[EN] or "").strip()
            if f:
                reg_fields[r[E]].add(f)
    batch_fields = collections.defaultdict(set)
    for r in s5:
        batch_fields[r["归属L4"]].add(r["字段英文名"])
    F = batch_fields["赠品管控商品清单信息"]
    G = reg_fields["渠道商品范围"]
    jac = len(F & G) / len(F | G)
    add("Q13", "赠品管控商品清单信息 近邻 jac（S5 自述「0.647<不放行门0.60」）",
        "S5 论证式应自洽：若 jac>0.60 则不得以「<0.60」为由新建",
        f"实测 jac={jac:.4f}（本批 {len(F)} 字段 ∩ 在册「渠道商品范围」{len(G)} 字段 = "
        f"{len(F & G)}，并集 {len(F | G)}）；S5_逻辑模型_L4归并 序10 原文写「英文名复算 0.647 < 不放行门 0.60」",
        "FAIL" if jac > 0.60 else "PASS",
        "S5_逻辑模型_L4归并.csv 序10 依据摘要 vs 业务目录.xlsx 字段集独立复算")

    # ---------- 落盘 ----------
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["编号", "断言", "期望", "实测", "结论", "证据"])
        w.writeheader()
        w.writerows(rows_out)

    wfail = max(len(x) for x in rows_out)
    print(f"MUL-217 S9 独立复算 @ 交付 commit {COMMIT}｜基准 5b9529a")
    print("=" * 100)
    for r in rows_out:
        print(f"{r['编号']:4s}{r['结论']:6s}{r['断言']}")
        print(f"      期望：{r['期望']}")
        print(f"      实测：{r['实测']}")
    n_fail = sum(1 for r in rows_out if r["结论"] == "FAIL")
    print("=" * 100)
    print(f"断言 {len(rows_out)} 条：PASS {len(rows_out) - n_fail}／FAIL {n_fail} → "
          f"{'PASS' if not n_fail else 'FAIL'}")
    print(f"证据：{OUT}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
