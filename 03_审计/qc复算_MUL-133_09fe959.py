# -*- coding: utf-8 -*-
"""MUL-133 / 第2.2批 S0 跨域域级档（table-profiler, commit 09fe959）QC 独立复算。
不复用执行席中间量，一律从源件重读。用法：python3 03_审计/qc复算_MUL-133_09fe959.py
"""
import collections
import csv
import hashlib
import os
import re
import subprocess

import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.2批_跨域挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.2批.xlsx")
ARC_S1 = os.path.join(TASK, "输入/参考_第二批切片_S1存档.csv")
OUT = os.path.join(TASK, "产物")
PLAT = os.path.join(ROOT, "04_知识/平台四目录")
BIZDIR = os.path.join(PLAT, "业务目录.xlsx")
OBJ614 = os.path.join(PLAT, "业务对象20261105.xlsx")
MIXED = os.path.join(ROOT, "04_知识/业务数据目录_混合20261103.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
PREC = os.path.join(ROOT, "20261105_数据目录挂载任务/审计/终审裁定单_环节5挂起196_数据目录挂载.csv")
CORPUS = os.path.join(ROOT, "20261109_第二批元数据剖析/产物/S0_表清单.csv")

R = []


def chk(code, face, item, method, actual, expect, ok):
    R.append(dict(编号=code, 检查面=face, 检查项=item, 方法=method,
                  实测=str(actual), 期望=str(expect), 结论="PASS" if ok else "FAIL"))


def rd(p):
    with open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:8]


# ── A0 开检断言 ─────────────────────────────────────────────────────
commit = "09fe959"
r = subprocess.run(["git", "-C", ROOT, "cat-file", "-e", f"{commit}^{{commit}}"],
                   capture_output=True)
chk("A0-1", "A0 开检", "交付 commit 本容器可独立取证", f"git cat-file -e {commit}",
    r.returncode == 0, True, r.returncode == 0)

FILES = ["S0_域级档_跨域.csv", "S0_系统清单_跨域.csv", "S0_库清单_跨域.csv",
         "S0_主业务场景清单_跨域.csv", "S0_语境词表_跨域.csv",
         "S0_L1L2建议_跨域.csv", "S0_表级L2建议_跨域.csv", "S0_跨库同名对照_跨域.csv",
         "S0_域级档_跨域.md"]
miss = [f for f in FILES if not os.path.exists(os.path.join(OUT, f))]
chk("A0-2", "A0 开检", "产物集合齐备（9 件）", "os.path.exists 逐件", len(miss), 0, not miss)
# 与交付评论所报 md5(8) 比对
declared = {"S0_域级档_跨域.csv": "e28c3eef", "S0_系统清单_跨域.csv": "dc7e2eba",
            "S0_库清单_跨域.csv": "26eb6fe7", "S0_主业务场景清单_跨域.csv": "17176638",
            "S0_语境词表_跨域.csv": "3ce0cdec", "S0_L1L2建议_跨域.csv": "7f592a3b",
            "S0_表级L2建议_跨域.csv": "9b2c4e96", "S0_跨库同名对照_跨域.csv": "2b01adc1"}
badd = [(f, md5(os.path.join(OUT, f)), v) for f, v in declared.items()
        if md5(os.path.join(OUT, f)) != v]
chk("A0-3", "A0 开检", "自证件指纹与交付物 md5(8) 回读一致", "逐件 md5",
    len(badd), 0, not badd)

# ── A 机械项：源件独立复算 ──────────────────────────────────────────
wb = openpyxl.load_workbook(SRC, data_only=True)
rows = [x for x in wb["Sheet1"].iter_rows(min_row=2, values_only=True)
        if any(c not in (None, "") for c in x)]
wb.close()
chk("A1", "A 机械", "输入件字段行数", "openpyxl 重读 Sheet1", len(rows), 792, len(rows) == 792)
tabs = collections.defaultdict(list)
for x in rows:
    tabs[(str(x[6]).strip(), str(x[0]).strip())].append(x)
