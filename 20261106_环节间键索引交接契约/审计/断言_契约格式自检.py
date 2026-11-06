#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""断言_契约格式自检.py — 契约 v1.0 格式面机械断言（CF 组）

运行：python3 审计/断言_契约格式自检.py
产出：审计/自检结果_契约格式.json（summary 计数 + 逐条断言，供 QC L1 机械复跑直接比对）

每条断言必带：
  scope          口径键元组（本断言覆盖的键集合/产物集合）
  expected_source 期望值来源（derivation=程序化推导 / equality=集合相等 / count=行数对账 / doc=文本条款）
—— 这是「判卷脚本口径自洽」的机械前提（协议 §5）。
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import keytool as K

THIS = Path(__file__).resolve().parent
TASK = THIS.parent
PROD = TASK / "产物"
DOCS = {"contract": PROD / "01_环节间键索引交接契约_v1.md",
        "protocol": PROD / "02_机械断言判定协议_v1.md",
        "metric": PROD / "03_度量设计_契约落地_v1.md"}

results = []


def check(aid, name, scope, expected_source, expected, actual, ok=None, evidence=""):
    passed = (expected == actual) if ok is None else ok
    results.append({"id": aid, "name": name, "scope": scope,
                    "expected_source": expected_source, "expected": expected, "actual": actual,
                    "pass": bool(passed), "evidence": evidence})
    return passed


