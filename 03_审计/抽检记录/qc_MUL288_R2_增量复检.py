#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-288 R2 增量复检：零旁损逐格 diff + 乱码恢复值独立复算 + 断言真伪审查。
裁定范围（增量面）：
  必改1 delta = 21 乱码行（表中文名19/字段中名7/字段中名补全7/备注21）
  必改2 delta = A5/A9/A11/A13/A14/A17/A18/A19/A20/A21 十条判据
  必改3 delta = A19
已 PASS 面 5,704 行不重检，只做零旁损证明。
"""
import csv, re, subprocess, hashlib, sys

REPO = "/home/knodo/catalog-workspace"
BASE = "20261110_第2.6批_跨域挂载"
F = f"{BASE}/产物/S1_注释补全.csv"
OLD, NEW = "ca50ffe", "096aa8f"

def blob(rev, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{rev}:{path}"],
                          capture_output=True, check=True).stdout

def rows_of(raw):
    import io
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")))

old = rows_of(blob(OLD, F))
new = rows_of(blob(NEW, F))
print(f"基线 ca50ffe {len(old)} 行 / 修复 096aa8f {len(new)} 行")

COLS = list(new[0].keys())
def key(r):
    return (r["库名"], r["表名"], r["字段英文名"], r.get("输入行号", ""))

# ---------- 1. 零旁损逐格 diff ----------
oldmap = {key(r): r for r in old}
newmap = {key(r): r for r in new}

assert len(oldmap) == len(old), "基线存在重复键"
assert len(newmap) == len(new), "修复版存在重复键"
kold, knew = set(oldmap), set(newmap)
print(f"\n[零旁损] 键集：基线 {len(kold)} / 修复 {len(knew)} | 缺 {len(kold-knew)} / 多 {len(knew-kold)}")

changed = {}
for k in kold & knew:
    a, b = oldmap[k], newmap[k]
    diffcols = [c for c in COLS if a.get(c, "") != b.get(c, "")]
    if diffcols:
        changed[k] = diffcols

print(f"[零旁损] 发生变化的行 {len(changed)} 行 / 未变化 {len(kold&knew)-len(changed)} 行")
from collections import Counter
colcnt = Counter()
for k, cs in changed.items():
    for c in cs:
        colcnt[c] += 1
print(f"[零旁损] 变化列分布: {dict(colcnt)}")

# 期望：恰 21 行；列 = 表中文名19 / 字段中名7 / 字段中名补全7 / 备注21
exp = {"表中文名": 19, "字段中名": 7, "字段中名补全": 7, "备注": 21}
ok_rows = (len(changed) == 21)
ok_cols = all(colcnt.get(c, 0) == v for c, v in exp.items())
extra_cols = set(colcnt) - set(exp)
print(f"[零旁损] 行数恰 21: {ok_rows} | 列分布与声明一致: {ok_cols} | 越界列: {extra_cols or '无'}")

# ---------- 2. 乱码恢复值独立复算 ----------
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

def recover(x):
    try:
        d = to_bytes(x).decode("utf-8")
        return d if re.search(r'[一-鿿]', d) else ""
    except (ValueError, UnicodeDecodeError):
        return ""

MOJI = set("ÃÂâãåçèéäöüñÅÆØ")
def looks(x):
    return any(c in MOJI for c in x) and not re.search(r'[一-鿿]', x)

# 基线里哪些格是乱码
base_bad = []
for r in old:
    for c in ("表中文名", "字段中名", "字段中名补全"):
        if looks(r[c]):
            base_bad.append((key(r), c, r[c]))
print(f"\n[乱码面] 基线乱码格 {len(base_bad)} 个")

mismatch, restored_ok, damaged_ok = [], [], []
for k, c, v in base_bad:
    exp_val = recover(v)
    got = newmap[k][c]
    if exp_val:
        if got == exp_val:
            restored_ok.append((k, c, v, got))
        else:
            mismatch.append((k, c, v, exp_val, got))
    else:
        # 真损坏：应原值保真
        if got == v:
            damaged_ok.append((k, c, v, newmap[k]["备注"]))
        else:
            mismatch.append((k, c, v, "<应保真>", got))

print(f"[乱码面] 可恢复且已按我的独立复算值落盘: {len(restored_ok)} / {len(restored_ok)+len(mismatch)}")
print(f"[乱码面] 真损坏原值保真: {len(damaged_ok)}")
print(f"[乱码面] 不符: {len(mismatch)}")
for m in mismatch:
    print("   ✗", m)

# ---------- 3. 备注留痕 ----------
noted = [r for r in new if r["备注"].strip()]
print(f"\n[留痕] 备注非空行 {len(noted)} 行")

# ---------- 4. 已 PASS 面复核（抽样防漂移，不做全量重检） ----------
prior_pass_keys = [k for k in kold if k not in changed]
print(f"\n[承接] 已 PASS 面 {len(prior_pass_keys)} 行逐格未变: "
      f"{all(all(oldmap[k].get(c,'')==newmap[k].get(c,'') for c in COLS) for k in prior_pass_keys)}")

# ---------- 5. SP1 硬门复算 ----------
blank_fcn = sum(1 for r in new if not r["字段中名补全"].strip())
blank_tcn = sum(1 for r in new if not r["表中文名"].strip())
forb = ("待人工", "TODO", "待定")
forb_hit = [(r["库名"], r["表名"], r["字段英文名"], c)
            for r in new for c in ("字段中名补全",)
            if any(t in r[c] for t in forb)]
print(f"\n[SP1] 行数 {len(new)} | 表中文名空白 {blank_tcn} | 字段中名补全空白 {blank_fcn} | 待人工类命中 {len(forb_hit)}")

# 残留乱码
resid = [(r["库名"], r["表名"], r["字段英文名"], c, r[c])
         for r in new for c in ("表中文名", "字段中名", "字段中名补全") if looks(r[c])]
print(f"[乱码面] 修复后残留乱码格 {len(resid)} 个")
for x in resid:
    print("   →", x[0], x[1], x[2], x[3], repr(x[4])[:40])