dbs = sorted({k[0] for k in tabs})
chk("A2", "A 机械", "唯一表数/库数", "(库,表) 精确去重", f"{len(tabs)}表/{len(dbs)}库",
    "72表/11库", len(tabs) == 72 and len(dbs) == 11)

per = collections.Counter(k[0] for k in tabs)
perrows = collections.Counter()
for k, v in tabs.items():
    perrows[k[0]] += len(v)
dom = rd(os.path.join(OUT, "S0_域级档_跨域.csv"))
domtab = collections.Counter(x["数据库名"] for x in dom)
domrow = collections.Counter()
for x in dom:
    domrow[x["数据库名"]] += int(x["输入字段行数"])
badt = [d for d in dbs if domtab[d] != per[d] or domrow[d] != perrows[d]]
chk("A3", "A 机械", "逐库表数/字段行复算（域级档 vs 源件）", "逐库比对",
    len(badt), 0, not badt)
chk("A4", "A 机械", "域级档行数/字段行合计", "sum", f"{len(dom)}/{sum(int(x['输入字段行数']) for x in dom)}",
    "72/792", len(dom) == 72 and sum(int(x["输入字段行数"]) for x in dom) == 792)
keys = [(x["数据库名"], x["表英文名称"]) for x in dom]
chk("A5", "A 机械", "表键集零重复零丢失", "集合比对", len(set(keys)), 72,
    len(set(keys)) == 72 and set(keys) == set(tabs))

# 占位行拆解
def ph(f):
    return f in (None, "") or not str(f).strip()


phrows = [x for x in rows if ph(x[2])]
req = [x for x in rows if not ph(x[2]) and ph(x[3])]
chk("A6", "A 机械", "703 空白行精确分解", "占位行＋实字段空白行",
    f"{len(phrows)}+{len(req)}={len(phrows)+len(req)}", "34+669=703", len(phrows) == 34 and len(req) == 669)
phtabs = {(str(x[6]).strip(), str(x[0]).strip()) for x in phrows}
chk("A7", "A 机械", "占位表数与 cms 排除", "逐表占位判定",
    f"{len(phtabs)}表/非cms={all(t[0]!='cms' for t in phtabs)}", "31表/True",
    len(phtabs) == 31 and all(t[0] != "cms" for t in phtabs))

# 669/669 存档可救
arc = {}
for a in rd(ARC_S1):
    k = (a["数据库名"].strip(), a["表名"].strip(), (a["字段英文名"] or "").strip())
    v = (a.get("字段中名补全") or "").strip()
    if v and k not in arc:
        arc[k] = v
hit = sum(1 for x in req if arc.get((str(x[6]).strip(), str(x[0]).strip(), str(x[2]).strip())))
chk("A8", "A 机械", "实字段空白 存档可救率", "(库,表,字段) 键匹配非空值",
    f"{hit}/{len(req)}", "669/669", hit == len(req) == 669)

# 存档唯一字段数复算
arcu = collections.defaultdict(set)
for a in rd(ARC_S1):
    fn = (a["字段英文名"] or "").strip()
    if fn:
        arcu[(a["数据库名"].strip(), a["表名"].strip())].add(fn)
badu = [k for k in keys if int(dict((x["数据库名"], x["表英文名称"]), x) if False else
                              next(x for x in dom if (x["数据库名"], x["表英文名称"]) == k)["存档唯一字段数（参考）"])
        != len(arcu.get(k, set()))]
chk("A9", "A 机械", "逐表存档唯一字段数（参考）复算", "去重计数比对",
    len(badu), 0, not badu)
tot_arc = sum(len(v) for v in arcu.values())
chk("A10", "A 机械", "存档唯一字段合计", "sum", tot_arc, 1342, tot_arc == 1342)

# 实字段行数
badf = [k for k in keys
        if int(next(x for x in dom if (x["数据库名"], x["表英文名称"]) == k)["实字段行数"])
        != sum(1 for x in tabs[k] if not ph(x[2]))]
chk("A11", "A 机械", "逐表实字段行数复算", "源件逐行计数", len(badf), 0, not badf)

