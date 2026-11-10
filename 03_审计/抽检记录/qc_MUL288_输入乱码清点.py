#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""输入件乱码清点 + 可恢复性（对账交付方「27 处」口径）"""
import openpyxl, re
BASE = "/home/knodo/catalog-workspace/20261110_第2.6批_跨域挂载"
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
            raise ValueError(f"U+{ord(ch):04X}")
    return bytes(bs)

MOJI = set("ÃÂâãåçèéäöüñÅÆØ")
def looks(x):
    return any(c in MOJI for c in x) and not re.search(r'[一-鿿]', x)

def rec(x):
    try:
        d = to_bytes(x).decode("utf-8")
        return d if re.search(r'[一-鿿]', d) else ""
    except (ValueError, UnicodeDecodeError):
        return ""

wb = openpyxl.load_workbook(f"{BASE}/输入/需要挂载的表20261109_第2.6批.xlsx", data_only=True)
ws = wb["Sheet1"]
hdr = [c.value for c in ws[1]]
print("列:", hdr)
cells = 0
rows = set()
recoverable = 0
detail = []
for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
    d = dict(zip(hdr, r))
    for col in ("表中文名", "字段中名"):
        v = "" if d.get(col) is None else str(d[col])
        if looks(v):
            cells += 1
            rows.add(i)
            g = rec(v)
            if g:
                recoverable += 1
            detail.append((i, d.get("数据库名"), d.get("表名"), col, v, g))

print(f"\n输入件乱码单元格: {cells} 个 / {len(rows)} 行")
print(f"其中可精确反解: {recoverable} 个")
print("\n=== 明细 ===")
for ln, db, tb, col, v, g in detail:
    print(f"  行{ln} {db}.{tb} [{col}]")
    print(f"     {v!r}")
    if g:
        print(f"     ★ {g!r}")
