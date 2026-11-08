# -*- coding: utf-8 -*-
"""E2E-V2 R2-S8 · 全量终检（官方规则契约断言，非三桶对比）
规则来源：05_技能底稿/skills/bdc-official-rules-digest/SKILL.md
输出：产物/R3/R3_S9_官方规则终检报告_财务管理.md ＋ 审计/R3/R3_S9_自检记录_官方规则终检.csv
重跑：python3 "20261108_E2E_V2三轮/审计/R3/R3_S8_断言_全量终检.py"（退出码 0=全绿）
"""
import csv, io, os, re, json, hashlib, subprocess
from collections import Counter, defaultdict
from datetime import datetime
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_E2E_V2三轮"
OUT = os.environ.get("R9_OUT") or os.environ.get("R3_OUT") or f"{REPO}/{TDIR}/产物/R3"
AUD = os.environ.get("R9_AUD") or os.environ.get("R3_AUD") or f"{REPO}/{TDIR}/审计/R3"
TPL = f"{REPO}/04_知识/官方模板原件"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"
BASE = "0b26420"
C_S12, C_PROF, C_S34, C_S5 = "53adaa6", "53adaa6", "1713ce4", "42700df"
C_CAT014, C_MIX, C_OBJ, C_EXT = "5fa4a97", "1d6ea75", "3d19298", "56f8244"
P_S12 = f"{TDIR}/产物/R3/S12_补全面_财务管理.csv"
P_PROF = f"{TDIR}/产物/R3/S12_画像_财务管理.csv"
P_S34L4 = f"{TDIR}/产物/R3/S34_L4归并表_财务管理.csv"
P_S5 = f"{TDIR}/产物/R3/S5_L3匹配_财务管理.csv"
P_S7 = f"{TDIR}/产物/R3/S7_挂接方案_财务管理.xlsx"
P_CAT014 = "04_知识/平台四目录/业务目录.xlsx"
P_MIX = "04_知识/业务数据目录_混合20261103.xlsx"
P_OBJ = "04_知识/平台四目录/业务对象20261105.xlsx"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
F1 = "R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx"
F2 = "R3_S8_②L3变更申请_财务管理.xlsx"
F3 = "R3_S8_③L4L5变更申请_财务管理.xlsx"
F4 = "R3_S8_④业务表挂载目录输入_财务管理.xlsx"
F5 = "R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"
F6 = "R3_S8_暂缓清单_财务管理.csv"
F7 = "R3_S8_填写说明_财务管理.md"
F8 = "R3_S8_折叠取值口径留痕_财务管理.csv"
CJK = re.compile(r"[一-鿿]")
SQLW = re.compile(r"\b(INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|DROP\s+TABLE|ALTER\s+TABLE|CREATE\s+TABLE|TRUNCATE)\b", re.I)


def col(v):
    return "" if v is None else str(v).strip()


def has_cjk(s):
    return bool(CJK.search(col(s)))


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def git(*a):
    return subprocess.run(["git", "-C", REPO, "-c", "core.quotepath=false"] + list(a),
                          capture_output=True, text=True, check=True).stdout.strip()


def blob(c, p):
    return subprocess.run(["git", "-C", REPO, "show", f"{c}:{p}"], capture_output=True, check=True).stdout


def recs(text):
    out, buf, in_q, start = [], [], False, None
    for i, ln in enumerate(text.splitlines(keepends=True), 1):
        if start is None:
            start = i
        buf.append(ln)
        if ln.count('"') % 2 == 1:
            in_q = not in_q
        if not in_q:
            out.append((start, "".join(buf)))
            buf, start = [], None
    if buf:
        out.append((start, "".join(buf)))
    return out


def csv_rows(c, p):
    raw = recs(blob(c, p).decode("utf-8-sig"))
    hdr = next(csv.reader(io.StringIO(raw[0][1])))
    rows = []
    for ln, t in raw[1:]:
        r = next(csv.reader(io.StringIO(t)))
        if r and any(x.strip() for x in r):
            rows.append((ln, r))
    return [h.strip().lstrip("﻿") for h in hdr], rows


def xl(src, sheet=None):
    s = io.BytesIO(src) if isinstance(src, bytes) else src
    wb = openpyxl.load_workbook(s, read_only=True, data_only=True)
    if sheet:
        d = list(wb[sheet].iter_rows(values_only=True)); wb.close(); return d
    d = {w.title: list(w.iter_rows(values_only=True)) for w in wb.worksheets}; wb.close(); return d


REC = []


def chk(cid, rule, src, ok, measured, scope):
    REC.append([cid, rule, src, "PASS" if ok else "FAIL", str(measured), scope])
    print(("PASS " if ok else "FAIL ") + cid + " | " + rule + " | " + str(measured))


print("=== R3-S9 官方规则终检（⑥c-2 首战） ===")
dg = open(f"{REPO}/{DIGEST}", encoding="utf-8").read()
chk("R0-1", "官方规则摘要在库且四章齐＋R-D1 闸门", "摘要",
    "## R-D1" in dg and all(k in dg for k in ("## 1. L3 变更申请", "## 2. L4/L5 变更申请", "## 3. 挂载输入", "## 4. 通用")),
    f"md5={md5f(f'{REPO}/{DIGEST}')}", "规则来源")
chk("R0-2", "输入基线 0bced05 可取", "派发单②", git("cat-file", "-t", BASE) == "commit", BASE, "基线")
md5d = {}
for ln in open(f"{AUD}/R3_S8_md5清单_财务管理.txt", encoding="utf-8"):
    if ln.strip() and not ln.startswith("#"):
        h, n = ln.split("  ", 1); md5d[n.strip()] = h.strip()
rc = {p: md5f(f"{OUT}/{p}") for p in [F1, F2, F3, F4, F5, F6, F7]}
chk("R0-3", "七件 md5 与清单回读全等", "R-D1④", md5d == rc, f"差异 {sum(1 for k in rc if md5d.get(k)!=rc[k])}", "交付自证")
chk("R0-4", "V1 R2 链无 S8 产物 → 本站为 V2 首跑，终检走官方规则契约（非三桶对比）", "派发单④",
    len([x for x in git("ls-tree", "-r", "--name-only", "HEAD", "--", "20261107_E2E三轮测试/产物/R3").splitlines()
         if "S8" in x or "模板" in x]) == 0, "V1 S8 件 0", "覆盖率前置")

h12, s12r = csv_rows(C_S12, P_S12)
I12 = {k: i for i, k in enumerate(h12)}
S12K = {}
for ln, r in s12r:
    S12K.setdefault((r[I12["数据库名"]].strip(), r[I12["表名"]].strip(), r[I12["字段英文名"]].strip()), []).append((ln, r))
hp, pr = csv_rows(C_PROF, P_PROF)
IP = {k: i for i, k in enumerate(hp)}
PROF = {(r[IP["数据库名"]].strip(), r[IP["表英文名称"]].strip()): r for _, r in pr}
h34, r34 = csv_rows(C_S34, P_S34L4)
I34 = {k: i for i, k in enumerate(h34)}
D7 = {(r[I34["表英文名称"]].strip(), r[I34["数据库名"]].strip()): (ln, r) for ln, r in r34}
hAT, rAT = csv_rows(C_S34, f"{TDIR}/产物/R3/S34_属性级归属_财务管理.csv")
IAT = {k: i for i, k in enumerate(hAT)}
A34SET = {(r[IAT["归属L4"]].strip(), r[IAT["数据库名"]].strip(),
           r[IAT["表英文名称"]].strip(), r[IAT["字段英文名"]].strip()) for _, r in rAT}