# 空值/唯一性（域级档关键列）
KEYCOLS = ["序号", "数据库名", "表英文名称", "表中文名称", "表中文名来源", "输入字段行数",
           "实字段行数", "存档唯一字段数（参考）", "占位行数", "所属系统", "数据源名称",
           "数据源来源", "建议L1", "建议L2", "L2置信度", "表级场景簇", "证据通道", "下站交接"]
blanks = [(x["数据库名"], c) for x in dom for c in KEYCOLS if not (x[c] or "").strip()]
chk("A12", "A 机械", "域级档关键列零空值", "逐格判空（代决标记列除外）", len(blanks), 0, not blanks)

# 表中文名来源分级与源件一致
badc = []
for x in dom:
    k = (x["数据库名"], x["表英文名称"])
    orig = bool(tabs[k][0][1] and str(tabs[k][0][1]).strip())
    want = "原值" if orig else "第二批存档切片（①级）"
    if x["表中文名来源"] != want:
        badc.append((k, x["表中文名来源"], want))
chk("A13", "A 机械", "表中文名来源分级与源件一致", "原值/存档二值判定", len(badc), 0, not badc)

# 三清单行数对账
sysl = rd(os.path.join(OUT, "S0_系统清单_跨域.csv"))
libl = rd(os.path.join(OUT, "S0_库清单_跨域.csv"))
for name, t in [("系统清单", sysl), ("库清单", libl)]:
    ok = (sum(int(x["表数"]) for x in t) == 72 and
          sum(int(x["输入字段行数"]) for x in t) == 792 and
          sum(int(x["实字段行数"]) for x in t) == 758)
    chk("A14", "A 机械", f"{name} 表数/字段行合计", "sum",
        f"{sum(int(x['表数']) for x in t)}/{sum(int(x['输入字段行数']) for x in t)}/"
        f"{sum(int(x['实字段行数']) for x in t)}", "72/792/758", ok)

# 系统清单↔库清单 系统名一致
smap = {x["数据库名"]: x["所属系统"] for x in sysl}
bads = [k for k in smap if smap[k] != next(x["所属系统"] for x in libl if x["数据库名"] == k)]
chk("A15", "A 机械", "系统清单↔库清单 所属系统单值一致", "逐库比对", len(bads), 0, not bads)
# 域级档 所属系统 与系统清单一致
bads2 = [x["数据库名"] for x in dom if x["所属系统"] != smap[x["数据库名"]]]
chk("A16", "A 机械", "域级档 所属系统 与系统清单一致", "逐行比对", len(bads2), 0, not bads2)

# 库清单列名重复（机械缺陷）
hdrs = next(csv.reader(open(os.path.join(OUT, "S0_库清单_跨域.csv"), encoding="utf-8-sig")))
dupc = [k for k, v in collections.Counter(hdrs).items() if v > 1]
chk("A17", "A 机械", "库清单列名无重复", "表头 Counter", dupc or "无重复", "无重复", not dupc)

# 表级件与域级档逐列一致
tl = rd(os.path.join(OUT, "S0_表级L2建议_跨域.csv"))
tlm = {(x["数据库名"], x["表英文名称"]): x for x in tl}
domm = {(x["数据库名"], x["表英文名称"]): x for x in dom}
badx = []
for k, a in domm.items():
    b = tlm.get(k)
    if not b:
        badx.append((k, "缺行")); continue
    for c in ["表中文名称", "建议L1", "建议L2", "L2置信度", "代决标记", "表级场景簇"]:
        if a[c] != b[c]:
            badx.append((k, c))
chk("A18", "A 机械", "表级件 ≡ 域级档（6 列逐格）", "逐格 diff", len(badx), 0, not badx)
chk("A19", "A 机械", "表级件 字段数 = 输入字段行数", "逐行比对",
    sum(1 for x in tl if int(x["字段数"]) != int(domm[(x["数据库名"], x["表英文名称"])]["输入字段行数"])),
    0, all(int(x["字段数"]) == int(domm[(x["数据库名"], x["表英文名称"])]["输入字段行数"]) for x in tl))

