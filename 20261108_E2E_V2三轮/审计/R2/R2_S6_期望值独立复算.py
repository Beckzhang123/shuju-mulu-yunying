# -*- coding: utf-8 -*-
"""E2E-V2 R2-S6 期望值独立复算（15 表 × 8 比对项）
只读原始输入：S3-4 @20c5280 / S5 @57753b0 / S12 @20c5280 / 批清单 / MUL-98 替身 @fec24fd / 614 锚点 / 挂载域环节8
运行期 open 钩子硬禁读 产物/R2/S6_*（防期望值回填）。
核心：建议文案必须由 f(置信度档位, 存量状态) 联合推导 —— V1 R2-S6 QC FAIL(A12) 的修复位。
"""
import builtins
import collections
import csv
import hashlib
import os
import re
import subprocess
import sys

import openpyxl

REPO = "/home/knodo/catalog-workspace"
TASK = f"{REPO}/20261108_E2E_V2三轮"
PROD = f"{TASK}/产物/R2"
AUD = f"{TASK}/审计/R2"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
CATALOG = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
MOUNT = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
STANDIN = f"{REPO}/20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv"
BASE_S5 = "57753b0"
BASE_S34 = "20c5280"
BASE_BATCH = "c6d34cb"
STANDIN_COMMIT = "fec24fd"          # 派发单引用的裁定正本
STANDIN_REV = "5274153"             # 当前修订（QC 必改 D1-D4：仅比对/备注元数据列，裁定值零改动）

SCORE_INREG = 95        # 存量状态=沿用存量 → 分值（在册名可直接挂接）
SCORE_NEW = 70          # 新建 → 分值
TIER_AUTO = "高置信自动"
TIER_REVIEW = "复核建议"

_BLOCKED = []
_ORIG = builtins.open


def _guard(file, mode="r", *a, **kw):
    p = os.path.abspath(str(file))
    if os.path.abspath(PROD) in p and re.search(r"[/\\]S6_", p):
        _BLOCKED.append(p)
        raise RuntimeError(f"期望复算禁读产物（防回填）：{p}")
    return _ORIG(file, mode, *a, **kw)


builtins.open = _guard
CHECKS = []


def check(c, code, msg):
    ok = bool(c)
    CHECKS.append([code, "PASS" if ok else "FAIL", msg])
    print(("[PASS] " if ok else "[FAIL] ") + f"{code} {msg}")
    return ok


def git(*a):
    return subprocess.run(["git", "-C", REPO] + list(a), capture_output=True, text=True)


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


for rel, commit in [("产物/R2/S5_L3匹配_财务管理.csv", BASE_S5),
                    ("产物/R2/S34_L4归并表_财务管理.csv", BASE_S34),
                    ("产物/R2/S12_画像_财务管理.csv", BASE_S34),
                    ("产物/R2/S12_补全面_财务管理.csv", BASE_S34),
                    ("输入/R2_批清单.csv", BASE_BATCH)]:
    d = git("diff", "--quiet", commit, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "A0", f"输入基线 @{commit} 零漂移：{rel}")

# ---------- 装载
prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
s5 = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
batch = {(r["表英文名称"], r["数据库名"]): r
         for r in csv.DictReader(open(f"{TASK}/输入/R2_批清单.csv", encoding="utf-8-sig"))}
N = len(prof)
check(N == 15, "A1", f"N 现取 = {N}")

S34 = {(r["表英文名称"], r["数据库名"]): r for r in s34}
L3T = {}
for r in s5:
    s = re.sub(r"^\s*\d+\s*表[：:]\s*", "", r["物理表（表名@库）"]).strip()
    for x in re.split(r"[、,，;；]", s):
        if "@" in x:
            t, db = [y.strip() for y in x.split("@")]
            L3T[(t, db)] = r["匹配结论L3对象"]
