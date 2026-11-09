#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S9 断言可失败性注入（MUL-208·2026-11-10）

每条断言必须能「返红」，否则它只是装饰。本脚本对交付件副本注入定向污染，
断言返回图逐条比对（期望：该断言 FAIL，其余断言结论与基线一致 = 注入面可控）。

注入项
  I1 A5  逻辑名称列填入**不在册**的含全角括号名字 → A5 必须 FAIL（在册豁免不得滥用到新名）
  I2 A5C 把某行 L2 改成合法但在册父级不符的值 → A5C 必须 FAIL（跨列矛盾）
  I3 A5B 复制一行 L5 新增、只改中文名 → A5B 必须 FAIL（同键异名）

用法：python3 S9_注入反例_MUL-208.py --src <产物目录> [--out <结果csv>]
"""
from __future__ import annotations

import argparse
import copy
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

import openpyxl

S9 = Path(__file__).resolve().parents[2] / "03_审计" / "S9_两模板结构断言.py"
SHEET = "变更申请明细"


def run_s9(folder: Path, out: Path) -> dict[str, list[dict]]:
    """返回 {编号: [整条断言行]}——要的是**违例数**，不只是 PASS/FAIL。

    只比 PASS/FAIL 会漏判：某断言基线已 FAIL（如 A5B 的 4 组同键异名），
    再注入一条新的违例，结论仍是 FAIL、行数不变，看起来「没反应」。
    """
    subprocess.run([sys.executable, str(S9), "--dir", str(folder), "--csv-out", str(out), "--quiet"],
                   check=False, capture_output=True)
    res: dict[str, list[dict]] = {}
    with open(out, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            res.setdefault(r["编号"], []).append(r)
    return res


def n_bad(res: dict, code: str) -> int:
    """该断言的违例计数：优先取实测里的显式数字，退化到 FAIL 行数。"""
    import re as _re
    rows = res.get(code, [])
    total = 0
    for r in rows:
        ev = r.get("实测", "")
        for pat in (r"判定缺陷 (\d+) 组", r"违例 (\d+) 个", r"越界 (\d+)", r"重复键 (\d+) 组"):
            m = _re.search(pat, ev)
            if m:
                total += int(m.group(1))
                break
        else:
            total += 1 if r.get("结论") == "FAIL" else 0
    return total


def authoritative_l3() -> set[str]:
    reg = S9.parents[1] / "04_知识" / "平台四目录" / "业务对象20261105.xlsx"
    wb = openpyxl.load_workbook(reg, read_only=True)
    out = {str(r[6]).strip() for r in wb[wb.sheetnames[0]].iter_rows(min_row=2, values_only=True)
           if len(r) > 6 and r[6] and str(r[6]).strip()}
    wb.close()
    return out


def registered_pairs() -> set[tuple[str, str]]:
    reg = S9.parents[1] / "04_知识" / "平台四目录" / "业务目录.xlsx"
    wb = openpyxl.load_workbook(reg, read_only=True)
    out = set()
    for r in wb[wb.sheetnames[0]].iter_rows(min_row=2, values_only=True):
        seg = [x for x in str(r[0] or "").split("/") if x]
        if len(seg) >= 4:
            out.add((seg[1], seg[2]))
    wb.close()
    return out


def pick_name_col(ws) -> int:
    for c in range(1, ws.max_column + 1):
        if str(ws.cell(row=1, column=c).value or "").lstrip("*") == "L5逻辑属性名称":
            return c
    raise SystemExit("找不到 L5逻辑属性名称 列")


def make_variant(src: Path, dst: Path, mutator) -> None:
    dst.write_bytes(src.read_bytes())
    wb = openpyxl.load_workbook(dst)
    ws = wb[SHEET]
    mutator(ws)
    wb.save(dst)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="含 L3/L4L5 两件的产物目录")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    src = Path(args.src)
    l3 = next(p for p in sorted(src.glob("*L3变更申请*.xlsx")))
    vols = sorted(src.glob("*L4L5变更申请*.xlsx"))
    if not vols:
        raise SystemExit("找不到 L4L5 变更申请")

    rows = []
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        base = run_s9(src, tdp / "base.csv")
        base_v = {k: v for k, v in base.items()}

        # I1: A5 —— 非在册的含括号名
        v1 = tdp / "i1"; v1.mkdir()
        (v1 / l3.name).write_bytes(l3.read_bytes())
        for x in vols:
            (v1 / x.name).write_bytes(x.read_bytes())

        def mut1(ws):
            col = pick_name_col(ws)
            for r in range(2, ws.max_row + 1):
                if ws.cell(row=r, column=2).value == "L5新增":
                    ws.cell(row=r, column=col).value = "注入反例（不在册的名称）"
                    return
        make_variant(vols[0], v1 / vols[0].name, mut1)
        r1 = run_s9(v1, tdp / "i1.csv")

        # I2: A5C —— L2 合法值但父级不符
        v2 = tdp / "i2"; v2.mkdir()
        (v2 / l3.name).write_bytes(l3.read_bytes())
        for x in vols:
            (v2 / x.name).write_bytes(x.read_bytes())

        auth_l3 = authoritative_l3()
        pairs = registered_pairs()

        def mut2(ws):
            """同 L1 内换到另一个**在册配对**的 L2：B2 仍 PASS，只有 A5C 该红。
            这样才证明 A5C 抓的是「跨列关系」而不是重复计 B2 的单列枚举。"""
            for r in range(2, ws.max_row + 1):
                l1 = str(ws.cell(row=r, column=3).value or "").strip()
                l2 = str(ws.cell(row=r, column=4).value or "").strip()
                l3v = str(ws.cell(row=r, column=5).value or "").strip()
                if not l1 or not l2 or l3v not in auth_l3:
                    continue
                alt = sorted(x for x in {q[1] for q in pairs} if (l1, x) in pairs and x != l2)
                if alt:
                    ws.cell(row=r, column=4).value = alt[0]
                    return
        make_variant(vols[0], v2 / vols[0].name, mut2)
        r2 = run_s9(v2, tdp / "i2.csv")

        # I3: A5B —— 同键异名
        v3 = tdp / "i3"; v3.mkdir()
        (v3 / l3.name).write_bytes(l3.read_bytes())
        for x in vols:
            (v3 / x.name).write_bytes(x.read_bytes())

        def mut3(ws):
            """在**已有多行**的同键组里改其中一行的中文名 → 同键异名。

            不新增行：新增行会顶出 DV 容量、破坏序号连续性，于是 A2/A3/B1/B4 一起红，
            注入面失控、证明不了 A5B 单独有效。
            """
            col = pick_name_col(ws)
            h5 = None
            for c in range(1, ws.max_column + 1):
                if str(ws.cell(row=1, column=c).value or "").lstrip("*") == "L5英文名/字段名":
                    h5 = c
                    break
            seen: dict[tuple, int] = {}
            for r in range(2, ws.max_row + 1):
                if ws.cell(row=r, column=2).value != "L5新增":
                    continue
                k = (ws.cell(row=r, column=6).value, ws.cell(row=r, column=h5).value)
                if k in seen:
                    ws.cell(row=r, column=col).value = str(ws.cell(row=r, column=col).value) + "（异名）"
                    return
                seen[k] = r
        make_variant(vols[0], v3 / vols[0].name, mut3)
        r3 = run_s9(v3, tdp / "i3.csv")

        def row(i, code, want, got, note, ok):
            return {"注入项": i, "断言": code, "期望": want, "实测": got,
                    "结论": "如期返红" if ok else "未如期", "备注": note}

        def delta(res, code):
            return n_bad(res, code) - n_bad(base, code)

        for inj, res, code, desc in (
                ("I1", r1, "A5", "非在册含括号名必须新增 1 条违例（在册豁免不得滥用到新名）"),
                ("I2", r2, "A5C", "L2 合法但父级不符必须新增 1 条违例（跨列矛盾）"),
                ("I3", r3, "A5B", "同键异名必须新增 1 组违例（同键异名）")):
            d = delta(res, code)
            rows.append(row(inj, code, "违例+1", f"违例+{d}",
                            desc + f"；基线违例 {n_bad(base, code)} → 注入后 {n_bad(res, code)}",
                            d == 1))

        # 反向守卫：注入面可控，不得连带把别的核心断言打红
        for inj, res in (("I1", r1), ("I2", r2), ("I3", r3)):
            for code in ("A2", "A2B", "A3", "A4", "B1", "B2", "B3", "B4", "A5B", "A5C"):
                if code in ("A5",) or (inj, code) in {("I2", "A5C"), ("I3", "A5B")}:
                    continue
                if n_bad(res, code) != n_bad(base, code) or \
                        [x.get("结论") for x in res.get(code, [])] != [x.get("结论") for x in base.get(code, [])]:
                    rows.append(row(inj, code,
                                    "违例 %d" % n_bad(base, code), "违例 %d" % n_bad(res, code),
                                    "注入面隔离失败：本断言不应受该注入影响", False))

    out = Path(args.out) if args.out else Path(__file__)
    outp = out.parent / "S9_注入反例_MUL-208.csv"
    with open(outp, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["注入项", "断言", "期望", "实测", "结论", "备注"])
        w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['注入项']} {r['断言']:<4} 期望={r['期望']:<10} 实测={r['实测']:<10} {r['结论']}")
    bad = [r for r in rows if r["结论"] != "如期返红"]
    print(f"\n注入 {len({r['注入项'] for r in rows})} 项 / 校验 {len(rows)} 条：如期 {len(rows)-len(bad)}／异常 {len(bad)}")
    print(f"结果：{outp}")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