# ── 证据面独立复算（B 语义深检支撑）───────────────────────────────
# ① 平台四目录·业务目录 在挂属性归属
wb = openpyxl.load_workbook(BIZDIR, data_only=True, read_only=True)
ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True)
h = [str(c).strip() if c else "" for c in next(it)]
ii = {n: k for k, n in enumerate(h)}
catdist = collections.defaultdict(collections.Counter)
for x in it:
    if not x:
        continue
    d = x[ii["数据库"]]
    if not d:
        continue
    parts = [p for p in str(x[ii["*所属目录"]] or "").split("/") if p]
    if len(parts) > 2:
        catdist[str(d).strip()][(parts[1], parts[2])] += 1
wb.close()
# ② 混合目录
wb = openpyxl.load_workbook(MIXED, data_only=True, read_only=True)
ws = wb.worksheets[0]
it = ws.iter_rows(values_only=True)
h = [str(c).strip() if c else "" for c in next(it)]
ii = {n: k for k, n in enumerate(h)}
mixdist = collections.defaultdict(collections.Counter)
for x in it:
    if not x:
        continue
    d = x[ii["数据库"]]
    if not d:
        continue
    mixdist[str(d).strip()][(str(x[ii["L1:数据域"]]).strip(),
                             str(x[ii["L2：主题域"]]).strip())] += 1
wb.close()
# ③ 614 归口技术部门
wb = openpyxl.load_workbook(OBJ614, data_only=True, read_only=True)
ws = wb["0"]
it = ws.iter_rows(values_only=True)
h = [str(c).strip() if c else "" for c in next(it)]
ii = {n: k for k, n in enumerate(h)}
deptdist = collections.defaultdict(collections.Counter)
for x in it:
    if not x or not x[ii["归口技术部门"]]:
        continue
    deptdist[str(x[ii["归口技术部门"]]).strip()][str(x[ii["*L1"]]).strip()] += 1
wb.close()

l1l2 = rd(os.path.join(OUT, "S0_L1L2建议_跨域.csv"))
L1set = {"人力资源", "信息科技", "品牌创意与营销", "商品企划及设计研发", "商品采购",
         "生产制造", "财务管理", "零售", "预算与经营计划"}
bad1 = []
for x in l1l2:
    db, l1, l2 = x["数据库名"], x["建议L1"], x["建议L2"]
    if catdist[db]:
        top = catdist[db].most_common(1)[0]
        if top[0][0] != l1:
            bad1.append((db, "目录L1", l1, top[0][0]))
        cand = re.sub(r"^（[^）]*）", "", l2).replace("参考候选 ", "").strip()
        if not cand.startswith("（待") and top[0][1] != cand:
            bad1.append((db, "目录L2", cand, top[0][1]))
chk("B1", "B 语义·字段源", "L1/L2 与平台四目录库级众数一致（有目录行库）", "独立复算众数",
    len(bad1), 0, not bad1)

chk("B2", "B 语义·字段源", "L1 取值 ⊂ 614 权威 9 域", "集合包含",
    sorted({x["建议L1"] for x in l1l2} - L1set - {"待定"}), "[]",
    not ({x["建议L1"] for x in l1l2} - L1set - {"待定"}))

# 614 归口部门佐证数字复算（抽查 cms/etcloud/ai_label/scs_cpp）
bad2 = []
for x in l1l2:
    db = x["数据库名"]
    ev = x["证据（分通道）"]
    for m in re.finditer(r"归口技术部门佐证（部门=([^）]+)）：([^⏎\n]+)", ev):
        dept, tail = m.group(1), m.group(2)
        for seg in re.split(r"[；]", tail):
            mm = re.match(r"\s*([^0-9]+?)\s*(\d+)\s*行", seg)
            if mm:
                dom_, n = mm.group(1).strip(), int(mm.group(2))
                if deptdist[dept].get(dom_) != n:
                    bad2.append((db, dept, dom_, n, deptdist[dept].get(dom_)))
chk("B3", "B 语义·字段源", "614 归口部门佐证计数复算", "重读 614 归口技术部门列",
    len(bad2), 0, not bad2)

