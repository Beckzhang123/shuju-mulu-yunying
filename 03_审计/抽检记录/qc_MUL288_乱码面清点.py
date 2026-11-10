#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""乱码面完整清点：逐行逐列落表，并给出可恢复值。"""
import csv, re, json
BASE = "/home/knodo/catalog-workspace/20261110_第2.6批_跨域挂载"

def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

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
            raise ValueError(f"U+{ord(ch):04X}")
    return bytes(bs)

def recover(s):
    try:
        d = to_bytes(s).decode("utf-8")
        if re.search(r'[一-鿿]', d):
            return d
    except (ValueError, UnicodeDecodeError):
        pass
    return ""

MOJI = set("ÃÂâãåçèéäöüñÅÆØ")
def looks_moji(v):
    return any(ch in MOJI for ch in v) and not re.search(r'[一-鿿]', v)

prod = rd(f"{BASE}/产物/S1_注释补全.csv")
rows = []
for i, r in enumerate(prod, start=2):
    badcols = []
    for col in ("表中文名", "字段中名", "字段中名补全"):
        if looks_moji(r[col]):
            badcols.append(col)
    if badcols:
        rec = {}
        for col in ("表中文名", "字段中名"):
            v = r[col]
            rec[col] = recover(v) if looks_moji(v) else ""
        rows.append(dict(csvline=i, db=r["库名"], tbl=r["表名"], fen=r["字段英文名"],
                         cols=";".join(badcols),
                         tcn=r["表中文名"], fcn=r["字段中名"], filled=r["字段中名补全"],
                         tier=r["来源档"], chan=r["补全来源"],
                         rec_tcn=rec["表中文名"], rec_fcn=rec["字段中名"],
                         note=r["备注"], inln=r["输入行号"]))

print(f"受影响行 {len(rows)}；受影响表 {len({(x['db'],x['tbl']) for x in rows})} 个")
from collections import Counter
print("涉及库:", Counter(x["db"] for x in rows))
print("受影响列组合:", Counter(x["cols"] for x in rows))
rec_tcn = sum(1 for x in rows if x["rec_tcn"])
rec_fcn = sum(1 for x in rows if x["rec_fcn"])
print(f"可恢复「表中文名」行: {rec_tcn} / {sum(1 for x in rows if '表中文名' in x['cols'])}")
print(f"可恢复「字段中名」行: {rec_fcn} / {sum(1 for x in rows if '字段中名' in x['cols'])}")
print(f"备注列非空（已标注留痕）: {sum(1 for x in rows if x['note'].strip())}")

print("\n=== 明细 ===")
for x in rows:
    print(f"  行{x['csvline']} {x['db']}.{x['tbl']}.{x['fen']} [{x['cols']}]")
    print(f"      现值 tcn={x['tcn']!r} fcn={x['fcn']!r}")
    if x["rec_tcn"]: print(f"      ★可恢复 tcn={x['rec_tcn']!r}")
    if x["rec_fcn"]: print(f"      ★可恢复 fcn={x['rec_fcn']!r}")
    print(f"      来源档={x['tier']} 补全来源={x['chan']} 备注={x['note']!r}")

# 表级：哪些表整体中文名是乱码
print("\n=== 按表聚合 ===")
bytab = {}
for x in rows:
    bytab.setdefault((x["db"], x["tbl"]), []).append(x)
for (db, tb), xs in sorted(bytab.items()):
    tcn = xs[0]["tcn"]
    print(f"  {db}.{tb}: {len(xs)} 行 | 表中文名={tcn!r} | 可恢复={xs[0]['rec_tcn']!r}")

with open("/home/knodo/catalog-workspace/03_审计/抽检记录/乱码面清点_MUL-288.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["CSV行", "库名", "表名", "字段英文名", "受影响列", "表中文名现值", "字段中名现值", "表中文名可恢复", "字段中名可恢复", "来源档", "补全来源", "备注", "输入行号"])
    for x in rows:
        w.writerow([x["csvline"], x["db"], x["tbl"], x["fen"], x["cols"], x["tcn"], x["fcn"],
                    x["rec_tcn"], x["rec_fcn"], x["tier"], x["chan"], x["note"], x["inln"]])
print("\n落盘 03_审计/抽检记录/乱码面清点_MUL-288.csv")
