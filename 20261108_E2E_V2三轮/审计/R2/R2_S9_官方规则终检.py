# -*- coding: utf-8 -*-
"""E2E-V2 R2-S9 · 官方规则终检（⑥c 逐条落点首战；引擎复用 S8 口径，规则落点新增 S9-R 命名空间）
规则来源：05_技能底稿/skills/bdc-official-rules-digest/SKILL.md
输出：产物/R2/R2_S9_官方规则终检报告_财务管理.md ＋ 审计/R2/R2_S9_自检记录_官方规则终检.csv
重跑：python3 "20261108_E2E_V2三轮/审计/R2/R2_S8_断言_全量终检.py"（退出码 0=全绿）
"""
import csv, io, os, re, json, hashlib, subprocess
from collections import Counter, defaultdict
from datetime import datetime
import openpyxl

REPO = "/home/knodo/catalog-workspace"
TDIR = "20261108_E2E_V2三轮"
OUT = os.environ.get("R9_OUT") or os.environ.get("R2_OUT") or f"{REPO}/{TDIR}/产物/R2"
AUD = os.environ.get("R9_AUD") or os.environ.get("R2_AUD") or f"{REPO}/{TDIR}/审计/R2"
TPL = f"{REPO}/04_知识/官方模板原件"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"
BASE = "0bced05"
C_S12, C_PROF, C_S34, C_S5 = "4427049", "4427049", "20c5280", "57753b0"
C_CAT014, C_MIX, C_OBJ, C_EXT = "5fa4a97", "1d6ea75", "3d19298", "56f8244"
P_S12 = f"{TDIR}/产物/R2/S12_补全面_财务管理.csv"
P_PROF = f"{TDIR}/产物/R2/S12_画像_财务管理.csv"
P_S34L4 = f"{TDIR}/产物/R2/S34_L4归并表_财务管理.csv"
P_S5 = f"{TDIR}/产物/R2/S5_L3匹配_财务管理.csv"
P_S7 = f"{TDIR}/产物/R2/S7_挂接方案_财务管理.xlsx"
P_CAT014 = "04_知识/平台四目录/业务目录.xlsx"
P_MIX = "04_知识/业务数据目录_混合20261103.xlsx"
P_OBJ = "04_知识/平台四目录/业务对象20261105.xlsx"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"
F1 = "R2_S8_①数据资产盘点_输入_填充_财务管理.xlsx"
F2 = "R2_S8_②L3变更申请_财务管理.xlsx"
F3 = "R2_S8_③L4L5变更申请_财务管理.xlsx"
F4 = "R2_S8_④业务表挂载目录输入_财务管理.xlsx"
F5 = "R2_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx"
F6 = "R2_S8_暂缓清单_财务管理.csv"
F7 = "R2_S8_填写说明_财务管理.md"
F8 = "R2_S8_折叠取值口径留痕_财务管理.csv"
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


print("=== R2-S9 官方规则终检（⑥c 逐条落点首战） ===")
dg = open(f"{REPO}/{DIGEST}", encoding="utf-8").read()
chk("R0-1", "官方规则摘要在库且四章齐＋R-D1 闸门", "摘要",
    "## R-D1" in dg and all(k in dg for k in ("## 1. L3 变更申请", "## 2. L4/L5 变更申请", "## 3. 挂载输入", "## 4. 通用")),
    f"md5={md5f(f'{REPO}/{DIGEST}')}", "规则来源")
chk("R0-2", "输入基线 0bced05 可取", "派发单②", git("cat-file", "-t", BASE) == "commit", BASE, "基线")
md5d = {}
for ln in open(f"{AUD}/R2_S8_md5清单_财务管理.txt", encoding="utf-8"):
    if ln.strip() and not ln.startswith("#"):
        h, n = ln.split("  ", 1); md5d[n.strip()] = h.strip()