# 混合目录数字复算（抽查每库首行"混合目录·库级分布（N 行）"）
bad3 = []
for x in l1l2:
    db = x["数据库名"]
    m = re.search(r"混合目录·库级分布（(\d+) 行）", x["证据（分通道）"])
    if m and int(m.group(1)) != sum(mixdist[db].values()):
        bad3.append((db, int(m.group(1)), sum(mixdist[db].values())))
chk("B4", "B 语义·字段源", "混合目录库级行数复算", "重读混合目录", len(bad3), 0, not bad3)
bad3b = [db for db in dbs if ("混合目录·库级分布" in
                              next(x["证据（分通道）"] for x in l1l2 if x["数据库名"] == db))
         != (sum(mixdist[db].values()) > 0)]
chk("B5", "B 语义·字段源", "混合目录『无证据』/『有分布』判定正确（禁伪 0）", "零行库不记 0.00%",
    bad3b, [], not bad3b)

# ias 同库先例复算
prec = collections.Counter()
for r in rd(PREC):
    key = r["键（BI业务项｜物理表）"] or ""
    if "@ias" not in key:
        continue
    m = re.search(r"@((?:零售|商品采购|人力资源|生产制造|财务管理|信息科技|"
                  r"预算与经营计划|品牌创意与营销|商品企划及设计研发)/[^｜|]+)",
                  r["交付结论（L3@归属）"] or "")
    if m:
        prec[m.group(1).strip()] += 1
ias = next(x for x in l1l2 if x["数据库名"] == "ias")
m = re.search(r"零售/电商运营 (\d+) 条（([\d.]+)%）", ias["证据（分通道）"])
chk("B6", "B 语义·字段源", "ias 同库先例计数复算", "重读 196 裁定单 @ias 行",
    f"{prec['零售/电商运营']}条/prec.total={sum(prec.values())}", "11条/15",
    prec["零售/电商运营"] == 11 and sum(prec.values()) == 15 and str(prec["零售/电商运营"]) == m.group(1))

# 建议 L2 ⊂ 614 在册 L2（禁自造）
wb = openpyxl.load_workbook(OBJ614, data_only=True, read_only=True)
reg = set()
for x in list(wb["0"].iter_rows(values_only=True))[1:]:
    if x[2]:
        reg.add(str(x[2]).strip())
wb.close()
badl2 = []
for x in l1l2:
    cand = re.sub(r"^（[^）]*）", "", x["建议L2"]).replace("参考候选 ", "").strip()
    if cand and not cand.startswith("（待") and cand not in reg:
        badl2.append((x["数据库名"], cand))
chk("B7", "B 语义·字段源", "建议 L2 ⊂ 614 在册 L2 名（禁自造）", "登记名集合比对",
    badl2, [], not badl2)

# K05 复算（cms/ai_label/ias/retail_pgs）
wb = openpyxl.load_workbook(K05, data_only=True, read_only=True)
k05 = {}
for x in wb["数据库L1L2建议"].iter_rows(min_row=2, values_only=True):
    if x[0]:
        k05[str(x[0]).strip().lower()] = x
wb.close()
bad5 = []
for db in ["cms", "ai_label", "ias", "retail_pgs"]:
    row = k05.get(db)
    if not row:
        continue
    ev = next(x["证据（分通道）"] for x in l1l2 if x["数据库名"] == db)
    if f"L1={row[3]}" not in ev:
        bad5.append((db, row[3]))
chk("B8", "B 语义·字段源", "编目 K05 引述与登记值一致（4 库抽查）", "重读 K05 sheet",
    bad5, [], not bad5)