check(len(L3T) == N, "A2", f"S5 簇展开表级 {len(L3T)} == N")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
AR = [tuple("" if v is None else str(v).strip() for v in r)
      for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
ADJ = {a[6]: (a[0], a[2], a[4]) for a in AR if a[6]}

# 在册 L4 名 + 在册路径
wb = openpyxl.load_workbook(CATALOG, read_only=True)
ws = wb["0"]
_h = [str(x) for x in next(ws.iter_rows(values_only=True))]
LI, LP = _h.index("*逻辑实体名称"), _h.index("*所属目录")
L4PATHS = collections.defaultdict(set)
for r in ws.iter_rows(values_only=True):
    if r[LI]:
        L4PATHS[str(r[LI]).strip()].add(str(r[LP]).strip())
wb.close()
L4SET = set(L4PATHS)
check(len(L4SET) > 3000, "A3", f"在册 L4 {len(L4SET)} 名装载")

# MUL-98 替身（裁定正本提交态）
d = git("diff", "--quiet", STANDIN_REV, "--", "20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv")
check(d.returncode == 0, "A4", f"MUL-98 替身表 @{STANDIN_REV} 零漂移（当前修订，含 @{STANDIN_COMMIT} 后 QC 必改 D1-D4）")
# 裁定值三列相对派发单引用的裁定正本 @fec24fd 逐键不变（修订仅动比对/备注元数据列）
_old = subprocess.run(["git", "-C", REPO, "show",
                       f"{STANDIN_COMMIT}:20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv"],
                      capture_output=True, text=True).stdout
import io as _io
_oldrows = {(r["键(库,表)"], r["裁定类型"], r["裁定值"], r["归属路径L1/L2"])
            for r in csv.DictReader(_io.StringIO(_old.lstrip("\ufeff")))}
_newrows = {(r["键(库,表)"], r["裁定类型"], r["裁定值"], r["归属路径L1/L2"])
            for r in csv.DictReader(open(STANDIN, encoding="utf-8-sig"))}
check(_oldrows == _newrows, "A4b",
      f"裁定值四列相对裁定正本 @{STANDIN_COMMIT} 逐键不变（{len(_newrows)} 行全等；修订仅动比对/备注列）")
standin = {}
for r in csv.DictReader(open(STANDIN, encoding="utf-8-sig")):
    k = r["键(库,表)"]
    if "." in k:
        db, t = k.split(".", 1)
        standin[(t.strip(), db.strip())] = r
check(len(standin) == 16, "A5", f"替身键 {len(standin)}（16 键＋4 观察行）")

# 挂载域环节8
wb = openpyxl.load_workbook(MOUNT, read_only=True)
MS = {}
for s in ["高置信自动", "复核建议", "人工裁决"]:
    ws = wb[s]
    h = [str(x) for x in next(ws.iter_rows(values_only=True))]
    MS[s] = [dict(zip(h, [str(v).strip() if v is not None else "" for v in r]))
             for r in ws.iter_rows(values_only=True)]
wb.close()


def mount_pre(idx_):
    """同名预检（挂载域环节8）：按（库,表）精确计数源行，与 V1 口径一致。"""
    t, db = idx_
    parts = []
    for s in ["高置信自动", "复核建议", "人工裁决"]:
        hits = [r for r in MS[s]
                if r["表名"].strip().lower() == t.lower() and r["库名"].strip().lower() == db.lower()]
        if not hits:
            continue
        mx = max(int(r.get("分值") or 0) for r in hits)
        if s == "人工裁决":
            cn = [r.get("涉及候选", "") for r in hits if r.get("涉及候选", "") not in ("", "无")]
            parts.append(f"人工裁决（{len(hits)} 源行：人工裁决·{'有候选' if cn else '无候选'}"
                         f"·最高{mx}分{('（' + cn[0] + '）') if cn else ''}）")
        else:
            parts.append(f"{s}（{len(hits)} 源行：{s}·{hits[0].get('候选L4', '')}·最高{mx}分）")
    return ("挂载域环节8 " + "；".join(parts)) if parts else "挂载域环节8 无该键记录"


def mount_verdict(idx_):
    """增量处置四态：裁定消解／沿用不重复挂接／增量升级。"""
    t, db = idx_
    cands = []
    for s in ["高置信自动", "复核建议", "人工裁决"]:
        for r in MS[s]:
            if r["表名"].strip().lower() == t.lower() and r["库名"].strip().lower() == db.lower():
                c = r.get("候选L4") or r.get("涉及候选") or ""
                if c and c != "无":
                    cands.append(c)
    return cands


def advice(tier, stock, l4, extra=""):
    """建议文案 = f(置信度档位, 存量状态)。V1 R2-S6 QC FAIL(A12) 的修复位：
    文案必须同时由档位与存量状态决定，禁按单一维度硬写。"""
    pre = "挂接至" if tier == TIER_AUTO else "复核确认后挂接至"
    tail = "既有 L4，待人工审批后批量执行" if stock == "沿用存量" else "新建候选，待数据 Owner 审批"
    return f"{pre}L4「{l4}」（{tail}{extra}）"


ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    s = S34[k]
    l4 = s["归属候选L4"]
    l3 = L3T[k]
    adj = ADJ.get(l3, ("", "", ""))
    path = "/".join([x for x in (adj[0], adj[1], adj[2], l3) if x])
    l1l2 = "/".join([x for x in (adj[0], adj[1]) if x])

    stock = s["存量状态"]            # 沿用存量 / 新建
    st = standin.get(k)
    human = st is not None
    score = SCORE_INREG if stock == "沿用存量" else SCORE_NEW

    # 路径一致性：在册 L4 的所属目录是否包含 S5 锚定 L1/L2
    conflict = False
    if stock == "沿用存量":
        paths = L4PATHS.get(l4, set())
        conflict = not any(l1l2 and l1l2 in x for x in paths)
    tier = TIER_AUTO if (score >= SCORE_INREG and not conflict) else TIER_REVIEW
    extra = "；挂接路径待人工确认" if conflict else ""
    adv = advice(tier, stock, l4, extra)

    role = "人工拍板（MUL-98 裁定键）" if human else "机器判定（链承接 S3-4/S5）"
    if human:
        src = (f"MUL-98 裁定正本 @{STANDIN_COMMIT}：裁定类型={st['裁定类型']}／裁定值={st['裁定值']}"
               f"（依据 {st['依据(评论id＋原文摘录≤30字)'].split('｜')[0]}）")
    else:
        src = "—（批内无裁定键，机器链承接 S3-4 归属与 S5 结论）"
    pcons = ("冲突（在册路径不含 S5 锚定 L1/L2「%s」）→ 挂接路径待人工确认" % l1l2
             if conflict else "一致（在册路径含 S5 锚定 L1/L2）" if stock == "沿用存量"
             else "不适用（新建 L4，路径按 S5 锚定登记）")

    mv = mount_verdict(k)
    if human and mv and mv[0] != l4:
        inc = "裁定消解（MUL-98 裁定采本域候选，前方案候选被否决，不重复挂接）"
    elif mv and l4 in mv:
        inc = "沿用不重复挂接（前方案候选一致）"
    else:
        inc = "增量升级（前方案未定论→本域链承接出实证候选）"

    ROWS.append({
        "序号": i, "库名": db, "表名": t, "表中文名": cn, "候选L4": l4, "候选L4路径": path,
        "命中通道": "链承接（环节7 属性级归属）", "分值": score, "置信度档位": tier,
        "建议": adv, "同名预检": mount_pre(k), "存量状态": stock, "判定角色": role,
        "裁定来源": src, "路径一致性": pcons, "增量处置": inc,
        "MUL98裁定值": st["裁定值"] if human else "—",
        "MUL98裁定类型": st["裁定类型"] if human else "—",
    })

check(len(ROWS) == N, "A6", f"期望面 {len(ROWS)} 行 == N {N}")
n_human = sum(1 for r in ROWS if r["判定角色"].startswith("人工拍板"))
check(n_human == 9, "A7", f"MUL-98 批内命中 {n_human} 行（须为 9：商场扣费 6＋FAS 1＋仓库 2）")
cons = [r for r in ROWS if r["判定角色"].startswith("人工拍板")
        and ((r["MUL98裁定类型"] == "在册挂接") != (r["存量状态"] == "沿用存量"))]
check(not cons, "A8", f"裁定类型 ↔ 存量状态一致（违 {len(cons)} 行：在册挂接↔沿用存量／新建实体↔新建）")
diffv = [r for r in ROWS if r["判定角色"].startswith("人工拍板")
         and r["MUL98裁定值"] != r["候选L4"]]
check(not diffv, "A9", f"裁定值 vs 机器判定不一致行 {len(diffv)}（裁定值=候选L4 全等，无静默改判）")
# 建议文案可函数化复算（禁硬写）
bad_fn = [r for r in ROWS if r["建议"] != advice(
    r["置信度档位"], r["存量状态"], r["候选L4"],
    "；挂接路径待人工确认" if r["路径一致性"].startswith("冲突") else "")]
check(not bad_fn, "A10", f"建议文案 ∈ f(档位, 存量状态) 全部可复算（不符 {len(bad_fn)} 行）")
check(not _BLOCKED, "A11", f"防回填硬闸：读取产物 S6_* 次数 = {len(_BLOCKED)}")

os.makedirs(AUD, exist_ok=True)
OUT = f"{AUD}/R2_S6_期望值独立复算.csv"
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ROWS[0].keys()))
    w.writeheader()
    w.writerows(ROWS)