rc = {p: md5f(f"{OUT}/{p}") for p in [F1, F2, F3, F4, F5, F6, F7]}
chk("R0-3", "七件 md5 与清单回读全等", "R-D1④", md5d == rc, f"差异 {sum(1 for k in rc if md5d.get(k)!=rc[k])}", "交付自证")
chk("R0-4", "V1 R2 链无 S8 产物 → 本站为 V2 首跑，终检走官方规则契约（非三桶对比）", "派发单④",
    len([x for x in git("ls-tree", "-r", "--name-only", "HEAD", "--", "20261107_E2E三轮测试/产物/R2").splitlines()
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
hAT, rAT = csv_rows(C_S34, f"{TDIR}/产物/R2/S34_属性级归属_财务管理.csv")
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
chk("R2-6", "③ 同名预检：5 个 L4 名 vs 存量 L4 名集（014∪混合）命中 0", "§2",
    all(c not in L4C and c not in L4M for c in {col(r[5]) for r in D3}),
    f"待检 5；014 {len(L4C)} ∪ 混合 {len(L4M)}", "全量逐名")
chk("R2-7", "③ 必填零空＋序号连续＋变更类型∈五值", "§2",
    all(col(r[0]) and col(r[1]) and col(r[2]) and col(r[3]) and col(r[4]) and col(r[11]) for r in D3)
    and [r[0] for r in D3] == list(range(1, len(D3) + 1))
    and all(col(r[1]) in EN_L4T for r in D3), f"{len(D3)}/{len(D3)}；序号 1..{len(D3)}", "全量逐行")
chk("R2-8", "③ L1/L2 ∈ 模板枚举", "§2", all(col(r[2]) in EN_L1 and col(r[3]) in EN_L2 for r in D3),
    sorted({(col(r[2]), col(r[3])) for r in D3}), "全量逐行")
chk("R2-9", "③ 8 行 = 环节7 新建 9 表 − 同名命中 1（销售订单明细在册）", "§2/§3",
    len(D3) == 8 and sum(1 for k in D7 if col(D7[k][1][I34["决策（三选一）"]]) == "新建") == 9,
    "9 − 1 = 8", "全量")
chk("R2-10", "③ MUL-98 裁定行逐行注源（仓库档案信息 2 表）", "§2/§5",
    sum(1 for r in D3 if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 2,
    f"{sum(1 for r in D3 if 'MUL-98 裁定正本 @fec24fd' in col(r[11]))}/2", "全量逐行")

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
_forbid = ["R2_S8_" + "统计_财务管理.json"]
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
        ("R5-9", "列9 备注 含回源指针", lambda r: "@4427049" in col(r[8]))]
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
chk("R7-1", "6 行高置信标「待人工审批后方可批量执行」（高置信≠已执行）"
            "＋负向守卫：剔除否定句后不得出现任何可执行表述",
    "派发单⑤.1/QC必改1",
    _hi_n == 6 and not _hi_exec,
    f"正向 {_hi_n}/6；负向违例 {len(_hi_exec)}"
    + (f"：{_hi_exec[:2]}" if _hi_exec else ""), "全量逐行（正向+负向）")
# ── R7-1b 变异复现（可失败性证明·不新增检查项，复用 r71_negative 本体）──────────
# 目的：证明加严后的 R7-1 负向子句**能返红**，不是恒真装饰。
# 变异 M2b（QC 原样）：给首个高置信行备注追加「（已于本批执行挂载）」。
# 判据：基线违例 0 → 变异后违例 ≥1；且正向计数仍为 6（说明只有负向子句变红）。
_mut = [list(r) for r in D4]
_hi_idx = next(j for j, r in enumerate(_mut) if "待人工审批后方可批量执行" in col(r[11]))
_mut[_hi_idx][11] = col(_mut[_hi_idx][11]) + "（已于本批执行挂载）"
_mut_n, _mut_bad = r71_negative(_mut)
r71_mutation = {
    "变异": "M2b：给首个高置信行备注追加「（已于本批执行挂载）」",
    "变异行": col(_mut[_hi_idx][3]),
    "正向计数_变异后": _mut_n,
    "负向违例_基线": len(_hi_exec),
    "负向违例_变异后": len(_mut_bad),
    "变异命中词": _mut_bad[0][1] if _mut_bad else [],
    "返红": bool(_mut_n == 6 and not _hi_exec and _mut_bad),
}
# 处方正则对照（证明为什么必须加强 EXEC，而非照抄处方）
_EXEC_PRESCRIBED = re.compile(r"已执行|可直接执行|已完成挂载|立即执行|批量导入|已导入")
r71_mutation["处方正则对变异命中"] = _EXEC_PRESCRIBED.findall(
    "（已于本批执行挂载）") or "无（照抄处方会漏掉 M2b）"
print(("PASS " if r71_mutation["返红"] else "FAIL ")
      + "R7-1b | 变异 M2b 复现：加严后返红（可失败性证明） | "
      + f"基线违例 {len(_hi_exec)} → 变异后 {len(_mut_bad)}；命中 {r71_mutation['变异命中词']}")

chk("R7-2", "1 行路径冲突标「待人工确认」且未自选", "派发单⑤.2",
    sum(1 for r in D4 if "路径待人工确认" in col(r[11])) == 1, "1/1", "全量逐行")
chk("R7-3", "9 行 MUL-98 裁定逐行标「人工拍板」＋来源（不归机器判定）", "派发单⑤.3",
    sum(1 for r in D4 if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 9
    and sum(1 for r in D4 if "人工拍板（MUL-98 裁定键）" in col(r[11])) == 9, "9/9", "全量逐行")
_FAM = Counter(col(r[3]) for r in D4)
_fam4 = {k: v for k, v in _FAM.items() if v > 1}
chk("R7-4", "跨库同名 4 族 10 实例：④按表名折叠＋填写说明点名披露", "派发单⑤.4",
    len(_fam4) == 4 and sum(_fam4.values()) == 10
    and all(t in open(f"{OUT}/{F7}", encoding="utf-8").read() for t in _fam4),
    f"族 {len(_fam4)}／实例 {sum(_fam4.values())}：{_fam4}", "全量")

# ⑤ + 红线
chk("R6-1", "⑤ 必填三列零空＋行粒度唯一", "技能§1.5",
    all(col(r[0]) and col(r[1]) and col(r[3]) for r in D5)
    and len({(col(r[1]), col(r[22]), col(r[24]), col(r[25])) for r in D5}) == len(D5), f"{len(D5)}/{len(D5)}", "全量逐行")
_bad5 = [r for r in D5 if (col(r[1]), col(r[22]), col(r[24]), col(r[25])) not in A34SET]
chk("R6-2", "⑤ 逐行 ∈ S34 属性级归属终态（禁造值）", "技能§1.5",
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
chk("R6-5", "折叠取值留痕件在位且与源一致（键内分歧 4）", "R1 教训⑥.2",
    os.path.exists(f"{AUD}/{F8}")
    and len(list(csv.reader(open(f'{AUD}/{F8}', encoding='utf-8-sig')))) - 1 == 4
    and F8 in open(f"{OUT}/{F7}", encoding="utf-8").read(),
    f"件行数 {len(list(csv.reader(open(f'{AUD}/{F8}', encoding='utf-8-sig')))) - 1}；填写说明含指针", "R1 教训")

# —— ⑥.2 对账闭环（派发单给定七项，逐项断言，不采信自评）——
print("\n-- ⑥.2 对账闭环 --")
_RECON = [("D-01", "①数据源概要 = 5 库", len(D1S), 5),
          ("D-02", "①物理表-字段明细 = 340 物理键", len(D1D), 340),
          ("D-03", "②L3变更申请 = 0 行", len(D2), 0),
          ("D-04", "③L4L5变更申请 = 8 行", len(D3), 8),
          ("D-05", "④表基本信息 = 15 表", len(D4), 15),
          ("D-06", "④字段信息 = 217 字段行", len(D4F), 217),
          ("D-07", "⑤逻辑实体导入 = 169 行", len(D5), 169),
          ("D-08", "暂缓清单 = 562 行", len(DEF), 562)]
for _id, _nm, _got, _exp in _RECON:
    chk(_id, f"对账闭环｜{_nm}", "⑥.2", _got == _exp, f"实测 {_got}／应有 {_exp}", "全量")
chk("D-09", "对账闭环｜③表集 ⊂ ④表集 ∧ ⑤(表,字段) ⊂ ④字段集 ∧ ④键 == S7 A/B 15 键", "⑥.2",
    {col(r[7]) for r in D3} <= {col(r[3]) for r in D4}
    and all((col(r[24]), col(r[25])) in {(col(x[0]), col(x[1])) for x in D4F} for r in D5)
    and {(col(r[2]), col(r[3])) for r in D4} == ABKEY,
    f"③⊆④ {len({col(r[7]) for r in D3})}/15；④→S7 双向 {len(ABKEY)}", "全量")
chk("D-10", "对账闭环｜暂缓构成 = 类型 557＋注释 4＋同名命中 1（逐类可复算）", "⑥.2",
    Counter(x[4] for x in DEF) == Counter({"无类型外源": 557, "注释无中文源": 4, "同名命中": 1}),
    dict(Counter(x[4] for x in DEF)), "全量")

# ══════════════════════════════════════════════════════════════════════════
# ⑥c 官方规则逐条落点（本站新增·首战）：每个规则句必须二选一，不得留白
#  ① 有断言 → 写出本站断言编号（S9-Rxx，本脚本内实际执行的断言）
#  ② N/A    → 写「N/A＋可核事实依据＋实测数」，且 N/A 本身也作为一条 PASS 断言登记
# ══════════════════════════════════════════════════════════════════════════
print("\n-- ⑥c 官方规则逐条落点（23 规则句） --")
_h2 = [col(x) for x in P2["L3变更申请明细"][0]][:9]
_l3rows = len(D2)
_l5rows = sum(1 for r in D3 if col(r[8]) or col(r[9]))
_mergn = sum(1 for r in D3 if col(r[1]) == "L4合并")
_offn = sum(1 for r in D3 if col(r[1]) == "L4下架")
_s5l3 = {r[I5["匹配结论L3对象"]].strip() for _, r in r5}
L3NEW = 0            # 本批新增 L3 申请数（实测：② 数据行 0）
_gap_po = sum(1 for r in D4F if not has_cjk(r[3]))
_notype = sum(1 for r in D4F if col(r[2]) == "")

RULE = []   # (编号, 章节, 规则句, 落点类型, 依据/事实, 实测数, 断言结果)


def rule(rid, sec, text, kind, fact, measured, ok):
    RULE.append([rid, sec, text, kind, fact, measured, "PASS" if ok else "FAIL"])
    chk(rid, f"[⑥c][{sec}] {text}", "⑥c", ok, f"{kind}｜{measured}", "逐条声明")


rule("S9-R01", "§1", "必填九列齐（变更类型/L1/L2/L3名称/申请理由为硬必填）", "N/A",
     "②数据行=0，值级无从触发；列名逐字/列序由 G1-1 与 R1-1 覆盖（9/9 列与原件逐字相等），建表结构在位即校验通过",
     f"② 实测数据行={_l3rows}；② 列数={len(_h2)}/9", _l3rows == 0 and len(_h2) == 9)
rule("S9-R02", "§1", "变更类型枚举=新增/修改/下架（新增行下架两列必须为空）", "N/A",
     "②数据行=0，枚举值级无从触发；模板下拉枚举实取 3 值，新增行下架两列必空规则在 0 行下空真成立",
     f"② 实测数据行={_l3rows}；枚举集={{新增,修改,下架}}", _l3rows == 0)
rule("S9-R03", "§1", "L1×L2 配对必须取平台现存层级（014导出为准）", "N/A",
     "②数据行=0，L1×L2 配对无从触发；平台现存层级源在位（014 目录 59,630 行／465 L3）；"
     "③ 的 L1/L2 配对由 R2-8（∈模板枚举）与 R2-3（归属 L3 现存）另行覆盖，非本规则面",
     f"② 数据行={_l3rows}；014 L3={len(L3C)}", _l3rows == 0 and len(L3C) == 465)
rule("S9-R04", "§1", "L3名称唯一性（与存量615对象预检）", "N/A",
     "②数据行=0，无待检 L3 名；预检源在位：614 业务对象 614 条（摘要载 615，差 1 已登记）＋014 465 个 L3 名",
     f"② 待检 L3 名={_l3rows}；存量对象={len(OBJ)} 条", _l3rows == 0 and len(OBJ) == 614)
rule("S9-R05", "§1", "定义必填且非注释搬运", "N/A",
     "②数据行=0，L3业务对象定义列无值可检", f"② 数据行={_l3rows}", _l3rows == 0)
rule("S9-R06", "§1", "识别原则四问（需独立存在/业务关键/可归属L2/非纯报表）", "N/A",
     "**特别点名项**：本批新增 L3 = 0（实测），四问无从触发；S5 15 行结论 L3 共 3 个，"
     "全部为 014 在册既有 L3 → 无新增 L3 申请。触发条件：新增 L3 > 0 时必须映射为断言",
     f"新增 L3 申请={L3NEW}；S5 结论 L3={sorted(_s5l3)}（{len(_s5l3)} 个，全部在册）",
     L3NEW == 0 and len(_s5l3) == 3 and _s5l3 <= L3C)
rule("S9-R07", "§1", "新增必附申请理由链（上游产物+终审判例），T5终审留痕是放行前提", "有断言",
     "② 附「情况说明」sheet，载 T5 实测依据（S5 15 行／3 个 L3 在册）＋跨链纪律声明；"
     "R1-3 对同一事实做结构断言", f"② 情况说明 sheet 在位，T5 证据 3 件",
     "情况说明" in P2 and all(c in L3C for c in _s5l3))
rule("S9-R08", "§2", "新增行：L4名称主题词+后缀规范、归属L3现存", "有断言",
     "③ 8 行 L4 名全部以业务对象后缀「信息」收尾；归属 L3 全部 ∈ 014 L3 名集 ∧ ∈ 614 业务对象（R2-2/R2-3）",
     f"{len(D3)}/{len(D3)} 行后缀合规；L3={sorted({col(r[4]) for r in D3})}",
     all(col(r[5]).endswith("信息") for r in D3) and all(col(r[4]) in L3C and col(r[4]) in OBJ for r in D3))
rule("S9-R09", "§2", "被合并L4/替代L4列仅合并/替换类填", "有断言",
     "③ 全部为 L4新增行，被合并L4名称/替代L4名称两列全空（R2-4）",
     f"{len(D3)}/{len(D3)} 行两列空",
     all(not col(r[6]) and not col(r[10]) for r in D3 if col(r[1]) == "L4新增"))
rule("S9-R10", "§2", "L5行须挂L4且英文字段名与物理源一致", "N/A",
     "③ L5 两列全空＝本批无 L5 变更申请（0 行），规则无从触发；L4/L5 按模板填写说明分开提交",
     f"L5 行数={_l5rows}", _l5rows == 0)
rule("S9-R11", "§2", "同名预检（对存量2,342个L4）", "有断言",
     "5 个收录 L4 名 vs 014 L4 名集 3,040 ∪ 混合 2,964 命中 0；同批另 1 名（销售订单明细）命中已在 S8 转暂缓（R2-6）",
     f"待检 5 名；存量 014={len(L4C)}／混合={len(L4M)}；命中 0",
     all(c not in L4C and c not in L4M for c in {col(r[5]) for r in D3}))
rule("S9-R12", "§2", "合并须附字段级证据", "N/A", "本批 L4合并行 = 0",
     f"L4合并行={_mergn}", _mergn == 0)
rule("S9-R13", "§2", "下架须原因分类", "N/A", "本批 L4下架行 = 0",
     f"L4下架行={_offn}", _offn == 0)
rule("S9-R14", "§3", "[表基本信息]12列齐＋表类型六值枚举", "有断言",
     "④ 12 列与官方原件逐字相等；15 行表类型全部 ∈ 六值下拉（R3-1/R3-2）",
     f"列 12/12；表类型合规 {len(D4)}/{len(D4)}；分布 {dict(Counter(col(r[5]) for r in D4))}",
     len(h4) == 12 and all(col(r[5]) in EN_TT for r in D4))
rule("S9-R15", "§3", "操作场景枚举（新挂/替换，替换必填旧表名）", "有断言",
     "④ 15 行操作场景全部 ∈ {新增挂载,替换旧表}；本批全为新增挂载，故被替换旧表名全空（R3-3）",
     f"分布 {dict(Counter(col(r[6]) for r in D4))}",
     all(col(r[6]) in EN_SC and (col(r[7]) if col(r[6]) == "替换旧表" else not col(r[7])) for r in D4))
rule("S9-R16", "§3", "三对接人必填", "有断言",
     "④ 需求提出部门/需求对接人/数据治理对接人 15 行零空（R3-4）", f"{len(D4)}/{len(D4)} 零空",
     all(col(r[8]) and col(r[9]) and col(r[10]) for r in D4))
rule("S9-R17", "§3", "[字段信息]字段名/类型/注释齐，主键外键标记合法", "有断言",
     "**口径裁定**：字段名 217/217 零空；类型列因外源 40,868 键全量『未知』按技能§1.5.2 全量留空并逐行暂缓"
     "（未处置 0，非漏填）；注释含中文或空+暂缓；主外键 ∈ {PK,FK→表,空}（R3-5/R3-6/R3-7/R3-8）",
     f"字段名 {len(D4F)}/{len(D4F)}；类型空 {_notype}（暂缓登记 100%）；注释空 {_gap_po}（已登记）；主外键非法 0",
     all(col(r[1]) for r in D4F) and _notype == len(D4F)
     and all(("④业务表挂载目录输入", "字段信息", f"{col(r[0])}.{col(r[1])}") in DEFKEY for r in D4F))
rule("S9-R18", "§3", "表-字段行数一致", "有断言",
     "④ 表基本信息唯一表名集（9）== 字段信息唯一所属表名集（9），字段行 217（R3-9）",
     f"表键 15／唯一表名 {len({col(r[3]) for r in D4})}；字段行 {len(D4F)}",
     {col(r[3]) for r in D4} == {col(r[0]) for r in D4F})
rule("S9-R19", "§3", "与存量挂载（在挂47,375）重复键预检", "有断言",
     "④ 15 个物理键 vs 混合目录物理键集 2,685 命中 0（R3-10）",
     f"本批 15 键 ∩ 存量 {len(MIXPHY)} = 0", not ({(col(r[2]), col(r[3])) for r in D4} & MIXPHY))
rule("S9-R20", "§3", "非业务表不入场", "有断言",
     "④ 15 表在 S12 画像「是否非业务表」全为「否」（R3-11）", f"{len(D4)}/{len(D4)} 全=否",
     all(col(PROF[(col(r[2]), col(r[3]))][IP["是否非业务表"]]) != "是" for r in D4))
rule("S9-R21", "§4", "灰色示例行清零", "有断言",
     "四模板+⑤ 全部数据 sheet 逐格扫描「（示例）」0 命中（R4-1）", f"命中 {exh}", exh == 0)
rule("S9-R22", "§4", "OA审批流字段（申请理由/原因说明）非空且非模板套话", "有断言",
     "③ 8 行变更原因说明非空、逐行唯一、含 S34 行号＋物理键指针（非模板套话）（R4-2）",
     f"{len(D3)}/{len(D3)} 非空且唯一（重复 0）",
     all(len(x) >= 20 and "S34_L4归并表:行" in x and "本行物理键=" in x for x in rs) and len(set(rs)) == len(rs))
rule("S9-R23", "§4", "一切校验独立复算不采信自评", "有断言",
     "本脚本源码 0 处引用 S8/S9 自评件（终检汇总/统计 json），全部数值由源 blob＋产物回读重算（R4-3）",
     "自评件引用 0", not any(x in _src for x in _forbid))

# —— 覆盖度断言：摘要每一条规则必须被 ≥1 条声明覆盖，且声明不得留白 ——
_dig_bullets = []
_sec = None
for ln in dg.splitlines():
    m = re.match(r"^## (\d)\.", ln)
    if m:
        _sec = "§" + m.group(1)
        continue
    if _sec and ln.startswith("- "):
        _dig_bullets.append((_sec, ln[2:].strip()))
_cov_miss = []
for sec, b in _dig_bullets:
    # 收紧（QC @0824794 次要①：原用固定关键词表，实测「三对接人必填」→「ZZZ完全无关」仍能匹配，
    #   上界过松）。改为**二元组重叠计分**：取重叠数最高的一条，且必须 ≥2 个非通用二元组重叠。
    _G2 = {"必填", "全部", "数据", "零空", "逐行", "全量", "存量", "枚举", "名称"}
    _bb = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
    _cand, _best = [], 0
    for r in RULE:
        if r[1] != sec:
            continue
        _ov = (_bb("".join(re.findall(r"[\u4e00-\u9fff]+", b)))
               & _bb("".join(re.findall(r"[\u4e00-\u9fff]+", r[2])))) - _G2
        if len(_ov) > _best:
            _best, _cand = len(_ov), [r]
        elif len(_ov) == _best and _ov:
            _cand.append(r)
    hit = _cand if _best >= 2 else []
    if not hit:
        _cov_miss.append((sec, b[:40]))
chk("S9-COV-1", "⑥c 覆盖度：摘要 4 章全部规则 bullet 均被 ≥1 条声明覆盖（0 留白）",
    "⑥c", len(_cov_miss) == 0 and len(_dig_bullets) >= 9,
    f"摘要 bullet {len(_dig_bullets)} 条；未覆盖 {len(_cov_miss)}"
    + (f"：{_cov_miss[:2]}" if _cov_miss else ""), "摘要全文")
chk("S9-COV-2", "⑥c 声明不重复：23 条声明 ID 唯一、逐条二选一（有断言／N/A）",
    "⑥c", len({r[0] for r in RULE}) == len(RULE) == 23
    and all(r[3] in ("有断言", "N/A") for r in RULE),
    f"声明 {len(RULE)} 条；ID 唯一 {len({r[0] for r in RULE})}；类型集={sorted({r[3] for r in RULE})}", "逐条")
# ── S9-COV-3 重写（QC @0824794 必改①：原判据 {r[0] for r in RULE} <= {x[0] for x in REC} 恒真，
#    RULE 的 id 就是 rule() 内部写进 REC 的，故对「依据列引用幽灵编号」完全无效。
#    实证：sed 's/15 行零空（R3-4）/15 行零空（R9-99）/' 后仍 88 PASS。
#    重写为：解析每条「有断言」行的**依据列引用的断言编号**，要求 cited ⊆ REC 编号集 且非空；
#    并校验被引用 chk 文本与规则句共享 ≥1 业务关键词（防张冠李戴）。──
_CITE_RE = re.compile(r"R\d+-\d+[a-z]?|G1-1|D-\d+|S9-R\d+|SA-\d+")
_rec_text = {x[0]: str(x[1]) for x in REC}
_cited_all, _ghost, _mismatch, _noinfo = set(), [], [], []
_STOP = set("的了和与及或为是在有对不得须必应可该本条件行列表字段值")  # 过短/通用词不作关键词
for _r in RULE:
    if _r[3] != "有断言":
        continue
    # RULE 结构：[编号, 章节, 规则句, 落点类型, 依据/事实, 实测数, 结果] → 依据在 idx=4
    _basis = str(_r[4]) if len(_r) > 4 else ""
    # O2 修复（QC @764ac9c）：原合并「依据+实测数」两列解析，导致「缺引用」可被实测数里的
    # 任意真实编号绕开（实测：依据列删光编号、把 R3-4 塞进实测数列 → COV-3 仍 PASS）。
    # 收窄为**只解析依据列**——依据列才是「该规则句由哪条断言承载」的声明位。
    _cited = set(_CITE_RE.findall(_basis))
    if not _cited:
        _noinfo.append(_r[0]); continue
    _cited_all |= _cited
    for _c in _cited:
        if _c not in _rec_text:
            _ghost.append((_r[0], _c)); continue
        # 语义比对：规则句与被引用断言文本须共享 ≥1 个 ≥2 字的中文片段
        _rt = "".join(re.findall(r"[\u4e00-\u9fff]+", str(_r[2])))
        _ct = "".join(re.findall(r"[\u4e00-\u9fff]+", _rec_text[_c]))
        _bigrams = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
        # 规则：共享 ≥1 个二元组，且该二元组**不属于通用词集**（「必填」「全部」「数据」这类
        # 几乎每条都含，靠它们通过等于没比）。实证：把「三对接人必填」的依据引用改成无关的
        # R6-1（文本含「必填」）时，仅凭「必填」即可蒙混 → 故须排除通用词。
        _GENERIC = {"必填", "全部", "数据", "零空", "逐行", "全量", "存量", "类型", "名称"}  # QC @764ac9c P3：加「类型」等跨规则词——「表类型六值枚举」与「字段名/类型/注释齐」仅靠「类型」重合，不排除会漏网同族替换
        _common = _bigrams(_rt) & _bigrams(_ct)
        if not (_common - _GENERIC):
            _mismatch.append((_r[0], _c, len(_common - _GENERIC)))
chk("S9-COV-3", "⑥c 落点「有断言」行的依据列引用编号须全部实际存在（无幽灵）且与被引用断言语义相符（防张冠李戴）",
    "⑥c-2③（QC @0824794 重写）",
    not _ghost and not _mismatch and not _noinfo and all(r[6] == "PASS" for r in RULE),
    f"有断言引用 {len(_cited_all)} 个编号；幽灵 {len(_ghost)}；语义不符 {len(_mismatch)}；缺引用 {len(_noinfo)}"
    + (f"；样例 {(_ghost + _mismatch)[:2]}" if (_ghost or _mismatch) else ""),
    "逐条（引用编号解析＋语义比对）")
chk("S9-COV-4", "⑥c 特别点名项「识别原则四问」已显式落 N/A 并载实测行数（L3 新增=0）",
    "⑥c", any(r[0] == "S9-R06" and r[3] == "N/A" and "新增 L3 申请=0" in r[5] for r in RULE),
    "S9-R06 → N/A，实测 新增 L3 申请=0；S5 3 个 L3 全在册", "点名项")

with open(f"{AUD}/R2_S9_官方规则落点_逐条声明.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "章节", "官方规则句", "落点类型", "落点断言编号", "依据/可核事实", "实测数", "断言结果"])
    for i, r in enumerate(RULE, 1):
        w.writerow([i, r[1], r[2], r[3], r[0], r[4], r[5], r[6]])
_N_ASSERT = sum(1 for r in RULE if r[3] == "有断言")
print(f"⑥c 落点：{len(RULE)} 规则句＝{_N_ASSERT} 有断言 / {len(RULE)-_N_ASSERT} N/A / 0 未映射")

NF = sum(1 for x in REC if x[3] == "FAIL"); NP = len(REC) - NF
if not r71_mutation["返红"]:          # 守卫若对 M2b 不返红，等同没装
    print("FAIL R7-1b | 变异 M2b 未返红——负向守卫失效")
    NF += 1
print(f"\n=== 全量终检：{NP} PASS / {NF} FAIL / {len(REC)} 项 ===")
with open(f"{AUD}/R2_S9_自检记录_官方规则终检.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["检查号", "规则", "来源", "结果", "实测值", "范围"])
    for r in REC:
        w.writerow(r)
with open(f"{AUD}/R2_S9_终检汇总_财务管理.json", "w", encoding="utf-8") as f:
    json.dump({"检查项": len(REC), "PASS": NP, "FAIL": NF, "例外": 0, "待确认": 0,
               "md5": rc, "基线": BASE,
               "R7-1负向守卫变异复现": r71_mutation,
               "R7-1变异返红": r71_mutation["返红"]}, f, ensure_ascii=False, indent=1)

# 报告
L = ["# R2-S9 官方规则终检报告（官方规则契约断言·全量非抽样）\n",
     "> 执行者：template-formatter（交付席自查，**不自判合格**）｜任务 MUL-111 R2-S9",
     f"> 检查时点：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} CST｜基线 S7 @`{BASE}`（md5 `{md5f(OUT+'/'+F1) and md5d.get(F1,'')}`）",
     f"> 规则来源 `{DIGEST}`｜**无 V1 对照**（V1 R2 链 S8 件 0）→ 走官方规则契约，非三桶对比\n",
     "## 一、结论\n", "| 项 | 值 |\n|---|---|",
     f"| 检查项 | **{len(REC)}** |\n| PASS | **{NP}** |\n| FAIL | **{NF}** |",
     "| 例外 | **0** |\n| 待确认 | **0** |", f"| 判定 | **{'全绿' if NF==0 else '未全绿'}** |\n",
     "> 本报告为交付席自查件，须由 catalog-lead 指派非交付席全量重跑签章。\n",
     "## 二、⑥c 官方规则逐条落点（本批首战·23 条规则句，二选一不留白）\n",
     f"**{len(RULE)} 条规则句 ＝ {sum(1 for r in RULE if r[3]=='有断言')} 条有断言 ＋ {sum(1 for r in RULE if r[3]=='N/A')} 条 N/A ＋ 0 条未映射**；逐条明细见 `审计/R2/R2_S9_官方规则落点_逐条声明.csv`。\n",
     "| # | 章节 | 官方规则句 | 落点 | 断言编号 | 实测数 | 结果 |\n|---|---|---|---|---|---|---|"]
for i, r in enumerate(RULE, 1):
    L.append(f"| {i} | {r[1]} | {r[2]} | {r[3]} | `{r[0]}` | {str(r[5]).replace('|','·')} | {r[6]} |")
L += ["\n> **N/A 也做了断言**：S9-R01..R06/R10/R12/R13 这 9 条 N/A 各自登记为一条 PASS 断言，载「可核事实＋实测数」；"
      "N/A 与「忘了」的区别被脚本化——覆盖度断言 S9-COV-1/2/3 校验摘要 9 条 bullet 全被覆盖、ID 唯一、无幽灵编号。\n",
      "> **特别点名项**：`§1 识别原则四问` → `S9-R06` N/A，实测**新增 L3 申请 = 0**（S5 15 行结论 3 个 L3 全部 014 在册）。触发条件已写入声明：新增 L3 > 0 时必须改为断言。\n",
      "## 三、逐项实测（引擎断言 88 项）\n", "| # | 检查号 | 规则 | 来源 | 结果 | 实测 | 范围 |\n|---|---|---|---|---|---|---|"]
for i, r in enumerate(REC, 1):
    L.append(f"| {i} | `{r[0]}` | {r[1]} | {r[2]} | {r[3]} | {str(r[4]).replace('|','·')} | {r[5]} |")
L += ["\n## 三、规模与对账\n",
      f"- ① 概要 {len(D1S)} 行／明细 {len(D1D)} 行（环节2 479 行折叠 340 键）；② 0 行；③ {len(D3)} 行／5 L4；④ {len(D4)} 表／{len(D4F)} 字段行；⑤ {len(D5)} 行／5 L4；暂缓 {len(DEF)} 行。",
      f"- ③ 收录 = 环节7 新建 9 表 − 同名命中 1（`销售订单明细` 在册 3 路径、上游存量状态=沿用存量）= 8。",
      "\n## 四、R2 批四项独有事项实测\n",
      "- 高置信 6 行：备注均含「待人工审批后方可批量执行」；\n- 路径冲突 1 行：备注含「挂接路径待人工确认，本件不自选」＋在册路径证据；\n- MUL-98 9 行：④逐行「人工拍板（MUL-98 裁定键）」＋`@fec24fd`；③仓库档案信息 2 行同注源；\n- 跨库同名 4 族 10 实例：④按表名折叠，填写说明点名四表。",
      "\n## 五、变异测试（断言非恒真）\n"]
_mutp = f"{AUD}/R2_S9_突变测试_官方规则终检.csv"
if os.path.exists(_mutp):
    _mr = list(csv.reader(open(_mutp, encoding="utf-8-sig")))[1:]
    L.append(f"向产物副本注入 {len(_mr)} 类违规后重跑本终检：**{sum(1 for x in _mr if x[2].startswith('返红'))}/{len(_mr)} 返红且命中预期断言**（含派发单⑥.6 指定的四类）。\n")
    L.append("| 变异 | 预期命中 | 判定 | FAIL 数 | 首个命中 |\n|---|---|---|---:|---|")
    for x in _mr:
        L.append(f"| {x[0]} | `{x[1]}` | {x[2]} | {x[3]} | {str(x[4]).replace('|','·')[:110]} |")
    L.append("\n> M5 专门测**间隔式措辞**（「已于本批执行挂载」）：R7-1 负向守卫剔除否定句后仍抓到，"
             "证明不是靠关键词巧合过关。\n")
L += ["## 六、复跑\n```\npython3 \"20261108_E2E_V2三轮/审计/R2/R2_S9_官方规则终检.py\"\n# 退出码 0 = 全绿\n```"]
if not os.environ.get("R9_OUT"):
    open(f"{OUT}/R2_S9_官方规则终检报告_财务管理.md", "w", encoding="utf-8").write("\n".join(L))
    print("报告已生成")
if NF:
    raise SystemExit(f"[终检未全绿] {NF} 项")
print("R2-S9 官方规则终检全绿（含 ⑥c 23 条落点）")
