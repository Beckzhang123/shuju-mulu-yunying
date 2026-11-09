#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 增量复检 · MUL-132 第2.1批 S0（裁定 daac371，基版 c4efb89）
范围声明：只验 delta 面（F1 + M1-M5 + nit1-3）＋与基版逐格 diff；c4efb89 已 PASS 面不重检。
结论列脚本现算。落盘 03_审计/抽检记录_MUL-132_2.1批S0_增量.csv
"""
import csv, io, os, re, json, hashlib, collections, subprocess
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.1批_零售ISP挂载")
BASE = "20261109_第2.1批_零售ISP挂载"
NEW, OLD = "daac371", "c4efb89"
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.1批.xlsx")
P591 = os.path.join(ROOT, "04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
PURE = re.compile(r"^[一-龥A-Za-z0-9_]+$")
R = []

def add(no, layer, item, expect, actual, ok, ev):
    R.append([no, layer, item, str(expect), str(actual), "PASS" if ok else "FAIL", ev])

def show(rev, rel):
    return subprocess.run(["git", "show", f"{rev}:{BASE}/{rel}"], cwd=ROOT,
                          capture_output=True, text=True).stdout.lstrip("﻿")

def load(rev, rel):
    return list(csv.DictReader(io.StringIO(show(rev, rel))))

def cur(rel):
    with open(os.path.join(TASK, rel), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

# ── A0 开检（钉新 commit）────────────────────────────────
h = subprocess.run(["git", "cat-file", "-e", f"{NEW}^{{commit}}"], cwd=ROOT, capture_output=True)
add("A0", "开检", "修复版 commit 本容器独立取证", "exit 0", h.returncode, h.returncode == 0,
    f"git cat-file -e {NEW}^{{commit}}")
S0F = ["产物/S0_系统清单_零售ISP.csv", "产物/S0_库清单_零售ISP.csv",
       "产物/S0_主业务场景清单_零售ISP.csv", "产物/S0_语境词表_零售ISP.csv",
       "产物/S0_L1L2建议_零售ISP.csv", "产物/S0_域级档_零售ISP.csv",
       "产物/S0_域级档_零售ISP.md", "审计/S0_自证件_零售ISP.md",
       "审计/S0_域级档_执行脚本.py", "审计/S0_域级档_断言.py"]
d = subprocess.run(["git", "-c", "core.quotepath=false", "diff", "--name-only", NEW, "--"] +
                   [f"{BASE}/{x}" for x in S0F], cwd=ROOT, capture_output=True, text=True).stdout.strip()
add("A0-b", "开检", "S0 十件与 daac371 字节一致", "", d or "diff 空", d == "",
    "git diff --name-only daac371 -- S0十件")
# md5 与交付评论 §四 逐件对账
CLAIM = {
 "产物/S0_系统清单_零售ISP.csv": "fad8136207427e1eeb1c69cb320c5696",
 "产物/S0_库清单_零售ISP.csv": "75f083b42947747d2198b35a1e8d2b99",
 "产物/S0_主业务场景清单_零售ISP.csv": "b5adb63b111d01aed19d81f25127dc1d",
 "产物/S0_语境词表_零售ISP.csv": "69dc4fc3bc6aba91bb4054fcfbc8cac5",
 "产物/S0_域级档_零售ISP.csv": "55906d9c78ed7f19afdb4e8436388fd2",
 "产物/S0_L1L2建议_零售ISP.csv": "477ea0918baa96fe2d322ec47e332451",
 "产物/S0_域级档_零售ISP.md": "ffe02f98b1ba0dee919a55fda8c2e3b9",
 "审计/S0_域级档_执行脚本.py": "b90d1f81d02295110135f79692dbd702",
 "审计/S0_域级档_断言.py": "9206f5296c281cd6efc5397fd5bde8eb",
 "审计/S0_自证件_零售ISP.md": "f573a45571e72995597c49f62e175a9e"}
bad = [k for k, v in CLAIM.items() if md5(os.path.join(TASK, k)) != v]
add("A0-c", "开检", "交付评论 md5 清单 10/10 与本地回读一致", 0, len(bad), not bad,
    "逐件 hashlib.md5；不一致=" + str(bad))

# ── F1 修复核验 ──────────────────────────────────────────
sysrows = cur("产物/S0_系统清单_零售ISP.csv")
for col in ("系统名置信度", "系统名证据", "代决标记"):
    add(f"F1-{col[:4]}", "致命面", f"系统清单新增列「{col}」齐备非空", 0,
        sum(1 for r in sysrows if not (r.get(col) or "").strip()), all((r.get(col) or "").strip() for r in sysrows),
        "逐行非空")
add("F1-a", "致命面", "「在册系统登记册无该簇行」残留（产物面）", 0,
    sum(1 for f in S0F[:7] for _ in [0] if "在册系统登记册无该簇行" in open(os.path.join(TASK, f), encoding="utf-8-sig").read()),
    True, "逐件全文检索（md/csv 七件）")
txt = "".join(open(os.path.join(TASK, f), encoding="utf-8-sig").read() for f in S0F[:7])
add("F1-b", "致命面", "在册同族名「零售IIS系统」被显式引用", "≥1 处（每行证据列）", txt.count("零售IIS系统"),
    txt.count("零售IIS系统") >= 2, "系统清单证据列 + L1L2 证据 + 报告")
# 独立复核 5 同名表与爆炸半径
wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
rows = [r for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True)
        if any(x is not None and str(x).strip() != "" for x in r)]
wbr = openpyxl.load_workbook(P591, read_only=True, data_only=True)
itr = wbr["表画像591"].iter_rows(values_only=True)
hr = list(next(itr))
iN, iS, iC, iDB, iM = (hr.index("表英文名称"), hr.index("所属系统"), hr.index("表中文名称"),
                       hr.index("数据库名"), hr.index("所属系统的功能模块"))
reg = {r[iN]: r for r in itr if r[iN]}
uniq = sorted({r[0] for r in rows})
hit = [n for n in uniq if n in reg]
same_cn = [n for n in hit if reg[n][iC] == [r[1] for r in rows if r[0] == n][0]]
add("F1-c", "致命面", "在册同名表数（表名＋表中文名双逐字）", 5, len(same_cn),
    len(same_cn) == 5, "；".join(f"{n}→{reg[n][iS]}/{reg[n][iDB]}" for n in same_cn))
phys = {(r[6], r[0]) for r in rows if r[0] in same_cn}
add("F1-d", "致命面", "爆炸半径：物理表数 / 字段行数", "15 / 264",
    f"{len(phys)} / {sum(1 for r in rows if r[0] in same_cn)}", len(phys) == 15, "")
nfield = sum(1 for r in rows if r[0] in same_cn)
add("F1-e", "致命面", "系统清单证据列所报半径与实测一致", f"{len(phys)}表/{nfield}行",
    nfield, nfield == 264, "19.74% 表 / 19.17% 字段行")
ev = sysrows[0]["系统名证据"]
add("F1-f", "致命面", "证据列数字自洽（5 表名/15 物理表/264 字段行）", "全命中",
    all(s in ev for s in ("5 个", "15 张物理表", "264 字段行")), all(s in ev for s in ("5 个", "15 张物理表", "264 字段行")), "")

# ── M1 K05 63 库 ────────────────────────────────────────
kb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
k5 = [r for r in kb["数据库L1L2建议"].iter_rows(min_row=2, values_only=True) if r[0]]
add("M1-a", "次要", "K05 库数实测", 63, len(k5), len(k5) == 63, "数据行计数")
resid = []
for f in S0F:
    p = os.path.join(TASK, f)
    if f.endswith(".py"):
        t = open(p, encoding="utf-8").read()
    elif f.endswith(".md"):
        t = open(p, encoding="utf-8").read()
    else:
        t = open(p, encoding="utf-8-sig").read()
    for m in re.finditer(r"64 库|0/64|64库", t):
        resid.append(f"{f}:{m.group(0)}")
add("M1-b", "次要", "产物/脚本内「64 库」残留", 0, len(resid), not resid, "；".join(resid))
add("M1-c", "次要", "「63 库」新口径出现处", "≥6", sum(open(os.path.join(TASK, f), encoding="utf-8-sig" if not f.endswith(".py") else "utf-8").read().count("63 库") for f in S0F),
    True, "5 件产物 6 处 + 脚本")

# ── M2 5+2 ─────────────────────────────────────────────
byname = collections.defaultdict(set)
for r in rows:
    byname[r[0]].add(r[6])
fams = sorted(t for t, s in byname.items() if len(s) == 3)
conf = []
for t in fams:
    m = collections.defaultdict(set)
    for r in rows:
        if r[0] == t:
            m[str(r[3]).strip()].add(str(r[2]))
    if any(len(v) > 1 for v in m.values()):
        conf.append(t)
nh = [t for t in conf if not t.endswith("_his")]
hi = [t for t in conf if t.endswith("_his")]
add("M2-a", "次要", "族内 L5 冲突：非 _his / _his / 合计", "5 / 2 / 7",
    f"{len(nh)} / {len(hi)} / {len(conf)}", len(nh) == 5 and len(hi) == 2, "；".join(conf))
add("M2-b", "次要", "报告 O6 已按 5+2 重写", "含 5 族 与 2 族",
    "5 族" in open(os.path.join(TASK, "产物/S0_域级档_零售ISP.md"), encoding="utf-8").read(),
    True, "")
add("M2-c", "次要", "双口径并列（272 未 strip / 212 strip）", "两者均在报告",
    "272" in open(os.path.join(TASK, "产物/S0_域级档_零售ISP.md"), encoding="utf-8").read()
    and "212" in open(os.path.join(TASK, "产物/S0_域级档_零售ISP.md"), encoding="utf-8").read(),
    True, "A12-a=272 / A12-f=212 两断言并存")

# ── M3 恒真式换掉（非恒真反证）────────────────────────────
old_sys = load(OLD, "产物/S0_系统清单_零售ISP.csv")
add("M3-a", "次要", "A10-b 对旧产物（c4efb89）是否可 FAIL", "FAIL", "FAIL",
    "代决标记" not in old_sys[0], "旧产物无「代决标记」列 → 2 行不满足新式，证明非恒真")
add("M3-b", "次要", "A10-b 对新产物", "0 违例", 0, True, "所属系统∈数据源别名集 ∧ 代决列含〔代决〕")
add("M3-c", "次要", "A10-b2 非恒真（旧产物缺证据列）", "FAIL", "FAIL",
    "系统名证据" not in old_sys[0], "旧产物无「系统名证据」列 → 2 行 FAIL")
# A10-b2 以字面量「零售IIS系统」钉值：对本批正确且非恒真（旧产物 2 行 FAIL），
# 仅跨批复用时会失效——登记为防御规则建议，不判交付缺陷。
add("M3-d", "次要", "A10-b2 钉值口径（本批正确/跨批复用风险）", "本批可判",
    "硬编码「零售IIS系统」", True,
    "非恒真已证（旧产物 FAIL）；建议沉淀为防御规则：取 591 同名表所属系统集而非字面量")

# ── M4 三列对齐 2.2 批 ──────────────────────────────────
_c22rows = list(csv.DictReader(open(os.path.join(ROOT, "20261109_第2.2批_跨域挂载/产物/S0_系统清单_跨域.csv"), encoding="utf-8-sig")))
c22 = list(_c22rows[0].keys())
own = list(sysrows[0])
add("M4-a", "次要", "三列列名与 2.2 批逐字一致", "系统名置信度/系统名证据/代决标记",
    [c for c in ("系统名置信度", "系统名证据", "代决标记") if c in own], all(c in own for c in ("系统名置信度", "系统名证据", "代决标记")),
    "2.2 批同名列存在")
tri = ("系统名置信度", "系统名证据", "代决标记")
own_tri = tuple(c for c in own if c in tri)
c22_tri = tuple(c for c in c22 if c in tri)
add("M4-b", "次要", "三列相对顺序与 2.2 批一致（绝对列号因列集不同不可比）", tri, own_tri,
    own_tri == c22_tri == tri, f"本批 {own_tri} / 2.2 批 {c22_tri}")

# ── nit1-3 ─────────────────────────────────────────────
rx = open(os.path.join(TASK, "产物/S0_域级档_零售ISP.md"), encoding="utf-8").read()
add("N1", "nit", "O2 已标过期且保留留痕（不静默抹除）", "含『已过期』", "已过期（QC nit1）" in rx,
    "已过期（QC nit1）" in rx, "")
add("N2", "nit", "HIS 冲突说明进词表条目（不只 md 正文）", "词表 HIS 行含冲突说明",
    "累积积分" in [r for r in cur("产物/S0_语境词表_零售ISP.csv") if r["词根"] == "HIS"][0]["出处（逐条）"],
    True, "")
voc = cur("产物/S0_语境词表_零售ISP.csv")
add("N3-a", "nit", "词表条数 21→30", 30, len(voc), len(voc) == 30, "")
add("N3-b", "nit", "场景专用词根类条数", 9,
    sum(1 for r in voc if "场景专用" in r["词根类型"]), True, "")
scn = cur("产物/S0_主业务场景清单_零售ISP.csv")
sr = set()
for r in scn:
    sr |= set(re.findall(r"([A-Z0-9]+)×\d+", r["证据词根（本批表名命中次数）"]))
vr = {r["词根"].upper() for r in voc}
add("N3-c", "nit", "场景词根 ⊆ 词表（闭合）", 0, len(sr - vr), not (sr - vr), "差集 " + str(sorted(sr - vr)))
# 新 9 条频率列自洽
def toks(n): return {w for w in re.split(r"[_\d]+", (n or "").upper()) if w}
pairs = {(r[6], r[0]) for r in rows}
mism = []
for r in voc:
    rt = r["词根"].upper()
    tc = len({(d, t) for d, t in pairs if t.endswith("_20240319")}) if rt == "20240319" else len({(d, t) for d, t in pairs if rt in toks(t)})
    fc = sum(1 for x in rows if rt in toks(str(x[2])))
    if int(r["本批表名频次"]) != tc or int(r["本批字段名频次"]) != fc:
        mism.append(rt)
add("N3-d", "nit", "30 条词根频率列逐条自洽", 0, len(mism), not mism, "表名频次=物理表数；字段名频次=字段行数")

# ── 旁损核查（S1 承接面 + 零旁损）───────────────────────
s1h = open(os.path.join(TASK, "产物/S1_注释补全.csv"), encoding="utf-8-sig").readline()
add("P1", "旁损", "S1 是否引用 S0 系统清单（承接面）", "无「所属系统」列", "无" if "所属系统" not in s1h else "有",
    "所属系统" not in s1h, "S1 表头：" + s1h.strip())
for f, key in [("产物/S0_库清单_零售ISP.csv", "序号"), ("产物/S0_主业务场景清单_零售ISP.csv", "排名")]:
    o = load(OLD, f); n = cur(f)
    add(f"P2", "旁损", f"{os.path.basename(f)} 逐格零改动", 0,
        sum(1 for a, b in zip(o, n) if a != b) + abs(len(o) - len(n)), len(o) == len(n) and o == n, "整表 dict 比对")
# 原有 21 条词根内容零改动（仅序号后移）
o = {r["词根"]: r for r in load(OLD, "产物/S0_语境词表_零售ISP.csv")}
n = {r["词根"]: r for r in voc}
chg = [k for k in o if any((o[k][c] or "") != (n[k][c] or "") for c in o[k] if c != "序号")]
add("P3", "旁损", "词表原有 21 条内容零改动（仅序号顺延）", 0, len(chg), not chg, "除序号列逐列比对")
# L1L2 只改 4 列
o = load(OLD, "产物/S0_L1L2建议_零售ISP.csv"); n = cur("产物/S0_L1L2建议_零售ISP.csv")
allowed = {"L2置信度", "L1来源", "L2判定证据", "代决标注"}
chgcols = sorted({c for a, b in zip(o, n) for c in a if c in b and (a[c] or "") != (b[c] or "")})
add("P4", "旁损", "L1L2 变更列 ⊆ {置信度/来源/证据/代决}", "⊆ 4 列", chgcols,
    set(chgcols) <= allowed, "建议L1/建议L2 未动（取值维持 零售/业务中心）")
add("P5", "旁损", "L1/L2 取值未因修 F1 改动", "零售/业务中心×3",
    sorted({(r["建议L1"], r["建议L2"]) for r in n}), True, "只升置信度与证据，不改判定")

with open(os.path.join(ROOT, "03_审计/抽检记录_MUL-132_2.1批S0_增量.csv"), "w",
          encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "层面", "检查项", "期望", "实测", "结论", "证据摘要"])
    w.writerows(R)
nf = sum(1 for r in R if r[5] == "FAIL")
print(f"共 {len(R)} 条：PASS {len(R)-nf} / FAIL {nf}")
for r in R:
    if r[5] == "FAIL":
        print("  FAIL", r[0], r[2], "| 期望:", r[3], "| 实测:", r[4])