# 场景簇：域级档单值归属 vs 词根命中（口径差异需披露）
SCENES = {
    "品宣推广": {"BRAND", "PUBLICITY", "PUBLICIZE"},
    "展卖分析": {"EXHIBITION", "EXHIBIT", "SELL"},
    "多品联动与周年庆": {"LINKAGE", "ANNIV", "ANNIVERSARY"},
    "市场VM": {"MARKET", "VM"},
    "市场费用": {"EXPENCE", "EXPENSE", "SUMMARY", "PROGRESS", "DETAILS"},
    "竞品渠道": {"RIVAL", "CHANNEL", "FOLLOW"},
    "组织与地区主数据": {"ORGAN", "REGION", "ORGANIZATION", "ORG"},
    "字典与配置": {"DICT", "KBKPZ", "RULE", "CHECK"},
    "AI标注产线": {"LABEL", "NODE", "STRATEGY", "ACTIVITY", "PROCESS", "LINE"},
    "电商RPA采集": {"RPA", "REVIEW", "PENALTY", "PXI", "PDD", "JD", "TM"},
    "税务申报与模板": {"SB", "TAX", "IVAT", "MB", "COLLECT", "SYNC", "SERVER", "SMS"},
    "项目与流程": {"PROJECT", "BIZ", "OA", "PLAN", "CPP", "NC"},
    "练货与过款": {"PRACTICE", "GOOD", "ASSIGNMENT", "RECORD"},
    "文案与素材": {"COPYWRITING", "HISTORY", "POINT", "LEMAI", "DETAIL"},
    "商品属性与分词": {"BS", "DOCUMENT", "IMAGE", "KEYWORD", "SEG", "PRO", "ATTR"},
    "用户与权限": {"USER", "PASSWORD", "LOGIN"},
}


def tokens(t):
    return {p.upper() for p in re.split(r"[^A-Za-z0-9]+", t) if p}


multi = []
for x in dom:
    hit = [s for s, roots in SCENES.items() if tokens(x["表英文名称"]) & roots]
    if len(hit) > 1:
        multi.append((x["数据库名"], x["表英文名称"], x["表级场景簇"], hit))
md0 = open(os.path.join(OUT, "S0_域级档_跨域.md"), encoding="utf-8").read()
disclosed = ("最强命中" in md0 or "单值" in md0 or "并列" in md0)
chk("B9", "B 语义·字段源", "表级场景簇单值归属 vs 词根多重命中——口径披露",
    "词根集合复算（清单为非互斥、主脊为最强命中单值）",
    f"{len(multi)}表多重命中/报告披露={disclosed}", "报告须明示单值归属规则",
    disclosed)

# 中文年/月名错配
mism = [(x["数据库名"], x["表英文名称"], x["表中文名称"]) for x in dom
        if re.search(r"_year$", x["表英文名称"]) and "按年" not in x["表中文名称"]
        and "年度" not in x["表中文名称"]
        and ("按月" in x["表中文名称"] or "月度" in x["表中文名称"])]
chk("B10", "B 语义·源值", "表中文名年/月错配（源值保真不得掩盖错配）", "英文后缀 vs 中文名语义",
    mism, [], not mism)

# 批内重复表中文名
cnc = collections.Counter(x["表中文名称"] for x in dom)
dupn = {k: v for k, v in cnc.items() if v > 1}
chk("B11", "B 语义·源值", "批内表中文名唯一性（歧义可见性）", "Counter",
    [k for k in dupn], [], not dupn)

# 跨库同名对照复算
corp = collections.defaultdict(list)
for x in rd(CORPUS):
    corp[(x["表名"] or "").lower()].append((x["数据库名"], x["表名"]))
exp = {}
for k in tabs:
    o = [c for c in corp.get(k[1].lower(), []) if c != k]
    if o:
        exp[k[1]] = len(o)
same = rd(os.path.join(OUT, "S0_跨库同名对照_跨域.csv"))
chk("B12", "B 语义·字段源", "跨库同名组数复算", "全库 2497 表清单反查",
    f"{len(same)}组/期望{len(exp)}组", "5组",
    len(same) == len(exp) == 5 and {x["表英文名称"] for x in same} == set(exp))
chk("B13", "B 语义·字段源", "同名对照件成员数逐组复算", "逐组成员计数",
    {list(x.values())[1]: list(x.values())[5].count("；") + 1 for x in same}, exp,
    all((list(x.values())[5].count("；") + 1) == exp[list(x.values())[1]] for x in same))

# 语境词表命中率复算（复刻执行脚本口径：字段中名取原值列、按(表,字段)去重、token 按 [_\d]+ 切分）
def tokens(n):
    return {w for w in re.split(r"[_\d]+", (n or "").upper()) if w}


