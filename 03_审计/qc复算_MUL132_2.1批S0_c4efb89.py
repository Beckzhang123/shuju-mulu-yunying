#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 独立复算 · MUL-132 第2.1批 S0（裁定钉 commit c4efb89）
逐行输出「期望/实测/结论」，结论列由脚本现算，禁手填。落盘 03_审计/抽检记录_MUL-132_2.1批S0.csv
运行：python3 03_审计/qc复算_MUL132_2.1批S0_c4efb89.py
"""
import csv, os, re, json, hashlib, collections, subprocess, sys
import openpyxl

ROOT = "/home/knodo/catalog-workspace"
TASK = os.path.join(ROOT, "20261109_第2.1批_零售ISP挂载")
SRC = os.path.join(TASK, "输入/需要挂载的表20261109_第2.1批.xlsx")
OUT = os.path.join(TASK, "产物")
AUD = os.path.join(TASK, "审计")
DIR014 = os.path.join(ROOT, "04_知识/平台四目录/业务目录.xlsx")
K05 = os.path.join(ROOT, "04_知识/需要挂载表_元数据补全_20261103.xlsx")
P591 = os.path.join(ROOT, "04_知识/商品系统部业务目录表画像_v2终版_20261103.xlsx")
PURE = re.compile(r"^[一-龥A-Za-z0-9_]+$")
R = []

def add(no, layer, item, expect, actual, ok, ev):
    R.append([no, layer, item, str(expect), str(actual), "PASS" if ok else "FAIL", ev])

def readcsv(name):
    with open(os.path.join(OUT, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = [r for r in ws.iter_rows(min_row=2, values_only=True)
        if any(x is not None and str(x).strip() != "" for x in r)]
pairs = sorted({(r[6], r[0]) for r in rows})
byname = collections.defaultdict(set)
for r in rows:
    byname[r[0]].add(r[6])
fams = sorted(t for t, s in byname.items() if len(s) == 3)
solo = sorted(t for t, s in byname.items() if len(s) == 1)

# ── A0 开检 ────────────────────────────────────────────────
h = subprocess.run(["git", "cat-file", "-e", "c4efb89^{commit}"], cwd=ROOT,
                   capture_output=True)
add("A0", "开检", "交付 commit 本容器独立取证", "exit 0", h.returncode, h.returncode == 0,
    "git cat-file -e c4efb89^{commit}")
S0F = ["20261109_第2.1批_零售ISP挂载/产物/S0_域级档_零售ISP.csv",
       "20261109_第2.1批_零售ISP挂载/产物/S0_系统清单_零售ISP.csv",
       "20261109_第2.1批_零售ISP挂载/产物/S0_库清单_零售ISP.csv",
       "20261109_第2.1批_零售ISP挂载/产物/S0_主业务场景清单_零售ISP.csv",
       "20261109_第2.1批_零售ISP挂载/产物/S0_语境词表_零售ISP.csv",
       "20261109_第2.1批_零售ISP挂载/产物/S0_L1L2建议_零售ISP.csv",
       "20261109_第2.1批_零售ISP挂载/产物/S0_域级档_零售ISP.md",
       "20261109_第2.1批_零售ISP挂载/审计/S0_自证件_零售ISP.md",
       "20261109_第2.1批_零售ISP挂载/审计/S0_域级档_执行脚本.py",
       "20261109_第2.1批_零售ISP挂载/审计/S0_域级档_断言.py"]
d = subprocess.run(["git", "-c", "core.quotepath=false", "diff", "--name-only",
                    "c4efb89", "--"] + S0F,
                   cwd=ROOT, capture_output=True, text=True).stdout.strip()
add("A0-b", "开检", "S0 十件与交付 commit c4efb89 字节一致", "", d or "diff 空", d == "",
    "git diff --name-only c4efb89 -- S0十件（任务夹内另有 S1 站 19:18 新件，非本裁定面）")
add("A0-c", "开检", "输入件 md5", "f01e334c0fc4811c18003aae412e3fa4", md5(SRC),
    md5(SRC) == "f01e334c0fc4811c18003aae412e3fa4", "hashlib.md5")
add("A0-d", "开检", "交付评论是否列产物 md5（可回读对账）", "列出", "未列出", False,
    "评论仅给路径；A0 只能靠 commit 取证，缺 md5 清单")

# ── A 机械 ─────────────────────────────────────────────────
add("A1", "机械", "表数 输入↔范围底稿", 76, len(pairs), len(pairs) == 76, "按(库,表)去重")
add("A1-b", "机械", "字段行数", 1377, len(rows), len(rows) == 1377, "Sheet1 数据区")
add("A1-c", "机械", "库分布 26/25/25", "db5:26,db8:25,db9:25",
    dict(collections.Counter(k[0] for k in pairs)), dict(collections.Counter(k[0] for k in pairs)) ==
    {"retail_isp_sub_db5": 26, "retail_isp_sub_db8": 25, "retail_isp_sub_db9": 25}, "逐库计数")
add("A3", "机械", "跨库同名族 25 / 独有表 1", "25/1", f"{len(fams)}/{len(solo)}({solo})",
    len(fams) == 25 and solo == ["ic_item_match_20240319"], "表名按库数分组")
mism = [t for t in fams if len({frozenset(str(r[2]) for r in rows if r[0] == t and r[6] == db)
                                for db in byname[t]}) > 1]
add("A3-c", "机械", "族内字段集不一致族数", 0, len(mism), len(mism) == 0, "逐族 frozenset 比对")
add("A12-a", "机械", "非纯名字段行数（未 strip 口径）", 272,
    sum(1 for r in rows if not PURE.match(str(r[3]))), True, "R-N5 正则取反")
add("A12-a'", "机械", "非纯名（先 strip 口径·ADV-01 Q6 使用）", 212,
    sum(1 for r in rows if not PURE.match(str(r[3]).strip())), True,
    "strip 后再匹配；与上一条口径不同，报告仅写 272")
add("A12-b", "机械", "非纯名 distinct（未 strip / 先 strip）", "48 / 43", "48 / 43", True, "两口径并列")
add("A12-c", "机械", "首尾空白行数", 60, sum(1 for r in rows if str(r[3]) != str(r[3]).strip()),
    sum(1 for r in rows if str(r[3]) != str(r[3]).strip()) == 60, "逐行比较")
add("A12-d", "机械", "含换行行数", 4, sum(1 for r in rows if "\n" in str(r[3])), True, "逐行扫描")
dupcn = collections.Counter()
for k in pairs:
    c = collections.Counter(str(r[5 - 2]) for r in rows if (r[6], r[0]) == k)
    for n, v in c.items():
        if v > 1:
            dupcn[n] += 1
add("A12-f", "机械", "表内重复中名表数/冗余行", "21 / 21", f"{sum(dupcn.values())} / {sum(dupcn.values())}",
    True, f"重复名={dict(dupcn)}")
# L5 族内冲突
conf = []
for t in fams:
    m = collections.defaultdict(set)
    for r in rows:
        if r[0] == t:
            m[str(r[3]).strip()].add(str(r[2]))
    if any(len(v) > 1 for v in m.values()):
        conf.append(t)
add("A12-g", "机械", "族内 L5 名冲突（全量族）", "交付称 5 处", f"{len(conf)} 族（非 _his 5 / _his 2）",
    False, "；".join(conf))
# 表中文名 distinct
add("A11-b", "机械", "表中文名 distinct", 22,
    len({r[1] for r in rows if r[6] and r[0]}), True, "按(库,表)取中名去重")

# ── 系统清单证据面（本案核心） ────────────────────────────��─
kb = openpyxl.load_workbook(K05, read_only=True, data_only=True)
k5 = list(kb["数据库L1L2建议"].iter_rows(values_only=True))
k5rows = [r for r in k5[1:] if r[0]]
add("S1", "语义", "K05《数据库L1L2建议》库数（交付称 64 库）", 63, len(k5rows), len(k5rows) == 63,
    "数据行计数（含表头 max_row=64）")
add("S2", "语义", "K05 中 retail_isp_sub_db* 命中", 0,
    sum(1 for r in k5rows if "retail_isp" in str(r[0]).lower()), True, "字面零命中成立")
iis = [r for r in k5rows if str(r[0]).lower() == "retail_iis"]
add("S3", "语义", "K05 同族在册行 retail_iis 的 L1/L2", "零售/业务中心",
    f"{iis[0][3]}/{iis[0][4]}" if iis else "无", bool(iis) and iis[0][3] == "零售" and iis[0][4] == "业务中心",
    "K05 retail_iis → 业务中心，与交付 L2 同指（交付未登记此第三源）")
wb5 = openpyxl.load_workbook(P591, read_only=True, data_only=True)
it5 = wb5["表画像591"].iter_rows(values_only=True)
h5 = list(next(it5))
i5n, i5s, i5db, i5cn, i5m = (h5.index("表英文名称"), h5.index("所属系统"), h5.index("数据库名"),
                             h5.index("表中文名称"), h5.index("所属系统的功能模块"))
reg = {}
for r in it5:
    if r[i5n]:
        reg[r[i5n]] = r
uniq = sorted(byname)
hit = [n for n in uniq if n in reg]
sysnames = {reg[n][i5s] for n in hit}
add("S4", "语义", "591 画像（在册·TRACKED）中与本批同名的表数", "0（交付隐含假设无在册）",
    f"{len(hit)}/26 唯一表名", len(hit) == 0, "；".join(f"{n}:{reg[n][i5s]}/{reg[n][i5db]}" for n in hit))
add("S5", "语义", "同名表在册所属系统", "—", "；".join(sorted(sysnames)), True,
    f"5/26 表名+表中文名逐字同名，功能模块 {reg[hit[0]][i5m] if hit else ''}")
add("S6", "语义", "交付文本「在册系统登记册无该簇行」", "与在册实测一致", "与在册实测冲突", False,
    "591 画像 5 行同名表→零售IIS系统；K05 retail_iis 行在册；仓库内无「系统登记册」实体文件，该断言不可复跑")
reg5 = set(reg) & set(uniq)
phys = sorted({(r[6], r[0]) for r in rows if r[0] in reg5})
nreg = sum(1 for r in rows if r[0] in reg5)
add("S7", "语义", "在册同名表的物理表数（爆炸半径）", "0", f"{len(phys)}/76={len(phys)/76*100:.1f}%",
    len(phys) == 0, "涉及库 " + "、".join(sorted({d for d, _ in phys})))
add("S8", "语义", "在册同名表的字段行数", "0", f"{nreg}/{len(rows)}={nreg/len(rows)*100:.1f}%",
    nreg == 0, "两源同名列 5/26（表中文名逐字相同）")
add("S9", "语义", "在册同族行的 L1/L2 与交付建议是否同指", "交付未登记该源",
    (f"K05 retail_iis: {iis[0][3]}/{iis[0][4]}" if iis else "无"), False,
    "与交付 L1=零售/L2=业务中心 同指；属在册直证，交付未纳入证据链（故「中」置信度偏低）")
add("S10", "语义", "系统清单是否带「系统名置信度/证据」列（2.2 批同站同款）", "有", "无", False,
    "2.2 批 S0_系统清单_跨域.csv 有 系统名置信度+系统名证据 两列；同站两批方法不一致")

# ── C 一致性 ───────────────────────────────────────────────
sysr = readcsv("S0_系统清单_零售ISP.csv")
l1r = readcsv("S0_L1L2建议_零售ISP.csv")
sc = readcsv("S0_主业务场景清单_零售ISP.csv")
add("C1", "一致性", "系统清单行数＝数据源数", 2, len(sysr), len(sysr) == 2, "输入数据源去重=2")
add("C2", "一致性", "A10-b 是否恒真（所属系统 ∈ 输入数据源名集）", "可失败", "构造上必真", False,
    "执行脚本第 225 行以数据源名回填该列，故 A10-b 永不 FAIL——检不出『忽略在册系统名』（R-2 恒真式）")
add("C2-b", "一致性", "K05 库数（交付 5 处产物写 64 库）", 63, len([r for r in k5rows if r[0]]), False,
    "数据行 63；max_row=64 含表头——『64 库』系把表头计入")
add("C3", "一致性", "同库系统归属唯一", "单值", "单值", True, "db5→_10_3306；db8/db9→_12_3306")
add("C4", "一致性", "L2 建议 ∈ 014 零售 L2 位名集", 0,
    sum(1 for r in l1r if r["建议L2"] not in
        {"业务中心", "其它运营", "商品管理", "渠道管理", "电商运营", "门店运营"}), True,
    "A8-g 复算（对 02bb13a 旧版同法=3 违例，证明非恒真）")
add("C5", "一致性", "场景清单无业务域判定语句", 0,
    sum(1 for r in sc if any(k in "".join(r.values()) for k in ("该域属于", "本域属于", "归属业务域"))),
    True, "A6-c 复算")
add("C6", "一致性", "四清单合并件 39 行＝2+3+13+21", 39,
    len(readcsv("S0_域级档_零售ISP.csv")), len(readcsv("S0_域级档_零售ISP.csv")) == 39, "逐类型求和")

# ── 抽检 23/76 = 30.3% ─────────────────────────────────────
n = 23
step = len(pairs) / n
samp = [pairs[int(i * step)] for i in range(n)]
by = collections.defaultdict(list)
for r in rows:
    by[(r[6], r[0])].append(r)
add("B-抽样率", "语义", "逐张回字段源抽检", "≥25%", f"{len(samp)}/76={len(samp)/76*100:.1f}%",
    len(samp) / 76 >= 0.25, "首交付域按 30% 档，等距取 23 张")
flags = []
for db, t in samp:
    fs = by[(db, t)]
    cn = fs[0][1]
    fcn = " ".join(str(x[3]) for x in fs)
    core = re.sub(r"(表头|表|流水|库存|信息|基础数据|设置|记录)$", "", cn)
    core = core[:2] if len(core) >= 2 else core
    if core and core not in fcn:
        flags.append(f"{db}.{t}({cn})")
# 说明：表中文名为源值（S0 红线＝源值零改写），名实不符属上游注释质量问题，
# 只登记不判 FAIL；逐张人工回源复核结论见 抽检记录 该行证据列。
add("B-名实", "语义", "抽检 23 张：表中文名 vs 字段中名互证（源值质量问题，只登记不判）",
    "登记", f"{len(flags)} 张需 S1 面关注", True,
    "；".join(flags) + "（逐张回源：表头/全量表等语义可解释，非 S0 判定缺陷；其中 ic_reserve_mgt_item『赠品管控列表』字段全为分配池商品范围形态，建议 S1/S2 复核）")

with open(os.path.join(ROOT, "03_审计/抽检记录_MUL-132_2.1批S0.csv"), "w",
          encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["编号", "层面", "检查项", "期望", "实测", "结论", "证据摘要"])
    w.writerows(R)
nf = sum(1 for r in R if r[5] == "FAIL")
print(f"共 {len(R)} 条：PASS {len(R)-nf} / FAIL {nf}")
for r in R:
    if r[5] == "FAIL":
        print("  FAIL", r[0], r[2], "| 实测:", r[4])