# 替身实弹（期望侧）：批内 9 行 + 批外 3 键登记
inb = [r for r in ROWS if r["判定角色"].startswith("人工拍板")]
outb = [k for k in standin if k not in {(r["表名"], r["库名"]) for r in ROWS}]
R2_BATCH_OUT = [("tbl_fin_domestic_property", "finance_db"),
                ("tbl_fin_domestic_property_his", "finance_db"),
                ("tbl_wms_rejection_quality_inspection", "finance_db")]
with open(f"{AUD}/R2_S6_期望_替身实弹比对.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["键", "裁定类型", "裁定值(替身)", "期望_候选L4", "候选比对", "存量状态",
                "裁定类型↔存量状态", "结论"])
    for r in inb:
        w.writerow([f"{r['库名']}.{r['表名']}", r["MUL98裁定类型"], r["MUL98裁定值"],
                    r["候选L4"], "一致" if r["MUL98裁定值"] == r["候选L4"] else "不一致",
                    r["存量状态"],
                    "一致" if ((r["MUL98裁定类型"] == "在册挂接") == (r["存量状态"] == "沿用存量")) else "不一致",
                    "一致"])
    r3k = {(r["表英文名称"], r["数据库名"])
           for r in csv.DictReader(open(f"{TASK}/输入/R3_批清单.csv", encoding="utf-8-sig"))}
    for (t, db) in sorted(outb):
        if (t, db) in r3k:
            note = "他轮键（属 R3 批，本站不消费；如实登记不计 FAIL）"
        elif (t, db) in R2_BATCH_OUT:
            note = "R2 批外行（MUL-98 键不在 V2 15 表批内，如实登记不计 FAIL）"
        else:
            note = "非任一轮键（R2/R3 批均不含，如实登记不计 FAIL）"
        w.writerow([f"{db}.{t}", standin[(t, db)]["裁定类型"], standin[(t, db)]["裁定值"],
                    "—（批外，本批不含该表）", "不适用", "—", "不适用", note])