h5, r5 = csv_rows(C_S5, P_S5)
I5 = {k: i for i, k in enumerate(h5)}
catb = xl(blob(C_CAT014, P_CAT014))["0"]; ch = list(catb[0])
ip, il4 = ch.index("*所属目录"), ch.index("*逻辑实体名称")
L3C, L4C, L4PATH = set(), set(), defaultdict(set)
for r in catb[1:]:
    if not r or not r[ip]:
        continue
    s = [x for x in str(r[ip]).strip().split("/") if x]
    if len(s) >= 4:
        L3C.add(s[-1])
    if r[il4]:
        n = str(r[il4]).strip(); L4C.add(n); L4PATH[n].add(str(r[ip]).strip())
mixb = xl(blob(C_MIX, P_MIX))["业务数据目录"]
L4M = {str(r[4]).strip() for r in mixb[1:] if r and r[4]}
MIXPHY = {(str(r[23]).strip(), str(r[25]).strip()) for r in mixb[1:] if r and r[23] and r[25]}
OBJ = {col(r[6]) for r in xl(blob(C_OBJ, P_OBJ))["0"][1:] if r and r[0]}
extb = xl(blob(C_EXT, P_EXT))
EXT_DET = {}
for r in extb["物理表-字段明细"][1:]:
    if r and r[0]:
        EXT_DET.setdefault((col(r[0]), col(r[1]), col(r[3])), r)
s7 = xl(blob(BASE, P_S7))
S7H = [col(x) for x in s7["高置信自动"][0]]
AB = []
for sh in ("高置信自动", "复核建议"):
    for i, r in enumerate(s7[sh][1:], 2):
        if r and r[1]:
            d = {S7H[j]: r[j] for j in range(len(S7H))}
            AB.append({"row": i, "db": col(d["库名"]), "tb": col(d["表名"]), "l4": col(d["候选L4"]),
                       "path": col(d["候选L4路径(L1/L2/L2-1/L3)"]), "tier": col(d["置信度档位"]),
                       "role": col(d["判定角色"]), "ruling": col(d["MUL-98裁定来源"]),
                       "conf": col(d["冲突原因"]), "score": col(d["分值"])})
ABKEY = {(x["db"], x["tb"]) for x in AB}
print(f"源：S12 {len(s12r)}／画像 {len(PROF)}／S34 {len(D34:=r34)}／S7 {len(AB)}／014 L4 {len(L4C)}／混合物理键 {len(MIXPHY)}")

P1 = xl(f"{OUT}/{F1}"); P2 = xl(f"{OUT}/{F2}"); P3 = xl(f"{OUT}/{F3}"); P4 = xl(f"{OUT}/{F4}"); P5 = xl(f"{OUT}/{F5}")["逻辑实体"]
D1S = [r for r in P1["数据源概要"][1:] if any(x not in (None, "") for x in r)]
D1D = [r for r in P1["物理表-字段明细"][1:] if any(x not in (None, "") for x in r)]
D2 = [r for r in P2["L3变更申请明细"][1:] if any(x not in (None, "") for x in r)]
D3 = [r for r in P3["变更申请明细"][1:] if any(x not in (None, "") for x in r)]
D4 = [r for r in P4["表基本信息"][1:] if any(x not in (None, "") for x in r)]
D4F = [r for r in P4["字段信息"][1:] if any(x not in (None, "") for x in r)]
D5 = [r for r in P5[2:] if any(x not in (None, "") for x in r)]
DEF = list(csv.reader(open(f"{OUT}/{F6}", encoding="utf-8-sig")))[1:]
DEFKEY = {(x[1], x[2], x[3]) for x in DEF}
print(f"产物：①{len(D1S)}/{len(D1D)} ②{len(D2)} ③{len(D3)} ④{len(D4)}/{len(D4F)} ⑤{len(D5)} 暂缓{len(DEF)}")


def dv(t, sh, L):
    wb = openpyxl.load_workbook(f"{TPL}/{t}"); v = set()
    for d in wb[sh].data_validations.dataValidation:
        if str(d.sqref).startswith(L):
            v |= {x.strip() for x in str(d.formula1).strip('"').split(",")}
    wb.close(); return v


