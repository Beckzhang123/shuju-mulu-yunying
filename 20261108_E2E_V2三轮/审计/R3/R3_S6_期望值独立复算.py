# -*- coding: utf-8 -*-
"""E2E-V2 R3-S6 期望值独立复算（毕业轮 8 表 × 8 比对项）
无 V1 对照（V1 R3 链未达 S6，机械取证见断言脚本 L1c/L1d）→ 本站为契约断言站。
核心：建议文案 = f(置信度档位, 存量状态) 联合推导（V1 R2-S6 A12 缺陷不得复制）。
L2 单出口：只消费 S0 出口值，不自行复算。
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
PROD = f"{TASK}/产物/R3"
AUD = f"{TASK}/审计/R3"
ANCHOR = f"{REPO}/04_知识/平台四目录/业务对象20261105.xlsx"
CATALOG = f"{REPO}/04_知识/平台四目录/业务目录20261016.xlsx"
MOUNT = f"{REPO}/20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx"
STANDIN = f"{REPO}/20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv"
BASE_S5 = "42700df"
BASE_S34 = "1713ce4"
STANDIN_COMMIT = "fec24fd"

SCORE_INREG = 95
SCORE_NEW = 70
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


def advice(tier, stock, l4, extra=""):
    pre = "挂接至" if tier == TIER_AUTO else "复核确认后挂接至"
    tail = "既有 L4，待人工审批后批量执行" if stock == "沿用存量" else "新建候选，待数据 Owner 审批"
    return f"{pre}L4「{l4}」（{tail}{extra}）"


for rel in ["产物/R3/S5_L3匹配_财务管理.csv", "产物/R3/S34_L4归并表_财务管理.csv",
            "产物/R3/S12_画像_财务管理.csv", "产物/R3/R3_L1L2建议_财务管理.csv"]:
    d = git("diff", "--quiet", BASE_S5 if "S5_" in rel else BASE_S34, "--", f"20261108_E2E_V2三轮/{rel}")
    check(d.returncode == 0, "A0", f"输入基线零漂移：{rel}")

prof = list(csv.DictReader(open(f"{PROD}/S12_画像_财务管理.csv", encoding="utf-8-sig")))
s34 = list(csv.DictReader(open(f"{PROD}/S34_L4归并表_财务管理.csv", encoding="utf-8-sig")))
s5 = list(csv.DictReader(open(f"{PROD}/S5_L3匹配_财务管理.csv", encoding="utf-8-sig")))
batch = list(csv.DictReader(open(f"{TASK}/输入/R3_批清单.csv", encoding="utf-8-sig")))
BATCH = {(r["表英文名称"], r["数据库名"]): r for r in batch}
S34 = {(r["表英文名称"], r["数据库名"]): r for r in s34}
N = len(prof)
check(N == 8, "A1", f"N 现取 {N}")

L3T = {}
for r in s5:
    s = re.sub(r"^\s*\d+\s*表[：:]\s*", "", r["物理表（表名@库）"]).strip()
    for x in re.split(r"[、,，;；]", s):
        if "@" in x:
            t, db = [y.strip() for y in x.split("@")]
            L3T[(t, db)] = r["匹配结论L3对象"]
check(len(L3T) == N, "A2", f"S5 表级 L3 覆盖 {len(L3T)} == N")

wb = openpyxl.load_workbook(ANCHOR, read_only=True)
AR = [tuple("" if v is None else str(v).strip() for v in r)
      for r in wb["0"].iter_rows(min_row=2, values_only=True)]
wb.close()
ADJ = {a[6]: (a[0], a[2], a[4]) for a in AR if a[6]}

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

standin = {}
for r in csv.DictReader(open(STANDIN, encoding="utf-8-sig")):
    k = r["键(库,表)"]
    if "." in k:
        db, t = k.split(".", 1)
        standin[(t.strip(), db.strip())] = r

wb = openpyxl.load_workbook(MOUNT, read_only=True)
MS = {}
for s in ["高置信自动", "复核建议", "人工裁决"]:
    ws = wb[s]
    h = [str(x) for x in next(ws.iter_rows(values_only=True))]
    MS[s] = [dict(zip(h, [str(v).strip() if v is not None else "" for v in r]))
             for r in ws.iter_rows(values_only=True)]
wb.close()


def mount_pre(k):
    t, db = k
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


def mount_cands(k):
    t, db = k
    cs = []
    for s in ["高置信自动", "复核建议", "人工裁决"]:
        for r in MS[s]:
            if r["表名"].strip().lower() == t.lower() and r["库名"].strip().lower() == db.lower():
                c = r.get("候选L4") or r.get("涉及候选") or ""
                if c and c != "无":
                    cs.append(c)
    return cs


S0L2 = {r["数据库名"]: r["建议L2"] for r in
        csv.DictReader(open(f"{PROD}/R3_L1L2建议_财务管理.csv", encoding="utf-8-sig"))}

ROWS = []
for i, p in enumerate(prof, 1):
    t, db, cn = p["表英文名称"], p["数据库名"].strip(), p["表中文名称"]
    k = (t, db)
    s = S34[k]
    l4, l3 = s["归属候选L4"], L3T[k]
    adj = ADJ.get(l3, ("", "", ""))
    path = "/".join([x for x in (adj[0], adj[1], adj[2], l3) if x])
    l1l2 = "/".join([x for x in (adj[0], adj[1]) if x])
    stock = s["存量状态"]
    st = standin.get(k)
    human = st is not None
    score = SCORE_INREG if stock == "沿用存量" else SCORE_NEW
    paths = L4PATHS.get(l4, set())
    conflict = bool(stock == "沿用存量" and l1l2 and not any(l1l2 in x for x in paths))
    tier = TIER_AUTO if (score >= SCORE_INREG and not conflict) else TIER_REVIEW
    extra = "；挂接路径待人工确认" if conflict else ""
    adv = advice(tier, stock, l4, extra)
    l2 = adj[1]
    l2_ok = l2 == S0L2.get(db)

    role = "人工拍板（MUL-98 裁定键）" if human else "机器判定（链承接 S3-4/S5）"
    if human:
        src = (f"MUL-98 裁定正本 @{STANDIN_COMMIT}：裁定类型={st['裁定类型']}／裁定值={st['裁定值']}")
        concl = ("裁定值 == 机器判定（100% 采用，无静默改判）" if st["裁定值"] == l4
                 else f"裁定值「{st['裁定值']}」≠ 机器判定「{l4}」→ 以裁定值为准")
    else:
        src = "—（批内无裁定键，机器链承接 S3-4 归属与 S5 结论）"
        concl = "无裁定输入（机器判定即终值，待数据 Owner 审批）"
    pcons = ("冲突（在册路径不含 S5 锚定 L1/L2「%s」）→ 挂接路径待人工确认" % l1l2
             if conflict else
             ("一致（在册路径含 S5 锚定 L1/L2）" if stock == "沿用存量"
              else "不适用（新建 L4，路径按 S5 锚定登记）"))
    cands = mount_cands(k)
    if human and cands and l4 not in cands:
        inc = "裁定消解（MUL-98 裁定采本域候选，前方案候选被否决，不重复挂接）"
    elif l4 in cands:
        inc = "沿用不重复挂接（前方案候选一致）"
    else:
        inc = "增量升级（前方案未定论→本域链承接出实证候选）"

    ROWS.append({"序号": i, "库名": db, "表名": t, "表中文名": cn, "候选L4": l4,
                 "候选L4路径": path, "命中通道": "链承接（环节7 属性级归属）",
                 "分值": score, "置信度档位": tier, "建议": adv, "同名预检": mount_pre(k),
                 "存量状态": stock, "判定角色": role, "裁定来源": src, "路径一致性": pcons,
                 "增量处置": inc, "L2": l2, "S0出口L2": S0L2.get(db, ""),
                 "L2一致": "是" if l2_ok else "否",
                 "MUL98裁定值": st["裁定值"] if human else "—",
                 "MUL98裁定类型": st["裁定类型"] if human else "—"})

check(len(ROWS) == N, "A3", f"期望面 {len(ROWS)} 行 == N {N}")
n_human = sum(1 for r in ROWS if r["判定角色"].startswith("人工拍板"))
check(n_human == 3, "A4", f"MUL-98 批内命中 {n_human} 行（须为 3：付款用途1＋汇率1＋小规模1）")
check(any(r["S0出口L2"] for r in ROWS), "A5", "L2 单出口：S0 出口值装载")
bad_fn = [r for r in ROWS if r["建议"] != advice(
    r["置信度档位"], r["存量状态"], r["候选L4"],
    "；挂接路径待人工确认" if r["路径一致性"].startswith("冲突") else "")]
check(not bad_fn, "A6", f"建议文案 ∈ f(档位, 存量状态) 逐行可复算（不符 {len(bad_fn)}）")
cons = [r for r in ROWS if r["判定角色"].startswith("人工拍板")
        and ((r["MUL98裁定类型"] == "在册挂接") != (r["存量状态"] == "沿用存量"))]
check(not cons, "A7", f"裁定类型 ↔ 存量状态一致（违 {len(cons)}）")
diffv = [r for r in ROWS if r["判定角色"].startswith("人工拍板") and r["MUL98裁定值"] != r["候选L4"]]
check(not diffv, "A8", f"裁定值 vs 机器判定不一致 {len(diffv)} 行（无静默改判）")
check(not _BLOCKED, "A9", f"防回填硬闸：读取产物 S6_* 次数 = {len(_BLOCKED)}")

os.makedirs(AUD, exist_ok=True)
OUT = f"{AUD}/R3_S6_期望值独立复算.csv"
with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(ROWS[0].keys()))
    w.writeheader()
    w.writerows(ROWS)

with open(f"{AUD}/R3_S6_期望值复算_断言输出.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["断言号", "结果", "说明"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if c[1] == "FAIL"]
print(f"\n期望面断言 {len(CHECKS)}，FAIL {len(bad)}；人工拍板 {n_human}/3；md5={md5(OUT)[:8]}")
sys.exit(1 if bad else 0)
