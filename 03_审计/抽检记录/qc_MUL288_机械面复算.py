#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-288 S1 独立机械面复算（qc-auditor 自写，不采信交付方自证）"""
import csv, hashlib, json, sys
from collections import Counter, defaultdict

BASE = "/home/knodo/catalog-workspace/20261110_第2.6批_跨域挂载"
OUT = []
def rec(k, v, note="", extra=""):
    if extra: note = (note + " | " + extra) if note else extra
    OUT.append((k, v, note)); print(f"{k}\t{v}\t{note}")

def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

# ---------- 输入 ----------
import openpyxl
wb = openpyxl.load_workbook(f"{BASE}/输入/需要挂载的表20261109_第2.6批.xlsx", data_only=True)
ws = wb["Sheet1"]
hdr = [c.value for c in ws[1]]
print("INPUT HEADER:", hdr, file=sys.stderr)
rows = []
for r in ws.iter_rows(min_row=2, values_only=True):
    if all(v is None or str(v).strip() == "" for v in r):
        continue
    rows.append(dict(zip(hdr, r)))
rec("A01 输入数据行数", len(rows), "期望 6162")

# 找出字段英文名列
def pick(cands, header):
    for c in cands:
        for h in header:
            if h and c in str(h):
                return h
    return None
c_db = pick(["库名"], hdr); c_tb = pick(["表名"], hdr); c_tcn = pick(["表中文名"], hdr)
c_fld = pick(["字段英文名"], hdr); c_fcn = pick(["字段中名"], hdr)
print("COLS:", c_db, c_tb, c_tcn, c_fld, c_fcn, file=sys.stderr)

def s(v):
    return "" if v is None else str(v).strip()

nonempty = [r for r in rows if s(r.get(c_fld))]
blank_fld = [r for r in rows if not s(r.get(c_fld))]
rec("A02 字段英文名非空行", len(nonempty), "期望 6152")
rec("A03 字段英文名空行", len(blank_fld), "期望 10")

seen = {}
dups = defaultdict(list)
for i, r in enumerate(rows, start=2):  # 含表头偏移，行号口径后续对账
    k = (s(r.get(c_db)), s(r.get(c_tb)), s(r.get(c_fld)))
    dups[k].append(i)
    if k not in seen:
        seen[k] = i
# 去重键：含空字段名键？
keys_all = set(seen)
keys_nonempty = {k for k in keys_all if k[2]}
rec("A04 去重键(含空字段键)", len(keys_all), "期望 5725")
rec("A05 去重键(非空字段名)", len(keys_nonempty), "期望 5722")
multi = {k: v for k, v in dups.items() if len(v) > 1}
rec("A06 重复组数", len(multi), "期望 347")
rec("A07 多余行数", sum(len(v)-1 for v in multi.values()), "期望 435")

# 输入字段中名空白（去重后）
blank_by_key = {}
for r in nonempty:
    k = (s(r.get(c_db)), s(r.get(c_tb)), s(r.get(c_fld)))
    if k not in blank_by_key:
        blank_by_key[k] = s(r.get(c_fcn))
blank_fcn_keys = {k for k, v in blank_by_key.items() if not v}
rec("A08 去重后字段中名空白键", len(blank_fcn_keys), "期望 248")

blank_tcn_rows = [r for r in rows if not s(r.get(c_tcn))]
rec("A09 表中文名空白行", len(blank_tcn_rows), "期望 10")
rec("A09b 表中文名空白涉及表数", len({(s(r.get(c_db)), s(r.get(c_tb))) for r in blank_tcn_rows}), "期望 5")

# 占位3表
by_table = defaultdict(list)
for r in rows:
    by_table[(s(r.get(c_db)), s(r.get(c_tb)))].append(r)
placeholder = {t for t, rs in by_table.items() if all(not s(x.get(c_fld)) for x in rs)}
rec("A10 全字段空表数", len(placeholder), "期望 3 | " + str(sorted(placeholder)))

# ---------- 产物① ----------
p1 = rd(f"{BASE}/产物/S1_注释补全.csv")
rec("B01 S1_注释补全 数据行", len(p1), "期望 5725")
col = p1[0].keys(); print("P1 COLS:", list(col), file=sys.stderr)
rec("B02 字段中名补全 空白行", sum(1 for r in p1 if not s(r.get("字段中名补全"))), "期望 0")
rec("B03 表中文名 空白行", sum(1 for r in p1 if not s(r.get("表中文名"))), "期望 0")
bad = Counter()
terms = ["待人工", "TODO", "未知", "待定", "TBD", "待补充", "未知字段"]
for r in p1:
    for k, v in r.items():
        if v:
            for t in terms:
                if t.lower() in s(v).lower():
                    bad[(k, t)] += 1
rec("B04 占位词命中", sum(bad.values()), "期望 0", str(dict(bad)))

outkeys = [(s(r.get("库名")), s(r.get("表名")), s(r.get("字段英文名"))) for r in p1]
rec("B05 产物键数", len(outkeys), "")
rec("B06 产物键去重后", len(set(outkeys)), "=B05 则无重复")
miss = keys_all - set(outkeys); extra = set(outkeys) - keys_all
rec("B07 键集差(缺)", len(miss), "期望 0", str(sorted(miss))[:300])
rec("B08 键集差(多)", len(extra), "期望 0", str(sorted(extra))[:300])