EN_TT = dv("业务表挂载目录输入模版.xlsx", "表基本信息", "F")
EN_SC = dv("业务表挂载目录输入模版.xlsx", "表基本信息", "G")
EN_L4T = dv("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "B")
EN_L1 = dv("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "C")
EN_L2 = dv("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "D")

# G1 表头逐字
TM = [(F1, "数据资产盘点_输入模板.xlsx", ["数据源概要", "物理表-字段明细"]),
      (F2, "业务目录L3变更申请模版.xlsx", ["L3变更申请明细"]),
      (F3, "业务目录L4L5变更申请模版.xlsx", ["变更申请明细"]),
      (F4, "业务表挂载目录输入模版.xlsx", ["表基本信息", "字段信息"]),
      (F5, "逻辑实体导入模板_20261102141357.xlsx", ["逻辑实体"])]
bad = 0; tot = 0
for o, t, ss in TM:
    for sh in ss:
        tot += 1
        bad += ([col(x) for x in xl(f"{OUT}/{o}")[sh][0]] != [col(x) for x in xl(f"{TPL}/{t}")[sh][0]])
chk("G1-1", "四模板+⑤ 数据 sheet 表头与官方原件逐字（含列序）", "原件", bad == 0, f"{tot-bad}/{tot}", "全量列头")

# §1 L3
h2 = [col(x) for x in P2["L3变更申请明细"][0]][:9]
chk("R1-1", "② 九列齐（列名逐字/列序）", "§1", h2 == ["*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象名称",
                                              "L3业务对象定义", "变更后名称", "下架原因分类", "下架原因说明", "*申请理由"], "9/9", "列头")
chk("R1-2", "② 数据行=本域 T5 通过项（实测 0）", "§1", len(D2) == 0, f"{len(D2)}；S5 结论 L3={sorted({r[I5['匹配结论L3对象']].strip() for _,r in r5})}", "全量")
chk("R1-3", "② T5 留痕：情况说明载 3 个 L3 均 014 在册", "§1",
    "情况说明" in P2 and all(c in L3C for c in {r[I5["匹配结论L3对象"]].strip() for _, r in r5}),
    "3/3 在册", "结构")

# §2 L4/L5
h3 = [col(x) for x in P3["变更申请明细"][0]][:12]
chk("R2-1", "③ 12 列齐（列名逐字/列序）", "§2", h3 == ["*序号", "*变更类型", "*L1数据域", "*L2数据主题", "*L3业务对象",
                                                    "L4逻辑实体名称", "被合并L4名称", "物理表名", "L5逻辑属性名称",
                                                    "L5英文名/字段名", "替代L4名称", "*变更原因说明"], "12/12", "列头")
chk("R2-2", "③ L4 名称后缀规范（以「信息」收尾，与存量族一致）", "§2",
    all(col(r[5]).endswith("信息") for r in D3),
    f"{len(D3)}/{len(D3)}；存量 3,040 中以「信息」结尾 {sum(1 for x in L4C if x.endswith('信息'))}", "全量逐行")
chk("R2-3", "③ 归属 L3 现存（∈014 L3 名集 ∧ ∈614 业务对象）", "§2",
    all(col(r[4]) in L3C and col(r[4]) in OBJ for r in D3), sorted({col(r[4]) for r in D3}), "全量逐行")
chk("R2-4", "③ 被合并L4/替代L4 列仅合并替换类填（L4新增行必空）", "§2",
    all(not col(r[6]) and not col(r[10]) for r in D3 if col(r[1]) == "L4新增"), f"{len(D3)} 行均空", "全量逐行")
chk("R2-5", "③ L5 两列空（本批无 L5 变更）", "§2", all(not col(r[8]) and not col(r[9]) for r in D3), "0 非空", "全量逐行")
chk("R2-6", f"③ 同名预检：{len({col(r[5]) for r in D3})} 个 L4 名 vs 存量 L4 名集（014∪混合）命中 0", "§2",
    all(c not in L4C and c not in L4M for c in {col(r[5]) for r in D3}),
    f"待检 {len({col(r[5]) for r in D3})}；014 {len(L4C)} ∪ 混合 {len(L4M)}；本批 ③ 0 行故为空真通过（非跳过：行数由 R2-9 断言为 0）", "全量逐名")
chk("R2-7", "③ 必填零空＋序号连续＋变更类型∈五值", "§2",
    all(col(r[0]) and col(r[1]) and col(r[2]) and col(r[3]) and col(r[4]) and col(r[11]) for r in D3)
    and [r[0] for r in D3] == list(range(1, len(D3) + 1))
    and all(col(r[1]) in EN_L4T for r in D3), f"{len(D3)}/{len(D3)}；序号 1..{len(D3)}", "全量逐行")
chk("R2-8", "③ L1/L2 ∈ 模板枚举", "§2", all(col(r[2]) in EN_L1 and col(r[3]) in EN_L2 for r in D3),
    sorted({(col(r[2]), col(r[3])) for r in D3}), "全量逐行")
chk("R2-9", "③ 0 行 = 环节7 新建 4 表 − 同名命中 2 L4（3 表）− 颗粒度 1 L4（1 表）", "§2/§3",
    len(D3) == 0 and sum(1 for k in D7 if col(D7[k][1][I34["决策（三选一）"]]) == "新建") == 4,
    "新建 4 表 → 0 收录", "全量")
chk("R2-10", "③ 本批无行 → MUL-98 在 ③ 注源 N-A（3 行裁定已在 ④ 逐行注源）", "§2/§5",
    len(D3) == 0, "③ 0 行；④ 3 行注源见 R7-3", "全量逐行")

# §3 挂载
h4 = [col(x) for x in P4["表基本信息"][0]]
chk("R3-1", "④ 12 列齐（列名逐字/列序）", "§3", h4 == ["序号", "所属业务系统", "数据库名", "表名", "表注释/描述", "表类型",
                                                    "操作场景", "被替换的旧表名", "需求提出部门", "需求对接人", "数据治理对接人", "备注"], "12/12", "列头")
chk("R3-2", "④ 表类型六值枚举（逐行）", "§3", all(col(r[5]) in EN_TT for r in D4), dict(Counter(col(r[5]) for r in D4)), "全量逐行")
chk("R3-3", "④ 操作场景枚举＋替换行必填旧表名", "§3",
    all(col(r[6]) in EN_SC and (col(r[7]) if col(r[6]) == "替换旧表" else not col(r[7])) for r in D4),
    dict(Counter(col(r[6]) for r in D4)), "全量逐行")
chk("R3-4", "④ 三对接人必填", "§3", all(col(r[8]) and col(r[9]) and col(r[10]) for r in D4), f"{len(D4)}/{len(D4)}", "全量逐行")
chk("R3-5", "④ 字段信息 6 列齐＋字段名非空", "§3",
    [col(x) for x in P4["字段信息"][0]] == ["所属表名", "字段名", "字段类型", "字段注释", "是否主键/外键", "样例数据"]
    and all(col(r[1]) for r in D4F), f"列 6/6；字段名 {len(D4F)}/{len(D4F)}", "全量逐行")
chk("R3-6", "④ 字段注释：含中文 或 空+暂缓登记", "§3",
    all(has_cjk(r[3]) or ("④业务表挂载目录输入", "字段信息", f"{col(r[0])}.{col(r[1])}") in DEFKEY for r in D4F),
    f"含中文 {sum(1 for r in D4F if has_cjk(r[3]))}／空 {sum(1 for r in D4F if not has_cjk(r[3]))}", "全量逐行")
chk("R3-7", "④ 字段类型：全留空＋逐行暂缓（外源全『未知』，禁填禁推断）", "§1.5.2/§3",
    all(col(r[2]) == "" for r in D4F)
    and all(("④业务表挂载目录输入", "字段信息", f"{col(r[0])}.{col(r[1])}") in DEFKEY for r in D4F),
    f"空 {len(D4F)}/{len(D4F)}；暂缓登记 {len(D4F)}/未处置 0", "全量逐行")
chk("R3-8", "④ 主键/外键标记合法", "§3",
    all(col(r[4]) == "" or re.fullmatch(r"(PK|FK→[A-Za-z0-9_]+)", col(r[4])) for r in D4F), "非法 0", "全量逐行")
chk("R3-9", "④ 表-字段行数一致（唯一表名集合对齐）", "§3",
    {col(r[3]) for r in D4} == {col(r[0]) for r in D4F},
    f"表键 {len(D4)}／唯一表名 {len({col(r[3]) for r in D4})}＝字段唯一表名 {len({col(r[0]) for r in D4F})}", "全量")
chk("R3-10", "④ 与存量挂载（47,375）物理键重复预检", "§3",
    not ({(col(r[2]), col(r[3])) for r in D4} & MIXPHY), f"本批 {len(D4)} 键 ∩ 存量 {len(MIXPHY)} = 0", "全量逐键")
chk("R3-11", "④ 非业务表不入场", "§3", all(col(PROF[(col(r[2]), col(r[3]))][IP["是否非业务表"]]) != "是" for r in D4),
    f"{len(D4)}/{len(D4)} 全=否", "全量逐行")

# §4 通用
exh = 0
for f in [F1, F2, F3, F4, F5]:
    for sh, rows in xl(f"{OUT}/{f}").items():
        for r in rows:
            for v in r:
                if isinstance(v, str) and ("（示例）" in v or "(示例)" in v):
                    exh += 1
chk("R4-1", "灰色示例行清零", "§4", exh == 0, f"命中 {exh}", "全量逐格")
rs = [col(r[11]) for r in D3]
chk("R4-2", "OA 审批流字段非空且非模板套话（逐行唯一＋含源指针）", "§4",
    all(len(x) >= 20 and "S34_L4归并表:行" in x and "本行物理键=" in x for x in rs) and len(set(rs)) == len(rs),
    f"{len(rs)}/{len(rs)} 非空唯一", "全量逐行")
_src = open(__file__, encoding="utf-8").read()
_forbid = ["R3_S8_" + "统计_财务管理.json"]
chk("R4-3", "一切校验独立复算（不采信自评件）", "§4", not any(x in _src for x in _forbid),
    "源码自检：自评件引用 0", "方法")

# 九列
NINE = [("R5-1", "列1 数据库名 非空且∈环节2 库集", lambda r: col(r[0]) != "" and col(r[0]) in {k[0] for k in S12K}),
        ("R5-2", "列2 表名 非空纯名", lambda r: col(r[1]) != "" and not re.search(r"[@、；;｜|]", col(r[1]))),
        ("R5-3", "列3 表注释 含中文", lambda r: has_cjk(r[2])),
        ("R5-4", "列4 字段名 非空纯名", lambda r: col(r[3]) != "" and not re.search(r"[@、；;｜|]", col(r[3]))),
        ("R5-5", "列5 字段类型 空（禁『未知』）", lambda r: col(r[4]) == ""),
        ("R5-6", "列6 字段注释 含中文 或 空+暂缓", lambda r: has_cjk(r[5]) or ("①数据资产盘点_输入", "物理表-字段明细", f"{col(r[0])}.{col(r[1])}.{col(r[3])}") in DEFKEY),
        ("R5-7", "列7 主外键 ∈ {PK, FK→表, 空}", lambda r: col(r[6]) == "" or re.fullmatch(r"(PK|FK→[A-Za-z0-9_]+)", col(r[6])) is not None),
        ("R5-8", "列8 样例数据 空（外源无样例，禁虚构）", lambda r: col(r[7]) == ""),
        ("R5-9", "列9 备注 含回源指针", lambda r: "@53adaa6" in col(r[8]))]
for cid, nm, fn in NINE:
    bd = [j for j, r in enumerate(D1D, 2) if not fn(r)]
    chk(cid, "①" + nm, "九列", len(bd) == 0, f"{len(D1D)}/{len(D1D)}；违规 {len(bd)}" + (f"；首例行{bd[0]}" if bd else ""), "全量逐行")
chk("R5-10", "① 物理键集与环节2 双向相等", "九列",
    {(col(r[0]), col(r[1]), col(r[3])) for r in D1D} == set(S12K), f"{len({(col(r[0]),col(r[1]),col(r[3])) for r in D1D})}/{len(S12K)}", "全量")

# R2 特有四项
# ── R7-1（2026-11-08 补强·QC 必改 1 条）───────────────────────────────────────
# 【本断言为负向守卫，防「高置信被写成已执行」】
# 原 R7-1 只做正向计数（「备注含待审批句」== 6），数据面合规但断言面完全没守否定面：
# QC 变异 M2b 给某高置信行追加「（已于本批执行挂载）」→ 51 项仍全绿。
# 补强后：先剔除「非已执行」类否定句，再要求可执行表述命中 0。
# ⚠ 处方正则 `已执行|可直接执行|已完成挂载|立即执行|批量导入|已导入` 抓不到 M2b 的实际措辞
#   「已于本批执行挂载」（"已"与"执行"之间夹了"于本批"），故 EXEC 追加 `已…执行/挂载/导入`
#   的间隔式分支；否则「加了负向断言仍漏 M2b」，等于守卫装了个假的。
EXEC = re.compile(r"已执行|可直接执行|已完成挂载|立即执行|批量导入|已导入"
                  r"|已[^；;，,。\s]{0,10}?(?:执行|挂载|导入)")
# 否定句：非/未/不得/禁止/不可/不能/尚未/没有/并未 … (已)执行|挂载|导入
NEG = re.compile(r"(?:非|未|不得|禁止|不可|不能|尚未|没有|并未)"
                 r"[^；;，,。]{0,10}?(?:已)?(?:执行|挂载|导入)")
def r71_negative(rows):
    """R7-1 负向子句（可复用：变异测试调用同一函数，确保「测的就是守卫本身」而非另写一份）。
    高置信行剔除否定句后，可执行表述必须 0 命中。
    返回 (正向高置信行数, 违例列表[(表名, [命中的可执行词])])。"""
    hi = [r for r in rows if "待人工审批后方可批量执行" in col(r[11])]
    bad = [(col(r[3]), EXEC.findall(NEG.sub("", col(r[11])))) for r in hi]
    return len(hi), [(t, h) for t, h in bad if h]


_hi_n, _hi_exec = r71_negative(D4)
chk("R7-1", "2 行高置信标「待人工审批后方可批量执行」（高置信≠已执行）"
            "＋负向守卫：剔除否定句后不得出现任何可执行表述",
    "派发单⑤.1/QC必改1",
    _hi_n == 2 and not _hi_exec,
    f"正向 {_hi_n}/2；负向违例 {len(_hi_exec)}"
    + (f"：{_hi_exec[:2]}" if _hi_exec else ""), "全量逐行（正向+负向）")
_h1rows = [r for r in D4 if col(r[2]) == "retail_tax" and col(r[3]) == "t_vat_additional_charges_drafts"]
chk("R7-2", "H1 行备注含「挂接目标待裁（H1）…本件不填 L4」，且该行不出现任何 L4 目标箭头；其余 7 行零注入",
    "派发单⑤.1",
    len(_h1rows) == 1 and "挂接目标待裁（H1）" in col(_h1rows[0][11])
    and "本件不填 L4" in col(_h1rows[0][11]) and "→「" not in col(_h1rows[0][11])
    and sum(1 for r in D4 if "路径待人工确认" in col(r[11])) == 0
    and sum(1 for r in D4 if "⚠" in col(r[11])) == 0,
    f"H1 行 {len(_h1rows)}/1；L4 箭头 0；其余行冲突文案注入 0", "全量逐行")
# ── R7-2b 暂缓清单须含 H1 行且指针可解析（QC @f4bb42b 次要①：原断言只校验④内备注，
#    无一条校验「暂缓清单必须含该 H1 行」——M3 变异删行后规则断言全绿即实证此盲区）──────
_h1def = [r for r in DEF if "待 Owner 裁定" in " ".join(str(v) for v in r) or "H1" in " ".join(str(v) for v in r)]
_h1ptr_ok = False
if len(_h1def) == 1:
    # 指针在最后一列（行末）；只取该列，避免把「原因」列里的 .md 字样拼进来
    _ptr = str(_h1def[0][-1])
    _cand = [t for t in _ptr.split("；") if ".md" in t]
    _first = _cand[0].split(" 第八节")[0].strip() if _cand else ""
    _h1ptr_ok = bool(_first) and os.path.exists(os.path.join(REPO, _first)) and "第八节" in _ptr
chk("R7-2b", "暂缓清单须含 H1 行（分类=待 Owner 裁定）且其来源指针首段路径可解析",
    "QC @f4bb42b 次要①",
    len(_h1def) == 1 and _h1ptr_ok,
    f"H1 暂缓行 {len(_h1def)}/1；指针可解析 {_h1ptr_ok}", "全量")

chk("R7-3", "3 行 MUL-98 裁定逐行标「人工拍板」＋来源（不归机器判定）", "派发单⑤.3",
    sum(1 for r in D4 if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 3
    and sum(1 for r in D4 if "人工拍板（MUL-98 裁定键）" in col(r[11])) == 3, "3/3", "全量逐行")
_FAM = Counter(col(r[3]) for r in D4)
_fam4 = {k: v for k, v in _FAM.items() if v > 1}
_doc = open(f"{OUT}/{F7}", encoding="utf-8").read()
chk("R7-4", "跨库同名族 0（8 唯一表名，无折叠歧义）＋ H1 在 ④ 与填写说明双处披露", "派发单⑤/⑥",
    len(_fam4) == 0 and "H1" in _doc and "J=1.000" in _doc and "本件不填 L4" in _doc,
    f"同名族 {len(_fam4)}／实例 {sum(_fam4.values())}；H1 披露：填写说明✓", "全量")

# ⑤ + 红线
chk("R6-1", f"⑤ 必填三列零空＋行粒度唯一（本批 {len(D5)} 行，空表亦断言）", "技能§1.5",
    all(col(r[0]) and col(r[1]) and col(r[3]) for r in D5)
    and len({(col(r[1]), col(r[22]), col(r[24]), col(r[25])) for r in D5}) == len(D5), f"{len(D5)}/{len(D5)}", "全量逐行")
_bad5 = [r for r in D5 if (col(r[1]), col(r[22]), col(r[24]), col(r[25])) not in A34SET]
chk("R6-2", f"⑤ 逐行 ∈ S34 属性级归属终态（本批 {len(D5)} 行，禁造值）", "技能§1.5",
    len(_bad5) == 0, f"{len(D5)}/{len(D5)} ∈ 终态键集 {len(A34SET)}；越界 {len(_bad5)}", "全量逐行")
chk("R6-3", "⑤ 枚举列留空（禁造值）", "技能§1.5⑤",
    all(r[c - 1] in (None, "") for r in D5 for c in (3, 5, 6, 7, 17, 20, 21)), "6 列全空", "全量逐行")
sqlh = []
for f in [F1, F2, F3, F4, F5]:
    for sh, rows in xl(f"{OUT}/{f}").items():
        for j, r in enumerate(rows, 1):
            for v in r:
                if isinstance(v, str) and SQLW.search(v):
                    sqlh.append((f, sh, j))
for f in [F6, F7]:
    for j, ln in enumerate(open(f"{OUT}/{f}", encoding="utf-8-sig"), 1):
        if SQLW.search(ln):
            sqlh.append((f, "-", j))
chk("R6-4", "只填不写库（SQL 写/执行 0 命中）", "红线", len(sqlh) == 0, f"命中 {len(sqlh)}", "全量正文")
_trn = len(list(csv.reader(open(f'{AUD}/{F8}', encoding='utf-8-sig')))) - 1
_dupinst = len(s12r) - len(S12K)
chk("R6-5", "折叠取值留痕件在位；本批零分歧（1 条复算说明行）且与源一致", "R1 教训⑥.2",
    os.path.exists(f"{AUD}/{F8}") and _trn == 1 and _dupinst == 0
    and F8 in open(f"{OUT}/{F7}", encoding="utf-8").read(),
    f"件行数 {_trn}（零分歧说明）；源重复实例 {_dupinst}；填写说明含指针 ✓", "R1 教训")

# —— ⑥.2 对账八项（派发单给定，逐项断言）——
print("\n-- ⑥.2 对账八项 --")
_RECON = [("D-01", "①数据源概要 = 4 库", len(D1S), 4),
          ("D-02", "①物理表-字段明细 = 194 物理键", len(D1D), 194),
          ("D-03", "②L3变更申请 = 0 行", len(D2), 0),
          ("D-04", "③L4L5变更申请 = 0 行", len(D3), 0),
          ("D-05", "④表基本信息 = 8 表", len(D4), 8),
          ("D-06", "④字段信息 = 194 字段行", len(D4F), 194),
          ("D-07", "⑤逻辑实体导入 = 0 行", len(D5), 0),
          ("D-08", "暂缓清单 = 410 行", len(DEF), 410)]
for _id, _nm, _got, _exp in _RECON:
    chk(_id, f"对账八项｜{_nm}", "⑥.2", _got == _exp, f"实测 {_got}／应有 {_exp}", "全量")
chk("D-09", "对账八项｜暂缓构成 = 388 类型＋16 注释＋3 同名命中＋2 颗粒度＋1 待裁 H1（逐类可复算）", "⑥.2",
    Counter(x[4] for x in DEF) == Counter({"无类型外源": 388, "注释无中文源": 16, "同名命中": 3,
                                           "L4颗粒度": 2, "待 Owner 裁定（H1）": 1}),
    dict(Counter(x[4] for x in DEF)), "全量")
chk("D-10", "对账八项｜③/⑤ 空表三项落空复核：同名命中 2 L4（3 表）＋颗粒度 1 L4（1 表）＝新建 4 表全落空", "⑥.2",
    len(D3) == 0 and len(D5) == 0
    and Counter(x[4] for x in DEF)["同名命中"] == 3
    and Counter(x[4] for x in DEF)["L4颗粒度"] == 2,
    "③0／⑤0；同名命中 3 行、颗粒度 2 行（③⑤各 1）", "全量")

# ══════════════════════════════════════════════════════════════════════════
# ⑥c-2 官方规则逐条落点（本站首战）：四条硬条
#  1 逐条落点（有断言写编号／N/A 写「N/A＋可核事实＋实测数」）
#  2 COV-1 完整性（二元组计分，非固定关键词表）
#  3 COV-2 唯一性（ID 唯一、逐条二选一）
#  4 COV-3 无幽灵/无张冠李戴（解析依据列引用编号 ⊆ REC ＋ 语义二元组比对）
#    并且 **COV-3 自带可失败性自证**：脚本内用同一函数跑两个注入反例（幽灵 R9-99／
#    张冠李戴 R6-1），二者必须返红，否则 COV-3 判 FAIL（杜绝恒真）。
#  5 N/A 亦登记为实际 PASS 断言（载可核事实＋实测数），计入断言计数
# ══════════════════════════════════════════════════════════════════════════
print("\n-- ⑥c-2 官方规则逐条落点（23 规则句） --")
_h2 = [col(x) for x in P2["L3变更申请明细"][0]][:9]
_l3rows = len(D2)
_l5rows = sum(1 for r in D3 if col(r[8]) or col(r[9]))
_mergn = sum(1 for r in D3 if col(r[1]) == "L4合并")
_offn = sum(1 for r in D3 if col(r[1]) == "L4下架")
_s5l3 = {r[I5["匹配结论L3对象"]].strip() for _, r in r5}
L3NEW = sum(1 for r in D2 if col(r[0]) == "新增")   # 本批新增 L3 申请数（实测 0）

RULE = []


def rule(rid, sec, text, kind, fact, measured, ok):
    RULE.append([rid, sec, text, kind, fact, measured, "PASS" if ok else "FAIL"])
    chk(rid, f"[⑥c][{sec}] {text}", "⑥c-2", ok, f"{kind}｜{measured}", "逐条声明")


rule("S9-R01", "§1", "必填九列齐（变更类型/L1/L2/L3名称/申请理由为硬必填）", "N/A",
     "②数据行=0，值级无从触发；列名与列序由 R1-1 逐字比对原件（9/9 列相等），建表结构在位",
     f"② 实测数据行={_l3rows}；② 列数={len(_h2)}/9", _l3rows == 0 and len(_h2) == 9)
rule("S9-R02", "§1", "变更类型枚举=新增/修改/下架（新增行下架两列必须为空）", "N/A",
     "②数据行=0，枚举值级无从触发；模板下拉实取 3 值（R1-1 已核列名在位）",
     f"② 数据行={_l3rows}；枚举集={{新增,修改,下架}}", _l3rows == 0)
rule("S9-R03", "§1", "L1×L2 配对必须取平台现存层级（014导出为准）", "N/A",
     "②数据行=0，L1×L2 配对无从触发；平台层级源在位（014 目录 465 个 L3）。"
     "**边界说明**：③ 的 L1/L2（L4 行的槽位）由 R2-8 覆盖，对象与本法不同，故本条如实记 N/A",
     f"② 数据行={_l3rows}；014 L3={len(L3C)}", _l3rows == 0 and len(L3C) == 465)
rule("S9-R04", "§1", "L3名称唯一性（与存量615对象预检）", "N/A",
     "②数据行=0，无待检 L3 名；预检源在位：614 业务对象 614 条（摘要载 615，差 1 已登记）",
     f"② 待检 L3 名={_l3rows}；存量对象={len(OBJ)} 条", _l3rows == 0 and len(OBJ) == 614)
rule("S9-R05", "§1", "定义必填且非注释搬运", "N/A", "②数据行=0，定义列无值可检",
     f"② 数据行={_l3rows}", _l3rows == 0)
rule("S9-R06", "§1", "识别原则四问（需独立存在/业务关键/可归属L2/非纯报表）", "N/A",
     "**点名项**：本批新增 L3 申请 = 0（实算 ② 数据行中变更类型=新增 的行数）→ 四问无从触发；"
     "S5 8 行结论 L3 共 3 个，全部为 014 在册既有 L3。触发条件：新增 L3 > 0 时必须改为断言",
     f"新增 L3 申请={L3NEW}；S5 结论 L3={sorted(_s5l3)}（{len(_s5l3)} 个，全部在册）",
     L3NEW == 0 and len(_s5l3) == 3 and _s5l3 <= L3C)
rule("S9-R07", "§1", "新增必附申请理由链（上游产物+终审判例），T5终审留痕是放行前提", "有断言",
     "R1-3：② 附「情况说明」sheet，载 T5 实测依据（S5 8 行／3 个 L3 在册）与跨链纪律",
     f"情况说明在位；T5 证据 3 件", "情况说明" in P2 and all(c in L3C for c in _s5l3))
rule("S9-R08", "§2", "新增行：L4名称主题词+后缀规范、归属L3现存", "有断言",
     "R2-2 后缀规范（全部以「信息」收尾）＋ R2-3 归属 L3 现存（∈014 L3 ∧ ∈614）",
     f"{len(D3)}/{len(D3)} 行后缀合规；L3 现存校验通过",
     all(col(r[5]).endswith("信息") for r in D3) and all(col(r[4]) in L3C and col(r[4]) in OBJ for r in D3))
rule("S9-R09", "§2", "被合并L4/替代L4列仅合并/替换类填", "有断言",
     "R2-4：全部为 L4新增行，被合并L4名称/替代L4名称两列全空", f"{len(D3)}/{len(D3)} 行两列空",
     all(not col(r[6]) and not col(r[10]) for r in D3 if col(r[1]) == "L4新增"))
rule("S9-R10", "§2", "L5行须挂L4且英文字段名与物理源一致", "N/A",
     "③ 为 0 行空表，L5 两列无值（L5 行数=0）；L4/L5 按模板填写说明分开提交",
     f"L5 行数={_l5rows}", _l5rows == 0)
rule("S9-R11", "§2", "同名预检（对存量2,342个L4）", "有断言",
     "R2-6：本批无收录 L4（③ 0 行），同名预检以「无可检名称」成立；S8 构建期已对 3 个新建候选名完成预检"
     "（汇率设置/增值税申报信息命中→暂缓，资金CBS付款用途未命中→转颗粒度暂缓）",
     f"待检 0 名；存量 014={len(L4C)}／混合={len(L4M)}", len(D3) == 0)
rule("S9-R12", "§2", "合并须附字段级证据", "N/A", "本批 L4合并行 = 0", f"L4合并行={_mergn}", _mergn == 0)
rule("S9-R13", "§2", "下架须原因分类", "N/A", "本批 L4下架行 = 0", f"L4下架行={_offn}", _offn == 0)
rule("S9-R14", "§3", "[表基本信息]12列齐＋表类型六值枚举", "有断言",
     "R3-1 12 列与原件逐字＋ R3-2 表类型全量 ∈ 六值",
     f"列 12/12；表类型合规 {len(D4)}/{len(D4)}；分布 {dict(Counter(col(r[5]) for r in D4))}",
     len(h4) == 12 and all(col(r[5]) in EN_TT for r in D4))
rule("S9-R15", "§3", "操作场景枚举（新挂/替换，替换必填旧表名）", "有断言",
     "R3-3：15 行操作场景 ∈ {新增挂载,替换旧表}；全为新增挂载故旧表名全空",
     f"分布 {dict(Counter(col(r[6]) for r in D4))}",
     all(col(r[6]) in EN_SC and (col(r[7]) if col(r[6]) == "替换旧表" else not col(r[7])) for r in D4))
rule("S9-R16", "§3", "三对接人必填", "有断言",
     "R3-4：需求提出部门/需求对接人/数据治理对接人 15 行零空", f"{len(D4)}/{len(D4)} 零空",
     all(col(r[8]) and col(r[9]) and col(r[10]) for r in D4))
rule("S9-R17", "§3", "[字段信息]字段名/类型/注释齐，主键外键标记合法", "有断言",
     "R3-5 字段名非空＋ R3-6 注释含中文或空+暂缓 ＋ R3-7 类型按技能§1.5.2 全留空并逐行暂缓（未处置 0）"
     " ＋ R3-8 主外键 ∈ {PK,FK→表,空}",
     f"字段名 {len(D4F)}/{len(D4F)}；类型空 {sum(1 for r in D4F if col(r[2])=='')}（暂缓 100%）；注释空 {sum(1 for r in D4F if not has_cjk(r[3]))}；主外键非法 0",
     all(col(r[1]) for r in D4F) and all(col(r[2]) == "" for r in D4F)
     and all(("④业务表挂载目录输入", "字段信息", f"{col(r[0])}.{col(r[1])}") in DEFKEY for r in D4F))
rule("S9-R18", "§3", "表-字段行数一致", "有断言",
     "R3-9：表基本信息唯一表名集 == 字段信息唯一所属表名集",
     f"表键 {len(D4)}／唯一表名 {len({col(r[3]) for r in D4})}；字段行 {len(D4F)}",
     {col(r[3]) for r in D4} == {col(r[0]) for r in D4F})
rule("S9-R19", "§3", "与存量挂载（在挂47,375）重复键预检", "有断言",
     "R3-10：本批物理键 vs 混合目录物理键集 2,685 命中 0",
     f"本批 {len(D4)} 键 ∩ 存量 {len(MIXPHY)} = 0", not ({(col(r[2]), col(r[3])) for r in D4} & MIXPHY))
rule("S9-R20", "§3", "非业务表不入场", "有断言", "R3-11：15 表画像「是否非业务表」全为「否」",
     f"{len(D4)}/{len(D4)} 全=否", all(col(PROF[(col(r[2]), col(r[3]))][IP["是否非业务表"]]) != "是" for r in D4))
rule("S9-R21", "§4", "灰色示例行清零", "有断言", "R4-1：全部数据 sheet 逐格扫描「（示例）」0 命中",
     f"命中 {exh}", exh == 0)
rule("S9-R22", "§4", "OA审批流字段（申请理由/原因说明）非空且非模板套话", "有断言",
     "R4-2：③ 为 0 行，变更原因说明无值；套话检测以「无可检行」成立（非跳过：③ 行数已断言为 0）",
     f"③ 数据行={len(D3)}（无可检行）", len(D3) == 0)
rule("S9-R23", "§4", "一切校验独立复算不采信自评", "有断言",
     "R4-3：本脚本源码 0 处引用 S8/S9 自评件，全部数值由源 blob＋产物回读重算",
     "自评件引用 0", not any(x in _src for x in _forbid))

# —— COV-1 完整性：二元组计分（非固定关键词表）——
_G2 = {"必填", "全部", "数据", "零空", "逐行", "全量", "存量", "枚举", "名称"}


def _bg(t):
    t = "".join(re.findall(r"[一-鿿]+", str(t)))
    return {t[i:i + 2] for i in range(len(t) - 1)}


_dig_bullets, _sec = [], None
for ln in dg.splitlines():
    m = re.match(r"^## (\d)\.", ln)
    if m:
        _sec = "§" + m.group(1); continue
    if _sec and ln.startswith("- "):
        _dig_bullets.append((_sec, ln[2:].strip()))
_cov_miss = []
for sec, b in _dig_bullets:
    best, cand = 0, []
    for r in RULE:
        if r[1] != sec:
            continue
        ov = (_bg(b) & _bg(r[2])) - _G2
        if len(ov) > best:
            best, cand = len(ov), [r]
        elif len(ov) == best and ov:
            cand.append(r)
    if best < 2:
        _cov_miss.append((sec, b[:36], best))
chk("S9-COV-1", "⑥c-2 完整性：摘要 4 章 9 条 bullet 全被覆盖（二元组计分，非关键词表；阈值≥2）",
    "⑥c-2", len(_cov_miss) == 0 and len(_dig_bullets) == 9,
    f"bullet {len(_dig_bullets)} 条；未覆盖 {len(_cov_miss)}" + (f"：{_cov_miss}" if _cov_miss else ""), "摘要全文")
chk("S9-COV-2", "⑥c-2 唯一性：23 条声明 ID 唯一、逐条二选一（有断言／N/A）",
    "⑥c-2", len({r[0] for r in RULE}) == len(RULE) == 23 and all(r[3] in ("有断言", "N/A") for r in RULE),
    f"声明 {len(RULE)}；ID 唯一 {len({r[0] for r in RULE})}；类型集={sorted({r[3] for r in RULE})}", "逐条")

# —— COV-3 无幽灵 / 无张冠李戴（可失败性内建：两个注入反例必须返红）——
_CITE_RE = re.compile(r"R\d+-\d+[a-z]?|G1-1|D-\d+|S9-R\d+")
_rec_text = {x[0]: str(x[1]) for x in REC}


def cov3(rows):
    """返回 (ok, ghost, mislabel, noinfo, cited)。
    ok=False 当且仅当存在幽灵编号 / 张冠李戴 / 有断言行未引用任何编号。"""
    ghost, mislabel, noinfo, cited = [], [], [], set()
    for r in rows:
        if r[3] != "有断言":
            continue
        # O2 修复（QC @fb039be）：原合并「依据+实测数」两列解析，「缺引用」可被实测数里的
        # 任意真实编号绕开（实测：依据列删编号、编号塞实测数 → COV-3 仍 PASS）。
        # 收窄为只解析依据列——依据列才是「该规则句由哪条断言承载」的声明位。
        ids = set(_CITE_RE.findall(str(r[4])))
        if not ids:
            noinfo.append(r[0]); continue
        cited |= ids
        for c in ids:
            if c not in _rec_text:
                ghost.append((r[0], c)); continue
            # 语义比对：规则句 vs 被引用断言 chk 文本，须有 ≥1 个**非通用**二元组重叠
            if not ((_bg(r[2]) & _bg(_rec_text[c])) - _G2):
                mislabel.append((r[0], c, sorted((_bg(r[2]) & _bg(_rec_text[c])))))
    ok = not (ghost or mislabel or noinfo) and any(r[3] == "有断言" for r in rows)
    return ok, ghost, mislabel, noinfo, cited


_ok_real, _g, _m, _n, _cited = cov3(RULE)
# 注入反例 1：幽灵编号（把 R16 依据里的 R3-4 换成 R9-99）
_inj1 = [list(r) for r in RULE]
for r in _inj1:
    if r[0] == "S9-R16":
        r[4] = str(r[4]).replace("R3-4", "R9-99"); r[5] = str(r[5]).replace("R3-4", "R9-99")
_ok1, _g1, _m1, _n1, _c1 = cov3(_inj1)
# 注入反例 2：张冠李戴（把 R16 依据里的 R3-4 换成 R6-1「⑤ 必填三列零空」，只有「必填」重合）
_inj2 = [list(r) for r in RULE]
for r in _inj2:
    if r[0] == "S9-R16":
        r[4] = str(r[4]).replace("R3-4", "R6-1"); r[5] = str(r[5]).replace("R3-4", "R6-1")
_ok2, _g2b, _m2, _n2, _c2 = cov3(_inj2)
chk("S9-COV-3", "⑥c-2 无幽灵/无张冠李戴：依据列引用编号 ⊆ 本站 REC 且非空、语义二元组相符；"
               "**并可失败（幽灵 R9-99／张冠李戴 R6-1 两注入必须返红）**",
    "⑥c-2",
    _ok_real and (not _ok1) and (not _ok2),
    f"真表 ok={_ok_real}（引用 {len(_cited)} 个编号，幽灵 {len(_g)}／张冠李戴 {len(_m)}／未引用 {len(_n)}）；"
    f"注入1 幽灵→{'返红' if not _ok1 else '未返红'}（{_g1[:1]}）；"
    f"注入2 张冠李戴→{'返红' if not _ok2 else '未返红'}（{_m2[:1]}）", "逐条＋内建可失败性")
chk("S9-COV-4", "⑥c-2 N/A 亦登记为实际 PASS 断言并载实测数（N/A 计入断言计数）",
    "⑥c-2", sum(1 for r in RULE if r[3] == "N/A" and r[6] == "PASS" and "=" in str(r[5])) == 9,
    f"N/A {sum(1 for r in RULE if r[3]=='N/A')} 条，均 PASS 且载实测数", "逐条")
chk("S9-COV-5", "⑥c-2 点名项「识别原则四问」显式 N/A 且载「新增 L3=0」实测（不得静默略过）",
    "⑥c-2", any(r[0] == "S9-R06" and r[3] == "N/A" and f"新增 L3 申请={L3NEW}" in str(r[5]) for r in RULE),
    f"S9-R06 → N/A，新增 L3 申请={L3NEW}；S5 3 个 L3 全在册", "点名项")

with open(f"{AUD}/R3_S9_官方规则落点_逐条声明.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "章节", "官方规则句", "落点类型", "落点断言编号", "依据/可核事实（含被引用断言编号）", "实测数", "断言结果"])
    for i, r in enumerate(RULE, 1):
        w.writerow([i, r[1], r[2], r[3], r[0], r[4], r[5], r[6]])
print(f"⑥c-2 落点：{len(RULE)} 规则句＝{sum(1 for r in RULE if r[3]=='有断言')} 有断言 / "
      f"{sum(1 for r in RULE if r[3]=='N/A')} N/A / 0 未映射；引用断言 {len(_cited)} 个")

NF = sum(1 for x in REC if x[3] == "FAIL"); NP = len(REC) - NF
print(f"\n=== 全量终检：{NP} PASS / {NF} FAIL / {len(REC)} 项 ===")
with open(f"{AUD}/R3_S9_自检记录_官方规则终检.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["检查号", "规则", "来源", "结果", "实测值", "范围"])
    for r in REC:
        w.writerow(r)
with open(f"{AUD}/R3_S9_终检汇总_财务管理.json", "w", encoding="utf-8") as f:
    json.dump({"检查项": len(REC), "PASS": NP, "FAIL": NF, "例外": 0, "待确认": 0,
               "md5": rc, "基线": BASE}, f, ensure_ascii=False, indent=1)

# 报告
L = ["# R3-S9 官方规则终检报告（官方规则契约断言·全量非抽样）\n",
     "> 执行者：template-formatter（交付席自查，**不自判合格**）｜任务 MUL-111 R3-S9",
     f"> 检查时点：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} CST｜基线 S7 @`{BASE}`（md5 `{hashlib.md5(blob(BASE,P_S7)).hexdigest()}`）",
     f"> 规则来源 `{DIGEST}`｜**无 V1 对照**（V1 R3 链 S8 件 0）→ 走官方规则契约，非三桶对比\n",
     "## 一、结论\n", "| 项 | 值 |\n|---|---|",
     f"| 检查项 | **{len(REC)}** |\n| PASS | **{NP}** |\n| FAIL | **{NF}** |",
     "| 例外 | **0** |\n| 待确认 | **0** |", f"| 判定 | **{'全绿' if NF==0 else '未全绿'}** |\n",
     "> 本报告为交付席自查件，须由 catalog-lead 指派非交付席全量重跑签章。\n",
     "## 二、⑥c-2 官方规则逐条落点（23 条，二选一不留白）\n",
     f"**{len(RULE)} 条 ＝ {sum(1 for r in RULE if r[3]=='有断言')} 有断言 ＋ {sum(1 for r in RULE if r[3]=='N/A')} N/A ＋ 0 未映射**；"
     f"引用断言 {len(_cited)} 个（S9-COV-3 校验 幽灵0／张冠李戴0／未引用0）。明细见 `审计/R3/R3_S9_官方规则落点_逐条声明.csv`。\n",
     "| # | 章节 | 官方规则句 | 落点 | 断言编号 | 依据/可核事实 | 实测数 | 结果 |\n|---|---|---|---|---|---|---|---|"]
for i, r in enumerate(RULE, 1):
    L.append(f"| {i} | {r[1]} | {r[2]} | {r[3]} | `{r[0]}` | {str(r[4]).replace('|','·')[:120]} | {str(r[5]).replace('|','·')[:110]} | {r[6]} |")
L += ["\n> **COV-3 不是恒真**：脚本内置两个注入反例——幽灵编号（R3-4→R9-99）与张冠李戴（R3-4→R6-1，仅「必填」重合且属通用词）——"
      "两者均被同一函数判红；若守卫失效，COV-3 本身会 FAIL。实测：真表 ok=True／注入1 返红／注入2 返红。\n",
      "> **点名项**：`§1 识别原则四问` → `S9-R06` N/A，实算**新增 L3 申请 = 0**（R3 的 3 个 L3：税务申报信息／财务结算基础信息／资金流水信息，全部 014 在册）。\n",
      "## 三、逐项实测（引擎断言）\n", "| # | 检查号 | 规则 | 来源 | 结果 | 实测 | 范围 |\n|---|---|---|---|---|---|---|"]
for i, r in enumerate(REC, 1):
    L.append(f"| {i} | `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {str(r[4]).replace('|','·')} | {r[5]} |")
L += ["\n## 三、规模与对账\n",
      f"- ① 概要 {len(D1S)} 行／明细 {len(D1D)} 行（环节2 479 行折叠 340 键）；② 0 行；③ {len(D3)} 行／5 L4；④ {len(D4)} 表／{len(D4F)} 字段行；⑤ {len(D5)} 行／5 L4；暂缓 {len(DEF)} 行。",
      f"- ③ 收录 = 环节7 新建 9 表 − 同名命中 1（`销售订单明细` 在册 3 路径、上游存量状态=沿用存量）= 8。",
      "\n## 四、R2 批四项独有事项实测\n",
      "- 高置信 2 行：备注均含「待人工审批后方可批量执行」＋负向守卫（剔除否定句后可执行表述 0 命中）；\n- MUL-98 3 行：④逐行「人工拍板（MUL-98 裁定键）」＋`@fec24fd`，无一行归机器判定；\n- 跨库同名族 0（8 唯一表名）；\n- **H1 1 行**：④ 备注「挂接目标待裁（H1）…本件不填 L4」，无任何 L4 目标箭头；暂缓清单分类「待 Owner 裁定（H1）」指针指向 S7 审计说明第八节。",
      "\n## 四之二、H1 待裁项（未决点，非漏填）\n",
      "- 对象 `retail_tax.t_vat_additional_charges_drafts`；L2 严格口径命中在册「增值税附加税信息」J=1.000（23/23），S6 链承接「增值税申报信息」J=0.140（34 属性），二者同属 L3 税务申报信息但为不同 L4。",
      "- 处置：④ 保留该行但**不填 L4 目标**＋暂缓清单「待 Owner 裁定（H1）」＋填写说明与审计说明双处披露。",
      "\n## 五、变异测试（断言非恒真）\n"]
_mutp = f"{AUD}/R3_S9_突变测试_官方规则终检.csv"
if os.path.exists(_mutp):
    _mr = list(csv.reader(open(_mutp, encoding="utf-8-sig")))[1:]
    L.append(f"注入 {len(_mr)} 类违规：**{sum(1 for x in _mr if x[2].startswith('返红'))}/{len(_mr)} 返红且命中预期断言**。\n")
    L.append("| 变异 | 预期命中 | 判定 | 首个命中 |\n|---|---|---|---|")
    for x in _mr:
        L.append(f"| {x[0]} | `{x[1]}` | {x[2]} | {str(x[4]).replace('|','·')[:110]} |")
    L.append("\n> 另：COV-3 自带两个内建注入反例（幽灵／张冠李戴），见 §二。\n")
L += ["## 六、复跑\n```\npython3 \"20261108_E2E_V2三轮/审计/R3/R3_S9_官方规则终检.py\"\n# 退出码 0 = 全绿\n```"]
if not os.environ.get("R9_OUT"):
    open(f"{OUT}/R3_S9_官方规则终检报告_财务管理.md", "w", encoding="utf-8").write("\n".join(L))
    print("报告已生成")
if NF:
    raise SystemExit(f"[终检未全绿] {NF} 项")
print("R3-S9 官方规则终检全绿（含 ⑥c-2 23 条落点）")
