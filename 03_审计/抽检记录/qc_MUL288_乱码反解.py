#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""乱码串反解实测：逐字符回字节（cp1252 + latin-1 混合还原），再按 utf-8 / gb18030 解码。"""
import csv, re
BASE = "/home/knodo/catalog-workspace/20261110_第2.6批_跨域挂载"

def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

prod = rd(f"{BASE}/产物/S1_注释补全.csv")

# cp1252 可打印+控制位反向映射
REV = {}
for i in range(256):
    try:
        REV.setdefault(bytes([i]).decode("cp1252"), i)
    except UnicodeDecodeError:
        pass

def to_bytes(s):
    bs = bytearray()
    for ch in s:
        if ch in REV:
            bs.append(REV[ch])
        elif ord(ch) <= 0xFF:
            bs.append(ord(ch))
        else:
            raise ValueError(f"不可回字节字符 U+{ord(ch):04X}")
    return bytes(bs)

MOJI = set("ÃÂâãåçèéäöüñÅÆØ")
def looks_moji(v):
    return any(ch in MOJI for ch in v) and not re.search(r'[一-鿿]', v)

hits = []
for i, r in enumerate(prod, start=2):
    for col in ("表中文名", "字段中名", "字段中名补全"):
        v = r[col]
        if looks_moji(v):
            hits.append((i, r["库名"], r["表名"], r["字段英文名"], col, v))

uniq = {}
for h in hits:
    uniq.setdefault(h[5], []).append(h)

print(f"乱码嫌疑单元格 {len(hits)} 个 / 行 {len({h[0] for h in hits})} 行 / 不同串 {len(uniq)} 个\n")

fixed = 0
for s, locs in uniq.items():
    print(f"■ {s!r}")
    print(f"   出现 {len(locs)} 处，如 {locs[0][1]}.{locs[0][2]}.{locs[0][3]} [{locs[0][4]}]")
    try:
        b = to_bytes(s)
        print(f"   回字节后 hex: {b.hex()}")
        got = None
        for enc in ("utf-8", "gb18030", "gbk", "big5"):
            try:
                d = b.decode(enc)
                tag = "★可恢复" if re.search(r'[一-鿿]', d) else "（非中文）"
                print(f"   {enc}: {d!r}  {tag}")
                if re.search(r'[一-鿿]', d) and got is None:
                    got = d
            except UnicodeDecodeError as e:
                print(f"   {enc}: 解码失败 ({e.reason} @byte {e.start})")
        if got:
            fixed += 1
    except ValueError as e:
        print(f"   回字节失败: {e}")
    print()

print(f"=== 结论：{len(uniq)} 个不同乱码串中，可反解出中文 {fixed} 个 ===")