def main():
    spec = K.load_spec()
    man = json.loads((K.INDEX_DIR / "索引清单.json").read_text(encoding="utf-8"))
    metas = {m["artifact_id"] + "#" + m["index_name"]: m for m in man["indexes"]}

    # CF-01 spec 结构完整
    missing = []
    for a in spec["artifacts"]:
        for f in ("id", "stage", "domain", "path", "format", "indexes", "assertion_script"):
            if not a.get(f):
                missing.append(f'{a.get("id", "?")}.{f}')
        for i in a["indexes"]:
            for f in ("name", "grain", "columns", "key_roles"):
                if not i.get(f):
                    missing.append(f'{a["id"]}#{i.get("name", "?")}.{f}')
            if i["grain"] not in spec["grains"]:
                missing.append(f'{a["id"]}#{i["name"]}.grain 未登记')
            for c in i["columns"]:
                st = (c.get("composite") or {}).get("style")
                if st and st not in spec["composite_styles"]:
                    missing.append(f'{a["id"]}#{i["name"]}.composite 未登记 {st}')
    check("CF-01", "key_spec 结构完整（产物/索引/键角色/粒度/复合风格）", "spec 全部产物与索引",
          "derivation", [], missing, evidence="产物/契约注册表_key_spec_v1.json")

    # CF-02 键列在实际表头中存在（防列名漂移）
    bad_header = []
    for a in spec["artifacts"]:
        for i in a["indexes"]:
            rows, hr, header = K.open_artifact(a, i)
            need = [c["col"] for c in i["columns"]]
            miss = [c for c in need if c not in header]
            if miss:
                bad_header.append(f'{a["id"]}#{i["name"]}: {miss}')
            rows.close() if hasattr(rows, "close") else None
    check("CF-02", "索引键列在源件表头逐字存在", "12 产物 / 25 索引",
          "equality", [], bad_header, evidence="逐件 open_artifact 表头比对")

    # CF-03 索引件齐备且 md5 与当前源件一致
    stale = []
    for a in spec["artifacts"]:
        for i in a["indexes"]:
            key = a["id"] + "#" + i["name"]
            m = metas.get(key)
            if not m:
                stale.append(f"{key}: 无索引件")
                continue
            cur = K.artifact_md5(a)
            if m["md5"] != cur:
                stale.append(f"{key}: 源件已变 {m['md5'][:8]}→{cur[:8]}")
    check("CF-03", "索引件齐备且锁定源件 md5（基线可追）", "25 个索引",
          "equality", [], stale, evidence="索引清单.json + 源件实算 md5")

    # CF-04 行/键/位置对账：rows = keyed_rows + empty_key_rows；locators ≥ keyed_rows；
    #      多值展开只允许发生在声明了 multi 列的索引上
    multimap = {}
    for a in spec["artifacts"]:
        for i in a["indexes"]:
            multimap[a["id"] + "#" + i["name"]] = any(c.get("multi") for c in i["columns"])
    mism, expanded = [], []
    for key, m in metas.items():
        if m.get("keyed_rows", -1) + m["empty_key_rows"] != m["rows"]:
            mism.append(f'{key}: keyed {m.get("keyed_rows")}+empty {m["empty_key_rows"]} != rows {m["rows"]}')
        if m["locators"] < m.get("keyed_rows", 0):
            mism.append(f'{key}: locators<keyed')
        if m["keys"] > m["locators"]:
            mism.append(f'{key}: keys>locators')
        extra = m["locators"] - m.get("keyed_rows", m["locators"])
        if extra > 0:
            if not multimap.get(key):
                mism.append(f'{key}: 未声明多值但一行展开 {extra} 键')
            else:
                expanded.append(f"{key}:+{extra}")
    check("CF-04", "行数=成键行+空键行；一→多展开仅限已声明多值列（无静默丢行/静默膨胀）", "25 个索引",
          "count", [], mism, evidence=f"多值展开={expanded}")

    # CF-05 空键受控：未标注的空键必须为 0
    undocumented = [f'{k}: {m["empty_key_undocumented"]}' for k, m in metas.items()
                    if m.get("empty_key_undocumented")]
    check("CF-05", "空键零未标注（skip_documented 须命中证据标记）", "全部 required 索引",
          "count", [], undocumented, evidence="meta.empty_key_undocumented")

    # CF-06 多值展开对账
    mm = [f'{k}: mismatch={m["multi_count_mismatch"]}' for k, m in metas.items()
          if m["multi_count_mismatch"]]
    multi_cells = sum(m["multi_declared_cells"] for k, m in metas.items() if k.startswith("环节5"))
    check("CF-06", "多值单元格声明数=展开数（环节5 两域）", "环节5@挂载 + 环节5@财务",
          "count", 0, len(mm), evidence=f"multi_declared_cells={multi_cells}；mismatch={mm}")
    check("CF-06b", "环节5 多值列确有展开（非恒真断言）", "环节5 table 索引",
          "count", True, multi_cells > 0, evidence=f"declared_cells={multi_cells}")

    # CF-07 复合键解析无错误
    pe = [f'{k}: {m["parse_errors"]}' for k, m in metas.items() if m["parse_errors"]]
    check("CF-07", "复合键解析错误=0（表@库 / 库.表 两风格）", "环节5/环节7 复合索引",
          "count", [], pe, evidence="meta.parse_errors")

    # CF-08 交接图一致性：消费者声明的上游（authoritative）必须被生产者的 downstream 承认；
    #      downstream 允许指向未登记的未来产物（前向引用），upstream 不允许指向未登记产物
    reg = {a["id"] for a in spec["artifacts"]}
    broken, future = [], []
    for a in spec["artifacts"]:
        for u in a.get("upstream") or []:
            if u not in reg:
                broken.append(f'{a["id"]}.upstream 指向未登记产物 {u}')
                continue
            dn = K.artifact_by_id(spec, u).get("downstream") or []
            if a["id"] not in dn:
                broken.append(f'{a["id"]}←{u} 但 {u}.downstream 未承认')
        for d in a.get("downstream") or []:
            if d not in reg:
                future.append(f"{a['id']}→{d}(未登记/未来)")
    check("CF-08", "交接图：每个上游声明都被生产者承认（前向引用单独记录）", "12 产物登记图",
          "derivation", [], broken, evidence=f"前向引用={future[:4]}")

    # CF-09 三份文档齐备且含必备节
    need = {
        "contract": ["键元组", "索引文件格式", "切片读取协议", "断言挂载点", "交接六问", "验证", "回退"],
        "protocol": ["QC 分层", "口径自洽", "25%", "判定正本", "暂缓", "回退"],
        "metric": ["复采", "F5", "四指标", "基线", "回退"],
    }
    miss_doc = []
    for k, p in DOCS.items():
        if not p.exists():
            miss_doc.append(f"{p.name} 缺失")
            continue
        txt = p.read_text(encoding="utf-8")
        for token in need[k]:
            if token not in txt:
                miss_doc.append(f"{p.name} 缺必备节「{token}」")
    check("CF-09", "三件交付文档齐备且含必备节", "产物/01,02,03",
          "doc", [], miss_doc, evidence="逐文档必备节关键词命中")

    # CF-10 版本一致
    vers = {"spec": spec["contract_version"]}
    for k, p in DOCS.items():
        if p.exists():
            txt = p.read_text(encoding="utf-8")
            vers[k] = "v1.0" in txt.split("## ")[0] or "契约版本：v1.0" in txt
    ok10 = vers.get("spec") == "v1.0" and all(vers.get(k) for k in DOCS if DOCS[k].exists())
    check("CF-10", "契约版本号四处一致（spec+三文档）", "version", "equality", True, bool(ok10),
          evidence=str(vers))

    # CF-11 原生架构报告结构齐备（范围修正后的正本）
    report = PROD / "00_架构评估报告_环节间交接与质检成本_V1.0.md"
    need_report = ["现状五清单", "卡点证据", "结构决策", "交接六问", "验证三问", "度量四指标",
                   "回退方案", "落地路径", "排除项"]
    lack11 = []
    if not report.exists():
        lack11.append("报告缺失")
    else:
        txt = report.read_text(encoding="utf-8")
        lack11 += [f"缺「{t}」" for t in need_report if t not in txt]
        if "附件 A" not in txt:
            lack11.append("未标明附件 A/B/C 定位")
    check("CF-11", "原生架构报告齐备（五清单→卡点→选型→六问→验证度量→回退→落地席位）",
          "产物/00 架构评估报告", "doc", [], lack11,
          evidence="范围修正（评论 01a1b0c7）要求以原生报告结构交付，格式规范降为附件")

    # 汇总
    n = len(results)
    passed = sum(1 for r in results if r["pass"])
    out = {"script": "断言_契约格式自检.py", "contract_version": K.CONTRACT_VERSION,
           "run_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
           "summary": {"total": n, "pass": passed, "fail": n - passed,
                       "pass_rate": round(passed / n, 4)},
           "assertions": results}
    p = THIS / "自检结果_契约格式.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for r in results:
        print(f'[{"PASS" if r["pass"] else "FAIL"}] {r["id"]:<7} {r["name"]}'
              + ("" if r["pass"] else f'\n        期望={r["expected"]} 实得={r["actual"]}'))
    print(f'\n合计 {passed}/{n} PASS → {p.name}')
    return 0 if passed == n else 1


if __name__ == "__main__":
    sys.exit(main())
