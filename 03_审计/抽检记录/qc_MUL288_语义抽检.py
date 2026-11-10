#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-288 S1 语义深检抽检（30% 加权：42 低置信 100% + 3 同表回填 100% + 存档自愈 30 键）
   逐键回到字段源（输入件 / S1存档 / S0表级）核对，不采信交付方自证。"""
import csv, random, openpyxl
from collections import Counter

BASE = "/home/knodo/catalog-workspace/20261110_第2.6批_跨域挂载"
def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def s(v): return "" if v is None else str(v).strip()

# 存档：带行号
arch = rd(f"{BASE}/输入/参考_第二批切片_S1存档.csv")
print("ARCH COLS:", list(arch[0].keys()))
# 输入
wb = openpyxl.load_workbook(f"{BASE}/输入/需要挂载的表20261109_第2.6批.xlsx", data_only=True)
ws = wb["Sheet1"]; hdr = [c.value for c in ws[1]]
inp = {}
for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
    d = dict(zip(hdr, r)); inp[i] = d

prod = rd(f"{BASE}/产物/S1_注释补全.csv")

# ---- 抽样框 ----
infer = [r for r in prod if s(r["来源档"]) == "语义推断"]
backfill = [r for r in prod if s(r["来源档"]) == "同表回填"]
arch_heal = [r for r in prod if s(r["补全来源"]) == "存档自愈"]
random.seed(20261110)
arch_sample = random.sample(arch_heal, 33)
sample = infer + backfill + arch_sample
print(f"抽样：语义推断 {len(infer)} + 同表回填 {len(backfill)} + 存档自愈抽样 {len(arch_sample)} = {len(sample)} 键")
print(f"抽检率 = {len(sample)}/248 = {len(sample)/248*100:.2f}%")

# ---- 逐键回源核对 ----
rows = []
fail = []
for r in sample:
    key = (s(r["库名"]), s(r["表名"]), s(r["字段英文名"]))
    val = s(r["字段中名补全"])
    srcln = s(r.get("存档行号"))
    src = s(r["来源档"])
    verdict, ev = "", ""
    if src in ("语义推断", "同表回填"):
        inln = s(r.get("输入行号"))
        orig = s(inp[int(inln)][ "字段中名"]) if inln and int(inln) in inp else None
        ev = f"输入原值={orig!r}"
        if orig:
            verdict = "FAIL(原值为空前提不成立)"
        elif not val:
            verdict = "FAIL(空值)"
        elif not s(r.get("依据")):
            verdict = "FAIL(缺依据)"
        else:
            verdict = "OK"
        # 与输入键比对
        if inln and int(inln) in inp:
            d = inp[int(inln)]
            if (s(d["数据库名"]), s(d["表名"]), s(d["字段英文名"])) != key:
                verdict = "FAIL(键与输入行号不符)"
    else:  # 存档自愈
        if not srcln:
            verdict, ev = "FAIL(缺存档行号)", ""
        else:
            n = int(srcln)   # Excel 含表头行号：数据索引 = n-2
            if n - 2 < 0 or n - 2 >= len(arch):
                verdict, ev = "FAIL(存档行号越界)", f"{n} out of 2..{len(arch)+1}"
            else:
                a = arch[n-2]
                akey = (s(a.get("库名") or a.get("数据库名")), s(a.get("表名")), s(a.get("字段英文名")))
                aval = s(a.get("字段中名补全"))
                ev = f"存档#{n} 键={akey} 值={aval!r}"
                if akey != key:
                    verdict = "FAIL(存档键不符)"
                elif aval != val:
                    verdict = "FAIL(存档值不符)"
                else:
                    verdict = "OK"
    rows.append([src, key[0], key[1], key[2], val, s(r.get("依据"))[:70], ev, verdict])
    if verdict != "OK":
        fail.append((key, verdict, ev))

# ---- 表级自愈 5 表 vs S0 ----
s0 = rd(f"{BASE}/输入/参考_第二批切片_S0表级.csv")
print("S0 COLS:", list(s0[0].keys()))
heal = rd(f"{BASE}/产物/S1_表级自愈.csv")
print("\n=== 表级自愈回源（S0 存档行号） ===")
for r in heal[:5]:
    n = int(s(r["存档行号"]))
    a = s0[n-2]
    akey = (s(a.get("库名") or a.get("数据库名")), s(a.get("表名")))
    aval = s(a.get("表中文名"))
    ok = akey == (s(r["库名"]), s(r["表名"])) and aval == s(r["补全值"])
    print(f"{r['库名']}.{r['表名']} 产物={r['补全值']!r} 存档#{n} 键={akey} 值={aval!r} -> {'OK' if ok else 'FAIL'}")
    if not ok: fail.append(((r["库名"], r["表名"]), "表级自愈不符", f"{aval!r}"))

# ---- 输出 ----
with open("/home/knodo/catalog-workspace/03_审计/抽检记录/抽检记录_MUL-288.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["来源档", "库名", "表名", "字段英文名", "补全值", "依据(截断)", "字段源实测", "判定"])
    w.writerows(rows)
print(f"\n=== 抽检判定汇总 ===")
print(Counter(r[-1] for r in rows))
print("FAIL 明细:", fail)
print(f"落盘 03_审计/抽检记录/抽检记录_MUL-288.csv  共 {len(rows)} 行")
