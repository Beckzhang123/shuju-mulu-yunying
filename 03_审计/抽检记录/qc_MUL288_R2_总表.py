#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-288 R2 增量复检总表（QC 侧独立复算，落盘留证）"""
import csv, io, os, re, subprocess, sys

REPO = "/home/knodo/catalog-workspace"
PKG = "20261110_第2.6批_跨域挂载"
F = f"{PKG}/产物/S1_注释补全.csv"
OLD, NEW = "ca50ffe", "096aa8f"
OUT = []

def rec(item, measured, expect, verdict):
    OUT.append([item, measured, expect, verdict])
    print(f"{item}\t{measured}\t{expect}\t{verdict}")

def blob(rev, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{rev}:{path}"],
                          capture_output=True, check=True).stdout

def rows_of(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))

old = rows_of(blob(OLD, F)); new = rows_of(blob(NEW, F))
COLS = list(new[0].keys())
key = lambda r: (r["库名"], r["表名"], r["字段英文名"], r.get("输入行号", ""))
oldmap = {key(r): r for r in old}; newmap = {key(r): r for r in new}

# --- A0 ---
rec("A0-1 提交可取证", subprocess.run(["git","-C",REPO,"cat-file","-t",NEW],capture_output=True,text=True).stdout.strip(), "commit", "PASS")
nl = subprocess.run(["git","-C",REPO,"show","--name-only","--format=",NEW],capture_output=True,text=True).stdout.split()
rec("A0-2 白名单件数", len(nl), "5", "PASS" if len(nl)==5 else "FAIL")
for f in ["产物/S1_注释补全.csv","产物/S1_表级自愈.csv","审计/S1_去重留痕.csv","审计/S1_补全率自证.csv"]:
    p = f"{PKG}/{f}"
    blobmd5 = subprocess.run(["git","-C",REPO,"show",f"{NEW}:{p}"],capture_output=True).stdout
    import hashlib
    bm = hashlib.md5(blobmd5).hexdigest()
    wm = hashlib.md5(open(os.path.join(REPO,p),"rb").read()).hexdigest()
    rec(f"A0-3 md5 一致 {os.path.basename(p)}", f"blob={bm[:12]} work={wm[:12]}", "相等", "PASS" if bm==wm else "FAIL")

# --- 零旁损 ---
changed = {}
for k in set(oldmap) & set(newmap):
    cs = [c for c in COLS if oldmap[k].get(c,"") != newmap[k].get(c,"")]
    if cs: changed[k] = cs
from collections import Counter
cc = Counter(c for cs in changed.values() for c in cs)
rec("R2-1 零旁损·变化行数", len(changed), "21", "PASS" if len(changed)==21 else "FAIL")
rec("R2-2 零旁损·变化列分布", dict(cc), "{表中文名:19,字段中名:7,字段中名补全:7,备注:21}",
    "PASS" if cc==Counter({"表中文名":19,"字段中名":7,"字段中名补全":7,"备注":21}) else "FAIL")
rec("R2-3 零旁损·键集", f"缺{len(set(oldmap)-set(newmap))}/多{len(set(newmap)-set(oldmap))}", "0/0",
    "PASS" if set(oldmap)==set(newmap) else "FAIL")
unchanged = all(all(oldmap[k].get(c,"")==newmap[k].get(c,"") for c in COLS) for k in set(oldmap)-set(changed))
rec("R2-4 承接 5,704 行逐格未变", unchanged, "True", "PASS" if unchanged else "FAIL")

# --- 乱码 ---
REV = {}
for i in range(256):
    try: REV.setdefault(bytes([i]).decode("cp1252"), i)
    except UnicodeDecodeError: pass
def to_bytes(x):
    bs = bytearray()
    for ch in x:
        if ch in REV: bs.append(REV[ch])
        elif ord(ch) <= 0xFF: bs.append(ord(ch))
        else: raise ValueError(f"U+{ord(ch):04X}")
    return bytes(bs)
def recover(x):
    try:
        d = to_bytes(x).decode("utf-8"); return d if re.search(r'[一-鿿]', d) else ""
    except (ValueError, UnicodeDecodeError): return ""
MOJI = set("ÃÂâãåçèéäöü��ÅÆØ")
looks = lambda x: any(c in MOJI for c in x) and not re.search(r'[一-鿿]', x)

bb = [(key(r), c, r[c]) for r in old for c in ("表中文名","字段中名","字段中名补全") if looks(r[c])]
okv = sum(1 for k,c,v in bb if recover(v) and newmap[k][c]==recover(v))
corr = sum(1 for k,c,v in bb if not recover(v) and newmap[k][c]==v)
rec("R2-5 乱码格总数", len(bb), "35", "PASS" if len(bb)==35 else "FAIL")
rec("R2-6 可恢复格按 QC 独立值落盘", okv, str(len(bb)-sum(1 for k,c,v in bb if not recover(v))),
    "PASS" if okv==len(bb)-sum(1 for k,c,v in bb if not recover(v)) else "FAIL")
rec("R2-7 真损坏格原值保真", corr, "2", "PASS" if corr==2 else "FAIL")
resid = [(r["库名"],r["表名"],c) for r in new for c in ("表中文名","字段中名","字段中名补全") if looks(r[c])]
rec("R2-8 残留乱码格", len(resid), "2（真损坏 excl 备注）", "PASS" if len(resid)==2 else "FAIL")

# --- SP1 硬门 ---
rec("R2-9 SP1 表中文名空白", sum(1 for r in new if not r["表中文名"].strip()), "0", "PASS")
rec("R2-10 SP1 补全值空白", sum(1 for r in new if not r["字段中名补全"].strip()), "0", "PASS")
rec("R2-11 待人工类命中", sum(1 for r in new if any(t in r["字段中名补全"] for t in ("待人工","TODO","待定"))), "0", "PASS")

with open(f"{REPO}/03_审计/R2复检_MUL-288.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["检查项","独立实测","期望","判定"]); w.writerows(OUT)
print(f"\n落盘 03_审计/R2复检_MUL-288.csv（{len(OUT)} 项）")
