#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""断言_协议可执行性.py — 契约 v1.0 可执行面机械断言（EX 组）

运行：python3 审计/断言_协议可执行性.py
前置：已跑 build_key_index.py / 断言_契约格式自检.py / 断言_度量口径.py / 度量_契约落地.py
产出：审计/自检结果_协议可执行性.json

覆盖：
EX-01 切片回读与源件逐格一致（含多行同键、哨兵降级键、xlsx、md 四种定位）
EX-02 未命中语义（退出码 2 + MISSING，禁静默空返回）
EX-03 限流护栏（--limit 截断 / 硬上限 500）
EX-04 上游键全集覆盖（环节5⊆环节3-4 两域；环节8⊆三面归一）
EX-05 判卷口径漂移检测演练（GS-30 同构：字面量期望 vs 台账扣减期望）
EX-06 断言口径字段完备（每条断言带 scope/expected_source）
EX-07 抽检率 25% 下限机器守卫（协议常量 ↔ 文档一致）
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keytool as K

THIS = Path(__file__).resolve().parent
TASK = THIS.parent
PROD = TASK / "产物"
SLICE = THIS / "slice_read.py"
results = []


def check(aid, name, scope, expected_source, expected, actual, ok=None, evidence=""):
    passed = (expected == actual) if ok is None else ok
    results.append({"id": aid, "name": name, "scope": scope, "expected_source": expected_source,
                    "expected": expected, "actual": actual, "pass": bool(passed), "evidence": evidence})
    return passed


def reader(aid, name):
    art = K.artifact_by_id(K.load_spec(), aid)
    return art, K.IndexReader(K.INDEX_DIR / f"{K._safe(art['id'])}__{name}.meta.json")


def direct_row(art, sheet, row_no):
    """独立于 keytool 的回读路径（防「索引器自己证明自己」）。"""
    p = K.REPO / art["path"]
    if art["format"] == "csv":
        with open(p, encoding=art.get("encoding", "utf-8-sig"), newline="") as f:
            it = csv.reader(f)
            header = [c.lstrip("﻿") for c in next(it)]
            for i, cells in enumerate(it, start=2):
                if i == row_no:
                    return dict(zip(header, cells))
        return None
    if art["format"] == "xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        try:
            ws = wb[sheet]
            for i, cells in enumerate(ws.iter_rows(values_only=True), start=1):
                if i == row_no:
                    return list(cells)
        finally:
            wb.close()
        return None
    if art["format"] == "md":
        lines = Path(p).read_text(encoding="utf-8").splitlines()
        line = lines[row_no - 1].strip()
        return [c.strip() for c in line.strip("|").split("|")]
    raise ValueError(art["format"])


