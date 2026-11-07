#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""E2E-V2 R3-S9 独立复查·全量重跑（qc-auditor 非交付席·R-D1 第③步）
重点：COV-3 内建双注入的独立性、90 项实跑、⑥c-2 落点语义、D-10 三项落空。

复跑：python3 "20261108_E2E_V2三轮/审计/R3/R3_S9_独立复查_全量重跑.py"
退出码 0=全绿；1=有 FAIL。只读产物，不写 产物/。
"""
import csv, collections, hashlib, os, re, subprocess, sys
import openpyxl

REPO = "/home/knodo/catalog-workspace"
T = "20261108_E2E_V2三轮"
PR = f"{REPO}/{T}/产物/R3"
AU = f"{REPO}/{T}/审计/R3"
DIGEST = "05_技能底稿/skills/bdc-official-rules-digest/SKILL.md"
COMMIT = "84421c7"
EXEC = re.compile(r"已执行|可直接执行|已完成挂载|立即执行|批量导入|已导入"
                  r"|已[^；;，,。\s]{0,10}?(?:执行|挂载|导入)")
NEG = re.compile(r"(?:非|未|不得|禁止|不可|不能|尚未|没有|并未)"
                 r"[^；;，,。]{0,10}?(?:已)?(?:执行|挂载|导入)")
R = []


def chk(cid, name, got, ok):
    R.append((cid, name, "PASS" if ok else "FAIL", str(got)))


def ld(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def rows(fn, sheet, start=2):
    ws = openpyxl.load_workbook(f"{PR}/{fn}", data_only=True)[sheet]
    return [r for r in ws.iter_rows(min_row=start, values_only=True)
            if any(x is not None for x in r)]


def col(v):
    return "" if v is None else str(v).strip()


# ─── A. 开检 ───
chk("A0", f"交付 commit {COMMIT} 本容器可取", COMMIT,
    subprocess.run(["git", "-C", REPO, "cat-file", "-t", COMMIT],
                   capture_output=True, text=True).stdout.strip() == "commit")
chk("A1", "官方规则摘要 md5 == b48b9f71b54f07674d1243138e4faf5d（未漂移）",
    md5f(f"{REPO}/{DIGEST}"),
    md5f(f"{REPO}/{DIGEST}") == "b48b9f71b54f07674d1243138e4faf5d")
chk("A2", f"{COMMIT} 未触及规则摘要", "0 命中",
    "official-rules-digest" not in subprocess.run(
        ["git", "-C", REPO, "show", "--name-only", "--format=", COMMIT],
        capture_output=True, text=True).stdout)

# ─── B. 数据 ───
fill = ld(f"{PR}/S12_补全面_财务管理.csv")
s7h = ld(f"{PR}/S7_高置信自动_财务管理.csv")
s7r = ld(f"{PR}/S7_复核建议_财务管理.csv")
s7m = ld(f"{PR}/S7_人工裁决_财务管理.csv")
dl = ld(f"{PR}/R3_S8_暂缓清单_财务管理.csv")
d1g = rows("R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "数据源概要")
d1 = rows("R3_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "物理表-字段明细")
d2 = rows("R3_S8_②L3变更申请_财务管理.xlsx", "L3变更申请明细")
d3 = rows("R3_S8_③L4L5变更申请_财务管理.xlsx", "变更申请明细")
d4 = rows("R3_S8_④业务表挂载目录输入_财务管理.xlsx", "表基本信息")
d4f = rows("R3_S8_④业务表挂载目录输入_财务管理.xlsx", "字段信息")
_w5 = openpyxl.load_workbook(f"{PR}/R3_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx", data_only=True)
d5 = ([r for r in _w5["逻辑实体"].iter_rows(min_row=3, values_only=True)
       if any(x is not None for x in r)] if _w5["逻辑实体"].max_row >= 3 else [])

# ─── C. 八项对账 + D-10 ───
chk("C1", "①4 库 == 环节2 distinct 库 4", f"{len(d1g)}/{len({x['数据库名'] for x in fill})}",
    len(d1g) == 4 == len({x["数据库名"] for x in fill}))
k1 = {(r[0], r[1], r[3]) for r in d1}
kf = {(x["数据库名"], x["表名"], x["字段英文名"]) for x in fill}
chk("C2", "①194 键 == 源 194 键（集合双向相等）", f"{len(k1)}/{len(kf)}/差{len(k1 ^ kf)}",
    len(d1) == 194 and k1 == kf)
chk("C3", "② 0 行", len(d2), len(d2) == 0)
chk("C4", "③ 0 行", len(d3), len(d3) == 0)
chk("C5", "④8 表 == S7 三档 2+5+1", f"{len(d4)}/{len(s7h)}+{len(s7r)}+{len(s7m)}",
    len(d4) == 8 == len(s7h) + len(s7r) + len(s7m))
chk("C6", "④194 字段行", len(d4f), len(d4f) == 194)
chk("C7", "⑤ 0 数据行", f"{len(d5)}（max_row={_w5['逻辑实体'].max_row}）", len(d5) == 0)
cnt = collections.Counter(x["原因分类"] for x in dl)
chk("C8", "暂缓 410 == 388+16+3+2+1（逐类）",
    f"{len(dl)} = {dict(cnt)}",
    len(dl) == 410 and cnt["无类型外源"] == 388 and cnt["注释无中文源"] == 16
    and cnt["同名命中"] == 3 and cnt["L4颗粒度"] == 2 and cnt["待 Owner 裁定（H1）"] == 1)
# D-10 三项落空（独立取证，与 R3-S8 本席结论一致性比对）
w14 = openpyxl.load_workbook(f"{REPO}/04_知识/平台四目录/业务目录.xlsx", data_only=True).worksheets[0]
L4_014 = collections.defaultdict(set)
for r in w14.iter_rows(min_row=2, values_only=True):
    if r[1]:
        L4_014[str(r[1]).strip()].add(str(r[0]).strip())
wmx = openpyxl.load_workbook(f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx",
                             data_only=True)["业务数据目录"]
L4_MIX = collections.Counter(str(r[4]).strip() for r in wmx.iter_rows(min_row=2, values_only=True) if r[4])
attr = ld(f"{PR}/S34_属性级归属_财务管理.csv")
cbs = [x for x in attr if x["归属L4"] == "资金CBS付款用途"]
cbs_tab = {(x["数据库名"], x["表英文名称"]) for x in cbs}
cbs_biz = [x for x in cbs if "技术键" not in x["属性角色"]]
chk("C9", "D-10 同名命中：汇率设置／增值税申报信息 均在 014 在册（且混合源亦命中）",
    f"汇率设置 014={len(L4_014.get('汇率设置',set()))} 混合={L4_MIX.get('汇率设置',0)}；"
    f"增值税申报信息 014={len(L4_014.get('增值税申报信息',set()))} 混合={L4_MIX.get('增值税申报信息',0)}",
    len(L4_014.get("汇率设置", set())) >= 1 and L4_MIX.get("汇率设置", 0) >= 1
    and len(L4_014.get("增值税申报信息", set())) >= 1 and L4_MIX.get("增值税申报信息", 0) >= 1)
chk("C10", "D-10 颗粒度：资金CBS付款用途 真为 1 表 3 属性（业务属性 1），E13 三合取全命中",
    f"表 {len(cbs_tab)}／属性 {len(cbs)}／业务属性 {len(cbs_biz)}"
    f"／不在册={len(L4_014.get('资金CBS付款用途',set()))==0}",
    len(cbs_tab) == 1 and len(cbs) == 3 and len(cbs_biz) == 1
    and len(L4_014.get("资金CBS付款用途", set())) == 0)

# ─── D. R3 特有 ───
hi = [r for r in d4 if "待人工审批后方可批量执行" in col(r[11])]
chk("D1", "2 行高置信含待审批句", f"{len(hi)}/2", len(hi) == 2)
viol = [(col(r[3]), EXEC.findall(NEG.sub("", col(r[11])))) for r in hi]
viol = [v for v in viol if v[1]]
chk("D2", "负向守卫：剔除否定句后无可执行表述（含间隔式）", f"违例 {len(viol)}", not viol)
chk("D3", "3 行 MUL-98 人工拍板＋@fec24fd",
    f"拍板 {sum(1 for r in d4 if '人工拍板（MUL-98 裁定键）' in col(r[11]))}／"
    f"注源 {sum(1 for r in d4 if 'MUL-98 裁定正本 @fec24fd' in col(r[11]))}",
    sum(1 for r in d4 if "人工拍板（MUL-98 裁定键）" in col(r[11])) == 3
    and sum(1 for r in d4 if "MUL-98 裁定正本 @fec24fd" in col(r[11])) == 3)
h1 = [r for r in d4 if r[3] == "t_vat_additional_charges_drafts"]
chk("D4", "H1 行在 ④、含待裁文案、无 L4 目标箭头",
    f"行 {len(h1)}；箭头 {bool(re.search(r'→「', col(h1[0][11]))) if h1 else '—'}",
    len(h1) == 1 and "挂接目标待裁（H1）" in col(h1[0][11])
    and "本件不填 L4" in col(h1[0][11]) and not re.search(r"→「", col(h1[0][11])))
h1def = [x for x in dl if x["原因分类"] == "待 Owner 裁定（H1）"]
ptr = h1def[0]["来源指针"] if h1def else ""
mfile = re.findall(r"[0-9A-Za-z_一-鿿/\.]+\.md", ptr)
pe = [(f, os.path.exists(f"{REPO}/{f}")) for f in mfile]
chk("D5", "R7-2b：暂缓清单含 H1 行且指针可解析（指向 R3_S7_审计说明.md，上轮断链已修）",
    f"{len(h1def)} 行；指针 {pe}", len(h1def) == 1 and bool(pe) and all(e for _, e in pe))
chk("D6", "语义判空：④ 零注入『四条防线均过』、零 ⚠",
    f"四条防线 {sum(1 for r in d4 if '四条防线均过' in col(r[11]))}／⚠ {sum(1 for r in d4 if '⚠' in col(r[11]))}",
    not any("四条防线均过" in col(r[11]) for r in d4)
    and not any("⚠" in col(r[11]) for r in d4))
tr = ld(f"{AU}/R3_S8_折叠取值口径留痕_财务管理.csv")
per = collections.defaultdict(set)
for x in fill:
    per[(x["数据库名"], x["表名"], x["字段英文名"])].add((x["字段中名"] or "").strip())
intra = [k for k, v in per.items() if len({y for y in v if re.search(r"[一-鿿]", y)}) > 1]
chk("D7", "折叠留痕：1 条零分歧说明行，且本席自算确证零分歧",
    f"件 {len(tr)} 行；自算实例重复 {len(fill)-len(per)}／键内分歧 {len(intra)}",
    len(tr) == 1 and len(fill) == len(per) and not intra)

# ─── E. ⑥c-2 落点 ───
src = open(f"{AU}/R3_S9_官方规则终检.py", encoding="utf-8").read()
decl = ld(f"{AU}/R3_S9_官方规则落点_逐条声明.csv")
K = [c for c in decl[0] if c.startswith("依据")]
K = K[0] if K else ""
# 真实断言编号 = 静态 chk(...) ∪ rule(...) 动态注册的 S9-Rxx ∪ 运行时输出中的编号
real_ids = (set(re.findall(r'chk\("([A-Za-z0-9-]+)"', src))
            | set(re.findall(r'rule\("([A-Za-z0-9-]+)"', src)))
_d = dict(re.findall(r'chk\("([A-Za-z0-9-]+)",\s*"([^"]*)"', src))
chk("E1", "23 条声明 = 14 有断言 / 9 N/A / 0 未映射",
    dict(collections.Counter(r["落点类型"] for r in decl)),
    len(decl) == 23 and sum(1 for r in decl if r["落点类型"] == "有断言") == 14
    and sum(1 for r in decl if r["落点类型"] == "N/A") == 9)
ghost = [r["落点断言编号"] for r in decl if r["落点断言编号"] not in real_ids]
chk("E2", "落点编号无幽灵（全部实际存在）", f"幽灵 {ghost or '无'}", not ghost)
bad_cite = []
for r in decl:
    if r["落点类型"] != "有断言":
        continue
    cited = set(re.findall(r"\b(R\d+-\d+[a-z]?|G1-1|D-\d+)\b", r[K]))
    miss = cited - real_ids
    if miss:
        bad_cite.append((r["落点断言编号"], sorted(miss)))
chk("E3", "14 条有断言的引用编号全部实际存在", f"不存在 {bad_cite or '无'}", not bad_cite)
# 语义比对：规则句与被引用 chk 文本须有非通用二元组重叠
G2 = {"必填", "全部", "数据", "零空", "逐行", "全量", "存量", "枚举", "名称"}
bg = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
cn = lambda t: "".join(re.findall(r"[一-鿿]+", str(t)))
sem_bad = []
for r in decl:
    if r["落点类型"] != "有断言":
        continue
    for c in set(re.findall(r"\b(R\d+-\d+[a-z]?|G1-1|D-\d+)\b", r[K])):
        if c in _d and not ((bg(cn(r["官方规则句"])) & bg(cn(_d[c]))) - G2):
            sem_bad.append((r["落点断言编号"], c))
chk("E4", "14 条语义比对：规则句 ↔ 被引用断言文本 有非通用二元组重叠（无张冠李戴）",
    f"不符 {sem_bad or '无'}", not sem_bad)
four = [r for r in decl if "四问" in r["官方规则句"]]
chk("E5", "四问 S9-R06 显式 N/A 且载「新增 L3=0」",
    f"{four[0]['落点断言编号']}→{four[0]['落点类型']}｜{four[0]['实测数'][:60]}" if four else "缺失",
    len(four) == 1 and four[0]["落点类型"] == "N/A"
    and "新增 L3" in four[0][K] + four[0]["实测数"] and "=0" in four[0]["实测数"])
na_bad = [r["落点断言编号"] for r in decl
          if r["落点类型"] == "N/A" and (not r[K].strip() or not r["实测数"].strip())]
chk("E6", "9 条 N/A 均载可核事实＋实测数（无留白）",
    f"留白 {na_bad or '无'}", not na_bad)

# ─── F. COV-3 实现结构（防换一种恒真）──
chk("F1", "COV-3 的 ok 表达式把两个注入结果纳入（_ok1／_ok2 均在 and 子句中）",
    "_ok_real and (not _ok1) and (not _ok2)",
    "_ok_real and (not _ok1) and (not _ok2)" in src)
chk("F2", "注入 1 为幽灵 R9-99、注入 2 为真实但无关 R6-1（非同一条目自证）",
    f"R9-99={src.count('R9-99')>0} R6-1={src.count('R6-1')>0}",
    "R9-99" in src and "R6-1" in src)
cov3 = re.search(r"def cov3\(rows\):(.*?)\n    return ok", src, re.S)
chk("F3", "cov3() 含三类失败条件：ghost／mislabel／noinfo",
    "三类齐备" if cov3 and all(k in cov3.group(1) for k in ("ghost", "mislabel", "noinfo")) else "缺失",
    bool(cov3) and all(k in cov3.group(1) for k in ("ghost", "mislabel", "noinfo")))
chk("F4", "语义比对用非通用二元组（排除 _G2 通用词集）",
    f"_G2 含 {len(G2)} 词", "- _G2" in src)

# ─── G. 90 项实跑 ───
env = dict(os.environ, R3_OUT=PR, R3_AUD=AU)
r0 = subprocess.run(["python3", f"{AU}/R3_S9_官方规则终检.py"], capture_output=True, text=True, env=env)
out_ids = re.findall(r"^(?:PASS|FAIL) ([A-Za-z0-9-]+)", r0.stdout, re.M)
nfail = sum(1 for l in r0.stdout.splitlines() if l.startswith("FAIL "))
chk("G1", "90 项逐条实际执行且判（去重编号 90）",
    f"去重 {len(set(out_ids))}／行 {len(out_ids)}／FAIL {nfail}／rc={r0.returncode}",
    len(set(out_ids)) == 90 and nfail == 0 and r0.returncode == 0)
rec = ld(f"{AU}/R3_S9_自检记录_官方规则终检.csv")
chk("G2", "自检记录 90 行 == 实际执行 90（防报告虚报）",
    f"记录 {len(rec)} 行／唯一 {len({list(x.values())[0] for x in rec})}",
    len(rec) == 90 and len(set(out_ids)) == 90)

w = max(len(x[1]) for x in R)
for cid, name, res, got in R:
    print(f"{cid:<4} {name:<{w}}  {res}  {got}")
np_ = sum(1 for x in R if x[2] == "PASS")
print(f"\n合计 {len(R)} 项：PASS {np_} / FAIL {len(R)-np_}")
sys.exit(0 if np_ == len(R) else 1)
