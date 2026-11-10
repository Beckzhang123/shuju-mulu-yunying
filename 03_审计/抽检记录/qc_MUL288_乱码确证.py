#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-288 乱码可恢复性确证 + 占位3表存档字段数核对（qc-auditor 独立复算）"""
import csv, re
BASE = "/home/knodo/catalog-workspace/20261110_第2.6批_跨域挂载"

def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def s(v):
    return "" if v is None else str(v).strip()

REV = {}
for i in range(256):
    try:
        REV.setdefault(bytes([i]).decode("cp1252"), i)
    except UnicodeDecodeError:
        pass

def to_bytes(x):
    bs = bytearray()
    for ch in x:
        if ch in REV:
            bs.append(REV[ch])
        elif ord(ch) <= 0xFF:
            bs.append(ord(ch))
        else:
            raise ValueError(f"U+{ord(ch):04X} 不可回字节")
    return bytes(bs)

print("=== 一、编码链判定：同一串两种编解码路径对照 ===")
# 取 retail_cps 表名（全部乱码中抽样）
tbl_name = None
prod = rd(f"{BASE}/产物/S1_注释补全.csv")
for r in prod:
    if r["库名"] == "retail_cps" and r["表名"] == "quote_reason_rel":
        tbl_name = r["表中文名"]
        break
print("原串:", repr(tbl_name))
for enc in ("latin-1", "cp1252"):
    try:
        b = tbl_name.encode(enc)
        print(f"  {enc} 编码: OK, hex={b.hex()[:60]}...")
        print(f"     → utf-8 解码: {b.decode('utf-8')!r}")
    except UnicodeEncodeError as e:
        print(f"  {enc} 编码: 失败 — {e.reason}（首个失败字符 U+{ord(tbl_name[e.start]):04X} {tbl_name[e.start]!r}）")
    except UnicodeDecodeError as e:
        print(f"  {enc} 编码 OK 但 utf-8 解码失败")

print("\n=== 二、全��乱码单元格的可恢复性 ===")
MOJI = set("ÃÂâãåçèéäöüñÅÆØ")
def looks(x):
    return any(c in MOJI for c in x) and not re.search(r'[一-鿿]', x)

def rec(x):
    try:
        d = to_bytes(x).decode("utf-8")
        return d if re.search(r'[一-鿿]', d) else ""
    except (ValueError, UnicodeDecodeError):
        return ""

stats = {"表中文名": [0, 0], "字段中名": [0, 0], "字段中名补全": [0, 0]}
rows = []
for i, r in enumerate(prod, start=2):
    hit = []
    for col in stats:
        if looks(r[col]):
            stats[col][0] += 1
            got = rec(r[col])
            if got:
                stats[col][1] += 1
            hit.append((col, r[col], got))
    if hit:
        rows.append((i, r["库名"], r["表名"], r["字段英文名"], hit, s(r["备注"])))

for col, (tot, ok) in stats.items():
    print(f"  {col}: 乱码 {tot} 个单元格，可恢复 {ok} 个")

print("\n=== 三、可恢复后的正确中文名 vs 英文名佐证 ===")
seen = set()
for i, db, tb, fen, hit, note in rows:
    for col, v, got in hit:
        if got and (db, tb, col) not in seen:
            seen.add((db, tb, col))
            print(f"  {db}.{tb} [{col}]")
            print(f"     乱码现值 : {v!r}")
            print(f"     ★恢复值  : {got!r}")
            print(f"     英文名佐证: {tb} / {fen}")

print("\n=== 四、占位 3 表「存档可用字段数」核对（S0）===")
s0 = rd(f"{BASE}/输入/参考_第二批切片_S0表级.csv")
for db, tb in [("retail_pgs", "practice_assignment_approve_pipeline"),
               ("retail_pgs", "practice_good_record_report"),
               ("retail_pgs", "assignment_info")]:
    for i, r in enumerate(s0):
        if s(r.get("数据库名")) == db and s(r.get("表名")) == tb:
            print(f"  {db}.{tb} S0第{i+1}行 字段数={s(r.get('字段数'))} 表中文名={s(r.get('表中文名'))!r}")

print("\n=== 五、备注列留痕覆盖（乱码行）===")
print(f"  乱码行 {len(rows)} 行，其中备注非空 {sum(1 for r in rows if r[5])} 行")