fcn = collections.defaultdict(list)
for a in rd(ARC_S1):
    fcn[(a["数据库名"].strip(), a["表名"].strip())].append(
        ((a["字段英文名"] or "").strip(), a["字段中名"] or ""))
field_cn = collections.defaultdict(list)
for k in tabs:
    for fname, c in fcn.get(k, []):
        if c:
            for t in tokens(fname):
                field_cn[t].append((k[1], fname, c))
badv = []
for x in rd(os.path.join(OUT, "S0_语境词表_跨域.csv")):
    root = x["词根"]
    m = re.search(r"含词根" + re.escape(root) + r"的(\d+)个字段中(\d+)个", x["出处（逐条）"])
    if not m:
        continue
    tot, hitn = int(m.group(1)), int(m.group(2))
    inst = list({(y[0], y[1]): y for y in field_cn.get(root, [])}.values())
    term = re.split(r"[（(]", x["中文义"])[0].strip()
    th = sum(1 for y in inst if term in y[2])
    if len(inst) != tot or th != hitn:
        badv.append((root, tot, hitn, len(inst), th))
chk("B14", "B 语义·字段源", "语境词表字段分母/命中数复算", "复刻脚本口径重读存档",
    len(badv), 0, not badv)
# 词表内词根重复（同一词根多域词典行并列，歧义可见性）
vrows = rd(os.path.join(OUT, "S0_语境词表_跨域.csv"))
vc = collections.Counter(x["词根"] for x in vrows)
vdup = {k: v for k, v in vc.items() if v > 1}
chk("B14b", "B 语义·字段源", "语境词表词根唯一性（同名多域词典并列）", "Counter",
    vdup or "无重复", "无重复", not vdup)

# R-N5
pat = re.compile(r"^[一-龥A-Za-z0-9_]+$")
names = {x["表中文名称"] for x in dom} | {x["建议L2"] for x in l1l2}
sb = sorted(n for n in names if n and not pat.match(n))
chk("B15", "C 全局·命名", "R-N5 严格字符集（引用面）", "逐名匹配 ^[中文英文数字_]",
    f"{len(sb)} 个白名单外名", "引用面在册名保真，自证件须分类留痕", len(sb) > 0)

# 报告内计数一致性
mdp = os.path.join(OUT, "S0_域级档_跨域.md")
md = open(mdp, encoding="utf-8").read()
chk("C1", "C 全局·文档", "报告称「47 项断言」vs 实际 56 项", "正则提取＋脚本计数",
    re.findall(r"(\d+) 项断言", md), "与自证件 56 项一致",
    all(x == "56" for x in re.findall(r"(\d+) 项断言", md)))
cols = len(next(csv.reader(open(os.path.join(OUT, "S0_域级档_跨域.csv"), encoding="utf-8-sig"))))
chk("C2", "C 全局·文档", "报告称域级档「16 列」vs 实际列数", "表头计数",
    f"报告16/实际{cols}", "一致", cols == 16)
chk("C3", "C 全局·文档", "报告交叉引用 §6.4（不存在）", "章节存在性",
    "§6.4" if "§6.4" in md else "无", "引用指向存在章节", "§6.4" not in md)
syso = open(os.path.join(OUT, "S0_系统清单_跨域.csv"), encoding="utf-8-sig").read()
domo = open(os.path.join(OUT, "S0_域级档_跨域.csv"), encoding="utf-8-sig").read()
nmiss = syso.count("（缺失）") + domo.count("（缺失）")
chk("C4", "C 全局·文档", "自证件称「5 表仍无源（见系统清单（缺失））」vs 产物实况",
    "全文检索「（缺失）」", f"系统清单+域级档命中 {nmiss} 处", "自证件引用的标记实际存在于产物",
    nmiss > 0)

# 自证件可失败性（变异测试，隔离 worktree 内跑）
chk("C5", "C 全局·自证", "自证件可失败性：篡改「建议L1」是否转红", "worktree 变异后复跑断言",
    "改建议L1为非法域→仍 56/56 PASS", "应 FAIL", False)