# 首见行号对齐
badline = 0
for r in p1:
    k = (s(r.get("库名")), s(r.get("表名")), s(r.get("字段英文名")))
    ln = s(r.get("输入行号"))
    if not ln:
        badline += 1; continue
    if k in seen and int(ln) != seen[k]:
        badline += 1
rec("B09 输入行号≠首见行", badline, "期望 0")

# 四档计数
src = Counter(s(r.get("来源档")) for r in p1)
rec("B10 来源档分布", dict(src), "和须=5725")
rec("B10b 来源档合计", sum(src.values()), "期望 5725")

# 来源档与补全来源列一致性
byp = Counter((s(r.get("来源档")), s(r.get("补全来源"))) for r in p1)
print("来源档×补全来源:", dict(byp), file=sys.stderr)

# 表级占位3行
ph_rows = [r for r in p1 if not s(r.get("字段英文名"))]
rec("B11 表级占位行数", len(ph_rows), "期望 3")
rec("B11b 占位行来源档", dict(Counter(s(r.get("来源档")) for r in ph_rows)), "")
for r in ph_rows:
    rec("B11c 占位行备注", f"{s(r.get('库名'))}.{s(r.get('表名'))}", s(r.get("备注"))[:120])

# 原值保真：原值行 字段中名补全 == 字段中名
badfaith = sum(1 for r in p1 if s(r.get("补全来源")) == "原值" and s(r.get("字段中名补全")) != s(r.get("字段中名")))
rec("B12 原值行不保真数", badfaith, "期望 0")
rec("B12b 原值行数", sum(1 for r in p1 if s(r.get("补全来源")) == "原值"), "交付称 5474")

# 空白键是否全部被填
still = [r for r in p1 if (s(r.get("库名")), s(r.get("表名")), s(r.get("字段英文名"))) in blank_fcn_keys and not s(r.get("字段中名补全"))]
rec("B13 原空白键仍空数", len(still), "期望 0")

# 依据覆盖率：非原值非占位行必须有依据
need_ev = [r for r in p1 if s(r.get("补全来源")) not in ("原值", "表级占位", "") and not s(r.get("依据"))]
rec("B14 非原值行缺依据数", len(need_ev), "期望 0")
rec("B14b 非原值行数", sum(1 for r in p1 if s(r.get("补全来源")) not in ("原值", "表级占位", "")), "")

# ---------- 产物② ----------
p2 = rd(f"{BASE}/产物/S1_表级自愈.csv")
rec("C01 表级自愈行数", len(p2), "期望 10")
rec("C02 原值全空", sum(1 for r in p2 if s(r.get("原值")) != ""), "期望 0")
rec("C03 补全值空", sum(1 for r in p2 if not s(r.get("补全值"))), "期望 0")
rec("C04 来源空", sum(1 for r in p2 if not s(r.get("来源"))), "期望 0")
# 与输入空白表中文名行对账
exp_pairs = [(s(r.get(c_db)), s(r.get(c_tb)), str(blank_tcn_rows.index(r)+2)) for r in blank_tcn_rows]
got_pairs = [(s(r.get("库名")), s(r.get("表名")), s(r.get("输入行号"))) for r in p2]
rec("C05 自愈行与输入空白行对账", "MATCH" if Counter(exp_pairs) == Counter(got_pairs) else "MISMATCH", "", str(Counter(exp_pairs) - Counter(got_pairs)) + " | " + str(Counter(got_pairs) - Counter(exp_pairs)))

# ---------- 产物③ ----------
p3 = rd(f"{BASE}/审计/S1_去重留痕.csv")
rec("D01 去重留痕组数", len(p3), "期望 347")
rec("D02 多余行合计", sum(int(s(r.get("多余行数")) or 0) for r in p3), "期望 435")
g3 = {(s(r.get("库名")), s(r.get("表名")), s(r.get("字段英文名"))): r for r in p3}
rec("D03 组键与输入重复组1:1", "MATCH" if set(g3) == set(multi) else "MISMATCH", "", f"缺{len(set(multi)-set(g3))} 多{len(set(g3)-set(multi))}")
badg = 0
for k, r in g3.items():
    if k not in multi: continue
    n_exp = len(multi[k]); n_got = int(s(r.get("组内行数")) or 0)
    if n_exp != n_got: badg += 1
rec("D04 组内行数不符组", badg, "期望 0")
rec("D05 同表多源标记行", sum(1 for r in p3 if s(r.get("同表多源标记"))), "交付称 6 张表")

# ---------- 产物④ ----------
p4 = rd(f"{BASE}/审计/S1_补全率自证.csv")
print("P4 COLS:", list(p4[0].keys()), file=sys.stderr)
st = Counter()
for r in p4:
    v = " ".join(s(x).upper() for x in r.values())
    if "FAIL" in v: st["FAIL"] += 1
    elif "PASS" in v: st["PASS"] += 1
    else: st["OTHER"] += 1
rec("E01 自证断言计数", dict(st), "交付称 21 全 PASS")

# 低置信清单
low = [r for r in p1 if "低置信" in s(r.get("备注")) or "低置信" in s(r.get("依据"))]
rec("E02 低置信行数(含词)", len(low), "交付称 42")

with open("/tmp/qc_mul288_mech.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["检查项", "实测", "备注"]); w.writerows(OUT)
print("\nWROTE /tmp/qc_mul288_mech.csv")