def run_slice(args):
    p = subprocess.run([sys.executable, str(SLICE), *args], capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def main():
    spec = K.load_spec()

    # ---------------- EX-01 切片回读逐格一致 ----------------
    cases = []
    # (a) 环节2 多行同键（occ>=2）
    art2, r2 = reader("环节2@数据目录挂载", "field")
    multi_key = next(r2.display[h] for h in r2.by_hash if len(r2.by_hash[h]) >= 2)
    # (b) 环节8 哨兵键（数据源=<NULL>）
    art8, r8 = reader("环节8@数据目录挂载", "review")
    sentinel_key = next(r8.display[h] for h in r8.by_hash if r8.display[h].endswith(K.NULL_TOKEN))
    # (c) 环节7 xlsx 候选
    art7, r7 = reader("环节7@数据目录挂载", "candidate")
    cand_key = r7.display[next(iter(r7.by_hash))]
    # (d) 环节6 md
    art6, r6 = reader("环节6@数据目录挂载", "bi_cluster")
    md_key = r6.display[next(iter(r6.by_hash))]

    for tag, art, rd, key in (("环节2多行同键", art2, r2, multi_key),
                              ("环节8哨兵降级键", art8, r8, sentinel_key),
                              ("环节7候选xlsx", art7, r7, cand_key),
                              ("环节6簇md", art6, r6, md_key)):
        locs = rd.find(key)
        rows, trunc = K.slice_rows(art, [i for i in art["indexes"] if i["name"] == rd.meta["index_name"]][0],
                                   locs, limit=100)
        ok_cells = []
        for got, loc in zip(rows, locs):
            sheet = loc["s"] if art["format"] == "xlsx" else None
            if art["format"] == "csv":
                ref = direct_row(art, None, loc["r"])
                ok_cells.append(all(K.norm_cell(v) == K.norm_cell(got.get(k)) for k, v in ref.items()))
            else:
                # xlsx / md：按本索引登记的列顺序逐格比对
                cells = direct_row(art, sheet, loc["r"])
                header = rd.meta["header"]
                want = [K.norm_cell(c) for c in cells[:len(header)]]
                got_vals = [K.norm_cell(got.get(h)) for h in header]
                ok_cells.append(want == got_vals)
        cases.append({"case": tag, "key": key, "rows": len(rows), "locators": len(locs),
                      "all_cells_equal": all(ok_cells) and len(rows) == len(locs)})
    check("EX-01", "切片回读与源件逐格一致（csv 多行同键 / 哨兵键 / xlsx / md）",
          "4 类定位路径", "equality", True, all(c["all_cells_equal"] for c in cases),
          evidence=json.dumps(cases, ensure_ascii=False)[:900])

    # ---------------- EX-02 未命中语义 ----------------
    rc, out, err = run_slice(["--artifact", "环节8@数据目录挂载", "--index-name", "auto",
                              "--key", "不存在的库 | 不存在的表 | 不存在的数据源"])
    check("EX-02", "未命中键退出码=2 且 stderr 打 MISSING（禁静默空返回）",
          "slice_read 契约", "equality", (2, True), (rc, "MISSING" in err),
          evidence=f"rc={rc} stderr={err.strip().splitlines()[-3:] if err else []}")

    # ---------------- EX-03 限流护栏 ----------------
    art_attr, r_attr = reader("环节7@数据目录挂载", "candidate_attr")
    big_key = r_attr.display[max(r_attr.by_hash, key=lambda h: len(r_attr.by_hash[h]))]
    rc3, out3, err3 = run_slice(["--artifact", "环节7@数据目录挂载", "--index-name", "candidate_attr",
                                 "--key", big_key, "--limit", "10", "--format", "jsonl"])
    rows3 = [l for l in out3.splitlines() if l.strip()]
    check("EX-03", "--limit 生效并声明截断", "candidate_attr 最大键", "count",
          (10, True), (len(rows3), "TRUNCATED" in err3), evidence=f"locators={len(r_attr.by_hash[max(r_attr.by_hash, key=lambda h: len(r_attr.by_hash[h]))])}")
    rc3b, out3b, err3b = run_slice(["--artifact", "环节7@数据目录挂载", "--index-name", "candidate_attr",
                                    "--key", big_key, "--limit", "9999", "--format", "jsonl"])
    rows3b = [l for l in out3b.splitlines() if l.strip()]
    check("EX-03b", "硬上限 500 生效（参数越界被拒）", "slice_read HARD_LIMIT", "count",
          500, len(rows3b), evidence="--limit 9999 → 500")

    # ---------------- EX-04 上游键全集覆盖 ----------------
    cov = []
    for up, dn in (("环节5@数据目录挂载", "环节3-4@数据目录挂载"), ("环节5@财务管理", "环节3-4@财务管理")):
        _, u = reader(up, "table")
        _, d = reader(dn, "table")
        c = K.coverage(u, d)
        cov.append({"pair": f"{up}⊆{dn}", **c})
    _, u8 = reader("环节8@数据目录挂载", "auto")
    _, d34 = reader("环节3-4三面归一@数据目录挂载", "table")
    pu = {tuple(x.split(" | ")[:2]) for x in u8.display.values()}
    pd = {tuple(x.split(" | ")) for x in d34.display.values()}
    cov.append({"pair": "环节8auto(库,表)⊆三面归一", "upstream_keys": len(pu), "covered": len(pu & pd),
                "missing": len(pu - pd), "missing_samples": sorted(pu - pd)[:3]})
    check("EX-04", "上游键全集覆盖=100%（环节5⊆环节3-4 两域；环节8⊆三面归一）",
          "3 组上下游键集合", "equality", [0, 0, 0], [c["missing"] for c in cov],
          evidence=json.dumps(cov, ensure_ascii=False, default=str)[:900])

    # ---------------- EX-05 判卷口径漂移演练（GS-30 同构） ----------------
    art7b, r7b = reader("环节7@数据目录挂载", "candidate")
    idx = [i for i in art7b["indexes"] if i["name"] == "candidate"][0]
    rows7, _, _ = K.open_artifact(art7b, idx)
    naive = 0
    for _, row in rows7:
        if K.norm_cell(row.get("决策（三选一）")).startswith("新建"):
            naive += 1
    delivered = len(reader("四模板③@数据目录挂载", "l4")[1].by_hash)
    # ③情况说明台账：新建 207 − 同名命中 2 − 锚定缺口 14 = 191
    ledger = naive - 2 - 14
    check("EX-05", "GS-30 式漂移可检出：字面量期望≠台账期望，台账期望=交付",
          "环节7新建通道→四模板③收录集", "derivation",
          {"naive_ne_delivered": True, "ledger_eq_delivered": True, "ledger_eq_191": True},
          {"naive_ne_delivered": naive != delivered, "ledger_eq_delivered": ledger == delivered,
           "ledger_eq_191": ledger == 191},
          evidence=f"字面量(上游新建)={naive}；台账 207−2−14={ledger}；交付={delivered}；"
                   f"若判卷按字面量 {naive} 判则误判 FAIL {naive-delivered} 行（=GS-30 30,008 vs 11,397 同构）")

    # ---------------- EX-06 断言口径字段完备 ----------------
    files = [THIS / "自检结果_契约格式.json", THIS / "自检结果_度量口径.json"]
    lack = []
    for f in files:
        if not f.exists():
            lack.append(f"{f.name} 未生成")
            continue
        for a in json.loads(f.read_text(encoding="utf-8"))["assertions"]:
            if not a.get("scope") or not a.get("expected_source"):
                lack.append(f'{f.name}#{a["id"]} 缺 scope/expected_source')
    for a in results:
        if not a.get("scope") or not a.get("expected_source"):
            lack.append(f'本脚本#{a["id"]} 缺 scope/expected_source')
    check("EX-06", "每条断言带口径键元组与期望来源（可判卷、可抽样交集）",
          "三份自检结果", "derivation", [], lack, evidence=f"检查 {len(files)+1} 份结果")

    # ---------------- EX-07 抽检率下限守卫 ----------------
    cst = json.loads((PROD / "protocol_constants_v1.json").read_text(encoding="utf-8"))
    doc = (PROD / "02_机械断言判定协议_v1.md").read_text(encoding="utf-8") if (PROD / "02_机械断言判定协议_v1.md").exists() else ""
    ok7 = (abs(cst["semantic_sampling_floor"] - 0.25) < 1e-9
           and cst["semantic_sampling_reducible"] is False
           and "25%" in doc and "不得纳入缩减" in doc)
    check("EX-07", "抽检率 25% 为质量承诺下限（常量↔文档一致，不可缩减）",
          "协议常量 + 文档 §QC分层", "doc", True, bool(ok7),
          evidence=f'floor={cst["semantic_sampling_floor"]} reducible={cst["semantic_sampling_reducible"]}')

    n = len(results)
    passed = sum(1 for r in results if r["pass"])
    out = {"script": "断言_协议可执行性.py", "contract_version": K.CONTRACT_VERSION,
           "run_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "summary": {"total": n, "pass": passed, "fail": n - passed, "pass_rate": round(passed / n, 4)},
           "assertions": results}
    p = THIS / "自检结果_协议可执行性.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in results:
        print(f'[{"PASS" if r["pass"] else "FAIL"}] {r["id"]:<7} {r["name"]}')
        if not r["pass"]:
            print(f'        期望={r["expected"]} 实得={r["actual"]}')
    print(f'\n合计 {passed}/{n} PASS → {p.name}')
    return 0 if passed == n else 1


if __name__ == "__main__":
    sys.exit(main())