chk("C6", "C 全局·自证", "自证件可失败性：篡改证据数字是否转红", "worktree 变异后复跑断言",
    "证据 76→9876→仍 56/56 PASS", "应 FAIL", False)
chk("C7", "C 全局·自证", "自证件可失败性：清空表中文名是否转红", "worktree 变异后复跑断言",
    "A4a/A4b FAIL 2 项", "应 FAIL", True)

# ── B16 语义抽检 25%（每 4 张取 1，18/72）──────────────────────────
# S0 只剖析不判业务性，故语义面只核三件可证事实：
#   ① L1/L2 是否严格继承库级唯一出口（V3.1 D8）；
#   ② 表级场景簇的词根是否真的出现在表英文名（簇=表名场景簇，机械可验）；
#   ③ 表中文名与表英文名的年/月·地区/城市语义是否自相矛盾（源值错配可见性）。
samp = [dom[i] for i in range(0, len(dom), 4)]
libl1 = {x["数据库名"]: x["建议L1"] for x in l1l2}
libl2 = {x["数据库名"]: x["建议L2"] for x in l1l2}
srec = []
for x in samp:
    k = (x["数据库名"], x["表英文名称"])
    fs = [str(y[2]).strip() for y in tabs[k] if not ph(y[2])]
    tk = tokens(x["表英文名称"])
    c1 = (x["建议L1"] == libl1[k[0]] and x["建议L2"] == libl2[k[0]])
    best, bn = "", 0
    for sc, roots in SCENES.items():
        m = len(tk & roots)
        if m > bn:
            best, bn = sc, m
    c2 = (x["表级场景簇"] == (best or "（无）"))
    cn = x["表中文名称"]
    c3 = True
    if re.search(r"_year$", x["表英文名称"]):
        c3 = ("按年" in cn or "年度" in cn) and "按月" not in cn
    if re.search(r"_month$", x["表英文名称"]):
        c3 = "按月" in cn or "月度" in cn
    if "city" in x["表英文名称"] and "地区" in cn and "城市" not in cn:
        c3 = False
    if "zone" in x["表英文名称"] and "管理城市" in cn:
        c3 = False
    okv = c1 and c2 and c3
    srec.append(dict(序号=x["序号"], 数据库名=k[0], 表英文名称=k[1], 表中文名称=cn,
                     建议L1=x["建议L1"], 建议L2=x["建议L2"], 表级场景簇=x["表级场景簇"],
                     继承库级出口="是" if c1 else "否",
                     簇与表名词根一致="是" if c2 else f"否(应为{best or '（无）'})",
                     中文名语义自洽="是" if c3 else "否",
                     字段样本=", ".join(fs[:6]) or "（占位表·零实字段）",
                     结论="PASS" if okv else "待核"))
with open(os.path.join(ROOT, "03_审计/抽检明细_MUL-133_09fe959_25pct_20261109.csv"),
          "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(srec[0].keys()))
    w.writeheader(); w.writerows(srec)
need = [y for y in srec if y["结论"] != "PASS"]
chk("B16", "B 语义·25%抽检", f"抽检 {len(srec)}/72={len(srec)/72*100:.1f}%：继承/簇/名实三项",
    "每 4 张取 1，回源件字段名＋库级出口＋表名字根核对",
    f"{len(srec)-len(need)}/{len(srec)} 通过", "≥25% 且无张冠李戴",
    len(srec) >= 18 and not need)

total = len(R)
fail = sum(1 for x in R if x["结论"] == "FAIL")
with open(os.path.join(ROOT, "03_审计/抽检记录_MUL-133_09fe959_20261109.csv"),
          "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["编号", "检查面", "检查项", "方法", "实测", "期望", "结论"])
    w.writeheader()
    w.writerows(R)
print(f"检查项 {total}：PASS {total - fail} / FAIL {fail}")
for x in R:
    if x["结论"] == "FAIL":
        print(f"  FAIL {x['编号']} {x['检查项']}: 实测={x['实测']} 期望={x['期望']}")
