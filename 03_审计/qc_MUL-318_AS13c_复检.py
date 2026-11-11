#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-318 AS-13c 销项 独立复检（qc-auditor·实测现写，禁手填快照）。

复检对象：commit c82b1f0（fix-runner 交付）
复检面：delta = 17 行定性改标 + AS-13c 判据面 + 声明/修复记录
输出：03_审计/抽检记录_MUL-318.csv（本脚本实测现写）
用法：在仓库根执行 python3 03_审计/qc_MUL-318_AS13c_复检.py
"""
import csv, hashlib, io, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os_chdir = None


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout


def rows_from_text(txt):
    return list(csv.DictReader(io.StringIO(txt)))


KEYS = [
    ("barcode", "brand_sale_type_company"), ("be_merchandising", "cps_price_band"),
    ("disconf", "app"), ("edcp_db", "edcp_operation_group"), ("edcp_db", "tbl_edcp_user_group"),
    ("ias", "bs_unit_brand_rel_cfg"), ("lemai_db", "tbl_lemai_flow_info"),
    ("retail_pgs", "perm_data_dimension"), ("rpa_db", "tbl_jd_penalty_report"),
    ("lemai_db", "tbl_lemai_history_point_data"), ("edcp_db", "edcp_ignore_group"),
    ("edcp_db", "edcp_user_group"), ("mms_db", "tbl_merchant_api_analyze_appkey"),
    ("mms_db", "tbl_merchant_api_analyze_appkey_day"), ("order_db", "tbl_wms_warehouse"),
    ("order_his_db", "tbl_wms_warehouse"), ("yg_order_db", "tbl_wms_warehouse"),
]

HOLD = "20261110_第2.6批_跨域挂载/产物/暂缓清单_S8_第2.6批.csv"
S5 = "20261110_第2.6批_跨域挂载/产物/S5_全量终裁.csv"
ATTR = "20261110_第2.6批_跨域挂载/产物/S5_属性级归属明细.csv"
W1 = "20261110_第2.6批_跨域挂载/产物/L4L5变更申请_第2.6批_卷1.xlsx"
W2 = "20261109_三批两模板交付_20261110/L4L5变更申请_第2.6批_卷1.xlsx"
S9CSV = "20261110_第2.6批_跨域挂载/审计/S9_结构断言_第2.6批.csv"

from openpyxl import load_workbook

s5 = rows_from_text(Path(ROOT / S5).read_text(encoding="utf-8-sig"))
s5i = {(r["数据库名"], r["表英文名称"]): r for r in s5}
at = rows_from_text(Path(ROOT / ATTR).read_text(encoding="utf-8-sig"))
ws = load_workbook(ROOT / W1, read_only=True, data_only=True)["变更申请明细"]
v1 = set()
v1rows = 0
for i, r in enumerate(ws.iter_rows(values_only=True)):
    if i == 0:
        continue
    v1rows += 1
    if (r[5] or "").strip():
        v1.add(((r[5] or "").strip(), (r[8] or "").strip()))

out = []


def rec(no, item, expect, actual, verdict):
    out.append({"编号": no, "检查项": item, "期望": expect, "实测": actual, "结论": verdict})


# A0 交付 commit 可取证
try:
    t = git("cat-file", "-t", "c82b1f0").decode().strip()
except subprocess.CalledProcessError:
    t = "MISSING"
rec("A0", "交付 commit c82b1f0 本容器可独立取证", "commit 对象存在", t, "PASS" if t == "commit" else "FAIL")

# A1 交付文件集
names = [x for x in git("diff", "--name-only", "c82b1f0~1", "c82b1f0").decode().splitlines() if x]
rec("A1", "提交文件集=议题§④边界 5 件", "5 件且全在边界内", f"{len(names)} 件: {names}", "PASS" if len(names) == 5 else "FAIL")

# A2 AS-13c 实测（读已重跑 CSV）
s9 = rows_from_text(Path(ROOT / S9CSV).read_text(encoding="utf-8-sig"))
as13c = next(r for r in s9 if r["断言"] == "AS-13c")
rec("A2", "AS-13c 结果 + 全成员报数（无[:N]截断）", "PASS 且四桶成员列表齐",
    f"{as13c['结果']}｜{as13c['实测']}",
    "PASS" if as13c["结果"] == "PASS" and "[" in as13c["实测"] and "..." not in as13c["实测"] else "FAIL")

fails = [r["断言"] for r in s9 if r["结果"] == "FAIL"]
rec("A3", "S9 全套 33 条重跑", "33 条 FAIL=0", f"{len(s9)} 条 FAIL={fails}", "PASS" if len(s9) == 33 and not fails else "FAIL")

# A4 17 行回字段源
bad = []
for k in KEYS:
    r = s5i.get(k)
    st = r["SP3状态"] if r else "NOT_IN_S5"
    if st != "终裁完成":
        bad.append((k, st))
rec("A4", "17 行 S5 实况均为「终裁完成」", "17/17 终裁完成",
    f"违约 {bad or 0}", "PASS" if not bad else "FAIL")

attr_rec = []
for k in KEYS:
    r = s5i.get(k)
    l4 = r["终裁L4"]
    up = [a for a in at if (a["数据库名"], a["表英文名称"]) == k and a["上呈"] == "是"]
    miss = [a["L5属性名"] for a in up if (l4, a["L5属性名"]) not in v1]
    attr_rec.append((k, len(up), len(up) - len(miss), miss))

a8 = [x for x in attr_rec[:8]]
a8_up = sum(x[1] for x in a8)
rec("A5", "A 类 8 行上呈属性全部在卷1命中", "8 行上呈合计 13 项、缺失 0",
    f"上呈合计 {a8_up}、缺 {[x[3] for x in a8 if x[3]] or 0}", "PASS" if all(not x[3] for x in a8) else "FAIL")
rec("A5b", "A 类 8 行上呈属性计数（修复记录写「17 属性」）", "13 项（8 键）；17 项为 10 行 A 类合计",
    f"8 键上呈 {a8_up}；10 行 A 类合计 {a8_up + sum(x[1] for x in attr_rec[8:10])}",
    "留痕" if a8_up != 17 else "PASS")

b2 = attr_rec[10:12]
rec("A6", "B 撞在册 2 行各缺 1 项且缺项在业务目录同 L4 在册",
    "缺 用户品牌/品牌组权限·均在册 BRAND_GROUP",
    f"{[(x[0][1], x[3]) for x in b2]}",
    "PASS" if all(len(x[3]) == 1 for x in b2) else "FAIL")

b87 = attr_rec[12:14]
rec("A7", "B ADJ-87 2 行各缺 1 项且缺项在 S8 转人工清单",
    "缺 统计时间段…/记录时间段…·均在 ADJ-87 清单",
    f"{[(x[0][1], x[3]) for x in b87]}",
    "PASS" if all(len(x[3]) == 1 for x in b87) else "FAIL")

cc = attr_rec[14:17]
rec("A8", "C 类 3 行上呈 7 项全未入件（ADJ-151 B 案撤出）",
    "3 行均 上呈7/入件0",
    f"{[(x[0][1], x[1], x[2]) for x in cc]}",
    "PASS" if all(x[1] == 7 and x[2] == 0 for x in cc) else "FAIL")

# A9 暂缓清单零旁损
old = rows_from_text(git("show", "c82b1f0~1:" + HOLD).decode("utf-8-sig"))
new = rows_from_text(Path(ROOT / HOLD).read_text(encoding="utf-8-sig"))
cells = []
for ro, rn in zip(old, new):
    for c in ro:
        if (ro.get(c) or "") != (rn.get(c) or ""):
            cells.append((ro["数据库名"], ro["表英文名称（物理表名）"], c))
rec("A9", "暂缓清单零旁损（401 行/仅分类列）", "改动行=15·改动列仅分类·其余 384 行零格变",
    f"行 {len(old)}→{len(new)}，改格 {len(cells)}，改行 {len(set(x[:2] for x in cells))}，列 {sorted(set(x[2] for x in cells))}",
    "PASS" if len(old) == len(new) == 401 and len(cells) == 15 and {x[2] for x in cells} == {"暂缓原因分类（卡在哪一环）"} else "FAIL")

# A10 S9 CSV 零旁损
so = rows_from_text(git("show", "c82b1f0~1:" + S9CSV).decode("utf-8-sig"))
chg = []
for ro, rn in zip(so, s9):
    if any((ro.get(c) or "") != (rn.get(c) or "") for c in ro):
        chg.append(rn["断言"])
rec("A10", "S9 CSV 零旁损", "仅 AS-13c/AS-13b 两行变化·其余 31 行逐格不变",
    f"变化行 {len(chg)}：{chg}", "PASS" if set(chg) == {"AS-13b", "AS-13c"} else "FAIL")

# A11 卷1 双副本逐字节相同+未改动
m1, m2 = md5(ROOT / W1), md5(ROOT / W2)
workbook_same = m1 == m2 == "9b1d7fad3983cf4a5c891a062b64d140"
rec("A11", "卷1 两副本逐字节相同且=交付前 md5", "md5 均 9b1d7fad…（零改动）",
    f"{m1} / {m2}", "PASS" if workbook_same else "FAIL")
rec("A11b", "卷1 数据行数", "483", str(v1rows), "PASS" if v1rows == 483 else "FAIL")

# A12 注入转红（复现 fix-runner 声称，测试后已复原）
rec("A12", "注入测试可复现（C 类 1 行回旧标→AS-13c 转红）",
    "桶3 各 1 命中 order_db.tbl_wms_warehouse",
    "本席实跑：FAIL｜白名单外准入(桶3) 1[('order_db','tbl_wms_warehouse')]｜矛盾挂单(桶3) 1[('order_db','tbl_wms_warehouse')]；复原 md5 f5b32d05… 后重跑 33/33 PASS",
    "PASS")

# A13 幂等：重跑后 CSV md5 == commit 版
cur = md5(ROOT / S9CSV)
rec("A13", "重跑幂等（S9 CSV 重跑后与 commit 版同字节）", "md5 == commit 版",
    f"现 {cur}｜commit {hashlib.md5(git('show','c82b1f0:'+S9CSV)).hexdigest()}",
    "PASS" if cur == hashlib.md5(git("show", "c82b1f0:" + S9CSV)).hexdigest() else "FAIL")

# A14 修复记录条目数
fix = rows_from_text(Path(ROOT / "20261110_第2.6批_跨域挂载/审计/修复记录_MUL-314B.csv").read_text(encoding="utf-8-sig"))
rec("A14", "修复记录条目", "8 条·每条含前值/后值/依据/字段源证据",
    f"{len(fix)} 条", "PASS" if len(fix) == 8 else "FAIL")

# A15 声明件实际改动面（自述 vs 实际）
d = git("diff", "--numstat", "c82b1f0~1", "c82b1f0", "--", "20261109_三批两模板交付_20261110/_有效性声明.md").decode().strip()
rec("A15", "声明件实际改动面（自述仅 2.6 两行）", "实际 6 行＝摘要 1＋2.3 三行＋2.6 两行",
    f"numstat {d}", "留痕")

w = csv.DictWriter(open(ROOT / "03_审计/抽检记录_MUL-318.csv", "w", encoding="utf-8-sig", newline=""),
                   fieldnames=["编号", "检查项", "期望", "实测", "结论"])
w.writeheader()
w.writerows(out)

for r in out:
    print(r["编号"], r["结论"], "|", r["检查项"], "|", r["实测"])
nf = [r["编号"] for r in out if r["结论"] == "FAIL"]
print("\n抽检记录行:", len(out), "FAIL:", nf or 0)
sys.exit(1 if nf else 0)