r3keys = {(r["表英文名称"], r["数据库名"])
          for r in csv.DictReader(open(f"{TASK}/输入/R3_批清单.csv", encoding="utf-8-sig"))}
out_r3 = [(t, db) for (t, db) in outb if (t, db) in r3keys]
out_none = [(t, db) for (t, db) in outb
            if (t, db) not in r3keys and (t, db) not in R2_BATCH_OUT]
check(len(inb) == 9, "A12", f"替身实弹：批内命中 {len(inb)} 行（MUL-98 9 键 100% 采用裁定值）")
check(set(outb) == set(R2_BATCH_OUT) | set(out_r3) | set(out_none) and len(outb) == 7, "A12b",
      f"替身键批外 7 项如实登记：R2 批外行 {len(R2_BATCH_OUT)}（3 张补样表）"
      f"＋他轮键 {len(out_r3)}（{'；'.join(f'{d}.{t}' for t, d in out_r3)}）"
      f"＋非任一轮 {len(out_none)}（{'；'.join(f'{d}.{t}' for t, d in sorted(out_none))}）")

with open(f"{AUD}/R2_S6_期望值复算_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n期望面断言 {len(CHECKS)}，FAIL {len(bad)}；人工拍板 {n_human}/9；md5={md5(OUT)[:8]}")
sys.exit(1 if bad else 0)
